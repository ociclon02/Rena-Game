class_name RespuestaQueSeEscapa
extends CanvasLayer
## Elegir qué contestar… cuando lo que querés decir no te sale. Las respuestas que no son la `fija`
## se escapan del mouse (y del teclado) y después se borran; sólo se puede tocar la fija.
## Para el parque: Oco dice lo de ser amigos y sólo queda "Bueno… sí. Amigos."
##
##     await RespuestaQueSeEscapa.jugar(self, "¿Amigos?", ["Me gustás.", "No.", "Bueno… sí. Amigos."], 2)

signal terminado

var pregunta := ""
var opciones: Array = []
var fija := 0

var _panel: Control
var _botones: Array = []
var _escapes := {}            ## botón -> cuántas veces se escapó


static func jugar(padre: Node, texto: String, ops: Array, indice_fija: int) -> void:
	var r := RespuestaQueSeEscapa.new()
	r.pregunta = texto
	r.opciones = ops
	r.fija = indice_fija
	padre.add_child(r)
	await r.terminado


func _ready() -> void:
	layer = 21
	_panel = Control.new()
	_panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_panel)
	var fondo := Ui.panel(Ui.estilo_panel(Color(1, 0.97, 0.92, 0.95), Ui.MARRON, 8, 8))
	fondo.position = Vector2(110, 150)
	fondo.custom_minimum_size = Vector2(260, 30)
	fondo.add_child(Ui.etiqueta(pregunta, 9))
	_panel.add_child(fondo)
	for i in opciones.size():
		var b := Ui.boton(opciones[i], 9, "elegir" if i == fija else "")
		b.position = Vector2(130, 192 + i * 18)
		_panel.add_child(b)
		_botones.append(b)
		if i == fija:
			b.pressed.connect(_elegir)
		else:
			b.mouse_entered.connect(_escapar.bind(b))
			b.focus_entered.connect(_escapar.bind(b))
			b.pressed.connect(_no_sale.bind(b))
	# Las respuestas de verdad, arriba; la fija, abajo de todo.
	_botones[fija].position = Vector2(130, 192 + (opciones.size() - 1) * 18)
	var j := 0
	for i in opciones.size():
		if i != fija:
			_botones[i].position = Vector2(130, 192 + j * 18)
			j += 1
	if Dialogo.auto_avance:
		await get_tree().create_timer(0.6).timeout
		for b in _botones:
			if b != _botones[fija]:
				_escapar(b)
		await get_tree().create_timer(1.2).timeout
		_elegir()
	else:
		_botones[0 if fija != 0 else 1].grab_focus.call_deferred()


## La respuesta se va para otro lado. A la segunda, se borra.
func _escapar(b: Button) -> void:
	if not is_instance_valid(b) or b.get_meta("yendo", false):
		return
	_escapes[b] = _escapes.get(b, 0) + 1
	b.release_focus()
	if _escapes[b] >= 2:
		_borrar(b)
		return
	b.set_meta("yendo", true)
	var destino := Vector2(randf_range(20, 360), randf_range(20, 120))
	Sonido.efecto("pop", -8.0, 1.4)
	var tw := b.create_tween()
	tw.tween_property(b, "position", destino, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func() -> void: b.set_meta("yendo", false))
	if not _botones[fija].has_focus():
		_botones[fija].grab_focus.call_deferred()


## Si igual la alcanza: no le sale. Tiembla y se borra.
func _no_sale(b: Button) -> void:
	var p := b.position
	var tw := b.create_tween()
	for i in 4:
		tw.tween_property(b, "position", p + Vector2(3 if i % 2 == 0 else -3, 0), 0.04)
	tw.tween_callback(_borrar.bind(b))


func _borrar(b: Button) -> void:
	if not is_instance_valid(b) or b.get_meta("borrando", false):
		return
	b.set_meta("borrando", true)
	b.disabled = true
	var tw := b.create_tween()
	tw.tween_property(b, "modulate:a", 0.0, 0.6)
	tw.tween_callback(b.hide)


func _elegir() -> void:
	terminado.emit()
	queue_free()
