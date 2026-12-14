class_name PedazoDeCarta
extends CanvasLayer
## La pantalla del pedazo de carta que el Oco de cada época le da a Rena al final de la zona.
##
##     await PedazoDeCarta.mostrar(self, "rifas")
##
## El texto sale de `dialogos/carta.txt` (sección con el id de la zona; cada línea es un párrafo).
## El papel viene atado con el cordón: por ahora se ven dos hebras (Oco y Rena); la tercera
## (Jesús) aparece recién al final del juego (`tres_hebras`).

signal cerrada

const ANCHO := 300.0
const ALTO := 176.0
const PAPEL := Color(0.99, 0.95, 0.86)
const TINTA := Color(0.32, 0.2, 0.16)
const HEBRAS := [Color(0.75, 0.25, 0.3), Color(0.93, 0.72, 0.3), Color(0.98, 0.98, 0.95)]

var id_zona := ""
var tres_hebras := false

var _fondo: ColorRect
var _papel: Control
var _puede_cerrar := false
var _cerrando := false


## Muestra el pedazo de `id_zona`, lo guarda en la partida y espera a que lo cierre.
static func mostrar(padre: Node, zona: String) -> void:
	var c := PedazoDeCarta.new()
	c.id_zona = zona
	Estado.agregar_pedazo_de_carta(zona)
	padre.add_child(c)
	await c.cerrada


func _ready() -> void:
	layer = 25
	process_mode = Node.PROCESS_MODE_ALWAYS
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(raiz)

	_fondo = ColorRect.new()
	_fondo.color = Color(0.08, 0.05, 0.04, 0.0)
	_fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.add_child(_fondo)

	_papel = Control.new()
	_papel.size = Vector2(ANCHO, ALTO)
	_papel.pivot_offset = _papel.size / 2.0
	_papel.position = Vector2((480.0 - ANCHO) / 2.0, (270.0 - ALTO) / 2.0)
	_papel.draw.connect(_dibujar_papel)
	raiz.add_child(_papel)

	var caja := VBoxContainer.new()
	caja.position = Vector2(22, 16)
	caja.size = Vector2(ANCHO - 44, ALTO - 32)
	caja.add_theme_constant_override("separation", 6)
	_papel.add_child(caja)

	var numero: int = Estado.datos.pedazos_carta.size()
	var titulo := Ui.etiqueta("Un pedazo de la carta  ·  %d" % maxi(numero, 1), 8, Color(0.6, 0.35, 0.3))
	caja.add_child(titulo)

	var texto := Ui.etiqueta(_texto(), 9, TINTA)
	texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	texto.custom_minimum_size = Vector2(ANCHO - 44, 0)
	texto.size_flags_vertical = Control.SIZE_EXPAND_FILL
	caja.add_child(texto)

	var seguir := Ui.etiqueta("(click para guardarlo)", 7, Color(0.6, 0.45, 0.4))
	seguir.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	caja.add_child(seguir)

	# Entra subiendo y enderezándose un poco, como un papel que te alcanzan.
	_papel.modulate.a = 0.0
	_papel.rotation = deg_to_rad(-7.0)
	_papel.position.y += 40.0
	var tw := create_tween().set_parallel()
	tw.tween_property(_fondo, "color:a", 0.6, 0.5)
	tw.tween_property(_papel, "modulate:a", 1.0, 0.5)
	tw.tween_property(_papel, "rotation", deg_to_rad(-1.5), 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(_papel, "position:y", _papel.position.y - 40.0, 0.7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await tw.finished
	await get_tree().create_timer(0.4).timeout
	_puede_cerrar = true
	if Dialogo.auto_avance:
		await get_tree().create_timer(1.5).timeout
		_cerrar()


func _texto() -> String:
	var clave := "carta/%s" % id_zona
	if not Guion.existe(clave):
		return "[Falta el pedazo de carta de \"%s\" en dialogos/carta.txt]" % id_zona
	return "\n\n".join(Guion.lista(clave))


func _input(event: InputEvent) -> void:
	if not _puede_cerrar:
		return
	var es_click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if es_click or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		_cerrar()


func _cerrar() -> void:
	if _cerrando:
		return
	_cerrando = true
	var tw := create_tween().set_parallel()
	tw.tween_property(_papel, "position:y", _papel.position.y - 30.0, 0.5).set_ease(Tween.EASE_IN)
	tw.tween_property(_papel, "modulate:a", 0.0, 0.5)
	tw.tween_property(_fondo, "color:a", 0.0, 0.6)
	await tw.finished
	cerrada.emit()
	queue_free()


func _dibujar_papel() -> void:
	# Sombra y papel con un borde de abajo "rasgado" (es un pedazo).
	var borde := PackedVector2Array([Vector2(0, 0), Vector2(ANCHO, 0)])
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id_zona)
	var x := ANCHO
	while x > 0:
		borde.append(Vector2(x, ALTO - rng.randf_range(0, 7)))
		x -= rng.randf_range(8, 16)
	borde.append(Vector2(0, ALTO - rng.randf_range(0, 7)))
	var sombra := PackedVector2Array()
	for p in borde:
		sombra.append(p + Vector2(3, 4))
	_papel.draw_colored_polygon(sombra, Color(0, 0, 0, 0.25))
	_papel.draw_colored_polygon(borde, PAPEL)
	_papel.draw_polyline(borde + PackedVector2Array([borde[0]]), Color(0.75, 0.62, 0.5), 1.0)
	# Renglones suaves
	for y in range(34, int(ALTO) - 12, 13):
		_papel.draw_line(Vector2(16, y), Vector2(ANCHO - 16, y), Color(0.6, 0.7, 0.85, 0.18), 1.0)
	# El cordón, cruzando la esquina de arriba a la izquierda, con su moño.
	var desde := Vector2(-10, 44)
	var hasta := Vector2(56, -10)
	var hebras := 3 if tres_hebras else 2
	for h in hebras:
		var puntos := PackedVector2Array()
		for i in 25:
			var t := i / 24.0
			var base := desde.lerp(hasta, t)
			var normal := (hasta - desde).orthogonal().normalized()
			puntos.append(base + normal * sin(t * TAU * 3.0 + h * TAU / hebras) * 2.2)
		_papel.draw_polyline(puntos, HEBRAS[h].darkened(0.25), 2.6)
		_papel.draw_polyline(puntos, HEBRAS[h], 1.6)
	var nudo := desde.lerp(hasta, 0.5)
	_papel.draw_circle(nudo, 3.5, HEBRAS[0].darkened(0.2))
	for lado in [-1.0, 1.0]:
		var lazo := PackedVector2Array([nudo, nudo + Vector2(lado * 10, -6), nudo + Vector2(lado * 11, 3), nudo])
		_papel.draw_colored_polygon(lazo, HEBRAS[0])
		_papel.draw_polyline(lazo, HEBRAS[0].darkened(0.3), 1.0)
	_papel.draw_line(nudo, nudo + Vector2(-5, 14), HEBRAS[1], 1.5)
	_papel.draw_line(nudo, nudo + Vector2(4, 13), HEBRAS[0], 1.5)
