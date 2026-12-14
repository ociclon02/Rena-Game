class_name AccionesDeEscena
extends RefCounted
## Las acciones entre corchetes que se pueden escribir en los diálogos para armar escenas:
##
##     [caminar Oco puerta]          [correr Duna Rena]          [mirar Oco Rena]
##     [aparecer Profe 240 120]      [desaparecer Oco]           [seguir Duna Rena]
##     [oscurecer]  [aclarar]        [temblor]  [confeti Oco]    [sala aula]
##
## Cada método público es una acción: `[caminar Oco puerta]` llama a `caminar(["Oco", "puerta"])`.
## El Guion le pasa la zona y la sala antes de cada una (ver `preparar`).
##
## Lugares (donde dice <lugar>):
##   - dos números: `240 180` (x de 0 a 480, y de 0 a 270)
##   - una marca de la sala: `puerta` (cada sala define las suyas en `marcas`)
##   - un personaje: `Rena` (se para al lado)

## Las acciones que se pueden escribir entre corchetes (cada una es un método de acá).
const ACCIONES := ["caminar", "correr", "mirar", "seguir", "soltar", "aparecer", "desaparecer",
		"oscurecer", "aclarar", "burbuja", "saltar", "esperar", "temblor", "confeti", "sala"]
const SIN_ESPERAR := ["sin", "esperar"]
const PASO_AL_LADO := 18.0
const ESPERA_MAXIMA := 8.0       ## por si alguien no puede llegar: nunca se traba la escena

var zona: Zona
var _sala: Sala


func preparar(z: Zona) -> void:
	zona = z
	_sala = z.sala_actual if z != null else null


# --- Movimiento ---------------------------------------------------------------

## [caminar <quien> <lugar>] y espera a que llegue. Con "sin esperar" al final, sigue de largo.
func caminar(args: Array) -> void:
	await _ir(args, 1.0)


## [correr <quien> <lugar>]: como caminar, pero rápido.
func correr(args: Array) -> void:
	await _ir(args, 1.9)


## [mirar <quien> <a quién | izquierda | derecha | frente | espaldas>]
func mirar(args: Array) -> void:
	var r := _tomar_personaje(args)
	var p: Personaje = r[0]
	var resto: Array = r[1]
	if p == null or resto.is_empty():
		_error("mirar", "falta a quién o hacia dónde")
		return
	p.de_espaldas = false
	match " ".join(resto):
		"izquierda": p.mirando = -1.0
		"derecha": p.mirando = 1.0
		"frente": p.mirando = 0.0
		"espaldas": p.de_espaldas = true
		_:
			var otro = _tomar_personaje(resto)[0]
			if otro == null:
				_error("mirar", "no sé hacia dónde es \"%s\"" % " ".join(resto))
				return
			p.mirando = signf(otro.position.x - p.position.x)
	p.queue_redraw()


## [seguir <quien> <a quién>]: lo sigue a todos lados (como Duna a Rena).
func seguir(args: Array) -> void:
	var r := _tomar_personaje(args)
	if r[0] == null:
		_error("seguir", "no encontré a quién")
		return
	var otro = _tomar_personaje(r[1])[0]
	r[0].seguir_a = otro


## [soltar <quien>]: deja de seguir a nadie y se queda donde está.
func soltar(args: Array) -> void:
	var p = _tomar_personaje(args)[0]
	if p != null:
		p.seguir_a = null


# --- Aparecer y desaparecer ---------------------------------------------------

## [aparecer <quien> <lugar>]: aparece de a poco en ese lugar (o donde estaba, si no hay lugar).
func aparecer(args: Array) -> void:
	var r := _tomar_personaje(args, true)
	var p: Personaje = r[0]
	if p == null:
		_error("aparecer", "no encontré a quién")
		return
	if p.get_parent() != _sala.mundo:
		zona.mover_a_sala(p, _sala)
	if not r[1].is_empty():
		var lugar = _lugar(r[1], p)
		if lugar != null:
			p.position = lugar
			p.objetivo = lugar
	p.visible = true
	p.modulate.a = 0.0
	var tw := p.create_tween()
	tw.tween_property(p, "modulate:a", 1.0, 0.4)
	await tw.finished


## [desaparecer <quien>]: se desvanece subiendo un poquito (como los Ocos que se van "hacia adelante").
func desaparecer(args: Array) -> void:
	var p = _tomar_personaje(args)[0]
	if p == null:
		_error("desaparecer", "no encontré a quién")
		return
	p.seguir_a = null
	p.moviendose = false
	var tw: Tween = p.create_tween().set_parallel()
	tw.tween_property(p, "modulate:a", 0.0, 0.9).set_ease(Tween.EASE_IN)
	tw.tween_property(p, "position:y", p.position.y - 8.0, 0.9).set_ease(Tween.EASE_IN)
	await tw.finished
	p.visible = false
	p.modulate.a = 1.0


# --- Pantalla -----------------------------------------------------------------

## [oscurecer] o [oscurecer 2]: fundido a negro (en segundos).
func oscurecer(args: Array) -> void:
	await zona.fundir(1.0, _numero(args, 0, 0.6))


## [aclarar]: vuelve de negro.
func aclarar(args: Array) -> void:
	await zona.fundir(0.0, _numero(args, 0, 0.6))


## [burbuja <quien> <texto>]: un globito arriba de alguien.
func burbuja(args: Array) -> void:
	var r := _tomar_personaje(args)
	if r[0] == null:
		_error("burbuja", "no encontré a quién")
		return
	var t: String = " ".join(r[1])
	Efectos.burbuja(r[0], t, maxf(1.0, 0.6 + t.length() * 0.06), r[0].tamano.y)


## [saltar <quien>]: un saltito.
func saltar(args: Array) -> void:
	var p = _tomar_personaje(args)[0]
	if p != null:
		p.saltar()


## [esperar] o [esperar 1.5]: pausa, en segundos.
func esperar(args: Array) -> void:
	await zona.get_tree().create_timer(_numero(args, 0, 0.5)).timeout


## [temblor] o [temblor 6]: sacude la pantalla.
func temblor(args: Array) -> void:
	Efectos.temblor(zona, _numero(args, 0, 4.0), 0.35)


## [confeti <quien>]
func confeti(args: Array) -> void:
	var p = _tomar_personaje(args)[0]
	if p != null:
		Efectos.confeti(_sala, p.position + Vector2(0, -p.tamano.y))


## [sala <id>]: pasa a otra sala de la zona (Rena entra por el lugar "escena" de esa sala).
func sala(args: Array) -> void:
	if args.is_empty() or not zona.salas.has(args[0]):
		_error("sala", "no existe la sala \"%s\"" % " ".join(args))
		return
	await zona.cambiar_sala(args[0], "escena")


# --- Ayudas -------------------------------------------------------------------

func _ir(args: Array, multiplicador: float) -> void:
	var esperar := true
	if args.size() >= 2 and args.slice(-2) == SIN_ESPERAR:
		esperar = false
		args = args.slice(0, -2)
	var r := _tomar_personaje(args)
	var p: Personaje = r[0]
	if p == null or r[1].is_empty():
		_error("caminar", "falta quién o adónde")
		return
	var destino = _lugar(r[1], p)
	if destino == null:
		return
	p.seguir_a = null
	var velocidad := p.velocidad
	p.velocidad = velocidad * multiplicador
	p.ir_a(destino)
	if not esperar:
		_restaurar_velocidad_al_llegar(p, velocidad)
		return
	var t := 0.0
	while p.moviendose and t < ESPERA_MAXIMA:
		t += await _frame()
	p.velocidad = velocidad


func _restaurar_velocidad_al_llegar(p: Personaje, velocidad: float) -> void:
	var t := 0.0
	while p.moviendose and t < ESPERA_MAXIMA:
		t += await _frame()
	p.velocidad = velocidad


func _frame() -> float:
	await zona.get_tree().process_frame
	return zona.get_process_delta_time()


## Un lugar a partir de palabras: "240 180", una marca de la sala o un personaje (al lado).
func _lugar(palabras: Array, quien_va: Personaje = null):
	if palabras.size() == 2 and String(palabras[0]).is_valid_float() and String(palabras[1]).is_valid_float():
		return Vector2(float(palabras[0]), float(palabras[1]))
	var nombre := " ".join(palabras)
	if _sala != null and _sala.marcas.has(nombre):
		return _sala.marcas[nombre]
	var otro = _tomar_personaje(palabras)[0]
	if otro != null and otro != quien_va:
		var lado := -1.0
		if quien_va != null and quien_va.position.x > otro.position.x:
			lado = 1.0
		return otro.position + Vector2(lado * PASO_AL_LADO, 0)
	_error("lugar", "no sé dónde es \"%s\" (¿falta la marca en la sala?)" % nombre)
	return null


## Busca un personaje por nombre al principio de `palabras` (los nombres pueden tener espacios:
## "El que ya compró"). Devuelve [personaje o null, palabras que sobran].
func _tomar_personaje(palabras: Array, incluir_ocultos := false) -> Array:
	for n in range(palabras.size(), 0, -1):
		var p = _buscar(" ".join(palabras.slice(0, n)), incluir_ocultos)
		if p != null:
			return [p, palabras.slice(n)]
	return [null, palabras]


func _buscar(nombre: String, incluir_ocultos: bool):
	if zona == null:
		return null
	match nombre:
		"Rena": return zona.rena
		"Duna": return zona.duna
		"Oco":
			if zona.oco != null:
				return zona.oco
	if _sala != null:
		for c in _sala.mundo.get_children():
			if c is Personaje and c.nombre == nombre and (incluir_ocultos or c.visible):
				return c
	return null


func _numero(args: Array, i: int, por_defecto: float) -> float:
	if args.size() > i and String(args[i]).is_valid_float():
		return float(args[i])
	return por_defecto


func _error(accion: String, mensaje: String) -> void:
	push_error("Acción [%s]: %s" % [accion, mensaje])
