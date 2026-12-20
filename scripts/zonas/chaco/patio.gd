extends Sala
## El patio del colegio, después del almuerzo: el rato de relax. Unos juegan al truco bajo la galería;
## otros duermen la siesta en las aulas. Lo real (Oco, 19/12): truco o siesta, "nunca juntos": Oco y
## Rena nunca pasaban ese rato juntos.
##
## El juego: la jugadora elige (la mesa del truco o la puerta del aula de las mujeres) y Oco se va a lo
## otro. Truco: una mano mano a mano con Santi (`truco.gd`) y se cierra Chaco 1. Siesta: el aula
## (`aula.gd`), y por la ventana se lo escucha a Oco en el truco.
## El mástil queda plantado acá para Chaco 2.
## Plano: arte/escenarios/chaco/posiciones.json, clave "patio" (si no está, usa el de abajo).

const ARTE := "res://arte/escenarios/chaco/"
const PLANO := {
	"limites": [16, 128, 448, 132],
	"capas": {},
	"marcas": {"entrada": [24, 220], "puerta_mujeres": [170, 142], "puerta_varones": [400, 142],
		"ventana_mujeres": [215, 104], "mesa_truco": [340, 186], "asiento_1": [318, 160],
		"asiento_2": [344, 160], "asiento_3": [370, 160], "mastil": [90, 215]},
	"sombras": [[0, 120, 480, 150]],
}

var plano := {}
var eligio := ""                         ## "", "truco" o "siesta"
var _fondo: Texture2D = null


func construir() -> void:
	plano = PLANO.duplicate(true)
	var ruta_json := ARTE + "posiciones.json"
	if FileAccess.file_exists(ruta_json):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ruta_json))
		if datos is Dictionary and datos.has("patio"):
			for k in datos.patio:
				plano[k] = datos.patio[k]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	if ResourceLoader.exists(ARTE + "colegio_patio.png"):
		_fondo = load(ARTE + "colegio_patio.png")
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
	var t := func(k: String) -> String: return Guion.texto("chaco/textos", k)
	var invisible := Color(0, 0, 0, 0)
	var mesa := bloque(marcas.mesa_truco + Vector2(0, -14), Vector2(70, 22), invisible, "", t.call("patio_mesa"), _elegir.bind("truco"))
	mesa.punto_llegada_relativo = Vector2(0, 14)
	var aula := bloque(marcas.puerta_mujeres + Vector2(0, -8), Vector2(30, 34), invisible, "", t.call("patio_aula_mujeres"), _elegir.bind("siesta"))
	aula.punto_llegada_relativo = Vector2(0, 8)
	var varones := bloque(marcas.puerta_varones + Vector2(0, -8), Vector2(30, 34), invisible, "", t.call("patio_aula_varones"),
		func() -> void: Guion.correr("chaco/patio_varones", self))
	varones.punto_llegada_relativo = Vector2(0, 8)
	var mastil := bloque(marcas.mastil + Vector2(0, -6), Vector2(18, 14), invisible, "", t.call("patio_mastil"),
		func() -> void: Guion.correr("chaco/patio_mastil", self))
	mastil.punto_llegada_relativo = Vector2(14, 6)


func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	for p in [zona.duna, zona.oco, zona.santi]:
		zona.mover_a_sala(p, self)
		p.visible = true
		p.pose = ""
	zona.duna.seguir_a = zona.rena
	zona.duna.position = marcas.entrada + Vector2(-6, 14)
	zona.oco.seguir_a = null
	zona.oco.position = marcas.entrada + Vector2(26, -6)
	zona.oco.distancia_seguir = 22.0
	zona.oco.velocidad = 140.0
	# Santi ya está sentado a la mesa, mezclando (la mesa le tapa las piernas).
	zona.santi.seguir_a = null
	zona.santi.position = marcas.asiento_3
	zona.santi.direccion = "abajo"
	zona.santi.mirando = 0.0
	zona.hud.ocultar_contador()   # el contador de platos era de la cocina


func punto_entrada(desde: String) -> Vector2:
	if desde == "aula":
		return marcas.puerta_mujeres
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("patio_llegada", false):
		zona.flags["patio_llegada"] = true
		await Guion.correr("chaco/patio_llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return Guion.texto("chaco/textos", "objetivo_patio") if eligio == "" else ""


func objetivo_olfato() -> Variant:
	return marcas.mesa_truco if eligio == "" else null


# --- Truco o siesta: Oco siempre en lo otro ----------------------------------------------------

func _elegir(que: String) -> void:
	if eligio != "" or zona.bloqueado:
		return
	eligio = que
	zona.hud.set_objetivo("")
	zona.bloqueado = true
	if que == "truco":
		await Guion.correr("chaco/truco_antes", self)
		var gano: bool = await Truco.jugar(zona)
		zona.flags["truco_ganado"] = gano
		await Guion.correr("chaco/truco_despues", self, {"gano": gano})
		zona.flags["relax"] = "truco"
		zona.cerrar_zona("cierre")
	else:
		await Guion.correr("chaco/siesta_antes", self)
		zona.flags["relax"] = "siesta"
		await zona.cambiar_sala("aula", "patio")


## `[oco_a_dormir]`: Oco se va al aula de los varones (y no vuelve).
func oco_a_dormir() -> void:
	zona.oco.ir_a(marcas.puerta_varones)
	await zona.oco.llego
	var tw: Tween = zona.oco.create_tween()
	tw.tween_property(zona.oco, "modulate:a", 0.0, 0.3)
	await tw.finished
	zona.oco.visible = false
	zona.oco.modulate.a = 1.0


## `[oco_al_truco]`: Oco se sienta a la mesa del truco, al lado de Santi.
func oco_al_truco() -> void:
	zona.oco.ir_a(marcas.asiento_2)
	await zona.oco.llego
	zona.oco.direccion = "abajo"
	zona.oco.mirando = 0.0


## `[rena_a_la_mesa]`: Rena se acerca a la mesa (de frente a Santi).
func rena_a_la_mesa() -> void:
	zona.rena.ir_a(marcas.mesa_truco)
	await zona.rena.llego
	zona.rena.direccion = "arriba"


## `[rena_a_la_puerta]`
func rena_a_la_puerta() -> void:
	zona.rena.ir_a(marcas.puerta_mujeres)
	await zona.rena.llego
	zona.rena.direccion = "arriba"


# --- Dibujo ------------------------------------------------------------------------------------

func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
		return
	# Sin arte todavía: cajas.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.93, 0.8, 0.6))
	draw_rect(Rect2(0, 0, 480, 120), Color(0.85, 0.72, 0.6))
	for s in plano.sombras:
		draw_rect(Rect2(s[0], s[1], s[2] - s[0], s[3] - s[1]), Color(0.32, 0.12, 0.06, 0.25))
	draw_rect(Rect2(marcas.puerta_mujeres.x - 14, 80, 28, 40), Color(0.5, 0.35, 0.3))
	draw_rect(Rect2(marcas.puerta_varones.x - 14, 80, 28, 40), Color(0.5, 0.35, 0.3))
	draw_rect(Rect2(marcas.ventana_mujeres.x - 14, 88, 28, 18), Color(0.6, 0.75, 0.85))
	draw_rect(Rect2(marcas.mesa_truco.x - 35, marcas.mesa_truco.y - 26, 70, 22), Color(0.95, 0.95, 0.92))
	draw_rect(Rect2(marcas.mastil.x - 1, marcas.mastil.y - 90, 2, 90), Color(0.6, 0.6, 0.6))
	draw_rect(Rect2(marcas.mastil.x + 1, marcas.mastil.y - 90, 18, 12), Color(0.55, 0.75, 0.95))


# --- Bot ---------------------------------------------------------------------------------------

## El bot elige según `--relax=siesta` (por defecto, truco).
func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("ch07_patio")
	var que := "truco"
	for a in OS.get_cmdline_user_args():
		if a == "--relax=siesta":
			que = "siesta"
	var destino: Vector2 = marcas.mesa_truco if que == "truco" else marcas.puerta_mujeres
	z.click_en(destino + Vector2(0, -12))
	while eligio == "" and is_inside_tree():
		await get_tree().process_frame
	if que == "truco":
		while not z.flags.get("carta_abierta", false) and is_inside_tree():
			await get_tree().process_frame
