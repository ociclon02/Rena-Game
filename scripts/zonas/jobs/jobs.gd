extends Zona
## Jobs: una de las primeras salidas, un local enorme de pool y bowling. Ficha: docs/zonas/jobs.md.
## Textos: dialogos/jobs.txt (y las listas del juego de las letras en dialogos/jobs_letras.txt).
##
## Lo que pasó (Oco, 21/12): jugaron primero al pool y después al bowling (quién ganó no importa), se
## dijeron chistes y jugaron un par de juegos de mesa, entre ellos el de las letras. No pasó mucho más:
## fue lindo.
##
## Salas: el pool (`sala_pool.gd`, la mesa 31) y el bowling (`sala_bowling.gd`: la pista y la mesa con
## los cubos, donde juegan a las letras y termina la zona). Los minijuegos: pool.gd, bowling.gd, letras.gd.
## La jugadora es la Rena de esa época, con la ropa de esa noche (rena_jobs).

const SalaPool := preload("res://scripts/zonas/jobs/sala_pool.gd")
const SalaBowling := preload("res://scripts/zonas/jobs/sala_bowling.gd")

var _sala_guardada := ""


func _init() -> void:
	id_zona = "jobs"
	musica = "cuarto"
	con_oco = true


func crear_salas() -> Dictionary:
	return {"pool": SalaPool.new(), "bowling": SalaBowling.new()}


func sala_inicial() -> String:
	# Para probar: `-- --bot --sala=bowling` arranca directo en el bowling (como si ya hubieran jugado al pool).
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sala=") and a.substr(7) in salas:
			if a.substr(7) == "bowling":
				flags["llegada"] = true
				flags["pool"] = true
			return a.substr(7)
	return _sala_guardada if _sala_guardada in salas else "pool"


func preparar() -> void:
	if ResourceLoader.exists("res://arte/personajes/rena_jobs/rena_jobs_quieta_abajo.png"):
		rena.aspecto = "rena_jobs"
	oco.seguir_a = rena
	oco.distancia_seguir = 24.0
	duna.visible = false                 # Duna no va al bowling
	hud.con_olfato = false


## El aspecto de cada uno, para los minijuegos.
func ropas() -> Dictionary:
	return {"rena": rena.aspecto, "oco": oco.aspecto}


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else ""}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))


func hablar_con_oco() -> void:
	await Guion.correr("jobs/oco", self)


# --- Bot ------------------------------------------------------------------------

func bot() -> void:
	Engine.time_scale = 3.0                  # los tres minijuegos son largos: el bot los juega rápido
	while is_inside_tree() and not flags.get("carta_abierta", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] jobs: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("carta_abierta", false):
			await get_tree().process_frame
	print("[bot] jobs: cierre")
