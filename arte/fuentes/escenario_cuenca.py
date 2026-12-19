#!/usr/bin/env python3
"""Cuenca, el pueblo del sueño -- los dos fondos de `calle.gd` y los arbustos de jazmín.

Regenera todo con:  python3 arte/fuentes/escenario_cuenca.py

Salida (arte/escenarios/sueno/):
  calle_1.png, calle_2.png            fondos 480x270 (la entrada del pueblo / la calle de Susana)
  calle_2_frente.png                  lo que va DELANTE de los personajes en la calle 2 (pilar y hoja
                                      de adelante del portón); opcional, ya está también en calle_2.png
  jazmin_arbusto_cerrado/medio/abierto.png   arbusto 40x32, fondo transparente, ancla = centro de abajo
  preview_cuenca.png, preview_cuenca_x3.png  las dos calles con arbustos, Rena, Duna y lucecitas

Cómo está hecho: no hay tiles. Cada cosa (pasto, tierra, matas, copas, casas) se pinta con funciones
chicas y un azar con semilla fija, así sale siempre igual. Las masas de hojas son "manchones": varios
círculos encimados, cada uno con su luz arriba a la izquierda y su sombra abajo a la derecha, cortados
en 3 o 4 tonos planos (sin degradé). Las flores son sellos de pocos píxeles.

El caminito de tierra es la única franja color arena: va de lado a lado entre y=171 y y=217 más o menos
(los bordes ondulan 1 o 2 px). Rectángulo caminable sugerido: CAMINABLE, más abajo.
"""
from pathlib import Path
import math
import random

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "sueno"
W, H = 480, 270

# Franja de tierra y rectángulo caminable (x, y, ancho, alto) para `limites` de calle.gd.
TIERRA_Y0, TIERRA_Y1 = 171, 217
CAMINABLE = (0, 175, 480, 40)          # pies entre y=175 y y=215
ARBUSTO_Y_ARRIBA, ARBUSTO_Y_ABAJO = 169, 268   # base (ancla) de los arbustos de jazmín
ARBUSTOS_X = {1: [40, 96, 150, 205, 262, 318, 372, 430], 2: [50, 110, 170, 230, 292, 350, 398]}
ARBUSTOS_X_ABAJO = {1: [40, 160, 300, 420], 2: [40, 160, 290, 392]}
X_PORTON = 424                         # calle 2: x del portón de Susana (pilares de 424 a 435)


def c(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def tn(*hs):
    return [c(h) for h in hs]


# ----------------------------------------------------------------------------- paleta
CONT = c("#4a2f2a")          # contorno de cosas construidas (marrón cálido)
CONT_V = c("#2f4d3a")        # contorno de árboles y arbustos (verde muy oscuro, no marrón: ensucia menos)
CONT_M = c("#3f6b4a")        # contorno de las matas de los canteros (más suave todavía)
VERDE = tn("#3f6b4a", "#6f9a5a", "#a8c483", "#cfe09a")
VERDE_J = tn("#2f5a41", "#4a7d4e", "#7fa85e", "#b4cf86")      # jazmín: hoja más oscura y lustrosa
VERDE_C = tn("#5a8a50", "#86b060", "#b4d07c", "#d9e8a0")      # verde claro, de brote
OLIVA = tn("#55783f", "#87a552", "#b7cc74", "#e0e89e")        # algarrobo
LILA = tn("#7c62a8", "#a48ad4", "#c7b3ea", "#ebe0fa")
VIOL = tn("#5a4a96", "#7f70c4", "#a99ce0", "#d6cff4")
CELE = tn("#6f78b8", "#98a2dc", "#c0c8f0", "#e6eafc")
ROSA = tn("#b8507c", "#e284a8", "#f6b8cc", "#fde3e8")
ROSAP = tn("#d9818a", "#f4b6b0", "#fbd6cf", "#fff0ea")        # rosa pálido
MAGE = tn("#9a2f6a", "#cf4f8e", "#ea86b2", "#f8c4da")         # santa rita
ROJO = tn("#8f2f3a", "#cf4a4a", "#ee7d6e", "#f9b9a6")
CORAL = tn("#c2543f", "#ee8a6a", "#f7b79a", "#fde0cc")
NARA = tn("#c96a2a", "#f09a4a", "#f7c07e", "#fde3b8")
AMAR = tn("#c98a2a", "#f2c14e", "#f7d97e", "#fff1c1")
BLAN = tn("#d6c2b4", "#f3e6cf", "#fff8e8", "#ffffff")
TERRA = tn("#a8553a", "#cf7a52", "#e8a070", "#f6c69a")        # tejas, macetas
MADERA = tn("#4a2f2a", "#6b3e2e", "#9c5b3a", "#c98552")
TRONCO = tn("#3a2622", "#5a4038", "#8a6450", "#b08a6a")
PIEDRA = tn("#b89c80", "#d9c2a2", "#efdcc0", "#fbf0dc")
HIERRO = tn("#2e1f1f", "#4a2f2a", "#6b4a40")
VIDRIO = tn("#8a87b8", "#b3b0d8", "#dcd9f0")
LUZV = tn("#f2c14e", "#f7d97e", "#fff1c1")
PASTO = tn("#8bb35a", "#a2c765", "#b9d877", "#d6e896")
TIERRA = tn("#c9a074", "#e6c596", "#f0d7ad", "#f9e8c8")

LETRAS = {"a": 0, "b": 1, "c": 2, "d": 3}
FIJOS = {"y": c("#f2c14e"), "Y": c("#f7d97e"), "k": c("#6b3e2e"), "K": c("#4a2f2a"),
         "w": c("#fff8e8"), "W": c("#ffffff"), "s": c("#e4d2c4"), "g": c("#6f9a5a"),
         "G": c("#3f6b4a"), "p": c("#f4b6b0"), "o": c("#f09a4a")}


# ----------------------------------------------------------------------------- utilidades
def P(img, x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=col)


def capa(w=W, h=H):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pegar(img, lay, x0=0, y0=0):
    """Pega `lay` en (x0, y0) recortando lo que cae afuera."""
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(lay.width, img.width - x0), min(lay.height, img.height - y0)
    if ex <= sx or ey <= sy:
        return
    img.alpha_composite(lay.crop((sx, sy, ex, ey)), (x0 + sx, y0 + sy))


def contornear(lay, col):
    """1 px de contorno por fuera de la silueta (como los personajes)."""
    a = np.array(lay)
    op = a[:, :, 3] > 0
    p = np.pad(op, 1)
    vec = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[vec & ~op] = col
    return Image.fromarray(a, "RGBA")


def sello(img, x, y, filas, tonos=None):
    """Pega una grilla de letras centrada en (x, y). a,b,c,d = tonos[0..3]; el resto, colores fijos."""
    h, w = len(filas), len(filas[0])
    for j, fila in enumerate(filas):
        for i, ch in enumerate(fila):
            if ch == ".":
                continue
            col = tonos[LETRAS[ch]] if ch in LETRAS else FIJOS[ch]
            P(img, x - w // 2 + i, y - h // 2 + j, col)


def ruido(w, h, esc, semilla):
    """Ruido de valor suave entre 0 y 1 (para manchas de pasto y de tierra)."""
    r = np.random.RandomState(semilla)
    g = r.rand(h // esc + 3, w // esc + 3)
    ys, xs = np.arange(h) / esc, np.arange(w) / esc
    yi, xi = ys.astype(int), xs.astype(int)
    fy, fx = (ys - yi)[:, None], (xs - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    d, e = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy


def manchon(img, circ, tonos, borde=None, grano=0.2, sem=0, umbr=(-0.38, 0.2, 0.68)):
    """Masa de hojas (o de flores): círculos/elipses encimados, el último tapa a los anteriores.
    Cada uno se ilumina desde arriba a la izquierda. Devuelve (x0, y0, máscara)."""
    cs = [(q[0], q[1], q[2], q[3] if len(q) > 3 else q[2]) for q in circ]
    x0 = int(math.floor(min(q[0] - q[2] for q in cs))) - 1
    x1 = int(math.ceil(max(q[0] + q[2] for q in cs))) + 1
    y0 = int(math.floor(min(q[1] - q[3] for q in cs))) - 1
    y1 = int(math.ceil(max(q[1] + q[3] for q in cs))) + 1
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    V = np.full(yy.shape, -9.0)
    M = np.zeros(yy.shape, bool)
    for cx, cy, rx, ry in cs:
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        v = (cx - xx) * 0.5 / rx + (cy - yy) * 0.85 / ry
        V[m] = v[m]
        M |= m
    hsh = ((xx * 73856093) ^ (yy * 19349663) ^ (sem * 83492791)) & 1023
    V = V + (hsh / 1023.0 - 0.5) * 2 * grano
    idx = np.minimum(np.digitize(V, umbr), len(tonos) - 1)
    out = np.zeros(yy.shape + (4,), np.uint8)
    out[M] = np.array(tonos, np.uint8)[idx[M]]
    if borde is not None:
        p = np.pad(M, 1)
        dentro = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        out[M & ~dentro] = borde
    pegar(img, Image.fromarray(out, "RGBA"), x0, y0)
    return x0, y0, M


def puntos_en(info, n, R, margen=2, sep=4):
    """Hasta n puntos al azar adentro de un manchón, separados entre sí."""
    x0, y0, M = info
    m = M.copy()
    for _ in range(margen):
        p = np.pad(m, 1)
        m = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:] & m
    ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return []
    cand = list(zip(xs.tolist(), ys.tolist()))
    R.shuffle(cand)
    pts = []
    for x, y in cand:
        if all((x - a) ** 2 + (y - b) ** 2 >= sep * sep for a, b in pts):
            pts.append((x, y))
            if len(pts) >= n:
                break
    return [(x + x0, y + y0) for x, y in pts]


def oscurecer(img, mask, f=(0.80, 0.76, 0.82)):
    """Sombra proyectada: multiplica (tirando a violáceo cálido) los píxeles de la máscara."""
    a = np.array(img).astype(float)
    for k in range(3):
        a[:, :, k][mask] *= f[k]
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def aclarar(img, mask, hacia, t):
    a = np.array(img).astype(float)
    for k in range(3):
        a[:, :, k][mask] += (hacia[k] - a[:, :, k][mask]) * t
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def elipse_mask(cx, cy, rx, ry, sem=0, grano=0.12):
    yy, xx = np.mgrid[0:H, 0:W]
    hsh = (((xx * 73856093) ^ (yy * 19349663) ^ (sem * 83492791)) & 255) / 255.0 - 0.5
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + hsh * grano * 2 <= 1.0


# ----------------------------------------------------------------------------- sellos de flores
S_JAZMIN_G = ["...c...",          # jazmín abierto: 5 pétalos y centro amarillo
              "..ccc..",
              "cc.c.cc",
              "cccyccc",
              "..ccc..",
              ".cb.cb.",
              ".bb.bb."]
S_JAZMIN_M = ["..c..",
              "ccccc",
              ".cyc.",
              "cb.cb"]
S_JAZMIN_CH = [".c.",
               "cyc",
               ".b."]
S_PIMPOLLO = ["c",                 # pimpollo de jazmín: punta blanca, base rosada
              "c",
              "p"]
S_PIMPOLLO2 = ["cc",
               "cb",
               "p."]
S_MARGA = [".c.c.",
           "ccccc",
           ".cyc.",
           "cbcbc",
           ".b.b."]
S_CRUZ = [".c.",
          "cyc",
          ".b."]
S_ROSA = [".cc.",
          "cdbc",
          "cbab",
          ".ba."]
S_ROSA_CH = ["cb",
             "ba"]
S_TULIPAN = ["c.c",
             "cbb",
             "bba",
             ".a."]
S_AMAPOLA = [".cc.",
             "cbKb",
             "bbba",
             ".aa."]
S_GIRASOL = ["..cbc..",
             ".cccbb.",
             "cckkkbb",
             "bckKkba",
             "cbkkkba",
             ".bbbaa.",
             "..bab.."]
S_MALVA = [".c.",
           "cdb",
           ".b."]
S_PENSA = ["cb",
           "ya"]
S_MARIPOSA = ["c.c",
              "bKb",
              "..."]


# ----------------------------------------------------------------------------- plantas
def tallo(img, x, y0, y1, col=None):
    for y in range(int(y1), int(y0) + 1):
        P(img, x, y, col or VERDE[1])


def p_verde(img, x, y, R, tonos=None):
    t = tonos or R.choice([VERDE, VERDE, VERDE_C])
    r = R.uniform(4, 6.5)
    manchon(img, [(x - 3, y - r * 0.6, r * 0.8), (x + 3, y - r * 0.7, r * 0.8), (x, y - r, r)],
            t, CONT_M, sem=R.randint(0, 999))


def p_baja(img, x, y, R, ton):
    """Almohadón rastrero todo florecido (alisos): va de borde del caminito."""
    rx = R.uniform(5, 8)
    manchon(img, [(x, y - 2.2, rx + 1, 3.2)], VERDE, CONT_M, sem=R.randint(0, 999))
    info = manchon(img, [(x - 0.5, y - 3.2, rx, 2.8)], [ton[1], ton[2], ton[3]], None, grano=0.5,
                   sem=R.randint(0, 999), umbr=(-0.3, 0.3))
    for fx, fy in puntos_en(info, int(rx), R, margen=0, sep=2):
        P(img, fx, fy, VERDE[1] if R.random() < 0.5 else ton[3])


def p_macizo(img, x, y, R, ton):
    """Macizo de flores (azaleas, coronas de novia): una masa entera de color con hojitas asomando."""
    r = R.uniform(6, 9)
    manchon(img, [(x - 4, y - r * 0.45, r * 0.8), (x + 4, y - r * 0.45, r * 0.8)], VERDE, CONT_M,
            sem=R.randint(0, 999))
    cs = [(x - r * 0.55, y - r * 0.8, r * 0.62), (x + r * 0.55, y - r * 0.85, r * 0.62), (x, y - r * 1.25, r * 0.7),
          (x, y - r * 0.7, r * 0.6)]
    info = manchon(img, cs, ton, ton[0], grano=0.5, sem=R.randint(0, 999), umbr=(-0.42, 0.05, 0.55))
    for i, (fx, fy) in enumerate(puntos_en(info, int(r), R, margen=1, sep=3)):
        P(img, fx, fy, VERDE[1] if i % 3 == 0 else ton[3])
        if i % 3 == 1:
            P(img, fx + 1, fy + 1, FIJOS["y"])


def p_pensamientos(img, x, y, R, ton):
    rx = R.uniform(5, 7)
    info = manchon(img, [(x, y - 3, rx, 3.6)], VERDE_C, CONT_M, sem=R.randint(0, 999))
    for fx, fy in puntos_en(info, 6, R, margen=1, sep=3):
        sello(img, fx, fy, S_PENSA, ton)


def p_margaritas(img, x, y, R, ton):
    r = R.uniform(5, 7)
    info = manchon(img, [(x - 3, y - r * 0.6, r * 0.75), (x + 3, y - r * 0.6, r * 0.75), (x, y - r, r)],
                   VERDE, CONT_M, sem=R.randint(0, 999))
    for i, (fx, fy) in enumerate(puntos_en(info, 9, R, margen=0, sep=4)):
        sello(img, fx, fy, S_MARGA if i < 6 else S_CRUZ, ton)


def p_hortensia(img, x, y, R, ton):
    r = R.uniform(7, 9)
    manchon(img, [(x - 4, y - r * 0.55, r * 0.75), (x + 4, y - r * 0.6, r * 0.75), (x, y - r, r)],
            VERDE, CONT_M, sem=R.randint(0, 999))
    bolas = [(x - 4 + R.uniform(-1, 1), y - r * 0.75), (x + 4 + R.uniform(-1, 1), y - r * 0.9),
             (x + R.uniform(-1, 1), y - r * 1.5), (x + R.uniform(-2, 2), y - r * 0.35)]
    bolas += [(x - 7, y - r * 0.3), (x + 7, y - r * 0.35)]
    R.shuffle(bolas)
    for bx, by in sorted(bolas[:R.randint(4, 6)], key=lambda b: b[1]):
        manchon(img, [(bx, by, R.uniform(3.4, 4.4))], ton, ton[0], grano=0.42, sem=R.randint(0, 999),
                umbr=(-0.45, 0.1, 0.62))


def p_rosal(img, x, y, R, ton):
    r = R.uniform(6, 8)
    info = manchon(img, [(x - 4, y - r * 0.6, r * 0.7), (x + 4, y - r * 0.6, r * 0.7), (x, y - r, r)],
                   VERDE_J, CONT_M, sem=R.randint(0, 999))
    for i, (fx, fy) in enumerate(puntos_en(info, 10, R, margen=0, sep=4)):
        sello(img, fx, fy, S_ROSA if i < 7 else S_ROSA_CH, ton)


def p_lavanda(img, x, y, R, ton):
    manchon(img, [(x, y - 2.5, 5, 3)], VERDE, CONT_M, sem=R.randint(0, 999))
    for i in range(R.randint(5, 7)):
        sx = int(x + R.randint(-5, 5))
        h = R.randint(7, 11)
        tallo(img, sx, y - 3, y - h + 3, VERDE[0] if i % 2 else VERDE[1])
        for k in range(4):
            P(img, sx, y - h + k, ton[2] if k < 2 else ton[1])
        P(img, sx, y - h - 1, ton[3] if R.random() < 0.5 else ton[2])
        if R.random() < 0.5:
            P(img, sx + 1, y - h + 2, ton[0])


def p_espigas(img, x, y, R, ton):
    """Espigas altas (delfinios, salvias): columnas de 2 px de florcitas."""
    manchon(img, [(x, y - 3, 5.5, 3.5)], VERDE, CONT_M, sem=R.randint(0, 999))
    for i in range(R.randint(2, 4)):
        sx = int(x + R.randint(-5, 5))
        h = R.randint(12, 19)
        tallo(img, sx, y - 3, y - h + 6, VERDE[0])
        for k in range(h - 6):
            yy = y - h + k
            ancho = 1 if k < 2 else 2
            P(img, sx, yy, ton[3] if (k % 3 == 0) else ton[2])
            if ancho == 2:
                P(img, sx + 1, yy, ton[1] if (k % 2) else ton[0])
                if k > 4 and k % 2:
                    P(img, sx - 1, yy, ton[2])


def p_malva(img, x, y, R, ton):
    """Malva real: vara alta con flores redondas a los costados (clásica contra una pared)."""
    manchon(img, [(x, y - 3, 5, 3.5)], VERDE, CONT_M, sem=R.randint(0, 999))
    for i in range(R.randint(1, 2)):
        sx = int(x + R.choice([-3, 0, 3]))
        h = R.randint(18, 26)
        tallo(img, sx, y - 3, y - h, VERDE[0])
        P(img, sx, y - h - 1, VERDE_C[2])
        k, lado = 3, R.choice([-1, 1])
        while k < h - 4:
            sello(img, sx + lado, y - h + k, S_MALVA, ton)
            lado = -lado
            k += 3
        P(img, sx - 2, y - 5, VERDE[2])
        P(img, sx + 2, y - 7, VERDE[2])


def p_girasol(img, x, y, R, ton=None):
    h = R.randint(18, 28)
    tallo(img, x, y - 1, y - h + 3, VERDE[0])
    tallo(img, x + 1, y - 1, y - h + 6, VERDE[1])
    for k, lado in ((h * 0.35, -1), (h * 0.55, 1), (h * 0.2, 1)):
        yy = int(y - k)
        for d in (1, 2, 3):
            P(img, x + lado * d + (1 if lado > 0 else 0), yy - (d > 1), VERDE[2] if d < 3 else VERDE[1])
            P(img, x + lado * d + (1 if lado > 0 else 0), yy + 1 - (d > 1), VERDE[0])
    sello(img, x, y - h, S_GIRASOL, AMAR[0:1] + [c("#f09a2e"), AMAR[1], AMAR[2]])


def p_tulipanes(img, x, y, R, ton):
    for i in range(R.randint(4, 6)):
        sx = int(x + R.randint(-6, 6))
        h = R.randint(6, 9)
        tallo(img, sx, y - 1, y - h + 2, VERDE[1])
        P(img, sx - 1, y - 2, VERDE[2])
        P(img, sx + 1, y - 3, VERDE[0])
        sello(img, sx, y - h, S_TULIPAN, ton)


def p_amapolas(img, x, y, R, ton):
    manchon(img, [(x, y - 2.5, 6, 3)], VERDE_C, CONT_M, sem=R.randint(0, 999))
    for i in range(R.randint(3, 5)):
        sx = int(x + R.randint(-6, 6))
        h = R.randint(6, 10)
        tallo(img, sx, y - 3, y - h + 2, VERDE[1])
        sello(img, sx, y - h, S_AMAPOLA, ton)


def p_agapanto(img, x, y, R, ton):
    manchon(img, [(x - 3, y - 3, 4, 3.5), (x + 3, y - 3, 4, 3.5), (x, y - 4, 4, 4)], VERDE_C, CONT_M,
            sem=R.randint(0, 999))
    for i in range(R.randint(2, 3)):
        sx = int(x + R.choice([-4, 0, 4]) + R.randint(-1, 1))
        h = R.randint(11, 15)
        tallo(img, sx, y - 4, y - h + 3, VERDE[0])
        manchon(img, [(sx, y - h, 3.3)], ton, ton[0], grano=0.5, sem=R.randint(0, 999), umbr=(-0.45, 0.1, 0.6))


MACIZOS = [ROSA, ROSAP, LILA, BLAN, BLAN, AMAR, CORAL, MAGE, CELE]
PLANTAS = {
    "baja": [(p_baja, [BLAN, BLAN, LILA, ROSAP, AMAR]), (p_pensamientos, [VIOL, AMAR, LILA, ROSA]),
             (p_tulipanes, [ROSA, AMAR, CORAL, BLAN])],
    "media": [(p_hortensia, [ROSA, LILA, CELE, ROSAP, BLAN]), (p_rosal, [ROSA, ROSAP, CORAL, AMAR, BLAN]),
              (p_margaritas, [BLAN, BLAN, AMAR]), (p_lavanda, [LILA, VIOL]),
              (p_amapolas, [CORAL, NARA, ROJO]), (p_agapanto, [VIOL, CELE, BLAN]),
              (p_tulipanes, [ROSA, AMAR, CORAL, LILA]), (p_macizo, MACIZOS), (p_macizo, MACIZOS)],
    "frente": [(p_hortensia, [ROSA, LILA, CELE, ROSAP, BLAN]), (p_rosal, [ROSA, ROSAP, CORAL, AMAR, BLAN]),
               (p_margaritas, [BLAN, BLAN, AMAR]), (p_macizo, MACIZOS), (p_macizo, MACIZOS),
               (p_lavanda, [LILA, VIOL]), (p_agapanto, [VIOL, CELE, BLAN])],
    "alta": [(p_malva, [ROSA, ROSAP, MAGE, BLAN, CORAL]), (p_malva, [ROSA, ROSAP, BLAN]),
             (p_espigas, [VIOL, LILA, CELE, ROSA]), (p_espigas, [VIOL, LILA, CELE, ROSA]),
             (p_girasol, [AMAR]), (p_agapanto, [VIOL, BLAN]), (p_hortensia, [LILA, ROSA, CELE]),
             (p_macizo, MACIZOS)],
}
PASO = {p_baja: 9, p_pensamientos: 10, p_tulipanes: 10, p_hortensia: 15, p_rosal: 13, p_margaritas: 11,
        p_lavanda: 8, p_amapolas: 10, p_agapanto: 9, p_malva: 6, p_espigas: 7, p_girasol: 11, p_macizo: 13}


def cantero(img, R, x0, x1, y0, y1, altura, huecos=(), densidad=1.0, relleno=True):
    """Un cantero: las flores van en "manchas" del mismo tipo y color (como plantan las abuelas),
    no salpicadas al azar. Se pintan de atrás para adelante."""
    plantas = []
    if relleno:
        x = x0
        while x < x1:
            plantas.append((R.uniform(y0, y1) - 0.5, x, p_verde, None))
            x += R.uniform(9, 14)
    x = x0 - R.uniform(0, 10)
    previo = None
    while x < x1:
        fn, colores = R.choice(PLANTAS[altura])
        while fn is previo:
            fn, colores = R.choice(PLANTAS[altura])
        previo = fn
        ton = R.choice(colores)
        ancho = R.uniform(20, 40)
        n = max(1, int(round(ancho / PASO[fn] * densidad)))
        for i in range(n):
            px = x + (i + R.uniform(0.2, 0.8)) * ancho / n
            py = R.uniform(y0, y1)
            if x0 <= px <= x1:
                plantas.append((py, px, fn, ton))
        x += ancho * 0.92
    for py, px, fn, ton in sorted(plantas, key=lambda q: q[0]):
        if any(a <= px <= b for a, b in huecos):
            continue
        if fn is p_verde:
            fn(img, px, py, R)
        else:
            fn(img, int(px), int(py), R, ton)


def maceta(img, x, y, R, ton, grande=False, planta="mata"):
    """Maceta de barro con su planta. (x, y) = centro de la base."""
    L = capa()
    a = 4 if grande else 3
    h = 6 if grande else 5
    for j in range(h):
        m = a - (1 if j > h - 3 else 0)
        for i in range(-m, m + 1):
            col = TERRA[2] if i < -m + 2 else (TERRA[0] if i > m - 2 else TERRA[1])
            P(L, x + i, y - h + 1 + j, TERRA[3] if (j == 0 and i < m - 1) else col)
    L = contornear(L, CONT)
    pegar(img, L)
    r = 5 if grande else 4
    if planta == "mata":
        info = manchon(img, [(x - 2, y - h - 1, r * 0.8), (x + 2, y - h - 2, r * 0.8), (x, y - h - r + 1, r)],
                       VERDE, CONT_V, sem=R.randint(0, 999))
        for fx, fy in puntos_en(info, 6 if grande else 4, R, margen=1, sep=3):
            sello(img, fx, fy, S_ROSA_CH, ton)
    else:   # jazmín
        info = manchon(img, [(x - 2, y - h - 1, r * 0.8), (x + 2, y - h - 2, r * 0.8), (x, y - h - r, r)],
                       VERDE_J, CONT_V, sem=R.randint(0, 999))
        for fx, fy in puntos_en(info, 4, R, margen=1, sep=4):
            sello(img, fx, fy, S_JAZMIN_CH, BLAN[1:])


# ----------------------------------------------------------------------------- árboles
def copa(cx, cy, rx, ry, R, n=14):
    """Círculos de una copa: un corazón grande y gajos alrededor (silueta con bultos)."""
    cs = [(cx, cy, rx * 0.62, ry * 0.7)]
    for i in range(n):
        ang = 2 * math.pi * i / n + R.uniform(-0.2, 0.2)
        d = R.uniform(0.5, 0.72)
        r = min(rx, ry) * R.uniform(0.36, 0.5)
        cs.append((cx + math.cos(ang) * rx * d, cy + math.sin(ang) * ry * d, r * 1.15, r))
    for i in range(n // 2):
        cs.append((cx + R.uniform(-0.4, 0.4) * rx, cy + R.uniform(-0.4, 0.3) * ry,
                   min(rx, ry) * R.uniform(0.3, 0.42)))
    return sorted(cs, key=lambda q: q[1] + q[3] * 0.3 if len(q) > 3 else q[1])


def tronco(img, x, yb, alto, ancho, ramas, ton=TRONCO):
    L = capa()
    d = ImageDraw.Draw(L)
    a = ancho / 2
    d.polygon([(x - a - 2, yb), (x - a, yb - 4), (x - a * 0.7, yb - alto), (x + a * 0.7, yb - alto),
               (x + a, yb - 4), (x + a + 2, yb)], fill=ton[1])
    for bx, by, g in ramas:
        d.line([(x, yb - alto * 0.75), (bx, by)], fill=ton[1], width=g)
    arr = np.array(L)
    op = arr[:, :, 3] > 0
    p = np.pad(op, ((0, 0), (2, 2)))
    izq = op & ~p[:, 1:-3]          # borde izquierdo: luz
    der = op & ~(p[:, 3:-1] & p[:, 4:])   # los 2 px de la derecha: sombra
    arr[der] = ton[0]
    arr[izq] = ton[2]
    L = Image.fromarray(arr, "RGBA")
    for k in range(int(alto) // 5):      # vetas de la corteza
        P(L, x - 1 + (k % 3), yb - 3 - k * 5, ton[0])
    pegar(img, contornear(L, CONT))


ARBOLES = {
    # tipo: (tonos de copa, rx, ry, alto del tronco, ancho del tronco, flores (tonos, cantidad, sello))
    "algarrobo": (OLIVA, 46, 25, 40, 9),
    "jacaranda": (LILA, 42, 28, 46, 7),
    "lapacho": (ROSA, 27, 21, 34, 5),
    "aromo": (AMAR, 20, 16, 26, 4),
    "naranjo": (VERDE_J, 15, 13, 18, 4),
    "durazno": (ROSAP, 17, 13, 20, 4),
    "verde": (VERDE, 24, 19, 28, 5),
}


def arbol(img, tipo, x, yb, R, s=1.0):
    ton, rx, ry, alto, ancho = ARBOLES[tipo]
    rx, ry, alto, ancho = rx * s, ry * s, alto * s, max(3, ancho * s)
    cy = yb - alto - ry * 0.45
    ramas = [(x - rx * 0.45, cy + ry * 0.2, max(2, int(ancho * 0.45))),
             (x + rx * 0.4, cy + ry * 0.1, max(2, int(ancho * 0.45))),
             (x + rx * 0.05, cy, max(2, int(ancho * 0.5)))]
    tronco(img, x, yb, alto, ancho, ramas, MADERA if tipo in ("naranjo", "durazno", "aromo") else TRONCO)
    borde = CONT_V if tipo in ("algarrobo", "naranjo", "verde") else ton[0]
    if tipo in ("jacaranda", "lapacho", "durazno", "aromo"):
        # un poco de hoja verde asomando atrás de la floración
        manchon(img, copa(x + 2, cy + 3, rx * 0.85, ry * 0.8, R, 9), VERDE, CONT_V, sem=R.randint(0, 999))
    info = manchon(img, copa(x, cy, rx, ry, R, 16 if rx > 30 else 11), ton, borde, grano=0.3,
                   sem=R.randint(0, 999))
    if tipo == "algarrobo":
        for fx, fy in puntos_en(info, 40, R, margen=2, sep=5):       # vainas / florcitas amarillas
            P(img, fx, fy, AMAR[2])
            P(img, fx, fy + 1, AMAR[1])
    elif tipo == "naranjo":
        for i, (fx, fy) in enumerate(puntos_en(info, 16, R, margen=2, sep=4)):
            if i % 3 == 2:
                sello(img, fx, fy, S_JAZMIN_CH, BLAN[1:])            # azahares
            else:
                sello(img, fx, fy, ["cb", "ba"], [NARA[0], NARA[1], NARA[2]])
    elif tipo in ("jacaranda", "lapacho", "durazno", "aromo"):
        for fx, fy in puntos_en(info, int(rx * ry / 9), R, margen=1, sep=3):
            P(img, fx, fy, ton[3])
            if R.random() < 0.18:
                P(img, fx + 1, fy + 1, ton[0])
    return info


# ----------------------------------------------------------------------------- cielo, suelo, tierra
def cielo(img, R, numero):
    bandas = [(0, "#fff8dc"), (9, "#fff1c1"), (20, "#fee7b0"), (32, "#fcdba4"), (44, "#fad29f")]
    for y in range(0, 60):
        col = [b for b in bandas if b[0] <= y][-1]
        sig = [b for b in bandas if b[0] == y + 1]
        for x in range(W):
            usar = c(sig[0][1]) if (sig and (x + y) % 2 == 0) else c(col[1])
            P(img, x, y, usar)
    # el sol, afuera de la pantalla arriba a la izquierda: un resplandor en escalones
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx + 20, yy + 30)
    for radio, t in ((150, 0.25), (105, 0.3), (70, 0.4)):
        img2 = aclarar(img, (d < radio) & (yy < 60), (255, 252, 232), t)
        img.paste(img2)
    # nubes chatas
    for i in range(4):
        cx, cy = R.randint(60, 460), R.randint(6, 26)
        manchon(img, [(cx - 12, cy + 1, 11, 3.5), (cx + 10, cy + 1, 13, 3.5), (cx, cy - 2, 12, 5)],
                tn("#fbe2c2", "#fff6e2", "#fffdf4"), None, grano=0.05, sem=i, umbr=(-0.5, 0.0))
    # arboleda lejana, dos planos, desteñidos por la luz
    for plano, (ybase, ton) in enumerate(((46, tn("#e2cf90", "#ecd99c", "#f3e4ac")),
                                          (52, tn("#b9c07a", "#c9d088", "#dadf9a")))):
        x = -10
        cs = []
        while x < W + 10:
            r = R.uniform(7, 13) - plano * 1.5
            cs.append((x, ybase - r * 0.6 + R.uniform(-2, 2), r))
            x += r * R.uniform(0.8, 1.3)
        manchon(img, cs + [(W / 2, ybase + 40, W, 42)], ton, None, grano=0.15, sem=plano + numero * 7)


def molino(img, x, yb):
    """Molino de viento de campo, lejos, casi una silueta."""
    col, cl = c("#b08e62"), c("#d2b584")
    for k in range(30):
        a = 4 - k * 4 / 34
        P(img, x - a, yb - k, col)
        P(img, x + a, yb - k, col)
        if k % 6 == 0:
            for i in range(int(-a), int(a) + 1):
                P(img, x + i, yb - k, col)
        elif k % 6 == 3:
            P(img, x, yb - k, col)
    cy = yb - 33
    for ang in range(0, 360, 30):
        for r in range(2, 8):
            P(img, round(x + math.cos(math.radians(ang)) * r), round(cy + math.sin(math.radians(ang)) * r),
              cl if ang % 60 == 0 else col)
    for ang in range(0, 360, 6):
        P(img, round(x + math.cos(math.radians(ang)) * 7.4), round(cy + math.sin(math.radians(ang)) * 7.4), col)
    for i in range(8, 15):
        P(img, x + i, cy, col)
    for i, j in ((13, -2), (14, -2), (15, -1), (15, 0), (15, 1), (14, 2), (13, 2), (14, -1), (14, 1), (14, 0)):
        P(img, x + i, cy + j, cl)


def borde_tierra(numero):
    """Bordes de arriba y de abajo del caminito, columna por columna (ondulan apenas)."""
    xs = np.arange(W)
    f = numero * 1.7
    arriba = TIERRA_Y0 + np.round(1.2 * np.sin(xs / 21.0 + f) + 0.8 * np.sin(xs / 6.7 + 2 * f)).astype(int)
    abajo = TIERRA_Y1 + np.round(1.2 * np.sin(xs / 17.0 + 3 + f) + 0.8 * np.sin(xs / 5.3 + f)).astype(int)
    return arriba, abajo


def suelo(img, R, numero, y_horizonte=52):
    n = 0.65 * ruido(W, H, 26, 10 + numero) + 0.35 * ruido(W, H, 7, 20 + numero)
    idx = np.where(n > 0.60, 2, np.where(n < 0.42, 0, 1))
    a = np.array(img)
    pal = np.array(PASTO, np.uint8)
    a[y_horizonte:] = pal[idx[y_horizonte:]]
    # el caminito
    arriba, abajo = borde_tierra(numero)
    yy, xx = np.mgrid[0:H, 0:W]
    camino = (yy >= arriba[None, :]) & (yy <= abajo[None, :])
    nt = 0.7 * ruido(W, H, 34, 30 + numero) + 0.3 * ruido(W, H, 9, 40 + numero)
    # pareja y clara en el medio (pisada); apenas más oscura contra los bordes
    centro = 1 - np.abs((yy - (TIERRA_Y0 + TIERRA_Y1) / 2) / ((TIERRA_Y1 - TIERRA_Y0) / 2))
    v = nt * 0.6 + 0.55 * centro
    it = np.where(v > 0.66, 2, np.where(v < 0.2, 0, 1))
    palt = np.array(TIERRA, np.uint8)
    a[camino] = palt[it[camino]]
    img = Image.fromarray(a, "RGBA")
    # labio de sombra bajo el pasto de arriba y filito de luz abajo
    for x in range(W):
        P(img, x, arriba[x], c("#b98a5e"))
        if (x * 7 + numero) % 5:
            P(img, x, arriba[x] + 1, TIERRA[0])
        P(img, x, abajo[x], TIERRA[0] if x % 3 else TIERRA[1])
    # rayitas de la tierra, piedritas
    for _ in range(30):
        x, y = R.randint(0, W - 12), R.randint(TIERRA_Y0 + 6, TIERRA_Y1 - 5)
        largo = R.randint(4, 11)
        col = TIERRA[3] if R.random() < 0.75 else TIERRA[0]
        for i in range(largo):
            P(img, x + i, y, col)
    for _ in range(22):
        x, y = R.randint(2, W - 4), R.randint(TIERRA_Y0 + 4, TIERRA_Y1 - 3)
        P(img, x, y, c("#b98a5e"))
        P(img, x + 1, y, c("#a87a52"))
        P(img, x, y - 1, TIERRA[3])
        if R.random() < 0.4:
            P(img, x + 1, y - 1, TIERRA[3])
    # pasto: matitas y florcitas sueltas
    for _ in range(900):
        x, y = R.randint(0, W - 1), R.randint(y_horizonte + 2, H - 1)
        if camino[y, x] or camino[min(H - 1, y + 2), x] or camino[max(0, y - 2), x]:
            continue
        t = R.random()
        if t < 0.55:
            P(img, x, y, c("#7fa556"))
            P(img, x - 1, y - 1, c("#7fa556"))
            P(img, x + 1, y - 1, PASTO[3])
        elif t < 0.8:
            P(img, x, y, R.choice([BLAN[2], AMAR[2], ROSAP[1], LILA[2]]))
        else:
            P(img, x, y, PASTO[3])
            P(img, x + 1, y, PASTO[3])
    return img, camino


def pradera(img, R, n=11):
    """Manchas de flores silvestres en el pasto del fondo, detrás de las casas."""
    for i in range(n):
        cx, cy = R.randint(0, W), R.randint(58, 108)
        rx, ry = R.randint(14, 34), R.randint(2, 4)
        ton = R.choice([AMAR, LILA, ROSAP, BLAN, CORAL, VIOL])
        for _ in range(rx * ry * 2):
            x, y = cx + R.randint(-rx, rx), cy + R.randint(-ry, ry)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and y > 55:
                P(img, x, y, ton[2] if R.random() < 0.7 else ton[1])


def petalos(img, R, camino, x0, x1, ton, n):
    """Pétalos caídos sobre la tierra."""
    for _ in range(n):
        x, y = R.randint(x0, x1), R.randint(TIERRA_Y0 + 2, TIERRA_Y1 - 1)
        if 0 <= x < W - 1 and camino[y, x]:
            P(img, x, y, ton[2] if R.random() < 0.6 else ton[3])
            if R.random() < 0.3:
                P(img, x + 1, y, ton[1])


def bordes_de_flores(img, R, numero, x_max=W):
    """El borde vivo del caminito: matitas bajas y piedras blancas, pegadas a la tierra."""
    arriba, abajo = borde_tierra(numero)
    x = 2
    while x < x_max:
        t = R.random()
        if t < 0.18:
            piedra(img, x, arriba[min(x, W - 1)] + 1, R)
        elif t < 0.9:
            fn, cols = R.choice(PLANTAS["baja"][:2])
            fn(img, x, arriba[min(x, W - 1)] + 1, R, R.choice(cols))
        x += R.randint(7, 12)
    x = 4
    while x < x_max:
        t = R.random()
        if t < 0.18:
            piedra(img, x, abajo[min(x, W - 1)] + 4, R)
        elif t < 0.92:
            fn, cols = R.choice(PLANTAS["baja"][:2])
            fn(img, x, abajo[min(x, W - 1)] + 6, R, R.choice(cols))
        x += R.randint(7, 12)


def piedra(img, x, y, R):
    L = capa()
    w = R.choice([3, 4, 5])
    for j in range(3):
        for i in range(w):
            if j == 0 and (i == 0 or i == w - 1):
                continue
            P(L, x + i, y - 2 + j, PIEDRA[3] if j == 0 else (PIEDRA[2] if i < w - 1 and j == 1 else PIEDRA[1]))
    pegar(img, contornear(L, c("#8a6e5a")))


def lajas(img, R, x, y0, y1):
    """Caminito de lajas desde una puerta hasta la calle."""
    y = y0
    k = 0
    while y < y1:
        ox = (-1, 1, 0)[k % 3]
        L = capa()
        rect(L, x - 3 + ox, y, x + 2 + ox, y + 2, PIEDRA[2])
        rect(L, x - 3 + ox, y, x + 1 + ox, y, PIEDRA[3])
        rect(L, x - 2 + ox, y + 2, x + 2 + ox, y + 2, PIEDRA[1])
        pegar(img, contornear(L, c("#a08468")))
        y += 5
        k += 1


# ----------------------------------------------------------------------------- casas
def pared(L, R, x, w, yt, yb, ton, zocalo, ladrillos=True):
    rect(L, x, yt, x + w - 1, yb - 1, ton[1])
    for _ in range(w // 5):                                   # revoque viejo: manchas claras y oscuras
        mx, my = R.randint(x + 1, x + w - 9), R.randint(yt + 5, yb - 12)
        rect(L, mx, my, mx + R.randint(2, 8), my + R.randint(0, 1), ton[2] if R.random() < 0.62 else ton[0])
    rect(L, x, yt, x + 1, yb - 1, ton[2])                     # canto iluminado
    rect(L, x + w - 2, yt, x + w - 1, yb - 1, ton[0])
    if ladrillos:                                             # un pedacito de ladrillo a la vista
        bx, by = R.randint(x + 4, x + w - 16), yb - 14
        for j in range(3):
            for i in range(3 - j % 2):
                rect(L, bx + i * 4 + (j % 2) * 2, by + j * 2, bx + i * 4 + 2 + (j % 2) * 2, by + j * 2,
                     TERRA[1] if (i + j) % 2 else TERRA[2])
    rect(L, x, yb - 6, x + w - 1, yb - 1, zocalo[1])
    rect(L, x, yb - 6, x + w - 1, yb - 6, zocalo[2])
    rect(L, x, yb - 1, x + w - 1, yb - 1, zocalo[0])


def techo_tejas(L, x0, x1, y0, y1, ton=TERRA):
    patron = ["cbba", "cbba", "bbba", "aaab"]
    for y in range(y0, y1 + 1):
        ins = (y1 - y) // 7
        fila = (y - y0) // 4
        for x in range(x0 + ins, x1 - ins + 1):
            ch = patron[(y - y0) % 4][(x - x0 + 2 * (fila % 2)) % 4]
            P(L, x, y, ton[LETRAS[ch]])
    ins = (y1 - y0) // 7
    rect(L, x0 + ins, y0 - 1, x1 - ins, y0, ton[3])            # cumbrera
    rect(L, x0 + ins, y0 + 1, x1 - ins, y0 + 1, ton[0])
    rect(L, x0, y1, x1, y1, ton[0])                            # alero
    rect(L, x0, y1 - 1, x1, y1 - 1, ton[3])


def chimenea(L, x, y):
    rect(L, x, y - 9, x + 6, y, TERRA[1])
    rect(L, x, y - 9, x + 1, y, TERRA[2])
    rect(L, x + 5, y - 9, x + 6, y, TERRA[0])
    rect(L, x - 1, y - 11, x + 7, y - 10, PIEDRA[2])
    rect(L, x - 1, y - 10, x + 7, y - 10, PIEDRA[0])


def puerta(L, cx, yb, ton, ancho=16, alto=38, banderola=True, marco=None, abierta=False):
    marco = marco or BLAN[2]
    x0, x1 = cx - ancho // 2, cx + ancho // 2 - 1
    yt = yb - alto
    rect(L, x0 - 2, yt - 2, x1 + 2, yb - 1, marco)
    rect(L, x1 + 2, yt - 2, x1 + 2, yb - 1, BLAN[0])
    rect(L, x0 - 1, yt - 1, x1 + 1, yb - 1, CONT)
    rect(L, x0, yt, x1, yb - 1, ton[1])
    yp = yt
    if banderola:
        rect(L, x0, yt, x1, yt + 5, VIDRIO[1])
        rect(L, x0, yt, x0 + 4, yt + 1, VIDRIO[2])
        rect(L, x0 + 5, yt + 2, x0 + 8, yt + 3, VIDRIO[2])
        rect(L, cx - 1, yt, cx, yt + 5, marco)
        rect(L, x0, yt + 6, x1, yt + 6, CONT)
        yp = yt + 7
    for h0, h1 in ((x0, cx - 1), (cx, x1)):                    # dos hojas con tableros
        rect(L, h0, yp, h0, yb - 1, ton[2])
        for p0, p1 in ((yp + 2, yp + 12), (yp + 15, yb - 4)):
            rect(L, h0 + 2, p0, h1 - 2, p1, ton[0])
            rect(L, h0 + 3, p0 + 1, h1 - 2, p1, ton[1])
            rect(L, h0 + 3, p0 + 1, h1 - 3, p0 + 1, ton[2])
    rect(L, cx - 1, yp, cx - 1, yb - 1, CONT)
    P(L, cx + 1, yp + 14, AMAR[2])
    P(L, cx + 1, yp + 15, AMAR[0])
    if abierta:                                                # abierta de par en par: la luz de adentro
        rect(L, x0, yp, x1, yb - 1, LUZV[1])
        rect(L, x0 + 3, yp + 3, x1 - 3, yb - 1, LUZV[2])
        rect(L, x0 + 5, yp + 9, x1 - 5, yb - 1, c("#fffbe6"))
        rect(L, x0, yp, x0 + 1, yb - 1, ton[1])                # las hojas, de canto
        rect(L, x1 - 1, yp, x1, yb - 1, ton[0])
        rect(L, x0, yb - 3, x1, yb - 1, c("#f6d9b4"))
    rect(L, x0 - 3, yb, x1 + 3, yb + 1, PIEDRA[2])              # umbral
    rect(L, x0 - 3, yb + 1, x1 + 3, yb + 1, PIEDRA[0])


def ventana(L, cx, yb, R, postigos=None, reja=False, luz=False, ancho=14, alto=22, flores=None, marco=None):
    marco = marco or BLAN[2]
    x0, x1 = cx - ancho // 2, cx + ancho // 2 - 1
    yt = yb - alto
    rect(L, x0 - 1, yt - 1, x1 + 1, yb, marco)
    rect(L, x0 - 2, yt - 2, x1 + 2, yt - 2, marco)             # dintel
    rect(L, x0 - 2, yt - 1, x1 + 2, yt - 1, BLAN[0])
    v = LUZV if luz else VIDRIO
    rect(L, x0, yt, x1, yb - 1, v[1])
    rect(L, x0, yt + alto // 2, x1, yb - 1, v[0] if not luz else v[1])
    for k in range(5):                                         # reflejo en diagonal
        P(L, x0 + 2 + k, yt + alto - 6 - k, v[2])
        P(L, x0 + 3 + k, yt + alto - 6 - k, v[2])
    # cortina de puntilla
    for i in range(ancho):
        hcor = 5 + (1 if i % 4 in (1, 2) else 0)
        rect(L, x0 + i, yt, x0 + i, yt + hcor - 1, BLAN[3] if i % 4 != 3 else BLAN[1])
    for j in range(alto - 2):
        g = 3 if j < alto * 0.55 else 2
        rect(L, x0, yt + j, x0 + g - 1, yt + j, BLAN[2])
        rect(L, x1 - g + 1, yt + j, x1, yt + j, BLAN[1])
    if reja:
        for i in range(1, ancho, 3):
            rect(L, x0 + i, yt, x0 + i, yb - 1, HIERRO[1])
        rect(L, x0, yt + 4, x1, yt + 4, HIERRO[1])
        rect(L, x0, yb - 5, x1, yb - 5, HIERRO[1])
        for i in range(2, ancho - 1, 3):                       # rulitos
            P(L, x0 + i, yt + 5, HIERRO[2])
            P(L, x0 + i, yb - 6, HIERRO[2])
    else:
        rect(L, cx - 1, yt, cx - 1, yb - 1, marco)
        rect(L, x0, yt + alto // 2, x1, yt + alto // 2, marco)
    if postigos:
        for s0 in (x0 - 7, x1 + 2):
            rect(L, s0, yt - 1, s0 + 5, yb, postigos[1])
            for j in range(yt, yb, 2):
                rect(L, s0 + 1, j, s0 + 4, j, postigos[2] if s0 < x0 else postigos[0])
            rect(L, s0, yt - 1, s0, yb, postigos[2])
            rect(L, s0 + 5, yt - 1, s0 + 5, yb, postigos[0])
    rect(L, x0 - 2, yb + 1, x1 + 2, yb + 1, marco)             # alféizar
    rect(L, x0 - 2, yb + 2, x1 + 2, yb + 2, BLAN[0])
    if flores:
        rect(L, x0 - 1, yb + 2, x1 + 1, yb + 5, TERRA[1])       # jardinera
        rect(L, x0 - 1, yb + 2, x1 + 1, yb + 2, TERRA[3])
        rect(L, x0 - 1, yb + 5, x1 + 1, yb + 5, TERRA[0])


def jardinera_flores(img, cx, yb, R, ton, ancho=14):
    """Las flores de la jardinera (se pintan después del contorno de la casa)."""
    info = manchon(img, [(cx - 4, yb - 1, 4.5, 3.5), (cx + 4, yb - 1, 4.5, 3.5), (cx, yb - 2, 5, 3.5)],
                   VERDE, CONT_V, sem=R.randint(0, 999))
    for fx, fy in puntos_en(info, 7, R, margen=1, sep=3):
        sello(img, fx, fy, S_ROSA_CH, ton)
    for i in (-6, -2, 3, 6):                                    # gajos que cuelgan
        for j in range(R.randint(2, 5)):
            P(img, cx + i, yb + 2 + j, VERDE[1] if j % 2 else VERDE[2])
        P(img, cx + i, yb + 4, ton[2])


def racimo(img, x, y, largo, ton, R):
    """Racimo de glicina que cuelga."""
    for i in range(largo):
        a = 3 if i < largo * 0.45 else (2 if i < largo * 0.8 else 1)
        for dx in range(a):
            col = ton[2] if dx == 0 else (ton[1] if dx == 1 else ton[0])
            if R.random() < 0.22:
                col = ton[3]
            P(img, x - a // 2 + dx, y + i, col)
    P(img, x - 2, y, ton[0])


def glicina(img, R, x0, x1, y, caida=(6, 15), ton=LILA):
    """Glicina a lo largo de un alero: la rama, hojas y racimos."""
    cs = []
    x = x0
    while x < x1:
        cs.append((x, y + R.uniform(-2, 2), R.uniform(4, 6), R.uniform(3, 4.5)))
        x += R.uniform(4, 7)
    for i in range(x0, x1):
        P(img, i, y + 1 + int(1.5 * math.sin(i / 5.0)), MADERA[1])
    manchon(img, cs, VERDE_C, CONT_V, sem=R.randint(0, 999))
    x = x0 + 1
    while x < x1:
        racimo(img, int(x), int(y + R.randint(0, 3)), R.randint(*caida), ton, R)
        x += R.uniform(3, 5.5)


def enredadera(img, R, cs, flores, ton_hoja=VERDE_J, cuantas=None, sep=5, sello_flor=S_JAZMIN_M, ton=None):
    info = manchon(img, sorted(cs, key=lambda q: q[1]), ton_hoja, CONT_V, sem=R.randint(0, 999))
    n = cuantas or int(info[2].sum() / 34)
    for i, (fx, fy) in enumerate(puntos_en(info, n, R, margen=2, sep=sep)):
        if flores == "jazmin":
            sello(img, fx, fy, S_JAZMIN_M if i % 3 else S_JAZMIN_CH, BLAN[1:] + [BLAN[3]])
        else:
            sello(img, fx, fy, sello_flor, ton)
    return info


def cerco_blanco(img, x0, x1, yb, alto=10):
    L = capa()
    rect(L, x0, yb - 4, x1, yb - 3, BLAN[1])
    rect(L, x0, yb - alto + 3, x1, yb - alto + 4, BLAN[1])
    for x in range(x0, x1, 4):
        rect(L, x, yb - alto + 1, x + 1, yb - 1, BLAN[2])
        rect(L, x + 1, yb - alto + 1, x + 1, yb - 1, BLAN[1])
        P(L, x, yb - alto, BLAN[3])
        P(L, x + 1, yb - alto, BLAN[1])
        P(L, x, yb - alto + 1, BLAN[3])
    pegar(img, contornear(L, c("#a38670")))


def reja_baja(img, x0, x1, yb):
    """Murito con reja de hierro y pilares, como las casas viejas de pueblo."""
    L = capa()
    rect(L, x0, yb - 5, x1, yb - 1, PIEDRA[2])
    rect(L, x0, yb - 5, x1, yb - 5, PIEDRA[3])
    rect(L, x0, yb - 1, x1, yb - 1, PIEDRA[0])
    L = contornear(L, CONT)
    for x in range(x0 + 2, x1, 3):
        rect(L, x, yb - 14, x, yb - 6, HIERRO[1])
        P(L, x, yb - 15, HIERRO[0])
    rect(L, x0, yb - 12, x1, yb - 12, HIERRO[1])
    rect(L, x0, yb - 8, x1, yb - 8, HIERRO[1])
    pegar(img, L)
    for x in list(range(x0, x1 - 3, 30)) + [x1 - 5]:
        Lp = capa()
        rect(Lp, x, yb - 16, x + 5, yb - 1, PIEDRA[2])
        rect(Lp, x, yb - 16, x + 1, yb - 1, PIEDRA[3])
        rect(Lp, x + 5, yb - 16, x + 5, yb - 1, PIEDRA[0])
        rect(Lp, x - 1, yb - 18, x + 6, yb - 17, PIEDRA[3])
        pegar(img, contornear(Lp, CONT))


def aljibe(img, x, yb, R):
    L = capa()
    rect(L, x - 8, yb - 11, x + 8, yb - 1, PIEDRA[2])
    for j in range(3):                                         # ladrillos encalados
        for i in range(-8 + (j % 2) * 2, 8, 5):
            rect(L, x + i, yb - 10 + j * 3, x + i, yb - 9 + j * 3, PIEDRA[1])
        rect(L, x - 8, yb - 8 + j * 3, x + 8, yb - 8 + j * 3, PIEDRA[1])
    rect(L, x - 8, yb - 11, x - 7, yb - 1, PIEDRA[3])
    rect(L, x + 6, yb - 11, x + 8, yb - 1, PIEDRA[0])
    rect(L, x - 9, yb - 14, x + 9, yb - 12, PIEDRA[3])          # brocal
    rect(L, x - 6, yb - 13, x + 6, yb - 13, c("#6b4a40"))
    rect(L, x - 9, yb - 12, x + 9, yb - 12, PIEDRA[1])
    for s in (-8, 7):                                          # arco de hierro
        rect(L, x + s, yb - 30, x + s + 1, yb - 15, HIERRO[1])
    for i in range(-7, 8):
        P(L, x + i, yb - 31 - int(round(3 * math.cos(i / 7.0 * math.pi / 2))), HIERRO[1])
    rect(L, x, yb - 33, x, yb - 24, MADERA[2])                  # soga y balde
    rect(L, x - 2, yb - 24, x + 2, yb - 20, MADERA[2])
    rect(L, x - 2, yb - 24, x - 2, yb - 20, MADERA[3])
    rect(L, x - 2, yb - 22, x + 2, yb - 22, HIERRO[2])
    pegar(img, contornear(L, CONT))
    info = manchon(img, [(x - 7, yb - 27, 4), (x - 8, yb - 21, 3.5), (x - 4, yb - 32, 3.5)], VERDE_C, CONT_V,
                   sem=R.randint(0, 99))
    for fx, fy in puntos_en(info, 6, R, margen=1, sep=3):
        sello(img, fx, fy, S_ROSA_CH, ROSA)


def banco(img, x, yb):
    L = capa()
    for i in (0, 22):
        rect(L, x + i, yb - 14, x + i + 1, yb - 1, HIERRO[1])
    for j in (-14, -11, -8):
        rect(L, x - 1, yb + j, x + 24, yb + j + 1, BLAN[2])
        rect(L, x - 1, yb + j + 1, x + 24, yb + j + 1, BLAN[1])
    rect(L, x - 1, yb - 5, x + 24, yb - 3, BLAN[3])
    rect(L, x - 1, yb - 3, x + 24, yb - 3, BLAN[0])
    pegar(img, contornear(L, CONT))


def cartel(img, x, yb):
    """El cartel del pueblo, tipo estación de tren: CUENCA."""
    letras = {"C": ["###", "#..", "#..", "#..", "###"], "U": ["#.#", "#.#", "#.#", "#.#", "###"],
              "E": ["###", "#..", "##.", "#..", "###"], "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
              "A": [".#.", "#.#", "###", "#.#", "#.#"]}
    L = capa()
    rect(L, x + 3, yb - 22, x + 4, yb - 1, MADERA[2])
    rect(L, x + 27, yb - 22, x + 28, yb - 1, MADERA[2])
    rect(L, x + 4, yb - 22, x + 4, yb - 1, MADERA[1])
    rect(L, x + 28, yb - 22, x + 28, yb - 1, MADERA[1])
    rect(L, x, yb - 24, x + 31, yb - 14, BLAN[2])
    rect(L, x, yb - 24, x + 31, yb - 24, BLAN[3])
    rect(L, x, yb - 14, x + 31, yb - 14, BLAN[0])
    px = x + 4
    for ch in "CUENCA":
        g = letras[ch]
        for j, fila in enumerate(g):
            for i, q in enumerate(fila):
                if q == "#":
                    P(L, px + i, yb - 22 + j + 1, CONT)
        px += len(g[0]) + 1
    pegar(img, contornear(L, CONT))


def mariposa(img, x, y, ton):
    sello(img, x, y, S_MARIPOSA, ton)


# --- las cuatro casas ---------------------------------------------------------------------------
def casa_tejas(img, R, x, w, yb, ton, puerta_cx, ventanas, postigos, puerta_ton, alto=52, luz=(),
               abierta=False):
    """Casa de revoque con techo de tejas, postigos y jardineras."""
    yt = yb - alto
    L = capa()
    pared(L, R, x, w, yt, yb, ton, [ton[0], ton[0], ton[1]])
    rect(L, x, yt, x + w - 1, yt + 3, ton[0])                   # sombra del alero
    for i in range(x, x + w, 2):
        P(L, i, yt + 4, ton[0])
    techo_tejas(L, x - 4, x + w + 3, yt - 22, yt + 1)
    chimenea(L, x + w - 22, yt - 16)
    puerta(L, puerta_cx, yb, puerta_ton, abierta=abierta)
    for i, vx in enumerate(ventanas):
        ventana(L, vx, yb - 14, R, postigos=postigos, flores=True, luz=(i in luz))
    pegar(img, contornear(L, CONT))


def casa_italiana(img, R, x, w, yb, ton, puerta_cx, ventanas, puerta_ton, alto=56):
    """Casa vieja de frente italiano: cornisa, pilastras, balaustres y rejas."""
    yt = yb - alto
    L = capa()
    pared(L, R, x, w, yt, yb, ton, [c("#b87868"), c("#cf9486"), c("#e4b3a4")])
    for px in (x, x + w - 6):                                   # pilastras
        rect(L, px, yt, px + 5, yb - 1, BLAN[2])
        rect(L, px, yt, px + 1, yb - 1, BLAN[3])
        rect(L, px + 5, yt, px + 5, yb - 1, BLAN[0])
        rect(L, px - 1, yb - 6, px + 6, yb - 1, BLAN[1])
    # parapeto con balaustres
    rect(L, x - 1, yt - 12, x + w, yt - 1, ton[1])
    for i in range(x + 8, x + w - 8, 3):
        rect(L, i, yt - 9, i, yt - 4, ton[0])
        P(L, i + 1, yt - 7, BLAN[2])
    rect(L, x - 2, yt - 14, x + w + 1, yt - 12, BLAN[2])
    rect(L, x - 2, yt - 14, x + w + 1, yt - 14, BLAN[3])
    rect(L, x - 2, yt - 3, x + w + 1, yt - 1, BLAN[2])          # cornisa
    rect(L, x - 3, yt - 1, x + w + 2, yt, BLAN[3])
    rect(L, x - 2, yt + 1, x + w + 1, yt + 1, BLAN[0])
    rect(L, x, yt + 2, x + w - 1, yt + 3, ton[0])
    for i in range(x + 2, x + w - 2, 4):                        # dentículos
        rect(L, i, yt + 2, i + 1, yt + 2, BLAN[2])
    for px in (x, x + w // 2 - 3, x + w - 6):                   # pilarcitos del parapeto y copones
        rect(L, px, yt - 15, px + 5, yt - 3, BLAN[2])
        rect(L, px + 5, yt - 15, px + 5, yt - 3, BLAN[0])
        rect(L, px + 1, yt - 19, px + 4, yt - 16, BLAN[2])
        rect(L, px + 2, yt - 21, px + 3, yt - 20, BLAN[3])
    puerta(L, puerta_cx, yb, puerta_ton, alto=40)
    # frontis sobre la puerta
    for k in range(5):
        rect(L, puerta_cx - 10 + k * 2, yb - 47 - k, puerta_cx + 9 - k * 2, yb - 47 - k, BLAN[2] if k else BLAN[0])
    for vx in ventanas:
        ventana(L, vx, yb - 13, R, reja=True, alto=26, ancho=13)
        rect(L, vx - 8, yb - 42, vx + 7, yb - 41, BLAN[3])
    pegar(img, contornear(L, CONT))


def casa_galeria(img, R, x, w, yb, ton, puerta_cx, ventanas, postigos, puerta_ton, alto=52):
    """Casa de campo con galería: techo de chapa, columnitas blancas y cenefa."""
    yt = yb - alto
    chapa = tn("#9a5f50", "#c08570", "#dcae96", "#f0cdb6")
    L = capa()
    pared(L, R, x, w, yt, yb, ton, [ton[0], ton[0], ton[1]], ladrillos=False)
    rect(L, x, yt, x + w - 1, yt + 22, ton[0])                  # la pared a la sombra de la galería
    for i in range(x, x + w, 2):
        P(L, i, yt + 23, ton[0])
    puerta(L, puerta_cx, yb, puerta_ton)
    for vx in ventanas:
        ventana(L, vx, yb - 13, R, postigos=postigos, alto=21)
    # piso de la galería
    rect(L, x - 5, yb, x + w + 4, yb + 4, MADERA[3])
    rect(L, x - 5, yb, x + w + 4, yb, c("#e8b07a"))
    rect(L, x - 5, yb + 4, x + w + 4, yb + 4, MADERA[2])
    for i in range(x - 5, x + w + 4, 7):
        rect(L, i, yb + 1, i, yb + 3, MADERA[2])
    # techo de chapa
    y0, y1 = yt - 16, yt + 12
    for y in range(y0, y1 + 1):
        ins = (y1 - y) // 6
        for xx in range(x - 6 + ins, x + w + 5 - ins + 1):
            k = (xx - x) % 4
            P(L, xx, y, chapa[3] if k == 0 else (chapa[2] if k == 1 else (chapa[1] if k == 2 else chapa[0])))
    rect(L, x - 6 + (y1 - y0) // 6, y0 - 1, x + w + 5 - (y1 - y0) // 6, y0, chapa[3])
    rect(L, x - 6, y1 + 1, x + w + 5, y1 + 2, BLAN[2])          # frente del alero
    rect(L, x - 6, y1 + 2, x + w + 5, y1 + 2, BLAN[0])
    for i in range(x - 6, x + w + 5, 4):                        # cenefa de madera calada
        rect(L, i, y1 + 3, i + 2, y1 + 3, BLAN[2])
        P(L, i + 1, y1 + 4, BLAN[2])
    for i in range(5):                                          # columnitas
        cx = x - 4 + round(i * (w + 6) / 4)
        rect(L, cx, y1 + 3, cx + 2, yb + 3, BLAN[2])
        rect(L, cx, y1 + 3, cx, yb + 3, BLAN[3])
        rect(L, cx + 2, y1 + 3, cx + 2, yb + 3, BLAN[0])
        rect(L, cx - 1, yb + 2, cx + 3, yb + 3, BLAN[1])
        for k in range(1, 4):                                   # ménsulas
            P(L, cx + 2 + k, y1 + 3 + (4 - k), BLAN[1])
            P(L, cx - k, y1 + 3 + (4 - k), BLAN[1])
    chimenea(L, x + 14, yt - 10)
    pegar(img, contornear(L, CONT))
    # macetas colgantes
    for i in range(4):
        cx = x - 4 + round((i + 0.5) * (w + 6) / 4) + 1
        if abs(cx - puerta_cx) < 9:
            continue
        rect(img, cx, y1 + 5, cx, y1 + 9, HIERRO[2])
        info = manchon(img, [(cx, y1 + 12, 4.5, 3.5)], VERDE_C, CONT_V, sem=R.randint(0, 99))
        t = R.choice([ROSA, CORAL, MAGE])
        for fx, fy in puntos_en(info, 5, R, margen=1, sep=2):
            P(img, fx, fy, t[2])
            P(img, fx + 1, fy, t[1])
        for dx in (-3, 0, 3):
            for j in range(R.randint(2, 5)):
                P(img, cx + dx, y1 + 15 + j, VERDE[1] if j % 2 else VERDE_C[2])
            P(img, cx + dx, y1 + 16, t[2])


# ----------------------------------------------------------------------------- las dos calles
def sombras_de(img, lista, numero):
    m = np.zeros((H, W), bool)
    for i, (cx, cy, rx, ry) in enumerate(lista):
        m |= elipse_mask(cx, cy, rx, ry, sem=i + numero * 11)
    return oscurecer(img, m)


def frente_de_flores(img, R, x1=W):
    """El cantero de adelante (entre el caminito y el borde de abajo): tres filas, cada vez más cerca."""
    cantero(img, R, 0, x1, 231, 238, "media")
    cantero(img, R, 0, x1, 246, 255, "frente", relleno=False, densidad=1.15)
    cantero(img, R, 0, x1, 265, 277, "alta", densidad=0.9)


def calle_1():
    R = random.Random(1301)
    img = Image.new("RGBA", (W, H), c("#fff1c1"))
    cielo(img, R, 1)
    molino(img, 376, 50)
    img, camino = suelo(img, R, 1)
    pradera(img, R)
    # sombras en el piso (árboles, casas), antes de pintar las cosas
    img = sombras_de(img, [(48, 127, 40, 8), (232, 126, 40, 7), (440, 126, 40, 8),
                           (140, 131, 58, 5), (308, 131, 58, 5), (392, 131, 14, 4)], 1)
    # fondo: un cerco de árboles verdes detrás de todo
    for x, s in ((84, 0.8), (150, 0.9), (262, 0.85), (330, 0.8), (474, 0.9)):
        arbol(img, "verde", x, 96 + R.randint(-3, 3), R, s)
    arbol(img, "aromo", 196, 104, R, 1.0)
    arbol(img, "durazno", 366, 110, R, 1.0)
    # los tres algarrobos (Tres Algarrobos): el del medio va después de las casas
    arbol(img, "algarrobo", 30, 126, R, 1.0)
    arbol(img, "algarrobo", 428, 124, R, 0.95)
    # las casas
    casa_tejas(img, R, 86, 100, 128, tn("#dcc6a4", "#f6ead2", "#fffaf0"), 123, [101, 160],
               tn("#3f6b4a", "#6f9a5a", "#a8c483"), tn("#6b3e2e", "#9c5b3a", "#c98552"))
    casa_italiana(img, R, 250, 104, 128, tn("#d99a8a", "#f0bcae", "#f9d9cc"), 290, [266, 322],
                  tn("#6e2f3a", "#a8434a", "#cf6a6a"))
    arbol(img, "algarrobo", 218, 127, R, 0.9)
    # flores de las casas
    jardinera_flores(img, 101, 117, R, ROJO)
    jardinera_flores(img, 160, 117, R, CORAL)
    glicina(img, R, 138, 192, 78, caida=(7, 16))
    glicina(img, R, 84, 104, 78, caida=(5, 9))
    enredadera(img, R, [(350, 92, 9), (354, 104, 8), (349, 116, 8), (343, 84, 8), (332, 78, 8, 6),
                        (356, 124, 7)], "otra", VERDE, sello_flor=S_ROSA_CH, ton=MAGE, sep=3, cuantas=40)
    enredadera(img, R, [(252, 120, 6), (250, 110, 5), (254, 101, 4)], "otra", VERDE, sello_flor=S_ROSA_CH,
               ton=ROSAP, sep=3, cuantas=10)
    aljibe(img, 198, 132, R)
    maceta(img, 136, 132, R, ROJO, grande=True)
    maceta(img, 110, 131, R, ROSA)
    maceta(img, 303, 132, R, CORAL, grande=True)
    maceta(img, 277, 131, R, AMAR)
    reja_baja(img, 298, 362, 142)
    cerco_blanco(img, 130, 190, 142)
    lajas(img, R, 123, 131, 170)
    lajas(img, R, 290, 131, 170)
    huecos = [(118, 128), (285, 295)]
    cantero(img, R, 0, W, 138, 143, "alta", huecos + [(40, 86)], densidad=0.9, relleno=False)
    cartel(img, 47, 150)
    cantero(img, R, 0, W, 148, 158, "media", huecos)
    cantero(img, R, 0, W, 162, 167, "baja", huecos, relleno=False)
    petalos(img, R, camino, 0, W, BLAN, 70)
    petalos(img, R, camino, 0, W, ROSAP, 30)
    bordes_de_flores(img, R, 1)
    frente_de_flores(img, R)
    for x, y, t in ((70, 200, AMAR), (236, 152, BLAN), (392, 232, LILA), (330, 60, AMAR), (154, 246, CORAL)):
        mariposa(img, x, y, t[1:])
    return luz_dorada(img, 1), None


def calle_2():
    R = random.Random(2702)
    img = Image.new("RGBA", (W, H), c("#fff1c1"))
    cielo(img, R, 2)
    img, camino = suelo(img, R, 2)
    pradera(img, R)
    arriba, abajo = borde_tierra(2)
    XP = X_PORTON
    # el patio del otro lado del portón: baldosas claras en damero
    for y in range(126, H):
        for x in range(XP + 12, W):
            dam = ((x - XP) // 6 + (y // 4)) % 2
            P(img, x, y, c("#fbe6c4") if dam else c("#f2c09a"))
            if y % 4 == 3:
                P(img, x, y, c("#e0a884"))
    img = sombras_de(img, [(60, 127, 40, 8), (148, 133, 60, 5), (240, 123, 24, 6), (282, 129, 13, 4),
                           (322, 122, 17, 5), (398, 131, 30, 5)], 2)
    for x, s in ((6, 0.8), (112, 0.85), (196, 0.9), (268, 0.8), (346, 0.9)):
        arbol(img, "verde", x, 96 + R.randint(-3, 3), R, s)
    arbol(img, "jacaranda", 46, 126, R, 1.0)
    casa_galeria(img, R, 98, 100, 128, tn("#d9a650", "#f6d688", "#fdebb4"), 140, [116, 174],
                 tn("#3f6b4a", "#6f9a5a", "#a8c483"), tn("#3f6b4a", "#6f9a5a", "#a8c483"))
    arbol(img, "lapacho", 236, 122, R, 1.0)
    arbol(img, "aromo", 318, 120, R, 1.0)
    arbol(img, "naranjo", 278, 128, R, 1.0)
    # la casa de Susana: blanca, de tejas, tapada de jazmines; ventana encendida y puerta abierta al patio
    casa_tejas(img, R, 366, 120, 128, tn("#e0cdb6", "#fbf1df", "#ffffff"), 458, [396],
               tn("#c98a2a", "#f2c14e", "#f7d97e"), tn("#3f6b4a", "#6f9a5a", "#a8c483"), luz=(0,), abierta=True)
    enredadera(img, R, [(366, 84, 9), (370, 96, 8), (365, 108, 8), (368, 119, 7), (380, 78, 9, 6),
                        (396, 77, 10, 5), (412, 78, 9, 5), (426, 80, 9, 6), (432, 90, 7), (430, 102, 7),
                        (432, 114, 7), (440, 78, 8, 5), (476, 80, 8, 6), (478, 94, 6), (479, 108, 6)], "jazmin")
    jardinera_flores(img, 396, 117, R, BLAN)
    maceta(img, 416, 132, R, BLAN, grande=True, planta="jazmin")
    maceta(img, 378, 131, R, ROSAP)
    maceta(img, 158, 135, R, ROJO, grande=True)
    maceta(img, 122, 135, R, CORAL)
    banco(img, 62, 138)
    cerco_blanco(img, 202, 360, 142)
    lajas(img, R, 140, 135, 170)
    huecos = [(135, 145), (XP - 5, W)]
    cantero(img, R, 0, XP - 5, 138, 143, "alta", huecos, densidad=0.9, relleno=False)
    cantero(img, R, 0, XP - 5, 148, 158, "media", huecos)
    cantero(img, R, 0, XP - 5, 162, 167, "baja", huecos, relleno=False)
    petalos(img, R, camino, 0, 130, LILA, 150)                  # alfombra de jacarandá
    petalos(img, R, camino, 130, XP, BLAN, 60)
    petalos(img, R, camino, 340, XP + 10, BLAN, 80)             # jazmines hacia lo de Susana
    for _ in range(90):                                         # y pétalos lilas en el pasto
        x, y = R.randint(0, 110), R.randint(128, 170)
        P(img, x, y, LILA[2])
    bordes_de_flores(img, R, 2, x_max=XP - 6)
    frente_de_flores(img, R, XP - 4)
    frente = porton(img, R, XP, arriba, abajo)
    for x, y, t in ((96, 196, LILA), (300, 150, BLAN), (400, 196, BLAN), (212, 240, AMAR), (250, 64, ROSA)):
        mariposa(img, x, y, t[1:])
    return luz_dorada(img, 2), luz_dorada(frente, 2)


def pilar(L, x, yt, yb):
    rect(L, x, yt, x + 11, yb, BLAN[2])
    rect(L, x, yt, x + 2, yb, BLAN[3])
    rect(L, x + 9, yt, x + 11, yb, BLAN[1])
    rect(L, x, yb - 4, x + 11, yb, BLAN[1])
    rect(L, x, yb - 4, x + 11, yb - 4, BLAN[3])
    rect(L, x, yb, x + 11, yb, BLAN[0])
    rect(L, x - 1, yt - 3, x + 12, yt - 1, BLAN[3])             # capitel
    rect(L, x - 1, yt - 1, x + 12, yt - 1, BLAN[1])
    rect(L, x + 1, yt - 5, x + 10, yt - 4, BLAN[2])
    # farolito encendido
    rect(L, x + 4, yt - 13, x + 7, yt - 6, LUZV[1])
    rect(L, x + 5, yt - 11, x + 6, yt - 8, LUZV[2])
    rect(L, x + 3, yt - 14, x + 8, yt - 14, HIERRO[1])
    rect(L, x + 4, yt - 16, x + 7, yt - 15, HIERRO[1])
    rect(L, x + 3, yt - 6, x + 8, yt - 6, HIERRO[1])
    rect(L, x + 3, yt - 13, x + 3, yt - 7, HIERRO[1])
    rect(L, x + 8, yt - 13, x + 8, yt - 7, HIERRO[1])


def hoja_porton(L, x0, x1, yt, yb):
    """Una hoja del portón de hierro, abierta de par en par hacia el patio (sin contorno: es una reja)."""
    n = 0
    for x in range(x0, x1 + 1, 3):
        alto = int(round(3 * math.sin(math.pi * (x - x0) / max(1, x1 - x0))))   # remate curvo
        rect(L, x, yt + 2 - alto, x, yb, HIERRO[1])
        P(L, x, yt + 1 - alto, AMAR[1])                         # puntitas doradas
        n += 1
    rect(L, x0, yt + 5, x1, yt + 5, HIERRO[1])
    rect(L, x0, yb - 3, x1, yb - 3, HIERRO[1])
    rect(L, x0, yb, x1, yb, HIERRO[0])
    for x in range(x0 + 1, x1 - 1, 6):                          # rulos
        P(L, x, yt + 7, HIERRO[1])
        P(L, x + 1, yt + 8, HIERRO[1])
        P(L, x + 1, yb - 5, HIERRO[1])
        P(L, x, yb - 6, HIERRO[1])


def regadera(img, rx, ry):
    """La regadera de Susana, esperando en el patio."""
    L = capa()
    t = tn("#5a7868", "#7f9a8a", "#b4cdb8")
    rect(L, rx, ry - 6, rx + 6, ry, t[1])
    rect(L, rx, ry - 6, rx + 1, ry, t[2])
    rect(L, rx + 5, ry - 6, rx + 6, ry, t[0])
    rect(L, rx, ry - 7, rx + 6, ry - 7, t[2])
    for k in range(5):
        P(L, rx - 1 - k, ry - 2 - k, t[1])
    rect(L, rx - 7, ry - 8, rx - 5, ry - 7, t[2])
    for k in range(4):
        P(L, rx + 7 + (k in (1, 2)), ry - 5 + k, t[0])
    pegar(img, contornear(L, CONT))


def porton(img, R, XP, arriba, abajo):
    """El portón de Susana, al final de la calle: dos pilares blancos con farol, las hojas de hierro
    abiertas hacia adentro, el tapial tapado de jazmines y el patio iluminado del otro lado.
    Devuelve la capa de lo que va DELANTE de los personajes (pilar, hoja y tapial de abajo)."""
    frente = capa()
    y_ar, y_ab = TIERRA_Y0 - 1, TIERRA_Y1 + 3
    # el resplandor del patio: sobre las baldosas y derramado sobre la tierra
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot((xx - (XP + 40)) * 0.75, (yy - 194) * 1.4)
    banda = ((yy >= arriba[None, :]) & (yy <= abajo[None, :])) | ((xx >= XP + 12) & (yy >= 128))
    for radio, t in ((110, 0.2), (78, 0.28), (48, 0.36)):
        img.paste(aclarar(img, (d < radio) & banda, (255, 251, 230), t))
    # cosas del patio, al fondo
    maceta(img, XP + 50, 139, R, BLAN, grande=True, planta="jazmin")
    maceta(img, XP + 22, 137, R, ROSA)
    regadera(img, XP + 40, 166)
    enredadera(img, R, [(478, 134, 7), (476, 146, 7), (479, 158, 6), (474, 128, 6)], "jazmin", sep=4)
    # hoja y pilar del fondo
    L = capa()
    hoja_porton(L, XP + 13, XP + 36, y_ar - 28, y_ar - 1)
    pegar(img, L)
    L = capa()
    pilar(L, XP, y_ar - 32, y_ar + 1)
    pegar(img, contornear(L, CONT))
    enredadera(img, R, [(XP - 3, 150, 5), (XP - 4, 159, 5), (XP + 1, 142, 4), (XP - 2, 166, 4)], "jazmin",
               sep=4, cuantas=6)
    # --- delante de los personajes: pilar, hoja y tapial de abajo
    F = capa()
    rect(F, XP + 1, y_ab + 10, XP + 10, H, BLAN[2])              # tapial hasta el borde
    rect(F, XP + 1, y_ab + 10, XP + 3, H, BLAN[3])
    rect(F, XP + 9, y_ab + 10, XP + 10, H, BLAN[1])
    pilar(F, XP, y_ab - 22, y_ab + 12)
    F = contornear(F, CONT)
    hoja_porton(F, XP + 13, XP + 36, y_ab - 18, y_ab + 10)
    enr = capa()
    enredadera(enr, R, [(XP + 5, y_ab + 22, 7), (XP + 3, y_ab + 31, 8), (XP + 7, y_ab + 40, 8),
                        (XP + 4, y_ab + 48, 9), (XP - 4, y_ab + 16, 5), (XP - 5, y_ab + 28, 6)], "jazmin", sep=5)
    enredadera(enr, R, [(478, y_ab + 14, 7), (476, y_ab + 27, 8), (479, y_ab + 40, 8), (473, y_ab + 50, 8)],
               "jazmin", sep=4)
    maceta(enr, XP + 42, y_ab + 22, R, ROSAP, grande=True)
    maceta(enr, XP + 26, y_ab + 34, R, BLAN, grande=True, planta="jazmin")
    for lay in (F, enr):
        pegar(img, lay)
        pegar(frente, lay)
    return frente


# ----------------------------------------------------------------------------- la luz del sueño
def luz_dorada(img, numero):
    """Hora dorada de sueño: rayos anchos en diagonal desde arriba a la izquierda (bordes netos),
    y un velo dorado muy leve sobre todo, para que la paleta quede unida."""
    a = np.array(img).astype(float)
    alfa = a[:, :, 3].copy()
    yy, xx = np.mgrid[0:H, 0:W]
    oro = np.array([255, 236, 170.0])
    a[:, :, :3] += (oro - a[:, :, :3]) * 0.025
    u = xx - yy * 0.75 + numero * 60
    rayo = np.zeros((H, W))
    for centro, ancho, fuerza in ((40, 26, 0.12), (150, 14, 0.08), (235, 34, 0.12), (372, 18, 0.09),
                                  (455, 28, 0.11), (-60, 22, 0.1)):
        rayo = np.maximum(rayo, np.where(np.abs(u - centro) < ancho, fuerza, 0))
        rayo = np.maximum(rayo, np.where(np.abs(u - centro) < ancho * 0.5, fuerza * 1.6, 0))
    claro = np.array([255, 246, 205.0])
    a[:, :, :3] += (claro - a[:, :, :3]) * rayo[:, :, None]
    a[:, :, 3] = alfa
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


# ----------------------------------------------------------------------------- arbusto de jazmín
ARB_W, ARB_H = 40, 32
ARB_CIRC = [(20, 11, 10, 9), (11, 16, 9, 8), (29, 15, 9, 8), (7, 23, 7, 6.5), (33, 23, 7, 6.5),
            (15, 23, 9, 7.5), (25, 23, 9, 7.5), (20, 20, 9, 8)]
ARB_FLORES = [(20, 7), (10, 13), (30, 12), (20, 17), (6, 22), (34, 22), (27, 24), (13, 25)]
ARB_CHICAS = [(15, 10), (26, 8), (25, 17), (14, 18), (33, 16), (7, 17), (20, 26), (34, 27), (6, 27)]


def arbusto(estado):
    """Arbusto de jazmín, 40x32. estado: 'cerrado' (pimpollos), 'medio', 'abierto'."""
    R = random.Random(77)
    img = capa(ARB_W, ARB_H)
    # sombrita en el piso
    for x in range(4, 37):
        for y in (29, 30, 31):
            if (y == 29 and 8 < x < 33) or (y == 30) or (y == 31 and 7 < x < 34):
                P(img, x, y, c("#6f8a4e"))
    manchon(img, ARB_CIRC, VERDE_J, CONT_V, grano=0.22, sem=5)
    B = BLAN[1:] + [BLAN[3]]
    if estado == "cerrado":
        for i, (x, y) in enumerate(ARB_FLORES):
            sello(img, x, y, S_PIMPOLLO2 if i % 2 else S_PIMPOLLO, B)
        for i, (x, y) in enumerate(ARB_CHICAS):
            if i % 3 != 2:
                sello(img, x, y, S_PIMPOLLO, B)
    elif estado == "medio":
        for i, (x, y) in enumerate(ARB_FLORES):
            sello(img, x, y, S_JAZMIN_M if i % 2 == 0 else S_JAZMIN_CH, B)
        for i, (x, y) in enumerate(ARB_CHICAS):
            sello(img, x, y, S_PIMPOLLO2 if i % 2 else S_PIMPOLLO, B)
    else:
        for i, (x, y) in enumerate(ARB_CHICAS):
            sello(img, x, y, S_JAZMIN_CH if i % 3 else S_PIMPOLLO, B)
        for x, y in ARB_FLORES:
            sello(img, x, y, S_JAZMIN_G, B)
    return img


# ----------------------------------------------------------------------------- preview
def lucecitas(img, R, n=16):
    for _ in range(n):
        x, y = R.randint(6, W - 6), R.randint(20, H - 10)
        P(img, x, y, (255, 255, 240, 255))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P(img, x + dx, y + dy, (255, 244, 190, 255))


def preview(c1, c2, frente, arbustos):
    pj = RAIZ / "personajes"
    rena = Image.open(pj / "rena" / "rena_camina_derecha.png").convert("RGBA").crop((24, 0, 48, 48))
    rena2 = Image.open(pj / "rena" / "rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    duna = Image.open(pj / "duna" / "duna_camina_derecha.png").convert("RGBA").crop((0, 0, 24, 24))
    escenas = []
    for numero, fondo in ((1, c1), (2, c2)):
        e = fondo.copy()
        R = random.Random(numero)
        xs = ARBUSTOS_X[numero]
        for i, x in enumerate(xs):                # arriba: los del principio ya abiertos, después medio, cerrado
            est = "abierto" if i < len(xs) * 0.45 else ("medio" if i < len(xs) * 0.7 else "cerrado")
            if numero == 2:
                est = "abierto" if i < len(xs) - 2 else "medio"
            pegar(e, arbustos[est], x - ARB_W // 2, ARBUSTO_Y_ARRIBA - (x % 3) - ARB_H + 1)
        if numero == 1:
            pegar(e, rena2, 250 - 12, 192 - 47)
            pegar(e, rena, 214 - 12, 202 - 47)
            pegar(e, duna, 180 - 12, 208 - 23)
        else:
            pegar(e, rena2, 340 - 12, 190 - 47)
            pegar(e, rena, 372 - 12, 200 - 47)
            pegar(e, duna, 402 - 12, 208 - 23)
            pegar(e, frente)
        for i, x in enumerate(ARBUSTOS_X_ABAJO[numero]):
            est = "abierto" if (numero == 2 or i < 2) else "cerrado"
            pegar(e, arbustos[est], x - ARB_W // 2, ARBUSTO_Y_ABAJO - ARB_H + 1)
        lucecitas(e, R)
        escenas.append(e)
    pv = Image.new("RGBA", (W, H * 2 + 6), c("#4a2f2a"))
    pv.paste(escenas[0], (0, 0))
    pv.paste(escenas[1], (0, H + 6))
    return pv


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    c1, _ = calle_1()
    c2, frente = calle_2()
    c1.save(SALIDA / "calle_1.png")
    c2.save(SALIDA / "calle_2.png")
    frente.save(SALIDA / "calle_2_frente.png")
    arbustos = {}
    for estado in ("cerrado", "medio", "abierto"):
        arbustos[estado] = arbusto(estado)
        arbustos[estado].save(SALIDA / f"jazmin_arbusto_{estado}.png")
    pv = preview(c1, c2, frente, arbustos)
    pv.save(SALIDA / "preview_cuenca.png")
    pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save(SALIDA / "preview_cuenca_x3.png")
    # hoja de control de los arbustos, ampliada (no va al juego)
    hoja = Image.new("RGBA", (ARB_W * 3 + 16, ARB_H + 8), c("#a9c86e"))
    for i, estado in enumerate(("cerrado", "medio", "abierto")):
        pegar(hoja, arbustos[estado], 4 + i * (ARB_W + 4), 4)
    hoja.resize((hoja.width * 6, hoja.height * 6), Image.NEAREST).save(SALIDA / "preview_jazmin_arbustos.png")
    print("listo:", SALIDA)
    print("caminable sugerido (x, y, ancho, alto):", CAMINABLE)


if __name__ == "__main__":
    main()
