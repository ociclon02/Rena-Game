#!/usr/bin/env python3
"""La cocina de la escuela de Lote 20 (Chaco): Rena, Oco y Santi hacen bifes con papitas.

Genera en arte/escenarios/chaco/:
  cocina.png                 pared, mesada, pileta, cocina, plancha y piso (480x270), sin comida
  capas/cocina_*.png         la mesa del medio, la heladera y la bolsa de papas (tapan a los personajes)
  posiciones.json            se le AGREGA la clave "cocina" (lo de las calles no se toca)
  comida/*.png               papas, papitas, bifes, platos, la olla con aceite, el bol, el vapor
  preview_cocina.png         todo puesto, x3, con Rena, Oco y Santi
  preview_comida_x6.png      la comida suelta ampliada (para mirar)

Mismo mundo que las calles (escenario_chaco.py): paleta de calor, pobre pero querido. Adentro:
es el comedor de una escuela estatal: mesada de acero abollada, cocina industrial vieja, campana
engrasada, azulejos blancos con faltantes, mosaico granítico, pintura descascarada y humedad. Hace
mucho calor: sol blanco de mediodía, el aire tiembla sobre el fuego, un ventilador que no alcanza.

Uso:  python3 arte/fuentes/escenario_cocina.py
"""
from pathlib import Path
import json
import math
import random

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "chaco"
W, H = 480, 270
PISO_Y = 148
LIMITES = [16, 150, 448, 100]

# plano fijo (lo usa el código del juego)
MESADA = (76, 288)
PILETA = (185, 255)
COCINA = (290, 350)
BANCO = (365, 442)            # el banco de ladrillo de la plancha
PLANCHA = (369, 437)
BIFES = [(385, 122), (420, 122)]
HELADERA = (446, 70)          # esquina de la capa (34x100)
BOLSA_BASE = (36, 180)
MESA = (180, 196, 300, 228)   # el tablero
BOL = (275, 205)              # centro del bol
OLLA = (293, 106)             # esquina del sprite de la olla (30x22)
TOP_Y0, TOP_Y1 = 112, 131     # la tapa de la mesada
FRENTE_Y0, FRENTE_Y1 = 133, 147


def c(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def tn(*hs):
    return [c(h) for h in hs]


# ----------------------------------------------------------------------------- paleta (la de las calles)
CONT = c("#4a2f2a")
TIERRA = tn("#c48556", "#dca572", "#ecc08c", "#f8dcae", "#fff0cf")
LADR = tn("#8c4326", "#b65a2e", "#d2733c", "#e8935a", "#f6b47c")
JUNTA = c("#e9bd94")
CHAPA = tn("#6c787c", "#93a0a2", "#bcc7c6", "#e4ebe6", "#ffffff")
OXIDO = tn("#8a4a2c", "#b46a3c", "#cf8a54")
CEMENTO = tn("#8f877c", "#b3aa9c", "#d2c9b8", "#ebe3d2")
CAL = tn("#cdbfa8", "#e9decb", "#f8f1e2", "#ffffff")
CELE = tn("#4f88a8", "#72aac4", "#9ccbdc", "#c9e6ee")
SECO = tn("#4a5a34", "#6f8040", "#9aa654", "#c8cc7c")
VERDE = tn("#3c6240", "#5c8848", "#8aae58", "#bcd080")
PAJA = tn("#b0923e", "#d2b458", "#e8d07c", "#f6e6a8")
MADERA = tn("#4a2f2a", "#6b3e2e", "#9c5b3a", "#c98552", "#e8b07a")
PALO = tn("#5a4636", "#806650", "#a88a6c", "#c8ac8c")
HIERRO = tn("#2e2424", "#4a3a38", "#6e5c58")
ROJO = tn("#8f2f3a", "#cf4a4a", "#ee7d6e")
AZUL = tn("#2f4f8a", "#4a78b8", "#7fa8dc")
AMAR = tn("#c98a2a", "#f2c14e", "#f7d97e")
ROSA = tn("#b8507c", "#e284a8", "#f6b8cc")
NEGRO = c("#2e1f1f")
# propias de la cocina
PINT = tn("#dcc088", "#f0d9a0", "#fae8b8", "#fff4d4")               # pared pintada, amarillo escuela
AZU = tn("#cbb999", "#e4d6b8", "#f5ecd6", "#fffaf0")                # azulejo: junta, sombra, base, brillo
BALD_R = tn("#b06444", "#c87c56", "#d48e66", "#e0a47c")             # baldosa colorada
BALD_C = tn("#d8ac78", "#ecca98", "#f5dbac", "#fce9c2")             # baldosa crema
GRAN = tn("#a4978a", "#cbbfad", "#e4d9c5", "#f5eddc")               # mesada de granito reconstituido
ESM = tn("#b4aa98", "#d9d1bf", "#f1ecdd", "#ffffff")                # enlozado blanco, amarillento
LOZA = tn("#c2b5a4", "#e0d6c4", "#f6f0e2", "#ffffff")
ALU = tn("#7c8486", "#a4acac", "#ccd3d0", "#eef2ec")                # aluminio
BRONCE = tn("#8a5e2a", "#c49242", "#ecc874")
ARPI = tn("#8a6a44", "#b08e5c", "#cfae78", "#e6cc98")               # arpillera
PAPA = tn("#8a5e3a", "#b5854f", "#d2a56a", "#e8c48c")
ACEITE = tn("#c9852a", "#e8a83a", "#f2c14e", "#fbe08a")
HULE = tn("#e6d2a8", "#f6e8c4", "#fff6dc")
PIZ = tn("#34503e", "#456850", "#5a8064")
# --- comedor de escuela estatal: todo más apagado, amarillento, usado
PINT = tn("#a3ae92", "#bcc6a8", "#cdd4b8", "#dadec6")               # verde agua institucional, desvaído
HUM = tn("#8e9478", "#a6ac8e", "#6e745c")                           # humedad y moho
AZU = tn("#6a5e56", "#cbc2aa", "#e4dcc4", "#f0ead6")                # azulejo blanco amarillento, junta negra
PG = tn("#998c78", "#b5a892", "#c8bca4", "#d6cbb4", "#e3d9c4")      # mosaico granítico
ACERO = tn("#6e7674", "#8e9692", "#aeb6ae", "#ccd2c8", "#e6e8de")
GALV = tn("#666e6a", "#868e88", "#a6aea4", "#c2c8ba")
IND = tn("#2e2a28", "#4a4642", "#6a645e", "#8a847a")
FORM = tn("#93a088", "#b0baa0", "#c4cbb2", "#d4d8c4")               # fórmica verde de comedor
MESAF = tn("#a89e88", "#c8bfa8", "#d8d0ba", "#e6e0cc")              # fórmica blanca, amarillenta
EST = tn("#3e4440", "#565e58", "#768078", "#929a8e", "#aeb4a6")     # estantería de chapa pintada


# ----------------------------------------------------------------------------- utilidades
def P(img, x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    if x1 < x0 or y1 < y0:
        return
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=col)


def linea(img, pts, col, ancho=1):
    ImageDraw.Draw(img).line(pts, fill=col, width=ancho)


def capa(w=W, h=H):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pegar(img, lay, x0=0, y0=0):
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(lay.width, img.width - x0), min(lay.height, img.height - y0)
    if ex <= sx or ey <= sy:
        return
    img.alpha_composite(lay.crop((sx, sy, ex, ey)), (x0 + sx, y0 + sy))


def contornear(lay, col=CONT):
    a = np.array(lay)
    op = a[:, :, 3] > 0
    p = np.pad(op, 1)
    vec = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[vec & ~op] = col
    return Image.fromarray(a, "RGBA")


def con_borde(im, col=CONT):
    """Agranda 1 px por lado y contornea (para sprites sueltos)."""
    g = capa(im.width + 2, im.height + 2)
    g.alpha_composite(im, (1, 1))
    return contornear(g, col)


def hsh(x, y, s=0):
    return ((int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(s) * 83492791)) & 1023


def ruido(w, h, esc, semilla):
    r = np.random.RandomState(semilla)
    g = r.rand(h // esc + 3, w // esc + 3)
    ys, xs = np.arange(h) / esc, np.arange(w) / esc
    yi, xi = ys.astype(int), xs.astype(int)
    fy, fx = (ys - yi)[:, None], (xs - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    d, e = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy


def sprite(filas, pal, cont=None):
    im = capa(len(filas[0]), len(filas))
    for j, fila in enumerate(filas):
        for i, ch in enumerate(fila):
            if ch != ".":
                im.putpixel((i, j), pal[ch])
    return con_borde(im, cont) if cont is not None else im


def poner(img, spr, x, yb, espejo=False):
    """Pega un sprite con el centro de abajo en (x, yb)."""
    if espejo:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    pegar(img, spr, int(x) - spr.width // 2, int(yb) - spr.height + 1)


def elipse(img, cx, cy, rx, ry, col):
    """Elipse llena por centro de pixel (cx, cy pueden ser .5)."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                P(img, x, y, col)


def mezclar(img, mascara, color, f):
    """Mezcla un color sobre los pixeles de la máscara (luz o tizne)."""
    a = np.array(img).astype(float)
    for k in range(3):
        ch = a[:, :, k]
        ch[mascara] = ch[mascara] * (1 - f) + color[k] * f
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


LETRAS3 = {
    "A": ["111", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["111", "100", "100", "100", "111"], "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "M": ["101", "111", "111", "101", "101"],
    "N": ["110", "101", "101", "101", "101"], "O": ["111", "101", "101", "101", "111"],
    "P": ["111", "101", "111", "100", "100"], "S": ["111", "100", "111", "001", "111"],
    "U": ["101", "101", "101", "101", "111"], "Y": ["101", "101", "010", "010", "010"],
    "D": ["110", "101", "101", "101", "110"], "R": ["110", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"], "V": ["101", "101", "101", "101", "010"],
    "T": ["111", "010", "010", "010", "010"],
    " ": ["000"] * 5,
}


def texto3(img, x, y, txt, col):
    for ch in txt:
        for j, fila in enumerate(LETRAS3[ch]):
            for i, b in enumerate(fila):
                if b == "1":
                    P(img, x + i, y + j, col)
        x += 4


# ============================================================================= COMIDA
def plato_base():
    """Plato de loza enlozado (blanco con el filo azul), 20x10 sin contorno."""
    im = capa(20, 10)
    for y in range(10):
        for x in range(20):
            d = ((x + 0.5 - 10) / 10) ** 2 + ((y + 0.5 - 4.6) / 4.6) ** 2
            d2 = ((x + 0.5 - 10) / 10) ** 2 + ((y + 0.5 - 5.4) / 4.6) ** 2
            if d <= 1:
                col = LOZA[3] if d < 0.74 else AZUL[1]
                if d < 0.74 and y >= 6:
                    col = LOZA[2]
                im.putpixel((x, y), col)
            elif d2 <= 1:
                im.putpixel((x, y), LOZA[1])                       # el canto de abajo
    for y in range(10):                                            # el pocito del medio
        for x in range(20):
            d = ((x + 0.5 - 10) / 6.2) ** 2 + ((y + 0.5 - 4.8) / 2.4) ** 2
            if d <= 1:
                im.putpixel((x, y), LOZA[1] if y <= 3 else LOZA[2])
    rect(im, 5, 2, 7, 2, LOZA[3])
    P(im, 14, 6, LOZA[3])
    return im


def plato():
    return con_borde(plato_base())


FORMA_BIFE = [(4, 11), (2, 13), (1, 14), (0, 15), (0, 15), (0, 15), (1, 15), (1, 14), (3, 13), (5, 11)]
BIFE_PAL = {
    "crudo": dict(top="#d4545a", luz="#ea8a86", osc="#b8454e", canto="#a03a46", grasa="#fff0dc", grasa2="#ecd4b4",
                  veta="#f2aaa2"),
    "medias": dict(top="#d27a72", luz="#e8a096", osc="#b0714a", canto="#8a4e30", grasa="#fbe6bc", grasa2="#e0bc84",
                   veta="#eeb4a8"),
    "cocido": dict(top="#a8643c", luz="#c98552", osc="#8a4e30", canto="#6b3e2e", grasa="#f6d088", grasa2="#d8a050",
                   veta="#6b3e2e"),
    "quemado": dict(top="#4a3430", luz="#6b4a40", osc="#3a2824", canto="#2e1f1f", grasa="#8a5a3a", grasa2="#5c3c2c",
                    veta="#241818"),
}


def bife(estado):
    """Bife visto de arriba en 3/4 (16x10 + contorno = 18x12)."""
    pal = {k: c(v) for k, v in BIFE_PAL[estado].items()}
    im = capa(16, 10)
    dentro = set()
    for y, (a, b) in enumerate(FORMA_BIFE):
        for x in range(a, b + 1):
            dentro.add((x, y))
    for (x, y) in dentro:
        canto = (x, y + 1) not in dentro or (x, y + 2) not in dentro
        borde = any(q not in dentro for q in ((x - 1, y), (x + 1, y), (x, y - 1)))
        if canto:
            col = pal["canto"]
        elif estado == "medias":
            # el borde ya se doró; el medio sigue rosado
            d = ((x - 7.5) / 6.0) ** 2 + ((y - 3.6) / 2.9) ** 2
            col = pal["top"] if d < 0.72 else pal["osc"]
            if d < 0.2 and (x + y) % 3 == 0:
                col = pal["luz"]
        else:
            col = pal["top"]
            if y <= 2 and (x + y) % 4 == 1:
                col = pal["luz"]
        # la grasa: el filo de arriba a la izquierda y la colita
        if not canto and borde and (x <= 5 and y <= 5):
            col = pal["grasa"]
        if not canto and (x, y) in ((1, 4), (2, 3), (3, 2), (14, 5), (13, 6)):
            col = pal["grasa2"]
        im.putpixel((x, y), col)
    if estado == "crudo":
        for q in ((6, 2), (7, 3), (8, 3), (10, 5), (11, 5), (5, 5), (6, 6), (12, 3)):
            im.putpixel(q, pal["veta"])
        for q in ((8, 1), (9, 1), (12, 2)):
            im.putpixel(q, pal["luz"])
    elif estado == "medias":
        for q in ((7, 2), (8, 2), (9, 4), (6, 4)):
            im.putpixel(q, pal["veta"])
        for q in ((11, 1), (13, 3), (3, 6), (10, 7)):
            im.putpixel(q, pal["canto"])
    else:
        for x in range(2, 15):                                     # las marcas de la plancha
            for y in range(1, 7):
                if (x + y * 2) % 6 == 0 and (x, y + 2) in dentro and (x - 1, y) in dentro:
                    im.putpixel((x, y), pal["veta"])
        if estado == "cocido":
            for q in ((6, 1), (7, 1), (10, 2), (12, 4), (5, 4)):
                im.putpixel(q, pal["luz"])
            im.putpixel((9, 4), c("#e8b07a"))
        else:
            for q in ((4, 6), (12, 2), (9, 7)):                    # brasitas: todavía chispea
                im.putpixel(q, c("#ee7d3e"))
            im.putpixel((12, 1), c("#f7d97e"))
            for q in ((7, 2), (8, 2), (10, 4)):
                im.putpixel(q, pal["luz"])
    return con_borde(im)


PALITOS = [(1, 5, 5, 6), (2, 3, 7, 2), (4, 7, 10, 6), (6, 3, 11, 4), (0, 6, 4, 7), (5, 5, 9, 1), (7, 5, 11, 6),
           (3, 1, 6, 0), (8, 2, 10, 0), (2, 4, 6, 5)]
PAPITAS_PAL = {
    "crudas": tn("#d6bf82", "#f0dfa4", "#fff6d0"),
    "fritas": tn("#c9852a", "#f2c14e", "#fbe08a"),
    "quemadas": tn("#3a2a22", "#6b4630", "#946238"),
}


def papitas_base(estado, w=12, h=8):
    pal = PAPITAS_PAL[estado]
    im = capa(w, h)
    elipse(im, w / 2, h / 2 + 1.2, w / 2 - 0.6, h / 2 - 1.4, pal[0])
    for k, (x0, y0, x1, y1) in enumerate(PALITOS):
        col = pal[(1, 2, 1, 2, 1, 2, 1, 2, 1, 2)[k]] if k not in (0, 4) else pal[1]
        linea(im, [(x0, y0), (x1, y1)], col)
        P(im, x1, y1, pal[2] if estado != "quemadas" else pal[1])
    if estado == "fritas":
        for q in ((3, 6), (8, 5), (6, 3)):
            P(im, *q, c("#e09a30"))
    if estado == "quemadas":
        linea(im, [(8, 2), (10, 0)], c("#e09a30"))                 # una sola se salvó
        P(im, 10, 0, c("#f2c14e"))
        P(im, 3, 4, c("#ee7d3e"))
    return im


def papitas(estado):
    return con_borde(papitas_base(estado))


PAPA_G = [".pPPp.",
          "pPLPPp",
          "pPPPoP",
          "dPoPPd",
          ".dppd."]
PAPA_PAL = {"p": PAPA[1], "P": PAPA[2], "L": PAPA[3], "d": PAPA[0], "o": PAPA[0]}
PAPAS_MANO = ["...pPPp.....",
              "..pPLPPp.pp.",
              ".ppPPPopPLPp",
              "pPLPPdpPPPPP",
              "pPPPoPdPPoPd",
              "dPPPPPddPPpd",
              "dpPoPpd.ddd.",
              ".dpppd......"]


def papa():
    return sprite(PAPA_G, PAPA_PAL, CONT)


def papas_mano():
    return sprite(PAPAS_MANO, PAPA_PAL, CONT)


def plato_lleno():
    im = capa(20, 13)
    im.alpha_composite(plato_base(), (0, 3))
    # el bife, más chico, a la izquierda
    b = bife("cocido").crop((1, 1, 17, 11)).resize((11, 7), Image.NEAREST)
    bb = capa(13, 9)
    bb.alpha_composite(b, (1, 1))
    im.alpha_composite(contornear(bb), (1, 1))
    pp = papitas_base("fritas", 9, 7)
    g = capa(11, 9)
    g.alpha_composite(pp, (1, 1))
    im.alpha_composite(contornear(g), (9, 0))
    return con_borde(im)


def bol(lleno):
    im = capa(18, 11)
    # cuerpo
    for y in range(4, 11):
        t = (y - 4) / 6.0
        mw = 9 - (t ** 1.8) * 4.2
        for x in range(18):
            if abs(x + 0.5 - 9) <= mw:
                u = (x + 0.5 - 9) / mw
                col = LOZA[3] if u < -0.45 else LOZA[2] if u < 0.35 else LOZA[1]
                if y >= 9:
                    col = LOZA[1] if u < 0.35 else LOZA[0]
                im.putpixel((x, y), col)
    for x in range(4, 14):                                         # la guarda azul
        if im.getpixel((x, 7))[3]:
            im.putpixel((x, 7), AZUL[1] if x % 3 else AZUL[2])
    # boca
    elipse(im, 9, 4.5, 9, 3.0, LOZA[3])
    for y in range(11):
        for x in range(18):
            d = ((x + 0.5 - 9) / 9) ** 2 + ((y + 0.5 - 4.5) / 3.0) ** 2
            if 0.72 < d <= 1 and y >= 5:
                im.putpixel((x, y), AZUL[1])
    elipse(im, 9, 4.6, 7.2, 2.0, LOZA[1])
    rect(im, 4, 3, 13, 3, LOZA[0])
    if lleno:
        pal = PAPITAS_PAL["crudas"]
        elipse(im, 9, 3.6, 7.0, 2.8, pal[0])
        for k, (x0, y0, x1, y1) in enumerate([(3, 3, 7, 2), (6, 4, 11, 5), (8, 1, 12, 2), (4, 5, 8, 5), (10, 3, 14, 4),
                                              (5, 1, 8, 0), (11, 0, 13, 1), (2, 4, 5, 4), (9, 3, 12, 3)]):
            linea(im, [(x0, y0), (x1, y1)], pal[1 + k % 2])
        P(im, 7, 2, pal[2])
        P(im, 12, 4, pal[2])
    return con_borde(im)


def olla(cuadro=0, papas=False):
    """La olla de aluminio vista en 3/4, con el aceite. 28x20 + contorno = 30x22."""
    im = capa(28, 20)
    cx = 14
    # cuerpo
    for y in range(6, 20):
        for x in range(28):
            lado = abs(x + 0.5 - cx)
            lim = 12.5 if y < 16 else 12.5 - (y - 15) * 0.9
            if lado <= lim:
                u = (x + 0.5 - cx) / 12.5
                col = ALU[3] if -0.8 < u < -0.55 else ALU[2] if u < 0.3 else ALU[1] if u < 0.75 else ALU[0]
                if y >= 17:
                    col = ALU[1] if u < 0.3 else ALU[0]
                im.putpixel((x, y), col)
    for x in range(3, 25):                                          # tiznada abajo
        if hsh(x, 3, 5) % 3 and im.getpixel((x, 18))[3]:
            im.putpixel((x, 18), HIERRO[1])
    # asas
    for sx in (0, 26):
        rect(im, sx, 8, sx + 1, 10, ALU[1])
        P(im, sx if sx == 0 else sx + 1, 9, ALU[0])
    # boca
    elipse(im, cx, 6, 13.5, 5.6, ALU[3])
    for y in range(13):
        for x in range(28):
            d = ((x + 0.5 - cx) / 13.5) ** 2 + ((y + 0.5 - 6) / 5.6) ** 2
            if 0.8 < d <= 1 and y >= 7:
                im.putpixel((x, y), ALU[2])
    elipse(im, cx, 6.2, 11.6, 4.2, ALU[0])                          # pared de adentro
    elipse(im, cx, 7.2, 11.0, 3.4, ACEITE[1])                       # el aceite
    elipse(im, cx - 1, 7.0, 8.0, 2.2, ACEITE[2])
    R = random.Random(40 + cuadro * 7 + (100 if papas else 0))

    def en_aceite(x, y):
        return ((x + 0.5 - cx) / 10.4) ** 2 + ((y + 0.5 - 7.2) / 3.0) ** 2 <= 1

    if not papas and cuadro == 0:
        rect(im, 7, 6, 12, 6, ACEITE[3])
        rect(im, 15, 9, 19, 9, ACEITE[0])
        P(im, 14, 6, ACEITE[3])
    if papas:
        pal = PAPITAS_PAL["fritas"]
        crud = PAPITAS_PAL["crudas"]
        palitos = [(6, 6, 9, 7), (11, 5, 14, 6), (15, 8, 19, 7), (8, 9, 12, 9), (17, 5, 20, 6), (12, 7, 15, 8),
                   (5, 8, 7, 8), (20, 8, 22, 7)]
        for k, (x0, y0, x1, y1) in enumerate(palitos):
            dy = 1 if (cuadro and k % 3 == 0) else 0
            dx = 1 if (cuadro and k % 3 == 1) else 0
            col = (crud[2], crud[1], crud[2], pal[2])[k % 4]
            linea(im, [(x0 + dx, y0 + dy + 1), (x1 + dx, y1 + dy + 1)], ACEITE[0])
            linea(im, [(x0 + dx, y0 + dy), (x1 + dx, y1 + dy)], col)
    nburb = 0 if (cuadro == 0 and not papas) else (22 if cuadro == 1 and not papas else 44)
    if papas:
        nburb = 16 + cuadro * 6
    for _ in range(nburb):
        x, y = R.randint(3, 24), R.randint(4, 10)
        if not en_aceite(x, y):
            continue
        P(im, x, y, c("#fff6d0"))
        if R.random() < 0.5 and en_aceite(x + 1, y):
            P(im, x + 1, y, ACEITE[3])
        if (cuadro == 2 or papas) and R.random() < 0.4 and en_aceite(x, y + 1):
            P(im, x, y + 1, ACEITE[0])
    if cuadro == 2 and not papas:                                   # hierve fuerte: globos y salpicones
        for (x, y) in ((8, 7), (17, 6), (13, 9)):
            for q in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)):
                if en_aceite(*q):
                    P(im, *q, c("#fff6d0"))
            P(im, x, y, ACEITE[2])
    g = con_borde(im)
    if cuadro == 2 and not papas:
        for q in ((8, 2), (20, 1), (14, 0)):
            P(g, *q, ACEITE[3])
    if papas and cuadro == 1:
        P(g, 11, 1, ACEITE[3])
        P(g, 19, 2, ACEITE[3])
    return g


def hoja(cuadros):
    w, h = cuadros[0].size
    im = capa(w * len(cuadros), h)
    for i, q in enumerate(cuadros):
        im.alpha_composite(q, (i * w, 0))
    return im


def vapor():
    cuadros = []
    datos = [[(6, 13, 2.3), (5, 10, 1.5)],
             [(6, 11, 2.7), (7.5, 8, 2.0), (4, 6, 1.2)],
             [(5, 9, 2.4), (7.5, 6, 2.5), (5, 3, 1.7)],
             [(4, 6, 1.7), (8, 4, 1.9), (6, 1.5, 1.3)]]
    for k, blobs in enumerate(datos):
        im = capa(12, 16)
        for (cx, cy, r) in blobs:
            elipse(im, cx, cy, r + 0.9, r + 0.9, c("#f3e6cf", 120 if k < 3 else 80))
        for (cx, cy, r) in blobs:
            elipse(im, cx, cy, r, r, c("#fffaf0", 205 if k < 3 else 150))
        if k == 3:                                                 # se deshace: agujeritos
            for y in range(16):
                for x in range(12):
                    if (x + y) % 3 == 0:
                        im.putpixel((x, y), (0, 0, 0, 0))
        cuadros.append(im)
    return hoja(cuadros)


def comida():
    return {
        "papa": papa(), "papas_bolsa_mano": papas_mano(),
        "papitas_crudas": papitas("crudas"), "papitas_fritas": papitas("fritas"),
        "papitas_quemadas": papitas("quemadas"),
        "bife_crudo": bife("crudo"), "bife_a_medias": bife("medias"), "bife_cocido": bife("cocido"),
        "bife_quemado": bife("quemado"),
        "plato": plato(), "plato_lleno": plato_lleno(),
        "aceite": hoja([olla(0), olla(1), olla(2)]),
        "aceite_papas": hoja([olla(0, True), olla(1, True)]),
        "vapor": vapor(),
        "bol_vacio": bol(False), "bol_lleno": bol(True),
    }


# ============================================================================= LA PARED
def pared(img, R):
    n = ruido(W, H, 26, 5)
    n2 = ruido(W, H, 9, 8)
    rect(img, 0, 0, W - 1, 5, c("#5c4a40"))                           # la viga del techo
    for x in range(W):
        P(img, x, 5, c("#3e302a"))
        if hsh(x // 5, 0, 2) % 4 == 0:
            P(img, x, 2, c("#7a6454"))
        if x % 60 == 12:
            rect(img, x, 0, x + 3, 5, c("#3e302a"))
    for y in range(6, 72):
        for x in range(W):
            v = n[y, x] * 0.7 + n2[y, x] * 0.3
            col = PINT[2] if v < 0.56 else PINT[1]
            if v < 0.3:
                col = PINT[3]
            h = n2[y, x] + (32 - y) * 0.02
            if y < 9 or (y < 32 and h > 0.86):                        # humedad que baja del techo
                col = HUM[0]
                if hsh(x, y, 9) % 7 == 0:
                    col = HUM[2]                                       # moho
            elif y < 40 and n2[y, x] + (40 - y) * 0.016 > 0.78:
                col = HUM[1]
            if y >= 66 and n2[y, x] > 0.35:                            # mugre sobre los azulejos
                col = PINT[0]
            P(img, x, y, col)
    for k in range(16):                                              # chorreaduras
        x = 8 + hsh(k, 3, 44) % 464
        largo = 8 + hsh(k, 5, 45) % 30
        for j in range(largo):
            if hsh(x, j, 3) % 5:
                P(img, x, 8 + j, HUM[1] if j > largo // 2 else HUM[0])
    # descascarados: se ve el revoque y el ladrillo
    L = capa()
    ladrillos(L, 0, 6, W - 1, 71, tonos=tn("#7c4630", "#a05c3a", "#b8724a", "#cc8e68", "#d8a888"), junta=c("#d2c0a4"))
    la = np.array(L)
    a = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    for (cx, cy, rx, ry) in ((44, 16, 13, 6), (459, 32, 12, 10), (178, 56, 8, 9), (412, 20, 14, 5), (238, 13, 10, 4)):
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n2 - 0.5) * 1.3
        zona = (yy >= 6) & (yy < 72)
        a[(d < 1.45) & zona] = CEMENTO[2]
        a[(d < 1.3) & zona & ((xx + yy) % 3 == 0)] = CEMENTO[1]
        a[(d < 0.85) & zona] = la[(d < 0.85) & zona]
    img.paste(Image.fromarray(a, "RGBA"))
    azulejos(img)


def ladrillos(L, x0, y0, x1, y1, sem=0, tonos=LADR, junta=JUNTA):
    for y in range(y0, y1 + 1):
        fila, sub = (y - y0) // 3, (y - y0) % 3
        off = 3 if fila % 2 else 0
        for x in range(x0, x1 + 1):
            k = (x - x0 + off) % 7
            if sub == 2:
                col = junta if hsh(x // 2, fila, sem) % 6 else tonos[3]
            elif k == 6:
                col = junta if hsh(x, y, sem) % 5 else tonos[3]
            else:
                h = hsh((x - x0 + off) // 7, fila, sem + 3) % 100
                col = tonos[2] if h < 46 else tonos[1] if h < 72 else tonos[3] if h < 92 else tonos[0]
                if sub == 0 and h >= 20 and col == tonos[2]:
                    col = tonos[3] if hsh(x, y, sem) % 3 == 0 else col
            P(L, x, y, col)


def azulejos(img):
    Y0 = 72
    for ty in range(0, 10):
        for tx in range(0, 60):
            h = hsh(tx, ty, 21) % 100
            tipo = ("guarda" if ty == 0 else "falta" if h < 8 else "rota" if h < 13 else "otra" if h < 17
                    else "amar" if h < 34 else "raja" if h < 43 else "n")
            for ly in range(8):
                for lx in range(8):
                    x, y = tx * 8 + lx, Y0 + ty * 8 + ly
                    if y >= PISO_Y:
                        continue
                    falta = tipo == "falta" or (tipo == "rota" and lx + ly > 7 + h % 3)
                    if lx == 7 or ly == 7:
                        col = AZU[0] if hsh(x, y, 6) % 9 else c("#4a403a")
                    elif falta:
                        col = CEMENTO[1] if hsh(x, y, 3) % 4 else CEMENTO[0]
                        if ly == 0 or lx == 0 or (ly % 3 == 1 and hsh(tx, ty, 2) % 2):
                            col = CEMENTO[0]                            # las rayas del pegamento
                    else:
                        base = {"otra": c("#b4c6aa"), "amar": c("#d8cca4"), "guarda": c("#9fb49a")}.get(tipo, AZU[2])
                        luz_ = {"otra": c("#ccd8c0"), "amar": c("#e6dcb8"), "guarda": c("#bccab0")}.get(tipo, AZU[3])
                        col = luz_ if (lx == 0 or ly == 0) else base
                        if lx == 6 or ly == 6:
                            col = {"guarda": c("#84987f"), "otra": c("#9aae92")}.get(tipo, AZU[1])
                        if tipo == "raja" and lx == (ly * 5 // 7 + h % 3) and 0 < ly < 7:
                            col = AZU[0]
                        if tipo == "guarda" and h % 5 == 0 and lx in (2, 3) and ly in (3, 4):
                            col = AZU[2]                                # saltadura
                    P(img, x, y, col)


def ventana(img, R):
    x0, y0, x1, y1 = 190, 26, 250, 66
    L = capa()
    for y in range(y0, y1 + 1):                                     # afuera no se ve nada: el sol encandila
        for x in range(x0, x1 + 1):
            t = (y - y0) / (y1 - y0)
            col = c("#ffffff") if t < 0.6 else c("#fffdf0") if t < 0.82 else c("#fdf4d4")
            if t > 0.82 and hsh(x // 5, y, 4) % 6 == 0:
                col = c("#f4e2b8")
            P(L, x, y, col)
    for x in range(x0 + 3, x1, 6):                                   # rejas
        rect(L, x, y0, x, y1, c("#6e625a"))
    for y in (y0 + 12, y0 + 28):
        rect(L, x0, y, x1, y, c("#6e625a"))
        for x in range(x0 + 3, x1, 6):
            P(L, x, y, c("#4a403a"))
    M = tn("#6e7a68", "#93a088", "#b4bca4", "#cfd3bf")                 # marco verde desvaído
    for (a, b, cc, d) in ((x0 - 3, y0 - 3, x1 + 3, y0 - 1), (x0 - 3, y1 + 1, x1 + 3, y1 + 2),
                          (x0 - 3, y0 - 3, x0 - 1, y1 + 2), (x1 + 1, y0 - 3, x1 + 3, y1 + 2)):
        rect(L, a, b, cc, d, M[2])
    rect(L, x0 - 3, y0 - 3, x1 + 3, y0 - 3, M[3])
    rect(L, x0 - 1, y0 - 1, x0 - 1, y1, M[0])
    rect(L, x0, y0 - 1, x1 + 1, y0 - 1, M[0])
    cxm = (x0 + x1) // 2
    rect(L, cxm - 1, y0, cxm + 1, y1, M[2])
    rect(L, cxm + 1, y0, cxm + 1, y1, M[0])
    for q in ((x0 - 2, 34), (x1 + 2, 52), (x0 - 2, 60), (cxm, 30), (x1 + 2, 30), (cxm, 55), (x0 + 20, y0 - 2),
              (x1 - 9, y1 + 1), (x0 - 2, 44)):
        P(L, *q, PALO[2])                                            # pintura saltada
        P(L, q[0], q[1] + 1, PALO[1])
    rect(L, x0 - 5, y1 + 3, x1 + 5, y1 + 4, CEMENTO[3])               # alféizar
    rect(L, x0 - 5, y1 + 5, x1 + 5, y1 + 5, CEMENTO[1])
    img.alpha_composite(contornear(L))
    # una cortina vieja, descolorida, corrida a un costado
    T = capa()
    for j in range(0, 36):
        ancho = 10 - j // 5 if j < 22 else 5 + (j - 22) // 4
        for i in range(max(3, ancho)):
            x = x0 - 2 + i
            col = c("#d6cfae") if i % 3 else c("#bdb594")
            if j < 14 and i % 3 == 1:
                col = c("#e8e2c6")                                     # comida por el sol
            if j in (21, 22):
                col = c("#8a9a84")
            if (i * 7 + j * 3) % 23 == 0:
                col = c("#a89e80")
            P(T, x, y0 - 2 + j, col)
    img.alpha_composite(contornear(T))
    rect(img, x0 - 4, y0 - 4, x1 + 4, y0 - 4, HIERRO[2])              # el barral
    # en el alféizar: un frasco con flores de plástico y el detergente
    L = capa()
    fx = x1 - 8
    rect(L, fx - 2, y1 - 3, fx + 2, y1 + 2, CELE[3])
    rect(L, fx - 2, y1 - 3, fx - 2, y1 + 2, c("#ffffff"))
    rect(L, fx - 2, y1 + 1, fx + 2, y1 + 2, CELE[2])
    for k, (dx, dy) in enumerate(((-3, -9), (0, -12), (3, -9), (-1, -7), (2, -6))):
        linea(L, [(fx, y1 - 3), (fx + dx, y1 + dy + 2)], c("#5c8848"))
        col = (c("#e284a8"), c("#f2c14e"), c("#e284a8"), c("#ee7d6e"), c("#f2c14e"))[k]
        P(L, fx + dx, y1 + dy, col)
        P(L, fx + dx - 1, y1 + dy + 1, col)
        P(L, fx + dx + 1, y1 + dy + 1, col)
        P(L, fx + dx, y1 + dy + 1, c("#fff6d0"))
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, x1 - 22, y1 - 6, x1 - 18, y1 + 2, c("#e8a83a"))
    rect(L, x1 - 22, y1 - 6, x1 - 22, y1 + 2, c("#fbd070"))
    rect(L, x1 - 21, y1 - 9, x1 - 19, y1 - 7, c("#cf4a4a"))
    rect(L, x1 - 22, y1 - 3, x1 - 18, y1 - 1, CAL[2])
    img.alpha_composite(contornear(L))


def lata_planta(img, x, yb, flor=ROJO, color=None):
    color = color or AZUL
    L = capa()
    elipse(L, x, yb - 9, 4.5, 3.6, VERDE[1])
    elipse(L, x - 1, yb - 10, 3, 2.2, VERDE[2])
    for q in ((x - 3, yb - 9), (x + 2, yb - 11), (x, yb - 8), (x + 3, yb - 8)):
        P(L, *q, VERDE[0])
    for q in ((x - 2, yb - 11), (x + 1, yb - 12), (x + 3, yb - 10)):
        P(L, *q, flor[1])
        P(L, q[0] + 1, q[1], flor[2])
    rect(L, x - 2, yb - 5, x + 2, yb, color[1])
    rect(L, x - 2, yb - 5, x - 2, yb, color[2])
    rect(L, x + 2, yb - 5, x + 2, yb, color[0])
    rect(L, x - 2, yb - 5, x + 2, yb - 5, CHAPA[3])
    rect(L, x - 1, yb - 3, x + 1, yb - 2, CAL[2])
    img.alpha_composite(contornear(L))


def frasco(img, x, yb, vidrio, relleno, alto=8, ancho=5, tapa=None):
    """Frasco de vidrio con algo adentro; (x, yb) es el centro de la base."""
    L = capa()
    x0 = x - ancho // 2
    rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb, relleno)
    rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb - alto + 2, vidrio)
    rect(L, x0, yb - alto + 1, x0, yb, vidrio)
    P(L, x0 + 1, yb - alto + 3, c("#ffffff"))
    P(L, x0 + 1, yb - alto + 4, c("#ffffff"))
    rect(L, x0, yb - alto - 1, x0 + ancho - 1, yb - alto, tapa or ROJO[1])
    img.alpha_composite(contornear(L))


def paquete(img, x, yb, ancho, alto, ton, franja=None, sello=None):
    L = capa()
    x0 = x
    rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb, ton[1])
    rect(L, x0, yb - alto + 1, x0, yb, ton[2])
    rect(L, x0 + ancho - 1, yb - alto + 1, x0 + ancho - 1, yb, ton[0])
    rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb - alto + 1, ton[2])
    if franja:
        rect(L, x0, yb - alto // 2 - 1, x0 + ancho - 1, yb - alto // 2 + 1, franja)
    if sello:
        rect(L, x0 + 1, yb - alto // 2 - 1, x0 + ancho - 3, yb - alto // 2, sello)
    img.alpha_composite(contornear(L))


def ollon(img, x, yb, ancho=20, alto=13, tapa=True):
    """Olla enorme de comedor, de aluminio, vista de frente."""
    L = capa()
    x0 = x - ancho // 2
    rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb, ALU[2])
    rect(L, x0 + 2, yb - alto + 1, x0 + 3, yb, ALU[3])
    rect(L, x0 + ancho - 4, yb - alto + 1, x0 + ancho - 1, yb, ALU[1])
    rect(L, x0, yb - 1, x0 + ancho - 1, yb, ALU[1])
    rect(L, x0 + ancho - 4, yb - 1, x0 + ancho - 1, yb, ALU[0])
    rect(L, x0 - 2, yb - alto + 3, x0 - 1, yb - alto + 4, ALU[1])
    rect(L, x0 + ancho, yb - alto + 3, x0 + ancho + 1, yb - alto + 4, ALU[0])
    if tapa:
        rect(L, x0 - 1, yb - alto - 1, x0 + ancho, yb - alto, ALU[3])
        rect(L, x0 + ancho - 5, yb - alto - 1, x0 + ancho, yb - alto, ALU[2])
        rect(L, x - 1, yb - alto - 3, x + 1, yb - alto - 2, NEGRO)
    else:
        rect(L, x0, yb - alto + 1, x0 + ancho - 1, yb - alto + 1, ALU[0])
    for k in range(3):                                              # abolladuras
        P(L, x0 + 5 + k * 5, yb - 4 - (k % 2) * 3, ALU[1])
    img.alpha_composite(contornear(L))


def estanteria(img, R):
    """El estante de la despensa, contra la pared de la izquierda."""
    x0, x1, y0, yb = 6, 68, 42, 147
    L = capa()
    rect(L, x0, y0, x1, yb, EST[1])                               # fondo
    for y in range(y0, yb):
        for x in range(x0, x1):
            if hsh(x // 9, y // 2, 2) % 7 == 0:
                P(L, x, y, EST[0])
    tablas = [y0, 64, 86, 110, 134]
    for t in tablas:
        rect(L, x0, t, x1, t + 2, EST[3])
        rect(L, x0, t, x1, t, EST[4])
        rect(L, x0, t + 2, x1, t + 2, EST[2])
        rect(L, x0 + 3, t + 3, x1 - 3, t + 4, EST[0])             # sombra bajo la tabla
    for px in (x0, x1 - 2):
        rect(L, px, y0, px + 2, yb, EST[3])
        rect(L, px, y0, px, yb, EST[4])
        rect(L, px + 2, y0, px + 2, yb, EST[2])
    rect(L, x0 + 3, 137, x1 - 3, yb, EST[0])                      # abajo: hueco oscuro
    for q in ((7, 70), (8, 71), (67, 96), (66, 97), (7, 120), (30, 65), (31, 65), (50, 111), (67, 50), (8, 140),
              (20, 87), (44, 43)):
        P(L, *q, OXIDO[1])
    img.alpha_composite(contornear(L))
    # --- arriba del mueble: las ollas del comedor
    ollon(img, 22, 41, 22, 14)
    ollon(img, 50, 41, 18, 10, tapa=False)
    L = capa()                                                      # fuentón dado vuelta arriba de la olla baja
    rect(L, 42, 26, 58, 30, ROJO[1])
    rect(L, 44, 24, 56, 25, ROJO[2])
    rect(L, 54, 26, 58, 30, ROJO[0])
    rect(L, 41, 30, 59, 30, ROJO[0])
    img.alpha_composite(contornear(L))
    # --- estante 1: paquetes
    yb1 = 63
    paquete(img, 10, yb1, 7, 12, tn("#3c6240", "#5c8848", "#8aae58"), AMAR[1])         # yerba
    paquete(img, 18, yb1, 7, 12, tn("#3c6240", "#5c8848", "#8aae58"), AMAR[1])
    paquete(img, 27, yb1, 8, 14, tn("#cdbfa8", "#f8f1e2", "#ffffff"), AZUL[1], CAL[3])   # harina
    paquete(img, 36, yb1, 8, 10, tn("#c98a2a", "#f2c14e", "#f7d97e"), ROJO[1])           # fideos
    paquete(img, 45, yb1, 6, 13, tn("#cdbfa8", "#f8f1e2", "#ffffff"), CELE[1])           # azúcar
    paquete(img, 52, yb1, 6, 9, tn("#c98a2a", "#f2c14e", "#f7d97e"), VERDE[1])           # polenta
    paquete(img, 58, yb1, 6, 9, tn("#c98a2a", "#f2c14e", "#f7d97e"), VERDE[1])
    # --- estante 2: latas, frascos, aceite
    yb2 = 85
    for k, x in enumerate((10, 16, 22)):
        L = capa()
        rect(L, x, yb2 - 7, x + 4, yb2, ROJO[1])
        rect(L, x, yb2 - 7, x + 4, yb2 - 7, CHAPA[3])
        rect(L, x, yb2 - 4, x + 4, yb2 - 2, AMAR[2] if k != 1 else CAL[2])
        rect(L, x + 4, yb2 - 6, x + 4, yb2, ROJO[0])
        img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 13, yb2 - 15, 17, yb2 - 8, ROJO[1])
    rect(L, 13, yb2 - 15, 17, yb2 - 15, CHAPA[3])
    rect(L, 13, yb2 - 12, 17, yb2 - 10, AMAR[2])
    img.alpha_composite(contornear(L))
    frasco(img, 32, yb2, CELE[3], c("#d8a050"), 9, 6)                 # dulce de leche casero
    frasco(img, 39, yb2, CELE[3], ROJO[1], 8, 5, AMAR[1])
    for x in (46, 52, 58):                                           # botellas de aceite
        L = capa()
        rect(L, x, yb2 - 11, x + 4, yb2, ACEITE[2])
        rect(L, x, yb2 - 11, x, yb2, ACEITE[3])
        rect(L, x + 4, yb2 - 10, x + 4, yb2, ACEITE[0])
        rect(L, x + 1, yb2 - 14, x + 3, yb2 - 12, ACEITE[3])
        rect(L, x + 1, yb2 - 16, x + 3, yb2 - 15, AMAR[0] if x != 52 else ROJO[1])
        rect(L, x, yb2 - 7, x + 4, yb2 - 4, CAL[3] if x != 58 else VERDE[2])
        img.alpha_composite(contornear(L))
    # --- estante 3: jarritos enlozados apilados, jarra, fuente
    yb3 = 109
    for k, x in enumerate((10, 17)):
        for j in range(3):
            jarrito(img, x + 2, yb3 - j * 5, (CELE, CAL, ROJO)[(k + j) % 3])
    L = capa()                                                      # jarra de plástico
    rect(L, 26, yb3 - 13, 33, yb3, c("#e2843e"))
    rect(L, 26, yb3 - 13, 27, yb3, c("#f4aa62"))
    rect(L, 32, yb3 - 12, 33, yb3, c("#b85e2a"))
    rect(L, 26, yb3 - 14, 34, yb3 - 14, CAL[3])
    rect(L, 34, yb3 - 10, 36, yb3 - 9, c("#b85e2a"))
    rect(L, 36, yb3 - 9, 36, yb3 - 4, c("#b85e2a"))
    rect(L, 34, yb3 - 4, 36, yb3 - 4, c("#b85e2a"))
    img.alpha_composite(contornear(L))
    L = capa()                                                      # asaderas apiladas
    for j in range(4):
        rect(L, 40 - (j % 2), yb3 - j * 3 - 2, 62 + (j % 2), yb3 - j * 3, HIERRO[1] if j % 2 else HIERRO[2])
        rect(L, 40 - (j % 2), yb3 - j * 3 - 2, 62 + (j % 2), yb3 - j * 3 - 2, ALU[1] if j % 2 else ALU[2])
    img.alpha_composite(contornear(L))
    # --- estante 4: cebollas en una red y un zapallo
    yb4 = 133
    L = capa()
    elipse(L, 50, yb4 - 7, 10, 7, c("#d87a3a"))
    elipse(L, 47, yb4 - 9, 5, 4, c("#f0a05a"))
    for x in (43, 50, 57):
        linea(L, [(x, yb4 - 13), (x - 1, yb4 - 1)], c("#b85e2a"))
    rect(L, 49, yb4 - 16, 51, yb4 - 14, PALO[1])
    img.alpha_composite(contornear(L))
    L = capa()
    for k, (x, y) in enumerate(((13, yb4 - 2), (19, yb4 - 2), (25, yb4 - 2), (16, yb4 - 7), (22, yb4 - 7), (29, yb4 - 3),
                                (19, yb4 - 12))):
        elipse(L, x + 0.5, y - 0.5, 3.4, 3.2, AMAR[0] if k % 3 else c("#e0a050"))
        P(L, x - 1, y - 2, AMAR[2])
        P(L, x, y - 4, PALO[3])
    img.alpha_composite(contornear(L))
    for y in range(yb4 - 13, yb4 + 1, 3):                            # la red
        for x in range(10, 33, 3):
            if img.getpixel((x, y))[:3] != EST[1][:3] and img.getpixel((x, y))[:3] != EST[0][:3]:
                P(img, x, y, ROJO[1])
    # --- abajo: cajón de gaseosas y bidón
    L = capa()
    rect(L, 10, 139, 36, 147, AMAR[1])
    rect(L, 10, 139, 36, 139, AMAR[2])
    rect(L, 10, 143, 36, 143, AMAR[0])
    for x in range(12, 36, 6):
        rect(L, x, 135, x + 3, 139, c("#5a8a54"))
        rect(L, x + 1, 133, x + 2, 134, c("#8aae58"))
        P(L, x + 1, 132, CHAPA[3])
        P(L, x + 2, 132, CHAPA[3])
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 42, 136, 58, 147, CELE[1])
    rect(L, 42, 136, 44, 147, CELE[2])
    rect(L, 55, 137, 58, 147, CELE[0])
    rect(L, 47, 133, 52, 135, CELE[1])
    rect(L, 48, 131, 51, 132, AZUL[1])
    rect(L, 44, 140, 56, 140, CELE[3])
    img.alpha_composite(contornear(L))


def jarrito(img, x, yb, ton=CELE):
    """Jarrito enlozado (5x5) con su asa."""
    L = capa(img.width, img.height)
    rect(L, x - 2, yb - 4, x + 2, yb, ton[2] if ton is not CAL else CAL[2])
    rect(L, x - 2, yb - 4, x - 2, yb, ton[3] if len(ton) > 3 else ton[2])
    rect(L, x + 2, yb - 3, x + 2, yb, ton[1])
    rect(L, x - 2, yb - 4, x + 2, yb - 4, NEGRO if ton is CAL else AZUL[0])
    P(L, x + 3, yb - 3, ton[1])
    P(L, x + 4, yb - 2, ton[1])
    P(L, x + 3, yb - 1, ton[1])
    img.alpha_composite(contornear(L))


def guirnalda(img, R):
    """Banderines de la misión, de punta a punta."""
    clavos = [(-4, 10), (135, 9), (270, 9), (405, 9), (484, 11)]
    colores = [AMAR, CELE, ROJO, CAL, VERDE, ROSA]
    k = 0
    for (xa, ya), (xb, yb) in zip(clavos, clavos[1:]):
        pts = []
        for x in range(xa, xb + 1):
            t = (x - xa) / (xb - xa)
            pts.append((x, round(ya + (yb - ya) * t + 9 * 4 * t * (1 - t))))
        for (x, y) in pts:
            P(img, x, y, PALO[0])
        for i in range(5, len(pts) - 6, 9):
            x, y = pts[i]
            ton = colores[k % len(colores)]
            k += 1
            L = capa()
            for j in range(7):
                m = 3 - (j + 1) // 2
                for dx in range(-m, m + 1):
                    col = ton[1] if dx <= 0 else ton[0]
                    if j == 0:
                        col = ton[2]
                    P(L, x + dx, y + 1 + j, col)
            if ton is CAL:
                P(L, x, y + 2, CELE[1])
                P(L, x, y + 3, CELE[1])
                P(L, x - 1, y + 2, CELE[1])
                P(L, x + 1, y + 2, CELE[1])                           # una crucecita
            img.alpha_composite(contornear(L))
    for (x, y) in clavos[1:-1]:
        P(img, x, y - 1, HIERRO[0])
        P(img, x, y, HIERRO[0])


def cosas_de_pared(img, R):
    # --- cables a la vista: del tubo al techo, por el techo, y baja a la llave
    cab = c("#4a403a")
    rect(img, 150, 7, 392, 7, cab)
    for x in range(150, 392, 26):
        P(img, x, 8, c("#8a7a6a"))                                    # grampas
    rect(img, 392, 7, 392, 34, cab)
    rect(img, 150, 7, 150, 9, cab)
    rect(img, 182, 7, 182, 62, cab)
    for y in range(12, 60, 13):
        P(img, 183, y, c("#8a7a6a"))
    L = capa()
    rect(L, 180, 62, 185, 69, c("#d6cfb4"))
    rect(L, 180, 62, 185, 62, c("#ece6d0"))
    rect(L, 182, 64, 183, 66, c("#8a7a6a"))
    img.alpha_composite(contornear(L))
    # --- repisa con frascos, y vasos de plástico colgando
    L = capa()
    rect(L, 84, 56, 130, 58, PALO[2])
    rect(L, 84, 56, 130, 56, PALO[3])
    for x in (88, 125):
        rect(L, x, 59, x + 1, 63, HIERRO[2])
        P(L, x + 2, 59, HIERRO[2])
    img.alpha_composite(contornear(L))
    frasco(img, 90, 55, CELE[3], c("#e8dca0"), 10, 7, c("#a8434a"))    # fideos
    frasco(img, 99, 55, CELE[3], SECO[2], 8, 6, c("#b89a4a"))          # yerba
    frasco(img, 107, 55, CELE[3], CAL[2], 7, 5, c("#5a7a94"))          # azúcar
    L = capa()                                                      # lata de aceite y caja de fósforos
    rect(L, 113, 45, 121, 55, c("#c9a63a"))
    rect(L, 113, 45, 114, 55, c("#e4c868"))
    rect(L, 120, 46, 121, 55, c("#a07e2a"))
    rect(L, 115, 48, 119, 52, c("#5c8848"))
    rect(L, 116, 43, 118, 44, ALU[2])
    rect(L, 124, 52, 128, 55, c("#cf4a4a"))
    rect(L, 124, 54, 128, 54, c("#f2c14e"))
    for q in ((113, 54), (114, 55), (121, 53)):
        P(L, *q, OXIDO[1])
    img.alpha_composite(contornear(L))
    for k, x in enumerate((97, 107, 117)):
        P(img, x, 59, HIERRO[0])
        P(img, x, 60, HIERRO[0])
        jarrito(img, x - 1, 66, (tn("#4f88a8", "#72aac4", "#9ccbdc", "#c9e6ee"), CAL,
                                 tn("#8f5a4a", "#c47a64", "#dc9c84", "#eec0aa"))[k])
    # --- el cartel de chapa
    L = capa()
    rect(L, 84, 22, 148, 32, c("#4e6e88"))
    rect(L, 84, 22, 148, 22, c("#6c8ea6"))
    rect(L, 84, 32, 148, 32, c("#3a566e"))
    texto3(L, 87, 25, "COMEDOR ESCOLAR", c("#ece6d0"))
    for q in ((85, 23), (147, 23), (85, 31), (147, 31)):
        P(L, *q, ALU[2])
    for q in ((86, 31), (87, 32), (146, 30), (145, 32), (110, 32), (84, 27), (148, 26), (130, 22)):
        P(L, *q, OXIDO[1])
    img.alpha_composite(contornear(L))
    for q in ((87, 34), (87, 35), (146, 34)):
        P(img, *q, OXIDO[2])                                         # el óxido chorreó la pared
    # --- almanaque de almacén
    L = capa()
    rect(L, 134, 37, 148, 57, c("#ece6d0"))
    rect(L, 134, 37, 148, 46, c("#d8a84a"))
    elipse(L, 141.5, 42, 3, 3, c("#b8454e"))
    rect(L, 134, 47, 148, 48, c("#b8454e"))
    for j in range(50, 57, 2):
        for i in range(136, 148, 2):
            P(L, i, j, CEMENTO[0] if (i + j) % 7 else c("#b8454e"))
    P(L, 147, 56, (0, 0, 0, 0))                                      # la punta doblada
    img.alpha_composite(contornear(L))
    P(img, 141, 36, HIERRO[0])
    # --- el menú, pegado con cinta
    L = capa()
    rect(L, 153, 22, 177, 50, c("#ece6d0"))
    for y in range(22, 51):
        if hsh(3, y, 3) % 3 == 0:
            P(L, 177, y, c("#cfc6ae"))
    texto3(L, 157, 25, "MENU", c("#4e6e88"))
    rect(L, 156, 31, 174, 31, c("#4e6e88"))
    texto3(L, 156, 34, "BIFES", c("#4a403a"))
    texto3(L, 156, 41, "PAPAS", c("#4a403a"))
    for q in ((163, 47), (165, 47), (163, 48), (164, 48), (165, 48), (164, 49)):
        P(L, *q, c("#cf4a4a"))                                       # un corazoncito con birome
    P(L, 153, 50, (0, 0, 0, 0))
    P(L, 154, 50, (0, 0, 0, 0))
    P(L, 153, 49, (0, 0, 0, 0))
    img.alpha_composite(contornear(L, c("#8a7a6a")))
    for (x, y) in ((154, 21), (174, 21)):
        rect(img, x, y, x + 3, y + 2, c("#e0d08c"))                    # cinta amarillenta
    # --- a la derecha de la ventana: cruz chica, termómetro, cartel de lavarse las manos
    L = capa()
    rect(L, 266, 12, 267, 22, PALO[1])
    rect(L, 263, 15, 270, 16, PALO[1])
    P(L, 266, 12, PALO[2])
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 278, 22, 282, 41, c("#ece6d0"))
    rect(L, 280, 25, 280, 38, c("#cf4a4a"))                           # hasta arriba de todo
    P(L, 280, 24, c("#dcd4bc"))
    elipse(L, 280.5, 39, 1.5, 1.5, c("#cf4a4a"))
    for y in range(25, 37, 3):
        P(L, 282, y, CEMENTO[0])
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 257, 44, 287, 66, c("#ece6d0"))
    rect(L, 257, 44, 287, 45, c("#6e9a78"))
    rect(L, 257, 65, 287, 66, c("#6e9a78"))
    texto3(L, 259, 47, "LAVARSE", c("#3c6240"))
    texto3(L, 259, 53, "LAS", c("#3c6240"))
    texto3(L, 259, 59, "MANOS", c("#3c6240"))
    for q in ((274, 53), (275, 54), (274, 55), (275, 56), (277, 53), (277, 55)):
        P(L, *q, CELE[1])                                            # gotitas
    for q in ((281, 59), (282, 58), (283, 59), (282, 60), (283, 61), (281, 61), (284, 60)):
        P(L, *q, c("#c9a488"))                                       # una manito
    img.alpha_composite(contornear(L, c("#8a7a6a")))
    for (x, y) in ((258, 43), (284, 43), (270, 66)):
        rect(img, x, y, x + 2, y + 1, c("#e0d08c"))
    # --- toalla colgada de un clavo, sobre los azulejos
    L = capa()
    for y in range(80, 104):
        for x in range(262, 272):
            if y == 80 and x not in (266, 267):
                continue
            if y == 81 and x not in (265, 266, 267, 268):
                continue
            col = c("#d9d0b8") if x % 3 else c("#c4baa0")
            if y in (96, 97, 99):
                col = c("#8aa8b4")
            if y >= 102 and x % 2:
                continue
            P(L, x, y, col)
    img.alpha_composite(contornear(L))
    P(img, 266, 79, HIERRO[0])
    # --- dibujos de los chicos arriba de la campana, reloj, y el tubo fluorescente
    dibujo(img, 296, 28, 16, 13, "casa")
    dibujo(img, 316, 31, 14, 12, "sol")
    dibujo(img, 334, 27, 15, 13, "flor")
    dibujo(img, 430, 44, 13, 14, "gente")
    L = capa()
    elipse(L, 383, 22, 6.5, 6.5, c("#8a9a84"))
    elipse(L, 383, 22, 5, 5, c("#ece6d0"))
    for q in ((382, 18), (382, 26), (379, 21), (386, 21)):
        P(L, *q, HIERRO[1])
    linea(L, [(382, 21), (382, 19)], NEGRO)
    linea(L, [(382, 21), (380, 23)], NEGRO)                           # se paró a las doce y media
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 392, 34, 444, 35, c("#b8b4a0"))
    rect(L, 392, 36, 395, 40, c("#b8b4a0"))
    rect(L, 441, 36, 444, 40, c("#b8b4a0"))
    rect(L, 396, 37, 440, 39, c("#fffdf0"))
    rect(L, 396, 39, 440, 39, c("#e6e2c8"))
    for x, col in ((396, "#3e3632"), (397, "#3e3632"), (398, "#5a4e48"), (399, "#7a6e64"), (400, "#a89e8c"),
                   (401, "#d0c8b0"), (440, "#a89e8c"), (439, "#d0c8b0")):
        rect(L, x, 37, x, 39, c(col))                                 # la punta quemada
    img.alpha_composite(contornear(L))
    for x in range(402, 438, 2):                                     # lo poco que alumbra
        P(img, x, 42, c("#f0ecd4"))
        P(img, x + 1, 32, c("#f0ecd4"))
    for k, (dx, dy) in enumerate(((0, 0), (1, 1), (1, 2), (2, 3), (4, 3), (5, 2))):
        P(img, 416 + dx, 30 + dy - 3, c("#6e625a")) if False else None
    # telaraña en el rincón y moscas
    for q in ((474, 8), (475, 9), (476, 10), (477, 11), (478, 12), (472, 8), (476, 8), (477, 9), (478, 9), (474, 11)):
        P(img, *q, c("#e4e6cf"))
    for q in ((246, 20), (300, 48), (131, 14)):
        P(img, *q, NEGRO)
        P(img, q[0] + 1, q[1] - 1, c("#8a7a6a"))
    # --- el riel con la sartén y los cucharones, bajo la campana
    L = capa()
    rect(L, 294, 78, 348, 78, HIERRO[1])
    for x in (296, 346):
        P(L, x, 77, HIERRO[0])
    elipse(L, 303.5, 92, 6.5, 6.5, HIERRO[1])
    elipse(L, 303.5, 92, 4.5, 4.5, HIERRO[0])
    P(L, 301, 89, HIERRO[2])
    P(L, 302, 88, HIERRO[2])
    rect(L, 303, 79, 304, 86, HIERRO[1])
    rect(L, 316, 79, 316, 92, ALU[2])
    elipse(L, 316.5, 95, 3, 3, ALU[2])
    elipse(L, 316.5, 95, 1.6, 1.6, ALU[0])
    rect(L, 326, 79, 326, 90, ALU[2])
    rect(L, 323, 91, 329, 97, ALU[2])
    for q in ((324, 92), (326, 92), (328, 92), (325, 94), (327, 94), (324, 96), (326, 96), (328, 96)):
        P(L, *q, ALU[0])
    elipse(L, 339.5, 93, 6, 6, ALU[2])
    rect(L, 333, 86, 346, 90, (0, 0, 0, 0))
    rect(L, 333, 90, 346, 91, ALU[3])
    for q in ((336, 93), (339, 93), (342, 93), (337, 95), (340, 95), (339, 97), (343, 95)):
        P(L, *q, ALU[0])
    rect(L, 339, 79, 339, 89, HIERRO[1])
    img.alpha_composite(contornear(L))
    # --- escoba entre el estante y la mesada
    L = capa()
    linea(L, [(73, 147), (72, 100)], PALO[2])
    rect(L, 70, 138, 75, 147, PAJA[0])
    for x in (70, 72, 74):
        rect(L, x, 141, x, 147, c("#8a7238"))
    rect(L, 70, 137, 75, 138, c("#8f5a4a"))
    img.alpha_composite(contornear(L))


def dibujo(img, x, y, w, h, tema):
    """Un dibujo de los chicos de la escuela, pegado con cinta."""
    L = capa()
    rect(L, x, y, x + w - 1, y + h - 1, CAL[3])
    if tema == "casa":
        rect(L, x, y + h - 3, x + w - 1, y + h - 1, VERDE[2])
        rect(L, x + 4, y + 6, x + 9, y + h - 4, ROJO[2])
        for j in range(3):
            rect(L, x + 4 - 1 + j, y + 5 - j, x + 9 + 1 - j, y + 5 - j, LADR[1])
        rect(L, x + 6, y + 8, x + 7, y + h - 4, MADERA[2])
        elipse(L, x + w - 3, y + 3, 2, 2, AMAR[1])
    elif tema == "sol":
        elipse(L, x + w / 2, y + h / 2, 3.2, 3.2, AMAR[1])
        for (dx, dy) in ((-5, 0), (5, 0), (0, -5), (0, 4), (-4, -4), (4, -4), (-4, 3), (4, 3)):
            P(L, x + w // 2 + dx, y + h // 2 + dy, c("#e2843e"))
    elif tema == "flor":
        rect(L, x + 7, y + 6, x + 7, y + h - 2, VERDE[1])
        P(L, x + 8, y + 9, VERDE[1])
        P(L, x + 6, y + 8, VERDE[1])
        for (dx, dy) in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            P(L, x + 7 + dx, y + 4 + dy, ROSA[1])
        P(L, x + 7, y + 4, AMAR[1])
        rect(L, x + 1, y + h - 2, x + w - 2, y + h - 2, VERDE[2])
    else:                                                           # tres personitas de la mano
        for k, col in enumerate((ROJO[1], AZUL[1], VERDE[1])):
            px = x + 2 + k * 4
            P(L, px, y + 4, c("#e0a882"))
            rect(L, px, y + 5, px, y + 8, col)
            P(L, px - 1, y + 6, col)
            P(L, px + 1, y + 6, col)
            P(L, px - 1, y + 9, col)
            P(L, px + 1, y + 9, col)
        rect(L, x + 1, y + 11, x + w - 2, y + 11, VERDE[2])
        P(L, x + w - 3, y + 2, AMAR[1])
        P(L, x + w - 2, y + 2, AMAR[1])
    img.alpha_composite(contornear(L))
    rect(img, x + w // 2 - 1, y - 1, x + w // 2 + 1, y, c("#e8d07c"))  # la cinta


# ============================================================================= EL PISO
def piso(img, R):
    """Mosaico granítico de escuela: gris, gastado, con la tierra colorada que entra de la calle."""
    n = ruido(W, H, 30, 12)
    n2 = ruido(W, H, 7, 13)
    TW, TH = 16, 10
    for y in range(PISO_Y, H):
        for x in range(W):
            tx, ty = x // TW, (y - PISO_Y) // TH
            lx, ly = x % TW, (y - PISO_Y) % TH
            h = hsh(tx, ty, 31) % 100
            k = 2 if h < 58 else 3 if h < 82 else 1
            ton = PG
            if h % 23 == 5:
                ton = tn("#8a6a56", "#a8846c", "#bc9a80", "#ccae94", "#d8c0a8")     # una baldosa cambiada
            col = ton[k]
            g = hsh(x, y, 5) % 37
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
                    col = ton[k - 1]                                    # gastado
                if h % 11 == 0 and (lx - 2) == (ly * 2 + h % 5) % 13:
                    col = c("#6e625a")                                  # rajadura
                if h % 17 == 3 and lx >= 11 and ly >= 6 and (lx - 11) + (ly - 6) >= 5:
                    col = c("#6e625a")                                  # esquina saltada
            if n[y, x] > 0.7 and hsh(x, y, 2) % 4 == 0 and lx not in (0, TW - 1):
                col = c("#cfa27a") if hsh(x, y, 4) % 2 else c("#dcb690")    # tierra de la calle
            P(img, x, y, col)
    # manchas de grasa frente a la cocina y la plancha, y agua frente a la pileta
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    for (cx, cy, rx, ry) in ((318, 158, 22, 7), (402, 157, 30, 6), (330, 170, 9, 3)):
        m |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n2 - 0.5) * 0.8 < 0.8
    out = mezclar(img, m & (yy >= 151), (92, 70, 52), 0.22)
    m = ((xx - 214) / 12.0) ** 2 + ((yy - 156) / 3.0) ** 2 + (n2 - 0.5) * 0.6 < 0.8
    out = mezclar(out, m & (yy >= 152), (120, 150, 160), 0.25)
    img.paste(out)


def sombras_de_contacto(img):
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    m |= (yy >= 148) & (yy <= 150) & (xx >= 4) & (xx <= 445)                     # zócalo de los muebles
    m |= (yy >= 151) & (yy <= 152) & (xx >= 4) & (xx <= 445) & ((xx + yy) % 2 == 0)
    m |= (yy >= 150) & (yy <= 172) & (xx >= 443) & (xx <= 479) & (yy <= 172)   # bajo la heladera
    m |= (yy >= 173) & (yy <= 174) & (xx >= 445) & ((xx + yy) % 2 == 0)
    m |= (yy >= 238) & (yy <= 248) & (xx >= 183) & (xx <= 297)                   # bajo la mesa
    m |= (yy >= 249) & (yy <= 250) & (xx >= 185) & (xx <= 295) & ((xx + yy) % 2 == 0)
    m |= ((xx - 36) / 16.0) ** 2 + ((yy - 180) / 3.5) ** 2 <= 1                   # bajo la bolsa
    return mezclar(img, m, (110, 52, 44), 0.32)


# ============================================================================= MUEBLES DEL FONDO
def granito(L, x0, y0, x1, y1, ton=GRAN, sem=0):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            h = hsh(x, y, 17 + sem) % 23
            col = ton[2]
            if h == 0:
                col = ton[0]
            elif h in (1, 2):
                col = ton[1]
            elif h == 3:
                col = ton[3]
            P(L, x, y, col)
    rect(L, x0, y0, x1, y0, ton[1])                                  # sombra contra la pared
    rect(L, x0, y1 - 1, x1, y1 - 1, ton[3])                           # el filo
    rect(L, x0, y1, x1, y1, ton[1])


def puertita(L, x0, x1, y0, y1, sem=0):
    rect(L, x0, y0, x1, y1, CELE[1])
    rect(L, x0, y0, x1, y0, CELE[2])
    rect(L, x0, y0, x0, y1, CELE[2])
    rect(L, x1, y0, x1, y1, CELE[0])
    rect(L, x0 + 3, y0 + 3, x1 - 3, y1 - 2, CELE[0])
    rect(L, x0 + 4, y0 + 4, x1 - 3, y1 - 2, CELE[1])
    for k in range(5):                                              # pintura saltada
        x = x0 + 2 + hsh(k, sem, 4) % max(1, (x1 - x0 - 3))
        y = y0 + 1 + hsh(k, sem, 5) % (y1 - y0)
        P(L, x, y, MADERA[3])
        if k % 2:
            P(L, x + 1, y, MADERA[2])
    P(L, x1 - 2, (y0 + y1) // 2, BRONCE[2])
    P(L, x1 - 2, (y0 + y1) // 2 + 1, BRONCE[0])


def mesada(img, R):
    """Mesada de acero inoxidable de comedor: abollada, rayada, con el estante de abajo lleno."""
    x0, x1 = MESADA
    L = capa()
    acero(L, x0, TOP_Y0, x1, TOP_Y1)
    rect(L, x0, TOP_Y0, x1, TOP_Y0, ACERO[0])
    rect(L, x0, TOP_Y0 + 1, x1, TOP_Y0 + 1, ACERO[1])
    for (cx, cy, rx, ry) in ((140, 124, 7, 3), (172, 119, 5, 2), (266, 121, 4, 2), (118, 117, 4, 2)):   # abolladuras
        elipse(L, cx, cy, rx, ry, ACERO[1])
        elipse(L, cx + 1, cy + 0.6, rx - 1, ry - 0.6, ACERO[4])
        elipse(L, cx, cy, rx - 2, ry - 1, ACERO[2])
    for (a, b, cc, d) in ((122, 126, 134, 123), (158, 116, 166, 118), (100, 128, 112, 127), (270, 127, 282, 125)):
        linea(L, [(a, b), (cc, d)], ACERO[1])                          # rayones
    rect(L, x0, TOP_Y1 - 1, x1, TOP_Y1 - 1, ACERO[4])                 # el filo
    rect(L, x0, TOP_Y1, x1, TOP_Y1 + 1, ACERO[3])
    rect(L, x0, TOP_Y1 + 2, x1, TOP_Y1 + 2, ACERO[0])
    for x in range(x0 + 6, x1, 17):
        P(L, x, TOP_Y1 + 1, ACERO[1])
    # abajo: el hueco, el estante y las patas
    rect(L, x0, FRENTE_Y0 + 1, x1, FRENTE_Y1 + 1, c("#3e3834"))
    rect(L, x0, FRENTE_Y0 + 1, x1, FRENTE_Y0 + 2, c("#2e2824"))
    rect(L, x0, 145, x1, 146, ACERO[1])
    rect(L, x0, 145, x1, 145, ACERO[3])
    for px in (x0, 148, 183, 255, x1 - 2):
        rect(L, px, FRENTE_Y0 + 1, px + 2, FRENTE_Y1 + 1, ACERO[2])
        rect(L, px, FRENTE_Y0 + 1, px, FRENTE_Y1 + 1, ACERO[4])
        rect(L, px + 2, FRENTE_Y0 + 1, px + 2, FRENTE_Y1 + 1, ACERO[0])
        P(L, px + 1, FRENTE_Y1, OXIDO[1])
        P(L, px + 1, FRENTE_Y1 + 1, OXIDO[0])
    img.alpha_composite(contornear(L))
    yb = 144
    # --- en el estante de abajo
    ollon(img, 93, yb, 20, 7)
    L = capa()                                                      # bandejas de plástico apiladas
    for j in range(5):
        rect(L, 109 - (j % 2), yb - j * 2 - 1, 126 + (j % 2), yb - j * 2,
             (c("#b8846c"), c("#9aa88e"), c("#b8846c"), c("#c4b488"), c("#9aa88e"))[j])
        rect(L, 109 - (j % 2), yb - j * 2 - 1, 126 + (j % 2), yb - j * 2 - 1,
             (c("#d0a088"), c("#b8c4aa"), c("#d0a088"), c("#dcd0a4"), c("#b8c4aa"))[j])
    img.alpha_composite(contornear(L))
    L = capa()                                                      # cajón plástico con cebollas
    rect(L, 131, yb - 7, 146, yb, c("#a8434a"))
    for x in range(132, 146, 3):
        rect(L, x, yb - 5, x + 1, yb - 1, c("#6e2a32"))
    rect(L, 131, yb - 7, 146, yb - 7, c("#c86a6a"))
    for x in (134, 139, 143):
        elipse(L, x + 0.5, yb - 9, 2.4, 2, c("#c9a04a"))
        P(L, x, yb - 10, c("#e8c878"))
    img.alpha_composite(contornear(L))
    L = capa()                                                      # bidón de aceite y bolsa de harina
    rect(L, 153, yb - 9, 162, yb, c("#d8b040"))
    rect(L, 153, yb - 9, 154, yb, c("#ecd070"))
    rect(L, 161, yb - 8, 162, yb, c("#a8842a"))
    rect(L, 155, yb - 6, 160, yb - 3, c("#ece6d0"))
    rect(L, 156, yb - 11, 158, yb - 10, c("#cf4a4a"))
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 166, yb - 8, 180, yb, c("#ded6c0"))
    rect(L, 166, yb - 8, 167, yb, c("#f0ead8"))
    rect(L, 178, yb - 7, 180, yb, c("#bcb29a"))
    rect(L, 169, yb - 5, 176, yb - 2, c("#5a7a94"))
    rect(L, 167, yb - 9, 179, yb - 9, c("#bcb29a"))
    img.alpha_composite(contornear(L))
    L = capa()                                                      # bajo la pileta: sifón, balde, lavandina
    rect(L, 219, 134, 222, 139, c("#cfc6ae"))
    rect(L, 219, 139, 230, 141, c("#cfc6ae"))
    rect(L, 228, 134, 230, 139, c("#cfc6ae"))
    rect(L, 219, 134, 219, 139, c("#ece6d0"))
    rect(L, 218, 136, 223, 136, c("#a89e88"))
    P(L, 221, 142, CELE[2])                                          # pierde
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 192, yb - 8, 203, yb, c("#5a7a94"))
    rect(L, 192, yb - 8, 193, yb, c("#84a2b8"))
    rect(L, 202, yb - 7, 203, yb, c("#3e5a72"))
    rect(L, 191, yb - 9, 204, yb - 9, c("#84a2b8"))
    rect(L, 195, yb - 11, 200, yb - 10, c("#cfc6ae"))                  # un trapo adentro
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 238, yb - 8, 242, yb, c("#e8d870"))
    rect(L, 238, yb - 8, 238, yb, c("#f6eca0"))
    rect(L, 239, yb - 10, 241, yb - 9, c("#5a7a94"))
    rect(L, 238, yb - 5, 242, yb - 3, c("#cf4a4a"))
    rect(L, 246, yb - 6, 250, yb, c("#9aa88e"))
    rect(L, 247, yb - 8, 249, yb - 7, c("#ece6d0"))
    img.alpha_composite(contornear(L))
    L = capa()                                                      # bidón de agua
    rect(L, 261, yb - 9, 274, yb, c("#8ab4c4"))
    rect(L, 261, yb - 9, 263, yb, c("#b4d4de"))
    rect(L, 272, yb - 8, 274, yb, c("#5a8a9c"))
    rect(L, 263, yb - 5, 272, yb - 5, c("#b4d4de"))
    rect(L, 265, yb - 11, 269, yb - 10, c("#4e6e88"))
    img.alpha_composite(contornear(L))
    ollon(img, 281, yb, 8, 5, tapa=False)

    # --- pileta de acero
    px0, px1 = 190, 250
    L = capa()
    rect(L, px0, 114, px1, 129, ACERO[4])
    rect(L, px0, 129, px1, 129, ACERO[2])
    rect(L, px0 + 3, 116, px1 - 3, 127, ACERO[1])
    rect(L, px0 + 3, 116, px1 - 3, 118, ACERO[0])
    rect(L, px0 + 3, 116, px0 + 4, 127, ACERO[0])
    rect(L, px0 + 5, 119, px1 - 3, 127, ACERO[2])
    rect(L, px0 + 5, 126, px1 - 4, 127, ACERO[3])
    rect(L, 219, 122, 221, 123, HIERRO[0])
    for q in ((218, 122), (222, 123), (217, 123), (223, 122), (218, 124)):
        P(L, *q, OXIDO[1])                                           # óxido alrededor del desagüe
    for q in ((212, 124), (213, 124), (226, 121), (227, 121), (228, 122), (206, 121)):
        P(L, *q, CELE[2])
    for x in range(px0 + 6, px1 - 4, 5):
        P(L, x, 119, c("#dcdccc"))                                    # sarro
    img.alpha_composite(contornear(L, c("#5e5a56")))
    jarrito(img, 238, 125, tn("#8f5a4a", "#c47a64", "#dc9c84", "#eec0aa"))
    linea(img, [(203, 125), (210, 121)], ALU[1])
    linea(img, [(205, 126), (213, 123)], ALU[3])
    L = capa()                                                      # canilla
    rect(L, 218, 100, 222, 102, ALU[1])
    rect(L, 219, 103, 221, 110, ALU[2])
    rect(L, 219, 103, 219, 110, ALU[3])
    rect(L, 221, 105, 221, 112, ALU[0])
    rect(L, 219, 111, 221, 114, ALU[2])
    rect(L, 216, 97, 224, 98, c("#5a7a94"))
    rect(L, 220, 96, 220, 99, c("#3e5a72"))
    P(L, 219, 104, c("#8ab49a"))                                     # verdín
    P(L, 220, 108, c("#8ab49a"))
    for k in range(4):                                              # atada con un trapito porque pierde
        P(L, 218 + k, 106, c("#cfc6ae"))
    P(L, 222, 107, c("#cfc6ae"))
    P(L, 223, 108, c("#cfc6ae"))
    img.alpha_composite(contornear(L))
    P(img, 220, 117, CELE[3])
    P(img, 220, 118, c("#ffffff"))
    for y in range(103, 112):                                        # la mancha que dejó la gotera en el azulejo
        if y % 2:
            P(img, 224, y, OXIDO[2])
    L = capa()
    rect(L, 193, 112, 198, 113, c("#e8e0b8"))
    rect(L, 193, 113, 198, 113, c("#c8bc90"))
    rect(L, 242, 111, 248, 112, c("#d8b848"))
    rect(L, 242, 113, 248, 113, c("#5c7a50"))
    img.alpha_composite(contornear(L))
    L = capa()
    rect(L, 175, 104, 180, 115, c("#a8bc78"))
    rect(L, 175, 104, 176, 115, c("#c8d898"))
    rect(L, 180, 105, 180, 115, c("#7e9458"))
    rect(L, 176, 108, 180, 111, CAL[2])
    rect(L, 177, 101, 178, 103, c("#cf4a4a"))
    img.alpha_composite(contornear(L))

    # --- los platos: la pila de loza y el repasador
    pl = plato()
    for k in range(7):
        pegar(img, pl, 82, 113 - k * 2)
    L = capa()
    rect(L, 108, 108, 113, 117, c("#c4764a"))                         # lata con cubiertos
    rect(L, 108, 108, 108, 117, c("#dc9668"))
    rect(L, 113, 109, 113, 117, c("#9a5a36"))
    rect(L, 108, 111, 113, 113, c("#ece6d0"))
    for k, x in enumerate((108, 110, 112, 113)):
        rect(L, x, 100 + (k % 2) * 2, x, 107, ALU[2] if k % 2 else ALU[3])
    P(L, 108, 99, ALU[2])
    P(L, 109, 100, ALU[2])
    rect(L, 111, 98, 113, 100, PALO[2])
    img.alpha_composite(contornear(L))
    L = capa()                                                      # repasador colgando del borde, ya gris
    for y in range(124, 143):
        for x in range(152, 165):
            if y > 141 and (x in (152, 164)):
                continue
            col = c("#dcd4bc")
            if (x - 152) in (2, 10):
                col = c("#8aa2b0")
            if y in (127, 139):
                col = c("#a8b8be")
            if hsh(x // 2, y // 2, 81) % 9 == 0:
                col = c("#c4b89a")                                     # manchas
            if y >= 133 and x >= 162:
                col = c("#b8ae94")
            P(L, x, y, col)
    img.alpha_composite(contornear(L))
    rect(img, 152, 133, 164, 133, c("#b8ae94"))

    # --- escurridor con platos parados
    L = capa()
    rect(L, 259, 126, 285, 128, c("#9aa88e"))
    rect(L, 259, 128, 285, 128, c("#7a8870"))
    for x in range(261, 285, 4):
        rect(L, x, 118, x, 126, ALU[1])
    for k, x in enumerate((262, 266, 270)):
        rect(L, x, 114, x + 2, 125, LOZA[3])
        rect(L, x + 2, 114, x + 2, 125, LOZA[1])
        P(L, x, 114, (0, 0, 0, 0))
        P(L, x + 2, 114, (0, 0, 0, 0))
        rect(L, x, 115, x, 124, AZUL[1])
    img.alpha_composite(contornear(L))
    L = capa()                                                      # vasos de plástico boca abajo
    for k, x in enumerate((276, 281)):
        rect(L, x, 120, x + 3, 125, (c("#c47a64"), c("#8ab4c4"))[k])
        rect(L, x, 120, x, 125, (c("#dc9c84"), c("#b4d4de"))[k])
    img.alpha_composite(contornear(L))


def cocina_gas(img, R):
    """Cocina industrial vieja: hierro negro, perillas que faltan, grasa de años."""
    x0, x1 = COCINA
    x1 -= 1
    L = capa()
    acero(L, x0, 104, x1, 109, 3)                                     # el respaldo
    rect(L, x0, 104, x1, 104, ACERO[4])
    rect(L, x0, 109, x1, 109, ACERO[0])
    rect(L, x0, 110, x1, TOP_Y1, IND[2])
    rect(L, x0 + 1, 111, x1 - 1, TOP_Y1 - 1, c("#2e2826"))
    rect(L, x0, TOP_Y1 + 1, x1, FRENTE_Y1 + 1, IND[1])                # frente
    rect(L, x0, TOP_Y1 + 1, x1, TOP_Y1 + 1, IND[3])
    rect(L, x0, TOP_Y1 + 2, x1, 137, IND[2])
    rect(L, x0, TOP_Y1 + 2, x0 + 1, FRENTE_Y1 + 1, IND[2])
    rect(L, x1 - 1, TOP_Y1 + 2, x1, FRENTE_Y1 + 1, IND[0])
    for k, x in enumerate(range(x0 + 6, x1 - 5, 11)):                 # perillas (falta una)
        if k == 3:
            P(L, x + 1, 135, ALU[2])
            continue
        rect(L, x, 134, x + 2, 136, c("#8a3a40") if k != 1 else NEGRO)
        P(L, x + 1 if k % 2 else x, 134, c("#d0a8a0"))
    rect(L, x0 + 2, 138, x1 - 2, 138, c("#a8842a"))                   # el caño de gas
    rect(L, x0 + 4, 140, x1 - 4, FRENTE_Y1, IND[0])                   # la puerta del horno
    rect(L, x0 + 5, 141, x1 - 5, FRENTE_Y1 - 1, IND[1])
    rect(L, x0 + 8, 142, x1 - 8, 142, ALU[1])                         # manija
    rect(L, x0 + 8, 142, x0 + 20, 142, ALU[2])
    rect(L, x0, FRENTE_Y1 + 1, x1, FRENTE_Y1 + 1, IND[0])
    for q in ((x0 + 1, 146), (x0 + 2, 147), (x1 - 2, 147), (x1 - 1, 145), (x0 + 3, 147), (x1 - 12, 144), (x0 + 14, 146),
              (x0 + 15, 146), (x0 + 30, 145), (x1 - 3, 140), (x0 + 24, 133), (x0 + 40, 147), (x0 + 41, 146)):
        P(L, *q, OXIDO[1])
    for q in ((x0 + 9, 133), (x0 + 9, 134), (x0 + 31, 133), (x0 + 31, 134), (x0 + 31, 135), (x0 + 47, 133)):
        P(L, *q, c("#a8842a"))                                       # grasa chorreada
    img.alpha_composite(contornear(L))
    for (hx, hy) in ((308, 116), (335, 116), (308, 126), (335, 126)):
        elipse(img, hx + 0.5, hy + 0.5, 9, 3.8, c("#1f1917"))
        elipse(img, hx + 0.5, hy + 0.5, 7, 2.8, c("#4a3e3a"))
        elipse(img, hx + 0.5, hy + 0.5, 3, 1.3, c("#6e5c58"))
        rect(img, hx - 9, hy, hx + 9, hy, c("#1f1717"))
        rect(img, hx, hy - 3, hx, hy + 3, c("#1f1717"))
        P(img, hx, hy, ALU[1])
        P(img, hx - 5, hy + 1, OXIDO[0])
    for x in range(300, 318, 2):
        P(img, x, 127, AZUL[2])
        P(img, x + 1, 128, c("#bfe0f4"))
    PAVA = ["....hhh....",
            "...h...h...",
            "...aAAa....",
            "..aAAAAa.ss",
            ".aALAAAasS.",
            ".aAAAAAAs..",
            ".tAAAAAtd..",
            "..tttttt..."]
    poner(img, sprite(PAVA, {"h": NEGRO, "a": ALU[2], "A": ALU[3], "L": c("#ffffff"), "s": ALU[1], "S": ALU[2],
                             "d": ALU[0], "t": c("#4a3e3a")}, CONT), 336, 121)
    pegar(img, olla(0), OLLA[0], OLLA[1])
    L = capa()                                                      # un trapo en la manija del horno
    for y in range(142, 148):
        for x in range(x1 - 15, x1 - 8):
            P(L, x, y, c("#cfc6ae") if (x + y) % 4 else c("#a8947a"))
    img.alpha_composite(contornear(L))


def garrafa(img):
    x = 358
    L = capa()
    rect(L, x - 5, 128, x + 5, 146, c("#c2623a"))
    rect(L, x - 5, 128, x - 4, 146, c("#e08a5a"))
    rect(L, x + 3, 128, x + 5, 146, c("#9a4a2c"))
    rect(L, x - 4, 126, x + 4, 127, c("#c2623a"))
    rect(L, x - 4, 147, x + 4, 147, c("#7a3a26"))
    rect(L, x - 5, 136, x + 5, 136, c("#9a4a2c"))
    for q in ((x - 2, 131), (x + 1, 140), (x - 3, 143), (x + 2, 133)):
        P(L, *q, ALU[1])                                             # pintura saltada
    rect(L, x - 3, 131, x + 1, 133, CAL[2]) if False else None
    rect(L, x - 3, 122, x + 3, 125, c("#9a4a2c"))                      # el aro de arriba
    rect(L, x - 2, 123, x + 2, 124, (0, 0, 0, 0))
    rect(L, x - 1, 121, x + 1, 125, BRONCE[1])                        # válvula
    rect(L, x - 2, 119, x + 2, 120, ALU[2])                           # regulador
    img.alpha_composite(contornear(L))
    for (px, py) in ((355, 119), (354, 118), (353, 117), (352, 117), (351, 118), (350, 119), (350, 120), (350, 121)):
        P(img, px, py, c("#e2843e"))                                  # la manguera naranja


def banco_plancha(img, R):
    x0, x1 = BANCO
    L = capa()
    for y in range(TOP_Y0, TOP_Y1 + 1):
        for x in range(x0, x1 + 1):
            h = hsh(x // 2, y, 41) % 11
            P(L, x, y, CEMENTO[2] if h > 2 else CEMENTO[3] if h else CEMENTO[1])
    rect(L, x0, TOP_Y0, x1, TOP_Y0, CEMENTO[1])
    rect(L, x0, TOP_Y1, x1, TOP_Y1, CEMENTO[3])
    rect(L, x0, TOP_Y1 + 1, x1, TOP_Y1 + 1, CEMENTO[0])
    ladrillos(L, x0, FRENTE_Y0, x1, FRENTE_Y1 + 1, sem=9)
    for y in range(FRENTE_Y0, FRENTE_Y0 + 5):                         # tiznado bajo la plancha
        for x in range(x0, x1 + 1):
            if hsh(x, y, 14) % (2 + (y - FRENTE_Y0)) == 0:
                P(L, x, y, c("#5a4238"))
    # el nicho con la garrafita de la plancha
    rect(L, 392, 136, 416, 148, c("#3a2422"))
    rect(L, 392, 136, 416, 136, c("#2e1f1f"))
    rect(L, 399, 139, 409, 148, c("#4f88a8"))
    rect(L, 399, 139, 400, 148, c("#72aac4"))
    rect(L, 407, 140, 409, 148, c("#3a6884"))
    rect(L, 402, 137, 406, 138, c("#3a6884"))
    img.alpha_composite(contornear(L))
    # la plancha de hierro
    px0, px1 = PLANCHA
    L = capa()
    rect(L, px0, 114, px1, 129, c("#4a3e3c"))
    for y in range(114, 130):
        for x in range(px0, px1 + 1):
            h = hsh(x // 3, y, 51) % 9
            if h == 0:
                P(L, x, y, c("#5c4e4a"))
            elif h == 1:
                P(L, x, y, c("#3e3432"))
    rect(L, px0, 114, px1, 114, c("#6e5c58"))
    rect(L, px0, 114, px0, 129, c("#6e5c58"))
    for (bx, by) in BIFES:                                           # donde va cada bife: más curada, brilla
        elipse(L, bx, by, 10, 5.2, c("#3a302e"))
        elipse(L, bx - 1, by - 0.5, 7, 3.2, c("#453a38"))
        rect(L, bx - 5, by - 3, bx - 1, by - 3, c("#7a6a64"))
        P(L, bx + 5, by + 2, c("#7a6a64"))
    rect(L, px0, 130, px1, 131, c("#2e2424"))                         # el canto
    for sx in (px0 - 3, px1 + 1):                                    # manijas
        rect(L, sx, 119, sx + 2, 124, c("#2e2424"))
        rect(L, sx + (1 if sx < px0 else 0), 120, sx + (2 if sx < px0 else 1), 123, (0, 0, 0, 0))
    img.alpha_composite(contornear(L))
    for sx in (px0 - 3, px1 + 1):
        rect(img, sx + (1 if sx < px0 else 0), 120, sx + (2 if sx < px0 else 1), 123, CEMENTO[2])
    for x in range(px0 + 3, px1 - 2, 3):                             # la llama asomando abajo
        P(img, x, 132, AZUL[2])
        P(img, x + 1, 132, c("#bfe0f4") if (x // 3) % 2 else AZUL[1])
    # colgados del frente: pinza, espátula y un trapo
    L = capa()
    rect(L, 372, 134, 372, 145, ALU[2])
    rect(L, 374, 134, 374, 145, ALU[1])
    P(L, 373, 134, ALU[2])
    rect(L, 380, 134, 380, 140, MADERA[2])
    rect(L, 378, 141, 382, 146, ALU[2])
    rect(L, 378, 146, 382, 146, ALU[0])
    img.alpha_composite(contornear(L))
    L = capa()
    for y in range(133, 146):
        for x in range(424, 436):
            if y > 142 and (x + y) % 5 == 0:
                continue
            col = c("#f6e8c4") if (x - 424) % 4 else CELE[1]
            if x >= 433:
                col = c("#e6d2a8") if col != CELE[1] else CELE[0]
            P(L, x, y, col)
    img.alpha_composite(contornear(L))
    # salero, pimentero y botella de aceite en el fondo del banco no: quedan en la pared
    L = capa()
    rect(L, 438, 104, 441, 113, ACEITE[2])
    rect(L, 438, 104, 438, 113, ACEITE[3])
    rect(L, 439, 101, 440, 103, ACEITE[3])
    rect(L, 439, 99, 440, 100, ROJO[1])
    rect(L, 438, 108, 441, 110, CAL[3])
    img.alpha_composite(contornear(L))


def tizne(img):
    """El hollín de años arriba de la cocina y la plancha."""
    n = ruido(W, H, 10, 77)
    yy, xx = np.mgrid[0:H, 0:W]
    m = np.zeros((H, W), bool)
    for (cx, rx, alto) in ((320, 30, 34), (403, 40, 30)):
        d = ((xx - cx) / rx) ** 2 + ((yy - 111) / alto) ** 2 + (n - 0.5) * 0.9
        m |= (d < 0.75) & (yy < 111) & (yy >= 72)
    img = mezclar(img, m, (120, 84, 60), 0.22)
    m2 = np.zeros((H, W), bool)
    for (cx, rx, alto) in ((320, 22, 18), (403, 32, 16)):
        d = ((xx - cx) / rx) ** 2 + ((yy - 111) / alto) ** 2 + (n - 0.5) * 0.9
        m2 |= (d < 0.7) & (yy < 111) & (yy >= 72)
    return mezclar(img, m2, (100, 66, 50), 0.2)


def mesa_larga(img, R):
    """Abajo de todo: el borde de una mesa del comedor, de fórmica, ya puesta para el grupo."""
    x0, x1, y0 = 92, 388, 256
    L = capa()
    for y in range(y0, H):
        for x in range(x0, x1 + 1):
            col = FORM[2]
            g = hsh(x // 3, y // 2, 71) % 13
            if g == 0:
                col = FORM[1]
            elif g == 1:
                col = FORM[3]
            if hsh(x // 14, y // 5, 72) % 17 == 0 and (x + y) % 2:
                col = c("#a8947a")                                     # gastada: se ve el aglomerado
            P(L, x, y, col)
    rect(L, x0, y0, x1, y0 + 1, ACERO[3])                             # el canto de aluminio
    rect(L, x0, y0 + 1, x1, y0 + 1, ACERO[1])
    for x in (x0 + 100, x0 + 200):
        rect(L, x, y0, x, H - 1, c("#7a8870"))                         # son varias mesas juntas
    for q in ((x0 + 1, y0 + 2), (x0 + 2, y0 + 2), (x0 + 1, y0 + 3), (x1 - 1, y0 + 2), (x0 + 99, y0 + 2)):
        P(L, *q, c("#a8947a"))
    img.alpha_composite(contornear(L))
    pl = plato()
    vasos = [tn("#8f5a4a", "#c47a64", "#dc9c84"), tn("#5a8a9c", "#8ab4c4", "#b4d4de"), tn("#a8842a", "#d8b848", "#ecd070"),
             tn("#5c7a50", "#8aa878", "#b0c8a0")]
    for k, x in enumerate(range(x0 + 8, x1 - 24, 38)):
        pegar(img, pl, x, 260)
        v = vasos[k % 4]
        Lv = capa()
        rect(Lv, x + 27, 259, x + 30, 265, v[1])
        rect(Lv, x + 27, 259, x + 27, 265, v[2])
        rect(Lv, x + 30, 260, x + 30, 265, v[0])
        img.alpha_composite(contornear(Lv))
        linea(img, [(x + 23, 263), (x + 23, 269)], ALU[1])
    L = capa()                                                      # la jarra de jugo, transpirada
    rect(L, 232, 254, 239, 267, c("#d8c8a0"))
    rect(L, 232, 258, 239, 267, c("#e8a050"))
    rect(L, 232, 254, 233, 267, c("#f0e4c4"))
    rect(L, 240, 257, 241, 258, c("#b4d4de"))
    rect(L, 241, 258, 241, 263, c("#b4d4de"))
    for q in ((235, 260), (237, 263), (236, 266), (234, 264)):
        P(L, *q, c("#fbe0b0"))
    img.alpha_composite(contornear(L))


def rincones(img, R):
    """Lo que quedó en el piso, abajo (fuera de donde se camina)."""
    L = capa()                                                      # cajón de verdulería con tomates
    rect(L, 4, 256, 36, 269, PALO[2])
    rect(L, 4, 256, 36, 256, PALO[3])
    rect(L, 6, 258, 34, 266, c("#4a3e36"))
    for k, (x, y) in enumerate(((9, 261), (15, 260), (21, 262), (27, 260), (31, 263), (12, 265), (18, 265), (25, 265))):
        elipse(L, x + 0.5, y + 0.5, 3.2, 2.8, c("#b8454e") if k % 4 else c("#c87a3a"))
        P(L, x - 1, y - 1, c("#d87a78"))
        P(L, x, y - 2, VERDE[1])
    rect(L, 4, 267, 36, 267, PALO[1])
    img.alpha_composite(contornear(L))
    L = capa()
    elipse(L, 51, 262, 10, 7, c("#c47a3e"))
    elipse(L, 48, 260, 5, 3.5, c("#dc9a5c"))
    for x in (45, 51, 57):
        linea(L, [(x, 256), (x - 1, 268)], c("#a05e2c"))
    rect(L, 50, 253, 52, 255, PALO[1])
    img.alpha_composite(contornear(L))
    # balde y trapo de piso con el secador
    L = capa()
    rect(L, 404, 257, 418, 269, c("#a8434a"))
    rect(L, 404, 257, 405, 269, c("#c86a6a"))
    rect(L, 416, 258, 418, 269, c("#7e2e38"))
    elipse(L, 411, 257.5, 7.5, 2.5, c("#c86a6a"))
    elipse(L, 411, 257.8, 6, 1.6, c("#6e8a94"))
    img.alpha_composite(contornear(L))
    L = capa()
    linea(L, [(424, 268), (400, 254)], PALO[2])
    rect(L, 420, 264, 434, 269, c("#bcb29a"))
    for x in range(420, 435, 3):
        rect(L, x, 265, x, 269, c("#9a907a"))
    img.alpha_composite(contornear(L))
    # trapo de piso frente a la mesada
    L = capa()
    for y in range(153, 159):
        for x in range(262, 281):
            if (y in (153, 158)) and x in (262, 280):
                continue
            P(L, x, y, c("#b8ae94") if (x - 262) % 6 != 2 else c("#7a94a0"))
    for q in ((266, 155), (273, 156), (277, 154), (269, 157)):
        P(L, *q, c("#8a8068"))
    img.alpha_composite(contornear(L, c("#6e625a")))


# ============================================================================= CAPAS
def capa_mesa(R):
    """Mesa de comedor escolar: fórmica gastada, canto de aluminio, patas de caño. Tablero: x 180..300, y 196..228."""
    x0, y0, x1, y1 = MESA
    L = capa()
    CA = tn("#2e2a28", "#4e4a46", "#6e6a64")
    for px in (x0 + 3, x1 - 5):                                      # patas de caño
        rect(L, px, y1 + 5, px + 2, 246, CA[1])
        rect(L, px, y1 + 5, px, 246, CA[2])
        P(L, px + 1, 240, OXIDO[1])
        P(L, px + 1, 244, OXIDO[0])
        rect(L, px - 1, 246, px + 3, 246, NEGRO)                      # regatón
    rect(L, x0 + 6, y1 + 9, x1 - 6, y1 + 10, CA[0])                   # travesaño
    for px in (x0 + 12, x1 - 14):
        rect(L, px, y1 + 5, px + 1, 240, CA[0])
    for y in range(y0, y1 + 1):                                      # la fórmica
        for x in range(x0, x1 + 1):
            col = MESAF[2]
            g = hsh(x // 4, y // 2, 61) % 11
            if g == 0:
                col = MESAF[3]
            elif g == 1:
                col = MESAF[1]
            P(L, x, y, col)
    n = ruido(W, H, 8, 55)
    for y in range(y0, y1 + 1):                                      # gastada en los bordes y donde se apoya todo el mundo
        for x in range(x0, x1 + 1):
            b = min(x - x0, x1 - x, y - y0, (y1 - y) * 2)
            if b < 5 and n[y, x] > 0.42 + b * 0.07:
                P(L, x, y, c("#b09a78") if (x + y) % 3 else c("#96805e"))
            elif n[y, x] > 0.8:
                P(L, x, y, MESAF[1])
    for (cx, cy) in ((262, 222), (198, 224)):                        # aureolas de vasos
        for a in range(0, 360, 30):
            P(L, round(cx + 3.2 * math.cos(math.radians(a))), round(cy + 2.0 * math.sin(math.radians(a))), MESAF[0])
    for q in ((283, 200), (284, 201), (285, 200), (286, 201), (287, 200), (288, 201), (284, 204), (285, 204), (286, 205)):
        P(L, *q, c("#5a7a94"))                                       # alguien escribió con birome
    linea(L, [(240, 198), (262, 200)], MESAF[0])
    rect(L, x0, y0, x1, y0, MESAF[3])
    rect(L, x0, y1 + 1, x1, y1 + 3, ACERO[2])                         # canto de aluminio
    rect(L, x0, y1 + 1, x1, y1 + 1, ACERO[4])
    rect(L, x0, y1 + 3, x1, y1 + 3, ACERO[0])
    for x in range(x0 + 8, x1, 22):
        P(L, x, y1 + 2, ACERO[0])
    rect(L, x0 + 40, y1 + 2, x0 + 47, y1 + 3, c("#96805e"))            # un pedazo de canto que falta
    rect(L, x0 + 2, y1 + 4, x1 - 2, y1 + 4, CA[0])
    L = contornear(L)
    T = capa()                                                      # tabla de picar
    rect(T, 212, 203, 246, 218, PALO[2])
    for y in range(203, 219):
        for x in range(212, 247):
            if hsh(x // 6, y, 71) % 5 == 0:
                P(T, x, y, PALO[3])
    rect(T, 212, 203, 246, 203, PALO[3])
    rect(T, 212, 219, 246, 220, PALO[1])
    rect(T, 206, 209, 211, 213, PALO[2])
    rect(T, 206, 214, 211, 214, PALO[1])
    P(T, 208, 211, MESAF[1])
    for (a, b, cc, d) in ((220, 207, 229, 208), (224, 212, 236, 213), (232, 206, 240, 206), (216, 215, 226, 215)):
        linea(T, [(a, b), (cc, d)], PALO[1])
    L.alpha_composite(contornear(T))
    T = capa()                                                      # cuchillo
    rect(T, 250, 212, 259, 213, ALU[3])
    rect(T, 251, 214, 258, 214, ALU[1])
    rect(T, 260, 212, 265, 213, NEGRO)
    P(T, 262, 212, ALU[2])
    L.alpha_composite(contornear(T))
    T = capa()                                                      # cáscaras en un diario
    rect(T, 184, 204, 202, 217, c("#dcd4bc"))
    for y in range(206, 217, 2):
        rect(T, 186, y, 200 - (y % 3) * 2, y, CEMENTO[1])
    rect(T, 186, 206, 191, 209, CEMENTO[0])
    L.alpha_composite(contornear(T))
    T = capa()
    for k, (x, y) in enumerate(((190, 211), (194, 209), (197, 213), (192, 214), (188, 208), (196, 211), (199, 209))):
        P(T, x, y, PAPA[1])
        P(T, x + 1, y, PAPA[2] if k % 2 else PAPA[3])
        P(T, x + 1, y + 1, PAPA[0] if k % 3 else PAPA[1])
        P(T, x + 2, y + 1, PAPA[1])
    L.alpha_composite(contornear(T))
    T = capa()                                                      # el salero: un frasquito con arroz
    rect(T, 288, 219, 292, 224, c("#e4e6d8"))
    rect(T, 288, 217, 292, 218, c("#a8434a"))
    rect(T, 292, 220, 292, 224, c("#b8c0b8"))
    L.alpha_composite(contornear(T))
    caja = L.getbbox()
    return L.crop(caja), (caja[0], caja[1]), 246


def capa_bolsa(R):
    """Bolsa de arpillera abierta, llena de papas. Base en (36, 180)."""
    bx, by = BOLSA_BASE
    L = capa()
    for y in range(by - 27, by + 1):
        t = (y - (by - 27)) / 27.0
        mw = 10.5 + 4.5 * math.sin(min(1.0, t * 1.25) * math.pi / 2) - (1.5 if t > 0.92 else 0)
        for x in range(bx - 18, bx + 19):
            u = (x + 0.5 - bx) / mw
            if abs(u) > 1:
                continue
            col = ARPI[2] if u < 0.25 else ARPI[1]
            if u < -0.55:
                col = ARPI[3]
            if u > 0.72:
                col = ARPI[0]
            if (x + y) % 2 == 0 and col in (ARPI[2], ARPI[3]):
                col = ARPI[1] if col == ARPI[2] else ARPI[2]            # la trama
            elif (x + y) % 2 == 0 and col == ARPI[1]:
                col = ARPI[0]
            if y in (by - 13, by - 12) and abs(u) < 0.97:
                col = c("#b8454e") if (x + y) % 2 else c("#cf6a64")     # la franja colorada
            if y in (by - 9,) and abs(u) < 0.97 and (x % 2):
                col = AZUL[1]
            P(L, x, y, col)
    # arrugas
    for (x, y, n) in ((bx - 7, by - 8, 6), (bx + 5, by - 20, 7), (bx - 2, by - 5, 4), (bx + 9, by - 9, 6)):
        for j in range(n):
            P(L, x + (j // 3), y + j, ARPI[0])
    # la boca arremangada
    for y in range(by - 31, by - 25):
        for x in range(bx - 13, bx + 14):
            d = ((x + 0.5 - bx) / 12.5) ** 2 + ((y + 0.5 - (by - 28)) / 3.2) ** 2
            if d <= 1:
                col = ARPI[3] if (x + y) % 2 else ARPI[2]
                if d < 0.62:
                    col = c("#5c4434")
                P(L, x, y, col)
    # papas asomando
    for k, (x, y) in enumerate(((bx - 7, by - 29), (bx - 1, by - 31), (bx + 5, by - 29), (bx - 4, by - 27),
                                (bx + 2, by - 27), (bx + 8, by - 27), (bx - 9, by - 26))):
        elipse(L, x + 0.5, y, 3.4, 2.6, PAPA[2] if k % 2 else PAPA[1])
        P(L, x - 1, y - 1, PAPA[3])
        P(L, x + 1, y, PAPA[0])
    L = contornear(L)
    # dos papas que se cayeron
    pp = papa()
    pegar(L, pp, bx + 16, by - 6)
    pegar(L, pp.transpose(Image.FLIP_LEFT_RIGHT), bx - 22, by - 3)
    caja = L.getbbox()
    return L.crop(caja), (caja[0], caja[1]), by


def capa_heladera(R):
    """Heladera vieja, de las redondeadas, con la radio arriba. Capa de 34x100 en (446, 70)."""
    L = capa(34, 100)
    E = tn("#a89c80", "#c8bc9c", "#dcd4b6", "#ebe5cc")
    x0, x1 = 2, 32
    # tapa de arriba
    for y in range(30, 42):
        for x in range(x0, x1 + 1):
            if y == 30 and (x < x0 + 2 or x > x1 - 2):
                continue
            P(L, x, y, E[3] if y < 40 else E[2])
    # frente
    for y in range(42, 98):
        for x in range(x0, x1 + 1):
            col = E[2]
            if x <= x0 + 1:
                col = E[3]
            if x >= x1 - 2:
                col = E[1]
            if x == x1:
                col = E[0]
            P(L, x, y, col)
    rect(L, x0, 42, x1, 42, E[1])
    rect(L, x0, 61, x1, 61, E[0])                                     # entre freezer y puerta
    rect(L, x0, 62, x1, 62, E[3])
    rect(L, x0, 93, x1, 97, c("#5a4a46"))                             # la rejilla de abajo
    for x in range(x0 + 2, x1 - 1, 3):
        rect(L, x, 94, x, 96, c("#3a2e2c"))
    # manijas cromadas
    rect(L, 5, 48, 6, 57, ALU[3])
    rect(L, 7, 48, 7, 57, ALU[0])
    rect(L, 5, 65, 6, 79, ALU[3])
    rect(L, 7, 65, 7, 79, ALU[0])
    # la marca
    rect(L, 20, 45, 29, 47, ROJO[1])
    rect(L, 21, 46, 28, 46, AMAR[2])
    # amarillenta y con óxido
    for q in ((3, 90), (4, 91), (5, 92), (29, 91), (30, 92), (31, 90), (30, 60), (12, 92), (31, 63)):
        P(L, *q, OXIDO[2])
    for q in ((3, 92), (31, 92), (4, 92), (3, 88), (3, 89), (30, 86), (31, 87), (31, 88), (8, 58), (8, 59), (8, 80),
              (8, 81), (8, 82), (16, 92), (17, 92), (24, 43), (25, 43), (3, 44), (30, 70), (30, 71)):
        P(L, *q, OXIDO[1])
    for y in range(72, 92, 2):
        P(L, 8, y + 10 if y < 80 else y, OXIDO[2])
    for y in range(64, 92):
        if hsh(3, y, 5) % 4 == 0:
            P(L, 28 + hsh(y, 1, 2) % 3, y, E[1])
    # imanes, estampita, dibujo, papelito
    rect(L, 11, 65, 15, 72, CAL[3])                                   # estampita
    rect(L, 11, 65, 15, 65, AMAR[1])
    rect(L, 12, 67, 14, 71, CELE[1])
    P(L, 13, 66, c("#e0a882"))
    P(L, 13, 68, CAL[3])
    rect(L, 18, 64, 27, 72, CAL[3])                                   # dibujo: un corazón
    for q in ((20, 66), (21, 66), (23, 66), (24, 66), (20, 67), (21, 67), (22, 67), (23, 67), (24, 67), (21, 68),
              (22, 68), (23, 68), (22, 69)):
        P(L, *q, ROJO[1])
    rect(L, 19, 71, 26, 71, VERDE[2])
    P(L, 22, 64, ROJO[1])                                             # imán
    rect(L, 10, 76, 16, 82, AMAR[2])                                  # papelito del turno de cocina
    rect(L, 11, 78, 14, 78, CEMENTO[0])
    rect(L, 11, 80, 15, 80, CEMENTO[0])
    P(L, 13, 76, AZUL[1])
    elipse(L, 22.5, 79, 2.6, 2.6, c("#e2843e"))                       # imán de naranja
    P(L, 22, 76, VERDE[1])
    P(L, 21, 78, c("#f4aa62"))
    rect(L, 19, 85, 21, 87, CELE[1])                                  # imán
    rect(L, 25, 84, 27, 86, VERDE[2])
    # imanes del freezer
    rect(L, 11, 50, 16, 56, CAL[3])
    rect(L, 12, 52, 15, 52, ROSA[1])
    rect(L, 12, 54, 14, 54, ROSA[1])
    P(L, 13, 50, AMAR[1])
    L = contornear(L)
    # esquinas redondeadas de arriba del frente
    # --- arriba: la radio, un cajón con cosas y un potus
    T = capa(34, 100)
    rect(T, 16, 13, 31, 30, PALO[2])                                  # cajón de verdulería
    rect(T, 16, 13, 31, 13, PALO[3])
    for y in (18, 24):
        rect(T, 16, y, 31, y, PALO[0])
    rect(T, 16, 13, 16, 30, PALO[3])
    rect(T, 31, 13, 31, 30, PALO[1])
    L.alpha_composite(contornear(T))
    T = capa(34, 100)                                               # botellas en el cajón
    rect(T, 19, 5, 22, 12, c("#5a8a54"))
    rect(T, 20, 2, 21, 4, c("#8aae58"))
    rect(T, 26, 7, 29, 12, c("#c98552"))
    rect(T, 27, 4, 28, 6, c("#e8b07a"))
    L.alpha_composite(contornear(T))
    T = capa(34, 100)                                               # la radio
    rect(T, 3, 20, 20, 31, MADERA[2])
    rect(T, 3, 20, 20, 20, MADERA[4])
    rect(T, 3, 31, 20, 31, MADERA[1])
    rect(T, 5, 22, 12, 29, c("#e8d07c"))
    for y in range(22, 30, 2):
        rect(T, 5, y, 12, y, PAJA[0])
    rect(T, 14, 22, 18, 24, CAL[3])
    P(T, 16, 23, ROJO[1])
    elipse(T, 15.5, 27.5, 1.5, 1.5, NEGRO)
    P(T, 18, 27, AMAR[1])
    L.alpha_composite(contornear(T))
    linea(L, [(18, 19), (9, 3)], ALU[1])                              # antena
    P(L, 9, 2, ALU[2])
    T = capa(34, 100)                                               # potus colgando
    rect(T, 27, 26, 32, 31, c("#cf6a4a"))
    rect(T, 27, 26, 32, 26, c("#e8935a"))
    for k, (x, y) in enumerate(((28, 24), (31, 23), (29, 22), (32, 25), (26, 25), (32, 33), (31, 36), (32, 39),
                                (30, 42), (32, 45), (31, 48), (32, 52), (30, 55))):
        P(T, x, y, VERDE[2] if k % 2 else VERDE[1])
        P(T, x + 1, y, VERDE[1])
        P(T, x, y + 1, VERDE[0] if k % 3 == 0 else VERDE[1])
    L.alpha_composite(contornear(T, c("#3a4428")))
    return L, HELADERA, 170


# ============================================================================= LA LUZ
def luz(img):
    """El sol del mediodía: blanco, duro. Quema la ventana, la pileta y un rectángulo del piso."""
    yy, xx = np.mgrid[0:H, 0:W]
    blanco = (255, 255, 244)
    d = np.maximum(np.maximum(186 - xx, xx - 254), np.maximum(22 - yy, yy - 71))
    m = (d > 0) & (d <= 5) & (yy < 111) & (yy > 6)
    img = mezclar(img, m, blanco, 0.42)
    m = (d > 5) & (d <= 11) & ((xx + yy) % 2 == 0) & (yy < 111) & (yy > 6)
    img = mezclar(img, m, blanco, 0.34)
    m = (d > 11) & (d <= 18) & ((xx + yy * 2) % 4 == 0) & (yy < 111) & (yy > 6)
    img = mezclar(img, m, blanco, 0.30)
    m = (xx >= 190) & (xx <= 250) & (yy >= 26) & (yy <= 66) & ((xx + yy) % 2 == 0)   # las rejas se comen de luz
    img = mezclar(img, m, blanco, 0.45)
    corr = (yy - 112) * 0.5
    m = (yy >= 112) & (yy <= 131) & (xx >= 192 + corr) & (xx <= 250 + corr)
    m &= ~((xx >= 219 + corr) & (xx <= 221 + corr))
    img = mezclar(img, m, blanco, 0.45)
    corr = (yy - 112) * 0.55
    fuerte = (yy >= 150) & (yy <= 192) & (xx >= 194 + corr) & (xx <= 254 + corr)
    rejas = (((xx - corr).astype(int) - 194) % 10 == 4) | (yy == 163) | (yy == 178)
    cruz = ((xx >= 222 + corr) & (xx <= 225 + corr))
    borde = (yy >= 149) & (yy <= 194) & (xx >= 192 + corr) & (xx <= 256 + corr) & ~fuerte
    img = mezclar(img, (yy >= 148) & ~fuerte & ~borde, (96, 74, 60), 0.09)        # el resto, en penumbra
    img = mezclar(img, fuerte & ~cruz & ~rejas, blanco, 0.72)
    img = mezclar(img, fuerte & ~cruz & rejas, blanco, 0.40)
    img = mezclar(img, (fuerte & cruz) | (borde & ((xx + yy) % 2 == 0)), blanco, 0.22)
    for (x, y) in ((232, 158), (251, 176), (266, 163), (243, 185), (274, 181), (226, 172), (212, 140), (236, 96),
                   (228, 104), (246, 88), (205, 84)):
        P(img, x, y, c("#fffff4"))                                    # polvo flotando en el rayo
    return img


def campana(img, R):
    """La campana de chapa galvanizada, engrasada, con el extractor que ya no anda."""
    L = capa()
    # el caño que sube al techo
    for y in range(6, 53):
        for x in range(360, 375):
            col = GALV[2] if x < 368 else GALV[1]
            if x in (361, 362):
                col = GALV[3]
            if x >= 373:
                col = GALV[0]
            if y % 15 == 3:
                col = GALV[0]
            elif y % 15 == 4:
                col = GALV[3]
            P(L, x, y, col)
    for y in range(52, 69):
        t = (y - 52) / 16.0
        xa, xb = round(306 - 16 * t), round(428 + 16 * t)
        for x in range(xa, xb + 1):
            u = (x - xa) / (xb - xa)
            col = GALV[2]
            if hsh(x // 4, 1, 7) % 5 == 0:
                col = GALV[3]
            if hsh(x // 3, 2, 8) % 7 == 0:
                col = GALV[1]
            if x - xa < 3:
                col = GALV[3]
            if xb - x < 4:
                col = GALV[0]
            if y == 52:
                col = GALV[3]
            P(L, x, y, col)
    rect(L, 290, 69, 444, 75, GALV[1])
    rect(L, 290, 69, 444, 69, GALV[3])
    rect(L, 290, 75, 444, 75, GALV[0])
    for x in range(294, 444, 12):                                    # remaches
        P(L, x, 72, GALV[3])
        P(L, x + 1, 72, GALV[0])
    # abolladuras
    for (cx, cy, rx, ry) in ((330, 60, 6, 3), (410, 62, 7, 3), (392, 56, 4, 2)):
        elipse(L, cx, cy, rx, ry, GALV[1])
        elipse(L, cx - 1, cy - 1, rx - 1.5, ry - 1, GALV[3])
        elipse(L, cx, cy, rx - 2.5, ry - 1.4, GALV[2])
    # la rejilla del extractor: le falta una varilla y cuelga otra
    elipse(L, 367.5, 61, 7.5, 6.5, GALV[0])
    elipse(L, 367.5, 61, 6, 5, c("#3a3432"))
    for x in (363, 365, 369, 371):
        rect(L, x, 57, x, 65, GALV[1])
    linea(L, [(367, 60), (369, 66)], GALV[2])
    P(L, 367, 61, c("#6e625a"))
    img.alpha_composite(contornear(L))
    # óxido y grasa
    n = ruido(W, H, 7, 91)
    yy, xx = np.mgrid[0:H, 0:W]
    zona = (yy >= 53) & (yy <= 75) & (xx >= 291) & (xx <= 443) & (np.abs(xx - 367) < 62 + (yy - 52))
    out = mezclar(img, zona & (n > 0.62), (150, 110, 50), 0.34)       # grasa vieja, amarilla
    out = mezclar(out, zona & (n < 0.2), (140, 74, 44), 0.45)         # óxido
    img.paste(out)
    for k in range(22):                                              # chorreaduras de grasa del borde
        x = 292 + hsh(k, 1, 33) % 150
        largo = 1 + hsh(k, 2, 34) % 4
        for j in range(largo):
            P(img, x, 74 + j - (1 if largo < 3 else 0), c("#8a6a2e") if j < largo - 1 else c("#b08a3a"))
    for q in ((361, 30), (362, 31), (372, 44), (371, 45), (364, 14), (373, 22)):
        P(img, *q, OXIDO[1])


def acero(L, x0, y0, x1, y1, sem=0):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            col = ACERO[2]
            if hsh(x // 6, y, 61 + sem) % 5 == 0:
                col = ACERO[3]
            if hsh(x // 9, y, 62 + sem) % 7 == 0:
                col = ACERO[1]
            P(L, x, y, col)


def capa_ventilador(R):
    """Ventilador de pie viejo, con dos cintitas atadas a la rejilla: anda, pero no alcanza."""
    w, h = 42, 66
    L = capa(w, h)
    cx, cy = 25, 16
    elipse(L, cx, 60.5, 11, 3.6, c("#4e4a46"))                        # la base
    elipse(L, cx - 1, 59.8, 8, 2.2, c("#6e6a64"))
    rect(L, cx - 1, 30, cx, 58, ALU[1])                               # el caño
    rect(L, cx - 1, 30, cx - 1, 58, ALU[3])
    rect(L, cx - 2, 43, cx + 1, 45, c("#4e4a46"))
    for q in ((cx, 50), (cx, 51), (cx - 1, 36)):
        P(L, *q, OXIDO[1])
    rect(L, cx - 3, 26, cx + 2, 31, c("#7a9aa4"))                     # el motor
    rect(L, cx - 3, 26, cx - 3, 31, c("#9cbcc4"))
    # la rejilla y las paletas, que giran
    for y in range(h):
        for x in range(w):
            d = math.hypot(x + 0.5 - cx, (y + 0.5 - cy))
            if d <= 14.5:
                a = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
                col = c("#c8ccba") if (int((a + math.pi) / (math.pi / 3)) + int(d) // 4) % 2 else c("#aeb4a2")
                if (x + y) % 2 and d > 4:
                    col = c("#bcc0ae")
                if d > 13:
                    col = c("#6e7672")
                elif abs(d - 8) < 0.6:
                    col = c("#8f9892")
                elif int((a + math.pi) / (math.pi / 8) + 0.5) != int((a + math.pi) / (math.pi / 8) + 0.1) and d > 3.5:
                    col = c("#8f9892")
                if d <= 3.5:
                    col = c("#7a9aa4") if d > 1.6 else c("#c4d8dc")
                L.putpixel((x, y), col)
    for q in ((cx - 12, cy + 5), (cx + 11, cy - 6), (cx + 3, cy + 13), (cx - 8, cy - 11)):
        P(L, *q, OXIDO[1])
    L = contornear(L)
    T = capa(w, h)                                                  # las cintitas, volando
    for k, (y0, col, col2) in enumerate(((cy - 3, c("#cf4a4a"), c("#ee7d6e")), (cy + 5, c("#d8b848"), c("#f0dc8c")))):
        for i in range(10):
            x = cx - 14 - i
            y = y0 + round(1.6 * math.sin(i * 0.9 + k * 2))
            P(T, x, y, col if i % 3 else col2)
            P(T, x, y + 1, col)
    L.alpha_composite(contornear(T))
    for x in range(cx + 6, w):                                       # el cable
        P(L, x, 62 if x % 7 else 63, NEGRO)
    return L, (462 - cx, 262 - 61), 262


def calor(img):
    """El aire que tiembla arriba de la cocina y la plancha, y el vaho bajo la campana."""
    a = np.array(img)
    for y in range(80, 111):
        off = (0, 1, 1, 0, -1, -1)[y % 6]
        if off:
            for (xa, xb) in ((292, 350), (366, 442)):
                a[y, xa:xb] = np.roll(a[y, xa:xb], off, axis=0)
    img = Image.fromarray(a, "RGBA")
    n = ruido(W, H, 9, 123)
    yy, xx = np.mgrid[0:H, 0:W]
    m = (yy >= 76) & (yy <= 108) & (xx >= 292) & (xx <= 442) & ~((xx > 350) & (xx < 366))
    img = mezclar(img, m & (n > 0.5) & ((xx + yy) % 2 == 0), (255, 252, 236), 0.34)
    img = mezclar(img, m & (n > 0.66), (255, 252, 236), 0.16)
    return img


# ============================================================================= ARMADO
def fondo():
    R = random.Random(2020)
    img = Image.new("RGBA", (W, H), PINT[2])
    pared(img, R)
    img = tizne(img)
    img = calor(img)
    piso(img, R)
    ventana(img, R)
    campana(img, R)
    guirnalda(img, R)
    cosas_de_pared(img, R)
    estanteria(img, R)
    mesada(img, R)
    cocina_gas(img, R)
    garrafa(img)
    banco_plancha(img, R)
    img = sombras_de_contacto(img)
    img = luz(img)
    mesa_larga(img, R)
    rincones(img, R)
    capas = {"cocina_mesa": capa_mesa(R), "cocina_bolsa": capa_bolsa(R), "cocina_heladera": capa_heladera(R),
             "cocina_ventilador": capa_ventilador(R)}
    return img, capas


def componer(base, capas, extras=()):
    cosas = [(orden, im, pos) for (im, pos, orden) in capas.values()]
    cosas += [(yb, im, (x - im.width // 2, yb - im.height + 1)) for (im, x, yb) in extras]
    out = base.copy()
    for _, im, pos in sorted(cosas, key=lambda q: q[0]):
        pegar(out, im, pos[0], pos[1])
    return out


def cuadro(ruta, i=0, w=24):
    im = Image.open(ruta).convert("RGBA")
    return im.crop((i * w, 0, i * w + w, im.height))


def centrado(img, spr, cx, cy):
    pegar(img, spr, cx - spr.width // 2, cy - spr.height // 2)


def preview(base, capas, com):
    pers = RAIZ / "personajes"
    rena = cuadro(pers / "rena_chaco" / "rena_chaco_quieta_abajo.png")
    oco = cuadro(pers / "oco_chaco" / "oco_chaco_quieto_abajo.png")
    santi = cuadro(pers / "gente" / "persona_13" / "persona_13_quieta_abajo.png")
    base = base.copy()
    # la comida, como la pondría el juego (lo de la mesada va sobre el fondo; lo de la mesa, sobre la capa)
    centrado(base, com["bife_a_medias"], *BIFES[0])
    centrado(base, com["bife_cocido"], *BIFES[1])
    pegar(base, com["aceite_papas"].crop((0, 0, 30, 22)), *OLLA)
    centrado(base, com["plato_lleno"], 128, 121)
    centrado(base, com["plato"], 150, 120)
    v = com["vapor"]
    pegar(base, v.crop((12, 0, 24, 16)), 302, 91)
    pegar(base, v.crop((24, 0, 36, 16)), 379, 103)
    pegar(base, v.crop((0, 0, 12, 16)), 414, 105)
    extras = [(rena, 110, 172), (oco, 240, 190), (santi, 352, 168)]
    out = componer(base, capas, extras)
    centrado(out, com["bol_lleno"], *BOL)
    centrado(out, com["papitas_crudas"], 229, 210)
    centrado(out, com["papas_bolsa_mano"], 110, 150)
    return out


def hoja_comida(com):
    hs = Image.new("RGBA", (200, 90), c("#4a3e3c"))
    rect(hs, 0, 30, 199, 89, c("#f6e8c4"))
    x, y = 3, 3
    for n in com:
        im = com[n]
        if x + im.width > 197:
            x, y = 3, y + 28
        hs.alpha_composite(im, (x, y))
        x += im.width + 4
    return hs.resize((hs.width * 6, hs.height * 6), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    (SALIDA / "comida").mkdir(exist_ok=True)
    com = comida()
    for n, im in com.items():
        im.save(SALIDA / "comida" / f"{n}.png")
    base, capas = fondo()
    base.save(SALIDA / "cocina.png")
    entrada = {"capas": {}}
    for n, (im, esquina, orden) in capas.items():
        im.save(SALIDA / "capas" / f"{n}.png")
        entrada["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
    entrada["limites"] = LIMITES
    entrada["puntos"] = {
        "olla_esquina": list(OLLA),                    # donde se pega aceite.png / aceite_papas.png (cuadros de 30x22)
        "olla_centro": [OLLA[0] + 15, OLLA[1] + 8],    # centro de la boca (para el vapor y para tirar las papas)
        "bifes": [list(q) for q in BIFES],             # centros sobre la plancha
        "bol": list(BOL),                              # centro del bol sobre la mesa
        "tabla": [229, 210],                           # centro de la tabla de picar
        "platos_pila": [93, 108],                      # centro del plato de arriba de la pila
        "platos_armado": [[128, 122], [150, 121]],     # lugares libres de la mesada para armar platos
        "pileta": [220, 122],
        "bolsa": list(BOLSA_BASE),
    }
    entrada["mesa"] = {"tablero": list(MESA), "pie_y": 246}
    ruta = SALIDA / "posiciones.json"
    pos = json.loads(ruta.read_text()) if ruta.exists() else {}
    pos["cocina"] = entrada                            # sólo la clave "cocina": las calles quedan como están
    ruta.write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    pv = preview(base, capas, com)
    pv.resize((W * 3, H * 3), Image.NEAREST).save(SALIDA / "preview_cocina.png")
    hoja_comida(com).save(SALIDA / "preview_comida_x6.png")
    for n, im in com.items():
        print(f"  comida/{n}.png  {im.width}x{im.height}")
    for n, (im, esquina, orden) in capas.items():
        print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
