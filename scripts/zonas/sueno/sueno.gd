extends Zona
## El parque y el sueño. Ficha: docs/zonas/sueno.md. Textos: dialogos/sueno.txt.
##
##   1. parque: Parque Saavedra, sentados charlando. Oco dice lo de ser amigos, y las respuestas que
##      ella querría dar se escapan: sólo queda "Bueno… sí. Amigos." El jazmín se deshoja.
##   2. noche: esa noche, el cuarto de la Rena de esa época. Está muy mal y no ve a la jugadora;
##      el perro desconocido se sube a la cama y ella se duerme.
##   3. calle_1, calle_2: el sueño (no existió: es un recurso del juego). Cuenca / Tres Algarrobos,
##      un pueblito viejo lleno de jazmines. Las dos Renas se encuentran y caminan charlando.
##   4. patio: Susana, la abuela, riega sus jazmines; riega el de Rena, que vuelve a florecer, y la
##      abraza: "Todo va a estar bien, Renatita."
## El jazmín es Susana: la flor que más le hace acordar a ella.

const SalaParque := preload("res://scripts/zonas/sueno/parque.gd")
const SalaNoche := preload("res://scripts/zonas/sueno/noche.gd")
const SalaCalle := preload("res://scripts/zonas/sueno/calle.gd")
const SalaPatio := preload("res://scripts/zonas/sueno/patio.gd")

const RENA_PASADO := "Rena (la de esa época)"
const COLOR_RENA_PASADO := Color(0.95, 0.55, 0.35)

var _sala_guardada := ""


func _init() -> void:
	id_zona = "sueno"
	musica = "cuarto"


func crear_salas() -> Dictionary:
	return {
		"parque": SalaParque.new(),
		"noche": SalaNoche.new(),
		"calle_1": SalaCalle.new(1),
		"calle_2": SalaCalle.new(2),
		"patio": SalaPatio.new(),
	}


func sala_inicial() -> String:
	return _sala_guardada if salas.has(_sala_guardada) else "parque"


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else ""}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))


func bot() -> void:
	while is_inside_tree() and not flags.get("cerrando", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] sueño: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("cerrando", false):
			await get_tree().process_frame
	print("[bot] sueño: terminado")
