# Publicar el juego en itch.io

Página: **https://oco-ciclon.itch.io/regalo-sorpresa** (cuenta `oco-ciclon`).

## 1. Armar el zip

```bash
bash herramientas/exportar_web.sh
```

Deja `build/rena_web.zip` (lo que se sube) y `build/web/` (para probar antes en la compu):

```bash
python3 -m http.server 8060 --directory build/web
```

y abrir http://localhost:8060.

El script corta si alguna foto personal de `arte/referencias/` llegara a colarse en el paquete.

## 2. Subirlo (la primera vez)

En itch.io: **Dashboard → regalo-sorpresa → Edit game**.

1. **Uploads → Upload files:** elegir `build/rena_web.zip` y marcar **"This file will be played in the browser"**.
2. Aparece **Embed options**. Poner:
   - **Viewport dimensions:** `960` × `540`
   - **Mobile friendly:** no
   - **Automatically start on page load:** no (que aparezca el botón "Run game": el sonido necesita un click)
   - **Fullscreen button:** sí
   - **Enable scrollbars:** no
   - **SharedArrayBuffer support:** no (el juego no lo necesita)
3. **Save**.
4. Abrir la página y jugar un poco para ver que anda.

## 3. Dejarla privada con contraseña

En **Edit game → Visibility & access**:

- Elegir **Restricted**. Así no aparece en búsquedas, en tu perfil ni en Google.
- Ponerle una **contraseña**.
- **Save**.

Para Rena, el link con la contraseña adentro (así no la tiene que escribir):

```
https://oco-ciclon.itch.io/regalo-sorpresa?password=LACONTRASEÑA
```

## 4. Subir una versión nueva (arreglos durante el viaje)

1. `bash herramientas/exportar_web.sh`
2. En **Edit game → Uploads**, en el archivo que ya está: **Replace** (o subir el nuevo y borrar el viejo),
   con "played in the browser" marcado.
3. **Save**.

**La partida de Rena no se pierde** al subir una versión nueva: se guarda en su navegador, no en itch.io.
Lo que sí la borra: jugar en otra compu u otro navegador, modo incógnito, o borrar los datos del navegador.
Hay que avisarle que juegue siempre en la misma compu y el mismo navegador.

**Nunca borrar la página ni cambiarle la dirección**: el link de Rena dejaría de andar.
