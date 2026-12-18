extends SalaSigilo
## La galería de la casa de retiros y el primer pedazo de pasto: termina la charla de Tincho,
## arranca el desierto, y es el "tutorial" del sigilo (sin nadie que mire: sólo gente durmiendo,
## hojas secas y ramitas).


var de_la_intro: Array = []        ## Tincho, Oco y Rena: se van al terminar la intro


func construir() -> void:
	limites = Rect2(20, 104, 440, 152)
	entrada = Vector2(56, 150)
	siguiente = "parque"
	piedritas.append(Rect2(20, 108, 440, 10))
	hojas.append(Rect2(186, 130, 74, 60))
	hojas.append(Rect2(300, 226, 50, 26))
	ramita(Vector2(124, 206))
	ramita(Vector2(276, 192))
	pasto_alto(Rect2(332, 168, 74, 40))
	arbusto(Rect2(384, 124, 30, 20))
	arbol(Vector2(110, 246), 12.0)
	durmiente(Vector2(152, 162), "Alguien del GM", Color(0.7, 0.55, 0.8))
	durmiente(Vector2(232, 214), "Alguien del GM", Color(0.6, 0.8, 0.75))
	durmiente(Vector2(280, 160), "Alguien del GM", Color(0.9, 0.6, 0.6))
	var tincho := personaje(Vector2(250, 106), Vector2(14, 25), Color(0.25, 0.25, 0.3), "Tincho")
	tincho.mirando = 0.0
	de_la_intro = [tincho,
			personaje(Vector2(330, 112), Vector2(12, 23), Color(0.36, 0.56, 0.9), "Oco"),
			personaje(Vector2(200, 112), Vector2(12, 22), Color(0.95, 0.55, 0.35), "Rena (la de esa época)")]
	marcas = {"casa": Vector2(250, 104), "parque": Vector2(470, 160), "galeria": Vector2(60, 112)}


func al_entrar(desde: String) -> void:
	super(desde)
	zona.rena.visible = true      # acá la jugadora está en la galería, mirando
	zona.rena.position = Vector2(40, 112)
	if zona.flags.get("intro", false):
		for p in de_la_intro:
			p.visible = false


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("intro", false):
		await Guion.correr("retiro/intro", self)
	zona.hud.set_objetivo(texto_objetivo())


func objetivo_olfato() -> Variant:
	return salida.get_center()


func dibujar_fondo() -> void:
	draw_rect(Rect2(0, 0, 480, 100), Color(0.93, 0.88, 0.78))         # la casa
	draw_rect(Rect2(0, 0, 480, 18), Color(0.7, 0.4, 0.3))              # el techo de la galería
	for x in range(30, 480, 70):
		draw_rect(Rect2(x, 18, 8, 82), Color(0.85, 0.8, 0.7))           # columnas
	for x in [90, 230, 370]:
		draw_rect(Rect2(x, 40, 30, 36), Color(0.55, 0.7, 0.8))          # ventanas
	draw_rect(Rect2(0, 96, 480, 8), Color(0.75, 0.65, 0.55))           # el borde de la galería
