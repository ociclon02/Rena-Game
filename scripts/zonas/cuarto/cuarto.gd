extends Zona
## El cuarto de Rena (hub). PROVISORIO, en cajas grises: por ahora sólo la pared de fotos y la
## puerta a las rifas. El cuarto de verdad (buzón, carta, velas, álbum, puertas por fecha) es el C2.
## Textos en `dialogos/cuarto.txt`.

const SalaHabitacion := preload("res://scripts/zonas/cuarto/habitacion.gd")


## De qué zona volvió Rena ("" si recién arranca el juego). Se lee acá porque la habitación
## enseguida vacía `Juego.recien_completada` para hacer aparecer la foto.
var volvio_de := ""


func _init() -> void:
	id_zona = "cuarto"
	musica = "cuarto"
	volvio_de = Juego.recien_completada


func crear_salas() -> Dictionary:
	return {"habitacion": SalaHabitacion.new()}


func sala_inicial() -> String:
	return "habitacion"


# --- Bot de prueba ------------------------------------------------------------

func bot() -> void:
	var hab = salas["habitacion"]
	await bot_esperar_libre()
	if volvio_de != "":
		# Volvimos de una zona: esperar a que aparezca la foto nueva y terminar.
		while hab.foto_animando:
			await get_tree().process_frame
		await bot_esperar_libre()
		await bot_esperar(0.3)
		await bot_foto("20_cuarto_foto_nueva")
		print("[bot] cuarto: fotos en la pared = %s" % Estado.datos.zonas_completadas)
		print("[bot] FIN del recorrido")
		get_tree().quit()
		return
	await bot_foto("00c_cuarto")
	Pausa.pausar()
	await bot_esperar(0.4)
	await bot_foto("00d_pausa")
	Pausa.seguir()
	await bot_esperar(0.3)
	click_en(hab.puerta_rifas.position + Vector2(0, -20))
