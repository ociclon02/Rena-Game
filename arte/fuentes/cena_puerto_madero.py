#!/usr/bin/env python3
"""La cena en La Parolaccia de Puerto Madero: el minijuego "Los nervios de Oco" (primer plano, 480x270).

Genera en arte/escenarios/puerto_madero/cena/:
  fondo.png              la terraza de noche: el árbol oscuro, la sombrilla crema, el galpón de ladrillo
  fondo_luces.png        (extra) el mismo fondo con la copa iluminada por la guirnalda: para fundir al final
  mesa.png               el borde de la mesa redonda de mármol (tapa a los dos de la cintura para abajo)
  plato_noquis_0/1/2.png, plato_fideos_0/1/2.png    60x26: lleno, a la mitad, vacío con restos
  rena_normal/risa/parpadeo/trompita.png, oco_nervioso/tranquilo/parpadeo/trompita.png    los bustos
  nube_chica.png, nube_grande.png, nube_oscura.png, nube_puf.png (4 cuadros de 96x50)
  luz.png (2 cuadros de 7x9), brillo.png (9x9), halo.png (extra, 33x33)
  cena.json              puntos de cuelgue de las luces y posiciones
  preview_cena.png       el final (todas las luces) x2;  preview_cena_inicio.png  el arranque x2

Las fotos de referencia (privadas) están en arte/referencias/puerto_madero/parolaccia_*.jpg.
Luz: ámbar desde abajo (la vela de la mesa) y del costado; sombras azuladas/violáceas.

Uso:  python3 arte/fuentes/cena_puerto_madero.py
"""
from pathlib import Path
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cocina import c, tn, P, rect, capa, pegar, contornear, ruido, elipse   # noqa: E402
from escenario_colegio import LET                                                    # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "puerto_madero" / "cena"
W, H = 480, 270

# ----------------------------------------------------------------------------- posiciones
POS_RENA = (180, 206)            # centro de la base del busto (la fila de abajo queda en y-1)
POS_OCO = (300, 206)
PLATO_RENA = (176, 214)          # centro del plato
PLATO_OCO = (304, 214)
MESA_E = (240, 296, 340, 100)    # elipse del tablero: cx, cy, rx, ry
VELA = (240, 236)
FAROL = (463, 104)

# ----------------------------------------------------------------------------- paletas
CIELO = tn("#0c1030", "#11173a", "#182046", "#202a54", "#2a3462", "#363c6c")
ESTRELLA = tn("#5a6498", "#8a94c0", "#d8dcf0")
LAD = tn("#34202c", "#4c2830", "#663432", "#824434", "#9c5838", "#b87044")       # ladrillo del dock
VENT = tn("#c9772e", "#f2a93b", "#ffd06a", "#ffe9a8")
PISO = tn("#241a28", "#34242e", "#483034", "#5e3e3a", "#7a5242")
TR = tn("#17111a", "#2a1c20", "#473026", "#7a5236", "#b88248")                   # corteza
HOJA_F = tn("#0a1218", "#0d181a", "#12221e", "#1a3024")                           # copa de atrás
HOJA_M = tn("#0f1c1c", "#162a20", "#1f3d28", "#2e562e", "#487236")
HOJA_A = tn("#13241f", "#1d3826", "#2b5230", "#427233", "#688f3e", "#9cae4c", "#d4cc6a")
SOM = tn("#4e4860", "#786a66", "#a08a6c", "#c0a87c", "#d8c290", "#eedcaa")       # lona crema
MARMOL = tn("#a48878", "#c6a884", "#e0c698", "#f1dcb0", "#fbecc8", "#fff7e2")
VETA = tn("#b4a69c", "#9e9292", "#cdbfae")
LOZA = tn("#a8989c", "#d2c4b8", "#f1e7d4", "#fffaf0")
SALSA = tn("#7a2420", "#b03828", "#d85a34", "#f08a50")
PASTA = tn("#b08030", "#dcb458", "#f2d484", "#fff0b8")
ALBA = tn("#2f5240", "#4f8a4a", "#86b85e")
OSC = c("#2e1f1f")
CONT = c("#3a2226")
# piel, pelo y ropa (los de los sprites y de figuras_grandes.py)
PIEL0, PIEL1, PIEL2, PIEL3 = c("#ffe6c8"), c("#f6d0b0"), c("#e3a88e"), c("#bf7f74")
PIELF = c("#c9989c")                                                               # sombra fría de la piel
PECA, RUBOR, RUBOR2 = c("#dc9a7a"), c("#f4a898"), c("#ee8f88")
LAB0, LAB1, LAB2 = c("#7a3a3c"), c("#a04c4a"), c("#d47a74")
DIENTE, DIENTE2 = c("#fff8e8"), c("#dcd0c4")
PEST = c("#3a2420")
RP = tn("#5e2a1c", "#8a3c22", "#b85a2c", "#d87c40", "#f0a45c", "#ffc884")         # cobrizo de Rena
OP = tn("#1e1416", "#33201e", "#4c2e24", "#6e442e", "#96643c")                     # castaño oscuro de Oco
IRIS_R, IRIS_O = c("#8a5a2c"), c("#5a3a20")
CEJA_R, CEJA_O = c("#8a5030"), c("#33201e")
BO = tn("#3c1830", "#5a2030", "#7c2e3a", "#9a4046", "#b85a54", "#d47c62")         # gamuza bordó
AM = tn("#8f6420", "#bf8a26", "#e0aa34", "#f6c850", "#ffe08a")                     # top mostaza
CAM = tn("#7e7694", "#aaa0b0", "#d4c8bc", "#efe6d2", "#fffaea", "#ffe9b0")        # camisa crema
ORO = tn("#a8742c", "#f2c14e", "#fff1c1")
PERLA = tn("#b8a8b0", "#efe6dc", "#ffffff")
NUBE = tn("#6a6090", "#bdb4d6", "#dcd5ec", "#efeaf8", "#fbf9ff")
NUBE_O = tn("#2c2a40", "#4a4862", "#62607c", "#7c7a96", "#9a98b2")
LUZ = tn("#c9742a", "#e8902a", "#f5b040", "#ffd35e", "#fff8dc")

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
YY, XX = np.mgrid[0:H, 0:W].astype(float)


# ----------------------------------------------------------------------------- utilidades
def degradado(v, tonos):
    """v (0..1) -> tonos con tramado ordenado: un degradé de pixel art, sin colores intermedios."""
    n = len(tonos) - 1
    h, w = v.shape
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    idx = np.clip(np.floor(np.clip(v, 0, 1) * n + b), 0, n).astype(int)
    return np.array(tonos, np.uint8)[idx]


def escalon(v, tonos):
    """Como degradado() pero en escalones lisos, sin tramado."""
    n = len(tonos) - 1
    return np.array(tonos, np.uint8)[np.clip(np.round(np.clip(v, 0, 1) * n), 0, n).astype(int)]


def de_arr(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def poli(img, pts, col):
    ImageDraw.Draw(img).polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=col)


def trazo(img, pts, col, ancho=1):
    ImageDraw.Draw(img).line([(int(round(x)), int(round(y))) for x, y in pts], fill=col, width=ancho)


def suavizar(pts, n=2):
    for _ in range(n):
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            q.append((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25))
            q.append((a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))
        q.append(pts[-1])
        pts = q
    return pts


def remuestrear(pts, paso=0.5):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / paso))
        for i in range(n):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    out.append(pts[-1])
    return out


def correr(m, dx=0, dy=0):
    """La máscara corrida: out[y, x] = m[y - dy, x - dx] (lo que cae afuera es False)."""
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out


def mezcla(img, mask, col, f):
    a = np.array(img).astype(float)
    for k in range(3):
        a[:, :, k][mask] = a[:, :, k][mask] * (1 - f) + col[k] * f
    return de_arr(a)


def sumar_luz(img, x, y, anillos, col):
    """Resplandor en escalones (sin degradé suave): suma `col * f` dentro de cada radio."""
    a = np.array(img).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - x, yy - y)
    for r, f in anillos:
        m = d <= r
        for k in range(3):
            a[:, :, k][m] += col[k] * f
    return de_arr(a)


def alfa(col, a):
    return (col[0], col[1], col[2], a)


def px(L, ox, oy, pts, col):
    for x, y in pts:
        P(L, ox + x, oy + y, col)


def fila(L, ox, oy, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        P(L, ox + x, oy + y, col)


def texto(img, x, y, txt, col):
    for ch in txt:
        g = LET.get(ch, LET[" "])
        for j, f in enumerate(g):
            for i, b in enumerate(f):
                if b == "1":
                    P(img, x + i, y + j, col)
        x += len(g[0]) + 1


def ancho_texto(txt):
    return sum(len(LET.get(ch, LET[" "])[0]) + 1 for ch in txt) - 1


# ============================================================================= EL ÁRBOL
# Ramas: (puntos, grosor al nacer, grosor en la punta). El tronco sube por la derecha y abre hacia la izquierda.
RAMAS = [
    ([(396, 104), (340, 74), (270, 60), (200, 54), (130, 46), (72, 32), (20, 24), (-6, 19)], 10, 3),
    ([(393, 104), (362, 52), (310, 30), (250, 20), (180, 14), (120, 10), (70, 4)], 9, 2.5),
    ([(398, 104), (432, 70), (476, 48), (486, 44)], 8, 3.5),
    ([(300, 65), (262, 70), (232, 72)], 4, 2),
    ([(310, 30), (292, 12), (282, -2)], 4, 2),
    ([(432, 70), (452, 88), (474, 95)], 4.5, 2),
    ([(250, 20), (226, 33), (204, 37)], 3.5, 2),
    ([(200, 54), (172, 40), (150, 31)], 3.5, 2),
    ([(362, 52), (384, 30), (398, 8)], 5, 2.5),
    ([(340, 74), (322, 50), (318, 42)], 3.5, 2),
    ([(72, 32), (48, 44), (30, 47)], 3, 2),
]
# Guirnaldas: cables que cuelgan de rama a rama (A, B, panza, cuántas luces).
GUIRNALDAS = [
    ((20, 24), (72, 32), 8, 3), ((72, 32), (130, 46), 6, 3), ((130, 46), (200, 54), 5, 4),
    ((200, 54), (270, 60), 8, 3), ((270, 60), (340, 74), 5, 3), ((340, 74), (396, 101), 5, 2),
    ((120, 10), (180, 14), 7, 3), ((180, 14), (250, 20), 8, 3), ((250, 20), (310, 30), 8, 3),
    ((310, 30), (362, 52), 6, 3), ((399, 100), (432, 70), 5, 2), ((432, 70), (476, 48), 7, 3),
]
# Luces que cuelgan derecho de una ramita: (x, y de la rama, largo del cablecito)
COLGANTES = [(258, 71, 4), (236, 73, 5), (453, 90, 4), (470, 96, 3), (210, 37, 5), (158, 35, 5), (386, 30, 6)]


def puntos_de_luz():
    """Devuelve (cables, luces): los cables como listas de puntos y las luces en orden 'repartido'."""
    cables, luces = [], []
    for (a, b, panza, n) in GUIRNALDAS:
        cam = []
        for i in range(41):
            t = i / 40
            cam.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + panza * 4 * t * (1 - t)))
        cables.append(cam)
        for i in range(n):
            t = (i + 0.5) / n
            luces.append([int(round(a[0] + (b[0] - a[0]) * t)),
                          int(round(a[1] + (b[1] - a[1]) * t + panza * 4 * t * (1 - t))) + 1])
    for (x, y, largo) in COLGANTES:
        cables.append([(x, y), (x, y + largo)])
        luces.append([x, y + largo + 1])
    # orden: cada luz nueva es la más lejana de las ya prendidas, así el árbol se llena parejo
    orden = [min(range(len(luces)), key=lambda i: abs(luces[i][0] - 250) + abs(luces[i][1] - 60))]
    while len(orden) < len(luces):
        resto = [i for i in range(len(luces)) if i not in orden]
        orden.append(max(resto, key=lambda i: min(math.hypot(luces[i][0] - luces[j][0],
                                                              (luces[i][1] - luces[j][1]) * 1.6) for j in orden)))
    return cables, [luces[i] for i in orden]


def mascara_ramas():
    m = np.zeros((H, W), bool)
    for pts, w0, w1 in RAMAS:
        cam = remuestrear(suavizar(pts), 0.5)
        for i, (x, y) in enumerate(cam):
            r = (w0 + (w1 - w0) * i / (len(cam) - 1)) / 2
            m |= (XX - x) ** 2 + (YY - y) ** 2 <= r * r
    tr = Image.new("L", (W, H), 0)                                   # el tronco
    ImageDraw.Draw(tr).polygon([(383, 230), (386, 150), (388, 112), (384, 96), (408, 96), (403, 112),
                                (405, 150), (409, 230)], fill=255)
    return m | (np.array(tr) > 0)


def pintar_ramas(img, m):
    a = np.array(img)
    idx = np.ones((H, W), int)
    idx[m & ~correr(m, 0, 1)] = 0                                    # el lomo, a oscuras
    idx[m & ~correr(m, 0, -3)] = 2
    idx[m & ~correr(m, -4, 0)] = 2                                   # tronco: la luz de la mesa le pega de la izquierda
    idx[m & ~correr(m, 0, -1)] = 3                                   # la panza, iluminada desde abajo
    idx[m & ~correr(m, -2, 0) & (YY > 96)] = 3
    idx[m & ~correr(m, 2, 0) & (YY > 96)] = 2                        # y el farol le dibuja el otro borde
    h = ((XX.astype(int) * 7 + (YY.astype(int) // 3) * 13) * 2654435761 >> 7) & 15
    idx[m & (h == 0) & (idx == 1)] = 0                               # corteza
    idx[m & (h == 1) & (idx == 1) & (YY > 96)] = 2
    idx[m & (h == 2) & (idx == 3)] = 4
    a[m] = np.array(TR, np.uint8)[idx[m]]
    return Image.fromarray(a, "RGBA")


def capa_hojas(img, sem, umbral, tonos, cerca_rama, luz, fuerza=1.0, evitar=None):
    """Una capa de follaje: manchones de ruido con la panza de cada manchón iluminada desde abajo."""
    campo = 0.5 * ruido(W, H, 28, sem) + 0.32 * ruido(W, H, 11, sem + 1) + 0.18 * ruido(W, H, 4, sem + 2)
    # hasta dónde cuelga la copa: corta arriba de las cabezas y baja a la derecha, alrededor del tronco
    fondo_copa = 88 + 26 * np.clip((XX - 345) / 60.0, 0, 1) - 6 * np.clip((XX - 440) / 40.0, 0, 1)
    cubre = np.clip((fondo_copa - YY) / 20.0, 0, 1)
    v = campo + 0.5 * (cubre - 1) + 0.14 * cerca_rama * fuerza
    if evitar is not None:
        v = v - 0.10 * evitar
    m = (v > umbral) & (cubre > 0)
    b2 = m & ~correr(m, 0, -2)
    b5 = m & ~correr(m, 0, -5) & ~b2
    hh = ((XX.astype(int) // 2 * 73856093) ^ (YY.astype(int) * 19349663) ^ (sem * 83492791)) & 1023
    brillo = 0.04 + 0.44 * b2 + 0.24 * b5 + 0.42 * luz + (hh / 1023.0 - 0.5) * 0.26
    idx = np.clip(np.floor(brillo * len(tonos)), 0, len(tonos) - 1).astype(int)
    a = np.array(img)
    a[m] = np.array(tonos, np.uint8)[idx[m]]
    return Image.fromarray(a, "RGBA")


def arbol(img, encendido):
    cables, luces = puntos_de_luz()
    m = mascara_ramas()
    cerca = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))) / 255.0
    cerca = np.clip(cerca * 2.2, 0, 1)
    # la luz que llega a las hojas: la vela desde abajo, el farol desde la derecha y (al final) la guirnalda
    luz = (0.72 if encendido else 0.46) * np.clip((YY - 14) / 96.0, 0, 1) ** 1.3
    luz = luz + 0.5 * np.exp(-np.hypot(XX - FAROL[0], (YY - FAROL[1]) * 1.2) / 55.0)
    if encendido:
        g = np.zeros((H, W))
        for (x, y) in luces:
            g = np.maximum(g, np.exp(-((XX - x) ** 2 + (YY - y - 3) ** 2) / (2 * 15.0 ** 2)))
        luz = luz * 0.8 + 0.85 * g + 0.12
    img = capa_hojas(img, 21, 0.425, HOJA_F, cerca, luz * 0.8)
    img = pintar_ramas(img, m)
    solo_rama = m.astype(float)
    img = capa_hojas(img, 40, 0.525, HOJA_M, cerca, luz, evitar=solo_rama)
    img = capa_hojas(img, 63, 0.60, HOJA_A, cerca, luz, 1.3, evitar=solo_rama * 1.5)
    for cam in cables:                                               # los cables de la guirnalda
        trazo(img, cam, c("#0a0810"))
    return img


# ============================================================================= EL FONDO
def cielo():
    img = de_arr(degradado(np.clip(YY / 120.0, 0, 1), CIELO))
    R = np.random.RandomState(3)
    for _ in range(70):
        x, y = R.randint(0, W), R.randint(0, 110)
        P(img, x, y, ESTRELLA[min(2, int(R.rand() ** 2 * 3))])
    return img


def ventana_arco(F, cx, y0, y1, medio, prendida=1.0):
    for y in range(y0, y1 + 1):
        dy = max(0, (y0 + medio) - y)
        mw = int(round(medio * math.sqrt(max(0, 1 - (dy / medio) ** 2))))
        t = (y - y0) / (y1 - y0)
        col = VENT[min(3, int(1 + t * 2.4 * prendida))] if prendida > 0.3 else LAD[0]
        rect(F, cx - mw, y, cx + mw, y, col)
    if prendida > 0.3:
        rect(F, cx, y0, cx, y1, LAD[1])
        rect(F, cx - medio, y0 + medio + 2, cx + medio, y0 + medio + 2, LAD[1])
    rect(F, cx - medio - 2, y1 + 1, cx + medio + 2, y1 + 2, LAD[5])       # antepecho


def persona_lejos(F, x, yb, pelo, ropa, piel=PIEL2):
    poli(F, [(x - 8, yb), (x - 9, yb - 13), (x - 4, yb - 18), (x + 4, yb - 18), (x + 9, yb - 13), (x + 8, yb)], ropa)
    elipse(F, x + .5, yb - 22, 4.2, 5, piel)
    elipse(F, x + .5, yb - 25, 4.8, 3.6, pelo)


def mesa_lejos(F, x, y, rx):
    elipse(F, x, y, rx, 4, c("#e8d2a4"))
    elipse(F, x, y + 2, rx, 3.5, c("#a88c6c"))
    elipse(F, x, y, rx, 3.2, c("#f6e4b8"))
    rect(F, x - 1, y + 4, x + 1, y + 26, c("#2a1c22"))
    rect(F, x - 1, y - 5, x + 1, y - 2, VENT[3])                          # la velita
    rect(F, x - 2, y - 2, x + 2, y - 1, VENT[1])


def lejos():
    """Todo lo que queda fuera de foco: el galpón de ladrillo, las otras mesas, la gente. Se dibuja nítido,
    se desenfoca y se vuelve a reducir a pocos tonos planos."""
    F = cielo()
    pared = degradado(np.clip((YY - 78) / 110.0 + 0.16 + 0.22 * np.exp(-np.hypot(XX - 430, YY - 150) / 90.0)
                              + (ruido(W, H, 14, 5) - 0.5) * 0.2, 0, 1), LAD)
    a = np.array(F)
    m = YY >= 84
    a[m] = pared[m]
    F = Image.fromarray(a, "RGBA")
    rect(F, 0, 84, W - 1, 86, LAD[4])                                     # cornisa
    rect(F, 0, 87, W - 1, 88, LAD[0])
    for x in (336, 398, 474):                                             # pilastras
        rect(F, x, 89, x + 7, 176, LAD[2])
    ventana_arco(F, 240, 102, 146, 13, 1.0)
    ventana_arco(F, 366, 100, 142, 13, 0.9)
    ventana_arco(F, 436, 100, 142, 13, 1.0)
    ventana_arco(F, 60, 100, 142, 13, 0.6)
    ventana_arco(F, 150, 100, 142, 13, 0.0)
    # el toldo del restaurante con su fila de lucecitas
    poli(F, [(344, 146), (W, 146), (W, 156), (344, 154)], c("#1c3a34"))
    rect(F, 344, 146, W - 1, 147, c("#2f5a4a"))
    for x in range(348, W, 7):
        rect(F, x, 157, x + 1, 158, VENT[3])
    # el piso de la terraza
    piso = degradado(np.clip((YY - 168) / 110.0 + 0.25 * np.exp(-np.hypot(XX - 240, (YY - 220) * 2) / 160.0), 0, 1), PISO)
    a = np.array(F)
    m = YY >= 176
    a[m] = piso[m]
    F = Image.fromarray(a, "RGBA")
    rect(F, 0, 174, W - 1, 176, LAD[0])
    # macetones con plantas contra la pared
    for (x, r) in ((468, 15), (348, 9), (8, 12)):
        rect(F, x - r + 3, 166, x + r - 3, 186, c("#6a4034"))
        for k in range(7):
            elipse(F, x + math.cos(k * 1.3) * r * 0.6, 156 - abs(math.sin(k * 2.1)) * r, r * 0.6, r * 0.55,
                   (c("#1c3a26"), c("#2c5630"), c("#467a3a"))[k % 3])
    # las otras mesas, con gente
    persona_lejos(F, 424, 188, OP[2], c("#3a4468"))
    persona_lejos(F, 456, 190, c("#c9a060"), c("#a84a50"))
    mesa_lejos(F, 440, 190, 20)
    persona_lejos(F, 232, 178, OP[1], c("#e8dcc0"))
    persona_lejos(F, 250, 178, c("#7a4a30"), c("#3f5a4a"))
    mesa_lejos(F, 241, 181, 15)
    persona_lejos(F, 36, 186, c("#5a3a2a"), c("#7a5a8a"))
    persona_lejos(F, 84, 188, OP[1], c("#d8c8b0"))
    mesa_lejos(F, 60, 190, 22)
    persona_lejos(F, 118, 172, c("#2a2026"), c("#fff4e0"))                # un mozo de camisa blanca
    # el farol de pared
    rect(F, FAROL[0] - 1, FAROL[1] - 14, FAROL[0] + 1, FAROL[1] - 6, c("#1e1620"))
    rect(F, FAROL[0] - 4, FAROL[1] - 6, FAROL[0] + 4, FAROL[1] + 6, VENT[3])
    rect(F, FAROL[0] - 5, FAROL[1] - 7, FAROL[0] + 5, FAROL[1] - 6, c("#1e1620"))
    F = F.filter(ImageFilter.GaussianBlur(1.5))
    F = F.convert("RGB").quantize(56, dither=Image.Dither.NONE).convert("RGBA")
    F.paste(cielo().crop((0, 0, W, 81)), (0, 0))
    return F


def bokeh(img):
    """Redondeles de luz fuera de foco, de borde duro."""
    a = np.array(img).astype(float)
    R = np.random.RandomState(12)
    discos = [(452, 132, 9, VENT[1], .16), (476, 120, 6, VENT[2], .15), (418, 126, 5, VENT[1], .13),
              (446, 160, 7, c("#ff9a6a"), .13), (474, 172, 5, VENT[2], .14), (372, 158, 6, VENT[1], .12),
              (410, 168, 4, VENT[3], .14), (356, 128, 4, VENT[2], .12), (430, 96, 4, VENT[2], .12),
              (240, 160, 6, VENT[2], .13), (228, 150, 3, VENT[3], .13), (252, 146, 4, c("#ff9a6a"), .12),
              (30, 160, 6, VENT[1], .12), (96, 168, 5, VENT[2], .12), (14, 178, 4, VENT[3], .12),
              (128, 158, 4, c("#ff9a6a"), .12), (470, 200, 6, VENT[1], .1), (12, 208, 5, VENT[1], .1)]
    for (x, y, r, col, f) in discos:
        x, y = x + R.randint(-1, 2), y + R.randint(-1, 2)
        d = np.hypot(XX - x, YY - y)
        for k in range(3):
            a[:, :, k][d <= r] += col[k] * f
            a[:, :, k][(d <= r) & (d > r - 1.3)] += col[k] * f * 0.6
    return de_arr(a)


# La sombrilla: como en la foto, se le ve la panza con las varillas.
S_CUBO = (112, 86)
S_CERCA = [(-30, 120), (40, 137), (150, 143), (262, 132), (340, 106)]
S_LEJOS = [(340, 106), (226, 79), (110, 54), (28, 63), (-30, 80)]


def sombrilla():
    ids = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ids)
    borde = []                                                           # el ruedo, con la lona que se arquea entre varilla y varilla
    for i in range(4):
        p, q = S_CERCA[i], S_CERCA[i + 1]
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        mx, my = mx + (S_CUBO[0] - mx) * 0.07, my + (S_CUBO[1] - my) * 0.12
        tramo = [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * mx + t * t * q[0],
                  (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * (2 * my - (p[1] + q[1]) / 2) + t * t * q[1])
                 for t in np.linspace(0, 1, 14)]
        d.polygon([S_CUBO] + tramo, fill=1 + i)
        borde += tramo
    for i in range(4):
        d.polygon([S_CUBO, S_LEJOS[i], S_LEJOS[i + 1]], fill=5 + i)
    k = np.array(ids)
    dist = np.hypot(XX - S_CUBO[0], (YY - S_CUBO[1]) * 2.2)
    base = np.array([0, .58, .70, .62, .50, .36, .30, .24, .16])[k]
    v = base + 0.26 * np.clip(dist / 150.0, 0, 1) * (k < 5) + 0.1 * np.clip((YY - 60) / 50.0, 0, 1) * (k >= 5)
    v = v + 0.10 * np.exp(-np.hypot(XX - 240, YY - 150) / 80.0)          # el lado de la mesa, más encendido
    L = escalon(v, SOM)
    L[k == 0] = 0
    L = Image.fromarray(L, "RGBA")
    for p in S_LEJOS[1:-1]:                                              # costuras de los gajos de atrás
        trazo(L, [S_CUBO, p], SOM[0])
    for i, p in enumerate(S_CERCA):                                      # varillas
        trazo(L, [S_CUBO, p], c("#4a3830"))
    corredera = (S_CUBO[0], S_CUBO[1] + 22)
    for p in S_CERCA + S_LEJOS[1:-1]:                                    # los tensores, en estrella
        q = (S_CUBO[0] + (p[0] - S_CUBO[0]) * 0.42, S_CUBO[1] + (p[1] - S_CUBO[1]) * 0.42)
        trazo(L, [corredera, q], c("#3a2a28"))
    trazo(L, borde, SOM[5])                                              # el ruedo, con su volado
    trazo(L, [(x, y + 1) for x, y in borde], SOM[3])
    trazo(L, [(x, y + 2) for x, y in borde], SOM[2])
    rect(L, S_CUBO[0] - 1, S_CUBO[1] - 2, S_CUBO[0] + 1, 232, c("#33262a"))   # el palo
    rect(L, S_CUBO[0] + 1, S_CUBO[1] + 26, S_CUBO[0] + 1, 232, c("#8a6444"))
    rect(L, S_CUBO[0] - 2, S_CUBO[1] - 2, S_CUBO[0] + 2, S_CUBO[1] + 1, c("#33262a"))
    rect(L, corredera[0] - 2, corredera[1] - 1, corredera[0] + 2, corredera[1] + 2, c("#33262a"))
    rect(L, 109, 50, 111, 53, c("#33262a"))                              # el pompón de la punta
    return contornear(L, c("#33262a"))


def fondo(encendido=False):
    img = lejos()
    img = bokeh(img)
    img = arbol(img, encendido)
    pegar(img, sombrilla())
    img = sumar_luz(img, FAROL[0], FAROL[1], [(34, .07), (24, .08), (15, .12), (8, .2)], VENT[1])
    img = sumar_luz(img, FAROL[0], FAROL[1], [(4, .6), (2, .6)], VENT[3])
    if encendido:
        img = mezcla(img, YY < 150, (255, 200, 120), 0.05)
    a = np.array(img)
    a[:, :, 3] = 255
    return Image.fromarray(a, "RGBA")


# ============================================================================= LA MESA
def borde_mesa(x):
    cx, cy, rx, ry = MESA_E
    return cy - ry * math.sqrt(max(0.0, 1 - ((x + .5 - cx) / rx) ** 2))


def vaso(M, x, yb):
    """Vaso de agua: vidrio casi transparente, el agua azulada y un reflejo ámbar del lado de la vela."""
    lado = 1 if x < VELA[0] else -1
    for y in range(yb - 15, yb + 1):
        t = (yb - y) / 15.0
        mw = 3 + (1 if t > 0.35 else 0)
        for dx in range(-mw, mw + 1):
            if y >= yb - 10:
                col = alfa(c("#8fb4c8"), 150) if y > yb - 10 else alfa(c("#d8eef4"), 210)
            else:
                col = alfa(c("#e8f4f4"), 60)
            if abs(dx) == mw:
                col = alfa(c("#f4fbfa"), 200)
            P(M, x + dx, y, col)
    fila(M, x, yb, -3, 3, -15, alfa(c("#ffffff"), 220))
    fila(M, x, yb, -2, 2, 0, alfa(c("#c4d8dc"), 230))
    fila(M, x, yb, -3, 3, 1, alfa(c("#5a4a60"), 150))
    for y in range(yb - 12, yb - 2):
        P(M, x - 2 * lado, y, alfa(c("#ffffff"), 230))
    for y in range(yb - 8, yb - 1):
        P(M, x + 2 * lado, y, alfa(c("#ffc878"), 220))
    P(M, x + 2 * lado, yb - 9, alfa(c("#fff2c8"), 255))


def cubierto(M, x, y0, y1, tipo, incl):
    plata = tn("#7c7684", "#c4c0c6", "#f6f4f0")
    n = y1 - y0
    for i in range(n + 1):
        y = y1 - i
        xx = x + int(round(incl * i / n))
        cabeza = i > n * 0.55
        if tipo == "tenedor":
            if cabeza and i > n * 0.72:
                for dx in (-1, 1):
                    P(M, xx + dx, y, plata[2])
                P(M, xx, y, plata[1] if i % 2 else plata[2])
            elif cabeza:
                fila(M, xx, y, -1, 1, 0, plata[1])
            else:
                P(M, xx, y, plata[1])
                P(M, xx + 1, y, plata[2])
        else:
            if cabeza:
                fila(M, xx, y, -1, 1, 0, plata[2])
                P(M, xx - 1, y, plata[1])
            else:
                P(M, xx, y, plata[1])
                P(M, xx + 1, y, plata[2])
        P(M, xx + 2, y + 1, alfa(c("#6a5068"), 90))


def panera(M, x, yb):
    """La panera de mimbre con su servilleta y los pancitos."""
    mim = tn("#6a3e22", "#96602e", "#c08a40", "#e2b660")
    elipse(M, x - 4, yb + 1, 24, 4.5, alfa(c("#684668"), 100))
    T = capa()
    for j in range(13):                                                   # el canasto
        y = yb - j
        mw = 17 + int(round(j * 0.35))
        for dx in range(-mw, mw + 1):
            k = ((dx + mw) // 3 + j // 2) % 2
            col = mim[2 if k else 1]
            if j % 2 == 0 and (dx + mw) % 3 == 0:
                col = mim[0]
            if dx > mw - 5:
                col = mim[3] if k else mim[2]                             # el lado de la vela
            if dx < -mw + 3:
                col = mim[0] if not k else mim[1]
            P(T, x + dx, y, col)
    for dx in range(-22, 23):                                             # el borde trenzado
        P(T, x + dx, yb - 13, mim[3] if dx % 3 else mim[1])
        P(T, x + dx, yb - 14, mim[2] if (dx + 1) % 3 else mim[0])
    tela = tn("#b8a8b4", "#e6dccc", "#fffaf0")
    poli(T, [(x - 20, yb - 14), (x - 23, yb - 19), (x - 14, yb - 17), (x - 6, yb - 20), (x + 4, yb - 17),
             (x + 14, yb - 20), (x + 22, yb - 18), (x + 20, yb - 14)], tela[1])
    poli(T, [(x + 4, yb - 17), (x + 14, yb - 20), (x + 22, yb - 18), (x + 20, yb - 15), (x + 8, yb - 15)], tela[2])
    poli(T, [(x - 20, yb - 14), (x - 23, yb - 19), (x - 16, yb - 16), (x - 14, yb - 14)], tela[0])
    pan = tn("#8a4e22", "#c07e36", "#e2a852", "#f6d088")
    for (px_, py_, r) in ((-9, -21, 7), (7, -22, 7), (-1, -25, 6.5)):     # los pancitos
        elipse(T, x + px_, yb + py_, r, r * 0.68, pan[1])
        elipse(T, x + px_ + 1, yb + py_ - .5, r - 1.5, r * 0.68 - 1.2, pan[2])
        elipse(T, x + px_ + 2, yb + py_ - 1, r - 4, 1.4, pan[3])
        for k in (-2, 1):
            P(T, x + px_ + k, yb + py_ - 2, pan[0])
            P(T, x + px_ + k + 1, yb + py_ - 1, pan[0])
    M.alpha_composite(contornear(T, c("#4a2f2a")))


def aceitera(M, x, yb):
    """La botellita de aceite de oliva, que la vela atraviesa."""
    ac = tn("#5a5a1e", "#9a8c26", "#d4b63a", "#f6e27a")
    elipse(M, x + 7, yb + 1, 9, 2.6, alfa(c("#684668"), 100))
    elipse(M, x + 6, yb + 1, 5, 1.6, alfa(c("#f6d060"), 150))            # la luz que pasa por el aceite
    rect(M, x - 4, yb - 15, x + 4, yb, ac[1])
    rect(M, x - 4, yb - 15, x - 2, yb, ac[2])
    rect(M, x - 3, yb - 13, x - 3, yb - 3, ac[3])
    rect(M, x + 3, yb - 15, x + 4, yb, ac[0])
    rect(M, x - 4, yb - 17, x + 4, yb - 16, c("#c8d0b8"))                 # el vidrio vacío de arriba
    poli(M, [(x - 4, yb - 17), (x + 4, yb - 17), (x + 1, yb - 22), (x - 1, yb - 22)], c("#a8b8a0"))
    rect(M, x - 1, yb - 27, x + 1, yb - 22, c("#c8d0b8"))
    rect(M, x - 1, yb - 27, x - 1, yb - 20, c("#f4faf0"))
    rect(M, x - 2, yb - 29, x + 2, yb - 28, c("#6a5a50"))                 # el pico
    rect(M, x - 5, yb - 17, x - 5, yb, c("#4a2f2a"))
    rect(M, x + 5, yb - 17, x + 5, yb, c("#4a2f2a"))
    rect(M, x - 4, yb + 1, x + 4, yb + 1, c("#4a2f2a"))


def mesa():
    cx, cy, rx, ry = MESA_E
    dentro = ((XX + .5 - cx) / rx) ** 2 + ((YY + .5 - cy) / ry) ** 2 <= 1
    n1 = ruido(W, H * 3, 34, 11)[::3]
    n2 = ruido(W, H * 3, 10, 12)[::3]
    pozo = 1 - np.hypot((XX - VELA[0]) / 250.0, (YY - VELA[1]) / 62.0)
    v = 0.60 + 0.26 * np.clip(pozo, -1.2, 1) + (n1 - 0.5) * 0.24 + (n2 - 0.5) * 0.12
    a = degradado(np.clip(v, 0, 1), MARMOL)
    a[~dentro] = 0
    M = Image.fromarray(a, "RGBA")
    M = mezcla(M, dentro & (n2 > 0.66), (150, 138, 150), 0.16)            # nubes grises del mármol
    R = np.random.RandomState(8)
    for k in range(20):                                                   # las vetas
        x, y = R.uniform(-20, W), R.uniform(198, H)
        ang = R.uniform(-0.55, 0.55) + (math.pi if R.rand() < .5 else 0)
        col = VETA[k % 3]
        for i in range(R.randint(30, 120)):
            x += math.cos(ang) * 1.6
            y += math.sin(ang) * 0.7
            ang += R.normal(0, 0.16)
            if 0 <= int(x) < W and 0 <= int(y) < H and dentro[int(y), int(x)] and R.rand() > 0.12:
                P(M, x, y, col)
                if k % 5 == 0 and R.rand() < 0.5:
                    P(M, x, y + 1, VETA[2])
    # sombra de los dos sobre el borde del mármol y de los platos (violácea)
    edge = np.vectorize(borde_mesa)(XX[0])[None, :]
    prof = YY - edge
    for (px0, px1) in ((POS_RENA[0] - 44, POS_RENA[0] + 46), (POS_OCO[0] - 50, POS_OCO[0] + 50)):
        M = mezcla(M, dentro & (XX >= px0) & (XX <= px1) & (prof < 7), (104, 70, 104), 0.2)
        M = mezcla(M, dentro & (XX >= px0 + 3) & (XX <= px1 - 3) & (prof < 4), (104, 70, 104), 0.2)
    for (px_, py_), dx in ((PLATO_RENA, -3), (PLATO_OCO, 3)):
        m = dentro & (((XX - px_ - dx) / 31.0) ** 2 + ((YY - py_ - 4) / 10.5) ** 2 <= 1)
        M = mezcla(M, m, (104, 70, 110), 0.3)
    # el canto de la mesa: un filo de luz y el contorno
    a = np.array(M)
    filo = dentro & ~correr(dentro, 0, 1)
    a[filo] = MARMOL[5]
    a[correr(filo, 0, 1) & dentro] = MARMOL[4]
    a[correr(filo, 0, -1) & ~dentro] = c("#4a2f2a")
    M = Image.fromarray(a, "RGBA")
    # la vela: un vasito ámbar con su charco de luz
    for r, al in ((30, 26), (20, 34), (11, 46)):
        m = dentro & (((XX - VELA[0]) / r) ** 2 + ((YY - VELA[1] - 2) / (r * 0.34)) ** 2 <= 1)
        M = mezcla(M, m, (255, 226, 150), al / 255.0 * 1.6)
    vx, vy = VELA
    elipse(M, vx + .5, vy + 6, 9, 2.6, alfa(c("#6a4a58"), 110))
    rect(M, vx - 6, vy - 7, vx + 6, vy + 5, c("#7a3a24"))                 # el vasito ámbar
    rect(M, vx - 5, vy - 7, vx + 5, vy + 4, c("#e8902a"))
    rect(M, vx - 4, vy - 6, vx + 4, vy + 3, c("#ffb640"))
    rect(M, vx - 3, vy - 4, vx + 3, vy + 2, c("#ffd978"))
    rect(M, vx - 2, vy - 2, vx + 2, vy + 2, c("#fff2b8"))
    rect(M, vx - 1, vy - 1, vx + 1, vy + 1, c("#fffbe6"))
    rect(M, vx - 5, vy - 8, vx + 5, vy - 8, c("#fff2c8"))
    rect(M, vx - 4, vy + 5, vx + 4, vy + 5, c("#a85a2a"))
    rect(M, vx - 4, vy - 5, vx - 4, vy + 1, c("#ffe9a8"))                 # reflejo del vidrio
    px(M, vx, vy, [(0, -12), (0, -11), (0, -10), (1, -10), (0, -9)], c("#fffbe6"))    # la llama
    px(M, vx, vy, [(0, -14), (0, -13), (-1, -11), (1, -11), (-1, -10), (-1, -9), (1, -9)], c("#ffc04a"))
    px(M, vx, vy, [(1, -12), (-1, -12)], c("#f5903a"))
    panera(M, 76, 243)
    aceitera(M, 408, 240)
    # vasos y cubiertos
    for (x, yb) in ((228, 210), (356, 211)):
        elipse(M, x + (-5 if x < VELA[0] else 5), yb + 1.5, 6, 2, alfa(c("#5a4a70"), 90))
        vaso(M, x, yb)
    cubierto(M, 138, 206, 224, "tenedor", 2)
    cubierto(M, 213, 205, 222, "cuchillo", -1)
    cubierto(M, 266, 205, 222, "tenedor", 1)
    cubierto(M, 341, 206, 224, "cuchillo", -2)
    return M


# ============================================================================= LOS PLATOS
def plato_vacio():
    L = capa(60, 26)
    elipse(L, 30, 16.5, 29, 9, LOZA[0])
    elipse(L, 30, 16, 29, 8.6, LOZA[2])
    yy, xx = np.mgrid[0:26, 0:60]
    a = np.array(L)
    fuera = ((xx + .5 - 30) / 29.0) ** 2 + ((yy + .5 - 16) / 8.6) ** 2
    ala = (fuera <= 1) & (((xx + .5 - 30) / 22.0) ** 2 + ((yy + .5 - 16.5) / 6.2) ** 2 > 1)
    a[ala & (yy > 16) & (xx < 34)] = LOZA[3]                              # el ala, encendida del lado de abajo
    a[ala & (yy < 11)] = LOZA[1]
    pozo = ((xx + .5 - 30) / 22.0) ** 2 + ((yy + .5 - 16.5) / 6.2) ** 2 <= 1
    a[pozo] = LOZA[2]
    a[pozo & ~np.roll(pozo, 1, axis=0)] = LOZA[1]                         # la sombra del escalón del pozo
    a[pozo & ~np.roll(pozo, 2, axis=0) & (xx > 18) & (xx < 42)] = LOZA[1]
    a[pozo & ~np.roll(pozo, -1, axis=0)] = LOZA[3]
    return Image.fromarray(a, "RGBA")


def noqui(L, x, y, v=0):
    d, m, l = PASTA[1], PASTA[2], PASTA[3]
    g = [".mll.", "mlllm", "dmlmd", ".ddd."] if v % 2 == 0 else [".mlm.", "mllld", "dmmmd", ".dd.."]
    for j, f in enumerate(g):
        for i, ch in enumerate(f):
            if ch != ".":
                P(L, x + i, y + j, {"d": d, "m": m, "l": l}[ch])
    P(L, x + 2, y + 2, PASTA[1])                                          # la marquita del tenedor


def salsa(L, cx, cy, rx, ry, sem=0):
    elipse(L, cx, cy, rx, ry, SALSA[1])
    elipse(L, cx - 1, cy - .5, rx - 2, ry - 1.2, SALSA[2])
    R = np.random.RandomState(sem)
    for _ in range(int(rx)):
        x, y = cx + R.uniform(-rx, rx) * .7, cy + R.uniform(-ry, ry) * .6
        P(L, x, y, SALSA[3] if R.rand() < .5 else SALSA[0])


def albahaca(L, x, y):
    px(L, x, y, [(0, 0), (1, 0), (2, 1), (1, 1)], ALBA[1])
    px(L, x, y, [(0, 1), (3, 1)], ALBA[0])
    P(L, x + 1, y, ALBA[2])


def restos(L, sem):
    R = np.random.RandomState(sem)
    for k in range(5):                                                    # pasadas de pan / de tenedor por la salsa
        x, y = 30 + R.uniform(-13, 13), 16.5 + R.uniform(-3, 3)
        ang = R.uniform(-0.4, 0.4)
        for i in range(R.randint(5, 12)):
            x += math.cos(ang) * 1.0
            y += math.sin(ang) * 0.5
            if ((x - 30) / 20.0) ** 2 + ((y - 16.5) / 5.2) ** 2 < 1:
                P(L, x, y, SALSA[2] if (i + k) % 3 else SALSA[1])
                if k % 2 == 0:
                    P(L, x, y + 1, SALSA[3])


def plato_noquis(estado):
    L = plato_vacio()
    if estado == 0:
        salsa(L, 30, 15.5, 19, 5.2, 1)
        k = 0
        for (y, xs) in ((7, range(14, 44, 6)), (4, range(17, 41, 6)), (1, (23, 29)), (10, range(11, 47, 6)),
                        (13, range(15, 43, 6))):
            for x in xs:
                noqui(L, x + (k * 7) % 2, y + (k * 5) % 2, k)
                k += 1
        for (x, y) in ((20, 6), (33, 3), (27, 10), (38, 9), (24, 13), (40, 13), (16, 11)):
            px(L, x, y, [(0, 0), (1, 0), (0, 1)], SALSA[2])
            P(L, x + 1, y + 1, SALSA[1])
        albahaca(L, 28, 2)
        albahaca(L, 35, 8)
        px(L, 0, 0, [(22, 5), (31, 6), (37, 4), (26, 8), (41, 11), (19, 12)], DIENTE)   # queso rallado
    elif estado == 1:
        salsa(L, 29, 16, 18, 5, 2)
        restos(L, 3)
        k = 0
        for (y, xs) in ((10, (15, 21, 27)), (7, (18, 24)), (13, (12, 18, 24, 31))):
            for x in xs:
                noqui(L, x, y + k % 2, k)
                k += 1
        for (x, y) in ((20, 9), (26, 12), (16, 13)):
            px(L, x, y, [(0, 0), (1, 0), (0, 1)], SALSA[2])
        albahaca(L, 22, 6)
        px(L, 0, 0, [(24, 9), (17, 12), (29, 14)], DIENTE)
    else:
        restos(L, 4)
        px(L, 0, 0, [(38, 18), (39, 18)], PASTA[2])
        albahaca(L, 21, 18)
    return contornear(L, c("#4a2f2a"))


def nido(L, cx, cy, rx, ry, sem):
    """Un nido de fideos: hebras en arco, las de arriba más claras."""
    yy, xx = np.mgrid[0:26, 0:60]
    m = (((xx + .5 - cx) / rx) ** 2 + ((yy + .5 - cy) / ry) ** 2 <= 1) & (yy <= cy + ry * 0.75)
    a = np.array(L)
    a[m] = PASTA[0]
    L2 = Image.fromarray(a, "RGBA")
    T = capa(60, 26)
    d = ImageDraw.Draw(T)
    R = np.random.RandomState(sem)
    for i in range(int(rx * 3.2)):
        x, y = cx + R.uniform(-rx, rx) * .8, cy + R.uniform(-ry, ry * .5) * .8
        r1, r2 = R.uniform(3, rx * .6 + 2), R.uniform(1.5, ry * .5 + 1.5)
        a0 = R.uniform(0, 360)
        alto = 1 - (y - (cy - ry)) / (2 * ry)
        col = PASTA[min(3, max(1, int(1 + alto * 2.6 + R.uniform(-.6, .6))))]
        d.arc([x - r1, y - r2, x + r1, y + r2], a0, a0 + R.uniform(120, 250), fill=col)
    t = np.array(T)
    p = np.pad(m, 1)
    gordo = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | m
    t[~gordo] = 0
    L2.alpha_composite(Image.fromarray(t, "RGBA"))
    return L2


def plato_fideos(estado):
    L = plato_vacio()
    if estado == 0:
        elipse(L, 30, 16, 20, 5, SALSA[1])
        L = nido(L, 30, 10.5, 18, 9.5, 5)
        salsa(L, 30, 5.5, 8, 3, 6)
        px(L, 0, 0, [(26, 8), (27, 9), (35, 8), (36, 9), (30, 9), (24, 6)], SALSA[2])
        albahaca(L, 29, 2)
        px(L, 0, 0, [(27, 4), (33, 5), (31, 7), (36, 6), (24, 8)], DIENTE)
    elif estado == 1:
        elipse(L, 30, 16.5, 17, 4.6, SALSA[1])
        restos(L, 7)
        L = nido(L, 26, 13, 11, 5.5, 8)
        salsa(L, 26, 10, 4.5, 1.8, 9)
        albahaca(L, 27, 8)
        d = ImageDraw.Draw(L)
        d.arc([34, 13, 44, 19], 200, 20, fill=PASTA[2])
        d.arc([36, 15, 46, 21], 180, 330, fill=PASTA[3])
    else:
        restos(L, 10)
        d = ImageDraw.Draw(L)
        d.arc([22, 14, 32, 19], 190, 30, fill=PASTA[2])
        d.arc([34, 15, 41, 20], 0, 200, fill=PASTA[3])
        P(L, 27, 19, ALBA[1])
    return contornear(L, c("#4a2f2a"))


# ============================================================================= LAS CARAS
def ojo(L, ox, oy, ex, lado, iris, modo, dy=0):
    """Un ojo centrado en ex (5 px de ancho). lado = +1 el de la derecha de quien mira, -1 el otro."""
    oy = oy + dy
    if modo == "abierto":
        fila(L, ox, oy, ex - 2, ex + 2, -3, PEST)
        P(L, ox + ex + 3 * lado, oy - 2, PEST)
        fila(L, ox, oy, ex - 2, ex + 2, -2, DIENTE)
        fila(L, ox, oy, ex - 2, ex + 2, -1, DIENTE)
        for y in (-2, -1, 0):
            fila(L, ox, oy, ex - 1, ex + 1, y, iris)
        px(L, ox, oy, [(ex, -2), (ex, -1)], OSC)
        P(L, ox + ex + 1, oy, c("#b88248"))                               # la vela le enciende el iris de abajo
        P(L, ox + ex - 1, oy - 2, c("#ffffff"))
        px(L, ox, oy, [(ex - 2, 0), (ex + 2, 0)], PIEL2)
        fila(L, ox, oy, ex - 1, ex + 1, 1, PIEL2)
    elif modo == "trompita":                                              # bien, bien abiertos
        fila(L, ox, oy, ex - 2, ex + 2, -4, PEST)
        P(L, ox + ex + 3 * lado, oy - 3, PEST)
        P(L, ox + ex - 3 * lado, oy - 3, PEST)
        for y in (-3, -2, -1, 0):
            fila(L, ox, oy, ex - 2, ex + 2, y, DIENTE)
        for y in (-2, -1, 0):
            fila(L, ox, oy, ex - 1, ex + 1, y, iris)
        px(L, ox, oy, [(ex, -2), (ex, -1)], OSC)
        P(L, ox + ex + 1, oy, c("#b88248"))
        P(L, ox + ex - 1, oy - 2, c("#ffffff"))
        fila(L, ox, oy, ex - 2, ex + 2, 1, PIEL2)
    elif modo == "nervioso":                                              # bien abiertos, la pupila chiquita y de reojo
        fila(L, ox, oy, ex - 2, ex + 2, -3, PEST)
        P(L, ox + ex + 3 * lado, oy - 2, PEST)
        for y in (-2, -1, 0):
            fila(L, ox, oy, ex - 2, ex + 2, y, DIENTE)
        for y in (-1, 0):
            fila(L, ox, oy, ex - 2, ex - 1, y, iris)
        P(L, ox + ex - 1, oy, OSC)
        P(L, ox + ex - 2, oy - 1, c("#ffffff"))
        fila(L, ox, oy, ex - 2, ex + 2, 1, PIEL2)
    elif modo == "risa":                                                  # achinados: un arquito hacia arriba
        fila(L, ox, oy, ex - 1, ex + 1, -1, PEST)
        px(L, ox, oy, [(ex - 2, 0), (ex + 2, 0), (ex + 3 * lado, 1)], PEST)
        fila(L, ox, oy, ex - 1, ex + 1, 0, PIEL2)
    else:                                                                 # cerrados (parpadeo)
        fila(L, ox, oy, ex - 2, ex + 2, 0, PEST)
        P(L, ox + ex + 3 * lado, oy - 1, PEST)
        fila(L, ox, oy, ex - 1, ex + 1, 1, PIEL2)
        fila(L, ox, oy, ex - 2, ex + 2, -1, PIEL2)


def sombrear_cara(L, cara_m, lado_luz):
    """Piel: sombra del lado de afuera, filo de luz ámbar del lado de la vela."""
    a = np.array(L)
    sombra = cara_m & ~correr(cara_m, 2 * lado_luz, 0)
    luzm = cara_m & ~correr(cara_m, -2 * lado_luz, 0)
    a[sombra] = PIEL2
    a[cara_m & ~correr(cara_m, lado_luz, 0)] = PIELF
    a[luzm] = PIEL0
    return Image.fromarray(a, "RGBA")


def mascara_poli(w, h, pts):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([(int(round(x)), int(round(y))) for x, y in pts], fill=255)
    return np.array(m) > 0


def espejo(pts):
    return pts + [(-x, y) for x, y in reversed(pts)]


def inclinar(L, k):
    """Inclina el busto: cada fila se corre k px por cada fila que sube desde la base."""
    a = np.array(L)
    out = np.zeros_like(a)
    h = a.shape[0]
    for y in range(h):
        out[y] = np.roll(a[y], int(round((h - 1 - y) * k)), axis=0)
    return Image.fromarray(out, "RGBA")


def trompita(L, cx, y, osc, medio, claro, brillo_):
    """La boca en trompita: los labios juntos y para adelante, chiquitos, redondos y bien marcados."""
    y -= 1
    fila(L, cx, y, -1, 1, -3, medio)
    fila(L, cx, y, -2, 2, -2, claro)
    px(L, cx, y, [(-2, -2), (2, -2)], medio)
    fila(L, cx, y, -3, 3, -1, claro)
    px(L, cx, y, [(-3, -1), (3, -1)], medio)
    px(L, cx, y, [(-1, -2), (0, -2), (-1, -1)], brillo_)
    fila(L, cx, y, -2, 2, 0, osc)
    px(L, cx, y, [(-3, 0), (3, 0)], medio)
    fila(L, cx, y, -3, 3, 1, claro)
    px(L, cx, y, [(-3, 1), (3, 1)], medio)
    px(L, cx, y, [(-1, 1), (0, 1)], brillo_)
    fila(L, cx, y, -2, 2, 2, claro)
    px(L, cx, y, [(-2, 2), (2, 2)], medio)
    fila(L, cx, y, -1, 1, 3, medio)
    fila(L, cx, y, -1, 1, 5, PIEL2)
    px(L, cx, y, [(-5, -1), (-5, 0), (-6, 1), (5, -1), (5, 0), (6, 1)], PIEL2)   # los cachetes chupados


# ----------------------------------------------------------------------------- Rena
R_W, R_H, R_CX, R_EY, R_K, R_K_TROMPITA = 104, 124, 50, 40, 0.055, 0.10


def rena(expr):
    Wc, Hc, cx, ey = R_W, R_H, R_CX, R_EY
    L = capa(Wc, Hc)
    base = Hc - 1
    # el pelo de atrás (lo que se ve entre el cuello y los mechones)
    poli(L, [(cx - 20, ey - 8), (cx + 20, ey - 8), (cx + 24, ey + 40), (cx + 24, ey + 70), (cx - 24, ey + 70),
             (cx - 24, ey + 40)], RP[0])
    # top amarillo mostaza con escote en V
    poli(L, [(cx - 15, ey + 30), (cx + 15, ey + 30), (cx + 12, base), (cx - 12, base)], AM[2])
    poli(L, [(cx + 1, ey + 44), (cx + 12, ey + 34), (cx + 11, base), (cx + 3, base)], AM[3])
    for (x0, y0, x1, y1) in ((-6, 54, -3, 83), (4, 60, 6, 83), (-1, 50, 0, 70)):
        trazo(L, [(cx + x0, ey + y0), (cx + x1, ey + y1)], AM[1])
    trazo(L, [(cx + 7, ey + 52), (cx + 8, ey + 76)], AM[4])
    # el pecho y el cuello
    poli(L, [(cx - 10, ey + 28), (cx + 10, ey + 28), (cx, ey + 47)], PIEL1)
    poli(L, [(cx - 10, ey + 28), (cx - 5, ey + 28), (cx, ey + 44), (cx, ey + 47)], PIEL2)
    trazo(L, [(cx - 11, ey + 29), (cx, ey + 48), (cx + 11, ey + 29)], AM[1])
    trazo(L, [(cx - 10, ey + 29), (cx, ey + 47)], AM[0])
    rect(L, cx - 6, ey + 18, cx + 6, ey + 31, PIEL1)
    poli(L, [(cx - 6, ey + 19), (cx + 6, ey + 19), (cx + 6, ey + 24), (cx + 1, ey + 28), (cx - 6, ey + 27)], PIEL2)
    rect(L, cx - 6, ey + 19, cx + 5, ey + 23, PIEL3)
    rect(L, cx - 6, ey + 24, cx - 4, ey + 31, PIELF)
    rect(L, cx + 5, ey + 25, cx + 6, ey + 31, PIEL0)
    # cadenita con medalla y collar de perlitas
    trazo(L, [(cx - 6, ey + 31), (cx, ey + 41), (cx + 6, ey + 31)], ORO[0])
    px(L, cx, ey, [(0, 42), (0, 43), (-1, 43), (1, 43), (0, 44)], ORO[1])
    P(L, cx, ey + 43, ORO[2])
    for i, dx in enumerate(range(-7, 8, 2)):
        y = ey + 33 - int(round((abs(dx) / 7.0) ** 2 * 4))
        P(L, cx + dx, y, PERLA[2])
        P(L, cx + dx, y + 1, PERLA[1])
        P(L, cx + dx + 1, y + (0 if dx < 0 else 0), PERLA[0] if abs(dx) < 7 else PERLA[1])
    # campera de gamuza bordó, abierta
    for lado in (-1, 1):
        s = lambda dx, dy: (cx + lado * dx, ey + dy)                       # noqa: E731
        claro = lado == 1                                                  # el lado de la vela
        poli(L, [s(11, 28), s(24, 31), (cx + lado * 36, ey + 37), s(41, 50), s(43, 83), s(9, 83), s(8, 62),
                 s(12, 42)], BO[2] if claro else BO[1])
        poli(L, [s(31, 40), s(41, 50), s(43, 83), s(33, 83)], BO[1] if claro else BO[0])       # la manga
        trazo(L, [s(31, 42), s(32, 60), s(33, 83)], BO[0])
        poli(L, [s(11, 28), s(15, 30), s(14, 44), s(11, 62), s(12, 83), s(9, 83), s(8, 62), s(11, 42)],
             BO[4] if claro else BO[2])                                    # la vista del cierre
        trazo(L, [s(15, 31), s(14, 44), s(12, 62), s(13, 83)], BO[0])
        trazo(L, [s(24, 32), s(36, 38), s(40, 49)], BO[3] if claro else BO[2])                 # el hombro
        if claro:
            poli(L, [s(16, 60), s(27, 56), s(30, 83), s(15, 83)], BO[3])  # la luz de la vela sube por la gamuza
            trazo(L, [s(18, 70), s(27, 66)], BO[4])
            trazo(L, [s(17, 78), s(29, 75)], BO[4])
            for y in range(46, 84, 2):                                     # el cierre
                P(L, cx + 9 + (1 if y < 62 else 0), ey + y, c("#e8d8c0"))
        else:
            trazo(L, [s(17, 64), s(28, 60)], BO[2])
            trazo(L, [s(17, 76), s(29, 73)], BO[2])
    a = np.array(L)                                                        # el pelito de la gamuza
    yy, xx = np.mgrid[0:Hc, 0:Wc]
    hh = ((xx * 73856093) ^ (yy * 19349663)) & 63
    for i in (1, 2, 3):
        m = np.all(a == np.array(BO[i], np.uint8), axis=2) & (hh == 3)
        a[m] = BO[i + 1]
    L = Image.fromarray(a, "RGBA")
    # la cara
    mitad = [(0, -16), (7, -16), (11, -13), (13, -7), (14, 0), (14, 6), (13, 11), (11, 15), (8, 19), (4, 22), (0, 23)]
    pts = [(cx + x, ey + y) for x, y in espejo(mitad)]
    poli(L, pts, PIEL1)
    cm = mascara_poli(Wc, Hc, pts)
    L = sombrear_cara(L, cm, 1)
    rect(L, cx - 9, ey - 16, cx + 9, ey - 12, PIEL2)                       # la sombra del pelo en la frente
    # rubor y pecas
    fuerte = expr == "risa"
    for lado in (-1, 1):
        elipse(L, cx + lado * 9 + .5, ey + 7.5, 3.4, 2.3, RUBOR2 if fuerte else RUBOR)
    px(L, cx, ey, [(-4, 5), (-6, 7), (-8, 5), (-10, 7), (-2, 4), (4, 5), (6, 7), (8, 5), (10, 7), (2, 4), (0, 2),
                   (-7, 9), (7, 9), (-5, 3), (5, 3)], PECA)
    # nariz
    px(L, cx, ey, [(0, 6), (1, 7), (1, 8), (0, 7)], PIEL0)
    px(L, cx, ey, [(-2, 5), (-2, 6), (-2, 7), (-3, 8)], PIEL2)
    px(L, cx, ey, [(-2, 9), (2, 9)], PIEL3)
    px(L, cx, ey, [(-1, 10), (0, 10), (1, 10), (-3, 9), (3, 9)], PIEL2)
    P(L, cx - 3, ey + 9, ORO[1])                                           # la argollita
    # cejas
    dyc = {"risa": -2, "trompita": -3, "parpadeo": 0}.get(expr, -1)
    for lado in (-1, 1):
        for x in range(4, 10):
            P(L, cx + lado * x, ey - 6 + dyc, CEJA_R)
        px(L, cx, ey + dyc, [(lado * 3, -5), (lado * 4, -5), (lado * 5, -5), (lado * 10, -5)], CEJA_R)
    # ojos
    modo = {"normal": "abierto", "risa": "risa", "parpadeo": "cerrado", "trompita": "trompita"}[expr]
    for lado in (-1, 1):
        ojo(L, cx, ey, lado * 6, lado, IRIS_R, modo)
    # boca
    if expr == "risa":
        px(L, cx, ey, [(-8, 11), (8, 11)], LAB0)
        fila(L, cx, ey, -7, 7, 12, LAB1)
        fila(L, cx, ey, -6, 6, 13, DIENTE)
        fila(L, cx, ey, -5, 5, 14, DIENTE)
        px(L, cx, ey, [(-6, 14), (6, 14), (-7, 13), (7, 13)], LAB1)
        fila(L, cx, ey, -5, 5, 15, LAB0)
        fila(L, cx, ey, -4, 4, 16, LAB0)
        fila(L, cx, ey, -2, 2, 16, c("#e07a7a"))
        px(L, cx, ey, [(-5, 16), (5, 16), (-6, 15), (6, 15)], LAB1)
        fila(L, cx, ey, -4, 4, 17, LAB2)
        fila(L, cx, ey, -2, 2, 18, PIEL2)
    elif expr == "trompita":
        trompita(L, cx, ey + 14, LAB0, LAB1, LAB2, c("#f2a8a0"))
    else:
        px(L, cx, ey, [(-7, 12), (7, 12)], LAB0)
        fila(L, cx, ey, -6, 6, 13, LAB1)
        fila(L, cx, ey, -5, 5, 14, DIENTE)
        fila(L, cx, ey, -4, 4, 15, DIENTE)
        px(L, cx, ey, [(-6, 14), (6, 14), (-5, 15), (5, 15)], LAB1)
        fila(L, cx, ey, -4, 4, 16, LAB2)
        fila(L, cx, ey, -2, 2, 17, PIEL2)
    if expr != "trompita":
        px(L, cx, ey, [(-8, 10), (8, 10)], PIEL2)                          # hoyuelos
    # el pelo de adelante: raya al medio, lacio, por delante de los hombros hasta el pecho
    for lado in (-1, 1):
        claro = lado == 1
        s = lambda dx, dy: (cx + lado * dx, ey + dy)                       # noqa: E731
        fuera = [(0, -22), (8, -21), (15, -17), (19, -10), (21, 0), (22, 14), (23, 34), (25, 54), (25, 70), (21, 80)]
        dentro = [(15, 78), (13, 68), (14, 56), (12, 44), (11, 30), (13, 20), (14.5, 8), (13.5, -2), (10, -9),
                  (5, -14), (0, -16.5)]
        poli(L, [s(*p) for p in fuera + dentro], RP[2])
        poli(L, [s(13.5, -2), s(14.5, 8), s(13, 20), s(11, 30), s(12, 44), s(14, 56), s(15, 50), s(14, 30),
                 s(16, 12), s(15, 0)], RP[1])                              # la sombra pegada a la cara
        for linea_ in ([(6, -20), (13, -13), (17, -3), (18, 14), (19, 40), (21, 62), (20, 78)],
                       [(2, -19), (9, -14), (14, -6)],
                       [(16, 22), (16, 42), (18, 60), (17, 76)]):
            trazo(L, [s(*p) for p in linea_], RP[1])
        for linea_ in ([(9, -19), (16, -11), (19, 0), (20, 16)], [(4, -18), (10, -14), (13, -9)],
                       [(21, 30), (23, 52), (23, 68)] if claro else [(20, 30), (21, 50)]):
            trazo(L, [s(*p) for p in linea_], RP[3])
        for dx in (12, 14, 16, 18):                                        # el brillo de la coronilla
            for dy in ((-12, -11) if dx < 18 else (-9, -8)):
                P(L, cx + lado * dx, ey + dy + (dx - 12) // 2, RP[4])
        if claro:                                                          # la vela le enciende las puntas
            trazo(L, [s(17, 46), s(19, 62), s(18, 74)], RP[4])
            trazo(L, [s(22, 58), s(23, 70)], RP[5])
            trazo(L, [s(14, 60), s(15, 72)], RP[4])
        else:
            trazo(L, [s(24, 36), s(25, 54), s(25, 70)], RP[0])
            trazo(L, [s(18, 50), s(19, 66)], RP[3])
    for y in range(-22, -16):
        P(L, cx, ey + y, RP[0])
    L = inclinar(L, R_K_TROMPITA if expr == "trompita" else R_K)
    return contornear(L, CONT)


# ----------------------------------------------------------------------------- Oco
O_W, O_H, O_CX, O_EY, O_K, O_K_TROMPITA = 116, 134, 60, 38, -0.05, -0.095


def oco(expr):
    Wc, Hc, cx, ey = O_W, O_H, O_CX, O_EY
    L = capa(Wc, Hc)
    base = Hc - 1
    # la camisa crema
    cuerpo = espejo([(11, 34), (30, 39), (44, 46), (50, 60), (52, 95)])
    poli(L, [(cx + x, ey + y) for x, y in cuerpo], CAM[3])
    a = np.array(L)
    yy, xx = np.mgrid[0:Hc, 0:Wc]
    cam = a[:, :, 3] > 0
    idx = np.where(xx < cx + 10, 4, 3) - (np.abs(xx - cx) > 37)           # las mangas, un escalón más a la sombra
    a[cam] = np.array(CAM, np.uint8)[idx[cam]]
    a[cam & (yy > ey + 78) & (xx < cx + 30) & (((xx + yy) % 2) == 0) & ((yy % 2 == 0) | (yy > ey + 86))] = CAM[5]
    L = Image.fromarray(a, "RGBA")
    for lado in (-1, 1):
        s = lambda dx, dy: (cx + lado * dx, ey + dy)                       # noqa: E731
        trazo(L, [s(37, 56), s(36, 74), s(38, 95)], CAM[1])                # la sisa
        trazo(L, [s(38, 56), s(37, 74), s(39, 95)], CAM[0] if lado == 1 else CAM[1])
        trazo(L, [s(30, 62), s(22, 70)], CAM[2])                           # arrugas
        trazo(L, [s(33, 78), s(24, 84)], CAM[2])
        trazo(L, [s(12, 72), s(18, 90)], CAM[2])
        trazo(L, [s(30, 40), s(43, 47), s(49, 58)], CAM[4] if lado == -1 else CAM[3])
    # la cartera de botones
    trazo(L, [(cx - 3, ey + 52), (cx - 3, base)], CAM[2])
    trazo(L, [(cx + 3, ey + 52), (cx + 3, base)], CAM[1])
    for y in (60, 73, 86):
        px(L, cx, ey, [(0, y), (1, y), (0, y + 1), (1, y + 1)], CAM[2])
        P(L, cx, ey + y, CAM[0])
    # el cuello (de él) y el pecho por el cuello abierto
    rect(L, cx - 8, ey + 20, cx + 8, ey + 38, PIEL1)
    poli(L, [(cx - 10, ey + 34), (cx + 10, ey + 34), (cx + 3, ey + 50), (cx, ey + 52), (cx - 3, ey + 50)], PIEL1)
    poli(L, [(cx + 10, ey + 34), (cx + 5, ey + 34), (cx + 1, ey + 48), (cx, ey + 52), (cx + 3, ey + 50)], PIEL2)
    poli(L, [(cx - 8, ey + 22), (cx + 8, ey + 22), (cx + 8, ey + 28), (cx + 2, ey + 32), (cx - 8, ey + 29)], PIEL2)
    rect(L, cx - 7, ey + 22, cx + 8, ey + 26, PIEL3)
    rect(L, cx + 6, ey + 27, cx + 8, ey + 36, PIELF)
    rect(L, cx - 8, ey + 28, cx - 7, ey + 36, PIEL0)
    trazo(L, [(cx - 7, ey + 35), (cx, ey + 44), (cx + 7, ey + 35)], ORO[0])  # la cadenita
    P(L, cx, ey + 44, ORO[1])
    # el cuello de la camisa, abierto
    for lado in (-1, 1):
        s = lambda dx, dy: (cx + lado * dx, ey + dy)                       # noqa: E731
        poli(L, [s(9, 28), s(13, 29), s(20, 47), s(3, 52), s(8, 40)], CAM[4] if lado == -1 else CAM[3])
        trazo(L, [s(9, 29), s(8, 40), s(3, 52)], CAM[1])
        trazo(L, [s(3, 52), s(20, 47), s(13, 29)], CAM[1] if lado == -1 else CAM[0])
        trazo(L, [s(11, 33), s(10, 42), s(7, 48)], CAM[5] if lado == -1 else CAM[4])
    # orejas
    for lado in (-1, 1):
        elipse(L, cx + lado * 17 + .5, ey + 3.5, 2.6, 5, PIEL2 if lado == -1 else PIEL3)
        px(L, cx, ey, [(lado * 17, 1), (lado * 17, 2), (lado * 17, 3), (lado * 18, 4)], PIEL3 if lado == -1 else PIELF)
    # la cara
    mitad = [(0, -15), (9, -15), (14, -11), (16, -4), (16, 6), (15, 12), (13, 17), (10, 21), (6, 24), (0, 25)]
    pts = [(cx + x, ey + y) for x, y in espejo(mitad)]
    poli(L, pts, PIEL1)
    cm = mascara_poli(Wc, Hc, pts)
    L = sombrear_cara(L, cm, -1)
    # rubor
    for lado in (-1, 1):
        if expr == "nervioso":
            elipse(L, cx + lado * 11 + .5, ey + 8.5, 3.2, 2.2, RUBOR)
        else:
            elipse(L, cx + lado * 11 + .5, ey + 8.5, 2.6, 1.7, c("#f6b8a4"))
    # nariz
    px(L, cx, ey, [(-1, 6), (-1, 7), (-2, 8), (-1, 8)], PIEL0)
    px(L, cx, ey, [(2, 5), (2, 6), (3, 7), (3, 8), (3, 9)], PIEL2)
    px(L, cx, ey, [(-3, 10), (3, 10)], PIEL3)
    px(L, cx, ey, [(-2, 11), (-1, 11), (0, 11), (1, 11), (2, 11), (-4, 10), (4, 10)], PIEL2)
    # cejas
    for lado in (-1, 1):
        if expr == "nervioso":                                             # preocupadas: la punta de adentro para arriba
            px(L, cx, ey, [(lado * x, -9) for x in (3, 4, 5)], CEJA_O)
            px(L, cx, ey, [(lado * x, -8) for x in (3, 4, 5, 6, 7, 8)], CEJA_O)
            px(L, cx, ey, [(lado * x, -7) for x in (7, 8, 9, 10)], CEJA_O)
            P(L, cx + lado * 11, ey - 6, CEJA_O)
        else:
            d_ = {"trompita": -2, "parpadeo": 0}.get(expr, -1)
            px(L, cx, ey + d_, [(lado * x, -7) for x in range(4, 11)], CEJA_O)
            px(L, cx, ey + d_, [(lado * x, -6) for x in range(3, 9)], CEJA_O)
            P(L, cx + lado * 11, ey - 6 + d_, CEJA_O)
    # ojos
    modo = {"nervioso": "nervioso", "tranquilo": "abierto", "parpadeo": "cerrado", "trompita": "trompita"}[expr]
    for lado in (-1, 1):
        ojo(L, cx, ey, lado * 7, lado, IRIS_O, modo)
    # boca
    labio = c("#c98078")
    if expr == "nervioso":                                                 # sonrisa tiesa: los dientes apretados
        fila(L, cx, ey, -7, 7, 14, LAB0)
        fila(L, cx, ey, -7, 7, 15, DIENTE)
        fila(L, cx, ey, -7, 7, 16, DIENTE)
        for x in (-5, -2, 1, 4):
            px(L, cx, ey, [(x, 15), (x, 16)], DIENTE2)
        fila(L, cx, ey, -7, 7, 17, LAB0)
        px(L, cx, ey, [(-8, 15), (-8, 16), (8, 15), (8, 16), (-9, 14), (9, 14)], LAB0)
        fila(L, cx, ey, -3, 3, 19, PIEL2)
        # la gotita de sudor
        px(L, cx, ey, [(13, -5), (13, -4), (12, -3), (13, -3), (14, -3), (12, -2), (13, -2), (14, -2), (13, -1)],
           c("#a8dcf0"))
        px(L, cx, ey, [(12, -2), (13, -4)], c("#ffffff"))
        px(L, cx, ey, [(14, -2), (13, -1), (14, -1)], c("#5a9cc4"))
    elif expr == "trompita":
        trompita(L, cx, ey + 16, LAB0, c("#9a4a48"), c("#cf7672"), c("#f0a8a0"))
    else:
        px(L, cx, ey, [(-9, 12), (9, 12)], LAB0)
        fila(L, cx, ey, -8, 8, 13, LAB0)
        fila(L, cx, ey, -7, 7, 14, DIENTE)
        fila(L, cx, ey, -6, 6, 15, DIENTE)
        fila(L, cx, ey, -5, 5, 16, DIENTE)
        px(L, cx, ey, [(-8, 14), (8, 14), (-7, 15), (7, 15), (-6, 16), (6, 16)], LAB0)
        fila(L, cx, ey, -5, 5, 17, labio)
        fila(L, cx, ey, -3, 3, 19, PIEL2)
        px(L, cx, ey, [(-11, 9), (-11, 10), (-10, 11), (11, 9), (11, 10), (10, 11)], PIEL2)   # las comisuras de la risa
    # el pelo: corto, con el jopo peinado al costado
    fuera = [(-17, 0), (-18, -10), (-17, -18), (-13, -24), (-5, -27), (4, -28), (13, -26), (18, -20), (19, -10), (18, 0)]
    dentro = [(16, -1), (16, -7), (12, -8), (6, -10), (0, -12), (-6, -14), (-10, -14), (-14, -10), (-15, -1)]
    poli(L, [(cx + x, ey + y) for x, y in fuera + dentro], OP[2])
    poli(L, [(cx + x, ey + y) for x, y in [(4, -28), (12, -26), (17, -20), (18, -10), (17, 0), (15, -1), (15, -9),
                                           (12, -18), (6, -23)]], OP[1])
    for linea_ in ([(-11, -19), (-3, -23), (7, -22), (13, -16)], [(-12, -15), (-4, -19), (6, -18), (13, -11)],
                   [(-8, -24), (0, -26), (8, -25)]):
        trazo(L, [(cx + x, ey + y) for x, y in linea_], OP[3])
    trazo(L, [(cx - 10, ey - 21), (cx - 12, ey - 14), (cx - 13, ey - 9)], OP[1])      # la raya
    trazo(L, [(cx - 9, ey - 14), (cx - 5, ey - 14), (cx, ey - 12), (cx + 6, ey - 10), (cx + 10, ey - 8)], OP[4])
    trazo(L, [(cx - 15, ey - 16), (cx - 16, ey - 8), (cx - 15, ey - 2)], OP[3])       # el costado que mira a la vela
    px(L, cx, ey, [(-6, -21), (-5, -21), (-1, -22), (2, -21)], OP[4])
    L = inclinar(L, O_K_TROMPITA if expr == "trompita" else O_K)
    return contornear(L, CONT)


# ============================================================================= NUBES, LUCES, CHISPAS
def mascara_nube(w, h, sem=0):
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = w / 2.0 - 8, h / 2.0 - 7
    m = ((xx - cx) / (rx + 1)) ** 2 + ((yy - cy) / (ry + 1)) ** 2 <= 1
    n = max(8, int(round((w + h) / 11.0)))
    R = np.random.RandomState(sem)
    for i in range(n):
        ang = 2 * math.pi * (i + 0.25) / n
        r = R.uniform(5.2, 7.2) * (1.15 if abs(math.sin(ang)) < 0.5 else 1.0)
        bx, by = cx + math.cos(ang) * (rx - 1), cy + math.sin(ang) * (ry - 0.5)
        m |= (xx - bx) ** 2 + ((yy - by) * 1.12) ** 2 <= r * r
    m[0, :] = m[-1, :] = False
    m[:, 0] = m[:, -1] = False
    return m


def nube(w, h, tonos, sem=0):
    m = mascara_nube(w, h, sem)
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.zeros((h, w, 4), np.uint8)
    a[m] = tonos[2]
    a[m & ~correr(m, 0, -4)] = tonos[1]                                   # la panza de cada bulto, en sombra
    a[m & ~correr(m, 0, 3) & ~correr(m, 2, 0)] = tonos[3]                 # el lomo, con luz
    adentro = ((xx - (w - 1) / 2.0) / (w / 2.0 - 9)) ** 2 + ((yy - (h - 1) / 2.0) / (h / 2.0 - 7.5)) ** 2 <= 1
    a[m & adentro] = tonos[4] if tonos is NUBE else tonos[3]              # el claro donde va la frase
    a[m & ~(correr(m, 1, 0) & correr(m, -1, 0) & correr(m, 0, 1) & correr(m, 0, -1))] = tonos[0]
    return Image.fromarray(a, "RGBA")


def estrellita(L, x, y, r, col, centro=c("#ffffff")):
    for i in range(1, r + 1):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            P(L, x + dx, y + dy, col)
    if r >= 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            P(L, x + dx, y + dy, col)
    P(L, x, y, centro)


def nube_puf():
    """4 cuadros de 96x50 (la nube chica va centrada): se infla, se abre en copos, y quedan las estrellitas."""
    fw, fh = 96, 50
    hoja_ = capa(fw * 4, fh)
    cx, cy = fw // 2, fh // 2
    # 0: se infla y se pone blanca
    n0 = nube(88, 40, [NUBE[1], NUBE[3], NUBE[4], c("#ffffff"), c("#ffffff")], 0)
    hoja_.alpha_composite(n0, (cx - 44, cy - 20))
    for (x, y) in ((cx - 20, cy - 4), (cx + 16, cy + 3), (cx + 2, cy - 8)):
        estrellita(hoja_, x, y, 2, LUZ[3])
    R = np.random.RandomState(4)
    # 1 y 2: copos que se alejan
    for f, (dist, radio, n_est) in enumerate(((0.72, 6.0, 5), (1.0, 3.4, 8)), start=1):
        ox = fw * f
        T = capa(fw, fh)
        for i in range(9):
            ang = 2 * math.pi * i / 9 + 0.3
            x, y = cx + math.cos(ang) * 38 * dist, cy + math.sin(ang) * 17 * dist
            r = radio * (0.8 + 0.4 * ((i * 7) % 3) / 2)
            elipse(T, x, y, r, r * 0.85, NUBE[3] if f == 1 else NUBE[2])
            elipse(T, x - 1, y - 1, max(1, r - 2), max(1, r * 0.85 - 2), NUBE[4])
        T = contornear(T, NUBE[1] if f == 2 else NUBE[0])
        hoja_.alpha_composite(T, (ox, 0))
        for i in range(n_est):
            ang = 2 * math.pi * i / n_est + f
            d = R.uniform(0.25, 0.8) * dist
            estrellita(hoja_, ox + cx + math.cos(ang) * 34 * d, cy + math.sin(ang) * 15 * d,
                       3 if i % 3 == 0 else 2, LUZ[3] if i % 2 else LUZ[2])
    # 3: sólo chispas, y en el centro la que se va a volver lucecita
    ox = fw * 3
    for i in range(10):
        ang = 2 * math.pi * i / 10 + 0.7
        d = R.uniform(0.5, 1.12)
        x, y = ox + cx + math.cos(ang) * 38 * d, cy + math.sin(ang) * 18 * d
        if i % 3 == 0:
            estrellita(hoja_, x, y, 2, LUZ[2])
        else:
            P(hoja_, x, y, LUZ[3] if i % 2 else NUBE[2])
    estrellita(hoja_, ox + cx, cy, 4, LUZ[3], LUZ[4])
    px(hoja_, ox + cx, cy, [(1, 0), (-1, 0), (0, 1), (0, -1)], LUZ[4])
    return hoja_


LUZ_G = [["...k...", "..KKK..", "..KkK..", ".oYYYo.", "oYWWYYo", "oYWWYYo", "oYYYYyo", ".oYYyo.", "..ooo.."],
         ["...k...", "..KKK..", "..KkK..", ".nyyyn.", "nyYWyyn", "nyYYyyn", "nyyyyon", ".nyyon.", "..nnn.."]]
LUZ_PAL = {"k": c("#1a1418"), "K": c("#3a2c30"), "o": LUZ[1], "Y": LUZ[3], "W": LUZ[4], "y": LUZ[2], "n": LUZ[0]}


def luz():
    L = capa(14, 9)
    for f, g in enumerate(LUZ_G):
        for j, fl in enumerate(g):
            for i, ch in enumerate(fl):
                if ch != ".":
                    L.putpixel((f * 7 + i, j), LUZ_PAL[ch])
    return L


def brillo():
    L = capa(9, 9)
    estrellita(L, 4, 4, 4, LUZ[3], LUZ[4])
    px(L, 4, 4, [(1, 0), (-1, 0), (0, 1), (0, -1)], LUZ[4])
    px(L, 4, 4, [(4, 0), (-4, 0), (0, 4), (0, -4)], LUZ[1])
    px(L, 4, 4, [(1, 1), (-1, 1), (1, -1), (-1, -1)], LUZ[2])
    return L


def halo():
    n = 33
    yy, xx = np.mgrid[0:n, 0:n]
    d = np.hypot(xx - 16, yy - 16)
    a = np.zeros((n, n, 4), np.uint8)
    a[:, :, 0], a[:, :, 1], a[:, :, 2] = 255, 196, 104
    for r, al in ((16, 10), (12, 22), (8, 40), (5, 66)):
        a[:, :, 3][d <= r] = al
    return Image.fromarray(a, "RGBA")


# ============================================================================= SALIDA
def poner_busto(img, b, pos):
    pegar(img, b, pos[0] - b.width // 2, pos[1] - b.height)


def poner_centro(img, s, pos):
    pegar(img, s, pos[0] - s.width // 2, pos[1] - s.height // 2)


def nube_con_frase(n, frase, col):
    n = n.copy()
    lineas = frase.split("|")
    y = n.height // 2 - (len(lineas) * 7 - 2) // 2
    for ln in lineas:
        texto(n, (n.width - ancho_texto(ln)) // 2, y, ln, col)
        y += 7
    return n


def componer(F, piezas, luces, rena_k, oco_k, nubes, platos=0):
    img = F.copy()
    lz = piezas["luz"]
    for i, (x, y) in enumerate(luces):
        pegar(img, piezas["halo"], x - 16, y + 5 - 16)
    for i, (x, y) in enumerate(luces):
        pegar(img, lz.crop((0, 0, 7, 9)) if i % 5 else lz.crop((7, 0, 14, 9)), x - 3, y)
    poner_busto(img, piezas[rena_k], POS_RENA)
    poner_busto(img, piezas[oco_k], POS_OCO)
    pegar(img, piezas["mesa"])
    poner_centro(img, piezas["plato_noquis_%d" % platos], PLATO_RENA)
    poner_centro(img, piezas["plato_fideos_%d" % platos], PLATO_OCO)
    for (clave, frase, pos) in nubes:
        n = nube_con_frase(piezas[clave], frase, c("#f4f2ff") if clave == "nube_oscura" else c("#4a4468"))
        poner_centro(img, n, pos)
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    cables, luces = puntos_de_luz()
    piezas = {
        "fondo": fondo(False), "fondo_luces": fondo(True), "mesa": mesa(),
        "rena_normal": rena("normal"), "rena_risa": rena("risa"), "rena_parpadeo": rena("parpadeo"),
        "oco_nervioso": oco("nervioso"), "oco_tranquilo": oco("tranquilo"), "oco_parpadeo": oco("parpadeo"),
        "rena_trompita": rena("trompita"), "oco_trompita": oco("trompita"),
        "nube_chica": nube(80, 34, NUBE, 1), "nube_grande": nube(110, 44, NUBE, 2),
        "nube_oscura": nube(80, 34, NUBE_O, 1), "nube_puf": nube_puf(),
        "luz": luz(), "brillo": brillo(), "halo": halo(),
    }
    for e in range(3):
        piezas["plato_noquis_%d" % e] = plato_noquis(e)
        piezas["plato_fideos_%d" % e] = plato_fideos(e)
    for nombre, im in piezas.items():
        # Los bustos en pixel art NO se guardan: Oco dijo (21/12) que las caras no se parecían. Las caras
        # de la cena se hacen con Nano Banana (arte/prompts_retratos.md, "Puerto Madero: la cena").
        if nombre.startswith(("rena_", "oco_")):
            continue
        im.save(SALIDA / (nombre + ".png"))
    # de dónde salen las nubes: la coronilla de Oco, ya inclinado
    arriba = O_EY - 28
    cabeza = [POS_OCO[0] - O_W // 2 + O_CX + int(round((O_H - 1 - arriba) * O_K)), POS_OCO[1] - O_H + arriba]
    datos = {
        "luces": luces,
        "rena": list(POS_RENA), "oco": list(POS_OCO),
        "plato_rena": list(PLATO_RENA), "plato_oco": list(PLATO_OCO),
        "cabeza_oco": cabeza,
        "vela": list(VELA),
        "tamanos": {k: list(v.size) for k, v in piezas.items()},
        "notas": {
            "luces": "cada punto es el centro de arriba de luz.png (el cablecito): pegar en (x-3, y). "
                     "Están ordenadas para que el árbol se llene parejo.",
            "rena_oco": "centro de la base del busto: pegar en (x - ancho/2, y - alto).",
            "platos": "centro del plato: pegar en (x - 30, y - 13).",
            "orden": "fondo, (fondo_luces fundido), halos y luces, bustos, mesa, platos, nubes, chispas.",
            "nube_puf": "4 cuadros de 96x50, la nube chica (80x34) va centrada en el cuadro.",
            "luz": "2 cuadros de 7x9: prendida y titilando.",
            "trompita": "rena_trompita y oco_trompita (la selfie del final): misma base y tamaño, más inclinados.",
        },
    }
    txt = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False))
                              for k, v in datos.items()) + "\n}\n"
    (SALIDA / "cena.json").write_text(txt, encoding="utf-8")
    if "--preview" not in sys.argv:          # la preview usa los bustos descartados
        print("listo:", SALIDA, "-", len(luces), "luces, cabeza_oco", cabeza)
        return
    fin = componer(piezas["fondo_luces"], piezas, luces, "rena_risa", "oco_tranquilo",
                   [("nube_chica", "Y SI DICE|QUE NO", (352, 60)), ("nube_grande", "Y SI SE ME CAE|EL RAMO", (150, 84))])
    fin.resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / "preview_cena.png")
    ini = componer(piezas["fondo"], piezas, [], "rena_normal", "oco_nervioso",
                   [("nube_chica", "Y SI DICE|QUE NO", (340, 52)), ("nube_grande", "Y SI SE ME CAE|EL RAMO", (214, 40)),
                    ("nube_oscura", "QUE LE DIGO", (400, 104))])
    ini.resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / "preview_cena_inicio.png")
    print("listo:", SALIDA, "-", len(luces), "luces, cabeza_oco", cabeza)


if __name__ == "__main__":
    main()
