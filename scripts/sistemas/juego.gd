extends Node
## Pasa de una pantalla a otra: el cuarto de Rena y las zonas (autoload `Juego`).
##
##     Juego.ir_a("rifas")
##     Juego.volver_al_cuarto("rifas")   # al terminar una zona: el cuarto muestra la foto nueva

const ESCENAS := {
	"titulo": "res://escenas/titulo.tscn",
	"creditos": "res://escenas/creditos.tscn",
	"cuarto": "res://escenas/cuarto.tscn",
	"prologo": "res://escenas/zonas/prologo.tscn",
	"facu": "res://escenas/zonas/facu.tscn",
	"rifas": "res://escenas/zonas/rifas.tscn",
	"retiro": "res://escenas/zonas/retiro.tscn",
	"cena": "res://escenas/zonas/cena.tscn",
	"sueno": "res://escenas/zonas/sueno.tscn",
	"chaco": "res://escenas/zonas/chaco.tscn",
	"chaco_2": "res://escenas/zonas/chaco_2.tscn",
	"jobs": "res://escenas/zonas/jobs.tscn",
	"puerto_madero": "res://escenas/zonas/puerto_madero.tscn",
	"areco": "res://escenas/zonas/areco.tscn",
}

## Las teclas del juego (además del mouse). WASD por posición física: andan en cualquier teclado.
const TECLAS := {
	"mover_izquierda": [KEY_LEFT, KEY_A],
	"mover_derecha": [KEY_RIGHT, KEY_D],
	"mover_arriba": [KEY_UP, KEY_W],
	"mover_abajo": [KEY_DOWN, KEY_S],
	"accion": [KEY_SPACE, KEY_E],
	"ladrar": [KEY_Q, KEY_SHIFT],
}

## La zona que se acaba de terminar (el cuarto la usa para hacer aparecer su foto). Se vacía al usarla.
var recien_completada := ""


func _ready() -> void:
	for accion in TECLAS:
		if InputMap.has_action(accion):
			continue
		InputMap.add_action(accion)
		for tecla in TECLAS[accion]:
			var ev := InputEventKey.new()
			if tecla in [KEY_A, KEY_D, KEY_W, KEY_S, KEY_E, KEY_Q]:
				ev.physical_keycode = tecla
			else:
				ev.keycode = tecla
			InputMap.action_add_event(accion, ev)


func ir_a(id: String) -> void:
	if not ESCENAS.has(id):
		push_error("Juego: no existe la escena \"%s\"" % id)
		return
	get_tree().change_scene_to_file.call_deferred(ESCENAS[id])


func volver_al_cuarto(completada := "") -> void:
	recien_completada = completada
	ir_a("cuarto")
