extends Zona
## PROTOTIPO del cumple de Facu (la primera zona), en cajas grises. Ficha: docs/zonas/cumple_facu.md.
##
## La jugadora maneja a Duna, que hace lío en el living para que el Oco de esa época y la Rena de esa
## época se crucen. Hacen falta 3 cruces. Todo pasa en una sola sala: `living.gd`.
## Textos en `dialogos/facu.txt`.

const SalaLiving := preload("res://scripts/zonas/facu/living.gd")
const CRUCES_NECESARIOS := 3

var cruces := 0


func _init() -> void:
	id_zona = "facu"
	musica = "cuarto"
	controla_a_duna = true


func crear_salas() -> Dictionary:
	return {"living": SalaLiving.new()}


func sala_inicial() -> String:
	return "living"


func preparar() -> void:
	hud.etiqueta_contador = Guion.texto("facu/textos", "contador")
	hud.set_contador(0, CRUCES_NECESARIOS)


func progreso_extra() -> Dictionary:
	return {"cruces": cruces}


func restaurar_progreso(extra: Dictionary) -> void:
	cruces = int(extra.get("cruces", 0))
	hud.set_contador(cruces, CRUCES_NECESARIOS)


func sumar_cruce() -> void:
	cruces += 1
	hud.set_contador(cruces, CRUCES_NECESARIOS)
	guardar_progreso()
	if cruces >= CRUCES_NECESARIOS:
		await cerrar_zona("fin_del_prototipo")


# --- Bot de prueba ------------------------------------------------------------

func bot() -> void:
	await salas["living"].bot()
