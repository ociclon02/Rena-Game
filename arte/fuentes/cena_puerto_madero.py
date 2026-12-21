#!/usr/bin/env python3
"""La cena en La Parolaccia de Puerto Madero: el minijuego "Los nervios de Oco" (480x270).

EN PRIMERA PERSONA, como la otra cena (scripts/zonas/cena/mesa.gd): la jugadora es Rena, sentada, y enfrente
está Oco mirándola. Oco NO se dibuja acá: son las capas de arte/escenarios/cena/figuras/mesa_oco_*.png
(figuras_grandes.py), con el cuerpo `mesa_oco_cuerpo_madero.png` (camisa crema), esquina en (140, 0).

Genera en arte/escenarios/puerto_madero/cena/:
  fondo.png              la terraza de noche: el árbol oscuro haciendo arco sobre Oco, la sombrilla crema a la
                         izquierda, las torres de Puerto Madero y el galpón de ladrillo fuera de foco
  fondo_luces.png        (extra) el mismo fondo con la copa iluminada por la guirnalda: para fundir al final
  mesa.png               la mesa redonda de mármol vista desde la silla de Rena (el borde de enfrente le tapa
                         la cintura a Oco), con velas, vasos, cubiertos, panera y aceitera
  plato_fideos_0/1/2.png          60x26: el plato de Oco, del otro lado (lleno, a la mitad, vacío con restos)
  plato_noquis_cerca_0/1/2.png    170x70: el plato de Rena, en primer plano
  plato_noquis_0/1/2.png          60x26: (extra) los ñoquis en chico, por si hacen falta
  nube_chica.png, nube_grande.png, nube_oscura.png, nube_puf.png (4 cuadros de 96x50)
  luz.png (2 cuadros de 7x9), brillo.png (9x9), halo.png (extra, 33x33)
  cena.json              puntos de cuelgue de las luces y posiciones
  lios/*.png, lios.json  "que nada arruine el momento": el brazo del mozo con el rallador y las montañas de
                         queso, el tuco y la servilleta, la mano que tapa la vela, la mesa con las velas apagadas,
                         el viento, la paloma... con sus anclas en lios/lios.json y lios/preview_lios.png
  ../gaviota.png         la gaviota del dique (3 cuadros de 14x10), para los sprites de 24x48
  preview_cena_frente.png         el arranque, x2;  preview_cena_frente_final.png  con todas las luces, x2

Las fotos de referencia (privadas) están en arte/referencias/puerto_madero/parolaccia_*.jpg.
Luz: ámbar desde abajo (las velas de la mesa) y del costado; sombras azuladas/violáceas.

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
FIGURAS = RAIZ / "escenarios" / "cena" / "figuras"
ESQ_OCO = (140, 0)               # esquina de las capas mesa_oco_*.png (200x210); la cabeza queda en (240, 74)
CAPAS_OCO = ("cuerpo_madero", "cabeza", "ojos_vos", "cejas", "boca_sonrisa")
PLATO_OCO = (240, 203)           # centro del plato de fideos (60x26), del otro lado de la mesa
PLATO_RENA = (240, 250)          # centro del plato de ñoquis de primer plano (170x70; se corta abajo)
MESA_E = (240, 286, 300, 98)     # elipse del tablero: cx, cy, rx, ry (el borde de enfrente queda en y = 188)
VELA = (158, 216)
VELA_2 = (330, 212)
VASO_OCO = (287, 202)            # centro de la base del vaso de agua de Oco
PANERA = (66, 246)               # centro de la base de la panera
FAROL = (463, 128)
TECHO = 108                      # la cornisa del galpón: arriba queda el cielo, detrás de la cabeza de Oco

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
PIEL2 = c("#e3a88e")
DIENTE = c("#fff8e8")
OP = tn("#1e1416", "#33201e", "#4c2e24", "#6e442e", "#96643c")                     # castaños de la gente de lejos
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
    ([(396, 104), (340, 70), (290, 40), (240, 26), (190, 30), (130, 40), (72, 32), (20, 24), (-6, 19)], 10, 3),
    ([(393, 104), (362, 48), (310, 22), (250, 10), (180, 8), (120, 8), (70, 4)], 9, 2.5),
    ([(398, 104), (432, 70), (476, 48), (486, 44)], 8, 3.5),
    ([(318, 55), (303, 68), (294, 80)], 4, 2),                 # dos ramitas que bajan a los lados de la cabeza de Oco
    ([(180, 31), (175, 50), (184, 63)], 4, 2),
    ([(310, 22), (292, 8), (282, -2)], 4, 2),
    ([(432, 70), (452, 88), (474, 95)], 4.5, 2),
    ([(362, 48), (384, 28), (398, 8)], 5, 2.5),
    ([(72, 32), (48, 44), (30, 47)], 3, 2),
]
# Guirnaldas: cables que cuelgan de rama a rama (A, B, panza, cuántas luces).
GUIRNALDAS = [
    ((20, 24), (72, 32), 8, 3), ((72, 32), (130, 40), 7, 3), ((130, 40), (190, 30), 9, 3),
    ((190, 30), (240, 26), 5, 2), ((240, 26), (290, 40), 5, 2), ((290, 40), (340, 70), 6, 3),
    ((340, 70), (396, 101), 5, 2),
    ((120, 8), (180, 8), 7, 3), ((180, 8), (250, 10), 7, 3), ((250, 10), (310, 22), 7, 3),
    ((310, 22), (362, 48), 6, 3), ((399, 100), (432, 70), 5, 2), ((432, 70), (476, 48), 7, 3),
]
# Luces que cuelgan derecho de una ramita: (x, y de la rama, largo del cablecito)
COLGANTES = [(302, 69, 5), (294, 81, 4), (175, 51, 5), (184, 64, 4), (453, 90, 4), (470, 96, 3), (386, 28, 6),
             (40, 46, 4)]


def tapa_oco():
    """Máscara de lo que tapa la figura de Oco (cuerpo + cabeza), para no colgarle luces atrás."""
    m = np.zeros((H, W), bool)
    for k in ("cuerpo_madero", "cabeza"):
        f = FIGURAS / ("mesa_oco_%s.png" % k)
        if f.exists():
            a = np.array(Image.open(f).convert("RGBA"))[:, :, 3] > 0
            m[ESQ_OCO[1]:ESQ_OCO[1] + a.shape[0], ESQ_OCO[0]:ESQ_OCO[0] + a.shape[1]] |= a
    return m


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
    tapa = tapa_oco()                                                # las que quedarían detrás de la cabeza, afuera
    luces = [q for q in luces if not tapa[max(0, q[1] - 2):q[1] + 12, max(0, q[0] - 6):q[0] + 7].any()]
    # orden: cada luz nueva es la más lejana de las ya prendidas, así el árbol se llena parejo
    orden = [min(range(len(luces)), key=lambda i: abs(luces[i][0] - 300) + abs(luces[i][1] - 70))]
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
    fondo_copa = fondo_copa - 50 * np.exp(-((XX - 240) / 62.0) ** 2)      # el arco sobre la cabeza de Oco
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
    img = de_arr(degradado(np.clip(YY / 125.0, 0, 1), CIELO))
    R = np.random.RandomState(3)
    for _ in range(90):
        x, y = R.randint(0, W), R.randint(0, 104)
        P(img, x, y, ESTRELLA[min(2, int(R.rand() ** 2 * 3))])
    for (x, y) in ((206, 50), (284, 58), (196, 84), (300, 92), (160, 70)):     # las que se ven al lado de Oco
        P(img, x, y, ESTRELLA[2])
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            P(img, x + dx, y + dy, ESTRELLA[0])
    # las torres de Puerto Madero, lejos, con las ventanitas prendidas
    torre = tn("#141a3c", "#1b2248", "#262e58")
    for i, (x0, x1, y0) in enumerate(((120, 142, 70), (150, 176, 52), (182, 204, 66), (268, 290, 48), (296, 326, 72),
                                      (340, 360, 58), (420, 446, 64), (30, 58, 74), (66, 84, 60))):
        rect(img, x0, y0, x1, TECHO, torre[i % 2])
        rect(img, x1 - 3, y0, x1, TECHO, torre[2])
        rect(img, x0 + 3, y0 - 4, x0 + 8, y0, torre[i % 2])
        for y in range(y0 + 4, TECHO - 2, 4):
            for x in range(x0 + 2, x1 - 1, 3):
                r = R.rand()
                if r < 0.30:
                    P(img, x, y, VENT[2] if r < 0.2 else c("#8a7a6a"))
                    if r < 0.07:
                        P(img, x, y + 1, VENT[1])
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
    pared = degradado(np.clip((YY - TECHO + 6) / 100.0 + 0.16 + 0.22 * np.exp(-np.hypot(XX - 430, YY - 150) / 90.0)
                              + (ruido(W, H, 14, 5) - 0.5) * 0.2, 0, 1), LAD)
    a = np.array(F)
    m = YY >= TECHO
    a[m] = pared[m]
    F = Image.fromarray(a, "RGBA")
    rect(F, 0, TECHO, W - 1, TECHO + 2, LAD[4])                           # cornisa
    rect(F, 0, TECHO + 3, W - 1, TECHO + 4, LAD[0])
    for x in (336, 398, 474):                                             # pilastras
        rect(F, x, TECHO + 5, x + 7, 176, LAD[2])
    ventana_arco(F, 312, 118, 150, 11, 1.0)
    ventana_arco(F, 366, 118, 150, 11, 0.9)
    ventana_arco(F, 436, 118, 150, 11, 1.0)
    ventana_arco(F, 30, 118, 150, 11, 0.6)
    ventana_arco(F, 160, 118, 150, 11, 0.0)
    # el toldo del restaurante con su fila de lucecitas
    poli(F, [(296, 154), (W, 154), (W, 163), (296, 161)], c("#1c3a34"))
    rect(F, 296, 154, W - 1, 155, c("#2f5a4a"))
    for x in range(300, W, 7):
        rect(F, x, 164, x + 1, 165, VENT[3])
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
    persona_lejos(F, 322, 180, OP[1], c("#e8dcc0"))
    persona_lejos(F, 346, 180, c("#7a4a30"), c("#3f5a4a"))
    mesa_lejos(F, 334, 183, 15)
    persona_lejos(F, 36, 186, c("#5a3a2a"), c("#7a5a8a"))
    persona_lejos(F, 84, 188, OP[1], c("#d8c8b0"))
    mesa_lejos(F, 60, 190, 22)
    persona_lejos(F, 150, 176, c("#2a2026"), c("#fff4e0"))                # un mozo de camisa blanca
    # el farol de pared
    rect(F, FAROL[0] - 1, FAROL[1] - 14, FAROL[0] + 1, FAROL[1] - 6, c("#1e1620"))
    rect(F, FAROL[0] - 4, FAROL[1] - 6, FAROL[0] + 4, FAROL[1] + 6, VENT[3])
    rect(F, FAROL[0] - 5, FAROL[1] - 7, FAROL[0] + 5, FAROL[1] - 6, c("#1e1620"))
    F = F.filter(ImageFilter.GaussianBlur(1.5))
    F = F.convert("RGB").quantize(56, dither=Image.Dither.NONE).convert("RGBA")
    F.paste(cielo().crop((0, 0, W, TECHO - 2)), (0, 0))
    return F


def bokeh(img):
    """Redondeles de luz fuera de foco, de borde duro."""
    a = np.array(img).astype(float)
    R = np.random.RandomState(12)
    discos = [(452, 132, 9, VENT[1], .16), (476, 120, 6, VENT[2], .15), (418, 126, 5, VENT[1], .13),
              (446, 160, 7, c("#ff9a6a"), .13), (474, 172, 5, VENT[2], .14), (372, 158, 6, VENT[1], .12),
              (410, 168, 4, VENT[3], .14), (356, 132, 4, VENT[2], .12), (430, 120, 4, VENT[2], .12),
              (306, 170, 6, VENT[2], .13), (180, 160, 3, VENT[3], .13), (296, 142, 4, c("#ff9a6a"), .12),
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
S_CUBO = (78, 92)
S_CERCA = [(-44, 124), (6, 140), (90, 146), (172, 136), (226, 114)]
S_LEJOS = [(226, 114), (156, 86), (76, 62), (16, 70), (-44, 86)]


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
    rect(L, 75, 58, 77, 61, c("#33262a"))                              # el pompón de la punta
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


def vaso(M, x, yb, mw=3, alto=15):
    """Vaso de agua: vidrio casi transparente, el agua azulada y un reflejo ámbar del lado de la vela."""
    lado = 1 if x < 240 else -1
    agua = int(alto * 0.66)
    for y in range(yb - alto, yb + 1):
        t = (yb - y) / float(alto)
        w = mw + (1 if t > 0.35 else 0)
        for dx in range(-w, w + 1):
            if y >= yb - agua:
                col = alfa(c("#8fb4c8"), 150) if y > yb - agua else alfa(c("#d8eef4"), 210)
            else:
                col = alfa(c("#e8f4f4"), 60)
            if abs(dx) == w:
                col = alfa(c("#f4fbfa"), 200)
            P(M, x + dx, y, col)
    fila(M, x, yb, -mw, mw, -alto, alfa(c("#ffffff"), 220))
    fila(M, x, yb, -mw + 1, mw - 1, 0, alfa(c("#c4d8dc"), 230))
    fila(M, x, yb, -mw, mw, 1, alfa(c("#5a4a60"), 150))
    for y in range(yb - alto + 3, yb - 2):
        P(M, x - (mw - 1) * lado, y, alfa(c("#ffffff"), 230))
    for y in range(yb - agua + 2, yb - 1):
        P(M, x + (mw - 1) * lado, y, alfa(c("#ffc878"), 220))
        if mw > 4:
            P(M, x + (mw - 2) * lado, y, alfa(c("#ffe2a8"), 170))
    P(M, x + (mw - 1) * lado, yb - agua + 1, alfa(c("#fff2c8"), 255))


def cubierto_cerca(M, tipo, a, b):
    """Los cubiertos de Rena, en primer plano: de `a` (la punta, lejos) a `b` (el mango, que se va de la pantalla)."""
    plata = tn("#7c7684", "#b8b4bc", "#dedbde", "#fbf9f4")
    T = capa()
    ax, ay = a
    bx, by = b
    n = by - ay
    for i in range(n + 1):
        t = i / float(n)
        x = ax + (bx - ax) * t
        y = ay + i
        if tipo == "tenedor":
            if t < 0.20:                                                  # los dientes
                for dx in (-3, -1, 1, 3):
                    P(T, x + dx, y, plata[3] if dx < 0 else plata[2])
            elif t < 0.30:
                fila(T, int(round(x)), y, -3, 3, 0, plata[2])
                fila(T, int(round(x)), y, -3, -1, 0, plata[3])
            elif t < 0.38:
                fila(T, int(round(x)), y, -2, 2, 0, plata[2])
            else:
                w = 1 if t < 0.7 else 2
                fila(T, int(round(x)), y, -w, w, 0, plata[2])
                P(T, x - w, y, plata[3])
                P(T, x + w, y, plata[1])
        else:
            if t < 0.52:                                                  # la hoja
                w = 1 + (2 if t > 0.06 else 0 if t < 0.02 else 1)
                fila(T, int(round(x)), y, -w + 1, w, 0, plata[2])
                P(T, x - w + 1, y, plata[3])
                P(T, x + w, y, plata[1])
            else:
                w = 2
                fila(T, int(round(x)), y, -w, w, 0, plata[1])
                P(T, x - w, y, plata[2])
                P(T, x, y, plata[2])
    a_ = np.array(T)[:, :, 3] > 0
    M.paste(mezcla(M, correr(a_, 3, 2) & (np.array(M)[:, :, 3] > 0), (104, 70, 110), 0.3))
    M.alpha_composite(contornear(T, c("#4a3a44")))


def vela(M, vx, vy, dentro, prendida=True):
    """Un vasito ámbar con su llama y su charco de luz sobre el mármol (o apagada, con un hilito de humo)."""
    elipse(M, vx + .5, vy + 6, 9, 2.6, alfa(c("#6a4a58"), 110))
    if not prendida:
        rect(M, vx - 6, vy - 7, vx + 6, vy + 5, c("#4a2a24"))             # el vasito, sin fuego adentro
        rect(M, vx - 5, vy - 7, vx + 5, vy + 4, c("#8a5230"))
        rect(M, vx - 4, vy - 6, vx + 4, vy + 3, c("#a8683a"))
        rect(M, vx - 3, vy - 1, vx + 3, vy + 3, c("#d8c8a8"))             # la cera
        rect(M, vx - 3, vy - 1, vx + 3, vy - 1, c("#f0e4c8"))
        rect(M, vx - 5, vy - 8, vx + 5, vy - 8, c("#c8a070"))
        rect(M, vx - 4, vy + 5, vx + 4, vy + 5, c("#6a3a24"))
        rect(M, vx - 4, vy - 5, vx - 4, vy + 1, c("#c89860"))
        px(M, vx, vy, [(0, -2), (0, -3)], c("#2a1c1c"))                   # la mecha
        P(M, vx, vy - 4, c("#d8502a"))                                    # todavía con una brasita
        humo = [(0, -6), (1, -7), (1, -8), (0, -9), (-1, -10), (-1, -11), (0, -12), (1, -13), (2, -14), (2, -15),
                (1, -16), (0, -17), (0, -18), (1, -19)]
        for i, (dx, dy) in enumerate(humo):
            P(M, vx + dx, vy + dy, alfa(c("#e8e4f0"), 200 - i * 11))
            if i % 3 == 1:
                P(M, vx + dx + 1, vy + dy, alfa(c("#e8e4f0"), 90 - i * 4))
        return
    for r, al in ((30, 26), (20, 34), (11, 46)):
        m = dentro & (((XX - vx) / r) ** 2 + ((YY - vy - 2) / (r * 0.34)) ** 2 <= 1)
        M.paste(mezcla(M, m, (255, 226, 150), al / 255.0 * 1.6))
    elipse(M, vx + .5, vy + 6, 9, 2.6, alfa(c("#6a4a58"), 60))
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


def mesa(prendidas=True, con_vaso=True):
    cx, cy, rx, ry = MESA_E
    dentro = ((XX + .5 - cx) / rx) ** 2 + ((YY + .5 - cy) / ry) ** 2 <= 1
    n1 = ruido(W, H * 3, 34, 11)[::3]
    n2 = ruido(W, H * 3, 10, 12)[::3]
    pozo = 1 - np.minimum(np.hypot((XX - VELA[0]) / 230.0, (YY - VELA[1]) / 60.0),
                          np.hypot((XX - VELA_2[0]) / 230.0, (YY - VELA_2[1]) / 60.0))
    v = (0.60 if prendidas else 0.50) + (0.26 if prendidas else 0.08) * np.clip(pozo, -1.2, 1) \
        + (n1 - 0.5) * 0.24 + (n2 - 0.5) * 0.12
    a = degradado(np.clip(v, 0, 1), MARMOL)
    a[~dentro] = 0
    M = Image.fromarray(a, "RGBA")
    M = mezcla(M, dentro & (n2 > 0.66), (150, 138, 150), 0.16)            # nubes grises del mármol
    R = np.random.RandomState(8)
    for k in range(20):                                                   # las vetas
        x, y = R.uniform(-20, W), R.uniform(190, H)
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
    # la sombra de Oco sobre el borde del mármol y las de los platos (violáceas)
    edge = np.vectorize(borde_mesa)(XX[0])[None, :]
    prof = YY - edge
    M = mezcla(M, dentro & (XX >= 186) & (XX <= 294) & (prof < 8), (104, 70, 104), 0.2)
    M = mezcla(M, dentro & (XX >= 190) & (XX <= 290) & (prof < 4), (104, 70, 104), 0.2)
    m = dentro & (((XX - PLATO_OCO[0]) / 31.0) ** 2 + ((YY - PLATO_OCO[1] - 4) / 10.5) ** 2 <= 1)
    M = mezcla(M, m, (104, 70, 110), 0.3)
    m = dentro & (((XX - PLATO_RENA[0]) / 88.0) ** 2 + ((YY - PLATO_RENA[1] - 10) / 31.0) ** 2 <= 1)
    M = mezcla(M, m, (104, 70, 110), 0.3)
    # el canto de la mesa: un filo de luz y el contorno
    a = np.array(M)
    filo = dentro & ~correr(dentro, 0, 1)
    a[filo] = MARMOL[5]
    a[correr(filo, 0, 1) & dentro] = MARMOL[4]
    a[correr(filo, 0, -1) & ~dentro] = c("#4a2f2a")
    M = Image.fromarray(a, "RGBA")
    vela(M, VELA[0], VELA[1], dentro, prendidas)
    vela(M, VELA_2[0], VELA_2[1], dentro, prendidas)
    # del lado de Oco: su vaso y sus cubiertos, chicos
    if con_vaso:
        elipse(M, VASO_OCO[0] + 3, VASO_OCO[1] + 1.5, 6, 2, alfa(c("#5a4a70"), 90))
        vaso(M, *VASO_OCO)
    cubierto(M, 204, 195, 211, "tenedor", 1)
    cubierto(M, 276, 195, 211, "cuchillo", -1)
    # en el medio: la panera y la aceitera
    panera(M, *PANERA)
    aceitera(M, 416, 238)
    # del lado de Rena, en primer plano: su vaso y sus cubiertos, grandes
    elipse(M, 398, 263, 13, 4, alfa(c("#5a4a70"), 90))
    vaso(M, 390, 261, 7, 30)
    cubierto_cerca(M, "tenedor", (140, 226), (128, 274))
    cubierto_cerca(M, "cuchillo", (341, 226), (353, 274))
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


def noqui_grande(L, x, y, v=0):
    """Un ñoqui de primer plano (14x10), con las rayitas del tenedor."""
    elipse(L, x + 7, y + 5.6, 7, 4.8, c("#a8782c"))
    elipse(L, x + 7, y + 5, 7, 4.6, PASTA[1])
    elipse(L, x + 6.5, y + 4.4, 6, 3.8, PASTA[2])
    elipse(L, x + 5.5, y + 3.2, 3.4, 1.7, PASTA[3])
    for i in range(3):
        x0 = x + 4 + i * 3
        if v % 2:
            px(L, 0, 0, [(x0, y + 3), (x0 + 1, y + 5), (x0 + 1, y + 7)], PASTA[1])
        else:
            px(L, 0, 0, [(x0 + 1, y + 3), (x0, y + 5), (x0, y + 7)], PASTA[1])


def albahaca_grande(L, x, y, v=0):
    g = [".cmm...", "cmlmmc.", ".cmmlmc", "..ccmc."] if v == 0 else ["..cmmc.", ".cmlmmc", "cmmlmc.", ".ccc..."]
    for j, f in enumerate(g):
        for i, ch in enumerate(f):
            if ch != ".":
                P(L, x + i, y + j, {"c": ALBA[0], "m": ALBA[1], "l": ALBA[2]}[ch])


def plato_noquis_cerca(estado):
    """El plato de Rena, en primer plano (170x70): 0 lleno, 1 a la mitad, 2 vacío con restos."""
    w, h = 170, 70
    cx, cy = 85, 40
    L = capa(w, h)
    elipse(L, cx, cy + 1.5, 84, 28.5, LOZA[0])
    elipse(L, cx, cy, 84, 27.6, LOZA[2])
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.array(L)
    fuera = ((xx + .5 - cx) / 84.0) ** 2 + ((yy + .5 - cy) / 27.6) ** 2 <= 1
    pozo = ((xx + .5 - cx) / 64.0) ** 2 + ((yy + .5 - cy - 1) / 19.5) ** 2 <= 1
    ala = fuera & ~pozo
    a[ala & (yy > cy + 6)] = LOZA[3]                                      # el ala, encendida por la vela del lado de abajo
    a[ala & (yy < cy - 15)] = LOZA[1]
    a[ala & (yy < cy - 22)] = LOZA[0]
    a[pozo] = LOZA[2]
    for k in (1, 2, 3):                                                   # la sombra del escalón del pozo
        a[pozo & ~correr(pozo, 0, k) & ((k < 3) | ((xx > 45) & (xx < 125)))] = LOZA[1]
    a[pozo & ~correr(pozo, 0, -1)] = LOZA[3]
    a[ala & ~correr(ala, 0, 1) & (yy < cy)] = LOZA[3]                     # el filo del borde de atrás
    L = Image.fromarray(a, "RGBA")
    R = np.random.RandomState(20 + estado)

    def charco(x, y, rx, ry):
        elipse(L, x, y + 1, rx, ry, SALSA[0])
        elipse(L, x, y, rx, ry, SALSA[1])
        elipse(L, x - 2, y - 1, rx - 4, ry - 2.4, SALSA[2])
        for _ in range(int(rx * 1.2)):
            px_, py_ = x + R.uniform(-rx, rx) * .75, y + R.uniform(-ry, ry) * .65
            col = SALSA[3] if R.rand() < .55 else SALSA[1]
            P(L, px_, py_, col)
            P(L, px_ + 1, py_, col)

    def manchas(n):
        for k in range(n):                                               # lo que dejó el tenedor
            x, y = cx + R.uniform(-44, 44), cy + 1 + R.uniform(-10, 11)
            ang = R.uniform(-0.5, 0.5)
            for i in range(R.randint(10, 30)):
                x += math.cos(ang) * 1.1
                y += math.sin(ang) * 0.45
                ang += R.normal(0, 0.12)
                if ((x - cx) / 60.0) ** 2 + ((y - cy - 1) / 17.0) ** 2 < 1:
                    P(L, x, y, SALSA[2] if (i + k) % 4 else SALSA[1])
                    P(L, x, y + 1, SALSA[3] if k % 2 else SALSA[2])
                    if k % 3 == 0:
                        P(L, x, y + 2, SALSA[1])

    def salsita(x, y):
        px(L, x, y, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2)], SALSA[2])
        px(L, x, y, [(1, 0), (0, 1)], SALSA[3])
        px(L, x, y, [(3, 1), (2, 2)], SALSA[1])

    if estado == 0:
        charco(cx, cy + 2, 55, 15)
        filas_ = [(cy - 8, range(42, 122, 13)), (cy - 15, range(48, 116, 13)), (cy - 22, range(55, 108, 13)),
                  (cy - 29, (64, 77, 90)), (cy - 35, (71, 84)), (cy - 1, range(36, 128, 13)), (cy + 6, range(43, 120, 13))]
        k = 0
        for (y, xs) in filas_:
            for x in xs:
                noqui_grande(L, x - 7 + (k * 5) % 3, y + (k * 3) % 2, k)
                k += 1
        for (x, y) in ((60, cy - 17), (88, cy - 26), (104, cy - 12), (74, cy - 5), (50, cy + 2), (112, cy + 3),
                       (92, cy - 37), (66, cy - 30), (84, cy + 8), (120, cy - 4)):
            salsita(x, y)
        albahaca_grande(L, 78, cy - 34, 0)
        albahaca_grande(L, 98, cy - 20, 1)
        albahaca_grande(L, 56, cy - 8, 1)
        for _ in range(26):                                               # el queso rallado
            x, y = cx + R.uniform(-34, 34), cy - 12 + R.uniform(-22, 16)
            if L.getpixel((int(x), int(y)))[3]:
                P(L, x, y, DIENTE)
                if R.rand() < .4:
                    P(L, x + 1, y, DIENTE)
    elif estado == 1:
        charco(cx - 2, cy + 2, 52, 14)
        manchas(7)
        k = 0
        for (y, xs) in ((cy - 10, (44, 57, 70)), (cy - 17, (51, 64)), (cy - 3, (38, 51, 64, 78)), (cy + 5, (46, 60))):
            for x in xs:
                noqui_grande(L, x - 7 + (k * 5) % 3, y + (k * 3) % 2, k)
                k += 1
        noqui_grande(L, 100, cy + 1, 1)                                   # uno que quedó suelto
        for (x, y) in ((52, cy - 12), (66, cy - 6), (44, cy + 1), (104, cy + 3)):
            salsita(x, y)
        albahaca_grande(L, 58, cy - 20, 0)
        for _ in range(10):
            x, y = 56 + R.uniform(-18, 18), cy - 6 + R.uniform(-10, 10)
            P(L, x, y, DIENTE)
    else:
        manchas(11)
        albahaca_grande(L, 60, cy + 6, 1)
        px(L, 0, 0, [(108, cy + 2), (109, cy + 2), (110, cy + 3), (96, cy - 6), (97, cy - 6)], PASTA[2])
        px(L, 0, 0, [(74, cy + 9), (120, cy - 3), (50, cy - 2)], DIENTE)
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


# ============================================================================= LOS LÍOS
# "Que nada arruine el momento": lo que hay que atajar durante la cena. Todo va en cena/lios/.
LIOS = SALIDA / "lios"
MOZO = tn("#1c161e", "#2e2630", "#463c48", "#625664")
CROMO = tn("#5c5e6c", "#8e92a0", "#c2c6d0", "#f2f4f6")
MANO = tn("#bf7f74", "#e3a88e", "#f6d0b0", "#ffe6c8")
GAMUZA = tn("#5a2030", "#7c2e3a", "#9a4046", "#b85a54")
TELA = tn("#b8a8b4", "#dcd0c8", "#f4ece0", "#fffaf0")
QUESO = tn("#a8843c", "#d8b866", "#f0d890", "#fbeebc", "#fffbe8")
TINTA_L = c("#4a2f2a")
ESQ_BRAZO = (201, 104)           # dónde va la esquina de brazo_rallador.png
MANCHA = (217, 136)              # esquina de mancha_tuco.png sobre la camisa


def brazo_rallador():
    """El brazo del mozo, que entra por la derecha con el rallador sobre el plato de Oco (290x56)."""
    L = capa(290, 56)
    # la manga negra
    poli(L, [(289, 3), (289, 25), (112, 40), (110, 22)], MOZO[1])
    poli(L, [(289, 3), (289, 8), (112, 26), (110, 22)], MOZO[2])
    trazo(L, [(289, 5), (112, 23)], MOZO[3])
    poli(L, [(289, 20), (289, 25), (112, 40), (112, 36)], MOZO[0])
    for (x, y) in ((150, 26), (190, 20), (236, 14)):                      # arrugas del codo
        trazo(L, [(x, y), (x + 6, y + 12)], MOZO[0])
    # el puño blanco de la camisa
    poli(L, [(112, 21), (113, 41), (102, 42), (101, 22)], TELA[3])
    poli(L, [(113, 34), (113, 41), (102, 42), (102, 36)], TELA[1])
    trazo(L, [(107, 23), (108, 41)], TELA[1])
    P(L, 105, 37, TELA[0])
    # el rallador: una chapa larga con agujeritos y el mango que se pierde en el puño
    poli(L, [(84, 25), (86, 40), (9, 53), (5, 41)], CROMO[1])
    poli(L, [(84, 25), (84, 28), (6, 44), (5, 41)], CROMO[3])
    poli(L, [(86, 37), (86, 40), (9, 53), (8, 50)], CROMO[0])
    poli(L, [(80, 28), (81, 37), (14, 49), (11, 42)], CROMO[2])
    for i in range(11):
        for j in range(2):
            x = 16 + i * 6 + j * 3
            y = 45 - i * 1.02 + j * 4 - (1 if j else 0)
            P(L, x, y, CROMO[0])
            P(L, x + 1, y, CROMO[0])
            P(L, x, y + 1, CROMO[3])
    # la mano que lo agarra
    elipse(L, 93, 32.5, 10, 9.5, MANO[1])
    elipse(L, 92, 31, 8.5, 7.5, MANO[2])
    for x in (86, 90, 94, 98):                                            # los dedos cerrados sobre el mango
        trazo(L, [(x, 27), (x + 1, 39)], MANO[0])
    trazo(L, [(84, 26), (99, 24)], MANO[3])
    poli(L, [(84, 23), (96, 21), (100, 24), (88, 27)], MANO[2])           # el pulgar por arriba
    trazo(L, [(86, 26), (98, 24)], MANO[0])
    px(L, 0, 0, [(85, 23), (86, 23)], MANO[3])
    return contornear(L, TINTA_L)


def queso(n):
    """La montaña de queso rallado, de chiquita (0) a absurda (3). Ancla: el centro de la base."""
    w, h = ((24, 9), (38, 20), (52, 36), (72, 66))[n]
    L = capa(w + 4, h + 3)
    R = np.random.RandomState(30 + n)
    cx = (w + 4) / 2.0
    yy, xx = np.mgrid[0:h + 3, 0:w + 4]
    t = np.clip((yy - 1) / float(h), 0, 1)
    medio = (w / 2.0) * (0.10 + 0.90 * t ** (0.62 if n < 3 else 0.80))    # el perfil del montón
    inclin = (2.5 * (1 - t) * math.sin(n * 1.7)) if n == 3 else 0          # la última se va de costado
    ondas = 1.2 * np.sin(yy * 0.9 + n) + 0.8 * np.sin(yy * 0.37 + 2 * n)
    m = (np.abs(xx + .5 - cx - inclin - ondas * (0.3 + 0.7 * t)) <= medio) & (yy >= 1) & (yy <= h)
    m &= ~((yy == h) & (np.abs(xx + .5 - cx) > w / 2.0 - 2))               # la base, redondeada
    a = np.zeros((h + 3, w + 4, 4), np.uint8)
    lado = (xx + .5 - cx - inclin) / np.maximum(medio, 1)
    hh = ((xx // 2 * 73856093) ^ (yy * 19349663) ^ (n * 83492791)) & 1023
    v = 0.62 - 0.30 * lado + (hh / 1023.0 - 0.5) * 0.5 + 0.12 * (1 - t)
    idx = np.clip(np.round(v * 4), 1, 4).astype(int)
    a[m] = np.array(QUESO, np.uint8)[idx[m]]
    L = Image.fromarray(a, "RGBA")
    for _ in range(int(w * h / 14)):                                      # las hebritas
        x, y = R.randint(1, w + 3), R.randint(1, h + 1)
        if m[y, x]:
            col = QUESO[4] if R.rand() < .6 else QUESO[1]
            dx, dy = ((1, 0), (1, 1), (1, -1), (0, 1))[R.randint(0, 4)]
            for k in range(R.randint(2, 4)):
                if 0 <= y + dy * k < h + 3 and 0 <= x + dx * k < w + 4 and m[y + dy * k, x + dx * k]:
                    P(L, x + dx * k, y + dy * k, col)
    L = contornear(L, QUESO[0])
    if n == 3:                                                            # las hebras que se caen por los costados
        for (x, y) in ((3, h - 8), (w + 1, h - 14), (1, h - 2), (w + 2, h - 4), (7, h - 22), (w - 4, h - 30)):
            px(L, x, y, [(0, 0), (1, 0), (1, 1)], QUESO[3])
            P(L, x, y + 1, QUESO[0])
    return L


def gota_tuco():
    L = capa(6, 6)
    g = [".rR...", "rRRr..", "rRLRr.", "rRRRr.", ".rRr..", "......"]
    for j, f in enumerate(g):
        for i, ch in enumerate(f):
            if ch != ".":
                P(L, i, j, {"r": SALSA[1], "R": SALSA[2], "L": SALSA[3]}[ch])
    return L


def mancha_tuco():
    L = capa(14, 12)
    elipse(L, 6.5, 5.5, 5, 4, SALSA[1])
    elipse(L, 6, 5, 3.6, 2.8, SALSA[2])
    elipse(L, 9.5, 7.5, 2.6, 2, SALSA[1])
    px(L, 0, 0, [(5, 4), (6, 4)], SALSA[3])
    px(L, 0, 0, [(1, 2), (12, 3), (11, 10), (2, 9), (13, 6), (7, 11), (7, 0)], SALSA[1])     # salpicaduras
    px(L, 0, 0, [(6, 10), (6, 11)], SALSA[2])                                               # y un chorrito que baja
    return L


def manga_rena(L, x0, x1, y0, largo):
    """La manga de gamuza bordó que baja de la muñeca hacia Rena (se ensancha: viene hacia la cámara)."""
    for j in range(largo):
        ens = j // 14
        y = y0 + j
        fila(L, 0, 0, x0 - ens, x1 + ens, y, GAMUZA[1])
        fila(L, 0, 0, x0 - ens, x0 - ens + 2 + ens // 2, y, GAMUZA[0])
        fila(L, 0, 0, x1 + ens - 3 - ens // 2, x1 + ens, y, GAMUZA[2])
        if ((j * 7) % 11) == 0:
            P(L, x0 - ens + 5 + (j * 3) % 7, y, GAMUZA[2])
        if j > 8 and j % 23 in (0, 1, 2):                                 # un pliegue de la manga cada tanto
            fila(L, 0, 0, x0 - ens + 3 + (j % 23) * 2, x0 - ens + 8 + (j % 23) * 2, y, GAMUZA[0])
    fila(L, 0, 0, x0, x1, y0, GAMUZA[3])                                  # el borde del puño
    fila(L, 0, 0, x0, x1, y0 + 1, GAMUZA[2])
    fila(L, 0, 0, x0, x1, y0 + 4, GAMUZA[0])


def anillo(L, x0, x1, y):
    fila(L, 0, 0, x0, x1, y, ORO_L[1])
    P(L, x0, y, ORO_L[2])
    P(L, x1, y, ORO_L[0])


ORO_L = tn("#a8742c", "#f2c14e", "#fff1c1")


def servilleta(largo=0):
    """La mano de Rena con la servilleta de tela (40x34; con `largo`, el brazo baja hasta donde haga falta)."""
    L = capa(40 + (largo // 14) * 2, 34 + largo)
    ox = (largo // 14)
    T = capa(*L.size)
    # la servilleta, hecha un bollo
    poli(T, [(ox + 3, 11), (ox + 7, 4), (ox + 15, 1), (ox + 23, 4), (ox + 30, 1), (ox + 36, 6), (ox + 37, 14),
             (ox + 33, 20), (ox + 26, 22), (ox + 11, 22), (ox + 4, 18)], TELA[3])
    poli(T, [(ox + 4, 18), (ox + 11, 22), (ox + 26, 22), (ox + 33, 20), (ox + 37, 14), (ox + 30, 17), (ox + 12, 18)],
         TELA[2])
    for ln in ([(7, 5), (12, 9), (11, 15)], [(23, 4), (21, 9)], [(30, 2), (31, 8), (35, 12)], [(15, 2), (17, 7)]):
        trazo(T, [(ox + x, y) for x, y in ln], TELA[1])
    px(T, ox, 0, [(5, 16), (6, 17), (34, 17)], TELA[0])
    L.alpha_composite(contornear(T, c("#7a6a70")))
    Hd = capa(*L.size)
    manga_rena(Hd, ox + 11, ox + 29, 29, 5 + largo)
    rect(Hd, ox + 14, 26, ox + 26, 29, MANO[2])                           # la muñeca
    rect(Hd, ox + 14, 26, ox + 15, 29, MANO[1])
    elipse(Hd, ox + 20.5, 21.5, 9.5, 6.5, MANO[2])                        # el dorso
    elipse(Hd, ox + 22, 22, 6, 4, MANO[3])
    for i, (x, y0) in enumerate(((11, 11), (16, 8), (21, 8), (26, 10))):  # los cuatro dedos sobre la tela
        rect(Hd, ox + x, y0 + 1, ox + x + 3, 20, MANO[2])
        rect(Hd, ox + x + 1, y0, ox + x + 2, y0, MANO[2])
        rect(Hd, ox + x, y0 + 1, ox + x, 20, MANO[1])
        rect(Hd, ox + x + 1, y0, ox + x + 2, y0 + 1, c("#f8c4bc"))        # la uña
        px(Hd, ox, 0, [(x + 1, y0 + 6), (x + 2, y0 + 6)], MANO[1])        # el nudillo
        P(Hd, ox + x + 3, y0 + 3, MANO[3])
    poli(Hd, [(ox + 8, 17), (ox + 11, 16), (ox + 13, 23), (ox + 10, 25)], MANO[2])     # el pulgar
    P(Hd, ox + 9, 18, c("#f8c4bc"))
    for x in (15, 20, 25):                                                # la separación de los dedos
        rect(Hd, ox + x, 12, ox + x, 19, MANO[0])
    anillo(Hd, ox + 16, ox + 19, 16)
    anillo(Hd, ox + 26, ox + 29, 17)
    rect(Hd, ox + 26, 18, ox + 29, 18, ORO_L[1])                          # el anillo ancho, el de las iniciales
    L.alpha_composite(contornear(Hd, TINTA_L))
    return L


def mano_vela(largo=0):
    """La mano de Rena levantada como pantalla, tapándole el viento a la vela (30x26). El pulgar (y la vela)
    quedan a la derecha: el viento viene de la izquierda."""
    L = capa(30 + (largo // 14) * 2, 26 + largo)
    ox = (largo // 14)
    Hd = capa(*L.size)
    manga_rena(Hd, ox + 6, ox + 20, 21, 5 + largo)
    rect(Hd, ox + 8, 18, ox + 17, 21, MANO[2])                            # la muñeca
    poli(Hd, [(ox + 5, 20), (ox + 4, 8), (ox + 5, 3), (ox + 8, 0), (ox + 18, 0), (ox + 21, 2), (ox + 22, 6),
              (ox + 20, 10), (ox + 19, 20)], MANO[2])                     # la palma y los dedos juntos
    rect(Hd, ox + 4, 4, ox + 5, 20, MANO[1])
    poli(Hd, [(ox + 10, 12), (ox + 17, 12), (ox + 17, 18), (ox + 10, 18)], MANO[3])
    for x in (9, 13, 17):                                                 # la separación de los dedos
        rect(Hd, ox + x, 1, ox + x, 11, MANO[0])
    for x in (6, 10, 14, 18):                                             # las uñas
        rect(Hd, ox + x, 1, ox + x + 1, 2, c("#f8c4bc"))
    for x in (5, 10, 14, 18):                                             # nudillos
        px(Hd, ox, 0, [(x + 1, 7), (x + 2, 7)], MANO[1])
    poli(Hd, [(ox + 19, 12), (ox + 24, 7), (ox + 27, 8), (ox + 27, 12), (ox + 21, 19), (ox + 19, 19)], MANO[2])   # el pulgar
    rect(Hd, ox + 25, 8, ox + 26, 9, c("#f8c4bc"))
    trazo(Hd, [(ox + 20, 13), (ox + 24, 9)], MANO[3])
    anillo(Hd, ox + 10, ox + 12, 9)
    anillo(Hd, ox + 18, ox + 20, 8)
    rect(Hd, ox + 18, 9, ox + 20, 9, ORO_L[1])
    L.alpha_composite(contornear(Hd, TINTA_L))
    return L


ESQ_GLU = (156, 62)              # esquina de vaso_glu.png


def banda(p, q, w0, w1):
    """Cuadrilátero de p a q, de ancho w0 en p y w1 en q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    return [(p[0] + nx * w0 / 2, p[1] + ny * w0 / 2), (q[0] + nx * w1 / 2, q[1] + ny * w1 / 2),
            (q[0] - nx * w1 / 2, q[1] - ny * w1 / 2), (p[0] - nx * w0 / 2, p[1] - ny * w0 / 2)]


def vaso_glu():
    """Oco tomando agua para el hipo: su brazo derecho (a la izquierda de la pantalla) sale del hombro de la
    camisa, el codo doblado hacia afuera y abajo, y la mano lleva el vaso inclinado a la boca (94x106).
    Se dibuja en coordenadas de pantalla y se recorta con la esquina en ESQ_GLU."""
    cam = tn("#d6c2a4", "#f6ecd8", "#fffaf0")
    hombro, codo, muneca, mano = (199, 115), (171, 156), (218, 103), (229, 88)
    borde_v, base_v = (239, 90), (221, 72)                                # el vaso: el borde en la boca, el fondo arriba
    out = capa()
    # el brazo, del hombro al codo
    A = capa()
    sombra = c("#c4ae94")
    poli(A, banda(hombro, codo, 20, 17), cam[0])                          # queda detrás del antebrazo, a la sombra
    elipse(A, hombro[0], hombro[1], 10, 9, cam[0])
    elipse(A, codo[0] + .5, codo[1] + .5, 8.5, 8.5, cam[0])
    poli(A, banda((hombro[0] + 5, hombro[1] + 4), (codo[0] + 6, codo[1] + 2), 5, 5), sombra)
    poli(A, banda((hombro[0] - 6, hombro[1] - 2), (codo[0] - 5, codo[1] - 5), 5, 4), cam[1])     # el lomo del brazo, con luz
    for t in (0.35, 0.6):                                                  # arrugas de la manga
        x, y = hombro[0] + (codo[0] - hombro[0]) * t, hombro[1] + (codo[1] - hombro[1]) * t
        trazo(A, [(x - 5, y - 1), (x + 4, y + 5)], sombra)
    out.alpha_composite(contornear(A, TINTA_L))
    # el antebrazo, del codo a la muñeca (viene hacia la boca)
    B = capa()
    poli(B, banda(codo, muneca, 16, 12), cam[1])
    elipse(B, codo[0] + .5, codo[1] + .5, 8, 8, cam[1])
    poli(B, banda((codo[0] + 4, codo[1] + 5), (muneca[0] + 3, muneca[1] + 4), 4, 3), cam[0])
    trazo(B, [(codo[0] - 3, codo[1] - 6), (muneca[0] - 4, muneca[1] - 3)], cam[2])
    for (dx, dy) in ((4, -3), (8, -1)):                                    # los pliegues del codo
        trazo(B, [(codo[0] + dx, codo[1] + dy - 6), (codo[0] + dx + 4, codo[1] + dy + 2)], cam[0])
    t = 0.55
    x, y = codo[0] + (muneca[0] - codo[0]) * t, codo[1] + (muneca[1] - codo[1]) * t
    trazo(B, [(x - 4, y - 4), (x + 3, y + 4)], cam[0])
    out.alpha_composite(contornear(B, TINTA_L))
    P_ = capa()                                                           # el puño de la camisa
    poli(P_, banda((muneca[0] - 3, muneca[1] + 3), (muneca[0] + 3, muneca[1] - 4), 14, 13), cam[2])
    trazo(P_, [(muneca[0] + 4, muneca[1] + 5), (muneca[0] + 9, muneca[1] - 1)], cam[0])
    out.alpha_composite(contornear(P_, TINTA_L))
    # el vaso inclinado: el agua se va para la boca
    V = capa()
    q = banda(base_v, borde_v, 10, 12)
    poli(V, q, alfa(c("#dcecf0"), 200))
    medio = ((base_v[0] + borde_v[0]) / 2.0, (base_v[1] + borde_v[1]) / 2.0)
    poli(V, [q[1], q[2], (medio[0] - 3, medio[1] + 5), (medio[0] + 5, medio[1] - 1)], alfa(c("#8fb4c8"), 235))
    trazo(V, [q[0], q[1]], c("#ffffff"))
    trazo(V, [(base_v[0] + 3, base_v[1] - 1), (medio[0] + 4, medio[1] - 3)], c("#ffffff"))
    out.alpha_composite(contornear(V, c("#5a7a94")))
    # la mano, con los dedos alrededor del vaso
    Hd = capa()
    poli(Hd, banda((muneca[0] + 3, muneca[1] - 3), mano, 11, 12), MANO[2])
    elipse(Hd, mano[0] + .5, mano[1] - 1.5, 7, 6.5, MANO[2])
    elipse(Hd, mano[0] - 1, mano[1] - 3, 4, 3, MANO[3])
    for k in range(4):                                                    # los cuatro dedos, cruzados sobre el vidrio
        x, y = mano[0] - 6 + k * 3, mano[1] + 2 - k * 3
        trazo(Hd, [(x, y), (x + 7, y + 4)], MANO[0])
    trazo(Hd, [(mano[0] - 6, mano[1] + 4), (mano[0] - 2, mano[1] + 7)], MANO[1])
    out.alpha_composite(contornear(Hd, TINTA_L))
    return out.crop((ESQ_GLU[0], ESQ_GLU[1], ESQ_GLU[0] + 94, ESQ_GLU[1] + 106))


def viento():
    """Tres cuadros de 120x28: unas rayas de viento blancas, suaves, con su rulo."""
    fw, fh = 120, 28
    L = capa(fw * 3, fh)
    for f in range(3):
        ox = f * fw
        for k, (y0, largo, x0) in enumerate(((6, 86, 4), (15, 64, 34), (22, 50, 10))):
            x0 = x0 + f * 9 * (1 if k != 1 else -1)
            pts = [(x0 + i, y0 + 2.2 * math.sin(i / 13.0 + f * 1.3 + k)) for i in range(0, largo)]
            for i, (x, y) in enumerate(pts):
                t = i / float(largo)
                al = int(215 * math.sin(math.pi * t) ** 0.6)
                if 0 <= x < fw:
                    P(L, ox + x, y, (255, 255, 255, al))
                    if k == 0 and 0.3 < t < 0.8:
                        P(L, ox + x, y + 1, (232, 236, 255, al // 3))
            ex, ey = pts[-1]                                              # el rulito del final
            for j in range(14):
                ang = -math.pi / 2 + j * 0.42
                r = 3.4 - j * 0.16
                x, y = ex + 1 + math.cos(ang) * r, ey - 3.4 + math.sin(ang) * r + 3.4 - r
                if 0 <= x < fw and 0 <= y < fh:
                    P(L, ox + x, y, (255, 255, 255, max(40, 200 - j * 13)))
    return L


def paloma():
    """La paloma de plaza: 4 cuadros de 28x24 mirando a la derecha: camina (2) y picotea (2)."""
    fw, fh = 28, 24
    gris = tn("#4a4a5c", "#70728a", "#9496a8", "#b8bac8")
    hoja_ = capa(fw * 4, fh)
    poses = [  # cabeza (x, y), cuerpo dy, patas (x de atrás, largo), (x de adelante, largo), cola dy
        ((21, 6), 0, (10, 4), (14, 4), 0),
        ((22, 7), 0, (12, 3), (15, 4), 0),
        ((23, 11), 1, (10, 4), (14, 4), -1),
        ((23, 17), 1, (10, 4), (14, 4), -2),
    ]
    for f, ((hx, hy), dy, (pa, la), (pb, lb), dc) in enumerate(poses):
        T = capa(fw, fh)
        by = 13 + dy
        for (x, largo) in ((pa, la), (pb, lb)):                           # las patas rosadas
            rect(T, x, 19 - largo + 4 - (4 - largo), x, 21 - (4 - largo), c("#d8606a"))
            px(T, x, 21 - (4 - largo), [(1, 0), (2, 0), (-1, 0)], c("#d8606a"))
        poli(T, [(5, by - 2 + dc), (0, by + dc), (0, by + 3 + dc), (6, by + 2)], gris[0])       # la cola
        px(T, 0, 0, [(1, by + 1 + dc), (2, by + 1 + dc)], gris[1])
        elipse(T, 11.5, by + .5, 8, 5.2, gris[2])                         # el cuerpo
        elipse(T, 14, by + 2, 5, 3.4, gris[3])                            # la panza, más clara
        elipse(T, 9.5, by, 6, 3.6, gris[1])                               # el ala
        trazo(T, [(7, by - 2), (10, by + 3)], gris[0])                    # las dos franjas oscuras
        trazo(T, [(11, by - 2), (13, by + 3)], gris[0])
        trazo(T, [(5, by - 3), (12, by - 4)], gris[3])
        # el cuello tornasolado: verde y violeta
        nx, ny = 17, by - 3
        n_ = max(abs(hx - nx), abs(hy - ny), 1)
        for i in range(n_ + 1):
            x, y = nx + (hx - nx) * i / n_, ny + (hy - ny) * i / n_
            elipse(T, x + .5, y + .5, 2.6, 2.6, (c("#3f8a6a"), c("#7a5aa8"), c("#4aa07a"))[i % 3])
        px(T, 0, 0, [(nx, ny + 1), (nx + 1, ny), (nx + 2, ny + 2)], c("#a888d0"))
        elipse(T, hx + .5, hy + .5, 2.6, 2.4, gris[1])                    # la cabeza
        P(T, hx + 1, hy, c("#f08a2a"))                                    # el ojo naranja
        if f < 3:
            px(T, hx, hy, [(3, 1), (4, 1)], c("#3a3440"))                 # el pico
            P(T, hx + 3, hy, c("#f4f0f0"))
        else:                                                             # picoteando: el pico para abajo
            px(T, hx, hy, [(2, 3), (3, 4)], c("#3a3440"))
            P(T, hx + 2, hy + 2, c("#f4f0f0"))
        hoja_.alpha_composite(contornear(T, c("#33283a")), (f * fw, 0))
    return hoja_


GAVIOTA_G = [
    ["..........oo..", ".........owwo.", ".........owkwyy", "....ooooowwo..", "..oogggggwwo..", ".okggggggwwo..",
     "..ookgggwwo...", "....oooooo....", "......r.r.....", ".....rr.rr...."],
    ["...oo.........", "..oggo....oo..", "..ogggo..owwo.", "...ogggoowkwyy", "...oggggwwwo..", "..okgggwwwwo..",
     "...oowwwwwo...", ".....ooooo....", "......r.r.....", ".....rr.rr...."],
    [".oo.......oo..", "okgo.....ogko.", ".oggo...oggo..", "..oggooooggo..", "...ogwwwwkwyy.", "....owwwwwo...",
     ".....ooooo....", "..............", "..............", ".............."],
]
GAVIOTA_PAL = {"o": c("#4a2f2a"), "w": c("#fff8e8"), "g": c("#a8b0c4"), "k": c("#2e1f1f"), "y": c("#f2a93b"),
               "r": c("#e8902a")}


def gaviota():
    """La gaviota del dique, a escala de los sprites de 24x48: 3 cuadros de 14x10 mirando a la derecha
    (parada, con las alas medio abiertas, volando)."""
    L = capa(14 * 3, 10)
    for f, g in enumerate(GAVIOTA_G):
        for j, fl in enumerate(g):
            for i, ch in enumerate(fl[:14]):
                if ch != ".":
                    L.putpixel((f * 14 + i, j), GAVIOTA_PAL[ch])
    return L


def lios(piezas):
    """Genera cena/lios/*.png, la gaviota del dique, lios.json y la preview con todo puesto."""
    LIOS.mkdir(parents=True, exist_ok=True)
    apagada = mesa(prendidas=False)
    sin_vaso = mesa(con_vaso=False)
    parche = sin_vaso.crop((VASO_OCO[0] - 12, VASO_OCO[1] - 18, VASO_OCO[0] + 14, VASO_OCO[1] + 6))
    L = {
        "brazo_rallador": brazo_rallador(), "gota_tuco": gota_tuco(), "mancha_tuco": mancha_tuco(),
        "servilleta": servilleta(), "servilleta_larga": servilleta(112), "mano_vela": mano_vela(),
        "mano_vela_larga": mano_vela(56), "vaso_glu": vaso_glu(), "parche_sin_vaso": parche,
        "mesa_velas_apagadas": apagada, "viento": viento(), "paloma": paloma(),
    }
    for n in range(4):
        L["queso_%d" % n] = queso(n)
    for nombre, im in L.items():
        im.save(LIOS / (nombre + ".png"))
    gav = gaviota()
    gav.save(SALIDA.parent / "gaviota.png")
    base_q = [(240, 198), (240, 202), (240, 207), (240, 214)]              # dónde apoya cada montaña (centro de la base)
    mano_v = [[v[0] - 30, v[1] - 24] for v in (VELA, VELA_2)]
    serv = [MANCHA[0] + 7 - 20, MANCHA[1] + 6 - 11]
    datos = {
        "brazo_rallador": {"esquina": list(ESQ_BRAZO), "punta_rallador": [ESQ_BRAZO[0] + 6, ESQ_BRAZO[1] + 47],
                           "cae_el_queso": [ESQ_BRAZO[0] + 40, ESQ_BRAZO[1] + 49],
                           "nota": "entra por la derecha: para animarlo, moverlo en x desde fuera de la pantalla."},
        "queso": [{"archivo": "queso_%d.png" % n, "ancla": [L["queso_%d" % n].width // 2, L["queso_%d" % n].height - 1],
                   "base_en_pantalla": list(base_q[n])} for n in range(4)],
        "mancha_tuco": {"esquina": list(MANCHA), "centro": [MANCHA[0] + 7, MANCHA[1] + 6]},
        "servilleta": {"esquina": serv,
                       "larga": {"archivo": "servilleta_larga.png", "esquina": [serv[0] - 8, serv[1]],
                                 "nota": "la misma mano con el brazo que baja hasta el borde de la pantalla: "
                                         "va por encima de la mesa y los platos."}},
        "mano_vela": {"esquina_por_vela": mano_v,
                      "larga": {"archivo": "mano_vela_larga.png",
                                "esquina_por_vela": [[x - 4, y] for x, y in mano_v]},
                      "nota": "la mano hace pantalla a la izquierda de la llama (el viento viene de la izquierda), pegada "
                              "a la vela y por delante de la mesa; para viento de la derecha, espejarla."},
        "vaso_glu": {"esquina": list(ESQ_GLU), "nota": "el brazo derecho de Oco sale del hombro (199, 115), el codo afuera "
                     "(171, 156) y la mano lleva el vaso inclinado a la boca (240, 88): va entre las capas de Oco "
                     "y mesa.png. Mientras toma, "
                     "tapar el vaso de la mesa con parche_sin_vaso.png."},
        "parche_sin_vaso": {"esquina": [VASO_OCO[0] - 12, VASO_OCO[1] - 18]},
        "vaso_oco": list(VASO_OCO),
        "mesa_velas_apagadas": {"esquina": [0, 0], "mechas": [[VELA[0], VELA[1] - 3], [VELA_2[0], VELA_2[1] - 3]],
                                "llamas": [[VELA[0], VELA[1] - 11], [VELA_2[0], VELA_2[1] - 11]]},
        "viento": {"cuadros": 3, "tam_cuadro": [120, 28]},
        "paloma": {"cuadros": 4, "tam_cuadro": [28, 24], "orden": ["camina_1", "camina_2", "picotea_1", "picotea_2"],
                   "mira": "derecha", "pies": [12, 22],
                   "picotea_en": [PANERA[0] + 31, PANERA[1] + 2],
                   "nota": "posición de los pies para que el pico llegue al borde de la panera (mirando a la izquierda: "
                           "espejar y usar x = %d)." % (PANERA[0] - 31)},
        "panera": {"base": list(PANERA), "caja": [PANERA[0] - 24, PANERA[1] - 32, 48, 34]},
        "gaviota": {"archivo": "../../gaviota.png", "cuadros": 3, "tam_cuadro": [14, 10],
                    "orden": ["parada", "alas_medio", "volando"], "mira": "derecha", "patas": [7, 9]},
        "tamanos": {k: list(v.size) for k, v in L.items()},
    }
    txt = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False))
                              for k, v in datos.items()) + "\n}\n"
    (LIOS / "lios.json").write_text(txt, encoding="utf-8")
    # --- la preview: la escena con todo puesto y, abajo, cada pieza suelta
    esc = piezas["fondo"].copy()
    pegar(esc, figura_oco(("cuerpo_madero", "cabeza", "ojos_sorpresa", "cejas_pregunta", "boca_timida", "gota")), *ESQ_OCO)
    pegar(esc, L["mancha_tuco"], *MANCHA)
    pegar(esc, piezas["mesa"])
    poner_centro(esc, piezas["plato_fideos_0"], PLATO_OCO)
    poner_centro(esc, piezas["plato_noquis_cerca_0"], PLATO_RENA)
    q = L["queso_2"]
    pegar(esc, q, base_q[2][0] - q.width // 2, base_q[2][1] - q.height + 1)
    pegar(esc, L["brazo_rallador"], *ESQ_BRAZO)
    pegar(esc, L["gota_tuco"], 204, 150)
    pegar(esc, L["servilleta_larga"], serv[0] - 8 - 30, serv[1] + 12)
    pegar(esc, L["mano_vela_larga"], mano_v[1][0] - 4, mano_v[1][1])
    pal = L["paloma"].crop((56, 0, 84, 24)).transpose(Image.FLIP_LEFT_RIGHT)
    pegar(esc, pal, PANERA[0] + 31 - (28 - 12), PANERA[1] + 2 - 22)
    pegar(esc, L["viento"].crop((0, 0, 120, 28)), 10, 150)
    pegar(esc, L["viento"].crop((120, 0, 240, 28)), 330, 60)
    hoja_ = Image.new("RGBA", (W, H + 190), c("#3a3048"))
    hoja_.alpha_composite(esc)
    fondo2 = piezas["fondo"].copy()
    pegar(fondo2, figura_oco(), *ESQ_OCO)
    pegar(fondo2, apagada)
    hoja_.alpha_composite(fondo2.crop((120, 150, 360, 270)), (236, H + 66))
    f3 = piezas["fondo"].copy()                                           # el hipo y el tuco, cada cosa en su lugar
    pegar(f3, figura_oco(("cuerpo_madero", "cabeza", "ojos_cerrados", "cejas")), *ESQ_OCO)
    pegar(f3, L["vaso_glu"], *ESQ_GLU)
    pegar(f3, piezas["mesa"])
    pegar(f3, parche, VASO_OCO[0] - 12, VASO_OCO[1] - 18)
    poner_centro(f3, piezas["plato_fideos_1"], PLATO_OCO)
    pegar(f3, L["servilleta_larga"], serv[0] - 8, serv[1])
    pegar(f3, L["mano_vela_larga"], mano_v[0][0] - 4, mano_v[0][1])
    hoja_.alpha_composite(f3.crop((130, 20, 350, 270)).resize((110, 125), Image.NEAREST), (366, H + 2))
    glu = piezas["fondo"].copy()                                          # el momento del hipo, solo
    pegar(glu, figura_oco(("cuerpo_madero", "cabeza", "ojos_cerrados", "cejas")), *ESQ_OCO)
    pegar(glu, L["vaso_glu"], *ESQ_GLU)
    pegar(glu, piezas["mesa"])
    pegar(glu, parche, VASO_OCO[0] - 12, VASO_OCO[1] - 18)
    poner_centro(glu, piezas["plato_fideos_1"], PLATO_OCO)
    poner_centro(glu, piezas["plato_noquis_cerca_1"], PLATO_RENA)
    glu.resize((W * 2, H * 2), Image.NEAREST).save(LIOS / "preview_vaso_glu.png")
    x = 4
    for n in range(4):
        hoja_.alpha_composite(L["queso_%d" % n], (x, H + 72 - L["queso_%d" % n].height))
        x += L["queso_%d" % n].width + 4
    hoja_.alpha_composite(L["servilleta"], (4, H + 78))
    hoja_.alpha_composite(L["mano_vela"], (50, H + 82))
    hoja_.alpha_composite(L["gota_tuco"], (88, H + 80))
    hoja_.alpha_composite(L["mancha_tuco"], (98, H + 80))
    hoja_.alpha_composite(L["paloma"], (4, H + 116))
    hoja_.alpha_composite(L["vaso_glu"].crop((0, 0, 90, 62)), (150, H + 4))
    hoja_.alpha_composite(L["viento"].crop((0, 0, 228, 28)), (4, H + 150))
    hoja_.alpha_composite(gav, (124, H + 84))
    hoja_.alpha_composite(gav.resize((gav.width * 2, gav.height * 2), Image.NEAREST), (120, H + 100))
    hoja_.alpha_composite(L["brazo_rallador"].crop((0, 0, 126, 56)), (236, H + 4))
    hoja_.resize((hoja_.width * 2, hoja_.height * 2), Image.NEAREST).save(LIOS / "preview_lios.png")
    return datos


# ============================================================================= SALIDA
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


def figura_oco(capas=CAPAS_OCO):
    """Oco armado con las capas de la otra cena (figuras_grandes.py). Sólo para las previews."""
    fig = capa(200, 210)
    for k in capas:
        f = FIGURAS / ("mesa_oco_%s.png" % k)
        if f.exists():
            fig.alpha_composite(Image.open(f).convert("RGBA"))
    return fig


def componer(F, piezas, luces, nubes, capas=CAPAS_OCO, platos=0):
    img = F.copy()
    lz = piezas["luz"]
    for i, (x, y) in enumerate(luces):
        pegar(img, piezas["halo"], x - 16, y + 5 - 16)
    for i, (x, y) in enumerate(luces):
        pegar(img, lz.crop((0, 0, 7, 9)) if i % 5 else lz.crop((7, 0, 14, 9)), x - 3, y)
    pegar(img, figura_oco(capas), *ESQ_OCO)
    pegar(img, piezas["mesa"])
    poner_centro(img, piezas["plato_fideos_%d" % platos], PLATO_OCO)
    poner_centro(img, piezas["plato_noquis_cerca_%d" % platos], PLATO_RENA)
    for (clave, frase, pos) in nubes:
        n = nube_con_frase(piezas[clave], frase, c("#f4f2ff") if clave == "nube_oscura" else c("#4a4468"))
        poner_centro(img, n, pos)
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    cables, luces = puntos_de_luz()
    piezas = {
        "fondo": fondo(False), "fondo_luces": fondo(True), "mesa": mesa(),
        "nube_chica": nube(80, 34, NUBE, 1), "nube_grande": nube(110, 44, NUBE, 2),
        "nube_oscura": nube(80, 34, NUBE_O, 1), "nube_puf": nube_puf(),
        "luz": luz(), "brillo": brillo(), "halo": halo(),
    }
    for e in range(3):
        piezas["plato_noquis_%d" % e] = plato_noquis(e)
        piezas["plato_fideos_%d" % e] = plato_fideos(e)
        piezas["plato_noquis_cerca_%d" % e] = plato_noquis_cerca(e)
    for nombre, im in piezas.items():
        im.save(SALIDA / (nombre + ".png"))
    # de dónde salen las nubes: justo arriba del pelo de Oco
    cab = FIGURAS / "mesa_oco_cabeza.png"
    arriba = Image.open(cab).getbbox()[1] if cab.exists() else 33
    cabeza = [ESQ_OCO[0] + 100, ESQ_OCO[1] + arriba - 3]
    datos = {
        "luces": luces,
        "oco_figura": list(ESQ_OCO),
        "plato_oco": list(PLATO_OCO), "plato_rena": list(PLATO_RENA),
        "cabeza_oco": cabeza,
        "velas": [list(VELA), list(VELA_2)],
        "borde_mesa_y": int(round(borde_mesa(240))),
        "tamanos": {k: list(v.size) for k, v in piezas.items()},
        "notas": {
            "luces": "cada punto es el centro de arriba de luz.png (el cablecito): pegar en (x-3, y). "
                     "Están ordenadas para que el árbol se llene parejo; ninguna queda detrás de Oco.",
            "oco_figura": "esquina de las capas arte/escenarios/cena/figuras/mesa_oco_*.png (200x210): "
                          "mesa_oco_cuerpo_madero, cabeza, ojos, cejas, boca (+ mesa_oco_gota, mesa_oco_boca_trompita).",
            "plato_oco": "centro de plato_fideos_N.png (60x26): pegar en (x - 30, y - 13).",
            "plato_rena": "centro de plato_noquis_cerca_N.png (170x70): pegar en (x - 85, y - 35); se corta abajo.",
            "cabeza_oco": "de dónde salen las nubes: justo arriba del pelo.",
            "orden": "fondo, (fondo_luces fundido), halos y luces, capas de Oco, mesa, platos, nubes, chispas.",
            "nube_puf": "4 cuadros de 96x50, la nube chica (80x34) va centrada en el cuadro.",
            "luz": "2 cuadros de 7x9: prendida y titilando.",
        },
    }
    txt = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), json.dumps(v, ensure_ascii=False))
                              for k, v in datos.items()) + "\n}\n"
    (SALIDA / "cena.json").write_text(txt, encoding="utf-8")
    ini = componer(piezas["fondo"], piezas, [],
                   [("nube_chica", "Y SI DICE|QUE NO", (318, 34)), ("nube_grande", "Y SI SE ME CAE|EL RAMO", (150, 40)),
                    ("nube_oscura", "QUE LE DIGO", (352, 92))],
                   ("cuerpo_madero", "cabeza", "ojos_vos", "cejas", "boca_sonrisa"))
    ini.resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / "preview_cena_frente.png")
    fin = componer(piezas["fondo_luces"], piezas, luces, [("nube_chica", "Y SI DICE|QUE NO", (336, 100))],
                   ("cuerpo_madero", "cabeza", "ojos_vos", "cejas", "boca_risa"), platos=1)
    fin.resize((W * 2, H * 2), Image.NEAREST).save(SALIDA / "preview_cena_frente_final.png")
    lios(piezas)
    print("listo:", SALIDA, "-", len(luces), "luces, cabeza_oco", cabeza)


if __name__ == "__main__":
    main()
