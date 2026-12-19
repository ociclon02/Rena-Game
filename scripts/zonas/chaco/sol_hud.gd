extends CanvasLayer
## Arriba a la izquierda, en Chaco: el reloj de la mañana (un solcito que sube), la barrita de aguante
## y los dos termos. Click en un termo (o la tecla T): un trago.

const ARTE := "res://arte/escenarios/chaco/"

var zona
var _panel: PanelContainer
var _hora: Label
var _barra: Control
var _termos: Array = []                  ## Button
var _img_termo: Texture2D = null         ## hoja de 3 cuadros: lleno, mitad, vacío


func _ready() -> void:
	layer = 4
	if ResourceLoader.exists(ARTE + "termo.png"):
		_img_termo = load(ARTE + "termo.png")
	_panel = Ui.panel(Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 6, 3))
	_panel.position = Vector2(6, 6)
	add_child(_panel)
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override("separation", 3)
	_panel.add_child(fila)
	var sol := TextureRect.new()
	sol.texture = load(ARTE + "sol.png") if ResourceLoader.exists(ARTE + "sol.png") else Ui.icono("estrella")
	sol.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fila.add_child(sol)
	_hora = Ui.etiqueta("8:30", 9)
	_hora.custom_minimum_size = Vector2(24, 0)
	fila.add_child(_hora)
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(40, 10)
	_barra.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_barra.draw.connect(_dibujar_barra)
	_barra.tooltip_text = Guion.texto("chaco/textos", "aguante")
	fila.add_child(_barra)
	for i in 2:
		var b := Button.new()
		b.flat = true
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(16, 18)
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		b.tooltip_text = Guion.texto("chaco/textos", "termo")
		b.pressed.connect(func() -> void: zona.tomar_agua())
		b.draw.connect(_dibujar_termo.bind(b, i))
		fila.add_child(b)
		_termos.append(b)


func _process(_delta: float) -> void:
	if zona == null:
		return
	_hora.text = zona.hora_texto()
	_hora.add_theme_color_override("font_color", Color(0.75, 0.3, 0.2) if zona.hora >= zona.HORA_ALMUERZO - 0.5 else Ui.TEXTO)
	_barra.queue_redraw()
	for b in _termos:
		b.queue_redraw()


func _dibujar_barra() -> void:
	var r := Rect2(Vector2.ZERO, _barra.size)
	_barra.draw_style_box(Ui.textura("barra_fondo", [3, 3, 3, 3], [0, 0, 0, 0]), r)
	var a: float = zona.aguante if zona else 100.0
	var lleno := (r.size.x - 4.0) * a / 100.0
	if lleno >= 2.0:
		# Agua: celeste; cuando queda poco, se pone naranja y titila.
		var col := Color(0.55, 0.8, 1.0) if a > 25.0 else Color(1.0, 0.55, 0.3, 0.6 + 0.4 * absf(sin(Time.get_ticks_msec() / 150.0)))
		_barra.draw_rect(Rect2(2, 2, lleno, r.size.y - 4), col)
		_barra.draw_rect(Rect2(2, 2, lleno, 1), Color(1, 1, 1, 0.5))


func _dibujar_termo(b: Button, i: int) -> void:
	var quedan: int = zona.termos[i] if zona else 4
	var cuadro := 0 if quedan >= 3 else (1 if quedan >= 1 else 2)
	if _img_termo:
		b.draw_texture_rect_region(_img_termo, Rect2(0, 1, 16, 16), Rect2(cuadro * 16, 0, 16, 16))
	else:
		b.draw_rect(Rect2(4, 2, 8, 14), Color("#4a2f2a"))
		b.draw_rect(Rect2(5, 3, 6, 12), Color(0.9, 0.9, 0.95))
		b.draw_rect(Rect2(5, 15 - 3 * quedan, 6, 3 * quedan), Color(0.55, 0.8, 1.0))
	# los tragos que quedan, en puntitos abajo
	for k in quedan:
		b.draw_rect(Rect2(2 + k * 3, 17, 2, 1), Color(0.3, 0.55, 0.8))
