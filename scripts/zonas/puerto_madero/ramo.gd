extends Node2D
## El ramo que Oco lleva escondido en la espalda (Puerto Madero). Es hijo de Oco y se dibuja del lado
## contrario a donde mira (`mirada`): si Oco mira hacia la cámara, queda detrás de su cuerpo; si mira
## hacia el fondo, se ve entero. `en_mano`: se lo está dando (va adelante, más grande).

const ARTE := "res://arte/personajes/ramo/"

var mirada := Vector2.DOWN                ## hacia dónde mira Oco (vector unitario)
var en_mano := false
var temblor := 0.0                        ## > 0 mientras Rena lo está espiando
var _t := 0.0
var _chico: Texture2D
var _grande: Texture2D


func _ready() -> void:
	if ResourceLoader.exists(ARTE + "ramo.png"):
		_chico = load(ARTE + "ramo.png")
	if ResourceLoader.exists(ARTE + "ramo_grande.png"):
		_grande = load(ARTE + "ramo_grande.png")


func _process(delta: float) -> void:
	_t += delta
	temblor = maxf(0.0, temblor - delta)
	# Mirando a la cámara el ramo está detrás del cuerpo; mirando al fondo, adelante (a la vista).
	# En la mano va detrás de Oco también: sus manos (pose "ramo_derecha") tapan el pie del cono.
	show_behind_parent = en_mano or mirada.y > -0.35
	queue_redraw()


func _draw() -> void:
	var p: Vector2
	var tex: Texture2D
	if en_mano:
		# Ancla de `oco_madero_ramo_derecha.png`: esquina del ramo en (19, 3) del cuadro de 24x48,
		# que se dibuja con la esquina en (-12, -48). Mirando a la izquierda, espejado.
		var lado: float = -1.0 if get_parent().mirando < 0.0 else 1.0
		var esquina := Vector2(7, -45) if lado > 0.0 else Vector2(-21, -45)
		if _chico:
			draw_texture(_chico, esquina)
			return
		p = esquina + Vector2(7, 10)
		tex = null
	else:
		# En la espalda: del lado opuesto a la mirada, a la altura de la cintura.
		p = Vector2(-mirada.x * 8.0, -22.0 - mirada.y * 3.0)
		tex = _chico
	if temblor > 0.0:
		p.x += sin(_t * 60.0) * 0.8
	if tex:
		draw_texture(tex, (p - tex.get_size() / 2.0).round())
		return
	# Provisorio: un ramito de colores envuelto en papel.
	var s := 2.0 if en_mano else 1.0
	draw_colored_polygon(PackedVector2Array([p + Vector2(-5, -2) * s, p + Vector2(5, -2) * s, p + Vector2(1, 10) * s,
		p + Vector2(-1, 10) * s]), Color(0.8, 0.66, 0.45))
	var colores := [Color(1, 0.5, 0.7), Color(1, 0.86, 0.3), Color(0.95, 0.95, 1), Color(0.75, 0.6, 1), Color(1, 0.6, 0.3)]
	for i in 5:
		draw_circle(p + Vector2(-4 + i * 2, -4 - (i % 2) * 2) * s, 2.0 * s, colores[i])
