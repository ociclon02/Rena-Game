extends Zona
## Chaco 1: la mañana de la misión en Lote 20 (Villa Ángela). Ficha: docs/zonas/chaco.md.
## Textos: dialogos/chaco.txt.
##
## Lo que pasó: dormían en un colegio que les prestaron; salían a misionar casa por casa en grupos de a
## tres (Rena, Oco y Santi). Calles de tierra, un sol impresionante, casas chiquitas de ladrillo, la gente
## les sacaba sillas para charlar afuera. Sombra había muy poquita y agua, uno o dos termitos.
## Saliendo, ella le cuenta que deja el grupo misionero (arranca a trabajar en el teatro); a Oco eso lo
## pone muy triste, a escondidas.
##
## El juego: en Chaco la jugadora ES la Rena de esa época. Moverse por el pueblo es medir sombra contra
## agua (`aguante`, `termos`); las sombras salen de `calle.gd` y se achican a medida que se acerca el
## mediodía. Las casas se juegan con "La silla" (`silla.gd`).

const SalaCalle := preload("res://scripts/zonas/chaco/calle.gd")
const SalaCocina := preload("res://scripts/zonas/chaco/cocina.gd")
const SalaPatio := preload("res://scripts/zonas/chaco/patio.gd")
const SalaAula := preload("res://scripts/zonas/chaco/aula.gd")
const SolHud := preload("res://scripts/zonas/chaco/sol_hud.gd")

const HORA_INICIO := 8.5                 ## 8:30, saliendo del colegio
const HORA_ALMUERZO := 12.5
const MINUTOS_POR_SEGUNDO := 1.0         ## el reloj del pueblo, mientras se camina
const MINUTOS_POR_CASA := 45.0
const SEGUNDOS_DE_SOL := 14.0            ## caminando a pleno sol del mediodía, de lleno a vacío
const TRAGOS_POR_TERMO := 4
const POR_TRAGO := 25.0
const VELOCIDAD_SOMBRA := 140.0
const VELOCIDAD_SOL := 100.0
const VELOCIDAD_AGOTADA := 75.0

var hora := HORA_INICIO
var aguante := 100.0
var termos := [TRAGOS_POR_TERMO, TRAGOS_POR_TERMO]
var en_sombra := true
var santi: Personaje
var sol_hud
var _calor: ColorRect
var _mareandose := false
var _sala_guardada := ""


func _init() -> void:
	id_zona = "chaco"
	musica = "cuarto"
	con_oco = true


func crear_salas() -> Dictionary:
	return {"calle_1": SalaCalle.new(1), "calle_2": SalaCalle.new(2), "cocina": SalaCocina.new(),
		"patio": SalaPatio.new(), "aula": SalaAula.new()}


func sala_inicial() -> String:
	# Para probar: `-- --bot --sala=cocina` arranca directo en esa sala.
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sala=") and a.substr(7) in salas:
			flags["salida"] = true
			flags["casa_1"] = true
			if a.substr(7) in ["patio", "aula"]:
				flags["cocina_intro"] = true
				flags["cocina"] = true
			return a.substr(7)
	return _sala_guardada if _sala_guardada in salas else "calle_1"


func preparar() -> void:
	rena.aspecto = "rena_chaco"           # la jugadora es la Rena de esa época
	oco.aspecto = "oco_chaco"
	oco.seguir_a = rena
	oco.distancia_seguir = 22.0
	santi = nuevo_personaje(Vector2(12, 23), Color(0.45, 0.6, 0.4), "Santi", 140.0)
	santi.seguir_a = oco
	santi.distancia_seguir = 20.0
	santi.clickeable = true
	santi.sin_caminar = true
	santi.al_click = func() -> void: Guion.correr("chaco/santi", self)
	var capa := CanvasLayer.new()
	capa.layer = 5
	add_child(capa)
	# El calor: la pantalla se blanquea un poquito cuando el aguante está bajo y se está al sol.
	_calor = ColorRect.new()
	_calor.set_anchors_preset(Control.PRESET_FULL_RECT)
	_calor.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_calor.color = Color(1, 0.97, 0.85, 0.0)
	capa.add_child(_calor)
	sol_hud = SolHud.new()
	sol_hud.zona = self
	add_child(sol_hud)
	hud.con_olfato = true
	# Duna todavía no existe en la vida de Oco: para todos es un perro desconocido.
	duna.nombre = Guion.texto("chaco/textos", "perro")
	hud.set_texto_olfato(Guion.texto("chaco/textos", "olfato"))


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else "", "hora": hora,
		"aguante": aguante, "termos": termos.duplicate()}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))
	hora = float(extra.get("hora", HORA_INICIO))
	aguante = float(extra.get("aguante", 100.0))
	var t: Array = extra.get("termos", [])
	if t.size() == 2:
		termos = [int(t[0]), int(t[1])]


func hablar_con_oco() -> void:
	await Guion.correr("chaco/oco", self)


# --- El sol ---------------------------------------------------------------------

## Qué tan alto está el sol: 0 a la mañana temprano, 1 al mediodía.
func sol_alto() -> float:
	return clampf((hora - HORA_INICIO) / (12.0 - HORA_INICIO), 0.0, 1.0)


## El largo de las sombras: 1 a la mañana, casi nada al mediodía (el sol está arriba).
func largo_sombra() -> float:
	return clampf((12.6 - hora) / (12.6 - HORA_INICIO), 0.06, 1.0)


func hora_texto() -> String:
	var h := int(hora)
	return "%d:%02d" % [h, int((hora - h) * 60.0)]


func tragos() -> int:
	return termos[0] + termos[1]


## Un trago del termo que tenga agua (el que está empezado primero).
func tomar_agua() -> void:
	if bloqueado or Dialogo.activo or _mareandose:
		return
	var i := 0 if termos[0] > 0 and (termos[0] < TRAGOS_POR_TERMO or termos[1] == 0 or termos[1] == TRAGOS_POR_TERMO) else 1
	if termos[i] <= 0:
		hud.aviso(Guion.texto("chaco/textos", "sin_agua"))
		Sonido.efecto("click", -6.0)
		return
	termos[i] -= 1
	aguante = minf(100.0, aguante + POR_TRAGO)
	Sonido.efecto("brillo", -8.0)
	Efectos.texto_flotante(sala_actual, rena.position + Vector2(0, -50), "+", Color(0.55, 0.8, 1.0))
	if tragos() == 0:
		hud.aviso(Guion.texto("chaco/textos", "ultimo_trago"))


func llenar_termos() -> void:
	if tragos() < 2 * TRAGOS_POR_TERMO:
		termos = [TRAGOS_POR_TERMO, TRAGOS_POR_TERMO]
		hud.aviso(Guion.texto("chaco/textos", "termos_llenos"))
		Sonido.efecto("brillo")


func _process(delta: float) -> void:
	super(delta)
	if sala_actual == null:
		return
	var afuera := sala_actual.has_method("en_sombra")
	sol_hud.visible = afuera
	if not afuera:                       # adentro (la cocina): ni sol ni aguante
		en_sombra = true
		rena.velocidad = VELOCIDAD_SOMBRA
		_calor.color.a = 0.0
		return
	en_sombra = sala_actual.en_sombra(rena.position)
	var corre_el_tiempo := not bloqueado and not Dialogo.activo and not _mareandose
	if corre_el_tiempo:
		hora = minf(hora + delta * MINUTOS_POR_SEGUNDO / 60.0, 13.0)
		if not en_sombra:
			var intensidad := lerpf(0.55, 1.0, sol_alto())
			var ritmo := 1.0 if rena.moviendose else 0.4
			aguante = maxf(0.0, aguante - delta * 100.0 / SEGUNDOS_DE_SOL * intensidad * ritmo)
		elif sala_actual.descanso_en(rena.position) and not rena.moviendose:
			aguante = minf(100.0, aguante + delta * 8.0)
	rena.velocidad = VELOCIDAD_SOMBRA if en_sombra else (VELOCIDAD_AGOTADA if aguante < 25.0 else VELOCIDAD_SOL)
	var blanco := 0.0 if en_sombra else clampf((40.0 - aguante) / 40.0, 0.0, 1.0) * 0.35
	_calor.color.a = move_toward(_calor.color.a, blanco, delta * 0.5)
	if aguante <= 0.0 and corre_el_tiempo:
		_marearse()


## Se terminó el aguante: no se pierde, pero se pierde tiempo. Rena se marea, todo se pone blanco y
## aparece sentada en la sombra más cercana.
func _marearse() -> void:
	_mareandose = true
	bloqueado = true
	rena.frenar()
	var tw := create_tween()
	tw.tween_property(_calor, "color:a", 1.0, 0.8)
	await tw.finished
	var s: Vector2 = sala_actual.sombra_mas_cercana(rena.position)
	rena.position = s
	oco.position = s + Vector2(-18, 4)
	santi.position = s + Vector2(18, 4)
	duna.position = s + Vector2(8, 10)
	aguante = 45.0
	hora = minf(hora + 0.5, 13.0)
	await get_tree().create_timer(0.4).timeout
	var tw2 := create_tween()
	tw2.tween_property(_calor, "color:a", 0.0, 1.0)
	await tw2.finished
	await Guion.correr("chaco/mareo", self)
	bloqueado = false
	_mareandose = false


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_T:
		tomar_agua()
		get_viewport().set_input_as_handled()
		return
	super(event)


# --- Bot ------------------------------------------------------------------------

## Recorre sala por sala hasta el cierre; el FIN lo imprime el cuarto, cuando aparece la foto nueva.
func bot() -> void:
	while is_inside_tree() and not flags.get("carta_abierta", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] chaco: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("carta_abierta", false):
			await get_tree().process_frame
	print("[bot] chaco: cierre (relax = %s)" % flags.get("relax", "?"))
