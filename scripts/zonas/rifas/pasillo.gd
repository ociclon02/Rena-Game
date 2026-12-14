extends Sala
## El pasillo de la facultad: el "hub" de la zona de las rifas.
## Oco y Duna siguen a Rena. Desde acá se entra al aula y a la biblioteca.

var puerta_aula: Bloque
var puerta_biblio: Bloque

func construir() -> void:
	limites = Rect2(20, 100, 440, 150)
	puerta_aula = bloque(Vector2(100, 92), Vector2(46, 62), Color(0.55, 0.4, 0.3), "AULA 12", "Aula 12", _entrar_aula)
	puerta_biblio = bloque(Vector2(240, 92), Vector2(46, 62), Color(0.42, 0.52, 0.38), "BIBLIO", "Biblioteca", _entrar_biblio)
	bloque(Vector2(380, 92), Vector2(46, 62), Color(0.62, 0.62, 0.62), "BUFFET", "Buffet (cerrado)", _buffet)
	var cartelera := bloque(Vector2(170, 66), Vector2(40, 26), Color(0.86, 0.74, 0.5), "", "Cartelera", _cartelera)
	cartelera.punto_llegada_relativo = Vector2(0, 38)
	var bebedero := bloque(Vector2(312, 98), Vector2(12, 16), Color(0.7, 0.8, 0.86), "", "Bebedero", _bebedero)
	bebedero.punto_llegada_relativo = Vector2(-14, 8)
	var ya_compro := personaje(Vector2(440, 170), Vector2(12, 22), Color(0.55, 0.72, 0.5), "El que ya compró", _ya_compro)
	ya_compro.punto_llegada_relativo = Vector2(-18, 2)
	ya_compro.mirando = -1.0
	marcas = {
		"centro": Vector2(240, 190),
		"salida": Vector2(470, 196),
	}


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 92), Color(0.82, 0.83, 0.88))          # pared
	draw_rect(Rect2(0, 86, 480, 6), Color(0.62, 0.62, 0.7))           # zócalo
	draw_rect(Rect2(0, 92, 480, 178), Color(0.88, 0.85, 0.78))        # piso
	for x in range(0, 481, 32):
		draw_line(Vector2(x, 92), Vector2(x, 270), Color(0, 0, 0, 0.05))
	for y in range(92, 271, 32):
		draw_line(Vector2(0, y), Vector2(480, y), Color(0, 0, 0, 0.05))
	for x in [30, 440]:
		draw_rect(Rect2(x - 14, 34, 28, 30), Color(0.7, 0.86, 0.96))   # ventanas
		draw_rect(Rect2(x - 14, 34, 28, 30), Color(0.5, 0.55, 0.65), false, 1.0)


func punto_entrada(desde: String) -> Vector2:
	match desde:
		"aula":
			return Vector2(100, 112)
		"biblioteca":
			return Vector2(240, 112)
	return Vector2(240, 190)


func al_entrar(desde: String) -> void:
	var oco_estaba_afuera: bool = zona.oco.get_parent() != mundo
	zona.mover_a_sala(zona.duna, self)
	zona.mover_a_sala(zona.oco, self)
	zona.oco.visible = true
	if oco_estaba_afuera and desde == "aula":
		# Oco había entrado al aula a distraer al profe: sale con Rena.
		zona.oco.position = zona.rena.position + Vector2(22, 4)
	if desde == "inicio" or desde == "continuar":
		zona.duna.position = Vector2(216, 200)
		zona.oco.position = Vector2(268, 196)
	elif desde == "biblioteca":
		zona.duna.position = zona.rena.position + Vector2(-14, 8)
	zona.duna.seguir_a = zona.rena
	zona.oco.seguir_a = zona.duna


func despues_de_entrar(desde: String) -> void:
	match desde:
		"inicio", "continuar":
			if not zona.flags.get("intro", false):
				await _intro()
		"aula":
			if zona.flags.get("aula_completa", false) and not zona.flags.get("reaccion_aula", false):
				zona.flags["reaccion_aula"] = true
				await Guion.correr("rifas/vuelta_del_aula", self, {"atrapada": zona.stats["atrapada"]})
		"biblioteca":
			if zona.flags.get("biblio_completa", false) and not zona.flags.get("reaccion_biblio", false):
				zona.flags["reaccion_biblio"] = true
				await Guion.correr("rifas/vuelta_de_la_biblio", self)
	hud_objetivo()
	zona.comprobar_fin()


func hud_objetivo() -> void:
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	if zona.flags.get("aula_completa", false) and zona.flags.get("biblio_completa", false):
		return Guion.texto("rifas/textos", "objetivo_pasillo_listo")
	return Guion.texto("rifas/textos", "objetivo_pasillo")


func objetivo_olfato() -> Variant:
	if not zona.flags.get("aula_completa", false):
		return puerta_aula.punto_llegada()
	if not zona.flags.get("biblio_completa", false):
		return puerta_biblio.punto_llegada()
	return zona.oco.position


# --- Escenas ------------------------------------------------------------------

func _intro() -> void:
	await Guion.correr("rifas/intro", self)


func _entrar_aula() -> void:
	if zona.flags.get("aula_completa", false):
		await Guion.correr("rifas/aula_ya_completa", self)
		return
	if not zona.flags.get("aula_tuto", false):
		zona.flags["aula_tuto"] = true
		await Guion.correr("rifas/aula_explicacion", self)
	zona.duna.seguir_a = null
	zona.oco.seguir_a = null
	zona.duna.ir_a(Vector2(76, 118))
	zona.oco.ir_a(Vector2(128, 114))
	zona.cambiar_sala("aula", "pasillo")


func _entrar_biblio() -> void:
	if zona.flags.get("biblio_completa", false):
		await Guion.correr("rifas/biblio_ya_completa", self)
		return
	if not zona.flags.get("biblio_tuto", false):
		zona.flags["biblio_tuto"] = true
		await Guion.correr("rifas/biblio_explicacion", self)
	zona.oco.seguir_a = null
	zona.oco.ir_a(Vector2(270, 112))
	zona.cambiar_sala("biblioteca", "pasillo")


func _buffet() -> void:
	await Guion.correr("rifas/buffet", self)


func _cartelera() -> void:
	await Guion.correr("rifas/cartelera", self)


func _bebedero() -> void:
	await Guion.correr("rifas/bebedero", self)


func _ya_compro() -> void:
	var quien: Personaje = null
	for c in clickeables:
		if c is Personaje and c.nombre == "El que ya compró":
			quien = c
	Efectos.burbuja(quien, Guion.siguiente("rifas/ya_compro"), 1.8, quien.tamano.y)
