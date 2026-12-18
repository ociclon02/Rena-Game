# Rena Game

Un regalo para Rena. El diseño completo está en [docs/diseno.md](docs/diseno.md).

## Abrir el proyecto

```bash
godot --editor --path .
```

(Godot 4.8 está instalado en `~/.local/opt/godot-4.8` y enlazado como `godot` en `~/.local/bin`.)

## Estructura

| Carpeta | Qué va |
|---|---|
| `docs/` | Documento de diseño |
| `escenas/` | Escenas de Godot (`zonas/`, `minijuegos/`, `ui/`) |
| `scripts/sistemas/` | Autoloads: `Estado` (guardado y progreso), `Calendario` (qué se abre cada día), `Dialogo` (la caja de diálogo), `Guion` (lee los diálogos de `dialogos/`), `Sonido` (música y efectos), `Juego` (pasar de una pantalla a otra) y `Pruebas` (el modo de prueba, F1) |
| `scripts/comun/` | Piezas que usan todas las zonas: `Zona` (la base de cada recuerdo), `Sala`, `Personaje`, `Bloque`, `Hud`, `Efectos`, `Ui` |
| `scripts/zonas/` | Una carpeta por zona (`prologo/`, `cuarto/`, `facu/`, `rifas/`, `retiro/`) |
| `arte/` | Sprites y tiles (`personajes/`, `escenarios/`, `ui/`) |
| `audio/` | `musica/` y `sfx/`. Qué es cada sonido y cómo reemplazarlos: [audio/LEEME.md](audio/LEEME.md) |
| `dialogos/` | Los diálogos, en texto. Cómo se escriben: [dialogos/LEEME.md](dialogos/LEEME.md) |

## Jugar el prototipo

El juego arranca en la **pantalla de título** (Jugar/Seguir y Opciones). La primera vez, "Jugar" arranca el
**prólogo** (el tutorial); después lleva al **cuarto de Rena** (todo en cajas grises). En el cuarto se entra a
los recuerdos tocando los **marcos que brillan** en la pared de fotos (cumple de Facu, rifas, retiro); al
terminar uno aparece el pedazo de carta y se vuelve al cuarto con la foto nueva en la pared. El buzón tiene
una postal por día, el escritorio la carta y la mesita las velas. Antes del 13/01 está todo abierto. Adentro del juego, el botón **II** de arriba a
la derecha (o Esc) pausa. Los créditos (con el contador del "¿qué?") se ven desde el modo de prueba (F1).

```bash
godot --path .
```

Para entrar directo a una zona: `godot --path . res://escenas/zonas/rifas.tscn` (o `prologo.tscn`, `facu.tscn`, `retiro.tscn`).

Se juega con el mouse o con el teclado: flechitas/WASD para moverse, Espacio (o E) para usar lo que está
cerca, Q (o Shift o click derecho) para que Duna ladre. Espacio también avanza los diálogos y los números
eligen opciones. Para entrar directo al cumple: `godot --path . res://escenas/zonas/facu.tscn`.

### El bot de prueba

Juega solo de punta a punta (título → opciones → prólogo → cuarto → pausa, buzón, carta, velas → cumple de Facu → carta → cuarto), saca capturas
y se cierra. Los créditos tienen su propio bot: `godot --path . res://escenas/creditos.tscn -- --bot`.
Usa su propia partida (`partida_bot.json`), así que no toca la de verdad.

```bash
RENA_CAPTURAS=/una/carpeta godot --path . --resolution 960x540 -- --bot
```

Sin pantalla (más rápido, sin capturas; sirve también con la compu bloqueada, que si no deja al juego
esperando a que se dibuje la ventana):

```bash
godot --headless --path . -- --bot
```

## Publicar en la web

`bash herramientas/exportar_web.sh` arma `build/rena_web.zip`, que se sube a itch.io
(https://oco-ciclon.itch.io/regalo-sorpresa). Paso a paso en [docs/publicar.md](docs/publicar.md).

## Modo de prueba (F1)

Mientras desarrollamos, **F1** abre un panel para simular el día del viaje (y ver qué se abre cada día),
saltar a cualquier zona, terminar la zona actual de una o borrar la partida. El día simulado se recuerda
entre corridas; también se puede arrancar con uno: `godot --path . -- --dia=5`.

En el build final (exportado como *release*) el panel no existe y manda la fecha de la compu.

## Guardado

Se guarda solo: al terminar cada zona y, adentro de una zona, al cambiar de sala y al terminar cada
estación. Si se cierra el juego a la mitad, al volver a entrar a esa zona sigue desde ahí
("Seguís donde habías quedado"). Lo que se estaba haciendo en ese momento (por ejemplo, la mitad del aula)
arranca de nuevo, sin contar nada dos veces.

Para probar las ayudas: `-- --bot --bot-ayuda` se deja agarrar 2 veces por el profe, se equivoca a
propósito en la mímica (así aparece "Que lo haga Oco") y se queda quieta 20 segundos (la flechita).

Para probar que se retoma bien: `-- --bot --bot-cortar` juega hasta terminar el aula y corta;
`-- --bot --bot-continuar` vuelve a abrir esa misma partida y la termina.
