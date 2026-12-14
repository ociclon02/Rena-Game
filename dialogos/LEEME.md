# Cómo se escriben los diálogos

Todo lo que dicen los personajes está en estos archivos `.txt`, uno por zona (`rifas.txt`, `grupo.txt`…).
Se editan con cualquier editor de texto. No hace falta tocar código.

**Con el juego abierto:** si cambiás una frase y guardás, se ve la próxima vez que pase esa escena.
No hace falta reiniciar nada.

**Si te equivocás al escribir**, el juego avisa en la consola de Godot con el archivo y la línea:
`dialogos/rifas.txt, línea 42: no sé quién dice esto…`

---

## Lo básico

```
# Esto es un comentario: el juego lo ignora.

=== intro
Oco: ¡Ey! ¡Vos! Sí, vos.
Rena: ¿Yo?
Oco: ¿Qué?
Oco: Sí, vos.
```

- **`=== nombre`** abre una escena. El código la llama por ese nombre, así que **el nombre no se cambia**
  (lo de adentro, sí, todo lo que quieras).
- **`Nombre: texto`** es una línea de diálogo. El nombre es el que aparece arriba de la caja.
- **`Narrador: texto`** es una línea sin nombre (para explicar algo).
- **El "¿qué?" se cuenta solo:** cada línea de Oco que empieza con `¿Qué?` suma al contador de los créditos.

## Caras (para los retratos)

```
Oco (nervioso): No, no estoy nervioso.
Rena (que): ¿Perdón?
```

Lo de entre paréntesis es la expresión del retrato. Las que existen se van a ir sumando
(`neutral`, `risa`, `sorpresa`, `enojada`, `que`, `emocionada`…). Si no ponés nada, va la normal.

## Opciones

```
Oco: ¿Me ayudás a vender rifas?
? ¿Por qué hoy?
    Oco: Porque sí. Cosas mías.
? Dale, te ayudo.
    Oco: ¡Gracias!
    Rena: De nada.
Oco: Bueno, vamos.
```

- Cada **`?`** es una opción que puede elegir Rena.
- Lo que pasa si la elige va **abajo, con sangría** (4 espacios o un tab).
- Cuando termina esa rama, la escena sigue con lo que no tiene sangría (`Oco: Bueno, vamos.`).
- La línea justo antes de las opciones queda escrita arriba mientras elige.

## "Si" (según lo que pasó)

```
si atrapada == 0:
    Oco: ¡Ni una vez te vio!
sino si atrapada == 1:
    Oco: Te agarró una vez.
sino:
    Oco: Te agarró {atrapada} veces.
```

- Lo que va después del `si` es algo que el juego sabe: una marca (`si intro:`, `si no intro:`) o un número
  que el código le pasa a la escena (está anotado en un comentario arriba de cada escena que lo usa).
- Se puede combinar con `y`, `o`, `no`, y comparar con `==`, `!=`, `<`, `>`, `<=`, `>=`.
- **`{atrapada}`** en el medio del texto se reemplaza por el valor (sirve con cualquier dato de la escena).

## Acciones (entre corchetes)

```
[burbuja Duna ?]         un globito arriba de alguien (Duna, Rena, Oco o alguien de la sala)
[saltar Duna]            alguien da un saltito
[esperar 0.5]            pausa, en segundos
[marcar algo]            deja anotado que pasó "algo" (después se usa con "si algo:")
[desmarcar algo]
[escena otra]            corre otra escena de este archivo
```

Puede haber otras acciones propias de cada zona (por ejemplo `[vender_al_profe]`): esas las agrego yo
y las anoto en un comentario arriba de la escena.

## Escenas que dicen una cosa por vez

Cuando una escena se repite (hablarle varias veces al mismo personaje), se le agrega un modo:

```
=== buffet (rotando)
Oco: Primera vez que lo tocás.
Oco: Segunda vez.
Oco: Tercera, y vuelve a empezar.
```

| Modo | Qué hace cada vez que se llama |
|---|---|
| *(ninguno)* | Corre la escena entera |
| `(en orden)` | Una línea por vez; al llegar a la última, se queda en la última |
| `(rotando)` | Una línea por vez; al llegar a la última, vuelve a la primera |
| `(al azar)` | Una línea cualquiera |
| `(lista)` | Líneas sueltas, sin nombre adelante, que el código usa como quiere (por ejemplo, para los globitos). Arriba de cada una hay un comentario que explica cómo se usa |

En los tres primeros, "una línea" puede ser también un bloque entero: un `si` con todo lo de adentro, o
una tanda de opciones.

## Textos sueltos

```
=== textos
objetivo_aula: Vendele a los alumnos. Cuando el profe se da vuelta: ¡quieta!
```

Son textos que el código busca por la **clave** (lo de antes de los dos puntos): el objetivo de arriba de
la pantalla, globitos, etc. **Cambiá sólo el texto**, no la clave.
`dialogos/comun.txt` tiene los que se usan en todas las zonas.
