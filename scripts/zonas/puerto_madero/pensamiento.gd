extends Node2D
## Una nubecita de pensamiento (de historieta: nube con dos bolitas que bajan hasta la cabeza).
## Es lo que Oco tenía en la cabeza en Puerto Madero: la jugadora lo ve; Rena no.
##
##     Pensamiento.mostrar(oco, "Que no vea el ramo.", 2.2, 70.0)

const RELLENO := Color(0.97, 0.95, 1.0)
const BORDE := Color(0.42, 0.36, 0.55)

var texto := ""
var cola := 16.0                          ## distancia de la nube a la cabeza (por dónde van las bolitas)
var _etiqueta: Label
var _tam := Vector2.ZERO


static func mostrar(sobre: Node2D, t: String, segundos := 2.2, alto := 70.0) -> Node2D:
	# Una sola nube por personaje: la nueva reemplaza a la anterior.
	for h in sobre.get_children():
		if h.get_script() == load("res://scripts/zonas/puerto_madero/pensamiento.gd"):
			h.queue_free()
	var n: Node2D = load("res://scripts/zonas/puerto_madero/pensamiento.gd").new()
	n.texto = t
	n.cola = maxf(16.0, alto - 56.0)
	n.z_index = 50
	n.position = Vector2(0, -alto)
	sobre.add_child(n)
	n.scale = Vector2(0.2, 0.2)
	var tw := n.create_tween()
	tw.tween_property(n, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(segundos)
	tw.tween_property(n, "modulate:a", 0.0, 0.4)
	tw.tween_callback(n.queue_free)
	return n


func _ready() -> void:
	_etiqueta = Ui.etiqueta(texto, 8, Color(0.25, 0.2, 0.35))
	_etiqueta.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_etiqueta)
	_tam = _etiqueta.get_minimum_size() + Vector2(12, 4)
	_etiqueta.size = _etiqueta.get_minimum_size()
	_etiqueta.position = Vector2(-_etiqueta.size.x / 2.0, -_tam.y / 2.0 + 2.0)
	# Que no se salga de la pantalla.
	var izq := global_position.x - _tam.x / 2.0
	if izq < 4.0:
		position.x += 4.0 - izq
	var der := global_position.x + _tam.x / 2.0
	if der > 476.0:
		position.x -= der - 476.0


func _draw() -> void:
	var w := _tam.x
	var h := _tam.y
	# Las bolitas que bajan hasta la cabeza (en coordenadas de la nube: la cabeza está abajo).
	# La cabeza está justo abajo del punto original (x = 0 antes de correr la nube para que entre).
	var base := Vector2(-position.x, h / 2.0 + cola)
	var bolitas := 2 if cola < 24.0 else 3
	for i in bolitas:
		var b := Vector2(-position.x * 0.3, h / 2.0).lerp(base, 0.3 + i * 0.7 / bolitas)
		var r := 3.4 - i * 0.9
		draw_circle(b, r + 1.0, BORDE)
		draw_circle(b, r, RELLENO)
	# La nube: un óvalo con bollitos alrededor.
	var bollos := []
	var n := maxi(3, int(w / 14.0))
	for i in n:
		var x := -w / 2.0 + 6.0 + (w - 12.0) * i / float(n - 1)
		bollos.append([Vector2(x, -h / 2.0 + 2.0), 6.0 + (i % 2) * 1.5])
		bollos.append([Vector2(x + 3.0, h / 2.0 - 2.0), 5.5 + ((i + 1) % 2) * 1.5])
	bollos.append([Vector2(-w / 2.0 + 2.0, 0), 7.0])
	bollos.append([Vector2(w / 2.0 - 2.0, 0), 7.0])
	for b in bollos:
		draw_circle(b[0], b[1] + 1.0, BORDE)
	draw_rect(Rect2(-w / 2.0 - 0.5, -h / 2.0 - 0.5, w + 1, h + 1), BORDE)
	for b in bollos:
		draw_circle(b[0], b[1], RELLENO)
	draw_rect(Rect2(-w / 2.0, -h / 2.0, w, h), RELLENO)
