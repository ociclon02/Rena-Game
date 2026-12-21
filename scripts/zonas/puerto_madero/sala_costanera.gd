extends "res://scripts/zonas/puerto_madero/sala_madero.gd"
## La costanera: después de cenar caminaron cerca del río, y ahí Oco le pidió que fuera su novia y le dio
## el ramo (Oco, 21/12). Respuestas: "Sí" y el chiste interno, "Ay callate, nono basta callate".
## Después se quedaron abrazados, riéndose; se les acercó un señor con un rosario y rezaron los tres.
##
## Mientras Rena camina hacia la baranda, Oco piensa en voz alta (para la jugadora) 💡: "Ahora. …No.".

const PROVISORIO := {
	"limites": [8, 196, 464, 66],
	"marcas": {"entrada": [20, 236], "lugar": [300, 212], "oco_lugar": [276, 214], "senor_entrada": [474, 244],
		"senor": [350, 232]},
}
const ABRAZO := "res://arte/personajes/abrazados/madero_abrazados.png"

var _baranda: Bloque
var _pensados := 0
var _abrazo: Sprite2D
var _senor: Personaje


func construir() -> void:
	cargar("costanera", PROVISORIO)
	_baranda = lugar(marcas.lugar + Vector2(0, -30), Vector2(60, 40), marcas.lugar, "boton_baranda", _preguntar)
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, [{"tipo": "agua", "rect": Rect2(0, 112, 480, 52), "cantidad": 44, "color": Color(1, 0.9, 0.7)}, {"tipo": "brillos", "rect": Rect2(0, 0, 480, 30), "cantidad": 10}])

func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(punto_entrada(desde) + Vector2(-14, -6))
	ramo_de_oco()


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("costanera_llegada", false):
		zona.flags["costanera_llegada"] = true
		await Guion.correr("puerto_madero/costanera_llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return texto("objetivo_rio")


func _process(_delta: float) -> void:
	if zona == null or zona.sala_actual != self or zona.bloqueado or zona.flags.get("pregunta", false):
		return
	# Oco piensa mientras Rena avanza hacia la baranda.
	var tramos := [110.0, 170.0, 225.0, 265.0]
	if _pensados < tramos.size() and zona.rena.position.x > tramos[_pensados]:
		piensa_oco(Guion.lista("puerto_madero/pensando_rio")[_pensados], 1.8)
		_pensados += 1
	# Llegando a la baranda, la pregunta (aunque no se haga click).
	if zona.rena.position.distance_to(marcas.lugar) < 22.0 and not Dialogo.activo:
		_preguntar()


func _preguntar() -> void:
	if zona.flags.get("pregunta", false) or zona.bloqueado:
		return
	zona.flags["pregunta"] = true
	zona.bloqueado = true
	var rena: Personaje = zona.rena
	var oco: Personaje = zona.oco
	oco.seguir_a = null
	rena.ir_a(marcas.lugar)
	oco.ir_a(marcas.oco_lugar)
	await get_tree().create_timer(1.0).timeout
	# Frente a frente: Oco a la izquierda mirando a la derecha.
	_mirarse()
	if _pensados < 4:
		piensa_oco(Guion.lista("puerto_madero/pensando_rio")[3], 1.4)
		await get_tree().create_timer(1.4).timeout
	await Guion.correr("puerto_madero/pregunta", self)
	zona.guardar_progreso()
	await _abrazarse()
	await Guion.correr("puerto_madero/abrazo", self)
	await _el_senor()
	await zona.cerrar_zona("cierre")


func _mirarse() -> void:
	var rena: Personaje = zona.rena
	var oco: Personaje = zona.oco
	oco.mirando = signf(rena.position.x - oco.position.x) if rena.position.x != oco.position.x else 1.0
	rena.mirando = -oco.mirando
	oco.direccion = "derecha"
	rena.direccion = "derecha"
	oco.queue_redraw()
	rena.queue_redraw()


## [sacar_ramo] en el diálogo: el ramo sale de la espalda a las manos de Oco.
func sacar_ramo() -> void:
	var oco: Personaje = zona.oco
	var r := ramo_de_oco()
	if Personaje.hoja(oco.aspecto, "ramo", "derecha") != null:
		oco.pose = "ramo_derecha"
	r.en_mano = true
	oco.saltar()
	Sonido.efecto("brillo")
	Efectos.confeti(self, oco.position + Vector2(oco.mirando * 12.0, -30))
	await get_tree().create_timer(0.8).timeout


func _abrazarse() -> void:
	var rena: Personaje = zona.rena
	var oco: Personaje = zona.oco
	Sonido.efecto("campanita")
	Efectos.confeti(self, (rena.position + oco.position) / 2.0 + Vector2(0, -40))
	if not ResourceLoader.exists(ABRAZO):
		return
	await zona.fundir(1.0, 0.4)
	_abrazo = Sprite2D.new()
	_abrazo.texture = load(ABRAZO)
	_abrazo.hframes = 2
	_abrazo.centered = false
	_abrazo.offset = Vector2(-25, -48)
	_abrazo.position = ((rena.position + oco.position) / 2.0).round()
	mundo.add_child(_abrazo)
	rena.visible = false
	oco.visible = false
	var tw := _abrazo.create_tween().set_loops()
	tw.tween_callback(func() -> void: _abrazo.frame = 1 - _abrazo.frame)
	tw.tween_interval(0.4)
	await zona.fundir(0.0, 0.4)


func _el_senor() -> void:
	_senor = personaje(marcas.senor_entrada, Vector2(12, 22), Color(0.5, 0.5, 0.45), "Un señor")
	if Personaje.tiene_sprites("senor_rosario"):
		_senor.aspecto = "senor_rosario"
	_senor.velocidad = 50.0
	_senor.ir_a(marcas.senor)
	await _senor.llego
	# Se sueltan para hablar con él.
	if _abrazo:
		Efectos.liberar(_abrazo)
		zona.rena.visible = true
		zona.oco.visible = true
		zona.oco.pose = ""
		ramo_de_oco().visible = false              # el ramo ya es de Rena
	zona.rena.mirando = 1.0
	zona.oco.mirando = 1.0
	zona.rena.queue_redraw()
	zona.oco.queue_redraw()
	_senor.mirando = -1.0
	_senor.direccion = "derecha"
	await Guion.correr("puerto_madero/senor", self)
	_senor.ir_a(marcas.senor_entrada + Vector2(20, 0))
	await get_tree().create_timer(1.5).timeout
	_senor.visible = false


func dibujar_provisorio() -> void:
	# La baranda con candados.
	draw_rect(Rect2(0, 186, 480, 2), Color(0.75, 0.76, 0.8))
	draw_rect(Rect2(0, 176, 480, 2), Color(0.75, 0.76, 0.8))
	for i in 12:
		draw_rect(Rect2(10 + i * 42, 170, 2, 26), Color(0.7, 0.71, 0.76))
		draw_rect(Rect2(24 + i * 42, 188, 3, 4), Color(0.85, 0.7, 0.3))


func bot() -> void:
	await zona.bot_esperar_libre()
	await zona.bot_foto("madero_costanera")
	zona.rena.ir_a(marcas.lugar + Vector2(-60, 0))
	await zona.bot_esperar_quieta()
	await get_tree().create_timer(0.5).timeout
	zona.rena.ir_a(marcas.lugar)
	while is_inside_tree() and not zona.flags.get("pregunta", false):
		await get_tree().process_frame
	while is_inside_tree() and not Dialogo.activo:
		await get_tree().process_frame
	while is_inside_tree() and (zona.oco.pose == "" and _abrazo == null):
		await get_tree().process_frame
	await get_tree().create_timer(0.6).timeout
	await zona.bot_foto("madero_ramo")
	while is_inside_tree() and _abrazo == null:
		await get_tree().process_frame
	await get_tree().create_timer(1.0).timeout
	await zona.bot_foto("madero_abrazo")
	while is_inside_tree() and _senor == null:
		await get_tree().process_frame
	await _senor.llego
	await get_tree().create_timer(0.4).timeout
	await zona.bot_foto("madero_senor")
