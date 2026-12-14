#!/usr/bin/env python3
"""Rena -- retratos de diálogo 96x96, CALCADOS de sus fotos (v3).

Se regeneran junto con los sprites:  python3 arte/fuentes/rena.py
(o sólo los retratos:               python3 arte/fuentes/rena_retratos.py)
Guías para calcar/corregir:         python3 arte/fuentes/rena_retratos.py --guias <carpeta>

Por qué así
-----------
Las v1 y v2 dibujaban la cara con polígonos inventados y salía "una pelirroja
cualquiera". El parecido está en relaciones chiquitas (separación de los ojos,
forma de párpados y cejas, largo de la nariz, labios, mandíbula) que no
sobreviven a reconstruirlas de memoria. Acá la geometría sale de la foto:

1. CALCO. `calcar()` endereza `juntos_abrazo_cocina_media_sonrisa.jpg` (rota
   -6 grados, escala y lleva el punto medio de los ojos a (48, 40)) y la
   reduce por área a 96x96. Todo lo que sigue está en esas coordenadas.
2. PIEL. `tonos_piel()` aplana la luminancia de la foto (sin los rasgos) y la
   corta en 3 tonos planos: el sombreado es el real, pero sin poros ni brillos.
   Encima van, a mano, las sombras de las cuencas y de la nariz (`SOMBRAS`),
   la mandíbula (`MANDIBULA`) y las luces (`LUCES`).
3. RASGOS. Ojos, cejas, nariz y boca son SELLOS (grillas de letras, un
   carácter por píxel) puestos en las coordenadas leídas de la foto con una
   grilla de 1 px de retrato (`--guias`). Se corrigen de a un píxel.
4. EXPRESIONES. Risa y enojada se calcaron igual de
   `juntos_sonrisa_nariz_fruncida.jpg` y `juntos_enojada_trompita.jpg`,
   alineadas por los ojos con la base (`DONANTES`), y sólo se trasplantan
   cejas, ojos, nariz y boca. Sorpresa, "¿qué?" y emocionada se pintan a mano
   a partir de los rasgos de la neutral.
5. PELO, ROPA Y ACCESORIOS no salen de la foto (ahí está despeinada y
   abrazada): se pintan con polígonos y mechones. El pelo cae lacio y pegado
   a la cara, tapando las sienes y las orejas.

Las 6 expresiones comparten la MISMA base (cabeza, pelo, ropa, luz).
Sólo usa Pillow y numpy.
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

N = 96          # lado del retrato
TAM = N
K = 8           # el calco se hace a N*K y después se reduce por área
SS = 4          # supermuestreo de los polígonos
REFS = Path(__file__).resolve().parent.parent / "referencias" / "rena"

PALETA = {
    "o": "#2e1f1f", "O": "#4a2f2a",
    "sA": "#b9745c", "sB": "#dfa283", "sC": "#efbfa3", "sD": "#f6d3b8", "sE": "#fde6d2",
    "pk": "#e6b092", "ru": "#f7c3b0", "ru2": "#f4ae9f",
    "c0": "#74341c", "c1": "#9a4526", "c2": "#c86a34", "c3": "#e59356", "c4": "#f2b07a",
    "b0": "#8a5636", "b1": "#b27a4e", "b2": "#d09a72",
    "e0": "#422a24", "e1": "#7a4a3a", "k": "#2e1f1f", "i0": "#5a3a20", "i1": "#7a5228", "i2": "#a8803e",
    "w": "#fff6ea", "w1": "#ecd6c4", "wh": "#fffdf5",
    "m0": "#9a4a48", "m1": "#cf7672", "m2": "#e39890", "m3": "#f2b4a8",
    "d0": "#5a2430", "d1": "#a8434a", "tw": "#fff8e8", "tS": "#e8d6c0",
    "t0": "#4a3226", "t1": "#5e4030", "t2": "#7a5640", "t3": "#96705a",
    "g0": "#a8742c", "g1": "#f2c14e", "g2": "#fff1c1",
    "a0": "#d49a2e", "a1": "#f2c14e", "a2": "#fbe38e",
    "l0": "#3a2622", "l1": "#5a3a30", "l2": "#8f6048",
}
RGBA = {c: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c, v in PALETA.items()}
OSCUROS = {"c0", "c1", "t0", "t1", "t2", "l0", "l1", "o", "e0", "k"}
PIEL = ["sA", "sB", "sC", "sD", "sE"]


# ---------------------------------------------------------------- calco
def similar(ojo_i, ojo_d, ang, escala, destino):
    """Coeficientes (salida hi-res -> foto) de rotar `ang` grados, escalar y llevar
    el punto medio entre los ojos a `destino` (coordenadas del retrato)."""
    S = escala * K
    mx, my = (ojo_i[0] + ojo_d[0]) / 2, (ojo_i[1] + ojo_d[1]) / 2
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    dx, dy = destino[0] * K, destino[1] * K
    return (c / S, -s / S, mx - (c * dx - s * dy) / S, s / S, c / S, my - (s * dx + c * dy) / S)


@lru_cache(maxsize=None)
def calcar(nombre, coefs):
    """Foto -> (hi-res N*K, reducida por área N x N como float RGB)."""
    im = Image.open(REFS / nombre).convert("RGB")
    esc = math.hypot(coefs[0], coefs[3])          # px de foto por px hi-res
    if esc > 1:
        im = im.filter(ImageFilter.GaussianBlur(0.45 * esc))
    hi = im.transform((N * K, N * K), Image.AFFINE, coefs, resample=Image.BICUBIC)
    return hi, np.asarray(hi.resize((N, N), Image.BOX)).astype(float)


def lum(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def desenfocar(a, sigma):
    r = max(1, int(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.pad(a, r, mode="edge")
    a = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 1, a)


# ---------------------------------------------------------------- formas
def forma(pts):
    m = Image.new("L", (N * SS, N * SS), 0)
    ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
    a = np.asarray(m.resize((N, N), Image.BOX))
    return {(int(x), int(y)) for y, x in zip(*np.nonzero(a >= 128))}


def elipse(cx, cy, rx, ry):
    return {(x, y) for y in range(N) for x in range(N)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}


def trazo(pts, ancho=1.0):
    m = Image.new("L", (N * SS, N * SS), 0)
    ImageDraw.Draw(m).line([(x * SS, y * SS) for x, y in pts], fill=255,
                           width=max(1, round(ancho * SS)), joint="curve")
    a = np.asarray(m.resize((N, N), Image.BOX))
    return {(int(x), int(y)) for y, x in zip(*np.nonzero(a >= 110))}


def mascara(conj):
    m = np.zeros((N, N), bool)
    for x, y in conj:
        if 0 <= x < N and 0 <= y < N:
            m[y, x] = True
    return m


class Lienzo:
    def __init__(self):
        self.px = {}

    def pinta(self, pts, c, dentro=None):
        f = pts if isinstance(pts, (set, frozenset)) else forma(pts)
        if dentro is not None:
            f = f & dentro
        for q in f:
            self.px[q] = c
        return f

    def mechon(self, pts, c, ancho=1.0, dentro=None):
        return self.pinta(trazo(pts, ancho), c, dentro)

    def puntos(self, c, *pts):
        for p in pts:
            self.px[p] = c

    def contorno(self):
        nuevo = {}
        for (x, y), c in self.px.items():
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in self.px or not (0 <= q[0] < N and 0 <= q[1] < N):
                    continue
                if nuevo.get(q) != "o":
                    nuevo[q] = "o" if c in OSCUROS else "O"
        self.px.update(nuevo)

    def imagen(self):
        img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if 0 <= x < N and 0 <= y < N:
                img.putpixel((x, y), RGBA[c])
        return img


LETRAS = {
    "L": "e0", "l": "e1", "W": "w", "w": "w1", "H": "wh", "K": "k", "D": "i0", "I": "i1", "i": "i2",
    "a": "sA", "b": "sB", "c": "sC", "d": "sD", "e": "sE", "r": "ru", "R": "ru2", "p": "pk",
    "B": "b0", "n": "b1", "m": "b2",
    "M": "m0", "u": "m1", "o": "m2", "h": "m3", "X": "d0", "x": "d1", "T": "tw", "t": "tS",
}


def sello(L, x, y, *filas):
    for j, f in enumerate(filas):
        for i, ch in enumerate(f.replace(" ", "")):
            if ch != ".":
                L.px[(x + i, y + j)] = LETRAS[ch]


# ---------------------------------------------------------------- la base calcada
# (foto, ojo izquierdo de la imagen, ojo derecho) en píxeles de la foto original
BASE = ("juntos_abrazo_cocina_media_sonrisa.jpg", similar((385, 1280), (625, 1265), -6.0, 0.070, (48, 40)))


def _por_los_ojos(nombre, ojo_i, ojo_d):
    """Alinea otra foto con la base: mismos ojos (centro en (47.95, 40.2), 16.5 px entre pupilas)."""
    d = math.hypot(ojo_d[0] - ojo_i[0], ojo_d[1] - ojo_i[1])
    ang = math.degrees(math.atan2(ojo_d[1] - ojo_i[1], ojo_d[0] - ojo_i[0]))
    return nombre, similar(ojo_i, ojo_d, ang, 16.5 / d, (47.95, 40.2))


DONANTES = {
    "risa": _por_los_ojos("juntos_sonrisa_nariz_fruncida.jpg", (487, 1363), (662, 1352)),
    "enojada": _por_los_ojos("juntos_enojada_trompita.jpg", (270, 932), (690, 975)),
}

CARA = [(36, 18.5), (42, 17.2), (50, 17), (56, 18), (60, 21), (61.8, 26), (62.4, 33), (62.7, 42), (63.4, 50),
        (63.2, 56), (61, 62), (57, 66.5), (52.5, 69.3), (47.5, 69.6), (42.5, 68.2), (37.5, 65.6), (33, 61),
        (29.6, 55), (27.2, 48), (26.4, 40), (26.6, 32), (28.5, 25), (32, 20.5)]
# zonas de rasgos que NO deben teñir el sombreado de la piel (se rellenan con la piel de alrededor)
RASGOS = [
    [(30, 35.5), (33, 32.5), (38, 31), (45, 31.3), (47, 34), (44, 34.6), (38, 33.8), (33, 35), (31, 36.5)],   # ceja izq
    [(51, 34.5), (53, 32.2), (58, 32), (61.5, 34), (61, 35.5), (57, 34.5), (53, 35)],                          # ceja der
    [(33.5, 40.5), (36, 38), (40, 37.5), (44, 39), (45.5, 41), (42, 42.5), (37, 42.5)],                        # ojo izq
    [(52, 40.5), (54, 38.3), (58, 38), (61, 39.5), (61.5, 41), (58, 42.3), (54, 42)],                          # ojo der
    [(47, 47), (52.5, 46.6), (53, 48.6), (47.5, 48.8)],                                                        # narina
    [(40.5, 55), (44, 53.6), (49, 52.6), (53.5, 52.7), (59, 54), (58, 56.5), (54, 58.2), (49, 58.6), (44, 57.2)],  # boca
]
MANDIBULA = [
    [(26, 49), (31, 49.6), (33.4, 55.5), (37, 60.6), (41.5, 64.6), (40, 68), (31, 62), (28, 56)],
    [(66, 49), (61.6, 49.6), (60.6, 56), (58.4, 61), (55, 64.6), (57, 68), (62, 62), (65, 56)],
]
LUCES = [
    [(39, 22), (46, 20.6), (50, 23.5), (48, 28.5), (40, 29), (37, 26)],        # frente
    [(48, 62.6), (51.6, 62.6), (51.6, 64.4), (48, 64.4)],                      # mentón
]
# sombras suaves leídas de la foto: cuencas de los ojos y el plano lejano de la nariz
SOMBRAS = [
    [(42, 35), (46.5, 34.4), (47.6, 38), (46.6, 41.6), (44.6, 41.2), (44, 38), (40, 36.4)],
    [(52.4, 35), (60, 35), (63, 38), (63, 42.6), (58, 43.2), (53, 42.4), (51.6, 39)],
    [(51.6, 36), (53.4, 36), (55, 43), (56, 46.6), (53.2, 46.6), (52.4, 43)],
    [(45.4, 42), (46.6, 42), (46, 45), (45, 45)],
]
UMBRALES_PCT = (5, 27)        # percentiles de luminancia: sB | sC | sD  (la luz sE se pone a mano)


@lru_cache(maxsize=None)
def tonos_piel():
    """Mapa N x N de índices 1..3 (sB, sC, sD): el sombreado real de la foto, aplanado."""
    _, rgb = calcar(*BASE)
    Y = lum(rgb)
    w = np.ones((N, N))
    for z in RASGOS:
        w[mascara(forma(z))] = 0
    cara = mascara(forma(CARA))
    w[~cara] = 0
    Yf = desenfocar(Y * w, 1.6) / np.maximum(desenfocar(w, 1.6), 1e-3)
    Yf = desenfocar(Yf, 0.7)
    q = np.percentile(Yf[cara], UMBRALES_PCT)
    return np.digitize(Yf, q) + 1, Yf


def cara(L):
    idx, _ = tonos_piel()
    f = forma(CARA)
    for (x, y) in f:
        L.px[(x, y)] = PIEL[idx[y, x]]
    for z in MANDIBULA + SOMBRAS:
        for p in forma(z) & f:
            if L.px[p] == "sD":
                L.px[p] = "sC"
    for z in LUCES:
        for p in forma(z) & f:
            if L.px[p] == "sD":
                L.px[p] = "sE"
    return f




# ---------------------------------------------------------------- pelo, cuerpo
PELO_FUERA_IZQ = [(47, 8.3), (41, 8.6), (35, 10), (29.5, 13), (25, 17.5), (22, 23.5), (20.5, 31), (20, 40),
                  (19.8, 50), (19.2, 60), (18, 70), (16.5, 80), (15, 90), (14.5, 97)]
PELO_FUERA_DER = [(47, 8.3), (53, 8.6), (58.5, 10), (63.4, 13), (67.5, 17.5), (70.5, 23.5), (71.8, 31), (72, 40),
                  (72.2, 50), (72.8, 60), (74, 70), (75.5, 80), (77, 90), (77.5, 97)]
PELO_DENTRO_IZQ = [(47.5, 17), (44, 18.5), (40, 21), (36.5, 24.5), (33.5, 29), (31, 34.5), (29.2, 40),
                   (28.2, 46), (28.8, 51), (30, 55), (32.2, 59.5), (33.6, 63.2), (33.4, 66), (32.4, 72), (31.4, 80),
                   (30.4, 90), (30, 97)]
PELO_DENTRO_DER = [(47.5, 17), (51, 18.5), (55, 21), (58, 24.5), (60.2, 29), (61.4, 34.5), (62, 40),
                   (62.4, 46), (62.6, 51), (62.2, 55), (61, 59.5), (60.4, 63), (61, 68), (62, 74), (63, 80),
                   (64, 90), (64.6, 97)]


def pelo_atras(L):
    L.pinta(PELO_FUERA_IZQ + PELO_FUERA_DER[::-1], "c0")


def cuerpo(L):
    # cuello y escote
    L.pinta([(34.5, 60), (35, 72), (33.5, 78), (29, 82), (40, 88), (48, 89.5), (56, 88), (67, 82), (62, 78),
             (60, 72), (60.5, 60)], "sC")
    L.pinta([(34.5, 60), (35, 69), (39, 71.6), (44, 74), (50, 74.6), (55, 73.4), (60, 69.6), (60.5, 60)], "sB")
    L.mechon([(47, 70.5), (52, 70.2), (56, 68.6)], "sA", 1.0)
    L.pinta([(41, 76.5), (47, 78), (54, 76.5), (56, 81), (48, 84), (40, 81)], "sD")
    # remera marrón, cuello redondo
    rem = L.pinta([(30, 80.5), (24, 82), (14, 85.5), (6, 90), (1, 97), (95, 97), (90, 90), (82, 85.5), (72, 82),
                   (66, 80.5), (62, 84), (55, 87.5), (48, 88.6), (41, 87.5), (34, 84)], "t1")
    L.pinta([(24, 82.6), (14, 86), (7, 90), (12, 90), (22, 86)], "t2", rem)
    L.pinta([(72, 82.6), (82, 86), (89, 90), (84, 90), (74, 86)], "t2", rem)
    L.mechon([(30, 81), (34, 84.6), (41, 88), (48, 89.2), (55, 88), (62, 84.6), (66, 81)], "t2", 1.0, rem)
    L.pinta([(1, 97), (4, 93), (30, 93), (48, 95), (66, 93), (92, 93), (95, 97)], "t0", rem)


def pelo_adelante(L):
    izq = L.pinta(PELO_FUERA_IZQ + PELO_DENTRO_IZQ[::-1], "c2")
    der = L.pinta(PELO_FUERA_DER + PELO_DENTRO_DER[::-1], "c2")
    for lado, s, dentro, fuera in ((izq, 1, PELO_DENTRO_IZQ, PELO_FUERA_IZQ), (der, -1, PELO_DENTRO_DER, PELO_FUERA_DER)):
        def P(pts, s=s):        # el lado derecho es el izquierdo espejado respecto de la raya y,
            # como es el lado lejano (3/4), hasta 2.2 px más angosto
            return [(x if s == 1 else 95 - x - 2.2 * min(1.0, (47.5 - x) / 15), y) for x, y in pts]
        # sombra pegada a la cara y al borde de afuera
        L.mechon(dentro, "c1", 1.6, lado)
        L.mechon(fuera[5:], "c1", 2.2, lado)
        # mechones oscuros que bajan
        L.mechon(P([(40, 11), (33, 15), (28, 21.5), (25.4, 30), (24.4, 40), (24, 52), (23.4, 64), (22.4, 76),
                    (21.4, 97)]), "c1", 1.0, lado)
        L.mechon(P([(27, 44), (26.4, 54), (27.4, 62), (28, 72), (27, 84), (26, 97)]), "c1", 1.0, lado)
        L.mechon(P([(44, 10.4), (38.6, 11.6), (33, 14.6), (29.6, 18)]), "c1", 1.0, lado)
        L.mechon(P([(45.6, 14), (41, 16), (36, 19.6), (32.4, 24), (29.6, 30), (27.6, 37)]), "c1", 1.0, lado)
        L.mechon(P([(22.6, 30), (21.6, 44), (21.2, 58), (20, 72), (18.4, 86), (17.6, 97)]), "c1", 1.0, lado)
        L.mechon(P([(25, 66), (24.4, 78), (23, 97)]), "c1", 1.0, lado)
        # brillos
        L.mechon(P([(43, 11.6), (37, 13), (32, 16.5), (28.6, 21.5)]), "c3", 1.7, lado)
        L.mechon(P([(40, 12.2), (35, 14.4)]), "c4", 0.9, lado)
        L.mechon(P([(25.6, 36), (25.2, 46), (25, 56)]), "c3", 1.0, lado)
        L.mechon(P([(30, 66), (29.6, 76), (28.6, 90)]), "c3", 1.0, lado)
    L.mechon([(47.5, 8.6), (47.3, 13), (47.5, 17.4)], "c0", 1.0)


def aros(L):
    for (x, y), c in {(25, 57): "g1", (26, 57): "g2", (24, 58): "g1", (27, 58): "g1", (24, 59): "g1",
                      (27, 59): "g0", (24, 60): "g1", (27, 60): "g0", (25, 61): "g0", (26, 61): "g0",
                      (25, 58): "c0", (26, 58): "c0", (25, 59): "c0", (26, 59): "c0", (25, 60): "c0", (26, 60): "c0",
                      (64, 57): "g2", (63, 58): "g1", (65, 58): "g1", (63, 59): "g1", (65, 59): "g0",
                      (63, 60): "g0", (65, 60): "g0", (64, 61): "g0",
                      (64, 58): "c0", (64, 59): "c0", (64, 60): "c0"}.items():
        L.px[(x, y)] = c


def collares(L):
    corta = [(35, 74), (36, 75), (37, 76), (38, 77), (39, 77), (40, 78), (41, 78), (42, 79), (43, 79), (44, 79),
             (45, 80), (46, 80), (47, 80), (48, 80), (49, 80), (50, 80), (51, 79), (52, 79), (53, 79), (54, 78),
             (55, 78), (56, 77), (57, 77), (58, 76), (59, 75), (60, 74)]
    for i, p in enumerate(corta):
        L.puntos("g1" if i % 2 == 0 else "g0", p)
    L.puntos("g1", (47, 81), (46, 82), (47, 82), (48, 82), (47, 83), (47, 84))
    L.puntos("g2", (47, 82))
    L.puntos("g0", (47, 84))
    larga = [(34, 78), (35, 80), (36, 82), (37, 83), (38, 84), (39, 85), (40, 86), (41, 87), (42, 88), (43, 89),
             (44, 90), (45, 91), (62, 78), (61, 80), (60, 82), (59, 83), (58, 84), (57, 85), (56, 86), (55, 87),
             (54, 88), (53, 89), (52, 90), (51, 91)]
    for i, p in enumerate(larga):
        L.puntos("g1" if i % 2 == 0 else "g0", p)
    L.puntos("g1", (46, 92), (50, 92), (47, 92), (49, 92), (48, 92), (47, 93), (48, 93), (49, 93), (47, 94), (48, 94),
             (49, 94), (48, 95))
    L.puntos("g2", (47, 93), (48, 93))
    L.puntos("g0", (49, 94), (48, 95), (46, 92), (50, 92))


def anteojos(L):
    for cx in (38.3, 56.7):
        marco = elipse(cx, 10.6, 6.2, 3.6)
        L.pinta(marco, "a1")
        L.pinta(elipse(cx, 11.6, 6.2, 3.0), "a0", marco)
        L.pinta(elipse(cx, 9.6, 5.8, 2.8), "a2", marco)
        L.pinta(elipse(cx, 10.6, 5.6, 3.0), "a1", marco)
        lente = L.pinta(elipse(cx, 10.6, 4.8, 2.3), "l1")
        L.pinta(elipse(cx + 0.8, 11.4, 4.8, 2.3), "l0", lente)
        L.pinta(trazo([(cx - 3.2, 10.8), (cx - 0.6, 9.2)], 0.9), "l2", lente)
    L.pinta([(44, 9.4), (51, 9.4), (51, 11), (44, 11)], "a1")
    L.pinta([(44.4, 9.4), (50.6, 9.4), (50.6, 10), (44.4, 10)], "a2")
    L.mechon([(32.6, 11.6), (29, 14), (26, 17.6)], "a1", 1.2)
    L.mechon([(62.4, 11.6), (64.8, 14), (67.2, 17.6)], "a1", 1.2)
    L.puntos("a0", (26, 17), (27, 16), (66, 17), (65, 16))


# ---------------------------------------------------------------- rasgos
#  Todos calcados: las posiciones salen de leer la foto alineada con una grilla de 1 px de retrato
#  (ver `guias()`); cada sello es una grilla de letras, así se corrige de a un píxel.
def rubor_y_pecas(L, fuerte=False):
    r = elipse(34.5, 46.6, 3.4 if fuerte else 3.0, 2.0 if fuerte else 1.6) | elipse(59.4, 46.8, 2.4, 2.0 if fuerte else 1.5)
    for p in r:
        if L.px.get(p) in ("sD", "sC", "sE"):
            L.px[p] = "ru"
    if fuerte:
        for p in elipse(34.5, 46.8, 2.0, 1.0) | elipse(59.4, 47, 1.5, 1.0):
            if L.px.get(p) == "ru":
                L.px[p] = "ru2"
    for p in ((36, 44), (39, 45), (42, 43), (47, 42), (51, 44), (57, 44), (40, 48)):
        if L.px.get(p) in ("sD", "sE", "sC", "ru"):
            L.px[p] = "pk"


def nariz(L, fruncida=False):
    L.mechon([(49.6, 36), (49.7, 41)], "sE", 1.0)                      # luz del caballete
    sello(L, 45, 44,
          ". . . . . . . . . . . .",
          "b . . . e e e . . . b .",
          "b . . . e e . . . . b .",
          "a c . a l l a c . a b .",
          ". b b b b b b b b . . .")
    L.puntos("g1", (55, 48))                                            # arito de la nariz
    L.puntos("g2", (56, 47))
    if fruncida:
        L.puntos("sB", (46, 38), (47, 39), (51, 39), (52, 38), (48, 37), (49, 37), (50, 37))
        L.puntos("sC", (47, 41), (51, 41), (44, 46), (56, 45))


# --- neutral (foto base: juntos_abrazo_cocina_media_sonrisa.jpg)
def cejas_neutral(L, dy=0):
    sello(L, 31, 32 + dy,
          ". . . . . . B B B B B B B . .",
          ". . . B B B n n n n n . B B B",
          ". n B . . . . . . . . . . . .",
          "m . . . . . . . . . . . . . .")
    sello(L, 52, 32 + dy,
          ". . . B B B B . . .",
          "n B B n n . . B B .",
          ". . . . . . . . . n")


def ojo_izq_neutral(L, brillo=False):
    sello(L, 34, 37,
          ". . . b b b b b b b . .",
          ". . . L L L L L L . . .",
          ". . L w H K K D w L . .",
          ". L w W I K K I W w l .",
          ". . . b b b b b b . . .")
    if brillo:
        L.puntos("wh", (41, 40), (37, 41), (38, 41), (43, 41))
        L.puntos("i2", (40, 40))


def ojo_der_neutral(L, brillo=False):
    sello(L, 52, 37,
          ". . b b b b b b . .",
          ". . L L L L L L . .",
          ". L w H K D w w L .",
          ". l W I K I W w l L",
          ". . b b b b b b . .")
    if brillo:
        L.puntos("wh", (57, 40), (54, 41), (58, 41), (59, 41))


def boca_neutral(L):
    sello(L, 40, 53,
          ". . . . . . . . u u u . u u u . . . . .",
          ". b . . . u u u u o o u o o u u u u a .",
          ". . a M M M M M M M M M M M M M M M . .",
          ". b . . u o o o h h h h h o o o u . . .",
          ". . . . . . u o o o o o o o u . . . . .",
          ". . . . . . . . c c c c c . . . . . . .")


# --- risa (calcada de juntos_sonrisa_nariz_fruncida.jpg): cejas bajas y rectas, ojos achinados,
#     nariz fruncida, sonrisa ancha con dientes
def cejas_risa(L):
    sello(L, 31, 33,
          ". . . . . B B B B B B B B . .",
          ". . B B B n n n n . . . . B B",
          "m n . . . . . . . . . . . . .")
    sello(L, 52, 33,
          ". . . . B B B B B . . .",
          ". B B B n n . . . B B .",
          "n . . . . . . . . . . n")


def ojos_risa(L):
    sello(L, 34, 38,
          ". . . . b b b b b . . .",
          ". . . L L L L L L . . .",
          ". L L w H K K D w L l .",
          ". . . a b b b b a . . .")
    sello(L, 52, 38,
          ". . . b b b b . . .",
          ". . L L L L L L . .",
          ". L w H K D w L L .",
          ". . a b b b b a . .")


def boca_risa(L):
    sello(L, 39, 53,
          ". . . . . . u u u u u u u u u u u . . . . .",
          ". . . u u u u T T T T T T T T T u u u u . .",
          ". a M X X T T T T T T T T T T T T X X M a .",
          ". . . M X x t t T T T T T T t t x X M . . .",
          ". . . . u o o o h h h h h h o o o u . . . .",
          ". . . . . . u o o o o o o o o u . . . . . .",
          ". . . . . . . . c c c c c c . . . . . . . .")


# --- enojada (calcada de juntos_enojada_trompita.jpg): ceño que baja hacia el entrecejo,
#     párpado pesado y recto, trompita apretada con las comisuras hacia abajo y mentón fruncido
def cejas_enojada(L):
    sello(L, 32, 34,
          ". B B B B . . . . . . . . . .",
          "n . . . B B B B B . . . . . .",
          ". . . . . . . . B B B B B . .",
          ". . . . . . . . . . . . B B .")
    sello(L, 51, 34,
          ". . . . . B B B B . . .",
          ". . . B B . . . . B B .",
          ". B B B . . . . . . . n",
          "B . . . . . . . . . . .")
    L.puntos("sB", (48, 35), (48, 36), (50, 36), (50, 37))
    L.puntos("sC", (48, 34), (50, 35), (49, 38))


def ojos_enojada(L):
    sello(L, 34, 37,
          ". . b b b b b b b b . .",
          ". . . . . . . . . . . .",
          ". . L L L L L L L L . .",
          ". L w W D K K I W w l .",
          ". . . b b b b b b . . .")
    sello(L, 52, 37,
          ". . b b b b b b . .",
          ". . . . . . . . . .",
          ". L L L L L L L L .",
          ". l W D K I W w L .",
          ". . b b b b b b . .")


def boca_puchero(L):
    sello(L, 41, 51,
          ". . . . . . u u u . u u u . . . . . .",
          ". . . . u u o o u u u o o u u . . . .",
          ". . . M M M M M M M M M M M M M . . .",
          ". . M . . u o o h h h h o o u . M . .",
          ". a . . . . u o o o o o o u . . . a .",
          ". . . . . . . b b b b b b . . . . . .")
    L.puntos("sC", (46, 58), (54, 58), (46, 59), (54, 59), (47, 61), (48, 61), (52, 61), (53, 61))
    for p in forma([(48, 58), (53, 58), (53, 60), (48, 60)]):
        L.px[p] = "sE"


# --- sorpresa (pintada sobre los rasgos de la base): cejas 2 px más arriba, una fila de blanco
#     arriba del iris, boquita en "o"
def ojos_sorpresa(L):
    sello(L, 34, 36,
          ". . . b b b b b b . . .",
          ". . . L L L L L L . . .",
          ". . L W W W W W W L . .",
          ". L w W H K K D W w L .",
          ". L w W I K K I W w l .",
          ". . . b b b b b b . . .")
    sello(L, 52, 36,
          ". . b b b b b b . .",
          ". . L L L L L L . .",
          ". L W W W W W W L .",
          ". L W H K D W w L .",
          ". l W I K I W w l L",
          ". . b b b b b b . .")


def boca_sorpresa(L):
    sello(L, 46, 53,
          ". . u u u u . .",
          ". u T T T T u .",
          ". u X X X X u .",
          ". o X x x X o .",
          ". . o h h o . .",
          ". . . c c . . .")


# --- "¿qué?" (pintada): la ceja cercana bien arriba, la otra baja y recta; boca corrida de lado
def cejas_que(L):
    sello(L, 31, 30,
          ". . . . . . B B B B B B . . .",
          ". . . B B B n n n n . B B B .",
          ". B B . . . . . . . . . . . B",
          "m . . . . . . . . . . . . . .")
    sello(L, 51, 35,
          ". . . . B B B B B B .",
          "n B B B n n . . . . B")


def boca_que(L):
    sello(L, 43, 53,
          ". . . . . . . . u u u u u . . .",
          ". . . . u u u u o o o u u M a .",
          ". . M M M M M M M M M M M . . .",
          ". . . u o o h h h o o u . . . .",
          ". . . . . u o o o u . . . . . .",
          ". . . . . . c c c . . . . . . .")


# --- emocionada (pintada): cejas con la punta de adentro hacia arriba, ojos brillosos y
#     húmedos, sonrisa apretada con las comisuras arriba
def cejas_emocionada(L):
    sello(L, 31, 31,
          ". . . . . . . . . . . . B B B",
          ". . . . . . . . B B B B n . .",
          ". . . . B B B B n n . . . . .",
          ". . B B . . . . . . . . . . .",
          "m n . . . . . . . . . . . . .")
    sello(L, 52, 31,
          "B B . . . . . . . .",
          "n n B B B . . . . .",
          ". . . . . B B B . .",
          ". . . . . . . . B n")


def boca_emocionada(L):
    sello(L, 40, 53,
          ". . . . . . . . u u u . u u u . . . . .",
          ". a M . . u u u u o o u o o u u u M a .",
          ". . . M M M M M M M M M M M M M M . . .",
          ". . . . u o o h h h o h h h o o . . . .",
          ". . . . . . u o o o o o o u . . . . . .",
          ". . . . . . . . c c c c . . . . . . . .")


def sombra_de_pelo(L):
    """La piel que queda justo debajo/al lado del pelo baja un tono."""
    pelo = {p for p, c in L.px.items() if c in ("c0", "c1", "c2", "c3", "c4")}
    for (x, y), c in list(L.px.items()):
        if c in ("sD", "sE") and ((x, y - 1) in pelo or (x - 1, y) in pelo or (x + 1, y) in pelo):
            L.px[(x, y)] = "sC"


# ---------------------------------------------------------------- retratos
def _retrato(rasgos, rubor_fuerte=False, fruncida=False):
    L = Lienzo()
    pelo_atras(L)
    cuerpo(L)
    cara(L)
    rubor_y_pecas(L, rubor_fuerte)
    nariz(L, fruncida)
    rasgos(L)
    pelo_adelante(L)
    sombra_de_pelo(L)
    aros(L)
    collares(L)
    anteojos(L)
    L.contorno()
    return L.imagen()


def retrato_neutral():
    def r(L):
        cejas_neutral(L)
        ojo_izq_neutral(L)
        ojo_der_neutral(L)
        boca_neutral(L)
    return _retrato(r)


def retrato_risa():
    def r(L):
        cejas_risa(L)
        ojos_risa(L)
        boca_risa(L)
    return _retrato(r, rubor_fuerte=True, fruncida=True)


def retrato_sorpresa():
    def r(L):
        cejas_neutral(L, -2)
        ojos_sorpresa(L)
        boca_sorpresa(L)
    return _retrato(r)


def retrato_enojada():
    def r(L):
        cejas_enojada(L)
        ojos_enojada(L)
        boca_puchero(L)
    return _retrato(r, fruncida=True)


def retrato_que():
    def r(L):
        ojo_izq_neutral(L)
        sello(L, 52, 38,
              ". L L L L L L L . .",
              ". L W H K D W w L .",
              ". l W I K I W w l L",
              ". . b b b b b b . .")
        cejas_que(L)
        boca_que(L)
    return _retrato(r)


def retrato_emocionada():
    def r(L):
        cejas_emocionada(L)
        ojo_izq_neutral(L, True)
        ojo_der_neutral(L, True)
        boca_emocionada(L)
    return _retrato(r, rubor_fuerte=True)


RETRATOS = {
    "neutral": retrato_neutral,
    "risa": retrato_risa,
    "sorpresa": retrato_sorpresa,
    "enojada": retrato_enojada,
    "que": retrato_que,
    "emocionada": retrato_emocionada,
}


def guias(carpeta):
    """Vuelca las fotos calcadas con una grilla de 1 px de retrato: de ahí se leen
    las coordenadas de los sellos. (Las guías muestran las fotos enteras: no publicarlas.)"""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    z = 2
    for n, foto in {"base": BASE, **DONANTES}.items():
        hi, rgb = calcar(*foto)
        x0, y0, x1, y1 = 24, 26, 72, 72
        g = hi.crop((x0 * K, y0 * K, x1 * K, y1 * K)).resize(((x1 - x0) * K * z, (y1 - y0) * K * z), Image.LANCZOS)
        d = ImageDraw.Draw(g)
        for i in range(x0, x1):
            d.line([((i - x0) * K * z, 0), ((i - x0) * K * z, g.height)], fill=(255, 255, 0) if i % 4 == 0 else (0, 200, 200))
            if i % 2 == 0:
                d.text(((i - x0) * K * z + 2, 2), str(i), fill=(255, 255, 0))
        for i in range(y0, y1):
            d.line([(0, (i - y0) * K * z), (g.width, (i - y0) * K * z)], fill=(255, 255, 0) if i % 4 == 0 else (0, 200, 200))
            if i % 2 == 0:
                d.text((2, (i - y0) * K * z + 2), str(i), fill=(255, 255, 0))
        g.save(carpeta / f"guia_{n}.png")
        Image.fromarray(rgb.astype(np.uint8)).save(carpeta / f"foto_x1_{n}.png")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--guias":
        guias(sys.argv[2])
        sys.exit(0)
    salida = Path(__file__).resolve().parent.parent / "personajes" / "rena"
    salida.mkdir(parents=True, exist_ok=True)
    for n, f in RETRATOS.items():
        f().save(salida / f"rena_retrato_{n}.png")
        print("ok", salida / f"rena_retrato_{n}.png")
