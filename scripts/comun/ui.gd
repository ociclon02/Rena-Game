class_name Ui
extends RefCounted
## Atajos para armar la interfaz con un estilo coherente. Usa el kit pixel art de `arte/ui/` (Fable):
## los paneles claros salen con marco de madera y los botones con su labio; los de colores especiales
## (el teléfono del chat, etc.) siguen siendo planos.

const CREMA := Color(1.0, 0.97, 0.92)
const MARRON := Color(0.45, 0.3, 0.3)
const TEXTO := Color(0.3, 0.22, 0.22)
const ROSA := Color(0.75, 0.25, 0.45)


const DIR := "res://arte/ui/"


## Una pieza 9-patch del kit. `m`: márgenes de la textura [izq, arriba, der, abajo]; `c`: de contenido.
static func textura(nombre: String, m: Array, c: Array) -> StyleBoxTexture:
	var e := StyleBoxTexture.new()
	e.texture = load(DIR + nombre + ".png")
	e.texture_margin_left = m[0]
	e.texture_margin_top = m[1]
	e.texture_margin_right = m[2]
	e.texture_margin_bottom = m[3]
	e.content_margin_left = c[0]
	e.content_margin_top = c[1]
	e.content_margin_right = c[2]
	e.content_margin_bottom = c[3]
	e.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	e.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	return e


## El papel de carta (la caja de diálogo con su jazmín, o lisa).
static func estilo_papel(con_flor := false, margen := 10) -> StyleBoxTexture:
	if con_flor:
		var e := textura("caja_dialogo", [8, 19, 20, 8], [margen, margen - 1, margen + 2, margen - 2])
		e.expand_margin_top = 4
		e.expand_margin_right = 4
		return e
	return textura("caja_dialogo_lisa", [8, 8, 8, 8], [margen, margen - 1, margen, margen - 1])


static func estilo_cartel() -> StyleBoxTexture:
	return textura("cartel_objetivo", [13, 7, 13, 7], [13, 2, 13, 5])


static func estilo_burbuja() -> StyleBoxTexture:
	return textura("burbuja", [5, 5, 5, 5], [5, 3, 5, 3])


static func estilo_panel(fondo := CREMA, borde := MARRON, radio := 6, margen := 6) -> StyleBox:
	if fondo.a >= 0.5 and fondo.get_luminance() > 0.75:
		if margen <= 5:
			return textura("panel_chico", [4, 4, 4, 4], [maxi(margen, 5), maxi(margen - 1, 3), maxi(margen, 5), maxi(margen - 1, 3)])
		return textura("panel", [6, 6, 6, 6], [margen + 2, margen + 1, margen + 2, margen + 1])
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
	tono_boton(b, "")
	b.add_theme_stylebox_override("disabled", textura("boton_deshabilitado", [4, 4, 4, 6], [6, 2, 6, 4]))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return b


## Pinta el botón con el amarillo de siempre (`tono` "") o con el rosa de los especiales ("rosa"):
## la ayuda, "Que lo haga Oco", la tarjeta elegida.
static func tono_boton(b: Button, tono: String) -> void:
	var pre := "boton_" + (tono + "_" if tono != "" else "")
	b.add_theme_stylebox_override("normal", textura(pre + "normal", [4, 4, 4, 6], [6, 2, 6, 4]))
	b.add_theme_stylebox_override("hover", textura(pre + "hover", [4, 4, 4, 6], [6, 2, 6, 4]))
	b.add_theme_stylebox_override("pressed", textura(pre + "apretado", [4, 6, 4, 4], [6, 4, 6, 2]))


## La plaquita del nombre de quien habla.
static func estilo_placa() -> StyleBoxTexture:
	return textura("placa_nombre", [4, 4, 4, 4], [5, 1, 5, 2])


## Panel que no se come los clicks (para que pasen al juego).
static func panel(estilo: StyleBox) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", estilo)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


## Un ícono 16×16 del kit (`icono_<nombre>.png`).
static func icono(nombre: String) -> Texture2D:
	return load(DIR + "icono_" + nombre + ".png")
