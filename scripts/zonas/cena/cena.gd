extends Zona
## La cena ("La cena + amigos"). Ficha: docs/zonas/cena.md. Textos: dialogos/cena.txt.
##
## Es el primer recuerdo que **no es top-down**: cada parte es una pantalla propia.
##   1. vestidor: elegir ropa, pelo, un detalle y abrigo. Duna opina; Oco después dice un cumplido.
##   2. mesa: la cena de frente, desde la silla de Rena (las miradas, bocado y pregunta, las frases).
##   3. silla: el final de la cena desde la silla de Oco: él pensaba lo mismo que ella.
##   4. chat: la época de "amigos": las canciones que le mandaba por WhatsApp, con juego de ritmo.
## El jazmín (`jazmin`, de 0 a 1) es la barra de "saber qué quiere el otro": sube y baja durante la
## cena y termina cerrado, pase lo que pase.

const SalaVestidor := preload("res://scripts/zonas/cena/vestidor.gd")
const SalaMesa := preload("res://scripts/zonas/cena/mesa.gd")
const SalaChat := preload("res://scripts/zonas/cena/chat.gd")

## Qué tan abierto está el jazmín (0 cerrado, 1 abierto).
var jazmin := 0.5


func _init() -> void:
	id_zona = "cena"
	musica = "cuarto"


func crear_salas() -> Dictionary:
	return {
		"vestidor": SalaVestidor.new(),
		"mesa": SalaMesa.new(false),
		"silla": SalaMesa.new(true),
		"chat": SalaChat.new(),
	}


func sala_inicial() -> String:
	if flags.get("silla_hecha", false):
		return "chat"
	if flags.get("mesa_hecha", false):
		return "silla"
	if flags.get("vestida", false):
		return "mesa"
	return "vestidor"


func preparar() -> void:
	hud.con_olfato = false


func progreso_extra() -> Dictionary:
	return {"jazmin": jazmin}


func restaurar_progreso(extra: Dictionary) -> void:
	jazmin = float(extra.get("jazmin", 0.5))


## Mueve el jazmín (`cuanto` entre -1 y 1). Nunca llega a los extremos: nadie estaba tan segura.
func mover_jazmin(cuanto: float) -> void:
	jazmin = clampf(jazmin + cuanto, 0.08, 0.95)


func bot() -> void:
	while is_inside_tree() and not flags.get("cerrando", false):
		var s: Sala = sala_actual
		await bot_esperar_sala(s)
		print("[bot] cena: sala %s" % s.name)
		await s.bot()
		while is_inside_tree() and sala_actual == s and not flags.get("cerrando", false):
			await get_tree().process_frame
	print("[bot] cena: terminada (jazmín %.2f)" % jazmin)
