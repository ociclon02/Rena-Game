extends Control
## Pantalla provisoria: sólo confirma que el proyecto arranca y que los sistemas responden.
## Se reemplaza cuando exista el prólogo.


func _ready() -> void:
	var dia := Calendario.dia_del_viaje()
	var texto_dia := "Faltan %d días para el viaje." % -dia if dia < 0 else "Día %d del viaje." % dia
	%Estado.text = "%s\nZonas completadas: %d · \"¿Qué?\": %d" % [
		texto_dia,
		Estado.datos.zonas_completadas.size(),
		Estado.datos.contador_que,
	]
	print("Rena Game arrancó bien. ", texto_dia)
