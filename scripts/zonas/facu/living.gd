extends Sala
## El living de Facu (PROTOTIPO). La jugadora maneja a Duna, que:
##   - EMPUJA a la gente al chocarla (sirve para "arrear" a Oco, que es tímido y no se acerca solo),
##   - LADRA (asusta a los que están cerca y los corre un poco),
##   - AGARRA y SUELTA cosas con la boca: los anteojos de Rena, el sánguche de Joaco, el control de la tele,
##     y a Oco de la manga (lo arrastra, aunque él proteste).
##
## Un CRUCE pasa cuando el Oco de esa época y la Rena de esa época quedan cerca, y Joaco (que siempre
## está charlando con ella) no está al lado. Si quedan "más o menos" cerca y Joaco no está, Oco junta
## coraje y se acerca solo (para que no haga falta precisión). Cada travesura sirve para eso:
##   - anteojos: Rena la persigue a Duna; donde Duna los suelte, ahí va Rena a buscarlos.
##   - sánguche: Joaco persigue a Duna; donde Duna lo suelte, ahí se queda comiendo un rato.
##   - control: se prende la tele con una canción y Rena va a bailar frente a la tele.
## La gente no atraviesa los muebles; Duna sí (pasa por abajo de todo).

const DISTANCIA_CRUCE := 32.0
const DISTANCIA_CORAJE := 70.0       ## a esta distancia, si Joaco no está, Oco se anima y se acerca solo
const GRACIA_SANGUCHE := 1.2         ## segundos de ventaja de Duna después de robar el sánguche
const JOACO_ESTORBA := 42.0          ## si Joaco está así de cerca de Rena, no hay cruce
const CHOQUE := 13.0                 ## distancia a la que Duna empuja a alguien
const RADIO_LADRIDO := 70.0
const ESCONDITE_OCO := Vector2(278, 120)
const LUGAR_RENA := Vector2(212, 224)
const LUGAR_JOACO := Vector2(236, 220)
const FRENTE_TELE := Vector2(152, 126)
const LUGAR_CONTROL := Vector2(126, 160)

var oco_pasado: Personaje
var rena_pasado: Personaje
var joaco: Personaje
var facu: Personaje
var empujables: Array = []
var obstaculos: Array[Rect2] = [
	Rect2(44, 92, 72, 16),     # mueble de la tele
	Rect2(36, 148, 96, 28),    # sillón
	Rect2(300, 128, 130, 46),  # mesa
	Rect2(254, 100, 16, 12),   # maceta
]

var control: Bloque
var anteojos: Bloque
var sanguche: Bloque
var en_la_boca: Bloque = null

var rena_estado := "charlando"       ## charlando · buscando · yendo · bailando · volviendo · cruce
var joaco_estado := "charlando"      ## charlando · persiguiendo · comiendo · volviendo
var rena_tiene_anteojos := true
var joaco_tiene_sanguche := true
var tele_prendida := false

var _t_rena := 0.0
var _t_joaco := 0.0
var _t_facu := 0.0
var _t_queja := 0.0
var _t_seguir := 0.0
var _enfriamiento := 0.0
var _aviso_joaco := 0.0
var _en_cruce := false
var _gracia := 0.0
var oco_de_la_manga := false


func construir() -> void:
	limites = Rect2(20, 104, 440, 152)
	oco_pasado = personaje(ESCONDITE_OCO, Vector2(12, 23), Color(0.36, 0.56, 0.9), "Oco", _tocar_oco)
	oco_pasado.mirando = -1.0
	rena_pasado = personaje(LUGAR_RENA, Vector2(12, 22), Color(0.95, 0.55, 0.35), "Rena (la de esa época)",
			_tocar_rena)
	rena_pasado.mirando = 1.0
	joaco = personaje(LUGAR_JOACO, Vector2(13, 23), Color(0.55, 0.7, 0.45), "Joaco (del GM)", _tocar_joaco)
	joaco.mirando = -1.0
	facu = personaje(Vector2(330, 120), Vector2(13, 24), Color(0.85, 0.75, 0.3), "Facu", _hablar.bind("facu"))
	var gm := [
		personaje(Vector2(326, 200), Vector2(12, 21), Color(0.7, 0.55, 0.8), "Alguien del GM", _hablar.bind("gm")),
		personaje(Vector2(352, 204), Vector2(12, 22), Color(0.5, 0.65, 0.85), "Alguien del GM", _hablar.bind("gm")),
		personaje(Vector2(390, 196), Vector2(12, 20), Color(0.9, 0.6, 0.6), "Alguien del GM", _hablar.bind("gm")),
	]
	gm[0].mirando = 1.0
	gm[1].mirando = -1.0
	gm[2].mirando = -1.0
	empujables = [oco_pasado, rena_pasado, joaco, facu] + gm
	for p in empujables:
		p.velocidad = 70.0

	control = bloque(LUGAR_CONTROL, Vector2(10, 4), Color(0.2, 0.2, 0.25), "", "Control de la tele", _agarrar_control)
	anteojos = bloque(Vector2.ZERO, Vector2(9, 3), Color(1.0, 0.82, 0.2), "", "Los anteojos de Rena", _agarrar.bind("anteojos"))
	anteojos.visible = false
	sanguche = bloque(Vector2.ZERO, Vector2(9, 5), Color(0.92, 0.78, 0.5), "", "El sánguche de Joaco", _agarrar.bind("sanguche"))
	sanguche.visible = false
	marcas = {"escondite": ESCONDITE_OCO, "tele": FRENTE_TELE, "puerta": Vector2(440, 180)}


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(432, 214)


func al_entrar(desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = Vector2(404, 222)
	zona.rena.mirando = -1.0


func despues_de_entrar(desde: String) -> void:
	if not zona.flags.get("llegada", false):
		await Guion.correr("facu/llegada", self)


func texto_objetivo() -> String:
	return Guion.texto("facu/textos", "objetivo")


func objetivo_olfato() -> Variant:
	if en_la_boca == anteojos or en_la_boca == sanguche:
		return oco_pasado.position if en_la_boca == anteojos else Vector2(430, 250)
	if joaco_estado == "charlando" and joaco_tiene_sanguche:
		return joaco.position
	return oco_pasado.position


# --- Lo que hace Duna ---------------------------------------------------------

## Espacio sin nada cerca, o click sobre Duna: suelta lo que tiene en la boca (o la manga de Oco).
func accion_sin_objetivo() -> void:
	if oco_de_la_manga:
		_soltar_manga()
	else:
		soltar()


func click_en_jugador() -> void:
	accion_sin_objetivo()


## Agarrar a Oco de la manga: la sigue a Duna a todos lados, protestando, hasta que lo suelte.
func _tocar_oco() -> void:
	if oco_de_la_manga:
		_soltar_manga()
		return
	if en_la_boca != null:
		_hablar("oco")
		return
	oco_de_la_manga = true
	oco_pasado.seguir_a = zona.duna
	oco_pasado.distancia_seguir = 12.0
	oco_pasado.velocidad = 150.0
	zona.duna.saltar()
	Sonido.efecto("pop")
	Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_manga"), 1.4, oco_pasado.tamano.y)


func _soltar_manga() -> void:
	oco_de_la_manga = false
	oco_pasado.seguir_a = null
	oco_pasado.velocidad = 70.0
	Sonido.efecto("click")


func _agarrar(cual: String) -> void:
	var item := anteojos if cual == "anteojos" else sanguche
	if en_la_boca != null or not item.visible:
		return
	_a_la_boca(item)


func _agarrar_control() -> void:
	if en_la_boca == null and not tele_prendida:
		_a_la_boca(control)


func _a_la_boca(item: Bloque) -> void:
	en_la_boca = item
	item.visible = true
	item.clickeable = false
	Sonido.efecto("pop")
	zona.duna.saltar()


func soltar() -> void:
	if en_la_boca == null:
		return
	var item := en_la_boca
	en_la_boca = null
	item.position = zona.duna.position + Vector2(zona.duna.mirando * 9.0, 3)
	item.clickeable = true
	Sonido.efecto("click")
	if item == control:
		_prender_tele()
	elif item == anteojos and rena_estado == "buscando":
		rena_estado = "yendo"
		rena_pasado.velocidad = 75.0
		rena_pasado.ir_a(item.position + Vector2(-10, 0))
	elif item == sanguche and joaco_estado == "persiguiendo":
		joaco_estado = "comiendo"
		joaco.ir_a(item.position + Vector2(-10, 0))
		_t_joaco = 20.0


func _tocar_rena() -> void:
	if rena_tiene_anteojos and en_la_boca == null and rena_estado == "charlando":
		rena_tiene_anteojos = false
		_a_la_boca(anteojos)
		rena_estado = "buscando"
		rena_pasado.velocidad = 55.0
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_anteojos"), 1.6, rena_pasado.tamano.y)
	else:
		_hablar("rena")


func _tocar_joaco() -> void:
	if joaco_tiene_sanguche and en_la_boca == null and joaco_estado == "charlando":
		joaco_tiene_sanguche = false
		_a_la_boca(sanguche)
		joaco_estado = "persiguiendo"
		joaco.velocidad = 85.0
		_gracia = GRACIA_SANGUCHE
		Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_sanguche"), 1.6, joaco.tamano.y)
	else:
		_hablar("joaco")


func _hablar(quien: String) -> void:
	var p: Personaje = {"oco": oco_pasado, "rena": rena_pasado, "joaco": joaco, "facu": facu}.get(quien, null)
	if p == null:
		p = _mas_cercano(empujables)
	Efectos.burbuja(p, Guion.siguiente("facu/charla_" + quien), 1.8, p.tamano.y)


## La llama la zona cuando Duna ladra: asusta y corre un poco a los que están cerca.
func duna_ladro() -> void:
	for p in empujables:
		var d: Vector2 = p.position - zona.duna.position
		if d.length() < RADIO_LADRIDO:
			var lejos := d.normalized() if d.length() > 0.1 else Vector2.RIGHT
			_mover(p, lejos * (RADIO_LADRIDO - d.length()) * 0.45)
			p.saltar()
	if oco_pasado.position.distance_to(zona.duna.position) < RADIO_LADRIDO:
		Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_susto"), 1.2, oco_pasado.tamano.y)


# --- La tele ------------------------------------------------------------------

func _prender_tele() -> void:
	tele_prendida = true
	control.visible = false
	Sonido.musica("rifas", 0.3)
	queue_redraw()
	if rena_estado in ["charlando", "volviendo"]:
		rena_estado = "bailando"
		rena_pasado.velocidad = 80.0
		rena_pasado.ir_a(FRENTE_TELE)
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_cancion"), 2.0, rena_pasado.tamano.y)
	_t_rena = 14.0


func _apagar_tele() -> void:
	if not tele_prendida:
		return
	tele_prendida = false
	Sonido.musica(zona.musica, 0.6)
	control.position = LUGAR_CONTROL
	control.visible = true
	control.clickeable = true
	Efectos.burbuja(facu, Guion.texto("facu/textos", "facu_apaga"), 1.8, facu.tamano.y)
	queue_redraw()


# --- Cada cuadro ---------------------------------------------------------------

func _process(delta: float) -> void:
	if en_la_boca != null:
		var duna: Personaje = zona.duna
		en_la_boca.position = duna.position + Vector2(duna.mirando * 7.0, 1)
	if zona.bloqueado or Dialogo.activo or _en_cruce:
		return
	_t_queja -= delta
	_enfriamiento -= delta
	_aviso_joaco -= delta
	_empujar()
	_mover_rena(delta)
	_mover_joaco(delta)
	_mover_facu(delta)
	for p in empujables:
		_fuera_de_los_muebles(p)
	_ver_cruce()


func _empujar() -> void:
	var duna: Personaje = zona.duna
	if not duna.moviendose:
		return
	for p in empujables:
		var d: Vector2 = p.position - duna.position
		var minimo: float = CHOQUE + p.tamano.x * 0.3
		if d.length() < minimo:
			var dir := d.normalized() if d.length() > 0.1 else Vector2.RIGHT
			_mover(p, dir * (minimo - d.length()))
			if p == oco_pasado and _t_queja <= 0.0:
				_t_queja = 2.5
				Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_empujado"), 1.4, oco_pasado.tamano.y)


func _mover_rena(delta: float) -> void:
	_t_rena -= delta
	match rena_estado:
		"buscando":
			# Sigue a Duna para recuperar los anteojos.
			_t_seguir -= delta
			if _t_seguir <= 0.0:
				_t_seguir = 0.3
				rena_pasado.ir_a(zona.duna.position + Vector2(0, 4))
		"yendo":
			if not rena_pasado.moviendose:
				rena_tiene_anteojos = true
				anteojos.visible = false
				anteojos.clickeable = false
				Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_encontro"), 1.4, rena_pasado.tamano.y)
				rena_estado = "volviendo"
				_t_rena = 2.5
		"bailando":
			if not rena_pasado.moviendose and fmod(_t_rena, 0.8) < delta:
				rena_pasado.saltar()
			if _t_rena <= 0.0:
				_apagar_tele()
				rena_estado = "volviendo"
				_t_rena = 0.0
		"volviendo":
			if _t_rena <= 0.0 and not rena_pasado.moviendose:
				if rena_pasado.position.distance_to(LUGAR_RENA) > 4.0:
					rena_pasado.velocidad = 60.0
					rena_pasado.ir_a(LUGAR_RENA)
				else:
					rena_estado = "charlando"
					rena_pasado.mirando = 1.0


func _mover_joaco(delta: float) -> void:
	_t_joaco -= delta
	match joaco_estado:
		"persiguiendo":
			if en_la_boca != sanguche:
				joaco_estado = "volviendo"
				return
			_gracia -= delta
			if _gracia > 0.0:
				return   # Duna tiene un segundo de ventaja para escaparse
			joaco.ir_a(zona.duna.position)
			if joaco.position.distance_to(zona.duna.position) < 9.0:
				# La alcanzó: se lo saca. No pasa nada: se puede volver a intentar.
				en_la_boca = null
				sanguche.visible = false
				joaco_tiene_sanguche = true
				joaco_estado = "volviendo"
				Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_recupera"), 1.4, joaco.tamano.y)
				Efectos.burbuja(zona.duna, "?", 1.0, zona.duna.tamano.y)
		"comiendo":
			if not joaco.moviendose and sanguche.visible:
				sanguche.visible = false
				sanguche.clickeable = false
				Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_come"), 1.6, joaco.tamano.y)
			if _t_joaco <= 0.0:
				joaco_tiene_sanguche = true
				joaco_estado = "volviendo"
		"volviendo":
			joaco.velocidad = 60.0
			if joaco.position.distance_to(LUGAR_JOACO) > 4.0:
				if not joaco.moviendose:
					joaco.ir_a(LUGAR_JOACO)
			else:
				joaco_estado = "charlando"
				joaco.mirando = -1.0


func _mover_facu(delta: float) -> void:
	_t_facu -= delta
	if _t_facu <= 0.0 and not facu.moviendose:
		_t_facu = randf_range(4.0, 7.0)
		facu.ir_a([Vector2(300, 112), Vector2(180, 130), Vector2(410, 120), Vector2(300, 240)].pick_random())


func _ver_cruce() -> void:
	if _enfriamiento > 0.0:
		return
	var distancia := oco_pasado.position.distance_to(rena_pasado.position)
	var joaco_cerca := joaco.position.distance_to(rena_pasado.position) < JOACO_ESTORBA
	if distancia > DISTANCIA_CRUCE:
		# Si está más o menos cerca, quieta y sin Joaco, Oco junta coraje y va.
		if distancia < DISTANCIA_CORAJE and not joaco_cerca and not oco_de_la_manga \
				and not rena_pasado.moviendose and rena_estado != "buscando" and not oco_pasado.moviendose:
			var lado := signf(oco_pasado.position.x - rena_pasado.position.x)
			if lado == 0.0:
				lado = 1.0
			oco_pasado.velocidad = 90.0
			oco_pasado.ir_a(rena_pasado.position + Vector2(lado * 16.0, 0))
			Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_coraje"), 1.2, oco_pasado.tamano.y)
			_enfriamiento = 1.0
		return
	if joaco_cerca:
		if _aviso_joaco <= 0.0:
			_aviso_joaco = 4.0
			Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_joaco_estorba"), 1.8, oco_pasado.tamano.y)
		return
	_cruce()


func _cruce() -> void:
	_en_cruce = true
	if oco_de_la_manga:
		_soltar_manga()
	rena_estado = "cruce"
	oco_pasado.frenar()
	rena_pasado.frenar()
	oco_pasado.mirando = signf(rena_pasado.position.x - oco_pasado.position.x)
	rena_pasado.mirando = -oco_pasado.mirando
	oco_pasado.queue_redraw()
	rena_pasado.queue_redraw()
	Sonido.efecto("ayuda")
	var numero: int = zona.cruces + 1
	await Guion.correr("facu/cruce_%d" % numero, self)
	_apagar_tele()
	_en_cruce = false
	_enfriamiento = 3.0
	await zona.sumar_cruce()
	if zona.flags.get("cerrando", false):
		return
	# Cada uno vuelve a lo suyo: Oco a su escondite, Rena con su grupo.
	rena_estado = "volviendo"
	_t_rena = 1.0
	oco_pasado.velocidad = 60.0
	oco_pasado.ir_a(ESCONDITE_OCO)


# --- Ayudas -------------------------------------------------------------------

## Mueve a alguien sin que atraviese muebles ni se salga del living.
func _mover(p: Personaje, cuanto: Vector2) -> void:
	p.position += cuanto
	_fuera_de_los_muebles(p)


func _fuera_de_los_muebles(p: Personaje) -> void:
	for r in obstaculos:
		var g := r.grow(3)
		if g.has_point(p.position):
			var izq := p.position.x - g.position.x
			var der := g.end.x - p.position.x
			var arr := p.position.y - g.position.y
			var aba := g.end.y - p.position.y
			var menor := minf(minf(izq, der), minf(arr, aba))
			if menor == izq: p.position.x = g.position.x
			elif menor == der: p.position.x = g.end.x
			elif menor == arr: p.position.y = g.position.y
			else: p.position.y = g.end.y
	p.position = Vector2(
		clampf(p.position.x, limites.position.x, limites.end.x),
		clampf(p.position.y, limites.position.y, limites.end.y))


func _mas_cercano(lista: Array) -> Personaje:
	var mejor: Personaje = lista[0]
	for p in lista:
		if p.position.distance_to(zona.duna.position) < mejor.position.distance_to(zona.duna.position):
			mejor = p
	return mejor


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 104), Color(0.96, 0.9, 0.78))         # pared
	draw_rect(Rect2(0, 98, 480, 6), Color(0.82, 0.7, 0.55))          # zócalo
	draw_rect(Rect2(0, 104, 480, 166), Color(0.78, 0.66, 0.52))      # piso
	for x in range(0, 481, 24):
		draw_line(Vector2(x, 104), Vector2(x, 270), Color(0, 0, 0, 0.04))
	# La tele sobre su mueble
	draw_rect(Rect2(44, 92, 72, 16), Color(0.5, 0.36, 0.26))
	draw_rect(Rect2(50, 56, 60, 36), Color(0.15, 0.15, 0.18))
	draw_rect(Rect2(53, 59, 54, 30), Color(0.95, 0.75, 0.4) if tele_prendida else Color(0.22, 0.24, 0.3))
	if tele_prendida:
		for i in 3:
			draw_string(ThemeDB.fallback_font, Vector2(58 + i * 16, 80 - (i % 2) * 6), "♪",
					HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.5, 0.25, 0.2))
	# El sillón
	draw_rect(Rect2(36, 140, 96, 14), Color(0.55, 0.42, 0.6))
	draw_rect(Rect2(36, 152, 96, 24), Color(0.62, 0.48, 0.68))
	draw_rect(Rect2(36, 148, 96, 28), Color(0.4, 0.3, 0.45), false, 1.0)
	# La mesa con la picada
	draw_rect(Rect2(300, 128, 130, 46), Color(0.6, 0.42, 0.28))
	draw_rect(Rect2(300, 128, 130, 46), Color(0.42, 0.28, 0.18), false, 1.5)
	for i in 5:
		draw_circle(Vector2(318 + i * 24, 148 + (i % 2) * 8), 5, Color(0.95, 0.85, 0.55))
	# La planta (el escondite de Oco)
	draw_rect(Rect2(254, 100, 16, 12), Color(0.7, 0.4, 0.3))
	for hoja in [Vector2(256, 86), Vector2(268, 84), Vector2(262, 76), Vector2(250, 92), Vector2(274, 92)]:
		draw_circle(hoja, 8, Color(0.35, 0.6, 0.35))
	# La puerta
	draw_rect(Rect2(434, 40, 36, 64), Color(0.62, 0.45, 0.32))
	draw_circle(Vector2(440, 74), 2, Color(0.9, 0.8, 0.4))


# --- Bot de prueba ------------------------------------------------------------

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("f01_living")

	# Cruce 1: sacar a Joaco del medio con el sánguche y arrear a Oco hasta Rena.
	await _bot_ir(joaco.position + Vector2(10, 4))
	_tocar_joaco()
	await z.bot_esperar(0.3)
	await z.bot_foto("f02_sanguche")
	await _bot_ir(Vector2(440, 252))
	soltar()
	await z.bot_esperar(1.0)
	await _bot_llevar_a_oco(rena_pasado)
	await z.bot_esperar(0.8)
	await z.bot_foto("f03_cruce_1")
	await _bot_esperar_cruce(1)

	# Cruce 2: los anteojos. Rena persigue a Duna; se los suelta al lado de Oco.
	while rena_estado != "charlando":
		await get_tree().process_frame
	await _bot_ir(rena_pasado.position + Vector2(-10, 4))
	_tocar_rena()
	await _bot_ir(oco_pasado.position + Vector2(-16, 8))
	await z.bot_foto("f04_anteojos")
	soltar()
	await _bot_esperar_cruce(2)

	# Cruce 3: la tele. Rena va a bailar; Oco, arreado hasta la tele.
	await z.bot_esperar(1.5)
	await _bot_ir(control.position + Vector2(0, 6))
	_agarrar_control()
	await _bot_ir(Vector2(200, 160))
	soltar()
	await z.bot_esperar(1.5)
	await z.bot_foto("f05_tele")
	await _bot_llevar_a_oco(rena_pasado)
	await _bot_esperar_cruce(3)
	print("[bot] facu: cruces=%d" % z.cruces)


func _bot_ir(destino: Vector2) -> void:
	zona.duna.ir_a(destino)
	var t := 0.0
	while is_inside_tree() and zona.duna.moviendose and t < 6.0:
		await get_tree().process_frame
		t += get_process_delta_time()


## Duna agarra a Oco de la manga y lo lleva hasta `hacia`.
func _bot_llevar_a_oco(hacia: Personaje) -> void:
	await _bot_ir(oco_pasado.position + Vector2(-12, 6))
	_tocar_oco()
	await zona.bot_foto("f03b_manga")
	await _bot_ir(hacia.position + Vector2(20, 0))
	if is_inside_tree():
		await zona.bot_esperar(1.5)


## Duna se pone del otro lado de Oco y camina hacia `hacia`, empujándolo, hasta que haya cruce.
func _bot_arrear(hacia: Personaje) -> void:
	for intento in 30:
		if _en_cruce or Dialogo.activo:
			return
		var dir := (hacia.position - oco_pasado.position).normalized()
		await _bot_ir(oco_pasado.position - dir * 16.0)
		await _bot_ir(oco_pasado.position + dir * 26.0)
	print("[bot] facu: no pude arrear a Oco")


func _bot_esperar_cruce(n: int) -> void:
	var t := 0.0
	while is_inside_tree() and zona.cruces < n and t < 40.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	if not is_inside_tree():
		return   # la zona ya terminó y se volvió al cuarto
	await zona.bot_esperar_libre()
	print("[bot] facu: cruce %d listo (%s)" % [n, "sí" if zona.cruces >= n else "NO"])
