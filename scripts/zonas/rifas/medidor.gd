class_name MedidorDeVenta
extends CanvasLayer
## La venta al paso: una barra con una aguja que va y viene, y una franja verde. Hay que frenarla
## (Espacio, E o click) en el verde. En el centro del verde, "¡Perfecta!" (compra dos).
##
##     var r := await MedidorDeVenta.jugar(self, 1.4, 0.26)   # "perfecta", "buena" o "mala"
##
## `velocidad` son idas y vueltas por segundo; `ancho`, la fracción de la barra que es verde.
## Si no se frena en unos segundos, cuenta como "mala" (la persona se aburre y se va).

signal terminado(resultado: String)

const ANCHO_BARRA := 220.0
const PACIENCIA := 4.5
const CENTRO_PERFECTO := 0.22     ## qué parte del verde (en el medio) cuenta como perfecta

var velocidad := 1.4
var ancho := 0.26

var _t := 0.0
var _aguja := 0.0
var _centro := 0.5
var _listo := false
var _barra: Control
var _texto: Label


static func jugar(padre: Node, vel: float, anchura: float) -> String:
	var m := MedidorDeVenta.new()
	m.velocidad = vel
	m.ancho = clampf(anchura, 0.08, 0.7)
	padre.add_child(m)
	var r: String = await m.terminado
	return r


func _ready() -> void:
	layer = 11
	_centro = randf_range(0.2 + ancho / 2.0, 0.8 - ancho / 2.0)
	_t = randf() * 0.5
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	var panel := Ui.panel(Ui.estilo_panel(Color(1, 0.97, 0.9), Ui.ROSA, 6, 6))
	panel.position = Vector2((480 - ANCHO_BARRA - 12) / 2.0, 200)
	raiz.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 3)
	panel.add_child(caja)
	_texto = Ui.etiqueta(Guion.texto("rifas/textos", "medidor"), 8, Ui.MARRON)
	_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(_texto)
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(ANCHO_BARRA, 14)
	_barra.draw.connect(_dibujar)
	caja.add_child(_barra)
	panel.pivot_offset = Vector2(ANCHO_BARRA / 2.0, 16)
	panel.scale = Vector2(0.7, 0.7)
	panel.create_tween().tween_property(panel, "scale", Vector2.ONE, 0.15).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _process(delta: float) -> void:
	if _listo:
		return
	_t += delta
	var fase := fmod(_t * velocidad, 1.0)
	_aguja = fase * 2.0 if fase < 0.5 else 2.0 - fase * 2.0     # va y viene
	_barra.queue_redraw()
	if Dialogo.auto_avance and absf(_aguja - _centro) < 0.02:
		_frenar()   # el bot de prueba siempre la clava
	elif _t >= PACIENCIA:
		_terminar("mala")


func _input(event: InputEvent) -> void:
	if _listo or get_tree().paused:
		return
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if click or event.is_action_pressed("accion") or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_frenar()


func _frenar() -> void:
	var d := absf(_aguja - _centro)
	if d <= ancho * CENTRO_PERFECTO / 2.0 + 0.012:
		_terminar("perfecta")
	elif d <= ancho / 2.0:
		_terminar("buena")
	else:
		_terminar("mala")


func _terminar(resultado: String) -> void:
	_listo = true
	_texto.text = Guion.texto("rifas/textos", "medidor_" + resultado)
	_texto.add_theme_color_override("font_color", {"perfecta": Ui.ROSA, "buena": Color(0.3, 0.55, 0.3)}.get(resultado, Color(0.45, 0.4, 0.4)))
	Sonido.efecto({"perfecta": "brillo", "buena": "click"}.get(resultado, "fallo"))
	_barra.queue_redraw()
	await get_tree().create_timer(0.45).timeout
	terminado.emit(resultado)
	queue_free()


func _dibujar() -> void:
	var r := Rect2(Vector2.ZERO, _barra.size)
	_barra.draw_rect(r, Color(0.88, 0.82, 0.78))
	var verde := Rect2((_centro - ancho / 2.0) * r.size.x, 0, ancho * r.size.x, r.size.y)
	_barra.draw_rect(verde, Color(0.55, 0.82, 0.5))
	var perfecto := ancho * CENTRO_PERFECTO
	_barra.draw_rect(Rect2((_centro - perfecto / 2.0) * r.size.x, 0, perfecto * r.size.x, r.size.y), Color(0.95, 0.5, 0.65))
	_barra.draw_rect(r, Ui.MARRON, false, 1.0)
	var x := _aguja * r.size.x
	_barra.draw_rect(Rect2(x - 1.5, -3, 3, r.size.y + 6), Color(0.25, 0.15, 0.15))
