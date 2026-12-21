extends CanvasLayer
## El pintor de Areco les dibuja a Jesús (pasó: le contaron que eran católicos y les dibujó a Jesús; Oco,
## 21/12). Se ve el dibujo aparecer de a trazos sobre la hoja, con el lápiz que va y viene: primero el
## contorno, después la cara, la barba y el sombreado (el orden lo da `dibujo_jesus_trazos.png`).
##
##     await DibujoJesus.mostrar(zona)

signal terminado

const ARTE := "res://arte/escenarios/areco/objetos/"
const SEGUNDOS := 7.0

var _final: Image
var _orden: Image
var _vista: Image
var _tex: ImageTexture
var _papel := Color("#f3ead6")
var _avance := 0.0
var _hasta := -1                             ## el último orden ya dibujado
var _lapiz := Vector2.ZERO
var _por_umbral := {}                        ## umbral (0..254) -> un píxel de ese momento, para el lápiz
var _cubos: Array = []                       ## orden (0..254) -> los píxeles que se dibujan en ese momento
var _lienzo: Control
var _esquina := Vector2.ZERO
var _escala := 1
var _sonido_t := 0.0
var _terminado := false


static func mostrar(padre: Node) -> void:
	var d = load("res://scripts/zonas/areco/dibujo.gd").new()
	padre.add_child(d)
	await d.terminado
	d.queue_free()


func _ready() -> void:
	layer = 10
	if ResourceLoader.exists(ARTE + "dibujo_jesus.png"):
		_final = (load(ARTE + "dibujo_jesus.png") as Texture2D).get_image()
		_final.convert(Image.FORMAT_RGBA8)
	else:
		_final = _provisorio()
	if ResourceLoader.exists(ARTE + "dibujo_jesus_trazos.png"):
		_orden = (load(ARTE + "dibujo_jesus_trazos.png") as Texture2D).get_image()
		_orden.convert(Image.FORMAT_L8)
	else:
		_orden = Image.create(_final.get_width(), _final.get_height(), false, Image.FORMAT_L8)
		for y in _final.get_height():
			for x in _final.get_width():
				var oscuro := _final.get_pixel(x, y).v < 0.8
				_orden.set_pixel(x, y, Color.from_hsv(0, 0, float(y) / _final.get_height() if oscuro else 1.0))
	_papel = _final.get_pixel(2, 2)
	var hoja: Image = null
	if ResourceLoader.exists(ARTE + "dibujo_jesus_papel.png"):
		hoja = (load(ARTE + "dibujo_jesus_papel.png") as Texture2D).get_image()
		hoja.convert(Image.FORMAT_RGBA8)
	_vista = _final.duplicate()
	_cubos.resize(255)
	for i in 255:
		_cubos[i] = []
	for y in _final.get_height():
		for x in _final.get_width():
			var o := _orden.get_pixel(x, y).r8
			if o < 255:
				_vista.set_pixel(x, y, hoja.get_pixel(x, y) if hoja else _papel)
				_cubos[o].append(Vector2i(x, y))
				var k := o / 8
				if not _por_umbral.has(k) or randf() < 0.02:
					_por_umbral[k] = Vector2(x, y)
	_tex = ImageTexture.create_from_image(_vista)
	_escala = maxi(1, mini(int(220.0 / _final.get_height()), int(300.0 / _final.get_width())))
	_esquina = ((Vector2(480, 250) - Vector2(_final.get_size() * _escala)) / 2.0).round()
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	add_child(_lienzo)


func _provisorio() -> Image:
	var im := Image.create(150, 190, false, Image.FORMAT_RGBA8)
	im.fill(Color("#f3ead6"))
	var tinta := Color("#5a4a3e")
	for a in 200:
		var t := a / 200.0 * TAU
		im.set_pixel(75 + int(cos(t) * 32), 80 + int(sin(t) * 42), tinta)
	for y in range(60, 170):
		im.set_pixel(40 + (y % 3), y, tinta)
		im.set_pixel(110 - (y % 3), y, tinta)
	return im


func _process(delta: float) -> void:
	if _terminado:
		return
	_avance = minf(1.0, _avance + delta / SEGUNDOS)
	var ahora := int(_avance * 254.0)
	if ahora > _hasta:
		var antes := _hasta
		_hasta = ahora
		for o in range(antes + 1, ahora + 1):
			for q in _cubos[o]:
				_vista.set_pixel(q.x, q.y, _final.get_pixel(q.x, q.y))
		_tex.update(_vista)
		var k := ahora / 8
		if _por_umbral.has(k):
			_lapiz = _por_umbral[k]
	_sonido_t -= delta
	if _sonido_t <= 0.0:
		_sonido_t = 0.35
		Sonido.efecto("papel", -14.0, 1.3)
	_lienzo.queue_redraw()
	if _avance >= 1.0:
		_terminado = true
		_terminar()


func _terminar() -> void:
	_tex.update(_final)
	Sonido.efecto("campanita")
	await get_tree().create_timer(1.6).timeout
	var z = get_parent()
	if Dialogo.auto_avance and z != null and z.has_method("bot_foto"):
		await z.bot_foto("areco_jesus")
	terminado.emit()


func _dibujar() -> void:
	var c := _lienzo
	# La mesa de trabajo del pintor, de madera.
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.33, 0.21, 0.13))
	for y in range(0, 270, 14):
		c.draw_rect(Rect2(0, y, 480, 1), Color(0.27, 0.17, 0.1))
	var r := Rect2(_esquina, Vector2(_final.get_size() * _escala))
	c.draw_rect(Rect2(r.position + Vector2(4, 5), r.size), Color(0, 0, 0, 0.3))
	c.draw_texture_rect(_tex, r, false)
	if not _terminado:
		# El lápiz: la punta donde se está dibujando.
		var p := _esquina + _lapiz * _escala + Vector2(sin(Time.get_ticks_msec() / 60.0) * 1.5, 0)
		c.draw_line(p, p + Vector2(22, -30), Color(0.95, 0.75, 0.25), 4.0)
		c.draw_line(p, p + Vector2(4, -6), Color(0.3, 0.25, 0.2), 3.0)
		c.draw_line(p + Vector2(20, -27), p + Vector2(23, -31), Color(0.9, 0.55, 0.6), 4.0)
