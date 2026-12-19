#!/usr/bin/env python3
"""El patio de Susana (el final del sueño) -- 480x270.

Regenera todo con:  python3 arte/fuentes/escenario_patio.py

Es el lugar más tierno del juego: el patio viejo de la abuela, en Cuenca. Una
pared entera cubierta de jazmín en flor, baldosas antiguas, macetas de todos los
tamaños, malvones, una glicina sobre la pérgola, el aljibe, un banquito, una
mesita con mantel y un limonero. Luz dorada de sueño.

Respeta scripts/zonas/sueno/patio.gd:
  limites = Rect2(24, 136, 432, 112)  -> los pies van de x 24..456, y 136..248
  marcas: susana (312, 176), centro (240, 190), entrada (40, 190); Susana arranca en (330, 168).
Todo lo que tiene volumen está FUERA de esa zona (contra la pared, en los bordes
o abajo de y=248), salvo `macetas_susana.png`, que va suelta (ver abajo).

Usa las herramientas y la paleta de escenario_cuarto.py (no se toca).

Salidas (en arte/escenarios/sueno/):
  patio_fondo.png          todo lo fijo: cielo, árboles, pared con jazmín, piso, macetas del fondo
  patio_glicina.png        capa ALTA: los racimos de glicina que cuelgan de la pérgola
  patio_limonero.png       capa ALTA: el limonero de la esquina de abajo a la derecha
  patio_frente.png         capa ALTA: la fila de macetas y flores del borde de abajo
  macetas_susana.png       las macetas de jazmín que Susana está regando (para ordenar por Y)
  petalo_cae.png           hoja de 4 cuadros de 5x5: un pétalo de jazmín girando
  lucecita.png             hoja de 3 cuadros de 5x5: una lucecita que titila
  mariposa.png             hoja de 4 cuadros de 7x6: una mariposa amarilla
  preview_patio.png        el patio armado con Rena y Duna, a 1x y a 3x
"""
import math
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cuarto import (  # noqa: E402
    h, R, P, capa, contornear, mezclar, tenir, pegar, recortar, sombra_rect,
    TINTA, OSC, M1, M2, M3, M4, A0, A1, A2, A3, C1, C2, C3, R1, R2, R3, V1, V2, V3,
    NAR, BARRO, BARRO2, SOL, SOMBRA, VACIO, ANCHO, ALTO, RAIZ)

SALIDA = RAIZ / "escenarios" / "sueno"

# --- Geometría -----------------------------------------------------------------
CIELO_Y = 38                 # hasta acá se ve el cielo; después, el remate de la pared
PISO_Y = 122                 # donde termina la pared y empieza el piso
LIMITES = (24, 136, 456, 248)
SUSANA = (330, 168)
MACETAS_SUSANA = (362, 173)  # abajo al centro del grupo de macetas que riega

# --- Paleta nueva (toda cálida) --------------------------------------------------
V0 = h("#2f4f3a")            # verde más oscuro (contorno de las plantas)
V00 = h("#274536")
V4 = h("#cfe09a")            # hoja al sol
# Las flores usan los mismos tonos que las calles de Cuenca (escenario_cuenca.py: LILA, ROSA, ROJO, CORAL)
L1, L2, L3, L4 = h("#7c62a8"), h("#a48ad4"), h("#c7b3ea"), h("#ebe0fa")   # lilas de la glicina
RS1, RS2, RS3 = h("#b8507c"), h("#e284a8"), h("#f6b8cc")                  # rosa
ROJO = (h("#8f2f3a"), h("#cf4a4a"), h("#ee7d6e"))
CORAL = (h("#c2543f"), h("#ee8a6a"), h("#f7b79a"))
CIELO1, CIELO2, CIELO3 = h("#ffe9b8"), h("#ffd9a0"), h("#fbc08c")
NUBE = h("#fff6dc")
# la casa de Susana es blanca (como se la ve desde la calle), con el zócalo pintado de salmón
PARED, PARED_L, PARED_S, PARED_Z = h("#fbeeda"), h("#fff8ec"), h("#efd9bf"), h("#eebb98")
LAD1, LAD2 = h("#cf8358"), h("#b96a48")
B_A, B_B, B_J, B_L, B_M = h("#f1cca0"), h("#e5ad84"), h("#c4835c"), h("#f8dcb4"), h("#c9845a")
POSTIGO1, POSTIGO2, POSTIGO3 = h("#c98a2a"), h("#f2c14e"), h("#f7d97e")   # amarillos, como en la calle
AGUA = h("#6d6aa0")
# árboles de atrás de la pared: más claritos, como velados por la luz
LEJOS = (h("#7f9a58"), h("#94ae62"), h("#b4c878"), h("#d6dc98"))
JAZ = (h("#2f5a41"), V1, h("#4f8052"), h("#7fa85e"))             # hojas del jazmín: oscuras y brillosas
CLARO = (V0, V1, V2, V3)                      # arbusto común
SOLEADO = (V0, V2, V3, V4)                    # glicina, malvones: verde tierno
MACETAS = {
    "barro": (BARRO, BARRO2, M4),
    "crema": (C2, C3, C1),
    "amarilla": (A1, A0, A3),
    "rosa": (R2, R1, R3),
    "lata": (h("#c9a36a"), h("#a37c4a"), h("#ecd29a")),
}


# --- Flores ----------------------------------------------------------------------
def jazmin(d, x, y, tipo=0):
    """Un jazmín: estrellita blanca con el centro amarillo."""
    if tipo == 0:                                   # cruz de 3x3
        P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], C1)
        d.point((x, y), fill=A1)
    elif tipo == 1:                                 # estrella grande de 5 pétalos
        P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1), (x, y - 2), (x - 2, y), (x + 2, y),
              (x - 1, y + 2), (x + 1, y + 2), (x - 1, y - 1), (x + 1, y - 1), (x, y + 2 - 1)], C1)
        P(d, [(x - 2, y), (x + 2, y)], h("#f3ecd8"))
        d.point((x, y), fill=A1)
    elif tipo == 2:                                 # pimpollo (rosadito, como el jazmín del país)
        P(d, [(x, y), (x, y - 1)], C1)
        d.point((x, y + 1), fill=R3)
    else:                                           # florcita en x
        P(d, [(x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1), (x + 1, y + 1)], C1)
        d.point((x, y), fill=A2)


def bola(d, x, y, rx, ry, tonos):
    """Una flor redonda (malvón, hortensia, rosa): tonos = (oscuro, medio, luz)."""
    osc, med, luz = tonos
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=med)
    for yy in range(y - ry, y + ry + 1):
        for xx in range(x - rx, x + rx + 1):
            nx, ny = (xx - x) / (rx + 0.5), (yy - y) / (ry + 0.5)
            if nx * nx + ny * ny <= 1.0 and nx + ny > 0.55:
                d.point((xx, yy), fill=osc)
    d.point((x - max(1, rx // 2), y - max(1, ry // 2)), fill=luz)
    if rx >= 2:
        d.point((x - rx // 2 + 1, y - ry // 2), fill=luz)
        d.point((x + 1, y + 1), fill=osc)


def margarita(d, x, y, petalo=A2, centro=NAR):
    P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], petalo)
    d.point((x, y), fill=centro)


def racimo(d, x, y, largo, rng):
    """Un racimo de glicina que cuelga desde (x, y)."""
    for i in range(largo):
        ancho = 2 if i < largo * 0.55 else (1 if i < largo - 2 else 0)
        if i == 0:
            ancho = 1
        for dx in range(-ancho, ancho + 1):
            t = rng.random()
            c = L2
            if dx + (i % 2) > 1 or t < 0.18:
                c = L1
            elif dx < 0 and t > 0.45:
                c = L3
            if dx == -ancho and i % 3 == 1 and ancho:
                c = L4
            if abs(dx) == ancho and ancho == 2 and rng.random() < 0.3:
                continue
            d.point((x + dx + (1 if (i // 3) % 2 and ancho == 2 else 0) * 0, y + i), fill=c)


# --- Follaje ---------------------------------------------------------------------
def mata(img, cx, cy, rx, ry, pal, rng):
    """Un copete de hojas con volumen: luz arriba a la izquierda, sombra abajo a la derecha."""
    px = img.load()
    fase = rng.random() * 6.28
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < img.size[0] and 0 <= y < img.size[1]):
                continue
            nx, ny = (x - cx) / rx, (y - cy) / ry
            r2 = nx * nx + ny * ny
            lim = 1.0 + 0.16 * math.sin(math.atan2(ny, nx) * 5 + fase)
            if r2 > lim * lim:
                continue
            t = nx * 0.75 + ny * 0.75
            c = pal[2]
            if t > 0.38:
                c = pal[1]
            if r2 > 0.62 * lim * lim and t > 0.45:
                c = pal[0]
            if (nx + 0.36) ** 2 + (ny + 0.42) ** 2 < 0.2:
                c = pal[3]
            px[x, y] = c
    # hojitas sueltas: muescas de luz y de sombra para que no quede una pelota lisa
    for _ in range(max(2, int(rx * ry / 9))):
        x = int(cx + rng.uniform(-rx, rx) * 0.75)
        y = int(cy + rng.uniform(-ry, ry) * 0.75)
        if 1 <= x < img.size[0] - 1 and 1 <= y < img.size[1] - 1 and px[x, y][3]:
            if rng.random() < 0.5:
                px[x, y] = pal[3]
                if px[x + 1, y][3]:
                    px[x + 1, y] = pal[3]
            else:
                px[x, y] = pal[1]
                if px[x, y + 1][3]:
                    px[x, y + 1] = pal[1]


def puntos_en(mascara, n, rng, sep=4, caja=None):
    """n puntos al azar sobre los píxeles opacos de la capa, separados `sep` px."""
    w, alto = mascara.size
    px = mascara.load()
    x0, y0, x1, y1 = caja or (0, 0, w - 1, alto - 1)
    puntos, intentos = [], 0
    while len(puntos) < n and intentos < n * 40:
        intentos += 1
        x, y = rng.randint(x0, x1), rng.randint(y0, y1)
        if not (2 <= x < w - 2 and 2 <= y < alto - 2):
            continue
        if not all(px[x + dx, y + dy][3] for dx, dy in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2))):
            continue
        if any(abs(x - a) < sep and abs(y - b) < sep for a, b in puntos):
            continue
        puntos.append((x, y))
    return puntos


# --- Macetas ---------------------------------------------------------------------
def maceta(img, cx, base, pw, ph, color="barro"):
    """Maceta de frente: borde arriba y cuerpo que se angosta. (cx, base) = abajo al centro."""
    med, osc, luz = MACETAS[color]
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = cx - pw // 2, cx - pw // 2 + pw - 1
    y0 = base - ph + 1
    borde = 2 if ph >= 7 else 1
    R(d, x0, y0, x1, y0 + borde - 1, med)
    R(d, x0, y0, x1, y0, luz)
    R(d, x0 + 1, y0 + borde, x1 - 1, base - 2, med)
    R(d, x0 + 2, base - 1, x1 - 2, base, med)
    R(d, x0 + 1, y0 + borde, x1 - 1, y0 + borde, osc)                 # sombra del borde
    R(d, x1 - max(1, pw // 4), y0 + borde, x1 - 1, base - 2, osc)     # lado en sombra
    R(d, x1 - max(1, pw // 4) - 1, base - 1, x1 - 2, base, osc)
    if pw >= 8:
        R(d, x0 + 2, y0 + borde + 1, x0 + 2, base - 3, luz)
    if color == "lata":                                             # la lata de aceite vieja
        R(d, x0 + 1, y0 + borde + 2, x1 - 1, y0 + borde + 2, R2)
    pegar(img, contornear(c))


def planta(img, cx, base, tipo, pw=12, ph=10, color="barro", rng=None, alto=None):
    """Una maceta con su planta. Devuelve nada: pinta sobre `img`."""
    rng = rng or random.Random(cx * 31 + base)
    maceta(img, cx, base, pw, ph, color)
    tope = base - ph                           # donde asoma la tierra
    f = capa()
    flores = capa()
    df = ImageDraw.Draw(flores)
    if tipo == "helecho":
        d = ImageDraw.Draw(f)
        largo = alto or pw + 4
        for k in range(9):
            ang = math.radians(-170 + k * 20 + rng.uniform(-6, 6))
            px_, py_ = cx, tope
            for s in range(largo):
                t = s / largo
                x = cx + math.cos(ang) * s * 0.9
                y = tope + math.sin(ang) * s * 0.9 + t * t * largo * 0.55
                d.line([(px_, py_), (x, y)], fill=V2 if k % 2 else V3)
                if s % 2 == 0:
                    d.point((x, y - 1), fill=V3)
                    d.point((x, y + 1), fill=V1)
                px_, py_ = x, y
        pegar(img, contornear(f, V0))
        return
    if tipo == "lavanda":
        d = ImageDraw.Draw(f)
        n = max(4, pw // 2)
        for k in range(n):
            x = cx - pw // 2 + 1 + round(k * (pw - 2) / (n - 1))
            alt = (alto or 12) + rng.randint(-3, 2)
            inc = (x - cx) / max(1, pw) * 5
            d.line([(x, tope + 1), (x + inc, tope - alt)], fill=V2)
            for s in range(4):
                df.point((round(x + inc), tope - alt - s), fill=L2 if s % 2 else L1)
            df.point((round(x + inc), tope - alt - 4), fill=L3)
        mata(f, cx, tope - 1, pw / 2 + 1, 3, CLARO, rng)
        pegar(img, contornear(f, V0))
        pegar(img, flores)
        return

    pal = {"jazmin": JAZ, "malvon": SOLEADO, "hortensia": CLARO, "margarita": CLARO,
           "rosa": CLARO, "alegria": SOLEADO}[tipo]
    ancho = pw + (8 if tipo == "jazmin" else 6)
    alt = alto or (pw + 4 if tipo == "jazmin" else pw // 2 + 5)
    # copetes de abajo hacia arriba (los de arriba van adelante: se ve la luz de cada uno)
    n = max(3, ancho * alt // 40)
    copetes = []
    for k in range(n):
        t = k / max(1, n - 1)
        y = tope - 2 - t * (alt - 6)
        amp = (ancho / 2 - 3) * (1.0 - 0.55 * t * t)
        x = cx + rng.uniform(-amp, amp)
        copetes.append((x, y, rng.uniform(4, 6.5), rng.uniform(3.5, 5)))
    copetes.append((cx - ancho / 2 + 4, tope - 2, 4.5, 3.5))
    copetes.append((cx + ancho / 2 - 4, tope - 2, 4.5, 3.5))
    copetes.sort(key=lambda m: -m[1])
    for x, y, rx, ry in copetes:
        mata(f, x, y, rx, ry, pal, rng)
    cont = contornear(f, V0)
    pegar(img, cont)
    caja = f.getbbox()
    if tipo == "jazmin":
        for x, y in puntos_en(f, max(5, ancho * alt // 22), rng, 4, caja):
            jazmin(df, x, y, rng.choice((0, 0, 0, 1, 2, 3)))
    elif tipo == "malvon":
        tonos = rng.choice((ROJO, (RS1, RS2, RS3), CORAL))
        for x, y in puntos_en(f, max(3, ancho // 4), rng, 5, (caja[0], caja[1] - 2, caja[2], caja[1] + alt // 2)):
            df.line([(x, y), (x, y - 4)], fill=V1)
            bola(df, x, y - 5, 2, 2, tonos)
    elif tipo == "hortensia":
        tonos = rng.choice(((L1, L2, L3), (RS1, RS2, RS3), (L1, L2, L3)))
        for x, y in puntos_en(f, max(3, ancho // 5), rng, 6, caja):
            bola(df, x, y, 3, 2, tonos)
            df.point((x + 1, y - 1), fill=tonos[2])
    elif tipo == "margarita":
        for x, y in puntos_en(f, max(5, ancho // 2), rng, 4, caja):
            margarita(df, x, y)
    elif tipo == "rosa":
        for x, y in puntos_en(f, max(4, ancho // 3), rng, 5, caja):
            bola(df, x, y, 1, 1, (R1, R2, R3))
    elif tipo == "alegria":
        tonos = rng.choice(((RS1, RS2, RS3), CORAL, (C3, C1, C1)))
        for x, y in puntos_en(f, max(6, ancho // 2), rng, 4, caja):
            margarita(df, x, y, tonos[1], tonos[2] if tonos[1] != C1 else A1)
    pegar(img, flores)


# --- Cielo y árboles de atrás ------------------------------------------------------
def pintar_cielo(img):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, CIELO_Y + 4, CIELO1)
    R(d, 0, 16, ANCHO - 1, CIELO_Y + 4, CIELO2)
    for x in range(0, ANCHO, 2):                         # borde tramado entre las dos franjas
        d.point((x + 1, 15), fill=CIELO2)
        d.point((x, 16), fill=CIELO1)
    R(d, 0, 30, ANCHO - 1, CIELO_Y + 4, CIELO3)
    for x in range(0, ANCHO, 2):
        d.point((x, 29), fill=CIELO3)
        d.point((x + 1, 30), fill=CIELO2)
    for x0, y0, w in ((150, 6, 30), (168, 9, 22), (300, 4, 24), (310, 7, 34), (232, 20, 18)):   # nubes
        R(d, x0, y0, x0 + w, y0 + 1, NUBE)
        R(d, x0 + 3, y0 - 1, x0 + w - 5, y0 - 1, NUBE)
    # el sol, bajito, entre los árboles
    d.ellipse([258, 12, 278, 32], fill=h("#fff3c4"))
    d.ellipse([261, 15, 275, 29], fill=h("#fffbe6"))


def arbol_lejos(img, cx, cy, rx, ry, flor, rng):
    """Copa de un árbol del otro lado de la pared; `flor` = tonos de sus flores o None."""
    f = capa()
    d = ImageDraw.Draw(f)
    R(d, cx - 1, cy, cx + 1, CIELO_Y + 3, h("#a87850"))
    n = int(rx * ry / 14)
    copetes = [(cx + rng.uniform(-rx, rx) * 0.8, cy + rng.uniform(-ry, ry) * 0.75,
                rng.uniform(6, 9), rng.uniform(5, 7)) for _ in range(n)]
    copetes.sort(key=lambda m: -m[1])
    for x, y, a, b in copetes:
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1.0:
            mata(f, x, y, a, b, LEJOS, rng)
    pegar(img, contornear(f, h("#6f8650")))
    if flor:
        d = ImageDraw.Draw(img)
        for x, y in puntos_en(f, int(rx * ry / 5), rng, 3):
            if y < CIELO_Y + 2:
                d.point((x, y), fill=flor[rng.randint(0, 1)])
                if rng.random() < 0.5:
                    d.point((x + 1, y), fill=flor[1])
                if rng.random() < 0.3:
                    d.point((x, y - 1), fill=flor[2])


# --- Pared -------------------------------------------------------------------------
def pintar_pared(img, rng):
    d = ImageDraw.Draw(img)
    R(d, 0, CIELO_Y + 4, ANCHO - 1, PISO_Y - 1, PARED)
    # manchas del revoque viejo: parches claros y húmedos, siempre planos
    for _ in range(26):
        x, y = rng.randint(0, ANCHO), rng.randint(CIELO_Y + 8, PISO_Y - 16)
        w, alto = rng.randint(8, 26), rng.randint(3, 8)
        c = PARED_L if rng.random() < 0.6 else PARED_S
        d.ellipse([x, y, x + w, y + alto], fill=c)
    # ladrillos que asoman donde se cayó el revoque
    for bx, by, filas in ((30, 86, 4), (432, 64, 3), (452, 98, 3), (16, 60, 2)):
        for f_ in range(filas):
            corr = 4 if f_ % 2 else 0
            for k in range(3 - (f_ % 2) + (1 if f_ in (1, 2) else 0)):
                x = bx + corr + k * 9 - (4 if f_ in (1, 2) else 0)
                R(d, x, by + f_ * 5, x + 7, by + f_ * 5 + 3, LAD1)
                R(d, x, by + f_ * 5 + 3, x + 7, by + f_ * 5 + 3, LAD2)
                R(d, x, by + f_ * 5, x + 7, by + f_ * 5, h("#e09a6e"))
    # zócalo
    R(d, 0, PISO_Y - 12, ANCHO - 1, PISO_Y - 1, PARED_Z)
    R(d, 0, PISO_Y - 12, ANCHO - 1, PISO_Y - 12, h("#f6cfae"))
    R(d, 0, PISO_Y - 13, ANCHO - 1, PISO_Y - 13, h("#d99a76"))
    R(d, 0, PISO_Y - 2, ANCHO - 1, PISO_Y - 1, h("#d99a76"))
    for x in range(0, ANCHO, 23):
        d.point((x + rng.randint(0, 8), PISO_Y - rng.randint(4, 10)), fill=h("#e0a682"))
    # remate de la pared: una hilera de ladrillos de canto
    R(d, 0, CIELO_Y, ANCHO - 1, CIELO_Y + 4, LAD1)
    R(d, 0, CIELO_Y, ANCHO - 1, CIELO_Y, h("#eaa97c"))
    R(d, 0, CIELO_Y + 4, ANCHO - 1, CIELO_Y + 4, LAD2)
    for x in range(5, ANCHO, 10):
        R(d, x, CIELO_Y + 1, x, CIELO_Y + 3, LAD2)
    R(d, 0, CIELO_Y - 1, ANCHO - 1, CIELO_Y - 1, TINTA)
    R(d, 0, CIELO_Y + 5, ANCHO - 1, CIELO_Y + 5, TINTA)
    R(d, 0, CIELO_Y + 6, ANCHO - 1, CIELO_Y + 7, h("#e6cdb0"))


def dibujar_ventana(img, x0=102, y0=56, x1=137, y1=99):
    """Ventana vieja de la casa: postigos verdes abiertos, visillo y jardinera con malvones."""
    c = capa()
    d = ImageDraw.Draw(c)
    # postigos abiertos a los costados
    for px0 in (x0 - 13, x1 + 3):
        R(d, px0, y0, px0 + 10, y1, POSTIGO2)
        R(d, px0, y0, px0 + 10, y0, POSTIGO3)
        R(d, px0 + 8, y0 + 1, px0 + 10, y1, POSTIGO1)
        for y in range(y0 + 3, y1 - 1, 3):
            R(d, px0 + 2, y, px0 + 7, y, POSTIGO1)
            R(d, px0 + 2, y + 1, px0 + 7, y + 1, POSTIGO3)
        R(d, px0 + 1, (y0 + y1) // 2, px0 + 9, (y0 + y1) // 2 + 1, POSTIGO2)
    # marco
    R(d, x0, y0, x1, y1, C2)
    R(d, x0, y0, x1, y0, C1)
    R(d, x1, y0, x1, y1, C3)
    # adentro: la casa a contraluz, cálida
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, h("#b9774e"))
    R(d, x0 + 2, y0 + 2, x1 - 2, y0 + 12, h("#a8643f"))
    # visillo de encaje recogido
    for lado in (0, 1):
        for k in range(13):
            y = y0 + 2 + k * 3
            ancho = max(3, 13 - k)
            xa = x0 + 2 if lado == 0 else x1 - 2 - ancho + 1
            R(d, xa, y, xa + ancho - 1, y + 2, C1)
            R(d, xa, y + 2, xa + ancho - 1, y + 2, C2)
            if k % 2:
                d.point((xa + ancho // 2, y + 1), fill=C3)
    # cruz del medio
    cx = (x0 + x1) // 2
    R(d, cx, y0 + 2, cx + 1, y1 - 2, C2)
    R(d, x0 + 2, y0 + 20, x1 - 2, y0 + 21, C2)
    R(d, x0 + 2, y0 + 21, x1 - 2, y0 + 21, C3)
    # alféizar
    R(d, x0 - 3, y1 + 1, x1 + 3, y1 + 3, C2)
    R(d, x0 - 3, y1 + 1, x1 + 3, y1 + 1, C1)
    R(d, x0 - 3, y1 + 3, x1 + 3, y1 + 3, C3)
    pegar(img, contornear(c))
    # jardinera con malvones colgando de la ventana
    j = capa()
    dj = ImageDraw.Draw(j)
    R(dj, x0, y1 - 3, x1, y1, M3)
    R(dj, x0, y1 - 3, x1, y1 - 3, M4)
    R(dj, x0, y1, x1, y1, M2)
    for x in range(x0 + 5, x1, 8):
        R(dj, x, y1 - 2, x, y1 - 1, M2)
    pegar(img, contornear(j))
    f = capa()
    rng = random.Random(77)
    for k in range(7):
        mata(f, x0 + 2 + k * 5.5, y1 - 6 + (k % 2), 4.5, 3.5, SOLEADO, rng)
    for k in (0, 3, 6):                                   # gajos que cuelgan
        mata(f, x0 + 3 + k * 5, y1 + 4 + (k % 2) * 2, 3, 3, SOLEADO, rng)
    pegar(img, contornear(f, V0))
    d2 = ImageDraw.Draw(img)
    for k, tonos in enumerate((ROJO, (RS1, RS2, RS3), ROJO, CORAL, (RS1, RS2, RS3), ROJO)):
        bola(d2, x0 + 4 + k * 6, y1 - 9 - (k % 2) * 2, 2, 2, tonos)
    bola(d2, x0 + 3, y1 + 5, 1, 1, (RS1, RS2, RS3))
    bola(d2, x1 - 3, y1 + 6, 1, 1, (R1, R2, R3))


def enredadera(rng):
    """La pared de jazmín: copetes de hojas oscuras que la cubren casi entera."""
    f = capa()

    def cubre(x, y):
        if 84 < x < 154 and 48 < y < 112:                           # deja ver la ventana
            return False
        if y > 104 + 6 * math.sin(x / 19.0) + 4 * math.sin(x / 7.0 + 1):   # borde de abajo, ondulado
            return False
        if math.sin(x / 21.0 + 0.6) < 0.1 and y < 50 + 3 * math.sin(x / 5.0):   # a veces desborda el remate
            return False
        if x > 404:                                                 # a la derecha sólo cuelga de arriba
            return y < 62 + 9 * math.sin(x / 8.0) - (x - 404) * 0.12
        if x < 80:                                                  # a la izquierda está la glicina
            return y < 58 + 8 * math.sin(x / 9.0)
        return True

    copetes = []
    for gy in range(33, 118, 6):
        for gx in range(-6, 486, 8):
            x, y = gx + rng.uniform(-3, 3) + (4 if (gy // 6) % 2 else 0), gy + rng.uniform(-2.5, 2.5)
            if cubre(x, y) and rng.random() > 0.06:
                copetes.append((x, y, rng.uniform(6, 9), rng.uniform(4.5, 6.5)))
    # gajos sueltos que cuelgan y bajan por la pared
    for x, y0, largo in ((158, 108, 6), (150, 50, 10), (200, 112, 6), (286, 112, 7), (352, 110, 8),
                         (414, 66, 26), (446, 58, 18), (468, 60, 30), (20, 62, 14), (48, 64, 10)):
        for s in range(0, largo, 5):
            copetes.append((x + 2 * math.sin(s / 4.0), y0 + s, 3.5, 3.2))
    copetes.sort(key=lambda m: m[1])
    for x, y, rx, ry in copetes:
        mata(f, x, y, rx, ry, JAZ, rng)
    return f


def flores_enredadera(img, f, rng):
    d = ImageDraw.Draw(img)
    # ramilletes: el jazmín florece en grupos
    usados = []
    for cx, cy in puntos_en(f, 120, rng, 11):
        for _ in range(rng.randint(3, 6)):
            x, y = cx + rng.randint(-6, 6), cy + rng.randint(-4, 4)
            if not (2 <= x < ANCHO - 2 and 2 <= y < ALTO - 2) or not f.getpixel((x, y))[3]:
                continue
            if any(abs(x - a) < 4 and abs(y - b) < 4 for a, b in usados):
                continue
            usados.append((x, y))
            jazmin(d, x, y, rng.choice((0, 0, 1, 1, 2, 3)))
    for x, y in puntos_en(f, 150, rng, 4):
        if any(abs(x - a) < 4 and abs(y - b) < 4 for a, b in usados):
            continue
        usados.append((x, y))
        jazmin(d, x, y, rng.choice((0, 0, 0, 2, 3)))


def maceta_colgante(img, cx, y, tipo, rng):
    """Macetita colgada de un gancho en la pared."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.line([(cx, y - 12), (cx - 4, y - 5)], fill=M2)
    d.line([(cx, y - 12), (cx + 4, y - 5)], fill=M2)
    d.point((cx, y - 13), fill=M1)
    pegar(img, c)
    maceta(img, cx, y, 9, 6, "barro")
    f = capa()
    pal = SOLEADO
    for dx, dy, a, b in ((-3, -7, 4, 3), (3, -7, 4, 3), (0, -9, 4, 3), (-6, -2, 3, 3), (6, -1, 3, 3), (-7, 3, 2.5, 3),
                         (7, 4, 2.5, 3)):
        mata(f, cx + dx, y + dy, a, b, pal, rng)
    pegar(img, contornear(f, V0))
    d = ImageDraw.Draw(img)
    tonos = {"rosa": (RS1, RS2, RS3), "roja": ROJO, "lila": (L1, L2, L3)}[tipo]
    for dx, dy in ((-4, -9), (2, -10), (-7, -1), (7, 1), (5, -6), (-7, 5), (8, 6), (-1, -6)):
        bola(d, cx + dx, y + dy, 1, 1, tonos)


# --- Pérgola con glicina (arriba a la izquierda) -----------------------------------
PERGOLA_X1 = 78


def dibujar_pergola(img):
    """La madera de la pérgola: viga del frente, tirantes que van a la pared y un poste."""
    c = capa()
    d = ImageDraw.Draw(c)
    for x in range(6, PERGOLA_X1 - 4, 14):                     # tirantes (van hacia el fondo)
        R(d, x, CIELO_Y - 2, x + 2, 50, M2)
        R(d, x, CIELO_Y - 2, x, 50, M3)
    R(d, 0, 49, PERGOLA_X1, 53, M3)                            # viga del frente
    R(d, 0, 49, PERGOLA_X1, 49, M4)
    R(d, 0, 53, PERGOLA_X1, 53, M2)
    R(d, PERGOLA_X1 - 6, 54, PERGOLA_X1 - 2, 134, M3)          # poste
    R(d, PERGOLA_X1 - 6, 54, PERGOLA_X1 - 6, 134, M4)
    R(d, PERGOLA_X1 - 3, 54, PERGOLA_X1 - 2, 134, M2)
    R(d, PERGOLA_X1 - 6, 54, PERGOLA_X1 - 2, 55, M2)
    R(d, PERGOLA_X1 - 7, 132, PERGOLA_X1 - 1, 134, M2)
    pegar(img, contornear(c))
    # el tronco retorcido de la glicina trepando por el poste
    t = capa()
    d = ImageDraw.Draw(t)
    for y in range(56, 133):
        x = PERGOLA_X1 - 4 + round(2.6 * math.sin(y / 6.0))
        d.point((x, y), fill=h("#8a6a4a"))
        if y % 3 == 0:
            d.point((x + 1, y), fill=h("#b08a62"))
    pegar(img, t)


def capa_glicina(rng):
    """Capa alta: el follaje sobre la pérgola y los racimos lilas que cuelgan."""
    f = capa()
    copetes = []
    for gx in range(-4, PERGOLA_X1 + 14, 7):
        for gy in (30, 36, 42, 48):
            if gx > PERGOLA_X1 - 6 and gy < 40:
                continue
            copetes.append((gx + rng.uniform(-2, 2), gy + rng.uniform(-2, 2), rng.uniform(5.5, 8), rng.uniform(4, 5.5)))
    for x, y in ((90, 44), (98, 47), (106, 44), (114, 47), (84, 50), (122, 44)):     # se estira por el remate
        copetes.append((x, y, 5, 3.5))
    copetes.sort(key=lambda m: m[1])
    for x, y, rx, ry in copetes:
        mata(f, x, y, rx, ry, SOLEADO, rng)
    out = contornear(f, V0)
    d = ImageDraw.Draw(out)
    r = capa()
    dr = ImageDraw.Draw(r)
    xs = list(range(3, PERGOLA_X1 + 8, 6)) + [92, 101, 110, 119]
    for i, x in enumerate(xs):
        x += rng.randint(-1, 1)
        largo = rng.randint(11, 24) if x < PERGOLA_X1 else rng.randint(7, 12)
        y0 = 50 + rng.randint(-2, 3) if x < PERGOLA_X1 + 8 else 48 + rng.randint(0, 2)
        racimo(dr, x, y0, largo, rng)
    for i in range(10):                                         # racimos cortitos entre las hojas
        racimo(dr, rng.randint(4, PERGOLA_X1), rng.randint(30, 44), rng.randint(5, 8), rng)
    out.alpha_composite(contornear(r, h("#5a4a8a")))
    for _ in range(14):                                         # hojitas al sol
        x, y = rng.randint(2, PERGOLA_X1 + 6), rng.randint(27, 48)
        if f.getpixel((x, y))[3]:
            d.point((x, y), fill=V4)
    return out


# --- Piso --------------------------------------------------------------------------
def pintar_piso(img, rng):
    """Baldosas calcáreas viejas, en damero, con su rombo en el medio; gastadas y con pastito."""
    d = ImageDraw.Draw(img)
    R(d, 0, PISO_Y, ANCHO - 1, ALTO - 1, B_A)
    T = 16
    for j, y in enumerate(range(PISO_Y, ALTO, T)):
        for i, x in enumerate(range(-8, ANCHO, T)):
            clara = (i + j) % 2 == 0
            base = B_A if clara else B_B
            gastada = rng.random()
            if gastada < 0.14:
                base = mezclar(base, SOMBRA, 0.07)
            elif gastada > 0.86:
                base = mezclar(base, SOL, 0.12)
            R(d, x, y, x + T - 1, y + T - 1, base)
            R(d, x, y, x + T - 2, y, mezclar(base, h("#fff1c1"), 0.28))          # canto con luz
            R(d, x, y, x, y + T - 2, mezclar(base, h("#fff1c1"), 0.18))
            R(d, x + T - 1, y, x + T - 1, y + T - 1, B_J)                        # juntas
            R(d, x, y + T - 1, x + T - 1, y + T - 1, B_J)
            # rombo del medio (más clarito en las oscuras, más oscuro en las claras)
            cm = B_M if clara else B_L
            cx, cy = x + 7, y + 7
            if not clara and rng.random() > 0.1:
                for k, w in enumerate((0, 1, 1, 0)):
                    R(d, cx - w, cy - 1 + k, cx + 1 + w, cy - 1 + k, mezclar(base, cm, 0.7))
            # esquinitas
            if clara:
                cq = mezclar(base, SOMBRA, 0.12)
                P(d, [(x + 2, y + 2), (x + T - 4, y + 2), (x + 2, y + T - 4), (x + T - 4, y + T - 4)], cq)
            # rajaduras
            if rng.random() < 0.09:
                x0, y0 = x + rng.randint(2, 6), y + rng.randint(1, 4)
                for s in range(rng.randint(4, 8)):
                    d.point((x0 + s, y0 + s // 2 + (s % 3 == 0)), fill=B_J)
    # franja de sombra al pie de la pared
    sombra_rect(img, 0, PISO_Y, ANCHO - 1, PISO_Y + 2, 0.2)
    # pastito y musgo en las juntas
    for _ in range(110):
        i, j = rng.randint(0, ANCHO // T), rng.randint(0, (ALTO - PISO_Y) // T)
        x, y = -8 + i * T + T - 1, PISO_Y + j * T + T - 1
        if rng.random() < 0.5:
            x += rng.randint(-12, 0)
        else:
            y += rng.randint(-12, 0)
        if not (0 <= x < ANCHO and PISO_Y <= y < ALTO):
            continue
        d.point((x, y), fill=V2)
        if rng.random() < 0.6:
            d.point((x + 1, y), fill=V3)
        if rng.random() < 0.35:
            d.point((x, y - 1), fill=V3)
        if rng.random() < 0.12:
            margarita(d, x, y - 2, C1, A1)


def luz_del_piso(img):
    """Rayos de sol de tarde que cruzan el patio en diagonal (teñido plano, sin degradé)."""
    for x0, ancho, k in ((92, 44, 0.22), (150, 20, 0.16), (214, 62, 0.24), (300, 26, 0.16), (356, 46, 0.2)):
        tenir(img, [(x0, PISO_Y + 1), (x0 + ancho, PISO_Y + 1), (x0 + ancho + 74, ALTO), (x0 + 74, ALTO)], SOL, k)
    tenir(img, [(232, PISO_Y + 1), (258, PISO_Y + 1), (258 + 74, ALTO), (232 + 74, ALTO)], h("#fff6c8"), 0.10)


def petalos_en_el_piso(img, rng):
    d = ImageDraw.Draw(img)
    def tirar(n, x0, y0, x1, y1, colores):
        for _ in range(n):
            x, y = rng.randint(x0, x1), rng.randint(y0, y1)
            c = rng.choice(colores)
            d.point((x, y), fill=c)
            if rng.random() < 0.45:
                d.point((x + 1, y), fill=c)
    tirar(90, 96, PISO_Y + 2, 470, 150, (C1, C1, h("#fff3d6"), R3))        # al pie del jazmín
    tirar(70, 24, 150, 456, 262, (C1, C1, h("#fff3d6")))
    tirar(46, 0, PISO_Y + 2, 110, 168, (L3, L2, L4))                        # bajo la glicina
    tirar(18, 400, 200, 478, 268, (C1, A3))                                 # azahares del limonero
    for x, y in ((180, 160), (268, 214), (120, 226), (392, 186), (306, 150), (70, 150), (228, 172)):
        jazmin(d, x, y, 0)                                                  # jazmines caídos enteros


# --- Muebles del fondo ---------------------------------------------------------------
def dibujar_banco(img, x0=162, base=135):
    """Banquito de jardín de madera pintada de blanco, con un almohadón amarillo."""
    c = capa()
    d = ImageDraw.Draw(c)
    x1 = x0 + 43
    for x in (x0, x1 - 2):                                           # parantes
        R(d, x, base - 26, x + 2, base, C2)
        R(d, x + 2, base - 26, x + 2, base, C3)
    for y in (base - 25, base - 20, base - 15):                      # listones del respaldo
        R(d, x0 + 3, y, x1 - 3, y + 2, C2)
        R(d, x0 + 3, y, x1 - 3, y, C1)
        R(d, x0 + 3, y + 2, x1 - 3, y + 2, C3)
    R(d, x0 - 1, base - 11, x1 + 1, base - 8, C1)                    # asiento
    for x in range(x0 + 6, x1, 8):
        R(d, x, base - 11, x, base - 9, C2)
    R(d, x0 - 1, base - 7, x1 + 1, base - 6, C3)
    for x in (x0 + 1, x1 - 3):                                       # patas de adelante
        R(d, x, base - 5, x + 2, base, C2)
        R(d, x + 2, base - 5, x + 2, base, C3)
    pegar(img, contornear(c))
    a = capa()
    d = ImageDraw.Draw(a)
    R(d, x0 + 4, base - 16, x0 + 16, base - 10, A1)                  # almohadón
    R(d, x0 + 4, base - 16, x0 + 15, base - 16, A2)
    R(d, x0 + 14, base - 15, x0 + 16, base - 10, A0)
    P(d, [(x0 + 7, base - 14), (x0 + 11, base - 12), (x0 + 9, base - 13)], A3)
    pegar(img, contornear(a))
    # una canasta con jazmines recién cortados
    k = capa()
    d = ImageDraw.Draw(k)
    bx = x0 + 26
    R(d, bx, base - 14, bx + 10, base - 10, M3)
    R(d, bx, base - 14, bx + 10, base - 14, M4)
    R(d, bx + 8, base - 13, bx + 10, base - 10, M2)
    for x in range(bx + 1, bx + 10, 2):
        d.point((x, base - 12), fill=M2)
    d.arc([bx + 1, base - 21, bx + 9, base - 11], 180, 360, fill=M2)
    pegar(img, contornear(k))
    f = capa()
    rng = random.Random(5)
    mata(f, bx + 5, base - 16, 5, 2.5, JAZ, rng)
    pegar(img, f)
    d = ImageDraw.Draw(img)
    for dx, dy, t in ((2, -17, 0), (5, -16, 1), (8, -17, 0), (4, -19, 3)):
        jazmin(d, bx + dx, base + dy, t)


def dibujar_mesa(img, cx=252, base=135):
    """Mesita redonda con mantel de encaje y borde amarillo; florero con jazmines y dos tacitas."""
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, cx - 9, base - 6, cx - 8, base, C3)                         # patas
    R(d, cx + 8, base - 6, cx + 9, base, C3)
    R(d, cx - 1, base - 6, cx, base - 1, C3)
    # caída del mantel
    d.polygon([(cx - 14, base - 18), (cx + 14, base - 18), (cx + 15, base - 6), (cx - 15, base - 6)], fill=C1)
    for x in range(cx - 15, cx + 16):
        if (x - cx) % 4 in (0, 1):                                   # festón
            d.point((x, base - 5), fill=C1)
        if (x - cx) % 6 == 3:                                        # pliegues
            R(d, x, base - 15, x, base - 7, C2)
    R(d, cx - 15, base - 9, cx + 15, base - 8, A2)                   # guarda amarilla
    for x in range(cx - 14, cx + 15, 3):
        d.point((x, base - 11), fill=A1)
    R(d, cx + 11, base - 16, cx + 15, base - 7, C2)
    # tapa (se ve desde arriba)
    d.ellipse([cx - 15, base - 25, cx + 15, base - 14], fill=C1)
    d.ellipse([cx - 11, base - 23, cx + 11, base - 16], outline=A2)
    d.arc([cx - 15, base - 25, cx + 15, base - 14], 0, 180, fill=C2)
    pegar(img, contornear(c))
    o = capa()
    d = ImageDraw.Draw(o)
    # florero de vidrio verde con jazmines
    R(d, cx - 2, base - 26, cx + 1, base - 20, h("#a8c8a0"))
    R(d, cx - 2, base - 26, cx - 2, base - 20, h("#d6ecc8"))
    R(d, cx - 1, base - 27, cx, base - 27, h("#a8c8a0"))
    # tacitas
    for tx in (cx - 10, cx + 6):
        R(d, tx, base - 21, tx + 3, base - 19, C1)
        R(d, tx, base - 21, tx + 3, base - 21, R3)
        d.point((tx + 4, base - 20), fill=C1)
        R(d, tx - 1, base - 18, tx + 4, base - 18, C2)
    pegar(img, contornear(o))
    f = capa()
    rng = random.Random(9)
    for dx, dy in ((-3, -31), (2, -32), (0, -35), (-1, -29), (4, -29)):
        mata(f, cx + dx, base + dy, 3.5, 3, JAZ, rng)
    pegar(img, contornear(f, V0))
    d = ImageDraw.Draw(img)
    for dx, dy, t in ((-4, -32, 1), (1, -36, 0), (3, -31, 1), (-1, -30, 0), (5, -28, 2), (-5, -28, 3), (0, -33, 2)):
        jazmin(d, cx + dx, base + dy, t)


def dibujar_silla(img, x0=274, base=134):
    """Sillita de madera, de frente, al lado de la mesa."""
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0, base - 26, x0 + 1, base, M3)
    R(d, x0 + 11, base - 26, x0 + 12, base, M3)
    R(d, x0 + 12, base - 26, x0 + 12, base, M2)
    R(d, x0 + 2, base - 25, x0 + 10, base - 23, M3)
    R(d, x0 + 2, base - 25, x0 + 10, base - 25, M4)
    R(d, x0 + 2, base - 20, x0 + 10, base - 19, M3)
    R(d, x0 + 5, base - 22, x0 + 7, base - 14, M3)
    R(d, x0 - 1, base - 13, x0 + 13, base - 10, h("#e8c98a"))        # asiento de paja
    for x in range(x0, x0 + 13, 2):
        d.point((x, base - 12), fill=A0)
    R(d, x0 - 1, base - 9, x0 + 13, base - 9, M2)
    R(d, x0 + 1, base - 4, x0 + 11, base - 4, M2)
    pegar(img, contornear(c))


def dibujar_aljibe(img, cx=426, base=136):
    """El aljibe: brocal de ladrillo, arco de hierro con la roldana y el balde, y jazmín trepando."""
    c = capa()
    d = ImageDraw.Draw(c)
    # arco de hierro
    hierro, hierro_l = h("#5a3a34"), h("#8a5a4a")
    R(d, cx - 13, base - 46, cx - 12, base - 18, hierro)
    R(d, cx + 12, base - 46, cx + 13, base - 18, hierro)
    d.arc([cx - 13, base - 58, cx + 13, base - 36], 180, 360, fill=hierro)
    d.arc([cx - 12, base - 57, cx + 12, base - 35], 180, 360, fill=hierro)
    d.line([(cx - 12, base - 47), (cx - 5, base - 55)], fill=hierro_l)
    for sx in (-1, 1):                                               # volutas
        d.arc([cx + sx * 8 - 3, base - 52, cx + sx * 8 + 3, base - 46], 0, 360, fill=hierro)
    R(d, cx - 1, base - 60, cx, base - 58, hierro)
    d.point((cx - 1, base - 61), fill=A1)
    # roldana, soga y balde
    d.ellipse([cx - 2, base - 50, cx + 2, base - 46], fill=M2)
    d.point((cx, base - 48), fill=M4)
    R(d, cx - 1, base - 56, cx, base - 51, hierro)
    R(d, cx + 2, base - 46, cx + 2, base - 32, h("#e8c98a"))
    R(d, cx, base - 31, cx + 5, base - 25, h("#c9a36a"))
    R(d, cx, base - 31, cx + 5, base - 31, h("#ecd29a"))
    R(d, cx + 4, base - 30, cx + 5, base - 25, h("#a37c4a"))
    R(d, cx, base - 28, cx + 5, base - 28, M2)
    # brocal: boca (elipse) y cuerpo de ladrillo
    d.ellipse([cx - 16, base - 13, cx + 16, base], fill=LAD1)
    R(d, cx - 16, base - 18, cx + 16, base - 7, LAD1)
    for fila in range(4):
        y = base - 14 + fila * 4
        corr = 4 if fila % 2 else 0
        medio = 16 if fila < 2 else (15 if fila == 2 else 12)
        R(d, cx - medio, y, cx + medio, y, LAD2)
        for x in range(cx - 16 + corr, cx + 16, 8):
            if abs(x - cx) < medio:
                R(d, x, y - 3, x, y - 1, LAD2)
    R(d, cx + 9, base - 15, cx + 16, base - 5, mezclar(LAD1, SOMBRA, 0.25))
    d.ellipse([cx - 17, base - 25, cx + 17, base - 13], fill=C2)      # borde de piedra
    d.ellipse([cx - 17, base - 26, cx + 17, base - 15], fill=C1)
    d.ellipse([cx - 12, base - 24, cx + 12, base - 17], fill=h("#5a3a44"))
    d.ellipse([cx - 10, base - 22, cx + 10, base - 17], fill=AGUA)
    R(d, cx - 5, base - 20, cx - 1, base - 20, h("#a8a4d0"))
    R(d, cx + 2, base - 19, cx + 4, base - 19, h("#a8a4d0"))
    d.arc([cx - 17, base - 26, cx + 17, base - 13], 20, 160, fill=C3)
    pegar(img, contornear(c))
    # el jazmín que trepa por el arco
    f = capa()
    rng = random.Random(21)
    for k in range(13):
        ang = math.pi * (1.02 + k * 0.058)
        mata(f, cx + math.cos(ang) * 13, base - 47 + math.sin(ang) * 12, 3.6, 3.2, JAZ, rng)
    for y in range(base - 46, base - 22, 5):
        mata(f, cx - 13 + math.sin(y / 3.0), y, 3.5, 3.2, JAZ, rng)
    mata(f, cx - 15, base - 22, 4, 3.5, JAZ, rng)
    pegar(img, contornear(f, V0))
    d = ImageDraw.Draw(img)
    for x, y in puntos_en(f, 16, rng, 4):
        jazmin(d, x, y, rng.choice((0, 0, 1, 2, 3)))


# --- Limonero (capa alta) --------------------------------------------------------------
LIMONERO = (440, 262)        # el pie del tronco


def dibujar_cantero_limonero(img):
    """El cantero de ladrillos del limonero, en la esquina (va en el fondo)."""
    cx, base = LIMONERO
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([cx - 20, base - 7, cx + 22, base + 9], fill=LAD1)
    d.ellipse([cx - 17, base - 6, cx + 19, base + 5], fill=h("#8a5a3e"))
    d.ellipse([cx - 14, base - 4, cx + 17, base + 4], fill=h("#a06a48"))
    for x in range(cx - 18, cx + 22, 7):
        R(d, x, base + 4, x, base + 8, LAD2)
    pegar(img, contornear(c))
    f = capa()
    rng = random.Random(31)
    for dx in (-13, -6, 8, 15):
        mata(f, cx + dx, base - 1 + (dx % 3), 3.5, 2.5, SOLEADO, rng)
    pegar(img, contornear(f, V0))
    d = ImageDraw.Draw(img)
    for dx, dy in ((-13, -2), (-6, 0), (9, -1), (15, 1), (-10, 1)):
        margarita(d, cx + dx, base + dy, RS2, A3)


def capa_limonero(rng):
    cx, base = LIMONERO
    t = capa()
    d = ImageDraw.Draw(t)
    for y in range(base - 38, base + 1):                              # tronco, apenas torcido
        x = cx + round(1.5 * math.sin((base - y) / 9.0))
        ancho = 2
        R(d, x - ancho, y, x + ancho, y, h("#8a5a3e"))
        d.point((x - ancho, y), fill=h("#b07a52"))
        d.point((x + ancho, y), fill=M1)
    d.line([(cx, base - 28), (cx - 12, base - 42)], fill=h("#8a5a3e"))
    d.line([(cx + 1, base - 30), (cx + 14, base - 44)], fill=h("#8a5a3e"))
    out = contornear(t)
    f = capa()
    ccx, ccy, rx, ry = cx + 2, base - 54, 34, 24
    copetes = []
    for _ in range(64):
        a, r = rng.uniform(0, 6.283), math.sqrt(rng.random())
        copetes.append((ccx + math.cos(a) * r * rx * 0.86, ccy + math.sin(a) * r * ry * 0.84,
                        rng.uniform(6, 9), rng.uniform(4.5, 6.5)))
    copetes.sort(key=lambda m: m[1])
    for x, y, a, b in copetes:
        mata(f, x, y, a, b, CLARO, rng)
    out.alpha_composite(contornear(f, V0))
    d = ImageDraw.Draw(out)
    for x, y in puntos_en(f, 15, rng, 9):                             # limones
        d.ellipse([x - 3, y - 2, x + 2, y + 3], fill=V0)
        d.ellipse([x - 2, y - 1, x + 1, y + 2], fill=A1)
        R(d, x - 2, y, x + 1, y + 1, A1)
        P(d, [(x - 1, y - 1), (x - 2, y), (x - 1, y)], A3)
        P(d, [(x + 1, y + 2), (x + 1, y + 1), (x, y + 2)], A0)
    for x, y in puntos_en(f, 22, rng, 6):                             # azahares
        jazmin(d, x, y, rng.choice((0, 3)))
    return out


# --- Macetas ---------------------------------------------------------------------------
def macetas_del_fondo(img, rng):
    """La hilera de macetas contra la pared y en los bordes (todas fuera de la zona caminable)."""
    # (cx, base, tipo, ancho, alto de la maceta, color)  -- de atrás para adelante
    fila = [
        (16, 133, "helecho", 14, 11, "barro"),
        (40, 134, "hortensia", 16, 12, "crema"),
        (60, 133, "malvon", 10, 8, "lata"),
        (96, 133, "malvon", 12, 9, "barro"),
        (114, 134, "alegria", 9, 7, "amarilla"),
        (130, 133, "jazmin", 13, 10, "barro"),
        (148, 135, "rosa", 9, 7, "crema"),
        (216, 134, "malvon", 13, 10, "barro"),
        (230, 135, "margarita", 8, 6, "lata"),
        (298, 133, "hortensia", 15, 11, "barro"),
        (315, 135, "alegria", 9, 7, "crema"),
        (332, 133, "jazmin", 16, 13, "barro"),
        (351, 135, "lavanda", 10, 8, "amarilla"),
        (367, 133, "malvon", 12, 9, "rosa"),
        (384, 134, "jazmin", 13, 10, "barro"),
        (399, 135, "rosa", 9, 7, "lata"),
        (454, 134, "malvon", 11, 9, "barro"),
        (470, 135, "helecho", 13, 10, "crema"),
    ]
    for cx, base, tipo, pw, ph, color in fila:
        sombra_rect(img, cx - pw // 2 + 2, base + 1, cx + pw // 2 + 3, base + 2, 0.2)
        planta(img, cx, base, tipo, pw, ph, color, rng)
    # bordes izquierdo y derecho (x < 24 y x > 456)
    lados = [
        (9, 158, "jazmin", 14, 11, "barro"),
        (11, 236, "hortensia", 16, 12, "barro"),
        (8, 252, "margarita", 10, 8, "amarilla"),
        (470, 158, "hortensia", 15, 11, "barro"),
        (472, 180, "alegria", 10, 8, "lata"),
        (468, 204, "jazmin", 14, 11, "crema"),
    ]
    for cx, base, tipo, pw, ph, color in lados:
        sombra_rect(img, cx - pw // 2 + 2, base + 1, cx + pw // 2 + 3, base + 2, 0.2)
        planta(img, cx, base, tipo, pw, ph, color, rng)


def capa_frente(rng):
    """Capa alta: macetas y flores del borde de abajo (tapan los pies si alguien baja hasta ahí)."""
    c = capa(ANCHO, ALTO + 12)
    fila = [
        (30, 271, "jazmin", 18, 14, "barro", 20),
        (56, 273, "malvon", 13, 10, "lata", None),
        (78, 272, "lavanda", 12, 10, "crema", 14),
        (100, 273, "hortensia", 17, 13, "barro", None),
        (126, 274, "alegria", 11, 9, "amarilla", None),
        (148, 272, "jazmin", 15, 12, "barro", 16),
        (172, 274, "margarita", 12, 9, "rosa", None),
        (194, 274, "malvon", 12, 9, "barro", None),
        (220, 275, "alegria", 10, 8, "crema", None),
        (243, 275, "rosa", 12, 9, "barro", None),
        (266, 274, "margarita", 11, 9, "lata", None),
        (289, 273, "hortensia", 16, 12, "barro", None),
        (314, 274, "lavanda", 11, 9, "amarilla", 13),
        (336, 272, "jazmin", 16, 13, "barro", 17),
        (361, 274, "malvon", 13, 10, "crema", None),
        (384, 273, "alegria", 12, 9, "barro", None),
        (404, 274, "rosa", 11, 9, "lata", None),
    ]
    for cx, base, tipo, pw, ph, color, alto in fila:
        planta(c, cx, base, tipo, pw, ph, color, rng, alto)
    return c.crop((0, 0, ANCHO, ALTO))


def sprite_macetas_susana():
    """Las macetas de jazmín que Susana está regando. Devuelve (imagen recortada, esquina)."""
    c = capa()
    rng = random.Random(404)
    cx, base = MACETAS_SUSANA
    planta(c, cx + 3, base - 4, "jazmin", 18, 14, "barro", rng, 26)
    planta(c, cx - 11, base, "jazmin", 11, 9, "crema", rng, 13)
    planta(c, cx + 15, base, "alegria", 9, 7, "amarilla", rng)
    return recortar(c)


# --- Sprites animables --------------------------------------------------------------------
def hoja_petalo():
    """Pétalo de jazmín cayendo: 4 cuadros de 5x5 (gira)."""
    hoja = capa(20, 5)
    d = ImageDraw.Draw(hoja)
    borde = h("#f0dcc0")
    formas = (
        [(1, 1), (2, 1), (2, 2), (3, 2), (3, 3)],
        [(2, 1), (2, 2), (2, 3), (1, 2)],
        [(3, 1), (2, 1), (2, 2), (1, 2), (1, 3)],
        [(1, 2), (2, 2), (3, 2), (2, 3)],
    )
    for k, forma in enumerate(formas):
        for i, (x, y) in enumerate(forma):
            d.point((k * 5 + x, y), fill=C1 if i < len(forma) - 1 else borde)
    return hoja


def hoja_lucecita():
    """Lucecita del sueño: 3 cuadros de 5x5 (chica, mediana, con destello)."""
    hoja = capa(15, 5)
    d = ImageDraw.Draw(hoja)
    halo = (255, 241, 193, 110)
    d.point((2, 2), fill=A3)
    P(d, [(7, 1), (6, 2), (8, 2), (7, 3)], halo)
    d.point((7, 2), fill=C1)
    P(d, [(12, 0), (10, 2), (14, 2), (12, 4)], halo)
    P(d, [(12, 1), (11, 2), (13, 2), (12, 3)], A3)
    d.point((12, 2), fill=C1)
    return hoja


def hoja_mariposa():
    """Mariposa amarilla: 4 cuadros de 7x6 (alas abiertas, medias, cerradas, medias)."""
    hoja = capa(28, 6)
    d = ImageDraw.Draw(hoja)
    for k, ap in enumerate((3, 2, 1, 2)):
        ox = k * 7 + 3
        R(d, ox, 1, ox, 4, TINTA)
        for s in (-1, 1):
            for i in range(1, ap + 1):
                d.point((ox + s * i, 1 + (i == 3)), fill=A1)
                d.point((ox + s * i, 2), fill=A2 if i < 3 else A1)
                if i < 3:
                    d.point((ox + s * i, 3), fill=A1)
                if i == 1:
                    d.point((ox + s * i, 4), fill=A0)
            d.point((ox + s * ap, 0 if ap > 1 else 1), fill=A0)
    return hoja


# --- Armado ---------------------------------------------------------------------------------
def armar_fondo():
    rng = random.Random(1307)
    img = capa()
    pintar_cielo(img)
    arbol_lejos(img, 196, 22, 34, 18, (RS2, RS3, C1), rng)            # lapacho rosado
    arbol_lejos(img, 372, 20, 40, 20, (A1, A2, A3), rng)              # aromo, todo amarillo
    arbol_lejos(img, 452, 26, 26, 14, None, rng)
    arbol_lejos(img, 122, 30, 20, 10, None, rng)
    arbol_lejos(img, 300, 32, 18, 8, (C1, A3, C1), rng)
    pintar_pared(img, rng)
    pintar_piso(img, rng)
    dibujar_ventana(img)
    # la enredadera: primero su sombra sobre la pared, después las hojas y las flores
    vid = enredadera(rng)
    sombra = Image.new("RGBA", img.size, VACIO)
    sombra.alpha_composite(vid, (2, 3))
    px, ps, pv = img.load(), sombra.load(), vid.load()
    for y in range(CIELO_Y + 6, PISO_Y):
        for x in range(ANCHO):
            if ps[x, y][3] and not pv[x, y][3]:
                px[x, y] = mezclar(px[x, y], SOMBRA, 0.2)
    pegar(img, contornear(vid, V00))
    for x0, ancho in ((56, 44), (178, 62), (320, 46)):               # el sol también pega en la pared
        tenir(img, [(x0, CIELO_Y + 6), (x0 + ancho, CIELO_Y + 6), (x0 + ancho + 38, PISO_Y - 1), (x0 + 38, PISO_Y - 1)],
              SOL, 0.16)
    flores_enredadera(img, vid, rng)
    maceta_colgante(img, 34, 80, "rosa", rng)
    maceta_colgante(img, 460, 90, "roja", rng)
    dibujar_pergola(img)
    luz_del_piso(img)
    petalos_en_el_piso(img, rng)
    # sombras cortitas de los muebles
    sombra_rect(img, 164, 136, 209, 137)
    sombra_rect(img, 240, 136, 266, 137)
    sombra_rect(img, 274, 135, 289, 136)
    sombra_rect(img, 412, 137, 446, 139)
    sombra_rect(img, PERGOLA_X1 - 6, 135, PERGOLA_X1 + 2, 136)
    dibujar_banco(img)
    dibujar_aljibe(img)
    macetas_del_fondo(img, rng)
    dibujar_silla(img)
    dibujar_mesa(img)
    # sombra del limonero sobre el piso y su cantero
    cx, base = LIMONERO
    tenir(img, [(cx - 14, base - 14), (cx + 10, base - 20), (cx + 30, base - 18), (cx + 40, base - 8), (cx + 40, base + 8),
                (cx - 20, base + 8), (cx - 26, base - 2)], SOMBRA, 0.14)
    dibujar_cantero_limonero(img)
    return img


def componer(fondo, capas, macetas, personajes=()):
    """Arma la escena como la vería el juego: fondo, cosas ordenadas por Y y capas altas."""
    escena = fondo.copy()
    cosas = [(MACETAS_SUSANA[1], macetas[0], macetas[1])] + list(personajes)
    for _, img, xy in sorted(cosas, key=lambda c: c[0]):
        pegar(escena, img, xy)
    for img, xy in capas:
        pegar(escena, img, xy)
    return escena


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    fondo = armar_fondo()
    fondo.save(SALIDA / "patio_fondo.png")

    altas = {
        "patio_glicina": capa_glicina(random.Random(88)),
        "patio_limonero": capa_limonero(random.Random(52)),
        "patio_frente": capa_frente(random.Random(613)),
    }
    capas = []
    print("Capas altas (esquina de arriba a la izquierda de cada una):")
    for nombre, img in altas.items():
        rec, esquina = recortar(img)
        rec.save(SALIDA / f"{nombre}.png")
        capas.append((rec, esquina))
        print(f"  {nombre}.png  {rec.size[0]}x{rec.size[1]}  en {esquina}")
    mac, esquina = sprite_macetas_susana()
    mac.save(SALIDA / "macetas_susana.png")
    print(f"  macetas_susana.png  {mac.size[0]}x{mac.size[1]}  en {esquina}  (ordenar por Y, base y={MACETAS_SUSANA[1]})")
    hoja_petalo().save(SALIDA / "petalo_cae.png")
    hoja_lucecita().save(SALIDA / "lucecita.png")
    hoja_mariposa().save(SALIDA / "mariposa.png")

    # --- preview: el patio armado con Rena y Duna, a 1x y a 3x
    rena = Image.open(RAIZ / "personajes" / "rena" / "rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    duna = Image.open(RAIZ / "personajes" / "duna" / "duna_sentada_abajo.png").convert("RGBA").crop((0, 0, 24, 24))
    pies = (236, 196)
    pies_duna = (pies[0] - 24, pies[1] + 8)
    escena = componer(fondo, capas, (mac, esquina), [
        (pies[1], rena, (pies[0] - 12, pies[1] - 48)),
        (pies_duna[1], duna, (pies_duna[0] - 12, pies_duna[1] - 24)),
    ])
    # pétalos, lucecitas y una mariposa en el aire, como los pondría el juego
    rng = random.Random(3)
    pet, luz, mari = hoja_petalo(), hoja_lucecita(), hoja_mariposa()
    for _ in range(16):
        k = rng.randint(0, 3)
        pegar(escena, pet.crop((k * 5, 0, k * 5 + 5, 5)), (rng.randint(10, 465), rng.randint(20, 250)))
    for _ in range(16):
        k = rng.randint(0, 2)
        pegar(escena, luz.crop((k * 5, 0, k * 5 + 5, 5)), (rng.randint(10, 465), rng.randint(20, 250)))
    pegar(escena, mari.crop((0, 0, 7, 6)), (300, 150))
    pegar(escena, mari.crop((7, 0, 14, 6)), (128, 176))
    margen = 8
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, ALTO * 4 + margen * 3), h("#fff1c1"))
    prev.paste(escena, (margen, margen))
    prev.paste(escena.resize((ANCHO * 3, ALTO * 3), Image.NEAREST), (margen, ALTO + margen * 2))
    prev.save(SALIDA / "preview_patio.png")
    if len(sys.argv) > 1:                                    # copia suelta a 3x para revisar
        escena.resize((ANCHO * 3, ALTO * 3), Image.NEAREST).save(Path(sys.argv[1]) / "x3.png")
    print("Listo:", SALIDA)
    return escena


if __name__ == "__main__":
    main()
