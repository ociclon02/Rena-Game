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
	"grupo": 0,
	"facu": 2,
	"rifas": 5,
	"retiro": 8,
	"cena": 11,
	"sueno": 12,
	"chaco": 15,
	"puerto_madero": 18,
	"areco": 21,
	"tres_arroyos": 24,
	"presente": 27,
	"futuro": 30,
}

## Para probar sin esperar: si es >= 0, se usa como "día del viaje" en vez de la fecha real.
## Ponerlo en -1 antes de exportar el build final.
var dia_simulado := -1


## Cuántos días pasaron desde que Oco se fue (negativo si todavía no se fue).
func dia_del_viaje() -> int:
	if dia_simulado >= 0:
		return dia_simulado
	var hoy := Time.get_date_dict_from_system()
	var segundos_hoy := Time.get_unix_time_from_datetime_dict(hoy)
	var segundos_inicio := Time.get_unix_time_from_datetime_dict(INICIO_VIAJE)
	return floori(float(segundos_hoy - segundos_inicio) / 86400.0)


func zona_abierta(id_zona: String) -> bool:
	if not APERTURA_ZONAS.has(id_zona):
		push_warning("Zona desconocida: %s" % id_zona)
		return false
	return dia_del_viaje() >= APERTURA_ZONAS[id_zona]


## Días que faltan para que se abra una zona (0 si ya está abierta).
func dias_para_abrir(id_zona: String) -> int:
	return maxi(0, APERTURA_ZONAS.get(id_zona, 0) - dia_del_viaje())
