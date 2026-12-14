class_name Personaje
extends Bloque
## Personaje de caja gris: camina, sigue a otro, salta y mira para un lado.

signal llego

var velocidad := 120.0
var limites := Rect2(0, 0, 480, 270)
var seguir_a: Node2D = null
var distancia_seguir := 20.0
var es_perro := false
var mirando := 1.0                   ## -1 izquierda, 1 derecha, 0 de frente
var moviendose := false
var objetivo := Vector2.ZERO
var de_espaldas := false:
	set(valor):
		de_espaldas = valor
		queue_redraw()

var _t := 0.0
var _rebote := 0.0
var _con_teclas := 0.0               ## > 0 mientras se lo mueve con el teclado


func ir_a(destino: Vector2) -> void:
	objetivo = Vector2(
		clampf(destino.x, limites.position.x, limites.end.x),
		clampf(destino.y, limites.position.y, limites.end.y))
	if position.distance_to(objetivo) < 1.0:
		moviendose = false
		llego.emit.call_deferred()
		return
	moviendose = true
	_mirar_hacia(objetivo)


func frenar() -> void:
	if moviendose:
		moviendose = false
		objetivo = position
		_rebote = 0.0
		queue_redraw()
		llego.emit()


## Un paso con el teclado en la dirección `dir` (largo 0 a 1). Cancela cualquier `ir_a`.
func mover_con_teclas(dir: Vector2, delta: float) -> void:
	position += dir * velocidad * delta
	position = Vector2(
		clampf(position.x, limites.position.x, limites.end.x),
		clampf(position.y, limites.position.y, limites.end.y))
	objetivo = position
	moviendose = true
	_con_teclas = 0.08
	_mirar_hacia(position + dir * 10.0)


## Los personajes no rebotan al click: reaccionan en su escena (saltan, hablan…).
func rebotar() -> void:
	pass


func _latido() -> void:
	pass


func saltar() -> void:
	var tw := create_tween()
	tw.tween_property(self, "scale", Vector2(1.25, 0.75), 0.06)
	tw.tween_property(self, "scale", Vector2(0.85, 1.2), 0.1)
	tw.tween_property(self, "scale", Vector2.ONE, 0.12)


func _process(delta: float) -> void:
	_t += delta
	if _con_teclas > 0.0:
		_con_teclas -= delta
		_rebote = absf(sin(_t * 16.0)) * 2.0
		if _con_teclas <= 0.0:
			moviendose = false
			_rebote = 0.0
		queue_redraw()
		return
	if seguir_a != null and is_instance_valid(seguir_a) and seguir_a.get_parent() == get_parent():
		var distancia := position.distance_to(seguir_a.position)
		if distancia > distancia_seguir + 4.0:
			objetivo = seguir_a.position + (position - seguir_a.position).normalized() * distancia_seguir
			moviendose = true
			_mirar_hacia(objetivo)
	if moviendose:
		position = position.move_toward(objetivo, velocidad * delta)
		_rebote = absf(sin(_t * 16.0)) * 2.0
		if position.distance_to(objetivo) < 0.5:
			position = objetivo
			moviendose = false
			_rebote = 0.0
			llego.emit()
		queue_redraw()


func _mirar_hacia(destino: Vector2) -> void:
	if absf(destino.x - position.x) > 1.0:
		mirando = signf(destino.x - position.x)
		queue_redraw()


func _draw() -> void:
	# Sombra
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, tamano.x * 0.6, Color(0, 0, 0, 0.18))
	# Cuerpo (rebota al caminar)
	draw_set_transform(Vector2(0, -_rebote), 0.0, Vector2.ONE)
	var r := rect_local()
	var oscuro := color.darkened(0.4)
	draw_rect(r, color)
	draw_rect(r, oscuro, false, 1.0)
	if resaltado:
		draw_rect(r.grow(1.5), Color(1, 1, 1, 0.95), false, 1.5)
	var ojo := Color(0.15, 0.1, 0.1)
	if es_perro:
		var frente := r.size.x / 2.0 - 3.0
		draw_rect(Rect2(Vector2(mirando * frente - 1.0, r.position.y + 2.0), Vector2(2, 2)), ojo)
		draw_rect(Rect2(Vector2(mirando * (frente - 3.0) - 1.5, r.position.y - 3.0), Vector2(3, 4)), oscuro)
		draw_line(Vector2(-mirando * r.size.x / 2.0, r.position.y + 2.0),
				Vector2(-mirando * (r.size.x / 2.0 + 4.0), r.position.y - 2.0), oscuro, 1.5)
	elif not de_espaldas:
		var ojo_y := r.position.y + minf(6.0, tamano.y * 0.3)
		var dx := mirando * 1.5
		draw_rect(Rect2(Vector2(-3.5 + dx, ojo_y), Vector2(2, 2)), ojo)
		draw_rect(Rect2(Vector2(1.5 + dx, ojo_y), Vector2(2, 2)), ojo)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
