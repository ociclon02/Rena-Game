#!/usr/bin/env python3
"""Duna -- retratos de diálogo 64x64, semi-realistas.

Se regeneran junto con los sprites:  python3 arte/fuentes/duna.py
(o sólo los retratos:               python3 arte/fuentes/duna_retratos.py)

Cómo están hechos
-----------------
A diferencia de los sprites (grillas de letras), acá cada mancha de pelo es un
POLÍGONO con coordenadas en píxeles del retrato (0..64, con decimales). Las
coordenadas salen de medir las fotos de `arte/referencias/duna/` sobre una
grilla de 64x64: `duna_sentada_frente.jpg` espejada (para que mire a la derecha)
da la cabeza en 3/4, y `duna_cara_lengua.jpg` la boca abierta y la oreja caída.

Cada polígono se rasteriza SIN antialiasing (un píxel se pinta si la forma le
cubre más de la mitad) con un color plano de la paleta; el volumen se hace
apilando tonos, y al final se agregan a mano los píxeles sueltos (ojos, brillo
de la nariz, motas del hocico, bigotes) y el contorno de 1 px en la silueta.

Los retratos usan más tonos por color que los sprites (4-5) para poder modelar
el hocico largo y el pelo, siempre con la paleta cálida de la guía de estilo.
"""
from pathlib import Path
from PIL import Image, ImageDraw

TAM = 64
SUPER = 8          # supermuestreo para decidir la cobertura de cada píxel

PALETA = {
    # contorno
    "o": "#2e1f1f", "O": "#4a2f2a",
    # manto negro (negro violáceo cálido), de más oscuro a brillo
    "k0": "#261a22", "k1": "#372832", "k2": "#4a3a46", "k3": "#66535f", "k4": "#8a7480",
    # fuego
    "f0": "#6b3e2e", "f1": "#9c5b3a", "f2": "#c08050", "f3": "#d99a62", "f4": "#ecbb88",
    # blanco cálido (crema), de sombra a luz
    "w0": "#a88c7c", "w1": "#cfb49a", "w2": "#eadcc6", "w3": "#fff8e8",
    # rosas: manchita del hocico, lengua, boca por dentro
    "p0": "#5a2430", "p1": "#a8434a", "p2": "#d9706f", "p3": "#f09a98", "p4": "#f7c0b6",
    # oreja por dentro (rosa grisáceo, tibio)
    "e0": "#6e4a4e", "e1": "#99706c", "e2": "#c09688", "e3": "#dbb7a2",
    # collar y chapita
    "v0": "#2b4a3a", "v1": "#3f6b4a", "v2": "#6f9a5a",
    "s0": "#6f6468", "s1": "#a89c98", "s2": "#e4ddd0",
    # ojos ámbar
    "a0": "#5a3020", "a1": "#a8602c", "a2": "#dc8f38", "a3": "#f2c14e",
    # nariz
    "n0": "#1c1318", "n1": "#2e1f26", "n2": "#55434e", "n3": "#8a7480",
}
RGBA = {c: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c, v in PALETA.items()}
OSCUROS = {"k0", "k1", "k2", "k3", "n0", "n1", "n2", "o", "p0", "v0", "e0"}


def forma(pts):
    """Polígono (coordenadas de retrato) -> conjunto de píxeles que cubre."""
    m = Image.new("L", (TAM * SUPER, TAM * SUPER), 0)
    ImageDraw.Draw(m).polygon([(x * SUPER, y * SUPER) for x, y in pts], fill=255)
    m = m.resize((TAM, TAM), Image.BOX)
    return {(x, y) for y in range(TAM) for x in range(TAM) if m.getpixel((x, y)) >= 128}


def elipse(cx, cy, rx, ry):
    return {(x, y) for y in range(TAM) for x in range(TAM)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}


class Lienzo:
    def __init__(self):
        self.px = {}

    def pinta(self, pts, c, dentro=None):
        """Rellena un polígono (o un conjunto de píxeles ya hecho). Con `dentro`,
        sólo donde ya hay esa máscara: así una mancha nunca se sale de la cabeza."""
        f = pts if isinstance(pts, (set, frozenset)) else forma(pts)
        if dentro is not None:
            f = f & dentro
        for p in f:
            self.px[p] = c
        return f

    def puntos(self, c, *pts):
        for p in pts:
            self.px[p] = c

    def fila(self, c, y, x0, x1):
        for x in range(x0, x1 + 1):
            self.px[(x, y)] = c

    def solo_sobre(self, c, sobre, *pts):
        """Pinta píxeles sueltos sólo si debajo hay alguno de los colores `sobre`."""
        for p in pts:
            if self.px.get(p) in sobre:
                self.px[p] = c

    def contorno(self):
        """1 px por FUERA de la silueta: marrón casi negro junto al manto oscuro
        y un marrón un poco más claro junto a las zonas claras (selout)."""
        nuevo = {}
        for (x, y), c in self.px.items():
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in self.px or not (0 <= q[0] < TAM and 0 <= q[1] < TAM):
                    continue
                if nuevo.get(q) != "o":
                    nuevo[q] = "o" if c in OSCUROS else "O"
        self.px.update(nuevo)

    def imagen(self):
        img = Image.new("RGBA", (TAM, TAM), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if 0 <= x < TAM and 0 <= y < TAM:
                img.putpixel((x, y), RGBA[c])
        return img


# ======================================================================
#  CUELLO, COLLAR Y HOMBROS
# ======================================================================
def cuerpo(L):
    # cuello y hombros: base negra
    L.pinta([(21.5, 29), (20.3, 36), (20, 42), (20.8, 47), (22, 51.5), (19.5, 56), (16.8, 60.5),
             (15, 64), (51.5, 64), (49.5, 58.5), (47.8, 54), (46, 50), (30, 44)], "k1")
    # melena del cuello: mechones algo más claros, en diagonal
    L.pinta([(21, 37), (22.5, 38), (23.5, 44), (22.5, 44)], "k2")
    L.pinta([(20.8, 43), (22, 46), (23.5, 51), (22.2, 50)], "k2")
    L.puntos("k3", (21, 39), (22, 41), (21, 45), (22, 48), (23, 47))
    L.puntos("f0", (23, 40), (23, 42), (22, 44), (23, 45))
    # fuego del costado de la garganta
    L.pinta([(24.3, 42), (27.5, 47.5), (29, 51), (30, 55), (32, 59.5), (28.5, 58.5), (25.8, 55),
             (24.3, 50), (23.6, 45)], "f1")
    L.pinta([(25, 45.5), (27.5, 49), (28.8, 53.5), (30.5, 58.5), (28.5, 57.3), (26.3, 53.5),
             (25, 49.5)], "f2")
    # garganta blanca
    gar = L.pinta([(27.5, 47.5), (33, 49.5), (40, 50.5), (45, 51), (45, 53.5), (42.5, 57), (38, 59.5),
                   (33, 60), (30.5, 57.5), (29, 53)], "w2")
    L.pinta([(31, 51.5), (37, 52.5), (41, 53), (39.5, 56.5), (35, 58.5), (32, 56.5)], "w3", gar)
    L.pinta([(27.5, 47.5), (33, 49.5), (40, 50.5), (45, 51), (45, 52), (39, 51.8), (33, 51), (29, 49.7)],
            "w1", gar)                                    # sombra que tira la mandíbula
    L.solo_sobre("w2", {"w3"}, (33, 53), (36, 55), (39, 54), (34, 57))
    L.solo_sobre("w1", {"w2"}, (31, 55), (32, 58), (41, 56), (38, 58))
    # lado lejano del cuello
    L.pinta([(44.5, 51.5), (46, 50.5), (47.8, 54), (48.6, 57.5), (45.8, 58.5), (43.5, 57)], "f1")
    L.pinta([(45, 52), (46, 51.5), (47.3, 54.5), (47, 57), (45.3, 56.8)], "f2")

    # pecho por debajo del collar: bandas negra y fuego alrededor de la mancha blanca
    L.pinta([(20.5, 57.5), (24.5, 59.5), (28.5, 62), (31, 64), (22, 64), (17.5, 62.5)], "f1")
    L.pinta([(20.8, 59), (24, 60.5), (27.5, 63), (28.5, 64), (23, 64), (19, 62)], "f2")
    L.pinta([(15.5, 63), (17.5, 61), (20, 63), (20.5, 64), (15, 64)], "k2")
    L.pinta([(35, 61.5), (38.5, 61.2), (39.3, 64), (34.5, 64)], "w2")
    L.pinta([(36, 62.2), (38, 62), (38.4, 64), (35.8, 64)], "w3")
    L.pinta([(41, 61.5), (45, 60), (49.5, 59), (51.3, 64), (42, 64)], "f1")
    L.pinta([(43, 62), (46.5, 60.8), (49, 60.5), (50.2, 64), (44, 64)], "f2")
    L.pinta([(39, 61), (41.5, 61.5), (42.6, 64), (39.4, 64)], "k0")
    L.pinta([(28.5, 61), (34.8, 61.6), (34.4, 64), (31, 64)], "k0")

    # collar verde
    arriba = [(22.2, 49.5), (24.5, 53.5), (28, 56.8), (33, 58.8), (38.5, 58.4), (43.5, 55.8), (47.5, 51.8)]
    abajo = [(x + (0.6 if x > 40 else 0), y + 2.9) for x, y in reversed(arriba)]
    col = L.pinta(arriba + abajo, "v1")
    L.pinta([(x, y + 2.0) for x, y in arriba] + abajo, "v0", col)
    L.pinta([(24.5, 53.5), (28, 56.8), (33, 58.8), (37, 58.6), (37, 59.5), (33, 59.7), (27.6, 57.8),
             (24.2, 54.6)], "v2", col)
    # chapita plateada, larga, colgando
    L.pinta([(30, 60.5), (32, 60.5), (32, 64), (30, 64)], "s1")
    L.fila("s0", 60, 30, 31)
    for y in range(61, 64):
        L.puntos("s2", (30, y))
    L.puntos("s0", (31, 63))


# ======================================================================
#  OREJAS
# ======================================================================
def oreja_lejana(L):
    o = L.pinta([(41, 19), (41.6, 15), (43.2, 11), (45.4, 7), (47.8, 3.9), (50.2, 2.1), (51.9, 2.9),
                 (52.8, 6), (53.3, 11), (53.5, 16), (53.1, 21), (52.2, 24.8), (50.5, 26.5), (46.5, 23),
                 (43.5, 21)], "k1")
    L.pinta([(44.6, 13), (46.4, 8.8), (48.6, 5.6), (50.6, 4.6), (51.6, 8), (52.2, 14), (52.2, 20),
             (51.4, 24), (49.5, 23.5), (47.2, 20.6), (45.4, 18), (44.4, 15.6)], "e2", o)
    L.pinta([(47.5, 9), (49.5, 6.5), (50.8, 6.8), (51.2, 12), (49.5, 12.5), (48, 12.5)], "e3", o)
    # pelo fuego del borde interno
    L.pinta([(43.4, 13.5), (45, 9.6), (47.4, 6.2), (48.8, 5.6), (47.2, 9.6), (46.2, 13.6), (46.4, 17.4),
             (47.8, 20.8), (46.2, 20.6), (44.2, 17.6)], "f2", o)
    L.pinta([(44.2, 13.5), (45.6, 10), (47, 8), (46.2, 11.5), (45.4, 15), (45.6, 18), (44.6, 16.5)],
            "f3", o)
    # hueco del oído
    L.pinta([(48.4, 14), (50.6, 13), (51.4, 17), (51, 22), (49.4, 21.4), (48.2, 18)], "e1", o)
    L.pinta([(49.2, 16), (50.6, 15.5), (50.8, 20.5), (49.6, 20)], "e0", o)
    L.pinta([(49.8, 22.4), (51.6, 21.5), (52.2, 24), (51, 25.8), (49.6, 24.6)], "f1", o)
    L.puntos("k2", (48, 3), (47, 4), (46, 5))                  # luz en el filo de la punta


def oreja_cercana(L):
    o = L.pinta([(12, 4.6), (10.7, 6.4), (11.1, 10), (12.4, 14.5), (13.9, 19), (15.2, 23), (16.4, 26.6),
                 (18.4, 29.2), (21, 30.8), (25, 29), (29, 23), (29.5, 19.5), (27.2, 16.4), (24.2, 13.4),
                 (20.6, 9.8), (16.5, 6.4)], "k1")
    L.pinta([(12.8, 7.4), (13, 11), (14.2, 15.5), (15.6, 20), (17, 24), (19, 27.2), (22, 27), (24.6, 23.5),
             (25.8, 19.5), (23.6, 16), (20.6, 12.6), (17, 9.4), (14.4, 7.4)], "e2", o)
    L.pinta([(13.6, 8.6), (15, 8.4), (18, 11), (20.5, 14), (19.5, 16), (17.5, 16.5), (15.4, 15.5),
             (14.2, 12)], "e3", o)
    # pelo fuego del borde interno (el que da hacia la cabeza)
    L.pinta([(16.6, 8), (20.8, 11.2), (24.4, 14.8), (27.2, 18.4), (28, 21.4), (26, 24.2), (25, 20.4),
             (22.6, 16.8), (19.6, 13.2), (16.4, 10)], "f2", o)
    L.pinta([(18.5, 10.2), (21.5, 12.6), (24.5, 16), (26.6, 19), (26.8, 21.5), (25.6, 19.6), (23, 16),
             (20, 12.6)], "f3", o)
    # hueco del oído y pliegues
    L.pinta([(19.4, 17.4), (22, 19), (23.6, 22), (22.8, 25.8), (20.4, 24.8), (19.2, 21)], "e1", o)
    L.pinta([(20.4, 19.4), (22, 20.4), (22.8, 23), (22, 25), (20.8, 23.6)], "e0", o)
    L.pinta([(16, 21), (17.2, 21.4), (18.6, 25), (17.6, 25.4)], "e1", o)
    # mechón fuego de la base
    L.pinta([(16.2, 23.6), (17.8, 24.6), (19.8, 27), (22, 29.6), (20.5, 30.4), (18.4, 28.8), (16.8, 26.4)],
            "f1", o)
    L.pinta([(17.4, 25.6), (19.4, 27.6), (20.6, 29.2), (19, 28.4)], "f2", o)
    L.puntos("k2", (13, 5), (14, 6), (16, 7), (17, 8))        # luz en el filo de arriba


def oreja_caida(L):
    """La oreja cercana doblada hacia el costado, como en duna_cara_lengua.jpg."""
    o = L.pinta([(29.5, 19.5), (26, 16.8), (21.5, 15.2), (16, 15), (10.5, 16.2), (6, 18.4), (3, 21.4),
                 (2.6, 23), (5.5, 23.2), (9.5, 22.6), (12.8, 23.6), (14.8, 26.4), (17.4, 29),
                 (21, 30.8), (25, 29), (29, 23)], "k1")
    # cara interna (pelo fuego claro) de la parte doblada
    L.pinta([(26.5, 18.4), (21.5, 16.4), (16, 16.2), (11, 17.2), (7.6, 19), (9, 21.4), (13, 21.4),
             (17.5, 21.6), (22, 22.6), (25.5, 22.4)], "f2", o)
    L.pinta([(22, 17.4), (16.5, 17.2), (12, 18), (10.2, 19.4), (13.5, 19.8), (18, 19.6), (22.5, 19.8)],
            "f3", o)
    L.pinta([(18.5, 17.6), (14, 17.8), (12.6, 18.6), (16, 18.8)], "f4", o)
    # pliegue rosado de abajo, hacia la base
    L.pinta([(13.6, 22.2), (18, 22.2), (22, 23.2), (23.4, 25.4), (21.6, 28.4), (18.6, 28.2), (16, 26.2)],
            "e2", o)
    L.pinta([(17, 23.6), (20.5, 24), (21.6, 25.6), (20.4, 27.4), (18.4, 26.6)], "e1", o)
    L.pinta([(18.6, 24.6), (20.4, 25), (20, 26.6)], "e0", o)
    L.puntos("k2", (17, 14), (18, 14), (19, 14), (12, 15), (13, 15))


# ======================================================================
#  CABEZA (3/4, mirando a la derecha)
# ======================================================================
# Perfil de la cabeza: frente plana, hocico largo que se afina, nariz grande.
_CRANEO = [(27, 19.6), (30, 18.6), (35, 18), (40, 18.2), (43, 19), (47, 21.5), (50, 24.5),
           (51.3, 28), (51.3, 31.5), (50.6, 34), (51.2, 35.6), (52.6, 37.4), (53.8, 40), (53.8, 43.6)]
_MEJILLA = [(31, 50), (28, 49), (25.6, 46), (24.2, 41), (23, 36), (21.6, 31), (21.2, 27), (23, 23),
            (25, 20.6)]
_MENTON_CERRADO = [(53, 46), (53.2, 48), (52.2, 49.8), (49, 50.4), (44, 50.8), (39, 50.6), (35, 49.8)]
_MENTON_ABIERTO = [(53, 46), (53, 47.4), (50.5, 48.2), (44, 49), (38, 48.6), (34, 47.6)]


def cabeza(L, boca="cerrada"):
    menton = _MENTON_CERRADO if boca == "cerrada" else _MENTON_ABIERTO
    cab = L.pinta(_CRANEO + menton + _MEJILLA, "k1")

    # --- manto negro: volumen ---
    L.pinta([(27, 20.8), (31, 19.6), (36, 19.2), (39, 19.6), (38.6, 21), (33, 21.2), (29, 22.6)], "k2", cab)
    L.pinta([(29.5, 20.4), (33, 19.8), (36, 19.8), (33.5, 20.6)], "k3", cab)          # brillo de la frente
    L.pinta([(42.6, 19.6), (46, 21.6), (48.6, 24), (47, 23.6), (44.5, 21.6)], "k2", cab)
    L.pinta([(22.4, 27), (24, 24), (25.4, 24.4), (24.2, 28), (23.6, 32), (22.4, 31)], "k2", cab)  # sien
    # cuencas de los ojos, lo más oscuro de la cara
    L.pinta([(30.4, 27.4), (33, 26.6), (36.6, 27.4), (38, 30), (36.6, 32.4), (32.4, 32.2), (30.4, 30)], "k0", cab)
    L.pinta([(45.4, 26.4), (48, 25.8), (50.6, 27), (51, 30), (49, 31), (46.2, 30.4)], "k0", cab)
    # antifaz: pelo negro entrecano debajo del ojo
    L.pinta([(26, 31.2), (30, 32), (34, 33.6), (38, 33.6), (40.6, 32.4), (41.6, 33.6), (38.5, 35),
             (34, 35.2), (29.5, 33.6)], "k2", cab)

    # --- cachete y mandíbula color fuego ---
    cach = L.pinta([(23.2, 32.6), (26, 33), (29, 33.8), (32.4, 35.8), (36, 36.4), (39.6, 35.6),
                    (42.4, 34.2), (44.4, 35.4), (45, 39), (44.4, 43), (44, 47.4), (38, 47.4), (35, 49.9),
                    (31, 50), (28, 49), (25.6, 46), (24.2, 41), (23, 36)], "f2", cab)
    L.pinta([(28.5, 36), (33, 37.4), (37.5, 37.6), (41.5, 36.4), (43.4, 37.4), (43.4, 41.5), (41, 44),
             (36, 44.6), (31.5, 43.4), (28.6, 40)], "f3", cach)
    L.pinta([(33, 38.6), (37, 38), (41, 38), (42.6, 39), (41.4, 40.2), (38, 40.2), (36, 41.6),
             (34, 40.8)], "f4", cach)
    # mechones: el pelo del cachete corre hacia atrás y abajo
    L.solo_sobre("f3", {"f4"}, (35, 39), (39, 39), (33, 38), (42, 38))
    L.solo_sobre("f4", {"f3"}, (32, 40), (38, 41), (40, 41), (34, 42), (31, 38), (37, 37))
    L.solo_sobre("f2", {"f3"}, (30, 39), (31, 41), (33, 43), (36, 43), (39, 43), (29, 38), (41, 42))
    L.solo_sobre("f3", {"f2"}, (27, 38), (27, 41), (28, 43), (30, 45), (33, 45), (37, 46), (40, 46),
                 (29, 35), (27, 35))
    L.solo_sobre("f1", {"f2"}, (27, 44), (29, 47), (32, 48), (26, 40))
    L.pinta([(23.2, 32.6), (26, 33), (25.6, 37), (26.4, 42), (28.4, 46.6), (31.4, 49.2), (31, 50),
             (28, 49), (25.6, 46), (24.2, 41), (23, 36)], "f1", cach)                 # sombra de atrás
    L.pinta([(29, 46.4), (33, 46.6), (35, 48), (35, 49.9), (31, 50), (29.4, 48.6)], "f1", cach)
    # borde del antifaz sobre el fuego: transición más oscura
    L.pinta([(26, 33), (29, 33.8), (32.4, 35.8), (36, 36.4), (39.6, 35.6), (42.4, 34.2), (43, 35.2),
             (39.8, 36.6), (36, 37.4), (32, 36.8), (28.6, 34.8)], "f1", cach)

    # --- raya blanca: finita, nace corrida a un lado y se abre en el hocico ---
    L.pinta([(39.5, 19.4), (40.6, 19.4), (41.2, 23.5), (42.4, 27.6), (44.6, 30.8), (47.5, 32.8),
             (44.2, 34.4), (42.2, 31.6), (40.8, 28), (40, 24)], "w2", cab)
    L.pinta([(41.6, 28.4), (43.6, 31.2), (45.8, 32.8), (44.4, 33.4), (42.6, 31.4)], "w3", cab)
    L.puntos("w1", (40, 20), (40, 22))                       # arriba la raya es rala
    L.puntos("k3", (40, 19), (39, 21))

    # --- hocico blanco ---
    hoc = L.pinta([(43.8, 34), (46, 32.6), (50.6, 33.8), (51.2, 35.6), (52.6, 37.4), (53.8, 40),
                   (53.8, 47), (53.2, 48.4), (52.2, 49.9), (44.4, 50.8), (43.4, 47), (44.4, 43),
                   (45, 39), (44.4, 35.4)], "w2", cab)
    L.pinta([(45.5, 33.6), (49.5, 33.8), (51, 36), (48.5, 37.6), (45.6, 37.6)], "w3", hoc)
    L.pinta([(44.6, 39), (46, 39), (45.6, 43.6), (46.4, 46.4), (44, 47.4), (44.4, 43)], "w1", hoc)
    # manchita rosada arriba de la nariz
    L.pinta(elipse(48, 36.6, 1.7, 1.1), "p4", hoc)
    L.puntos("p3", (48, 37))

    # --- "cejas" fuego: gotas inclinadas ---
    L.pinta([(34.4, 22.4), (36.2, 21.8), (37.9, 23.2), (38.9, 25.4), (38.7, 27.4), (37, 26.9),
             (35.2, 25.3), (34.2, 23.7)], "f2", cab)
    L.puntos("f3", (35, 22), (36, 23), (37, 24))
    L.puntos("f1", (38, 26), (37, 26))
    L.pinta([(42.6, 22.3), (44.2, 21.4), (46.2, 22), (46.9, 23.6), (45.8, 25), (44.2, 24.9),
             (43, 23.9)], "f2", cab)
    L.puntos("f3", (44, 22), (45, 22))
    L.puntos("f1", (45, 24))
    return cab


def ojos(L, sonrie=False):
    """Ojos chicos y almendrados, ámbar con borde oscuro; el cercano muestra
    un poquito de blanco en el lagrimal. Nada de ojos redondos de dibujito.
    Con `sonrie`, el párpado de abajo sube un píxel (el cachete empuja)."""
    # --- ojo cercano ---
    L.fila("n0", 27, 32, 35)                                   # párpado de arriba
    L.puntos("n0", (31, 28), (36, 28), (31, 29), (37, 29))
    L.puntos("a1", (32, 28), (32, 29))                         # iris: ámbar oscuro en el borde
    L.puntos("a3", (33, 28))                                   # ámbar claro donde le da la luz
    L.puntos("a2", (33, 29), (35, 28), (35, 29))
    L.puntos("n0", (34, 28), (34, 29))                         # pupila
    L.puntos("w2", (36, 29))                                   # blanco del ojo, en el lagrimal
    if sonrie:
        L.fila("n0", 30, 32, 36)
        L.puntos("k3", (33, 31), (34, 31), (35, 31))           # borde claro del párpado inferior
    else:
        L.puntos("n0", (32, 30), (36, 30))
        L.puntos("a1", (33, 30), (34, 30), (35, 30))
        L.fila("n0", 31, 33, 35)
        L.puntos("k3", (34, 32), (35, 32), (36, 31))
    # --- ojo lejano (más angosto por la perspectiva) ---
    L.fila("n0", 27, 47, 49)
    L.puntos("n0", (46, 28), (50, 28), (46, 29), (50, 29))
    L.puntos("a3", (47, 28))
    L.puntos("a1", (47, 29))
    L.puntos("a2", (49, 28), (49, 29))
    L.puntos("n0", (48, 28), (48, 29))
    L.fila("n0", 30, 47, 49)
    L.puntos("k3", (47, 31), (48, 31))


def nariz(L):
    n = L.pinta([(44.8, 38.8), (47, 37.7), (51, 37.5), (53, 38.4), (54, 41), (53.8, 44), (51.6, 45.8),
                 (48, 45.5), (45.4, 44.2), (44.4, 41.6)], "n1")
    L.pinta([(46, 39), (48, 38.4), (51, 38.4), (52.4, 39.4), (50, 40), (47, 40.2)], "n2", n)
    L.puntos("n3", (48, 38), (49, 38), (50, 38))               # brillo húmedo
    L.pinta([(46.4, 41.6), (48.6, 41.4), (49.2, 43), (47.6, 43.8), (46.2, 43)], "n0", n)   # narina
    L.puntos("n0", (52, 42), (52, 43), (53, 42), (50, 44), (50, 45))
    L.puntos("n2", (45, 41), (45, 42))


def motas(L):
    """Moteado del hocico y puntos de los bigotes."""
    L.solo_sobre("k4", {"w1", "w2"}, (45, 40), (46, 43), (45, 45))
    L.solo_sobre("w0", {"w1", "w2"}, (46, 41), (44, 44), (46, 46))
    L.solo_sobre("p4", {"w1", "w2"}, (45, 38))
    L.solo_sobre("f1", {"f2", "f3", "f4"}, (42, 42), (40, 44), (43, 45), (41, 46), (38, 44))
    L.solo_sobre("k2", {"f2", "f3", "f4", "f1"}, (43, 43), (41, 44))


def boca_cerrada(L):
    # labios negros: del frente hacia atrás, con la comisura larga que "sonríe"
    L.pinta([(33.4, 45.6), (35.6, 46.6), (38.6, 47.3), (43.6, 47.2), (46.4, 46.6), (49.4, 46.4),
             (51, 47.4), (47, 48.6), (42, 49.3), (37.6, 49.5), (35, 48.9), (33.2, 47)], "n1")
    L.pinta([(36, 47.4), (43, 47.8), (47, 47.4), (46, 48.4), (41, 48.8), (37, 48.6)], "n0")
    L.puntos("n0", (33, 45), (33, 46), (34, 46), (32, 44))      # la comisura sube
    L.puntos("k3", (37, 47), (38, 47), (39, 47), (40, 47))     # brillo del labio
    # belfo y mentón: blanco agrisado
    L.fila("w1", 48, 49, 52)
    L.fila("w1", 49, 45, 52)
    L.fila("w0", 50, 40, 50)
    L.puntos("k4", (48, 47), (49, 47), (50, 47), (47, 49), (45, 50))
    L.puntos("w2", (51, 47), (52, 47), (51, 48), (52, 48))
    L.fila("k1", 50, 35, 39)
    L.puntos("k2", (50, 46), (51, 46), (52, 46))


def boca_abierta(L):
    """Jadeando: boca ancha, labios y mandíbula negros a la vista, lengua larga."""
    # interior oscuro
    L.pinta([(32.6, 45.4), (36, 47), (42, 48), (48, 47.8), (51.6, 47.4), (52, 51), (49, 55),
             (43, 55), (37.5, 52), (33.6, 48)], "p0")
    # mandíbula: pelo fuego por fuera y mentón claro
    man = L.pinta([(32.4, 46), (34, 49.4), (37, 53), (41.6, 56.2), (46.4, 57.6), (50, 57), (51.8, 55),
                   (52, 52.6), (50, 53.4), (45, 53.4), (40.4, 51.6), (36, 48.4)], "f1")
    L.pinta([(34.6, 49), (37.4, 52.4), (41.8, 55.2), (45, 56.2), (44, 54.4), (40, 52.6), (36.6, 49.8)],
            "f2", man)
    L.pinta([(45, 55), (50, 54.6), (51.6, 54), (51.4, 55.4), (50, 56.8), (46.4, 57.4)], "w1", man)
    L.pinta([(46.4, 56.4), (50, 56), (50, 57), (46.4, 57.6)], "w0", man)
    # labio inferior negro
    L.pinta([(32.6, 45.6), (36, 48.2), (40.4, 51.4), (45, 53.2), (50, 53.2), (52, 52.2), (52, 53.4),
             (50, 54.6), (45, 54.8), (40, 53), (35.6, 49.8), (32.8, 47)], "n1")
    # labio superior negro, con la comisura tirada hacia atrás y arriba
    L.pinta([(31.6, 43.6), (33.4, 45.2), (36, 46.6), (42, 47.4), (48, 47), (51.4, 46.4), (52.6, 47.2),
             (51, 48.4), (47.6, 48.6), (42, 49), (36, 48.2), (33, 46.8)], "n1")
    L.puntos("k3", (37, 47), (38, 47), (39, 47))
    L.puntos("w2", (52, 47), (53, 47))
    L.puntos("w1", (49, 48), (50, 48), (51, 48))
    # colmillo de abajo, apenas
    L.puntos("w2", (41, 51))
    L.puntos("w1", (42, 51))
    # lengua: sale por adelante y cuelga
    len_ = L.pinta([(41.5, 49.6), (46, 49.2), (50.5, 49), (52.6, 50.4), (53.2, 53.6), (53, 57),
                    (51.8, 59.8), (49.6, 60.8), (47.4, 60), (46.2, 57.6), (45.6, 54.4), (44, 52)], "p3")
    L.pinta([(47, 50.4), (50.4, 50.2), (52, 51.6), (52.2, 55), (51.2, 58), (50, 58.8), (49.4, 56),
             (48.4, 52.6)], "p4", len_)
    L.pinta([(41.5, 49.6), (46, 49.2), (50.5, 49), (51, 50), (46.4, 50.4), (43.4, 51.2)], "p2", len_)
    L.pinta([(45.6, 54.4), (46.6, 54), (47.2, 57.6), (48.6, 59.8), (47.4, 60), (46.2, 57.6)], "p2", len_)
    L.solo_sobre("p3", {"p4"}, (49, 52), (49, 53), (49, 54), (50, 55), (50, 56), (50, 57))   # surco
    L.solo_sobre("p2", {"p3"}, (49, 60), (50, 60), (51, 59), (52, 58), (52, 57))


# ======================================================================
#  RETRATOS
# ======================================================================
def retrato_curiosa():
    """Boca cerrada, orejas bien paradas, mirada atenta (duna_sentada_frente.jpg)."""
    L = Lienzo()
    cuerpo(L)
    oreja_lejana(L)
    oreja_cercana(L)
    cabeza(L, "cerrada")
    boca_cerrada(L)
    nariz(L)
    motas(L)
    ojos(L)
    L.contorno()
    return L.imagen()


def retrato_contenta():
    """Jadeando con la lengua afuera y una oreja caída (duna_cara_lengua.jpg)."""
    L = Lienzo()
    cuerpo(L)
    oreja_lejana(L)
    oreja_caida(L)
    cabeza(L, "abierta")
    boca_abierta(L)
    nariz(L)
    motas(L)
    ojos(L, sonrie=True)
    L.contorno()
    return L.imagen()


RETRATOS = {"contenta": retrato_contenta, "curiosa": retrato_curiosa}


if __name__ == "__main__":
    salida = Path(__file__).resolve().parent.parent / "personajes" / "duna"
    for n, f in RETRATOS.items():
        f().save(salida / f"duna_retrato_{n}.png")
        print("ok", salida / f"duna_retrato_{n}.png")
