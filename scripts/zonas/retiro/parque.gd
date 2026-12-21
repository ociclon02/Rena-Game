extends SalaSigilo
## El parque grande: el corazón del sigilo. Tincho da vueltas alrededor del árbol grande (mira para
## donde camina), y al fondo alguien come galletitas a escondidas mirando para un lado y para el otro
## (si ve a Duna, la llama a los gritos para convidarle), y abajo alguien camina rezando el rosario.
## Hay gente durmiendo por todos lados.

var tincho: Personaje
var galletitas: Personaje


func construir() -> void:
	limites = Rect2(20, 104, 440, 152)
	entrada = Vector2(36, 182)
	siguiente = "arboleda"
	salida = Rect2(458, 200, 30, 60)       # la tranquera a la arboleda (arriba hay un cerco de ligustro)
	arbol(Vector2(250, 182), 18.0)
	arbol(Vector2(70, 120), 12.0)
	arbusto(Rect2(116, 166, 28, 18))
	arbusto(Rect2(266, 104, 28, 14))
	arbusto(Rect2(358, 166, 24, 30))
	arbusto(Rect2(426, 196, 28, 24))
	pasto_alto(Rect2(36, 226, 92, 28))
	pasto_alto(Rect2(196, 104, 50, 20))
	pasto_alto(Rect2(228, 228, 50, 26))
	hojas.append(Rect2(150, 196, 40, 28))
	hojas.append(Rect2(326, 110, 52, 22))
	hojas.append(Rect2(390, 224, 34, 30))
	hojas.append(Rect2(330, 198, 26, 20))
	piedritas.append(Rect2(20, 176, 96, 8))
	ramita(Vector2(140, 146))
	ramita(Vector2(262, 244))
	ramita(Vector2(384, 152))
	durmiente(Vector2(100, 136), "Alguien del GM", Color(0.5, 0.65, 0.85))
	durmiente(Vector2(128, 206), "Alguien del GM", Color(0.8, 0.65, 0.5))
	durmiente(Vector2(276, 200), "Alguien del GM", Color(0.95, 0.75, 0.55))
	durmiente(Vector2(380, 244), "Alguien del GM", Color(0.55, 0.55, 0.75))
	tincho = vigia(Vector2(196, 132), "Tincho", Color(0.25, 0.25, 0.3), "ronda",
			[Vector2(196, 132), Vector2(304, 132), Vector2(304, 206), Vector2(196, 206)], 32.0, 115.0)
	tincho.set_meta("frases", "visto_tincho")
	galletitas = vigia(Vector2(440, 124), "Alguien comiendo galletitas", Color(0.6, 0.8, 0.5), "quieto",
			[Vector2(-1, 0.1), Vector2(0, 1)], 24.0, 95.0)
	galletitas.set_meta("frases", "visto_galletitas")
	var rosario := vigia(Vector2(176, 186), "Alguien rezando el rosario", Color(0.75, 0.6, 0.8), "va_y_viene",
			[Vector2(176, 186), Vector2(176, 250)], 20.0, 82.0)
	rosario.set_meta("frases", "visto_rosario")
	# El arte: el cerco de ligustro, la tranquera, el caminito y las hojas vienen en el fondo; los
	# árboles, arbustos y el pasto alto van en capas (tapan a los personajes que pasan por detrás).
	fondo = preload(ARTE + "parque_fondo.png")
	capa("parque_pasto_alto_1", Vector2(35, 211), 254.0)
	capa("parque_pasto_alto_2", Vector2(195, 90), 124.0)
	capa("parque_pasto_alto_3", Vector2(227, 213), 254.0)
	capa("parque_arbusto_1", Vector2(114, 159), 184.0)
	capa("parque_arbusto_2", Vector2(265, 98), 118.0)
	capa("parque_arbusto_3", Vector2(356, 160), 196.0)
	capa("parque_arbusto_4", Vector2(425, 191), 220.0)
	capa("parque_arbol_1", Vector2(208, 102), 182.0)
	capa("parque_arbol_2", Vector2(40, 61), 120.0)
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, Ambiente.animadas("retiro/parque_fondo") + [{"tipo": "nubes", "rect": Rect2(0, 2, 480, 22)}, {"tipo": "pajaros", "rect": Rect2(0, 6, 480, 22)}, {"tipo": "petalos", "rect": Rect2(0, 80, 480, 40), "color": Color("#e0503c"), "cantidad": 3}])
