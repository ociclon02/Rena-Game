# Zona: Puerto Madero (se ponen de novios)

> Ficha de zona. "El recuerdo" es lo que contó Oco (21/12); el resto es cómo lo convertimos en juego.
> 💡 = idea mía (Claude) aprobada por Oco, pero que no pasó así: es juego, no recuerdo.

## El recuerdo (lo que pasó de verdad)

- Llegaron y caminaron un poquito hasta **La Parolaccia**, el restaurante sobre Puerto Madero.
- Cenaron **afuera, en la terraza**: un lugar privado muy lindo, con un árbol enorme arriba, sombrillas crema,
  mesas redondas de mármol. Ella comió **ñoquis**; él, otra pasta (cree que **fideos**). La pasaron hermoso.
  Se sacaron dos selfies en la mesa: una sonriendo y otra haciendo trompita.
- Era **de noche**. Al salir caminaron cerca del río, y ahí **Oco le pidió que fuera su novia**. Le dio un
  **ramo de flores de varios colores**, que estaba **en el baúl** (en el juego lo lleva en la espalda: Oco dijo
  que puede ser así si es más divertido).
- Lo que le dijo, más o menos: que le gustaba, que era muy linda, que estaban pasando unos meses muy lindos,
  que lo hacía muy feliz, y que no dudaba de que Jesús quería esto para ellos.
- Ella **sospechaba, pero no tanto**. Le dijo que sí.
- Se quedaron abrazados, riéndose y charlando un rato. Se les acercó **un señor en situación de calle** a
  pedirles plata; no tenían nada para darle, pero le vieron **un rosario** puesto y le dijeron: "Mirá, tenés un
  rosario, no tenemos mucho para darte, pero podemos rezar". Rezaron con él, le re gustó y se fue muy contento.
- Fotos: dos en la terraza y dos en la costanera después (`arte/referencias/puerto_madero/`, privadas).
  La ropa: la de la ficha (Rena: top amarillo, campera de gamuza bordó, pollera blanca con volados, borcegos
  negros, collar de perlitas; Oco: camisa crema, saco azul oscuro, pantalón negro).
- **"Ay callate, nono basta callate"** es un chiste interno: tiene que ser una de las respuestas.

## El nivel

Lo que une todo 💡: **la jugadora ve lo que Oco tenía en la cabeza esa noche**, en nubecitas de pensamiento.
Rena no lo vio; la jugadora sí. La jugadora es la Rena de esa noche (`rena_madero`); Oco con `oco_madero`.
Duna no va.

1. **El dique: "¿Qué tenés ahí atrás?"** (sala `dique`). La caminatita hasta La Parolaccia. Oco lleva el ramo
   escondido en la espalda (la jugadora lo ve; Rena no) y siempre se da vuelta para mirarla de frente.
   Mecánica 💡: llenar la **barra de sospecha** espiándole la espalda. Si Rena se pone detrás de Oco, la barra
   sube; Oco se da vuelta enseguida. Para distraerlo, Rena le señala cosas ("¡Mirá!"): el Puente de la Mujer,
   la luna, una lancha que pasa. Mientras Oco mira para allá, la espalda queda a la vista. Con la barra llena
   llegan al restaurante, y la barra termina en "un poquito" (sospechaba, pero no tanto).
2. **La cena: los nervios de Oco** (minijuego `nervios.gd`, en primera persona como la otra cena: Rena
   sentada, Oco enfrente con las mismas caras de la otra cena y la camisa de esa noche; Oco, 21/12).
   De la cabeza de Oco salen nubecitas con sus miedos 💡 ("¿Y si dice que no?"). La jugadora las revienta con
   click y cada una se vuelve una lucecita cálida que queda colgada en el árbol. Las que llegan arriba se
   ponen oscuras y Oco transpira (nervioso no la mira a los ojos). Reventar nubes carga la **risa de Rena**:
   con la barra llena, Espacio (o click) y se ríe, y la risa deshace todas las nubes de una. El tiempo lo marcan los platos (ñoquis y
   fideos) que se van vaciando. **Que nada arruine el momento** 💡 (Oco, 21/12, lo pidió para alargarla): cada
   tanto un lío, con un "!" y su reloj: el mozo que tropieza con la bandeja, Duna que va por el pan (Duna no
   estaba: es chiste), el celular de Oco que vibra, el ramo que se le asoma por el hombro. Click a tiempo y se
   evita; si no, pasa y a Oco le salen dos nubes más. La cena dura ≈ 95 s. No se pierde: al final el árbol queda lleno de luces. Cierra con dos fotos
   de Oco (sonrisa y trompita).
3. **La costanera: la pregunta** (sala `costanera`). Caminan hasta la baranda; nubecitas de Oco 💡 ("Ahora.
   …No. …¡Ahora!"). Lo que le dijo, el ramo que sale de la espalda, y la pregunta, con dos respuestas: "Sí" y
   "Ay callate, nono basta callate". Después, abrazados; el señor del rosario; rezan los tres.
   Cierre: la foto de la costanera y el pedazo de carta.

## Textos

`dialogos/puerto_madero.txt`. Las nubes de Oco y las excusas del ramo son 💡: Oco las puede cambiar.

## ⏳ Pendiente

- Qué tenía el ramo exactamente (por ahora "varios colores lindos").
- Qué le contestó ella exactamente (por ahora "Sí", más el chiste interno).
- El pedazo de carta (`dialogos/carta.txt`, sección `puerto_madero`): lo escribe Oco.
