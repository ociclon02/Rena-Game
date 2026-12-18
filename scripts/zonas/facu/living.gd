extends Sala
## El living de Facu (en cajas grises). La jugadora maneja a Duna, que:
##   - EMPUJA a la gente al chocarla (sirve para "arrear" a Oco, que es tímido y no se acerca solo),
##   - LADRA (asusta a los que están cerca y los corre un poco),
##   - AGARRA y SUELTA cosas con la boca, y a Oco de la manga (lo arrastra, aunque él proteste).
##
## Un CRUCE pasa cuando el Oco de esa época y la Rena de esa época quedan cerca, y ni Joaco (que siempre
## está charlando con ella) ni Facu (que vive interrumpiendo) están encima. Si quedan "más o menos"
## cerca y Joaco no está, Oco junta coraje y se acerca solo (para que no haga falta precisión).
##
## Las travesuras (hay más que cruces: la jugadora elige):
##   - el sánguche de Joaco: Joaco persigue a Duna; donde lo suelte, ahí se queda comiendo.
##   - los anteojos de Rena: Rena persigue a Duna; donde los suelte, ahí va a buscarlos.
##   - el control de la tele: se prende una canción y Rena va a bailar frente a la tele.
##   - la picada: Duna la tira donde quiera; los que están cerca (Rena y Oco incluidos) se agachan a
##     juntar las papas, uno al lado del otro. Joaco no se agacha. Facu va a la cocina a buscar más.
##   - el sillón: Duna se sube y ladra hasta que se levantan todos. Rena se sienta… y Joaco al lado.
##     Otro ladrido y Joaco se va ofendido (Rena se ríe y se queda). Si queda el lugar, Oco se sienta.
##   - los globos: Duna revienta uno. Joaco les tiene pánico: se va a esconder a un rincón un rato.
##   - la guitarra: Duna se la lleva a alguien y ese alguien toca. Si es Oco, Rena va a escucharlo.
##     Si es otro, se arma una ronda (con Joaco cantando al lado de Rena, claro).
##   - Oco de la manga.
## Hay reto si Duna se queda arriba de la mesa (la bajan con cariño; se puede volver a subir).
##
## En cada cruce, "Operación Conquista" (conquista.gd). Al tercero, la foto del GM: Duna tiene
## 10 segundos para reacomodar la fila empujando gente hasta que Oco quede al lado de Rena.
## La gente no atraviesa los muebles; Duna sí (pasa por abajo de todo).

const DISTANCIA_CRUCE := 32.0
const DISTANCIA_CORAJE := 70.0       ## a esta distancia, si Joaco no está, Oco se anima y se acerca solo
const GRACIA_SANGUCHE := 1.2         ## segundos de ventaja de Duna después de robar el sánguche
const JOACO_ESTORBA := 42.0          ## si Joaco está así de cerca de Rena, no hay cruce
const FACU_ESTORBA := 30.0           ## ni si está Facu encima, ofreciendo Coca
const CHOQUE := 13.0                 ## distancia a la que Duna empuja a alguien
const RADIO_LADRIDO := 70.0
const RADIO_PICADA := 150.0          ## Rena y Oco vienen a juntar papas desde esta distancia
const RADIO_PICADA_GM := 110.0
const RADIO_GLOBO := 80.0            ## los que se asustan con el ¡pum!
const MIEDO_JOACO := 140.0           ## Joaco huye de los globos desde mucho más lejos
const RADIO_GUITARRA := 34.0         ## la guitarra la toca el que esté así de cerca de donde cae
const SEGUNDOS_CONQUISTA := 10.0
const SEGUNDOS_FOTO := 10.0

const ESCONDITE_OCO := Vector2(278, 120)
const LUGAR_RENA := Vector2(212, 224)
const LUGAR_JOACO := Vector2(236, 220)
const FRENTE_TELE := Vector2(152, 126)
const LUGAR_CONTROL := Vector2(126, 160)
const LUGAR_PICADA := Vector2(314, 136)
const LUGAR_GUITARRA := Vector2(226, 114)
const LUGAR_GLOBOS := Vector2(184, 108)
const RINCON_JOACO := Vector2(446, 252)
const COCINA := Vector2(446, 112)
const ASIENTOS := [Vector2(60, 168), Vector2(84, 168), Vector2(108, 168)]
const FUERA_DEL_SILLON := [Vector2(164, 192), Vector2(150, 230)]
const SILLON := Rect2(36, 148, 96, 28)
const MESA := Rect2(300, 128, 130, 46)
const FILA_X := 40.0
const FILA_Y := 204.0
const FILA_PASO := 20.0
const ENCUADRE_FOTO := Rect2(16, 106, 256, 144)   ## lo que sale en la foto (16:9)
## Los del GM que están en el cumple (además de Joaco). El 0 es el que se quiere poner en el medio
## de la foto; el 3 y el 4 empiezan sentados en el sillón.
const NOMBRES_GM := ["Cata", "Valentín", "Mori", "Santi", "Nico", "Tete", "Tomi"]

var oco_pasado: Personaje
var rena_pasado: Personaje
var joaco: Personaje
var facu: Personaje
var gm: Array = []
var empujables: Array = []
var obstaculos: Array[Rect2] = [
	Rect2(44, 92, 72, 16),     # mueble de la tele
	SILLON,
	MESA,
	Rect2(254, 100, 16, 12),   # maceta
]

var control: Bloque
var anteojos: Bloque
var sanguche: Bloque
var picada: Bloque
var guitarra: Bloque
var globos: Bloque
var globo: Bloque
var sillon: Bloque
var papas: Array = []
var en_la_boca: Bloque = null

var rena_estado := "charlando"   ## charlando · buscando · yendo · bailando · juntando · sentada · escuchando · volviendo · cruce
var joaco_estado := "charlando"  ## charlando · persiguiendo · comiendo · sentado · escondido · ronda · tocando · volviendo
var oco_estado := "libre"        ## libre · juntando · tocando · sentado
var facu_estado := "paseando"    ## paseando · cocina
var rena_tiene_anteojos := true
var joaco_tiene_sanguche := true
var tele_prendida := false
var picada_en_mesa := true
var guitarrista: Personaje = null
var oco_de_la_manga := false

var asientos: Array = [null, null, null]   ## quién está sentado (o yendo a sentarse) en cada lugar del sillón
var sin_muebles: Array = []                ## los que están en el sillón: no los saca la regla de los muebles
var agachados: Array = []                  ## juntando papas
var tareas := {}                           ## alguien del GM -> segundos que le faltan para volver a lo suyo
var casa := {}                             ## alguien del GM -> dónde vuelve
var asiento_de := {}                       ## los del GM que vuelven al sillón

var _t_rena := 0.0
var _t_joaco := 0.0
var _t_oco := 0.0
var _t_facu := 0.0
var _t_tele := 0.0
var _t_guitarra := 0.0
var _t_nota := 0.0
var _t_globos := 0.0
var _t_papa := 0.0
var _t_mesa := 0.0
var _t_coca := 0.0
var _t_queja := 0.0
var _t_seguir := 0.0
var _enfriamiento := 0.0
var _aviso_joaco := 0.0
var _en_cruce := false
var _gracia := 0.0

# La foto del GM
var _en_foto := false
var _foto_corriendo := false
var fila: Array = []
var _t_foto := 0.0
var _t_joaco_foto := 0.0
var _t_colado := 0.0
var _empujado := {}
var _duna_antes := Vector2.ZERO
var _cuenta: Label
var _capa_cuenta: CanvasLayer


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
	var colores := [Color(0.7, 0.55, 0.8), Color(0.5, 0.65, 0.85), Color(0.9, 0.6, 0.6),
			Color(0.6, 0.8, 0.75), Color(0.8, 0.65, 0.5), Color(0.95, 0.75, 0.55), Color(0.55, 0.55, 0.75)]
	var lugares := [Vector2(326, 200), Vector2(352, 204), Vector2(390, 196), ASIENTOS[0], ASIENTOS[2],
			Vector2(160, 218), Vector2(404, 238)]
	for i in NOMBRES_GM.size():
		var g := personaje(lugares[i], Vector2(12, 20 + i % 3), colores[i], NOMBRES_GM[i] + " (del GM)",
				_hablar.bind("gm"))
		g.mirando = 1.0 if i % 2 == 0 else -1.0
		casa[g] = lugares[i]
		gm.append(g)
	# Dos del GM empiezan sentados en las puntas del sillón: no quedan dos lugares juntos.
	asiento_de = {gm[3]: 0, gm[4]: 2}
	_sentar(gm[3], 0)
	_sentar(gm[4], 2)
	gm[3].position = ASIENTOS[0]
	gm[4].position = ASIENTOS[2]
	empujables = [oco_pasado, rena_pasado, joaco, facu] + gm
	for p in empujables:
		p.velocidad = 70.0

	sillon = bloque(Vector2(84, 176), SILLON.size, Color(0, 0, 0, 0), "", "El sillón", _tocar_sillon)
	sillon.punto_llegada_relativo = Vector2(0, 12)
	control = bloque(LUGAR_CONTROL, Vector2(10, 4), Color(0.2, 0.2, 0.25), "", "Control de la tele", _agarrar_control)
	anteojos = bloque(Vector2.ZERO, Vector2(9, 3), Color(1.0, 0.82, 0.2), "", "Los anteojos de Rena", _agarrar.bind("anteojos"))
	anteojos.visible = false
	sanguche = bloque(Vector2.ZERO, Vector2(9, 5), Color(0.92, 0.78, 0.5), "", "El sánguche de Joaco", _agarrar.bind("sanguche"))
	sanguche.visible = false
	picada = bloque(LUGAR_PICADA, Vector2(16, 6), Color(0.85, 0.55, 0.3), "", "La picada", _agarrar_picada)
	picada.punto_llegada_relativo = Vector2(0, 44)   # se agarra desde abajo de la mesa
	guitarra = bloque(LUGAR_GUITARRA, Vector2(9, 24), Color(0.72, 0.45, 0.22), "", "La guitarra", _agarrar_guitarra)
	globos = bloque(LUGAR_GLOBOS, Vector2(24, 50), Color(0, 0, 0, 0), "", "Los globos", _agarrar_globo)
	globo = bloque(Vector2.ZERO, Vector2(9, 11), Color(0.92, 0.3, 0.38))
	globo.visible = false
	marcas = {"escondite": ESCONDITE_OCO, "tele": FRENTE_TELE, "puerta": Vector2(440, 180),
			"sillon": Vector2(84, 190), "mesa": Vector2(364, 186)}


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(432, 214)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = Vector2(404, 222)
	zona.rena.mirando = -1.0


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("llegada", false):
		await Guion.correr("facu/llegada", self)


func texto_objetivo() -> String:
	return Guion.texto("facu/textos", "objetivo_foto" if _en_foto else "objetivo")


func objetivo_olfato() -> Variant:
	if _en_foto:
		return oco_pasado.position
	if en_la_boca != null:
		return oco_pasado.position if en_la_boca in [anteojos, guitarra] else Vector2(300, 190)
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
	if _en_foto:
		return
	if oco_de_la_manga:
		_soltar_manga()
		return
	if en_la_boca != null:
		_hablar("oco")
		return
	if oco_estado == "tocando":
		Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_no_interrumpas"), 1.4, oco_pasado.tamano.y)
		return
	_levantar(oco_pasado)
	_desagachar(oco_pasado)
	oco_estado = "libre"
	oco_de_la_manga = true
	oco_pasado.seguir_a = zona.duna
	oco_pasado.distancia_seguir = 12.0
	oco_pasado.velocidad = 150.0
	zona.duna.saltar()
	Sonido.efecto("pop")
	Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_manga"), 1.4, oco_pasado.tamano.y)
	_travesura("manga")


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


func _agarrar_picada() -> void:
	if en_la_boca == null and picada_en_mesa:
		picada_en_mesa = false
		_a_la_boca(picada)


func _agarrar_guitarra() -> void:
	if en_la_boca == null and guitarrista == null:
		_a_la_boca(guitarra)
		zona.duna.velocidad = 105.0   # pesa
		Efectos.burbuja(zona.duna, Guion.texto("facu/textos", "duna_guitarra"), 1.0, zona.duna.tamano.y)


func _agarrar_globo() -> void:
	if en_la_boca == null and _t_globos <= 0.0:
		_a_la_boca(globo)
		queue_redraw()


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
	elif item == picada:
		_tirar_picada(item.position)
	elif item == guitarra:
		_soltar_guitarra(item.position)
	elif item == globo:
		_reventar_globo(item.position)


func _tocar_rena() -> void:
	if _en_foto:
		return
	if rena_tiene_anteojos and en_la_boca == null and rena_estado in ["charlando", "volviendo", "sentada", "escuchando", "bailando"]:
		_levantar(rena_pasado)
		_desagachar(rena_pasado)
		rena_tiene_anteojos = false
		_a_la_boca(anteojos)
		rena_estado = "buscando"
		rena_pasado.velocidad = 55.0
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_anteojos"), 1.6, rena_pasado.tamano.y)
		_travesura("anteojos")
	else:
		_hablar("rena")


func _tocar_joaco() -> void:
	if _en_foto:
		return
	if joaco_tiene_sanguche and en_la_boca == null and joaco_estado in ["charlando", "volviendo", "sentado", "ronda"]:
		_levantar(joaco)
		joaco_tiene_sanguche = false
		_a_la_boca(sanguche)
		joaco_estado = "persiguiendo"
		joaco.velocidad = 85.0
		_gracia = GRACIA_SANGUCHE
		Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_sanguche"), 1.6, joaco.tamano.y)
		_travesura("sanguche")
	else:
		_hablar("joaco")


func _hablar(quien: String) -> void:
	var p: Personaje = {"oco": oco_pasado, "rena": rena_pasado, "joaco": joaco, "facu": facu}.get(quien, null)
	if p == null:
		p = _mas_cercano(gm)
	Efectos.burbuja(p, Guion.siguiente("facu/charla_" + quien), 1.8, p.tamano.y)


## La llama la zona cuando Duna ladra: asusta y corre un poco a los que están cerca.
## Arriba del sillón, es la travesura del sillón.
func duna_ladro() -> void:
	if _en_foto:
		for p in fila:
			if p.position.distance_to(zona.duna.position) < 40.0:
				p.saltar()
		return
	if SILLON.grow(4).has_point(zona.duna.position):
		_ladrido_en_sillon()
	for p in empujables:
		if not p.visible or p in sin_muebles:
			continue
		var d: Vector2 = p.position - zona.duna.position
		if d.length() < RADIO_LADRIDO:
			var lejos := d.normalized() if d.length() > 0.1 else Vector2.RIGHT
			_mover(p, lejos * (RADIO_LADRIDO - d.length()) * 0.45)
			p.saltar()
	if oco_pasado.position.distance_to(zona.duna.position) < RADIO_LADRIDO:
		Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_susto"), 1.2, oco_pasado.tamano.y)


# --- El sillón ----------------------------------------------------------------

## Espacio (o click) en el sillón: Duna se sube de un salto y ladra.
func _tocar_sillon() -> void:
	var duna: Personaje = zona.duna
	duna.position = Vector2(clampf(duna.position.x, SILLON.position.x + 8, SILLON.end.x - 8), SILLON.get_center().y)
	duna.frenar()
	zona.ladrar()


func _ladrido_en_sillon() -> void:
	var se_fue_alguien := false
	for i in 3:
		var p = asientos[i]
		if p == null:
			continue
		if p == rena_pasado:
			Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_risa"), 1.4, rena_pasado.tamano.y)
			continue
		se_fue_alguien = true
		_levantar(p)
		if p == joaco:
			joaco_estado = "volviendo"
			Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_maleducado"), 1.6, joaco.tamano.y)
		elif p == oco_pasado:
			oco_estado = "libre"
		else:
			tareas[p] = 18.0
			p.ir_a(FUERA_DEL_SILLON[i % 2])
			Efectos.burbuja(p, Guion.siguiente("facu/gm_sillon"), 1.4, p.tamano.y)
	if se_fue_alguien:
		_travesura("sillon")
	if asientos[1] == null and _rena_libre() and rena_estado != "sentada":
		await get_tree().create_timer(0.5).timeout
		_rena_se_sienta()


func _rena_se_sienta() -> void:
	if not is_inside_tree() or _en_cruce or _en_foto or asientos[1] != null:
		return
	_rena_va("sentada", ASIENTOS[1], 20.0, 75.0, "rena_sillon")
	_sentar(rena_pasado, 1)
	# Joaco no la deja sola ni un segundo.
	if joaco_estado == "charlando" and asientos[2] == null:
		joaco_estado = "sentado"
		joaco.velocidad = 75.0
		_sentar(joaco, 2)
		Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_me_siento"), 1.6, joaco.tamano.y)


## Lo anota en el lugar `i` del sillón y lo manda a sentarse.
func _sentar(p: Personaje, i: int) -> void:
	_levantar(p)
	asientos[i] = p
	if p not in sin_muebles:
		sin_muebles.append(p)
	p.ir_a(ASIENTOS[i])


func _levantar(p: Personaje) -> void:
	var i := asientos.find(p)
	if i < 0:
		return
	asientos[i] = null
	sin_muebles.erase(p)
	p.scale = Vector2.ONE
	if SILLON.grow(3).has_point(p.position):
		p.position.y = SILLON.end.y + 6.0
		p.frenar()


# --- La picada ----------------------------------------------------------------

func _tirar_picada(donde: Vector2) -> void:
	picada.visible = false
	picada.clickeable = false
	Efectos.temblor(self, 2.0, 0.2)
	for i in 8:
		var a := randf() * TAU
		var r := randf_range(4.0, 20.0)
		var papa := bloque(donde + Vector2(cos(a), sin(a) * 0.6) * r, Vector2(4, 3), Color(0.98, 0.84, 0.38), "", "Papas")
		papa.clickeable = true
		papa.al_click = _comer_papa.bind(papa)
		clickeables.append(papa)
		papas.append(papa)
	_t_papa = 1.5
	_travesura("picada")

	# Los que están cerca se agachan a juntar, en ronda; Rena y Oco, uno al lado del otro.
	var vienen := []
	if _rena_libre() and rena_pasado.position.distance_to(donde) < RADIO_PICADA:
		vienen.append(rena_pasado)
	if oco_estado != "tocando" and not oco_de_la_manga and oco_pasado.position.distance_to(donde) < RADIO_PICADA:
		vienen.append(oco_pasado)
	for g in gm:
		if g.position.distance_to(donde) < RADIO_PICADA_GM:
			vienen.append(g)
	var base := (rena_pasado.position - donde).angle()
	var paso := TAU / maxf(vienen.size(), 6)
	for i in vienen.size():
		var p: Personaje = vienen[i]
		var a := base + i * paso
		var lugar := donde + Vector2(cos(a), sin(a) * 0.7) * 16.0
		if p == rena_pasado:
			_rena_va("juntando", lugar, 8.0, 80.0, "rena_papas")
		elif p == oco_pasado:
			_levantar(oco_pasado)
			oco_estado = "juntando"
			_t_oco = 8.0
			oco_pasado.velocidad = 80.0
			oco_pasado.ir_a(lugar)
			Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_papas"), 1.4, oco_pasado.tamano.y)
		else:
			_levantar(p)
			tareas[p] = 8.0
			p.ir_a(lugar)
		if p not in agachados:
			agachados.append(p)
	if joaco_estado == "charlando":
		Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_papas"), 1.6, joaco.tamano.y)
	if facu_estado == "paseando" and facu.visible:
		facu_estado = "cocina"
		facu.velocidad = 90.0
		facu.ir_a(COCINA)
		Efectos.burbuja(facu, Guion.texto("facu/textos", "facu_mas_papas"), 1.6, facu.tamano.y)


func _comer_papa(papa: Bloque) -> void:
	if not is_instance_valid(papa):
		return
	papas.erase(papa)
	clickeables.erase(papa)
	papa.queue_free()
	Sonido.efecto("pop")
	Efectos.burbuja(zona.duna, Guion.texto("facu/textos", "duna_nam"), 0.8, zona.duna.tamano.y)


func _limpiar_papas() -> void:
	for papa in papas:
		if is_instance_valid(papa):
			clickeables.erase(papa)
			papa.queue_free()
	papas.clear()
	for p in agachados.duplicate():
		_desagachar(p)


func _desagachar(p: Personaje) -> void:
	if p in agachados:
		agachados.erase(p)
		p.scale = Vector2.ONE


# --- La guitarra ----------------------------------------------------------------

func _soltar_guitarra(donde: Vector2) -> void:
	zona.duna.velocidad = 150.0
	var p := _persona_cerca(donde, RADIO_GUITARRA)
	if p == null:
		Sonido.efecto("golpe")
		return
	if p == rena_pasado:
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_guitarra"), 1.6, rena_pasado.tamano.y)
		return
	_tocar_guitarra(p)


func _tocar_guitarra(p: Personaje) -> void:
	guitarrista = p
	_t_guitarra = 14.0
	_t_nota = 0.0
	guitarra.clickeable = false
	p.frenar()
	_travesura("guitarra")
	if p == oco_pasado:
		if oco_de_la_manga:
			_soltar_manga()
		_levantar(oco_pasado)
		_desagachar(oco_pasado)
		oco_estado = "tocando"
		Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_guitarra"), 1.8, oco_pasado.tamano.y)
		if _rena_libre():
			var lado := signf(rena_pasado.position.x - oco_pasado.position.x)
			_rena_va("escuchando", oco_pasado.position + Vector2((lado if lado != 0.0 else 1.0) * 16.0, 2), 14.0,
					75.0, "rena_toca_algo")
		if joaco_estado == "charlando":
			Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_oco_toca"), 1.6, joaco.tamano.y)
		return
	# Toca otro: se arma una ronda alrededor (Rena, Joaco y el GM que esté cerca).
	if p == joaco:
		joaco_estado = "tocando"
	elif p in gm:
		tareas[p] = 14.0
	Efectos.burbuja(p, Guion.texto("facu/textos", "gm_guitarra"), 1.6, p.tamano.y)
	var ronda := []
	if _rena_libre():
		ronda.append(rena_pasado)
	if p != joaco and joaco_estado in ["charlando", "volviendo"]:
		ronda.append(joaco)
	for g in gm:
		if g != p and g.position.distance_to(p.position) < 160.0:
			ronda.append(g)
	for i in ronda.size():
		var q: Personaje = ronda[i]
		var a := PI * 0.15 + i * TAU / maxf(ronda.size() + 1, 5)
		var lugar := p.position + Vector2(cos(a), sin(a) * 0.7) * 26.0
		if q == rena_pasado:
			_rena_va("escuchando", lugar, 14.0, 75.0, "rena_esta_la_se")
		elif q == joaco:
			joaco_estado = "ronda"
			_t_joaco = 14.0
			joaco.velocidad = 75.0
			joaco.ir_a(lugar)
		else:
			_levantar(q)
			tareas[q] = 14.0
			q.ir_a(lugar)


func _guardar_guitarra() -> void:
	if guitarrista == oco_pasado:
		oco_estado = "libre"
	elif guitarrista == joaco and joaco_estado == "tocando":
		joaco_estado = "volviendo"
	guitarrista = null
	if en_la_boca != guitarra:
		guitarra.position = LUGAR_GUITARRA
		guitarra.clickeable = true


# --- Los globos -----------------------------------------------------------------

func _reventar_globo(donde: Vector2) -> void:
	globo.visible = false
	globo.clickeable = false
	_t_globos = 5.0
	queue_redraw()
	Sonido.efecto("pop")
	Efectos.confeti(self, donde + Vector2(0, -14))
	Efectos.temblor(self, 3.0, 0.25)
	Efectos.burbuja(zona.duna, Guion.texto("facu/textos", "pum"), 1.0, zona.duna.tamano.y)
	_travesura("globo")
	for p in empujables:
		if p.visible and p.position.distance_to(donde) < RADIO_GLOBO:
			p.saltar()
	if rena_pasado.position.distance_to(donde) < RADIO_GLOBO:
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", "rena_globo"), 1.4, rena_pasado.tamano.y)
	if oco_pasado.position.distance_to(donde) < RADIO_GLOBO:
		Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_susto"), 1.2, oco_pasado.tamano.y)
	# Joaco les tiene pánico a los globos: se va a esconder a un rincón.
	if joaco.position.distance_to(donde) < MIEDO_JOACO and joaco_estado != "escondido":
		_levantar(joaco)
		joaco_estado = "escondido"
		_t_joaco = 14.0
		joaco.velocidad = 115.0
		joaco.ir_a(RINCON_JOACO)
		Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_globo"), 1.8, joaco.tamano.y)


# --- La tele ------------------------------------------------------------------

func _prender_tele() -> void:
	tele_prendida = true
	_t_tele = 14.0
	control.visible = false
	Sonido.musica("rifas", 0.3)
	queue_redraw()
	_travesura("tele")
	if _rena_libre():
		_rena_va("bailando", FRENTE_TELE, 14.0, 80.0, "rena_cancion")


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


# --- Rena -------------------------------------------------------------------------

## Rena puede dejar lo que está haciendo por algo nuevo (salvo cuando busca sus anteojos).
func _rena_libre() -> bool:
	return not _en_foto and not _en_cruce and rena_estado not in ["buscando", "yendo", "cruce"]


func _rena_va(estado: String, destino: Vector2, segundos: float, velocidad: float, clave_texto := "") -> void:
	if estado != "sentada":
		_levantar(rena_pasado)
		if joaco_estado == "sentado":
			_levantar(joaco)
			joaco_estado = "volviendo"
	_desagachar(rena_pasado)
	rena_estado = estado
	_t_rena = segundos
	rena_pasado.velocidad = velocidad
	rena_pasado.ir_a(destino)
	if clave_texto != "":
		Efectos.burbuja(rena_pasado, Guion.texto("facu/textos", clave_texto), 1.8, rena_pasado.tamano.y)


func _rena_vuelve(espera := 0.5) -> void:
	_levantar(rena_pasado)
	_desagachar(rena_pasado)
	rena_estado = "volviendo"
	_t_rena = espera


# --- Cada cuadro ---------------------------------------------------------------

func _process(delta: float) -> void:
	var duna: Personaje = zona.duna
	if en_la_boca != null:
		en_la_boca.position = duna.position + (Vector2(duna.mirando * 6.0, -16) if en_la_boca == globo \
				else Vector2(duna.mirando * 7.0, 1))
	if guitarrista != null:
		guitarra.position = guitarrista.position + Vector2(5, 1)
	if _foto_corriendo:
		_proceso_foto(delta)
		return
	if zona.bloqueado or Dialogo.activo or _en_cruce or _en_foto:
		return
	_t_queja -= delta
	_enfriamiento -= delta
	_aviso_joaco -= delta
	_t_coca -= delta
	if _t_globos > 0.0:
		_t_globos -= delta
		if _t_globos <= 0.0:
			queue_redraw()
	if tele_prendida:
		_t_tele -= delta
		if _t_tele <= 0.0:
			_apagar_tele()
	if guitarrista != null:
		_t_guitarra -= delta
		_t_nota -= delta
		if _t_nota <= 0.0:
			_t_nota = 1.1
			Efectos.burbuja(guitarrista, "♪", 0.8, guitarrista.tamano.y)
		if _t_guitarra <= 0.0:
			_guardar_guitarra()
	_juntar_papas(delta)
	_ver_mesa(delta)
	_empujar()
	_mover_rena(delta)
	_mover_joaco(delta)
	_mover_oco(delta)
	_mover_gm(delta)
	_mover_facu(delta)
	_posturas()
	for p in empujables:
		_fuera_de_los_muebles(p)
	_ver_cruce()


func _empujar() -> void:
	var duna: Personaje = zona.duna
	if not duna.moviendose:
		return
	for p in empujables:
		if not p.visible or p in sin_muebles:
			continue
		var d: Vector2 = p.position - duna.position
		var minimo: float = CHOQUE + p.tamano.x * 0.3
		if d.length() < minimo:
			var dir := d.normalized() if d.length() > 0.1 else Vector2.RIGHT
			_mover(p, dir * (minimo - d.length()))
			if p == oco_pasado and _t_queja <= 0.0:
				_t_queja = 2.5
				Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_empujado"), 1.4, oco_pasado.tamano.y)


## Si Duna se queda arriba de la mesa, alguien del GM la baja (con cariño).
func _ver_mesa(delta: float) -> void:
	var duna: Personaje = zona.duna
	if not MESA.has_point(duna.position):
		_t_mesa = 0.0
		return
	_t_mesa += delta
	if _t_mesa < 1.3:
		return
	_t_mesa = 0.0
	var quien: Personaje = _mas_cercano(gm + [facu])
	Efectos.burbuja(quien, Guion.siguiente("facu/reto_mesa"), 1.6, quien.tamano.y)
	duna.frenar()
	var abajo := Vector2(duna.position.x, MESA.end.y + 12.0)
	var tw := duna.create_tween()
	tw.tween_property(duna, "position", abajo, 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	duna.saltar()
	Sonido.efecto("duna")


func _juntar_papas(delta: float) -> void:
	if papas.is_empty():
		return
	_t_papa -= delta
	if _t_papa > 0.0:
		return
	_t_papa = 1.0
	for p in agachados:
		if not p.moviendose and not papas.is_empty():
			_comer_papa_sin_duna()
			break


func _comer_papa_sin_duna() -> void:
	var papa = papas.pop_back()
	if is_instance_valid(papa):
		clickeables.erase(papa)
		papa.queue_free()


func _posturas() -> void:
	for p in asientos:
		if p != null and not p.moviendose:
			p.scale = Vector2(1.06, 0.84)
	for p in agachados:
		if not p.moviendose:
			p.scale = Vector2(1.12, 0.72)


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
				_rena_vuelve(2.5)
		"bailando":
			if not rena_pasado.moviendose and fmod(_t_rena, 0.8) < delta:
				rena_pasado.saltar()
			if not tele_prendida:
				_rena_vuelve()
		"juntando":
			if _t_rena <= 0.0 or (papas.is_empty() and not rena_pasado.moviendose):
				_rena_vuelve(1.0)
		"escuchando":
			if not rena_pasado.moviendose and fmod(_t_rena, 1.1) < delta:
				rena_pasado.saltar()
			if _t_rena <= 0.0 or guitarrista == null:
				_rena_vuelve()
		"sentada":
			if _t_rena <= 0.0:
				_rena_vuelve()
				if joaco_estado == "sentado":
					_levantar(joaco)
					joaco_estado = "volviendo"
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
		"escondido":
			if not joaco.moviendose and fmod(_t_joaco, 0.9) < delta:
				joaco.saltar()   # tiembla en su rincón
			if _t_joaco <= 0.0:
				joaco_estado = "volviendo"
				Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_ya_paso"), 1.6, joaco.tamano.y)
		"ronda":
			if _t_joaco <= 0.0 or guitarrista == null:
				joaco_estado = "volviendo"
		"volviendo":
			joaco.velocidad = 60.0
			if joaco.position.distance_to(LUGAR_JOACO) > 4.0:
				if not joaco.moviendose:
					joaco.ir_a(LUGAR_JOACO)
			else:
				joaco_estado = "charlando"
				joaco.mirando = -1.0


func _mover_oco(delta: float) -> void:
	_t_oco -= delta
	if oco_estado == "juntando" and (_t_oco <= 0.0 or (papas.is_empty() and not oco_pasado.moviendose)):
		_desagachar(oco_pasado)
		oco_estado = "libre"
		oco_pasado.velocidad = 60.0
		oco_pasado.ir_a(ESCONDITE_OCO)
	elif oco_estado == "sentado" and asientos.find(oco_pasado) < 0:
		oco_estado = "libre"


func _mover_gm(delta: float) -> void:
	for g in gm:
		if not tareas.has(g):
			continue
		tareas[g] -= delta
		if tareas[g] > 0.0:
			continue
		tareas.erase(g)
		_desagachar(g)
		if asiento_de.has(g):
			# Vuelve al sillón si su lugar está libre; si no, espera un rato y vuelve a probar.
			if asientos[asiento_de[g]] == null:
				_sentar(g, asiento_de[g])
			else:
				tareas[g] = 4.0
		else:
			g.ir_a(casa[g])


func _mover_facu(delta: float) -> void:
	_t_facu -= delta
	if facu_estado == "cocina":
		if facu.visible and not facu.moviendose:
			facu.visible = false
			_t_facu = 6.0
		elif not facu.visible and _t_facu <= 0.0:
			# Vuelve con más papas.
			facu.visible = true
			facu.position = COCINA
			facu_estado = "paseando"
			if not picada_en_mesa and en_la_boca != picada:
				picada_en_mesa = true
				picada.position = LUGAR_PICADA
				picada.visible = true
				picada.clickeable = true
			Efectos.burbuja(facu, Guion.texto("facu/textos", "facu_volvio"), 1.6, facu.tamano.y)
		return
	if _t_facu <= 0.0 and not facu.moviendose:
		_t_facu = randf_range(4.0, 7.0)
		facu.velocidad = 70.0
		facu.ir_a([Vector2(300, 112), Vector2(180, 130), Vector2(410, 120), Vector2(300, 240),
				Vector2(160, 236)].pick_random())
	# Facu vive interrumpiendo.
	if _t_coca <= 0.0 and (facu.position.distance_to(rena_pasado.position) < FACU_ESTORBA \
			or facu.position.distance_to(oco_pasado.position) < FACU_ESTORBA):
		_t_coca = 9.0
		Efectos.burbuja(facu, Guion.siguiente("facu/charla_facu"), 1.6, facu.tamano.y)


# --- Los cruces -------------------------------------------------------------------

func _ver_cruce() -> void:
	if _enfriamiento > 0.0:
		return
	var distancia := oco_pasado.position.distance_to(rena_pasado.position)
	var joaco_cerca := joaco.position.distance_to(rena_pasado.position) < JOACO_ESTORBA
	if joaco_cerca and distancia < DISTANCIA_CORAJE:
		if _aviso_joaco <= 0.0:
			_aviso_joaco = 4.0
			Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_joaco_estorba"), 1.8, oco_pasado.tamano.y)
		return
	if distancia > DISTANCIA_CRUCE:
		if not joaco_cerca:
			_quizas_coraje(distancia)
		return
	if facu.visible and facu.position.distance_to(rena_pasado.position) < FACU_ESTORBA:
		if _t_coca <= 0.0:
			_t_coca = 5.0
			Efectos.burbuja(facu, Guion.texto("facu/textos", "facu_interrumpe"), 1.6, facu.tamano.y)
		return
	_cruce()


## Si Rena está quieta y "más o menos" cerca, Oco se anima y va solo. Si está sentada, se sienta al lado.
func _quizas_coraje(distancia: float) -> void:
	if oco_de_la_manga or oco_pasado.moviendose or rena_pasado.moviendose:
		return
	if oco_estado in ["juntando", "tocando", "sentado"] or rena_estado in ["buscando", "yendo", "cruce"]:
		return
	if rena_estado == "sentada":
		for i in [0, 2]:
			if asientos[i] == null and oco_pasado.position.distance_to(ASIENTOS[i]) < DISTANCIA_CORAJE + 30.0:
				oco_estado = "sentado"
				oco_pasado.velocidad = 90.0
				_sentar(oco_pasado, i)
				Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_coraje"), 1.2, oco_pasado.tamano.y)
				_enfriamiento = 1.0
				return
		return
	if distancia < DISTANCIA_CORAJE:
		var lado := signf(oco_pasado.position.x - rena_pasado.position.x)
		if lado == 0.0:
			lado = 1.0
		oco_pasado.velocidad = 90.0
		oco_pasado.ir_a(rena_pasado.position + Vector2(lado * 16.0, 0))
		Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_coraje"), 1.2, oco_pasado.tamano.y)
		_enfriamiento = 1.0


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
	_despues_del_cruce()
	_en_cruce = false
	_enfriamiento = 3.0
	await zona.sumar_cruce()


## Después de cada cruce, todo vuelve a su lugar (así la próxima travesura arranca de cero).
func _despues_del_cruce() -> void:
	_apagar_tele()
	_guardar_guitarra()
	_limpiar_papas()
	for p in [rena_pasado, joaco, oco_pasado]:
		_levantar(p)
	_rena_vuelve(1.0)
	if joaco_estado != "charlando":
		joaco_estado = "volviendo"
	oco_estado = "libre"
	oco_pasado.velocidad = 60.0
	oco_pasado.ir_a(ESCONDITE_OCO)


# --- Operación Conquista ------------------------------------------------------------

## `[conquista]` en los diálogos de los cruces: la jugadora arma la frase de Oco con tarjetas.
func conquista() -> void:
	var numero: int = zona.cruces + 1
	var tarjetas := OperacionConquista.leer_tarjetas("facu/conquista_%d" % numero)
	if zona.es_bot:
		get_tree().create_timer(0.3).timeout.connect(zona.bot_foto.bind("fc%d_conquista" % numero))
	var r := await OperacionConquista.jugar(zona, tarjetas, SEGUNDOS_CONQUISTA, zona.puede_ayudar("conquista"))
	if r.ayuda:
		# "Que lo haga Oco": improvisa algo tan malo que a ella le da gracia.
		Estado.datos.ayudas_de_oco += 1
		zona.desafio_superado("conquista")
		if zona.es_bot:
			print("[bot] facu: conquista %d, la hizo Oco" % numero)
		await Guion.correr("facu/oco_improvisa_%d" % numero, self)
		zona.sumar_quimica(3, rena_pasado.position)
		return
	if r.panico:
		await Dialogo.decir("Oco", Guion.texto("facu/textos", "oco_panico"))
	var partes := []
	var total := 0
	for t in r.tarjetas:
		partes.append(t.texto)
		total += int(t.puntos)
	await Dialogo.decir("Oco", " ".join(partes))
	for t in r.tarjetas:
		if t.respuesta != "":
			await Dialogo.decir("Rena", t.respuesta)
	zona.sumar_quimica(total, rena_pasado.position)
	if zona.es_bot:
		print("[bot] facu: conquista %d, puntos %d, química %d" % [numero, total, zona.quimica])
	if total < 0:
		zona.registrar_fallo("conquista", false)
		await Dialogo.decir("Oco", Guion.siguiente("facu/oco_desastre"))
	else:
		zona.desafio_superado("conquista")
		if total >= 3:
			Efectos.confeti(self, rena_pasado.position + Vector2(0, -26))
			await Dialogo.decir("Oco", Guion.siguiente("facu/oco_salio_bien"))


# --- La foto del GM -----------------------------------------------------------------

func _lugar_en_fila(i: int) -> Vector2:
	return Vector2(FILA_X + i * FILA_PASO, FILA_Y)


## El final de la zona: Facu pone el celular con temporizador y Duna tiene 10 segundos para que
## Oco quede al lado de Rena en la foto. Salga como salga, sale la foto.
func foto_del_gm() -> void:
	_en_foto = true
	zona.bloqueado = true
	_devolver_todo()
	await Guion.correr("facu/foto_llamado", self)
	if not is_inside_tree():
		return
	# Todos a la fila, frente al sillón. Oco, bien lejos de Rena (y Joaco, pegado a ella).
	fila = [gm[1], oco_pasado, gm[2], facu, gm[5], gm[0], gm[3], joaco, rena_pasado, gm[4], gm[6]]
	for i in fila.size():
		var p: Personaje = fila[i]
		p.clickeable = false
		p.velocidad = 120.0
		p.ir_a(_lugar_en_fila(i))
	await get_tree().create_timer(1.8).timeout
	for i in fila.size():
		fila[i].position = _lugar_en_fila(i)
		fila[i].frenar()
		fila[i].mirando = 0.0
		fila[i].queue_redraw()
	zona.duna.position = Vector2(FILA_X + 3 * FILA_PASO, FILA_Y + 24)
	queue_redraw()
	zona.hud.set_objetivo(texto_objetivo())
	_mostrar_cuenta()
	_t_foto = SEGUNDOS_FOTO
	_t_joaco_foto = 2.4
	_t_colado = 3.4
	_duna_antes = zona.duna.position
	zona.bloqueado = false
	_foto_corriendo = true
	while _foto_corriendo and is_inside_tree():
		await get_tree().process_frame
	if not is_inside_tree():
		return
	zona.bloqueado = true
	zona.duna.frenar()
	var juntos := _juntos_en_fila()
	if not juntos:
		await _oco_se_tira()
	await _sacar_foto()
	oco_pasado.rotation = 0.0
	zona.flags["foto_juntos"] = juntos
	zona.hud.set_objetivo("")
	await Guion.correr("facu/foto_salio", self)


func _proceso_foto(delta: float) -> void:
	var antes := ceili(_t_foto)
	_t_foto -= delta
	var ahora := ceili(_t_foto)
	if ahora != antes and ahora > 0:
		_cuenta.text = str(ahora)
		Sonido.efecto("ding" if ahora <= 3 else "click")
		_cuenta.pivot_offset = _cuenta.size / 2.0
		_cuenta.scale = Vector2(1.5, 1.5)
		_cuenta.create_tween().tween_property(_cuenta, "scale", Vector2.ONE, 0.25)
	if _t_foto <= 0.0:
		_foto_corriendo = false
		_capa_cuenta.queue_free()
		return
	if zona.bloqueado or Dialogo.activo:
		return
	# Duna empuja: si choca a alguien yendo de costado, lo cambia de lugar con el de al lado.
	var duna: Personaje = zona.duna
	var paso := duna.position - _duna_antes
	_duna_antes = duna.position
	for p in _empujado.keys():
		_empujado[p] -= delta
	if paso.length() > 0.15 and absf(paso.normalized().x) > 0.45:
		for p in fila:
			# Sólo al que tiene adelante (el que pasa para atrás, la deja pasar).
			var adelante: bool = (p.position.x - duna.position.x) * signf(paso.x) > -2.0
			if adelante and p.position.distance_to(duna.position) < 12.0 and _empujado.get(p, 0.0) <= 0.0:
				var s := fila.find(p)
				var t := s + int(signf(paso.x))
				if t >= 0 and t < fila.size():
					_empujado[fila[t]] = 0.4
					_cambiar_en_fila(s, t)
					_empujado[p] = 0.18
					if p == oco_pasado and _t_queja <= 0.0:
						_t_queja = 1.5
						Efectos.burbuja(oco_pasado, Guion.siguiente("facu/oco_empujado"), 1.0, oco_pasado.tamano.y)
				break
	_t_queja -= delta
	# Joaco quiere salir al lado de Rena.
	_t_joaco_foto -= delta
	if _t_joaco_foto <= 0.0:
		_t_joaco_foto = 2.6
		var sj := fila.find(joaco)
		var sr := fila.find(rena_pasado)
		if absi(sj - sr) > 1:
			_cambiar_en_fila(sj, sj + int(signf(sr - sj)))
			Efectos.burbuja(joaco, Guion.texto("facu/textos", "joaco_permiso"), 1.0, joaco.tamano.y)
	# Y uno del GM que siempre se quiere poner en el medio.
	_t_colado -= delta
	if _t_colado <= 0.0:
		_t_colado = 3.4
		var sc := fila.find(gm[0])
		var medio := fila.size() / 2
		if sc != medio:
			_cambiar_en_fila(sc, sc + int(signf(medio - sc)))
			Efectos.burbuja(gm[0], Guion.texto("facu/textos", "gm_al_medio"), 1.0, gm[0].tamano.y)


func _cambiar_en_fila(a: int, b: int) -> void:
	var p: Personaje = fila[a]
	fila[a] = fila[b]
	fila[b] = p
	for i in [a, b]:
		fila[i].velocidad = 170.0
		fila[i].ir_a(_lugar_en_fila(i))
	Sonido.efecto("pop")


func _juntos_en_fila() -> bool:
	return absi(fila.find(oco_pasado) - fila.find(rena_pasado)) == 1


## Se acabó el tiempo y no quedaron juntos: Oco se tira de palomita al lado de Rena.
func _oco_se_tira() -> void:
	oco_pasado.frenar()
	Efectos.burbuja(oco_pasado, Guion.texto("facu/textos", "oco_esperen"), 0.8, oco_pasado.tamano.y)
	var sr := fila.find(rena_pasado)
	var lado := 1 if sr < fila.size() - 1 else -1
	var destino := _lugar_en_fila(sr) + Vector2(lado * FILA_PASO * 0.55, -12)
	var tw := oco_pasado.create_tween().set_parallel()
	tw.tween_property(oco_pasado, "position", destino, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(oco_pasado, "rotation", -0.9 * lado, 0.35)
	await tw.finished


func _mostrar_cuenta() -> void:
	_capa_cuenta = CanvasLayer.new()
	_capa_cuenta.layer = 6
	add_child(_capa_cuenta)
	_cuenta = Ui.etiqueta(str(int(SEGUNDOS_FOTO)), 28, Ui.ROSA)
	_cuenta.add_theme_color_override("font_outline_color", Color.WHITE)
	_cuenta.add_theme_constant_override("outline_size", 6)
	_cuenta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cuenta.position = Vector2(220, 26)
	_cuenta.size = Vector2(40, 36)
	_capa_cuenta.add_child(_cuenta)


## ¡Click! Guarda la foto (la que va a la pared del cuarto) y la muestra un momento.
func _sacar_foto() -> void:
	var tex: Texture2D = null
	if DisplayServer.get_name() != "headless":
		zona.hud.visible = false
		Pausa.visible = false
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		zona.hud.visible = true
		Pausa.visible = true
		if img != null and not img.is_empty():
			# Como sale en el celular de Facu: sólo el sillón y la fila, no el living entero.
			var k := img.get_width() / 480.0
			img = img.get_region(Rect2i(Vector2i(ENCUADRE_FOTO.position * k), Vector2i(ENCUADRE_FOTO.size * k)))
			img.resize(480, 270, Image.INTERPOLATE_NEAREST)
			var ruta := Estado.ruta_foto("facu")
			DirAccess.make_dir_recursive_absolute(ruta.get_base_dir())
			img.save_png(ruta)
			tex = ImageTexture.create_from_image(img)
	Sonido.efecto("brillo")
	var capa := CanvasLayer.new()
	capa.layer = 16
	add_child(capa)
	var flash := ColorRect.new()
	flash.color = Color.WHITE
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(flash)
	var tw := flash.create_tween()
	tw.tween_property(flash, "color:a", 0.0, 0.6)
	await tw.finished
	capa.queue_free()
	if tex != null:
		var foto := Polaroid.mostrar(zona, tex, Guion.texto("cuarto/textos", "foto_facu"))
		await get_tree().create_timer(1.0).timeout
		await zona.bot_foto("f09_polaroid")
		await get_tree().create_timer(2.0).timeout
		foto.cerrar()


## Antes de la foto: todo lo que Duna tenga o haya desparramado vuelve a su lugar.
func _devolver_todo() -> void:
	if oco_de_la_manga:
		_soltar_manga()
	if en_la_boca != null:
		var item := en_la_boca
		en_la_boca = null
		item.visible = item in [control, guitarra]
	zona.duna.velocidad = 150.0
	rena_tiene_anteojos = true
	joaco_tiene_sanguche = true
	anteojos.visible = false
	sanguche.visible = false
	picada_en_mesa = true
	picada.position = LUGAR_PICADA
	picada.visible = true
	globo.visible = false
	_apagar_tele()
	_guardar_guitarra()
	_limpiar_papas()
	for p in asientos.duplicate():
		if p != null:
			_levantar(p)
	tareas.clear()
	facu.visible = true
	facu_estado = "paseando"
	rena_estado = "cruce"
	joaco_estado = "charlando"
	oco_estado = "libre"
	for p in empujables:
		p.scale = Vector2.ONE
		p.rotation = 0.0


# --- Ayudas -------------------------------------------------------------------

func _travesura(id: String) -> void:
	zona.anotar_travesura(id)


## Mueve a alguien sin que atraviese muebles ni se salga del living.
func _mover(p: Personaje, cuanto: Vector2) -> void:
	p.position += cuanto
	_fuera_de_los_muebles(p)


func _fuera_de_los_muebles(p: Personaje) -> void:
	if p in sin_muebles:
		return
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
		if p.visible and p.position.distance_to(zona.duna.position) < mejor.position.distance_to(zona.duna.position):
			mejor = p
	return mejor


## La persona más cerca de `punto`, si está a menos de `radio`.
func _persona_cerca(punto: Vector2, radio: float) -> Personaje:
	var mejor: Personaje = null
	var mejor_d := radio
	for p in empujables:
		var d: float = p.position.distance_to(punto)
		if p.visible and d < mejor_d:
			mejor_d = d
			mejor = p
	return mejor


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 104), Color(0.96, 0.9, 0.78))         # pared
	draw_rect(Rect2(0, 98, 480, 6), Color(0.82, 0.7, 0.55))          # zócalo
	draw_rect(Rect2(0, 104, 480, 166), Color(0.78, 0.66, 0.52))      # piso
	for x in range(0, 481, 24):
		draw_line(Vector2(x, 104), Vector2(x, 270), Color(0, 0, 0, 0.04))
	# Un cartel de cumpleaños
	draw_string(ThemeDB.fallback_font, Vector2(318, 66), "¡FELIZ CUMPLE FACU!", HORIZONTAL_ALIGNMENT_LEFT, -1, 11,
			Color(0.75, 0.3, 0.4))
	# La tele sobre su mueble
	draw_rect(Rect2(44, 92, 72, 16), Color(0.5, 0.36, 0.26))
	draw_rect(Rect2(50, 56, 60, 36), Color(0.15, 0.15, 0.18))
	draw_rect(Rect2(53, 59, 54, 30), Color(0.95, 0.75, 0.4) if tele_prendida else Color(0.22, 0.24, 0.3))
	if tele_prendida:
		for i in 3:
			draw_string(ThemeDB.fallback_font, Vector2(58 + i * 16, 80 - (i % 2) * 6), "♪",
					HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.5, 0.25, 0.2))
	# Los globos atados a la pared (uno menos mientras inflan otro)
	var cuantos := 3 if _t_globos <= 0.0 and en_la_boca != globo else 2
	var colores_globo := [Color(0.92, 0.3, 0.38), Color(0.4, 0.6, 0.9), Color(0.95, 0.8, 0.3)]
	for i in cuantos:
		var c := LUGAR_GLOBOS + Vector2(-8 + i * 8, -38 + (i % 2) * 6)
		draw_line(c + Vector2(0, 6), LUGAR_GLOBOS + Vector2(0, -4), Color(0.4, 0.35, 0.3), 1.0)
		draw_circle(c, 6, colores_globo[i])
	# El sillón
	draw_rect(Rect2(36, 140, 96, 14), Color(0.55, 0.42, 0.6))
	draw_rect(Rect2(36, 152, 96, 24), Color(0.62, 0.48, 0.68))
	draw_rect(SILLON, Color(0.4, 0.3, 0.45), false, 1.0)
	# La mesa (la picada es un objeto aparte)
	draw_rect(MESA, Color(0.6, 0.42, 0.28))
	draw_rect(MESA, Color(0.42, 0.28, 0.18), false, 1.5)
	for i in 4:
		draw_circle(Vector2(344 + i * 22, 150 + (i % 2) * 8), 4, Color(0.85, 0.85, 0.9))
	# La planta (el escondite de Oco)
	draw_rect(Rect2(254, 100, 16, 12), Color(0.7, 0.4, 0.3))
	for hoja in [Vector2(256, 86), Vector2(268, 84), Vector2(262, 76), Vector2(250, 92), Vector2(274, 92)]:
		draw_circle(hoja, 8, Color(0.35, 0.6, 0.35))
	# La puerta (a la cocina)
	draw_rect(Rect2(434, 40, 36, 64), Color(0.62, 0.45, 0.32))
	draw_circle(Vector2(440, 74), 2, Color(0.9, 0.8, 0.4))
	# En la foto: el celular de Facu en una pila de libros, apuntando al sillón
	if _en_foto:
		draw_rect(Rect2(130, 244, 22, 10), Color(0.5, 0.35, 0.5))
		draw_rect(Rect2(136, 232, 10, 13), Color(0.15, 0.15, 0.18))
		draw_circle(Vector2(141, 236), 1.5, Color(0.6, 0.8, 1.0))


# --- Bot de prueba ------------------------------------------------------------
#
# Por defecto prueba las travesuras nuevas: globo + picada, guitarra, sillón (+ manga).
# Con `--bot-b`, las primeras: sánguche + manga, anteojos, tele + manga.

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("f01_living")
	if "--bot-b" in OS.get_cmdline_user_args():
		await _bot_camino_b()
	else:
		await _bot_camino_a()


func _bot_camino_a() -> void:
	var z = zona
	# Cruce 1: un globo al lado de Joaco (se va al rincón) y la picada entre Rena y Oco.
	await _bot_ir(LUGAR_GLOBOS + Vector2(0, 12))
	_agarrar_globo()
	await _bot_ir(joaco.position + Vector2(-14, -20))
	soltar()
	await z.bot_esperar(0.4)
	await z.bot_foto("f02_globo")
	await _bot_ir(LUGAR_PICADA + Vector2(0, 44))
	_agarrar_picada()
	await _bot_ir((rena_pasado.position + oco_pasado.position) / 2.0)
	soltar()
	await z.bot_esperar(1.6)
	await z.bot_foto("f03_picada")
	await _bot_esperar_cruce(1)

	# Cruce 2: la guitarra, al lado de Oco. Rena va a escucharlo.
	await z.bot_esperar(1.5)
	await _bot_ir(LUGAR_GUITARRA + Vector2(0, 8))
	_agarrar_guitarra()
	await _bot_ir(oco_pasado.position + Vector2(-12, 10))
	soltar()
	await z.bot_esperar(1.2)
	await z.bot_foto("f04_guitarra")
	await _bot_esperar_cruce(2)

	# Cruce 3: el sillón. Primer ladrido: se van los del GM, Rena se sienta… y Joaco al lado.
	# Segundo ladrido: Joaco se va ofendido. Duna trae a Oco de la manga y él se sienta.
	await z.bot_esperar(2.0)
	await _bot_ir(Vector2(84, 186))
	_tocar_sillon()
	await z.bot_esperar(3.0)
	await z.bot_foto("f05_sillon")
	_tocar_sillon()
	await z.bot_esperar(0.8)
	await _bot_ir(oco_pasado.position + Vector2(-12, 6))
	_tocar_oco()
	await _bot_ir(Vector2(160, 186))
	_soltar_manga()
	await _bot_ir(Vector2(200, 240))
	await z.bot_foto("f06_sentados")
	await _bot_esperar_cruce(3)
	await _bot_foto_del_gm()


func _bot_camino_b() -> void:
	var z = zona
	OperacionConquista.modo_bot = "peor"     # para que aparezca "Que lo haga Oco" en la tercera
	# Cruce 1: sacar a Joaco del medio con el sánguche y arrear a Oco hasta Rena.
	await _bot_ir(joaco.position + Vector2(10, 4))
	_tocar_joaco()
	await z.bot_esperar(0.3)
	await z.bot_foto("f02_sanguche")
	await _bot_ir(Vector2(440, 252))
	soltar()
	await z.bot_esperar(1.0)
	await _bot_llevar_a_oco(rena_pasado)
	await _bot_esperar_cruce(1)

	# Cruce 2: los anteojos. Rena persigue a Duna; se los suelta al lado de Oco.
	while rena_estado != "charlando":
		await get_tree().process_frame
	await _bot_ir(rena_pasado.position + Vector2(-10, 4))
	_tocar_rena()
	await _bot_ir(oco_pasado.position + Vector2(-16, 8))
	await z.bot_foto("f03_anteojos")
	soltar()
	await _bot_esperar_cruce(2)

	# Cruce 3: la tele. Rena va a bailar; Oco, arreado hasta la tele.
	await z.bot_esperar(1.5)
	await _bot_ir(control.position + Vector2(0, 6))
	_agarrar_control()
	await _bot_ir(Vector2(200, 160))
	soltar()
	await z.bot_esperar(1.5)
	await z.bot_foto("f04_tele")
	await _bot_llevar_a_oco(rena_pasado)
	await _bot_esperar_cruce(3)
	await _bot_foto_del_gm(false)


## En la foto: Duna se pone del lado de Oco que no da a Rena y lo empuja hasta ella.
## Con `empujar` en false no hace nada (para ver a Oco tirarse de palomita).
func _bot_foto_del_gm(empujar := true) -> void:
	while is_inside_tree() and not _foto_corriendo:
		await get_tree().process_frame
	await zona.bot_foto("f07_fila")
	var antes := ""
	while is_inside_tree() and _foto_corriendo:
		var ahora := "".join(fila.map(func(p): return "O" if p == oco_pasado else ("R" if p == rena_pasado \
				else ("J" if p == joaco else "·"))))
		if ahora != antes:
			print("[bot] fila: %s (quedan %.1f s)" % [ahora, _t_foto])
			antes = ahora
		if empujar and not _juntos_en_fila():
			var dir := signf(rena_pasado.position.x - oco_pasado.position.x)
			var atras := oco_pasado.position + Vector2(-dir * 14.0, 0)
			await _bot_ir(atras + Vector2(0, 22))
			await _bot_ir(atras)
			await _bot_ir(Vector2(rena_pasado.position.x - dir * 10.0, FILA_Y))
			await _bot_ir(zona.duna.position + Vector2(0, 26))
			if _juntos_en_fila():
				await zona.bot_foto("f08_juntos")
		else:
			await get_tree().process_frame
	while is_inside_tree() and not zona.flags.has("foto_juntos"):
		await get_tree().process_frame
	print("[bot] facu: foto %s" % ("juntos" if zona.flags.get("foto_juntos", false) else "con palomita"))


func _bot_ir(destino: Vector2) -> void:
	if not is_inside_tree():
		return
	zona.duna.ir_a(destino)
	var t := 0.0
	while is_inside_tree() and zona.duna.moviendose and t < 6.0:
		await get_tree().process_frame
		t += get_process_delta_time()


## Duna agarra a Oco de la manga y lo lleva hasta `hacia`.
func _bot_llevar_a_oco(hacia: Personaje) -> void:
	await _bot_ir(oco_pasado.position + Vector2(-12, 6))
	_tocar_oco()
	await _bot_ir(hacia.position + Vector2(20, 0))
	if is_inside_tree():
		await zona.bot_esperar(1.5)


func _bot_esperar_cruce(n: int) -> void:
	var t := 0.0
	while is_inside_tree() and zona.cruces < n and t < 40.0:
		await get_tree().process_frame
		t += get_process_delta_time()
	if not is_inside_tree():
		return   # la zona ya terminó y se volvió al cuarto
	print("[bot] facu: cruce %d listo (%s)" % [n, "sí" if zona.cruces >= n else "NO"])
