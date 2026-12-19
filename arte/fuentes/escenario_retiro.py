#!/usr/bin/env python3
"""Los escenarios del retiro (galería, parque, arboleda y la noche), 480x270.

Regenera todo con:  python3 arte/fuentes/escenario_retiro.py

Respeta las posiciones de scripts/zonas/retiro/*.gd (galeria, parque, arboleda,
noche; sigilo.gd es la base de las tres primeras). El estilo es el del cuarto
y Cuenca: usa las herramientas de arte/fuentes/escenario_cuenca.py.

Cómo se reparte cada sala:
  <sala>_fondo.png        lo que nunca tapa a nadie: pasto, senderos, hojas secas,
                          la casa, el cerco, el estanque y las SOMBRAS de lo alto.
  capas/<sala>_*.png      lo que puede tapar a un personaje (árboles, arbustos,
                          pasto alto, el banco). Cada una recortada; su esquina y
                          la Y para ordenar están en capas/posiciones.json.
  ramita_entera/rota.png, pato.png (2 cuadros), estrella_*.png, patadita_*.png
                          lo que cambia en el juego.
  preview_retiro.png      las cuatro salas armadas, a 1x, con Rena y Duna.

Las personas (los que duermen, Tincho, etc.) no se dibujan: van a ser sprites.
"""
import json
import math
import random
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenario_cuenca as cu  # noqa: E402  (manchones, sellos de flores, ruido: las herramientas de Cuenca)

RAIZ = Path(__file__).resolve().parent.parent
ANCHO, ALTO = 480, 270


# --- Herramientas básicas (las mismas del cuarto, copiadas para no depender de ese script) ---
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


TINTA, OSC = h("#4a2f2a"), h("#2e1f1f")
M1, M2, M3, M4 = h("#6b3e2e"), h("#9c5b3a"), h("#c98552"), h("#e8b07a")
A0, A1, A2, A3 = h("#d49a2e"), h("#f2c14e"), h("#f7d97e"), h("#fff1c1")
C1, C2, C3 = h("#fff8e8"), h("#f3e6cf"), h("#d8bd9c")
R1, R2, R3 = h("#a8434a"), h("#e07a7a"), h("#f4b6b0")
V1, V2, V3 = h("#3f6b4a"), h("#6f9a5a"), h("#a8c483")
NAR = h("#e8913a")
BARRO, BARRO2 = h("#c9773e"), h("#a85a30")
VACIO = (0, 0, 0, 0)


def capa(w=ANCHO, alto=ALTO):
    return Image.new("RGBA", (w, alto), VACIO)


def R(d, x0, y0, x1, y1, c):
    """Rectángulo relleno, coordenadas inclusivas."""
    d.rectangle([x0, y0, x1, y1], fill=c)


def P(d, puntos, c):
    for x, y in puntos:
        d.point((x, y), fill=c)


def contornear(img, color=TINTA):
    """1 px de contorno por fuera de la silueta."""
    return cu.contornear(img, color)


def mezclar(c, hacia, k):
    return tuple(round(c[i] + (hacia[i] - c[i]) * k) for i in range(3)) + (c[3],)


def tenir(img, poligono, hacia, k):
    """Tiñe con un tono plano los píxeles dentro del polígono."""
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
    cu.pegar(dest, src, xy[0], xy[1])


def recortar(img):
    caja = img.getbbox()
    return img.crop(caja), (caja[0], caja[1])

SALIDA = RAIZ / "escenarios" / "retiro"

# --- Paleta de afuera (cálida, hora dorada) -------------------------------------
PASTO, PASTO_L, PASTO_O = h("#b0c96c"), h("#c1d67c"), h("#8aad5a")
PASTO_SECO = h("#c6c272")                    # debajo de las hojas secas
ARENA, ARENA_L, ARENA_O = h("#e6cda0"), h("#f3e6cf"), h("#c9a57c")
AGUA, AGUA_L, AGUA_O = h("#8cc4bc"), h("#c4e6d4"), h("#6aa59f")
SOMBRA_PASTO = h("#3a5548")                  # sombra sobre el pasto (verde tibio)
HOJAS_SECAS = [NAR, M3, A1, M2, h("#b5583a"), A0]
COPA_VERDE = (V1, V2, V3)
COPA_DORADA = (h("#b9772e"), A1, A2)         # algún árbol amarillo (a Rena le encanta)
MURO, MURO_S = h("#fbeecb"), h("#f0dcae")    # la pared de la casa
# la noche: azules violáceos de la guía, nunca gris ni negro
N0, N1, N2, N3 = h("#262b4d"), h("#2f3557"), h("#3b406a"), h("#4b4e7a")
N_LUZ = h("#8a87b8")
N_PASTO, N_PASTO_L, N_PASTO_O = h("#2f4a55"), h("#44665f"), h("#273c4c")
N_TINTA = h("#231d38")                       # contorno de noche (violeta muy oscuro)


def rect(x, y, w, alto):
    """Rect2 de Godot -> (x0, y0, x1, y1) inclusivo."""
    return (int(x), int(y), int(x + w - 1), int(y + alto - 1))


# --- Geometría sacada de los .gd -------------------------------------------------
LIMITES = rect(20, 104, 440, 152)
SALAS = {
    "galeria": {
        "piedritas": [rect(20, 108, 440, 10)],
        "hojas": [rect(186, 130, 74, 60), rect(300, 226, 50, 26)],
        "ramitas": [(124, 206), (276, 192)],
        "pasto_alto": [rect(332, 168, 74, 40)],
        "arbustos": [rect(384, 124, 30, 20)],
        "arboles": [((110, 246), 12, "dorada")],
    },
    "parque": {
        "piedritas": [rect(20, 176, 96, 8)],
        "hojas": [rect(150, 196, 40, 28), rect(326, 110, 52, 22), rect(390, 224, 34, 30), rect(330, 198, 26, 20)],
        "ramitas": [(140, 146), (262, 244), (384, 152)],
        "pasto_alto": [rect(36, 226, 92, 28), rect(196, 104, 50, 20), rect(228, 228, 50, 26)],
        "arbustos": [rect(116, 166, 28, 18), rect(266, 104, 28, 14), rect(358, 166, 24, 30), rect(426, 196, 28, 24)],
        "arboles": [((250, 182), 18, "verde"), ((70, 120), 12, "dorada")],
    },
    "arboleda": {
        "piedritas": [],
        "hojas": [rect(280, 150, 40, 30), rect(150, 196, 40, 26), rect(330, 176, 34, 30)],
        "ramitas": [(164, 156), (216, 158), (306, 238)],
        "pasto_alto": [rect(256, 196, 44, 30)],
        "arbustos": [rect(418, 172, 22, 48), rect(250, 150, 22, 14)],
        "arboles": [((96, 132), 14, "verde"), ((300, 122), 14, "dorada"), ((136, 236), 12, "verde"),
                    ((372, 214), 12, "dorada")],
    },
}
PATOS = (190, 132)                           # arboleda.gd: el estanque es una elipse en PATOS + (0, 4)
ESTANQUE = (190, 136, 42, 16)                # cx, cy, rx, ry
# noche.gd
HORIZONTE = 226
BANCO = (207, 229, 263, 250)                 # el banco de espaldas (la gente va en x=228 y x=250)
CASA_NOCHE = (380, 196, 469, 229)
ESTRELLAS = [(52, 66), (70, 80), (104, 78), (120, 62), (128, 50), (100, 108), (72, 108),
             (240, 24), (240, 52), (240, 100), (218, 52), (262, 52),
             (372, 54), (372, 96), (420, 104), (408, 84),
             (240, 196), (212, 166), (222, 146), (240, 156), (258, 146), (268, 166)]


# --- Herramientas -----------------------------------------------------------------
def disco(tam, cx, cy, r, ry=None):
    m = Image.new("L", tam, 0)
    ry = r if ry is None else ry
    ImageDraw.Draw(m).ellipse([cx - r, cy - ry, cx + r, cy + ry], fill=255)
    return m


def pintar(img, mascara, color):
    img.paste(color, (0, 0), mascara)


def menos(a, b):
    return ImageChops.subtract(a, b)


def mancha(img, r, color, rng, redondeo=3, solo_sobre=None):
    """Rectángulo de bordes irregulares (para senderos, hojas, tierra)."""
    x0, y0, x1, y1 = r
    px = img.load()
    izq, der = 0, 0
    for y in range(y0, y1 + 1):
        borde = max(0, redondeo - (y - y0), redondeo - (y1 - y))
        izq = min(2, max(0, izq + rng.choice((-1, 0, 0, 1))))
        der = min(2, max(0, der + rng.choice((-1, 0, 0, 1))))
        for x in range(x0 + borde + izq, x1 - borde - der + 1):
            if 0 <= x < img.size[0] and 0 <= y < img.size[1]:
                if solo_sobre is None or px[x, y] == solo_sobre:
                    px[x, y] = color


def sombra_elipse(img, cx, cy, rx, ry, k=0.3, hacia=SOMBRA_PASTO):
    pts = [(round(cx + rx * math.cos(a / 16 * math.pi)), round(cy + ry * math.sin(a / 16 * math.pi)))
           for a in range(32)]
    tenir(img, pts, hacia, k)


# --- El pasto y lo que hay tirado ---------------------------------------------------


def pintar_piedritas(img, r, rng):
    """Un sendero de piedritas: arena clara con canto rodado."""
    x0, y0, x1, y1 = r
    mancha(img, (x0 - 1, y0 - 1, x1 + 1, y1 + 1), ARENA_O, rng, 2)
    mancha(img, (x0, y0 - 1, x1, y1), ARENA, rng, 2)
    d = ImageDraw.Draw(img)
    for _ in range((x1 - x0) * (y1 - y0) // 16):
        x, y = rng.randrange(x0 + 2, x1 - 2), rng.randrange(y0, y1)
        if img.getpixel((x, y)) != ARENA:
            continue
        t = rng.randrange(7)
        if t < 2:
            P(d, [(x, y)], ARENA_O)
        elif t < 4:
            P(d, [(x, y), (x + 1, y)], ARENA_L)
        else:                                              # una piedra más grande
            P(d, [(x, y), (x + 1, y)], C1)
            P(d, [(x, y + 1), (x + 1, y + 1)], ARENA_O)
    # el pasto se mete un poco en el borde
    for _ in range((x1 - x0) // 5):
        x = rng.randrange(x0, x1)
        y = rng.choice((y0 - 1, y1 + 1))
        P(d, [(x, y), (x + 1, y - 1), (x + 2, y)], PASTO_O)


def pintar_hojas(img, r, rng):
    """Hojas secas: crujen. Una mancha de pasto seco, sembrada de hojitas."""
    x0, y0, x1, y1 = r
    mancha(img, r, PASTO_SECO, rng, 6)
    d = ImageDraw.Draw(img)
    formas = [[(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (1, 0), (1, 1), (2, 1)], [(0, 1), (1, 0), (1, 1), (2, 0)],
              [(0, 0), (1, 0)], [(0, 0), (0, 1), (1, 1)]]
    n = (x1 - x0) * (y1 - y0) // 11
    for k in range(n):
        x, y = rng.randrange(x0 + 1, x1 - 2), rng.randrange(y0 + 1, y1 - 1)
        c = HOJAS_SECAS[rng.randrange(len(HOJAS_SECAS))]
        f = formas[rng.randrange(len(formas))]
        P(d, [(x + a, y + b) for a, b in f], c)
        if len(f) > 2 and k % 2 == 0:                      # el nervio / la sombrita
            P(d, [(x + f[-1][0], y + f[-1][1])], mezclar(c, M1, 0.45))
    for _ in range(n // 6):                                # algunas se vuelan afuera
        x, y = rng.randrange(x0 - 5, x1 + 5), rng.randrange(y0 - 4, y1 + 4)
        if 0 <= x < ANCHO - 1 and 0 <= y < ALTO:
            P(d, [(x, y), (x + 1, y)], HOJAS_SECAS[rng.randrange(4)])


def sprite_ramita(rota):
    img = capa(13, 7)
    d = ImageDraw.Draw(img)
    if not rota:
        P(d, [(1, 4), (2, 4), (3, 4), (4, 3), (5, 3), (6, 3), (7, 3), (8, 2), (9, 2), (10, 2), (11, 2)], M2)
        P(d, [(7, 2), (8, 1), (9, 1)], M2)
        P(d, [(4, 4), (5, 4)], M1)
        P(d, [(2, 3), (10, 1)], M3)
    else:
        P(d, [(1, 4), (2, 4), (3, 4), (4, 3), (5, 4)], M2)
        P(d, [(8, 3), (9, 2), (10, 2), (11, 1), (8, 1), (9, 1)], M2)
        P(d, [(5, 3), (7, 3)], M4)                         # la madera clara de la rotura
        P(d, [(3, 5)], M1)
    return contornear(img)


# --- Árboles, arbustos, pasto alto (capas) ---------------------------------------


def tranquera(img, x, y_arriba, y_abajo):
    """Los dos postes de la tranquera (abierta) y la tierra pisada del paso."""
    for y in (y_arriba, y_abajo):
        c = capa()
        d = ImageDraw.Draw(c)
        R(d, x, y - 16, x + 5, y, M3)
        R(d, x + 4, y - 16, x + 5, y, M2)
        R(d, x - 1, y - 18, x + 6, y - 16, M4)
        P(d, [(x + 2, y - 10), (x + 2, y - 5)], M2)
        pegar(img, contornear(c))
        sombra_elipse(img, x + 8, y + 1, 6, 2)


# --- Fondos de arriba: el monte, el cerco, la casa -----------------------------------


def columna(img, cx, y0=20, y1=97):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, cx - 4, y0, cx + 3, y1, C1)
    R(d, cx + 1, y0, cx + 3, y1, C3)
    R(d, cx - 4, y0, cx - 4, y1, h("#ffffff"))
    R(d, cx - 6, y0, cx + 5, y0 + 2, C2)                    # capitel
    R(d, cx - 5, y0 + 3, cx + 4, y0 + 4, C3)
    R(d, cx - 5, y1 - 5, cx + 4, y1 - 4, C2)                # base
    R(d, cx - 6, y1 - 3, cx + 5, y1, C2)
    R(d, cx + 2, y1 - 3, cx + 5, y1, C3)
    pegar(img, contornear(c))


def sprite_pato():
    """Hoja de 2 cuadros de 12x10: nadando y ¡CUAC! (pico abierto, se estira)."""
    hoja = capa(24, 10)
    for k in range(2):
        c = capa(12, 10)
        d = ImageDraw.Draw(c)
        sube = k
        R(d, 2, 5, 8, 7, C1)                               # cuerpo
        R(d, 3, 4, 7, 4, C1)
        R(d, 3, 7, 8, 7, C2)
        P(d, [(1, 5), (1, 4)], C1)                         # colita
        R(d, 7, 2 - sube, 9, 4, C1)                        # cuello y cabeza
        P(d, [(8, 2 - sube)], OSC)                         # ojo
        if k == 0:
            P(d, [(10, 3)], NAR)
        else:
            P(d, [(10, 1), (10, 3)], NAR)
            P(d, [(10, 2)], R1)
        P(d, [(4, 5), (5, 5)], C2)                         # ala
        c = contornear(c)
        d = ImageDraw.Draw(c)
        R(d, 2, 9, 9, 9, AGUA_L)                           # la ondita del agua
        hoja.paste(c, (k * 12, 0))
    return hoja


# --- Las tres salas de día ----------------------------------------------------------


# --- La noche -------------------------------------------------------------------------


def capa_banco():
    """El banco visto de atrás: va POR DELANTE de Oco y Rena sentados (les tapa de la cintura para abajo)."""
    x0, y0, x1, y1 = BANCO
    madera, madera_l, madera_o = h("#6e4a56"), h("#8f6670"), h("#4a3550")
    c = capa()
    d = ImageDraw.Draw(c)
    for x in (x0 + 3, x1 - 5):                              # patas y parantes
        R(d, x, y0, x + 2, y1, madera_o)
        R(d, x, y0, x, y1, madera)
    for y in (y0 + 1, y0 + 6):                              # dos tablas de respaldo
        R(d, x0, y, x1, y + 3, madera)
        R(d, x0, y, x1, y, madera_l)
        R(d, x0, y + 3, x1, y + 3, madera_o)
    R(d, x0 - 1, y0 + 12, x1 + 1, y0 + 14, madera)          # el canto del asiento
    R(d, x0 - 1, y0 + 12, x1 + 1, y0 + 12, madera_l)
    R(d, x0 + 30, y0 + 1, x0 + 30, y0 + 9, madera_o)        # juntas
    return contornear(c, N_TINTA)


def sprite_estrella(tipo):
    """Estrellas del juego, 11x11 con el centro en (5, 5): normal, elegida y completa."""
    c = capa(11, 11)
    d = ImageDraw.Draw(c)
    if tipo == "normal":
        R(d, 4, 4, 6, 6, C1)
        P(d, [(5, 3), (5, 7), (3, 5), (7, 5)], A3)
    elif tipo == "chica":                                   # para el titileo: alternar con la normal
        P(d, [(5, 4), (5, 6), (4, 5), (6, 5)], A3)
        P(d, [(5, 5)], C1)
    elif tipo == "elegida":
        R(d, 4, 4, 6, 6, C1)
        P(d, [(5, 2), (5, 3), (5, 7), (5, 8), (2, 5), (3, 5), (7, 5), (8, 5)], A2)
        P(d, [(5, 0), (5, 10), (0, 5), (10, 5), (2, 2), (8, 2), (2, 8), (8, 8)], A1)
    else:                                                   # completa: dorada
        R(d, 4, 4, 6, 6, A3)
        P(d, [(5, 5)], C1)
        P(d, [(5, 2), (5, 3), (5, 7), (5, 8), (2, 5), (3, 5), (7, 5), (8, 5)], A1)
        P(d, [(3, 3), (7, 3), (3, 7), (7, 7)], A0)
    return c


def sprites_patadita():
    """La barrita de fuerza (200x14: suave / justa / fuerte, como SUAVE=0.36 y FUERTE=0.74) y la aguja."""
    barra = capa(202, 16)
    d = ImageDraw.Draw(barra)
    R(d, 1, 1, 200, 14, TINTA)
    zonas = ((1, 72, h("#c9c6e0"), h("#8a87b8")), (73, 148, V3, V2), (149, 200, R3, R2))
    for x0, x1, claro, oscuro in zonas:
        R(d, x0, 1, x1, 14, claro)
        R(d, x0, 11, x1, 14, oscuro)
        R(d, x0, 1, x1, 2, mezclar(claro, C1, 0.6))
    for x in (72, 148):
        R(d, x, 1, x, 14, TINTA)
    barra = contornear(barra)
    aguja = capa(7, 22)
    d = ImageDraw.Draw(aguja)
    R(d, 2, 4, 4, 20, A1)
    R(d, 4, 4, 4, 20, A0)
    R(d, 1, 1, 5, 3, A1)                                    # la cabecita
    P(d, [(2, 1)], A3)
    return barra, contornear(aguja)


# --- Armado, archivos y preview ---------------------------------------------------------
def personaje(carpeta, archivo, ancho=24):
    img = Image.open(RAIZ / "personajes" / carpeta / archivo).convert("RGBA")
    return img.crop((0, 0, ancho, img.size[1]))


def poner(escena, sprite, pies):
    """Pega un sprite con el origen abajo al centro en `pies`."""
    pegar(escena, sprite, (pies[0] - sprite.size[0] // 2, pies[1] - sprite.size[1] + 1))


def armar_escena(fondo, capas, cosas):
    """Fondo + capas + sprites, todo ordenado por Y. `cosas` = [(sprite, pies)]."""
    escena = fondo.copy()
    items = [(c["y_orden"], 1, c["img"], c["esquina"]) for c in capas]
    items += [(pies[1], 0, s, (pies[0] - s.size[0] // 2, pies[1] - s.size[1] + 1)) for s, pies in cosas]
    for _, _, img, esq in sorted(items, key=lambda t: (t[0], t[1])):
        x, y = esq
        rec = img
        if x < 0 or y < 0:                                  # alpha_composite no acepta esquinas negativas
            rec = img.crop((max(0, -x), max(0, -y), img.size[0], img.size[1]))
            x, y = max(0, x), max(0, y)
        escena.alpha_composite(rec, (x, y))
    return escena


# ======================================================================================
# v2 (19/12): cada sala con su tema y su paleta, con las herramientas de Cuenca
# (manchones de hojas, sellos de flores, ruido para el pasto). Las CAJAS de las capas
# quedan fijas (misma esquina y tamaño que la v1) para no romper lo ya integrado.
# ======================================================================================
W, H = ANCHO, ALTO
t4 = cu.tn
CAJAS = {
 "galeria": {
  "galeria_pasto_alto_1": {
   "esquina": [
    331,
    153
   ],
   "tam": [
    76,
    56
   ],
   "y_orden": 208
  },
  "galeria_arbusto_1": {
   "esquina": [
    383,
    118
   ],
   "tam": [
    33,
    30
   ],
   "y_orden": 144
  },
  "galeria_arbol_1": {
   "esquina": [
    80,
    187
   ],
   "tam": [
    60,
    64
   ],
   "y_orden": 246
  }
 },
 "parque": {
  "parque_pasto_alto_1": {
   "esquina": [
    35,
    211
   ],
   "tam": [
    94,
    44
   ],
   "y_orden": 254
  },
  "parque_pasto_alto_2": {
   "esquina": [
    195,
    90
   ],
   "tam": [
    52,
    37
   ],
   "y_orden": 124
  },
  "parque_pasto_alto_3": {
   "esquina": [
    227,
    213
   ],
   "tam": [
    52,
    44
   ],
   "y_orden": 254
  },
  "parque_arbusto_1": {
   "esquina": [
    114,
    159
   ],
   "tam": [
    32,
    30
   ],
   "y_orden": 184
  },
  "parque_arbusto_2": {
   "esquina": [
    265,
    98
   ],
   "tam": [
    31,
    23
   ],
   "y_orden": 118
  },
  "parque_arbusto_3": {
   "esquina": [
    356,
    160
   ],
   "tam": [
    28,
    39
   ],
   "y_orden": 196
  },
  "parque_arbusto_4": {
   "esquina": [
    425,
    191
   ],
   "tam": [
    31,
    33
   ],
   "y_orden": 220
  },
  "parque_arbol_1": {
   "esquina": [
    208,
    102
   ],
   "tam": [
    84,
    85
   ],
   "y_orden": 182
  },
  "parque_arbol_2": {
   "esquina": [
    40,
    61
   ],
   "tam": [
    60,
    64
   ],
   "y_orden": 120
  }
 },
 "arboleda": {
  "arboleda_pasto_alto_1": {
   "esquina": [
    255,
    182
   ],
   "tam": [
    46,
    49
   ],
   "y_orden": 226
  },
  "arboleda_arbusto_1": {
   "esquina": [
    416,
    165
   ],
   "tam": [
    27,
    59
   ],
   "y_orden": 220
  },
  "arboleda_arbusto_2": {
   "esquina": [
    248,
    144
   ],
   "tam": [
    27,
    24
   ],
   "y_orden": 164
  },
  "arboleda_arbol_1": {
   "esquina": [
    62,
    67
   ],
   "tam": [
    68,
    70
   ],
   "y_orden": 132
  },
  "arboleda_arbol_2": {
   "esquina": [
    266,
    57
   ],
   "tam": [
    68,
    70
   ],
   "y_orden": 122
  },
  "arboleda_arbol_3": {
   "esquina": [
    106,
    177
   ],
   "tam": [
    60,
    64
   ],
   "y_orden": 236
  },
  "arboleda_arbol_4": {
   "esquina": [
    342,
    155
   ],
   "tam": [
    60,
    64
   ],
   "y_orden": 214
  }
 },
 "noche": {
  "noche_banco": {
   "esquina": [
    205,
    228
   ],
   "tam": [
    61,
    24
   ],
   "y_orden": 250
  }
 }
}

PAL_JARDIN = t4("#8ebe60", "#9cca66", "#abd570", "#c6e28a")      # galería: césped cuidado, cortado en franjas
PAL_PASTIZAL = t4("#aebb5c", "#bfca68", "#cfd876", "#e6e898")    # parque: pastizal dorado de campo
PAL_BOSQUE = t4("#659a62", "#74a868", "#86b66e", "#aed280")      # arboleda: verde hondo, de sombra
ROBLE = t4("#3b6a3c", "#5c8f4a", "#8db65c", "#c4d986")
SAUCE = t4("#5d8f52", "#83b060", "#aed07a", "#d8eaa0")
COBRE = t4("#a8502c", "#d97a34", "#f0a54e", "#f9d27e")
EUCA = t4("#4f7f66", "#72a07c", "#9cc096", "#cfe2b8")
BOSQUE_M = t4("#34604a", "#4a7c52", "#679a5c", "#8fb86c")
TRONCO_CLARO = t4("#8a7a6a", "#c9b8a0", "#efe4cf", "#fff8e8")
TIPOS = {"galeria": ["aromo"], "parque": ["roble", "ceibo"], "arboleda": ["sauce", "cobre", "bosque", "eucalipto"]}
ARBUSTOS = {"galeria": [(cu.VERDE, "hortensia")],
            "parque": [(cu.OLIVA, "retama"), (cu.VERDE, "rosa"), (cu.OLIVA, "retama"), (cu.VERDE_J, "jazmin")],
            "arboleda": [(cu.VERDE_J, "mora"), (BOSQUE_M, "jazmin")]}
PASTOS = {"galeria": (cu.c("#8fbf5e"), cu.VERDE[1], cu.c("#c9e08c"), cu.LILA[1], cu.VERDE[0], False),
          "parque": (cu.c("#c2bd66"), cu.c("#9aa052"), cu.c("#ece6a4"), cu.BLAN[2], cu.c("#6f7a3c"), True),
          "arboleda": (cu.c("#5f9a5c"), cu.c("#3f6b4a"), cu.c("#a8d080"), M2, cu.c("#2f5440"), False)}


def suelo(pal, sem, rng, rayas=False, n_matas=900):
    """Pasto de 4 tonos planos con ruido suave, matitas y brillos. `rayas` = franjas de cortadora."""
    n = 0.6 * cu.ruido(W, H, 28, sem) + 0.4 * cu.ruido(W, H, 7, sem + 1)
    idx = np.digitize(n, (0.36, 0.66))
    yy, xx = np.mgrid[0:H, 0:W]
    if rayas:
        idx = idx + (((xx + yy * 0.6) // 24) % 2).astype(int)
    else:
        idx = idx + (cu.ruido(W, H, 60, sem + 2) > 0.6)
    img = Image.fromarray(np.array(pal, np.uint8)[np.clip(idx, 0, 3)], "RGBA")
    osc = mezclar(pal[0], cu.c("#3f6b4a"), 0.35)
    for _ in range(n_matas):
        x, y = rng.randint(1, W - 2), rng.randint(2, H - 1)
        t = rng.random()
        if t < 0.5:
            cu.P(img, x, y, osc)
            cu.P(img, x - 1, y - 1, osc)
            cu.P(img, x + 1, y - 1, pal[3])
        elif t < 0.75:
            cu.P(img, x, y, pal[3])
            cu.P(img, x, y - 1, pal[3])
            cu.P(img, x + 1, y, osc)
        else:
            cu.P(img, x, y, osc)
            cu.P(img, x + 1, y, osc)
    return img


def flores_silvestres(img, rng, evitar, tonos, n, y0=108, y1=266, tam=(10, 30)):
    """Manchas de flores silvestres (cada mancha de un color), como crecen en el campo."""
    tallo = cu.c("#5a8a50")
    for _ in range(n):
        cx, cy = rng.randint(0, W), rng.randint(y0, y1)
        rx, ry = rng.randint(*tam), rng.randint(3, 8)
        ton = rng.choice(tonos)
        for _ in range(int(rx * ry * 0.3)):
            x, y = int(cx + rng.gauss(0, rx / 2)), int(cy + rng.gauss(0, ry / 2))
            if not (0 <= x < W and y0 <= y < H):
                continue
            if any(r[0] - 3 <= x <= r[2] + 3 and r[1] - 3 <= y <= r[3] + 3 for r in evitar):
                continue
            t = rng.random()
            if t < 0.14:
                cu.sello(img, x, y, cu.S_CRUZ, ton)
            elif t < 0.6:
                cu.P(img, x, y, ton[2])
                cu.P(img, x, y + 1, tallo)
            else:
                cu.P(img, x, y, ton[3])
                cu.P(img, x + 1, y, ton[1])


def sombra_moteada(img, cx, cy, rx, ry, sem):
    """Sombra de una copa: una elipse con agujeros de sol."""
    m = cu.elipse_mask(cx, cy, rx, ry, sem, grano=0.25)
    m &= ~(cu.ruido(W, H, 4, sem + 5) > 0.68)
    return cu.oscurecer(img, m)


def arbol_libre(img, x, yb, rx, ry, alto, tonos, rng, borde=None, tr=None, atras=None):
    ccy = yb - alto - ry * 0.45
    ancho = max(3, rx * 0.2)
    g = max(2, int(ancho * 0.45))
    ramas = [(x - rx * 0.45, ccy + ry * 0.2, g), (x + rx * 0.4, ccy + ry * 0.1, g), (x + rx * 0.05, ccy, g)]
    cu.tronco(img, int(x), int(yb), alto, ancho, ramas, tr or cu.TRONCO)
    if atras:
        cu.manchon(img, cu.copa(x + 2, ccy + 3, rx * 0.85, ry * 0.8, rng, 9), atras, cu.CONT_V, sem=rng.randint(0, 999))
    info = cu.manchon(img, cu.copa(x, ccy, rx, ry, rng, 16 if rx > 30 else 11), tonos, borde or cu.CONT_V,
                      grano=0.3, sem=rng.randint(0, 999))
    return info


def decorar_copa(L, info, tipo, tonos, rng, pie=None):
    x0, y0, M = info
    area = int(M.sum())
    if tipo in ("aromo", "cobre"):
        for fx, fy in cu.puntos_en(info, area // 12, rng, margen=1, sep=3):
            cu.P(L, fx, fy, tonos[3])
            if rng.random() < 0.2:
                cu.P(L, fx + 1, fy + 1, tonos[0])
    elif tipo == "ceibo":
        for i, (fx, fy) in enumerate(cu.puntos_en(info, area // 40, rng, margen=2, sep=5)):
            cu.sello(L, fx, fy, cu.S_ROSA_CH, cu.ROJO)
            cu.P(L, fx - 1, fy + 1, cu.ROJO[2])
            if i % 2:
                cu.P(L, fx + 2, fy - 1, cu.ROJO[1])
    elif tipo == "sauce":                                   # las ramas que cuelgan
        for x in range(x0 + 3, x0 + M.shape[1] - 3, 3):
            ys = np.nonzero(M[:, x - x0])[0]
            if len(ys) == 0:
                continue
            y = y0 + int(ys.max()) - 2
            largo = rng.randint(7, 15)
            for j in range(largo):
                if pie is not None and y + j > pie - 5:
                    break
                col = tonos[2] if j % 3 == 0 else (tonos[1] if j % 3 == 1 else tonos[0])
                cu.P(L, x + (1 if j > largo * 0.6 and x % 2 else 0), y + j, col)
                if j % 4 == 1:
                    cu.P(L, x + 1, y + j, tonos[3] if x % 2 else tonos[1])
    else:
        for fx, fy in cu.puntos_en(info, area // 26, rng, margen=2, sep=4):
            cu.P(L, fx, fy, tonos[3])
            cu.P(L, fx + 1, fy, tonos[3])
            if tipo == "roble" and rng.random() < 0.3:
                cu.P(L, fx, fy + 1, cu.AMAR[2])


TONOS_ARBOL = {"aromo": (cu.AMAR, cu.AMAR[0], cu.MADERA, cu.VERDE), "roble": (ROBLE, None, cu.TRONCO, None),
               "ceibo": (cu.VERDE, None, cu.MADERA, None), "sauce": (SAUCE, None, cu.TRONCO, None),
               "cobre": (COBRE, COBRE[0], cu.TRONCO, cu.OLIVA), "bosque": (cu.VERDE_J, None, cu.TRONCO, None),
               "eucalipto": (EUCA, None, TRONCO_CLARO, None)}


def arbol_capa(tipo, cx, caja, rng):
    """Un árbol adentro de su caja fija (el pie del tronco queda 3 px arriba del borde de abajo)."""
    (ex, ey), (w, hh) = caja
    pie = ey + hh - 3
    rx = (w / 2 - 2) / 1.14
    ry = rx * 0.72
    alto = hh - 5 - 1.67 * ry
    tonos, borde, tr, atras = TONOS_ARBOL[tipo]
    L = cu.capa()
    info = arbol_libre(L, cx, pie, rx, ry, alto, tonos, rng, borde, tr, atras)
    decorar_copa(L, info, tipo, tonos, rng, pie)
    return L.crop((ex, ey, ex + w, ey + hh)), (rx, ry)


def flor_arbusto(L, info, flor, rng):
    area = int(info[2].sum())
    if flor == "hortensia":
        for i, (fx, fy) in enumerate(cu.puntos_en(info, area // 45, rng, margen=2, sep=6)):
            ton = cu.CELE if i % 3 else cu.LILA
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, -1), (1, 1)):
                cu.P(L, fx + dx, fy + dy, ton[2] if dx + dy < 1 else ton[1])
            cu.P(L, fx, fy, ton[3])
    elif flor == "jazmin":
        for fx, fy in cu.puntos_en(info, area // 40, rng, margen=2, sep=5):
            cu.sello(L, fx, fy, cu.S_JAZMIN_CH, cu.BLAN[1:] + [cu.BLAN[3]])
    elif flor == "rosa":
        for fx, fy in cu.puntos_en(info, area // 36, rng, margen=2, sep=5):
            cu.sello(L, fx, fy, cu.S_ROSA_CH, cu.ROSA)
    elif flor == "retama":
        for fx, fy in cu.puntos_en(info, area // 14, rng, margen=1, sep=3):
            cu.P(L, fx, fy, cu.AMAR[1])
            cu.P(L, fx, fy - 1, cu.AMAR[2])
    elif flor == "mora":
        for i, (fx, fy) in enumerate(cu.puntos_en(info, area // 30, rng, margen=2, sep=4)):
            ton = cu.VIOL if i % 3 else cu.MAGE
            cu.P(L, fx, fy, ton[0])
            cu.P(L, fx + 1, fy, ton[0])
            cu.P(L, fx, fy - 1, ton[2])


def arbusto_capa(r, caja, rng, tonos, flor):
    x0, y0, x1, y1 = r
    w, al = x1 - x0 + 1, y1 - y0 + 6
    rad = 6.0
    cols, filas = max(2, round(w / 7)), max(1, round(al / 8))
    cs = []
    for j in range(filas):
        cy = y0 - 5 + rad + (j * (al - 2 * rad) / (filas - 1) if filas > 1 else (al - 2 * rad) / 2)
        for i in range(cols):
            cx = x0 + rad - 1 + i * (w - 2 * rad + 1) / (cols - 1)
            esquina = i in (0, cols - 1) and j in (0, filas - 1)
            borde_x = i in (0, cols - 1)
            r = rad - (2.2 if esquina else 0) + (0 if borde_x or j in (0, filas - 1) else 1.5)
            if esquina:                                     # las esquinas se meten: que no quede un cajón
                cx += 2.5 if i == 0 else -2.5
                cy_ = cy + (2.5 if j == 0 else -2.0)
            else:
                cy_ = cy - (1.5 if j == 0 and i % 2 else 0) + (1.0 if borde_x and filas > 2 and j % 2 else 0)
            cs.append((cx + rng.uniform(-0.5, 0.5), cy_ + rng.uniform(-0.5, 0.5), r + rng.uniform(-0.4, 0.4), r))
    cs.sort(key=lambda q: q[1])
    L = cu.capa()
    info = cu.manchon(L, cs, tonos, cu.CONT_V, grano=0.3, sem=rng.randint(0, 999))
    flor_arbusto(L, info, flor, rng)
    (ex, ey), (cw, ch) = caja
    return L.crop((ex, ey, ex + cw, ey + ch))


def pasto_alto_capa(r, caja, rng, base, osc, cla, espiga, borde, pluma):
    """Pasto alto (escondite): la masa con puntas desparejas y filas de hojas. En el parque son cortaderas."""
    x0, y0, x1, y1 = r
    img = capa()
    d = ImageDraw.Draw(img)
    for x in range(x0, x1 + 1):
        tope = y0 - 2 - (0, 4, 7, 3)[(x - x0) % 4] - rng.randrange(0, 3)
        R(d, x, tope, x, y1, base)
        if (x - x0) % 4 == 2:
            R(d, x, tope, x, tope + 2, cla)
            if rng.random() < (0.5 if pluma else 0.3):
                if pluma:                                   # el plumero de la cortadera
                    R(d, x, tope - 3, x, tope - 1, espiga)
                    P(d, [(x + 1, tope - 2), (x - 1, tope - 1)], espiga)
                    P(d, [(x + 1, tope - 1)], cu.BLAN[1])
                else:
                    P(d, [(x, tope - 1), (x, tope - 2), (x + 1, tope - 3)], espiga)
        elif (x - x0) % 4 == 0:
            R(d, x, tope, x, tope + 5, osc)
    for fila, y in enumerate(range(y0 + 3, y1 - 1, 6)):
        x = x0 + 1 + (fila % 2) * 2
        while x < x1 - 1:
            sube = rng.randrange(0, 4)
            R(d, x, y - sube, x, y - sube + rng.randrange(3, 6), cla)
            R(d, x + 1, y - sube + 2, x + 1, y + rng.randrange(4, 7), osc)
            x += rng.choice((3, 4, 5))
    R(d, x0, y1, x1, y1, osc)
    img = contornear(img, borde)
    (ex, ey), (cw, ch) = caja
    return img.crop((ex, ey, ex + cw, ey + ch))


def cerco_vivo(img, rng, xa, xb, ya, yb, flores=40):
    """El cerco de ligustro (en flor), en vertical."""
    cs = []
    for y in range(ya, yb, 5):
        for x in range(xa, xb + 1, 7):
            cs.append((x + rng.uniform(-2, 2), y + rng.uniform(-1, 1), 7.5, 6))
    info = cu.manchon(img, cs, cu.VERDE_J, cu.CONT_V, grano=0.3, sem=rng.randint(0, 999))
    for fx, fy in cu.puntos_en(info, flores, rng, margen=2, sep=5):
        cu.sello(img, fx, fy, cu.S_JAZMIN_CH, cu.BLAN[1:] + [cu.BLAN[3]])
    m = np.zeros((H, W), bool)
    m[yb + 1:yb + 5, max(0, xa - 4):min(W, xb + 8)] = True
    return cu.oscurecer(img, m)


def helecho(img, x, y, rng, ton=None):
    ton = ton or BOSQUE_M
    for lado in (-1, 1):
        for k in range(1, rng.randint(4, 6)):
            cu.P(img, x + lado * k, y - k, ton[2])
            cu.P(img, x + lado * k, y - k + 1, ton[1])
            if k % 2:
                cu.P(img, x + lado * (k + 1), y - k + 1, ton[3])
    for k in range(5):
        cu.P(img, x, y - k, ton[2] if k % 2 else ton[1])


def hongo(img, x, y, rojo=True):
    sombrero = cu.ROJO if rojo else cu.NARA
    cu.rect(img, x - 2, y - 3, x + 2, y - 2, sombrero[1])
    cu.rect(img, x - 1, y - 4, x + 1, y - 4, sombrero[2])
    cu.P(img, x - 1, y - 3, cu.BLAN[3])
    cu.P(img, x + 1, y - 2, cu.BLAN[3])
    cu.rect(img, x, y - 1, x, y, cu.BLAN[2])
    cu.P(img, x - 3, y - 2, CONT)
    cu.P(img, x + 3, y - 2, CONT)


CONT = cu.CONT


# --- La galería: la casa llena de vida ------------------------------------------------
def fondo_galeria(img, rng):
    L = cu.capa()
    muro = t4("#ecd3a2", "#fbeecb", "#fff8e8", "#ffffff")
    cu.pared(L, rng, 0, W, 16, 84, muro, t4("#c98a62", "#dba27a", "#eec09a"))
    cu.rect(L, 0, 16, W - 1, 29, muro[0])                   # la sombra del alero
    for x in range(0, W, 2):
        cu.P(L, x, 30, muro[0])
    for cx in (110, 180, 320, 390):
        cu.ventana(L, cx, 68, rng, postigos=t4("#3f6b4a", "#5a8a5a", "#86b07a"), ancho=18, alto=28, flores=True)
    cu.puerta(L, 250, 84, t4("#6b3e2e", "#9c5b3a", "#c98552"), ancho=24, alto=50)
    # piso de baldosas y escalón
    cu.rect(L, 0, 84, W - 1, 96, cu.c("#dba56a"))
    for x in range(-4, W, 12):
        cu.rect(L, x, 85, x + 5, 90, cu.c("#cf9057"))
        cu.rect(L, x + 6, 91, x + 11, 96, cu.c("#cf9057"))
        cu.P(L, x + 1, 86, cu.c("#e8b77e"))
        cu.P(L, x + 7, 92, cu.c("#e8b77e"))
    cu.rect(L, 0, 84, W - 1, 84, cu.c("#9c5b3a"))
    cu.rect(L, 0, 97, W - 1, 103, cu.PIEDRA[1])
    cu.rect(L, 0, 97, W - 1, 98, cu.PIEDRA[3])
    cu.rect(L, 0, 103, W - 1, 103, cu.PIEDRA[0])
    for x in range(14, W, 34):
        cu.rect(L, x, 99, x, 102, cu.PIEDRA[0])
    cu.rect(L, 0, 96, W - 1, 96, CONT)
    cu.rect(L, 0, 104, W - 1, 104, CONT)
    # techo de tejas y viga del alero
    cu.techo_tejas(L, -12, W + 11, 1, 13)
    cu.rect(L, 0, 14, W - 1, 14, CONT)
    cu.rect(L, 0, 15, W - 1, 18, cu.MADERA[2])
    cu.rect(L, 0, 15, W - 1, 15, cu.MADERA[3])
    cu.rect(L, 0, 19, W - 1, 19, CONT)
    for x in range(20, W, 35):
        cu.rect(L, x, 16, x + 2, 18, cu.MADERA[1])
    pegar(img, L)
    for k, cx in enumerate((110, 180, 320, 390)):
        cu.jardinera_flores(img, cx, 71, rng, (cu.ROJO, cu.ROSA, cu.CORAL, cu.AMAR)[k], ancho=18)
    # cruz de madera sobre la puerta, campanita y farol
    cq = capa()
    dc = ImageDraw.Draw(cq)
    R(dc, 249, 21, 250, 29, M2)
    R(dc, 247, 23, 252, 24, M2)
    P(dc, [(249, 21), (249, 22), (247, 23)], M3)
    pegar(img, contornear(cq))
    for cx, y in ((223, 44), (277, 44)):                    # faroles a los lados de la puerta
        cq = capa()
        dc = ImageDraw.Draw(cq)
        R(dc, cx, y - 4, cx, y, M1)
        R(dc, cx - 2, y + 1, cx + 2, y + 2, M2)
        R(dc, cx - 2, y + 3, cx + 2, y + 8, A2)
        R(dc, cx, y + 3, cx, y + 8, A3)
        R(dc, cx - 2, y + 9, cx + 2, y + 9, M2)
        pegar(img, contornear(cq))
    d = ImageDraw.Draw(img)
    R(d, 238, 86, 261, 91, h("#d9a441"))                    # felpudo
    R(d, 240, 88, 259, 89, A1)
    d.rectangle([237, 85, 262, 92], outline=TINTA)
    # el banco, con una guitarra apoyada y un almohadón
    cq = capa()
    dc = ImageDraw.Draw(cq)
    R(dc, 22, 62, 58, 64, M3)
    R(dc, 22, 68, 58, 70, M3)
    R(dc, 21, 75, 59, 78, M4)
    R(dc, 21, 78, 59, 78, M2)
    for x in (22, 56):
        R(dc, x, 62, x + 2, 86, M2)
    pegar(img, contornear(cq))
    cq = capa()
    dc = ImageDraw.Draw(cq)
    R(dc, 27, 69, 36, 74, A1)                               # almohadón amarillo
    R(dc, 27, 73, 36, 74, A0)
    P(dc, [(29, 70), (30, 70)], A3)
    pegar(img, contornear(cq))
    cq = capa()
    dc = ImageDraw.Draw(cq)
    dc.ellipse([62, 76, 70, 87], fill=M3)                   # guitarra
    dc.ellipse([63, 69, 69, 77], fill=M3)
    R(dc, 65, 52, 66, 70, M1)
    R(dc, 64, 49, 67, 52, M2)
    dc.ellipse([65, 77, 67, 80], fill=M1)
    P(dc, [(63, 78), (64, 72), (63, 82)], M4)
    pegar(img, contornear(cq))
    # mesita con el mate y el termo
    cq = capa()
    dc = ImageDraw.Draw(cq)
    R(dc, 438, 80, 456, 82, M4)
    R(dc, 438, 82, 456, 82, M2)
    R(dc, 440, 83, 441, 93, M2)
    R(dc, 453, 83, 454, 93, M2)
    R(dc, 442, 70, 445, 79, V1)                             # termo
    R(dc, 442, 70, 445, 71, C2)
    P(dc, [(442, 73), (442, 74)], V3)
    R(dc, 449, 76, 452, 79, M1)                             # mate
    P(dc, [(453, 73), (453, 74), (452, 75)], C3)
    pegar(img, contornear(cq))
    # macetas y canteritos contra la galería
    for x, ton, g in ((136, cu.ROJO, True), (155, cu.ROSA, False), (206, cu.CORAL, False), (294, cu.AMAR, False),
                      (346, cu.ROJO, True), (365, cu.LILA, False), (414, cu.ROSA, True), (470, cu.CORAL, True)):
        cu.maceta(img, x, 95, rng, ton, grande=g)
    # macetas colgantes del alero
    for k, cx in enumerate((40, 145, 215, 285, 355)):
        cu.rect(img, cx, 20, cx, 25, cu.HIERRO[2])
        info = cu.manchon(img, [(cx, 29, 5, 3.5)], cu.VERDE_C, cu.CONT_V, sem=rng.randint(0, 99))
        t = (cu.ROSA, cu.CORAL, cu.MAGE, cu.AMAR, cu.LILA)[k]
        for fx, fy in cu.puntos_en(info, 6, rng, margen=1, sep=2):
            cu.P(img, fx, fy, t[2])
            cu.P(img, fx + 1, fy, t[1])
        for dx in (-3, 0, 3):
            for j in range(rng.randint(2, 6)):
                cu.P(img, cx + dx, 32 + j, cu.VERDE[1] if j % 2 else cu.VERDE_C[2])
            cu.P(img, cx + dx, 34, t[2])
    # columnas
    for cx in (5, 75, 145, 215, 285, 355, 425):
        tenir(img, [(cx + 6, 92), (cx + 16, 86), (cx + 20, 86), (cx + 8, 96), (cx + 6, 96)], h("#6b3540"), 0.2)
    for cx in (5, 75, 145, 215, 285, 355, 425):
        columna(img, cx)
    # santa rita que trepa por la última columna y se va por el alero; jazmín en la primera
    cs = [(425 + rng.uniform(-3, 3), y, 5, 4.5) for y in range(92, 24, -6)]
    cs += [(x, 23 + rng.uniform(-2, 3), 6.5, 5) for x in range(384, 486, 6)]
    info = cu.enredadera(img, rng, cs, "x", cuantas=70, sep=3, sello_flor=cu.S_ROSA_CH, ton=cu.MAGE)
    for fx, fy in cu.puntos_en(info, 40, rng, margen=0, sep=3):
        cu.P(img, fx, fy, cu.MAGE[3])
    for x in range(388, 480, 9):                            # ramos que cuelgan
        for j in range(rng.randint(3, 8)):
            cu.P(img, x, 28 + j, cu.MAGE[1 + j % 2])
            cu.P(img, x + 1, 28 + j, cu.VERDE_J[1] if j % 2 else cu.MAGE[2])
    cs = [(5 + rng.uniform(-2, 3), y, 5, 4.5) for y in range(92, 24, -6)]
    cs += [(x, 23 + rng.uniform(-2, 2), 6, 4.5) for x in range(-4, 66, 6)]
    cu.enredadera(img, rng, cs, "jazmin", sep=5)
    return img


# --- El parque: campo abierto ---------------------------------------------------------
def vaca(img, x, y, marron):
    L = cu.capa()
    cu.rect(L, x, y, x + 6, y + 2, cu.BLAN[2])
    cu.rect(L, x + 6, y - 1, x + 8, y, cu.BLAN[2] if not marron else cu.MADERA[2])
    cu.P(L, x, y + 3, cu.BLAN[1])
    cu.P(L, x + 2, y + 3, cu.BLAN[1])
    cu.P(L, x + 4, y + 3, cu.BLAN[1])
    cu.P(L, x + 6, y + 3, cu.BLAN[1])
    col = cu.MADERA[2] if marron else cu.HIERRO[1]
    cu.rect(L, x + 1, y, x + 2, y + 1, col)
    cu.P(L, x + 4, y + 1, col)
    cu.P(L, x + 5, y + 2, col)
    pegar(img, cu.contornear(L, cu.c("#6b4a40")))


def rollo(img, x, y):
    L = cu.capa()
    ImageDraw.Draw(L).ellipse([x - 5, y - 7, x + 5, y], fill=cu.AMAR[1])
    ImageDraw.Draw(L).ellipse([x - 4, y - 7, x + 3, y - 2], fill=cu.AMAR[2])
    for px, py in ((x - 1, y - 4), (x, y - 5), (x + 1, y - 4), (x, y - 3), (x + 2, y - 2), (x - 3, y - 2)):
        cu.P(L, px, py, cu.AMAR[0])
    pegar(img, cu.contornear(L, cu.c("#8a6a30")))


def fondo_parque(img, rng):
    yy, xx = np.mgrid[0:H, 0:W]
    hsh = (((xx * 73856093) ^ (yy * 19349663)) & 255) / 255.0
    a = np.array(img)
    # cielo de la tarde: lila pálido arriba, durazno y oro contra el horizonte
    cielo = np.array([cu.c("#e6d6ee"), cu.c("#f4dbe0"), cu.c("#fbe0c8"), cu.c("#ffe8b6"), cu.c("#fff3cc")], np.uint8)
    v = yy + (hsh - 0.5) * 5
    a[:50] = cielo[np.digitize(v, (9, 19, 29, 39))[:50]]
    # lomas lejanas y campos en franjas
    l1 = 41 + 4 * np.sin(xx / 50.0) + 3 * np.sin(xx / 23.0 + 1)
    l2 = 47 + 3 * np.sin(xx / 37.0 + 2) + 2 * np.sin(xx / 15.0)
    a[(yy >= l1) & (yy < 92)] = cu.c("#c6d2a6")
    a[(yy >= l2) & (yy < 92)] = cu.c("#b2c888")
    colores = [cu.c(q) for q in ("#e8d88a", "#d9c56e", "#a9c46a", "#bcd27a", "#c6b4e2", "#d2ac80", "#b4cc84",
                                  "#eedd96", "#a2be66")]
    y0 = 53
    for k, alto in enumerate((3, 4, 5, 6, 7, 9, 11)):
        cortes = sorted(rng.sample(range(0, W + 60, 8), 5 + k % 3))
        u = xx + (yy - y0) * (2.0 if k % 2 else -1.5) + 30
        banda = (yy >= np.maximum(y0, l2 + 3)) & (yy < y0 + alto)
        ids = np.digitize(u, cortes)
        for i in range(len(cortes) + 1):
            col = colores[(i * 3 + k * 2) % len(colores)]
            m = banda & (ids == i)
            a[m] = col
            a[m & ((yy + (xx // 2 if i % 2 else 0)) % 3 == 0) & (yy > 60)] = mezclar(col, cu.c("#8a9a4a"), 0.25)
        a[(yy == y0 + alto - 1) & banda] = cu.c("#8fae5e")
        y0 += alto
    a[(yy >= 88) & (yy < 92)] = PAL_PASTIZAL[1]
    img = Image.fromarray(a, "RGBA")
    # nubes
    nube = t4("#efc6c0", "#fbdccc", "#fff0e0", "#ffffff")
    for cx, cy, s in ((70, 14, 1.0), (210, 9, 0.7), (330, 20, 1.2), (440, 10, 0.8)):
        cu.manchon(img, [(cx - 15 * s, cy + 1, 10 * s, 4 * s), (cx + 14 * s, cy + 1, 11 * s, 4 * s),
                         (cx + 2 * s, cy + 2, 24 * s, 3 * s), (cx, cy - 3 * s, 12 * s, 6 * s)], nube, None,
                   grano=0.15, sem=int(cx))
    # monte lejano, vacas, rollos, un ranchito
    for x0 in (20, 150, 260, 300, 410):
        cs = [(x0 + i * 6 + rng.uniform(-1, 1), 46 + 3 * math.sin((x0 + i * 6) / 37.0 + 2) + rng.uniform(-2, 0),
               rng.uniform(4, 6), rng.uniform(3, 5)) for i in range(rng.randint(3, 8))]
        cu.manchon(img, cs, t4("#5f8a5a", "#7aa266", "#9aba78", "#b8d08c"), None, grano=0.3, sem=x0)
    for x, y in ((118, 66), (300, 62), (372, 76), (60, 80), (226, 84)):
        rollo(img, x, y)
    for x, y, m in ((176, 70, False), (190, 74, True), (420, 66, False), (26, 68, True), (336, 82, False)):
        vaca(img, x, y, m)
    # el alambrado, con yuyos y flores al pie
    for y in (89, 93, 97):
        for x in range(0, 462):
            if (x + y) % 9:
                cu.P(img, x, y + (1 if (x % 42) in range(14, 28) else 0), cu.TRONCO[2])
    for x in range(14, 462, 42):
        L = cu.capa()
        cu.rect(L, x, 84, x + 2, 101, cu.TRONCO[2])
        cu.rect(L, x + 2, 84, x + 2, 101, cu.TRONCO[1])
        cu.P(L, x, 84, cu.TRONCO[3])
        pegar(img, cu.contornear(L, CONT))
    x = 2
    while x < 458:
        fn, cols = rng.choice([(cu.p_margaritas, [cu.BLAN]), (cu.p_amapolas, [cu.ROJO, cu.CORAL]),
                               (cu.p_lavanda, [cu.LILA, cu.VIOL]), (cu.p_espigas, [cu.VIOL, cu.ROSA]),
                               (cu.p_verde, None), (cu.p_verde, None), (cu.p_girasol, [cu.AMAR])])
        if fn is cu.p_verde:
            fn(img, x, 103, rng, cu.OLIVA)
        else:
            fn(img, int(x), 103, rng, rng.choice(cols))
        x += rng.uniform(9, 19)
    img = cerco_vivo(img, rng, 468, 484, 44, 198)
    return img


# --- La arboleda: el monte, con el sol que se cuela ---------------------------------------
def fondo_arboleda(img, rng):
    cu.rect(img, 0, 0, W - 1, 62, cu.c("#274639"))
    cu.rect(img, 0, 63, W - 1, 92, cu.c("#3d6a4c"))
    for x in range(0, W, 3):
        cu.P(img, x, 93, cu.c("#3d6a4c"))
        cu.P(img, x + 1, 62, cu.c("#3d6a4c"))
    lejos = t4("#2c5040", "#3a6448", "#4d7a52", "#628e5a")
    cs = [(x + rng.uniform(-3, 3), 14 + rng.uniform(-5, 5), 15, 12) for x in range(-10, 500, 12)]
    cs += [(x + rng.uniform(-3, 3), 36 + rng.uniform(-5, 5), 15, 12) for x in range(-4, 500, 12)]
    for x in range(4, W, 15):                               # troncos lejanos
        xx_ = x + rng.randint(-3, 3)
        cu.rect(img, xx_, 40, xx_ + 2, 78 + rng.randint(0, 8), cu.c("#3a3a34"))
        cu.rect(img, xx_, 40, xx_, 78, cu.c("#4f4a40"))
    cu.manchon(img, sorted(cs, key=lambda q: q[1]), lejos, None, grano=0.3, sem=5)
    x = -6
    while x < W + 20:                                       # fila del medio
        arbol_libre(img, x, 86 + rng.randint(-3, 3), rng.uniform(17, 22), rng.uniform(13, 16), 26, BOSQUE_M, rng,
                    tr=cu.TRONCO)
        x += rng.randint(24, 34)
    frente = [(34, "bosque"), (100, "eucalipto"), (162, "cobre"), (232, "bosque"), (268, "sauce"), (344, "roble"),
              (412, "cobre"), (452, "bosque")]
    sombras = []
    for x, tipo in frente:                                  # fila de adelante, variada
        tonos, borde, tr, atras = TONOS_ARBOL[tipo]
        rx, ry = rng.uniform(22, 28), rng.uniform(16, 20)
        yb = 100 + rng.randint(-2, 2)
        info = arbol_libre(img, x, yb, rx, ry, 30, tonos, rng, borde, tr, atras)
        decorar_copa(img, info, tipo, tonos, rng, yb)
        sombras.append((x + 8, yb + 2, rx * 0.9, 5))
    img = cu.sombras_de(img, sombras, 3)
    for k in range(34):                                     # sotobosque: helechos, hongos, campanillas
        x, y = rng.randint(22, 456), rng.randint(98, 105)
        t = k % 5
        if t < 2:
            helecho(img, x, y, rng)
        elif t == 2:
            hongo(img, x, y, rojo=k % 2 == 0)
        elif t == 3:
            cu.p_espigas(img, x, y, rng, rng.choice([cu.VIOL, cu.CELE]))
        else:
            cu.p_verde(img, x, y, rng, cu.VERDE_J)
    img = cerco_vivo(img, rng, -4, 12, 44, 198, flores=24)
    # el matorral que cierra la arboleda a la derecha
    cs = [(470 + rng.uniform(-3, 3) + (y % 3) * 4, y, 9, 7) for y in range(106, 276, 5)]
    info = cu.manchon(img, cs, cu.VERDE_J, cu.CONT_V, grano=0.3, sem=77)
    flor_arbusto(img, info, "mora", rng)
    flor_arbusto(img, info, "jazmin", rng)
    return img


def estanque(img, rng):
    cx, cy, rx, ry = ESTANQUE
    borde = capa()
    d = ImageDraw.Draw(borde)
    d.ellipse([cx - rx - 3, cy - ry - 2, cx + rx + 3, cy + ry + 3], fill=cu.c("#b98a5e"))
    d.ellipse([cx - rx - 3, cy - ry - 2, cx + rx + 2, cy + ry + 1], fill=cu.TIERRA[1])
    pegar(img, contornear(borde, cu.c("#6b4a40")))
    yy, xx = np.mgrid[0:H, 0:W]
    e = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    hsh = (((xx * 73856093) ^ (yy * 19349663)) & 255) / 255.0
    v = (yy - (cy - ry)) / (2.0 * ry) + 0.25 * (cu.ruido(W, H, 9, 41) - 0.5) + (hsh - 0.5) * 0.05
    agua = np.array([cu.c("#3f7a70"), cu.c("#5a9a8c"), cu.c("#7cbcae"), cu.c("#9ed4c4"), cu.c("#c4e8d4")], np.uint8)
    a = np.array(img)
    m = e <= 1.0
    a[m] = agua[np.digitize(v, (0.22, 0.42, 0.68, 0.9))[m]]
    a[m & (e > 0.9) & (yy < cy)] = cu.c("#2f6258")          # la sombra de la orilla de atrás
    img = Image.fromarray(a, "RGBA")
    for _ in range(26):                                     # reflejos del cielo de la tarde y onditas
        x, y = rng.randint(cx - rx + 6, cx + rx - 12), rng.randint(cy - ry + 3, cy + ry - 2)
        largo = rng.randint(3, 9)
        col = rng.choice([cu.c("#fde4b0"), cu.c("#e0f4e0"), cu.c("#fff1c1")]) if y > cy - 4 else cu.c("#7cbcae")
        for i in range(largo):
            if e[y, min(W - 1, x + i)] < 0.82:
                cu.P(img, x + i, y, col)
    for k in range(3):                                      # los anillos alrededor de los patos
        px, py = PATOS[0] - 14 + k * 12, PATOS[1] + 7 + (k % 2) * 3
        for dx in range(-7, 8):
            if abs(dx) > 2 and dx % 2:
                cu.P(img, px + dx, py + 1 - abs(dx) // 4, cu.c("#e0f4e0"))
    for x, y, flor in ((cx + 26, cy + 2, cu.ROSA), (cx + 31, cy - 3, None), (cx - 31, cy + 8, cu.BLAN),
                       (cx - 24, cy + 10, None), (cx + 16, cy + 9, cu.ROSAP), (cx - 34, cy - 2, None),
                       (cx + 34, cy + 5, None)):
        cu.rect(img, x, y, x + 4, y + 2, cu.VERDE[1])       # nenúfares
        cu.rect(img, x + 1, y, x + 3, y, cu.VERDE[2])
        cu.P(img, x + 4, y + 2, cu.c("#3f7a70"))
        cu.P(img, x + 2, y + 1, cu.c("#5a9a8c"))
        if flor:
            cu.P(img, x + 2, y, flor[3])
            cu.P(img, x + 1, y, flor[2])
            cu.P(img, x + 3, y, flor[1])
    for x, y in ((cx - 42, cy + 9), (cx - 46, cy - 2), (cx + 38, cy + 12), (cx + 46, cy + 2), (cx - 14, cy + 19),
                 (cx + 10, cy + 19), (cx - 30, cy + 16), (cx + 26, cy + 17)):
        cu.piedra(img, x, y, rng)
    junc = capa()
    for bx, by, n in ((cx - 38, cy - 9, 5), (cx - 30, cy - 13, 4), (cx - 18, cy - 16, 3), (cx + 4, cy - 17, 4),
                      (cx + 20, cy - 15, 5), (cx + 34, cy - 10, 5), (cx + 41, cy - 4, 3), (cx - 44, cy + 3, 3)):
        for k in range(n):
            alto = rng.randint(7, 15)
            x = bx + k * 2
            for j in range(alto):
                cu.P(junc, x + (1 if j > alto - 3 and k % 2 else 0), by - j, BOSQUE_M[1 + (k + j // 4) % 3])
            if k % 2 == 0:
                cu.rect(junc, x, by - alto - 3, x, by - alto, cu.MADERA[1])   # la totora
                cu.P(junc, x, by - alto - 3, cu.MADERA[2])
    pegar(img, contornear(junc, cu.c("#2f5440")))
    for x, y, ton in ((cx - 48, cy + 12, cu.VIOL), (cx + 48, cy + 10, cu.AMAR), (cx + 50, cy - 6, cu.VIOL)):
        cu.p_espigas(img, x, y, rng, ton)                   # lirios en la orilla
    return img


# --- Las tres salas de día -------------------------------------------------------------
def armar_sala(nombre):
    g = SALAS[nombre]
    rng = random.Random({"galeria": 11, "parque": 23, "arboleda": 37}[nombre])
    cajas = CAJAS[nombre]

    def caja(clave):
        q = cajas[f"{nombre}_{clave}"]
        return (tuple(q["esquina"]), tuple(q["tam"])), q["y_orden"]

    evitar = g["hojas"] + g["piedritas"] + g["pasto_alto"]
    if nombre == "galeria":
        fondo = suelo(PAL_JARDIN, 3, rng, rayas=True, n_matas=500)
        flores_silvestres(fondo, rng, evitar, [cu.BLAN, cu.AMAR, cu.BLAN, cu.ROSAP, cu.LILA], 22, y0=124, tam=(8, 20))
    elif nombre == "parque":
        fondo = suelo(PAL_PASTIZAL, 8, rng, n_matas=1300)
        flores_silvestres(fondo, rng, evitar, [cu.ROJO, cu.BLAN, cu.VIOL, cu.AMAR, cu.CORAL, cu.BLAN, cu.LILA], 34)
    else:
        fondo = suelo(PAL_BOSQUE, 15, rng, n_matas=1000)
        flores_silvestres(fondo, rng, evitar + [(140, 112, 240, 160)], [cu.VIOL, cu.CELE, cu.BLAN, cu.LILA], 22)
    for r in g["piedritas"]:
        pintar_piedritas(fondo, r, rng)
        for x in range(r[0] + 6, r[2], 28):
            cu.piedra(fondo, x + rng.randint(-6, 6), rng.choice((r[1] - 1, r[3] + 3)), rng)
    for r in g["pasto_alto"]:
        mancha(fondo, (r[0] - 1, r[1], r[2] + 1, r[3] + 1), PASTOS[nombre][1], rng, 2)
    for r in g["hojas"]:
        pintar_hojas(fondo, r, rng)
    if nombre == "parque":
        mancha(fondo, (444, 214, 482, 242), cu.TIERRA[1], rng, 5)
        mancha(fondo, (-2, 174, 22, 186), ARENA, rng, 3)
    if nombre == "arboleda":
        mancha(fondo, (-4, 214, 30, 242), cu.TIERRA[1], rng, 5)
        fondo = estanque(fondo, rng)
        for k in range(16):                                 # helechos y hongos sueltos por el piso
            x, y = rng.randint(24, 450), rng.randint(112, 262)
            if any(r[0] - 6 <= x <= r[2] + 6 and r[1] - 6 <= y <= r[3] + 6 for r in evitar + [(140, 112, 240, 160)]):
                continue
            if k % 3:
                helecho(fondo, x, y, rng)
            else:
                hongo(fondo, x, y, rojo=k % 2 == 0)
    # las capas (árboles, arbustos, pasto alto) y sus sombras en el fondo
    capas = []
    for i, r in enumerate(g["pasto_alto"]):
        cj, yo = caja(f"pasto_alto_{i + 1}")
        capas.append({"nombre": f"{nombre}_pasto_alto_{i + 1}", "img": pasto_alto_capa(r, cj, rng, *PASTOS[nombre]),
                      "esquina": cj[0], "y_orden": yo})
    sombras = []
    for i, r in enumerate(g["arbustos"]):
        cj, yo = caja(f"arbusto_{i + 1}")
        tonos, flor = ARBUSTOS[nombre][i % len(ARBUSTOS[nombre])]
        capas.append({"nombre": f"{nombre}_arbusto_{i + 1}", "img": arbusto_capa(r, cj, rng, tonos, flor),
                      "esquina": cj[0], "y_orden": yo})
        sombras.append(((r[0] + r[2]) / 2 + 5, r[3] + 1, (r[2] - r[0]) / 2 + 3, 4))
    fondo = cu.sombras_de(fondo, sombras, 5)
    for i, ((cx, cy), radio, _) in enumerate(g["arboles"]):
        cj, yo = caja(f"arbol_{i + 1}")
        tipo = TIPOS[nombre][i]
        img, (rx, ry) = arbol_capa(tipo, cx, cj, rng)
        capas.append({"nombre": f"{nombre}_arbol_{i + 1}", "img": img, "esquina": cj[0], "y_orden": yo})
        fondo = sombra_moteada(fondo, cx + rx * 0.4, cy + 4, rx * 1.2, ry * 0.6, 30 + i)
    # lo de arriba
    if nombre == "galeria":
        fondo = fondo_galeria(fondo, rng)
        cu.cantero(fondo, rng, 0, W, 268, 275, "media", densidad=0.9)     # un cantero al pie de la pantalla
        x = 66
        while x < 470:                                      # alisos y piedras entre el escalón y el sendero
            if not 232 < x < 268:
                if rng.random() < 0.25:
                    cu.piedra(fondo, int(x), 107, rng)
                else:
                    cu.p_baja(fondo, int(x), 108, rng, rng.choice([cu.BLAN, cu.LILA, cu.ROSAP, cu.AMAR]))
            x += rng.uniform(13, 24)
        for x, y, ton in ((150, 140, cu.AMAR), (296, 206, cu.BLAN), (420, 228, cu.CORAL), (60, 196, cu.LILA)):
            cu.sello(fondo, x, y, cu.S_MARIPOSA, ton)       # mariposas
    elif nombre == "parque":
        fondo = fondo_parque(fondo, rng)
        tranquera(fondo, 465, 204, 262)
        for x in range(4, W, 9):                            # pasto largo y espigas al pie de la pantalla
            alto = rng.randint(4, 9)
            for j in range(alto):
                cu.P(fondo, x + (1 if j > alto - 3 else 0), 269 - j, PAL_PASTIZAL[0] if j % 2 else cu.c("#8a9a4a"))
            cu.P(fondo, x + 1, 269 - alto, cu.AMAR[2])
    else:
        fondo = fondo_arboleda(fondo, rng)
        tranquera(fondo, 9, 204, 262)
        fondo = cu.luz_dorada(fondo, 3)                     # los rayos de sol entre los árboles
    return fondo, capas


# --- La noche: vía láctea y luciérnagas ---------------------------------------------------
def armar_noche():
    rng = random.Random(2026)
    yy, xx = np.mgrid[0:H, 0:W]
    hsh = (((xx * 73856093) ^ (yy * 19349663)) & 1023) / 1023.0
    cielo = np.array([cu.c("#1e2244"), cu.c("#252a4e"), cu.c("#2f3557"), cu.c("#3a3f6a"), cu.c("#4a4a7c"),
                      cu.c("#63588c"), cu.c("#86688e")], np.uint8)
    v = yy + (cu.ruido(W, H, 40, 5) - 0.5) * 26 + (hsh - 0.5) * 7
    a = cielo[np.digitize(v, (44, 96, 146, 186, 206, 217))]
    # la vía láctea: una banda en diagonal, de abajo a la izquierda hacia arriba a la derecha
    x0, y0, x1, y1 = 20.0, 205.0, 470.0, -10.0
    largo = math.hypot(x1 - x0, y1 - y0)
    dist = ((xx - x0) * (y1 - y0) - (yy - y0) * (x1 - x0)) / largo
    dens = np.exp(-(dist / 30.0) ** 2) * (0.5 + 0.9 * cu.ruido(W, H, 16, 9)) * (0.75 + 0.5 * cu.ruido(W, H, 5, 12))
    dens = dens + (hsh - 0.5) * 0.14
    # la franja oscura del medio (polvo), suave
    dens = dens * (1 - 0.6 * np.exp(-((dist + 6) / 6.0) ** 2) * np.clip((cu.ruido(W, H, 26, 21) - 0.35) * 3, 0, 1))
    arriba = yy < 200
    for umbral, col in ((0.42, "#3a3c70"), (0.62, "#4a4684"), (0.82, "#5e5296"), (1.0, "#7c62a4"), (1.16, "#a07cae")):
        a[(dens > umbral) & arriba] = cu.c(col)
    img = Image.fromarray(a, "RGBA")
    # estrellas: muchas y chiquitas sobre la banda, menos afuera; lejos de las del juego
    colores = [cu.c(q) for q in ("#6f6ca6", "#6f6ca6", "#8a87b8", "#8a87b8", "#c9c6e0", "#c9c6e0", "#fff1c1",
                                  "#f4b6b0", "#b3c0f0", "#ffffff")]
    puestas = 0
    while puestas < 620:
        if rng.random() < 0.6:
            t = rng.random()
            x = int(x0 + (x1 - x0) * t + rng.gauss(0, 24) * 0.4)
            y = int(y0 + (y1 - y0) * t + rng.gauss(0, 24))
        else:
            x, y = rng.randint(1, W - 2), rng.randint(1, 205)
        if not (1 <= x < W - 1 and 1 <= y < 206):
            continue
        cerca = min(abs(x - ex) + abs(y - ey) for ex, ey in ESTRELLAS)
        col = rng.choice(colores)
        if cerca < 9 or (cerca < 16 and col[0] > 180):
            continue
        puestas += 1
        cu.P(img, x, y, col)
    for x, y in ((150, 18), (318, 64), (188, 132), (444, 150), (30, 138), (296, 12), (456, 34), (150, 176),
                 (340, 128), (86, 28), (398, 22), (170, 84)):
        cu.P(img, x, y, cu.c("#ffffff"))                    # las brillantes, con destello
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cu.P(img, x + dx, y + dy, cu.c("#c9c6e0"))
    for i in range(11):                                     # una estrella fugaz
        cu.P(img, 330 - i * 2, 30 + i, cu.c(("#ffffff", "#fff1c1", "#c9c6e0", "#8a87b8", "#6f6ca6")[min(4, i // 2)]))
        if i < 4:
            cu.P(img, 331 - i * 2, 30 + i, cu.c("#fff1c1"))
    # la luna, con su halo
    img = cu.aclarar(img, cu.elipse_mask(27, 26, 17, 17, 3, 0.2), (200, 200, 240), 0.12)
    img = cu.aclarar(img, cu.elipse_mask(27, 26, 12, 12, 4, 0.2), (200, 200, 240), 0.14)
    luna = disco(img.size, 27, 26, 9)
    pintar(img, menos(luna, disco(img.size, 31, 23, 9)), A3)
    pintar(img, menos(menos(luna, disco(img.size, 31, 23, 9)), disco(img.size, 25, 27, 9)), A2)
    # lomas lejanas y la arboleda en silueta (alta en las puntas, baja atrás del banco)
    a = np.array(img)
    loma = 213 + 4 * np.sin(xx / 60.0 + 1) + 2 * np.sin(xx / 21.0)
    a[(yy >= loma) & (yy <= HORIZONTE)] = cu.c("#3b3a68")
    img = Image.fromarray(a, "RGBA")
    noche_v = t4("#1d2040", "#232748", "#2b3058", "#3a4070")
    cs = []
    for x in range(-8, W + 12, 7):
        centro = abs(x - 240) / 240.0
        tope = 216 - 50 * centro ** 1.6 + rng.uniform(-5, 5)
        if 190 < x < 296:
            tope = max(tope, 217)
        y = tope
        while y < HORIZONTE + 6:
            cs.append((x + rng.uniform(-2, 2), y + 6, rng.uniform(6, 9), rng.uniform(5, 7)))
            y += 7
    cu.manchon(img, sorted(cs, key=lambda q: q[1]), noche_v, None, grano=0.25, sem=3, umbr=(-0.1, 0.5, 0.8))
    for x, alto in ((62, 34), (70, 42), (78, 30), (330, 22), (462, 40), (472, 46)):     # unos álamos
        cs = [(x, HORIZONTE - alto + k * 5, 3.5 - (0.8 if k == 0 else 0), 5) for k in range(alto // 5 + 1)]
        cu.manchon(img, cs, noche_v, None, grano=0.25, sem=x, umbr=(-0.1, 0.5, 0.85))
    # el suelo: pasto a la luz de la luna
    n = 0.6 * cu.ruido(W, H, 22, 51) + 0.4 * cu.ruido(W, H, 6, 52)
    pal = np.array([cu.c("#23384a"), cu.c("#2b4552"), cu.c("#345458"), cu.c("#44685f")], np.uint8)
    a = np.array(img)
    idx = np.digitize(n + (yy - 240) / 160.0 * -1, (0.36, 0.52, 0.72))
    a[HORIZONTE:] = pal[idx[HORIZONTE:]]
    img = Image.fromarray(a, "RGBA")
    for x in range(0, W, 3):
        if rng.random() < 0.7:
            cu.P(img, x, HORIZONTE - 1, cu.c("#44685f"))
            cu.P(img, x + 1, HORIZONTE, cu.c("#5a8068"))
    for _ in range(260):
        x, y = rng.randint(1, W - 3), rng.randint(HORIZONTE + 3, H - 1)
        if rng.random() < 0.55:
            cu.P(img, x, y, cu.c("#1f3044"))
            cu.P(img, x + 1, y - 1, cu.c("#1f3044"))
            cu.P(img, x + 2, y, cu.c("#5a8068"))
        else:
            cu.P(img, x, y, cu.c("#5a8068"))
            cu.P(img, x, y - 1, cu.c("#6f9a78"))
    for _ in range(46):                                     # flores dormidas
        x, y = rng.randint(4, W - 4), rng.randint(HORIZONTE + 6, H - 3)
        col = rng.choice([cu.c("#8a87b8"), cu.c("#c9c6e0"), cu.c("#b89ac0"), cu.c("#d8d0a0")])
        cu.P(img, x, y, col)
        if rng.random() < 0.4:
            cu.P(img, x + 1, y, col)
            cu.P(img, x, y + 1, cu.c("#345458"))
    # la casa de retiros a lo lejos, con una ventana prendida
    hx0, hy0, hx1, hy1 = CASA_NOCHE
    cq = capa()
    dc = ImageDraw.Draw(cq)
    R(dc, hx0, hy0 + 10, hx1, hy1, N2)
    dc.polygon([(hx0 - 4, hy0 + 10), (hx0 + 8, hy0), (hx1 - 8, hy0), (hx1 + 4, hy0 + 10)], fill=h("#4a3550"))
    for y in range(hy0 + 2, hy0 + 10, 3):                   # las tejas, apenas
        for x in range(hx0 + 2 + (y % 2) * 3, hx1, 6):
            P(dc, [(x, y), (x + 1, y)], h("#5c4260"))
    R(dc, hx0 + 8, hy0, hx1 - 8, hy0 + 1, h("#7a5a78"))
    R(dc, hx0 + 60, hy0 - 6, hx0 + 64, hy0, h("#4a3550"))   # chimenea
    R(dc, hx0, hy0 + 11, hx1, hy0 + 13, N1)
    for x in range(hx0 + 6, hx1, 14):
        R(dc, x, hy0 + 14, x + 1, hy1, N3)
        P(dc, [(x, hy0 + 14)], N_LUZ)
    R(dc, hx0 + 20, hy0 + 16, hx0 + 29, hy0 + 25, A1)       # la ventana prendida (400, 206) como en el .gd
    R(dc, hx0 + 20, hy0 + 16, hx0 + 29, hy0 + 17, A2)
    R(dc, hx0 + 22, hy0 + 19, hx0 + 23, hy0 + 25, A3)       # la cortina
    R(dc, hx0 + 24, hy0 + 16, hx0 + 25, hy0 + 25, h("#b9772e"))
    R(dc, hx0 + 20, hy0 + 20, hx0 + 29, hy0 + 20, h("#b9772e"))
    for xv in (hx0 + 48, hx0 + 68):
        R(dc, xv, hy0 + 16, xv + 8, hy0 + 25, N1)
        R(dc, xv + 4, hy0 + 16, xv + 4, hy0 + 25, N2)
        P(dc, [(xv + 1, hy0 + 17), (xv + 2, hy0 + 18)], N3)
    R(dc, hx0 + 36, hy0 + 17, hx0 + 43, hy1, h("#4a3550"))
    P(dc, [(hx0 + 45, hy0 + 18)], A1)                       # el farolito de la puerta
    pegar(img, contornear(cq, N_TINTA))
    tenir(img, [(hx0 + 18, hy1 + 2), (hx0 + 31, hy1 + 2), (hx0 + 27, hy1 + 13), (hx0 + 6, hy1 + 13)], A1, 0.26)
    tenir(img, [(hx0 + 17, hy0 + 13), (hx0 + 32, hy0 + 13), (hx0 + 32, hy0 + 15), (hx0 + 17, hy0 + 15)], A1, 0.3)
    tenir(img, [(hx0 + 43, hy0 + 16), (hx0 + 48, hy0 + 16), (hx0 + 48, hy0 + 21), (hx0 + 43, hy0 + 21)], A1, 0.22)
    for i in range(7):                                      # humito de la chimenea
        cu.P(img, hx0 + 62 + (i // 2) % 2 + i // 3, hy0 - 8 - i * 2, cu.c("#5a5a8a"))
    # un caminito claro hacia la casa
    for i in range(34):
        x, y = 290 + i * 3, 262 - int(i * 0.9)
        for dx in range(3 + (34 - i) // 8):
            if (x + dx + y) % 3:
                cu.P(img, x + dx, y, cu.c("#4a5a68"))
    # sombra del banco
    bx0, by0, bx1, by1 = BANCO
    tenir(img, [(bx0 + 3, by1), (bx1 + 4, by1), (bx1 + 10, by1 + 4), (bx0 + 9, by1 + 4)], N0, 0.45)
    # un árbol grande que enmarca a la izquierda, y una rama arriba a la derecha
    cq = cu.capa()
    cu.rect(cq, 4, 150, 10, 240, cu.c("#1d2040"))
    cu.rect(cq, 4, 150, 4, 240, cu.c("#2b3058"))
    pegar(img, cq)
    cs = cu.copa(2, 142, 34, 26, rng, 14)
    cu.manchon(img, cs, noche_v, None, grano=0.25, sem=8, umbr=(-0.05, 0.5, 0.82))
    cs = [(478 - i * 7 + rng.uniform(-2, 2), 4 + i * 1.5 + rng.uniform(-2, 3), 8, 6) for i in range(8)]
    cu.manchon(img, cs, noche_v, None, grano=0.25, sem=9, umbr=(-0.05, 0.5, 0.82))
    # pasto alto en silueta al pie de la pantalla
    for x in range(0, W, 2):
        alto = rng.randint(2, 8) if not (196 < x < 300) else rng.randint(1, 4)
        for j in range(alto):
            cu.P(img, x + (1 if j > alto - 2 and x % 4 == 0 else 0), 269 - j, cu.c("#1f3044"))
        if x % 14 == 0:
            cu.P(img, x, 268 - alto, cu.c("#8a87b8"))
    # luciérnagas (algunas ya pintadas; el sprite `luciernaga.png` es para sumar otras que se muevan)
    puestas = 0
    while puestas < 20:
        x, y = rng.randint(8, W - 8), rng.randint(176, 264)
        if (196 < x < 300 and y < 256) or (hx0 - 6 < x < hx1 + 6 and y < hy1 + 4) or y < 200 and 60 < x < 420:
            continue
        puestas += 1
        pegar(img, sprite_luciernaga().crop((0, 0, 5, 5)), (x - 2, y - 2))
    return img


def sprite_luciernaga():
    """Hoja de 2 cuadros de 5x5: prendida y apagándose."""
    hoja = capa(10, 5)
    d = ImageDraw.Draw(hoja)
    P(d, [(2, 2)], h("#fbf8c0"))
    P(d, [(1, 2), (3, 2), (2, 1), (2, 3)], h("#c8d860"))
    P(d, [(7, 2)], h("#c8d860"))
    return hoja


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    rena = personaje("rena", "rena_quieta_abajo.png")
    rena_arriba = personaje("rena", "rena_quieta_arriba.png")
    oco_arriba = personaje("oco", "oco_quieto_arriba.png")
    duna = personaje("duna", "duna_quieta_derecha.png")
    duna_olfatea = personaje("duna", "duna_olfatea_derecha.png")
    duna_sentada = personaje("duna", "duna_sentada_abajo.png")
    ramita, ramita_rota = sprite_ramita(False), sprite_ramita(True)
    ramita.save(SALIDA / "ramita_entera.png")
    ramita_rota.save(SALIDA / "ramita_rota.png")
    pato = sprite_pato()
    pato.save(SALIDA / "pato.png")
    sprite_luciernaga().save(SALIDA / "luciernaga.png")

    escenas = {}
    for nombre in ("galeria", "parque", "arboleda"):
        fondo, capas = armar_sala(nombre)
        fondo.save(SALIDA / f"{nombre}_fondo.png")
        for c in capas:
            c["img"].save(SALIDA / "capas" / f"{c['nombre']}.png")
        cosas = [(ramita if k else ramita_rota, (x, y + 3)) for k, (x, y) in enumerate(SALAS[nombre]["ramitas"])]
        if nombre == "galeria":
            cosas += [(rena, (40, 112)), (duna, (72, 150))]
        elif nombre == "parque":
            cosas += [(duna, (160, 160))]
        else:
            cosas += [(rena, (360, 112)), (duna_olfatea, (396, 236))]
            for k in range(3):
                cosas.append((pato.crop((0, 0, 12, 10)), (PATOS[0] - 14 + k * 12, PATOS[1] + 6 + (k % 2) * 3)))
        escenas[nombre] = armar_escena(fondo, capas, cosas)

    noche = armar_noche()
    noche.save(SALIDA / "noche_fondo.png")
    banco, esq = recortar(capa_banco())
    banco.save(SALIDA / "capas" / "noche_banco.png")
    for tipo in ("normal", "chica", "elegida", "completa"):
        sprite_estrella(tipo).save(SALIDA / f"estrella_{tipo}.png")
    barra, aguja = sprites_patadita()
    barra.save(SALIDA / "patadita_barra.png")
    aguja.save(SALIDA / "patadita_aguja.png")
    (SALIDA / "capas" / "posiciones.json").write_text(json.dumps(CAJAS, indent=1, ensure_ascii=False) + "\n")

    # la noche armada: Oco y Rena sentados de espaldas (falta ese sprite: acá, el parado de la cadera para arriba)
    escena = noche.copy()
    pegar(escena, oco_arriba.crop((0, 0, 24, 32)), (228 - 12, 203))
    pegar(escena, rena_arriba.crop((0, 0, 24, 32)), (250 - 12, 203))
    pegar(escena, banco, esq)
    poner(escena, duna_sentada, (278, 252))
    d = ImageDraw.Draw(escena)
    cruz = [ESTRELLAS[i] for i in (7, 8, 9, 10, 11)]
    for a, b in ((0, 1), (1, 2), (3, 1), (1, 4)):
        d.line([cruz[a], cruz[b]], fill=A2)
    for i, (x, y) in enumerate(ESTRELLAS[:16]):
        tipo = "completa" if 7 <= i <= 11 else ("elegida" if i == 2 else "normal")
        pegar(escena, sprite_estrella(tipo), (x - 5, y - 5))
    escenas["noche"] = escena

    margen = 8
    prev = Image.new("RGBA", (ANCHO * 2 + margen * 3, ALTO * 2 + margen * 3), h("#fff1c1"))
    for k, nombre in enumerate(("galeria", "parque", "arboleda", "noche")):
        prev.paste(escenas[nombre], (margen + (k % 2) * (ANCHO + margen), margen + (k // 2) * (ALTO + margen)))
    prev.save(SALIDA / "preview_retiro.png")
    if "--sueltas" in sys.argv:                             # para mirar de cerca al pulir
        for nombre, e in escenas.items():
            e.resize((ANCHO * 2, ALTO * 2), Image.NEAREST).save(Path(sys.argv[sys.argv.index("--sueltas") + 1])
                                                                / f"{nombre}_x2.png")
    print("Listo:", SALIDA)


if __name__ == "__main__":
    main()
