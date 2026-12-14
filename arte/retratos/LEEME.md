# Retratos de diálogo

Los retratos grandes que aparecen arriba de la caja de diálogo cuando alguien habla.
Son ilustraciones hechas con Nano Banana (los prompts están en [../prompts_retratos.md](../prompts_retratos.md)).

## Cómo agregar uno

1. Guardá la imagen tal como sale de Nano Banana (con el fondo liso) en
   `originales/<personaje>/<expresion>.jpg`, por ejemplo `originales/rena/risa.jpg`.
   - `<personaje>` es el nombre que usa en los diálogos, en minúscula y sin tildes:
     `Oco` → `oco`, `El que ya compró` → `el_que_ya_compro`.
   - `<expresion>` es la que se escribe en los diálogos: `Rena (risa): …` usa `risa`.
     **`neutral` es obligatoria**: es la que se usa cuando no se pide ninguna o falta la pedida.
2. Corré:
   ```bash
   python3 arte/fuentes/preparar_retratos.py --ver
   ```
   Le saca el fondo, la achica y la deja en `<personaje>/<expresion>.png`. Con `--ver` arma también
   `originales/_control.png` (cada retrato sobre fondo oscuro y claro) para revisar que el recorte quedó limpio.
3. Abrí el proyecto en Godot (o corré `godot --headless --editor --quit --path .`) para que importe el PNG.
4. Para verlo: `godot --path . res://escenas/pruebas/retratos.tscn` muestra todos los retratos con todas
   sus expresiones, y una conversación de prueba.

Lo que está en `originales/` no entra al juego (tiene un `.gdignore`); las subcarpetas de ahí adentro
(por ejemplo `originales/rena/descartes/`) se ignoran, sirven para guardar versiones viejas.

## Estado

| Personaje | Retratos | Estado |
|---|---|---|
| Rena | neutral | provisorio (falta el definitivo con la cara más fiel) |
| Oco | neutral | provisorio (falta rehacerlo con el prompt de Oco y el estilo de Rena) |
| Duna | — | sus retratos en pixel art están en `arte/personajes/duna/`; hay que rehacerlos como ilustración |
