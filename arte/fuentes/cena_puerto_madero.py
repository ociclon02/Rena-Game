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


def vela(M, vx, vy, dentro):
    """Un vasito ámbar con su llama y su charco de luz sobre el mármol."""
    for r, al in ((30, 26), (20, 34), (11, 46)):
        m = dentro & (((XX - vx) / r) ** 2 + ((YY - vy - 2) / (r * 0.34)) ** 2 <= 1)
        M.paste(mezcla(M, m, (255, 226, 150), al / 255.0 * 1.6))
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
    pozo = 1 - np.minimum(np.hypot((XX - VELA[0]) / 230.0, (YY - VELA[1]) / 60.0),
                          np.hypot((XX - VELA_2[0]) / 230.0, (YY - VELA_2[1]) / 60.0))
    v = 0.60 + 0.26 * np.clip(pozo, -1.2, 1) + (n1 - 0.5) * 0.24 + (n2 - 0.5) * 0.12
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
    vela(M, VELA[0], VELA[1], dentro)
    vela(M, VELA_2[0], VELA_2[1], dentro)
    # del lado de Oco: su vaso y sus cubiertos, chicos
    elipse(M, 290, 203.5, 6, 2, alfa(c("#5a4a70"), 90))
    vaso(M, 287, 202)
    cubierto(M, 204, 195, 211, "tenedor", 1)
    cubierto(M, 276, 195, 211, "cuchillo", -1)
    # en el medio: la panera y la aceitera
    panera(M, 66, 246)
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
    print("listo:", SALIDA, "-", len(luces), "luces, cabeza_oco", cabeza)


if __name__ == "__main__":
    main()
