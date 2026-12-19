class_name Sala
extends Node2D
## Una habitación de una zona. Ocupa toda la pantalla (480×270).
## Las subclases arman su contenido en `construir()` y dibujan el fondo en `_draw()`.

var zona                                   ## el controlador de la zona (lo asigna la zona)
var limites := Rect2(20, 100, 440, 150)    ## por dónde se puede caminar
var mundo: Node2D                          ## contenedor ordenado por Y (lo de adelante tapa lo de atrás)
var clickeables: Array = []
## Lugares con nombre para las escenas del Guion: `[caminar Oco puerta]`. Se cargan en `construir()`.
var marcas := {}


func _ready() -> void:
	mundo = Node2D.new()
	mundo.name = "Mundo"
	mundo.y_sort_enabled = true
	add_child(mundo)
	construir()


# --- Para sobrescribir en cada sala -------------------------------------------

func construir() -> void:
	pass


## Se llama al entrar, con la pantalla todavía en negro.
func al_entrar(_desde: String) -> void:
	pass


## Se llama cuando ya se ve la sala (acá van los diálogos de llegada).
func despues_de_entrar(_desde: String) -> void:
	pass


func al_salir() -> void:
	pass


func punto_entrada(_desde: String) -> Vector2:
	return limites.get_center()


## Adónde lleva el olfato de Duna. `null` si no hay nada que buscar.
func objetivo_olfato() -> Variant:
	return null


func texto_objetivo() -> String:
	return ""


# --- Ayudas para armar la sala ------------------------------------------------

func bloque(pos: Vector2, tam: Vector2, col: Color, txt := "", nom := "", al_click := Callable()) -> Bloque:
	var b := Bloque.new()
	b.position = pos
	b.tamano = tam
	b.color = col
	b.texto = txt
	b.nombre = nom
	_hacer_clickeable(b, al_click)
	mundo.add_child(b)
	return b


func personaje(pos: Vector2, tam: Vector2, col: Color, nom: String, al_click := Callable()) -> Personaje:
	var p := Personaje.new()
	p.position = pos
	p.tamano = tam
	p.color = col
	p.nombre = nom
	p.limites = limites
	p.mirando = 0.0
	var asp := nom.get_slice(" ", 0).to_lower()   # "Rena de antes" y "Rena (la de esa época)" son Rena
	if Personaje.tiene_sprites(asp):
		p.aspecto = asp
	_hacer_clickeable(p, al_click)
	mundo.add_child(p)
	return p


## El clickeable que está bajo el punto `p`; si hay varios, el de más adelante.
func clickeable_en(p: Vector2) -> Variant:
	var mejor = null
	for c in clickeables:
		if is_instance_valid(c) and c.visible and c.clickeable and c.get_parent() == mundo and c.contiene(p):
			if mejor == null or c.position.y > mejor.position.y:
				mejor = c
	return mejor


func _hacer_clickeable(b: Bloque, al_click: Callable) -> void:
	if al_click.is_valid():
		b.clickeable = true
		b.al_click = al_click
		clickeables.append(b)
