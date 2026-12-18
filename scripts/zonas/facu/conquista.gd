class_name OperacionConquista
extends CanvasLayer
## "Operación Conquista": la escena se congela y la jugadora arma la frase que va a decir Oco con
## tres tarjetas (principio + tema + remate) antes de que se acabe el tiempo. Oco la dice al pie de
## la letra, y la otra Rena contesta. Se juega con el mouse o con flechitas + Espacio.
##
##     var tarjetas := OperacionConquista.leer_tarjetas("facu/conquista_1")
##     var r := await OperacionConquista.jugar(self, tarjetas, 10.0, puede_ayudar)
##     # r = {"tarjetas": [principio, tema, remate], "ayuda": false, "panico": false}
##
## Las tarjetas salen de una sección `(lista)` de los diálogos, una por renglón:
##     tipo | texto | puntos | lo que contesta Rena (opcional)
## Si se acaba el tiempo no se pierde: las columnas vacías se llenan al azar ("Oco entra en pánico").

signal terminado(resultado: Dictionary)

const TIPOS := ["principio", "tema", "remate"]
const ANCHO_TARJETA := 132.0

## Qué elige el bot de prueba: "mejor" (las de más puntos) o "peor".
static var modo_bot := "mejor"

var tarjetas: Array = []
var segundos := 10.0
var con_ayuda := false

var _elegidas := {}            ## tipo -> tarjeta
var _botones := {}             ## tipo -> Array[Button]
var _frase: Label
var _reloj: Control
var _t := 0.0
var _listo := false


## Lee las tarjetas de una sección `(lista)` de los diálogos.
static func leer_tarjetas(clave: String) -> Array:
	var res := []
	for linea in Guion.lista(clave):
		var partes: PackedStringArray = linea.split("|")
		if partes.size() < 3 or partes[0].strip_edges() not in TIPOS:
			push_error("Operación Conquista (%s): no entiendo la tarjeta \"%s\"" % [clave, linea])
			continue
		res.append({
			"tipo": partes[0].strip_edges(),
			"texto": partes[1].strip_edges(),
			"puntos": int(partes[2].strip_edges()),
			"respuesta": partes[3].strip_edges() if partes.size() > 3 else "",
		})
	return res


static func jugar(padre: Node, cartas: Array, tiempo := 10.0, ayuda := false) -> Dictionary:
	var c := OperacionConquista.new()
	c.tarjetas = cartas
	c.segundos = tiempo
	c.con_ayuda = ayuda
	padre.add_child(c)
	var r: Dictionary = await c.terminado
	return r


func _ready() -> void:
	layer = 12
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(raiz)

	var velo := ColorRect.new()
	velo.color = Color(0.1, 0.05, 0.08, 0.45)
	velo.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.add_child(velo)

	var panel := Ui.panel(Ui.estilo_panel(Color(1, 0.96, 0.93), Ui.ROSA, 8, 8))
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.position = Vector2(12, 14)
	panel.custom_minimum_size = Vector2(456, 0)
	raiz.add_child(panel)

	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 5)
	panel.add_child(caja)

	var arriba := HBoxContainer.new()
	arriba.add_child(Ui.etiqueta(Guion.texto("facu/textos", "conquista_titulo"), 11, Ui.ROSA))
	var espacio := Control.new()
	espacio.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	arriba.add_child(espacio)
	_reloj = Control.new()
	_reloj.custom_minimum_size = Vector2(120, 10)
	_reloj.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_reloj.draw.connect(_dibujar_reloj)
	arriba.add_child(_reloj)
	caja.add_child(arriba)

	_frase = Ui.etiqueta("", 9)
	_frase.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_frase.custom_minimum_size = Vector2(440, 26)
	caja.add_child(_frase)

	var columnas := HBoxContainer.new()
	columnas.add_theme_constant_override("separation", 8)
	caja.add_child(columnas)
	for tipo in TIPOS:
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 4)
		col.add_child(Ui.etiqueta(Guion.texto("facu/textos", "conquista_" + tipo), 8, Ui.MARRON))
		var de_este_tipo := tarjetas.filter(func(t: Dictionary) -> bool: return t.tipo == tipo)
		de_este_tipo.shuffle()
		_botones[tipo] = []
		for t in de_este_tipo:
			var b := Ui.boton(t.texto, 8, "elegir")
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			b.custom_minimum_size = Vector2(ANCHO_TARJETA, 30)
			b.focus_mode = Control.FOCUS_ALL
			b.add_theme_stylebox_override("focus", Ui.estilo_panel(Color(1, 1, 1, 0), Ui.ROSA, 4, 3))
			b.set_meta("tarjeta", t)
			b.pressed.connect(_elegir.bind(tipo, t, b))
			col.add_child(b)
			_botones[tipo].append(b)
		columnas.add_child(col)

	var abajo := HBoxContainer.new()
	var pista := Ui.etiqueta(Guion.texto("facu/textos", "conquista_pista"), 8, Ui.MARRON)
	pista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	abajo.add_child(pista)
	if con_ayuda:
		var ayuda := Ui.boton(Guion.texto("comun/textos", "que_lo_haga_oco"), 9, "ayuda")
		ayuda.add_theme_stylebox_override("normal", Ui.estilo_panel(Color(1, 0.92, 0.6), Color(0.75, 0.5, 0.15), 6, 4))
		ayuda.pressed.connect(_terminar.bind(true, false))
		abajo.add_child(ayuda)
	caja.add_child(abajo)

	_actualizar_frase()
	# Entra con un rebotecito.
	panel.pivot_offset = Vector2(228, 90)
	panel.scale = Vector2(0.85, 0.85)
	panel.modulate.a = 0.0
	var tw := panel.create_tween().set_parallel()
	tw.tween_property(panel, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(panel, "modulate:a", 1.0, 0.2)
	Sonido.efecto("ayuda")
	_enfocar_columna(0)
	if Dialogo.auto_avance:
		_elegir_como_bot()


func _process(delta: float) -> void:
	if _listo:
		return
	_t += delta
	_reloj.queue_redraw()
	if _t >= segundos:
		# Se acabó el tiempo: Oco entra en pánico y completa con lo que sea.
		for tipo in TIPOS:
			if not _elegidas.has(tipo) and not _botones[tipo].is_empty():
				_elegidas[tipo] = _botones[tipo].pick_random().get_meta("tarjeta")
		_actualizar_frase()
		_terminar(false, true)


func _elegir(tipo: String, tarjeta: Dictionary, boton: Button) -> void:
	if _listo:
		return
	_elegidas[tipo] = tarjeta
	for b in _botones[tipo]:
		var elegida: bool = b == boton
		b.add_theme_stylebox_override("normal", Ui.estilo_panel(
				Color(1, 0.8, 0.86) if elegida else Color(1, 0.93, 0.86), Ui.ROSA if elegida else Ui.MARRON, 4, 3))
	_actualizar_frase()
	if _elegidas.size() == TIPOS.size():
		_terminar(false, false)
		return
	# Pasa a la próxima columna que falte.
	for i in TIPOS.size():
		if not _elegidas.has(TIPOS[i]):
			_enfocar_columna(i)
			break


func _enfocar_columna(i: int) -> void:
	var botones: Array = _botones[TIPOS[i]]
	if not botones.is_empty() and not Dialogo.auto_avance:
		botones[0].grab_focus.call_deferred()


func _actualizar_frase() -> void:
	var partes := []
	for tipo in TIPOS:
		partes.append(_elegidas[tipo].texto if _elegidas.has(tipo) else "…")
	_frase.text = Guion.texto("facu/textos", "conquista_frase", {"frase": " ".join(partes)})


func _terminar(ayuda: bool, panico: bool) -> void:
	if _listo:
		return
	_listo = true
	var elegidas := []
	for tipo in TIPOS:
		if _elegidas.has(tipo):
			elegidas.append(_elegidas[tipo])
	if panico:
		_frase.text = Guion.texto("facu/textos", "conquista_panico")
	await get_tree().create_timer(0.3 if ayuda else 0.7).timeout
	terminado.emit({"tarjetas": elegidas, "ayuda": ayuda, "panico": panico})
	queue_free()


func _elegir_como_bot() -> void:
	await get_tree().create_timer(0.4).timeout
	if con_ayuda:
		_terminar(true, false)
		return
	for tipo in TIPOS:
		var mejor: Button = null
		for b in _botones[tipo]:
			var p: int = b.get_meta("tarjeta").puntos
			if mejor == null or (p > mejor.get_meta("tarjeta").puntos if modo_bot == "mejor" \
					else p < mejor.get_meta("tarjeta").puntos):
				mejor = b
		if mejor != null and not _listo:
			mejor.pressed.emit()


func _dibujar_reloj() -> void:
	var queda := clampf(1.0 - _t / segundos, 0.0, 1.0)
	var r := Rect2(Vector2.ZERO, _reloj.size)
	_reloj.draw_rect(r, Color(0.9, 0.82, 0.78))
	var color := Color(0.4, 0.75, 0.45).lerp(Color(0.9, 0.3, 0.3), 1.0 - queda)
	_reloj.draw_rect(Rect2(r.position, Vector2(r.size.x * queda, r.size.y)), color)
	_reloj.draw_rect(r, Ui.MARRON, false, 1.0)
