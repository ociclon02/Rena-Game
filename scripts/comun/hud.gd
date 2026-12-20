class_name Hud
extends CanvasLayer
## Interfaz fija de una zona: contador, objetivo, nombre de lo que está bajo el mouse
## y el botón del olfato de Duna.

signal olfatear
signal pedir_ayuda

var etiqueta_contador := "RIFAS"
## En false no se ve el botón del olfato ni el nombre bajo el mouse (las pantallas que no son top-down).
var con_olfato := true

var _panel_contador: PanelContainer
var _contador: Label
var _panel_objetivo: PanelContainer
var _objetivo: Label
var _hover: Label
var _boton_olfato: Button
var _boton_ayuda: Button
var _ayuda_disponible := false


func _ready() -> void:
	layer = 5
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)

	_panel_contador = Ui.panel(Ui.estilo_panel(Color(1, 0.95, 0.7), Color(0.6, 0.4, 0.2), 5, 4))
	_panel_contador.position = Vector2(6, 6)
	_contador = Ui.etiqueta("", 12, Color(0.45, 0.25, 0.15))
	_panel_contador.add_child(_contador)
	_panel_contador.visible = false   # sólo aparece en las zonas que llaman a set_contador
	raiz.add_child(_panel_contador)

	_panel_objetivo = Ui.panel(Ui.estilo_cartel())
	_panel_objetivo.anchor_left = 0.5
	_panel_objetivo.anchor_right = 0.5
	_panel_objetivo.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel_objetivo.offset_top = 6
	_objetivo = Ui.etiqueta("", 8)
	_panel_objetivo.add_child(_objetivo)
	raiz.add_child(_panel_objetivo)

	_hover = Ui.etiqueta("", 8, Color.WHITE)
	_hover.add_theme_color_override("font_outline_color", Color(0.25, 0.15, 0.15))
	_hover.add_theme_constant_override("outline_size", 3)
	raiz.add_child(_hover)

	_boton_olfato = Ui.boton("Olfato de Duna", 8)
	_boton_olfato.icon = Ui.icono("olfato")
	_boton_olfato.anchor_left = 1.0
	_boton_olfato.anchor_right = 1.0
	_boton_olfato.anchor_top = 1.0
	_boton_olfato.anchor_bottom = 1.0
	_boton_olfato.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_boton_olfato.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_boton_olfato.offset_right = -6
	_boton_olfato.offset_left = -6
	_boton_olfato.offset_bottom = -6
	_boton_olfato.offset_top = -6
	_boton_olfato.tooltip_text = "Si no sabés qué hacer, Duna te muestra el camino."
	_boton_olfato.pressed.connect(func() -> void: olfatear.emit())
	raiz.add_child(_boton_olfato)

	_boton_ayuda = Ui.boton("", 9)
	_boton_ayuda.anchor_top = 1.0
	_boton_ayuda.anchor_bottom = 1.0
	_boton_ayuda.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_boton_ayuda.offset_left = 6
	_boton_ayuda.offset_bottom = -6
	_boton_ayuda.offset_top = -6
	Ui.tono_boton(_boton_ayuda, "rosa")
	_boton_ayuda.pressed.connect(func() -> void: pedir_ayuda.emit())
	_boton_ayuda.hide()
	raiz.add_child(_boton_ayuda)


## Otro nombre para el botón del olfato (en Chaco, Duna todavía no es Duna: es un perro desconocido).
func set_texto_olfato(t: String) -> void:
	_boton_olfato.text = t
	_boton_olfato.tooltip_text = "Si no sabés qué hacer, el perro te muestra el camino."


func ocultar_contador() -> void:
	_panel_contador.visible = false


## El contador con un texto libre y sin el saltito (para una cuenta regresiva, que cambia cada segundo).
func set_contador_texto(texto: String) -> void:
	_panel_contador.visible = true
	_contador.text = texto


func set_contador(n: int, meta: int) -> void:
	_panel_contador.visible = true
	_contador.text = "%s  %d/%d" % [etiqueta_contador, n, meta]
	_panel_contador.pivot_offset = _panel_contador.size / 2.0
	var tw := _panel_contador.create_tween()
	_panel_contador.scale = Vector2(1.35, 1.35)
	_panel_contador.modulate = Color(1.3, 1.3, 1.0)
	tw.set_parallel()
	tw.tween_property(_panel_contador, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_panel_contador, "modulate", Color.WHITE, 0.35)


## Muestra u oculta el botón "Que lo haga Oco" (lo maneja la zona).
func set_ayuda(disponible: bool, texto := "") -> void:
	if texto != "":
		_boton_ayuda.text = texto
	if disponible and not _ayuda_disponible:
		Sonido.efecto("ayuda")
		# Aparece con un rebote, para que se note.
		_boton_ayuda.pivot_offset = _boton_ayuda.size / 2.0
		_boton_ayuda.scale = Vector2(0.4, 0.4)
		var tw := _boton_ayuda.create_tween()
		tw.tween_property(_boton_ayuda, "scale", Vector2.ONE, 0.4).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_ayuda_disponible = disponible


func set_objetivo(texto: String) -> void:
	_objetivo.text = texto
	_panel_objetivo.visible = texto != ""
	_panel_objetivo.offset_left = 0
	_panel_objetivo.offset_right = 0


## Un aviso corto que aparece arriba y se va solo ("Seguís donde habías quedado").
func aviso(texto: String, segundos := 2.5) -> void:
	var panel := Ui.panel(Ui.estilo_panel(Color(1, 0.95, 0.75, 0.95), Color(0.6, 0.4, 0.2), 6, 5))
	panel.add_child(Ui.etiqueta(texto, 9, Color(0.45, 0.25, 0.15)))
	panel.anchor_left = 0.5
	panel.anchor_right = 0.5
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.offset_top = 30
	panel.modulate.a = 0.0
	get_child(0).add_child(panel)
	var tw := panel.create_tween()
	tw.tween_property(panel, "modulate:a", 1.0, 0.3)
	tw.tween_interval(segundos)
	tw.tween_property(panel, "modulate:a", 0.0, 0.5)
	tw.tween_callback(panel.queue_free)


func set_hover(texto: String) -> void:
	_hover.text = texto


func _process(_delta: float) -> void:
	_hover.position = _hover.get_viewport().get_mouse_position() + Vector2(8, 8)
	_hover.visible = con_olfato and not Dialogo.activo
	_boton_olfato.visible = con_olfato and not Dialogo.activo
	_boton_ayuda.visible = _ayuda_disponible and not Dialogo.activo
