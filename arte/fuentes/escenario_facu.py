#!/usr/bin/env python3
"""El cumple de Facu (la primera zona) -- el living, 480x270.

Regenera todo con:  python3 arte/fuentes/escenario_facu.py

Respeta las posiciones de scripts/zonas/facu/living.gd (la única sala con fondo:
conquista.gd es interfaz y se dibuja arriba del living). Los `bloque` tienen el
origen ABAJO AL CENTRO; las constantes de abajo ya están pasadas a rectángulos
(x0, y0, x1, y1) inclusivos. Mismo estilo y mismas herramientas que el cuarto
(se importan de escenario_cuarto.py, que no se toca).

Salidas (en arte/escenarios/facu/):
  living_fondo.png              todo lo fijo (con sillón, mesa, planta y tele apagada)
  capas/living_base.png         lo mismo SIN sillón, mesa ni planta
  capas/sillon.png, mesa.png, planta.png      esos muebles sueltos (para ordenar por Y)
  tele_prendida.png             la pantalla prendida, hoja de 2 cuadros de 54x30
  globos_3.png, globos_2.png    el racimo atado a la pared (24x50), con y sin el rojo
  globo.png                     el globo rojo suelto (el que se lleva Duna)
  guitarra.png, control.png, anteojos.png, sanguche.png, picada.png
  papas.png                     hoja de 3 papas de 4x3
  celular_foto.png              el celular de Facu sobre la pila de libros (la foto)
  preview_facu.png              el living armado con Rena, Oco y Duna, a 1x y a 3x
"""
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cuarto import (  # noqa: E402
    h, R, P, capa, contornear, tenir, sombra_rect, pegar, recortar, hoja_planta,
    TINTA, OSC, M1, M2, M3, M4, A0, A1, A2, A3, C1, C2, C3, R1, R2, R3, V1, V2, V3,
    NAR, BARRO, BARRO2, SOL, VACIO, ANCHO, ALTO, RAIZ,
)

SALIDA = RAIZ / "escenarios" / "facu"

# --- Geometría sacada de living.gd (rectángulos inclusivos) ---------------------
PISO_Y = 104                                  # donde termina la pared
LIMITES = (20, 104, 459, 255)                 # zona caminable (los pies)
TELE = (50, 56, 110, 91)                      # el aparato
PANTALLA = (53, 59, 106, 88)                  # 54x30: acá va tele_prendida.png
MUEBLE_TELE = (44, 92, 115, 107)              # obstáculo Rect2(44, 92, 72, 16)
SILLON = (36, 148, 131, 175)                  # SILLON = Rect2(36, 148, 96, 28)
ASIENTOS = (60, 84, 108)                      # x de cada lugar (los pies van en y = 168)
MESA = (300, 128, 429, 173)                   # MESA = Rect2(300, 128, 130, 46)
MACETA = (254, 100, 269, 111)                 # obstáculo Rect2(254, 100, 16, 12)
PUERTA = (434, 40, 469, 103)                  # la puerta a la cocina
GLOBOS = (172, 58, 195, 107)                  # bloque (184, 108) de 24x50
GUITARRA = (226, 114)                         # bloque de 9x24 (abajo al centro)
CONTROL = (126, 160)                          # bloque de 10x4
PICADA = (314, 136)                           # bloque de 16x6
CELULAR = (129, 231)                          # esquina de celular_foto.png

# --- Tonos propios de la casa de Facu (todos cálidos) ---------------------------
PARED, PARED_RAYA, PARED_SOMBRA = h("#f9e0b8"), h("#f6d7a8"), h("#e9c391")
BALDOSA, BALDOSA_B, BALDOSA_LUZ, JUNTA = h("#e4b98a"), h("#dcae7e"), h("#edc89c"), h("#c79667")
SG1, SG2, SG3, SG4, SG5 = h("#3f6b4a"), h("#55824f"), h("#6f9a5a"), h("#8db26c"), h("#a8c483")
TV1, TV2, TV3 = h("#3a2622"), h("#5a3a30"), h("#8f6048")
PANT, PANT_B = h("#463a52"), h("#5a4c66")     # pantalla apagada (violeta tibio, no gris)
AZ1, AZ2, AZ3 = h("#4b4e7a"), h("#8a87b8"), h("#b9b6dc")
ROJO = h("#e05a5f")
COLA, COLA_L = h("#5a2a22"), h("#7a3a2e")
MADERA_L = h("#f2c896")

LETRAS = {
    "F": ("11111", "10000", "11110", "10000", "10000"),
    "E": ("11111", "10000", "11110", "10000", "11111"),
    "L": ("10000", "10000", "10000", "10000", "11111"),
    "I": ("11111", "00100", "00100", "00100", "11111"),
    "Z": ("11111", "00010", "00100", "01000", "11111"),
    "C": ("01111", "10000", "10000", "10000", "01111"),
    "U": ("10001", "10001", "10001", "10001", "01110"),
    "M": ("10001", "11011", "10101", "10001", "10001"),
    "P": ("11110", "10001", "11110", "10000", "10000"),
    "A": ("01110", "10001", "11111", "10001", "10001"),
}


def letra(d, ch, x, y, color, k=1):
    for fy, fila in enumerate(LETRAS[ch]):
        for fx, bit in enumerate(fila):
            if bit == "1":
                R(d, x + fx * k, y + fy * k, x + fx * k + k - 1, y + fy * k + k - 1, color)


# --- Pared y piso ----------------------------------------------------------------
def pintar_pared(img):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, PISO_Y - 1, PARED)
    # Empapelado a rayas anchas, apenas más oscuras
    for x in range(0, ANCHO, 16):
        R(d, x + 4, 4, x + 10, 96, PARED_RAYA)
    # Moldura de arriba
    R(d, 0, 0, ANCHO - 1, 1, M4)
    R(d, 0, 2, ANCHO - 1, 2, M3)
    R(d, 0, 3, ANCHO - 1, 3, PARED_SOMBRA)
    # Zócalo de madera
    R(d, 0, 97, ANCHO - 1, 97, PARED_SOMBRA)
    R(d, 0, 98, ANCHO - 1, 98, M4)
    R(d, 0, 99, ANCHO - 1, 102, M3)
    R(d, 0, 103, ANCHO - 1, 103, M2)


def pintar_piso(img):
    """Baldosones cálidos de 32x16 (más anchos que altos, por la perspectiva)."""
    d = ImageDraw.Draw(img)
    azar = random.Random(11)
    R(d, 0, PISO_Y, ANCHO - 1, ALTO - 1, BALDOSA)
    for y in range(PISO_Y, ALTO, 16):
        for x in range(0, ANCHO, 32):
            t = azar.random()
            if t < 0.35:
                R(d, x, y, x + 31, y + 15, BALDOSA_B)
            elif t < 0.5:
                R(d, x, y, x + 31, y, BALDOSA_LUZ)
            # motitas de la cerámica
            for _ in range(2):
                mx, my = x + azar.randrange(3, 28), y + azar.randrange(3, 13)
                R(d, mx, my, mx + azar.randrange(0, 2), my, BALDOSA_LUZ if azar.random() < 0.5 else BALDOSA_B)
            R(d, x + 31, y, x + 31, y + 15, JUNTA)
        R(d, 0, y + 15, ANCHO - 1, y + 15, JUNTA)
    R(d, 0, PISO_Y, ANCHO - 1, PISO_Y, JUNTA)          # sombrita del zócalo
    # El borde de adelante (la pared de este lado, vista de arriba)
    R(d, 0, ALTO - 6, ANCHO - 1, ALTO - 6, TINTA)
    R(d, 0, ALTO - 5, ANCHO - 1, ALTO - 5, M2)
    R(d, 0, ALTO - 4, ANCHO - 1, ALTO - 1, M1)


# --- Decoración de la pared -------------------------------------------------------
def dibujar_banderines(img):
    """Guirnalda de banderines de colores, de punta a punta."""
    d = ImageDraw.Draw(img)
    c = capa()
    dc = ImageDraw.Draw(c)
    colores = [A1, R2, V3, C1, NAR]
    ganchos = list(range(-8, ANCHO + 96, 96))
    n = 0
    for a, b in zip(ganchos, ganchos[1:]):
        for x in range(a, b + 1):
            t = (x - a) / (b - a)
            y = 5 + round(24 * t * (1 - t))
            if 0 <= x < ANCHO:
                d.point((x, y), fill=M1)
            if (x - a) % 12 == 6:
                col = colores[n % len(colores)]
                n += 1
                for k in range(6):                     # triangulito de 7 de ancho
                    medio = 3 - (k + 1) // 2
                    R(dc, x - medio, y + 1 + k, x + medio, y + 1 + k, col)
                dc.point((x + 1, y + 2), fill=mezcla_oscura(col))
        if 0 <= a < ANCHO:
            R(d, a - 1, 4, a + 1, 5, M1)
    pegar(img, contornear(c, M2))


def mezcla_oscura(c):
    return tuple(max(0, v - 30) for v in c[:3]) + (255,)


def dibujar_cartel(img):
    """El cartel de cumple, letra por letra en tarjetitas colgadas de un hilo."""
    d = ImageDraw.Draw(img)
    # hilo de la fila de arriba, de gancho a gancho
    d.line([(304, 20), (310, 23), (420, 23), (426, 20)], fill=M1)
    R(d, 303, 19, 304, 20, M2)
    R(d, 426, 19, 427, 20, M2)
    c = capa()
    dc = ImageDraw.Draw(c)
    fondos = [A2, C1, R3]
    x = 311
    for i, ch in enumerate("FELIZ CUMPLE"):
        if ch != " ":
            R(dc, x, 24, x + 6, 32, fondos[i % 3])
            R(dc, x, 32, x + 6, 32, mezcla_oscura(fondos[i % 3]))
            letra(dc, ch, x + 1, 26, R1)
        x += 9
    pegar(img, contornear(c, M2))
    # la fila de abajo cuelga de la de arriba
    d.line([(340, 33), (340, 37)], fill=M1)
    d.line([(390, 33), (390, 37)], fill=M1)
    c = capa()
    dc = ImageDraw.Draw(c)
    x = 336
    for i, ch in enumerate("FACU"):
        R(dc, x, 38, x + 13, 52, A1)
        R(dc, x, 38, x + 13, 38, A2)
        R(dc, x, 52, x + 13, 52, A0)
        letra(dc, ch, x + 2, 40, M1, 2)
        x += 15
    pegar(img, contornear(c))
    # sombrita en la pared
    R(d, 337, 54, 396, 54, PARED_SOMBRA)


def dibujar_ventana(img, x0=124, y0=28, x1=163, y1=79):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, M3)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, M4)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1 - 1, M4)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1 - 1, M2)
    gx0, gy0, gx1, gy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, M2)
    R(d, gx0, gy0, gx1, gy0 + 13, h("#f9cfa6"))
    R(d, gx0, gy0 + 14, gx1, gy0 + 27, h("#fbe0a6"))
    R(d, gx0, gy0 + 28, gx1, gy1, A3)
    for x in range(gx0, gx1 + 1):
        if (x // 3) % 2:
            d.point((x, gy0 + 14), fill=h("#f9cfa6"))
        if (x // 4) % 2:
            d.point((x, gy0 + 28), fill=h("#fbe0a6"))
    for nx, ny, largo in ((gx0 + 3, gy0 + 5, 10), (gx0 + 17, gy0 + 10, 12)):
        R(d, nx + 2, ny - 1, nx + largo - 3, ny - 1, C1)
        R(d, nx, ny, nx + largo, ny, C1)
        R(d, nx + 1, ny + 1, nx + largo - 1, ny + 1, R3)
    sx, sy = gx1 - 9, gy0 + 29
    d.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=A2)
    d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=C1)
    # techos y árboles a contraluz
    R(d, gx0, gy1 - 6, gx1, gy1, h("#e9c27e"))
    R(d, gx0 + 2, gy1 - 11, gx0 + 11, gy1, h("#e9c27e"))
    R(d, gx0 + 4, gy1 - 8, gx0 + 5, gy1 - 6, A3)
    R(d, gx0 + 8, gy1 - 8, gx0 + 9, gy1 - 6, A3)
    for ax, r in ((gx0 + 17, 5), (gx0 + 25, 4)):
        d.ellipse([ax - r, gy1 - 4 - r, ax + r, gy1 - 4 + r], fill=V2)
        d.ellipse([ax - r, gy1 - 5 - r, ax + r - 2, gy1 - 6 + r - 2], fill=V3)
    R(d, gx0, gy1 - 1, gx1, gy1, V2)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    R(d, mx, gy0, mx + 1, gy1, M3)
    R(d, mx, gy0, mx, gy1, M4)
    R(d, gx0, my, gx1, my + 1, M3)
    R(d, gx0, my, gx1, my, M4)
    for k in range(5):
        d.point((gx0 + 2 + k, gy0 + 7 - k), fill=C1)
        d.point((mx + 4 + k, gy0 + 7 - k), fill=C1)
    R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 1, M4)
    R(d, x0 - 2, y1 + 2, x1 + 2, y1 + 3, M3)
    R(d, x0 - 1, y1 + 4, x1 + 1, y1 + 4, M2)
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    R(d, x1 + 1, y0 + 3, x1 + 2, y1, PARED_SOMBRA)
    R(d, x0 + 1, y1 + 6, x1 + 3, y1 + 6, PARED_SOMBRA)


def dibujar_cuadros(img):
    d = ImageDraw.Draw(img)
    for x0, y0, x1, y1, tipo in ((201, 32, 223, 49, "paisaje"), (230, 38, 246, 59, "flor"), (207, 55, 220, 68, "sol")):
        c = capa()
        dc = ImageDraw.Draw(c)
        R(dc, x0, y0, x1, y1, M3)
        R(dc, x0, y0, x1, y0, M4)
        R(dc, x0, y0, x0, y1, M4)
        R(dc, x0 + 1, y1, x1, y1, M2)
        R(dc, x1, y0 + 1, x1, y1, M2)
        R(dc, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C1)
        ix0, iy0, ix1, iy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
        if tipo == "paisaje":
            R(dc, ix0, iy0, ix1, iy1, h("#fbe0a6"))
            R(dc, ix0, iy1 - 4, ix1, iy1, V3)
            dc.polygon([(ix0 + 2, iy1 - 4), (ix0 + 7, iy0 + 3), (ix0 + 12, iy1 - 4)], fill=R3)
            dc.polygon([(ix0 + 8, iy1 - 4), (ix0 + 13, iy0 + 5), (ix1, iy1 - 4)], fill=R2)
            R(dc, ix1 - 3, iy0 + 1, ix1 - 2, iy0 + 2, A1)
        elif tipo == "flor":
            R(dc, ix0, iy0, ix1, iy1, A3)
            R(dc, ix0 + 5, iy0 + 7, ix0 + 5, iy1 - 1, V1)
            P(dc, [(ix0 + 4, iy0 + 11), (ix0 + 3, iy0 + 10), (ix0 + 6, iy0 + 9), (ix0 + 7, iy0 + 8)], V2)
            R(dc, ix0 + 3, iy0 + 2, ix0 + 7, iy0 + 6, A1)
            P(dc, [(ix0 + 3, iy0 + 2), (ix0 + 7, iy0 + 2), (ix0 + 3, iy0 + 6), (ix0 + 7, iy0 + 6)], A3)
            R(dc, ix0 + 4, iy0 + 3, ix0 + 6, iy0 + 5, M3)
        else:
            R(dc, ix0, iy0, ix1, iy1, R3)
            R(dc, ix0 + 2, iy0 + 2, ix1 - 2, iy1 - 2, A2)
            R(dc, ix0 + 3, iy0 + 3, ix1 - 3, iy1 - 3, C1)
        pegar(img, contornear(c))
        R(d, x1 + 2, y0 + 2, x1 + 2, y1 + 1, PARED_SOMBRA)
        R(d, x0 + 1, y1 + 2, x1 + 2, y1 + 2, PARED_SOMBRA)
    # reloj de pared
    c = capa()
    dc = ImageDraw.Draw(c)
    cx, cy = 289, 34
    dc.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=M3)
    dc.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=C1)
    P(dc, [(cx, cy - 4), (cx, cy + 4), (cx - 4, cy), (cx + 4, cy)], M2)
    dc.line([(cx, cy), (cx, cy - 3)], fill=OSC)
    dc.line([(cx, cy), (cx + 2, cy + 1)], fill=OSC)
    dc.point((cx - 5, cy - 4), fill=M4)
    pegar(img, contornear(c))
    R(d, cx + 9, cy - 3, cx + 9, cy + 5, PARED_SOMBRA)


def dibujar_puerta_cocina(img):
    """La puerta a la cocina, abierta: se ve un pedacito de mesada y los azulejos."""
    x0, y0, x1, y1 = PUERTA
    c = capa()
    d = ImageDraw.Draw(c)
    # marco
    R(d, x0 + 1, y0 + 1, x1 - 1, y1, C2)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, C1)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1, C1)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1, C3)
    # el hueco
    ax0, ay0, ax1 = x0 + 5, y0 + 5, x1 - 5
    R(d, ax0 - 1, ay0 - 1, ax1 + 1, y1, TINTA)
    R(d, ax0, ay0, ax1, y1, A3)                         # pared de la cocina, bien iluminada
    R(d, ax0, ay0, ax1, ay0 + 1, A2)                    # sombra del dintel
    # azulejos
    R(d, ax0, ay0 + 16, ax1, ay0 + 33, C1)
    for x in range(ax0 + 5, ax1, 6):
        R(d, x, ay0 + 16, x, ay0 + 33, C2)
    for y in (ay0 + 16, ay0 + 22, ay0 + 28):
        R(d, ax0, y, ax1, y, C2)
    # estante con frascos
    R(d, ax0, ay0 + 9, ax0 + 14, ay0 + 10, M3)
    R(d, ax0 + 2, ay0 + 5, ax0 + 4, ay0 + 8, R2)
    R(d, ax0 + 6, ay0 + 4, ax0 + 8, ay0 + 8, V2)
    R(d, ax0 + 10, ay0 + 6, ax0 + 12, ay0 + 8, A1)
    # mesada y bajo mesada
    R(d, ax0, ay0 + 34, ax0 + 17, ay0 + 36, M4)
    R(d, ax0, ay0 + 37, ax0 + 17, ay0 + 37, M2)
    R(d, ax0, ay0 + 38, ax0 + 16, y1 - 6, C2)
    R(d, ax0 + 16, ay0 + 38, ax0 + 16, y1 - 6, C3)
    R(d, ax0 + 8, ay0 + 38, ax0 + 8, y1 - 6, C3)
    P(d, [(ax0 + 6, ay0 + 44), (ax0 + 10, ay0 + 44)], A0)
    # una olla y una botella de Coca esperando en la mesada
    R(d, ax0 + 2, ay0 + 29, ax0 + 8, ay0 + 33, R2)
    R(d, ax0 + 1, ay0 + 29, ax0 + 9, ay0 + 29, R1)
    R(d, ax0 + 12, ay0 + 26, ax0 + 14, ay0 + 33, COLA)
    R(d, ax0 + 12, ay0 + 29, ax0 + 14, ay0 + 30, R1)
    d.point((ax0 + 13, ay0 + 25), fill=R1)
    # piso de la cocina, en damero
    for y in range(y1 - 5, y1 + 1, 3):
        for x in range(ax0, ax1 + 1, 3):
            col = C1 if ((x - ax0) // 3 + (y - y1) // 3) % 2 else A2
            R(d, x, y, min(x + 2, ax1), min(y + 2, y1), col)
    # la hoja de la puerta, abierta hacia adentro (se ve de canto)
    R(d, ax1 - 5, ay0, ax1, y1, M3)
    R(d, ax1 - 5, ay0, ax1 - 5, y1, M4)
    R(d, ax1, ay0, ax1, y1, M2)
    R(d, ax1 - 6, ay0, ax1 - 6, y1, TINTA)
    R(d, ax1 - 4, ay0 + 30, ax1 - 3, ay0 + 31, A1)
    pegar(img, contornear(c))
    d = ImageDraw.Draw(img)
    R(d, x1 + 1, y0 + 3, x1 + 2, 96, PARED_SOMBRA)


def dibujar_lampara(img, cx=26):
    """Lámpara de pie en el rincón, prendida."""
    # el resplandor en la pared (un octágono plano, sin degradé)
    tenir(img, [(cx - 8, 28), (cx + 8, 28), (cx + 19, 40), (cx + 19, 66), (cx + 9, 78),
                (cx - 9, 78), (cx - 19, 66), (cx - 19, 40)], SOL, 0.45)
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, cx, 61, cx, 100, M2)
    R(d, cx - 5, 101, cx + 5, 103, M2)
    R(d, cx - 4, 101, cx + 4, 101, M3)
    for i, y in enumerate(range(45, 61)):
        medio = 4 + i * 4 // 15
        R(d, cx - medio, y, cx + medio, y, A2)
        R(d, cx - medio, y, cx - medio + 1, y, A3)
        R(d, cx + medio - 2, y, cx + medio, y, A1)
    R(d, cx - 8, 60, cx + 8, 60, A0)
    R(d, cx - 3, 45, cx + 3, 45, A3)
    pegar(img, contornear(c))


def dibujar_regalos(img):
    """Los regalos apilados en el rincón (fuera de la zona caminable)."""
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, 2, 95, 15, 107, R2)
    R(d, 2, 95, 15, 96, R3)
    R(d, 12, 97, 15, 107, R1)
    R(d, 7, 95, 8, 107, A1)
    R(d, 2, 100, 15, 100, A1)
    P(d, [(5, 93), (6, 92), (7, 93), (8, 94), (9, 93), (10, 92), (11, 93)], A1)
    pegar(img, contornear(c))
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, 10, 102, 18, 109, A2)
    R(d, 16, 103, 18, 109, A1)
    R(d, 13, 102, 14, 109, V2)
    R(d, 10, 105, 18, 105, V2)
    pegar(img, contornear(c))


def dibujar_tele(img):
    x0, y0, x1, y1 = MUEBLE_TELE
    c = capa()
    d = ImageDraw.Draw(c)
    # mueble bajo: tapa y frente con dos puertas y un hueco al medio
    R(d, x0 + 1, y0, x1 - 1, y0 + 2, M4)
    R(d, x0 + 1, y0, x1 - 1, y0, MADERA_L)
    R(d, x0 + 2, y0 + 3, x1 - 2, y1 - 2, M3)
    R(d, x0 + 2, y0 + 3, x1 - 2, y0 + 3, M2)
    for px0, px1 in ((x0 + 4, x0 + 24), (x1 - 24, x1 - 4)):
        R(d, px0, y0 + 5, px1, y1 - 4, h("#bd7a49"))
        R(d, px0, y0 + 5, px1, y0 + 5, M2)
        R(d, px0, y0 + 5, px0, y1 - 4, M2)
        R(d, px0 + 1, y1 - 4, px1, y1 - 4, M4)
    P(d, [(x0 + 22, y0 + 9), (x1 - 22, y0 + 9)], A1)
    R(d, x0 + 27, y0 + 5, x1 - 27, y1 - 4, M1)           # el hueco
    R(d, x0 + 29, y0 + 8, x1 - 31, y1 - 5, TV2)          # un equipo adentro
    P(d, [(x0 + 31, y0 + 10), (x0 + 33, y0 + 10)], A1)
    d.point((x1 - 33, y0 + 10), fill=R2)
    R(d, x0 + 3, y1 - 1, x0 + 5, y1, M2)
    R(d, x1 - 5, y1 - 1, x1 - 3, y1, M2)
    pegar(img, contornear(c))
    # la tele (apagada)
    tx0, ty0, tx1, ty1 = TELE
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 2, TV1)
    R(d, tx0 + 1, ty0 + 1, tx1 - 1, ty0 + 1, TV2)
    R(d, tx0 + 1, ty0 + 1, tx0 + 1, ty1 - 2, TV2)
    R(d, 72, ty1 - 1, 88, ty1 - 1, TV1)
    px0, py0, px1, py1 = PANTALLA
    R(d, px0, py0, px1, py1, PANT)
    for k in range(0, 12):                               # reflejo de la ventana
        R(d, px0 + 8 + k, py0 + 13 - k, px0 + 12 + k, py0 + 13 - k, PANT_B)
        R(d, px0 + 18 + k, py0 + 13 - k, px0 + 19 + k, py0 + 13 - k, PANT_B)
    d.point((tx1 - 4, ty1 - 3), fill=R2)                 # lucecita de stand-by
    pegar(img, contornear(c))


def sprite_tele_prendida():
    """Hoja de 2 cuadros de 54x30: un recital al atardecer, con notas que se mueven."""
    hoja = capa(108, 30)
    for cuadro in range(2):
        d = ImageDraw.Draw(hoja)
        ox = cuadro * 54
        R(d, ox, 0, ox + 53, 29, A2)
        R(d, ox, 0, ox + 53, 9, h("#f9cfa6"))
        R(d, ox, 10, ox + 53, 18, h("#fbe0a6"))
        d.ellipse([ox + 19, 6, ox + 35, 22], fill=C1)                 # sol / reflector
        # el público a contraluz, con los brazos arriba
        for i, x in enumerate(range(ox + 1, ox + 53, 5)):
            alto = 6 + (i * 7 + cuadro * 3) % 4
            R(d, x, 29 - alto, x + 3, 29, R1)
            if (i + cuadro) % 2:
                R(d, x, 29 - alto - 3, x, 29 - alto, R1)
                R(d, x + 3, 29 - alto - 2, x + 3, 29 - alto, R1)
        # notas musicales
        for i, (nx, ny) in enumerate(((6, 8), (42, 5), (46, 14), (11, 15))):
            ny += (1 if (i + cuadro) % 2 else -1)
            R(d, ox + nx, ny, ox + nx, ny + 5, M1)
            R(d, ox + nx - 2, ny + 4, ox + nx, ny + 6, M1)
            R(d, ox + nx, ny, ox + nx + 2, ny + 1, M1)
    return hoja


# --- Alfombra -----------------------------------------------------------------------
def dibujar_alfombra(img, x0=30, y0=186, x1=250, y1=234):
    c = capa()
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x1, y1], radius=3, fill=R1)
    R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, A1)
    R(d, x0 + 4, y0 + 4, x1 - 4, y1 - 4, h("#f8e6c6"))
    R(d, x0 + 7, y0 + 7, x1 - 7, y0 + 7, R2)
    R(d, x0 + 7, y1 - 7, x1 - 7, y1 - 7, R2)
    R(d, x0 + 7, y0 + 7, x0 + 7, y1 - 7, R2)
    R(d, x1 - 7, y0 + 7, x1 - 7, y1 - 7, R2)
    cy = (y0 + y1) // 2
    for k, xx in enumerate(range(x0 + 22, x1 - 14, 22)):
        col, cen = (R2, A1) if k % 2 == 0 else (A1, R2)
        for r in range(5):                              # rombo
            R(d, xx - (4 - r) * 2, cy - r, xx + (4 - r) * 2, cy - r, col)
            R(d, xx - (4 - r) * 2, cy + r, xx + (4 - r) * 2, cy + r, col)
        R(d, xx - 2, cy - 1, xx + 2, cy + 1, cen)
        for yy in (y0 + 13, y1 - 13):
            P(d, [(xx + 11, yy), (xx + 10, yy), (xx + 12, yy), (xx + 11, yy - 1), (xx + 11, yy + 1)], R3)
    R(d, x0 + 2, y1 - 1, x1 - 2, y1, h("#8f363f"))
    c = contornear(c, M1)
    d = ImageDraw.Draw(c)
    for y in range(y0 + 3, y1 - 1, 2):                  # flecos
        R(d, x0 - 3, y, x0 - 2, y, C2)
        R(d, x1 + 2, y, x1 + 3, y, C2)
        d.point((x0 - 4, y), fill=C3)
        d.point((x1 + 4, y), fill=C3)
    pegar(img, c)


def dibujar_confeti(img):
    """Papelitos en el piso (planos: se pueden pisar)."""
    d = ImageDraw.Draw(img)
    azar = random.Random(4)
    colores = [A1, R2, C1, V3, ROJO, A3]
    for _ in range(90):
        x, y = azar.randrange(24, 456), azar.randrange(110, 258)
        if 26 <= x <= 254 and 182 <= y <= 238:          # no arriba de la alfombra
            continue
        col = azar.choice(colores)
        d.point((x, y), fill=col)
        if azar.random() < 0.4:
            d.point((x + 1, y), fill=col)
    # un par de serpentinas
    for sx, sy, col in ((280, 216, R2), (392, 232, A1), (218, 138, V3), (60, 246, A1)):
        for k in range(12):
            d.point((sx + k, sy + (1 if (k // 2) % 2 else 0) + k // 5), fill=col)


# --- Muebles en capas ------------------------------------------------------------------
def capa_sillon():
    """Sillón de tres cuerpos, de frente. Los pies de los sentados van en y = 168."""
    x0, y0, x1, y1 = SILLON
    c = capa()
    d = ImageDraw.Draw(c)
    yr = y0 - 17                                         # arriba del respaldo
    # respaldo: cara de arriba y frente
    d.rounded_rectangle([x0 + 3, yr, x1 - 3, y0 + 6], radius=3, fill=SG3)
    R(d, x0 + 5, yr, x1 - 5, yr + 1, SG5)
    R(d, x0 + 4, yr + 2, x1 - 4, yr + 3, SG4)
    R(d, x0 + 4, yr + 4, x1 - 4, yr + 4, SG2)
    # apoyabrazos (se ven de arriba: una tira larga con el frente redondeado)
    for ax0, ax1 in ((x0, x0 + 11), (x1 - 11, x1)):
        d.rounded_rectangle([ax0, y0 - 9, ax1, y1 - 2], radius=3, fill=SG4)
        R(d, ax0 + 2, y0 - 8, ax1 - 3, y0 - 8, SG5)
        R(d, ax0 + 1, y0 - 6, ax0 + 2, y1 - 12, SG5)
        R(d, ax1 - 1, y0 - 6, ax1, y1 - 11, SG3)
        d.rounded_rectangle([ax0, y1 - 10, ax1, y1 - 2], radius=2, fill=SG3)
        R(d, ax0 + 1, y1 - 10, ax1 - 1, y1 - 10, SG2)
        R(d, ax0 + 2, y1 - 3, ax1 - 2, y1 - 2, SG2)
    # asiento: tres almohadones y el frente
    R(d, x0 + 12, y0 + 3, x1 - 12, y1 - 10, SG4)
    R(d, x0 + 12, y1 - 9, x1 - 12, y1 - 3, SG2)
    R(d, x0 + 12, y1 - 9, x1 - 12, y1 - 9, SG3)
    R(d, x0 + 12, y1 - 3, x1 - 12, y1 - 3, SG1)
    for cx in ASIENTOS:
        R(d, cx - 11, y0 + 3, cx + 11, y0 + 3, SG5)
        R(d, cx - 11, y0 + 4, cx - 11, y1 - 11, SG5)
        R(d, cx + 11, y0 + 4, cx + 11, y1 - 10, SG3)
        R(d, cx - 10, y1 - 10, cx + 11, y1 - 10, SG3)
        R(d, cx + 12, y0 + 3, cx + 12, y1 - 4, SG1) if cx != ASIENTOS[-1] else None
        # costuras del respaldo, encima de cada almohadón
        R(d, cx + 12, yr + 5, cx + 12, y0 + 2, SG2) if cx != ASIENTOS[-1] else None
        P(d, [(cx - 4, yr + 10), (cx + 4, yr + 10)], SG2)    # botoncitos
        P(d, [(cx - 4, yr + 9), (cx + 4, yr + 9)], SG4)
    R(d, x0 + 12, y0 + 2, x1 - 12, y0 + 2, SG1)           # la raya donde se hunde el asiento
    R(d, x0 + 11, y0 - 3, x0 + 11, y1 - 11, SG1)
    R(d, x1 - 11, y0 - 3, x1 - 11, y1 - 11, SG1)
    # patitas
    for px in (x0 + 3, x1 - 5):
        R(d, px, y1 - 1, px + 2, y1, M1)
    c = contornear(c)
    # almohadones sueltos, apoyados en el respaldo
    o = capa()
    d = ImageDraw.Draw(o)
    d.rounded_rectangle([x0 + 13, y0 - 10, x0 + 24, y0 + 3], radius=2, fill=A1)
    R(d, x0 + 14, y0 - 9, x0 + 22, y0 - 9, A2)
    R(d, x0 + 14, y0 - 8, x0 + 14, y0 + 1, A2)
    R(d, x0 + 23, y0 - 7, x0 + 24, y0 + 2, A0)
    R(d, x0 + 15, y0 + 3, x0 + 23, y0 + 3, A0)
    P(d, [(x0 + 18, y0 - 4), (x0 + 19, y0 - 3), (x0 + 18, y0 - 2), (x0 + 17, y0 - 3)], A3)
    pegar(c, contornear(o))
    o = capa()
    d = ImageDraw.Draw(o)
    d.rounded_rectangle([x1 - 25, y0 - 8, x1 - 14, y0 + 3], radius=2, fill=C1)
    for y in range(y0 - 6, y0 + 3, 3):
        R(d, x1 - 24, y, x1 - 15, y, R3)
    R(d, x1 - 15, y0 - 6, x1 - 14, y0 + 2, C2)
    R(d, x1 - 23, y0 + 3, x1 - 16, y0 + 3, C3)
    pegar(c, contornear(o))
    return c


def capa_mesa():
    """La mesa del comedor con lo del cumple (la picada va aparte)."""
    x0, y0, x1, y1 = MESA
    c = capa()
    d = ImageDraw.Draw(c)
    ta = y0 - 8                                          # la tabla se ve un poco levantada
    tb = y1 - 13
    R(d, x0 + 1, ta + 1, x1 - 1, tb, M4)
    R(d, x0 + 1, ta + 1, x1 - 1, ta + 1, MADERA_L)
    R(d, x0 + 1, ta + 1, x0 + 1, tb, MADERA_L)
    for y in (ta + 14, ta + 27):
        R(d, x0 + 2, y, x1 - 1, y, h("#dba36c"))
    for vx, vy, largo in ((x0 + 8, ta + 6, 9), (x1 - 24, ta + 20, 12), (x0 + 12, ta + 33, 10), (x1 - 16, ta + 36, 7)):
        R(d, vx, vy, vx + largo, vy, h("#dba36c"))
    R(d, x0 + 1, tb + 1, x1 - 1, tb + 3, M3)             # el canto
    R(d, x0 + 1, tb + 3, x1 - 1, tb + 3, M2)
    R(d, x0 + 8, tb + 4, x1 - 8, tb + 6, M2)             # travesaño, más adentro
    for px in (x0 + 3, x1 - 7):                          # patas
        R(d, px, tb + 4, px + 4, y1 - 1, M3)
        R(d, px + 4, tb + 4, px + 4, y1 - 1, M2)
        R(d, px, tb + 4, px + 4, tb + 4, M2)
    c = contornear(c)

    def encima(f, borde=TINTA):
        o = capa()
        f(ImageDraw.Draw(o))
        pegar(c, contornear(o, borde))

    # camino de mesa crema con rayitas amarillas
    def camino(d):
        R(d, x0 + 30, ta + 5, x1 - 26, tb - 4, C1)
        R(d, x0 + 30, ta + 7, x1 - 26, ta + 7, A1)
        R(d, x0 + 30, tb - 6, x1 - 26, tb - 6, A1)
        R(d, x0 + 30, tb - 4, x1 - 26, tb - 4, C2)
        for y in range(ta + 10, tb - 8, 4):
            P(d, [(x0 + 31, y), (x1 - 27, y)], A1)
    encima(camino, M3)

    # la torta, con velitas
    tx = (x0 + x1) // 2
    def torta(d):
        d.ellipse([tx - 14, ta + 19, tx + 14, ta + 33], fill=C2)        # plato
        d.ellipse([tx - 12, ta + 20, tx + 12, ta + 31], fill=C1)
    encima(torta, C3)
    def torta2(d):
        d.ellipse([tx - 10, ta + 17, tx + 10, ta + 29], fill=A1)        # bizcochuelo
        R(d, tx - 10, ta + 13, tx + 10, ta + 23, A1)
        R(d, tx + 6, ta + 15, tx + 10, ta + 25, A0)
        R(d, tx - 10, ta + 19, tx + 10, ta + 19, R2)                    # relleno
        d.ellipse([tx - 10, ta + 7, tx + 10, ta + 18], fill=C1)         # cobertura
        for k, x in enumerate(range(tx - 10, tx + 11)):                 # chorreado
            if k % 4 < 2:
                R(d, x, ta + 13, x, ta + 15 + (k % 8 < 4), C1)
        d.ellipse([tx - 7, ta + 9, tx + 3, ta + 14], fill=h("#fffdf4"))
        for vx, vy in ((tx - 5, ta + 9), (tx, ta + 8), (tx + 5, ta + 9), (tx - 2, ta + 12), (tx + 3, ta + 12)):
            R(d, vx, vy - 3, vx, vy, R2)
    encima(torta2)
    d = ImageDraw.Draw(c)
    for vx, vy in ((tx - 5, ta + 9), (tx, ta + 8), (tx + 5, ta + 9), (tx - 2, ta + 12), (tx + 3, ta + 12)):
        d.point((vx, vy - 4), fill=NAR)                                  # llamitas
        d.point((vx, vy - 5), fill=A2)

    # la Coca y los vasos
    bx = x1 - 38
    def coca(d):
        R(d, bx, ta + 12, bx + 4, ta + 26, COLA)
        R(d, bx, ta + 12, bx, ta + 26, COLA_L)
        R(d, bx + 1, ta + 7, bx + 3, ta + 11, COLA)
        R(d, bx + 1, ta + 5, bx + 3, ta + 6, R1)
        R(d, bx, ta + 16, bx + 4, ta + 20, ROJO)
        R(d, bx + 1, ta + 18, bx + 3, ta + 18, C1)
    encima(coca)
    for vx, vy, col, osc in ((bx + 8, ta + 24, A1, A0), (bx - 7, ta + 27, R2, R1), (x0 + 36, ta + 30, C1, C3),
                             (x0 + 43, ta + 33, A1, A0), (bx + 3, ta + 31, C1, C3)):
        def vaso(d, vx=vx, vy=vy, col=col, osc=osc):
            R(d, vx, vy, vx + 3, vy + 4, col)
            R(d, vx + 3, vy + 1, vx + 3, vy + 4, osc)
            R(d, vx, vy, vx + 3, vy, COLA if col != C1 else C2)
        encima(vaso)

    # plato de sanguchitos de miga
    def plato(d):
        d.ellipse([x0 + 33, ta + 9, x0 + 51, ta + 20], fill=C2)
    encima(plato, C3)
    def sanguchitos(d):
        for sx, sy in ((x0 + 36, ta + 11), (x0 + 42, ta + 10), (x0 + 39, ta + 14), (x0 + 45, ta + 14)):
            R(d, sx, sy, sx + 4, sy + 1, C1)
            R(d, sx, sy + 2, sx + 4, sy + 2, R2)
            R(d, sx, sy + 3, sx + 4, sy + 3, h("#f3dcae"))
    encima(sanguchitos, M3)

    # bol de chizitos y platito de aceitunas, sobre la madera
    def bol(d):
        d.ellipse([x1 - 19, ta + 9, x1 - 5, ta + 19], fill=R2)
        d.ellipse([x1 - 17, ta + 9, x1 - 7, ta + 16], fill=NAR)
        P(d, [(x1 - 15, ta + 11), (x1 - 11, ta + 10), (x1 - 13, ta + 13), (x1 - 9, ta + 13)], A1)
        R(d, x1 - 9, ta + 16, x1 - 6, ta + 18, R1)
    encima(bol)
    def platito(d):
        d.ellipse([x1 - 21, ta + 27, x1 - 9, ta + 35], fill=C1)
        P(d, [(x1 - 17, ta + 30), (x1 - 14, ta + 29), (x1 - 13, ta + 32), (x1 - 16, ta + 32)], V1)
        P(d, [(x1 - 17, ta + 29), (x1 - 14, ta + 28)], V2)
    encima(platito, C3)
    # servilletas
    def servilletas(d):
        R(d, x0 + 8, ta + 27, x0 + 15, ta + 33, C1)
        R(d, x0 + 8, ta + 33, x0 + 15, ta + 34, A2)
        R(d, x0 + 10, ta + 29, x0 + 13, ta + 31, A2)
    encima(servilletas, M3)
    return c


def capa_planta():
    """La planta grande donde se esconde Oco. Maceta = obstáculo (254, 100, 16, 12)."""
    cx, base = (MACETA[0] + MACETA[2] + 1) // 2, MACETA[3]
    c = capa()
    d = ImageDraw.Draw(c)
    for dx, dy in ((-9, -44), (8, -50), (-2, -60), (12, -36), (-11, -30), (1, -36), (15, -24), (-14, -20)):
        d.line([(cx, base - 14), (cx + dx, base + dy)], fill=V1)
    # maceta de barro
    R(d, cx - 8, base - 15, cx + 8, base - 13, BARRO)
    R(d, cx - 8, base - 15, cx + 8, base - 15, M4)
    R(d, cx - 7, base - 12, cx + 7, base - 4, BARRO)
    R(d, cx - 6, base - 3, cx + 6, base, BARRO)
    R(d, cx + 4, base - 12, cx + 7, base - 4, BARRO2)
    R(d, cx + 3, base - 3, cx + 6, base, BARRO2)
    R(d, cx - 7, base - 12, cx + 7, base - 12, BARRO2)
    R(d, cx - 5, base - 9, cx - 4, base - 5, M4)
    R(d, cx - 6, base - 8, cx + 2, base - 7, A1)          # una cinta amarilla de adorno
    c = contornear(c)
    for dx, dy, rx, ry, lado in ((-1, -63, 6, 4, -1), (8, -54, 7, 4, 1), (-9, -48, 7, 4, -1),
                                 (15, -43, 7, 4, 1), (2, -45, 6, 4, 1), (-14, -34, 7, 4, -1),
                                 (10, -34, 7, 4, 1), (-4, -36, 6, 4, -1), (18, -27, 7, 4, 1),
                                 (3, -26, 7, 4, 1), (-16, -22, 6, 4, -1), (-6, -23, 6, 3, -1),
                                 (12, -19, 6, 3, 1)):
        hoja_planta(c, cx + dx, base + dy, rx, ry, lado)
    return c


# --- Sprites sueltos -----------------------------------------------------------------------
def _globo(d, x, y, base, osc, luz):
    """Globo de 9x11 (sin contorno) con el nudito abajo."""
    d.ellipse([x, y, x + 8, y + 10], fill=osc)
    d.ellipse([x, y, x + 7, y + 9], fill=base)
    P(d, [(x + 2, y + 2), (x + 3, y + 2), (x + 2, y + 3)], luz)
    R(d, x + 4, y + 11, x + 4, y + 11, osc)


COLORES_GLOBO = {"rojo": (ROJO, R1, R3), "azul": (AZ2, AZ1, AZ3), "amarillo": (A1, A0, A3)}


def sprite_globos(con_rojo=True):
    """El racimo de 24x50; va en (172, 58). Atados a un moñito pegado al zócalo."""
    s = capa(24, 50)
    d = ImageDraw.Draw(s)
    lugares = [("rojo", 1, 3), ("amarillo", 14, 1), ("azul", 7, 11)]     # (x, y) de cada globo
    if not con_rojo:
        lugares = lugares[1:]
    for _, x, y in lugares:
        d.line([(x + 4, y + 12), (12, 44)], fill=M1)
    for nombre, x, y in lugares:
        o = capa(24, 50)
        _globo(ImageDraw.Draw(o), x, y, *COLORES_GLOBO[nombre])
        pegar(s, contornear(o))
    o = capa(24, 50)                                      # la pesita que los sostiene
    do = ImageDraw.Draw(o)
    R(do, 10, 44, 14, 48, R2)
    R(do, 13, 45, 14, 48, R1)
    R(do, 11, 44, 13, 44, R3)
    P(do, [(10, 44), (14, 44)], VACIO)
    pegar(s, contornear(o))
    return s


def sprite_globo():
    """El globo rojo suelto, 11x20: el hilo termina abajo al centro."""
    s = capa(11, 20)
    d = ImageDraw.Draw(s)
    for k in range(6):
        d.point((5 + (1 if k in (1, 2) else 0) - (1 if k == 4 else 0), 14 + k), fill=M1)
    o = capa(11, 20)
    _globo(ImageDraw.Draw(o), 1, 1, *COLORES_GLOBO["rojo"])
    pegar(s, contornear(o))
    return s


def sprite_guitarra():
    """Guitarra criolla parada, 11x26 (el bloque es de 9x24 + el contorno)."""
    filas = [
        "...mmm...", "...mMm...", "...mMm...", "...mmm...",       # clavijero
        "....n....", "....n....", "....n....", "....n....", "....n....", "....n....", "....n....",
        "..llnll..", ".lcccccb.", ".lccoccb.", ".lcoOocb.", "..ccoccb.", "..cccbb..",   # caja de arriba y boca
        ".lccnccb.", "lcccncccb", "lcccccccb", "lccpppccb", "lcccccccb", ".ccccccb.", "..bbbbb..",
    ]
    tonos = {"m": M2, "M": M4, "n": M1, "l": MADERA_L, "c": M4, "b": M3, "o": M1, "O": OSC, "p": M1}
    s = capa(11, 26)
    d = ImageDraw.Draw(s)
    for y, fila in enumerate(filas):
        for x, ch in enumerate(fila):
            if ch != ".":
                d.point((x + 1, y + 1), fill=tonos[ch])
    P(d, [(3, 2), (7, 3)], A1)                           # clavijas
    return contornear(s)


def sprite_control():
    s = capa(10, 4)
    d = ImageDraw.Draw(s)
    R(d, 0, 0, 9, 3, TINTA)
    R(d, 1, 1, 8, 2, TV2)
    d.point((2, 1), fill=ROJO)
    P(d, [(4, 1), (6, 1), (4, 2), (6, 2)], C3)
    d.point((8, 1), fill=TV3)
    return s


def sprite_anteojos():
    """Los anteojos de sol de Rena: marco amarillo, lentes oscuras. 11x5."""
    filas = ["yyyy.yyyy", "yDdyyydDy", ".yy...yy."]
    tonos = {"y": h("#f2b544"), "D": h("#3a2622"), "d": h("#8f6048")}
    s = capa(11, 5)
    d = ImageDraw.Draw(s)
    for y, fila in enumerate(filas):
        for x, ch in enumerate(fila):
            if ch != ".":
                d.point((x + 1, y + 1), fill=tonos[ch])
    return contornear(s)


def sprite_sanguche():
    """El sánguche de miga de Joaco, 11x7."""
    s = capa(11, 7)
    d = ImageDraw.Draw(s)
    R(d, 1, 1, 9, 2, C1)
    R(d, 1, 1, 9, 1, h("#fffdf4"))
    R(d, 1, 3, 9, 3, R2)
    P(d, [(2, 3), (6, 3)], V2)
    R(d, 1, 4, 9, 5, h("#f3dcae"))
    d.point((9, 1), fill=VACIO)                           # el mordisco
    d.point((9, 2), fill=VACIO)
    return contornear(s, M2)


def sprite_picada():
    """La tabla de picada, 18x9: papas, quesitos y salame."""
    s = capa(18, 9)
    d = ImageDraw.Draw(s)
    R(d, 1, 3, 16, 7, M3)
    R(d, 1, 3, 16, 3, M4)
    R(d, 2, 7, 16, 7, M2)
    R(d, 2, 1, 8, 5, A2)                                  # la montaña de papas
    R(d, 3, 1, 7, 1, A3)
    P(d, [(2, 1), (8, 1)], VACIO)
    P(d, [(4, 3), (6, 2), (7, 4), (3, 5)], A0)
    R(d, 10, 4, 11, 5, A3)                                # quesitos
    R(d, 12, 2, 13, 3, A3)
    P(d, [(11, 5), (13, 3)], A1)
    R(d, 14, 4, 15, 5, R2)                                # salame
    d.point((14, 4), fill=R3)
    return contornear(s)


def sprite_papas():
    """Hoja de 3 papas fritas de 4x3 (sin contorno: son muy chiquitas)."""
    s = capa(12, 3)
    d = ImageDraw.Draw(s)
    formas = (["yyy.", "Yyyo", ".oo."], [".yy.", "Yyyy", "ooo."], ["yy..", "Yyyo", ".yoo"])
    tonos = {"y": A2, "Y": A3, "o": A0}
    for i, forma in enumerate(formas):
        for y, fila in enumerate(forma):
            for x, ch in enumerate(fila):
                if ch != ".":
                    d.point((i * 4 + x, y), fill=tonos[ch])
    return s


def sprite_celular():
    """El celular de Facu parado en una pila de libros, 24x25; va en (129, 231)."""
    s = capa(24, 25)
    o = capa(24, 25)
    d = ImageDraw.Draw(o)
    for y, x0, x1, col, lomo in ((20, 1, 21, R2, R1), (16, 3, 22, A1, A0), (13, 2, 19, V2, V1)):
        R(d, x0, y, x1, y + 3 if y != 13 else y + 2, col)
        R(d, x0, y, x1, y, C1)                            # las hojas
        R(d, x0, y + 1, x0 + 1, y + 3 if y != 13 else y + 2, lomo)
    pegar(s, contornear(o))
    o = capa(24, 25)
    d = ImageDraw.Draw(o)
    R(d, 8, 1, 15, 13, TV1)                               # el celu, con la pantalla hacia nosotros
    R(d, 9, 2, 14, 11, h("#fbe0a6"))
    R(d, 9, 8, 14, 11, SG4)                               # se ve el sillón en chiquito
    R(d, 9, 2, 14, 3, A3)
    P(d, [(10, 7), (12, 6), (13, 7)], R2)
    d.point((11, 12), fill=C1)
    pegar(s, contornear(o))
    return s


# --- Armado ----------------------------------------------------------------------------------
def armar_base():
    img = capa()
    pintar_pared(img)
    pintar_piso(img)
    dibujar_lampara(img)
    dibujar_banderines(img)
    dibujar_ventana(img)
    dibujar_cuadros(img)
    dibujar_cartel(img)
    dibujar_puerta_cocina(img)
    dibujar_alfombra(img)
    dibujar_confeti(img)
    # la luz de la ventana en el piso: cuatro paños inclinados
    x0, x1, ya, yb, corr = 134, 178, 108, 136, 30
    def punto(u, v):
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    for ua, ub in ((0.0, 0.47), (0.53, 1.0)):
        for va, vb in ((0.0, 0.46), (0.54, 1.0)):
            tenir(img, [punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)], SOL, 0.55)
    # la luz de la cocina que sale por la puerta
    tenir(img, [(439, 105), (464, 105), (470, 124), (430, 124)], SOL, 0.5)
    # sombras tibias en el piso (abajo y a la derecha de cada mueble)
    x0, y0, x1, y1 = MUEBLE_TELE
    sombra_rect(img, x0 + 2, y1 + 1, x1 + 2, y1 + 2)
    x0, y0, x1, y1 = SILLON
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 3)
    sombra_rect(img, x1 + 1, y0 - 12, x1 + 3, y1)
    x0, y0, x1, y1 = MESA
    sombra_rect(img, x0 + 4, y1 - 8, x1 + 4, y1 + 3, 0.26)
    sombra_rect(img, x1 + 1, y0 - 2, x1 + 4, y1 - 9)
    sombra_rect(img, MACETA[0] + 1, MACETA[3] + 1, MACETA[2] + 3, MACETA[3] + 2)
    sombra_rect(img, 21, 104, 34, 105)
    dibujar_regalos(img)
    dibujar_tele(img)
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    base = armar_base()
    muebles = {"planta": capa_planta(), "mesa": capa_mesa(), "sillon": capa_sillon()}
    fondo = base.copy()
    for img in muebles.values():
        pegar(fondo, img)
    fondo.save(SALIDA / "living_fondo.png")
    base.save(SALIDA / "capas" / "living_base.png")
    print("Capas sueltas (esquina de arriba a la izquierda de cada una):")
    esquinas = {}
    for nombre, img in muebles.items():
        rec, esquina = recortar(img)
        esquinas[nombre] = (rec, esquina)
        rec.save(SALIDA / "capas" / f"{nombre}.png")
        print(f"  {nombre}.png  {rec.size[0]}x{rec.size[1]}  en {esquina}")

    sprites = {
        "tele_prendida": sprite_tele_prendida(), "globos_3": sprite_globos(True),
        "globos_2": sprite_globos(False), "globo": sprite_globo(), "guitarra": sprite_guitarra(),
        "control": sprite_control(), "anteojos": sprite_anteojos(), "sanguche": sprite_sanguche(),
        "picada": sprite_picada(), "papas": sprite_papas(), "celular_foto": sprite_celular(),
    }
    for nombre, img in sprites.items():
        img.save(SALIDA / f"{nombre}.png")
        print(f"  {nombre}.png  {img.size[0]}x{img.size[1]}")

    # --- preview: el living armado y ordenado por Y, a 1x y a 3x
    def abajo_centro(img, pos):
        return (pos[0] - img.size[0] // 2, pos[1] - img.size[1])

    def cuadro(ruta, ancho=24):
        return Image.open(RAIZ / "personajes" / ruta).convert("RGBA").crop((0, 0, ancho, 48 if ancho == 24 and "duna" not in ruta else 24))

    rena = cuadro("rena/rena_quieta_abajo.png")
    oco = cuadro("oco/oco_quieto_derecha.png").transpose(Image.FLIP_LEFT_RIGHT)
    duna = cuadro("duna/duna_sentada_derecha.png")
    escena = base.copy()
    pegar(escena, sprites["globos_3"], (GLOBOS[0], GLOBOS[1]))
    cosas = [                                             # (y para ordenar, imagen, esquina)
        (MACETA[3], *esquinas["planta"]),
        (MESA[1], *esquinas["mesa"]),                     # la mesa y el sillón se ordenan por su borde de ATRÁS
        (SILLON[1], *esquinas["sillon"]),
        (GUITARRA[1], sprites["guitarra"], abajo_centro(sprites["guitarra"], (GUITARRA[0], GUITARRA[1] + 1))),
        (CONTROL[1], sprites["control"], abajo_centro(sprites["control"], CONTROL)),
        (PICADA[1], sprites["picada"], abajo_centro(sprites["picada"], (PICADA[0], PICADA[1] + 1))),
        (106, oco, abajo_centro(oco, (284, 106))),        # Oco escondido (propuesta: ver el reporte)
        (224, rena, abajo_centro(rena, (212, 224))),      # LUGAR_RENA
        (222, duna, abajo_centro(duna, (404, 222))),      # donde arranca Duna
    ]
    for _, img, esquina in sorted(cosas, key=lambda t: t[0]):
        pegar(escena, img, esquina)
    margen = 8
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, ALTO * 4 + margen * 3), h("#fff1c1"))
    prev.paste(escena, (margen, margen))
    # al lado del 1x: los sprites sueltos a 3x, y la escena de la foto
    x = ANCHO + margen * 3
    for nombre in ("tele_prendida", "globos_2", "globo", "guitarra", "celular_foto", "picada", "sanguche",
                   "anteojos", "control", "papas"):
        g = sprites[nombre]
        g = g.resize((g.size[0] * 3, g.size[1] * 3), Image.NEAREST)
        if x + g.size[0] > prev.size[0] - margen:
            break
        prev.alpha_composite(g, (x, margen))
        x += g.size[0] + 10
    prev.paste(escena.resize((ANCHO * 3, ALTO * 3), Image.NEAREST), (margen, ALTO + margen * 2))
    prev.save(SALIDA / "preview_facu.png")
    print("Listo:", SALIDA)
    return escena


if __name__ == "__main__":
    main()
