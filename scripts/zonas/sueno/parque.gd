extends Sala
## El parque (Parque Saavedra): Rena y Oco sentados, charlando. Es una escena de costado (no top-down),
## como la cena: la jugadora es la Rena de esa época. Oco dice lo de ser amigos; las respuestas que
## ella querría dar se escapan (`RespuestaQueSeEscapa`) y sólo queda "Bueno… sí. Amigos.".
## Arriba a la derecha está el jazmín (cerrado desde la cena): ahí se le caen los pétalos.
## Acciones de los diálogos: [responder], [deshojar]. Textos: `sueno/parque`.

const IMG_FONDO := preload("res://arte/escenarios/sueno/parque_fondo.png")     ## 480×270
const IMG_FRENTE := preload("res://arte/escenarios/sueno/parque_frente.png")   ## 480×57 en (0, 213), tapa a los dos
const IMG_HOJA := preload("res://arte/escenarios/sueno/hoja_cae.png")          ## 4 cuadros de 7×7 por fila (amarilla, ocre, verde)
const IMG_RENA := {"mira": preload("res://arte/escenarios/sueno/figuras/parque_rena_mira.png"),
	"baja": preload("res://arte/escenarios/sueno/figuras/parque_rena_baja.png")}
const IMG_OCO := {"mira": preload("res://arte/escenarios/sueno/figuras/parque_oco_mira.png"),
	"baja": preload("res://arte/escenarios/sueno/figuras/parque_oco_baja.png")}
const POS_RENA := Vector2(206, 214)
const POS_OCO := Vector2(270, 214)

var _jazmin: Jazmin
var _t := 0.0
var _hojas: Array = []
var _bajan := false               ## desde lo de "amigos", los dos miran el pasto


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
	_bajan = true
	var ops: Array = Guion.lista("sueno/respuestas_parque")
	await RespuestaQueSeEscapa.jugar(self, Guion.texto("sueno/textos", "pregunta_amigos"), ops, ops.size() - 1)


## `[deshojar]`: al jazmín se le caen los pétalos.
func deshojar() -> void:
	await _jazmin.deshojar(60.0)
	await get_tree().create_timer(0.8).timeout


func _draw() -> void:
	# La tarde en Parque Saavedra: los árboles viejos y el pasto.
	draw_texture(IMG_FONDO, Vector2.ZERO)
	for i in _hojas.size():
		var cuadro := (int(_t * 6.0) + i) % 4
		draw_texture_rect_region(IMG_HOJA, Rect2(_hojas[i].round(), Vector2(7, 7)), Rect2(cuadro * 7, (i % 3) * 7, 7, 7))
	# Los dos sentados en el pasto, de costado, uno al lado del otro.
	var pose := "baja" if _bajan else "mira"
	draw_texture(IMG_RENA[pose], POS_RENA + Vector2(-44, -84))
	draw_texture(IMG_OCO[pose], POS_OCO + Vector2(-35, -84))
	# El pasto de adelante, que les tapa las piernas.
	draw_texture(IMG_FRENTE, Vector2(0, 213))


func bot() -> void:
	await zona.bot_esperar(1.0)
	await zona.bot_foto("s01_parque")
	while zona.sala_actual == self:
		await get_tree().process_frame
