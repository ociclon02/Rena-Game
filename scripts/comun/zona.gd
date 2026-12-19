class_name Zona
extends Node2D
## Base de todas las zonas: lo que cualquier recuerdo necesita para jugarse.
##
## Arma a Rena y a Duna (y a Oco si la zona lo pide), el HUD, el fundido entre salas,
## el click para caminar y tocar cosas, el resaltado bajo el mouse y el olfato de Duna.
## Cada zona extiende esta clase y sólo escribe lo propio:
##
##   extends Zona
##   func crear_salas() -> Dictionary: return {"pasillo": SalaPasillo.new(), ...}
##   func sala_inicial() -> String: return "pasillo"
##
## Las salas (ver `Sala`) acceden a todo esto con `zona.rena`, `zona.duna`, `zona.flags`, etc.

const COLOR_RENA := Color(0.93, 0.45, 0.62)
const COLOR_OCO := Color(0.36, 0.56, 0.9)
const COLOR_DUNA := Color(0.62, 0.42, 0.24)

## Después de cuántos fallos en un mismo desafío aparece "Que lo haga Oco".
const INTENTOS_PARA_AYUDA := 2
## Después de cuántos segundos sin hacer nada aparece la flechita que señala adónde ir.
const SEGUNDOS_PARA_FLECHITA := 20.0
## Qué tan cerca tiene que estar algo para usarlo con Espacio.
const ALCANCE_TECLADO := 30.0

## El id de la zona: el mismo de `Calendario`, de `Juego` y de los archivos de `dialogos/`.
## Ponerlo en `_init()` de la zona.
var id_zona := ""

## La música de la zona (un archivo de audio/musica/). Ponerla en `_init()`.
var musica := ""

## Si es true, el Oco de esta época acompaña a Rena (sigue a Duna). Ponerlo antes de `_ready`,
## por ejemplo en `_init()` de la zona.
var con_oco := false

var rena: Personaje
var duna: Personaje
var jugador: Personaje                     ## a quién maneja la jugadora: Rena, o Duna si `controla_a_duna`
## Si es true, la jugadora maneja a Duna (Rena se queda quieta). Ponerlo en `_init()` de la zona.
var controla_a_duna := false
var oco: Personaje                         ## null si la zona no tiene Oco acompañante
var hud: Hud
var salas := {}
var sala_actual: Sala
## Mientras es true, los clicks no hacen nada. Está bloqueado si alguien lo bloqueó a mano
## o si está corriendo una escena del Guion.
var bloqueado := false:
	get:
		return _bloqueado or escenas_activas > 0
	set(valor):
		_bloqueado = valor
var escenas_activas := 0                   ## escenas del Guion corriendo (las cuenta el Guion)
var flags := {}                            ## estado propio de la zona (qué ya pasó)
var es_bot := false

var _bloqueado := false
var _fallos := {}                          ## desafío -> cuántas veces falló
var _desafio_con_ayuda := ""               ## el desafío que tiene el botón de ayuda prendido
var _quieta := 0.0                         ## segundos sin que la jugadora haga nada
var _flechita: Node2D
var _orden := 0
var _resaltado: Bloque = null
var _fundido: ColorRect


# --- Para sobrescribir en cada zona -------------------------------------------

## Las salas de la zona: id -> instancia de una subclase de `Sala`.
func crear_salas() -> Dictionary:
	return {}


## El id de la sala donde arranca la zona.
func sala_inicial() -> String:
	return salas.keys()[0]


## Se llama una vez, con todo armado pero antes de mostrar la primera sala
## (acá va, por ejemplo, poner el contador del HUD en cero).
func preparar() -> void:
	pass


## Se llama una vez, cuando ya se ve la primera sala.
func al_empezar() -> void:
	pass


## Lo propio de la zona que hay que guardar para retomarla si se cierra el juego a la mitad
## (además de las marcas de `flags`, que se guardan solas). Ver `guardar_progreso`.
func progreso_extra() -> Dictionary:
	return {}


## Vuelve a dejar la zona como estaba, con lo que devolvió `progreso_extra()` (y `flags` ya cargadas).
func restaurar_progreso(_extra: Dictionary) -> void:
	pass


## Marcas que NO se guardan porque son de un momento (por ejemplo, "estoy en la escena final").
func marcas_de_un_momento() -> Array:
	return ["cerrando", "carta_abierta"]


## Click en el Oco acompañante.
func hablar_con_oco() -> void:
	pass


## Recorrido automático de prueba (con `-- --bot`). Ver las ayudas `bot_*` más abajo.
func bot() -> void:
	pass


# --- Arranque -----------------------------------------------------------------

func _ready() -> void:
	es_bot = "--bot" in OS.get_cmdline_user_args()
	Dialogo.auto_avance = es_bot
	Guion.reiniciar_contadores()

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
	hud.olfatear.connect(olfatear)
	hud.pedir_ayuda.connect(pedir_ayuda)

	rena = nuevo_personaje(Vector2(12, 22), COLOR_RENA, "Rena", 140.0)
	duna = nuevo_personaje(Vector2(14, 9), COLOR_DUNA, "Duna", 150.0)
	duna.es_perro = true
	duna.distancia_seguir = 16.0
	duna.seguir_a = rena
	duna.clickeable = true
	duna.sin_caminar = true
	duna.al_click = acariciar_duna
	jugador = rena
	if controla_a_duna:
		jugador = duna
		duna.seguir_a = null
		duna.clickeable = false
		duna.velocidad = 150.0
	if con_oco:
		oco = nuevo_personaje(Vector2(12, 23), COLOR_OCO, "Oco", 140.0)
		oco.distancia_seguir = 18.0
		oco.seguir_a = duna
		oco.clickeable = true
		oco.sin_caminar = true
		oco.al_click = hablar_con_oco

	var nuevas := crear_salas()
	for id in nuevas:
		var sala: Sala = nuevas[id]
		sala.name = String(id).capitalize()
		sala.zona = self
		salas[id] = sala
		add_child(sala)
		_activar(sala, false)

	Sonido.musica(musica)
	preparar()
	var desde := "inicio"
	var guardado := Estado.progreso_de(id_zona) if id_zona != "" else {}
	if not guardado.is_empty():
		# Se había cerrado el juego a mitad de esta zona: sigue desde ahí.
		flags = guardado.get("flags", {})
		restaurar_progreso(guardado.get("extra", {}))
		desde = "continuar"
	await cambiar_sala(sala_inicial(), desde)
	if desde == "continuar":
		hud.aviso(Guion.texto("comun/textos", "continuar"))
	al_empezar()
	if es_bot:
		_vigia_del_bot()
		bot()


# --- Salas --------------------------------------------------------------------

## Pasa a la sala `id` con fundido a negro. `desde` le dice a la sala por dónde entra Rena.
## Duna y Oco no se mudan solos: la sala decide en `al_entrar` si los trae (`mover_a_sala`).
func cambiar_sala(id: String, desde: String) -> void:
	bloqueado = true
	if sala_actual != null:
		Sonido.efecto("puerta")
		await fundir(1.0)
		sala_actual.al_salir()
		_activar(sala_actual, false)
	sala_actual = salas[id]
	_activar(sala_actual, true)
	mover_a_sala(rena, sala_actual)
	rena.position = sala_actual.punto_entrada(desde)
	rena.objetivo = rena.position
	rena.moviendose = false
	_sacar_flechita()
	_quieta = 0.0
	_desafio_con_ayuda = ""
	hud.set_ayuda(false)
	sala_actual.al_entrar(desde)
	hud.set_objetivo(sala_actual.texto_objetivo())
	await fundir(0.0)
	bloqueado = false
	guardar_progreso()
	sala_actual.despues_de_entrar(desde)


## Pone al personaje `p` en `sala` (lo saca de donde estaba).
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


## Lleva la pantalla a negro (`alfa` = 1) o la vuelve a mostrar (`alfa` = 0).
func fundir(alfa: float, duracion := 0.25) -> void:
	var tw := create_tween()
	tw.tween_property(_fundido, "color:a", alfa, duracion)
	await tw.finished


func _activar(sala: Sala, si: bool) -> void:
	sala.visible = si
	sala.process_mode = Node.PROCESS_MODE_INHERIT if si else Node.PROCESS_MODE_DISABLED


# --- Clicks -------------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if bloqueado or Dialogo.activo or sala_actual == null:
		return
	if event.is_action_pressed("accion"):
		get_viewport().set_input_as_handled()
		accion_con_teclado()
		return
	if event.is_action_pressed("ladrar"):
		get_viewport().set_input_as_handled()
		ladrar()
		return
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			click_en(sala_actual.get_local_mouse_position())
		elif event.button_index == MOUSE_BUTTON_RIGHT and controla_a_duna:
			ladrar()


## Espacio (o E): usa lo que esté más cerca de la jugadora. Si no hay nada cerca, la sala decide
## (por ejemplo, Duna suelta lo que tiene en la boca).
func accion_con_teclado() -> void:
	_quieta = 0.0
	_sacar_flechita()
	_orden += 1
	var c = _cercano_al_jugador()
	if c != null:
		Sonido.efecto("click")
		c.rebotar()
		c.al_click.call()
	elif sala_actual.has_method("accion_sin_objetivo"):
		sala_actual.accion_sin_objetivo()


## Lo clickeable más cerca de la jugadora, si está al alcance (para jugar con teclado).
func _cercano_al_jugador():
	var mejor = null
	var mejor_d := ALCANCE_TECLADO
	for c in sala_actual.clickeables:
		if not is_instance_valid(c) or c == jugador or not c.visible or not c.clickeable or c.get_parent() != sala_actual.mundo:
			continue
		var d := minf(jugador.position.distance_to(c.position), jugador.position.distance_to(c.punto_llegada()))
		if d < mejor_d:
			mejor_d = d
			mejor = c
	return mejor


## Duna ladra (Q, Shift o click derecho cuando se la maneja). La sala reacciona en `duna_ladro()`.
func ladrar() -> void:
	Sonido.efecto("guau")
	Efectos.burbuja(duna, Guion.texto("comun/textos", "duna_ladra"), 0.9, duna.tamano.y)
	duna.saltar()
	if sala_actual.has_method("duna_ladro"):
		sala_actual.duna_ladro()


## Un click en el punto `p` de la sala actual: camina hasta ahí, o hasta lo clickeable y lo usa.
## Público para poder probarlo con el bot.
func click_en(p: Vector2) -> void:
	_quieta = 0.0
	_sacar_flechita()
	_orden += 1
	var mi_orden := _orden
	if jugador.contiene(p):
		jugador.frenar()
		if sala_actual.has_method("click_en_jugador"):
			sala_actual.click_en_jugador()
		return
	var c = sala_actual.clickeable_en(p)
	if c == null:
		Sonido.efecto("paso")
		Efectos.marcador_click(sala_actual, p)
		jugador.ir_a(p)
		return
	Sonido.efecto("click")
	if c.sin_caminar:
		c.rebotar()
		c.al_click.call()
		return
	var destino: Vector2 = c.punto_llegada()
	jugador.ir_a(destino)
	await jugador.llego
	# Si mientras caminaba pasó otra cosa (otro click, un diálogo), no hace nada.
	if mi_orden != _orden or bloqueado or Dialogo.activo or jugador.position.distance_to(jugador.objetivo) > 2.0:
		return
	if not is_instance_valid(c):
		return   # lo que se clickeó ya no está (alguien que se fue)
	if absf(c.position.x - jugador.position.x) > 2.0:
		jugador.mirando = signf(c.position.x - jugador.position.x)
		jugador.queue_redraw()
	c.rebotar()
	c.al_click.call()


func _process(delta: float) -> void:
	if sala_actual == null:
		return
	_contar_quieta(delta)
	var c = null
	if not bloqueado and not Dialogo.activo:
		var dir := Input.get_vector("mover_izquierda", "mover_derecha", "mover_arriba", "mover_abajo")
		if dir != Vector2.ZERO:
			_orden += 1            # cancela el click que estuviera en camino
			_quieta = 0.0
			_sacar_flechita()
			jugador.mover_con_teclas(dir, delta)
		c = sala_actual.clickeable_en(sala_actual.get_local_mouse_position())
		if c == null:
			c = _cercano_al_jugador()   # con teclado: se resalta lo que se puede usar con Espacio
	if c != _resaltado:
		if _resaltado != null and is_instance_valid(_resaltado):
			_resaltado.resaltado = false
		_resaltado = c
		if c != null:
			c.resaltado = true
			Sonido.efecto("hover")
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if c != null else Input.CURSOR_ARROW)
		hud.set_hover(c.nombre if c != null else "")


# --- "Que lo haga Oco" ----------------------------------------------------------
#
# Cada minijuego avisa cuando la jugadora falla (`registrar_fallo`) y cuando lo supera
# (`desafio_superado`). A los INTENTOS_PARA_AYUDA fallos aparece el botón "Que lo haga Oco";
# si lo toca, se llama a `ayuda_de_oco(desafio)` de la sala actual (o de la zona), que lo
# resuelve "mal, pero lo resuelve". Los minijuegos de elegir opciones, en vez del botón,
# agregan la opción con `opcion_de_ayuda()`.

## Suma un fallo. Con `con_boton` en false no prende el botón (para los minijuegos de elegir
## opciones, que agregan "Que lo haga Oco" como una opción más).
func registrar_fallo(desafio: String, con_boton := true) -> void:
	_fallos[desafio] = _fallos.get(desafio, 0) + 1
	Sonido.efecto("fallo")
	if con_boton:
		ofrecer_ayuda(desafio)


## Prende el botón "Que lo haga Oco" si ese desafío ya tiene los fallos necesarios
## (por ejemplo, al volver a entrar a la sala del desafío).
func ofrecer_ayuda(desafio: String) -> void:
	if puede_ayudar(desafio) and _desafio_con_ayuda != desafio:
		_desafio_con_ayuda = desafio
		hud.set_ayuda(true, opcion_de_ayuda())


func desafio_superado(desafio: String) -> void:
	_fallos.erase(desafio)
	if _desafio_con_ayuda == desafio:
		_desafio_con_ayuda = ""
		hud.set_ayuda(false)


func puede_ayudar(desafio: String) -> bool:
	return _fallos.get(desafio, 0) >= INTENTOS_PARA_AYUDA


## El texto del botón / la opción de ayuda.
func opcion_de_ayuda() -> String:
	return Guion.texto("comun/textos", "que_lo_haga_oco")


## La jugadora tocó "Que lo haga Oco" (el botón, o la opción en un minijuego de elegir).
func pedir_ayuda(desafio := "") -> void:
	if desafio == "":
		desafio = _desafio_con_ayuda
	if desafio == "" or bloqueado:
		return
	_desafio_con_ayuda = ""
	hud.set_ayuda(false)
	Estado.datos.ayudas_de_oco += 1
	for objeto in [sala_actual, self]:
		if objeto.has_method("ayuda_de_oco"):
			await objeto.ayuda_de_oco(desafio)
			break
	_fallos.erase(desafio)


# --- La flechita (si se queda quieta mucho rato) ---------------------------------

func _contar_quieta(delta: float) -> void:
	if bloqueado or Dialogo.activo or jugador.moviendose:
		_quieta = 0.0
		return
	_quieta += delta
	if _quieta >= SEGUNDOS_PARA_FLECHITA and _flechita == null:
		var destino = sala_actual.objetivo_olfato()
		if destino != null:
			_flechita = Efectos.flechita(sala_actual, destino)
			Efectos.burbuja(duna, "?", 1.2, duna.tamano.y)


func _sacar_flechita() -> void:
	if _flechita != null and is_instance_valid(_flechita):
		_flechita.queue_free()
	_flechita = null


# --- Guardado a mitad de zona ---------------------------------------------------

## Guarda cómo va la zona. Se llama solo al cambiar de sala y al cerrar la ventana; las zonas lo
## llaman además cuando pasa algo importante (terminar una estación, por ejemplo).
func guardar_progreso() -> void:
	if id_zona == "" or not Calendario.APERTURA_ZONAS.has(id_zona) or flags.get("cerrando", false):
		return
	var marcas := {}
	for k in flags:
		if k not in marcas_de_un_momento():
			marcas[k] = flags[k]
	Estado.guardar_progreso(id_zona, {"flags": marcas, "extra": progreso_extra()})


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		guardar_progreso()


# --- Cierre de la zona ---------------------------------------------------------

## El final común de todos los recuerdos:
##   1. la escena de cierre (`dialogos/<zona>.txt`, sección `escena`): el momento tierno,
##      el Oco de esa época que se desvanece "hacia adelante"…
##   2. el pedazo de la carta (`dialogos/carta.txt`, sección con el id de la zona),
##   3. se guarda la zona como terminada,
##   4. vuelta al cuarto, donde aparece la foto de este recuerdo en la pared.
func cerrar_zona(escena := "cierre") -> void:
	bloqueado = true
	flags["cerrando"] = true
	if Guion.existe("%s/%s" % [id_zona, escena]):
		await Guion.correr("%s/%s" % [id_zona, escena], self)
	await fundir(1.0, 0.8)
	flags["carta_abierta"] = true
	await PedazoDeCarta.mostrar(self, id_zona)
	Estado.completar_zona(id_zona)
	Juego.volver_al_cuarto(id_zona)


# --- Duna ---------------------------------------------------------------------

func acariciar_duna() -> void:
	Sonido.efecto("duna")
	duna.saltar()
	Efectos.burbuja(duna, "<3", 1.0, duna.tamano.y)
	if sala_actual.has_method("duna_acariciada"):
		sala_actual.duna_acariciada()


## El botón del olfato: Duna deja huellitas hasta lo que la sala diga en `objetivo_olfato()`.
func olfatear() -> void:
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
		Efectos.burbuja(duna, Guion.texto("comun/textos", "duna_olfatea"), 1.2, duna.tamano.y)


# --- Ayudas -------------------------------------------------------------------

func nuevo_personaje(tam: Vector2, col: Color, nom: String, vel: float) -> Personaje:
	var p := Personaje.new()
	p.tamano = tam
	p.color = col
	p.nombre = nom
	p.velocidad = vel
	if Personaje.tiene_sprites(nom.to_lower()):
		p.aspecto = nom.to_lower()
	return p


# --- Ayudas para el bot de prueba ---------------------------------------------

## Cada 5 segundos imprime el estado, para encontrar dónde se trabó el bot si se traba.
func _vigia_del_bot() -> void:
	while is_inside_tree():
		await get_tree().create_timer(5.0).timeout
		print("[vigía] sala=%s escenas=%d bloqueado_a_mano=%s dialogo=%s rena=%s caminando=%s" % [
			sala_actual.name if sala_actual else "-", escenas_activas, _bloqueado, Dialogo.activo,
			rena.position.round(), rena.moviendose])


## Espera a que no haya diálogo ni transición.
func bot_esperar_libre() -> void:
	await get_tree().process_frame
	while is_inside_tree() and (Dialogo.activo or bloqueado):
		await get_tree().process_frame


## Espera a que Rena deje de caminar.
func bot_esperar_quieta() -> void:
	await get_tree().process_frame
	while jugador.moviendose or Dialogo.activo:
		await get_tree().process_frame


## Espera a estar en `sala` con el fundido terminado (aunque arranque una escena enseguida).
func bot_esperar_sala(sala: Sala) -> void:
	while sala_actual != sala or _fundido.color.a > 0.01:
		await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout


func bot_esperar(segundos: float) -> void:
	await get_tree().create_timer(segundos).timeout


## Guarda una captura en la carpeta de la variable de entorno RENA_CAPTURAS (si está).
func bot_foto(nombre: String) -> void:
	var carpeta := OS.get_environment("RENA_CAPTURAS")
	if carpeta == "":
		return
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(carpeta.path_join(nombre + ".png"))
