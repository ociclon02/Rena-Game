#!/usr/bin/env python3
"""Duna "a escala de escena" -- sprites 48x48 para el vestidor y la cena.

Regenera todo con:  python3 arte/fuentes/duna_grande.py

Es la misma Duna de duna.py (24x24) con el doble de detalle, para las escenas
que no son top-down y donde está cerca de cámara. Ampliar el sprite chico x2
dejaba contornos de 2 px que desentonaban con los escenarios (contorno 1 px).

Cómo está hecho:
  * Cada parte se describe fila por fila con rangos de columnas: "k8-14 a15-16"
    quiere decir "columnas 8 a 14 color k, 15 a 16 color a" (letras de PALETA).
  * Las vistas de frente se dibujan por la mitad (columnas 0..24) y se espejan
    alrededor de la columna 24; después se retocan las luces (vienen de arriba
    a la izquierda) con parches sueltos.
  * NINGUNA parte trae el contorno dibujado: `contornear` lo agrega, de 1 px,
    oscuro (#2e1f1f) pegado al manto negro y tinta (#4a2f2a) en lo demás.
  * El galope se arma con capas: patas lejanas, cola, tronco, patas cercanas,
    cabeza y orejas; las patas son líneas gruesas entre articulaciones.

Ancla de todos los cuadros: 48x48, el contorno de las patas apoya en la fila 46
(la 47 queda vacía) y el cuerpo está centrado en x=24.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "personajes" / "duna_grande"
CHICA = RAIZ / "personajes" / "duna"
CREMA = (0xFF, 0xF1, 0xC1, 255)
TINTA = (0x4A, 0x2F, 0x2A, 255)
T = 48

# La misma paleta de duna.py (copiada para que este script funcione solo).
PALETA = {
    ".": None,
    "o": "#2e1f1f", "O": "#4a2f2a",                     # contorno
    "k": "#43333f", "g": "#66535f", "m": "#8a7480",     # manto negro y su gris azulado
    "F": "#9c5b3a", "f": "#c98552", "h": "#e8b07a",     # fuego
    "w": "#fff8e8", "W": "#f3e6cf", "c": "#d8bd9c",     # blanco cálido
    "p": "#f4b6b0", "P": "#e07a7a", "R": "#a8434a",     # rosas
    "V": "#3f6b4a", "v": "#6f9a5a", "l": "#a8c483",     # collar
    "s": "#e4ddd0", "S": "#a89c98",                     # chapita
    "a": "#e39a3c", "A": "#a8602c", "y": "#f7d97e",     # ojos ámbar
    "n": "#2e1f1f", "N": "#5e4a55",                     # nariz
}
RGBA = {c: (None if v is None else tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        for c, v in PALETA.items()}
OSCUROS = set("kgmnNo")


# ======================================================================
#  HERRAMIENTAS
# ======================================================================
def capa():
    return [["."] * T for _ in range(T)]


def pintar(c, x, y, ch):
    if 0 <= x < T and 0 <= y < T:
        c[y][x] = ch


def fila(c, y, spec, dx=0, dy=0, espejo=False):
    """spec: 'k8-14 a15-16 w24'. Con espejo=True repite alrededor de x=24."""
    for tok in spec.split():
        ch, rango = tok[0], tok[1:]
        assert ch in RGBA, f"color desconocido {ch!r} en {spec!r}"
        a, _, b = rango.partition("-")
        a = int(a)
        b = int(b) if b else a
        for x in range(a, b + 1):
            pintar(c, x + dx, y + dy, ch)
            if espejo:
                pintar(c, 48 - x + dx, y + dy, ch)


def filas(c, tabla, dx=0, dy=0, espejo=False):
    for y, spec in tabla.items():
        fila(c, y, spec, dx, dy, espejo)


def parches(c, lista, dx=0, dy=0):
    """[(x, y, 'c'), ...] o [(x0, x1, y, 'c')] para un tramo horizontal."""
    for p in lista:
        if len(p) == 3:
            x, y, ch = p
            pintar(c, x + dx, y + dy, ch)
        else:
            x0, x1, y, ch = p
            for x in range(x0, x1 + 1):
                pintar(c, x + dx, y + dy, ch)


def linea(c, p0, p1, ancho, ch):
    """Línea gruesa (pincel cuadrado de `ancho`) entre dos puntos."""
    (x0, y0), (x1, y1) = p0, p1
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        a = ancho // 2
        for j in range(ancho):
            for k in range(ancho):
                pintar(c, x - a + k, y - a + j, ch)


def poligono(c, puntos, ch):
    m = Image.new("1", (T, T), 0)
    ImageDraw.Draw(m).polygon(puntos, fill=1, outline=1)
    for y in range(T):
        for x in range(T):
            if m.getpixel((x, y)):
                c[y][x] = ch


def contornear(c):
    """Contorno de 1 px por fuera (vecindad de 4)."""
    out = [f[:] for f in c]
    for y in range(T):
        for x in range(T):
            if c[y][x] != ".":
                continue
            vec = [c[j][i] for i, j in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                   if 0 <= i < T and 0 <= j < T and c[j][i] != "."]
            if vec:
                out[y][x] = "o" if any(v in OSCUROS for v in vec) else "O"
    return out


def apilar(*capas, y_min_sobre=None):
    """Apila capas ya contorneadas. La última tapa a las anteriores."""
    out = capa()
    for c in capas:
        if c is None:
            continue
        for y in range(T):
            for x in range(T):
                if c[y][x] != ".":
                    out[y][x] = c[y][x]
    return out


def encima(base, c, y_contorno=0):
    """Pega `c` (sin contorno) sobre `base` con su contorno; el contorno sólo
    tapa lo que ya había de la fila `y_contorno` para abajo (así una pata nace
    del cuerpo sin una raya que la corte arriba)."""
    con = contornear(c)
    for y in range(T):
        for x in range(T):
            if c[y][x] != ".":
                base[y][x] = c[y][x]
            elif con[y][x] != "." and (base[y][x] == "." or y >= y_contorno):
                base[y][x] = con[y][x]
    return base


def mover(c, dx=0, dy=0):
    out = capa()
    for y in range(T):
        for x in range(T):
            if c[y][x] != ".":
                pintar(out, x + dx, y + dy, c[y][x])
    return out


def a_imagen(c):
    img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for y in range(T):
        for x in range(T):
            col = RGBA[c[y][x]]
            if col:
                img.putpixel((x, y), col)
    return img


def hoja(cuadros):
    img = Image.new("RGBA", (T * len(cuadros), T), (0, 0, 0, 0))
    for i, c in enumerate(cuadros):
        img.paste(a_imagen(c), (i * T, 0))
    return img


# ======================================================================
#  DE FRENTE: cabeza
# ======================================================================
# Mitad izquierda (columna 24 = eje).
OREJA_F = {
    1: "k8",
    2: "k7-9",
    3: "k7 f8 k9-10",
    4: "k7 f8-9 k10-11",
    5: "k7 f8 p9 f10 k11-12",
    6: "k7 f8 p9-10 f11 k12-13",
    7: "k7 f8 p9-11 f12 k13-14",
    8: "k8 f9 p10-12 f13 k14-15",
    9: "k8 f9 p10-13 f14 k15-16",
    10: "k9 f10 p11 P12 p13-14 f15 k16-17",
    11: "k9-10 f11 P12-13 p14 f15-16 k17",
    12: "k10-11 f12 P13 f14-16 k17",
    13: "k11-12 f13-15 k16-17",
}
OREJA_F_DOBLADA = {       # la de la izquierda, con la punta caída hacia afuera
    5: "k10-12",
    6: "k8-13",
    7: "k6-9 f10-12 k13-14",
    8: "k5-8 f9 p10-12 f13 k14-15",
    9: "k5-7 k8 f9 p10-13 f14 k15-16",
    10: "k5-6",
}
CARA_F = {
    9: "k21-24",
    10: "k19-24",
    11: "k18-24",
    12: "k18-24",
    13: "k13-23 w24",
    14: "k12-23 w24",
    15: "k11-15 f16-18 k19-23 w24",
    16: "k11-14 f15-17 k18-23 w24",
    17: "k11-23 w24",
    18: "k11-14 a15-16 k17-23 w24",
    19: "k11-13 a14 n15-16 a17 k18-23 w24",
    20: "k11-13 a14 n15-16 a17 k18-23 w24",
    21: "k11-14 A15-16 k17-23 w24",
    22: "f11 k12-22 w23-24",
    23: "f11-12 k13-21 w22-24",
    24: "f12-14 k15-20 w21-22 p23-24",
    25: "f12-16 k17-19 w20-22 p23-24",
    26: "f13-19 w20-21 n22-24",
    27: "f14-19 w20-22 n23-24",
    28: "f16-19 w20 O21 w22-23 O24",
    29: "F18-19 w20-21 O22-23 w24",
    30: "W21-24",
}
# Luces y sombras (ya sin simetría: la luz viene de arriba a la izquierda).
LUCES_CARA = [
    (20, 22, 10, "g"), (19, 11, "g"), (21, 11, "g"), (18, 12, "g"),       # brillo del cráneo
    (15, 19, "w"), (32, 19, "w"),                              # brillo de los ojos
    (11, 22, "h"), (11, 12, 23, "h"), (12, 13, 24, "h"), (12, 13, 25, "h"),  # cachete iluminado
    (32, 34, 27, "F"), (30, 32, 28, "F"), (35, 26, "F"),       # cachete en sombra
    (22, 23, 26, "N"),                                         # brillo de la nariz
    (27, 28, 27, "W"), (27, 28, 28, "W"), (26, 28, 29, "W"),
]
LUZ_OREJA = [(7, 3, "g"), (7, 4, "g"), (7, 5, "g"), (7, 6, "g")]


def cabeza_f(oreja_doblada=False, parpadeo=False):
    c = capa()
    filas(c, OREJA_F, espejo=True)
    if oreja_doblada:
        for y in range(0, 10):
            for x in range(0, 16):
                c[y][x] = "."
        filas(c, OREJA_F_DOBLADA)
        parches(c, [(9, 11, 6, "g"), (7, 7, "g"), (6, 8, "g")])
    else:
        parches(c, LUZ_OREJA)
    filas(c, CARA_F, espejo=True)
    parches(c, LUCES_CARA)
    return c


# ======================================================================
#  DE FRENTE: cuerpos
# ======================================================================
CHAPITA = [(18, 30, "l"), (20, 21, 31, "l"), (23, 25, 34, "s"), (24, 35, "S")]
COLLAR_F = {30: "v17-19", 31: "V17-18 v19-21", 32: "V19-21 v22-24", 33: "V22-24"}
SENTADA = {
    32: "k15-16 f17-19",
    33: "k14-16 f17-19 w20-24",
    34: "k14-16 f17-19 w20-24",
    35: "k14-15 f16-20 w21-24",
    36: "k15 f16-20 w21-24",
    37: "k15 f16-21 w22-24",
    38: "k12-14 f15-22 w23-24",
    39: "k10-12 f13-23 w24",
    40: "k9-11 f12-18 O19 f20-23 O24",
    41: "k9-10 f11-18 O19 f20-23 O24",
    42: "k9 f10-18 O19 f20-23 O24",
    43: "k9 f10-18 O19 f20-23 O24",
    44: "f9-11 w12-17 O18 w19-23 O24",
    45: "w10-17 O18 w19-23 O24",
}
COLA_SENTADA = {43: "k41-42", 44: "k38-43", 45: "k37-42"}


def cuerpo_sentada():
    c = capa()
    filas(c, SENTADA, espejo=True)
    filas(c, COLLAR_F, espejo=True)
    parches(c, CHAPITA + [
        (20, 40, "h"), (20, 41, "h"), (20, 42, "h"),                  # luz en la mano izquierda
        (28, 40, "F"), (28, 41, "F"), (28, 42, "F"), (28, 43, "F"),   # sombra en la derecha
        (12, 13, 40, "h"), (11, 12, 41, "h"), (11, 42, "h"),          # anca iluminada
        (34, 37, 43, "F"), (35, 38, 42, "F"), (36, 37, 41, "F"),      # anca en sombra
        (15, 34, "g"), (14, 35, "g"), (11, 39, "g"), (10, 41, "g"),   # moteado del manto
        (26, 28, 34, "W"), (27, 35, "W"), (27, 36, "W"),              # sombra del pecho
        (21, 45, "c"), (27, 45, "c"), (13, 45, "c"), (15, 45, "c"), (33, 45, "c"), (35, 45, "c"),
        (25, 28, 44, "W"), (31, 36, 44, "W"),
    ])
    return c


def sentada(oreja_doblada=False):
    cola = capa()
    filas(cola, COLA_SENTADA)
    return apilar(contornear(cola), contornear(cuerpo_sentada()),
                  contornear(cabeza_f(oreja_doblada)))


SENTADA_ABAJO = [sentada(), sentada(True)]


# ---------- parada ----------
PECHO_PARADA = {
    32: "k15-16 f17-19",
    33: "k14-16 f17-19 w20-24",
    34: "k14-15 f16-19 w20-24",
    35: "k14 f15-19 w20-24",
    36: "f14-20 w21-24",
    37: "f15-20 w21 W22-24",
}
PATAS_PARADA = {
    36: "f15-19", 37: "f15-19", 38: "f16-19", 39: "f16-19", 40: "f16-19", 41: "f16-19",
    42: "f16-19", 43: "f16-19", 44: "w15-19", 45: "w15-19",
}
PATAS_DE_ATRAS = {37: "F20-24", 38: "F20-24", 39: "F20-22", 40: "F20-22", 41: "F20-22",
                  42: "F20-22", 43: "c20-22", 44: "c20-22"}
COLA_PARADA_1 = {29: "k38-39", 30: "k38-40", 31: "k37-39", 32: "k36-38", 33: "k35-37",
                 34: "k34-36", 35: "k33-35"}
COLA_PARADA_2 = {31: "k40-41", 32: "k38-42", 33: "k36-40", 34: "k34-37", 35: "k33-35"}


def parada(dy=0, cola=COLA_PARADA_1):
    """dy baja pecho y cabeza (respira); las patas quedan clavadas al piso."""
    atras, col, patas, pecho = capa(), capa(), capa(), capa()
    filas(atras, PATAS_DE_ATRAS, espejo=True)
    filas(col, cola, 0, dy)
    filas(patas, PATAS_PARADA, espejo=True)
    parches(patas, [(16, 39, "h"), (16, 40, "h"), (16, 41, "h"), (16, 42, "h"),
                    (32, 38, "F"), (32, 39, "F"), (32, 40, "F"), (32, 41, "F"), (32, 42, "F"),
                    (32, 43, "F"), (17, 45, "c"), (31, 45, "c"), (29, 32, 44, "W")])
    filas(pecho, PECHO_PARADA, espejo=True)
    filas(pecho, COLLAR_F, espejo=True)
    parches(pecho, CHAPITA + [(14, 15, 35, "h"), (14, 36, "h"), (33, 34, 36, "F"), (33, 37, "F"),
                              (26, 28, 35, "W"), (27, 36, "W")])
    base = apilar(contornear(col), contornear(atras), contornear(patas))
    encima(base, mover(pecho, 0, dy), y_contorno=99)
    # la raya de abajo del pecho, entre las dos manos
    parches(base, [(20, 28, 38 + dy, "O")])
    return apilar(base, mover(contornear(cabeza_f()), 0, dy))


QUIETA_ABAJO = [parada(), parada(1, COLA_PARADA_2)]


# ======================================================================
#  DE PERFIL: galope hacia la derecha
# ======================================================================
CX, CY = 17, 10      # dónde va la esquina de la cabeza de perfil
CABEZA_P = {
    0: "k6-15",
    1: "k3-17",
    2: "k2-19",
    3: "k1-20",
    4: "k0-14 f15-17 k18-20",
    5: "k0-13 f14-16 k17-21",
    6: "k0-21",
    7: "k0-14 a15-16 k17-21 w22-23",
    8: "k0-13 a14 n15-16 a17 k18-20 w21-26",
    9: "k0-13 a14 n15-16 a17 k18-19 w20-25 p26 n27-29",
    10: "k1-10 f11-14 A15-16 f17-19 w20-26 n27-29",
    11: "k2-8 f9-18 w19-28",
    12: "k4-7 f8-17 w18-27",
    13: "f8-16 O17-24 W25-26",
    14: "f10-15 w16-23",
    15: "F12-14 W15-20",
}
LUCES_CABEZA_P = [(6, 11, 1, "g"), (3, 5, 2, "g"), (2, 3, "g"), (15, 8, "w"), (27, 28, 9, "N"),
                  (11, 13, 11, "h"), (10, 12, "h"), (13, 15, 14, "F"), (10, 12, 14, "F"),
                  (20, 23, 14, "W")]
LENGUA = [(20, 22, 14, "P"), (20, 22, 15, "P"), (21, 22, 16, "P"), (20, 16, "R")]
# Orejas paradas; origen en (CX-8, CY-11). Las otras posturas se sacan inclinándolas.
OREJA_P = {1: "k14", 2: "k13-15", 3: "k13 f14 k15-16", 4: "k12 f13-14 k15-16",
           5: "k12 f13 p14 f15 k16-17", 6: "k11 f12 p13-15 f16 k17-18",
           7: "k11 f12 p13-15 f16 k17-18", 8: "k11 f12 p13-16 f17 k18-19",
           9: "k11 f12 p13-14 P15-16 f17 k18-19", 10: "k11 f12 p13 P14-16 f17-18 k19-20",
           11: "k11-12 f13 P14-15 f16-18 k19-20", 12: "k12-13 f14-17 k18-20"}
OREJA_LEJANA_P = {4: "k26", 5: "k25-26", 6: "k25-27", 7: "g24 k25-27", 8: "g24 k25-27",
                  9: "g23 k24-27", 10: "k23-28", 11: "k23-28"}
INCLINACION = {"alta": 0, "media": 0.5, "atras": 1.0, "adelante": -0.25}


def oreja_p(spec, k, dx, dy):
    """La oreja, inclinada hacia atrás `k` píxeles por fila (la base no se mueve)."""
    c = capa()
    for y, s in spec.items():
        fila(c, y, s, dx - round(k * (12 - y)), dy + round(abs(k) * (12 - y) * 0.25))
    return c


def cabeza_p(oreja="alta", dx=0, dy=0):
    k = INCLINACION[oreja]
    lejos = oreja_p(OREJA_LEJANA_P, k, CX - 8 + dx, CY - 11 + dy)
    c = oreja_p(OREJA_P, k, CX - 8 + dx, CY - 11 + dy)
    filas(c, CABEZA_P, CX + dx, CY + dy)
    parches(c, LUCES_CABEZA_P + LENGUA, CX + dx, CY + dy)
    return contornear(lejos), c


def tronco_p(encoge=0, dy=0):
    """El tronco; `encoge` acerca la grupa a la cruz (lomo arqueado)."""
    e = encoge
    alto = 1 if e else 0
    c = capa()
    poligono(c, [(6 + e, 29), (8 + e, 27 - alto), (17, 27 - alto), (19, 21), (33, 24), (35, 29),
                 (34, 33), (30, 37), (26, 37), (20, 35), (14 + e, 33), (8 + e, 34), (5 + e, 32)], "k")
    for y in range(T):
        for x in range(T):
            if c[y][x] != "k":
                continue
            if (x >= 32 and 29 <= y <= 33) or (x == 31 and 31 <= y <= 34):
                c[y][x] = "w"
            elif y >= 33 or (x >= 27 and x + y >= 59):
                c[y][x] = "f"
            elif y <= 29 and x < 18 and (3 * x + 2 * y) % 7 == 0:
                c[y][x] = "g"
    parches(c, [(9 + e, 15 + e, 28 - alto, "g"), (24, 29, 36, "F"), (26, 29, 37, "F"),
                (9 + e, 15 + e, 33, "F"), (8 + e, 10 + e, 34, "F")])
    c = mover(c, 0, dy)
    filas(c, {25: "v19-30", 26: "V19-33"}, 0, dy)
    parches(c, [(20, 22, 25, "l"), (31, 32, 27, "s"), (32, 28, "S")], 0, dy)
    return c


def pata(c, p0, p1, p2, lejana=False, trasera=False):
    piel, media = ("F", "c") if lejana else ("f", "w")
    (x0, y0), (x1, y1), (x2, y2) = p0, p1, p2
    if trasera:                                   # muslo ancho arriba
        linea(c, p0, ((x0 + x1) // 2, (y0 + y1) // 2), 5, piel)
    linea(c, p0, p1, 3, piel)
    linea(c, p1, p2, 2, piel)
    # la mano: tres píxeles hacia adelante, blancos
    ux = 1 if x2 >= x1 else -1
    horizontal = abs(x2 - x1) > abs(y2 - y1)
    if horizontal:
        for i in range(3):
            pintar(c, x2 + ux * i, y2, media)
            pintar(c, x2 + ux * i, y2 - 1, media)
        pintar(c, x2 + ux * 2, y2 + 1, media)
    else:
        for i in range(-1, 2):
            pintar(c, x2 + i, y2, media)
            pintar(c, x2 + i, y2 + 1, media)
        pintar(c, x2 + 2, y2 + 1, media)
        pintar(c, x2, y2 - 1, media)
        pintar(c, x2 - 1, y2 - 1, media)
    return c


COLAS_P = {
    "recta": [(7, 29), (4, 28), (2, 28)],
    "alta": [(7, 29), (4, 26), (3, 23)],
    "baja": [(7, 30), (4, 31), (3, 33)],
}


def galope(dy, oreja, cola, cd, ct, ld, lt, encoge=0, dy_cabeza=0):
    """cd/ct: pata cercana delantera/trasera (hombro/cadera, codo, mano);
    ld/lt: las lejanas."""
    lejanas = capa()
    pata(lejanas, *lt, lejana=True, trasera=True)
    pata(lejanas, *ld, lejana=True)
    col = capa()
    a, b, d = COLAS_P[cola]
    linea(col, (a[0] + encoge, a[1]), (b[0] + encoge, b[1]), 2, "k")
    linea(col, (b[0] + encoge, b[1]), (d[0] + encoge, d[1]), 2, "k")
    oreja_lejana, cabeza = cabeza_p(oreja, 0, dy_cabeza)
    base = apilar(mover(contornear(lejanas), 0, dy), mover(contornear(col), 0, dy),
                  mover(oreja_lejana, 0, dy), contornear(tronco_p(encoge, dy)))
    cerca = capa()
    pata(cerca, *ct, trasera=True)
    pata(cerca, *cd)
    encima(base, mover(cerca, 0, dy), y_contorno=33 + dy)
    encima(base, mover(cabeza, 0, dy), y_contorno=0)
    return base


H, S_ = (9, 32), (30, 34)          # cadera y hombro cercanos
H2, S2 = (12, 32), (27, 34)        # los lejanos
CORRE_DERECHA = [
    # 1: estirada en el aire
    galope(-1, "atras", "recta",
           cd=(S_, (36, 37), (42, 39)), ct=(H, (5, 37), (2, 41)),
           ld=(S2, (34, 36), (40, 36)), lt=(H2, (8, 38), (6, 42))),
    # 2: caen las manos
    galope(0, "media", "alta",
           cd=(S_, (32, 39), (33, 44)), ct=(H, (5, 37), (2, 40)),
           ld=(S2, (33, 38), (38, 42)), lt=(H2, (9, 38), (7, 42)), dy_cabeza=1),
    # 3: recogida, las cuatro patas bajo la panza
    galope(1, "adelante", "alta",
           cd=(S_, (30, 40), (27, 43)), ct=((12, 32), (14, 39), (19, 43)),
           ld=((32, 34), (33, 39), (31, 42)), lt=((10, 32), (11, 39), (15, 42)), encoge=2),
    # 4: empujan las de atrás
    galope(0, "media", "baja",
           cd=(S_, (36, 37), (38, 41)), ct=(H, (11, 39), (7, 44)),
           ld=(S2, (34, 36), (40, 38)), lt=(H2, (15, 39), (12, 44))),
]


# ======================================================================
#  SALIDA
# ======================================================================
HOJAS = {
    "duna_grande_sentada_abajo": SENTADA_ABAJO,
    "duna_grande_quieta_abajo": QUIETA_ABAJO,
    "duna_grande_corre_derecha": CORRE_DERECHA,
}


def ampliar(img, e):
    return img.resize((img.width * e, img.height * e), Image.NEAREST)


def preview(hojas):
    """Las tres hojas x4 y, al lado, el sprite chico como se usaba (x2 en el
    juego, o sea x8 acá). Abajo, las dos versiones a tamaño de juego (x1)."""
    fuente = ImageFont.load_default()
    chicas = {"duna_grande_sentada_abajo": "duna_sentada_abajo",
              "duna_grande_quieta_abajo": "duna_quieta_abajo",
              "duna_grande_corre_derecha": "duna_corre_derecha"}
    m, rot = 12, 14
    W = m + 192 * 4 + 2 * m + 96 * 8 + m
    H = m + 3 * (rot + 192 + m) + rot + 48 + m + m
    img = Image.new("RGBA", (W, H), CREMA)
    d = ImageDraw.Draw(img)
    y = m
    for n, h in hojas.items():
        d.text((m, y), f"{n}.png  (x4)", fill=TINTA, font=fuente)
        g = ampliar(h, 4)
        img.alpha_composite(g, (m, y + rot))
        ruta = CHICA / f"{chicas[n]}.png"
        if ruta.exists():
            x = m + 192 * 4 + 2 * m
            d.text((x, y), f"antes: {chicas[n]}.png x2  (aca x8)", fill=TINTA, font=fuente)
            img.alpha_composite(ampliar(Image.open(ruta).convert("RGBA"), 8), (x, y + rot))
        y += rot + 192 + m
    # a tamaño de juego, sobre un fondo oscuro como el de abajo de la mesa
    d.text((m, y), "escala del juego (x1): nueva y, al lado, la de antes (chica x2)", fill=TINTA, font=fuente)
    y += rot
    d.rectangle((m, y, W - m, y + 48 + m), fill=(0x7A, 0x4A, 0x3A, 255))
    x = m + 6
    for n, h in hojas.items():
        img.alpha_composite(h, (x, y + 6))
        x += h.width + 6
        ruta = CHICA / f"{chicas[n]}.png"
        if ruta.exists():
            c = ampliar(Image.open(ruta).convert("RGBA"), 2)
            img.alpha_composite(c, (x, y + 6))
            x += c.width + 18
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    hojas = {n: hoja(c) for n, c in HOJAS.items()}
    for n, h in hojas.items():
        for i in range(h.width // T):          # el ancla: nada en la fila 47
            cuadro = h.crop((i * T, 0, (i + 1) * T, T))
            assert cuadro.getbbox()[3] <= 47, f"{n} cuadro {i}: se pasa de la fila 46"
        h.save(SALIDA / f"{n}.png")
    preview(hojas).save(SALIDA / "preview_duna_grande.png")
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))


if __name__ == "__main__":
    main()
