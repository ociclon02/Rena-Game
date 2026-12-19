class_name Personaje
extends Bloque
## Personaje: camina, sigue a otro, salta y mira para un lado.
## Si tiene `aspecto` ("rena", "oco", "duna") y existen sus hojas en `arte/personajes/<aspecto>/`, se dibuja
## con el sprite (cuadros de 24 px de ancho, pies abajo al centro); si no, como caja gris.

signal llego

var velocidad := 120.0
var limites := Rect2(0, 0, 480, 270)
var seguir_a: Node2D = null
var distancia_seguir := 20.0
var es_perro := false
var mirando := 1.0                   ## -1 izquierda, 1 derecha, 0 de frente
var moviendose := false
var objetivo := Vector2.ZERO
var de_espaldas := false:
	set(valor):
		de_espaldas = valor
		queue_redraw()

var aspecto := ""                    ## carpeta de sprites; vacío = caja gris
var direccion := "abajo"             ## para el sprite: abajo, arriba o derecha (izquierda = espejo)
## Una pose fija en vez de caminar/quieto: "sentado_espaldas", "sentado_derecha", "sentado_banco_derecha".
## Para Rena se busca sola la hoja en femenino ("sentada_…").
var pose := "":
	set(valor):
		pose = valor
		queue_redraw()

## Hojas ya cargadas: "rena/camina_abajo" -> Texture2D (o null si no existe).
static var _hojas := {}

var _t := 0.0
var _rebote := 0.0
var _con_teclas := 0.0               ## > 0 mientras se lo mueve con el teclado


func ir_a(destino: Vector2) -> void:
	pose = ""                                   # si estaba sentado, se levanta
	objetivo = Vector2(
		clampf(destino.x, limites.position.x, limites.end.x),
		clampf(destino.y, limites.position.y, limites.end.y))
	if position.distance_to(objetivo) < 1.0:
		moviendose = false
		llego.emit.call_deferred()
		return
	moviendose = true
	_mirar_hacia(objetivo)


func frenar() -> void:
	if moviendose:
		moviendose = false
		objetivo = position
		_rebote = 0.0
		queue_redraw()
		llego.emit()


## Un paso con el teclado en la dirección `dir` (largo 0 a 1). Cancela cualquier `ir_a`.
func mover_con_teclas(dir: Vector2, delta: float) -> void:
	position += dir * velocidad * delta
	position = Vector2(
		clampf(position.x, limites.position.x, limites.end.x),
		clampf(position.y, limites.position.y, limites.end.y))
	objetivo = position
	moviendose = true
	_con_teclas = 0.08
	_mirar_hacia(position + dir * 10.0)


## Los personajes no rebotan al click: reaccionan en su escena (saltan, hablan…).
func rebotar() -> void:
	pass


func _latido() -> void:
	pass


func saltar() -> void:
	var tw := create_tween()
	tw.tween_property(self, "scale", Vector2(1.25, 0.75), 0.06)
	tw.tween_property(self, "scale", Vector2(0.85, 1.2), 0.1)
	tw.tween_property(self, "scale", Vector2.ONE, 0.12)


func _process(delta: float) -> void:
	_t += delta
	if aspecto != "":
		queue_redraw()
	if _con_teclas > 0.0:
		_con_teclas -= delta
		_rebote = absf(sin(_t * 16.0)) * 2.0
		if _con_teclas <= 0.0:
			moviendose = false
			_rebote = 0.0
		queue_redraw()
		return
	if seguir_a != null and is_instance_valid(seguir_a) and seguir_a.get_parent() == get_parent():
		var distancia := position.distance_to(seguir_a.position)
		if distancia > distancia_seguir + 4.0:
			objetivo = seguir_a.position + (position - seguir_a.position).normalized() * distancia_seguir
			moviendose = true
			_mirar_hacia(objetivo)
	if moviendose:
		position = position.move_toward(objetivo, velocidad * delta)
		_rebote = absf(sin(_t * 16.0)) * 2.0
		if position.distance_to(objetivo) < 0.5:
			position = objetivo
			moviendose = false
			_rebote = 0.0
			llego.emit()
		queue_redraw()


func _mirar_hacia(destino: Vector2) -> void:
	var d := destino - position
	if absf(d.x) > 1.0:
		mirando = signf(d.x)
		queue_redraw()
	if d.length() > 1.0:
		if absf(d.y) > absf(d.x) * 1.2:
			direccion = "abajo" if d.y > 0.0 else "arriba"
		else:
			direccion = "derecha"


## La hoja de sprites de `aspecto` para una acción ("camina", "quieta"…) y la dirección; null si no hay.
static func hoja(asp: String, accion: String, dir: String) -> Texture2D:
	var clave := "%s/%s_%s" % [asp, accion, dir]
	if not _hojas.has(clave):
		var tex: Texture2D = null
		var nombres := [accion]
		if accion == "quieta":
			nombres.append("quieto")
		for n in nombres:
			var ruta := "res://arte/personajes/%s/%s_%s_%s.png" % [asp, asp.get_file(), n, dir]
			if ResourceLoader.exists(ruta):
				tex = load(ruta)
				break
		_hojas[clave] = tex
	return _hojas[clave]


## Quién de la gente genérica (arte/personajes/gente/) hace de cada personaje secundario. Los que no
## están en la lista reciben uno fijo según su nombre. PROVISORIO: Susana, hasta saber cómo era.
const ELENCO := {
	"facu": "persona_05", "santi": "persona_13", "joaco": "persona_03", "tincho": "persona_11", "susana": "persona_08",
	"bibliotecaria": "persona_12", "profe": "persona_09", "el del buffet": "persona_07",
	"mati": "persona_01", "flor": "persona_10", "juanchi": "persona_11",
}
const ADULTOS := ["persona_01", "persona_02", "persona_03", "persona_04", "persona_05", "persona_06",
	"persona_10", "persona_11", "persona_12"]


## El aspecto que le toca a un personaje por su nombre: el suyo propio (rena, oco, duna) o uno de la gente.
## Los que están acostados (más anchos que altos) siguen como caja.
static func aspecto_para(nom: String, tam: Vector2) -> String:
	var propio := nom.get_slice(" ", 0).to_lower()   # "Rena de antes" y "Rena (la de esa época)" son Rena
	if tiene_sprites(propio):
		return propio
	if tam.x > tam.y:
		return ""
	var clave := nom.to_lower()
	for k in ELENCO:
		if clave.begins_with(k):
			return "gente/" + ELENCO[k]
	var asp: String = "gente/" + (("chico_%02d" % (1 + absi(hash(nom)) % 6)) if tam.y < 18.0
			else ADULTOS[absi(hash(nom)) % ADULTOS.size()])
	return asp if tiene_sprites(asp) else ""


static func tiene_sprites(asp: String) -> bool:
	return asp != "" and hoja(asp, "camina", "abajo") != null


## Elige la hoja y el cuadro de este momento. Devuelve [textura, cuadro, espejar] o [] si no hay sprite.
func _cuadro_actual() -> Array:
	if pose != "":
		var corte := pose.find("_")
		var accion_pose := pose.substr(0, corte)
		var dir_pose := pose.substr(corte + 1)
		var tp := hoja(aspecto, accion_pose, dir_pose)
		if tp == null and accion_pose.ends_with("o"):
			tp = hoja(aspecto, accion_pose.left(-1) + "a", dir_pose)
		if tp != null:
			var np := maxi(1, tp.get_width() / 24)
			var cp := 1 if np > 1 and fmod(_t + absf(position.x) * 0.01, 3.2) > 3.05 else 0
			return [tp, cp, dir_pose.ends_with("derecha") and mirando < 0.0]
	var dir := direccion
	if de_espaldas:
		dir = "arriba"
	var accion := "camina" if moviendose else "quieta"
	var tex := hoja(aspecto, accion, dir)
	if tex == null and accion == "quieta":
		tex = hoja(aspecto, "camina", dir)      # sin hoja quieta para esa dirección: el primer paso
		accion = "camina"
	if tex == null:
		tex = hoja(aspecto, accion, "abajo")
		dir = "abajo"
	if tex == null:
		return []
	var n := maxi(1, tex.get_width() / 24)
	var cuadro := 0
	if accion == "camina" and moviendose:
		cuadro = int(_t * 8.0) % n
	elif accion == "quieta" and n > 1:
		cuadro = 1 if fmod(_t + absf(position.x) * 0.01, 3.2) > 3.05 else 0   # parpadeo
	return [tex, cuadro, dir == "derecha" and mirando < 0.0]


func _draw() -> void:
	if aspecto != "" and pose == "" and not es_perro and tamano.x > tamano.y and _dibujar_sprite_acostado():
		return
	if aspecto != "" and _dibujar_sprite():
		return
	if not es_perro and tamano.x > tamano.y:
		_dibujar_acostado()
		return
	# Sombra
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, tamano.x * 0.6, Color(0, 0, 0, 0.18))
	# Cuerpo (rebota al caminar)
	draw_set_transform(Vector2(0, -_rebote), 0.0, Vector2.ONE)
	var r := rect_local()
	var oscuro := color.darkened(0.4)
	draw_rect(r, color)
	draw_rect(r, oscuro, false, 1.0)
	if resaltado:
		draw_rect(r.grow(1.5), Color(1, 1, 1, 0.95), false, 1.5)
	var ojo := Color(0.15, 0.1, 0.1)
	if es_perro:
		var frente := r.size.x / 2.0 - 3.0
		draw_rect(Rect2(Vector2(mirando * frente - 1.0, r.position.y + 2.0), Vector2(2, 2)), ojo)
		draw_rect(Rect2(Vector2(mirando * (frente - 3.0) - 1.5, r.position.y - 3.0), Vector2(3, 4)), oscuro)
		draw_line(Vector2(-mirando * r.size.x / 2.0, r.position.y + 2.0),
				Vector2(-mirando * (r.size.x / 2.0 + 4.0), r.position.y - 2.0), oscuro, 1.5)
	elif not de_espaldas:
		var ojo_y := r.position.y + minf(6.0, tamano.y * 0.3)
		var dx := mirando * 1.5
		draw_rect(Rect2(Vector2(-3.5 + dx, ojo_y), Vector2(2, 2)), ojo)
		draw_rect(Rect2(Vector2(1.5 + dx, ojo_y), Vector2(2, 2)), ojo)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _dibujar_sprite() -> bool:
	var c := _cuadro_actual()
	if c.is_empty():
		return false
	var tex: Texture2D = c[0]
	var alto := tex.get_height()
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, 8.0 if alto > 24 else 9.0, Color(0.3, 0.15, 0.1, 0.22))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	var destino := Rect2(Vector2(-12, -alto), Vector2(24, alto))
	if c[2]:
		destino = Rect2(Vector2(-12, -alto), Vector2(-24, alto))   # Godot espeja sin mover la esquina
	var mod := Color(1.18, 1.14, 1.08) if resaltado else Color.WHITE
	draw_texture_rect_region(tex, destino, Rect2(c[1] * 24, 0, 24, alto), mod)
	return true


## Alguien con sprite propio durmiendo boca arriba en el pasto: su cuadro de parpadeo (ojos cerrados),
## acostado con la cabeza hacia la izquierda. Respira despacito.
func _dibujar_sprite_acostado() -> bool:
	var tex := hoja(aspecto, "quieta", "abajo")
	if tex == null:
		return false
	var alto := tex.get_height()
	var cuadro := 1 if tex.get_width() >= 48 else 0
	draw_set_transform(Vector2(0, 2), 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, alto * 0.45, Color(0.3, 0.15, 0.1, 0.22))
	var respira := 1.0 + 0.015 * sin(_t * 1.6)
	draw_set_transform(Vector2(0, -4), -PI / 2.0, Vector2(respira, 1.0))
	var mod := Color(1.18, 1.14, 1.08) if resaltado else Color.WHITE
	draw_texture_rect_region(tex, Rect2(Vector2(-12, -alto / 2.0), Vector2(24, alto)), Rect2(cuadro * 24, 0, 24, alto), mod)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	return true


## Alguien durmiendo en el piso: una bolsa de dormir de su color, con la cabeza asomando.
func _dibujar_acostado() -> void:
	var r := rect_local()
	var tinta := Color("#4a2f2a")
	var bolsa := Rect2(r.position + Vector2(6, 0), r.size - Vector2(6, 0))
	draw_rect(bolsa.grow(1), tinta)
	draw_rect(bolsa, color)
	draw_rect(Rect2(bolsa.position, Vector2(bolsa.size.x, 2)), color.lightened(0.25))
	draw_rect(Rect2(bolsa.position + Vector2(0, bolsa.size.y - 2), Vector2(bolsa.size.x, 2)), color.darkened(0.2))
	draw_rect(Rect2(bolsa.position + Vector2(3, 0), Vector2(5, bolsa.size.y)), color.darkened(0.1))   # la parte doblada
	var cabeza := r.position + Vector2(4, r.size.y / 2.0)
	draw_rect(Rect2(cabeza - Vector2(5, 4), Vector2(9, 8)), tinta)
	draw_rect(Rect2(cabeza - Vector2(4, 3), Vector2(7, 6)), Color("#f6d3b8"))
	draw_rect(Rect2(cabeza - Vector2(4, 3), Vector2(3, 6)), Color(0.33, 0.22, 0.16).lerp(color, 0.15))   # pelo
	draw_rect(Rect2(cabeza + Vector2(0, -1), Vector2(2, 1)), tinta)        # ojo cerrado
	if resaltado:
		draw_rect(r.grow(2), Color(1, 1, 1, 0.9), false, 1.0)
