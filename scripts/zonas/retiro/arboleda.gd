extends SalaSigilo
## La arboleda, al fondo del parque: acá está Oco, acostado en el pasto con los ojos cerrados, atrás de
## unos arbustos. Hay un estanque con patos (si Duna se acerca, ¡CUAC!: sirve para distraer), un
## roncador (al lado de él no se oyen los pasos) y alguien que camina leyendo, de un lado al otro.
## Cuando Duna llega hasta Oco: llega la Rena de esa época, la patadita, la charla de la tarde
## (y "Rezar"), y se hace de noche.

const IMG_PATO := preload(ARTE + "pato.png")   ## 2 cuadros de 12×10: nadando / ¡CUAC!

var oco_pasado: Personaje
var rena_pasado: Personaje
var lector: Personaje

var _t_rena := 0.0


func construir() -> void:
	limites = Rect2(20, 104, 440, 152)
	entrada = Vector2(36, 190)
	siguiente = ""
	patos = Vector2(190, 132)
	arbol(Vector2(96, 132), 14.0)
	arbol(Vector2(300, 122), 14.0)
	arbol(Vector2(136, 236), 12.0)
	arbol(Vector2(372, 214), 12.0)
	arbusto(Rect2(418, 172, 22, 48))
	arbusto(Rect2(250, 150, 22, 14))
	pasto_alto(Rect2(256, 196, 44, 30))
	hojas.append(Rect2(280, 150, 40, 30))
	hojas.append(Rect2(150, 196, 40, 26))
	hojas.append(Rect2(330, 176, 34, 30))
	ramita(Vector2(164, 156))
	ramita(Vector2(216, 158))
	ramita(Vector2(306, 238))
	durmiente(Vector2(116, 178), "Alguien del GM", Color(0.7, 0.55, 0.8))
	durmiente(Vector2(336, 150), "Alguien del GM", Color(0.9, 0.7, 0.5))
	durmiente(Vector2(400, 128), "Alguien del GM", Color(0.6, 0.75, 0.45))
	roncador = personaje(Vector2(240, 204), Vector2(22, 9), Color(0.5, 0.6, 0.8), "Alguien del GM (ronca)")
	lector = vigia(Vector2(110, 246), "Alguien leyendo", Color(0.85, 0.6, 0.35), "va_y_viene",
			[Vector2(110, 246), Vector2(360, 246)], 22.0, 84.0)
	lector.set_meta("frases", "visto_lector")
	var pensando := vigia(Vector2(300, 112), "Alguien caminando y pensando", Color(0.55, 0.7, 0.85), "va_y_viene",
			[Vector2(300, 112), Vector2(300, 178)], 18.0, 80.0)
	pensando.set_meta("frases", "visto_pensando")
	oco_pasado = personaje(Vector2(452, 204), Vector2(22, 9), Color(0.36, 0.56, 0.9), "Oco")
	rena_pasado = personaje(Vector2(360, 112), Vector2(12, 22), Color(0.95, 0.55, 0.35), "Rena (la de esa época)")
	rena_pasado.velocidad = 20.0
	marcas = {"al_lado_de_oco": Vector2(440, 226), "al_lado_de_duna": Vector2(424, 230)}
	# El arte: el fondo de árboles y el estanque vienen en el fondo; los patos se dibujan aparte.
	fondo = preload(ARTE + "arboleda_fondo.png")
	capa("arboleda_pasto_alto_1", Vector2(255, 182), 226.0)
	capa("arboleda_arbusto_1", Vector2(416, 165), 220.0)
	capa("arboleda_arbusto_2", Vector2(248, 144), 164.0)
	capa("arboleda_arbol_1", Vector2(62, 67), 132.0)
	capa("arboleda_arbol_2", Vector2(266, 57), 122.0)
	capa("arboleda_arbol_3", Vector2(106, 177), 236.0)
	capa("arboleda_arbol_4", Vector2(342, 155), 214.0)
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, Ambiente.animadas("retiro/arboleda_fondo") + [{"tipo": "agua", "rect": Rect2(150, 112, 80, 28), "cantidad": 14}, {"tipo": "pajaros", "rect": Rect2(0, 4, 480, 20)}, {"tipo": "hojas", "rect": Rect2(130, 40, 100, 30), "color": Color("#e8913a"), "cantidad": 3}, {"tipo": "hojas", "rect": Rect2(370, 40, 70, 30), "color": Color("#e8913a"), "cantidad": 3}])

func objetivo_olfato() -> Variant:
	return oco_pasado.position


func texto_objetivo() -> String:
	return Guion.texto("retiro/textos", "objetivo_oco")


func _process(delta: float) -> void:
	super(delta)
	if zona.sala_actual != self or terminada or zona.bloqueado or Dialogo.activo:
		return
	# La Rena de esa época camina despacito por arriba, haciendo su desierto.
	_t_rena -= delta
	if _t_rena <= 0.0 and not rena_pasado.moviendose:
		_t_rena = randf_range(2.0, 4.0)
		rena_pasado.ir_a(Vector2(randf_range(330, 440), randf_range(108, 118)))
	if zona.duna.position.distance_to(oco_pasado.position) < 22.0 and not _descubriendo:
		_encontrado()


func _encontrado() -> void:
	terminada = true
	zona.bloqueado = true
	var duna: Personaje = zona.duna
	duna.frenar()
	duna.saltar()
	Efectos.burbuja(duna, "<3", 1.2, duna.tamano.y)
	Sonido.efecto("brillo")
	await Guion.correr("retiro/encontrado", self)
	await Guion.correr("retiro/tarde", self)
	zona.flags["encontrado"] = true
	zona.cambiar_sala("noche", "tarde")


## `[patadita]` en la escena: la barrita de fuerza. Muy suave, no se despierta (se prueba otra vez);
## muy fuerte, "¡AY!"; justa, abre los ojos y la ve.
func patadita() -> void:
	var intentos := 0
	while true:
		intentos += 1
		if zona.es_bot and intentos == 1:
			get_tree().create_timer(0.3).timeout.connect(zona.bot_foto.bind("r06b_patadita"))
		var r: String = await Patadita.jugar(zona)
		if r == "suave" and intentos < 3:
			await Guion.correr("retiro/patadita_suave", self)
			continue
		zona.flags["patadita_fuerte"] = r == "fuerte"
		oco_pasado.tamano = Vector2(12, 18)    # se sienta
		oco_pasado.pose = "sentado_derecha"
		oco_pasado.mirando = -1.0              # mirándola a ella
		oco_pasado.saltar()
		if r == "fuerte":
			Efectos.temblor(zona, 3.0, 0.25)
		return


## `[atardecer]`: la luz se va poniendo naranja.
func atardecer() -> void:
	var tw := create_tween()
	tw.tween_property(self, "modulate", Color(1.0, 0.8, 0.62), 2.5)
	await tw.finished
	await zona.bot_foto("r06c_tarde")


## Los patos en el estanque: nadan meciéndose, y justo después de un ¡CUAC! abren el pico.
func dibujar_fondo() -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var cuac := _t_patos > 3.2
	for k in 3:
		var p := patos + Vector2(-14 + k * 12, 2 + (k % 2) * 3)
		p.x += round(sin(t * 0.7 + k * 2.0) * 1.5)
		var cuadro := 1 if cuac else 0
		draw_texture_rect_region(IMG_PATO, Rect2((p - Vector2(6, 8)).round(), Vector2(12, 10)),
				Rect2(cuadro * 12, 0, 12, 10))
