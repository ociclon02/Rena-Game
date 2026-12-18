extends Sala
## El buffet. El del buffet compra tres rifas… si le conseguís un destapador (se le perdió y tiene
## cuarenta Cocas cerradas). Es el final de la cadena de trueques:
##   grupo de estudio → resaltador → fotocopiadora → destapador → buffet → medialuna.
## La medialuna se la podés dar al que tiene hambre en el patio (compra dos) o a Oco (+30 segundos).
## En la fila hay dos más a los que se les vende al paso (están quietos: es fácil).

var buffetero: Personaje
var fila: Array = []
var salida: Bloque


func construir() -> void:
	limites = Rect2(30, 120, 420, 132)
	bloque(Vector2(240, 128), Vector2(300, 26), Color(0.62, 0.45, 0.32), "", "")       # el mostrador
	buffetero = personaje(Vector2(240, 104), Vector2(14, 24), Color(0.95, 0.95, 0.95), "El del buffet", _buffetero)
	buffetero.punto_llegada_relativo = Vector2(0, 40)
	var vitrina := bloque(Vector2(330, 126), Vector2(50, 14), Color(0.85, 0.92, 0.95), "", "Las medialunas", _vitrina)
	vitrina.punto_llegada_relativo = Vector2(0, 18)
	var lugares := [Vector2(200, 170), Vector2(176, 186)]
	var colores := [Color(0.75, 0.55, 0.45), Color(0.5, 0.6, 0.8)]
	for i in lugares.size():
		var c := personaje(lugares[i], Vector2(12, 21), colores[i], Guion.texto("rifas/textos", "cliente_fila"))
		c.clickeable = true
		c.al_click = _tocar_de_la_fila.bind(c)
		c.punto_llegada_relativo = Vector2(-16, 2)
		c.mirando = 1.0
		clickeables.append(c)
		fila.append(c)
	# Mesas
	for m in [Vector2(100, 210), Vector2(380, 214)]:
		bloque(m, Vector2(40, 14), Color(0.7, 0.55, 0.4), "", "")
	salida = bloque(Vector2(240, 270), Vector2(70, 10), Color(0.5, 0.38, 0.3), "SALIR", "Volver al patio", _salir)
	salida.punto_llegada_relativo = Vector2(0, -16)
	marcas = {"puerta": Vector2(240, 250), "mostrador": Vector2(240, 150)}


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(240, 246)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.mover_a_sala(zona.oco, self)
	zona.duna.position = Vector2(222, 252)
	zona.oco.position = Vector2(262, 250)
	zona.duna.seguir_a = zona.rena
	zona.oco.seguir_a = zona.duna


func texto_objetivo() -> String:
	return Guion.texto("rifas/textos", "objetivo_buffet")


func objetivo_olfato() -> Variant:
	if not zona.flags.get("buffet_completo", false):
		return buffetero.punto_llegada()
	for c in fila:
		if not c.get_meta("compro", false):
			return c.punto_llegada()
	return salida.punto_llegada()


## Al volver de una partida guardada.
func restaurar() -> void:
	if zona.flags.get("buffet_completo", false):
		zona._mostrar_rifa(buffetero)


func _buffetero() -> void:
	var f: Dictionary = zona.flags
	if f.get("buffet_completo", false):
		Efectos.burbuja(buffetero, Guion.siguiente("rifas/buffet_despues"), 1.8, buffetero.tamano.y)
	elif "destapador" in zona.bolsillo:
		await Guion.correr("rifas/buffet_destapador", self)
	elif not f.get("pedido_buffet", false):
		await Guion.correr("rifas/buffet_pedido", self)
	else:
		await Guion.correr("rifas/buffet_esperando", self)


## `[buffet_compra]`: el destapador por tres rifas, y de yapa una medialuna.
func buffet_compra() -> void:
	zona.flags["buffet_completo"] = true
	zona.sacar_del_bolsillo("destapador")
	zona.vender(buffetero, 3)
	zona._mostrar_rifa(buffetero)
	zona.guardar_en_bolsillo("medialuna")


func _vitrina() -> void:
	await Guion.correr("rifas/vitrina", self)


func _tocar_de_la_fila(c: Personaje) -> void:
	if c.get_meta("compro", false):
		Efectos.burbuja(c, Guion.texto("rifas/textos", "cliente_ya_compro"), 1.4, c.tamano.y)
		return
	if c.get_meta("ocupado", false):
		return
	c.set_meta("ocupado", true)
	var n: int = await zona.venta_al_paso(c, "normal")
	c.set_meta("ocupado", false)
	if n > 0:
		c.set_meta("compro", true)
		zona._mostrar_rifa(c)


func _salir() -> void:
	zona.cambiar_sala("patio", "buffet")


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 120), Color(0.95, 0.88, 0.75))          # pared
	draw_rect(Rect2(0, 114, 480, 6), Color(0.75, 0.6, 0.45))
	draw_rect(Rect2(0, 120, 480, 150), Color(0.8, 0.7, 0.58))          # piso
	for x in range(0, 481, 24):
		draw_line(Vector2(x, 120), Vector2(x, 270), Color(0, 0, 0, 0.05))
	# La pizarra de precios
	draw_rect(Rect2(150, 40, 90, 56), Color(0.22, 0.3, 0.25))
	for i in 4:
		draw_line(Vector2(158, 52 + i * 12), Vector2(230 - (i % 2) * 20, 52 + i * 12), Color(0.9, 0.9, 0.85, 0.7), 1.0)
	# La heladera con las cuarenta Cocas cerradas
	draw_rect(Rect2(370, 30, 50, 84), Color(0.85, 0.2, 0.2))
	for y in range(40, 108, 12):
		for x in range(376, 416, 8):
			draw_rect(Rect2(x, y, 5, 9), Color(0.25, 0.12, 0.1))
