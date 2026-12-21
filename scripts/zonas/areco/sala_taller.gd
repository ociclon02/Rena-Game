extends "res://scripts/zonas/areco/sala_areco.gd"
## El taller del pintor (Oco, 21/12), en el orden en que pasó: el mural con la historia de Areco, sus obras,
## la carta del Papa Francisco, "somos católicos" y el dibujo de Jesús. Después, el atril (💡: Rena pinta tres
## cosas y Oco dibuja al lado) y el cierre de la zona.

const JuegoMural := preload("res://scripts/zonas/areco/mural.gd")
const JuegoPintar := preload("res://scripts/zonas/areco/pintar.gd")
const DibujoJesus := preload("res://scripts/zonas/areco/dibujo.gd")
const PROVISORIO := {
	"limites": [8, 186, 464, 76],
	"marcas": {"entrada": [30, 236], "mural": [96, 214], "obras": [214, 210], "carta": [314, 210],
		"atril": [400, 222], "pintor": [250, 214]},
}
const OBRAS := ["iglesia", "calle", "jinete", "puente"]
## Los pasos, en orden: [marca de la zona, clave del objetivo].
const PASOS := [["mural", "objetivo_mural"], ["obras", "objetivo_obras"], ["carta", "objetivo_carta"],
	["pintar", "objetivo_pintar"]]

var _pintor: Personaje
var _mural: Bloque
var _obras: Bloque
var _carta: Bloque
var _atril: Bloque


func construir() -> void:
	cargar("taller", PROVISORIO)
	# Dónde está cada cosa en el dibujo (taller.anclas de posiciones.json): [x, y, w, h].
	var anclas: Dictionary = plano.get("anclas", {})
	_mural = _lugar_ancla(anclas.get("mural", [10, 88, 160, 73]), marcas.mural, "boton_mural", _ver_mural)
	_obras = _lugar_ancla([188, 87, 96, 73], marcas.obras, "boton_obras", _ver_obras)
	_carta = _lugar_ancla(anclas.get("carta", [302, 92, 26, 36]), marcas.carta, "boton_carta", _ver_carta)
	_atril = _lugar_ancla([388, 132, 38, 72], marcas.atril + Vector2(-22, 6), "boton_atril", _pintar)
	_pintor = personaje(marcas.pintor, Vector2(12, 22), Color(0.55, 0.35, 0.2), "El pintor", _hablar_pintor)
	if Personaje.tiene_sprites("pintor"):
		_pintor.aspecto = "pintor"
	_pintor.velocidad = 70.0
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, [{"tipo": "polvo", "rect": Rect2(40, 40, 130, 110), "color": Color(1, 0.88, 0.6)}, {"tipo": "polvo", "rect": Rect2(330, 40, 110, 110), "color": Color(1, 0.88, 0.6)}])

func _lugar_ancla(r: Array, llegada: Vector2, clave: String, al_click: Callable) -> Bloque:
	var rect := Rect2(r[0], r[1], r[2], r[3])
	return lugar(rect.get_center(), rect.size, llegada, clave, al_click)


func _process(_delta: float) -> void:
	if zona != null and zona.sala_actual == self:
		fuera_de_obstaculos(zona.rena)
		if zona.oco:
			fuera_de_obstaculos(zona.oco)


func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(punto_entrada(desde) + Vector2(-14, -6))


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("bienvenida", false):
		zona.flags["bienvenida"] = true
		_pintor.ir_a(marcas.mural + Vector2(30, -2))
		await Guion.correr("areco/bienvenida", self)
	zona.hud.set_objetivo(texto_objetivo())


## El paso que toca ahora (0 a 3), o 4 si ya está todo.
func paso() -> int:
	for i in PASOS.size():
		if not zona.flags.get(PASOS[i][0], false):
			return i
	return PASOS.size()


func texto_objetivo() -> String:
	var p := paso()
	return texto(PASOS[p][1]) if p < PASOS.size() else ""


## Si se toca algo antes de tiempo, el pintor lleva al paso que toca (el orden en que pasó).
func _en_orden(cual: int) -> bool:
	var p := paso()
	if cual == p:
		return true
	if cual > p:
		Efectos.burbuja(_pintor, texto(["primero_mural", "primero_obras", "primero_carta", "primero_carta"][p]), 1.6,
			_pintor.tamano.y + 26.0)
	return false


## El pintor camina hasta al lado de lo que va a mostrar y lo señala.
func _pintor_muestra(donde: Vector2) -> void:
	_pintor.pose = ""
	_pintor.ir_a(donde + Vector2(26, -2))
	var t := 0.0
	while _pintor.moviendose and t < 3.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	_pintor.mirando = -1.0
	_pintor.direccion = "derecha"
	if Personaje.hoja("pintor", "muestra", "derecha") != null:
		_pintor.pose = "muestra_derecha"


func _ver_mural() -> void:
	if not _en_orden(0):
		return
	zona.bloqueado = true
	await _pintor_muestra(marcas.mural)
	await zona.fundir(1.0, 0.4)
	zona.fundir(0.0, 0.4)                    # aclara sobre el mural (que se agrega en este mismo cuadro)
	await JuegoMural.jugar(zona)
	_terminar_paso("mural")


func _ver_obras() -> void:
	if not _en_orden(1):
		return
	zona.bloqueado = true
	await _pintor_muestra(marcas.obras)
	await Guion.correr("areco/obras_antes", self)
	for o in OBRAS:
		var ruta := ARTE + "obra_%s.png" % o
		if ResourceLoader.exists(ruta):
			await Vista.mostrar(zona, [{"textura": load(ruta), "titulo": texto("obra_" + o), "foto": "obra_" + o}])
		await Guion.correr("areco/obra_" + o, self)
	_terminar_paso("obras")


func _ver_carta() -> void:
	if not _en_orden(2):
		return
	zona.bloqueado = true
	var ruta := "res://arte/escenarios/areco/objetos/carta_papa.png"
	if ResourceLoader.exists(ruta):
		await Vista.mostrar(zona, [{"textura": load(ruta), "titulo": texto("titulo_carta"), "foto": "carta"}])
	await Guion.correr("areco/carta", self)
	# "Somos católicos": y les dibuja a Jesús.
	await Guion.correr("areco/catolicos", self)
	await zona.fundir(1.0, 0.4)
	zona.fundir(0.0, 0.4)
	await DibujoJesus.mostrar(zona)
	await Guion.correr("areco/jesus_despues", self)
	_terminar_paso("carta")
	zona.flags["jesus"] = true
	_pintor.pose = ""
	_pintor.ir_a(marcas.atril + Vector2(-40, 0))
	await Guion.correr("areco/pintar_antes", self)


func _pintar() -> void:
	if not _en_orden(3):
		return
	zona.bloqueado = true
	await zona.fundir(1.0, 0.4)
	zona.fundir(0.0, 0.4)
	await JuegoPintar.jugar(zona)
	zona.flags["pintar"] = true
	zona.guardar_progreso()
	await zona.cerrar_zona("cierre")


func _terminar_paso(clave: String) -> void:
	zona.flags[clave] = true
	zona.guardar_progreso()
	zona.bloqueado = false
	_pintor.pose = ""
	zona.hud.set_objetivo(texto_objetivo())


func _hablar_pintor() -> void:
	await Guion.correr("areco/pintor", self)


func dibujar_provisorio() -> void:
	draw_rect(Rect2(16, 56, 150, 110), Color(0.85, 0.7, 0.4))
	for i in 4:
		draw_rect(Rect2(160 + i * 30, 70, 24, 30), Color(0.3, 0.5, 0.6).lerp(Color(0.8, 0.5, 0.3), i / 3.0))
	draw_rect(Rect2(300, 90, 28, 36), Color(0.95, 0.92, 0.82))
	var a: Vector2 = marcas.atril
	draw_rect(Rect2(a + Vector2(-14, -50), Vector2(28, 22)), Color(0.98, 0.97, 0.94))
	draw_rect(Rect2(a + Vector2(-2, -28), Vector2(4, 28)), Color(0.5, 0.32, 0.2))


func bot() -> void:
	await zona.bot_esperar_libre()
	await zona.bot_foto("areco_taller")
	for b in [_mural, _obras, _carta, _atril]:
		await bot_usar(b)
		await zona.bot_esperar_libre()
