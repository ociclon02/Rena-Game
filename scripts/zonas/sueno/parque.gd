extends Sala
## El parque (Parque Saavedra): Rena y Oco sentados, charlando. Es una escena de costado (no top-down),
## como la cena: la jugadora es la Rena de esa época. Oco dice lo de ser amigos; las respuestas que
## ella querría dar se escapan (`RespuestaQueSeEscapa`) y sólo queda "Bueno… sí. Amigos.".
## Arriba a la derecha está el jazmín (cerrado desde la cena): ahí se le caen los pétalos.
## Acciones de los diálogos: [responder], [deshojar]. Textos: `sueno/parque`.

var _jazmin: Jazmin
var _t := 0.0
var _hojas: Array = []


func construir() -> void:
	_jazmin = Jazmin.new()
	_jazmin.con_florero = false
	_jazmin.position = Vector2(410, 84)
	_jazmin.scale = Vector2(1.4, 1.4)
	_jazmin.abierto = 0.12
	_jazmin.objetivo = 0.12
	add_child(_jazmin)
	for i in 10:
		_hojas.append(Vector2(randf_range(0, 480), randf_range(0, 200)))


func al_entrar(_desde: String) -> void:
	zona.rena.visible = false
	zona.hud.con_olfato = false


func despues_de_entrar(_desde: String) -> void:
	zona.bloqueado = true
	await Guion.correr("sueno/parque", self)


func _process(delta: float) -> void:
	_t += delta
	for i in _hojas.size():
		_hojas[i] += Vector2(sin(_t + i) * 6.0, 10.0) * delta
		if _hojas[i].y > 230.0:
			_hojas[i] = Vector2(randf_range(0, 480), -6)
	queue_redraw()


## `[responder]`: lo que ella querría contestar se escapa.
func responder() -> void:
	var ops: Array = Guion.lista("sueno/respuestas_parque")
	await RespuestaQueSeEscapa.jugar(self, Guion.texto("sueno/textos", "pregunta_amigos"), ops, ops.size() - 1)


## `[deshojar]`: al jazmín se le caen los pétalos.
func deshojar() -> void:
	await _jazmin.deshojar(60.0)
	await get_tree().create_timer(0.8).timeout


func _draw() -> void:
	# El cielo de la tarde, los árboles viejos del parque y el pasto.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.74, 0.84, 0.92))
	draw_rect(Rect2(0, 120, 480, 40), Color(0.8, 0.86, 0.85))
	for x in [30, 150, 400]:
		draw_rect(Rect2(x + 14, 60, 16, 110), Color(0.45, 0.33, 0.24))
		draw_circle(Vector2(x + 22, 56), 46, Color(0.36, 0.56, 0.34))
		draw_circle(Vector2(x + 2, 76), 30, Color(0.4, 0.6, 0.36))
		draw_circle(Vector2(x + 44, 74), 32, Color(0.33, 0.52, 0.32))
	draw_rect(Rect2(0, 160, 480, 110), Color(0.55, 0.74, 0.42))
	for h in _hojas:
		draw_rect(Rect2(h, Vector2(3, 2)), Color(0.5, 0.65, 0.3, 0.8))
	# Los dos sentados en el pasto, de costado, uno al lado del otro.
	_sentado(Vector2(206, 214), Zona.COLOR_RENA, Color(0.36, 0.22, 0.14), 1.0, true)
	_sentado(Vector2(270, 214), Zona.COLOR_OCO, Color(0.2, 0.14, 0.1), -1.0, false)


func _sentado(p: Vector2, col: Color, pelo: Color, mira: float, pelo_largo: bool) -> void:
	var piel := Color(0.98, 0.82, 0.7)
	draw_rect(Rect2(p + Vector2(-14, -46), Vector2(28, 40)), col)            # torso
	draw_rect(Rect2(p + Vector2(-14 if mira > 0 else -30, -10), Vector2(44, 12)), col.darkened(0.3))  # piernas
	draw_circle(p + Vector2(0, -58), 13, piel)
	draw_rect(Rect2(p + Vector2(-13, -72), Vector2(26, 8)), pelo)
	if pelo_largo:
		draw_rect(Rect2(p + Vector2(-13 * mira - (6 if mira > 0 else 0), -68), Vector2(8, 30)), pelo)
	draw_circle(p + Vector2(6 * mira, -60), 1.6, Color(0.15, 0.1, 0.1))


func bot() -> void:
	await zona.bot_esperar(1.0)
	await zona.bot_foto("s01_parque")
	while zona.sala_actual == self:
		await get_tree().process_frame
