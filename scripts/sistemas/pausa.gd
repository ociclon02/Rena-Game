extends CanvasLayer
## La pausa (autoload `Pausa`). Adentro del juego hay un botón arriba a la derecha (y Esc):
## Seguir jugando · Opciones · Volver al cuarto · Ir al título.
## Lo hecho en la zona queda guardado (ver `Zona.guardar_progreso`).

var _boton: Button
var _fondo: ColorRect
var _menu: PanelContainer
var _al_cuarto: Button
var pausado := false


func _ready() -> void:
	layer = 40
	process_mode = Node.PROCESS_MODE_ALWAYS
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)

	_boton = Ui.boton("", 9)
	_boton.icon = Ui.icono("pausa")
	_boton.anchor_left = 1.0
	_boton.anchor_right = 1.0
	_boton.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_boton.offset_right = -6
	_boton.offset_left = -6
	_boton.offset_top = 6
	_boton.tooltip_text = "Pausa (Esc)"
	_boton.pressed.connect(pausar)
	raiz.add_child(_boton)

	_fondo = ColorRect.new()
	_fondo.color = Color(0.1, 0.06, 0.05, 0.55)
	_fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fondo.hide()
	raiz.add_child(_fondo)

	_menu = Ui.panel(Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 8, 10))
	_menu.mouse_filter = Control.MOUSE_FILTER_STOP
	_menu.set_anchors_preset(Control.PRESET_CENTER)
	_menu.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_menu.grow_vertical = Control.GROW_DIRECTION_BOTH
	_menu.hide()
	raiz.add_child(_menu)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 5)
	caja.custom_minimum_size = Vector2(150, 0)
	_menu.add_child(caja)
	var titulo := Ui.etiqueta(Guion.texto("comun/textos", "pausa"), 12, Ui.ROSA)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(titulo)
	caja.add_child(_opcion("pausa_seguir", seguir))
	caja.add_child(_opcion("opciones", _opciones))
	_al_cuarto = _opcion("pausa_al_cuarto", func() -> void: _salir_a("cuarto"))
	caja.add_child(_al_cuarto)
	caja.add_child(_opcion("pausa_al_titulo", func() -> void: _salir_a("titulo")))
	var aviso := Ui.etiqueta(Guion.texto("comun/textos", "pausa_aviso"), 7, Color(0.55, 0.42, 0.38))
	aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(aviso)


func _opcion(clave: String, accion: Callable) -> Button:
	var b := Ui.boton(Guion.texto("comun/textos", clave), 10)
	b.alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.pressed.connect(accion)
	return b


func _process(_delta: float) -> void:
	# El botón sólo existe adentro del juego (no en el título ni en los créditos).
	_boton.visible = _en_el_juego() and not pausado


## Adentro de una zona, y no durante su cierre (la escena final y la carta).
func _en_el_juego() -> bool:
	var zona := get_tree().current_scene
	return zona is Zona and not zona.flags.get("cerrando", false)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and _en_el_juego():
		get_viewport().set_input_as_handled()
		if pausado:
			seguir()
		else:
			pausar()


func pausar() -> void:
	if pausado:
		return
	pausado = true
	get_tree().paused = true
	Sonido.atenuar_musica(true, 0.3)
	_al_cuarto.visible = (get_tree().current_scene as Zona).id_zona != "cuarto"
	_fondo.show()
	_menu.show()


func seguir() -> void:
	if not pausado:
		return
	pausado = false
	get_tree().paused = false
	Sonido.atenuar_musica(false, 0.3)
	_fondo.hide()
	_menu.hide()
	for hijo in _menu.get_parent().get_children():
		if hijo is PanelOpciones:
			hijo.queue_free()


func _opciones() -> void:
	_menu.hide()
	var panel := PanelOpciones.new()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_menu.get_parent().add_child(panel)
	panel.cerrado.connect(func() -> void: _menu.show())


func _salir_a(destino: String) -> void:
	var zona := get_tree().current_scene
	if zona is Zona:
		zona.guardar_progreso()
	seguir()
	Sonido.atenuar_musica(false, 0.0)
	Juego.ir_a(destino)
