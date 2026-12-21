extends CanvasLayer
## "¿Y vos? ¿Te animás?": Rena pinta en el atril del taller del pintor de Areco (💡: Oco pidió un juego de
## pintar, 21/12). El pintor le pide tres cosas (a Oco, a Duna y lo que ella quiera) y las comenta. Cada
## pintura queda guardada en la partida (`Estado.guardar_pintura`) y después se ve en el atril del cuarto.
## Mientras tanto Oco también dibuja, al lado, y le sale mal (Oco, 21/12): a Rena ("Perdón, soy muy malo,
## te prometo que sos más linda que esto"), a Kipper (su beagle) mientras ella pinta a Duna, y el escudo de
## San Lorenzo en la última, donde el pintor descubre que también es cuervo.
##
##   - Paleta de colores a la izquierda; a la derecha, pincel chico/mediano/grande, balde (rellenar),
##     goma, deshacer y "listo". El lienzo es de 160x112 píxeles. Ctrl+Z deshace.
##
##     var r := await JuegoPintar.jugar(zona)
##     # r = {"pinturas": 3}
##
## Arte: arte/escenarios/areco/objetos/ (atril, paleta, íconos); si falta, se dibuja provisorio.
## Textos: dialogos/areco.txt (sección textos: pintar_*, y la lista pintor_comenta).

signal terminado(resultado: Dictionary)
signal _listo

const ARTE := "res://arte/escenarios/areco/objetos/"
const ANCHO := 160
const ALTO := 112
const BLANCO := Color("#fffdf6")             ## el lienzo (igual al de atril_lienzo.png)
## Los encargos del pintor: [clave del pedido, clave del título con que se guarda, el dibujo de Oco de ese
## rato, la escena que va después (dialogos/areco.txt)].
const ENCARGOS := [["pintar_pide_oco", "pintar_titulo_oco", "oco_dibuja_rena", "oco_dibujo_1"],
	["pintar_pide_duna", "pintar_titulo_duna", "oco_dibuja_kipper", "oco_dibujo_2"],
	["pintar_pide_libre", "pintar_titulo_libre", "oco_dibuja_sanlorenzo", "oco_dibujo_3"]]
const COLORES := ["#2e1f1f", "#fffdf6", "#c8402e", "#ec8a2e", "#f4cf47", "#8cbf4a", "#2f7a3a", "#6cc3ea",
	"#2c5aa8", "#8a52a8", "#f2a0b8", "#8d5a3b", "#eec29a", "#9a9aa2"]
const TAMANOS := [0, 1, 3]                  ## radio del pincel: 1, 3 y 7 píxeles

var lienzo: Image
var _tex: ImageTexture
var _deshacer: Array = []
var _color := Color("#2e1f1f")
var _tamano := 1
var _herramienta := "pincel"               ## pincel, balde, goma
var _pintando := false
var _ultimo := Vector2i(-1, -1)
var _activo := false
var _encargo := 0
var _guardadas := 0
var _lienzo_pos := Vector2(160, 52)        ## esquina del lienzo en pantalla (el arte puede decir otra)
var _atril_pos := Vector2(-1, -1)
var _paleta_pos := Vector2(-1, -1)
var _paleta: Array = []                    ## [{pos, color}]
var _botones: Array = []                   ## [{rect, accion, img}]
var _img := {}
var _lienzo_c: Control
var _cartel: Label
var _pista: Label
var _t := 0.0
var _comparar := -1                         ## mostrando lo de Rena al lado del dibujo de Oco
var _rena_tex: ImageTexture


static func jugar(padre: Node) -> Dictionary:
	var j = load("res://scripts/zonas/areco/pintar.gd").new()
	padre.add_child(j)
	var r: Dictionary = await j.terminado
	j.queue_free()
	return r


func _texto(k: String) -> String:
	return Guion.texto("areco/textos", k)


func _ready() -> void:
	layer = 10
	_cargar_arte()
	lienzo = Image.create(ANCHO, ALTO, false, Image.FORMAT_RGBA8)
	lienzo.fill(BLANCO)
	_tex = ImageTexture.create_from_image(lienzo)
	_lienzo_c = Control.new()
	_lienzo_c.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo_c.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo_c.draw.connect(_dibujar)
	_lienzo_c.gui_input.connect(_entrada)
	add_child(_lienzo_c)
	_cartel = Ui.etiqueta("", 12, Color(1, 0.95, 0.82))
	_cartel.add_theme_color_override("font_outline_color", Color(0.25, 0.12, 0.08))
	_cartel.add_theme_constant_override("outline_size", 5)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(480, 20)
	_cartel.position = Vector2(0, 14)
	add_child(_cartel)
	_pista = Ui.etiqueta(_texto("pintar_pista"), 8, Color(1, 0.95, 0.85, 0.9))
	_pista.add_theme_color_override("font_outline_color", Color(0.2, 0.1, 0.08))
	_pista.add_theme_constant_override("outline_size", 4)
	_pista.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pista.size = Vector2(480, 12)
	_pista.position = Vector2(0, 252)
	add_child(_pista)
	_armar_controles()
	_jugar()


func _cargar_arte() -> void:
	for n in ["atril_lienzo", "paleta", "pincel_chico", "pincel_mediano", "pincel_grande", "balde", "goma",
			"deshacer", "listo", "cursor_pincel", "fondo_pintar", "oco_dibuja_rena", "oco_dibuja_kipper",
			"oco_dibuja_sanlorenzo"]:
		var ruta: String = ARTE + n + ".png"
		_img[n] = load(ruta) if ResourceLoader.exists(ruta) else null
	var taller := "res://arte/escenarios/areco/taller.png"
	_img["taller"] = load(taller) if ResourceLoader.exists(taller) else null
	# Anclas del arte (si están): dónde va el lienzo dentro del atril, y los colores de la paleta.
	if FileAccess.file_exists(ARTE + "objetos.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "objetos.json"))
		if d is Dictionary:
			if d.has("lienzo_pantalla"):
				_lienzo_pos = Vector2(d.lienzo_pantalla[0], d.lienzo_pantalla[1])
			if d.has("atril_pantalla"):
				_atril_pos = Vector2(d.atril_pantalla[0], d.atril_pantalla[1])
			if d.has("paleta_esquina"):
				_paleta_pos = Vector2(d.paleta_esquina[0], d.paleta_esquina[1])
			if d.has("paleta_pantalla"):
				for m in d.paleta_pantalla:
					_paleta.append({"pos": Vector2(m[0], m[1]), "color": Color(String(m[2]))})


func _armar_controles() -> void:
	if _paleta.is_empty():
		# Provisorio: dos columnas de manchas a la izquierda del lienzo.
		for i in COLORES.size():
			_paleta.append({"pos": Vector2(96 + (i % 2) * 22, 66 + (i / 2) * 18), "color": Color(COLORES[i])})
	var x := _lienzo_pos.x + ANCHO + 26
	var acciones := [["pincel_chico", "chico"], ["pincel_mediano", "mediano"], ["pincel_grande", "grande"],
		["balde", "balde"], ["goma", "goma"], ["deshacer", "deshacer"], ["listo", "listo"]]
	for i in acciones.size():
		var y := _lienzo_pos.y + 2 + i * 26 + (6 if i == 6 else 0)
		_botones.append({"rect": Rect2(x, y, 24, 24), "accion": acciones[i][1], "img": acciones[i][0]})


# --- El juego --------------------------------------------------------------------------------------------

func _jugar() -> void:
	await get_tree().process_frame
	for i in ENCARGOS.size():
		_encargo = i
		lienzo.fill(BLANCO)
		_tex.update(lienzo)
		_deshacer.clear()
		_cartel.text = "%s  (%d/%d)" % [_texto(ENCARGOS[i][0]), i + 1, ENCARGOS.size()]
		_activo = true
		if Dialogo.auto_avance:
			_bot_pintar()
		await _listo
		_activo = false
		Estado.guardar_pintura(_texto(ENCARGOS[i][1]), lienzo.duplicate(), "areco")
		_guardadas += 1
		Sonido.efecto("campanita")
		# Lo de Rena al lado de lo que dibujó Oco mientras tanto.
		_rena_tex = ImageTexture.create_from_image(lienzo.duplicate())
		_comparar = i
		_cartel.text = ""
		_pista.visible = false
		await get_tree().create_timer(0.8).timeout
		if Dialogo.auto_avance:
			var z = get_parent()
			if z != null and z.has_method("bot_foto"):
				await z.bot_foto("areco_comparar_%d" % (i + 1))
		await Guion.correr("areco/" + ENCARGOS[i][3], null)
		if i < 2:
			await Dialogo.decir(_texto("nombre_pintor"), Guion.siguiente("areco/pintor_comenta"))
		_comparar = -1
		_pista.visible = true
	_cartel.text = ""
	await Dialogo.decir(_texto("nombre_pintor"), _texto("pintar_guardadas"))
	terminado.emit({"pinturas": _guardadas})


func _lienzo_rect() -> Rect2:
	return Rect2(_lienzo_pos, Vector2(ANCHO, ALTO))


func _entrada(event: InputEvent) -> void:
	if not _activo:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_apretar(event.position)
		else:
			_pintando = false
	elif event is InputEventMouseMotion and _pintando:
		_trazo(_a_lienzo(event.position))
	_lienzo_c.queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if _activo and event is InputEventKey and event.pressed and event.keycode == KEY_Z and event.ctrl_pressed:
		_deshacer_uno()


func _apretar(p: Vector2) -> void:
	for m in _paleta:
		if p.distance_to(m.pos) < 9.0:
			_color = m.color
			if _herramienta == "goma":
				_herramienta = "pincel"
			Sonido.efecto("click", -6.0)
			return
	for b in _botones:
		if b.rect.has_point(p):
			_accion(b.accion)
			return
	if _lienzo_rect().has_point(p):
		_guardar_para_deshacer()
		var q := _a_lienzo(p)
		if _herramienta == "balde":
			_rellenar(q, _color)
			_tex.update(lienzo)
			Sonido.efecto("pop", -6.0, 0.8)
			return
		_pintando = true
		_ultimo = Vector2i(-1, -1)
		_trazo(q)


func _accion(a: String) -> void:
	Sonido.efecto("click", -4.0)
	match a:
		"chico", "mediano", "grande":
			_tamano = ["chico", "mediano", "grande"].find(a)
			if _herramienta != "goma":
				_herramienta = "pincel"
		"balde": _herramienta = "balde"
		"goma": _herramienta = "goma"
		"deshacer": _deshacer_uno()
		"listo": _terminar_pintura()


func _terminar_pintura() -> void:
	# Un lienzo en blanco no se guarda: el pintor la anima.
	var pintados := 0
	for y in range(0, ALTO, 2):
		for x in range(0, ANCHO, 2):
			if lienzo.get_pixel(x, y) != BLANCO:
				pintados += 1
	if pintados < 12:
		_activo = false
		await Dialogo.decir(_texto("nombre_pintor"), _texto("pintar_vacio"))
		_activo = true
		return
	_listo.emit()


func _a_lienzo(p: Vector2) -> Vector2i:
	var q := (p - _lienzo_pos).floor()
	return Vector2i(int(q.x), int(q.y))


func _guardar_para_deshacer() -> void:
	_deshacer.append(lienzo.duplicate())
	if _deshacer.size() > 25:
		_deshacer.pop_front()


func _deshacer_uno() -> void:
	if _deshacer.is_empty():
		return
	lienzo = _deshacer.pop_back()
	_tex.update(lienzo)
	_lienzo_c.queue_redraw()


## Una línea de pincel desde el último punto (para que los trazos rápidos no queden cortados).
func _trazo(q: Vector2i) -> void:
	var col := BLANCO if _herramienta == "goma" else _color
	var r: int = TAMANOS[_tamano] if _herramienta != "goma" else TAMANOS[_tamano] + 1
	if _ultimo.x < 0:
		_punto(q, r, col)
	else:
		var d := maxi(absi(q.x - _ultimo.x), absi(q.y - _ultimo.y))
		for i in d + 1:
			var u := float(i) / maxf(1.0, float(d))
			_punto(Vector2i(roundi(lerpf(_ultimo.x, q.x, u)), roundi(lerpf(_ultimo.y, q.y, u))), r, col)
	_ultimo = q
	_tex.update(lienzo)


func _punto(q: Vector2i, r: int, col: Color) -> void:
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			if dx * dx + dy * dy > r * r + r:
				continue
			var x := q.x + dx
			var y := q.y + dy
			if x >= 0 and y >= 0 and x < ANCHO and y < ALTO:
				lienzo.set_pixel(x, y, col)


## El balde: rellena la mancha del mismo color.
func _rellenar(q: Vector2i, col: Color) -> void:
	if q.x < 0 or q.y < 0 or q.x >= ANCHO or q.y >= ALTO:
		return
	var viejo := lienzo.get_pixel(q.x, q.y)
	if viejo.is_equal_approx(col):
		return
	var pila: Array[Vector2i] = [q]
	while not pila.is_empty():
		var p: Vector2i = pila.pop_back()
		if p.x < 0 or p.y < 0 or p.x >= ANCHO or p.y >= ALTO:
			continue
		if not lienzo.get_pixel(p.x, p.y).is_equal_approx(viejo):
			continue
		lienzo.set_pixel(p.x, p.y, col)
		pila.append(Vector2i(p.x + 1, p.y))
		pila.append(Vector2i(p.x - 1, p.y))
		pila.append(Vector2i(p.x, p.y + 1))
		pila.append(Vector2i(p.x, p.y - 1))


# --- Dibujo ----------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	_lienzo_c.queue_redraw()


func _dibujar() -> void:
	var c := _lienzo_c
	var f := ThemeDB.fallback_font
	# El taller de fondo, oscurecido; o un fondo cálido.
	if _img.fondo_pintar:
		c.draw_texture(_img.fondo_pintar, Vector2.ZERO)
	elif _img.taller:
		c.draw_texture(_img.taller, Vector2.ZERO, Color(0.45, 0.4, 0.38))
	else:
		c.draw_rect(Rect2(0, 0, 480, 270), Color(0.32, 0.2, 0.16))
	# El atril con el lienzo.
	if _img.atril_lienzo and _atril_pos != Vector2(-1, -1):
		c.draw_texture(_img.atril_lienzo, _atril_pos)
	else:
		var r := _lienzo_rect()
		c.draw_rect(Rect2(r.position + Vector2(-8, -8), r.size + Vector2(16, 16)), Color(0.55, 0.36, 0.2))
		c.draw_rect(Rect2(r.get_center().x - 3, r.end.y + 8, 6, 60), Color(0.5, 0.32, 0.18))
	c.draw_texture(_tex, _lienzo_pos)
	# La paleta.
	if _img.paleta and _paleta_pos != Vector2(-1, -1):
		c.draw_texture(_img.paleta, _paleta_pos)
	else:
		c.draw_rect(Rect2(84, 56, 48, 136), Color(0.72, 0.52, 0.32))
		for m in _paleta:
			c.draw_circle(m.pos, 7.0, Color(0.25, 0.15, 0.1))
			c.draw_circle(m.pos, 6.0, m.color)
	for m in _paleta:
		if m.color.is_equal_approx(_color) and _herramienta != "goma":
			c.draw_arc(m.pos, 9.0, 0, TAU, 24, Color(1, 1, 1, 0.9), 1.5)
	# Las herramientas.
	for b in _botones:
		var elegido: bool = (b.accion == ["chico", "mediano", "grande"][_tamano] and _herramienta == "pincel") \
			or b.accion == _herramienta
		c.draw_rect(b.rect, Color(1, 0.94, 0.8, 0.95 if elegido else 0.7))
		c.draw_rect(b.rect, Color(0.4, 0.25, 0.15), false, 1.0)
		var tex: Texture2D = _img.get(b.img)
		if tex:
			c.draw_texture(tex, (b.rect.get_center() - tex.get_size() / 2.0).round())
		else:
			var etiqueta: String = {"chico": "·", "mediano": "•", "grande": "●", "balde": "B", "goma": "G", "deshacer": "↶",
				"listo": "✓"}[b.accion]
			c.draw_string(f, b.rect.position + Vector2(0, 16), etiqueta, HORIZONTAL_ALIGNMENT_CENTER, 24, 12,
				Color(0.35, 0.2, 0.12))
		if elegido and b.accion != "listo":
			c.draw_rect(b.rect.grow(2), Color(1, 0.85, 0.3), false, 1.5)
	if _comparar >= 0:
		_dibujar_comparacion(c, f)
		return
	# El pincel sobre el lienzo (una guía del tamaño).
	var m2 := c.get_local_mouse_position()
	if _activo and _lienzo_rect().has_point(m2) and _herramienta != "balde":
		var r2: int = TAMANOS[_tamano] + (1 if _herramienta == "goma" else 0)
		c.draw_arc(m2, r2 + 1.0, 0, TAU, 16, Color(0.2, 0.12, 0.1, 0.7), 1.0)


## Los dos dibujos, uno al lado del otro: el de Rena y el de Oco.
func _dibujar_comparacion(c: Control, f: Font) -> void:
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.08, 0.05, 0.04, 0.75))
	var hojas := [[Vector2(52, 60), _rena_tex, _texto("pintar_de_rena")],
		[Vector2(268, 60), _img.get(ENCARGOS[_comparar][2]), _texto("pintar_de_oco")]]
	for h in hojas:
		var pos: Vector2 = h[0]
		var r := Rect2(pos, Vector2(ANCHO, ALTO))
		c.draw_rect(r.grow(5), Color(0.5, 0.33, 0.2))
		c.draw_rect(r.grow(3), Color(0.78, 0.6, 0.38))
		if h[1]:
			c.draw_texture(h[1], pos)
		else:
			# Provisorio: unos garabatos.
			c.draw_rect(r, BLANCO)
			for k in 14:
				var a := Vector2(pos.x + 20 + (k * 37) % 120, pos.y + 20 + (k * 53) % 70)
				c.draw_line(a, a + Vector2(18, (k % 3) * 9 - 9), Color(0.3, 0.3, 0.6), 2.0)
		c.draw_string_outline(f, pos + Vector2(0, ALTO + 18), h[2], HORIZONTAL_ALIGNMENT_CENTER, ANCHO, 10, 4,
			Color(0.15, 0.08, 0.05))
		c.draw_string(f, pos + Vector2(0, ALTO + 18), h[2], HORIZONTAL_ALIGNMENT_CENTER, ANCHO, 10, Color(1, 0.95, 0.85))


# --- Bot -------------------------------------------------------------------------------------------------

func _bot_pintar() -> void:
	await get_tree().create_timer(0.4).timeout
	# Un cielo, un pasto, un sol y una figurita: algo que se vea como pintura.
	_guardar_para_deshacer()
	_color = Color("#6cc3ea")
	_rellenar(Vector2i(5, 5), _color)
	_tamano = 2
	_color = Color("#8cbf4a")
	for x in range(0, ANCHO, 3):
		_ultimo = Vector2i(-1, -1)
		_trazo(Vector2i(x, ALTO - 12 + (x % 7)))
		_trazo(Vector2i(x, ALTO - 1))
	_color = Color("#f4cf47")
	_ultimo = Vector2i(-1, -1)
	for a in 12:
		_trazo(Vector2i(130 + int(cos(a * 0.5) * 6), 22 + int(sin(a * 0.5) * 6)))
	_color = Color(COLORES[(2 + _encargo * 3) % COLORES.size()])
	_tamano = 1
	_ultimo = Vector2i(-1, -1)
	for i in 40:
		_trazo(Vector2i(60 + int(sin(i * 0.3) * 18), 40 + i))
	_tex.update(lienzo)
	await get_tree().create_timer(0.6).timeout
	var z = get_parent()
	if z != null and z.has_method("bot_foto"):
		await z.bot_foto("areco_pintando_%d" % (_encargo + 1))
	_listo.emit()
