extends Sala
## La parroquia, al final de las rifas: el corte después de la última rifa. La Rena de esa época
## está ahí; Oco llega corriendo. Es sólo escena (`rifas/cierre`): acá se revela por qué tanto apuro.

const Capas := preload("res://scripts/zonas/rifas/capas.gd")
const FONDO := preload(Capas.A + "parroquia_fondo.png")
const NADA := Color(0, 0, 0, 0)      ## muebles que se ven en el fondo o en su capa

var rena_pasado: Personaje


func construir() -> void:
	limites = Rect2(30, 130, 420, 120)
	rena_pasado = personaje(Vector2(300, 176), Vector2(12, 22), Color(0.95, 0.55, 0.35), "Rena (la de esa época)")
	rena_pasado.mirando = -1.0
	for x in [90, 150, 330, 390]:                                   # bancos
		bloque(Vector2(x, 232), Vector2(44, 10), NADA, "", "")
		Capas.poner(mundo, "parroquia_banco.png", Vector2(x - 23, 208), 232.0)
	# La mesa del fondo está pintada en el fondo; la caja de las rifas, en capa.
	bloque(Vector2(365, 154), Vector2(70, 14), NADA, "", "")
	Capas.poner(mundo, "parroquia_caja_rifas.png", Vector2(351, 127), 154.0)
	marcas = {
		"puerta": Vector2(60, 200),
		"frente_a_rena": Vector2(276, 178),
		"mirador": Vector2(150, 214),
		"centro": Vector2(240, 190),
	}
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, [{"tipo": "polvo", "rect": Rect2(100, 60, 260, 150), "cantidad": 22, "color": Color(1, 0.92, 0.75)}])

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
	draw_texture(FONDO, Vector2.ZERO)    # la cruz, la mesa del fondo y la puerta abierta (de ahí viene Oco)
