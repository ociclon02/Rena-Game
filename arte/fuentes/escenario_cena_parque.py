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
from escenario_cuarto import (  # noqa: E402
    A0, A1, A2, A3, BARRO, BARRO2, C1, C2, C3, M1, M2, M3, M4, NAR, OSC, P, PARED, PARED_DIB,
    PARED_SOMBRA, PISO, PISO_B, PISO_JUNTA, PISO_LUZ, R, R1, R2, R3, SOL, SOMBRA, TINTA, V1, V2, V3,
    VACIO, contornear, h, mezclar, pegar, tenir,
)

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


def mesa_pared():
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


def mesa_mesa():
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
    return img.crop((0, MESA_Y0, ANCHO, MUNDO_ALTO))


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


def vestidor_fondo():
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


def parque_fondo():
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


def parque_frente():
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
