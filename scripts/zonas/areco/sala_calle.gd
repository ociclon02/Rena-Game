extends "res://scripts/zonas/areco/sala_areco.gd"
## La esquina de Areco (Oco, 21/12): iban caminando y vieron que la vereda tenía baldosas con dibujitos
## pintados; se pusieron a mirarlas, y desde una puerta en la esquina un señor les dijo "pasen nomás, pasen".
##
## En el juego: 8 baldosas pintadas en la vereda; cada una se mira de cerca. Después de mirar tres (o de un
## rato), la voz desde la puerta; el pintor aparece en la puerta y se entra al taller.

const PROVISORIO := {
	"limites": [8, 182, 464, 80],
	"marcas": {"entrada": [24, 230], "puerta_taller": [440, 214]},
}
const BALDOSAS := 8
const PARA_LA_VOZ := 3
const SEGUNDOS_PARA_LA_VOZ := 28.0

var _baldosas: Array = []                  ## los bloques
var _vistas := {}                          ## índice -> true
var _puerta: Bloque
var _pintor: Personaje
var _espera := 0.0


func construir() -> void:
	cargar("calle", PROVISORIO)
	for i in BALDOSAS:
		var clave := "baldosa_%d" % (i + 1)
		var p: Vector2 = marcas.get(clave, Vector2(56 + i * 44, 228 + (i % 2) * 14))
		marcas[clave] = p
		var b := lugar(p + Vector2(0, -6), Vector2(16, 12), p + Vector2(0, 8), "boton_baldosa", _mirar_baldosa.bind(i))
		_baldosas.append(b)
	_puerta = lugar(marcas.puerta_taller + Vector2(0, -30), Vector2(34, 56), marcas.puerta_taller, "boton_puerta", _entrar)
	_pintor = personaje(marcas.puerta_taller + Vector2(10, -4), Vector2(12, 22), Color(0.55, 0.35, 0.2), "El pintor",
		_hablar_pintor)
	if Personaje.tiene_sprites("pintor"):
		_pintor.aspecto = "pintor"
	_pintor.visible = false
	# Que el mundo se mueva (pulido, Oco 21/12).
	Ambiente.poner(self, Ambiente.animadas("areco/calle") + [{"tipo": "pajaros", "rect": Rect2(0, 6, 480, 40)}, {"tipo": "nubes", "rect": Rect2(0, 4, 480, 30), "cantidad": 2}])

func al_entrar(desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	traer_a_oco(punto_entrada(desde) + Vector2(-16, -6))
	_pintor.visible = zona.flags.get("pasen", false)


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("llegada", false):
		zona.flags["llegada"] = true
		await Guion.correr("areco/llegada", self)
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	return texto("objetivo_entrar") if zona.flags.get("pasen", false) else texto("objetivo_baldosas")


func _process(delta: float) -> void:
	if zona == null or zona.sala_actual != self:
		return
	fuera_de_obstaculos(zona.rena)
	if zona.oco:
		fuera_de_obstaculos(zona.oco)
	if zona.flags.get("pasen", false):
		return
	if zona.bloqueado or Dialogo.activo:
		return
	_espera += delta
	if _espera > SEGUNDOS_PARA_LA_VOZ:
		_pasen()


func _mirar_baldosa(i: int) -> void:
	var ruta := ARTE + "baldosa_%d.png" % (i + 1)
	var tex: Texture2D = load(ruta) if ResourceLoader.exists(ruta) else _baldosa_provisoria(i)
	zona.rena.direccion = "abajo"
	await Vista.mostrar(zona, [{"textura": tex, "titulo": texto("baldosa"), "foto": "baldosa_%d" % (i + 1)}])
	_vistas[i] = true
	if _vistas.size() >= PARA_LA_VOZ and not zona.flags.get("pasen", false):
		await get_tree().create_timer(0.4).timeout
		_pasen()


func _baldosa_provisoria(i: int) -> Texture2D:
	var im := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	im.fill(Color("#e9dcc0"))
	var col := Color.from_hsv(i / 8.0, 0.6, 0.75)
	im.fill_rect(Rect2i(16, 16, 32, 32), col)
	return ImageTexture.create_from_image(im)


func _pasen() -> void:
	if zona.flags.get("pasen", false):
		return
	zona.flags["pasen"] = true
	zona.bloqueado = true
	await Guion.correr("areco/pasen", self)
	_pintor.visible = true
	zona.bloqueado = false
	zona.guardar_progreso()
	zona.hud.set_objetivo(texto_objetivo())


func _hablar_pintor() -> void:
	await Guion.correr("areco/pasen", self)


func _entrar() -> void:
	if not zona.flags.get("pasen", false):
		await Guion.correr("areco/oco", self)
		return
	await zona.cambiar_sala("taller", "calle")


func dibujar_provisorio() -> void:
	for i in BALDOSAS:
		var p: Vector2 = marcas["baldosa_%d" % (i + 1)]
		draw_rect(Rect2(p - Vector2(7, 5), Vector2(14, 10)), Color.from_hsv(i / 8.0, 0.5, 0.8))
	var pt: Vector2 = marcas.puerta_taller
	draw_rect(Rect2(pt + Vector2(-16, -58), Vector2(32, 50)), Color(0.4, 0.25, 0.15))


func bot() -> void:
	await zona.bot_esperar_libre()
	await zona.bot_foto("areco_calle")
	for i in PARA_LA_VOZ:
		await bot_usar(_baldosas[i * 2])
	while is_inside_tree() and not zona.flags.get("pasen", false):
		await get_tree().process_frame
	await zona.bot_esperar_libre()
	await zona.bot_foto("areco_pasen")
	await bot_usar(_puerta)
