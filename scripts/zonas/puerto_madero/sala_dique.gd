extends "res://scripts/zonas/puerto_madero/sala_madero.gd"
## El dique: la caminatita hasta La Parolaccia (Oco, 21/12). Oco lleva el ramo escondido en la espalda
## (en la vida real estaba en el baúl; Oco dijo que en la espalda es más divertido).
##
## La mecánica 💡, "¿Qué tenés ahí atrás?": llenar la barra de sospecha espiándole la espalda a Oco.
##   - Oco camina con Rena pero siempre se da vuelta para mirarla de frente (gira rápido, no al instante).
##   - Si Rena queda del lado de la espalda de Oco, cerca, la sospecha sube; cada tercio, Oco la pesca,
##     da una excusa y por un rato gira más rápido.
##   - Para distraerlo, Rena le señala cosas lindas ("¡Mirá!"): el puente, la luna, una lancha que pasa.
##     Oco se queda mirando para allá un par de segundos. La misma cosa dos veces seguidas no sirve.
##   - Cuando la lancha pasa por el medio, toca bocina: Oco salta del susto y mira para el agua (otra
##     oportunidad de espiar). Y si Oco se queda quieto un rato, se le posa una gaviota en la cabeza 💡.
##   - Con la barra llena llegan al restaurante. La barra termina en "un poquito": sospechaba, pero no tanto.

const PROVISORIO := {
	"limites": [8, 180, 464, 78],
	"marcas": {"entrada": [24, 226], "puerta": [452, 214], "puente": [130, 200], "luna": [330, 200],
		"lancha_y": [0, 150]},
}
const PASOS := 3
const GIRO := 4.6                   ## qué tan rápido se da vuelta Oco (radianes por segundo)
const GIRO_ALERTA := 9.0            ## recién pescó a Rena: gira mucho más rápido
const DISTRAIDO := 2.6              ## segundos que se queda mirando lo que le señalan
const VISTA := 52.0                 ## hasta qué distancia Rena alcanza a espiar
const LLENADO := 0.95               ## pasos de sospecha por segundo de espiar
const LANCHA_VEL := 24.0

var sospecha := 0.0
var pasos := 0
var activo := false                 ## la mecánica corriendo (después de la llegada, hasta llenar la barra)
var mirada := Vector2.DOWN
var _distraido := 0.0
var _alerta := 0.0
var _poi := Vector2.ZERO
var _ultimo_poi := ""
var _espiando := false
var _pensar_t := 5.0
var _puerta: Bloque
var _puente: Bloque
var _luna: Bloque
var _lancha: Node2D
var _lancha_b: Bloque
var _lancha_tex: Texture2D
var _lancha_t := 0.0
var _barra_capa: CanvasLayer
var _barra: Control
var _bocino := false                ## la lancha de esta pasada ya tocó bocina
var _gaviota: Node2D
var _gaviota_tex: Texture2D
var _gaviota_estado := "nada"       ## nada, baja, posada, se_va
var _gaviota_t := 0.0
var _gaviota_espera := 0.0          ## para que no vuelva enseguida
var _quieto := 0.0                  ## segundos que Oco lleva sin moverse


func construir() -> void:
	cargar("dique", PROVISORIO)
	_puente = lugar(Vector2(128, 96), Vector2(150, 70), marcas.puente, "boton_puente", _mirar.bind("puente"))
	_puente.sin_caminar = true
	_luna = lugar(Vector2(340, 34), Vector2(34, 34), marcas.luna, "boton_luna", _mirar.bind("luna"))
	_luna.sin_caminar = true
	_puerta = lugar(marcas.puerta + Vector2(0, -26), Vector2(40, 52), marcas.puerta, "boton_puerta", _entrar)
	# La lancha: pasa por el agua, de izquierda a derecha, cada tanto.
	if ResourceLoader.exists(ARTE + "lancha.png"):
		_lancha_tex = load(ARTE + "lancha.png")
	_lancha = Node2D.new()
	_lancha.draw.connect(_dibujar_lancha)
	add_child(_lancha)
	move_child(_lancha, 0)                       # detrás de los personajes
	_lancha.position = Vector2(-60, marcas.lancha_y.y - 8.0)   # el arte apoya la fila de abajo en lancha_y
	_lancha_b = bloque(_lancha.position + Vector2(0, 9), Vector2(54, 20), Color(1, 1, 1, 0), "",
		texto("boton_lancha"), _mirar.bind("lancha"))
	_lancha_b.sin_caminar = true
	_lancha_t = 4.0
	# La gaviota que se le posa a Oco en la cabeza.
	if ResourceLoader.exists(ARTE + "gaviota.png"):
		_gaviota_tex = load(ARTE + "gaviota.png")
	_gaviota = Node2D.new()
	_gaviota.z_index = 40
	_gaviota.visible = false
	_gaviota.draw.connect(_dibujar_gaviota)
	add_child(_gaviota)
	# La barra de sospecha, arriba al centro.
	_barra_capa = CanvasLayer.new()
	_barra_capa.layer = 5
	_barra_capa.visible = false
	add_child(_barra_capa)
	_barra = Control.new()
	_barra.position = Vector2(8, 6)                # arriba a la izquierda (al centro está el objetivo)
	_barra.size = Vector2(140, 24)
	_barra.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_barra.draw.connect(_dibujar_barra)
	_barra_capa.add_child(_barra)
	var etiqueta := Ui.etiqueta(texto("sospecha"), 8, Color(1, 0.93, 0.8))
	etiqueta.add_theme_color_override("font_outline_color", Color(0.12, 0.08, 0.16))
	etiqueta.add_theme_constant_override("outline_size", 4)
	etiqueta.position = Vector2(0, -1)
	_barra.add_child(etiqueta)
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, [{"tipo": "agua", "rect": Rect2(0, 124, 480, 46), "cantidad": 40, "color": Color(1, 0.9, 0.65)}, {"tipo": "brillos", "rect": Rect2(0, 0, 480, 40), "cantidad": 14}])

func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(al_lado(punto_entrada(desde)))
	ramo_de_oco()
	if zona.flags.get("sospecha_llena", false):
		pasos = PASOS
		sospecha = PASOS
	_barra_capa.visible = true


func al_salir() -> void:
	_barra_capa.visible = false
	activo = false


func al_lado(p: Vector2) -> Vector2:
	return p + Vector2(26, -4)


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("llegada", false):
		zona.flags["llegada"] = true
		await Guion.correr("puerto_madero/llegada", self)
	zona.hud.set_objetivo(texto_objetivo())
	if pasos < PASOS:
		zona.oco.seguir_a = null
		activo = true
		zona.hud.aviso(texto("pista_espiar"), 6.0)


func texto_objetivo() -> String:
	return texto("objetivo_espiar") if pasos < PASOS else texto("objetivo_entrar")


# --- La mecánica ------------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	_mover_lancha(delta)
	var oco: Personaje = zona.oco
	if oco == null or oco.get_parent() != mundo:
		return
	_fuera_de_obstaculos(zona.rena)
	_fuera_de_obstaculos(oco)
	_mover_gaviota(delta)
	var ramo := ramo_de_oco()
	if not activo:
		# Fuera de la mecánica, Oco camina normal y el ramo sigue a donde mira.
		ramo.mirada = _mirada_del_sprite(oco)
		return
	if zona.bloqueado or Dialogo.activo:
		return
	var rena: Personaje = zona.rena
	var d := oco.position - rena.position
	var dist := d.length()
	_alerta = maxf(0.0, _alerta - delta)
	# Dónde se para: cerca de Rena, sin pegarse. Distraído, se queda quieto mirando.
	if _distraido > 0.0:
		_distraido -= delta
		oco.moviendose = false
	elif dist > 34.0 or dist < 14.0:
		var lado := d.normalized() if dist > 0.5 else Vector2.RIGHT
		var destino := rena.position + lado * 24.0
		destino.x = clampf(destino.x, limites.position.x + 6, limites.end.x - 6)
		destino.y = clampf(destino.y, limites.position.y + 4, limites.end.y - 4)
		oco.objetivo = destino
		oco.moviendose = true
	# Hacia dónde mira: a Rena, o a lo que le señalaron. Gira de a poco.
	var meta := (_poi - oco.position) if _distraido > 0.0 else -d
	if meta.length() > 1.0:
		var ang := mirada.angle_to(meta.normalized())
		var giro := (GIRO_ALERTA if _alerta > 0.0 else GIRO) * delta
		mirada = mirada.rotated(clampf(ang, -giro, giro))
	_poner_sprite(oco, mirada)
	ramo.mirada = mirada
	# ¿Rena le ve la espalda?
	var espiando := dist < VISTA and dist > 3.0 and (-d).normalized().dot(mirada) < -0.45
	if espiando:
		if not _espiando:
			Efectos.burbuja(rena, "?", 0.8, rena.tamano.y + 26.0)
		sospecha = minf(sospecha + delta * LLENADO, float(PASOS))
		ramo.temblor = 0.1
		if sospecha >= pasos + 1:
			_pescada()
	else:
		sospecha = maxf(float(pasos), sospecha - delta * 0.15)
	_espiando = espiando
	# Cada tanto, Oco piensa algo.
	_pensar_t -= delta
	if _pensar_t <= 0.0:
		_pensar_t = randf_range(6.0, 9.0)
		piensa_oco(Guion.siguiente("puerto_madero/pensando_dique"), 2.0)
	_barra.queue_redraw()


## La fachada del restaurante y la mesita de la terraza (`obstaculos` del arte): nadie se mete adentro.
func _fuera_de_obstaculos(p: Personaje) -> void:
	for o in plano.get("obstaculos", []):
		var r := Rect2(o[0], o[1], o[2], o[3])
		if r.has_point(p.position):
			p.position.y = r.end.y + 0.5
			if p.objetivo.y < p.position.y and r.has_point(Vector2(p.objetivo.x, r.end.y - 1.0)):
				p.objetivo.y = p.position.y


## Oco se da cuenta de que Rena casi le ve el ramo.
func _pescada() -> void:
	pasos += 1
	_distraido = 0.0
	_alerta = 1.8
	_ultimo_poi = ""
	var oco: Personaje = zona.oco
	mirada = (zona.rena.position - oco.position).normalized()
	oco.saltar()
	if _gaviota_estado in ["baja", "posada"]:
		_se_va_la_gaviota()                       # con el salto, la gaviota se espanta
	Sonido.efecto("shh")
	Efectos.burbuja(oco, Guion.lista("puerto_madero/excusas")[mini(pasos - 1, 2)], 1.6, oco.tamano.y + 26.0)
	_pensar_t = 2.0
	_barra.queue_redraw()
	if pasos >= PASOS:
		activo = false
		zona.flags["sospecha_llena"] = true
		Sonido.efecto("ding")
		_llena()
	else:
		await get_tree().create_timer(1.7).timeout
		if is_inside_tree() and activo:
			piensa_oco(Guion.lista("puerto_madero/me_vio")[mini(pasos - 1, 2)], 1.4)


func _llena() -> void:
	await get_tree().create_timer(1.6).timeout
	zona.oco.seguir_a = zona.rena
	await Guion.correr("puerto_madero/sospecha_llena", self)
	zona.guardar_progreso()
	zona.hud.set_objetivo(texto_objetivo())


## Rena le señala algo lindo: Oco se queda mirando para allá.
func _mirar(que: String) -> void:
	if zona.bloqueado or Dialogo.activo or (que == "lancha" and _lancha.modulate.a < 0.5):
		return
	var rena: Personaje = zona.rena
	var donde: Vector2
	match que:
		"puente": donde = _puente.position + Vector2(0, -40)
		"luna": donde = _luna.position + Vector2(0, -16)
		_: donde = _lancha.position
	rena.mirando = signf(donde.x - rena.position.x) if absf(donde.x - rena.position.x) > 2.0 else rena.mirando
	rena.direccion = "arriba"
	rena.queue_redraw()
	Efectos.burbuja(rena, texto("mira"), 1.0, rena.tamano.y + 26.0)
	if not activo:
		return
	if que == _ultimo_poi:
		await get_tree().create_timer(0.5).timeout
		Efectos.burbuja(zona.oco, texto("ya_lo_vi"), 1.2, zona.oco.tamano.y + 26.0)
		return
	_ultimo_poi = que
	_poi = donde
	_alerta = 0.0
	_distraido = DISTRAIDO


## Sprite de Oco según hacia dónde mira.
func _poner_sprite(p: Personaje, m: Vector2) -> void:
	if absf(m.x) > absf(m.y) * 0.9:
		p.direccion = "derecha"
		p.mirando = signf(m.x)
	else:
		p.direccion = "arriba" if m.y < 0.0 else "abajo"


func _mirada_del_sprite(p: Personaje) -> Vector2:
	match p.direccion:
		"arriba": return Vector2.UP
		"derecha": return Vector2(signf(p.mirando) if p.mirando != 0.0 else 1.0, 0)
	return Vector2.DOWN


func _entrar() -> void:
	if pasos < PASOS:
		await Guion.correr("puerto_madero/puerta_antes", self)
		return
	await zona.ir_a_la_cena()


# --- La lancha ----------------------------------------------------------------------------------------

func _mover_lancha(delta: float) -> void:
	if _lancha_t > 0.0:
		_lancha_t -= delta
		if _lancha_t <= 0.0:
			_lancha.position.x = 200.0
		return
	_lancha.position.x += LANCHA_VEL * delta
	if _lancha.position.x > 530.0:
		_lancha_t = randf_range(3.0, 6.0)
		_lancha.position.x = -60.0
		_bocino = false
	# Por el medio, la bocina.
	if not _bocino and _lancha.position.x > 300.0:
		_bocino = true
		_bocina()
	# Sale de abajo del puente: aparece de a poco a la derecha.
	_lancha.modulate.a = clampf((_lancha.position.x - 200.0) / 30.0, 0.0, 1.0)
	_lancha_b.position = _lancha.position + Vector2(0, 9)
	_lancha.queue_redraw()


func _bocina() -> void:
	Sonido.efecto("bocina", -4.0)
	var oco: Personaje = zona.oco
	if not activo or zona.bloqueado or Dialogo.activo or oco == null:
		return
	# Oco salta del susto y se queda mirando el agua: la espalda, a la vista.
	oco.saltar()
	if _gaviota_estado in ["baja", "posada"]:
		_se_va_la_gaviota()
	_poi = _lancha.position
	_distraido = maxf(_distraido, 1.6)
	_alerta = 0.0
	_ultimo_poi = "lancha"
	if zona.es_bot:
		_foto_bot("madero_bocina")


func _foto_bot(nombre: String) -> void:
	await get_tree().create_timer(0.35).timeout
	await zona.bot_foto(nombre)


# --- La gaviota ---------------------------------------------------------------------------------------

func _mover_gaviota(delta: float) -> void:
	var oco: Personaje = zona.oco
	_gaviota_espera = maxf(0.0, _gaviota_espera - delta)
	_quieto = 0.0 if oco.moviendose else _quieto + delta
	var cabeza := oco.position + Vector2(0, -47 + (0 if oco.direccion != "abajo" else 0))
	_gaviota_t += delta
	match _gaviota_estado:
		"nada":
			if _quieto > 1.6 and _gaviota_espera <= 0.0 and not zona.bloqueado and not Dialogo.activo:
				_gaviota_estado = "baja"
				_gaviota_t = 0.0
				_gaviota.position = cabeza + Vector2(140, -120)
				_gaviota.visible = true
		"baja":
			_gaviota.position = _gaviota.position.move_toward(cabeza, 220.0 * delta)
			if _gaviota.position.distance_to(cabeza) < 1.0:
				_gaviota_estado = "posada"
				_gaviota_t = 0.0
				if _pensar_t > 1.5:                # si recién lo pescaron, ya tiene bastante en la cabeza
					piensa_oco(texto("gaviota"), 1.8)
					_pensar_t = 4.0
				if zona.es_bot:
					_foto_bot("madero_gaviota")
			elif oco.moviendose:
				_se_va_la_gaviota()
		"posada":
			_gaviota.position = cabeza
			if oco.moviendose:
				_se_va_la_gaviota()
		"se_va":
			_gaviota.position += Vector2(-110, -90) * delta
			if _gaviota_t > 1.6:
				_gaviota_estado = "nada"
				_gaviota.visible = false
	_gaviota.queue_redraw()


func _se_va_la_gaviota() -> void:
	_gaviota_estado = "se_va"
	_gaviota_t = 0.0
	_gaviota_espera = 14.0


func _dibujar_gaviota() -> void:
	# 3 cuadros de 14x10 (parada, alas medio abiertas, volando), patas en (7, 9), mirando a la derecha.
	var cuadro := 0
	match _gaviota_estado:
		"baja", "se_va": cuadro = 2 if int(_gaviota_t * 8.0) % 2 == 0 else 1
		"posada": cuadro = 1 if _gaviota_t < 0.3 or fmod(_gaviota_t, 2.4) > 2.2 else 0
	var mira_izq := _gaviota_estado == "se_va"
	if _gaviota_tex:
		var dest := Rect2(-7, -9, 14, 10)
		if mira_izq:
			dest = Rect2(7, -9, -14, 10)
		_gaviota.draw_texture_rect_region(_gaviota_tex, dest, Rect2(cuadro * 14, 0, 14, 10))
	else:
		_gaviota.draw_rect(Rect2(-5, -6, 10, 5), Color(0.95, 0.95, 0.97))
		_gaviota.draw_rect(Rect2(3, -8, 4, 3), Color(0.95, 0.95, 0.97))


func _dibujar_lancha() -> void:
	if _lancha_tex:
		var w := _lancha_tex.get_width() / 2.0
		var h := _lancha_tex.get_height()
		var cuadro := int(Time.get_ticks_msec() / 400) % 2
		_lancha.draw_texture_rect_region(_lancha_tex, Rect2(-w / 2.0, -h / 2.0, w, h), Rect2(cuadro * w, 0, w, h))
		return
	_lancha.draw_rect(Rect2(-22, -2, 44, 7), Color(0.85, 0.85, 0.9))
	_lancha.draw_rect(Rect2(-14, -8, 26, 6), Color(0.7, 0.72, 0.8))
	for i in 5:
		_lancha.draw_rect(Rect2(-12 + i * 5, -7, 3, 3), Color(1, 0.85, 0.45))


# --- La barra de sospecha -------------------------------------------------------------------------------

func _dibujar_barra() -> void:
	var x0 := 46.0
	var ancho := 30.0
	for i in PASOS:
		var r := Rect2(x0 + i * (ancho + 2), 2, ancho, 7)
		_barra.draw_rect(r.grow(1), Color(0.12, 0.08, 0.16))
		_barra.draw_rect(r, Color(0.25, 0.2, 0.3))
		var lleno := clampf(sospecha - i, 0.0, 1.0)
		if lleno > 0.0:
			_barra.draw_rect(Rect2(r.position, Vector2(r.size.x * lleno, r.size.y)), Color(1.0, 0.55, 0.7))
	var nivel := texto("sospecha_%d" % pasos)
	var f := ThemeDB.fallback_font
	_barra.draw_string_outline(f, Vector2(x0, 21), nivel, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, 4, Color(0.12, 0.08, 0.16))
	_barra.draw_string(f, Vector2(x0, 21), nivel, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 0.85, 0.9))


func dibujar_provisorio() -> void:
	# El puente (mástil inclinado blanco), la luna y la fachada de ladrillo del restaurante.
	draw_line(Vector2(70, 160), Vector2(200, 160), Color(0.9, 0.9, 0.95), 3.0)
	draw_line(Vector2(120, 160), Vector2(160, 70), Color(0.95, 0.95, 1), 3.0)
	for i in 6:
		draw_line(Vector2(160, 70).lerp(Vector2(120, 160), i / 7.0), Vector2(70 + i * 9, 160), Color(0.8, 0.8, 0.9), 1.0)
	draw_circle(Vector2(340, 34), 12, Color(0.98, 0.96, 0.85))
	draw_rect(Rect2(400, 120, 80, 100), Color(0.55, 0.22, 0.16))
	draw_rect(Rect2(430, 160, 36, 50), Color(1, 0.8, 0.45))
	draw_rect(Rect2(404, 140, 70, 10), Color(0.2, 0.3, 0.2))


# --- Bot ------------------------------------------------------------------------------------------------

func bot() -> void:
	await zona.bot_esperar_libre()
	await zona.bot_foto("madero_dique")
	var orden := ["puente", "luna", "lancha"]
	var i := 0
	var vueltas := 0
	while pasos < PASOS and is_inside_tree() and vueltas < 40:
		vueltas += 1
		await zona.bot_esperar_libre()
		var que: String = orden[i % orden.size()]
		i += 1
		if que == "lancha" and (_lancha.position.x < 230.0 or _lancha.position.x > 460.0):
			continue
		_mirar(que)
		await get_tree().create_timer(0.3).timeout
		# Ponerse en la espalda de Oco: del lado contrario a donde mira.
		var oco: Personaje = zona.oco
		var atras := oco.position - mirada * 22.0
		zona.rena.ir_a(atras)
		await get_tree().create_timer(2.4).timeout
		if vueltas == 2:
			await zona.bot_foto("madero_espiando")
	print("[bot] madero: sospecha llena (%d pasos, %d vueltas)" % [pasos, vueltas])
	await zona.bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await zona.bot_esperar_libre()
	zona.rena.ir_a(_puerta.punto_llegada())
	await zona.bot_esperar_quieta()
	await _puerta.al_click.call()
