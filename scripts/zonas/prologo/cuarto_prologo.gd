extends "res://scripts/zonas/cuarto/habitacion.gd"
## El prólogo, "El día que te fuiste": el cuarto de Rena el día que Oco se va de viaje (es la misma
## habitación del hub, todavía sin la pared de fotos). Hace de tutorial:
##   1. Mirar el cuarto (caminar y tocar cosas: click, o flechitas + Espacio).
##   2. Suena el timbre: es Duna, sola, con un regalo en la boca. Lo deja a los pies de Rena.
##   3. El regalo tiene un post-it: "No toques esto, todavía no está terminado." Lo toca (o Duna insiste).
##   4. Se abre: aparece la pared de fotos, y la voz de Oco desde adentro: "¿Me venís a buscar?".
##   5. El olfato de Duna y la caricia; el primer pedazo de la carta; y al cuarto (el hub).
## Textos en `dialogos/prologo.txt`.

const COSAS_PARA_EL_TIMBRE := 2

var regalo: Bloque
var _tocadas := {}
var _regalo_en_la_boca := false


func construir() -> void:
	con_pared = false
	super()
	regalo = bloque(Vector2.ZERO, Vector2(14, 10), Color(0.85, 0.35, 0.4), "", "El regalo de Oco", _tocar_regalo)
	regalo.visible = false
	regalo.clickeable = false


func al_entrar(_desde: String) -> void:
	var duna: Personaje = zona.duna
	zona.mover_a_sala(duna, self)
	duna.visible = true
	if zona.flags.get("regalo_abierto", false):
		armar_pared()
		duna.position = zona.rena.position + Vector2(-16, 6)
		duna.seguir_a = zona.rena
	elif zona.flags.get("duna_llego", false):
		duna.position = Vector2(240, 200)
		duna.seguir_a = zona.rena
		_dejar_regalo(Vector2(256, 204))
	else:
		duna.visible = false
		duna.seguir_a = null
		duna.position = marcas["puerta"]


func despues_de_entrar(_desde: String) -> void:
	if not zona.flags.get("inicio", false):
		await Guion.correr("prologo/inicio", self)
	if zona.flags.get("regalo_abierto", false):
		await _final()
		return
	zona.hud.set_objetivo(texto_objetivo())


func texto_objetivo() -> String:
	var f: Dictionary = zona.flags
	if f.get("regalo_abierto", false):
		return ""
	if f.get("duna_llego", false):
		return Guion.texto("prologo/textos", "objetivo_regalo")
	if f.get("timbre", false):
		return Guion.texto("prologo/textos", "objetivo_puerta")
	return Guion.texto("prologo/textos", "objetivo_cuarto")


func objetivo_olfato() -> Variant:
	var f: Dictionary = zona.flags
	if f.get("duna_llego", false):
		return regalo.position
	if f.get("timbre", false):
		return puerta.punto_llegada()
	return ventana.punto_llegada()


func _process(delta: float) -> void:
	super(delta)
	if _regalo_en_la_boca:
		var duna: Personaje = zona.duna
		regalo.position = duna.position + Vector2(duna.mirando * 8.0, 2)


# --- 1. Mirar el cuarto -----------------------------------------------------------

func _mirar(cosa: String) -> void:
	await Guion.correr("prologo/mirar_" + cosa, self)
	if zona.flags.get("timbre", false):
		return
	_tocadas[cosa] = true
	if _tocadas.size() >= COSAS_PARA_EL_TIMBRE:
		await get_tree().create_timer(0.6).timeout
		await Guion.correr("prologo/timbre", self)
		zona.hud.set_objetivo(texto_objetivo())


func _cama() -> void:
	await _mirar("cama")


func _ventana() -> void:
	await _mirar("ventana")


func _carta() -> void:
	await _mirar("escritorio")


func _velas() -> void:
	await _mirar("mesita")


func _buzon() -> void:
	await _mirar("buzon")


# --- 2. Duna en la puerta -----------------------------------------------------------

func _puerta() -> void:
	if not zona.flags.get("timbre", false) or zona.flags.get("duna_llego", false):
		await Guion.correr("prologo/mirar_puerta", self)
		return
	zona.flags["duna_llego"] = true
	Sonido.efecto("puerta")
	var duna: Personaje = zona.duna
	duna.position = marcas["puerta"] + Vector2(0, 4)
	duna.visible = true
	duna.modulate.a = 0.0
	duna.create_tween().tween_property(duna, "modulate:a", 1.0, 0.3)
	regalo.visible = true
	_regalo_en_la_boca = true
	await Guion.correr("prologo/duna_llega", self)
	_regalo_en_la_boca = false
	_dejar_regalo(duna.position + Vector2(18, 4))
	duna.seguir_a = zona.rena
	zona.hud.set_objetivo(texto_objetivo())


func _dejar_regalo(donde: Vector2) -> void:
	regalo.visible = true
	regalo.position = donde
	regalo.clickeable = true
	if regalo not in clickeables:
		clickeables.append(regalo)


# --- 3 y 4. El regalo ----------------------------------------------------------------

func _tocar_regalo() -> void:
	await Guion.correr("prologo/regalo", self)
	if zona.flags.get("regalo_abierto", false):
		await _final()


## `[duna_empuja]`: si no lo quiere tocar, Duna se lo acerca con el hocico.
func duna_empuja() -> void:
	var duna: Personaje = zona.duna
	duna.ir_a(regalo.position + Vector2(-10, 0))
	await duna.llego
	var hacia: Vector2 = (zona.rena.position - regalo.position).normalized() * 12.0
	var tw := regalo.create_tween()
	tw.tween_property(regalo, "position", regalo.position + hacia, 0.3)
	duna.saltar()
	await tw.finished


## `[abrir_regalo]`: se abre, y aparece la pared de fotos.
func abrir_regalo() -> void:
	zona.flags["regalo_abierto"] = true
	regalo.clickeable = false
	var capa := CanvasLayer.new()
	capa.layer = 16
	add_child(capa)
	var flash := ColorRect.new()
	flash.color = Color(1, 1, 1, 0)
	flash.set_anchors_preset(Control.PRESET_FULL_RECT)
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	capa.add_child(flash)
	Sonido.efecto("brillo")
	var tw := flash.create_tween()
	tw.tween_property(flash, "color:a", 1.0, 0.25)
	await tw.finished
	regalo.visible = false
	armar_pared()
	Efectos.temblor(zona, 3.0, 0.3)
	tw = flash.create_tween()
	tw.tween_property(flash, "color:a", 0.0, 0.8)
	await tw.finished
	capa.queue_free()
	Efectos.confeti(self, Vector2(240, 60))
	zona.guardar_progreso()


# --- 5. El final ----------------------------------------------------------------------

func _final() -> void:
	zona.hud.set_objetivo("")
	await Guion.correr("prologo/despues", self)
	await zona.cerrar_zona("cierre")


# --- Bot de prueba ------------------------------------------------------------------

func bot() -> void:
	var z = zona
	await z.bot_esperar_libre()
	await z.bot_foto("p01_cuarto")
	for c in [ventana, mesita]:
		z.click_en(c.position + Vector2(0, -4))
		await z.bot_esperar(0.3)
		await z.bot_esperar_quieta()
		await z.bot_esperar_libre()
	while not z.flags.get("timbre", false):
		await get_tree().process_frame
	await z.bot_esperar_libre()
	z.click_en(puerta.position + Vector2(0, -20))
	while not z.flags.get("duna_llego", false):
		await get_tree().process_frame
	await z.bot_esperar(0.5)
	await z.bot_foto("p02_duna")
	await z.bot_esperar_libre()
	if "--bot-no-tocar" in OS.get_cmdline_user_args():
		# La primera vez, "No tocarlo" (Duna se lo acerca); la segunda, sí.
		Dialogo.eleccion_automatica = func(opciones: Array) -> int: return opciones.size() - 1
		z.click_en(regalo.position + Vector2(0, -4))
		await z.bot_esperar(1.0)
		await z.bot_esperar_libre()
		Dialogo.eleccion_automatica = Callable()
		print("[bot] prólogo: no lo tocó; regalo en %s" % regalo.position)
	z.click_en(regalo.position + Vector2(0, -4))
	while not z.flags.get("regalo_abierto", false):
		await get_tree().process_frame
	await z.bot_esperar(1.5)
	await z.bot_foto("p03_pared")
	print("[bot] prólogo: regalo abierto")
