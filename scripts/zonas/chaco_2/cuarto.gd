extends Sala
## El cuarto de las mujeres (el aula-dormitorio de Chaco 1, con las colchonetas), en las escondidas de la
## colonia: se entra por la puerta de MUJERES del patio y adentro hay tres nenas escondidas (Oco, 21/12).
## Los escondites y la salida los maneja `escondidas.gd` (clave "escondidas_cuarto" de posiciones.json).

const ARTE := "res://arte/escenarios/chaco/"
const PLANO := {"limites": [10, 114, 460, 148], "marcas": {"entrada": [41, 256], "ventilador": [276, 2]}}

var escondidas = null                    ## lo pone la colonia cuando empiezan las escondidas
var _fondo: Texture2D = null
var _ventilador: Texture2D = null
var _t := 0.0


func construir() -> void:
	var plano := PLANO.duplicate(true)
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		var datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
		if datos is Dictionary and datos.has("aula"):
			for k in datos.aula:
				plano[k] = datos.aula[k]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	if ResourceLoader.exists(ARTE + "colegio_aula.png"):
		_fondo = load(ARTE + "colegio_aula.png")
	if ResourceLoader.exists(ARTE + "aula_ventilador.png"):
		_ventilador = load(ARTE + "aula_ventilador.png")


func al_entrar(_desde: String) -> void:
	zona.rena.visible = true
	zona.rena.pose = ""
	# El perro desconocido se queda en el patio (al cuarto no entra).


func punto_entrada(_desde: String) -> Vector2:
	return marcas.entrada + Vector2(30, -30)       # lejos de la puerta: si no, aparece enseguida "Volver al patio"


func texto_objetivo() -> String:
	return Guion.texto("chaco_2/textos", "objetivo_escondidas") if escondidas and escondidas.estado == "buscando" else ""


func objetivo_olfato() -> Variant:
	return escondidas.objetivo_olfato() if escondidas else null


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
	else:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.82, 0.8, 0.72))
	if _ventilador:
		var lado := _ventilador.get_height()
		var cuadros := maxi(1, _ventilador.get_width() / lado)
		var k := int(_t * 12.0) % cuadros
		draw_texture_rect_region(_ventilador, Rect2(marcas.ventilador, Vector2(lado, lado)), Rect2(k * lado, 0, lado, lado))


func bot() -> void:
	pass                                 # lo recorre el bot de las escondidas
