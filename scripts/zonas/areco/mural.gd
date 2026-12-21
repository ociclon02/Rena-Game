extends CanvasLayer
## El mural del pintor de Areco (lo primero que les mostró: la historia de San Antonio de Areco; Oco, 21/12).
## En el juego 💡: el mural está en boceto (a lápiz) y Rena lo va pintando con un pincel grande, panel por
## panel, de izquierda a derecha. Cuando un panel toma color, el pintor cuenta ese pedazo de la historia
## (`dialogos/areco.txt`, escenas mural_1 a mural_4). Lo que muestra cada panel es mío: no sabemos qué tenía
## el mural de verdad.
##
##     await JuegoMural.jugar(zona)
##
## Arte: arte/escenarios/areco/mural_boceto.png, mural_color.png (440x200) y mural.json (los paneles).

signal terminado

const ARTE := "res://arte/escenarios/areco/"
const W := 440
const H := 200
const ESQUINA := Vector2(20, 30)
const RADIO := 13
const LISTO := 0.82                         ## con esta parte pintada, el panel se completa solo

var paneles: Array = []                     ## Rect2i dentro del mural
var actual := 0
var _boceto: Image
var _color: Image
var _vista: Image                           ## lo que se ve: boceto, con color donde ya se pintó
var _mascara: PackedByteArray               ## 1 = pintado
var _tex: ImageTexture
var _pintando := false
var _ultimo := Vector2i(-1, -1)
var _ocupado := false
var _brillo := 0.0
var _lienzo: Control
var _cartel: Label
var _chispas: Array = []


static func jugar(padre: Node) -> void:
	var j = load("res://scripts/zonas/areco/mural.gd").new()
	padre.add_child(j)
	await j.terminado
	j.queue_free()


func _texto(k: String) -> String:
	return Guion.texto("areco/textos", k)


func _ready() -> void:
	layer = 10
	_cargar()
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_entrada)
	add_child(_lienzo)
	_cartel = Ui.etiqueta(_texto("mural_pista"), 9, Color(1, 0.95, 0.85))
	_cartel.add_theme_color_override("font_outline_color", Color(0.2, 0.1, 0.08))
	_cartel.add_theme_constant_override("outline_size", 4)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(480, 14)
	_cartel.position = Vector2(0, 244)
	add_child(_cartel)
	if Dialogo.auto_avance:
		_bot()


func _cargar() -> void:
	if ResourceLoader.exists(ARTE + "mural_boceto.png") and ResourceLoader.exists(ARTE + "mural_color.png"):
		_boceto = (load(ARTE + "mural_boceto.png") as Texture2D).get_image()
		_color = (load(ARTE + "mural_color.png") as Texture2D).get_image()
		_boceto.convert(Image.FORMAT_RGBA8)
		_color.convert(Image.FORMAT_RGBA8)
	else:
		_provisorio()
	if FileAccess.file_exists(ARTE + "mural.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "mural.json"))
		var lista = d.get("paneles", d) if d is Dictionary else d
		if lista is Array:
			for p in lista:
				var r: Array = p if p is Array else p.get("rect", [])
				if r.size() == 4:
					paneles.append(Rect2i(int(r[0]), int(r[1]), int(r[2]), int(r[3])))
	if paneles.is_empty():
		for i in 4:
			paneles.append(Rect2i(i * 110, 0, 110, H))
	_vista = _boceto.duplicate()
	_mascara = PackedByteArray()
	_mascara.resize(W * H)
	_tex = ImageTexture.create_from_image(_vista)


func _provisorio() -> void:
	_boceto = Image.create(W, H, false, Image.FORMAT_RGBA8)
	_color = Image.create(W, H, false, Image.FORMAT_RGBA8)
	_boceto.fill(Color("#ece2cc"))
	var tonos := [Color("#5b8fb0"), Color("#e8dcc0"), Color("#c26a3a"), Color("#d9a441")]
	for i in 4:
		_color.fill_rect(Rect2i(i * 110, 0, 110, H), tonos[i])
		for k in 8:
			var y := 20 + k * 22
			_boceto.fill_rect(Rect2i(i * 110 + 10, y, 90, 1), Color("#8a7a66"))
			_color.fill_rect(Rect2i(i * 110 + 10, y, 90, 2), tonos[i].darkened(0.3))


# --- Pintar --------------------------------------------------------------------------------------------

func _entrada(event: InputEvent) -> void:
	if _ocupado:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		_pintando = event.pressed
		_ultimo = Vector2i(-1, -1)
		if event.pressed:
			_pincelada(event.position)
	elif event is InputEventMouseMotion and _pintando:
		_pincelada(event.position)


func _pincelada(p: Vector2) -> void:
	var q := Vector2i((p - ESQUINA).floor())
	if _ultimo.x < 0:
		_mancha(q)
	else:
		var d := maxi(absi(q.x - _ultimo.x), absi(q.y - _ultimo.y))
		for i in range(0, d + 1, 3):
			var u := float(i) / maxf(1.0, float(d))
			_mancha(Vector2i(roundi(lerpf(_ultimo.x, q.x, u)), roundi(lerpf(_ultimo.y, q.y, u))))
		_mancha(q)
	_ultimo = q
	_tex.update(_vista)
	_revisar()


## Pinta un círculo, pero sólo dentro del panel que toca (los demás esperan su turno).
func _mancha(q: Vector2i) -> void:
	var panel: Rect2i = paneles[actual]
	for dy in range(-RADIO, RADIO + 1):
		for dx in range(-RADIO, RADIO + 1):
			var dd := dx * dx + dy * dy
			if dd > RADIO * RADIO:
				continue
			# Borde irregular, como de pincel.
			if dd > (RADIO - 3) * (RADIO - 3) and (q.x + dx * 7 + dy * 13) % 3 == 0:
				continue
			var x := q.x + dx
			var y := q.y + dy
			if not panel.has_point(Vector2i(x, y)):
				continue
			var i := y * W + x
			if _mascara[i] == 0:
				_mascara[i] = 1
				_vista.set_pixel(x, y, _color.get_pixel(x, y))
	if randf() < 0.3:
		_chispas.append({"pos": ESQUINA + Vector2(q), "t": 0.0, "v": Vector2(randf_range(-20, 20), randf_range(-30, -10))})


func _cuanto(panel: Rect2i) -> float:
	var pintados := 0
	var total := 0
	for y in range(panel.position.y, panel.end.y, 4):
		for x in range(panel.position.x, panel.end.x, 4):
			total += 1
			pintados += _mascara[y * W + x]
	return float(pintados) / maxf(1.0, float(total))


func _revisar() -> void:
	if _cuanto(paneles[actual]) >= LISTO:
		_completar()


func _completar() -> void:
	_ocupado = true
	_pintando = false
	var panel: Rect2i = paneles[actual]
	# Lo que falta se pinta solo, de un barrido.
	for x in range(panel.position.x, panel.end.x, 2):
		for y in range(panel.position.y, panel.end.y):
			for k in 2:
				if x + k < panel.end.x:
					var i := y * W + x + k
					if _mascara[i] == 0:
						_mascara[i] = 1
						_vista.set_pixel(x + k, y, _color.get_pixel(x + k, y))
		if x % 24 == 0:
			_tex.update(_vista)
			await get_tree().process_frame
	_tex.update(_vista)
	_brillo = 1.0
	Sonido.efecto("brillo")
	if Dialogo.auto_avance and actual == 1:
		var z = get_parent()
		if z != null and z.has_method("bot_foto"):
			await z.bot_foto("areco_mural")
	await get_tree().create_timer(0.4).timeout
	await Guion.correr("areco/mural_%d" % (actual + 1), null)
	actual += 1
	if actual >= paneles.size():
		await get_tree().create_timer(0.5).timeout
		await Guion.correr("areco/mural_fin", null)
		terminado.emit()
		return
	_ocupado = false


# --- Dibujo --------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_brillo = maxf(0.0, _brillo - delta * 1.5)
	for c in _chispas.duplicate():
		c.t += delta
		c.pos += c.v * delta
		if c.t > 0.5:
			_chispas.erase(c)
	_lienzo.queue_redraw()


func _dibujar() -> void:
	var c := _lienzo
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.2, 0.12, 0.09))
	# Ladrillos de fondo, apenas.
	for y in range(0, 270, 9):
		var corrido := 0 if (y / 9) % 2 == 0 else 12
		for x in range(-24 + corrido, 480, 24):
			c.draw_rect(Rect2(x + 1, y + 1, 22, 7), Color(0.36, 0.18, 0.12))
	var marco := Rect2(ESQUINA, Vector2(W, H))
	c.draw_rect(marco.grow(4), Color(0.12, 0.07, 0.05))
	c.draw_texture(_tex, ESQUINA)
	# Los paneles que esperan, un poco más apagados; el que toca, con un borde que late.
	for i in paneles.size():
		var r := Rect2(Vector2(paneles[i].position) + ESQUINA, Vector2(paneles[i].size))
		if i > actual:
			c.draw_rect(r, Color(0.1, 0.06, 0.04, 0.35))
		elif i == actual and not _ocupado:
			var pulso := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 220.0)
			c.draw_rect(r.grow(-1), Color(1, 0.85, 0.4, 0.35 + 0.4 * pulso), false, 2.0)
	if _brillo > 0.0 and actual < paneles.size():
		var r2 := Rect2(Vector2(paneles[mini(actual, paneles.size() - 1)].position) + ESQUINA,
			Vector2(paneles[mini(actual, paneles.size() - 1)].size))
		c.draw_rect(r2, Color(1, 0.95, 0.75, _brillo * 0.4))
	for ch in _chispas:
		c.draw_rect(Rect2(ch.pos, Vector2(2, 2)), Color(1, 0.88, 0.5, 1.0 - ch.t * 2.0))
	var m := c.get_local_mouse_position()
	if marco.has_point(m) and not _ocupado:
		c.draw_arc(m, RADIO, 0, TAU, 24, Color(1, 0.95, 0.8, 0.6), 1.0)


# --- Bot ----------------------------------------------------------------------------------------------

func _bot() -> void:
	await get_tree().create_timer(0.5).timeout
	while actual < paneles.size() and is_inside_tree():
		if _ocupado:
			await get_tree().process_frame
			continue
		var p: Rect2i = paneles[actual]
		_ultimo = Vector2i(-1, -1)
		for y in range(p.position.y + 8, p.end.y, 18):
			_ultimo = Vector2i(-1, -1)
			_pincelada(ESQUINA + Vector2(p.position.x + 4, y))
			_pincelada(ESQUINA + Vector2(p.end.x - 4, y))
			if _ocupado:
				break
			await get_tree().process_frame
		await get_tree().process_frame
