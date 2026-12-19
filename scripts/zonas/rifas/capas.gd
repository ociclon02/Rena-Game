extends RefCounted
## El arte de las rifas: los fondos y las capas (muebles que se ordenan por Y con los personajes).
## Las capas son las de `arte/escenarios/rifas/capas/`; cada sala las pone en su `construir()`.

const A := "res://arte/escenarios/rifas/"


## Pone un mueble dibujado en `mundo`: `esquina` es la de arriba a la izquierda de la imagen y
## `orden_y`, la línea del piso donde apoya (lo que esté más abajo que eso lo tapa).
static func poner(mundo: Node2D, archivo: String, esquina: Vector2, orden_y: float) -> Sprite2D:
	var sp := Sprite2D.new()
	sp.texture = load(A + "capas/" + archivo)
	sp.centered = false
	sp.position = Vector2(esquina.x, orden_y)
	sp.offset = Vector2(0, esquina.y - orden_y)
	mundo.add_child(sp)
	return sp
