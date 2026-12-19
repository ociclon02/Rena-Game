#!/usr/bin/env python3
"""Los escenarios de LAS RIFAS (la facultad y la parroquia), 480x270 cada uno. Versión 2.

Regenera todo con:  python3 arte/fuentes/escenario_rifas.py
(una sola sala, ampliada x3 para revisar:  DEPURAR=/alguna/carpeta python3 ... aula)

Cada sala tiene su tema y su paleta:
  aula        "tarde de sol y tiza": boiserie, parquet, ventanales y franjas de luz
  patio       "el jardín de la facu": ladrillo, santa rita, aromos amarillos y canteros
  buffet      "cafetería retro": coral y turquesa, damero rojo, vapor y cosas ricas
  biblioteca  "madera oscura y lámparas verdes": estantes hasta el techo, alfombra bordó, polvo en la luz
  parroquia   "luz de vitrales": piedra clara, retablo dorado, velas y colores en el piso

Usa el follaje y las flores de escenario_cuenca.py (manchon, cantero, maceta, arbol). La paleta y las
herramientas base están copiadas acá para no depender del script del cuarto.

Respeta las posiciones de scripts/zonas/rifas/*.gd. Ojo: un `bloque` en (x, y) de tamaño (w, h) tiene
el origen ABAJO AL CENTRO: ocupa x-w/2 .. x+w/2, y-h .. y.

Salidas (en arte/escenarios/rifas/):
  <sala>_fondo.png      todo lo fijo y plano (piso, paredes, luz, lo que no tapa a nadie)
  capas/*.png           muebles que tapan personajes (se ordenan por Y; el script imprime esquina y base).
                        Se recortan con `recorte_fijo`: la esquina y el tamaño no cambian aunque se retoque.
  preview_rifas.png     las cinco salas armadas con Rena, Duna y Oco (1x, y aula y patio a 3x)
"""
import random
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import escenario_cuenca as cu

ANCHO, ALTO = 480, 270


# --- Paleta y herramientas base (copiadas del cuarto v1 para no depender de ese script) ----
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


TINTA = h("#4a2f2a")
OSC = h("#2e1f1f")
M1, M2, M3, M4 = h("#6b3e2e"), h("#9c5b3a"), h("#c98552"), h("#e8b07a")
A0, A1, A2, A3 = h("#d49a2e"), h("#f2c14e"), h("#f7d97e"), h("#fff1c1")
C1, C2, C3 = h("#fff8e8"), h("#f3e6cf"), h("#d8bd9c")
R1, R2, R3 = h("#a8434a"), h("#e07a7a"), h("#f4b6b0")
V1, V2, V3 = h("#3f6b4a"), h("#6f9a5a"), h("#a8c483")
NAR = h("#e8913a")
BARRO, BARRO2 = h("#c9773e"), h("#a85a30")
CORCHO_1, CORCHO_2 = h("#e3b57c"), h("#d4a26a")
SOL = h("#ffe78a")
SOMBRA = h("#6b3540")
VACIO = (0, 0, 0, 0)


def capa(w=ANCHO, alto=ALTO):
    return Image.new("RGBA", (w, alto), VACIO)


def P(d, puntos, c):
    for x, y in puntos:
        d.point((x, y), fill=c)


def mezclar(c, hacia, k):
    return tuple(round(c[i] + (hacia[i] - c[i]) * k) for i in range(3)) + (c[3],)


def tenir(img, poligono, hacia, k):
    """Tiñe con un tono plano los píxeles dentro del polígono."""
    m = Image.new("1", img.size, 0)
    ImageDraw.Draw(m).polygon(poligono, fill=1)
    a = np.array(img).astype(float)
    mk = np.array(m, bool) & (a[..., 3] > 0)
    for i in range(3):
        a[..., i][mk] += (hacia[i] - a[..., i][mk]) * k
    img.paste(Image.fromarray(a.round().astype(np.uint8), "RGBA"))


def sombra_rect(img, x0, y0, x1, y1, k=0.22):
    tenir(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], SOMBRA, k)


def pegar(dest, src, xy=(0, 0)):
    dest.alpha_composite(src, xy)


def recortar(img):
    caja_ = img.getbbox()
    return img.crop(caja_), (caja_[0], caja_[1])

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "rifas"
# tonos nuevos (todos cálidos)
VIOLETA, VIOLETA2 = h("#8a87b8"), h("#b9b4d6")
PIZ, PIZ2, PIZ3 = h("#3f6b4a"), h("#47755a"), h("#335a40")     # pizarrón
ROJO = h("#cc5550")
CIELO1, CIELO2 = h("#f9cfa6"), h("#fbe0a6")
VIDRIO = h("#fdf0c8")


def R(d, x0, y0, x1, y1, c):  # noqa: F811
    """Rectángulo relleno, inclusivo; si queda al revés (recortado por un borde) no pinta nada."""
    if x1 >= x0 and y1 >= y0:
        d.rectangle([x0, y0, x1, y1], fill=c)


# --- Herramientas --------------------------------------------------------------
def contornear(img, color=TINTA):
    """Igual que el del cuarto (1 px por fuera, vecinos en cruz) pero con numpy."""
    a = np.array(img)
    lleno = a[..., 3] > 0
    v = np.zeros_like(lleno)
    v[1:] |= lleno[:-1]
    v[:-1] |= lleno[1:]
    v[:, 1:] |= lleno[:, :-1]
    v[:, :-1] |= lleno[:, 1:]
    a[v & ~lleno] = color
    return Image.fromarray(a)


@contextmanager
def trazo(dest, color=TINTA):
    """`with trazo(img) as d:` pinta un objeto sin contorno; al salir lo contornea y lo pega."""
    c = capa(*dest.size)
    yield ImageDraw.Draw(c)
    pegar(dest, contornear(c, color) if color else c)


def caja(d, x0, y0, x1, y1, c, luz=None, som=None):
    """Rectángulo con filo de luz arriba/izquierda y de sombra abajo/derecha."""
    R(d, x0, y0, x1, y1, c)
    if luz:
        R(d, x0, y0, x1, y0, luz)
        R(d, x0, y0, x0, y1, luz)
    if som:
        R(d, x0 + 1, y1, x1, y1, som)
        R(d, x1, y0 + 1, x1, y1, som)


def bola(d, cx, cy, r, c):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)


# Letras de 3x5 para los carteles
LETRAS = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110",
    "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101",
    "I": "111010010010111", "L": "100100100100111", "M": "101111111101101", "N": "110101101101101",
    "O": "111101101101111", "P": "110101110100100", "R": "110101110101101", "S": "011100010001110",
    "T": "111010010010010", "Y": "101101010010010", "U": "101101101101111", "1": "010110010010111", "2": "110001010100111",
    " ": "000000000000000",
}


def texto(d, x, y, t, c):
    """Escribe con letras de 3x5 desde (x, y). Devuelve el ancho."""
    for k, letra in enumerate(t):
        g = LETRAS[letra]
        for i, bit in enumerate(g):
            if bit == "1":
                d.point((x + k * 4 + i % 3, y + i // 3), fill=c)
    return len(t) * 4 - 1


def cartel(d, cx, y, t, fondo=C1, letra=M1, borde=None):
    """Chapita con texto centrado en cx; `y` es la fila de arriba de la chapa (9 px de alto)."""
    w = len(t) * 4 - 1
    x0 = cx - w // 2 - 2
    R(d, x0, y, x0 + w + 3, y + 8, fondo)
    if borde:
        R(d, x0, y + 8, x0 + w + 3, y + 8, borde)
    texto(d, x0 + 2, y + 2, t, letra)


def piso_tablas(img, y0, y1, base, alt, junta, luz, semilla=7, largo=64):
    d = ImageDraw.Draw(img)
    azar = random.Random(semilla)
    R(d, 0, y0, ANCHO - 1, y1, base)
    fila = 0
    for y in range(y0, y1 + 1, 8):
        corr = (fila * 29) % largo
        for x0 in range(corr - largo, ANCHO, largo):
            if azar.random() < 0.4:
                R(d, x0, y, x0 + largo - 1, y + 6, alt)
            for _ in range(3):
                vx = x0 + azar.randrange(4, largo - 8)
                vy = y + azar.randrange(1, 6)
                R(d, vx, vy, vx + azar.randrange(3, 9), vy, luz if azar.random() < 0.6 else alt)
            R(d, x0, y, x0, y + 6, junta)
        R(d, 0, y + 7, ANCHO - 1, y + 7, junta)
        if fila % 3 == 0:
            R(d, 0, y, ANCHO - 1, y, luz)
        fila += 1
    R(d, 0, y0, ANCHO - 1, y0, junta)


def piso_baldosas(img, y0, y1, lado, c1, c2, junta, damero=True, semilla=3, x0=0, x1=ANCHO - 1):
    """Baldosas cuadradas. Con `damero` alterna c1/c2; si no, c2 aparece salpicado."""
    d = ImageDraw.Draw(img)
    azar = random.Random(semilla)
    R(d, x0, y0, x1, y1, c1)
    for j, y in enumerate(range(y0, y1 + 1, lado)):
        for i, x in enumerate(range(x0, x1 + 1, lado)):
            otro = (i + j) % 2 if damero else azar.random() < 0.3
            if otro:
                R(d, x, y, min(x + lado - 1, x1), min(y + lado - 1, y1), c2)
            if junta:
                R(d, x, y, x, min(y + lado - 1, y1), junta)
        if junta:
            R(d, x0, y, x1, y, junta)


def frente(img, hueco=(205, 275), umbral=A2):
    """La pared de este lado, vista de arriba (como en el cuarto), con el hueco de la puerta."""
    d = ImageDraw.Draw(img)
    R(d, 0, ALTO - 6, ANCHO - 1, ALTO - 6, TINTA)
    R(d, 0, ALTO - 5, ANCHO - 1, ALTO - 5, M2)
    R(d, 0, ALTO - 4, ANCHO - 1, ALTO - 1, M1)
    if hueco:
        a, b = hueco
        # felpudo que asoma y el umbral iluminado de afuera
        R(d, a + 8, ALTO - 13, b - 8, ALTO - 7, A1)
        R(d, a + 8, ALTO - 13, b - 8, ALTO - 13, A2)
        R(d, a + 8, ALTO - 7, b - 8, ALTO - 7, A0)
        for x in range(a + 11, b - 9, 4):
            R(d, x, ALTO - 11, x + 1, ALTO - 9, A0)
        R(d, a + 7, ALTO - 14, b - 7, ALTO - 14, TINTA)
        R(d, a + 7, ALTO - 14, a + 7, ALTO - 7, TINTA)
        R(d, b - 7, ALTO - 14, b - 7, ALTO - 7, TINTA)
        R(d, a, ALTO - 6, b, ALTO - 1, umbral)
        R(d, a, ALTO - 6, b, ALTO - 6, C1)
        R(d, a - 1, ALTO - 6, a, ALTO - 1, TINTA)
        R(d, b, ALTO - 6, b + 1, ALTO - 1, TINTA)
        R(d, a - 4, ALTO - 6, a - 2, ALTO - 1, M3)
        R(d, b + 2, ALTO - 6, b + 4, ALTO - 1, M3)


def pared_lisa(img, y1, color, moldura=True):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, y1, color)
    if moldura:
        R(d, 0, 0, ANCHO - 1, 1, M4)
        R(d, 0, 2, ANCHO - 1, 2, M3)
        R(d, 0, 3, ANCHO - 1, 3, mezclar(color, M3, 0.25))


def zocalo(img, y0, y1):
    d = ImageDraw.Draw(img)
    R(d, 0, y0, ANCHO - 1, y0, M4)
    R(d, 0, y0 + 1, ANCHO - 1, y1 - 1, M3)
    R(d, 0, y1, ANCHO - 1, y1, M2)


def ventana(img, x0, y0, x1, y1, arboles=True, cruz=True):
    """Ventana de marco de madera con cielo de tarde (como la del cuarto, sin cortinas)."""
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, M3, M4, M2)
        gx0, gy0, gx1, gy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
        R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, M2)
        alto = gy1 - gy0
        R(d, gx0, gy0, gx1, gy1, A3)
        R(d, gx0, gy0, gx1, gy0 + alto // 3, CIELO1)
        R(d, gx0, gy0 + alto // 3 + 1, gx1, gy0 + 2 * alto // 3, CIELO2)
        for x in range(gx0, gx1 + 1):
            if (x // 3) % 2:
                d.point((x, gy0 + alto // 3 + 1), fill=CIELO1)
        # una nube
        nx = gx0 + 3
        R(d, nx + 2, gy0 + 2, nx + 7, gy0 + 2, C1)
        R(d, nx, gy0 + 3, nx + 9, gy0 + 3, C1)
        if arboles:
            for ax, r in ((gx1 - 4, 5), (gx1 - 12, 4), (gx0 + 3, 3)):
                d.ellipse([max(gx0, ax - r), gy1 - 3 - r, min(gx1, ax + r), gy1], fill=V2)
                d.ellipse([max(gx0, ax - r), gy1 - 3 - r, min(gx1, ax + r - 2), gy1 - 3], fill=V3)
        if cruz:
            mx, my = (x0 + x1) // 2, (y0 + y1) // 2
            R(d, mx, gy0, mx + 1, gy1, M3)
            R(d, mx, gy0, mx, gy1, M4)
            R(d, gx0, my, gx1, my, M4)
        for k in range(4):
            d.point((gx0 + 2 + k, gy0 + 6 - k), fill=C1)
        # alféizar
        R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 1, M4)
        R(d, x0 - 2, y1 + 2, x1 + 2, y1 + 3, M3)


def luz_ventana(img, x0, x1, ya, yb, corr=30, k=0.5, panos=2):
    """La luz de una ventana en el piso: paños inclinados de un solo tono."""
    def punto(u, v):
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    us = ((0.0, 0.47), (0.53, 1.0)) if panos == 2 else ((0.0, 1.0),)
    for ua, ub in us:
        for va, vb in ((0.0, 0.46), (0.54, 1.0)):
            tenir(img, [punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)], SOL, k)


def planta(img, cx, base, tonos=None, sem=0):
    """Planta grande de hojas en maceta de barro; (cx, base) = centro del pie de la maceta."""
    tonos = tonos or cu.VERDE_J
    azar = random.Random(cx * 7 + sem)
    with trazo(img) as d:
        for dx, dy in ((-6, -40), (5, -46), (-1, -52), (7, -32), (-7, -28)):
            d.line([(cx, base - 14), (cx + dx, base + dy)], fill=V1)
        R(d, cx - 8, base - 15, cx + 8, base - 13, BARRO)
        R(d, cx - 8, base - 15, cx + 8, base - 15, M4)
        R(d, cx - 7, base - 12, cx + 7, base - 4, BARRO)
        R(d, cx - 6, base - 3, cx + 6, base, BARRO)
        R(d, cx + 4, base - 12, cx + 7, base, BARRO2)
        R(d, cx - 7, base - 12, cx - 6, base - 5, h("#e8a070"))
    for dx, dy, rx, ry in ((-8, -30, 7, 4), (8, -34, 7, 4), (-6, -42, 6, 4), (6, -48, 7, 4), (-1, -54, 6, 5),
                           (-9, -22, 6, 3), (9, -24, 6, 3), (0, -38, 7, 5), (1, -26, 6, 4)):
        cu.manchon(img, [(cx + dx, base + dy, rx, ry)], tonos, CONT_V, grano=0.15, sem=azar.randrange(999))
    sombra_rect(img, cx - 6, base + 1, cx + 11, base + 2)


def planta_colgante(img, cx, y0=4, largo=30):
    d = ImageDraw.Draw(img)
    for k in range(largo):
        d.point((cx - k * 5 // largo, y0 + k), fill=C3)
        d.point((cx + k * 5 // largo, y0 + k), fill=C3)
    with trazo(img) as d:
        R(d, cx - 6, y0 + largo, cx + 6, y0 + largo + 1, A1)
        R(d, cx - 5, y0 + largo + 2, cx + 5, y0 + largo + 6, A1)
        R(d, cx - 4, y0 + largo + 7, cx + 4, y0 + largo + 8, A0)
        R(d, cx + 3, y0 + largo + 2, cx + 5, y0 + largo + 6, A0)
        R(d, cx - 5, y0 + largo + 2, cx - 4, y0 + largo + 5, A2)
    cu.manchon(img, [(cx - 4, y0 + largo - 3, 4), (cx + 4, y0 + largo - 3, 4), (cx, y0 + largo - 5, 5),
                     (cx - 8, y0 + largo + 4, 3, 6), (cx + 8, y0 + largo + 6, 3, 8), (cx - 7, y0 + largo + 12, 2, 5)],
               cu.VERDE_J, CONT_V, grano=0.3, sem=cx)


CONT_V = h("#2f4d3a")


def maceta_flores(d, cx, base, flor=A1):
    """Macetita con mata verde y flores (para trazo)."""
    R(d, cx - 4, base - 6, cx + 4, base - 5, BARRO)
    R(d, cx - 3, base - 4, cx + 3, base, BARRO)
    R(d, cx + 2, base - 4, cx + 3, base, BARRO2)
    R(d, cx - 4, base - 6, cx + 4, base - 6, M4)
    for hx, hy, r in ((cx - 3, base - 10, 3), (cx + 3, base - 10, 3), (cx, base - 13, 4)):
        bola(d, hx, hy, r, V1)
        bola(d, hx - 1, hy - 1, r - 1, V2)
    for fx, fy in ((cx - 4, base - 12), (cx + 1, base - 15), (cx + 4, base - 10), (cx - 1, base - 9)):
        P(d, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], flor)
        d.point((fx, fy), fill=C1)


def reloj(img, cx, cy):
    with trazo(img) as d:
        bola(d, cx, cy, 6, A1)
        bola(d, cx, cy, 4, C1)
        R(d, cx, cy - 3, cx, cy, M1)
        R(d, cx, cy, cx + 2, cy, M1)


def corcho(img, x0, y0, x1, y1, semilla=1, rifa=False):
    """Cartelera de corcho con papelitos."""
    azar = random.Random(semilla)
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, M3, M4, M2)
        R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, CORCHO_1)
        for _ in range((x1 - x0) * (y1 - y0) // 40):
            d.point((azar.randrange(x0 + 2, x1 - 1), azar.randrange(y0 + 2, y1 - 1)), fill=CORCHO_2)
        colores = [C1, A2, R3, C2, V3, A3]
        x = x0 + 4
        fila = 0
        while x < x1 - 8:
            w = azar.randrange(6, 10)
            for yy in (y0 + 4, (y0 + y1) // 2 + 2):
                if yy + 7 > y1 - 2:
                    continue
                col = colores[(fila + (yy > y0 + 4)) % len(colores)]
                alto_p = min(azar.randrange(6, 9), y1 - 3 - yy)
                R(d, x, yy, min(x + w, x1 - 3), yy + alto_p, col)
                for ly in range(yy + 2, yy + alto_p, 2):
                    R(d, x + 1, ly, min(x + w, x1 - 3) - 1, ly, mezclar(col, M2, 0.35))
                d.point((x + w // 2, yy), fill=R1)
                fila += 1
            x += w + 3
        if rifa:
            R(d, x0 + 4, y0 + 4, x0 + 12, y0 + 9, A1)
            R(d, x0 + 6, y0 + 6, x0 + 10, y0 + 6, M1)
            d.point((x0 + 8, y0 + 4), fill=R1)


# =================================================================================
#  Herramientas de la versión 2 (luz, sombra moteada, polvo, follaje de Cuenca)
# =================================================================================
import math


def mpoli(pts):
    m = Image.new("1", (ANCHO, ALTO), 0)
    ImageDraw.Draw(m).polygon(pts, fill=1)
    return np.array(m, bool)


def mrect(x0, y0, x1, y1):
    m = np.zeros((ALTO, ANCHO), bool)
    m[max(0, y0):max(0, y1 + 1), max(0, x0):max(0, x1 + 1)] = True
    return m


def melipse(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:ALTO, 0:ANCHO]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0


def aclarar(img, mask, hacia, t):
    """Tiñe en el lugar los píxeles de la máscara hacia un color (un solo paso, plano)."""
    img.paste(cu.aclarar(img, mask, hacia, t))


def oscurecer(img, mask, f=(0.84, 0.78, 0.86)):
    img.paste(cu.oscurecer(img, mask, f))


def ruido(esc, sem):
    return cu.ruido(ANCHO, ALTO, esc, sem)


def variar(img, zona, esc, sem, t=0.07, claro=C1, oscuro=h("#8a5a4a")):
    """Manchas suaves (2 pasos planos) para que un piso o una pared no queden de un solo tono."""
    n = ruido(esc, sem)
    aclarar(img, zona & (n > 0.62), claro, t)
    aclarar(img, zona & (n < 0.36), oscuro, t)


def motas(img, zona, n, col, sem):
    """Motitas de polvo en la luz."""
    azar = random.Random(sem)
    ys, xs = np.nonzero(zona)
    px = img.load()
    for _ in range(n):
        k = azar.randrange(len(ys))
        px[int(xs[k]), int(ys[k])] = col


def halo(img, cx, cy, r, col=None, t=0.3):
    """Resplandor de una vela o un farol: dos anillos planos."""
    col = col or SOL
    aclarar(img, melipse(cx, cy, r, r), col, t * 0.5)
    aclarar(img, melipse(cx, cy, r * 0.55, r * 0.55), col, t * 0.6)


def luz_piso(img, x0, x1, ya, yb, corr, col=None, t=0.4, cols=2, filas=3, sem=1, polvo=0):
    """La luz de un ventanal en el piso: un paño por vidrio, inclinados, con el borde un poco más tenue."""
    col = col or SOL
    total = np.zeros((ALTO, ANCHO), bool)

    def punto(u, v):
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    for i in range(cols):
        for j in range(filas):
            ua, ub = i / cols + 0.03, (i + 1) / cols - 0.03
            va, vb = j / filas + 0.025, (j + 1) / filas - 0.025
            total |= mpoli([punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)])
    aclarar(img, total, col, t)
    if polvo:
        motas(img, total, polvo, C1, sem)
    return total


def banderines(img, y, colores, x0=0, x1=ANCHO, paso=12, caida=3):
    d = ImageDraw.Draw(img)
    n = 0
    for x in range(x0, x1, paso):
        fase = ((x - x0) % 96) / 96
        yy = y + round(caida * 4 * fase * (1 - fase))
        d.line([(x - paso // 2, yy - 1), (x + paso // 2, yy - 1)], fill=M2)
        d.polygon([(x - 3, yy), (x + 3, yy), (x, yy + 6)], fill=colores[n % len(colores)])
        d.point((x - 2, yy), fill=mezclar(colores[n % len(colores)], C1, 0.5))
        n += 1


def recorte_fijo(img, esquina, tam):
    """Recorta siempre la misma caja (para que la esquina de la capa no cambie al retocar el dibujo)."""
    caja_ = img.getbbox()
    x, y = esquina
    w, alto = tam
    assert caja_ is None or (caja_[0] >= x and caja_[1] >= y and caja_[2] <= x + w and caja_[3] <= y + alto), \
        (caja_, esquina, tam)
    return img.crop((x, y, x + w, y + alto))


def mochila(d, x, y, tonos):
    """Mochila apoyada en el piso; (x, y) = esquina de abajo a la izquierda."""
    osc, med, cla = tonos
    R(d, x, y - 9, x + 6, y, med)
    R(d, x + 1, y - 10, x + 5, y - 10, med)
    R(d, x, y - 9, x, y - 2, cla)
    R(d, x + 5, y - 8, x + 6, y, osc)
    R(d, x + 1, y - 4, x + 4, y - 1, osc)
    R(d, x + 1, y - 4, x + 4, y - 4, cla)
    R(d, x + 2, y - 12, x + 4, y - 11, osc)


TONOS_MOCHILA = [(R1, R2, R3), (A0, A1, A2), (V1, V2, V3), (h("#4b4e7a"), VIOLETA, VIOLETA2),
                 (h("#c96a2a"), NAR, h("#f7c07e"))]


# =================================================================================
#  AULA 12  --  "tarde de sol y tiza": boiserie, parquet, ventanales y franjas de luz
# =================================================================================
AULA_PISO = 82                       # donde termina la pared (limites arranca en 96: adelante está la tarima)
PIZARRON = (150, 30, 329, 75)        # Rect2(150, 30, 180, 46)
MESAS = [(110, 150), (240, 150), (370, 150), (110, 205), (240, 205), (370, 205)]
TARIMA = (100, 380)
VENTANALES = [(14, 8, 54, 47), (70, 8, 110, 47), (426, 8, 466, 47)]


def parquet(img, y0, y1, tonos, junta, sem=5):
    """Parquet de damas: cuadros de 8 px con dos tablitas, alternando acostadas y paradas."""
    d = ImageDraw.Draw(img)
    azar = random.Random(sem)
    R(d, 0, y0, ANCHO - 1, y1, junta)
    for j, y in enumerate(range(y0, y1 + 1, 8)):
        for i, x in enumerate(range(0, ANCHO, 8)):
            for k in range(2):
                col = tonos[azar.choice((0, 0, 0, 1, 1, 2))]
                if (i + j) % 2:
                    R(d, x, y + k * 4, x + 6, min(y1, y + k * 4 + 2), col)
                    if azar.random() < 0.3:
                        R(d, x + 1, y + k * 4 + 1, x + 3 + azar.randrange(3), y + k * 4 + 1, tonos[3])
                else:
                    R(d, x + k * 4, y, x + k * 4 + 2, min(y1, y + 6), col)
                    if azar.random() < 0.3:
                        R(d, x + k * 4 + 1, y + 1, x + k * 4 + 1, min(y1, y + 3 + azar.randrange(3)), tonos[3])


def ventanal(img, x0, y0, x1, y1, sem=1, cenefa=A1):
    """Ventanal alto de 2x3 vidrios, con árboles afuera, cenefa de tela y alféizar."""
    azar = random.Random(sem)
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, y0, x1, y1, M3, M4, M2)
    gx0, gy0, gx1, gy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, M2)
    alto = gy1 - gy0
    for k, col in enumerate((h("#f7c3a0"), CIELO1, CIELO2, h("#fdebb4"), A3)):
        R(d, gx0, gy0 + k * alto // 5, gx1, gy1, col)
        if k:
            for x in range(gx0, gx1 + 1, 2):
                d.point((x + (k % 2), gy0 + k * alto // 5 - 1), fill=col)
    R(d, gx0 + 3, gy0 + 4, gx0 + 10, gy0 + 4, C1)
    R(d, gx0 + 5, gy0 + 3, gx0 + 8, gy0 + 3, C1)
    R(d, gx1 - 12, gy0 + 9, gx1 - 5, gy0 + 9, h("#fde3d0"))
    pegar(img, contornear(c))
    # la copa de un árbol que asoma
    rec = capa()
    cu.manchon(rec, [(gx0 + 6 + azar.randrange(4), gy1 - 3, 9, 8), (gx1 - 7, gy1 - 1 - azar.randrange(4), 10, 9),
                     ((gx0 + gx1) // 2, gy1 + 2, 12, 7)], cu.OLIVA, None, sem=sem)
    px = rec.load()
    for _ in range(9):
        fx, fy = azar.randrange(gx0, gx1), azar.randrange(gy1 - 10, gy1)
        if px[fx, fy][3]:
            px[fx, fy] = A2
    m = np.zeros((ALTO, ANCHO), bool)
    m[gy0:gy1 + 1, gx0:gx1 + 1] = True
    a = np.array(rec)
    a[~m] = 0
    pegar(img, Image.fromarray(a))
    d = ImageDraw.Draw(img)
    # travesaños
    mx = (x0 + x1) // 2
    R(d, mx, gy0, mx + 1, gy1, M3)
    R(d, mx, gy0, mx, gy1, M4)
    for k in (1, 2):
        yy = gy0 + k * alto // 3
        R(d, gx0, yy, gx1, yy + 1, M3)
        R(d, gx0, yy, gx1, yy, M4)
    for bx in (gx0 + 2, mx + 4):
        for k in range(4):
            d.point((bx + k, gy0 + 6 - k), fill=C1)
    with trazo(img) as d:
        # cenefa de tela arriba y alféizar
        for x in range(x0 - 3, x1 + 4):
            largo = 5 + (1 if ((x - x0) // 3) % 2 else 0)
            R(d, x, y0 - 3, x, y0 - 3 + largo, cenefa)
        R(d, x0 - 3, y0 - 3, x1 + 3, y0 - 3, mezclar(cenefa, C1, 0.5))
        R(d, x0 - 3, y1 + 1, x1 + 3, y1 + 1, M4)
        R(d, x0 - 3, y1 + 2, x1 + 3, y1 + 3, M3)
    d = ImageDraw.Draw(img)
    for x in range(x0 - 2, x1 + 3, 3):
        d.point((x, y0 + 1), fill=mezclar(cenefa, M2, 0.4))


def lamina_mapa(img, x0, y0, x1, y1):
    with trazo(img) as d:
        R(d, x0 - 1, y0, x1 + 1, y0 + 1, M2)
        R(d, x0 - 1, y1 - 1, x1 + 1, y1, M2)
        R(d, x0, y0 + 2, x1, y1 - 2, h("#cfe3d6"))
    c = capa()
    for cx, cy, rx, ry, ton in ((x0 + 9, y0 + 10, 6, 5, cu.OLIVA), (x0 + 12, y0 + 21, 4, 7, cu.AMAR),
                                (x0 + 24, y0 + 9, 5, 4, cu.CORAL), (x0 + 26, y0 + 18, 4, 6, cu.NARA),
                                (x0 + 34, y0 + 11, 7, 6, cu.ROSAP), (x0 + 37, y0 + 23, 3, 2, cu.OLIVA)):
        cu.manchon(c, [(cx, cy, rx, ry)], ton[1:], None, grano=0.5, sem=cx)
    pegar(img, c)
    d = ImageDraw.Draw(img)
    for x in range(x0 + 6, x1, 8):
        for y in range(y0 + 4, y1 - 3, 4):
            d.point((x, y), fill=h("#a9c9bb"))
    d.line([((x0 + x1) // 2, y0 - 4), (x0 + 4, y0)], fill=M2)
    d.line([((x0 + x1) // 2, y0 - 4), (x1 - 4, y0)], fill=M2)


def lamina_tabla(img, x0, y0):
    """Lámina con cuadraditos de colores (una tabla periódica)."""
    with trazo(img) as d:
        R(d, x0, y0, x0 + 25, y0 + 19, C1)
    d = ImageDraw.Draw(img)
    cols = [R3, A2, V3, VIOLETA2, h("#f7c07e"), R2, A1]
    for j in range(5):
        for i in range(8):
            if j < 2 and 1 <= i <= 5 - j * 2:
                continue
            R(d, x0 + 1 + i * 3, y0 + 2 + j * 3, x0 + 2 + i * 3, y0 + 3 + j * 3, cols[(i * 2 + j) % len(cols)])
    R(d, x0 + 6, y0 + 17, x0 + 19, y0 + 17, C3)


def aula_pupitre_mesa(img, mx, my, k):
    """La mesa del pupitre: queda ADELANTE del alumno (más arriba en pantalla), va en el fondo."""
    x0, x1 = mx - 19, mx + 18
    yt = my - 29
    with trazo(img) as d:
        R(d, x0 + 1, yt + 8, x0 + 2, my - 12, M2)
        R(d, x1 - 2, yt + 8, x1 - 1, my - 12, M2)
        caja(d, x0, yt, x1, yt + 7, M4, h("#f3c795"), M3)
        R(d, x0 + 4, yt + 3, x0 + 12, yt + 3, h("#dea56c"))
        R(d, x1 - 14, yt + 5, x1 - 6, yt + 5, h("#dea56c"))
        R(d, x0, yt + 8, x1, yt + 9, M3)
        R(d, x0, yt + 9, x1, yt + 9, M2)
        R(d, x0 + 3, yt + 10, x1 - 3, yt + 11, M2)          # la bandeja de abajo, con un libro
        R(d, x0 + 6, yt + 10, x0 + 13, yt + 10, (R2, V2, A1)[k % 3])
    d = ImageDraw.Draw(img)
    # útiles a los costados (el medio lo tapa el alumno)
    a, b = x0 + 2, x1 - 9
    if k % 3 == 0:
        R(d, a, yt + 1, a + 7, yt + 5, C1)
        R(d, a + 1, yt + 2, a + 6, yt + 2, C3)
        R(d, a + 1, yt + 4, a + 4, yt + 4, C3)
        R(d, a + 3, yt + 1, a + 3, yt + 5, R3)
        R(d, b, yt + 2, b + 6, yt + 3, R2)
        R(d, b, yt + 2, b + 6, yt + 2, R3)
        d.point((b + 8, yt + 4), fill=A1)
    elif k % 3 == 1:
        R(d, a, yt + 1, a + 6, yt + 5, A2)
        R(d, a, yt + 1, a, yt + 5, A0)
        R(d, a + 2, yt + 3, a + 5, yt + 3, A0)
        R(d, b, yt + 1, b + 7, yt + 5, C1)
        R(d, b + 1, yt + 2, b + 6, yt + 2, VIOLETA2)
        R(d, b + 1, yt + 4, b + 5, yt + 4, C3)
        R(d, b - 2, yt + 2, b - 2, yt + 5, V2)
    else:
        R(d, a, yt + 1, a + 7, yt + 5, V3)
        R(d, a, yt + 1, a, yt + 5, V2)
        R(d, a + 2, yt + 2, a + 6, yt + 2, C1)
        R(d, b + 1, yt + 2, b + 3, yt + 5, M2)              # un mate
        R(d, b + 1, yt + 2, b + 3, yt + 2, V1)
        d.point((b + 4, yt), fill=C3)
        d.point((b + 4, yt + 1), fill=C3)
        R(d, b + 6, yt + 1, b + 6, yt + 5, R2)
        R(d, b + 8, yt + 1, b + 8, yt + 5, A1)
    sombra_rect(img, x0 + 2, yt + 13, x1 + 3, yt + 14, 0.2)


def aula_banco(mx, my):
    """El banco (respaldo visto de atrás): tapa al alumno de la cintura para abajo. Bloque 36x14, base my+6."""
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = mx - 17, mx + 16
    y1 = my + 6
    R(d, x0, y1 - 9, x1, y1 - 7, M3)
    R(d, x0, y1 - 9, x1, y1 - 9, M4)
    R(d, x0, y1 - 6, x1, y1 - 6, M2)
    R(d, x0, y1 - 5, x0 + 1, y1 - 1, M2)
    R(d, x1 - 1, y1 - 5, x1, y1 - 1, M1)
    R(d, x0 + 2, y1 - 3, x1 - 2, y1 - 3, M2)
    R(d, x0, y1 - 18, x0 + 1, y1 - 9, M3)
    R(d, x1 - 1, y1 - 18, x1, y1 - 9, M2)
    caja(d, x0, y1 - 18, x1, y1 - 15, M4, h("#f3c795"), M3)
    R(d, x0 + 5, y1 - 17, x0 + 14, y1 - 17, h("#f7d7ac"))
    caja(d, x0 + 2, y1 - 13, x1 - 2, y1 - 11, M3, M4, M2)
    d.point((x0 + 1, y1 - 16), fill=M2)
    d.point((x1 - 1, y1 - 16), fill=M1)
    return contornear(c)


def armar_aula():
    img = capa()
    pared = h("#f4eccb")
    pared_lisa(img, AULA_PISO - 1, pared)
    variar(img, mrect(0, 4, ANCHO - 1, 47), 14, 3, 0.06, C1, h("#c9b27a"))
    d = ImageDraw.Draw(img)
    # boiserie: la mitad de abajo de la pared, de tablitas de madera clara con su moldura
    b1, b2, b3 = h("#e7b377"), h("#dba565"), h("#f2c890")
    R(d, 0, 51, ANCHO - 1, AULA_PISO - 1, b1)
    for x in range(0, ANCHO, 10):
        R(d, x, 51, x, AULA_PISO - 1, b2)
        R(d, x + 1, 51, x + 1, AULA_PISO - 1, b3)
        if (x // 10) % 3 == 1:
            R(d, x + 4, 58, x + 5, 59, b2)
    R(d, 0, 48, ANCHO - 1, 48, h("#f7d9a8"))
    R(d, 0, 49, ANCHO - 1, 50, M3)
    R(d, 0, 51, ANCHO - 1, 51, M2)
    R(d, 0, 52, ANCHO - 1, 52, b2)
    zocalo(img, AULA_PISO - 5, AULA_PISO - 1)
    oscurecer(img, mrect(0, 4, ANCHO - 1, 6), (0.93, 0.9, 0.9))
    parquet(img, AULA_PISO, ALTO - 1, [h("#e2ad70"), h("#d9a064"), h("#ecbb80"), h("#f3ca94")], h("#cc9860"))
    variar(img, mrect(0, AULA_PISO, ANCHO - 1, ALTO - 1), 22, 8, 0.08, h("#ffe9b0"), h("#9c5b3a"))
    oscurecer(img, mrect(0, AULA_PISO, ANCHO - 1, AULA_PISO + 1), (0.8, 0.74, 0.78))

    # la tarima del profe (el frente del aula: Rena no sube)
    a, b = TARIMA
    d = ImageDraw.Draw(img)
    clara, clara2 = h("#efc88f"), h("#e2b577")
    R(d, a, AULA_PISO, b, 93, clara)
    for y in (AULA_PISO + 3, AULA_PISO + 7):
        R(d, a, y, b, y, clara2)
    for x in range(a + 17, b, 34):
        R(d, x, AULA_PISO, x, AULA_PISO + 3, clara2)
        R(d, x + 17, AULA_PISO + 4, x + 17, AULA_PISO + 7, clara2)
        R(d, x + 6, AULA_PISO + 8, x + 6, 93, clara2)
    R(d, a, 93, b, 93, h("#f9dfb2"))
    R(d, a, 94, b, 95, M3)
    R(d, a, 96, b, 96, M2)
    R(d, a - 1, AULA_PISO, a - 1, 96, TINTA)
    R(d, b + 1, AULA_PISO, b + 1, 96, TINTA)
    R(d, a, 97, b, 97, TINTA)
    oscurecer(img, mrect(a + 2, 98, b + 3, 99))
    oscurecer(img, mrect(b + 2, AULA_PISO + 2, b + 3, 97))
    # polvo de tiza al pie del pizarrón
    motas(img, mrect(160, AULA_PISO, 320, AULA_PISO + 3), 26, C1, 4)

    # --- los ventanales y sus franjas de luz, que cruzan todo el piso
    for k, (x0, y0, x1, y1) in enumerate(VENTANALES):
        ventanal(img, x0, y0, x1, y1, sem=k + 2)
    # luz sobre la boiserie debajo de cada ventanal
    for x0, y0, x1, y1 in VENTANALES:
        aclarar(img, mpoli([(x0 + 4, 52), (x1 - 2, 52), (x1 + 8, AULA_PISO - 6), (x0 + 14, AULA_PISO - 6)]), SOL, 0.3)
    luz = np.zeros((ALTO, ANCHO), bool)
    for k, (x0, y0, x1, y1) in enumerate(VENTANALES):
        luz |= luz_piso(img, x0 + 14, x1 + 14, 100, 226, corr=118, t=0.5, sem=k)
    motas(img, luz, 70, h("#fff6d8"), 9)
    # polvo flotando en el aire, en el camino del sol
    for x0, y0, x1, y1 in VENTANALES[:2]:
        motas(img, mpoli([(x1, y0 + 6), (x1 + 34, 44), (x1 + 30, 47), (x1, y1 - 8)]), 7, C1, x0)

    # --- el pizarrón (lo que escribe el profe lo dibuja el juego encima)
    x0, y0, x1, y1 = PIZARRON
    with trazo(img) as d:
        caja(d, x0 - 3, y0 - 3, x1 + 3, y1 + 3, M3, M4, M2)
        R(d, x0, y0, x1, y1, PIZ)
        R(d, x0, y0, x1, y0, PIZ3)
        R(d, x0, y0, x0, y1, PIZ3)
        R(d, x0 - 5, y1 + 4, x1 + 5, y1 + 4, M4)
        R(d, x0 - 5, y1 + 5, x1 + 5, y1 + 5, M2)
    # restos de tiza: nubes de borrado y un par de cuentas viejas que no se fueron del todo
    piz = capa()
    for cx, cy, rx, ry, sem in ((x0 + 40, y0 + 22, 30, 12, 1), (x0 + 120, y0 + 30, 38, 11, 2),
                                (x0 + 150, y0 + 14, 22, 8, 3)):
        m = melipse(cx, cy, rx, ry) & (ruido(5, sem) > 0.45) & mrect(x0 + 1, y0 + 1, x1, y1)
        aclarar(img, m, C1, 0.06)
    d = ImageDraw.Draw(img)
    tiza = mezclar(PIZ, C1, 0.28)
    for tx, ty in ((x0 + 136, y0 + 38), (x0 + 142, y0 + 38), (x0 + 150, y0 + 37)):
        d.line([(tx, ty), (tx + 3, ty - 4)], fill=tiza)
    d.arc([x0 + 14, y0 + 30, x0 + 26, y0 + 40], 200, 330, fill=tiza)
    R(d, x0 + 158, y0 + 40, x0 + 170, y0 + 40, tiza)
    # un solcito dibujado con tiza amarilla en un rincón (alguien lo dejó)
    sol = mezclar(PIZ, A2, 0.75)
    d.ellipse([x1 - 13, y0 + 4, x1 - 7, y0 + 10], outline=sol)
    for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)):
        d.point((x1 - 10 + dx, y0 + 7 + dy), fill=sol)
    # tizas, borrador y trapo en la repisa
    for i, col in enumerate((C1, A2, R3, C1, VIOLETA2)):
        R(d, x0 + 12 + i * 7, y1 + 3, x0 + 14 + i * 7 + (i % 2), y1 + 3, col)
    with trazo(img) as d:
        R(d, x1 - 30, y1 + 1, x1 - 21, y1 + 3, M2)
        R(d, x1 - 30, y1 + 1, x1 - 21, y1 + 1, C2)
        R(d, x1 - 46, y1 + 2, x1 - 38, y1 + 3, A2)
        R(d, x1 - 44, y1 + 4, x1 - 41, y1 + 6, A2)
    oscurecer(img, mrect(x0 - 3, y1 + 7, x1 + 6, y1 + 8), (0.86, 0.8, 0.84))
    with trazo(img) as d:
        cartel(d, 240, 12, "AULA 12", A1, M1, A0)
    d = ImageDraw.Draw(img)
    d.line([(226, 12), (240, 6), (254, 12)], fill=M2)

    # --- la pared: planta colgante, reloj, mapa, tabla, cartelera
    planta_colgante(img, 130)
    reloj(img, 345, 20)
    lamina_mapa(img, 356, 12, 398, 42)
    lamina_tabla(img, 400, 52) if False else None
    corcho(img, 402, 14, 420, 42, semilla=5)
    # macetas en los alféizares
    azar = random.Random(40)
    for (x0, y0, x1, y1), ton in zip(VENTANALES, (cu.AMAR, cu.CORAL, cu.ROSA)):
        cu.maceta(img, x0 + 8, y1, azar, ton)
        cu.maceta(img, x1 - 9, y1, azar, cu.BLAN, planta="jazmin")
    # radiador bajo el primer ventanal y percha con camperas y mochilas bajo el segundo
    with trazo(img) as d:
        for x in range(18, 52, 4):
            R(d, x, 60, x + 2, 78, C2)
            R(d, x, 60, x, 78, C1)
            R(d, x + 2, 62, x + 2, 78, C3)
        R(d, 16, 63, 53, 63, C3)
        R(d, 16, 76, 53, 76, C3)
    with trazo(img) as d:
        R(d, 64, 56, 116, 57, M2)
        for px in range(68, 116, 9):
            R(d, px, 58, px, 59, M1)
    with trazo(img) as d:
        caja(d, 65, 60, 74, 76, R2, R3, R1)
        R(d, 69, 62, 69, 76, R1)
        caja(d, 78, 60, 86, 72, A1, A2, A0)
        R(d, 80, 66, 84, 70, A0)
        caja(d, 91, 60, 100, 78, V2, V3, V1)
        R(d, 95, 62, 95, 78, V1)
        caja(d, 105, 60, 112, 70, VIOLETA, VIOLETA2, h("#4b4e7a"))
    # --- escritorio del profe sobre la tarima
    with trazo(img) as d:
        ex0, ex1, et = 318, 372, 72
        R(d, ex0 + 2, et + 9, ex0 + 4, 91, M2)
        R(d, ex1 - 4, et + 9, ex1 - 2, 91, M2)
        caja(d, ex0 + 24, et + 9, ex1 - 2, 90, M3, M4, M2)
        R(d, ex0 + 30, et + 14, ex1 - 8, et + 14, M2)
        R(d, ex0 + 38, et + 12, ex0 + 41, et + 12, A1)
        R(d, ex0 + 38, et + 17, ex0 + 41, et + 17, A1)
        caja(d, ex0, et, ex1, et + 6, M4, h("#f3c795"), M3)
        R(d, ex0, et + 7, ex1, et + 8, M3)
    with trazo(img) as d:
        R(d, 322, 68, 334, 74, C1)                      # pila de parciales
        R(d, 322, 70, 334, 70, C3)
        R(d, 322, 72, 334, 72, C3)
        R(d, 324, 66, 333, 67, C1)
        d.point((329, 66), fill=R2)
        bola(d, 341, 71, 2, ROJO)                       # la manzana
        d.point((340, 70), fill=R3)
        d.point((341, 68), fill=V1)
        R(d, 347, 68, 351, 74, M2)                      # el mate y el termo
        R(d, 347, 68, 351, 68, V2)
        R(d, 352, 64, 352, 68, C3)
        caja(d, 356, 62, 360, 74, A1, A2, A0)
        R(d, 356, 62, 360, 63, C2)
        bola(d, 367, 66, 4, VIOLETA2)                   # un globo terráqueo
        bola(d, 366, 65, 2, V3)
        d.point((369, 68), fill=A2)
        R(d, 366, 71, 368, 74, M2)
    oscurecer(img, mrect(320, 92, 374, 93))
    # tacho de papeles con bollitos
    with trazo(img) as d:
        caja(d, 108, 82, 117, 92, A1, A2, A0)
        R(d, 108, 82, 117, 82, A3)
        R(d, 110, 80, 113, 81, C1)
        R(d, 114, 81, 116, 81, C2)
    d = ImageDraw.Draw(img)
    for bx, by in ((121, 92), (104, 94)):
        R(d, bx, by, bx + 1, by + 1, C1)
        d.point((bx + 1, by + 1), fill=C3)
    oscurecer(img, mrect(110, 93, 120, 94))
    # biblioteca baja con libros, a la derecha de la tarima
    with trazo(img) as d:
        caja(d, 386, 60, 420, 94, M3, M4, M2)
        for fy in (63, 79):
            R(d, 388, fy, 418, fy + 12, M1)
    d = ImageDraw.Draw(img)
    lomos = [R2, A1, V2, VIOLETA, C2, NAR, R1, A2, V3]
    for fy in (63, 79):
        x = 389
        k = fy
        while x < 417:
            w = 2 + (k * 7) % 3
            alto_l = 9 + (k * 5) % 4
            R(d, x, fy + 13 - alto_l, min(417, x + w - 1), fy + 12, lomos[k % len(lomos)])
            d.point((x, fy + 14 - alto_l), fill=C1)
            x += w + (1 if k % 4 == 0 else 0)
            k += 1
    azar = random.Random(41)
    cu.maceta(img, 394, 59, azar, cu.AMAR, grande=True)
    with trazo(img) as d:
        R(d, 406, 53, 416, 59, R2)
        R(d, 406, 55, 416, 55, C1)
        R(d, 407, 50, 415, 52, V2)
    planta(img, 462, 100)
    # --- pupitres, mochilas y un avioncito de papel
    for k, m in enumerate(MESAS):
        aula_pupitre_mesa(img, m[0], m[1], k)
    for k, (mx, my) in enumerate(MESAS):
        oscurecer(img, mrect(mx - 15, my + 7, mx + 19, my + 8))
        if k != 4:
            with trazo(img) as d:
                mochila(d, mx + 20 if k % 2 == 0 else mx - 27, my + 5, TONOS_MOCHILA[k % 5])
            oscurecer(img, mrect((mx + 21 if k % 2 == 0 else mx - 26), my + 6, (mx + 28 if k % 2 == 0 else mx - 19), my + 7))
    with trazo(img) as d:
        d.polygon([(300, 232), (310, 229), (304, 235)], fill=C1)
        d.line([(303, 232), (310, 229)], fill=C3)
    frente(img)
    capas = []
    banco = None
    for i, (mx, my) in enumerate(MESAS):
        banco = recorte_fijo(aula_banco(mx, my), (mx - 18, my - 13), (36, 20))
        capas.append((f"aula_banco (mesa {i})", banco, (mx - 18, my - 13), my + 6))
    return img, capas, {"aula_banco": banco}


# =================================================================================
#  PATIO  --  "el jardín de la facu": ladrillo, santa rita, aromos y canteros
# =================================================================================
PUERTAS = [(70, "AULA 12", (M2, M3, M4)), (172, "BIBLIOTECA", (V1, V2, V3)),
           (300, "BUFFET", (h("#2f6f6a"), h("#4f9a8e"), h("#8cc8b4")))]
PASTO = (26, 182, 175, 253)
ARBOLES = [(212, 250), (456, 200)]
BANCO = (300, 236, 359, 244)
LADRILLO = [h("#c9744c"), h("#d98a5e"), h("#e59b6e"), h("#b8623f")]


def patio_puerta(img, cx, nombre, tonos):
    """Puerta doble de 46x62 con base en y=96 (bloque (cx, 96) de 46x62), con arco de piedra y cartel."""
    osc, med, cla = tonos
    x0, x1, y0, y1 = cx - 23, cx + 22, 34, 95
    with trazo(img) as d:
        caja(d, x0, y0 + 12, x1, y1, C2, C1, C3)
        for yy in range(y0 + 18, y1, 9):
            R(d, x0 + 1, yy, x0 + 2, yy, C3)
            R(d, x1 - 2, yy + 4, x1 - 1, yy + 4, C3)
        for a, b in ((x0 + 3, cx - 1), (cx, x1 - 3)):
            caja(d, a, y0 + 15, b, y1, med, cla, osc)
            R(d, a + 3, y0 + 19, b - 3, y0 + 36, VIDRIO)
            R(d, a + 3, y0 + 19, b - 3, y0 + 24, h("#fbdcae"))
            R(d, a + 3, y0 + 19, b - 3, y0 + 19, osc)
            R(d, a + 3, y0 + 27, b - 3, y0 + 27, med)
            R(d, (a + b) // 2, y0 + 19, (a + b) // 2, y0 + 36, med)
            d.point((a + 4, y0 + 22), fill=C1)
            d.point((a + 5, y0 + 21), fill=C1)
            caja(d, a + 3, y0 + 41, b - 3, y1 - 4, med, osc, cla)
            R(d, a + 5, y0 + 43, b - 5, y0 + 43, cla)
        R(d, cx - 1, y0 + 15, cx - 1, y1, osc)
        R(d, cx - 4, y0 + 39, cx - 3, y0 + 42, A3)
        R(d, cx + 2, y0 + 39, cx + 3, y0 + 42, A3)
    with trazo(img) as d:
        w = len(nombre) * 4 + 3
        caja(d, cx - w // 2 - 1, y0, cx - w // 2 + w + 1, y0 + 10, C1, None, C3)
        texto(d, cx - w // 2 + 2, y0 + 3, nombre, osc)
    d = ImageDraw.Draw(img)
    R(d, x0 - 2, 96, x1 + 2, 96, C1)
    R(d, x0 - 2, 97, x1 + 2, 98, C2)
    R(d, x0 - 2, 99, x1 + 2, 99, C3)
    R(d, x0 - 3, 96, x0 - 3, 99, TINTA)
    R(d, x1 + 3, 96, x1 + 3, 99, TINTA)
    R(d, x0 - 2, 100, x1 + 2, 100, TINTA)
    # felpudo
    R(d, cx - 10, 101, cx + 9, 104, mezclar(med, M3, 0.3))
    R(d, cx - 10, 101, cx + 9, 101, cla)


def toldo(d, x0, y0, x1, alto, c1=A1, c2=C1, c3=A0):
    for x in range(x0, x1 + 1):
        col = c1 if ((x - x0) // 5) % 2 == 0 else c2
        R(d, x, y0, x, y0 + alto - 1, col)
        if ((x - x0) % 5) not in (0, 4):
            d.point((x, y0 + alto), fill=col)
    R(d, x0, y0 + alto - 1, x1, y0 + alto - 1, c3)
    R(d, x0, y0, x1, y0, mezclar(c1, C1, 0.5))


def enredadera(img, puntos, tonos, flores, sem, n_flores=14):
    """Una planta trepadora: manchones a lo largo de `puntos` (x, y, r) y flores encima."""
    azar = random.Random(sem)
    info = cu.manchon(img, [(x, y, r, r * 0.85) for x, y, r in puntos], tonos, CONT_V, grano=0.35, sem=sem)
    for fx, fy in cu.puntos_en(info, n_flores, azar, margen=1, sep=3):
        cu.P(img, fx, fy, flores[2])
        cu.P(img, fx + 1, fy, flores[1])
        if azar.random() < 0.5:
            cu.P(img, fx, fy + 1, flores[0])
            cu.P(img, fx + 1, fy - 1, flores[3])


def bici(img, x, y, col):
    """Bici de costado; (x, y) = piso, debajo de la rueda de atrás."""
    with trazo(img) as d:
        for wx in (x, x + 16):
            d.ellipse([wx - 6, y - 12, wx + 6, y], outline=M1)
            d.point((wx, y - 6), fill=C3)
        d.line([(x, y - 6), (x + 7, y - 14), (x + 15, y - 14), (x + 16, y - 6)], fill=col)
        d.line([(x + 7, y - 14), (x + 9, y - 6), (x, y - 6)], fill=col)
        R(d, x + 5, y - 16, x + 9, y - 16, M1)
        R(d, x + 13, y - 18, x + 17, y - 18, M1)
        R(d, x + 15, y - 18, x + 15, y - 14, M1)


def patio_arbol(bx, by):
    """Aromo en flor (amarillo). Capa a pantalla completa, base del tronco en (bx, by)."""
    c = Image.new("RGBA", (ANCHO, ALTO), VACIO)
    cu.arbol(c, "aromo", bx, by - 2, random.Random(5), 1.0)
    return c


def patio_banco_asiento():
    x0, y0, x1, y1 = BANCO
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, y0 - 3, x1, y0, M4, h("#f3c795"), M3)
    R(d, x0, y0 - 1, x1, y0 - 1, h("#dea56c"))
    R(d, x0, y0 + 1, x1, y0 + 2, M3)
    R(d, x0, y0 + 2, x1, y0 + 2, M2)
    for px in (x0 + 3, x1 - 5):
        R(d, px, y0 + 3, px + 2, y1, h("#3f6b4a"))
        R(d, px, y0 + 3, px, y1, V2)
    return contornear(c)


def patio_paloma():
    c = capa(10, 8)
    d = ImageDraw.Draw(c)
    R(d, 2, 3, 7, 5, VIOLETA)
    R(d, 3, 3, 6, 3, VIOLETA2)
    R(d, 1, 1, 3, 3, VIOLETA)
    d.point((2, 1), fill=VIOLETA2)
    d.point((2, 2), fill=OSC)
    d.point((0, 2), fill=A1)
    R(d, 7, 4, 8, 4, h("#4b4e7a"))
    R(d, 3, 6, 3, 6, NAR)
    R(d, 5, 6, 5, 6, NAR)
    return contornear(c)


def armar_patio():
    img = capa()
    d = ImageDraw.Draw(img)
    azar = random.Random(21)
    # --- el edificio de ladrillo a la vista, con cornisa de piedra y techo de tejas
    R(d, 0, 0, ANCHO - 1, 95, h("#edc39a"))
    for j, y in enumerate(range(13, 88, 5)):
        for x in range(-6 if j % 2 else 0, ANCHO, 12):
            R(d, x, y, x + 10, y + 3, LADRILLO[azar.choice((1, 1, 1, 0, 2, 2, 3))])
            if azar.random() < 0.3:
                R(d, x, y, x + 10, y, LADRILLO[2])
    variar(img, mrect(0, 13, ANCHO - 1, 87), 16, 5, 0.1, h("#f7c79a"), h("#8f4a3a"))
    d = ImageDraw.Draw(img)
    teja, teja2, teja3 = h("#cf7a52"), h("#a8553a"), h("#e8a070")
    R(d, 0, 0, ANCHO - 1, 8, teja)
    for x in range(0, ANCHO, 6):
        R(d, x, 0, x, 7, teja2)
        R(d, x + 1, 0, x + 2, 7, teja3)
        R(d, x + 1, 8, x + 4, 8, teja)
        d.point((x + 3, 3), fill=teja2)
    R(d, 0, 9, ANCHO - 1, 9, TINTA)
    R(d, 0, 10, ANCHO - 1, 11, C1)
    R(d, 0, 12, ANCHO - 1, 12, C3)
    for x in range(0, ANCHO, 8):
        R(d, x, 13, x + 3, 13, C2)
    oscurecer(img, mrect(0, 13, ANCHO - 1, 16), (0.86, 0.8, 0.84))
    R(d, 0, 86, ANCHO - 1, 86, C1)
    R(d, 0, 87, ANCHO - 1, 95, C2)
    for x in range(0, ANCHO, 20):
        R(d, x, 87, x, 91, C3)
        R(d, x + 10, 91, x + 10, 95, C3)
    R(d, 0, 91, ANCHO - 1, 91, C3)

    # --- el patio: baldosones color arena con manchas, juntas con pastito
    b1, b2, bj = h("#f1d7a6"), h("#eccb96"), h("#dcb47e")
    piso_baldosas(img, 96, ALTO - 1, 16, b1, b2, bj, damero=False, semilla=4)
    zona_piso = mrect(0, 97, ANCHO - 1, ALTO - 1)
    variar(img, zona_piso, 26, 11, 0.1, h("#fff3cf"), h("#b98a5a"))
    variar(img, zona_piso, 7, 12, 0.05, C1, h("#b98a5a"))
    d = ImageDraw.Draw(img)
    for _ in range(120):                      # baldosas cascadas y pastito en las juntas
        gx, gy = azar.randrange(0, ANCHO // 16) * 16, 96 + azar.randrange(0, 11) * 16
        if azar.random() < 0.5:
            px, py = gx + azar.randrange(1, 14), gy
            P(d, [(px, py), (px + 1, py - 1), (px + 2, py)], cu.PASTO[azar.randrange(1, 3)])
        else:
            px, py = gx + azar.randrange(3, 12), gy + azar.randrange(3, 12)
            d.line([(px, py), (px + 2, py + 1), (px + 3, py + 3)], fill=bj)
    R(d, 0, 96, ANCHO - 1, 96, TINTA)
    oscurecer(img, mrect(0, 97, ANCHO - 1, 98), (0.82, 0.76, 0.82))

    # --- el pasto del grupo de estudio
    x0, y0, x1, y1 = PASTO
    with trazo(img, h("#5d8a50")) as d:
        R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, cu.PASTO[1])
    zp = mrect(x0 + 1, y0 + 1, x1 - 1, y1 - 1)
    n = ruido(9, 31)
    aclarar(img, zp & (n > 0.58), cu.PASTO[2], 1.0)
    aclarar(img, zp & (n > 0.74), cu.PASTO[3], 1.0)
    aclarar(img, zp & (n < 0.3), cu.PASTO[0], 1.0)
    d = ImageDraw.Draw(img)
    for x in range(x0 - 1, x1 + 2, 6):
        R(d, x, y0 - 2, x + 4, y0 - 1, C2)
        R(d, x, y1 + 2, x + 4, y1 + 3, C2)
        R(d, x, y1 + 3, x + 4, y1 + 3, C3)
    for y in range(y0 - 1, y1 + 2, 6):
        R(d, x1 + 2, y, x1 + 3, y + 4, C2)
        R(d, x0 - 3, y, x0 - 2, y + 4, C2)
    for _ in range(110):
        gx, gy = azar.randrange(x0 + 3, x1 - 3), azar.randrange(y0 + 3, y1 - 2)
        P(d, [(gx, gy), (gx + 1, gy - 1), (gx + 2, gy)], cu.PASTO[azar.choice((0, 3, 3))])
    for _ in range(22):
        fx, fy = azar.randrange(x0 + 4, x1 - 4), azar.randrange(y0 + 4, y1 - 4)
        cu.sello(img, fx, fy, cu.S_CRUZ, azar.choice((cu.AMAR, cu.BLAN, cu.LILA, cu.ROSAP))[1:])
    # flores en el borde del pasto (arriba y a la izquierda, lejos de donde se sientan)
    Rz = random.Random(8)
    cu.cantero(img, Rz, x0 + 4, x1 - 4, y0 + 5, y0 + 8, "baja", relleno=False)
    cu.cantero(img, Rz, x0 + 4, x0 + 30, y1 - 8, y1 - 3, "baja", relleno=False)
    cu.cantero(img, Rz, x1 - 34, x1 - 4, y1 - 8, y1 - 3, "baja", relleno=False)
    # la lona del grupo, con los apuntes (bloque (100, 214) de 26x10)
    with trazo(img, h("#b08a3a")) as d:
        R(d, 66, 192, 134, 233, A2)
        for yy in range(192, 234, 8):
            R(d, 66, yy, 134, yy + 3, C1)
        for xx in range(66, 135, 8):
            R(d, xx, 192, xx + 3, 233, A3)
            for yy in range(192, 234, 8):
                R(d, xx, yy, xx + 3, yy + 3, A1)
        R(d, 66, 232, 134, 233, A0)
    with trazo(img) as d:
        R(d, 88, 205, 99, 213, C1)
        R(d, 101, 206, 112, 213, C1)
        R(d, 108, 203, 113, 208, R2)
    d = ImageDraw.Draw(img)
    for yy in (207, 209, 211):
        R(d, 90, yy, 97, yy, C3)
        R(d, 103, yy + 1, 106, yy + 1, C3)
    R(d, 108, 203, 108, 208, R1)
    R(d, 92, 209, 96, 209, A1)
    with trazo(img) as d:
        R(d, 80, 216, 83, 222, ROJO)                # termo y mate
        R(d, 80, 215, 83, 215, C3)
        R(d, 86, 219, 88, 222, M2)
        d.point((89, 217), fill=C3)
        R(d, 114, 196, 121, 200, C2)                # bizcochitos en un plato
        R(d, 115, 197, 116, 198, NAR)
        R(d, 118, 198, 119, 199, A1)
        mochila(d, 122, 230, TONOS_MOCHILA[2])
        mochila(d, 70, 204, TONOS_MOCHILA[3])

    # --- la fachada: ventanas con postigos, puertas, cartelera, faroles
    for cx in (120, 360):
        ventana(img, cx - 14, 30, cx + 13, 53, arboles=False)
        with trazo(img) as d:
            for sx in (cx - 21, cx + 15):
                caja(d, sx, 30, sx + 5, 53, V2, V3, V1)
                for yy in range(33, 53, 3):
                    R(d, sx + 1, yy, sx + 4, yy, V1)
            R(d, cx - 16, 58, cx + 15, 62, BARRO)
            R(d, cx - 16, 58, cx + 15, 58, M4)
            R(d, cx - 16, 62, cx + 15, 62, BARRO2)
        Rz = random.Random(cx)
        cu.cantero(img, Rz, cx - 14, cx + 13, 56, 57, "baja", densidad=1.4)
    for cx, nombre, tonos in PUERTAS:
        patio_puerta(img, cx, nombre, tonos)
    with trazo(img) as d:
        toldo(d, 274, 44, 325, 5, h("#4f9a8e"), C1, h("#2f6f6a"))
    # cartelera llena de papeles: bloque (236, 60) de 36x24
    corcho(img, 218, 36, 253, 59, semilla=9, rifa=True)
    d = ImageDraw.Draw(img)
    for px, py, w, alto_p, col in ((221, 39, 6, 8, R3), (229, 38, 8, 6, A2), (239, 39, 6, 9, cu.CELE[2]),
                                   (247, 38, 5, 7, V3), (222, 49, 7, 8, C1), (231, 47, 6, 10, cu.LILA[2]),
                                   (239, 50, 8, 7, h("#f7c07e")), (248, 47, 4, 10, C1)):
        R(d, px, py, px + w - 1, py + alto_p - 1, col)
        R(d, px + w - 1, py + 1, px + w - 1, py + alto_p - 1, mezclar(col, M2, 0.3))
        for ly in range(py + 2, py + alto_p - 1, 2):
            R(d, px + 1, ly, px + w - 3, ly, mezclar(col, M1, 0.4))
        d.point((px + w // 2, py), fill=R1 if col != R3 else A1)
    R(d, 229, 38, 236, 43, A1)                      # el volante de las rifas, amarillo
    R(d, 231, 40, 234, 40, M1)
    for k in range(4):
        d.point((229 + k * 2, 44), fill=A1)
    # faroles con su resplandor
    for fx in (34, 100, 144, 206, 266, 336):
        halo(img, fx + 2, 26, 9, h("#fff0b0"), 0.3)
        with trazo(img) as d:
            R(d, fx, 21, fx + 4, 22, M1)
            R(d, fx + 2, 19, fx + 2, 20, M1)
            R(d, fx + 1, 23, fx + 3, 28, A3)
            R(d, fx, 29, fx + 4, 29, M1)
            d.point((fx + 2, 25), fill=C1)
    banderines(img, 16, [A1, R2, C1, cu.CELE[2], V3, h("#f7c07e")], paso=10, caida=2)
    # trepadoras: santa rita en la esquina izquierda y sobre la puerta de la biblioteca; hiedra a la derecha
    enredadera(img, [(4, 84, 6), (6, 72, 7), (4, 60, 6), (8, 48, 7), (5, 36, 6), (12, 26, 7), (22, 20, 6),
                     (32, 17, 4)], cu.VERDE, cu.MAGE, 3, 26)
    enredadera(img, [(196, 52, 4), (198, 42, 5), (193, 33, 5), (184, 28, 5), (172, 26, 4), (160, 27, 5),
                     (150, 30, 4)], cu.VERDE, cu.LILA, 6, 18)
    enredadera(img, [(476, 80, 6), (474, 66, 6), (477, 52, 7), (472, 40, 6), (476, 28, 6), (468, 20, 5)],
               cu.VERDE_J, cu.BLAN, 7, 12)
    # bebedero: bloque (356, 100) de 12x16
    with trazo(img) as d:
        caja(d, 353, 91, 359, 99, C2, C1, C3)
        R(d, 352, 98, 360, 99, C3)
        caja(d, 350, 86, 362, 90, C2, C1, C3)
        R(d, 352, 87, 360, 88, h("#bfe0e6"))
        R(d, 360, 83, 361, 85, VIOLETA)
        P(d, [(359, 83), (358, 82), (357, 82), (356, 83), (355, 84), (355, 85), (355, 86)], h("#e8f6f8"))
    oscurecer(img, mrect(352, 101, 364, 102))
    # el kiosco de fotocopias: bloque (414, 100) de 54x44
    kx0, kx1, ky0, ky1 = 387, 440, 56, 99
    with trazo(img) as d:
        caja(d, kx0, ky0 + 10, kx1, ky1, h("#f6d9a0"), A3, A0)
        R(d, kx0 + 4, ky0 + 20, kx1 - 4, ky0 + 31, M1)
        caja(d, kx0 + 8, ky0 + 22, kx0 + 26, ky0 + 31, C2, C1, C3)
        R(d, kx0 + 10, ky0 + 24, kx0 + 20, ky0 + 25, VIOLETA)
        d.point((kx0 + 23, ky0 + 24), fill=V2)
        d.point((kx0 + 23, ky0 + 26), fill=A1)
        R(d, kx0 + 12, ky0 + 28, kx0 + 22, ky0 + 28, C3)
        R(d, kx0 + 30, ky0 + 25, kx0 + 40, ky0 + 31, C1)
        R(d, kx0 + 30, ky0 + 27, kx0 + 40, ky0 + 27, C3)
        R(d, kx0 + 30, ky0 + 29, kx0 + 40, ky0 + 29, C3)
        R(d, kx0 + 42, ky0 + 23, kx0 + 46, ky0 + 31, A2)
        R(d, kx0 + 42, ky0 + 26, kx0 + 46, ky0 + 26, R3)
        R(d, kx0 - 1, ky0 + 32, kx1 + 1, ky0 + 34, M4)
        R(d, kx0 - 1, ky0 + 35, kx1 + 1, ky0 + 35, M2)
        for x in range(kx0 + 6, kx1 - 2, 7):
            R(d, x, ky0 + 37, x, ky1 - 1, h("#e8c078"))
        R(d, kx0 + 6, ky0 + 37, kx0 + 14, ky1 - 2, C1)
        R(d, kx0 + 8, ky0 + 39, kx0 + 12, ky0 + 39, C3)
        R(d, kx0 + 18, ky0 + 38, kx0 + 25, ky1 - 2, R3)
        R(d, kx1 - 16, ky0 + 37, kx1 - 8, ky1 - 2, A2)
        R(d, kx1 - 14, ky0 + 39, kx1 - 10, ky0 + 39, A0)
        caja(d, kx0 + 4, ky0 + 10, kx1 - 4, ky0 + 19, C1, None, C3)
        texto(d, kx0 + 8, ky0 + 12, "FOTOCOPIAS", M1)
    with trazo(img) as d:
        toldo(d, kx0 - 3, ky0, kx1 + 3, 8)
    oscurecer(img, mrect(kx0 + 2, 101, kx1 + 3, 102))
    bici(img, 449, 101, A1)
    bici(img, 456, 104, R2) if False else None
    # canteros al pie de la pared, entre las puertas
    Rz = random.Random(14)
    for a, b in ((10, 42), (98, 145), (200, 272), (328, 346)):
        cu.cantero(img, Rz, a, b, 99, 102, "media" if b - a > 30 else "baja", densidad=1.1)
    Rm = random.Random(15)
    cu.maceta(img, 46, 102, Rm, cu.AMAR, grande=True)
    cu.maceta(img, 326, 102, Rm, cu.CORAL, grande=True)
    cu.maceta(img, 372, 102, Rm, cu.BLAN, planta="jazmin")

    # --- el banco de plaza: respaldo al fondo, asiento en capa
    x0, y0, x1, y1 = BANCO
    with trazo(img) as d:
        for px in (x0 + 3, x1 - 5):
            R(d, px, y0 - 16, px + 2, y0 - 3, h("#3f6b4a"))
        caja(d, x0, y0 - 16, x1, y0 - 13, M4, h("#f3c795"), M3)
        caja(d, x0, y0 - 11, x1, y0 - 8, M4, h("#f3c795"), M3)
    oscurecer(img, mrect(x0 + 3, y1 + 1, x1 + 4, y1 + 3))
    # --- canteros redondos y sombra moteada de los aromos
    n = ruido(4, 77)
    for bx, by in ARBOLES:
        oscurecer(img, melipse(bx + 16, by + 3, 36, 13) & (n > 0.36) & zona_piso)
        oscurecer(img, melipse(bx + 12, by + 3, 22, 8) & (n > 0.3) & zona_piso)
        with trazo(img) as d:
            d.ellipse([bx - 12, by - 6, bx + 12, by + 4], fill=C2)
            d.ellipse([bx - 10, by - 5, bx + 10, by + 3], fill=h("#b9824e"))
        d = ImageDraw.Draw(img)
        d.arc([bx - 12, by - 6, bx + 12, by + 4], 20, 160, fill=C3)
        cu.sello(img, bx - 7, by - 1, cu.S_CRUZ, cu.BLAN[1:])
        cu.sello(img, bx + 7, by, cu.S_CRUZ, cu.LILA[1:])
    d = ImageDraw.Draw(img)
    for _ in range(90):                       # florcitas amarillas caídas
        bx, by = ARBOLES[azar.randrange(2)]
        fx, fy = bx + round(azar.gauss(8, 20)), by + round(azar.gauss(2, 9))
        if 0 <= fx < ANCHO - 1 and 104 < fy < 262:
            d.point((fx, fy), fill=A1)
            if azar.random() < 0.5:
                d.point((fx + 1, fy), fill=A2)
    # --- borde de flores de este lado (con la entrada en el medio) y a los costados
    Rz = random.Random(19)
    for a, b in ((0, 208), (272, ANCHO)):
        info = cu.manchon(img, [(x, 266 + (x % 3), 7, 6) for x in range(a, b + 1, 8)], cu.VERDE, CONT_V,
                          grano=0.3, sem=a)
        cu.cantero(img, Rz, a + 2, b - 2, 262, 268, "frente", relleno=False)
    cu.cantero(img, Rz, 464, ANCHO, 216, 256, "media", densidad=0.8)
    cu.cantero(img, Rz, 0, 14, 110, 176, "media", densidad=0.8)
    with trazo(img) as d:                     # farol de pie junto a la entrada
        R(d, 275, 232, 276, 258, M1)
        R(d, 273, 257, 278, 258, M1)
        R(d, 273, 226, 278, 231, A3)
        R(d, 272, 225, 279, 225, M1)
        d.point((275, 228), fill=C1)
    capas = []
    arbol = None
    for i, (bx, by) in enumerate(ARBOLES):
        completo = patio_arbol(bx if bx < 440 else 240, by)
        arbol = recorte_fijo(completo, ((bx if bx < 440 else 240) - 24, by - 58), (49, 59))
        capas.append((f"patio_arbol_{i + 1}", arbol, (bx - 24, by - 58), by))
    asiento = recorte_fijo(patio_banco_asiento(), (299, 232), (62, 14))
    capas.append(("patio_banco_asiento", asiento, (299, 232), BANCO[3]))
    return img, capas, {"patio_arbol": arbol, "patio_banco_asiento": asiento, "patio_paloma": patio_paloma()}


# =================================================================================
#  BUFFET  --  "cafetería retro": coral y turquesa, damero rojo, vapor y cosas ricas
# =================================================================================
BUFFET_PISO = 120
MOSTRADOR = (90, 102, 389, 127)          # bloque (240, 128) de 300x26
VITRINA = (305, 112, 354, 125)           # bloque (330, 126) de 50x14
MESAS_BUFFET = [(100, 210), (380, 214)]  # bloques de 40x14
HELADERA = (370, 30, 419, 113)
PRECIOS = (150, 40, 239, 95)
TUR = [h("#2f6f6a"), h("#4f9a8e"), h("#8cc8b4"), h("#d6ecd8")]


def medialuna(d, x, y):
    R(d, x + 1, y, x + 4, y, NAR)
    R(d, x, y + 1, x + 5, y + 1, A1)
    d.point((x, y + 2), fill=NAR)
    d.point((x + 5, y + 2), fill=NAR)
    d.point((x + 2, y), fill=A2)


def vapor(img, x, y, n=3):
    d = ImageDraw.Draw(img)
    for k in range(n):
        yy = y - k * 4
        dx = (1, -1, 0)[k % 3]
        P(d, [(x + dx, yy), (x + dx + 1, yy - 1), (x + dx, yy - 2)], C1)
        d.point((x + dx + 1, yy - 3), fill=mezclar(C1, R3, 0.4))


def buffet_mostrador():
    """El mostrador entero (tapa al del buffet de la cintura para abajo), con la vitrina de medialunas."""
    x0, y0, x1, y1 = MOSTRADOR
    yt = 94
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, yt, x1, yt + 15, C2, C1, C3)
    for x in range(x0 + 10, x1, 23):                      # vetas de mármol
        d.line([(x, yt + 3), (x + 5, yt + 6), (x + 9, yt + 5)], fill=h("#e9d8bd"))
    R(d, x0, yt + 16, x1, yt + 16, A1)
    R(d, x0, yt + 17, x1, yt + 17, A0)
    caja(d, x0 + 1, yt + 18, x1 - 1, y1, TUR[1], TUR[2], TUR[0])
    for x in range(x0 + 5, x1 - 20, 25):
        if not VITRINA[0] - 24 < x < VITRINA[2]:
            caja(d, x, yt + 21, x + 20, y1 - 3, TUR[1], TUR[0], TUR[2])
            P(d, [(x + 10, yt + 24), (x + 9, yt + 25), (x + 11, yt + 25), (x + 10, yt + 26)], TUR[2])
    R(d, x0 + 1, y1 - 1, x1 - 1, y1, TUR[0])
    c = contornear(c)
    vx0, vy0, vx1, vy1 = VITRINA
    o = capa()
    do = ImageDraw.Draw(o)
    caja(do, vx0, yt + 8, vx1, vy1, A1, A2, A0)
    R(do, vx0 + 2, yt + 10, vx1 - 2, vy1 - 2, A3)
    R(do, vx0 + 2, yt + 10, vx1 - 2, yt + 10, C1)
    for ey in (yt + 19, vy1 - 2):
        R(do, vx0 + 2, ey, vx1 - 2, ey, C3)
        for mx in range(vx0 + 4, vx1 - 8, 8):
            medialuna(do, mx, ey - 3)
    for k in range(4):
        do.point((vx0 + 4 + k, yt + 15 - k), fill=C1)
        do.point((vx0 + 7 + k, yt + 15 - k), fill=C1)
    pegar(c, contornear(o))
    o = capa()
    do = ImageDraw.Draw(o)
    # caja registradora antigua
    caja(do, 266, yt - 5, 284, yt + 6, R2, R3, R1)
    R(do, 269, yt - 3, 279, yt - 1, A3)
    for kx in range(269, 282, 3):
        do.point((kx, yt + 2), fill=C1)
        do.point((kx, yt + 4), fill=C1)
    R(do, 285, yt - 2, 286, yt + 1, A1)
    # las Cocas cerradas, en fila
    for i, bx in enumerate(range(98, 150, 5)):
        by = yt + 6 + (i % 2) * 3
        R(do, bx, by - 9, bx + 2, by, M1)
        R(do, bx, by - 5, bx + 2, by - 4, ROJO)
        R(do, bx + 1, by - 11, bx + 1, by - 10, M1)
        do.point((bx + 1, by - 12), fill=A1)
        do.point((bx, by - 8), fill=M3)
    # servilletero, frasco de alfajores, torta bajo campana
    caja(do, 160, yt + 2, 166, yt + 8, A1, A2, A0)
    R(do, 161, yt, 165, yt + 1, C1)
    caja(do, 172, yt - 2, 181, yt + 8, VIDRIO, C1, C3)
    R(do, 172, yt - 4, 181, yt - 3, R2)
    for k, (ax, ay) in enumerate(((174, yt + 5), (178, yt + 5), (176, yt + 2), (174, yt), (179, yt))):
        R(do, ax, ay, ax + 2, ay + 1, (M2, M3, C2)[k % 3])
    R(do, 194, yt + 7, 214, yt + 8, C3)
    do.ellipse([196, yt - 5, 212, yt + 9], fill=VIDRIO)
    R(do, 199, yt + 1, 209, yt + 6, A1)
    R(do, 199, yt + 3, 209, yt + 3, M2)
    R(do, 199, yt, 209, yt, C1)
    do.point((204, yt - 1), fill=ROJO)
    do.point((201, yt - 1), fill=ROJO)
    do.point((207, yt - 1), fill=ROJO)
    do.point((199, yt - 2), fill=C1)
    R(do, 203, yt - 6, 205, yt - 6, A0)
    # frutera
    R(do, 290, yt + 4, 300, yt + 7, TUR[2])
    R(do, 290, yt + 7, 300, yt + 7, TUR[1])
    for fx, col in ((291, NAR), (295, A1), (298, ROJO), (293, ROJO)):
        bola(do, fx + 1, yt + 2 - (fx % 2), 2, col)
    # florero en la punta derecha
    R(do, 372, yt + 1, 376, yt + 7, TUR[2])
    R(do, 372, yt + 1, 372, yt + 7, TUR[3])
    for fx, fy in ((371, yt - 3), (375, yt - 5), (378, yt - 2)):
        P(do, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], A1)
        do.point((fx, fy), fill=A3)
        do.point((fx, fy + 2), fill=V2)
    # bandeja con sándwiches de miga
    R(do, 360, yt + 9, 370, yt + 10, C3) if False else None
    R(do, 222, yt + 6, 236, yt + 8, C3)
    for sx in (223, 228, 233):
        do.polygon([(sx, yt + 6), (sx + 3, yt + 6), (sx, yt + 2)], fill=C1)
        do.point((sx + 1, yt + 5), fill=R2)
    pegar(c, contornear(o))
    return c


def buffet_mesa(mx, my):
    """Mesa redonda con mantel a cuadros y dos banquitos (bloque de 40x14 con base en my)."""
    c = capa()
    d = ImageDraw.Draw(c)
    for bx in (mx - 15, mx + 8):
        R(d, bx, my - 7, bx + 7, my - 5, TUR[1])
        R(d, bx, my - 7, bx + 7, my - 7, TUR[2])
        R(d, bx + 1, my - 4, bx + 1, my - 1, M2)
        R(d, bx + 6, my - 4, bx + 6, my - 1, M2)
    R(d, mx - 1, my - 10, mx + 1, my - 1, M2)
    R(d, mx - 4, my - 1, mx + 4, my - 1, M2)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    d.ellipse([mx - 20, my - 22, mx + 19, my - 9], fill=R1)
    d.ellipse([mx - 20, my - 25, mx + 19, my - 11], fill=C1)
    a = np.array(o)
    yy, xx = np.mgrid[0:ALTO, 0:ANCHO]
    arriba = (a[..., 3] > 0) & ((a[..., :3] == np.array(C1[:3])).all(-1))
    a[arriba & (((xx // 3) + (yy // 3)) % 2 == 0)] = R2
    a[arriba & ((xx // 3) % 2 == 0) & ((yy // 3) % 2 == 1)] = R3
    o = Image.fromarray(a)
    d = ImageDraw.Draw(o)
    R(d, mx - 2, my - 21, mx + 1, my - 17, TUR[2])
    d.point((mx - 1, my - 23), fill=A1)
    d.point((mx, my - 24), fill=A2)
    d.point((mx - 2, my - 24), fill=A1)
    R(d, mx + 6, my - 20, mx + 9, my - 17, C1)          # una taza
    d.point((mx + 10, my - 19), fill=C3)
    R(d, mx + 7, my - 20, mx + 8, my - 20, M2)
    R(d, mx - 12, my - 19, mx - 7, my - 17, C2)         # un platito con medialuna
    medialuna(d, mx - 12, my - 20)
    pegar(c, contornear(o))
    return c


def cuadrito(img, x0, y0, x1, y1, tema):
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, A1, A2, A0)
        R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C1)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if tema == "taza":
            R(d, cx - 3, cy - 1, cx + 2, cy + 3, R2)
            R(d, cx + 3, cy, cx + 4, cy + 2, R2)
            P(d, [(cx - 1, cy - 4), (cx, cy - 5), (cx - 1, cy - 6)], C3)
        elif tema == "limon":
            bola(d, cx, cy, 4, A1)
            bola(d, cx - 1, cy - 1, 2, A2)
            d.point((cx + 3, cy - 4), fill=V2)
        else:
            R(d, x0 + 2, cy + 2, x1 - 2, y1 - 2, TUR[2])
            bola(d, cx + 2, cy - 2, 3, NAR)


def armar_buffet():
    img = capa()
    pared = h("#f7bfa0")
    pared_lisa(img, BUFFET_PISO - 1, pared)
    d = ImageDraw.Draw(img)
    for x in range(0, ANCHO, 12):                      # rayas finitas de empapelado
        R(d, x, 4, x + 1, 75, h("#f9cbb0"))
    variar(img, mrect(0, 4, ANCHO - 1, 75), 18, 2, 0.07, C1, h("#b85a4a"))
    d = ImageDraw.Draw(img)
    # azulejos turquesa y crema, con guarda
    for j, y in enumerate(range(80, 114, 6)):
        for i, x in enumerate(range(0, ANCHO, 6)):
            col = TUR[2] if (i + j) % 2 else C1
            R(d, x, y, x + 5, y + 5, col)
            R(d, x, y, x + 4, y, mezclar(col, C1, 0.5))
            R(d, x + 5, y, x + 5, y + 5, mezclar(col, TUR[0], 0.25))
    R(d, 0, 76, ANCHO - 1, 76, C1)
    R(d, 0, 77, ANCHO - 1, 79, TUR[1])
    for x in range(2, ANCHO, 6):
        d.point((x, 78), fill=A2)
    zocalo(img, 114, 119)
    piso_baldosas(img, BUFFET_PISO, ALTO - 1, 16, h("#fbeed2"), h("#d9695a"), None, damero=True)
    d = ImageDraw.Draw(img)
    for j, y in enumerate(range(BUFFET_PISO, ALTO, 16)):
        for i, x in enumerate(range(0, ANCHO, 16)):
            col = h("#e98778") if (i + j) % 2 else C1
            R(d, x, y, x + 14, y, col)
            R(d, x, y, x, y + 14, col)
            osc = h("#b9503f") if (i + j) % 2 else h("#e6d2b0")
            R(d, x + 15, y, x + 15, y + 15, osc)
            R(d, x, y + 15, x + 15, y + 15, osc)
    variar(img, mrect(0, BUFFET_PISO, ANCHO - 1, ALTO - 1), 24, 6, 0.08, C1, h("#8f4a3a"))
    oscurecer(img, mrect(0, BUFFET_PISO, ANCHO - 1, BUFFET_PISO + 1), (0.8, 0.74, 0.8))
    # ventanal a la izquierda con cenefa roja, y su luz
    ventanal(img, 16, 18, 72, 66, sem=7, cenefa=R2)
    luz = luz_piso(img, 30, 86, 126, 196, corr=70, t=0.42, sem=3)
    motas(img, luz, 40, C1, 3)
    aclarar(img, mpoli([(20, 70), (70, 70), (84, 112), (34, 112)]), SOL, 0.3)
    azar = random.Random(50)
    cu.maceta(img, 26, 66, azar, cu.ROJO)
    cu.maceta(img, 62, 66, azar, cu.AMAR)
    banderines(img, 6, [R2, C1, TUR[2], A1, TUR[1], R3], paso=10, caida=2)
    # cuadritos
    cuadrito(img, 88, 24, 104, 42, "taza")
    cuadrito(img, 110, 30, 124, 46, "limon")
    cuadrito(img, 92, 48, 108, 62, "sol")
    cuadrito(img, 128, 18, 140, 30, "limon")
    # la pizarra de precios
    x0, y0, x1, y1 = PRECIOS
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, M3, M4, M2)
        R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, PIZ)
        R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 3, PIZ3)
        texto(d, x0 + 37, y0 + 7, "MENU", A2)
        R(d, x0 + 28, y0 + 14, x1 - 28, y0 + 14, A2)
        P(d, [(x0 + 26, y0 + 14), (x1 - 26, y0 + 14)], R3)
        for i in range(5):
            yy = y0 + 19 + i * 7
            R(d, x0 + 8, yy, x0 + 38 - (i % 2) * 9, yy, C1)
            for px in range(x0 + 42 - (i % 2) * 9, x1 - 24, 3):
                d.point((px, yy), fill=PIZ2)
            R(d, x1 - 21, yy, x1 - 12, yy, (A2, R3, TUR[2], A2, R3)[i])
        medialuna(d, x1 - 16, y0 + 6)
        R(d, x0 + 8, y0 + 7, x0 + 12, y0 + 11, R3)      # una tacita dibujada
        d.point((x0 + 13, y0 + 9), fill=R3)
    aclarar(img, melipse(x0 + 60, y0 + 40, 26, 10) & (ruido(4, 9) > 0.5), C1, 0.08)
    # repisas con tazas, frascos, botellas y la cafetera (con vapor)
    with trazo(img) as d:
        for ry, a, b in ((63, 250, 358), (35, 250, 312)):
            R(d, a, ry, b, ry + 1, M4)
            R(d, a, ry + 2, b, ry + 2, M2)
            R(d, a + 4, ry + 3, a + 5, ry + 6, M2)
            R(d, b - 5, ry + 3, b - 4, ry + 6, M2)
        for i, tx in enumerate(range(254, 296, 8)):
            R(d, tx, 58, tx + 4, 62, (C1, TUR[2], R3, C1, A1, TUR[1])[i])
            d.point((tx + 5, 60), fill=C3)
            R(d, tx, 58, tx + 4, 58, C1)
        for i, fx in enumerate((302, 311, 320)):
            caja(d, fx, 50, fx + 6, 62, (A2, R3, TUR[2])[i], C1, (A0, R2, TUR[1])[i])
            R(d, fx, 49, fx + 6, 49, M2)
        caja(d, 334, 42, 352, 62, R2, R3, R1)           # cafetera
        R(d, 337, 52, 349, 59, OSC)
        R(d, 341, 55, 345, 59, C1)
        R(d, 337, 45, 339, 47, A1)
        R(d, 342, 45, 344, 47, A3)
        R(d, 336, 40, 350, 41, R1)
        for i, px in enumerate(range(254, 308, 9)):
            col = (V2, A1, R2, M3, TUR[1], NAR)[i]
            R(d, px, 25, px + 5, 34, col)
            R(d, px + 2, 21, px + 3, 24, col)
            R(d, px, 28, px + 5, 30, C1)
            R(d, px, 25, px, 34, mezclar(col, C1, 0.45))
    vapor(img, 343, 37, 4)
    vapor(img, 348, 35, 3)
    reloj(img, 330, 24)
    # la heladera roja con las cuarenta Cocas cerradas
    x0, y0, x1, y1 = HELADERA
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, ROJO, R2, R1)
        R(d, x0 + 3, y0 + 2, x1 - 3, y0 + 9, C1)
        R(d, x0 + 10, y0 + 5, x1 - 10, y0 + 6, ROJO)
        R(d, x0 + 14, y0 + 4, x1 - 14, y0 + 7, ROJO)
        R(d, x0 + 4, y0 + 12, x1 - 4, y1 - 8, VIDRIO)
        R(d, x0 + 4, y0 + 12, x1 - 4, y0 + 13, A3)
        for fy in range(y0 + 14, y1 - 18, 12):
            R(d, x0 + 4, fy + 10, x1 - 4, fy + 10, C3)
            for bx in range(x0 + 6, x1 - 6, 5):
                R(d, bx, fy + 2, bx + 2, fy + 9, M1)
                R(d, bx, fy + 5, bx + 2, fy + 6, ROJO)
                d.point((bx + 1, fy + 1), fill=A1)
                d.point((bx + 1, fy), fill=M1)
                d.point((bx, fy + 3), fill=M3)
        for k in range(6):
            d.point((x0 + 7 + k, y0 + 24 - k), fill=C1)
            d.point((x0 + 10 + k, y0 + 24 - k), fill=C1)
        R(d, x1 - 6, y0 + 40, x1 - 5, y0 + 56, C2)
        R(d, x0 + 4, y1 - 5, x1 - 4, y1 - 3, R1)
        for gx in range(x0 + 8, x1 - 6, 4):
            d.point((gx, y1 - 4), fill=OSC)
    oscurecer(img, mrect(x1 + 2, y0 + 3, x1 + 4, y1), (0.86, 0.78, 0.84))
    # lámparas colgantes, con su cono de luz en la pared y su charco de luz en el piso
    for lx in (130, 240, 350):
        aclarar(img, mpoli([(lx - 5, 21), (lx + 5, 21), (lx + 26, 76), (lx - 26, 76)]) & ~mrect(*PRECIOS)
                & ~mrect(*HELADERA), h("#fff0b0"), 0.14)
        aclarar(img, melipse(lx, 158, 40, 14), h("#fff0b0"), 0.12)
        aclarar(img, melipse(lx, 158, 24, 8), h("#fff0b0"), 0.12)
        with trazo(img) as d:
            R(d, lx, 4, lx, 12, M1)
            d.polygon([(lx - 6, 19), (lx + 6, 19), (lx + 3, 13), (lx - 3, 13)], fill=TUR[1])
            R(d, lx - 2, 13, lx, 14, TUR[2])
            R(d, lx - 5, 19, lx + 5, 19, TUR[0])
            R(d, lx - 2, 20, lx + 2, 21, A3)
    planta(img, 464, 126)
    planta(img, 12, 126, cu.VERDE)
    # cajones de Coca apilados (fuera de la zona caminable, a la derecha) y pizarrón "HOY" a la izquierda
    for cy in (176, 164, 152):
        with trazo(img) as d:
            caja(d, 455, cy, 477, cy + 11, ROJO, R2, R1)
            R(d, 457, cy + 5, 475, cy + 6, C1)
            for bx in range(457, 476, 4):
                R(d, bx, cy - 3, bx + 1, cy, M1)
                d.point((bx, cy - 4), fill=A1)
    oscurecer(img, mrect(456, 189, 479, 190))
    with trazo(img) as d:
        d.polygon([(4, 254), (8, 230), (20, 230), (24, 254)], fill=M3)
        R(d, 9, 233, 19, 250, PIZ)
        texto(d, 9, 235, "HOY", A2)
        medialuna(d, 11, 243)
        d.point((14, 247), fill=R3)
    oscurecer(img, mrect(6, 255, 27, 256))
    # sombras del mostrador y de las mesas
    oscurecer(img, mrect(MOSTRADOR[0] + 3, MOSTRADOR[3] + 1, MOSTRADOR[2] + 3, MOSTRADOR[3] + 3))
    for mx, my in MESAS_BUFFET:
        oscurecer(img, melipse(mx + 3, my, 20, 4))
    frente(img, umbral=TUR[3])
    capas = []
    most = recorte_fijo(buffet_mostrador(), (89, 87), (302, 42))
    capas.append(("buffet_mostrador", most, (89, 87), MOSTRADOR[3] + 1))
    sueltos = {"buffet_mostrador": most}
    for i, (mx, my) in enumerate(MESAS_BUFFET):
        mesa = recorte_fijo(buffet_mesa(mx, my), (mx - 21, my - 26), (42, 27))
        capas.append((f"buffet_mesa (mesa {i})", mesa, (mx - 21, my - 26), my))
        sueltos["buffet_mesa"] = mesa
    return img, capas, sueltos


# =================================================================================
#  BIBLIOTECA  --  "madera oscura y lámparas verdes": estantes hasta el techo, alfombra bordó, polvo en la luz
# =================================================================================
BIBLIO_PISO = 100
ESTANTES = list(range(16, 460, 64))            # 7 estantes de 56 de ancho
BAJOS = (80, 336)                              # estos dos son bajos: arriba tienen una ventana en arco
MESAS_BIBLIO = [(155, 164), (300, 210)]        # bloques de 120x14
ESCRITORIO_B = (387, 110, 432, 123)            # bloque (410, 124) de 46x14
MO = [h("#4a2f2a"), h("#6b3e2e"), h("#8a5238"), h("#a8683e"), h("#c98552")]   # madera oscura
BORDO = [h("#7a2f3a"), h("#9c3f48"), h("#b8525a"), h("#d07a78")]
LOMOS = [h(c) for c in ("#a8434a", "#e07a7a", "#f2c14e", "#f7d97e", "#6f9a5a", "#3f6b4a", "#c98552",
                        "#8a87b8", "#4b4e7a", "#f3e6cf", "#e8913a", "#d49a2e", "#4f9a8e", "#b8507c",
                        "#7c62a8", "#cf4a4a", "#8cc8b4", "#fff8e8")]


def estante(img, x, azar, y_arriba=8):
    filas = list(range(79, y_arriba, -17))
    with trazo(img) as d:
        caja(d, x, y_arriba, x + 55, 95, MO[2], MO[3], MO[1])
        R(d, x - 1, y_arriba - 2, x + 56, y_arriba - 1, MO[4])
        R(d, x - 1, y_arriba - 2, x + 56, y_arriba - 2, h("#e8b07a"))
        for y0 in filas:
            R(d, x + 2, y0 - 1, x + 53, y0 + 13, MO[0])
            bx = x + 3
            while bx < x + 52:
                ancho = min(azar.randrange(2, 6), x + 53 - bx)
                alto = azar.randrange(9, 14)
                col = LOMOS[azar.randrange(len(LOMOS))]
                r = azar.random()
                if r < 0.07 and bx < x + 40:                 # libros acostados
                    for k in range(azar.randrange(2, 4)):
                        cc = LOMOS[azar.randrange(len(LOMOS))]
                        R(d, bx, y0 + 11 - k * 3, bx + 9, y0 + 13 - k * 3, cc)
                        R(d, bx, y0 + 13 - k * 3, bx + 9, y0 + 13 - k * 3, mezclar(cc, OSC, 0.3))
                        d.point((bx + 2, y0 + 12 - k * 3), fill=mezclar(cc, C1, 0.5))
                    bx += 11
                    continue
                if r < 0.11 and bx < x + 44:                 # un hueco con un adorno
                    tipo = azar.randrange(3)
                    if tipo == 0:
                        bola(d, bx + 3, y0 + 10, 3, A1)
                        d.point((bx + 2, y0 + 9), fill=A3)
                    elif tipo == 1:
                        R(d, bx + 1, y0 + 9, bx + 5, y0 + 13, BARRO)
                        bola(d, bx + 3, y0 + 6, 3, V2)
                        d.point((bx + 2, y0 + 5), fill=V3)
                    else:
                        R(d, bx + 1, y0 + 6, bx + 6, y0 + 13, C2)
                        R(d, bx + 2, y0 + 7, bx + 5, y0 + 10, R3)
                    bx += 8
                    continue
                inclinado = r > 0.95
                R(d, bx, y0 + 14 - alto, bx + ancho - 1, y0 + 13, col)
                R(d, bx, y0 + 14 - alto, bx, y0 + 13, mezclar(col, C1, 0.35))
                if ancho > 2:
                    R(d, bx + 1, y0 + 17 - alto, bx + ancho - 1, y0 + 17 - alto, mezclar(col, A3, 0.6))
                    if ancho > 3 and alto > 10:
                        R(d, bx + 1, y0 + 10, bx + ancho - 1, y0 + 10, mezclar(col, OSC, 0.35))
                if inclinado:
                    d.point((bx + ancho, y0 + 14 - alto), fill=col)
                bx += ancho
            R(d, x + 2, y0 + 14, x + 53, y0 + 15, MO[3])
            R(d, x + 2, y0 + 14, x + 53, y0 + 14, MO[4])
            oscurecer_fila = (x + 2, y0 - 1, x + 53, y0)
    # sombra del estante de arriba sobre cada fila de libros
    for y0 in filas:
        oscurecer(img, mrect(x + 2, y0 - 1, x + 53, y0 + 1), (0.72, 0.68, 0.74))


def ventana_arco(img, x0, y0, x1, y1):
    cx, r = (x0 + x1) // 2, (x1 - x0) // 2
    with trazo(img) as d:
        d.ellipse([x0, y0, x1, y0 + 2 * r], fill=MO[3])
        R(d, x0, y0 + r, x1, y1, MO[3])
        d.ellipse([x0 + 3, y0 + 3, x1 - 3, y0 + 2 * r - 3], fill=CIELO1)
        R(d, x0 + 3, y0 + r, x1 - 3, y1 - 3, CIELO2)
        R(d, x0 + 3, y0 + r + 6, x1 - 3, y1 - 3, A3)
        R(d, x0 + 6, y0 + 9, x0 + 14, y0 + 9, C1)
        R(d, cx, y0 + 3, cx, y1 - 3, MO[3])
        R(d, x0 + 3, y0 + r, x1 - 3, y0 + r, MO[3])
        d.line([(cx, y0 + r), (x0 + 6, y0 + 6)], fill=MO[3])
        d.line([(cx, y0 + r), (x1 - 6, y0 + 6)], fill=MO[3])
        R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 2, MO[4])


def lampara_verde(d, x, y):
    """Lámpara de biblioteca de pantalla verde; (x, y) = centro del pie."""
    R(d, x - 3, y, x + 2, y + 1, A0)
    R(d, x - 1, y - 6, x, y - 1, A1)
    R(d, x - 6, y - 10, x + 5, y - 7, V1)
    R(d, x - 5, y - 11, x + 4, y - 11, V2)
    R(d, x - 5, y - 10, x - 1, y - 9, V2)
    d.point((x - 4, y - 10), fill=V3)
    R(d, x - 5, y - 6, x + 4, y - 6, A3)


def biblio_mesa(mx, my, k):
    """Mesa larga de lectura (bloque de 120x14 con base en my); los que leen quedan atrás."""
    x0, x1 = mx - 60, mx + 59
    yt = my - 18
    c = capa()
    d = ImageDraw.Draw(c)
    for px in (x0 + 2, x1 - 5):
        R(d, px, yt + 11, px + 3, my - 1, MO[1])
        R(d, px, yt + 11, px, my - 1, MO[3])
        R(d, px - 1, my - 2, px + 4, my - 1, MO[1])
    R(d, x0 + 6, my - 6, x1 - 6, my - 5, MO[1])
    caja(d, x0, yt, x1, yt + 7, MO[3], MO[4], MO[2])
    R(d, x0 + 6, yt + 2, x1 - 6, yt + 5, h("#3f6b4a"))        # paño verde de la mesa
    R(d, x0 + 6, yt + 2, x1 - 6, yt + 2, V2)
    R(d, mx - 14, yt + 2, mx + 13, yt + 5, V2)                 # charco de luz de la lámpara
    R(d, mx - 8, yt + 3, mx + 7, yt + 5, V3)
    R(d, x0, yt + 8, x1, yt + 10, MO[2])
    R(d, x0, yt + 10, x1, yt + 10, MO[1])
    for x in range(x0 + 12, x1 - 8, 24):
        d.point((x, yt + 9), fill=A1)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    lampara_verde(d, mx, yt + 1)
    if k == 0:
        R(d, x0 + 4, yt - 1, x0 + 14, yt + 1, R2)
        R(d, x0 + 5, yt - 4, x0 + 13, yt - 2, TUR[1])
        R(d, x0 + 4, yt + 2, x0 + 14, yt + 4, A1)
        R(d, x0 + 6, yt - 7, x0 + 12, yt - 5, VIOLETA)
        R(d, x1 - 17, yt + 1, x1 - 5, yt + 5, C1)
        R(d, x1 - 11, yt + 1, x1 - 11, yt + 5, C3)
        R(d, x1 - 16, yt + 3, x1 - 13, yt + 3, C3)
        R(d, x1 - 9, yt + 2, x1 - 7, yt + 2, C3)
        R(d, mx + 14, yt + 3, mx + 20, yt + 4, A1)             # un lápiz
    else:
        R(d, x0 + 4, yt + 1, x0 + 16, yt + 5, C1)
        R(d, x0 + 10, yt + 1, x0 + 10, yt + 5, C3)
        R(d, x0 + 5, yt + 3, x0 + 8, yt + 3, C3)
        R(d, x1 - 14, yt - 1, x1 - 4, yt + 1, VIOLETA)
        R(d, x1 - 13, yt + 2, x1 - 3, yt + 4, R2)
        R(d, x1 - 12, yt - 4, x1 - 5, yt - 2, A1)
        R(d, mx - 22, yt + 1, mx - 18, yt + 4, C2)             # taza de té
        d.point((mx - 17, yt + 2), fill=C3)
    pegar(c, contornear(o))
    return c


def biblio_escritorio():
    x0, y0, x1, y1 = ESCRITORIO_B
    yt = 101
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, yt, x1, yt + 7, MO[3], MO[4], MO[2])
    caja(d, x0 + 1, yt + 8, x1 - 1, y1, MO[2], MO[3], MO[1])
    R(d, x0 + 4, yt + 10, x1 - 4, y1 - 2, MO[1])
    cartel(d, (x0 + x1) // 2 + 1, yt + 11, "SILENCIO", C1, R1)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    R(d, x0 + 3, yt - 2, x0 + 11, yt, V2)
    R(d, x0 + 2, yt + 1, x0 + 12, yt + 3, R2)
    R(d, x0 + 4, yt - 5, x0 + 10, yt - 3, A1)
    lampara_verde(d, x1 - 8, yt + 2) if False else None
    R(d, x1 - 7, yt - 3, x1 - 4, yt + 3, A1)
    d.point((x1 - 6, yt - 5), fill=R2)
    d.point((x1 - 5, yt - 6), fill=V2)
    R(d, x1 - 16, yt + 2, x1 - 11, yt + 4, C1)                 # el sello y las fichas
    pegar(c, contornear(o))
    return c


def alfombra_persa(img, x0, y0, x1, y1):
    with trazo(img, h("#5a2430")) as d:
        R(d, x0, y0, x1, y1, BORDO[1])
    d = ImageDraw.Draw(img)
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, A0)
    R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, BORDO[0])
    for x in range(x0 + 6, x1 - 4, 6):
        for yy in (y0 + 6, y1 - 6):
            P(d, [(x, yy - 1), (x - 1, yy), (x + 1, yy), (x, yy + 1)], A1)
    for y in range(y0 + 12, y1 - 8, 6):
        for xx in (x0 + 6, x1 - 6):
            P(d, [(xx, y - 1), (xx - 1, y), (xx + 1, y), (xx, y + 1)], A1)
    R(d, x0 + 10, y0 + 10, x1 - 10, y1 - 10, BORDO[1])
    R(d, x0 + 10, y0 + 10, x1 - 10, y0 + 10, A0)
    R(d, x0 + 10, y1 - 10, x1 - 10, y1 - 10, A0)
    R(d, x0 + 10, y0 + 10, x0 + 10, y1 - 10, A0)
    R(d, x1 - 10, y0 + 10, x1 - 10, y1 - 10, A0)
    for j, y in enumerate(range(y0 + 20, y1 - 14, 12)):
        for x in range(x0 + 22 + (8 if j % 2 else 0), x1 - 16, 16):
            P(d, [(x, y - 2), (x - 1, y - 1), (x + 1, y - 1), (x - 2, y), (x + 2, y), (x - 1, y + 1), (x + 1, y + 1),
                  (x, y + 2)], BORDO[2])
            d.point((x, y), fill=A1)
            d.point((x + 8, y + 6), fill=BORDO[0])
    # medallón central
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    d.ellipse([cx - 40, cy - 22, cx + 40, cy + 22], fill=BORDO[0], outline=A0)
    d.ellipse([cx - 30, cy - 15, cx + 30, cy + 15], fill=BORDO[2], outline=A1)
    d.ellipse([cx - 16, cy - 8, cx + 16, cy + 8], fill=h("#f3e6cf"), outline=A0)
    for ang in range(0, 360, 30):
        px, py = cx + round(23 * math.cos(math.radians(ang))), cy + round(11.5 * math.sin(math.radians(ang)))
        P(d, [(px, py - 1), (px - 1, py), (px + 1, py), (px, py + 1)], A2)
    P(d, [(cx, cy - 3), (cx - 3, cy), (cx + 3, cy), (cx, cy + 3), (cx, cy)], BORDO[1])
    # flecos
    for x in range(x0, x1 + 1, 2):
        d.point((x, y0 - 2), fill=C2)
        d.point((x, y1 + 2), fill=C2)


def armar_biblioteca():
    img = capa()
    azar = random.Random(7)
    # pared forrada en madera oscura
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, BIBLIO_PISO - 1, MO[2])
    for x in range(0, ANCHO, 16):
        R(d, x, 0, x, BIBLIO_PISO - 1, MO[1])
        R(d, x + 1, 0, x + 1, BIBLIO_PISO - 1, MO[3])
    R(d, 0, 0, ANCHO - 1, 1, MO[4])
    R(d, 0, 2, ANCHO - 1, 2, A0)
    R(d, 0, 3, ANCHO - 1, 4, MO[1])
    R(d, 0, 95, ANCHO - 1, 95, MO[4])
    R(d, 0, 96, ANCHO - 1, 98, MO[1])
    R(d, 0, 99, ANCHO - 1, 99, MO[0])
    # piso de madera oscura y alfombra bordó grande
    piso_tablas(img, BIBLIO_PISO, ALTO - 1, h("#b47848"), h("#a86c40"), h("#8a5238"), h("#c98a58"), semilla=5, largo=48)
    oscurecer(img, mrect(0, BIBLIO_PISO, ANCHO - 1, BIBLIO_PISO + 2), (0.78, 0.72, 0.78))
    alfombra_persa(img, 22, 108, 457, 256)
    variar(img, mrect(22, 108, 457, 256), 20, 4, 0.07, h("#e8a090"), h("#3a1a2a"))
    # ventanas en arco sobre los estantes bajos
    for x in BAJOS:
        ventana_arco(img, x + 8, 5, x + 47, 36)
    for x in ESTANTES:
        estante(img, x, azar, 44 if x in BAJOS else 8)
    # el cartel colgante donde el juego dibuja el medidor de RUIDO (160..306 x 30..38)
    with trazo(img) as d:
        for cx in (166, 300):
            for yy in range(5, 24, 2):
                d.point((cx, yy), fill=A0)
        caja(d, 152, 24, 314, 43, MO[3], MO[4], MO[1])
        R(d, 154, 26, 312, 41, A0)
        R(d, 155, 27, 311, 40, C2)
    oscurecer(img, mrect(154, 45, 316, 46), (0.7, 0.66, 0.72))
    # escalera corrediza apoyada en los estantes
    with trazo(img) as d:
        d.line([(291, 99), (301, 10)], fill=MO[4], width=2)
        d.line([(303, 99), (313, 10)], fill=MO[3], width=2)
        for k in range(9):
            yy = 92 - k * 9
            xx = 291 + (99 - yy) * 10 // 89
            R(d, xx + 1, yy, xx + 11, yy, MO[4])
    # adornos arriba de los estantes bajos: nada (están las ventanas). Lámparas de pared entre estantes.
    for lx in (76, 140, 204, 268, 332, 396):
        halo(img, lx, 60, 9, h("#ffe9a0"), 0.3)
        with trazo(img) as d:
            R(d, lx - 1, 60, lx, 66, A0)
            R(d, lx - 2, 56, lx + 1, 60, A3)
            R(d, lx - 3, 61, lx + 2, 61, A1)
    # los haces de luz de las ventanas, con polvo flotando
    for x in BAJOS:
        haz = mpoli([(x + 12, 34), (x + 44, 34), (x + 128, 168), (x + 70, 168)])
        aclarar(img, haz, h("#ffe9a0"), 0.13)
        aclarar(img, mpoli([(x + 20, 34), (x + 36, 34), (x + 112, 168), (x + 86, 168)]), h("#ffe9a0"), 0.1)
        motas(img, haz, 60, h("#fff3c8"), x)
        luz_piso(img, x + 62, x + 104, 150, 186, corr=22, col=h("#ffe9a0"), t=0.3, cols=2, filas=2)
    # sombras de mesas y escritorio
    for mx, my in MESAS_BIBLIO:
        oscurecer(img, mrect(mx - 56, my + 1, mx + 63, my + 3), (0.72, 0.68, 0.74))
        oscurecer(img, mrect(mx - 54, my - 6, mx + 54, my), (0.78, 0.72, 0.78))
    x0, y0, x1, y1 = ESCRITORIO_B
    oscurecer(img, mrect(x0 + 3, y1 + 1, x1 + 3, y1 + 2), (0.72, 0.68, 0.74))
    # fuera de la zona caminable: carrito, globo terráqueo, sillón verde, pilas de libros, plantas
    with trazo(img) as d:
        caja(d, 458, 150, 478, 176, MO[3], MO[4], MO[1])
        for fy in (153, 165):
            R(d, 460, fy, 476, fy + 8, MO[0])
            for i, bx in enumerate(range(461, 475, 3)):
                R(d, bx, fy + 1 + (i % 2), bx + 1, fy + 8, LOMOS[(i * 3 + fy) % len(LOMOS)])
        R(d, 459, 177, 461, 178, OSC)
        R(d, 475, 177, 477, 178, OSC)
    with trazo(img) as d:                      # globo terráqueo de pie
        R(d, 11, 130, 12, 146, MO[1])
        R(d, 7, 146, 16, 147, MO[1])
        bola(d, 12, 122, 8, TUR[2])
        bola(d, 10, 120, 4, V3)
        R(d, 14, 124, 17, 126, A2)
        d.arc([3, 113, 21, 131], 300, 120, fill=A0)
    with trazo(img) as d:                      # sillón de lectura verde
        caja(d, 3, 206, 25, 226, V1, V2, h("#2f4d3a"))
        caja(d, 2, 222, 26, 240, V2, V3, V1)
        R(d, 2, 218, 5, 240, V1)
        R(d, 23, 218, 26, 240, V1)
        R(d, 8, 226, 20, 232, A2)
        R(d, 4, 241, 6, 243, MO[0])
        R(d, 22, 241, 24, 243, MO[0])
    oscurecer(img, mrect(4, 244, 28, 245), (0.72, 0.68, 0.74))
    with trazo(img) as d:                      # pilas de libros en el piso
        for i, (bx, by) in enumerate(((460, 240), (461, 236), (459, 232), (462, 228), (468, 250), (467, 246))):
            R(d, bx, by, bx + 12, by + 3, LOMOS[(i * 5 + 2) % len(LOMOS)])
            R(d, bx, by + 3, bx + 12, by + 3, C2)
    planta(img, 466, 118)
    with trazo(img) as d:                      # reloj de pared
        bola(d, 240, 14, 7, MO[4])
        bola(d, 240, 14, 5, C1)
        R(d, 240, 10, 240, 14, OSC)
        R(d, 240, 14, 243, 14, OSC)
    frente(img, umbral=h("#f3d9a0"))
    capas = []
    sueltos = {}
    for i, (mx, my) in enumerate(MESAS_BIBLIO):
        mesa = recorte_fijo(biblio_mesa(mx, my, i), (mx - 61, my - 30), (122, 31))
        capas.append((f"biblio_mesa_{i + 1}", mesa, (mx - 61, my - 30), my))
        sueltos[f"biblio_mesa_{i + 1}"] = mesa
    esc = recorte_fijo(biblio_escritorio(), (386, 94), (48, 31))
    capas.append(("biblio_escritorio", esc, (386, 94), ESCRITORIO_B[3] + 1))
    sueltos["biblio_escritorio"] = esc
    return img, capas, sueltos


# =================================================================================
#  PARROQUIA  --  "luz de vitrales": piedra clara, retablo dorado, velas y colores en el piso
# =================================================================================
PARR_PISO = 130
BANCOS_P = [90, 150, 330, 390]                 # bloques (x, 232) de 44x10
PUERTA_P = (34, 70, 77, 133)
MESA_P = (330, 140, 399, 153)
CAJA_P = (352, 132, 371, 139)
VITRALES = [102, 148, 302, 348]                # x de cada vitral (30 de ancho, y 18..92)
PIEDRA = [h("#cdb8a8"), h("#e6d6c0"), h("#f4e8d2"), h("#fdf6e6")]
LILA_S = h("#9a86b0")                          # sombra violácea de la piedra
ORO = [h("#a8742c"), h("#d49a2e"), h("#f2c14e"), h("#fbe38e")]
VID = [h("#3f5aa8"), h("#6a8fd8"), h("#cf4a4a"), h("#f2c14e"), h("#7c62a8"), h("#4f9a8e"), h("#f09a4a"),
       h("#e284a8"), h("#a8c483"), h("#fff1c1")]


def vitral(img, x0, y0, x1, y1, sem):
    """Vitral ojival. Devuelve la grilla de colores de sus paños (para proyectar la luz en el piso)."""
    azar = random.Random(sem)
    cx = (x0 + x1) // 2
    forma = mpoli([(x0, y1), (x0, y0 + 16), (x0 + 3, y0 + 8), (x0 + 8, y0 + 3), (cx, y0 - 2), (cx + 1, y0 - 2),
                   (x1 - 8, y0 + 3), (x1 - 3, y0 + 8), (x1, y0 + 16), (x1, y1)])
    dentro = mpoli([(x0 + 3, y1 - 3), (x0 + 3, y0 + 17), (x0 + 6, y0 + 10), (x0 + 10, y0 + 6), (cx, y0 + 2),
                    (cx + 1, y0 + 2), (x1 - 10, y0 + 6), (x1 - 6, y0 + 10), (x1 - 3, y0 + 17), (x1 - 3, y1 - 3)])
    c = capa()
    a = np.array(c)
    a[forma] = PIEDRA[1]
    grilla = []
    filas = 7
    alto = (y1 - y0) / filas
    yy, xx = np.mgrid[0:ALTO, 0:ANCHO]
    for j in range(filas):
        fila = []
        for i in range(3):
            col = VID[azar.randrange(len(VID))]
            if i == 1:
                col = (VID[3], VID[9], VID[6])[j % 3]         # la columna del medio, dorada
            fila.append(col)
            xa = x0 + 3 + i * (x1 - x0 - 5) // 3
            xb = x0 + 3 + (i + 1) * (x1 - x0 - 5) // 3
            m = dentro & (xx >= xa) & (xx < xb) & (yy >= y0 + j * alto) & (yy < y0 + (j + 1) * alto)
            a[m] = col
            a[m & ((xx + yy) % 5 == 0)] = mezclar(col, C1, 0.45)
            a[m & (xx == xa)] = OSC
            a[m & (yy == int(y0 + j * alto))] = OSC
        grilla.append(fila)
    c = Image.fromarray(a)
    d = ImageDraw.Draw(c)
    # rosetón con una cruz de luz arriba y una flor en el centro
    bola(d, cx, y0 + 13, 7, OSC)
    bola(d, cx, y0 + 13, 6, VID[3])
    bola(d, cx, y0 + 13, 3, C1)
    for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0)):
        d.point((cx + dx, y0 + 13 + dy), fill=VID[2])
    cyf = (y0 + y1) // 2 + 10
    for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0), (-3, -3), (3, 3), (-3, 3), (3, -3)):
        bola(d, cx + dx, cyf + dy, 2, C1)
    bola(d, cx, cyf, 2, VID[3])
    R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 2, PIEDRA[2])
    R(d, x0 - 2, y1 + 3, x1 + 2, y1 + 3, PIEDRA[0])
    pegar(img, contornear(c))
    return grilla


def luz_vitral(img, x0, x1, grilla, ya=134, yb=204, corr=44, t=0.42):
    """La luz del vitral en el piso: un paño inclinado por cada vidrio, del color del vidrio."""
    filas = len(grilla)
    total = np.zeros((ALTO, ANCHO), bool)
    for j, fila in enumerate(grilla):
        for i, col in enumerate(fila):
            ua, ub = i / 3 + 0.02, (i + 1) / 3 - 0.02
            va, vb = j / filas + 0.015, (j + 1) / filas - 0.015

            def punto(u, v):
                return (round(x0 + (x1 - x0) * u * 1.25 + corr * v), round(ya + (yb - ya) * v))
            m = mpoli([punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)])
            aclarar(img, m, mezclar(col, C1, 0.25), t)
            total |= m
    motas(img, total, 26, C1, x0)


def vela(img, x, y, alto=8, col=None, r=7):
    """Vela con llama y resplandor; (x, y) = base."""
    halo(img, x, y - alto - 2, r, h("#ffe9a0"), 0.34)
    d = ImageDraw.Draw(img)
    R(d, x, y - alto, x + 1, y, col or C1)
    R(d, x + 1, y - alto + 1, x + 1, y, C3 if not col else mezclar(col, OSC, 0.25))
    d.point((x, y - alto - 1), fill=NAR)
    d.point((x, y - alto - 2), fill=A2)
    d.point((x + 1, y - alto - 1), fill=A2)
    d.point((x, y - alto - 3), fill=C1)


def ramo(img, x, y, azar, tonos=(cu.BLAN, cu.AMAR, cu.BLAN)):
    """Ramo de flores en florero; (x, y) = base del florero."""
    with trazo(img) as d:
        d.polygon([(x - 3, y - 7), (x + 3, y - 7), (x + 2, y), (x - 2, y)], fill=ORO[2])
        R(d, x - 3, y - 7, x - 2, y - 2, ORO[3])
        R(d, x + 2, y - 6, x + 2, y - 1, ORO[1])
    info = cu.manchon(img, [(x - 4, y - 11, 4), (x + 4, y - 12, 4), (x, y - 15, 5), (x - 1, y - 10, 4)],
                      cu.VERDE_J, CONT_V, grano=0.3, sem=x)
    for k, (fx, fy) in enumerate(cu.puntos_en(info, 7, azar, margen=1, sep=4)):
        cu.sello(img, fx, fy, cu.S_JAZMIN_M if k % 2 else cu.S_MARGA, tonos[k % len(tonos)][1:])


def parroquia_banco(cx, y1):
    """Banco de iglesia tallado, visto de atrás (bloque de 44x10 con base en y1+1)."""
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = cx - 22, cx + 21
    caja(d, x0 + 2, y1 - 19, x1 - 2, y1 - 4, MO[3], MO[4], MO[2])
    for a, b in ((x0 + 5, cx - 2), (cx + 1, x1 - 5)):
        caja(d, a, y1 - 16, b, y1 - 7, MO[3], MO[2], MO[4])
        mx = (a + b) // 2
        P(d, [(mx, y1 - 14), (mx - 1, y1 - 13), (mx + 1, y1 - 13), (mx - 2, y1 - 12), (mx + 2, y1 - 12),
              (mx - 1, y1 - 11), (mx + 1, y1 - 11), (mx, y1 - 10)], MO[4])
        d.point((mx, y1 - 12), fill=ORO[2])
    caja(d, x0 + 1, y1 - 21, x1 - 1, y1 - 19, MO[4], h("#e8b07a"), MO[3])
    for px in (x0, x1 - 2):
        caja(d, px, y1 - 21, px + 2, y1 - 1, MO[3], MO[4], MO[1])
        d.point((px + 1, y1 - 22), fill=MO[4])
    R(d, x0 + 3, y1 - 3, x1 - 3, y1 - 3, MO[1])
    R(d, x0 + 3, y1 - 2, x1 - 3, y1 - 2, MO[2])
    return contornear(c)


def parroquia_caja():
    """La caja amarilla de las rifas (20x8 como en el script) con un taco que asoma."""
    c = capa(22, 13)
    d = ImageDraw.Draw(c)
    R(d, 5, 1, 14, 4, C1)
    R(d, 5, 3, 14, 3, C3)
    R(d, 7, 2, 12, 2, R3)
    caja(d, 1, 4, 20, 11, A1, A2, A0)
    R(d, 7, 6, 14, 6, M1)
    P(d, [(10, 8), (9, 9), (11, 9), (10, 10)], ROJO)
    return contornear(c)


def armar_parroquia():
    img = capa()
    azar = random.Random(33)
    d = ImageDraw.Draw(img)
    # --- pared de piedra clara, en sillares, con sombras violáceas
    R(d, 0, 0, ANCHO - 1, PARR_PISO - 1, PIEDRA[2])
    for j, y in enumerate(range(6, PARR_PISO - 6, 12)):
        R(d, 0, y, ANCHO - 1, y, PIEDRA[1])
        for x in range(12 if j % 2 else 0, ANCHO, 24):
            R(d, x, y, x, y + 11, PIEDRA[1])
            if azar.random() < 0.3:
                R(d, x + 1, y + 1, x + 22, y + 10, PIEDRA[3])
            elif azar.random() < 0.25:
                R(d, x + 1, y + 1, x + 22, y + 10, h("#efe0c8"))
    variar(img, mrect(0, 0, ANCHO - 1, PARR_PISO - 1), 20, 6, 0.1, C1, LILA_S)
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, 2, PIEDRA[0])
    R(d, 0, 3, ANCHO - 1, 3, PIEDRA[3])
    oscurecer(img, mrect(0, 4, ANCHO - 1, 7), (0.9, 0.86, 0.94))
    # zócalo de piedra más oscura con molduras
    R(d, 0, 112, ANCHO - 1, 112, PIEDRA[3])
    R(d, 0, 113, ANCHO - 1, 129, PIEDRA[1])
    for x in range(0, ANCHO, 30):
        caja(d, x + 3, 116, x + 26, 126, PIEDRA[1], PIEDRA[0], PIEDRA[3])
    R(d, 0, 128, ANCHO - 1, 129, PIEDRA[0])
    # --- piso de damero de piedra (crema y rosado viejo) y alfombra bordó del pasillo
    piso_baldosas(img, PARR_PISO, ALTO - 1, 16, h("#f1dfc6"), h("#d9b3a0"), h("#c9a68e"), damero=True)
    variar(img, mrect(0, PARR_PISO, ANCHO - 1, ALTO - 1), 22, 9, 0.06, C1, h("#7a5a7a"))
    oscurecer(img, mrect(0, PARR_PISO, ANCHO - 1, PARR_PISO + 2), (0.82, 0.76, 0.86))
    with trazo(img, h("#5a2430")) as d:
        R(d, 214, 131, 266, ALTO - 1, BORDO[1])
    d = ImageDraw.Draw(img)
    R(d, 216, 131, 217, ALTO - 1, ORO[2])
    R(d, 263, 131, 264, ALTO - 1, ORO[2])
    R(d, 219, 131, 219, ALTO - 1, BORDO[0])
    R(d, 261, 131, 261, ALTO - 1, BORDO[0])
    for yy in range(138, ALTO, 12):
        P(d, [(240, yy - 3), (239, yy - 2), (241, yy - 2), (238, yy - 1), (242, yy - 1), (237, yy), (243, yy),
              (238, yy + 1), (242, yy + 1), (239, yy + 2), (241, yy + 2), (240, yy + 3)], BORDO[3])
        d.point((240, yy), fill=ORO[2])
        d.point((228, yy + 6), fill=BORDO[2])
        d.point((252, yy + 6), fill=BORDO[2])
    # --- pilastras de piedra
    for px in (86, 186, 284, 388):
        with trazo(img, h("#b9a28e")) as d:
            R(d, px, 10, px + 9, 129, PIEDRA[2])
            R(d, px, 10, px + 1, 129, PIEDRA[3])
            R(d, px + 7, 10, px + 9, 129, PIEDRA[0])
            R(d, px + 4, 16, px + 4, 122, PIEDRA[1])
            R(d, px - 2, 4, px + 11, 9, PIEDRA[3])
            R(d, px - 2, 8, px + 11, 9, PIEDRA[0])
            R(d, px - 2, 124, px + 11, 129, PIEDRA[1])
        oscurecer(img, mrect(px + 11, 10, px + 13, 123), (0.9, 0.86, 0.94))
    # --- el retablo: madera tallada y dorada, con el nicho iluminado y la cruz
    with trazo(img) as d:
        caja(d, 200, 22, 279, 99, MO[3], MO[4], MO[1])
        d.polygon([(198, 22), (240, 2), (281, 22)], fill=MO[3])
        d.line([(200, 21), (240, 3)], fill=MO[4])
        R(d, 198, 20, 281, 23, ORO[2])
        R(d, 198, 20, 281, 20, ORO[3])
        R(d, 198, 96, 281, 99, ORO[1])
        for cx in (203, 272):                         # columnitas doradas
            R(d, cx, 26, cx + 4, 94, ORO[2])
            R(d, cx, 26, cx, 94, ORO[3])
            R(d, cx + 4, 26, cx + 4, 94, ORO[0])
            R(d, cx - 1, 24, cx + 5, 26, ORO[3])
            R(d, cx - 1, 92, cx + 5, 95, ORO[1])
            for yy in range(32, 90, 8):
                d.point((cx + 2, yy), fill=ORO[0])
        bola(d, 240, 12, 4, ORO[2])                   # un sol dorado en el frontón
        bola(d, 240, 12, 2, ORO[3])
        for dx, dy in ((-7, 0), (7, 0), (0, -6), (-5, -4), (5, -4), (-5, 4), (5, 4)):
            d.point((240 + dx, 12 + dy), fill=ORO[3])
    with trazo(img, ORO[0]) as d:                     # el nicho
        d.ellipse([214, 26, 265, 70], fill=ORO[3])
        R(d, 214, 48, 265, 94, ORO[3])
        d.ellipse([218, 30, 261, 66], fill=C1)
        R(d, 218, 48, 261, 94, C1)
    d = ImageDraw.Draw(img)
    for ang in range(0, 360, 30):                     # rayos de luz detrás de la cruz
        for r in (15, 18):
            px, py = 240 + round(r * math.cos(math.radians(ang + 15))), 46 + round(r * math.sin(math.radians(ang + 15)))
            d.point((px, py), fill=ORO[3] if r == 15 else ORO[2])
    R(d, 218, 88, 261, 94, h("#fbeec8"))
    for x in range(220, 262, 4):
        P(d, [(x, 90), (x + 1, 91), (x + 2, 90)], ORO[2])
    with trazo(img) as d:                             # la cruz (237..242 x 34..69, travesaño 229..250 x 42..47)
        caja(d, 237, 34, 242, 69, M2, M3, M1)
        caja(d, 229, 42, 250, 47, M2, M3, M1)
        R(d, 238, 43, 241, 46, M3)
    oscurecer(img, mrect(282, 24, 284, 99), (0.88, 0.84, 0.92))
    # paneles tallados a los lados del nicho
    for x in (209, 267):
        R(d, x, 30, x + 3, 90, MO[2])
        for yy in range(34, 88, 10):
            P(d, [(x + 1, yy), (x + 2, yy + 1), (x + 1, yy + 2), (x, yy + 1)], ORO[2])
    # --- el altar: mantel blanco con puntilla y bordado dorado, velas, flores
    with trazo(img) as d:
        caja(d, 210, 100, 269, 128, C1, None, C3)
        R(d, 210, 100, 269, 105, h("#ffffff"))
        R(d, 210, 106, 269, 106, C3)
        for x in range(211, 269, 4):
            P(d, [(x, 126), (x + 1, 127), (x + 2, 126), (x + 1, 128)], ORO[2])
        R(d, 210, 109, 269, 109, ORO[3])
        P(d, [(240, 112), (240, 113), (240, 114), (240, 115), (240, 116), (240, 117), (240, 118), (239, 114),
              (241, 114), (238, 114), (242, 114)], ORO[2])
        for x in (222, 258):
            P(d, [(x, 114), (x - 1, 115), (x + 1, 115), (x, 116)], ORO[2])
        R(d, 207, 99, 272, 100, MO[3])
    with trazo(img) as d:                             # candelabros dorados
        for vx in (217, 227, 253, 263):
            R(d, vx - 1, 97, vx + 2, 98, ORO[2])
            R(d, vx, 93, vx + 1, 96, ORO[1])
    for vx, alto_v in ((217, 9), (227, 12), (253, 12), (263, 9)):
        vela(img, vx, 92, alto_v)
    ramo(img, 240, 99, azar)
    # floreros grandes y cirios de pie a los costados del altar
    ramo(img, 198, 129, azar, (cu.BLAN, cu.AMAR, cu.ROSAP))
    ramo(img, 281, 129, azar, (cu.AMAR, cu.BLAN, cu.LILA))
    oscurecer(img, mrect(212, 130, 272, 131), (0.8, 0.74, 0.84))
    # la lámpara del sagrario, roja, colgando
    halo(img, 293, 40, 8, h("#ffb0a0"), 0.3)
    with trazo(img) as d:
        for yy in range(4, 34, 2):
            d.point((293, yy), fill=ORO[1])
        R(d, 291, 34, 295, 35, ORO[2])
        R(d, 291, 36, 295, 42, ROJO)
        R(d, 292, 37, 292, 40, R3)
        R(d, 292, 43, 294, 44, ORO[2])
    # --- los vitrales y su luz de colores
    grillas = []
    for k, x in enumerate(VITRALES):
        grillas.append(vitral(img, x, 18, x + 29, 92, k + 3))
        halo(img, x + 15, 54, 34, h("#fff0c0"), 0.12)
    grillas = []
    for k, x in enumerate(VITRALES):
        grillas.append(vitral(img, x, 18, x + 29, 92, k + 3))
    for x, g in zip(VITRALES, grillas):
        luz_vitral(img, x + 4, x + 30, g)
    # cuadritos del vía crucis entre vitrales
    for x in (136, 336):
        with trazo(img) as d:
            caja(d, x, 44, x + 8, 56, MO[3], MO[4], MO[1])
            R(d, x + 2, 46, x + 6, 54, PIEDRA[3])
            R(d, x + 4, 47, x + 4, 53, MO[2])
            R(d, x + 3, 49, x + 5, 49, MO[2])
    # --- la puerta abierta (de ahí viene Oco): luz de afuera y la hoja abierta hacia adentro
    x0, y0, x1, y1 = PUERTA_P
    with trazo(img) as d:
        d.polygon([(x0 - 2, y1 - 4), (x0 - 2, y0 + 8), (x0 + 8, y0 - 4), ((x0 + x1) // 2, y0 - 9), (x1 - 8, y0 - 4),
                   (x1 + 2, y0 + 8), (x1 + 2, y1 - 4)], fill=PIEDRA[1])
        caja(d, x0, y0, x1, y1 - 4, MO[3], MO[4], MO[1])
        R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 4, A3)
        R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 26, CIELO2)
        R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 12, CIELO1)
        R(d, x0 + 3, y0 + 46, x1 - 3, y1 - 4, h("#f1d7a6"))
        R(d, x0 + 3, y0 + 46, x1 - 3, y0 + 47, cu.PASTO[1])
        caja(d, x0 + 3, y0 + 3, x0 + 12, y1 - 4, MO[3], MO[4], MO[1])
        caja(d, x0 + 5, y0 + 8, x0 + 10, y0 + 28, MO[2], MO[1], MO[4])
        caja(d, x0 + 5, y0 + 34, x0 + 10, y1 - 9, MO[2], MO[1], MO[4])
        d.point((x0 + 11, y0 + 32), fill=ORO[2])
    arb = capa()
    cu.manchon(arb, [(x1 - 12, y0 + 30, 8, 7), (x1 - 6, y0 + 34, 6, 6), (x1 - 16, y0 + 36, 5, 5)], cu.AMAR, None,
               grano=0.4, sem=2)
    a = np.array(arb)
    a[~mrect(x0 + 13, y0 + 3, x1 - 3, y1 - 5)] = 0
    pegar(img, Image.fromarray(a))
    d = ImageDraw.Draw(img)
    R(d, x1 - 12, y0 + 38, x1 - 11, y0 + 46, M2)
    luz_p = mpoli([(x0 + 13, PARR_PISO), (x1 - 2, PARR_PISO), (x1 + 44, 178), (x0 + 50, 178)])
    aclarar(img, luz_p, SOL, 0.42)
    motas(img, luz_p, 20, C1, 5)
    # pila de agua bendita junto a la puerta
    with trazo(img, h("#b9a28e")) as d:
        R(d, 14, 112, 18, 128, PIEDRA[2])
        R(d, 10, 106, 22, 111, PIEDRA[3])
        R(d, 12, 107, 20, 108, h("#bfe0e6"))
        R(d, 12, 128, 20, 129, PIEDRA[0])
    # --- la mesa de las rifas (la caja va en sprite aparte), con cartel
    x0, y0, x1, y1 = MESA_P
    with trazo(img) as d:
        R(d, x0 + 2, y0 + 3, x0 + 4, y1, M2)
        R(d, x1 - 4, y0 + 3, x1 - 2, y1, M2)
        caja(d, x0, y0 - 8, x1, y0, M4, h("#f3c795"), M3)
        R(d, x0, y0 + 1, x1, y0 + 2, M3)
        R(d, x0 + 8, y0 + 1, x1 - 8, y0 + 11, A2)       # mantelito amarillo con el cartel
        R(d, x0 + 8, y0 + 11, x1 - 8, y0 + 11, A0)
        texto(d, x0 + 26, y0 + 4, "RIFAS", M1)
        R(d, x0 + 6, y0 - 7, x0 + 15, y0 - 3, C1)       # talonarios
        R(d, x0 + 6, y0 - 5, x0 + 15, y0 - 5, C3)
        R(d, x1 - 14, y0 - 10, x1 - 6, y0 - 4, TUR[1])  # alcancía
        R(d, x1 - 14, y0 - 10, x1 - 6, y0 - 10, TUR[2])
        R(d, x1 - 11, y0 - 9, x1 - 9, y0 - 9, OSC)
    oscurecer(img, mrect(x0 + 3, y1 + 1, x1 + 3, y1 + 2), (0.8, 0.74, 0.84))
    # --- el cartel de la misión, colgado de la pared
    with trazo(img) as d:
        caja(d, 398, 30, 440, 58, C1, None, C3)
        R(d, 398, 30, 440, 31, A1)
        texto(d, 408, 35, "MISION", R1)
        texto(d, 410, 43, "CHACO", M1)
        bola(d, 419, 53, 2, A1)
        R(d, 402, 53, 413, 53, A2)
        R(d, 425, 53, 436, 53, A2)
        d.point((419, 28), fill=R1)
    corcho(img, 446, 34, 474, 58, semilla=3)
    # --- el velero de las velas votivas (a la derecha), cada una con su luz
    with trazo(img) as d:
        caja(d, 418, 106, 458, 128, MO[3], MO[4], MO[1])
        R(d, 416, 104, 460, 105, ORO[2])
        R(d, 418, 114, 458, 115, ORO[1])
        for x in range(422, 456, 8):
            P(d, [(x, 120), (x - 1, 121), (x + 1, 121), (x, 122)], ORO[2])
    for i, vx in enumerate(range(420, 456, 4)):
        vela(img, vx, 103, 4 + (i * 3) % 4, (C1, ROJO, C1, A2, C1, ROJO, C1, C1, A2)[i], r=5)
    halo(img, 438, 96, 26, h("#ffe9a0"), 0.2)
    planta(img, 468, 134, cu.VERDE)
    # sombras de los bancos
    for cx in BANCOS_P:
        oscurecer(img, mrect(cx - 19, 233, cx + 25, 235), (0.8, 0.74, 0.84))
    frente(img, hueco=None)
    capas = []
    banco = None
    for cx in BANCOS_P:
        banco = recorte_fijo(parroquia_banco(cx, 231), (cx - 23, 208), (46, 24))
        capas.append((f"parroquia_banco (x={cx})", banco, (cx - 23, 208), 232))
    return img, capas, {"parroquia_banco": banco, "parroquia_caja_rifas": parroquia_caja()}


# =================================================================================
#  Armado y preview
# =================================================================================
def personajes():
    rena = Image.open(RAIZ / "personajes" / "rena" / "rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    duna = Image.open(RAIZ / "personajes" / "duna" / "duna_sentada_abajo.png").convert("RGBA").crop((0, 0, 24, 24))
    oco = Image.open(RAIZ / "personajes" / "oco" / "oco_quieto_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    return rena, duna, oco


def escena(fondo, capas, quienes):
    """Arma la sala como la vería el juego: todo ordenado por la Y de la base."""
    cosas = [(y, im, esq) for _, im, esq, y in capas]
    for im, (px, py) in quienes:
        cosas.append((py, im, (px - im.size[0] // 2, py - im.size[1])))
    img = fondo.copy()
    for _, im, esq in sorted(cosas, key=lambda t: t[0]):
        tmp = capa()
        tmp.paste(im, esq)
        pegar(img, tmp)
    return img


def main(solo=None):
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    rena, duna, oco = personajes()
    armadores = {
        "aula": (armar_aula, [(rena, (176, 190)), (duna, (150, 196))]),
        "patio": (armar_patio, [(rena, (250, 176)), (duna, (226, 182)), (oco, (282, 172))]),
    }
    armadores.update({
        "buffet": (armar_buffet, [(rena, (240, 160)), (duna, (262, 168)), (oco, (150, 176))]),
        "biblioteca": (armar_biblioteca, [(rena, (236, 190)), (duna, (212, 196))]),
        "parroquia": (armar_parroquia, [(rena, (150, 214)), (duna, (122, 222)), (oco, (276, 178))]),
    })
    escenas = {}
    for nombre, (armar, quienes) in armadores.items():
        if solo and nombre not in solo:
            continue
        fondo, capas, sueltos = armar()
        fondo.save(SALIDA / f"{nombre}_fondo.png")
        print(f"{nombre}_fondo.png")
        for clave, im in sueltos.items():
            im.save(SALIDA / "capas" / f"{clave}.png")
        for etiqueta, im, esq, y in capas:
            print(f"  capa {etiqueta}: {im.size[0]}x{im.size[1]} esquina {esq}, base Y={y}")
        extra = EXTRAS.get(nombre, lambda: [])()
        escenas[nombre] = escena(fondo, capas + extra, quienes)
    return escenas


def _extra_parroquia():
    return [("caja", parroquia_caja(), (CAJA_P[0] - 1, CAJA_P[1] - 5), MESA_P[3] + 1)]


def _extra_patio():
    return [("paloma", patio_paloma(), (384, 150), 158), ("paloma", patio_paloma(), (398, 156), 164)]


EXTRAS = {"parroquia": _extra_parroquia, "patio": _extra_patio}


def preview(escenas, grandes=("aula", "patio")):
    margen = 8
    nombres = list(escenas)
    filas = (len(nombres) + 2) // 3
    alto = margen + filas * (ALTO + margen) + len(grandes) * (ALTO * 3 + margen)
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, alto), h("#fff1c1"))
    for i, n in enumerate(nombres):
        prev.paste(escenas[n], (margen + (i % 3) * ANCHO, margen + (i // 3) * (ALTO + margen)))
    y = margen + filas * (ALTO + margen)
    for n in grandes:
        if n in escenas:
            prev.paste(escenas[n].resize((ANCHO * 3, ALTO * 3), Image.NEAREST), (margen, y))
            y += ALTO * 3 + margen
    prev.save(SALIDA / "preview_rifas.png")


if __name__ == "__main__":
    import sys
    solo = sys.argv[1:] or None
    esc = main(solo)
    if not solo:
        preview(esc)
    else:                                   # para revisar de a una: ×3 en la carpeta que se pase por DEPURAR
        import os
        carpeta = os.environ.get("DEPURAR")
        if carpeta:
            for n, im in esc.items():
                im.resize((ANCHO * 3, ALTO * 3), Image.NEAREST).save(Path(carpeta) / f"{n}_x3.png")
    print("Listo:", SALIDA)
