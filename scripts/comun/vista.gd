class_name Vista
extends CanvasLayer
## Mirar algo de cerca: una imagen grande en el medio de la pantalla, con su título abajo. Si son varias,
## flechitas para pasar (teclado o click). Click afuera, Esc o Espacio cierra.
##
##     await Vista.mostrar(self, [{"textura": tex, "titulo": "La carta"}])
##     await Vista.mostrar(self, pinturas, 2, marco)      # empezando por la tercera, con un marco
##
## `marco`: una textura que va detrás de la imagen (por ejemplo un marco de madera), con su
## `marco_interior` (la esquina del hueco donde va la imagen). Sin marco, un borde simple.

signal cerrada

var items: Array = []
var indice := 0
var marco: Texture2D = null
var marco_interior := Vector2.ZERO
var escala := 1
var _lienzo: Control
var _titulo: Label
var _t := 0.0


static func mostrar(padre: Node, lista: Array, desde := 0, marco_: Texture2D = null, interior := Vector2.ZERO) -> void:
	if lista.is_empty():
		return
	var v := Vista.new()
	v.items = lista
	v.indice = clampi(desde, 0, lista.size() - 1)
	v.marco = marco_
	v.marco_interior = interior
	padre.add_child(v)
	Sonido.efecto("papel", -6.0)
	await v.cerrada
	v.queue_free()


func _ready() -> void:
	layer = 18
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_click)
	add_child(_lienzo)
	_titulo = Ui.etiqueta("", 10, Color(1, 0.95, 0.85))
	_titulo.add_theme_color_override("font_outline_color", Color(0.15, 0.08, 0.06))
	_titulo.add_theme_constant_override("outline_size", 4)
	_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_titulo.size = Vector2(480, 14)
	add_child(_titulo)
	_actualizar()
	if Dialogo.auto_avance:
		await get_tree().create_timer(1.2).timeout
		var z = get_parent()
		if z != null and z.has_method("bot_foto"):
			await z.bot_foto("vista_" + str(items[indice].get("foto", indice)))
		cerrada.emit()


func _actualizar() -> void:
	var it: Dictionary = items[indice]
	var tex: Texture2D = it.textura
	# Lo más grande que entre (en múltiplos enteros, para que el pixel art no se deforme).
	escala = maxi(1, mini(int(400.0 / tex.get_width()), int(210.0 / tex.get_height())))
	var titulo: String = it.get("titulo", "")
	if items.size() > 1:
		titulo = "%s   (%d/%d)" % [titulo, indice + 1, items.size()]
	_titulo.text = titulo
	_titulo.position = Vector2(0, 252)
	_lienzo.queue_redraw()


func _rect_imagen() -> Rect2:
	var tex: Texture2D = items[indice].textura
	var tam := tex.get_size() * escala
	return Rect2(((Vector2(480, 262) - tam) / 2.0).round(), tam)


func _process(delta: float) -> void:
	_t += delta


func _dibujar() -> void:
	var c := _lienzo
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.06, 0.04, 0.05, 0.82))
	var r := _rect_imagen()
	var tex: Texture2D = items[indice].textura
	if marco and escala == 1:
		c.draw_texture(marco, r.position - marco_interior)
	else:
		c.draw_rect(r.grow(6), Color(0.45, 0.3, 0.18))
		c.draw_rect(r.grow(4), Color(0.7, 0.52, 0.32))
		c.draw_rect(r.grow(1), Color(0.25, 0.15, 0.1))
	c.draw_texture_rect(tex, r, false)
	if items.size() > 1:
		var f := ThemeDB.fallback_font
		c.draw_string(f, Vector2(14, 140), "◀", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 0.95, 0.85))
		c.draw_string(f, Vector2(452, 140), "▶", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(1, 0.95, 0.85))


func _click(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if items.size() > 1 and event.position.x < 60:
			_pasar(-1)
		elif items.size() > 1 and event.position.x > 420:
			_pasar(1)
		else:
			cerrada.emit()


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed):
		return
	match event.keycode:
		KEY_LEFT, KEY_A: _pasar(-1)
		KEY_RIGHT, KEY_D: _pasar(1)
		KEY_ESCAPE, KEY_SPACE, KEY_ENTER, KEY_E: cerrada.emit()
	get_viewport().set_input_as_handled()


func _pasar(d: int) -> void:
	if items.size() < 2:
		return
	indice = (indice + d + items.size()) % items.size()
	Sonido.efecto("papel", -8.0)
	_actualizar()
