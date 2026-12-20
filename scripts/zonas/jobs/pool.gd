class_name JuegoPool
extends CanvasLayer
## El pool de Jobs (Oco, 21/12: "jugar al pool"; visto desde arriba). Física de verdad (choques,
## bandas, troneras) y una guía larga para apuntar. Rena (la jugadora) contra Oco, a la bola 8:
##
##   - Apuntar con el mouse. Apretar y arrastrar para atrás: la fuerza (el taco se va para atrás).
##     Soltar: tira. La guía muestra adónde va la blanca, la bola que toca y para dónde sale.
##   - Reglas simples: rompe Rena; la primera bola que entra define lisas o rayadas; si metés una tuya,
##     seguís. Si entra la blanca, vuelve a la mesa y pasa el turno. La negra antes de tiempo no hace
##     perder: vuelve a la mesa (no se pierde nunca de esa manera). Gana quien mete la negra al final.
##
##     var r := await JuegoPool.jugar(self)
##     # r = {"ganador": "rena", "tiros": 23}
##
## Textos: dialogos/jobs.txt (sección textos, pool_*). Todo es borrador hasta saber qué pasó.

signal terminado(resultado: Dictionary)

var ropas := {}                             ## ver `jugar`

const PANO := Rect2(64, 54, 352, 176)        ## el paño (adentro de las bandas)
const R := 5.0                               ## radio de las bolas
const BLANCA_INICIO := Vector2(152, 142)
const PIE := Vector2(316, 142)               ## donde va el triángulo (y vuelve la negra)
const FUERZA_MAX := 540.0
const FRENO := 58.0
const REBOTE_BANDA := 0.75
const BOCA_ESQUINA := 11.0                   ## media boca de las troneras de las esquinas
const BOCA_MEDIO := 9.0
const COLORES := {1: Color(0.98, 0.8, 0.15), 2: Color(0.15, 0.35, 0.85), 3: Color(0.88, 0.2, 0.2),
	4: Color(0.5, 0.25, 0.7), 5: Color(0.98, 0.5, 0.12), 6: Color(0.15, 0.6, 0.3), 7: Color(0.55, 0.15, 0.15),
	8: Color(0.08, 0.08, 0.1)}

var bolas: Array = []
var blanca: Dictionary
var troneras: Array = []                     ## [centro, radio]
var turno := "rena"
var grupo := {"rena": "", "oco": ""}         ## "lisas" / "rayadas" / ""
var estado := "nada"                         ## nada, apuntando, cargando, rodando, fin
var tiros := 0
var _dir := Vector2.RIGHT
var _carga := 0.0                            ## 0..1
var _desde := Vector2.ZERO
var _metidas: Array = []                     ## las que entraron en este tiro
var _primera_tocada = null                   ## la primera bola que tocó la blanca en este tiro
var _cayendo: Array = []                     ## {b, t, hacia}
var _t := 0.0
var _lienzo: Control
var _cartel: Label
var _pista_label: Label
var _img := {}


## `ropas`: el aspecto de cada uno en esta zona ({"rena": "rena_jobs"}); si falta, el de siempre.
static func jugar(padre: Node, ropas := {}) -> Dictionary:
	var j := JuegoPool.new()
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
	var x0 := PANO.position.x
	var x1 := PANO.end.x
	var y0 := PANO.position.y
	var y1 := PANO.end.y
	var cx := PANO.get_center().x
	troneras = [[Vector2(x0 - 2, y0 - 2), 9.0], [Vector2(cx, y0 - 5), 8.0], [Vector2(x1 + 2, y0 - 2), 9.0],
		[Vector2(x0 - 2, y1 + 2), 9.0], [Vector2(cx, y1 + 5), 8.0], [Vector2(x1 + 2, y1 + 2), 9.0]]
	_armar_mesa()
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_input_lienzo)
	add_child(_lienzo)
	_cartel = Ui.etiqueta("", 18, Color(1, 0.95, 0.8))
	_cartel.add_theme_color_override("font_outline_color", Color(0.2, 0.1, 0.15))
	_cartel.add_theme_constant_override("outline_size", 6)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(360, 30)
	_cartel.position = Vector2(60, 124)
	_cartel.pivot_offset = _cartel.size / 2.0
	_cartel.modulate.a = 0.0
	add_child(_cartel)
	_pista_label = Ui.etiqueta(_texto("pool_pista"), 8, Color(1, 0.95, 0.85, 0.8))
	_pista_label.position = Vector2(64, 252)
	add_child(_pista_label)
	_jugar()


func _armar_mesa() -> void:
	bolas.clear()
	blanca = _bola(0, BLANCA_INICIO)
	bolas.append(blanca)
	# El triángulo: el 1 adelante, la negra en el medio, una rayada y una lisa en las puntas de atrás.
	var lisas := [2, 3, 4, 5, 6, 7]
	var rayadas := [9, 10, 11, 12, 13, 14]
	var rng := RandomNumberGenerator.new()
	rng.seed = 2611
	var resto: Array = lisas.slice(1) + rayadas
	for i in range(resto.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = resto[i]
		resto[i] = resto[j]
		resto[j] = tmp
	for fila in 5:
		for n in fila + 1:
			var num: int
			if fila == 0:
				num = 1
			elif fila == 2 and n == 1:
				num = 8
			elif fila == 4 and n == 0:
				num = 15
			elif fila == 4 and n == 4:
				num = lisas[0]
			else:
				num = resto.pop_back()
			var pos := PIE + Vector2(fila * R * 2.0 * 0.87, (n - fila / 2.0) * (R * 2.0 + 0.2))
			bolas.append(_bola(num, pos))


func _bola(num: int, pos: Vector2) -> Dictionary:
	return {"num": num, "p": pos, "v": Vector2.ZERO, "r": R, "m": 1.0, "freno": FRENO, "activa": true}


func _tipo(num: int) -> String:
	if num == 0 or num == 8:
		return ""
	return "lisas" if num < 8 else "rayadas"


func _quedan(g: String) -> int:
	var n := 0
	for b in bolas:
		if b.activa and _tipo(b.num) == g:
			n += 1
	return n


# --- La partida --------------------------------------------------------------------------------

func _jugar() -> void:
	await get_tree().create_timer(0.4).timeout
	var ganador := ""
	while ganador == "":
		ganador = await _un_tiro()
		if tiros > 160:                       # por las dudas (que no quede andando para siempre)
			ganador = "rena" if _quedan(grupo.rena) <= _quedan(grupo.oco) else "oco"
	estado = "fin"
	await _cartelito(_texto("pool_gana") % _texto("nombre_" + ganador), 2.5)
	terminado.emit({"ganador": ganador, "tiros": tiros})
	queue_free()


## Un tiro completo: apuntar, rodar, ver qué pasó. Devuelve el ganador ("" si sigue).
func _un_tiro() -> String:
	_metidas.clear()
	_primera_tocada = null
	_carga = 0.0
	estado = "apuntando"
	var tiro: Vector2
	if turno == "oco" or Dialogo.auto_avance:
		_pista_label.visible = false
		tiro = await _pensar(turno)
	else:
		_pista_label.visible = tiros < 4
		tiro = await _esperar_tiro()
	estado = "rodando"
	tiros += 1
	blanca.v = tiro
	Sonido.efecto("click", -2.0, 0.8 + tiro.length() / FUERZA_MAX * 0.4)
	while true:
		await get_tree().process_frame
		if FisicaBolas.quietas(bolas) and _cayendo.is_empty():
			break
	await get_tree().create_timer(0.3).timeout
	return await _reglas()


func _reglas() -> String:
	var quien := turno
	var otro := "oco" if quien == "rena" else "rena"
	var blanca_adentro := false
	var negra_adentro := false
	var propias := 0
	for num in _metidas:
		if num == 0:
			blanca_adentro = true
		elif num == 8:
			negra_adentro = true
		elif grupo[quien] == "":
			# Mesa abierta: la primera que entra define los grupos.
			grupo[quien] = _tipo(num)
			grupo[otro] = "rayadas" if grupo[quien] == "lisas" else "lisas"
			await _cartelito(_texto("pool_grupo") % [_texto("nombre_" + quien), _texto("pool_" + grupo[quien])], 1.4)
			propias += 1
		elif _tipo(num) == grupo[quien]:
			propias += 1
	if negra_adentro:
		var termino: bool = grupo[quien] != "" and _quedan(grupo[quien]) == 0 and not blanca_adentro
		if termino:
			return quien
		await _cartelito(_texto("pool_negra_temprano"), 1.6)
		_volver_a_la_mesa(8, PIE)
	if blanca_adentro:
		await _cartelito(_texto("pool_blanca"), 1.2)
		_volver_a_la_mesa(0, BLANCA_INICIO)
	elif propias > 0 and not negra_adentro:
		if not _metidas.is_empty():
			Sonido.efecto("brillo", -6.0)
		return ""                              # sigue tirando el mismo
	turno = otro
	await _cartelito(_texto("pool_turno") % _texto("nombre_" + turno), 0.9)
	return ""


func _volver_a_la_mesa(num: int, donde: Vector2) -> void:
	var b: Dictionary = blanca if num == 0 else {}
	if num != 0:
		for x in bolas:
			if x.num == num:
				b = x
	var pos := donde
	var intento := 0
	while intento < 40:
		var libre := true
		for x in bolas:
			if x != b and x.activa and x.p.distance_to(pos) < R * 2.2:
				libre = false
		if libre:
			break
		intento += 1
		pos = donde + Vector2(((intento % 5) - 2) * 11.0, (intento / 5) * 11.0 * (1 if intento % 2 == 0 else -1))
	b.p = pos
	b.v = Vector2.ZERO
	b.activa = true


# --- Apuntar -----------------------------------------------------------------------------------

func _esperar_tiro() -> Vector2:
	while estado != "listo":
		await get_tree().process_frame
	return _dir * _carga * FUERZA_MAX


func _input_lienzo(event: InputEvent) -> void:
	if turno != "rena" or Dialogo.auto_avance:
		return
	if event is InputEventMouseMotion:
		if estado == "apuntando":
			var d: Vector2 = event.position - blanca.p
			if d.length() > 2.0:
				_dir = d.normalized()
		elif estado == "cargando":
			var tirado: float = (_desde - event.position).dot(_dir)     # cuánto se arrastró para atrás
			_carga = clampf(tirado / 110.0, 0.0, 1.0)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed and estado == "apuntando":
			estado = "cargando"
			_desde = event.position
			_carga = 0.0
		elif not event.pressed and estado == "cargando":
			if _carga > 0.04:
				estado = "listo"
			else:
				estado = "apuntando"


## Oco (o el bot) elige un tiro: la bola suya que mejor entra en alguna tronera, con un poco de error.
func _pensar(quien: String) -> Vector2:
	var error := 0.035 if quien == "oco" else 0.02
	var mejor_dir := Vector2.ZERO
	var mejor_fuerza := 0.0
	if tiros == 0:
		# La salida: fuerte contra el triángulo.
		mejor_dir = (PIE - blanca.p).normalized().rotated(randfn(0.0, 0.01))
		mejor_fuerza = 1.0
	else:
		var puntaje := -1.0
		for b in bolas:
			if not b.activa or b.num == 0:
				continue
			var sirve: bool = (grupo[quien] == "" and b.num != 8) or _tipo(b.num) == grupo[quien] \
				or (b.num == 8 and grupo[quien] != "" and _quedan(grupo[quien]) == 0)
			if not sirve:
				continue
			for t in troneras:
				var hacia: Vector2 = (t[0] - b.p).normalized()
				var fantasma: Vector2 = b.p - hacia * R * 2.0
				var ida: Vector2 = fantasma - blanca.p
				var corte := ida.normalized().dot(hacia)
				if corte < 0.3:
					continue
				if not _libre(blanca.p, fantasma, [blanca, b]) or not _libre(b.p, t[0], [b]):
					continue
				var p: float = corte * corte / (1.0 + (ida.length() + b.p.distance_to(t[0])) / 260.0)
				if p > puntaje:
					puntaje = p
					mejor_dir = ida.normalized()
					mejor_fuerza = clampf(0.3 + (ida.length() + b.p.distance_to(t[0])) / 600.0 / maxf(corte, 0.4), 0.3, 0.9)
		if mejor_dir == Vector2.ZERO:
			# Nada entra limpio: le pega a la suya más cercana, a ver qué pasa.
			var cerca = null
			for b in bolas:
				if b.activa and b.num != 0 and (b.num != 8 or grupo[quien] != "" and _quedan(grupo[quien]) == 0) \
						and (grupo[quien] == "" or _tipo(b.num) == grupo[quien] or b.num == 8):
					if cerca == null or blanca.p.distance_to(b.p) < blanca.p.distance_to(cerca.p):
						cerca = b
			if cerca == null:
				cerca = bolas[1] if bolas.size() > 1 else blanca
			mejor_dir = (cerca.p - blanca.p).normalized()
			mejor_fuerza = 0.55
		mejor_dir = mejor_dir.rotated(randfn(0.0, error))
	# Se ve cómo apunta y carga, como cuando tira la jugadora.
	var desde := _dir
	for k in 20:
		_dir = desde.slerp(mejor_dir, (k + 1) / 20.0)
		await get_tree().create_timer(0.03).timeout
	estado = "cargando"
	for k in 16:
		_carga = mejor_fuerza * (k + 1) / 16.0
		await get_tree().create_timer(0.03).timeout
	await get_tree().create_timer(0.2).timeout
	return mejor_dir * mejor_fuerza * FUERZA_MAX


## true si ninguna bola (salvo las de `menos`) se cruza en el camino de a a b.
func _libre(a: Vector2, b: Vector2, menos: Array) -> bool:
	for x in bolas:
		if not x.activa or x in menos:
			continue
		if FisicaBolas.distancia_a_segmento(x.p, a, b) < R * 2.0 - 0.3:
			return false
	return true


# --- Física ------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	if estado == "rodando":
		var choques := FisicaBolas.paso(bolas, delta, 8, 0.95, _bandas)
		for ch in choques:
			if _primera_tocada == null and (ch[0] == blanca or ch[1] == blanca):
				_primera_tocada = ch[1] if ch[0] == blanca else ch[0]
			if ch[2] > 30.0:
				Sonido.efecto("golpe", clampf(-22.0 + ch[2] / 25.0, -22.0, -4.0), randf_range(1.5, 1.8))
	for k in range(_cayendo.size() - 1, -1, -1):
		var c: Dictionary = _cayendo[k]
		c.t += delta
		if c.t > 0.35:
			_cayendo.remove_at(k)
	_lienzo.queue_redraw()


## Las bandas (con las bocas de las troneras abiertas) y las troneras.
func _bandas(b: Dictionary) -> void:
	var p: Vector2 = b.p
	var cx := PANO.get_center().x
	var en_boca_x := p.x < PANO.position.x + BOCA_ESQUINA or p.x > PANO.end.x - BOCA_ESQUINA or absf(p.x - cx) < BOCA_MEDIO
	var en_boca_y := p.y < PANO.position.y + BOCA_ESQUINA or p.y > PANO.end.y - BOCA_ESQUINA
	if not en_boca_y:
		if p.x - R < PANO.position.x and b.v.x < 0.0:
			b.p.x = PANO.position.x + R
			b.v.x = -b.v.x * REBOTE_BANDA
			_tac(b)
		elif p.x + R > PANO.end.x and b.v.x > 0.0:
			b.p.x = PANO.end.x - R
			b.v.x = -b.v.x * REBOTE_BANDA
			_tac(b)
	if not en_boca_x:
		if p.y - R < PANO.position.y and b.v.y < 0.0:
			b.p.y = PANO.position.y + R
			b.v.y = -b.v.y * REBOTE_BANDA
			_tac(b)
		elif p.y + R > PANO.end.y and b.v.y > 0.0:
			b.p.y = PANO.end.y - R
			b.v.y = -b.v.y * REBOTE_BANDA
			_tac(b)
	for t in troneras:
		if b.p.distance_to(t[0]) < t[1]:
			_meter(b, t[0])
			return
	# Si se escapó por una boca sin tocar el centro de la tronera, igual entra.
	if not PANO.grow(R + 6.0).has_point(b.p):
		var cerca: Vector2 = troneras[0][0]
		for t in troneras:
			if b.p.distance_to(t[0]) < b.p.distance_to(cerca):
				cerca = t[0]
		_meter(b, cerca)


func _tac(b: Dictionary) -> void:
	if b.v.length() > 60.0:
		Sonido.efecto("golpe", -18.0, 0.9)


func _meter(b: Dictionary, hacia: Vector2) -> void:
	b.activa = false
	b.v = Vector2.ZERO
	_metidas.append(b.num)
	_cayendo.append({"b": b, "t": 0.0, "desde": b.p, "hacia": hacia})
	Sonido.efecto("pop", -2.0, 0.8)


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

func _dibujar() -> void:
	var c := _lienzo
	# El salón y la mesa: madera, paño verde, troneras, los diamantes de las bandas.
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.13, 0.1, 0.19))
	c.draw_circle(Vector2(240, 142), 220, Color(1, 0.9, 0.6, 0.05))        # la luz de la lámpara
	var marco := PANO.grow(16)
	c.draw_rect(marco.grow(2), Color(0.18, 0.1, 0.07))
	c.draw_rect(marco, Color(0.45, 0.25, 0.14))
	c.draw_rect(marco.grow(-3), Color(0.52, 0.3, 0.17))
	c.draw_rect(PANO.grow(6), Color(0.1, 0.45, 0.28))                      # las bandas (goma)
	c.draw_rect(PANO, Color(0.13, 0.55, 0.34))
	c.draw_rect(Rect2(PANO.position, Vector2(PANO.size.x, PANO.size.y * 0.5)), Color(1, 1, 1, 0.025))
	for k in [1, 2, 3, 5, 6, 7]:
		var x: float = PANO.position.x + PANO.size.x * k / 8.0
		for y in [marco.position.y + 7.0, marco.end.y - 7.0]:
			c.draw_circle(Vector2(x, y), 1.3, Color(0.95, 0.9, 0.75))
	for k in [1, 2, 3]:
		var y: float = PANO.position.y + PANO.size.y * k / 4.0
		for x in [marco.position.x + 7.0, marco.end.x - 7.0]:
			c.draw_circle(Vector2(x, y), 1.3, Color(0.95, 0.9, 0.75))
	c.draw_line(Vector2(BLANCA_INICIO.x, PANO.position.y), Vector2(BLANCA_INICIO.x, PANO.end.y), Color(1, 1, 1, 0.08), 1.0)
	c.draw_circle(PIE, 1.2, Color(1, 1, 1, 0.2))
	for t in troneras:
		c.draw_circle(t[0], t[1] + 1.0, Color(0.05, 0.04, 0.05))
	# La guía (antes de las bolas, para que quede abajo).
	if estado in ["apuntando", "cargando"] and blanca.activa:
		_dibujar_guia(c)
	# Las bolas que están cayendo en una tronera (se achican).
	for k in _cayendo:
		var f: float = k.t / 0.35
		var pos: Vector2 = k.desde.lerp(k.hacia, f)
		_dibujar_bola(c, k.b.num, pos, R * (1.0 - f * 0.7))
	for b in bolas:
		if b.activa:
			_dibujar_bola(c, b.num, b.p, R)
	# El taco.
	if estado in ["apuntando", "cargando"] and blanca.activa:
		var atras: float = R + 3.0 + _carga * 26.0
		var punta: Vector2 = blanca.p - _dir * atras
		var cola: Vector2 = punta - _dir * 130.0
		c.draw_line(cola + Vector2(1, 2), punta + Vector2(1, 2), Color(0, 0, 0, 0.25), 3.0)
		c.draw_line(cola, punta - _dir * 70.0, Color(0.25, 0.14, 0.1), 3.0)
		c.draw_line(punta - _dir * 70.0, punta - _dir * 4.0, Color(0.88, 0.76, 0.55), 2.0)
		c.draw_line(punta - _dir * 4.0, punta, Color(0.35, 0.55, 0.85), 2.0)
	_dibujar_tablero(c)


## La guía larga: hasta la primera bola (con la bola fantasma), para dónde sale la tocada y la blanca;
## o, si no toca nada, el rebote en la banda.
func _dibujar_guia(c: Control) -> void:
	var desde: Vector2 = blanca.p
	var mejor_t := 1e9
	var tocada = null
	for b in bolas:
		if b == blanca or not b.activa:
			continue
		var t := FisicaBolas.toque(desde, _dir, R, b.p, R)
		if t > 0.0 and t < mejor_t:
			mejor_t = t
			tocada = b
	# Hasta la banda.
	var t_banda := 1e9
	var normal := Vector2.ZERO
	var adentro := PANO.grow(-R)
	for eje in 2:
		var v: float = _dir[eje]
		if absf(v) < 0.001:
			continue
		var limite: float = (adentro.end[eje] if v > 0.0 else adentro.position[eje])
		var t := (limite - desde[eje]) / v
		if t < t_banda:
			t_banda = t
			normal = Vector2.ZERO
			normal[eje] = -signf(v)
	var col := Color(1, 1, 1, 0.55)
	if tocada != null and mejor_t < t_banda:
		var fantasma := desde + _dir * mejor_t
		_punteada(c, desde, fantasma, col)
		c.draw_arc(fantasma, R, 0, TAU, 16, Color(1, 1, 1, 0.7), 1.0)
		var sale: Vector2 = (tocada.p - fantasma).normalized()
		_punteada(c, tocada.p, tocada.p + sale * 70.0, Color(1, 0.9, 0.4, 0.8))
		var blanca_sale := _dir - sale * _dir.dot(sale)
		if blanca_sale.length() > 0.05:
			_punteada(c, fantasma, fantasma + blanca_sale.normalized() * 26.0 * blanca_sale.length(), Color(1, 1, 1, 0.3))
	else:
		var choque := desde + _dir * t_banda
		_punteada(c, desde, choque, col)
		_punteada(c, choque, choque + _dir.bounce(normal) * 70.0, Color(1, 1, 1, 0.3))


func _punteada(c: Control, a: Vector2, b: Vector2, col: Color) -> void:
	var largo := a.distance_to(b)
	var dir := (b - a) / maxf(largo, 0.001)
	var d := 0.0
	while d < largo:
		c.draw_line(a + dir * d, a + dir * minf(d + 3.0, largo), col, 1.0)
		d += 6.0


func _dibujar_bola(c: Control, num: int, pos: Vector2, r: float) -> void:
	c.draw_circle(pos + Vector2(0.8, 1.2), r, Color(0, 0, 0, 0.3))
	if num == 0:
		c.draw_circle(pos, r, Color(0.97, 0.96, 0.92))
	elif num <= 8:
		c.draw_circle(pos, r, COLORES[num])
		c.draw_circle(pos, r * 0.45, Color(0.97, 0.96, 0.92))
	else:
		c.draw_circle(pos, r, Color(0.97, 0.96, 0.92))
		c.draw_rect(Rect2(pos.x - r, pos.y - r * 0.55, r * 2.0, r * 1.1), COLORES[num - 8])
		c.draw_circle(pos, r * 0.45, Color(0.97, 0.96, 0.92))
	c.draw_circle(pos + Vector2(-r * 0.4, -r * 0.4), r * 0.25, Color(1, 1, 1, 0.6))


func _dibujar_tablero(c: Control) -> void:
	var f := ThemeDB.fallback_font
	var x := 8.0
	for quien in ["rena", "oco"]:
		var activo: bool = quien == turno and estado != "fin"
		var col := Color(1, 0.95, 0.85) if activo else Color(0.6, 0.6, 0.7)
		var tex: Texture2D = _img.get(quien)
		var px := 14.0 if quien == "rena" else 442.0
		var salto := absf(sin(_t * 5.0)) * 2.0 if activo and estado in ["apuntando", "cargando"] else 0.0
		if tex:
			c.draw_texture_rect_region(tex, Rect2(px, 110 - salto, 24, 48), Rect2(0, 0, 24, 48), Color.WHITE if activo else Color(0.55, 0.55, 0.65))
		c.draw_string(f, Vector2(px - 8, 170), _texto("nombre_" + quien), HORIZONTAL_ALIGNMENT_CENTER, 40, 8, col)
		# Arriba: el nombre, su grupo y las bolas que le quedan.
		var txt: String = _texto("nombre_" + quien) + ": " + (_texto("pool_" + grupo[quien]) if grupo[quien] != "" else _texto("pool_sin_grupo"))
		c.draw_string(f, Vector2(x, 16), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, col)
		if grupo[quien] != "":
			var bx := x + f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x + 8.0
			for b in bolas:
				if b.activa and _tipo(b.num) == grupo[quien]:
					_dibujar_bola(c, b.num, Vector2(bx, 13), 3.5)
					bx += 9.0
		if activo:
			c.draw_colored_polygon(PackedVector2Array([Vector2(x - 6, 10), Vector2(x - 2, 13), Vector2(x - 6, 16)]), Color(1, 0.85, 0.3))
		x += 250.0
