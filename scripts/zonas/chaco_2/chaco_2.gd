extends Zona
## Chaco 2: la tarde y la noche del mismo día de misión en Lote 20. Ficha: docs/zonas/chaco.md
## (sección "Chaco 2"). Textos: dialogos/chaco_2.txt.
##
## Lo que pasó (Oco, 20/12): después de la siesta venían los chicos del pueblo al colegio, como una
## colonia: les enseñaban cosas muy básicas, como la señal de la cruz, y jugaban a la mancha. A la
## tardecita, misa en el patio. Después Oco se sentó solo en el mástil, re bajón; Rena se acercó, le
## preguntó "¿Estás bien?", y se quedaron como abrazados. Después se levantaron y fueron para adentro a
## seguir ayudando. Jesús, en el juego, está sentado al lado de ellos.
##
## Salas: la colonia (`colonia.gd`, con `senal.gd` y la mancha), la misa (`misa.gd`) y el mástil
## (`mastil.gd`). La jugadora es la Rena de esa época.

const SalaColonia := preload("res://scripts/zonas/chaco_2/colonia.gd")
const SalaMisa := preload("res://scripts/zonas/chaco_2/misa.gd")
const SalaMastil := preload("res://scripts/zonas/chaco_2/mastil.gd")

var _sala_guardada := ""


func _init() -> void:
	id_zona = "chaco_2"
	musica = "cuarto"
	con_oco = true


func crear_salas() -> Dictionary:
	return {"colonia": SalaColonia.new(), "misa": SalaMisa.new(), "mastil": SalaMastil.new()}


func sala_inicial() -> String:
	# Para probar: `-- --bot --sala=misa` arranca directo en esa sala.
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--sala=") and a.substr(7) in salas:
			return a.substr(7)
	return _sala_guardada if _sala_guardada in salas else "colonia"


func preparar() -> void:
	rena.aspecto = "rena_chaco"
	oco.aspecto = "oco_chaco"
	oco.seguir_a = rena
	oco.distancia_seguir = 24.0
	# Duna todavía no existe en la vida de Oco: para todos es un perro desconocido.
	duna.nombre = Guion.texto("chaco_2/textos", "perro")
	hud.set_texto_olfato(Guion.texto("chaco_2/textos", "olfato"))
	hud.con_olfato = true


func progreso_extra() -> Dictionary:
	return {"sala": salas.find_key(sala_actual) if sala_actual != null else ""}


func restaurar_progreso(extra: Dictionary) -> void:
	_sala_guardada = String(extra.get("sala", ""))


func hablar_con_oco() -> void:
	await Guion.correr("chaco_2/oco", self)


# --- Bot ------------------------------------------------------------------------

## Recorre sala por sala hasta el cierre; el FIN lo imprime el cuarto, cuando aparece la foto nueva.
func bot() -> void:
	while is_inside_tree() and not flags.get("carta_abierta", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] chaco_2: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("carta_abierta", false):
			await get_tree().process_frame
	print("[bot] chaco_2: cierre")
