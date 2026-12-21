class_name Ambiente
extends Node2D
## "Que el mundo se mueva" (Oco, 21/12: el pulido final): vida chiquita encima de los fondos quietos.
## Cada sala pide lo suyo en `construir()`:
##
##     Ambiente.poner(self, [
##         {"tipo": "polvo", "rect": Rect2(40, 30, 120, 140)},                 # polvito en un haz de luz
##         {"tipo": "pajaros", "rect": Rect2(0, 10, 480, 50)},                  # pajaritos que cruzan el cielo
##         {"tipo": "agua", "rect": Rect2(0, 120, 480, 50)},                    # destellos que tiemblan en el agua
##         {"tipo": "hojas", "rect": Rect2(300, 20, 120, 40), "color": Color("#c9a14a")},
##         {"tipo": "humo", "punto": Vector2(410, 60)},                        # una chimenea, una pava, una vela
##         {"tipo": "brillos", "rect": Rect2(0, 0, 480, 80)},                   # estrellas o lucecitas que titilan
##         {"tipo": "luciernagas", "rect": Rect2(0, 120, 480, 100)},
##         {"tipo": "petalos", "rect": Rect2(0, 0, 480, 60)},
##         {"tipo": "nubes", "rect": Rect2(0, 0, 480, 60)},                     # nubes finitas que pasan
##         {"tipo": "animada", "img": "res://…/banderines.png", "esquina": Vector2(10, 4), "cuadros": 3, "fps": 3.0},
##     ])
##
## "animada": una tira de cuadros (lado a lado) que se pone justo encima de algo dibujado en el fondo
## (banderines, cortinas, globos) para que se mueva; va y vuelve (0 1 2 1 0…). `adelante`: true si va
## delante de los personajes.
##
## Las de atrás (agua, pájaros, nubes, humo, brillos) van detrás de los personajes; polvo, hojas, pétalos
## y luciérnagas, adelante. `cantidad` cambia cuántas hay; `color`, el color. Todo es dibujo: no hay arte.

var efectos: Array = []
var adelante := false
var _t := 0.0
var _parts: Array = []                     ## por efecto: su lista de partículas
var _timers: Array = []


## Pone el ambiente en la sala: una capa detrás de los personajes y otra delante.
static func poner(sala: Node2D, lista: Array) -> void:
	var atras := []
	var frente := []
	for e in lista:
		if String(e.tipo) in ["polvo", "hojas", "petalos", "luciernagas"] or e.get("adelante", false):
			frente.append(e)
		else:
			atras.append(e)
	if not atras.is_empty():
		var a := Ambiente.new()
		a.efectos = atras
		sala.add_child(a)
		# Detrás del mundo (los personajes) pero encima del fondo, que la sala dibuja en su propio _draw.
		if sala.get("mundo") != null:
			sala.move_child(a, sala.mundo.get_index())
	if not frente.is_empty():
		var f := Ambiente.new()
		f.efectos = frente
		f.adelante = true
		f.z_index = 30
		sala.add_child(f)


## Las capas animadas de un fondo, según `arte/escenarios/animadas.json` (clave: "zona/archivo", sin
## ".png"; por ejemplo "facu/living_fondo"). Devuelve la lista de efectos para pasarle a `poner`.
static func animadas(fondo: String) -> Array:
	var ruta := "res://arte/escenarios/animadas.json"
	if not FileAccess.file_exists(ruta):
		return []
	var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta))
	if not (datos is Dictionary) or not datos.has(fondo):
		return []
	var lista := []
	for a in datos[fondo]:
		lista.append({"tipo": "animada", "img": String(a.img), "esquina": Vector2(a.esquina[0], a.esquina[1]),
			"cuadros": int(a.get("cuadros", 3)), "fps": float(a.get("fps", 3.0)), "adelante": bool(a.get("adelante", false))})
	return lista


func _ready() -> void:
	for e in efectos:
		_parts.append([])
		_timers.append(randf() * 2.0)
		_sembrar(_parts.size() - 1, e)


## Lo que ya está en pantalla al entrar (para que no arranque vacío).
func _sembrar(i: int, e: Dictionary) -> void:
	var r: Rect2 = e.get("rect", Rect2(0, 0, 480, 270))
	match String(e.tipo):
		"polvo":
			for k in int(e.get("cantidad", 14)):
				_parts[i].append({"p": _al_azar(r), "fase": randf() * TAU, "vel": randf_range(2.0, 5.0)})
		"agua":
			for k in int(e.get("cantidad", 26)):
				_parts[i].append({"p": _al_azar(r), "fase": randf() * TAU, "largo": randi_range(2, 6)})
		"brillos":
			var puntos: Array = e.get("puntos", [])
			if puntos.is_empty():
				for k in int(e.get("cantidad", 18)):
					puntos.append(_al_azar(r))
			for p in puntos:
				_parts[i].append({"p": p, "fase": randf() * TAU, "vel": randf_range(1.5, 3.5)})
		"luciernagas":
			for k in int(e.get("cantidad", 10)):
				_parts[i].append({"p": _al_azar(r), "fase": randf() * TAU, "dir": Vector2.from_angle(randf() * TAU)})
		"hojas", "petalos":
			for k in int(e.get("cantidad", 5)):
				var p := _al_azar(Rect2(r.position, Vector2(r.size.x, 270 - r.position.y)))
				_parts[i].append({"p": p, "fase": randf() * TAU, "giro": randf() * TAU, "vida": randf() * 6.0})
		"nubes":
			for k in int(e.get("cantidad", 3)):
				_parts[i].append(_nube(r, true))
		"animada":
			var ruta: String = e.get("img", "")
			_parts[i].append({"tex": load(ruta) if ResourceLoader.exists(ruta) else null, "fase": randf() * 10.0})


func _al_azar(r: Rect2) -> Vector2:
	return r.position + Vector2(randf() * r.size.x, randf() * r.size.y)


func _nube(r: Rect2, en_cualquier_lado: bool) -> Dictionary:
	var ancho := randf_range(40, 90)
	var x := r.position.x + randf() * r.size.x if en_cualquier_lado else r.position.x - ancho
	return {"p": Vector2(x, r.position.y + randf() * r.size.y), "ancho": ancho, "vel": randf_range(3.0, 7.0)}


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	_t += delta
	for i in efectos.size():
		_avanzar(i, efectos[i], delta)
	queue_redraw()


func _avanzar(i: int, e: Dictionary, delta: float) -> void:
	var r: Rect2 = e.get("rect", Rect2(0, 0, 480, 270))
	var lista: Array = _parts[i]
	match String(e.tipo):
		"polvo":
			for p in lista:
				p.p += Vector2(sin(_t * 0.4 + p.fase) * 3.0, -p.vel) * delta
				if p.p.y < r.position.y:
					p.p = Vector2(r.position.x + randf() * r.size.x, r.end.y)
		"luciernagas":
			for p in lista:
				p.dir = p.dir.rotated(randf_range(-1.5, 1.5) * delta)
				p.p += p.dir * 9.0 * delta
				if not r.has_point(p.p):
					p.dir = (r.get_center() - p.p).normalized()
		"hojas", "petalos":
			for p in lista:
				p.vida += delta
				p.p += Vector2(sin(p.vida * 1.6 + p.fase) * 14.0 + 4.0, 16.0 if e.tipo == "hojas" else 11.0) * delta
				p.giro += delta * 3.0
			# Se van al llegar al piso; cada tanto cae una nueva desde arriba.
			for p in lista.duplicate():
				if p.p.y > e.get("piso", 262.0) or p.p.x > 490:
					lista.erase(p)
			_timers[i] -= delta
			if _timers[i] <= 0.0 and lista.size() < int(e.get("cantidad", 5)):
				_timers[i] = randf_range(0.8, 2.5)
				lista.append({"p": _al_azar(r), "fase": randf() * TAU, "giro": randf() * TAU, "vida": 0.0})
		"pajaros":
			for p in lista:
				p.p.x += p.vel * delta
				p.p.y += sin(_t * 1.2 + p.fase) * 4.0 * delta
			for p in lista.duplicate():
				if p.p.x > r.end.x + 20 or p.p.x < r.position.x - 30:
					lista.erase(p)
			_timers[i] -= delta
			if _timers[i] <= 0.0:
				_timers[i] = randf_range(e.get("cada", 9.0) * 0.6, e.get("cada", 9.0) * 1.4)
				var izq := randf() < 0.6
				var base := Vector2(r.position.x - 20 if izq else r.end.x + 20, r.position.y + randf() * r.size.y)
				for k in randi_range(1, 3):
					lista.append({"p": base + Vector2(-k * 9 if izq else k * 9, k * 4), "vel": (24.0 if izq else -24.0),
						"fase": randf() * TAU})
		"humo":
			for p in lista:
				p.vida += delta
				p.p += Vector2(sin(p.vida * 1.3 + p.fase) * 3.0 + 2.0, -9.0) * delta
			for p in lista.duplicate():
				if p.vida > 3.2:
					lista.erase(p)
			_timers[i] -= delta
			if _timers[i] <= 0.0:
				_timers[i] = 0.45
				lista.append({"p": e.punto + Vector2(randf_range(-1, 1), 0), "vida": 0.0, "fase": randf() * TAU})
		"nubes":
			for p in lista:
				p.p.x += p.vel * delta
			for p in lista.duplicate():
				if p.p.x > r.end.x + 10:
					lista.erase(p)
					lista.append(_nube(r, false))


func _draw() -> void:
	for i in efectos.size():
		var e: Dictionary = efectos[i]
		var lista: Array = _parts[i]
		match String(e.tipo):
			"polvo":
				var col: Color = e.get("color", Color(1, 0.95, 0.8))
				for p in lista:
					var a := 0.25 + 0.35 * (0.5 + 0.5 * sin(_t * 2.0 + p.fase))
					draw_rect(Rect2(p.p.round(), Vector2.ONE), Color(col, a))
			"agua":
				var col2: Color = e.get("color", Color(0.85, 0.92, 1.0))
				for p in lista:
					var a2 := 0.5 + 0.5 * sin(_t * 2.2 + p.fase)
					if a2 > 0.35:
						var x: float = p.p.x + sin(_t * 0.8 + p.fase) * 3.0
						draw_rect(Rect2(Vector2(x, p.p.y).round(), Vector2(p.largo, 1)), Color(col2, (a2 - 0.35) * 0.9))
			"brillos":
				var col3: Color = e.get("color", Color(1, 0.97, 0.85))
				for p in lista:
					var a3 := 0.5 + 0.5 * sin(_t * p.vel + p.fase)
					if a3 > 0.7:
						var q: Vector2 = p.p.round()
						var fuerza := (a3 - 0.7) / 0.3
						draw_rect(Rect2(q, Vector2.ONE), Color(col3, fuerza))
						if fuerza > 0.6:
							draw_rect(Rect2(q + Vector2(-1, 0), Vector2(3, 1)), Color(col3, fuerza * 0.4))
							draw_rect(Rect2(q + Vector2(0, -1), Vector2(1, 3)), Color(col3, fuerza * 0.4))
			"luciernagas":
				for p in lista:
					var a4 := 0.4 + 0.6 * maxf(0.0, sin(_t * 1.8 + p.fase))
					draw_circle(p.p, 2.5, Color(0.9, 1.0, 0.5, a4 * 0.25))
					draw_rect(Rect2(p.p.round(), Vector2.ONE), Color(0.95, 1.0, 0.6, a4))
			"hojas", "petalos":
				var col5: Color = e.get("color", Color("#c99a44") if e.tipo == "hojas" else Color("#f8d8e4"))
				for p in lista:
					var ancho := 2.0 + absf(sin(p.giro)) * 1.0
					draw_rect(Rect2(p.p.round(), Vector2(ancho, 1)), col5)
					draw_rect(Rect2(p.p.round() + Vector2(0, 1), Vector2(maxf(1.0, ancho - 1.0), 1)), col5.darkened(0.25))
			"pajaros":
				var col6: Color = e.get("color", Color(0.18, 0.15, 0.2, 0.8))
				for p in lista:
					var ala := 1.0 if int(_t * 6.0 + p.fase) % 2 == 0 else -1.0
					var q: Vector2 = p.p.round()
					draw_line(q, q + Vector2(-3, ala), col6, 1.0)
					draw_line(q, q + Vector2(3, ala), col6, 1.0)
			"humo":
				var col7: Color = e.get("color", Color(0.9, 0.9, 0.92))
				for p in lista:
					var a7 := clampf(0.35 - p.vida * 0.1, 0.0, 0.35)
					draw_circle(p.p, 1.5 + p.vida * 1.3, Color(col7, a7))
			"animada":
				var tex: Texture2D = lista[0].tex if not lista.is_empty() else null
				if tex:
					var n: int = int(e.get("cuadros", 3))
					var w := tex.get_width() / n
					var paso := int((_t + lista[0].fase) * float(e.get("fps", 3.0)))
					var ida := maxi(1, 2 * n - 2)
					var k := paso % ida
					if k >= n:
						k = ida - k
					draw_texture_rect_region(tex, Rect2(e.esquina, Vector2(w, tex.get_height())),
						Rect2(k * w, 0, w, tex.get_height()))
			"nubes":
				var col8: Color = e.get("color", Color(1, 1, 1, 0.16))
				for p in lista:
					var w: float = p.ancho
					for k in 4:
						draw_circle(p.p + Vector2(w * (0.15 + k * 0.23), sin(k * 1.7) * 3.0), w * 0.16, col8)
