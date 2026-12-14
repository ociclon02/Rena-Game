extends Node2D
## Prototipo de la zona "Las rifas", en cajas grises. Ver docs/diseno.md, sección 4.1.
##
## Este nodo es el controlador: tiene a Rena, Oco y Duna, cambia de sala, recibe los
## clicks y lleva la cuenta de las rifas. Cada sala (pasillo, aula, biblioteca) es su
## propio script en esta carpeta.

const SalaPasillo := preload("res://scripts/zonas/rifas/pasillo.gd")
const SalaAula := preload("res://scripts/zonas/rifas/aula.gd")
const SalaBiblioteca := preload("res://scripts/zonas/rifas/biblioteca.gd")

const META := 20
const COLOR_RENA := Color(0.93, 0.45, 0.62)
const COLOR_OCO := Color(0.36, 0.56, 0.9)
const COLOR_DUNA := Color(0.62, 0.42, 0.24)

const FRASES_OCO := [
	"¿Vamos? Las rifas no se venden solas.",
	"No, no estoy nervioso. ¿Por qué? ¿Se nota?",
	"Si vendemos todas hoy, te debo una. Bah, dos.",
	"Duna vende más que yo. Es la cara.",
]

var rena: Personaje
var oco: Personaje
var duna: Personaje
var hud: Hud
var salas := {}
var sala_actual: Sala
var rifas := 0
var bloqueado := false
var flags := {}
var stats := {"atrapada": 0, "shh": 0, "que": 0}

var _orden := 0
var _resaltado: Bloque = null
var _fundido: ColorRect
var _i_oco := 0


func _ready() -> void:
	var es_bot := "--bot" in OS.get_cmdline_user_args()
	Dialogo.auto_avance = es_bot
	Dialogo.oco_dijo_que.connect(func() -> void: stats["que"] += 1)

	var capa := CanvasLayer.new()
	capa.layer = 15
	add_child(capa)
	_fundido = ColorRect.new()
	_fundido.color = Color(0, 0, 0, 1)
	_fundido.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fundido.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(_fundido)

	hud = Hud.new()
	add_child(hud)
	hud.olfatear.connect(_olfatear)
	hud.set_contador(0, META)

	rena = _nuevo_personaje(Vector2(12, 22), COLOR_RENA, "Rena", 140.0)
	duna = _nuevo_personaje(Vector2(14, 9), COLOR_DUNA, "Duna", 150.0)
	duna.es_perro = true
	duna.distancia_seguir = 16.0
	duna.seguir_a = rena
	duna.clickeable = true
	duna.sin_caminar = true
	duna.al_click = acariciar_duna
	oco = _nuevo_personaje(Vector2(12, 23), COLOR_OCO, "Oco", 140.0)
	oco.distancia_seguir = 18.0
	oco.seguir_a = duna
	oco.clickeable = true
	oco.sin_caminar = true
	oco.al_click = _hablar_con_oco

	for id in ["pasillo", "aula", "biblioteca"]:
		var sala: Sala
		match id:
			"pasillo": sala = SalaPasillo.new()
			"aula": sala = SalaAula.new()
			"biblioteca": sala = SalaBiblioteca.new()
		sala.name = id.capitalize()
		sala.zona = self
		salas[id] = sala
		add_child(sala)
		_activar(sala, false)

	await cambiar_sala("pasillo", "inicio")
	if es_bot:
		_bot()


# --- Salas --------------------------------------------------------------------

func cambiar_sala(id: String, desde: String) -> void:
	bloqueado = true
	if sala_actual != null:
		await _fundir(1.0)
		sala_actual.al_salir()
		_activar(sala_actual, false)
	sala_actual = salas[id]
	_activar(sala_actual, true)
	mover_a_sala(rena, sala_actual)
	rena.position = sala_actual.punto_entrada(desde)
	rena.objetivo = rena.position
	rena.moviendose = false
	sala_actual.al_entrar(desde)
	hud.set_objetivo(sala_actual.texto_objetivo())
	await _fundir(0.0)
	bloqueado = false
	sala_actual.despues_de_entrar(desde)


func mover_a_sala(p: Personaje, sala: Sala) -> void:
	for otra in salas.values():
		otra.clickeables.erase(p)
	if p.get_parent() != sala.mundo:
		if p.get_parent() == null:
			sala.mundo.add_child(p)
		else:
			p.reparent(sala.mundo, false)
	p.limites = sala.limites
	if p.clickeable:
		sala.clickeables.append(p)


func _activar(sala: Sala, si: bool) -> void:
	sala.visible = si
	sala.process_mode = Node.PROCESS_MODE_INHERIT if si else Node.PROCESS_MODE_DISABLED


func _fundir(alfa: float) -> void:
	var tw := create_tween()
	tw.tween_property(_fundido, "color:a", alfa, 0.25)
	await tw.finished


# --- Clicks -------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	if bloqueado or Dialogo.activo or sala_actual == null:
		return
	click_en(sala_actual.get_local_mouse_position())


## Un click en el punto `p` de la sala actual. Público para poder probarlo con el bot.
func click_en(p: Vector2) -> void:
	_orden += 1
	var mi_orden := _orden
	if rena.contiene(p):
		rena.frenar()
		return
	var c = sala_actual.clickeable_en(p)
	if c == null:
		Efectos.marcador_click(sala_actual, p)
		rena.ir_a(p)
		return
	if c.sin_caminar:
		c.al_click.call()
		return
	var destino: Vector2 = c.punto_llegada()
	rena.ir_a(destino)
	await rena.llego
	if mi_orden != _orden or bloqueado or Dialogo.activo or rena.position.distance_to(rena.objetivo) > 2.0:
		return
	if absf(c.position.x - rena.position.x) > 2.0:
		rena.mirando = signf(c.position.x - rena.position.x)
		rena.queue_redraw()
	c.al_click.call()


func _process(_delta: float) -> void:
	if sala_actual == null:
		return
	var c = null
	if not bloqueado and not Dialogo.activo:
		c = sala_actual.clickeable_en(sala_actual.get_local_mouse_position())
	if c != _resaltado:
		if _resaltado != null and is_instance_valid(_resaltado):
			_resaltado.resaltado = false
		_resaltado = c
		if c != null:
			c.resaltado = true
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if c != null else Input.CURSOR_ARROW)
		hud.set_hover(c.nombre if c != null else "")


# --- Acciones de la zona ------------------------------------------------------

func vender(a_quien: Node2D, cuantas := 1) -> void:
	rifas += cuantas
	hud.set_contador(rifas, META)
	var arriba: Vector2 = a_quien.position + Vector2(0, -a_quien.tamano.y)
	Efectos.confeti(sala_actual, arriba)
	Efectos.texto_flotante(sala_actual, arriba + Vector2(16, 4), "+%d" % cuantas)
	if a_quien is Personaje:
		a_quien.saltar()
	rena.saltar()


func acariciar_duna() -> void:
	duna.saltar()
	Efectos.burbuja(duna, "<3", 1.0, duna.tamano.y)
	if sala_actual.has_method("duna_acariciada"):
		sala_actual.duna_acariciada()


func _hablar_con_oco() -> void:
	oco.saltar()
	Efectos.burbuja(oco, FRASES_OCO[_i_oco % FRASES_OCO.size()], 2.2, oco.tamano.y)
	_i_oco += 1


func _olfatear() -> void:
	if bloqueado or Dialogo.activo:
		return
	var destino = sala_actual.objetivo_olfato()
	var duna_aca := duna.get_parent() == sala_actual.mundo
	if destino == null:
		if duna_aca:
			Efectos.burbuja(duna, "?", 1.0, duna.tamano.y)
		return
	var origen: Vector2 = duna.position if duna_aca else sala_actual.punto_entrada("olfato")
	Efectos.huellitas(sala_actual, origen, destino)
	if duna_aca:
		duna.saltar()
		Efectos.burbuja(duna, "snif snif", 1.2, duna.tamano.y)


func comprobar_fin() -> void:
	if flags.get("aula_completa", false) and flags.get("biblio_completa", false) and not flags.get("fin", false):
		flags["fin"] = true
		bloqueado = true
		await Dialogo.decir("Oco", "¡%d rifas! ¡Vamos por la mitad!" % rifas)
		await Dialogo.decir("Oco", "El buffet, el grupo de estudio y el que \"ya compró\" van a tener que esperar a la próxima versión del prototipo.")
		await Dialogo.decir("Oco", "Gracias por la ayuda, eh. En serio.")
		_mostrar_fin()


func _mostrar_fin() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 30
	add_child(capa)
	var fondo := ColorRect.new()
	fondo.color = Color(0, 0, 0, 0.55)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	capa.add_child(fondo)
	var panel := Ui.panel(Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 8, 12))
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	capa.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 4)
	panel.add_child(caja)
	var titulo := Ui.etiqueta("Fin del prototipo", 14, Ui.ROSA)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(titulo)
	for linea in [
		"Rifas vendidas: %d/%d" % [rifas, META],
		"Veces que te agarró el profe: %d" % stats["atrapada"],
		"Veces que la bibliotecaria hizo \"Shhh\": %d" % stats["shh"],
		"Oco dijo \"¿qué?\": %d" % stats["que"],
	]:
		caja.add_child(Ui.etiqueta(linea, 9))
	var boton := Ui.boton("Jugar de nuevo", 9)
	boton.alignment = HORIZONTAL_ALIGNMENT_CENTER
	boton.pressed.connect(func() -> void: get_tree().reload_current_scene())
	caja.add_child(boton)


func _nuevo_personaje(tam: Vector2, col: Color, nom: String, vel: float) -> Personaje:
	var p := Personaje.new()
	p.tamano = tam
	p.color = col
	p.nombre = nom
	p.velocidad = vel
	return p


# --- Bot de prueba (sólo con el argumento --bot) --------------------------------

func _bot() -> void:
	var pasillo = salas["pasillo"]
	var aula = salas["aula"]
	var biblio = salas["biblioteca"]
	await _bot_esperar_libre()
	await _bot_foto("01_pasillo")

	click_en(pasillo.puerta_aula.position + Vector2(0, -20))
	await _bot_esperar_sala(aula)
	await _bot_foto("02_aula")
	for i in aula.alumnos.size():
		var alumno: Personaje = aula.alumnos[i]
		if i == 2:
			while aula.estado != SalaAula.MIRANDO:
				await get_tree().process_frame
			click_en(alumno.position + Vector2(0, -8))
			await get_tree().create_timer(0.9).timeout
			await _bot_foto("03_atrapada")
			await _bot_esperar_libre()
		while aula.estado != SalaAula.ESCRIBIENDO or aula.ocupado():
			await get_tree().process_frame
		click_en(alumno.position + Vector2(0, -8))
		await get_tree().create_timer(0.3).timeout
		if i == 0:
			await _bot_foto("04_aula_caminando")
		await _bot_esperar_quieta()
		await get_tree().create_timer(0.3).timeout
		if i == 0:
			await _bot_foto("05_aula_venta")
		print("[bot] aula: rifas=%d estado=%d" % [rifas, aula.estado])
	await _bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await _bot_esperar_libre()
	await _bot_foto("06_aula_fin")
	click_en(Vector2(240, 266))
	await _bot_esperar_sala(pasillo)
	await get_tree().create_timer(0.5).timeout
	await _bot_esperar_libre()

	_olfatear()
	await get_tree().create_timer(0.6).timeout
	await _bot_foto("07_olfato")
	click_en(pasillo.puerta_biblio.position + Vector2(0, -20))
	await _bot_esperar_sala(biblio)
	await _bot_foto("08_biblio")
	for e in biblio.estudiantes:
		var primera := true
		while not biblio.vendidos.has(e):
			await _bot_esperar_libre()
			if biblio.vendidos.has(e):
				break
			click_en(e.position + Vector2(0, -8))
			await get_tree().create_timer(2.2).timeout
			if primera:
				await _bot_foto("09_mimica_%s" % e.nombre)
				primera = false
		await _bot_esperar_libre()
		print("[bot] biblio: rifas=%d ruido=%d" % [rifas, biblio.ruido])
	await _bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await _bot_esperar_libre()
	click_en(Vector2(240, 266))
	await _bot_esperar_sala(pasillo)
	while not flags.get("fin", false):
		await get_tree().process_frame
	await get_tree().process_frame
	while Dialogo.activo:
		await get_tree().process_frame
	await get_tree().create_timer(0.6).timeout
	await _bot_foto("10_fin")
	print("[bot] FIN rifas=%d stats=%s" % [rifas, stats])
	get_tree().quit()


func _bot_esperar_libre() -> void:
	await get_tree().process_frame
	while Dialogo.activo or bloqueado:
		await get_tree().process_frame


func _bot_esperar_quieta() -> void:
	await get_tree().process_frame
	while rena.moviendose or Dialogo.activo:
		await get_tree().process_frame


func _bot_esperar_sala(sala: Sala) -> void:
	while sala_actual != sala or bloqueado:
		await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout


func _bot_foto(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))
