extends Sala
## El cuarto de Rena (el hub), en cajas grises. Desde acá se entra a todo:
##   - **La pared de fotos:** un marco por recuerdo, en el orden del juego. El marco de un recuerdo que
##     ya se abrió (según la fecha) **brilla**: tocándolo se entra. El de uno terminado tiene su foto
##     (tocándola se mira). El de uno que todavía no se abrió dice en cuántos días.
##   - **El buzón:** una postal de Oco por día (las de los días sin jugar se acumulan).
##   - **El escritorio:** la carta, con los pedazos que ya juntó.
##   - **Las velas:** rezar con una velita, una por día. Lo que escribe no se guarda nunca.
##   - **La ventana:** qué día del viaje es y cuánto falta para que vuelva Oco.
## La foto de la zona recién terminada aparece animada. Textos en `dialogos/cuarto.txt`.
## El prólogo usa esta misma habitación (prologo/cuarto_prologo.gd).

const MARCO := Vector2(28, 20)
const PARED_FOTOS := Rect2(126, 28, 228, 62)
const COLORES_FOTO := [
	Color(0.95, 0.72, 0.45), Color(0.9, 0.55, 0.5), Color(0.98, 0.85, 0.45), Color(0.6, 0.75, 0.55),
	Color(0.55, 0.65, 0.85), Color(0.95, 0.9, 0.75), Color(0.85, 0.6, 0.4), Color(0.45, 0.5, 0.75),
	Color(0.75, 0.6, 0.8), Color(0.6, 0.8, 0.8), Color(0.95, 0.65, 0.6), Color(1.0, 0.95, 0.85),
]

# El arte (Fable): el fondo sin muebles, y los muebles como imagen de su bloque (así se ordenan por Y con Rena).
const FONDO := preload("res://arte/escenarios/cuarto/capas/cuarto_base.png")
const CORCHO := preload("res://arte/escenarios/cuarto/corcho.png")
const IMG_CAMA := preload("res://arte/escenarios/cuarto/capas/cama.png")
const IMG_MESITA := preload("res://arte/escenarios/cuarto/capas/mesita.png")
const IMG_ESCRITORIO := preload("res://arte/escenarios/cuarto/capas/escritorio.png")
const IMG_BUZON := preload("res://arte/escenarios/cuarto/buzon_vacio.png")
const IMG_BUZON_CARTA := preload("res://arte/escenarios/cuarto/buzon_con_carta.png")
const IMG_MARCO := preload("res://arte/escenarios/cuarto/marco_vacio.png")
const IMG_MARCO_BRILLA := preload("res://arte/escenarios/cuarto/marco_brilla.png")
const IMG_VELA := preload("res://arte/escenarios/cuarto/vela_prendida.png")
## El lienzo del atril que está al lado del escritorio (dentro de la capa del escritorio): ahí se ve, en
## chiquito, la última pintura de Rena (las de Areco). Click en el atril: la galería.
const ATRIL_LIENZO := Rect2(408, 148, 22, 28)       ## el lienzo crema del caballete (vertical)
const DIBUJOS_OCO := ["oco_dibuja_rena", "oco_dibuja_kipper", "oco_dibuja_sanlorenzo"]

var foto_animando := false
var marcos_bloque := {}     ## id de zona -> el bloque clickeable de su marco (o su foto)
var buzon: Bloque
var escritorio: Bloque
var mesita: Bloque
var ventana: Bloque
var puerta: Bloque
var atril: Bloque
var _ultima_pintura: Texture2D = null
var _lienzo_atril: Node2D                   ## dibuja la pintura arriba de la capa del escritorio
var con_pared := true       ## el prólogo la apaga hasta que se abre el regalo
var _marcos := {}           ## id de zona -> posición del marco (abajo al centro)
var _t := 0.0


func construir() -> void:
	limites = Rect2(30, 116, 420, 140)
	# Dos filas de marcos; si son más de 12 recuerdos, más columnas y más juntas (siempre centradas).
	var ids := _recuerdos()
	var columnas := maxi(6, ceili(ids.size() / 2.0))
	var paso := minf(39.0, (PARED_FOTOS.size.x - 4.0) / columnas)
	var x0 := PARED_FOTOS.get_center().x - paso * (columnas - 1) / 2.0
	for i in ids.size():
		var columna := i % columnas
		var fila := i / columnas
		_marcos[ids[i]] = Vector2(roundf(x0 + columna * paso), PARED_FOTOS.position.y + 26 + fila * 30)
	var cama := bloque(Vector2(80, 196), Vector2(92, 50), Color(0.95, 0.8, 0.55), "", "Cama", _cama)
	cama.punto_llegada_relativo = Vector2(48, -6)
	ventana = bloque(Vector2(58, 76), Vector2(60, 50), Color(0, 0, 0, 0), "", "Ventana", _ventana)
	ventana.punto_llegada_relativo = Vector2(0, 48)
	puerta = bloque(Vector2(432, 116), Vector2(40, 66), Color(0.6, 0.42, 0.3), "", "Puerta", _puerta)
	puerta.punto_llegada_relativo = Vector2(0, 10)
	buzon = bloque(Vector2(394, 92), Vector2(20, 16), Color(0.85, 0.35, 0.3), "", "Buzón", _buzon)
	buzon.punto_llegada_relativo = Vector2(0, 32)
	escritorio = bloque(Vector2(370, 200), Vector2(64, 26), Color(0.62, 0.45, 0.32), "", "Escritorio", _carta)
	escritorio.punto_llegada_relativo = Vector2(0, 14)
	mesita = bloque(Vector2(150, 172), Vector2(22, 18), Color(0.7, 0.52, 0.36), "", "Mesita de luz", _velas)
	mesita.punto_llegada_relativo = Vector2(0, 14)
	atril = bloque(Vector2(419, 201), Vector2(26, 60), Color(0, 0, 0, 0), "", Guion.texto("areco/textos", "galeria"), _galeria)
	atril.punto_llegada_relativo = Vector2(-4, 10)
	_lienzo_atril = Node2D.new()
	_lienzo_atril.position = Vector2(0, 200.5)       # justo delante del escritorio (orden por Y)
	_lienzo_atril.draw.connect(_dibujar_atril)
	mundo.add_child(_lienzo_atril)
	marcas = {"centro": Vector2(240, 190), "puerta": Vector2(432, 128), "pared": Vector2(240, 124)}
	_vestir(cama, IMG_CAMA, Vector2(33, 133))
	_vestir(mesita, IMG_MESITA, Vector2(139, 154))
	_vestir(escritorio, IMG_ESCRITORIO, Vector2(320, 141))
	_vestir(buzon, IMG_BUZON, Vector2(384, 76))
	for b in [ventana, puerta]:
		b.color = Color(0, 0, 0, 0)
	if con_pared:
		armar_pared()


## Le pone a un bloque su dibujo, con la esquina de arriba a la izquierda en `esquina` (coordenadas de la sala).
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, Ambiente.animadas("cuarto/capas/cuarto_base") + [{"tipo": "polvo", "rect": Rect2(30, 40, 110, 110), "color": Color(1, 0.95, 0.8)}])

func _vestir(b: Bloque, img: Texture2D, esquina: Vector2) -> void:
	b.imagen = img
	b.imagen_esquina = esquina - b.position


## Los marcos de la pared: foto (terminada), marco que brilla (abierta) o cerrado.
func armar_pared() -> void:
	con_pared = true
	var ids := _recuerdos()
	for i in ids.size():
		var id: String = ids[i]
		if id in Estado.datos.zonas_completadas and id != Juego.recien_completada:
			marcos_bloque[id] = _poner_foto(id, i)
		elif id not in Estado.datos.zonas_completadas:
			var abierto := Calendario.zona_abierta(id)
			var nombre := Guion.texto("cuarto/textos", "foto_" + id) if abierto else Guion.texto("cuarto/textos", "marco_cerrado")
			var b := bloque(_marcos[id], MARCO - Vector2(2, 2), Color(1, 1, 1, 0.0), "", nombre, _tocar_marco.bind(id))
			b.punto_llegada_relativo = Vector2(0, 124 - _marcos[id].y)
			marcos_bloque[id] = b
	queue_redraw()


func punto_entrada(desde: String) -> Vector2:
	if _marcos.has(desde):
		return Vector2(_marcos[desde].x, 132)
	return Vector2(240, 200)


func al_entrar(_desde: String) -> void:
	var pinturas := Estado.pinturas()
	_ultima_pintura = pinturas[-1].textura if not pinturas.is_empty() else null
	atril.clickeable = _ultima_pintura != null
	_lienzo_atril.queue_redraw()
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = zona.rena.position + Vector2(-16, 6)
	zona.duna.seguir_a = zona.rena


func despues_de_entrar(_desde: String) -> void:
	var nueva := Juego.recien_completada
	if nueva != "" and _marcos.has(nueva):
		Juego.recien_completada = ""
		await _foto_nueva(nueva)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if not con_pared:
		return ""
	if _proximo_recuerdo() != "":
		return Guion.texto("cuarto/textos", "objetivo")
	if _postal_nueva() >= 0:
		return Guion.texto("cuarto/textos", "objetivo_postal")
	var prox := Calendario.proxima_apertura()
	if prox.is_empty():
		return Guion.texto("cuarto/textos", "objetivo_todo")
	return Guion.texto("cuarto/textos", "objetivo_esperar", {"dias": prox.dias})


func objetivo_olfato() -> Variant:
	var id := _proximo_recuerdo()
	if id != "":
		return marcos_bloque[id].punto_llegada()
	if _postal_nueva() >= 0:
		return buzon.punto_llegada()
	return null


## El primer recuerdo abierto que todavía no se jugó ("" si no hay).
func _proximo_recuerdo() -> String:
	for id in _recuerdos():
		if Calendario.zona_abierta(id) and not Estado.zona_completada(id) and Juego.ESCENAS.has(id):
			return id
	return ""


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()   # el brillo de los marcos abiertos y las velitas


# --- Fotos y marcos -------------------------------------------------------------

func _recuerdos() -> Array:
	var ids := []
	for id in Calendario.APERTURA_ZONAS:
		if id != "prologo":
			ids.append(id)
	return ids


func _tocar_marco(id: String) -> void:
	if not Calendario.zona_abierta(id):
		var dias := Calendario.dias_para_abrir(id)
		Efectos.burbuja(zona.rena, Guion.texto("cuarto/textos", "falta_un_dia" if dias == 1 else "faltan_dias",
				{"dias": dias}), 1.8, zona.rena.tamano.y)
		return
	if not Juego.ESCENAS.has(id):
		Efectos.burbuja(zona.rena, Guion.texto("cuarto/textos", "todavia_no"), 1.8, zona.rena.tamano.y)
		return
	_ir_a(id)


func _poner_foto(id: String, indice: int) -> Bloque:
	var titulo := Guion.texto("cuarto/textos", "foto_" + id)
	var foto := bloque(_marcos[id] - Vector2(0, 2), MARCO - Vector2(4, 4), COLORES_FOTO[indice % COLORES_FOTO.size()], "",
			titulo, _mirar_foto.bind(id))
	foto.punto_llegada_relativo = Vector2(0, 124 - _marcos[id].y)
	# Si en la zona se sacó una foto de verdad (la del GM en el cumple), va esa, recortada al marco.
	var tex := Polaroid.cargar(id)
	if tex != null:
		var s := Sprite2D.new()
		s.texture = tex
		var lado := foto.tamano
		var alto_tex := float(tex.get_height())
		var ancho_recorte := alto_tex * lado.x / lado.y
		s.region_enabled = true
		s.region_rect = Rect2((tex.get_width() - ancho_recorte) / 2.0, 0, ancho_recorte, alto_tex)
		s.scale = Vector2.ONE * lado.y / alto_tex
		s.position = Vector2(0, -lado.y / 2.0)
		foto.add_child(s)
	return foto


func _foto_nueva(id: String) -> void:
	foto_animando = true
	zona.bloqueado = true
	await zona.get_tree().create_timer(0.5).timeout
	if marcos_bloque.has(id):
		clickeables.erase(marcos_bloque[id])
		marcos_bloque[id].queue_free()
	var foto := _poner_foto(id, _recuerdos().find(id))
	marcos_bloque[id] = foto
	foto.scale = Vector2(2.2, 2.2)
	foto.modulate = Color(3, 3, 3, 0)
	var tw := foto.create_tween().set_parallel()
	tw.tween_property(foto, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(foto, "modulate", Color.WHITE, 0.7)
	Sonido.efecto("campanita", 0.0, 1.0, 0.0)
	await tw.finished
	Efectos.confeti(self, foto.position + Vector2(0, -10))
	zona.bloqueado = false
	await Guion.correr("cuarto/foto_nueva", self, {"zona": Guion.texto("cuarto/textos", "foto_" + id)})
	foto_animando = false


func _mirar_foto(id: String) -> void:
	var titulo := Guion.texto("cuarto/textos", "foto_" + id)
	var tex := Polaroid.cargar(id)
	var grande: Polaroid = Polaroid.mostrar(self, tex, titulo) if tex != null else null
	await Guion.correr("cuarto/mirar_foto", self, {"zona": titulo})
	if grande != null:
		grande.cerrar()


func _ir_a(id: String) -> void:
	zona.bloqueado = true
	await zona.fundir(1.0, 0.4)
	Juego.ir_a(id)


# --- El buzón (las postales) ----------------------------------------------------

## El primer día con postal sin leer (-1 si no hay).
func _postal_nueva() -> int:
	for dia in Calendario.postales_disponibles():
		if dia not in Estado.datos.postales_leidas:
			return dia
	return -1


func _buzon() -> void:
	var dia := _postal_nueva()
	var postales := Guion.lista("postales/postales")
	if dia < 0:
		if Estado.datos.postales_leidas.is_empty():
			Efectos.burbuja(zona.rena, Guion.texto("cuarto/textos", "buzon_vacio"), 1.8, zona.rena.tamano.y)
			return
		# Releer las que ya leyó.
		var todas := []
		var leidas: Array = Estado.datos.postales_leidas.duplicate()
		leidas.sort()
		for d in leidas:
			todas.append("%s %d: %s" % [Guion.texto("cuarto/textos", "dia"), int(d) + 1, _texto_postal(postales, int(d))])
		zona.bloqueado = true
		await Hoja.mostrar(zona, Guion.texto("cuarto/textos", "postales_todas"), todas)
		zona.bloqueado = false
		return
	zona.bloqueado = true
	Sonido.efecto("papel")
	await Hoja.mostrar(zona, Guion.texto("cuarto/textos", "postal_titulo", {"dia": dia + 1}),
			[_texto_postal(postales, dia)], Guion.texto("cuarto/textos", "postal_firma"))
	Estado.datos.postales_leidas.append(dia)
	Estado.guardar()
	zona.bloqueado = false
	zona.hud.set_objetivo(texto_objetivo())


func _texto_postal(postales: Array, dia: int) -> String:
	if dia < postales.size():
		return postales[dia]
	return Guion.texto("cuarto/textos", "postal_falta", {"dia": dia + 1})


# --- La carta -------------------------------------------------------------------

func _carta() -> void:
	var tiene: Array = Estado.datos.pedazos_carta
	if tiene.is_empty():
		Efectos.burbuja(zona.rena, Guion.texto("cuarto/textos", "carta_vacia"), 1.8, zona.rena.tamano.y)
		return
	var parrafos := []
	var hueco := false
	var total := 0
	for id in Calendario.APERTURA_ZONAS:
		if not Guion.existe("carta/" + id):
			continue
		total += 1
		if id in tiene:
			parrafos.append_array(Guion.lista("carta/" + id))
			hueco = false
		elif not hueco:
			parrafos.append("( … )")
			hueco = true
	zona.bloqueado = true
	await Hoja.mostrar(zona, Guion.texto("cuarto/textos", "carta_titulo"), parrafos,
			Guion.texto("cuarto/textos", "carta_pie", {"n": tiene.size(), "total": total}))
	zona.bloqueado = false


# --- Las velas ------------------------------------------------------------------

func _velas() -> void:
	var hoy := Calendario.dia_del_viaje()
	if Estado.datos.ultima_vela == hoy:
		await Guion.correr("cuarto/vela_ya", self)
		return
	zona.bloqueado = true
	var prendio := await RezarConVela.mostrar(zona)
	zona.bloqueado = false
	if prendio:
		Estado.datos.velas += 1
		Estado.datos.ultima_vela = hoy
		Estado.guardar()
		Sonido.efecto("campanita")
		Efectos.texto_flotante(self, mesita.position + Vector2(0, -26), "✦", Color(1, 0.85, 0.4))
		await Guion.correr("cuarto/vela_prendida", self, {"velas": Estado.datos.velas})


# --- Lo demás -----------------------------------------------------------------

func _cama() -> void:
	await Guion.correr("cuarto/cama", self)


func _ventana() -> void:
	var dia := Calendario.dia_del_viaje()
	await Guion.correr("cuarto/ventana", self, {"antes": Calendario.antes_del_viaje(), "dia": dia + 1,
			"faltan": maxi(0, Calendario.dia_de_la_vuelta() - dia), "vuelve_hoy": dia >= Calendario.dia_de_la_vuelta()})


func _puerta() -> void:
	await Guion.correr("cuarto/puerta", self)


## La galería: las pinturas de Rena (de la más nueva a la más vieja), los dibujos de Oco de ese día y el
## de Jesús que les hizo el pintor de Areco.
func _galeria() -> void:
	var lista := []
	var pinturas := Estado.pinturas()
	pinturas.reverse()
	for p in pinturas:
		lista.append({"textura": p.textura, "titulo": p.titulo, "foto": "galeria"})
	if Estado.zona_completada("areco"):
		var dir := "res://arte/escenarios/areco/objetos/"
		for d in DIBUJOS_OCO:
			if ResourceLoader.exists(dir + d + ".png"):
				lista.append({"textura": load(dir + d + ".png"), "titulo": Guion.texto("areco/textos", d.replace("oco_dibuja_", "dibujo_oco_"))})
		if ResourceLoader.exists(dir + "dibujo_jesus.png"):
			lista.append({"textura": load(dir + "dibujo_jesus.png"), "titulo": Guion.texto("areco/textos", "titulo_jesus")})
	if lista.is_empty():
		Efectos.burbuja(zona.rena, Guion.texto("areco/textos", "galeria_vacia"), 1.6, zona.rena.tamano.y + 26.0)
		return
	var marco_ruta := "res://arte/escenarios/cuarto/marco_galeria.png"
	var marco: Texture2D = load(marco_ruta) if ResourceLoader.exists(marco_ruta) else null
	var interior := Vector2.ZERO
	var json := "res://arte/escenarios/areco/objetos/objetos.json"
	if FileAccess.file_exists(json):
		var d = JSON.parse_string(FileAccess.get_file_as_string(json))
		if d is Dictionary and d.has("marco_galeria_interior"):
			interior = Vector2(d.marco_galeria_interior[0], d.marco_galeria_interior[1])
	await Vista.mostrar(zona, lista, 0, marco, interior)


## La última pintura de Rena, en chiquito, en el lienzo del atril (apaisada, centrada en el lienzo).
func _dibujar_atril() -> void:
	if _ultima_pintura == null:
		return
	var r := Rect2(ATRIL_LIENZO.position - _lienzo_atril.position, ATRIL_LIENZO.size)
	_lienzo_atril.draw_rect(r, Color("#fffdf6"))           # tapa el cuadrito de flores que trae el dibujo
	_lienzo_atril.draw_texture_rect(_ultima_pintura, Rect2(r.position + Vector2(1, 7), Vector2(20, 14)), false)


func _draw() -> void:
	draw_texture(FONDO, Vector2.ZERO)
	# Las velas en la mesita (una por cada vez que rezó; todas prendidas, titilando). Entran dos filas.
	var velas: int = mini(Estado.datos.velas, 12)
	for k in velas:
		var p := Vector2(141 + (k % 6) * 3.2 + (k / 6) * 1.6, 146 - (k / 6) * 4)
		var cuadro := int(_t * 6.0 + k * 1.7) % 2
		draw_texture_rect_region(IMG_VELA, Rect2(p.round(), Vector2(4, 9)), Rect2(cuadro * 4, 0, 4, 9))
	# El buzón con postal nueva
	var hay_postal := con_pared and _postal_nueva() >= 0
	if buzon.imagen != (IMG_BUZON_CARTA if hay_postal else IMG_BUZON):
		buzon.imagen = IMG_BUZON_CARTA if hay_postal else IMG_BUZON
		buzon.queue_redraw()
	if hay_postal:
		draw_string(ThemeDB.fallback_font, buzon.position + Vector2(-3, -20 + sin(_t * 4.0) * 1.5), "!",
				HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.85, 0.25, 0.3))
	if not con_pared:
		return
	# La pared de fotos: el corcho con los marcos
	draw_texture(CORCHO, PARED_FOTOS.position)
	for id in _marcos:
		var p: Vector2 = _marcos[id]
		var r := Rect2(p - Vector2(MARCO.x / 2.0, MARCO.y), MARCO)
		var abierto := Calendario.zona_abierta(id) and not Estado.zona_completada(id)
		if abierto and Juego.ESCENAS.has(id):
			draw_texture(IMG_MARCO_BRILLA, r.position, Color(1, 1, 1, 0.75 + 0.25 * sin(_t * 3.0)))
			draw_rect(r.grow(1.5 + sin(_t * 3.0)), Color(1, 0.85, 0.35, 0.8), false, 1.5)
		else:
			draw_texture(IMG_MARCO, r.position)
		if not Calendario.zona_abierta(id):
			draw_string(ThemeDB.fallback_font, r.position + Vector2(0, 14), "%dd" % Calendario.dias_para_abrir(id),
					HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 8, Color(0.5, 0.4, 0.35, 0.8))
