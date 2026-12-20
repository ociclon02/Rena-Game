extends "res://scripts/zonas/jobs/sala_jobs.gd"
## El salón del pool de Jobs (lo primero que jugaron, Oco 21/12). La mesa 31: se toca y se juega
## (`pool.gd`). Después, a la derecha, se pasa al bowling.

const PROVISORIO := {
	"limites": [16, 140, 448, 120],
	"marcas": {"entrada": [40, 236], "mesa_pool": [236, 238], "oco_pool": [330, 200],
		"salida_bowling": [462, 196], "mesas_largas": [110, 150]},
}

var _mesa: Bloque
var _salida: Bloque


func construir() -> void:
	cargar("pool", PROVISORIO)
	var m := obstaculo(0, Rect2(marcas.mesa_pool.x + 14, marcas.mesa_pool.y - 50, 120, 50))   # la mesa 31
	_mesa = lugar(m.get_center() + Vector2(0, -10), m.size + Vector2(0, 20), marcas.mesa_pool, "boton_pool", _jugar)
	_salida = lugar(marcas.salida_bowling + Vector2(0, -24), Vector2(24, 64), marcas.salida_bowling + Vector2(-8, 0),
		"boton_ir_bowling", _ir_al_bowling)


func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(al_lado(punto_entrada(desde)))


func punto_entrada(desde: String) -> Vector2:
	return marcas.salida_bowling + Vector2(-26, 0) if desde == "bowling" else marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("llegada", false):
		zona.flags["llegada"] = true
		await Guion.correr("jobs/llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("jobs/textos", "objetivo_ir_bowling" if zona.flags.get("pool", false) else "objetivo_pool")


func _jugar() -> void:
	if zona.flags.get("pool", false):
		dice_oco("oco_al_bowling")
		return
	zona.bloqueado = true
	zona.oco.seguir_a = null
	zona.oco.ir_a(marcas.oco_pool)
	await Guion.correr("jobs/pool_antes", self)
	var r := await JuegoPool.jugar(zona, zona.ropas())
	zona.flags["pool"] = true
	zona.flags["pool_gano_rena"] = r.get("ganador", "") == "rena"
	zona.guardar_progreso()
	await Guion.correr("jobs/pool_despues", self)
	zona.oco.seguir_a = zona.rena
	zona.bloqueado = false
	zona.hud.set_objetivo(texto_objetivo())


func _ir_al_bowling() -> void:
	if not zona.flags.get("pool", false):
		dice_oco("primero_pool")
		return
	await zona.cambiar_sala("bowling", "pool")


func dibujar_provisorio() -> void:
	var m: Vector2 = marcas.mesa_pool
	for mesa in [Rect2(m.x - 50, m.y - 60, 100, 40), Rect2(60, 150, 80, 30), Rect2(320, 140, 80, 30)]:
		draw_rect(mesa.grow(4), Color(0.75, 0.55, 0.3))
		draw_rect(mesa, Color(0.15, 0.6, 0.6))
	draw_string(ThemeDB.fallback_font, Vector2(m.x - 8, m.y - 70), "31", HORIZONTAL_ALIGNMENT_LEFT, -1, 10)
	draw_rect(Rect2(458, 150, 22, 80), Color(0.1, 0.1, 0.12))


func bot() -> void:
	await zona.bot_esperar_libre()
	await zona.bot_foto("jobs_llegada")
	if not zona.flags.get("pool", false):
		await bot_usar(_mesa)
	await zona.bot_foto("jobs_pool")
	await bot_usar(_salida)
