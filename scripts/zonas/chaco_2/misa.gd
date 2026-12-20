extends "res://scripts/zonas/chaco_2/sala_colegio.gd"
## La misa, en el patio del colegio, a la tardecita (lo real, Oco 20/12: todavía no era de noche, pero
## ya oscurecía). El juego "hace silencio": no hay objetivo más que sentarse; la música baja, aparece un
## versículo y se puede rezar. Oco está sentado atrás de todo, solo. Al terminar, él se va a sentar al
## mástil (`mastil.gd`).
## Arte: las filas de sillas con la gente sentada de espaldas y el altar son capas (posiciones.json,
## clave "misa"); la tardecita es un CanvasModulate y las luces (focos, velas) son PointLight2D.

const ATARDECER := Color(0.78, 0.64, 0.7)
const ANOCHECER := Color(0.5, 0.45, 0.62)

var sentada := false
var _tarde: CanvasModulate
var _silla: Bloque
var _padre: Personaje
var _versiculo: PanelContainer


func construir() -> void:
	cargar_colegio("misa")
	if not marcas.has("silla_rena"):
		marcas.merge({"silla_rena": Vector2(232, 196), "silla_oco": Vector2(420, 246), "padre": Vector2(240, 140),
			"altar": Vector2(240, 150)})
	_tarde = CanvasModulate.new()
	_tarde.color = ATARDECER
	add_child(_tarde)
	var textura_luz := GradientTexture2D.new()
	textura_luz.fill = GradientTexture2D.FILL_RADIAL
	textura_luz.fill_from = Vector2(0.5, 0.5)
	textura_luz.fill_to = Vector2(0.5, 0.0)
	textura_luz.width = 64
	textura_luz.height = 64
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	textura_luz.gradient = g
	for l in extra.get("luces", []):
		var luz := PointLight2D.new()
		luz.texture = textura_luz
		luz.position = Vector2(l[0], l[1])
		luz.texture_scale = float(l[2]) / 32.0
		luz.color = Color(l[3]) if l.size() > 3 else Color(1, 0.8, 0.5)
		luz.energy = 0.7
		add_child(luz)
	_silla = bloque(marcas.silla_rena, Vector2(14, 12), Color(0, 0, 0, 0), "", Guion.texto("chaco_2/textos", "misa_silla"), _sentarse)
	_silla.punto_llegada_relativo = Vector2(0, 0)
	_padre = personaje(marcas.padre, Vector2(12, 22), Color(0.95, 0.95, 0.95), Guion.texto("chaco_2/textos", "padre"))
	_padre.aspecto = "gente/padre" if Personaje.hoja("gente/padre", "quieto", "abajo") != null else ""
	_padre.mirando = 0.0
	_padre.direccion = "abajo"


func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	zona.rena.velocidad = 110.0
	zona.mover_a_sala(zona.oco, self)
	zona.oco.visible = true
	zona.oco.seguir_a = null
	zona.oco.frenar()
	zona.oco.position = marcas.silla_oco
	zona.oco.objetivo = marcas.silla_oco
	zona.oco.pose = "sentado_espaldas"
	zona.oco.clickeable = false
	# El perro desconocido se echa debajo del árbol, lejos de la misa.
	zona.mover_a_sala(zona.duna, self)
	zona.duna.seguir_a = null
	zona.duna.position = Vector2(440, 250)
	zona.rena.position = punto_entrada("")
	_tarde.color = ATARDECER
	zona.hud.con_olfato = false               # el juego hace silencio
	Sonido.atenuar_musica(true, 2.0)


func punto_entrada(_desde: String) -> Vector2:
	return marcas.get("entrada", Vector2(20, 230))


func despues_de_entrar(_desde: String) -> void:
	await Guion.correr("chaco_2/misa_llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return "" if sentada else Guion.texto("chaco_2/textos", "objetivo_misa")


func objetivo_olfato() -> Variant:
	return null if sentada else marcas.silla_rena


func _sentarse() -> void:
	if sentada or zona.bloqueado:
		return
	sentada = true
	zona.bloqueado = true
	zona.hud.set_objetivo("")
	zona.rena.position = marcas.silla_rena
	zona.rena.pose = "sentada_espaldas"
	await get_tree().create_timer(0.6).timeout
	var tw := create_tween()
	tw.tween_property(_tarde, "color", ANOCHECER, 14.0)
	await Guion.correr("chaco_2/misa_empieza", self)
	await _mostrar_versiculo()
	await Guion.correr("chaco_2/misa_rezar", self)
	await Guion.correr("chaco_2/misa_oco", self)
	await Guion.correr("chaco_2/misa_fin", self)
	await zona.cambiar_sala("mastil", "misa")


## El versículo: un papelito en el medio, en silencio, unos segundos.
func _mostrar_versiculo() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 9
	add_child(capa)
	_versiculo = Ui.panel(Ui.estilo_papel(true, 12))
	_versiculo.custom_minimum_size = Vector2(300, 0)
	var caja := VBoxContainer.new()
	_versiculo.add_child(caja)
	var t := Ui.etiqueta(Guion.texto("chaco_2/textos", "versiculo"), 11)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.custom_minimum_size = Vector2(276, 0)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(t)
	var cita := Ui.etiqueta(Guion.texto("chaco_2/textos", "versiculo_cita"), 9)
	cita.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	caja.add_child(cita)
	capa.add_child(_versiculo)
	_versiculo.position = Vector2(90, 60)
	_versiculo.modulate.a = 0.0
	var tw := _versiculo.create_tween()
	tw.tween_property(_versiculo, "modulate:a", 1.0, 1.2)
	await tw.finished
	await get_tree().create_timer(4.5 if not zona.es_bot else 0.8).timeout
	if zona.es_bot:
		await zona.bot_foto("c2_05_misa")
	var tw2 := _versiculo.create_tween()
	tw2.tween_property(_versiculo, "modulate:a", 0.0, 1.2)
	await tw2.finished
	capa.queue_free()


## `[oco_al_mastil]`: Oco se levanta y se va solo para el lado del mástil.
func oco_al_mastil() -> void:
	zona.oco.velocidad = 70.0
	zona.oco.ir_a(marcas.mastil + Vector2(10, 8))
	await get_tree().create_timer(2.0).timeout


func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("c2_04_misa_llegada")
	z.click_en(marcas.silla_rena + Vector2(0, -4))
	while not sentada and is_inside_tree():
		await get_tree().process_frame
