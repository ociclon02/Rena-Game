extends Sala
## El patio del campus: el centro de la zona de las rifas. Desde acá se entra al Aula 12, a la
## biblioteca y al buffet.
##
## Antes de la intro, Oco va de una persona a otra con el taco de rifas y todos lo esquivan; Rena
## se acerca a ver qué le pasa y él la "recluta".
##
## El patio está lleno de gente que pasa. A cada uno se le puede vender al paso (el medidor de
## `medidor.gd`). Hay de varios tipos:
##   - normal: frena si Rena se le acerca;
##   - apurado: no frena nunca, camina rápido y el medidor va más rápido (hay que perseguirlo);
##   - auriculares: no escucha nada. Si Duna ladra cerca (Q), se los saca un rato;
##   - pareja: compran una más.
## El que compró se va al rato y entra otro. Además: el grupo de estudio en el pasto, el de la
## fotocopiadora, alguien con hambre en el banco, la cartelera y el bebedero.

const MAX_CLIENTES := 6
const ZONA_PASEO := Rect2(40, 116, 400, 120)
const TIPOS := ["normal", "normal", "normal", "apurado", "apurado", "auriculares", "pareja"]
const PASTO := Rect2(26, 182, 150, 72)
const COLORES := [Color(0.85, 0.6, 0.35), Color(0.5, 0.7, 0.75), Color(0.7, 0.55, 0.8), Color(0.6, 0.75, 0.45),
		Color(0.9, 0.7, 0.5), Color(0.75, 0.45, 0.45), Color(0.45, 0.55, 0.8), Color(0.8, 0.8, 0.45)]

var puerta_aula: Bloque
var puerta_biblio: Bloque
var puerta_buffet: Bloque
var fotocopiador: Personaje
var hambriento: Personaje
var grupo: Array = []
var clientes: Array = []

var _t_nuevo := 3.0
var _en_venta: Personaje = null
var _quiere_ver_oco := false
var _en_intro := false
var _t_oco := 0.0
var _oco_victima: Personaje = null
var _pista_auriculares := false


func construir() -> void:
	limites = Rect2(20, 104, 440, 150)
	puerta_aula = bloque(Vector2(70, 96), Vector2(46, 62), Color(0.55, 0.4, 0.3), "AULA 12", "Aula 12", _entrar_aula)
	puerta_biblio = bloque(Vector2(172, 96), Vector2(46, 62), Color(0.42, 0.52, 0.38), "BIBLIO", "Biblioteca", _entrar_biblio)
	puerta_buffet = bloque(Vector2(300, 96), Vector2(46, 62), Color(0.75, 0.5, 0.3), "BUFFET", "Buffet", _entrar_buffet)
	var kiosco := bloque(Vector2(414, 100), Vector2(54, 44), Color(0.6, 0.65, 0.75), "FOTOCOPIAS", "Fotocopiadora",
			_fotocopias)
	kiosco.punto_llegada_relativo = Vector2(-10, 14)
	fotocopiador = personaje(Vector2(414, 116), Vector2(12, 21), Color(0.95, 0.8, 0.45), "El de la fotocopiadora",
			_fotocopias)
	fotocopiador.punto_llegada_relativo = Vector2(-16, 4)
	fotocopiador.mirando = -1.0
	var cartelera := bloque(Vector2(236, 60), Vector2(36, 24), Color(0.86, 0.74, 0.5), "", "Cartelera", _cartelera)
	cartelera.punto_llegada_relativo = Vector2(0, 50)
	var bebedero := bloque(Vector2(356, 100), Vector2(12, 16), Color(0.7, 0.8, 0.86), "", "Bebedero", _bebedero)
	bebedero.punto_llegada_relativo = Vector2(-14, 8)
	# El grupo de estudio, sentado en el pasto alrededor de los apuntes.
	bloque(Vector2(100, 214), Vector2(26, 10), Color(0.97, 0.97, 0.92), "", "Los apuntes del grupo", _grupo)
	var lugares := [Vector2(78, 208), Vector2(100, 200), Vector2(124, 208), Vector2(100, 228)]
	for i in lugares.size():
		var g := personaje(lugares[i], Vector2(12, 17), COLORES[(i + 3) % COLORES.size()], "Grupo de estudio", _grupo)
		g.mirando = 1.0 if i == 0 else (-1.0 if i == 2 else 0.0)
		g.punto_llegada_relativo = Vector2(0, 14)
		grupo.append(g)
	bloque(Vector2(330, 244), Vector2(60, 8), Color(0.55, 0.4, 0.3), "", "")   # el banco
	hambriento = personaje(Vector2(330, 238), Vector2(12, 18), Color(0.6, 0.6, 0.85), "Alguien con hambre", _hambriento)
	hambriento.punto_llegada_relativo = Vector2(-18, 4)
	for i in MAX_CLIENTES:
		_nuevo_cliente(false)
	marcas = {"centro": Vector2(240, 190), "salida": Vector2(470, 196), "entrada": Vector2(240, 250)}


func punto_entrada(desde: String) -> Vector2:
	match desde:
		"aula":
			return Vector2(70, 114)
		"biblioteca":
			return Vector2(172, 114)
		"buffet":
			return Vector2(300, 114)
		"final":
			return Vector2(240, 190)
	return Vector2(240, 248)


func al_entrar(desde: String) -> void:
	var oco: Personaje = zona.oco
	var duna: Personaje = zona.duna
	var oco_estaba_afuera := oco.get_parent() != mundo
	var duna_estaba_afuera := duna.get_parent() != mundo
	zona.mover_a_sala(duna, self)
	zona.mover_a_sala(oco, self)
	oco.visible = true
	var rena: Personaje = zona.rena
	if desde in ["inicio", "continuar"]:
		duna.position = rena.position + Vector2(-16, 4)
		oco.position = Vector2(300, 170) if not zona.flags.get("intro", false) else rena.position + Vector2(24, 4)
	else:
		if duna_estaba_afuera:
			duna.position = rena.position + Vector2(-14, 8)
		if oco_estaba_afuera:
			oco.position = rena.position + Vector2(22, 4)
	duna.seguir_a = rena
	if zona.flags.get("intro", false):
		oco.seguir_a = duna
		oco.velocidad = 140.0
	else:
		oco.seguir_a = null
		oco.velocidad = 110.0


func despues_de_entrar(desde: String) -> void:
	match desde:
		"aula":
			if zona.flags.get("aula_completa", false) and not zona.flags.get("reaccion_aula", false):
				zona.flags["reaccion_aula"] = true
				await Guion.correr("rifas/vuelta_del_aula", self, {"atrapada": zona.stats["atrapada"]})
		"biblioteca":
			if zona.flags.get("biblioteca_completa", false) and not zona.flags.get("reaccion_biblio", false):
				zona.flags["reaccion_biblio"] = true
				await Guion.correr("rifas/vuelta_de_la_biblio", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if not zona.flags.get("intro", false):
		return Guion.texto("rifas/textos", "objetivo_antes")
	return Guion.texto("rifas/textos", "objetivo_patio")


func objetivo_olfato() -> Variant:
	var f: Dictionary = zona.flags
	if not f.get("intro", false):
		return zona.oco.position
	var bolsillo: Array = zona.bolsillo
	if "medialuna" in bolsillo:
		return hambriento.punto_llegada() if not f.get("hambriento_completo", false) else zona.oco.position
	if "destapador" in bolsillo:
		return puerta_buffet.punto_llegada()
	if "resaltador" in bolsillo:
		return fotocopiador.punto_llegada()
	if not f.get("grupo_completo", false):
		return grupo[1].punto_llegada()
	if not f.get("aula_completa", false):
		return puerta_aula.punto_llegada()
	if not f.get("biblioteca_completa", false):
		return puerta_biblio.punto_llegada()
	if not f.get("buffet_completo", false):
		return puerta_buffet.punto_llegada()
	var c = cliente_para_el_bot(zona.rena.position)
	return c.position if c != null else null


## Al volver de una partida guardada: lo que ya pasó en el patio.
func restaurar() -> void:
	if zona.flags.get("grupo_completo", false):
		for g in grupo:
			zona._mostrar_rifa(g)
	if zona.flags.get("fotocopias_completo", false):
		zona._mostrar_rifa(fotocopiador)
	if zona.flags.get("hambriento_completo", false):
		zona._mostrar_rifa(hambriento)


# --- La intro: Oco vendiendo solo ---------------------------------------------------

## Click en Oco antes de la intro: Rena va hasta él.
func ir_a_ver_a_oco() -> void:
	_quiere_ver_oco = true
	zona.rena.ir_a(zona.oco.position + Vector2(-18, 4))


func _oco_vendiendo(delta: float) -> void:
	var oco: Personaje = zona.oco
	var rena: Personaje = zona.rena
	if rena.position.distance_to(oco.position) < 40.0 and (_quiere_ver_oco or not rena.moviendose):
		_intro()
		return
	if _quiere_ver_oco and not rena.moviendose:
		rena.ir_a(oco.position + Vector2(-18, 4))
	_t_oco -= delta
	if oco.moviendose or _t_oco > 0.0:
		return
	if _oco_victima != null and is_instance_valid(_oco_victima):
		# Llegó: el otro lo esquiva.
		Efectos.burbuja(oco, Guion.siguiente("rifas/oco_solo"), 1.4, oco.tamano.y)
		Efectos.burbuja(_oco_victima, Guion.siguiente("rifas/esquivan"), 1.4, _oco_victima.tamano.y)
		var lejos := (_oco_victima.position - oco.position).normalized() * 50.0
		_oco_victima.ir_a(_oco_victima.position + lejos)
		_oco_victima = null
		_t_oco = 1.3
		return
	_oco_victima = clientes.pick_random() if not clientes.is_empty() else null
	if _oco_victima != null:
		oco.ir_a(_oco_victima.position + Vector2(-14, 2))


func _intro() -> void:
	if _en_intro:
		return
	_en_intro = true
	_quiere_ver_oco = false
	zona.rena.frenar()
	zona.oco.frenar()
	await Guion.correr("rifas/intro", self)
	zona.oco.seguir_a = zona.duna
	zona.oco.velocidad = 140.0
	zona.hud.set_objetivo(texto_objetivo())
	zona._actualizar_reloj()
	_en_intro = false


func _antes_de_la_intro() -> bool:
	if zona.flags.get("intro", false):
		return false
	Efectos.burbuja(zona.rena, Guion.texto("rifas/textos", "antes_de_la_intro"), 1.8, zona.rena.tamano.y)
	return true


# --- La gente que pasa ------------------------------------------------------------

func _nuevo_cliente(desde_el_borde: bool) -> void:
	var tipo: String = TIPOS.pick_random()
	var tam := Vector2(20, 21) if tipo == "pareja" else Vector2(12, 20 + randi() % 4)
	var pos := Vector2(randf_range(ZONA_PASEO.position.x, ZONA_PASEO.end.x), randf_range(ZONA_PASEO.position.y, ZONA_PASEO.end.y))
	if desde_el_borde:
		pos = Vector2([limites.position.x, limites.end.x].pick_random(), randf_range(ZONA_PASEO.position.y, ZONA_PASEO.end.y))
	var c := personaje(pos, tam, COLORES.pick_random(), Guion.texto("rifas/textos", "cliente_" + tipo))
	c.clickeable = true
	c.al_click = _tocar_cliente.bind(c)
	clickeables.append(c)
	c.punto_llegada_relativo = Vector2(-14, 2)
	c.velocidad = {"apurado": 85.0, "pareja": 30.0, "auriculares": 40.0}.get(tipo, 36.0)
	c.set_meta("tipo", tipo)
	c.set_meta("espera", randf_range(0.0, 2.0))
	if tipo == "auriculares":
		var auris := Bloque.new()
		auris.tamano = Vector2(14, 4)
		auris.color = Color(0.2, 0.2, 0.25)
		auris.position = Vector2(0, -tam.y + 5)
		c.add_child(auris)
	if desde_el_borde:
		c.modulate.a = 0.0
		c.create_tween().tween_property(c, "modulate:a", 1.0, 0.5)
	clientes.append(c)


func _process(delta: float) -> void:
	if zona.sala_actual != self:
		return
	if not zona.flags.get("intro", false) and not _en_intro and not zona.bloqueado:
		_oco_vendiendo(delta)
	if Dialogo.activo or (zona.escenas_activas > 0):
		return
	for c in clientes.duplicate():
		if is_instance_valid(c):
			_mover_cliente(c, delta)
	_t_nuevo -= delta
	if _t_nuevo <= 0.0 and clientes.size() < MAX_CLIENTES:
		_t_nuevo = 3.5
		_nuevo_cliente(true)


func _mover_cliente(c: Personaje, delta: float) -> void:
	for k in ["enojado", "atento"]:
		if c.get_meta(k, 0.0) > 0.0:
			c.set_meta(k, c.get_meta(k) - delta)
			if k == "enojado" and c.get_meta(k) <= 0.0:
				c.modulate = Color.WHITE
	if c == _en_venta:
		return
	if c.get_meta("compro", false):
		# Compró: se queda un ratito y se va por el borde.
		if c.get_meta("saliendo", false):
			if not c.moviendose:
				clientes.erase(c)
				clickeables.erase(c)
				c.queue_free()
			return
		c.set_meta("espera", c.get_meta("espera") - delta)
		if c.get_meta("espera") <= 0.0:
			c.set_meta("saliendo", true)
			c.ir_a(Vector2(limites.end.x if c.position.x > 240 else limites.position.x, c.position.y))
		return
	var rena: Personaje = zona.rena
	if c.get_meta("tipo") != "apurado" and zona.flags.get("intro", false) \
			and rena.position.distance_to(c.position) < 34.0:
		if c.moviendose:
			c.frenar()
			c.mirando = signf(rena.position.x - c.position.x)
			c.queue_redraw()
		c.set_meta("espera", 1.0)
		return
	if c.moviendose:
		return
	c.set_meta("espera", c.get_meta("espera") - delta)
	if c.get_meta("espera") <= 0.0:
		c.set_meta("espera", randf_range(0.4, 2.5) if c.get_meta("tipo") != "apurado" else 0.2)
		c.ir_a(Vector2(randf_range(ZONA_PASEO.position.x, ZONA_PASEO.end.x),
				randf_range(ZONA_PASEO.position.y, ZONA_PASEO.end.y)))
		if c.get_meta("tipo") == "apurado" and randf() < 0.3:
			Efectos.burbuja(c, Guion.siguiente("rifas/apurado"), 1.2, c.tamano.y)


func _tocar_cliente(c: Personaje) -> void:
	if _antes_de_la_intro() or _en_venta != null or not is_instance_valid(c):
		return
	if c.get_meta("compro", false):
		Efectos.burbuja(c, Guion.texto("rifas/textos", "cliente_ya_compro"), 1.4, c.tamano.y)
		return
	if c.get_meta("enojado", 0.0) > 0.0:
		Efectos.burbuja(c, Guion.texto("rifas/textos", "cliente_enojado"), 1.4, c.tamano.y)
		return
	var rena: Personaje = zona.rena
	if rena.position.distance_to(c.position) > 44.0:
		# Se movió mientras Rena iba: lo sigue (unas veces; si no, se le escapó).
		var veces: int = c.get_meta("persecuciones", 0)
		if veces < 4:
			c.set_meta("persecuciones", veces + 1)
			zona.click_en(c.position + Vector2(0, -6))
		else:
			c.set_meta("persecuciones", 0)
			Efectos.burbuja(rena, Guion.texto("rifas/textos", "se_escapo"), 1.2, rena.tamano.y)
		return
	c.set_meta("persecuciones", 0)
	if c.get_meta("tipo") == "auriculares" and c.get_meta("atento", 0.0) <= 0.0:
		Efectos.burbuja(c, Guion.texto("rifas/textos", "auriculares"), 1.4, c.tamano.y)
		if not _pista_auriculares:
			_pista_auriculares = true
			zona.hud.aviso(Guion.texto("rifas/textos", "pista_auriculares"), 3.0)
		return
	_en_venta = c
	c.frenar()
	c.mirando = signf(rena.position.x - c.position.x)
	c.queue_redraw()
	var n: int = await zona.venta_al_paso(c, c.get_meta("tipo"))
	if not is_instance_valid(c):
		_en_venta = null
		return
	if n > 0:
		c.set_meta("compro", true)
		c.set_meta("espera", 3.0)
		zona._mostrar_rifa(c)
	else:
		c.set_meta("enojado", 10.0)
		c.modulate = Color(0.75, 0.75, 0.8)
	_en_venta = null


## La llama la zona cuando Duna ladra (Q): los que están cerca prestan atención (el de
## auriculares se los saca); el grupo de estudio se queja.
func duna_ladro() -> void:
	var duna: Personaje = zona.duna
	for c in clientes:
		if c.position.distance_to(duna.position) < 80.0:
			c.set_meta("atento", 8.0)
			c.saltar()
			if c.get_meta("tipo") == "auriculares" and not c.get_meta("compro", false):
				Efectos.burbuja(c, Guion.texto("rifas/textos", "auriculares_atento"), 1.4, c.tamano.y)
	if grupo[0].position.distance_to(duna.position) < 70.0:
		Efectos.burbuja(grupo[1], Guion.texto("rifas/textos", "grupo_shh"), 1.4, grupo[1].tamano.y)


func atento(c: Personaje) -> bool:
	return c.get_meta("atento", 0.0) > 0.0


## El cliente más cerca de `desde` que todavía puede comprar (lo usa el olfato y el bot).
func cliente_para_el_bot(desde: Vector2):
	var mejor = null
	for c in clientes:
		if not is_instance_valid(c) or c.get_meta("compro", false) or c.get_meta("enojado", 0.0) > 0.0:
			continue
		if mejor == null or c.position.distance_to(desde) < mejor.position.distance_to(desde):
			mejor = c
	return mejor


# --- El grupo, la fotocopiadora y el hambriento -------------------------------------

func _grupo() -> void:
	if _antes_de_la_intro():
		return
	if zona.flags.get("grupo_completo", false):
		Efectos.burbuja(grupo[1], Guion.siguiente("rifas/grupo_despues"), 1.8, grupo[1].tamano.y)
		return
	await Guion.correr("rifas/grupo", self)


## `[grupo_compra]` en el diálogo del grupo: compran cuatro y le dan el resaltador.
func grupo_compra() -> void:
	zona.flags["grupo_completo"] = true
	zona.vender(grupo[1], 4)
	for g in grupo:
		zona._mostrar_rifa(g)
	zona.guardar_en_bolsillo("resaltador")


func _fotocopias() -> void:
	if _antes_de_la_intro():
		return
	var f: Dictionary = zona.flags
	if f.get("fotocopias_completo", false):
		Efectos.burbuja(fotocopiador, Guion.siguiente("rifas/fotocopias_despues"), 1.8, fotocopiador.tamano.y)
	elif "resaltador" in zona.bolsillo:
		await Guion.correr("rifas/fotocopias_cambio", self)
	elif f.get("pedido_buffet", false):
		await Guion.correr("rifas/fotocopias_pedido", self)
	else:
		await Guion.correr("rifas/fotocopias_hola", self)


## `[fotocopias_cambio]`: el resaltador por el destapador (y le compra una).
func fotocopias_cambio() -> void:
	zona.flags["fotocopias_completo"] = true
	zona.sacar_del_bolsillo("resaltador")
	zona.vender(fotocopiador, 1)
	zona._mostrar_rifa(fotocopiador)
	zona.guardar_en_bolsillo("destapador")


func _hambriento() -> void:
	if _antes_de_la_intro():
		return
	if zona.flags.get("hambriento_completo", false):
		Efectos.burbuja(hambriento, Guion.texto("rifas/textos", "hambriento_feliz"), 1.6, hambriento.tamano.y)
	elif "medialuna" in zona.bolsillo:
		await Guion.correr("rifas/hambriento_medialuna", self)
	else:
		await Guion.correr("rifas/hambriento", self)


## `[hambriento_compra]`: la medialuna por dos rifas.
func hambriento_compra() -> void:
	zona.flags["hambriento_completo"] = true
	zona.sacar_del_bolsillo("medialuna")
	zona.vender(hambriento, 2)
	zona._mostrar_rifa(hambriento)


# --- Puertas y cosas -------------------------------------------------------------

func _entrar_aula() -> void:
	if _antes_de_la_intro():
		return
	if zona.flags.get("aula_completa", false):
		await Guion.correr("rifas/aula_ya_completa", self)
		return
	if not zona.flags.get("aula_tuto", false):
		zona.flags["aula_tuto"] = true
		await Guion.correr("rifas/aula_explicacion", self)
	zona.duna.seguir_a = null
	zona.oco.seguir_a = null
	zona.duna.ir_a(Vector2(46, 120))
	zona.oco.ir_a(Vector2(100, 116))
	zona.cambiar_sala("aula", "patio")


func _entrar_biblio() -> void:
	if _antes_de_la_intro():
		return
	if zona.flags.get("biblioteca_completa", false):
		await Guion.correr("rifas/biblio_ya_completa", self)
		return
	if not zona.flags.get("biblio_tuto", false):
		zona.flags["biblio_tuto"] = true
		await Guion.correr("rifas/biblio_explicacion", self)
	zona.oco.seguir_a = null
	zona.oco.ir_a(Vector2(206, 116))
	zona.cambiar_sala("biblioteca", "patio")


func _entrar_buffet() -> void:
	if _antes_de_la_intro():
		return
	zona.cambiar_sala("buffet", "patio")


func _cartelera() -> void:
	await Guion.correr("rifas/cartelera", self)


func _bebedero() -> void:
	await Guion.correr("rifas/bebedero", self)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 96), Color(0.86, 0.8, 0.72))           # el edificio
	for y in range(8, 92, 10):
		for x in range(0 if (y / 10) % 2 == 0 else -12, 480, 24):
			draw_rect(Rect2(x, y, 23, 9), Color(0.82, 0.74, 0.65), false, 1.0)
	draw_rect(Rect2(0, 90, 480, 6), Color(0.6, 0.55, 0.5))            # zócalo
	draw_rect(Rect2(0, 96, 480, 174), Color(0.84, 0.8, 0.72))         # las baldosas del patio
	for x in range(0, 481, 30):
		draw_line(Vector2(x, 96), Vector2(x, 270), Color(0, 0, 0, 0.05))
	for y in range(96, 271, 30):
		draw_line(Vector2(0, y), Vector2(480, y), Color(0, 0, 0, 0.05))
	draw_rect(PASTO, Color(0.55, 0.75, 0.45))                         # el pasto del grupo
	draw_rect(PASTO, Color(0.4, 0.6, 0.35), false, 1.0)
	for arbol in [Vector2(212, 250), Vector2(456, 200)]:              # unos árboles
		draw_rect(Rect2(arbol.x - 3, arbol.y - 14, 6, 14), Color(0.5, 0.35, 0.25))
		draw_circle(arbol + Vector2(0, -22), 13, Color(0.4, 0.62, 0.38))
	for x in [120, 236, 360]:                                          # ventanas
		if x != 236:
			draw_rect(Rect2(x - 14, 30, 28, 24), Color(0.7, 0.86, 0.96))
			draw_rect(Rect2(x - 14, 30, 28, 24), Color(0.5, 0.55, 0.65), false, 1.0)
