extends Zona
## Puerto Madero: la noche en que se pusieron de novios. Ficha: docs/zonas/puerto_madero.md.
## Textos: dialogos/puerto_madero.txt.
##
## Lo que pasó (Oco, 21/12): caminaron un poquito hasta La Parolaccia, cenaron afuera (ella ñoquis, él
## fideos) y la pasaron hermoso. Al salir, caminando cerca del río, él le pidió que fuera su novia y le dio
## un ramo. Ella sospechaba, pero no tanto. Abrazados después, rezaron con un señor que tenía un rosario.
##
## Lo que une todo 💡: la jugadora ve lo que Oco tenía en la cabeza esa noche (nubecitas de pensamiento).
## Salas: el dique (`sala_dique.gd`: espiar el ramo), la cena (el minijuego `nervios.gd`, en primer plano)
## y la costanera (`sala_costanera.gd`: la pregunta). La jugadora es la Rena de esa noche (rena_madero).

const SalaDique := preload("res://scripts/zonas/puerto_madero/sala_dique.gd")
const SalaCostanera := preload("res://scripts/zonas/puerto_madero/sala_costanera.gd")
const JuegoNervios := preload("res://scripts/zonas/puerto_madero/nervios.gd")

var _sala_guardada := ""


func _init() -> void:
	id_zona = "puerto_madero"
	musica = "cuarto"
	con_oco = true


func crear_salas() -> Dictionary:
	return {"dique": SalaDique.new(), "costanera": SalaCostanera.new()}


func sala_inicial() -> String:
	# Para probar: `-- --bot --sala=costanera` arranca directo en el río (como si ya hubieran cenado).
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sala=") and a.substr(7) in salas:
			if a.substr(7) == "costanera":
				flags["llegada"] = true
				flags["sospecha_llena"] = true
				flags["cena"] = true
			return a.substr(7)
	if flags.get("cena", false):
		return "costanera"
	return _sala_guardada if _sala_guardada in salas else "dique"


func preparar() -> void:
	if ResourceLoader.exists("res://arte/personajes/rena_madero/rena_madero_quieta_abajo.png"):
		rena.aspecto = "rena_madero"
	if ResourceLoader.exists("res://arte/personajes/oco_madero/oco_madero_quieto_abajo.png"):
		oco.aspecto = "oco_madero"
	oco.seguir_a = rena
	oco.distancia_seguir = 22.0
	duna.visible = false                 # Duna no va a Puerto Madero
	hud.con_olfato = false


func ropas() -> Dictionary:
	return {"rena": rena.aspecto, "oco": oco.aspecto}


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else ""}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))


func hablar_con_oco() -> void:
	await Guion.correr("puerto_madero/oco", self)


## Del dique a la mesa de La Parolaccia (el minijuego en primer plano) y, al terminar, a la costanera.
func ir_a_la_cena() -> void:
	bloqueado = true
	Sonido.efecto("puerta")
	await fundir(1.0, 0.6)
	var r: Dictionary = await JuegoNervios.jugar(self, ropas(), func() -> void: fundir(0.0, 0.6))
	flags["cena"] = true
	if es_bot:
		print("[bot] madero: cena %s" % r)
	flags["nubes"] = int(r.get("nubes", 0))
	guardar_progreso()
	bloqueado = false
	await cambiar_sala("costanera", "cena")


# --- Bot ------------------------------------------------------------------------

func bot() -> void:
	Engine.time_scale = 2.0
	# En la pregunta, la primera vez elige el chiste interno; la segunda, "Sí".
	var veces := [0]
	Dialogo.eleccion_automatica = func(opciones: Array) -> int:
		veces[0] += 1
		return 1 if veces[0] == 1 and opciones.size() > 1 else 0
	while is_inside_tree() and not flags.get("carta_abierta", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] madero: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("carta_abierta", false):
			await get_tree().process_frame
	print("[bot] madero: cierre")
