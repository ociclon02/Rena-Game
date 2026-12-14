extends Node2D
## Escena de prueba: muestra cada retrato de arte/retratos/ con cada expresión, y después
## una conversación de prueba (dialogos/pruebas.txt).
##
##     godot --path . escenas/pruebas/retratos.tscn
##
## Con `-- --bot` avanza sola y, si está la variable RENA_CAPTURAS, guarda una captura por línea.

const CARPETA := "res://arte/retratos"

var _bot := false


func _ready() -> void:
	_bot = "--bot" in OS.get_cmdline_user_args()
	queue_redraw()
	await get_tree().process_frame
	for personaje in _personajes():
		for cara in _expresiones(personaje):
			var quien: String = personaje.capitalize()
			await _linea(func() -> void: Dialogo.decir(quien, "Retrato \"%s\", expresión \"%s\"." % [quien, cara], cara),
					"%s_%s" % [personaje, cara])
	await _linea(func() -> void: Guion.correr("pruebas/conversacion"), "conversacion")
	print("[retratos] listo")
	if _bot:
		get_tree().quit()


func _personajes() -> Array:
	var res := []
	for d in DirAccess.get_directories_at(CARPETA):
		if d != "originales":
			res.append(d)
	return res


func _expresiones(personaje: String) -> Array:
	var res := []
	for f in DirAccess.get_files_at("%s/%s" % [CARPETA, personaje]):
		if f.ends_with(".png"):
			res.append(f.get_basename())
	res.sort_custom(func(a, b): return a == "neutral" or (b != "neutral" and a < b))
	return res


## Arranca un diálogo y espera a que termine. En modo bot, avanza solo y saca capturas.
func _linea(arrancar: Callable, nombre: String) -> void:
	arrancar.call()
	await get_tree().process_frame
	var n := 0
	while Dialogo.activo:
		if not _bot:
			await get_tree().process_frame
			continue
		await get_tree().create_timer(0.7).timeout
		if not Dialogo.activo:
			break
		await _foto("%s_%02d" % [nombre, n])
		n += 1
		if Dialogo._con_opciones:
			Dialogo._elegido.emit(0)
		else:
			Dialogo._avanzar.emit()
		await get_tree().process_frame
		await get_tree().process_frame


func _foto(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))


func _draw() -> void:
	# Un fondo cualquiera, parecido a una sala, para ver el retrato sobre algo.
	draw_rect(Rect2(0, 0, 480, 100), Color(0.82, 0.83, 0.88))
	draw_rect(Rect2(0, 94, 480, 6), Color(0.62, 0.62, 0.7))
	draw_rect(Rect2(0, 100, 480, 170), Color(0.88, 0.85, 0.78))
	for x in [60, 200, 340]:
		draw_rect(Rect2(x, 36, 50, 64), Color(0.55, 0.4, 0.3))
	draw_rect(Rect2(232, 150, 10, 22), Color(0.93, 0.45, 0.62))
	draw_rect(Rect2(250, 160, 14, 9), Color(0.62, 0.42, 0.24))
