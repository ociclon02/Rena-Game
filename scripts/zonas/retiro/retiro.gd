extends Zona
## El retiro, en cajas grises. Ficha: docs/zonas/retiro.md.
##
## Lo que pasó: después de la charla, en el desierto, Oco estaba acostado en el pasto con los ojos
## cerrados; Rena lo despertó con una patadita en el brazo, se sentó y charlaron un montón. A la
## noche, la primera charla solos, mano a mano.
##
## El juego: un nivel de sigilo con Duna (sigilo.gd). Hay que cruzar el parque, lleno de gente del GM
## durmiendo en el pasto y con Tincho dando vueltas, sin despertar a nadie y sin que nadie la vea, hasta
## encontrar a Oco (galeria.gd → parque.gd → arboleda.gd). Después, la patadita (patadita.gd), la charla
## de la tarde con "Rezar", y la noche con las constelaciones (noche.gd).
## Textos en `dialogos/retiro.txt`.

const SalaGaleria := preload("res://scripts/zonas/retiro/galeria.gd")
const SalaParque := preload("res://scripts/zonas/retiro/parque.gd")
const SalaArboleda := preload("res://scripts/zonas/retiro/arboleda.gd")
const SalaNoche := preload("res://scripts/zonas/retiro/noche.gd")
const VELOCIDAD_DUNA := 68.0             ## en puntitas de pata

var stats := {"descubierta": 0, "despertados": 0}
var fantasma := false                    ## sólo el bot de prueba: nadie ve ni oye a Duna
var _sala_guardada := ""


func _init() -> void:
	id_zona = "retiro"
	musica = "cuarto"
	controla_a_duna = true


func crear_salas() -> Dictionary:
	return {
		"galeria": SalaGaleria.new(),
		"parque": SalaParque.new(),
		"arboleda": SalaArboleda.new(),
		"noche": SalaNoche.new(),
	}


func sala_inicial() -> String:
	return _sala_guardada if _sala_guardada in salas else "galeria"


func preparar() -> void:
	duna.velocidad = VELOCIDAD_DUNA
	Sonido.atenuar_musica(true)     # es un desierto: la música, bajita


func progreso_extra() -> Dictionary:
	var donde := "galeria"
	if sala_actual != null:
		donde = salas.find_key(sala_actual)
	if flags.get("encontrado", false):
		donde = "noche"
	return {"sala": donde, "stats": stats.duplicate()}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))
	for k in extra.get("stats", {}):
		stats[k] = int(extra["stats"][k])


func cerrar_zona(escena := "cierre") -> void:
	Sonido.atenuar_musica(false)
	flags["descubierta"] = stats["descubierta"]
	await super(escena)


# --- Bot de prueba ------------------------------------------------------------------
#
# Prueba que descubran a Duna (un ladrido al lado de alguien que duerme, y meterse en el cono de
# Tincho dos veces), "Que lo haga Oco", y después cruza todo en modo fantasma (nadie la ve ni la
# oye) para llegar al final: la patadita, la tarde y las estrellas.

func bot() -> void:
	await bot_esperar_libre()
	if "--bot-sigilo" in OS.get_cmdline_user_args():
		await _bot_sigilo_de_verdad()
		return
	if "--bot-final" in OS.get_cmdline_user_args():
		# Directo al final (para las capturas de la patadita, la tarde y las estrellas).
		fantasma = true
		await _bot_ir(Vector2(470, 150))
		await bot_esperar_sala(salas["parque"])
		await _bot_ir(Vector2(470, 230))
		await bot_esperar_sala(salas["arboleda"])
		await _bot_ir(salas["arboleda"].oco_pasado.position + Vector2(-14, 6))
		await bot_esperar_sala(salas["noche"])
		await salas["noche"].bot_unir_todo()
		return
	var galeria = salas["galeria"]
	await bot_foto("r01_galeria")
	# Un ladrido al lado de alguien que duerme: lo despierta.
	await _bot_ir(galeria.durmientes[0].position + Vector2(-16, 10))
	ladrar()
	await bot_esperar(0.5)
	await bot_foto("r02_despierta")
	while galeria._descubriendo:
		await get_tree().process_frame
	print("[bot] retiro: descubierta=%d (ladrido)" % stats["descubierta"])
	fantasma = true
	await _bot_ir(Vector2(470, 150))
	await bot_esperar_sala(salas["parque"])
	fantasma = false
	var parque = salas["parque"]
	await bot_esperar(0.5)
	await bot_foto("r03_parque")
	# Meterse en el cono de Tincho, dos veces.
	for vez in 2:
		var t := 0.0
		while is_inside_tree() and not parque._descubriendo and t < 15.0:
			var tincho: Personaje = parque.tincho
			duna.ir_a(tincho.position + tincho.get_meta("mirar") * 40.0)
			await get_tree().process_frame
			t += get_process_delta_time()
		await bot_foto("r04_tincho_la_ve" if vez == 0 else "r04b_otra_vez")
		while parque._descubriendo:
			await get_tree().process_frame
		print("[bot] retiro: descubierta=%d (Tincho)" % stats["descubierta"])
	await bot_esperar(0.3)
	print("[bot] retiro: puede ayudar=%s" % puede_ayudar(parque.desafio()))
	pedir_ayuda()
	await bot_esperar_libre()
	await bot_foto("r05_oco_ronca")
	fantasma = true
	await _bot_ir(Vector2(470, 240))
	await bot_esperar_sala(salas["arboleda"])
	await bot_esperar(0.5)
	await bot_foto("r06_arboleda")
	var arboleda = salas["arboleda"]
	await _bot_ir(arboleda.oco_pasado.position + Vector2(-14, 6))
	while not flags.get("encontrado", false):
		await get_tree().process_frame
	await bot_esperar_sala(salas["noche"])
	await salas["noche"].bot_unir_todo()
	print("[bot] retiro: estrellas=%s stats=%s" % [salas["noche"].completas, stats])


func _bot_ir(destino: Vector2) -> void:
	duna.ir_a(destino)
	var t := 0.0
	while is_inside_tree() and duna.moviendose and t < 10.0:
		await get_tree().process_frame
		t += get_process_delta_time()


## Con `--bot-sigilo`: cruza todo de verdad (sin modo fantasma): antes de cada tramo espera a que
## nadie esté mirando ni el punto de llegada ni el camino. Prueba que se puede. Con `--bot-torpe`
## no espera a nadie (para ver que así, no).
func _bot_sigilo_de_verdad() -> void:
	if "--bot-recto" in OS.get_cmdline_user_args():
		# Derecho a la salida, sin esconderse: tiene que fallar.
		for id in ["galeria", "parque", "arboleda"]:
			var sala = salas[id]
			await bot_esperar_sala(sala)
			var destino: Vector2 = sala.oco_pasado.position if id == "arboleda" else sala.salida.get_center() + Vector2(8, 0)
			var antes: int = stats["descubierta"]
			await _bot_ir(destino)
			while sala._descubriendo:
				await get_tree().process_frame
			print("[bot] recto por %s: %s (sueño: %s)" % [id, "me vieron" if stats["descubierta"] > antes else "pasé",
					sala.durmientes.map(func(d): return int(d.get_meta("sueño")))])
			if stats["descubierta"] > antes:
				fantasma = true
				await _bot_ir(destino)
				fantasma = false
		get_tree().quit()
		return
	await _bot_cruzar(salas["galeria"], [Vector2(90, 206), Vector2(170, 206), Vector2(280, 210),
			Vector2(360, 186), Vector2(472, 186)])
	await bot_esperar_sala(salas["parque"])
	print("[bot] sigilo: galería cruzada, descubierta=%d" % stats["descubierta"])
	await _bot_cruzar(salas["parque"], [Vector2(70, 240), Vector2(252, 240), Vector2(370, 186),
			Vector2(440, 208), Vector2(472, 208)])
	await bot_esperar_sala(salas["arboleda"])
	print("[bot] sigilo: parque cruzado, descubierta=%d" % stats["descubierta"])
	var arboleda = salas["arboleda"]
	await _bot_cruzar(arboleda, [Vector2(60, 210), Vector2(120, 212), Vector2(140, 190), Vector2(196, 186),
			Vector2(276, 210), Vector2(340, 224), Vector2(400, 222), Vector2(428, 200),
			arboleda.oco_pasado.position + Vector2(-14, 4)])
	await bot_esperar(1.0)
	print("[bot] sigilo: Oco %s, descubierta=%d despertados=%d" % ["encontrado" if arboleda.terminada else "NO",
			stats["descubierta"], stats["despertados"]])
	get_tree().quit()


## Va por `puntos`. Si la descubren, vuelve a empezar desde el primero (hasta 4 veces).
func _bot_cruzar(sala, puntos: Array) -> void:
	var torpe := "--bot-torpe" in OS.get_cmdline_user_args()
	for intento in 4:
		var descubierta: int = stats["descubierta"]
		for p in puntos:
			var t := 0.0
			while not torpe and t < 30.0 and is_inside_tree() and not _seguro(sala, Vector2.ZERO, p):
				await get_tree().process_frame
				t += get_process_delta_time()
			await _bot_ir(p)
			while sala._descubriendo:
				await get_tree().process_frame
			if stats["descubierta"] > descubierta or sala_actual != sala:
				break
		if stats["descubierta"] == descubierta or sala_actual != sala:
			return
		print("[bot] sigilo: me vieron en %s, vuelvo a probar" % sala.name)


## true si el vigía `v`, mirando para `dir`, vería algún punto del camino de `desde` a `llegada`.
func _veria(sala, v: Personaje, dir: Vector2, desde: Vector2, llegada: Vector2) -> bool:
	var ahora: Vector2 = v.get_meta("mirar")
	v.set_meta("mirar", dir.normalized())
	var ve := false
	for k in 6:
		if sala.ve_el_punto(v, desde.lerp(llegada, k / 5.0)):
			ve = true
	v.set_meta("mirar", ahora)
	return ve


func _seguro(sala, medio: Vector2, llegada: Vector2) -> bool:
	var desde := duna.position
	for v in sala.vigias:
		# Dónde va a estar en un ratito, si está caminando.
		var luego: Vector2 = v.position
		if v.moviendose:
			luego += (v.objetivo - v.position).limit_length(v.velocidad * 1.5)
		# Los que miran quietos se dan vuelta cada tanto: no se sale si para donde está girando la
		# vería, ni si para el otro lado la vería y falta poco para el próximo giro.
		if v.get_meta("tipo") == "quieto":
			var dirs: Array = v.get_meta("puntos")
			var i: int = v.get_meta("i")
			if _veria(sala, v, dirs[i], desde, llegada):
				return false
			if v.get_meta("t") < 2.2 and _veria(sala, v, dirs[(i + 1) % dirs.size()], desde, llegada):
				return false
		for k in 6:
			var p := desde.lerp(llegada, k / 5.0)
			if v.position.distance_to(p) < 30.0 or luego.distance_to(p) < 30.0:
				return false
			if sala.ve_el_punto(v, p):
				return false
	return true
