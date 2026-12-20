extends Sala
## El mástil, después de la misa (lo real, Oco 19/12 y 20/12): Oco estaba sentado solo en el mástil,
## re bajón. Rena se acercó y le preguntó "¿Estás bien?", nada más. Él no supo qué responderle. Ella se
## sentó al lado y se quedaron como abrazados. Después se levantaron y fueron para adentro a seguir
## ayudando. En el juego, Jesús está sentado al lado de ellos (ellos no lo ven).
##
## El juego da vuelta la mecánica de "La silla": todo el día fue encontrar las palabras, y acá no hay.
##   1. Rena le pregunta "¿Estás bien?". Aparecen opciones de qué decir y se borran solas, una por una,
##      hasta que sólo queda "Sentarse al lado".
##   2. Mantener apretado (click o Espacio) para quedarse: se quedan como abrazados, el cielo se va
##      llenando de estrellas y aparece Jesús, sentado al lado. Si se suelta, no pasa nada malo: sólo se
##      frena; se puede volver a apretar.
##   3. Tincho (el cura) los llama desde el colegio para poner las sillas del rosario. Se sueltan, se
##      miran, "bueno, vamos", y se van caminando. Jesús los mira irse, con mucho amor, y se queda ahí
##      sentado. Ahí termina el nivel (Oco, 20/12): sin cierre del narrador.
## Arte: mastil_noche.png (de espaldas, el cielo arriba), los dos abrazados y Jesús (arte/personajes;
## jesus_sentado_mira.png es Jesús de espaldas con la cabeza girada, mirándolos irse).

const ARTE := "res://arte/escenarios/chaco/"
const SEGUNDOS_PARA_QUEDARSE := 14.0
const ESTRELLAS := 150
const OPCIONES := ["mastil_op_1", "mastil_op_2", "mastil_op_3", "mastil_op_4"]

var plano := {"limites": [20, 222, 440, 40], "cielo": [0, 0, 480, 120],
	"marcas": {"entrada": [60, 255], "asiento_oco": [244, 214], "asiento_rena": [226, 214],
		"asiento_jesus": [272, 214], "abrazados": [236, 214], "parada_rena": [232, 236]}}
var estado := "llegada"                  ## llegada, hablar, sentada, quedarse, fin
var quedarse := 0.0                      ## 0..1
var apretando := false
var _fondo: Texture2D = null
var _abrazados: Sprite2D
var _jesus: Personaje
var _estrellas: Array = []               ## {p, brillo, fase, cuando (0..1)}
var _t := 0.0
var _oscuro := 0.0
var _jesus_alfa := 0.0
var _brillo_jesus := 1.0                 ## la luz de Jesús se entibia cuando los mira irse
var _pista: Label
var _tinte := Color.WHITE                ## los sprites son de día: de noche se tiñen (lo dice el arte)


func construir() -> void:
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
		if datos is Dictionary and datos.has("mastil"):
			for k in datos.mastil:
				plano[k] = datos.mastil[k]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	if ResourceLoader.exists(ARTE + "mastil_noche.png"):
		_fondo = load(ARTE + "mastil_noche.png")
	for nombre in plano.get("capas", {}):
		var ruta: String = ARTE + "capas/" + nombre + ".png"
		if ResourceLoader.exists(ruta):
			var c: Dictionary = plano.capas[nombre]
			var s := Sprite2D.new()
			s.texture = load(ruta)
			s.centered = false
			s.position = Vector2(c.esquina[0], float(c.orden_y))
			s.offset = Vector2(0, c.esquina[1] - float(c.orden_y))
			mundo.add_child(s)
	# Las estrellas: posiciones fijas (siempre el mismo cielo), cada una aparece en su momento.
	var rng := RandomNumberGenerator.new()
	rng.seed = 1301
	# El palo del mástil parte el cielo en dos: un pedazo a cada lado (si el arte lo dice).
	var cielos: Array = [plano.cielo]
	if plano.has("cielo_izquierda"):
		cielos.append(plano.cielo_izquierda)
	var luna := Vector2(plano.luna[0], plano.luna[1]) if plano.has("luna") else Vector2(-100, -100)
	var i := 0
	while _estrellas.size() < ESTRELLAS and i < ESTRELLAS * 4:
		i += 1
		var cielo: Array = cielos[rng.randi() % cielos.size()]
		# Más estrellas arriba, menos cerca del horizonte.
		var p := Vector2(rng.randf_range(cielo[0], cielo[2]), lerpf(cielo[1], cielo[3], pow(rng.randf(), 1.6)))
		if p.distance_to(luna) < 12.0:
			continue
		_estrellas.append({"p": p, "brillo": rng.randf_range(0.4, 1.0), "fase": rng.randf() * TAU,
			"cuando": rng.randf() * 0.95, "grande": rng.randf() < 0.12})
	# Los dos abrazados (un sprite propio) y Jesús.
	_abrazados = Sprite2D.new()
	var ruta_abz := "res://arte/personajes/abrazados/mastil_abrazados.png"
	if ResourceLoader.exists(ruta_abz):
		_abrazados.texture = load(ruta_abz)
		_abrazados.hframes = maxi(1, _abrazados.texture.get_width() / 48)
		_abrazados.centered = false
		_abrazados.offset = Vector2(-24, -48)
	_abrazados.position = marcas.abrazados
	_abrazados.visible = false
	mundo.add_child(_abrazados)
	_jesus = personaje(marcas.asiento_jesus, Vector2(12, 23), Color(0.92, 0.88, 0.78), "")
	_jesus.aspecto = "jesus" if Personaje.hoja("jesus", "sentado", "espaldas") != null else ""
	_jesus.pose = "sentado_espaldas"
	_jesus.modulate.a = 0.0
	_jesus.clickeable = false


func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	zona.rena.velocidad = 80.0
	zona.oco.clickeable = true                # (antes de mudarlo, así entra en los clickeables de la sala)
	zona.oco.al_click = _acercarse
	zona.mover_a_sala(zona.oco, self)
	zona.oco.visible = true
	zona.oco.seguir_a = null
	zona.oco.frenar()                          # venía caminando desde la misa
	zona.oco.position = marcas.asiento_oco
	zona.oco.objetivo = marcas.asiento_oco
	zona.oco.pose = "sentado_espaldas"
	zona.duna.visible = false                 # el perro se quedó en la galería
	if plano.has("tinte_sprites"):
		_tinte = Color(plano.tinte_sprites)
	for p in [zona.rena, zona.oco, _abrazados]:
		p.modulate = _tinte
	zona.hud.con_olfato = false
	Sonido.atenuar_musica(true, 1.0)


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	await Guion.correr("chaco_2/mastil_llegada", self)
	estado = "hablar"
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("chaco_2/textos", "objetivo_mastil") if estado == "hablar" else ""


func objetivo_olfato() -> Variant:
	return null


# --- Acercarse ---------------------------------------------------------------------------------

func _acercarse() -> void:
	if estado != "hablar" or zona.bloqueado:
		return
	estado = "sentada"
	zona.bloqueado = true
	zona.hud.set_objetivo("")
	zona.oco.clickeable = false
	zona.rena.ir_a(marcas.parada_rena)
	await zona.rena.llego
	zona.rena.direccion = "arriba"
	zona.rena.de_espaldas = true
	await Guion.correr("chaco_2/mastil_estas_bien", self)
	await _opciones_que_se_borran()
	zona.rena.de_espaldas = false
	# Se sienta al lado.
	zona.rena.position = marcas.asiento_rena
	zona.rena.pose = "sentada_espaldas"
	await get_tree().create_timer(1.6).timeout
	_empezar_a_quedarse()


## Las opciones de qué decir aparecen y se van borrando solas, letra por letra, hasta que sólo queda
## "Sentarse al lado". Tocar una que se está borrando no la elige: se borra más rápido.
func _opciones_que_se_borran() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 12
	add_child(capa)
	var panel := Ui.panel(Ui.estilo_papel(false, 10))
	panel.custom_minimum_size = Vector2(300, 0)
	panel.position = Vector2(90, 168)
	capa.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 3)
	panel.add_child(caja)
	var botones: Array = []
	for k in OPCIONES:
		var b := Ui.boton(Guion.texto("chaco_2/textos", k), 9)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.set_meta("rapido", false)
		b.pressed.connect(func() -> void: b.set_meta("rapido", true))
		caja.add_child(b)
		botones.append(b)
	await get_tree().create_timer(1.6).timeout
	for b in botones:
		var t: String = b.text
		while t.length() > 0 and is_inside_tree():
			t = t.left(-1)
			b.text = t
			await get_tree().create_timer(0.02 if b.get_meta("rapido") else 0.07).timeout
		b.disabled = true
		var tw: Tween = b.create_tween()
		tw.tween_property(b, "custom_minimum_size:y", 0.0, 0.2)
		await tw.finished
		b.visible = false
		await get_tree().create_timer(0.5).timeout
	# Lo único que queda.
	var sentarse := Ui.boton(Guion.texto("chaco_2/textos", "mastil_sentarse"), 10)
	Ui.tono_boton(sentarse, "rosa")
	sentarse.modulate.a = 0.0
	caja.add_child(sentarse)
	var tw2 := sentarse.create_tween()
	tw2.tween_property(sentarse, "modulate:a", 1.0, 1.0)
	if zona.es_bot:
		await zona.bot_foto("c2_06_mastil_opciones")
		await get_tree().create_timer(1.0).timeout
	else:
		await sentarse.pressed
	capa.queue_free()


# --- Quedarse ----------------------------------------------------------------------------------

func _empezar_a_quedarse() -> void:
	estado = "quedarse"
	_pista = Ui.etiqueta(Guion.texto("chaco_2/textos", "mastil_pista"), 9, Color(1, 0.96, 0.88))
	_pista.add_theme_color_override("font_outline_color", Color(0.15, 0.1, 0.2))
	_pista.add_theme_constant_override("outline_size", 3)
	var capa := CanvasLayer.new()
	capa.layer = 9
	add_child(capa)
	capa.add_child(_pista)
	_pista.position = Vector2(240 - _pista.get_minimum_size().x / 2.0, 250)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()
	if estado != "quedarse":
		return
	apretando = zona.es_bot or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) or Input.is_action_pressed("accion")
	if is_instance_valid(_pista):
		_pista.modulate.a = move_toward(_pista.modulate.a, 0.25 if apretando else 1.0, delta * 2.0)
	if not apretando:
		return
	quedarse = minf(1.0, quedarse + delta / SEGUNDOS_PARA_QUEDARSE)
	_oscuro = quedarse
	# Al ratito de apretar, se quedan como abrazados (y ya se quedan así).
	if quedarse > 0.08 and not _abrazados.visible and _abrazados.texture != null:
		_abrazados.visible = true
		zona.rena.visible = false
		zona.oco.visible = false
	if quedarse > 0.3:
		_jesus_alfa = minf(1.0, _jesus_alfa + delta / 4.0)
		var luz := _tinte.lerp(Color.WHITE, 0.35)   # Jesús, apenas más iluminado
		_jesus.modulate = Color(luz.r, luz.g, luz.b, _jesus_alfa)
	if _abrazados.visible and _abrazados.hframes > 1:
		_abrazados.frame = 1 if fmod(_t, 3.4) > 1.7 else 0
	if quedarse >= 1.0:
		estado = "fin"
		if is_instance_valid(_pista):
			_pista.queue_free()
		_terminar()


func _terminar() -> void:
	await get_tree().create_timer(2.5).timeout
	await _sacar_foto()
	if zona.es_bot:
		await zona.bot_foto("c2_07_mastil_estrellas")
	# Tincho los llama desde el colegio; se miran, "bueno, vamos", y se van. Jesús se queda (Oco, 20/12).
	await Guion.correr("chaco_2/mastil_tincho", self)
	await _se_van()
	await get_tree().create_timer(1.5).timeout
	if zona.es_bot:
		await zona.bot_foto("c2_08_jesus")
	await get_tree().create_timer(1.5).timeout
	await zona.fundir(1.0, 2.5)
	zona.cerrar_zona("cierre")


## `[se_separan]`: se sueltan y se paran al lado del cantero, mirándose.
func se_separan() -> void:
	_abrazados.visible = false
	for p in [zona.rena, zona.oco]:
		p.visible = true
		p.pose = ""
		p.de_espaldas = false
		p.direccion = "derecha"
	zona.rena.position = marcas.asiento_rena + Vector2(-6, 18)
	zona.oco.position = marcas.asiento_oco + Vector2(6, 18)
	zona.rena.mirando = 1.0
	zona.oco.mirando = -1.0
	zona.rena.queue_redraw()
	zona.oco.queue_redraw()
	await get_tree().create_timer(1.0).timeout
	if zona.es_bot:
		await zona.bot_foto("c2_07b_se_miran")


## Se van caminando para el colegio, por la izquierda. Jesús se da vuelta y los mira irse.
func _se_van() -> void:
	var afuera := Vector2(-30, marcas.entrada.y - 8)
	for p in [zona.rena, zona.oco]:
		p.limites = Rect2(-60, limites.position.y, 600, limites.size.y)
		p.velocidad = 55.0
	zona.rena.ir_a(afuera)
	await get_tree().create_timer(0.35).timeout
	zona.oco.ir_a(afuera + Vector2(14, -4))
	await get_tree().create_timer(1.0).timeout
	if zona.es_bot:
		await zona.bot_foto("c2_07c_se_van")
	if Personaje.hoja("jesus", "sentado", "mira") != null:
		_jesus.pose = "sentado_mira"
	var tw: Tween = create_tween()
	tw.tween_property(self, "_brillo_jesus", 1.8, 2.5).set_trans(Tween.TRANS_SINE)
	while is_inside_tree() and (zona.rena.moviendose or zona.oco.moviendose):
		await get_tree().process_frame
	zona.rena.visible = false
	zona.oco.visible = false


## La foto de la pared: los dos abrazados, Jesús al lado y el cielo con estrellas.
func _sacar_foto() -> void:
	if DisplayServer.get_name() == "headless":
		return
	zona.hud.visible = false
	Pausa.visible = false
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	zona.hud.visible = true
	Pausa.visible = true
	if img == null or img.is_empty():
		return
	var k := img.get_width() / 480.0
	var centro: Vector2 = marcas.abrazados + Vector2(10, -70)
	var esquina := Vector2(clampf(centro.x - 128, 0, 480 - 256), clampf(centro.y - 72, 0, 270 - 144))
	img = img.get_region(Rect2i(Vector2i(esquina * k), Vector2i(Vector2(256, 144) * k)))
	DirAccess.make_dir_recursive_absolute(Estado.ruta_foto("chaco_2").get_base_dir())
	img.save_png(Estado.ruta_foto("chaco_2"))


# --- Dibujo ------------------------------------------------------------------------------------

func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
	else:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.12, 0.13, 0.3))
		draw_rect(Rect2(0, 120, 480, 60), Color(0.3, 0.22, 0.3))
		draw_rect(Rect2(0, 180, 480, 90), Color(0.35, 0.28, 0.25))
		draw_rect(Rect2(150, 200, 180, 20), Color(0.85, 0.85, 0.8))
		draw_rect(Rect2(244, 0, 3, 210), Color(0.6, 0.6, 0.65))
	# La noche se termina de cerrar mientras se quedan.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.03, 0.12, 0.22 * _oscuro))
	# Las estrellas: cada una aparece cuando `quedarse` pasa su momento, y titila.
	for e in _estrellas:
		var a := clampf((quedarse - e.cuando) * 8.0, 0.0, 1.0)
		if a <= 0.0:
			continue
		var b: float = e.brillo * (0.75 + 0.25 * sin(_t * 1.6 + e.fase)) * a
		var p: Vector2 = e.p.round()
		draw_rect(Rect2(p, Vector2.ONE), Color(1, 0.97, 0.88, b))
		if e.grande:
			draw_rect(Rect2(p + Vector2(-1, 0), Vector2(3, 1)), Color(1, 0.97, 0.88, b * 0.5))
			draw_rect(Rect2(p + Vector2(0, -1), Vector2(1, 3)), Color(1, 0.97, 0.88, b * 0.5))
	# Una luz muy suave donde está Jesús.
	if _jesus_alfa > 0.0:
		var pj: Vector2 = marcas.asiento_jesus + Vector2(0, -22)
		for r in [30.0, 20.0, 12.0]:
			draw_circle(pj, r, Color(1, 0.92, 0.7, 0.035 * _jesus_alfa * _brillo_jesus))


# --- Bot ---------------------------------------------------------------------------------------

func bot() -> void:
	var z = zona
	while estado == "llegada" and is_inside_tree():
		await get_tree().process_frame
	await z.bot_esperar_libre()
	await z.bot_foto("c2_06_mastil")
	z.click_en(marcas.asiento_oco + Vector2(0, -12))
	while estado != "fin" and is_inside_tree():
		await get_tree().process_frame
	while not z.flags.get("carta_abierta", false) and is_inside_tree():
		await get_tree().process_frame
