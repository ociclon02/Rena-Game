# Guía de estilo del arte

Lo que tiene que respetar todo lo que se dibuje para el juego, para que se vea como una sola cosa.
Versión 2 (13/12/2026): humanos a 24×48 para que la escala con Duna cierre.

## El tono

- **Cálido, tierno y luminoso.** A Rena le gustan las cosas cálidas y le encanta el amarillo.
- **Luz de tarde ("hora dorada")** como luz por defecto: amarillos, dorados, naranjas suaves, cremas.
- **Nada frío ni gris.** Las sombras son tibias (marrones, violáceas, bordó), nunca gris neutro ni negro puro.
- Es un juego sobre recuerdos: tiene que dar nostalgia y ternura, como una foto vieja linda.

## Técnica

| | |
|---|---|
| Resolución del juego | 480×270, escalado entero |
| Tiles de escenario | 16×16 px |
| Personajes humanos | cuadro de **24×48 px**, proporción poco chibi (cabeza ≈ 1/4 del alto). Oco 48 px, Rena 44, Emi nena ~29. Ver "Personajes humanos" más abajo |
| Duna | cuadro de 24×24 px (más ancha que alta, apoyada en el borde de abajo del cuadro) |
| Retratos de diálogo | Duna 64×64 px, **Rena 96×96 px** (una cara humana no se reconoce con menos: ver abajo), de los hombros para arriba, vista 3/4 mirando un poco hacia la derecha. **Semi-realistas**: proporciones y rasgos reales de la persona (o del animal) sacados de las fotos, nunca cara de caricatura ni "personificada". Pueden usar 4 o 5 tonos por color. Referencia aprobada: `personajes/duna/duna_retrato_*.png` |
| Fondo de los PNG | transparente |
| Contorno | 1 px de un **marrón oscuro cálido** (no negro puro). Puede aclararse donde da la luz ("selout"). |
| Luz | viene de **arriba a la izquierda** |
| Sombreado | 2 o 3 tonos por color como máximo, sin degradés ni antialiasing suave, sin "pillow shading" |
| Perspectiva | top-down 3/4, como los RPG clásicos: se ve el frente y un poco la parte de arriba |
| Direcciones | abajo, arriba, derecha (izquierda = derecha espejada) |

## Paleta base

Una paleta compartida para que todo combine. Se puede ampliar con tonos nuevos, pero siempre cálidos.

| Uso | Colores (hex) |
|---|---|
| Contorno y sombra más oscura | `#2e1f1f` `#4a2f2a` |
| Marrones / madera / fuego | `#6b3e2e` `#9c5b3a` `#c98552` `#e8b07a` |
| Amarillos / dorados | `#f2c14e` `#f7d97e` `#fff1c1` |
| Cremas / blancos cálidos | `#fff8e8` `#f3e6cf` |
| Rojos / rosas | `#a8434a` `#e07a7a` `#f4b6b0` |
| Verdes (plantas, collar de Duna) | `#3f6b4a` `#6f9a5a` `#a8c483` |
| Azules / noche (sólo cálidos-violáceos) | `#2f3557` `#4b4e7a` `#8a87b8` |
| Piel | `#f6d3b8` `#e8b096` `#c98a72` |

## Personajes humanos (fijado con Rena; escala v2 del 13/12/2026)

Convenciones para que Oco y los demás salgan de la misma familia. Referencia: `fuentes/rena.py` y
`personajes/rena/`. (La v1 era de 16×32 con cabeza de 1/3 del alto: Duna quedaba gigante al lado. No se usa más.)

**Sprites 24×48**

- **Escala con Duna (el criterio que manda).** Parados sobre el mismo piso, la cabeza de Duna (24×24, no se toca)
  termina en la **cintura** de un adulto: las puntas de las orejas (24 px del piso) llegan a la cintura y el cráneo
  (19 px) queda a la altura de la cadera. La cabeza de Duna (17 px) puede ser apenas más ancha que el torso de un
  adulto (16 px con brazos), nunca el doble.
- **Altura = estatura.** Los pies siempre apoyan en la fila 47. Oco (el más alto) ocupa el cuadro entero: contorno
  de la fila 0 a la 47 (48 px). Rena mide **44 px** (filas 4 a 47) y deja 4 px libres arriba. Una nena como Emi:
  ~29 px (le llega al pecho a Rena y le lleva una cabeza a Duna), con la cabeza casi del mismo tamaño que un adulto.
- **Cabeza de 12 px de ancho × 11 de alto** contando el contorno (dibujo: columnas 7 a 16, 10 filas), o sea 1/4 del
  alto de Rena. No más grande: tiene que verse una persona, no un muñequito cabezón.
- **Reparto del alto** (Rena, filas de dibujo; el contorno suma 1 arriba y 1 abajo): cabeza 5–14 (10), cuello 15
  (1), remera 16–27 (12), pollera 28–33 (6), piernas 34–37 (4), botas 38–46 (9). La **cintura está en la fila 25**
  (22 px sobre el piso), mitad del cuerpo. Para Oco: mismas proporciones estiradas a 48 (cintura ~fila 23).
- **Anchos**: hombros con mangas 14 px de dibujo (columnas 5 a 18), torso 8 (8 a 15), brazos de 2 px separados del
  torso por 1 px de contorno debajo de la manga, piernas de 3 px con 2 de separación, pie 1 px más ancho que la
  pierna. De perfil el torso mide 7 y el pie 5.
- **Cara de frente**: 8 px de piel (6 en la frente, por la raya al medio), ojos de 1×2 px marrón oscuro `#4a2f2a`
  en las columnas 10 y 13, un píxel de rubor/pecas en cada cachete y boca de 2 px. Cejas y nariz no entran: se
  probaron cejas y se pegaban al pelo y a los anteojos (cara de enojada). De perfil la nariz es 1 px que sobresale.
- **Contorno automático**: las grillas se dibujan sin contorno y `contornear()` lo agrega al final, 1 px por fuera de
  la silueta; un hueco de 1 px entre dos partes se vuelve línea de contorno. Las partes (cabeza, torso, pelo,
  brazos, pollera, piernas) son grillas angostas que se pegan con corrimientos y la cabeza es idéntica en todos
  los cuadros.
- **Caminata** de 4 cuadros igual que Duna: contacto (el cuerpo baja 1 px), paso, contacto, paso. De frente y de
  espaldas la pierna de atrás mide 2 px menos en el contacto y 1 menos en el paso (nunca quedan las dos iguales),
  y el brazo contrario baja 1 px mientras el otro se acorta 1. De perfil las piernas hacen tijera (±3 px) y el
  brazo va al revés.
- **Quieto**: 2 cuadros; en el segundo el cuerpo baja 1 px y parpadea.
- **Pelo largo**: se dibuja como parte aparte y se mueve 1 px. De espaldas la mitad de abajo de la cortina se corre
  a un lado en cada paso (0, +1, 0, −1); de perfil queda 1 px atrás en los contactos; de frente los mechones de
  adelante se alargan y acortan 1 px alternados. El de Rena llega a la fila 24, justo arriba de la cintura.
- **Accesorio firma**: los anteojos de sol de Rena van **sobre la cabeza**, para no taparle los ojos. Se leen como
  anteojos por las **dos lentes oscuras de 2×2 px separadas** (`#3a2622`, con un píxel de reflejo) y un puente
  ámbar de 2 px; pelo a los costados de cada lente. No dibujar el marco como una franja clara de lado a lado: se
  lee como vincha.

**Retratos de Rena: 96×96, calcados de la foto** (v3 del 14/12/2026; referencia: `fuentes/rena_retratos.py`.
La v2, de polígonos y sellos inventados, quedó descartada: daba "una pelirroja cualquiera".)

- **El parecido no se inventa, se calca.** La cara sale de `referencias/rena/juntos_abrazo_cocina_media_sonrisa.jpg`
  enderezada (−6°), escalada (0,070 px de retrato por px de foto) y reducida por área a 96×96, con el punto medio
  de los ojos en (48, 40). Todas las coordenadas del script están en ese sistema. `python3 fuentes/rena_retratos.py
  --guias <carpeta>` vuelca la foto calcada con una grilla de 1 px de retrato: de ahí se leen las posiciones.
- **Por qué 96 y no 64**: a esa escala su ojo mide 10×3 px, la ceja 15×2 y la boca 17×5; a 64 el ojo queda en 6×2 y
  la ceja en menos de 1 px de alto, y ya no se distingue la forma del párpado ni el arco de la ceja, que es justo
  lo que la hace ella. 96 es el máximo que entra cómodo en la caja de diálogo (el juego es 480×270).
- **Medidas calcadas** (en el archivo final): nacimiento del pelo fila 17, cejas 32–33, pestañas 38, ojos 39–40,
  base de la nariz 48, boca 53–57, mentón 69. Cara visible de 35 px de ancho × 52 de alto. Pupilas a 16,5 px.
  Es un 3/4 suave hacia la derecha: el ojo cercano mide 10 px y el lejano 8, y el borde lejano de la cara queda a
  2 px del ojo. **No "corregir" estas medidas a ojo**: si algo no se parece, volver a la grilla de la foto.
- **Piel**: la luminancia de la foto, sin los rasgos, desenfocada y cortada en 3 tonos planos (`tonos_piel()`),
  más sombras a mano en las cuencas de los ojos, el plano lejano de la nariz y la mandíbula, y luces en la frente,
  el caballete y el mentón. Así el sombreado es el real pero la piel queda pareja (sin poros, ojeras ni brillos).
- **Rasgos = sellos** (`sello()`): grillas de letras, un carácter por píxel, puestas en las coordenadas calcadas.
  Ojos: fila de pliegue (tono de sombra), fila de pestañas `#422a24`, dos filas de ojo con iris de 4×2 (3×2 el
  lejano), reflejo de 1 px arriba a la izquierda, blanco sólo 1–2 px por lado y más apagado en la fila de arriba, y
  una fila de sombra suave como párpado de abajo. Cejas finas (1 px, 2 en el arranque) con el arco calcado.
  Nariz: aletas y narina visibles, luz en el caballete y la punta, arito dorado de 2 px en la aleta lejana.
  Boca: arco de cupido, línea `#9a4a48` de 16 px que sube hacia la comisura lejana, labio de abajo con brillo.
- **Expresiones**: risa y enojada están calcadas de `juntos_sonrisa_nariz_fruncida.jpg` y
  `juntos_enojada_trompita.jpg`, alineadas con la base por los ojos (`DONANTES`), y sólo se trasplantan cejas,
  ojos, nariz y boca. Risa = cejas 1–2 px más bajas y rectas, ojo de una sola fila con el cachete empujando,
  sonrisa de 19 px con tres filas de dientes y comisuras oscuras. Enojada = cejas en diagonal hacia el entrecejo,
  pestañas rectas una fila más abajo, trompita angosta (11 px) y alta con las comisuras hacia abajo y el mentón
  fruncido. Sorpresa (cejas 2 px arriba, una fila de blanco sobre el iris, boca en "o"), "¿qué?" (ceja cercana
  arriba, lejana baja, boca corrida) y emocionada (cejas con la punta de adentro arriba, reflejos extra y píxeles
  casi blancos en el párpado de abajo) se pintan a mano sobre los rasgos de la neutral.
- **Pelo, ropa y accesorios no se calcan** (en la foto está despeinada): polígonos y mechones. El pelo cae lacio
  y **pegado** (6–8 px a cada lado de la cara, nada de carpa), tapa sienes y orejas y forma una V invertida sobre
  la frente, que así no se ve enorme aunque mida lo real. Base `#c86a34` con muchos mechones `#9a4526` y pocos
  brillos: se lee cobrizo y no naranja. Anteojos de marco amarillo sobre la cabeza, argollas, dos cadenitas
  (crucecita y medalla), remera marrón.
- **Todas las expresiones comparten la misma base** (cabeza, pelo, ropa, luz); sólo cambian los sellos.
- Contorno marrón sólo en la silueta. Fondo transparente.

**Colores nuevos (todos cálidos)**

| Uso | Colores (hex) |
|---|---|
| Pelo cobrizo de Rena (sombra → brillo) | **v2, menos naranja** — sprite: `#9a4526` `#c86a34` `#e59356`; retratos: `#74341c` `#9a4526` `#c86a34` `#e59356` `#f2b07a` |
| Piel en retratos (pliegue → luz) | `#b9745c` `#dfa283` `#efbfa3` `#f6d3b8` `#fde6d2`; pecas `#e6b092`, rubor `#f7c3b0` y `#f4ae9f` |
| Remera marrón | `#4a3226` `#5e4030` `#7a5640` `#96705a` (sprite: `#5e4030` `#80583f` `#9c7452`) |
| Botas verde oliva | `#4a5a2c` `#6f8440` `#a3b062` |
| Ojos avellana | iris `#5a3a20` `#7a5228` `#a8803e`, pupila `#2e1f1f`, pestañas `#422a24` |
| Cejas castañas | `#8a5636` `#b27a4e` |
| Labios | `#9a4a48` `#cf7672` `#e39890` `#f2b4a8` |
| Oro (joyas) | `#a8742c` `#f2c14e` `#fff1c1` |
| Anteojos: marco **amarillo** / lentes | retratos: `#d49a2e` `#f2c14e` `#fbe38e` / `#3a2622` `#5a3a30` `#8f6048` (sprite: puente `#f2b544`, lente `#3a2622`, reflejo `#8f6048`) |

## Archivos

- Cada personaje en `arte/personajes/<nombre>/`. Los sprites como **hojas horizontales** (todos los cuadros de una
  animación en una fila), con nombre `<nombre>_<animacion>_<direccion>.png`.
- Cada dibujo se genera con un **script de Python** en `arte/fuentes/`, para poder corregirlo y regenerarlo.
- Para revisar: un `preview_*.png` ampliado ×6 y, si hay animación, un `preview_*.gif`.
