extends Sala
## Lo común de las salas de Areco (la calle y el taller): el fondo, las capas y las marcas salen de
## `arte/escenarios/areco/posiciones.json` (clave = el nombre de la sala). Mientras no esté el arte, un plano
## provisorio.

const ARTE := "res://arte/escenarios/areco/"

var plano := {}
var _fondo: Texture2D = null


func cargar(clave: String, provisorio: Dictionary) -> void:
	plano = provisorio.duplicate(true)
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
		if datos is Dictionary and datos.has(clave):
			for k in datos[clave]:
				if k == "marcas":
					for m in datos[clave].marcas:
						plano.marcas[m] = datos[clave].marcas[m]
				else:
					plano[k] = datos[clave][k]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	if ResourceLoader.exists(ARTE + clave + ".png"):
		_fondo = load(ARTE + clave + ".png")
	for nombre in plano.get("capas", {}):
		var ruta: String = ARTE + "capas/" + nombre + ".png"
		if ResourceLoader.exists(ruta):
			var c: Dictionary = plano.capas[nombre]
			var s := Sprite2D.new()
			s.texture = load(ruta)
			s.centered = false
			s.position = Vector2(c.esquina[0], float(c.orden_y))
			s.offset = Vector2(0, c.esquina[1] - float(c.orden_y))
			mundo.add_child(s)


func texto(clave: String) -> String:
	return Guion.texto("areco/textos", clave)


## Un lugar para tocar (invisible: lo que se ve es el arte).
func lugar(centro: Vector2, tam: Vector2, llegada: Vector2, clave_nombre: String, al_click: Callable) -> Bloque:
	var b := bloque(centro + Vector2(0, tam.y / 2.0), tam, Color(1, 1, 1, 0), "", texto(clave_nombre), al_click)
	b.punto_llegada_relativo = llegada - b.position
	return b


func traer_a_oco(donde: Vector2) -> void:
	var oco: Personaje = zona.oco
	zona.mover_a_sala(oco, self)
	oco.position = donde
	oco.objetivo = donde
	oco.pose = ""
	oco.seguir_a = zona.rena
	oco.visible = true


## Que nadie se meta adentro de un tronco, un farol o el atril (`obstaculos` del arte).
func fuera_de_obstaculos(p: Personaje) -> void:
	for o in plano.get("obstaculos", []):
		var r := Rect2(o[0], o[1], o[2], o[3])
		if r.has_point(p.position):
			p.position.y = r.end.y + 0.5
			if r.has_point(Vector2(p.objetivo.x, r.end.y - 1.0)) and p.objetivo.y < p.position.y:
				p.objetivo.y = p.position.y


## Lo que hace el bot con un lugar: caminar hasta ahí y usarlo.
func bot_usar(b: Bloque) -> void:
	await zona.bot_esperar_libre()
	zona.rena.ir_a(b.punto_llegada())
	await zona.bot_esperar_quieta()
	await b.al_click.call()


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
		return
	# Provisorio: pared de ladrillo y piso.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.62, 0.32, 0.22))
	for y in range(0, 180, 8):
		var corrido := 0 if (y / 8) % 2 == 0 else 10
		for x in range(-20 + corrido, 480, 20):
			draw_rect(Rect2(x + 1, y + 1, 18, 6), Color(0.7, 0.38, 0.26))
	draw_rect(Rect2(0, 180, 480, 90), Color(0.55, 0.5, 0.45))
	dibujar_provisorio()


func dibujar_provisorio() -> void:
	pass
