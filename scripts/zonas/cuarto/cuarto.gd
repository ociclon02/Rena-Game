extends Zona
## El cuarto de Rena (hub), en cajas grises: la pared de fotos (se entra a los recuerdos por los
## marcos que brillan), el buzón de postales, la carta, las velas y la ventana. Ver habitacion.gd.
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
#
# Si vuelve de una zona: espera la foto nueva y termina. Si no (o si viene del prólogo): recorre
# el cuarto (pausa, buzón, carta, velas, ventana) y entra al primer recuerdo abierto.

func bot() -> void:
	var hab = salas["habitacion"]
	await bot_esperar_libre()
	if volvio_de != "" and volvio_de != "prologo":
		# Volvimos de una zona: esperar a que aparezca la foto nueva y terminar.
		while hab.foto_animando:
			await get_tree().process_frame
		await bot_esperar_libre()
		await bot_esperar(0.3)
		await bot_foto("20_cuarto_foto_nueva")
		print("[bot] cuarto: fotos en la pared = %s" % [Estado.datos.zonas_completadas])
		print("[bot] FIN del recorrido")
		get_tree().quit()
		return
	await bot_foto("00c_cuarto")
	Pausa.pausar()
	await bot_esperar(0.4)
	await bot_foto("00d_pausa")
	Pausa.seguir()
	await bot_esperar(0.3)
	for cosa in [hab.buzon, hab.escritorio, hab.mesita, hab.ventana]:
		click_en(cosa.position + Vector2(0, -4))
		await bot_esperar(0.4)
		await bot_esperar_quieta()
		await bot_esperar_libre()
		await bot_esperar(1.2)
	print("[bot] cuarto: postales leídas=%s velas=%d pedazos=%s" % [Estado.datos.postales_leidas,
			Estado.datos.velas, Estado.datos.pedazos_carta])
	var id: String = hab._proximo_recuerdo()
	print("[bot] cuarto: entro a %s" % id)
	click_en(hab.marcos_bloque[id].position + Vector2(0, -6))
