extends CanvasLayer
## Caja de diálogo global (autoload `Dialogo`). Se usa con `await`:
##
##     await Dialogo.decir("Oco", "¡Hola!")
##     var i := await Dialogo.elegir(["Sí", "No"], "", "¿Vamos?")
##
## Los textos no se escriben en el código: salen de `dialogos/` a través de `Guion`.
## `expresion` es la cara del retrato ("risa", "que"…); se usa cuando haya retratos.
##
## Mientras está abierta, `activo` es true y el resto del juego no recibe clicks.
## Si Oco dice una línea que empieza con "¿Qué?", se suma solo al contador de los créditos.

signal _avanzar
signal _elegido(indice: int)
signal oco_dijo_que

const LETRAS_POR_SEGUNDO := 50.0

const COLORES := {
	"Oco": Color(0.22, 0.42, 0.8),
	"Rena": Color(0.8, 0.28, 0.48),
	"Profe": Color(0.35, 0.35, 0.42),
	"Bibliotecaria": Color(0.5, 0.3, 0.65),
}
const COLOR_POR_DEFECTO := Color(0.35, 0.5, 0.35)

var activo := false
## Para pruebas automáticas: avanza solo y elige siempre la primera opción.
var auto_avance := false

var _mostrando := false
var _escribiendo := false
var _con_opciones := false
var _tween: Tween

var _panel: PanelContainer
var _nombre: Label
var _texto: Label
var _opciones: VBoxContainer
var _seguir: Label


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	_construir()
	_panel.hide()


func decir(quien: String, texto: String, expresion := "") -> void:
	_mostrar(quien, texto, expresion)
	if auto_avance:
		await get_tree().create_timer(0.35 + texto.length() * 0.01).timeout
	else:
		await _avanzar
	_terminar()


func elegir(opciones: Array, quien := "", texto := "", expresion := "") -> int:
	_mostrar(quien, texto, expresion)
	_terminar_de_escribir()
	_con_opciones = true
	_seguir.hide()
	for hijo in _opciones.get_children():
		hijo.queue_free()
	for i in opciones.size():
		var boton := Ui.boton("%d. %s" % [i + 1, opciones[i]], 9)
		boton.pressed.connect(func() -> void: _elegido.emit(i))
		_opciones.add_child(boton)
	_opciones.show()
	_ajustar_alto.call_deferred()
	var elegido := 0
	if auto_avance:
		await get_tree().create_timer(0.5).timeout
	else:
		elegido = await _elegido
	_con_opciones = false
	_opciones.hide()
	for hijo in _opciones.get_children():
		hijo.queue_free()
	_terminar()
	return elegido


func _mostrar(quien: String, texto: String, _expresion := "") -> void:
	if quien.begins_with("Oco") and texto.begins_with("¿Qué?"):
		Estado.oco_dijo_que()
		oco_dijo_que.emit()
	_mostrando = true
	activo = true
	_panel.show()
	_nombre.visible = quien != ""
	_nombre.text = quien
	_nombre.add_theme_color_override("font_color", COLORES.get(quien, COLOR_POR_DEFECTO))
	_texto.visible = texto != ""
	_texto.text = texto
	_texto.visible_ratio = 0.0
	_escribiendo = true
	_seguir.hide()
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_texto, "visible_ratio", 1.0, maxf(0.05, texto.length() / LETRAS_POR_SEGUNDO))
	_tween.tween_callback(_terminar_de_escribir)
	_ajustar_alto.call_deferred()


func _terminar_de_escribir() -> void:
	if _tween:
		_tween.kill()
	_texto.visible_ratio = 1.0
	_escribiendo = false
	if not _con_opciones:
		_seguir.show()


func _terminar() -> void:
	_mostrando = false
	_quizas_ocultar.call_deferred()


func _quizas_ocultar() -> void:
	if not _mostrando:
		_panel.hide()
		activo = false


## El panel crece hacia arriba según el contenido; acá se lo achica de nuevo.
func _ajustar_alto() -> void:
	_panel.offset_top = _panel.offset_bottom


func _input(event: InputEvent) -> void:
	if not _mostrando or auto_avance:
		return
	if _con_opciones:
		if event is InputEventKey and event.pressed and not event.echo:
			var indice: int = event.keycode - KEY_1
			if indice >= 0 and indice < _opciones.get_child_count():
				get_viewport().set_input_as_handled()
				_elegido.emit(indice)
		return
	var es_click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if es_click or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		if _escribiendo:
			_terminar_de_escribir()
		else:
			_avanzar.emit()


func _construir() -> void:
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)

	_panel = Ui.panel(Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 6, 7))
	_panel.anchor_left = 0.0
	_panel.anchor_right = 1.0
	_panel.anchor_top = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = 10
	_panel.offset_right = -10
	_panel.offset_bottom = -6
	_panel.offset_top = -6
	_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	raiz.add_child(_panel)

	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 3)
	caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(caja)

	_nombre = Ui.etiqueta("", 9)
	caja.add_child(_nombre)

	var fila := HBoxContainer.new()
	fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caja.add_child(fila)

	_texto = Ui.etiqueta("", 9)
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.custom_minimum_size = Vector2(0, 14)
	_texto.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(_texto)

	_seguir = Ui.etiqueta("»", 10, Ui.ROSA)
	_seguir.size_flags_vertical = Control.SIZE_SHRINK_END
	fila.add_child(_seguir)

	_opciones = VBoxContainer.new()
	_opciones.add_theme_constant_override("separation", 3)
	caja.add_child(_opciones)
	var parpadeo := _seguir.create_tween().set_loops()
	parpadeo.tween_property(_seguir, "modulate:a", 0.2, 0.4)
	parpadeo.tween_property(_seguir, "modulate:a", 1.0, 0.4)
