# Zona: la cena

> Ficha de zona. "El recuerdo" es lo que contó Oco; el resto es cómo lo convertimos en juego.
> Lo marcado con ❓ es información que falta. Lo marcado con 💡 es propuesta mía, todavía sin decidir.

## El recuerdo (lo que pasó de verdad)

- Fueron a cenar los dos. **Ninguno sabía qué quería el otro:** si al otro le interesaba una relación o
  sólo ser amigos.
- Se sentaron **enfrentados**.
- Ella comió **una ensalada** (cree Oco); él, **milanesa con papas**.
- **Duna todavía no existía:** para todos es un perro desconocido.
- **La invitó Oco**, y ella aceptó.
- Hablaron, entre otras cosas, de sus testimonios (cómo llegó cada uno a la fe). Oco no se acuerda bien y
  no le importa tanto que esté.
- Oco no se acuerda qué tenía puesto ella: el placard queda libre.
- **Su flor favorita es el jazmín.**
- **En la época de "amigos", mientras veían si se gustaban, compartían mucha música.**
- **Se mandaban las canciones por WhatsApp, links de Spotify.** Las dos principales, que le mandó Oco:
  **"Watch Your Mouth"** y **"Fishes and Loaves"**, de **Josiah Queen** (130 BPM en 4/4 y 72 BPM en 6/8).
- **En la cena no se dijeron nada explícito** (ni "amigos": eso fue después, en el parque; ver `sueno.md`).
- **El jazmín le hace acordar mucho a su abuela, Susana:** la representa a ella.
- ❓ Dónde fue.

## Lo que pidió Oco (17-18/12)

1. **Primera parte: vestirse.** Que la jugadora elija ropa, peinado, todo. Según lo que elija, Oco le dice
   un cumplido.
2. **Una barra de "saber qué quiere el otro"** (confianza en lo que quiere el otro): en la charla sube y
   baja, y **tiene que terminar medio baja, sí o sí.** Pase lo que pase, no se puede perder.
3. Falta la mecánica de la cena en sí.

## Cómo es el nivel (corazón jugable, 18/12)

Le gustó todo: vestirse, la mesa de frente, las miradas, las frases, el jazmín y el cambio de silla. Es el
primer nivel que **no es top-down**. Todo lo que no está en "El recuerdo" es invento mío y se puede cambiar.

1. **El vestidor** (`vestidor.gd`): frente al espejo, ropa, pelo, un detalle y abrigo (con flechitas o
   botones). Duna, sentada en la cama, opina con un globito. Las prendas, lo que piensa Duna y el cumplido
   de cada una están en `dialogos/cena.txt` (`ropa`).
2. **La mesa** (`mesa.gd`), en primera persona desde la silla de Rena:
   - **Las miradas:** mouse arriba (o flechita) es mirarlo; abajo, el plato. Él mira el plato, la
     ventana, al mozo… y antes de mirarte se le van las pupilas al centro. Si se cruzan las miradas, los
     dos miran para otro lado, se ponen colorados, ella piensa algo ("¿Me miró porque le gusto, o porque
     tengo lechuga en los dientes?") y el jazmín se mueve.
   - **Bocado y pregunta** (en vez del tomate que corría): click en el plato es un bocado y la boca queda
     llena un ratito. Si él pregunta justo ahí, ella contesta "¡Mmhmm!" y él se ríe. Antes de preguntar
     levanta las cejas y toma aire, pero eso sólo se ve mirándolo… y mirándolo se cruzan las miradas.
     Con la boca vacía, se contesta (UNA y sus mil materias, los testimonios…).
   - **Las frases ambiguas** (a los 3, 6 y 9 bocados): ella elige cómo leerlas y el jazmín se abre o se
     cierra un poco.
   - **El perro desconocido** se asoma abajo de la mesa: si le das lechuga no la quiere; si no, le roba
     las papas a Oco.
3. **El cambio de silla** (la misma `mesa.gd`, desde el lado de Oco): ahora se ve a Rena (con la ropa que
   eligió) y los pensamientos de él, que son casi los mismos que los de ella. Al final él casi le dice
   algo: "Sos re… re… ¿pedimos la cuenta?". **El jazmín se cierra, pase lo que pase.** De acá sale la foto de la
   pared: Rena del otro lado de la mesa.
4. **"Amigos"** (`chat.gd` + `ritmo.gd`): el celular de Rena, el chat con Oco. Él le manda "Watch Your
   Mouth"; se toca y arranca el **juego de ritmo** (flechitas que bajan, sin perder). Ella contesta, pasan
   semanas, y le manda "Fishes and Loaves". Después, el pedazo de carta.

## Las canciones (el audio)

Las canciones tienen derechos: **no van al repo público.** Para que suenen de verdad, poné los archivos en
`audio/canciones/watch_your_mouth.ogg` y `audio/canciones/fishes_and_loaves.ogg` (esa carpeta está en el
`.gitignore`; también sirve .mp3). Si no están, suena un metrónomo al mismo ritmo. Las flechitas se arman
solas a partir del BPM; con el audio puesto hay que ajustar `inicio` (desde qué segundo se juega) en
`scripts/zonas/cena/chat.gd` para que caigan justo, o armar un mapa a mano.

## Para calibrar cuando lo juegues

- ¿Las miradas se entienden? ¿Te mira muy seguido o muy poco? (`_mirada_del_otro` en `mesa.gd`)
- ¿Diez bocados es mucho o poco? ¿Las preguntas llegan seguido?
- ¿El juego de ritmo es muy fácil o muy difícil? ¿Un minuto por canción está bien?
- Los cumplidos, las frases, las preguntas y los mensajes del chat son todos borrador: los pasás a tu voz.

## Ideas que había antes (descartadas o usadas)

- **La barra es un jazmín en el florero de la mesa** (decidido: le gustó la flor, y el jazmín es la favorita
  de ella): se abre cuando ella está más segura de lo que
  quiere él y se cierra cuando duda. Al final queda cerrada, pase lo que pase.
- 💡 **Las miradas:** juego de timing. Oco mira el plato, la ventana, a ella. Mirarlo cuando no mira es
  seguro; si se cruzan las miradas, los dos miran para otro lado y la flor se mueve.
- 💡 **Lo que dice vs. lo que significa:** cada frase ambigua de Oco ("sos re buena compañía") se puede
  leer de dos formas; la jugadora elige cómo la lee y la flor sube o baja. Al final, una frase imposible
  de leer la cierra.
- 💡 **Los cumplidos nerviosos:** el cumplido de la entrada sale torpe ("Estás muy… abrigada"), y ya
  arranca la duda.
- 💡 **Duna debajo de la mesa:** perro desconocido en un restaurante; el mozo la quiere sacar, ella va por
  las papas de la milanesa.
- La idea vieja de `diseno.md` (silencio incómodo, temas absurdos, lo que Oco dice vs. lo que piensa) era
  mía: queda o se va según lo que pasó de verdad.

## Romper el top-down (pedido de Oco, 18/12)

Oco quiere que algunos niveles cambien de formato para cortar la monotonía del top-down. Ideas suyas: un
**juego de ritmo con flechitas** con una canción que compartían (para la época de "amigos") y el pool y el
bowling (ya en Jobs). Le gustaron las miradas, pero no ve cómo encajan en el top-down, y siente que al
nivel le falta algo.
