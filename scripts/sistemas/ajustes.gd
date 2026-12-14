extends Node
## Las opciones de la jugadora (autoload `Ajustes`): volumen y pantalla completa.
## Se guardan aparte de la partida (user://opciones.json), así borrar la partida no las toca.

const RUTA := "user://opciones.json"

var datos := {
	"musica": 0.8,                 # 0 a 1
	"efectos": 0.8,                # 0 a 1
	"pantalla_completa": false,
}


func _ready() -> void:
	if FileAccess.file_exists(RUTA):
		var leido = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
		if leido is Dictionary:
			datos.merge(leido, true)
	aplicar.call_deferred()


func cambiar(clave: String, valor) -> void:
	datos[clave] = valor
	aplicar()
	guardar()


func aplicar() -> void:
	Sonido.set_volumen("Musica", float(datos.musica))
	Sonido.set_volumen("Efectos", float(datos.efectos))
	var completa := DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	if bool(datos.pantalla_completa) != completa and DisplayServer.get_name() != "headless":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if datos.pantalla_completa else DisplayServer.WINDOW_MODE_WINDOWED)


func guardar() -> void:
	var f := FileAccess.open(RUTA, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(datos, "\t"))
