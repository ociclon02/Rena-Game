extends Sala
## La biblioteca: hay que vender con mímica, sin hacer ruido.
## Los gestos equivocados dan las mejores reacciones (y hacen ruido).
## Duna, de a ratos, se pone a contener un ladrido: hay que acariciarla a tiempo.
## Si el ruido llega al máximo, la bibliotecaria hace "Shhh"… y termina comprando una rifa.

const RUIDO_MAX := 100.0
const RUIDO_GESTO := 22.0
const RUIDO_LADRIDO := 35.0

## Tres pasos para explicar "yo vendo rifas". En cada paso hay un gesto que funciona
## y dos que no; cada estudiante malinterpreta los equivocados a su manera.
const PASOS := [
	{
		"correcto": "Señalarte a vos misma",
		"reaccion": "(¿Vos…?)",
		"otros": {
			"Imitar una gallina": ["(¿Vendés huevos?)", "(¿Perdiste una gallina?)", "(¿Es un TikTok?)"],
			"Hacer un corazón con los brazos": ["(¿Te gusto? Tengo novia, perdón.)", "(¿Me estás declarando tu amor en silencio?)", "(Qué tierna. No entiendo nada.)"],
		},
	},
	{
		"correcto": "Frotar los dedos: plata",
		"reaccion": "(…¿vendés algo?)",
		"otros": {
			"Bailar": ["(¿Hay fiesta? ¿Dónde?)", "(¿Es el cumple de alguien?)", "(…Ok. ¿Y yo qué hago?)"],
			"Nadar en el aire": ["(¿Natación? ¿Es un deporte de la facu?)", "(¿Te estás ahogando?)", "(¿Te vas a Mar del Plata?)"],
		},
	},
	{
		"correcto": "Cortar un papelito imaginario",
		"reaccion": "(¡Ahh, una rifa! Dale, te compro.)",
		"otros": {
			"Hacer el robot": ["(¿Vendés robots?)", "(¿Sos de Electrónica?)", "(Bip bop.)"],
			"Hacer un volcán en erupción": ["(¿Geología? ¿Te equivocaste de facultad?)", "(¡¿Qué pasó?!)", "(Fuaaa.)"],
		},
	},
]
const NOMBRES := ["Mati", "Flor", "Juanchi"]
const FRASES_SHHH := [
	"Última advertencia. Bueno, anteúltima.",
	"Voy a llamar a seguridad. Mentira, pero mire cómo la miro.",
	"Ya ni me sorprende. Siga.",
]
const DORMIDO := ["Zzz…", "Zzz… integrales… zzz…", "(Mejor no lo despiertes.)"]

var bibliotecaria: Personaje
var estudiantes: Array = []
var vendidos := {}
var ruido := 0.0
var biblio_compro := false
var terminado := false

var _en_mimica := false
var _en_shh := false
var _explico := false
var _gallina := false
var _i_dormido := 0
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
	var salir := bloque(Vector2(240, 270), Vector2(70, 10), Color(0.5, 0.38, 0.3), "SALIR", "Volver al pasillo", _salir)
	salir.punto_llegada_relativo = Vector2(0, -16)


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(240, 246)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = Vector2(222, 252)
	zona.duna.seguir_a = zona.rena
	_t_duna = 8.0
	_nivel_duna = 0


func al_salir() -> void:
	Efectos.liberar(_burbuja_duna)
	_nivel_duna = 0


func texto_objetivo() -> String:
	if terminado:
		return "¡Listo! Volvé al pasillo."
	return "Vendé con mímica, sin hacer ruido. Si Duna se pone nerviosa, acariciala."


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
	Efectos.burbuja(zona.duna, "¡GUAU!", 1.2, zona.duna.tamano.y)
	Efectos.temblor(zona, 5.0, 0.35)
	if _sumar_ruido(RUIDO_LADRIDO):
		_shh()


## La llama la zona cuando Rena acaricia a Duna.
func duna_acariciada() -> void:
	if _nivel_duna > 0:
		Efectos.liberar(_burbuja_duna)
		_nivel_duna = 0
		_t_duna = randf_range(10.0, 15.0)
		Efectos.texto_flotante(self, zona.duna.position + Vector2(0, -14), "calma", Color(0.6, 0.9, 1.0))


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
	Efectos.burbuja(bibliotecaria, "SHHHHHHHH", 1.5, bibliotecaria.tamano.y)
	bibliotecaria.saltar()
	Efectos.temblor(zona, 3.0, 0.25)
	await get_tree().create_timer(0.7).timeout
	if not biblio_compro:
		await Dialogo.decir("Bibliotecaria", "Señorita. Esto es una biblioteca.")
		await Dialogo.decir("Bibliotecaria", "¿Qué está vendiendo? ¿Rifas?")
		await Dialogo.decir("Bibliotecaria", "Deme una y le doy cinco minutos más. Ni uno más.")
		biblio_compro = true
		zona.vender(bibliotecaria)
	else:
		await Dialogo.decir("Bibliotecaria", FRASES_SHHH[mini(zona.stats["shh"] - 2, FRASES_SHHH.size() - 1)])
	ruido = 0.0
	queue_redraw()
	_en_shh = false


# --- Mímica -------------------------------------------------------------------

func _mimica(indice: int) -> void:
	var e: Personaje = estudiantes[indice]
	if vendidos.has(e):
		Efectos.burbuja(e, "(Ya tengo mi rifa. Shhh.)", 1.5, e.tamano.y)
		return
	if _en_mimica or _en_shh:
		return
	_en_mimica = true
	Efectos.liberar(_burbuja_duna)
	_nivel_duna = 0
	if not _explico:
		_explico = true
		await Dialogo.decir("", "Acá no se puede hablar. Tenés que explicarle a %s, con gestos, que vendés rifas." % e.nombre)
	for paso in PASOS:
		var opciones: Array = [paso["correcto"]] + paso["otros"].keys()
		opciones.shuffle()
		while true:
			var i := await Dialogo.elegir(opciones, "", "¿Qué gesto le hacés a %s?" % e.nombre)
			var gesto: String = opciones[i]
			zona.rena.saltar()
			if gesto == paso["correcto"]:
				await Dialogo.decir(e.nombre, paso["reaccion"])
				break
			if gesto == "Imitar una gallina":
				_gallina = true
			e.saltar()
			await Dialogo.decir(e.nombre, paso["otros"][gesto][indice % 3])
			opciones.remove_at(i)
			if _sumar_ruido(RUIDO_GESTO):
				await _shh()
	vendidos[e] = true
	zona.vender(e)
	var rifa := Bloque.new()
	rifa.tamano = Vector2(7, 4)
	rifa.color = Color(1.0, 0.85, 0.3)
	rifa.position = Vector2(8, -e.tamano.y + 2)
	e.add_child(rifa)
	_t_duna = randf_range(6.0, 10.0)
	_en_mimica = false
	if vendidos.size() == estudiantes.size():
		await _final()


func _final() -> void:
	terminado = true
	Efectos.liberar(_burbuja_duna)
	await get_tree().create_timer(0.8).timeout
	if not biblio_compro:
		await Dialogo.decir("Bibliotecaria", "Señorita.")
		if _gallina:
			await Dialogo.decir("Bibliotecaria", "Vi todo. Muy buena la gallina.")
		else:
			await Dialogo.decir("Bibliotecaria", "Vi todo. Muy expresiva usted.")
		await Dialogo.decir("Bibliotecaria", "Deme una. Y váyase antes de que cambie de opinión.")
		biblio_compro = true
		zona.vender(bibliotecaria)
	else:
		await Dialogo.decir("Bibliotecaria", "¿Ya está? Gracias a Dios. Chau.")
	zona.flags["biblio_completa"] = true
	zona.hud.set_objetivo(texto_objetivo())


func _dormido() -> void:
	var quien = clickeable_en(zona.rena.position + Vector2(0, -30))
	for c in clickeables:
		if c is Personaje and c.nombre == "Alguien durmiendo":
			quien = c
	Efectos.burbuja(quien, DORMIDO[_i_dormido % DORMIDO.size()], 1.6, 20.0)
	_i_dormido += 1


func _salir() -> void:
	zona.cambiar_sala("pasillo", "biblioteca")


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
