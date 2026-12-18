extends Sala
## La biblioteca: hay que vender con mímica, sin hacer ruido.
## Los gestos equivocados dan las mejores reacciones (y hacen ruido).
## Duna, de a ratos, se pone a contener un ladrido: hay que acariciarla a tiempo.
## Si el ruido llega al máximo, la bibliotecaria hace "Shhh"… y termina comprando una rifa.

const RUIDO_MAX := 100.0
const RUIDO_GESTO := 22.0
const RUIDO_LADRIDO := 35.0

## Los gestos de la mímica y las reacciones están en `dialogos/rifas.txt` (mimica_paso_1, 2, 3…).
const NOMBRES := ["Mati", "Flor", "Juanchi"]

var bibliotecaria: Personaje
var estudiantes: Array = []
var vendidos := {}
var ruido := 0.0
var biblio_compro := false
var terminado := false
var gesto_correcto := ""            ## el del paso actual de la mímica (lo usa el bot de prueba)

var _en_mimica := false
var _en_shh := false
var _explico := false
var _gallina := false
var _t_duna := 8.0
var _nivel_duna := 0
var _t_nivel := 0.0
var _burbuja_duna: Node2D


func construir() -> void:
	limites = Rect2(30, 100, 420, 155)
	bibliotecaria = personaje(Vector2(410, 112), Vector2(13, 22), Color(0.6, 0.42, 0.7), "Bibliotecaria")
	bibliotecaria.mirando = -1.0
	bloque(Vector2(410, 124), Vector2(46, 14), Color(0.5, 0.35, 0.25))
	bloque(Vector2(155, 164), Vector2(120, 14), Color(0.55, 0.4, 0.28))
	bloque(Vector2(300, 210), Vector2(120, 14), Color(0.55, 0.4, 0.28))
	var posiciones := [Vector2(120, 156), Vector2(190, 156), Vector2(270, 202)]
	var colores := [Color(0.85, 0.55, 0.4), Color(0.95, 0.75, 0.4), Color(0.45, 0.65, 0.85)]
	for i in posiciones.size():
		var e := personaje(posiciones[i], Vector2(12, 20), colores[i], NOMBRES[i], _mimica.bind(i))
		e.punto_llegada_relativo = Vector2(0, 22)
		estudiantes.append(e)
	var dormido := personaje(Vector2(335, 202), Vector2(12, 20), Color(0.6, 0.6, 0.65), "Alguien durmiendo", _dormido)
	dormido.de_espaldas = true
	dormido.punto_llegada_relativo = Vector2(0, 22)
	var salir := bloque(Vector2(240, 270), Vector2(70, 10), Color(0.5, 0.38, 0.3), "SALIR", "Volver al patio", _salir)
	salir.punto_llegada_relativo = Vector2(0, -16)
	marcas = {"puerta": Vector2(240, 250)}


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(240, 246)


func al_entrar(_desde: String) -> void:
	Sonido.atenuar_musica(true)   # en la biblioteca, silencio
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = Vector2(222, 252)
	zona.duna.seguir_a = zona.rena
	_t_duna = 8.0
	_nivel_duna = 0


func al_salir() -> void:
	Sonido.atenuar_musica(false)
	Efectos.liberar(_burbuja_duna)
	_nivel_duna = 0


func texto_objetivo() -> String:
	if terminado:
		return Guion.texto("rifas/textos", "objetivo_biblio_listo")
	return Guion.texto("rifas/textos", "objetivo_biblio")


func objetivo_olfato() -> Variant:
	var rena: Personaje = zona.rena
	var mejor = null
	for e in estudiantes:
		if vendidos.has(e):
			continue
		var p: Vector2 = e.punto_llegada()
		if mejor == null or rena.position.distance_to(p) < rena.position.distance_to(mejor):
			mejor = p
	if mejor == null:
		return Vector2(240, 254)
	return mejor


# --- Duna conteniendo un ladrido ----------------------------------------------

func _process(delta: float) -> void:
	if terminado or _en_mimica or _en_shh or Dialogo.activo or zona.bloqueado:
		return
	if _nivel_duna == 0:
		_t_duna -= delta
		if _t_duna <= 0.0:
			_nivel_duna = 1
			_t_nivel = 1.5
			_mostrar_nervios()
	else:
		_t_nivel -= delta
		if _t_nivel <= 0.0:
			_nivel_duna += 1
			_t_nivel = 1.5
			if _nivel_duna >= 4:
				_ladrido()
			else:
				_mostrar_nervios()


func _mostrar_nervios() -> void:
	Efectos.liberar(_burbuja_duna)
	_burbuja_duna = Efectos.burbuja(zona.duna, "!".repeat(_nivel_duna), 0.0, zona.duna.tamano.y)
	zona.duna.saltar()


func _ladrido() -> void:
	Efectos.liberar(_burbuja_duna)
	_nivel_duna = 0
	_t_duna = randf_range(10.0, 15.0)
	Sonido.efecto("guau")
	Efectos.burbuja(zona.duna, Guion.texto("rifas/textos", "duna_ladra"), 1.2, zona.duna.tamano.y)
	Efectos.temblor(zona, 5.0, 0.35)
	if _sumar_ruido(RUIDO_LADRIDO):
		_shh()


## Rena hizo ladrar a Duna (Q). En una biblioteca. Bueno.
func duna_ladro() -> void:
	if terminado or _en_mimica or _en_shh:
		return
	Efectos.temblor(zona, 4.0, 0.3)
	if _sumar_ruido(RUIDO_LADRIDO):
		_shh()


## La llama la zona cuando Rena acaricia a Duna.
func duna_acariciada() -> void:
	if _nivel_duna > 0:
		Efectos.liberar(_burbuja_duna)
		_nivel_duna = 0
		_t_duna = randf_range(10.0, 15.0)
		Efectos.texto_flotante(self, zona.duna.position + Vector2(0, -14), Guion.texto("rifas/textos", "duna_calma"), Color(0.6, 0.9, 1.0))


# --- Ruido y bibliotecaria ----------------------------------------------------

## Suma ruido y devuelve true si llegó al máximo.
func _sumar_ruido(cantidad: float) -> bool:
	ruido = minf(RUIDO_MAX, ruido + cantidad)
	queue_redraw()
	return ruido >= RUIDO_MAX


func _shh() -> void:
	if _en_shh:
		return
	_en_shh = true
	zona.stats["shh"] += 1
	Sonido.efecto("shh")
	Efectos.burbuja(bibliotecaria, Guion.texto("rifas/textos", "shh_globito"), 1.5, bibliotecaria.tamano.y)
	bibliotecaria.saltar()
	Efectos.temblor(zona, 3.0, 0.25)
	await get_tree().create_timer(0.7).timeout
	if not biblio_compro:
		await Guion.correr("rifas/shh", self)
		biblio_compro = true
		zona.vender(bibliotecaria)
	else:
		await Guion.correr("rifas/shh_otra_vez", self)
	ruido = 0.0
	queue_redraw()
	_en_shh = false


# --- Mímica -------------------------------------------------------------------

func _mimica(indice: int) -> void:
	var e: Personaje = estudiantes[indice]
	if vendidos.has(e):
		Efectos.burbuja(e, Guion.texto("rifas/textos", "estudiante_ya_compro"), 1.5, e.tamano.y)
		return
	if _en_mimica or _en_shh:
		return
	_en_mimica = true
	Efectos.liberar(_burbuja_duna)
	_nivel_duna = 0
	if not _explico:
		_explico = true
		await Guion.correr("rifas/mimica_explicacion", self, {"nombre": e.nombre})
	var desafio := "mimica_" + e.nombre
	var lo_hizo_oco := false
	for paso in _pasos_mimica():
		var otros: Array = paso["otros"].keys()
		otros.shuffle()
		var opciones: Array = [paso["correcto"]] + otros.slice(0, 2)
		opciones.shuffle()
		gesto_correcto = paso["correcto"]
		while true:
			# A los 2 gestos equivocados con el mismo estudiante, aparece "Que lo haga Oco".
			var mostrar := opciones.duplicate()
			var ayuda: String = zona.opcion_de_ayuda()
			if zona.puede_ayudar(desafio):
				mostrar.append(ayuda)
			var i := await Dialogo.elegir(mostrar, "", Guion.texto("rifas/textos", "mimica_pregunta", {"nombre": e.nombre}))
			var gesto: String = mostrar[i]
			if gesto == ayuda and zona.puede_ayudar(desafio):
				await zona.pedir_ayuda(desafio)
				lo_hizo_oco = true
				break
			zona.rena.saltar()
			if gesto == paso["correcto"]:
				var bien: Array = paso["reaccion"]
				await Dialogo.decir(e.nombre, bien[indice % bien.size()])
				break
			if "gallina" in gesto.to_lower():
				_gallina = true
			e.saltar()
			var reacciones: Array = paso["otros"][gesto]
			await Dialogo.decir(e.nombre, reacciones[indice % reacciones.size()])
			opciones.erase(gesto)
			zona.registrar_fallo(desafio, false)
			if _sumar_ruido(RUIDO_GESTO):
				await _shh()
		if lo_hizo_oco:
			break
	zona.desafio_superado(desafio)
	vendidos[e] = true
	zona.vender(e)
	_mostrar_rifa(e)
	_t_duna = randf_range(6.0, 10.0)
	_en_mimica = false
	if vendidos.size() == estudiantes.size():
		await _final()


## "Que lo haga Oco": Oco entra (aunque juró no entrar nunca) y hace una mímica desastrosa.
## El desafío es "mimica_<nombre del estudiante>".
func ayuda_de_oco(desafio: String) -> void:
	await Guion.correr("rifas/oco_ayuda_mimica", self, {"nombre": desafio.trim_prefix("mimica_")})
	# Oco vuelve a esperar al patio.
	zona.mover_a_sala(zona.oco, zona.salas["patio"])
	zona.oco.position = Vector2(206, 116)
	zona.oco.visible = true


## Arma los pasos de la mímica desde las listas `mimica_paso_N` del archivo de diálogos.
## Cada paso: {"correcto": gesto, "reaccion": [reacciones], "otros": {gesto: [reacciones]}}.
func _pasos_mimica() -> Array:
	var pasos := []
	var k := 1
	while Guion.existe("rifas/mimica_paso_%d" % k):
		var paso := {"correcto": "", "reaccion": "", "otros": {}}
		for linea in Guion.lista("rifas/mimica_paso_%d" % k):
			var partes := []
			for parte in linea.split("|"):
				partes.append(parte.strip_edges())
			var reacciones: Array = partes.slice(1) if partes.size() > 1 else ["…"]
			if paso["correcto"] == "":
				paso["correcto"] = partes[0]
				paso["reaccion"] = reacciones
			else:
				paso["otros"][partes[0]] = reacciones
		pasos.append(paso)
		k += 1
	return pasos


func _final() -> void:
	terminado = true
	Efectos.liberar(_burbuja_duna)
	await get_tree().create_timer(0.8).timeout
	if not biblio_compro:
		await Guion.correr("rifas/biblio_final", self, {"gallina": _gallina})
		biblio_compro = true
		zona.vender(bibliotecaria)
	else:
		await Guion.correr("rifas/biblio_final_ya_compro", self)
	zona.flags["biblioteca_completa"] = true
	zona.guardar_progreso()
	zona.hud.set_objetivo(texto_objetivo())


func _dormido() -> void:
	var quien = clickeable_en(zona.rena.position + Vector2(0, -30))
	for c in clickeables:
		if c is Personaje and c.nombre == "Alguien durmiendo":
			quien = c
	Efectos.burbuja(quien, Guion.siguiente("rifas/dormido"), 1.6, 20.0)


## Un papelito amarillo en la mano: ya compró.
func _mostrar_rifa(quien: Personaje) -> void:
	var rifa := Bloque.new()
	rifa.tamano = Vector2(7, 4)
	rifa.color = Color(1.0, 0.85, 0.3)
	rifa.position = Vector2(8, -quien.tamano.y + 2)
	quien.add_child(rifa)


## Para retomar una partida: la biblioteca ya se terminó antes de cerrar el juego.
func restaurar_completa() -> void:
	terminado = true
	biblio_compro = true
	for e in estudiantes:
		vendidos[e] = true
		_mostrar_rifa(e)
	_mostrar_rifa(bibliotecaria)


func _salir() -> void:
	zona.cambiar_sala("patio", "biblioteca")


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 100), Color(0.78, 0.74, 0.68))         # pared
	draw_rect(Rect2(0, 100, 480, 170), Color(0.55, 0.62, 0.55))       # alfombra
	# Estantes con libros (siempre iguales gracias a la semilla)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for x in range(16, 460, 64):
		draw_rect(Rect2(x, 40, 56, 56), Color(0.45, 0.3, 0.2))
		for fila in 3:
			var bx := x + 3.0
			while bx < x + 52:
				var ancho := rng.randf_range(3, 6)
				var alto := rng.randf_range(11, 15)
				var c := Color.from_hsv(rng.randf(), 0.45, 0.75)
				draw_rect(Rect2(bx, 40 + fila * 18 + (17 - alto), ancho, alto), c)
				bx += ancho + 1
	# Barra de ruido
	var barra := Rect2(196, 30, 110, 8)
	draw_string(ThemeDB.fallback_font, Vector2(160, 37), "RUIDO", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.35, 0.2, 0.2))
	draw_rect(barra, Color(1, 1, 1, 0.85))
	var lleno := ruido / RUIDO_MAX
	draw_rect(Rect2(barra.position, Vector2(barra.size.x * lleno, barra.size.y)), Color(0.9, 0.55 - lleno * 0.35, 0.3))
	draw_rect(barra, Color(0.35, 0.2, 0.2), false, 1.0)
