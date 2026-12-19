extends Sala
## Las calles de Lote 20: tierra, casitas de ladrillo, sol, y muy poquita sombra.
## `numero` 1: la salida del colegio (el portón a la izquierda: ahí se llenan los termos).
## `numero` 2: la casa de la galería (la primera casa: "La silla").
##
## Las sombras no vienen pintadas en el fondo: se calculan acá con la hora (`zona.largo_sombra()`), así
## que a la mañana son largas y hacia el mediodía casi no hay. Al sol se gasta aguante; a la sombra no.
## El plano (árboles, casas, galerías, capas) sale de arte/escenarios/chaco/posiciones.json; si todavía
## no está el arte, usa el plano de abajo y dibuja cajas.

const ARTE := "res://arte/escenarios/chaco/"
const COLOR_SOMBRA := Color(0.32, 0.12, 0.06, 0.3)
const SOL := Vector2(-0.75, 0.45)        ## hacia dónde caen las sombras (el sol, a la mañana, al noreste)

## El plano de cada calle, por si todavía no está posiciones.json.
const PLANO := {
	"calle_1": {
		"arboles": [{"base": [255, 146], "radio": 26}, {"base": [445, 250], "radio": 22}, {"base": [165, 262], "radio": 18}],
		"casas": [{"x0": 0, "x1": 95, "frente_y": 148, "alto": 56}, {"x0": 120, "x1": 220, "frente_y": 148, "alto": 50},
			{"x0": 300, "x1": 395, "frente_y": 148, "alto": 48}],
		"aleros": [],
		"limites": [16, 150, 448, 105],
	},
	"calle_2": {
		"arboles": [{"base": [425, 150], "radio": 24}, {"base": [120, 256], "radio": 20}],
		"casas": [{"x0": 50, "x1": 165, "frente_y": 148, "alto": 48}, {"x0": 245, "x1": 385, "frente_y": 140, "alto": 52}],
		"aleros": [{"x0": 245, "x1": 385, "y0": 140, "y1": 170}],
		"limites": [16, 150, 448, 105],
	},
}

var numero := 1
var plano := {}
var fondo: Texture2D = null
var vecina: Personaje
var silla_rena: Node2D
var _saliendo := false
var _t := 0.0


func _init(n := 1) -> void:
	numero = n


func construir() -> void:
	var id := "calle_%d" % numero
	plano = PLANO[id].duplicate(true)
	var ruta_json := ARTE + "posiciones.json"
	if FileAccess.file_exists(ruta_json):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta_json))
		if datos is Dictionary and datos.has(id):
			for k in datos[id]:
				plano[k] = datos[id][k]
	var l: Array = plano.get("limites", [16, 150, 448, 105])
	limites = Rect2(16, l[1], 448, l[3])      # de costado siempre 16..464: los bordes son las salidas
	if ResourceLoader.exists(ARTE + id + ".png"):
		fondo = load(ARTE + id + ".png")
	var capas: Dictionary = plano.get("capas", {})
	for nombre in capas:
		var ruta: String = ARTE + "capas/" + nombre + ".png"
		if ResourceLoader.exists(ruta):
			var c: Dictionary = capas[nombre]
			_capa(ruta, Vector2(c.esquina[0], c.esquina[1]), float(c.orden_y))
	if numero == 1:
		marcas = {"porton": Vector2(58, 160), "salida": Vector2(460, 200), "centro": Vector2(240, 200)}
		bloque(Vector2(58, 152), Vector2(46, 10), Color(0, 0, 0, 0), "", Guion.texto("chaco/textos", "porton"), _porton)
	else:
		marcas = {"entrada": Vector2(24, 200), "silla_vecina": Vector2(300, 162), "silla_rena": Vector2(334, 168),
			"galeria": Vector2(316, 176), "centro": Vector2(240, 205)}
		vecina = personaje(Vector2(300, 162), Vector2(12, 20), Color(0.7, 0.5, 0.6),
			Guion.texto("chaco/textos", "nombre_vecina_1"), _visitar_casa_1)
		vecina.mirando = 1.0
		vecina.direccion = "derecha"
		vecina.pose = "sentada_derecha"
		var img_vecina := ARTE + "vecina_sentada.png"
		if ResourceLoader.exists(img_vecina):
			vecina.aspecto = ""
			var spr := Sprite2D.new()
			spr.name = "Dibujo"
			spr.texture = load(img_vecina)
			spr.hframes = 2
			spr.centered = false
			spr.offset = Vector2(-12, -48)
			vecina.add_child(spr)
			vecina.self_modulate.a = 0.0     # la caja no se ve; sí el dibujo (que es hijo)


func _capa(ruta: String, esquina: Vector2, orden_y: float) -> void:
	var s := Sprite2D.new()
	s.texture = load(ruta)
	s.centered = false
	s.position = Vector2(esquina.x, orden_y)
	s.offset = Vector2(0, esquina.y - orden_y)
	mundo.add_child(s)


func al_entrar(desde: String) -> void:
	_saliendo = false
	zona.rena.visible = true
	for p in [zona.duna, zona.oco, zona.santi]:
		zona.mover_a_sala(p, self)
		p.visible = true
	var e := punto_entrada(desde)
	zona.duna.position = e + Vector2(-10, 8)
	zona.oco.position = e + Vector2(-20, -6)
	zona.santi.position = e + Vector2(-34, 4)


func punto_entrada(desde: String) -> Vector2:
	if numero == 1:
		return Vector2(448, 200) if desde == "derecha" else Vector2(58, 168)
	return Vector2(450, 200) if desde == "derecha" else Vector2(30, 200)


func despues_de_entrar(_desde: String) -> void:
	if numero == 1 and not zona.flags.get("salida", false):
		zona.bloqueado = true
		await Guion.correr("chaco/salida", self)
		zona.flags["salida"] = true
		zona.bloqueado = false
	if numero == 2 and not zona.flags.get("llegada_casa_1", false):
		zona.flags["llegada_casa_1"] = true
		await Guion.correr("chaco/llegada_casa_1", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if not zona.flags.get("casa_1", false):
		return Guion.texto("chaco/textos", "objetivo_casa_1")
	return Guion.texto("chaco/textos", "objetivo_volver")


func objetivo_olfato() -> Variant:
	# Si está al sol, el perro sabe dónde hay sombra. Si no, adonde hay que ir.
	if not zona.en_sombra:
		return sombra_mas_cercana(zona.rena.position)
	if not zona.flags.get("casa_1", false):
		return marcas["silla_rena"] if numero == 2 else marcas["salida"]
	return marcas["porton"] if numero == 1 else marcas["entrada"]


# --- Sombras ----------------------------------------------------------------------

## Las formas de sombra de este momento: [{tipo: "elipse", c, rx, ry} o {tipo: "poli", puntos}].
func sombras() -> Array:
	var largo: float = zona.largo_sombra()
	var lista := []
	for a in plano.arboles:
		var base := Vector2(a.base[0], a.base[1])
		var r := float(a.radio)
		var corrido := SOL * r * 1.3 * largo
		lista.append({"tipo": "elipse", "c": base + corrido + Vector2(0, 2), "rx": r * (0.8 + 0.35 * largo), "ry": r * 0.5})
	for c in plano.casas + plano.get("muros", []):
		var hondo := float(c.alto) * 0.75 * largo + 3.0
		var dx := -hondo * 0.9
		var y := float(c.frente_y)
		lista.append({"tipo": "poli", "puntos": PackedVector2Array([Vector2(c.x0, y), Vector2(c.x1, y),
			Vector2(c.x1 + dx, y + hondo), Vector2(c.x0 + dx, y + hondo)])})
	for g in plano.aleros:
		lista.append({"tipo": "poli", "puntos": PackedVector2Array([Vector2(g.x0, g.y0), Vector2(g.x1, g.y0),
			Vector2(g.x1, g.y1 + 6), Vector2(g.x0, g.y1 + 6)])})
	return lista


func en_sombra(p: Vector2) -> bool:
	for s in sombras():
		if s.tipo == "elipse":
			var d: Vector2 = p - s.c
			if (d.x * d.x) / (s.rx * s.rx) + (d.y * d.y) / (s.ry * s.ry) <= 1.0:
				return true
		elif Geometry2D.is_point_in_polygon(p, s.puntos):
			return true
	return false


## Bajo la galería de una casa amiga se descansa: el aguante sube de a poco.
func descanso_en(p: Vector2) -> bool:
	if numero != 2 or not zona.flags.get("casa_1_amiga", false):
		return false
	for g in plano.aleros:
		if Rect2(g.x0, g.y0, g.x1 - g.x0, g.y1 - g.y0 + 8).has_point(p):
			return true
	return false


## El punto con sombra más cercano a `p`, dentro de donde se puede caminar.
func sombra_mas_cercana(p: Vector2) -> Vector2:
	var mejor := p
	var mejor_d := INF
	for y in range(int(limites.position.y) + 2, int(limites.end.y), 6):
		for x in range(int(limites.position.x) + 2, int(limites.end.x), 6):
			var q := Vector2(x, y)
			var d := q.distance_squared_to(p)
			if d < mejor_d and en_sombra(q):
				mejor_d = d
				mejor = q
	return mejor


# --- Lo que pasa ------------------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	queue_redraw()
	if vecina and vecina.has_node("Dibujo"):
		(vecina.get_node("Dibujo") as Sprite2D).frame = 1 if fmod(_t, 1.6) > 1.1 else 0   # se abanica
	if zona.bloqueado or Dialogo.activo or _saliendo:
		return
	var x: float = zona.rena.position.x
	if numero == 1 and x >= limites.end.x - 3.0:
		_saliendo = true
		await zona.cambiar_sala("calle_2", "izquierda")
	elif numero == 2 and x <= limites.position.x + 3.0:
		_saliendo = true
		await zona.cambiar_sala("calle_1", "derecha")


func _porton() -> void:
	zona.llenar_termos()
	if zona.flags.get("casa_1", false):
		zona.bloqueado = true
		await Guion.correr("chaco/vuelta", self)
		zona.flags["fin_borrador"] = true
		zona.guardar_progreso()
	else:
		await Guion.correr("chaco/porton_todavia", self)


func _visitar_casa_1() -> void:
	if zona.flags.get("casa_1", false):
		await Guion.correr("chaco/casa_1_otra_vez", self)
		return
	zona.bloqueado = true
	# Te sacan una silla: Rena se sienta al lado de la vecina; Oco y Santi, en el umbral.
	zona.rena.ir_a(marcas["silla_rena"])
	zona.oco.seguir_a = null
	zona.santi.seguir_a = null
	zona.oco.ir_a(Vector2(366, 178))
	zona.santi.ir_a(Vector2(386, 186))
	if zona.rena.position.distance_to(marcas["silla_rena"]) > 1.0:
		await zona.rena.llego
	zona.rena.position = marcas["silla_rena"]
	silla_rena = _silla(zona.rena.position)
	zona.rena.mirando = -1.0
	zona.rena.direccion = "derecha"
	zona.rena.pose = "sentado_banco_derecha"     # en la silla que le sacaron
	zona.oco.mirando = -1.0
	zona.santi.mirando = -1.0
	zona.duna.seguir_a = null
	zona.duna.ir_a(sombra_mas_cercana(Vector2(300, 190)))
	await Guion.correr("chaco/casa_1_antes", self)
	var confianza: int = await Silla.jugar(zona, "chaco/casa_1")
	zona.hora = minf(zona.hora + zona.MINUTOS_POR_CASA / 60.0, 13.0)
	zona.flags["casa_1"] = true
	zona.flags["casa_1_amiga"] = confianza >= Silla.AMIGA
	await Guion.correr("chaco/casa_1_despues", self, {"confianza": confianza, "amiga": confianza >= Silla.AMIGA})
	if confianza >= Silla.AMIGA:
		zona.llenar_termos()
	zona.rena.pose = ""
	zona.oco.seguir_a = zona.rena
	zona.santi.seguir_a = zona.oco
	zona.duna.seguir_a = zona.rena
	zona.guardar_progreso()
	zona.bloqueado = false
	zona.hud.set_objetivo(texto_objetivo())


## La silla que le sacan a Rena: la del arte, o una cajita.
func _silla(pos: Vector2) -> Node2D:
	var s := Sprite2D.new()
	var ruta := ARTE + "silla_plastico.png"
	if ResourceLoader.exists(ruta):
		s.texture = load(ruta)
		s.centered = false
		s.offset = Vector2(-s.texture.get_width() / 2.0, -s.texture.get_height() + 2)
		s.flip_h = true          # mira hacia la vecina
	s.position = pos - Vector2(0, 1)
	mundo.add_child(s)
	return s


# --- Oco, después de lo del teatro ------------------------------------------------------------

## `[oco_atras]`: después de que ella cuenta lo del teatro, Oco camina un poquito más atrás.
func oco_atras() -> void:
	zona.oco.distancia_seguir = 40.0
	zona.oco.velocidad = 115.0
	zona.flags["oco_triste"] = true


# --- Dibujo -------------------------------------------------------------------------

func _draw() -> void:
	if fondo:
		draw_texture(fondo, Vector2.ZERO)
	else:
		_dibujar_borrador()
	for s in sombras():
		if s.tipo == "elipse":
			draw_set_transform(s.c, 0.0, Vector2(1.0, s.ry / s.rx))
			draw_circle(Vector2.ZERO, s.rx, COLOR_SOMBRA)
			draw_set_transform(Vector2.ZERO)
		else:
			draw_colored_polygon(s.puntos, COLOR_SOMBRA)
	if fondo == null:
		for a in plano.arboles:
			var b := Vector2(a.base[0], a.base[1])
			draw_rect(Rect2(b - Vector2(3, 22), Vector2(6, 22)), Color(0.42, 0.28, 0.18))
			draw_circle(b - Vector2(0, 30), float(a.radio), Color(0.45, 0.55, 0.3))


## Sin el arte todavía: tierra colorada, casitas de ladrillo y galerías de chapa en cajas.
func _dibujar_borrador() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.82, 0.55, 0.36))
	draw_rect(Rect2(0, 0, 480, 60), Color(0.95, 0.9, 0.75))
	for c in plano.casas:
		var r := Rect2(c.x0, c.frente_y - c.alto, c.x1 - c.x0, c.alto)
		draw_rect(r, Color(0.78, 0.42, 0.28))
		draw_rect(Rect2(r.position - Vector2(4, 10), Vector2(r.size.x + 8, 12)), Color(0.6, 0.62, 0.64))
		draw_rect(Rect2(r.get_center().x - 7, c.frente_y - 24, 14, 24), Color(0.4, 0.26, 0.18))
	for g in plano.aleros:
		draw_rect(Rect2(g.x0, g.y0 - 40, g.x1 - g.x0, 8), Color(0.66, 0.68, 0.7))
		for x in [g.x0 + 2, (g.x0 + g.x1) / 2.0, g.x1 - 4]:
			draw_rect(Rect2(x, g.y0 - 32, 3, 32 + g.y1 - g.y0), Color(0.5, 0.34, 0.2))


# --- Bot ----------------------------------------------------------------------------

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	if numero == 1 and not z.flags.get("casa_1", false):
		await z.bot_foto("ch01_calle_1")
		z.tomar_agua()
		while z.sala_actual == self:
			if not z.bloqueado and not Dialogo.activo:
				z.click_en(Vector2(470, 200))
			await z.bot_esperar(0.6)
	elif numero == 2 and not z.flags.get("casa_1", false):
		await z.bot_foto("ch02_calle_2")
		z.click_en(vecina.position)
		while not z.flags.get("casa_1", false):
			await get_tree().process_frame
		await z.bot_esperar_libre()
		await z.bot_foto("ch04_despues_casa")
		while z.sala_actual == self:
			if not z.bloqueado and not Dialogo.activo:
				z.click_en(Vector2(10, 200))
			await z.bot_esperar(0.6)
	elif numero == 1:
		z.click_en(Vector2(58, 148))
		while not z.flags.get("fin_borrador", false):
			await get_tree().process_frame
	elif numero == 2:
		z.click_en(Vector2(10, 200))
