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
| `scripts/sistemas/` | Autoloads: `Estado` (guardado y progreso), `Calendario` (qué se abre cada día), `Dialogo` (la caja de diálogo) y `Guion` (lee los diálogos de `dialogos/`) |
| `scripts/comun/` | Piezas que usan todas las zonas: `Zona` (la base de cada recuerdo), `Sala`, `Personaje`, `Bloque`, `Hud`, `Efectos`, `Ui` |
| `scripts/zonas/` | Una carpeta por zona (por ahora, `rifas/`) |
| `arte/` | Sprites y tiles (`personajes/`, `escenarios/`, `ui/`) |
| `audio/` | `musica/` y `sfx/` |
| `dialogos/` | Los diálogos, en texto. Cómo se escriben: [dialogos/LEEME.md](dialogos/LEEME.md) |

## Jugar el prototipo

El juego arranca en el **cuarto de Rena** (provisorio, en cajas grises). Desde la puerta se entra a las
**rifas**; al terminarlas aparece el pedazo de carta y se vuelve al cuarto con la foto nueva en la pared.

```bash
godot --path .
```

Para entrar directo a una zona: `godot --path . res://escenas/zonas/rifas.tscn`.

Todo se juega con el mouse. `Espacio` también avanza los diálogos, y los números eligen opciones.

### El bot de prueba

Juega solo de punta a punta (cuarto → rifas → carta → cuarto), saca capturas y se cierra.
Usa su propia partida (`partida_bot.json`), así que no toca la de verdad.

```bash
RENA_CAPTURAS=/una/carpeta godot --path . --resolution 960x540 -- --bot
```

Sin pantalla (más rápido, sin capturas; sirve también con la compu bloqueada, que si no deja al juego
esperando a que se dibuje la ventana):

```bash
godot --headless --path . -- --bot
```

## Probar fechas sin esperar

En `scripts/sistemas/calendario.gd`, poner `dia_simulado` en el día del viaje que se quiera probar.
**Volver a ponerlo en `-1` antes de exportar el build final.**
