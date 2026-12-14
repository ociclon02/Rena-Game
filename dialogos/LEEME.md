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

## Acciones (entre corchetes): para armar escenas

Entre las líneas de diálogo se pueden poner acciones. Así se arman las escenas "de película"
(llegadas, momentos tiernos, finales):

```
=== fin_del_prototipo
[caminar Rena centro]
[correr Oco Rena]
[mirar Oco Rena]
Oco: ¡Diez rifas!
[saltar Oco]
[confeti Oco]
[correr Oco salida]
[desaparecer Oco]
[oscurecer]
```

Mientras corre una escena, la jugadora no puede mover a Rena con clicks.

| Acción | Qué hace |
|---|---|
| `[caminar Oco puerta]` | Camina hasta ese lugar y **espera a que llegue** antes de seguir |
| `[caminar Oco puerta sin esperar]` | Arranca a caminar y la escena sigue enseguida (para que dos caminen a la vez) |
| `[correr Oco puerta]` | Igual que caminar, pero rápido |
| `[mirar Oco Rena]` | Mira hacia alguien. También: `izquierda`, `derecha`, `frente`, `espaldas` |
| `[seguir Duna Rena]` | Lo sigue a todos lados. `[soltar Duna]` lo deja quieto donde está |
| `[aparecer Profe puerta]` | Aparece de a poco en ese lugar |
| `[desaparecer Oco]` | Se desvanece subiendo un poquito (como los Ocos que se van "hacia adelante") |
| `[burbuja Duna ?]` | Un globito arriba de alguien |
| `[saltar Duna]` | Un saltito |
| `[confeti Oco]` | Confeti arriba de alguien |
| `[temblor]` | Sacude la pantalla |
| `[esperar 0.5]` | Pausa, en segundos |
| `[oscurecer]` / `[aclarar]` | Fundido a negro y vuelta. Se les puede poner la duración: `[oscurecer 2]` |
| `[sala aula]` | Pasa a otra sala de la zona |
| `[marcar algo]` / `[desmarcar algo]` | Deja anotado que pasó "algo" (después se usa con `si algo:`) |
| `[escena otra]` | Corre otra escena de este archivo |

**Lugares** (donde dice `puerta`, `centro`, etc.):
- **Una marca de la sala:** cada sala tiene lugares con nombre. Arriba de cada escena hay un
  comentario con los que tiene esa sala. Si necesitás uno nuevo, me decís y lo agrego.
- **Un personaje:** `[caminar Oco Rena]` lo lleva al lado de Rena.
- **Dos números:** `[caminar Oco 240 180]`. La pantalla mide 480 de ancho y 270 de alto.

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

## El título, la pausa y los créditos

Los textos del título y de los menús están en `comun.txt` (`titulo`, `subtitulo`, `jugar`…).
**El nombre del juego** es `titulo` (por ahora "Rena Game"). Los créditos están en `creditos.txt`.

## "Que lo haga Oco"

Si Rena falla 2 veces en un desafío, aparece el botón (o la opción) **"Que lo haga Oco"**: Oco lo resuelve
mal, pero lo resuelve. Cada desafío tiene su escena en el archivo de la zona, al final, en la parte
`"QUE LO HAGA OCO"` (por ejemplo `=== oco_ayuda_aula`). El texto del botón está en `comun.txt`.

## La carta

`dialogos/carta.txt` tiene la carta, un pedazo por zona: la sección se llama como la zona
(`=== rifas (lista)`) y cada línea es un párrafo. Aparece en un papelito al final de cada recuerdo.

## El final de cada zona

Cada zona termina igual: corre la escena `=== cierre` de su archivo (el momento tierno, el Oco que se
despide y `[desaparecer Oco]`), después aparece el pedazo de carta y Rena vuelve a su cuarto, donde
aparece la foto del recuerdo en la pared.
