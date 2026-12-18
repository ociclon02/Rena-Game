class_name Patadita
extends CanvasLayer
## La patadita para despertar a Oco: una barrita de fuerza con una aguja que va y viene.
## Muy suave (no se despierta), justa (abre los ojos y la ve) o muy fuerte ("¡AY!").
##
##     var r := await Patadita.jugar(self)   # "suave", "justa" o "fuerte"

signal terminado(resultado: String)

const ANCHO := 200.0
const SUAVE := 0.36
const FUERTE := 0.74
const VELOCIDAD := 0.8               ## idas y vueltas por segundo

var _t := 0.0
var _aguja := 0.0
var _listo := false
var _barra: Control
var _texto: Label


static func jugar(padre: Node) -> String:
	var p := Patadita.new()
	padre.add_child(p)
	var r: String = await p.terminado
	return r


func _ready() -> void:
	layer = 11
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)
	var panel := Ui.panel(Ui.estilo_panel(Color(1, 0.97, 0.9), Ui.ROSA, 6, 6))
	panel.position = Vector2((480 - ANCHO - 12) / 2.0, 186)
	raiz.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 3)
	panel.add_child(caja)
	_texto = Ui.etiqueta(Guion.texto("retiro/textos", "patadita"), 8, Ui.MARRON)
	_texto.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(_texto)
	_barra = Control.new()
	_barra.custom_minimum_size = Vector2(ANCHO, 14)
	_barra.draw.connect(_dibujar)
	caja.add_child(_barra)
	var etiquetas := HBoxContainer.new()
	for k in ["patadita_suave", "patadita_justa", "patadita_fuerte"]:
		var e := Ui.etiqueta(Guion.texto("retiro/textos", k + "_etiqueta"), 7, Ui.MARRON)
		e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		e.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		etiquetas.add_child(e)
	caja.add_child(etiquetas)


func _process(delta: float) -> void:
	if _listo:
		return
	_t += delta
	var fase := fmod(_t * VELOCIDAD, 1.0)
	_aguja = fase * 2.0 if fase < 0.5 else 2.0 - fase * 2.0
	_barra.queue_redraw()
	if Dialogo.auto_avance and absf(_aguja - 0.55) < 0.02:
		_frenar()


func _input(event: InputEvent) -> void:
	if _listo or get_tree().paused:
		return
	var click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if click or event.is_action_pressed("accion") or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_frenar()


func _frenar() -> void:
	_listo = true
	var r := "suave" if _aguja < SUAVE else ("fuerte" if _aguja > FUERTE else "justa")
	_texto.text = Guion.texto("retiro/textos", "patadita_" + r)
	Sonido.efecto({"justa": "brillo", "fuerte": "golpe"}.get(r, "click"))
	await get_tree().create_timer(0.5).timeout
	terminado.emit(r)
	queue_free()


func _dibujar() -> void:
	var r := Rect2(Vector2.ZERO, _barra.size)
	_barra.draw_rect(Rect2(0, 0, r.size.x * SUAVE, r.size.y), Color(0.7, 0.8, 0.9))
	_barra.draw_rect(Rect2(r.size.x * SUAVE, 0, r.size.x * (FUERTE - SUAVE), r.size.y), Color(0.55, 0.82, 0.5))
	_barra.draw_rect(Rect2(r.size.x * FUERTE, 0, r.size.x * (1.0 - FUERTE), r.size.y), Color(0.95, 0.5, 0.45))
	_barra.draw_rect(r, Ui.MARRON, false, 1.0)
	var x := _aguja * r.size.x
	_barra.draw_rect(Rect2(x - 1.5, -3, 3, r.size.y + 6), Color(0.25, 0.15, 0.15))
