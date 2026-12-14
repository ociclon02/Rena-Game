extends Control
## Los créditos: el texto sube por la pantalla y al final queda el contador del "¿qué?".
## Click: pasa directo al final; en el final, vuelve al título. Textos en `dialogos/creditos.txt`.

const VELOCIDAD := 22.0              ## píxeles por segundo

var _rodando: VBoxContainer
var _final: VBoxContainer
var _en_final := false
var _listo := false


func _ready() -> void:
	Sonido.musica("cuarto")
	set_anchors_preset(Control.PRESET_FULL_RECT)
	var fondo := ColorRect.new()
	fondo.color = Color(0.22, 0.14, 0.12)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(fondo)

	var datos := {
		"que": Estado.datos.contador_que,
		"ayudas": Estado.datos.ayudas_de_oco,
		"titulo": Guion.texto("comun/textos", "titulo"),
	}
	_rodando = VBoxContainer.new()
	_rodando.add_theme_constant_override("separation", 3)
	_rodando.position = Vector2(0, 280)
	_rodando.size = Vector2(480, 0)
	add_child(_rodando)
	for linea in Guion.lista("creditos/rodando", datos):
		_rodando.add_child(_linea(linea))

	_final = VBoxContainer.new()
	_final.add_theme_constant_override("separation", 8)
	_final.set_anchors_preset(Control.PRESET_CENTER)
	_final.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_final.grow_vertical = Control.GROW_DIRECTION_BOTH
	_final.modulate.a = 0.0
	add_child(_final)
	for linea in Guion.lista("creditos/final", datos):
		var l := Ui.etiqueta(linea, 12, Color(1, 0.9, 0.7))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_final.add_child(l)

	if "--bot" in OS.get_cmdline_user_args():
		_bot()


func _linea(texto: String) -> Control:
	if texto == "-":
		var espacio := Control.new()
		espacio.custom_minimum_size = Vector2(0, 10)
		return espacio
	var titulo := texto.begins_with("* ")
	var l := Ui.etiqueta(texto.trim_prefix("* "), 12 if titulo else 9,
			Color(1, 0.8, 0.55) if titulo else Color(0.98, 0.93, 0.86))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.custom_minimum_size = Vector2(480, 0)
	return l


func _process(delta: float) -> void:
	if _en_final:
		return
	_rodando.position.y -= VELOCIDAD * delta
	if _rodando.position.y + _rodando.size.y < 0:
		_ir_al_final()


func _ir_al_final() -> void:
	if _en_final:
		return
	_en_final = true
	var tw := create_tween()
	tw.tween_property(_rodando, "modulate:a", 0.0, 0.6)
	tw.tween_interval(0.6)
	tw.tween_property(_final, "modulate:a", 1.0, 1.6)
	tw.tween_interval(1.5)
	tw.tween_callback(func() -> void: _listo = true)


func _input(event: InputEvent) -> void:
	var es_click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if not (es_click or event.is_action_pressed("ui_accept")):
		return
	if not _en_final:
		_ir_al_final()
	elif _listo:
		Juego.ir_a("titulo")


func _bot() -> void:
	await get_tree().create_timer(4.0).timeout
	await _foto("30_creditos")
	_ir_al_final()
	await get_tree().create_timer(3.5).timeout
	await _foto("31_creditos_final")
	get_tree().quit()


func _foto(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))
