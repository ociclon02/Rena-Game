extends Node
## Música y efectos de sonido (autoload `Sonido`).
##
##     Sonido.efecto("venta")                  # audio/sfx/venta.wav (u .ogg)
##     Sonido.musica("rifas")                  # audio/musica/rifas.ogg, con fundido y en loop
##     Sonido.atenuar_musica(true)             # baja la música (la biblioteca, momentos de silencio)
##     Sonido.set_volumen("Musica", 0.7)       # 0 a 1 (lo usan las opciones)
##
## Si falta un archivo, no suena nada y avisa una vez en la consola: se pueden reemplazar los
## sonidos provisorios por los definitivos con el mismo nombre sin tocar código.

const CARPETA_SFX := "res://audio/sfx"
const CARPETA_MUSICA := "res://audio/musica"
const EXTENSIONES := ["ogg", "wav", "mp3"]
const CANALES := 10                  ## cuántos efectos pueden sonar a la vez
const VOLUMEN_MUSICA_DB := -6.0
const ATENUADA_DB := -20.0

## Volumen propio de cada efecto (en dB), para que los que suenan mucho no cansen.
const VOLUMENES := {
	"letra": -14.0, "hover": -16.0, "paso": -12.0, "click": -8.0, "pop": -10.0,
	"brillo": -8.0, "shh": -4.0, "puerta": -8.0,
}
## El tono de la "voz" de cada personaje cuando habla (las letras que suenan al escribirse).
const VOCES := {"Oco": 0.78, "Rena": 1.22, "Profe": 0.62, "Bibliotecaria": 1.05, "": 1.0}

var _canales: Array[AudioStreamPlayer] = []
var _siguiente := 0
var _musica: Array[AudioStreamPlayer] = []
var _musica_actual := ""
var _cual := 0
var _atenuada := false
var _cache := {}
var _avisados := {}
var _ultimo := {}                    ## efecto -> cuándo sonó (para no ametrallar)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for bus in ["Musica", "Efectos"]:
		if AudioServer.get_bus_index(bus) == -1:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, "Master")
	for i in CANALES:
		var p := AudioStreamPlayer.new()
		p.bus = "Efectos"
		add_child(p)
		_canales.append(p)
	for i in 2:
		var m := AudioStreamPlayer.new()
		m.bus = "Musica"
		m.volume_db = -80.0
		add_child(m)
		_musica.append(m)


# --- Efectos ------------------------------------------------------------------

## Suena un efecto. `tono` cambia la altura (1 = normal); `variacion` le da un poco de azar
## para que el mismo sonido repetido no parezca una máquina.
func efecto(nombre: String, volumen_db := 0.0, tono := 1.0, variacion := 0.06) -> void:
	var ahora := Time.get_ticks_msec()
	if ahora - int(_ultimo.get(nombre, -1000)) < 35:
		return
	_ultimo[nombre] = ahora
	var stream := _cargar(CARPETA_SFX, nombre)
	if stream == null:
		return
	var p := _canales[_siguiente]
	_siguiente = (_siguiente + 1) % CANALES
	p.stream = stream
	p.volume_db = volumen_db + VOLUMENES.get(nombre, 0.0)
	p.pitch_scale = maxf(0.1, tono * (1.0 + randf_range(-variacion, variacion)))
	p.play()


## La "voz" de alguien: una letrita con su tono (la usa la caja de diálogo al escribir).
func voz(quien: String) -> void:
	efecto("letra", 0.0, VOCES.get(quien, 0.95), 0.04)


# --- Música -------------------------------------------------------------------

## Pasa a otra música con un fundido cruzado. "" la apaga. Si ya está sonando esa, no hace nada.
func musica(nombre: String, fundido := 1.2) -> void:
	if nombre == _musica_actual:
		return
	_musica_actual = nombre
	var sale := _musica[_cual]
	_cual = 1 - _cual
	var entra := _musica[_cual]
	if sale.playing:
		var tw := create_tween()
		tw.tween_property(sale, "volume_db", -80.0, fundido)
		tw.tween_callback(sale.stop)
	if nombre == "":
		return
	var stream := _cargar(CARPETA_MUSICA, nombre)
	if stream == null:
		return
	if stream is AudioStreamOggVorbis or stream is AudioStreamMP3:
		stream.loop = true
	elif stream is AudioStreamWAV:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_end = int(stream.get_length() * stream.mix_rate)
	entra.stream = stream
	entra.volume_db = -40.0
	entra.play()
	var t2 := create_tween()
	t2.tween_property(entra, "volume_db", _volumen_musica(), fundido)


## Baja (o vuelve a subir) la música actual, por ejemplo en la biblioteca.
func atenuar_musica(si: bool, segundos := 0.8) -> void:
	_atenuada = si
	var m := _musica[_cual]
	if m.playing:
		create_tween().tween_property(m, "volume_db", _volumen_musica(), segundos)


## Cambia la velocidad de la música (1 = normal). Para el contrarreloj de las rifas.
func ritmo_musica(factor: float) -> void:
	_musica[_cual].pitch_scale = factor


func _volumen_musica() -> float:
	return VOLUMEN_MUSICA_DB + (ATENUADA_DB if _atenuada else 0.0)


# --- Volumen general ----------------------------------------------------------

## `bus`: "Master", "Musica" o "Efectos". `lineal`: de 0 (mudo) a 1.
func set_volumen(bus: String, lineal: float) -> void:
	var i := AudioServer.get_bus_index(bus)
	if i == -1:
		return
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(lineal, 0.0001)))
	AudioServer.set_bus_mute(i, lineal <= 0.001)


func get_volumen(bus: String) -> float:
	var i := AudioServer.get_bus_index(bus)
	if i == -1 or AudioServer.is_bus_mute(i):
		return 0.0
	return db_to_linear(AudioServer.get_bus_volume_db(i))


func _exit_tree() -> void:
	for p in _canales + _musica:
		p.stop()
		p.stream = null
	_cache.clear()


# --- Archivos -----------------------------------------------------------------

func _cargar(carpeta: String, nombre: String) -> AudioStream:
	var clave := carpeta + "/" + nombre
	if _cache.has(clave):
		return _cache[clave]
	var stream: AudioStream = null
	for ext in EXTENSIONES:
		var ruta := "%s/%s.%s" % [carpeta, nombre, ext]
		if ResourceLoader.exists(ruta):
			stream = load(ruta)
			break
	if stream == null and not _avisados.has(clave):
		_avisados[clave] = true
		push_warning("Sonido: falta %s (.ogg o .wav)" % clave)
	_cache[clave] = stream
	return stream
