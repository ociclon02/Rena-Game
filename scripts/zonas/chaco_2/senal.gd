extends CanvasLayer
## La señal de la cruz, en la colonia (lo real, Oco 20/12: el primer día les enseñaron cosas muy
## básicas, como persignarse). Un panelito: Rena de frente, grande, y cuatro chicos del pueblo.
##
##   1. Rena la muestra: la jugadora toca dónde va la mano (frente, pecho, hombro izquierdo, hombro
##      derecho) mientras salen las palabras. Si toca otro lugar, el que va titila. No se puede hacer mal.
##   2. Los chicos la copian. 💡 Uno la hace en espejo (arranca por el otro hombro) y la más chiquita
##      va atrasada.
##   3. Otra vez, despacito, todos juntos: cada toque de la jugadora lo copian los cuatro. "¡Amén!"
##
##     var s := preload("res://scripts/zonas/chaco_2/senal.gd").new()
##     s.zona = zona
##     zona.add_child(s)
##     await s.terminado
##
## Arte: arte/escenarios/chaco/senal_rena.png, senal_mano.png (2 cuadros de 16×16), senal_chicos.png
## (4 filas × 5 columnas de 40×48: quieto, frente, pecho, hombro a la izquierda de la imagen, hombro a la
## derecha de la imagen). Los puntos: posiciones.json, clave "senal". Textos: chaco_2/textos.

signal terminado
signal _toco(i: int)

const ARTE := "res://arte/escenarios/chaco/"
const ORDEN := ["frente", "pecho", "hombro_izquierdo", "hombro_derecho"]
const PANEL := Rect2(70, 14, 340, 172)
const RENA_EN := Vector2(92, 40)         ## esquina de senal_rena.png en la pantalla
const CHICOS_EN := Vector2(236, 40)      ## esquina del primer chico (2×2, separados 46×62)
const PUNTOS_POR_DEFECTO := {"frente": [56, 22], "pecho": [56, 70], "hombro_izquierdo": [80, 56],
	"hombro_derecho": [32, 56]}
## Columna de la hoja de chicos para cada paso, bien hecho: el hombro izquierdo de un chico de frente
## queda a la DERECHA de la imagen (columna 4).
const COLUMNA := {"frente": 1, "pecho": 2, "hombro_izquierdo": 4, "hombro_derecho": 3}

var zona
var puntos := {}                         ## paso -> Vector2 en pantalla
var _img_rena: Texture2D
var _img_mano: Texture2D
var _img_chicos: Texture2D
var _lienzo: Control
var _palabras := ""
var _esperando := -1                     ## el índice de ORDEN que hay que tocar (-1: nada)
var _titila := -1                        ## el que titila porque se tocó otro
var _mano := Vector2.ZERO
var _mano_tocando := false
var _cuadro_chicos := [0, 0, 0, 0]
var _t := 0.0


func _ready() -> void:
	layer = 11
	for n in ["rena", "mano", "chicos"]:
		if ResourceLoader.exists(ARTE + "senal_%s.png" % n):
			set("_img_" + n, load(ARTE + "senal_%s.png" % n))
	var p := PUNTOS_POR_DEFECTO.duplicate()
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
		if datos is Dictionary and datos.has("senal"):
			for k in datos.senal:
				p[k] = datos.senal[k]
	for k in ORDEN:
		puntos[k] = RENA_EN + Vector2(p[k][0], p[k][1])
	_mano = RENA_EN + Vector2(31, 122)          # en reposo, al final de su brazo derecho (a la izquierda)
	var fondo := ColorRect.new()
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondo.color = Color(0.1, 0.05, 0.03, 0.5)
	add_child(fondo)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_input_lienzo)
	add_child(_lienzo)
	_jugar()


func _process(delta: float) -> void:
	_t += delta
	_lienzo.queue_redraw()


func _texto(k: String) -> String:
	return Guion.texto("chaco_2/textos", k)


# --- La señal --------------------------------------------------------------------------------

func _jugar() -> void:
	await Dialogo.decir("Rena", _texto("senal_rena_1"))
	# 1. Rena la muestra.
	await _hacer_la_senal(false)
	await Dialogo.decir("Rena", _texto("senal_amen"))
	# 2. Los chicos la copian (uno en espejo, la más chiquita atrasada).
	await Dialogo.decir("Rena", _texto("senal_ahora_ustedes"))
	await _los_chicos_solos()
	await Dialogo.decir("Rena", _texto("senal_casi"))
	# 3. Despacito, todos juntos.
	await _hacer_la_senal(true)
	_cuadro_chicos = [0, 0, 0, 0]
	await get_tree().create_timer(0.3).timeout
	Sonido.efecto("brillo")
	await Dialogo.decir("Chicos", _texto("senal_amen_todos"))
	await Dialogo.decir("Nena chiquita", _texto("senal_amen_tarde"))
	terminado.emit()
	queue_free()


## La jugadora toca los cuatro lugares en orden; si `con_chicos`, los cuatro copian cada toque.
func _hacer_la_senal(con_chicos: bool) -> void:
	var frases := ["senal_padre", "senal_hijo", "senal_espiritu", "senal_santo"]
	_palabras = ""
	for i in ORDEN.size():
		_esperando = i
		_titila = -1
		var k: int = await _esperar_toque()
		while k != i:
			_titila = i
			Sonido.efecto("click", -8.0)
			k = await _esperar_toque()
		_esperando = -1
		_titila = -1
		await _mover_mano(puntos[ORDEN[i]])
		_palabras += ("" if _palabras == "" else " ") + _texto(frases[i])
		Sonido.efecto("click", -4.0, 1.0 + i * 0.08)
		if con_chicos:
			var col: int = COLUMNA[ORDEN[i]]
			_cuadro_chicos = [col, col, col, COLUMNA[ORDEN[maxi(i - 1, 0)]] if i > 0 else 0]
		await get_tree().create_timer(0.35).timeout
	if con_chicos:
		await get_tree().create_timer(0.4).timeout
		_cuadro_chicos[3] = COLUMNA[ORDEN[3]]     # la chiquita llega al final
	await get_tree().create_timer(0.5).timeout
	_mano_tocando = false
	_palabras = ""


## Los chicos la hacen solos: los dos primeros bien, el tercero en espejo, la cuarta atrasada.
func _los_chicos_solos() -> void:
	var bien := [1, 2, 4, 3]
	var espejo := [1, 2, 3, 4]
	for paso in 5:
		var c := [0, 0, 0, 0]
		if paso < 4:
			c[0] = bien[paso]
			c[1] = bien[paso]
			c[2] = espejo[paso]
		c[3] = bien[maxi(paso - 1, 0)] if paso > 0 else 0
		_cuadro_chicos = c
		Sonido.efecto("click", -10.0, 1.3)
		await get_tree().create_timer(0.7).timeout
	_cuadro_chicos = [0, 0, 0, 0]


func _esperar_toque() -> int:
	if zona and zona.es_bot:
		await get_tree().create_timer(0.35).timeout
		if _esperando == 0 and not zona.flags.get("foto_senal", false):
			zona.flags["foto_senal"] = true
			await zona.bot_foto("c2_02_senal")
		return _esperando
	return await _toco


func _mover_mano(destino: Vector2) -> void:
	_mano_tocando = false
	var tw := create_tween()
	tw.tween_property(self, "_mano", destino, 0.25).set_trans(Tween.TRANS_SINE)
	await tw.finished
	_mano_tocando = true


func _input_lienzo(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if _esperando < 0 or Dialogo.activo:
			return
		var mejor := -1
		var dist := 22.0
		for i in ORDEN.size():
			var d: float = puntos[ORDEN[i]].distance_to(event.position)
			if d < dist:
				dist = d
				mejor = i
		if mejor >= 0:
			_toco.emit(mejor)


func _unhandled_key_input(event: InputEvent) -> void:
	# Con el teclado: Espacio toca el que va.
	if event.pressed and not event.echo and event.is_action("accion") and _esperando >= 0 and not Dialogo.activo:
		_toco.emit(_esperando)
		get_viewport().set_input_as_handled()


# --- Dibujo ----------------------------------------------------------------------------------

func _dibujar() -> void:
	var c := _lienzo
	c.draw_style_box(Ui.estilo_papel(false, 10), PANEL)
	# Rena.
	if _img_rena:
		c.draw_texture(_img_rena, RENA_EN)
	else:
		c.draw_rect(Rect2(RENA_EN, Vector2(112, 128)), Color(0.85, 0.75, 0.6))
	# Los lugares donde va la mano: un brillito; el que va (o el que titila) late.
	for i in ORDEN.size():
		var p: Vector2 = puntos[ORDEN[i]]
		var a := 0.35
		if i == _titila:
			a = 0.5 + 0.5 * absf(sin(_t * 9.0))
		elif _esperando >= 0:
			a = 0.45 + 0.15 * sin(_t * 3.0 + i)
		else:
			a = 0.0
		if a > 0.0:
			c.draw_circle(p, 5.0, Color(1, 0.9, 0.5, a * 0.5))
			c.draw_circle(p, 2.0, Color(1, 1, 0.85, a))
	# La mano.
	if _img_mano:
		c.draw_texture_rect_region(_img_mano, Rect2(_mano - Vector2(8, 8), Vector2(16, 16)),
			Rect2(16 if _mano_tocando else 0, 0, 16, 16))
	else:
		c.draw_circle(_mano, 5.0, Color(0.95, 0.78, 0.65))
	# Los chicos (2×2).
	for k in 4:
		var esq := CHICOS_EN + Vector2((k % 2) * 46, (k / 2) * 62)
		if _img_chicos:
			c.draw_texture_rect_region(_img_chicos, Rect2(esq, Vector2(40, 48)), Rect2(_cuadro_chicos[k] * 40, k * 48, 40, 48))
		else:
			c.draw_rect(Rect2(esq, Vector2(40, 48)), Color(0.7, 0.55, 0.45))
			c.draw_string(ThemeDB.fallback_font, esq + Vector2(4, 20), str(_cuadro_chicos[k]), HORIZONTAL_ALIGNMENT_LEFT, -1, 10)
	# Las palabras que se van diciendo.
	if _palabras != "":
		c.draw_string(ThemeDB.fallback_font, Vector2(PANEL.position.x + 14, PANEL.end.y - 12), _palabras,
			HORIZONTAL_ALIGNMENT_LEFT, PANEL.size.x - 28, 10, Color(0.35, 0.2, 0.15))
	elif _esperando >= 0:
		c.draw_string(ThemeDB.fallback_font, Vector2(PANEL.position.x + 14, PANEL.end.y - 12), _texto("senal_pista"),
			HORIZONTAL_ALIGNMENT_LEFT, PANEL.size.x - 28, 9, Color(0.45, 0.3, 0.25, 0.8))
