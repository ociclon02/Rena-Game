extends Zona
## Las rifas en la facultad, en cajas grises. Ficha: docs/zonas/rifas.md.
##
## "Hoy no salgo de acá sin venderlas todas": 40 rifas contra reloj. El reloj es blando: si se
## acaba, Oco se compra las que faltan con su plata y el final cambia un poco. Orden libre entre:
##   - el patio (patio.gd): venta al paso con el medidor, rachas, Duna que pone ojitos, el de
##     auriculares que sólo escucha si Duna ladra, el que tiene hambre, y el grupo de estudio;
##   - la cadena de trueques: grupo de estudio → resaltador → fotocopiadora → destapador → buffet
##     (buffet.gd) → medialuna, que se le da al que tiene hambre (compra dos) o a Oco (+30 segundos);
##   - el Aula 12 (aula.gd, sigilo) y la biblioteca (biblioteca.gd, mímica);
##   - el que "ya compró", que aparece en todos lados con excusas cada vez peores.
## Al llegar a 40: Oco sale corriendo y corte a la parroquia (parroquia.gd): "Me quedé sin rifas."
## Todos los textos están en `dialogos/rifas.txt`.

const SalaPatio := preload("res://scripts/zonas/rifas/patio.gd")
const SalaAula := preload("res://scripts/zonas/rifas/aula.gd")
const SalaBiblioteca := preload("res://scripts/zonas/rifas/biblioteca.gd")
const SalaBuffet := preload("res://scripts/zonas/rifas/buffet.gd")
const SalaParroquia := preload("res://scripts/zonas/rifas/parroquia.gd")

const META := 40
const SEGUNDOS := 330.0
const RACHA_VENTANA := 7.0           ## ventas al paso seguidas, con menos de esto entre una y otra
const EXTRA_MEDIALUNA := 30.0        ## segundos que gana Oco si se come la medialuna
const SALAS_QUE_SE_REINICIAN := ["aula", "biblioteca"]   ## si se cierra el juego a mitad, arrancan de cero
## Dónde aparece el que "ya compró" cada vez (la última, compra).
const LUGARES_YA_COMPRO := [["patio", Vector2(446, 170)], ["buffet", Vector2(360, 214)],
		["patio", Vector2(56, 132)], ["patio", Vector2(250, 246)], ["patio", Vector2(446, 236)]]

var rifas := 0
var stats := {"atrapada": 0, "shh": 0, "que": 0, "rachas": 0, "perfectas": 0}
## Rifas vendidas en cada sala. Al guardar no cuentan las del aula o la biblioteca si quedaron a
## medias: al volver, esas salas arrancan de cero y no se cuentan dos veces.
var ventas := {}
var reloj := SEGUNDOS
var usado := 0.0                     ## segundos jugados de verdad (para el récord)
var bolsillo: Array = []             ## lo que lleva Rena: "resaltador", "destapador", "medialuna"
var ya_compro: Personaje
var ya_compro_veces := 0
var racha := 0

var _t_racha := 0.0
var _t_apuro := 25.0
var _terminando := false
var _panel_reloj: PanelContainer
var _reloj: Label
var _panel_bolsillo: PanelContainer
var _bolsillo: Label


func _init() -> void:
	id_zona = "rifas"
	musica = "rifas"
	con_oco = true


func crear_salas() -> Dictionary:
	return {
		"patio": SalaPatio.new(),
		"aula": SalaAula.new(),
		"biblioteca": SalaBiblioteca.new(),
		"buffet": SalaBuffet.new(),
		"parroquia": SalaParroquia.new(),
	}


func sala_inicial() -> String:
	return "patio"


func preparar() -> void:
	Dialogo.oco_dijo_que.connect(func() -> void: stats["que"] += 1)
	hud.etiqueta_contador = Guion.texto("rifas/textos", "contador")
	hud.set_contador(0, META)
	_crear_reloj_y_bolsillo()
	ya_compro = nuevo_personaje(Vector2(12, 22), Color(0.55, 0.72, 0.5), "El que ya compró", 120.0)
	ya_compro.clickeable = true
	ya_compro.al_click = _tocar_ya_compro
	ya_compro.punto_llegada_relativo = Vector2(-16, 2)
	ya_compro.mirando = -1.0
	_ubicar_ya_compro()


# --- Guardado a mitad de zona ---------------------------------------------------

func marcas_de_un_momento() -> Array:
	return super() + ["fin"]


func progreso_extra() -> Dictionary:
	var firmes := 0
	for sala_id in ventas:
		if sala_id not in SALAS_QUE_SE_REINICIAN or flags.get(sala_id + "_completa", false):
			firmes += ventas[sala_id]
	var ventas_firmes := ventas.duplicate()
	for sala_id in SALAS_QUE_SE_REINICIAN:
		if not flags.get(sala_id + "_completa", false):
			ventas_firmes.erase(sala_id)
	return {"rifas": firmes, "ventas": ventas_firmes, "stats": stats.duplicate(), "reloj": reloj,
			"usado": usado, "bolsillo": bolsillo.duplicate(), "ya_compro_veces": ya_compro_veces}


func restaurar_progreso(extra: Dictionary) -> void:
	rifas = int(extra.get("rifas", 0))
	ventas = extra.get("ventas", {}).duplicate()
	for k in extra.get("stats", {}):
		stats[k] = int(extra["stats"][k])
	reloj = float(extra.get("reloj", SEGUNDOS))
	usado = float(extra.get("usado", 0.0))
	bolsillo = extra.get("bolsillo", []).duplicate()
	ya_compro_veces = int(extra.get("ya_compro_veces", 0))
	_ubicar_ya_compro()
	if flags.get("aula_completa", false):
		salas["aula"].restaurar_completa()
	if flags.get("biblioteca_completa", false):
		salas["biblioteca"].restaurar_completa()
	salas["patio"].restaurar()
	salas["buffet"].restaurar()
	hud.set_contador(rifas, META)
	_actualizar_reloj()
	_actualizar_bolsillo()


# --- El reloj -------------------------------------------------------------------

func _process(delta: float) -> void:
	super(delta)
	if not flags.get("intro", false) or flags.get("fin", false) or _terminando:
		return
	if escenas_activas > 0 or Dialogo.activo or get_tree().paused:
		return
	reloj -= delta
	usado += delta
	_t_racha -= delta
	if _t_racha <= 0.0:
		racha = 0
	_actualizar_reloj()
	Sonido.ritmo_musica(1.0 if reloj > 90.0 else (1.1 if reloj > 30.0 else 1.22))
	# Oco, cada vez más desesperado.
	_t_apuro -= delta
	if _t_apuro <= 0.0:
		_t_apuro = 30.0 if reloj > 60.0 else 14.0
		if oco.get_parent() == sala_actual.mundo and oco.visible:
			var lista := "rifas/oco_apurado_poco" if reloj > 150.0 else ("rifas/oco_apurado" if reloj > 60.0 else "rifas/oco_desesperado")
			Efectos.burbuja(oco, Guion.siguiente(lista), 2.0, oco.tamano.y)
	if reloj <= 0.0:
		reloj = 0.0
		_actualizar_reloj()
		_final(true)


func _actualizar_reloj() -> void:
	var s := maxi(ceili(reloj), 0)
	_reloj.text = "%s  %d:%02d" % [Guion.texto("rifas/textos", "tiempo"), s / 60, s % 60]
	_panel_reloj.visible = flags.get("intro", false)
	var urgente := reloj <= 60.0
	_reloj.add_theme_color_override("font_color", Color(0.8, 0.2, 0.25) if urgente else Color(0.45, 0.25, 0.15))
	if urgente and ceili(reloj) != ceili(reloj + get_process_delta_time()) and reloj > 0.0:
		_panel_reloj.pivot_offset = _panel_reloj.size / 2.0
		_panel_reloj.scale = Vector2(1.15, 1.15)
		_panel_reloj.create_tween().tween_property(_panel_reloj, "scale", Vector2.ONE, 0.2)


func sumar_tiempo(segundos: float) -> void:
	reloj += segundos
	_actualizar_reloj()
	Efectos.texto_flotante(sala_actual, rena.position + Vector2(0, -34), "+%d s" % int(segundos), Color(0.4, 0.75, 1.0))


# --- Vender ---------------------------------------------------------------------

## Suma rifas vendidas a `a_quien`. Las del patio (`al_paso`) arman rachas: tres seguidas y cada
## venta suma una de regalo.
func vender(a_quien: Node2D, cuantas := 1, al_paso := false) -> void:
	if al_paso:
		racha = racha + 1 if _t_racha > 0.0 else 1
		_t_racha = RACHA_VENTANA
		if racha >= 3:
			cuantas += 1
			stats["rachas"] = maxi(stats["rachas"], racha)
			hud.aviso(Guion.texto("rifas/textos", "racha", {"n": racha}), 1.2)
	rifas += cuantas
	var sala_id: String = salas.find_key(sala_actual)
	ventas[sala_id] = ventas.get(sala_id, 0) + cuantas
	hud.set_contador(mini(rifas, META), META)
	Sonido.efecto("venta")
	var arriba: Vector2 = a_quien.position + Vector2(0, -a_quien.tamano.y)
	Efectos.confeti(sala_actual, arriba)
	Efectos.texto_flotante(sala_actual, arriba + Vector2(16, 4), "+%d" % cuantas)
	if a_quien is Personaje:
		a_quien.saltar()
	rena.saltar()
	guardar_progreso()
	if rifas >= META:
		_final(false)


## La venta al paso (en el patio y en la fila del buffet): el medidor, y según cómo salga, compra
## una, dos (perfecta), o "no, gracias". Duna cerca pone ojitos y agranda el verde.
## Devuelve cuántas compró.
func venta_al_paso(cliente: Personaje, tipo: String) -> int:
	var ojitos := duna.get_parent() == sala_actual.mundo and duna.position.distance_to(cliente.position) < 36.0
	if ojitos:
		duna.saltar()
		Efectos.burbuja(duna, Guion.texto("rifas/textos", "duna_ojitos"), 1.2, duna.tamano.y)
	var velocidad := 2.2 if tipo == "apurado" else 1.35
	velocidad *= 1.0 + 0.07 * mini(racha, 5)      # la racha la hace un poquito más difícil
	var ancho := 0.24 * (1.6 if ojitos else 1.0)
	bloqueado = true
	var r := await MedidorDeVenta.jugar(self, velocidad, ancho)
	bloqueado = false
	if r == "mala":
		Efectos.burbuja(cliente, Guion.siguiente("rifas/no_gracias"), 1.6, cliente.tamano.y)
		return 0
	var n := 2 if r == "perfecta" else 1
	if r == "perfecta":
		stats["perfectas"] += 1
	if tipo == "pareja":
		n += 1
	Efectos.burbuja(cliente, Guion.siguiente("rifas/compra_perfecta" if r == "perfecta" else "rifas/compra"),
			1.8, cliente.tamano.y)
	vender(cliente, n, true)
	return n


# --- El bolsillo (la cadena de trueques) ----------------------------------------

func guardar_en_bolsillo(cosa: String) -> void:
	if cosa not in bolsillo:
		bolsillo.append(cosa)
	hud.aviso(Guion.texto("rifas/textos", "conseguiste", {"cosa": Guion.texto("rifas/textos", "cosa_" + cosa)}))
	Sonido.efecto("brillo")
	_actualizar_bolsillo()
	guardar_progreso()


func sacar_del_bolsillo(cosa: String) -> void:
	bolsillo.erase(cosa)
	_actualizar_bolsillo()


func _actualizar_bolsillo() -> void:
	var nombres := bolsillo.map(func(c: String) -> String: return Guion.texto("rifas/textos", "cosa_" + c))
	_bolsillo.text = "%s %s" % [Guion.texto("rifas/textos", "bolsillo"), ", ".join(nombres)]
	_panel_bolsillo.visible = not bolsillo.is_empty()


# --- Oco ------------------------------------------------------------------------

func hablar_con_oco() -> void:
	if not flags.get("intro", false):
		salas["patio"].ir_a_ver_a_oco()
		return
	if "medialuna" in bolsillo:
		sacar_del_bolsillo("medialuna")
		flags["medialuna_usada"] = true
		await Guion.correr("rifas/medialuna_oco", self)
		sumar_tiempo(EXTRA_MEDIALUNA)
		return
	oco.saltar()
	Efectos.burbuja(oco, Guion.siguiente("rifas/oco_charla"), 2.2, oco.tamano.y)


# --- El que "ya compró" -----------------------------------------------------------

func _ubicar_ya_compro() -> void:
	var lugar: Array = LUGARES_YA_COMPRO[mini(ya_compro_veces, LUGARES_YA_COMPRO.size() - 1)]
	mover_a_sala(ya_compro, salas[lugar[0]])
	ya_compro.position = lugar[1]
	ya_compro.limites = salas[lugar[0]].limites
	ya_compro.visible = true
	ya_compro.modulate.a = 1.0


func _tocar_ya_compro() -> void:
	if flags.get("ya_compro_completo", false):
		Efectos.burbuja(ya_compro, Guion.texto("rifas/textos", "ya_compro_paz"), 1.6, ya_compro.tamano.y)
		return
	if ya_compro_veces >= LUGARES_YA_COMPRO.size() - 1:
		await Guion.correr("rifas/ya_compro_final", self)
		flags["ya_compro_completo"] = true
		vender(ya_compro, 3)
		_mostrar_rifa(ya_compro)
		return
	Efectos.burbuja(ya_compro, Guion.lista("rifas/ya_compro")[ya_compro_veces % Guion.lista("rifas/ya_compro").size()],
			2.0, ya_compro.tamano.y)
	ya_compro_veces += 1
	guardar_progreso()
	# Se va corriendo y aparece en otro lado.
	ya_compro.clickeable = false
	var sala_antes := sala_actual
	await get_tree().create_timer(1.2).timeout
	if not is_inside_tree():
		return
	ya_compro.ir_a(Vector2(500, ya_compro.position.y))
	var tw := ya_compro.create_tween()
	tw.tween_property(ya_compro, "modulate:a", 0.0, 0.8)
	await tw.finished
	if not is_inside_tree():
		return
	ya_compro.frenar()
	ya_compro.clickeable = true
	_ubicar_ya_compro()
	if sala_actual == sala_antes and salas.find_key(sala_actual) == LUGARES_YA_COMPRO[ya_compro_veces][0]:
		Efectos.burbuja(ya_compro, Guion.texto("rifas/textos", "ya_compro_otra_vez"), 1.4, ya_compro.tamano.y)


## Un papelito amarillo en la mano: ya compró.
func _mostrar_rifa(quien: Bloque) -> void:
	var rifa := Bloque.new()
	rifa.tamano = Vector2(7, 4)
	rifa.color = Color(1.0, 0.85, 0.3)
	rifa.position = Vector2(8, -quien.tamano.y + 2)
	quien.add_child(rifa)


# --- El final -----------------------------------------------------------------------

## Llegó a 40 (o se acabó el tiempo). Espera a que termine lo que está pasando, y va al final.
func _final(se_acabo: bool) -> void:
	if flags.get("fin", false) or _terminando:
		return
	_terminando = true
	while escenas_activas > 0 or Dialogo.activo or _bloqueado:
		await get_tree().process_frame
	await get_tree().create_timer(0.6).timeout
	flags["fin"] = true
	bloqueado = true
	Sonido.ritmo_musica(1.0)
	var faltaban := maxi(META - rifas, 0)
	var tiempo := int(usado)
	var record: int = int(Estado.datos.get("record_rifas", 0))
	var es_record := not se_acabo and (record == 0 or tiempo < record)
	if es_record:
		Estado.datos["record_rifas"] = tiempo
	flags["se_acabo"] = se_acabo
	flags["faltaban"] = faltaban
	flags["tiempo"] = "%d:%02d" % [tiempo / 60, tiempo % 60]
	flags["es_record"] = es_record
	flags["atrapada"] = stats["atrapada"]
	if se_acabo:
		rifas = META
		hud.set_contador(META, META)
	if sala_actual != salas["patio"]:
		await cambiar_sala("patio", "final")
		bloqueado = true
	await Guion.correr("rifas/se_acabo" if se_acabo else "rifas/ultima_rifa", salas["patio"])
	_panel_reloj.visible = false
	await cambiar_sala("parroquia", "final")
	bloqueado = true
	await cerrar_zona("cierre")


func _crear_reloj_y_bolsillo() -> void:
	_panel_reloj = Ui.panel(Ui.estilo_panel(Color(1, 0.95, 0.7), Color(0.6, 0.4, 0.2), 5, 4))
	_panel_reloj.position = Vector2(6, 32)
	_reloj = Ui.etiqueta("", 11, Color(0.45, 0.25, 0.15))
	_panel_reloj.add_child(_reloj)
	_panel_reloj.visible = false
	hud.get_child(0).add_child(_panel_reloj)
	_panel_bolsillo = Ui.panel(Ui.estilo_panel(Color(0.95, 0.97, 1.0), Color(0.35, 0.45, 0.6), 5, 4))
	_panel_bolsillo.position = Vector2(6, 56)
	_bolsillo = Ui.etiqueta("", 8, Color(0.25, 0.3, 0.45))
	_panel_bolsillo.add_child(_bolsillo)
	_panel_bolsillo.visible = false
	hud.get_child(0).add_child(_panel_bolsillo)
	_actualizar_reloj()


# --- Bot de prueba (sólo con el argumento --bot) --------------------------------
#
# Recorre todo: Oco, ventas al paso, el grupo de estudio, la cadena de trueques, el buffet, la
# medialuna para Oco, el aula, la biblioteca, el que "ya compró" y las ventas que falten.
# Con `--bot-reloj=N` deja el reloj en N segundos y no hace nada, para probar el "se acabó".
# Con `--bot-ayuda`, en el aula y la biblioteca prueba "Que lo haga Oco".
# Con `--bot-cortar`, cierra el juego después de la cadena (y `--bot-continuar` sigue desde ahí).

func bot() -> void:
	var patio = salas["patio"]
	await bot_esperar_libre()
	await bot_foto("01_patio_oco_vende")
	var args := OS.get_cmdline_user_args()
	if not flags.get("intro", false):
		hablar_con_oco()
		while not flags.get("intro", false):
			await get_tree().process_frame
		await bot_esperar_libre()
	for a in args:
		if a.begins_with("--bot-reloj="):
			reloj = float(a.trim_prefix("--bot-reloj="))
			print("[bot] rifas: reloj en %d s, sin vender nada" % int(reloj))
			while not flags.get("carta_abierta", false):
				await get_tree().process_frame
			print("[bot] FIN rifas=%d se_acabo=%s" % [rifas, flags.get("se_acabo", false)])
			return
	print("[bot] arranca: rifas=%d reloj=%d bolsillo=%s marcas=%s" % [rifas, int(reloj), bolsillo, flags.keys()])

	# Ventas al paso
	await _bot_vender_al_paso(3, true)
	await bot_foto("03_racha")
	await _bot_tocar(ya_compro)
	await bot_esperar(2.5)

	# El grupo de estudio → resaltador → fotocopiadora → destapador → buffet → medialuna
	await _bot_tocar(patio.grupo[0])
	await bot_esperar_libre()
	await bot_foto("04_grupo_listo")
	await _bot_tocar(patio.fotocopiador)
	await bot_esperar_libre()
	await _bot_tocar(patio.puerta_buffet)
	await bot_esperar_sala(salas["buffet"])
	await bot_foto("05_buffet")
	await _bot_tocar(salas["buffet"].buffetero)
	await bot_esperar_libre()
	if ya_compro.get_parent() == sala_actual.mundo:
		await _bot_tocar(ya_compro)
		await bot_esperar(2.5)
	for c in salas["buffet"].fila:
		await _bot_tocar(c)
		await bot_esperar_libre()
	click_en(salas["buffet"].salida.position + Vector2(0, -4))
	await bot_esperar_sala(patio)
	await bot_esperar_libre()
	hablar_con_oco()      # la medialuna, para Oco
	await bot_esperar_libre()
	print("[bot] cadena: rifas=%d bolsillo=%s reloj=%d" % [rifas, bolsillo, int(reloj)])
	if "--bot-cortar" in args:
		# Simula que se cierra el juego de golpe a mitad de la zona.
		guardar_progreso()
		print("[bot] CORTE: guardado=%s" % Estado.progreso_de(id_zona).get("extra", {}))
		get_tree().quit()
		return

	# El aula
	var aula = salas["aula"]
	var con_ayuda := "--bot-ayuda" in args
	await _bot_tocar(patio.puerta_aula)
	await bot_esperar_sala(aula)
	await bot_foto("06_aula")
	for i in aula.alumnos.size():
		if aula.terminado:
			break
		var alumno: Personaje = aula.alumnos[i]
		if aula.vendidos.has(alumno):
			continue
		if con_ayuda and i < 2:
			while aula.estado != SalaAula.MIRANDO:
				await get_tree().process_frame
			click_en(alumno.position + Vector2(0, -8))
			await get_tree().create_timer(0.9).timeout
			await bot_esperar_libre()
			if i == 1:
				await bot_esperar(0.5)
				pedir_ayuda()
				await bot_esperar(0.5)
				await bot_esperar_libre()
		while aula.estado != SalaAula.ESCRIBIENDO or aula.ocupado():
			await get_tree().process_frame
		click_en(alumno.position + Vector2(0, -8))
		await get_tree().create_timer(0.3).timeout
		await bot_esperar_quieta()
		await get_tree().create_timer(0.3).timeout
	while not flags.get("aula_completa", false) or escenas_activas > 0:
		await get_tree().process_frame
	await bot_esperar_libre()
	click_en(Vector2(240, 266))
	await bot_esperar_sala(patio)
	await bot_esperar_libre()
	print("[bot] aula: rifas=%d" % rifas)

	# La biblioteca
	var biblio = salas["biblioteca"]
	await _bot_tocar(patio.puerta_biblio)
	await bot_esperar_sala(biblio)
	await bot_foto("07_biblio")
	if con_ayuda:
		Dialogo.eleccion_automatica = func(opciones: Array) -> int:
			var ayuda := opcion_de_ayuda()
			if ayuda in opciones:
				return opciones.find(ayuda)
			for k in opciones.size():
				if opciones[k] != biblio.gesto_correcto:
					return k
			return 0
	else:
		Dialogo.eleccion_automatica = func(opciones: Array) -> int:
			return maxi(opciones.find(biblio.gesto_correcto), 0)
	for e in biblio.estudiantes:
		while not biblio.vendidos.has(e) and not flags.get("fin", false):
			await bot_esperar_libre()
			if biblio.vendidos.has(e):
				break
			click_en(e.position + Vector2(0, -8))
			await get_tree().create_timer(2.2).timeout
	Dialogo.eleccion_automatica = Callable()
	while not flags.get("biblioteca_completa", false) and not flags.get("fin", false):
		await get_tree().process_frame
	await bot_esperar_libre()
	if not flags.get("fin", false):
		click_en(Vector2(240, 266))
		await bot_esperar_sala(patio)
		await bot_esperar_libre()
	print("[bot] biblio: rifas=%d reloj=%d" % [rifas, int(reloj)])

	# El que "ya compró", hasta que compre, y lo que falte, al paso.
	while not flags.get("ya_compro_completo", false) and not flags.get("fin", false):
		if ya_compro.get_parent() != sala_actual.mundo:
			break
		await _bot_tocar(ya_compro)
		await bot_esperar(2.6)
		await bot_esperar_libre()
	print("[bot] ya compró: %s, rifas=%d" % [flags.get("ya_compro_completo", false), rifas])
	if not flags.get("fin", false):
		await _bot_vender_al_paso(20, false)
	while is_inside_tree() and not flags.get("carta_abierta", false):
		await get_tree().process_frame
	if not is_inside_tree():
		return
	await bot_esperar(1.3)
	await bot_foto("12_carta")
	print("[bot] FIN rifas=%d tiempo=%s stats=%s ayudas_de_oco=%d" % [rifas, flags.get("tiempo", "?"), stats,
			Estado.datos.ayudas_de_oco])


## Camina hasta `c` (un clickeable) y lo usa, como un click de la jugadora.
func _bot_tocar(c: Bloque) -> void:
	if not is_inside_tree() or flags.get("fin", false):
		return
	await bot_esperar_libre()
	click_en(c.position + Vector2(0, -c.tamano.y / 2.0))
	await get_tree().create_timer(0.2).timeout
	while is_inside_tree() and (rena.moviendose or bloqueado or Dialogo.activo):
		await get_tree().process_frame


## Le vende al paso a `cuantos` clientes del patio (los más cercanos que no compraron).
func _bot_vender_al_paso(cuantos: int, con_foto: bool) -> void:
	var patio = salas["patio"]
	var hechas := 0
	var intentos := 0
	while hechas < cuantos and intentos < 40 and is_inside_tree() and not flags.get("fin", false):
		intentos += 1
		await bot_esperar_libre()
		var c = patio.cliente_para_el_bot(rena.position)
		if c == null:
			await bot_esperar(1.0)
			continue
		# La alcanza (los apurados se mueven: se corrige el rumbo unas veces).
		for k in 6:
			if not is_instance_valid(c) or rena.position.distance_to(c.position) < 30.0:
				break
			rena.ir_a(c.position + Vector2(-14, 2))
			await bot_esperar(0.25)
		if not is_instance_valid(c) or rena.position.distance_to(c.position) > 44.0:
			continue
		if c.get_meta("tipo") == "auriculares" and not patio.atento(c):
			ladrar()
			await bot_esperar(0.3)
			if con_foto:
				await bot_foto("02b_auriculares")
		var antes := rifas
		patio._tocar_cliente(c)
		var t := 0.0
		while is_inside_tree() and t < 6.0 and not flags.get("fin", false) and (bloqueado or t < 0.3):
			if con_foto and hechas == 0:
				for hijo in get_children():
					if hijo is MedidorDeVenta:
						await bot_foto("02_medidor")
						con_foto = false
			await get_tree().process_frame
			t += get_process_delta_time()
		if rifas > antes:
			hechas += 1
