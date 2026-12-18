class_name Hoja
extends CanvasLayer
## Una hoja de papel en el centro de la pantalla, con título y párrafos (la postal del día, la carta
## entera). Si el texto es largo, se puede bajar con la ruedita o las flechitas. Se cierra con un
## click en "Cerrar", con Espacio o con Esc.
##
##     await Hoja.mostrar(self, "Postal del día 3", ["Hola…", "…"])

signal cerrada

const ANCHO := 320.0
const ALTO := 210.0
const PAPEL := Color(0.99, 0.96, 0.88)
const TINTA := Color(0.32, 0.2, 0.16)

var titulo := ""
var parrafos: Array = []
var pie := ""

var _scroll: ScrollContainer
var _cerrando := false


static func mostrar(padre: Node, titulo_hoja: String, textos: Array, texto_pie := "") -> void:
	var h := Hoja.new()
	h.titulo = titulo_hoja
	h.parrafos = textos
	h.pie = texto_pie
	padre.add_child(h)
	await h.cerrada


func _ready() -> void:
	layer = 24
	process_mode = Node.PROCESS_MODE_ALWAYS
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(raiz)
	var fondo := ColorRect.new()
	fondo.color = Color(0.08, 0.05, 0.04, 0.55)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.add_child(fondo)

	var papel := Ui.panel(Ui.estilo_panel(PAPEL, Color(0.7, 0.55, 0.4), 4, 12))
	papel.mouse_filter = Control.MOUSE_FILTER_STOP
	papel.position = Vector2((480 - ANCHO) / 2.0, (270 - ALTO) / 2.0)
	papel.custom_minimum_size = Vector2(ANCHO, ALTO)
	papel.size = Vector2(ANCHO, ALTO)
	raiz.add_child(papel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 6)
	papel.add_child(caja)
	var t := Ui.etiqueta(titulo, 11, Ui.ROSA)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(t)

	_scroll = ScrollContainer.new()
	_scroll.custom_minimum_size = Vector2(ANCHO - 24, ALTO - 64)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	caja.add_child(_scroll)
	var texto := VBoxContainer.new()
	texto.add_theme_constant_override("separation", 6)
	texto.custom_minimum_size = Vector2(ANCHO - 34, 0)
	_scroll.add_child(texto)
	for p in parrafos:
		var e := Ui.etiqueta(String(p), 9, TINTA)
		e.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		e.custom_minimum_size = Vector2(ANCHO - 34, 0)
		texto.add_child(e)

	var abajo := HBoxContainer.new()
	var p := Ui.etiqueta(pie, 8, Color(0.55, 0.45, 0.4))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	abajo.add_child(p)
	var cerrar := Ui.boton(Guion.texto("comun/textos", "cerrar"), 9)
	cerrar.pressed.connect(_cerrar)
	abajo.add_child(cerrar)
	caja.add_child(abajo)

	Sonido.efecto("papel")
	papel.pivot_offset = Vector2(ANCHO, ALTO) / 2.0
	papel.scale = Vector2(0.85, 0.85)
	papel.modulate.a = 0.0
	var tw := papel.create_tween().set_parallel()
	tw.tween_property(papel, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(papel, "modulate:a", 1.0, 0.2)
	if Dialogo.auto_avance:
		await get_tree().create_timer(0.8).timeout
		_cerrar()


func _input(event: InputEvent) -> void:
	if _cerrando:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("accion"):
		get_viewport().set_input_as_handled()
		_cerrar()
	elif event.is_action_pressed("mover_abajo") or event.is_action_pressed("mover_arriba"):
		get_viewport().set_input_as_handled()
		_scroll.scroll_vertical += 24 if event.is_action_pressed("mover_abajo") else -24


func _cerrar() -> void:
	if _cerrando:
		return
	_cerrando = true
	Sonido.efecto("click")
	cerrada.emit()
	queue_free()
