extends Sala
## Esa noche: el cuarto de la Rena de esa época. Está muy mal, en la cama. No ve a la jugadora (le habla
## y no la escucha). El perro desconocido sí: si la jugadora acaricia a Duna (o la lleva a la cama), se
## sube, se acuesta al lado y Rena se queda dormida. Y la jugadora y Duna entran en su sueño.
## Top-down, como el resto del juego. Textos: `sueno/noche_*`.

var cama: Bloque
var _bulto: Node2D
var _hablo := 0
var _durmiendo := false
var _t := 0.0


func construir() -> void:
	limites = Rect2(24, 128, 432, 124)
	cama = bloque(Vector2(352, 150), Vector2(80, 36), Color(0.55, 0.5, 0.75), "", zona_texto("nombre_rena_cama"), _tocar_cama)
	cama.punto_llegada_relativo = Vector2(-50, 10)
	_bulto = Node2D.new()
	_bulto.position = Vector2(352, 151)
	_bulto.draw.connect(_dibujar_bulto)
	mundo.add_child(_bulto)
	marcas = {"cama": Vector2(330, 152), "puerta": Vector2(60, 140)}


func zona_texto(clave: String) -> String:
	return Guion.texto("sueno/textos", clave)


func al_entrar(_desde: String) -> void:
	zona.hud.con_olfato = true
	zona.rena.visible = true
	zona.mover_a_sala(zona.duna, self)
	zona.duna.visible = true
	zona.duna.position = Vector2(70, 186)
	zona.duna.seguir_a = zona.rena


func al_salir() -> void:
	zona.duna.z_index = 0


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(60, 180)


func despues_de_entrar(_desde: String) -> void:
	await Guion.correr("sueno/noche_intro", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return zona_texto("objetivo_noche_duna" if _hablo > 0 else "objetivo_noche")


func objetivo_olfato() -> Variant:
	return zona.duna.position if _hablo > 0 else cama.position


func _process(delta: float) -> void:
	_t += delta
	_bulto.queue_redraw()


func _tocar_cama() -> void:
	if _durmiendo:
		return
	_hablo += 1
	await Guion.correr("sueno/noche_no_te_ve", self)
	zona.hud.set_objetivo(texto_objetivo())


func duna_acariciada() -> void:
	if _durmiendo:
		return
	_durmiendo = true
	zona.hud.set_objetivo("")
	await Guion.correr("sueno/noche_duna", self)


## `[acostar_duna]`: Duna se sube a la cama y se acuesta al lado.
func acostar_duna() -> void:
	var duna: Personaje = zona.duna
	duna.seguir_a = null
	duna.ir_a(Vector2(322, 164))
	await duna.llego
	duna.saltar()
	var tw := duna.create_tween()
	tw.tween_property(duna, "position", Vector2(322, 146), 0.35)
	await tw.finished
	duna.z_index = 1
	duna.mirando = 1.0
	duna.queue_redraw()


func _draw() -> void:
	# La pieza de noche: la luz de la ventana sobre el piso.
	draw_rect(Rect2(0, 0, 480, 270), Color(0.16, 0.15, 0.24))
	draw_rect(Rect2(0, 0, 480, 120), Color(0.22, 0.2, 0.32))
	draw_rect(Rect2(196, 22, 80, 64), Color(0.12, 0.14, 0.3))
	draw_circle(Vector2(256, 40), 9, Color(0.95, 0.93, 0.8))
	draw_colored_polygon(PackedVector2Array([Vector2(196, 120), Vector2(276, 120), Vector2(330, 250), Vector2(170, 250)]),
		Color(0.6, 0.65, 0.9, 0.1))
	draw_rect(Rect2(40, 110, 26, 40), Color(0.3, 0.25, 0.3))        # la puerta
	draw_rect(Rect2(440, 140, 24, 30), Color(0.35, 0.28, 0.3))      # la mesita



## Ella, tapada en la cama: un bulto que respira (y a veces tiembla).
func _dibujar_bulto() -> void:
	var b := _bulto
	var r := 1.0 + sin(_t * (1.2 if _durmiendo else 3.0)) * 0.05
	b.draw_set_transform(Vector2(18, -16), 0.0, Vector2(1.0, r))
	b.draw_circle(Vector2.ZERO, 15, Color(0.78, 0.74, 0.92))
	b.draw_set_transform(Vector2.ZERO)
	b.draw_circle(Vector2(-14, -22), 7, Color(0.98, 0.82, 0.7))
	b.draw_rect(Rect2(-20, -30, 12, 6), Color(0.36, 0.22, 0.14))
	if _durmiendo:
		b.draw_string(ThemeDB.fallback_font, Vector2(-6, -36 - fmod(_t * 6.0, 10.0)), "z",
			HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(1, 1, 1, 0.7))


func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("s02_noche")
	z.click_en(cama.position)
	await z.bot_esperar(0.5)
	await z.bot_esperar_libre()
	z.acariciar_duna()
	while z.sala_actual == self:
		await get_tree().process_frame
