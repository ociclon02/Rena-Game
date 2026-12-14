extends Zona
## Prototipo de la zona "Las rifas", en cajas grises. Ver docs/diseno.md, sección 4.1.
##
## Lo común a todas las zonas (Rena, Duna, Oco, salas, clicks, olfato) está en `Zona`.
## Acá sólo va lo propio de las rifas: el contador, las frases de Oco y el final.
## Cada sala (pasillo, aula, biblioteca) es su propio script en esta carpeta.

const SalaPasillo := preload("res://scripts/zonas/rifas/pasillo.gd")
const SalaAula := preload("res://scripts/zonas/rifas/aula.gd")
const SalaBiblioteca := preload("res://scripts/zonas/rifas/biblioteca.gd")

const META := 20

const FRASES_OCO := [
	"¿Vamos? Las rifas no se venden solas.",
	"No, no estoy nervioso. ¿Por qué? ¿Se nota?",
	"Si vendemos todas hoy, te debo una. Bah, dos.",
	"Duna vende más que yo. Es la cara.",
]

var rifas := 0
var stats := {"atrapada": 0, "shh": 0, "que": 0}

var _i_oco := 0


func _init() -> void:
	con_oco = true


func crear_salas() -> Dictionary:
	return {
		"pasillo": SalaPasillo.new(),
		"aula": SalaAula.new(),
		"biblioteca": SalaBiblioteca.new(),
	}


func sala_inicial() -> String:
	return "pasillo"


func preparar() -> void:
	Dialogo.oco_dijo_que.connect(func() -> void: stats["que"] += 1)
	hud.set_contador(0, META)


# --- Acciones de la zona ------------------------------------------------------

func vender(a_quien: Node2D, cuantas := 1) -> void:
	rifas += cuantas
	hud.set_contador(rifas, META)
	var arriba: Vector2 = a_quien.position + Vector2(0, -a_quien.tamano.y)
	Efectos.confeti(sala_actual, arriba)
	Efectos.texto_flotante(sala_actual, arriba + Vector2(16, 4), "+%d" % cuantas)
	if a_quien is Personaje:
		a_quien.saltar()
	rena.saltar()


func hablar_con_oco() -> void:
	oco.saltar()
	Efectos.burbuja(oco, FRASES_OCO[_i_oco % FRASES_OCO.size()], 2.2, oco.tamano.y)
	_i_oco += 1


func comprobar_fin() -> void:
	if flags.get("aula_completa", false) and flags.get("biblio_completa", false) and not flags.get("fin", false):
		flags["fin"] = true
		bloqueado = true
		await Dialogo.decir("Oco", "¡%d rifas! ¡Vamos por la mitad!" % rifas)
		await Dialogo.decir("Oco", "El buffet, el grupo de estudio y el que \"ya compró\" van a tener que esperar a la próxima versión del prototipo.")
		await Dialogo.decir("Oco", "Gracias por la ayuda, eh. En serio.")
		_mostrar_fin()


func _mostrar_fin() -> void:
	var capa := CanvasLayer.new()
	capa.layer = 30
	add_child(capa)
	var fondo := ColorRect.new()
	fondo.color = Color(0, 0, 0, 0.55)
	fondo.set_anchors_preset(Control.PRESET_FULL_RECT)
	capa.add_child(fondo)
	var panel := Ui.panel(Ui.estilo_panel(Ui.CREMA, Ui.MARRON, 8, 12))
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	capa.add_child(panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 4)
	panel.add_child(caja)
	var titulo := Ui.etiqueta("Fin del prototipo", 14, Ui.ROSA)
	titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caja.add_child(titulo)
	for linea in [
		"Rifas vendidas: %d/%d" % [rifas, META],
		"Veces que te agarró el profe: %d" % stats["atrapada"],
		"Veces que la bibliotecaria hizo \"Shhh\": %d" % stats["shh"],
		"Oco dijo \"¿qué?\": %d" % stats["que"],
	]:
		caja.add_child(Ui.etiqueta(linea, 9))
	var boton := Ui.boton("Jugar de nuevo", 9)
	boton.alignment = HORIZONTAL_ALIGNMENT_CENTER
	boton.pressed.connect(func() -> void: get_tree().reload_current_scene())
	caja.add_child(boton)


# --- Bot de prueba (sólo con el argumento --bot) --------------------------------

func bot() -> void:
	var pasillo = salas["pasillo"]
	var aula = salas["aula"]
	var biblio = salas["biblioteca"]
	await bot_esperar_libre()
	await bot_foto("01_pasillo")

	click_en(pasillo.puerta_aula.position + Vector2(0, -20))
	await bot_esperar_sala(aula)
	await bot_foto("02_aula")
	for i in aula.alumnos.size():
		var alumno: Personaje = aula.alumnos[i]
		if i == 2:
			while aula.estado != SalaAula.MIRANDO:
				await get_tree().process_frame
			click_en(alumno.position + Vector2(0, -8))
			await get_tree().create_timer(0.9).timeout
			await bot_foto("03_atrapada")
			await bot_esperar_libre()
		while aula.estado != SalaAula.ESCRIBIENDO or aula.ocupado():
			await get_tree().process_frame
		click_en(alumno.position + Vector2(0, -8))
		await get_tree().create_timer(0.3).timeout
		if i == 0:
			await bot_foto("04_aula_caminando")
		await bot_esperar_quieta()
		await get_tree().create_timer(0.3).timeout
		if i == 0:
			await bot_foto("05_aula_venta")
		print("[bot] aula: rifas=%d estado=%d" % [rifas, aula.estado])
	await bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await bot_esperar_libre()
	await bot_foto("06_aula_fin")
	click_en(Vector2(240, 266))
	await bot_esperar_sala(pasillo)
	await get_tree().create_timer(0.5).timeout
	await bot_esperar_libre()

	olfatear()
	await get_tree().create_timer(0.6).timeout
	await bot_foto("07_olfato")
	click_en(pasillo.puerta_biblio.position + Vector2(0, -20))
	await bot_esperar_sala(biblio)
	await bot_foto("08_biblio")
	for e in biblio.estudiantes:
		var primera := true
		while not biblio.vendidos.has(e):
			await bot_esperar_libre()
			if biblio.vendidos.has(e):
				break
			click_en(e.position + Vector2(0, -8))
			await get_tree().create_timer(2.2).timeout
			if primera:
				await bot_foto("09_mimica_%s" % e.nombre)
				primera = false
		await bot_esperar_libre()
		print("[bot] biblio: rifas=%d ruido=%d" % [rifas, biblio.ruido])
	await bot_esperar_libre()
	await get_tree().create_timer(1.0).timeout
	await bot_esperar_libre()
	click_en(Vector2(240, 266))
	await bot_esperar_sala(pasillo)
	while not flags.get("fin", false):
		await get_tree().process_frame
	await get_tree().process_frame
	while Dialogo.activo:
		await get_tree().process_frame
	await get_tree().create_timer(0.6).timeout
	await bot_foto("10_fin")
	print("[bot] FIN rifas=%d stats=%s" % [rifas, stats])
	get_tree().quit()
