class_name RezarConVela
extends CanvasLayer
## Rezar en el cuarto, con una vela. Rena escribe lo que quiera (o nada) y prende una velita.
## **Lo que escribe no se guarda nunca ni se muestra en ningún lado**: sólo se cuenta la vela.
## Una por día.
##
##     var prendio := await RezarConVela.mostrar(self)

signal terminado(prendio: bool)

var _texto: TextEdit
var _listo := false


static func mostrar(padre: Node) -> bool:
	var r := RezarConVela.new()
	padre.add_child(r)
	var prendio: bool = await r.terminado
	return prendio


func _ready() -> void:
	layer = 24
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(raiz)
	var fondo := ColorRect.new()
	fondo.color = Color(0.05, 0.03, 0.02, 0.7)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.add_child(fondo)
	var panel := Ui.panel(Ui.estilo_panel(Color(0.99, 0.96, 0.88), Color(0.85, 0.65, 0.3), 6, 10))
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.position = Vector2(80, 50)
	panel.custom_minimum_size = Vector2(320, 0)
	raiz.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 6)
	panel.add_child(caja)
	var t := Ui.etiqueta(Guion.texto("cuarto/textos", "vela_titulo"), 10, Color(0.6, 0.4, 0.15))
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size = Vector2(300, 0)
	caja.add_child(t)
	_texto = TextEdit.new()
	_texto.custom_minimum_size = Vector2(300, 70)
	_texto.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_texto.placeholder_text = Guion.texto("cuarto/textos", "vela_placeholder")
	_texto.add_theme_font_size_override("font_size", 9)
	caja.add_child(_texto)
	var aviso := Ui.etiqueta(Guion.texto("cuarto/textos", "vela_aviso"), 7, Color(0.55, 0.45, 0.4))
	aviso.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	aviso.custom_minimum_size = Vector2(300, 0)
	caja.add_child(aviso)
	var botones := HBoxContainer.new()
	botones.alignment = BoxContainer.ALIGNMENT_END
	var no := Ui.boton(Guion.texto("cuarto/textos", "vela_ahora_no"), 9)
	no.pressed.connect(_terminar.bind(false))
	botones.add_child(no)
	var si := Ui.boton(Guion.texto("cuarto/textos", "vela_prender"), 9, "brillo")
	si.pressed.connect(_terminar.bind(true))
	botones.add_child(si)
	caja.add_child(botones)
	if Dialogo.auto_avance:
		await get_tree().create_timer(0.6).timeout
		_terminar(true)
	else:
		_texto.grab_focus.call_deferred()


func _terminar(prendio: bool) -> void:
	if _listo:
		return
	_listo = true
	_texto.text = ""          # lo escrito se borra: no se guarda en ningún lado
	terminado.emit(prendio)
	queue_free()
