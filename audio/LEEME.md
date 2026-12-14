# Sonido

Todo lo que suena ahora es **provisorio**: lo genera `fuentes/sonidos_provisorios.py`
(`python3 audio/fuentes/sonidos_provisorios.py`, necesita ffmpeg para la música). Sirve para tener el
sistema andando; los definitivos van a salir de bancos gratuitos con licencia libre (o mejores versiones
de estos).

**Para reemplazar uno:** poné el archivo nuevo con **el mismo nombre** (`.ogg` o `.wav`) y listo, no hay
que tocar código. Si falta un archivo, el juego no se rompe: no suena y avisa en la consola.

`fuentes/muestrario.ogg` tiene todos los efectos seguidos y un pedacito de cada música, para escucharlos
de una (no se sube al repo; se vuelve a armar cuando cambian).

## Música (`musica/`, en loop)

| Archivo | Dónde suena |
|---|---|
| `cuarto` | El cuarto de Rena: tranquila y cálida |
| `rifas` | Las rifas: movida y un poco nerviosa (en la biblioteca baja sola) |

## Efectos (`sfx/`)

| Archivo | Cuándo suena |
|---|---|
| `letra` | Cada pocas letras mientras se escribe un diálogo, con el tono de quien habla (Oco más grave, Rena más aguda) |
| `click` / `hover` | Tocar algo / pasar el mouse por arriba de algo que se puede tocar |
| `paso` | Click en el piso (Rena va para allá) |
| `elegir` | Elegir una opción |
| `pop` | Aparece un globito |
| `venta` + `brillo` | Una venta (y el confeti) |
| `puerta` | Cambiar de sala |
| `duna` / `guau` | Acariciar a Duna / Duna ladra |
| `shh` | La bibliotecaria |
| `golpe` | La pantalla tiembla |
| `fallo` | Un error en un minijuego (gracioso, no triste) |
| `ayuda` | Aparece "Que lo haga Oco" |
| `ding` | Aparece la flechita |
| `papel` + `campanita` | El pedazo de carta; la foto nueva en la pared |
