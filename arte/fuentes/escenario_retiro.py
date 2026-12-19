#!/usr/bin/env python3
"""Los escenarios del retiro (galería, parque, arboleda y la noche), 480x270.

Regenera todo con:  python3 arte/fuentes/escenario_retiro.py

Respeta las posiciones de scripts/zonas/retiro/*.gd (galeria, parque, arboleda,
noche; sigilo.gd es la base de las tres primeras). El estilo es el del cuarto
(arte/fuentes/escenario_cuarto.py): de ahí salen las herramientas y la paleta.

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
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cuarto import (ANCHO, ALTO, RAIZ, TINTA, OSC, M1, M2, M3, M4, A0, A1, A2, A3,  # noqa: E402
                              C1, C2, C3, R1, R2, R3, V1, V2, V3, NAR, BARRO, BARRO2, VACIO,
                              h, capa, R, P, contornear, mezclar, tenir, pegar, recortar)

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
def pintar_pasto(img, rng, y0=0):
    d = ImageDraw.Draw(img)
    R(d, 0, y0, ANCHO - 1, ALTO - 1, PASTO)
    # manchones claros (pasto donde da más el sol), planos
    for _ in range(16):
        cx, cy = rng.randrange(0, ANCHO), rng.randrange(y0 + 8, ALTO)
        rx, ry = rng.randrange(14, 34), rng.randrange(4, 9)
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=PASTO_L)
        d.ellipse([cx - rx + 9, cy - ry - 3, cx + rx - 14, cy + ry - 4], fill=PASTO_L)
    # matitas
    for _ in range(300):
        x, y = rng.randrange(1, ANCHO - 3), rng.randrange(y0 + 2, ALTO - 1)
        tipo = rng.randrange(3)
        if tipo == 0:
            P(d, [(x, y), (x + 1, y - 1), (x + 2, y)], PASTO_O)
        elif tipo == 1:
            P(d, [(x, y), (x, y - 1), (x + 2, y), (x + 2, y - 2), (x + 2, y - 1)], PASTO_O)
        else:
            P(d, [(x, y), (x + 1, y)], PASTO_O)
    for _ in range(70):
        x, y = rng.randrange(1, ANCHO - 2), rng.randrange(y0 + 2, ALTO - 1)
        P(d, [(x, y), (x + 1, y - 1)], PASTO_L if img.getpixel((x, y)) == PASTO else h("#d2e28c"))


def flores(img, rng, n=26, y0=106, evitar=()):
    d = ImageDraw.Draw(img)
    hechas = 0
    while hechas < n:
        x, y = rng.randrange(6, ANCHO - 6), rng.randrange(y0, ALTO - 4)
        if img.getpixel((x, y)) not in (PASTO, PASTO_L):
            continue
        if any(r[0] - 3 <= x <= r[2] + 3 and r[1] - 3 <= y <= r[3] + 3 for r in evitar):
            continue
        hechas += 1
        tipo = rng.randrange(4)
        if tipo == 0:                                      # margarita
            P(d, [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], C1)
            P(d, [(x, y)], A1)
        elif tipo == 1:                                    # florcita rosa con tallo
            P(d, [(x, y - 1), (x + 1, y - 1)], R3)
            P(d, [(x, y - 2)], R2)
            P(d, [(x, y)], V2)
        elif tipo == 2:                                    # diente de león
            P(d, [(x, y - 1), (x + 1, y - 1), (x, y - 2)], A1)
            P(d, [(x + 1, y - 2)], A3)
            P(d, [(x, y)], V2)
        else:                                              # trébol blanco
            P(d, [(x, y), (x + 2, y), (x + 1, y - 1)], C1)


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
def mata(img, cx, cy, r, tonos, luz=True, sombra=True):
    """Un copete de hojas: disco con media luna oscura abajo a la derecha y clara arriba a la izquierda."""
    osc, med, cla = tonos
    tam = img.size
    m = disco(tam, cx, cy, r)
    pintar(img, m, med)
    if sombra:
        pintar(img, menos(m, disco(tam, cx - 3, cy - 4, r)), osc)
    if luz and r >= 4:
        pintar(img, menos(disco(tam, cx - 1, cy - 1, r - 1), disco(tam, cx + 2, cy + 3, r)), cla)


COPA = [(0.0, -0.95), (-0.5, -0.7), (0.5, -0.7), (-0.9, -0.15), (-0.3, -0.3), (0.35, -0.25), (0.9, -0.1),
        (-0.7, 0.45), (-0.1, 0.35), (0.6, 0.45), (0.2, 0.85), (-0.4, 0.9), (0.85, 0.75)]


def dibujar_arbol(radio, rng, color="verde"):
    """Devuelve (imagen, (ax, ay)): el árbol y dónde queda el pie del tronco adentro de la imagen."""
    tonos = COPA_DORADA if color == "dorada" else COPA_VERDE
    w = round(radio * 2.0)                 # medio ancho de la copa
    alto = round(radio * 3.1)              # alto de la copa
    tronco = 11 + radio // 3               # lo que se ve de tronco
    tw = max(5, round(radio * 0.5))
    tam = (w * 2 + 12, alto + tronco + 12)
    img = capa(*tam)
    d = ImageDraw.Draw(img)
    ax, ay = tam[0] // 2, tam[1] - 3
    # tronco (la luz viene de la izquierda)
    x0 = ax - tw // 2
    R(d, x0, ay - tronco - alto // 3, x0 + tw - 1, ay, M2)
    R(d, x0 + tw - max(2, tw // 3), ay - tronco - alto // 3, x0 + tw - 1, ay, M1)
    R(d, x0, ay - tronco - alto // 3, x0, ay, M3)
    R(d, x0 - 1, ay - 1, x0 + tw, ay, M2)                  # las raíces
    P(d, [(x0 - 2, ay), (x0 + tw + 1, ay)], M2)
    P(d, [(x0 + tw, ay), (x0 + tw + 1, ay), (x0 + tw, ay - 1)], M1)
    for k in range(tronco // 4):
        P(d, [(x0 + 2, ay - 3 - k * 4), (x0 + 2, ay - 4 - k * 4)], M1)
    R(d, x0, ay - tronco - 2, x0 + tw - 1, ay - tronco + 1, M1)   # sombra de la copa
    # copa: copetes de abajo hacia arriba, así los de arriba pisan a los de abajo
    cx, cy = ax, ay - tronco - alto // 2
    rc = max(5, round(w * 0.42))
    for fx, fy in sorted(COPA, key=lambda p: -p[1]):
        px = cx + round(fx * (w - rc)) + rng.randrange(-1, 2)
        py = cy + round(fy * (alto / 2 - rc)) + rng.randrange(-1, 2)
        s = fx + fy
        r = rc + rng.randrange(-1, 2)
        if s > 0.75:                                       # el lado de la sombra
            mata(img, px, py, r, (tonos[0], tonos[0], tonos[1]), luz=False, sombra=False)
        else:
            mata(img, px, py, r, tonos, luz=s < 0.35)
    # hojitas sueltas de luz y de sombra
    px = img.load()
    for _ in range(w * 2):
        x, y = rng.randrange(2, tam[0] - 3), rng.randrange(2, ay - tronco)
        if px[x, y] == tonos[1] and px[x + 1, y] == tonos[1]:
            c = tonos[2] if (x - cx) + (y - cy) < 0 else tonos[0]
            px[x, y] = c
            px[x + 1, y] = c
        elif px[x, y] == tonos[0] and px[x + 1, y] == tonos[0] and rng.random() < 0.5:
            px[x, y] = tonos[1]
    return contornear(img), (ax, ay)


def dibujar_arbusto(r, rng, flor=None):
    """Arbusto que ocupa el Rect2 `r` (y sube unos 6 px más). Devuelve la capa a pantalla completa."""
    x0, y0, x1, y1 = r
    img = capa()
    d = ImageDraw.Draw(img)
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 1, V1)
    w, alto = x1 - x0 + 1, y1 - y0 + 1
    rc = 6
    filas = max(1, round(alto / 9))
    cols = max(2, round(w / 9))
    for fi in range(filas - 1, -1, -1):
        cy = y0 - 1 + rc // 2 + round(fi * (alto - rc - 1) / max(1, filas - 1)) if filas > 1 else y0 + alto // 2 - 3
        for ci in range(cols):
            cx = x0 + rc + round(ci * (w - 2 * rc - 1) / max(1, cols - 1)) + rng.randrange(-1, 2)
            abajo = fi == filas - 1 and filas > 1
            if abajo and ci == cols - 1:
                mata(img, cx, cy + rng.randrange(0, 2), rc, (V1, V1, V2), luz=False, sombra=False)
            else:
                mata(img, cx, cy + rng.randrange(-1, 2), rc + (ci % 2), COPA_VERDE, luz=ci < cols - 1 or fi == 0)
    px = img.load()
    if flor:
        for _ in range(w * alto // 60):
            x, y = rng.randrange(x0 + 3, x1 - 3), rng.randrange(y0 - 2, y1 - 4)
            if 0 <= x < ANCHO - 1 and 0 <= y < ALTO - 1 and px[x, y] in (V2, V3):
                P(d, [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], flor)
                P(d, [(x, y)], C1)
    return contornear(img)


def dibujar_pasto_alto(r, rng):
    """Pasto alto (escondite): matas de hojas largas en filas, de atrás para adelante."""
    x0, y0, x1, y1 = r
    img = capa()
    d = ImageDraw.Draw(img)
    base, osc, cla = h("#93b660"), V2, h("#cbdd8c")
    for x in range(x0, x1 + 1):                             # la masa, con las puntas desparejas
        tope = y0 - 2 - (0, 4, 7, 3)[(x - x0) % 4] - rng.randrange(0, 3)
        R(d, x, tope, x, y1, base)
        if (x - x0) % 4 == 2:
            R(d, x, tope, x, tope + 2, cla)
            if rng.random() < 0.25:                         # una espiguita dorada
                P(d, [(x, tope - 1), (x, tope - 2), (x + 1, tope - 3)], A1)
        elif (x - x0) % 4 == 0:
            R(d, x, tope, x, tope + 5, osc)
    for fila, y in enumerate(range(y0 + 3, y1 - 1, 6)):     # filas de hojas, de atrás para adelante
        x = x0 + 1 + (fila % 2) * 2
        while x < x1 - 1:
            sube = rng.randrange(0, 4)
            R(d, x, y - sube, x, y - sube + rng.randrange(3, 6), cla)
            R(d, x + 1, y - sube + 2, x + 1, y + rng.randrange(4, 7), osc)
            x += rng.choice((3, 4, 5))
    R(d, x0, y1, x1, y1, osc)
    return contornear(img, V1)


def cerco(img, x0, y0, x1, y1, rng, frente=22):
    """Cerco de ligustro recortado: cara de arriba clara y frente más oscuro."""
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y1, V2)
    R(d, x0, y0, x1, y1 - frente, V3)
    px = c.load()
    for _ in range((x1 - x0) * (y1 - y0) // 16):
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        if not (0 <= x < ANCHO - 1 and 1 <= y < ALTO):
            continue
        if px[x, y] == V3:
            P(d, [(x, y), (x + 1, y), (x + 1, y - 1)], V2)
        elif rng.random() < 0.75:
            P(d, [(x, y), (x + 1, y), (x, y - 1)], V1)
        else:
            P(d, [(x, y), (x + 1, y)], V3)
    R(d, x0, y1 - 2, x1, y1, V1)
    # el borde entre la cara de arriba y el frente, ondulado
    for x in range(x0, x1 + 1, 4):
        P(d, [(x, y1 - frente + 1), (x + 1, y1 - frente + 1)], V3)
    pegar(img, contornear(c))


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
def fila_de_arboles(img, rng, base, paso, lejos=0.0, radios=(12, 15), dorados=0.2, x0=-10):
    x = x0
    while x < ANCHO + 20:
        r = rng.randrange(*radios)
        arbol, (ax, ay) = dibujar_arbol(r, rng, "dorada" if rng.random() < dorados else "verde")
        if lejos:
            px = arbol.load()
            for yy in range(arbol.size[1]):
                for xx in range(arbol.size[0]):
                    if px[xx, yy][3]:
                        px[xx, yy] = mezclar(px[xx, yy], V1, lejos)
        by = base + rng.randrange(-3, 3)
        if not lejos:
            sombra_elipse(img, x + 5, by, r + 6, 3)
        img.alpha_composite(arbol, (x - ax, by - ay))
        x += paso + rng.randrange(-5, 6)


def monte(img, rng, base=99):
    """El fondo de árboles de la arboleda: dos filas, la de atrás más oscura."""
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, base - 26, mezclar(V1, h("#2f3557"), 0.25))
    fila_de_arboles(img, rng, base - 22, 34, lejos=0.5, radios=(12, 15), dorados=0.0)
    fila_de_arboles(img, rng, base, 42, radios=(11, 14), dorados=0.3, x0=6)


def fondo_parque(img, rng):
    """Arriba del parque: árboles lejos y el cerco de ligustro, que dobla y baja hasta la tranquera."""
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, 70, mezclar(V1, h("#2f3557"), 0.25))
    fila_de_arboles(img, rng, 74, 36, lejos=0.45, radios=(12, 15), dorados=0.0)
    cerco(img, -2, 62, 462, 99, rng)
    tenir(img, [(0, 101), (462, 101), (462, 104), (0, 104)], SOMBRA_PASTO, 0.3)
    cerco(img, 462, 62, ANCHO + 1, 199, rng)
    tenir(img, [(462, 201), (ANCHO, 201), (ANCHO, 204), (462, 204)], SOMBRA_PASTO, 0.3)


def ventana_casa(img, cx, y0=36, y1=69):
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = cx - 13, cx + 12
    R(d, x0, y0, x1, y1, M2)                                # marco
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, h("#6d6a9c"))      # vidrio (adentro está más oscuro)
    R(d, x0 + 2, y0 + 2, x1 - 2, y0 + 3, h("#4b4e7a"))
    for k in range(6):                                      # reflejo en diagonal
        R(d, x0 + 5 + k, y1 - 8 - k * 3, x0 + 8 + k, y1 - 6 - k * 3, h("#a9a6cf"))
    R(d, x0 + 2, y0 + 2, x0 + 6, y1 - 2, C1)                # cortinas
    R(d, x1 - 6, y0 + 2, x1 - 2, y1 - 2, C1)
    R(d, x0 + 6, y0 + 2, x0 + 6, y1 - 2, C2)
    R(d, x1 - 6, y0 + 2, x1 - 6, y1 - 2, C2)
    R(d, cx - 1, y0 + 2, cx, y1 - 2, M2)                    # cruceta
    R(d, x0 + 2, y0 + 15, x1 - 2, y0 + 16, M2)
    R(d, x0, y0, x1, y0, M3)
    R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 3, M3)                # alféizar
    R(d, x0 - 2, y1 + 3, x1 + 2, y1 + 3, M2)
    for lado in (-1, 1):                                    # postigos verdes, abiertos
        px0 = x0 - 9 if lado < 0 else x1 + 2
        R(d, px0, y0, px0 + 7, y1, V2)
        R(d, px0, y0, px0 + 7, y0, V3)
        for y in range(y0 + 3, y1 - 1, 3):
            R(d, px0 + 1, y, px0 + 6, y, V1)
    c = contornear(c)
    pegar(img, c)
    # cantero con malvones en el alféizar
    d = ImageDraw.Draw(img)
    for k, x in enumerate(range(x0 + 1, x1 - 1, 4)):
        P(d, [(x, y1), (x + 1, y1), (x + 2, y1 - 1)], V2)
        P(d, [(x + 1, y1 - 1), (x + 1, y1 - 2), (x + 2, y1 - 2)], R2 if k % 2 else R1)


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


def maceta(img, cx, base, flor=R2, grande=False):
    c = capa()
    d = ImageDraw.Draw(c)
    a = 5 if grande else 4
    R(d, cx - a, base - 7, cx + a, base - 6, BARRO)
    R(d, cx - a + 1, base - 5, cx + a - 1, base, BARRO)
    R(d, cx + a - 2, base - 5, cx + a - 1, base, BARRO2)
    R(d, cx + a - 1, base - 7, cx + a, base - 6, BARRO2)
    for dx, dy, r in ((-3, -11, 3), (3, -11, 3), (0, -14, 4)):
        d.ellipse([cx + dx - r, base + dy - r, cx + dx + r, base + dy + r], fill=V2)
    P(d, [(cx - 3, base - 12), (cx - 4, base - 11), (cx, base - 16), (cx + 1, base - 16)], V3)
    P(d, [(cx + 4, base - 9), (cx + 5, base - 10), (cx + 2, base - 10)], V1)
    if flor:
        for dx, dy in ((-4, -13), (2, -17), (4, -12), (-1, -11)):
            P(d, [(cx + dx, base + dy), (cx + dx + 1, base + dy), (cx + dx, base + dy + 1)], flor)
            P(d, [(cx + dx + 1, base + dy + 1)], mezclar(flor, M1, 0.4))
    pegar(img, contornear(c))


def fondo_galeria(img, rng):
    """La casa de retiros vista de frente, con su galería de columnas (y = 0..103)."""
    d = ImageDraw.Draw(img)
    # pared con zócalo
    R(d, 0, 18, ANCHO - 1, 83, MURO)
    for _ in range(90):
        x, y = rng.randrange(0, ANCHO - 1), rng.randrange(30, 70)
        P(d, [(x, y)], MURO_S)
    R(d, 0, 72, ANCHO - 1, 83, h("#e8c9a0"))
    R(d, 0, 72, ANCHO - 1, 72, M3)
    R(d, 0, 83, ANCHO - 1, 83, M3)
    # la sombra del alero sobre la pared (escalonada, plana)
    R(d, 0, 18, ANCHO - 1, 29, MURO_S)
    for x in range(0, ANCHO, 6):
        R(d, x, 30, x + 2, 30, MURO_S)
    # piso de baldosas de la galería
    R(d, 0, 84, ANCHO - 1, 96, h("#dba56a"))
    for x in range(-4, ANCHO, 12):
        R(d, x, 84, x + 5, 89, h("#cf9057"))
        R(d, x + 6, 90, x + 11, 96, h("#cf9057"))
    R(d, 0, 84, ANCHO - 1, 84, M2)
    # el escalón (el borde de la galería)
    R(d, 0, 97, ANCHO - 1, 103, C3)
    R(d, 0, 97, ANCHO - 1, 98, C2)
    R(d, 0, 103, ANCHO - 1, 103, M3)
    for x in range(14, ANCHO, 40):
        R(d, x, 99, x, 102, M3)
    R(d, 0, 96, ANCHO - 1, 96, TINTA)
    R(d, 0, 104, ANCHO - 1, 104, TINTA)
    # ventanas, puerta y cruz
    for cx in (110, 180, 320, 390):
        ventana_casa(img, cx)
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 234, 32, 265, 83, M2)                             # marco de la puerta
    R(dc, 236, 34, 263, 83, M3)
    R(dc, 249, 34, 250, 83, M1)                             # dos hojas
    for x0 in (238, 252):
        R(dc, x0, 37, x0 + 9, 55, M2)
        R(dc, x0 + 1, 38, x0 + 9, 55, M4)
        R(dc, x0, 60, x0 + 9, 79, M2)
        R(dc, x0 + 1, 61, x0 + 9, 79, M4)
    P(dc, [(247, 58), (252, 58)], A1)
    P(dc, [(247, 59), (252, 59)], A0)
    pegar(img, contornear(c))
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 249, 21, 250, 29, M2)                             # cruz de madera sobre la puerta
    R(dc, 247, 23, 252, 24, M2)
    P(dc, [(249, 21), (249, 22), (247, 23)], M3)
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    R(d, 238, 85, 261, 90, h("#d9a441"))                    # felpudo
    R(d, 240, 87, 259, 88, A1)
    d.rectangle([237, 84, 262, 91], outline=TINTA)
    # banco de la galería (a la izquierda)
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 22, 64, 58, 66, M3)
    R(dc, 22, 70, 58, 72, M3)
    R(dc, 21, 76, 59, 79, M4)
    R(dc, 21, 79, 59, 79, M2)
    for x in (22, 56):
        R(dc, x, 64, x + 2, 86, M2)
    pegar(img, contornear(c))
    # farol colgado y campanita, al lado de la puerta
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 277, 40, 277, 44, M1)
    R(dc, 275, 45, 279, 46, M2)
    R(dc, 275, 47, 279, 52, A2)
    R(dc, 277, 47, 277, 52, A3)
    R(dc, 275, 53, 279, 53, M2)
    pegar(img, contornear(c))
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 222, 42, 225, 43, M2)
    R(dc, 221, 44, 225, 48, A1)
    R(dc, 224, 44, 225, 48, A0)
    R(dc, 220, 49, 226, 49, A1)
    P(dc, [(223, 50)], M1)
    P(dc, [(221, 45)], A3)
    pegar(img, contornear(c))
    # macetas contra la pared
    maceta(img, 145, 95, R2)
    maceta(img, 355, 95, A1)
    maceta(img, 452, 94, R3, grande=True)
    maceta(img, 469, 96, None)
    # el techo de tejas y la viga del alero
    R(d, 0, 0, ANCHO - 1, 15, BARRO)
    for fila, y in enumerate((0, 5, 10)):
        R(d, 0, y + 4, ANCHO - 1, y + 4, BARRO2)
        for x in range(-(fila % 2) * 4, ANCHO, 8):
            R(d, x, y, x, y + 3, BARRO2)
            R(d, x + 2, y, x + 3, y + 1, h("#dc9358"))
    R(d, 0, 15, ANCHO - 1, 15, TINTA)
    R(d, 0, 16, ANCHO - 1, 19, M2)
    R(d, 0, 16, ANCHO - 1, 16, M3)
    R(d, 0, 20, ANCHO - 1, 20, TINTA)
    for x in range(20, ANCHO, 35):                          # las puntas de los tirantes
        R(d, x, 17, x + 2, 19, M1)
    # columnas (pasan por delante de todo) y su sombra en el piso
    for cx in (5, 75, 215, 285, 355, 425):
        tenir(img, [(cx + 6, 92), (cx + 16, 86), (cx + 20, 86), (cx + 8, 96), (cx + 6, 96)], h("#6b3540"), 0.2)
    for cx in (5, 75, 145, 215, 285, 355, 425):
        columna(img, cx)
    # una enredadera que sube por la última columna
    d = ImageDraw.Draw(img)
    y, x = 95, 422
    while y > 24:
        P(d, [(x, y), (x, y - 1)], V1)
        if y % 4 == 0:
            lado = 1 if (y // 4) % 2 else -2
            P(d, [(x + lado, y), (x + lado, y - 1), (x + lado + (1 if lado > 0 else -1), y - 1)], V2)
            if y % 12 == 0:
                P(d, [(x + lado, y - 2)], R3)
        y -= 2
        x += (1, 0, 1, 0, -1, 0, -1, 0)[(y // 2) % 8]


def estanque(img, rng):
    cx, cy, rx, ry = ESTANQUE
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([cx - rx - 2, cy - ry - 1, cx + rx + 2, cy + ry + 2], fill=ARENA_O)     # la orilla de barro
    d.ellipse([cx - rx - 2, cy - ry - 1, cx + rx + 1, cy + ry], fill=ARENA)
    c = contornear(c)
    d = ImageDraw.Draw(c)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=AGUA_O)
    d.ellipse([cx - rx + 1, cy - ry + 2, cx + rx - 1, cy + ry], fill=AGUA)
    # reflejos del cielo de la tarde y ondas
    for x0, y, largo in ((cx - 26, cy - 6, 12), (cx - 20, cy - 3, 6), (cx + 8, cy - 9, 14), (cx + 14, cy + 6, 10),
                         (cx - 30, cy + 5, 7), (cx - 6, cy + 10, 9)):
        R(d, x0, y, x0 + largo, y, AGUA_L)
    P(d, [(cx - 22, cy - 7), (cx + 12, cy - 10), (cx + 20, cy + 5)], A3)
    for x0, y, largo in ((cx + 22, cy - 2, 8), (cx - 12, cy + 4, 8), (cx - 34, cy - 1, 6)):
        R(d, x0, y, x0 + largo, y, AGUA_O)
    # nenúfares
    for x, y, flor in ((cx + 26, cy + 2, True), (cx + 31, cy - 3, False), (cx - 31, cy + 8, False)):
        R(d, x, y, x + 4, y + 2, V2)
        P(d, [(x, y), (x + 4, y + 2)], AGUA)
        P(d, [(x + 1, y)], V3)
        if flor:
            P(d, [(x + 2, y), (x + 3, y)], R3)
            P(d, [(x + 2, y + 1)], C1)
    pegar(img, c)
    # piedras y juncos en la orilla
    d = ImageDraw.Draw(img)
    for x, y in ((cx - 40, cy + 9), (cx - 44, cy - 2), (cx + 36, cy + 11), (cx + 44, cy + 2), (cx - 12, cy + 17),
                 (cx + 8, cy - 18)):
        s = capa()
        ds = ImageDraw.Draw(s)
        R(ds, x, y, x + 4, y + 2, C3)
        R(ds, x, y, x + 2, y, C2)
        P(ds, [(x + 4, y + 2), (x + 3, y + 2)], ARENA_O)
        pegar(img, contornear(s))
    for bx, by in ((cx - 37, cy - 10), (cx - 33, cy - 12), (cx + 38, cy - 8), (cx + 30, cy - 13)):
        s = capa()
        ds = ImageDraw.Draw(s)
        for k, alto in enumerate((9, 12, 7)):
            R(ds, bx + k * 2, by - alto, bx + k * 2, by, V2 if k != 1 else V1)
        R(ds, bx + 2, by - 15, bx + 2, by - 12, M2)                               # la totora
        pegar(img, contornear(s, h("#2f5440")))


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
def armar_sala(nombre):
    """Devuelve (fondo, [capas]) con capas = dicts {nombre, img, esquina, y_orden}."""
    g = SALAS[nombre]
    rng = random.Random({"galeria": 11, "parque": 23, "arboleda": 37}[nombre])
    fondo = capa()
    pintar_pasto(fondo, rng)
    if nombre == "arboleda":
        # a la derecha, el matorral que cierra la arboleda
        pass
    for r in g["piedritas"]:
        pintar_piedritas(fondo, r, rng)
    for r in g["pasto_alto"]:                               # el suelo debajo del pasto alto
        mancha(fondo, (r[0] - 1, r[1], r[2] + 1, r[3] + 1), PASTO_O, rng, 2)
    for r in g["hojas"]:
        pintar_hojas(fondo, r, rng)
    if nombre == "parque":
        mancha(fondo, (444, 214, 482, 242), ARENA, rng, 5)  # la tierra pisada de la tranquera
        mancha(fondo, (-2, 174, 22, 186), ARENA, rng, 3)
    if nombre == "arboleda":
        mancha(fondo, (-4, 214, 30, 242), ARENA, rng, 5)
        estanque(fondo, rng)
    flores(fondo, rng, 30 if nombre != "galeria" else 22, 108,
           evitar=g["hojas"] + g["piedritas"] + g["pasto_alto"])
    # sombras de lo alto (la luz viene de arriba a la izquierda: caen abajo a la derecha)
    for (cx, cy), radio, _ in g["arboles"]:
        sombra_elipse(fondo, cx + radio // 2 + 3, cy + 1, round(radio * 1.7), max(4, radio // 2))
    for r in g["arbustos"]:
        tenir(fondo, [(r[0] + 3, r[3] + 1), (r[2] + 4, r[3] + 1), (r[2] + 4, r[1] + 6), (r[2] + 1, r[1] + 6),
                      (r[2] + 1, r[3] + 3), (r[0] + 3, r[3] + 3)], SOMBRA_PASTO, 0.3)
    # lo de arriba
    if nombre == "galeria":
        fondo_galeria(fondo, rng)
    elif nombre == "parque":
        fondo_parque(fondo, rng)
        tranquera(fondo, 465, 204, 262)
    else:
        monte(fondo, rng)
        cerco(fondo, -2, 60, 16, 199, rng)
        tenir(fondo, [(0, 201), (18, 201), (18, 204), (0, 204)], SOMBRA_PASTO, 0.3)
        tranquera(fondo, 9, 204, 262)
        # el matorral del fondo, a la derecha (Oco está acostado justo antes)
        for k, y in enumerate(range(112, 275, 22)):
            pegar(fondo, dibujar_arbusto((466 + (k % 2) * 2, y - 14, 486, y + 4), rng,
                                         flor=R3 if k % 3 == 1 else None))
    capas = []
    for i, r in enumerate(g["pasto_alto"]):
        img, esq = recortar(dibujar_pasto_alto(r, rng))
        capas.append({"nombre": f"{nombre}_pasto_alto_{i + 1}", "img": img, "esquina": esq, "y_orden": r[3] + 1})
    flores_arbusto = [None, R3, None, C1]
    for i, r in enumerate(g["arbustos"]):
        img, esq = recortar(dibujar_arbusto(r, rng, flor=flores_arbusto[i % 4]))
        capas.append({"nombre": f"{nombre}_arbusto_{i + 1}", "img": img, "esquina": esq, "y_orden": r[3] + 1})
    for i, ((cx, cy), radio, color) in enumerate(g["arboles"]):
        img, (ax, ay) = dibujar_arbol(radio, rng, color)
        capas.append({"nombre": f"{nombre}_arbol_{i + 1}", "img": img, "esquina": (cx - ax, cy - ay + 2),
                      "y_orden": cy})
    return fondo, capas


# --- La noche -------------------------------------------------------------------------
def banda_ondulada(d, y, color, rng, paso=7):
    """Rellena de `y` para abajo con un borde escalonado (para que el cielo no sea un degradé)."""
    R(d, 0, y, ANCHO - 1, ALTO - 1, color)
    x = 0
    while x < ANCHO:
        largo = rng.randrange(paso, paso * 3)
        if rng.random() < 0.5:
            R(d, x, y - 1, x + largo, y - 1, color)
        if rng.random() < 0.2:
            R(d, x + 2, y - 2, x + largo - 3, y - 2, color)
        x += largo + rng.randrange(2, paso)


def armar_noche():
    rng = random.Random(2026)
    img = capa()
    d = ImageDraw.Draw(img)
    # cielo: cuatro bandas planas, más claro hacia el horizonte
    R(d, 0, 0, ANCHO - 1, ALTO - 1, N0)
    banda_ondulada(d, 70, N1, rng)
    banda_ondulada(d, 150, N2, rng)
    banda_ondulada(d, 205, N3, rng, 5)
    # estrellitas de adorno (lejos de las del juego, que se dibujan encima)
    puestas = 0
    while puestas < 110:
        x, y = rng.randrange(2, ANCHO - 2), rng.randrange(2, 200)
        if any(abs(x - ex) < 9 and abs(y - ey) < 9 for ex, ey in ESTRELLAS):
            continue
        puestas += 1
        t = rng.random()
        if t < 0.6:
            P(d, [(x, y)], N_LUZ if y < 150 else h("#7572a6"))
        elif t < 0.92:
            P(d, [(x, y)], h("#c9c6e0"))
        else:                                               # una con destellito
            P(d, [(x, y)], A3)
            P(d, [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], N_LUZ)
    # la luna, finita, arriba a la izquierda (de ahí viene la luz)
    luna = disco(img.size, 27, 26, 9)
    pintar(img, menos(luna, disco(img.size, 31, 23, 9)), A3)
    pintar(img, menos(menos(luna, disco(img.size, 31, 23, 9)), disco(img.size, 25, 27, 9)), A2)
    # árboles a lo lejos: siluetas, más altas en las puntas para dejar el cielo libre
    sil = capa()
    for x in range(-8, ANCHO + 12, 9):
        centro = abs(x - 240) / 240.0
        tope = round(214 - 46 * centro ** 1.5 + rng.randrange(-5, 6))
        if 196 < x < 290:
            tope = max(tope, 216)                           # atrás del banco, bajito (ahí va el corazón)
        r = rng.randrange(7, 12)
        pintar(sil, disco(sil.size, x, tope + r, r), N0)
        ImageDraw.Draw(sil).rectangle([x - r, min(tope + r, HORIZONTE + 2), x + r, HORIZONTE + 2], fill=N0)
    borde = menos(sil.getchannel("A"), ImageChops.offset(sil.getchannel("A"), 1, 2))
    ImageDraw.Draw(borde).rectangle([0, 0, 0, ALTO], fill=0)          # (el offset da la vuelta)
    img.alpha_composite(sil)
    pintar(img, borde, N2)                                  # filito de luna en las copas
    d = ImageDraw.Draw(img)
    # el suelo
    R(d, 0, HORIZONTE, ANCHO - 1, ALTO - 1, N_PASTO)
    R(d, 0, HORIZONTE, ANCHO - 1, HORIZONTE, N_PASTO_L)
    for x in range(0, ANCHO, 5):
        if rng.random() < 0.6:
            P(d, [(x, HORIZONTE - 1), (x + 1, HORIZONTE - 1)], N_PASTO_L)
    for _ in range(170):
        x, y = rng.randrange(1, ANCHO - 3), rng.randrange(HORIZONTE + 3, ALTO - 1)
        if rng.random() < 0.6:
            P(d, [(x, y), (x + 1, y - 1), (x + 2, y)], N_PASTO_O)
        else:
            P(d, [(x, y), (x, y - 1)], N_PASTO_L)
    for _ in range(9):                                      # florcitas que apenas se ven
        x, y = rng.randrange(8, ANCHO - 8), rng.randrange(HORIZONTE + 8, ALTO - 4)
        P(d, [(x, y)], N_LUZ)
    # la casa de retiros a lo lejos, con una ventana prendida
    x0, y0, x1, y1 = CASA_NOCHE
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, x0, y0 + 10, x1, y1, N2)                          # pared
    dc.polygon([(x0 - 4, y0 + 10), (x0 + 8, y0), (x1 - 8, y0), (x1 + 4, y0 + 10)], fill=h("#4a3550"))   # techo
    R(dc, x0 + 8, y0, x1 - 8, y0 + 1, h("#6a4a62"))
    R(dc, x0, y0 + 11, x1, y0 + 13, N1)                     # sombra del alero
    for x in range(x0 + 6, x1, 14):                         # columnitas de la galería
        R(dc, x, y0 + 14, x + 1, y1, N3)
    R(dc, x0 + 20, y0 + 16, x0 + 29, y0 + 25, A1)           # la ventana prendida (400, 206) como en el .gd
    R(dc, x0 + 20, y0 + 16, x0 + 29, y0 + 17, A2)
    R(dc, x0 + 24, y0 + 16, x0 + 25, y0 + 25, h("#b9772e"))
    R(dc, x0 + 20, y0 + 20, x0 + 29, y0 + 20, h("#b9772e"))
    for xv in (x0 + 48, x0 + 68):                           # ventanas apagadas
        R(dc, xv, y0 + 16, xv + 8, y0 + 25, N1)
        R(dc, xv + 4, y0 + 16, xv + 4, y0 + 25, N2)
    R(dc, x0 + 36, y0 + 17, x0 + 43, y1, h("#4a3550"))      # puerta
    c = contornear(c, N_TINTA)
    pegar(img, c)
    # la luz de la ventana que cae en el pasto
    tenir(img, [(x0 + 18, y1 + 2), (x0 + 31, y1 + 2), (x0 + 28, y1 + 12), (x0 + 8, y1 + 12)], A1, 0.28)
    tenir(img, [(x0 + 17, y0 + 13), (x0 + 32, y0 + 13), (x0 + 32, y0 + 15), (x0 + 17, y0 + 15)], A1, 0.3)
    # sombra del banco en el pasto (la luna está arriba a la izquierda)
    bx0, by0, bx1, by1 = BANCO
    tenir(img, [(bx0 + 3, by1), (bx1 + 4, by1), (bx1 + 10, by1 + 4), (bx0 + 9, by1 + 4)], N0, 0.45)
    return img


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


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    posiciones = {}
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

    escenas = {}
    for nombre in ("galeria", "parque", "arboleda"):
        fondo, capas = armar_sala(nombre)
        fondo.save(SALIDA / f"{nombre}_fondo.png")
        posiciones[nombre] = {}
        print(f"{nombre}: capas (esquina de arriba a la izquierda, y para ordenar)")
        for c in capas:
            c["img"].save(SALIDA / "capas" / f"{c['nombre']}.png")
            posiciones[nombre][c["nombre"]] = {"esquina": list(c["esquina"]), "tam": list(c["img"].size),
                                               "y_orden": c["y_orden"]}
            print(f"  {c['nombre']}.png  {c['img'].size[0]}x{c['img'].size[1]}  en {c['esquina']}  y={c['y_orden']}")
        cosas = [(ramita if k else ramita_rota, (x, y + 3)) for k, (x, y) in enumerate(SALAS[nombre]["ramitas"])]
        if nombre == "galeria":
            cosas += [(rena, (40, 112)), (duna, (72, 150))]
        elif nombre == "parque":
            cosas += [(duna, (160, 160))]
        else:
            cosas += [(rena, (360, 112)), (duna_olfatea, (396, 236))]
            for k in range(3):                              # los patos, como en arboleda.gd
                cosas.append((pato.crop((0, 0, 12, 10)), (PATOS[0] - 14 + k * 12, PATOS[1] + 6 + (k % 2) * 3)))
        escenas[nombre] = armar_escena(fondo, capas, cosas)

    noche = armar_noche()
    noche.save(SALIDA / "noche_fondo.png")
    banco, esq = recortar(capa_banco())
    banco.save(SALIDA / "capas" / "noche_banco.png")
    posiciones["noche"] = {"noche_banco": {"esquina": list(esq), "tam": list(banco.size), "y_orden": BANCO[3]}}
    print(f"noche: capas\n  noche_banco.png  {banco.size[0]}x{banco.size[1]}  en {esq}  (por delante de Oco y Rena)")
    for tipo in ("normal", "chica", "elegida", "completa"):
        sprite_estrella(tipo).save(SALIDA / f"estrella_{tipo}.png")
    barra, aguja = sprites_patadita()
    barra.save(SALIDA / "patadita_barra.png")
    aguja.save(SALIDA / "patadita_aguja.png")
    (SALIDA / "capas" / "posiciones.json").write_text(json.dumps(posiciones, indent=1, ensure_ascii=False) + "\n")

    # la noche armada: Oco y Rena sentados de espaldas (sprites parados, con el banco por delante)
    escena = noche.copy()
    # (falta un sprite "sentado de espaldas": acá se usa de la cadera para arriba del parado)
    pegar(escena, oco_arriba.crop((0, 0, 24, 32)), (228 - 12, 203))
    pegar(escena, rena_arriba.crop((0, 0, 24, 32)), (250 - 12, 203))
    pegar(escena, banco, esq)
    poner(escena, duna_sentada, (278, 252))
    d = ImageDraw.Draw(escena)
    cruz = [ESTRELLAS[i] for i in (7, 8, 9, 10, 11)]        # la Cruz, ya unida, de muestra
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
    for nombre, e in escenas.items():                       # para mirar de cerca al pulir (no se guardan)
        if "--sueltas" in sys.argv:
            e.resize((ANCHO * 2, ALTO * 2), Image.NEAREST).save(Path(sys.argv[sys.argv.index("--sueltas") + 1])
                                                                / f"{nombre}_x2.png")
    print("Listo:", SALIDA)


if __name__ == "__main__":
    main()
