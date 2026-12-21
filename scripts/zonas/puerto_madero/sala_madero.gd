extends Sala
## Lo común de las salas de Puerto Madero (el dique y la costanera): el fondo, las capas y las marcas salen
## de `arte/escenarios/puerto_madero/posiciones.json` (clave = el nombre de la sala). Mientras no esté el
## arte, un plano provisorio. También: el ramo en la espalda de Oco y sus nubecitas de pensamiento.

const ARTE := "res://arte/escenarios/puerto_madero/"
const Ramo := preload("res://scripts/zonas/puerto_madero/ramo.gd")
const Pensamiento := preload("res://scripts/zonas/puerto_madero/pensamiento.gd")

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
	return Guion.texto("puerto_madero/textos", clave)


## Un lugar para tocar (invisible: lo que se ve es el arte).
func lugar(centro: Vector2, tam: Vector2, llegada: Vector2, clave_nombre: String, al_click: Callable) -> Bloque:
	var b := bloque(centro + Vector2(0, tam.y / 2.0), tam, Color(1, 1, 1, 0), "", texto(clave_nombre), al_click)
	b.punto_llegada_relativo = llegada - b.position
	return b


## El ramo en la espalda de Oco (lo crea una vez y lo devuelve).
func ramo_de_oco() -> Node2D:
	var oco: Personaje = zona.oco
	for h in oco.get_children():
		if h is Ramo:
			return h
	var r := Ramo.new()
	oco.add_child(r)
	return r


## Una nubecita de pensamiento sobre Oco.
func piensa_oco(t: String, segundos := 2.2) -> void:
	# Más arriba que los globitos de lo que dice (que van justo arriba de la cabeza): no se pisan.
	Pensamiento.mostrar(zona.oco, t, segundos, 84.0)


func traer_a_oco(donde: Vector2) -> void:
	var oco: Personaje = zona.oco
	zona.mover_a_sala(oco, self)
	oco.position = donde
	oco.objetivo = donde
	oco.pose = ""
	oco.seguir_a = zona.rena
	oco.visible = true


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
		return
	# Provisorio: cielo de noche, la otra orilla con edificios, el agua y la vereda.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.05, 0.06, 0.14))
	for i in 14:
		var x := 8.0 + i * 34.0
		var alto := 50.0 + float((i * 37) % 60)
		draw_rect(Rect2(x, 118 - alto, 24, alto), Color(0.12, 0.13, 0.22))
		for v in int(alto / 8.0):
			if (i + v) % 3 != 0:
				draw_rect(Rect2(x + 4 + (v % 2) * 10, 122 - alto + v * 8, 4, 3), Color(1, 0.85, 0.5, 0.7))
	draw_rect(Rect2(0, 118, 480, 56), Color(0.04, 0.07, 0.16))
	draw_rect(Rect2(0, 174, 480, 4), Color(0.6, 0.62, 0.68))
	draw_rect(Rect2(0, 178, 480, 92), Color(0.24, 0.23, 0.27))
	dibujar_provisorio()


func dibujar_provisorio() -> void:
	pass
