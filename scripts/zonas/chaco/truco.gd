class_name Truco
extends CanvasLayer
## Una mano de truco, mano a mano con Santi, en la mesa del patio del colegio (el rato de relax de
## Chaco 1). Corta y sin consecuencias: si se pierde, "revancha cuando quieras".
##
##     var gano: bool = await Truco.jugar(zona)
##
## Reglas, simplificadas: tres bazas; gana la mano quien gana dos. Santi tira primero en cada baza y
## Rena contesta con una de sus cartas. En cualquier momento se puede cantar "¡Truco!": Santi siempre
## quiere retruco, y Rena elige "Quiero" o "¡Quiero vale cuatro!". El orden de las cartas es el del
## truco argentino (`valor()`).
## Las cartas: arte/escenarios/chaco/cartas.png (cuadros de 24×36, ver CUADRO). Textos: chaco/textos.

signal terminado(gano: bool)
signal _jugo(i: int)

const ARTE := "res://arte/escenarios/chaco/cartas.png"
const ANCHO := 24
const ALTO := 36
const MANTEL := Rect2(96, 10, 288, 178)
## Cuadro de cada carta en cartas.png (0 es el dorso).
const CUADRO := {"1e": 1, "3c": 2, "4o": 3, "7o": 4, "2b": 5, "11c": 6, "1b": 7, "7e": 8}
const MANO_RENA := ["1e", "3c", "4o"]
const MANO_SANTI := ["2b", "7o", "11c"]   ## en el orden en que las tira
const PALOS := {"e": "espada", "b": "basto", "o": "oro", "c": "copa"}

var zona
var _img: Texture2D = null
var _lienzo: Control
var _boton_truco: Button
var _mano_rena: Array = MANO_RENA.duplicate()
var _mesa_santi := ""                    ## lo que tiró Santi en esta baza
var _mesa_rena := ""
var _bazas: Array = []                   ## "rena" / "santi", una por baza jugada
var _vale := 1                           ## puntos que vale la mano
var _cantado := false
var _puede_jugar := false
var _santi_quedan := 3
var _sobre := -1                         ## la carta de Rena que tiene el mouse encima
var _t := 0.0


static func jugar(z) -> bool:
	var t := Truco.new()
	t.zona = z
	z.add_child(t)
	var g: bool = await t.terminado
	return g


## El orden del truco: ancho de espada, ancho de basto, siete de espada, siete de oro, treses, doses,
## anchos falsos, reyes, caballos, sotas, sietes falsos, seis, cincos, cuatros.
static func valor(carta: String) -> int:
	match carta:
		"1e": return 14
		"1b": return 13
		"7e": return 12
		"7o": return 11
	var n := int(carta.left(-1))
	match n:
		3: return 10
		2: return 9
		1: return 8
		12: return 7
		11: return 6
		10: return 5
		7: return 4
		6: return 3
		5: return 2
	return 1


static func nombre_carta(carta: String) -> String:
	var n := carta.left(-1)
	return "%s de %s" % [n, PALOS[carta.right(1)]]


func _ready() -> void:
	layer = 11
	if ResourceLoader.exists(ARTE):
		_img = load(ARTE)
	var fondo := ColorRect.new()
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	fondo.color = Color(0.1, 0.05, 0.03, 0.55)
	add_child(fondo)
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_input_lienzo)
	add_child(_lienzo)
	_boton_truco = Ui.boton(Guion.texto("chaco/textos", "truco_cantar"), 10)
	Ui.tono_boton(_boton_truco, "rosa")
	_boton_truco.position = Vector2(MANTEL.end.x - 58, MANTEL.end.y - 30)
	_boton_truco.pressed.connect(_cantar_truco)
	_boton_truco.visible = false
	add_child(_boton_truco)
	_jugar()


func _process(delta: float) -> void:
	_t += delta
	_lienzo.queue_redraw()


# --- La mano ---------------------------------------------------------------------------------

func _jugar() -> void:
	await _santi(Guion.texto("chaco/textos", "truco_empieza"))
	for i in 3:
		_mesa_rena = ""
		_mesa_santi = MANO_SANTI[i]
		_santi_quedan -= 1
		Sonido.efecto("click")
		await get_tree().create_timer(0.35).timeout
		_puede_jugar = true
		_boton_truco.visible = not _cantado
		var k: int = await _turno_rena()
		_puede_jugar = false
		_boton_truco.visible = false
		_mesa_rena = _mano_rena[k]
		_mano_rena.remove_at(k)
		Sonido.efecto("click")
		await get_tree().create_timer(0.5).timeout
		var gana := "rena" if valor(_mesa_rena) > valor(_mesa_santi) else "santi"
		_bazas.append(gana)
		Efectos.texto_flotante(self, Vector2(240, 60), "✓" if gana == "rena" else "✗",
			Color(0.5, 0.9, 0.5) if gana == "rena" else Color(1, 0.6, 0.5))
		if gana == "rena" and _mesa_rena == "1e":
			await _santi(Guion.texto("chaco/textos", "truco_ancho"))
		await get_tree().create_timer(0.7).timeout
		if _bazas.count("rena") >= 2 or _bazas.count("santi") >= 2:
			break
	var gano := _bazas.count("rena") >= 2
	if gano:
		Sonido.efecto("brillo")
		Efectos.confeti(self, Vector2(240, 80))
	await _santi(Guion.texto("chaco/textos", "truco_gano" if gano else "truco_perdio").replace("{puntos}", str(_vale)))
	terminado.emit(gano)
	queue_free()


## Espera a que Rena tire una carta (o que cante truco en el medio). Devuelve el índice de la carta.
func _turno_rena() -> int:
	if zona.es_bot:
		await get_tree().create_timer(0.4).timeout
		if not _cantado:
			await zona.bot_foto("ch07_truco")
			await _cantar_truco()
		return _eleccion_del_bot()
	return await _jugo


## Bien jugado: con lo justo para ganar la baza; si no se puede, la más baja.
func _eleccion_del_bot() -> int:
	var mejor := -1
	for k in _mano_rena.size():
		if valor(_mano_rena[k]) > valor(_mesa_santi) and (mejor < 0 or valor(_mano_rena[k]) < valor(_mano_rena[mejor])):
			mejor = k
	if mejor >= 0:
		return mejor
	var baja := 0
	for k in _mano_rena.size():
		if valor(_mano_rena[k]) < valor(_mano_rena[baja]):
			baja = k
	return baja


func _cantar_truco() -> void:
	if _cantado:
		return
	_cantado = true
	_boton_truco.visible = false
	var antes := _puede_jugar
	_puede_jugar = false
	await Dialogo.decir("Rena", Guion.texto("chaco/textos", "truco_cantar"))
	await _santi(Guion.texto("chaco/textos", "truco_retruco"))
	var i: int = await Dialogo.elegir([Guion.texto("chaco/textos", "truco_quiero"),
		Guion.texto("chaco/textos", "truco_vale_cuatro")], "Rena")
	_vale = 3 if i == 0 else 4
	if i == 1:
		await _santi(Guion.texto("chaco/textos", "truco_quiero_santi"))
	_puede_jugar = antes


func _santi(texto: String) -> void:
	await Dialogo.decir("Santi", texto)


func _input_lienzo(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_sobre = _carta_en(event.position)
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var k := _carta_en(event.position)
		if k >= 0 and _puede_jugar and not Dialogo.activo:
			_jugo.emit(k)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and not event.echo and _puede_jugar and not Dialogo.activo:
		var k: int = event.keycode - KEY_1
		if k >= 0 and k < _mano_rena.size():
			_jugo.emit(k)
			get_viewport().set_input_as_handled()


# --- Dibujo ----------------------------------------------------------------------------------

## Dónde va la carta k de la mano de Rena (abajo, grandes).
func _rect_mano(k: int) -> Rect2:
	var n := _mano_rena.size()
	var x0 := 240.0 - (n * 52.0 - 4.0) / 2.0
	var r := Rect2(x0 + k * 52.0, MANTEL.end.y - 80.0, ANCHO * 2.0, ALTO * 2.0)
	if k == _sobre and _puede_jugar:
		r.position.y -= 5.0
	return r


func _carta_en(p: Vector2) -> int:
	for k in _mano_rena.size():
		if _rect_mano(k).grow(1).has_point(p):
			return k
	return -1


func _dibujar() -> void:
	var c := _lienzo
	# El mantel de hule a cuadritos, gastado, con el mate y los porotos para anotar.
	c.draw_rect(MANTEL.grow(3), Color("#4a2f2a"))
	c.draw_rect(MANTEL, Color(0.93, 0.9, 0.84))
	var lado := 12.0
	for yy in int(MANTEL.size.y / lado) + 1:
		for xx in int(MANTEL.size.x / lado) + 1:
			if (xx + yy) % 2 == 0:
				var r := Rect2(MANTEL.position + Vector2(xx, yy) * lado, Vector2(lado, lado)).intersection(MANTEL)
				c.draw_rect(r, Color(0.78, 0.36, 0.32, 0.55))
	c.draw_rect(Rect2(MANTEL.position + Vector2(10, 8), Vector2(14, 16)), Color(0.55, 0.38, 0.22))   # el mate
	c.draw_rect(Rect2(MANTEL.position + Vector2(12, 6), Vector2(10, 4)), Color(0.4, 0.6, 0.3))
	c.draw_rect(Rect2(MANTEL.position + Vector2(20, 0), Vector2(2, 10)), Color(0.75, 0.75, 0.78))      # la bombilla
	# Los porotos: los puntos que vale la mano.
	for i in _vale:
		c.draw_circle(MANTEL.position + Vector2(14 + i * 7, 32), 2.5, Color(0.92, 0.88, 0.78))
		c.draw_circle(MANTEL.position + Vector2(14 + i * 7, 32), 2.5, Color(0.45, 0.3, 0.2), false, 1.0)
	# Las cartas de Santi (boca abajo, arriba a la derecha).
	for i in _santi_quedan:
		_carta(c, "", Rect2(MANTEL.end.x - 70 + i * 14, MANTEL.position.y + 6, ANCHO, ALTO), -0.08 + i * 0.08)
	# Las bazas ganadas, como puntitos.
	for i in _bazas.size():
		var col := Color(0.35, 0.7, 0.4) if _bazas[i] == "rena" else Color(0.8, 0.4, 0.35)
		c.draw_circle(Vector2(MANTEL.position.x + 14, MANTEL.position.y + 50 + i * 12), 4, col)
	# Lo que está en la mesa en esta baza.
	if _mesa_santi != "":
		_carta(c, _mesa_santi, Rect2(188, 36, ANCHO * 2, ALTO * 2), -0.06)
	if _mesa_rena != "":
		_carta(c, _mesa_rena, Rect2(244, 40, ANCHO * 2, ALTO * 2), 0.05)
	# La mano de Rena.
	for k in _mano_rena.size():
		_carta(c, _mano_rena[k], _rect_mano(k), 0.0)
		if _puede_jugar and k == _sobre:
			c.draw_rect(_rect_mano(k).grow(1), Color(1, 0.9, 0.4), false, 1.0)
	if _puede_jugar:
		var pulso := 0.6 + 0.4 * sin(_t * 4.0)
		var e := Guion.texto("chaco/textos", "truco_pista")
		var ancho := ThemeDB.fallback_font.get_string_size(e, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x
		var caja := Rect2(MANTEL.position.x + 40, MANTEL.position.y + 6, ancho + 8, 13)
		c.draw_rect(caja, Color(1, 0.97, 0.88, 0.92))
		c.draw_rect(caja, Color(0.45, 0.3, 0.2), false, 1.0)
		c.draw_string(ThemeDB.fallback_font, caja.position + Vector2(4, 10), e,
			HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(0.35, 0.2, 0.15, pulso))


func _carta(c: Control, carta: String, r: Rect2, giro: float) -> void:
	c.draw_set_transform(r.get_center(), giro, Vector2.ONE)
	var local := Rect2(-r.size / 2.0, r.size)
	c.draw_rect(Rect2(local.position + Vector2(1, 2), local.size), Color(0, 0, 0, 0.25))   # sombrita
	if _img:
		var cuadro: int = CUADRO.get(carta, 0)
		c.draw_texture_rect_region(_img, local, Rect2(cuadro * ANCHO, 0, ANCHO, ALTO))
	else:
		c.draw_rect(local, Color(0.97, 0.95, 0.9) if carta != "" else Color(0.55, 0.25, 0.25))
		c.draw_rect(local, Color(0.3, 0.2, 0.15), false, 1.0)
		if carta != "":
			c.draw_string(ThemeDB.fallback_font, local.position + Vector2(3, 12), carta.left(-1), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(0.2, 0.15, 0.1))
			c.draw_string(ThemeDB.fallback_font, local.position + Vector2(3, 26), PALOS[carta.right(1)], HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.4, 0.3, 0.2))
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
