extends "res://scripts/zonas/chaco_2/sala_colegio.gd"
## La colonia: después de la siesta, los chicos del pueblo vienen al colegio. Lo real (Oco, 20/12):
## había un grupo de niños (Oco) y uno de adolescentes (Rena); en el juego los dos están con los niños.
## El primer día les enseñaron a hacerse la señal de la cruz, y después jugaban a la mancha.
##
##   1. Los chicos llegan corriendo por el portón. Rena los junta en una ronda al lado del mástil.
##   2. La señal de la cruz (`senal.gd`).
##   2b. Las escondidas (`escondidas.gd`): los chicos y Oco se esconden; Rena los busca, también en el
##       cuarto de las mujeres (`cuarto.gd`).
##   3. La mancha, en dos rondas. Primero Rena la tiene y hay que tocar a todos (los más chiquitos son
##      lentos y los grandes se cansan). Después la tienen los chicos y Rena los esquiva 30 segundos
##      (Oco, 20/12). El que queda afuera se va gris a la fila de la galería. Nunca se pierde.
##      💡 Al final, los chicos lo manchan a Oco entre todos.
##   4. A la tardecita los chicos se van, y empieza la misa (`misa.gd`).

const Senal := preload("res://scripts/zonas/chaco_2/senal.gd")
const Escondidas := preload("res://scripts/zonas/chaco_2/escondidas.gd")
const CHICOS := 8
const TOCAR := 13.0                      ## a esta distancia, manchado
const VE_A_RENA := 85.0                  ## a esta distancia, el chico sale corriendo
const VEL_RENA := 125.0
const ESQUIVAR := 30.0                   ## segundos que hay que aguantar en la segunda ronda
const SUELTA_CADA := 3.5                 ## en la segunda ronda, cada tantos segundos sale un chico más
const PERSIGUEN := 0.85                ## en la segunda ronda corren un poco menos que en la primera
const ORDEN_SUELTA := [0, 4, 1, 5, 2, 6, 3, 7]   ## primero los grandes; los chiquitos (3 y 7) al final
const AFUERA := Color(0.5, 0.5, 0.6, 0.55)       ## los que quedaron afuera: grisecitos, en la fila
const FILA_X := 104.0                    ## la fila de la galería, donde esperan los que quedaron afuera
const FILA_Y := 132.0
const OCO_MIRA := Vector2(254, 146)      ## Oco mira la mancha desde la galería, al lado de la fila

var estado := "llegada"                  ## llegada, ronda, senal, escondidas, mancha, entre_rondas, esquivar, fin
var chicos: Array = []                   ## {p: Personaje, vel, manchado (= afuera en esta ronda), pensar}
var manchados := 0                       ## primera ronda: a cuántos manchó Rena
var tocada := 0                          ## segunda ronda: cuántas veces la mancharon a ella
var afuera := 0                          ## cuántos hay en la fila de la galería
var _t_mancha := 0.0
var _t_esquivar := 0.0
var _invulnerable := 0.0                 ## después de que la manchan, un ratito en que no la pueden tocar
var _seg_mostrados := -1
var _ronda: Bloque
var _escondidas = null


func construir() -> void:
	cargar_colegio()
	marcas["ronda"] = marcas.mastil + Vector2(70, 10)
	_ronda = bloque(marcas.ronda + Vector2(0, 8), Vector2(60, 30), Color(0, 0, 0, 0), "",
		Guion.texto("chaco_2/textos", "colonia_ronda"), _a_la_ronda)
	_ronda.visible = false


func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	zona.rena.velocidad = VEL_RENA
	if estado == "escondidas":
		# Vuelve del cuarto de las mujeres: los escondidos siguen escondidos; el perro la espera en la puerta.
		zona.mover_a_sala(zona.duna, self)
		zona.duna.visible = true
		zona.duna.position = punto_entrada(desde) + Vector2(14, 8)
		zona.duna.seguir_a = zona.rena
		return
	for p in [zona.duna, zona.oco]:
		zona.mover_a_sala(p, self)
		p.visible = true
		p.pose = ""
	zona.rena.position = Vector2(170, 150)
	zona.oco.position = Vector2(200, 148)
	zona.oco.seguir_a = zona.rena
	zona.duna.position = Vector2(150, 160)
	zona.duna.seguir_a = zona.rena
	zona.hud.ocultar_contador()
	if chicos.is_empty():
		_crear_chicos()


func punto_entrada(desde: String) -> Vector2:
	if desde == "cuarto" and _escondidas:
		return _escondidas.lugares.bano_mujeres.buscar + Vector2(0, 8)
	return Vector2(170, 150)


func _crear_chicos() -> void:
	var nombres := ["Un nene", "Una nena"]
	for i in CHICOS:
		var chiquito := i % 4 == 3                 # los más chiquitos (2-3 años) son lentos
		var p := personaje(marcas.entrada + Vector2(-30 - i * 10, (i % 3) * 8 - 8), Vector2(10, 14 if chiquito else 16),
			Color(0.6, 0.5, 0.45), nombres[i % 2])
		p.aspecto = "gente/chico_%02d" % (1 + i % 6)
		p.visible = false
		chicos.append({"p": p, "vel": (52.0 if chiquito else 78.0 + (i % 3) * 12.0), "manchado": false, "pensar": 0.0})


func despues_de_entrar(_desde: String) -> void:
	if estado == "llegada":
		await Guion.correr("chaco_2/colonia_llegada", self)
		await _llegan_los_chicos()
		estado = "ronda"
		_ronda.visible = true
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	match estado:
		"ronda":
			return Guion.texto("chaco_2/textos", "objetivo_ronda")
		"mancha":
			return Guion.texto("chaco_2/textos", "objetivo_mancha")
		"esquivar":
			return Guion.texto("chaco_2/textos", "objetivo_esquivar")
	return ""


func objetivo_olfato() -> Variant:
	if estado == "escondidas" and _escondidas:
		return _escondidas.objetivo_olfato()
	if estado == "ronda":
		return marcas.ronda
	if estado == "mancha":
		var cerca = _chico_mas_cercano()
		return cerca.p.position if cerca else null
	return null


## Los chicos entran corriendo por el portón.
func _llegan_los_chicos() -> void:
	for i in chicos.size():
		var c: Dictionary = chicos[i]
		c.p.visible = true
		c.p.velocidad = 110.0
		c.p.ir_a(Vector2(150 + (i % 4) * 26, 180 + (i / 4) * 22))
		await get_tree().create_timer(0.18).timeout
	await get_tree().create_timer(1.2).timeout


# --- La ronda y la señal de la cruz ------------------------------------------------------------

func _a_la_ronda() -> void:
	if estado != "ronda" or zona.bloqueado:
		return
	estado = "senal"
	_ronda.visible = false
	zona.hud.set_objetivo("")
	zona.bloqueado = true
	# Los chicos se sientan en ronda alrededor (de pie, mirando a Rena).
	for i in chicos.size():
		var a := TAU * i / chicos.size()
		chicos[i].p.ir_a(marcas.ronda + Vector2(cos(a) * 36, sin(a) * 16))
	zona.oco.seguir_a = null
	zona.oco.ir_a(marcas.ronda + Vector2(48, -10))
	await get_tree().create_timer(1.0).timeout
	for c in chicos:
		c.p.mirando = signf(zona.rena.position.x - c.p.position.x)
	await Guion.correr("chaco_2/senal_antes", self)
	var s := Senal.new()
	s.zona = zona
	zona.add_child(s)
	await s.terminado
	await Guion.correr("chaco_2/senal_despues", self)
	# Las escondidas.
	estado = "escondidas"
	_escondidas = Escondidas.new()
	_escondidas.sala = self
	_escondidas.cuarto = zona.salas.get("cuarto")
	zona.add_child(_escondidas)                 # en la zona: sigue andando cuando Rena entra al cuarto
	await _escondidas.jugar()
	await Guion.correr("chaco_2/escondidas_fin", self)
	_empezar_mancha()


# --- La mancha ---------------------------------------------------------------------------------
# Primera ronda: Rena la tiene y hay que tocar a todos. Segunda: la tienen los chicos y Rena los esquiva
# hasta que se acaba el tiempo. En las dos, el que ya quedó afuera se va a la fila de la galería, gris,
# para que se vea quién falta.

func _empezar_mancha() -> void:
	estado = "mancha"
	manchados = 0
	afuera = 0
	_t_mancha = 0.0
	zona.hud.etiqueta_contador = Guion.texto("chaco_2/textos", "contador_mancha")
	zona.hud.set_contador(0, CHICOS)
	zona.hud.set_objetivo(texto_objetivo())
	zona.oco.ir_a(OCO_MIRA)                    # Oco mira desde la galería y alienta
	zona.duna.seguir_a = zona.rena
	for c in chicos:
		c.p.velocidad = c.vel
	zona.bloqueado = false


func _process(delta: float) -> void:
	if estado == "mancha":
		_proceso_mancha(delta)
	elif estado == "esquivar":
		_proceso_esquivar(delta)


func _proceso_mancha(delta: float) -> void:
	_t_mancha += delta
	# Se cansan: con el tiempo corren cada vez menos (nunca se pierde).
	var cansancio := clampf(1.0 - _t_mancha / 70.0, 0.4, 1.0)
	var r: Vector2 = zona.rena.position
	for c in chicos:
		if c.manchado:
			continue
		var p: Personaje = c.p
		if p.position.distance_to(r) < TOCAR and not zona.bloqueado:
			_manchar(c)
			continue
		c.pensar -= delta
		if c.pensar > 0.0:
			continue
		c.pensar = 0.25
		p.velocidad = c.vel * cansancio
		var d := p.position - r
		if d.length() < VE_A_RENA:
			# Huye para el otro lado; si está contra una pared, se escapa de costado.
			var dir := d.normalized()
			var destino := p.position + dir * 60.0
			var adentro := _cancha()
			if not adentro.has_point(destino):
				var costado := Vector2(-dir.y, dir.x)
				if not adentro.has_point(p.position + costado * 60.0):
					costado = -costado
				destino = p.position + costado * 60.0 + dir * 10.0
			p.ir_a(destino)
		elif not p.moviendose and randf() < 0.3:
			p.ir_a(p.position + Vector2(randf_range(-40, 40), randf_range(-20, 20)))


## Donde se corre: el patio sin la fila de la galería.
func _cancha() -> Rect2:
	var a := limites.grow(-6)
	a.position.y = maxf(a.position.y, FILA_Y + 14.0)
	a.size.y = limites.end.y - 6.0 - a.position.y
	return a


func _manchar(c: Dictionary) -> void:
	c.manchado = true
	manchados += 1
	var p: Personaje = c.p
	p.frenar()
	p.saltar()
	Sonido.efecto("brillo", -6.0, 1.0 + manchados * 0.05)
	Efectos.burbuja(p, Guion.siguiente("chaco_2/mancha_tocado"), 1.2, 30.0)
	zona.hud.set_contador(manchados, CHICOS)
	_a_la_fila(c)
	if manchados >= CHICOS:
		_entre_rondas()


## El que quedó afuera se va a la fila de la galería, se pone gris y mira el partido.
func _a_la_fila(c: Dictionary) -> void:
	var p: Personaje = c.p
	var lugar := Vector2(FILA_X + afuera * 18.0, FILA_Y)
	afuera += 1
	p.velocidad = 80.0
	p.ir_a(lugar)
	p.llego.connect(func():
		if c.manchado:
			p.direccion = "abajo"
			p.queue_redraw(), CONNECT_ONE_SHOT)
	var tw: Tween = p.create_tween()
	tw.tween_property(p, "modulate", AFUERA, 0.5)


func _entre_rondas() -> void:
	estado = "entre_rondas"
	zona.bloqueado = true
	zona.rena.frenar()
	zona.hud.set_objetivo("")
	await get_tree().create_timer(1.2).timeout
	await Guion.correr("chaco_2/mancha_ronda_2", self)
	# Vuelven todos a la cancha, del otro lado.
	afuera = 0
	for i in chicos.size():
		var c: Dictionary = chicos[i]
		c.manchado = false
		c.pensar = 0.0
		var tw: Tween = c.p.create_tween()
		tw.tween_property(c.p, "modulate", Color.WHITE, 0.4)
		c.p.velocidad = 100.0
		c.p.ir_a(Vector2(300 + (i % 4) * 22, 196 + (i / 4) * 26))
	zona.rena.ir_a(Vector2(140, 226))
	await get_tree().create_timer(2.0).timeout
	for c in chicos:
		c.p.mirando = -1.0
		c.p.queue_redraw()
	await Guion.correr("chaco_2/esquivar_empieza", self)
	_empezar_esquivar()


func _empezar_esquivar() -> void:
	estado = "esquivar"
	tocada = 0
	_t_esquivar = 0.0
	_invulnerable = 0.0
	_seg_mostrados = -1
	zona.hud.set_objetivo(texto_objetivo())
	Sonido.efecto("brillo")
	zona.bloqueado = false


func _proceso_esquivar(delta: float) -> void:
	_t_esquivar += delta
	var quedan := maxi(0, ceili(ESQUIVAR - _t_esquivar))
	if quedan != _seg_mostrados:
		_seg_mostrados = quedan
		zona.hud.set_contador_texto("%s  %d" % [Guion.texto("chaco_2/textos", "contador_esquivar"), quedan])
	if _t_esquivar >= ESQUIVAR or tocada >= CHICOS:
		_fin_de_la_mancha()
		return
	if _invulnerable > 0.0:
		_invulnerable -= delta
		zona.rena.modulate.a = 1.0 if _invulnerable <= 0.0 or fmod(_invulnerable, 0.2) < 0.1 else 0.4
	var r: Vector2 = zona.rena.position
	# Salen de a poco: dos grandes al principio y uno más cada tanto.
	var sueltos := mini(CHICOS, 2 + int(_t_esquivar / SUELTA_CADA))
	for k in sueltos:
		var c: Dictionary = chicos[ORDEN_SUELTA[k]]
		if c.manchado:
			continue
		var p: Personaje = c.p
		if _invulnerable <= 0.0 and not zona.bloqueado and p.position.distance_to(r) < TOCAR:
			_te_manchan(c)
			continue
		c.pensar -= delta
		if c.pensar > 0.0:
			continue
		c.pensar = 0.2
		p.velocidad = c.vel * PERSIGUEN
		# Cada uno entra por su lado, así la rodean en vez de apilarse atrás de ella.
		var a := TAU * k / CHICOS
		var desvio := Vector2(cos(a), sin(a) * 0.6) * minf(28.0, p.position.distance_to(r) * 0.35)
		p.ir_a(r + desvio)


func _te_manchan(c: Dictionary) -> void:
	c.manchado = true
	tocada += 1
	_invulnerable = 2.0
	var p: Personaje = c.p
	p.frenar()
	p.saltar()
	zona.rena.saltar()
	Sonido.efecto("click", -2.0, 0.8)
	Efectos.burbuja(p, Guion.siguiente("chaco_2/mancha_te_manche"), 1.2, 30.0)
	_a_la_fila(c)


func _fin_de_la_mancha() -> void:
	estado = "fin"
	zona.bloqueado = true
	zona.rena.frenar()
	zona.rena.modulate.a = 1.0
	zona.hud.set_objetivo("")
	zona.hud.ocultar_contador()
	zona.flags["esquivo_todo"] = tocada == 0
	for c in chicos:
		c.p.frenar()
	Sonido.efecto("brillo")
	await get_tree().create_timer(0.8).timeout
	await Guion.correr("chaco_2/mancha_fin", self)
	await Guion.correr("chaco_2/colonia_fin", self)
	await zona.cambiar_sala("misa", "colonia")


## `[manchan_a_oco]`: todos los chicos corren a manchar a Oco.
func manchan_a_oco() -> void:
	var o: Vector2 = zona.oco.position
	for c in chicos:
		var tw: Tween = c.p.create_tween()
		tw.tween_property(c.p, "modulate", Color.WHITE, 0.3)
	for i in chicos.size():
		var a := TAU * i / chicos.size()
		chicos[i].p.velocidad = 120.0
		chicos[i].p.ir_a(o + Vector2(cos(a) * 16, sin(a) * 8 + 4))
	await get_tree().create_timer(1.3).timeout
	zona.oco.saltar()
	Efectos.burbuja(zona.oco, Guion.texto("chaco_2/textos", "oco_manchado"), 1.6, 44.0)
	for c in chicos:
		c.p.saltar()
	await get_tree().create_timer(1.6).timeout


## `[se_van_los_chicos]`: se vuelven a sus casas por el portón.
func se_van_los_chicos() -> void:
	for i in chicos.size():
		chicos[i].p.velocidad = 100.0
		chicos[i].p.ir_a(marcas.entrada + Vector2(-20, (i % 3) * 6))
	await get_tree().create_timer(2.5).timeout
	for c in chicos:
		c.p.visible = false


func _chico_mas_cercano():
	var mejor = null
	for c in chicos:
		if not c.manchado and (mejor == null or c.p.position.distance_to(zona.rena.position) < mejor.p.position.distance_to(zona.rena.position)):
			mejor = c
	return mejor


# --- Bot ---------------------------------------------------------------------------------------

func bot() -> void:
	var z = zona
	while estado == "llegada" and is_inside_tree():
		await get_tree().process_frame
	await z.bot_esperar_libre()
	await z.bot_foto("c2_01_colonia")
	z.click_en(marcas.ronda)
	while estado != "escondidas" and is_inside_tree():
		await get_tree().process_frame
	await _escondidas.bot()
	while estado != "mancha" and is_inside_tree():
		await get_tree().process_frame
	await z.bot_esperar(1.5)
	await z.bot_foto("c2_03_mancha")
	var foto_fila := false
	while estado == "mancha" and is_inside_tree():
		if manchados >= 4 and not foto_fila:
			foto_fila = true
			await z.bot_esperar(1.2)
			await z.bot_foto("c2_03a_fila")
		var c = _chico_mas_cercano()
		if c and not z.bloqueado:
			z.rena.ir_a(c.p.position)
		await z.bot_esperar(0.15)
	print("[bot] mancha: %d chicos en %.1f s" % [manchados, _t_mancha])
	while estado != "esquivar" and is_inside_tree():
		await get_tree().process_frame
	var foto_esquivar := false
	# Escapa para el lado contrario de los que la persiguen, tirando hacia el centro si está contra un borde.
	var cancha := _cancha().grow(-14)
	while estado == "esquivar" and is_inside_tree():
		if _t_esquivar > 8.0 and not foto_esquivar:
			foto_esquivar = true
			await z.bot_foto("c2_03b_esquivar")
		if not z.bloqueado:
			var r: Vector2 = z.rena.position
			var huir := (cancha.get_center() - r) * 0.008
			for c in chicos:
				if c.manchado or not c.p.visible:
					continue
				var d: Vector2 = r - c.p.position
				if d.length() < 110.0:
					huir += d.normalized() * (110.0 - d.length()) / 110.0
			if huir.length() > 0.01:
				var destino := r + huir.normalized() * 50.0
				destino.x = clampf(destino.x, cancha.position.x, cancha.end.x)
				destino.y = clampf(destino.y, cancha.position.y, cancha.end.y)
				z.rena.ir_a(destino)
		await z.bot_esperar(0.12)
	print("[bot] esquivar: la mancharon %d veces" % tocada)
