# Rena Game: plan de trabajo

> Qué se hace y en qué orden. Sin fechas: se avanza de un ítem al siguiente.
> El diseño (qué es el juego) está en [diseno.md](diseno.md); este archivo es **cómo lo construimos**.
> Se marca `[x]` cuando un ítem cumple su "listo cuando".

---

## 1. La idea general

1. **Primero el motor, después el contenido.** Hoy las rifas tienen todo metido adentro de la zona (salas,
   click para caminar, Duna, HUD, frases escritas en el código). Antes de hacer más zonas, eso se separa en
   piezas comunes. Así cada zona nueva es casi sólo contenido: salas, diálogos y su minijuego.
2. **Primero el corazón de todas las zonas, después los detalles de todas** (decidido el 18/12). Cada zona
   se hace jugable en cajas grises, con su juguete y sus diálogos borrador; recién con el juego entero
   armado se pasa al arte, las animaciones y los textos con tu voz. El camino web (subir, guardar en el
   navegador) ya se probó con las rifas, así que no hace falta una zona terminada para descubrir
   problemas de ese tipo.
3. **Las zonas se hacen en el orden en que se abren.** Rena las va a jugar en ese orden y el juego se
   entrega así: el día 1 sólo se necesitan el prólogo y la zona 1. Lo que se abre tarde se hace al final.
4. **Toda zona pasa por la misma receta** (sección 4). Nada de "arte primero" ni "diálogos al final": cada
   paso tiene su momento y su responsable.
5. **Dos carriles en paralelo.** Mientras yo programo, Fable dibuja (en segundo plano) y vos escribís lo que
   sólo vos podés escribir (recuerdos, chistes con tu voz, la carta, las postales).

---

## 2. Antes de empezar: decisiones que destraban todo

- [x] **¿Se trabaja durante el viaje?** No: **todo se termina y se sube antes del 13/01.** Las zonas se
      siguen abriendo por fecha, pero ya están todas adentro del juego desde el primer día.
- [ ] **Fecha exacta de vuelta** (define cuándo se abre "El futuro" y cuántos días tiene el calendario).
- [x] **Jobs (6b):** entra (Oco, 21/12), entre Chaco y Puerto Madero.
- [x] **Git + copia en GitHub** (repo público en la cuenta personal). Cada ítem terminado es un commit.

---

## 3. El orden de trabajo

### Fase A · El motor (todo lo que usan todas las zonas)

Cada ítem se prueba con las rifas, que ya existen, para no programar a ciegas.

- [x] **A1 · Zona base.** Sacar de `rifas.gd` lo común a una clase `Zona`: salas y pasar de una a otra con
      fundido, click para caminar, Duna que sigue y se puede acariciar, Oco que sigue, resaltar lo clickeable,
      HUD, olfato. *Listo cuando:* las rifas funcionan igual que hoy pero `rifas.gd` sólo tiene lo propio.
- [x] **A2 · Diálogos en archivos de texto.** Un formato simple en `dialogos/` que puedas editar vos sin
      tocar código: quién habla, con qué expresión, opciones, condiciones ("si ya habló con el profe"),
      y el "¿qué?" que se cuenta solo. *Listo cuando:* todos los textos de las rifas salen de archivos y
      vos podés cambiar una frase, guardar y verla en el juego.
- [x] **A3 · Retratos en la caja de diálogo.** El retrato grande al costado, con su expresión; filtro suave
      para las ilustraciones de Nano Banana (no pixelado). *Listo cuando:* Rena y Duna hablan con retrato.
- [x] **A4 · Escenas armadas (cinemáticas).** Una forma corta de escribir "Oco camina hasta acá, espera,
      dice esto, fundido a negro". Las vamos a usar en todas las zonas (llegadas, momentos tiernos, finales).
      *Listo cuando:* el final de las rifas está hecho con esto.
- [x] **A5 · Cierre de zona.** El esqueleto común del final: momento tierno → pedazo de la carta →
      el Oco se desvanece → vuelve al cuarto → aparece la foto en la pared. *Listo cuando:* al terminar las
      rifas pasa todo eso y queda guardado.
- [x] **A6 · Guardado y calendario completos.** Guardado automático por zona (y a mitad de zona en las
      grandes), qué está abierto según la fecha, y un **modo de prueba** para simular cualquier día y saltar
      a cualquier zona. *Listo cuando:* cerrar el juego en cualquier momento no hace perder más que un ratito.
- [x] **A7 · Ayudas anti-frustración.** "Que lo haga Oco" después de 2 intentos, la flechita si se queda
      quieta, objetivo visible arriba, rastro de huellitas de Duna. Una sola vez, reusable en todo minijuego.
- [x] **A8 · Sonido y "juice".** Música con cambios suaves entre zonas, efectos al tocar cosas, y los
      efectos que ya existen (confeti, rebotes) ordenados para usarlos en cualquier lado.
- [x] **A9 · Pantalla de título, pausa y opciones** (volumen y poco más) y **créditos** con el contador del
      "¿qué?".
- [x] **A10 · Build web y página privada.** Exportación web (`herramientas/exportar_web.sh`, guía en
      `docs/publicar.md`), subida a https://oco-ciclon.itch.io/regalo-sorpresa (en Draft) y probada desde ahí:
      la partida terminada y la de a mitad de zona sobreviven a recargar la página. La contraseña
      (Restricted) se pone en la entrega (D6).

### Fase B · El corazón de cada zona (cajas grises)

**Decidido el 18/12:** primero el corazón de **todas** las zonas, y después los detalles de todas. "Corazón"
es la zona jugable de punta a punta en cajas grises: su juguete, sus desafíos, sus diálogos borrador, el
cierre con la carta y la foto. Así se ve el juego entero temprano, se prueba qué es divertido y los
detalles (arte, animaciones, tu voz) se hacen después, todos con el mismo criterio.

Cada ítem es los pasos 1 a 4 de la receta (sección 4). Listo cuando: se juega de punta a punta y vos decís
"es divertido".

- [x] **B1 · Cumple de Facu.** Ficha: [zonas/cumple_facu.md](zonas/cumple_facu.md). Manejar a Duna para
      hacer lío con un propósito: 8 travesuras (sánguche, anteojos, tele, picada, sillón, globos, guitarra,
      Oco de la manga), Facu que interrumpe, retos si Duna se sube a la mesa, 3 cruces con "Operación
      Conquista" (tarjetas y química) y la foto del GM (10 segundos para reacomodar la fila), que después
      aparece de verdad en la pared del cuarto. Falta tu parte: los datos reales (ver la ficha).
- [ ] **B2 · Las rifas.** Ficha: [zonas/rifas.md](zonas/rifas.md). Hecho (18/12): 40 rifas contra reloj
      blando (5:30) por el campus; venta al paso con la barrita (rachas, Duna con ojitos, apurados,
      auriculares, parejas); grupo de estudio y cadena de trueques (resaltador → destapador → buffet →
      medialuna para el hambriento o +30 s para Oco); aula y biblioteca (mímica con más variedad); el que
      "ya compró"; final en la parroquia. Falta: que lo juegues y calibrar tiempo y dificultad.
- [ ] **B3 · Retiro.** Ficha: [zonas/retiro.md](zonas/retiro.md). Hecho (18/12): nivel de sigilo con Duna
      (ruido, gente durmiendo, Tincho y otros con cono de vista, escondites, roncador, patos), la patadita,
      la tarde con "Rezar" y las constelaciones a la noche. Falta: que lo juegues, y de qué charlaron.
- [x] **B4 · La cena + "amigos"** (18/12, falta que la juegues): vestidor, la mesa de frente (miradas, bocado y
  pregunta, frases, el jazmín), el cambio de silla y el chat con el juego de ritmo. Ficha: `docs/zonas/cena.md`.
- [x] **B5 · El parque y el sueño** (18/12, falta que lo juegues): Parque Saavedra con las respuestas que se
  escapan, la noche, Cuenca llena de jazmines y el patio de Susana. Jesús pasa a la misión. Ficha: `docs/zonas/sueno.md`.
- [x] **B6 · Chaco** (21/12, falta que lo juegues): Chaco 1 (la cocina de la misión, la misa) y Chaco 2 (la
      colonia: mancha en dos rondas, escondidas con el cuarto de las mujeres, el final en el mástil con Tincho
      y Jesús). Ficha: `docs/zonas/chaco.md`.
- [x] **B7 · Puerto Madero** (21/12, falta que lo juegues): la caminatita espiando el ramo (barra de sospecha),
      la cena con los nervios de Oco (nubes que se vuelven luces en el árbol) y la pregunta en la costanera
      ("Sí" / "Ay callate, nono basta callate"), el abrazo y el señor del rosario. Ficha: `docs/zonas/puerto_madero.md`.
- [ ] **B8 · El presente** (la revelación)
- [ ] **B9 · El futuro** (construir los planes, fin de la carta, el cordón)
- [ ] **B10 · Prólogo + cuarto de Rena.** Hecho (18/12): el prólogo como tutorial (mirar el cuarto, el
      timbre, Duna con el regalo, el post-it, la voz de Oco, el olfato) y el hub: se entra a los recuerdos
      por los marcos que brillan en la pared de fotos (según la fecha), el buzón con una postal por día, la
      carta con los pedazos juntados, las velas (una por día; lo escrito no se guarda) y la ventana con el
      día del viaje. Antes del 13/01 está todo abierto, para probar. Falta: las postales y la carta (tuyas),
      el álbum de figuritas, y que lo juegues.
- [ ] **B11 · Zonas de margen, si hay con qué:** Jobs (6b: hecha el 21/12, con el pool, el bowling y las letras;
      falta que la juegues), Areco (8: hecha el 21/12, el taller del pintor: las baldosas, el mural, las obras,
      la carta del Papa, el dibujo de Jesús y el atril; las pinturas quedan en el cuarto), Tres Arroyos (9). Ninguna toca el
      hilo principal: se pueden sumar o sacar sin romper nada.

Con B10 hecho, **el juego entero se puede jugar en cajas grises.**

### Fase C · Los detalles de todas las zonas

Los pasos 5 a 8 de la receta, zona por zona, en orden de apertura. Lo que es común a todas va primero.

- [ ] **C1 · Arte base** (Fable): estilo de los escenarios (el pilar 6: "los lugares tienen que ser
      hermosos"), se aprueba uno de muestra antes de dibujar el resto; la interfaz con la paleta cálida.
- [ ] **C2 · Personajes con forma y animaciones:** Rena, Oco y Duna (caminar, correr, agarrar con la boca,
      ladrar, sentarse), y después los de cada zona.
- [ ] **C3 · Retratos base** (vos, con Nano Banana): Rena y Oco aprobados; las demás expresiones y los
      personajes nuevos, cuando una zona los necesite.
- [ ] **C4 · Zona por zona:** (ojo: el sueño en Cuenca tiene que ser **muy hermoso y muy detallado**, casi todo
  flores y jazmines, poca tierra; ver `docs/zonas/sueno.md`) escenarios y sprites, diálogos con tu voz y su pedazo de carta, música,
      sonidos, juice, figuritas escondidas y la pasada de control. Se sube a la web al terminar cada una.

### Fase D · Cierre

- [ ] **D1 · Las postales** (las ~30 cargadas y una por día).
- [ ] **D2 · Pasada de pulido general:** coherencia de arte entre zonas, sonidos que falten, textos.
- [ ] **D3 · Prueba con alguien que no juega** (sin explicarle nada; mirar dónde se traba).
- [ ] **D4 · Arreglos de esa prueba.**
- [ ] **D5 · Build final:** exportar como *release* (así el modo de prueba F1 no existe y manda la fecha
      real), con la fecha de vuelta cargada en el calendario.
- [ ] **D6 · Entrega:** pasar la página a **Restricted** con contraseña. **Instrucciones para Rena:** cómo
      entrar, siempre la misma compu y el mismo navegador, nada de modo incógnito.

---

## 4. La receta de cada zona

**Regla nueva (14/12):** cada zona tiene **una mecánica central que sea un "juguete"** (divertida de tocar
aunque no hubiera chistes). Lo primero que se prototipa de una zona es esa mecánica sola, en cajas grises;
si no es divertida en 5 minutos, se cambia antes de escribir diálogos. Las rifas actuales no la tienen:
hay que dársela en B2.


Toda zona pasa por estos pasos, en este orden. Una zona está **terminada** sólo con los 8 hechos.

| # | Paso | Quién | Listo cuando |
|---|---|---|---|
| 1 | **Contar el recuerdo:** qué pasó, quiénes estaban, detalles reales, chistes internos, fotos | Vos | Están los datos de "Pendientes" de esa zona |
| 2 | **Ficha de la zona:** una página con las salas, los personajes, el paso a paso, las reglas del minijuego, la lista de arte y un borrador de los diálogos | Yo | La aprobás |
| 3 | **Prototipo en cajas grises,** con los diálogos borrador en archivos | Yo | Se juega de principio a fin |
| 4 | **Probar si es divertido.** Lo jugás vos y me decís qué no causa gracia o qué aburre | Vos → yo ajusto | "Es divertido" |
| 5 | **Diálogos con tu voz + el pedazo de carta** de esa zona | Vos (yo propongo borradores) | Textos finales en `dialogos/` |
| 6 | **Arte:** escenarios y sprites (Fable), retratos de personajes nuevos (vos con Nano Banana) | Fable / vos | Aprobados |
| 7 | **Integrar:** arte, música, sonidos, juice, figuritas escondidas | Yo | Se ve y suena terminado |
| 8 | **Pasada de control** (la lista de abajo) y **subir** | Yo, después vos | Todo en verde y en la web |

**Pasada de control de cada zona:**
- No hay forma de perder ni de quedar trabada.
- "Que lo haga Oco" aparece en cada desafío.
- Siempre se ve qué hacer (objetivo arriba, olfato de Duna).
- Todo lo clickeable tiene una reacción.
- Si se cierra el juego a mitad, se retoma bien.
- El "¿qué?" se cuenta.
- La carta, la foto en la pared y el desbloqueo funcionan.

**Para no esperarnos:** mientras vos probás una zona y me pasás sus datos reales (pasos 1 y 4), yo avanzo
con la ficha y el prototipo de la siguiente (pasos 2 y 3). En la fase C, Fable dibuja una zona mientras yo
integro la anterior.

---

## 5. Lo que necesito de vos, en el orden en que lo voy a necesitar

1. Las decisiones que faltan de la sección 2.
2. Retratos base de Rena y tuyo aprobados.
3. **Cumple de Facu (la primera zona):** qué pasó, quiénes estaban, y si ahí se conocieron.
4. **Rifas:** facultad, carrera, lugares, gente real, el profe con muletilla, el del buffet.
5. **Retiro:** qué lo hizo especial, canciones.
6. **El sueño:** la abuela (cómo le decía a Rena, frases, fotos) y qué imagen de Jesús usar.
7. **Chaco y Puerto Madero:** detalles que quieras sumar.
8. **El futuro:** la lista de planes.
9. **La carta** (un pedazo por zona; conviene escribirla entera de una, para que tenga un hilo, y
    después cortarla). **Decidido el 18/12: la carta y las postales las escribís al final de todo.**
10. **Las postales** (~30 líneas cortas), también al final.
11. **Canciones** importantes para ustedes.

Si algo de esto no llega a tiempo para su zona, yo dejo un borrador marcado con `[BORRADOR]` y seguimos:
nunca se frena el trabajo esperando un texto.

---

## 6. Cómo trabajamos en cada sesión

1. **Arranque:** leo este plan y veo el primer ítem sin marcar. Si hay algo tuyo pendiente que lo traba,
   te lo pido y mientras tanto agarro el siguiente que no dependa de vos.
2. **Un ítem por vez.** Lo programo, lo pruebo yo mismo (capturas y el bot que recorre el juego) y te digo
   qué probar.
3. **Vos lo jugás** y me decís qué cambiar. Lo que cambie el diseño va a `diseno.md`.
4. **Cierre:** se marca `[x]`, se hace un commit y, si es contenido jugable, se sube a la web.
5. **Arte siempre en paralelo:** si hay arte pendiente, Fable lo dibuja en segundo plano mientras programo.

**Regla de oro (del diseño):** si en algún momento no llegamos, se cortan las zonas de margen (B11), nunca calidad
de las que quedan.
