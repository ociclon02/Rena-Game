#!/usr/bin/env python3
"""La cena (mesa y vestidor) y Parque Saavedra -- escenarios que NO son top-down.

Regenera todo con:  python3 arte/fuentes/escenario_cena_parque.py

Mismo estilo que el cuarto (arte/fuentes/escenario_cuarto.py, de donde salen la
paleta y las herramientas): contorno #4a2f2a, luz de arriba a la izquierda,
sombras planas y tibias, 2 o 3 tonos por color, sin antialiasing ni alfas medios.

LA MESA (scripts/zonas/cena/mesa.gd). Ojo: la vista BAJA 130 px al mirar el plato
(`BAJADA`), así que el mundo de la mesa mide 480x400 y no 480x270. Se ve de la
fila 0 a la 269 mirando a Oco, y de la 130 a la 399 mirando el plato.
  cena/mesa_pared.png   480x200 en (0, 0)    pared, ventana, lámpara, respaldo de la silla.
                                             Va ATRÁS del mozo y del de enfrente.
  cena/mesa_silla.png   480x200 en (0, 0)    sólo el respaldo de la silla: va ADELANTE del mozo.
  cena/mesa_mesa.png    480x214 en (0, 186)  mantel, platos vacíos, copas, cubiertos, vela,
                                             panera. Va ADELANTE del de enfrente.
  cena/mesa_fondo.png   480x400 en (0, 0)    las dos capas juntas (por si no se usan capas).
  cena/comida_*.png     la comida suelta (ver COMIDA más abajo).
EL VESTIDOR (vestidor.gd):
  cena/vestidor_fondo.png  480x270  el cuarto con el espejo vacío y la cama (sin Duna).
PARQUE SAAVEDRA (scripts/zonas/sueno/parque.gd):
  sueno/parque_fondo.png   480x270  cielo, árboles, pasto.
  sueno/parque_frente.png  capa de pastos de adelante (tapa el borde de los sentados).
  sueno/hoja_cae.png       hoja que cae: 4 cuadros de 7x7 por fila; fila 0 amarilla,
                           fila 1 ocre, fila 2 verde.
Los preview_*.png llevan encima, en cajitas, lo que hoy dibuja el código.
"""
import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))

# --- Paleta y herramientas básicas (las de la guía; propias de este archivo para no
# depender de escenario_cuarto.py, que se está rehaciendo) -----------------------------
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


TINTA = h("#4a2f2a")
OSC = h("#2e1f1f")
M1, M2, M3, M4 = h("#6b3e2e"), h("#9c5b3a"), h("#c98552"), h("#e8b07a")
A0, A1, A2, A3 = h("#d49a2e"), h("#f2c14e"), h("#f7d97e"), h("#fff1c1")
C1, C2, C3 = h("#fff8e8"), h("#f3e6cf"), h("#d8bd9c")
R1, R2, R3 = h("#a8434a"), h("#e07a7a"), h("#f4b6b0")
V1, V2, V3 = h("#3f6b4a"), h("#6f9a5a"), h("#a8c483")
NAR = h("#e8913a")
BARRO, BARRO2 = h("#c9773e"), h("#a85a30")
PARED, PARED_DIB, PARED_SOMBRA = h("#fae6ae"), h("#f5d68c"), h("#ecc77c")
PISO, PISO_B, PISO_JUNTA, PISO_LUZ = h("#dba56a"), h("#d49a5f"), h("#b97c4b"), h("#e8b77e")
SOL = h("#ffe78a")
SOMBRA = h("#6b3540")
VACIO = (0, 0, 0, 0)


def R(d, x0, y0, x1, y1, c):
    """Rectángulo relleno, coordenadas inclusivas."""
    d.rectangle([x0, y0, x1, y1], fill=c)


def P(d, puntos, c):
    for x, y in puntos:
        d.point((x, y), fill=c)


def contornear(img, color=TINTA):
    """Agrega 1 px de contorno por fuera de la silueta (vecinos en cruz)."""
    import numpy as _np
    a = _np.array(img)
    op = a[:, :, 3] > 0
    p = _np.pad(op, 1)
    vec = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[vec & ~op] = color
    return Image.fromarray(a, "RGBA")


def mezclar(c, hacia, k):
    return tuple(round(c[i] + (hacia[i] - c[i]) * k) for i in range(3)) + (c[3],)


def tenir(img, poligono, hacia, k):
    """Tiñe con un tono plano los píxeles (opacos) dentro del polígono."""
    mascara = Image.new("1", img.size, 0)
    ImageDraw.Draw(mascara).polygon(poligono, fill=1)
    m, px = mascara.load(), img.load()
    xs = [p[0] for p in poligono]
    ys = [p[1] for p in poligono]
    for y in range(max(0, min(ys)), min(img.size[1], max(ys) + 1)):
        for x in range(max(0, min(xs)), min(img.size[0], max(xs) + 1)):
            if m[x, y] and px[x, y][3]:
                px[x, y] = mezclar(px[x, y], hacia, k)


def pegar(dest, src, xy=(0, 0)):
    dest.alpha_composite(src, xy)


RAIZ = Path(__file__).resolve().parent.parent
CENA = RAIZ / "escenarios" / "cena"
SUENO = RAIZ / "escenarios" / "sueno"
ANCHO, ALTO = 480, 270
BLANCO = h("#ffffff")
N1, N2, N3 = h("#2f3557"), h("#4b4e7a"), h("#8a87b8")       # noche (violáceos)


def capa(w=ANCHO, alto=ALTO):
    return Image.new("RGBA", (w, alto), VACIO)


def E(d, cx, cy, rx, ry, c):
    """Elipse rellena por centro y radios."""
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=c)


def elipse_pts(cx, cy, rx, ry, n=48):
    return [(round(cx + math.cos(i * math.tau / n) * rx), round(cy + math.sin(i * math.tau / n) * ry))
            for i in range(n)]


def tenir_elipse(img, cx, cy, rx, ry, hacia, k):
    tenir(img, elipse_pts(cx, cy, rx, ry), hacia, k)


def linea(d, x0, y0, x1, y1, c):
    d.line([(x0, y0), (x1, y1)], fill=c, width=1)


# =================================================================================
# LA MESA
# =================================================================================
# --- Geometría sacada de mesa.gd --------------------------------------------------
MUNDO_ALTO = 400            # 270 + BAJADA
BAJADA = 130
BORDE_MESA = 196            # donde empieza el mantel
CABEZA = (240, 74)
RADIO_CABEZA = 26
CUERPO = (186, 102, 293, 201)       # el rectángulo del de enfrente
PLATO = (240, 340)                  # el plato propio: elipse de 84 x 35
PLATO_LEJOS = (240, 214)            # el de enfrente: elipse de 34 x 10
COPA_LEJOS = (170, 190, 179, 209)   # rectángulos del script
COPA_CERCA = (300, 262, 311, 287)
TENEDOR = (338, 310, 341, 365)
POS_JAZMIN = (378, 204)             # boca del florero; el florero baja 20 px
VENTANA_M = (18, 22, 127, 117)
CUADRO_M = (380, 30, 439, 73)
LAMPARA_X = 240
MESA_Y0 = 186                       # fila donde arranca la capa de la mesa (por la copa)

# --- Colores del restaurante (de noche, todo tibio) --------------------------------
PN, PN_RAYA, PN_LUZ, PN_LUZ2 = h("#d99f61"), h("#cf9356"), h("#ebbb76"), h("#f6d491")
MAD1, MAD2, MAD3, MAD4 = h("#5e3527"), h("#7d4630"), h("#9c5b3a"), h("#b87348")
MANTEL, MANTEL_L, MANTEL_S, MANTEL_D = h("#f3dfb8"), h("#fbeed2"), h("#eed6ab"), h("#e0bf8e")
VID1, VID2, VID3 = h("#b9b3d6"), h("#dcd6ea"), h("#f4f0f6")     # vidrio (lila tibio)
MET1, MET2, MET3 = h("#a8978a"), h("#d6c9ba"), h("#fbf4e6")     # cubiertos
PIZ1, PIZ2 = h("#4a3a36"), h("#5e4a44")


def _mesa_pared_v1():
    """Todo lo que va atrás del de enfrente: 480x200."""
    img = capa(ANCHO, 200)
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, 199, PN)
    # Empapelado a rayas finitas, de bodegón.
    for x in range(5, ANCHO, 12):
        R(d, x, 6, x, 129, PN_RAYA)
        if (x // 12) % 2:
            for y in range(12, 128, 12):
                P(d, [(x + 6, y - 1), (x + 5, y), (x + 7, y), (x + 6, y + 1)], PN_RAYA)
    # La luz de la lámpara: dos charcos planos sobre la pared.
    tenir_elipse(img, 240, 40, 190, 112, PN_LUZ, 0.8)
    tenir_elipse(img, 240, 36, 112, 74, PN_LUZ2, 0.8)
    # Moldura de arriba.
    R(d, 0, 0, ANCHO - 1, 2, MAD3)
    R(d, 0, 3, ANCHO - 1, 4, MAD2)
    R(d, 0, 5, ANCHO - 1, 5, TINTA)
    # Friso de madera oscura, con una repisa finita arriba.
    R(d, 0, 130, ANCHO - 1, 130, TINTA)
    R(d, 0, 131, ANCHO - 1, 132, MAD4)
    R(d, 0, 133, ANCHO - 1, 134, MAD3)
    R(d, 0, 135, ANCHO - 1, 135, TINTA)
    R(d, 0, 136, ANCHO - 1, 199, MAD2)
    for x0 in range(-12, ANCHO, 56):
        R(d, x0, 136, x0, 199, MAD1)                       # junta entre tableros
        R(d, x0 + 7, 143, x0 + 48, 199, MAD1)              # el rebaje del tablero
        R(d, x0 + 8, 144, x0 + 48, 199, MAD3)
        R(d, x0 + 8, 144, x0 + 48, 144, MAD1)
        R(d, x0 + 9, 145, x0 + 47, 199, MAD2)
        R(d, x0 + 9, 145, x0 + 10, 199, MAD3)              # canto que agarra luz
    _mesa_ventana(img)
    _mesa_pizarra(img)
    _mesa_cuadro(img)
    _mesa_repisa(img)
    _mesa_lampara(img)
    _mesa_silla(img)
    return img


def _mesa_ventana(img):
    x0, y0, x1, y1 = VENTANA_M
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y1, MAD3)
    R(d, x0, y0, x1, y0 + 1, MAD4)
    R(d, x0, y0, x0 + 1, y1, MAD4)
    R(d, x1 - 1, y0 + 2, x1, y1, MAD2)
    R(d, x0 + 2, y1 - 1, x1, y1, MAD2)
    gx0, gy0, gx1, gy1 = x0 + 6, y0 + 6, x1 - 6, y1 - 6
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, MAD1)
    # La noche: cielo en dos franjas y la vereda de enfrente.
    R(d, gx0, gy0, gx1, gy1, N1)
    R(d, gx0, gy0 + 34, gx1, gy1, h("#3a3e66"))
    for x in range(gx0, gx1 + 1):
        if (x // 3) % 2:
            d.point((x, gy0 + 34), fill=N1)
    P(d, [(gx0 + 9, gy0 + 7), (gx0 + 30, gy0 + 13), (gx0 + 61, gy0 + 5), (gx0 + 84, gy0 + 16),
          (gx0 + 47, gy0 + 22), (gx0 + 18, gy0 + 24)], h("#fff1c1"))
    P(d, [(gx0 + 73, gy0 + 9), (gx0 + 39, gy0 + 6)], N3)
    # La luna, chiquita.
    E(d, gx0 + 74, gy0 + 22, 5, 5, h("#fff1c1"))
    E(d, gx0 + 76, gy0 + 21, 4, 4, N1)
    # Casas de enfrente a contraluz, con ventanitas prendidas.
    techos = [(0, 22, 46), (23, 17, 38), (41, 26, 50), (68, 15, 40), (84, 14, 44)]
    for bx, bw, top in techos:
        R(d, gx0 + bx, gy0 + top, min(gx1, gx0 + bx + bw), gy1, N2)
        R(d, gx0 + bx, gy0 + top, min(gx1, gx0 + bx + bw), gy0 + top, h("#5d5f8c"))
    for vx, vy, col in ((5, 54, A1), (12, 54, A2), (5, 64, A2), (28, 46, A1), (33, 58, A2), (47, 58, A1),
                        (55, 58, A2), (47, 68, A2), (72, 48, A2), (78, 60, A1), (89, 52, A1), (89, 64, A2)):
        if gx0 + vx + 2 <= gx1:
            R(d, gx0 + vx, gy0 + vy, gx0 + vx + 2, gy0 + vy + 3, col)
    # Un farol de la calle, con su halo plano.
    fx = gx0 + 62
    E(d, fx, gy0 + 52, 6, 6, h("#6d6a9a"))
    E(d, fx, gy0 + 52, 3, 3, A2)
    E(d, fx, gy0 + 52, 1, 1, h("#fff8e8"))
    R(d, fx, gy0 + 56, fx, gy1, N1)
    R(d, gx0, gy1 - 3, gx1, gy1, N1)
    # Travesaños en cruz.
    mx, my = (x0 + x1) // 2, y0 + 40
    R(d, mx - 1, gy0, mx + 1, gy1, MAD3)
    R(d, mx - 1, gy0, mx - 1, gy1, MAD4)
    R(d, gx0, my - 1, gx1, my + 1, MAD3)
    R(d, gx0, my - 1, gx1, my - 1, MAD4)
    # La lámpara del salón reflejada en el vidrio, y dos brillos.
    P(d, [(gx1 - 12, gy0 + 9), (gx1 - 11, gy0 + 9), (gx1 - 12, gy0 + 10), (gx1 - 10, gy0 + 10),
          (gx1 - 11, gy0 + 10)], h("#f7d97e"))
    for k in range(7):
        d.point((gx0 + 3 + k, gy0 + 10 - k), fill=N3)
        d.point((gx0 + 7 + k, gy0 + 10 - k), fill=N3)
    # Alféizar.
    R(d, x0 - 3, y1 + 1, x1 + 3, y1 + 2, MAD4)
    R(d, x0 - 3, y1 + 3, x1 + 3, y1 + 5, MAD3)
    R(d, x0 - 2, y1 + 6, x1 + 2, y1 + 6, MAD2)
    pegar(img, contornear(c))
    # Cenefa y cortinitas bordó, recogidas a los costados.
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    R(d, x0 - 10, y0 - 9, x1 + 10, y0 - 8, MAD2)
    for x in range(x0 - 8, x1 + 9):
        largo = 9 + (2 if ((x - x0) // 5) % 2 else 0) + (1 if (x - x0) % 5 in (1, 2, 3) else 0)
        R(d, x, y0 - 7, x, y0 - 7 + largo, R1)
        if (x - x0) % 5 == 0:
            R(d, x, y0 - 7, x, y0 - 7 + largo, h("#8a333c"))
        if (x - x0) % 5 == 2:
            R(d, x, y0 - 6, x, y0 - 2, R2)
    for lado in (-1, 1):
        borde = x0 - 8 if lado < 0 else x1 + 8
        ata = y0 + 52
        for y in range(y0 + 2, y1 + 4):
            ancho = 16 - (y - y0) * 9 // (ata - y0) if y < ata else 7 + min(4, (y - ata) // 4)
            xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)
            R(d, xa, y, xb, y, R1)
            for k, col in ((1, R2), (4, h("#8a333c")), (8, R2), (11, h("#8a333c"))):
                if k < ancho:
                    d.point((xa + k if lado < 0 else xb - k, y), fill=col)
        xa, xb = (borde, borde + 7) if lado < 0 else (borde - 7, borde)
        R(d, xa, ata - 1, xb, ata, A1)
    pegar(img, contornear(c))


def _mesa_pizarra(img):
    """La pizarra del menú, entre la ventana y Oco (garabatos, sin texto legible)."""
    x0, y0, x1, y1 = 148, 38, 194, 96
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y1, MAD3)
    R(d, x0, y0, x1, y0, MAD4)
    R(d, x0, y0, x0, y1, MAD4)
    R(d, x1, y0 + 1, x1, y1, MAD2)
    R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, PIZ1)
    R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 3, OSC)
    R(d, x0 + 4, y0 + 20, x1 - 8, y0 + 40, PIZ2)             # tiza borroneada
    tiza, tiza2 = h("#f3e6cf"), h("#f7d97e")
    R(d, x0 + 12, y0 + 7, x0 + 33, y0 + 8, tiza2)            # el título
    R(d, x0 + 15, y0 + 11, x0 + 30, y0 + 11, tiza2)
    azar = random.Random(3)
    for y in range(y0 + 17, y1 - 8, 6):
        x = x0 + 7
        while x < x1 - 18:
            largo = azar.randrange(3, 8)
            R(d, x, y, min(x + largo, x1 - 18), y, tiza)
            x += largo + 2
        R(d, x1 - 12, y, x1 - 7, y, h("#f4b6b0"))             # los precios
    P(d, [(x0 + 8, y1 - 7), (x0 + 9, y1 - 8), (x0 + 10, y1 - 7), (x0 + 9, y1 - 6)], tiza2)
    R(d, x0 + 2, y1 + 1, x1 - 2, y1 + 2, MAD4)               # la bandejita de la tiza
    R(d, x0 + 20, y1, x0 + 24, y1, C1)
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    d.point(((x0 + x1) // 2, y0 - 2), fill=TINTA)


def _mesa_cuadro(img):
    """Un cuadro: flores amarillas en un jarrón (genérico)."""
    x0, y0, x1, y1 = CUADRO_M
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y1, A0)
    R(d, x0, y0, x1, y0 + 1, A2)
    R(d, x0, y0, x0 + 1, y1, A2)
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, A1)
    R(d, x0 + 4, y0 + 4, x1 - 4, y1 - 4, MAD2)
    R(d, x0 + 5, y0 + 5, x1 - 5, y1 - 5, h("#f3dcb0"))
    R(d, x0 + 5, y1 - 13, x1 - 5, y1 - 5, h("#d99a6a"))       # la mesita del bodegón
    R(d, x0 + 5, y1 - 13, x1 - 5, y1 - 13, h("#c07f52"))
    jx = (x0 + x1) // 2
    R(d, jx - 4, y1 - 19, jx + 4, y1 - 9, h("#8a87b8"))       # jarrón
    R(d, jx - 3, y1 - 21, jx + 3, y1 - 20, h("#8a87b8"))
    R(d, jx - 4, y1 - 19, jx - 3, y1 - 9, h("#b3b0d6"))
    R(d, jx + 3, y1 - 18, jx + 4, y1 - 9, N2)
    for fx, fy, r in ((jx - 9, y0 + 14, 4), (jx + 1, y0 + 10, 5), (jx + 10, y0 + 15, 4), (jx - 3, y0 + 18, 3),
                      (jx + 6, y0 + 20, 3)):
        E(d, fx + 1, fy + 1, r, r, V1)
    for fx, fy, r in ((jx - 9, y0 + 14, 4), (jx + 1, y0 + 10, 5), (jx + 10, y0 + 15, 4), (jx - 3, y0 + 18, 3),
                      (jx + 6, y0 + 20, 3)):
        E(d, fx, fy, r - 1, r - 1, A1)
        E(d, fx - 1, fy - 1, max(1, r - 3), max(1, r - 3), A2)
        d.point((fx, fy), fill=NAR)
    E(d, jx + 16, y1 - 11, 3, 2, A1)                          # un limón al lado
    d.point((jx + 15, y1 - 12), fill=A3)
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    # sombrita del cuadro sobre la pared, abajo a la derecha
    tenir(img, [(x0 + 3, y1 + 2), (x1 + 3, y1 + 2), (x1 + 3, y1 + 3), (x0 + 3, y1 + 3)], SOMBRA, 0.2)
    tenir(img, [(x1 + 2, y0 + 3), (x1 + 3, y0 + 3), (x1 + 3, y1 + 3), (x1 + 2, y1 + 3)], SOMBRA, 0.2)


def _mesa_repisa(img):
    """Cosas apoyadas en la repisa del friso (fila 130): botellas y un helecho."""
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    base = 129
    for bx, col, col2, alto in ((330, V1, V2, 30), (342, h("#6b3e2e"), h("#9c5b3a"), 26), (352, V1, V2, 22)):
        R(d, bx, base - alto + 9, bx + 7, base, col)
        R(d, bx + 1, base - alto + 6, bx + 6, base - alto + 8, col)
        R(d, bx + 2, base - alto, bx + 5, base - alto + 5, col)
        R(d, bx + 1, base - alto + 9, bx + 1, base, col2)
        R(d, bx + 2, base - alto, bx + 5, base - alto + 1, A1)        # cápsula
        R(d, bx + 1, base - 12, bx + 6, base - 5, C2)                 # etiqueta
        R(d, bx + 2, base - 10, bx + 5, base - 10, R1)
        R(d, bx + 2, base - 8, bx + 4, base - 8, M3)
    pegar(img, contornear(c))
    # Helecho en maceta, a la derecha.
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    mx = 452
    R(d, mx - 8, base - 11, mx + 8, base - 9, BARRO)
    R(d, mx - 6, base - 8, mx + 6, base, BARRO)
    R(d, mx + 3, base - 8, mx + 6, base, BARRO2)
    R(d, mx - 8, base - 11, mx + 8, base - 11, M4)
    azar = random.Random(11)
    for ang in (-150, -128, -108, -90, -70, -50, -30, -160, -20):
        a = math.radians(ang)
        largo = 20 + azar.randrange(0, 8)
        for t in range(largo):
            x = mx + math.cos(a) * t
            y = base - 12 + math.sin(a) * t + (t * t) / 46.0
            E(d, round(x), round(y), 2, 2, V1 if t % 3 == 0 else V2)
        for t in range(2, largo, 4):
            x = mx + math.cos(a) * t
            y = base - 12 + math.sin(a) * t + (t * t) / 46.0
            d.point((round(x) - 1, round(y) - 1), fill=V3)
    pegar(img, contornear(c))
    # Un salero olvidado y una pila de platitos del lado de la ventana.
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    for k in range(4):
        R(d, 150, base - 2 * k - 1, 170, base - 2 * k, C1 if k % 2 == 0 else C2)
    R(d, 152, base - 8, 168, base - 8, C1)
    pegar(img, contornear(c))


def _mesa_lampara(img):
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    x = LAMPARA_X
    R(d, x, 0, x, 5, MAD1)
    R(d, x - 3, 3, x + 3, 5, MAD2)
    for y in range(6, 19):                       # pantalla: campana amarilla
        m = 6 + (y - 6) * 17 // 12
        R(d, x - m, y, x + m, y, A1)
        R(d, x - m, y, x - m + max(2, m // 3), y, A2)
        R(d, x + m - max(2, m // 4), y, x + m, y, A0)
    R(d, x - 23, 18, x + 23, 18, A0)
    R(d, x - 5, 19, x + 5, 20, h("#fff8e8"))    # la bombita
    R(d, x - 3, 21, x + 3, 21, A3)
    pegar(img, contornear(c))


def _mesa_silla(img):
    """El respaldo de la silla del de enfrente: asoma a los costados del cuerpo."""
    c = capa(ANCHO, 200)
    d = ImageDraw.Draw(c)
    xa, xb = 176, 303
    for y in range(104, 116):                    # travesaño de arriba, apenas curvo
        hund = 2 if y < 107 else 0
        R(d, xa + hund, y, xb - hund, y, MAD3)
    R(d, xa + 3, 104, xb - 3, 105, MAD4)
    R(d, xa, 113, xb, 115, MAD2)
    for px in (xa, xb - 8):                      # los dos parantes
        R(d, px, 110, px + 8, 199, MAD3)
        R(d, px, 110, px + 1, 199, MAD4)
        R(d, px + 6, 116, px + 8, 199, MAD2)
    R(d, xa, 150, xb, 158, MAD3)                 # travesaño del medio (lo tapa el cuerpo)
    R(d, xa, 150, xb, 150, MAD4)
    R(d, xa, 158, xb, 158, MAD2)
    pegar(img, contornear(c))


def _x_persp(x_arriba, y, fuga=(240, -70)):
    """Una recta del mantel que arranca en (x_arriba, BORDE_MESA) y fuga hacia `fuga`."""
    return fuga[0] + (x_arriba - fuga[0]) * (y - fuga[1]) / (BORDE_MESA - fuga[1])


def _mesa_mantel_v1():
    """Lo que va adelante del de enfrente. Se pinta en coordenadas del mundo (480x400)."""
    img = capa(ANCHO, MUNDO_ALTO)
    d = ImageDraw.Draw(img)
    R(d, 0, BORDE_MESA, ANCHO - 1, MUNDO_ALTO - 1, MANTEL)
    # Cuadrillé tono sobre tono, en perspectiva (da profundidad sin ensuciar).
    filas = [BORDE_MESA]
    paso = 5.0
    while filas[-1] < MUNDO_ALTO:
        filas.append(filas[-1] + round(paso))
        paso *= 1.13
    for i in range(len(filas) - 1):
        ya, yb = filas[i], min(MUNDO_ALTO - 1, filas[i + 1] - 1)
        for y in range(ya, yb + 1):
            for k in range(-40, 41):
                if (k + i) % 2:
                    continue
                xa = round(_x_persp(240 + k * 18, y))
                xb = round(_x_persp(240 + (k + 1) * 18, y)) - 1
                if xb >= 0 and xa < ANCHO:
                    R(d, max(0, xa), y, min(ANCHO - 1, xb), y, MANTEL_S)
    # El charco de luz de la lámpara en el medio, y las puntas más apagadas.
    tenir_elipse(img, 236, 292, 200, 84, MANTEL_L, 0.6)
    tenir(img, [(0, 318), (58, 400), (0, 400)], SOMBRA, 0.1)
    tenir(img, [(479, 306), (410, 400), (479, 400)], SOMBRA, 0.1)
    # El borde de allá de la mesa: una guarda amarilla y el canto.
    R(d, 0, BORDE_MESA, ANCHO - 1, BORDE_MESA, TINTA)
    R(d, 0, BORDE_MESA + 1, ANCHO - 1, BORDE_MESA + 1, MANTEL_L)
    R(d, 0, BORDE_MESA + 3, ANCHO - 1, BORDE_MESA + 3, A1)
    for x in range(0, ANCHO, 4):
        d.point((x, BORDE_MESA + 4), fill=A1)

    return img


def _mesa_cosas(img):
    """Platos vacíos, vasos, cubiertos, servilleta, panera, velita y carpetita (mundo 480x400)."""
    d = ImageDraw.Draw(img)

    # --- Sombras apoyadas (abajo a la derecha de cada cosa)
    def sombra(cx, cy, rx, ry, k=0.2):
        tenir_elipse(img, cx, cy, rx, ry, SOMBRA, k)

    sombra(PLATO_LEJOS[0] + 4, PLATO_LEJOS[1] + 3, 35, 10)
    sombra(PLATO[0] + 7, PLATO[1] + 6, 86, 36)
    sombra(183, 211, 9, 3)
    sombra(315, 290, 11, 4)
    sombra(POS_JAZMIN[0] + 5, POS_JAZMIN[1] + 21, 13, 4)
    sombra(66, 229, 30, 6)
    sombra(128, 240, 10, 3)
    sombra(134, 345, 24, 26, 0.16)

    # --- El plato de enfrente (chico, lejos)
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    px, py = PLATO_LEJOS
    E(dc, px, py, 34, 10, C2)
    E(dc, px - 1, py - 1, 33, 9, C1)
    E(dc, px, py, 25, 6, C3)
    E(dc, px, py + 1, 24, 6, C1)
    pegar(img, contornear(c))

    # --- El plato propio (grande, cerca)
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    px, py = PLATO
    E(dc, px, py, 84, 35, C2)
    E(dc, px - 2, py - 2, 81, 33, C1)
    E(dc, px - 6, py - 5, 70, 26, BLANCO)
    E(dc, px, py, 68, 27, C3)                    # el escalón del plato
    E(dc, px + 1, py + 2, 67, 26, C2)
    E(dc, px - 1, py, 64, 24, C1)
    # un filete amarillo finito en el ala
    for a in range(0, 360, 2):
        r = math.radians(a)
        dc.point((round(px + math.cos(r) * 79), round(py + math.sin(r) * 32)), fill=A2)
    pegar(img, contornear(c))

    # --- Las copas (vasos de agua)
    def vaso(x0, y0, x1, y1):
        cv = capa(ANCHO, MUNDO_ALTO)
        dv = ImageDraw.Draw(cv)
        R(dv, x0, y0, x1, y1, VID2)
        R(dv, x0 + 1, y1, x1 - 1, y1 + 1, VID1)                 # el culo del vaso
        agua = y0 + (y1 - y0) * 2 // 5
        R(dv, x0 + 1, agua, x1 - 1, y1 - 1, VID1)
        R(dv, x0 + 1, agua, x1 - 1, agua, VID3)
        R(dv, x0 + 1, y0 + 1, x0 + 2, y1 - 2, VID3)             # brillo a la izquierda
        R(dv, x1 - 1, y0 + 2, x1 - 1, y1 - 2, h("#a29cc4"))
        R(dv, x0, y0, x1, y0, VID3)
        pegar(img, contornear(cv))

    vaso(168, 188, 181, 210)
    vaso(297, 258, 314, 290)

    # --- Tenedor y cuchillo, a la derecha del plato
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    tx = 337
    for k in (0, 3, 6):                          # tres dientes
        R(dc, tx + k, 304, tx + k, 322, MET2)
    R(dc, tx, 304, tx, 322, MET3)
    R(dc, tx, 321, tx + 6, 327, MET2)
    R(dc, tx, 321, tx + 1, 327, MET3)
    R(dc, tx + 1, 328, tx + 5, 331, MET2)
    R(dc, tx + 2, 332, tx + 4, 368, MET2)
    R(dc, tx + 2, 332, tx + 2, 368, MET3)
    R(dc, tx + 4, 336, tx + 4, 368, MET1)
    R(dc, tx + 1, 360, tx + 5, 368, MET2)
    R(dc, tx + 5, 361, tx + 5, 368, MET1)
    kx = 354                                     # cuchillo
    R(dc, kx, 304, kx + 4, 338, MET2)
    R(dc, kx, 304, kx + 1, 338, MET3)
    R(dc, kx + 5, 310, kx + 5, 336, MET2)
    R(dc, kx + 5, 310, kx + 5, 336, MET1)
    dc.point((kx, 304), fill=VACIO)
    R(dc, kx + 1, 339, kx + 4, 368, MET2)
    R(dc, kx + 1, 339, kx + 1, 368, MET3)
    R(dc, kx + 4, 341, kx + 4, 368, MET1)
    pegar(img, contornear(c))

    # --- Servilleta amarilla doblada, a la izquierda
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    dc.polygon([(108, 318), (150, 312), (156, 362), (114, 368)], fill=A2)
    dc.polygon([(108, 318), (150, 312), (114, 368)], fill=A3)          # el doblez, en diagonal
    linea(dc, 150, 312, 114, 368, A1)
    linea(dc, 151, 313, 156, 362, A1)
    linea(dc, 115, 368, 156, 362, A1)
    for k in range(4):                                                 # un bordadito en la punta
        dc.point((144 - k * 3, 354 + k), fill=C1)
    pegar(img, contornear(c))

    # --- La panera (mimbre y pancitos)
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    bx, by = 60, 218
    for pxn, pyn, r in ((bx - 13, by - 6, 8), (bx + 2, by - 9, 9), (bx + 15, by - 5, 8)):
        E(dc, pxn, pyn, r, r - 2, M3)
        E(dc, pxn - 1, pyn - 1, r - 1, r - 3, M4)
        E(dc, pxn - 3, pyn - 2, max(1, r - 5), max(1, r - 6), h("#f2c98f"))
        linea(dc, pxn - 2, pyn - 3, pxn + 2, pyn - 4, M3)
    E(dc, bx, by, 28, 8, M3)
    R(dc, bx - 28, by - 2, bx + 28, by, M3)
    dc.polygon([(bx - 28, by), (bx + 28, by), (bx + 23, by + 9), (bx - 23, by + 9)], fill=M3)
    for y in range(by - 1, by + 9, 2):
        for x in range(bx - 26 + (y % 4), bx + 26, 6):
            if c.getpixel((x, y))[3]:
                R(dc, x, y, min(x + 2, bx + 26), y, M4)
                dc.point((x + 3, y + 1), fill=M2) if c.getpixel((x + 3, y + 1))[3] else None
    R(dc, bx - 28, by - 2, bx + 28, by - 2, M4)
    R(dc, bx - 27, by - 1, bx + 27, by - 1, M2)
    # servilleta que asoma
    dc.polygon([(bx - 30, by - 2), (bx - 22, by - 9), (bx - 16, by - 2)], fill=C1)
    pegar(img, contornear(c))

    # --- Una velita en vasito
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    vx, vy = 122, 238
    R(dc, vx - 6, vy - 9, vx + 6, vy, h("#f0b070"))
    R(dc, vx - 5, vy - 6, vx + 5, vy - 1, h("#f7d97e"))
    R(dc, vx - 5, vy - 9, vx - 4, vy, h("#f9cfa0"))
    R(dc, vx + 5, vy - 8, vx + 6, vy, h("#d98a50"))
    R(dc, vx - 6, vy - 10, vx + 6, vy - 10, h("#fbe0b0"))
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    R(d, vx - 1, vy - 15, vx, vy - 11, NAR)                    # la llama (asoma del vasito)
    R(d, vx - 1, vy - 13, vx, vy - 11, A2)
    d.point((vx - 1, vy - 16), fill=NAR)
    d.point((vx - 1, vy - 11), fill=C1)
    tenir_elipse(img, vx + 1, vy + 3, 20, 6, SOL, 0.3)

    # --- La carpetita del florero (el florero y el jazmín los dibuja jazmin.gd)
    c = capa(ANCHO, MUNDO_ALTO)
    dc = ImageDraw.Draw(c)
    jx, jy = POS_JAZMIN[0], POS_JAZMIN[1] + 20
    E(dc, jx, jy, 14, 4, C1)
    for a in range(0, 360, 30):
        r = math.radians(a)
        dc.point((round(jx + math.cos(r) * 11), round(jy + math.sin(r) * 3)), fill=A2)
    pegar(img, contornear(c, h("#c9a46e")))


# --- La comida suelta ------------------------------------------------------------
def _sprite(w, alto, pintar, borde=TINTA):
    c = capa(w + 2, alto + 2)
    pintar(ImageDraw.Draw(c), c)
    return contornear(c, borde)


def comida():
    """Devuelve {nombre: imagen}. Todo con 1 px de aire para el contorno."""
    s = {}
    emp1, emp2, emp3 = h("#b9742f"), h("#d99a45"), h("#efc06a")     # empanado
    pa1, pa2, pa3 = h("#e0a030"), h("#f2c14e"), h("#fbe38e")        # papas
    le1, le2, le3 = V1, V2, V3
    to1, to2, to3 = R1, h("#d8504a"), R2

    # Plato de enfrente (lejos, aplastado): milanesa con papas, 56x16; centro en PLATO_LEJOS.
    def mila_lejos(d, c):
        E(d, 20, 8, 17, 5, emp2)
        E(d, 18, 7, 14, 3, emp3)
        P(d, [(12, 8), (20, 10), (27, 7), (24, 5), (9, 6)], emp1)
        R(d, 30, 10, 36, 11, emp1)
        R(d, 31, 5, 34, 6, pa3)                     # rodaja de limón
        d.point((36, 6), fill=A1)
    s["comida_milanesa_lejos"] = _sprite(40, 15, mila_lejos)

    # Una papa frita del plato de enfrente (el perro roba de a dos): 3x10.
    def papa_lejos(d, c):
        R(d, 1, 1, 3, 10, pa2)
        R(d, 1, 1, 1, 10, pa3)
        R(d, 3, 6, 3, 10, pa1)
    s["comida_papa_lejos"] = _sprite(3, 10, papa_lejos)

    # Ensalada lejos (lo que ve Oco en el plato de ella): 40x14.
    def ensalada_lejos(d, c):
        for x, y, r in ((9, 8, 6), (20, 6, 7), (31, 8, 6), (15, 10, 5), (26, 10, 5)):
            E(d, x, y, r, r - 2, le2)
            E(d, x - 1, y - 1, r - 2, max(1, r - 4), le3)
        P(d, [(8, 9), (19, 9), (30, 10), (24, 5)], le1)
        E(d, 14, 6, 2, 2, to2)
        E(d, 27, 7, 2, 2, to2)
        P(d, [(13, 5), (26, 6)], to3)
    s["comida_ensalada_lejos"] = _sprite(40, 15, ensalada_lejos)

    # Hoja de lechuga del plato propio: 3 variantes de 26x18 (un bocado cada una).
    for n in range(3):
        azar = random.Random(40 + n)

        def hoja(d, c, azar=azar, n=n):
            E(d, 13, 9, 11, 7, le2)
            for _ in range(9):                      # borde enrulado
                a = azar.random() * math.tau
                E(d, round(13 + math.cos(a) * 10), round(9 + math.sin(a) * 6), 3, 2, le2)
            E(d, 11, 7, 8, 4, le3)
            for _ in range(5):
                a = azar.random() * math.tau
                E(d, round(11 + math.cos(a) * 6), round(7 + math.sin(a) * 3), 2, 1, le3)
            linea(d, 5, 12, 21, 6 + n, le1)         # la nervadura
            linea(d, 12, 9, 10, 4, le1)
            linea(d, 16, 8, 18, 13, le1)
            P(d, [(7, 5), (9, 4), (15, 4)], h("#cfe0a6"))
        s[f"comida_lechuga_{n + 1}"] = _sprite(26, 18, hoja)

    # Rodaja de tomate: 11x9.
    def tomate(d, c):
        E(d, 6, 5, 5, 4, to2)
        E(d, 5, 4, 3, 2, to3)
        P(d, [(4, 4), (7, 5), (5, 6)], h("#fbe0a6"))
        P(d, [(9, 7), (8, 8), (10, 6)], to1)
        d.point((3, 3), fill=h("#f4b6b0"))
    s["comida_tomate"] = _sprite(11, 9, tomate)

    # Bocado de milanesa (desde la silla de Oco): 22x16.
    def mila(d, c):
        d.polygon([(2, 4), (9, 1), (20, 3), (22, 10), (17, 16), (6, 15), (1, 10)], fill=emp2)
        d.polygon([(3, 4), (9, 2), (18, 4), (17, 9), (7, 10), (3, 8)], fill=emp3)
        P(d, [(6, 6), (11, 5), (15, 7), (9, 12), (14, 13), (18, 11), (5, 11)], emp1)
        P(d, [(8, 4), (13, 4), (5, 7)], h("#fbe0a6"))
        linea(d, 6, 15, 17, 16, emp1)
        linea(d, 18, 15, 22, 10, emp1)
    s["comida_milanesa_bocado"] = _sprite(22, 16, mila)

    # Papa frita del plato propio: 5x16.
    def papa(d, c):
        R(d, 1, 1, 5, 16, pa2)
        R(d, 1, 1, 2, 16, pa3)
        R(d, 5, 3, 5, 16, pa1)
        R(d, 1, 15, 5, 16, pa1)
    s["comida_papa"] = _sprite(5, 16, papa)
    return s


# =================================================================================
# EL VESTIDOR
# =================================================================================
ESPEJO_MARCO = (56, 14, 215, 259)
ESPEJO_VIDRIO = (62, 20, 209, 253)
CENTRO_ESPEJO = (136, 150)
V_PISO = 200
V_CAMA = (380, 188, 479, 235)
V_DUNA = (406, 186, 427, 213)
V_UI = (262, 40, 462, 186)            # dónde cae el panel de botones (aprox.)
ESP1, ESP2, ESP3 = h("#fdf4dc"), h("#fffaf0"), h("#f6e7c4")


def _piso_tablas(img, y0, y1, semilla=5):
    d = ImageDraw.Draw(img)
    azar = random.Random(semilla)
    R(d, 0, y0, ANCHO - 1, y1, PISO)
    y, alto, fila = y0, 7, 0
    while y <= y1:
        corr = (fila * 37) % 80
        for x0 in range(corr - 80, ANCHO, 80):
            if azar.random() < 0.4:
                R(d, x0, y, x0 + 79, min(y1, y + alto - 1), PISO_B)
            for _ in range(3):
                vx, vy = x0 + azar.randrange(4, 70), y + azar.randrange(1, alto - 1)
                if vy <= y1:
                    R(d, vx, vy, vx + azar.randrange(4, 12), vy, PISO_LUZ if azar.random() < 0.6 else PISO_B)
            R(d, x0, y, x0, min(y1, y + alto - 1), PISO_JUNTA)
        if y + alto <= y1:
            R(d, 0, y + alto, ANCHO - 1, y + alto, PISO_JUNTA)
        y += alto + 1
        alto += 2                      # las tablas de adelante se ven más anchas
        fila += 1
    R(d, 0, y0, ANCHO - 1, y0, PISO_JUNTA)


def _vestidor_fondo_v1():
    img = capa()
    d = ImageDraw.Draw(img)
    # Pared: el mismo empapelado del cuarto.
    R(d, 0, 0, ANCHO - 1, V_PISO - 1, PARED)
    for fila, y in enumerate(range(10, 180, 12)):
        for x in range(8 if fila % 2 else 0, ANCHO, 16):
            P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], PARED_DIB)
    R(d, 0, 0, ANCHO - 1, 1, M4)
    R(d, 0, 2, ANCHO - 1, 2, M3)
    R(d, 0, 3, ANCHO - 1, 3, PARED_SOMBRA)
    # Zócalo de madera.
    R(d, 0, V_PISO - 11, ANCHO - 1, V_PISO - 11, PARED_SOMBRA)
    R(d, 0, V_PISO - 10, ANCHO - 1, V_PISO - 10, M4)
    R(d, 0, V_PISO - 9, ANCHO - 1, V_PISO - 2, M3)
    R(d, 0, V_PISO - 1, ANCHO - 1, V_PISO - 1, M2)
    _piso_tablas(img, V_PISO, ALTO - 1)
    # La luz del velador: charco plano en la pared y en el piso, a la izquierda.
    tenir_elipse(img, 26, 92, 62, 74, h("#fff3c4"), 0.6)
    tenir_elipse(img, 30, 236, 70, 22, PISO_LUZ, 0.6)
    _lucecitas(img)
    _v_alfombra(img)
    _v_lampara(img)
    _v_cama(img)
    _v_silla(img)
    _v_botas(img)
    _v_espejo(img)
    return img


def _lucecitas(img):
    """Guirnalda de lucecitas como la del cuarto, colgada bien arriba."""
    d = ImageDraw.Draw(img)
    ganchos = list(range(-30, ANCHO + 90, 90))
    for a, b in zip(ganchos, ganchos[1:]):
        medio = (a + b) / 2
        for x in range(a, b + 1):
            y = 6 + round(7 * (1 - ((x - medio) / 45.0) ** 2))
            if 0 <= x < ANCHO:
                d.point((x, y), fill=M1)
                if x % 15 == 7:
                    R(d, x, y + 1, x, y + 1, M1)
                    R(d, x - 1, y + 2, x + 1, y + 3, A1)
                    d.point((x, y + 4), fill=A1)
                    d.point((x - 1, y + 2), fill=A3)
        if 0 <= a < ANCHO:
            R(d, a - 1, 5, a + 1, 6, M1)


def _v_espejo(img):
    x0, y0, x1, y1 = ESPEJO_MARCO
    gx0, gy0, gx1, gy1 = ESPEJO_VIDRIO
    # sombra del espejo sobre la pared y el piso
    tenir(img, [(x1 + 1, y0 + 8), (x1 + 7, y0 + 12), (x1 + 7, V_PISO - 11), (x1 + 1, V_PISO - 11)], SOMBRA, 0.14)
    tenir_elipse(img, (x0 + x1) // 2 + 10, y1 + 3, 88, 6, SOMBRA, 0.22)
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y1, M3)
    for dx, dy in ((0, 0), (1, 0), (0, 1)):                        # esquinas redondeadas
        for ex, ey in ((x0 + dx, y0 + dy), (x1 - dx, y0 + dy), (x0 + dx, y1 - dy), (x1 - dx, y1 - dy)):
            d.point((ex, ey), fill=VACIO)
    R(d, x0 + 2, y0, x1 - 2, y0, M4)
    R(d, x0, y0 + 2, x0 + 1, y1 - 2, M4)
    R(d, x0 + 2, y0 + 1, x1 - 2, y0 + 1, M4)
    R(d, x1 - 1, y0 + 3, x1, y1 - 2, M2)
    R(d, x0 + 2, y1 - 1, x1 - 2, y1, M2)
    for y in range(y0 + 12, y1 - 6, 23):                           # veta
        R(d, x0 + 3, y, x0 + 3, y + 9, M2)
        R(d, x1 - 3, y + 6, x1 - 3, y + 14, M4)
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, M1)
    # El vidrio: el cuarto reflejado, más clarito (pared, zócalo y piso).
    R(d, gx0, gy0, gx1, gy1, ESP1)
    piso_r = 212
    R(d, gx0, piso_r - 8, gx1, piso_r - 1, mezclar(M3, BLANCO, 0.45))
    R(d, gx0, piso_r - 8, gx1, piso_r - 8, mezclar(M4, BLANCO, 0.5))
    R(d, gx0, piso_r, gx1, gy1, mezclar(PISO, BLANCO, 0.42))
    for k, y in enumerate(range(piso_r + 8, gy1, 10)):
        R(d, gx0, y, gx1, y, mezclar(PISO_JUNTA, BLANCO, 0.5))
        for x in range(gx0 + 12 + (k * 31) % 50, gx1, 58):
            R(d, x, y - 9 if k else piso_r, x, y, mezclar(PISO_JUNTA, BLANCO, 0.5))
    # florcitas del empapelado, apenas
    for fila, y in enumerate(range(34, piso_r - 12, 24)):
        for x in range(gx0 + (14 if fila % 2 else 4), gx1 - 2, 28):
            P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], ESP3)
    # lucecitas reflejadas arriba
    for x in range(gx0 + 6, gx1, 17):
        R(d, x, gy0 + 3 + (x % 3), x + 1, gy0 + 4 + (x % 3), h("#fbe38e"))
    # Brillos en diagonal, sólo en las esquinas (para no pisarle la cara).
    for k in range(0, 30):
        for ancho, corr in ((5, 0), (2, 9)):
            xa = gx0 + 2 + corr + (29 - k)
            ya = gy0 + 3 + k
            R(d, xa, ya, min(xa + ancho, gx1), ya, ESP2)
    for k in range(0, 22):
        xa = gx1 - 30 + (21 - k)
        ya = gy1 - 26 + k
        R(d, xa, ya, xa + 3, ya, ESP2)
    R(d, gx0, gy0, gx0 + 1, gy1, ESP3)                             # la sombra del marco en el vidrio
    R(d, gx0, gy0, gx1, gy0 + 1, ESP3)
    # patitas
    R(d, x0 + 6, y1 + 1, x0 + 14, y1 + 3, M2)
    R(d, x1 - 14, y1 + 1, x1 - 6, y1 + 3, M2)
    pegar(img, contornear(c))


def _v_lampara(img):
    """Lámpara de pie prendida, a la izquierda del espejo."""
    c = capa()
    d = ImageDraw.Draw(c)
    x = 28
    R(d, x - 1, 104, x, 250, M2)
    R(d, x - 1, 104, x - 1, 250, M3)
    E(d, x, 253, 10, 3, M2)
    R(d, x - 8, 251, x + 6, 251, M3)
    pegar(img, contornear(c))
    c = capa()
    d = ImageDraw.Draw(c)
    for y in range(72, 104):
        m = 9 + (y - 72) * 9 // 31
        R(d, x - m, y, x + m, y, A2)
        R(d, x - m, y, x - m + 3, y, A3)
        R(d, x + m - 4, y, x + m, y, A1)
    R(d, x - 18, 101, x + 18, 103, A1)
    R(d, x - 9, 72, x + 9, 73, A3)
    E(d, x - 2, 90, 6, 9, A3)                                      # el brillo de la bombita adentro
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    R(d, x + 12, 104, x + 12, 112, M2)                             # la cadenita
    d.point((x + 12, 113), fill=A1)


def _v_cama(img):
    """La cama de costado (la cabecera queda afuera, a la derecha). Arriba se sienta Duna."""
    x0 = V_CAMA[0] - 4
    c = capa()
    d = ImageDraw.Draw(c)
    tope, frente, abajo = 197, 216, 240
    q1, q2 = h("#e6b03e"), h("#bd8526")
    # acolchado amarillo: arriba (plano) y la caída (frente)
    d.polygon([(x0 + 6, tope), (ANCHO - 1, tope), (ANCHO - 1, frente), (x0, frente)], fill=A1)
    R(d, x0, frente, ANCHO - 1, abajo, A0)
    for k, x in enumerate(range(x0 + 12, ANCHO, 12)):
        linea(d, x + 4, tope, x, frente - 1, q1)
        R(d, x, frente, x, abajo, q2)
    for y in (tope + 6, tope + 13):
        R(d, x0 + 4, y, ANCHO - 1, y, q1)
    R(d, x0, frente + 12, ANCHO - 1, frente + 12, q2)
    # la luz, en diagonal sobre el acolchado
    for y in range(tope, frente):
        xa = x0 + 20 + (y - tope)
        for x in range(xa, xa + 16):
            if c.getpixel((x, y)) == A1:
                d.point((x, y), fill=A2)
    R(d, x0, frente - 1, ANCHO - 1, frente - 1, A2)
    R(d, x0 + 1, abajo - 1, ANCHO - 1, abajo, q2)                  # ruedo
    for x in range(x0 + 3, ANCHO, 4):
        d.point((x, abajo), fill=A0)
    # mantita rosa a los pies, que cae por el costado
    d.polygon([(x0 + 6, tope), (x0 + 18, tope), (x0 + 13, frente), (x0, frente)], fill=R3)
    R(d, x0, frente, x0 + 13, abajo - 6, R2)
    for k in range(2, 13, 3):
        linea(d, x0 + 6 + k, tope, x0 + k, frente - 1, R2)
        R(d, x0 + k, frente, x0 + k, abajo - 6, R1)
    R(d, x0, frente - 1, x0 + 13, frente - 1, C1)
    for x in range(x0, x0 + 14, 2):                                # flecos
        R(d, x, abajo - 5, x, abajo - 3, R2)
    # almohada, al fondo a la derecha
    E(d, 468, tope - 3, 18, 8, C2)
    E(d, 467, tope - 4, 16, 6, C1)
    R(d, 452, tope + 2, 479, tope + 4, A1)
    P(d, [(458, tope - 4), (465, tope - 6), (472, tope - 4)], A1)
    c = contornear(c)
    pegar(img, c)
    # patas y la sombra de abajo de la cama
    d = ImageDraw.Draw(img)
    tenir(img, [(x0 + 2, abajo + 2), (ANCHO - 1, abajo + 2), (ANCHO - 1, abajo + 10), (x0 + 12, abajo + 10)],
          SOMBRA, 0.3)
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 3, abajo + 2, x0 + 7, abajo + 8, M2)
    R(d, x0 + 3, abajo + 2, x0 + 4, abajo + 8, M3)
    pegar(img, contornear(c))


def _v_silla(img):
    """Una silla con la ropa que se probó y descartó (el "no sé qué ponerme")."""
    tenir_elipse(img, 244, 262, 22, 4, SOMBRA, 0.22)
    c = capa()
    d = ImageDraw.Draw(c)
    xa, xb = 226, 258
    R(d, xa, 196, xa + 3, 261, M3)               # patas y parantes
    R(d, xb - 3, 196, xb, 261, M3)
    R(d, xa, 196, xa, 261, M4)
    R(d, xb, 196, xb, 261, M2)
    R(d, xa + 4, 250, xb - 4, 251, M2)           # travesaño
    R(d, xa - 1, 228, xb + 1, 233, M3)           # asiento
    R(d, xa - 1, 228, xb + 1, 228, M4)
    R(d, xa - 1, 233, xb + 1, 233, M2)
    R(d, xa, 196, xb, 202, M3)                   # respaldo
    R(d, xa, 196, xb, 196, M4)
    pegar(img, contornear(c))
    # la ropa: un vestido rosa colgado del respaldo, algo lila doblado y una remera amarilla
    c = capa()
    d = ImageDraw.Draw(c)
    d.polygon([(xa + 2, 193), (xb - 6, 193), (xb - 3, 222), (xa + 4, 226), (xa, 210)], fill=R2)
    d.polygon([(xa + 2, 193), (xa + 10, 193), (xa + 9, 224), (xa + 4, 226), (xa, 210)], fill=R3)
    linea(d, xa + 16, 198, xa + 17, 222, R1)
    linea(d, xa + 23, 198, xa + 25, 221, R1)
    P(d, [(xa + 6, 203), (xa + 13, 209), (xa + 20, 204), (xa + 12, 217), (xa + 21, 214)], C1)
    pegar(img, contornear(c))
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, xa + 3, 222, xb - 1, 227, h("#8a87b8"))
    R(d, xa + 3, 222, xb - 1, 223, h("#b3b0d6"))
    R(d, xa + 8, 217, xb + 3, 221, A1)
    R(d, xa + 8, 217, xb + 3, 218, A2)
    R(d, xb, 221, xb + 3, 238, A1)               # una manga que cuelga
    R(d, xb + 3, 222, xb + 3, 238, A0)
    pegar(img, contornear(c))


def _v_alfombra(img):
    c = capa()
    d = ImageDraw.Draw(c)
    cx, cy = 318, 244
    E(d, cx, cy, 54, 13, A1)
    E(d, cx, cy, 50, 11, C1)
    E(d, cx, cy, 46, 9, h("#fbe9bd"))
    for a in range(0, 360, 20):
        r = math.radians(a)
        P(d, [(round(cx + math.cos(r) * 40), round(cy + math.sin(r) * 7))], R2 if (a // 20) % 2 else A1)
    c = contornear(c, h("#b08a4a"))
    pegar(img, c)


def _v_botas(img):
    """Las botas verde oliva de Rena, esperando al lado de la alfombra."""
    b1, b2, b3 = h("#4a5a2c"), h("#6f8440"), h("#a3b062")
    for x, y, ladeo in ((294, 240, 0), (308, 242, 1)):
        c = capa()
        d = ImageDraw.Draw(c)
        for k in range(17):                          # la caña
            dx = (ladeo * (16 - k)) // 6
            R(d, x + dx, y - k, x + dx + 6, y - k, b2)
            R(d, x + dx, y - k, x + dx + 1, y - k, b3)
            d.point((x + dx + 6, y - k), fill=b1)
        R(d, x, y - 4, x + 10, y, b2)                # el pie
        R(d, x + 7, y - 4, x + 10, y - 4, b3)
        R(d, x, y, x + 10, y, b1)
        R(d, x + ladeo * 2, y - 16, x + ladeo * 2 + 6, y - 16, b1)   # la boca de la bota
        pegar(img, contornear(c))


# =================================================================================
# PARQUE SAAVEDRA
# =================================================================================
P_PASTO = 152                      # donde empieza el pasto
SENTADA_RENA = (206, 214)          # posiciones de parque.gd
SENTADO_OCO = (270, 214)
P_JAZMIN = (410, 84)               # escala 1.4, sin florero: la flor queda en ~(410, 42)
# cielo de tarde que cae
CI1, CI2, CI3, CI4 = h("#f6e3a8"), h("#f9d3a0"), h("#f4bd9c"), h("#e9a79a")
NUBE1, NUBE2 = h("#fff1c1"), h("#e6a8a0")
LEJ1, LEJ2, LEJ3 = h("#9a9a6a"), h("#b4ae74"), h("#7f8660")   # arboleda lejana, a contraluz
# pasto: verde tibio + la luz dorada
PA1, PA2, PA3, PA4 = h("#4f7a48"), h("#7ba052"), h("#a9c06a"), h("#dcd27c")
# copas: la sombra tira a verde botella, la luz a dorado
CO0, CO1, CO2, CO3, CO4 = h("#27483a"), h("#345c42"), h("#4f7f4a"), h("#7ba052"), h("#b9bd62")
TR1, TR2, TR3, TR4 = h("#4f3229"), h("#6b4332"), h("#8f5c3e"), h("#b98a58")
SENDERO, SENDERO2 = h("#ecc890"), h("#d9ab72")


def _mata(img, manchas, tonos, azar, d_luz=None, borde=TINTA, detalle=True):
    """Follaje: manchas redondas (cx, cy, r) pintadas de atrás (arriba) hacia adelante.
    Cada una con su medialuna de luz arriba a la izquierda y de sombra abajo a la derecha."""
    c = capa(*img.size)
    for cx, cy, r in sorted(manchas, key=lambda m: m[1]):
        osc, med, luz = tonos(cx, cy) if callable(tonos) else tonos[:3]
        k = d_luz or max(2, r // 3)
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        m_sombra = ImageChops.subtract(m, ImageChops.offset(m, -k, -k))
        m_luz = ImageChops.subtract(m, ImageChops.offset(m, k, k))
        c.paste(med, (0, 0), m)
        c.paste(osc, (0, 0), m_sombra)
        c.paste(luz, (0, 0), m_luz)
    if detalle:
        px = c.load()
        w, alto = c.size
        for _ in range(len(manchas) * 9):         # hojitas sueltas: rompen las medialunas
            cx, cy, r = azar.choice(manchas)
            x = cx + azar.randrange(-r, r + 1)
            y = cy + azar.randrange(-r, r + 1)
            if not (1 <= x < w - 2 and 1 <= y < alto - 1) or not px[x, y][3]:
                continue
            osc, med, luz = tonos(cx, cy) if callable(tonos) else tonos[:3]
            actual = px[x, y]
            nuevo = luz if actual == med and azar.random() < 0.6 else (med if actual != med else osc)
            for dx, dy in ((0, 0), (1, 0), (0, -1)):
                if px[x + dx, y + dy][3]:
                    px[x + dx, y + dy] = nuevo
    if borde:
        c = contornear(c, borde)
    pegar(img, c)


def _copa(azar, centro, radio_x, radio_y, n, r_min, r_max):
    """Arma las manchas de una copa grande: racimos repartidos en un óvalo."""
    manchas = []
    for _ in range(n):
        a = azar.random() * math.tau
        k = azar.random() ** 0.6
        r = azar.randrange(r_min, r_max + 1)
        manchas.append((round(centro[0] + math.cos(a) * radio_x * k),
                        round(centro[1] + math.sin(a) * radio_y * k), r))
    return manchas


def _racimo(azar, centro, radio, n, r_min, r_max):
    return _copa(azar, centro, radio, radio * 0.7, n, r_min, r_max)


def _tonos_copa(centro, radio_x, radio_y):
    """Tres pisos de color: arriba a la izquierda dorado por el sol, abajo en sombra."""
    def tonos(cx, cy):
        t = (cy - centro[1]) / radio_y + 0.45 * (cx - centro[0]) / radio_x
        if t < -0.35:
            return CO2, CO3, CO4
        if t > 0.5:
            return CO0, CO1, CO2
        return CO1, CO2, CO3
    return tonos


def _tronco(img, base_x, base_y, alto, ancho, ramas, azar, inclinacion=0):
    """Tronco viejo: ancho abajo, con raíces, corteza a rayitas y ramas gruesas."""
    c = capa(*img.size)
    d = ImageDraw.Draw(c)
    tope = base_y - alto
    for y in range(tope, base_y + 1):
        t = (y - tope) / alto
        m = ancho / 2 * (0.72 + 0.28 * t) + (5 * max(0.0, t - 0.86) / 0.14 if t > 0.86 else 0)
        cx = base_x + inclinacion * (1 - t)
        xa, xb = round(cx - m), round(cx + m)
        R(d, xa, y, xb, y, TR2)
        R(d, xa, y, xa + max(2, round(m * 0.45)), y, TR3)       # el lado de la luz
        R(d, xb - max(2, round(m * 0.5)), y, xb, y, TR1)        # el lado de la sombra
    for bx, by, px_, py_, grosor in ramas:                       # ramas: de (bx,by) a (px_,py_)
        pasos = max(abs(px_ - bx), abs(py_ - by))
        for i in range(pasos + 1):
            t = i / pasos
            x = bx + (px_ - bx) * t
            y = by + (py_ - by) * t - math.sin(t * math.pi) * 5
            g = max(1.5, grosor * (1 - 0.6 * t))
            E(d, round(x), round(y), round(g), round(g), TR2)
        for i in range(pasos + 1):
            t = i / pasos
            x = bx + (px_ - bx) * t
            y = by + (py_ - by) * t - math.sin(t * math.pi) * 5
            g = max(1.5, grosor * (1 - 0.6 * t))
            d.point((round(x - g * 0.5), round(y - g * 0.6)), fill=TR3)
            d.point((round(x + g * 0.4), round(y + g * 0.7)), fill=TR1)
    # raíces
    for lado, largo in ((-1, 9), (1, 12)):
        for k in range(largo):
            x = base_x + lado * (ancho // 2 + 3 + k)
            R(d, x, base_y - max(0, 4 - k // 2), x, base_y + 1, TR2 if lado < 0 else TR1)
    # corteza
    px = c.load()
    for _ in range(alto * ancho // 14):
        x = base_x + azar.randrange(-ancho // 2, ancho // 2 + 1) + inclinacion // 2
        y = azar.randrange(tope + 2, base_y - 6)
        largo = azar.randrange(3, 9)
        actual = px[x, y] if 0 <= x < c.size[0] and 0 <= y < c.size[1] else VACIO
        if not actual[3]:
            continue
        col = TR4 if actual == TR3 else (TR1 if actual == TR2 else TR2)
        for k in range(largo):
            if 0 <= y + k < c.size[1] and px[x, y + k][3]:
                px[x, y + k] = col
    # un nudo
    E(d, base_x - 2 + inclinacion // 2, base_y - alto // 3, 3, 4, TR1)
    E(d, base_x - 2 + inclinacion // 2, base_y - alto // 3, 1, 2, OSC)
    pegar(img, contornear(c))


def _parque_fondo_v1():
    img = capa()
    d = ImageDraw.Draw(img)
    azar = random.Random(21)
    # --- Cielo: franjas planas con el borde dentado, de amarillo arriba a rosado abajo.
    R(d, 0, 0, ANCHO - 1, P_PASTO, CI1)
    for y0, col, paso in ((46, CI2, 5), (88, CI3, 4), (122, CI4, 3)):
        R(d, 0, y0, ANCHO - 1, P_PASTO, col)
        for x in range(ANCHO):
            if (x // paso) % 2:
                d.point((x, y0 - 1), fill=col)
            if (x // (paso * 2)) % 3 == 0:
                d.point((x, y0 - 3), fill=col)
    # El sol, bajo y a la izquierda (de ahí viene la luz).
    E(d, 58, 112, 30, 30, h("#fbe3a6"))
    E(d, 58, 112, 20, 20, h("#fff1c1"))
    E(d, 58, 112, 13, 13, h("#fffaf0"))
    # Nubes largas.
    for nx, ny, largo, col in ((150, 30, 70, NUBE1), (300, 18, 90, NUBE1), (380, 58, 60, NUBE1),
                               (200, 70, 80, NUBE2), (40, 62, 44, NUBE1), (330, 100, 100, NUBE2),
                               (120, 104, 50, NUBE2)):
        R(d, nx + 6, ny - 2, nx + largo - 14, ny - 2, col)
        R(d, nx + 2, ny - 1, nx + largo - 5, ny - 1, col)
        R(d, nx, ny, nx + largo, ny, col)
        R(d, nx + 5, ny + 1, nx + largo - 3, ny + 1, col)
        R(d, nx + 16, ny + 2, nx + largo - 20, ny + 2, col)
        if col == NUBE1:
            R(d, nx + 8, ny + 2, nx + largo - 9, ny + 2, CI3)

    # --- La arboleda del fondo, a contraluz (sin contorno: está lejos).
    lejos = [(x, 132 + azar.randrange(-8, 6), azar.randrange(12, 22)) for x in range(-10, ANCHO + 20, 17)]
    _mata(img, lejos, (LEJ3, LEJ1, LEJ2), azar, d_luz=3, borde=None, detalle=False)
    R(d, 0, 140, ANCHO - 1, P_PASTO, LEJ1)
    for x in range(8, ANCHO, 23):                                # tronquitos lejanos
        R(d, x, 138, x + 1, 150, LEJ3)
    # un farol y un banco vacío, lejos
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 338, 120, 339, 152, TR2)
    R(dc, 335, 116, 342, 119, TR2)
    R(dc, 336, 117, 341, 118, h("#fff1c1"))
    R(dc, 352, 146, 378, 147, TR3)
    R(dc, 352, 141, 378, 142, TR3)
    R(dc, 353, 143, 354, 152, TR2)
    R(dc, 376, 143, 377, 152, TR2)
    pegar(img, contornear(c, TR1))

    # --- Pasto.
    R(d, 0, P_PASTO, ANCHO - 1, ALTO - 1, PA2)
    R(d, 0, P_PASTO, ANCHO - 1, P_PASTO + 5, PA3)                # allá lejos le da el sol
    # sendero de polvo de ladrillo/tierra que cruza atrás
    d.polygon([(0, 160), (170, 155), (330, 156), (479, 162), (479, 168), (330, 161), (170, 160), (0, 167)],
              fill=SENDERO)
    linea(d, 0, 167, 170, 160, SENDERO2)
    linea(d, 170, 160, 330, 161, SENDERO2)
    linea(d, 330, 161, 479, 168, SENDERO2)
    # manchones de sol largos (la luz entra rasante desde la izquierda)
    for cx, cy, rx, ry in ((60, 186, 70, 7), (330, 180, 80, 6), (432, 204, 60, 8), (36, 232, 50, 9),
                           (250, 250, 90, 9), (300, 200, 30, 4)):
        tenir_elipse(img, cx, cy, rx, ry, PA4, 0.45)
    # la sombra larga de los árboles, hacia la derecha
    tenir(img, [(96, 200), (200, 196), (400, 222), (420, 244), (230, 236), (110, 214)], CO1, 0.3)
    tenir(img, [(408, 196), (479, 200), (479, 226), (424, 204)], CO1, 0.3)
    tenir_elipse(img, 246, 218, 62, 7, CO1, 0.25)                # donde están sentados
    # matitas de pasto: rayitas verticales claras y oscuras
    px = img.load()
    for _ in range(1500):
        x = azar.randrange(0, ANCHO)
        y = azar.randrange(P_PASTO + 8, ALTO - 1)
        if px[x, y] in (SENDERO, SENDERO2):
            continue
        lejos_k = (y - P_PASTO) / (ALTO - P_PASTO)
        alto_m = 1 + round(lejos_k * 3)
        col = mezclar(px[x, y], PA1, 0.55) if azar.random() < 0.55 else mezclar(px[x, y], PA4, 0.5)
        for k in range(alto_m):
            if y - k > P_PASTO + 6:
                px[x, y - k] = col
        if alto_m > 2 and x + 1 < ANCHO:
            px[x + 1, y - alto_m + 1] = col
    # florcitas (tréboles blancos y dientes de león) y hojas caídas
    for _ in range(46):
        x, y = azar.randrange(4, ANCHO - 4), azar.randrange(P_PASTO + 22, ALTO - 4)
        if azar.random() < 0.5:
            P(d, [(x, y - 1), (x - 1, y), (x + 1, y)], C1)
            d.point((x, y), fill=A1)
        else:
            P(d, [(x, y), (x + 1, y)], A2)
            d.point((x, y - 1), fill=A1)
    for _ in range(70):
        x, y = azar.randrange(4, ANCHO - 6), azar.randrange(P_PASTO + 16, ALTO - 3)
        col = azar.choice((h("#e8b04a"), h("#d98a3e"), h("#f2c14e"), h("#c9773e")))
        P(d, [(x, y), (x + 1, y), (x + 2, y), (x + 1, y - 1)], col)
        d.point((x + 2, y + 1), fill=mezclar(col, SOMBRA, 0.4))

    # --- Árbol de atrás a la derecha (viejo, más lejos).
    _tronco(img, 430, 200, 110, 22, [(428, 100, 392, 60, 5), (434, 96, 468, 58, 5)], azar, inclinacion=-4)
    manchas = _copa(azar, (428, 40), 76, 46, 80, 7, 13)
    manchas += _racimo(azar, (386, 78), 16, 9, 6, 10) + _racimo(azar, (466, 76), 16, 9, 6, 10)
    _mata(img, manchas, _tonos_copa((428, 44), 76, 50), azar)
    # --- El árbol grande de la izquierda: su copa cubre a los dos.
    _tronco(img, 112, 214, 150, 34,
            [(104, 92, 46, 40, 8), (120, 84, 200, 44, 8), (124, 110, 250, 86, 6), (100, 120, 30, 104, 5)],
            azar, inclinacion=6)
    manchas = _copa(azar, (132, 24), 168, 50, 170, 8, 15)
    manchas += _racimo(azar, (248, 78), 26, 16, 7, 12) + _racimo(azar, (28, 98), 22, 12, 7, 12)
    manchas += _racimo(azar, (196, 70), 22, 10, 7, 11) + _racimo(azar, (296, 40), 18, 8, 7, 11)
    _mata(img, manchas, _tonos_copa((132, 34), 168, 62), azar)
    return img


def _parque_frente_v1():
    """Pastos altos de adelante: tapan apenas la base de los sentados y cierran el cuadro."""
    img = capa()
    d = ImageDraw.Draw(img)
    azar = random.Random(8)
    for x in range(0, ANCHO):
        alto = 4 + round(2.5 * math.sin(x / 9.0) + 2 * math.sin(x / 3.7)) + azar.randrange(0, 3)
        if 150 < x < 330:
            alto -= 2
        R(d, x, ALTO - max(1, alto), x, ALTO - 1, PA1)
    for _ in range(130):
        x = azar.randrange(0, ANCHO)
        if 170 < x < 310 and azar.random() < 0.6:
            continue
        alto = azar.randrange(7, 17)
        inclina = azar.choice((-1, 0, 0, 1))
        col = azar.choice((PA1, PA1, h("#3f6b4a"), PA2))
        for k in range(alto):
            xx = x + (inclina * k) // 5
            if 0 <= xx < ANCHO:
                d.point((xx, ALTO - 1 - k), fill=col)
                if k < alto - 3 and xx + 1 < ANCHO:
                    d.point((xx + 1, ALTO - 1 - k), fill=col)
    # pastitos justo delante de donde se sientan (fila 216): unas pocas matas bajas
    for cx in (188, 200, 222, 240, 256, 284, 300):
        for k, alto in ((-2, 3), (-1, 5), (0, 4), (1, 6), (2, 3)):
            R(d, cx + k, 219 - alto, cx + k, 219, PA1 if k % 2 else PA2)
    # dos florcitas amarillas adelante
    for x, y in ((40, 252), (428, 256), (96, 260)):
        P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], A2)
        d.point((x, y), fill=NAR)
        R(d, x, y + 2, x, y + 8, PA1)
    return img


def hoja_cae():
    """Hoja que cae girando: 4 cuadros de 7x7; filas: amarilla, ocre, verde."""
    cuadros = [
        ["..##...", ".###...", ".####..", "..###o.", "...##o.", "....o..", "......."],
        [".......", "..###..", ".#####.", "..ooo..", ".......", ".......", "......."],
        ["...##..", "...###.", "..####.", ".o###..", ".o##...", "..o....", "......."],
        [".......", "...o...", "..#o...", "..#o...", "..#o...", "...o...", "......."],
    ]
    colores = [(h("#f2c14e"), h("#d49a2e")), (h("#d98a3e"), h("#a85a30")), (h("#a9c06a"), h("#6f9a5a"))]
    img = capa(28, 21)
    px = img.load()
    for f, (claro, oscuro) in enumerate(colores):
        for i, cuadro in enumerate(cuadros):
            for y, fila in enumerate(cuadro):
                for x, ch in enumerate(fila):
                    if ch != ".":
                        px[i * 7 + x, f * 7 + y] = claro if ch == "#" else oscuro
    return img


# =================================================================================
# VERSIÓN 2 (19/12): mucho más detalle. Herramientas compartidas con Cuenca
# (arte/fuentes/escenario_cuenca.py): manchones de hojas con grano, sellos, ruido.
# Cada lugar tiene su paleta: la cena es vino + ámbar + azul noche; el parque es
# oro viejo + verde botella + sombras violetas; el vestidor es miel + rosa + lila.
# =================================================================================
import numpy as np  # noqa: E402
import escenario_cuenca as Q  # noqa: E402

tn = Q.tn


def lienzo(img):
    return Image.new("RGBA", img.size, VACIO)


def rc(img, x0, y0, x1, y1, c):
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=c)


def pt(img, x, y, c):
    Q.P(img, x, y, c)


def fijar(img, lay, borde=Q.CONT):
    """Pega una capa con su contorno de 1 px (o sin contorno si borde es None)."""
    img.alpha_composite(Q.contornear(lay, borde) if borde else lay)


def _campo(img, sem=0):
    yy, xx = np.mgrid[0:img.height, 0:img.width]
    hh = (((xx * 73856093) ^ (yy * 19349663) ^ (sem * 83492791)) & 255) / 255.0
    return yy, xx, hh


def tinte(img, mask, hacia, t):
    """Lleva hacia un color (tono plano) los píxeles opacos de la máscara."""
    a = np.array(img)
    m = mask & (a[:, :, 3] > 0)
    f = a[:, :, :3].astype(float)
    f[m] += (np.array(hacia[:3], float) - f[m]) * t
    a[:, :, :3] = np.round(f).astype(np.uint8)
    img.paste(Image.fromarray(a, "RGBA"))


def halo(img, cx, cy, rx, ry, hacia, t, pasos=3, sem=0, grano=0.08, zona=None, hueco=0.75):
    """Resplandor en escalones (anillos planos con el borde apenas granulado)."""
    yy, xx, hh = _campo(img, sem)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) + (hh - 0.5) * grano
    for i in range(pasos):
        m = d < 1 - i / pasos * hueco
        if zona is not None:
            m &= zona
        tinte(img, m, hacia, t)


def sombra_e(img, cx, cy, rx, ry, t=0.22, hacia=(80, 34, 52)):
    yy, xx, hh = _campo(img)
    tinte(img, ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1, hacia, t)


def bloque(img, x0, y0, x1, y1, ton):
    """Rectángulo con canto de luz arriba/izquierda y de sombra abajo/derecha. ton = (sombra, base, luz)."""
    rc(img, x0, y0, x1, y1, ton[1])
    rc(img, x0, y0, x1, y0, ton[2])
    rc(img, x0, y0, x0, y1, ton[2])
    rc(img, x0 + 1, y1, x1, y1, ton[0])
    rc(img, x1, y0 + 1, x1, y1, ton[0])


def degrade_v(img, x0, y0, x1, y1, cols):
    """Franjas planas de arriba a abajo, con una fila en damero entre franja y franja."""
    n = len(cols)
    alto = (y1 - y0 + 1) / n
    for y in range(y0, y1 + 1):
        k = min(n - 1, int((y - y0) / alto))
        borde = k + 1 < n and int((y + 1 - y0) / alto) > k
        borde2 = k + 1 < n and int((y + 2 - y0) / alto) > k and not borde
        for x in range(x0, x1 + 1):
            if borde and (x + y) % 2 == 0:
                pt(img, x, y, cols[k + 1])
            elif borde2 and (x + y) % 4 == 0:
                pt(img, x, y, cols[k + 1])
            else:
                pt(img, x, y, cols[k])


def marco(img, x0, y0, x1, y1, ton, pintor, grosor=2):
    """Un cuadro: marco de `grosor` px y adentro lo que pinte `pintor(capa, ix0, iy0, ix1, iy1)`."""
    lay = lienzo(img)
    bloque(lay, x0, y0, x1, y1, ton)
    g = grosor
    rc(lay, x0 + g, y0 + g, x1 - g, y1 - g, ton[0])
    tmp = lienzo(img)                                   # se pinta aparte y se recorta al interior
    pintor(tmp, x0 + g + 1, y0 + g + 1, x1 - g - 1, y1 - g - 1)
    caja_i = (x0 + g + 1, y0 + g + 1, x1 - g, y1 - g)
    lay.alpha_composite(tmp.crop(caja_i), caja_i[:2])
    # sombrita sobre la pared, abajo a la derecha
    yy, xx, _ = _campo(img)
    tinte(img, ((xx >= x0 + 2) & (xx <= x1 + 2) & (yy >= y0 + 2) & (yy <= y1 + 2)), (60, 24, 40), 0.25)
    fijar(img, lay)


def botella(lay, x, yb, alto, ton, ancho=6, etiqueta=True, vela=False):
    """Botella parada. (x, yb) = esquina de abajo a la izquierda. ton = (sombra, base, luz)."""
    cuerpo = int(alto * 0.58)
    rc(lay, x, yb - cuerpo, x + ancho - 1, yb, ton[1])
    rc(lay, x + 1, yb - cuerpo - 2, x + ancho - 2, yb - cuerpo - 1, ton[1])
    cx = x + ancho // 2 - 1
    rc(lay, cx, yb - alto, cx + 1, yb - cuerpo - 3, ton[1])
    rc(lay, x + 1, yb - cuerpo + 1, x + 1, yb - 1, ton[2])
    rc(lay, x + ancho - 1, yb - cuerpo + 1, x + ancho - 1, yb, ton[0])
    pt(lay, cx, yb - alto + 1, ton[2])
    if etiqueta:
        rc(lay, x + 1, yb - int(cuerpo * 0.7), x + ancho - 2, yb - int(cuerpo * 0.25), Q.BLAN[1])
        rc(lay, x + 2, yb - int(cuerpo * 0.5), x + ancho - 3, yb - int(cuerpo * 0.5), Q.ROJO[1])
    if vela:
        rc(lay, cx, yb - alto - 5, cx + 1, yb - alto, Q.BLAN[2])
        pt(lay, cx - 1, yb - alto + 2, Q.BLAN[2])
        pt(lay, cx + 2, yb - alto + 4, Q.BLAN[2])
        pt(lay, cx - 1, yb - alto + 3, Q.BLAN[1])
    else:
        rc(lay, cx, yb - alto, cx + 1, yb - alto, Q.AMAR[1])


def llama(img, x, y):
    """Llamita de vela con la punta en (x, y - 3)."""
    for dx, dy, c in ((0, 0, Q.BLAN[2]), (0, -1, Q.AMAR[2]), (0, -2, Q.AMAR[1]), (0, -3, Q.NARA[1]),
                      (1, -1, Q.AMAR[1]), (1, 0, Q.AMAR[2])):
        pt(img, x + dx, y + dy, c)


def colgante(img, x, y0, y_maceta, R, largo=(14, 34), ton=None, n=6):
    """Planta colgante (potus) en macramé: cuelga de y0, la maceta queda en y_maceta."""
    ton = ton or Q.VERDE_J
    for dx in (-5, 0, 5):                                   # hilos del macramé
        for y in range(y0, y_maceta - 3):
            t = (y - y0) / max(1, y_maceta - 3 - y0)
            pt(img, round(x + dx * t), y, Q.PIEDRA[0])
    lay = lienzo(img)
    for j in range(7):
        m = 5 - (1 if j > 4 else 0)
        for i in range(-m, m + 1):
            pt(lay, x + i, y_maceta + j, Q.TERRA[2] if i < -m + 2 else (Q.TERRA[0] if i > m - 2 else Q.TERRA[1]))
    fijar(img, lay)
    for k in range(n):                                      # guías que caen, con hojitas
        gx = x + R.uniform(-7, 7)
        fase, amp = R.uniform(0, 6), R.uniform(0.8, 2.2)
        lg = R.randint(*largo)
        for i in range(lg):
            px_, py_ = round(gx + math.sin(i / 4.0 + fase) * amp), y_maceta + 2 + i
            pt(img, px_, py_, ton[0])
            if i % 3 == 0:
                lado = 1 if (i // 3 + k) % 2 else -1
                c2 = ton[2] if (i // 3) % 3 else ton[3]
                pt(img, px_ + lado, py_, c2)
                pt(img, px_ + 2 * lado, py_, c2)
                pt(img, px_ + lado, py_ + 1, ton[1])
                pt(img, px_ + 2 * lado, py_ - 1, Q.CONT_V) if R.random() < 0.3 else None
    Q.manchon(img, [(x - 5, y_maceta - 1, 5), (x + 5, y_maceta - 2, 5), (x, y_maceta - 5, 6), (x - 9, y_maceta + 2, 4),
                    (x + 9, y_maceta + 2, 4)], ton, Q.CONT_V, grano=0.35, sem=R.randint(0, 999))


# --- LA MESA v2: bodegón de noche (vino, ámbar, azul noche) --------------------------
VINO = tn("#4f222c", "#6e2e35", "#8c3d3c", "#a94f42", "#c9694c")
AMBAR = (255, 200, 116)
NOCHE = tn("#1c2040", "#272b50", "#343862", "#474a7c", "#6a5f92")
VB = tn("#1f3d30", "#2f5a41", "#4f8052")          # vidrio verde botella
VA = tn("#4f2a18", "#86481f", "#c27c3a")          # vidrio ámbar
VL = tn("#8a87b8", "#b9b5dc", "#e4e0f4")          # vidrio claro
ORO = tn("#a8742c", "#d49a2e", "#f7d97e")
MADM = (MAD1, MAD3, MAD4)


def _pintor_paisaje(lay, x0, y0, x1, y1):
    degrade_v(lay, x0, y0, x1, y1, tn("#f7d9a0", "#f9c9a0", "#f2b0a0"))
    m = (y0 + y1) // 2 + 2
    Q.manchon(lay, [(x0 + 4, y1 + 2, 9, 6), (x1 - 5, y1 + 3, 10, 8), ((x0 + x1) / 2, y1 + 4, 12, 6)], Q.OLIVA, None, sem=3)
    for y in range(m + 4, y1 + 1):
        pass
    pt(lay, x0 + 5, y0 + 4, Q.BLAN[2]); pt(lay, x0 + 6, y0 + 4, Q.BLAN[2]); pt(lay, x0 + 5, y0 + 5, Q.BLAN[2]); pt(lay, x0 + 6, y0 + 5, Q.BLAN[2])
    rc(lay, x1 - 6, m - 2, x1 - 5, m + 2, Q.TRONCO[1])
    Q.manchon(lay, [(x1 - 5, m - 4, 4)], Q.VERDE_J, None, sem=5)


def _pintor_barco(lay, x0, y0, x1, y1):
    m = y0 + (y1 - y0) * 3 // 5
    degrade_v(lay, x0, y0, x1, m, tn("#fbe9c0", "#f7d4a8"))
    degrade_v(lay, x0, m + 1, x1, y1, [Q.CELE[1], Q.CELE[0], Q.VIOL[0]])
    cx = (x0 + x1) // 2
    rc(lay, cx - 4, m - 1, cx + 5, m + 1, MAD2)
    rc(lay, cx - 3, m + 2, cx + 4, m + 2, MAD1)
    for k in range(7):
        rc(lay, cx, m - 9 + k, cx + k // 2 + 1, m - 9 + k, Q.BLAN[2])
        rc(lay, cx - 1 - k // 3, m - 7 + k, cx - 1, m - 7 + k, Q.BLAN[1]) if k < 5 else None
    for x in range(x0 + 1, x1, 4):
        pt(lay, x, m + 4 + (x % 3), Q.CELE[2])


def _pintor_retrato(lay, x0, y0, x1, y1):
    rc(lay, x0, y0, x1, y1, h("#d9b88a"))
    cx = (x0 + x1) // 2
    ImageDraw.Draw(lay).ellipse([cx - 4, y0 + 2, cx + 4, y0 + 11], fill=h("#8a6450"))
    ImageDraw.Draw(lay).ellipse([cx - 3, y0 + 4, cx + 3, y0 + 10], fill=h("#e8c8a0"))
    ImageDraw.Draw(lay).ellipse([cx - 7, y0 + 12, cx + 7, y1 + 8], fill=h("#6b4a40"))
    rc(lay, x0, y0, x1, y0 + 1, h("#e8cfa6"))


def _pintor_frutas(lay, x0, y0, x1, y1):
    rc(lay, x0, y0, x1, y1, h("#55503a"))
    rc(lay, x0, y1 - 4, x1, y1, h("#8a5a3a"))
    cx = (x0 + x1) // 2
    for dx, dy, ton in ((-4, -7, Q.NARA), (1, -9, Q.AMAR), (5, -7, Q.ROJO), (-1, -6, Q.NARA)):
        Q.manchon(lay, [(cx + dx, y1 + dy, 3)], ton[1:], None, grano=0.05)
    rc(lay, cx - 8, y1 - 5, cx + 8, y1 - 4, Q.BLAN[2])
    rc(lay, cx - 6, y1 - 3, cx + 6, y1 - 2, Q.BLAN[1])
    rc(lay, cx - 3, y1 - 1, cx + 3, y1 - 1, Q.BLAN[0])


def _pintor_flores(lay, x0, y0, x1, y1):
    rc(lay, x0, y0, x1, y1, h("#f3dcb0"))
    rc(lay, x0, y1 - 8, x1, y1, h("#d99a6a"))
    rc(lay, x0, y1 - 8, x1, y1 - 8, h("#c07f52"))
    cx = (x0 + x1) // 2
    Q.manchon(lay, [(cx - 6, y0 + 12, 7), (cx + 6, y0 + 11, 7), (cx, y0 + 8, 8)], Q.VERDE_J, None, sem=2)
    R_ = random.Random(5)
    for _ in range(9):
        Q.sello(lay, cx + R_.randint(-10, 10), y0 + R_.randint(4, 15), Q.S_ROSA, R_.choice([Q.AMAR, Q.AMAR, Q.NARA, Q.BLAN]))
    rc(lay, cx - 4, y1 - 14, cx + 4, y1 - 4, Q.VIOL[1])
    rc(lay, cx - 4, y1 - 14, cx - 3, y1 - 4, Q.VIOL[2])
    rc(lay, cx + 3, y1 - 13, cx + 4, y1 - 4, Q.VIOL[0])
    Q.manchon(lay, [(cx + 13, y1 - 6, 3, 2)], Q.AMAR[1:], None, grano=0.05)


def _ventana_noche(img):
    """La calle de noche: cielo, casas con ventanas prendidas, un bar de enfrente, faroles, árbol con lucecitas."""
    x0, y0, x1, y1 = VENTANA_M
    gx0, gy0, gx1, gy1 = x0 + 6, y0 + 6, x1 - 6, y1 - 6
    v = lienzo(img)
    degrade_v(v, gx0, gy0, gx1, gy0 + 46, [NOCHE[0], NOCHE[1], NOCHE[2], NOCHE[3], NOCHE[4]])
    R_ = random.Random(12)
    for _ in range(16):                                   # estrellas
        pt(v, R_.randint(gx0, gx1), R_.randint(gy0, gy0 + 24), R_.choice([Q.AMAR[3], Q.VIOL[2], Q.BLAN[2]]))
    Q.sello(v, gx0 + 78, gy0 + 12, [".WWW.", "WWsss", "WW...", "WWsss", ".WWW."][0:5])     # la luna
    for xx_, yy_ in ((77, 11), (78, 11), (79, 11), (78, 12), (79, 12), (77, 13), (78, 13), (79, 13)):
        pt(v, gx0 + xx_ + 1, gy0 + yy_, NOCHE[1])
    Q.manchon(v, [(gx0 + 30, gy0 + 18, 12, 3), (gx0 + 42, gy0 + 20, 10, 2.5)], [NOCHE[2], NOCHE[3]], None, grano=0.1, umbr=(0.0,))
    # edificios lejanos
    piso = gy1 - 14
    x = gx0
    while x <= gx1:
        w, alto = R_.randint(9, 17), R_.randint(22, 44)
        rc(v, x, piso - alto, min(gx1, x + w), piso, NOCHE[2])
        rc(v, x, piso - alto, min(gx1, x + w), piso - alto, NOCHE[3])
        if R_.random() < 0.5:                             # tanque o antena
            rc(v, x + 3, piso - alto - 3, x + 6, piso - alto - 1, NOCHE[2])
        for wy in range(piso - alto + 4, piso - 14, 6):
            for wx in range(x + 2, min(gx1, x + w) - 1, 4):
                if R_.random() < 0.5:
                    c_ = R_.choice([Q.AMAR[1], Q.AMAR[2], Q.AMAR[2], Q.NARA[2], Q.ROSAP[1]])
                    rc(v, wx, wy, wx + 1, wy + 2, c_)
                else:
                    rc(v, wx, wy, wx + 1, wy + 2, NOCHE[1])
        x += w + 1
    # la vereda de enfrente: un bar con toldo y vidriera prendida, y una casa con puerta
    rc(v, gx0, piso - 15, gx1, piso, NOCHE[1])
    rc(v, gx0, piso - 15, gx1, piso - 15, NOCHE[3])
    bx = gx0 + 8
    rc(v, bx, piso - 12, bx + 30, piso - 1, Q.AMAR[1])            # vidriera
    rc(v, bx + 1, piso - 11, bx + 29, piso - 2, Q.AMAR[2])
    rc(v, bx + 12, piso - 12, bx + 12, piso - 1, MAD1)
    rc(v, bx + 22, piso - 12, bx + 22, piso - 1, MAD1)
    for sx in (bx + 4, bx + 8, bx + 16, bx + 26):                 # gente adentro, a contraluz
        rc(v, sx, piso - 6, sx + 1, piso - 2, MAD1)
        pt(v, sx, piso - 7, MAD1)
    for k in range(34):                                           # toldo a rayas
        c_ = Q.ROJO[1] if (k // 3) % 2 else Q.BLAN[1]
        rc(v, bx - 2 + k, piso - 17, bx - 2 + k, piso - 13, c_)
        pt(v, bx - 2 + k, piso - 12, Q.ROJO[0] if (k // 3) % 2 else Q.BLAN[0])
    dx = gx0 + 70
    rc(v, dx, piso - 11, dx + 6, piso - 1, MAD2)                  # puerta de la casa de al lado
    rc(v, dx + 10, piso - 11, dx + 16, piso - 5, Q.NARA[2])       # ventana con luz
    rc(v, dx + 13, piso - 11, dx + 13, piso - 5, MAD1)
    # la calle mojada, con reflejos
    rc(v, gx0, piso, gx1, gy1, NOCHE[0])
    rc(v, gx0, piso, gx1, piso + 1, NOCHE[3])                     # cordón
    rc(v, gx0, piso + 2, gx1, piso + 4, NOCHE[2])
    for rx in range(bx + 2, bx + 30, 3):
        rc(v, rx, piso + 6, rx, piso + 6 + R_.randint(1, 5), Q.AMAR[0])
    for rx in (dx + 11, dx + 14):
        rc(v, rx, piso + 6, rx, piso + 9, Q.NARA[0])
    for k in range(gx0 + 2, gx1, 9):
        rc(v, k, gy1 - 3, k + 4, gy1 - 3, NOCHE[3])               # línea de la calle
    # árbol de la vereda con guirnalda de lucecitas
    tx = gx0 + 52
    rc(v, tx, piso - 22, tx + 1, piso + 1, NOCHE[0])
    Q.manchon(v, [(tx - 6, piso - 26, 7), (tx + 7, piso - 27, 7), (tx, piso - 32, 9), (tx + 1, piso - 22, 6)],
              [NOCHE[0], NOCHE[1], h("#2f4a4a")], None, grano=0.3, sem=4)
    for _ in range(14):
        pt(v, tx + R_.randint(-11, 12), piso - R_.randint(18, 38), R_.choice([Q.AMAR[2], Q.AMAR[3], Q.NARA[2]]))
    # una parejita que pasa y una bici apoyada
    for px_ in (gx0 + 44, gx0 + 47):
        rc(v, px_, piso - 6, px_ + 1, piso, NOCHE[0])
        pt(v, px_, piso - 7, NOCHE[0])
    fijar(img, v, None)
    # faroles con halo (sólo adentro del vidrio)
    yy, xx, _ = _campo(img)
    vidrio = (xx >= gx0) & (xx <= gx1) & (yy >= gy0) & (yy <= gy1)
    for fx in (gx0 + 64, gx0 + 3):
        rc(img, fx, piso - 30, fx, piso + 1, NOCHE[0])
        rc(img, fx - 2, piso - 33, fx + 2, piso - 31, Q.AMAR[2])
        rc(img, fx - 1, piso - 34, fx + 1, piso - 34, NOCHE[0])
        halo(img, fx, piso - 31, 13, 13, (255, 214, 130), 0.2, 3, sem=fx, zona=vidrio)
        halo(img, fx, piso + 5, 9, 3, (255, 214, 130), 0.25, 2, sem=fx, zona=vidrio)
        pt(img, fx, piso - 32, Q.BLAN[3])
    halo(img, bx + 15, piso - 6, 24, 12, (255, 214, 130), 0.14, 2, zona=vidrio & (yy > piso - 13))
    # marco, travesaños y alféizar
    lay = lienzo(img)
    bloque(lay, x0, y0, x1, y1, MADM)
    rc(lay, x0 + 2, y0 + 2, x1 - 2, y1 - 2, MAD2)
    rc(lay, x0 + 5, y0 + 5, x1 - 5, y1 - 5, MAD1)
    ImageDraw.Draw(lay).rectangle([gx0, gy0, gx1, gy1], fill=VACIO)
    mx, my = (x0 + x1) // 2, y0 + 34
    bloque(lay, mx - 1, gy0, mx + 1, gy1, MADM)
    bloque(lay, gx0, my - 1, gx1, my + 1, MADM)
    bloque(lay, x0 - 4, y1 + 1, x1 + 4, y1 + 5, (MAD2, MAD3, MAD4))
    rc(lay, x0 - 3, y1 + 6, x1 + 3, y1 + 6, MAD1)
    fijar(img, lay)
    # reflejos del salón en el vidrio
    for k in range(9):
        pt(img, gx0 + 4 + k, gy0 + 12 - k, NOCHE[4]); pt(img, gx0 + 8 + k, gy0 + 12 - k, NOCHE[4])
        pt(img, mx + 6 + k, my + 14 - k, NOCHE[4])
    for dx_, dy_ in ((0, 0), (1, 0), (0, 1), (2, 1), (1, 1)):
        pt(img, gx1 - 14 + dx_, gy0 + 30 + dy_, h("#c9a066"))
    # macetitas y una vela en el alféizar
    R2 = random.Random(9)
    Q.maceta(img, x0 + 12, y1, R2, Q.ROJO)
    Q.maceta(img, x0 + 26, y1, R2, Q.AMAR, grande=True)
    Q.maceta(img, x1 - 14, y1, R2, Q.BLAN, planta="jazmin") if False else Q.maceta(img, x1 - 14, y1, R2, Q.ROSAP)
    lay = lienzo(img)
    rc(lay, x1 - 30, y1 - 7, x1 - 27, y1, Q.BLAN[2])
    rc(lay, x1 - 27, y1 - 6, x1 - 27, y1, Q.BLAN[0])
    fijar(img, lay)
    llama(img, x1 - 29, y1 - 9)
    # cenefa de terciopelo con fleco dorado, y cortinas recogidas
    lay = lienzo(img)
    rc(lay, x0 - 12, y0 - 11, x1 + 12, y0 - 9, ORO[1])
    rc(lay, x0 - 12, y0 - 11, x1 + 12, y0 - 11, ORO[2])
    for x in range(x0 - 9, x1 + 10):
        k = (x - x0 + 9) % 12
        largo = 10 + (3 if 3 <= k <= 8 else (1 if k in (2, 9) else 0))
        c_ = VINO[1] if k in (0, 6) else (VINO[4] if k in (2, 3) else VINO[3])
        rc(lay, x, y0 - 8, x, y0 - 8 + largo, c_)
        pt(lay, x, y0 - 8 + largo, ORO[2] if x % 2 else ORO[1])
    for lado in (-1, 1):
        borde = x0 - 9 if lado < 0 else x1 + 9
        ata = y0 + 56
        for y in range(y0 + 2, y1 + 5):
            ancho = 17 - (y - y0) * 10 // (ata - y0) if y < ata else 7 + min(5, (y - ata) // 4)
            xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)
            rc(lay, xa, y, xb, y, VINO[3])
            for k, c_ in ((1, VINO[4]), (2, VINO[4]), (5, VINO[1]), (8, VINO[4]), (11, VINO[1]), (14, VINO[2])):
                if k < ancho:
                    pt(lay, xa + k if lado < 0 else xb - k, y, c_)
        xa, xb = (borde, borde + 7) if lado < 0 else (borde - 7, borde)
        rc(lay, xa, ata - 1, xb, ata, ORO[1])
        rc(lay, xa, ata - 1, xb, ata - 1, ORO[2])
        rc(lay, (xa + xb) // 2, ata + 1, (xa + xb) // 2, ata + 6, ORO[1])       # borla
    fijar(img, lay, VINO[0])


def _estante(img, x0, x1, y, R_):
    """Estante de pared con botellas y un potus."""
    lay = lienzo(img)
    bloque(lay, x0, y, x1, y + 2, (MAD1, MAD3, MAD4))
    rc(lay, x0 + 3, y + 3, x0 + 4, y + 7, MAD2)
    rc(lay, x1 - 4, y + 3, x1 - 3, y + 7, MAD2)
    x = x0 + 3
    while x < x1 - 16:
        ton = R_.choice([VB, VA, VB, VL])
        alto = R_.randint(15, 22)
        botella(lay, x, y - 1, alto, ton, ancho=R_.choice([5, 6]), etiqueta=ton is not VL)
        x += R_.randint(7, 9)
    fijar(img, lay)
    Q.maceta(img, x1 - 7, y - 1, R_, Q.BLAN, grande=True)


def mesa_pared():
    """Todo lo que va atrás del de enfrente: 480x200."""
    img = Image.new("RGBA", (ANCHO, 200), VINO[2])
    R_ = random.Random(31)
    # empapelado de damasco, tono sobre tono
    for j, y in enumerate(range(13, 132, 11)):
        for x in range(8 if j % 2 else 0, ANCHO + 8, 16):
            Q.sello(img, x, y, ["..b..", ".bab.", "ba.ab", ".bab.", "..b.."], [VINO[1], VINO[3]])
            pt(img, x + 8, y, VINO[1])
    n = Q.ruido(ANCHO, 200, 18, 3)                      # la pared no es pareja: manchas viejas
    tinte(img, n > 0.62, VINO[3], 0.25)
    tinte(img, n < 0.34, VINO[0], 0.25)
    # friso de madera con repisa
    rc(img, 0, 130, ANCHO - 1, 199, MAD2)
    for x0 in range(-12, ANCHO, 56):
        rc(img, x0, 136, x0, 199, MAD1)
        rc(img, x0 + 7, 143, x0 + 48, 199, MAD1)
        rc(img, x0 + 8, 144, x0 + 48, 199, MAD3)
        rc(img, x0 + 8, 144, x0 + 48, 144, MAD1)
        rc(img, x0 + 9, 145, x0 + 47, 199, MAD2)
        rc(img, x0 + 9, 145, x0 + 10, 199, MAD3)
        for k in range(6):                              # vetas
            vx, vy = x0 + 14 + R_.randint(0, 30), 150 + R_.randint(0, 40)
            rc(img, vx, vy, vx, vy + R_.randint(3, 9), MAD1 if k % 2 else MAD3)
    rc(img, 0, 130, ANCHO - 1, 130, Q.CONT)
    rc(img, 0, 131, ANCHO - 1, 132, MAD4)
    rc(img, 0, 133, ANCHO - 1, 134, MAD3)
    rc(img, 0, 135, ANCHO - 1, 135, Q.CONT)
    # moldura del techo
    rc(img, 0, 0, ANCHO - 1, 3, MAD3)
    rc(img, 0, 0, ANCHO - 1, 0, MAD4)
    rc(img, 0, 4, ANCHO - 1, 5, MAD2)
    rc(img, 0, 6, ANCHO - 1, 6, Q.CONT)
    # penumbra en las puntas y la luz de la lámpara (anillos)
    yy, xx, hh = _campo(img, 7)
    d = np.sqrt(((xx - 240) / 300.0) ** 2 + ((yy - 30) / 210.0) ** 2) + (hh - 0.5) * 0.05
    tinte(img, d > 0.86, (40, 14, 34), 0.22)
    tinte(img, d > 1.0, (40, 14, 34), 0.2)
    halo(img, 240, 24, 210, 150, AMBAR, 0.12, 4, sem=1, grano=0.05)
    halo(img, 240, 24, 70, 60, (255, 226, 150), 0.12, 2, sem=2, grano=0.05)

    _ventana_noche(img)
    _mesa_pizarra(img)
    # la galería de cuadros de la derecha
    x0, y0, x1, y1 = CUADRO_M
    marco(img, x0, y0, x1, y1, ORO, _pintor_flores, grosor=3)
    marco(img, 446, 22, 472, 54, (MAD1, MAD2, MAD4), _pintor_retrato)
    marco(img, 446, 60, 474, 82, ORO, _pintor_barco)
    marco(img, 384, 80, 414, 104, (MAD1, MAD3, MAD4), _pintor_paisaje)
    marco(img, 420, 86, 440, 106, ORO, _pintor_frutas)
    marco(img, 346, 26, 372, 46, (MAD1, MAD2, MAD4), _pintor_paisaje)
    marco(img, 200, 14, 218, 32, ORO, _pintor_frutas, grosor=1) if False else None
    # un plato de loza colgado
    lay = lienzo(img)
    ImageDraw.Draw(lay).ellipse([452, 90, 470, 108], fill=Q.BLAN[2])
    ImageDraw.Draw(lay).ellipse([456, 94, 466, 104], fill=Q.BLAN[1])
    for a in range(0, 360, 30):
        pt(lay, round(461 + math.cos(math.radians(a)) * 7), round(99 + math.sin(math.radians(a)) * 7), Q.CELE[0])
    Q.sello(lay, 461, 99, Q.S_CRUZ, Q.CELE)
    fijar(img, lay)
    # aplique de pared con su luz, y el estante de las botellas
    halo(img, 318, 50, 30, 30, AMBAR, 0.14, 3, sem=5)
    lay = lienzo(img)
    rc(lay, 316, 56, 320, 62, ORO[1])
    rc(lay, 317, 63, 319, 64, ORO[0])
    for k in range(8):
        rc(lay, 318 - 3 - k // 2, 46 + k, 318 + 3 + k // 2, 46 + k, Q.AMAR[2] if k < 6 else Q.AMAR[3])
    fijar(img, lay)
    _estante(img, 286, 344, 100, R_)
    # cosas apoyadas en la repisa del friso
    lay = lienzo(img)
    base = 129
    for k in range(5):                                  # pila de platos
        rc(lay, 150, base - 2 * k - 1, 168, base - 2 * k, Q.BLAN[2] if k % 2 == 0 else Q.BLAN[1])
    # el sifón
    rc(lay, 138, base - 18, 144, base, VL[1]); rc(lay, 138, base - 18, 139, base, VL[2]); rc(lay, 144, base - 17, 144, base, VL[0])
    rc(lay, 139, base - 23, 143, base - 19, Q.PIEDRA[1]); rc(lay, 134, base - 22, 138, base - 21, Q.PIEDRA[1])
    rc(lay, 143, base - 25, 146, base - 24, Q.PIEDRA[0]); rc(lay, 140, base - 12, 142, base - 8, Q.ROJO[1])
    # botellas, una con vela
    x = 328
    for ton, alto, vela in ((VB, 30, False), (VA, 24, True), (VB, 22, False), (VL, 27, False), (VA, 19, False)):
        botella(lay, x, base, alto, ton, ancho=7 if alto > 25 else 6, etiqueta=not vela, vela=vela)
        x += 9
    # libros de cocina
    for bx, alto, ton in ((378, 20, Q.ROJO), (383, 23, Q.AMAR), (388, 18, Q.VERDE), (393, 21, Q.CELE)):
        bloque(lay, bx, base - alto, bx + 4, base, (ton[0], ton[1], ton[2]))
        rc(lay, bx + 1, base - alto + 3, bx + 3, base - alto + 4, Q.BLAN[2])
    # cajón de vino
    bloque(lay, 404, base - 12, 426, base, (MAD2, Q.MADERA[3], Q.PIEDRA[1]))
    rc(lay, 404, base - 6, 426, base - 6, MAD3)
    for bx in (407, 413, 419):
        rc(lay, bx, base - 18, bx + 3, base - 13, VB[1]); rc(lay, bx + 1, base - 22, bx + 2, base - 19, VB[1]); pt(lay, bx, base - 17, VB[2])
    fijar(img, lay)
    Q.sello(img, 316, base - 5, ["..WWW...", ".WKWWW..", "ooWWWW..", ".WWWWWs.", ".WWWWWsk", "WWWWWWsk", "WWWWWWsk",
                                "WWWWWWs.", ".WWWWWs.", ".WWWWs..", ".sssss.."])            # el pingüino de vino
    for dx_, dy_ in ((-5, -5), (-4, -6), (-2, -7), (0, -7), (2, -6), (4, -4), (4, 6), (-5, 6)):
        pass
    llama(img, 340, base - 31)
    halo(img, 340, base - 32, 14, 14, (255, 220, 140), 0.2, 3, sem=8)
    # helecho grande que desborda la repisa
    lay = lienzo(img)
    for j in range(9):
        m = 8 - (1 if j > 6 else 0)
        for i in range(-m, m + 1):
            pt(lay, 452 + i, base - 8 + j, Q.TERRA[2] if i < -m + 3 else (Q.TERRA[0] if i > m - 3 else Q.TERRA[1]))
    fijar(img, lay)
    for ang in range(-170, -5, 14):
        a = math.radians(ang + R_.randint(-5, 5))
        largo = R_.randint(18, 30)
        for t in range(largo):
            x = 452 + math.cos(a) * t
            y = base - 9 + math.sin(a) * t + (t * t) / 40.0
            ton = Q.VERDE_J if t % 2 else Q.VERDE
            pt(img, round(x), round(y), ton[1]); pt(img, round(x), round(y) - 1, ton[2] if t % 3 else ton[3])
            pt(img, round(x), round(y) + 1, ton[0]); pt(img, round(x) + 1, round(y) + 2, Q.CONT_V) if t % 4 == 0 else None
    Q.manchon(img, [(446, base - 12, 6), (458, base - 13, 6), (452, base - 16, 7)], Q.VERDE_J, Q.CONT_V, grano=0.4, sem=3)
    # plantas colgantes del techo
    colgante(img, 168, 6, 20, R_, largo=(8, 16), n=5)
    colgante(img, 300, 6, 30, R_, largo=(16, 36), n=7)
    colgante(img, 474, 6, 24, R_, largo=(10, 20), n=5, ton=Q.VERDE)
    # guirnalda de foquitos colgada de la moldura
    focos = []
    ganchos = list(range(-20, ANCHO + 80, 80))
    for a, b in zip(ganchos, ganchos[1:]):
        medio = (a + b) / 2
        for x in range(a, b + 1):
            y = 8 + round(9 * (1 - ((x - medio) / 40.0) ** 2))
            pt(img, x, y, MAD1)
            if x % 13 == 6 and 0 <= x < ANCHO and not (224 < x < 256):
                focos.append((x, y + 2))
    for i, (x, y) in enumerate(focos):
        halo(img, x, y + 1, 7, 7, (255, 220, 140), 0.16, 2, sem=i)
        rc(img, x - 1, y, x, y + 2, Q.AMAR[2]); pt(img, x - 1, y, Q.BLAN[3]); pt(img, x, y - 1, MAD1); pt(img, x - 1, y - 1, MAD1)
        pt(img, x + 1, y + 1, Q.AMAR[1])
    _mesa_lampara(img)
    _mesa_silla(img)
    # esterilla en el respaldo de la silla
    for y in range(118, 149):
        for x in range(186, 294):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                pt(img, x, y, Q.PIEDRA[0] if (x + y) % 8 else Q.MADERA[3])
    return img


def mesa_silla(pared):
    """El respaldo de la silla recortado de la pared, para dibujarlo ADELANTE del mozo (que pasa
    por atrás de la silla) y atrás del de enfrente. Mismo tamaño y lugar que mesa_pared.png."""
    guia = capa(ANCHO, 200)
    _mesa_silla(guia)
    mascara = guia.getchannel("A").point(lambda a: 255 if a else 0)
    ImageDraw.Draw(mascara).rectangle((186, 118, 293, 148), fill=255)     # la esterilla
    out = capa(ANCHO, 200)
    out.paste(pared, (0, 0), mascara)
    return out


VICHY = tn("#fbf0da", "#f2c6a8", "#dd8c72")


def mesa_mesa():
    """Lo que va adelante del de enfrente. Se pinta en coordenadas del mundo (480x400)."""
    img = Image.new("RGBA", (ANCHO, MUNDO_ALTO), VACIO)
    yy, xx, hh = _campo(img, 3)
    filas = [BORDE_MESA + 6]
    paso = 4.0
    while filas[-1] < MUNDO_ALTO:
        filas.append(filas[-1] + round(paso))
        paso *= 1.1
    fi = np.searchsorted(np.array(filas), yy, side="right")
    fuga_y = -90.0
    xa = (xx - 240) * (BORDE_MESA - fuga_y) / (np.maximum(yy, BORDE_MESA) - fuga_y)
    ci = np.floor(xa / 11.0).astype(int)
    idx = (fi % 2 == 0).astype(int) + (ci % 2 == 0).astype(int)
    a = np.zeros((MUNDO_ALTO, ANCHO, 4), np.uint8)
    a[:] = np.array(VICHY, np.uint8)[idx]
    a[yy < BORDE_MESA] = 0
    img = Image.fromarray(a, "RGBA")
    # trama de la tela: puntitos en los cuadros rosados
    tinte(img, (idx == 1) & ((xx + yy) % 2 == 0), VICHY[0], 0.35)
    tinte(img, (idx == 2) & ((xx + yy) % 2 == 0) & (yy > 250), VICHY[1], 0.25)
    # dobladillo del borde de allá
    rc(img, 0, BORDE_MESA, ANCHO - 1, BORDE_MESA, Q.CONT)
    rc(img, 0, BORDE_MESA + 1, ANCHO - 1, BORDE_MESA + 2, Q.BLAN[2])
    rc(img, 0, BORDE_MESA + 3, ANCHO - 1, BORDE_MESA + 4, VICHY[0])
    for x in range(0, ANCHO, 3):
        pt(img, x, BORDE_MESA + 5, VICHY[2])
    # pliegues suaves del mantel
    for x_arr, t in ((120, 0.10), (360, 0.10)):
        xl = 240 + (x_arr - 240) * (yy - fuga_y) / (BORDE_MESA - fuga_y)
        tinte(img, (np.abs(xx - xl) < 1) & (yy > BORDE_MESA + 6), (120, 60, 60), t)
        tinte(img, (np.abs(xx - xl - 2) < 1) & (yy > BORDE_MESA + 6), (255, 255, 255), 0.3)
    # luz de la lámpara en el medio y penumbra en las puntas
    d = np.sqrt(((xx - 240) / 270.0) ** 2 + ((yy - 290) / 140.0) ** 2) + (hh - 0.5) * 0.04
    tinte(img, d > 0.8, (120, 50, 70), 0.12)
    tinte(img, d > 0.98, (120, 50, 70), 0.14)
    tinte(img, d > 1.14, (120, 50, 70), 0.14)
    halo(img, 240, 288, 150, 64, (255, 250, 228), 0.14, 2, sem=4, grano=0.04)
    _mesa_cosas(img)
    # --- más cosas de bodegón
    lay = lienzo(img)
    for x, ton in ((196, Q.BLAN), (206, Q.BLAN)):                # salero y pimentero
        rc(lay, x, 240, x + 5, 250, ton[2]); rc(lay, x, 240, x + 1, 250, Q.BLAN[3]); rc(lay, x + 5, 241, x + 5, 250, ton[0])
        rc(lay, x + 1, 237, x + 4, 239, Q.PIEDRA[0] if x == 196 else MAD1)
        rc(lay, x + 1, 245, x + 4, 247, Q.PIEDRA[1] if x == 196 else MAD2)
    # aceitera
    botella(lay, 216, 252, 22, tn("#8a7a2a", "#c9b84a", "#f0e08a"), ancho=6, etiqueta=False)
    # vaso con grisines
    rc(lay, 24, 244, 36, 262, VL[2]); rc(lay, 24, 244, 25, 262, Q.BLAN[3]); rc(lay, 36, 245, 36, 262, VL[0])
    for k, gx in enumerate((26, 28, 31, 33)):
        for y in range(226 + k * 2 % 5, 250):
            pt(lay, gx + (244 - y) // (9 if k % 2 else -11), y, Q.NARA[2] if y % 5 else Q.NARA[1])
    # cartelito del menú (carpa de cartón)
    ImageDraw.Draw(lay).polygon([(428, 262), (434, 236), (462, 236), (458, 262)], fill=Q.BLAN[2])
    ImageDraw.Draw(lay).polygon([(458, 262), (462, 236), (468, 258)], fill=Q.BLAN[0])
    rc(lay, 436, 239, 458, 240, VINO[2])
    for y in range(244, 259, 4):
        rc(lay, 434 - (y - 244) // 6, y, 452 - (y - 244) // 6, y, Q.PIEDRA[0])
        rc(lay, 454 - (y - 244) // 6, y, 456 - (y - 244) // 6, y, VINO[3])
    # platito con aceitunas
    ImageDraw.Draw(lay).ellipse([140, 262, 170, 274], fill=Q.BLAN[1])
    ImageDraw.Draw(lay).ellipse([141, 262, 169, 272], fill=Q.BLAN[2])
    for ox, oy in ((149, 266), (154, 264), (159, 267), (163, 265), (153, 269)):
        rc(lay, ox, oy, ox + 2, oy + 1, Q.OLIVA[0]); pt(lay, ox, oy, Q.OLIVA[2])
    fijar(img, lay)
    for sx, sy, rx in ((202, 252, 9), (220, 254, 6), (32, 264, 9), (448, 264, 18), (158, 275, 15)):
        pass
    R_ = random.Random(2)
    for _ in range(26):                                           # miguitas cerca de la panera
        pt(img, 40 + R_.randint(0, 80), 230 + R_.randint(0, 14), Q.NARA[2] if R_.random() < 0.6 else Q.MADERA[3])
    # la velita: su luz sobre el mantel
    halo(img, 122, 234, 40, 16, (255, 232, 160), 0.2, 3, sem=6)
    return img.crop((0, MESA_Y0, ANCHO, MUNDO_ALTO))


# --- PARQUE SAAVEDRA v2: la hora dorada (oro viejo, verde botella, sombras violetas) ----------
HOJA = tn("#27412f", "#3d6038", "#648540", "#a3a94a", "#e3cf6e")      # copas: de la sombra al sol
HOJA_L = tn("#6a7a4c", "#8f9a58", "#bdb866", "#e6d68a")               # árboles medios, desteñidos
BRUMA = [tn("#d9a884", "#e6b98c", "#f2cc98"), tn("#b9a070", "#cdb47a", "#e0c988"),
         tn("#8f9460", "#a9aa66", "#c8c070")]                         # arboledas lejanas (3 planos)
CORTEZA = tn("#33221f", "#4f352b", "#77503a", "#b07a48", "#e8b060")   # tronco: sombra … canto dorado
CESPED = tn("#3f6046", "#5c8048", "#86a24c", "#b9c058", "#e6da7a")
ORO_LUZ = (255, 226, 140)
VIOLETA = (72, 52, 96)


def _cielo_tarde(img):
    degrade_v(img, 0, 0, ANCHO - 1, 150, tn("#f3dca8", "#f7d79c", "#fbcf92", "#fbc189", "#f8b184", "#f2a184",
                                             "#e7958a", "#d98e92"))
    # el sol, bajo, a la izquierda
    for r, t in ((64, 0.22), (44, 0.3), (28, 0.45)):
        halo(img, 60, 118, r * 1.5, r, (255, 244, 200), t, 1, sem=r, grano=0.05)
    ImageDraw.Draw(img).ellipse([47, 105, 73, 131], fill=h("#fff6d8"))
    ImageDraw.Draw(img).ellipse([50, 108, 70, 128], fill=h("#fffdf0"))
    # nubes largas, encendidas por abajo
    R_ = random.Random(3)
    for cx, cy, w in ((150, 26, 46), (300, 14, 60), (392, 50, 40), (220, 62, 54), (36, 46, 30), (340, 84, 66),
                      (140, 92, 36), (450, 22, 30), (260, 104, 40)):
        ton = tn("#e79a8a", "#f9c4a0", "#fff0cc") if cy < 70 else tn("#c9849a", "#ee9f8e", "#ffd9a8")
        cs = [(cx + R_.uniform(-w, w) * 0.6, cy + R_.uniform(-1, 1), R_.uniform(8, 16), R_.uniform(2, 4)) for _ in range(6)]
        cs.append((cx, cy + 1, w, 2.5))
        Q.manchon(img, cs, ton, None, grano=0.12, sem=cx, umbr=(-0.5, 0.1))
    # pájaros lejos
    for bx, by in ((250, 40), (262, 35), (274, 42), (410, 76), (420, 72)):
        Q.sello(img, bx, by, ["k...k", ".k.k.", "..k.."])


def _gente(img, x, y, tipo, R_):
    """Gente lejos, a contraluz tibio (8-11 px). (x, y) = los pies."""
    piel, ropa = h("#e8b096"), R_.choice([Q.ROJO, Q.CELE, Q.AMAR, Q.BLAN, Q.ROSA, Q.VIOL])
    osc = h("#5a3a40")

    def persona(px_, alto=9, ton=None, pelo=osc):
        ton = ton or ropa
        rc(img, px_, y - 3, px_, y, osc); rc(img, px_ + 2, y - 3, px_ + 2, y, osc)
        rc(img, px_, y - alto + 3, px_ + 2, y - 4, ton[1]); rc(img, px_, y - alto + 3, px_, y - 4, ton[2])
        rc(img, px_, y - alto, px_ + 2, y - alto + 2, piel); rc(img, px_, y - alto, px_ + 2, y - alto, pelo)

    if tipo == "paseo":                       # alguien con su perro
        persona(x)
        rc(img, x + 3, y - 4, x + 6, y - 2, osc) if False else None
        for k in range(4):
            pt(img, x + 3 + k, y - 5 + k, h("#8a6450"))
        rc(img, x + 7, y - 2, x + 11, y - 1, h("#f3e6cf")); pt(img, x + 11, y - 3, h("#f3e6cf")); pt(img, x + 7, y, osc); pt(img, x + 10, y, osc)
    elif tipo == "pareja":
        persona(x); persona(x + 4, 10, R_.choice([Q.BLAN, Q.VERDE, Q.CORAL]), h("#8a5636"))
    elif tipo == "mate":                      # sentados en una lona, con mate
        rc(img, x - 3, y - 1, x + 14, y, Q.ROJO[2]); rc(img, x - 3, y, x + 14, y, Q.ROJO[1])
        for px_, ton in ((x, Q.AMAR), (x + 8, Q.CELE)):
            rc(img, px_, y - 5, px_ + 2, y - 2, ton[1]); rc(img, px_, y - 8, px_ + 2, y - 6, piel); rc(img, px_, y - 8, px_ + 2, y - 8, osc)
            rc(img, px_ + 3, y - 2, px_ + 5, y - 2, osc)
        pt(img, x + 5, y - 3, Q.VERDE[0]); pt(img, x + 5, y - 4, Q.BLAN[1])
    elif tipo == "pelota":                    # dos chicos con una pelota
        persona(x, 7, Q.AMAR); persona(x + 12, 7, Q.ROJO)
        rc(img, x + 6, y - 6, x + 7, y - 5, Q.BLAN[2])
    elif tipo == "bici":
        persona(x + 3, 9)
        for cx_ in (x, x + 7):
            for a in range(0, 360, 45):
                pt(img, round(cx_ + math.cos(math.radians(a)) * 2.4), round(y - 2 + math.sin(math.radians(a)) * 2.4), osc)
        rc(img, x, y - 4, x + 7, y - 4, osc)
    elif tipo == "banco":                     # un banco de plaza vacío
        rc(img, x, y - 5, x + 17, y - 4, Q.TRONCO[2]); rc(img, x, y - 9, x + 17, y - 8, Q.TRONCO[2]); rc(img, x, y - 7, x + 17, y - 7, Q.TRONCO[3])
        rc(img, x + 1, y - 9, x + 1, y, Q.HIERRO[1]); rc(img, x + 16, y - 9, x + 16, y, Q.HIERRO[1])
    elif tipo == "farol":
        rc(img, x, y - 26, x, y, Q.HIERRO[1]); rc(img, x - 2, y - 30, x + 2, y - 27, h("#fff1c1")); rc(img, x - 2, y - 31, x + 2, y - 31, Q.HIERRO[1])
        pt(img, x - 1, y - 23, Q.HIERRO[1]); pt(img, x + 1, y - 23, Q.HIERRO[1])


def _arbol_medio(img, x, yb, s, R_, ton=None):
    """Árbol a media distancia, con la copa dorada del lado del sol."""
    ton = ton or HOJA_L
    alto, rx, ry = 26 * s, 20 * s, 15 * s
    Q.tronco(img, x, yb, alto, max(3, 5 * s), [(x - rx * 0.4, yb - alto - 2, 2), (x + rx * 0.4, yb - alto - 3, 2)],
             tn("#4f352b", "#6b4a3a", "#a9744a"))
    Q.manchon(img, Q.copa(x, yb - alto - ry * 0.5, rx, ry, R_, 12), ton, ton[0], grano=0.3, sem=R_.randint(0, 999))


def _tronco_viejo(img, x, yb, alto, ancho, ramas, R_, sem=0):
    """Tronco enorme: base con raíces, corteza a surcos, canto dorado del lado del sol.
    ramas = [(x0, y0, x1, y1, grosor)], se afinan hacia la punta."""
    lay = lienzo(img)
    d = ImageDraw.Draw(lay)
    for y in range(yb - alto, yb + 1):
        t = (y - (yb - alto)) / alto
        m = ancho / 2 * (0.7 + 0.3 * t ** 2) + (9 * ((t - 0.85) / 0.15) ** 2 if t > 0.85 else 0)
        cx = x + math.sin(t * 2.4 + sem) * 2.0
        d.line([(cx - m, y), (cx + m, y)], fill=CORTEZA[1])
    for (ax, ay, bx, by, g) in ramas:
        pasos = int(max(abs(bx - ax), abs(by - ay)))
        for i in range(pasos + 1):
            t = i / pasos
            px_ = ax + (bx - ax) * t
            py_ = ay + (by - ay) * t - math.sin(t * math.pi) * 6 + math.sin(t * 7 + sem) * 1.2
            r = max(1.2, g * (1 - 0.7 * t))
            d.ellipse([px_ - r, py_ - r, px_ + r, py_ + r], fill=CORTEZA[1])
    for lado, largo in ((-1, 14), (1, 18), (-1, 7), (1, 9)):                   # raíces
        for k in range(largo):
            xx_ = x + lado * (ancho / 2 + 6 + k)
            d.line([(xx_, yb - max(0, (largo - k) // 3)), (xx_, yb + 1)], fill=CORTEZA[1])
    a = np.array(lay)
    op = a[:, :, 3] > 0
    yy, xx, hh = _campo(lay, sem)
    # luz: el borde izquierdo (4 px) agarra el sol dorado; el derecho (un tercio) queda en sombra
    def corrida(n, lado):
        m = op.copy()
        for k in range(1, n + 1):
            m &= np.roll(op, lado * k, axis=1)
        return op & ~m
    surco = ((xx + (np.sin(yy / 9.0 + sem) * 2).astype(int)) % 5 == 0) & (hh > 0.25)
    surco2 = ((xx + (np.sin(yy / 7.0 + sem) * 2).astype(int)) % 5 == 2) & (hh > 0.6)
    pal = np.array(CORTEZA, np.uint8)
    a[op & surco] = pal[0]
    a[op & surco2] = pal[2]
    der = corrida(int(ancho * 0.3), -1)
    a[der & ~surco] = pal[0]
    a[der & surco] = np.array(h("#241818"), np.uint8)
    izq = corrida(5, 1)
    a[izq] = pal[3]
    a[izq & surco] = pal[2]
    a[corrida(2, 1) & (hh > 0.2)] = pal[4]
    lay = Image.fromarray(a, "RGBA")
    # nudos y un hueco
    for nx, ny in ((x - ancho * 0.1, yb - alto * 0.38), (x + ancho * 0.18, yb - alto * 0.62)):
        ImageDraw.Draw(lay).ellipse([nx - 3, ny - 4, nx + 3, ny + 4], fill=CORTEZA[0])
        ImageDraw.Draw(lay).ellipse([nx - 1, ny - 2, nx + 2, ny + 3], fill=h("#241818"))
        ImageDraw.Draw(lay).arc([nx - 4, ny - 5, nx + 4, ny + 5], 150, 300, fill=CORTEZA[2])
    fijar(img, lay, h("#2e1f1f"))


def _copa_vieja(R_, cx, cy, rx, ry, n):
    cs = []
    for _ in range(n):
        a = R_.uniform(0, math.tau)
        k = R_.random() ** 0.55
        r = R_.uniform(9, 17)
        cs.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k, r * 1.2, r))
    return sorted(cs, key=lambda q: q[1])


def _follaje(img, cs, sem, luz_izq=True):
    """Copa de árbol viejo: manchón de 5 tonos con grano, hojitas doradas al sol y huecos de cielo."""
    atras = [(c[0] + 5, c[1] + 7, c[2] * 1.05, c[3] * 1.05) for c in cs[::2]]          # el fondo de la copa, en sombra
    Q.manchon(img, atras, [h("#1f3528"), HOJA[0], HOJA[1]], Q.CONT_V, grano=0.4, sem=sem + 1, umbr=(-0.2, 0.5))
    info = Q.manchon(img, cs, HOJA, None, grano=0.42, sem=sem, umbr=(-0.34, 0.06, 0.46, 0.8))
    R_ = random.Random(sem)
    for fx, fy in Q.puntos_en(info, len(cs) * 5, R_, margen=2, sep=4):
        c_ = HOJA[4] if R_.random() < 0.5 else HOJA[3]
        pt(img, fx, fy, c_); pt(img, fx + 1, fy, c_)
        pt(img, fx + 1, fy + 1, HOJA[0])
    return info


def parque_fondo():
    img = Image.new("RGBA", (ANCHO, ALTO), h("#f3dca8"))
    R_ = random.Random(77)
    _cielo_tarde(img)
    # --- edificios del barrio, apenas, entre la bruma
    x = 0
    while x < ANCHO:
        w, alto = R_.randint(10, 26), R_.randint(8, 30)
        if R_.random() < 0.7:
            rc(img, x, 128 - alto, x + w, 140, h("#dba08c"))
            rc(img, x, 128 - alto, x + 1, 140, h("#e8b494"))
            for wy in range(128 - alto + 3, 126, 5):
                for wx in range(x + 3, x + w - 1, 4):
                    if R_.random() < 0.35:
                        pt(img, wx, wy, h("#fbe0a6"))
        x += w + R_.randint(0, 8)
    # --- arboledas lejanas, tres planos cada vez más nítidos
    for plano, (ybase, ton) in enumerate(zip((126, 134, 142), BRUMA)):
        cs, x = [], -12
        while x < ANCHO + 12:
            r = R_.uniform(9, 17) - plano
            cs.append((x, ybase - r * 0.5 + R_.uniform(-4, 3), r * 1.2, r))
            x += r * R_.uniform(0.7, 1.4)
        Q.manchon(img, cs + [(ANCHO / 2, ybase + 30, ANCHO, 30)], ton, None, grano=0.25, sem=plano + 40)
    halo(img, 60, 124, 120, 40, (255, 240, 190), 0.25, 2, sem=9, grano=0.05)        # el sol destiñe la arboleda

    # --- pasto: tres tonos por ruido, más claro lejos; el sendero de polvo de ladrillo
    yy, xx, hh = _campo(img, 5)
    n = 0.6 * Q.ruido(ANCHO, ALTO, 30, 11) + 0.4 * Q.ruido(ANCHO, ALTO, 8, 12)
    idx = np.where(n > 0.6, 3, np.where(n < 0.4, 1, 2))
    a = np.array(img)
    pasto = yy >= P_PASTO - 4 + (np.sin(xx / 37.0) * 2).astype(int)
    a[pasto] = np.array(CESPED, np.uint8)[idx[pasto]]
    img.paste(Image.fromarray(a, "RGBA"))
    lejos_t = np.clip((178 - yy) / 30.0, 0, 1)
    tinte(img, pasto & (lejos_t > 0.66), (240, 220, 130), 0.4)
    tinte(img, pasto & (lejos_t > 0.33) & (lejos_t <= 0.66), (240, 220, 130), 0.25)
    tinte(img, pasto & (lejos_t > 0.0) & (lejos_t <= 0.33), (240, 220, 130), 0.12)
    yc = 166 + 6 * np.sin(xx / 150.0 + 0.6) - xx / 60.0                      # el sendero, que se va curvando
    send = (np.abs(yy - yc) < 3.5 + (yy - 150) / 22.0) & pasto
    ns = Q.ruido(ANCHO, ALTO, 12, 21)
    a = np.array(img)
    a[send] = np.array(tn("#d9966a", "#eab082", "#f6cc9c"), np.uint8)[np.where(ns > 0.6, 2, np.where(ns < 0.35, 0, 1))[send]]
    img.paste(Image.fromarray(a, "RGBA"))
    borde_s = send & ~np.roll(send, 1, axis=0)
    tinte(img, np.roll(borde_s, -1, axis=0) & ~send, (90, 110, 60), 0.35)

    # --- gente lejos, bancos y faroles (antes de los árboles grandes)
    _gente(img, 340, 151, "farol", R_)
    _gente(img, 196, 154, "farol", R_)
    _gente(img, 352, 152, "banco", R_)
    _gente(img, 300, 165, "paseo", R_)
    _gente(img, 372, 160, "pelota", R_)
    _gente(img, 168, 158, "pareja", R_)
    _gente(img, 446, 176, "mate", R_)
    _gente(img, 226, 162, "bici", R_)
    # --- árboles a media distancia, con sus sombras largas hacia la derecha
    for ax, ay, s, ton in ((150, 160, 0.9, HOJA_L), (322, 158, 1.0, HOJA_L), (386, 166, 1.25, tn("#7a6a3a", "#b08a3c", "#dcb44e", "#f6dc7e")),
                           (258, 157, 0.8, HOJA_L), (462, 168, 1.3, HOJA_L), (20, 164, 1.2, HOJA_L)):
        sombra = ((xx - ax - 30 * s) / (34 * s)) ** 2 + ((yy - ay - 3) / (3.5 * s)) ** 2 <= 1
        tinte(img, sombra & pasto, VIOLETA, 0.28)
        _arbol_medio(img, ax, ay, s, R_, ton)

    # --- la luz: manchones de sol en el pasto y la gran sombra de los árboles viejos
    sombra_g = (((xx - 250) / 250.0) ** 2 + ((yy - 232) / 34.0) ** 2 + (hh - 0.5) * 0.06 <= 1) | \
               (((xx - 120) / 130.0) ** 2 + ((yy - 214) / 22.0) ** 2 <= 1) | (yy > 250)
    sombra_g &= pasto
    tinte(img, sombra_g, VIOLETA, 0.3)
    tinte(img, sombra_g & (n < 0.5), (40, 70, 60), 0.2)
    Rl = random.Random(15)
    for _ in range(46):                                       # el sol que se cuela entre las hojas
        cx, cy = Rl.randint(40, 470), Rl.randint(196, 266)
        rx = Rl.uniform(5, 16) * (0.6 + (cy - 190) / 90.0)
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / (rx * 0.28)) ** 2 + (hh - 0.5) * 0.3 <= 1
        tinte(img, m & pasto, (246, 226, 120), 0.42)
        tinte(img, (((xx - cx) / (rx * 0.5)) ** 2 + ((yy - cy) / (rx * 0.14)) ** 2 <= 1) & pasto, (255, 240, 160), 0.3)
    tinte(img, (((xx - 240) / 60.0) ** 2 + ((yy - 217) / 6.0) ** 2 <= 1) & pasto, VIOLETA, 0.25)   # donde se sientan

    # --- pasto de cerca: matitas, tréboles, flores y hojas caídas
    px = img.load()
    for _ in range(2600):
        x, y = R_.randint(0, ANCHO - 2), R_.randint(P_PASTO + 4, ALTO - 1)
        if send[y, x]:
            continue
        k = (y - P_PASTO) / (ALTO - P_PASTO)
        alto_m = 1 + int(k * 4)
        base = px[x, y]
        c_ = mezclar(base, CESPED[0], 0.5) if R_.random() < 0.5 else mezclar(base, CESPED[4], 0.55)
        for j in range(alto_m):
            if y - j > P_PASTO:
                px[x, y - j] = c_
        if alto_m > 2:
            px[x + 1, y - alto_m + 1] = c_
    for _ in range(150):
        x, y = R_.randint(4, ANCHO - 6), R_.randint(P_PASTO + 22, ALTO - 4)
        if send[y, x]:
            continue
        t = R_.random()
        if t < 0.35:
            Q.sello(img, x, y, Q.S_CRUZ, Q.BLAN[1:] + [Q.BLAN[3]])
        elif t < 0.55:
            Q.sello(img, x, y, Q.S_MARGA, Q.BLAN[1:] + [Q.BLAN[3]]) if y > 215 else Q.sello(img, x, y, Q.S_CRUZ, Q.AMAR[1:] + [Q.AMAR[3]])
        elif t < 0.75:
            Q.sello(img, x, y, Q.S_PENSA, R_.choice([Q.LILA, Q.VIOL, Q.ROSAP]))
        else:
            pt(img, x, y, Q.AMAR[2]); pt(img, x + 1, y, Q.AMAR[2]); pt(img, x, y - 1, Q.AMAR[3]); pt(img, x, y + 1, CESPED[1])
    for cx, cy, rx, ton in ((70, 240, 26, Q.BLAN), (330, 248, 30, Q.AMAR), (420, 226, 22, Q.LILA), (180, 256, 24, Q.ROSAP),
                            (40, 204, 16, Q.AMAR), (300, 196, 18, Q.BLAN)):          # manchas de flores silvestres
        for _ in range(int(rx * 1.1)):
            x, y = cx + R_.randint(-rx, rx), cy + R_.randint(-5, 5)
            if 0 <= x < ANCHO - 1 and P_PASTO + 10 < y < ALTO - 1:
                Q.sello(img, x, y, Q.S_CRUZ if R_.random() < 0.9 else Q.S_MARGA, ton[1:] + [ton[3]])
    for _ in range(130):                                      # hojas caídas, más cerca de los troncos
        x = int(R_.choice([R_.gauss(112, 60), R_.gauss(440, 40), R_.uniform(0, ANCHO)]))
        y = R_.randint(P_PASTO + 26, ALTO - 3)
        if 2 <= x < ANCHO - 3:
            c_ = R_.choice(tn("#e8b04a", "#d98a3e", "#f2c14e", "#c9773e", "#b85a34"))
            pt(img, x, y, c_); pt(img, x + 1, y, c_); pt(img, x + 2, y, c_); pt(img, x + 1, y - 1, c_)
            pt(img, x + 2, y + 1, mezclar(c_, (60, 30, 40, 255), 0.45))

    # --- el árbol viejo de la derecha (atrás del jazmín) y el gigante de la izquierda
    _tronco_viejo(img, 446, 206, 150, 40, [(440, 80, 380, 30, 9), (452, 70, 500, 20, 9), (444, 100, 372, 84, 6)], R_, sem=2)
    _follaje(img, _copa_vieja(R_, 430, 26, 96, 50, 60) + [(372, 84, 14, 11), (360, 70, 13, 10), (392, 92, 12, 9)], 8)
    _tronco_viejo(img, 104, 220, 176, 52,
                  [(92, 86, 20, 20, 12), (112, 70, 210, 22, 12), (120, 104, 262, 74, 9), (90, 120, 10, 96, 8),
                   (190, 40, 300, 46, 6)], R_, sem=1)
    cs = _copa_vieja(R_, 138, 10, 190, 52, 150)
    cs += [(c[0] + 250, c[1] + 76, c[2] * 0.8, c[3] * 0.8) for c in _copa_vieja(R_, 0, 0, 30, 12, 10)]
    cs += [(c[0] + 18, c[1] + 98, c[2] * 0.8, c[3] * 0.8) for c in _copa_vieja(R_, 0, 0, 26, 10, 8)]
    cs += [(c[0] + 300, c[1] + 44, c[2] * 0.8, c[3] * 0.8) for c in _copa_vieja(R_, 0, 0, 30, 12, 9)]
    _follaje(img, sorted(cs, key=lambda q: q[1]), 3)
    # ramitas que cuelgan del borde de la copa
    for bx, by, largo in ((224, 96, 12), (262, 90, 16), (284, 84, 10), (36, 112, 12), (190, 70, 10), (330, 60, 12),
                          (362, 96, 10), (398, 102, 14)):
        for i in range(largo):
            x_ = bx + round(math.sin(i / 3.0 + bx) * 1.2)
            pt(img, x_, by + i, HOJA[0])
            if i % 3 == 1:
                c_ = HOJA[3] if i % 2 else HOJA[2]
                pt(img, x_ - 1, by + i, c_); pt(img, x_ + 1, by + i + 1, c_); pt(img, x_ - 2, by + i + 1, HOJA[4] if i % 6 == 1 else c_)

    # --- rayos de sol que se filtran en diagonal (tono plano, borde granulado), y el polvo dorado
    for x0_, ancho_r, t in ((150, 24, 0.24), (196, 10, 0.18), (300, 30, 0.22), (352, 12, 0.18), (40, 16, 0.18)):
        d_ = (xx - x0_) - (yy - 60) * 0.55
        m = (d_ > 0) & (d_ < ancho_r) & (yy > 62 + (hh - 0.5) * 16) & (yy < 228 + (hh - 0.5) * 10)
        tinte(img, m, ORO_LUZ, t)
        tinte(img, (d_ > ancho_r * 0.3) & (d_ < ancho_r * 0.7) & m, ORO_LUZ, t * 0.7)
    for _ in range(60):
        x, y = R_.randint(120, 420), R_.randint(70, 210)
        pt(img, x, y, h("#fff1c1") if R_.random() < 0.5 else h("#f7d97e"))
    return img


def parque_frente():
    """Pastos y flores de adelante: tapan apenas la base de los sentados y cierran el cuadro."""
    img = capa()
    R_ = random.Random(8)
    verdes = [CESPED[0], CESPED[0], h("#2f4d3a"), CESPED[1]]
    for x in range(0, ANCHO):
        alto = 5 + round(2.5 * math.sin(x / 9.0) + 2 * math.sin(x / 3.7)) + R_.randint(0, 2)
        rc(img, x, ALTO - max(1, alto), x, ALTO - 1, CESPED[0])
    for _ in range(260):
        x = R_.randint(0, ANCHO - 1)
        centro = 160 < x < 320
        alto = R_.randint(5, 11) if centro else R_.randint(8, 22)
        inclina = R_.choice((-1, 0, 0, 1))
        c_ = R_.choice(verdes)
        for k in range(alto):
            x_ = x + (inclina * k) // 5
            pt(img, x_, ALTO - 1 - k, c_)
            if k < alto - 3:
                pt(img, x_ + 1, ALTO - 1 - k, c_)
        if R_.random() < 0.25:
            pt(img, x + (inclina * alto) // 5, ALTO - alto, CESPED[3])
    # matitas bajas justo delante de donde se sientan (fila 216)
    for cx in (186, 197, 208, 222, 238, 250, 262, 278, 292, 304):
        for k, alto in ((-2, 3), (-1, 5), (0, 4), (1, 6), (2, 3)):
            rc(img, cx + k, 220 - alto, cx + k, 220, CESPED[0] if k % 2 else CESPED[1])
        pt(img, cx + 1, 213, CESPED[3])
    # flores altas en las puntas
    for x, ton, alto in ((14, Q.BLAN, 20), (30, Q.AMAR, 15), (52, Q.LILA, 22), (78, Q.BLAN, 13), (104, Q.ROSAP, 17),
                         (130, Q.AMAR, 12), (350, Q.BLAN, 13), (376, Q.LILA, 18), (402, Q.AMAR, 22), (424, Q.BLAN, 16),
                         (446, Q.ROSAP, 21), (468, Q.AMAR, 14)):
        rc(img, x, ALTO - alto, x, ALTO - 1, h("#2f4d3a"))
        pt(img, x - 1, ALTO - alto // 2, CESPED[1]); pt(img, x - 2, ALTO - alto // 2 - 1, CESPED[1])
        Q.sello(img, x, ALTO - alto - 1, Q.S_MARGA if ton is Q.BLAN else Q.S_ROSA, ton)
    return img


# --- EL VESTIDOR v2: un rincón del cuarto de Rena (miel, rosa y lila; ropa por todos lados) -----
PLAC = tn("#c9a57c", "#f3e3c4", "#fff6e2")              # placard pintado de blanco tiza
PLAC_IN = tn("#7a5038", "#9a6a48", "#b98a5e")           # el fondo del placard, en sombra
TELA = tn("#f2dfb6", "#fbeccb", "#fff7e3", "#fffdf4")   # cortinas de voile


def _vestido(img, x, y0, largo, ton, ancho=13, estampado="liso", R_=None, mangas=False):
    """Vestido colgado de una percha. (x, y0) = el gancho; ton = (sombra, base, luz, brillo)."""
    lay = lienzo(img)
    cint = y0 + 4 + int(largo * 0.3)
    for y in range(y0 + 4, y0 + largo + 1):
        if y <= cint:
            t = (y - y0 - 4) / max(1, cint - y0 - 4)
            m = (ancho * 0.36) * (1 - t) + (ancho * 0.26) * t
        else:
            t = (y - cint) / max(1, y0 + largo - cint)
            m = ancho * 0.26 + (ancho * 0.5 - ancho * 0.26) * t ** 0.7
        m = round(m)
        rc(lay, x - m, y, x + m, y, ton[1])
        rc(lay, x - m, y, x - m + max(0, m // 3), y, ton[2])
        rc(lay, x + m - max(0, m // 3), y, x + m, y, ton[0])
        if y > cint and (x - m + 3) < x + m - 3:                       # pliegues de la pollera
            for k in range(-m + 3, m - 1, 4):
                pt(lay, x + k, y, ton[0] if (y + k) % 7 else ton[1])
    rc(lay, x - 2, cint, x + 2, cint, ton[0])                           # cintura
    pt(lay, x, y0 + 4, VACIO); pt(lay, x, y0 + 5, VACIO)                # escote
    if mangas:
        rc(lay, x - round(ancho * 0.36) - 2, y0 + 4, x - round(ancho * 0.36), y0 + 9, ton[1])
        rc(lay, x + round(ancho * 0.36), y0 + 4, x + round(ancho * 0.36) + 2, y0 + 9, ton[0])
    if estampado == "lunares":
        for yy_ in range(y0 + 7, y0 + largo - 1, 4):
            for xx_ in range(x - ancho // 2, x + ancho // 2 + 1, 4):
                if lay.getpixel((min(ANCHO - 1, max(0, xx_ + (yy_ // 4) % 2 * 2)), yy_))[3]:
                    pt(lay, xx_ + (yy_ // 4) % 2 * 2, yy_, Q.BLAN[2])
    elif estampado == "flores":
        for _ in range(largo // 3):
            fx, fy = x + R_.randint(-ancho // 2 + 1, ancho // 2 - 1), y0 + R_.randint(8, largo - 2)
            if lay.getpixel((max(0, min(ANCHO - 1, fx)), fy))[3]:
                pt(lay, fx, fy, Q.AMAR[2]); pt(lay, fx + 1, fy, Q.ROSA[1]); pt(lay, fx, fy + 1, Q.VERDE[1])
    elif estampado == "rayas":
        for yy_ in range(y0 + 6, y0 + largo, 3):
            for xx_ in range(x - ancho, x + ancho):
                if 0 <= xx_ < ANCHO and lay.getpixel((xx_, yy_))[3]:
                    pt(lay, xx_, yy_, Q.BLAN[2])
    elif estampado == "ruedo":
        for xx_ in range(x - ancho, x + ancho):
            for yy_ in (y0 + largo, y0 + largo - 1):
                if 0 <= xx_ < ANCHO and lay.getpixel((xx_, yy_))[3]:
                    pt(lay, xx_, yy_, Q.BLAN[2] if xx_ % 2 else ton[3])
    fijar(img, lay)
    # la percha
    for k in range(-4, 5):
        pt(img, x + k, y0 + 3 - (1 if abs(k) < 3 else 0), Q.MADERA[3])
    pt(img, x, y0 + 1, Q.HIERRO[2]); pt(img, x, y0, Q.HIERRO[2]); pt(img, x + 1, y0 - 1, Q.HIERRO[2])


def _dibujo(img, x0, y0, x1, y1, tipo, R_, cinta=None):
    """Una hoja con un dibujo de ella, pegada con cinta de papel."""
    lay = lienzo(img)
    bloque(lay, x0, y0, x1, y1, (Q.BLAN[0], Q.BLAN[2], Q.BLAN[3]))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    lapiz = h("#8a6450")
    if tipo == "flor":
        rc(lay, cx, cy, cx, y1 - 2, Q.VERDE[0])
        Q.sello(lay, cx, cy - 2, Q.S_MARGA, [Q.AMAR[0], Q.AMAR[1], Q.AMAR[2]])
        pt(lay, cx + 1, cy + 3, Q.VERDE[1]); pt(lay, cx + 2, cy + 2, Q.VERDE[1])
    elif tipo == "cara":
        ImageDraw.Draw(lay).ellipse([cx - 4, cy - 5, cx + 3, cy + 4], outline=lapiz)
        pt(lay, cx - 2, cy - 1, lapiz); pt(lay, cx + 1, cy - 1, lapiz); rc(lay, cx - 1, cy + 2, cx, cy + 2, Q.ROJO[1])
        rc(lay, cx - 5, cy - 6, cx + 4, cy - 5, Q.NARA[1]); rc(lay, cx - 5, cy - 4, cx - 5, cy + 5, Q.NARA[1]); rc(lay, cx + 4, cy - 4, cx + 4, cy + 5, Q.NARA[1])
    elif tipo == "paisaje":
        rc(lay, x0 + 2, y0 + 2, x1 - 2, cy, Q.CELE[2]); rc(lay, x0 + 2, cy + 1, x1 - 2, y1 - 2, Q.VERDE[2])
        rc(lay, x1 - 5, y0 + 3, x1 - 4, y0 + 4, Q.AMAR[1])
        Q.manchon(lay, [(x0 + 5, cy, 3)], Q.VERDE, None, sem=1)
    elif tipo == "abstracto":
        for _ in range(7):
            ax, ay = R_.randint(x0 + 2, x1 - 4), R_.randint(y0 + 2, y1 - 4)
            rc(lay, ax, ay, ax + R_.randint(1, 3), ay + R_.randint(1, 3), R_.choice([Q.ROSA[1], Q.AMAR[1], Q.CELE[1], Q.LILA[1], Q.CORAL[1]]))
    elif tipo == "manos":
        for k in range(4):
            rc(lay, x0 + 3 + k * 2, y0 + 3 + (k % 2), x0 + 3 + k * 2, cy + 1, lapiz)
        rc(lay, x0 + 3, cy + 1, x0 + 10, y1 - 3, Q.ROSAP[1]); ImageDraw.Draw(lay).rectangle([x0 + 3, cy + 1, x0 + 10, y1 - 3], outline=lapiz)
    elif tipo == "vestido":                  # un figurín
        rc(lay, cx, y0 + 3, cx, y0 + 5, lapiz)
        for k in range(8):
            rc(lay, cx - 1 - k // 2, y0 + 6 + k, cx + 1 + k // 2, y0 + 6 + k, Q.AMAR[1] if k < 3 else Q.AMAR[2])
        pt(lay, cx - 1, y1 - 3, lapiz); pt(lay, cx + 1, y1 - 3, lapiz)
    fijar(img, lay, h("#b08a6a"))
    c_ = cinta or R_.choice([Q.ROSA[2], Q.AMAR[2], Q.LILA[2], Q.CELE[2]])
    rc(img, cx - 2, y0 - 1, cx + 2, y0, c_)


def _poster_cine(lay, x0, y0, x1, y1):
    """Afiche de película genérico: noche, luna, dos siluetas y una tira de estrellas."""
    degrade_v(lay, x0, y0, x1, y1 - 10, [Q.VIOL[0], Q.VIOL[1], Q.LILA[1], Q.ROSAP[1], Q.NARA[2]])
    ImageDraw.Draw(lay).ellipse([x1 - 12, y0 + 4, x1 - 4, y0 + 12], fill=Q.AMAR[3])
    rc(lay, x0, y1 - 16, x1, y1 - 10, h("#3a2a4a"))
    for px_ in (x0 + 8, x0 + 13):
        rc(lay, px_, y1 - 24, px_ + 2, y1 - 16, h("#2e1f2e")); rc(lay, px_, y1 - 27, px_ + 2, y1 - 25, h("#2e1f2e"))
    rc(lay, x0, y1 - 9, x1, y1, Q.BLAN[2])
    rc(lay, x0 + 3, y1 - 7, x1 - 3, y1 - 6, Q.ROJO[1]); rc(lay, x0 + 7, y1 - 3, x1 - 7, y1 - 3, Q.TRONCO[1])
    for sx in range(x0 + 2, x1 - 1, 5):
        pt(lay, sx, y0 + 2, Q.AMAR[2])


def _poster_arte(lay, x0, y0, x1, y1):
    """Lámina de arte genérica: un campo con cielo arremolinado."""
    degrade_v(lay, x0, y0, x1, y1, [Q.VIOL[0], Q.CELE[0], Q.CELE[1], Q.AMAR[2], Q.AMAR[1], Q.OLIVA[1]])
    R_ = random.Random(x0)
    for _ in range(10):
        ax, ay = R_.randint(x0, x1 - 2), R_.randint(y0, (y0 + y1) // 2)
        rc(lay, ax, ay, ax + 2, ay, Q.CELE[2]); pt(lay, ax + 1, ay - 1, Q.AMAR[2])
    ImageDraw.Draw(lay).ellipse([x1 - 6, y0 + 2, x1 - 2, y0 + 6], fill=Q.AMAR[2])
    for sx in range(x0 + 1, x1, 3):
        pt(lay, sx, y1 - 2 - (sx % 2), Q.AMAR[3])


def _zapatos(img, x, y, tipo, ton):
    lay = lienzo(img)
    for dx in (0, 9):
        if tipo == "zapatilla":
            rc(lay, x + dx, y - 3, x + dx + 6, y - 1, ton[1]); rc(lay, x + dx, y - 5, x + dx + 3, y - 4, ton[1])
            rc(lay, x + dx, y, x + dx + 7, y, Q.BLAN[2]); pt(lay, x + dx + 4, y - 3, Q.BLAN[2]); pt(lay, x + dx + 1, y - 5, ton[2])
        elif tipo == "taco":
            rc(lay, x + dx + 2, y - 1, x + dx + 6, y, ton[1]); rc(lay, x + dx, y - 5, x + dx + 2, y - 2, ton[1]); rc(lay, x + dx, y - 1, x + dx, y, ton[0])
            pt(lay, x + dx + 1, y - 5, ton[2])
        else:
            rc(lay, x + dx, y, x + dx + 6, y, Q.MADERA[2]); rc(lay, x + dx + 1, y - 2, x + dx + 2, y - 1, ton[1]); rc(lay, x + dx + 4, y - 1, x + dx + 5, y - 1, ton[1])
    fijar(img, lay)


def vestidor_fondo():
    img = Image.new("RGBA", (ANCHO, ALTO), PARED)
    R_ = random.Random(52)
    # --- pared: empapelado miel a rayas anchas con ramitos, como el del cuarto
    for x in range(0, ANCHO, 24):
        rc(img, x, 0, x + 11, V_PISO - 1, h("#fbeaba"))
        rc(img, x, 0, x, V_PISO - 1, PARED_DIB)
    for j, y in enumerate(range(12, 186, 14)):
        for x in range(6 if j % 2 else 18, ANCHO, 24):
            Q.sello(img, x, y, [".b.", "bab", ".b.", ".g."], [Q.AMAR[1], h("#f0b6a0")])
    rc(img, 0, 0, ANCHO - 1, 1, M4); rc(img, 0, 2, ANCHO - 1, 2, M3); rc(img, 0, 3, ANCHO - 1, 3, PARED_SOMBRA)
    rc(img, 0, V_PISO - 12, ANCHO - 1, V_PISO - 12, PARED_SOMBRA)
    rc(img, 0, V_PISO - 11, ANCHO - 1, V_PISO - 11, Q.BLAN[3])
    rc(img, 0, V_PISO - 10, ANCHO - 1, V_PISO - 2, Q.BLAN[2])
    rc(img, 0, V_PISO - 4, ANCHO - 1, V_PISO - 3, Q.BLAN[1])
    rc(img, 0, V_PISO - 1, ANCHO - 1, V_PISO - 1, Q.BLAN[0])
    _piso_tablas(img, V_PISO, ALTO - 1)
    yy, xx, hh = _campo(img, 2)

    # --- la ventana con las cortinas de voile corridas: afuera cae la tarde
    wx0, wy0, wx1, wy1 = 270, 30, 454, 180
    lay = lienzo(img)
    bloque(lay, wx0, wy0, wx1, wy1, (Q.BLAN[0], Q.BLAN[2], Q.BLAN[3]))
    degrade_v(lay, wx0 + 4, wy0 + 4, wx1 - 4, wy1 - 4, tn("#f6c9a0", "#f7bfa0", "#f2b0a4", "#e6a4ac", "#d49cb4"))
    for mx in (wx0 + 62, wx0 + 122):
        rc(lay, mx, wy0 + 4, mx + 2, wy1 - 4, Q.BLAN[2])
    rc(lay, wx0 + 4, wy0 + 60, wx1 - 4, wy0 + 62, Q.BLAN[2])
    Q.manchon(lay, [(wx0 + 30, wy1 - 2, 30, 22), (wx0 + 80, wy1, 34, 16), (wx1 - 40, wy1 - 4, 40, 26)], tn("#b08a8a", "#c49a90", "#d8ac98"), None, grano=0.2, sem=3)
    lay2 = lienzo(img)
    lay2.alpha_composite(lay.crop((wx0, wy0, wx1 + 1, wy1 + 1)), (wx0, wy0))
    fijar(img, lay2)
    bloque(img, wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 4, (Q.BLAN[0], Q.BLAN[2], Q.BLAN[3]))
    rc(img, wx0 - 4, wy1 + 5, wx1 + 4, wy1 + 5, Q.CONT)
    # el voile: deja pasar la luz (aclara todo lo de atrás) y tiene pliegues verticales
    cort = (xx >= wx0 - 8) & (xx <= wx1 + 8) & (yy >= 24) & (yy <= 187 + ((xx // 4) % 2))
    tinte(img, cort, TELA[2], 0.5)
    for x in range(wx0 - 8, wx1 + 9):
        k = (x - wx0 + int(3 * math.sin(x / 9.0))) % 9
        if k in (0,):
            tinte(img, cort & (xx == x), (214, 170, 130), 0.3)
        elif k in (1, 2):
            tinte(img, cort & (xx == x), (230, 190, 150), 0.14)
        elif k in (5, 6):
            tinte(img, cort & (xx == x), (255, 255, 250), 0.5)
    for x in range(wx0 - 8, wx1 + 9, 2):                           # puntilla del ruedo
        pt(img, x, 186, TELA[3]); pt(img, x + 1, 188, TELA[1])
    rc(img, wx0 - 8, 24, wx0 - 8, 187, h("#d9b48a")); rc(img, wx1 + 8, 24, wx1 + 8, 187, h("#d9b48a"))
    lay = lienzo(img)
    rc(lay, wx0 - 14, 21, wx1 + 14, 22, Q.MADERA[2]); rc(lay, wx0 - 14, 21, wx1 + 14, 21, Q.MADERA[3])
    rc(lay, wx0 - 16, 20, wx0 - 15, 23, Q.AMAR[1]); rc(lay, wx1 + 15, 20, wx1 + 16, 23, Q.AMAR[1])
    fijar(img, lay)
    for x in range(wx0 - 6, wx1 + 8, 6):                           # argollas
        pt(img, x, 24, Q.AMAR[0]); pt(img, x, 25, Q.AMAR[1])
    # el resplandor de la ventana sobre la pared
    halo(img, 362, 104, 150, 120, (255, 226, 190), 0.1, 3, sem=4, zona=~cort & (yy < V_PISO))
    tinte(img, (yy >= V_PISO) & (np.abs(xx - 362 - (yy - V_PISO) * 0.3) < 96 + (yy - V_PISO)), (255, 230, 170), 0.16)

    # --- sus dibujos colgados de un hilo con brochecitos, arriba de la cortina
    for x in range(258, ANCHO):
        pt(img, x, 6 + round(2.5 * math.sin((x - 258) / 36.0 * math.pi) ** 2), Q.TRONCO[2])
    tipos = ["flor", "cara", "abstracto", "paisaje", "vestido", "manos", "flor", "abstracto", "cara", "paisaje"]
    for i, x in enumerate(range(264, 470, 21)):
        yb = 8 + round(2.5 * math.sin((x + 6 - 258) / 36.0 * math.pi) ** 2)
        _dibujo(img, x, yb, x + 12, yb + 11 + (i % 2) * 2, tipos[i], R_, cinta=Q.MADERA[3])

    # --- la columna de cuadros entre el espejo y la ventana: cine, arte y dibujos
    marco(img, 222, 24, 254, 70, (Q.HIERRO[0], Q.HIERRO[1], Q.HIERRO[2]), _poster_cine, grosor=1)
    # la claqueta, en una repisita
    lay = lienzo(img)
    bloque(lay, 222, 96, 256, 98, (Q.MADERA[1], Q.MADERA[2], Q.MADERA[3]))
    rc(lay, 226, 82, 246, 95, h("#3a2a30")); rc(lay, 226, 78, 246, 81, Q.BLAN[2])
    for k in range(226, 246, 5):
        rc(lay, k, 78, k + 2, 81, h("#3a2a30"))
    for y in (85, 88, 91):
        rc(lay, 228, y, 240, y, Q.BLAN[1])
    rc(lay, 242, 85, 244, 91, Q.BLAN[1])
    # un rollo de película y un baldecito de pochoclo
    ImageDraw.Draw(lay).ellipse([247, 86, 256, 95], fill=h("#5a4a50")); ImageDraw.Draw(lay).ellipse([250, 89, 253, 92], fill=Q.PIEDRA[1])
    fijar(img, lay)
    for a in range(0, 360, 60):
        pt(img, round(251.5 + math.cos(math.radians(a)) * 3.4), round(90.5 + math.sin(math.radians(a)) * 3.4), Q.PIEDRA[2])
    _dibujo(img, 222, 106, 238, 128, "cara", R_)
    _dibujo(img, 241, 112, 256, 132, "flor", R_)
    marco(img, 224, 138, 254, 162, (Q.AMAR[0], Q.AMAR[1], Q.AMAR[2]), _poster_arte)
    for i, x in enumerate((223, 235, 247)):                       # entradas de cine pinchadas
        bloque(img, x, 168 + i % 2 * 2, x + 9, 174 + i % 2 * 2, ((Q.ROSA, Q.AMAR, Q.CELE)[i][1], (Q.ROSA, Q.AMAR, Q.CELE)[i][2], (Q.ROSA, Q.AMAR, Q.CELE)[i][3]))
        pt(img, x + 4, 168 + i % 2 * 2, Q.ROJO[1]); rc(img, x + 2, 171 + i % 2 * 2, x + 7, 171 + i % 2 * 2, Q.TRONCO[2])
    # a la derecha de la ventana: una lámina y una tira de fotos de cabina
    marco(img, 464, 34, 479, 70, (Q.MADERA[1], Q.MADERA[2], Q.MADERA[3]), _poster_arte)
    lay = lienzo(img)
    rc(lay, 468, 84, 476, 128, Q.BLAN[2])
    for i, y in enumerate(range(86, 126, 10)):
        rc(lay, 469, y, 475, y + 7, (Q.ROSAP[1], Q.CELE[1], Q.AMAR[2], Q.LILA[1])[i])
        rc(lay, 471, y + 2, 473, y + 4, h("#e8b096")); rc(lay, 471, y + 1, 473, y + 1, Q.NARA[0]); rc(lay, 470, y + 5, 474, y + 7, Q.TRONCO[1])
    fijar(img, lay, h("#b08a6a"))
    pt(img, 472, 83, Q.ROJO[1])

    # --- el placard abierto, a la izquierda, lleno de ropa
    lay = lienzo(img)
    rc(lay, 0, 4, 53, 262, PLAC_IN[0])
    rc(lay, 0, 4, 49, 30, PLAC_IN[1])
    bloque(lay, 50, 4, 53, 262, PLAC)                              # el costado
    bloque(lay, 0, 26, 49, 28, PLAC)                               # estante de arriba
    bloque(lay, 0, 4, 53, 6, PLAC)
    bloque(lay, 0, 196, 49, 198, PLAC)                             # estante de los zapatos
    bloque(lay, 0, 228, 49, 230, PLAC)
    bloque(lay, 0, 259, 53, 262, PLAC)
    rc(lay, 0, 33, 49, 34, Q.AMAR[0]); rc(lay, 0, 33, 49, 33, Q.AMAR[2])          # el caño
    # cajas de sombreros y pulóveres doblados, arriba
    bloque(lay, 2, 12, 18, 25, (Q.ROSA[0], Q.ROSAP[1], Q.ROSAP[2]))
    for x in range(4, 18, 4):
        rc(lay, x, 13, x + 1, 24, Q.BLAN[2])
    rc(lay, 1, 10, 19, 12, Q.ROSA[1])
    for k, ton in enumerate((Q.AMAR, Q.CELE, Q.CORAL, Q.VERDE_C)):
        bloque(lay, 22, 22 - k * 4, 46, 25 - k * 4, (ton[0], ton[1], ton[2]))
    fijar(img, lay)
    prendas = [(3, 150, Q.LILA, "liso", False), (14, 104, Q.CELE, "rayas", False), (40, 138, Q.CORAL, "flores", True),
               (8, 96, Q.BLAN, "flores", False), (27, 128, Q.ROSA, "lunares", True), (19, 84, Q.VERDE_C, "liso", False),
               (35, 112, Q.AMAR, "ruedo", True)]
    for x, largo, ton, est, mg in prendas:
        _vestido(img, x, 35, largo, ton, ancho=21, estampado=est, R_=R_, mangas=mg)
    tinte(img, (xx < 50) & (yy > 34) & (yy < 60), (60, 30, 40), 0.18)              # sombra del estante sobre la ropa
    _zapatos(img, 3, 226, "taco", Q.ROJO); _zapatos(img, 24, 226, "zapatilla", Q.AMAR)
    _zapatos(img, 4, 257, "sandalia", Q.CORAL); _zapatos(img, 26, 257, "zapatilla", Q.BLAN)
    lay = lienzo(img)                                              # una cartera colgada del costado
    rc(lay, 34, 204, 46, 214, Q.MADERA[2]); rc(lay, 34, 204, 46, 205, Q.MADERA[3]); rc(lay, 39, 208, 41, 209, Q.AMAR[1])
    fijar(img, lay)

    # --- alfombra, silla con ropa, botas, cajas y zapatos por el piso
    _v_alfombra(img)
    lay = lienzo(img)
    for a in range(0, 360, 12):                                    # guarda de la alfombra
        Q.sello(lay, round(318 + math.cos(math.radians(a)) * 34), round(244 + math.sin(math.radians(a)) * 6), ["ba", "ab"], [Q.ROSA[1], Q.AMAR[1]])
    Q.sello(lay, 318, 244, Q.S_GIRASOL, Q.AMAR)
    img.alpha_composite(lay)
    _v_silla(img)
    _v_botas(img)
    lay = lienzo(img)                                              # cajas de sombreros apiladas, bajo la ventana
    bloque(lay, 340, 207, 370, 224, (Q.LILA[0], Q.LILA[1], Q.LILA[2]))
    rc(lay, 338, 204, 372, 208, Q.LILA[2]); rc(lay, 338, 208, 372, 208, Q.LILA[0])
    for x in range(343, 370, 5):
        rc(lay, x, 209, x + 1, 223, Q.BLAN[2])
    bloque(lay, 345, 192, 366, 203, (Q.AMAR[0], Q.AMAR[1], Q.AMAR[2]))
    rc(lay, 343, 189, 368, 192, Q.AMAR[2]); rc(lay, 354, 189, 356, 203, Q.ROSA[1])
    fijar(img, lay)
    lay = lienzo(img)                                              # sombrero de paja arriba de las cajas
    rc(lay, 346, 187, 366, 188, Q.AMAR[2]); rc(lay, 351, 182, 361, 186, Q.AMAR[2]); rc(lay, 351, 185, 361, 186, Q.ROJO[1]); rc(lay, 351, 182, 353, 184, Q.AMAR[3])
    fijar(img, lay)
    _zapatos(img, 268, 262, "zapatilla", Q.ROSA); _zapatos(img, 350, 262, "taco", Q.VIOL); _zapatos(img, 280, 232, "sandalia", Q.AMAR)
    lay = lienzo(img)                                              # una cartera en el piso
    rc(lay, 268, 226, 268 + 13, 238, Q.CORAL[1]); rc(lay, 268, 226, 281, 227, Q.CORAL[2]); rc(lay, 280, 228, 281, 238, Q.CORAL[0]); rc(lay, 273, 230, 276, 231, Q.AMAR[1])
    fijar(img, lay)
    for k in range(8):
        pt(img, 270 + k, 222 - round(3 * math.sin(k / 7.0 * math.pi)), Q.CORAL[0]); pt(img, 271 + k, 223 - round(3 * math.sin(k / 7.0 * math.pi)), Q.CORAL[0]) if k in (0, 7) else None

    # --- la cama, con almohadones y un vestido que no fue
    _v_cama(img)
    lay = lienzo(img)
    ImageDraw.Draw(lay).ellipse([434, 186, 450, 200], fill=Q.LILA[1]); ImageDraw.Draw(lay).ellipse([436, 187, 446, 196], fill=Q.LILA[2])
    Q.sello(lay, 442, 193, Q.S_CRUZ, Q.BLAN[1:] + [Q.BLAN[3]])
    fijar(img, lay)
    lay = lienzo(img)                                              # vestido estirado sobre el acolchado, cae por el frente
    ImageDraw.Draw(lay).polygon([(444, 203), (466, 202), (472, 216), (474, 236), (446, 238), (442, 216)], fill=Q.ROSA[1])
    ImageDraw.Draw(lay).polygon([(444, 203), (452, 203), (450, 216), (452, 237), (446, 238), (442, 216)], fill=Q.ROSA[2])
    rc(lay, 443, 215, 472, 216, Q.ROSA[0])
    for fx, fy in ((456, 208), (462, 211), (458, 222), (466, 226), (452, 230), (462, 232), (468, 220)):
        pt(lay, fx, fy, Q.BLAN[3]); pt(lay, fx + 1, fy, Q.AMAR[2])
    fijar(img, lay)

    # --- el espejo, con lo de enfrente reflejado y foquitos alrededor (espejo de camarín)
    _v_espejo(img)
    gx0, gy0, gx1, gy1 = ESPEJO_VIDRIO
    refl = lienzo(img)
    _poster_cine(refl, gx0 + 6, gy0 + 22, gx0 + 34, gy0 + 64)
    _poster_arte(refl, gx1 - 34, gy0 + 16, gx1 - 6, gy0 + 44)
    bloque(refl, gx1 - 30, gy0 + 54, gx1 - 10, gy0 + 80, (Q.BLAN[0], Q.BLAN[2], Q.BLAN[3]))
    Q.sello(refl, gx1 - 20, gy0 + 66, Q.S_GIRASOL, Q.AMAR)
    for x in range(gx0 + 4, gx0 + 40, 9):                          # ropa colgada, reflejada
        rc(refl, x, gy0 + 96, x + 6, gy0 + 150 + (x % 3) * 8, (Q.CELE[1], Q.CORAL[1], Q.AMAR[1], Q.LILA[1])[(x // 9) % 4])
    a = np.array(refl).astype(float)
    op = a[:, :, 3] > 0
    a[:, :, :3][op] = a[:, :, :3][op] * 0.42 + np.array([253, 244, 220]) * 0.58
    img.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    x0, y0, x1, y1 = ESPEJO_MARCO
    focos = [(x, y0 + 2) for x in range(x0 + 10, x1 - 4, 14)] + [(x0 + 2, y) for y in range(y0 + 16, y1 - 6, 16)] + \
            [(x1 - 3, y) for y in range(y0 + 16, y1 - 6, 16)]
    for i, (fx, fy) in enumerate(focos):
        halo(img, fx, fy, 6, 6, (255, 236, 170), 0.2, 2, sem=i)
        rc(img, fx, fy, fx + 1, fy + 1, Q.AMAR[3]); pt(img, fx, fy, Q.BLAN[3]); pt(img, fx + 1, fy + 2, Q.AMAR[1])
    lay = lienzo(img)                                              # un pañuelo y un collar colgados de la esquina
    for k in range(26):
        rc(lay, x1 - 8 + round(math.sin(k / 5.0) * 2), y0 + 4 + k, x1 - 3 + round(math.sin(k / 5.0) * 2), y0 + 4 + k, Q.ROSA[1] if k % 6 < 3 else Q.ROSA[2])
    fijar(img, lay)
    for k in range(14):
        pt(img, x0 + 4 + round(math.sin(k / 13.0 * math.pi) * 5), y0 + 4 + k, Q.AMAR[1] if k % 2 else Q.AMAR[2])
    # lucecitas de un lado a otro, arriba
    for x in range(54, 262):
        y = 5 + round(6 * math.sin((x - 54) / 208.0 * math.pi))
        pt(img, x, y, Q.TRONCO[1])
        if x % 13 == 5 and y < 13:
            halo(img, x, y + 3, 6, 6, (255, 236, 170), 0.2, 2, sem=x)
            rc(img, x, y + 1, x, y + 3, Q.AMAR[2]); pt(img, x, y + 3, Q.BLAN[3])
    return img


# =================================================================================
# PREVIEWS: encima va, en cajitas, lo que hoy dibuja el código
# =================================================================================
def col(r, g, b, a=1.0):
    return (round(r * 255), round(g * 255), round(b * 255), round(a * 255))


PIEL = col(0.98, 0.82, 0.7)
C_RENA, C_OCO, C_DUNA = col(0.93, 0.45, 0.62), col(0.36, 0.56, 0.9), col(0.62, 0.42, 0.24)


def _jazmin_sim(img, pos, escala=1.0, florero=True, abierto=0.5):
    d = ImageDraw.Draw(img)
    x, y = pos
    e = escala
    if florero:
        d.polygon([(x - 7, y), (x + 7, y), (x + 9, y + 14), (x + 5, y + 20), (x - 5, y + 20), (x - 9, y + 14)],
                  fill=(179, 217, 230, 255))
    caida = (1 - abierto) * 7
    punta = (x + caida * e, y + (-30 + caida * 0.6) * e)
    d.line([(x, y + 4 * e), (x + caida * 0.4 * e, y - 14 * e), punta], fill=col(0.3, 0.55, 0.3), width=2)
    d.polygon([(x, y - 8 * e), (x - 9 * e, y - 14 * e), (x - 2 * e, y - 12 * e)], fill=col(0.35, 0.62, 0.35))
    d.polygon([(x + e, y - 16 * e), (x + 9 * e, y - 21 * e), (x + 3 * e, y - 14 * e)], fill=col(0.35, 0.62, 0.35))
    for i in range(5):
        ang = (-math.pi / 2 + (i - 2) * 0.18) * (1 - abierto) + (-math.pi / 2 + i * math.tau / 5) * abierto
        largo = (7 + 2 * abierto) * e
        d.line([punta, (punta[0] + math.cos(ang) * largo, punta[1] + math.sin(ang) * largo)],
               fill=(255, 255, 247, 255), width=max(2, round((1.6 + 2 * abierto) * e)))
    E(d, round(punta[0]), round(punta[1]), 1, 1, col(1, 0.9, 0.55))


def _otro_sim(img, desde_oco):
    d = ImageDraw.Draw(img)
    cx, cy = CABEZA
    pelo = col(0.36, 0.22, 0.14) if desde_oco else col(0.2, 0.14, 0.1)
    if desde_oco:
        R(d, cx - 28, cy - 20, cx + 27, cy + 49, pelo)
    R(d, *CUERPO, C_RENA if desde_oco else C_OCO)
    R(d, 228, 96, 251, 105, PIEL)
    E(d, cx, cy, RADIO_CABEZA, RADIO_CABEZA, PIEL)
    R(d, cx - 26, cy - 28, cx + 25, cy - 15, pelo)
    for lado in (-1, 1):
        E(d, cx + 10 * lado, cy, 5, 5, BLANCO)
        E(d, cx + 10 * lado, cy + 2, 2, 2, col(0.15, 0.12, 0.1))
        linea(d, cx + 10 * lado - 5, cy - 8, cx + 10 * lado + 5, cy - 9, pelo)
    d.arc([cx - 6, cy + 4, cx + 6, cy + 16], 20, 160, fill=col(0.6, 0.25, 0.25))


def preview_mesa(pared, mesa, comidas):
    def mundo(desde_oco, bocados):
        m = capa(ANCHO, MUNDO_ALTO)
        pegar(m, pared)
        d = ImageDraw.Draw(m)
        mx = 388                                              # el mozo, pasando por atrás
        R(d, mx - 12, 100, mx + 11, 195, col(0.15, 0.15, 0.18))
        E(d, mx, 92, 10, 10, PIEL)
        R(d, mx + 8, 120, mx + 29, 123, col(0.95, 0.95, 0.95))
        _otro_sim(m, desde_oco)
        pegar(m, mesa, (0, MESA_Y0))
        # la comida, con los sprites sueltos, donde la pone el script
        lej = comidas["comida_ensalada_lejos" if desde_oco else "comida_milanesa_lejos"]
        pegar(m, lej, (PLATO_LEJOS[0] - 22, PLATO_LEJOS[1] - 11))
        if not desde_oco:
            for i in range(6):
                pegar(m, comidas["comida_papa_lejos"], (248 + i * 3, 203 + (i % 2) * 3))
        quedan = (5 if desde_oco else 10) - bocados
        if desde_oco:
            for i in range(quedan):
                pegar(m, comidas["comida_milanesa_bocado"], (PLATO[0] - 58 + i * 24, PLATO[1] - 16 + (i % 2) * 6))
            for i in range(6):
                pegar(m, comidas["comida_papa"], (PLATO[0] + 34 + i * 5, PLATO[1] + 2 + (i % 2) * 4))
        else:
            for i in range(quedan):
                a = i * 2.39
                r = 14.0 + (i % 4) * 11.0
                hoja = comidas[f"comida_lechuga_{i % 3 + 1}"]
                pegar(m, hoja, (round(PLATO[0] + math.cos(a) * r * 1.4) - 14, round(PLATO[1] + math.sin(a) * r * 0.5) - 10))
            for i in range(min(quedan, 3)):
                pegar(m, comidas["comida_tomate"], (PLATO[0] - 36 + i * 28, PLATO[1] - 11 + i * 4))
        _jazmin_sim(m, POS_JAZMIN, abierto=0.5)
        return m

    a = mundo(False, 2)
    b = mundo(True, 1)
    vistas = [a.crop((0, 0, ANCHO, ALTO)), a.crop((0, BAJADA, ANCHO, BAJADA + ALTO)),
              b.crop((0, 0, ANCHO, ALTO)), b.crop((0, BAJADA, ANCHO, BAJADA + ALTO))]
    hoja = Image.new("RGBA", (ANCHO * 2 * 2 + 24, ALTO * 2 * 2 + 24), h("#fff1c1"))
    for i, v in enumerate(vistas):
        v2 = v.resize((ANCHO * 2, ALTO * 2), Image.NEAREST)
        hoja.paste(v2, (8 + (i % 2) * (ANCHO * 2 + 8), 8 + (i // 2) * (ALTO * 2 + 8)))
    return hoja, a


def preview_vestidor(fondo):
    v = fondo.copy()
    d = ImageDraw.Draw(v)
    # Duna en la cama (cajitas del script)
    R(d, 410, 196, 427, 213, C_DUNA)
    R(d, 406, 186, 417, 197, mezclar(C_DUNA, (0, 0, 0, 255), 0.1))
    R(d, 408, 189, 409, 190, (0, 0, 0, 255))
    # Rena en el espejo: pollera y sweater, pelo suelto
    cx, cy = CENTRO_ESPEJO
    pelo = col(0.36, 0.22, 0.14)
    hx, hy = cx, cy - 62
    R(d, hx - 22, hy - 6, hx + 21, hy + 45, pelo)
    R(d, cx - 24, cy - 38, cx + 23, cy + 19, col(0.95, 0.8, 0.4))
    d.polygon([(cx - 24, cy + 20), (cx + 24, cy + 20), (cx + 32, cy + 60), (cx - 32, cy + 60)], fill=col(0.3, 0.3, 0.35))
    R(d, cx - 16, cy + 60, cx - 9, cy + 91, PIEL)
    R(d, cx + 8, cy + 60, cx + 15, cy + 91, PIEL)
    R(d, cx - 20, cy + 92, cx - 5, cy + 97, col(0.2, 0.15, 0.15))
    R(d, cx + 4, cy + 92, cx + 19, cy + 97, col(0.2, 0.15, 0.15))
    E(d, hx, hy, 20, 20, PIEL)
    R(d, hx - 20, hy - 22, hx + 19, hy - 11, pelo)
    E(d, hx - 7, hy + 2, 2, 2, col(0.2, 0.15, 0.15))
    E(d, hx + 7, hy + 2, 2, 2, col(0.2, 0.15, 0.15))
    # el panel de botones (aprox.)
    d.rectangle(V_UI, outline=h("#e07a7a"))
    for i in range(4):
        y = V_UI[1] + 18 + i * 24
        d.rectangle([V_UI[0] + 2, y, V_UI[2] - 30, y + 18], outline=h("#c98552"))
        R(d, V_UI[0] + 8, y + 7, V_UI[0] + 40, y + 10, M2)
        R(d, V_UI[0] + 70, y + 7, V_UI[0] + 130, y + 10, M1)
    R(d, V_UI[0] + 2, V_UI[1] + 4, V_UI[0] + 90, V_UI[1] + 10, h("#e07a7a"))
    d.rectangle([V_UI[0] + 2, V_UI[1] + 116, V_UI[0] + 60, V_UI[1] + 132], outline=M1, fill=C1)
    return v.resize((ANCHO * 2, ALTO * 2), Image.NEAREST)


def _sentado_sim(img, p, color, pelo, mira, pelo_largo):
    d = ImageDraw.Draw(img)
    x, y = p
    R(d, x - 14, y - 46, x + 13, y - 7, color)
    x0 = x - 14 if mira > 0 else x - 30
    R(d, x0, y - 10, x0 + 43, y + 1, mezclar(color, (0, 0, 0, 255), 0.3))
    E(d, x, y - 58, 13, 13, PIEL)
    R(d, x - 13, y - 72, x + 12, y - 65, pelo)
    if pelo_largo:
        x1 = x - 13 * mira - (6 if mira > 0 else 0)
        R(d, x1, y - 68, x1 + 7, y - 39, pelo)
    E(d, x + 6 * mira, y - 60, 1, 1, col(0.15, 0.1, 0.1))


def preview_parque(fondo, frente, hojas):
    v = fondo.copy()
    _sentado_sim(v, SENTADA_RENA, C_RENA, col(0.36, 0.22, 0.14), 1, True)
    _sentado_sim(v, SENTADO_OCO, C_OCO, col(0.2, 0.14, 0.1), -1, False)
    pegar(v, frente)
    azar = random.Random(4)
    for i in range(10):
        f, k = azar.randrange(3), azar.randrange(4)
        pegar(v, hojas.crop((k * 7, f * 7, k * 7 + 7, f * 7 + 7)), (azar.randrange(0, 470), azar.randrange(0, 200)))
    _jazmin_sim(v, P_JAZMIN, escala=1.4, florero=False, abierto=0.12)
    return v.resize((ANCHO * 2, ALTO * 2), Image.NEAREST)


def main():
    CENA.mkdir(parents=True, exist_ok=True)
    SUENO.mkdir(parents=True, exist_ok=True)
    que = sys.argv[1] if len(sys.argv) > 1 else "todo"
    if que in ("todo", "mesa"):
        pared, mesa, comidas = mesa_pared(), mesa_mesa(), comida()
        pared.save(CENA / "mesa_pared.png")
        mesa_silla(pared).save(CENA / "mesa_silla.png")
        mesa.save(CENA / "mesa_mesa.png")
        fondo = capa(ANCHO, MUNDO_ALTO)
        pegar(fondo, pared)
        pegar(fondo, mesa, (0, MESA_Y0))
        fondo.save(CENA / "mesa_fondo.png")
        for nombre, im in comidas.items():
            im.save(CENA / f"{nombre}.png")
        hoja, _ = preview_mesa(pared, mesa, comidas)
        hoja.save(CENA / "preview_mesa.png")
    if que in ("todo", "vestidor"):
        fondo = vestidor_fondo()
        fondo.save(CENA / "vestidor_fondo.png")
        preview_vestidor(fondo).save(CENA / "preview_vestidor.png")
    if que in ("todo", "parque"):
        fondo, frente, hojas = parque_fondo(), parque_frente(), hoja_cae()
        fondo.save(SUENO / "parque_fondo.png")
        caja = frente.getbbox()
        frente.crop(caja).save(SUENO / "parque_frente.png")
        print("parque_frente.png va en", caja[:2])
        hojas.save(SUENO / "hoja_cae.png")
        preview_parque(fondo, frente, hojas).save(SUENO / "preview_parque.png")


if __name__ == "__main__":
    main()
