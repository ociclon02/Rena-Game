extends Sala
## El sueño: las calles de Cuenca / Tres Algarrobos (Oco nunca fue: es un pueblito chiquito y viejo
## como lo imaginamos). Calles de tierra, casas bajas y jazmines por todos lados, cerrados.
## La jugadora camina con la Rena de esa época (que en el sueño, por primera vez, la ve) y charlan;
## después de cada charla, los jazmines de ese tramo se abren. El olfato de Duna sigue el perfume.
## La Rena de esa época lleva el jazmín sin pétalos (el del parque).
## `numero` 1: la entrada del pueblo (ahí se encuentran). 2: la calle de Susana (termina en su casa).
## Textos: `sueno/encuentro`, `sueno/charla_N`.

const PUNTOS := {1: [110.0, 250.0, 380.0], 2: [120.0, 300.0]}
const CHARLAS := {1: ["encuentro", "charla_1", "charla_2"], 2: ["charla_3", "charla_4"]}
const SIGUIENTE := {1: "calle_2", 2: "patio"}
const SUELO := Color(0.93, 0.82, 0.68)

var numero := 1
var rena_pasado: Personaje
var jazmin_roto: Jazmin

var _charla := 0
var _arbustos: Array = []             ## {pos, abierto, objetivo}
var _luces: Array = []
var _t := 0.0
var _saliendo := false


func _init(n := 1) -> void:
	numero = n


func construir() -> void:
	limites = Rect2(16, 132, 448, 118)
	var xs := [40, 96, 150, 205, 262, 318, 372, 430] if numero == 1 else [50, 110, 170, 230, 292, 350, 410]
	for x in xs:
		_arbustos.append({"pos": Vector2(x, 124 + (x % 3) * 2), "abierto": 0.0, "objetivo": 0.0})
	for x in [70, 190, 330, 450]:
		_arbustos.append({"pos": Vector2(x - 30, 258), "abierto": 0.0, "objetivo": 0.0})
	for i in 14:
		_luces.append(Vector2(randf_range(0, 480), randf_range(0, 270)))
	rena_pasado = personaje(Vector2(150, 190), Vector2(12, 22), preload("res://scripts/zonas/sueno/sueno.gd").COLOR_RENA_PASADO,
		"Rena de antes")
	rena_pasado.distancia_seguir = 24.0
	rena_pasado.velocidad = 130.0
	jazmin_roto = Jazmin.new()
	jazmin_roto.con_florero = false
	jazmin_roto.scale = Vector2(0.45, 0.45)
	jazmin_roto.position = Vector2(7, -8)
	jazmin_roto.petalos = 0.0
	jazmin_roto.abierto = 0.1
	jazmin_roto.objetivo = 0.1
	rena_pasado.add_child(jazmin_roto)
	marcas = {"entrada": Vector2(30, 190), "salida": Vector2(466, 190)}


func al_entrar(_desde: String) -> void:
	zona.hud.con_olfato = true
	zona.rena.visible = true
	zona.mover_a_sala(zona.duna, self)
	zona.duna.visible = true
	zona.duna.position = Vector2(20, 200)
	zona.duna.seguir_a = zona.rena
	_charla = 0
	_saliendo = false
	if numero == 1:
		rena_pasado.position = Vector2(150, 176)
		rena_pasado.seguir_a = null
		rena_pasado.mirando = -1.0
	else:
		rena_pasado.position = Vector2(14, 172)
		rena_pasado.seguir_a = zona.rena


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(34, 190)


func despues_de_entrar(_desde: String) -> void:
	if numero == 1 and not zona.flags.get("sueno_intro", false):
		await Guion.correr("sueno/sueno_intro", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("sueno/textos", "objetivo_calle_%d" % numero)


func objetivo_olfato() -> Variant:
	if _charla < PUNTOS[numero].size():
		return Vector2(PUNTOS[numero][_charla] + 14, 190)
	return marcas["salida"]


func _process(delta: float) -> void:
	_t += delta
	for a in _arbustos:
		a.abierto = move_toward(a.abierto, a.objetivo, delta * 0.7)
	for i in _luces.size():
		_luces[i] += Vector2(sin(_t * 0.7 + i) * 4.0, -6.0) * delta
		if _luces[i].y < -4:
			_luces[i] = Vector2(randf_range(0, 480), 274)
	queue_redraw()
	if zona.bloqueado or Dialogo.activo or _saliendo:
		return
	var x: float = zona.rena.position.x
	if _charla < PUNTOS[numero].size():
		if x >= PUNTOS[numero][_charla]:
			_charlar()
	elif x >= 448.0:
		_saliendo = true
		await zona.cambiar_sala(SIGUIENTE[numero], "calle")


func _charlar() -> void:
	var i := _charla
	_charla += 1
	zona.rena.frenar()
	await Guion.correr("sueno/" + CHARLAS[numero][i], self)
	# Los jazmines de este tramo se abren.
	var desde: float = 0.0 if i == 0 else PUNTOS[numero][i - 1]
	var hasta: float = PUNTOS[numero][i] + 90.0 if i < PUNTOS[numero].size() - 1 else 999.0
	for a in _arbustos:
		if a.pos.x >= desde - 20.0 and a.pos.x <= hasta:
			a.objetivo = 1.0
	Sonido.efecto("brillo", -10.0)
	zona.hud.set_objetivo(texto_objetivo())


## `[acompañar]`: la Rena de esa época empieza a caminar con la jugadora.
func acompanar() -> void:
	rena_pasado.seguir_a = zona.rena


func _draw() -> void:
	# Un sueño: colores suaves, luz de la hora dorada.
	draw_rect(Rect2(0, 0, 480, 270), Color(1.0, 0.9, 0.78))
	# Las casas bajas y viejas, una al lado de la otra.
	var fachadas := [Color(0.97, 0.86, 0.8), Color(0.9, 0.9, 0.82), Color(0.95, 0.8, 0.72), Color(0.88, 0.85, 0.92)]
	for i in 6:
		var x := i * 82 - (10 if numero == 1 else 40)
		draw_rect(Rect2(x, 34, 78, 86), fachadas[(i + numero) % fachadas.size()])
		draw_rect(Rect2(x, 28, 78, 8), Color(0.75, 0.6, 0.5))
		draw_rect(Rect2(x + 12, 60, 18, 26), Color(0.6, 0.72, 0.78))
		draw_rect(Rect2(x + 46, 64, 18, 56), Color(0.55, 0.42, 0.32))
	if numero == 2:
		# Al final, la casa de Susana: un portón abierto al patio.
		draw_rect(Rect2(430, 34, 50, 86), Color(0.98, 0.93, 0.86))
		draw_rect(Rect2(444, 80, 30, 40), Color(0.45, 0.55, 0.4))
	# La vereda y la calle de tierra.
	draw_rect(Rect2(0, 120, 480, 14), Color(0.85, 0.8, 0.74))
	draw_rect(Rect2(0, 134, 480, 136), SUELO)
	for i in 10:
		draw_line(Vector2(i * 53, 160 + (i % 3) * 30), Vector2(i * 53 + 18, 162 + (i % 3) * 30), SUELO.darkened(0.08), 2.0)
	# Los jazmines.
	for a in _arbustos:
		_arbusto(a.pos, a.abierto)
	# Lucecitas que flotan (es un sueño).
	for l in _luces:
		draw_circle(l, 1.2, Color(1, 1, 0.9, 0.5 + 0.3 * sin(_t * 2.0 + l.x)))


func _arbusto(p: Vector2, abierto: float) -> void:
	draw_circle(p + Vector2(-8, 0), 10, Color(0.34, 0.56, 0.34))
	draw_circle(p + Vector2(8, -2), 11, Color(0.3, 0.52, 0.32))
	draw_circle(p + Vector2(0, -8), 10, Color(0.38, 0.6, 0.36))
	for k in 4:
		var c := p + Vector2(-9 + k * 6, -10 + (k % 2) * 7)
		if abierto < 0.2:
			draw_circle(c, 1.6, Color(0.95, 0.95, 0.85))
			continue
		for j in 5:
			var d := Vector2.from_angle(-PI / 2.0 + j * TAU / 5.0) * 2.6 * abierto
			draw_circle(c + d, 1.5 * abierto + 0.4, Color(1, 1, 0.97))
		draw_circle(c, 0.9, Color(1, 0.9, 0.55))


func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("s%02d_calle_%d" % [2 + numero, numero])
	while z.sala_actual == self:
		if not z.bloqueado and not Dialogo.activo:
			z.click_en(Vector2(470, 190))
			await z.bot_esperar(0.6)
			if numero == 1 and _charla == 2:
				await z.bot_foto("s05_calle_jazmines")
		await get_tree().process_frame
