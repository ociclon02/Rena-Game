extends Node
## Estado global de la partida: progreso, contadores y guardado automático.
##
## Se accede desde cualquier lado como `Estado` (es un autoload).
## En el build web, `user://` se guarda en el navegador (IndexedDB), así que la
## partida sobrevive entre visitas mientras Rena use la misma compu y el mismo navegador.

## El bot de prueba (`-- --bot`) usa otra partida y la arranca de cero, para no tocar la de verdad.
var RUTA_GUARDADO := "user://partida.json"

## Todo lo que se guarda. Si se agrega un campo nuevo, ponerle un valor por defecto acá:
## las partidas viejas lo toman de este diccionario al cargar.
var datos := {
	"zonas_completadas": [],   # ids de zona: ["prologo", "grupo", ...]
	"pedazos_carta": [],       # ids de los pedazos de la carta que ya tiene
	"oraciones": {},           # lugar -> intención elegida (nunca texto libre)
	"velas": 0,                # cuántas veces rezó en su cuarto (el texto NO se guarda)
	"figuritas": [],           # ids de figuritas encontradas
	"postales_leidas": [],     # días de postal ya leídos
	"contador_que": 0,         # cuántas veces Oco dijo "¿qué?"
}


func _ready() -> void:
	if "--bot" in OS.get_cmdline_user_args():
		RUTA_GUARDADO = "user://partida_bot.json"
		if FileAccess.file_exists(RUTA_GUARDADO):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(RUTA_GUARDADO))
	cargar()


func guardar() -> void:
	var archivo := FileAccess.open(RUTA_GUARDADO, FileAccess.WRITE)
	if archivo == null:
		push_error("No se pudo guardar la partida: %s" % FileAccess.get_open_error())
		return
	archivo.store_string(JSON.stringify(datos, "\t"))


func cargar() -> void:
	if not FileAccess.file_exists(RUTA_GUARDADO):
		return
	var leido = JSON.parse_string(FileAccess.get_file_as_string(RUTA_GUARDADO))
	if leido is Dictionary:
		datos.merge(leido, true)


func completar_zona(id_zona: String) -> void:
	if id_zona not in datos.zonas_completadas:
		datos.zonas_completadas.append(id_zona)
	guardar()


func zona_completada(id_zona: String) -> bool:
	return id_zona in datos.zonas_completadas


func agregar_pedazo_de_carta(id_zona: String) -> void:
	if id_zona not in datos.pedazos_carta:
		datos.pedazos_carta.append(id_zona)
	guardar()


## Llamar cada vez que un Oco dice "¿qué?". Sale en los créditos.
func oco_dijo_que() -> void:
	datos.contador_que += 1
	guardar()


## Sólo para pruebas: borra la partida.
func borrar_partida() -> void:
	if FileAccess.file_exists(RUTA_GUARDADO):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(RUTA_GUARDADO))
	_ready()
