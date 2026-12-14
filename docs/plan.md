# Rena Game: plan de trabajo

> Qué se hace y en qué orden. Sin fechas: se avanza de un ítem al siguiente.
> El diseño (qué es el juego) está en [diseno.md](diseno.md); este archivo es **cómo lo construimos**.
> Se marca `[x]` cuando un ítem cumple su "listo cuando".

---

## 1. La idea general

1. **Primero el motor, después el contenido.** Hoy las rifas tienen todo metido adentro de la zona (salas,
   click para caminar, Duna, HUD, frases escritas en el código). Antes de hacer más zonas, eso se separa en
   piezas comunes. Así cada zona nueva es casi sólo contenido: salas, diálogos y su minijuego.
2. **Una rebanada completa antes que muchas a medias.** El primer objetivo es tener el **Prólogo + el cuarto
   de Rena + la zona 1** terminados de verdad: con arte, sonido, guardado y **subidos a la página web**.
   Eso prueba el camino entero una vez. Si algo falla (el web, el guardado en el navegador, el arte), se
   descubre al principio y no a una semana de la entrega.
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
- [ ] **Jobs (6b):** ¿entra o no? No está en el calendario de apertura. Propuesta: va después de las zonas
      obligatorias, y si entra, se abre entre Chaco y Puerto Madero.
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
      (Restricted) se pone en la entrega (F6).

### Fase B · Arte base (en paralelo con la fase A, lo dibuja Fable)

- [ ] **B1 · Escenarios: estilo y tiles.** Primer escenario de muestra para fijar cómo se ven los lugares
      (es el pilar 6: "los lugares tienen que ser hermosos"). Se aprueba antes de dibujar el resto.
- [ ] **B2 · Sprites de Oco** (24×48), con su ropa de diario.
- [ ] **B3 · Interfaz:** caja de diálogo, botones, cursor, fuente, contador, con la paleta cálida.
- [ ] **B4 · Retratos base** (vos, con Nano Banana): Rena y Oco neutrales aprobados. Las demás expresiones
      se hacen cuando una zona las necesita.

### Fase C · La rebanada completa: Prólogo + cuarto de Rena + Cumple de Facu

Es lo que Rena abre el primer día, y es la prueba de que la receta funciona de punta a punta.

- [ ] **C1 · Prólogo** (tutorial: caminar, tocar cosas, Duna trae el regalo).
- [ ] **C2 · El cuarto de Rena (hub):** pared de fotos, puertas a las zonas según la fecha, buzón de
      postales, la carta, las velas, el álbum de figuritas. Al principio con lo mínimo (fotos, puertas,
      carta); lo demás se va prendiendo a medida que se usa.
- [ ] **C3 · Cumple de Facu, la primera zona.** Ficha: [zonas/cumple_facu.md](zonas/cumple_facu.md). Duna hace
      lío en el living para que Oco y Rena se crucen; en cada cruce, "Operación Conquista"; cierra con la foto
      del GM. Introduce la mecánica que se repite en todo el juego: **manejar a Duna para hacer lío con un
      propósito**. Hecho: prototipo del juguete en cajas grises (Duna empuja, ladra, agarra los anteojos,
      el sánguche, el control y a Oco de la manga; 3 cruces con diálogos borrador; cierre). Falta:
      que Oco lo juegue y diga si es divertido, las tarjetas de "Operación Conquista", la foto del GM.
- [ ] **C4 · Subirlo y jugarlo de punta a punta en la web.** A partir de acá, la página siempre tiene la
      última versión que funciona.

### Fase D · Las zonas, en orden de apertura

Cada una sigue la receta de la sección 4. Las rifas ya tienen prototipo, así que arrancan en el paso 4.

- [ ] **D1 · Zona 3, Las rifas** (pasar el prototipo a versión final: campus, contrarreloj blando,
      buffet, grupo de estudio, "el que ya compró", diálogos con tu voz)
- [ ] **D2 · Zona 4, Retiro** ("La noche de las linternas", capilla, primer "Rezar")
- [ ] **D3 · Zona 5, La cena + "amigos"**
- [ ] **D4 · Zona 5b, El sueño** (Jesús, la abuela, las dos Renas)
- [ ] **D5 · Zona 6, Chaco** ("La cocina de la misión", la misa, el mástil)
- [ ] **D6 · Zona 7, Puerto Madero**
- [ ] **D7 · Zona 10, El presente** (la revelación)
- [ ] **D8 · Zona 11, El futuro** (construir los planes, fin de la carta, el cordón)

Con D8 terminado, **el juego está completo** aunque falten las zonas de margen.

### Fase E · Las zonas de margen (si hay con qué)

- [ ] **E1 · Jobs (6b)** · **E2 · Areco (8)** · **E3 · Tres Arroyos (9)**

Ninguna toca el hilo principal: se pueden sumar o sacar sin romper nada. Si no llegan antes del viaje, quedan afuera.

### Fase F · Cierre

- [ ] **F1 · Las postales** (las ~30 cargadas y una por día).
- [ ] **F2 · Pasada de pulido general:** coherencia de arte entre zonas, sonidos que falten, textos.
- [ ] **F3 · Prueba con alguien que no juega** (sin explicarle nada; mirar dónde se traba).
- [ ] **F4 · Arreglos de esa prueba.**
- [ ] **F5 · Build final:** exportar como *release* (así el modo de prueba F1 no existe y manda la fecha
      real), con la fecha de vuelta cargada en el calendario.
- [ ] **F6 · Entrega:** pasar la página a **Restricted** con contraseña. **Instrucciones para Rena:** cómo entrar, siempre la misma compu y el mismo navegador, nada de
      modo incógnito.

---

## 4. La receta de cada zona

**Regla nueva (14/12):** cada zona tiene **una mecánica central que sea un "juguete"** (divertida de tocar
aunque no hubiera chistes). Lo primero que se prototipa de una zona es esa mecánica sola, en cajas grises;
si no es divertida en 5 minutos, se cambia antes de escribir diálogos. Las rifas actuales no la tienen:
hay que dársela cuando se pasen a versión final (D1).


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

**Para no esperarnos:** mientras una zona está en el paso 4 o 5 (te toca a vos), yo avanzo con los pasos 2
y 3 de la siguiente, y Fable dibuja la que está en el paso 6.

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
    después cortarla).
10. **Las postales** (~30 líneas cortas).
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

**Regla de oro (del diseño):** si en algún momento no llegamos, se cortan zonas de la fase E, nunca calidad
de las que quedan.
