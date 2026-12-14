extends CanvasLayer
## Modo de prueba (autoload `Pruebas`). Sólo existe mientras desarrollamos: en el build final
## (exportado como "release") no hace nada y Rena nunca lo ve.
##
## F1 abre y cierra el panel:
##   - simular el día del viaje (para ver qué se abre cada día),
##   - saltar a cualquier zona o al cuarto,
##   - terminar la zona actual de una,
##   - borrar la partida.
## El día simulado se recuerda entre corridas (en user://pruebas.json). También se puede arrancar
## con un día: `godot --path . -- --dia=5`, o con el panel abierto: `-- --pruebas-abierto`.

const RUTA := "user://pruebas.json"

var _panel: PanelContainer
var _info: Label
var _activo := false


func _ready() -> void:
	_activo = OS.is_debug_build()
	if not _activo:
		return
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	_cargar()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--dia="):
			Calendario.dia_simulado = int(arg.trim_prefix("--dia="))
	_construir()
	_panel.visible = "--pruebas-abierto" in OS.get_cmdline_user_args()   # para sacarle captura al panel
	_actualizar.call_deferred()


func _input(event: InputEvent) -> void:
	if not _activo:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F1:
		_panel.visible = not _panel.visible
		_actualizar()
		get_viewport().set_input_as_handled()


# --- Acciones -----------------------------------------------------------------

func simular_dia(dia: int) -> void:
	Calendario.dia_simulado = dia
	_guardar()
	_actualizar()


func ir_a(id: String) -> void:
	_panel.hide()
	Juego.ir_a(id)


func terminar_zona_actual() -> void:
	var zona := get_tree().current_scene
	if zona is Zona and Calendario.APERTURA_ZONAS.has(zona.id_zona):
		_panel.hide()
		Estado.agregar_pedazo_de_carta(zona.id_zona)
		Estado.completar_zona(zona.id_zona)
		Juego.volver_al_cuarto(zona.id_zona)


func borrar_partida() -> void:
	Estado.borrar_partida()
	_panel.hide()
	Juego.ir_a("cuarto")


# --- Panel --------------------------------------------------------------------

func _actualizar() -> void:
	if _info == null:
		return
	var dia := Calendario.dia_del_viaje()
	var prox := Calendario.proxima_apertura()
	var lineas := [
		"Día del viaje: %d %s" % [dia, "(simulado)" if Calendario.dia_simulado >= 0 else "(fecha real)"],
		"Abiertas: %s" % ", ".join(Calendario.zonas_abiertas()),
		"Próxima: %s" % ("%s en %d días" % [prox.id, prox.dias] if not prox.is_empty() else "—"),
		"Terminadas: %s" % ", ".join(Estado.datos.zonas_completadas),
		"A medio hacer: %s" % ", ".join(Estado.datos.progreso_zonas.keys()),
		"Pedazos de carta: %d · \"¿qué?\": %d" % [Estado.datos.pedazos_carta.size(), Estado.datos.contador_que],
	]
	_info.text = "\n".join(lineas)


func _construir() -> void:
	_panel = Ui.panel(Ui.estilo_panel(Color(0.15, 0.13, 0.18, 0.94), Color(0.9, 0.75, 0.3), 6, 8))
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.position = Vector2(8, 8)
	add_child(_panel)
	var caja := VBoxContainer.new()
	caja.add_theme_constant_override("separation", 4)
	_panel.add_child(caja)
	caja.add_child(Ui.etiqueta("MODO DE PRUEBA  (F1 para cerrar)", 9, Color(0.95, 0.8, 0.35)))
	_info = Ui.etiqueta("", 8, Color(0.92, 0.9, 0.95))
	caja.add_child(_info)

	var dias := HBoxContainer.new()
	caja.add_child(dias)
	dias.add_child(_boton("Día −1", func() -> void: simular_dia(maxi(-1, Calendario.dia_del_viaje() - 1))))
	dias.add_child(_boton("Día +1", func() -> void: simular_dia(maxi(0, Calendario.dia_del_viaje() + 1))))
	dias.add_child(_boton("Todo abierto", func() -> void: simular_dia(99)))
	dias.add_child(_boton("Fecha real", func() -> void: simular_dia(-1)))

	var zonas := HBoxContainer.new()
	caja.add_child(zonas)
	for id in Juego.ESCENAS:
		zonas.add_child(_boton("Ir a: %s" % id, ir_a.bind(id)))

	var otras := HBoxContainer.new()
	caja.add_child(otras)
	otras.add_child(_boton("Terminar esta zona", terminar_zona_actual))
	otras.add_child(_boton("Borrar partida", borrar_partida))


func _boton(texto: String, accion: Callable) -> Button:
	var b := Ui.boton(texto, 8)
	b.pressed.connect(accion)
	return b


func _cargar() -> void:
	if not FileAccess.file_exists(RUTA):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(RUTA))
	if d is Dictionary:
		Calendario.dia_simulado = int(d.get("dia_simulado", -1))


func _guardar() -> void:
	var f := FileAccess.open(RUTA, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"dia_simulado": Calendario.dia_simulado}))
