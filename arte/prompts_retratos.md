# Prompts para los retratos de diálogo (Nano Banana)

Los retratos de diálogo se hacen como ilustraciones con Nano Banana. Los sprites del juego siguen en pixel art
(los hace Fable). Todos los retratos tienen que usar el **mismo bloque de estilo**, para que Rena, Oco, Duna y el resto
parezcan del mismo juego.

Cuando una imagen está aprobada, va a `arte/retratos/originales/<personaje>/<expresion>.jpg` y se prepara
para el juego como explica [retratos/LEEME.md](retratos/LEEME.md).

## Bloque de estilo (va igual en todos los personajes)

```
STYLE (keep identical for every character):
Cozy hand-painted 2D video game character portrait. Soft cel shading with a subtle painterly texture,
clean thin line art in warm dark brown (never pure black). Warm golden-hour lighting coming from the
upper left, soft warm shadows (browns, mauves, never cold grey). Tender, nostalgic, warm color palette
with yellows, creams and soft oranges. Semi-realistic proportions: NOT anime, NOT chibi, NOT big eyes,
NOT a caricature. Bust portrait from the chest up, head and shoulders centered, facing the viewer
straight on, eyes looking at the viewer. Square 1:1 image. Solid flat plain background in a single
color #F3E6CF, no gradient, no texture, no props, no text, no border, no drop shadow.
```

## Rena: retrato base (neutral)

Imágenes de referencia (de `arte/referencias/rena/`, mejor recortadas para que sólo se vea ella):
1. `juntos_abrazo_cocina_media_sonrisa.jpg`: cara, forma real y media sonrisa.
2. `juntos_sonrisa_nariz_fruncida.jpg`: la foto más de frente.
3. `rena_restaurante_1.jpg`: color del pelo y la cara con buena luz.
4. `juntos_puchero_anteojos_amarillos.jpg`: los anteojos amarillos.

```
Create a character portrait of the young woman with red hair in the reference photos. This is a
portrait for a video game I'm making as a gift for her, so the likeness matters more than anything:
she must be instantly recognizable as HER. Copy her exact facial features and proportions from the
photos: face shape, eyes, eyebrows, nose, lips, jaw and chin. Do not slim, reshape or swap her face
for a generic pretty face. The photos are close-up phone selfies with wide-angle distortion and are
taken from below or at an angle: correct that and show her face as it looks in real life, seen
straight on at eye level from about two meters away.

Her face: a narrow, oval face, longer than it is wide, with high defined cheekbones, a slim soft
jaw and a small delicate chin. A fairly long, straight, slender nose. Almond-shaped eyes, not round.
Thin, soft, straight eyebrows. Medium-thin lips. She is in her early twenties with smooth young
skin: no lines under the eyes, no smile lines.

Her features: long straight copper-ginger hair with a middle part, falling down past her shoulders and
framing her face (warm natural copper, not bright orange, not brown); fair skin with soft natural
freckles on her nose and cheeks; hazel-brown almond eyes; straight light-brown eyebrows; a small thin
gold nose ring; thick gold hoop earrings; thin layered gold necklaces, one with a tiny cross and one
with a small oval medal of the Virgin Mary. Round sunglasses with a bright YELLOW frame pushed up on
top of her head. She wears an oversized plain brown t-shirt.

Expression: calm and warm, a gentle closed-mouth half smile, the way she smiles in the first photo.
She should look beautiful, sweet and kind, like the girl someone is in love with.

[pegar acá el BLOQUE DE ESTILO]
```

## Rena: las otras expresiones (una por vez, con el retrato base aprobado como referencia)

```
Using the attached portrait as the reference, create the exact same character, same face, same
art style, same framing, same outfit and accessories, same lighting and the same flat #F3E6CF
background. Change ONLY her facial expression to: [EXPRESIÓN]. Keep everything else identical.
```

Expresiones (reemplazar `[EXPRESIÓN]`):
- **risa:** a big joyful laugh with teeth showing, her eyes squinting into happy crescents and her nose slightly scrunched (like photo `juntos_sonrisa_nariz_fruncida.jpg`)
- **sorpresa:** genuine surprise, eyebrows raised high, eyes wide open, mouth open in a small round "oh"
- **enojada:** a funny exaggerated pout, eyebrows frowning together, lower lip pushed out, playful fake anger, not truly angry (like photo `juntos_enojada_trompita.jpg`)
- **que:** confused "huh?" face, one eyebrow raised and the other lowered, mouth pulled to one side
- **emocionada:** moved to tears with tenderness, glossy watery eyes catching the light, a trembling soft smile, slightly pink nose; happy, not sad

## Rena: ajustes al primer intento (en la misma conversación de Gemini)

```
Very close, but make her look more like the photos: her face is a little narrower and more oval,
with higher, more defined cheekbones and a softer, slimmer jaw. Her nose is slightly longer and
straighter. Her eyes are a bit more almond-shaped and her eyebrows thinner and softer. She is in her
early twenties: smooth young skin, no lines under the eyes or around the mouth. Keep the hair,
accessories, outfit, framing, style and background exactly the same.
```

## Oco: retrato base

Referencias (de `arte/referencias/oco/`, recortadas para que se vea sólo él):
1. `juntos_abrazo_cocina_media_sonrisa.jpg`
2. `juntos_calle_sol.jpg`
3. `juntos_puchero_techo_madera.jpg`
4. **El retrato de Rena aprobado** (como referencia de ESTILO, para que los dos salgan del mismo juego).

```
Create a character portrait of the young man with dark hair in the reference photos (the last
image is NOT him: it is a portrait from the same video game, use it only as the reference for the
art style, line work, colors, lighting and framing, and match it exactly). Likeness matters most: he
must be instantly recognizable. Copy his exact face from the photos and correct the selfie
wide-angle distortion, seen straight on at eye level.

His features: short very dark brown hair, almost black, with a soft fringe falling across his
forehead to one side; a round, full, boyish face with soft cheeks and a soft jaw (not angular, not
chiseled); fair pale skin; brown eyes; only a very light shadow of stubble; early twenties, smooth
young skin, no wrinkles. A thin chain at his neck. He wears a plain light grey hoodie.

Expression: a big warm open smile, friendly and a little goofy.

[pegar acá el BLOQUE DE ESTILO]
```

## Puerto Madero: la cena (bustos para el minijuego "Los nervios de Oco")

Los dos sentados a la mesa de La Parolaccia, en primer plano. Los bustos en pixel art de Fable no se parecían
(Oco, 21/12): se hacen acá, igual que los retratos. **Cada uno por separado** (después los recorto y los pongo
sobre el fondo del restaurante). Guardar en `arte/retratos/originales/cena/<nombre>.jpg`:
`rena_sonrisa`, `rena_risa`, `rena_trompita`, `oco_tranquilo`, `oco_nervioso`, `oco_trompita`.

Referencias para Gemini (adjuntar en este orden):
1. La foto de la terraza, recortada para que se vea sólo esa persona: `arte/referencias/puerto_madero/parolaccia_sonrisa.jpg`
   (para `trompita`, `parolaccia_trompita.jpg`).
2. Su retrato de diálogo aprobado (`arte/retratos/rena/neutral.png` u `oco/neutral.png`): la cara y el ESTILO.

### Rena (primero `rena_sonrisa`; las otras, con esa aprobada como referencia)

```
Create a portrait of the young woman with copper-red hair in the first photo, in exactly the same
art style as the second image (a portrait from the same video game: same line work, colors, shading
and level of detail). Likeness matters most: she must be instantly recognizable as HER; copy her face
from both images and correct the selfie wide-angle distortion.

She is sitting at a restaurant table at night, seen from the chest up, her body and head turned and
tilted slightly toward the RIGHT side of the image (toward the person sitting next to her, who is not
in the picture). What she wears that night: an open burgundy suede jacket, a mustard-yellow V-neck
top, a short pearl necklace and a thin necklace with a small pendant; long straight copper hair
falling over her shoulders. No sunglasses. Warm restaurant light from the lower left (a candle on the
table) and soft golden light from above.

Expression: [EXPRESIÓN]

[pegar acá el BLOQUE DE ESTILO, cambiando "facing the viewer straight on" por "turned slightly toward
the right side of the image"]
```

### Oco (primero `oco_tranquilo`)

Igual que el de Rena, cambiando el primer párrafo por "the young man with dark hair in the first
photo", "toward the LEFT side of the image", y la ropa por:

```
What he wears that night: a cream-white button-up shirt, collar open, no jacket. Short very dark brown
hair with a soft fringe to one side.
```

### Expresiones (reemplazar `[EXPRESIÓN]`)

Para las que siguen a la primera, sumar arriba: "Using the attached portrait as the reference, create
the exact same character, same face, same art style, same framing, same outfit, same lighting and the
same flat background. Change ONLY the facial expression to:".

- **rena_sonrisa:** a big happy open smile with teeth, cheeks raised, like in the first photo.
- **rena_risa:** laughing out loud, eyes squeezed into happy crescents, nose slightly scrunched.
- **rena_trompita:** a playful duck-face pout for a selfie, lips pushed forward, eyes wide open, eyebrows raised.
- **oco_tranquilo:** a big relaxed open smile with teeth, like in the first photo.
- **oco_nervioso:** a stiff, nervous smile with lips pressed together, eyebrows raised and worried, a tiny bead of sweat on his temple; he is hiding something and trying to look normal.
- **oco_trompita:** a comic duck-face for a selfie, lips pushed forward and cheeks puffed, eyes wide open.
