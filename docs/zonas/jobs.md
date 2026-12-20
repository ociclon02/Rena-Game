# Zona 6b · Jobs (de las primeras salidas)

**Entra** (Oco, 21/12). Va entre Chaco y Puerto Madero. Oco va a mandar fotos del lugar.

## Lo real (Oco, 21/12)

- Jugaron **primero al pool y después al bowling**. Quién ganó no se acuerda **y no importa**: los
  juegos no se pierden (la zona sigue gane quien gane).
- No pasó mucho más: se divirtieron, se dijeron chistes y jugaron **un par de juegos de mesa**.
- Uno de esos: **el de las letras**. Sale un tema (por ejemplo, *actrices de Hollywood*) y están todas
  las letras de la A a la Z. Por turnos, cada uno dice un nombre del tema y tacha su inicial; pierde
  el que tarda más de 10 segundos. Después, otro tema. Ejemplo real: Oco dijo *Jennifer Aniston* (tachó
  la J) y Rena dijo *Florence Pugh* (tachó la F).
- Fotos (21/12): dos del local (el pool y el bowling) y una de los dos jugando al pool, para la ropa de Rena
  (top negro con florcitas atado adelante, pollera blanca larga, collares). Quedan en
  `arte/referencias/jobs/` (privadas, no van al repo).
- ⏳ Falta: cuáles fueron los otros temas; en qué momento jugaron a las letras (lo puse después del
  bowling, en la mesa de los cubos); los otros juegos de mesa (¿entran?); algún chiste para los diálogos.

## La zona (hecha el 21/12)

`scripts/zonas/jobs/jobs.gd`, escena `escenas/zonas/jobs.tscn`, día 15 del calendario (entre Chaco 2 y
Puerto Madero). La jugadora es la Rena de esa noche (`rena_jobs`); Oco con su ropa de siempre; Duna no va.

1. **El pool** (`sala_pool.gd`): el salón con el techo de franjas, los carteles con números y las mesas
   largas. Se toca la **mesa 31** y se juega al pool. Después, a la derecha, "Ir al bowling".
2. **El bowling** (`sala_bowling.gd`): las pistas, el retorno de bolas, el cartel de JOBS. Se juega en la
   pista; después se sientan en los **cubos blancos** de la mesa y juegan al de las letras.
3. **Cierre**: *"No pasó mucho más que eso. Pero fue lindo."* (lo que contó Oco), Oco se desvanece, el
   pedazo de carta (borrador: lo escribe Oco) y la foto "Jobs" en la pared del cuarto.

Los diálogos son cortitos y de borrador (`dialogos/jobs.txt`): no inventan nada de lo que pasó.
Arte (Fable): `arte/fuentes/escenario_jobs.py` → `arte/escenarios/jobs/` (pool.png, bowling.png, capas,
posiciones.json) y la ropa en `arte/fuentes/rena_ropas.py` → `arte/personajes/rena_jobs/`.

Para probar: `godot --path . res://escenas/zonas/jobs.tscn` (con `-- --bot` la recorre sola; con
`-- --bot --sala=bowling` arranca en el bowling).

## Los minijuegos (hechos el 21/12, antes de saber la historia)

Se prueban solos con la escena de prueba:

```
godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=bowling
godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=pool
godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=letras
```

(con `--bot` juegan solos, más rápido).

- **Bowling** (`scripts/zonas/jobs/bowling.gd`, `JuegoBowling.jugar(padre)`): **en primera persona**
  (Oco, 21/12), desde atrás de la bola. Se elige el **ángulo** (una flecha va y viene sobre la pista;
  click o Espacio la frena) y la **fuerza** (una barra sube y baja; click otra vez). Los pinos vuelan
  exagerados (saltan, giran, se van de la pista), y con el strike tiembla la pantalla. Rena contra Oco,
  5 cuadros cada uno, con strikes y spares de verdad (el último cuadro, como el décimo).
- **Pool** (`scripts/zonas/jobs/pool.gd`, `JuegoPool.jugar(padre)`): **visto desde arriba**. Física de
  verdad (choques, bandas, troneras con boca). Se apunta con el mouse; apretar y arrastrar para atrás
  carga la fuerza (el taco se va para atrás); soltar tira. La **guía larga** muestra la bola fantasma,
  para dónde sale la bola tocada y para dónde la blanca (o el rebote en la banda). A la bola 8, con
  reglas simples: rompe Rena; la primera que entra define lisas o rayadas; si metés una tuya, seguís;
  la blanca adentro pasa el turno; **la negra antes de tiempo no hace perder** (vuelve a la mesa).
- **Las letras** (`scripts/zonas/jobs/letras.gd`, `JuegoLetras.jugar(padre)`): las 26 letras en
  fichas de cartón; arriba, el tema. En su turno Rena **escribe** un nombre con el teclado y aprieta
  Enter: si la inicial está libre, se tacha. Tiene 10 segundos (la barra se vacía y hace tic en los
  últimos 3). Oco piensa solo, escribe su nombre y tacha; cuantas menos letras quedan, más tarda y más
  fácil es que se trabe (*"Eeeh…"*). Al que se le acaba el tiempo pierde la ronda. 3 temas; la primera
  ronda empieza como pasó: Oco dice *Jennifer Aniston* y el bot (cuando juega solo) *Florence Pugh*.
  - **Se chequea** (Oco, 21/12: "listas grandes"): lo que escribe Rena se busca en la lista del tema,
    `dialogos/jobs_letras.txt` (~1300 entradas: ~600 actrices, todos los países, ~270 animales, ~190
    comidas). No importan mayúsculas ni tildes, se perdonan 1 o 2 letras mal ("Scarlet Johanson" vale y
    se corrige), y los plurales ("gatos"). Las actrices valen sin el segundo nombre ("Chloe Moretz").
    Si no está: Oco dice *"Mmm… ¿eso existe?"*, no se tacha y el reloj sigue. Si escribe sólo el nombre:
    *"¿Jennifer qué?"*; sólo el apellido: *"¿Y el nombre?"*.
  - Para sumar nombres: agregarlos al renglón de su letra. Los 3 primeros de cada renglón son los que
    se le ocurren a Oco.
  - Temas: *Actrices de Hollywood* siempre primero (real); después dos al azar entre 💡 *Países*,
    *Animales* y *Comidas* (inventados por mí hasta saber los otros).
- Oco juega solo en los tres (apunta al bolsillo, a la bola que mejor entra), con un poco de error.
- Física común: `scripts/zonas/jobs/fisica_bolas.gd`. Textos (borrador): `dialogos/jobs.txt`.
- El arte es dibujado por código (provisorio) hasta tener las fotos del lugar.

## Ideas (💡, sin confirmar)

- La jugadora y la Rena del pasado en equipo contra Oco. Chiste meta: *"¿Viste? Un juego adentro de un juego."*
