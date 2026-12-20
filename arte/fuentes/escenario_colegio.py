#!/usr/bin/env python3
"""El colegio de Lote 20 (Chaco) a la siesta: el patio con la galería y el aula de las mujeres.

Genera en arte/escenarios/chaco/:
  colegio_patio.png            el frente con la galería, las puertas de las aulas y el patio (480x270)
  colegio_aula.png             el aula de las mujeres hecha dormitorio (480x270)
  capas/colegio_*.png          columnas (con la guirnalda), mesa del truco, mástil y paraíso (tapan personajes)
  aula_ventilador.png          ventilador de techo, 3 cuadros de 40x40
  cartas.png                   baraja española, 9 cuadros de 24x36
  posiciones.json              se le AGREGAN las claves "patio" y "aula" (lo demás no se toca)
  preview_colegio.png          las dos salas lado a lado, x2, con las capas y rectángulos de 24x48
  preview_cartas_x6.png        las cartas ampliadas

Mismo mundo que las calles (escenario_chaco.py) y la cocina (escenario_cocina.py): se reusan sus
paletas y utilidades. Siesta, 14 h: sol blanco afuera, sombra tibia bajo la galería, penumbra en el aula.

Uso:  python3 arte/fuentes/escenario_colegio.py
"""
from pathlib import Path
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenario_chaco as CH                                           # noqa: E402
from escenario_cocina import (                                         # noqa: E402
    c, tn, P, rect, linea, capa, pegar, contornear, con_borde, hsh, ruido, elipse, mezclar, ladrillos,
    lata_planta, componer, cuadro,
    CONT, TIERRA, LADR, CHAPA, OXIDO, CEMENTO, CAL, CELE, SECO, VERDE, PAJA, MADERA, PALO, HIERRO, ROJO, AZUL,
    AMAR, ROSA, NEGRO, PG, HULE, BRONCE, ALU, PIZ, BALD_R, BALD_C, IND)

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "chaco"
W, H = 480, 270

# ----------------------------------------------------------------------------- el patio: medidas
ALERO_Y = 44                     # canto del techo de la galería
PARED_Y = 120                    # donde la pared toca el piso
GAL_Y = 178                      # borde de adelante de la galería (cordón)
SOMBRA_Y = 170                   # hasta dónde llega la sombra del techo
COLUMNAS = [26, 114, 202, 290, 378, 466]
PUERTA_M, PUERTA_V = 170, 400
VENTANA_M = (208, 64, 250, 100)
MESA_T = (294, 146, 354, 163)    # tablero de la mesa del truco
ASIENTOS = [(307, 158), (324, 158), (341, 158)]
MASTIL = (90, 207)               # pie del palo (centro del cantero); el frente del cantero llega a y=218
ARBOL = (418, 250)
PORTON = (188, 216)              # hueco del tapial de la izquierda (y0, y1)
LIM_PATIO = [10, 124, 460, 136]

# ----------------------------------------------------------------------------- el aula: medidas
PISO_A = 100
PIZARRON = (104, 24, 268, 72)
VENT_A = (330, 20, 402, 70)
VENTILADOR = (276, 2)
COLCH_RENA = (300, 200)
PUERTA_A = (26, 56)              # hueco de la puerta en la pared de abajo
LIM_AULA = [10, 114, 460, 148]

OCRE = tn("#d2a45c", "#ecc680", "#f6dba0", "#fdecc0")                  # el amarillo de la escuela (como en la calle)
PVERDE = tn("#4e6a50", "#6c8a68", "#94ac8c", "#b4c8a8")                # puertas: verde inglés gastado
PIEL = tn("#d4a084", "#e8b096", "#f6d3b8")                             # porteñas: piel clara
PELOS = {"castaño": tn("#4a2f2a", "#6b3e2e", "#9c5b3a"), "rubio": tn("#a8843e", "#d2b458", "#ecd68a"),
         "negro": tn("#1e1616", "#3a2a2a", "#5a4640")}
VIOLETA = tn("#6a4a8a", "#9070b0", "#b8a0d0")
NARANJA = tn("#c8642a", "#e8894a", "#f6b47c")
TURQ = tn("#2f7a78", "#4aa8a0", "#8ad0c4")
GRISM = tn("#5a6470", "#7c8894", "#a4b0b8")
SOMBRA = (94, 66, 86)                                                  # sombra tibia, violácea
PAPEL = c("#fbf6e6")
PAPEL_S = c("#e2dac4")
TINTA = c("#2e2a3a")


# ----------------------------------------------------------------------------- utilidades propias
def sello(img, L, col=CONT):
    """Contornea la capa y la estampa."""
    img.alpha_composite(contornear(L, col))


def borrar(L, x, y):
    if 0 <= x < L.width and 0 <= y < L.height:
        L.putpixel((int(x), int(y)), (0, 0, 0, 0))


LET = {
    "A": ["111", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["111", "100", "100", "100", "111"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["111", "100", "101", "101", "111"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "111"],
    "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"],
    "O": ["111", "101", "101", "101", "111"], "P": ["111", "101", "111", "100", "100"],
    "Q": ["111", "101", "101", "111", "001"], "R": ["110", "101", "110", "101", "101"],
    "S": ["111", "100", "111", "001", "111"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "011", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
    ":": ["0", "1", "0", "1", "0"], ".": ["0", "0", "0", "0", "1"], "-": ["00", "00", "11", "00", "00"],
    " ": ["00"] * 5,
}


def texto(img, x, y, txt, col):
    for ch in txt:
        g = LET[ch]
        for j, fila in enumerate(g):
            for i, b in enumerate(fila):
                if b == "1":
                    P(img, x + i, y + j, col)
        x += len(g[0]) + 1
    return x


def ancho(txt):
    return sum(len(LET[ch][0]) + 1 for ch in txt) - 1


def sombrear(img, mascara, f=0.24, col=SOMBRA):
    return mezclar(img, mascara, col, f)


def sombrear_capa(im, esquina, f=0.24, y_lim=SOMBRA_Y):
    """A las capas del patio les toca la misma sombra de la galería que al fondo."""
    a = np.array(im)
    yy = np.mgrid[0:im.height, 0:im.width][0] + esquina[1]
    return mezclar(im, (a[:, :, 3] > 0) & (yy < y_lim), SOMBRA, f)


def recortar(L, orden):
    caja = L.getbbox()
    return L.crop(caja), (caja[0], caja[1]), orden


# ============================================================================= PATIO: EL EDIFICIO
def techo(img, R):
    """La chapa de la galería vista de arriba, con lo que quedó tirado, y la canaleta."""
    L = capa()
    CH.techo_chapa(L, -40, W + 40, 0, 40, sem=41, oxido=0.24, cosas=True, R=R)
    img.alpha_composite(L)
    L = capa()                                                       # la pelota que nadie fue a buscar
    elipse(L, 331.5, 22.5, 3.5, 3.5, c("#f0e8d4"))
    for q in ((330, 21), (333, 23), (331, 24), (332, 20)):
        P(L, *q, c("#5a4a4a"))
    P(L, 329, 20, c("#ffffff"))
    elipse(L, 72.5, 15.5, 3, 2, c("#d8703a"))                         # y otra, desinflada
    P(L, 71, 15, c("#f0a060"))
    rect(L, 196, 27, 201, 28, c("#e8e0d0"))                           # una zapatilla
    rect(L, 196, 29, 202, 29, c("#b84a4a"))
    sello(img, L)
    rect(img, 0, 41, W - 1, 44, CHAPA[1])                             # canaleta
    rect(img, 0, 41, W - 1, 41, CHAPA[3])
    rect(img, 0, 44, W - 1, 44, CONT)
    for x in range(W):
        if hsh(x // 3, 0, 77) % 5 == 0:
            P(img, x, 42, OXIDO[1])
            P(img, x, 43, OXIDO[0])
        elif hsh(x // 5, 1, 78) % 4 == 0:
            P(img, x, 43, CHAPA[0])
    for x in range(14, W, 44):
        rect(img, x, 41, x, 43, CHAPA[0])


def pared_patio(img, R):
    """Revoque pintado de ocre con zócalo celeste: pintura vieja, humedad del alero y de los cimientos."""
    n = ruido(W, H, 26, 71)
    n2 = ruido(W, H, 9, 72)
    for y in range(ALERO_Y + 1, PARED_Y):
        for x in range(W):
            v = n[y, x] * 0.7 + n2[y, x] * 0.3
            if y < 100:
                col = OCRE[2] if v < 0.56 else OCRE[1]
                if v < 0.3:
                    col = OCRE[3]
                if y < 48 or (y < 68 and n2[y, x] + (68 - y) * 0.018 > 0.9):   # humedad que baja del alero
                    col = c("#c0a060")
                    if hsh(x, y, 9) % 6 == 0:
                        col = c("#8e8a54")
                elif y < 74 and n2[y, x] + (74 - y) * 0.012 > 0.82:
                    col = OCRE[0]
                if y in (97, 98):                                      # guarda
                    col = CELE[2] if hsh(x // 4, y, 3) % 9 else OCRE[1]
            else:
                col = CELE[1] if v < 0.62 else CELE[0]
                if v < 0.28:
                    col = CELE[2]
                if y == 100:
                    col = CELE[0]
                sal = n2[y, x] + (y - 100) * 0.022
                if sal > 0.98:                                         # salitre y revoque inflado abajo
                    col = CAL[1] if hsh(x, y, 4) % 3 else CEMENTO[1]
                elif sal > 0.9 and (x + y) % 2:
                    col = c("#5c8ea4")
                if y >= 117 and hsh(x, y, 6) % 3 == 0:
                    col = c("#b98a64")                                 # tierra salpicada
            P(img, x, y, col)
    for k in range(20):                                              # chorreaduras de óxido de la canaleta
        x = 6 + hsh(k, 3, 44) % 468
        largo = 6 + hsh(k, 5, 45) % 26
        for j in range(largo):
            if hsh(x, j, 3) % 5:
                P(img, x, 45 + j, c("#b88a50") if j > largo // 2 else c("#a67844"))
    # descascarados: se ve el revoque y el ladrillo
    L = capa()
    ladrillos(L, 0, ALERO_Y + 1, W - 1, PARED_Y - 1,
              tonos=tn("#8c4a2e", "#b06238", "#c87a4a", "#dc9a6c", "#e8b48c"), junta=c("#d8c4a4"))
    la = np.array(L)
    a = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    zona = (yy > ALERO_Y) & (yy < PARED_Y)
    for (cx, cy, rx, ry) in ((100, 72, 9, 8), (304, 92, 12, 6), (447, 56, 10, 6), (238, 53, 9, 4), (12, 86, 7, 9),
                             (366, 112, 10, 5), (140, 112, 7, 4), (62, 114, 8, 4)):
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n2 - 0.5) * 1.3
        a[(d < 1.45) & zona] = CEMENTO[2]
        a[(d < 1.3) & zona & ((xx + yy) % 3 == 0)] = CEMENTO[1]
        a[(d < 0.85) & zona] = la[(d < 0.85) & zona]
    img.paste(Image.fromarray(a, "RGBA"))
    # bajada de la canaleta
    L = capa()
    rect(L, 147, 45, 149, 113, CHAPA[2])
    rect(L, 147, 45, 147, 113, CHAPA[3])
    rect(L, 149, 45, 149, 113, CHAPA[0])
    rect(L, 147, 114, 152, 116, CHAPA[1])
    for y in (58, 84, 106):
        rect(L, 146, y, 150, y, CHAPA[0])
    for y in range(60, 112, 7):
        P(L, 148, y + hsh(y, 1, 5) % 3, OXIDO[1])
    sello(img, L)
    for j in range(4):
        P(img, 152 + j % 2, 117 + j % 3, c("#5c8ea4"))


def piso_galeria(img):
    """Baldosa calcárea colorada y crema en damero, gastada por cuarenta años de recreos."""
    n = ruido(W, H, 30, 81)
    n2 = ruido(W, H, 7, 82)
    TW, TH = 12, 8
    for y in range(PARED_Y, GAL_Y - 2):
        for x in range(W):
            tx, ty = x // TW, (y - PARED_Y) // TH
            lx, ly = x % TW, (y - PARED_Y) % TH
            roja = (tx + ty) % 2 == 0
            ton = BALD_R if roja else BALD_C
            h = hsh(tx, ty, 33) % 100
            k = 2 if h < 60 else 1 if h < 86 else 3
            col = ton[k]
            g = hsh(x, y, 5) % 31
            if g < 3:
                col = ton[max(0, k - 1)]
            elif g < 5:
                col = ton[min(3, k + 1)]
            falta = h < 4
            if falta:                                                  # baldosa que falta: carpeta de cemento
                col = CEMENTO[2] if hsh(x, y, 3) % 4 else CEMENTO[1]
            if lx == 0 or ly == 0:
                col = ton[min(3, k + 1)] if not falta else CEMENTO[1]
            if lx == TW - 1 or ly == TH - 1:
                col = c("#8a6a54") if hsh(x, y, 8) % 6 else c("#6e5444")
            elif not falta:
                if n2[y, x] > 0.72 and (x + y) % 2:
                    col = c("#dcbc98") if roja else ton[3]             # gastada
                if h % 13 == 0 and (lx - 1) == (ly * 2 + h % 5) % 11:
                    col = c("#6e5444")                                 # rajadura
                if h % 17 == 3 and lx >= 8 and ly >= 5 and (lx - 8) + (ly - 5) >= 4:
                    col = c("#6e5444")                                 # esquina saltada
            if y > 148 and n[y, x] + (y - 148) * 0.012 > 0.8 and hsh(x, y, 2) % 3 == 0 and lx != TW - 1:
                col = TIERRA[2] if hsh(x, y, 4) % 2 else TIERRA[1]     # tierra que entra del patio
            P(img, x, y, col)
    for x in range(W):                                               # el cordón de cemento
        roto = hsh(x // 5, 9, 12) % 13 == 0
        P(img, x, GAL_Y - 2, CEMENTO[3] if not roto else CEMENTO[1])
        P(img, x, GAL_Y - 1, CEMENTO[2] if hsh(x, 1, 4) % 7 else CEMENTO[1])
        P(img, x, GAL_Y, CEMENTO[0] if not roto else c("#a8744c"))
    yy, xx = np.mgrid[0:H, 0:W]                                      # agua frente al bebedero y la canilla
    m = np.zeros((H, W), bool)
    for (cx, cy, rx, ry) in ((271, 130, 19, 3.5), (135, 127, 9, 2.6), (150, 122, 5, 2)):
        m |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n2 - 0.5) * 0.7 < 0.85
    img.paste(mezclar(img, m & (yy >= PARED_Y + 1), (96, 110, 124), 0.3))


def puerta_aula(img, cx, toalla=False):
    x0, x1, y0, y1 = cx - 12, cx + 11, 76, PARED_Y - 1
    t = PVERDE
    L = capa()
    rect(L, x0 - 2, y0 - 2, x1 + 2, y1, MADERA[2])                    # marco
    rect(L, x0 - 2, y0 - 2, x1 + 2, y0 - 2, MADERA[3])
    rect(L, x1 + 2, y0 - 2, x1 + 2, y1, MADERA[1])
    rect(L, x0, y0, x1, y0 + 6, c("#3e4a52"))                         # banderola de vidrio
    rect(L, cx - 1, y0, cx, y0 + 6, MADERA[2])
    for (dx, dy) in ((2, 1), (3, 2), (4, 3), (15, 1), (16, 2), (19, 4)):
        P(L, x0 + dx, y0 + dy, c("#7a8e98"))
    rect(L, x0, y0 + 7, x1, y0 + 7, MADERA[1])
    rect(L, x0, y0 + 8, x1, y1, t[1])                                 # la hoja
    rect(L, x0, y0 + 8, x0, y1, t[2])
    rect(L, x1, y0 + 8, x1, y1, t[0])
    for (ya, yb) in ((y0 + 11, y0 + 23), (y0 + 27, y1 - 4)):          # dos tableros
        rect(L, x0 + 3, ya, x1 - 3, yb, t[0])
        rect(L, x0 + 4, ya + 1, x1 - 3, yb, t[1])
        rect(L, x0 + 4, yb, x1 - 3, yb, t[2])
        rect(L, x1 - 3, ya + 1, x1 - 3, yb, t[2])
    for k in range(26):                                              # pintura saltada y patadas abajo
        x = x0 + 1 + hsh(k, cx, 5) % 22
        y = y0 + 9 + hsh(k, cx, 6) % 34
        if y > y1 - 9 or k % 4 == 0:
            P(L, x, y, PALO[2] if k % 3 else PALO[1])
    rect(L, x0 + 1, y1 - 1, x1 - 1, y1, PALO[1] if cx % 2 else t[0])
    rect(L, x1 - 3, y0 + 24, x1 - 2, y0 + 26, BRONCE[1])              # picaporte
    P(L, x1 - 4, y0 + 24, BRONCE[2])
    P(L, x1 - 3, y0 + 28, NEGRO)
    sello(img, L)
    rect(img, x0 - 3, PARED_Y, x1 + 3, PARED_Y + 1, CEMENTO[3])        # umbral
    rect(img, x0 - 3, PARED_Y + 2, x1 + 3, PARED_Y + 2, CEMENTO[0])
    if toalla:                                                       # una toalla colgada del picaporte
        L = capa()
        rect(L, x1 - 6, y0 + 25, x1 - 1, y0 + 38, NARANJA[1])
        rect(L, x1 - 6, y0 + 25, x1 - 6, y0 + 38, NARANJA[2])
        for y in (y0 + 29, y0 + 34):
            rect(L, x1 - 6, y, x1 - 1, y, CAL[3])
        rect(L, x1 - 3, y0 + 26, x1 - 3, y0 + 38, NARANJA[0])
        sello(img, L)


def cartel(img, x, y, txt, tinta, dib):
    """Hoja de carpeta pegada con cinta, escrita con fibrón."""
    w = ancho(txt) + 7
    L = capa()
    rect(L, x, y, x + w - 1, y + 10, PAPEL)
    rect(L, x, y + 10, x + w - 1, y + 10, PAPEL_S)
    rect(L, x + w - 1, y + 1, x + w - 1, y + 10, PAPEL_S)
    texto(L, x + 3, y + 2, txt, tinta)
    for i in range(3, w - 4):                                         # subrayado a pulso
        if hsh(i, y, 2) % 7:
            P(L, x + i, y + 8 + (1 if i > w // 2 else 0), tinta if i % 5 else PAPEL)
    P(L, x + w - 2, y + 9, PAPEL_S)                                   # punta doblada
    P(L, x + w - 1, y + 10, (0, 0, 0, 0))
    borrar(L, x + w - 1, y + 10)
    if dib == "flor":
        P(L, x + w - 3, y + 2, ROSA[1])
        P(L, x + w - 4, y + 3, ROSA[1])
        P(L, x + w - 2, y + 3, ROSA[1])
        P(L, x + w - 3, y + 4, ROSA[1])
        P(L, x + w - 3, y + 3, AMAR[1])
    sello(img, L)
    for (cx, cy) in ((x, y), (x + w - 2, y), (x + 1, y + 9)):          # cintas
        rect(img, cx - 1, cy - 1, cx + 1, cy, c("#e6d488"))
        P(img, cx + 1, cy, c("#cdb860"))


def persiana(L, x0, y0, x1, y1, abierta=0, sem=0):
    """Persiana de enrollar de plástico beige, sucia; abajo puede quedar una rendija a oscuras."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y > y1 - abierta:
                col = c("#3a3038") if hsh(x // 3, y, sem) % 5 else c("#54464e")
            else:
                col = c("#eadfb8") if (y - y0) % 3 == 0 else c("#d8ca9e") if (y - y0) % 3 == 1 else c("#a8966e")
                if hsh(x // 6, (y - y0) // 3, sem + 2) % 9 == 0 and (y - y0) % 3 != 2:
                    col = c("#c6b68a")
            P(L, x, y, col)
    if abierta:
        rect(L, x0, y1 - abierta, x1, y1 - abierta, c("#a89870"))


def ventana_reja(img, x0, y0, x1, y1, abierta=0, sem=0):
    L = capa()
    rect(L, x0 - 3, y0 - 3, x1 + 3, y1 + 2, CAL[2])                   # marco de revoque blanco
    rect(L, x0 - 3, y0 - 3, x1 + 3, y0 - 3, CAL[3])
    rect(L, x0 - 3, y1 + 2, x1 + 3, y1 + 2, CAL[0])
    rect(L, x0 - 1, y0 - 1, x1 + 1, y1, MADERA[1])
    persiana(L, x0, y0, x1, y1, abierta, sem)
    rect(L, x0 - 5, y1 + 3, x1 + 5, y1 + 4, CEMENTO[3])               # alféizar
    rect(L, x0 - 5, y1 + 5, x1 + 5, y1 + 5, CEMENTO[1])
    sello(img, L)
    for x in range(x0 + 3, x1, 6):                                   # la reja
        rect(img, x, y0 - 1, x, y1 + 2, HIERRO[2])
        for y in range(y0, y1, 4):
            if hsh(x, y, sem) % 3 == 0:
                P(img, x, y, OXIDO[1])
    for y in (y0 + 8, y1 - 8):
        rect(img, x0 - 1, y, x1 + 1, y, HIERRO[1])
        for x in range(x0 + 3, x1, 6):
            P(img, x, y, HIERRO[0])


def toalla_colgada(img, x, y, ton, ancho_=7, largo=15, rayas=None):
    L = capa()
    rect(L, x, y - 1, x + ancho_ - 1, y + largo, ton[1])
    rect(L, x, y - 1, x + ancho_ - 1, y, ton[2])
    rect(L, x, y - 1, x, y + largo, ton[2])
    rect(L, x + ancho_ // 2 + 1, y + 2, x + ancho_ // 2 + 1, y + largo, ton[0])     # pliegue
    if rayas:
        for yy_ in (y + 3, y + largo - 3):
            rect(L, x, yy_, x + ancho_ - 1, yy_, rayas)
    for i in range(0, ancho_, 2):
        P(L, x + i, y + largo + 1, ton[1])                             # flecos
    sello(img, L)


def mochila_colgada(img, x, y, ton):
    L = capa()
    rect(L, x + 2, y - 4, x + 2, y, NEGRO)
    rect(L, x + 6, y - 4, x + 6, y, NEGRO)
    rect(L, x, y, x + 8, y + 10, ton[1])
    rect(L, x, y, x + 8, y + 1, ton[2])
    rect(L, x + 8, y + 1, x + 8, y + 10, ton[0])
    rect(L, x + 2, y + 5, x + 6, y + 9, ton[0])                       # bolsillo
    rect(L, x + 2, y + 5, x + 6, y + 5, ton[2])
    P(L, x + 4, y + 7, AMAR[1])
    P(L, x + 1, y + 3, CAL[3])                                        # un pin
    borrar(L, x, y)
    borrar(L, x + 8, y)
    sello(img, L)


def bebedero(img):
    x0, x1 = 256, 286
    L = capa()
    for y in range(90, 104):                                         # frente de azulejos en la pared
        for x in range(x0, x1 + 1):
            tx, ty = (x - x0) // 4, (y - 90) // 4
            col = CELE[2] if hsh(tx, ty, 90) % 5 else CAL[3]
            if (x - x0) % 4 == 0 and (y - 90) % 4 == 0:
                col = CELE[3]
            if (x - x0) % 4 == 3 or (y - 90) % 4 == 3:
                col = CAL[1]
            if hsh(tx, ty, 91) % 9 == 0:
                col = CEMENTO[1] if (x + y) % 2 else CEMENTO[0]        # azulejo que falta
            P(L, x, y, col)
    rect(L, x0 - 1, 104, x1 + 1, 108, CAL[2])                         # el borde de la pileta
    rect(L, x0 - 1, 104, x1 + 1, 104, CAL[3])
    rect(L, x0 + 2, 105, x1 - 2, 107, c("#6e8e98"))                   # el agua de adentro
    rect(L, x0 + 2, 105, x1 - 2, 105, c("#4e6e7c"))
    for x in (x0 + 8, x0 + 17, x1 - 5):
        P(L, x, 106, c("#c8e4ea"))
        P(L, x + 1, 107, c("#a8ccd4"))
    for y in range(109, 126):                                        # el frente
        for x in range(x0 - 1, x1 + 2):
            tx, ty = (x - x0 + 1) // 4, (y - 109) // 4
            col = CELE[1] if hsh(tx, ty, 92) % 6 else CAL[2]
            if ty == 0:
                col = AZUL[1] if tx % 2 else CAL[2]                    # guarda
            if (x - x0 + 1) % 4 == 3 or (y - 109) % 4 == 3:
                col = CAL[1]
            elif (x - x0 + 1) % 4 == 0 and (y - 109) % 4 == 0:
                col = CELE[3]
            if hsh(tx, ty, 93) % 8 == 0:
                col = CEMENTO[1] if (x + y) % 2 else CEMENTO[0]
            if y >= 123 and hsh(x, y, 5) % 2:
                col = c("#7c8a6c")                                     # verdín
            P(L, x, y, col)
    sello(img, L)
    L = capa()                                                       # el caño con las tres canillas
    rect(L, x0 + 2, 96, x1 - 2, 96, ALU[1])
    rect(L, x0 + 2, 95, x1 - 2, 95, ALU[3])
    for k, x in enumerate((x0 + 5, x0 + 15, x1 - 5)):
        rect(L, x - 1, 97, x, 98, BRONCE[1])
        rect(L, x - 1, 99, x - 1, 100, BRONCE[0])
        rect(L, x - 2, 94, x + 1, 94, BRONCE[2] if k != 1 else ROJO[1])
    sello(img, L)
    for y in range(101, 105):                                        # una que gotea
        if y % 2:
            P(img, x0 + 14, y, c("#d8f0f4"))


def campana(img):
    L = capa()
    rect(L, 189, 53, 196, 53, HIERRO[1])                              # ménsula
    linea(L, [(189, 59), (195, 54)], HIERRO[1])
    rect(L, 189, 53, 189, 60, HIERRO[1])
    sello(img, L)
    L = capa()
    for j, (a, b) in enumerate(((193, 195), (192, 196), (192, 196), (191, 197), (191, 197), (190, 198), (190, 198))):
        rect(L, a, 56 + j, b, 56 + j, BRONCE[1])
        P(L, a, 56 + j, BRONCE[2])
        P(L, a + 1, 56 + j, c("#fbe6a8") if j in (1, 2, 3) else BRONCE[2])
        P(L, b, 56 + j, BRONCE[0])
    rect(L, 190, 62, 198, 62, BRONCE[0])
    P(L, 194, 55, HIERRO[1])
    P(L, 194, 63, HIERRO[0])                                          # badajo
    sello(img, L)
    for y in range(64, 84):                                          # la soga
        P(img, 194 + (1 if y % 6 < 2 else 0), y, PALO[2] if y % 3 else PALO[1])
    rect(img, 193, 84, 195, 85, PALO[1])


def cartelera(img):
    x0, y0, x1, y1 = 121, 62, 143, 88
    L = capa()
    rect(L, x0, y0, x1, y1, PALO[2])
    rect(L, x0, y0, x1, y0, PALO[3])
    rect(L, x0 + 1, y0 + 1, x1 - 1, y1 - 1, c("#6a8468"))
    for k in range(30):
        P(L, x0 + 2 + hsh(k, 1, 7) % 20, y0 + 2 + hsh(k, 2, 7) % 24, c("#5a7458"))
    sello(img, L)
    L = capa()                                                       # horario en una hoja cuadriculada
    rect(L, x0 + 2, y0 + 3, x0 + 11, y0 + 15, PAPEL)
    for y in range(y0 + 5, y0 + 15, 2):
        rect(L, x0 + 3, y, x0 + 10, y, c("#b8c4d0"))
    rect(L, x0 + 5, y0 + 4, x0 + 5, y0 + 14, c("#b8c4d0"))
    rect(L, x0 + 2, y0 + 3, x0 + 11, y0 + 4, ROJO[2])
    rect(L, x0 + 13, y0 + 2, x0 + 20, y0 + 11, c("#f7e08a"))          # un aviso amarillo
    for y in (y0 + 4, y0 + 6, y0 + 8):
        rect(L, x0 + 14, y, x0 + 18 + y % 2, y, c("#8a7a3a"))
    rect(L, x0 + 12, y0 + 14, x0 + 20, y0 + 24, PAPEL)               # un dibujo: la escuela y el sol
    rect(L, x0 + 12, y0 + 22, x0 + 20, y0 + 24, VERDE[2])
    rect(L, x0 + 14, y0 + 18, x0 + 18, y0 + 22, OCRE[1])
    rect(L, x0 + 13, y0 + 17, x0 + 19, y0 + 17, ROJO[1])
    P(L, x0 + 19, y0 + 15, AMAR[1])
    rect(L, x0 + 3, y0 + 18, x0 + 9, y0 + 23, c("#c9e6ee"))           # estampita
    rect(L, x0 + 6, y0 + 19, x0 + 6, y0 + 22, c("#4a78b8"))
    rect(L, x0 + 5, y0 + 20, x0 + 7, y0 + 20, c("#4a78b8"))
    L = contornear(L, c("#4e5e4c"))
    img.alpha_composite(L)
    for q in ((x0 + 6, y0 + 3), (x0 + 16, y0 + 2), (x0 + 16, y0 + 14), (x0 + 6, y0 + 18)):
        P(img, *q, ROJO[1])                                           # chinches


def canilla_balde(img):
    L = capa()
    rect(L, 134, 100, 134, 119, ALU[1])                               # caño que sube del piso
    rect(L, 134, 104, 138, 104, ALU[2])
    rect(L, 137, 105, 138, 106, BRONCE[1])
    rect(L, 136, 102, 139, 102, BRONCE[2])
    sello(img, L)
    L = capa()                                                       # el balde
    for j in range(9):
        m = 5 - j // 4
        rect(L, 137 - m, 114 + j, 137 + m, 114 + j, AZUL[1])
        P(L, 137 - m, 114 + j, AZUL[2])
        P(L, 137 + m, 114 + j, AZUL[0])
    rect(L, 133, 114, 141, 114, c("#c9e6ee"))                         # agua hasta el borde
    rect(L, 132, 113, 142, 113, AZUL[2])
    sello(img, L)
    for (x, y) in ((131, 113), (130, 112), (130, 111), (131, 110), (143, 113), (144, 112), (144, 111), (143, 110)):
        P(img, x, y, ALU[1])                                          # la manija
    P(img, 138, 108, c("#d8f0f4"))
    P(img, 138, 111, c("#d8f0f4"))
    L = capa()                                                       # un trapo de piso tendido en el caño
    rect(L, 128, 121, 133, 124, c("#b8ac98"))
    rect(L, 128, 121, 133, 121, c("#d4cab8"))
    sello(img, L)


def mural(img):
    """Mural de los chicos, comido por el sol: arcoíris, sol, la escuelita y los tres de la mano."""
    x0, y0 = 34, 56
    M = capa()
    d = ImageDraw.Draw(M)
    for k, col in enumerate((ROJO[1], AMAR[1], VERDE[2], CELE[1], VIOLETA[1])):   # arcoíris
        r = 22 - k * 2
        for a in range(180, 361, 2):
            x = 62 + r * math.cos(math.radians(a))
            y = 86 + r * 0.82 * math.sin(math.radians(a))
            P(M, round(x), round(y), col)
            P(M, round(x), round(y) + 1, col)
    d.ellipse([x0 + 1, y0 + 2, x0 + 11, y0 + 12], fill=AMAR[1])       # sol con cara
    for a in range(0, 360, 45):
        P(M, round(x0 + 6 + 7.5 * math.cos(math.radians(a))), round(y0 + 7 + 7.5 * math.sin(math.radians(a))), AMAR[0])
        P(M, round(x0 + 6 + 8.5 * math.cos(math.radians(a))), round(y0 + 7 + 8.5 * math.sin(math.radians(a))), AMAR[0])
    P(M, x0 + 4, y0 + 6, CONT)
    P(M, x0 + 8, y0 + 6, CONT)
    rect(M, x0 + 5, y0 + 9, x0 + 7, y0 + 9, ROJO[1])
    for (cx, cy) in ((80, 60), (85, 62), (76, 62)):                   # nube
        d.ellipse([cx - 4, cy - 3, cx + 4, cy + 3], fill=CAL[3])
    rect(M, x0, 97, 90, 99, VERDE[1])                                 # pasto
    for x in range(x0, 91, 3):
        P(M, x, 96, VERDE[2])
    for k, col in enumerate((ROJO[1], AZUL[1], ROSA[1])):             # tres chicos de la mano
        px = 52 + k * 9
        rect(M, px - 1, 82, px + 1, 84, c("#e0a882"))
        rect(M, px - 1, 81, px + 1, 81, CONT)
        rect(M, px - 1, 85, px + 1, 91, col)
        rect(M, px - 4, 86, px + 4, 86, col)
        rect(M, px - 1, 92, px - 1, 96, AZUL[0])
        rect(M, px + 1, 92, px + 1, 96, AZUL[0])
    rect(M, 78, 86, 88, 96, CAL[3])                                   # la escuelita
    for j in range(4):
        rect(M, 77 + j, 85 - j, 89 - j, 85 - j, ROJO[1])
    rect(M, 82, 91, 84, 96, CELE[0])
    rect(M, 89, 76, 89, 85, CONT)
    rect(M, 85, 76, 88, 78, CELE[1])
    rect(M, 85, 77, 88, 77, CAL[3])
    for (x, col) in ((38, ROSA[1]), (43, AMAR[1]), (47, ROJO[1]), (74, VIOLETA[1])):   # flores
        rect(M, x, 93, x, 96, VERDE[0])
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            P(M, x + dx, 92 + dy, col)
        P(M, x, 92, CAL[3])
    for k, col in enumerate((CELE[0], ROJO[1], VERDE[1])):            # manitos
        hx, hy = 36 + k * 6, 72 + (k % 2) * 4
        rect(M, hx, hy + 1, hx + 2, hy + 3, col)
        for i in range(3):
            P(M, hx + i, hy - (i % 2), col)
    # desvaído: se mezcla con la pared y se salta a pedazos
    a = np.array(img).astype(float)
    m = np.array(M)
    n = ruido(W, H, 6, 207)
    for y in range(y0, 100):
        for x in range(x0, 92):
            if m[y, x, 3] and n[y, x] < 0.76 and hsh(x, y, 31) % 11:
                f = 0.6 + 0.2 * n[y, x]
                a[y, x, :3] = a[y, x, :3] * (1 - f) + m[y, x, :3] * f
    img.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))


def bienvenidos(img):
    """Cartel de hojas de colores, una por letra, colgado de un hilo: lo hicieron los chicos."""
    txt = "BIENVENIDOS"
    hojas = [c("#f7e08a"), c("#f6b8cc"), c("#c9e6ee"), c("#cfe6a8"), c("#fbd0a0")]
    x = 301
    for x_ in range(297, 373):
        P(img, x_, 61 + round(2.2 * math.sin((x_ - 297) / 76 * math.pi)), PALO[1])
    for k, ch in enumerate(txt):
        y = 62 + round(2.2 * math.sin((x + 2 - 297) / 76 * math.pi)) + (k % 3 == 1)
        L = capa()
        rect(L, x, y, x + 4, y + 8, hojas[k % len(hojas)])
        rect(L, x, y + 8, x + 4, y + 8, PAPEL_S)
        texto(L, x + 1, y + 2, ch, (ROJO[0], AZUL[0], VERDE[0])[k % 3])
        img.alpha_composite(contornear(L, c("#8a7458")))
        x += 6


def banco_pared(img):
    """Banco largo bajo el mural, con lo que dejaron: una mochila, el sombrero, la guitarra."""
    L = capa()
    rect(L, 38, 109, 80, 112, PALO[2])
    rect(L, 38, 109, 80, 109, PALO[3])
    rect(L, 38, 113, 80, 113, PALO[0])
    for x in range(40, 80, 9):
        P(L, x, 111, PALO[1])
    for x in (40, 59, 77):
        rect(L, x, 114, x + 1, 122, PALO[1])
    sello(img, L)
    L = capa()                                                       # mochila apoyada
    rect(L, 44, 99, 53, 108, ROJO[1])
    rect(L, 44, 99, 53, 100, ROJO[2])
    rect(L, 53, 100, 53, 108, ROJO[0])
    rect(L, 46, 103, 51, 107, ROJO[0])
    rect(L, 46, 103, 51, 103, ROJO[2])
    P(L, 48, 105, CAL[3])
    borrar(L, 44, 99)
    borrar(L, 53, 99)
    sello(img, L)
    L = capa()                                                       # sombrero de paja
    rect(L, 60, 107, 72, 108, PAJA[2])
    rect(L, 60, 107, 72, 107, PAJA[3])
    rect(L, 63, 103, 69, 106, PAJA[2])
    rect(L, 63, 103, 69, 103, PAJA[3])
    rect(L, 63, 106, 69, 106, ROJO[0])
    sello(img, L)
    L = capa()                                                       # la guitarra, contra la pared
    d = ImageDraw.Draw(L)
    d.ellipse([83, 110, 93, 121], fill=c("#d8a25a"))
    d.ellipse([84, 103, 92, 112], fill=c("#d8a25a"))
    d.ellipse([86, 108, 90, 112], fill=c("#4a2f2a"))
    rect(L, 87, 84, 89, 104, MADERA[1])
    rect(L, 88, 84, 88, 118, c("#f0e0b0"))
    rect(L, 86, 80, 90, 84, MADERA[2])
    rect(L, 86, 116, 90, 117, MADERA[0])
    for y in range(106, 121, 2):
        P(L, 84, y, c("#b88040"))
    sello(img, L)
    for (x, y) in ((85, 81), (91, 81), (85, 83), (91, 83)):
        P(img, x, y, CAL[3])                                          # clavijas


def zapatillas(img, x, y, ton, tipo="zapa"):
    """Un par, visto de arriba (5x5 cada pie)."""
    L = capa()
    for k in (0, 4):
        if tipo == "ojota":
            rect(L, x + k, y, x + k + 2, y + 5, ton[1])
            P(L, x + k + 1, y + 1, ton[0])
            P(L, x + k, y + 2, ton[0])
            P(L, x + k + 2, y + 2, ton[0])
        else:
            rect(L, x + k, y, x + k + 2, y + 5, ton[1])
            rect(L, x + k, y, x + k + 2, y + 1, CAL[3])
            rect(L, x + k, y + 3, x + k + 2, y + 4, ton[0] if k else ton[1])
            P(L, x + k + 1, y + 2, CAL[3])
            rect(L, x + k, y + 5, x + k + 2, y + 5, NEGRO)
    sello(img, L)


def escoba(img, x, yb):
    L = capa()
    linea(L, [(x + 5, yb - 34), (x + 1, yb - 6)], PALO[2])
    rect(L, x - 2, yb - 6, x + 4, yb, PAJA[1])
    rect(L, x - 2, yb - 6, x + 4, yb - 5, ROJO[0])
    for i in range(-2, 5, 2):
        rect(L, x + i, yb - 4, x + i, yb, PAJA[0])
    sello(img, L)


def timbre(img):
    L = capa()
    rect(L, 418, 45, 418, 54, CHAPA[1])
    elipse(L, 418.5, 57.5, 3, 3, ALU[2])
    P(L, 417, 56, ALU[3])
    P(L, 418, 58, HIERRO[0])
    rect(L, 417, 61, 420, 63, IND[1])
    sello(img, L)


def cosas_de_pared_patio(img, R):
    mural(img)
    banco_pared(img)
    cartelera(img)
    canilla_balde(img)
    puerta_aula(img, PUERTA_M)
    puerta_aula(img, PUERTA_V, toalla=True)
    cartel(img, 154, 61, "MUJERES", c("#a8306a"), "flor")
    cartel(img, 384, 61, "VARONES", c("#2f4f8a"), None)
    campana(img)
    x0, y0, x1, y1 = VENTANA_M
    ventana_reja(img, x0, y0, x1, y1, abierta=7, sem=3)
    toalla_colgada(img, x0 + 5, y0 + 8, ROSA, rayas=CAL[3])
    mochila_colgada(img, x0 + 26, y0 + 12, TURQ)
    toalla_colgada(img, x0 + 15, y1 - 8, tn("#b8a45a", "#e8d890", "#f6ecb8"), ancho_=6, largo=9)
    bebedero(img)
    bienvenidos(img)
    ventana_reja(img, 314, 76, 352, 100, abierta=0, sem=8)
    ventana_reja(img, 424, 66, 458, 100, abierta=4, sem=5)
    toalla_colgada(img, 428, 74, CELE, rayas=AZUL[1])
    toalla_colgada(img, 438, 74, VERDE, ancho_=8, largo=13)
    toalla_colgada(img, 449, 92, tn("#8a3040", "#c84a5a", "#e88a90"), ancho_=6, largo=10)   # una malla
    timbre(img)
    escoba(img, 296, 123)
    # las zapatillas en fila junto a la puerta de las chicas, y un par de ojotas en la de los varones
    zapatillas(img, 186, 122, ROSA)
    zapatillas(img, 195, 123, CELE)
    zapatillas(img, 204, 122, VIOLETA, "ojota")
    zapatillas(img, 414, 122, AZUL, "ojota")
    zapatillas(img, 423, 123, GRISM)
    # banco de atrás de la mesa del truco (los que juegan se sientan acá)
    L = capa()
    rect(L, 295, 137, 353, 140, PALO[2])
    rect(L, 295, 137, 353, 137, PALO[3])
    rect(L, 295, 141, 353, 141, PALO[0])
    for x in (297, 324, 350):
        rect(L, x, 142, x + 1, 147, PALO[1])
    sello(img, L)


# ============================================================================= PATIO: EL SUELO
def suelo_patio(img, R):
    """Tierra apisonada, blanca de sol, y la carpeta de cemento rota de la canchita."""
    yy, xx = np.mgrid[0:H, 0:W]
    n = 0.6 * ruido(W, H, 30, 10) + 0.4 * ruido(W, H, 8, 20)
    fino = ((xx * 73856093) ^ (yy * 19349663)) & 1023
    n2 = n + (fino / 1023.0 - 0.5) * 0.10
    centro = np.clip(1 - np.abs((yy - 226) / 60.0), 0, 1)
    v = n2 * 0.75 + 0.38 * centro
    it = np.where(v > 0.80, 4, np.where(v > 0.60, 3, np.where(v > 0.33, 2, 1)))
    a = np.array(img)
    zona = yy > GAL_Y
    a[zona] = np.array(TIERRA, np.uint8)[it[zona]]
    # --- la carpeta de cemento: paños de 41x23, rota en los bordes
    X0, Y0, X1, Y1 = 158, 187, 403, 255
    nb = 0.55 * ruido(W, H, 13, 33) + 0.45 * ruido(W, H, 5, 34)
    borde = np.minimum(np.minimum(xx - X0, X1 - xx), np.minimum(yy - Y0, Y1 - yy) * 1.6)
    cem = (borde >= 0) & (nb < 0.52 + np.clip(borde, 0, 14) * 0.03) & (nb > 0.2 - np.clip(borde, 0, 30) * 0.02)
    cem &= ~(((xx - 236) / 13.0) ** 2 + ((yy - 204) / 5.0) ** 2 + (nb - 0.5) * 1.5 < 0.7)     # un pozo
    lx, ly = (xx - X0) % 41, (yy - Y0) % 23
    pano = ((xx - X0) // 41) * 7 + (yy - Y0) // 23
    tono = ((pano * 2654435761) >> 7) % 5
    base = np.where(tono == 0, 3, 2)
    grano = fino % 23
    idx = np.where(grano < 2, base - 1, np.where(grano < 4, np.minimum(base + 1, 3), base))
    cemc = np.array(CEMENTO, np.uint8)[idx]
    junta = (lx == 0) | (ly == 0)
    cemc[junta] = CEMENTO[1]
    cemc[junta & (fino % 5 == 0)] = CEMENTO[0]
    cemc[(lx == 1) | (ly == 1)] = CEMENTO[3]
    a[cem] = cemc[cem]
    p = np.pad(cem, 1)
    canto = cem & ~(p[2:, 1:-1] & p[1:-1, 2:])                         # el escalón del borde roto
    a[canto] = CEMENTO[0]
    arriba = cem & ~p[:-2, 1:-1]
    a[arriba] = CEMENTO[3]
    img.paste(Image.fromarray(a, "RGBA"))
    # --- rajaduras
    for k in range(9):
        x, y = R.randint(X0 + 10, X1 - 20), R.randint(Y0 + 5, Y1 - 8)
        dx = R.choice((-1, 1))
        for _ in range(R.randint(10, 26)):
            if 0 <= y < H and 0 <= x < W and cem[y, x]:
                P(img, x, y, CEMENTO[0] if R.random() < 0.7 else CEMENTO[1])
            x += dx if R.random() < 0.8 else 0
            y += R.choice((0, 0, 1, -1)) if R.random() < 0.6 else 0
    # --- la canchita pintada, medio borrada
    nl = ruido(W, H, 5, 61)
    pint = tn("#d0952e", "#e6bc5c")
    def raya(x, y):
        if 0 <= x < W and 0 <= y < H and cem[y, x] and nl[y, x] > 0.28:
            P(img, x, y, pint[0] if nl[y, x] > 0.46 else pint[1])
    cx0, cy0, cx1, cy1 = 252, 196, 396, 251
    for x in range(cx0, cx1 + 1):
        raya(x, cy0)
        raya(x, cy1)
    for y in range(cy0, cy1 + 1):
        for dx in (0, 1):
            raya(cx0 + dx, y)
            raya(cx1 - dx, y)
            raya(324 + dx, y)
    for a_ in range(0, 360, 2):
        raya(round(324.5 + 17 * math.cos(math.radians(a_))), round(223.5 + 9 * math.sin(math.radians(a_))))
    for a_ in range(-90, 91, 2):
        raya(round(cx0 + 16 * math.cos(math.radians(a_))), round(223.5 + 14 * math.sin(math.radians(a_))))
        raya(round(cx1 - 16 * math.cos(math.radians(a_))), round(223.5 + 14 * math.sin(math.radians(a_))))
    # --- la rayuela, con tiza de colores
    def caja(x, y, w, h, col):
        for i in range(w + 1):
            for (px, py) in ((x + i, y), (x + i, y + h)):
                if hsh(px, py, 17) % 6:
                    P(img, px, py, col)
        for j in range(h + 1):
            for (px, py) in ((x, y + j), (x + w, y + j)):
                if hsh(px, py, 17) % 6:
                    P(img, px, py, col)
    tz = [c("#e88aa8"), c("#7ab4d0"), c("#f4f0e4")]
    rx, ry = 172, 233
    for k, (dx, doble) in enumerate(((0, False), (8, False), (16, True), (24, False), (32, True), (40, False))):
        if doble:
            caja(rx + dx, ry - 3, 8, 6, tz[k % 3])
            caja(rx + dx, ry + 3, 8, 6, tz[(k + 1) % 3])
        else:
            caja(rx + dx, ry, 8, 6, tz[k % 3])
    for a_ in range(-90, 91, 6):
        P(img, round(rx + 48 + 7 * math.cos(math.radians(a_))), round(ry + 3 + 6 * math.sin(math.radians(a_))), tz[2])
    rect(img, rx + 19, ry + 5, rx + 20, ry + 6, c("#7c7062"))          # el tejo
    # --- pasto seco en las juntas y los bordes rotos, yuyos, piedritas
    for _ in range(170):
        x, y = R.randint(X0 - 6, X1 + 6), R.randint(Y0 - 4, Y1 + 3)
        if not (0 <= y < H):
            continue
        en_junta = cem[y, x] and ((x - X0) % 41 == 0 or (y - Y0) % 23 == 0)
        en_borde = (not cem[y, x]) and cem[max(0, y - 3):y + 4, max(0, x - 3):x + 4].any()
        if en_junta or en_borde:
            CH.mata_seca(img, x, y, R, grande=R.random() < 0.3)
            if R.random() < 0.18:
                P(img, x, y - 1, SECO[2])
                P(img, x + 1, y - 2, SECO[1])
    for _ in range(46):
        x, y = R.randint(12, 468), R.randint(GAL_Y + 6, 260)
        if not cem[y, x]:
            if R.random() < 0.55:
                CH.mata_seca(img, x, y, R, grande=R.random() < 0.4)
            else:
                CH.piedrita(img, x, y, R)
    # huellas: el caminito gastado del portón a la galería
    yy, xx = np.mgrid[0:H, 0:W]
    m = (np.abs(yy - (202 - (xx - 10) * 0.16)) < 5 + nb * 5) & (xx > 8) & (xx < 150) & (yy > GAL_Y + 1) & ~cem
    img.paste(mezclar(img, m & ((xx + yy) % 2 == 0), (255, 244, 220), 0.5))
    return cem


def tapiales(img, R):
    """Tapial bajo a la izquierda (con el portón por donde se viene del comedor), a la derecha y al fondo."""
    L = capa()
    y0, y1 = PORTON
    for (ya, yb) in ((PARED_Y, y0 - 1), (y1 + 1, H - 1)):
        rect(L, 0, ya, 6, yb, CAL[2])
        rect(L, 5, ya, 6, yb, CAL[0])
        rect(L, 0, ya, 0, yb, CAL[3])
        for y in range(ya, yb + 1):
            if hsh(1, y // 3, 5) % 5 == 0:
                rect(L, 1, y, 4, y, CAL[1])
            if hsh(2, y, 6) % 17 == 0:
                rect(L, 3, y, 5, y + 1, LADR[2])
    for yp in (y0 - 6, y1 + 1):                                       # pilares del portón
        rect(L, 0, yp, 9, yp + 5, CAL[2])
        rect(L, 0, yp, 9, yp, CAL[3])
        rect(L, 0, yp + 6, 9, yp + 9, CELE[1])
        rect(L, 0, yp + 6, 9, yp + 6, CAL[0])
    rect(L, 473, PARED_Y, 479, H - 1, CAL[2])                         # tapial de la derecha
    rect(L, 473, PARED_Y, 474, H - 1, CAL[3])
    for y in range(PARED_Y, H):
        if hsh(3, y // 3, 5) % 5 == 0:
            rect(L, 475, y, 478, y, CAL[1])
        if hsh(4, y, 6) % 19 == 0:
            rect(L, 474, y, 476, y + 1, LADR[2])
    rect(L, 0, 262, W - 1, 264, CAL[2])                               # tapial del fondo (de espaldas)
    rect(L, 0, 262, W - 1, 262, CAL[3])
    rect(L, 0, 265, W - 1, H - 1, CAL[1])
    for x in range(0, W):
        if hsh(x // 4, 1, 51) % 6 == 0:
            P(L, x, 266 + hsh(x, 2, 5) % 3, CAL[0])
        if hsh(x // 7, 3, 52) % 9 == 0:
            rect(L, x, 267, x, 269, LADR[2])
    sello(img, L)
    for y in range(PARED_Y + 2, H - 8):                               # sombrita al pie del de la izquierda
        if not (y0 - 6 <= y <= y1 + 10):
            P(img, 8, y, TIERRA[1] if y > GAL_Y else c("#8a6a54"))
    # la hoja del portón, de hierro, abierta contra el tapial
    L = capa()
    for k in range(4):
        rect(L, 9 + k * 2, y1 + 11 + k * 2, 9 + k * 2, y1 + 34 + k * 2, HIERRO[1])
    linea(L, [(9, y1 + 13), (15, y1 + 19)], HIERRO[1])
    linea(L, [(9, y1 + 32), (15, y1 + 38)], HIERRO[1])
    img.alpha_composite(L)
    P(img, 12, y1 + 22, OXIDO[1])
    P(img, 14, y1 + 30, OXIDO[0])
    for _ in range(26):                                              # yuyos contra el tapial del fondo
        x = R.randint(12, 468)
        CH.mata_seca(img, x, 261, R, grande=R.random() < 0.5)
        if R.random() < 0.3:
            P(img, x + 1, 259, SECO[2])


def cantero(L):
    """El cantero redondo del mástil, de ladrillo pintado a la cal, con malvones."""
    cx, cy = MASTIL
    for y in range(cy - 6, cy + 13):
        for x in range(cx - 17, cx + 18):
            e = ((x + 0.5 - cx) / 15.5) ** 2
            arriba = e + ((y + 0.5 - cy) / 5.0) ** 2 <= 1
            adentro = ((x + 0.5 - cx) / 13.0) ** 2 + ((y + 0.5 - cy - 0.5) / 3.6) ** 2 <= 1
            frente = e <= 1 and cy <= y + 0.5 <= cy + 6.5 + 5.0 * math.sqrt(max(0, 1 - e))
            if arriba and adentro:
                col = CH.PATIO[1] if hsh(x, y, 3) % 4 else CH.PATIO[0]
            elif arriba:
                col = CAL[3] if x < cx + 6 else CAL[2]
            elif frente:
                col = CAL[2] if x < cx + 8 else CAL[1]
                if x < cx - 9:
                    col = CAL[3]
                yrel = y - (cy + 5.0 * math.sqrt(max(0, 1 - e)))
                if int(yrel) % 3 == 2 or (x + int(yrel) // 3 * 3) % 7 == 0:
                    col = CAL[1] if col != CAL[1] else CAL[0]          # las juntas, bajo la cal
                if yrel > 4 and hsh(x, y, 7) % 2:
                    col = TIERRA[1]                                    # tierra salpicada
                if hsh(x // 3, y // 2, 19) % 13 == 0:
                    col = LADR[3]                                      # cal saltada
            else:
                continue
            P(L, x, y, col)


def capa_mastil(R):
    """El mástil: cantero, caño pintado de blanco, driza y la bandera, quieta de calor."""
    cx, cy = MASTIL
    L = capa()
    cantero(L)
    L = contornear(L)
    T = capa()                                                       # malvones y un yuyo en el cantero
    for (x, y, col) in ((cx - 9, cy, ROJO), (cx + 8, cy + 1, ROSA), (cx - 4, cy + 2, ROJO), (cx + 4, cy - 2, ROJO)):
        elipse(T, x + 0.5, y - 1.5, 2.6, 2.2, VERDE[1])
        P(T, x - 1, y - 2, VERDE[2])
        P(T, x + 1, y - 1, VERDE[0])
        P(T, x, y - 4, col[1])
        P(T, x + 1, y - 3, col[2])
        P(T, x - 1, y - 3, col[1])
    L.alpha_composite(contornear(T, CH.CONT_V))
    T = capa()
    ytop = 76
    rect(T, cx - 1, 150, cx + 1, cy, CAL[2])                          # tramo grueso
    rect(T, cx - 1, 150, cx - 1, cy, CAL[3])
    rect(T, cx + 1, 150, cx + 1, cy, CAL[0])
    rect(T, cx - 1, ytop, cx, 150, CAL[2])                            # tramo fino
    rect(T, cx - 1, ytop, cx - 1, 150, CAL[3])
    rect(T, cx - 2, 149, cx + 2, 151, CAL[1])                         # cupla
    rect(T, cx - 2, 149, cx + 2, 149, CAL[3])
    rect(T, cx - 2, cy - 1, cx + 2, cy, CEMENTO[1])                   # dado de hormigón
    for k in range(22):                                              # óxido que asoma bajo la pintura
        y = ytop + 6 + hsh(k, 4, 88) % (cy - ytop - 10)
        P(T, cx - (k % 2) + (1 if y > 150 and k % 3 == 0 else 0), y, OXIDO[1] if k % 3 else OXIDO[2])
    rect(T, cx - 1, 176, cx + 1, 177, CELE[1])                        # una franja celeste, a media altura
    rect(T, cx - 2, ytop - 1, cx + 1, ytop, HIERRO[2])                # roldana
    elipse(T, cx, ytop - 3.5, 2, 2, AMAR[1])                          # la bocha dorada
    P(T, cx - 1, ytop - 5, AMAR[2])
    P(T, cx + 2, 184, HIERRO[1])                                      # cornamusa
    P(T, cx + 2, 188, HIERRO[1])
    L.alpha_composite(contornear(T))
    for y in range(ytop + 1, 189):                                   # la driza
        if y % 9 != 4:
            P(L, cx + 2 + (1 if 100 < y < 170 and (y // 24) % 2 else 0), y, PALO[2] if y % 2 else PALO[3])
    for y in (185, 186, 187):
        P(L, cx + 3, y, PALO[3])
    # la bandera: celeste y blanca con el sol; no corre una gota de viento, cae en pliegues
    B = capa()
    cel = tn("#4f88c4", "#74acdf", "#a4cdf0")
    bl = tn("#cdd6e4", "#f4f6fa", "#ffffff")
    x0, y0 = cx + 3, ytop + 3
    for i in range(22):
        dy = round(i * 0.30 + 1.6 * math.sin(i / 3.1))
        pend = math.cos(i / 3.1)
        k = 2 if pend > 0.55 else 0 if pend < -0.45 else 1
        for j in range(14):
            if i >= 20 and hsh(i, j, 5) % 3 == 0:
                continue                                               # el borde deshilachado
            ton = bl if 5 <= j <= 8 else cel
            P(B, x0 + i, y0 + j + dy, ton[k])
    for (i, j, col) in ((10, 6, AMAR[1]), (11, 6, AMAR[1]), (10, 7, AMAR[1]), (11, 7, AMAR[0]), (9, 6, AMAR[2]),
                        (12, 7, AMAR[2]), (10, 5, AMAR[2]), (11, 8, AMAR[2])):
        dy = round(i * 0.30 + 1.6 * math.sin(i / 3.1))
        P(B, x0 + i, y0 + j + dy, col)
    L.alpha_composite(contornear(B))
    for j in (0, 13):
        P(L, cx + 2, y0 + j, PALO[3])
    return recortar(L, cy + 11)


def capa_columnas(R):
    """Las columnas de la galería (cemento pintado a la cal, zócalo celeste) y la guirnalda vieja."""
    L = capa()
    for x in COLUMNAS:
        rect(L, x - 2, ALERO_Y + 1, x + 2, GAL_Y - 1, CAL[2])
        rect(L, x - 2, ALERO_Y + 1, x - 2, GAL_Y - 1, CAL[3])
        rect(L, x + 2, ALERO_Y + 1, x + 2, GAL_Y - 1, CAL[0])
        rect(L, x - 3, ALERO_Y + 1, x + 3, ALERO_Y + 3, CAL[1])       # capitel
        rect(L, x - 2, 156, x + 2, GAL_Y - 1, CELE[1])                # zócalo celeste
        rect(L, x - 2, 156, x - 2, GAL_Y - 1, CELE[2])
        rect(L, x + 2, 156, x + 2, GAL_Y - 1, CELE[0])
        rect(L, x - 2, 155, x + 2, 155, CELE[0])
        rect(L, x - 3, GAL_Y - 3, x + 3, GAL_Y - 1, CEMENTO[2])       # dado
        rect(L, x - 3, GAL_Y - 3, x + 3, GAL_Y - 3, CEMENTO[3])
        for k in range(18):                                          # descascarada, manoseada
            y = ALERO_Y + 6 + hsh(k, x, 61) % 126
            dx = hsh(k, x, 62) % 4 - 2
            col = CEMENTO[1] if k % 3 else CEMENTO[2]
            if y > 156:
                col = CAL[1] if k % 2 else CEMENTO[1]
            P(L, x + dx, y, col)
            if k % 5 == 0:
                P(L, x + dx, y + 1, col)
        for y in range(118, 140, 3):
            P(L, x + 1, y + hsh(x, y, 3) % 2, c("#d8c8a8"))            # grasa de manos
    L = contornear(L)
    # la guirnalda de banderines, de columna a columna: vieja, faltan algunos y otros están rotos
    G = capa()
    colores = [AMAR, CELE, ROJO, CAL, VERDE, ROSA]
    k = 0
    clavos = [(x, ALERO_Y + 5) for x in [-8] + COLUMNAS + [W + 8]]
    for (xa, ya), (xb, yb) in zip(clavos, clavos[1:]):
        pts = []
        for x in range(xa, xb + 1):
            t = (x - xa) / (xb - xa)
            pts.append((x, round(ya + 5 * 4 * t * (1 - t))))
        for (x, y) in pts:
            P(L, x, y, PALO[0])
        for i in range(8, len(pts) - 7, 9):
            x, y = pts[i]
            ton = colores[k % len(colores)]
            k += 1
            if hsh(k, 7, 99) % 7 == 0:
                continue                                               # se voló
            rota = hsh(k, 8, 99) % 5 == 0
            F = capa()
            for j in range(6 if not rota else 3):
                m = 3 - (j + 1) // 2
                for dx in range(-m, m + 1):
                    col = ton[1] if dx <= 0 else ton[0]
                    if j == 0:
                        col = ton[2]
                    if ton is CAL and j in (1, 2) and dx == 0:
                        col = CELE[1]
                    P(F, x + dx, y + 1 + j, col)
            G.alpha_composite(contornear(F))
    L.alpha_composite(G)
    return recortar(L, GAL_Y)


def capa_mesa_truco(R):
    """La mesa del truco: madera vieja con hule a cuadros, las cartas, los porotos, el mate y el termo."""
    x0, y0, x1, y1 = MESA_T
    L = capa()
    for px in (x0 + 2, x1 - 4):                                       # patas
        rect(L, px, y1 + 3, px + 2, y1 + 10, PALO[1])
        rect(L, px, y1 + 3, px, y1 + 10, PALO[2])
    rect(L, x0 + 5, y1 + 6, x1 - 5, y1 + 6, PALO[0])                  # travesaño
    hule_r = tn("#b8443e", "#e89a8a", "#f4c8b8")
    for y in range(y0, y1 + 6):                                      # hule cuadrillé colorado
        for x in range(x0, x1 + 1):
            bx, by = (x // 2) % 2, (y // 2) % 2
            col = hule_r[0] if bx and by else hule_r[1] if bx or by else HULE[2]
            if y > y1:                                                 # la caída de adelante
                col = c("#9a3a36") if bx and by else c("#cf8478") if bx or by else c("#e2d4b0")
                if y == y1 + 5 and (x // 3) % 2:
                    continue                                           # festón
            elif y == y0:
                col = HULE[2] if not (bx and by) else hule_r[1]
            P(L, x, y, col)
    for k in range(10):                                              # quemaduras de pucho, un tajo
        x, y = x0 + 3 + hsh(k, 1, 131) % 56, y0 + 2 + hsh(k, 2, 131) % 13
        P(L, x, y, c("#d8c8a0") if k % 3 else c("#7a5a48"))
    linea(L, [(x0 + 40, y0 + 13), (x0 + 46, y0 + 15)], c("#c8b890"))
    rect(L, x0, y1 + 1, x1, y1 + 1, c("#7a2e2c"))                     # el canto de la mesa bajo el hule
    L = contornear(L)

    def cosa(fn, col=CONT):
        T = capa()
        fn(T)
        L.alpha_composite(contornear(T, col))

    def naipe(T, x, y, w, h, lomo=False, marca=None):
        rect(T, x, y, x + w - 1, y + h - 1, c("#f8f2e0") if not lomo else c("#4a78b8"))
        if lomo:
            for i in range(w):
                for j in range(h):
                    if (i + j) % 2:
                        P(T, x + i, y + j, c("#7fa8dc"))
        if marca:
            for (dx, dy, col) in marca:
                P(T, x + dx, y + dy, col)

    # el mazo, a la izquierda
    cosa(lambda T: (rect(T, x0 + 6, y0 + 4, x0 + 10, y0 + 11, c("#e8e0c8")), naipe(T, x0 + 6, y0 + 3, 5, 7, True)))
    # la baza en el medio: un ancho de espada, un tres y un siete de oro, tirados uno arriba del otro
    cosa(lambda T: naipe(T, x0 + 22, y0 + 5, 5, 7, marca=[(1, 1, AMAR[0]), (3, 1, AMAR[0]), (2, 3, AMAR[1]),
                                                             (1, 5, AMAR[0]), (3, 5, AMAR[0])]))
    cosa(lambda T: naipe(T, x0 + 28, y0 + 7, 7, 5, marca=[(1, 2, ROJO[1]), (3, 1, ROJO[1]), (5, 2, ROJO[1]),
                                                             (3, 3, AMAR[0])]))
    cosa(lambda T: naipe(T, x0 + 33, y0 + 3, 5, 7, marca=[(2, 1, AZUL[1]), (2, 2, AZUL[1]), (2, 3, AZUL[1]),
                                                             (1, 4, AMAR[0]), (2, 4, AMAR[0]), (3, 4, AMAR[0]),
                                                             (2, 5, ROJO[1])]))
    # la mano que espera a la cuarta jugadora: tres cartas boca abajo, en abanico, del lado de acá
    cosa(lambda T: naipe(T, x0 + 25, y0 + 13, 4, 5, True))
    cosa(lambda T: naipe(T, x0 + 28, y0 + 12, 4, 6, True))
    cosa(lambda T: naipe(T, x0 + 31, y0 + 13, 4, 5, True))
    # porotos para anotar: dos montoncitos (ellos y nosotros) y la lata de donde salen
    for (bx, by, n_) in ((x0 + 3, y0 + 13, 7), (x1 - 24, y0 + 14, 4)):
        for k in range(n_):
            x, y = bx + (k % 4) * 3 + (k // 4), by + (k // 4) * 2 - (k % 2)
            P(L, x, y, c("#2e1f1f"))                                   # porotos negros
            P(L, x + 1, y, c("#6a4038"))
    def lata(T):
        rect(T, x0 + 13, y0 + 2, x0 + 17, y0 + 6, AMAR[1])
        rect(T, x0 + 13, y0 + 2, x0 + 17, y0 + 2, c("#7a2f2a"))
        P(T, x0 + 14, y0 + 2, c("#a8483a"))
        P(T, x0 + 16, y0 + 2, c("#f0e4d0"))
        rect(T, x0 + 13, y0 + 4, x0 + 17, y0 + 5, ROJO[1])
    cosa(lata)
    # el plato con tortas fritas sobre un papel
    def plato(T):
        rect(T, x0 + 12, y0 + 10, x0 + 21, y0 + 15, c("#e8e0cc"))
        elipse(T, x0 + 17, y0 + 12.5, 4.5, 2.5, CAL[3])
        for (dx, dy) in ((14, 11), (17, 12), (16, 10)):
            rect(T, x0 + dx, y0 + dy, x0 + dx + 2, y0 + dy + 1, c("#d8a04a"))
            P(T, x0 + dx, y0 + dy, c("#f0c878"))
            P(T, x0 + dx + 2, y0 + dy + 1, c("#b07a30"))
    cosa(plato)
    # el mate y la bombilla
    def mate(T):
        elipse(T, x1 - 15.5, y0 + 12, 3, 3, MADERA[2])
        rect(T, x1 - 18, y0 + 9, x1 - 14, y0 + 9, ALU[3])
        rect(T, x1 - 17, y0 + 10, x1 - 15, y0 + 10, VERDE[1])
        P(T, x1 - 17, y0 + 12, MADERA[3])
        linea(T, [(x1 - 15, y0 + 9), (x1 - 12, y0 + 4)], ALU[2])
    cosa(mate)
    # el termo, parado
    def termo(T):
        rect(T, x1 - 9, y0 - 1, x1 - 5, y0 + 13, c("#3f6b4a"))
        rect(T, x1 - 9, y0 - 1, x1 - 9, y0 + 13, c("#6f9a5a"))
        rect(T, x1 - 5, y0 - 1, x1 - 5, y0 + 13, c("#2f5240"))
        rect(T, x1 - 9, y0 - 5, x1 - 5, y0 - 2, ALU[2])
        rect(T, x1 - 9, y0 - 5, x1 - 9, y0 - 2, ALU[3])
        rect(T, x1 - 8, y0 - 7, x1 - 6, y0 - 6, IND[1])
        rect(T, x1 - 9, y0 + 12, x1 - 5, y0 + 13, ALU[1])
        rect(T, x1 - 4, y0 + 2, x1 - 3, y0 + 8, IND[1])
        borrar(T, x1 - 4, y0 + 4)
        borrar(T, x1 - 4, y0 + 5)
        borrar(T, x1 - 4, y0 + 6)
        P(T, x1 - 7, y0 + 5, CAL[3])
    cosa(termo)
    # la silla de plástico de la punta: la del que se levantó a buscar agua
    pegar(L, CH.silla_plastico().transpose(Image.FLIP_LEFT_RIGHT), x1 + 3, y1 + 9 - 26)
    im, esq, orden = recortar(L, y1 + 10)
    return sombrear_capa(im, esq), esq, orden


def capa_arbol(R):
    im, (dx, dy) = CH.arbol_capa(R, 31, "paraiso")
    # el paraíso tiene racimos de bolitas amarillas
    a = np.array(im)
    ys, xs = np.nonzero(a[:, :, 3] > 0)
    for k in range(40):
        i = R.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        if y < im.height * 0.55 and 2 < x < im.width - 3 and a[y, x, 1] > a[y, x, 0]:
            for (ddx, ddy) in ((0, 0), (1, 1), (0, 2)):
                if a[min(im.height - 1, y + ddy), x + ddx, 3] and a[min(im.height - 1, y + ddy), x + ddx, 1] > 100:
                    im.putpixel((x + ddx, min(im.height - 1, y + ddy)), AMAR[1] if ddy != 1 else AMAR[2])
    return im, (ARBOL[0] + dx, ARBOL[1] + dy), ARBOL[1]


def cosas_del_patio(img, R, cem):
    yy, xx = np.mgrid[0:H, 0:W]
    # sombra del paraíso: poquita, casi abajo de la copa
    n = ruido(W, H, 6, 301)
    d = ((xx - (ARBOL[0] + 8)) / 36.0) ** 2 + ((yy - (ARBOL[1] - 2)) / 11.0) ** 2 + (n - 0.5) * 0.5
    out = mezclar(img, d < 0.85, (112, 58, 50), 0.42)
    out = mezclar(out, (d >= 0.85) & (d < 1.05) & ((xx + yy) % 2 == 0), (112, 58, 50), 0.30)
    # sombra del cantero y del mástil (cortita: el sol está casi a pique)
    cx, cy = MASTIL
    d = ((xx - (cx + 6)) / 16.0) ** 2 + ((yy - (cy + 9)) / 5.0) ** 2
    out = mezclar(out, (d < 1) & (yy > cy + 6), (112, 58, 50), 0.30)
    m = (np.abs((yy - (cy + 8)) + (xx - cx - 14) * 0.35) < 1.2) & (xx > cx + 14) & (xx < cx + 42)
    out = mezclar(out, m, (112, 58, 50), 0.28)
    img.paste(out)
    cantero(img)                                                     # también en el fondo, por si la capa no está
    # la pelota de fútbol, gastada, y una botella aplastada
    L = capa()
    elipse(L, 221.5, 199.5, 3.5, 3.5, c("#ece4d0"))
    for q in ((220, 198), (223, 200), (221, 201), (222, 197)):
        P(L, *q, c("#4a4040"))
    P(L, 220, 197, c("#ffffff"))
    sello(img, L)
    rect(img, 219, 204, 224, 204, c("#c8a078"))                       # su sombrita de contacto
    # dos cubiertas pintadas, medio enterradas, y otra con una planta bajo el árbol
    for (x, y, col) in ((140, 250, CELE), (154, 252, CAL)):
        L = capa()
        for a_ in range(180, 361, 6):
            for r in (5.5, 4.5, 3.5):
                P(L, round(x + r * math.cos(math.radians(a_))), round(y + r * 1.25 * math.sin(math.radians(a_))),
                  col[1] if r > 4 else col[0] if r < 4 else col[2])
        sello(img, L)
        rect(img, x - 6, y + 1, x + 6, y + 1, TIERRA[1])
    CH.cubierta_planta(img, 372, 259, R)
    # el sube y baja, despintado, y el perro de la escuela durmiendo la siesta a la sombra
    L = capa()
    for i in range(46):
        x, y = 34 + i, round(252 - i * 11 / 45)
        ton = AMAR if i < 15 else ROJO if i < 31 else CELE
        P(L, x, y, ton[2] if hsh(i, 1, 7) % 5 else PALO[2])
        P(L, x, y + 1, ton[1] if hsh(i, 2, 7) % 6 else PALO[1])
    for i in (7, 39):
        x, y = 34 + i, round(252 - i * 11 / 45)
        rect(L, x, y - 4, x, y - 1, HIERRO[1])
        rect(L, x - 1, y - 5, x + 1, y - 5, HIERRO[1])
    linea(L, [(53, 254), (57, 245), (61, 254)], HIERRO[1])
    sello(img, L)
    rect(img, 51, 255, 63, 255, TIERRA[1])
    rect(img, 33, 254, 38, 254, TIERRA[1])
    CH.perro_dormido(img, 100, 134)
    # tacho de 200 litros cortado, de basura, contra el tapial de la derecha
    L = capa()
    rect(L, 458, 190, 468, 203, AZUL[1])
    rect(L, 458, 190, 459, 203, AZUL[2])
    rect(L, 467, 190, 468, 203, AZUL[0])
    for y in (194, 199):
        rect(L, 458, y, 468, y, AZUL[0])
    elipse(L, 463.5, 190, 5.5, 2, c("#3a3038"))
    rect(L, 461, 188, 464, 189, CAL[2])
    P(L, 466, 189, VERDE[2])
    for q in ((460, 201), (464, 202), (466, 197), (462, 196)):
        P(L, *q, OXIDO[1])
    sello(img, L)
    rect(img, 457, 204, 469, 204, TIERRA[1])
    # latas con malvones al borde de la galería
    lata_planta(img, 121, GAL_Y - 2, ROJO, CELE)
    lata_planta(img, 211, GAL_Y - 2, ROSA, ROJO)
    lata_planta(img, 385, GAL_Y - 2, ROJO, AMAR)
    lata_planta(img, 456, GAL_Y - 2, ROJO, VERDE)
    lata_planta(img, 34, GAL_Y - 2, ROSA, CAL)


def luz_patio(img):
    """El sol de la siesta: lo de afuera quema; bajo la galería, sombra tibia."""
    yy, xx = np.mgrid[0:H, 0:W]
    out = sombrear(img, (yy > ALERO_Y) & (yy < SOMBRA_Y))
    out = sombrear(out, (yy > ALERO_Y) & (yy <= ALERO_Y + 9), 0.2)                     # más oscuro bajo el alero
    out = sombrear(out, (yy > ALERO_Y + 9) & (yy <= ALERO_Y + 13) & ((xx + yy) % 2 == 0), 0.2)
    out = sombrear(out, (yy >= SOMBRA_Y) & (yy <= SOMBRA_Y + 1) & ((xx + yy) % 2 == 0))
    out = sombrear(out, (yy >= PARED_Y) & (yy <= PARED_Y + 2), 0.16)                   # zócalo de contacto
    # el reflejo del patio encandila el borde de la galería
    out = mezclar(out, (yy > SOMBRA_Y + 1) & (yy < GAL_Y - 1), (255, 250, 232), 0.22)
    n = ruido(W, H, 40, 404)
    out = mezclar(out, (yy > GAL_Y) & (yy < 262) & (n > 0.56) & (xx > 8) & (xx < 472), (255, 252, 240), 0.16)
    return out


def patio():
    R = random.Random(1420)
    img = Image.new("RGBA", (W, H), TIERRA[2])
    cem = suelo_patio(img, R)
    techo(img, R)
    pared_patio(img, R)
    piso_galeria(img)
    cosas_de_pared_patio(img, R)
    img = luz_patio(img)
    tapiales(img, R)
    cosas_del_patio(img, R, cem)
    col = capa_columnas(R)
    capas = {
        "colegio_columnas": (sombrear_capa(col[0], col[1]), col[1], col[2]),
        "colegio_mesa_truco": capa_mesa_truco(R),
        "colegio_mastil": capa_mastil(R),
        "colegio_arbol": capa_arbol(R),
    }
    return img, capas


# ============================================================================= AULA
PARED_A = tn("#d6c49c", "#e8dab4", "#f2e6c6", "#faf0d8")               # crema viejo
ZOC_A = tn("#7e969c", "#98aeb0", "#b0c2c0", "#c4d2cc")                 # zócalo al aceite, gris celeste


def pared_aula(img, R):
    n = ruido(W, H, 26, 505)
    n2 = ruido(W, H, 9, 508)
    rect(img, 0, 0, W - 1, 5, c("#5c4a40"))                           # la viga del techo
    for x in range(W):
        P(img, x, 5, c("#3e302a"))
        if hsh(x // 5, 0, 2) % 4 == 0:
            P(img, x, 2, c("#7a6454"))
        if x % 60 == 40:
            rect(img, x, 0, x + 3, 5, c("#3e302a"))
    for y in range(6, PISO_A):
        for x in range(W):
            v = n[y, x] * 0.7 + n2[y, x] * 0.3
            if y < 76:
                col = PARED_A[2] if v < 0.56 else PARED_A[1]
                if v < 0.3:
                    col = PARED_A[3]
                if y < 9 or (y < 30 and n2[y, x] + (30 - y) * 0.02 > 0.88):
                    col = c("#b8a880")
                    if hsh(x, y, 9) % 7 == 0:
                        col = c("#8e8a64")
                elif y < 40 and n2[y, x] + (40 - y) * 0.016 > 0.8:
                    col = PARED_A[0]
            else:
                col = ZOC_A[1] if v < 0.6 else ZOC_A[0]
                if v < 0.3:
                    col = ZOC_A[2]
                if y == 76:
                    col = ZOC_A[0]
                if y == 77:
                    col = ZOC_A[3]
                if hsh(x // 2, y, 77) % 41 == 0:
                    col = ZOC_A[3]                                     # rayones de los bancos
                if y >= 96:
                    col = c("#6e625a") if y > 96 else c("#8a7e72")     # zócalo de granito
            P(img, x, y, col)
    L = capa()
    ladrillos(L, 0, 6, W - 1, PISO_A - 1, tonos=tn("#8c4a2e", "#b06238", "#c87a4a", "#dc9a6c", "#e8b48c"),
              junta=c("#d8c4a4"))
    la = np.array(L)
    a = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    zona = (yy >= 6) & (yy < 96)
    for (cx, cy, rx, ry) in ((30, 12, 12, 5), (310, 84, 9, 6), (468, 46, 9, 9), (96, 86, 6, 5), (232, 12, 9, 3)):
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n2 - 0.5) * 1.3
        a[(d < 1.45) & zona] = CEMENTO[2]
        a[(d < 1.3) & zona & ((xx + yy) % 3 == 0)] = CEMENTO[1]
        a[(d < 0.85) & zona] = la[(d < 0.85) & zona]
    img.paste(Image.fromarray(a, "RGBA"))
    for k in range(60):                                              # cinta scotch vieja y agujeros de chinches
        x, y = 8 + hsh(k, 1, 404) % 464, 10 + hsh(k, 2, 404) % 62
        if k % 4 == 0:
            rect(img, x, y, x + 2, y, c("#e0d090"))
        else:
            P(img, x, y, PARED_A[0])


def piso_aula(img, R):
    """Mosaico granítico, como el del comedor, con el camino gastado de la puerta al pizarrón."""
    n = ruido(W, H, 30, 512)
    n2 = ruido(W, H, 7, 513)
    TW, TH = 16, 10
    otra = tn("#8a6a56", "#a8846c", "#bc9a80", "#ccae94", "#d8c0a8")
    for y in range(PISO_A, H):
        for x in range(W):
            tx, ty = x // TW, (y - PISO_A) // TH
            lx, ly = x % TW, (y - PISO_A) % TH
            h = hsh(tx, ty, 131) % 100
            k = 2 if h < 58 else 3 if h < 82 else 1
            ton = otra if h % 23 == 5 else PG
            col = ton[k]
            g = hsh(x, y, 15) % 37
            if g < 3:
                col = ton[k - 1]
            elif g < 5:
                col = ton[k + 1]
            elif g == 5:
                col = c("#7a6c5e")
            elif g == 6:
                col = c("#b08a70")
            if lx == 0 or ly == 0:
                col = ton[k + 1]
            if lx == TW - 1 or ly == TH - 1:
                col = c("#7c7062") if hsh(x, y, 8) % 6 else c("#5e544a")
            else:
                if n2[y, x] > 0.76 and (x + y) % 2:
                    col = ton[k - 1]
                if h % 11 == 0 and (lx - 2) == (ly * 2 + h % 5) % 13:
                    col = c("#6e625a")
                if h % 17 == 3 and lx >= 11 and ly >= 6 and (lx - 11) + (ly - 6) >= 5:
                    col = c("#6e625a")
            if n[y, x] > 0.72 and hsh(x, y, 2) % 4 == 0 and lx not in (0, TW - 1):
                col = c("#cfa27a") if hsh(x, y, 4) % 2 else c("#dcb690")    # tierra colorada de las zapatillas
            P(img, x, y, col)
    yy, xx = np.mgrid[0:H, 0:W]                                      # las marcas de las patas de los bancos
    for k in range(40):
        x, y = 20 + hsh(k, 1, 606) % 440, PISO_A + 12 + hsh(k, 2, 606) % 140
        linea(img, [(x, y), (x + 3 + k % 4, y + (k % 3) - 1)], c("#8a7e70"))


def letrero_tiza(img, x, y, txt, col, sem=0):
    """Letras de tiza: cada tanto un pixel flojo."""
    L = capa()
    texto(L, x, y, txt, col)
    a = np.array(L)
    for yy_ in range(y, y + 5):
        for xx_ in range(x, x + ancho(txt) + 1):
            if a[yy_, xx_, 3] and hsh(xx_, yy_, sem) % 11 == 0:
                a[yy_, xx_] = (col[0] - 50, col[1] - 40, col[2] - 40, 255)
    img.alpha_composite(Image.fromarray(a, "RGBA"))


def pizarron(img, R):
    x0, y0, x1, y1 = PIZARRON
    L = capa()
    rect(L, x0, y0, x1, y1, MADERA[2])
    rect(L, x0, y0, x1, y0, MADERA[3])
    rect(L, x0, y1, x1, y1, MADERA[1])
    n = ruido(W, H, 11, 707)
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            v = n[y, x]
            col = PIZ[1] if v < 0.6 else PIZ[0]
            if v < 0.34:
                col = PIZ[2]                                           # tiza mal borrada
            if v < 0.22 and (x + y) % 2:
                col = c("#74967c")
            P(L, x, y, col)
    rect(L, x0 - 1, y1 + 1, x1 + 1, y1 + 2, MADERA[3])                # la repisa de las tizas
    rect(L, x0 - 1, y1 + 3, x1 + 1, y1 + 3, MADERA[1])
    sello(img, L)
    bl, am, ro, ce = c("#f0f2e6"), c("#f2dc86"), c("#f2a4b8"), c("#a8d8e4")
    # el título
    tx = x0 + 8
    letrero_tiza(img, tx, y0 + 6, "MISION LOTE 20", bl, 1)
    P(img, tx + 18, y0 + 4, bl)                                       # el acento de MISIÓN
    P(img, tx + 19, y0 + 3, bl)
    for x in range(tx - 1, tx + ancho("MISION LOTE 20") + 2):          # subrayado doble, a pulso
        P(img, x, y0 + 12 + round(0.8 * math.sin(x / 5.0)), am)
        if x % 9 < 7:
            P(img, x, y0 + 14 + round(0.8 * math.sin(x / 6.0 + 1)), am)
    # el horario del día
    for k, (hora, que) in enumerate((("8:30", "MISIONAR"), ("13", "ALMUERZO"), ("15", "COLONIA"), ("19", "MISA"))):
        y = y0 + 18 + k * 7
        letrero_tiza(img, tx + 15 - ancho(hora), y, hora, am, 3 + k)
        letrero_tiza(img, tx + 20, y, que, bl, 7 + k)
        P(img, tx + 17, y + 2, bl)
    # a la derecha: la cruz con rayos, el corazón, flores de alguien que se aburría
    cx, cy = x0 + 96, y0 + 14
    rect(img, cx, cy - 6, cx + 1, cy + 9, bl)
    rect(img, cx - 4, cy - 2, cx + 5, cy - 1, bl)
    for (dx, dy) in ((-7, -7), (8, -7), (-8, 1), (9, 1), (-6, -5), (7, -5), (0, -9), (1, -9)):
        P(img, cx + dx, cy + dy, am)
    hx, hy = x0 + 118, y0 + 9
    for j, fila in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for i, b in enumerate(fila):
            if b == "1" and (j in (0, 5) or i in (0, 6) or fila[max(0, i - 1)] == "0" or fila[min(6, i + 1)] == "0"
                             or hsh(i, j, 9) % 3 == 0):
                P(img, hx + i, hy + j, ro)
    letrero_tiza(img, x0 + 110, y0 + 20, "JESUS", ce, 21)
    letrero_tiza(img, x0 + 106, y0 + 27, "TE AMA", ce, 22)
    for (fx, col) in ((x0 + 138, ro), (x0 + 146, am), (x0 + 153, ce)):
        fy = y0 + 36 + (fx % 3)
        rect(img, fx, fy + 2, fx, fy + 8, c("#a8d4a0"))
        P(img, fx + 1, fy + 5, c("#a8d4a0"))
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            P(img, fx + dx, fy + dy, col)
        P(img, fx, fy, bl)
    # un sol y una carita arriba a la derecha
    sx, sy = x1 - 16, y0 + 11
    for a_ in range(0, 360, 30):
        P(img, round(sx + 3.5 * math.cos(math.radians(a_))), round(sy + 3.5 * math.sin(math.radians(a_))), am)
    for a_ in range(0, 360, 45):
        P(img, round(sx + 6 * math.cos(math.radians(a_))), round(sy + 6 * math.sin(math.radians(a_))), am)
    P(img, sx - 1, sy - 1, am)
    P(img, sx + 1, sy - 1, am)
    rect(img, sx - 1, sy + 1, sx + 1, sy + 1, am)
    # cuentas del año, mal borradas
    fant = c("#6c8c74")
    texto(img, x1 - 44, y1 - 14, "24 : 3", fant)
    texto(img, x0 + 62, y0 + 34, "LUNES", fant)
    # las tizas y el borrador en la repisa
    rect(img, x0 + 20, y1, x0 + 23, y1, bl)
    rect(img, x0 + 27, y1, x0 + 29, y1, ro)
    rect(img, x0 + 60, y1, x0 + 61, y1, am)
    L = capa()
    rect(L, x1 - 30, y1 - 2, x1 - 22, y1, c("#6a5a50"))
    rect(L, x1 - 30, y1 - 2, x1 - 22, y1 - 2, PALO[2])
    sello(img, L)


def mapa_argentina(img):
    x0, y0, w, h = 56, 17, 30, 46
    L = capa()
    rect(L, x0, y0, x0 + w - 1, y0 + h - 1, c("#b8dce4"))
    rect(L, x0 - 1, y0 - 2, x0 + w, y0 - 1, MADERA[2])                # varillas
    rect(L, x0 - 1, y0 + h, x0 + w, y0 + h + 1, MADERA[2])
    # la silueta, fila por fila (x0, x1) relativas
    filas = [(9, 15), (8, 17), (8, 19), (8, 20), (7, 21), (7, 21), (7, 20), (6, 19), (6, 18), (6, 18), (6, 19),
             (6, 20), (6, 20), (5, 19), (5, 18), (5, 18), (5, 17), (5, 17), (5, 16), (5, 15), (5, 14), (5, 13),
             (5, 13), (5, 12), (5, 12), (5, 11), (5, 11), (5, 10), (5, 10), (6, 10), (6, 9), (6, 9), (6, 10),
             (7, 10), (7, 9), (8, 10), (8, 11), (10, 12)]
    prov = [c("#f2d488"), c("#f0b0a0"), c("#c4dc9c"), c("#e8c8e0"), c("#f6e4b0")]
    for j, (a, b) in enumerate(filas):
        for i in range(a, b + 1):
            col = prov[hsh(i // 4, j // 5, 303) % 5]
            if i == a or i == b:
                col = c("#a88a5a")
            P(L, x0 + 2 + i, y0 + 4 + j, col)
    P(L, x0 + 20, y0 + 7, ROJO[1])                                    # ¡acá estamos!: el Chaco
    P(L, x0 + 21, y0 + 7, ROJO[1])
    P(L, x0 + 20, y0 + 8, ROJO[1])
    rect(L, x0 + 22, y0 + 36, x0 + 24, y0 + 37, c("#f2d488"))         # las Malvinas
    rect(L, x0 + 2, y0 + 1, x0 + w - 3, y0 + 2, c("#4a78b8"))         # título
    for k in range(18):                                              # quebrada de tanto enrollarla
        P(L, x0 + hsh(k, 1, 9) % w, y0 + 14 + (k % 2) * 16, c("#a0c8d0"))
    sello(img, L)
    linea(img, [(x0 + 2, y0 - 3), (x0 + w // 2, y0 - 8), (x0 + w - 3, y0 - 3)], PALO[1])
    P(img, x0 + w // 2, y0 - 9, HIERRO[0])


def abecedario(img):
    x0, y0 = 14, 20
    L = capa()
    rect(L, x0, y0, x0 + 32, y0 + 42, c("#f6efd8"))
    rect(L, x0, y0, x0 + 32, y0 + 5, ROJO[1])
    for i in range(3, 30, 4):
        P(L, x0 + i, y0 + 2, CAL[3])
        P(L, x0 + i + 1, y0 + 3, CAL[3])
    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    cols = (ROJO[0], AZUL[0], VERDE[0], c("#a8306a"), c("#c8642a"))
    for k, ch in enumerate(letras):
        fx, fy = k % 6, k // 6
        texto(L, x0 + 3 + fx * 5, y0 + 8 + fy * 7, ch, cols[(fx + fy) % 5])
    rect(L, x0 + 14, y0 + 37, x0 + 30, y0 + 40, c("#e6d488"))         # se despegó y la arreglaron con cinta
    sello(img, L)
    for (x, y) in ((x0, y0), (x0 + 31, y0), (x0, y0 + 41)):
        rect(img, x - 1, y - 1, x + 1, y, c("#e6d488"))


def lamina_solar(img):
    x0, y0 = 420, 12
    L = capa()
    rect(L, x0, y0, x0 + 38, y0 + 26, c("#2f3a5a"))
    elipse(L, x0 + 5, y0 + 13, 4.5, 4.5, AMAR[1])
    P(L, x0 + 4, y0 + 12, AMAR[2])
    for k, (d, col, r) in enumerate(((9, c("#b8a08a"), 0), (13, c("#e8b46a"), 0), (17, CELE[1], 1), (21, ROJO[1], 0),
                                     (26, c("#d8a878"), 1), (31, c("#e8d488"), 1), (35, CELE[2], 0))):
        y = y0 + 13 + (3 if k % 2 else -3) + (k % 3)
        P(L, x0 + d, y, col)
        if r:
            P(L, x0 + d + 1, y, col)
            P(L, x0 + d, y + 1, col)
            P(L, x0 + d + 1, y + 1, col)
        if k == 5:
            rect(L, x0 + d - 1, y + 2, x0 + d + 2, y + 2, c("#f6ecb8"))
    for k in range(12):
        P(L, x0 + 2 + hsh(k, 1, 77) % 35, y0 + 1 + hsh(k, 2, 77) % 24, CAL[3] if k % 3 else c("#8a94b8"))
    rect(L, x0, y0 + 23, x0 + 38, y0 + 26, c("#f6efd8"))
    for x in range(x0 + 3, x0 + 34, 2):
        if hsh(x, 1, 3) % 4:
            P(L, x, y0 + 25, c("#5a5a6a"))
    sello(img, L)
    rect(img, x0 + 18, y0 - 1, x0 + 20, y0, c("#e6d488"))


def cosas_de_pared_aula(img, R):
    pizarron(img, R)
    mapa_argentina(img)
    abecedario(img)
    lamina_solar(img)
    # el crucifijo
    L = capa()
    rect(L, 185, 8, 187, 20, MADERA[1])
    rect(L, 182, 11, 190, 13, MADERA[1])
    rect(L, 186, 9, 186, 19, MADERA[2])
    rect(L, 183, 12, 189, 12, MADERA[2])
    rect(L, 186, 11, 186, 15, c("#e8dcc0"))
    rect(L, 184, 12, 188, 12, c("#e8dcc0"))
    sello(img, L)
    # el reloj, parado a las 10 y 10
    L = capa()
    elipse(L, 248.5, 13.5, 5, 5, CAL[3])
    sello(img, L, HIERRO[1])
    P(img, 248, 13, NEGRO)
    P(img, 247, 12, NEGRO)
    P(img, 246, 11, NEGRO)
    P(img, 249, 12, NEGRO)
    P(img, 250, 11, NEGRO)
    # el prócer: Belgrano en un cuadrito, torcido
    L = capa()
    rect(L, 285, 46, 299, 64, MADERA[2])
    rect(L, 287, 48, 297, 62, c("#d8d0b8"))
    rect(L, 290, 51, 294, 55, PIEL[1])
    rect(L, 290, 50, 294, 51, c("#4a3a30"))
    rect(L, 288, 56, 296, 62, c("#2f3a5a"))
    rect(L, 291, 56, 293, 58, CAL[3])
    sello(img, L)
    P(img, 292, 44, HIERRO[0])
    # llave de luz, perilla del ventilador, y un enchufe con la zapatilla y los cargadores
    L = capa()
    rect(L, 91, 52, 95, 58, c("#e8e0cc"))
    rect(L, 92, 54, 93, 56, c("#b8b0a0"))
    rect(L, 91, 62, 95, 68, c("#e8e0cc"))
    elipse(L, 93.5, 65.5, 1.5, 1.5, IND[1])
    sello(img, L, c("#8a7e6e"))
    rect(img, 93, 6, 93, 51, c("#c8b890"))                            # el cablecanal
    L = capa()
    rect(L, 306, 88, 310, 93, c("#e8e0cc"))
    P(L, 307, 90, IND[0])
    P(L, 309, 90, IND[0])
    sello(img, L, c("#8a7e6e"))
    # el ventanal
    x0, y0, x1, y1 = VENT_A
    L = capa()
    rect(L, x0 - 3, y0 - 3, x1 + 3, y1 + 2, c("#aeb8a2"))             # marco de chapa verde agua
    rect(L, x0 - 3, y0 - 3, x1 + 3, y0 - 3, c("#cfd3bf"))
    rect(L, x0 - 1, y0 - 1, x1 + 1, y1, c("#6e7a68"))
    medio = y0 + 22                                                  # la persiana, a medio bajar
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y <= medio:
                k = (y - y0) % 3
                col = c("#d8cca4") if k == 0 else c("#bfb088") if k == 1 else c("#fffbe6")   # rendijas de sol
                if k == 2 and hsh(x // 7, y, 5) % 6 == 0:
                    col = c("#bfb088")
            else:
                t = (y - medio) / (y1 - medio)
                col = c("#ffffff") if t < 0.62 else c("#fffdf0") if t < 0.84 else c("#fdf2cc")
                if t > 0.84 and hsh(x // 5, y, 4) % 5 == 0:
                    col = c("#f2deb0")
            P(L, x, y, col)
    rect(L, x0, medio + 1, x1, medio + 2, c("#8e7e5c"))               # el zócalo de la persiana
    for x in range(x0 + 4, x1, 7):                                   # reja
        rect(L, x, medio + 3, x, y1, c("#7a6e64"))
    rect(L, x0, y1 - 12, x1, y1 - 12, c("#7a6e64"))
    cxm = (x0 + x1) // 2
    rect(L, cxm - 1, y0, cxm + 1, y1, c("#aeb8a2"))
    rect(L, cxm + 1, y0, cxm + 1, y1, c("#6e7a68"))
    rect(L, x0 - 5, y1 + 3, x1 + 5, y1 + 4, CEMENTO[3])               # alféizar
    rect(L, x0 - 5, y1 + 5, x1 + 5, y1 + 5, CEMENTO[1])
    rect(L, x1 + 2, y0 + 2, x1 + 2, y0 + 30, c("#e8e0cc"))            # la cinta de la persiana
    sello(img, L)
    L = capa()                                                       # en el alféizar: protector, repelente, una vela
    rect(L, x0 + 8, y1 - 5, x0 + 11, y1 + 2, NARANJA[1])
    rect(L, x0 + 8, y1 - 7, x0 + 11, y1 - 6, CAL[3])
    rect(L, x0 + 9, y1 - 2, x0 + 10, y1 - 1, CAL[3])
    rect(L, x0 + 15, y1 - 6, x0 + 17, y1 + 2, VERDE[1])
    rect(L, x0 + 15, y1 - 8, x0 + 17, y1 - 7, NEGRO)
    rect(L, x0 + 15, y1 - 3, x0 + 17, y1 - 2, AMAR[1])
    rect(L, x1 - 12, y1 - 2, x1 - 10, y1 + 2, CAL[3])
    P(L, x1 - 11, y1 - 3, IND[0])
    sello(img, L)
    # la guitarra no: ésta es de las chicas: un tender improvisado en un clavo, con una remera
    L = capa()
    rect(L, 302, 52, 303, 53, HIERRO[0])
    sello(img, L)


def pupitres(img, R):
    """Los bancos y las sillas, apilados contra el rincón para hacer lugar."""
    CA = tn("#2e2a28", "#4e4a46", "#6e6a64")
    VF = tn("#6a8a70", "#8aa88c", "#a8c0a4")                           # fórmica verde de pupitre

    def pupitre(x, yb, patas_arriba=False):
        L = capa()
        if not patas_arriba:
            rect(L, x, yb - 15, x + 17, yb - 12, VF[1])                # tapa
            rect(L, x, yb - 15, x + 17, yb - 15, VF[2])
            rect(L, x, yb - 11, x + 17, yb - 11, PALO[1])
            rect(L, x + 2, yb - 9, x + 15, yb - 8, CA[1])              # rejilla portalibros
            for px in (x + 1, x + 15):
                rect(L, px, yb - 10, px + 1, yb, CA[1])
                P(L, px, yb - 4, OXIDO[1])
            rect(L, x + 3, yb - 3, x + 14, yb - 3, CA[0])
            P(L, x + 5, yb - 14, VF[0])
            P(L, x + 11, yb - 13, PALO[2])                             # grabado con compás
        else:
            rect(L, x, yb - 2, x + 17, yb, PALO[2])                    # la tapa, de abajo
            rect(L, x, yb - 2, x + 17, yb - 2, PALO[3])
            for px in (x + 1, x + 15):
                rect(L, px, yb - 13, px + 1, yb - 3, CA[1])
                rect(L, px, yb - 14, px + 1, yb - 14, NEGRO)
            rect(L, x + 2, yb - 6, x + 15, yb - 5, CA[1])
            rect(L, x + 3, yb - 10, x + 14, yb - 10, CA[0])
            P(L, x + 8, yb - 1, ROSA[1])                               # un chicle pegado
        sello(img, L)

    def silla(x, yb, n_=1):
        L = capa()
        for k in range(n_):
            y = yb - k * 4
            rect(L, x, y - 21, x + 9, y - 16, PALO[2])                 # respaldo
            rect(L, x, y - 21, x + 9, y - 21, PALO[3])
            rect(L, x, y - 15, x, y - 9, CA[1])
            rect(L, x + 9, y - 15, x + 9, y - 9, CA[1])
            rect(L, x - 1, y - 10, x + 10, y - 8, PALO[2])             # asiento
            rect(L, x - 1, y - 10, x + 10, y - 10, PALO[3])
        rect(L, x, yb - 7, x, yb, CA[1])
        rect(L, x + 9, yb - 7, x + 9, yb, CA[1])
        rect(L, x + 1, yb - 3, x + 8, yb - 3, CA[0])
        sello(img, L)

    silla(394, 110, 5)
    for x in (411, 431, 451):
        pupitre(x, 96, False)
    pupitre(413, 81, True)
    pupitre(433, 81, True)
    pupitre(453, 81, True)
    for x in (409, 429, 449):
        pupitre(x, 112, False)
    # arriba de la pila: una mochila y una pelota de vóley
    L = capa()
    rect(L, 438, 59, 447, 67, VIOLETA[1])
    rect(L, 438, 59, 447, 60, VIOLETA[2])
    rect(L, 440, 63, 445, 66, VIOLETA[0])
    borrar(L, 438, 59)
    borrar(L, 447, 59)
    sello(img, L)


def escritorio(img, R):
    """El escritorio de la maestra contra la pared: la base de operaciones (agua, mate, cargadores)."""
    x0, x1 = 196, 250
    L = capa()
    rect(L, x0, 86, x1, 93, PALO[2])                                  # tapa
    rect(L, x0, 86, x1, 86, PALO[3])
    for x in range(x0 + 2, x1, 5):
        P(L, x, 88 + hsh(x, 1, 5) % 4, PALO[1])
    rect(L, x0, 94, x1, 95, PALO[1])
    rect(L, x0 + 1, 96, x1 - 1, 110, MADERA[2])                       # frente
    rect(L, x0 + 1, 96, x1 - 1, 96, MADERA[1])
    rect(L, x0 + 4, 99, x0 + 22, 107, MADERA[3])                      # cajones
    rect(L, x0 + 4, 103, x0 + 22, 103, MADERA[1])
    P(L, x0 + 13, 101, BRONCE[1])
    P(L, x0 + 13, 105, BRONCE[1])
    rect(L, x0 + 1, 111, x0 + 3, 113, MADERA[1])
    rect(L, x1 - 3, 111, x1 - 1, 113, MADERA[1])
    sello(img, L)
    L = capa()                                                       # el bidón de agua
    rect(L, x0 + 4, 74, x0 + 12, 90, c("#b8dcec"))
    rect(L, x0 + 4, 74, x0 + 5, 90, c("#e4f4f8"))
    rect(L, x0 + 4, 80, x0 + 12, 90, c("#8cc4dc"))
    rect(L, x0 + 5, 80, x0 + 5, 90, c("#c4e4f0"))
    rect(L, x0 + 6, 71, x0 + 10, 73, AZUL[1])
    rect(L, x0 + 6, 84, x0 + 11, 86, CAL[3])
    sello(img, L)
    L = capa()                                                       # vasos apilados
    rect(L, x0 + 16, 82, x0 + 19, 90, ROJO[2])
    for y in (84, 86, 88):
        rect(L, x0 + 16, y, x0 + 19, y, CAL[3])
    sello(img, L)
    L = capa()                                                       # el termo y el mate
    rect(L, x0 + 26, 76, x0 + 30, 90, c("#3f6b4a"))
    rect(L, x0 + 26, 76, x0 + 26, 90, c("#6f9a5a"))
    rect(L, x0 + 26, 73, x0 + 30, 75, ALU[2])
    elipse(L, x0 + 36.5, 88, 2.5, 2.5, MADERA[2])
    rect(L, x0 + 35, 85, x0 + 38, 85, ALU[3])
    linea(L, [(x0 + 37, 85), (x0 + 40, 80)], ALU[2])
    sello(img, L)
    L = capa()                                                       # la Biblia y el cancionero
    rect(L, x0 + 43, 87, x0 + 51, 91, c("#6a2a2a"))
    rect(L, x0 + 43, 87, x0 + 51, 87, c("#8a3a3a"))
    rect(L, x0 + 44, 91, x0 + 51, 91, CAL[3])
    P(L, x0 + 47, 89, AMAR[1])
    rect(L, x0 + 44, 83, x0 + 50, 86, AMAR[2])
    rect(L, x0 + 45, 84, x0 + 48, 84, c("#8a7a3a"))
    sello(img, L)
    # la zapatilla en el piso con los celulares cargando
    L = capa()
    rect(L, 300, 104, 312, 106, CAL[3])
    for x in (302, 305, 308):
        P(L, x, 105, IND[0])
    rect(L, 298, 108, 300, 112, IND[0])
    rect(L, 304, 109, 306, 113, IND[0])
    rect(L, 311, 108, 313, 112, c("#e284a8"))
    P(L, 305, 110, c("#8ad0c4"))
    sello(img, L)
    for (a, b) in (((308, 96), (308, 103)), ((299, 107), (302, 106)), ((305, 108), (305, 106)), ((312, 107), (309, 106))):
        linea(img, [a, b], c("#e8e0cc"))


def colchoneta(img, cx, cy, tipo, tonm, cab, estado, bolsa=None, pelo=None, almo=None, forro=None, sem=0):
    """Una colchoneta acostada (46x16), con la cabecera a la izquierda ('i') o a la derecha ('d')."""
    w, h = 46, 16
    x0, y0 = cx - w // 2, cy - h // 2

    def X(i):
        return x0 + i if cab == "i" else x0 + w - 1 - i

    def px(L, i, j, col):
        P(L, X(i), y0 + j, col)

    def box(L, i0, j0, i1, j1, col):
        xa, xb = sorted((X(i0), X(i1)))
        rect(L, xa, y0 + j0, xb, y0 + j1, col)

    L = capa()
    if tipo == "gim":                                                # colchoneta de gimnasia, de cuerina
        box(L, 0, 0, w - 1, h - 1, tonm[1])
        box(L, 0, 0, w - 1, 0, tonm[2])
        box(L, 0, h, w - 1, h + 1, tonm[0])
        for i in (15, 30):
            box(L, i, 0, i, h + 1, tonm[0])
            box(L, i + 1, 1, i + 1, h - 1, tonm[2])
        for k in range(9):
            px(L, 1 + hsh(k, sem, 1) % 44, 1 + hsh(k, sem, 2) % 14, tonm[2] if k % 3 else c("#e8dcc0"))
        box(L, 0, h - 3, 2, h - 1, c("#e8dcc0"))                       # una punta rota: se ve la goma espuma
    elif tipo == "rayas":                                            # colchón de una plaza, de rayas
        box(L, 0, 0, w - 1, h - 1, c("#ece4d0"))
        for i in range(2, w, 4):
            box(L, i, 0, i, h - 1, tonm[1])
        for i in range(6, w, 10):
            for j in (4, 11):
                px(L, i, j, c("#a89878"))
        box(L, 0, h, w - 1, h + 2, c("#cfc4aa"))
        for i in range(2, w, 4):
            box(L, i, h, i, h + 2, tonm[0])
        box(L, 0, h, w - 1, h, c("#b8ac90"))
    elif tipo == "infl":                                             # colchón inflable
        box(L, 0, 0, w - 1, h - 1, tonm[1])
        for j in range(0, h, 4):
            box(L, 1, j, w - 2, j, tonm[2])
            box(L, 1, j + 3, w - 2, j + 3, tonm[0])
        box(L, 0, h, w - 1, h + 2, tonm[0])
        box(L, 0, h + 1, w - 1, h + 1, tonm[1])
        px(L, w - 3, h + 1, CAL[3])                                    # el pico
    else:                                                            # aislante finito, plateado
        box(L, 0, 0, w - 1, h - 1, tonm[1])
        for i in range(0, w, 2):
            for j in range(i % 4 // 2, h, 2):
                px(L, i, j, tonm[2])
        box(L, 0, h, w - 1, h, tonm[0])
    sello(img, L)
    if almo:                                                         # la almohada
        L = capa()
        box(L, 2, 3, 11, 12, almo[1])
        box(L, 2, 3, 11, 4, almo[2])
        box(L, 2, 12, 11, 12, almo[0])
        px(L, 5, 7, almo[0])
        px(L, 8, 9, almo[0])
        px(L, 7, 5, almo[0])
        for (i, j) in ((2, 3), (11, 3), (2, 12), (11, 12)):
            borrar(L, X(i), y0 + j)
        sello(img, L)
    if estado == "rena":                                             # la de Rena: libre, con su toallita doblada
        L = capa()
        box(L, 31, 5, 39, 10, c("#f6e4b0"))
        box(L, 31, 5, 39, 5, c("#fff6d8"))
        box(L, 31, 8, 39, 8, c("#e88a6a"))
        box(L, 31, 10, 39, 10, c("#d8c488"))
        sello(img, L)
        return
    if not bolsa:
        return
    forro = forro or AMAR
    L = capa()
    if estado == "duerme":                                           # un bulto adentro de la bolsa
        for i in range(13, 45):
            t = (i - 13) / 31.0
            medio = 7.5 + 1.3 * math.sin(t * 5.2 + sem)
            alto = 6.3 - 2.2 * t + 0.9 * math.sin(t * 9.0 + 1 + sem)
            if i < 15:
                alto -= 1.5
            for j in range(0, h):
                rel = (j + 0.5 - medio) / max(1.0, alto)
                if abs(rel) <= 1:
                    col = bolsa[2] if rel < -0.4 else bolsa[0] if rel > 0.5 else bolsa[1]
                    if i % 6 == 1 and j % 2 and abs(rel) < 0.9:
                        col = bolsa[0]                                 # costuras del acolchado
                    px(L, i, j, col)
        sello(img, L)
        L = capa()                                                   # el pelo desparramado en la almohada
        elipse(L, X(7) + (0.5 if cab == "i" else 0.5), y0 + 8, 4.6, 4.2, pelo[1])
        for (i, j) in ((4, 4), (3, 6), (2, 9), (3, 11), (5, 12), (6, 13), (9, 12), (10, 13), (2, 7)):
            px(L, i, j, pelo[1])
        for (i, j) in ((5, 5), (6, 5), (7, 4), (4, 7), (8, 6)):
            px(L, i, j, pelo[2])
        for (i, j) in ((5, 11), (7, 11), (9, 10), (4, 10), (3, 9)):
            px(L, i, j, pelo[0])
        box(L, 11, 7, 12, 10, PIEL[2])                                 # un poco de frente y la mejilla
        px(L, 12, 9, PIEL[1])
        px(L, 11, 10, PIEL[1])
        box(L, 14, 11, 15, 12, PIEL[2])                                # la mano, afuera de la bolsa
        px(L, 16, 12, PIEL[2])
        px(L, 15, 13, PIEL[1])
        sello(img, L)
    else:                                                            # la bolsa vacía, abierta y arrugada
        box(L, 14, 1, 44, 14, bolsa[1])
        box(L, 14, 1, 44, 2, bolsa[2])
        box(L, 14, 13, 44, 14, bolsa[0])
        for i in range(19, 44, 6):
            for j in range(2, 14, 2):
                px(L, i, j, bolsa[0])
        for j in range(1, 8):                                        # la solapa, dada vuelta: se ve el forro
            box(L, 14, j, 14 + (7 - j), j, forro[2] if j < 3 else forro[1])
            px(L, 14 + (7 - j), j, forro[0])
        for k in range(3):                                           # arrugas
            i = 26 + k * 6 + hsh(k, sem, 3) % 3
            for j in range(3 + k, 9 + k):
                px(L, i + (j % 3 == 0), j, bolsa[0] if k % 2 else bolsa[2])
        for i in range(15, 44, 2):
            px(L, i, 14, CAL[1])                                       # el cierre
        borrar(L, X(44), y0 + 1)
        borrar(L, X(44), y0 + 14)
        sello(img, L)


def mochila_piso(img, x, y, ton, abierta=True, sem=0):
    L = capa()
    rect(L, x, y, x + 9, y + 11, ton[1])
    rect(L, x, y, x + 9, y + 1, ton[2])
    rect(L, x + 9, y + 1, x + 9, y + 11, ton[0])
    rect(L, x + 2, y + 6, x + 7, y + 10, ton[0])
    rect(L, x + 2, y + 6, x + 7, y + 6, ton[2])
    P(L, x + 4, y + 8, CAL[3])
    borrar(L, x, y)
    borrar(L, x + 9, y)
    if abierta:                                                      # la boca abierta: asoma la ropa
        rect(L, x + 1, y - 2, x + 8, y + 1, NEGRO)
        ropa = (ROSA[1], CAL[3], CELE[1], AMAR[1], VERDE[2], NARANJA[1])
        for k in range(4):
            cxx = x + 1 + k * 2
            col = ropa[(k + sem) % len(ropa)]
            rect(L, cxx, y - 3 + (k + sem) % 2, cxx + 1, y - 1, col)
    rect(L, x - 1, y + 3, x - 1, y + 9, ton[0])                       # correas
    rect(L, x + 10, y + 3, x + 10, y + 9, ton[0])
    sello(img, L)


def botella(img, x, y, acostada=False):
    L = capa()
    if acostada:
        rect(L, x, y, x + 6, y + 2, c("#c4e4f0"))
        rect(L, x, y, x + 6, y, c("#eaf6fa"))
        rect(L, x + 7, y, x + 8, y + 2, AZUL[1])
        rect(L, x + 2, y + 1, x + 4, y + 2, c("#8cc4dc"))
    else:
        rect(L, x, y, x + 2, y + 7, c("#c4e4f0"))
        rect(L, x, y, x, y + 7, c("#eaf6fa"))
        rect(L, x, y + 3, x + 2, y + 7, c("#8cc4dc"))
        rect(L, x, y + 4, x + 2, y + 5, CAL[3])
        rect(L, x, y - 2, x + 2, y - 1, AZUL[1])
    sello(img, L)


def cositas_aula(img, R):
    """Lo que rodea cada colchoneta: mochilas, zapatillas, botellas, y las cosas con nombre propio."""
    def linterna(x, y):
        L = capa()
        rect(L, x, y, x + 5, y + 2, AMAR[1])
        rect(L, x + 6, y - 1, x + 7, y + 3, IND[1])
        P(L, x + 8, y + 1, CAL[3])
        rect(L, x + 2, y, x + 3, y + 2, IND[0])
        sello(img, L)

    def ropa(x, y, ton, w=8):
        L = capa()
        rect(L, x, y, x + w, y + 4, ton[1])
        rect(L, x, y, x + w, y, ton[2])
        rect(L, x, y + 2, x + w, y + 2, ton[0])
        rect(L, x, y + 5, x + w, y + 5, ton[0])
        sello(img, L)

    def libro(x, y, tapa, cruz=True):
        L = capa()
        rect(L, x, y, x + 5, y + 7, tapa)
        rect(L, x + 6, y + 1, x + 6, y + 7, CAL[3])
        if cruz:
            rect(L, x + 2, y + 1, x + 2, y + 5, AMAR[1])
            rect(L, x + 1, y + 2, x + 3, y + 2, AMAR[1])
        sello(img, L)

    def rosario(x, y):
        pts = [(0, 2), (1, 1), (2, 0), (4, 0), (5, 1), (6, 2), (6, 4), (5, 5), (4, 6), (2, 6), (1, 5), (0, 4)]
        for k, (dx, dy) in enumerate(pts):
            P(img, x + dx, y + dy, c("#6a4a8a") if k % 2 else c("#4a2f5a"))
        P(img, x + 3, y + 7, c("#4a2f5a"))
        rect(img, x + 3, y + 8, x + 3, y + 11, MADERA[1])
        rect(img, x + 2, y + 9, x + 4, y + 9, MADERA[1])

    def peluche(x, y):
        L = capa()
        elipse(L, x + 3, y + 3, 3, 2.6, c("#c89a6a"))
        elipse(L, x + 3, y + 8, 3.4, 3, c("#c89a6a"))
        P(L, x, y, c("#c89a6a"))
        P(L, x + 5, y, c("#c89a6a"))
        P(L, x + 2, y + 3, NEGRO)
        P(L, x + 4, y + 3, NEGRO)
        P(L, x + 3, y + 4, c("#e8c8a0"))
        rect(L, x + 2, y + 7, x + 4, y + 9, c("#e8c8a0"))
        sello(img, L)

    # --- bloque de la izquierda
    mochila_piso(img, 78, 118, AZUL, sem=1)
    zapatillas(img, 20, 143, ROSA)
    botella(img, 82, 136)
    mochila_piso(img, 142, 126, VERDE, sem=2)
    rosario(102 + 23, 127)                                           # el rosario sobre la almohada (cabecera a la derecha)
    libro(92, 144, c("#6a2a2a"))
    mochila_piso(img, 20, 180, NARANJA, abierta=False)
    linterna(80, 162)
    zapatillas(img, 82, 172, TURQ, "ojota")
    ropa(140, 160, ROSA)
    ropa(141, 154, CELE, w=7)
    botella(img, 152, 168, acostada=True)
    mochila_piso(img, 80, 196, VIOLETA, sem=3)
    zapatillas(img, 20, 214, GRISM)
    peluche(124, 197)
    mochila_piso(img, 142, 200, ROJO, sem=4)
    botella(img, 86, 212)
    # --- bloque de la derecha
    mochila_piso(img, 262, 130, TURQ, sem=5)
    libro(200, 146, c("#2f4f8a"), cruz=False)
    zapatillas(img, 196, 132, VIOLETA)
    botella(img, 264, 146, acostada=True)
    mochila_piso(img, 196, 188, ROSA, sem=6)
    zapatillas(img, 262, 196, CELE, "ojota")
    # lo de Rena: su mochila al lado, las zapatillas
    mochila_piso(img, 328, 190, tn("#2f5240", "#3f6b4a", "#6f9a5a"), sem=0)
    botella(img, 330, 206)
    mochila_piso(img, 398, 188, AMAR, sem=2)
    linterna(396, 206)
    zapatillas(img, 404, 211, ROJO)
    mochila_piso(img, 462, 190, AZUL, abierta=False)
    mochila_piso(img, 262, 228, NARANJA, sem=7)
    ropa(196, 236, VERDE)
    zapatillas(img, 264, 244, ROSA, "ojota")
    mochila_piso(img, 330, 228, VIOLETA, abierta=False)
    botella(img, 332, 246, acostada=True)
    libro(400, 232, c("#3f6b4a"), cruz=False)
    ropa(398, 244, AMAR, w=7)
    mochila_piso(img, 462, 230, ROSA, sem=8)
    # una toalla tendida a secar sobre una silla, al lado de la pila
    # la guitarra de las chicas no: una pelota de vóley en el rincón de la izquierda
    L = capa()
    elipse(L, 16.5, 108.5, 4.5, 4.5, CAL[3])
    linea(L, [(13, 106), (19, 111)], AMAR[1])
    linea(L, [(14, 111), (20, 107)], CELE[1])
    sello(img, L)
    # el tacho de basura y la escoba
    L = capa()
    rect(L, 60, 100, 68, 111, c("#7c8894"))
    rect(L, 60, 100, 60, 111, c("#a4b0b8"))
    rect(L, 59, 99, 69, 100, c("#5a6470"))
    P(L, 63, 98, CAL[3])
    P(L, 66, 98, AMAR[1])
    sello(img, L)
    escoba(img, 74, 112)


COLCHONETAS = [
    # cx, cy, tipo, tono, cabecera, estado, bolsa, pelo, almohada, forro
    (52, 132, "gim", AZUL, "i", "duerme", ROJO, "castaño", CAL, None),
    (112, 132, "rayas", CELE, "d", "vacia", VERDE, None, tn("#c8a8b8", "#f0d0dc", "#fce8f0"), AMAR),
    (52, 168, "infl", GRISM, "i", "vacia", NARANJA, None, CAL, CELE),
    (112, 168, "gim", VERDE, "d", "duerme", VIOLETA, "rubio", tn("#b8c4a0", "#dce6c4", "#f0f6e0"), None),
    (52, 204, "rayas", ROJO, "i", "vacia", AZUL, None, CAL, ROJO),
    (112, 204, "gim", ROJO, "d", "vacia", TURQ, None, tn("#c8b890", "#f0e0b0", "#fcf2d4"), NARANJA),
    (232, 140, "gim", AZUL, "i", "vacia", ROSA, None, CAL, VIOLETA),
    (232, 200, "ais", tn("#7a94a8", "#a8c0cc", "#d0e0e4"), "i", "vacia", VERDE, None, CELE, AMAR),
    (300, 200, "gim", VERDE, "i", "rena", None, None, CAL, None),
    (368, 200, "infl", tn("#3a5a8a", "#5a80b4", "#8aa8d4"), "i", "duerme", TURQ, "negro", CAL, None),
    (436, 200, "rayas", VERDE, "d", "vacia", ROJO, None, tn("#a8b8d0", "#d0dcec", "#ecf2f8"), AMAR),
    (232, 240, "rayas", CELE, "i", "vacia", NARANJA, None, CAL, CELE),
    (300, 240, "gim", ROJO, "i", "vacia", AZUL, None, tn("#c8a8b8", "#f0d0dc", "#fce8f0"), AMAR),
    (368, 240, "ais", tn("#7a94a8", "#a8c0cc", "#d0e0e4"), "d", "vacia", VIOLETA, None, CAL, ROSA),
    (436, 240, "gim", AZUL, "d", "vacia", VERDE, None, CAL, NARANJA),
]


def pared_de_abajo(img):
    """El canto de la pared de la puerta (estamos parados ahí) y la puerta abierta a la galería."""
    xa, xb = PUERTA_A
    rect(img, 0, 264, W - 1, H - 1, c("#5c4a40"))
    rect(img, 0, 264, W - 1, 264, c("#7a6454"))
    for x in range(0, W, 7):
        P(img, x + hsh(x, 1, 3) % 5, 266 + hsh(x, 2, 3) % 3, c("#4a3a32"))
    rect(img, xa, 264, xb, H - 1, CEMENTO[3])                         # el umbral, al sol de la galería
    rect(img, xa, 264, xb, 264, c("#ffffff"))
    for x in range(xa, xb + 1, 12):
        rect(img, x, 266, x, H - 1, BALD_R[2])
    rect(img, xa - 2, 262, xa - 1, H - 1, MADERA[2])                  # marco
    rect(img, xb + 1, 262, xb + 2, H - 1, MADERA[2])
    L = capa()                                                       # la hoja, abierta contra la pared
    rect(L, xb + 3, 258, xb + 27, 263, PVERDE[1])
    rect(L, xb + 3, 258, xb + 27, 258, PVERDE[2])
    rect(L, xb + 6, 260, xb + 13, 262, PVERDE[0])
    rect(L, xb + 16, 260, xb + 24, 262, PVERDE[0])
    P(L, xb + 26, 261, BRONCE[1])
    sello(img, L)


def luz_aula(img):
    """Penumbra de siesta; por la persiana a medio bajar entra el sol en rayas hasta la colchoneta de Rena."""
    yy, xx = np.mgrid[0:H, 0:W]
    blanco = (255, 255, 242)
    x0, y0, x1, y1 = VENT_A
    medio = y0 + 22
    # el resplandor alrededor de la parte abierta
    d = np.maximum(np.maximum(x0 - 3 - xx, xx - (x1 + 3)), np.maximum(medio - yy, yy - (y1 + 5)))
    zona = (yy > 6) & (yy < PISO_A)
    img = mezclar(img, (d > 0) & (d <= 4) & zona, blanco, 0.40)
    img = mezclar(img, (d > 4) & (d <= 9) & ((xx + yy) % 2 == 0) & zona, blanco, 0.32)
    img = mezclar(img, (d > 9) & (d <= 15) & ((xx + yy * 2) % 4 == 0) & zona, blanco, 0.28)
    m = (xx >= x0) & (xx <= x1) & (yy > medio + 2) & (yy <= y1) & ((xx + yy) % 2 == 0)
    img = mezclar(img, m, blanco, 0.45)                                # la reja se come de luz
    # el rectángulo de sol en el piso: abajo de la ventana, entero (con la sombra de la reja); más lejos, en rayas
    corr = (yy - PISO_A) * 0.52
    dentro = (xx >= x0 + 2 - corr) & (xx <= x1 - 2 - corr)
    lleno = dentro & (yy >= PISO_A + 2) & (yy <= 146)
    rayas = dentro & (yy > 146) & (yy <= 196) & ((yy - 147) % 5 < 2)
    reja = (((xx + corr).astype(int) - x0) % 11 == 5) | (yy == 131)
    cruz = (xx >= (x0 + x1) // 2 - 2 - corr) & (xx <= (x0 + x1) // 2 + 1 - corr)
    borde = (xx >= x0 - corr) & (xx <= x1 - corr) & (yy >= PISO_A + 1) & (yy <= 147) & ~lleno
    todo = lleno | rayas | borde
    img = mezclar(img, (yy >= 6) & (yy < 264) & ~todo, (86, 68, 70), 0.13)            # el resto, en penumbra
    img = mezclar(img, lleno & ~cruz & ~reja, blanco, 0.70)
    img = mezclar(img, lleno & ~cruz & reja, blanco, 0.38)
    img = mezclar(img, (lleno & cruz) | (borde & ((xx + yy) % 2 == 0)), blanco, 0.22)
    img = mezclar(img, rayas & ~cruz, blanco, 0.62)
    img = mezclar(img, rayas & cruz, blanco, 0.2)
    img = mezclar(img, dentro & (yy > 146) & (yy <= 196) & ((yy - 147) % 5 == 2) & ((xx + yy) % 2 == 0), blanco, 0.2)
    # la claridad que entra por la puerta
    xa, xb = PUERTA_A
    ab = (263 - yy) * 0.7
    m = (yy >= 236) & (yy < 264) & (xx >= xa - ab) & (xx <= xb + ab * 1.6)
    img = mezclar(img, m, blanco, 0.26)
    img = mezclar(img, m & (yy >= 250), blanco, 0.2)
    # polvo flotando en el rayo
    R = random.Random(77)
    for _ in range(34):
        y = R.randint(50, 192)
        x = int(R.randint(x0 + 2, x1 - 2) - max(0, y - PISO_A) * 0.52 - (0 if y >= PISO_A else 0))
        P(img, x, y, c("#fffff4"))
        if R.random() < 0.25:
            P(img, x + 1, y, c("#fff6d8"))
    return img


def sombras_aula(img):
    """Sombra de contacto bajo los muebles de la pared."""
    yy, xx = np.mgrid[0:H, 0:W]
    m = (yy >= PISO_A) & (yy <= PISO_A + 1) & ~((xx > 192) & (xx < 254)) & (xx < 390)
    m |= (yy >= 111) & (yy <= 114) & (xx >= 194) & (xx <= 252)
    m |= (yy >= 113) & (yy <= 116) & (xx >= 406) & (xx <= 472)
    m |= (yy >= 111) & (yy <= 113) & (xx >= 391) & (xx <= 406)
    return mezclar(img, m, (110, 52, 44), 0.3)


def aula():
    R = random.Random(1500)
    img = Image.new("RGBA", (W, H), PARED_A[2])
    pared_aula(img, R)
    piso_aula(img, R)
    cosas_de_pared_aula(img, R)
    escritorio(img, R)
    pupitres(img, R)
    img = sombras_aula(img)
    for k, (cx, cy, tipo, tonm, cab, est, bolsa, pelo, almo, forro) in enumerate(COLCHONETAS):
        yy, xx = np.mgrid[0:H, 0:W]                                  # sombrita bajo cada colchoneta
        m = (xx >= cx - 23) & (xx <= cx + 24) & (yy >= cy + 9) & (yy <= cy + 12)
        img = mezclar(img, m, (110, 52, 44), 0.25)
        colchoneta(img, cx, cy, tipo, tonm, cab, est, bolsa, PELOS.get(pelo), almo, forro, sem=k)
    cositas_aula(img, R)
    pared_de_abajo(img)
    img = luz_aula(img)
    return img


def ventilador_techo():
    """Ventilador de techo, 3 cuadros de 40x40 (las tres palas giran 40° por cuadro: el ciclo cierra)."""
    hoja = capa(120, 40)
    pala = tn("#a89878", "#d8caa4", "#efe4c4")
    for f in range(3):
        L = capa(40, 40)
        cx, cy = 20, 25
        rect(L, 19, 0, 20, cy - 4, IND[2])                            # el caño
        rect(L, 19, 0, 19, cy - 4, IND[3])
        rect(L, 17, 0, 22, 1, IND[2])                                 # florón
        d = ImageDraw.Draw(L)
        for k in range(3):
            ang = math.radians(f * 40 + k * 120 + 10)

            def pr(r, w_):
                return (cx + r * math.cos(ang) - w_ * math.sin(ang),
                        cy + (r * math.sin(ang) + w_ * math.cos(ang)) * 0.52)
            d.line([pr(3, 0), pr(7, 0)], fill=IND[2], width=1)        # el brazo
            d.polygon([pr(6, -2.0), pr(18, -4.0), pr(18.6, 0), pr(18, 4.0), pr(6, 2.0)],
                      fill=pala[1] if math.sin(ang) > -0.3 else pala[0])
            d.line([pr(7, -1.6), pr(17.5, -3.4)], fill=pala[2], width=1)
        L = contornear(L)
        T = capa(40, 40)                                             # el motor
        elipse(T, cx, cy - 1, 5, 3.4, c("#d8d0b8"))
        elipse(T, cx, cy + 1.5, 3.6, 2.2, c("#b8ae94"))
        rect(T, cx - 4, cy - 2, cx - 2, cy - 2, c("#f4eeda"))
        P(T, cx, cy + 4, IND[1])                                      # la cadenita
        P(T, cx, cy + 5, IND[2])
        L.alpha_composite(contornear(T))
        hoja.alpha_composite(L, (f * 40, 0))
    return hoja


# ============================================================================= LAS CARTAS
CPAPEL = c("#f6efdc")
CBORDE = c("#5a4a44")
ORO = tn("#a8641a", "#d8962a", "#f2c14e", "#fbe69a")
COPA_R = tn("#8f2f3a", "#cf4a4a", "#ee7d6e")
ESP = tn("#2f4f8a", "#5a82c0", "#9cb8dc", "#dce8f4")
BAS = tn("#2e5234", "#4e8040", "#84b050", "#c0d880")
BASM = tn("#6b3e2e", "#9c5b3a", "#e0b07a")


def carta_base(palo=None, numero=None, sem=0):
    """Carta en blanco de 24x36 con el recuadro y sus pintas (interrupciones) según el palo, y el número."""
    im = capa(24, 36)
    rect(im, 1, 0, 22, 35, CPAPEL)
    rect(im, 0, 1, 23, 34, CPAPEL)
    for x in range(24):
        for y in range(36):
            borde = x in (0, 23) or y in (0, 35)
            esquina = (x in (0, 23) and y in (0, 35))
            if esquina:
                im.putpixel((x, y), (0, 0, 0, 0))
            elif borde or (x in (1, 22) and y in (1, 34)):
                im.putpixel((x, y), CBORDE)
    for k in range(9):                                               # gastada: manchitas, una esquina marcada
        x, y = 2 + hsh(k, sem, 41) % 20, 2 + hsh(k, sem, 42) % 32
        im.putpixel((x, y), c("#e6dcc0") if k % 3 else c("#d8cca8"))
    for (x, y) in ((1, 2), (2, 1), (22, 33), (21, 34)):
        im.putpixel((x, y), c("#e0d4b4"))
    if palo is None:
        return im
    cortes = {"oro": [], "copa": [(11, 12)], "espada": [(8, 9), (14, 15)], "basto": [(7, 8), (11, 12), (15, 16)]}[palo]
    linea_c = c("#3a3a5a")
    for x in range(3, 21):
        if not any(a <= x <= b for a, b in cortes):
            im.putpixel((x, 2), linea_c)
            im.putpixel((x, 33), linea_c)
    for y in range(3, 33):
        im.putpixel((2, y), linea_c)
        im.putpixel((21, y), linea_c)
    if numero is not None:
        txt = str(numero)
        w_ = ancho(txt)
        rect(im, 3, 3, 4 + w_, 9, CPAPEL)
        texto(im, 4, 4, txt, c("#2e2a3a"))
        T = capa(24, 36)                                             # el mismo, cabeza abajo, en la otra esquina
        texto(T, 4, 4, txt, c("#2e2a3a"))
        rect(im, 19 - w_, 26, 20, 32, CPAPEL)
        im.alpha_composite(T.rotate(180))
    return im


def moneda(im, cx, cy, grande=True):
    if grande:                                                       # 7x7
        forma = ["..ooo..", ".oYYYo.", "oYLyYYo", "oYyoyYo", "oYYyYYo", ".oYYYo.", "..ooo.."]
    else:                                                            # 5x5
        forma = [".ooo.", "oLYYo", "oYoYo", "oYYYo", ".ooo."]
    pal = {"o": ORO[0], "Y": ORO[2], "L": ORO[3], "y": ORO[1]}
    n_ = len(forma)
    for j, fila in enumerate(forma):
        for i, ch in enumerate(fila):
            if ch != ".":
                P(im, cx - n_ // 2 + i, cy - n_ // 2 + j, pal[ch])


def copa(im, x, y):
    forma = ["oRRRRRo", "YrRRRrY", "YYLYYYy", ".YLYYy.", "..YYy..", "...Y...", "...Y...", "..YYy..", ".oYYYo."]
    pal = {"o": ORO[0], "Y": ORO[2], "L": ORO[3], "y": ORO[1], "R": COPA_R[1], "r": COPA_R[0]}
    for j, fila in enumerate(forma):
        for i, ch in enumerate(fila):
            if ch != ".":
                P(im, x + i, y + j, pal[ch])


def espadita(im, x, y):
    """Espada chica de 3x9 (punta arriba)."""
    for j in range(6):
        P(im, x, y + j, ESP[1] if j % 2 else ESP[2])
    P(im, x, y, ESP[0])
    for i in (-1, 0, 1):
        P(im, x + i, y + 6, ORO[1])
    P(im, x, y + 7, COPA_R[1])
    P(im, x, y + 8, ORO[2])


def cartas():
    hoja = capa(24 * 9, 36)
    # 0: el dorso
    im = carta_base(sem=0)
    for y in range(2, 34):
        for x in range(2, 22):
            if x in (2, 21) or y in (2, 33):
                col = c("#2f4f8a")
            elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                col = c("#4a78b8")
            elif (x + y) % 4 == 2 and (x - y) % 4 == 2:
                col = c("#cf4a4a")
            else:
                col = c("#dce8f4")
            im.putpixel((x, y), col)
    for (x, y) in ((5, 7), (17, 26), (9, 30), (14, 5), (6, 20)):       # gastado de tanto barajar
        im.putpixel((x, y), c("#c8d4e4"))
    linea(im, [(15, 2), (21, 9)], c("#b8c8dc"))                       # una punta doblada
    cs = [im]
    # 1: el ancho de espada
    im = carta_base("espada", 1, 1)
    for y in range(5, 23):                                           # la hoja
        m = 0 if y < 7 else 1
        for x in range(11 - m, 13 + m):
            col = ESP[3] if x < 11 else ESP[2] if x == 11 else ESP[1]
            if x == 12 + m:
                col = ESP[0]
            P(im, x, y, col)
    P(im, 11, 4, ESP[2])
    P(im, 12, 4, ESP[0])
    for (x, y) in ((7, 22), (8, 23), (16, 23), (17, 22), (6, 21), (18, 21)):   # la guarda, curva y con bochas
        P(im, x, y, ORO[1])
    rect(im, 8, 23, 16, 24, ORO[2])
    rect(im, 8, 24, 16, 24, ORO[0])
    P(im, 6, 20, COPA_R[1])
    P(im, 18, 20, COPA_R[1])
    P(im, 12, 23, COPA_R[1])
    for y in range(25, 29):                                          # el puño
        P(im, 11, y, COPA_R[1] if y % 2 else ESP[1])
        P(im, 12, y, COPA_R[0] if y % 2 else ESP[0])
    rect(im, 10, 29, 13, 30, ORO[2])
    rect(im, 11, 31, 12, 31, ORO[1])
    P(im, 10, 29, ORO[3])
    # la cinta colorada enroscada en la hoja
    cinta = [(5, 12), (6, 11), (7, 10), (8, 10), (9, 11), (14, 13), (15, 13), (16, 12), (17, 12), (18, 13),
             (18, 16), (17, 17), (16, 17), (15, 16), (14, 16), (13, 17), (12, 17), (11, 18), (10, 18), (9, 19),
             (8, 19), (7, 18), (6, 18), (5, 19)]
    for (x, y) in cinta:
        P(im, x, y, COPA_R[1])
        P(im, x, y + 1, COPA_R[0])
    for (x, y) in ((5, 12), (18, 13), (5, 19)):                       # las puntas de la cinta, en cola de golondrina
        P(im, x, y + 2, COPA_R[1])
    cs.append(im)
    # 2: el tres de copa
    im = carta_base("copa", 3, 2)
    copa(im, 4, 10)
    copa(im, 13, 10)
    copa(im, 8, 21)
    cs.append(im)
    # 3: el cuatro de oro
    im = carta_base("oro", 4, 3)
    for (x, y) in ((7, 13), (16, 13), (7, 23), (16, 23)):
        moneda(im, x, y)
    for (x, y, col) in ((11, 18, COPA_R[1]), (12, 18, ESP[1]), (11, 17, ESP[1]), (12, 17, COPA_R[1]),
                        (10, 18, ORO[1]), (13, 17, ORO[1])):
        P(im, x, y, col)
    cs.append(im)
    # 4: el siete de oro
    im = carta_base("oro", 7, 4)
    moneda(im, 12, 6, False)
    for (x, y) in ((8, 12), (15, 12), (8, 18), (15, 18), (8, 24), (15, 24)):
        moneda(im, x, y, False)
    cs.append(im)
    # 5: el dos de basto: dos garrotes cruzados
    im = carta_base("basto", 2, 5)
    for sgn in (1, -1):
        for k in range(22):
            t = k / 21.0
            x = 11.5 + sgn * (t - 0.5) * 10
            y = 8 + t * 19
            for dx in (-1, 0, 1):
                col = BAS[2] if dx == -1 else BAS[1] if dx == 0 else BAS[0]
                P(im, round(x + dx), round(y), col)
        for t in (0.2, 0.5, 0.8):                                    # nudos y brotes
            x = 11.5 + sgn * (t - 0.5) * 10
            y = 8 + t * 19
            P(im, round(x + 2 * sgn), round(y - 1), BASM[1])
            P(im, round(x + 3 * sgn), round(y - 2), BAS[3])
            P(im, round(x), round(y), BASM[0])
        for t in (0.0, 1.0):                                         # las puntas cortadas
            x = 11.5 + sgn * (t - 0.5) * 10
            y = 8 + t * 19
            P(im, round(x), round(y), BASM[2])
            P(im, round(x + 1), round(y), BASM[1])
    cs.append(im)
    # 6: el once de copa: el caballo
    im = carta_base("copa", 11, 6)
    cab = ["........RRR.....",
           ".oRRRo.RRRRR....",
           ".YYLYY..SSs.....",
           "..YYy...SSs.....",
           "...Y...BBBB.....",
           "..YYySSBBBBb....",
           ".......BBBBb....",
           "..HH...BBBBR....",
           ".HHHH..YYYYR....",
           "HHKHHH.rRRRR.h..",
           "HWHHHHHHRRHHHHh.",
           "hW.HHHHHRRHHHHHh",
           "...HHHHHHRbHHHhh",
           "...HHHHHHHbHHH.h",
           "...hHHHHHHHHHh.h",
           "...HH.hH..HH.Hh.",
           "..HH...H..H..H..",
           "..K...KK..K..KK."]
    pal = {"R": COPA_R[1], "r": COPA_R[0], "o": ORO[0], "Y": ORO[2], "L": ORO[3], "y": ORO[1], "S": PIEL[2],
           "s": PIEL[1], "B": ESP[1], "b": ESP[0], "H": c("#b87a4a"), "h": c("#7a4a2e"), "W": c("#f0e4d0"),
           "K": c("#2e2a3a")}
    for j, fila in enumerate(cab):
        for i, ch in enumerate(fila):
            if ch != ".":
                P(im, 4 + i, 9 + j, pal[ch])
    cs.append(im)
    # 7: el ancho de basto: un garrote solo, grande
    im = carta_base("basto", 1, 7)
    for y in range(6, 31):
        m = 3 if y < 12 else 2 if y < 24 else 1
        off = round(0.8 * math.sin(y / 4.0))
        for x in range(12 - m + off, 12 + m + off):
            rel = x - (12 - m + off)
            col = BAS[3] if rel == 0 else BAS[2] if rel < m else BAS[1]
            if x == 12 + m + off - 1:
                col = BAS[0]
            P(im, x, y, col)
    for (x, y) in ((10, 6), (11, 6), (12, 6), (13, 6), (11, 5), (12, 5)):   # el corte de arriba
        P(im, x, y, BASM[2])
    P(im, 12, 6, BASM[1])
    rect(im, 11, 31, 12, 31, BASM[1])
    for (x, y, s) in ((8, 10, -1), (16, 14, 1), (8, 19, -1), (15, 24, 1)):   # nudos con brote
        P(im, x, y, BAS[1])
        P(im, x + s, y - 1, BAS[1])
        P(im, x + s, y - 2, BASM[2])
        P(im, x - s, y + 1, BAS[0])
        P(im, x + 2 * s, y, BAS[3])
        P(im, x + 2 * s, y + 1, BAS[2])
    for (x, y) in ((12, 9), (11, 15), (12, 21), (12, 27)):
        P(im, x, y, BASM[0])
        P(im, x + 1, y, BASM[1])
    cs.append(im)
    # 8: el siete de espada
    im = carta_base("espada", 7, 8)
    for x in (9, 13, 17):
        espadita(im, x, 4)
    espadita(im, 11, 14)
    for x in (6, 10, 14):
        espadita(im, x, 23)
    cs.append(im)
    for k, im in enumerate(cs):
        hoja.alpha_composite(im, (k * 24, 0))
    return hoja


# ============================================================================= ARMADO
MARCAS_PATIO = {
    "entrada": [12, 202],
    "puerta_mujeres": [PUERTA_M, 126],
    "puerta_varones": [PUERTA_V, 126],
    "ventana_mujeres": [(VENTANA_M[0] + VENTANA_M[2]) // 2, 126],
    "mesa_truco": [324, 184],
    "asiento_1": list(ASIENTOS[0]),
    "asiento_2": list(ASIENTOS[1]),
    "asiento_3": list(ASIENTOS[2]),
    "mastil": [MASTIL[0], MASTIL[1] + 11],
}
SOMBRAS_PATIO = [[0, PARED_Y, W - 1, SOMBRA_Y], [ARBOL[0] - 24, ARBOL[1] - 12, ARBOL[0] + 40, ARBOL[1] + 7]]
MARCAS_AULA = {
    "entrada": [(PUERTA_A[0] + PUERTA_A[1]) // 2, 256],
    "colchoneta_rena": list(COLCH_RENA),
    "ventana": [(VENT_A[0] + VENT_A[2]) // 2, 108],
    "ventilador": list(VENTILADOR),
}


def marco(img, x, yb, col=(255, 80, 200, 255)):
    """Rectángulo de 24x48 con los pies en (x, yb): donde iría un personaje."""
    L = capa(24, 48)
    d = ImageDraw.Draw(L)
    d.rectangle([0, 0, 23, 47], outline=col, fill=(col[0], col[1], col[2], 40))
    return L, x, yb


def preview(pat, capas, au, vent):
    pers = RAIZ / "personajes"
    rena = cuadro(pers / "rena_chaco" / "rena_chaco_quieta_abajo.png")
    oco = cuadro(pers / "oco_chaco" / "oco_chaco_quieto_abajo.png")
    extras = [marco(None, *ASIENTOS[0]), (oco, *ASIENTOS[1]), marco(None, *ASIENTOS[2]),
              (rena, 262, 186), marco(None, *MARCAS_PATIO["puerta_varones"]),
              marco(None, 70, 214), marco(None, 440, 240)]
    p1 = componer(pat, capas, extras)
    p2 = au.copy()
    pegar(p2, vent.crop((0, 0, 40, 40)), *VENTILADOR)
    for (im, x, yb) in (marco(None, *MARCAS_AULA["entrada"]), (rena, 180, 196), marco(None, 340, 176)):
        pegar(p2, im, x - 12, yb - 47)
    hoja = Image.new("RGBA", (W * 2 + 4, H), c("#4a2f2a"))
    hoja.alpha_composite(p1, (0, 0))
    hoja.alpha_composite(p2, (W + 4, 0))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def preview_cartas(hoja):
    pv = Image.new("RGBA", (hoja.width + 8 * 3 + 12, hoja.height + 12), c("#3f6b4a"))
    for k in range(9):
        pv.alpha_composite(hoja.crop((k * 24, 0, k * 24 + 24, 36)), (6 + k * 27, 6))
    return pv.resize((pv.width * 6, pv.height * 6), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    pat, capas = patio()
    pat.save(SALIDA / "colegio_patio.png")
    e_patio = {"limites": LIM_PATIO, "capas": {}}
    for n, (im, esquina, orden) in capas.items():
        im.save(SALIDA / "capas" / f"{n}.png")
        e_patio["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
    e_patio["marcas"] = MARCAS_PATIO
    e_patio["sombras"] = SOMBRAS_PATIO
    au = aula()
    au.save(SALIDA / "colegio_aula.png")
    vent = ventilador_techo()
    vent.save(SALIDA / "aula_ventilador.png")
    e_aula = {"limites": LIM_AULA, "capas": {}, "marcas": MARCAS_AULA}
    hoja = cartas()
    hoja.save(SALIDA / "cartas.png")
    ruta = SALIDA / "posiciones.json"
    pos = json.loads(ruta.read_text()) if ruta.exists() else {}
    pos["patio"] = e_patio                                           # sólo estas dos claves: lo demás queda como está
    pos["aula"] = e_aula
    ruta.write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    preview(pat, capas, au, vent).save(SALIDA / "preview_colegio.png")
    preview_cartas(hoja).save(SALIDA / "preview_cartas_x6.png")
    for n, (im, esquina, orden) in capas.items():
        print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
