extends Node2D
## Escena de prueba de los minijuegos de Jobs:
##
##     godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=bowling
##     godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=pool
##     godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=letras
##
## Con `--bot` juega solo (más rápido) y, si está la variable RENA_CAPTURAS, saca capturas.


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var bot := "--bot" in args
	Dialogo.auto_avance = bot
	var juego := "bowling"
	for a in args:
		if a.begins_with("--juego="):
			juego = a.substr(8)
	if bot:
		Engine.time_scale = 2.5
		_fotos(juego)
	await get_tree().process_frame
	var r: Dictionary
	if juego == "pool":
		r = await JuegoPool.jugar(self)
	elif juego == "letras":
		r = await JuegoLetras.jugar(self)
	else:
		r = await JuegoBowling.jugar(self)
	print("[minijuegos] %s: %s" % [juego, r])
	if bot:
		get_tree().quit()


## Capturas cada tantos segundos (de juego), si está RENA_CAPTURAS.
func _fotos(juego: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "" or DisplayServer.get_name() == "headless":
		return
	for k in 8:
		await get_tree().create_timer(4.0 + k * 9.0).timeout
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(carpeta.path_join("%s_%02d.png" % [juego, k]))
