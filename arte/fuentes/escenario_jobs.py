#!/usr/bin/env python3
"""Jobs: el local enorme de pool y bowling de Buenos Aires. Dos salas.

Genera en arte/escenarios/jobs/:
  pool.png                 el salón del pool, con la mesa 31 en primer plano (480x270)
  bowling.png              las pistas en diagonal, el retorno de bolas y la mesa de los cubos (480x270)
  capas/*.png              lo que tapa a los personajes por orden Y (mesa de pool, retorno, mesa, cubos)
  posiciones.json          claves "pool" y "bowling": limites, marcas, capas (+ obstaculos)
  preview_jobs.png         las dos salas lado a lado, x2, con las marcas como puntitos

Lo inconfundible: el techo oscuro con franjas diagonales enormes (verde, rojo/coral, azul), los carteles
colgantes blancos tipo cubo con números negros, las lámparas de campana plateada, el paño verde agua.

Uso:  python3 arte/fuentes/escenario_jobs.py
"""
from pathlib import Path
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cocina import (                                         # noqa: E402
    c, tn, P, rect, linea, capa, pegar, contornear, hsh, ruido, elipse, mezclar, componer, cuadro, CONT)
from escenario_colegio import LET                                      # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "jobs"
W, H = 480, 270

TECHO_Y = 58                     # donde el techo se junta con la pared del fondo
PISO_Y = 108                     # donde la pared toca el piso

# ----------------------------------------------------------------------------- pool: medidas
MESA31 = (150, 176, 120, 46, 18)          # x0, y0, ancho, fondo (tablero), alto del frente
MESA30 = (250, 114, 96, 34, 13)
MESA29 = (356, 114, 78, 34, 13)
LIM_POOL = [8, 166, 464, 98]
MARCAS_POOL = {
    "entrada": [16, 250],
    "mesa_pool": [136, 224],
    "oco_pool": [286, 214],
    "salida_bowling": [470, 214],
    "mesas_largas": [108, 170],
}

# ----------------------------------------------------------------------------- bowling: medidas
FOUL = 190                       # la línea de falta
SH = 100 / 82                    # cuánto se corren las pistas a la izquierda por cada px hacia el fondo
BORDE = 310                      # borde derecho de las pistas sobre la línea de falta
PASO = 52                        # pista (44) + divisor con canaletas (8)
ESCALON = 330                    # hasta dónde llega el piso claro de la zona de tiro
RETORNO = (238, 207)             # esquina de la capa del retorno de bolas
MESA_C = (372, 164, 56, 16)      # tablero de la mesa de los cubos
CUBO_R = (340, 172)              # esquina de arriba-izquierda del cubo de Rena (22x25)
CUBO_O = (438, 172)
LIM_BOWL = [8, 184, 464, 80]
MARCAS_BOWL = {
    "entrada": [16, 246],
    "pista": [216, 212],
    "oco_pista": [314, 222],
    "mesa": [400, 214],
    "asiento_rena": [351, 198],
    "asiento_oco": [449, 198],
    "salida": [16, 258],
}

# ----------------------------------------------------------------------------- paletas
T_OSC = tn("#1a1620", "#241e2a", "#2e2834", "#3a3240")                 # techo oscuro
T_GRIS = tn("#4a4450", "#5e5864", "#746e78", "#8c868e")                # techo del bowling, más claro
T_VERDE = tn("#0f7a3a", "#1fa84a", "#3ad05a", "#7af088")
T_ROJO = tn("#a81e3a", "#d83048", "#f4505a", "#ff8a80")
T_AZUL = tn("#1a2a9a", "#2a48d0", "#4a78f0", "#8ab0ff")
T_NARA = tn("#c8501e", "#ec742a", "#fa9a48", "#ffc480")
BORDO = tn("#3e1626", "#5a1f2e", "#7a2a38", "#96354a", "#b04a56")
NARANJA = tn("#8a3a1a", "#b4501e", "#d66a2a", "#ea8840", "#f6a860")
PISO_G = tn("#2a2632", "#34303c", "#403a46", "#4c4652", "#5c5460")     # cemento alisado oscuro, tibio
MIEL = tn("#7a4c24", "#a66a30", "#cc8c42", "#e6ae60", "#f6d088")       # madera clara / miel
PANO = tn("#14605a", "#1c8478", "#28a492", "#46c2a8", "#7cdcc2")       # paño verde agua
CROMO = tn("#5c5e6c", "#8e92a0", "#c2c6d0", "#f2f4f6")
MAD = tn("#5a3422", "#7a4a2e", "#9c6238", "#b87e4a", "#d09a60")        # madera de mesas y bancos
PISTA = tn("#c0905a", "#dcb074", "#eecc94", "#f8e2b6", "#fff4d8")      # arce brillante
PISO_M = tn("#6a4028", "#845232", "#9c683e", "#b4804e")                # piso de madera del sector de mesas
BLANCO = tn("#b8ae9e", "#d8cfc0", "#eee8da", "#fffaf0")                # cubos tapizados, carteles
NEON = tn("#2a48d0", "#4a8af0", "#8ad0ff", "#e0f6ff")
NEGRO = c("#1e1620")
PIEL = tn("#d4a084", "#e8b096", "#f6d3b8")
PELOS = [tn("#2a1c1c", "#3a2a2a", "#5a4640"), tn("#4a2f2a", "#6b3e2e", "#9c5b3a"),
         tn("#8a6a34", "#b8944a", "#dcc070"), tn("#1e1616", "#2e2222", "#4a3a3a")]
ROPAS = [tn("#2a2a3a", "#3c3c50", "#56566c"), tn("#8a8a92", "#b4b4ba", "#dcdcdc"), tn("#6a4a2a", "#8c6a3c", "#b08c54"),
         tn("#8f2f3a", "#cf4a4a", "#ee7d6e"), tn("#2f4f8a", "#4a78b8", "#7fa8dc"), tn("#3c6240", "#5c8848", "#8aae58"),
         tn("#c8c0b0", "#e8e2d4", "#fffaf0"), tn("#6a4a8a", "#9070b0", "#b8a0d0")]
BOLAS = {"naranja": tn("#b4501e", "#ec742a", "#ffb070"), "verde": tn("#1c7a3a", "#3ab050", "#8ae090"),
         "celeste": tn("#2a6ab0", "#4aa0e0", "#a0d8ff"), "rojo": tn("#8f1e2e", "#d03040", "#ff8080"),
         "violeta": tn("#4a2a7a", "#7a4ab0", "#b890e0"), "amarillo": tn("#b0801e", "#ecc030", "#fff090")}

LETN = dict(LET)                                                       # la N y la W de 3 px no se leen en neón
LETN["N"] = ["1001", "1101", "1011", "1001", "1001"]
LETN["W"] = ["10001", "10001", "10101", "10101", "01010"]

B4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

DIG = {
    "0": ["01110", "11011", "11011", "11011", "11011", "11011", "01110"],
    "1": ["00110", "01110", "00110", "00110", "00110", "00110", "01111"],
    "2": ["01110", "11011", "00011", "00110", "01100", "11000", "11111"],
    "3": ["11110", "00011", "00011", "01110", "00011", "00011", "11110"],
    "4": ["00011", "00111", "01011", "10011", "11111", "00011", "00011"],
    "5": ["11111", "11000", "11110", "00011", "00011", "11011", "01110"],
    "6": ["01110", "11000", "11110", "11011", "11011", "11011", "01110"],
    "7": ["11111", "00011", "00110", "00110", "01100", "01100", "01100"],
    "8": ["01110", "11011", "11011", "01110", "11011", "11011", "01110"],
    "9": ["01110", "11011", "11011", "01111", "00011", "00011", "01110"],
}


# ----------------------------------------------------------------------------- utilidades
def dt(tonos, v, x, y):
    """Elige un tono de la lista con tramado ordenado (v de 0 a 1)."""
    n = len(tonos) - 1
    f = min(max(v, 0.0), 1.0) * n
    i = int(f)
    if f - i > (B4[y % 4][x % 4] + 0.5) / 16:
        i += 1
    return tonos[min(i, n)]


def sello(img, L, col=CONT):
    img.alpha_composite(contornear(L, col))


def recortar(L, orden):
    caja = L.getbbox()
    return L.crop(caja), (caja[0], caja[1]), orden


def texto_e(img, x, y, txt, col, e=1, fuente=LET):
    for ch in txt:
        g = fuente[ch]
        for j, fila in enumerate(g):
            for i, b in enumerate(fila):
                if b == "1":
                    rect(img, x + i * e, y + j * e, x + i * e + e - 1, y + j * e + e - 1, col)
        x += (len(g[0]) + 1) * e
    return x


def ancho_e(txt, e=1, fuente=LET):
    return sum((len(fuente[ch][0]) + 1) * e for ch in txt) - e


def tinte(img, mascara_fn, color, f, caja=None):
    """Mezcla un color donde mascara_fn(x, y) da True (reflejos de neón, charcos de luz)."""
    x0, y0, x1, y1 = caja or (0, 0, W - 1, H - 1)
    m = np.zeros((img.height, img.width), bool)
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            if mascara_fn(x, y):
                m[y, x] = True
    m &= np.array(img)[:, :, 3] > 0
    return mezclar(img, m, color, f)


def techo(img, bandas, fondo, sem, vx=-140, vy=TECHO_Y + 6):
    """El techo con las franjas enormes: un abanico que nace lejos a la izquierda y se abre hacia la derecha."""
    n = ruido(W, TECHO_Y, 14, sem)
    for y in range(TECHO_Y):
        for x in range(W):
            dx = x - vx
            t = (vy - y) / dx
            banda = None
            for (t0, t1, tonos) in bandas:
                if t0 <= t < t1:
                    banda = (t0, t1, tonos)
                    break
            v = 0.22 + 0.34 * n[y][x] + 0.28 * (x / W)
            if banda:
                t0, t1, tonos = banda
                v += 0.16 * math.sin(math.pi * (t - t0) / (t1 - t0))
                if (t - t0) * dx < 1.0:                               # filo de abajo de la franja: brilla
                    col = tonos[-1]
                elif (t1 - t) * dx < 1.0:
                    col = tonos[0]
                else:
                    col = dt(tonos, v, x, y)
            else:
                col = dt(fondo, v * 0.9, x, y)
            if (x + (TECHO_Y - y) // 2) % 40 == 0 and hsh(x, y // 3, sem) % 4:     # juntas de las placas
                tonos = banda[2] if banda else fondo
                col = tonos[max(0, tonos.index(col) - 1)]
            P(img, x, y, col)
    rect(img, 0, TECHO_Y - 2, W - 1, TECHO_Y - 1, NEGRO)             # la viga donde arranca la pared
    for x in range(0, W, 3):
        P(img, x, TECHO_Y - 2, c("#3a3240"))


def riel_de_luces(img, y, x0, x1, paso=46):
    """Riel negro con spots chiquitos, pegado al techo."""
    rect(img, x0, y, x1, y, NEGRO)
    for x in range(x0 + 10, x1 - 4, paso):
        rect(img, x - 1, y + 1, x + 1, y + 2, c("#3a3240"))
        P(img, x, y + 3, c("#fff1c1"))
        P(img, x - 1, y + 3, c("#f7d97e"))
        P(img, x + 1, y + 3, c("#f7d97e"))


def cartel_cubo(img, cx, y, num, cable_y, e=1):
    """Cubo blanco colgante con el número negro grande."""
    wt = ancho_e(num, e, DIG)
    w, h = wt + 6 * e + 2, 7 * e + 4 * e + 1
    x0 = cx - w // 2
    for dx_ in (-w // 4, w // 4):                                     # dos tensores finitos
        linea(img, [(cx + dx_, cable_y), (cx + dx_, y)], c("#8c868e"))
    L = capa()
    rect(L, x0, y, x0 + w - 1, y + h - 1, BLANCO[3])
    rect(L, x0, y, x0 + w - 1, y + e - 1, BLANCO[2])                  # cara de arriba, apenas
    rect(L, x0 + w - 1 - e, y, x0 + w - 1, y + h - 1, BLANCO[1])      # canto derecho (es un cubo)
    rect(L, x0, y + h - 1, x0 + w - 1, y + h - 1, BLANCO[0])
    texto_e(L, x0 + 2 * e + 1, y + 2 * e, num, NEGRO, e, DIG)
    sello(img, L, NEGRO)


def lampara(img, cx, y, cable_y, oscura=False, e=1):
    """Lámpara colgante de campana (plateada en el pool, negra en el bowling). y = borde de abajo."""
    ton = tn("#1e1a24", "#2e2a36", "#46404c", "#6a6470") if oscura else CROMO
    linea(img, [(cx, cable_y), (cx, y - 9 * e)], c("#8c868e"))
    L = capa()
    rect(L, cx - e, y - 10 * e, cx + e - 1, y - 8 * e, ton[0])        # portalámpara
    anchos = [3, 4, 5, 6, 7, 8, 8] if e == 1 else [4, 5, 7, 8, 9, 10, 11, 11, 12]
    y0 = y - len(anchos)
    for j, a in enumerate(anchos):
        for x in range(cx - a, cx + a):
            r = (x - (cx - a)) / (2 * a)
            col = ton[3] if 0.15 < r < 0.32 else ton[2] if r < 0.6 else ton[1] if r < 0.85 else ton[0]
            P(L, x, y0 + j, col)
    a = anchos[-1]
    rect(L, cx - a, y, cx + a - 1, y, ton[0])                         # el labio
    rect(L, cx - a + 2, y, cx + a - 3, y, c("#fff1c1"))               # la luz adentro
    sello(img, L, NEGRO)
    for k in range(a * 3):                                            # el resplandor de abajo, tramado
        x = cx - a + 1 + hsh(k, cx, 5) % (2 * a - 2)
        yy = y + 2 + hsh(k, cx, 9) % 5
        if (x + yy) % 2 == 0:
            P(img, x, yy, c("#fff1c1", 150))


def bola(L, cx, cy, r, ton, agujeros=True):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d <= r:
                dl = math.hypot(x + 0.5 - (cx - r * 0.35), y + 0.5 - (cy - r * 0.4))
                P(L, x, y, ton[2] if dl < r * 0.38 else ton[1] if dl < r * 1.05 else ton[0])
    if r >= 3:
        P(L, int(cx - r * 0.45), int(cy - r * 0.5), c("#ffffff"))
        if agujeros:
            P(L, int(cx + 1), int(cy - 1), ton[0])
            P(L, int(cx + 2), int(cy), ton[0])


# ----------------------------------------------------------------------------- gente sentada (de fondo)
def persona(img, cx, y, ropa, pelo, espalda=False, largo=False, alto=13):
    """Alguien sentado, de frente o de espaldas. y = fila de arriba de la cabeza."""
    L = capa()
    if espalda:
        rect(L, cx - 6, y + 10, cx + 5, y + 9 + alto, ropa[1])        # espalda
        rect(L, cx - 6, y + 11, cx - 6, y + 9 + alto, ropa[0])
        rect(L, cx + 5, y + 11, cx + 5, y + 9 + alto, ropa[0])
        rect(L, cx - 4, y + 10, cx + 3, y + 10, ropa[2])
        P(L, cx - 6, y + 10, (0, 0, 0, 0))
        P(L, cx + 5, y + 10, (0, 0, 0, 0))
        rect(L, cx - 1, y + 9, cx, y + 9, PIEL[1])
        rect(L, cx - 4, y, cx + 3, y + 8, pelo[1])
        rect(L, cx - 3, y, cx, y + 1, pelo[2])
        rect(L, cx - 4, y + 6, cx + 3, y + 8, pelo[0])
        for q in ((cx - 4, y), (cx + 3, y)):
            P(L, *q, (0, 0, 0, 0))
        if largo:
            rect(L, cx - 4, y + 8, cx + 3, y + 16, pelo[1])
            rect(L, cx - 4, y + 13, cx + 3, y + 16, pelo[0])
            rect(L, cx - 2, y + 8, cx - 2, y + 15, pelo[2])
    else:
        rect(L, cx - 6, y + 10, cx + 5, y + 9 + alto, ropa[1])
        rect(L, cx - 6, y + 12, cx - 5, y + 9 + alto, ropa[0])
        rect(L, cx + 4, y + 12, cx + 5, y + 9 + alto, ropa[0])
        rect(L, cx - 3, y + 10, cx + 2, y + 10, ropa[2])
        P(L, cx - 6, y + 10, (0, 0, 0, 0))
        P(L, cx + 5, y + 10, (0, 0, 0, 0))
        rect(L, cx - 1, y + 9, cx, y + 10, PIEL[1])
        rect(L, cx - 4, y + 2, cx + 3, y + 8, PIEL[2])                # cara
        rect(L, cx - 4, y + 8, cx + 3, y + 8, PIEL[1])
        P(L, cx - 4, y + 8, (0, 0, 0, 0))
        P(L, cx + 3, y + 8, (0, 0, 0, 0))
        rect(L, cx - 4, y, cx + 3, y + 2, pelo[1])                    # pelo
        rect(L, cx - 3, y, cx, y, pelo[2])
        rect(L, cx - 4, y + 3, cx - 4, y + 5, pelo[1])
        rect(L, cx + 3, y + 3, cx + 3, y + 5, pelo[1])
        for q in ((cx - 4, y), (cx + 3, y)):
            P(L, *q, (0, 0, 0, 0))
        if largo:
            rect(L, cx - 5, y + 2, cx - 4, y + 14, pelo[1])
            rect(L, cx + 3, y + 2, cx + 4, y + 14, pelo[1])
            rect(L, cx - 5, y + 10, cx - 5, y + 14, pelo[0])
            rect(L, cx + 4, y + 10, cx + 4, y + 14, pelo[0])
        rect(L, cx - 2, y + 5, cx - 2, y + 6, c("#4a2f2a"))           # ojos
        rect(L, cx + 1, y + 5, cx + 1, y + 6, c("#4a2f2a"))
        P(L, cx - 3, y + 7, c("#e8a090"))
        P(L, cx + 2, y + 7, c("#e8a090"))
    sello(img, L)


def vaso(img, x, y, col=c("#e8a83a")):
    rect(img, x, y - 4, x + 2, y, col)
    rect(img, x, y - 4, x + 2, y - 4, c("#fff8e8"))
    P(img, x, y - 2, c("#f7d97e"))
    linea(img, [(x - 1, y - 4), (x - 1, y)], CONT)
    linea(img, [(x + 3, y - 4), (x + 3, y)], CONT)
    rect(img, x, y + 1, x + 2, y + 1, CONT)


def plato(img, cx, cy, comida):
    elipse(img, cx, cy, 5.5, 2.6, CONT)
    elipse(img, cx, cy, 4.6, 1.9, c("#fff8e8"))
    elipse(img, cx, cy, 2.8, 1.1, comida)
    P(img, cx - 1, cy - 1, c("#fff1c1"))


def pizza(img, cx, cy):
    elipse(img, cx, cy, 9.5, 4.2, CONT)
    elipse(img, cx, cy, 8.6, 3.5, c("#8e92a0"))
    elipse(img, cx, cy, 7.4, 2.8, c("#e8b07a"))
    elipse(img, cx, cy, 6.2, 2.1, c("#f2c14e"))
    for k in range(6):
        P(img, cx - 5 + hsh(k, cx, 3) % 10, cy - 1 + hsh(k, cy, 4) % 3, c("#cf4a4a"))
    linea(img, [(cx - 6, cy), (cx + 6, cy)], c("#c98a2a"))
    linea(img, [(cx, cy - 2), (cx, cy + 2)], c("#c98a2a"))


# ============================================================================= EL POOL
def mesa_pool(L, x0, y0, w, d, alto, sem=0, bolas=None, taco=True, luz=None):
    """Mesa de pool comercial: baranda de madera miel, esquineros cromados, paño verde agua, troneras negras."""
    x1, y1 = x0 + w - 1, y0 + d - 1
    cx = (x0 + x1) // 2
    b = 5 if d >= 40 else 4                                           # ancho de la baranda
    rect(L, x0, y0, x1, y1, MIEL[3])                                  # baranda
    rect(L, x0, y0, x1, y0, MIEL[4])
    rect(L, x0, y1 - 1, x1, y1, MIEL[2])
    rect(L, x1 - 1, y0, x1, y1, MIEL[2])
    for x in range(x0 + 3, x1 - 2):                                   # veta
        if hsh(x // 5, 1, sem) % 3 == 0:
            P(L, x, y0 + 2, MIEL[2])
        if hsh(x // 7, 2, sem) % 3 == 0:
            P(L, x, y1 - 2, MIEL[1])
    rect(L, x0 + b, y0 + b, x1 - b, y1 - b, PANO[0])                  # banda (más oscura)
    rect(L, x0 + b + 2, y0 + b + 2, x1 - b - 2, y1 - b - 2, PANO[2])  # paño
    lx, ly = luz or (cx, (y0 + y1) // 2)
    for y in range(y0 + b + 2, y1 - b - 1):
        for x in range(x0 + b + 2, x1 - b - 1):
            dd = ((x - lx) / (w * 0.42)) ** 2 + ((y - ly) / (d * 0.5)) ** 2
            v = 0.62 - 0.36 * dd + (hsh(x, y, sem) % 7) * 0.012
            P(L, x, y, dt(PANO[1:], v, x, y))
    rect(L, x0 + b + 2, y0 + b + 2, x1 - b - 2, y0 + b + 2, PANO[1])  # sombra de la banda de arriba
    for k in range(1, 8):                                             # diamantes de la baranda
        if k == 4:
            continue
        xx = x0 + b + (w - 2 * b) * k // 8
        P(L, xx, y0 + b // 2, c("#fff8e8"))
        P(L, xx, y1 - b // 2, c("#fff8e8"))
    for k in (1, 2, 3):
        yy = y0 + b + (d - 2 * b) * k // 4
        P(L, x0 + b // 2, yy, c("#fff8e8"))
        P(L, x1 - b // 2, yy, c("#fff8e8"))
    r = 3.4 if d >= 40 else 2.8
    for (px, py) in ((x0 + b, y0 + b), (x1 - b + 1, y0 + b), (x0 + b, y1 - b + 1), (x1 - b + 1, y1 - b + 1),
                     (cx + 0.5, y0 + b - 1), (cx + 0.5, y1 - b + 2)):  # troneras
        elipse(L, px, py, r + 1.2, r + 0.6, CROMO[1])
        elipse(L, px, py, r, r - 0.6, NEGRO)
    e = b + 3                                                         # esquineros cromados
    for (ex, ey, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for k in range(e):
            P(L, ex + sx * k, ey, CROMO[3] if sy > 0 else CROMO[1])
            P(L, ex, ey + sy * k, CROMO[3] if sx > 0 else CROMO[1])
            if k < e - 2:
                P(L, ex + sx * k, ey + sy, CROMO[2])
                P(L, ex + sx, ey + sy * k, CROMO[2])
    # el frente: madera miel con el canto cromado, el tablero negro de las fichas y la boca de las bolas
    f0, f1 = y1 + 1, y1 + alto
    rect(L, x0, f0, x1, f1, MIEL[2])
    for y in range(f0, f1 + 1):
        for x in range(x0, x1 + 1):
            g = hsh(x // 9, y // 2, sem + 3) % 5
            col = MIEL[3] if g == 0 else MIEL[1] if g == 1 and y > f0 + 2 else MIEL[2]
            if y >= f1 - 1:
                col = MIEL[1]
            P(L, x, y, col)
    rect(L, x0, f0, x1, f0, CROMO[3])                                 # canto cromado
    rect(L, x0, f0 + 1, x1, f0 + 1, CROMO[1])
    rect(L, x0, f0, x0 + 1, f1, CROMO[2])                             # esquineros que bajan
    rect(L, x1 - 1, f0, x1, f1, CROMO[1])
    if alto >= 16:
        rect(L, x0 + 16, f0 + 5, x0 + 62, f0 + 9, NEGRO)              # ranura larga (salida de bolas)
        rect(L, x0 + 17, f0 + 9, x0 + 61, f0 + 9, c("#4c4652"))
        px = x1 - 34                                                  # tablero de las fichas
        rect(L, px, f0 + 3, px + 18, f1 - 3, NEGRO)
        rect(L, px + 2, f0 + 5, px + 9, f0 + 8, CROMO[2])
        rect(L, px + 2, f0 + 5, px + 9, f0 + 5, CROMO[3])
        rect(L, px + 4, f0 + 6, px + 5, f0 + 7, NEGRO)
        rect(L, px + 12, f0 + 5, px + 15, f0 + 7, CROMO[1])
        P(L, px + 3, f1 - 5, c("#cf4a4a"))
        rect(L, px + 11, f1 - 6, px + 16, f1 - 5, CROMO[1])
    else:
        rect(L, x0 + 12, f0 + 4, x0 + w // 2, f0 + 6, NEGRO)
        rect(L, x1 - 26, f0 + 3, x1 - 12, f1 - 3, NEGRO)
        rect(L, x1 - 24, f0 + 5, x1 - 19, f0 + 6, CROMO[2])
    pa = 5 if alto >= 16 else 4                                       # patas negras con regatón cromado
    for px in (x0 + 8, x1 - 8 - 9):
        rect(L, px, f1 + 1, px + 9, f1 + pa - 1, NEGRO)
        rect(L, px + 1, f1 + 1, px + 2, f1 + pa - 2, c("#4c4652"))
        rect(L, px - 1, f1 + pa, px + 10, f1 + pa, CROMO[1])
    # bolas, taco y tiza
    for (bx, by, col) in (bolas or []):
        T = capa()
        elipse(T, x0 + bx + 0.5, y0 + by + 0.5, 1.9, 1.9, col)
        P(T, x0 + bx - 1, y0 + by - 1, c("#ffffff"))
        L.alpha_composite(contornear(T, PANO[0]))
    if taco:
        ax, ay, bx_, by_ = x0 + w * 0.46, y1 - b - 4, x1 + 6, y0 + b + 6
        linea(L, [(ax, ay), (bx_, by_)], c("#e8c88c"))
        linea(L, [(ax + (bx_ - ax) * 0.62, ay + (by_ - ay) * 0.62), (bx_, by_)], c("#6b3e2e"))
        P(L, int(ax), int(ay), c("#fff8e8"))
        rect(L, x0 + 12, y0 + 1, x0 + 13, y0 + 2, c("#4a78f0"))       # la tiza


BOLAS_31 = [(24, 20, c("#fffaf0")), (58, 16, c("#f2c14e")), (70, 26, c("#cf4a4a")), (84, 14, c("#2f4f8a")),
            (92, 30, c("#2e1f1f")), (76, 34, c("#ec742a")), (46, 32, c("#7a4ab0")), (100, 22, c("#a8434a")),
            (64, 22, c("#f2c14e"))]
BOLAS_30 = [(20, 14, c("#fffaf0")), (48, 12, c("#cf4a4a")), (60, 20, c("#f2c14e")), (72, 13, c("#2e1f1f")),
            (40, 22, c("#2f4f8a"))]
BOLAS_29 = [(18, 20, c("#fffaf0")), (44, 14, c("#ec742a")), (56, 22, c("#7a4ab0")), (60, 12, c("#f2c14e"))]


def pared_pool(img):
    n = ruido(W, PISO_Y, 18, 41)
    for y in range(TECHO_Y, PISO_Y):
        for x in range(W):
            if y < 82:                                                # arriba: bordó en penumbra
                v = 0.16 + 0.2 * n[y][x] + (y - TECHO_Y) * 0.012
            else:                                                     # abajo: el bordó/rojo iluminado
                v = 0.56 + 0.22 * n[y][x] - (y - 84) * 0.008
            P(img, x, y, dt(BORDO, v, x, y))
    for x in range(0, W, 48):                                         # columnas metálicas del fondo, finitas
        rect(img, x + 30, TECHO_Y, x + 31, 81, BORDO[0])
    rect(img, 0, 66, W - 1, 66, BORDO[0])                             # barandas rojas horizontales
    rect(img, 0, 67, W - 1, 67, BORDO[3])
    rect(img, 0, 74, W - 1, 74, BORDO[0])
    # la tira de neón azul con su resplandor
    rect(img, 0, 82, W - 1, 83, NEON[2])
    rect(img, 0, 82, W - 1, 82, NEON[3])
    for (dy, f) in ((-1, 0.75), (-2, 0.5), (-3, 0.3), (-4, 0.16), (-5, 0.08), (2, 0.75), (3, 0.5), (4, 0.3),
                    (5, 0.16), (6, 0.08)):
        y = 82 + dy
        a = np.zeros((H, W), bool)
        a[y, :] = True
        img2 = mezclar(img, a, NEON[1], f)
        img.paste(img2)
    rect(img, 0, 90, W - 1, 90, c("#7a4c24"))                         # repisa/barra de madera bajo el neón
    rect(img, 0, 89, W - 1, 89, MIEL[2])
    for x in range(0, W, 32):                                         # paneles del zócalo
        rect(img, x + 15, 92, x + 15, PISO_Y - 4, BORDO[1])
    rect(img, 0, PISO_Y - 3, W - 1, PISO_Y - 1, BORDO[0])
    rect(img, 0, PISO_Y - 3, W - 1, PISO_Y - 3, BORDO[1])


def abertura_bowling(img):
    """A la derecha la pared se corta: se ve el naranja del bowling y arranca el pasillo."""
    x0 = 446
    for y in range(TECHO_Y, PISO_Y):
        for x in range(x0, W):
            v = 0.5 + 0.3 * (y - TECHO_Y) / 50 + (hsh(x // 3, y // 3, 7) % 5) * 0.03
            P(img, x, y, dt(NARANJA, v, x, y))
    rect(img, x0, TECHO_Y, W - 1, TECHO_Y + 5, NARANJA[0])
    rect(img, x0, 96, W - 1, 97, NEON[2])                             # el neón de las pistas, allá lejos
    rect(img, x0, 98, W - 1, PISO_Y - 1, PISTA[2])
    rect(img, x0, 98, W - 1, 98, PISTA[4])
    for x in range(x0 + 4, W, 9):
        rect(img, x, 99, x, PISO_Y - 1, PISTA[1])
    L = capa()                                                        # un cartelito del bowling a lo lejos
    rect(L, 458, 70, 472, 80, BLANCO[3])
    texto_e(L, 460, 72, "12", NEGRO, 1, DIG)
    sello(img, L, NEGRO)
    linea(img, [(465, TECHO_Y), (465, 69)], c("#8c868e"))
    rect(img, 438, TECHO_Y, 446, PISO_Y - 1, NEGRO)                   # el pilar
    rect(img, 438, TECHO_Y, 439, PISO_Y - 1, c("#3a3240"))
    rect(img, 445, TECHO_Y, 446, PISO_Y - 1, NARANJA[1])              # el canto que agarra la luz naranja


def cartel_neon(img, x, y, txt, col, flecha=True):
    """Letras de neón sobre una chapa oscura."""
    w = ancho_e(txt, 1, LETN) + (9 if flecha else 0) + 6
    rect(img, x, y, x + w, y + 10, NEGRO)
    rect(img, x, y, x + w, y, c("#3a3240"))
    fin = texto_e(img, x + 3, y + 3, txt, col, 1, LETN)
    if flecha:
        rect(img, fin + 1, y + 5, fin + 6, y + 5, c("#ff8a80"))
        P(img, fin + 5, y + 4, c("#ff8a80"))
        P(img, fin + 5, y + 6, c("#ff8a80"))
        P(img, fin + 4, y + 3, c("#ff8a80"))
        P(img, fin + 4, y + 7, c("#ff8a80"))


def taquera(img, x, y):
    """Taquera de pared con los tacos parados."""
    L = capa()
    rect(L, x, y, x + 25, y + 18, MAD[1])
    rect(L, x, y, x + 25, y + 1, MAD[3])
    rect(L, x, y + 15, x + 25, y + 18, MAD[2])
    for k in range(6):
        xx = x + 3 + k * 4
        linea(L, [(xx, y - 8 + (k % 2)), (xx, y + 15)], c("#e8c88c"))
        linea(L, [(xx, y + 6), (xx, y + 15)], c("#6b3e2e") if k % 2 else c("#2e1f1f"))
        P(L, xx, y - 8 + (k % 2), c("#4a78f0"))
    sello(img, L)


def piso_pool(img):
    n = ruido(W, H, 26, 77)
    n2 = ruido(W, H, 7, 78)
    luces = [(210, 212, 170, 70, 0.42), (298, 140, 80, 30, 0.20), (395, 140, 70, 30, 0.18),
             (60, 140, 70, 30, 0.14), (160, 140, 70, 30, 0.14)]
    for y in range(PISO_Y, H):
        for x in range(W):
            v = 0.26 + 0.22 * n[y][x] + 0.10 * n2[y][x]
            for (lx, ly, rx, ry, f) in luces:
                d = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
                if d < 1:
                    v += f * (1 - d)
            if (x + 20) % 80 == 0 or (y - PISO_Y) % 54 == 53:         # juntas del alisado
                v -= 0.30
            elif (x + 19) % 80 == 0 or (y - PISO_Y) % 54 == 0:
                v += 0.10
            if hsh(x, y, 5) % 211 == 0:
                v += 0.25
            P(img, x, y, dt(PISO_G, v, x, y))
    # reflejos: el neón azul contra la pared, el naranja del bowling a la derecha
    out = tinte(img, lambda x, y: y < 114 or (y < 120 and (x + y) % 2 == 0), NEON[1], 0.22, (0, PISO_Y, 437, 120))
    out = tinte(out, lambda x, y: (x - 380) / 100 > (B4[y % 4][x % 4] + 0.5) / 16, NARANJA[3], 0.14,
                (380, PISO_Y, W - 1, H - 1))
    # el piso alisado devuelve las franjas del techo: tres manchones de color, muy suaves
    for (cx_, col, f) in ((70, T_VERDE[2], 0.10), (330, T_ROJO[2], 0.10), (210, NEON[1], 0.08)):
        out = tinte(out, lambda x, y, cx_=cx_: abs(x - cx_ + (y - 200) * 0.6) < 26 and (x + y) % 2 == 0, col, f,
                    (0, 168, W - 1, H - 1))
    img.paste(out)
    # la franja de piso claro que entra desde el bowling
    for y in range(PISO_Y, 122):
        for x in range(447, W):
            if (x - 447) > (y - PISO_Y) * 2:
                P(img, x, y, dt(PISTA[:4], 0.5 + (hsh(x // 6, 0, 3) % 3) * 0.15, x, y))
    for x in range(447, W):
        yy = PISO_Y + (x - 447) // 2
        if yy < 122:
            P(img, x, yy, NEON[2])


def sombra_piso(img, x0, y0, x1, y1, f=0.45):
    out = tinte(img, lambda x, y: ((x - (x0 + x1) / 2) / ((x1 - x0) / 2 + 0.5)) ** 2 +
                ((y - (y0 + y1) / 2) / ((y1 - y0) / 2 + 0.5)) ** 2 <= 1, (20, 14, 26), f, (x0, y0, x1, y1))
    img.paste(out)


def mesa_larga(img, x0, x1, gente_fondo, gente_frente, comida, sem=0):
    """Mesa larga de madera con dos bancos: gente del otro lado (de frente) y de este lado (de espaldas)."""
    rect(img, x0 + 2, 118, x1 - 2, 121, MAD[1])                       # banco de atrás
    rect(img, x0 + 2, 118, x1 - 2, 118, MAD[3])
    rect(img, x0 + 1, 117, x1 - 1, 117, CONT)
    for (cx, ropa, pelo, largo) in gente_fondo:
        persona(img, cx, 100, ROPAS[ropa], PELOS[pelo], False, largo, alto=16)
    L = capa()                                                        # la mesa
    rect(L, x0, 126, x1, 138, MAD[3])
    rect(L, x0, 126, x1, 126, MAD[4])
    for x in range(x0, x1 + 1):
        for y in range(127, 139):
            g = hsh(x // 11, y // 3, sem) % 6
            if g == 0:
                P(L, x, y, MAD[4])
            elif g == 1:
                P(L, x, y, MAD[2])
    for y in (130, 134):
        for x in range(x0, x1 + 1):
            if hsh(x // 17, y, sem) % 4:
                P(L, x, y, MAD[2])
    rect(L, x0, 139, x1, 141, MAD[1])
    rect(L, x0, 139, x1, 139, MAD[2])
    for px in (x0 + 3, x1 - 6):
        rect(L, px, 142, px + 3, 151, MAD[0])
        rect(L, px, 142, px, 151, MAD[1])
    sello(img, L)
    for (tipo, cx, cy) in comida:
        if tipo == "pizza":
            pizza(img, cx, cy)
        elif tipo == "vaso":
            vaso(img, cx, cy)
        elif tipo == "gaseosa":
            vaso(img, cx, cy, c("#6b3e2e"))
        else:
            plato(img, cx, cy, c("#c98552") if tipo == "plato" else c("#f2c14e"))
    L = capa()                                                        # banco de adelante
    rect(L, x0 + 2, 150, x1 - 2, 153, MAD[3])
    rect(L, x0 + 2, 150, x1 - 2, 150, MAD[4])
    rect(L, x0 + 2, 154, x1 - 2, 155, MAD[1])
    for px in (x0 + 5, x1 - 8):
        rect(L, px, 156, px + 3, 161, MAD[0])
    sello(img, L)
    for (cx, ropa, pelo, largo) in gente_frente:
        persona(img, cx, 128, ROPAS[ropa], PELOS[pelo], True, largo, alto=13)


def pool():
    img = Image.new("RGBA", (W, H), NEGRO)
    techo(img, [(0.012, 0.040, T_AZUL), (0.046, 0.068, T_VERDE), (0.076, 0.140, T_ROJO),
                (0.200, 0.330, T_VERDE)], T_OSC, 11)
    riel_de_luces(img, 6, 150, 470, 52)
    pared_pool(img)
    abertura_bowling(img)
    piso_pool(img)

    # cosas de pared
    taquera(img, 212, 88)
    cartel_neon(img, 358, 91, "BOWLING", c("#f7d97e"))
    L = capa()                                                        # pizarra de precios
    rect(L, 12, 92, 40, 104, c("#34503e"))
    sello(img, L, MAD[1])
    texto_e(img, 15, 94, "POOL", c("#e9decb"))
    rect(img, 15, 101, 30, 101, c("#9cb09c"))

    # carteles cubo y lámparas (todo cuelga más arriba de y=100: no llegan a tapar cabezas)
    cartel_cubo(img, 26, 61, "27", 40)
    cartel_cubo(img, 78, 64, "28", 36)
    cartel_cubo(img, 152, 62, "29", 30)
    cartel_cubo(img, 318, 62, "30", 22)
    cartel_cubo(img, 408, 63, "32", 16)
    lampara(img, 54, 86, 44)
    lampara(img, 118, 88, 36)
    lampara(img, 284, 92, 22)
    lampara(img, 380, 92, 18)

    # el fondo: mesas largas con gente comiendo, y dos mesas de pool más
    mesa_larga(img, 12, 100, [(28, 0, 0, False), (52, 3, 1, True), (84, 1, 3, False)],
               [(36, 4, 1, False), (70, 6, 2, True)],
               [("pizza", 42, 132), ("vaso", 60, 135), ("vaso", 24, 134), ("plato", 80, 133), ("gaseosa", 92, 136)], 3)
    mesa_larga(img, 112, 200, [(130, 5, 1, False), (160, 6, 0, True), (186, 2, 3, False)],
               [(144, 3, 0, True), (176, 0, 3, False)],
               [("plato", 128, 132), ("papas", 152, 133), ("vaso", 168, 135), ("pizza", 184, 132), ("vaso", 140, 136)], 9)
    for (m, bol, sem) in ((MESA30, BOLAS_30, 5), (MESA29, BOLAS_29, 8)):
        x0, y0, w, d, alto = m
        sombra_piso(img, x0 - 2, y0 + d + alto - 3, x0 + w + 6, y0 + d + alto + 7)
        L = capa()
        mesa_pool(L, x0, y0, w, d, alto, sem, bol, taco=(sem == 5))
        sello(img, L)
    # un taco apoyado y un banquito alto entre las dos mesas del fondo
    linea(img, [(349, 118), (351, 160)], c("#e8c88c"))
    linea(img, [(350, 144), (351, 160)], c("#6b3e2e"))

    # la mesa 31: capa
    capas = {}
    x0, y0, w, d, alto = MESA31
    sombra_piso(img, x0 - 4, y0 + d + alto - 4, x0 + w + 9, y0 + d + alto + 9, 0.5)
    L = capa()
    mesa_pool(L, x0, y0, w, d, alto, 1, BOLAS_31, luz=(222, 198))
    L = contornear(L)
    capas["pool_mesa_31"] = recortar(L, y0 + d + alto + 5)
    # el cartel 31 y la lámpara de la mesa principal: más grandes (están más cerca), siempre sobre la pared
    cartel_cubo(img, 184, 70, "31", 26, e=2)
    lampara(img, 236, 100, 20, e=2)
    return img, capas


# ============================================================================= EL BOWLING
def corr(y):
    return (FOUL - y) * SH


def pared_bowling(img):
    n = ruido(W, PISO_Y, 16, 21)
    xq = int(BORDE - corr(PISO_Y)) + 8                                # donde termina el frente de las pistas
    for y in range(TECHO_Y, PISO_Y):
        for x in range(W):
            v = 0.42 + 0.25 * n[y][x] + (y - TECHO_Y) * 0.006
            if y < TECHO_Y + 7:
                v -= 0.35
            P(img, x, y, dt(NARANJA, v, x, y))
    for x in range(xq + 30, W, 44):                                   # cabriadas / columnas pintadas
        rect(img, x, TECHO_Y + 7, x + 1, PISO_Y - 10, NARANJA[1])
        rect(img, x + 2, TECHO_Y + 7, x + 2, PISO_Y - 10, NARANJA[4])
    rect(img, xq, 71, W - 1, 71, NARANJA[1])
    rect(img, xq, 72, W - 1, 72, NARANJA[4])
    rect(img, xq, 97, W - 1, 98, NEON[2])                             # tira de neón azul sobre el zócalo
    rect(img, xq, 97, W - 1, 97, NEON[3])
    rect(img, xq, 96, W - 1, 96, c("#c890c0"))
    rect(img, xq, 99, W - 1, 99, c("#a070b0"))
    rect(img, xq, 100, W - 1, PISO_Y - 1, NARANJA[0])
    rect(img, xq, 100, W - 1, 100, NARANJA[1])
    # el frente de las máquinas (sobre las pistas): panel pintado + el hueco oscuro donde están los pinos
    rect(img, 0, TECHO_Y, xq, PISO_Y - 1, NEGRO)
    rect(img, 0, TECHO_Y + 2, xq - 2, 63, c("#3a3240"))
    L = capa()
    x1 = xq - 3
    rect(L, 0, 65, x1, 94, c("#f7d97e"))
    for y in range(65, 95):                                           # sol rojo con rayos
        for x in range(0, x1 + 1):
            dx, dy = x - 96, y - 100
            r = math.hypot(dx, dy * 1.5)
            ang = math.atan2(-dy * 1.5, dx)
            if r < 34:
                col = c("#cf4a4a") if r > 30 else c("#ec742a") if r > 20 else c("#f4505a")
            elif int(ang / math.pi * 14) % 2 == 0:
                col = c("#f2a83a") if r < 80 else c("#f7c85a")
            else:
                col = c("#fbe08a") if (x + y) % 2 or r < 90 else c("#f7d97e")
            P(L, x, y, col)
    for (px, e_) in ((30, 0), (46, 2), (146, 2), (162, 0), (62, 4), (130, 4)):   # pinos pintados
        rect(L, px, 76 - e_, px + 4, 93, c("#fffaf0"))
        rect(L, px + 1, 72 - e_, px + 3, 76 - e_, c("#fffaf0"))
        rect(L, px + 1, 77 - e_, px + 3, 78 - e_, c("#cf4a4a"))
        rect(L, px + 4, 80 - e_, px + 4, 93, c("#e2dac4"))
    bola(L, 96, 86, 9, tn("#1a2a6a", "#2a48d0", "#8ab0ff"))
    rect(L, 0, 65, x1, 65, c("#fff1c1"))
    rect(L, 0, 94, x1, 94, c("#c98a2a"))
    for x in range(49 - 3, x1, 52):                                   # se parte en paneles, uno por pista
        rect(L, x, 65, x, 94, c("#c98a2a"))
    sello(img, L, NEGRO)
    for k, num in enumerate(("7", "8", "9", "10")):                   # número de pista, en lucecitas rojas
        xx = 22 + k * 52
        rect(img, xx - 2, 59, xx + ancho_e(num) + 1, 65, NEGRO)
        texto_e(img, xx, 60, num, c("#ff5a4a"))
    rect(img, 0, 96, xq - 1, PISO_Y - 1, c("#120e18"))                # el hueco
    rect(img, 0, 96, xq - 1, 96, c("#3a3240"))
    rect(img, xq, TECHO_Y, xq + 3, PISO_Y - 1, NEGRO)                 # el canto del frente
    rect(img, xq + 3, TECHO_Y + 7, xq + 3, PISO_Y - 1, NARANJA[1])
    return xq


def piso_bowling(img):
    n = ruido(W, H, 22, 31)
    for y in range(PISO_Y, H):
        for x in range(W):
            u = x + corr(y)
            en_pistas = y < FOUL and u <= BORDE
            en_tiro = y >= FOUL and x < ESCALON
            if en_pistas or en_tiro:
                m = (BORDE - u) % PASO
                if en_pistas and m < 8:                               # divisor: canaleta, tapa azul con neón, canaleta
                    if m < 1.6 or m >= 6.4:
                        col = c("#241e36")
                    elif 3.2 <= m < 4.6:
                        col = NEON[3] if (y % 7) else NEON[2]
                    else:
                        col = NEON[0] if m < 3.2 else NEON[1]
                    P(img, x, y, col)
                    continue
                tabla = int((BORDE - u) // 4)
                v = 0.40 + (hsh(tabla, 3, 2) % 5) * 0.035 + 0.10 * n[y][x]
                if en_pistas:
                    v += 0.26 * (FOUL - y) / (FOUL - PISO_Y)          # el brillo crece hacia el fondo
                    v += 0.20 * max(0.0, math.sin(x * 0.085 + 0.6)) ** 6   # reflejos verticales de las luces
                    if y < PISO_Y + 9:
                        v -= 0.30 - (y - PISO_Y) * 0.03               # la sombra de la máquina
                else:
                    v += 0.10 * max(0.0, math.sin(x * 0.085 + 0.6)) ** 6 - 0.04
                    v += 0.08 * (1 - (y - FOUL) / 80)
                col = dt(PISTA, v, x, y)
                if int((BORDE - u) * 2) % 8 == 0 and hsh(tabla, y // 9, 4) % 3 == 0:
                    col = PISTA[max(0, PISTA.index(col) - 1)]         # juntas de las tablas
                P(img, x, y, col)
            else:                                                     # sector de mesas: tablas de madera más oscura
                fila = (y - PISO_Y) // 7
                v = 0.42 + (hsh(fila, (x + fila * 23) // 46, 6) % 5) * 0.07 + 0.12 * n[y][x]
                v += 0.12 * max(0.0, 1 - abs(y - 150) / 60)
                col = dt(PISO_M, v, x, y)
                if (y - PISO_Y) % 7 == 6 or (x + fila * 23) % 46 == 0:
                    col = PISO_M[0]
                P(img, x, y, col)
    rect(img, 0, FOUL, BORDE, FOUL, c("#4a2f2a"))                     # la línea de falta
    rect(img, 0, FOUL + 1, BORDE, FOUL + 1, PISTA[4])
    # flechas de las pistas y puntos de la zona de tiro
    for k in range(-1, 6):
        cen = BORDE - k * PASO - 30
        for j in range(-3, 4):
            yy = 168 + abs(j) * 2
            xx = int(cen + j * 6 - corr(yy))
            P(img, xx, yy, c("#a8703e"))
            rect(img, xx - 1, yy + 1, xx + 1, yy + 1, c("#a8703e"))
            rect(img, xx - 1, yy + 2, xx + 1, yy + 2, c("#b88450"))
        for (yy, cant) in ((203, 5), (232, 7)):
            for j in range(-(cant // 2), cant // 2 + 1):
                xx = int(cen + j * 6 - corr(yy))
                if 0 <= xx < ESCALON - 3:
                    P(img, xx, yy, c("#9c5b3a"))
    # reflejos de color del techo sobre la madera brillante
    out = tinte(img, lambda x, y: (x + corr(y)) <= BORDE and 0 <= (x * 0.5 + y) % 120 < 18 and (x + y) % 2 == 0,
                T_VERDE[2], 0.30, (0, PISO_Y, BORDE, FOUL - 1))
    out = tinte(out, lambda x, y: (x + corr(y)) <= BORDE and 40 <= (x * 0.5 + y) % 120 < 62 and (x + y) % 2 == 0,
                T_ROJO[2], 0.26, (0, PISO_Y, BORDE, FOUL - 1))
    out = tinte(out, lambda x, y: (x + corr(y)) <= BORDE and 84 <= (x * 0.5 + y) % 120 < 100 and (x + y) % 2 == 0,
                T_AZUL[2], 0.28, (0, PISO_Y, BORDE, FOUL - 1))
    out = tinte(out, lambda x, y: (x + corr(y)) <= BORDE and (BORDE - x - corr(y)) % PASO < 14 and (x + y) % 2,
                NEON[2], 0.22, (0, PISO_Y, BORDE, FOUL - 1))          # el neón de las canaletas se refleja
    img.paste(out)
    # el escalón de la zona de tiro hacia el sector de mesas
    rect(img, ESCALON, FOUL, ESCALON + 1, H - 1, PISTA[0])
    rect(img, ESCALON + 2, FOUL, ESCALON + 2, H - 1, c("#4a2f2a"))
    out = tinte(img, lambda x, y: True, (40, 20, 20), 0.30, (ESCALON + 3, FOUL, ESCALON + 6, H - 1))
    img.paste(out)
    # la baranda azul que separa las pistas del sector de mesas (sigue el borde en diagonal)
    for y in range(PISO_Y, FOUL + 1):
        x = int(BORDE - corr(y))
        rect(img, x + 1, y, x + 3, y, NEON[0])
        P(img, x + 2, y, NEON[1])
        P(img, x + 4, y, c("#241e36"))
    L = capa()
    for y in range(PISO_Y + 6, FOUL + 1, 18):
        x = int(BORDE - corr(y))
        rect(L, x + 2, y - 12, x + 3, y, NEON[0])
        P(L, x + 2, y - 12, NEON[2])
    for y in range(PISO_Y + 6, FOUL + 1):
        x = int(BORDE - corr(y))
        P(L, x + 2, y - 12, NEON[1])
        P(L, x + 3, y - 12, NEON[0])
        P(L, x + 2, y - 13, NEON[2])
    sello(img, L, c("#241e36"))


def pinos(img):
    for k in range(0, 5):
        cen = BORDE - k * PASO - 30
        filas = [(112, 4), (115, 3), (118, 2), (121, 1)]
        for (yy, cant) in filas:
            for j in range(cant):
                xx = int(cen + (j - (cant - 1) / 2) * 7 - corr(yy))
                if xx < 2 or (k == 1 and cant == 2 and j == 1) or (k == 3 and cant == 4 and j == 0):
                    continue                                          # alguno ya se cayó
                L = capa()
                rect(L, xx - 1, yy - 4, xx + 1, yy, c("#fffaf0"))
                rect(L, xx, yy - 8, xx, yy - 5, c("#fffaf0"))
                P(L, xx - 1, yy - 7, c("#fffaf0"))
                P(L, xx + 1, yy - 7, c("#e2dac4"))
                rect(L, xx - 1, yy - 5, xx + 1, yy - 5, c("#cf4a4a"))
                P(L, xx + 1, yy - 2, c("#e2dac4"))
                P(L, xx + 1, yy, c("#cfc4b4"))
                sello(img, L, c("#4a3a40"))


def pantalla(img, x, y, tipo):
    """Pantalla colgada del techo: los pinos brillando / el tablero de puntaje."""
    linea(img, [(x + 8, 0), (x + 8, y)], c("#3a3240"))
    linea(img, [(x + 34, 0), (x + 34, y)], c("#3a3240"))
    L = capa()
    rect(L, x, y, x + 43, y + 24, NEGRO)
    rect(L, x + 2, y + 2, x + 41, y + 22, c("#1a2a9a") if tipo == 0 else c("#f3e6cf"))
    if tipo == 0:
        for yy in range(y + 2, y + 23):
            for xx in range(x + 2, x + 42):
                d = math.hypot(xx - (x + 22), (yy - (y + 13)) * 1.6)
                P(L, xx, yy, dt([c("#1a2a9a"), c("#2a48d0"), c("#4a78f0"), c("#8ad0ff")], 1.0 - d / 22, xx, yy))
        for (fy, cant) in ((7, 4), (11, 3), (15, 2), (19, 1)):       # los diez pinos
            for j in range(cant):
                xx = x + 22 + int((j - (cant - 1) / 2) * 6)
                rect(L, xx - 1, y + fy - 2, xx, y + fy + 1, c("#ffffff"))
                P(L, xx - 1, y + fy - 3, c("#e0f6ff"))
                P(L, xx, y + fy - 3, c("#e0f6ff"))
    else:
        rect(L, x + 2, y + 2, x + 41, y + 6, c("#cf4a4a"))
        texto_e(L, x + 4, y + 3, "JOBS", c("#fff8e8"), 1) if False else None
        for j in range(4):
            yy = y + 8 + j * 4
            rect(L, x + 3, yy, x + 12, yy + 2, c("#4a78b8") if j % 2 else c("#3ab050"))
            for i in range(9):
                col = c("#2e1f1f") if hsh(i, j, 8) % 3 else c("#cf4a4a")
                P(L, x + 15 + i * 3, yy + 1, col)
                if hsh(i, j, 9) % 2:
                    P(L, x + 15 + i * 3, yy, col)
        for i in range(3, 40, 2):
            P(L, x + i, y + 4, c("#fff8e8") if hsh(i, 0, 3) % 3 else c("#cf4a4a"))
    rect(L, x + 2, y + 2, x + 41, y + 2, c("#e0f6ff") if tipo == 0 else c("#ffffff"))
    sello(img, L, NEGRO)


def cartel_jobs(img, cx, y):
    """El cartel triangular rojo y verde que dice JOBS."""
    L = capa()
    alto, medio = 30, 33
    for j in range(alto):
        a = int(medio * (j + 1) / alto)
        for x in range(cx - a, cx + a + 1):
            borde = (x - (cx - a) < 4) or ((cx + a) - x < 4) or j >= alto - 3
            P(L, x, y + j, c("#1fa84a") if borde else c("#d83048"))
        if j < alto - 3 and a > 5:
            P(L, cx - a + 4, y + j, c("#7af088"))
    for x in range(cx - medio + 4, cx + medio - 3):
        P(L, x, y + alto - 4, c("#7af088") if x % 2 else c("#1fa84a"))
    texto_e(L, cx - ancho_e("JOBS", 2) // 2 + 1, y + 14, "JOBS", c("#7a1428"), 2)
    texto_e(L, cx - ancho_e("JOBS", 2) // 2, y + 13, "JOBS", c("#fffaf0"), 2)
    for k in range(3):                                               # un pinito arriba del nombre
        P(L, cx, y + 6 + k, c("#fffaf0"))
    P(L, cx - 1, y + 9, c("#fffaf0"))
    P(L, cx + 1, y + 9, c("#fffaf0"))
    rect(L, cx - 1, y + 10, cx + 1, y + 11, c("#fffaf0"))
    sello(img, L, NEGRO)
    rect(img, cx - 8, y + alto + 1, cx - 7, y + alto + 3, NEGRO)
    rect(img, cx + 7, y + alto + 1, cx + 8, y + alto + 3, NEGRO)


def cubo(L, x, y):
    """Asiento-cubo blanco tapizado: 22 de ancho, 11 de tapa + 14 de frente."""
    rect(L, x, y, x + 21, y + 10, BLANCO[3])
    rect(L, x, y + 9, x + 21, y + 10, BLANCO[2])
    rect(L, x + 10, y + 1, x + 10, y + 9, BLANCO[2])                  # costuras de la tapa
    rect(L, x + 1, y + 5, x + 20, y + 5, BLANCO[2])
    rect(L, x, y, x + 21, y, c("#ffffff"))
    rect(L, x, y + 11, x + 21, y + 23, BLANCO[2])                     # frente
    rect(L, x, y + 11, x + 21, y + 11, BLANCO[1])
    rect(L, x + 10, y + 12, x + 10, y + 22, BLANCO[1])
    rect(L, x + 19, y + 12, x + 21, y + 23, BLANCO[1])
    rect(L, x, y + 21, x + 21, y + 23, BLANCO[1])
    rect(L, x, y + 23, x + 21, y + 23, BLANCO[0])
    rect(L, x + 1, y + 24, x + 3, y + 24, NEGRO)
    rect(L, x + 18, y + 24, x + 20, y + 24, NEGRO)


def mesa_cubos(L, x0, y0, w, d, cosas=True):
    """Mesa de madera con pie central metálico."""
    x1, y1 = x0 + w - 1, y0 + d - 1
    cx = (x0 + x1) // 2
    rect(L, cx - 9, y1 + 17, cx + 9, y1 + 18, c("#3a3240"))           # base
    rect(L, cx - 9, y1 + 17, cx + 9, y1 + 17, CROMO[1])
    rect(L, cx - 3, y1 + 4, cx + 2, y1 + 16, c("#4c4652"))            # columna
    rect(L, cx - 3, y1 + 4, cx - 2, y1 + 16, CROMO[1])
    rect(L, cx + 2, y1 + 4, cx + 2, y1 + 16, NEGRO)
    T = tn("#a85a24", "#cc7a30", "#e69a48", "#f6bc6c", "#fcd898")
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g = hsh(x // 8, y // 2, 12) % 6
            v = 0.6 + (0.12 if g == 0 else -0.12 if g == 1 else 0) - 0.2 * (y - y0) / d + 0.15 * (1 - abs(x - cx) / w)
            P(L, x, y, dt(T[1:], v, x, y))
    rect(L, x0, y0, x1, y0, T[4])
    rect(L, x0, y1 + 1, x1, y1 + 3, T[1])
    rect(L, x0, y1 + 1, x1, y1 + 1, T[2])
    rect(L, x0, y1 + 3, x1, y1 + 3, T[0])
    if cosas:
        vaso(L, x0 + 9, y0 + 9)
        vaso(L, x1 - 12, y0 + 8, c("#6b3e2e"))
        plato(L, cx + 1, y0 + 8, c("#f2c14e"))


def retorno():
    """El retorno de bolas: la campana azul con la boca negra y la bandeja con las bolas de colores."""
    A = tn("#16226e", "#2440b4", "#3a66e0", "#7aa4ff")
    L = capa(70, 36)
    T = capa(70, 36)
    for y in range(4, 31):                                           # la campana (cuña azul)
        for x in range(2, 27):
            izq = 2 + max(0, 12 - y) * 0.7
            der = 26 - max(0, 14 - y) * 0.9
            if izq <= x <= der:
                col = A[2] if x < 9 else A[1]
                if y < 7 or (y - 4) < (14 - (x - 2)) * 0.5:
                    col = A[3] if x < 14 else A[2]
                if y > 26:
                    col = A[0]
                P(T, x, y, col)
    rect(T, 2, 28, 26, 30, A[0])
    elipse(T, 17, 16.5, 6.5, 6.5, CROMO[1])                           # la boca
    elipse(T, 17, 16.5, 5.4, 5.4, NEGRO)
    elipse(T, 18, 18, 3.2, 3, c("#2e2834"))
    P(T, 6, 9, c("#ffffff"))
    P(T, 6, 10, A[3])
    L.alpha_composite(contornear(T, c("#1a1630")))
    T = capa(70, 36)                                                  # la bandeja: dos caños y las patas
    rect(T, 27, 21, 64, 22, CROMO[2])
    rect(T, 27, 21, 64, 21, CROMO[3])
    rect(T, 27, 25, 66, 26, A[1])
    rect(T, 27, 25, 66, 25, A[2])
    rect(T, 64, 14, 66, 26, A[1])
    rect(T, 64, 14, 64, 26, A[2])
    for px in (44, 62):
        rect(T, px, 27, px + 2, 33, A[0])
        rect(T, px, 27, px, 33, A[1])
    rect(T, 41, 34, 49, 34, A[0])
    rect(T, 59, 34, 67, 34, A[0])
    rect(T, 2, 31, 26, 34, c("#1a1630"))                              # zócalo de la campana
    rect(T, 2, 31, 26, 31, A[0])
    L.alpha_composite(contornear(T, c("#1a1630")))
    for (bx, col) in ((33, "naranja"), (43, "verde"), (53, "celeste"), (61, "naranja")):
        T = capa(70, 36)
        bola(T, bx + 0.5, 16.5 if bx != 61 else 15.5, 4.7, BOLAS[col])
        L.alpha_composite(contornear(T, c("#2e1f1f")))
    T = capa(70, 36)                                                  # una más arriba de la pila
    bola(T, 38.5, 8.5, 4.7, BOLAS["rojo"])
    L.alpha_composite(contornear(T, c("#2e1f1f")))
    return L


def estante_bolas(img, x, y):
    """Estante de pared con las bolas de la casa."""
    rect(img, x - 1, y - 1, x + 57, y + 21, NEGRO)
    rect(img, x, y, x + 56, y + 20, c("#3a3240"))
    orden = ["naranja", "verde", "celeste", "rojo", "violeta", "amarillo"]
    for fila in range(2):
        rect(img, x, y + 9 + fila * 10, x + 56, y + 10 + fila * 10, CROMO[1])
        for k in range(6):
            T = capa()
            bola(T, x + 5.5 + k * 9.2, y + 5 + fila * 10, 3.9, BOLAS[orden[(k + fila * 2) % 6]], agujeros=False)
            img.alpha_composite(contornear(T, c("#2e1f1f")))


def bowling():
    img = Image.new("RGBA", (W, H), NEGRO)
    techo(img, [(0.034, 0.072, T_VERDE), (0.078, 0.128, T_ROJO), (0.134, 0.176, T_NARA),
                (0.182, 0.245, T_VERDE), (0.252, 9.0, T_AZUL)], T_GRIS, 23)
    riel_de_luces(img, 49, 230, 474, 40)
    xq = pared_bowling(img)
    piso_bowling(img)
    pinos(img)
    pantalla(img, 44, 14, 0)
    pantalla(img, 132, 20, 1)

    # la pared naranja: el cartel JOBS, el estante de bolas, la salida, los carteles cubo y las lámparas
    cartel_jobs(img, 262, 62)
    cartel_cubo(img, 316, 62, "22", 40)
    cartel_cubo(img, 344, 68, "20", 38)
    cartel_cubo(img, 372, 61, "18", 36)
    cartel_cubo(img, 402, 67, "16", 30)
    cartel_cubo(img, 428, 60, "15", 26)
    lampara(img, 330, 88, 40, oscura=True)
    lampara(img, 388, 90, 34, oscura=True)
    lampara(img, 416, 94, 28, oscura=True)

    # sector de mesas del fondo (decorado): otra mesa con cubos y gente
    estante_bolas(img, 226, 100)
    L = capa()                                                        # corrida a la izquierda: adelante va la mesa de Rena y Oco
    cubo(L, 262, 126)
    cubo(L, 366, 124)
    sello(img, L)
    persona(img, 273, 108, ROPAS[4], PELOS[1], False, True, alto=14)
    persona(img, 377, 106, ROPAS[0], PELOS[0], False, False, alto=14)
    persona(img, 316, 104, ROPAS[6], PELOS[3], False, True, alto=18)
    persona(img, 343, 104, ROPAS[2], PELOS[1], False, False, alto=18)
    sombra_piso(img, 300, 150, 356, 158, 0.3)
    L = capa()
    mesa_cubos(L, 296, 124, 64, 14)
    sello(img, L)
    pizza(img, 328, 131)
    # el cartel grande de la mesa de los cubos, más cerca
    cartel_cubo(img, 458, 72, "12", 14, e=2)

    # capas: el retorno de bolas, la mesa de los cubos y los dos cubos
    capas = {}
    R = retorno()
    capas["bowling_retorno"] = (R.crop(R.getbbox()), (RETORNO[0] + R.getbbox()[0], RETORNO[1] + R.getbbox()[1]),
                                RETORNO[1] + R.getbbox()[3] - 1)
    sombra_piso(img, RETORNO[0], RETORNO[1] + 30, RETORNO[0] + 70, RETORNO[1] + 38, 0.28)
    x0, y0, w, d = MESA_C
    sombra_piso(img, x0 + 12, y0 + d + 14, x0 + w - 8, y0 + d + 22, 0.3)
    L = capa()
    mesa_cubos(L, x0, y0, w, d)
    capas["bowling_mesa"] = recortar(contornear(L), y0 + d + 18)
    for nombre, (cx_, cy_) in (("bowling_cubo_rena", CUBO_R), ("bowling_cubo_oco", CUBO_O)):
        sombra_piso(img, cx_ - 1, cy_ + 21, cx_ + 25, cy_ + 27, 0.3)
        L = capa()
        cubo(L, cx_, cy_)
        capas[nombre] = recortar(contornear(L), cy_ + 24)
    return img, capas


# ============================================================================= salida
def punto(img, x, y, col=(255, 60, 200, 255)):
    rect(img, x - 1, y - 1, x + 1, y + 1, col)
    P(img, x, y, (255, 255, 255, 255))


def preview(p, cp, b, cb):
    pers = RAIZ / "personajes"
    rena = cuadro(pers / "rena" / "rena_quieta_abajo.png")
    oco = cuadro(pers / "oco" / "oco_quieto_abajo.png")
    p1 = componer(p, cp, [(rena, *MARCAS_POOL["mesa_pool"]), (oco, *MARCAS_POOL["oco_pool"]),
                          (rena, *MARCAS_POOL["mesas_largas"]), (oco, 214, 188)])
    p2 = componer(b, cb, [(rena, *MARCAS_BOWL["pista"]), (oco, *MARCAS_BOWL["oco_pista"]),
                          (rena, *MARCAS_BOWL["asiento_rena"]), (oco, *MARCAS_BOWL["asiento_oco"]),
                          (oco, 262, 222)])
    for (im, marcas, lim) in ((p1, MARCAS_POOL, LIM_POOL), (p2, MARCAS_BOWL, LIM_BOWL)):
        d = ImageDraw.Draw(im)
        d.rectangle([lim[0], lim[1], lim[0] + lim[2] - 1, lim[1] + lim[3] - 1], outline=(255, 255, 0, 255))
        for (x, y) in marcas.values():
            punto(im, x, y)
    hoja = Image.new("RGBA", (W * 2 + 4, H), c("#4a2f2a"))
    hoja.alpha_composite(p1, (0, 0))
    hoja.alpha_composite(p2, (W + 4, 0))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    p, cp = pool()
    b, cb = bowling()
    p.save(SALIDA / "pool.png")
    b.save(SALIDA / "bowling.png")
    pos = {}
    x0, y0, w, d, alto = MESA31
    mx, my, mw, md = MESA_C
    obst = {"pool": [[x0, y0 + alto, w, d + 5]],
            "bowling": [[RETORNO[0] + 2, RETORNO[1] + 24, 66, 11], [mx + 14, my + md + 8, mw - 28, 11],
                        [CUBO_R[0], CUBO_R[1] + 12, 22, 13], [CUBO_O[0], CUBO_O[1] + 12, 22, 13]]}
    for clave, lim, marcas, capas in (("pool", LIM_POOL, MARCAS_POOL, cp), ("bowling", LIM_BOWL, MARCAS_BOWL, cb)):
        e = {"limites": lim, "marcas": marcas, "capas": {}, "obstaculos": obst[clave]}
        for n, (im, esquina, orden) in capas.items():
            im.save(SALIDA / "capas" / f"{n}.png")
            e["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
            print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
        pos[clave] = e
    (SALIDA / "posiciones.json").write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    preview(p, cp, b, cb).save(SALIDA / "preview_jobs.png")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
