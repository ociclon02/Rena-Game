class_name JuegoLetras
extends CanvasLayer
## El juego de las letras de Jobs (Oco, 21/12): sale un tema y están las letras de la A a la Z. Por
## turnos, cada uno dice un nombre del tema y tacha su inicial; pierde la ronda el que tarda más de 10
## segundos. Ejemplo real: Oco dijo "Jennifer Aniston" (tachó la J) y Rena "Florence Pugh" (la F).
##
##   - Rena (la jugadora) escribe el nombre con el teclado y aprieta Enter. Si la inicial está libre,
##     se tacha; si no, avisa y el reloj sigue. No se controla que el nombre exista (como en la mesa).
##   - Oco piensa solo: cuantas menos letras quedan, más tarda y más fácil es que se trabe.
##   - 3 temas (rondas). La primera la empieza Oco con "Jennifer Aniston", como pasó.
##
##     var r := await JuegoLetras.jugar(self)
##     # r = {"rena": 2, "oco": 1, "temas": ["actrices", "animales", "paises"]}
##
## Lo que escribe Rena se busca en la lista del tema (dialogos/jobs_letras.txt), sin importar mayúsculas
## ni tildes y perdonando 1 o 2 letras mal; si no está, Oco duda ("¿eso existe?") y no se tacha nada.
## Textos: dialogos/jobs.txt (letras_*). Países, animales y comidas son ideas mías (💡).

signal terminado(resultado: Dictionary)

var ropas := {}                             ## ver `jugar`

const LETRAS := "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
const SEGUNDOS := 10.0
const FICHA := 26.0
const PASO := 30.0
const X0 := 47.0
const Y0 := 62.0
const SIN_TILDE := {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U", "Ñ": "N"}
const TILDES := {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ü": "u", "ñ": "n", "ë": "e", "ï": "i",
	"ö": "o", "à": "a", "è": "e", "ç": "c"}
const RONDAS := 3
## Los temas. El primero va siempre (el real); de los otros, dos al azar. Las listas de lo que vale:
## `dialogos/jobs_letras.txt` (las 3 primeras de cada renglón son las que se le ocurren a Oco).
## `personas`: vale "nombre apellido" sin el del medio, y si escribe sólo el nombre le pregunta cuál.
const TEMAS := [
	{"lista": "actrices", "texto": "letras_tema_actrices", "personas": true},
	{"lista": "paises", "texto": "letras_tema_paises", "personas": false},
	{"lista": "animales", "texto": "letras_tema_animales", "personas": false},
	{"lista": "comidas", "texto": "letras_tema_comidas", "personas": false},
]

var ronda := 0
var turno := "oco"
var puntos := {"rena": 0, "oco": 0}
var tachadas := {}                           ## letra -> segundos desde que se tachó (para la animación)
var tiempo := SEGUNDOS
var corriendo := false
var estado := "nada"                         ## nada, jugando, fin
var escrito := ""                            ## lo que va escribiendo Rena
var burbuja := {"rena": "", "oco": ""}
var _esperando_rena := false
var _respuesta := ""
var _error_t := 0.0                          ## sacudida del cuadro de Rena
var _aviso := ""
var _aviso_t := 0.0
var _ultimo_tic := 99
var _t := 0.0
var _lienzo: Control
var _cartel: Label
var _pista_label: Label
var _img := {}
var _temas: Array = []                       ## los de esta partida
var _entradas: Array = []                    ## lo que vale en el tema actual (ver `_cargar_tema`)


## `ropas`: el aspecto de cada uno en esta zona ({"rena": "rena_jobs"}); si falta, el de siempre.
static func jugar(padre: Node, ropas := {}) -> Dictionary:
	var j := JuegoLetras.new()
	j.ropas = ropas
	padre.add_child(j)
	var r: Dictionary = await j.terminado
	return r


func _texto(k: String) -> String:
	return Guion.texto("jobs/textos", k)


func _ready() -> void:
	layer = 10
	for quien in ["rena", "oco"]:
		_img[quien] = Personaje.hoja(ropas.get(quien, quien), "quieta", "abajo")
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	add_child(_lienzo)
	_cartel = Ui.etiqueta("", 18, Color(1, 0.95, 0.8))
	_cartel.add_theme_color_override("font_outline_color", Color(0.2, 0.1, 0.15))
	_cartel.add_theme_constant_override("outline_size", 6)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(420, 30)
	_cartel.position = Vector2(30, 120)
	_cartel.pivot_offset = _cartel.size / 2.0
	_cartel.modulate.a = 0.0
	add_child(_cartel)
	_pista_label = Ui.etiqueta(_texto("letras_pista"), 8, Color(1, 0.95, 0.85, 0.85))
	_pista_label.position = Vector2(88, 152)
	_pista_label.visible = false
	add_child(_pista_label)
	_jugar()


func _otro(quien: String) -> String:
	return "oco" if quien == "rena" else "rena"


func _jugar() -> void:
	await get_tree().create_timer(0.4).timeout
	estado = "jugando"
	var otros: Array = TEMAS.slice(1)
	otros.shuffle()
	_temas = [TEMAS[0]] + otros.slice(0, RONDAS - 1)
	for r in RONDAS:
		ronda = r
		_cargar_tema(_temas[r])
		tachadas.clear()
		burbuja = {"rena": "", "oco": ""}
		tiempo = SEGUNDOS
		turno = "oco" if r % 2 == 0 else "rena"
		await _cartelito(_texto("letras_tema") % _texto(_temas[r].texto), 1.8)
		await _cartelito(_texto("letras_empieza") % _texto("nombre_" + turno), 1.0)
		var perdio := ""
		while perdio == "" and tachadas.size() < LETRAS.length():
			if await _un_turno():
				turno = _otro(turno)
			else:
				perdio = turno
		if perdio == "":
			await _cartelito(_texto("letras_todas"), 2.0)
		else:
			var gano := _otro(perdio)
			puntos[gano] += 1
			Sonido.efecto("golpe", -4.0)
			await _cartelito(_texto("letras_sin_tiempo") % _texto("nombre_" + perdio), 1.8)
			Sonido.efecto("ding")
			await _cartelito(_texto("letras_ronda") % _texto("nombre_" + gano), 1.4)
	estado = "fin"
	await _cartelito(_texto("letras_fin") % [puntos.rena, puntos.oco], 2.5)
	terminado.emit({"rena": puntos.rena, "oco": puntos.oco, "temas": _temas.map(func(t): return t.lista)})
	queue_free()


## Un turno: devuelve false si al que le toca se le acabó el tiempo.
func _un_turno() -> bool:
	tiempo = SEGUNDOS
	_ultimo_tic = 99
	burbuja[turno] = ""
	var nombre := ""
	corriendo = true
	if turno == "rena" and not Dialogo.auto_avance:
		escrito = ""
		_respuesta = ""
		_pista_label.visible = ronda == 0
		_esperando_rena = true
		while tiempo > 0.0 and _respuesta == "":
			await get_tree().process_frame
		_esperando_rena = false
		_pista_label.visible = false
		nombre = _respuesta
		if nombre != "":
			burbuja.rena = nombre
	else:
		nombre = await _pensar(turno)
	corriendo = false
	if nombre == "":
		tiempo = 0.0
		return false
	_tachar(_inicial(nombre))
	await get_tree().create_timer(0.8).timeout
	return true


## Oco (o el bot que juega por Rena) piensa un nombre con una letra libre y lo escribe en su burbuja.
## Devuelve "" si no se le ocurre nada (y deja correr el reloj hasta el final).
func _pensar(quien: String) -> String:
	var libres: Array = []                   # uno por letra libre
	var vistas := {}
	var todas: Array = _entradas.duplicate()
	todas.shuffle()
	for e in todas:
		if (e.oco or quien == "rena") and not tachadas.has(e.inicial) and not vistas.has(e.inicial):
			vistas[e.inicial] = true
			libres.append(e.texto)
	# La primera ronda empieza como pasó: Oco con Jennifer Aniston y Rena con Florence Pugh.
	var primero := ""
	if ronda == 0 and quien == "oco" and tachadas.is_empty():
		primero = "Jennifer Aniston"
	elif ronda == 0 and quien == "rena" and tachadas.size() == 1:
		primero = "Florence Pugh"
	if primero != "":
		libres = [primero]
	var frac := tachadas.size() / float(LETRAS.length())
	var falla: bool = libres.is_empty() or (primero == "" and randf() < 0.03 + 0.5 * frac * frac)
	if falla:
		if Dialogo.auto_avance:              # el bot de prueba no espera los 10 segundos enteros
			tiempo = minf(tiempo, 2.5)
		while tiempo > 0.0:
			if tiempo < 3.0:
				burbuja[quien] = _texto("letras_duda_2")
			elif tiempo < 6.5:
				burbuja[quien] = _texto("letras_duda")
			await get_tree().process_frame
		return ""
	var espera := randf_range(1.0, 3.0) + 4.0 * frac
	if primero != "":
		espera = 1.6
	if Dialogo.auto_avance:
		espera *= 0.25
	while SEGUNDOS - tiempo < espera:
		await get_tree().process_frame
	var nombre: String = libres[0]
	for i in nombre.length():
		burbuja[quien] = nombre.substr(0, i + 1)
		if i % 2 == 0:
			Sonido.efecto("click", -14.0, 1.6)
		await get_tree().create_timer(0.035).timeout
	return nombre


func _inicial(s: String) -> String:
	var c := s.strip_edges().substr(0, 1).to_upper()
	c = SIN_TILDE.get(c, c)
	return c if c != "" and LETRAS.contains(c) else ""


func _tachar(letra: String) -> void:
	tachadas[letra] = 0.0
	Sonido.efecto("pop")


# --- Lo que escribe Rena ------------------------------------------------------------------------

func _input(event: InputEvent) -> void:
	if not _esperando_rena or not event is InputEventKey or not event.pressed:
		return
	var k := event as InputEventKey
	get_viewport().set_input_as_handled()
	if k.keycode == KEY_BACKSPACE:
		escrito = escrito.left(-1)
	elif k.keycode == KEY_ENTER or k.keycode == KEY_KP_ENTER:
		if not k.echo:
			_enviar()
	elif k.unicode >= 32 and escrito.length() < 26:
		escrito += char(k.unicode)
		Sonido.efecto("click", -16.0, 1.8)


func _enviar() -> void:
	var limpio := escrito.strip_edges()
	var ini := _inicial(limpio)
	if limpio.length() < 2 or ini == "":
		_error("")
		return
	if tachadas.has(ini):
		_error(_texto("letras_tachada") % ini)
		return
	var e = _buscar(limpio)
	if e == null:
		var falta := _falta(limpio)
		burbuja.oco = falta if falta != "" else _texto("letras_no_vale")
		_error("")
		return
	_respuesta = e.texto                     # bien escrito (si tenía un error, se corrige)


# --- Las listas ----------------------------------------------------------------------------------

## Lee la lista del tema: cada renglón, una letra; separados por comas; las barras, formas de lo mismo.
func _cargar_tema(tema: Dictionary) -> void:
	_entradas.clear()
	for renglon in Guion.lista("jobs_letras/" + tema.lista):
		var k := 0
		for item: String in renglon.split(","):
			var formas: PackedStringArray = item.strip_edges().split("/", false)
			for i in formas.size():
				var f := formas[i].strip_edges()
				var n := _normal(f)
				if n == "" or _inicial(f) == "":
					continue
				_entradas.append({"texto": f, "norm": n, "palabras": n.split(" "), "oco": k < 3 and i == 0,
					"inicial": _inicial(f)})
			k += 1


## Minúsculas, sin tildes, sin signos ("Taylor-Joy" -> "taylor joy").
func _normal(s: String) -> String:
	var t := s.to_lower()
	for k in TILDES:
		t = t.replace(k, TILDES[k])
	var res := ""
	for ch in t:
		res += ch if (ch >= "a" and ch <= "z") or (ch >= "0" and ch <= "9") else " "
	return " ".join(res.split(" ", false))


## La entrada de la lista que escribió (con 1 o 2 letras mal), o null.
func _buscar(escrito_: String):
	var n := _normal(escrito_)
	if n == "":
		return null
	var personas: bool = _temas[ronda].personas
	var p := n.split(" ")
	var mejor = null
	var mejor_d := 99
	for e in _entradas:
		if e.norm[0] != n[0]:
			continue
		var d := _distancia(n, e.norm)
		if not personas:
			d = mini(d, _distancia(_singular(n), _singular(e.norm)))
		elif p.size() >= 2 and e.palabras.size() >= 2:
			d = mini(d, _distancia(p[0], e.palabras[0]) + _distancia(p[-1], e.palabras[-1]))   # sin el del medio
		if d < mejor_d:
			mejor_d = d
			mejor = e
	var tolera := 0 if n.length() <= 3 else (1 if n.length() <= 6 else 2)
	return mejor if mejor_d <= tolera else null


## Si escribió sólo el nombre (o sólo el apellido) de una persona de la lista, qué le pregunta Oco.
func _falta(escrito_: String) -> String:
	var n := _normal(escrito_)
	if not _temas[ronda].personas or n == "" or " " in n:
		return ""
	for e in _entradas:
		if e.palabras.size() >= 2 and _distancia(n, e.palabras[0]) <= 1:
			return _texto("letras_falta_apellido") % escrito_.strip_edges().capitalize()
	for e in _entradas:
		if e.palabras.size() >= 2 and _distancia(n, e.palabras[-1]) <= 1:
			return _texto("letras_falta_nombre")
	return ""


func _singular(s: String) -> String:
	if s.ends_with("es") and s.length() > 4:
		return s.left(-2)
	return s.left(-1) if s.ends_with("s") and s.length() > 3 else s


## Cuántas letras hay que cambiar para pasar de `a` a `b` (Levenshtein).
func _distancia(a: String, b: String) -> int:
	if absi(a.length() - b.length()) > 3:
		return 99
	var antes := range(b.length() + 1)
	for i in a.length():
		var ahora := [i + 1]
		for j in b.length():
			var cambio: int = antes[j] + (0 if a[i] == b[j] else 1)
			ahora.append(mini(mini(antes[j + 1] + 1, ahora[j] + 1), cambio))
		antes = ahora
	return antes[b.length()]


func _error(aviso: String) -> void:
	_error_t = 0.3
	Sonido.efecto("golpe", -8.0, 1.4)
	if aviso != "":
		_aviso = aviso
		_aviso_t = 1.6


func _process(delta: float) -> void:
	_t += delta
	_error_t = maxf(0.0, _error_t - delta)
	_aviso_t = maxf(0.0, _aviso_t - delta)
	for l in tachadas:
		tachadas[l] += delta
	if corriendo:
		tiempo = maxf(0.0, tiempo - delta)
		var seg := int(ceil(tiempo))
		if seg <= 3 and seg != _ultimo_tic and tiempo > 0.0:
			_ultimo_tic = seg
			Sonido.efecto("click", -4.0, 0.7)
	_lienzo.queue_redraw()


func _cartelito(texto: String, segundos: float) -> void:
	_cartel.text = texto
	_cartel.scale = Vector2(0.6, 0.6)
	var tw: Tween = _cartel.create_tween()
	tw.set_parallel()
	tw.tween_property(_cartel, "modulate:a", 1.0, 0.15)
	tw.tween_property(_cartel, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(segundos).timeout
	var tw2: Tween = _cartel.create_tween()
	tw2.tween_property(_cartel, "modulate:a", 0.0, 0.2)
	await tw2.finished


# --- Dibujo ------------------------------------------------------------------------------------

func _dibujar() -> void:
	var c := _lienzo
	var f := ThemeDB.fallback_font
	# La mesa de madera, con la luz de arriba.
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.16, 0.11, 0.1))
	var mesa := Rect2(14, 6, 452, 258)
	c.draw_rect(mesa.grow(2), Color(0.25, 0.15, 0.1))
	c.draw_rect(mesa, Color(0.52, 0.34, 0.21))
	for k in 9:
		var y := mesa.position.y + 14.0 + k * 28.0 + sin(k * 1.7) * 4.0
		c.draw_line(Vector2(mesa.position.x, y), Vector2(mesa.end.x, y + sin(k) * 3.0), Color(0.45, 0.28, 0.17), 1.0)
	c.draw_circle(Vector2(240, 100), 200, Color(1, 0.9, 0.6, 0.05))
	# El tablero de cartón con el tema.
	var tablero := Rect2(X0 - 10, 22, 13 * PASO + 16, 112)
	c.draw_rect(tablero.grow(1) , Color(0.3, 0.2, 0.15, 0.5))
	c.draw_rect(Rect2(tablero.position + Vector2(2, 3), tablero.size), Color(0, 0, 0, 0.25))
	c.draw_rect(tablero, Color(0.93, 0.86, 0.7))
	c.draw_rect(tablero.grow(-3), Color(0.85, 0.3, 0.3), false, 1.0)
	if estado != "nada":
		var tema: String = _texto(_temas[ronda].texto)
		c.draw_string(f, Vector2(tablero.position.x, 42), tema.to_upper(), HORIZONTAL_ALIGNMENT_CENTER, tablero.size.x, 12, Color(0.55, 0.15, 0.2))
		c.draw_string(f, Vector2(tablero.position.x, 128), _texto("letras_ronda_n") % [ronda + 1, RONDAS], HORIZONTAL_ALIGNMENT_CENTER, tablero.size.x, 8, Color(0.45, 0.35, 0.3))
	# Las fichas.
	for i in LETRAS.length():
		var l := LETRAS[i]
		var pos := Vector2(X0 + (i % 13) * PASO, Y0 + (i / 13) * 34)
		var ficha := Rect2(pos, Vector2(FICHA, FICHA))
		var hecha: bool = tachadas.has(l)
		var t: float = tachadas.get(l, 99.0)
		if hecha and t < 0.25:
			ficha = ficha.grow(2.0 * sin(t / 0.25 * PI))
		c.draw_rect(Rect2(ficha.position + Vector2(1, 2), ficha.size), Color(0, 0, 0, 0.25))
		c.draw_rect(ficha, Color(0.78, 0.74, 0.68) if hecha else Color(1, 0.98, 0.92))
		c.draw_rect(ficha, Color(0.5, 0.38, 0.3), false, 1.0)
		c.draw_string(f, ficha.position + Vector2(0, 19), l, HORIZONTAL_ALIGNMENT_CENTER, ficha.size.x, 14,
			Color(0.55, 0.5, 0.48) if hecha else Color(0.25, 0.18, 0.18))
		if hecha:
			var g := clampf(t / 0.2, 0.0, 1.0)
			var a := ficha.position + Vector2(3, 3)
			var b := ficha.end - Vector2(3, 3)
			c.draw_line(a, a.lerp(b, g), Color(0.85, 0.15, 0.2), 2.5)
			var a2 := Vector2(b.x, a.y)
			var b2 := Vector2(a.x, b.y)
			c.draw_line(a2, a2.lerp(b2, clampf(g * 2.0 - 1.0, 0.0, 1.0)), Color(0.85, 0.15, 0.2), 2.5)
	# El reloj: una barra que se vacía (roja en los últimos 3 segundos) y los segundos.
	if estado == "jugando":
		var barra := Rect2(110, 140, 240, 8)
		var fr := tiempo / SEGUNDOS
		var col := Color(0.35, 0.75, 0.4) if tiempo > 6.0 else (Color(0.95, 0.75, 0.2) if tiempo > 3.0 else Color(0.9, 0.25, 0.25))
		c.draw_rect(barra.grow(1), Color(0.2, 0.12, 0.1))
		c.draw_rect(barra, Color(0.3, 0.2, 0.17))
		c.draw_rect(Rect2(barra.position, Vector2(barra.size.x * fr, barra.size.y)), col)
		var sacude := sin(_t * 40.0) * 1.5 if corriendo and tiempo <= 3.0 else 0.0
		c.draw_string(f, Vector2(356 + sacude, 149), str(int(ceil(tiempo))), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, col)
	# Rena y Oco, con su burbuja.
	for quien in ["rena", "oco"]:
		var activo: bool = quien == turno and estado == "jugando"
		var px := 30.0 if quien == "rena" else 402.0
		var salto := absf(sin(_t * 5.0)) * 2.0 if activo and corriendo else 0.0
		var tex: Texture2D = _img.get(quien)
		if tex:
			c.draw_texture_rect_region(tex, Rect2(px, 162 - salto, 48, 96), Rect2(0, 0, 24, 48),
				Color.WHITE if activo else Color(0.65, 0.6, 0.65))
		c.draw_string(f, Vector2(px - 6, 20), "%s  %d" % [_texto("nombre_" + quien), puntos[quien]],
			HORIZONTAL_ALIGNMENT_CENTER, 60, 10, Color(1, 0.95, 0.85))
		if activo:
			c.draw_colored_polygon(PackedVector2Array([Vector2(px + 18, 152 - salto), Vector2(px + 30, 152 - salto), Vector2(px + 24, 159 - salto)]), Color(1, 0.85, 0.3))
		_dibujar_burbuja(c, f, quien)
	if _aviso_t > 0.0:
		c.draw_string(f, Vector2(88, 166), _aviso, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(1, 0.55, 0.5, minf(1.0, _aviso_t * 2.0)))


func _dibujar_burbuja(c: Control, f: Font, quien: String) -> void:
	var caja := Rect2(84, 196, 150, 34) if quien == "rena" else Rect2(246, 196, 150, 34)
	var texto: String = burbuja[quien]
	var tenue := false
	var escribiendo := quien == "rena" and _esperando_rena
	if escribiendo:
		texto = escrito
		if texto == "":
			texto = _texto("letras_escribi")
			tenue = true
	if texto == "" and not escribiendo:
		return
	if quien == "rena" and _error_t > 0.0:
		caja.position.x += sin(_error_t * 70.0) * 3.0 * (_error_t / 0.3)
	c.draw_rect(Rect2(caja.position + Vector2(1, 2), caja.size), Color(0, 0, 0, 0.25))
	c.draw_rect(caja, Color(1, 0.98, 0.94))
	c.draw_rect(caja, Color(0.45, 0.3, 0.3) if not escribiendo else Color(0.75, 0.25, 0.45), false, 1.0)
	# La colita, hacia quien habla.
	var cola_x := caja.position.x + 6.0 if quien == "rena" else caja.end.x - 6.0
	var punta_x := cola_x - 14.0 if quien == "rena" else cola_x + 14.0
	c.draw_colored_polygon(PackedVector2Array([Vector2(cola_x, caja.position.y + 12), Vector2(cola_x, caja.position.y + 22), Vector2(punta_x, caja.position.y + 20)]), Color(1, 0.98, 0.94))
	if escribiendo and not tenue and fmod(_t, 0.8) < 0.45:
		texto += "|"
	c.draw_multiline_string(f, caja.position + Vector2(6, 14), texto, HORIZONTAL_ALIGNMENT_LEFT, caja.size.x - 12, 10, 2,
		Color(0.6, 0.55, 0.55) if tenue else Color(0.25, 0.18, 0.18))
