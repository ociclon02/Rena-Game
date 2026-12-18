class_name Jazmin
extends Node2D
## El jazmín del florero (la flor favorita de Rena). Es la "barra" de la cena: qué tan segura está
## ella de lo que quiere él. `abierto` va de 0 (pimpollo cerrado) a 1 (flor abierta); se mueve
## despacito hacia `objetivo`. Se dibuja centrado en su posición, con el florero abajo.
##
##     var j := Jazmin.new()
##     j.objetivo = 0.7
##     j.deshojar()        # se le caen los pétalos (el parque)
##     await j.rebrotar()  # vuelven a crecer (Susana lo riega)
##
## También es Susana, la abuela de Rena: es la flor que más le hace acordar a ella.

var objetivo := 0.5
var abierto := 0.5
var con_florero := true
## Cuántos pétalos tiene (0 a 5; con decimales mientras rebrota).
var petalos := 5.0

var _t := 0.0


func _process(delta: float) -> void:
	_t += delta
	var antes := abierto
	abierto = move_toward(abierto, objetivo, delta * 0.6)
	if not is_equal_approx(antes, abierto) or int(_t * 8.0) != int((_t - delta) * 8.0):
		queue_redraw()


func _draw() -> void:
	if con_florero:
		# El florero.
		draw_colored_polygon(PackedVector2Array([
			Vector2(-7, 0), Vector2(7, 0), Vector2(9, 14), Vector2(5, 20), Vector2(-5, 20), Vector2(-9, 14),
		]), Color(0.7, 0.85, 0.9, 0.9))
		draw_line(Vector2(-6, 2), Vector2(6, 2), Color(1, 1, 1, 0.6), 1.0)
	# El tallo y las hojas: cuando se cierra, se cae un poquito.
	var caida := (1.0 - abierto) * 7.0
	var punta := Vector2(caida, -30 + caida * 0.6)
	draw_line(Vector2(0, 4), Vector2(caida * 0.4, -14), Color(0.3, 0.55, 0.3), 2.0)
	draw_line(Vector2(caida * 0.4, -14), punta, Color(0.3, 0.55, 0.3), 2.0)
	draw_colored_polygon(PackedVector2Array([Vector2(0, -8), Vector2(-9, -14), Vector2(-2, -12)]), Color(0.35, 0.62, 0.35))
	draw_colored_polygon(PackedVector2Array([Vector2(1, -16), Vector2(9, -21), Vector2(3, -14)]), Color(0.35, 0.62, 0.35))
	# Cinco pétalos: cerrado, apretados hacia arriba (un pimpollo); abierto, una estrella blanca.
	var respira := sin(_t * 2.0) * 0.03 * abierto
	for i in 5:
		var tam := clampf(petalos - i, 0.0, 1.0)
		if tam <= 0.0:
			continue
		var ang_abierto := -PI / 2.0 + i * TAU / 5.0
		var ang_cerrado := -PI / 2.0 + (i - 2) * 0.18
		var ang := lerpf(ang_cerrado, ang_abierto, abierto)
		var largo := lerpf(7.0, 9.0, abierto) * (1.0 + respira) * tam
		var ancho := lerpf(1.6, 3.6, abierto) * tam
		var dir := Vector2.from_angle(ang)
		var normal := dir.orthogonal()
		var punta_petalo := punta + dir * largo
		draw_colored_polygon(PackedVector2Array([
			punta + normal * ancho * 0.4, punta + dir * largo * 0.5 + normal * ancho,
			punta_petalo, punta + dir * largo * 0.5 - normal * ancho, punta - normal * ancho * 0.4,
		]), Color(1, 1, 0.97).lerp(Color(0.92, 0.95, 0.85), 1.0 - abierto))
	draw_circle(punta, lerpf(1.2, 2.0, abierto), Color(1.0, 0.9, 0.55))


## Se le caen los pétalos, uno por uno (caen hasta `piso` píxeles más abajo).
func deshojar(piso := 40.0) -> void:
	var caida := (1.0 - abierto) * 7.0
	var punta := Vector2(caida, -30 + caida * 0.6)
	for i in 5:
		if petalos <= 0.0:
			break
		petalos -= 1.0
		queue_redraw()
		var p := Polygon2D.new()
		p.polygon = PackedVector2Array([Vector2(0, -3), Vector2(2, 0), Vector2(0, 3), Vector2(-2, 0)])
		p.color = Color(1, 1, 0.95)
		p.position = punta
		add_child(p)
		var tw := p.create_tween().set_parallel()
		tw.tween_property(p, "position", punta + Vector2(randf_range(-14, 14), piso), 1.6).set_ease(Tween.EASE_IN)
		tw.tween_property(p, "rotation", randf_range(-3.0, 3.0), 1.6)
		tw.tween_property(p, "modulate:a", 0.0, 1.6).set_delay(0.6)
		tw.chain().tween_callback(p.queue_free)
		await get_tree().create_timer(0.45).timeout
	objetivo = 0.0


## Le vuelven a crecer los pétalos y se abre.
func rebrotar(segundos := 2.6) -> void:
	objetivo = 1.0
	var tw := create_tween()
	tw.tween_property(self, "petalos", 5.0, segundos).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_method(func(_v: float) -> void: queue_redraw(), 0.0, 1.0, segundos)
	await tw.finished
