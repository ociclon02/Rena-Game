extends CanvasLayer
## Caja de diálogo global (autoload `Dialogo`). Se usa con `await`:
##
##     await Dialogo.decir("Oco", "¡Hola!")
##     var i := await Dialogo.elegir(["Sí", "No"], "", "¿Vamos?")
##
## Los textos no se escriben en el código: salen de `dialogos/` a través de `Guion`.
## `expresion` es la cara del retrato ("risa", "que"…).
##
## Retratos: si existe `arte/retratos/<quien>/<expresion>.png`, aparece arriba de la caja
## (Rena a la izquierda, el resto a la derecha). Si falta esa expresión, usa `neutral.png`;
## si no hay carpeta para ese personaje, no muestra retrato. Ver arte/fuentes/preparar_retratos.py.
##
## Mientras está abierta, `activo` es true y el resto del juego no recibe clicks.
## Si Oco dice una línea que empieza con "¿Qué?", se suma solo al contador de los créditos.

signal _avanzar
signal _elegido(indice: int)
signal oco_dijo_que

const LETRAS_POR_SEGUNDO := 50.0

const COLORES := {
	"Oco": Color(0.22, 0.42, 0.8),
	"Rena": Color(0.8, 0.28, 0.48),
	"Rena de antes": Color(0.85, 0.45, 0.25),
	"Susana": Color(0.55, 0.4, 0.7),
	"Profe": Color(0.35, 0.35, 0.42),
	"Bibliotecaria": Color(0.5, 0.3, 0.65),
}
const COLOR_POR_DEFECTO := Color(0.35, 0.5, 0.35)

const CARPETA_RETRATOS := "res://arte/retratos"
const LADO_RETRATO := 112.0
const SOLAPA_RETRATO := 30.0          ## cuánto del retrato queda tapado por la caja (el pecho)
const MARGEN_RETRATO := 16.0          ## distancia al borde de la pantalla
const A_LA_IZQUIERDA := ["Rena"]      ## los demás hablan desde la derecha

var activo := false
## Para pruebas automáticas: avanza solo y elige la primera opción…
var auto_avance := false
## …o la que diga esta función (recibe las opciones, devuelve el índice). Sólo para el bot.
var eleccion_automatica := Callable()

var _mostrando := false
var _escribiendo := false
var _con_opciones := false
var _tween: Tween

var _panel: PanelContainer
var _nombre: Label
var _placa: PanelContainer            ## la plaquita amarilla donde va el nombre
var _texto: Label
var _opciones: VBoxContainer
var _seguir: TextureRect
var _retrato: TextureRect
var _retrato_de := ""                 ## "quien/expresion" que se está mostrando
var _retratos := {}                   ## caché: "quien/expresion" -> Texture2D o null
var _avisados := {}
var _entrada := 0.0
var _quien := ""                      ## quién habla (para el tono de la "voz")
var _letras_sonadas := 0                   ## desplazamiento de la animación de entrada del retrato


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	_construir()
	_panel.hide()


func decir(quien: String, texto: String, expresion := "") -> void:
	_mostrar(quien, texto, expresion)
	if auto_avance:
		await get_tree().create_timer(0.35 + texto.length() * 0.01).timeout
	else:
		await _avanzar
	_terminar()


func elegir(opciones: Array, quien := "", texto := "", expresion := "") -> int:
	_mostrar(quien, texto, expresion)
	_terminar_de_escribir()
	_con_opciones = true
	_seguir.hide()
	for hijo in _opciones.get_children():
		hijo.queue_free()
	for i in opciones.size():
		var boton := Ui.boton("%d. %s" % [i + 1, opciones[i]], 9, "elegir")
		boton.pressed.connect(func() -> void: _elegido.emit(i))
		_opciones.add_child(boton)
	_opciones.show()
	_ajustar_alto.call_deferred()
	var elegido := 0
	if auto_avance:
		await get_tree().create_timer(0.5).timeout
		if eleccion_automatica.is_valid():
			elegido = eleccion_automatica.call(opciones)
	else:
		elegido = await _elegido
	_con_opciones = false
	_opciones.hide()
	for hijo in _opciones.get_children():
		hijo.queue_free()
	_terminar()
	return elegido


func _mostrar(quien: String, texto: String, expresion := "") -> void:
	if quien.begins_with("Oco") and texto.begins_with("¿Qué?"):
		Estado.oco_dijo_que()
		oco_dijo_que.emit()
	_mostrando = true
	activo = true
	_panel.show()
	_placa.visible = quien != ""
	_nombre.text = quien
	_quien = quien
	_letras_sonadas = 0
	_nombre.add_theme_color_override("font_color", COLORES.get(quien, COLOR_POR_DEFECTO))
	_poner_retrato(quien, expresion)
	_texto.visible = texto != ""
	_texto.text = texto
	_texto.visible_ratio = 0.0
	_escribiendo = true
	_seguir.hide()
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_texto, "visible_ratio", 1.0, maxf(0.05, texto.length() / LETRAS_POR_SEGUNDO))
	_tween.tween_callback(_terminar_de_escribir)
	_ajustar_alto.call_deferred()


func _terminar_de_escribir() -> void:
	if _tween:
		_tween.kill()
	_texto.visible_ratio = 1.0
	_escribiendo = false
	if not _con_opciones:
		_seguir.show()


func _terminar() -> void:
	_mostrando = false
	_quizas_ocultar.call_deferred()


func _quizas_ocultar() -> void:
	if not _mostrando:
		_panel.hide()
		_retrato.hide()
		_retrato_de = ""
		activo = false


## El panel crece hacia arriba según el contenido; acá se lo achica de nuevo.
func _ajustar_alto() -> void:
	_panel.offset_top = _panel.offset_bottom


# --- Retratos -----------------------------------------------------------------

func _poner_retrato(quien: String, expresion: String) -> void:
	var tex := retrato(quien, expresion)
	if tex == null:
		_retrato.hide()
		_placa.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		_retrato_de = ""
		return
	var izquierda := quien in A_LA_IZQUIERDA
	_placa.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN if izquierda else Control.SIZE_SHRINK_END
	var clave := "%s/%s" % [quien, expresion]
	if clave == _retrato_de and _retrato.visible:
		return
	var mismo_personaje := _retrato.visible and _retrato_de.get_slice("/", 0) == quien
	_retrato_de = clave
	_retrato.texture = tex
	_retrato.position.x = MARGEN_RETRATO if izquierda else 480.0 - MARGEN_RETRATO - LADO_RETRATO
	_retrato.pivot_offset = Vector2(LADO_RETRATO / 2.0, LADO_RETRATO)
	_retrato.show()
	var tw := create_tween().set_parallel()
	if mismo_personaje:
		# Cambió de cara: un saltito.
		_retrato.scale = Vector2(1.05, 0.95)
		tw.tween_property(_retrato, "scale", Vector2.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		# Entra alguien: aparece subiendo un poquito.
		_retrato.scale = Vector2.ONE
		_retrato.modulate.a = 0.0
		_entrada = 8.0
		tw.tween_property(_retrato, "modulate:a", 1.0, 0.14)
		tw.tween_property(self, "_entrada", 0.0, 0.16).set_ease(Tween.EASE_OUT)
	_acomodar_retrato()


## El retrato de `quien` con esa cara (o el neutral), o null si no tiene.
func retrato(quien: String, expresion := "") -> Texture2D:
	if quien == "":
		return null
	var clave := "%s/%s" % [quien, expresion]
	if _retratos.has(clave):
		return _retratos[clave]
	var carpeta := "%s/%s" % [CARPETA_RETRATOS, _nombre_carpeta(quien)]
	var tex: Texture2D = null
	for cara in [expresion, "neutral"]:
		if cara == "":
			continue
		var ruta := "%s/%s.png" % [carpeta, cara]
		if ResourceLoader.exists(ruta):
			tex = load(ruta)
			break
		if cara == expresion and not _avisados.has(ruta) and DirAccess.dir_exists_absolute(carpeta):
			_avisados[ruta] = true
			push_warning("Falta el retrato %s: uso el neutral" % ruta)
	_retratos[clave] = tex
	return tex


## "Oco" -> "oco", "El que ya compró" -> "el_que_ya_compro"
func _nombre_carpeta(quien: String) -> String:
	var t := quien.to_lower().strip_edges()
	for par in [["á", "a"], ["é", "e"], ["í", "i"], ["ó", "o"], ["ú", "u"], ["ü", "u"], ["ñ", "n"], [" ", "_"]]:
		t = t.replace(par[0], par[1])
	return t


## El retrato se apoya sobre la caja, que cambia de alto según el texto y las opciones.
func _acomodar_retrato() -> void:
	_retrato.position.y = _panel.position.y + SOLAPA_RETRATO - LADO_RETRATO + _entrada


func _process(_delta: float) -> void:
	if _retrato.visible:
		_acomodar_retrato()
	if _escribiendo:
		_sonar_letras()


## Mientras se escribe el texto, suena una "letrita" cada tantas letras, con la voz de quien habla.
func _sonar_letras() -> void:
	var visibles := int(_texto.visible_ratio * _texto.text.length())
	if visibles - _letras_sonadas >= 3:
		_letras_sonadas = visibles
		var letra := _texto.text.substr(maxi(0, visibles - 1), 1)
		if letra.strip_edges() != "":
			Sonido.voz(_quien)


func _input(event: InputEvent) -> void:
	if not _mostrando or auto_avance or get_tree().paused:
		return
	if _con_opciones:
		if event is InputEventKey and event.pressed and not event.echo:
			var indice: int = event.keycode - KEY_1
			if indice >= 0 and indice < _opciones.get_child_count():
				get_viewport().set_input_as_handled()
				Sonido.efecto("elegir")
				_elegido.emit(indice)
		return
	var es_click: bool = event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	if es_click or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		if _escribiendo:
			_terminar_de_escribir()
		else:
			_avanzar.emit()


func _construir() -> void:
	var raiz := Control.new()
	raiz.set_anchors_preset(Control.PRESET_FULL_RECT)
	raiz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(raiz)

	# El retrato va antes que la caja: así la caja le tapa el pecho y parece apoyado.
	_retrato = TextureRect.new()
	_retrato.size = Vector2(LADO_RETRATO, LADO_RETRATO)
	_retrato.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_retrato.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_retrato.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR   # ilustraciones: suave, no pixelado
	_retrato.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_retrato.hide()
	raiz.add_child(_retrato)

	_panel = Ui.panel(Ui.estilo_papel(true, 9))
	_panel.anchor_left = 0.0
	_panel.anchor_right = 1.0
	_panel.anchor_top = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = 10
	_panel.offset_right = -10
	_panel.offset_bottom = -6
	_panel.offset_top = -6
	_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	raiz.add_child(_panel)

	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 3)
	caja.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(caja)

	_placa = Ui.panel(Ui.estilo_placa())
	_placa.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	caja.add_child(_placa)
	_nombre = Ui.etiqueta("", 9)
	_placa.add_child(_nombre)

	var fila := HBoxContainer.new()
	fila.mouse_filter = Control.MOUSE_FILTER_IGNORE
	caja.add_child(fila)

	_texto = Ui.etiqueta("", 9)
	_texto.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_texto.custom_minimum_size = Vector2(0, 14)
	_texto.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	fila.add_child(_texto)

	# La flechita de "seguir": dos cuadros (el segundo baja 2 px) que se alternan.
	var flecha := AtlasTexture.new()
	flecha.atlas = Ui.icono("flecha")
	flecha.region = Rect2(0, 0, 16, 16)
	_seguir = TextureRect.new()
	_seguir.texture = flecha
	_seguir.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_seguir.size_flags_vertical = Control.SIZE_SHRINK_END
	fila.add_child(_seguir)
	var rebote := _seguir.create_tween().set_loops()
	rebote.tween_callback(func() -> void: flecha.region = Rect2(16.0 - flecha.region.position.x, 0, 16, 16))
	rebote.tween_interval(0.35)

	_opciones = VBoxContainer.new()
	_opciones.add_theme_constant_override("separation", 3)
	caja.add_child(_opciones)

