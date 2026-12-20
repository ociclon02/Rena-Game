extends Node
## Las escondidas, en la colonia (💡 de juego, Oco 21/12: le gustó la idea). Va entre la señal de la cruz
## y la mancha.
##
##   1. Rena cuenta hasta diez en el mástil. Cuando abre los ojos no hay nadie: los ocho chicos y Oco están
##      escondidos (el perro desconocido se queda con ella).
##   2. Rena se acerca a los lugares y, cuando está cerca, aparece un botón "Buscar en …" (o Espacio).
##      Los escondites ocupados dan cada tanto una pista chiquita (el árbol se sacude, la puerta se abre
##      una rendija…); más seguido si Rena está cerca. Los vacíos no dan ninguna.
##   3. Al que encuentra: "¡Piedra libre!", y se va a esperar al mástil. Oco, mal escondido atrás de una
##      columna, también cuenta.
##   4. La puerta de MUJERES lleva al cuarto de las mujeres (`cuarto.gd`), con tres nenas escondidas
##      (Oco, 21/12). La puerta da pistas mientras quede alguna nena adentro.
##
##     var e := preload("res://scripts/zonas/chaco_2/escondidas.gd").new()
##     e.sala = colonia
##     e.cuarto = sala_del_cuarto
##     zona.add_child(e)            # en la zona, no en una sala: sigue andando al cambiar de sala
##     await e.jugar()
##
## Arte y lugares: posiciones.json, claves "escondidas" (el patio) y "escondidas_cuarto" (buscar, zona,
## sale, sale_2, pista, esquina, cuadros, orden_y, temblar_capa), y las tiras de cuadros de
## arte/escenarios/chaco/escondidas/ (el cuadro 0 es "no pasa nada"). Si falta el arte, se juega igual
## con los lugares por defecto, sin pistas dibujadas.

signal terminado

const ARTE := "res://arte/escenarios/chaco/"
const CERCA := 30.0                     ## a esta distancia del punto "buscar" aparece el botón
## Quién está en cada escondite (índices de `colonia.chicos`; los impares son nenas).
const OCUPADOS_PATIO := {"arbol": [0], "bano_varones": [2], "mesa": [4], "cantero": [3], "aula": [6],
	"columna": ["oco"]}
const OCUPADOS_CUARTO := {"bolsa": [5], "escritorio": [1], "pupitres": [7]}
## Las puertas: el lugar del patio que lleva al cuarto, y la salida del cuarto.
const PUERTAS := {"patio": {"bano_mujeres": "cuarto"}, "cuarto": {"puerta": "colonia"}}
const POR_DEFECTO_PATIO := {
	"arbol": {"buscar": [405, 232], "zona": [390, 150, 70, 100], "sale": [400, 240]},
	"bano_mujeres": {"buscar": [170, 136], "zona": [158, 92, 24, 36]},
	"bano_varones": {"buscar": [400, 136], "zona": [388, 92, 24, 36], "sale": [400, 132]},
	"mesa": {"buscar": [324, 198], "zona": [293, 138, 64, 40], "sale": [312, 194]},
	"tanque": {"buscar": [440, 206], "zona": [452, 178, 22, 30]},
	"cantero": {"buscar": [124, 238], "zona": [70, 200, 50, 30], "sale": [108, 242]},
	"aula": {"buscar": [330, 136], "zona": [310, 70, 50, 40], "sale": [330, 132]},
	"columna": {"buscar": [112, 152], "zona": [106, 90, 14, 85], "sale": [120, 150]},
	"sube_y_baja": {"buscar": [62, 250], "zona": [30, 236, 64, 18]},
	"galpon": {"buscar": [22, 190], "zona": [0, 120, 14, 90]},
	"banco": {"buscar": [60, 136], "zona": [36, 100, 48, 22]},
}
const POR_DEFECTO_CUARTO := {
	"bolsa": {"buscar": [110, 190], "zona": [80, 160, 60, 20], "sale": [110, 196]},
	"escritorio": {"buscar": [222, 130], "zona": [196, 86, 56, 28], "sale": [256, 128]},
	"pupitres": {"buscar": [420, 126], "zona": [404, 64, 70, 48], "sale": [400, 128]},
	"ventana": {"buscar": [360, 130], "zona": [326, 16, 80, 56]},
	"rincon": {"buscar": [70, 130], "zona": [56, 92, 30, 22]},
	"mochilas": {"buscar": [300, 236], "zona": [260, 220, 60, 20]},
	"puerta": {"buscar": [41, 250], "zona": [24, 250, 34, 20]},
}

var sala                                 ## la colonia (el patio)
var cuarto                               ## el cuarto de las mujeres
var zona
var lugares := {}                        ## id -> {sala, buscar, sale, sale_2, quienes, puerta, encontrado, sprite, cuadros, capa, proxima, pista_de}
var encontrados := 0
var total := 0
var estado := "contar"                   ## contar, buscando, fin
var _cerca := ""                         ## el lugar al lado del que está Rena ("" ninguno)
var _boton: Button
var _capa_ui: CanvasLayer


func jugar() -> void:
	zona = sala.zona
	var chicos := {"oco": zona.oco}
	for i in sala.chicos.size():
		chicos[i] = sala.chicos[i].p
	_cargar_lugares("escondidas", "patio", sala, POR_DEFECTO_PATIO, OCUPADOS_PATIO, chicos)
	if cuarto:
		_cargar_lugares("escondidas_cuarto", "cuarto", cuarto, POR_DEFECTO_CUARTO, OCUPADOS_CUARTO, chicos)
		cuarto.escondidas = self
		# La puerta de MUJERES da pistas mientras quede alguna nena adentro.
		var adentro := []
		for id in OCUPADOS_CUARTO:
			adentro.append(id)
		lugares.bano_mujeres.pista_de = adentro
	_capa_ui = CanvasLayer.new()
	_capa_ui.layer = 8
	add_child(_capa_ui)
	_boton = Ui.boton("", 9)
	Ui.tono_boton(_boton, "rosa")
	_boton.visible = false
	_boton.pressed.connect(func() -> void: _buscar(_cerca))
	_capa_ui.add_child(_boton)
	await _contar()
	estado = "buscando"
	zona.hud.etiqueta_contador = Guion.texto("chaco_2/textos", "contador_escondidas")
	zona.hud.set_contador(0, total)
	zona.hud.set_objetivo(Guion.texto("chaco_2/textos", "objetivo_escondidas"))
	await Guion.correr("chaco_2/escondidas_empieza", sala)
	zona.bloqueado = false
	await terminado
	_capa_ui.queue_free()


func _cargar_lugares(clave: String, lado: String, en_sala, por_defecto: Dictionary, ocupados: Dictionary,
		chicos: Dictionary) -> void:
	var datos := {}
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		var j = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
		if j is Dictionary and j.has(clave):
			datos = j[clave]
	var puertas: Dictionary = PUERTAS.get(lado, {})
	for id in por_defecto:
		var d: Dictionary = por_defecto[id].duplicate(true)
		if datos.has(id):
			d.merge(datos[id], true)
		var l := {"sala": en_sala, "buscar": _v(d.buscar),
			"sale": _v(d.sale) if d.get("sale") != null else _v(d.buscar),
			"sale_2": _v(d.sale_2) if d.get("sale_2") != null else null,
			"quienes": [], "puerta": puertas.get(id, ""), "encontrado": false, "sprite": null, "cuadros": 1,
			"capa": null, "proxima": randf_range(2.0, 6.0), "pista_de": []}
		for q in ocupados.get(id, []):
			l.quienes.append(chicos[q])
		total += l.quienes.size()
		# El dibujo de la pista: una tira de cuadros; el 0 es "no pasa nada".
		var ruta := ARTE + String(d.pista) if d.get("pista") != null else ""
		if ruta != "" and ResourceLoader.exists(ruta):
			var s := Sprite2D.new()
			s.texture = load(ruta)
			l.cuadros = int(d.get("cuadros", 1))
			s.hframes = maxi(1, l.cuadros)
			s.centered = false
			var oy := float(d.orden_y) if d.get("orden_y") != null else float(d.esquina[1])
			s.position = Vector2(d.esquina[0], oy)
			s.offset = Vector2(0, d.esquina[1] - oy)
			en_sala.mundo.add_child(s)
			l.sprite = s
		if d.get("temblar_capa") != null and "capas_sprites" in en_sala:
			l.capa = en_sala.capas_sprites.get(String(d.temblar_capa))
		# El lugar se puede señalar con el mouse (Rena camina hasta ahí; buscar es con el botón).
		var z: Array = d.zona
		var b: Bloque = en_sala.bloque(Vector2(z[0] + z[2] / 2.0, z[1] + z[3]), Vector2(z[2], z[3]),
			Color(0, 0, 0, 0), "", _texto_boton(id), func() -> void: pass)
		b.punto_llegada_relativo = l.buscar - b.position
		l.bloque = b
		lugares[id] = l


func _v(a) -> Vector2:
	return Vector2(a[0], a[1])


func _texto_boton(id: String) -> String:
	return Guion.texto("chaco_2/textos", "buscar_" + id)


## El punto de la puerta de una sala (para salir caminando por ahí).
func _puerta_de(en_sala) -> Vector2:
	for id in lugares:
		if lugares[id].sala == en_sala and lugares[id].puerta != "":
			return lugares[id].buscar
	return en_sala.punto_entrada("")


# --- Contar ------------------------------------------------------------------------------------

func _contar() -> void:
	zona.bloqueado = true
	zona.hud.set_objetivo("")
	var r: Personaje = zona.rena
	r.ir_a(sala.marcas.mastil + Vector2(44, 30))      # lejos del cantero, que es un escondite
	await r.llego
	r.direccion = "arriba"
	r.de_espaldas = true
	await Guion.correr("chaco_2/escondidas_antes", sala)
	await zona.fundir(1.0, 0.7)
	# Se esconden todos (mientras Rena cuenta con los ojos tapados).
	zona.oco.seguir_a = null
	for id in lugares:
		var l: Dictionary = lugares[id]
		for p in l.quienes:
			p.frenar()
			if l.sala != sala:
				zona.mover_a_sala(p, l.sala)
			p.visible = false
			p.position = l.sale
	await Guion.correr("chaco_2/escondidas_cuenta", sala)
	r.de_espaldas = false
	r.direccion = "abajo"
	await zona.fundir(0.0, 0.9)


# --- Buscar ------------------------------------------------------------------------------------

func _process(delta: float) -> void:
	if estado != "buscando":
		return
	var aca = zona.sala_actual
	var r: Vector2 = zona.rena.position
	# Las pistas: cada escondite ocupado se mueve cada tanto; más seguido si Rena anda cerca.
	for id in lugares:
		var l: Dictionary = lugares[id]
		if l.sala != aca or l.encontrado or not _da_pistas(l):
			continue
		l.proxima -= delta
		if l.proxima <= 0.0:
			var cerca := r.distance_to(l.buscar) < 110.0
			l.proxima = randf_range(2.0, 3.5) if cerca else randf_range(4.0, 7.5)
			_pista(l, cerca)
	# El botón: el lugar más cercano, si está a mano.
	var mejor := ""
	var dist := CERCA
	for id in lugares:
		var l: Dictionary = lugares[id]
		if l.sala != aca or l.encontrado:
			continue
		var d: float = r.distance_to(l.buscar)
		if d < dist:
			dist = d
			mejor = id
	if zona.bloqueado or Dialogo.activo:
		mejor = ""
	if mejor != _cerca:
		_cerca = mejor
		_boton.visible = mejor != ""
		if mejor != "":
			_boton.text = _texto_boton(mejor)
			_boton.size = _boton.get_combined_minimum_size()
			var p: Vector2 = lugares[mejor].buscar + Vector2(-_boton.size.x / 2.0, -52)
			_boton.position = Vector2(clampf(p.x, 4, 476 - _boton.size.x), clampf(p.y, 30, 240))


func _da_pistas(l: Dictionary) -> bool:
	if not l.quienes.is_empty():
		return true
	for otro in l.pista_de:
		if not lugares[otro].encontrado:
			return true
	return false


func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and not event.echo and event.is_action("accion") and _cerca != "" and estado == "buscando":
		get_viewport().set_input_as_handled()
		_buscar(_cerca)


func _pista(l: Dictionary, cerca: bool) -> void:
	if cerca:
		Sonido.efecto("click", -16.0, randf_range(0.7, 0.9))
	if l.capa != null:
		var c: Sprite2D = l.capa
		var base := c.offset
		var tw: Tween = c.create_tween()
		for k in 5:
			tw.tween_property(c, "offset", base + Vector2(1 if k % 2 == 0 else -1, 0), 0.07)
		tw.tween_property(c, "offset", base, 0.07)
	if l.sprite != null and l.cuadros > 1:
		var s: Sprite2D = l.sprite
		for f in range(1, l.cuadros):
			s.frame = f
			await get_tree().create_timer(0.12).timeout
		s.frame = 0


func _buscar(id: String) -> void:
	if id == "" or estado != "buscando" or zona.bloqueado or not lugares.has(id):
		return
	var l: Dictionary = lugares[id]
	if l.encontrado:
		return
	_cerca = ""
	_boton.visible = false
	if l.puerta != "":
		var desde: String = zona.salas.find_key(zona.sala_actual)
		await zona.cambiar_sala(l.puerta, desde)
		return
	zona.bloqueado = true
	zona.rena.frenar()
	zona.rena.saltar()
	await get_tree().create_timer(0.45).timeout
	if l.quienes.is_empty():
		Efectos.burbuja(zona.rena, Guion.siguiente("chaco_2/escondidas_nada"), 1.3, 44.0)
		await get_tree().create_timer(0.6).timeout
		zona.bloqueado = false
		return
	l.encontrado = true
	if l.sprite != null:
		l.sprite.frame = 0
	Efectos.burbuja(zona.rena, Guion.siguiente("chaco_2/escondidas_piedra_libre"), 1.3, 44.0)
	Sonido.efecto("brillo")
	await get_tree().create_timer(0.5).timeout
	var k := 0
	for p in l.quienes:
		p.position = l.sale_2 if k == 1 and l.sale_2 != null else l.sale + Vector2(k * 12, k * 3)
		p.visible = true
		p.modulate = Color.WHITE
		p.pose = ""
		p.saltar()
		encontrados += 1
		k += 1
	zona.hud.set_contador(encontrados, total)
	if l.quienes.has(zona.oco):
		await Guion.correr("chaco_2/escondidas_oco", sala)
	else:
		Efectos.burbuja(l.quienes[0], Guion.siguiente("chaco_2/escondidas_encontrado"), 1.4, 30.0)
		await get_tree().create_timer(0.9).timeout
	# Se van a esperar al mástil (la "base"); las del cuarto salen primero por la puerta.
	for p in l.quienes:
		_a_la_base(p, encontrados - l.quienes.size() + l.quienes.find(p), l.sala)
	if encontrados >= total:
		estado = "fin"
		zona.hud.set_objetivo("")
		await get_tree().create_timer(1.2).timeout
		if zona.sala_actual != sala:
			await zona.cambiar_sala("colonia", zona.salas.find_key(zona.sala_actual))
			zona.bloqueado = true
			await get_tree().create_timer(0.6).timeout
		terminado.emit()
		return
	zona.bloqueado = false


func _base(n: int) -> Vector2:
	return sala.marcas.mastil + Vector2(28 + (n % 5) * 14, 6 + (n / 5) * 12)


func _a_la_base(p: Personaje, n: int, de_sala) -> void:
	p.velocidad = 80.0
	if de_sala != sala:
		p.ir_a(_puerta_de(de_sala))
		await get_tree().create_timer(1.6).timeout
		zona.mover_a_sala(p, sala)
		p.frenar()
		p.position = lugares.bano_mujeres.buscar + Vector2(0, 6)
		p.visible = true
	p.ir_a(_base(n))


## Para el olfato del perro: el escondite ocupado más cercano que falta, en la sala donde está Rena (o
## la puerta del cuarto, si los que faltan están adentro).
func objetivo_olfato() -> Variant:
	var mejor = null
	var aca = zona.sala_actual
	for id in lugares:
		var l: Dictionary = lugares[id]
		if l.encontrado or l.quienes.is_empty():
			continue
		var destino: Vector2 = l.buscar if l.sala == aca else _puerta_de(aca)
		if mejor == null or zona.rena.position.distance_to(destino) < zona.rena.position.distance_to(mejor):
			mejor = destino
	return mejor


# --- Bot ---------------------------------------------------------------------------------------

func bot() -> void:
	while estado != "buscando" and is_inside_tree():
		await get_tree().process_frame
	await zona.bot_esperar_libre()
	await zona.bot_foto("c2_02b_escondidas")
	# Primero un lugar vacío, después los ocupados del patio, después el cuarto.
	var orden := ["banco"]
	for id in OCUPADOS_PATIO:
		orden.append(id)
	if cuarto:
		orden += ["bano_mujeres", "rincon"]
		for id in OCUPADOS_CUARTO:
			orden.append(id)
	for id in orden:
		if estado != "buscando" or not is_inside_tree():
			break
		await zona.bot_esperar_libre()
		var l: Dictionary = lugares[id]
		if zona.sala_actual != l.sala:
			await zona.bot_esperar_sala(l.sala)
			await zona.bot_esperar_libre()
		zona.rena.ir_a(l.buscar)
		await zona.rena.llego
		if id == "banco":
			await zona.bot_esperar(0.3)
			await zona.bot_foto("c2_02c_boton")
		if id in ["arbol", "columna", "bano_mujeres", "bolsa", "escritorio", "pupitres"]:
			l.proxima = 0.0
			await zona.bot_esperar(0.5)
			await zona.bot_foto("c2_02d_pista_" + id)
		await zona.bot_esperar(0.3)
		_buscar(id)
		await zona.bot_esperar(0.3)
	while estado == "buscando" and is_inside_tree():
		await get_tree().process_frame
	print("[bot] escondidas: %d/%d" % [encontrados, total])
