class_name Ui
extends RefCounted
## Atajos para armar la interfaz con un estilo coherente mientras no haya arte.

const CREMA := Color(1.0, 0.97, 0.92)
const MARRON := Color(0.45, 0.3, 0.3)
const TEXTO := Color(0.3, 0.22, 0.22)
const ROSA := Color(0.75, 0.25, 0.45)


static func estilo_panel(fondo := CREMA, borde := MARRON, radio := 6, margen := 6) -> StyleBoxFlat:
	var e := StyleBoxFlat.new()
	e.bg_color = fondo
	e.border_color = borde
	e.set_border_width_all(2)
	e.set_corner_radius_all(radio)
	e.set_content_margin_all(margen)
	return e


static func etiqueta(texto: String, tam := 9, color := TEXTO) -> Label:
	var l := Label.new()
	l.text = texto
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


## `sonido`: el efecto que suena al apretarlo ("" para ninguno).
static func boton(texto: String, tam := 9, sonido := "click") -> Button:
	var b := Button.new()
	if sonido != "":
		b.pressed.connect(func() -> void: Sonido.efecto(sonido))
		b.mouse_entered.connect(func() -> void: Sonido.efecto("hover"))
	b.text = texto
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.add_theme_font_size_override("font_size", tam)
	b.add_theme_color_override("font_color", TEXTO)
	b.add_theme_color_override("font_hover_color", ROSA)
	b.add_theme_color_override("font_pressed_color", ROSA)
	b.add_theme_color_override("font_focus_color", TEXTO)
	b.add_theme_stylebox_override("normal", estilo_panel(Color(1, 0.93, 0.86), MARRON, 4, 3))
	b.add_theme_stylebox_override("hover", estilo_panel(Color(1, 0.88, 0.9), ROSA, 4, 3))
	b.add_theme_stylebox_override("pressed", estilo_panel(Color(1, 0.82, 0.86), ROSA, 4, 3))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return b


## Panel que no se come los clicks (para que pasen al juego).
static func panel(estilo: StyleBox) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", estilo)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p
