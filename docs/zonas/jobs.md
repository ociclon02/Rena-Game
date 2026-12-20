# Zona 6b · Jobs (de las primeras salidas)

**Entra** (Oco, 21/12). Va entre Chaco y Puerto Madero. Oco va a mandar fotos del lugar.

## Lo real

- ⏳ Falta: qué pasó ese día, quién ganó, a qué jugaron, si hubo juego de mesa (¿cuál?), cómo era el
  local (fotos).

## Los minijuegos (hechos el 21/12, antes de saber la historia)

Se prueban solos con la escena de prueba:

```
godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=bowling
godot --path . res://escenas/pruebas/minijuegos.tscn -- --juego=pool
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
- Oco juega solo en los dos (apunta al bolsillo, a la bola que mejor entra), con un poco de error.
- Física común: `scripts/zonas/jobs/fisica_bolas.gd`. Textos (borrador): `dialogos/jobs.txt`.
- El arte es dibujado por código (provisorio) hasta tener las fotos del lugar.

## Ideas (💡, sin confirmar)

- La jugadora y la Rena del pasado en equipo contra Oco. Chiste meta: *"¿Viste? Un juego adentro de un juego."*
