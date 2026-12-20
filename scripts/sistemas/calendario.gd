extends Node
## Decide qué zonas y postales están abiertas según la fecha de la compu.
##
## Se accede como `Calendario` (es un autoload). El día 0 es el día que Oco se va.

## Día en que Oco se va de viaje: se abre el prólogo.
const INICIO_VIAJE := {"year": 2027, "month": 1, "day": 13}

## Día del viaje (contando desde 0) en que se abre cada zona.
## Ver docs/diseno.md, sección 8. "futuro" se ajusta cuando sepamos la fecha de vuelta.
const APERTURA_ZONAS := {
	"prologo": 0,
	"facu": 0,
	"rifas": 3,
	"retiro": 6,
	"cena": 9,
	"sueno": 10,
	"chaco": 13,
	"chaco_2": 14,                         # provisorio: Oco dijo que el día se ve después
	"jobs": 15,                            # zona de margen (Oco, 21/12: entra entre Chaco y Puerto Madero)
	"puerto_madero": 16,
	"areco": 19,
	"tres_arroyos": 22,
	"presente": 27,
	"futuro": 30,
}

## Para probar sin esperar: si es >= 0, se usa como "día del viaje" en vez de la fecha real.
## Lo maneja el modo de prueba (F1, ver `scripts/sistemas/pruebas.gd`), que en el build final
## no existe: ahí siempre vale -1 y manda la fecha de la compu.
var dia_simulado := -1


## Cuántos días pasaron desde que Oco se fue (negativo si todavía no se fue).
func dia_del_viaje() -> int:
	if dia_simulado >= 0:
		return dia_simulado
	var hoy := Time.get_date_dict_from_system()
	var segundos_hoy := Time.get_unix_time_from_datetime_dict(hoy)
	var segundos_inicio := Time.get_unix_time_from_datetime_dict(INICIO_VIAJE)
	return floori(float(segundos_hoy - segundos_inicio) / 86400.0)


## true antes del 13/01: todavía no arrancó el viaje. Mientras tanto está todo abierto, para que Oco
## pueda probar el juego entero (también en la página). Rena recibe el link el día 0.
func antes_del_viaje() -> bool:
	return dia_del_viaje() < 0


func zona_abierta(id_zona: String) -> bool:
	if not APERTURA_ZONAS.has(id_zona):
		push_warning("Zona desconocida: %s" % id_zona)
		return false
	return antes_del_viaje() or dia_del_viaje() >= APERTURA_ZONAS[id_zona]


## El día del viaje en que vuelve Oco (cuando se abre "El futuro").
func dia_de_la_vuelta() -> int:
	return APERTURA_ZONAS["futuro"]


## Días que faltan para que se abra una zona (0 si ya está abierta).
func dias_para_abrir(id_zona: String) -> int:
	if antes_del_viaje():
		return 0
	return maxi(0, APERTURA_ZONAS.get(id_zona, 0) - dia_del_viaje())


## Las zonas abiertas hoy, en orden.
func zonas_abiertas() -> Array:
	var res := []
	for id in APERTURA_ZONAS:
		if zona_abierta(id):
			res.append(id)
	return res


## La próxima zona que se abre: {"id": …, "dias": …}, o {} si ya están todas abiertas.
func proxima_apertura() -> Dictionary:
	for id in APERTURA_ZONAS:
		if not zona_abierta(id):
			return {"id": id, "dias": dias_para_abrir(id)}
	return {}


## Cuántas postales hay disponibles: una por día desde que se fue (las de días sin jugar se acumulan).
## Antes del viaje están todas (para probar).
func postales_disponibles() -> int:
	if antes_del_viaje():
		return dia_de_la_vuelta() + 1
	return mini(maxi(0, dia_del_viaje() + 1), dia_de_la_vuelta() + 1)
