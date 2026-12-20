extends "res://scripts/zonas/jobs/sala_jobs.gd"
## El bowling de Jobs (después del pool, Oco 21/12): se juega en la pista (`bowling.gd`) y después se
## sientan en los cubos de la mesa a jugar al de las letras (`letras.gd`). Ahí termina la zona.
## ⏳ No sé si las letras fueron ahí o en otra mesa: lo puse acá para que quede todo junto.

const PROVISORIO := {
	"pared": "naranja",
	"limites": [16, 150, 448, 110],
	"marcas": {"entrada": [30, 236], "pista": [150, 214], "oco_pista": [186, 234], "mesa": [372, 238],
		"asiento_rena": [340, 214], "asiento_oco": [404, 214], "salida": [20, 240]},
}

var _pista: Bloque
var _mesa: Bloque


func construir() -> void:
	cargar("bowling", PROVISORIO)
	var r := obstaculo(0, Rect2(marcas.pista.x + 24, marcas.pista.y + 18, 66, 11))              # el retorno de bolas
	_pista = lugar(r.get_center() + Vector2(0, -12), Vector2(r.size.x + 10, 36), marcas.pista, "boton_bowling", _jugar)
	_mesa = lugar((marcas.asiento_rena + marcas.asiento_oco) / 2.0 + Vector2(0, -10), Vector2(96, 36), marcas.mesa,
		"boton_mesa", _sentarse)


func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(al_lado(punto_entrada(desde)))


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("bowling_llegada", false):
		zona.flags["bowling_llegada"] = true
		await Guion.correr("jobs/bowling_llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if not zona.flags.get("bowling", false):
		return Guion.texto("jobs/textos", "objetivo_bowling")
	return Guion.texto("jobs/textos", "objetivo_mesa")


func _jugar() -> void:
	if zona.flags.get("bowling", false):
		dice_oco("oco_a_la_mesa")
		return
	zona.bloqueado = true
	zona.oco.seguir_a = null
	zona.oco.ir_a(marcas.oco_pista)
	await Guion.correr("jobs/bowling_antes", self)
	var r := await JuegoBowling.jugar(zona, zona.ropas())
	zona.flags["bowling"] = true
	zona.flags["bowling_gano_rena"] = int(r.get("rena", 0)) >= int(r.get("oco", 0))
	zona.flags["strikes"] = int(r.get("strikes_rena", 0))
	zona.guardar_progreso()
	await Guion.correr("jobs/bowling_despues", self)
	zona.oco.seguir_a = zona.rena
	zona.bloqueado = false
	zona.hud.set_objetivo(texto_objetivo())


func _sentarse() -> void:
	if not zona.flags.get("bowling", false):
		dice_oco("primero_bowling")
		return
	zona.bloqueado = true
	var rena: Personaje = zona.rena
	var oco: Personaje = zona.oco
	oco.seguir_a = null
	await zona.fundir(1.0, 0.25)
	rena.position = marcas.asiento_rena
	oco.position = marcas.asiento_oco
	rena.objetivo = rena.position
	oco.objetivo = oco.position
	# Sentados de costado, mirándose (el de la izquierda mira a la derecha).
	var rena_izq: bool = rena.position.x <= oco.position.x
	rena.mirando = 1.0 if rena_izq else -1.0
	oco.mirando = -rena.mirando
	rena.pose = "sentada_derecha"
	oco.pose = "sentado_derecha"
	await zona.fundir(0.0, 0.35)
	await Guion.correr("jobs/letras_antes", self)
	var r := await JuegoLetras.jugar(zona, zona.ropas())
	zona.flags["letras"] = true
	zona.flags["letras_gano_rena"] = int(r.get("rena", 0)) >= int(r.get("oco", 0))
	zona.guardar_progreso()
	await Guion.correr("jobs/letras_despues", self)
	await zona.cerrar_zona("cierre")


func dibujar_provisorio() -> void:
	# Las pistas a la izquierda, el retorno de bolas y la mesa con los cubos.
	for i in 3:
		draw_rect(Rect2(20 + i * 42, 110, 34, 100), Color(0.85, 0.7, 0.5))
		draw_rect(Rect2(18 + i * 42, 110, 2, 100), Color(0.3, 0.6, 1.0))
	var p: Vector2 = marcas.pista
	draw_rect(Rect2(p.x - 14, p.y - 26, 28, 14), Color(0.25, 0.45, 0.85))
	var a: Vector2 = marcas.asiento_rena
	var b: Vector2 = marcas.asiento_oco
	draw_rect(Rect2(a.x + 12, a.y - 24, b.x - a.x - 24, 14), Color(0.8, 0.6, 0.35))
	for c in [a, b]:
		draw_rect(Rect2(c.x - 9, c.y - 12, 18, 12), Color(0.95, 0.95, 0.92))


func bot() -> void:
	if not zona.flags.get("bowling", false):
		await bot_usar(_pista)
	await zona.bot_foto("jobs_bowling")
	_bot_foto_sentados()
	await bot_usar(_mesa)


func _bot_foto_sentados() -> void:
	while is_inside_tree() and zona.rena.pose == "":
		await get_tree().process_frame
	await get_tree().create_timer(0.8).timeout
	await zona.bot_foto("jobs_sentados")
