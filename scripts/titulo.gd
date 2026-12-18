extends Control
## La pantalla de título: el nombre del juego, Rena y Duna, y los botones Jugar/Seguir y Opciones.
## Textos en `dialogos/comun.txt` (titulo, subtitulo, jugar…).

const RENA := preload("res://arte/personajes/rena/rena_quieta_abajo.png")
const DUNA := preload("res://arte/personajes/duna/duna_quieta_abajo.png")

var _botones: VBoxContainer
var _sprites: Array[Sprite2D] = []
var _fundido: ColorRect
var _yendo := false


func _ready() -> void:
	Sonido.musica("cuarto")
	set_anchors_preset(Control.PRESET_FULL_RECT)
	draw.connect(_dibujar_fondo)

	var titulo := Ui.etiqueta(Guion.texto("comun/textos", "titulo"), 28, Color(0.62, 0.3, 0.25))
	titulo.add_theme_color_override("font_outline_color", Color(1, 0.95, 0.85))
	titulo.add_theme_constant_override("outline_size", 6)
	titulo.position = Vector2(196, 50)
	add_child(titulo)
	var sub := Ui.etiqueta(Guion.texto("comun/textos", "subtitulo"), 9, Color(0.55, 0.38, 0.3))
	sub.position = Vector2(200, 92)
	add_child(sub)

	# Rena y Duna, quietitas (dos cuadros cada una, como en el juego).
	for datos in [[RENA, Vector2(92, 200)], [DUNA, Vector2(136, 200)]]:
		var s := Sprite2D.new()
		s.texture = datos[0]
		s.hframes = 2
		s.scale = Vector2(2, 2)
		s.centered = false
		s.offset = Vector2(-datos[0].get_width() / 4.0, -datos[0].get_height())
		s.position = datos[1]
		add_child(s)
		_sprites.append(s)
	var parpadeo := create_tween().set_loops()
	parpadeo.tween_interval(0.55)
	parpadeo.tween_callback(func() -> void:
		for s in _sprites:
			s.frame = 1 - s.frame)

	_botones = VBoxContainer.new()
	_botones.add_theme_constant_override("separation", 6)
	_botones.position = Vector2(206, 130)
	_botones.custom_minimum_size = Vector2(120, 0)
	add_child(_botones)
	var hay_partida: bool = not Estado.datos.zonas_completadas.is_empty() or not Estado.datos.progreso_zonas.is_empty()
	var jugar := Ui.boton(Guion.texto("comun/textos", "seguir_jugando" if hay_partida else "jugar"), 12)
	jugar.alignment = HORIZONTAL_ALIGNMENT_CENTER
	jugar.pressed.connect(_jugar)
	_botones.add_child(jugar)
	var opciones := Ui.boton(Guion.texto("comun/textos", "opciones"), 10)
	opciones.alignment = HORIZONTAL_ALIGNMENT_CENTER
	opciones.pressed.connect(abrir_opciones)
	_botones.add_child(opciones)

	_fundido = ColorRect.new()
	_fundido.color = Color(0, 0, 0, 1)
	_fundido.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fundido.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_fundido)
	create_tween().tween_property(_fundido, "color:a", 0.0, 0.8)

	if "--bot" in OS.get_cmdline_user_args():
		_bot()


func abrir_opciones() -> PanelOpciones:
	_botones.hide()
	var panel := PanelOpciones.new()
	panel.position = Vector2(170, 100)
	add_child(panel)
	move_child(panel, _fundido.get_index())
	panel.cerrado.connect(func() -> void: _botones.show())
	return panel


func _jugar() -> void:
	if _yendo:
		return
	_yendo = true
	var tw := create_tween()
	tw.tween_property(_fundido, "color:a", 1.0, 0.5)
	await tw.finished
	# La primera vez, el prólogo; después, directo al cuarto.
	Juego.ir_a("cuarto" if Estado.zona_completada("prologo") else "prologo")


func _dibujar_fondo() -> void:
	# Cielo de atardecer, cálido y amarillo, con un sol grande atrás.
	var franjas := [Color(1.0, 0.93, 0.78), Color(1.0, 0.88, 0.68), Color(0.99, 0.8, 0.6), Color(0.96, 0.72, 0.56)]
	for i in franjas.size():
		draw_rect(Rect2(0, i * 50, 480, 50), franjas[i])
	draw_circle(Vector2(120, 150), 70, Color(1, 0.95, 0.6, 0.55))
	draw_circle(Vector2(120, 150), 48, Color(1, 0.9, 0.5, 0.7))
	draw_rect(Rect2(0, 200, 480, 70), Color(0.82, 0.62, 0.42))
	draw_rect(Rect2(0, 200, 480, 3), Color(0.7, 0.5, 0.33))


func _bot() -> void:
	await get_tree().create_timer(1.0).timeout
	await _foto("00_titulo")
	var panel := abrir_opciones()
	await get_tree().create_timer(0.3).timeout
	await _foto("00b_opciones")
	panel.cerrado.emit()
	panel.queue_free()
	_jugar()


func _foto(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))
