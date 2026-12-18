class_name Polaroid
extends CanvasLayer
## Una foto grande en el centro de la pantalla, con marco blanco (la foto del GM, o una foto de la
## pared del cuarto cuando se la mira).
##
##     var p := Polaroid.mostrar(self, textura, "El cumple de Facu")
##     ...
##     p.cerrar()

var textura: Texture2D
var epigrafe := ""

var _foto: Control


static func mostrar(padre: Node, tex: Texture2D, texto := "") -> Polaroid:
	var p := Polaroid.new()
	p.textura = tex
	p.epigrafe = texto
	padre.add_child(p)
	return p


## La foto guardada de una zona (o null si todavía no se sacó, o si no se pudo).
static func cargar(id_zona: String) -> Texture2D:
	var ruta := Estado.ruta_foto(id_zona)
	if not FileAccess.file_exists(ruta):
		return null
	var img := Image.load_from_file(ruta)
	if img == null or img.is_empty():
		return null
	return ImageTexture.create_from_image(img)


func _ready() -> void:
	layer = 18
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)

	_foto = Control.new()
	_foto.size = Vector2(260, 172)
	_foto.position = Vector2((480 - 260) / 2.0, 22)
	_foto.pivot_offset = _foto.size / 2.0
	_foto.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_foto.draw.connect(_dibujar)
	raiz.add_child(_foto)

	_foto.rotation = -0.05
	_foto.scale = Vector2(1.4, 1.4)
	_foto.modulate.a = 0.0
	var tw := _foto.create_tween().set_parallel()
	tw.tween_property(_foto, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_foto, "modulate:a", 1.0, 0.25)
	tw.tween_property(_foto, "rotation", 0.03, 0.35)


func cerrar() -> void:
	if not is_instance_valid(_foto):
		return
	var tw := _foto.create_tween()
	tw.tween_property(_foto, "modulate:a", 0.0, 0.25)
	tw.tween_callback(queue_free)


func _dibujar() -> void:
	var s := _foto.size
	_foto.draw_rect(Rect2(Vector2(3, 4), s), Color(0, 0, 0, 0.25))       # sombra
	_foto.draw_rect(Rect2(Vector2.ZERO, s), Color(0.99, 0.98, 0.95))     # el papel
	var adentro := Rect2(10, 10, s.x - 20, (s.x - 20) * 9.0 / 16.0)
	if textura != null:
		_foto.draw_texture_rect(textura, adentro, false)
	else:
		_foto.draw_rect(adentro, Color(0.8, 0.78, 0.74))
	if epigrafe != "":
		_foto.draw_string(ThemeDB.fallback_font, Vector2(0, s.y - 10), epigrafe, HORIZONTAL_ALIGNMENT_CENTER,
				s.x, 10, Color(0.35, 0.25, 0.25))
