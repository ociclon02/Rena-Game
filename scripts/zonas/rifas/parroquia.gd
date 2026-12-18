extends Sala
## La parroquia, al final de las rifas: el corte después de la última rifa. La Rena de esa época
## está ahí; Oco llega corriendo. Es sólo escena (`rifas/cierre`): acá se revela por qué tanto apuro.

var rena_pasado: Personaje


func construir() -> void:
	limites = Rect2(30, 130, 420, 120)
	rena_pasado = personaje(Vector2(300, 176), Vector2(12, 22), Color(0.95, 0.55, 0.35), "Rena (la de esa época)")
	rena_pasado.mirando = -1.0
	for x in [90, 150, 330, 390]:                                   # bancos
		bloque(Vector2(x, 232), Vector2(44, 10), Color(0.55, 0.4, 0.28), "", "")
	marcas = {
		"puerta": Vector2(60, 200),
		"frente_a_rena": Vector2(276, 178),
		"mirador": Vector2(150, 214),
		"centro": Vector2(240, 190),
	}


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(120, 214)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.mover_a_sala(zona.oco, self)
	zona.duna.position = Vector2(100, 220)
	zona.duna.seguir_a = zona.rena
	zona.oco.seguir_a = null
	zona.oco.visible = false
	zona.oco.modulate.a = 1.0
	zona.oco.position = marcas["puerta"]
	zona.rena.mirando = 1.0
	Sonido.musica("cuarto", 1.5)


func texto_objetivo() -> String:
	return ""


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 130), Color(0.93, 0.9, 0.84))         # pared
	draw_rect(Rect2(0, 130, 480, 140), Color(0.72, 0.6, 0.5))        # piso
	# La cruz y la luz de la ventana
	draw_rect(Rect2(232, 24, 16, 60), Color(0.95, 0.85, 0.55, 0.35))
	draw_rect(Rect2(237, 34, 6, 36), Color(0.55, 0.4, 0.28))
	draw_rect(Rect2(229, 42, 22, 6), Color(0.55, 0.4, 0.28))
	# La mesa del fondo, con la caja de las rifas
	draw_rect(Rect2(330, 140, 70, 14), Color(0.6, 0.45, 0.3))
	draw_rect(Rect2(352, 132, 20, 8), Color(0.95, 0.85, 0.4))
	# La puerta abierta (de ahí viene Oco)
	draw_rect(Rect2(34, 70, 44, 64), Color(0.98, 0.95, 0.8))
	draw_rect(Rect2(34, 70, 44, 64), Color(0.55, 0.4, 0.3), false, 2.0)
