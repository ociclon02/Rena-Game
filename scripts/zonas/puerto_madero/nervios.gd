extends CanvasLayer
## "Los nervios de Oco": la cena en la terraza de La Parolaccia (el árbol enorme, las sombrillas crema, la
## mesa de mármol), en primera persona como la otra cena (`zonas/cena/mesa.gd`): la jugadora es Rena,
## sentada, y enfrente está Oco, con las mismas caras de esa cena (capas `cena/figuras/mesa_oco_*`).
##
## Oco tiene el ramo escondido y la cabeza llena de nubes 💡: de su cabeza salen nubecitas con sus miedos
## ("¿Y si dice que no?", lista `puerto_madero/nervios`). La jugadora las revienta con click; cada una se
## vuelve una lucecita cálida que vuela y queda colgada en el árbol. Las que llegan arriba se ponen oscuras
## (oscurecen la noche, Oco transpira) y cuestan dos clicks.
## Reventar nubes carga la RISA de Rena; llena, Espacio (o click en cualquier lado) y su risa deshace todas.
## Rena también se ríe sola cada tanto y se lleva alguna: sin saberlo, ella lo tranquilizaba.
## Y "que nada arruine el momento" 💡: cada tanto pasa algo que lo pondría peor (el mozo que tropieza con la
## bandeja, Duna que va por el pan, el celular de Oco que vibra, el ramo que se le asoma por el hombro, el
## queso rallado que no para, el tuco que vuela a la camisa, el hipo, el viento que apaga la vela, una
## paloma que va por el pan). Un
## "!" con su reloj avisa; click a tiempo y se evita (Oco respira); si no, pasa, y le salen dos nubes más.
## El tiempo lo marcan los platos (ñoquis y fideos), que se van vaciando. No se pierde: al final el árbol
## queda lleno de luces, y dos fotos (una con sonrisa y otra con caras, como las que se sacaron).
##
##     var r := await JuegoNervios.jugar(zona, zona.ropas(), al_mostrar)
##     # r = {"nubes": 23, "risas": 3, "luces": 40}
##
## Arte: arte/escenarios/puerto_madero/cena/ (si falta algo, se dibuja provisorio) y, para Oco, las capas de
## arte/escenarios/cena/figuras/ (cuerpo `mesa_oco_cuerpo_madero`: la camisa de esa noche).

signal terminado(resultado: Dictionary)

const ARTE := "res://arte/escenarios/puerto_madero/cena/"
const DURACION := 110.0
const TOPE := 34.0                         ## la nube que sube hasta acá se pone oscura
const RISA_POR_NUBE := 0.2
const FIGURAS := "res://arte/escenarios/cena/figuras/"
const ESQUINA_OCO := Vector2(140, 0)       ## ahí van todas las capas mesa_oco_*.png (como en la otra cena)
const POS := {"plato_rena": [240, 238], "plato_oco": [240, 196], "cabeza_oco": [240, 34], "risa": [240, 262]}

var ropas := {}
var al_mostrar := Callable()

var t := 0.0
var estado := "intro"                      ## intro, jugando, final, fotos
var nubes: Array = []                      ## {pos, vel, texto, lineas, grande, oscura, vida, edad, fase, sacudir}
var luces: Array = []                      ## {pos, prendida: float (0 apagada .. 1), t}
var particulas: Array = []                 ## {pos, vel, vida, col, tam}
var vuelos: Array = []                     ## lucecitas volando hacia el árbol: {desde, hasta, t, luz}
var pufs: Array = []                       ## {pos, t}
var ondas: Array = []                      ## ondas de risa: {centro, r}
var risa := 0.0
var nervios := 0.3
var reventadas := 0
var crisis := {}                           ## la que está pasando: {tipo, fase, t, x, y, giro}; vacío si ninguna
var salvadas := 0
var arruinadas := 0
var flotantes: Array = []                  ## textos que suben y se van: {pos, texto, t, col}
var _proxima_crisis := 0.0
var _orden_crisis := ["queso", "mozo", "tuco", "duna", "hipo", "celular", "vela", "ramo", "paloma"]
## Lo que queda de los líos que salieron mal (o a medias).
var _queso := 0.0                          ## montaña de queso sobre los fideos de Oco (0 a 3)
var _mancha := false                       ## tuco en la camisa
var _velas_apagadas := 0.0                 ## segundos que faltan para que el mozo las vuelva a prender
var _hipo := 0.0                           ## segundos de hipo que quedan (si no tomó agua)
var _hip_t := 0.0                          ## para el próximo "¡hip!"
var _hip_salto := 0.0                      ## la cabeza que salta con el hipo
var _ultima_crisis := ""
var _susto := 0.0                          ## Oco se asusta (algo salió mal)
var _celular_dado_vuelta := false
var risas := 0
var _proxima_nube := 1.2
var _proxima_risa_sola := 9.0
var _riendo := 0.0                         ## > 0 mientras Rena se ríe (Oco se ríe con ella)
var _cara_oco := "nervioso"                ## nervioso, tranquilo, trompita
var _parpadeo_oco := 3.1
var _mirada_t := 0.0                       ## nervioso, Oco mira para todos lados menos a Rena
var _foto := 0.0                           ## flash blanco
var _marco := false                        ## mostrando la foto con marco
var _textos: Array = []
var _pos := {}
var _img := {}
var _lienzo: Control
var _cartel: Label
var _pista: Label


static func jugar(padre: Node, ropas_ := {}, al_mostrar_ := Callable()) -> Dictionary:
	var j = load("res://scripts/zonas/puerto_madero/nervios.gd").new()
	j.ropas = ropas_
	j.al_mostrar = al_mostrar_
	padre.add_child(j)
	var r: Dictionary = await j.terminado
	if padre.has_method("fundir"):
		await padre.fundir(1.0, 0.6)
	j.queue_free()
	return r


func _texto(k: String) -> String:
	return Guion.texto("puerto_madero/textos", k)


func _ready() -> void:
	layer = 10
	_cargar()
	_lienzo = Control.new()
	_lienzo.set_anchors_preset(Control.PRESET_FULL_RECT)
	_lienzo.mouse_filter = Control.MOUSE_FILTER_STOP
	_lienzo.draw.connect(_dibujar)
	_lienzo.gui_input.connect(_click)
	add_child(_lienzo)
	_cartel = Ui.etiqueta("", 18, Color(1, 0.95, 0.82))
	_cartel.add_theme_color_override("font_outline_color", Color(0.25, 0.1, 0.12))
	_cartel.add_theme_constant_override("outline_size", 6)
	_cartel.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cartel.size = Vector2(420, 30)
	_cartel.position = Vector2(30, 118)
	_cartel.pivot_offset = _cartel.size / 2.0
	_cartel.modulate.a = 0.0
	add_child(_cartel)
	_pista = Ui.etiqueta(_texto("cena_pista"), 8, Color(1, 0.95, 0.85))
	_pista.add_theme_color_override("font_outline_color", Color(0.15, 0.08, 0.1))
	_pista.add_theme_constant_override("outline_size", 4)
	_pista.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pista.size = Vector2(480, 12)
	_pista.position = Vector2(0, 256)
	_pista.modulate.a = 0.0
	add_child(_pista)
	_textos = Guion.lista("puerto_madero/nervios")
	_textos.shuffle()
	# Para probar: `-- --bot --lios=vela,paloma` elige qué líos salen primero.
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--lios="):
			_orden_crisis = Array(a.substr(7).split(","))
	_empezar()


func _cargar() -> void:
	for k in POS:
		_pos[k] = Vector2(POS[k][0], POS[k][1])
	var puntos: Array = []
	if FileAccess.file_exists(ARTE + "cena.json"):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "cena.json"))
		if datos is Dictionary:
			for k in POS:
				if datos.has(k):
					_pos[k] = Vector2(datos[k][0], datos[k][1])
			puntos = datos.get("luces", [])
	if puntos.is_empty():
		# Provisorio: una guirnalda en dos arcos por la copa del árbol.
		for i in 40:
			var u := i / 39.0
			var fila := i % 2
			puntos.append([30 + u * 420, 30 + fila * 26 + sin(u * PI * 3.0 + fila) * 10])
	for p in puntos:
		luces.append({"pos": Vector2(p[0], p[1]), "prendida": 0.0, "t": randf() * 3.0})
	# Vienen ordenadas para que el árbol se llene parejo: se prenden en ese orden.
	for n in ["fondo", "mesa", "plato_noquis_0", "plato_noquis_1", "plato_noquis_2", "plato_fideos_0",
			"plato_fideos_1", "plato_fideos_2", "plato_noquis_cerca_0", "plato_noquis_cerca_1",
			"plato_noquis_cerca_2", "nube_chica", "nube_grande",
			"nube_oscura", "nube_puf", "luz", "brillo", "fondo_luces", "halo"]:
		var ruta: String = ARTE + n + ".png"
		_img[n] = load(ruta) if ResourceLoader.exists(ruta) else null
	# Lo que puede arruinar el momento: el mozo y Duna (los de la otra cena), y el ramo.
	for par in [["mozo", "res://arte/escenarios/cena/figuras/mesa_mozo.png"],
			["duna_corre", "res://arte/personajes/duna_grande/duna_grande_corre_derecha.png"],
			["duna_sentada", "res://arte/personajes/duna_grande/duna_grande_sentada_abajo.png"],
			["ramo", "res://arte/personajes/ramo/ramo_grande.png"]]:
		_img[par[0]] = load(par[1]) if ResourceLoader.exists(par[1]) else null
	for n in ["brazo_rallador", "queso_0", "queso_1", "queso_2", "queso_3", "gota_tuco", "mancha_tuco",
			"servilleta_larga", "vaso_glu", "parche_sin_vaso", "mesa_velas_apagadas", "mano_vela_larga", "viento",
			"paloma"]:
		var ruta: String = ARTE + "lios/" + n + ".png"
		if n == "mesa_velas_apagadas" and not ResourceLoader.exists(ruta):
			ruta = ARTE + n + ".png"
		_img[n] = load(ruta) if ResourceLoader.exists(ruta) else null
	# Oco, con las capas de la otra cena.
	for n in ["cuerpo_madero", "cuerpo", "cabeza", "ojos_vos", "ojos_plato", "ojos_ventana", "ojos_mozo",
			"ojos_cerrados", "ojos_sorpresa", "cejas", "cejas_pregunta", "boca_sonrisa", "boca_timida", "boca_risa",
			"boca_aire", "boca_trompita", "rubor", "gota"]:
		var ruta: String = FIGURAS + "mesa_oco_" + n + ".png"
		_img["oco_" + n] = load(ruta) if ResourceLoader.exists(ruta) else null


func _empezar() -> void:
	await get_tree().process_frame
	if al_mostrar.is_valid():
		al_mostrar.call()
	await get_tree().create_timer(0.7).timeout
	await Guion.correr("puerto_madero/cena_antes", null)
	var tw := _pista.create_tween()
	tw.tween_property(_pista, "modulate:a", 1.0, 0.4)
	tw.tween_interval(6.0)
	tw.tween_property(_pista, "modulate:a", 0.0, 0.8)
	estado = "jugando"


# --- Cada cuadro -------------------------------------------------------------------------------------------

func _duracion() -> float:
	return DURACION * (0.45 if Dialogo.auto_avance else 1.0)


func _process(delta: float) -> void:
	if estado == "jugando":
		t += delta
		_jugando(delta)
		if t >= _duracion():
			_final()
	_animar(delta)
	_lienzo.queue_redraw()


func _jugando(delta: float) -> void:
	var avance := t / _duracion()
	_proxima_nube -= delta
	if _proxima_nube <= 0.0 and avance < 0.94:
		_proxima_nube = lerpf(2.1, 1.05, avance) * randf_range(0.8, 1.2)
		if not crisis.is_empty():
			_proxima_nube *= 1.6                 # con un lío en marcha, menos nubes
		_nueva_nube()
	# Que nada arruine el momento.
	if _proxima_crisis == 0.0:
		_proxima_crisis = _duracion() * 0.1
	_proxima_crisis -= delta
	if crisis.is_empty() and _proxima_crisis <= 0.0 and avance < 0.88:
		_nueva_crisis()
	if not crisis.is_empty():
		_avanzar_crisis(delta)
	# Rena se ríe sola cada tanto y se lleva la nube más cercana a Oco.
	_proxima_risa_sola -= delta
	if _proxima_risa_sola <= 0.0:
		_proxima_risa_sola = randf_range(9.0, 13.0)
		var vivas := nubes.filter(func(n): return n.vida > 0)
		if not vivas.is_empty():
			vivas.sort_custom(func(a, b): return a.pos.distance_to(_pos.cabeza_oco) < b.pos.distance_to(_pos.cabeza_oco))
			_riendo = 0.9
			_reventar(vivas[0], true)
	if Dialogo.auto_avance:
		_bot(delta)


func _animar(delta: float) -> void:
	# Nubes: suben bamboleándose; arriba se ponen oscuras y se quedan.
	for n in nubes:
		n.edad += delta
		n.sacudir = maxf(0.0, n.sacudir - delta)
		if n.oscura:
			n.pos.x += sin(n.edad * 0.7 + n.fase) * 4.0 * delta
		else:
			n.pos += Vector2(sin(n.edad * 1.6 + n.fase) * 10.0, n.vel.y) * delta
			if n.pos.y < TOPE and estado == "jugando":
				n.oscura = true
				n.vida = 2
				Sonido.efecto("golpe", -10.0)
	var oscuras := nubes.filter(func(n): return n.oscura).size()
	var meta := clampf(0.12 * nubes.size() + 0.2 * oscuras, 0.0, 1.0)
	if estado != "jugando":
		meta = 0.0
	nervios = move_toward(nervios, meta, delta * 0.6)
	if estado != "fotos":
		_cara_oco = "nervioso" if nervios > 0.32 else "tranquilo"
	# Luces que se prenden de a poco y titilan.
	for l in luces:
		l.t += delta
		if l.prendida > 0.0 and l.prendida < 1.0:
			l.prendida = minf(1.0, l.prendida + delta * 3.0)
	# Lucecitas volando hacia el árbol.
	for v in vuelos.duplicate():
		v.t += delta / 0.9
		if v.t >= 1.0:
			vuelos.erase(v)
			v.luz.prendida = 0.05
			Sonido.efecto("brillo", -8.0)
			_chispas(v.luz.pos, 5, Color(1, 0.85, 0.5))
	for p in particulas.duplicate():
		p.vida -= delta
		p.pos += p.vel * delta
		p.vel *= 0.92
		p.vel.y += 20.0 * delta
		if p.vida <= 0.0:
			particulas.erase(p)
	for f in pufs.duplicate():
		f.t += delta
		if f.t > 0.4:
			pufs.erase(f)
	for o in ondas.duplicate():
		o.r += delta * 520.0
		for n in nubes.duplicate():
			if n.vida > 0 and n.pos.distance_to(o.centro) < o.r:
				_reventar(n, true)
		if o.r > 560.0:
			ondas.erase(o)
	# Oco parpadea, y nervioso no la mira a los ojos.
	_riendo = maxf(0.0, _riendo - delta)
	_susto = maxf(0.0, _susto - delta)
	_hip_salto = maxf(0.0, _hip_salto - delta)
	_velas_apagadas = maxf(0.0, _velas_apagadas - delta)
	if _hipo > 0.0 and estado == "jugando":
		_hipo -= delta
		_hip_t -= delta
		if _hip_t <= 0.0:
			_hip_t = 0.9
			_hip()
	for fl in flotantes.duplicate():
		fl.t += delta
		fl.pos.y -= 14.0 * delta
		if fl.t > 1.4:
			flotantes.erase(fl)
	_mirada_t += delta
	_parpadeo_oco -= delta
	if _parpadeo_oco < -0.13:
		_parpadeo_oco = randf_range(2.5, 4.5)
	_foto = maxf(0.0, _foto - delta * 2.5)


func _nueva_nube() -> void:
	if _textos.is_empty():
		_textos = Guion.lista("puerto_madero/nervios")
		_textos.shuffle()
	var tx: String = _textos.pop_back()
	var grande := tx.length() > 18
	var n := {"pos": _pos.cabeza_oco + Vector2(randf_range(-26, 26), -6), "vel": Vector2(0, -randf_range(11, 17)),
		"texto": tx, "lineas": _partir(tx), "grande": grande, "oscura": false, "vida": 2 if grande else 1,
		"edad": 0.0, "fase": randf() * TAU, "sacudir": 0.0}
	nubes.append(n)
	Sonido.efecto("pop", -8.0)


## El texto de una nube en uno o dos renglones.
func _partir(tx: String) -> Array:
	if tx.length() <= 13:
		return [tx]
	var medio := tx.length() / 2
	var corte := -1
	for d in medio:
		if medio + d < tx.length() and tx[medio + d] == " ":
			corte = medio + d
			break
		if medio - d > 0 and tx[medio - d] == " ":
			corte = medio - d
			break
	if corte < 0:
		return [tx]
	return [tx.substr(0, corte), tx.substr(corte + 1)]


func _tam_nube(n: Dictionary) -> Vector2:
	var clave := "nube_oscura" if n.oscura else ("nube_grande" if n.grande else "nube_chica")
	if _img[clave]:
		return _img[clave].get_size()
	return Vector2(110, 44) if n.grande else Vector2(84, 36)


func _click(event: InputEvent) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):
		return
	if estado != "jugando":
		return
	var p: Vector2 = event.position
	if _click_crisis(p):
		return
	for i in range(nubes.size() - 1, -1, -1):
		var n: Dictionary = nubes[i]
		if n.vida > 0 and Rect2(n.pos - _tam_nube(n) / 2.0, _tam_nube(n)).grow(3).has_point(p):
			_pegar(n)
			return
	_reir()                                  # click en cualquier otro lado: la risa (si está llena)


func _unhandled_input(event: InputEvent) -> void:
	if estado == "jugando" and event.is_action_pressed("accion"):
		_reir()


func _pegar(n: Dictionary) -> void:
	n.vida -= 1
	if n.vida > 0:
		n.sacudir = 0.25
		Sonido.efecto("pop", -4.0)
		_chispas(n.pos, 4, Color(0.9, 0.85, 1.0))
		return
	_reventar(n, false)


func _reventar(n: Dictionary, por_risa: bool) -> void:
	if n not in nubes:
		return
	nubes.erase(n)
	n.vida = 0
	reventadas += 1
	Sonido.efecto("pop")
	pufs.append({"pos": n.pos, "t": 0.0})
	_chispas(n.pos, 10, Color(1, 0.88, 0.55))
	if not por_risa:
		risa = minf(1.0, risa + (RISA_POR_NUBE * 1.5 if n.grande or n.oscura else RISA_POR_NUBE))
	# Una lucecita vuela hasta el árbol.
	for l in luces:
		if l.prendida == 0.0 and not vuelos.any(func(v): return v.luz == l):
			vuelos.append({"desde": n.pos, "hasta": l.pos + Vector2(0, 5), "t": 0.0, "luz": l})
			break


func _reir() -> void:
	if risa < 1.0:
		return
	risa = 0.0
	risas += 1
	Sonido.efecto("ding")
	_riendo = 1.4
	ondas.append({"centro": _pos.risa, "r": 0.0})


func _chispas(p: Vector2, cuantas: int, col: Color) -> void:
	for i in cuantas:
		var a := randf() * TAU
		particulas.append({"pos": p, "vel": Vector2(cos(a), sin(a)) * randf_range(30, 80), "vida": randf_range(0.4, 0.8),
			"col": col, "tam": randf_range(1.0, 2.0)})


# --- Que nada arruine el momento 💡 ------------------------------------------------------------------------
## Cada lío: "viene" (se acerca), "peligro" (corre el reloj: click para evitarlo), y después "salvada" o
## "arruinada" (se termina de ver y se va).

const PLAZO := {"mozo": 2.2, "duna": 2.2, "celular": 3.0, "ramo": 3.0, "queso": 3.4, "tuco": 2.0, "hipo": 3.6,
	"vela": 2.6, "paloma": 2.4}
const TIPOS := ["mozo", "duna", "celular", "ramo", "queso", "tuco", "hipo", "vela", "paloma"]
## Dónde está cada cosa de la mesa (vista desde la silla de Rena).
## (Las anclas salen de `cena/lios/lios.json`, del script del arte.)
const PECHO_OCO := Vector2(224, 142)       ## donde cae el tuco (el centro de la mancha)
const MANCHA := Vector2(217, 136)
const SERVILLETA := Vector2(196, 131)      ## servilleta_larga (la mano con el brazo hasta abajo)
const VASO_OCO := Vector2(287, 192)
const VASO_GLU := Vector2(156, 62)
const PARCHE_VASO := Vector2(275, 184)     ## tapa el vaso de mesa.png mientras toma
const VELAS := [Vector2(158, 205), Vector2(330, 201)]                 ## las llamas
const MANO_VELA := [Vector2(124, 192), Vector2(296, 188)]             ## mano_vela_larga
const PANERA := Vector2(66, 246)
const PALOMA_PICA := Vector2(97, 248)      ## los pies de la paloma picoteando la panera desde la derecha
const BRAZO := Vector2(201, 104)           ## esquina del brazo del mozo con el rallador
const PUNTA_RALLADOR := Vector2(241, 153)  ## de donde cae el queso
## La montaña de queso: base en pantalla y ancla (centro de la base) en la imagen, por etapa.
const QUESO := [[Vector2(240, 198), Vector2(14, 11)], [Vector2(240, 202), Vector2(21, 22)],
	[Vector2(240, 207), Vector2(28, 38)], [Vector2(240, 214), Vector2(38, 68)]]


func _nueva_crisis() -> void:
	var tipo: String
	if not _orden_crisis.is_empty():
		tipo = _orden_crisis.pop_front()
	else:
		var tipos: Array = TIPOS.duplicate()
		tipos.erase(_ultima_crisis)
		tipo = tipos.pick_random()
	_ultima_crisis = tipo
	crisis = {"tipo": tipo, "fase": "viene", "t": 0.0, "x": 0.0, "y": 0.0, "giro": 0.0}
	match tipo:
		"mozo": crisis.x = -60.0
		"duna": crisis.x = -50.0
		"celular":
			crisis.fase = "peligro"
			_celular_dado_vuelta = false
			Sonido.efecto("shh", -6.0)
		"ramo":
			crisis.y = 160.0
			crisis.fase = "peligro"
		"queso":
			crisis.fase = "peligro"
			crisis.x = 500.0                    # el brazo del mozo entra desde la derecha
		"tuco":
			crisis.fase = "peligro"
			Sonido.efecto("pop", -6.0, 0.7)
		"hipo":
			crisis.fase = "peligro"
			_hip_t = 0.0
		"vela":
			crisis.fase = "peligro"
			crisis["vela"] = randi() % 2
			Sonido.efecto("shh", -4.0, 0.6)
		"paloma":
			crisis.x = -30.0
			crisis.y = 120.0
	if salvadas + arruinadas == 0:
		_cartelito(_texto("cena_crisis"), 1.6)


func _avanzar_crisis(delta: float) -> void:
	crisis.t += delta
	var tipo: String = crisis.tipo
	match crisis.fase:
		"viene":
			if tipo == "mozo":
				crisis.x += 80.0 * delta
				if crisis.x >= 372.0:
					crisis.fase = "peligro"
					crisis.t = 0.0
					Sonido.efecto("golpe", -12.0)
			elif tipo == "duna":
				crisis.x += 55.0 * delta
				if crisis.x >= 18.0:
					crisis.fase = "peligro"
					crisis.t = 0.0
			elif tipo == "paloma":
				# Baja volando hasta la mesa, al lado de la panera.
				var meta := PALOMA_PICA + Vector2(28, 0)
				var pos := Vector2(crisis.x, crisis.y).move_toward(meta, 140.0 * delta)
				crisis.x = pos.x
				crisis.y = pos.y
				if pos.distance_to(meta) < 1.0:
					crisis.fase = "peligro"
					crisis.t = 0.0
		"peligro":
			var u: float = crisis.t / PLAZO[tipo]
			match tipo:
				"mozo": crisis.giro = sin(crisis.t * 14.0) * (0.05 + 0.2 * u)
				"duna": crisis.x = lerpf(18.0, 46.0, u)
				"ramo": crisis.y = lerpf(160.0, 98.0, u)
				"queso":
					crisis.x = move_toward(crisis.x, 0.0, 600.0 * delta)
					if crisis.x <= 0.0:
						_queso = minf(3.0, _queso + delta * 3.0 / (PLAZO.queso - 0.4))
						if randf() < 0.6:
							_chispas_queso()
				"tuco":
					# La gota vuela del plato a la camisa, en arco.
					var a: Vector2 = _pos.plato_oco + Vector2(-4, -8)
					var medio := (a + PECHO_OCO) / 2.0 + Vector2(-26, -40)
					var q := a.lerp(medio, u).lerp(medio.lerp(PECHO_OCO, u), u)
					crisis.x = q.x
					crisis.y = q.y
				"hipo":
					_hip_t -= delta
					if _hip_t <= 0.0:
						_hip_t = 0.75
						_hip()
				"paloma": crisis.x = lerpf(PALOMA_PICA.x + 28.0, PALOMA_PICA.x, u)
			if u >= 1.0:
				_arruinar()
		"salvada":
			match tipo:
				"mozo":
					crisis.giro = move_toward(crisis.giro, 0.0, delta)
					crisis.x += 80.0 * delta
				"duna":
					if crisis.t > 1.0:
						crisis.x -= 90.0 * delta
				"ramo": crisis.y = move_toward(crisis.y, 170.0, 200.0 * delta)
				"queso": crisis.x += 500.0 * delta
				"paloma":
					crisis.x -= 120.0 * delta
					crisis.y -= 90.0 * delta
			if crisis.t > 2.6 or (tipo == "mozo" and crisis.x > 560.0) or (tipo in ["tuco", "vela", "hipo"] and crisis.t > 1.3):
				_terminar_crisis()
		"arruinada":
			match tipo:
				"mozo":
					crisis.giro = minf(1.3, crisis.giro + delta * 3.0)
					crisis.y += 120.0 * delta
				"duna": crisis.x += 120.0 * delta
				"ramo": crisis.y = move_toward(crisis.y, 170.0, 60.0 * delta)
				"queso": crisis.x += 300.0 * delta
				"paloma":
					if crisis.t > 1.2:
						crisis.x -= 130.0 * delta
						crisis.y -= 100.0 * delta
					elif randf() < 0.3:
						_chispas(PANERA + Vector2(4, -6), 1, Color(0.9, 0.7, 0.4))
			if crisis.t > 2.2:
				_terminar_crisis()


func _terminar_crisis() -> void:
	crisis = {}
	_proxima_crisis = _duracion() * randf_range(0.07, 0.09)


## Dónde se hace click para evitar el lío de ahora (también donde va el "!").
func _punto_crisis() -> Vector2:
	match crisis.get("tipo", ""):
		"mozo": return Vector2(crisis.x + 6.0, 90.0)
		"duna": return Vector2(crisis.x + 14.0, 196.0)
		"celular": return Vector2(372, 222)
		"ramo": return Vector2(306, crisis.y + 14.0)
		"queso": return Vector2(320, 132)               # sobre el brazo del mozo
		"tuco": return Vector2(crisis.x, crisis.y)
		"hipo": return VASO_OCO + Vector2(0, -4)
		"vela": return VELAS[crisis.get("vela", 0)]
		"paloma": return Vector2(crisis.x, crisis.y - 6.0)
	return Vector2(-100, -100)


func _click_crisis(p: Vector2) -> bool:
	if crisis.is_empty() or crisis.fase != "peligro":
		return false
	var r: Rect2
	match crisis.tipo:
		"mozo": r = Rect2(crisis.x - 24.0, 60, 64, 90)
		"duna": r = Rect2(crisis.x - 40.0, 190, 84, 80)
		"celular": r = Rect2(356, 208, 32, 30)
		"ramo": r = Rect2(288, crisis.y - 4.0, 36, 48)
		"queso": r = Rect2(BRAZO + Vector2(crisis.x, 0), Vector2(290, 56)).merge(Rect2(PUNTA_RALLADOR - Vector2(30, 0), Vector2(60, 60)))
		"tuco": r = Rect2(Vector2(crisis.x, crisis.y) - Vector2(16, 16), Vector2(32, 32)).merge(
			Rect2(PECHO_OCO - Vector2(22, 16), Vector2(44, 32)))
		"hipo": r = Rect2(VASO_OCO - Vector2(14, 18), Vector2(28, 34))
		"vela": r = Rect2(VELAS[crisis.get("vela", 0)] - Vector2(16, 22), Vector2(32, 36))
		"paloma": r = Rect2(Vector2(crisis.x, crisis.y) - Vector2(20, 22), Vector2(40, 30))
	if not r.has_point(p):
		return false
	_salvar()
	return true


func _salvar() -> void:
	salvadas += 1
	crisis.fase = "salvada"
	crisis.t = 0.0
	Sonido.efecto("ding")
	var tipo: String = crisis.tipo
	if tipo == "celular":
		_celular_dado_vuelta = true
	if tipo == "hipo":
		_hipo = 0.0
		Sonido.efecto("pop", -4.0, 0.6)
	_flotante(_punto_crisis() + Vector2(0, -14), _texto("crisis_salvada_" + tipo), Color(0.75, 1.0, 0.7))
	# Oco respira: se le va una nube y la risa de Rena sube un poco.
	risa = minf(1.0, risa + 0.2)
	var vivas := nubes.filter(func(n): return n.vida > 0)
	if not vivas.is_empty():
		_reventar(vivas[0], true)


func _arruinar() -> void:
	arruinadas += 1
	crisis.fase = "arruinada"
	crisis.t = 0.0
	var tipo: String = crisis.tipo
	Sonido.efecto("golpe")
	if tipo == "mozo":
		_chispas(Vector2(crisis.x + 20.0, 120.0), 14, Color(0.85, 0.92, 1.0))
	if tipo == "celular":
		_celular_dado_vuelta = true
	match tipo:
		"queso": _queso = 3.0
		"tuco":
			_mancha = true
			_chispas(PECHO_OCO, 6, Color(0.85, 0.2, 0.15))
		"hipo": _hipo = 5.0
		"vela": _velas_apagadas = 12.0
	_flotante(_punto_crisis() + Vector2(0, -14), _texto("crisis_arruinada_" + tipo), Color(1.0, 0.7, 0.6))
	_flotante(_pos.cabeza_oco + Vector2(0, 30), _texto("crisis_oco_" + tipo), Color(1.0, 0.95, 0.85))
	_susto = 1.6
	for i in 2:
		_nueva_nube()


## Un "¡hip!": la cabeza salta y le sale una nubecita.
func _hip() -> void:
	Sonido.efecto("hipo")
	_hip_salto = 0.14
	_flotante(_pos.cabeza_oco + Vector2(40, 40), _texto("crisis_hip"), Color(1, 0.95, 0.85))


func _chispas_queso() -> void:
	particulas.append({"pos": PUNTA_RALLADOR + Vector2(randf_range(-8, 8), 2), "vel": Vector2(randf_range(-6, 6), 40),
		"vida": 0.5, "col": Color(1, 0.92, 0.55), "tam": 1.0})


func _flotante(p: Vector2, tx: String, col: Color) -> void:
	flotantes.append({"pos": p, "texto": tx, "t": 0.0, "col": col})


func _dibujar_crisis(c: Control, _f: Font) -> void:
	match crisis.tipo:
		"mozo":
			var tex: Texture2D = _img.mozo
			var pie := Vector2(crisis.x + 6.0, 188.0 + crisis.y)
			c.draw_set_transform(pie, crisis.giro, Vector2.ONE)
			if tex:
				var cuadro: int = int(crisis.x / 12.0) % 2 if crisis.fase != "peligro" else 0
				c.draw_texture_rect_region(tex, Rect2(Vector2(-26, -124), Vector2(52, 124)), Rect2(cuadro * 52, 0, 52, 124),
					Color(0.9, 0.85, 0.85))
			else:
				c.draw_rect(Rect2(-14, -120, 28, 120), Color(0.15, 0.12, 0.14))
				c.draw_rect(Rect2(8, -86, 30, 4), Color(0.8, 0.8, 0.85))
			c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		"ramo":
			var tex: Texture2D = _img.ramo
			if tex:
				c.draw_texture(tex, Vector2(292, crisis.y))
		"duna":
			var base := Vector2(crisis.x, 290.0)
			var tex: Texture2D = _img.duna_sentada if crisis.fase == "salvada" and crisis.t < 1.0 else _img.duna_corre
			if tex:
				var n: int = tex.get_width() / 48
				var cuadro: int = int(crisis.t * 8.0) % n if tex == _img.duna_corre else 0
				var espejo: bool = crisis.fase == "salvada" and crisis.t >= 1.0
				var dest := Rect2(base + Vector2(-48, -96), Vector2(96, 96))
				if espejo:
					dest = Rect2(base + Vector2(48, -96), Vector2(-96, 96))
				c.draw_texture_rect_region(tex, dest, Rect2(cuadro * 48, 0, 48, 48))
			else:
				c.draw_rect(Rect2(base + Vector2(-20, -40), Vector2(40, 40)), Color(0.62, 0.42, 0.24))
		"celular":
			var vibra: float = sin(crisis.t * 60.0) * 1.2 if crisis.fase == "peligro" else 0.0
			_dibujar_celular(c, Vector2(372, 226), _celular_dado_vuelta, vibra)


func _dibujar_celular(c: Control, p: Vector2, dado_vuelta: bool, vibra: float) -> void:
	var q := p + Vector2(vibra, 0)
	var forma := PackedVector2Array([q + Vector2(-9, -4), q + Vector2(7, -4), q + Vector2(10, 5), q + Vector2(-11, 5)])
	c.draw_colored_polygon(forma, Color(0.12, 0.1, 0.14))
	if not dado_vuelta:
		var pantalla := PackedVector2Array([q + Vector2(-7, -3), q + Vector2(5, -3), q + Vector2(8, 4), q + Vector2(-9, 4)])
		var luz := 0.6 + 0.4 * sin(Time.get_ticks_msec() / 90.0)
		c.draw_colored_polygon(pantalla, Color(0.55, 0.8, 1.0, luz))


func _dibujar_aviso(c: Control, f: Font) -> void:
	var p := _punto_crisis() + Vector2(0, -22)
	var u: float = clampf(crisis.t / PLAZO[crisis.tipo], 0.0, 1.0)
	var pulso := 1.0 + 0.12 * sin(Time.get_ticks_msec() / 70.0)
	c.draw_circle(p, 9.0 * pulso, Color(0.25, 0.1, 0.1))
	c.draw_circle(p, 8.0 * pulso, Color(1.0, 0.82, 0.25))
	c.draw_arc(p, 11.0, -PI / 2.0, -PI / 2.0 + TAU * (1.0 - u), 32, Color(1, 0.4, 0.35), 2.0)
	c.draw_string(f, p + Vector2(-6, 4), "!", HORIZONTAL_ALIGNMENT_CENTER, 12, 12, Color(0.3, 0.1, 0.1))


func _dibujar_mancha(c: Control) -> void:
	var tex: Texture2D = _img.mancha_tuco
	if tex:
		c.draw_texture(tex, MANCHA)
		return
	c.draw_circle(PECHO_OCO, 4.0, Color(0.75, 0.18, 0.12))
	c.draw_circle(PECHO_OCO + Vector2(4, 3), 2.0, Color(0.75, 0.18, 0.12))


## La montaña de queso rallado sobre los fideos de Oco (crece mientras el mozo ralla).
func _dibujar_queso(c: Control) -> void:
	var etapa := clampi(int(_queso), 0, 3)
	var tex: Texture2D = _img.get("queso_%d" % etapa)
	var base: Vector2 = _pos.plato_oco + Vector2(0, 2)
	if tex:
		c.draw_texture(tex, QUESO[etapa][0] - QUESO[etapa][1])
		return
	var alto := 4.0 + _queso * 18.0
	var ancho := 16.0 + _queso * 8.0
	c.draw_colored_polygon(PackedVector2Array([base + Vector2(-ancho, 0), base + Vector2(ancho, 0), base + Vector2(0, -alto)]),
		Color(1, 0.9, 0.55))
	c.draw_colored_polygon(PackedVector2Array([base + Vector2(0, 0), base + Vector2(ancho, 0), base + Vector2(0, -alto)]),
		Color(0.95, 0.8, 0.42))


func _dibujar_lio(c: Control) -> void:
	match crisis.tipo:
		"queso":
			var tex: Texture2D = _img.brazo_rallador
			var desliz := Vector2(crisis.x, 0)
			if tex:
				# El rallador arriba del plato; el resto del brazo hacia la derecha.
				c.draw_texture(tex, (BRAZO + desliz).round())
			else:
				c.draw_rect(Rect2(PUNTA_RALLADOR + desliz + Vector2(10, -10), Vector2(240, 12)), Color(0.12, 0.1, 0.12))
				c.draw_rect(Rect2(PUNTA_RALLADOR + desliz + Vector2(8, -12), Vector2(6, 16)), Color(0.96, 0.95, 0.92))
				c.draw_rect(Rect2(PUNTA_RALLADOR + desliz + Vector2(-8, -18), Vector2(14, 22)), Color(0.75, 0.77, 0.8))
		"tuco":
			if crisis.fase == "peligro":
				var tex: Texture2D = _img.gota_tuco
				var q := Vector2(crisis.x, crisis.y)
				if tex:
					c.draw_texture(tex, (q - tex.get_size() / 2.0).round())
				else:
					c.draw_circle(q, 3.0, Color(0.8, 0.18, 0.12))
			elif crisis.fase == "salvada":
				var tex: Texture2D = _img.servilleta_larga
				if tex:
					c.draw_texture(tex, SERVILLETA)
				else:
					c.draw_rect(Rect2(PECHO_OCO - Vector2(14, 12), Vector2(28, 24)), Color(0.98, 0.97, 0.95))
		"hipo":
			if crisis.fase == "salvada" and _img.parche_sin_vaso:
				c.draw_texture(_img.parche_sin_vaso, PARCHE_VASO)       # el vaso lo tiene él
		"vela":
			var v: Vector2 = VELAS[crisis.get("vela", 0)]
			if crisis.fase == "peligro":
				# El viento: líneas que cruzan y la llama que se dobla.
				var tex: Texture2D = _img.viento
				var avance: float = fmod(crisis.t * 260.0, 620.0) - 70.0
				if tex:
					var w: float = tex.get_width() / 3.0
					var cuadro := int(crisis.t * 8.0) % 3
					c.draw_texture_rect_region(tex, Rect2(Vector2(avance, v.y - 40), Vector2(w, tex.get_height())),
						Rect2(cuadro * w, 0, w, tex.get_height()), Color(1, 1, 1, 0.7))
				else:
					for i in 3:
						c.draw_line(Vector2(avance + i * 30, v.y - 30 + i * 9), Vector2(avance + i * 30 + 40, v.y - 32 + i * 9),
							Color(1, 1, 1, 0.5), 1.0)
			elif crisis.fase == "salvada":
				var tex: Texture2D = _img.mano_vela_larga
				if tex:
					c.draw_texture(tex, MANO_VELA[crisis.get("vela", 0)])
				else:
					c.draw_circle(v + Vector2(8, -4), 9.0, Color(0.96, 0.8, 0.68))
		"paloma":
			var tex: Texture2D = _img.paloma
			var q := Vector2(crisis.x, crisis.y)
			var vuela: bool = crisis.fase == "viene" or (crisis.fase != "peligro" and crisis.t > (0.0 if crisis.fase == "salvada" else 1.2))
			if tex:
				# Cuadros de 28x24 (camina, camina, picotea, picotea), pies en (12, 22), mirando a la derecha.
				var cuadro: int = (int(crisis.t * 8.0) % 2) if vuela else (2 + int(crisis.t * 5.0) % 2)
				var espejo: bool = crisis.fase != "viene"     # baja mirando a la derecha; después mira a la panera
				var dest := Rect2(q - Vector2(12, 22), Vector2(28, 24))
				if espejo:
					dest = Rect2(q + Vector2(15, -22), Vector2(-28, 24))
				c.draw_texture_rect_region(tex, dest, Rect2(cuadro * 28, 0, 28, 24))
			else:
				c.draw_circle(q + Vector2(0, -6), 6.0, Color(0.55, 0.56, 0.62))
				c.draw_circle(q + Vector2(-5, -11), 3.0, Color(0.45, 0.5, 0.55))


# --- El final: todas las luces, y las dos selfies -----------------------------------------------------------

func _final() -> void:
	estado = "final"
	crisis = {}
	_pista.modulate.a = 0.0
	_riendo = 2.0
	for n in nubes.duplicate():
		_reventar(n, true)
		await get_tree().create_timer(0.12).timeout
	var apagadas := luces.filter(func(l): return l.prendida == 0.0 and not vuelos.any(func(v): return v.luz == l))
	for l in apagadas:
		l.prendida = 0.05
		_chispas(l.pos, 3, Color(1, 0.85, 0.5))
		await get_tree().create_timer(0.05).timeout
	Sonido.efecto("campanita")
	await get_tree().create_timer(1.2).timeout
	await Guion.correr("puerto_madero/cena_despues", null)
	# Las dos selfies de esa noche: una sonriendo y otra con caras.
	estado = "fotos"
	await _cartelito(_texto("cena_foto"), 1.0)
	await _sacar_foto("normal")
	await _cartelito(_texto("cena_otra"), 1.2)
	await _sacar_foto("trompita")
	terminado.emit({"nubes": reventadas, "risas": risas, "luces": luces.size(), "salvadas": salvadas,
		"arruinadas": arruinadas})


func _sacar_foto(cara: String) -> void:
	_cara_oco = cara if cara == "trompita" else "tranquilo"
	_riendo = 0.0
	_parpadeo_oco = 9.0
	await get_tree().create_timer(0.5).timeout
	Sonido.efecto("click")
	_foto = 1.0
	_marco = true
	await get_tree().create_timer(2.2).timeout
	_marco = false


func _cartelito(tx: String, segundos: float) -> void:
	_cartel.text = tx
	_cartel.scale = Vector2(0.6, 0.6)
	var tw: Tween = _cartel.create_tween()
	tw.set_parallel()
	tw.tween_property(_cartel, "modulate:a", 1.0, 0.15)
	tw.tween_property(_cartel, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	await get_tree().create_timer(segundos).timeout
	var tw2: Tween = _cartel.create_tween()
	tw2.tween_property(_cartel, "modulate:a", 0.0, 0.2)
	await tw2.finished


# --- Dibujo ----------------------------------------------------------------------------------------------

func _dibujar() -> void:
	var c := _lienzo
	var f := ThemeDB.fallback_font
	var oscuras := nubes.filter(func(n): return n.oscura).size()
	var prendidas := luces.filter(func(l): return l.prendida > 0.0).size()
	# Fondo.
	if _img.fondo:
		c.draw_texture(_img.fondo, Vector2.ZERO)
	else:
		_fondo_provisorio(c)
	# La copa iluminada por la guirnalda, según cuántas luces hay prendidas.
	if _img.fondo_luces and prendidas > 0:
		c.draw_texture(_img.fondo_luces, Vector2.ZERO, Color(1, 1, 1, float(prendidas) / maxf(1.0, luces.size())))
	# La noche se cierra con las nubes oscuras y se entibia con las luces.
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.0, 0.1, minf(0.35, 0.07 * oscuras + (0.12 if _velas_apagadas > 0.0 else 0.0))))
	c.draw_rect(Rect2(0, 0, 480, 270), Color(1.0, 0.7, 0.35, 0.10 * prendidas / maxf(1.0, luces.size())))
	# Las luces del árbol.
	for l in luces:
		_dibujar_luz(c, l)
	# Oco, enfrente (el mozo pasa por atrás; el ramo se asoma detrás de su hombro).
	if crisis.get("tipo", "") in ["mozo", "ramo"]:
		_dibujar_crisis(c, f)
	_dibujar_oco(c)
	if _mancha:
		_dibujar_mancha(c)
	if crisis.get("tipo", "") == "hipo" and crisis.fase == "salvada" and _img.vaso_glu:
		c.draw_texture(_img.vaso_glu, VASO_GLU)
	# La mesa y los platos.
	var mesa: Texture2D = _img.mesa
	if _velas_apagadas > 0.0 and _img.get("mesa_velas_apagadas"):
		mesa = _img.mesa_velas_apagadas
	if mesa:
		c.draw_texture(mesa, Vector2.ZERO)
	else:
		c.draw_rect(Rect2(0, 200, 480, 70), Color(0.92, 0.88, 0.8))
		c.draw_rect(Rect2(0, 200, 480, 3), Color(1, 0.97, 0.9))
	var plato := 0 if t < _duracion() * 0.4 else (1 if t < _duracion() * 0.8 else 2)
	if estado in ["final", "fotos"]:
		plato = 2
	_dibujar_plato(c, "plato_fideos_%d" % plato, _pos.plato_oco, plato)
	var cerca := "plato_noquis_cerca_%d" % plato
	_dibujar_plato(c, cerca if _img.get(cerca) else "plato_noquis_%d" % plato, _pos.plato_rena, plato)
	if _queso > 0.0:
		_dibujar_queso(c)
	if crisis.get("tipo", "") in ["queso", "tuco", "hipo", "vela", "paloma"]:
		_dibujar_lio(c)
	if crisis.get("tipo", "") in ["duna", "celular"]:
		_dibujar_crisis(c, f)
	elif _celular_dado_vuelta:
		_dibujar_celular(c, Vector2(372, 226), true, 0.0)
	if not crisis.is_empty() and crisis.fase == "peligro":
		_dibujar_aviso(c, f)
	# Las nubes.
	for n in nubes:
		_dibujar_nube(c, f, n)
	for p in pufs:
		_dibujar_puf(c, p)
	for v in vuelos:
		var a: Vector2 = v.desde
		var b: Vector2 = v.hasta
		var medio := (a + b) / 2.0 + Vector2(0, -60)
		var u: float = v.t
		var p := a.lerp(medio, u).lerp(medio.lerp(b, u), u)
		_brillo(c, p, 6.0, Color(1, 0.85, 0.5))
	for p in particulas:
		c.draw_rect(Rect2(p.pos - Vector2.ONE * p.tam / 2.0, Vector2.ONE * p.tam), Color(p.col, clampf(p.vida * 2.0, 0, 1)))
	for o in ondas:
		c.draw_arc(o.centro, o.r, 0, TAU, 64, Color(1, 0.85, 0.45, clampf(1.0 - o.r / 560.0, 0, 1) * 0.8), 3.0)
		c.draw_arc(o.centro, o.r * 0.92, 0, TAU, 64, Color(1, 0.95, 0.7, clampf(1.0 - o.r / 560.0, 0, 1) * 0.4), 2.0)
	for fl in flotantes:
		var a := clampf(1.4 - fl.t, 0.0, 1.0)
		c.draw_string_outline(f, fl.pos - Vector2(60, 0), fl.texto, HORIZONTAL_ALIGNMENT_CENTER, 120, 10, 4, Color(0.2, 0.08, 0.1, a))
		c.draw_string(f, fl.pos - Vector2(60, 0), fl.texto, HORIZONTAL_ALIGNMENT_CENTER, 120, 10, Color(fl.col, a))
	# Barras: la risa de Rena y los nervios de Oco.
	if estado == "jugando":
		_barra(c, f, Rect2(14, 10, 90, 7), risa, Color(1.0, 0.78, 0.3), _texto("cena_risa"), risa >= 1.0)
		_barra(c, f, Rect2(376, 10, 90, 7), nervios, Color(0.7, 0.6, 0.95), _texto("cena_nervios"), false)
		if risa >= 1.0:
			var pulso := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 150.0)
			c.draw_rect(Rect2(13, 11, 92, 9), Color(1, 0.9, 0.5, 0.3 + pulso * 0.5), false, 1.0)
	# La risa de Rena (no se la ve: es la que mira): se escucha.
	if _riendo > 0.0:
		var a := clampf(_riendo * 2.0, 0.0, 1.0)
		var tx := "¡Jajaja!"
		c.draw_string_outline(f, _pos.risa + Vector2(-60, -2 - (1.4 - _riendo) * 10.0), tx, HORIZONTAL_ALIGNMENT_CENTER, 120, 12, 5,
			Color(0.3, 0.12, 0.1, a))
		c.draw_string(f, _pos.risa + Vector2(-60, -2 - (1.4 - _riendo) * 10.0), tx, HORIZONTAL_ALIGNMENT_CENTER, 120, 12,
			Color(1, 0.88, 0.5, a))
	# La foto: flash y marco.
	if _marco:
		var r := Rect2(96, 30, 288, 236)
		c.draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, 0.0))
		for borde in [Rect2(0, 0, 480, r.position.y), Rect2(0, r.end.y, 480, 270 - r.end.y),
				Rect2(0, 0, r.position.x, 270), Rect2(r.end.x, 0, 480 - r.end.x, 270)]:
			c.draw_rect(borde, Color(0.05, 0.03, 0.06, 0.55))
		c.draw_rect(r.grow(4), Color(0.98, 0.97, 0.94), false, 8.0)
	if _foto > 0.0:
		c.draw_rect(Rect2(0, 0, 480, 270), Color(1, 1, 1, _foto))


func _dibujar_luz(c: Control, l: Dictionary) -> void:
	# `pos` es el centro de arriba de la lamparita (el cablecito); la bombita brilla unos 5 px más abajo.
	var p: Vector2 = l.pos
	var tex: Texture2D = _img.luz
	if l.prendida <= 0.0:
		if tex:
			c.draw_texture_rect_region(tex, Rect2(p + Vector2(-3, 0), Vector2(7, 9)), Rect2(0, 0, 7, 9), Color(0.4, 0.37, 0.45))
		else:
			c.draw_circle(p + Vector2(0, 5), 1.5, Color(0.35, 0.32, 0.4))
		return
	var titila := 0.85 + 0.15 * sin(l.t * 3.0 + p.x)
	var centro := p + Vector2(0, 5)
	if _img.halo:
		var h: Texture2D = _img.halo
		c.draw_texture(h, centro - h.get_size() / 2.0, Color(1, 1, 1, l.prendida * titila))
	else:
		_brillo(c, centro, 9.0 * l.prendida * titila, Color(1, 0.78, 0.4))
	if tex:
		var cuadro := int(l.t * 2.0 + p.x) % 2
		c.draw_texture_rect_region(tex, Rect2(p + Vector2(-3, 0), Vector2(7, 9)), Rect2(cuadro * 7, 0, 7, 9))
	else:
		c.draw_circle(centro, 2.0, Color(1, 0.92, 0.7))


## Un resplandor cálido hecho de círculos transparentes.
func _brillo(c: Control, p: Vector2, radio: float, col: Color) -> void:
	for i in 4:
		c.draw_circle(p, radio * (1.0 - i * 0.22), Color(col, 0.08 + i * 0.06))
	c.draw_circle(p, maxf(1.0, radio * 0.18), Color(1, 0.97, 0.85))


## Oco enfrente, con las capas de la otra cena (cuerpo con la camisa de esa noche).
func _dibujar_oco(c: Control) -> void:
	var cuerpo: Texture2D = _img.oco_cuerpo_madero if _img.oco_cuerpo_madero else _img.oco_cuerpo
	if cuerpo == null or _img.oco_cabeza == null:
		c.draw_rect(Rect2(186, 102, 108, 110), Color(0.95, 0.93, 0.86))
		c.draw_circle(Vector2(240, 74), 26.0, Color(0.98, 0.82, 0.7))
		return
	var ojos := "vos"
	var cejas := "cejas"
	var boca := "sonrisa"
	var cab := ESQUINA_OCO + Vector2(0, -3 if _hip_salto > 0.0 else 0)
	match _cara_oco:
		"nervioso":
			# No la mira: el plato, la ventana, el mozo… y la sonrisa tiesa.
			ojos = ["plato", "ventana", "plato", "mozo"][int(_mirada_t / 1.3) % 4]
			cejas = "cejas_pregunta"
			boca = "timida"
			if estado == "jugando":
				cab.x += roundf(sin(Time.get_ticks_msec() / 45.0) * 0.6 * nervios)
		"trompita":
			ojos = "sorpresa"
			boca = "trompita" if _img.oco_boca_trompita else "aire"
	if crisis.get("tipo", "") == "hipo" and crisis.get("fase", "") == "salvada":
		ojos = "cerrados"                       # tomando agua (el vaso le tapa la boca)
	elif _susto > 0.0:
		ojos = "sorpresa"
		boca = "aire"
	elif _riendo > 0.0 and _cara_oco != "trompita":
		ojos = "cerrados"
		boca = "risa"
	elif _parpadeo_oco < 0.0 and ojos == "vos":
		ojos = "cerrados"
	# Las capas son de la otra cena (luz de día): acá, un poco más cálidas, de noche.
	var tibio := Color(1, 0.94, 0.86)
	c.draw_texture(cuerpo, ESQUINA_OCO, tibio)
	c.draw_texture(_img.oco_cabeza, cab, tibio)
	for capa in ["ojos_" + ojos, cejas, "boca_" + boca]:
		var tex: Texture2D = _img.get("oco_" + capa)
		if tex:
			c.draw_texture(tex, cab, tibio)
	if _cara_oco == "nervioso" and nervios > 0.45 and _img.oco_rubor:
		c.draw_texture(_img.oco_rubor, cab, Color(1, 1, 1, clampf((nervios - 0.45) * 3.0, 0.0, 1.0)))
	if _cara_oco == "nervioso" and nervios > 0.6:
		if _img.oco_gota:
			c.draw_texture(_img.oco_gota, cab + Vector2(0, roundf(fmod(t * 6.0, 4.0))))
		else:
			var gota := Vector2(272, 58 + fmod(t * 10.0, 8.0))
			c.draw_circle(gota, 2.0, Color(0.7, 0.88, 1.0, 0.9))
			c.draw_colored_polygon(PackedVector2Array([gota + Vector2(-2, 0), gota + Vector2(2, 0), gota + Vector2(0, -4)]),
				Color(0.7, 0.88, 1.0, 0.9))


func _dibujar_plato(c: Control, clave: String, p: Vector2, estado_plato: int) -> void:
	var tex: Texture2D = _img.get(clave)
	if tex:
		c.draw_texture(tex, (p - tex.get_size() / 2.0).round())
		return
	c.draw_set_transform(p, 0.0, Vector2(1.0, 0.4))
	c.draw_circle(Vector2.ZERO, 28.0, Color(0.97, 0.97, 0.95))
	c.draw_circle(Vector2.ZERO, 20.0, Color(0.9, 0.9, 0.88))
	if estado_plato < 2:
		c.draw_circle(Vector2.ZERO, 16.0 - estado_plato * 7.0, Color(0.85, 0.35, 0.2) if "noquis" in clave else Color(0.95, 0.8, 0.4))
	c.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _dibujar_nube(c: Control, f: Font, n: Dictionary) -> void:
	var tam := _tam_nube(n)
	var p: Vector2 = n.pos
	if n.sacudir > 0.0:
		p.x += sin(n.edad * 70.0) * 2.0
	var aparece := minf(1.0, n.edad / 0.25)
	var clave := "nube_oscura" if n.oscura else ("nube_grande" if n.grande else "nube_chica")
	var r := Rect2(p - tam * aparece / 2.0, tam * aparece)
	if _img[clave]:
		c.draw_texture_rect(_img[clave], r, false)
	else:
		var relleno := Color(0.38, 0.36, 0.48) if n.oscura else Color(0.95, 0.93, 1.0)
		var borde := Color(0.2, 0.18, 0.28) if n.oscura else Color(0.5, 0.44, 0.62)
		for i in 5:
			var b := r.position + Vector2(r.size.x * (0.12 + i * 0.19), r.size.y * (0.3 if i % 2 == 0 else 0.7))
			c.draw_circle(b, r.size.y * 0.42 + 1.0, borde)
		for i in 5:
			var b := r.position + Vector2(r.size.x * (0.12 + i * 0.19), r.size.y * (0.3 if i % 2 == 0 else 0.7))
			c.draw_circle(b, r.size.y * 0.42, relleno)
	if aparece < 1.0:
		return
	# Las bolitas que la unen a la cabeza de Oco, mientras está cerca.
	if not n.oscura and n.edad < 1.6:
		var cabeza: Vector2 = _pos.cabeza_oco
		for i in 2:
			var b := cabeza.lerp(p + Vector2(0, tam.y / 2.0), 0.35 + i * 0.3)
			c.draw_circle(b, 2.5 + i, Color(0.5, 0.44, 0.62, 0.8))
			c.draw_circle(b, 1.6 + i, Color(0.95, 0.93, 1.0, 0.9))
	var col := Color(0.92, 0.9, 1.0) if n.oscura else Color(0.3, 0.24, 0.42)
	var lineas: Array = n.lineas
	var y := p.y - (lineas.size() - 1) * 4.5 + 3.0
	for l in lineas:
		c.draw_string(f, Vector2(p.x - tam.x / 2.0, y), l, HORIZONTAL_ALIGNMENT_CENTER, tam.x, 8, col)
		y += 9.0
	if n.vida >= 2 and not n.oscura:
		c.draw_string(f, Vector2(p.x + tam.x / 2.0 - 10, p.y - tam.y / 2.0 + 8), "×2", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.5, 0.44, 0.62))


func _dibujar_puf(c: Control, f: Dictionary) -> void:
	var tex: Texture2D = _img.nube_puf
	if tex:
		var w := tex.get_width() / 4.0
		var cuadro := mini(3, int(f.t / 0.1))
		c.draw_texture_rect_region(tex, Rect2(f.pos - Vector2(w, tex.get_height()) / 2.0, Vector2(w, tex.get_height())),
			Rect2(cuadro * w, 0, w, tex.get_height()))
		return
	c.draw_arc(f.pos, 10.0 + f.t * 60.0, 0, TAU, 24, Color(1, 1, 1, 1.0 - f.t / 0.4), 2.0)


func _barra(c: Control, f: Font, r: Rect2, valor: float, col: Color, nombre: String, lleno: bool) -> void:
	c.draw_string_outline(f, r.position + Vector2(0, -1), nombre, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, 4, Color(0.12, 0.06, 0.1))
	c.draw_string(f, r.position + Vector2(0, -1), nombre, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 0.95, 0.85))
	var b := Rect2(r.position + Vector2(0, 2), r.size)
	c.draw_rect(b.grow(1), Color(0.12, 0.06, 0.1))
	c.draw_rect(b, Color(0.25, 0.2, 0.28))
	c.draw_rect(Rect2(b.position, Vector2(b.size.x * clampf(valor, 0, 1), b.size.y)), col.lightened(0.25) if lleno else col)


func _fondo_provisorio(c: Control) -> void:
	c.draw_rect(Rect2(0, 0, 480, 270), Color(0.06, 0.07, 0.16))
	for i in 30:
		var x := fmod(i * 53.0, 480.0)
		c.draw_circle(Vector2(x, 20 + (i * 17) % 90), 22 + (i % 3) * 8, Color(0.08, 0.16, 0.1))
	c.draw_colored_polygon(PackedVector2Array([Vector2(-20, 110), Vector2(150, 60), Vector2(230, 110)]), Color(0.86, 0.8, 0.64))
	c.draw_rect(Rect2(0, 110, 480, 100), Color(0.22, 0.14, 0.12))
	_brillo(c, Vector2(440, 120), 40.0, Color(1, 0.75, 0.4))


# --- Bot ------------------------------------------------------------------------------------------------

var _bot_t := 0.0

func _bot(delta: float) -> void:
	_bot_t -= delta
	if _bot_t > 0.0:
		return
	_bot_t = 0.35
	# El bot salva todo menos el celular (para probar los dos caminos). Una foto de cada lío (y de cómo se salvó).
	if not crisis.is_empty() and crisis.fase == "salvada" and crisis.t > 0.3 and not crisis.has("foto2"):
		crisis["foto2"] = true
		var z2 = get_parent()
		if z2 != null and z2.has_method("bot_foto"):
			z2.bot_foto("madero_lio_" + String(crisis.tipo) + "_salvada")
	if not crisis.is_empty() and crisis.fase == "peligro":
		if not crisis.has("foto"):
			crisis["foto"] = true
			var z = get_parent()
			if z != null and z.has_method("bot_foto"):
				z.bot_foto("madero_lio_" + String(crisis.tipo))
			_bot_t = 0.5
			return
		if crisis.tipo != "celular":
			_click_crisis(_punto_crisis())
			return
	if risa >= 1.0 and nubes.size() >= 3:
		_reir()
		return
	var vivas := nubes.filter(func(n): return n.vida > 0 and n.edad > 0.3)
	if not vivas.is_empty():
		_pegar(vivas[0])
	if t > 6.0 and t < 6.5:
		_foto_bot()


func _foto_bot() -> void:
	var z = get_parent()
	if z != null and z.has_method("bot_foto"):
		z.bot_foto("madero_cena")
