extends Node
## Pasa de una pantalla a otra: el cuarto de Rena y las zonas (autoload `Juego`).
##
##     Juego.ir_a("rifas")
##     Juego.volver_al_cuarto("rifas")   # al terminar una zona: el cuarto muestra la foto nueva

const ESCENAS := {
	"titulo": "res://escenas/titulo.tscn",
	"creditos": "res://escenas/creditos.tscn",
	"cuarto": "res://escenas/cuarto.tscn",
	"rifas": "res://escenas/zonas/rifas.tscn",
}

## La zona que se acaba de terminar (el cuarto la usa para hacer aparecer su foto). Se vacía al usarla.
var recien_completada := ""


func ir_a(id: String) -> void:
	if not ESCENAS.has(id):
		push_error("Juego: no existe la escena \"%s\"" % id)
		return
	get_tree().change_scene_to_file.call_deferred(ESCENAS[id])


func volver_al_cuarto(completada := "") -> void:
	recien_completada = completada
	ir_a("cuarto")
