extends Sala
## La cena, parte 4: "amigos". Después de la cena quedaron amigos, y en esa época se mandaban
## canciones por WhatsApp (de Spotify). La pantalla es el celular de Rena, con el chat con Oco:
## él le manda una canción, ella la toca y se juega con el juego de ritmo (`JuegoDeRitmo`); después
## le contesta. Las dos que le mandó él de verdad: "Watch Your Mouth" y "Fishes and Loaves", de
## Josiah Queen. Los mensajes salen de `cena/chat_N`, `cena/respuestas_N` y `cena/post_N`.

signal _cancion_tocada

const CANCIONES := {
	"watch_your_mouth": {"id": "watch_your_mouth", "titulo": "Watch Your Mouth", "artista": "Josiah Queen",
		"bpm": 130.0, "pulsos": 2, "duracion": 60.0, "inicio": 0.0, "semilla": 13},
	"fishes_and_loaves": {"id": "fishes_and_loaves", "titulo": "Fishes and Loaves", "artista": "Josiah Queen",
		"bpm": 72.0, "pulsos": 3, "duracion": 60.0, "inicio": 0.0, "semilla": 21},
}
const PARTES := 2
const VERDE := Color(0.85, 0.97, 0.8)

var resultados := {}                ## id de canción -> lo que devolvió el juego de ritmo

var _lista: VBoxContainer
var _scroll: ScrollContainer
var _escribiendo: Label
var _carta_cancion: Button
var _rapido := false                ## al retomar: los mensajes viejos aparecen sin esperar


func construir() -> void:
	var tel := Ui.panel(Ui.estilo_panel(Color(0.12, 0.12, 0.14), Color(0.05, 0.05, 0.06), 14, 6))
	tel.position = Vector2(146, 4)
	tel.custom_minimum_size = Vector2(188, 262)
	tel.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(tel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 0)
	tel.add_child(caja)
	var arriba := Ui.panel(Ui.estilo_panel(Color(0.2, 0.42, 0.36), Color(0.2, 0.42, 0.36), 4, 4))
	var cab := VBoxContainer.new()
	cab.add_theme_constant_override("separation", 0)
	cab.add_child(Ui.etiqueta(Guion.texto("cena/textos", "chat_contacto"), 9, Color.WHITE))
	_escribiendo = Ui.etiqueta(Guion.texto("cena/textos", "chat_escribiendo"), 7, Color(0.85, 1, 0.9))
	_escribiendo.modulate.a = 0.0
	cab.add_child(_escribiendo)
	arriba.add_child(cab)
	caja.add_child(arriba)
	var fondo := Ui.panel(Ui.estilo_panel(Color(0.93, 0.9, 0.85), Color(0.93, 0.9, 0.85), 0, 4))
	fondo.mouse_filter = Control.MOUSE_FILTER_PASS
	caja.add_child(fondo)
	_scroll = ScrollContainer.new()
	_scroll.custom_minimum_size = Vector2(168, 214)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	fondo.add_child(_scroll)
	_lista = VBoxContainer.new()
	_lista.custom_minimum_size = Vector2(160, 0)
	_lista.add_theme_constant_override("separation", 4)
	_scroll.add_child(_lista)


func al_entrar(_desde: String) -> void:
	zona.rena.visible = false


func despues_de_entrar(_desde: String) -> void:
	zona.bloqueado = true
	zona.hud.set_objetivo("")
	if not zona.flags.get("amigos_intro", false):
		await Guion.correr("cena/amigos_intro", self)
	for i in range(1, PARTES + 1):
		var hecha: bool = zona.flags.get("parte_%d" % i, false)
		_rapido = hecha
		await _mensajes("cena/chat_%d" % i)
		if not hecha:
			zona.hud.set_objetivo(Guion.texto("cena/textos", "objetivo_chat"))
			await _cancion_tocada
			zona.hud.set_objetivo("")
			var id: String = _carta_cancion.get_meta("cancion")
			_carta_cancion.disabled = true
			var r: Dictionary = await JuegoDeRitmo.jugar(self, CANCIONES[id])
			resultados[id] = r
			print("[cena] %s: %d perfectas, %d buenas, %d pifiadas, combo %d" % [id, r.perfectas, r.buenas, r.pifiadas, r.combo])
		var opciones: Array = Guion.lista("cena/respuestas_%d" % i)
		var elegida := 0
		if not hecha and not opciones.is_empty():
			elegida = await Dialogo.elegir(opciones, "", Guion.texto("cena/textos", "chat_que_contestas"))
		if not opciones.is_empty():
			await _mensaje("Rena", opciones[elegida] if not hecha else opciones[0])
		await _mensajes("cena/post_%d" % i)
		zona.flags["parte_%d" % i] = true
		zona.guardar_progreso()
	_rapido = false
	await get_tree().create_timer(1.0).timeout
	await zona.cerrar_zona("cierre")


## Muestra los mensajes de una sección `(lista)`: `Oco | texto`, `Rena | texto`, `fecha | texto`
## o `cancion | id`.
func _mensajes(clave: String) -> void:
	for linea in Guion.lista(clave):
		var p: PackedStringArray = String(linea).split("|", true, 1)
		if p.size() < 2:
			continue
		await _mensaje(p[0].strip_edges(), p[1].strip_edges())


func _mensaje(quien: String, texto: String) -> void:
	if quien == "Oco" and not _rapido:
		_escribiendo.modulate.a = 1.0
		await get_tree().create_timer(0.5 + minf(texto.length() * 0.02, 1.0)).timeout
		_escribiendo.modulate.a = 0.0
	elif not _rapido:
		await get_tree().create_timer(0.35).timeout
	var fila := HBoxContainer.new()
	match quien:
		"fecha":
			fila.alignment = BoxContainer.ALIGNMENT_CENTER
			var f := Ui.panel(Ui.estilo_panel(Color(0.85, 0.9, 0.95), Color(0.85, 0.9, 0.95), 4, 2))
			f.add_child(Ui.etiqueta(texto, 7, Color(0.35, 0.4, 0.45)))
			fila.add_child(f)
		"cancion":
			var c: Dictionary = CANCIONES.get(texto, {})
			var b := Ui.boton("%s\n%s\n%s" % [c.get("titulo", texto), c.get("artista", ""), Guion.texto("cena/textos", "chat_escuchar")], 8, "brillo")
			b.add_theme_stylebox_override("normal", Ui.estilo_panel(Color(0.2, 0.2, 0.22), Color(0.3, 0.75, 0.45), 4, 4))
			b.add_theme_color_override("font_color", Color.WHITE)
			b.set_meta("cancion", texto)
			b.pressed.connect(func() -> void: _cancion_tocada.emit())
			b.disabled = _rapido
			_carta_cancion = b
			fila.add_child(b)
		_:
			var es_rena := quien == "Rena"
			fila.alignment = BoxContainer.ALIGNMENT_END if es_rena else BoxContainer.ALIGNMENT_BEGIN
			var burbuja := Ui.panel(Ui.estilo_panel(VERDE if es_rena else Color.WHITE, Color(0.8, 0.8, 0.78), 5, 3))
			var l := Ui.etiqueta(texto, 8)
			if texto.length() > 24:
				l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				l.custom_minimum_size.x = 118
			burbuja.add_child(l)
			fila.add_child(burbuja)
	_lista.add_child(fila)
	if not _rapido:
		Sonido.efecto("pop", -4.0, 1.2 if quien == "Rena" else 0.9)
	await get_tree().process_frame
	await get_tree().process_frame
	_scroll.scroll_vertical = int(_scroll.get_v_scroll_bar().max_value)


func _draw() -> void:
	# El cuarto de Rena, de noche (lo que se ve alrededor del celular).
	draw_rect(Rect2(0, 0, 480, 270), Color(0.16, 0.13, 0.22))
	draw_rect(Rect2(20, 30, 90, 70), Color(0.1, 0.12, 0.25))
	draw_circle(Vector2(84, 50), 8, Color(0.95, 0.93, 0.8))
	draw_rect(Rect2(360, 190, 120, 80), Color(0.3, 0.25, 0.38))


# --- Bot de prueba ---------------------------------------------------------------------------

func bot() -> void:
	for i in range(1, PARTES + 1):
		while not (zona.hud._objetivo.text != "" and _carta_cancion != null and not _carta_cancion.disabled):
			await get_tree().process_frame
		await zona.bot_esperar(0.3)
		await zona.bot_foto("c%02d_chat" % (8 + i))
		_cancion_tocada.emit()
		await zona.bot_esperar(2.0)
		await zona.bot_foto("c%02d_ritmo" % (8 + i))
		while not zona.flags.get("parte_%d" % i, false):
			await get_tree().process_frame
