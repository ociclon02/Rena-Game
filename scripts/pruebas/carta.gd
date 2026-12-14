extends Node2D
## Escena de prueba: muestra, uno por uno, todos los pedazos de `dialogos/carta.txt`.
##
##     godot --path . res://escenas/pruebas/carta.tscn
##
## Con `-- --bot` avanza sola y, si está la variable RENA_CAPTURAS, guarda una captura de cada pedazo.
## (Usa la partida del bot, así que no suma pedazos a la partida de verdad.)


func _ready() -> void:
	var bot := "--bot" in OS.get_cmdline_user_args()
	Dialogo.auto_avance = bot
	await get_tree().process_frame
	var ids := []
	for id in Calendario.APERTURA_ZONAS:
		if Guion.existe("carta/" + id):
			ids.append(id)
	for id in ids:
		if bot:
			_foto_cuando_aparezca("carta_" + id)
		await PedazoDeCarta.mostrar(self, id)
	print("[carta] pedazos mostrados: %s" % [ids])
	if bot:
		get_tree().quit()


func _foto_cuando_aparezca(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await get_tree().create_timer(1.4).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.25, 0.18, 0.15))
