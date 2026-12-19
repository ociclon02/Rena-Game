#!/usr/bin/env python3
"""Los escenarios de LAS RIFAS (la facultad y la parroquia), 480x270 cada uno.

Regenera todo con:  python3 arte/fuentes/escenario_rifas.py

Mismo estilo que el cuarto (importa la paleta y las herramientas de
escenario_cuarto.py): contorno #4a2f2a, luz de arriba a la izquierda, sombras
planas tibias, sin antialiasing ni alfas intermedios.

Respeta las posiciones de scripts/zonas/rifas/*.gd. Ojo: un `bloque` en (x, y) de
tamaño (w, h) tiene el origen ABAJO AL CENTRO: ocupa x-w/2 .. x+w/2, y-h .. y.

Salidas (en arte/escenarios/rifas/):
  <sala>_fondo.png      todo lo fijo y plano (piso, paredes, lo que no tapa a nadie)
  capas/<sala>_*.png    muebles que tapan personajes (van ordenados por Y; el script
                        imprime la esquina de arriba a la izquierda y la Y de la base)
  parroquia_caja_rifas.png, patio_paloma.png, patio_resaltador... sprites sueltos
  preview_rifas.png     las cinco salas armadas con Rena y Duna
"""
import random
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import escenario_cuarto as ec
from escenario_cuarto import (h, R, P, capa, pegar, recortar, tenir, mezclar, sombra_rect,
                              TINTA, OSC, M1, M2, M3, M4, A0, A1, A2, A3, C1, C2, C3,
                              R1, R2, R3, V1, V2, V3, NAR, BARRO, BARRO2, SOL, SOMBRA, VACIO)

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "rifas"
ANCHO, ALTO = 480, 270

# tonos nuevos (todos cálidos)
VIOLETA, VIOLETA2 = h("#8a87b8"), h("#b9b4d6")
PIZ, PIZ2, PIZ3 = h("#3f6b4a"), h("#47755a"), h("#335a40")     # pizarrón
ROJO = h("#cc5550")
CIELO1, CIELO2 = h("#f9cfa6"), h("#fbe0a6")
VIDRIO = h("#fdf0c8")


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


def planta(img, cx, base):
    ec.dibujar_planta_grande(img, cx, base)
    sombra_rect(img, cx - 6, base + 1, cx + 11, base + 2)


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
        R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, ec.CORCHO_1)
        for _ in range((x1 - x0) * (y1 - y0) // 40):
            d.point((azar.randrange(x0 + 2, x1 - 1), azar.randrange(y0 + 2, y1 - 1)), fill=ec.CORCHO_2)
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
#  AULA 12
# =================================================================================
AULA_PISO = 82                       # donde termina la pared (limites arranca en 96: adelante está la tarima)
PIZARRON = (150, 30, 329, 75)        # Rect2(150, 30, 180, 46)
MESAS = [(110, 150), (240, 150), (370, 150), (110, 205), (240, 205), (370, 205)]
TARIMA = (100, 380)


def aula_pupitre_mesa(img, mx, my, k):
    """La mesa del pupitre: queda ADELANTE del alumno (más arriba en pantalla), va en el fondo."""
    x0, x1 = mx - 19, mx + 18
    yt = my - 29
    with trazo(img) as d:
        # patas (las tapan el alumno y el banco)
        R(d, x0 + 1, yt + 8, x0 + 2, my - 12, M2)
        R(d, x1 - 2, yt + 8, x1 - 1, my - 12, M2)
        caja(d, x0, yt, x1, yt + 7, M4, h("#f3c795"), M3)
        R(d, x0, yt + 8, x1, yt + 9, M3)
        R(d, x0, yt + 9, x1, yt + 9, M2)
        # útiles a los costados (el medio lo tapa el alumno)
        if k % 3 == 0:
            R(d, x0 + 3, yt + 2, x0 + 9, yt + 5, C1)
            R(d, x0 + 4, yt + 3, x0 + 8, yt + 3, C3)
            R(d, x1 - 7, yt + 3, x1 - 3, yt + 4, R2)
        elif k % 3 == 1:
            R(d, x0 + 3, yt + 2, x0 + 8, yt + 5, A2)
            R(d, x0 + 3, yt + 2, x0 + 3, yt + 5, A0)
            R(d, x1 - 8, yt + 2, x1 - 3, yt + 5, C1)
            R(d, x1 - 7, yt + 4, x1 - 4, yt + 4, C3)
        else:
            R(d, x0 + 3, yt + 2, x0 + 9, yt + 5, V3)
            R(d, x0 + 3, yt + 2, x0 + 3, yt + 5, V2)
            R(d, x1 - 6, yt + 2, x1 - 6, yt + 5, A1)
            R(d, x1 - 4, yt + 2, x1 - 4, yt + 5, R2)
    sombra_rect(img, x0 + 2, yt + 11, x1 + 2, yt + 12, 0.18)


def aula_banco(mx=18, my=20):
    """El banco (respaldo visto de atrás): tapa al alumno de la cintura para abajo.
    Dibujado para el bloque de 36x14 con base en `my`; devuelve la capa a pantalla completa."""
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = mx - 17, mx + 16
    y1 = my + 6                          # base del bloque
    # asiento (se ve a los costados y por debajo del respaldo)
    R(d, x0, y1 - 9, x1, y1 - 7, M3)
    R(d, x0, y1 - 9, x1, y1 - 9, M4)
    R(d, x0, y1 - 6, x1, y1 - 6, M2)
    # patas
    R(d, x0, y1 - 5, x0 + 1, y1 - 1, M2)
    R(d, x1 - 1, y1 - 5, x1, y1 - 1, M2)
    R(d, x0 + 2, y1 - 3, x1 - 2, y1 - 3, M2)
    # parantes y respaldo de dos tablas
    R(d, x0, y1 - 18, x0 + 1, y1 - 9, M3)
    R(d, x1 - 1, y1 - 18, x1, y1 - 9, M2)
    caja(d, x0, y1 - 18, x1, y1 - 15, M4, h("#f3c795"), M3)
    caja(d, x0 + 2, y1 - 13, x1 - 2, y1 - 11, M3, M4, M2)
    return contornear(c)


def armar_aula():
    img = capa()
    pared = h("#fbe9b8")
    pared_baja = h("#f4cf7c")
    pared_lisa(img, AULA_PISO - 1, pared)
    d = ImageDraw.Draw(img)
    # pared de dos colores, como en las escuelas: abajo un ocre más fuerte
    R(d, 0, 52, ANCHO - 1, 53, A0)
    R(d, 0, 54, ANCHO - 1, AULA_PISO - 1, pared_baja)
    R(d, 0, 54, ANCHO - 1, 54, A3)
    zocalo(img, AULA_PISO - 5, AULA_PISO - 1)
    piso_tablas(img, AULA_PISO, ALTO - 1, h("#e3b47c"), h("#dba86e"), h("#c08a58"), h("#efc590"), semilla=12)

    # la tarima del profe (el frente del aula: Rena no sube)
    a, b = TARIMA
    d = ImageDraw.Draw(img)
    clara, clara2 = h("#efc88f"), h("#e8bb7f")
    R(d, a, AULA_PISO, b, 93, clara)
    for x in range(a + 28, b, 40):
        R(d, x, AULA_PISO, x, 93, clara2)
    R(d, a, AULA_PISO + 5, b, AULA_PISO + 5, clara2)
    R(d, a, 93, b, 93, h("#f7d9a8"))
    R(d, a, 94, b, 95, M3)
    R(d, a, 96, b, 96, M2)
    R(d, a - 1, AULA_PISO, a - 1, 96, TINTA)
    R(d, b + 1, AULA_PISO, b + 1, 96, TINTA)
    R(d, a, 97, b, 97, TINTA)
    sombra_rect(img, a + 2, 98, b + 3, 99, 0.2)
    sombra_rect(img, b + 2, AULA_PISO + 2, b + 3, 97, 0.2)

    # ventanas a la izquierda y su luz en el piso
    for x0 in (20, 82):
        ventana(img, x0, 14, x0 + 46, 50)
    luz_ventana(img, 26, 70, 102, 132, corr=34)
    luz_ventana(img, 88, 132, 102, 132, corr=34)

    # el pizarrón (lo que escribe el profe lo dibuja el juego encima)
    x0, y0, x1, y1 = PIZARRON
    with trazo(img) as d:
        caja(d, x0 - 3, y0 - 3, x1 + 3, y1 + 3, M3, M4, M2)
        R(d, x0, y0, x1, y1, PIZ)
        R(d, x0, y0, x1, y0, PIZ3)
        R(d, x0, y0, x0, y1, PIZ3)
        # borrones viejos
        for bx, by, w in ((x0 + 120, y0 + 30, 26), (x0 + 30, y0 + 36, 18), (x0 + 96, y0 + 12, 14)):
            R(d, bx, by, bx + w, by + 2, PIZ2)
            R(d, bx + 3, by + 3, bx + w - 4, by + 3, PIZ2)
        # la repisa con tizas y borrador
        R(d, x0 - 5, y1 + 4, x1 + 5, y1 + 4, M4)
        R(d, x0 - 5, y1 + 5, x1 + 5, y1 + 5, M2)
        R(d, x0 + 12, y1 + 3, x0 + 15, y1 + 3, C1)
        R(d, x0 + 20, y1 + 3, x0 + 22, y1 + 3, A2)
        R(d, x0 + 26, y1 + 3, x0 + 28, y1 + 3, R3)
        R(d, x1 - 30, y1 + 2, x1 - 21, y1 + 3, M1)
        R(d, x1 - 30, y1 + 1, x1 - 21, y1 + 1, C2)
    d = ImageDraw.Draw(img)
    R(d, x0 - 3, y1 + 7, x1 + 6, y1 + 7, mezclar(pared_baja, M3, 0.3))
    # cartelito del aula arriba del pizarrón
    with trazo(img) as d:
        cartel(d, 240, 9, "AULA 12", A1, M1, A0)

    # a la derecha: reloj, cartelera y percha con mochilas
    reloj(img, 348, 20)
    corcho(img, 362, 14, 414, 48, semilla=5)
    with trazo(img) as d:
        R(d, 426, 24, 470, 25, M3)
        for px in (432, 446, 460):
            R(d, px, 26, px, 27, M2)
        # mochila amarilla y campera rosa
        caja(d, 427, 28, 437, 42, A1, A2, A0)
        R(d, 429, 35, 435, 39, A0)
        caja(d, 441, 28, 451, 46, R2, R3, R1)
        R(d, 446, 30, 446, 46, R1)
        caja(d, 456, 28, 464, 40, V2, V3, V1)
    # escritorio del profe sobre la tarima, a la derecha
    with trazo(img) as d:
        ex0, ex1, et = 318, 372, 72
        R(d, ex0 + 2, et + 9, ex0 + 4, 91, M2)
        R(d, ex1 - 4, et + 9, ex1 - 2, 91, M2)
        caja(d, ex0 + 24, et + 9, ex1 - 2, 90, M3, M4, M2)
        R(d, ex0 + 30, et + 14, ex1 - 8, et + 14, M2)
        R(d, ex0 + 38, et + 12, ex0 + 41, et + 12, A1)
        caja(d, ex0, et, ex1, et + 6, M4, h("#f3c795"), M3)
        R(d, ex0, et + 7, ex1, et + 8, M3)
    with trazo(img) as d:
        # pila de parciales, manzana y mate
        R(d, 324, 68, 336, 74, C1)
        R(d, 324, 70, 336, 70, C3)
        R(d, 324, 72, 336, 72, C3)
        bola(d, 346, 71, 2, ROJO)
        d.point((345, 70), fill=R3)
        d.point((346, 68), fill=V1)
        R(d, 358, 68, 363, 74, M2)
        R(d, 358, 68, 363, 68, A1)
        R(d, 364, 63, 364, 68, C3)
    sombra_rect(img, 320, 92, 374, 93, 0.2)
    # tacho de papeles a la izquierda de la tarima y planta en el rincón
    with trazo(img) as d:
        caja(d, 110, 80, 119, 91, A1, A2, A0)
        R(d, 110, 80, 119, 80, A3)
        R(d, 112, 78, 115, 79, C1)
        R(d, 116, 79, 118, 79, C2)
    sombra_rect(img, 112, 92, 122, 93, 0.2)
    planta(img, 464, 100)
    # un mapa colgado entre las ventanas y el pizarrón no entra: un banderín amarillo
    for k, m in enumerate(MESAS):
        aula_pupitre_mesa(img, m[0], m[1], k)
    # sombras de los bancos (los bancos van en capa aparte)
    for mx, my in MESAS:
        sombra_rect(img, mx - 15, my + 7, mx + 19, my + 8, 0.2)
    frente(img)
    capas = []
    banco, esq = recortar(aula_banco(60, 60))
    dx, dy = esq[0] - 60, esq[1] - 60
    for i, (mx, my) in enumerate(MESAS):
        capas.append((f"aula_banco (mesa {i})", banco, (mx + dx, my + dy), my + 6))
    return img, capas, {"aula_banco": banco}


# =================================================================================
#  PATIO
# =================================================================================
PUERTAS = [(70, "AULA 12", (M2, M3, M4)), (172, "BIBLIOTECA", (V1, V2, V3)), (300, "BUFFET", (A0, A1, A2))]
PASTO = (26, 182, 175, 253)
ARBOLES = [(212, 250), (456, 200)]
BANCO = (300, 236, 359, 244)


def patio_puerta(img, cx, nombre, tonos):
    """Puerta doble de 46x62 con base en y=96 (bloque (cx, 96) de 46x62) y su cartel arriba."""
    osc, med, cla = tonos
    x0, x1, y0, y1 = cx - 23, cx + 22, 34, 95
    with trazo(img) as d:
        # marco de piedra clara
        caja(d, x0, y0 + 12, x1, y1, C2, C1, C3)
        # dos hojas
        for a, b in ((x0 + 3, cx - 1), (cx, x1 - 3)):
            caja(d, a, y0 + 15, b, y1, med, cla, osc)
            # vidrio arriba, tablero abajo
            R(d, a + 3, y0 + 19, b - 3, y0 + 36, VIDRIO)
            R(d, a + 3, y0 + 19, b - 3, y0 + 19, osc)
            R(d, a + 3, y0 + 27, b - 3, y0 + 27, med)
            R(d, (a + b) // 2, y0 + 19, (a + b) // 2, y0 + 36, med)
            d.point((a + 4, y0 + 22), fill=C1)
            d.point((a + 5, y0 + 21), fill=C1)
            caja(d, a + 3, y0 + 41, b - 3, y1 - 4, med, osc, cla)
        R(d, cx - 1, y0 + 15, cx - 1, y1, osc)
        R(d, cx - 4, y0 + 40, cx - 3, y0 + 42, A3)
        R(d, cx + 2, y0 + 40, cx + 3, y0 + 42, A3)
    with trazo(img) as d:
        # cartel
        w = len(nombre) * 4 + 3
        caja(d, cx - w // 2 - 1, y0, cx - w // 2 + w + 1, y0 + 10, C1, None, C3)
        texto(d, cx - w // 2 + 2, y0 + 3, nombre, osc if osc != A0 else M2)
    # escalón
    d = ImageDraw.Draw(img)
    R(d, x0 - 2, 96, x1 + 2, 96, C1)
    R(d, x0 - 2, 97, x1 + 2, 98, C2)
    R(d, x0 - 2, 99, x1 + 2, 99, C3)
    R(d, x0 - 3, 96, x0 - 3, 99, TINTA)
    R(d, x1 + 3, 96, x1 + 3, 99, TINTA)
    R(d, x0 - 2, 100, x1 + 2, 100, TINTA)


def toldo(d, x0, y0, x1, alto, c1=A1, c2=C1):
    """Toldo a rayas con el borde festoneado."""
    for x in range(x0, x1 + 1):
        col = c1 if ((x - x0) // 5) % 2 == 0 else c2
        R(d, x, y0, x, y0 + alto - 1, col)
        if ((x - x0) % 5) not in (0, 4):
            d.point((x, y0 + alto), fill=col)
    R(d, x0, y0 + alto - 1, x1, y0 + alto - 1, A0)


def patio_arbol(bx, by):
    """Árbol de flores amarillas (capa a pantalla completa, base del tronco en (bx, by))."""
    c = capa(ANCHO, ALTO + 40)
    d = ImageDraw.Draw(c)
    R(d, bx - 3, by - 20, bx + 3, by - 1, M2)
    R(d, bx - 3, by - 20, bx - 2, by - 1, M3)
    R(d, bx + 2, by - 20, bx + 3, by - 1, M1)
    R(d, bx - 5, by - 2, bx + 5, by - 1, M2)
    R(d, bx - 5, by - 2, bx - 3, by - 1, M3)
    d.line([(bx, by - 20), (bx - 7, by - 27)], fill=M2)
    d.line([(bx + 1, by - 20), (bx + 8, by - 28)], fill=M1)
    c = contornear(c)
    f = capa(ANCHO, ALTO + 40)
    d = ImageDraw.Draw(f)
    copas = [(-13, -33, 10), (12, -32, 11), (0, -45, 12), (-8, -41, 9), (9, -42, 9), (0, -30, 10)]
    for dx, dy, r in copas:
        bola(d, bx + dx, by + dy, r, V1)
    for dx, dy, r in copas:
        bola(d, bx + dx - 2, by + dy - 2, r - 2, V2)
    for dx, dy, r in ((-10, -39, 5), (2, -50, 6), (12, -38, 4), (-16, -36, 3)):
        bola(d, bx + dx - 2, by + dy - 1, r - 1, V3)
    azar = random.Random(bx)
    px = f.load()
    for _ in range(46):
        fx, fy = bx + azar.randrange(-22, 23), by + azar.randrange(-56, -22)
        if px[fx, fy][3] and px[fx + 1, fy][3] and px[fx, fy + 1][3] and px[fx - 1, fy][3] and px[fx, fy - 1][3]:
            P(d, [(fx, fy), (fx + 1, fy), (fx, fy + 1)], A1)
            d.point((fx, fy), fill=A2 if azar.random() < 0.6 else A3)
    pegar(c, contornear(f, h("#2f4f3a")))
    return c.crop((0, 0, ANCHO, ALTO)) if c.getbbox()[3] <= ALTO else c


def patio_banco_asiento():
    """El asiento del banco de plaza (tapa las piernas del que está sentado)."""
    x0, y0, x1, y1 = BANCO
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, y0 - 3, x1, y0, M4, h("#f3c795"), M3)
    R(d, x0, y0 + 1, x1, y0 + 2, M3)
    R(d, x0, y0 + 2, x1, y0 + 2, M2)
    for px in (x0 + 3, x1 - 5):
        R(d, px, y0 + 3, px + 2, y1, M1)
        R(d, px, y0 + 3, px, y1, M2)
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
    # --- el edificio: pared crema de ladrillo pintado, techo de tejas, zócalo de piedra
    muro, muro2 = h("#fae3ae"), h("#f0cf90")
    R(d, 0, 0, ANCHO - 1, 95, muro)
    for j, y in enumerate(range(12, 88, 8)):
        for x in range(-12 if j % 2 else 0, ANCHO, 24):
            if azar.random() < 0.55:
                R(d, x + 1, y + 7, x + 22, y + 7, muro2)
                R(d, x + 23, y + 1, x + 23, y + 7, muro2)
    teja, teja2, teja3 = h("#d9824e"), h("#b9623a"), h("#eda06a")
    R(d, 0, 0, ANCHO - 1, 10, teja)
    for x in range(0, ANCHO, 6):
        R(d, x, 0, x, 9, teja2)
        R(d, x + 1, 0, x + 2, 9, teja3)
        R(d, x + 1, 10, x + 4, 10, teja)
    R(d, 0, 4, ANCHO - 1, 4, teja2)
    R(d, 0, 11, ANCHO - 1, 11, TINTA)
    R(d, 0, 12, ANCHO - 1, 13, mezclar(muro, M3, 0.35))
    R(d, 0, 86, ANCHO - 1, 86, C1)
    R(d, 0, 87, ANCHO - 1, 95, C3)
    for x in range(0, ANCHO, 20):
        R(d, x, 87, x, 95, h("#c4a582"))
    R(d, 0, 91, ANCHO - 1, 91, h("#c4a582"))

    # --- el patio: baldosas color arena
    b1, b2, bj = h("#f1d7a6"), h("#ecca94"), h("#dcb47e")
    piso_baldosas(img, 96, ALTO - 1, 16, b1, b2, bj, damero=False, semilla=4)
    d = ImageDraw.Draw(img)
    R(d, 0, 96, ANCHO - 1, 96, TINTA)
    R(d, 0, 97, ANCHO - 1, 98, mezclar(b1, SOMBRA, 0.2))
    # --- el pasto del grupo de estudio
    x0, y0, x1, y1 = PASTO
    pasto, pasto2, pasto3 = h("#b4cf88"), h("#c6dc9a"), V2
    with trazo(img, h("#5d8a50")) as d:
        R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, pasto)
    d = ImageDraw.Draw(img)
    # cordón de piedritas
    for x in range(x0 - 1, x1 + 2, 6):
        R(d, x, y0 - 2, x + 4, y0 - 1, C2)
        R(d, x, y1 + 2, x + 4, y1 + 3, C2)
        R(d, x, y1 + 3, x + 4, y1 + 3, C3)
    for y in range(y0 - 1, y1 + 2, 6):
        R(d, x1 + 2, y, x1 + 3, y + 4, C2)
        R(d, x0 - 3, y, x0 - 2, y + 4, C2)
    for _ in range(90):
        gx, gy = azar.randrange(x0 + 3, x1 - 3), azar.randrange(y0 + 3, y1 - 2)
        col = pasto2 if azar.random() < 0.6 else pasto3
        P(d, [(gx, gy), (gx + 1, gy - 1), (gx + 2, gy)], col)
    for _ in range(16):
        fx, fy = azar.randrange(x0 + 4, x1 - 4), azar.randrange(y0 + 4, y1 - 4)
        col = A1 if azar.random() < 0.7 else C1
        P(d, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], col)
        d.point((fx, fy), fill=A3 if col == A1 else A1)
    # la lona del grupo, con los apuntes (bloque (100, 214) de 26x10)
    with trazo(img, h("#b08a3a")) as d:
        R(d, 66, 190, 134, 233, A2)
        for yy in range(190, 234, 8):
            R(d, 66, yy, 134, yy + 1, A3)
        for xx in range(66, 135, 8):
            R(d, xx, 190, xx + 1, 233, A3)
        R(d, 66, 232, 134, 233, A1)
        R(d, 133, 190, 134, 233, A1)
    with trazo(img) as d:
        R(d, 88, 205, 99, 213, C1)
        R(d, 101, 206, 112, 213, C1)
        R(d, 108, 203, 113, 208, R2)
    d = ImageDraw.Draw(img)
    for yy in (207, 209, 211):
        R(d, 90, yy, 97, yy, C3)
        R(d, 103, yy + 1, 106, yy + 1, C3)
    R(d, 108, 203, 108, 208, R1)
    R(d, 92, 209, 96, 209, A1)          # algo resaltado en amarillo
    with trazo(img) as d:
        R(d, 80, 217, 83, 221, ROJO)   # un termo y un mate
        R(d, 80, 216, 83, 216, C3)
        R(d, 86, 219, 88, 221, M2)
        R(d, 116, 222, 124, 226, V2)   # una mochila tirada
        R(d, 116, 222, 124, 222, V3)

    # --- la fachada: ventanas, puertas, cartelera, bebedero, kiosco
    for cx in (120, 360):
        ventana(img, cx - 14, 30, cx + 13, 53, arboles=False)
        with trazo(img) as d:      # jardinera con flores amarillas
            R(d, cx - 15, 58, cx + 14, 61, BARRO)
            R(d, cx - 15, 58, cx + 14, 58, M4)
            for fx in range(cx - 13, cx + 13, 5):
                bola(d, fx + 1, 55, 2, V2)
                d.point((fx + 1, 53), fill=A1)
                d.point((fx, 54), fill=A1)
                d.point((fx + 2, 55), fill=A3)
    for cx, nombre, tonos in PUERTAS:
        patio_puerta(img, cx, nombre, tonos)
    # toldito sobre la puerta del buffet
    with trazo(img) as d:
        toldo(d, 274, 44, 325, 5)
    corcho(img, 218, 36, 253, 59, semilla=9, rifa=True)       # cartelera: bloque (236, 60) de 36x24
    # farolitos entre las puertas
    for fx in (34, 108, 210, 262, 338):
        with trazo(img) as d:
            R(d, fx, 22, fx + 4, 23, M1)
            R(d, fx + 1, 24, fx + 3, 28, A3)
            R(d, fx, 29, fx + 4, 29, M1)
            d.point((fx + 2, 26), fill=C1)
    # bebedero: bloque (356, 100) de 12x16
    with trazo(img) as d:
        caja(d, 353, 91, 359, 99, C2, C1, C3)
        R(d, 352, 98, 360, 99, C3)
        caja(d, 350, 86, 362, 90, C2, C1, C3)
        R(d, 352, 87, 360, 88, h("#bfe0e6"))
        R(d, 360, 83, 361, 85, VIOLETA)
        P(d, [(359, 83), (358, 82), (357, 82), (356, 83), (355, 84), (355, 85), (355, 86)], h("#e8f6f8"))
    sombra_rect(img, 352, 101, 364, 102, 0.2)
    # el kiosco de fotocopias: bloque (414, 100) de 54x44
    kx0, kx1, ky0, ky1 = 387, 440, 56, 99
    with trazo(img) as d:
        caja(d, kx0, ky0 + 10, kx1, ky1, h("#f6d9a0"), A3, A0)
        # la abertura, con la fotocopiadora adentro
        R(d, kx0 + 4, ky0 + 20, kx1 - 4, ky0 + 31, M1)
        caja(d, kx0 + 8, ky0 + 22, kx0 + 26, ky0 + 31, C2, C1, C3)
        R(d, kx0 + 10, ky0 + 24, kx0 + 20, ky0 + 25, VIOLETA)
        d.point((kx0 + 23, ky0 + 24), fill=V2)
        d.point((kx0 + 23, ky0 + 26), fill=A1)
        R(d, kx0 + 30, ky0 + 26, kx0 + 40, ky0 + 31, C1)      # resmas
        R(d, kx0 + 30, ky0 + 28, kx0 + 40, ky0 + 28, C3)
        R(d, kx0 + 42, ky0 + 24, kx0 + 46, ky0 + 31, A2)
        # el mostrador
        R(d, kx0 - 1, ky0 + 32, kx1 + 1, ky0 + 34, M4)
        R(d, kx0 - 1, ky0 + 35, kx1 + 1, ky0 + 35, M2)
        # el frente con tablitas
        for x in range(kx0 + 6, kx1 - 2, 7):
            R(d, x, ky0 + 37, x, ky1 - 1, h("#e8c078"))
        # listas de precios pegadas
        R(d, kx0 + 6, ky0 + 37, kx0 + 14, ky1 - 2, C1)
        R(d, kx0 + 8, ky0 + 39, kx0 + 12, ky0 + 39, C3)
        R(d, kx1 - 16, ky0 + 37, kx1 - 8, ky1 - 2, A2)
        R(d, kx1 - 14, ky0 + 39, kx1 - 10, ky0 + 39, A0)
        # cartel
        caja(d, kx0 + 4, ky0 + 10, kx1 - 4, ky0 + 19, C1, None, C3)
        texto(d, kx0 + 8, ky0 + 12, "FOTOCOPIAS", M1)
    with trazo(img) as d:
        toldo(d, kx0 - 3, ky0, kx1 + 3, 8)
    sombra_rect(img, kx0 + 2, 101, kx1 + 3, 102, 0.2)
    # macetas contra la pared
    with trazo(img) as d:
        maceta_flores(d, 138, 99)
        maceta_flores(d, 206, 99, R2)
        maceta_flores(d, 262, 99)
        maceta_flores(d, 20, 99, C1)
    # enredadera en la esquina izquierda
    with trazo(img, h("#2f4f3a")) as d:
        for ky in range(14, 84, 5):
            ancho = 3 + (ky * 7) % 6
            bola(d, 2 + ancho // 2, ky, 3, V2)
            bola(d, 1 + ancho, ky + 2, 2, V1)
            d.point((2, ky - 1), fill=V3)
    # una bici apoyada a la derecha del kiosco
    with trazo(img) as d:
        for wx in (453, 469):
            d.ellipse([wx - 6, 88, wx + 6, 100], outline=M1)
        d.line([(453, 94), (460, 86), (468, 86), (469, 94)], fill=A1)
        d.line([(460, 86), (462, 94), (453, 94)], fill=A1)
        R(d, 458, 84, 462, 84, M1)
        R(d, 466, 82, 470, 82, M1)
        R(d, 468, 82, 468, 86, M1)

    # --- el banco de plaza: respaldo al fondo, asiento en capa
    x0, y0, x1, y1 = BANCO
    with trazo(img) as d:
        for px in (x0 + 3, x1 - 5):
            R(d, px, y0 - 16, px + 2, y0 - 3, M2)
        caja(d, x0, y0 - 16, x1, y0 - 13, M4, h("#f3c795"), M3)
        caja(d, x0, y0 - 11, x1, y0 - 8, M4, h("#f3c795"), M3)
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 4, y1 + 3, 0.2)
    # --- canteros y sombras de los árboles
    for bx, by in ARBOLES:
        with trazo(img) as d:
            d.ellipse([bx - 12, by - 6, bx + 12, by + 4], fill=h("#c99a66"))
            d.ellipse([bx - 10, by - 5, bx + 10, by + 3], fill=h("#b9824e"))
        import math
        elipse = [(round(bx + 16 + 22 * math.cos(t / 12 * math.pi)), round(by + 3 + 6 * math.sin(t / 12 * math.pi)))
                  for t in range(24)]
        tenir(img, elipse, SOMBRA, 0.18)
    # hojitas y flores amarillas caídas
    d = ImageDraw.Draw(img)
    for _ in range(34):
        bx, by = ARBOLES[azar.randrange(2)]
        fx, fy = bx + azar.randrange(-34, 40), by + azar.randrange(-22, 16)
        if 0 <= fx < ANCHO - 1 and 104 < fy < 256:
            d.point((fx, fy), fill=A1)
            d.point((fx + 1, fy), fill=A2)
    # --- el cerco de arbustos de este lado, con la entrada en el medio
    with trazo(img, h("#2f4f3a")) as d:
        for a, b in ((-4, 212), (268, 484)):
            R(d, a, 262, b, ALTO - 1, V2)
            for x in range(a + 4, b, 9):
                bola(d, x, 262, 5, V2)
            for x in range(a + 4, b, 9):
                bola(d, x - 1, 260, 3, V3)
                d.point((x + 3, 265), fill=V1)
                d.point((x - 3, 267), fill=V1)
    d = ImageDraw.Draw(img)
    for x in range(6, ANCHO, 14):
        if not 208 < x < 272:
            P(d, [(x, 263), (x - 1, 264), (x + 1, 264), (x, 265)], A1)
            d.point((x, 264), fill=A3)
    capas = []
    for i, (bx, by) in enumerate(ARBOLES):
        arbol, esq = recortar(patio_arbol(bx, by))
        capas.append((f"patio_arbol_{i + 1}", arbol, esq, by))
    asiento, esq = recortar(patio_banco_asiento())
    capas.append(("patio_banco_asiento", asiento, esq, BANCO[3]))
    sueltos = {"patio_arbol": recortar(patio_arbol(60, 80))[0], "patio_banco_asiento": asiento,
               "patio_paloma": patio_paloma()}
    return img, capas, sueltos


# =================================================================================
#  BUFFET
# =================================================================================
BUFFET_PISO = 120
MOSTRADOR = (90, 102, 389, 127)          # bloque (240, 128) de 300x26
VITRINA = (305, 112, 354, 125)           # bloque (330, 126) de 50x14
MESAS_BUFFET = [(100, 210), (380, 214)]  # bloques de 40x14
HELADERA = (370, 30, 419, 113)
PRECIOS = (150, 40, 239, 95)


def medialuna(d, x, y):
    R(d, x + 1, y, x + 4, y, NAR)
    R(d, x, y + 1, x + 5, y + 1, A1)
    d.point((x, y + 2), fill=NAR)
    d.point((x + 5, y + 2), fill=NAR)
    d.point((x + 2, y), fill=A2)


def buffet_mostrador():
    """El mostrador entero (tapa al del buffet de la cintura para abajo), con la vitrina de medialunas."""
    x0, y0, x1, y1 = MOSTRADOR
    yt = 94                               # borde de atrás de la tabla
    c = capa()
    d = ImageDraw.Draw(c)
    # tabla (se ve de arriba) y frente de madera con tableros
    caja(d, x0, yt, x1, yt + 15, C2, C1, C3)
    R(d, x0, yt + 16, x1, yt + 17, C3)
    R(d, x0, yt + 17, x1, yt + 17, h("#c4a582"))
    caja(d, x0 + 1, yt + 18, x1 - 1, y1, M3, M4, M2)
    for x in range(x0 + 6, x1 - 30, 37):
        if not VITRINA[0] - 36 < x < VITRINA[2]:
            caja(d, x, yt + 21, x + 30, y1 - 3, M3, M2, M4)
    R(d, x0 + 1, y1 - 1, x1 - 1, y1, M2)
    c = contornear(c)
    d = ImageDraw.Draw(c)
    # la vitrina: vidrio en el frente del mostrador, con dos estantes de medialunas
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
    pegar(c, contornear(o))
    # cosas sobre la tabla (lejos del medio, donde atiende el del buffet)
    o = capa()
    do = ImageDraw.Draw(o)
    # caja registradora
    caja(do, 268, yt - 5, 284, yt + 5, VIOLETA2, C1, VIOLETA)
    R(do, 270, yt - 3, 278, yt - 1, V3)
    R(do, 271, yt + 2, 281, yt + 3, C1)
    # Cocas cerradas en fila (a la izquierda)
    for bx in range(100, 148, 6):
        R(do, bx, yt - 3, bx + 2, yt + 6, M1)
        R(do, bx, yt + 1, bx + 2, yt + 2, ROJO)
        R(do, bx + 1, yt - 5, bx + 1, yt - 4, M1)
        do.point((bx + 1, yt - 6), fill=A1)
        do.point((bx, yt - 2), fill=M3)
    # servilletero y azucarero
    caja(do, 170, yt + 2, 177, yt + 8, A1, A2, A0)
    R(do, 171, yt, 176, yt + 1, C1)
    # campana de vidrio con una torta amarilla
    R(do, 196, yt + 6, 212, yt + 7, C3)
    do.ellipse([197, yt - 4, 211, yt + 8], fill=VIDRIO)
    R(do, 200, yt + 2, 208, yt + 5, A1)
    R(do, 200, yt + 1, 208, yt + 1, C1)
    do.point((204, yt), fill=ROJO)
    do.point((199, yt - 1), fill=C1)
    # florero en la punta derecha
    R(do, 372, yt + 1, 376, yt + 7, R2)
    R(do, 372, yt + 1, 372, yt + 7, R3)
    for fx, fy in ((371, yt - 3), (375, yt - 5), (378, yt - 2)):
        P(do, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], A1)
        do.point((fx, fy), fill=A3)
        do.point((fx, fy + 2), fill=V2)
    pegar(c, contornear(o))
    return c


def buffet_mesa(mx, my):
    """Mesa redonda con mantel amarillo y dos banquitos metidos abajo (bloque de 40x14 con base en my)."""
    c = capa()
    d = ImageDraw.Draw(c)
    # banquitos
    for bx in (mx - 15, mx + 8):
        R(d, bx, my - 7, bx + 7, my - 5, R2)
        R(d, bx, my - 7, bx + 7, my - 7, R3)
        R(d, bx + 1, my - 4, bx + 1, my - 1, M2)
        R(d, bx + 6, my - 4, bx + 6, my - 1, M2)
    R(d, mx - 1, my - 10, mx + 1, my - 1, M2)
    R(d, mx - 4, my - 1, mx + 4, my - 1, M2)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    d.ellipse([mx - 20, my - 23, mx + 19, my - 9], fill=A0)
    d.ellipse([mx - 20, my - 25, mx + 19, my - 11], fill=A2)
    d.ellipse([mx - 16, my - 24, mx + 12, my - 14], fill=A3)
    # florerito y servilletero
    R(d, mx - 2, my - 21, mx + 1, my - 17, C1)
    d.point((mx - 1, my - 23), fill=R2)
    d.point((mx, my - 24), fill=A1)
    d.point((mx - 2, my - 24), fill=A1)
    R(d, mx + 6, my - 19, mx + 10, my - 17, C1)
    pegar(c, contornear(o))
    return c


def armar_buffet():
    img = capa()
    pared = h("#fbe6b4")
    pared_lisa(img, BUFFET_PISO - 1, pared)
    d = ImageDraw.Draw(img)
    # azulejos blancos y amarillos en la parte de abajo de la pared
    for j, y in enumerate(range(82, 114, 8)):
        for i, x in enumerate(range(0, ANCHO, 8)):
            R(d, x, y, x + 7, y + 7, C1 if (i + j) % 2 else A2)
            R(d, x + 7, y, x + 7, y + 7, C3 if (i + j) % 2 else A1)
    R(d, 0, 80, ANCHO - 1, 81, A0)
    zocalo(img, 114, 119)
    piso_baldosas(img, BUFFET_PISO, ALTO - 1, 16, h("#f6e3bd"), h("#eebf7c"), h("#dba864"), damero=True)
    d = ImageDraw.Draw(img)
    R(d, 0, BUFFET_PISO, ANCHO - 1, BUFFET_PISO, h("#b97c4b"))
    # ventana a la izquierda y su luz
    ventana(img, 18, 22, 72, 62)
    luz_ventana(img, 28, 84, 128, 162, corr=36, k=0.45)
    # banderines
    for x in range(4, ANCHO, 12):
        yy = 7 + (2 if (x // 12) % 4 in (1, 2) else 0) + (1 if (x // 12) % 4 == 2 else 0)
        col = (A1, R2, C1, V3)[(x // 12) % 4]
        d.polygon([(x, yy), (x + 6, yy), (x + 3, yy + 6)], fill=col)
        d.line([(x - 6, yy - 1), (x + 6, yy - 1)], fill=M2)
    # la pizarra de precios
    x0, y0, x1, y1 = PRECIOS
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, M3, M4, M2)
        R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, PIZ)
        texto(d, x0 + 37, y0 + 7, "MENU", A2)
        R(d, x0 + 30, y0 + 14, x1 - 30, y0 + 14, A2)
        for i in range(4):
            yy = y0 + 20 + i * 8
            R(d, x0 + 8, yy, x0 + 40 - (i % 2) * 9, yy, C1)
            R(d, x0 + 10, yy + 2, x0 + 28 + (i % 3) * 4, yy + 2, PIZ2)
            R(d, x1 - 20, yy, x1 - 10, yy, A2 if i != 2 else R3)
        medialuna(d, x1 - 16, y0 + 7)
    # repisa con tazas, frascos y la cafetera
    with trazo(img) as d:
        R(d, 252, 62, 356, 63, M4)
        R(d, 252, 64, 356, 64, M2)
        R(d, 256, 65, 257, 68, M2)
        R(d, 351, 65, 352, 68, M2)
        for i, tx in enumerate(range(256, 300, 9)):
            R(d, tx, 57, tx + 5, 61, (C1, A2, R3, C1, A1)[i])
            d.point((tx + 6, 59), fill=C3)
        for i, fx in enumerate((306, 316, 326)):
            caja(d, fx, 50, fx + 6, 61, (A2, R3, V3)[i], C1, (A0, R2, V2)[i])
            R(d, fx, 49, fx + 6, 49, M2)
        # cafetera
        caja(d, 338, 44, 352, 61, R2, R3, R1)
        R(d, 341, 52, 349, 58, OSC)
        R(d, 343, 55, 347, 58, C1)
        R(d, 341, 47, 343, 48, A1)
        R(d, 252, 34, 300, 35, M4)
        R(d, 252, 36, 300, 36, M2)
        for i, px in enumerate(range(256, 296, 10)):
            R(d, px, 26, px + 6, 33, (V2, A1, R2, M3)[i])
            R(d, px + 2, 23, px + 4, 25, (V2, A1, R2, M3)[i])
            R(d, px, 29, px + 6, 30, C1)
    reloj(img, 326, 28)
    # la heladera roja con las cuarenta Cocas cerradas
    x0, y0, x1, y1 = HELADERA
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1, ROJO, R2, R1)
        R(d, x0 + 3, y0 + 2, x1 - 3, y0 + 9, C1)
        R(d, x0 + 10, y0 + 5, x1 - 10, y0 + 6, ROJO)
        R(d, x0 + 14, y0 + 4, x1 - 14, y0 + 7, ROJO)
        R(d, x0 + 4, y0 + 12, x1 - 4, y1 - 8, VIDRIO)
        for fy in range(y0 + 14, y1 - 18, 12):
            R(d, x0 + 4, fy + 10, x1 - 4, fy + 10, C3)
            for bx in range(x0 + 6, x1 - 6, 5):
                R(d, bx, fy + 2, bx + 2, fy + 9, M1)
                R(d, bx, fy + 5, bx + 2, fy + 6, ROJO)
                d.point((bx + 1, fy + 1), fill=A1)
                d.point((bx + 1, fy), fill=M1)
        for k in range(5):
            d.point((x0 + 7 + k, y0 + 22 - k), fill=C1)
            d.point((x0 + 10 + k, y0 + 22 - k), fill=C1)
        R(d, x1 - 6, y0 + 40, x1 - 5, y0 + 56, C2)
        R(d, x0 + 4, y1 - 5, x1 - 4, y1 - 3, R1)
    d = ImageDraw.Draw(img)
    R(d, x1 + 2, y0 + 3, x1 + 3, y1, mezclar(pared, M3, 0.3))
    # lámparas colgantes
    for lx in (130, 240, 350):
        with trazo(img) as d:
            R(d, lx, 4, lx, 12, M1)
            d.polygon([(lx - 6, 19), (lx + 6, 19), (lx + 3, 13), (lx - 3, 13)], fill=A1)
            R(d, lx - 2, 13, lx, 14, A3)
            R(d, lx - 2, 20, lx + 2, 20, C1)
    planta(img, 464, 126)
    # tacho y pizarrón de vereda a la izquierda (fuera de la zona caminable)
    with trazo(img) as d:
        caja(d, 6, 232, 22, 254, M3, M4, M2)
        R(d, 8, 234, 20, 250, PIZ)
        texto(d, 9, 236, "HOY", A2)
        medialuna(d, 11, 244)
    sombra_rect(img, 8, 255, 25, 256, 0.2)
    # sombras del mostrador y de las mesas
    sombra_rect(img, MOSTRADOR[0] + 3, MOSTRADOR[3] + 1, MOSTRADOR[2] + 3, MOSTRADOR[3] + 3, 0.2)
    for mx, my in MESAS_BUFFET:
        tenir(img, [(mx - 16, my - 3), (mx + 20, my - 3), (mx + 23, my), (mx + 18, my + 3), (mx - 14, my + 3)],
              SOMBRA, 0.2)
    frente(img)
    capas = []
    most, esq = recortar(buffet_mostrador())
    capas.append(("buffet_mostrador", most, esq, MOSTRADOR[3] + 1))
    sueltos = {"buffet_mostrador": most}
    for i, (mx, my) in enumerate(MESAS_BUFFET):
        mesa, esq = recortar(buffet_mesa(mx, my))
        capas.append((f"buffet_mesa (mesa {i})", mesa, esq, my))
        sueltos["buffet_mesa"] = mesa
    return img, capas, sueltos


# =================================================================================
#  BIBLIOTECA
# =================================================================================
BIBLIO_PISO = 100
ESTANTES = list(range(16, 460, 64))            # 7 estantes de 56x56 desde y=40
MESAS_BIBLIO = [(155, 164), (300, 210)]        # bloques de 120x14
ESCRITORIO_B = (387, 110, 432, 123)            # bloque (410, 124) de 46x14
LOMOS = [h(c) for c in ("#a8434a", "#e07a7a", "#f2c14e", "#f7d97e", "#6f9a5a", "#3f6b4a", "#c98552",
                        "#9c5b3a", "#8a87b8", "#4b4e7a", "#f3e6cf", "#e8913a", "#d49a2e")]


def estante(img, x, azar):
    with trazo(img) as d:
        caja(d, x, 40, x + 55, 95, M2, M3, M1)
        R(d, x, 38, x + 55, 39, M4)
        for fila in range(3):
            y0 = 42 + fila * 18
            R(d, x + 2, y0, x + 53, y0 + 15, M1)
            bx = x + 3
            while bx < x + 51:
                ancho = min(azar.randrange(3, 6), x + 53 - bx)
                alto = azar.randrange(10, 15)
                col = LOMOS[azar.randrange(len(LOMOS))]
                if azar.random() < 0.08 and bx < x + 40:       # unos libros acostados
                    for k in range(3):
                        cc = LOMOS[azar.randrange(len(LOMOS))]
                        R(d, bx, y0 + 13 - k * 3, bx + 9, y0 + 15 - k * 3, cc)
                        R(d, bx, y0 + 15 - k * 3, bx + 9, y0 + 15 - k * 3, mezclar(cc, OSC, 0.3))
                    bx += 11
                    continue
                R(d, bx, y0 + 16 - alto, bx + ancho - 1, y0 + 15, col)
                R(d, bx, y0 + 16 - alto, bx, y0 + 15, mezclar(col, C1, 0.35))
                if ancho > 3:
                    R(d, bx + 1, y0 + 19 - alto, bx + ancho - 2, y0 + 19 - alto, mezclar(col, C1, 0.6))
                bx += ancho
            R(d, x + 2, y0 + 16, x + 53, y0 + 17, M3)
            R(d, x + 2, y0 + 16, x + 53, y0 + 16, M4)


def biblio_mesa(mx, my, k):
    """Mesa larga de lectura (bloque de 120x14 con base en my); los que leen quedan atrás."""
    x0, x1 = mx - 60, mx + 59
    yt = my - 18
    c = capa()
    d = ImageDraw.Draw(c)
    for px in (x0 + 2, x1 - 4):
        R(d, px, yt + 11, px + 2, my - 1, M2)
        R(d, px, yt + 11, px, my - 1, M3)
    R(d, x0 + 5, my - 5, x1 - 5, my - 4, M2)
    caja(d, x0, yt, x1, yt + 7, M4, h("#f3c795"), M3)
    R(d, x0, yt + 8, x1, yt + 10, M3)
    R(d, x0, yt + 10, x1, yt + 10, M2)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    # lámpara de lectura en el medio (pantalla amarilla)
    R(d, mx - 1, yt - 6, mx, yt + 2, A0)
    R(d, mx - 3, yt + 2, mx + 2, yt + 3, A0)
    d.polygon([(mx - 6, yt - 6), (mx + 5, yt - 6), (mx + 3, yt - 11), (mx - 4, yt - 11)], fill=A1)
    R(d, mx - 3, yt - 11, mx - 1, yt - 9, A3)
    # libros en las puntas (lejos de donde se sientan)
    if k == 0:
        R(d, x0 + 4, yt - 1, x0 + 14, yt + 1, R2)
        R(d, x0 + 5, yt - 4, x0 + 13, yt - 2, V2)
        R(d, x0 + 4, yt + 2, x0 + 14, yt + 4, A1)
        R(d, x1 - 16, yt + 1, x1 - 5, yt + 5, C1)
        R(d, x1 - 11, yt + 1, x1 - 11, yt + 5, C3)
    else:
        R(d, x0 + 4, yt + 1, x0 + 15, yt + 5, C1)
        R(d, x0 + 9, yt + 1, x0 + 9, yt + 5, C3)
        R(d, x1 - 14, yt - 1, x1 - 4, yt + 1, VIOLETA)
        R(d, x1 - 13, yt + 2, x1 - 3, yt + 4, R2)
    pegar(c, contornear(o))
    return c


def biblio_escritorio():
    """El escritorio de la bibliotecaria (la tapa de la cintura para abajo)."""
    x0, y0, x1, y1 = ESCRITORIO_B
    yt = 101
    c = capa()
    d = ImageDraw.Draw(c)
    caja(d, x0, yt, x1, yt + 7, M4, h("#f3c795"), M3)
    caja(d, x0 + 1, yt + 8, x1 - 1, y1, M3, M4, M2)
    R(d, x0 + 4, yt + 11, x1 - 4, y1 - 3, M2)
    cartel(d, (x0 + x1) // 2 + 1, yt + 11, "SILENCIO", C1, R1)
    c = contornear(c)
    o = capa()
    d = ImageDraw.Draw(o)
    R(d, x0 + 3, yt - 2, x0 + 11, yt, V2)           # pila de libros
    R(d, x0 + 2, yt + 1, x0 + 12, yt + 3, R2)
    R(d, x1 - 6, yt - 3, x1 - 3, yt + 3, A1)        # lapicero
    d.point((x1 - 5, yt - 5), fill=R2)
    d.point((x1 - 4, yt - 6), fill=V2)
    pegar(c, contornear(o))
    return c


def armar_biblioteca():
    img = capa()
    pared = h("#f8e4b6")
    pared_lisa(img, BIBLIO_PISO - 1, pared)
    zocalo(img, 95, 99)
    d = ImageDraw.Draw(img)
    # alfombra verde suave con rombos, y un borde de madera contra la pared
    alf, alf2, alf3 = h("#c3cf96"), h("#b4c287"), h("#d2dca8")
    R(d, 0, BIBLIO_PISO, ANCHO - 1, ALTO - 1, alf)
    for j, y in enumerate(range(BIBLIO_PISO + 6, ALTO, 10)):
        for x in range(5 if j % 2 else 0, ANCHO, 10):
            P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], alf2)
            d.point((x + 5, y), fill=alf3)
    R(d, 0, BIBLIO_PISO, ANCHO - 1, BIBLIO_PISO, h("#8ea06a"))
    R(d, 0, BIBLIO_PISO + 1, ANCHO - 1, BIBLIO_PISO + 1, alf2)
    # ventanitas altas (arriba de los estantes) y su luz en la alfombra
    azar = random.Random(7)
    for x in (22, 86, 342, 406):
        ventana(img, x, 8, x + 43, 30, arboles=False)
    luz_ventana(img, 30, 68, 104, 126, corr=26, k=0.45)
    luz_ventana(img, 94, 132, 104, 126, corr=26, k=0.45)
    for x in ESTANTES:
        estante(img, x, azar)
    # cositas arriba de los estantes del medio (el medidor de RUIDO va en 160..306 x 30..38: queda libre)
    with trazo(img) as d:
        bola(d, 160, 33, 4, A1)              # un globo terráqueo
        bola(d, 159, 32, 2, V3)
        R(d, 159, 38, 161, 38, M2)
    with trazo(img) as d:
        maceta_flores(d, 314, 38)
    # sombras
    sombra_rect(img, 0, BIBLIO_PISO + 1, ANCHO - 1, BIBLIO_PISO + 2, 0.12)
    for mx, my in MESAS_BIBLIO:
        sombra_rect(img, mx - 56, my + 1, mx + 63, my + 3, 0.2)
        sombra_rect(img, mx - 54, my - 6, mx + 54, my, 0.25)
    x0, y0, x1, y1 = ESCRITORIO_B
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 2, 0.2)
    # carrito de libros contra la pared derecha (fuera de la zona caminable)
    with trazo(img) as d:
        caja(d, 456, 150, 476, 176, M3, M4, M2)
        for fy in (153, 165):
            R(d, 458, fy, 474, fy + 8, M1)
            for i, bx in enumerate(range(459, 473, 3)):
                R(d, bx, fy + 1 + (i % 2), bx + 1, fy + 8, LOMOS[(i * 3 + fy) % len(LOMOS)])
        R(d, 457, 177, 459, 178, OSC)
        R(d, 473, 177, 475, 178, OSC)
    with trazo(img) as d:                      # puf amarillo en el rincón izquierdo
        d.ellipse([4, 228, 24, 244], fill=A0)
        d.ellipse([4, 226, 24, 240], fill=A1)
        d.ellipse([7, 227, 18, 234], fill=A2)
    sombra_rect(img, 8, 246, 26, 247, 0.2)
    frente(img)
    capas = []
    sueltos = {}
    for i, (mx, my) in enumerate(MESAS_BIBLIO):
        mesa, esq = recortar(biblio_mesa(mx, my, i))
        capas.append((f"biblio_mesa_{i + 1}", mesa, esq, my))
        sueltos[f"biblio_mesa_{i + 1}"] = mesa
    esc, esq = recortar(biblio_escritorio())
    capas.append(("biblio_escritorio", esc, esq, ESCRITORIO_B[3] + 1))
    sueltos["biblio_escritorio"] = esc
    return img, capas, sueltos


# =================================================================================
#  PARROQUIA
# =================================================================================
PARR_PISO = 130
BANCOS_P = [90, 150, 330, 390]                 # bloques (x, 232) de 44x10
PUERTA_P = (34, 70, 77, 133)
MESA_P = (330, 140, 399, 153)
CAJA_P = (352, 132, 371, 139)


def vitral(img, x0, y0, x1, y1):
    """Ventana en arco con vidrios de colores cálidos."""
    cx = (x0 + x1) // 2
    r = (x1 - x0) // 2
    with trazo(img) as d:
        d.ellipse([x0, y0, x1, y0 + 2 * r], fill=C3)
        R(d, x0, y0 + r, x1, y1, C3)
        d.ellipse([x0 + 2, y0 + 2, x1 - 2, y0 + 2 * r - 2], fill=A3)
        R(d, x0 + 2, y0 + r, x1 - 2, y1 - 2, A3)
        colores = [A1, R3, A2, NAR, C1, V3, A1, R2, A2, VIOLETA2]
        k = 0
        for yy in range(y0 + r, y1 - 2, 9):
            for xx in (x0 + 2, cx + 1):
                R(d, xx, yy, xx + r - 3, min(yy + 7, y1 - 3), colores[k % len(colores)])
                k += 1
        # el sol en el arco
        bola(d, cx, y0 + r - 2, 5, A1)
        bola(d, cx, y0 + r - 2, 3, C1)
        R(d, cx, y0 + 2, cx, y1 - 2, M2)
        R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 2, C2)


def parroquia_banco(cx, y1):
    """Banco de iglesia visto de atrás (bloque de 44x10 con base en y1): tapa a quien pase por detrás."""
    c = capa()
    d = ImageDraw.Draw(c)
    x0, x1 = cx - 22, cx + 21
    caja(d, x0 + 2, y1 - 19, x1 - 2, y1 - 4, M3, M4, M2)
    R(d, x0 + 5, y1 - 15, x1 - 5, y1 - 7, M2)
    R(d, x0 + 6, y1 - 14, x1 - 5, y1 - 7, M3)
    caja(d, x0 + 1, y1 - 21, x1 - 1, y1 - 19, M4, h("#f3c795"), M3)
    for px in (x0, x1 - 2):
        caja(d, px, y1 - 22, px + 2, y1 - 1, M3, M4, M2)
    R(d, x0 + 3, y1 - 3, x1 - 3, y1 - 3, M2)
    P(d, [(cx, y1 - 13), (cx, y1 - 12), (cx, y1 - 11), (cx, y1 - 10), (cx, y1 - 9), (cx - 1, y1 - 12), (cx + 1, y1 - 12)], A1)
    return contornear(c)


def parroquia_caja():
    """La caja amarilla de las rifas (20x8 como en el script) con un taco que asoma."""
    c = capa(22, 13)
    d = ImageDraw.Draw(c)
    R(d, 5, 1, 14, 4, C1)
    R(d, 5, 3, 14, 3, C3)
    caja(d, 1, 4, 20, 11, A1, A2, A0)
    R(d, 7, 6, 14, 6, M1)
    P(d, [(10, 8), (9, 9), (11, 9), (10, 10)], ROJO)
    return contornear(c)


def armar_parroquia():
    img = capa()
    pared = h("#fbeac0")
    pared_lisa(img, PARR_PISO - 1, pared)
    d = ImageDraw.Draw(img)
    # friso de piedra clara
    R(d, 0, 104, ANCHO - 1, 104, C1)
    R(d, 0, 105, ANCHO - 1, 124, C2)
    for x in range(0, ANCHO, 24):
        R(d, x, 105, x, 114, C3)
        R(d, x + 12, 115, x + 12, 124, C3)
    R(d, 0, 114, ANCHO - 1, 114, C3)
    zocalo(img, 125, 129)
    # piso de baldosas en damero suave y la alfombra del pasillo central
    piso_baldosas(img, PARR_PISO, ALTO - 1, 16, h("#eac59a"), h("#dfb080"), h("#cf9c6c"), damero=True)
    d = ImageDraw.Draw(img)
    R(d, 0, PARR_PISO, ANCHO - 1, PARR_PISO, h("#b97c4b"))
    with trazo(img, h("#8a3640")) as d:
        R(d, 214, 131, 266, ALTO - 1, h("#c95f5c"))
        R(d, 216, 131, 217, ALTO - 1, A1)
        R(d, 263, 131, 264, ALTO - 1, A1)
        for yy in range(138, ALTO, 14):
            P(d, [(240, yy - 2), (239, yy - 1), (241, yy - 1), (238, yy), (242, yy), (239, yy + 1), (241, yy + 1),
                  (240, yy + 2)], R2)
    # el nicho iluminado con la cruz (cruz: 237..242 x 34..69, travesaño 229..250 x 42..47)
    with trazo(img, h("#d8bd9c")) as d:
        d.ellipse([212, 10, 267, 64], fill=A3)
        R(d, 212, 37, 267, 96, A3)
        d.ellipse([218, 16, 261, 58], fill=C1)
        R(d, 218, 37, 261, 96, C1)
    d = ImageDraw.Draw(img)
    for k, (dx, dy) in enumerate(((-18, -6), (18, -6), (-21, 8), (21, 8), (-12, -18), (12, -18), (0, -24))):
        P(d, [(240 + dx, 45 + dy), (240 + dx + (1 if dx > 0 else -1 if dx < 0 else 0), 45 + dy - 1)], A2)
    with trazo(img) as d:
        caja(d, 237, 34, 242, 69, M2, M3, M1)
        caja(d, 229, 42, 250, 47, M2, M3, M1)
        R(d, 238, 43, 241, 46, M3)
    # mesita debajo de la cruz, con mantel, velas y flores amarillas
    with trazo(img) as d:
        caja(d, 216, 100, 263, 128, C1, None, C3)
        R(d, 216, 100, 263, 104, C1)
        R(d, 216, 105, 263, 105, C3)
        for x in range(218, 263, 6):
            R(d, x, 126, x + 2, 128, A1)
        P(d, [(240, 111), (240, 112), (240, 113), (240, 114), (240, 115), (240, 116), (239, 113), (241, 113),
              (238, 113), (242, 113)], A1)
    with trazo(img) as d:
        for vx in (222, 256):
            R(d, vx, 91, vx + 1, 99, C1)
            R(d, vx - 1, 99, vx + 2, 100, A1)
            d.point((vx, 89), fill=NAR)
            d.point((vx, 88), fill=A2)
            d.point((vx + 1, 90), fill=A2)
        R(d, 237, 94, 242, 100, R2)
        R(d, 237, 94, 237, 100, R3)
        for fx, fy in ((236, 90), (240, 87), (244, 90), (239, 92), (243, 93)):
            P(d, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], A1)
            d.point((fx, fy), fill=A3)
    sombra_rect(img, 218, 130, 266, 131, 0.2)
    # vitrales a los costados y su luz de colores en el piso
    for x in (148, 302):
        vitral(img, x, 22, x + 29, 88)
    luz_ventana(img, 152, 178, 136, 170, corr=30, k=0.4)
    luz_ventana(img, 306, 332, 136, 170, corr=30, k=0.4)
    # cartel de la misión
    with trazo(img) as d:
        caja(d, 92, 34, 132, 62, C1, None, C3)
        texto(d, 101, 38, "MISION", R1)
        texto(d, 103, 46, "CHACO", M1)
        bola(d, 112, 56, 2, A1)
        R(d, 96, 56, 106, 56, A2)
        R(d, 118, 56, 128, 56, A2)
        d.point((112, 32), fill=R1)
    # la puerta abierta (de ahí viene Oco): luz de afuera y la hoja abierta hacia adentro
    x0, y0, x1, y1 = PUERTA_P
    with trazo(img) as d:
        caja(d, x0, y0, x1, y1 - 4, M3, M4, M2)
        R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 4, A3)
        R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 26, CIELO2)
        R(d, x0 + 3, y0 + 3, x1 - 3, y0 + 12, CIELO1)
        # árboles y vereda afuera
        bola(d, x1 - 10, y0 + 30, 7, V2)
        bola(d, x1 - 12, y0 + 28, 4, V3)
        R(d, x1 - 10, y0 + 37, x1 - 9, y0 + 46, M2)
        R(d, x0 + 3, y0 + 46, x1 - 3, y1 - 4, h("#f1d7a6"))
        R(d, x0 + 3, y0 + 46, x1 - 3, y0 + 46, V2)
        # la hoja de la puerta, abierta contra la izquierda
        caja(d, x0 + 3, y0 + 3, x0 + 11, y1 - 4, M3, M4, M2)
        R(d, x0 + 5, y0 + 8, x0 + 9, y0 + 28, M2)
        R(d, x0 + 5, y0 + 34, x0 + 9, y1 - 9, M2)
        d.point((x0 + 10, y0 + 32), fill=A1)
    tenir(img, [(x0 + 12, PARR_PISO), (x1 - 2, PARR_PISO), (x1 + 34, 168), (x0 + 40, 168)], SOL, 0.45)
    # la mesa del fondo (la caja de las rifas va en sprite aparte)
    x0, y0, x1, y1 = MESA_P
    with trazo(img) as d:
        R(d, x0 + 2, y0 + 3, x0 + 4, y1, M2)
        R(d, x1 - 4, y0 + 3, x1 - 2, y1, M2)
        caja(d, x0, y0 - 8, x1, y0, M4, h("#f3c795"), M3)
        R(d, x0, y0 + 1, x1, y0 + 2, M3)
        # mantelito y una alcancía
        R(d, x0 + 6, y0 - 8, x0 + 16, y0 + 4, C1)
        R(d, x0 + 6, y0 + 4, x0 + 16, y0 + 4, A1)
        R(d, x1 - 14, y0 - 10, x1 - 6, y0 - 4, V2)
        R(d, x1 - 14, y0 - 10, x1 - 6, y0 - 10, V3)
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 2, 0.2)
    sombra_rect(img, x0 + 5, y0 + 3, x1 - 5, y1, 0.22)
    # velas votivas a la derecha y planta
    with trazo(img) as d:
        caja(d, 424, 108, 452, 128, M3, M4, M2)
        R(d, 422, 106, 454, 107, M4)
        for i, vx in enumerate(range(426, 452, 5)):
            R(d, vx, 100 - (i % 2) * 2, vx + 1, 105, (C1, ROJO, C1, A2, ROJO, C1)[i])
            d.point((vx, 98 - (i % 2) * 2), fill=NAR)
            d.point((vx, 97 - (i % 2) * 2), fill=A2)
    corcho(img, 410, 44, 452, 74, semilla=3)
    planta(img, 466, 134)
    # sombras de los bancos
    for cx in BANCOS_P:
        sombra_rect(img, cx - 19, 233, cx + 25, 235, 0.2)
    frente(img, hueco=None)
    capas = []
    banco, _ = recortar(parroquia_banco(100, 100))
    for cx in BANCOS_P:
        b, esq = recortar(parroquia_banco(cx, 231))
        capas.append((f"parroquia_banco (x={cx})", b, esq, 232))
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
