extends Sala
## La cocina del colegio: Rena, Oco y Santi cocinan bifes con papitas para todo el grupo (lo real: ese
## día cocinaron ellos tres; en el juego es después de misionar, así un día representa la misión).
##
## Un "Overcooked" sin perder. Rena lleva una cosa por vez:
##   bolsa de papas → Oco (corta en la mesa del medio) → el bol → la olla (fríe; sacarlas doradas)
##   heladera → la plancha (dos bifes; darlos vuelta y sacarlos a tiempo) → la mesada de los platos.
## Un plato = un bife + una porción de papitas. Santi los lleva al comedor. Lo pasado se sirve igual
## ("así me gustan"): no se pierde nunca.
## Textos: `chaco/cocina_*` y `chaco/textos`.

const ARTE := "res://arte/escenarios/chaco/"
const COMIDA := ARTE + "comida/"
const META := 6                          ## platos (el grupo es más grande, pero alcanza para el juego)
const SEG_CORTAR := 5.0                  ## lo que tarda Oco en pelar y cortar una tanda
const SEG_FREIR := 8.0                   ## de cruda a dorada
const SEG_LADO := 6.0                    ## cada lado del bife
const LISTO := 1.0                       ## desde acá se puede sacar / dar vuelta
const PASADO := 1.55                     ## desde acá, quemadito
const PORCIONES_POR_TANDA := 2
const TANDAS := 3

var en_mano := ""                        ## "", papas, papitas, fritas, quemadas, bife, bife_listo, bife_quemado
var bol := 0                             ## tandas de papitas crudas cortadas, esperando
var tandas_pedidas := 0                  ## papas que ya le llevaste a Oco
var oco_cortando := 0.0                  ## segundos que le faltan (0 = libre)
var olla := {"p": -1.0}                  ## p < 0: vacía
var plancha := [{"p": -1.0, "lado": 0}, {"p": -1.0, "lado": 0}]
var bifes_sacados := 0                   ## bifes que salieron de la heladera
var porciones := 0                       ## papitas fritas en la mesada
var bifes := 0                           ## bifes cocidos en la mesada
var platos := 0
var quemados := 0
var _platos_en_mesada := 0               ## los que Santi todavía no se llevó
var _santi_yendo := false
var _posando := false                    ## la foto de la pared: los seis platos en fila en la mesada
var _charlas := {}
var _t := 0.0
var _mano: Node2D
var _b := {}                             ## estación -> Bloque
var _texturas := {}
var _fondo: Texture2D = null
var _encima: Node2D                      ## lo que va arriba de la mesa (el bol, la papa) y el plato de Santi


func construir() -> void:
	limites = Rect2(16, 150, 448, 100)
	if ResourceLoader.exists(ARTE + "cocina.png"):
		_fondo = load(ARTE + "cocina.png")
	var ruta_json := ARTE + "posiciones.json"
	if FileAccess.file_exists(ruta_json):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta_json))
		if datos is Dictionary and datos.has("cocina"):
			var capas: Dictionary = datos.cocina.get("capas", {})
			for nombre in capas:
				var ruta: String = ARTE + "capas/" + nombre + ".png"
				if ResourceLoader.exists(ruta):
					var c: Dictionary = capas[nombre]
					var s := Sprite2D.new()
					s.texture = load(ruta)
					s.centered = false
					s.position = Vector2(c.esquina[0], float(c.orden_y))
					s.offset = Vector2(0, c.esquina[1] - float(c.orden_y))
					mundo.add_child(s)
	_encima = Node2D.new()
	_encima.z_index = 1
	_encima.draw.connect(_dibujar_encima)
	add_child(_encima)
	var t := func(k: String) -> String: return Guion.texto("chaco/textos", "cocina_" + k)
	var invisible := Color(0, 0, 0, 0)
	_b.platos = bloque(Vector2(125, 140), Vector2(90, 32), invisible, "", t.call("platos"), _en_platos)
	_b.olla = bloque(Vector2(320, 140), Vector2(56, 32), invisible, "", t.call("olla"), _en_olla)
	_b.plancha_0 = bloque(Vector2(385, 140), Vector2(34, 32), invisible, "", t.call("plancha"), _en_plancha.bind(0))
	_b.plancha_1 = bloque(Vector2(421, 140), Vector2(34, 32), invisible, "", t.call("plancha"), _en_plancha.bind(1))
	_b.heladera = bloque(Vector2(463, 170), Vector2(32, 96), invisible, "", t.call("heladera"), _en_heladera)
	_b.bolsa = bloque(Vector2(36, 184), Vector2(28, 28), invisible, "", t.call("bolsa"), _en_bolsa)
	_b.mesa = bloque(Vector2(240, 228), Vector2(120, 32), invisible, "", t.call("mesa"), _en_mesa)
	_b.mesa.punto_llegada_relativo = Vector2(0, 12)
	_b.heladera.punto_llegada_relativo = Vector2(-14, 8)
	_b.bolsa.punto_llegada_relativo = Vector2(14, 6)
	marcas = {"puerta": Vector2(60, 240), "mesa": Vector2(240, 240), "oco": Vector2(236, 207),
		"santi": Vector2(92, 236), "platos": Vector2(125, 156), "centro": Vector2(240, 200)}
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, Ambiente.animadas("chaco/cocina") + [{"tipo": "humo", "punto": Vector2(308, 100)}, {"tipo": "polvo", "rect": Rect2(180, 40, 80, 110)}])

func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	for p in [zona.duna, zona.oco, zona.santi]:
		zona.mover_a_sala(p, self)
		p.visible = true
		p.pose = ""
	zona.rena.position = Vector2(60, 236)
	zona.duna.position = Vector2(40, 246)
	zona.duna.seguir_a = zona.rena
	zona.oco.seguir_a = null
	zona.oco.position = marcas.oco
	zona.oco.mirando = 0.0
	zona.oco.direccion = "abajo"
	zona.santi.seguir_a = null
	zona.santi.position = marcas.santi
	zona.hud.con_olfato = true
	_mano = Node2D.new()
	_mano.z_index = 2
	_mano.position = Vector2(7, -20)
	_mano.draw.connect(_dibujar_mano)
	zona.rena.add_child(_mano)


func al_salir() -> void:
	if is_instance_valid(_mano):
		_mano.queue_free()


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(60, 236)


func despues_de_entrar(_desde: String) -> void:
	zona.hud.etiqueta_contador = Guion.texto("chaco/textos", "cocina_contador")
	zona.hud.set_contador(platos, META)
	if not zona.flags.get("cocina_intro", false):
		zona.flags["cocina_intro"] = true
		await Guion.correr("chaco/cocina_intro", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("chaco/textos", "objetivo_cocina")


## Adónde conviene ir ahora (para el olfato y para el bot).
func proximo_paso() -> Bloque:
	match en_mano:
		"papas":
			return _b.mesa
		"papitas":
			return _b.olla
		"fritas", "quemadas", "bife_listo", "bife_quemado":
			return _b.platos
		"bife":
			return _b.plancha_0 if plancha[0].p < 0.0 else _b.plancha_1
	for i in 2:
		if plancha[i].p >= LISTO:
			return _b["plancha_%d" % i]
	if olla.p >= LISTO:
		return _b.olla
	if bol > 0 and olla.p < 0.0:
		return _b.mesa
	if bol == 0 and oco_cortando <= 0.0 and tandas_pedidas < TANDAS:
		return _b.bolsa
	if bifes_sacados < META and (plancha[0].p < 0.0 or plancha[1].p < 0.0):
		return _b.heladera
	return null


func objetivo_olfato() -> Variant:
	var b := proximo_paso()
	return b.punto_llegada() if b else null


# --- Las estaciones ----------------------------------------------------------------------

func _no(clave: String) -> void:
	Efectos.burbuja(zona.rena, Guion.texto("chaco/textos", "cocina_no_" + clave), 1.4, 44.0)


func _en_bolsa() -> void:
	if en_mano != "":
		_no("manos")
		return
	if tandas_pedidas >= TANDAS:
		_no("papas_basta")
		return
	_agarrar("papas")


func _en_mesa() -> void:
	if en_mano == "papas":
		if oco_cortando > 0.0:
			_no("oco_ocupado")
			return
		_soltar()
		tandas_pedidas += 1
		oco_cortando = SEG_CORTAR
		Efectos.burbuja(zona.oco, Guion.siguiente("chaco/cocina_oco_corta"), 1.6, 44.0)
	elif en_mano == "" and bol > 0:
		bol -= 1
		_agarrar("papitas")
	elif en_mano == "":
		_no("bol_vacio")
	else:
		_no("manos")


func _en_olla() -> void:
	if en_mano == "papitas":
		if olla.p >= 0.0:
			_no("olla_llena")
			return
		_soltar()
		olla.p = 0.0
		Sonido.efecto("brillo", -12.0)
	elif en_mano == "" and olla.p >= LISTO:
		_agarrar("quemadas" if olla.p >= PASADO else "fritas")
		olla.p = -1.0
	elif en_mano == "" and olla.p >= 0.0:
		_no("todavia")
	else:
		_no("olla")


func _en_plancha(i: int) -> void:
	var s: Dictionary = plancha[i]
	if en_mano == "bife":
		if s.p >= 0.0:
			_no("plancha_llena")
			return
		_soltar()
		s.p = 0.0
		s.lado = 1
		s.quemado = false
		Sonido.efecto("brillo", -12.0)
	elif en_mano == "" and s.p >= LISTO:
		if s.p >= PASADO:
			s.quemado = true
		if s.lado == 1:
			s.lado = 2          # vuelta
			s.p = 0.0
			Efectos.texto_flotante(self, _b["plancha_%d" % i].position + Vector2(0, -30), "¡vuelta!", Color(1, 0.9, 0.6))
		else:
			_agarrar("bife_quemado" if s.quemado else "bife_listo")
			s.p = -1.0
			s.lado = 0
	elif en_mano == "" and s.p >= 0.0:
		_no("todavia")
	else:
		_no("manos")


func _en_heladera() -> void:
	if en_mano != "":
		_no("manos")
		return
	if bifes_sacados >= META:
		_no("bifes_basta")
		return
	bifes_sacados += 1
	_agarrar("bife")


func _en_platos() -> void:
	match en_mano:
		"fritas", "quemadas":
			porciones += PORCIONES_POR_TANDA
			if en_mano == "quemadas":
				quemados += 1
				Efectos.burbuja(zona.santi, Guion.siguiente("chaco/cocina_quemado"), 1.8, 44.0)
		"bife_listo", "bife_quemado":
			bifes += 1
			if en_mano == "bife_quemado":
				quemados += 1
				Efectos.burbuja(zona.santi, Guion.siguiente("chaco/cocina_quemado"), 1.8, 44.0)
		"":
			_no("platos")
			return
		_:
			_no("crudo")
			return
	_soltar()
	while porciones > 0 and bifes > 0:
		porciones -= 1
		bifes -= 1
		platos += 1
		_platos_en_mesada += 1
		zona.hud.set_contador(platos, META)
		Sonido.efecto("brillo")
		Efectos.texto_flotante(self, Vector2(125, 100), "+1", Color(1, 0.85, 0.3))
	_despues_de_un_plato()


func _despues_de_un_plato() -> void:
	if _platos_en_mesada > 0 and not _santi_yendo:
		_santi_lleva()
	if platos >= 2 and not _charlas.has("charla"):
		_charlas["charla"] = true
		zona.rena.frenar()
		await Guion.correr("chaco/cocina_charla", self)
	if platos >= META and not _charlas.has("fin"):
		_charlas["fin"] = true
		zona.bloqueado = true
		await get_tree().create_timer(0.6).timeout
		await _posar_para_la_foto()
		await Guion.correr("chaco/cocina_fin", self, {"quemados": quemados})
		zona.flags["cocina"] = true
		zona.guardar_progreso()
		# El almuerzo: una transición corta, y al patio (el rato de relax).
		await zona.fundir(1.0, 0.6)
		await Guion.correr("chaco/almuerzo", self, {"quemados": quemados})
		await zona.cambiar_sala("patio", "comedor")


## La foto de la pared del cuarto: los tres en la cocina, con los seis platos en la mesada.
func _posar_para_la_foto() -> void:
	await zona.fundir(1.0, 0.4)
	await get_tree().create_timer(1.6).timeout     # que se vayan las burbujitas
	_soltar()
	_platos_en_mesada = META
	_posando = true
	zona.santi.set_meta("lleva", false)
	var lugares := {zona.santi: Vector2(140, 192), zona.rena: Vector2(178, 194), zona.oco: Vector2(214, 192)}
	for p in lugares:
		p.frenar()
		p.seguir_a = null
		p.position = lugares[p]
		p.ir_a(lugares[p])
		p.direccion = "abajo"
		p.mirando = 0.0
	zona.duna.seguir_a = null
	zona.duna.position = Vector2(236, 200)
	zona.duna.mirando = -1.0
	await zona.fundir(0.0, 0.4)
	await get_tree().create_timer(0.5).timeout
	await _sacar_foto()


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
	img = img.get_region(Rect2i(Vector2i(Vector2(56, 52) * k), Vector2i(Vector2(256, 144) * k)))
	DirAccess.make_dir_recursive_absolute(Estado.ruta_foto("chaco").get_base_dir())
	img.save_png(Estado.ruta_foto("chaco"))


## Santi se lleva los platos al comedor (de a uno, ida y vuelta).
func _santi_lleva() -> void:
	_santi_yendo = true
	while _platos_en_mesada > 0 and is_inside_tree():
		zona.santi.ir_a(marcas.platos + Vector2(16, 4))
		await zona.santi.llego
		if _charlas.has("fin"):
			break
		_platos_en_mesada -= 1
		zona.santi.set_meta("lleva", true)
		zona.santi.ir_a(Vector2(30, 246))
		await zona.santi.llego
		if _charlas.has("fin"):
			break
		zona.santi.set_meta("lleva", false)
		zona.santi.ir_a(marcas.santi)
		await zona.santi.llego
		if _charlas.has("fin"):
			break
		zona.santi.mirando = 1.0
	_santi_yendo = false


func _agarrar(que: String) -> void:
	en_mano = que
	Sonido.efecto("click")
	_mano.queue_redraw()
	zona.hud.set_objetivo(texto_objetivo())


func _soltar() -> void:
	en_mano = ""
	_mano.queue_redraw()


# --- El tiempo ---------------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	queue_redraw()
	if is_instance_valid(_mano):
		_mano.queue_redraw()
	if Dialogo.activo or zona.bloqueado:
		return
	if oco_cortando > 0.0:
		oco_cortando -= delta
		if oco_cortando <= 0.0:
			oco_cortando = 0.0
			bol += 1
			Sonido.efecto("pop", -6.0)
	if olla.p >= 0.0:
		olla.p += delta / SEG_FREIR
	for s in plancha:
		if s.p >= 0.0:
			s.p += delta / SEG_LADO


# --- Dibujo --------------------------------------------------------------------------------

func _tex(nombre: String) -> Texture2D:
	if not _texturas.has(nombre):
		var ruta := COMIDA + nombre + ".png"
		_texturas[nombre] = load(ruta) if ResourceLoader.exists(ruta) else null
	return _texturas[nombre]


func _cosa(c: CanvasItem, nombre: String, centro: Vector2, col: Color, tam := Vector2(12, 8)) -> void:
	var t := _tex(nombre)
	if t:
		c.draw_texture(t, (centro - t.get_size() / 2.0).round())
	else:
		c.draw_rect(Rect2(centro - tam / 2.0, tam), col)
		c.draw_rect(Rect2(centro - tam / 2.0, tam), Color("#4a2f2a"), false, 1.0)


const COLORES := {"papas": Color(0.8, 0.65, 0.4), "papitas": Color(0.97, 0.9, 0.6), "fritas": Color(0.95, 0.75, 0.25),
	"quemadas": Color(0.6, 0.38, 0.18), "bife": Color(0.8, 0.35, 0.35), "bife_listo": Color(0.6, 0.35, 0.2),
	"bife_quemado": Color(0.35, 0.2, 0.12)}
const SPRITE := {"papas": "papas_bolsa_mano", "papitas": "papitas_crudas", "fritas": "papitas_fritas",
	"quemadas": "papitas_quemadas", "bife": "bife_crudo", "bife_listo": "bife_cocido", "bife_quemado": "bife_quemado"}


func _dibujar_mano() -> void:
	if en_mano != "":
		_cosa(_mano, SPRITE[en_mano], Vector2.ZERO, COLORES[en_mano])


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
	else:
		_dibujar_borrador()
	# El fluorescente que titila cada tanto (la cocina del comedor no tiene tanto amor ni plata).
	var ciclo := fmod(_t, 7.0)
	if ciclo > 6.3 and fmod(_t * 20.0, 2.0) < 1.0:
		draw_rect(Rect2(396, 37, 45, 3), Color(0.25, 0.25, 0.22, 0.85))
	# La olla.
	var centro_olla := Vector2(308, 114)
	var esquina_olla := Vector2(293, 106)
	if olla.p >= 0.0:
		var t := _tex("aceite_papas")
		if t:
			draw_texture_rect_region(t, Rect2(esquina_olla, Vector2(30, 22)), Rect2(30 * (int(_t * 6.0) % 2), 0, 30, 22))
		else:
			draw_circle(centro_olla, 10, COLORES.fritas.lerp(COLORES.quemadas, clampf(olla.p - LISTO, 0, 1)))
		_vapor(centro_olla + Vector2(0, -6))
		_barra(centro_olla + Vector2(0, -22), olla.p, LISTO)
	else:
		var t := _tex("aceite")      # el aceite calentándose, sin nada
		if t:
			draw_texture_rect_region(t, Rect2(esquina_olla, Vector2(30, 22)), Rect2(30 * (1 + int(_t * 3.0) % 2), 0, 30, 22))
	# La plancha.
	for i in 2:
		var s: Dictionary = plancha[i]
		if s.p < 0.0:
			continue
		var c := Vector2(385 + 35 * i, 122)
		var nombre := "bife_crudo" if s.lado == 1 else "bife_a_medias"
		if s.p >= PASADO and s.lado == 2:
			nombre = "bife_quemado"
		_cosa(self, nombre, c, COLORES.bife.lerp(COLORES.bife_listo, clampf(s.p, 0, 1)), Vector2(16, 10))
		_vapor(c + Vector2(0, -8))
		_barra(c + Vector2(0, -22), s.p, LISTO)
	if oco_cortando > 0.0:
		_barra(Vector2(236, 150), 1.0 - oco_cortando / SEG_CORTAR, -1.0)
	# Los platos que esperan a Santi.
	for k in _platos_en_mesada:
		var donde := Vector2(104 + 26 * k, 124) if _posando else Vector2(128 + 22 * (k % 2), 122 - 5 * int(k / 2.0))
		_cosa(self, "plato_lleno", donde, Color(0.95, 0.95, 0.9), Vector2(16, 8))
	_encima.queue_redraw()


## Arriba de la capa de la mesa: el bol, la papa que corta Oco, y el plato que lleva Santi.
func _dibujar_encima() -> void:
	var c := _encima
	_cosa(c, "bol_lleno" if bol > 0 else "bol_vacio", Vector2(275, 205), COLORES.papitas if bol > 0 else Color(0.9, 0.9, 0.85))
	if oco_cortando > 0.0:
		var bote := 2.0 if fmod(_t, 0.3) < 0.15 else 0.0
		_cosa(c, "papa", Vector2(229, 206 - bote), COLORES.papas, Vector2(6, 5))
	if zona.santi.get_meta("lleva", false):
		_cosa(c, "plato_lleno", zona.santi.position + Vector2(6, -24), Color(0.95, 0.95, 0.9), Vector2(16, 8))


## Una barrita sobre la estación: se llena hasta LISTO, la parte dorada es "justo", y titila cuando ya
## se puede sacar. `listo` < 0: barra simple (Oco cortando).
func _barra(centro: Vector2, p: float, listo: float) -> void:
	var r := Rect2(centro - Vector2(12, 2), Vector2(24, 4))
	draw_rect(r.grow(1), Color("#4a2f2a"))
	draw_rect(r, Color(1, 0.97, 0.9))
	if listo < 0.0:
		draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(p, 0, 1), r.size.y)), Color(0.55, 0.8, 0.5))
		return
	var escala := r.size.x / PASADO
	draw_rect(Rect2(r.position + Vector2(LISTO * escala, 0), Vector2((PASADO - LISTO) * escala, r.size.y)), Color(1, 0.85, 0.35, 0.6))
	var col := Color(0.95, 0.6, 0.3)
	if p >= PASADO:
		col = Color(0.5, 0.3, 0.2)
	elif p >= LISTO:
		col = Color(1, 0.8, 0.2) if fmod(_t, 0.4) < 0.2 else Color(1, 1, 0.7)
	draw_rect(Rect2(r.position, Vector2(minf(p, PASADO) * escala, r.size.y)), col)


func _vapor(base: Vector2) -> void:
	var t := _tex("vapor")
	if t:
		var k := int(_t * 6.0) % 4
		draw_texture_rect_region(t, Rect2(base - Vector2(6, 16), Vector2(12, 16)), Rect2(k * 12, 0, 12, 16), Color(1, 1, 1, 0.8))
	else:
		for i in 3:
			var y := fmod(_t * 14.0 + i * 5.0, 15.0)
			draw_circle(base + Vector2(sin(_t * 3.0 + i) * 2.0 + (i - 1) * 3.0, -y), 1.5, Color(1, 1, 1, 0.5 * (1.0 - y / 15.0)))


func _dibujar_borrador() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.86, 0.8, 0.7))
	draw_rect(Rect2(0, 0, 480, 100), Color(0.75, 0.85, 0.82))
	draw_rect(Rect2(0, 100, 446, 42), Color(0.7, 0.55, 0.4))
	for e in [["platos", 80, 170, Color(0.95, 0.95, 0.9)], ["pileta", 185, 255, Color(0.75, 0.78, 0.8)],
			["cocina", 290, 350, Color(0.9, 0.9, 0.9)], ["plancha", 365, 440, Color(0.3, 0.3, 0.32)]]:
		draw_rect(Rect2(e[1], 104, e[2] - e[1], 30), e[3])
	draw_rect(Rect2(446, 70, 34, 100), Color(0.92, 0.92, 0.88))
	draw_rect(Rect2(180, 196, 120, 32), Color(0.85, 0.55, 0.5))
	draw_rect(Rect2(24, 158, 26, 26), Color(0.72, 0.6, 0.42))


# --- Bot ---------------------------------------------------------------------------------

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("ch05_cocina")
	var foto_hecha := false
	while not z.flags.get("cocina", false) and is_inside_tree():
		if z.bloqueado or Dialogo.activo or z.rena.moviendose:
			await get_tree().process_frame
			continue
		var b := proximo_paso()
		if b:
			z.click_en(b.position - Vector2(0, b.tamano.y / 2.0))
			await z.bot_esperar(0.2)
			if not foto_hecha and olla.p >= 0.0 and plancha[0].p >= 0.0:
				foto_hecha = true
				await z.bot_foto("ch06_cocinando")
		else:
			await z.bot_esperar(0.3)
