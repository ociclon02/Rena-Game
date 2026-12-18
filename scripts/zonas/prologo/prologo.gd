extends Zona
## El prólogo: "El día que te fuiste". Todo pasa en el cuarto de Rena: prologo/cuarto_prologo.gd.
## Textos en `dialogos/prologo.txt`. Al terminar, el cuarto pasa a ser el hub.

const SalaCuarto := preload("res://scripts/zonas/prologo/cuarto_prologo.gd")


func _init() -> void:
	id_zona = "prologo"
	musica = "cuarto"


func crear_salas() -> Dictionary:
	return {"cuarto": SalaCuarto.new()}


func sala_inicial() -> String:
	return "cuarto"


func bot() -> void:
	await salas["cuarto"].bot()
