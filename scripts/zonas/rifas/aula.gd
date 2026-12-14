extends Sala
## Aula 12, en plena clase. Sigilo "light":
## mientras el profe escribe, Rena se mueve; si la ve moviéndose, la agarra.
## Que te agarren no es castigo: el profe termina comprando una rifa.

enum { ESCRIBIENDO, AVISO, MIRANDO }

const LINEA_SEGURA := 236.0          ## de esta línea para abajo (cerca de la puerta) el profe no ve
const CENTRO_PROFE := 240.0
const PIZARRON := Rect2(150, 30, 180, 46)

const FRASES_ALUMNOS := [
	"¿Una rifa? Dale, total no entiendo nada de esto.",
	"Tomá. Pero no le digas al profe.",
	"¿Qué se gana? …Bueno, no importa, dale.",
	"Me salvaste de dormirme.",
	"Si gano, te invito un café. Mentira.",
]
const FRASES_PROFE := [
	"¿Otra vez usted? Ya le compré, eh.",
	"Señorita, la integral no se va a resolver sola.",
	"Si se mueve una vez más, le tomo lista.",
	"Haga lo que quiera. Yo ya me rendí.",
]

var profe: Personaje
var alumnos: Array = []
var vendidos := {}
var estado := ESCRIBIENDO
var profe_compro := false
var terminado := false

var _t_estado := 3.0
var _t := 0.0
var _atrapando := false
var _aviso: Node2D
var _tizas: Array = []
var _cursor_tiza := Vector2(158, 38)
var _t_tiza := 0.0


func construir() -> void:
	limites = Rect2(30, 96, 420, 160)
	profe = personaje(Vector2(CENTRO_PROFE, 86), Vector2(14, 24), Color(0.42, 0.42, 0.48), "Profe de Análisis")
	profe.de_espaldas = true
	var mesas := [
		Vector2(110, 150), Vector2(240, 150), Vector2(370, 150),
		Vector2(110, 205), Vector2(240, 205), Vector2(370, 205),
	]
	var colores := [
		Color(0.85, 0.6, 0.35), Color(0.5, 0.7, 0.75), Color(0.7, 0.55, 0.8),
		Color(0.6, 0.75, 0.45), Color(0.9, 0.7, 0.5),
	]
	var k := 0
	for i in mesas.size():
		var m: Vector2 = mesas[i]
		if i != 4:   # la mesa del medio de atrás está vacía
			var alumno := personaje(m + Vector2(0, -3), Vector2(12, 20), colores[k], "Alumno", _vender_a.bind(k))
			alumno.punto_llegada_relativo = Vector2(0, 19)
			alumnos.append(alumno)
			k += 1
		bloque(m + Vector2(0, 6), Vector2(36, 14), Color(0.62, 0.46, 0.3))
	var salir := bloque(Vector2(240, 270), Vector2(70, 10), Color(0.5, 0.38, 0.3), "SALIR", "Volver al pasillo", _salir)
	salir.punto_llegada_relativo = Vector2(0, -16)


func punto_entrada(_desde: String) -> Vector2:
	return Vector2(240, 246)


func al_entrar(_desde: String) -> void:
	if not terminado:
		_cambiar(ESCRIBIENDO)
		_t_estado = 3.5   # un respiro al entrar


func al_salir() -> void:
	Efectos.liberar(_aviso)


func texto_objetivo() -> String:
	if terminado:
		return "¡Listo! Volvé al pasillo."
	return "Vendele a los alumnos. Cuando el profe se da vuelta: ¡quieta!"


func objetivo_olfato() -> Variant:
	var rena: Personaje = zona.rena
	var mejor = null
	for alumno in alumnos:
		if vendidos.has(alumno):
			continue
		var p: Vector2 = alumno.punto_llegada()
		if mejor == null or rena.position.distance_to(p) < rena.position.distance_to(mejor):
			mejor = p
	if mejor == null:
		return Vector2(240, 254)
	return mejor


func ocupado() -> bool:
	return _atrapando or terminado


# --- El ciclo del profe -------------------------------------------------------

func _process(delta: float) -> void:
	_t += delta
	if terminado or _atrapando or Dialogo.activo or zona.bloqueado:
		return
	_t_estado -= delta
	match estado:
		ESCRIBIENDO:
			profe.position.x = CENTRO_PROFE + sin(_t * 14.0)
			_t_tiza -= delta
			if _t_tiza <= 0.0:
				_t_tiza = 0.1
				_escribir_tiza()
			if _t_estado <= 0.0:
				_cambiar(AVISO)
		AVISO:
			profe.position.x = CENTRO_PROFE + randf_range(-1.5, 1.5)
			if _t_estado <= 0.0:
				_cambiar(MIRANDO)
		MIRANDO:
			var rena: Personaje = zona.rena
			if rena.moviendose and rena.position.y < LINEA_SEGURA:
				_atrapar()
			elif _t_estado <= 0.0:
				_cambiar(ESCRIBIENDO)


func _cambiar(nuevo: int) -> void:
	estado = nuevo
	Efectos.liberar(_aviso)
	profe.position.x = CENTRO_PROFE
	match nuevo:
		ESCRIBIENDO:
			_t_estado = randf_range(2.2, 4.0)
			profe.de_espaldas = true
		AVISO:
			_t_estado = 0.9
			_aviso = Efectos.burbuja(profe, "!", 0.0, profe.tamano.y)
		MIRANDO:
			_t_estado = randf_range(1.6, 2.6)
			profe.de_espaldas = false
	queue_redraw()


func _escribir_tiza() -> void:
	var siguiente := _cursor_tiza + Vector2(randf_range(2, 6), randf_range(-3, 3))
	siguiente.y = clampf(siguiente.y, _cursor_tiza.y - 3, _cursor_tiza.y + 3)
	if siguiente.x > PIZARRON.end.x - 8:
		_cursor_tiza = Vector2(PIZARRON.position.x + 8, _cursor_tiza.y + 10)
		if _cursor_tiza.y > PIZARRON.end.y - 6:
			_tizas.clear()   # pizarrón lleno: lo borra
			_cursor_tiza = Vector2(PIZARRON.position.x + 8, PIZARRON.position.y + 8)
		queue_redraw()
		return
	_tizas.append([_cursor_tiza, siguiente])
	_cursor_tiza = siguiente
	queue_redraw()


func _atrapar() -> void:
	_atrapando = true
	var rena: Personaje = zona.rena
	rena.frenar()
	zona.stats["atrapada"] += 1
	var veces: int = zona.stats["atrapada"]
	Efectos.temblor(zona, 4.0, 0.3)
	Efectos.burbuja(profe, "¡!", 0.8, profe.tamano.y)
	await get_tree().create_timer(0.45).timeout
	if not profe_compro:
		await Dialogo.decir("Profe", "¡Señorita! ¿Usted está en esta comisión?")
		var i := await Dialogo.elegir(["Sí, obvio.", "Más o menos.", "Vendo rifas."])
		match i:
			0:
				await Dialogo.decir("Profe", "No la vi nunca en mi vida.")
			1:
				await Dialogo.decir("Profe", "¿Más o menos? Eso no existe.")
			2:
				await Dialogo.decir("Profe", "…¿Rifas?")
		await Dialogo.decir("Rena", "Son para una misión en Chaco.")
		await Dialogo.decir("Profe", "…")
		await Dialogo.decir("Profe", "Bueno. Deme una. Y siéntese, que esto entra en el parcial.")
		profe_compro = true
		zona.vender(profe)
	else:
		await Dialogo.decir("Profe", FRASES_PROFE[mini(veces - 2, FRASES_PROFE.size() - 1)])
	_cambiar(ESCRIBIENDO)
	_t_estado = 3.0
	_atrapando = false


# --- Ventas -------------------------------------------------------------------

func _vender_a(indice: int) -> void:
	var alumno: Personaje = alumnos[indice]
	if vendidos.has(alumno):
		Efectos.burbuja(alumno, "Ya te compré, gracias.", 1.5, alumno.tamano.y)
		return
	vendidos[alumno] = true
	zona.vender(alumno)
	Efectos.burbuja(alumno, FRASES_ALUMNOS[indice], 2.2, alumno.tamano.y)
	var rifa := Bloque.new()
	rifa.tamano = Vector2(7, 4)
	rifa.color = Color(1.0, 0.85, 0.3)
	rifa.position = Vector2(8, -alumno.tamano.y + 2)
	alumno.add_child(rifa)
	if vendidos.size() == alumnos.size():
		_final()


func _final() -> void:
	terminado = true
	Efectos.liberar(_aviso)
	await get_tree().create_timer(1.2).timeout
	while Dialogo.activo:
		await get_tree().process_frame
	profe.de_espaldas = false
	profe.saltar()
	estado = MIRANDO
	queue_redraw()
	if not profe_compro:
		await Dialogo.decir("Profe", "Señorita.")
		await Dialogo.decir("Profe", "Vi todo.")
		await Dialogo.decir("Profe", "…")
		await Dialogo.decir("Profe", "Deme una. Por la valentía.")
		profe_compro = true
		zona.vender(profe)
	else:
		await Dialogo.decir("Profe", "¿Ya está? Bueno. Vaya, vaya. Y suerte en la misión.")
	estado = ESCRIBIENDO
	profe.de_espaldas = true
	queue_redraw()
	zona.flags["aula_completa"] = true
	zona.hud.set_objetivo(texto_objetivo())


func _salir() -> void:
	zona.cambiar_sala("pasillo", "aula")


func _draw() -> void:
	draw_rect(Rect2(0, 0, 480, 96), Color(0.85, 0.82, 0.74))          # pared
	draw_rect(Rect2(0, 90, 480, 6), Color(0.65, 0.6, 0.5))            # zócalo
	draw_rect(Rect2(0, 96, 480, 174), Color(0.8, 0.72, 0.6))          # piso de madera
	for y in range(96, 271, 12):
		draw_line(Vector2(0, y), Vector2(480, y), Color(0, 0, 0, 0.05))
	# Pizarrón con lo que va escribiendo el profe
	draw_rect(PIZARRON.grow(3), Color(0.55, 0.4, 0.28))
	draw_rect(PIZARRON, Color(0.18, 0.32, 0.25))
	for tiza in _tizas:
		draw_line(tiza[0], tiza[1], Color(0.95, 0.95, 0.9, 0.85), 1.0)
	# Lo que ve el profe cuando mira
	if estado == MIRANDO and not terminado:
		draw_colored_polygon(PackedVector2Array([
			Vector2(CENTRO_PROFE - 8, 78), Vector2(CENTRO_PROFE + 8, 78),
			Vector2(472, LINEA_SEGURA), Vector2(8, LINEA_SEGURA),
		]), Color(1, 0.2, 0.2, 0.13))
	# Zona segura junto a la puerta
	draw_dashed_line(Vector2(30, LINEA_SEGURA), Vector2(450, LINEA_SEGURA), Color(0.25, 0.55, 0.3, 0.6), 1.0, 4.0)
	draw_string(ThemeDB.fallback_font, Vector2(300, LINEA_SEGURA + 10), "acá el profe no te ve",
			HORIZONTAL_ALIGNMENT_LEFT, -1, 7, Color(0.25, 0.5, 0.3, 0.8))
