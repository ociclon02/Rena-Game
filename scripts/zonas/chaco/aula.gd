extends Sala
## El aula de las mujeres, a la hora de la siesta: colchonetas en el piso, calor, un ventilador de techo
## que no alcanza. Rena se acuesta en su colchoneta y por la ventana se escucha el truco del patio,
## con Oco gritando "¡Quiero retruco!" (truco o siesta, "nunca juntos"). Cierra Chaco 1.
## Plano: arte/escenarios/chaco/posiciones.json, clave "aula".

const ARTE := "res://arte/escenarios/chaco/"
const PLANO := {
	"limites": [24, 150, 432, 104],
	"capas": {},
	"marcas": {"entrada": [40, 248], "colchoneta_rena": [300, 200], "ventana": [380, 60], "ventilador": [220, 20]},
}

var plano := {}
var acostada := false
var _fondo: Texture2D = null
var _ventilador: Texture2D = null
var _t := 0.0
var _tamano_parada := Vector2.ZERO


func construir() -> void:
	plano = PLANO.duplicate(true)
	var ruta_json := ARTE + "posiciones.json"
	if FileAccess.file_exists(ruta_json):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta_json))
		if datos is Dictionary and datos.has("aula"):
			for k in datos.aula:
				plano[k] = datos.aula[k]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	if ResourceLoader.exists(ARTE + "colegio_aula.png"):
		_fondo = load(ARTE + "colegio_aula.png")
	if ResourceLoader.exists(ARTE + "aula_ventilador.png"):
		_ventilador = load(ARTE + "aula_ventilador.png")
	var capas: Dictionary = plano.get("capas", {})
	for nombre in capas:
		var ruta: String = ARTE + "capas/" + nombre + ".png"
		if ResourceLoader.exists(ruta):
			var c: Dictionary = capas[nombre]
			var s := Sprite2D.new()
			s.texture = load(ruta)
			s.centered = false
			s.position = Vector2(c.esquina[0], float(c.orden_y))
			s.offset = Vector2(0, c.esquina[1] - float(c.orden_y))
			mundo.add_child(s)
	var c := bloque(marcas.colchoneta_rena + Vector2(0, 4), Vector2(36, 16), Color(0, 0, 0, 0), "",
		Guion.texto("chaco/textos", "aula_colchoneta"), _acostarse)
	c.punto_llegada_relativo = Vector2(0, 8)
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, [{"tipo": "polvo", "rect": Rect2(300, 90, 90, 110)}])

func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	# El perro desconocido se queda afuera (en el aula no entra); Oco está en el truco.
	zona.hud.con_olfato = false


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	await Guion.correr("chaco/aula_entrar", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return "" if acostada else Guion.texto("chaco/textos", "objetivo_aula")


func objetivo_olfato() -> Variant:
	return null


func _acostarse() -> void:
	if acostada or zona.bloqueado:
		return
	acostada = true
	zona.bloqueado = true
	zona.hud.set_objetivo("")
	var r: Personaje = zona.rena
	_tamano_parada = r.tamano
	r.frenar()
	r.position = marcas.colchoneta_rena
	r.tamano = Vector2(_tamano_parada.y, _tamano_parada.x)   # acostada: se dibuja de costado, ojos cerrados
	r.queue_redraw()
	await get_tree().create_timer(0.6).timeout
	await Guion.correr("chaco/siesta", self)
	zona.cerrar_zona("cierre")


## `[afuera clave]`: algo que se escucha por la ventana (el texto `clave` de chaco/textos sube y se va).
func afuera(clave: String) -> void:
	var e := Ui.etiqueta(Guion.texto("chaco/textos", clave), 10, Color(1, 0.96, 0.85))
	e.add_theme_color_override("font_outline_color", Color(0.35, 0.15, 0.15))
	e.add_theme_constant_override("outline_size", 3)
	e.z_index = 60
	add_child(e)
	e.position = marcas.ventana + Vector2(-e.get_minimum_size().x / 2.0, -20)
	var tw := e.create_tween().set_parallel()
	tw.tween_property(e, "position:y", e.position.y - 22.0, 1.8).set_ease(Tween.EASE_OUT)
	tw.tween_property(e, "modulate:a", 0.0, 0.8).set_delay(1.2)
	tw.chain().tween_callback(e.queue_free)
	Sonido.efecto("click", -14.0)
	await get_tree().create_timer(1.3).timeout


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
	else:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.82, 0.8, 0.72))
		draw_rect(Rect2(0, 0, 480, 140), Color(0.8, 0.85, 0.75))
		draw_rect(Rect2(marcas.ventana.x - 30, marcas.ventana.y - 20, 60, 40), Color(1, 0.97, 0.85))
		for i in 6:
			draw_rect(Rect2(60 + (i % 3) * 120, 170 + (i / 3) * 44, 40, 18), Color(0.4, 0.55, 0.7))
		draw_rect(Rect2(marcas.colchoneta_rena.x - 20, marcas.colchoneta_rena.y - 6, 40, 18), Color(0.75, 0.45, 0.5))
	# El calor: las rayas de sol (pintadas en el fondo) titilan apenas.
	draw_rect(Rect2(marcas.ventana.x - 70, marcas.ventana.y, 110, 80), Color(1, 0.97, 0.8, 0.03 + 0.03 * sin(_t * 1.7)))
	# El ventilador de techo, que gira (y no alcanza).
	if _ventilador:
		var lado := _ventilador.get_height()
		var cuadros := maxi(1, _ventilador.get_width() / lado)
		var k := int(_t * 12.0) % cuadros
		draw_texture_rect_region(_ventilador, Rect2(marcas.ventilador, Vector2(lado, lado)), Rect2(k * lado, 0, lado, lado))


# --- Bot ---------------------------------------------------------------------------------------

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("ch08_aula")
	z.click_en(marcas.colchoneta_rena)
	while not acostada and is_inside_tree():
		await get_tree().process_frame
	await z.bot_esperar(1.0)
	await z.bot_foto("ch09_siesta")
	while not z.flags.get("carta_abierta", false) and is_inside_tree():
		await get_tree().process_frame
