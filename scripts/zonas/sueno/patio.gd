extends Sala
## El sueño: el patio de la casa de Susana, lleno de jazmines. Ella los está regando. Le pide a la Rena
## de esa época el jazmín sin pétalos, lo riega y vuelve a florecer; la abraza: "Todo va a estar bien,
## Renatita". Es pura escena: `sueno/patio`. Acciones: [dar_jazmin], [regar], [devolver_jazmin],
## [abrazo], [foto], [despertar].

# El arte (Fable): el patio lleno de jazmines; glicina, limonero y macetas del frente como capas.
const A := "res://arte/escenarios/sueno/"
const FONDO := preload(A + "patio_fondo.png")
const PETALO := preload(A + "petalo_cae.png")
const LUCECITA := preload(A + "lucecita.png")
const MARIPOSA := preload(A + "mariposa.png")

var susana: Personaje
var rena_pasado: Personaje
var jazmin_roto: Jazmin
var _regadera: Node2D
var _t := 0.0
var _luces: Array = []
var _petalos: Array = []


func construir() -> void:
	limites = Rect2(24, 136, 432, 112)
	susana = personaje(Vector2(330, 168), Vector2(12, 21), Color(0.78, 0.7, 0.88), "Susana")
	susana.mirando = 1.0
	rena_pasado = personaje(Vector2(40, 200), Vector2(12, 22), preload("res://scripts/zonas/sueno/sueno.gd").COLOR_RENA_PASADO,
		"Rena de antes")
	rena_pasado.aspecto = "rena_grupo"   # la de esa época, con otra ropa, para no confundirla con la jugadora
	rena_pasado.distancia_seguir = 24.0
	jazmin_roto = Jazmin.new()
	jazmin_roto.con_florero = false
	jazmin_roto.scale = Vector2(0.45, 0.45)
	jazmin_roto.position = Vector2(7, -8)
	jazmin_roto.petalos = 0.0
	jazmin_roto.abierto = 0.1
	jazmin_roto.objetivo = 0.1
	rena_pasado.add_child(jazmin_roto)
	_regadera = Node2D.new()
	_regadera.position = Vector2(10, -10)
	_regadera.draw.connect(func() -> void:
		_regadera.draw_rect(Rect2(-4, -3, 8, 7), Color(0.55, 0.7, 0.75))
		_regadera.draw_line(Vector2(4, -1), Vector2(10, -5), Color(0.55, 0.7, 0.75), 1.5))
	susana.add_child(_regadera)
	for i in 16:
		_luces.append(Vector2(randf_range(0, 480), randf_range(0, 270)))
	for i in 14:
		_petalos.append(Vector2(randf_range(0, 480), randf_range(0, 270)))
	_capa("patio_glicina.png", Vector2(0, 23), 80.0)
	_capa("patio_limonero.png", Vector2(404, 183), 262.0)
	_capa("macetas_susana.png", Vector2(340, 129), 173.0)
	_capa("patio_frente.png", Vector2(16, 237), 290.0)
	marcas = {"susana": Vector2(312, 176), "centro": Vector2(240, 190), "entrada": Vector2(40, 190)}


func al_entrar(_desde: String) -> void:
	zona.hud.con_olfato = false
	zona.rena.visible = true
	zona.mover_a_sala(zona.duna, self)
	zona.duna.visible = true
	zona.duna.position = Vector2(20, 214)
	zona.duna.seguir_a = zona.rena
	rena_pasado.position = Vector2(26, 178)
	rena_pasado.seguir_a = zona.rena


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(50, 196)


func despues_de_entrar(_desde: String) -> void:
	zona.hud.set_objetivo("")
	await Guion.correr("sueno/patio", self)


func _process(delta: float) -> void:
	_t += delta
	for i in _luces.size():
		_luces[i] += Vector2(sin(_t * 0.6 + i) * 4.0, -5.0) * delta
		if _luces[i].y < -4:
			_luces[i] = Vector2(randf_range(0, 480), 274)
	for i in _petalos.size():
		_petalos[i] += Vector2(8.0 + sin(_t * 0.8 + i) * 5.0, 12.0) * delta
		if _petalos[i].y > 274 or _petalos[i].x > 484:
			_petalos[i] = Vector2(randf_range(-40, 440), -6)
	if susana.has_meta("regando"):
		_regadera.rotation = sin(_t * 3.0) * 0.3
	queue_redraw()


## Una capa del fondo, ordenada por Y con los personajes.
func _capa(archivo: String, esquina: Vector2, orden_y: float) -> void:
	var sp := Sprite2D.new()
	sp.texture = load(A + archivo)
	sp.centered = false
	sp.position = Vector2(esquina.x, orden_y)
	sp.offset = Vector2(0, esquina.y - orden_y)
	mundo.add_child(sp)


## `[dar_jazmin]`: Rena le da a Susana el jazmín sin pétalos.
func dar_jazmin() -> void:
	jazmin_roto.reparent(self)
	var tw := jazmin_roto.create_tween().set_parallel()
	tw.tween_property(jazmin_roto, "position", susana.position + Vector2(-12, -14), 0.6)
	tw.tween_property(jazmin_roto, "scale", Vector2(0.9, 0.9), 0.6)
	await tw.finished


## `[regar]`: Susana lo riega y vuelve a florecer.
func regar() -> void:
	susana.set_meta("regando", true)
	Sonido.efecto("shh", -6.0, 1.4)
	for i in 10:
		var gota := Polygon2D.new()
		gota.polygon = PackedVector2Array([Vector2(0, -2), Vector2(1.2, 0), Vector2(0, 2), Vector2(-1.2, 0)])
		gota.color = Color(0.55, 0.75, 1.0, 0.9)
		gota.position = susana.position + Vector2(-2 + randf_range(-3, 3), -22)
		add_child(gota)
		var tw := gota.create_tween()
		tw.tween_property(gota, "position", jazmin_roto.position + Vector2(randf_range(-6, 6), -16), 0.5)
		tw.tween_callback(gota.queue_free)
		await get_tree().create_timer(0.12).timeout
	susana.remove_meta("regando")
	Sonido.efecto("brillo")
	await jazmin_roto.rebrotar(2.8)
	Efectos.confeti(self, jazmin_roto.position + Vector2(0, -20))


## `[devolver_jazmin]`: se lo devuelve, sano.
func devolver_jazmin() -> void:
	var tw := jazmin_roto.create_tween().set_parallel()
	tw.tween_property(jazmin_roto, "position", rena_pasado.position + Vector2(7, -8), 0.5)
	tw.tween_property(jazmin_roto, "scale", Vector2(0.45, 0.45), 0.5)
	await tw.finished
	jazmin_roto.reparent(rena_pasado)
	jazmin_roto.position = Vector2(7, -8)


## `[abrazo]`: el abrazo enorme.
func abrazo() -> void:
	rena_pasado.seguir_a = null
	var medio := (susana.position + rena_pasado.position) / 2.0
	susana.ir_a(medio + Vector2(6, 0))
	rena_pasado.ir_a(medio + Vector2(-6, 0))
	await get_tree().create_timer(0.6).timeout
	susana.mirando = -1.0
	rena_pasado.mirando = 1.0
	susana.queue_redraw()
	rena_pasado.queue_redraw()
	Sonido.efecto("duna", -4.0, 0.8)
	for i in 3:
		Efectos.texto_flotante(self, medio + Vector2(randf_range(-10, 10), -30), "<3", Color(1, 0.55, 0.65))
		await get_tree().create_timer(0.35).timeout


## `[foto]`: la foto de la pared del cuarto: el abrazo, entre los jazmines.
func foto() -> void:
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
	var c := (susana.position + rena_pasado.position) / 2.0
	var r := Rect2(clampf(c.x - 128, 0, 224), clampf(c.y - 100, 0, 126), 256, 144)
	img = img.get_region(Rect2i(Vector2i(r.position * k), Vector2i(r.size * k)))
	DirAccess.make_dir_recursive_absolute(Estado.ruta_foto("sueno").get_base_dir())
	img.save_png(Estado.ruta_foto("sueno"))


## `[despertar]`: todo se pone blanco y termina el sueño.
func despertar() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 14
	add_child(capa)
	var blanco := ColorRect.new()
	blanco.color = Color(1, 0.98, 0.94, 0)
	blanco.set_anchors_preset(Control.PRESET_FULL_RECT)
	blanco.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(blanco)
	var tw := blanco.create_tween()
	tw.tween_property(blanco, "color:a", 1.0, 2.0)
	await tw.finished
	await zona.cerrar_zona("cierre")


func _draw() -> void:
	draw_texture(FONDO, Vector2.ZERO)
	# Mariposas cerca de las macetas, pétalos que caen y lucecitas (es un sueño).
	for k in 2:
		var m := Vector2(372 + sin(_t * 0.9 + k * 2.0) * 26.0, 120 + cos(_t * 1.3 + k) * 10.0 - k * 14.0)
		draw_texture_rect_region(MARIPOSA, Rect2(m.round(), Vector2(7, 6)), Rect2((int(_t * 8.0) + k) % 4 * 7, 0, 7, 6))
	for i in _petalos.size():
		var p: Vector2 = _petalos[i]
		draw_texture_rect_region(PETALO, Rect2(p.round(), Vector2(5, 5)), Rect2((int(_t * 5.0) + i) % 4 * 5, 0, 5, 5))
	for i in _luces.size():
		var l: Vector2 = _luces[i]
		draw_texture_rect_region(LUCECITA, Rect2(l.round(), Vector2(5, 5)), Rect2((int(_t * 3.0) + i) % 3 * 5, 0, 5, 5))


func bot() -> void:
	await zona.bot_esperar(2.0)
	await zona.bot_foto("s07_patio")
	while not zona.flags.get("cerrando", false):
		if jazmin_roto.petalos >= 5.0 and not has_meta("foto_bot"):
			set_meta("foto_bot", true)
			await zona.bot_foto("s08_jazmin_sano")
		await get_tree().process_frame
