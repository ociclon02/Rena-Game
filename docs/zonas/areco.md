# Zona: San Antonio de Areco (el taller del pintor)

> Ficha de zona. "El recuerdo" es lo que contó Oco (21/12); el resto es cómo lo convertimos en juego.
> 💡 = idea mía (Claude): es juego, no recuerdo.

## El recuerdo (lo que pasó de verdad)

- Fueron a San Antonio de Areco y entraron al **estudio de un pintor**, un señor muy católico.
- **Lo primero que les mostró fue un mural hecho por él** que contaba la historia de San Antonio de Areco:
  muy hermoso.
- Estaban adentro de su estudio: después les mostró **distintas pinturas y obras** que tenía.
- Tenía **una carta escrita por el Papa Francisco**, que fue muy hermosa.
- Le contaron que ellos eran católicos y **les dibujó a Jesús**.
- La foto (privada, `arte/referencias/areco/taller_pintor.jpg`): invierno. El taller: ladrillo a la vista
  con arcos, vigas de madera, paredes amarillas en partes, cuadros por todos lados, el mural en ocres y
  dorados con gauchos y caballos. El pintor: boina negra, barba blanca, bufanda mostaza, campera de cuero
  marrón. Rena: campera inflable oscura de cuello alto, anteojos de sol en la cabeza. Oco: campera inflable
  negra, buzo crema con capucha. (Oco: que la ropa sea igual no es lo importante.)
- No sabemos el nombre del pintor: en el juego es "El pintor".

## El nivel

La jugadora es la Rena de ese día (`rena_areco`); Oco con `oco_areco`. Duna no va.

1. **La calle** (sala `calle`): una callecita de Areco, empedrado y faroles, hasta la puerta del taller.
2. **El taller** (sala `taller`): el pintor los recibe.
   - **El mural** (minijuego `mural.gd`): está en boceto, a lápiz; Rena lo va pintando con un pincel grande y
     cada panel que toma color el pintor lo cuenta. Lo que cuenta cada panel es 💡 (no sabemos qué tenía el
     mural de verdad): el río y la estancia, la promesa a San Antonio de Padua y la capilla (1728; la
     parroquia, el 23 de octubre de 1730), el pueblo que crece y el Puente Viejo, los gauchos y la tradición.
   - **Las obras**: cuatro cuadros para mirar de cerca; el pintor comenta cada uno (💡).
   - **La carta del Papa Francisco**: enmarcada; se mira de cerca. No se inventa lo que decía.
   - **"Somos católicos"**: el pintor les dibuja a Jesús (se ve el dibujo aparecer de a trazos).
   - **"¿Y vos? ¿Te animás?"** 💡 (Oco pidió un juego de pintar): el minijuego `pintar.gd`, en el atril.
     El pintor le pide tres cosas (a Oco, a Duna y lo que ella quiera). Cada pintura **queda guardada** en
     `user://pinturas/` (`Estado`), y se ve en el atril del cuarto de Rena (click: la galería).
3. Cierre: la foto del taller en la pared y el pedazo de carta.

## ⏳ Pendiente

- El nombre del pintor (si Oco lo sabe).
- Qué mostraba de verdad el mural, si se acuerdan.
- El pedazo de carta (`dialogos/carta.txt`, sección `areco`): lo escribe Oco.
