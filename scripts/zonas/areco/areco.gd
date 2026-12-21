extends Zona
## San Antonio de Areco: el taller del pintor. Ficha: docs/zonas/areco.md. Textos: dialogos/areco.txt.
##
## Lo que pasó (Oco, 21/12): caminando por una esquina vieron las baldosas pintadas de la vereda; desde la
## puerta de la esquina un señor les dijo "pasen nomás, pasen". Era un pintor muy católico: les mostró su
## mural con la historia de Areco, sus obras, una carta del Papa Francisco, y les dibujó a Jesús.
##
## Salas: la calle (`sala_calle.gd`: las baldosas) y el taller (`sala_taller.gd`: el mural, las obras, la
## carta, Jesús y el atril). Minijuegos: `mural.gd` (pintar el mural), `pintar.gd` (Rena pinta tres cosas
## que quedan guardadas para el cuarto; Oco dibuja al lado) y `dibujo.gd` (el pintor dibuja a Jesús).

const SalaCalle := preload("res://scripts/zonas/areco/sala_calle.gd")
const SalaTaller := preload("res://scripts/zonas/areco/sala_taller.gd")

var _sala_guardada := ""


func _init() -> void:
	id_zona = "areco"
	musica = "cuarto"
	con_oco = true


func crear_salas() -> Dictionary:
	return {"calle": SalaCalle.new(), "taller": SalaTaller.new()}


func sala_inicial() -> String:
	# Para probar: `-- --bot --sala=taller` arranca adentro del taller.
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sala=") and a.substr(7) in salas:
			if a.substr(7) == "taller":
				flags["llegada"] = true
				flags["pasen"] = true
			return a.substr(7)
	return _sala_guardada if _sala_guardada in salas else "calle"


func preparar() -> void:
	if ResourceLoader.exists("res://arte/personajes/rena_areco/rena_areco_quieta_abajo.png"):
		rena.aspecto = "rena_areco"
	if ResourceLoader.exists("res://arte/personajes/oco_areco/oco_areco_quieto_abajo.png"):
		oco.aspecto = "oco_areco"
	oco.seguir_a = rena
	oco.distancia_seguir = 22.0
	duna.visible = false                 # Duna no fue a Areco
	hud.con_olfato = false


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else ""}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))


func hablar_con_oco() -> void:
	await Guion.correr("areco/oco", self)


func bot() -> void:
	Engine.time_scale = 2.0
	while is_inside_tree() and not flags.get("carta_abierta", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] areco: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("carta_abierta", false):
			await get_tree().process_frame
	print("[bot] areco: cierre (pinturas guardadas: %d)" % Estado.datos.pinturas.size())
