class_name JuegoBowling
extends CanvasLayer
## El bowling de Jobs (Oco, 21/12: "jugar al pool y al bowling"; en primera persona, eligiendo ángulo
## y fuerza). La física es en el plano de la pista (vista desde arriba) y se dibuja en perspectiva, desde
## atrás de la bola. Rena (la jugadora) contra Oco, 5 cuadros cada uno, con strikes y spares de verdad
## (el último cuadro, como el décimo: hasta 3 tiros).
##
##   - Tirar: una flecha va y viene sobre la pista; click (o Espacio) la frena: ése es el ángulo. Después
##     sube y baja la barra de fuerza; click otra vez, y sale la bola.
##   - Los pinos vuelan exagerados (saltan, giran, se van de la pista).
##   - No se pierde: al final dice cómo quedó y sigue.
##
##     var r := await JuegoBowling.jugar(self)
##     # r = {"rena": 87, "oco": 74, "strikes_rena": 2}
##
## Textos: dialogos/jobs.txt (sección textos, bowling_*). Todo es borrador hasta saber qué pasó.

signal terminado(resultado: Dictionary)

var ropas := {}                             ## ver `jugar`
signal _tiro_listo(direccion: Vector2, fuerza: float)

const CUADROS := 5
const PISTA_X0 := 215.0
const PISTA_X1 := 285.0
const CANAL := 10.0
const FALTA_Y := 228.0                ## la línea de falta
const FONDO_Y := 40.0                 ## donde termina la pista (el foso)
const CENTRO_X := 250.0
const SALIDA := Vector2(250, 222)     ## donde arranca la bola
const ANGULO_MAX := 0.2               ## radianes: hasta dónde va la flecha para cada lado
## La perspectiva: `d` es la distancia desde la línea de falta; la escala es D0 / (d + D0).
const D0 := 130.0
const HORIZONTE := -40.0
const ABAJO := 255.0
const ANCHO := 3.2                    ## píxeles de pantalla por unidad de pista, en la línea de falta
const PINO_1 := Vector2(250, 92)      ## el pino de adelante
const R_BOLA := 7.0
const R_PINO := 4.0
const FUERZA_MAX := 470.0
const FUERZA_MIN := 110.0
const EXAGERA := 1.35                 ## los pinos salen más rápido de lo que deberían (es un juego)

var bolas: Array = []                 ## la bola (índice 0) y los pinos
var bola: Dictionary
var pinos: Array = []
var puntos := {"rena": [], "oco": []} ## por jugador: un array de cuadros, cada cuadro un array de tiros
var turno := "rena"
var estado := "nada"                  ## nada, angulo, fuerza, rodando, fin
var _angulo := 0.0                    ## el que muestra la flecha (radianes; 0 = derecho)
var _fuerza := 0.0                    ## 0..1, el que muestra la barra
var _t_fase := 0.0                    ## para que la flecha y la barra vayan y vengan
var _t := 0.0
var _t_tiro := 0.0
var _temblor := 0.0
var _lienzo: Control
var _cartel: Label
var _pista_label: Label
var _strikes_rena := 0
var _img := {}


## `ropas`: el aspecto de cada uno en esta zona ({"rena": "rena_jobs"}); si falta, el de siempre.
static func jugar(padre: Node, ropas := {}) -> Dictionary:
	var j := JuegoBowling.new()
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
	_lienzo.gui_input.connect(_input_lienzo)
	add_child(_lienzo)
	_cartel = Ui.etiqueta("", 22, Color(1, 0.95, 0.8))
	_cartel.add_theme_color_override("font_outline_color", Color(0.25, 0.1, 0.25))
	_cartel.add_theme_constant_override("outline_size", 6)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(300, 40)
	_cartel.position = Vector2(CENTRO_X - 150, 120)
	_cartel.pivot_offset = _cartel.size / 2.0
	_cartel.modulate.a = 0.0
	add_child(_cartel)
	_pista_label = Ui.etiqueta(_texto("bowling_pista"), 9, Color(1, 0.95, 0.85, 0.85))
	_pista_label.position = Vector2(200, 4)
	add_child(_pista_label)
	_jugar()


# --- La partida --------------------------------------------------------------------------------

func _jugar() -> void:
	await get_tree().create_timer(0.4).timeout
	for f in CUADROS:
		for quien in ["rena", "oco"]:
			await _jugar_cuadro(quien, f)
	estado = "fin"
	var r := {"rena": puntaje("rena"), "oco": puntaje("oco"), "strikes_rena": _strikes_rena}
	await _cartelito(_texto("bowling_fin") % [r.rena, r.oco], 2.5)
	terminado.emit(r)
	queue_free()


func _jugar_cuadro(quien: String, f: int) -> void:
	turno = quien
	_parar_pinos(true)
	var tiros: Array = []
	puntos[quien].append(tiros)
	var ultimo := f == CUADROS - 1
	while true:
		var n := await _tirar(quien)
		tiros.append(n)
		var en_pie := _pinos_en_pie()
		# Cartelito.
		if n == 10 and (tiros.size() == 1 or (ultimo and _todos_volvieron(tiros))):
			if quien == "rena":
				_strikes_rena += 1
			_temblor = 0.5
			Sonido.efecto("brillo")
			await _cartelito(_texto("bowling_strike"), 1.3)
		elif en_pie == 0:
			Sonido.efecto("brillo", -4.0)
			await _cartelito(_texto("bowling_spare"), 1.2)
		elif bola.get("canaleta", false) and n == 0:
			await _cartelito(_texto("bowling_canaleta"), 1.0)
		else:
			await _cartelito(_texto("bowling_pinos") % n if n != 1 else _texto("bowling_un_pino"), 0.9)
		# ¿Sigue tirando?
		if not ultimo:
			if n == 10 and tiros.size() == 1 or tiros.size() == 2:
				break
		else:
			var suma := 0
			for t in tiros:
				suma += t
			if tiros.size() == 3 or (tiros.size() == 2 and suma < 10):
				break
			if en_pie == 0:
				_parar_pinos(true)          # strike o spare en el último: pinos nuevos para el tiro extra
		_sacar_caidos()
	_sacar_caidos()


## Si en el último cuadro el tiro fue contra los 10 pinos parados (después de un strike o un spare).
func _todos_volvieron(tiros: Array) -> bool:
	var suma := 0
	for i in tiros.size() - 1:
		suma += tiros[i]
	return suma % 10 == 0


func _tirar(quien: String) -> int:
	bola = {"p": SALIDA, "v": Vector2.ZERO, "r": R_BOLA, "m": 5.0, "freno": 14.0, "activa": true,
		"es_bola": true, "canaleta": false, "choca": true}
	bolas = [bola] + pinos
	_angulo = 0.0
	_fuerza = 0.0
	_t_fase = 0.0
	estado = "angulo"
	var tiro: Vector2
	if quien == "oco" or Dialogo.auto_avance:
		tiro = await _apuntar_solo(quien)
	else:
		_pista_label.visible = true
		var res: Array = await _tiro_listo
		tiro = res[0] * res[1]
	_pista_label.visible = false
	bola.v = tiro
	estado = "rodando"
	_t_tiro = 0.0
	Sonido.efecto("golpe", -6.0, 0.7)
	while true:
		await get_tree().process_frame
		var quietos := FisicaBolas.quietas(bolas)
		for p in pinos:
			if p.z > 0.0:
				quietos = false
		if (not bola.activa or bola.v.length() < 1.0) and quietos:
			break
		if _t_tiro > 7.0:
			break
	await get_tree().create_timer(0.5).timeout
	estado = "nada"
	var n := 0
	for p in pinos:
		if p.caido and not p.contado:
			p.contado = true
			n += 1
	return n


## Oco (o el bot) apunta solo: al bolsillo entre el 1 y el 3 (o a lo que quedó), con un poco de error.
## Se ven la flecha y la barra igual que cuando tira la jugadora.
func _apuntar_solo(quien: String) -> Vector2:
	var error := 6.0 if quien == "oco" else 4.0
	var x := CENTRO_X + 4.0 + randfn(0.0, error)
	var en_pie := pinos.filter(func(p): return not p.caido)
	if en_pie.size() < 10 and not en_pie.is_empty():
		x = en_pie[randi() % en_pie.size()].p.x + randfn(0.0, error * 0.6)
	var dir := (Vector2(x, PINO_1.y) - SALIDA).normalized()
	var meta_angulo := clampf(atan2(dir.x, -dir.y), -ANGULO_MAX, ANGULO_MAX)
	var meta_fuerza := randf_range(0.65, 0.92)
	for k in 24:
		_angulo = ANGULO_MAX * sin(k * 0.45) * (1.0 - k / 24.0) + meta_angulo * (k / 24.0)
		await get_tree().create_timer(0.03).timeout
	_angulo = meta_angulo
	estado = "fuerza"
	for k in 18:
		_fuerza = meta_fuerza * (k / 17.0)
		await get_tree().create_timer(0.03).timeout
	await get_tree().create_timer(0.25).timeout
	return _direccion() * lerpf(FUERZA_MIN, FUERZA_MAX, meta_fuerza)


func _direccion() -> Vector2:
	return Vector2(sin(_angulo), -cos(_angulo))


func _parar_pinos(todos: bool) -> void:
	if todos:
		pinos.clear()
		for r in 4:
			for k in r + 1:
				var pos := PINO_1 + Vector2((k - r / 2.0) * 14.0, -r * 12.0)
				pinos.append({"p": pos, "v": Vector2.ZERO, "r": R_PINO, "m": 1.0, "freno": 150.0, "activa": true,
					"caido": false, "contado": false, "z": 0.0, "vz": 0.0, "giro": 0.0, "vgiro": 0.0, "es_bola": false})


func _sacar_caidos() -> void:
	pinos = pinos.filter(func(p): return not p.caido)
	for p in pinos:
		p.v = Vector2.ZERO


func _pinos_en_pie() -> int:
	var n := 0
	for p in pinos:
		if not p.caido:
			n += 1
	return n


## Puntaje de verdad (strikes y spares suman los tiros que siguen; el último cuadro, como el décimo).
func puntaje(quien: String, hasta := -1) -> int:
	var cuadros: Array = puntos[quien]
	var tiros: Array = []
	for c in cuadros:
		tiros += c
	var total := 0
	var i := 0
	var n := cuadros.size() if hasta < 0 else mini(hasta + 1, cuadros.size())
	for f in n:
		var c: Array = cuadros[f]
		if c.is_empty():
			break
		if f == CUADROS - 1:
			for t in c:
				total += t
			break
		if c[0] == 10:
			total += 10 + _tiro(tiros, i + 1) + _tiro(tiros, i + 2)
			i += 1
		elif c.size() >= 2:
			total += c[0] + c[1] + (_tiro(tiros, i + 2) if c[0] + c[1] == 10 else 0)
			i += 2
		else:
			total += c[0]
			i += 1
	return total


func _tiro(tiros: Array, i: int) -> int:
	return tiros[i] if i < tiros.size() else 0


# --- Física ------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	_t_tiro += delta
	if turno == "rena" and not Dialogo.auto_avance:
		_t_fase += delta
		if estado == "angulo":
			_angulo = ANGULO_MAX * sin(_t_fase * 3.4)
		elif estado == "fuerza":
			_fuerza = 0.5 - 0.5 * cos(_t_fase * 4.2)
	_temblor = maxf(0.0, _temblor - delta)
	if estado == "rodando":
		var choques := FisicaBolas.paso(bolas, delta, 8, 0.7, _bordes)
		for ch in choques:
			for k in 2:
				var p: Dictionary = ch[k]
				if p.es_bola:
					continue
				var imp: float = ch[2]
				if imp > 12.0:
					if not p.caido:
						Sonido.efecto("golpe", -10.0, randf_range(1.2, 1.6))
					p.caido = true
					p.v *= EXAGERA
					p.vz = maxf(p.vz, clampf(imp * 0.45, 40.0, 230.0))
					p.vgiro = randf_range(8.0, 16.0) * (1.0 if randf() < 0.5 else -1.0)
		for p in pinos:
			if p.z > 0.0 or p.vz != 0.0:
				p.vz -= 560.0 * delta
				p.z += p.vz * delta
				p.giro += p.vgiro * delta
				if p.z <= 0.0:
					p.z = 0.0
					p.vz = -p.vz * 0.3 if p.vz < -60.0 else 0.0
					p.vgiro *= 0.5
	_lienzo.queue_redraw()


func _bordes(b: Dictionary) -> void:
	if b.es_bola:
		if not b.canaleta and (b.p.x < PISTA_X0 or b.p.x > PISTA_X1) and b.p.y > FONDO_Y + 20.0:
			b.canaleta = true
			b.choca = false
			Sonido.efecto("fallo", -6.0)
		if b.canaleta:
			b.p.x = PISTA_X0 - CANAL / 2.0 if b.p.x < CENTRO_X else PISTA_X1 + CANAL / 2.0
			b.v = Vector2(0.0, minf(b.v.y, -120.0))
		if b.p.y < FONDO_Y - 6.0 or b.p.y > 280.0:
			b.activa = false
		return
	# Un pino que se va de la pista (por el aire puede volar adonde sea) o al foso, cae.
	if b.z <= 0.0 and (b.p.x < PISTA_X0 - 4.0 or b.p.x > PISTA_X1 + 4.0 or b.p.y < FONDO_Y):
		b.caido = true
		b.activa = false
	if b.p.y < -20.0 or b.p.x < -20.0 or b.p.x > 500.0:
		b.activa = false


# --- Entrada -----------------------------------------------------------------------------------

func _input_lienzo(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		_frenar()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and not event.echo and event.is_action("accion"):
		_frenar()
		get_viewport().set_input_as_handled()


## Click o Espacio: frena la flecha (el ángulo) y después la barra (la fuerza).
func _frenar() -> void:
	if turno != "rena" or Dialogo.auto_avance:
		return
	if estado == "angulo":
		estado = "fuerza"
		_t_fase = 0.0
		Sonido.efecto("click")
	elif estado == "fuerza":
		estado = "rodando"
		Sonido.efecto("click", 0.0, 1.2)
		_tiro_listo.emit(_direccion(), lerpf(FUERZA_MIN, FUERZA_MAX, _fuerza))


# --- Cartel ------------------------------------------------------------------------------------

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

## De la pista (vista desde arriba) a la pantalla (desde atrás de la bola): [posición, escala].
func _proy(p: Vector2, z := 0.0) -> Array:
	var d := maxf(FALTA_Y - p.y, -D0 * 0.5)
	var e := D0 / (d + D0)
	return [Vector2(240.0 + (p.x - CENTRO_X) * ANCHO * e, HORIZONTE + (ABAJO - HORIZONTE) * e - z * ANCHO * e), e]


func _pt(x: float, y: float) -> Vector2:
	return _proy(Vector2(x, y))[0]


## Un cuadrilátero de la pista (en coordenadas de pista) pintado en perspectiva.
func _losa(c: Control, x0: float, x1: float, y0: float, y1: float, col: Color) -> void:
	c.draw_colored_polygon(PackedVector2Array([_pt(x0, y0), _pt(x1, y0), _pt(x1, y1), _pt(x0, y1)]), col)


func _dibujar() -> void:
	var c := _lienzo
	var sacudon := Vector2(randf_range(-2, 2), randf_range(-2, 2)) * (_temblor / 0.5) if _temblor > 0.0 else Vector2.ZERO
	c.draw_set_transform(sacudon)
	# El salón: oscuro, con lucecitas de colores y las otras pistas a los costados.
	c.draw_rect(Rect2(-4, -4, 488, 278), Color(0.13, 0.1, 0.19))
	for k in 28:
		var x := fmod(k * 53.0, 480.0)
		var y := fmod(k * 13.0, 40.0) + 2.0
		var a := 0.35 + 0.3 * sin(_t * 2.0 + k)
		c.draw_rect(Rect2(x, y, 2, 2), Color([Color(1, 0.4, 0.7), Color(0.4, 0.8, 1), Color(1, 0.85, 0.3)][k % 3], a))
	for lado in [-1.0, 1.0]:
		var x0: float = CENTRO_X + lado * (PISTA_X1 - CENTRO_X + CANAL + 6.0)
		var x1: float = x0 + lado * 90.0
		_losa(c, x0, x1, FONDO_Y, FALTA_Y + 40.0, Color(0.32, 0.25, 0.22))
	# La pared del fondo, con la máquina de los pinos.
	var fondo_i := _pt(PISTA_X0 - CANAL - 6.0, FONDO_Y - 10.0)
	var fondo_d := _pt(PISTA_X1 + CANAL + 6.0, FONDO_Y - 10.0)
	c.draw_rect(Rect2(fondo_i.x, fondo_i.y - 46.0, fondo_d.x - fondo_i.x, 46.0), Color(0.07, 0.05, 0.09))
	c.draw_rect(Rect2(fondo_i.x - 6, fondo_i.y - 56.0, fondo_d.x - fondo_i.x + 12, 11), Color(0.55, 0.2, 0.45))
	c.draw_string(ThemeDB.fallback_font, Vector2(fondo_i.x - 6, fondo_i.y - 47.5), "JOBS", HORIZONTAL_ALIGNMENT_CENTER,
		fondo_d.x - fondo_i.x + 12, 9, Color(1, 0.85, 0.95, 0.7 + 0.3 * sin(_t * 3.0)))
	# Las canaletas y la pista de madera (tablas a lo largo).
	_losa(c, PISTA_X0 - CANAL - 4.0, PISTA_X1 + CANAL + 4.0, FONDO_Y - 10.0, FALTA_Y + 40.0, Color(0.2, 0.17, 0.24))
	_losa(c, PISTA_X0 - CANAL, PISTA_X0, FONDO_Y, FALTA_Y + 40.0, Color(0.42, 0.42, 0.48))
	_losa(c, PISTA_X1, PISTA_X1 + CANAL, FONDO_Y, FALTA_Y + 40.0, Color(0.42, 0.42, 0.48))
	for k in 10:
		var x := PISTA_X0 + k * 7.0
		var tono := 0.8 + 0.045 * float(k % 3)
		_losa(c, x, x + 7.0, FONDO_Y, FALTA_Y + 40.0, Color(tono, tono * 0.8, tono * 0.55))
	# Un brillo de luz sobre la madera, el foso, la línea de falta, las flechitas.
	_losa(c, CENTRO_X - 8.0, CENTRO_X + 8.0, FONDO_Y, FALTA_Y + 40.0, Color(1, 1, 1, 0.07))
	_losa(c, PISTA_X0, PISTA_X1, FONDO_Y - 10.0, FONDO_Y, Color(0.08, 0.06, 0.1))
	_losa(c, PISTA_X0, PISTA_X1, FALTA_Y - 0.6, FALTA_Y + 0.6, Color(0.85, 0.25, 0.3))
	for k in 5:
		var x := PISTA_X0 + 11.0 + k * 12.0
		var y := 182.0 + absf(k - 2) * 5.0
		c.draw_colored_polygon(PackedVector2Array([_pt(x, y - 5), _pt(x - 2, y), _pt(x + 2, y)]), Color(0.55, 0.35, 0.25))
	# La guía del ángulo, sobre la pista.
	if estado in ["angulo", "fuerza"]:
		var dir := _direccion()
		var col := Color(1, 0.9, 0.4, 0.85) if estado == "angulo" else Color(1, 0.9, 0.4, 0.5)
		for k in 22:
			var q := SALIDA + dir * (12.0 + k * 8.0)
			if q.y < FONDO_Y:
				break
			var pr := _proy(q)
			c.draw_circle(pr[0], maxf(0.8, 1.6 * pr[1]), col)
	# Los pinos y la bola, de atrás para adelante.
	var todos: Array = pinos.duplicate()
	if bola and bola.activa:
		todos.append(bola)
	todos.sort_custom(func(a, b): return a.p.y < b.p.y)
	for p in todos:
		if p.es_bola:
			_dibujar_bola(c, p)
		elif p.activa or p.z > 0.0:
			_dibujar_pino(c, p)
	c.draw_set_transform(Vector2.ZERO)
	if estado in ["angulo", "fuerza"]:
		_dibujar_barra(c)
	_dibujar_tablero(c)
	_dibujar_jugadores(c)


## La barra de fuerza, al costado de la pista.
func _dibujar_barra(c: Control) -> void:
	var r := Rect2(398, 120, 14, 100)
	c.draw_rect(r.grow(2), Color(0.1, 0.07, 0.12))
	var lleno := _fuerza if estado == "fuerza" else 0.0
	var alto := r.size.y * lleno
	c.draw_rect(Rect2(r.position.x, r.end.y - alto, r.size.x, alto), Color(1, 1 - lleno * 0.75, 0.3))
	c.draw_rect(r, Color(1, 0.9, 0.8, 0.8), false, 1.0)
	c.draw_string(ThemeDB.fallback_font, Vector2(r.position.x - 18, r.end.y + 12), _texto("bowling_fuerza"),
		HORIZONTAL_ALIGNMENT_CENTER, 50, 8, Color(1, 0.95, 0.85, 0.9 if estado == "fuerza" else 0.45))


func _dibujar_bola(c: Control, b: Dictionary) -> void:
	var pr := _proy(b.p)
	var pos: Vector2 = pr[0]
	var rad: float = b.r * ANCHO * pr[1] * 0.85
	pos.y -= rad
	var col := Color(0.35, 0.3, 0.75) if turno == "rena" else Color(0.75, 0.3, 0.3)
	c.draw_circle(pos + Vector2(0, rad * 0.9), rad * 0.9, Color(0, 0, 0, 0.25))
	c.draw_circle(pos, rad, col)
	c.draw_circle(pos + Vector2(-rad * 0.35, -rad * 0.35), rad * 0.3, col.lightened(0.45))
	var giro: float = b.p.y * 0.25
	for k in 3:
		var a := giro + k * 0.6
		var hueco := pos + Vector2(cos(a) * 0.45, sin(a) * 0.3 - 0.2) * rad
		if sin(a) > -0.3:
			c.draw_circle(hueco, maxf(0.7, rad * 0.13), col.darkened(0.6))


func _dibujar_pino(c: Control, p: Dictionary) -> void:
	var pr := _proy(p.p, p.z)
	var base: Vector2 = pr[0]
	var e: float = pr[1] * ANCHO * 0.62
	var sombra: Vector2 = _proy(p.p)[0]
	c.draw_circle(sombra, 3.5 * e, Color(0, 0, 0, 0.18 + 0.2 / (1.0 + p.z * 0.05)))
	var ang: float = p.giro if p.caido else 0.0
	if p.caido and p.z <= 0.0 and absf(p.vgiro) < 0.5 and absf(sin(ang)) < 0.6:
		ang = PI / 2.0 * signf(p.vgiro + 0.01)                         # quedó acostado
	c.draw_set_transform(base, ang, Vector2(e, e))
	var blanco := Color(0.98, 0.96, 0.92)
	c.draw_rect(Rect2(-2.5, -11, 5, 11), blanco)
	c.draw_rect(Rect2(-1.5, -13, 3, 2), blanco)
	c.draw_circle(Vector2(0, -14.5), 2.2, blanco)
	c.draw_rect(Rect2(-1.5, -12.5, 3, 0.9), Color(0.85, 0.2, 0.25))
	c.draw_rect(Rect2(-1.5, -11.2, 3, 0.9), Color(0.85, 0.2, 0.25))
	c.draw_rect(Rect2(-2.5, -11, 1.2, 11), Color(0.75, 0.72, 0.75))
	var sacudon := Vector2(randf_range(-2, 2), randf_range(-2, 2)) * (_temblor / 0.5) if _temblor > 0.0 else Vector2.ZERO
	c.draw_set_transform(sacudon)


func _dibujar_tablero(c: Control) -> void:
	var r := Rect2(6, 8, 186, 62)
	c.draw_style_box(Ui.estilo_panel(Color(1, 0.96, 0.85), Color(0.45, 0.3, 0.25), 5, 4), r)
	var f := ThemeDB.fallback_font
	var tinta := Color(0.3, 0.2, 0.2)
	for k in CUADROS:
		c.draw_string(f, Vector2(44 + k * 24, 18), str(k + 1), HORIZONTAL_ALIGNMENT_CENTER, 22, 8, Color(tinta, 0.6))
	var fila := 0
	for quien in ["rena", "oco"]:
		var y := 22.0 + fila * 23.0
		var activo: bool = quien == turno and estado != "fin"
		if activo:
			c.draw_rect(Rect2(8, y - 1, 182, 22), Color(1, 0.8, 0.5, 0.4))
		c.draw_string(f, Vector2(11, y + 13), _texto("nombre_" + quien), HORIZONTAL_ALIGNMENT_LEFT, 32, 9, tinta)
		var cuadros: Array = puntos[quien]
		for k in CUADROS:
			var x := 42.0 + k * 24.0
			c.draw_rect(Rect2(x, y, 23, 20), Color(0.45, 0.3, 0.25, 0.5), false, 1.0)
			if k < cuadros.size():
				c.draw_string(f, Vector2(x + 1, y + 8), _marcas(cuadros[k], k == CUADROS - 1), HORIZONTAL_ALIGNMENT_RIGHT, 21, 7, tinta)
				if _cuadro_cerrado(quien, k):
					c.draw_string(f, Vector2(x + 1, y + 18), str(puntaje(quien, k)), HORIZONTAL_ALIGNMENT_CENTER, 21, 8, tinta)
		c.draw_string(f, Vector2(162, y + 14), str(puntaje(quien)), HORIZONTAL_ALIGNMENT_CENTER, 28, 10, tinta)
		fila += 1


## "X", "7/", "8-"... como en los tableros de bowling.
func _marcas(tiros: Array, ultimo: bool) -> String:
	var s := ""
	var antes := -1
	for i in tiros.size():
		var t: int = tiros[i]
		if t == 10 and (antes < 0 or antes == 10 or not ultimo or (i > 0 and antes + t != 10)):
			s += "X"
			antes = -1 if not ultimo else 10
		elif antes >= 0 and antes != 10 and antes + t == 10:
			s += "/"
			antes = -1 if not ultimo else 10
		else:
			s += "-" if t == 0 else str(t)
			antes = t if antes < 0 or antes == 10 else -1
	return s


## Si el puntaje de ese cuadro ya se sabe (los strikes y spares esperan los tiros que vienen).
func _cuadro_cerrado(quien: String, k: int) -> bool:
	var cuadros: Array = puntos[quien]
	var c: Array = cuadros[k]
	if k == CUADROS - 1:
		return k < cuadros.size() and (quien != turno or estado == "fin" or puntos[quien].size() > k + 1) and c.size() >= 2
	var tiros_despues := 0
	for j in range(k + 1, cuadros.size()):
		tiros_despues += cuadros[j].size()
	if c.size() >= 1 and c[0] == 10:
		return tiros_despues >= 2
	if c.size() >= 2:
		return c[0] + c[1] < 10 or tiros_despues >= 1
	return false


func _dibujar_jugadores(c: Control) -> void:
	var x := 424.0
	for quien in ["rena", "oco"]:
		var tex: Texture2D = _img.get(quien)
		var activo: bool = quien == turno and estado != "fin"
		var salto := absf(sin(_t * 5.0)) * 2.0 if activo and estado in ["angulo", "fuerza"] else 0.0
		if tex:
			c.draw_texture_rect_region(tex, Rect2(x, 196 - salto, 24, 48), Rect2(0, 0, 24, 48),
				Color.WHITE if activo else Color(0.55, 0.55, 0.65))
		else:
			c.draw_rect(Rect2(x + 6, 206, 12, 36), Color(0.8, 0.7, 0.6))
		c.draw_string(ThemeDB.fallback_font, Vector2(x - 6, 256), _texto("nombre_" + quien), HORIZONTAL_ALIGNMENT_CENTER, 36, 8,
			Color(1, 0.95, 0.85) if activo else Color(0.6, 0.6, 0.7))
		if activo:
			c.draw_colored_polygon(PackedVector2Array([Vector2(x + 12, 192 - salto), Vector2(x + 8, 187 - salto), Vector2(x + 16, 187 - salto)]), Color(1, 0.85, 0.3))
		x += 28.0
