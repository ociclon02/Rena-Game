class_name Efectos
extends RefCounted
## Efectos de "juice": confeti, textos que flotan, burbujas, huellitas y temblores.

const COLORES_CONFETI := [
	Color(0.98, 0.5, 0.7), Color(1.0, 0.85, 0.3), Color(0.5, 0.8, 1.0),
	Color(0.55, 0.9, 0.65), Color(0.8, 0.6, 1.0),
]


## Globito sobre la cabeza de un personaje. Con `segundos` = 0 queda fijo hasta que se lo libere.
static func burbuja(sobre: Node2D, texto: String, segundos := 2.2, alto := 24.0) -> Node2D:
	Sonido.efecto("pop")
	var ancla := Node2D.new()
	ancla.z_index = 50
	ancla.position = Vector2(0, -alto - 4)
	var panel := Ui.panel(Ui.estilo_burbuja())
	var etiqueta := Ui.etiqueta(texto, 8)
	etiqueta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if texto.length() > 26:
		etiqueta.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		etiqueta.custom_minimum_size.x = 120
	panel.add_child(etiqueta)
	ancla.add_child(panel)
	var pico := Sprite2D.new()
	pico.texture = load(Ui.DIR + "burbuja_pico.png")
	pico.centered = false
	pico.position = Vector2(-4, -1)
	ancla.add_child(pico)
	sobre.add_child(ancla)
	var acomodar := func() -> void:
		if not is_instance_valid(ancla) or not ancla.is_inside_tree():
			return
		var x := -panel.size.x / 2.0
		var izquierda := ancla.global_position.x + x
		if izquierda < 4.0:
			x += 4.0 - izquierda
		var derecha := ancla.global_position.x + x + panel.size.x
		if derecha > 476.0:
			x -= derecha - 476.0
		panel.position = Vector2(x, -panel.size.y)
	panel.resized.connect(acomodar)
	acomodar.call()
	ancla.scale = Vector2(0.3, 0.3)
	var tw := ancla.create_tween()
	tw.tween_property(ancla, "scale", Vector2.ONE, 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if segundos > 0.0:
		tw.tween_interval(segundos)
		tw.tween_property(ancla, "modulate:a", 0.0, 0.25)
		tw.tween_callback(ancla.queue_free)
	return ancla


## Libera un nodo si todavía existe (sin tipo: puede llegar uno ya liberado).
static func liberar(nodo) -> void:
	if is_instance_valid(nodo):
		nodo.queue_free()


static func texto_flotante(padre: Node, pos: Vector2, texto: String, color := Color(1.0, 0.85, 0.2)) -> void:
	var ancla := Node2D.new()
	ancla.z_index = 60
	ancla.position = pos
	var etiqueta := Ui.etiqueta(texto, 12, color)
	etiqueta.add_theme_color_override("font_outline_color", Color(0.35, 0.15, 0.15))
	etiqueta.add_theme_constant_override("outline_size", 3)
	etiqueta.position = Vector2(-8, -12)
	ancla.add_child(etiqueta)
	padre.add_child(ancla)
	var tw := ancla.create_tween().set_parallel()
	tw.tween_property(ancla, "position:y", pos.y - 26.0, 0.8).set_ease(Tween.EASE_OUT)
	tw.tween_property(ancla, "modulate:a", 0.0, 0.8).set_delay(0.3)
	tw.chain().tween_callback(ancla.queue_free)


static func confeti(padre: Node, pos: Vector2) -> void:
	Sonido.efecto("brillo")
	var p := CPUParticles2D.new()
	p.z_index = 40
	p.position = pos
	p.one_shot = true
	p.amount = 28
	p.lifetime = 0.9
	p.explosiveness = 1.0
	p.direction = Vector2(0, -1)
	p.spread = 60.0
	p.initial_velocity_min = 70.0
	p.initial_velocity_max = 140.0
	p.gravity = Vector2(0, 260)
	p.scale_amount_min = 1.5
	p.scale_amount_max = 3.0
	p.angular_velocity_min = -360.0
	p.angular_velocity_max = 360.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.25, 0.5, 0.75, 1.0])
	g.colors = PackedColorArray(COLORES_CONFETI)
	p.color_initial_ramp = g
	padre.add_child(p)
	p.emitting = true
	padre.get_tree().create_timer(1.3).timeout.connect(p.queue_free)


## Rastro de huellitas por el piso, de `desde` a `hasta` (coordenadas de la sala).
static func huellitas(sala: Node2D, desde: Vector2, hasta: Vector2) -> void:
	var distancia := desde.distance_to(hasta)
	if distancia < 10.0:
		return
	var dir := (hasta - desde).normalized()
	var perpendicular := Vector2(-dir.y, dir.x)
	var cantidad := int(distancia / 14.0)
	for i in cantidad:
		var pata := Node2D.new()
		pata.position = desde + dir * (i * 14.0 + 8.0) + perpendicular * (3.0 if i % 2 == 0 else -3.0)
		pata.rotation = dir.angle() + PI / 2.0
		pata.modulate.a = 0.0
		var color := Color(0.45, 0.3, 0.2)
		pata.add_child(_poligono(_circulo(2.2, 7), color))
		for dedo in [Vector2(-2.2, -3.0), Vector2(0, -3.8), Vector2(2.2, -3.0)]:
			var d := _poligono(_circulo(0.9, 5), color)
			d.position = dedo
			pata.add_child(d)
		sala.add_child(pata)
		sala.move_child(pata, 0)   # sobre el piso, debajo de los personajes
		var tw := pata.create_tween()
		tw.tween_interval(i * 0.06)
		tw.tween_property(pata, "modulate:a", 0.85, 0.1)
		tw.tween_interval(1.8)
		tw.tween_property(pata, "modulate:a", 0.0, 0.5)
		tw.tween_callback(pata.queue_free)


## Una flecha que rebota arriba de `pos`, señalando hacia abajo. Devuelve el nodo (para sacarla).
static func flechita(sala: Node2D, pos: Vector2) -> Node2D:
	Sonido.efecto("ding")
	var f := Node2D.new()
	f.position = pos + Vector2(0, -14)
	var color := Color(1.0, 0.82, 0.25)
	var forma := PackedVector2Array([Vector2(-7, -10), Vector2(7, -10), Vector2(0, 0)])
	var borde := _poligono(PackedVector2Array([Vector2(-9, -11.5), Vector2(9, -11.5), Vector2(0, 2)]), Color(0.45, 0.28, 0.15))
	f.add_child(borde)
	f.add_child(_poligono(forma, color))
	f.add_child(_poligono(PackedVector2Array([Vector2(-3, -20), Vector2(3, -20), Vector2(3, -10), Vector2(-3, -10)]), color))
	f.z_index = 50
	sala.add_child(f)
	var tw := f.create_tween().set_loops()
	tw.tween_property(f, "position:y", f.position.y - 5, 0.35).set_trans(Tween.TRANS_SINE)
	tw.tween_property(f, "position:y", f.position.y, 0.35).set_trans(Tween.TRANS_SINE)
	return f


static func marcador_click(sala: Node2D, pos: Vector2) -> void:
	var anillo := Line2D.new()
	anillo.width = 1.5
	anillo.default_color = Color(1, 1, 1, 0.9)
	var puntos := _circulo(6.0, 16)
	puntos.append(puntos[0])
	anillo.points = puntos
	anillo.position = pos
	anillo.scale = Vector2(0.3, 0.15)
	sala.add_child(anillo)
	sala.move_child(anillo, 0)
	var tw := anillo.create_tween().set_parallel()
	tw.tween_property(anillo, "scale", Vector2(1.2, 0.6), 0.3)
	tw.tween_property(anillo, "modulate:a", 0.0, 0.3)
	tw.chain().tween_callback(anillo.queue_free)


## Sacude el nodo (pensado para la raíz de la zona, que vive en el origen).
static func temblor(nodo: Node2D, fuerza := 4.0, duracion := 0.3) -> void:
	Sonido.efecto("golpe", linear_to_db(clampf(fuerza / 5.0, 0.2, 1.0)))
	var tw := nodo.create_tween()
	var pasos := 6
	for i in pasos:
		var f := fuerza * (1.0 - float(i) / pasos)
		tw.tween_property(nodo, "position", Vector2(randf_range(-f, f), randf_range(-f, f)), duracion / pasos)
	tw.tween_property(nodo, "position", Vector2.ZERO, duracion / pasos)


static func _circulo(radio: float, lados: int) -> PackedVector2Array:
	var puntos := PackedVector2Array()
	for i in lados:
		var a := TAU * i / lados
		puntos.append(Vector2(cos(a), sin(a)) * radio)
	return puntos


static func _poligono(puntos: PackedVector2Array, color: Color) -> Polygon2D:
	var p := Polygon2D.new()
	p.polygon = puntos
	p.color = color
	return p
