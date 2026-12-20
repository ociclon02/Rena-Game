extends Sala
## Lo común de las salas de Chaco 2 que pasan en el patio del colegio (la colonia y la misa): el fondo
## del patio (`colegio_patio.png`), sus capas, sus marcas y, si la sala lo pide, las capas y marcas de una
## clave extra de posiciones.json (por ejemplo "misa").

const ARTE := "res://arte/escenarios/chaco/"
const PLANO := {
	"limites": [10, 124, 460, 136],
	"marcas": {"entrada": [12, 202], "puerta_mujeres": [170, 126], "puerta_varones": [400, 126],
		"mesa_truco": [324, 184], "mastil": [90, 218]},
}

var plano := {}
var extra := {}                          ## la clave propia de la sala en posiciones.json
var _fondo: Texture2D = null
var capas_sprites := {}                  ## nombre de la capa -> su Sprite2D (para sacudirla, por ejemplo)


## `clave_extra`: la clave de posiciones.json con lo propio de esta sala ("" si no tiene).
func cargar_colegio(clave_extra := "") -> void:
	plano = PLANO.duplicate(true)
	var datos = null
	if FileAccess.file_exists(ARTE + "posiciones.json"):
		datos = JSON.parse_string(FileAccess.get_file_as_string(ARTE + "posiciones.json"))
	if datos is Dictionary and datos.has("patio"):
		for k in datos.patio:
			plano[k] = datos.patio[k]
	if clave_extra != "" and datos is Dictionary and datos.has(clave_extra):
		extra = datos[clave_extra]
	var l: Array = plano.limites
	limites = Rect2(l[0], l[1], l[2], l[3])
	for k in plano.marcas:
		marcas[k] = Vector2(plano.marcas[k][0], plano.marcas[k][1])
	for k in extra.get("marcas", {}):
		marcas[k] = Vector2(extra.marcas[k][0], extra.marcas[k][1])
	if ResourceLoader.exists(ARTE + "colegio_patio.png"):
		_fondo = load(ARTE + "colegio_patio.png")
	poner_capas(plano.get("capas", {}))
	poner_capas(extra.get("capas", {}))


func poner_capas(capas: Dictionary) -> void:
	for nombre in capas:
		var ruta: String = ARTE + "capas/" + nombre + ".png"
		if ResourceLoader.exists(ruta):
			var c: Dictionary = capas[nombre]
			var s := Sprite2D.new()
			s.texture = load(ruta)
			s.centered = false
			s.position = Vector2(c.esquina[0], float(c.orden_y))
			s.offset = Vector2(0, c.esquina[1] - float(c.orden_y))
			mundo.add_child(s)
			capas_sprites[nombre] = s


func _draw() -> void:
	if _fondo:
		draw_texture(_fondo, Vector2.ZERO)
	else:
		draw_rect(Rect2(0, 0, 480, 270), Color(0.93, 0.8, 0.6))
		draw_rect(Rect2(0, 0, 480, 120), Color(0.85, 0.72, 0.6))
