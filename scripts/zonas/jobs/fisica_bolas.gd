class_name FisicaBolas
extends RefCounted
## Física simple de bolas (círculos vistos desde arriba) para el bowling y el pool de Jobs: choques
## elásticos entre bolas y freno por rozamiento. Las paredes y los agujeros los resuelve cada juego
## (con `paredes`), porque son distintos.
##
## Cada bola es un Dictionary con, por lo menos:
##   {p: Vector2, v: Vector2, r: float, m: float, freno: float (px/s²), activa: bool}
## y opcionalmente `choca` (false: atraviesa a las demás, por ejemplo la bola en la canaleta).


## Avanza `dt` segundos en `pasos` subpasos. `paredes`: Callable(bola) que corrige los bordes.
## Devuelve los choques de este paso: [[a, b, impulso], ...].
static func paso(bolas: Array, dt: float, pasos := 8, rebote := 0.92, paredes := Callable()) -> Array:
	var choques := []
	var h := dt / pasos
	for _s in pasos:
		for b in bolas:
			if not b.activa:
				continue
			var vel: float = b.v.length()
			if vel > 0.0:
				var nueva := maxf(0.0, vel - float(b.freno) * h)
				b.v = b.v * (nueva / vel) if nueva > 0.5 else Vector2.ZERO
				b.p += b.v * h
			if paredes.is_valid():
				paredes.call(b)
		for i in bolas.size():
			var a: Dictionary = bolas[i]
			if not a.activa or not a.get("choca", true):
				continue
			for j in range(i + 1, bolas.size()):
				var c: Dictionary = bolas[j]
				if not c.activa or not c.get("choca", true):
					continue
				var d: Vector2 = c.p - a.p
				var suma: float = a.r + c.r
				var dist2 := d.length_squared()
				if dist2 >= suma * suma or dist2 < 0.0001:
					continue
				var dist := sqrt(dist2)
				var n := d / dist
				var ia := 1.0 / float(a.m)
				var ic := 1.0 / float(c.m)
				var solape := suma - dist
				a.p -= n * solape * ia / (ia + ic)
				c.p += n * solape * ic / (ia + ic)
				var vn: float = (c.v - a.v).dot(n)
				if vn < 0.0:
					var imp := -(1.0 + rebote) * vn / (ia + ic)
					a.v -= n * imp * ia
					c.v += n * imp * ic
					choques.append([a, c, imp])
	return choques


## true si ninguna bola activa se mueve.
static func quietas(bolas: Array) -> bool:
	for b in bolas:
		if b.activa and b.v.length() > 0.5:
			return false
	return true


## Dónde (a qué distancia `t` sobre la recta desde `desde` en dirección `dir`) toca un círculo de radio
## `r_mov` a otro de radio `r_otro` en `centro`. -1 si no lo toca.
static func toque(desde: Vector2, dir: Vector2, r_mov: float, centro: Vector2, r_otro: float) -> float:
	var oc := desde - centro
	var suma := r_mov + r_otro
	var b := oc.dot(dir)
	var c := oc.length_squared() - suma * suma
	var disc := b * b - c
	if disc < 0.0:
		return -1.0
	var t := -b - sqrt(disc)
	return t if t > 0.0 else -1.0


## Distancia de `p` al segmento a-b.
static func distancia_a_segmento(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var l2 := ab.length_squared()
	if l2 < 0.0001:
		return p.distance_to(a)
	var t := clampf((p - a).dot(ab) / l2, 0.0, 1.0)
	return p.distance_to(a + ab * t)
