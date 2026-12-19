class_name Patadita
extends CanvasLayer
## La patadita para despertar a Oco: una barrita de fuerza con una aguja que va y viene.
## Muy suave (no se despierta), justa (abre los ojos y la ve) o muy fuerte ("¡AY!").
##
##     var r := await Patadita.jugar(self)   # "suave", "justa" o "fuerte"

signal terminado(resultado: String)

const ANCHO := 202.0                 ## lo que mide el dibujo de la barrita (200 de adentro + el borde)
const SUAVE := 0.36
const FUERTE := 0.74
const VELOCIDAD := 0.8               ## idas y vueltas por segundo
# El arte (Fable): la barrita con sus tres colores (el borde entre colores cae en SUAVE y FUERTE) y la aguja.
const IMG_BARRA := preload("res://arte/escenarios/retiro/patadita_barra.png")    ## 202×16
const IMG_AGUJA := preload("res://arte/escenarios/retiro/patadita_aguja.png")    ## 7×22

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
	_barra.custom_minimum_size = IMG_BARRA.get_size()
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
	_barra.draw_texture(IMG_BARRA, Vector2.ZERO)
	# La aguja, centrada en su punto (adentro del borde de 1 píxel), y sobresale un poco arriba y abajo.
	var x := 1.0 + _aguja * (IMG_BARRA.get_width() - 2.0)
	_barra.draw_texture(IMG_AGUJA, Vector2(round(x) - 3.0, (IMG_BARRA.get_height() - IMG_AGUJA.get_height()) / 2.0))
