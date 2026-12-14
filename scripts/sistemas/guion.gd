extends Node
## Lee los diálogos de los archivos de texto de `dialogos/` y los hace correr
## (autoload `Guion`). Cómo se escriben esos archivos: `dialogos/LEEME.md`.
##
##     await Guion.correr("rifas/intro", self)              # una escena entera
##     await Guion.correr("rifas/vuelta_del_aula", self, {"atrapada": 2})
##     Guion.texto("rifas/textos", "objetivo_aula")          # un texto suelto por clave
##     Guion.lista("rifas/alumnos")                          # las líneas de una (lista)
##     Guion.siguiente("rifas/ya_compro")                    # una línea de la lista por vez, rotando
##
## Las claves son "archivo/sección": "rifas/intro" es la sección `=== intro` de `dialogos/rifas.txt`.
## Si el archivo cambia con el juego abierto, se vuelve a leer la próxima vez que se usa.
## El "contexto" (normalmente la sala, o la zona) es a quien se le piden las acciones entre
## corchetes que no son de las de siempre: `[vender_al_profe]` llama a `contexto.vender_al_profe()`.

const CARPETA := "res://dialogos"
const ANCHO_TAB := 4
const MODOS := ["", "lista", "en orden", "rotando", "al azar"]

## archivo -> {"modificado": int, "secciones": {nombre: seccion}}
## seccion = {"modo": String, "cuerpo": Array de nodos, "lineas": Array de textos (sólo listas)}
var _archivos := {}
## clave -> cuántas veces se usó (para "en orden", "rotando" y `siguiente`)
var _contadores := {}


func _ready() -> void:
	# Lee todo al arrancar para avisar de errores de escritura enseguida.
	var dir := DirAccess.open(CARPETA)
	if dir == null:
		return
	for archivo in dir.get_files():
		if archivo.ends_with(".txt"):
			_archivo(archivo.get_basename())


# --- Lo que usa el juego ------------------------------------------------------

## Corre la escena `clave`. `vars` son los datos que puede usar el texto ({nombre}) y los "si".
func correr(clave: String, contexto: Object = null, vars := {}) -> void:
	var sec = _seccion(clave)
	if sec == null:
		await Dialogo.decir("", "[Falta el diálogo \"%s\"]" % clave)
		return
	var datos := _datos(contexto, vars)
	if sec.modo == "" or sec.modo == "lista":
		await _correr_bloque(sec.cuerpo, contexto, datos, clave)
		return
	if sec.cuerpo.is_empty():
		return
	var n: int = sec.cuerpo.size()
	var i: int = _contadores.get(clave, 0)
	_contadores[clave] = i + 1
	match sec.modo:
		"en orden": i = mini(i, n - 1)
		"rotando": i = i % n
		"al azar": i = randi() % n
	await _correr_bloque([sec.cuerpo[i]], contexto, datos, clave)


## El texto de la línea `clave_texto: …` de la sección `seccion`.
func texto(seccion: String, clave_texto: String, vars := {}) -> String:
	var sec = _seccion(seccion)
	if sec != null:
		for nodo in sec.cuerpo:
			if nodo.tipo == "linea" and nodo.quien_original == clave_texto:
				return _rellenar(nodo.texto, vars)
	push_error("Guion: falta el texto \"%s\" en \"%s\"" % [clave_texto, seccion])
	return "[%s]" % clave_texto


## Todas las líneas de una sección `(lista)`.
func lista(clave: String, vars := {}) -> Array:
	var sec = _seccion(clave)
	if sec == null:
		return ["[Falta la lista \"%s\"]" % clave]
	var res := []
	for l in sec.lineas:
		res.append(_rellenar(l, vars))
	return res


## La próxima línea de una `(lista)`; al llegar al final vuelve a empezar.
func siguiente(clave: String, vars := {}) -> String:
	var l := lista(clave, vars)
	if l.is_empty():
		return ""
	var i: int = _contadores.get(clave, 0)
	_contadores[clave] = i + 1
	return l[i % l.size()]


## Vuelve a empezar los "en orden" y "rotando" (lo llama cada zona al arrancar).
func reiniciar_contadores() -> void:
	_contadores.clear()


## Para pruebas: true si el archivo y la sección existen.
func existe(clave: String) -> bool:
	return _seccion(clave, false) != null


# --- Correr -------------------------------------------------------------------

func _correr_bloque(nodos: Array, contexto: Object, datos: Dictionary, clave: String) -> void:
	for nodo in nodos:
		match nodo.tipo:
			"linea":
				await Dialogo.decir(nodo.quien, _rellenar(nodo.texto, datos), nodo.expresion)
			"opciones":
				var textos := []
				for op in nodo.opciones:
					textos.append(_rellenar(op.texto, datos))
				var i: int = await Dialogo.elegir(textos, nodo.quien, _rellenar(nodo.pregunta, datos), nodo.expresion)
				await _correr_bloque(nodo.opciones[i].cuerpo, contexto, datos, clave)
			"si":
				for rama in nodo.ramas:
					if rama.condicion == "" or _evaluar(rama.condicion, datos, clave, rama.linea):
						await _correr_bloque(rama.cuerpo, contexto, datos, clave)
						break
			"comando":
				await _comando(nodo, contexto, datos, clave)


func _comando(nodo: Dictionary, contexto: Object, datos: Dictionary, clave: String) -> void:
	var args: Array = nodo.args
	var zona = _zona(contexto)
	match nodo.nombre:
		"marcar", "desmarcar":
			if zona != null and args.size() > 0:
				zona.flags[args[0]] = nodo.nombre == "marcar"
				datos[args[0]] = nodo.nombre == "marcar"
		"burbuja":
			var p = _personaje(contexto, args[0] if args.size() > 0 else "")
			if p != null:
				var t := _rellenar(" ".join(args.slice(1)), datos)
				Efectos.burbuja(p, t, maxf(1.0, 0.6 + t.length() * 0.06), p.tamano.y)
		"saltar":
			var p = _personaje(contexto, args[0] if args.size() > 0 else "")
			if p != null:
				p.saltar()
		"esperar":
			await get_tree().create_timer(float(args[0]) if args.size() > 0 else 0.5).timeout
		"escena":
			var otra: String = args[0] if args.size() > 0 else ""
			if "/" not in otra:
				otra = clave.get_slice("/", 0) + "/" + otra
			await correr(otra, contexto, datos)
		_:
			for objeto in [contexto, zona]:
				if objeto != null and objeto.has_method(nodo.nombre):
					await objeto.callv(nodo.nombre, args)
					return
			push_error("Guion (%s, línea %d): nadie sabe hacer [%s]" % [clave, nodo.linea, nodo.nombre])


## Los datos que ve una escena: las marcas de la zona más los `vars` que pasa el código.
func _datos(contexto: Object, vars: Dictionary) -> Dictionary:
	var datos := {}
	var zona = _zona(contexto)
	if zona != null:
		datos.merge(zona.flags)
	datos.merge(vars, true)
	return datos


func _zona(contexto: Object):
	if contexto == null:
		return null
	if contexto is Zona:
		return contexto
	var z = contexto.get("zona")
	return z if z is Zona else null


## Busca a alguien por nombre: Rena, Duna y Oco en la zona; los demás, en la sala actual.
func _personaje(contexto: Object, nombre: String):
	var zona = _zona(contexto)
	if zona == null:
		return null
	match nombre:
		"Rena": return zona.rena
		"Duna": return zona.duna
		"Oco":
			if zona.oco != null:
				return zona.oco
	if zona.sala_actual != null:
		for c in zona.sala_actual.mundo.get_children():
			if c is Personaje and c.nombre == nombre:
				return c
	push_error("Guion: no encontré a \"%s\" en la sala" % nombre)
	return null


func _rellenar(t: String, datos: Dictionary) -> String:
	if "{" not in t:
		return t
	return t.format(datos)


## Evalúa una condición de un "si". Acepta "y", "o", "no", ==, !=, <, >, <=, >=.
## Una marca que no existe vale false.
func _evaluar(condicion: String, datos: Dictionary, clave: String, linea: int) -> bool:
	var expr := " %s " % condicion
	for par in [[" y ", " and "], [" o ", " or "], [" no ", " not "], ["(no ", "(not "]]:
		expr = expr.replace(par[0], par[1])
	var nombres := []
	var valores := []
	var regex := RegEx.create_from_string("[A-Za-z_][A-Za-z0-9_]*")
	for m in regex.search_all(expr):
		var nombre := m.get_string()
		if nombre in ["and", "or", "not", "true", "false"] or nombre in nombres:
			continue
		nombres.append(nombre)
		valores.append(datos.get(nombre, false))
	var e := Expression.new()
	if e.parse(expr, PackedStringArray(nombres)) != OK:
		push_error("Guion (%s, línea %d): no entiendo la condición \"%s\"" % [clave, linea, condicion])
		return false
	var res = e.execute(valores)
	if e.has_execute_failed():
		push_error("Guion (%s, línea %d): falló la condición \"%s\"" % [clave, linea, condicion])
		return false
	return bool(res)


# --- Leer los archivos --------------------------------------------------------

func _seccion(clave: String, avisar := true):
	var partes := clave.split("/")
	if partes.size() != 2:
		push_error("Guion: la clave \"%s\" tiene que ser archivo/sección" % clave)
		return null
	var arch = _archivo(partes[0])
	if arch == null or not arch.secciones.has(partes[1]):
		if avisar:
			push_error("Guion: no existe la sección \"%s\" en dialogos/%s.txt" % [partes[1], partes[0]])
		return null
	return arch.secciones[partes[1]]


func _archivo(nombre: String):
	var ruta := "%s/%s.txt" % [CARPETA, nombre]
	if not FileAccess.file_exists(ruta):
		return null
	var modificado := FileAccess.get_modified_time(ruta)
	if _archivos.has(nombre) and _archivos[nombre].modificado == modificado:
		return _archivos[nombre]
	var leido := {"modificado": modificado, "secciones": _parsear(nombre, FileAccess.get_file_as_string(ruta))}
	_archivos[nombre] = leido
	return leido


func _parsear(archivo: String, contenido: String) -> Dictionary:
	var secciones := {}
	var nombre := ""
	var modo := ""
	var lineas := []   # [sangría, número de línea, texto] de la sección actual
	var n := 0
	for cruda in contenido.split("\n"):
		n += 1
		var linea := cruda.replace("\t", " ".repeat(ANCHO_TAB)).strip_edges(false, true)
		var texto := linea.strip_edges()
		if texto == "" or texto.begins_with("#"):
			continue
		if texto.begins_with("==="):
			if nombre != "":
				secciones[nombre] = _armar_seccion(archivo, modo, lineas)
			var cabecera := texto.trim_prefix("===").strip_edges()
			modo = ""
			if cabecera.ends_with(")") and "(" in cabecera:
				modo = cabecera.get_slice("(", 1).trim_suffix(")").strip_edges()
				cabecera = cabecera.get_slice("(", 0).strip_edges()
			if modo not in MODOS:
				_error(archivo, n, "no conozco el modo \"(%s)\": puede ser %s" % [modo, ", ".join(MODOS.slice(1))])
				modo = ""
			if secciones.has(cabecera):
				_error(archivo, n, "la sección \"%s\" está dos veces" % cabecera)
			nombre = cabecera
			lineas = []
			continue
		if nombre == "":
			_error(archivo, n, "este texto está antes de la primera sección (=== nombre)")
			continue
		lineas.append([linea.length() - linea.strip_edges(true, false).length(), n, texto])
	if nombre != "":
		secciones[nombre] = _armar_seccion(archivo, modo, lineas)
	return secciones


func _armar_seccion(archivo: String, modo: String, lineas: Array) -> Dictionary:
	if modo == "lista":
		var textos := []
		for l in lineas:
			textos.append(l[2])
		return {"modo": modo, "cuerpo": [], "lineas": textos}
	var res := _parsear_bloque(archivo, lineas, 0, lineas[0][0] if lineas.size() > 0 else 0)
	return {"modo": modo, "cuerpo": res[0], "lineas": []}


## Arma los nodos de un bloque con sangría `sangria`, desde la línea `i`. Devuelve [nodos, siguiente i].
func _parsear_bloque(archivo: String, lineas: Array, i: int, sangria: int) -> Array:
	var nodos := []
	while i < lineas.size():
		var s: int = lineas[i][0]
		var n: int = lineas[i][1]
		var t: String = lineas[i][2]
		if s < sangria:
			break
		if s > sangria:
			_error(archivo, n, "esta línea tiene más sangría de la que corresponde")
			i += 1
			continue
		if t.begins_with("?"):
			var nodo := {"tipo": "opciones", "linea": n, "opciones": [], "quien": "", "pregunta": "", "expresion": ""}
			while i < lineas.size() and lineas[i][0] == sangria and lineas[i][2].begins_with("?"):
				var op := {"texto": lineas[i][2].trim_prefix("?").strip_edges(), "cuerpo": []}
				i += 1
				if i < lineas.size() and lineas[i][0] > sangria:
					var r := _parsear_bloque(archivo, lineas, i, lineas[i][0])
					op.cuerpo = r[0]
					i = r[1]
				nodo.opciones.append(op)
			# La línea justo antes de las opciones queda escrita arriba mientras elige.
			if not nodos.is_empty() and nodos[-1].tipo == "linea":
				var antes: Dictionary = nodos.pop_back()
				nodo.quien = antes.quien
				nodo.pregunta = antes.texto
				nodo.expresion = antes.expresion
			nodos.append(nodo)
			continue
		if t.begins_with("si ") and t.ends_with(":"):
			var nodo := {"tipo": "si", "linea": n, "ramas": []}
			var condicion := t.trim_prefix("si ").trim_suffix(":").strip_edges()
			while true:
				var rama := {"condicion": condicion, "linea": lineas[i][1], "cuerpo": []}
				i += 1
				if i < lineas.size() and lineas[i][0] > sangria:
					var r := _parsear_bloque(archivo, lineas, i, lineas[i][0])
					rama.cuerpo = r[0]
					i = r[1]
				else:
					_error(archivo, rama.linea, "después de un \"si …:\" o un \"sino:\" va al menos una línea con sangría")
				nodo.ramas.append(rama)
				if i >= lineas.size() or lineas[i][0] != sangria:
					break
				var sig: String = lineas[i][2]
				if sig.begins_with("sino si ") and sig.ends_with(":"):
					condicion = sig.trim_prefix("sino si ").trim_suffix(":").strip_edges()
				elif sig == "sino:":
					condicion = ""
				else:
					break
			nodos.append(nodo)
			continue
		if t.begins_with("sino"):
			_error(archivo, n, "hay un \"sino\" sin un \"si\" antes (o con distinta sangría)")
			i += 1
			continue
		if t.begins_with("[") and t.ends_with("]"):
			var partes := t.substr(1, t.length() - 2).strip_edges().split(" ", false)
			if partes.is_empty():
				_error(archivo, n, "corchetes vacíos")
			else:
				nodos.append({"tipo": "comando", "linea": n, "nombre": partes[0], "args": Array(partes.slice(1))})
			i += 1
			continue
		var linea = _parsear_linea(t)
		if linea == null:
			_error(archivo, n, "no sé quién dice esto. Tiene que ser \"Nombre: texto\" (o \"Narrador: texto\")")
		else:
			linea.linea = n
			nodos.append(linea)
		i += 1
	return [nodos, i]


## "Oco (nervioso): ¡Hola!" -> {quien: "Oco", expresion: "nervioso", texto: "¡Hola!"}
func _parsear_linea(t: String):
	var dos_puntos := t.find(": ")
	if dos_puntos <= 0 and not t.ends_with(":"):
		return null
	if dos_puntos <= 0:
		dos_puntos = t.length() - 1
	var quien := t.substr(0, dos_puntos).strip_edges()
	var texto := t.substr(dos_puntos + 1).strip_edges()
	if quien.length() > 40:
		return null
	var expresion := ""
	if quien.ends_with(")") and "(" in quien:
		expresion = quien.get_slice("(", 1).trim_suffix(")").strip_edges()
		quien = quien.get_slice("(", 0).strip_edges()
	var original := quien
	if quien == "Narrador":
		quien = ""
	return {"tipo": "linea", "quien": quien, "quien_original": original, "expresion": expresion, "texto": texto}


func _error(archivo: String, linea: int, mensaje: String) -> void:
	push_error("dialogos/%s.txt, línea %d: %s" % [archivo, linea, mensaje])
