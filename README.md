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

Por ahora el juego arranca directo en el **prototipo de las rifas** (cajas grises):

```bash
godot --path .
```

Todo se juega con el mouse. `Espacio` también avanza los diálogos, y los números eligen opciones.

Para probarlo de punta a punta sin jugar (abre una ventana, saca capturas y se cierra solo):

```bash
RENA_CAPTURAS=/una/carpeta godot --path . --resolution 960x540 -- --bot
```

## Probar fechas sin esperar

En `scripts/sistemas/calendario.gd`, poner `dia_simulado` en el día del viaje que se quiera probar.
**Volver a ponerlo en `-1` antes de exportar el build final.**
