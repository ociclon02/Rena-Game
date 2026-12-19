class_name Silla
extends CanvasLayer
## "La silla": la charla en la puerta de una casa de Lote 20. No es un debate: la vecina cuenta cosas
## y algunas palabras se pueden guardar (click: se ponen rosas, con un corazoncito). Después pregunta,
## y las respuestas que usan algo que escuchaste suben la confianza; tirar doctrina sin escuchar sube
## poquito. No se pierde nunca.
##
##     var confianza: int = await Silla.jugar(zona, "chaco/casa_1")
##
## El guion es una (lista) de `dialogos/chaco.txt` (ver el comentario arriba de `=== casa_1`).

signal terminado(confianza: int)

const AMIGA := 60                        ## con esta confianza, te llena el termo y te presta la galería
const INICIAL := 20
const POR_ESCUCHAR := 4                  ## por cada palabra guardada
const LETRAS_POR_SEGUNDO := 45.0
const COLOR_PALABRA := "#c0507a"
const COLOR_GUARDADA := "#3f8a5a"

var zona
var clave := ""
var confianza := INICIAL
var escuchadas := {}                     ## palabra (sin tildes, minúscula) -> como se escribió

var _rondas: Array = []                  ## [{dice: [textos], pregunta, opciones: [{requiere, texto, puntos, reaccion, repite}]}]
var _finales: Array = []                 ## [[umbral, texto]] de mayor a menor
var _nombre := ""
var _panel: PanelContainer
var _placa: Label
var _texto: RichTextLabel
var _opciones: VBoxContainer
var _seguir: Button
var _barra: Control
var _guardadas: Label
var _avanzar_pedido := false
var _tween: Tween

signal _avanzo
signal _eligio(i: int)


static func jugar(z, clave_guion: String) -> int:
	var s := Silla.new()
	s.zona = z
	s.clave = clave_guion
	z.add_child(s)
	var c: int = await s.terminado
	return c


func _ready() -> void:
	layer = 11
	_leer_guion()
	_construir()
	_jugar()


## "quién | texto": vecina, dice, pregunta, opcion, fin. Ver dialogos/chaco.txt.
func _leer_guion() -> void:
	var ronda := {}
	for linea in Guion.lista(clave):
		var partes: Array = Array(String(linea).split("|")).map(func(x: String) -> String: return x.strip_edges())
		match partes[0]:
			"vecina":
				_nombre = partes[1]
			"dice":
				if ronda.has("pregunta"):
					_rondas.append(ronda)
					ronda = {}
				if not ronda.has("dice"):
					ronda["dice"] = []
				ronda["dice"].append(partes[1])
			"pregunta":
				ronda["pregunta"] = partes[1]
				ronda["opciones"] = []
			"opcion":
				ronda["opciones"].append({"requiere": _llave(partes[1]) if partes[1] != "-" else "",
					"texto": partes[2], "puntos": int(partes[3]), "reaccion": partes[4] if partes.size() > 4 else "",
					"repite": partes.size() > 5 and partes[5] == "repite"})
			"fin":
				_finales.append([int(partes[1]), partes[2]])
	if not ronda.is_empty():
		_rondas.append(ronda)
	_finales.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])


## "Mamá" -> "mama": para comparar palabras sin que importen tildes ni mayúsculas.
static func _llave(t: String) -> String:
	t = t.to_lower().strip_edges()
	for par in [["á", "a"], ["é", "e"], ["í", "i"], ["ó", "o"], ["ú", "u"], ["ü", "u"]]:
		t = t.replace(par[0], par[1])
	return t


# --- La charla --------------------------------------------------------------------

func _jugar() -> void:
	for ronda in _rondas:
		for t in ronda.get("dice", []):
			await _decir(t)
		if not ronda.has("pregunta"):
			continue
		var opciones: Array = ronda.opciones.duplicate()
		while true:
			await _decir(ronda.pregunta, false)
			if zona.es_bot and not zona.flags.get("foto_silla", false):
				zona.flags["foto_silla"] = true
				await get_tree().create_timer(0.5).timeout
				await zona.bot_foto("ch03_silla")
			var visibles := opciones.filter(func(o: Dictionary) -> bool:
				return o.requiere == "" or escuchadas.has(o.requiere))
			var i: int = await _elegir(visibles)
			var o: Dictionary = visibles[i]
			_ocultar_panel()
			await Dialogo.decir("Rena", o.texto)
			_mostrar_panel()
			_sumar(o.puntos)
			if o.reaccion != "":
				await _decir(o.reaccion)
			if not o.repite:
				break
			opciones.erase(o)
	var final := ""
	for f in _finales:
		if confianza >= f[0]:
			final = f[1]
			break
	if final != "":
		await _decir(final)
	var tw := create_tween()
	tw.tween_property(_panel, "modulate:a", 0.0, 0.25)
	await tw.finished
	terminado.emit(confianza)
	queue_free()


## La vecina dice `t`, letra por letra. Las palabras entre *asteriscos* se pueden guardar con un click.
func _decir(t: String, esperar := true) -> void:
	_opciones.hide()
	_texto.text = _bbcode(t)
	_texto.visible_ratio = 0.0
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_texto, "visible_ratio", 1.0, maxf(0.1, t.length() / LETRAS_POR_SEGUNDO))
	_texto.set_meta("crudo", t)
	if zona.es_bot:
		for p in _palabras(t):
			_guardar(p)
	if not esperar:
		await _tween.finished
		return
	_seguir.show()
	_avanzar_pedido = false
	await _avanzo
	_seguir.hide()


func _palabras(t: String) -> Array:
	var r := []
	var partes := t.split("*")
	for i in range(1, partes.size(), 2):
		r.append(partes[i])
	return r


func _bbcode(t: String) -> String:
	var partes := t.split("*")
	var out := ""
	for i in partes.size():
		if i % 2 == 0:
			out += partes[i].replace("[", "(").replace("]", ")")
		elif escuchadas.has(_llave(partes[i])):
			out += "[color=%s]♥%s[/color]" % [COLOR_GUARDADA, partes[i]]
		else:
			out += "[url=%s][color=%s][u]%s[/u][/color][/url]" % [partes[i], COLOR_PALABRA, partes[i]]
	return out


func _guardar(palabra: String) -> void:
	var k := _llave(palabra)
	if escuchadas.has(k):
		return
	escuchadas[k] = palabra
	_sumar(POR_ESCUCHAR)
	Sonido.efecto("brillo", -10.0)
	var ratio := _texto.visible_ratio
	_texto.text = _bbcode(String(_texto.get_meta("crudo", "")))
	_texto.visible_ratio = ratio
	var lista := []
	for p in escuchadas:
		lista.append(escuchadas[p])
	_guardadas.text = Guion.texto("chaco/textos", "silla_escuchaste") + " " + " · ".join(lista)


func _sumar(n: int) -> void:
	confianza = clampi(confianza + n, 0, 100)
	_barra.queue_redraw()
	if n > 0:
		Efectos.texto_flotante(self, Vector2(400, 40), "+%d" % n, Color(0.85, 0.35, 0.55))


func _elegir(visibles: Array) -> int:
	for h in _opciones.get_children():
		h.queue_free()
	for i in visibles.size():
		var b := Ui.boton("%d. %s" % [i + 1, visibles[i].texto], 8, "elegir")
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		if visibles[i].requiere != "":
			Ui.tono_boton(b, "rosa")      # las que nacen de algo que escuchaste
		b.pressed.connect(func() -> void: _eligio.emit(i))
		_opciones.add_child(b)
	_opciones.show()
	if zona.es_bot:
		get_tree().create_timer(0.2).timeout.connect(func() -> void: _eligio.emit(0))
	var i: int = await _eligio
	_opciones.hide()
	return i


func _ocultar_panel() -> void:
	_panel.hide()


func _mostrar_panel() -> void:
	_panel.show()


func _input(event: InputEvent) -> void:
	if not _panel or not _panel.visible:
		return
	if _opciones.visible and event is InputEventKey and event.pressed and not event.echo:
		var n: int = event.keycode - KEY_1
		if n >= 0 and n < _opciones.get_child_count():
			_eligio.emit(n)
			get_viewport().set_input_as_handled()
		return
	if _seguir.visible and event.is_action_pressed("accion"):
		_avanzar()
		get_viewport().set_input_as_handled()


func _avanzar() -> void:
	if _tween and _tween.is_running():
		_tween.kill()
		_texto.visible_ratio = 1.0
		return
	_avanzo.emit()


func _process(_delta: float) -> void:
	if zona.es_bot and _seguir.visible and not (_tween and _tween.is_running()):
		_avanzo.emit()


# --- Armado -------------------------------------------------------------------------

func _construir() -> void:
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	_panel = Ui.panel(Ui.estilo_papel(false, 10))
	_panel.position = Vector2(34, 26)
	_panel.custom_minimum_size = Vector2(412, 0)
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	raiz.add_child(_panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 4)
	_panel.add_child(caja)

	var arriba := HBoxContainer.new()
	arriba.add_theme_constant_override("separation", 6)
	caja.add_child(arriba)
	var placa := Ui.panel(Ui.estilo_placa())
	_placa = Ui.etiqueta(_nombre, 9, Color(0.55, 0.3, 0.45))
	placa.add_child(_placa)
	arriba.add_child(placa)
	var hueco := Control.new()
	hueco.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arriba.add_child(hueco)
	arriba.add_child(Ui.etiqueta(Guion.texto("chaco/textos", "silla_confianza"), 8, Ui.MARRON))
	var corazon := TextureRect.new()
	corazon.texture = Ui.icono("corazon")
	arriba.add_child(corazon)
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(90, 10)
	_barra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_barra.draw.connect(_dibujar_barra)
	arriba.add_child(_barra)

	_texto = RichTextLabel.new()
	_texto.bbcode_enabled = true
	_texto.fit_content = true
	_texto.scroll_active = false
	_texto.custom_minimum_size = Vector2(392, 28)
	_texto.add_theme_font_size_override("normal_font_size", 9)
	_texto.add_theme_color_override("default_color", Ui.TEXTO)
	_texto.meta_clicked.connect(func(m) -> void: _guardar(String(m)))
	_texto.meta_underlined = false
	caja.add_child(_texto)

	_guardadas = Ui.etiqueta("", 8, Color(0.25, 0.5, 0.35))
	caja.add_child(_guardadas)

	_opciones = VBoxContainer.new()
	_opciones.add_theme_constant_override("separation", 3)
	_opciones.hide()
	caja.add_child(_opciones)

	var fila := HBoxContainer.new()
	caja.add_child(fila)
	var pista := Ui.etiqueta(Guion.texto("chaco/textos", "silla_pista"), 7, Color(0.55, 0.42, 0.4))
	pista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(pista)
	_seguir = Ui.boton("›", 9)
	_seguir.pressed.connect(_avanzar)
	_seguir.hide()
	fila.add_child(_seguir)

	_panel.modulate.a = 0.0
	create_tween().tween_property(_panel, "modulate:a", 1.0, 0.25)


func _dibujar_barra() -> void:
	var r := Rect2(Vector2.ZERO, _barra.size)
	_barra.draw_style_box(Ui.textura("barra_fondo", [3, 3, 3, 3], [0, 0, 0, 0]), r)
	var lleno := (r.size.x - 4.0) * confianza / 100.0
	if lleno >= 1.0:
		_barra.draw_rect(Rect2(2, 2, lleno, r.size.y - 4), Color(0.88, 0.45, 0.6))
		_barra.draw_rect(Rect2(2, 2, lleno, 1), Color(1, 0.8, 0.86))
	# la marquita de "amiga"
	var x := 2.0 + (r.size.x - 4.0) * AMIGA / 100.0
	_barra.draw_line(Vector2(x, 1), Vector2(x, r.size.y - 1), Color(0.75, 0.25, 0.45, 0.8), 1.0)
