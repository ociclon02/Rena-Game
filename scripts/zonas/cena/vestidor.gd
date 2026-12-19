extends Sala
## La cena, parte 1: el vestidor. Rena se prepara para la cena frente al espejo: ropa, pelo, un
## detalle y abrigo. Duna (sentada en la cama) opina con un globito. Lo que elige queda en
## `zona.flags["ropa"]` y Oco hace un cumplido (torpe) en la mesa.
## Se juega con el mouse (las flechitas < >) o con el teclado (arriba/abajo elige la fila,
## izquierda/derecha cambia, Espacio en "¡Lista!").
## Las prendas salen de `cena/ropa (lista)`: categoria | id | nombre | color | Duna | cumplido.

const CATEGORIAS := ["ropa", "pelo", "detalle", "abrigo"]
const CENTRO_ESPEJO := Vector2(136, 150)
const PELO := Color(0.36, 0.22, 0.14)
const PIEL := Color(0.98, 0.82, 0.7)
const IMG_FONDO := preload("res://arte/escenarios/cena/vestidor_fondo.png")      ## 480×270, vidrio del espejo (62,20)-(209,253)
const IMG_DUNA := preload("res://arte/personajes/duna_grande/duna_grande_sentada_abajo.png")  ## 2 cuadros de 48×48
const FIGURAS := "res://arte/escenarios/cena/figuras/"
const ESQUINA_RENA := CENTRO_ESPEJO + Vector2(-60, -102)                         ## = (76, 48); capas de 120×204
const POS_DUNA := Vector2(454, 236)                                              ## las patas, sobre la cama

var prendas := {}                 ## categoria -> Array de {id, nombre, color, duna, cumplido}
var elegido := {}                 ## categoria -> índice
var cambios := 0

var _fila := 0
var _nombres := {}                ## categoria -> Label
var _filas: Array = []            ## PanelContainer por fila (para resaltar la del teclado)
var _boton_lista: Button
var _duna: Node2D
var _listo := false
var _texturas := {}               ## caché: nombre de capa -> Texture2D (o null si no hay PNG)


func construir() -> void:
	for c in CATEGORIAS:
		prendas[c] = []
		elegido[c] = 0
	for linea in Guion.lista("cena/ropa"):
		var p: PackedStringArray = linea.split("|")
		if p.size() < 5 or p[0].strip_edges() not in CATEGORIAS:
			push_error("cena/ropa: no entiendo \"%s\"" % linea)
			continue
		prendas[p[0].strip_edges()].append({
			"id": p[1].strip_edges(), "nombre": p[2].strip_edges(), "color": Color(p[3].strip_edges()),
			"duna": p[4].strip_edges(), "cumplido": p[5].strip_edges() if p.size() > 5 else "",
		})

	var raiz := Control.new()
	raiz.position = Vector2(262, 40)
	add_child(raiz)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 5)
	raiz.add_child(caja)
	var titulo := Ui.etiqueta(Guion.texto("cena/textos", "vestidor_titulo"), 11, Ui.ROSA)
	caja.add_child(titulo)
	for i in CATEGORIAS.size():
		var c: String = CATEGORIAS[i]
		var fila := Ui.panel(Ui.estilo_panel(Color(1, 0.97, 0.92, 0.0), Color(0, 0, 0, 0), 4, 2))
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 4)
		fila.add_child(h)
		var et := Ui.etiqueta(Guion.texto("cena/textos", "cat_" + c), 8, Ui.MARRON)
		et.custom_minimum_size = Vector2(44, 0)
		h.add_child(et)
		var menos := Ui.boton("<", 9)
		menos.pressed.connect(cambiar.bind(c, -1))
		h.add_child(menos)
		var nom := Ui.etiqueta("", 9)
		nom.custom_minimum_size = Vector2(98, 0)
		nom.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		h.add_child(nom)
		_nombres[c] = nom
		var mas := Ui.boton(">", 9)
		mas.pressed.connect(cambiar.bind(c, 1))
		h.add_child(mas)
		caja.add_child(fila)
		_filas.append(fila)
	_boton_lista = Ui.boton(Guion.texto("cena/textos", "vestidor_lista"), 10, "brillo")
	_boton_lista.pressed.connect(lista)
	caja.add_child(_boton_lista)
	var ayuda := Ui.etiqueta(Guion.texto("cena/textos", "vestidor_teclas"), 7, Color(0.55, 0.45, 0.4))
	caja.add_child(ayuda)

	_duna = Node2D.new()
	_duna.position = POS_DUNA + Vector2(0, -32)     # el globito, arriba de la cabeza
	add_child(_duna)
	_actualizar()


func al_entrar(_desde: String) -> void:
	zona.rena.visible = false
	cargar_ropa()


## Vuelve a poner lo que ya había elegido (si se cerró el juego a la mitad de la cena).
func cargar_ropa() -> void:
	var ropa: Dictionary = zona.flags.get("ropa", {})
	for c in CATEGORIAS:
		for i in prendas[c].size():
			if prendas[c][i].id == ropa.get(c, ""):
				elegido[c] = i
	_actualizar()


func despues_de_entrar(_desde: String) -> void:
	zona.bloqueado = true          # acá no se camina: se juega con los botones
	if not zona.flags.get("intro", false):
		await Guion.correr("cena/intro", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("cena/textos", "objetivo_vestidor")


## Pasa a la prenda siguiente (`paso` = 1) o a la anterior (-1) de la categoría `c`.
func cambiar(c: String, paso: int) -> void:
	if _listo or Dialogo.activo or prendas[c].is_empty():
		return
	elegido[c] = posmod(elegido[c] + paso, prendas[c].size())
	cambios += 1
	Sonido.efecto("pop", 0.0, 1.0 + 0.05 * paso)
	_actualizar()
	var p: Dictionary = prendas[c][elegido[c]]
	if p.duna != "":
		for hijo in _duna.get_children():
			hijo.queue_free()
		Efectos.burbuja(_duna, p.duna, 1.2, 14.0)
		if p.duna in ["<3", "¡guau!"]:
			Sonido.efecto("duna")


func prenda(c: String) -> Dictionary:
	return prendas[c][elegido[c]] if not prendas[c].is_empty() else {}


func lista() -> void:
	if _listo or Dialogo.activo:
		return
	_listo = true
	var ropa := {}
	for c in CATEGORIAS:
		ropa[c] = prenda(c).get("id", "")
	zona.flags["ropa"] = ropa
	zona.hud.set_objetivo("")
	await Guion.correr("cena/lista", self, {"cambios": cambios})
	zona.flags["vestida"] = true
	await zona.cambiar_sala("mesa", "vestidor")


## Los cumplidos de Oco para lo que eligió (el de la ropa siempre, y uno más al azar).
static func cumplidos(prendas_de: Dictionary, ropa: Dictionary) -> Array:
	var res := []
	var otros := []
	for c in CATEGORIAS:
		for p in prendas_de.get(c, []):
			if p.id == ropa.get(c, "") and p.cumplido != "":
				if c == "ropa":
					res.append(p.cumplido)
				else:
					otros.append(p.cumplido)
	if not otros.is_empty():
		res.append(otros.pick_random())
	return res


func _actualizar() -> void:
	for i in CATEGORIAS.size():
		var c: String = CATEGORIAS[i]
		if _nombres.has(c):
			_nombres[c].text = prenda(c).get("nombre", "")
	for i in _filas.size():
		var e: StyleBoxFlat = _filas[i].get_theme_stylebox("panel")
		e.bg_color = Color(1, 0.88, 0.9, 0.9) if i == _fila else Color(1, 0.97, 0.92, 0.0)
		e.border_color = Ui.ROSA if i == _fila else Color(0, 0, 0, 0)
	if _boton_lista:
		_boton_lista.add_theme_color_override("font_color", Ui.ROSA if _fila == CATEGORIAS.size() else Ui.TEXTO)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if _listo or Dialogo.activo:
		return
	var filas := CATEGORIAS.size() + 1
	if event.is_action_pressed("mover_arriba"):
		_fila = posmod(_fila - 1, filas)
	elif event.is_action_pressed("mover_abajo"):
		_fila = posmod(_fila + 1, filas)
	elif event.is_action_pressed("mover_izquierda") and _fila < CATEGORIAS.size():
		cambiar(CATEGORIAS[_fila], -1)
	elif event.is_action_pressed("mover_derecha") and _fila < CATEGORIAS.size():
		cambiar(CATEGORIAS[_fila], 1)
	elif event.is_action_pressed("accion") or event.is_action_pressed("ui_accept"):
		if _fila == CATEGORIAS.size():
			lista()
		else:
			cambiar(CATEGORIAS[_fila], 1)
	else:
		return
	get_viewport().set_input_as_handled()
	_actualizar()


# --- Dibujo ----------------------------------------------------------------------------

func _draw() -> void:
	# El cuarto, con el espejo grande y la cama.
	draw_texture(IMG_FONDO, Vector2.ZERO)
	# Duna sentada en la cama (la versión grande: está cerca). Cada tanto se le dobla una oreja.
	var oreja := 1 if fmod(Time.get_ticks_msec() / 1000.0, 5.0) > 4.2 else 0
	draw_texture_rect_region(IMG_DUNA, Rect2(POS_DUNA + Vector2(-24, -48), Vector2(48, 48)), Rect2(oreja * 48, 0, 48, 48))
	if _figura("vestidor_cuerpo") == null:
		_dibujar_rena(CENTRO_ESPEJO)
		return
	# Rena en el espejo, con lo que eligió (capas de abajo hacia arriba; "nada" no tiene PNG).
	var pelo: String = prenda("pelo").get("id", "")
	var detalle: String = prenda("detalle").get("id", "")
	_capa("vestidor_pelo_%s_atras" % pelo)
	_capa("vestidor_cuerpo")
	_capa("vestidor_ropa_%s" % prenda("ropa").get("id", ""))
	_capa("vestidor_abrigo_%s" % prenda("abrigo").get("id", ""))
	if detalle == "collar":
		_capa("vestidor_detalle_collar")
	_capa("vestidor_pelo_%s_frente" % pelo)
	if detalle in ["aros", "vincha", "lentes"]:
		_capa("vestidor_detalle_" + detalle)


func _figura(nombre: String) -> Texture2D:
	if not _texturas.has(nombre):
		var ruta := FIGURAS + nombre + ".png"
		_texturas[nombre] = load(ruta) if ResourceLoader.exists(ruta) else null
	return _texturas[nombre]


func _capa(nombre: String) -> void:
	var t := _figura(nombre)
	if t:
		draw_texture(t, ESQUINA_RENA)


## El dibujo viejo, en formas simples: sólo si falta vestidor_cuerpo.png.
func _dibujar_rena(c: Vector2) -> void:
	var ropa := prenda("ropa")
	var pelo := prenda("pelo")
	var detalle := prenda("detalle")
	var abrigo := prenda("abrigo")
	var col_ropa: Color = ropa.get("color", Color.GRAY)
	var cabeza := c + Vector2(0, -62)
	# Pelo de atrás (lo largo).
	match pelo.get("id", ""):
		"suelto":
			draw_rect(Rect2(cabeza + Vector2(-22, -6), Vector2(44, 52)), PELO)
		"trenza":
			for i in 5:
				draw_circle(cabeza + Vector2(16, 10 + i * 9), 5, PELO.lightened(0.05 * (i % 2)))
		"colita":
			draw_rect(Rect2(cabeza + Vector2(18, -10), Vector2(10, 34)), PELO)
		"media_cola":
			draw_rect(Rect2(cabeza + Vector2(-20, -4), Vector2(40, 40)), PELO)
	# El cuerpo según la ropa.
	var torso := Rect2(c + Vector2(-24, -38), Vector2(48, 58))
	match ropa.get("id", ""):
		"vestido":
			draw_colored_polygon(PackedVector2Array([c + Vector2(-20, -38), c + Vector2(20, -38),
				c + Vector2(36, 62), c + Vector2(-36, 62)]), col_ropa)
			for i in 6:
				draw_circle(c + Vector2(-20 + (i * 17) % 40, -20 + i * 13), 3, Color(1, 1, 1, 0.8))
		"jean_camisa":
			draw_rect(torso, col_ropa)
			draw_rect(Rect2(c + Vector2(-22, 20), Vector2(20, 72)), Color(0.3, 0.4, 0.65))
			draw_rect(Rect2(c + Vector2(2, 20), Vector2(20, 72)), Color(0.3, 0.4, 0.65))
		"buzo":
			draw_rect(Rect2(c + Vector2(-32, -38), Vector2(64, 76)), col_ropa)
			draw_rect(Rect2(c + Vector2(-18, 38), Vector2(14, 54)), Color(0.25, 0.25, 0.3))
			draw_rect(Rect2(c + Vector2(4, 38), Vector2(14, 54)), Color(0.25, 0.25, 0.3))
		"enterito":
			draw_rect(Rect2(c + Vector2(-24, -38), Vector2(48, 130)), col_ropa)
			draw_line(c + Vector2(0, 30), c + Vector2(0, 92), col_ropa.darkened(0.25), 2.0)
		_:  # pollera y sweater
			draw_rect(torso, col_ropa)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-24, 20), c + Vector2(24, 20),
				c + Vector2(32, 60), c + Vector2(-32, 60)]), Color(0.3, 0.3, 0.35))
	if ropa.get("id", "") in ["vestido", "pollera"]:
		draw_rect(Rect2(c + Vector2(-16, 60), Vector2(8, 32)), PIEL)
		draw_rect(Rect2(c + Vector2(8, 60), Vector2(8, 32)), PIEL)
	draw_rect(Rect2(c + Vector2(-20, 92), Vector2(16, 6)), Color(0.2, 0.15, 0.15))
	draw_rect(Rect2(c + Vector2(4, 92), Vector2(16, 6)), Color(0.2, 0.15, 0.15))
	# El abrigo, encima.
	var col_abrigo: Color = abrigo.get("color", Color.GRAY)
	match abrigo.get("id", ""):
		"campera":
			draw_rect(Rect2(c + Vector2(-30, -38), Vector2(16, 62)), col_abrigo)
			draw_rect(Rect2(c + Vector2(14, -38), Vector2(16, 62)), col_abrigo)
		"tapado":
			draw_rect(Rect2(c + Vector2(-32, -38), Vector2(18, 110)), col_abrigo)
			draw_rect(Rect2(c + Vector2(14, -38), Vector2(18, 110)), col_abrigo)
		"bufanda":
			draw_rect(Rect2(c + Vector2(-26, -44), Vector2(52, 16)), col_abrigo)
			draw_rect(Rect2(c + Vector2(8, -30), Vector2(12, 44)), col_abrigo)
	# La cabeza.
	draw_circle(cabeza, 20, PIEL)
	draw_rect(Rect2(cabeza + Vector2(-20, -22), Vector2(40, 12)), PELO)
	match pelo.get("id", ""):
		"rodete":
			draw_circle(cabeza + Vector2(0, -24), 10, PELO)
		"colita":
			draw_circle(cabeza + Vector2(20, -8), 4, Color(0.85, 0.3, 0.45))
		"media_cola":
			draw_circle(cabeza + Vector2(0, -20), 5, PELO.darkened(0.15))
	draw_circle(cabeza + Vector2(-7, 2), 2, Color(0.2, 0.15, 0.15))
	draw_circle(cabeza + Vector2(7, 2), 2, Color(0.2, 0.15, 0.15))
	draw_arc(cabeza + Vector2(0, 8), 5, 0.3, PI - 0.3, 8, Color(0.7, 0.3, 0.35), 1.5)
	# El detalle.
	var col_detalle: Color = detalle.get("color", Color.WHITE)
	match detalle.get("id", ""):
		"aros":
			draw_circle(cabeza + Vector2(-20, 8), 3, col_detalle)
			draw_circle(cabeza + Vector2(20, 8), 3, col_detalle)
		"collar":
			draw_arc(c + Vector2(0, -40), 12, 0.2, PI - 0.2, 12, col_detalle, 2.0)
		"vincha":
			draw_arc(cabeza, 20, PI + 0.4, TAU - 0.4, 14, col_detalle, 4.0)
		"lentes":
			draw_rect(Rect2(cabeza + Vector2(-14, -3), Vector2(12, 8)), col_detalle)
			draw_rect(Rect2(cabeza + Vector2(2, -3), Vector2(12, 8)), col_detalle)
			draw_line(cabeza + Vector2(-2, 0), cabeza + Vector2(2, 0), col_detalle, 1.5)


# --- Bot de prueba ------------------------------------------------------------------

func bot() -> void:
	await zona.bot_esperar(0.3)
	while Dialogo.activo:
		await get_tree().process_frame
	await zona.bot_foto("c01_vestidor")
	for i in 7:
		cambiar(CATEGORIAS[randi() % CATEGORIAS.size()], 1)
		await zona.bot_esperar(0.15)
	await zona.bot_foto("c02_vestida")
	print("[bot] cena: vestida con %s" % [elegido])
	lista()


func _process(_delta: float) -> void:
	queue_redraw()      # la oreja de Duna
