class_name PanelOpciones
extends PanelContainer
## El panel de opciones (lo usan el título y la pausa): volumen de la música y de los efectos,
## y pantalla completa. Los cambios se aplican y se guardan al toque.

signal cerrado


func _ready() -> void:
	add_theme_stylebox_override("panel", Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 8, 10))
	mouse_filter = Control.MOUSE_FILTER_STOP
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 6)
	add_child(caja)

	var titulo := Ui.etiqueta(Guion.texto("comun/textos", "opciones"), 12, Ui.ROSA)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(titulo)
	caja.add_child(_fila_volumen(Guion.texto("comun/textos", "opcion_musica"), "musica"))
	caja.add_child(_fila_volumen(Guion.texto("comun/textos", "opcion_efectos"), "efectos"))

	var completa := CheckButton.new()
	completa.text = Guion.texto("comun/textos", "opcion_pantalla_completa")
	completa.button_pressed = bool(Ajustes.datos.pantalla_completa)
	completa.add_theme_font_size_override("font_size", 9)
	completa.add_theme_color_override("font_color", Ui.TEXTO)
	completa.add_theme_color_override("font_pressed_color", Ui.TEXTO)
	completa.add_theme_color_override("font_hover_color", Ui.ROSA)
	completa.toggled.connect(func(si: bool) -> void:
		Sonido.efecto("click")
		Ajustes.cambiar("pantalla_completa", si))
	caja.add_child(completa)

	var listo := Ui.boton(Guion.texto("comun/textos", "volver"), 9)
	listo.alignment = HORIZONTAL_ALIGNMENT_CENTER
	listo.pressed.connect(func() -> void:
		cerrado.emit()
		queue_free())
	caja.add_child(listo)


func _fila_volumen(texto: String, clave: String) -> Control:
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override("separation", 8)
	var etiqueta := Ui.etiqueta(texto, 9)
	etiqueta.custom_minimum_size = Vector2(56, 0)
	fila.add_child(etiqueta)
	var barra := HSlider.new()
	barra.min_value = 0
	barra.max_value = 100
	barra.step = 5
	barra.value = float(Ajustes.datos[clave]) * 100.0
	barra.custom_minimum_size = Vector2(110, 14)
	barra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	barra.value_changed.connect(func(v: float) -> void:
		Ajustes.cambiar(clave, v / 100.0)
		Sonido.efecto("click" if clave == "efectos" else "pop"))
	fila.add_child(barra)
	return fila
