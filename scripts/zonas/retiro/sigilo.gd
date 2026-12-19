class_name SalaSigilo
extends Sala
## Una parte del parque de la casa de retiros, para el sigilo con Duna (la jugadora la maneja).
## Es el desierto: todos en silencio, y la mitad del GM se quedó dormida en el pasto.
##
## Cada sala arma su parte del parque en `construir()` con estas piezas:
##   - el pasto: no hace ruido (es todo lo que no es otra cosa);
##   - hojas secas (`hojas`): crujen al pisarlas;
##   - el caminito de piedras (`piedritas`): un poquito de ruido;
##   - ramitas (`ramita()`): un ¡crac! fuerte, una sola vez;
##   - pasto alto y arbustos (`escondites`): ahí adentro Duna no se ve (salvo pegado a ella);
##   - arbustos y árboles: tapan la vista de los que miran;
##   - durmientes (`durmiente()`): cada ruido cerca los despierta un poco (la barrita roja). Si uno se
##     despierta del todo, ve a Duna y la llama a los gritos: descubierta;
##   - vigías (`vigia()`): miran en un cono. Si Duna se queda en el cono, se llena el "?" hasta el "!".
##     Además oyen: van a ver de dónde vino un ruido (sirve para distraerlos);
##   - el roncador: tan fuerte ronca que, cerca de él, los pasos de Duna no se oyen;
##   - los patos: si Duna se acerca, ¡CUAC! Hace ruido lejos de Duna (otra forma de distraer).
## Si la descubren, Tincho la lleva de vuelta a la entrada de esta parte. No hay castigo: se vuelve a
## intentar al toque, y a las dos veces aparece "Que lo haga Oco" (Oco ronca a lo lejos).

const PASO := 0.22                     ## cada cuánto suena un paso
const RADIO_HOJAS := 80.0
const RUIDO_HOJAS := 34.0
const RADIO_PIEDRAS := 42.0
const RUIDO_PIEDRAS := 6.0
const RADIO_RAMITA := 120.0
const RUIDO_RAMITA := 70.0
const RADIO_LADRIDO := 240.0
const RUIDO_LADRIDO := 130.0
const RADIO_CUAC := 170.0
const RUIDO_CUAC := 40.0
const RADIO_RONCADOR := 58.0
const SE_DUERME := 6.0                 ## lo que baja por segundo la barrita de un durmiente
const OIDO := 6.0                      ## lo mínimo que tiene que llegar para que un vigía vaya a ver
const ALCANCE := 110.0
const MEDIO_ANGULO := 0.65             ## radianes (unos 37 grados para cada lado)
const SOSPECHA_SUBE := 1.4
const SOSPECHA_BAJA := 0.6
const PEGADO := 18.0                   ## a esta distancia, ni el arbusto la esconde
const AYUDA_SEGUNDOS := 20.0
const AVISA_GIRO := 0.7                ## los que miran quietos, avisan con "…" antes de darse vuelta
const PAUSA_EN_PUNTAS := 1.4           ## los que caminan se paran en cada punta a mirar
const PEGADA := 22.0                   ## si Duna pasa así de pegada a alguien que duerme, lo despierta un poco
const SE_DESPIERTA_PEGADA := 70.0      ## por segundo

# El arte (Fable): cada sala tiene su fondo (con el pasto, las hojas secas, el caminito y las sombras ya
# dibujados) y, aparte, las capas que tapan a los personajes (árboles, arbustos, pasto alto), que se
# ordenan por Y con ellos. Las ramitas se dibujan acá (enteras o rotas).
const ARTE := "res://arte/escenarios/retiro/"
const IMG_RAMITA := preload(ARTE + "ramita_entera.png")
const IMG_RAMITA_ROTA := preload(ARTE + "ramita_rota.png")

var entrada := Vector2(40, 200)
var salida := Rect2(458, 104, 30, 160)
var siguiente := ""                    ## la sala que sigue ("" = la última)
var hojas: Array[Rect2] = []
var piedritas: Array[Rect2] = []
var escondites: Array[Rect2] = []      ## pasto alto y arbustos (adentro no se ve a Duna)
var arbustos: Array[Rect2] = []        ## además tapan la vista
var arboles: Array = []                ## [centro, radio]: tapan la vista
var ramitas: Array = []                ## {p, rota}
var durmientes: Array = []
var vigias: Array = []
var roncador: Personaje = null
var patos := Vector2(-999, -999)
var terminada := false                 ## ya se pasó por acá (o se encontró a Oco)
var fondo: Texture2D = null            ## el dibujo de la sala (lo pone cada sala en `construir()`)

var _t_paso := 0.0
var _t_patos := 0.0
var _t_z := 0.0
var _descubriendo := false
var _ayuda := 0.0
var _anillos: Array = []               ## los círculos de ruido que se dibujan
var _avisos := {}                      ## durmiente -> ya dijo "¿mm?"
var _encima: Node2D                    ## lo que va por delante de todo (barritas, ruido, la flechita)


func _ready() -> void:
	super()
	# Va después del mundo, así las barritas y los anillos no quedan tapados por los árboles.
	_encima = Node2D.new()
	_encima.name = "Encima"
	_encima.draw.connect(_dibujar_encima)
	add_child(_encima)


# --- Para armar la sala -------------------------------------------------------------

func durmiente(pos: Vector2, nombre: String, col: Color) -> Personaje:
	var p := personaje(pos, Vector2(22, 9), col, nombre)
	p.set_meta("sueño", 0.0)
	p.set_meta("casa", pos)
	durmientes.append(p)
	return p


## `tipo`: "ronda" (recorre `puntos` en vuelta), "va_y_viene" (entre dos puntos) o "quieto" (mira
## alternando entre las direcciones de `puntos`).
func vigia(pos: Vector2, nombre: String, col: Color, tipo: String, puntos: Array, vel := 36.0,
		alcance := ALCANCE) -> Personaje:
	var p := personaje(pos, Vector2(12, 23), col, nombre)
	p.velocidad = vel
	p.set_meta("tipo", tipo)
	p.set_meta("puntos", puntos)
	p.set_meta("i", 0)
	p.set_meta("casa", pos)
	p.set_meta("alcance", alcance)
	p.set_meta("mirar", _mirar_inicial(p))
	p.set_meta("sospecha", 0.0)
	p.set_meta("t", 0.0)
	vigias.append(p)
	return p


## Para dónde mira un vigía al empezar: hacia el primer punto de su recorrido que no sea donde está.
func _mirar_inicial(v: Personaje) -> Vector2:
	var pts: Array = v.get_meta("puntos")
	if v.get_meta("tipo") == "quieto":
		return pts[0].normalized() if not pts.is_empty() else Vector2.LEFT
	for q in pts:
		if q.distance_to(v.position) > 1.0:
			return (q - v.position).normalized()
	return Vector2.RIGHT


func arbol(centro: Vector2, radio := 14.0) -> void:
	arboles.append([centro, radio])


func arbusto(r: Rect2) -> void:
	arbustos.append(r)
	escondites.append(r)


func pasto_alto(r: Rect2) -> void:
	escondites.append(r)


func ramita(p: Vector2) -> void:
	ramitas.append({"p": p, "rota": false})


## Una capa del dibujo que tapa a los personajes (árbol, arbusto, pasto alto): `archivo` en
## `capas/`, con la esquina de arriba a la izquierda en `esquina`, y que se ordena por Y como si
## estuviera parada en `orden_y` (lo que esté más arriba queda detrás).
func capa(archivo: String, esquina: Vector2, orden_y: float) -> void:
	var sp := Sprite2D.new()
	sp.texture = load(ARTE + "capas/" + archivo + ".png")
	sp.centered = false
	sp.position = Vector2(esquina.x, orden_y)
	sp.offset = Vector2(0, esquina.y - orden_y)
	mundo.add_child(sp)


# --- Entrar y salir -----------------------------------------------------------------

func punto_entrada(_desde: String) -> Vector2:
	return entrada + Vector2(-14, -18)


func al_entrar(_desde: String) -> void:
	zona.mover_a_sala(zona.duna, self)
	zona.rena.visible = false          # la jugadora mira desde lejos
	_reiniciar()
	if zona.puede_ayudar(desafio()):
		zona.ofrecer_ayuda(desafio())


func desafio() -> String:
	return "sigilo_" + String(name).to_lower()


func objetivo_olfato() -> Variant:
	return salida.get_center() if siguiente != "" else null


func texto_objetivo() -> String:
	return Guion.texto("retiro/textos", "objetivo_sigilo")


## Todo vuelve como al principio de esta parte (después de que la descubren).
func _reiniciar() -> void:
	var duna: Personaje = zona.duna
	duna.position = entrada
	duna.frenar()
	for d in durmientes:
		d.set_meta("sueño", 0.0)
		d.position = d.get_meta("casa")
		d.tamano = Vector2(22, 9)
		d.queue_redraw()
	_avisos.clear()
	for v in vigias:
		v.position = v.get_meta("casa")
		v.frenar()
		v.set_meta("i", 0)
		v.set_meta("sospecha", 0.0)
		v.remove_meta("investigar")
		v.set_meta("pausa", 0.0)
		v.set_meta("mirar", _mirar_inicial(v))
	for r in ramitas:
		r.rota = false
	_anillos.clear()
	queue_redraw()


# --- Cada cuadro ----------------------------------------------------------------------

func _process(delta: float) -> void:
	_actualizar_anillos(delta)
	_encima.queue_redraw()
	if zona.sala_actual != self or terminada:
		return
	if zona.bloqueado or Dialogo.activo or _descubriendo:
		queue_redraw()
		return
	var duna: Personaje = zona.duna
	# Escondida en un arbusto o en el pasto alto: se ve medio transparente.
	duna.modulate.a = 0.5 if _en(escondites, duna.position) else 1.0
	_ayuda -= delta
	_t_patos -= delta
	# Los pasos
	if duna.moviendose:
		_t_paso -= delta
		if _t_paso <= 0.0:
			_t_paso = PASO
			if _en(hojas, duna.position):
				_ruido(duna.position, RADIO_HOJAS, RUIDO_HOJAS)
			elif _en(piedritas, duna.position):
				_ruido(duna.position, RADIO_PIEDRAS, RUIDO_PIEDRAS)
		for r in ramitas:
			if not r.rota and duna.position.distance_to(r.p) < 8.0:
				r.rota = true
				Efectos.burbuja(duna, Guion.texto("retiro/textos", "crac"), 0.9, duna.tamano.y)
				Sonido.efecto("golpe", -6.0)
				_ruido(r.p, RADIO_RAMITA, RUIDO_RAMITA)
	# Los patos
	if duna.position.distance_to(patos) < 42.0 and _t_patos <= 0.0:
		_t_patos = 4.0
		Efectos.texto_flotante(self, patos + Vector2(0, -10), Guion.texto("retiro/textos", "cuac"), Color(1, 0.95, 0.5))
		Sonido.efecto("pop")
		_ruido(patos, RADIO_CUAC, RUIDO_CUAC, false)
	# Los que duermen (pasarles muy pegada también los despierta: Duna los olfatea)
	_t_z -= delta
	for d in durmientes:
		if d.position.distance_to(duna.position) < PEGADA and not zona.get("fantasma") and _ayuda <= 0.0:
			d.set_meta("sueño", d.get_meta("sueño") + (SE_DESPIERTA_PEGADA + SE_DUERME) * delta)
			if d.get_meta("sueño") >= 100.0:
				_despertar(d)
				break
		var s: float = maxf(d.get_meta("sueño") - SE_DUERME * delta, 0.0)
		d.set_meta("sueño", s)
		if s < 40.0:
			_avisos.erase(d)
	if _t_z <= 0.0:
		_t_z = 1.6
		for d in durmientes:
			if randf() < 0.5:
				Efectos.texto_flotante(self, d.position + Vector2(6, -12), "z", Color(0.85, 0.9, 1.0))
		if roncador != null:
			Efectos.texto_flotante(self, roncador.position + Vector2(4, -14), Guion.texto("retiro/textos", "ronquido"),
					Color(0.9, 0.85, 1.0))
	# Los que miran
	for v in vigias:
		_mover_vigia(v, delta)
		if _descubriendo:
			break
		_mirar(v, delta)
		if _descubriendo:
			break
	# La salida
	if not _descubriendo and siguiente != "" and salida.has_point(duna.position):
		terminada = true
		zona.cambiar_sala(siguiente, "izquierda")
	queue_redraw()


## Un ruido en `pos`: despierta un poco a los que duermen cerca y los vigías van a ver.
## Los ruidos de Duna no se oyen cerca del roncador (ni mientras ronca Oco: "Que lo haga Oco").
func _ruido(pos: Vector2, radio: float, cantidad: float, de_duna := true) -> void:
	if de_duna and (_ayuda > 0.0 or (roncador != null and pos.distance_to(roncador.position) < RADIO_RONCADOR)):
		_anillos.append({"p": pos, "r": 4.0, "max": radio * 0.35, "tapado": true})
		return
	_anillos.append({"p": pos, "r": 4.0, "max": radio, "tapado": false})
	for d in durmientes:
		var dist: float = d.position.distance_to(pos)
		if dist >= radio:
			continue
		var s: float = d.get_meta("sueño") + cantidad * (1.0 - dist / radio)
		d.set_meta("sueño", s)
		if s >= 100.0:
			_despertar(d)
			return
		if s > 55.0 and not _avisos.has(d):
			_avisos[d] = true
			d.saltar()
			Efectos.burbuja(d, Guion.siguiente("retiro/medio_dormido"), 1.0, d.tamano.y)
	for v in vigias:
		var dist: float = v.position.distance_to(pos)
		if dist < radio * 1.3 and cantidad * (1.0 - dist / (radio * 1.3)) > OIDO:
			_ir_a_ver(v, pos)


func _ir_a_ver(v: Personaje, pos: Vector2, segundos := 3.5) -> void:
	if not v.has_meta("investigar"):
		Efectos.burbuja(v, "?", 1.0, v.tamano.y)
	v.set_meta("investigar", pos)
	v.set_meta("t", segundos)
	v.ir_a(pos + (v.position - pos).normalized() * 14.0)


func _mover_vigia(v: Personaje, delta: float) -> void:
	var pts: Array = v.get_meta("puntos")
	if v.has_meta("investigar"):
		var investigar: Vector2 = v.get_meta("investigar")
		if not v.moviendose:
			# Mira para un lado y para el otro, y vuelve a lo suyo.
			v.set_meta("t", v.get_meta("t") - delta)
			var t: float = v.get_meta("t")
			v.set_meta("mirar", (investigar - v.position).normalized().rotated(sin(t * 2.0) * 0.9) if investigar.distance_to(v.position) > 2.0 else Vector2.RIGHT.rotated(t))
			if t <= 0.0:
				v.remove_meta("investigar")
				if v.get_meta("tipo") == "quieto":
					v.ir_a(v.get_meta("casa"))
		else:
			_mirar_hacia_donde_camina(v, delta)
		return
	match v.get_meta("tipo"):
		"ronda", "va_y_viene":
			if not v.moviendose and not pts.is_empty():
				# En cada punta se para un ratito y mira para los costados.
				var pausa: float = v.get_meta("pausa", 0.0)
				if pausa > 0.0:
					v.set_meta("pausa", pausa - delta)
					var base: Vector2 = v.get_meta("mirar_base", v.get_meta("mirar"))
					v.set_meta("mirar", base.rotated(sin(pausa * 3.0) * 0.8))
					v.mirando = signf(v.get_meta("mirar").x) if absf(v.get_meta("mirar").x) > 0.2 else 0.0
					return
				var i: int = (v.get_meta("i") + 1) % pts.size()
				v.set_meta("i", i)
				v.ir_a(pts[i])
				v.set_meta("pausa", PAUSA_EN_PUNTAS)
				v.set_meta("mirar_base", (pts[i] - v.position).normalized())
			_mirar_hacia_donde_camina(v, delta)
		"quieto":
			if v.moviendose:
				_mirar_hacia_donde_camina(v, delta)
				return
			var antes: float = v.get_meta("t")
			v.set_meta("t", antes - delta)
			if antes > AVISA_GIRO and v.get_meta("t") <= AVISA_GIRO:
				Efectos.burbuja(v, "…", AVISA_GIRO, v.tamano.y)   # avisa que se va a dar vuelta
			if v.get_meta("t") <= 0.0 and not pts.is_empty():
				v.set_meta("t", 3.5)
				var i: int = (v.get_meta("i") + 1) % pts.size()
				v.set_meta("i", i)
			var hacia: Vector2 = pts[v.get_meta("i")].normalized()
			v.set_meta("mirar", v.get_meta("mirar").slerp(hacia, minf(1.0, delta * 3.0)).normalized())
	v.mirando = signf(v.get_meta("mirar").x) if absf(v.get_meta("mirar").x) > 0.2 else 0.0


func _mirar_hacia_donde_camina(v: Personaje, delta: float) -> void:
	if v.moviendose and v.objetivo.distance_to(v.position) > 1.0:
		var hacia := (v.objetivo - v.position).normalized()
		v.set_meta("mirar", v.get_meta("mirar").slerp(hacia, minf(1.0, delta * 5.0)).normalized())


func _mirar(v: Personaje, delta: float) -> void:
	var s: float = v.get_meta("sospecha")
	if _ve_a_duna(v):
		var cerca := v.position.distance_to(zona.duna.position) < 45.0
		# Si se mueve, se nota mucho más que si se queda quieta.
		s += delta * SOSPECHA_SUBE * (1.7 if cerca else 1.0) * (1.7 if zona.duna.moviendose else 0.6)
		if s > 0.3 and v.get_meta("sospecha") <= 0.3:
			Efectos.burbuja(v, "?", 0.8, v.tamano.y)
			Sonido.efecto("hover")
		# Se da vuelta un poco hacia lo que le pareció ver.
		var hacia: Vector2 = (zona.duna.position - v.position).normalized()
		v.set_meta("mirar", v.get_meta("mirar").slerp(hacia, minf(1.0, delta * 1.5)).normalized())
	else:
		s -= delta * SOSPECHA_BAJA
	s = clampf(s, 0.0, 1.0)
	v.set_meta("sospecha", s)
	if s >= 1.0:
		_descubierta(v, "retiro/" + String(v.get_meta("frases", "visto")))


func _ve_a_duna(v: Personaje) -> bool:
	if zona.get("fantasma"):
		return false
	return ve_el_punto(v, zona.duna.position)


## true si el vigía `v` vería a Duna si estuviera en `punto` (lo usa también el bot de prueba).
func ve_el_punto(v: Personaje, punto: Vector2) -> bool:
	var d := punto - v.position
	var alcance: float = v.get_meta("alcance")
	if d.length() > alcance:
		return false
	if absf(v.get_meta("mirar").angle_to(d)) > MEDIO_ANGULO:
		return false
	if _en(escondites, punto) and d.length() > PEGADO:
		return false
	return not _tapado(v.position, punto)


## true si algún árbol o arbusto tapa la línea entre `a` y `b`.
func _tapado(a: Vector2, b: Vector2) -> bool:
	for t in arboles:
		var c: Vector2 = t[0]
		if Geometry2D.get_closest_point_to_segment(c, a, b).distance_to(c) < t[1]:
			return true
	var largo := a.distance_to(b)
	var paso := 4.0
	var k := paso
	while k < largo - 6.0:
		var p := a.lerp(b, k / largo)
		for r in arbustos:
			if r.has_point(p):
				return true
		k += paso
	return false


## true si en el punto `p` hay un árbol o un arbusto (para dibujar los conos).
func _bloquea(p: Vector2) -> bool:
	for t in arboles:
		if p.distance_to(t[0]) < t[1]:
			return true
	for r in arbustos:
		if r.has_point(p):
			return true
	return false


func _despertar(d: Personaje) -> void:
	d.tamano = Vector2(12, 18)   # se sienta
	d.saltar()
	zona.stats["despertados"] += 1
	_descubierta(d, "retiro/despierta")


## La descubrieron: el que la vio la llama a los gritos, y Tincho la lleva a la entrada.
func _descubierta(quien: Personaje, lista: String) -> void:
	if _descubriendo or zona.get("fantasma"):
		return
	_descubriendo = true
	zona.bloqueado = true
	var duna: Personaje = zona.duna
	duna.frenar()
	zona.stats["descubierta"] += 1
	if zona.es_bot:
		print("[bot] descubierta por %s; Duna en %s" % [quien.nombre, duna.position])
	Sonido.efecto("fallo")
	Efectos.burbuja(duna, "!", 1.2, duna.tamano.y)
	Efectos.burbuja(quien, Guion.siguiente(lista), 1.8, quien.tamano.y)
	quien.saltar()
	# Los que duermen cerca se despiertan con el grito (y se vuelven a dormir enseguida).
	for d in durmientes:
		if d != quien and d.position.distance_to(quien.position) < 70.0:
			d.saltar()
	await get_tree().create_timer(1.4).timeout
	if not is_inside_tree():
		return
	await Dialogo.decir("Tincho", Guion.siguiente("retiro/tincho_reta"))
	await zona.fundir(1.0, 0.3)
	_reiniciar()
	await zona.fundir(0.0, 0.3)
	_descubriendo = false
	zona.bloqueado = false
	zona.registrar_fallo(desafio())


## Duna ladra (Q): un escándalo. Despierta a todos los de alrededor.
func duna_ladro() -> void:
	if zona.sala_actual == self and not terminada and not _descubriendo:
		_ruido(zona.duna.position, RADIO_LADRIDO, RUIDO_LADRIDO, false)


## "Que lo haga Oco": desde algún lado del parque, Oco ronca tan fuerte que tapa todo, y los que
## miran se van a buscar de dónde sale.
func ayuda_de_oco(_desafio: String) -> void:
	_ayuda = AYUDA_SEGUNDOS
	var de_donde := Vector2(470, 120)
	Efectos.texto_flotante(self, de_donde + Vector2(-30, 0), Guion.texto("retiro/textos", "ronquido_oco"), Color(0.8, 0.85, 1.0))
	await Guion.correr("retiro/oco_ronca", self)
	for v in vigias:
		_ir_a_ver(v, de_donde + Vector2(-20, randf_range(0, 120)), AYUDA_SEGUNDOS * 0.6)


func _en(rects: Array[Rect2], p: Vector2) -> bool:
	for r in rects:
		if r.has_point(p):
			return true
	return false


func _actualizar_anillos(delta: float) -> void:
	for a in _anillos.duplicate():
		a.r += delta * 160.0
		if a.r >= a.max:
			_anillos.erase(a)


# --- Dibujo ---------------------------------------------------------------------------

## Lo que cada sala dibuja arriba del fondo y abajo de los personajes (los patos…).
func dibujar_fondo() -> void:
	pass


func _draw() -> void:
	if fondo != null:
		draw_texture(fondo, Vector2.ZERO)
	else:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.55, 0.74, 0.45))   # el pasto
	dibujar_fondo()
	for r in ramitas:
		draw_texture(IMG_RAMITA_ROTA if r.rota else IMG_RAMITA, (r.p - Vector2(6, 3)).round())
	# Los conos de los que miran (los árboles y arbustos, que van en el mundo, los tapan)
	for v in vigias:
		_dibujar_cono(v)
	if roncador != null:
		draw_arc(roncador.position, RADIO_RONCADOR, 0, TAU, 32, Color(0.8, 0.8, 1.0, 0.25), 1.0)


## Lo que va por delante de los personajes y de las capas.
func _dibujar_encima() -> void:
	# Las barritas de los que duermen
	for d in durmientes:
		var s: float = d.get_meta("sueño")
		if s > 3.0:
			var r := Rect2(d.position + Vector2(-10, -18), Vector2(20, 3))
			_encima.draw_rect(r, Color(0, 0, 0, 0.25))
			_encima.draw_rect(Rect2(r.position, Vector2(r.size.x * minf(s, 100.0) / 100.0, r.size.y)),
					Color(0.95, 0.75, 0.3).lerp(Color(0.9, 0.25, 0.25), s / 100.0))
	# La sospecha de los que miran
	for v in vigias:
		var s: float = v.get_meta("sospecha")
		if s > 0.02:
			var r := Rect2(v.position + Vector2(-8, -32), Vector2(16, 3))
			_encima.draw_rect(r, Color(0, 0, 0, 0.3))
			_encima.draw_rect(Rect2(r.position, Vector2(r.size.x * s, r.size.y)), Color(0.95, 0.3, 0.3))
	# El ruido
	for a in _anillos:
		var alfa: float = 0.5 * (1.0 - a.r / a.max)
		_encima.draw_arc(a.p, a.r, 0, TAU, 40, Color(1, 1, 1, alfa) if not a.tapado else Color(0.7, 0.75, 1.0, alfa), 1.5)
	# La salida
	if siguiente != "":
		_encima.draw_string(ThemeDB.fallback_font, Vector2(462, salida.get_center().y), "→", HORIZONTAL_ALIGNMENT_LEFT,
				-1, 14, Color(1, 1, 1, 0.7))


func _dibujar_cono(v: Personaje) -> void:
	var mirar: Vector2 = v.get_meta("mirar")
	var alcance: float = v.get_meta("alcance")
	var puntos := PackedVector2Array([v.position + Vector2(0, -6)])
	var rayos := 14
	for k in rayos + 1:
		var ang := -MEDIO_ANGULO + 2.0 * MEDIO_ANGULO * k / rayos
		var dir := mirar.rotated(ang)
		var largo := alcance
		var paso := 5.0
		var d := paso
		while d < alcance:
			if _bloquea(v.position + dir * d):
				largo = d
				break
			d += paso
		puntos.append(v.position + dir * largo)
	var s: float = v.get_meta("sospecha")
	var color := Color(1.0, 0.95, 0.6, 0.22).lerp(Color(1.0, 0.35, 0.3, 0.4), s)
	if not Geometry2D.triangulate_polygon(puntos).is_empty():
		draw_colored_polygon(puntos, color)
