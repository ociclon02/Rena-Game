#!/usr/bin/env python3
"""El cumple de Facu (la primera zona) -- el living, 480x270.  Versión 2: casa BLANCA.

Regenera todo con:  python3 arte/fuentes/escenario_facu.py

Respeta las posiciones de scripts/zonas/facu/living.gd (la única sala con fondo:
conquista.gd es interfaz y se dibuja arriba del living). Los `bloque` tienen el
origen ABAJO AL CENTRO; las constantes de abajo ya están pasadas a rectángulos
(x0, y0, x1, y1) inclusivos. Es autónomo: trae copiadas las herramientas del cuarto.

Para que no se parezca al cuarto de Rena (madera y amarillo): paredes blancas con
molduras, piso de mosaico claro con olambrillas, muebles blancos, y el color lo
ponen la fiesta (globos, banderines, mantel a cuadros), las plantas y la luz de tarde.

Salidas (en arte/escenarios/facu/):
  living_fondo.png              todo lo fijo (con sillón, mesa, planta y tele apagada)
  capas/living_base.png         lo mismo SIN sillón, mesa ni planta
  capas/sillon.png, mesa.png, planta.png      esos muebles sueltos (para ordenar por Y)
  capas/living_frente.png       (opcional) lo de las esquinas de abajo, para dibujar arriba de todo
  tele_prendida.png             la pantalla prendida, hoja de 2 cuadros de 54x30
  globos_3.png, globos_2.png    el racimo atado (24x50), con y sin el rojo
  globo.png                     el globo rojo suelto (el que se lleva Duna)
  guitarra.png, control.png, anteojos.png, sanguche.png, picada.png
  papas.png                     hoja de 3 papas de 4x3
  celular_foto.png              el celular de Facu sobre la pila de libros (la foto)
  preview_facu.png              el living armado con Rena, Oco y Duna, a 1x y a 3x
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
ANCHO, ALTO = 480, 270


# --- Paleta de la guía y herramientas (las mismas del cuarto, copiadas acá para que
# --- este script no dependa de escenario_cuarto.py, que puede cambiar) -------------
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


TINTA = h("#4a2f2a")       # contorno de los escenarios
OSC = h("#2e1f1f")
M1, M2, M3, M4 = h("#6b3e2e"), h("#9c5b3a"), h("#c98552"), h("#e8b07a")
A0, A1, A2, A3 = h("#d49a2e"), h("#f2c14e"), h("#f7d97e"), h("#fff1c1")
C1, C2, C3 = h("#fff8e8"), h("#f3e6cf"), h("#d8bd9c")
R1, R2, R3 = h("#a8434a"), h("#e07a7a"), h("#f4b6b0")
V1, V2, V3 = h("#3f6b4a"), h("#6f9a5a"), h("#a8c483")
NAR = h("#e8913a")
BARRO, BARRO2 = h("#c9773e"), h("#a85a30")
SOL = h("#ffe78a")
VACIO = (0, 0, 0, 0)


def capa(w=ANCHO, alto=ALTO):
    return Image.new("RGBA", (w, alto), VACIO)


def R(d, x0, y0, x1, y1, c):
    """Rectángulo relleno, coordenadas inclusivas."""
    d.rectangle([x0, y0, x1, y1], fill=c)


def P(d, puntos, c):
    for x, y in puntos:
        d.point((x, y), fill=c)


def contornear(img, color=TINTA):
    """Agrega 1 px de contorno por fuera de la silueta (vecinos en cruz)."""
    w, alto = img.size
    src = img.load()
    out = img.copy()
    px = out.load()
    for y in range(alto):
        for x in range(w):
            if src[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < alto and src[nx, ny][3]:
                    px[x, y] = color
                    break
    return out


def mezclar(c, hacia, k):
    return tuple(round(c[i] + (hacia[i] - c[i]) * k) for i in range(3)) + (c[3],)


def tenir(img, poligono, hacia, k):
    """Tiñe (aclara u oscurece) con un tono plano los píxeles dentro del polígono."""
    mascara = Image.new("1", img.size, 0)
    ImageDraw.Draw(mascara).polygon(poligono, fill=1)
    m, px = mascara.load(), img.load()
    xs = [p[0] for p in poligono]
    ys = [p[1] for p in poligono]
    for y in range(max(0, min(ys)), min(img.size[1], max(ys) + 1)):
        for x in range(max(0, min(xs)), min(img.size[0], max(xs) + 1)):
            if m[x, y] and px[x, y][3]:
                px[x, y] = mezclar(px[x, y], hacia, k)


def pegar(dest, src, xy=(0, 0)):
    dest.alpha_composite(src, xy)


def recortar(img):
    """Recorta al contenido; devuelve (imagen, (x, y) de la esquina)."""
    caja = img.getbbox()
    return img.crop(caja), (caja[0], caja[1])


def hoja_planta(img, x, y, rx, ry, lado):
    """Una hoja grande con su nervadura; `lado` = -1 cae a la izquierda, 1 a la derecha."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=V2)
    d.polygon([(x + lado * rx, y), (x + lado * (rx + 3), y + 2), (x + lado * (rx - 2), y + ry - 1)], fill=V2)
    for yy in range(y - ry, y + ry + 3):
        for xx in range(x - rx - 3, x + rx + 4):
            if 0 <= xx < ANCHO and 0 <= yy < ALTO and c.getpixel((xx, yy))[3] and (xx - x) + (yy - y) * rx // ry > rx // 2:
                d.point((xx, yy), fill=V1)
    d.ellipse([x - rx + 1, y - ry + 1, x - 1, y - 1], fill=V3)
    d.line([(x - lado * (rx - 1), y - 1), (x + lado * (rx + 1), y + 1)], fill=V1)
    pegar(img, contornear(c, h("#2f4f3a")))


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

# --- Tonos propios de la casa de Facu: base blanca, acentos cálidos ---------------
B0, B1, B2, B3, B4 = h("#fffdf6"), h("#fff7e9"), h("#f8ecd8"), h("#eddcc2"), h("#dcc5a4")
CONT_B = h("#a98768")                          # contorno de las cosas blancas (más suave que TINTA)
MOS, MOS_B, MOS_L, JUNTA = h("#f7ecda"), h("#f1e3cc"), h("#fcf5e8"), h("#e0cdb0")
SG1, SG2, SG3, SG4, SG5 = h("#3f6b4a"), h("#55824f"), h("#6f9a5a"), h("#8db26c"), h("#a8c483")
VO = h("#2f4f3a")                              # contorno de las plantas
TV1, TV2, TV3 = h("#3a2622"), h("#5a3a30"), h("#8f6048")
PANT, PANT_B = h("#463a52"), h("#5a4c66")     # pantalla apagada (violeta tibio, no gris)
AZ1, AZ2, AZ3 = h("#4b4e7a"), h("#8a87b8"), h("#b9b6dc")
ROJO = h("#e05a5f")
DURAZNO = h("#f6b77a")
COLA, COLA_L = h("#5a2a22"), h("#7a3a2e")
MADERA_L = h("#f2c896")
SOMBRA_B = h("#b98a6a")                        # sombra tibia sobre lo blanco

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


def osc(c, k=0.28):
    """El mismo color, más oscuro y tibio (para la sombra propia y el contorno de color)."""
    return mezclar(c, TINTA, k)


def sombra(img, x0, y0, x1, y1, k=0.2):
    tenir(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], SOMBRA_B, k)


def follaje(img, circulos, tonos, sem=0, borde=VO, flores=(), n_flores=0):
    """Una mata de hojas: unión de círculos (cx, cy, r) en 3 tonos planos, con luz arriba a la izquierda."""
    azar = random.Random(sem)
    c = capa()
    px = c.load()
    for cx, cy, r in circulos:
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if not (0 <= x < ANCHO and 0 <= y < ALTO):
                    continue
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r + 1:
                    continue
                v = ((x - cx + 0.35 * r) ** 2 + (y - cy + 0.45 * r) ** 2) / (r * r + 1) + azar.uniform(-0.22, 0.22)
                t = tonos[2] if v < 0.3 else tonos[1] if v < 0.95 else tonos[0]
                if px[x, y][3] == 0 or v < 0.95:
                    px[x, y] = t
    c = contornear(c, borde)
    d = ImageDraw.Draw(c)
    puestas = 0
    while flores and puestas < n_flores:
        cx, cy, r = azar.choice(circulos)
        x, y = cx + azar.randint(-r + 1, r - 1), cy + azar.randint(-r + 1, r - 1)
        if 0 <= x < ANCHO - 1 and 0 <= y < ALTO and px_ok(c, x, y):
            col = azar.choice(flores)
            d.point((x, y), fill=col)
            if azar.random() < 0.5:
                d.point((x + 1, y), fill=mezclar(col, B0, 0.45))
        puestas += 1
    pegar(img, c)


def px_ok(c, x, y):
    return c.getpixel((x, y))[3] == 255 and c.getpixel((x, y)) != VO


def globito(img, cx, cy, r, col):
    """Un globo de adorno (fijo), con contorno de su mismo color."""
    o = capa()
    d = ImageDraw.Draw(o)
    d.ellipse([cx - r, cy - r - 1, cx + r, cy + r + 1], fill=osc(col, 0.2))
    d.ellipse([cx - r, cy - r - 1, cx + r - 1, cy + r], fill=col)
    luz = mezclar(col, B0, 0.6)
    P(d, [(cx - r // 2, cy - r // 2 - 1), (cx - r // 2 + 1, cy - r // 2 - 1), (cx - r // 2, cy - r // 2)], luz)
    d.point((cx, cy + r + 2), fill=osc(col, 0.3))
    pegar(img, contornear(o, osc(col, 0.5)))


def pompon(img, cx, cy, r, col):
    """Bola de papel nido de abeja colgada del techo."""
    d = ImageDraw.Draw(img)
    R(d, cx, 4, cx, cy - r, B4)
    o = capa()
    d = ImageDraw.Draw(o)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    claro, oscuro = mezclar(col, B0, 0.45), osc(col, 0.22)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                gajo = (dx + r) * 5 // (2 * r + 1)          # 5 gajos
                borde_gajo = ((dx + r) * 5) % (2 * r + 1) < 5 and gajo > 0
                if borde_gajo:
                    d.point((cx + dx, cy + dy), fill=oscuro)
                elif gajo in (1, 2) and dy < r // 3:
                    d.point((cx + dx, cy + dy), fill=claro if gajo == 1 else col)
    pegar(img, contornear(o, osc(col, 0.5)))


def serpentina(img, x, y0, largo, col):
    d = ImageDraw.Draw(img)
    for k in range(largo):
        dx = (0, 1, 2, 2, 1, 0, -1, -1)[k % 8]
        d.point((x + dx, y0 + k), fill=col if k % 8 < 4 else osc(col, 0.25))


# --- Pared y piso ----------------------------------------------------------------
def pintar_pared(img):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, PISO_Y - 1, B1)
    # cornisa de yeso
    R(d, 0, 0, ANCHO - 1, 2, B0)
    R(d, 0, 3, ANCHO - 1, 3, B3)
    R(d, 0, 4, ANCHO - 1, 4, B2)
    # molduras rectangulares (paños) en la parte alta
    for x in range(4, ANCHO, 68):
        x1 = min(x + 59, ANCHO - 1)
        R(d, x, 14, x1, 14, B3)
        R(d, x, 14, x, 62, B3)
        R(d, x, 62, x1, 62, B0)
        R(d, x1, 14, x1, 62, B0)
        R(d, x + 1, 15, x1 - 1, 15, B2)
        R(d, x + 1, 15, x + 1, 61, B2)
    # guarda a media altura y friso de paneles
    R(d, 0, 67, ANCHO - 1, 67, B3)
    R(d, 0, 68, ANCHO - 1, 69, B0)
    R(d, 0, 70, ANCHO - 1, 70, B3)
    R(d, 0, 71, ANCHO - 1, 95, B2)
    for x in range(4, ANCHO, 34):
        x1 = min(x + 27, ANCHO - 1)
        R(d, x, 74, x1, 92, B1)
        R(d, x, 74, x1, 74, B3)
        R(d, x, 74, x, 92, B3)
        R(d, x + 1, 92, x1, 92, B0)
        R(d, x1, 75, x1, 92, B0)
    # zócalo alto, blanco
    R(d, 0, 96, ANCHO - 1, 96, B4)
    R(d, 0, 97, ANCHO - 1, 97, B0)
    R(d, 0, 98, ANCHO - 1, 101, B1)
    R(d, 0, 102, ANCHO - 1, 102, B3)
    R(d, 0, 103, ANCHO - 1, 103, B4)


def pintar_piso(img):
    """Mosaico claro de 24x12 con olambrillas (rombitos) amarillas y rosas en los cruces."""
    d = ImageDraw.Draw(img)
    azar = random.Random(11)
    R(d, 0, PISO_Y, ANCHO - 1, ALTO - 1, MOS)
    for fila, y in enumerate(range(PISO_Y, ALTO, 12)):
        for col, x in enumerate(range(-12, ANCHO, 24)):
            t = azar.random()
            if t < 0.3:
                R(d, x, y, x + 23, y + 11, MOS_B)
            elif t < 0.55:
                R(d, x, y, x + 23, y + 11, MOS_L)
            for _ in range(2):                           # vetitas
                mx, my = x + azar.randrange(3, 20), y + azar.randrange(2, 10)
                R(d, mx, my, mx + azar.randrange(1, 4), my, MOS_L if azar.random() < 0.5 else MOS_B)
            R(d, x + 23, y, x + 23, y + 11, JUNTA)
        R(d, 0, y + 11, ANCHO - 1, y + 11, JUNTA)
    for fila, y in enumerate(range(PISO_Y + 11, ALTO - 6, 12)):
        for col, x in enumerate(range(11, ANCHO, 24)):
            c1, c2 = ((A2, A1), (R3, R2))[(fila + col) % 2]
            R(d, x - 2, y, x + 2, y, c1)
            R(d, x - 1, y - 1, x + 1, y + 1, c1)
            P(d, [(x, y - 2), (x, y + 2)], c1)
            d.point((x, y), fill=c2)
    R(d, 0, PISO_Y, ANCHO - 1, PISO_Y, JUNTA)
    # el borde de adelante: un murete blanco
    R(d, 0, ALTO - 6, ANCHO - 1, ALTO - 6, CONT_B)
    R(d, 0, ALTO - 5, ANCHO - 1, ALTO - 5, B0)
    R(d, 0, ALTO - 4, ANCHO - 1, ALTO - 2, B2)
    R(d, 0, ALTO - 1, ANCHO - 1, ALTO - 1, B3)


# --- Decoración de la fiesta -----------------------------------------------------
def dibujar_banderines(img):
    d = ImageDraw.Draw(img)
    c = capa()
    dc = ImageDraw.Draw(c)
    colores = [A1, R2, V3, DURAZNO, R3, A2]
    ganchos = list(range(-8, ANCHO + 96, 96))
    n = 0
    for a, b in zip(ganchos, ganchos[1:]):
        for x in range(a, b + 1):
            t = (x - a) / (b - a)
            y = 6 + round(24 * t * (1 - t))
            if 0 <= x < ANCHO:
                d.point((x, y), fill=M2)
            if (x - a) % 12 == 6:
                col = colores[n % len(colores)]
                n += 1
                for k in range(7):
                    medio = 3 - (k + 1) // 2
                    R(dc, x - medio, y + 1 + k, x + medio, y + 1 + k, col)
                R(dc, x + 1, y + 2, x + 2, y + 3, osc(col, 0.15))
                dc.point((x - 2, y + 1), fill=mezclar(col, B0, 0.5))
    pegar(img, contornear(c, CONT_B))


def dibujar_cartel(img):
    """El cartel de cumple en tarjetitas, con un arco de globos alrededor."""
    d = ImageDraw.Draw(img)
    # el arco de globos (de atrás para adelante)
    for cx, cy, r, col in ((318, 13, 4, B0), (331, 10, 5, A2), (344, 12, 4, R3), (357, 9, 5, A1),
                           (370, 11, 4, B0), (383, 9, 5, R2), (396, 12, 4, A2), (409, 10, 5, DURAZNO),
                           (324, 15, 3, R2), (350, 15, 3, B0), (376, 15, 3, A1), (402, 16, 3, R3),
                           (297, 23, 6, A1), (306, 14, 5, R3), (295, 36, 5, B0), (304, 31, 4, R2),
                           (299, 47, 4, A2), (305, 41, 3, DURAZNO), (292, 13, 4, A2),
                           (427, 25, 6, R3), (422, 14, 5, A1), (430, 37, 4, B0), (424, 34, 3, A2),
                           (428, 47, 4, A1), (431, 14, 3, R2)):
        globito(img, cx, cy, r, col)
    d.line([(309, 21), (312, 23), (418, 23), (421, 21)], fill=M2)
    c = capa()
    dc = ImageDraw.Draw(c)
    fondos = [A2, B0, R3]
    x = 311
    for i, ch in enumerate("FELIZ CUMPLE"):
        if ch != " ":
            R(dc, x, 24, x + 6, 32, fondos[i % 3])
            R(dc, x, 32, x + 6, 32, osc(fondos[i % 3], 0.15))
            letra(dc, ch, x + 1, 26, R1)
        x += 9
    pegar(img, contornear(c, M2))
    d.line([(340, 33), (340, 37)], fill=M2)
    d.line([(390, 33), (390, 37)], fill=M2)
    c = capa()
    dc = ImageDraw.Draw(c)
    x = 336
    for i, ch in enumerate("FACU"):
        R(dc, x, 38, x + 13, 52, A1)
        R(dc, x, 38, x + 13, 38, A3)
        R(dc, x, 38, x, 52, A2)
        R(dc, x, 52, x + 13, 52, A0)
        letra(dc, ch, x + 2, 40, M1, 2)
        P(dc, [(x + 12, 39), (x + 1, 51)], B0)
        x += 15
    pegar(img, contornear(c))
    R(d, 337, 54, 396, 54, B3)
    # serpentinas que cuelgan de las puntas
    serpentina(img, 312, 34, 20, R2)
    serpentina(img, 418, 34, 17, A1)
    serpentina(img, 328, 54, 11, A1)
    serpentina(img, 404, 54, 13, R3)


def dibujar_colgantes(img):
    pompon(img, 12, 24, 7, R3)
    pompon(img, 37, 17, 5, A1)
    pompon(img, 184, 31, 8, A2)
    pompon(img, 199, 19, 5, DURAZNO)
    pompon(img, 278, 22, 6, R2)
    for x, y0, largo, col in ((2, 5, 30, A1), (22, 5, 18, R3), (118, 6, 15, A1), (174, 5, 12, R2),
                              (252, 6, 16, A1), (476, 6, 34, R3), (472, 6, 22, A1)):
        serpentina(img, x, y0, largo, col)


def dibujar_ventana(img, x0=124, y0=28, x1=163, y1=79):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, B1)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, B0)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1 - 1, B0)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1 - 1, B3)
    gx0, gy0, gx1, gy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, B4)
    R(d, gx0, gy0, gx1, gy0 + 11, h("#f7c5a4"))
    R(d, gx0, gy0 + 12, gx1, gy0 + 23, h("#fbd9a0"))
    R(d, gx0, gy0 + 24, gx1, gy1, A3)
    for x in range(gx0, gx1 + 1):
        if (x // 3) % 2:
            d.point((x, gy0 + 12), fill=h("#f7c5a4"))
        if (x // 4) % 2:
            d.point((x, gy0 + 24), fill=h("#fbd9a0"))
    for nx, ny, largo in ((gx0 + 3, gy0 + 5, 10), (gx0 + 17, gy0 + 9, 12), (gx0 + 6, gy0 + 16, 8)):
        R(d, nx + 2, ny - 1, nx + largo - 3, ny - 1, B0)
        R(d, nx, ny, nx + largo, ny, B0)
        R(d, nx + 1, ny + 1, nx + largo - 1, ny + 1, R3)
    sx, sy = gx1 - 9, gy0 + 26
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=A2)
    d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=B0)
    # casitas y árboles a contraluz
    R(d, gx0, gy1 - 9, gx1, gy1, h("#eebf78"))
    R(d, gx0 + 2, gy1 - 15, gx0 + 11, gy1, h("#e9b06c"))
    d.polygon([(gx0 + 1, gy1 - 15), (gx0 + 6, gy1 - 19), (gx0 + 12, gy1 - 15)], fill=R2)
    R(d, gx0 + 4, gy1 - 13, gx0 + 5, gy1 - 11, A3)
    R(d, gx0 + 8, gy1 - 13, gx0 + 9, gy1 - 11, A3)
    for ax, r in ((gx0 + 17, 5), (gx0 + 26, 4), (gx0 + 22, 3)):
        d.ellipse([ax - r, gy1 - 9 - r, ax + r, gy1 - 9 + r], fill=V2)
        d.ellipse([ax - r, gy1 - 10 - r, ax + r - 2, gy1 - 11 + r - 2], fill=V3)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2 - 4
    R(d, mx, gy0, mx + 1, gy1, B1)
    R(d, mx + 1, gy0, mx + 1, gy1, B3)
    R(d, gx0, my, gx1, my + 1, B1)
    R(d, gx0, my + 1, gx1, my + 1, B3)
    for k in range(5):
        d.point((gx0 + 2 + k, gy0 + 7 - k), fill=B0)
        d.point((mx + 4 + k, gy0 + 7 - k), fill=B0)
    R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 1, B0)
    R(d, x0 - 2, y1 + 2, x1 + 2, y1 + 3, B1)
    R(d, x0 - 1, y1 + 4, x1 + 1, y1 + 4, B3)
    pegar(img, contornear(c, M2))
    d = ImageDraw.Draw(img)
    R(d, x0 + 1, y1 + 6, x1 + 3, y1 + 6, B3)
    # jardinera con malvones
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, x0 + 4, y1 - 4, x1 - 4, y1, BARRO)
    R(dc, x0 + 4, y1 - 4, x1 - 4, y1 - 4, M4)
    R(dc, x0 + 4, y1, x1 - 4, y1, BARRO2)
    pegar(img, contornear(c))
    follaje(img, [(x0 + 8, y1 - 8, 4), (x0 + 15, y1 - 9, 4), (x0 + 22, y1 - 8, 4), (x0 + 29, y1 - 9, 4),
                  (x0 + 33, y1 - 7, 3), (x0 + 5, y1 - 6, 3)], (V1, V2, V3), 3,
            flores=(ROJO, R2, A1, B0, R3), n_flores=26)
    d = ImageDraw.Draw(img)
    for fx, fy, col in ((x0 + 8, y1 - 11, ROJO), (x0 + 16, y1 - 12, R3), (x0 + 23, y1 - 11, A1), (x0 + 30, y1 - 12, ROJO)):
        R(d, fx, fy, fx + 2, fy + 1, col)
        d.point((fx + 1, fy - 1), fill=col)
        d.point((fx, fy), fill=mezclar(col, B0, 0.5))
    # barral dorado y cortinas blancas de voile, atadas con cinta amarilla
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, x0 - 9, y0 - 7, x1 + 9, y0 - 6, A0)
    R(dc, x0 - 9, y0 - 7, x1 + 9, y0 - 7, A1)
    R(dc, x0 - 11, y0 - 8, x0 - 10, y0 - 5, A1)
    R(dc, x1 + 10, y0 - 8, x1 + 11, y0 - 5, A1)
    pegar(img, contornear(c))
    for lado in (-1, 1):
        c = capa()
        dc = ImageDraw.Draw(c)
        borde = x0 - 7 if lado < 0 else x1 + 7
        ata = y0 + 32
        for y in range(y0 - 5, y1 + 11):
            if y < ata:
                ancho = 13 - (y - (y0 - 5)) * 7 // (ata - (y0 - 5))
            else:
                ancho = 6 + min(4, (y - ata) * 4 // 14)
            xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)
            R(dc, xa, y, xb, y, B0)
            for k, col in ((2, B2), (5, B3), (8, B2), (11, B2)):
                if k < ancho:
                    dc.point((xa + k if lado < 0 else xb - k, y), fill=col)
            dc.point((xb if lado < 0 else xa, y), fill=B3)
        xa, xb = (borde, borde + 6) if lado < 0 else (borde - 6, borde)
        R(dc, xa, ata - 1, xb, ata, A1)
        R(dc, xa, ata, xb, ata, A0)
        pegar(img, contornear(c, CONT_B))


def dibujar_estante(img):
    """Estante flotante arriba de la tele, con libros, plantas y chucherías."""
    d = ImageDraw.Draw(img)
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 54, 42, 106, 44, M4)
    R(dc, 54, 42, 106, 42, MADERA_L)
    R(dc, 54, 44, 106, 44, M3)
    R(dc, 58, 45, 59, 47, M3)
    R(dc, 101, 45, 102, 47, M3)
    pegar(img, contornear(c))
    R(d, 56, 46, 108, 46, B3)
    # libros parados y uno acostado
    c = capa()
    dc = ImageDraw.Draw(c)
    x = 68
    for ancho, alto, col in ((3, 11, R2), (2, 9, A1), (3, 12, V2), (2, 10, AZ2), (3, 9, DURAZNO), (2, 11, R3)):
        R(dc, x, 42 - alto, x + ancho - 1, 41, col)
        R(dc, x + ancho - 1, 42 - alto, x + ancho - 1, 41, osc(col, 0.2))
        dc.point((x, 44 - alto), fill=B0)
        x += ancho
    R(dc, 84, 39, 93, 41, A2)
    R(dc, 84, 41, 93, 41, A0)
    R(dc, 85, 37, 92, 38, R3)
    pegar(img, contornear(c))
    # portarretrato
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 85, 28, 92, 36, A1)
    R(dc, 86, 29, 91, 35, h("#fbd9a0"))
    R(dc, 86, 33, 91, 35, V3)
    P(dc, [(88, 31), (90, 32)], M2)
    pegar(img, contornear(c))
    # maceta con potus que cae
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 56, 36, 63, 41, B0)
    R(dc, 61, 37, 63, 41, B3)
    R(dc, 56, 38, 63, 38, A1)
    pegar(img, contornear(c, CONT_B))
    follaje(img, [(58, 33, 3), (62, 32, 3), (60, 30, 3)], (V1, V2, V3), 5)
    d = ImageDraw.Draw(img)
    for vx, largo in ((55, 12), (52, 8), (65, 6)):
        for k in range(largo):
            x = vx + (0, 0, -1, -1, 0, 1)[k % 6]
            d.point((x, 40 + k), fill=V1)
            if k % 3 == 1:
                R(d, x - 2 + (k % 2) * 3, 40 + k, x - 1 + (k % 2) * 3, 41 + k, V2)
                d.point((x - 2 + (k % 2) * 3, 40 + k), fill=V3)
    # cactus en maceta amarilla
    c = capa()
    dc = ImageDraw.Draw(c)
    R(dc, 97, 37, 103, 41, A1)
    R(dc, 102, 37, 103, 41, A0)
    R(dc, 97, 37, 103, 37, A2)
    R(dc, 99, 29, 101, 36, V2)
    R(dc, 99, 29, 99, 36, V3)
    R(dc, 96, 32, 97, 34, V2)
    R(dc, 103, 31, 104, 33, V2)
    dc.point((100, 28), fill=R2)
    pegar(img, contornear(c, VO))


def dibujar_cuadros(img):
    d = ImageDraw.Draw(img)
    cuadros = ((200, 24, 222, 42, "paisaje", A1, A0), (226, 22, 244, 46, "flor", B0, B3),
               (226, 51, 240, 65, "sol", M4, M3), (201, 72, 213, 85, "corazon", R3, R2))
    for x0, y0, x1, y1, tipo, marco, marco_s in cuadros:
        c = capa()
        dc = ImageDraw.Draw(c)
        R(dc, x0, y0, x1, y1, marco)
        R(dc, x0 + 1, y1, x1, y1, marco_s)
        R(dc, x1, y0 + 1, x1, y1, marco_s)
        R(dc, x0 + 2, y0 + 2, x1 - 2, y1 - 2, B0)
        ix0, iy0, ix1, iy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
        if tipo == "paisaje":
            R(dc, ix0, iy0, ix1, iy1, h("#fbd9a0"))
            R(dc, ix0, iy0, ix1, iy0 + 3, h("#f7c5a4"))
            R(dc, ix0, iy1 - 4, ix1, iy1, V3)
            dc.polygon([(ix0 + 2, iy1 - 4), (ix0 + 7, iy0 + 3), (ix0 + 12, iy1 - 4)], fill=AZ3)
            dc.polygon([(ix0 + 8, iy1 - 4), (ix0 + 13, iy0 + 5), (ix1, iy1 - 4)], fill=AZ2)
            R(dc, ix1 - 4, iy0 + 1, ix1 - 2, iy0 + 3, A1)
            P(dc, [(ix0 + 3, iy1 - 1), (ix0 + 9, iy1 - 2), (ix0 + 14, iy1 - 1)], V2)
        elif tipo == "flor":
            R(dc, ix0, iy0, ix1, iy1, B1)
            R(dc, ix0 + 6, iy0 + 8, ix0 + 6, iy1 - 1, V1)
            P(dc, [(ix0 + 5, iy0 + 12), (ix0 + 4, iy0 + 11), (ix0 + 7, iy0 + 14), (ix0 + 8, iy0 + 13), (ix0 + 3, iy0 + 11)], V2)
            R(dc, ix0 + 4, iy0 + 2, ix0 + 8, iy0 + 6, A1)
            P(dc, [(ix0 + 4, iy0 + 2), (ix0 + 8, iy0 + 2), (ix0 + 4, iy0 + 6), (ix0 + 8, iy0 + 6)], B1)
            P(dc, [(ix0 + 6, iy0 + 1), (ix0 + 6, iy0 + 7), (ix0 + 3, iy0 + 4), (ix0 + 9, iy0 + 4)], A1)
            R(dc, ix0 + 5, iy0 + 3, ix0 + 7, iy0 + 5, M3)
        elif tipo == "sol":
            R(dc, ix0, iy0, ix1, iy1, R3)
            R(dc, ix0 + 2, iy0 + 2, ix1 - 2, iy1 - 2, A2)
            R(dc, ix0 + 3, iy0 + 3, ix1 - 3, iy1 - 3, B0)
        else:
            R(dc, ix0, iy0, ix1, iy1, B1)
            P(dc, [(ix0 + 1, iy0 + 2), (ix0 + 2, iy0 + 2), (ix0 + 4, iy0 + 2), (ix0 + 5, iy0 + 2)], ROJO)
            R(dc, ix0 + 1, iy0 + 3, ix0 + 5, iy0 + 4, ROJO)
            R(dc, ix0 + 2, iy0 + 5, ix0 + 4, iy0 + 5, ROJO)
            dc.point((ix0 + 3, iy0 + 6), fill=ROJO)
        pegar(img, contornear(c, M2 if marco != B0 else CONT_B))
        R(d, x1 + 2, y0 + 2, x1 + 2, y1 + 1, B3)
        R(d, x0 + 1, y1 + 2, x1 + 2, y1 + 2, B3)
    # espejo redondo con marco dorado
    c = capa()
    dc = ImageDraw.Draw(c)
    cx, cy = 212, 57
    dc.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=A1)
    dc.ellipse([cx - 9, cy - 9, cx + 7, cy + 7], fill=A2)
    dc.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=h("#fde9c4"))
    dc.ellipse([cx - 7, cy - 7, cx + 4, cy + 4], fill=B0)
    for k in range(5):
        P(dc, [(cx - 4 + k, cy + 1 - k), (cx - 1 + k, cy + 3 - k)], h("#fde9c4"))
    pegar(img, contornear(c, M2))
    R(d, cx + 11, cy - 4, cx + 11, cy + 6, B3)
    # banderín de tela y reloj
    c = capa()
    dc = ImageDraw.Draw(c)
    cx, cy = 266, 27
    dc.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=A1)
    dc.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=B0)
    P(dc, [(cx, cy - 4), (cx, cy + 4), (cx - 4, cy), (cx + 4, cy)], M2)
    dc.line([(cx, cy), (cx, cy - 3)], fill=OSC)
    dc.line([(cx, cy), (cx + 2, cy + 1)], fill=OSC)
    dc.point((cx - 5, cy - 4), fill=A3)
    pegar(img, contornear(c))
    R(d, cx + 9, cy - 3, cx + 9, cy + 5, B3)


def dibujar_puerta_cocina(img):
    """La puerta a la cocina, abierta: se ve un pedacito de mesada y los azulejos."""
    x0, y0, x1, y1 = PUERTA
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 1, y0 + 1, x1 - 1, y1, B1)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, B0)
    R(d, x0 + 1, y0 + 1, x0 + 2, y1, B0)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1, B3)
    ax0, ay0, ax1 = x0 + 5, y0 + 5, x1 - 5
    R(d, ax0 - 1, ay0 - 1, ax1 + 1, y1, M2)
    R(d, ax0, ay0, ax1, y1, A3)
    R(d, ax0, ay0, ax1, ay0 + 1, A2)
    R(d, ax0, ay0 + 16, ax1, ay0 + 33, B0)                # azulejos
    for x in range(ax0 + 5, ax1, 6):
        R(d, x, ay0 + 16, x, ay0 + 33, B3)
    for y in (ay0 + 16, ay0 + 22, ay0 + 28):
        R(d, ax0, y, ax1, y, B3)
    for x, y in ((ax0 + 2, ay0 + 19), (ax0 + 14, ay0 + 25), (ax0 + 8, ay0 + 19), (ax0 + 20, ay0 + 19)):
        P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], A1)   # azulejos decorados
    R(d, ax0, ay0 + 9, ax0 + 14, ay0 + 10, M3)                       # estante con frascos
    R(d, ax0 + 2, ay0 + 5, ax0 + 4, ay0 + 8, R2)
    R(d, ax0 + 6, ay0 + 4, ax0 + 8, ay0 + 8, V2)
    R(d, ax0 + 10, ay0 + 6, ax0 + 12, ay0 + 8, A1)
    R(d, ax0, ay0 + 34, ax0 + 17, ay0 + 36, M4)                      # mesada
    R(d, ax0, ay0 + 37, ax0 + 17, ay0 + 37, M2)
    R(d, ax0, ay0 + 38, ax0 + 16, y1 - 6, B1)
    R(d, ax0 + 16, ay0 + 38, ax0 + 16, y1 - 6, B4)
    R(d, ax0 + 8, ay0 + 38, ax0 + 8, y1 - 6, B4)
    P(d, [(ax0 + 6, ay0 + 44), (ax0 + 10, ay0 + 44)], A0)
    R(d, ax0 + 2, ay0 + 29, ax0 + 8, ay0 + 33, R2)                   # olla
    R(d, ax0 + 1, ay0 + 29, ax0 + 9, ay0 + 29, R1)
    R(d, ax0 + 12, ay0 + 26, ax0 + 14, ay0 + 33, COLA)               # otra Coca esperando
    R(d, ax0 + 12, ay0 + 29, ax0 + 14, ay0 + 30, ROJO)
    d.point((ax0 + 13, ay0 + 25), fill=ROJO)
    for y in range(y1 - 5, y1 + 1, 3):                               # piso en damero
        for x in range(ax0, ax1 + 1, 3):
            col = B0 if ((x - ax0) // 3 + (y - y1) // 3) % 2 else A2
            R(d, x, y, min(x + 2, ax1), min(y + 2, y1), col)
    R(d, ax1 - 5, ay0, ax1, y1, B1)                                  # la hoja, de canto
    R(d, ax1 - 5, ay0, ax1 - 5, y1, B0)
    R(d, ax1, ay0, ax1, y1, B3)
    R(d, ax1 - 6, ay0, ax1 - 6, y1, CONT_B)
    R(d, ax1 - 4, ay0 + 30, ax1 - 3, ay0 + 31, A1)
    pegar(img, contornear(c, M2))


def dibujar_lampara(img, cx=26):
    """Lámpara de pie dorada en el rincón, prendida."""
    tenir(img, [(cx - 10, 24), (cx + 10, 24), (cx + 23, 38), (cx + 23, 70), (cx + 11, 84),
                (cx - 11, 84), (cx - 23, 70), (cx - 23, 38)], SOL, 0.3)
    tenir(img, [(cx - 7, 34), (cx + 7, 34), (cx + 15, 43), (cx + 15, 66), (cx + 8, 74),
                (cx - 8, 74), (cx - 15, 66), (cx - 15, 43)], SOL, 0.4)
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, cx, 61, cx, 100, A0)
    R(d, cx - 5, 101, cx + 5, 103, A0)
    R(d, cx - 4, 101, cx + 4, 101, A1)
    for i, y in enumerate(range(45, 61)):
        medio = 4 + i * 4 // 15
        R(d, cx - medio, y, cx + medio, y, A2)
        R(d, cx - medio, y, cx - medio + 1, y, A3)
        R(d, cx + medio - 2, y, cx + medio, y, A1)
    R(d, cx - 8, 60, cx + 8, 60, A0)
    R(d, cx - 3, 45, cx + 3, 45, A3)
    pegar(img, contornear(c))


def dibujar_regalos(img):
    """La pila de regalos en el rincón (fuera de la zona caminable)."""
    cajas = ((1, 92, 14, 107, R2, R1, A1), (9, 99, 19, 109, A2, A1, V2), (3, 84, 11, 91, AZ3, AZ2, B0),
             (13, 91, 19, 98, DURAZNO, BARRO, ROJO))
    for x0, y0, x1, y1, col, sombra_c, cinta in cajas:
        c = capa()
        d = ImageDraw.Draw(c)
        R(d, x0, y0, x1, y1, col)
        R(d, x0, y0, x1, y0 + 1, mezclar(col, B0, 0.45))
        R(d, x1 - 2, y0 + 2, x1, y1, sombra_c)
        mx = (x0 + x1) // 2
        R(d, mx, y0, mx + 1, y1, cinta)
        R(d, x0, (y0 + y1) // 2, x1, (y0 + y1) // 2, cinta)
        P(d, [(mx - 2, y0 - 1), (mx - 1, y0 - 2), (mx, y0 - 1), (mx + 1, y0 - 1), (mx + 2, y0 - 2), (mx + 3, y0 - 1)], cinta)
        pegar(img, contornear(c))


def dibujar_tele(img):
    x0, y0, x1, y1 = MUEBLE_TELE
    c = capa()
    d = ImageDraw.Draw(c)
    # mueble bajo laqueado blanco, con tapa de madera clara y patitas
    R(d, x0 + 1, y0, x1 - 1, y0 + 2, M4)
    R(d, x0 + 1, y0, x1 - 1, y0, MADERA_L)
    R(d, x0 + 2, y0 + 3, x1 - 2, y1 - 2, B1)
    R(d, x0 + 2, y0 + 3, x1 - 2, y0 + 3, B4)
    for px0, px1 in ((x0 + 4, x0 + 24), (x1 - 24, x1 - 4)):
        R(d, px0, y0 + 5, px1, y1 - 4, B0)
        R(d, px0, y0 + 5, px1, y0 + 5, B3)
        R(d, px0, y0 + 5, px0, y1 - 4, B3)
        R(d, px0 + 1, y1 - 4, px1, y1 - 4, B3)
    P(d, [(x0 + 22, y0 + 9), (x1 - 22, y0 + 9), (x0 + 22, y0 + 10), (x1 - 22, y0 + 10)], A0)
    R(d, x0 + 27, y0 + 5, x1 - 27, y1 - 4, B4)           # el hueco
    R(d, x0 + 29, y0 + 8, x1 - 31, y1 - 5, TV2)          # un equipo adentro
    P(d, [(x0 + 31, y0 + 10), (x0 + 33, y0 + 10)], A1)
    d.point((x1 - 33, y0 + 10), fill=R2)
    R(d, x1 - 30, y0 + 7, x1 - 28, y1 - 5, R2)           # unos libros
    R(d, x0 + 3, y1 - 1, x0 + 5, y1, M3)
    R(d, x1 - 5, y1 - 1, x1 - 3, y1, M3)
    pegar(img, contornear(c, M2))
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
    d.point((tx1 - 4, ty1 - 3), fill=R2)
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
        d.ellipse([ox + 19, 6, ox + 35, 22], fill=C1)
        for i, x in enumerate(range(ox + 1, ox + 53, 5)):
            alto = 6 + (i * 7 + cuadro * 3) % 4
            R(d, x, 29 - alto, x + 3, 29, R1)
            if (i + cuadro) % 2:
                R(d, x, 29 - alto - 3, x, 29 - alto, R1)
                R(d, x + 3, 29 - alto - 2, x + 3, 29 - alto, R1)
        for i, (nx, ny) in enumerate(((6, 8), (42, 5), (46, 14), (11, 15))):
            ny += (1 if (i + cuadro) % 2 else -1)
            R(d, ox + nx, ny, ox + nx, ny + 5, M1)
            R(d, ox + nx - 2, ny + 4, ox + nx, ny + 6, M1)
            R(d, ox + nx, ny, ox + nx + 2, ny + 1, M1)
    return hoja


# --- Alfombras y piso ------------------------------------------------------------------
def dibujar_alfombra(img, x0=30, y0=186, x1=250, y1=234):
    """Kilim frente al sillón (donde se arma la fila de la foto)."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x1, y1], radius=2, fill=A1)
    R(d, x0 + 2, y0 + 2, x1 - 2, y1 - 2, BARRO)
    R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, h("#fbf0dc"))
    # guardas en zigzag arriba y abajo
    for ya, sentido in ((y0 + 5, 1), (y1 - 9, -1)):
        R(d, x0 + 3, ya, x1 - 3, ya + 4, R3)
        for x in range(x0 + 3, x1 - 2):
            k = (x - x0) % 8
            dy = k if k < 4 else 7 - k
            d.point((x, ya + (dy if sentido > 0 else 4 - dy)), fill=R1)
            d.point((x, ya + ((dy + 2) % 5 if sentido > 0 else 4 - (dy + 2) % 5)), fill=B0)
        R(d, x0 + 3, ya - 1 if sentido > 0 else ya + 5, x1 - 3, ya - 1 if sentido > 0 else ya + 5, A1)
        R(d, x0 + 3, ya + 5 if sentido > 0 else ya - 1, x1 - 3, ya + 5 if sentido > 0 else ya - 1, BARRO)
    # rombos del centro
    cy = (y0 + y1) // 2
    juegos = ((R2, A2, R1), (A1, B0, BARRO), (V3, B0, V2))
    for k, xx in enumerate(range(x0 + 20, x1 - 12, 20)):
        c1, c2, c3 = juegos[k % 3]
        for r in range(7):
            R(d, xx - (6 - r), cy - r, xx + (6 - r), cy - r, c1)
            R(d, xx - (6 - r), cy + r, xx + (6 - r), cy + r, c1)
        for r in range(4):
            R(d, xx - (3 - r), cy - r, xx + (3 - r), cy - r, c2)
            R(d, xx - (3 - r), cy + r, xx + (3 - r), cy + r, c2)
        d.point((xx, cy), fill=c3)
        P(d, [(xx - 6, cy), (xx + 6, cy), (xx, cy - 6), (xx, cy + 6)], c3)
        for yy in (cy - 5, cy + 5):                      # crucecitas entre rombos
            P(d, [(xx + 10, yy), (xx + 9, yy), (xx + 11, yy), (xx + 10, yy - 1), (xx + 10, yy + 1)], DURAZNO)
        d.point((xx + 10, cy), fill=R2)
    R(d, x0 + 1, y1, x1 - 1, y1, osc(A1, 0.2))
    c = contornear(c, M2)
    d = ImageDraw.Draw(c)
    for y in range(y0 + 2, y1, 2):                       # flecos
        R(d, x0 - 3, y, x0 - 2, y, B3)
        R(d, x1 + 2, y, x1 + 3, y, B3)
        d.point((x0 - 4, y), fill=B4)
        d.point((x1 + 4, y), fill=B4)
    pegar(img, c)


def dibujar_alfombra_mesa(img, x0=288, y0=118, x1=442, y1=186):
    """Alfombra a rayas pastel debajo de la mesa."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x1, y1], radius=3, fill=B0)
    franjas = (R3, B0, A2, B0, h("#cfe0b0"), B0, DURAZNO, B0)
    for i, y in enumerate(range(y0 + 2, y1 - 1, 4)):
        col = franjas[i % len(franjas)]
        R(d, x0 + 1, y, x1 - 1, y + 3, col)
        if col != B0:
            R(d, x0 + 1, y + 3, x1 - 1, y + 3, osc(col, 0.1))
            for x in range(x0 + 3, x1 - 2, 6):
                d.point((x + (i % 2) * 3, y + 1), fill=B0)
    P(d, [(x0, y0), (x1, y0), (x0, y1), (x1, y1)], VACIO)
    c = contornear(c, CONT_B)
    d = ImageDraw.Draw(c)
    for x in range(x0 + 2, x1 - 1, 2):                   # flecos arriba y abajo
        d.point((x, y0 - 2), fill=B4)
        d.point((x, y1 + 2), fill=B4)
    pegar(img, c)


def dibujar_felpudo(img):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, 464, 198, 479, 226, M4)
    R(d, 466, 200, 479, 224, MADERA_L)
    for y in range(202, 224, 4):
        R(d, 468, y, 479, y + 1, R2 if (y // 4) % 2 else A1)
    pegar(img, contornear(c, M2))


def dibujar_confeti(img):
    """Papelitos en el piso (planos: se pueden pisar)."""
    d = ImageDraw.Draw(img)
    azar = random.Random(4)
    colores = [A1, R2, ROJO, V2, DURAZNO, AZ2, A0, R3]
    for _ in range(170):
        x, y = azar.randrange(22, 458), azar.randrange(108, 260)
        col = azar.choice(colores)
        d.point((x, y), fill=col)
        if azar.random() < 0.45:
            d.point((x + 1, y + (1 if azar.random() < 0.3 else 0)), fill=col)
    for sx, sy, col in ((276, 216, R2), (392, 240, A1), (214, 140, V2), (60, 248, A1), (150, 120, R2),
                        (446, 150, ROJO), (300, 250, DURAZNO)):
        for k in range(13):
            d.point((sx + k, sy + (1 if (k // 2) % 2 else 0) + k // 5), fill=col)
            if k % 4 == 0:
                d.point((sx + k, sy + (1 if (k // 2) % 2 else 0) + k // 5 + 1), fill=osc(col, 0.2))


def dibujar_frente(img):
    """Lo de las esquinas de abajo (también sale suelto en capas/living_frente.png)."""
    # esquina izquierda: una planta grande en canasto blanco
    c = capa()
    d = ImageDraw.Draw(c)
    for dx, dy in ((-8, -30), (8, -34), (0, -42), (14, -22), (-10, -16), (4, -26), (18, -12)):
        d.line([(13, 252), (13 + dx, 252 + dy)], fill=V1)
    R(d, 4, 250, 22, 252, B0)
    R(d, 5, 253, 21, 266, B1)
    R(d, 17, 253, 21, 266, B3)
    for y in range(255, 266, 3):
        for x in range(6 + (y % 2) * 2, 20, 4):
            R(d, x, y, x + 1, y, B4)
    R(d, 5, 258, 21, 259, A1)
    pegar(img, contornear(c, M2))
    for dx, dy, rx, ry, lado in ((0, -44, 7, 4, -1), (9, -36, 8, 5, 1), (-9, -32, 7, 4, -1), (5, -27, 7, 4, 1),
                                 (16, -24, 8, 4, 1), (-11, -18, 7, 4, -1), (20, -13, 7, 4, 1), (2, -14, 7, 4, -1),
                                 (10, -8, 6, 3, 1)):
        hoja_planta(img, 13 + dx, 252 + dy, rx, ry, lado)
    # esquina derecha: globos sueltos en el piso y una bolsa de regalo
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, 444, 256, 453, 267, R3)
    R(d, 451, 257, 453, 267, R2)
    R(d, 444, 260, 453, 261, B0)
    P(d, [(446, 255), (447, 254), (450, 254), (451, 255)], M2)
    R(d, 447, 252, 449, 255, A1)                         # papel de seda que asoma
    pegar(img, contornear(c))
    globito(img, 474, 249, 5, R3)
    globito(img, 464, 257, 6, A1)
    globito(img, 475, 261, 5, B0)
    # un bonete caído y serpentinas en el borde
    c = capa()
    d = ImageDraw.Draw(c)
    for k in range(8):
        R(d, 262 + k, 262 - k // 2, 262 + k, 264 + k // 3, A1 if (k // 2) % 2 else R2)
    d.point((261, 263), fill=B0)
    pegar(img, contornear(c))


# --- Muebles en capas ------------------------------------------------------------------
def capa_sillon():
    """Sillón de tres cuerpos, de frente. Los pies de los sentados van en y = 168."""
    x0, y0, x1, y1 = SILLON
    c = capa()
    d = ImageDraw.Draw(c)
    yr = y0 - 17
    d.rounded_rectangle([x0 + 3, yr, x1 - 3, y0 + 6], radius=3, fill=SG3)
    R(d, x0 + 5, yr, x1 - 5, yr + 1, SG5)
    R(d, x0 + 4, yr + 2, x1 - 4, yr + 3, SG4)
    R(d, x0 + 4, yr + 4, x1 - 4, yr + 4, SG2)
    for ax0, ax1 in ((x0, x0 + 11), (x1 - 11, x1)):
        d.rounded_rectangle([ax0, y0 - 9, ax1, y1 - 2], radius=3, fill=SG4)
        R(d, ax0 + 2, y0 - 8, ax1 - 3, y0 - 8, SG5)
        R(d, ax0 + 1, y0 - 6, ax0 + 2, y1 - 12, SG5)
        R(d, ax1 - 1, y0 - 6, ax1, y1 - 11, SG3)
        d.rounded_rectangle([ax0, y1 - 10, ax1, y1 - 2], radius=2, fill=SG3)
        R(d, ax0 + 1, y1 - 10, ax1 - 1, y1 - 10, SG2)
        R(d, ax0 + 2, y1 - 3, ax1 - 2, y1 - 2, SG2)
    R(d, x0 + 12, y0 + 3, x1 - 12, y1 - 10, SG4)
    R(d, x0 + 12, y1 - 9, x1 - 12, y1 - 3, SG2)
    R(d, x0 + 12, y1 - 9, x1 - 12, y1 - 9, SG3)
    R(d, x0 + 12, y1 - 3, x1 - 12, y1 - 3, SG1)
    for cx in ASIENTOS:
        R(d, cx - 11, y0 + 3, cx + 11, y0 + 3, SG5)
        R(d, cx - 11, y0 + 4, cx - 11, y1 - 11, SG5)
        R(d, cx + 11, y0 + 4, cx + 11, y1 - 10, SG3)
        R(d, cx - 10, y1 - 10, cx + 11, y1 - 10, SG3)
        if cx != ASIENTOS[-1]:
            R(d, cx + 12, y0 + 3, cx + 12, y1 - 4, SG1)
            R(d, cx + 12, yr + 5, cx + 12, y0 + 2, SG2)
        P(d, [(cx - 4, yr + 10), (cx + 4, yr + 10)], SG2)
        P(d, [(cx - 4, yr + 9), (cx + 4, yr + 9)], SG4)
        for vx, vy in ((cx - 6, y0 + 8), (cx + 3, y0 + 12), (cx - 2, y0 + 6)):   # trama de la tela
            R(d, vx, vy, vx + 2, vy, SG5)
    R(d, x0 + 12, y0 + 2, x1 - 12, y0 + 2, SG1)
    R(d, x0 + 11, y0 - 3, x0 + 11, y1 - 11, SG1)
    R(d, x1 - 11, y0 - 3, x1 - 11, y1 - 11, SG1)
    for px in (x0 + 3, x1 - 5):
        R(d, px, y1 - 1, px + 2, y1, M3)
    c = contornear(c)
    # manta tejida mostaza sobre el apoyabrazos izquierdo
    o = capa()
    d = ImageDraw.Draw(o)
    R(d, x0, y0 - 6, x0 + 11, y1 - 7, A1)
    for y in range(y0 - 6, y1 - 7, 3):
        R(d, x0, y, x0 + 11, y, A2)
        for x in range(x0 + 1 + (y % 2), x0 + 11, 3):
            d.point((x, y + 1), fill=A0)
    R(d, x0 + 10, y0 - 5, x0 + 11, y1 - 7, A0)
    for x in range(x0, x0 + 12, 2):
        R(d, x, y1 - 6, x, y1 - 5, A2)                   # flecos
    pegar(c, contornear(o))
    # almohadones apoyados en el respaldo
    o = capa()
    d = ImageDraw.Draw(o)
    d.rounded_rectangle([x0 + 14, y0 - 10, x0 + 25, y0 + 3], radius=2, fill=R3)
    R(d, x0 + 15, y0 - 9, x0 + 23, y0 - 9, B0)
    R(d, x0 + 24, y0 - 7, x0 + 25, y0 + 2, R2)
    R(d, x0 + 16, y0 + 3, x0 + 24, y0 + 3, R2)
    for px, py in ((x0 + 17, y0 - 6), (x0 + 21, y0 - 4), (x0 + 18, y0 - 1), (x0 + 22, y0)):
        d.point((px, py), fill=ROJO)
    pegar(c, contornear(o))
    o = capa()
    d = ImageDraw.Draw(o)
    d.rounded_rectangle([x1 - 25, y0 - 9, x1 - 14, y0 + 3], radius=2, fill=B0)
    for fx, fy, col in ((x1 - 22, y0 - 6, A1), (x1 - 17, y0 - 4, R2), (x1 - 21, y0 - 1, R2), (x1 - 17, y0 + 1, A1)):
        P(d, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], col)
        d.point((fx, fy), fill=B0)
    R(d, x1 - 15, y0 - 7, x1 - 14, y0 + 2, B3)
    R(d, x1 - 23, y0 + 3, x1 - 16, y0 + 3, B4)
    pegar(c, contornear(o))
    o = capa()
    d = ImageDraw.Draw(o)
    d.rounded_rectangle([x1 - 35, y0 - 7, x1 - 26, y0 + 3], radius=2, fill=A1)
    R(d, x1 - 34, y0 - 6, x1 - 28, y0 - 6, A3)
    R(d, x1 - 27, y0 - 5, x1 - 26, y0 + 2, A0)
    R(d, x1 - 33, y0 - 2, x1 - 28, y0 - 2, B0)
    pegar(c, contornear(o))
    return c


def capa_mesa():
    """La mesa del comedor con mantel a cuadros y lo del cumple (la picada va aparte)."""
    x0, y0, x1, y1 = MESA
    c = capa()
    d = ImageDraw.Draw(c)
    ta = y0 - 8
    tb = y1 - 13
    # patas blancas
    for px in (x0 + 4, x1 - 8):
        R(d, px, tb + 6, px + 4, y1 - 1, B1)
        R(d, px + 3, tb + 6, px + 4, y1 - 1, B4)
    # mantel vichy amarillo: la tapa y la caída de adelante con ondas
    for y in range(ta + 1, tb + 9):
        for x in range(x0 + 1, x1):
            if y > tb + 5 and ((x - x0) // 3) % 2 == 0 and y > tb + 6 + ((x - x0) % 6 == 1):
                continue                                 # ondas del ruedo
            a, b = ((x - x0) // 4) % 2, ((y - ta) // 4) % 2
            col = (B0, A2, A2, A1)[a + 2 * b] if a + 2 * b != 2 else A2
            if y > tb:                                   # la caída queda en sombra
                col = (B3, A1, A1, A0)[a + 2 * b]
            d.point((x, y), fill=col)
    R(d, x0 + 1, tb + 1, x1 - 1, tb + 1, h("#e6c77c"))   # el doblez
    c = contornear(c, M2)

    def encima(f, borde=TINTA):
        o = capa()
        f(ImageDraw.Draw(o))
        pegar(c, contornear(o, borde))

    tx = (x0 + x1) // 2
    # la torta en su pie, con dulce de leche que chorrea, frutillas y velitas
    def pie(d):
        d.ellipse([tx - 14, ta + 22, tx + 14, ta + 34], fill=B0)
        d.ellipse([tx - 14, ta + 24, tx + 14, ta + 34], fill=B3)
        d.ellipse([tx - 13, ta + 22, tx + 13, ta + 32], fill=B0)
    encima(pie, CONT_B)
    velas = ((tx - 6, ta + 10), (tx, ta + 9), (tx + 6, ta + 10), (tx - 3, ta + 13), (tx + 3, ta + 13))
    def torta(d):
        d.ellipse([tx - 10, ta + 19, tx + 10, ta + 30], fill=B1)
        R(d, tx - 10, ta + 14, tx + 10, ta + 24, B0)
        R(d, tx + 6, ta + 16, tx + 10, ta + 26, B3)
        R(d, tx - 10, ta + 21, tx + 10, ta + 21, R2)
        R(d, tx - 10, ta + 25, tx + 10, ta + 25, M4)
        d.ellipse([tx - 10, ta + 8, tx + 10, ta + 19], fill=M4)          # dulce de leche arriba
        for k, x in enumerate(range(tx - 10, tx + 11)):
            if k % 5 < 3:
                R(d, x, ta + 14, x, ta + 16 + (k % 10 < 5) + (k % 5 == 1), M4)
        d.ellipse([tx - 7, ta + 10, tx + 5, ta + 15], fill=MADERA_L)
        for fx, fy in ((tx - 8, ta + 14), (tx + 8, ta + 14), (tx - 5, ta + 17), (tx + 5, ta + 17), (tx, ta + 18)):
            R(d, fx - 1, fy - 1, fx, fy, ROJO)                             # frutillas
            d.point((fx - 1, fy - 1), fill=R3)
        for i, (vx, vy) in enumerate(velas):
            R(d, vx, vy - 4, vx, vy, (A1, R2, B0)[i % 3])
    encima(torta)
    d = ImageDraw.Draw(c)
    for vx, vy in velas:
        d.point((vx, vy - 5), fill=NAR)
        d.point((vx, vy - 6), fill=A3)

    # florero con margaritas y flores amarillas
    fx0 = x1 - 34
    def florero(d):
        R(d, fx0, ta + 18, fx0 + 6, ta + 27, AZ3)
        R(d, fx0 + 5, ta + 18, fx0 + 6, ta + 27, AZ2)
        R(d, fx0 + 1, ta + 16, fx0 + 5, ta + 17, AZ3)
        R(d, fx0 + 1, ta + 20, fx0 + 1, ta + 25, B0)
        for sx, sy in ((fx0 + 1, ta + 8), (fx0 + 3, ta + 6), (fx0 + 5, ta + 9), (fx0 - 1, ta + 12), (fx0 + 7, ta + 12)):
            d.line([(fx0 + 3, ta + 16), (sx, sy)], fill=V1)
    encima(florero, osc(AZ2, 0.5))
    follaje(c, [(fx0 + 1, ta + 12, 3), (fx0 + 5, ta + 12, 3), (fx0 + 3, ta + 9, 3)], (V1, V2, V3), 9)
    d = ImageDraw.Draw(c)
    for sx, sy, col, cen in ((fx0, ta + 8, B0, A1), (fx0 + 4, ta + 5, A1, M3), (fx0 + 7, ta + 9, B0, A1),
                             (fx0 - 2, ta + 12, A1, M3), (fx0 + 9, ta + 13, R2, A2), (fx0 + 3, ta + 11, R3, ROJO)):
        P(d, [(sx, sy - 1), (sx - 1, sy), (sx + 1, sy), (sx, sy + 1)], col)
        d.point((sx, sy), fill=cen)

    # la Coca y los vasos de colores
    bx = x1 - 47
    def coca(d):
        R(d, bx, ta + 13, bx + 4, ta + 27, COLA)
        R(d, bx, ta + 13, bx, ta + 27, COLA_L)
        R(d, bx + 1, ta + 8, bx + 3, ta + 12, COLA)
        R(d, bx + 1, ta + 6, bx + 3, ta + 7, ROJO)
        R(d, bx, ta + 17, bx + 4, ta + 21, ROJO)
        R(d, bx + 1, ta + 19, bx + 3, ta + 19, B0)
    encima(coca)
    for vx, vy, col in ((bx + 7, ta + 30, A1), (bx - 6, ta + 28, R2), (x0 + 34, ta + 31, V3),
                        (x0 + 41, ta + 34, R3), (bx + 1, ta + 33, AZ3), (x1 - 12, ta + 33, A1)):
        def vaso(d, vx=vx, vy=vy, col=col):
            R(d, vx, vy, vx + 3, vy + 4, col)
            R(d, vx + 3, vy + 1, vx + 3, vy + 4, osc(col, 0.2))
            R(d, vx, vy, vx + 3, vy, COLA)
            d.point((vx, vy + 2), fill=mezclar(col, B0, 0.5))
        encima(vaso, osc(col, 0.55))

    # plato de sanguchitos de miga
    def plato(d):
        d.ellipse([x0 + 31, ta + 9, x0 + 51, ta + 21], fill=B3)
        d.ellipse([x0 + 31, ta + 9, x0 + 51, ta + 20], fill=B0)
    encima(plato, CONT_B)
    def sanguchitos(d):
        for sx, sy in ((x0 + 34, ta + 12), (x0 + 41, ta + 10), (x0 + 37, ta + 15), (x0 + 44, ta + 14)):
            R(d, sx, sy, sx + 4, sy + 1, B0)
            R(d, sx, sy + 2, sx + 4, sy + 2, R2)
            d.point((sx + 2, sy + 2), fill=V2)
            R(d, sx, sy + 3, sx + 4, sy + 3, h("#f3dcae"))
    encima(sanguchitos, M3)

    # bol de chizitos, platito de aceitunas, servilletas y bonetes
    def bol(d):
        d.ellipse([x1 - 19, ta + 20, x1 - 5, ta + 30], fill=R2)
        d.ellipse([x1 - 17, ta + 20, x1 - 7, ta + 27], fill=NAR)
        P(d, [(x1 - 15, ta + 22), (x1 - 11, ta + 21), (x1 - 13, ta + 24), (x1 - 9, ta + 24)], A1)
        R(d, x1 - 9, ta + 27, x1 - 6, ta + 29, R1)
    encima(bol)
    def platito(d):
        d.ellipse([x1 - 19, ta + 5, x1 - 7, ta + 13], fill=B0)
        P(d, [(x1 - 15, ta + 8), (x1 - 12, ta + 7), (x1 - 11, ta + 10), (x1 - 14, ta + 10)], V1)
        P(d, [(x1 - 15, ta + 7), (x1 - 12, ta + 6)], V2)
    encima(platito, CONT_B)
    def servilletas(d):
        R(d, x0 + 6, ta + 26, x0 + 13, ta + 32, B0)
        R(d, x0 + 6, ta + 32, x0 + 13, ta + 33, R3)
        R(d, x0 + 8, ta + 28, x0 + 11, ta + 30, R3)
    encima(servilletas, CONT_B)
    for hx, hy, c1, c2 in ((x0 + 22, ta + 36, R2, B0), (x0 + 57, ta + 11, A1, R2), (x1 - 27, ta + 37, V3, A1)):
        def bonete(d, hx=hx, hy=hy, c1=c1, c2=c2):
            for k in range(9):
                medio = k * 3 // 8
                R(d, hx - medio, hy - 8 + k, hx + medio, hy - 8 + k, c1 if (k // 2) % 2 == 0 else c2)
            d.point((hx, hy - 9), fill=A3)
        encima(bonete)
    return c


def capa_planta():
    """La planta grande donde se esconde Oco. Maceta = obstáculo (254, 100, 16, 12)."""
    cx, base = (MACETA[0] + MACETA[2] + 1) // 2, MACETA[3]
    c = capa()
    d = ImageDraw.Draw(c)
    for dx, dy in ((-9, -44), (8, -50), (-2, -60), (12, -36), (-11, -30), (1, -36), (15, -24), (-14, -20)):
        d.line([(cx, base - 14), (cx + dx, base + dy)], fill=V1)
    # maceta de cerámica blanca con una guarda amarilla
    R(d, cx - 8, base - 15, cx + 8, base - 13, B0)
    R(d, cx - 7, base - 12, cx + 7, base - 4, B1)
    R(d, cx - 6, base - 3, cx + 6, base, B1)
    R(d, cx + 4, base - 12, cx + 7, base - 4, B3)
    R(d, cx + 3, base - 3, cx + 6, base, B3)
    R(d, cx - 7, base - 12, cx + 7, base - 12, B4)
    R(d, cx - 7, base - 9, cx + 7, base - 7, A1)
    for x in range(cx - 6, cx + 7, 4):
        P(d, [(x, base - 8), (x + 1, base - 8)], A3)
    R(d, cx + 5, base - 9, cx + 7, base - 7, A0)
    c = contornear(c, M2)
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
    dibujar_colgantes(img)
    dibujar_ventana(img)
    dibujar_estante(img)
    dibujar_cuadros(img)
    dibujar_cartel(img)
    dibujar_puerta_cocina(img)
    dibujar_alfombra_mesa(img)
    dibujar_alfombra(img)
    dibujar_felpudo(img)
    dibujar_confeti(img)
    # la luz dorada de la ventana en el piso: cuatro paños inclinados
    x0, x1, ya, yb, corr = 132, 184, 108, 146, 40
    def punto(u, v):
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    for ua, ub in ((0.0, 0.47), (0.53, 1.0)):
        for va, vb in ((0.0, 0.46), (0.54, 1.0)):
            tenir(img, [punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)], SOL, 0.6)
    # la luz de la cocina que sale por la puerta
    tenir(img, [(439, 105), (464, 105), (472, 128), (428, 128)], SOL, 0.5)
    # sombras tibias en el piso (abajo y a la derecha de cada mueble)
    x0, y0, x1, y1 = MUEBLE_TELE
    sombra(img, x0 + 2, y1 + 1, x1 + 2, y1 + 2)
    x0, y0, x1, y1 = SILLON
    sombra(img, x0 + 3, y1 + 1, x1 + 3, y1 + 3)
    sombra(img, x1 + 1, y0 - 12, x1 + 3, y1)
    x0, y0, x1, y1 = MESA
    sombra(img, x0 + 5, y1 - 6, x1 + 4, y1 + 3, 0.26)
    sombra(img, x1 + 1, y0 - 2, x1 + 4, y1 - 7)
    sombra(img, MACETA[0] + 1, MACETA[3] + 1, MACETA[2] + 3, MACETA[3] + 2)
    sombra(img, 21, 104, 34, 105)
    sombra(img, 2, 110, 22, 111)
    dibujar_regalos(img)
    dibujar_tele(img)
    return img


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    base = armar_base()
    frente = capa()
    dibujar_frente(frente)
    frente.save(SALIDA / "capas" / "living_frente.png")
    pegar(base, frente)                                   # va incluido en el fondo; la capa suelta es opcional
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

    def cuadro(ruta):
        img = Image.open(RAIZ / "personajes" / ruta).convert("RGBA")
        return img.crop((0, 0, 24, img.size[1]))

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
    pegar(escena, frente)
    margen = 8
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, ALTO * 4 + margen * 3), h("#fff1c1"))
    prev.paste(escena, (margen, margen))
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
