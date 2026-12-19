#!/usr/bin/env python3
"""El cuarto de Rena (el hub) -- 480x270. Versión 2: mucho más lleno y más "de ella".

Regenera todo con:  python3 arte/fuentes/escenario_cuarto.py

Qué tiene que tener el cuarto de Rena (lo dijo Oco): CUADROS DE ARTE, COSAS DE PELÍCULAS (pósters y
objetos), DIBUJOS SUYOS pegados en la pared, VESTIDOS y MUCHA ROPA. Y amarillo, que le encanta.
Para que no se confunda con el living del cumple de Facu (madera en tablas, pared a rayas crema):
acá el piso es parquet en espiga, la pared es amarilla con margaritas, y la alfombra es una flor.

Respeta las posiciones de scripts/zonas/cuarto/habitacion.gd. Los `bloque` tienen el origen ABAJO AL
CENTRO: un bloque en (x, y) de tamaño (w, h) ocupa x - w/2 .. x + w/2,  y - h .. y. Las constantes de
abajo ya están pasadas a rectángulos (x0, y0, x1, y1) inclusivos.

Orden por Y: todo lo que está pintado en el fondo queda SIEMPRE detrás de Rena. Por eso lo alto va
contra la pared del fondo (base en y <= 119), o adentro de una de las tres capas sueltas (cama,
mesita, escritorio), o en los bordes donde Rena no llega. Lo que está tirado en el piso es chato.

Salidas (arte/escenarios/cuarto/), con los mismos nombres que usa el código:
  cuarto_fondo.png              todo lo fijo junto (para mirar)
  capas/cuarto_base.png         el fondo SIN cama, mesita ni escritorio
  capas/cama.png, mesita.png, escritorio.png    (el script imprime la esquina de cada una)
  corcho.png (228x62), marco_vacio.png, marco_brilla.png (28x20)
  vela_apagada.png (4x9), vela_prendida.png (8x9, 2 cuadros), buzon_vacio.png, buzon_con_carta.png (20x16)
  preview_cuarto.png            armado con Rena y Duna, a 1x y a 3x
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "cuarto"
ANCHO, ALTO = 480, 270

# --- Geometría de habitacion.gd (rectángulos inclusivos) -----------------------------------------
PISO_Y = 116
LIMITES = (30, 116, 449, 255)
VENTANA = (28, 26, 87, 75)
CORCHO = (126, 28, 353, 89)
MARCO = (28, 20)
PUERTA = (412, 50, 451, 115)
BUZON = (384, 76, 403, 91)
CAMA = (34, 146, 125, 195)        # AGRANDADA: bloque (80, 196) de 92x50 (antes 78x40)
MESITA = (139, 154, 160, 171)
ESCRITORIO = (338, 174, 401, 199)
ZONAS = 11


def pos_marco(i):
    return (CORCHO[0] + 16 + (i % 6) * 39, CORCHO[1] + 26 + (i // 6) * 30)


# --- Paleta: rampas de 4 tonos (oscuro -> claro), todas cálidas ------------------------------------
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def tn(*hs):
    return [h(x) for x in hs]


TINTA, OSC = h("#4a2f2a"), h("#2e1f1f")
MAD = tn("#6b3e2e", "#9c5b3a", "#c98552", "#e8b07a")
MADC = tn("#a8683e", "#c98552", "#e8b07a", "#f4cc9a")        # madera clara
AMA = tn("#c98a2a", "#f2c14e", "#f7d97e", "#fff1c1")
CRE = tn("#d8bd9c", "#f3e6cf", "#fff8e8", "#ffffff")
ROS = tn("#b8507c", "#e284a8", "#f6b8cc", "#fde3e8")
ROSP = tn("#d9818a", "#f4b6b0", "#fbd6cf", "#fff0ea")
ROJ = tn("#8f2f3a", "#cf4a4a", "#ee7d6e", "#f9b9a6")
VER = tn("#3f6b4a", "#6f9a5a", "#a8c483", "#cfe09a")
LIL = tn("#7c62a8", "#a48ad4", "#c7b3ea", "#ebe0fa")
AZU = tn("#2f3557", "#4b4e7a", "#8a87b8", "#c0c8f0")
CEL = tn("#6f78b8", "#98a2dc", "#c0c8f0", "#e6eafc")
TER = tn("#a8553a", "#cf7a52", "#e8a070", "#f6c69a")
NAR = tn("#c96a2a", "#f09a4a", "#f7c07e", "#fde3b8")
TUR = tn("#3f7a78", "#6aa8a0", "#a4d0c0", "#d6ecd8")           # turquesa apagado
PARED = tn("#e6b85c", "#f5d27c", "#fbe3a0", "#fff1c1")
PISO = tn("#c08450", "#d6995e", "#e2ad70", "#edc086")
VACIO = (0, 0, 0, 0)
SOL = h("#ffe78a")
SOMBRA = h("#6b3540")


# --- Herramientas ------------------------------------------------------------------------------------
def capa(w=ANCHO, alto=ALTO):
    return Image.new("RGBA", (w, alto), VACIO)


def R(d, x0, y0, x1, y1, c):
    if x1 >= x0 and y1 >= y0:
        d.rectangle([x0, y0, x1, y1], fill=c)


def P(d, puntos, c):
    for x, y in puntos:
        d.point((x, y), fill=c)


def hsh(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 1023


def contornear(img, color=TINTA):
    w, alto = img.size
    src = img.load()
    out = img.copy()
    px = out.load()
    caja = img.getbbox()
    if not caja:
        return out
    for y in range(max(0, caja[1] - 1), min(alto, caja[3] + 1)):
        for x in range(max(0, caja[0] - 1), min(w, caja[2] + 1)):
            if src[x, y][3]:
                continue
            if ((x + 1 < w and src[x + 1, y][3]) or (x > 0 and src[x - 1, y][3])
                    or (y + 1 < alto and src[x, y + 1][3]) or (y > 0 and src[x, y - 1][3])):
                px[x, y] = color
    return out


def mezclar(c, hacia, k):
    return tuple(round(c[i] + (hacia[i] - c[i]) * k) for i in range(3)) + (c[3],)


def tenir(img, poligono, hacia, k):
    """Tiñe con un tono plano (aclara u oscurece) los píxeles opacos dentro del polígono."""
    mascara = Image.new("1", img.size, 0)
    ImageDraw.Draw(mascara).polygon(poligono, fill=1)
    m, px = mascara.load(), img.load()
    xs = [p[0] for p in poligono]
    ys = [p[1] for p in poligono]
    for y in range(max(0, min(ys)), min(img.size[1], max(ys) + 1)):
        for x in range(max(0, min(xs)), min(img.size[0], max(xs) + 1)):
            if m[x, y] and px[x, y][3]:
                px[x, y] = mezclar(px[x, y], hacia, k)


def sombra_rect(img, x0, y0, x1, y1, k=0.2):
    tenir(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], SOMBRA, k)


def pegar(dest, src, xy=(0, 0)):
    dest.alpha_composite(src, xy)


def poner(img, pintar, borde=TINTA):
    """Pinta un objeto en su propia capa, lo contornea y lo pega."""
    c = capa(*img.size)
    pintar(ImageDraw.Draw(c))
    pegar(img, contornear(c, borde) if borde else c)


def caja3(d, x0, y0, x1, y1, t):
    """Caja con luz arriba/izquierda y sombra abajo/derecha."""
    R(d, x0, y0, x1, y1, t[2])
    R(d, x0, y0, x1, y0, t[3])
    R(d, x0, y0, x0, y1, t[3])
    R(d, x0 + 1, y1, x1, y1, t[1])
    R(d, x1, y0 + 1, x1, y1, t[1])


def florcita(d, x, y, petalo, centro):
    P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], petalo)
    d.point((x, y), fill=centro)


# --- Pared y piso --------------------------------------------------------------------------------------
def pintar_pared(img):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, PISO_Y - 1, PARED[1])
    px = img.load()
    # revoque: granito claro y oscuro
    for y in range(4, 93):
        for x in range(ANCHO):
            v = hsh(x, y, 5)
            if v < 60:
                px[x, y] = PARED[2]
            elif v > 990:
                px[x, y] = h("#efc76e")
    # empapelado de margaritas en tresbolillo, con hojitas
    for fila, y in enumerate(range(9, 92, 11)):
        for x in range(8 if fila % 2 else 0, ANCHO, 16):
            florcita(d, x, y, PARED[3], h("#e9a83e"))
            d.point((x + 2, y + 2), fill=h("#c9c070"))
            d.point((x - 8, y + 5), fill=PARED[2])
    # moldura de arriba y su sombra
    R(d, 0, 0, ANCHO - 1, 1, MAD[3])
    R(d, 0, 2, ANCHO - 1, 2, MAD[2])
    R(d, 0, 3, ANCHO - 1, 3, PARED[0])
    # friso de tablitas crema con guarda rosa
    R(d, 0, 92, ANCHO - 1, 92, PARED[0])
    R(d, 0, 93, ANCHO - 1, 94, CRE[2])
    R(d, 0, 95, ANCHO - 1, 95, ROSP[1])
    R(d, 0, 96, ANCHO - 1, 96, CRE[0])
    R(d, 0, 97, ANCHO - 1, 109, CRE[1])
    for x in range(7, ANCHO, 8):
        R(d, x, 97, x, 109, CRE[0])
        R(d, x + 1, 97, x + 1, 109, CRE[2])
    R(d, 0, 110, ANCHO - 1, 110, MAD[3])
    R(d, 0, 111, ANCHO - 1, 114, MAD[2])
    R(d, 0, 115, ANCHO - 1, 115, MAD[1])


def pintar_piso(img):
    """Parquet en espiga (zigzag), con cada tablita de un tono un poco distinto."""
    px = img.load()
    banda = 20
    tonos = [PISO[2], PISO[2], h("#dfa96c"), h("#e6b478"), PISO[2], h("#dba266"), h("#dea568"), h("#e4b074")]
    junta = h("#cf955c")
    for y in range(PISO_Y, ALTO):
        for x in range(ANCHO):
            b, xx = divmod(x, banda)
            u = 2 * (y - PISO_Y) + (xx if b % 2 == 0 else banda - 1 - xx)
            tabla, r = divmod(u, 12)
            if r < 2 or xx == 0:
                px[x, y] = junta
            else:
                c = tonos[hsh(b, tabla, 3) % len(tonos)]
                v = hsh(x, y, 9)
                if v < 30:
                    c = PISO[3]
                elif v > 1000:
                    c = junta
                elif r == 2 or r == 3:
                    c = mezclar(c, PISO[3], 0.3)      # canto de arriba, que agarra luz
                px[x, y] = c
    d = ImageDraw.Draw(img)
    R(d, 0, PISO_Y, ANCHO - 1, PISO_Y, MAD[0])
    R(d, 0, PISO_Y + 1, ANCHO - 1, PISO_Y + 1, PISO[0])
    # el borde de adelante del cuarto
    R(d, 0, ALTO - 4, ANCHO - 1, ALTO - 4, TINTA)
    R(d, 0, ALTO - 3, ANCHO - 1, ALTO - 1, MAD[0])


# --- Ventana -------------------------------------------------------------------------------------------
def dibujar_ventana(img):
    x0, y0, x1, y1 = VENTANA

    def marco(d):
        caja3(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, MAD[0:1] + MAD[1:])
        gx0, gy0, gx1, gy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
        R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, MAD[1])
        # cielo de tarde en franjas planas con borde dentado
        franjas = [("#f2b8a8", 0), ("#f9cfa6", 7), ("#fbe0a6", 15), ("#fff1c1", 24)]
        for col, dy in franjas:
            R(d, gx0, gy0 + dy, gx1, gy1, h(col))
        for k in range(1, len(franjas)):
            for x in range(gx0, gx1 + 1):
                if hsh(x // 2, k, 1) % 3 == 0:
                    d.point((x, gy0 + franjas[k][1]), fill=h(franjas[k - 1][0]))
                if hsh(x // 3, k, 2) % 4 == 0:
                    d.point((x, gy0 + franjas[k][1] - 1), fill=h(franjas[k][0]))
        for nx, ny, largo in ((gx0 + 4, gy0 + 4, 13), (gx0 + 30, gy0 + 9, 16), (gx0 + 36, gy0 + 3, 9), (gx0 + 12, gy0 + 13, 8)):
            R(d, nx + 2, ny - 1, nx + largo - 3, ny - 1, CRE[2])
            R(d, nx, ny, nx + largo, ny, CRE[2])
            R(d, nx + 1, ny + 1, nx + largo - 1, ny + 1, ROSP[1])
        # el sol bajo, con halo
        sx, sy = gx0 + 15, gy0 + 28
        d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=h("#fde9a8"))
        d.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=AMA[2])
        d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=CRE[2])
        # lomas, árboles y casitas a contraluz
        for x in range(gx0, gx1 + 1):
            alto = 7 + (1 if (x - gx0) % 26 < 14 else 0) + (1 if 4 < (x - gx0) % 26 < 10 else 0)
            R(d, x, gy1 - alto + 1, x, gy1, h("#e4bd78"))
        for ax, r in ((gx0 + 33, 5), (gx0 + 41, 4), (gx0 + 48, 6), (gx0 + 26, 3)):
            d.ellipse([ax - r, gy1 - 4 - r, ax + r, gy1 - 4 + r], fill=VER[1])
            d.ellipse([ax - r, gy1 - 5 - r, ax + r - 2, gy1 - 6 + r - 2], fill=VER[2])
            d.point((ax - 1, gy1 - 6 - r + 2), fill=VER[3])
        R(d, gx0, gy1 - 2, gx1, gy1, VER[1])
        R(d, gx0, gy1 - 2, gx0 + 26, gy1 - 2, VER[2])
        R(d, gx0 + 3, gy1 - 7, gx0 + 9, gy1 - 3, CRE[1])
        R(d, gx0 + 2, gy1 - 9, gx0 + 10, gy1 - 8, TER[1])
        R(d, gx0 + 4, gy1 - 10, gx0 + 8, gy1 - 10, TER[2])
        d.point((gx0 + 6, gy1 - 5), fill=AMA[1])
        for fx in range(gx0 + 1, gx0 + 26, 3):
            d.point((fx, gy1 - 1), fill=[AMA[2], ROS[2], CRE[3]][fx % 3])
        # travesaños
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        R(d, mx, gy0, mx + 1, gy1, MAD[2])
        R(d, mx, gy0, mx, gy1, MAD[3])
        R(d, gx0, my, gx1, my + 1, MAD[2])
        R(d, gx0, my, gx1, my, MAD[3])
        for k in range(5):
            P(d, [(gx0 + 2 + k, gy0 + 6 - k), (gx0 + 5 + k, gy0 + 6 - k), (mx + 4 + k, gy0 + 6 - k)], CRE[3])
        # alféizar
        R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 1, MAD[3])
        R(d, x0 - 2, y1 + 2, x1 + 2, y1 + 3, MAD[2])
        R(d, x0 - 1, y1 + 4, x1 + 1, y1 + 4, MAD[1])
    poner(img, marco)

    # el jazmín en maceta y un frasquito con pinceles, sobre el alféizar
    def jazmin(d):
        px = x1 - 17
        R(d, px, y1 - 5, px + 8, y1 - 4, TER[2])
        R(d, px + 1, y1 - 3, px + 7, y1, TER[1])
        R(d, px + 6, y1 - 3, px + 7, y1, TER[0])
        hojas = [(px + 1, y1 - 8, 4), (px + 5, y1 - 9, 4), (px + 3, y1 - 13, 4), (px + 7, y1 - 13, 3), (px - 1, y1 - 12, 3)]
        for hx, hy, r in hojas:
            d.ellipse([hx - r + 2, hy - r + 2, hx + r, hy + r], fill=VER[0])
        for hx, hy, r in hojas:
            d.ellipse([hx - r + 2, hy - r + 2, hx + r - 2, hy + r - 2], fill=VER[1])
        P(d, [(px + 1, y1 - 10), (px + 5, y1 - 15), (px + 8, y1 - 12)], VER[2])
        for fx, fy in ((px, y1 - 13), (px + 4, y1 - 10), (px + 7, y1 - 15), (px + 3, y1 - 16), (px + 8, y1 - 8)):
            florcita(d, fx, fy, CRE[3], AMA[1])
    poner(img, jazmin)

    def frasco(d):
        fx = x0 + 6
        R(d, fx, y1 - 5, fx + 4, y1, CEL[2])
        R(d, fx, y1 - 5, fx, y1, CEL[3])
        R(d, fx + 1, y1 - 11, fx + 1, y1 - 6, MAD[2])
        R(d, fx + 3, y1 - 9, fx + 3, y1 - 6, MAD[1])
        d.point((fx + 1, y1 - 12), fill=ROJ[1])
        d.point((fx + 3, y1 - 10), fill=AMA[1])
    poner(img, frasco)

    # barral y cortinas de gasa con florcitas, atadas con cinta amarilla
    def barral(d):
        R(d, x0 - 12, y0 - 7, x1 + 12, y0 - 6, MAD[1])
        R(d, x0 - 12, y0 - 7, x1 + 12, y0 - 7, MAD[2])
        R(d, x0 - 14, y0 - 8, x0 - 13, y0 - 5, AMA[1])
        R(d, x1 + 13, y0 - 8, x1 + 14, y0 - 5, AMA[1])
    poner(img, barral)
    for lado in (-1, 1):
        def cortina(d, lado=lado):
            borde = x0 - 10 if lado < 0 else x1 + 10
            ata = y0 + 34
            for y in range(y0 - 5, y1 + 14):
                if y < ata:
                    ancho = 17 - (y - (y0 - 5)) * 8 // (ata - (y0 - 5))
                else:
                    ancho = 9 + min(5, (y - ata) * 5 // 14)
                xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)
                R(d, xa, y, xb, y, CRE[2])
                for k, col in ((2, CRE[1]), (5, CRE[1]), (8, CRE[0]), (12, CRE[1]), (3, CRE[3]), (9, CRE[3])):
                    if k < ancho:
                        d.point((xa + k if lado < 0 else xb - k, y), fill=col)
                d.point((xb if lado < 0 else xa, y), fill=AMA[3])
                if hsh(y, lado + 2, 4) % 5 == 0 and ancho > 6:
                    d.point((xa + 1 + hsh(y, 7, lado + 3) % (ancho - 2), y), fill=AMA[2])
            yb = y1 + 13
            for k in range(0, 15, 4):
                d.point((borde + k if lado < 0 else borde - k, yb), fill=VACIO)
            xa, xb = (borde, borde + 9) if lado < 0 else (borde - 9, borde)
            R(d, xa, ata - 1, xb, ata - 1, AMA[2])
            R(d, xa, ata, xb, ata, AMA[1])
        poner(img, cortina, h("#b08a66"))


# --- Lucecitas y tira de polaroids ----------------------------------------------------------------------
def dibujar_lucecitas(img):
    d = ImageDraw.Draw(img)
    ganchos = list(range(-8, ANCHO + 80, 80))
    for a, b in zip(ganchos, ganchos[1:]):
        medio = (a + b) / 2
        for x in range(a, b + 1):
            if not 0 <= x < ANCHO:
                continue
            t = (x - medio) / 40.0
            y = 4 + round(4 * (1 - t * t))
            d.point((x, y), fill=MAD[0])
            if (x - a) % 10 == 5:
                col = [AMA[1], AMA[1], ROSP[1], AMA[2]][((x - a) // 10 + a // 80) % 4]
                d.point((x, y + 1), fill=MAD[1])
                R(d, x - 1, y + 2, x + 1, y + 3, col)
                d.point((x, y + 2), fill=CRE[3])
                d.point((x, y + 4), fill=AMA[0] if col != ROSP[1] else ROSP[0])


def dibujar_polaroids(img, x0=132, x1=348, y=15):
    """Un hilo con polaroids y entradas de cine colgadas con brochecitos, arriba del corcho."""
    d = ImageDraw.Draw(img)
    for x in range(x0, x1 + 1):
        t = (x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        d.point((x, y + round(2 * (1 - t * t))), fill=CRE[0])
    escenas = [(CEL[2], VER[2]), (NAR[2], TER[1]), (ROS[2], LIL[1]), (AMA[2], VER[1]), (AZU[1], AMA[2]),
               (TUR[2], CRE[1]), (ROSP[1], MAD[1]), (LIL[2], ROS[1]), (NAR[3], ROJ[1])]
    for k, xx in enumerate(range(x0 + 8, x1 - 8, 24)):
        t = (xx + 4 - (x0 + x1) / 2) / ((x1 - x0) / 2)
        yy = y + round(2 * (1 - t * t)) + 1 + (k % 2)
        a, b = escenas[k % len(escenas)]

        def pola(d, xx=xx, yy=yy, a=a, b=b, k=k):
            if k % 4 == 3:
                # entrada de cine
                R(d, xx - 1, yy + 1, xx + 9, yy + 6, AMA[2])
                R(d, xx + 1, yy + 2, xx + 5, yy + 2, TER[1])
                R(d, xx + 1, yy + 4, xx + 4, yy + 4, TER[1])
                R(d, xx + 7, yy + 1, xx + 7, yy + 6, AMA[0])
            else:
                R(d, xx, yy, xx + 8, yy + 9, CRE[2])
                R(d, xx + 1, yy + 1, xx + 7, yy + 6, a)
                R(d, xx + 1, yy + 4, xx + 7, yy + 6, b)
                d.point((xx + 2 + k % 4, yy + 2), fill=CRE[3])
                R(d, xx + 3 + k % 3, yy + 3, xx + 3 + k % 3, yy + 5, MAD[0] if k % 2 else ROJ[1])
        poner(img, pola, h("#b08a66"))
        R(d, xx + 3, yy - 1, xx + 4, yy + 1, [ROJ[1], AMA[1], VER[1]][k % 3])


# --- Cuadros de arte, pósters de películas y dibujos suyos ----------------------------------------------
def cuadro(img, x, y, w, alto, tipo, marco=AMA):
    def pintar(d):
        caja3(d, x, y, x + w - 1, y + alto - 1, marco)
        a, b, c, e = x + 2, y + 2, x + w - 3, y + alto - 3
        if tipo == "girasoles":
            R(d, a, b, c, e, TUR[2])
            for yy in range(b, e + 1):
                for xx in range(a, c + 1):
                    if hsh(xx, yy, 11) % 5 == 0:
                        d.point((xx, yy), fill=TUR[3])
            R(d, a, e - 4, c, e, AMA[1])
            R(d, a, e - 4, c, e - 4, AMA[0])
            mx = (a + c) // 2
            R(d, mx - 2, e - 7, mx + 2, e - 2, AMA[2])
            R(d, mx + 1, e - 7, mx + 2, e - 2, AMA[0])
            for fx, fy in ((mx - 4, b + 4), (mx + 3, b + 3), (mx, b + 2), (mx - 2, b + 7), (mx + 5, b + 7), (mx - 6, b + 8)):
                R(d, fx - 1, fy - 1, fx + 1, fy + 1, AMA[1])
                P(d, [(fx - 2, fy), (fx + 2, fy), (fx, fy - 2), (fx, fy + 2)], NAR[1])
                d.point((fx, fy), fill=MAD[0])
            P(d, [(mx - 1, e - 9), (mx + 1, e - 10), (mx + 3, e - 8), (mx - 3, e - 9)], VER[1])
        elif tipo == "noche":
            R(d, a, b, c, e, AZU[1])
            for yy in range(b, e + 1):
                for xx in range(a, c + 1):
                    v = (xx * 2 + round(3 * math.sin((xx + yy * 2) / 3.0)) + yy * 3) % 9
                    if v < 2:
                        d.point((xx, yy), fill=CEL[1])
                    elif v == 4:
                        d.point((xx, yy), fill=AZU[0])
            for sx, sy in ((a + 4, b + 3), (a + 11, b + 2), (a + 17, b + 5), (c - 3, b + 3), (a + 8, b + 7)):
                if sx < c and sy < e - 3:
                    florcita(d, sx, sy, AMA[2], CRE[3])
            d.ellipse([c - 6, b + 1, c - 1, b + 6], fill=AMA[1])
            R(d, a, e - 3, c, e, AZU[0])
            for xx in range(a + 6, c, 4):
                d.point((xx, e - 2), fill=AMA[1])
            R(d, a + 2, b + 4, a + 3, e, OSC)
            R(d, a + 1, b + 8, a + 4, e, OSC)
            d.point((a + 2, b + 3), fill=OSC)
        elif tipo == "nenufares":
            R(d, a, b, c, e, TUR[1])
            for yy in range(b, e + 1):
                for xx in range(a, c + 1):
                    v = hsh(xx // 2, yy, 13) % 7
                    if v == 0:
                        d.point((xx, yy), fill=CEL[1])
                    elif v == 1:
                        d.point((xx, yy), fill=VER[2])
                    elif v == 2:
                        d.point((xx, yy), fill=LIL[2])
            for k, xx in enumerate(range(a + 2, c - 2, 5)):
                yy = b + 2 + (k * 5) % max(1, (e - b - 3))
                R(d, xx, yy + 1, xx + 3, yy + 1, VER[1])
                R(d, xx + 1, yy, xx + 2, yy, ROS[2] if k % 2 else CRE[3])
        elif tipo == "recortes":
            R(d, a, b, c, e, CRE[1])
            mx, my = (a + c) // 2, (b + e) // 2
            d.ellipse([a + 1, b + 1, mx, my + 1], fill=ROJ[1])
            R(d, mx + 1, b + 1, c - 1, my - 1, AZU[2])
            d.polygon([(mx - 2, e - 1), (mx + 3, my), (c - 1, e - 1)], fill=AMA[1])
            R(d, a + 1, my + 3, a + 4, e - 1, VER[1])
            P(d, [(mx + 3, b + 3), (mx + 5, b + 4), (c - 3, b + 2)], CRE[3])
        elif tipo == "retrato":
            R(d, a, b, c, e, TER[1])
            for yy in range(b, e + 1):
                for xx in range(a, c + 1):
                    if hsh(xx, yy, 17) % 6 == 0:
                        d.point((xx, yy), fill=TER[2])
            mx = (a + c) // 2
            R(d, mx - 3, b + 2, mx + 3, e, MAD[0])               # pelo
            R(d, mx - 2, b + 3, mx + 2, b + 8, h("#f6d3b8"))      # cara
            R(d, mx - 4, e - 3, mx + 4, e, CEL[1])               # ropa
            P(d, [(mx - 1, b + 5), (mx + 1, b + 5)], OSC)
            d.point((mx, b + 7), fill=ROJ[1])
            P(d, [(mx + 3, b + 6)], CRE[3])                       # la perla
    poner(img, pintar)
    d = ImageDraw.Draw(img)
    R(d, x + 2, y + alto + 1, x + w, y + alto + 1, PARED[0])
    R(d, x + w + 1, y + 2, x + w + 1, y + alto + 1, PARED[0])


def poster(img, x, y, tipo, w=20, alto=28):
    def pintar(d):
        R(d, x, y, x + w - 1, y + alto - 1, CRE[2])
        a, b, c, e = x + 1, y + 1, x + w - 2, y + alto - 2
        mx = (a + c) // 2
        if tipo == "luna":            # romántica: una luna enorme y dos siluetas
            R(d, a, b, c, e, AZU[1])
            for k in range(9):
                d.point((a + 1 + hsh(k, 1, 21) % (w - 4), b + 1 + hsh(k, 2, 22) % 12), fill=CRE[3])
            d.ellipse([mx - 6, b + 3, mx + 6, b + 15], fill=AMA[3])
            d.ellipse([mx - 6, b + 3, mx + 4, b + 13], fill=CRE[3])
            P(d, [(mx - 2, b + 7), (mx + 2, b + 10)], AMA[2])
            R(d, a, e - 9, c, e - 6, AZU[0])
            R(d, mx - 3, e - 14, mx - 2, e - 9, OSC)
            R(d, mx + 1, e - 13, mx + 2, e - 9, OSC)
            d.point((mx - 3, e - 15), fill=OSC)
            d.point((mx + 2, e - 14), fill=OSC)
            d.point((mx - 1, e - 11), fill=OSC)
            d.point((mx, e - 11), fill=OSC)
            R(d, a, e - 5, c, e, CRE[1])
            R(d, a + 2, e - 4, c - 2, e - 3, AZU[1])
            R(d, a + 4, e - 1, c - 4, e - 1, ROJ[1])
        elif tipo == "rayos":         # musical: rayos, estrella y título
            for yy in range(b, e - 5):
                for xx in range(a, c + 1):
                    ang = math.atan2(yy - (b + 9), xx - mx)
                    d.point((xx, yy), fill=ROJ[1] if int((ang + math.pi) * 8 / math.pi) % 2 else ROJ[2])
            d.ellipse([mx - 4, b + 5, mx + 4, b + 13], fill=AMA[2])
            R(d, mx - 1, b + 6, mx, b + 12, OSC)
            R(d, mx - 3, b + 9, mx + 2, b + 9, OSC)
            P(d, [(mx - 2, b + 13), (mx + 1, b + 13), (mx - 1, b + 5)], OSC)
            R(d, a, e - 5, c, e, AMA[1])
            R(d, a + 2, e - 4, c - 2, e - 3, ROJ[0])
            R(d, a + 5, e - 1, c - 5, e - 1, CRE[3])
        elif tipo == "playa":         # de verano: sol naranja, palmera
            R(d, a, b, c, e, ROSP[1])
            R(d, a, b, c, b + 6, NAR[2])
            d.ellipse([mx - 5, b + 5, mx + 5, b + 15], fill=NAR[1])
            for yy in (b + 9, b + 12):
                R(d, mx - 5, yy, mx + 5, yy, ROSP[1])
            R(d, a, e - 10, c, e - 6, TUR[1])
            R(d, a, e - 10, c, e - 10, TUR[3])
            R(d, a + 3, b + 8, a + 3, e - 7, OSC)
            P(d, [(a + 1, b + 8), (a + 2, b + 7), (a + 4, b + 7), (a + 5, b + 8), (a + 6, b + 9), (a + 1, b + 9), (a + 4, b + 6)], VER[0])
            R(d, a, e - 5, c, e, CRE[2])
            R(d, a + 2, e - 4, c - 3, e - 3, TER[1])
            R(d, a + 2, e - 1, c - 6, e - 1, AZU[2])
        elif tipo == "clasica":       # en blanco y sepia, con una cara
            R(d, a, b, c, e, h("#e6d2b0"))
            R(d, mx - 5, b + 2, mx + 5, e - 7, MAD[0])
            R(d, mx - 3, b + 5, mx + 3, b + 13, CRE[1])
            R(d, mx - 4, b + 3, mx + 4, b + 5, MAD[1])
            P(d, [(mx - 2, b + 8), (mx + 1, b + 8)], OSC)
            R(d, mx - 1, b + 11, mx, b + 11, ROJ[1])
            R(d, mx - 5, b + 14, mx + 5, e - 7, OSC)
            P(d, [(mx - 1, b + 14), (mx, b + 15), (mx + 1, b + 14)], CRE[3])
            R(d, a + 2, e - 5, c - 2, e - 4, MAD[0])
            R(d, a + 4, e - 2, c - 4, e - 2, AMA[0])
    poner(img, pintar, h("#8a6450"))
    d = ImageDraw.Draw(img)
    # chinches y sombra
    P(d, [(x + 1, y + 1), (x + w - 2, y + 1)], ROJ[1])
    R(d, x + 1, y + alto + 1, x + w, y + alto + 1, PARED[0])
    R(d, x + w + 1, y + 1, x + w + 1, y + alto + 1, PARED[0])


def dibujo(img, x, y, tema, cinta, w=12, alto=15):
    """Una hoja con un dibujo a lápiz de Rena, pegada con cinta de color."""
    def pintar(d):
        R(d, x, y, x + w - 1, y + alto - 1, CRE[2])
        R(d, x + w - 1, y + 1, x + w - 1, y + alto - 1, CRE[1])
        g, mx, my = MAD[1], x + w // 2, y + alto // 2
        if tema == "flor":
            R(d, mx, my, mx, y + alto - 3, VER[1])
            for dx, dy in ((0, -3), (-2, -1), (2, -1), (-1, 1), (1, 1)):
                R(d, mx + dx - 1, my + dy - 2, mx + dx, my + dy - 1, AMA[1])
            d.point((mx, my - 2), fill=TER[1])
            P(d, [(mx - 1, my + 3), (mx + 1, my + 2)], VER[1])
        elif tema == "cara":
            d.ellipse([mx - 3, my - 4, mx + 2, my + 2], outline=g)
            P(d, [(mx - 2, my - 2), (mx, my - 2)], g)
            R(d, mx - 1, my, mx, my, ROJ[1])
            P(d, [(mx - 4, my - 4), (mx - 4, my - 2), (mx - 4, my), (mx - 4, my + 2), (mx + 3, my - 3), (mx + 3, my - 1), (mx + 3, my + 1)], NAR[1])
            R(d, mx - 3, my + 3, mx + 2, my + 4, g)
        elif tema == "perra":
            P(d, [(mx - 3, my - 4), (mx - 3, my - 3), (mx + 2, my - 4), (mx + 2, my - 3)], OSC)
            R(d, mx - 3, my - 2, mx + 2, my + 1, OSC)
            R(d, mx - 1, my, mx, my + 1, CRE[3])
            P(d, [(mx - 2, my - 1), (mx + 1, my - 1)], NAR[1])
            R(d, mx - 2, my + 2, mx + 1, my + 4, MAD[2])
            R(d, mx - 2, my + 2, mx + 1, my + 2, VER[1])
        elif tema == "vestido":
            R(d, mx - 1, my - 4, mx, my - 2, ROS[1])
            for k in range(5):
                R(d, mx - 1 - k // 2 - (k > 0), my - 1 + k, mx + k // 2 + (k > 0), my - 1 + k, ROS[1] if k % 2 else ROS[2])
            P(d, [(mx - 2, my - 5), (mx + 1, my - 5)], g)
        elif tema == "ojo":
            R(d, mx - 3, my - 1, mx + 2, my - 1, g)
            R(d, mx - 2, my + 1, mx + 1, my + 1, g)
            R(d, mx - 1, my, mx, my, TUR[0])
            P(d, [(mx - 4, my), (mx + 3, my), (mx - 3, my - 3), (mx - 1, my - 3), (mx + 1, my - 3)], g)
        else:                         # bocetos sueltos
            for k in range(4):
                R(d, x + 2, y + 3 + k * 3, x + w - 3 - (k * 3) % 4, y + 3 + k * 3, g if k % 2 else CRE[0])
    poner(img, pintar, h("#b08a66"))
    d = ImageDraw.Draw(img)
    R(d, x + w // 2 - 2, y - 1, x + w // 2 + 2, y, cinta)


def dibujar_cruz(img, cx=432, y0=31):
    def pintar(d):
        R(d, cx - 1, y0, cx + 1, y0 + 13, MAD[2])
        R(d, cx - 4, y0 + 3, cx + 4, y0 + 5, MAD[2])
        R(d, cx - 1, y0, cx - 1, y0 + 13, MAD[3])
        R(d, cx - 4, y0 + 3, cx + 4, y0 + 3, MAD[3])
    poner(img, pintar)


# --- Ropa --------------------------------------------------------------------------------------------------
def vestido(img, cx, y0, largo, t, ancho=9, motivo=None, mangas=False):
    """Un vestido colgado de su percha. `t` es la rampa de color; `motivo` = (tipo, color)."""
    def pintar(d):
        talle = max(5, largo * 2 // 5)
        R(d, cx - 2, y0, cx + 2, y0, t[1])                    # hombros
        P(d, [(cx - 2, y0 - 1), (cx + 2, y0 - 1)], t[2])      # breteles
        for k in range(1, talle):
            a = 2 if k < talle - 2 else 1
            R(d, cx - a, y0 + k, cx + a, y0 + k, t[2])
            d.point((cx - a, y0 + k), fill=t[3])
            d.point((cx + a, y0 + k), fill=t[1])
        if mangas:
            R(d, cx - 4, y0, cx - 3, y0 + 3, t[2])
            R(d, cx + 3, y0, cx + 4, y0 + 3, t[1])
        R(d, cx - 1, y0 + talle - 1, cx + 1, y0 + talle - 1, t[0])      # cintura
        for k in range(talle, largo):
            a = 1 + (k - talle + 1) * (ancho // 2) // max(1, (largo - talle) * 2 // 3)
            a = min(a, ancho // 2)
            R(d, cx - a, y0 + k, cx + a, y0 + k, t[2])
            d.point((cx - a, y0 + k), fill=t[3])
            R(d, cx + a - 1, y0 + k, cx + a, y0 + k, t[1])
            if a > 2:
                d.point((cx - 1, y0 + k), fill=t[1] if k % 4 else t[2])     # pliegue
                d.point((cx + 1, y0 + k), fill=t[3] if k % 3 else t[2])
            if motivo:
                tipo, col = motivo
                for xx in range(cx - a + 1, cx + a - 1):
                    if tipo == "lunares" and hsh(xx, y0 + k, cx) % 6 == 0:
                        d.point((xx, y0 + k), fill=col)
                    elif tipo == "rayas" and (k - talle) % 4 == 2:
                        d.point((xx, y0 + k), fill=col)
                    elif tipo == "flores" and hsh(xx // 2, (y0 + k) // 2, cx) % 5 == 0 and (xx + k) % 2 == 0:
                        d.point((xx, y0 + k), fill=col)
        a = ancho // 2
        R(d, cx - a, y0 + largo - 1, cx + a, y0 + largo - 1, t[1])       # ruedo
        if motivo and motivo[0] == "volado":
            for xx in range(cx - a, cx + a + 1):
                d.point((xx, y0 + largo - 1 + (xx % 2)), fill=motivo[1])
    poner(img, pintar, t[0])
    d = ImageDraw.Draw(img)
    # la percha
    P(d, [(cx, y0 - 4), (cx, y0 - 3), (cx - 1, y0 - 2), (cx + 1, y0 - 2)], MAD[0])


def dibujar_perchero(img, x0=92, x1=124, y0=40, base=119):
    """El perchero de vestidos, entre la ventana y el corcho. Va contra la pared."""
    def burro(d):
        R(d, x0, y0, x0 + 1, base, MAD[1])
        R(d, x1 - 1, y0, x1, base, MAD[1])
        R(d, x0, y0, x0, base, MAD[2])
        R(d, x0 - 1, y0, x1 + 1, y0 + 1, MAD[2])
        R(d, x0 - 1, y0, x1 + 1, y0, MAD[3])
        R(d, x0 - 2, base, x0 + 3, base, MAD[0])
        R(d, x1 - 3, base, x1 + 2, base, MAD[0])
        # estante de abajo para los zapatos
        R(d, x0 + 2, base - 8, x1 - 2, base - 7, MAD[2])
        R(d, x0 + 2, base - 7, x1 - 2, base - 7, MAD[1])
    poner(img, burro)
    ropa = [(97, 40, ROJ, ("lunares", CRE[3]), False), (102, 50, AMA, ("flores", CRE[3]), False),
            (107, 36, CEL, ("rayas", CRE[3]), True), (112, 47, VER, ("flores", AMA[2]), False),
            (116, 42, ROS, ("volado", ROS[3]), False), (120, 52, CRE, ("flores", ROJ[2]), True)]
    for cx, largo, t, motivo, mangas in ropa:
        vestido(img, cx, y0 + 6, largo, t, 9 if largo < 48 else 11, motivo, mangas)

    def zapatos(d):
        # botitas, tacos rojos, zapatillas blancas, sandalias
        yb = base - 9
        R(d, x0 + 4, yb - 5, x0 + 6, yb, MAD[1]); R(d, x0 + 4, yb - 1, x0 + 8, yb, MAD[1])
        R(d, x0 + 10, yb - 5, x0 + 12, yb, MAD[1]); R(d, x0 + 10, yb - 1, x0 + 14, yb, MAD[1])
        R(d, x0 + 17, yb - 2, x0 + 21, yb, ROJ[1]); d.point((x0 + 17, yb - 3), fill=ROJ[1])
        R(d, x0 + 24, yb - 2, x0 + 28, yb, CRE[3]); R(d, x0 + 24, yb, x0 + 28, yb, CRE[0])
        yb = base
        R(d, x0 + 4, yb - 2, x0 + 8, yb, AMA[1]); R(d, x0 + 10, yb - 2, x0 + 14, yb, AMA[1])
        R(d, x0 + 17, yb - 3, x0 + 22, yb, CEL[1]); R(d, x0 + 17, yb, x0 + 22, yb, CRE[3])
        R(d, x0 + 25, yb - 1, x0 + 29, yb, ROS[1])
    poner(img, zapatos)

    def sombrero(d):
        R(d, x0 - 4, y0 - 2, x0 + 6, y0 - 1, AMA[2])
        R(d, x0 - 1, y0 - 6, x0 + 3, y0 - 3, AMA[2])
        R(d, x0 - 1, y0 - 3, x0 + 3, y0 - 3, ROJ[1])
        R(d, x0 + 3, y0 - 6, x0 + 3, y0 - 4, AMA[1])
        R(d, x0 - 4, y0 - 1, x0 + 6, y0 - 1, AMA[1])
    poner(img, sombrero)


def dibujar_ganchos(img, x0=456, y0=50):
    """A la derecha de la puerta: campera de jean, bolso de tela, bufanda, paraguas y botas."""
    def riel(d):
        R(d, x0, y0, x0 + 22, y0 + 2, MAD[2])
        R(d, x0, y0, x0 + 22, y0, MAD[3])
        for k in (3, 11, 19):
            R(d, x0 + k, y0 + 3, x0 + k, y0 + 4, AMA[1])
    poner(img, riel)

    def campera(d):
        R(d, x0 - 1, y0 + 5, x0 + 10, y0 + 28, CEL[1])
        R(d, x0 - 1, y0 + 5, x0, y0 + 24, CEL[2])
        R(d, x0 + 9, y0 + 6, x0 + 10, y0 + 28, CEL[0])
        R(d, x0 + 4, y0 + 5, x0 + 5, y0 + 28, CEL[0])
        P(d, [(x0 + 3, y0 + 5), (x0 + 6, y0 + 5), (x0 + 2, y0 + 6), (x0 + 7, y0 + 6)], CEL[3])
        R(d, x0 + 1, y0 + 12, x0 + 3, y0 + 14, CEL[2])
        R(d, x0 + 6, y0 + 12, x0 + 8, y0 + 14, CEL[2])
        R(d, x0 - 1, y0 + 27, x0 + 10, y0 + 28, CEL[0])
        P(d, [(x0 + 4, y0 + 9), (x0 + 4, y0 + 15), (x0 + 4, y0 + 21)], AMA[1])
    poner(img, campera, AZU[0])

    def bufanda(d):
        R(d, x0 + 10, y0 + 5, x0 + 12, y0 + 40, ROS[1])
        R(d, x0 + 10, y0 + 5, x0 + 10, y0 + 40, ROS[2])
        for yy in range(y0 + 8, y0 + 40, 5):
            R(d, x0 + 10, yy, x0 + 12, yy, CRE[3])
        P(d, [(x0 + 10, y0 + 41), (x0 + 12, y0 + 41), (x0 + 11, y0 + 42)], ROS[0])
    poner(img, bufanda, ROS[0])

    def bolso(d):
        R(d, x0 + 17, y0 + 5, x0 + 17, y0 + 12, CRE[0])
        R(d, x0 + 21, y0 + 5, x0 + 21, y0 + 12, CRE[0])
        R(d, x0 + 14, y0 + 13, x0 + 23, y0 + 26, CRE[1])
        R(d, x0 + 14, y0 + 13, x0 + 14, y0 + 26, CRE[2])
        R(d, x0 + 22, y0 + 14, x0 + 23, y0 + 26, CRE[0])
        florcita(d, x0 + 18, y0 + 19, AMA[1], TER[1])
        R(d, x0 + 16, y0 + 23, x0 + 21, y0 + 23, TER[1])
    poner(img, bolso, h("#8a6450"))

    def abajo(d):
        yb = 119
        # botas de lluvia verdes (las suyas)
        for bx in (x0 + 1, x0 + 7):
            R(d, bx, yb - 10, bx + 3, yb, h("#6f8440"))
            R(d, bx, yb - 1, bx + 5, yb, h("#6f8440"))
            R(d, bx, yb - 10, bx, yb - 2, h("#a3b062"))
            R(d, bx + 3, yb - 9, bx + 3, yb - 2, h("#4a5a2c"))
            R(d, bx, yb - 10, bx + 3, yb - 10, h("#a3b062"))
        # paraguas amarillo
        R(d, x0 + 18, yb - 26, x0 + 18, yb - 22, MAD[0])
        P(d, [(x0 + 19, yb - 27), (x0 + 20, yb - 26)], MAD[0])
        for k in range(20):
            a = 1 if k < 14 else 0
            R(d, x0 + 18 - a - (k < 5), yb - 21 + k, x0 + 18 + a + (k < 5), yb - 21 + k, AMA[1])
            d.point((x0 + 18 - a - (k < 5), yb - 21 + k), fill=AMA[2])
        d.point((x0 + 18, yb), fill=MAD[0])
    poner(img, abajo)


# --- Banco de la ventana y mueble bajo de las películas -----------------------------------------------
def dibujar_banco_ventana(img, x0=24, x1=90, yt=101, base=119):
    def banco(d):
        caja3(d, x0, yt + 4, x1, base - 1, MADC)
        for x in range(x0 + 16, x1, 17):
            R(d, x, yt + 5, x, base - 2, MADC[1])
        R(d, x0, yt + 4, x1, yt + 4, MADC[3])
        R(d, x0 + 1, base, x0 + 3, base, MAD[0])
        R(d, x1 - 3, base, x1 - 1, base, MAD[0])
        # colchoneta rayada
        R(d, x0 + 1, yt, x1 - 1, yt + 3, AMA[2])
        R(d, x0 + 1, yt, x1 - 1, yt, AMA[3])
        R(d, x0 + 1, yt + 3, x1 - 1, yt + 3, AMA[0])
        for x in range(x0 + 4, x1 - 1, 6):
            R(d, x, yt, x + 1, yt + 2, CRE[3])
    poner(img, banco)

    def almohadon(d, x, t, redondo=False, motivo=None):
        if redondo:
            d.ellipse([x, yt - 9, x + 10, yt], fill=t[2])
            d.ellipse([x + 1, yt - 8, x + 6, yt - 4], fill=t[3])
            P(d, [(x + 5, yt - 4)], t[0])
        else:
            R(d, x, yt - 9, x + 10, yt, t[2])
            R(d, x, yt - 9, x + 10, yt - 9, t[3])
            R(d, x, yt - 9, x, yt, t[3])
            R(d, x + 9, yt - 8, x + 10, yt, t[1])
            R(d, x, yt, x + 10, yt, t[1])
        if motivo == "rayas":
            for yy in range(yt - 7, yt, 3):
                R(d, x + 1, yy, x + 8, yy, CRE[3])
        elif motivo == "flor":
            florcita(d, x + 5, yt - 4, CRE[3], AMA[1])
            florcita(d, x + 2, yt - 7, CRE[3], AMA[1])
            florcita(d, x + 8, yt - 2, CRE[3], AMA[1])
    poner(img, lambda d: almohadon(d, x0 + 3, TER, False, "rayas"))
    poner(img, lambda d: almohadon(d, x0 + 12, AMA, True))
    poner(img, lambda d: almohadon(d, x1 - 14, LIL, False, "flor"))

    # un chal rosa tirado sobre el banco, que cuelga por el frente con sus flecos
    def tirado(d):
        R(d, x0 + 27, yt - 2, x0 + 43, yt + 13, ROS[2])
        R(d, x0 + 27, yt - 2, x0 + 43, yt - 2, ROS[3])
        R(d, x0 + 27, yt - 2, x0 + 27, yt + 13, ROS[3])
        R(d, x0 + 42, yt - 1, x0 + 43, yt + 13, ROS[1])
        R(d, x0 + 33, yt + 3, x0 + 33, yt + 13, ROS[1])
        R(d, x0 + 38, yt + 1, x0 + 38, yt + 13, ROS[3])
        for yy in (yt + 5, yt + 10):
            R(d, x0 + 28, yy, x0 + 41, yy, CRE[3])
        for xx in range(x0 + 27, x0 + 44, 2):
            R(d, xx, yt + 14, xx, yt + 15, ROS[1])
    poner(img, tirado, ROS[0])

    # libros apilados y una taza
    def libros(d):
        for k, t in enumerate((TUR, ROJ, AMA)):
            R(d, x0 + 46 + k % 2, yt - 3 - k * 3, x0 + 55 + k % 2, yt - 1 - k * 3, t[1])
            R(d, x0 + 54 + k % 2, yt - 3 - k * 3, x0 + 55 + k % 2, yt - 2 - k * 3, CRE[3])
    poner(img, libros)


def dibujar_mueble_pelis(img, x0=160, x1=322, yt=101, base=119):
    """Debajo del corcho: un mueble bajo lleno de cosas de películas, vinilos, ropa doblada y zapatos."""
    n = 5
    ancho = (x1 - x0) // n

    def mueble(d):
        caja3(d, x0, yt, x1, yt + 2, MADC)
        R(d, x0 + 1, yt + 3, x1 - 1, base - 1, MAD[2])
        R(d, x0 + 1, yt + 3, x1 - 1, yt + 3, MAD[1])
        for k in range(n):
            a = x0 + 3 + k * ancho
            b = a + ancho - 5
            R(d, a, yt + 5, b, base - 3, MAD[0])
            R(d, a, yt + 5, b, yt + 5, OSC)
            if k == 0:        # películas (lomos de colores)
                for j, xx in enumerate(range(a + 1, b - 1, 2)):
                    col = [ROJ[1], AZU[2], AMA[1], CRE[1], TUR[1], ROS[1], OSC, NAR[1], LIL[1], VER[1]][j % 10]
                    R(d, xx, yt + 7 + (j % 3 == 0), xx + 1, base - 3, col)
                    d.point((xx, yt + 9), fill=CRE[3])
            elif k == 1:      # canasto con mantas
                R(d, a + 2, yt + 9, b - 2, base - 3, TER[2])
                for xx in range(a + 2, b - 1, 2):
                    R(d, xx, yt + 10, xx, base - 3, TER[1])
                R(d, a + 2, yt + 9, b - 2, yt + 9, TER[3])
                R(d, a + 4, yt + 7, b - 6, yt + 8, LIL[2])
                R(d, b - 9, yt + 6, b - 3, yt + 8, AMA[2])
            elif k == 2:      # ropa doblada en pilas
                for j, t in enumerate((CEL, ROS, CRE, VER)):
                    R(d, a + 1, base - 5 - j * 2, a + 11, base - 4 - j * 2, t[2])
                    d.point((a + 11, base - 4 - j * 2), fill=t[1])
                for j, t in enumerate((AMA, TER, LIL, ROJ, CRE)):
                    R(d, a + 14, base - 5 - j * 2, b - 1, base - 4 - j * 2, t[2])
                    d.point((b - 1, base - 4 - j * 2), fill=t[1])
            elif k == 3:      # vinilos y latas de película
                for j, xx in enumerate(range(a + 1, a + 14, 2)):
                    R(d, xx, yt + 6, xx, base - 3, [NAR[1], CRE[1], AZU[2], ROJ[1], AMA[1], TUR[1], ROS[1]][j])
                d.ellipse([a + 16, yt + 8, b - 1, base - 3], fill=h("#b0a498"))
                d.ellipse([a + 18, yt + 10, b - 3, base - 5], fill=h("#8a7e78"))
                d.point((a + 20, yt + 12), fill=CRE[3])
            else:             # zapatos
                R(d, a + 1, base - 5, a + 5, base - 3, ROJ[1]); d.point((a + 1, base - 7), fill=ROJ[1])
                R(d, a + 8, base - 5, a + 13, base - 3, CRE[3]); R(d, a + 8, base - 3, a + 13, base - 3, CRE[0])
                R(d, a + 16, base - 7, a + 18, base - 3, MAD[2]); R(d, a + 16, base - 4, a + 21, base - 3, MAD[2])
                R(d, a + 23, base - 4, b - 1, base - 3, AMA[1])
                R(d, a + 1, yt + 7, b - 1, yt + 7, MAD[1])
                R(d, a + 2, yt + 6, a + 8, yt + 6, VER[1]); R(d, a + 12, yt + 6, a + 18, yt + 6, ROS[1])
        R(d, x0 + 2, base, x0 + 4, base, MAD[0])
        R(d, x1 - 4, base, x1 - 2, base, MAD[0])
    poner(img, mueble)

    y = yt - 1          # donde apoyan las cosas

    def pochoclos(d, x=x0 + 4):
        for k in range(7):
            R(d, x + k, y - 7 + (0 if 0 < k < 6 else 1), x + k, y, ROJ[1] if k % 2 == 0 else CRE[3])
        for xx, yy in ((x, y - 8), (x + 2, y - 9), (x + 4, y - 9), (x + 6, y - 8), (x + 1, y - 10), (x + 3, y - 11), (x + 5, y - 10)):
            R(d, xx, yy, xx + 1, yy + 1, AMA[3])
        P(d, [(x + 2, y - 9), (x + 5, y - 9), (x + 3, y - 10)], AMA[1])
    poner(img, pochoclos)

    def claqueta(d, x=x0 + 15):
        R(d, x, y - 7, x + 12, y, OSC)
        R(d, x + 1, y - 5, x + 11, y - 5, CRE[1])
        R(d, x + 1, y - 3, x + 7, y - 3, CRE[1])
        R(d, x + 1, y - 1, x + 5, y - 1, CRE[1])
        for k in range(0, 13, 4):
            R(d, x + k, y - 10, x + k + 1, y - 9, CRE[3])
            R(d, x + k + 2, y - 10, x + k + 3, y - 9, OSC)
        R(d, x, y - 8, x + 12, y - 8, OSC)
    poner(img, claqueta, MAD[0])

    def estatuilla(d, x=x0 + 32):
        R(d, x, y - 1, x + 4, y, OSC)
        R(d, x + 1, y - 3, x + 3, y - 2, AMA[0])
        R(d, x + 1, y - 9, x + 3, y - 4, AMA[1])
        R(d, x + 1, y - 9, x + 1, y - 4, AMA[3])
        R(d, x + 1, y - 11, x + 2, y - 10, AMA[1])
        d.point((x + 3, y - 7), fill=AMA[0])
    poner(img, estatuilla)

    def rollo(d, x=x0 + 41):
        d.ellipse([x, y - 11, x + 11, y], fill=h("#a89a90"))
        d.ellipse([x + 1, y - 10, x + 10, y - 1], fill=h("#cfc2b4"))
        for dx, dy in ((3, -8), (7, -8), (3, -4), (7, -4)):
            R(d, x + dx, y + dy, x + dx + 1, y + dy + 1, MAD[0])
        d.point((x + 5, y - 6), fill=MAD[0])
        d.point((x + 6, y - 5), fill=MAD[0])
        R(d, x + 10, y - 2, x + 16, y - 1, MAD[0])           # la cinta que se desenrolla
        P(d, [(x + 11, y - 2), (x + 13, y - 2), (x + 15, y - 2)], CRE[1])
    poner(img, rollo)

    def camara(d, x=x0 + 62):
        R(d, x, y - 6, x + 11, y, h("#5a4038"))
        R(d, x, y - 6, x + 11, y - 5, h("#b0a498"))
        d.ellipse([x + 3, y - 5, x + 8, y], fill=OSC)
        d.point((x + 5, y - 3), fill=CEL[2])
        R(d, x + 1, y - 8, x + 3, y - 7, h("#b0a498"))
        d.point((x + 10, y - 4), fill=ROJ[1])
    poner(img, camara)

    def planta(d, x=x0 + 79):
        R(d, x, y - 5, x + 6, y, AMA[1])
        R(d, x + 5, y - 5, x + 6, y, AMA[0])
        R(d, x, y - 5, x + 6, y - 5, AMA[2])
        for k, (dx, largo) in enumerate(((-1, 9), (1, 5), (3, 7), (5, 4), (7, 10))):
            for j in range(largo):
                d.point((x + dx + (j // 3) % 2 * (1 if k % 2 else -1), y - 7 + j), fill=VER[1] if j % 2 else VER[0])
            d.point((x + dx, y - 8), fill=VER[2])
        R(d, x + 1, y - 9, x + 5, y - 6, VER[1])
        P(d, [(x + 1, y - 9), (x + 3, y - 10), (x + 5, y - 8)], VER[2])
    poner(img, planta, h("#2f4f3a"))

    def proyector(d, x=x0 + 93):
        R(d, x, y - 6, x + 12, y - 1, TUR[1])
        R(d, x, y - 6, x + 12, y - 6, TUR[2])
        R(d, x + 11, y - 5, x + 12, y - 1, TUR[0])
        R(d, x + 13, y - 5, x + 15, y - 2, h("#b0a498"))
        d.point((x + 15, y - 4), fill=AMA[3])
        d.ellipse([x + 1, y - 12, x + 6, y - 7], fill=h("#8a7e78"))
        d.ellipse([x + 7, y - 11, x + 11, y - 7], fill=h("#8a7e78"))
        P(d, [(x + 3, y - 10), (x + 9, y - 9)], CRE[3])
        R(d, x + 1, y, x + 2, y, OSC); R(d, x + 10, y, x + 11, y, OSC)
    poner(img, proyector)

    def marquito(d, x=x0 + 113):
        caja3(d, x, y - 9, x + 8, y, AMA)
        R(d, x + 2, y - 7, x + 6, y - 2, ROSP[1])
        R(d, x + 2, y - 4, x + 6, y - 2, VER[2])
        R(d, x + 3, y - 6, x + 3, y - 3, MAD[0])
        R(d, x + 5, y - 6, x + 5, y - 3, NAR[1])
    poner(img, marquito)

    def velitas(d, x=x0 + 125):
        R(d, x, y - 4, x + 3, y, ROSP[1]); R(d, x + 3, y - 4, x + 3, y, ROSP[0])
        R(d, x + 5, y - 6, x + 8, y, CRE[2]); R(d, x + 8, y - 6, x + 8, y, CRE[0])
        d.point((x + 6, y - 7), fill=OSC)
        d.point((x + 1, y - 5), fill=OSC)
    poner(img, velitas)

    def bolso(d, x=x0 + 138):
        R(d, x, y - 6, x + 11, y, AMA[1])
        R(d, x, y - 6, x + 11, y - 6, AMA[2])
        R(d, x + 10, y - 5, x + 11, y, AMA[0])
        R(d, x + 4, y - 4, x + 7, y - 3, AMA[0])
        P(d, [(x + 2, y - 7), (x + 2, y - 8), (x + 3, y - 9), (x + 4, y - 10), (x + 5, y - 10), (x + 6, y - 10), (x + 7, y - 10), (x + 8, y - 9), (x + 9, y - 8), (x + 9, y - 7)], MAD[1])
    poner(img, bolso)

    def anteojos(d, x=x0 + 152):
        R(d, x, y - 2, x + 2, y, OSC); R(d, x + 5, y - 2, x + 7, y, OSC)
        R(d, x + 3, y - 2, x + 4, y - 2, AMA[1])
        d.point((x, y - 2), fill=h("#8f6048"))
    poner(img, anteojos, AMA[0])


# --- Puerta -------------------------------------------------------------------------------------------------
def dibujar_puerta(img):
    x0, y0, x1, y1 = PUERTA

    def pintar(d):
        caja3(d, x0 + 1, y0 + 1, x1 - 1, y1, [CRE[0], CRE[0], CRE[1], CRE[2]])
        hx0, hy0, hx1 = x0 + 4, y0 + 4, x1 - 4
        R(d, hx0 - 1, hy0 - 1, hx1 + 1, y1, TINTA)
        # puerta pintada de turquesa apagado: para que el cuarto no sea todo madera
        R(d, hx0, hy0, hx1, y1, TUR[1])
        R(d, hx0, hy0, hx0, y1, TUR[2])
        R(d, hx0, hy0, hx1, hy0, TUR[2])
        R(d, hx1, hy0 + 1, hx1, y1, TUR[0])
        for py0, py1 in ((hy0 + 4, hy0 + 26), (hy0 + 33, y1 - 5)):
            for px0, px1 in ((hx0 + 4, hx0 + 13), (hx0 + 18, hx1 - 4)):
                R(d, px0, py0, px1, py1, h("#5f9a94"))
                R(d, px0, py0, px1, py0, TUR[0])
                R(d, px0, py0, px0, py1, TUR[0])
                R(d, px0 + 1, py1, px1, py1, TUR[2])
                R(d, px1, py0 + 1, px1, py1, TUR[2])
        kx, ky = x1 - 9, y0 + 34
        R(d, kx - 2, ky - 2, kx + 2, ky + 2, TINTA)
        R(d, kx - 1, ky - 1, kx + 1, ky + 1, AMA[1])
        d.point((kx - 1, ky - 1), fill=AMA[3])
    poner(img, pintar)

    # una coronita de flores secas colgada
    def corona(d):
        cx, cy = (x0 + x1) // 2, y0 + 17
        for k in range(12):
            ang = k * math.pi / 6
            xx, yy = cx + round(5 * math.cos(ang)), cy + round(5 * math.sin(ang))
            R(d, xx, yy, xx + 1, yy + 1, [VER[1], VER[2], AMA[1], VER[1], ROS[1], VER[0]][k % 6])
        P(d, [(cx, cy - 7), (cx + 1, cy - 7)], ROJ[1])
    poner(img, corona, h("#2f4f3a"))

    def felpudo(d):
        R(d, 418, 119, 445, 126, TER[2])
        R(d, 418, 119, 445, 119, TER[3])
        for x in range(420, 445, 3):
            R(d, x, 121, x, 124, TER[1])
        R(d, 426, 122, 437, 123, CRE[2])
    poner(img, felpudo, MAD[1])


# --- Plantas --------------------------------------------------------------------------------------------------
def hoja_planta(img, x, y, rx, ry, lado):
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=VER[1])
    d.polygon([(x + lado * rx, y), (x + lado * (rx + 3), y + 2), (x + lado * (rx - 2), y + ry - 1)], fill=VER[1])
    for yy in range(y - ry, y + ry + 3):
        for xx in range(x - rx - 3, x + rx + 4):
            if 0 <= xx < ANCHO and 0 <= yy < ALTO and c.getpixel((xx, yy))[3] and (xx - x) + (yy - y) * rx // ry > rx // 2:
                d.point((xx, yy), fill=VER[0])
    d.ellipse([x - rx + 1, y - ry + 1, x - 1, y - 1], fill=VER[2])
    d.point((x - rx + 2, y - ry + 2), fill=VER[3])
    d.line([(x - lado * (rx - 1), y - 1), (x + lado * (rx + 1), y + 1)], fill=VER[0])
    pegar(img, contornear(c, h("#2f4f3a")))


def planta_grande(img, cx, base, t=TER, hojas=None):
    def maceta(d):
        for dx, dy in ((-7, -44), (6, -50), (-2, -58), (8, -34), (-8, -30), (1, -36)):
            d.line([(cx, base - 14), (cx + dx, base + dy)], fill=VER[0])
        R(d, cx - 8, base - 15, cx + 8, base - 13, t[2])
        R(d, cx - 8, base - 15, cx + 8, base - 15, t[3])
        R(d, cx - 7, base - 12, cx + 7, base - 4, t[1])
        R(d, cx - 6, base - 3, cx + 6, base, t[1])
        R(d, cx + 4, base - 12, cx + 7, base - 4, t[0])
        R(d, cx + 3, base - 3, cx + 6, base, t[0])
        R(d, cx - 5, base - 9, cx - 4, base - 5, t[3])
        R(d, cx - 7, base - 8, cx + 7, base - 8, t[3])
    poner(img, maceta)
    for dx, dy, rx, ry, lado in (hojas or ((-1, -60, 5, 4, -1), (6, -52, 6, 4, 1), (-7, -47, 6, 4, -1),
                                           (7, -38, 6, 4, 1), (-7, -33, 6, 4, -1), (1, -41, 6, 4, 1),
                                           (2, -27, 6, 4, 1), (-5, -22, 5, 3, -1))):
        hoja_planta(img, cx + dx, base + dy, rx, ry, lado)


def planta_colgante(img, cx, y0=4):
    def pintar(d):
        for k in range(y0, y0 + 22):
            d.point((cx - (k - y0) * 5 // 22, k), fill=CRE[0])
            d.point((cx + (k - y0) * 5 // 22, k), fill=CRE[0])
        yb = y0 + 22
        R(d, cx - 5, yb, cx + 5, yb + 1, ROSP[1])
        R(d, cx - 4, yb + 2, cx + 4, yb + 6, ROSP[1])
        R(d, cx + 2, yb + 2, cx + 4, yb + 6, ROSP[0])
        for vx, largo in ((cx - 6, 18), (cx - 2, 9), (cx + 3, 13), (cx + 6, 22)):
            for k in range(largo):
                x = vx + (1 if (k // 3) % 2 else 0)
                d.point((x, yb - 3 + k), fill=VER[0])
                if k % 3 == 1:
                    R(d, x - 1, yb - 3 + k, x + 1, yb - 2 + k, VER[1])
                    d.point((x - 1, yb - 3 + k), fill=VER[2])
        for hx, hy in ((cx - 4, yb - 4), (cx, yb - 6), (cx + 4, yb - 4), (cx - 1, yb - 2), (cx + 2, yb - 3)):
            R(d, hx - 1, hy, hx + 1, hy + 2, VER[1])
            d.point((hx - 1, hy), fill=VER[2])
    poner(img, pintar)


# --- Alfombras y cosas chatas del piso ------------------------------------------------------------------------
def dibujar_alfombra_flor(img, cx=240, cy=197, rx=58, ry=25, n=16):
    """La alfombra: una margarita enorme, pétalos crema y centro amarillo."""
    c = capa()
    d = ImageDraw.Draw(c)
    for k in range(n):
        ang = 2 * math.pi * k / n
        px_, py_ = cx + rx * math.cos(ang), cy + ry * math.sin(ang)
        d.ellipse([px_ - 13, py_ - 7, px_ + 13, py_ + 7], fill=CRE[2])
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=CRE[2])
    c = contornear(c, h("#b08a66"))
    d = ImageDraw.Draw(c)
    px = c.load()
    # nervaduras entre pétalos, sombra del lado de abajo y tejido
    for k in range(n):
        ang = 2 * math.pi * (k + 0.5) / n
        for r in range(40, 100):
            x = round(cx + rx * r / 100 * 1.22 * math.cos(ang))
            y = round(cy + ry * r / 100 * 1.26 * math.sin(ang))
            if px[x, y] == CRE[2]:
                px[x, y] = h("#c9a882")
    for y in range(cy - ry - 9, cy + ry + 10):
        for x in range(cx - rx - 15, cx + rx + 16):
            if px[x, y] == CRE[2]:
                v = hsh(x, y, 31)
                dn = ((x - cx) / (rx + 13)) ** 2 + ((y - cy) / (ry + 7)) ** 2
                if v < 90:
                    px[x, y] = CRE[3]
                elif v > 960:
                    px[x, y] = CRE[1]
                elif dn > 0.72 and y > cy and (x + y) % 2 == 0:
                    px[x, y] = CRE[1]
    # el centro amarillo, con textura de semillitas
    d.ellipse([cx - 25, cy - 11, cx + 25, cy + 11], fill=AMA[0])
    d.ellipse([cx - 24, cy - 11, cx + 24, cy + 10], fill=AMA[1])
    d.ellipse([cx - 19, cy - 9, cx + 15, cy + 5], fill=AMA[2])
    for y in range(cy - 12, cy + 13):
        for x in range(cx - 27, cx + 28):
            if px[x, y] in (AMA[1], AMA[2]) and (x + 2 * y) % 5 == 0 and (x - y) % 3 == 0:
                px[x, y] = NAR[1] if px[x, y] == AMA[1] else AMA[1]
            elif px[x, y] == AMA[2] and hsh(x, y, 33) < 70:
                px[x, y] = AMA[3]
    pegar(img, c)


def dibujar_alfombrita(img, x0=124, y0=180, x1=152, y1=199):
    """Alfombrita peluda rosa al lado de la cama."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=ROSP[2])
    px = c.load()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[x, y][3]:
                v = hsh(x, y, 41)
                if v < 200:
                    px[x, y] = ROSP[3]
                elif v > 860:
                    px[x, y] = ROSP[1]
    pegar(img, contornear(c, ROSP[0]))


def ropa_tirada(img):
    """Ropa por el piso, con onda. Todo chato: Rena le pasa por encima."""
    def vestido_piso(d):          # un vestido amarillo abierto en abanico, al pie de la cama
        for k in range(11):
            R(d, 62 - k, 204 + k, 70 + k * 2 // 3, 204 + k, AMA[2])
            d.point((64 - k // 2, 204 + k), fill=AMA[1])
            d.point((68 + k // 3, 204 + k), fill=AMA[3])
        R(d, 52, 214, 77, 214, AMA[1])
        R(d, 62, 201, 67, 204, AMA[2])
        P(d, [(61, 200), (68, 200)], AMA[1])
        for k in range(8):
            d.point((56 + (k * 7) % 17, 207 + k), fill=CRE[3])
    poner(img, vestido_piso, AMA[0])

    def jean(d):
        R(d, 300, 236, 318, 240, CEL[1])
        R(d, 306, 241, 322, 245, CEL[1])
        R(d, 300, 236, 318, 236, CEL[2])
        R(d, 317, 241, 322, 241, CEL[2])
        R(d, 300, 236, 302, 240, CEL[0])
        P(d, [(309, 238), (313, 243)], CEL[3])
    poner(img, jean, AZU[1])

    def remera(d):
        R(d, 174, 238, 186, 246, ROJ[2])
        R(d, 171, 238, 173, 241, ROJ[2])
        R(d, 187, 238, 189, 241, ROJ[1])
        R(d, 178, 238, 182, 239, ROJ[0])
        for yy in (241, 244):
            R(d, 175, yy, 185, yy, CRE[3])
    poner(img, remera, ROJ[0])

    def medias(d):
        R(d, 108, 222, 110, 226, LIL[2]); R(d, 110, 225, 113, 226, LIL[2]); d.point((108, 222), fill=LIL[1])
        R(d, 118, 226, 123, 227, LIL[2]); R(d, 122, 224, 123, 227, LIL[2])
    poner(img, medias, LIL[0])

    def sandalias(d):
        for x in (396, 402):
            R(d, x, 124, x + 3, 130, TER[2])
            R(d, x, 126, x + 3, 126, ROJ[1])
            d.point((x + 1, 124), fill=TER[3])
    poner(img, sandalias, MAD[0])

    def pantuflas(d):
        for k in (0, 6):
            R(d, 130 + k, 201, 133 + k, 206, AMA[1])
            R(d, 130 + k, 201, 133 + k, 203, AMA[2])
            d.point((131 + k, 201), fill=CRE[3])
    poner(img, pantuflas)

    def hojas_dibujo(d):          # bocetos caídos cerca del escritorio y un lápiz
        R(d, 312, 206, 322, 218, CRE[2])
        R(d, 314, 209, 319, 209, MAD[1]); R(d, 314, 212, 320, 212, CRE[0]); R(d, 315, 215, 318, 215, ROS[1])
    poner(img, hojas_dibujo, h("#b08a66"))

    def hoja2(d):
        d.polygon([(322, 214), (333, 211), (336, 222), (325, 225)], fill=CRE[3])
        P(d, [(327, 216), (328, 217), (329, 216), (330, 218), (328, 220), (331, 220)], AMA[0])
        R(d, 338, 224, 345, 224, AMA[1]); d.point((346, 224), fill=OSC); d.point((337, 224), fill=ROS[1])
    poner(img, hoja2, h("#b08a66"))


def dibujar_cucha(img, x0=42, y0=230, x1=79, y1=250):
    def pintar(d):
        d.ellipse([x0, y0, x1, y1], fill=TER[1])
        d.ellipse([x0, y0, x1, y1 - 3], fill=TER[2])
        d.ellipse([x0 + 5, y0 + 3, x1 - 5, y1 - 6], fill=TER[0])
        d.ellipse([x0 + 5, y0 + 4, x1 - 5, y1 - 6], fill=CRE[1])
        d.ellipse([x0 + 8, y0 + 5, x1 - 12, y1 - 9], fill=CRE[2])
        for k in range(x0 + 4, x1 - 2, 5):
            d.point((k, y1 - 3 - (1 if k % 2 else 0)), fill=TER[3])
    poner(img, pintar)

    def hueso(d):
        hx, hy = x1 + 6, y1 - 4
        R(d, hx, hy, hx + 7, hy + 1, CRE[2])
        R(d, hx - 1, hy - 1, hx, hy + 2, CRE[2])
        R(d, hx + 7, hy - 1, hx + 8, hy + 2, CRE[2])
    poner(img, hueso)

    def pelota(d):
        d.ellipse([x0 - 10, y1 - 12, x0 - 5, y1 - 7], fill=ROJ[1])
        d.point((x0 - 9, y1 - 11), fill=ROJ[3])
    poner(img, pelota)


# --- Bordes (donde Rena no llega) -----------------------------------------------------------------------------
def dibujar_bordes(img):
    # izquierda: planta alta en el rincón, cajas de sombreros
    planta_grande(img, 11, 136, AMA, ((-1, -52, 5, 4, -1), (5, -45, 6, 4, 1), (-5, -40, 5, 4, -1),
                                      (4, -33, 6, 4, 1), (-4, -27, 5, 3, -1), (2, -22, 5, 3, 1)))

    def cajas(d):
        for k, (t, w) in enumerate(((ROSP, 20), (TUR, 16), (AMA, 12))):
            yb = 238 - k * 10
            x = 3 + (20 - w) // 2
            R(d, x, yb - 8, x + w, yb, t[1])
            R(d, x, yb - 8, x, yb, t[2])
            R(d, x + w - 2, yb - 7, x + w, yb, t[0])
            R(d, x - 1, yb - 9, x + w + 1, yb - 7, t[2])
            R(d, x - 1, yb - 9, x + w + 1, yb - 9, t[3])
            for xx in range(x + 2, x + w - 2, 3):
                R(d, xx, yb - 5, xx, yb - 1, t[2])
        R(d, 10, 208, 16, 209, CRE[3])
        P(d, [(9, 207), (17, 207), (12, 206), (14, 206)], CRE[3])
    poner(img, cajas)

    # canasto de ropa que rebalsa, abajo a la izquierda
    def canasto(d):
        x0, y0, x1, y1 = 3, 252, 25, 266
        d.ellipse([x0 + 1, y0 - 7, x1 - 1, y0 + 5], fill=CEL[1])
        d.ellipse([x0 + 2, y0 - 8, x0 + 12, y0 + 1], fill=ROS[2])
        d.ellipse([x0 + 10, y0 - 9, x1 - 2, y0], fill=AMA[2])
        R(d, x1 - 4, y0 - 2, x1 + 2, y0 + 8, VER[2])
        R(d, x1 + 1, y0 - 1, x1 + 2, y0 + 8, VER[1])
        P(d, [(x0 + 5, y0 - 5), (x0 + 8, y0 - 3), (x0 + 14, y0 - 6), (x0 + 17, y0 - 4)], CRE[3])
        R(d, x0, y0 + 2, x1 - 5, y0 + 4, MADC[3])
        R(d, x0 + 1, y0 + 5, x1 - 6, y1, MADC[2])
        for y in range(y0 + 5, y1 + 1):
            for x in range(x0 + 1, x1 - 5):
                if (x + (y // 2) * 2) % 4 == 0:
                    d.point((x, y), fill=MADC[0])
    poner(img, canasto)

    # abajo al medio: almohadones de piso
    def almohadones(d):
        d.ellipse([196, 254, 222, 267], fill=LIL[1])
        d.ellipse([197, 254, 221, 264], fill=LIL[2])
        d.ellipse([200, 255, 212, 260], fill=LIL[3])
        d.point((209, 260), fill=LIL[0])
        d.ellipse([216, 257, 244, 268], fill=AMA[0])
        d.ellipse([217, 257, 243, 266], fill=AMA[1])
        d.ellipse([220, 258, 234, 262], fill=AMA[2])
        for x in range(222, 240, 4):
            d.point((x, 264), fill=CRE[3])
    poner(img, almohadones)

    # abajo: cajón con vinilos / películas
    def cajon(d):
        x0, y0 = 342, 254
        for j, xx in enumerate(range(x0 + 1, x0 + 25, 3)):
            col = [ROJ[1], AMA[1], TUR[1], CRE[1], LIL[1], NAR[1], AZU[2], ROS[1]][j]
            R(d, xx, y0 - 4 - (j % 3), xx + 2, y0 + 4, col)
            d.point((xx, y0 - 3 - (j % 3)), fill=CRE[3])
        caja3(d, x0 - 1, y0 + 2, x0 + 26, 267, MADC)
        R(d, x0 + 8, y0 + 5, x0 + 17, y0 + 7, MAD[0])
        for yy in (y0 + 6, y0 + 10):
            R(d, x0, yy + 3, x0 + 25, yy + 3, MADC[1])
    poner(img, cajon)

    # derecha: planta, pila de libros con taza, guitarra no (no sé si tiene)
    planta_grande(img, 469, 182, TER)

    def pila(d):
        x0, y1 = 458, 248
        for k, (t, corr) in enumerate(((MAD, 0), (AMA, 2), (ROSP, 1), (TUR, 3), (ROJ, 1))):
            yy = y1 - 3 - k * 4
            R(d, x0 + corr, yy, x0 + 15 + corr, yy + 3, t[2] if t is not MAD else t[2])
            R(d, x0 + corr, yy + 3, x0 + 15 + corr, yy + 3, t[1])
            R(d, x0 + corr + 13, yy + 1, x0 + 15 + corr, yy + 2, CRE[3])
        tx, ty = x0 + 6, y1 - 25
        R(d, tx, ty, tx + 5, ty + 5, CRE[2])
        R(d, tx + 4, ty, tx + 5, ty + 5, CRE[0])
        R(d, tx, ty, tx + 5, ty, MAD[1])
        R(d, tx + 6, ty + 1, tx + 7, ty + 3, CRE[2])
        R(d, tx, ty + 3, tx + 3, ty + 3, AMA[1])
    poner(img, pila)

    # abajo a la derecha: hojas de una planta que asoma desde adelante
    for dx, dy, rx, ry, lado in ((-6, 0, 6, 4, -1), (4, -4, 6, 4, 1), (-1, -9, 5, 4, -1), (9, 2, 5, 3, 1), (-12, 5, 5, 3, -1)):
        hoja_planta(img, 462 + dx, 262 + dy, rx, ry, lado)


# --- Muebles con capa propia -----------------------------------------------------------------------------------
PARCHES = [AMA, CRE, ROSP, AMA, TER, VER, AMA, LIL, CRE, NAR, AMA, TUR]


def capa_cama():
    x0, y0, x1, y1 = CAMA
    c = capa()
    d = ImageDraw.Draw(c)
    cx0, cx1 = x0 + 5, x1 - 7
    tope, frente, abajo = y0 + 1, y0 + 37, y1 - 2
    sx = cx1 - 30                                 # donde empieza la sábana
    # --- acolchado de parches (arriba) y su caída (frente)
    for j, yy in enumerate(range(tope, abajo + 1, 9)):
        for i, xx in enumerate(range(cx0, sx, 9)):
            t = PARCHES[(i * 5 + j * 3 + (i * j) % 4) % len(PARCHES)]
            xa, ya, xb, yb = xx, yy, min(xx + 8, sx - 1), min(yy + 8, abajo)
            R(d, xa, ya, xb, yb, t[2])
            R(d, xa, ya, xb, ya, t[3])
            R(d, xb, ya, xb, yb, t[1])
            R(d, xa, yb, xb, yb, t[1])
            m = (i + j * 2) % 4
            mx, my = (xa + xb) // 2, (ya + yb) // 2
            if m == 0:
                florcita(d, mx, my, CRE[3] if t is not CRE else AMA[1], t[0])
            elif m == 1:
                P(d, [(mx - 2, my - 2), (mx + 2, my - 2), (mx - 2, my + 2), (mx + 2, my + 2), (mx, my)], t[3] if t is not CRE else ROS[1])
            elif m == 2:
                R(d, xa + 2, my, xb - 2, my, t[1])
                R(d, mx, ya + 2, mx, yb - 2, t[1])
    # --- sábana doblada con puntilla y dos almohadas
    R(d, sx, tope, cx1, abajo, CRE[2])
    R(d, sx, tope, sx + 7, abajo, CRE[3])
    R(d, sx + 8, tope, sx + 8, abajo, CRE[0])
    R(d, sx - 1, tope, sx - 1, abajo, MAD[1])
    for y in range(tope + 2, abajo, 3):
        d.point((sx + 1, y), fill=ROSP[1])
        d.point((sx + 5, y + 1), fill=AMA[1])
    for k, (ay0, t) in enumerate(((tope + 2, CRE), (tope + 18, AMA))):
        ax0, ax1, ay1 = sx + 12, cx1 - 2, ay0 + 14
        R(d, ax0, ay0 + 1, ax1, ay1 - 1, t[2])
        R(d, ax0 + 1, ay0, ax1 - 1, ay1, t[2])
        R(d, ax0 + 1, ay0, ax1 - 2, ay0, t[3])
        R(d, ax0, ay0 + 1, ax0, ay1 - 2, t[3])
        R(d, ax1 - 1, ay0 + 3, ax1, ay1 - 1, t[1])
        R(d, ax0 + 2, ay1, ax1 - 1, ay1, t[1])
        R(d, ax0 + 3, ay0 + 3, ax0 + 7, ay0 + 5, t[3])
        if k == 1:
            for yy in range(ay0 + 3, ay1 - 1, 4):
                for xx in range(ax0 + 3, ax1 - 1, 4):
                    d.point((xx, yy), fill=CRE[3])
    # almohadoncito en forma de corazón
    hx, hy = sx + 6, tope + 14
    for dy, (a, b) in enumerate(((-3, -1), (-4, 4), (-4, 4), (-3, 3), (-2, 2), (-1, 1), (0, 0))):
        R(d, hx + a, hy + dy, hx + b, hy + dy, ROJ[2])
    R(d, hx + 1, hy, hx + 3, hy, ROJ[2])
    d.point((hx, hy), fill=CRE[2])
    P(d, [(hx - 3, hy + 1), (hx - 2, hy + 1)], ROJ[3])
    P(d, [(hx + 4, hy + 2), (hx + 3, hy + 3), (hx + 2, hy + 4), (hx + 1, hy + 5)], ROJ[1])
    # --- frente: lo que cae se oscurece un tono
    tenir(c, [(cx0, frente), (cx1, frente), (cx1, abajo), (cx0, abajo)], SOMBRA, 0.16)
    R(d, cx0, frente - 1, sx - 2, frente - 1, AMA[3])
    R(d, cx0, abajo + 1, cx1, abajo + 1, MAD[0])
    # el sol de la ventana, en diagonal sobre el acolchado
    tenir(c, [(cx0 + 8, tope), (cx0 + 30, tope), (cx0 + 30 + 34, frente - 2), (cx0 + 8 + 34, frente - 2)], SOL, 0.22)
    # --- un vestido tendido a los pies de la cama (lila con lunares) y una campera
    for k in range(frente - tope + 6):
        a = 3 + k * 5 // 30
        R(d, cx0 + 9 - a, tope + 2 + k, cx0 + 9 + a, tope + 2 + k, LIL[2])
        if k > 11:
            d.point((cx0 + 8, tope + 2 + k), fill=LIL[1])
            d.point((cx0 + 11, tope + 2 + k), fill=LIL[3])
        d.point((cx0 + 9 - a, tope + 2 + k), fill=LIL[3])
        d.point((cx0 + 9 + a, tope + 2 + k), fill=LIL[1])
        if k % 4 == 1:
            d.point((cx0 + 8 + (k % 3), tope + 2 + k), fill=CRE[3])
    R(d, cx0 + 6, tope, cx0 + 12, tope + 2, LIL[2])
    R(d, cx0 + 8, tope, cx0 + 10, tope, CRE[2])
    R(d, cx0 + 6, tope + 11, cx0 + 12, tope + 11, LIL[0])
    # --- respaldos de madera pintada de crema, con corazón calado en la cabecera
    R(d, x0 + 1, y0 - 3, x0 + 4, y1 - 1, CRE[1])
    R(d, x0 + 1, y0 - 3, x0 + 4, y0 - 3, CRE[3])
    R(d, x0 + 1, y0 - 3, x0 + 1, y1 - 1, CRE[2])
    R(d, x0 + 4, y0 - 2, x0 + 4, y1 - 1, CRE[0])
    R(d, x1 - 6, y0 - 10, x1 - 1, y1 - 1, CRE[1])
    R(d, x1 - 6, y0 - 10, x1 - 1, y0 - 9, CRE[3])
    R(d, x1 - 6, y0 - 10, x1 - 6, y1 - 1, CRE[2])
    R(d, x1 - 2, y0 - 8, x1 - 1, y1 - 1, CRE[0])
    R(d, x1 - 5, y0 - 12, x1 - 2, y0 - 11, CRE[2])
    # una bufanda amarilla colgada de la piecera
    R(d, x0, y0 + 6, x0 + 5, y0 + 9, ROJ[1])
    R(d, x0, y0 + 6, x0 + 5, y0 + 6, ROJ[2])
    R(d, x0 + 1, y0 + 10, x0 + 3, y0 + 24, ROJ[1])
    for yy in range(y0 + 12, y0 + 24, 4):
        R(d, x0 + 1, yy, x0 + 3, yy, CRE[2])
    c = contornear(c)
    # guirnaldita de luces en la cabecera
    d = ImageDraw.Draw(c)
    for k, yy in enumerate(range(y0 - 6, y1 - 6, 6)):
        d.point((x1 - 4 + k % 2, yy), fill=AMA[1])
        d.point((x1 - 4 + k % 2, yy - 1), fill=AMA[3])
    return c


def capa_mesita():
    x0, y0, x1, y1 = MESITA
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 6, CRE[2])
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, CRE[3])
    R(d, x0 + 1, y0 + 6, x1 - 1, y0 + 6, CRE[0])
    # platito dorado para las velas
    R(d, x0 + 3, y0 + 4, x1 - 3, y0 + 5, AMA[1])
    R(d, x0 + 4, y0 + 3, x1 - 4, y0 + 3, AMA[2])
    R(d, x0 + 4, y0 + 5, x1 - 4, y0 + 5, AMA[0])
    # frente con cajón (pintada de crema, tirador de corazón)
    R(d, x0 + 2, y0 + 7, x1 - 2, y1 - 3, CRE[1])
    R(d, x0 + 2, y0 + 7, x1 - 2, y0 + 7, CRE[0])
    R(d, x1 - 3, y0 + 8, x1 - 2, y1 - 3, CRE[0])
    R(d, x0 + 4, y0 + 9, x1 - 4, y0 + 13, CRE[2])
    R(d, x0 + 4, y0 + 9, x1 - 4, y0 + 9, CRE[0])
    R(d, x0 + 4, y0 + 9, x0 + 4, y0 + 13, CRE[0])
    cxm = (x0 + x1) // 2
    P(d, [(cxm - 1, y0 + 11), (cxm + 1, y0 + 11), (cxm, y0 + 12), (cxm - 1, y0 + 12), (cxm + 1, y0 + 12)], AMA[1])
    R(d, x0 + 2, y1 - 2, x0 + 3, y1 - 1, CRE[0])
    R(d, x1 - 3, y1 - 2, x1 - 2, y1 - 1, CRE[0])
    return contornear(c)


def capa_escritorio():
    x0, y0, x1, y1 = ESCRITORIO
    c = capa()

    # --- silla a la izquierda, con un saquito colgado
    def silla(d):
        sx = x0 - 15
        R(d, sx, y0 - 8, sx + 10, y0 + 12, MADC[2])
        R(d, sx, y0 - 8, sx + 10, y0 - 8, MADC[3])
        R(d, sx + 2, y0 - 5, sx + 8, y0 + 2, MADC[1])
        R(d, sx, y0 + 13, sx + 11, y0 + 15, AMA[1])
        R(d, sx, y0 + 13, sx + 11, y0 + 13, AMA[2])
        R(d, sx, y0 + 16, sx + 1, y1, MADC[1])
        R(d, sx + 10, y0 + 16, sx + 11, y1, MADC[1])
        # saquito rosa
        R(d, sx - 1, y0 - 9, sx + 11, y0 + 4, ROS[2])
        R(d, sx - 1, y0 - 9, sx + 11, y0 - 9, ROS[3])
        R(d, sx + 10, y0 - 8, sx + 11, y0 + 4, ROS[1])
        R(d, sx + 4, y0 - 9, sx + 5, y0 + 4, ROS[1])
        R(d, sx - 2, y0 - 6, sx - 2, y0 + 8, ROS[2])
        P(d, [(sx + 2, y0 - 4), (sx + 8, y0 - 2), (sx + 2, y0)], CRE[3])
    poner(c, silla)

    # --- caballete con un cuadro a medio pintar, a la derecha
    def caballete(d):
        ex = x1 + 8
        R(d, ex, y0 - 28, ex + 1, y1, MADC[1])
        R(d, ex + 18, y0 - 28, ex + 19, y1, MADC[1])
        R(d, ex + 9, y0 - 32, ex + 10, y0 - 2, MADC[1])
        R(d, ex - 1, y0 + 2, ex + 20, y0 + 3, MADC[2])
        R(d, ex - 1, y0 + 2, ex + 20, y0 + 2, MADC[3])
        # lienzo
        a, b, cc, e = ex - 1, y0 - 26, ex + 20, y0 + 1
        R(d, a, b, cc, e, CRE[2])
        R(d, a, b, cc, b, CRE[3])
        R(d, cc, b + 1, cc, e, CRE[0])
        # lo pintado: un ramo de jazmines sobre fondo amarillo, sin terminar
        for yy in range(b + 2, e - 3):
            for xx in range(a + 2, cc - 1):
                if (xx - a) + (yy - b) < 34 + hsh(xx // 3, yy // 2, 51) % 7:
                    d.point((xx, yy), fill=AMA[2] if hsh(xx, yy, 52) % 4 else AMA[1])
        for fx, fy in ((a + 7, b + 8), (a + 12, b + 6), (a + 10, b + 12), (a + 15, b + 11), (a + 6, b + 14)):
            R(d, fx - 1, fy - 1, fx + 1, fy + 1, CRE[3])
            d.point((fx, fy), fill=AMA[0])
        for fx, fy in ((a + 9, b + 16), (a + 12, b + 15), (a + 11, b + 19), (a + 8, b + 10)):
            R(d, fx, fy, fx + 1, fy + 1, VER[1])
        R(d, a + 10, b + 17, a + 10, b + 22, VER[0])
        P(d, [(a + 16, b + 20), (a + 17, b + 21), (a + 15, b + 22)], MAD[1])
    poner(c, caballete)

    def mueble(d):
        R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 8, MADC[3])
        R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, h("#fbdcae"))
        R(d, x0 + 1, y0 + 9, x1 - 1, y0 + 10, MADC[2])
        R(d, x0 + 1, y0 + 10, x1 - 1, y0 + 10, MADC[1])
        R(d, x0 + 2, y0 + 11, x0 + 4, y1 - 1, MADC[2])
        R(d, x0 + 4, y0 + 11, x0 + 4, y1 - 1, MADC[1])
        R(d, x1 - 26, y0 + 11, x1 - 2, y1 - 3, MADC[2])
        R(d, x1 - 26, y0 + 11, x1 - 26, y1 - 3, MADC[1])
        for cy in (y0 + 12, y0 + 18):
            R(d, x1 - 23, cy, x1 - 5, cy + 4, MADC[1])
            R(d, x1 - 23, cy, x1 - 5, cy, MADC[0])
            R(d, x1 - 23, cy, x1 - 23, cy + 4, MADC[0])
            R(d, x1 - 22, cy + 4, x1 - 5, cy + 4, MADC[3])
            R(d, x1 - 15, cy + 2, x1 - 13, cy + 2, AMA[1])
        R(d, x1 - 25, y1 - 2, x1 - 23, y1 - 1, MADC[1])
        R(d, x1 - 5, y1 - 2, x1 - 3, y1 - 1, MADC[1])
        # una mochila/bolso colgando del costado
    poner(c, mueble)

    def lampara(d):
        lx = x0 + 8
        R(d, lx - 3, y0 + 3, lx + 3, y0 + 4, MAD[1])
        R(d, lx, y0 - 6, lx, y0 + 2, MAD[1])
        for k in range(9):
            ancho = 3 + k * 4 // 8
            R(d, lx - ancho, y0 - 15 + k, lx + ancho, y0 - 15 + k, AMA[1])
            R(d, lx - ancho, y0 - 15 + k, lx - ancho + 2, y0 - 15 + k, AMA[2])
            R(d, lx + ancho - 1, y0 - 15 + k, lx + ancho, y0 - 15 + k, AMA[0])
        R(d, lx - 7, y0 - 7, lx + 7, y0 - 7, AMA[3])
    poner(c, lampara)

    def cuaderno(d):              # cuaderno de dibujo abierto, con un dibujo empezado
        R(d, x0 + 17, y0 + 2, x0 + 36, y0 + 8, CRE[3])
        R(d, x0 + 26, y0 + 2, x0 + 26, y0 + 8, CRE[0])
        R(d, x0 + 17, y0 + 8, x0 + 36, y0 + 8, CRE[1])
        florcita(d, x0 + 21, y0 + 5, AMA[1], TER[1])
        R(d, x0 + 21, y0 + 7, x0 + 21, y0 + 7, VER[1])
        R(d, x0 + 29, y0 + 4, x0 + 34, y0 + 4, MAD[1])
        R(d, x0 + 29, y0 + 6, x0 + 32, y0 + 6, ROS[1])
    poner(c, cuaderno, MAD[1])

    def acuarelas(d):
        px = x0 + 38
        R(d, px, y0 + 4, px + 9, y0 + 8, CRE[1])
        for k, col in enumerate((ROJ[1], AMA[1], VER[1], CEL[1])):
            R(d, px + 1 + k * 2, y0 + 5, px + 2 + k * 2, y0 + 6, col)
        R(d, px + 2, y0 + 1, px + 8, y0 + 1, MAD[1])
        d.point((px + 9, y0 + 1), fill=ROJ[1])
    poner(c, acuarelas, MAD[1])

    def lapicero(d):
        px = x0 + 50
        R(d, px, y0 - 1, px + 5, y0 + 5, ROJ[2])
        R(d, px + 4, y0 - 1, px + 5, y0 + 5, ROJ[1])
        R(d, px, y0 - 1, px + 5, y0 - 1, ROJ[3])
        R(d, px + 1, y0 - 6, px + 1, y0 - 2, AMA[1]); d.point((px + 1, y0 - 7), fill=MAD[1])
        R(d, px + 3, y0 - 4, px + 3, y0 - 2, VER[1])
        R(d, px + 4, y0 - 7, px + 4, y0 - 2, CEL[1]); d.point((px + 4, y0 - 8), fill=CRE[3])
        R(d, px + 2, y0 - 9, px + 2, y0 - 2, MAD[2]); d.point((px + 2, y0 - 10), fill=ROS[1])
    poner(c, lapicero)

    def suculenta(d):
        sx = x0 + 57
        R(d, sx, y0, sx + 5, y0 + 5, TUR[1])
        R(d, sx + 4, y0, sx + 5, y0 + 5, TUR[0])
        R(d, sx, y0, sx + 5, y0, TUR[2])
        R(d, sx + 1, y0 - 4, sx + 4, y0 - 1, VER[1])
        P(d, [(sx, y0 - 3), (sx + 5, y0 - 3), (sx + 2, y0 - 6), (sx + 3, y0 - 5), (sx + 1, y0 - 5), (sx + 4, y0 - 5)], VER[1])
        P(d, [(sx + 1, y0 - 4), (sx + 3, y0 - 5), (sx + 2, y0 - 2)], VER[2])
    poner(c, suculenta)
    return c


# --- Sprites sueltos ------------------------------------------------------------------------------------------------
def sprite_corcho():
    w, alto = CORCHO[2] - CORCHO[0] + 1, CORCHO[3] - CORCHO[1] + 1
    c = capa(w, alto)
    d = ImageDraw.Draw(c)
    R(d, 0, 0, w - 1, alto - 1, TINTA)
    R(d, 1, 1, w - 2, alto - 2, MAD[2])
    R(d, 1, 1, w - 2, 1, MAD[3])
    R(d, 1, 1, 1, alto - 2, MAD[3])
    R(d, 2, alto - 2, w - 2, alto - 2, MAD[1])
    R(d, w - 2, 2, w - 2, alto - 2, MAD[1])
    R(d, 3, 3, w - 4, alto - 4, MAD[1])
    c1, c2, c3 = h("#e3b57c"), h("#d4a26a"), h("#eec795")
    R(d, 4, 4, w - 4, alto - 4, c1)
    R(d, 4, 4, w - 4, 4, c2)
    R(d, 4, 4, 4, alto - 4, c2)
    px = c.load()
    for y in range(6, alto - 5):
        for x in range(6, w - 5):
            v = hsh(x, y, 61)
            if v < 70:
                px[x, y] = c2
            elif v > 975:
                px[x, y] = c3
    # el lugar 12 (abajo a la derecha) no tiene marco: ahí van papelitos, una entrada y un corazón
    bx, by = 197, 36
    R(d, bx, by, bx + 11, by + 9, AMA[2]); R(d, bx + 2, by + 3, bx + 8, by + 3, AMA[0]); R(d, bx + 2, by + 5, bx + 6, by + 5, AMA[0])
    d.point((bx + 5, by + 1), fill=ROJ[1])
    R(d, bx + 14, by + 2, bx + 24, by + 8, ROSP[2]); R(d, bx + 16, by + 4, bx + 22, by + 4, ROS[1]); d.point((bx + 19, by + 2), fill=VER[1])
    hx, hy = bx + 6, by + 14
    for dy, (a, b) in enumerate(((-2, 2), (-3, 3), (-2, 2), (-1, 1), (0, 0))):
        R(d, hx + a, hy + dy, hx + b, hy + dy, ROJ[1])
    d.point((hx, hy), fill=c1)
    R(d, bx + 13, by + 12, bx + 25, by + 18, CRE[2]); R(d, bx + 15, by + 14, bx + 20, by + 14, TER[1]); R(d, bx + 15, by + 16, bx + 23, by + 16, CRE[0])
    R(d, bx + 22, by + 12, bx + 22, by + 18, CRE[0]); d.point((bx + 14, by + 12), fill=AMA[0])
    # banderitas de cinta entre los marcos
    for x in range(30, w - 20, 39):
        R(d, x + 4, 30, x + 8, 31, [ROS[1], TUR[1], AMA[1], LIL[1], VER[1]][(x // 39) % 5])
    return c


def sprite_marco(brilla=False):
    w, alto = MARCO
    c = capa(w, alto)
    d = ImageDraw.Draw(c)
    R(d, 0, 0, w - 1, alto - 1, h("#a8742c") if brilla else TINTA)
    R(d, 1, 1, w - 2, alto - 2, AMA[2] if brilla else AMA[1])
    R(d, 1, 1, w - 2, 1, AMA[3] if brilla else AMA[2])
    R(d, 1, 1, 1, alto - 2, AMA[3] if brilla else AMA[2])
    if not brilla:
        R(d, 2, alto - 2, w - 2, alto - 2, AMA[0])
        R(d, w - 2, 2, w - 2, alto - 2, AMA[0])
    R(d, 2, 2, w - 3, alto - 3, AMA[3] if brilla else CRE[1])
    R(d, 2, 2, w - 3, 2, AMA[2] if brilla else CRE[0])
    R(d, 2, 2, 2, alto - 3, AMA[2] if brilla else CRE[0])
    if brilla:
        P(d, [(w - 7, 5), (w - 7, 6), (w - 7, 7), (w - 8, 6), (w - 6, 6)], CRE[3])
    return c


def sprite_vela(prendida, cuadro=0):
    c = capa(4, 9)
    d = ImageDraw.Draw(c)
    R(d, 1, 5, 1, 8, CRE[2])
    R(d, 2, 5, 2, 8, CRE[0])
    if not prendida:
        d.point((1, 4), fill=TINTA)
        return c
    n = h("#e8913a")
    if cuadro == 0:
        P(d, [(2, 1)], n); P(d, [(1, 2), (2, 3)], AMA[3]); P(d, [(2, 2), (1, 3)], AMA[1]); P(d, [(1, 4), (2, 4)], n)
    else:
        P(d, [(1, 0), (1, 1)], n); P(d, [(1, 2), (2, 3)], AMA[1]); P(d, [(2, 2), (1, 3)], AMA[3]); P(d, [(1, 4), (2, 4)], n)
    return c


def sprite_buzon(con_carta):
    rojo = h("#cc5550")
    r1, r2 = h("#a8434a"), h("#e07a7a")
    c = capa(20, 16)
    d = ImageDraw.Draw(c)
    R(d, 2, 7, 17, 14, rojo)
    R(d, 3, 5, 16, 6, rojo)
    R(d, 5, 4, 14, 4, rojo)
    R(d, 7, 3, 12, 3, r2)
    R(d, 5, 4, 11, 4, r2)
    R(d, 3, 5, 5, 6, r2)
    R(d, 2, 7, 2, 11, r2)
    R(d, 15, 7, 17, 14, r1)
    R(d, 2, 14, 17, 14, r1)
    R(d, 15, 5, 16, 6, r1)
    R(d, 5, 8, 13, 8, OSC)
    R(d, 5, 9, 13, 9, r1)
    P(d, [(8, 11), (10, 11), (8, 12), (9, 12), (10, 12), (9, 13)], AMA[2])
    if con_carta:
        R(d, 6, 1, 12, 7, CRE[2])
        P(d, [(6, 1), (7, 2), (8, 3), (9, 4), (10, 3), (11, 2), (12, 1)], CRE[0])
        R(d, 12, 2, 12, 7, CRE[1])
        d.point((9, 6), fill=r2)
        R(d, 17, 2, 17, 6, AMA[1])
        R(d, 15, 2, 16, 3, AMA[1])
    return contornear(c)


# --- Armado ------------------------------------------------------------------------------------------------------------
def armar_base():
    img = capa()
    pintar_pared(img)
    pintar_piso(img)
    dibujar_lucecitas(img)
    # --- pared, de izquierda a derecha
    dibujo(img, 2, 25, "flor", ROS[1])
    dibujo(img, 4, 46, "perra", TUR[1])
    dibujo(img, 1, 68, "cara", AMA[1])
    dibujar_ventana(img)
    cuadro(img, 96, 13, 26, 22, "girasoles")
    dibujar_polaroids(img)
    poster(img, 358, 13, "luna")
    poster(img, 382, 15, "rayos")
    cuadro(img, 357, 47, 24, 18, "nenufares", MAD)
    dibujo(img, 386, 49, "vestido", VER[1])
    dibujo(img, 396, 53, "ojo", ROS[1], 10, 13)
    cuadro(img, 414, 12, 36, 17, "noche")
    dibujar_cruz(img)
    dibujar_puerta(img)
    poster(img, 458, 14, "playa")
    cuadro(img, 360, 70, 15, 18, "retrato", MAD)
    # sombra de la puerta sobre la pared
    d = ImageDraw.Draw(img)
    R(d, PUERTA[2] + 1, PUERTA[1] + 3, PUERTA[2] + 2, 91, PARED[0])
    # --- contra la pared: banco, perchero, mueble de las pelis, ganchos
    planta_grande(img, 11, 136, AMA, ((-1, -52, 5, 4, -1), (5, -45, 6, 4, 1), (-5, -40, 5, 4, -1),
                                      (4, -33, 6, 4, 1), (-4, -27, 5, 3, -1), (2, -22, 5, 3, 1)))
    dibujar_banco_ventana(img)
    dibujar_perchero(img)
    dibujar_mueble_pelis(img)
    dibujar_ganchos(img)

    def banquito(d):           # debajo del buzón: banquito con una planta y revistas
        R(d, 382, 108, 404, 110, MADC[3])
        R(d, 382, 110, 404, 110, MADC[1])
        R(d, 384, 111, 385, 119, MADC[2]); R(d, 401, 111, 402, 119, MADC[2])
        R(d, 386, 114, 400, 114, MADC[1])
        for k, t in enumerate((ROS, CRE, TUR)):
            R(d, 384 + k, 105 - k * 2, 394 + k, 106 - k * 2, t[2])
        R(d, 397, 102, 402, 107, ROSP[1]); R(d, 401, 102, 402, 107, ROSP[0])
        R(d, 398, 98, 401, 101, VER[1]); P(d, [(397, 99), (402, 98), (399, 96), (400, 97)], VER[1]); P(d, [(398, 98), (400, 99)], VER[2])
    poner(img, banquito)
    # sombras suaves en el friso, debajo de lo que está apoyado
    for a, b in ((24, 92), (158, 324), (380, 406)):
        sombra_rect(img, a + 2, 120, b + 2, 121, 0.18)
    # --- piso
    dibujar_alfombra_flor(img)
    dibujar_alfombrita(img)
    # la luz de la ventana: cuatro paños inclinados
    x0, x1, ya, yb, corr = 44, 104, 122, 160, 46

    def punto(u, v):
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    for ua, ub in ((0.0, 0.47), (0.53, 1.0)):
        for va, vb in ((0.0, 0.46), (0.54, 1.0)):
            tenir(img, [punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)], SOL, 0.6)
    ropa_tirada(img)
    dibujar_cucha(img)
    dibujar_bordes(img)
    # motitas de polvo dorado en el rayo de sol
    for k in range(14):
        xx, yy = 60 + hsh(k, 3, 71) % 90, 96 + hsh(k, 5, 72) % 60
        d.point((xx, yy), fill=CRE[3])
    return img


def sombras_de_muebles(img):
    x0, y0, x1, y1 = CAMA
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 3)
    sombra_rect(img, x1 + 1, y0 - 6, x1 + 3, y1)
    x0, y0, x1, y1 = MESITA
    sombra_rect(img, x0 + 2, y1 + 1, x1 + 2, y1 + 2)
    sombra_rect(img, x1 + 1, y0 + 4, x1 + 2, y1)
    x0, y0, x1, y1 = ESCRITORIO
    sombra_rect(img, x0 - 13, y1 + 1, x1 + 30, y1 + 2)
    sombra_rect(img, x0 + 5, y0 + 11, x1 - 27, y1, 0.28)
    for a, b, y in ((3, 26, 239), (458, 478, 250), (459, 480, 183), (46, 82, 252), (2, 22, 137)):
        sombra_rect(img, a, y, b, y + 1)


def cuarto_armado(fondo):
    img = fondo.copy()
    pegar(img, sprite_corcho(), (CORCHO[0], CORCHO[1]))
    d = ImageDraw.Draw(img)
    fotos = {0: (CEL[2], VER[2], ROJ[1]), 2: (NAR[2], TER[1], AZU[1])}
    for i in range(ZONAS):
        px, py = pos_marco(i)
        pegar(img, sprite_marco(brilla=(i == 1)), (px - MARCO[0] // 2, py - MARCO[1]))
        if i in fotos:
            a, b, c = fotos[i]
            R(d, px - 12, py - 18, px + 11, py - 3, a)
            R(d, px - 12, py - 9, px + 11, py - 3, b)
            R(d, px - 5, py - 13, px - 2, py - 6, c)
            R(d, px + 1, py - 14, px + 4, py - 6, MAD[0])
    pegar(img, sprite_buzon(True), (BUZON[0], BUZON[1]))
    for k in range(5):
        pegar(img, sprite_vela(True, k % 2), (MESITA[0] + 3 + k * 3 + (k // 2), MESITA[1] - 5))
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    base = armar_base()
    sombras_de_muebles(base)
    muebles = {"cama": capa_cama(), "mesita": capa_mesita(), "escritorio": capa_escritorio()}
    fondo = base.copy()
    for nombre in ("mesita", "cama", "escritorio"):
        pegar(fondo, muebles[nombre])
    fondo.save(SALIDA / "cuarto_fondo.png")
    base.save(SALIDA / "capas" / "cuarto_base.png")
    print("Capas sueltas (esquina de arriba a la izquierda de cada una):")
    for nombre, img in muebles.items():
        caja = img.getbbox()
        img.crop(caja).save(SALIDA / "capas" / f"{nombre}.png")
        print(f"  {nombre}.png  {caja[2] - caja[0]}x{caja[3] - caja[1]}  en ({caja[0]}, {caja[1]})")
    sprite_corcho().save(SALIDA / "corcho.png")
    sprite_marco().save(SALIDA / "marco_vacio.png")
    sprite_marco(brilla=True).save(SALIDA / "marco_brilla.png")
    sprite_vela(False).save(SALIDA / "vela_apagada.png")
    hoja = capa(8, 9)
    hoja.paste(sprite_vela(True, 0), (0, 0))
    hoja.paste(sprite_vela(True, 1), (4, 0))
    hoja.save(SALIDA / "vela_prendida.png")
    sprite_buzon(False).save(SALIDA / "buzon_vacio.png")
    sprite_buzon(True).save(SALIDA / "buzon_con_carta.png")

    escena = cuarto_armado(fondo)
    rena = Image.open(RAIZ / "personajes" / "rena" / "rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    duna = Image.open(RAIZ / "personajes" / "duna" / "duna_sentada_abajo.png").convert("RGBA")
    pies = (236, 206)
    pegar(escena, rena, (pies[0] - 12, pies[1] - 48))
    pegar(escena, duna, (pies[0] - 22 - 12, pies[1] + 6 - 24))
    margen = 8
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, ALTO * 4 + margen * 3), h("#fff1c1"))
    prev.paste(escena, (margen, margen))
    prev.paste(escena.resize((ANCHO * 3, ALTO * 3), Image.NEAREST), (margen, ALTO + margen * 2))
    prev.save(SALIDA / "preview_cuarto.png")
    print("Listo:", SALIDA)


if __name__ == "__main__":
    main()
