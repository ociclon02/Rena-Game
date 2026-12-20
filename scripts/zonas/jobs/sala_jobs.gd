extends Sala
## Lo común de las salas de Jobs (el pool y el bowling): el fondo, las capas y las marcas salen de
## `arte/escenarios/jobs/posiciones.json` (clave = el nombre de la sala). Mientras no esté el arte, un
## plano provisorio en cajas, para poder jugar igual.

const ARTE := "res://arte/escenarios/jobs/"

var plano := {}
var _fondo: Texture2D = null


## `clave`: "pool" o "bowling". `provisorio`: el plano a usar si el arte no dice otra cosa.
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


## Un lugar para tocar (invisible: lo que se ve es el arte). Rena camina hasta `llegada` para usarlo.
func lugar(centro: Vector2, tam: Vector2, llegada: Vector2, clave_nombre: String, al_click: Callable) -> Bloque:
	var b := bloque(centro + Vector2(0, tam.y / 2.0), tam, Color(1, 1, 1, 0), "", Guion.texto("jobs/textos", clave_nombre), al_click)
	b.punto_llegada_relativo = llegada - b.position
	return b


## La huella en el piso del mueble `i` de la lista "obstaculos" del arte (o `si_no`, sin arte).
func obstaculo(i: int, si_no: Rect2) -> Rect2:
	var o: Array = plano.get("obstaculos", [])
	if i < o.size():
		return Rect2(o[i][0], o[i][1], o[i][2], o[i][3])
	return si_no


## Un punto al lado de `p`, hacia el centro de la pantalla (para que Oco no aparezca afuera).
func al_lado(p: Vector2) -> Vector2:
	return p + Vector2(22.0 if p.x < 240.0 else -22.0, -4.0)


## Trae a Oco a esta sala, siguiendo a Rena.
func traer_a_oco(donde: Vector2) -> void:
	var oco: Personaje = zona.oco
	zona.mover_a_sala(oco, self)
	oco.position = donde
	oco.objetivo = donde
	oco.pose = ""
	oco.seguir_a = zona.rena
	oco.visible = true


## Lo que hace el bot con un lugar: caminar hasta ahí y usarlo.
func bot_usar(b: Bloque) -> void:
	await zona.bot_esperar_libre()
	zona.rena.ir_a(b.punto_llegada())
	await zona.bot_esperar_quieta()
	await b.al_click.call()


## Una burbujita de Oco (por ejemplo, "primero el pool").
func dice_oco(clave: String) -> void:
	Efectos.burbuja(zona.oco, Guion.texto("jobs/textos", clave), 1.8, zona.oco.tamano.y)


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
		return
	# Provisorio: el techo con las franjas de colores, la pared y el piso.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.22, 0.22, 0.26))
	draw_rect(Rect2(0, 0, 480, 110), Color(0.12, 0.1, 0.14))
	var franjas := [Color(0.3, 0.75, 0.35), Color(0.9, 0.35, 0.35), Color(0.3, 0.4, 0.85)]
	for i in 3:
		var x := 60.0 + i * 120.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, 0), Vector2(x + 50, 0), Vector2(x + 150, 60), Vector2(x + 100, 60)]), franjas[i])
	draw_rect(Rect2(0, 60, 480, 50), Color(0.6, 0.2, 0.2) if plano.get("pared", "") != "naranja" else Color(0.9, 0.45, 0.2))
	draw_rect(Rect2(0, 104, 480, 3), Color(0.3, 0.6, 1.0))
	dibujar_provisorio()


## Lo que cada sala dibuja en cajas mientras no esté su arte.
func dibujar_provisorio() -> void:
	pass
