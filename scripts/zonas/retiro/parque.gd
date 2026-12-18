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


func dibujar_fondo() -> void:
	# El cerco de ligustro, con la tranquera abajo.
	draw_rect(Rect2(462, 100, 18, 100), Color(0.28, 0.46, 0.26))
	draw_rect(Rect2(462, 200, 4, 56), Color(0.6, 0.45, 0.3))
	# Un caminito de tierra y unas flores, para que no sea todo igual.
	for k in 30:
		var p := Vector2(fmod(k * 97.0, 440.0) + 20, fmod(k * 53.0, 150.0) + 106)
		draw_circle(p, 1.5, [Color(1, 0.95, 0.6), Color(1, 0.8, 0.85), Color(1, 1, 1)][k % 3])
