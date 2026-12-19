extends Zona
## El cumple de Facu (la primera zona), en cajas grises. Ficha: docs/zonas/cumple_facu.md.
##
## La jugadora maneja a Duna, que hace lío en el living para que el Oco de esa época y la Rena de esa
## época se crucen. Hacen falta 3 cruces; en cada uno, "Operación Conquista" (las tarjetas, que suben
## o bajan la química). Al tercero, la foto del GM, y cierra. Todo pasa en una sola sala: `living.gd`.
## Textos en `dialogos/facu.txt`.

const SalaLiving := preload("res://scripts/zonas/facu/living.gd")
const CRUCES_NECESARIOS := 3
const TRAVESURAS := ["sanguche", "anteojos", "tele", "picada", "sillon", "globo", "guitarra", "manga"]
const QUIMICA_INICIAL := 20
const QUIMICA_POR_PUNTO := 7
const QUIMICA_ALTA := 60

var cruces := 0
var quimica := QUIMICA_INICIAL                  ## 0 a 100
var travesuras: Array = []                      ## las que ya hizo (para el aviso de "travesura nueva")

var _panel_quimica: PanelContainer
var _barra_quimica: Control


func _init() -> void:
	id_zona = "facu"
	musica = "cuarto"
	controla_a_duna = true


func crear_salas() -> Dictionary:
	return {"living": SalaLiving.new()}


func sala_inicial() -> String:
	return "living"


func preparar() -> void:
	hud.etiqueta_contador = Guion.texto("facu/textos", "contador")
	hud.set_contador(0, CRUCES_NECESARIOS)
	_crear_barra_quimica()


func progreso_extra() -> Dictionary:
	return {"cruces": cruces, "quimica": quimica, "travesuras": travesuras}


func restaurar_progreso(extra: Dictionary) -> void:
	cruces = int(extra.get("cruces", 0))
	quimica = int(extra.get("quimica", QUIMICA_INICIAL))
	travesuras = extra.get("travesuras", [])
	hud.set_contador(cruces, CRUCES_NECESARIOS)
	_panel_quimica.visible = cruces > 0
	_barra_quimica.queue_redraw()


## Si se cerró el juego después del tercer cruce, retoma desde la foto.
func al_empezar() -> void:
	if cruces >= CRUCES_NECESARIOS:
		await _final()


func sumar_cruce() -> void:
	cruces += 1
	hud.set_contador(cruces, CRUCES_NECESARIOS)
	guardar_progreso()
	if cruces >= CRUCES_NECESARIOS:
		await _final()


func _final() -> void:
	await salas["living"].foto_del_gm()
	flags["quimica_alta"] = quimica >= QUIMICA_ALTA
	flags["travesuras_hechas"] = travesuras.size()
	flags["travesuras_total"] = TRAVESURAS.size()
	await cerrar_zona("cierre")


# --- Travesuras y química -----------------------------------------------------------

## La primera vez que Duna hace cada travesura, aparece un aviso.
func anotar_travesura(id: String) -> void:
	if id in travesuras:
		return
	travesuras.append(id)
	hud.aviso(Guion.texto("facu/textos", "travesura_nueva", {
		"cual": Guion.texto("facu/textos", "travesura_" + id),
		"n": travesuras.size(), "total": TRAVESURAS.size()}))
	Sonido.efecto("brillo")
	guardar_progreso()


## Suma (o resta) química según los puntos de las tarjetas, con un numerito arriba de Rena.
func sumar_quimica(puntos: int, donde: Vector2) -> void:
	quimica = clampi(quimica + puntos * QUIMICA_POR_PUNTO, 0, 100)
	_panel_quimica.visible = true
	_barra_quimica.queue_redraw()
	var texto := "%+d %s" % [puntos, Guion.texto("facu/textos", "quimica")]
	var color := Color(0.95, 0.4, 0.55) if puntos >= 0 else Color(0.5, 0.5, 0.6)
	Efectos.texto_flotante(sala_actual, donde + Vector2(0, -30), texto, color)
	Sonido.efecto("venta" if puntos > 0 else ("fallo" if puntos < 0 else "click"))
	guardar_progreso()


func _crear_barra_quimica() -> void:
	_panel_quimica = Ui.panel(Ui.estilo_panel(Color(1, 0.93, 0.93), Color(0.7, 0.35, 0.45), 5, 4))
	_panel_quimica.position = Vector2(6, 32)
	var fila := HBoxContainer.new()
	fila.add_theme_constant_override("separation", 5)
	fila.add_child(Ui.etiqueta(Guion.texto("facu/textos", "quimica").to_upper(), 8, Color(0.6, 0.25, 0.35)))
	_barra_quimica = Control.new()
	_barra_quimica.custom_minimum_size = Vector2(64, 8)
	_barra_quimica.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_barra_quimica.draw.connect(_dibujar_quimica)
	fila.add_child(_barra_quimica)
	_panel_quimica.add_child(fila)
	_panel_quimica.visible = false        # aparece después de la primera Operación Conquista
	hud.get_child(0).add_child(_panel_quimica)


func _dibujar_quimica() -> void:
	var r := Rect2(Vector2.ZERO, _barra_quimica.size)
	_barra_quimica.draw_style_box(Ui.textura("barra_fondo", [3, 3, 3, 3], [0, 0, 0, 0]), r)
	var ancho := roundf((r.size.x - 2.0) * quimica / 100.0)
	if ancho >= 3.0:
		_barra_quimica.draw_style_box(Ui.textura("barra_relleno", [1, 2, 2, 2], [0, 0, 0, 0]),
				Rect2(1, 1, ancho, r.size.y - 2.0))


# --- Bot de prueba ------------------------------------------------------------

func bot() -> void:
	await salas["living"].bot()
