extends Node
## Estado global de la partida: progreso, contadores y guardado automático (autoload `Estado`).
##
## En el build web, `user://` se guarda en el navegador (IndexedDB), así que la partida sobrevive
## entre visitas mientras Rena use la misma compu y el mismo navegador.
##
## Se guarda solo cada vez que algo cambia. Para que un corte (se cierra la pestaña, se apaga la
## compu) nunca deje la partida rota, se escribe primero un archivo aparte y recién después se
## reemplaza el bueno; y se guarda una copia del anterior (`.bak`) por si el principal se daña.

const VERSION := 1

## El bot de prueba (`-- --bot`) usa otra partida y la arranca de cero, para no tocar la de verdad.
## Con `-- --bot --bot-continuar` no la borra (para probar que se retoma bien).
var RUTA_GUARDADO := "user://partida.json"

## Todo lo que se guarda. Si se agrega un campo nuevo, ponerle un valor por defecto acá:
## las partidas viejas lo toman de este diccionario al cargar.
const POR_DEFECTO := {
	"version": VERSION,
	"zonas_completadas": [],   # ids de zona: ["prologo", "facu", ...]
	"progreso_zonas": {},      # zona a medio hacer -> lo que la zona necesita para retomarla
	"pedazos_carta": [],       # ids de los pedazos de la carta que ya tiene
	"oraciones": {},           # lugar -> intención elegida (nunca texto libre)
	"velas": 0,                # cuántas veces rezó en su cuarto (el texto NO se guarda)
	"ultima_vela": -999,       # el día del viaje en que prendió la última (una por día)
	"figuritas": [],           # ids de figuritas encontradas
	"postales_leidas": [],     # días de postal ya leídos
	"contador_que": 0,         # cuántas veces Oco dijo "¿qué?"
	"ayudas_de_oco": 0,        # cuántas veces tocó "Que lo haga Oco" (para los créditos)
	"pinturas": [],            # lo que pintó Rena (Areco): [{titulo, zona, png (base64)}]; se ven en su cuarto
}

var datos := {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if "--bot" in args:
		RUTA_GUARDADO = "user://partida_bot.json"
		if "--bot-continuar" not in args:
			_borrar_archivos()
	cargar()


# --- Guardar y cargar ---------------------------------------------------------

func guardar() -> void:
	var temporal := RUTA_GUARDADO + ".tmp"
	var archivo := FileAccess.open(temporal, FileAccess.WRITE)
	if archivo == null:
		push_error("No se pudo guardar la partida: %s" % FileAccess.get_open_error())
		return
	archivo.store_string(JSON.stringify(datos, "\t"))
	archivo.close()
	if FileAccess.file_exists(RUTA_GUARDADO):
		if FileAccess.file_exists(RUTA_GUARDADO + ".bak"):
			DirAccess.remove_absolute(_absoluta(RUTA_GUARDADO + ".bak"))
		DirAccess.rename_absolute(_absoluta(RUTA_GUARDADO), _absoluta(RUTA_GUARDADO + ".bak"))
	DirAccess.rename_absolute(_absoluta(temporal), _absoluta(RUTA_GUARDADO))


func cargar() -> void:
	datos = POR_DEFECTO.duplicate(true)
	for ruta in [RUTA_GUARDADO, RUTA_GUARDADO + ".bak"]:
		var leido = _leer(ruta)
		if leido is Dictionary:
			datos.merge(leido, true)
			if ruta != RUTA_GUARDADO:
				push_warning("La partida estaba dañada: se recuperó la copia anterior.")
			return


func _leer(ruta: String):
	if not FileAccess.file_exists(ruta):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(ruta))


## Borra la partida y empieza de cero (lo usa el modo de prueba).
func borrar_partida() -> void:
	_borrar_archivos()
	datos = POR_DEFECTO.duplicate(true)


func _borrar_archivos() -> void:
	for ruta in [RUTA_GUARDADO, RUTA_GUARDADO + ".bak", RUTA_GUARDADO + ".tmp"]:
		if FileAccess.file_exists(ruta):
			DirAccess.remove_absolute(_absoluta(ruta))
	# Las fotos de las zonas (las de la pared del cuarto) son parte de la partida.
	var carpeta := ruta_foto("x").get_base_dir()
	if DirAccess.dir_exists_absolute(carpeta):
		for archivo in DirAccess.get_files_at(carpeta):
			DirAccess.remove_absolute(_absoluta(carpeta.path_join(archivo)))


## Dónde se guarda la foto que se saca en una zona (la que después aparece en la pared del cuarto).
## El bot usa otra carpeta, como usa otra partida.
func ruta_foto(id_zona: String) -> String:
	var carpeta := "user://fotos_bot" if RUTA_GUARDADO.ends_with("_bot.json") else "user://fotos"
	return carpeta.path_join(id_zona + ".png")


func _absoluta(ruta: String) -> String:
	return ProjectSettings.globalize_path(ruta)


# --- Zonas --------------------------------------------------------------------

func completar_zona(id_zona: String) -> void:
	if id_zona not in datos.zonas_completadas:
		datos.zonas_completadas.append(id_zona)
	datos.progreso_zonas.erase(id_zona)
	guardar()


func zona_completada(id_zona: String) -> bool:
	return id_zona in datos.zonas_completadas


## Guarda cómo va una zona a medio hacer (lo llama `Zona.guardar_progreso`).
func guardar_progreso(id_zona: String, progreso: Dictionary) -> void:
	datos.progreso_zonas[id_zona] = progreso
	guardar()


## Cómo iba la zona la última vez, o un diccionario vacío si no había empezado.
func progreso_de(id_zona: String) -> Dictionary:
	return datos.progreso_zonas.get(id_zona, {})


func olvidar_progreso(id_zona: String) -> void:
	if datos.progreso_zonas.erase(id_zona):
		guardar()


# --- Lo demás -----------------------------------------------------------------

func agregar_pedazo_de_carta(id_zona: String) -> void:
	if id_zona not in datos.pedazos_carta:
		datos.pedazos_carta.append(id_zona)
	guardar()


## Llamar cada vez que un Oco dice "¿qué?". Sale en los créditos.
func oco_dijo_que() -> void:
	datos.contador_que += 1
	guardar()


# --- Las pinturas de Rena -----------------------------------------------------

## Guarda una pintura (la imagen del lienzo) con su título. Va adentro de la partida, en PNG.
func guardar_pintura(titulo: String, imagen: Image, zona := "") -> void:
	var png := imagen.save_png_to_buffer()
	datos.pinturas.append({"titulo": titulo, "zona": zona, "png": Marshalls.raw_to_base64(png)})
	guardar()


## Las pinturas guardadas: [{titulo, zona, textura}], de la más vieja a la más nueva.
func pinturas() -> Array:
	var lista := []
	for p in datos.get("pinturas", []):
		var img := Image.new()
		if img.load_png_from_buffer(Marshalls.base64_to_raw(String(p.get("png", "")))) != OK:
			continue
		lista.append({"titulo": String(p.get("titulo", "")), "zona": String(p.get("zona", "")),
			"textura": ImageTexture.create_from_image(img)})
	return lista
