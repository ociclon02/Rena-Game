extends Sala
## El pasillo de la facultad: el "hub" de la zona de las rifas.
## Oco y Duna siguen a Rena. Desde acá se entra al aula y a la biblioteca.

var puerta_aula: Bloque
var puerta_biblio: Bloque
var _i_ya_compro := 0
var _i_buffet := 0
var _i_cartelera := 0

const YA_COMPRO := [
	"Ya compré.",
	"Ya compré ayer.",
	"Le compré a tu primo.",
	"Compré dos. En otra vida.",
	"¿Rifas? Soy alérgico.",
	"Ya compré. Creo. Seguro que sí.",
]
const BUFFET := [
	"El buffet abre en la próxima versión del prototipo.",
	"Ahí adentro va la cadena de trueques. Todavía no la programaron.",
	"Huele a medialunas. Medialunas imaginarias.",
]
const CARTELERA := [
	"\"Se busca compañero de TP. Requisitos: existir.\"",
	"\"Clases de apoyo de Análisis II. Aprobá o te devolvemos la angustia.\"",
	"\"Perdí mi calculadora. Si la encontrás, quedátela, igual no me sirvió.\"",
]


func construir() -> void:
	limites = Rect2(20, 100, 440, 150)
	puerta_aula = bloque(Vector2(100, 92), Vector2(46, 62), Color(0.55, 0.4, 0.3), "AULA 12", "Aula 12", _entrar_aula)
	puerta_biblio = bloque(Vector2(240, 92), Vector2(46, 62), Color(0.42, 0.52, 0.38), "BIBLIO", "Biblioteca", _entrar_biblio)
	bloque(Vector2(380, 92), Vector2(46, 62), Color(0.62, 0.62, 0.62), "BUFFET", "Buffet (cerrado)", _buffet)
	var cartelera := bloque(Vector2(170, 66), Vector2(40, 26), Color(0.86, 0.74, 0.5), "", "Cartelera", _cartelera)
	cartelera.punto_llegada_relativo = Vector2(0, 38)
	var bebedero := bloque(Vector2(312, 98), Vector2(12, 16), Color(0.7, 0.8, 0.86), "", "Bebedero", _bebedero)
	bebedero.punto_llegada_relativo = Vector2(-14, 8)
	var ya_compro := personaje(Vector2(440, 170), Vector2(12, 22), Color(0.55, 0.72, 0.5), "El que ya compró", _ya_compro)
	ya_compro.punto_llegada_relativo = Vector2(-18, 2)
	ya_compro.mirando = -1.0


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 92), Color(0.82, 0.83, 0.88))          # pared
	draw_rect(Rect2(0, 86, 480, 6), Color(0.62, 0.62, 0.7))           # zócalo
	draw_rect(Rect2(0, 92, 480, 178), Color(0.88, 0.85, 0.78))        # piso
	for x in range(0, 481, 32):
		draw_line(Vector2(x, 92), Vector2(x, 270), Color(0, 0, 0, 0.05))
	for y in range(92, 271, 32):
		draw_line(Vector2(0, y), Vector2(480, y), Color(0, 0, 0, 0.05))
	for x in [30, 440]:
		draw_rect(Rect2(x - 14, 34, 28, 30), Color(0.7, 0.86, 0.96))   # ventanas
		draw_rect(Rect2(x - 14, 34, 28, 30), Color(0.5, 0.55, 0.65), false, 1.0)


func punto_entrada(desde: String) -> Vector2:
	match desde:
		"aula":
			return Vector2(100, 112)
		"biblioteca":
			return Vector2(240, 112)
	return Vector2(240, 190)


func al_entrar(desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.mover_a_sala(zona.oco, self)
	if desde == "inicio":
		zona.duna.position = Vector2(216, 200)
		zona.oco.position = Vector2(268, 196)
	elif desde == "biblioteca":
		zona.duna.position = zona.rena.position + Vector2(-14, 8)
	zona.duna.seguir_a = zona.rena
	zona.oco.seguir_a = zona.duna


func despues_de_entrar(desde: String) -> void:
	match desde:
		"inicio":
			await _intro()
		"aula":
			if zona.flags.get("aula_completa", false) and not zona.flags.get("reaccion_aula", false):
				zona.flags["reaccion_aula"] = true
				var veces: int = zona.stats["atrapada"]
				if veces == 0:
					await Dialogo.decir("Oco", "¿¡Ni una vez te vio!? ¿Y encima le vendiste al profe?")
				else:
					await Dialogo.decir("Oco", "Te vi por la ventana. Te agarró %d %s." % [veces, "vez" if veces == 1 else "veces"])
					await Dialogo.decir("Oco", "Y aun así le vendiste. Sos una genia.")
		"biblioteca":
			if zona.flags.get("biblio_completa", false) and not zona.flags.get("reaccion_biblio", false):
				zona.flags["reaccion_biblio"] = true
				await Dialogo.decir("Oco", "¿Cómo hiciste para vender ahí adentro?")
				await Dialogo.decir("Oco", "No, mejor no me cuentes.")
	hud_objetivo()
	zona.comprobar_fin()


func hud_objetivo() -> void:
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if zona.flags.get("aula_completa", false) and zona.flags.get("biblio_completa", false):
		return "¡Listo!"
	return "Vendé rifas: probá en el Aula 12 o en la Biblioteca"


func objetivo_olfato() -> Variant:
	if not zona.flags.get("aula_completa", false):
		return puerta_aula.punto_llegada()
	if not zona.flags.get("biblio_completa", false):
		return puerta_biblio.punto_llegada()
	return zona.oco.position


# --- Escenas ------------------------------------------------------------------

func _intro() -> void:
	await Dialogo.decir("Oco", "¡Ey! ¡Vos! Sí, vos.")
	await Dialogo.decir("Oco", "¿Me ayudás a vender rifas? Son para la misión a Chaco.")
	await Dialogo.decir("Oco", "Tengo que vender veinte. Hoy. Sí o sí.")
	var i := await Dialogo.elegir(["¿Por qué hoy?", "¿Veinte? ¿Estás loco?", "Dale, te ayudo."])
	match i:
		0:
			await Dialogo.decir("Oco", "Porque… eh… porque sí. Cosas mías.")
			Efectos.burbuja(zona.duna, "?", 1.2, zona.duna.tamano.y)
		1:
			await Dialogo.decir("Oco", "Un poco. Pero es por una buena causa. Bah, por dos buenas causas.")
		2:
			await Dialogo.decir("Oco", "¡Gracias! Sabía que tenías cara de buena vendedora.")
	await Dialogo.decir("Rena", "Bueno. Pero yo vendo, vos me seguís, y no te hacés el distraído.")
	await Dialogo.decir("Oco", "¿Qué?")
	await Dialogo.decir("Oco", "Ah, sí: vos vendés, yo te sigo y no me hago el distraído. Perfecto.")
	await Dialogo.decir("Oco", "Arranquemos por el Aula 12, o por la biblioteca. Las dos están llenas de gente.")
	zona.flags["intro"] = true


func _entrar_aula() -> void:
	if zona.flags.get("aula_completa", false):
		await Dialogo.decir("Oco", "Ahí ya le vendimos a todos. Hasta al profe.")
		return
	if not zona.flags.get("aula_tuto", false):
		zona.flags["aula_tuto"] = true
		await Dialogo.decir("Oco", "Es el aula del profe de Análisis. Está dando clase.")
		await Dialogo.decir("Oco", "Regla de oro: mientras escribe en el pizarrón, te movés.")
		await Dialogo.decir("Oco", "Si ves un \"!\", se está por dar vuelta. Y cuando mira… quedate quieta.")
		await Dialogo.decir("Oco", "Quieta sos una estatua. Invisible. Bah, eso dicen.")
		await Dialogo.decir("Oco", "Clickeá a un alumno para ir a venderle. Yo te espero acá, que el profe me tiene fichado.")
	zona.duna.seguir_a = null
	zona.oco.seguir_a = null
	zona.duna.ir_a(Vector2(76, 118))
	zona.oco.ir_a(Vector2(128, 114))
	zona.cambiar_sala("aula", "pasillo")


func _entrar_biblio() -> void:
	if zona.flags.get("biblio_completa", false):
		await Dialogo.decir("Oco", "Si volvés a entrar, la bibliotecaria nos prohíbe la entrada de por vida.")
		return
	if not zona.flags.get("biblio_tuto", false):
		zona.flags["biblio_tuto"] = true
		await Dialogo.decir("Oco", "Yo no entro. En primer año estornudé ahí adentro y todavía me miran mal.")
		await Dialogo.decir("Oco", "Adentro no se puede hablar. Vas a tener que vender con mímica.")
		await Dialogo.decir("Oco", "Llevate a Duna. Es re silenciosa.")
		Efectos.burbuja(zona.duna, "!", 1.0, zona.duna.tamano.y)
		await Dialogo.decir("Oco", "…Casi siempre. Si se pone nerviosa, acariciala.")
	zona.oco.seguir_a = null
	zona.oco.ir_a(Vector2(270, 112))
	zona.cambiar_sala("biblioteca", "pasillo")


func _buffet() -> void:
	await Dialogo.decir("Oco", BUFFET[_i_buffet % BUFFET.size()])
	_i_buffet += 1


func _cartelera() -> void:
	await Dialogo.decir("Oco", "A ver qué dice… " + CARTELERA[_i_cartelera % CARTELERA.size()])
	_i_cartelera += 1


func _bebedero() -> void:
	var duna: Personaje = zona.duna
	Efectos.burbuja(duna, "glu glu glu", 1.2, duna.tamano.y)
	duna.saltar()
	await Dialogo.decir("Oco", "Duna, ese bebedero es para humanos.")
	Efectos.burbuja(duna, "?", 1.0, duna.tamano.y)


func _ya_compro() -> void:
	var quien: Personaje = null
	for c in clickeables:
		if c is Personaje and c.nombre == "El que ya compró":
			quien = c
	Efectos.burbuja(quien, YA_COMPRO[_i_ya_compro % YA_COMPRO.size()], 1.8, quien.tamano.y)
	_i_ya_compro += 1
