extends Sala
## La habitación de Rena (provisoria). La pared de fotos tiene un marco por recuerdo, en el orden
## del juego; cada zona terminada pone su foto. La foto de la zona recién terminada aparece animada.

const MARCO := Vector2(28, 20)
const PARED_FOTOS := Rect2(126, 16, 228, 64)
const COLORES_FOTO := [
	Color(0.95, 0.72, 0.45), Color(0.9, 0.55, 0.5), Color(0.98, 0.85, 0.45), Color(0.6, 0.75, 0.55),
	Color(0.55, 0.65, 0.85), Color(0.95, 0.9, 0.75), Color(0.85, 0.6, 0.4), Color(0.45, 0.5, 0.75),
	Color(0.75, 0.6, 0.8), Color(0.6, 0.8, 0.8), Color(0.95, 0.65, 0.6), Color(1.0, 0.95, 0.85),
]

var puerta_rifas: Bloque
var puerta_facu: Bloque
var puerta_retiro: Bloque
var foto_animando := false
var _marcos := {}          ## id de zona -> posición del marco (abajo al centro)


func construir() -> void:
	limites = Rect2(30, 116, 420, 140)
	var ids := _recuerdos()
	for i in ids.size():
		var columna := i % 6
		var fila := i / 6
		var x := PARED_FOTOS.position.x + 16 + columna * 39
		var y := PARED_FOTOS.position.y + 26 + fila * 30
		_marcos[ids[i]] = Vector2(x, y)
		if ids[i] in Estado.datos.zonas_completadas and ids[i] != Juego.recien_completada:
			_poner_foto(ids[i], i)
	var cama := bloque(Vector2(80, 196), Vector2(78, 40), Color(0.95, 0.8, 0.55), "", "Cama", _cama)
	cama.punto_llegada_relativo = Vector2(48, -6)
	puerta_facu = bloque(Vector2(373, 112), Vector2(34, 64), Color(0.62, 0.45, 0.35), "CUMPLE", "El cumple de Facu", _ir_a.bind("facu"))
	puerta_facu.punto_llegada_relativo = Vector2(0, 12)
	puerta_rifas = bloque(Vector2(411, 112), Vector2(34, 64), Color(0.55, 0.4, 0.3), "RIFAS", "Las rifas", _ir_a.bind("rifas"))
	puerta_rifas.punto_llegada_relativo = Vector2(0, 12)
	puerta_retiro = bloque(Vector2(449, 112), Vector2(34, 64), Color(0.45, 0.55, 0.4), "RETIRO", "El retiro", _ir_a.bind("retiro"))
	puerta_retiro.punto_llegada_relativo = Vector2(0, 12)
	marcas = {
		"centro": Vector2(240, 190),
		"puerta_rifas": Vector2(411, 124),
		"puerta_facu": Vector2(373, 124),
		"puerta_retiro": Vector2(449, 124),
		"pared": Vector2(240, 124),
	}


func punto_entrada(desde: String) -> Vector2:
	var puertas := {"facu": 373, "rifas": 411, "retiro": 449}
	if puertas.has(desde):
		return Vector2(puertas[desde], 128)
	return Vector2(240, 200)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.duna.position = zona.rena.position + Vector2(-16, 6)
	zona.duna.seguir_a = zona.rena


func despues_de_entrar(_desde: String) -> void:
	var nueva := Juego.recien_completada
	if nueva != "" and _marcos.has(nueva):
		Juego.recien_completada = ""
		await _foto_nueva(nueva)


func texto_objetivo() -> String:
	return Guion.texto("cuarto/textos", "objetivo")


func objetivo_olfato() -> Variant:
	if not Estado.zona_completada("facu"):
		return puerta_facu.punto_llegada()
	if not Estado.zona_completada("rifas"):
		return puerta_rifas.punto_llegada()
	return puerta_retiro.punto_llegada()


# --- Fotos --------------------------------------------------------------------

func _recuerdos() -> Array:
	var ids := []
	for id in Calendario.APERTURA_ZONAS:
		if id != "prologo":
			ids.append(id)
	return ids


func _poner_foto(id: String, indice: int) -> Bloque:
	var titulo := Guion.texto("cuarto/textos", "foto_" + id)
	var foto := bloque(_marcos[id], MARCO - Vector2(4, 4), COLORES_FOTO[indice % COLORES_FOTO.size()], "",
			titulo, _mirar_foto.bind(id))
	foto.punto_llegada_relativo = Vector2(0, 124 - _marcos[id].y)
	# Si en la zona se sacó una foto de verdad (la del GM en el cumple), va esa, recortada al marco.
	var tex := Polaroid.cargar(id)
	if tex != null:
		var s := Sprite2D.new()
		s.texture = tex
		var lado := foto.tamano
		var alto_tex := float(tex.get_height())
		var ancho_recorte := alto_tex * lado.x / lado.y
		s.region_enabled = true
		s.region_rect = Rect2((tex.get_width() - ancho_recorte) / 2.0, 0, ancho_recorte, alto_tex)
		s.scale = Vector2.ONE * lado.y / alto_tex
		s.position = Vector2(0, -lado.y / 2.0)
		foto.add_child(s)
	return foto


func _foto_nueva(id: String) -> void:
	foto_animando = true
	zona.bloqueado = true
	await zona.get_tree().create_timer(0.5).timeout
	var foto := _poner_foto(id, _recuerdos().find(id))
	foto.scale = Vector2(2.2, 2.2)
	foto.modulate = Color(3, 3, 3, 0)
	var tw := foto.create_tween().set_parallel()
	tw.tween_property(foto, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(foto, "modulate", Color.WHITE, 0.7)
	Sonido.efecto("campanita", 0.0, 1.0, 0.0)
	await tw.finished
	Efectos.confeti(self, foto.position + Vector2(0, -10))
	zona.bloqueado = false
	await Guion.correr("cuarto/foto_nueva", self, {"zona": Guion.texto("cuarto/textos", "foto_" + id)})
	foto_animando = false


func _mirar_foto(id: String) -> void:
	var titulo := Guion.texto("cuarto/textos", "foto_" + id)
	var tex := Polaroid.cargar(id)
	var grande: Polaroid = Polaroid.mostrar(self, tex, titulo) if tex != null else null
	await Guion.correr("cuarto/mirar_foto", self, {"zona": titulo})
	if grande != null:
		grande.cerrar()


func _cama() -> void:
	await Guion.correr("cuarto/cama", self)


func _ir_a(id: String) -> void:
	zona.bloqueado = true
	await zona.fundir(1.0, 0.4)
	Juego.ir_a(id)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 116), Color(0.98, 0.88, 0.72))        # pared (cálida, amarilla)
	draw_rect(Rect2(0, 110, 480, 6), Color(0.85, 0.68, 0.5))          # zócalo
	draw_rect(Rect2(0, 116, 480, 154), Color(0.8, 0.62, 0.45))        # piso de madera
	for y in range(116, 271, 10):
		draw_line(Vector2(0, y), Vector2(480, y), Color(0, 0, 0, 0.05))
	draw_rect(Rect2(28, 26, 60, 50), Color(0.75, 0.88, 0.98))         # ventana
	draw_rect(Rect2(28, 26, 60, 50), Color(0.85, 0.68, 0.5), false, 2.0)
	draw_line(Vector2(58, 26), Vector2(58, 76), Color(0.85, 0.68, 0.5), 2.0)
	# La pared de fotos: un corcho con los marcos vacíos
	draw_rect(PARED_FOTOS, Color(0.82, 0.66, 0.46))
	draw_rect(PARED_FOTOS, Color(0.6, 0.45, 0.3), false, 2.0)
	for id in _marcos:
		var p: Vector2 = _marcos[id]
		draw_rect(Rect2(p - Vector2(MARCO.x / 2.0, MARCO.y), MARCO), Color(1, 1, 1, 0.25))
		draw_rect(Rect2(p - Vector2(MARCO.x / 2.0, MARCO.y), MARCO), Color(0.55, 0.4, 0.28, 0.6), false, 1.0)
