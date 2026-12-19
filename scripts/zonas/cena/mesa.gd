extends Sala
## La cena de frente, en primera persona (partes 2 y 3 de la cena).
##
## La pantalla es lo que se ve desde la silla: el de enfrente, la mesa, el jazmín en el florero y el
## plato propio. La jugadora decide adónde mira (mouse arriba/abajo, o flechitas):
##   - **Arriba**, a la cara del otro. Si él te mira justo cuando lo estás mirando, **se cruzan las
##     miradas**: los dos miran para otro lado, la vista se va al plato y el jazmín se mueve.
##     Antes de mirarte, las pupilas se le van hacia el centro: se puede bajar la vista a tiempo.
##   - **Abajo**, al plato: click (o Espacio) para comer un bocado. Masticando, no se puede hablar.
##     **Bocado y pregunta:** si te pregunta algo con la boca llena, contestás "¡Mmhmm!". Antes de
##     preguntar levanta las cejas, pero eso sólo se ve mirándolo… y mirándolo se cruzan las miradas.
##   - Cada tantos bocados, **una frase ambigua** de Oco, y la jugadora elige cómo la lee.
## `desde_oco` = true es el cambio de silla: la misma cena desde el lado de Oco (con los pensamientos
## de él, que son los mismos que los de ella). Textos en `dialogos/cena.txt`.

const BOCADOS_MESA := 10
const BOCADOS_SILLA := 5
const FRASES_EN := [3, 6, 9]          ## después de qué bocado viene cada frase (en la mesa)
const BOCADO_DE_DUNA := 5             ## cuándo se asoma el perro desconocido abajo de la mesa
const BAJADA := 130.0                 ## cuánto baja la vista al mirar el plato
const CABEZA := Vector2(240, 74)
const RADIO_CABEZA := 26.0
const PLATO := Vector2(240, 340)
const POS_JAZMIN := Vector2(378, 204)
const MASTICAR := 1.8                 ## segundos con la boca llena
const AVISO_MIRADA := 0.55            ## las pupilas van al centro antes de mirarte
const AVISO_PREGUNTA := 1.8           ## levanta las cejas antes de preguntar
const MIRA := {"plato": Vector2(0, 4), "ventana": Vector2(-5, 0), "mozo": Vector2(5, -1), "vos": Vector2.ZERO}
const PLATO_LEJOS := Vector2(240, 214)    ## el plato del de enfrente (ya está dibujado en mesa_mesa.png)

# --- El arte (fondos en arte/escenarios/cena, figuras en arte/escenarios/cena/figuras) ---------
const IMG_PARED := preload("res://arte/escenarios/cena/mesa_pared.png")        ## 480×200 en (0, 0)
const IMG_MESA := preload("res://arte/escenarios/cena/mesa_mesa.png")          ## 480×214 en (0, 186)
const IMG_MOZO := preload("res://arte/escenarios/cena/figuras/mesa_mozo.png")  ## 2 cuadros de 52×124
const IMG_SILLA := preload("res://arte/escenarios/cena/mesa_silla.png")   ## el respaldo: tapa al mozo
const IMG_MILANESA_LEJOS := preload("res://arte/escenarios/cena/comida_milanesa_lejos.png")
const IMG_ENSALADA_LEJOS := preload("res://arte/escenarios/cena/comida_ensalada_lejos.png")
const IMG_PAPA_LEJOS := preload("res://arte/escenarios/cena/comida_papa_lejos.png")
const IMG_LECHUGAS := [preload("res://arte/escenarios/cena/comida_lechuga_1.png"),
	preload("res://arte/escenarios/cena/comida_lechuga_2.png"),
	preload("res://arte/escenarios/cena/comida_lechuga_3.png")]
const IMG_TOMATE := preload("res://arte/escenarios/cena/comida_tomate.png")
const IMG_BOCADO := preload("res://arte/escenarios/cena/comida_milanesa_bocado.png")
const IMG_PAPA := preload("res://arte/escenarios/cena/comida_papa.png")
const IMG_DUNA_QUIETA := preload("res://arte/personajes/duna_grande/duna_grande_quieta_abajo.png")  ## 2 cuadros de 48×48
const IMG_DUNA_CORRE := preload("res://arte/personajes/duna_grande/duna_grande_corre_derecha.png")  ## 4 cuadros de 48×48
const FIGURAS := "res://arte/escenarios/cena/figuras/"
const ESQUINA_FIGURA := Vector2(140, 0)   ## = CABEZA + (-100, -74): ahí van todas las capas mesa_*.png
## La ensalada del plato propio: centro de cada hoja de lechuga (respecto de PLATO). Se come de la
## última para atrás, así lo que queda al final es lo del medio.
const LECHUGAS := [Vector2(0, -2), Vector2(-24, -10), Vector2(24, -8), Vector2(-14, 10), Vector2(16, 10),
	Vector2(-46, 2), Vector2(46, 4), Vector2(-2, -18), Vector2(-36, -16), Vector2(38, -16)]
const TOMATES := [Vector2(-10, -4), Vector2(12, 2), Vector2(-30, 4)]
## La milanesa del plato propio (desde la silla), en pedacitos: centro de cada uno.
const BOCADOS_MILANESA := [Vector2(-10, 8), Vector2(-34, 10), Vector2(0, -8), Vector2(-24, -8), Vector2(-48, -4)]

var desde_oco := false

var vista: Node2D
var _jazmin: Jazmin
var _boca: Node2D                     ## ancla de los globitos del de enfrente
var _mente: Node2D                    ## ancla de los pensamientos propios
var _nam: Label

## Adónde mira la jugadora (lo que quiere); `_y` es cuánto bajó la vista de verdad.
var arriba := true
var _y := 0.0
var _forzado := 0.0
var _masticando := 0.0
var bocados := 0
var cruces := 0
var boca_llena := 0
var preguntas := 0
var jugando := false
var _frases := 0
var _pregunta_i := 0

var _mira := "plato"
var _t_mira := 2.0
var _por_mirar := 0.0
var _pupila := Vector2(0, 4)
var _t_pregunta := 6.0
var _cejas := 0.0
var _rubor := 0.0
var _t_charla := 4.0
var _mozo_x := -60.0
var _duna_estado := ""                ## "", "asoma", "roba", "listo"
var _t_duna := 0.0
var _duna_pos := Vector2(70, 404)
var _papas := 6

# Sólo para el dibujo (no tocan la lógica): gestos del de enfrente.
var _texturas := {}                   ## caché: nombre de capa -> Texture2D (o null si no hay PNG)
var _t_sorpresa := 0.0                ## ojos de sorpresa justo cuando se cruzan las miradas
var _risa := 0.0
var _parpadeo := 0.0
var _t_parpadeo := 3.0
var _azar_gestos := RandomNumberGenerator.new()   ## aparte, para no cambiar el azar del juego


func _init(de_oco := false) -> void:
	desde_oco = de_oco


func construir() -> void:
	vista = Node2D.new()
	vista.name = "Vista"
	add_child(vista)
	vista.draw.connect(_dibujar)
	_jazmin = Jazmin.new()
	_jazmin.position = POS_JAZMIN
	vista.add_child(_jazmin)
	_boca = Node2D.new()
	add_child(_boca)
	_mente = Node2D.new()
	_mente.position = Vector2(96, 236)
	add_child(_mente)
	_nam = Ui.etiqueta(Guion.texto("cena/textos", "masticando"), 9, Color(0.45, 0.3, 0.3))
	_nam.position = Vector2(300, 244)
	_nam.visible = false
	add_child(_nam)


func al_entrar(_desde: String) -> void:
	zona.rena.visible = false
	zona.salas["vestidor"].cargar_ropa()
	_jazmin.abierto = zona.jazmin
	_jazmin.objetivo = zona.jazmin
	bocados = 0
	_frases = 0
	_duna_estado = ""
	arriba = true
	_y = 0.0


func despues_de_entrar(_desde: String) -> void:
	zona.bloqueado = true          # acá no se camina: se mira y se come
	if desde_oco:
		await Guion.correr("cena/silla_intro", self)
	else:
		var ropa: Dictionary = zona.flags.get("ropa", {})
		var dichos: Array = zona.salas["vestidor"].cumplidos(zona.salas["vestidor"].prendas, ropa)
		while dichos.size() < 2:
			dichos.append(Guion.texto("cena/textos", "cumplido_comodin"))
		await Guion.correr("cena/llegada", self, {"cumplido_1": dichos[0], "cumplido_2": dichos[1]})
	jugando = true
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if not jugando:
		return ""
	return Guion.texto("cena/textos", "objetivo_silla" if desde_oco else "objetivo_mesa",
		{"n": total_bocados() - bocados})


func total_bocados() -> int:
	return BOCADOS_SILLA if desde_oco else BOCADOS_MESA


## Dónde está en pantalla algo del mundo de la mesa (la vista baja al mirar el plato).
func en_pantalla(p: Vector2) -> Vector2:
	return p - Vector2(0, _y)


func mirando_la_cara() -> bool:
	return _y < 30.0


# --- Cada frame ------------------------------------------------------------------------

func _process(delta: float) -> void:
	_jazmin.objetivo = zona.jazmin
	var quiere := 0.0 if (arriba and _forzado <= 0.0) else BAJADA
	_y = lerpf(_y, quiere, 1.0 - exp(-delta * 9.0))
	vista.position.y = -_y
	var cabeza := en_pantalla(CABEZA + Vector2(0, -RADIO_CABEZA))
	_boca.position = Vector2(cabeza.x, maxf(cabeza.y, 58.0))
	_pupila = _pupila.lerp(Vector2.ZERO if _por_mirar > 0.0 else MIRA[_mira], 1.0 - exp(-delta * 8.0))
	_mozo_x += delta * 34.0
	if _mozo_x > 560.0:
		_mozo_x = -randf_range(80.0, 300.0)
	_t_sorpresa -= delta
	_risa -= delta
	_parpadeo -= delta
	_t_parpadeo -= delta
	if _t_parpadeo <= 0.0:
		_parpadeo = 0.13
		_t_parpadeo = _azar_gestos.randf_range(2.5, 5.0)
	vista.queue_redraw()
	if not jugando or Dialogo.activo or zona.escenas_activas > 0:
		return
	_forzado -= delta
	_rubor -= delta
	_masticando -= delta
	_nam.visible = _masticando > 0.0
	_mirada_del_otro(delta)
	if _mira == "vos" and _por_mirar <= 0.0 and mirando_la_cara() and _forzado <= 0.0:
		_cruce()
	if not desde_oco:
		_t_pregunta -= delta
		_cejas = 1.0 if _t_pregunta <= AVISO_PREGUNTA else 0.0
		if _t_pregunta <= 0.0:
			_t_pregunta = randf_range(9.0, 13.0)
			_cejas = 0.0
			_preguntar()
	_t_charla -= delta
	if _t_charla <= 0.0 and _cejas == 0.0:
		_t_charla = randf_range(5.0, 8.0)
		var frase := Guion.siguiente("cena/charla_rena" if desde_oco else "cena/charla")
		Efectos.burbuja(_boca, frase, 2.4, 0.0)
		if "jaja" in frase.to_lower():
			_risa = 2.4
	_duna(delta)


## El otro mira el plato, la ventana, al mozo… y a veces a vos (avisando con las pupilas).
func _mirada_del_otro(delta: float) -> void:
	if _por_mirar > 0.0:
		_por_mirar -= delta
		if _por_mirar <= 0.0:
			_mira = "vos"
			_t_mira = randf_range(1.0, 1.8)
		return
	_t_mira -= delta
	if _t_mira > 0.0:
		return
	if _mira != "vos" and randf() < 0.38:
		_por_mirar = AVISO_MIRADA
		return
	var otras := ["plato", "ventana", "mozo"]
	otras.erase(_mira)
	_mira = otras.pick_random()
	_t_mira = randf_range(1.4, 3.2)


# --- Las miradas -------------------------------------------------------------------------

func _cruce() -> void:
	cruces += 1
	_forzado = 1.4
	_rubor = 1.8
	_mira = ["ventana", "plato"].pick_random()
	_t_mira = 1.6
	_t_sorpresa = 0.45
	Sonido.efecto("pop", 0.0, 1.3)
	Efectos.burbuja(_boca, "!", 0.8, 0.0)
	Efectos.burbuja(_mente, Guion.siguiente("cena/pensar_oco" if desde_oco else "cena/pensar_rena"), 2.2, 0.0)
	# ¿Me miró porque le gusto, o por otra cosa? Casi siempre sube, a veces baja.
	zona.mover_jazmin(randf_range(-0.05, 0.11))


# --- Bocado y pregunta ---------------------------------------------------------------------

func morder() -> void:
	if not jugando or Dialogo.activo or zona.escenas_activas > 0 or mirando_la_cara():
		return
	if _masticando > 0.0:
		Efectos.burbuja(_mente, Guion.texto("cena/textos", "despacio"), 0.8, 0.0)
		return
	bocados += 1
	_masticando = MASTICAR
	Sonido.efecto("golpe", -6.0, 1.4)
	zona.hud.set_objetivo(texto_objetivo())
	if not desde_oco and bocados == BOCADO_DE_DUNA and _duna_estado == "":
		_duna_estado = "asoma"
		_t_duna = 4.5
		Sonido.efecto("duna")
	if not desde_oco and _frases < FRASES_EN.size() and bocados >= FRASES_EN[_frases]:
		_frases += 1
		await get_tree().create_timer(MASTICAR).timeout
		_cejas = 0.0
		_t_pregunta = maxf(_t_pregunta, 6.0)
		await Guion.correr("cena/frase_%d" % _frases, self)
	if bocados >= total_bocados() and jugando:
		await get_tree().create_timer(0.8).timeout
		_fin()


func _preguntar() -> void:
	if _masticando > 0.0:
		boca_llena += 1
		Efectos.burbuja(_boca, Guion.siguiente("cena/preguntas_cortas"), 1.6, 0.0)
		await get_tree().create_timer(0.7).timeout
		Efectos.burbuja(_mente, Guion.siguiente("cena/boca_llena"), 1.8, 0.0)
		await get_tree().create_timer(1.0).timeout
		Efectos.burbuja(_boca, Guion.siguiente("cena/boca_llena_oco"), 2.0, 0.0)
		zona.mover_jazmin(-0.04)
		return
	var lista: Array = Guion.lista("cena/preguntas")
	if lista.is_empty():
		return
	var p: PackedStringArray = String(lista[_pregunta_i % lista.size()]).split("|")
	_pregunta_i += 1
	preguntas += 1
	var respuestas := []
	for i in range(1, p.size() - 1):
		respuestas.append(p[i].strip_edges())
	await Dialogo.elegir(respuestas, "Oco", p[0].strip_edges())
	Efectos.burbuja(_boca, p[p.size() - 1].strip_edges(), 2.2, 0.0)
	_risa = 1.2
	zona.mover_jazmin(0.05)


# --- El perro desconocido abajo de la mesa ------------------------------------------------

func _duna(delta: float) -> void:
	match _duna_estado:
		"asoma":
			_duna_pos = _duna_pos.lerp(Vector2(70, 380), 1.0 - exp(-delta * 4.0))
			_t_duna -= delta
			if _t_duna <= 0.0:
				_duna_estado = "roba"
		"roba":
			_duna_pos = _duna_pos.move_toward(Vector2(300, 214), delta * 120.0)
			if _duna_pos.distance_to(Vector2(300, 214)) < 2.0:
				_duna_estado = "listo"
				_papas -= 2
				Sonido.efecto("guau")
				Efectos.burbuja(_boca, Guion.texto("cena/textos", "perro_papas"), 2.6, 0.0)
				_irse_duna()
		"chau":
			_duna_pos = _duna_pos.move_toward(Vector2(-30, 420), delta * 140.0)


func tocar_duna() -> void:
	if _duna_estado != "asoma":
		return
	_duna_estado = "listo"
	Sonido.efecto("duna")
	Efectos.burbuja(_mente, Guion.texto("cena/textos", "lechuga_al_perro"), 2.2, 0.0)
	_irse_duna()


func _irse_duna() -> void:
	await get_tree().create_timer(1.2).timeout
	_duna_estado = "chau"


# --- Entrada -------------------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if not jugando or Dialogo.activo:
		return
	if event is InputEventMouseMotion:
		var y := get_local_mouse_position().y
		if y < 118.0:
			arriba = true
		elif y > 150.0:
			arriba = false
	elif event.is_action_pressed("mover_arriba"):
		arriba = true
	elif event.is_action_pressed("mover_abajo"):
		arriba = false
	elif event.is_action_pressed("accion"):
		morder()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var m := get_local_mouse_position()
		if _duna_estado == "asoma" and m.distance_to(en_pantalla(_duna_pos)) < 22.0:
			tocar_duna()
		elif Rect2(en_pantalla(PLATO) - Vector2(86, 40), Vector2(172, 80)).has_point(m):
			morder()
		else:
			return
	else:
		return
	get_viewport().set_input_as_handled()


# --- Acciones de los diálogos ----------------------------------------------------------------

## `[jazmin 12]`: abre (o cierra, con negativo) el jazmín. En centésimos.
func jazmin(cuanto: String) -> void:
	var c := float(cuanto) / 100.0
	zona.mover_jazmin(c)
	if c > 0.0:
		Sonido.efecto("brillo", -6.0)
	await get_tree().create_timer(0.5).timeout


## `[jazmin_cerrar]`: el final de la cena. Se cierra, despacito.
func jazmin_cerrar() -> void:
	zona.jazmin = 0.1
	await get_tree().create_timer(2.2).timeout


## `[mirarse]`: se cruzan las miradas a propósito (en las escenas).
func mirarse() -> void:
	arriba = true
	_forzado = 0.0
	_mira = "vos"
	_por_mirar = 0.0
	await get_tree().create_timer(0.6).timeout
	_rubor = 1.8
	_t_sorpresa = 0.45
	_mira = "ventana"
	Sonido.efecto("pop", 0.0, 1.3)
	await get_tree().create_timer(0.6).timeout


# --- El final de cada parte ----------------------------------------------------------------------

func _fin() -> void:
	if not jugando:
		return
	jugando = false
	_nam.visible = false
	zona.hud.set_objetivo("")
	var datos := {"cruces": cruces, "boca_llena": boca_llena}
	if not desde_oco:
		await Guion.correr("cena/mesa_fin", self, datos)
		zona.flags["mesa_hecha"] = true
		zona.guardar_progreso()
		await zona.cambiar_sala("silla", "mesa")
		return
	arriba = true
	_forzado = 0.0
	_mira = "vos"
	await get_tree().create_timer(0.8).timeout
	await _sacar_foto()
	_mira = "plato"
	await Guion.correr("cena/final", self, datos)
	zona.flags["silla_hecha"] = true
	zona.guardar_progreso()
	await zona.cambiar_sala("chat", "silla")


## La foto de la pared del cuarto: Rena del otro lado de la mesa, con el jazmín.
func _sacar_foto() -> void:
	if DisplayServer.get_name() == "headless":
		return
	zona.hud.visible = false
	Pausa.visible = false
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	zona.hud.visible = true
	Pausa.visible = true
	if img == null or img.is_empty():
		return
	var k := img.get_width() / 480.0
	img = img.get_region(Rect2i(Vector2i(Vector2(128, 18) * k), Vector2i(Vector2(256, 144) * k)))
	DirAccess.make_dir_recursive_absolute(Estado.ruta_foto("cena").get_base_dir())
	img.save_png(Estado.ruta_foto("cena"))


# --- Dibujo ------------------------------------------------------------------------------------------

func _dibujar() -> void:
	var v := vista
	# El restaurante (la pared con la ventana, el pizarrón y la silla del de enfrente).
	v.draw_texture(IMG_PARED, Vector2.ZERO)
	# El mozo, que pasa por atrás (camina hacia la derecha, dos cuadros).
	var paso := int(Time.get_ticks_msec() / 300.0) % 2
	# Pasa entre la pared y la silla: la cabeza a la altura de los ojos del de enfrente, los pies tapados
	# por la mesa, y el respaldo de la silla por delante.
	v.draw_texture_rect_region(IMG_MOZO, Rect2(Vector2(roundf(_mozo_x) - 20.0, 64), Vector2(52, 124)),
		Rect2(paso * 52, 0, 52, 124))
	v.draw_texture(IMG_SILLA, Vector2.ZERO)
	_dibujar_el_otro(v)
	# La mesa: el mantel, los platos, los vasos y los cubiertos.
	v.draw_texture(IMG_MESA, Vector2(0, 186))
	# Lo que hay en el plato de enfrente: él, milanesa con papas fritas; ella, ensalada.
	var lejos := PLATO_LEJOS - Vector2(22, 11)
	if desde_oco:
		v.draw_texture(IMG_ENSALADA_LEJOS, lejos)
	else:
		v.draw_texture(IMG_MILANESA_LEJOS, lejos)
		for i in maxi(_papas, 0):
			v.draw_texture(IMG_PAPA_LEJOS, PLATO_LEJOS + Vector2(10 + i * 3, -11 + (i % 2) * 2))
	# El plato propio, que se va vaciando con los bocados.
	var quedan := total_bocados() - bocados
	if desde_oco:
		var pedazos := []
		for i in mini(quedan, BOCADOS_MILANESA.size()):
			pedazos.append(BOCADOS_MILANESA[i])
		pedazos.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.y < b.y)
		for p in pedazos:
			v.draw_texture(IMG_BOCADO, PLATO + p - Vector2(12, 9))
		for i in 6:
			v.draw_texture(IMG_PAPA, PLATO + Vector2(22 + i * 6, -10 + (i % 2) * 4))
	else:
		var hojas := []
		for i in mini(quedan, LECHUGAS.size()):
			hojas.append([LECHUGAS[i], i])
		hojas.sort_custom(func(a: Array, b: Array) -> bool: return a[0].y < b[0].y)
		for h in hojas:
			v.draw_texture(IMG_LECHUGAS[h[1] % IMG_LECHUGAS.size()], PLATO + h[0] - Vector2(14, 10))
		for i in mini(quedan, TOMATES.size()):
			v.draw_texture(IMG_TOMATE, PLATO + TOMATES[i] - Vector2(6, 5))
	# El perro desconocido, abajo de la mesa (y después arriba, robando papas).
	if _duna_estado != "" and _duna_pos.y < 440:
		_dibujar_duna(v)
	# La pista para comer: un borde rosado alrededor del plato.
	if jugando and not mirando_la_cara() and _masticando <= 0.0:
		var borde := PackedVector2Array()
		for i in 41:
			var a := TAU * i / 40.0
			borde.append(PLATO + Vector2(cos(a) * 94.0, sin(a) * 42.0))
		v.draw_polyline(borde, Color(1, 0.6, 0.7, 0.35 + 0.2 * sin(Time.get_ticks_msec() / 200.0)), 2.0)


## El perro, en su versión grande de 48 px (está cerca). Corre cuando va y viene.
func _dibujar_duna(v: Node2D) -> void:
	var corre := _duna_estado in ["roba", "chau"]
	var tex: Texture2D = IMG_DUNA_CORRE if corre else IMG_DUNA_QUIETA
	var cuadros := 4 if corre else 2
	var cuadro := int(Time.get_ticks_msec() / (90.0 if corre else 500.0)) % cuadros
	v.draw_set_transform(_duna_pos.round(), 0.0, Vector2(-1.0 if _duna_estado == "chau" else 1.0, 1.0))
	v.draw_texture_rect_region(tex, Rect2(-24, -32, 48, 48), Rect2(cuadro * 48, 0, 48, 48))
	v.draw_set_transform(Vector2.ZERO)


## Una capa del arte de las figuras (null si no hay PNG, por ejemplo "abrigo nada").
func _figura(nombre: String) -> Texture2D:
	if not _texturas.has(nombre):
		var ruta := FIGURAS + nombre + ".png"
		_texturas[nombre] = load(ruta) if ResourceLoader.exists(ruta) else null
	return _texturas[nombre]


func _capa(v: Node2D, nombre: String, esquina: Vector2, mod := Color.WHITE) -> void:
	var t := _figura(nombre)
	if t:
		v.draw_texture(t, esquina, mod)


## El de enfrente: Oco (en la silla de Rena) o Rena (en la silla de Oco, con la ropa que eligió).
## Capas de abajo hacia arriba; las de la cabeza se corren `giro` px según adónde mira.
func _dibujar_el_otro(v: Node2D) -> void:
	var quien := "rena" if desde_oco else "oco"
	if _figura("mesa_%s_cuerpo" % quien) == null or _figura("mesa_%s_cabeza" % quien) == null:
		_dibujar_el_otro_en_cajas(v)
		return
	var fijo := ESQUINA_FIGURA
	var cab := ESQUINA_FIGURA + Vector2(roundf(_pupila.x * 1.2), 0)
	if desde_oco:
		var vest = zona.salas["vestidor"]
		var pelo: String = vest.prenda("pelo").get("id", "")
		var detalle: String = vest.prenda("detalle").get("id", "")
		_capa(v, "mesa_rena_pelo_%s_atras" % pelo, cab)
		_capa(v, "mesa_rena_cuerpo", fijo)
		_capa(v, "mesa_rena_ropa_%s" % vest.prenda("ropa").get("id", ""), fijo)
		_capa(v, "mesa_rena_abrigo_%s" % vest.prenda("abrigo").get("id", ""), fijo)
		if detalle == "collar":
			_capa(v, "mesa_rena_detalle_collar", fijo)
		_capa(v, "mesa_rena_cabeza", cab)
		_capa(v, "mesa_rena_pelo_%s_frente" % pelo, cab)
		if detalle in ["aros", "vincha", "lentes"]:
			_capa(v, "mesa_rena_detalle_" + detalle, cab)
	else:
		_capa(v, "mesa_oco_cuerpo", fijo)
		_capa(v, "mesa_oco_cabeza", cab)
	var pre := "mesa_%s_" % quien
	_capa(v, pre + "ojos_" + _gesto_ojos(), cab)
	# Las cejas: suben cuando está por preguntar algo.
	_capa(v, pre + ("cejas_pregunta" if _cejas > 0.0 else "cejas"), cab)
	_capa(v, pre + "boca_" + _gesto_boca(), cab)
	# El rubor, cuando se cruzan las miradas.
	if _rubor > 0.0:
		_capa(v, pre + "rubor", cab, Color(1, 1, 1, clampf(_rubor, 0.0, 1.0)))


## Qué ojos poner. El aviso (las pupilas que se van al centro antes de mirarte) manda siempre:
## mientras dura no hay parpadeo ni risa que lo tape.
func _gesto_ojos() -> String:
	if _por_mirar <= 0.0:
		if _t_sorpresa > 0.0:
			return "sorpresa"
		if _risa > 0.0 or _parpadeo > 0.0:
			return "cerrados"
	var mejor := "vos"
	for k in MIRA:
		if _pupila.distance_to(MIRA[k]) < _pupila.distance_to(MIRA[mejor]):
			mejor = k
	return mejor


func _gesto_boca() -> String:
	if _cejas > 0.0:
		return "aire"                       # toma aire para preguntar
	if _hablando():
		return "habla" if int(Time.get_ticks_msec() / 130.0) % 2 == 0 else "sonrisa"
	if _risa > 0.0:
		return "risa"
	if _rubor > 0.0:
		return "timida"
	if jugando and _mira == "plato" and _por_mirar <= 0.0:
		return "mastica_1" if int(Time.get_ticks_msec() / 280.0) % 2 == 0 else "mastica_2"
	return "sonrisa"


## Si el de enfrente está diciendo algo (un globito, o una línea suya en el cuadro de diálogo).
func _hablando() -> bool:
	if _boca.get_child_count() > 0:
		return true
	return Dialogo.activo and Dialogo._escribiendo and Dialogo._quien == ("Rena" if desde_oco else "Oco") \
		and not Dialogo._texto.text.begins_with("(")


## El dibujo viejo, en cajas: sólo si falta el PNG del cuerpo o de la cabeza.
func _dibujar_el_otro_en_cajas(v: Node2D) -> void:
	var giro := _pupila.x * 1.2
	var c := CABEZA + Vector2(giro, 0)
	var cuerpo: Color = Zona.COLOR_OCO
	var pelo := Color(0.2, 0.14, 0.1)
	if desde_oco:
		var vest = zona.salas["vestidor"]
		cuerpo = vest.prenda("ropa").get("color", Zona.COLOR_RENA)
		pelo = Color(0.36, 0.22, 0.14)
		v.draw_rect(Rect2(c + Vector2(-28, -20), Vector2(56, 70)), pelo)
	v.draw_rect(Rect2(186, 102, 108, 100), cuerpo)
	v.draw_rect(Rect2(228, 96, 24, 10), Color(0.98, 0.82, 0.7))
	v.draw_circle(c, RADIO_CABEZA, Color(0.98, 0.82, 0.7))
	v.draw_rect(Rect2(c + Vector2(-RADIO_CABEZA, -RADIO_CABEZA - 2), Vector2(RADIO_CABEZA * 2, 14)), pelo)
	# Los ojos y las pupilas (adónde mira).
	for lado in [-1, 1]:
		var ojo: Vector2 = c + Vector2(10 * lado, 0)
		v.draw_circle(ojo, 5, Color.WHITE)
		v.draw_circle(ojo + _pupila, 2.6, Color(0.15, 0.12, 0.1))
		# Las cejas: suben cuando está por preguntar algo.
		var ceja: Vector2 = ojo + Vector2(0, -9 - _cejas * 4.0)
		v.draw_line(ceja + Vector2(-5, 1), ceja + Vector2(5, -1 * lado), pelo, 2.0)
	# El rubor, cuando se cruzan las miradas.
	if _rubor > 0.0:
		var a := clampf(_rubor, 0.0, 1.0) * 0.6
		v.draw_circle(c + Vector2(-15, 9), 5, Color(1, 0.45, 0.5, a))
		v.draw_circle(c + Vector2(15, 9), 5, Color(1, 0.45, 0.5, a))
	if _cejas > 0.0:
		v.draw_circle(c + Vector2(0, 13), 3, Color(0.6, 0.25, 0.25))   # toma aire
	else:
		v.draw_arc(c + Vector2(0, 10), 6, 0.4, PI - 0.4, 8, Color(0.6, 0.25, 0.25), 1.5)


# --- Bot de prueba ---------------------------------------------------------------------------------

func bot() -> void:
	while not jugando:
		await get_tree().process_frame
	await zona.bot_esperar(0.5)
	await zona.bot_foto("c03_mesa" if not desde_oco else "c06_silla")
	if not desde_oco:
		# Primero, sin comer: que le pregunte algo con la boca vacía.
		arriba = false
		while preguntas == 0 and jugando:
			await get_tree().process_frame
	var vueltas := 0
	while jugando and is_inside_tree():
		if Dialogo.activo or zona.escenas_activas > 0:
			await get_tree().process_frame
			continue
		arriba = true
		await zona.bot_esperar(1.3)
		if vueltas == 1:
			await zona.bot_foto("c04_mirando" if not desde_oco else "c07_mirando")
		arriba = false
		await zona.bot_esperar(0.4)
		if vueltas == 2:
			await zona.bot_foto("c05_plato" if not desde_oco else "c08_plato")
		if _duna_estado == "asoma" and vueltas % 2 == 0:
			tocar_duna()
		morder()
		await zona.bot_esperar(0.3)
		vueltas += 1
	print("[bot] cena: %s terminada: %d cruces, %d con la boca llena, %d preguntas, jazmín %.2f" % [
		"silla" if desde_oco else "mesa", cruces, boca_llena, preguntas, zona.jazmin])
