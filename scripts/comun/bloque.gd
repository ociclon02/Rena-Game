class_name Bloque
extends Node2D
## Rectángulo de color que reemplaza al arte en el prototipo ("caja gris").
## El origen está abajo al centro (los pies), así el orden por Y funciona solo.
## Si `clickeable` es true, la zona lo detecta al pasar el mouse y al hacer click.

var tamano := Vector2(16, 16)
var color := Color(0.6, 0.6, 0.6)
var texto := ""                      ## se dibuja adentro (ej. "AULA 12")
var nombre := ""                     ## aparece al pasar el mouse
var clickeable := false
var sin_caminar := false             ## si es true, el click actúa sin que Rena camine hasta ahí
var al_click: Callable
var punto_llegada_relativo := Vector2(0, 12)   ## adónde camina Rena para interactuar
var resaltado := false:
	set(valor):
		if valor != resaltado:
			resaltado = valor
			queue_redraw()


func rect_local() -> Rect2:
	return Rect2(Vector2(-tamano.x / 2.0, -tamano.y), tamano)


## `p` en coordenadas de la sala (el contenedor "Mundo" está en el origen).
func contiene(p: Vector2) -> bool:
	return rect_local().grow(3).has_point(p - position)


func punto_llegada() -> Vector2:
	return position + punto_llegada_relativo


func _draw() -> void:
	var r := rect_local()
	draw_rect(r, color)
	draw_rect(r, color.darkened(0.35), false, 1.0)
	if resaltado:
		draw_rect(r.grow(1.5), Color(1, 1, 1, 0.95), false, 1.5)
	if texto != "":
		var fuente := ThemeDB.fallback_font
		var ancho := fuente.get_string_size(texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
		draw_string(fuente, Vector2(-ancho / 2.0, r.position.y + r.size.y / 2.0 + 3),
				texto, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.95))
