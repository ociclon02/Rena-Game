extends Zona
## Prototipo de la zona "Las rifas", en cajas grises. Ver docs/diseno.md, sección 4.1.
##
## Lo común a todas las zonas (Rena, Duna, Oco, salas, clicks, olfato) está en `Zona`.
## Acá sólo va lo propio de las rifas: el contador, la charla con Oco y el final.
## Todos los textos están en `dialogos/rifas.txt`.
## Cada sala (pasillo, aula, biblioteca) es su propio script en esta carpeta.

const SalaPasillo := preload("res://scripts/zonas/rifas/pasillo.gd")
const SalaAula := preload("res://scripts/zonas/rifas/aula.gd")
const SalaBiblioteca := preload("res://scripts/zonas/rifas/biblioteca.gd")

const META := 20

var rifas := 0
var stats := {"atrapada": 0, "shh": 0, "que": 0}
## Rifas vendidas en cada sala. Al guardar sólo cuentan las de las estaciones terminadas: si se
## cierra el juego a mitad del aula, al volver el aula arranca de cero y no se cuentan dos veces.
var ventas := {}



func _init() -> void:
	id_zona = "rifas"
	musica = "rifas"
	con_oco = true


func crear_salas() -> Dictionary:
	return {
		"pasillo": SalaPasillo.new(),
		"aula": SalaAula.new(),
		"biblioteca": SalaBiblioteca.new(),
	}


func sala_inicial() -> String:
	return "pasillo"


func preparar() -> void:
	Dialogo.oco_dijo_que.connect(func() -> void: stats["que"] += 1)
	hud.set_contador(0, META)


# --- Guardado a mitad de zona ---------------------------------------------------

func marcas_de_un_momento() -> Array:
	return super() + ["fin"]


func progreso_extra() -> Dictionary:
	var guardadas := 0
	for sala_id in ventas:
		if flags.get("%s_completa" % ("biblio" if sala_id == "biblioteca" else sala_id), false):
			guardadas += ventas[sala_id]
	return {"rifas": guardadas, "ventas": ventas.duplicate(), "stats": stats.duplicate()}


func restaurar_progreso(extra: Dictionary) -> void:
	rifas = int(extra.get("rifas", 0))
	for k in extra.get("stats", {}):
		stats[k] = int(extra["stats"][k])
	if flags.get("aula_completa", false):
		salas["aula"].restaurar_completa()
		ventas["aula"] = int(extra.get("ventas", {}).get("aula", 0))
	if flags.get("biblio_completa", false):
		salas["biblioteca"].restaurar_completa()
		ventas["biblioteca"] = int(extra.get("ventas", {}).get("biblioteca", 0))
	hud.set_contador(rifas, META)


# --- Acciones de la zona ------------------------------------------------------

func vender(a_quien: Node2D, cuantas := 1) -> void:
	rifas += cuantas
	var sala_id: String = salas.find_key(sala_actual)
	ventas[sala_id] = ventas.get(sala_id, 0) + cuantas
	hud.set_contador(rifas, META)
	Sonido.efecto("venta")
	var arriba: Vector2 = a_quien.position + Vector2(0, -a_quien.tamano.y)
	Efectos.confeti(sala_actual, arriba)
	Efectos.texto_flotante(sala_actual, arriba + Vector2(16, 4), "+%d" % cuantas)
	if a_quien is Personaje:
		a_quien.saltar()
	rena.saltar()


func hablar_con_oco() -> void:
	oco.saltar()
	Efectos.burbuja(oco, Guion.siguiente("rifas/oco_charla"), 2.2, oco.tamano.y)


func comprobar_fin() -> void:
	if flags.get("aula_completa", false) and flags.get("biblio_completa", false) and not flags.get("fin", false):
		flags["fin"] = true
		await cerrar_zona("fin_del_prototipo")


# --- Bot de prueba (sólo con el argumento --bot) --------------------------------

func bot() -> void:
	var pasillo = salas["pasillo"]
	var aula = salas["aula"]
	var biblio = salas["biblioteca"]
	await bot_esperar_libre()
	await bot_foto("01_pasillo")

	var args := OS.get_cmdline_user_args()
	## Con --bot-ayuda: se deja agarrar 2 veces, se equivoca a propósito en la mímica y se queda
	## quieta 20 segundos, para probar "Que lo haga Oco" y la flechita.
	var con_ayuda := "--bot-ayuda" in args
	print("[bot] arranca: rifas=%d marcas=%s" % [rifas, flags.keys()])
	if not flags.get("aula_completa", false):
		click_en(pasillo.puerta_aula.position + Vector2(0, -20))
		await bot_esperar_sala(aula)
		await bot_foto("02_aula")
		for i in aula.alumnos.size():
			var alumno: Personaje = aula.alumnos[i]
			if i == 2 or (con_ayuda and i == 3):
				while aula.estado != SalaAula.MIRANDO:
					await get_tree().process_frame
				click_en(alumno.position + Vector2(0, -8))
				await get_tree().create_timer(0.9).timeout
				await bot_foto("03_atrapada" if i == 2 else "03b_atrapada_otra_vez")
				await bot_esperar_libre()
				if con_ayuda and i == 3:
					await bot_esperar(0.5)
					await bot_foto("a1_boton_que_lo_haga_oco")
					pedir_ayuda()
					while not Dialogo.activo:
						await get_tree().process_frame
					await bot_esperar(1.2)
					await bot_foto("a2_oco_distrae_al_profe")
					await bot_esperar_libre()
			while aula.estado != SalaAula.ESCRIBIENDO or aula.ocupado():
				await get_tree().process_frame
			click_en(alumno.position + Vector2(0, -8))
			await get_tree().create_timer(0.3).timeout
			if i == 0:
				await bot_foto("04_aula_caminando")
			await bot_esperar_quieta()
			await get_tree().create_timer(0.3).timeout
			if i == 0:
				await bot_foto("05_aula_venta")
			print("[bot] aula: rifas=%d estado=%d" % [rifas, aula.estado])
		await bot_esperar_libre()
		await get_tree().create_timer(1.0).timeout
		await bot_esperar_libre()
		await bot_foto("06_aula_fin")
		click_en(Vector2(240, 266))
		await bot_esperar_sala(pasillo)
		await get_tree().create_timer(0.5).timeout
		await bot_esperar_libre()
		if "--bot-cortar" in args:
			# Simula que se cierra el juego de golpe después del aula.
			print("[bot] CORTE: rifas=%d guardado=%s" % [rifas, Estado.progreso_de(id_zona)])
			get_tree().quit()
			return

	if con_ayuda:
		await bot_esperar(SEGUNDOS_PARA_FLECHITA + 1.0)
		await bot_foto("c1_flechita")
		print("[bot] flechita: %s" % (_flechita != null))
		# Mientras dure la mímica, elegir siempre mal, hasta que aparezca "Que lo haga Oco".
		var ya_foto := [false]
		Dialogo.eleccion_automatica = func(opciones: Array) -> int:
			var ayuda := opcion_de_ayuda()
			if ayuda in opciones:
				if not ya_foto[0] and OS.get_environment("RENA_CAPTURAS") != "":
					ya_foto[0] = true
					get_viewport().get_texture().get_image().save_png(OS.get_environment("RENA_CAPTURAS").path_join("b1_opcion_que_lo_haga_oco.png"))
				return opciones.find(ayuda)
			for k in opciones.size():
				if opciones[k] != biblio.gesto_correcto:
					return k
			return 0
	olfatear()
	await get_tree().create_timer(0.6).timeout
	await bot_foto("07_olfato")
	click_en(pasillo.puerta_biblio.position + Vector2(0, -20))
	await bot_esperar_sala(biblio)
	await bot_foto("08_biblio")
	for e in biblio.estudiantes:
		var primera := true
		while not biblio.vendidos.has(e):
			await bot_esperar_libre()
			if biblio.vendidos.has(e):
				break
			click_en(e.position + Vector2(0, -8))
			await get_tree().create_timer(2.2).timeout
			if primera:
				await bot_foto("09_mimica_%s" % e.nombre)
				primera = false
		await bot_esperar_libre()
		print("[bot] biblio: rifas=%d ruido=%d" % [rifas, biblio.ruido])
	await bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await bot_esperar_libre()
	click_en(Vector2(240, 266))
	await bot_esperar_sala(pasillo)
	while not flags.get("fin", false):
		await get_tree().process_frame
	while not Dialogo.activo:
		await get_tree().process_frame
	await bot_esperar(0.5)
	await bot_foto("10_fin_escena")
	while Dialogo.activo or not oco.moviendose:
		await get_tree().process_frame
	await bot_esperar(0.25)
	await bot_foto("11_oco_se_va")
	while not flags.get("carta_abierta", false):
		await get_tree().process_frame
	await bot_esperar(1.3)
	await bot_foto("12_carta")
	print("[bot] FIN rifas=%d stats=%s ayudas_de_oco=%d" % [rifas, stats, Estado.datos.ayudas_de_oco])
	# Sigue solo: la zona vuelve al cuarto, y el bot del cuarto saca la foto de la pared y cierra.
