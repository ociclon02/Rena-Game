class_name JuegoDeRitmo
extends CanvasLayer
## El juego de ritmo: bajan flechitas por cuatro carriles y hay que tocarlas cuando pasan por la
## línea (flechitas o WASD, o click en el carril). No se pierde: al final dice cómo te fue.
##
##     var r := await JuegoDeRitmo.jugar(self, cancion)
##     # r = {"perfectas": 30, "buenas": 12, "pifiadas": 5, "combo": 22, "precision": 0.84}
##
## `cancion` es un diccionario: {id, titulo, artista, bpm, pulsos, duracion, inicio, semilla}.
##   - `pulsos`: en cuántas partes se divide cada tiempo (2 en 4/4, corcheas; 3 en 6/8).
##   - `duracion`: cuántos segundos se juegan (un pedazo de la canción).
##   - `inicio`: desde qué segundo de la canción se empieza (para jugar el estribillo, por ejemplo).
## **El audio:** si existe `res://audio/canciones/<id>.ogg` (o .mp3), suena la canción de verdad y
## las flechitas van con ella. Esa carpeta no se sube al repo (las canciones tienen derechos): se
## pone sólo en la compu donde se arma el juego para Rena. Si no está, suena un metrónomo.
## Las flechitas por ahora se arman solas a partir del BPM; se pueden reemplazar por un mapa a mano.

signal terminado(resultado: Dictionary)

const CARRILES := ["mover_izquierda", "mover_abajo", "mover_arriba", "mover_derecha"]
const COLORES := [Color(0.95, 0.45, 0.65), Color(0.45, 0.7, 0.95), Color(0.5, 0.85, 0.55), Color(1.0, 0.8, 0.35)]
const X0 := 186.0
const ANCHO_CARRIL := 36.0
const LINEA := 226.0
const VELOCIDAD := 170.0              ## píxeles por segundo que bajan las flechitas
const PERFECTA := 0.07
const BUENA := 0.14
const CUENTA := 4                     ## tiempos de "3, 2, 1, ¡ya!" antes de la primera

var cancion := {}

var _notas: Array = []                ## {t, carril, estado: ""/"perfecta"/"buena"/"pifiada"}
var _t := -1.0
var _audio: AudioStreamPlayer
var _con_audio := false
var _arranco := false
var _beat := 0.5
var _ultimo_tic := -99
var _perfectas := 0
var _buenas := 0
var _pifiadas := 0
var _combo := 0
var _combo_max := 0
var _brillo := [0.0, 0.0, 0.0, 0.0]
var _cartel: Label
var _marcador: Label
var _lienzo: Control
var _terminando := false
var _fin := 0.0


static func jugar(padre: Node, c: Dictionary) -> Dictionary:
	var j := JuegoDeRitmo.new()
	j.cancion = c
	padre.add_child(j)
	var r: Dictionary = await j.terminado
	return r


## Si la canción de verdad está en la compu.
static func tiene_audio(id: String) -> bool:
	for ext in ["ogg", "mp3", "wav"]:
		if ResourceLoader.exists("res://audio/canciones/%s.%s" % [id, ext]):
			return true
	return false


func _ready() -> void:
	layer = 22
	_beat = 60.0 / float(cancion.get("bpm", 120.0))
	var duracion: float = cancion.get("duracion", 60.0)
	if Dialogo.auto_avance:
		duracion = minf(duracion, 10.0)      # el bot no necesita la canción entera
	_armar_notas(duracion)
	_fin = duracion + CUENTA * _beat + 1.2

	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_click)
	add_child(_lienzo)
	var titulo := Ui.etiqueta("%s\n%s" % [cancion.get("titulo", ""), cancion.get("artista", "")], 9, Color.WHITE)
	titulo.position = Vector2(16, 20)
	_lienzo.add_child(titulo)
	_marcador = Ui.etiqueta("", 9, Color.WHITE)
	_marcador.position = Vector2(352, 20)
	_lienzo.add_child(_marcador)
	_cartel = Ui.etiqueta("", 12, Color.WHITE)
	_cartel.position = Vector2(332, 130)
	_lienzo.add_child(_cartel)
	var teclas := Ui.etiqueta(Guion.texto("cena/textos", "ritmo_teclas"), 7, Color(1, 1, 1, 0.7))
	teclas.position = Vector2(16, 246)
	_lienzo.add_child(teclas)

	_audio = AudioStreamPlayer.new()
	_audio.bus = "Musica"
	add_child(_audio)
	var id: String = cancion.get("id", "")
	for ext in ["ogg", "mp3", "wav"]:
		var ruta := "res://audio/canciones/%s.%s" % [id, ext]
		if ResourceLoader.exists(ruta):
			_audio.stream = load(ruta)
			_con_audio = true
			break
	Sonido.atenuar_musica(true)
	_actualizar_marcador()


## Arma las flechitas a partir del BPM: una en cada tiempo, y más en las partes "fuertes".
## Con la misma semilla salen siempre las mismas (la canción se aprende).
func _armar_notas(duracion: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(cancion.get("semilla", 7))
	var pulsos: int = cancion.get("pulsos", 2)
	var paso := _beat / pulsos
	var beats := int(duracion / _beat)
	var carril := 0
	for b in beats:
		var fuerte := (b / 8) % 2 == 1             # cada ocho tiempos, cambia la intensidad
		for p in pulsos:
			var t := b * _beat + p * paso + CUENTA * _beat
			var poner := p == 0 and rng.randf() < 0.92
			if p != 0:
				poner = rng.randf() < (0.45 if fuerte else 0.12)
			if not poner:
				continue
			var salto := rng.randi_range(1, 3) if rng.randf() < 0.7 else 0
			carril = (carril + salto) % 4
			_notas.append({"t": t, "carril": carril, "estado": ""})
			# Al empezar cada compás fuerte, dos a la vez.
			if fuerte and p == 0 and b % 4 == 0:
				_notas.append({"t": t, "carril": (carril + 2) % 4, "estado": ""})


func _process(delta: float) -> void:
	if _con_audio and not _arranco:
		_arranco = true
		_audio.play(_desde())
	if _con_audio and _audio.playing:
		_t = _audio.get_playback_position() + AudioServer.get_time_since_last_mix() \
			- AudioServer.get_output_latency() - _desde()
	else:
		_t = maxf(_t, 0.0) + delta
	# El metrónomo (si no está la canción) y la cuenta.
	var tic := int(floor(_t / _beat))
	if tic != _ultimo_tic:
		_ultimo_tic = tic
		if tic < CUENTA:
			_cartel.text = str(CUENTA - tic - 1) if tic < CUENTA - 1 else Guion.texto("cena/textos", "ritmo_ya")
			Sonido.efecto("ding" if tic == CUENTA - 1 else "click")
		elif not _con_audio:
			Sonido.efecto("click", -4.0, 1.3 if tic % 4 == 0 else 1.0, 0.0)
	for i in 4:
		_brillo[i] = maxf(0.0, _brillo[i] - delta * 4.0)
	for n in _notas:
		if n.estado == "" and _t > n.t + BUENA:
			n.estado = "pifiada"
			_pifiadas += 1
			_combo = 0
			_cartelito("ritmo_pifiada")
	if Dialogo.auto_avance:
		for n in _notas:
			if n.estado == "" and absf(_t - n.t) < 0.02:
				_tocar(n.carril)
	_lienzo.queue_redraw()
	if _t > _fin and not _terminando:
		_terminar()


## Desde qué segundo del archivo suena: la cuenta va justo antes de `inicio`.
func _desde() -> float:
	return maxf(0.0, float(cancion.get("inicio", 0.0)) - CUENTA * _beat)


func _unhandled_input(event: InputEvent) -> void:
	for i in 4:
		if event.is_action_pressed(CARRILES[i]):
			get_viewport().set_input_as_handled()
			_tocar(i)
			return


func _click(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var i := int((event.position.x - X0) / ANCHO_CARRIL)
		if i >= 0 and i < 4:
			_tocar(i)


func _tocar(carril: int) -> void:
	if _terminando:
		return
	_brillo[carril] = 1.0
	var mejor = null
	for n in _notas:
		if n.estado == "" and n.carril == carril and absf(_t - n.t) <= BUENA:
			if mejor == null or absf(_t - n.t) < absf(_t - mejor.t):
				mejor = n
	if mejor == null:
		return
	if absf(_t - mejor.t) <= PERFECTA:
		mejor.estado = "perfecta"
		_perfectas += 1
		_cartelito("ritmo_perfecta")
	else:
		mejor.estado = "buena"
		_buenas += 1
		_cartelito("ritmo_buena")
	_combo += 1
	_combo_max = maxi(_combo_max, _combo)
	Sonido.efecto("pop", -8.0, 1.0 + carril * 0.12, 0.0)
	_actualizar_marcador()


func _cartelito(clave: String) -> void:
	if _t < CUENTA * _beat:
		return
	_cartel.text = Guion.texto("cena/textos", clave)
	_actualizar_marcador()


func _actualizar_marcador() -> void:
	_marcador.text = Guion.texto("cena/textos", "ritmo_marcador", {"combo": _combo, "puntos": _perfectas * 100 + _buenas * 50})


func _terminar() -> void:
	_terminando = true
	if _audio.playing:
		var tw := create_tween()
		tw.tween_property(_audio, "volume_db", -40.0, 1.0)
		await tw.finished
		_audio.stop()
	Sonido.atenuar_musica(false)
	var total := maxi(_notas.size(), 1)
	var r := {
		"perfectas": _perfectas, "buenas": _buenas, "pifiadas": _pifiadas, "combo": _combo_max,
		"precision": (_perfectas + _buenas * 0.6) / float(total),
	}
	terminado.emit(r)
	queue_free()


func _dibujar() -> void:
	var l := _lienzo
	l.draw_rect(Rect2(0, 0, 480, 270), Color(0.1, 0.08, 0.14, 0.88))
	for i in 4:
		var x := X0 + i * ANCHO_CARRIL
		l.draw_rect(Rect2(x + 2, 0, ANCHO_CARRIL - 4, 270), Color(1, 1, 1, 0.04 + _brillo[i] * 0.12))
		_flecha(l, Vector2(x + ANCHO_CARRIL / 2.0, LINEA), i, COLORES[i].darkened(0.5).lerp(COLORES[i], _brillo[i]), false)
	for n in _notas:
		if n.estado == "perfecta" or n.estado == "buena":
			continue
		var y: float = LINEA - (n.t - _t) * VELOCIDAD
		if y < -20.0 or y > 290.0:
			continue
		var col: Color = COLORES[n.carril]
		if n.estado == "pifiada":
			col = col.darkened(0.6)
		_flecha(l, Vector2(X0 + n.carril * ANCHO_CARRIL + ANCHO_CARRIL / 2.0, y), n.carril, col, true)


## Una flechita que apunta para el lado de su carril (← ↓ ↑ →).
func _flecha(l: Control, c: Vector2, carril: int, col: Color, llena: bool) -> void:
	var ang: float = [PI, PI / 2.0, -PI / 2.0, 0.0][carril]
	var pts := PackedVector2Array()
	for p in [Vector2(12, 0), Vector2(0, -12), Vector2(0, -5), Vector2(-12, -5), Vector2(-12, 5), Vector2(0, 5), Vector2(0, 12)]:
		pts.append(c + p.rotated(ang))
	if llena:
		l.draw_colored_polygon(pts, col)
	pts.append(pts[0])
	l.draw_polyline(pts, col.lightened(0.3) if llena else col, 2.0)
