extends "res://scripts/zonas/chaco_2/sala_colegio.gd"
## La colonia: después de la siesta, los chicos del pueblo vienen al colegio. Lo real (Oco, 20/12):
## había un grupo de niños (Oco) y uno de adolescentes (Rena); en el juego los dos están con los niños.
## El primer día les enseñaron a hacerse la señal de la cruz, y después jugaban a la mancha.
##
##   1. Los chicos llegan corriendo por el portón. Rena los junta en una ronda al lado del mástil.
##   2. La señal de la cruz (`senal.gd`).
##   3. La mancha: Rena es la mancha y hay que tocar a todos. Los más chiquitos son lentos y los grandes
##      se cansan; nunca se pierde. 💡 Al final, los chicos lo manchan a Oco entre todos.
##   4. A la tardecita los chicos se van, y empieza la misa (`misa.gd`).

const Senal := preload("res://scripts/zonas/chaco_2/senal.gd")
const CHICOS := 8
const TOCAR := 13.0                      ## a esta distancia, manchado
const VE_A_RENA := 85.0                  ## a esta distancia, el chico sale corriendo
const VEL_RENA := 125.0

var estado := "llegada"                  ## llegada, ronda, senal, mancha, fin
var chicos: Array = []                   ## {p: Personaje, vel, manchado, pensar}
var manchados := 0
var _t_mancha := 0.0
var _ronda: Bloque


func construir() -> void:
	cargar_colegio()
	marcas["ronda"] = marcas.mastil + Vector2(70, 10)
	_ronda = bloque(marcas.ronda + Vector2(0, 8), Vector2(60, 30), Color(0, 0, 0, 0), "",
		Guion.texto("chaco_2/textos", "colonia_ronda"), _a_la_ronda)
	_ronda.visible = false


func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	zona.rena.velocidad = VEL_RENA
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


func punto_entrada(_desde: String) -> Vector2:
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
	return ""


func objetivo_olfato() -> Variant:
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
	_empezar_mancha()


# --- La mancha ---------------------------------------------------------------------------------

func _empezar_mancha() -> void:
	estado = "mancha"
	manchados = 0
	_t_mancha = 0.0
	zona.hud.etiqueta_contador = Guion.texto("chaco_2/textos", "contador_mancha")
	zona.hud.set_contador(0, CHICOS)
	zona.hud.set_objetivo(texto_objetivo())
	zona.oco.ir_a(marcas.puerta_mujeres + Vector2(20, 24))     # Oco mira desde la galería y alienta
	zona.duna.seguir_a = zona.rena
	for c in chicos:
		c.p.velocidad = c.vel
	zona.bloqueado = false


func _process(delta: float) -> void:
	if estado != "mancha":
		return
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
			var adentro := limites.grow(-6)
			if not adentro.has_point(destino):
				var costado := Vector2(-dir.y, dir.x)
				if not adentro.has_point(p.position + costado * 60.0):
					costado = -costado
				destino = p.position + costado * 60.0 + dir * 10.0
			p.ir_a(destino)
		elif not p.moviendose and randf() < 0.3:
			p.ir_a(p.position + Vector2(randf_range(-40, 40), randf_range(-20, 20)))


func _manchar(c: Dictionary) -> void:
	c.manchado = true
	manchados += 1
	var p: Personaje = c.p
	p.frenar()
	p.saltar()
	Sonido.efecto("brillo", -6.0, 1.0 + manchados * 0.05)
	Efectos.burbuja(p, Guion.siguiente("chaco_2/mancha_tocado"), 1.2, 30.0)
	zona.hud.set_contador(manchados, CHICOS)
	# Se va a mirar a la galería, al lado de Oco.
	p.velocidad = 70.0
	p.ir_a(Vector2(clampf(150 + manchados * 22, 30, 450), 150 + (manchados % 2) * 6))
	if manchados >= CHICOS:
		_fin_de_la_mancha()


func _fin_de_la_mancha() -> void:
	estado = "fin"
	zona.bloqueado = true
	zona.rena.frenar()
	zona.hud.set_objetivo("")
	await get_tree().create_timer(0.8).timeout
	await Guion.correr("chaco_2/mancha_fin", self)
	zona.hud.ocultar_contador()
	await Guion.correr("chaco_2/colonia_fin", self)
	await zona.cambiar_sala("misa", "colonia")


## `[manchan_a_oco]`: todos los chicos corren a manchar a Oco.
func manchan_a_oco() -> void:
	var o: Vector2 = zona.oco.position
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
	while estado != "mancha" and is_inside_tree():
		await get_tree().process_frame
	await z.bot_esperar(1.5)
	await z.bot_foto("c2_03_mancha")
	while estado == "mancha" and is_inside_tree():
		var c = _chico_mas_cercano()
		if c and not z.bloqueado:
			z.rena.ir_a(c.p.position)
		await z.bot_esperar(0.15)
	print("[bot] mancha: %d chicos en %.1f s" % [manchados, _t_mancha])
