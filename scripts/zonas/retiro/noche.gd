extends Sala
## La noche del retiro: la primera charla de Oco y Rena solos, mano a mano. Arriba, las estrellas: la
## jugadora las une para dibujar constelaciones (click en una estrella y después en otra, o mover el
## brillito con las flechitas y Espacio). Cada constelación terminada es un tema de la charla
## (`retiro/estrellas_<id>`), cada vez más profundo. No hay apuro ni forma de equivocarse: una línea
## que no va, se borra sola. La última (el corazón) aparece cuando están las otras tres.

const DISTANCIA_CLICK := 16.0
const PISTA := 12.0                       ## segundos sin unir nada: se ve punteada una línea que falta
const TITILAN := 16                       ## estrellitas que titilan (las otras ~110 ya vienen en el fondo)

# El arte (Fable): el cielo (con la luna y las estrellitas fijas), los árboles, el pasto y la casa
# vienen en el fondo; el banco es una capa que va siempre por delante de Oco y Rena sentados.
const ARTE := "res://arte/escenarios/retiro/"
const FONDO := preload(ARTE + "noche_fondo.png")
const IMG_NORMAL := preload(ARTE + "estrella_normal.png")       ## 11×11, centro en (5, 5)
const IMG_CHICA := preload(ARTE + "estrella_chica.png")
const IMG_ELEGIDA := preload(ARTE + "estrella_elegida.png")
const IMG_COMPLETA := preload(ARTE + "estrella_completa.png")
const CENTRO_ESTRELLA := Vector2(5, 5)

## Cada constelación: id, estrellas (puntos) y líneas (pares de índices). Los nombres y la charla
## de cada una están en `dialogos/retiro.txt`.
const CONSTELACIONES := [
	{"id": "duna", "estrellas": [Vector2(52, 66), Vector2(70, 80), Vector2(104, 78), Vector2(120, 62),
			Vector2(128, 50), Vector2(100, 108), Vector2(72, 108)],
		"lineas": [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [1, 6]]},
	{"id": "cruz", "estrellas": [Vector2(240, 24), Vector2(240, 52), Vector2(240, 100), Vector2(218, 52),
			Vector2(262, 52)],
		"lineas": [[0, 1], [1, 2], [3, 1], [1, 4]]},
	{"id": "patadita", "estrellas": [Vector2(372, 54), Vector2(372, 96), Vector2(420, 104), Vector2(408, 84)],
		"lineas": [[0, 1], [1, 2], [2, 3], [3, 0]]},
	{"id": "corazon", "estrellas": [Vector2(240, 196), Vector2(212, 166), Vector2(222, 146), Vector2(240, 156),
			Vector2(258, 146), Vector2(268, 166)],
		"lineas": [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0]], "al_final": true},
]

var estrellas: Array = []          ## {p, c (índice de constelación)}
var hechas := {}                   ## "a-b" -> true (líneas dibujadas, con índices globales)
var completas: Array = []          ## ids de las constelaciones terminadas
var oco_pasado: Personaje
var rena_pasado: Personaje

var _elegida := -1
var _cursor := Vector2(240, 120)
var _jugando := false
var _t := 0.0
var _t_quieta := 0.0
var _falladas: Array = []          ## líneas que no iban: se borran solas
var _pista := []                   ## [a, b] de la línea punteada de ayuda
var _fondo: Array = []             ## estrellitas de adorno que titilan


func construir() -> void:
	limites = Rect2(20, 200, 440, 56)
	for k in CONSTELACIONES.size():
		for p in CONSTELACIONES[k].estrellas:
			estrellas.append({"p": p, "c": k})
	var semilla := RandomNumberGenerator.new()
	semilla.seed = 2026
	# Unas pocas, en el cielo y lejos de las de las constelaciones (para que no se confundan).
	while _fondo.size() < TITILAN:
		var p := Vector2(semilla.randf_range(8, 472), semilla.randf_range(8, 150)).round()
		var lejos := true
		for e in estrellas:
			if e.p.distance_to(p) < 18.0:
				lejos = false
		if lejos:
			_fondo.append(p)
	oco_pasado = personaje(Vector2(228, 246), Vector2(12, 18), Color(0.25, 0.32, 0.5), "Oco")
	rena_pasado = personaje(Vector2(250, 246), Vector2(12, 17), Color(0.45, 0.3, 0.32), "Rena (la de esa época)")
	oco_pasado.mirando = 0.0
	rena_pasado.mirando = 0.0
	oco_pasado.de_espaldas = true
	rena_pasado.de_espaldas = true
	oco_pasado.pose = "sentado_espaldas"      # sprites sentados en el banco, mirando el cielo
	rena_pasado.pose = "sentado_espaldas"
	marcas = {"banco": Vector2(240, 246)}
	var banco := Sprite2D.new()
	banco.texture = load(ARTE + "capas/noche_banco.png")
	banco.centered = false
	banco.position = Vector2(205, 250)
	banco.offset = Vector2(0, 228 - 250)
	mundo.add_child(banco)


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(60, 250)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = Vector2(278, 252)
	zona.duna.frenar()
	zona.duna.modulate.a = 1.0
	zona.rena.visible = false
	Sonido.musica("cuarto", 2.0)


func despues_de_entrar(_desde: String) -> void:
	zona.bloqueado = true
	await Guion.correr("retiro/noche", self)
	_jugando = true
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("retiro/textos", "objetivo_estrellas")


func objetivo_olfato() -> Variant:
	return null


# --- Unir estrellas -----------------------------------------------------------------

func _visible(i: int) -> bool:
	var c: Dictionary = CONSTELACIONES[estrellas[i].c]
	return not c.get("al_final", false) or completas.size() >= CONSTELACIONES.size() - 1


func _estrella_en(p: Vector2) -> int:
	var mejor := -1
	var mejor_d := DISTANCIA_CLICK
	for i in estrellas.size():
		if not _visible(i):
			continue
		var d: float = estrellas[i].p.distance_to(p)
		if d < mejor_d:
			mejor_d = d
			mejor = i
	return mejor


func _unhandled_input(event: InputEvent) -> void:
	if not _jugando or Dialogo.activo or get_tree().paused:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_cursor = get_local_mouse_position()
		tocar_estrella(_estrella_en(_cursor))
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("accion"):
		tocar_estrella(_estrella_en(_cursor))
		get_viewport().set_input_as_handled()


## Click (o Espacio) en la estrella `i`: la primera queda elegida; la segunda dibuja la línea.
## Si la línea es de una constelación, queda; si no, se borra sola. Se puede seguir dibujando
## desde la última estrella, sin soltar.
func tocar_estrella(i: int) -> void:
	_t_quieta = 0.0
	_pista = []
	if i < 0:
		_elegida = -1
		return
	if _elegida < 0 or _elegida == i:
		_elegida = i if _elegida != i else -1
		Sonido.efecto("hover")
		return
	var clave := _clave(_elegida, i)
	var c := _constelacion_de(_elegida, i)
	if c >= 0 and not hechas.has(clave):
		hechas[clave] = true
		Sonido.efecto("ding", -4.0, 1.0 + 0.05 * hechas.size())
		if _completa(c):
			_elegida = -1
			_terminar(c)
			return
	elif c < 0:
		_falladas.append({"a": estrellas[_elegida].p, "b": estrellas[i].p, "t": 0.6})
		Sonido.efecto("click")
	_elegida = i


func _clave(a: int, b: int) -> String:
	return "%d-%d" % [mini(a, b), maxi(a, b)]


## La constelación a la que pertenece la línea entre las estrellas `a` y `b` (o -1).
func _constelacion_de(a: int, b: int) -> int:
	if estrellas[a].c != estrellas[b].c:
		return -1
	var k: int = estrellas[a].c
	var base := _base(k)
	for l in CONSTELACIONES[k].lineas:
		if _clave(base + l[0], base + l[1]) == _clave(a, b):
			return k
	return -1


func _base(k: int) -> int:
	var n := 0
	for j in k:
		n += CONSTELACIONES[j].estrellas.size()
	return n


func _completa(k: int) -> bool:
	var base := _base(k)
	for l in CONSTELACIONES[k].lineas:
		if not hechas.has(_clave(base + l[0], base + l[1])):
			return false
	return true


func _terminar(k: int) -> void:
	var id: String = CONSTELACIONES[k].id
	completas.append(id)
	Sonido.efecto("brillo")
	var centro := Vector2.ZERO
	for p in CONSTELACIONES[k].estrellas:
		centro += p
	centro /= CONSTELACIONES[k].estrellas.size()
	Efectos.texto_flotante(self, centro, Guion.texto("retiro/textos", "constelacion_" + id), Color(1, 0.95, 0.7))
	await get_tree().create_timer(1.0).timeout
	await Guion.correr("retiro/estrellas_" + id, self)
	if completas.size() == CONSTELACIONES.size():
		_jugando = false
		await get_tree().create_timer(0.8).timeout
		zona.cerrar_zona("cierre")


func _process(delta: float) -> void:
	_t += delta
	for f in _falladas.duplicate():
		f.t -= delta
		if f.t <= 0.0:
			_falladas.erase(f)
	if _jugando and not Dialogo.activo:
		var dir := Input.get_vector("mover_izquierda", "mover_derecha", "mover_arriba", "mover_abajo")
		if dir != Vector2.ZERO:
			_cursor = (_cursor + dir * 150.0 * delta).clamp(Vector2(4, 4), Vector2(476, 214))
			_t_quieta = 0.0
		_t_quieta += delta
		if _t_quieta > PISTA and _pista.is_empty():
			_pista = _una_que_falta()
	queue_redraw()


func _una_que_falta() -> Array:
	for k in CONSTELACIONES.size():
		if CONSTELACIONES[k].id in completas or not _visible(_base(k)):
			continue
		var base := _base(k)
		for l in CONSTELACIONES[k].lineas:
			if not hechas.has(_clave(base + l[0], base + l[1])):
				return [base + l[0], base + l[1]]
	return []


# --- Dibujo ---------------------------------------------------------------------------

func _draw() -> void:
	draw_texture(FONDO, Vector2.ZERO)
	for k in _fondo.size():
		var brillo := 0.45 + 0.45 * sin(_t * 1.5 + k * 1.7)
		draw_texture(IMG_CHICA, _fondo[k] - CENTRO_ESTRELLA, Color(1, 1, 1, maxf(brillo, 0.0)))
	# Las líneas
	for clave in hechas:
		var ab: PackedStringArray = clave.split("-")
		var a: Vector2 = estrellas[int(ab[0])].p
		var b: Vector2 = estrellas[int(ab[1])].p
		var completa: bool = CONSTELACIONES[estrellas[int(ab[0])].c].id in completas
		draw_line(a, b, Color(1, 0.92, 0.6, 0.9 if completa else 0.7), 1.5 if completa else 1.0)
	for f in _falladas:
		draw_line(f.a, f.b, Color(1, 0.5, 0.5, f.t), 1.0)
	if _pista.size() == 2:
		draw_dashed_line(estrellas[_pista[0]].p, estrellas[_pista[1]].p, Color(1, 1, 1, 0.4 + 0.3 * sin(_t * 4.0)), 1.0, 3.0)
	if _elegida >= 0:
		var desde: Vector2 = estrellas[_elegida].p
		draw_line(desde, _cursor, Color(1, 1, 1, 0.3), 1.0)
	# Las estrellas
	for i in estrellas.size():
		if not _visible(i):
			continue
		var e: Dictionary = estrellas[i]
		var completa: bool = CONSTELACIONES[e.c].id in completas
		var esquina: Vector2 = e.p - CENTRO_ESTRELLA
		if i == _elegida:
			draw_texture(IMG_ELEGIDA, esquina)
		elif completa:
			draw_texture(IMG_COMPLETA, esquina)
		else:
			draw_texture(IMG_NORMAL, esquina, Color(1, 1, 1, 0.8 + 0.2 * sin(_t * 3.0 + i)))
	# El brillito que se mueve con las flechitas
	if _jugando:
		draw_arc(_cursor, 5.0, 0, TAU, 16, Color(1, 1, 1, 0.5), 1.0)


# --- Para el bot de prueba --------------------------------------------------------------

## Dibuja todas las constelaciones, una por una (con una línea equivocada en el medio).
func bot_unir_todo() -> void:
	while not _jugando:
		await get_tree().process_frame
	tocar_estrella(0)
	tocar_estrella(10)          # una que no va
	for k in CONSTELACIONES.size():
		while not _visible(_base(k)) or Dialogo.activo or zona.escenas_activas > 0:
			await get_tree().process_frame
		var base := _base(k)
		for l in CONSTELACIONES[k].lineas:
			if not is_inside_tree():
				return
			_elegida = -1
			tocar_estrella(base + l[0])
			tocar_estrella(base + l[1])
			await get_tree().create_timer(0.15).timeout
		while is_inside_tree() and (Dialogo.activo or zona.escenas_activas > 0):
			await get_tree().process_frame
		if k == 1:
			await zona.bot_foto("r07_estrellas")
