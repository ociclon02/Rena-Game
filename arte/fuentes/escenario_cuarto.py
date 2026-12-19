#!/usr/bin/env python3
"""El cuarto de Rena (el hub) -- escenario de muestra, 480x270.

Regenera todo con:  python3 arte/fuentes/escenario_cuarto.py

Respeta las posiciones de scripts/zonas/cuarto/habitacion.gd. Ojo: los `bloque`
tienen el origen ABAJO AL CENTRO, así que un bloque en (x, y) de tamaño (w, h)
ocupa el rectángulo  x - w/2 .. x + w/2,  y - h .. y.  Las constantes de abajo
(VENTANA, CAMA, ...) ya están pasadas a rectángulos (x0, y0, x1, y1) inclusivos.

Técnica: cada objeto se pinta sin contorno en una capa transparente y
`contornear()` le agrega 1 px de marrón cálido por fuera (igual que los
personajes, pero con un marrón un poco más claro para que Rena y Duna resalten).
Las luces y sombras del piso se hacen "tiñendo" los píxeles que ya están
(`tenir`), siempre con un tono plano: nada de degradés ni antialiasing.

Salidas (en arte/escenarios/cuarto/):
  cuarto_fondo.png            todo lo fijo (piso, paredes, ventana, muebles)
  capas/cuarto_base.png       lo mismo SIN cama, escritorio ni mesita
  capas/cama.png, escritorio.png, mesita.png   esos muebles sueltos (para ordenar por Y)
  corcho.png                  el corcho de la pared de fotos (el prólogo no lo muestra)
  marco_vacio.png, marco_brilla.png            28x20, como MARCO
  vela_apagada.png, vela_prendida.png          4x9 (la prendida: hoja de 2 cuadros)
  buzon_vacio.png, buzon_con_carta.png         20x16
  preview_cuarto.png          el cuarto armado con Rena y Duna, a 1x y a 3x
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "cuarto"
ANCHO, ALTO = 480, 270

# --- Geometría sacada de habitacion.gd (rectángulos inclusivos) ---------------
PISO_Y = 116                                  # donde termina la pared
LIMITES = (30, 116, 449, 255)                 # zona caminable (los pies)
VENTANA = (28, 26, 87, 75)                    # bloque (58, 76) de 60x50
CORCHO = (126, 28, 353, 89)                   # PARED_FOTOS
MARCO = (28, 20)
PUERTA = (412, 50, 451, 115)                  # bloque (432, 116) de 40x66
BUZON = (384, 76, 403, 91)                    # bloque (394, 92) de 20x16
CAMA = (41, 156, 118, 195)                    # bloque (80, 196) de 78x40
MESITA = (139, 154, 160, 171)                 # bloque (150, 172) de 22x18
ESCRITORIO = (338, 174, 401, 199)             # bloque (370, 200) de 64x26
ZONAS = 11                                    # recuerdos en la pared (6 por fila)


def pos_marco(i):
    """Punto de abajo al centro del marco i (igual que `_marcos` en el script)."""
    return (CORCHO[0] + 16 + (i % 6) * 39, CORCHO[1] + 26 + (i // 6) * 30)


# --- Paleta (la de la guía + algunos tonos cálidos nuevos) ---------------------
def h(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


TINTA = h("#4a2f2a")       # contorno de los escenarios (los personajes usan #2e1f1f)
OSC = h("#2e1f1f")
M1, M2, M3, M4 = h("#6b3e2e"), h("#9c5b3a"), h("#c98552"), h("#e8b07a")
A0, A1, A2, A3 = h("#d49a2e"), h("#f2c14e"), h("#f7d97e"), h("#fff1c1")
C1, C2, C3 = h("#fff8e8"), h("#f3e6cf"), h("#d8bd9c")
R1, R2, R3 = h("#a8434a"), h("#e07a7a"), h("#f4b6b0")
V1, V2, V3 = h("#3f6b4a"), h("#6f9a5a"), h("#a8c483")
NAR = h("#e8913a")         # naranja de las llamas
BARRO, BARRO2 = h("#c9773e"), h("#a85a30")    # macetas de barro
# pared
PARED, PARED_DIB, PARED_SOMBRA = h("#fae6ae"), h("#f5d68c"), h("#ecc77c")
# piso de madera clarita (miel)
PISO, PISO_B, PISO_JUNTA, PISO_LUZ = h("#dba56a"), h("#d49a5f"), h("#b97c4b"), h("#e8b77e")
# corcho
CORCHO_1, CORCHO_2, CORCHO_3 = h("#e3b57c"), h("#d4a26a"), h("#eec795")
VACIO = (0, 0, 0, 0)


# --- Herramientas --------------------------------------------------------------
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


SOL = h("#ffe78a")          # hacia dónde tira la luz del sol
SOMBRA = h("#6b3540")       # sombra tibia (bordó), nunca gris


def sombra_rect(img, x0, y0, x1, y1, k=0.22):
    tenir(img, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], SOMBRA, k)


def pegar(dest, src, xy=(0, 0)):
    dest.alpha_composite(src, xy)


def recortar(img):
    """Recorta al contenido; devuelve (imagen, (x, y) de la esquina)."""
    caja = img.getbbox()
    return img.crop(caja), (caja[0], caja[1])


# --- Pared y piso --------------------------------------------------------------
def pintar_pared(img):
    d = ImageDraw.Draw(img)
    R(d, 0, 0, ANCHO - 1, PISO_Y - 1, PARED)
    # Empapelado: florcitas cada 16 px, en tresbolillo, apenas más oscuras que la pared.
    for fila, y in enumerate(range(6, 92, 12)):
        for x in range(8 if fila % 2 else 0, ANCHO, 16):
            P(d, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], PARED_DIB)
    # Moldura de arriba
    R(d, 0, 0, ANCHO - 1, 1, M4)
    R(d, 0, 2, ANCHO - 1, 2, M3)
    R(d, 0, 3, ANCHO - 1, 3, PARED_SOMBRA)
    # Friso de tablitas crema (de la fila 94 al zócalo)
    R(d, 0, 93, ANCHO - 1, 93, PARED_SOMBRA)
    R(d, 0, 94, ANCHO - 1, 95, C1)
    R(d, 0, 96, ANCHO - 1, 96, C3)
    R(d, 0, 97, ANCHO - 1, 109, C2)
    for x in range(7, ANCHO, 8):
        R(d, x, 97, x, 109, C3)
        R(d, x + 1, 97, x + 1, 109, C1)
    # Zócalo de madera
    R(d, 0, 110, ANCHO - 1, 110, M4)
    R(d, 0, 111, ANCHO - 1, 114, M3)
    R(d, 0, 115, ANCHO - 1, 115, M2)


def pintar_piso(img):
    d = ImageDraw.Draw(img)
    azar = random.Random(7)
    R(d, 0, PISO_Y, ANCHO - 1, ALTO - 1, PISO)
    fila = 0
    for y in range(PISO_Y, ALTO, 8):
        corr = (fila * 29) % 64
        # tablas de 64 px, con las juntas corridas en cada fila
        for x0 in range(corr - 64, ANCHO, 64):
            if azar.random() < 0.4:
                R(d, x0, y, x0 + 63, y + 6, PISO_B)
            # vetas: rayitas cortas claras y oscuras
            for _ in range(3):
                vx = x0 + azar.randrange(4, 56)
                vy = y + azar.randrange(1, 6)
                largo = azar.randrange(3, 9)
                R(d, vx, vy, vx + largo, vy, PISO_LUZ if azar.random() < 0.6 else PISO_B)
            R(d, x0, y, x0, y + 6, PISO_JUNTA)
        R(d, 0, y + 7, ANCHO - 1, y + 7, PISO_JUNTA)
        R(d, 0, y, ANCHO - 1, y, PISO_LUZ) if fila % 3 == 0 else None
        fila += 1
    # Sombrita del zócalo sobre el piso
    R(d, 0, PISO_Y, ANCHO - 1, PISO_Y, PISO_JUNTA)
    # El borde de adelante del cuarto (la pared de este lado, vista de arriba)
    R(d, 0, ALTO - 6, ANCHO - 1, ALTO - 6, TINTA)
    R(d, 0, ALTO - 5, ANCHO - 1, ALTO - 5, M2)
    R(d, 0, ALTO - 4, ANCHO - 1, ALTO - 1, M1)


# --- La ventana ---------------------------------------------------------------
def dibujar_ventana(img):
    x0, y0, x1, y1 = VENTANA
    c = capa()
    d = ImageDraw.Draw(c)
    # marco de madera
    R(d, x0 + 1, y0 + 1, x1 - 1, y1 - 1, M3)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, M4)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1 - 1, M4)
    R(d, x0 + 2, y1 - 1, x1 - 1, y1 - 1, M2)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1 - 1, M2)
    # el vidrio: cielo de tarde en tres franjas planas
    gx0, gy0, gx1, gy1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
    R(d, gx0 - 1, gy0 - 1, gx1 + 1, gy1 + 1, M2)
    R(d, gx0, gy0, gx1, gy0 + 11, h("#f9cfa6"))
    R(d, gx0, gy0 + 12, gx1, gy0 + 23, h("#fbe0a6"))
    R(d, gx0, gy0 + 24, gx1, gy1, A3)
    # borde dentado entre franjas (para que no sea una raya de regla)
    for x in range(gx0, gx1 + 1):
        if (x // 3) % 2:
            d.point((x, gy0 + 12), fill=h("#f9cfa6"))
        if (x // 4) % 2:
            d.point((x, gy0 + 24), fill=h("#fbe0a6"))
    # nubes
    for nx, ny, largo in ((gx0 + 5, gy0 + 4, 12), (gx0 + 30, gy0 + 8, 15), (gx0 + 34, gy0 + 16, 9)):
        R(d, nx + 2, ny - 1, nx + largo - 3, ny - 1, C1)
        R(d, nx, ny, nx + largo, ny, C1)
        R(d, nx + 1, ny + 1, nx + largo - 1, ny + 1, R3)
    # el sol, bajo
    sx, sy = gx0 + 15, gy0 + 28
    d.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=A2)
    d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=C1)
    # lomas y arbolitos a contraluz
    R(d, gx0, gy1 - 6, gx1, gy1, h("#e9c27e"))
    for x in range(gx0, gx1 + 1):
        alto = 7 + (1 if (x - gx0) % 26 < 14 else 0) + (1 if 4 < (x - gx0) % 26 < 10 else 0)
        R(d, x, gy1 - alto + 1, x, gy1, h("#e9c27e"))
    for ax, r in ((gx0 + 34, 5), (gx0 + 42, 4), (gx0 + 49, 6)):
        d.ellipse([ax - r, gy1 - 4 - r, ax + r, gy1 - 4 + r], fill=V2)
        d.ellipse([ax - r, gy1 - 5 - r, ax + r - 2, gy1 - 6 + r - 2], fill=V3)
    R(d, gx0 + 28, gy1 - 2, gx1, gy1, V2)
    R(d, gx0, gy1 - 1, gx0 + 27, gy1, V3)
    # una casita lejos, con techo de tejas
    R(d, gx0 + 3, gy1 - 6, gx0 + 9, gy1 - 2, C2)
    R(d, gx0 + 2, gy1 - 8, gx0 + 10, gy1 - 7, R2)
    R(d, gx0 + 4, gy1 - 9, gx0 + 8, gy1 - 9, R2)
    d.point((gx0 + 6, gy1 - 4), fill=M2)
    # travesaños (cruz)
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    R(d, mx, gy0, mx + 1, gy1, M3)
    R(d, mx, gy0, mx, gy1, M4)
    R(d, gx0, my, gx1, my + 1, M3)
    R(d, gx0, my, gx1, my, M4)
    # reflejos en el vidrio
    for k in range(5):
        d.point((gx0 + 2 + k, gy0 + 6 - k), fill=C1)
        d.point((gx0 + 5 + k, gy0 + 6 - k), fill=C1)
        d.point((mx + 4 + k, gy0 + 6 - k), fill=C1)
    # alféizar
    R(d, x0 - 2, y1 + 1, x1 + 2, y1 + 1, M4)
    R(d, x0 - 2, y1 + 2, x1 + 2, y1 + 3, M3)
    R(d, x0 - 1, y1 + 4, x1 + 1, y1 + 4, M2)
    c = contornear(c)
    pegar(img, c)

    # el jazmín en maceta, sobre el alféizar
    c = capa()
    d = ImageDraw.Draw(c)
    px = x1 - 16
    R(d, px, y1 - 5, px + 8, y1 - 4, BARRO)
    R(d, px + 1, y1 - 3, px + 7, y1, BARRO)
    R(d, px + 6, y1 - 3, px + 7, y1, BARRO2)
    R(d, px, y1 - 5, px + 8, y1 - 5, M4)
    hojas = [(px + 1, y1 - 8, 4), (px + 5, y1 - 9, 4), (px + 3, y1 - 13, 4), (px + 7, y1 - 13, 3), (px - 1, y1 - 12, 3)]
    for hx, hy, r in hojas:
        d.ellipse([hx - r + 2, hy - r + 2, hx + r, hy + r], fill=V1)
    for hx, hy, r in hojas:
        d.ellipse([hx - r + 2, hy - r + 2, hx + r - 2, hy + r - 2], fill=V2)
    P(d, [(px + 1, y1 - 10), (px + 5, y1 - 15), (px + 8, y1 - 12)], V3)
    for fx, fy in ((px, y1 - 13), (px + 4, y1 - 10), (px + 7, y1 - 15), (px + 3, y1 - 16), (px + 8, y1 - 8)):
        P(d, [(fx, fy - 1), (fx - 1, fy), (fx + 1, fy), (fx, fy + 1)], C1)
        d.point((fx, fy), fill=A1)
    c = contornear(c)
    pegar(img, c)

    # barral y cortinas blancas atadas con una cinta amarilla
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 - 12, y0 - 7, x1 + 12, y0 - 6, M2)
    R(d, x0 - 12, y0 - 7, x1 + 12, y0 - 7, M3)
    R(d, x0 - 14, y0 - 8, x0 - 13, y0 - 5, A1)
    R(d, x1 + 13, y0 - 8, x1 + 14, y0 - 5, A1)
    c = contornear(c)
    pegar(img, c)
    for lado in (-1, 1):
        c = capa()
        d = ImageDraw.Draw(c)
        borde = x0 - 10 if lado < 0 else x1 + 10      # borde de afuera de la cortina
        ata = y0 + 34                                   # altura de la cinta
        for y in range(y0 - 5, y1 + 14):
            if y < ata:
                ancho = 17 - (y - (y0 - 5)) * 8 // (ata - (y0 - 5))
            else:
                ancho = 9 + min(5, (y - ata) * 5 // 14)
            xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)
            R(d, xa, y, xb, y, C1)
            # pliegues
            for k, col in ((2, C2), (5, C2), (8, C3), (12, C2)):
                if k < ancho:
                    d.point((xa + k if lado < 0 else xb - k, y), fill=col)
            d.point((xb if lado < 0 else xa, y), fill=C2)
        # ondas del ruedo
        yb = y1 + 13
        for k in range(0, 15, 4):
            xx = borde + k if lado < 0 else borde - k
            d.point((xx, yb), fill=VACIO)
        xa, xb = (borde, borde + 9) if lado < 0 else (borde - 9, borde)
        R(d, xa, ata - 1, xb, ata, A1)
        R(d, xa, ata, xb, ata, A0)
        c = contornear(c, h("#b08a66"))
        pegar(img, c)


# --- Guirnalda de lucecitas -----------------------------------------------------
def dibujar_lucecitas(img):
    d = ImageDraw.Draw(img)
    ganchos = list(range(-8, ANCHO + 96, 96))
    for a, b in zip(ganchos, ganchos[1:]):
        medio = (a + b) / 2
        for x in range(a, b + 1):
            if not 0 <= x < ANCHO:
                continue
            t = (x - medio) / 48.0
            y = 5 + round(7 * (1 - t * t))
            d.point((x, y), fill=M1)
            if (x - a) % 12 == 6:
                # foquito: casquillo, vidrio y brillo
                d.point((x, y + 1), fill=M2)
                R(d, x - 1, y + 2, x + 1, y + 3, A1)
                d.point((x, y + 2), fill=C1)
                d.point((x, y + 4), fill=A0)
        if 0 <= a < ANCHO:
            R(d, a - 1, 4, a + 1, 5, M1)


# --- Plantas ---------------------------------------------------------------------
def dibujar_planta_colgante(img, cx=111):
    c = capa()
    d = ImageDraw.Draw(c)
    # hilos de macramé
    for k in range(4, 34):
        d.point((cx - (k - 4) * 6 // 30, k), fill=C3)
        d.point((cx + (k - 4) * 6 // 30, k), fill=C3)
    # maceta
    R(d, cx - 6, 33, cx + 6, 34, A1)
    R(d, cx - 5, 35, cx + 5, 39, A1)
    R(d, cx - 4, 40, cx + 4, 41, A0)
    R(d, cx + 3, 35, cx + 5, 39, A0)
    R(d, cx - 5, 35, cx - 4, 38, A2)
    # hojas que caen
    for vx, largo in ((cx - 7, 16), (cx - 3, 8), (cx + 2, 11), (cx + 7, 20)):
        for k in range(largo):
            x = vx + (1 if (k // 3) % 2 else 0)
            d.point((x, 30 + k), fill=V1)
            if k % 3 == 1:
                R(d, x - 1, 30 + k, x + 1, 30 + k + 1, V2)
                d.point((x - 1, 30 + k), fill=V3)
    for hx, hy in ((cx - 4, 29), (cx, 27), (cx + 4, 29), (cx - 1, 31), (cx + 2, 30)):
        R(d, hx - 1, hy, hx + 1, hy + 2, V2)
        d.point((hx - 1, hy), fill=V3)
    pegar(img, contornear(c))


def hoja_planta(img, x, y, rx, ry, lado):
    """Una hoja grande con su nervadura; `lado` = -1 cae a la izquierda, 1 a la derecha."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=V2)
    d.polygon([(x + lado * rx, y), (x + lado * (rx + 3), y + 2), (x + lado * (rx - 2), y + ry - 1)], fill=V2)
    # mitad en sombra (abajo a la derecha) y luz arriba a la izquierda
    for yy in range(y - ry, y + ry + 3):
        for xx in range(x - rx - 3, x + rx + 4):
            if 0 <= xx < ANCHO and 0 <= yy < ALTO and c.getpixel((xx, yy))[3] and (xx - x) + (yy - y) * rx // ry > rx // 2:
                d.point((xx, yy), fill=V1)
    d.ellipse([x - rx + 1, y - ry + 1, x - 1, y - 1], fill=V3)
    d.line([(x - lado * (rx - 1), y - 1), (x + lado * (rx + 1), y + 1)], fill=V1)
    pegar(img, contornear(c, h("#2f4f3a")))


def dibujar_planta_grande(img, cx=465, base=134):
    c = capa()
    d = ImageDraw.Draw(c)
    # tallos
    for dx, dy in ((-7, -44), (6, -50), (-2, -58), (8, -34), (-8, -30), (1, -36)):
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
    pegar(img, contornear(c))
    # hojas, de atrás para adelante
    for dx, dy, rx, ry, lado in ((-1, -60, 5, 4, -1), (6, -52, 6, 4, 1), (-7, -47, 6, 4, -1),
                                 (7, -38, 6, 4, 1), (-7, -33, 6, 4, -1), (1, -41, 6, 4, 1),
                                 (2, -27, 6, 4, 1), (-5, -22, 5, 3, -1)):
        hoja_planta(img, cx + dx, base + dy, rx, ry, lado)


# --- La puerta -------------------------------------------------------------------
def dibujar_puerta(img):
    x0, y0, x1, y1 = PUERTA
    c = capa()
    d = ImageDraw.Draw(c)
    # marco
    R(d, x0 + 1, y0 + 1, x1 - 1, y1, C2)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, C1)
    R(d, x0 + 1, y0 + 1, x0 + 1, y1, C1)
    R(d, x1 - 1, y0 + 2, x1 - 1, y1, C3)
    # hoja
    hx0, hy0, hx1 = x0 + 4, y0 + 4, x1 - 4
    R(d, hx0 - 1, hy0 - 1, hx1 + 1, y1, TINTA)
    R(d, hx0, hy0, hx1, y1, M3)
    R(d, hx0, hy0, hx0, y1, M4)
    R(d, hx0, hy0, hx1, hy0, M4)
    R(d, hx1, hy0 + 1, hx1, y1, M2)
    # paneles hundidos (sombra arriba e izquierda, luz abajo y derecha)
    for py0, py1 in ((hy0 + 4, hy0 + 26), (hy0 + 33, y1 - 5)):
        for px0, px1 in ((hx0 + 4, hx0 + 13), (hx0 + 18, hx1 - 4)):
            R(d, px0, py0, px1, py1, h("#bd7a49"))
            R(d, px0, py0, px1, py0, M2)
            R(d, px0, py0, px0, py1, M2)
            R(d, px0 + 1, py1, px1, py1, M4)
            R(d, px1, py0 + 1, px1, py1, M4)
    # picaporte dorado
    kx, ky = x1 - 9, y0 + 34
    R(d, kx - 2, ky - 2, kx + 2, ky + 2, TINTA)
    R(d, kx - 1, ky - 1, kx + 1, ky + 1, A1)
    d.point((kx - 1, ky - 1), fill=A3)
    d.point((kx + 1, ky + 1), fill=A0)
    pegar(img, contornear(c))


def dibujar_felpudo(img):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, 418, 119, 445, 126, A1)
    R(d, 418, 119, 445, 119, A2)
    R(d, 420, 121, 443, 124, A0)
    R(d, 421, 122, 442, 123, A1)
    pegar(img, contornear(c, M2))


# --- La cruz ----------------------------------------------------------------------
def dibujar_cruz(img, cx=369, y0=40):
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, cx - 1, y0, cx + 1, y0 + 15, M3)
    R(d, cx - 5, y0 + 4, cx + 5, y0 + 6, M3)
    R(d, cx - 1, y0, cx - 1, y0 + 15, M4)
    R(d, cx - 5, y0 + 4, cx + 5, y0 + 4, M4)
    R(d, cx + 1, y0 + 7, cx + 1, y0 + 15, M2)
    pegar(img, contornear(c))
    # su sombrita en la pared (la luz viene de arriba a la izquierda)
    d = ImageDraw.Draw(img)
    R(d, cx + 3, y0 + 8, cx + 3, y0 + 16, PARED_SOMBRA)
    R(d, cx - 4, y0 + 8, cx - 3, y0 + 8, PARED_SOMBRA)
    R(d, cx + 3, y0 + 8, cx + 7, y0 + 8, PARED_SOMBRA)


# --- Alfombra ------------------------------------------------------------------------
def dibujar_alfombra(img, x0=174, y0=166, x1=305, y1=225):
    c = capa()
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=A1)
    d.rounded_rectangle([x0 + 5, y0 + 5, x1 - 5, y1 - 5], radius=2, fill=h("#fbefd6"))
    d.rectangle([x0 + 5, y0 + 5, x1 - 5, y0 + 5], fill=R2)
    d.rectangle([x0 + 5, y1 - 5, x1 - 5, y1 - 5], fill=R2)
    d.rectangle([x0 + 5, y0 + 5, x0 + 5, y1 - 5], fill=R2)
    d.rectangle([x1 - 5, y0 + 5, x1 - 5, y1 - 5], fill=R2)
    # puntitos crema en el borde amarillo
    for x in range(x0 + 6, x1 - 4, 8):
        R(d, x, y0 + 2, x + 1, y0 + 2, A3)
        R(d, x, y1 - 2, x + 1, y1 - 2, A3)
    for y in range(y0 + 8, y1 - 6, 8):
        R(d, x0 + 2, y, x0 + 2, y + 1, A3)
        R(d, x1 - 2, y, x1 - 2, y + 1, A3)
    R(d, x0 + 3, y1 - 1, x1 - 3, y1, A0)
    # florcitas (margaritas amarillas y rosas) en tresbolillo
    cy = (y0 + y1) // 2
    for fila, yy in enumerate((cy - 14, cy, cy + 14)):
        for k, xx in enumerate(range(x0 + (22 if fila % 2 else 12), x1 - 9, 20)):
            col = A1 if (k + fila) % 2 == 0 else R3
            cen = M3 if col == A1 else R2
            P(d, [(xx, yy - 2), (xx, yy + 2), (xx - 2, yy), (xx + 2, yy),
                  (xx - 1, yy - 1), (xx + 1, yy - 1), (xx - 1, yy + 1), (xx + 1, yy + 1),
                  (xx, yy - 1), (xx, yy + 1), (xx - 1, yy), (xx + 1, yy)], col)
            d.point((xx, yy), fill=cen)
            P(d, [(xx + 3, yy + 2), (xx - 3, yy - 2)], V3)
    c = contornear(c, M2)
    # flecos a los costados
    d = ImageDraw.Draw(c)
    for y in range(y0 + 4, y1 - 2, 2):
        R(d, x0 - 3, y, x0 - 2, y, C2)
        R(d, x1 + 2, y, x1 + 3, y, C2)
        d.point((x0 - 4, y), fill=C3)
        d.point((x1 + 4, y), fill=C3)
    pegar(img, c)


# --- Cucha de Duna y canasto ----------------------------------------------------------
def dibujar_cucha(img, x0=40, y0=229, x1=77, y1=249):
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([x0, y0, x1, y1], fill=V2)
    d.ellipse([x0, y0, x1, y1 - 3], fill=V3)
    d.ellipse([x0 + 5, y0 + 3, x1 - 5, y1 - 6], fill=V1)
    d.ellipse([x0 + 5, y0 + 4, x1 - 5, y1 - 6], fill=C2)
    d.ellipse([x0 + 8, y0 + 5, x1 - 12, y1 - 9], fill=C1)
    c = contornear(c)
    pegar(img, c)
    # un huesito de juguete al lado
    c = capa()
    d = ImageDraw.Draw(c)
    hx, hy = x1 + 6, y1 - 4
    R(d, hx, hy, hx + 7, hy + 1, C1)
    R(d, hx - 1, hy - 1, hx, hy + 2, C1)
    R(d, hx + 7, hy - 1, hx + 8, hy + 2, C1)
    R(d, hx, hy + 1, hx + 7, hy + 1, C2)
    pegar(img, contornear(c))


def dibujar_canasto(img, x0=6, y0=124, x1=26, y1=143):
    c = capa()
    d = ImageDraw.Draw(c)
    # la manta amarilla que asoma
    d.ellipse([x0 + 1, y0 - 5, x1 - 1, y0 + 8], fill=A1)
    d.ellipse([x0 + 2, y0 - 5, x1 - 6, y0 + 3], fill=A2)
    R(d, x0 + 12, y0 - 2, x0 + 13, y0 + 4, A0)
    # canasto de mimbre
    R(d, x0, y0 + 4, x1, y0 + 6, M4)
    R(d, x0 + 1, y0 + 7, x1 - 1, y1, M3)
    for y in range(y0 + 7, y1 + 1):
        for x in range(x0 + 1, x1):
            if (x + (y // 2) * 2) % 4 == 0:
                d.point((x, y), fill=M2)
            elif (x + (y // 2) * 2) % 4 == 1 and y % 2 == 0:
                d.point((x, y), fill=M4)
    R(d, x1 - 2, y0 + 7, x1 - 1, y1, M2)
    R(d, x0, y0 + 4, x1, y0 + 4, h("#f2c896"))
    pegar(img, contornear(c))


def dibujar_baul(img, x0=5, y0=180, x1=27, y1=212):
    """Un baúl contra la pared izquierda, con libros y un florerito arriba."""
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0, y0, x1, y0 + 19, M4)
    R(d, x0, y0, x1, y0, h("#f2c896"))
    R(d, x0, y0 + 19, x1, y0 + 20, M2)
    R(d, x0, y0 + 21, x1, y1, M3)
    R(d, x1 - 1, y0 + 21, x1, y1, M2)
    R(d, x0, y1 - 3, x1, y1 - 3, M2)
    R(d, (x0 + x1) // 2 - 1, y0 + 21, (x0 + x1) // 2 + 1, y0 + 24, A1)
    d.point(((x0 + x1) // 2, y0 + 23), fill=TINTA)
    pegar(img, contornear(c))
    # pila de libros
    c = capa()
    d = ImageDraw.Draw(c)
    for k, (col, osc) in enumerate(((R2, R1), (V3, V2), (A1, A0))):
        yy = y0 + 12 - k * 3
        R(d, x0 + 3 + k, yy, x0 + 14 + (k % 2), yy + 2, col)
        R(d, x0 + 3 + k, yy + 2, x0 + 14 + (k % 2), yy + 2, osc)
        R(d, x0 + 13 + (k % 2), yy, x0 + 14 + (k % 2), yy + 1, C1)
    R(d, x0 + 5, y0 + 3, x0 + 13, y0 + 5, A2)
    pegar(img, contornear(c))
    # florerito con flores amarillas
    c = capa()
    d = ImageDraw.Draw(c)
    fx = x1 - 5
    R(d, fx - 1, y0 + 8, fx + 2, y0 + 14, C1)
    R(d, fx + 2, y0 + 8, fx + 2, y0 + 14, C3)
    R(d, fx, y0 + 6, fx + 1, y0 + 7, C1)
    for sx, sy in ((fx - 2, y0 - 2), (fx + 1, y0 - 5), (fx + 3, y0 - 1)):
        d.line([(fx, y0 + 6), (sx, sy + 2)], fill=V2)
    for sx, sy in ((fx - 2, y0 - 2), (fx + 1, y0 - 5), (fx + 3, y0 - 1)):
        P(d, [(sx, sy - 1), (sx - 1, sy), (sx + 1, sy), (sx, sy + 1)], A1)
        d.point((sx, sy), fill=M3)
    pegar(img, contornear(c))


def dibujar_puf(img, cx=417, cy=194):
    """Un puf amarillo al lado del escritorio."""
    c = capa()
    d = ImageDraw.Draw(c)
    d.ellipse([cx - 8, cy - 3, cx + 8, cy + 7], fill=A0)
    d.ellipse([cx - 8, cy - 6, cx + 8, cy + 3], fill=A1)
    d.ellipse([cx - 6, cy - 5, cx + 3, cy], fill=A2)
    d.point((cx, cy - 1), fill=A0)
    pegar(img, contornear(c))


def dibujar_libros_piso(img, x0=455, y1=244):
    """Una pilita de libros y una taza, en el rincón de abajo a la derecha."""
    c = capa()
    d = ImageDraw.Draw(c)
    for k, (col, osc, corr) in enumerate(((M3, M2, 0), (A1, A0, 2), (R3, R2, 1), (V3, V2, 3))):
        yy = y1 - 3 - k * 4
        R(d, x0 + corr, yy, x0 + 15 + corr, yy + 3, col)
        R(d, x0 + corr, yy + 3, x0 + 15 + corr, yy + 3, osc)
        R(d, x0 + corr + 13, yy + 1, x0 + 15 + corr, yy + 2, C1)
    pegar(img, contornear(c))
    c = capa()
    d = ImageDraw.Draw(c)
    tx, ty = x0 + 6, y1 - 21
    R(d, tx, ty, tx + 5, ty + 5, C1)
    R(d, tx + 4, ty, tx + 5, ty + 5, C3)
    R(d, tx, ty, tx + 5, ty, M2)
    R(d, tx + 6, ty + 1, tx + 7, ty + 3, C1)
    R(d, tx, ty + 3, tx + 3, ty + 3, A1)
    pegar(img, contornear(c))


def dibujar_pantuflas(img, x=124, y=199):
    c = capa()
    d = ImageDraw.Draw(c)
    for k in (0, 5):
        R(d, x + k, y, x + k + 2, y + 4, A1)
        R(d, x + k, y, x + k + 2, y + 1, A2)
        d.point((x + k + 1, y + 4), fill=C1)
    pegar(img, contornear(c))


# --- Muebles (cada uno en su capa, para poder exportarlos sueltos) -------------------
def capa_cama():
    x0, y0, x1, y1 = CAMA
    c = capa()
    d = ImageDraw.Draw(c)
    cx0, cx1 = x0 + 5, x1 - 7                    # el colchón, entre los dos respaldos
    tope, frente, abajo = y0 + 1, y0 + 29, y1 - 2
    # --- acolchado amarillo (arriba) y su caída (frente)
    R(d, cx0, tope, cx1, frente - 1, A1)
    R(d, cx0, frente, cx1, abajo, A0)
    # cuadriculado del acolchado
    for x in range(cx0 + 7, cx1 - 26, 8):
        R(d, x, tope, x, frente - 1, h("#e6b03e"))
        R(d, x, frente, x, abajo, h("#bd8526"))
    for y in range(tope + 6, frente - 1, 8):
        R(d, cx0, y, cx1 - 27, y, h("#e6b03e"))
    # el sol de la ventana le pega en diagonal
    for y in range(tope, frente - 1):
        xa = cx0 + 12 + (y - tope)
        xb = min(cx1 - 30, xa + 22)
        for x in range(xa, xb + 1):
            if c.getpixel((x, y)) == A1:
                d.point((x, y), fill=A2)
            else:
                d.point((x, y), fill=A1)
    R(d, cx0, frente - 1, cx1 - 27, frente - 1, A2)      # el canto, que agarra luz
    # --- sábana doblada y almohada (la cabecera está a la derecha, del lado de la mesita)
    sx = cx1 - 27
    R(d, sx, tope, cx1, frente - 1, C1)
    R(d, sx, frente, cx1, abajo, C2)
    R(d, sx, abajo, cx1, abajo, C3)
    R(d, sx, tope, sx + 6, frente - 1, C1)
    R(d, sx + 7, tope, sx + 7, frente - 1, C3)
    R(d, sx + 8, tope, cx1, frente - 1, C2)
    R(d, sx - 1, tope, sx - 1, abajo, h("#bd8526"))
    R(d, sx + 7, frente, sx + 7, abajo, C3)
    # florcitas amarillas bordadas en el doblez
    for y in range(tope + 4, frente - 2, 7):
        d.point((sx + 3, y), fill=A1)
    ax0, ay0, ax1, ay1 = sx + 11, tope + 3, cx1 - 2, frente - 5
    R(d, ax0, ay0, ax1, ay1, C3)
    R(d, ax0 + 1, ay0, ax1 - 1, ay1, C3)
    R(d, ax0, ay0 + 1, ax1 - 1, ay1 - 1, C1)
    R(d, ax0 + 1, ay0, ax1 - 2, ay0, C1)
    R(d, ax1 - 2, ay0 + 3, ax1 - 1, ay1 - 1, C2)
    R(d, ax0 + 2, ay1 - 1, ax1 - 1, ay1 - 1, C2)
    P(d, [(ax0, ay0), (ax1, ay0), (ax0, ay1), (ax1, ay1)], C2)
    # --- mantita rosa a los pies
    mx0, mx1 = cx0 + 2, cx0 + 11
    R(d, mx0, tope, mx1, frente - 1, R3)
    R(d, mx0, frente, mx1, abajo, R2)
    for x in range(mx0 + 2, mx1, 3):
        R(d, x, tope, x, frente - 1, R2)
        R(d, x, frente, x, abajo, R1)
    R(d, mx0, frente - 1, mx1, frente - 1, C1)
    R(d, mx1 + 1, tope, mx1 + 1, abajo, h("#bd8526"))
    # debajo de la cama
    R(d, cx0, abajo + 1, cx1, abajo + 1, M1)
    # --- respaldos de madera: piecera (izquierda, baja) y cabecera (derecha, alta)
    R(d, x0 + 1, y0 - 2, x0 + 4, y1 - 1, M3)
    R(d, x0 + 1, y0 - 2, x0 + 4, y0 - 2, M4)
    R(d, x0 + 1, y0 - 2, x0 + 1, y1 - 1, M4)
    R(d, x0 + 4, y0 - 1, x0 + 4, y1 - 1, M2)
    R(d, x1 - 6, y0 - 8, x1 - 1, y1 - 1, M3)
    R(d, x1 - 6, y0 - 8, x1 - 1, y0 - 7, M4)
    R(d, x1 - 6, y0 - 8, x1 - 6, y1 - 1, M4)
    R(d, x1 - 2, y0 - 6, x1 - 1, y1 - 1, M2)
    return contornear(c)


def capa_mesita():
    x0, y0, x1, y1 = MESITA
    c = capa()
    d = ImageDraw.Draw(c)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 6, M4)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, h("#f2c896"))
    R(d, x0 + 1, y0 + 6, x1 - 1, y0 + 6, M3)
    # platito dorado para las velas
    R(d, x0 + 3, y0 + 4, x1 - 3, y0 + 5, A1)
    R(d, x0 + 4, y0 + 3, x1 - 4, y0 + 3, A2)
    R(d, x0 + 4, y0 + 5, x1 - 4, y0 + 5, A0)
    # frente con cajón
    R(d, x0 + 2, y0 + 7, x1 - 2, y1 - 3, M3)
    R(d, x0 + 2, y0 + 7, x1 - 2, y0 + 7, M2)
    R(d, x0 + 4, y0 + 9, x1 - 4, y0 + 13, h("#bd7a49"))
    R(d, x0 + 4, y0 + 9, x1 - 4, y0 + 9, M2)
    R(d, x0 + 4, y0 + 9, x0 + 4, y0 + 13, M2)
    R(d, x0 + 5, y0 + 13, x1 - 4, y0 + 13, M4)
    cxm = (x0 + x1) // 2
    R(d, cxm, y0 + 11, cxm + 1, y0 + 11, A1)
    # patitas
    R(d, x0 + 2, y1 - 2, x0 + 3, y1 - 1, M2)
    R(d, x1 - 3, y1 - 2, x1 - 2, y1 - 1, M2)
    return contornear(c)


def capa_escritorio():
    x0, y0, x1, y1 = ESCRITORIO
    c = capa()
    d = ImageDraw.Draw(c)
    # tabla
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 8, M4)
    R(d, x0 + 1, y0 + 1, x1 - 1, y0 + 1, h("#f2c896"))
    R(d, x0 + 1, y0 + 9, x1 - 1, y0 + 10, M3)
    R(d, x0 + 1, y0 + 10, x1 - 1, y0 + 10, M2)
    # patas de la izquierda
    R(d, x0 + 2, y0 + 11, x0 + 4, y1 - 1, M3)
    R(d, x0 + 4, y0 + 11, x0 + 4, y1 - 1, M2)
    # cajonera a la derecha
    R(d, x1 - 26, y0 + 11, x1 - 2, y1 - 3, M3)
    R(d, x1 - 26, y0 + 11, x1 - 26, y1 - 3, M2)
    for cy in (y0 + 12, y0 + 18):
        R(d, x1 - 23, cy, x1 - 5, cy + 4, h("#bd7a49"))
        R(d, x1 - 23, cy, x1 - 5, cy, M2)
        R(d, x1 - 23, cy, x1 - 23, cy + 4, M2)
        R(d, x1 - 22, cy + 4, x1 - 5, cy + 4, M4)
        R(d, x1 - 15, cy + 2, x1 - 13, cy + 2, A1)
    R(d, x1 - 25, y1 - 2, x1 - 23, y1 - 1, M2)
    R(d, x1 - 5, y1 - 2, x1 - 3, y1 - 1, M2)
    c = contornear(c)

    # --- cositas arriba (cada una con su contorno)
    o = capa()
    d = ImageDraw.Draw(o)
    # velador de pantalla amarilla
    lx = x0 + 9
    R(d, lx - 3, y0 + 3, lx + 3, y0 + 4, M2)
    R(d, lx - 3, y0 + 3, lx + 3, y0 + 3, M3)
    R(d, lx, y0 - 6, lx, y0 + 2, M2)
    for k in range(9):
        ancho = 3 + k * 4 // 8
        R(d, lx - ancho, y0 - 15 + k, lx + ancho, y0 - 15 + k, A1)
        R(d, lx - ancho, y0 - 15 + k, lx - ancho + 2, y0 - 15 + k, A2)
        R(d, lx + ancho - 1, y0 - 15 + k, lx + ancho, y0 - 15 + k, A0)
    R(d, lx - 7, y0 - 7, lx + 7, y0 - 7, A3)
    pegar(c, contornear(o))
    o = capa()
    d = ImageDraw.Draw(o)
    # hojas de carta y un sobre
    R(d, x0 + 21, y0 + 2, x0 + 33, y0 + 7, C1)
    R(d, x0 + 23, y0 + 3, x0 + 31, y0 + 3, C3)
    R(d, x0 + 23, y0 + 5, x0 + 29, y0 + 5, C3)
    pegar(c, contornear(o, M2))
    o = capa()
    d = ImageDraw.Draw(o)
    R(d, x0 + 30, y0 + 4, x0 + 38, y0 + 8, C2)
    P(d, [(x0 + 31, y0 + 5), (x0 + 32, y0 + 6), (x0 + 33, y0 + 7), (x0 + 34, y0 + 7),
          (x0 + 35, y0 + 7), (x0 + 36, y0 + 6), (x0 + 37, y0 + 5)], C3)
    d.point((x0 + 34, y0 + 6), fill=R2)
    pegar(c, contornear(o, M2))
    o = capa()
    d = ImageDraw.Draw(o)
    # lapicero con lápices
    px = x0 + 44
    R(d, px, y0 - 1, px + 5, y0 + 5, R2)
    R(d, px + 4, y0 - 1, px + 5, y0 + 5, R1)
    R(d, px, y0 - 1, px + 5, y0 - 1, R3)
    R(d, px + 1, y0 - 6, px + 1, y0 - 2, A1)
    d.point((px + 1, y0 - 7), fill=M2)
    R(d, px + 3, y0 - 4, px + 3, y0 - 2, V2)
    R(d, px + 4, y0 - 7, px + 4, y0 - 2, R2)
    d.point((px + 4, y0 - 8), fill=C1)
    pegar(c, contornear(o))
    o = capa()
    d = ImageDraw.Draw(o)
    # suculenta en maceta amarilla
    sx = x0 + 53
    R(d, sx, y0, sx + 6, y0 + 5, A1)
    R(d, sx + 5, y0, sx + 6, y0 + 5, A0)
    R(d, sx, y0, sx + 6, y0, A2)
    R(d, sx + 1, y0 - 4, sx + 5, y0 - 1, V2)
    P(d, [(sx, y0 - 3), (sx + 6, y0 - 3), (sx + 3, y0 - 6), (sx + 3, y0 - 5), (sx + 1, y0 - 5), (sx + 5, y0 - 5)], V2)
    P(d, [(sx + 1, y0 - 4), (sx + 3, y0 - 5), (sx + 2, y0 - 2)], V3)
    P(d, [(sx + 5, y0 - 1), (sx + 4, y0 - 2)], V1)
    pegar(c, contornear(o))
    return c


# --- Sprites sueltos ---------------------------------------------------------------
def sprite_corcho():
    w, alto = CORCHO[2] - CORCHO[0] + 1, CORCHO[3] - CORCHO[1] + 1
    c = capa(w, alto)
    d = ImageDraw.Draw(c)
    azar = random.Random(3)
    R(d, 0, 0, w - 1, alto - 1, TINTA)
    R(d, 1, 1, w - 2, alto - 2, M3)
    R(d, 1, 1, w - 2, 1, M4)
    R(d, 1, 1, 1, alto - 2, M4)
    R(d, 2, alto - 2, w - 2, alto - 2, M2)
    R(d, w - 2, 2, w - 2, alto - 2, M2)
    R(d, 3, 3, w - 4, alto - 4, M2)
    R(d, 4, 4, w - 4, alto - 4, CORCHO_1)
    R(d, 4, 4, w - 4, 4, CORCHO_2)      # sombra del marco sobre el corcho
    R(d, 4, 4, 4, alto - 4, CORCHO_2)
    for _ in range(420):
        x, y = azar.randrange(6, w - 5), azar.randrange(6, alto - 5)
        d.point((x, y), fill=CORCHO_2 if azar.random() < 0.6 else CORCHO_3)
    return c


def sprite_marco(brilla=False):
    w, alto = MARCO
    c = capa(w, alto)
    d = ImageDraw.Draw(c)
    R(d, 0, 0, w - 1, alto - 1, h("#a8742c") if brilla else TINTA)
    R(d, 1, 1, w - 2, alto - 2, A2 if brilla else A1)
    R(d, 1, 1, w - 2, 1, A3 if brilla else A2)
    R(d, 1, 1, 1, alto - 2, A3 if brilla else A2)
    if not brilla:
        R(d, 2, alto - 2, w - 2, alto - 2, A0)
        R(d, w - 2, 2, w - 2, alto - 2, A0)
    # el hueco de la foto: 24x16 (MARCO - 4)
    R(d, 2, 2, w - 3, alto - 3, A3 if brilla else C2)
    R(d, 2, 2, w - 3, 2, A2 if brilla else C3)
    R(d, 2, 2, 2, alto - 3, A2 if brilla else C3)
    if brilla:
        # destellito
        P(d, [(w - 7, 5), (w - 7, 6), (w - 7, 7), (w - 8, 6), (w - 6, 6)], C1)
    return c


def sprite_vela(prendida, cuadro=0):
    c = capa(4, 9)
    d = ImageDraw.Draw(c)
    R(d, 1, 5, 1, 8, C1)
    R(d, 2, 5, 2, 8, C3)
    if not prendida:
        d.point((1, 4), fill=TINTA)
        return c
    if cuadro == 0:
        P(d, [(2, 1)], NAR)
        P(d, [(1, 2), (2, 3)], A3)
        P(d, [(2, 2), (1, 3)], A1)
        P(d, [(1, 4), (2, 4)], NAR)
    else:
        P(d, [(1, 0), (1, 1)], NAR)
        P(d, [(1, 2), (2, 3)], A1)
        P(d, [(2, 2), (1, 3)], A3)
        P(d, [(1, 4), (2, 4)], NAR)
    return c


def sprite_buzon(con_carta):
    """Buzón de pared, rojo, con techo en arco. 20x16 con el contorno incluido."""
    rojo = h("#cc5550")
    c = capa(20, 16)
    d = ImageDraw.Draw(c)
    R(d, 2, 7, 17, 14, rojo)
    R(d, 3, 5, 16, 6, rojo)
    R(d, 5, 4, 14, 4, rojo)
    R(d, 7, 3, 12, 3, R2)
    R(d, 5, 4, 11, 4, R2)
    R(d, 3, 5, 5, 6, R2)
    R(d, 2, 7, 2, 11, R2)
    R(d, 15, 7, 17, 14, R1)
    R(d, 2, 14, 17, 14, R1)
    R(d, 15, 5, 16, 6, R1)
    # ranura
    R(d, 5, 8, 13, 8, OSC)
    R(d, 5, 9, 13, 9, R1)
    # corazoncito amarillo
    P(d, [(8, 11), (10, 11), (8, 12), (9, 12), (10, 12), (9, 13)], A2)
    if con_carta:
        # un sobre que asoma por la ranura, con su sello
        R(d, 6, 1, 12, 7, C1)
        P(d, [(6, 1), (7, 2), (8, 3), (9, 4), (10, 3), (11, 2), (12, 1)], C3)
        R(d, 12, 2, 12, 7, C2)
        d.point((9, 6), fill=R2)
        # banderita levantada
        R(d, 17, 2, 17, 6, A1)
        R(d, 15, 2, 16, 3, A1)
    return contornear(c)


# --- Armado -------------------------------------------------------------------------------
def armar_base():
    img = capa()
    pintar_pared(img)
    pintar_piso(img)
    dibujar_lucecitas(img)
    dibujar_ventana(img)
    dibujar_planta_colgante(img)
    dibujar_cruz(img)
    dibujar_puerta(img)
    # sombras tibias de lo que cuelga de la pared (abajo y a la derecha)
    d = ImageDraw.Draw(img)
    R(d, PUERTA[2] + 1, PUERTA[1] + 3, PUERTA[2] + 2, 92, PARED_SOMBRA)
    dibujar_felpudo(img)
    dibujar_alfombra(img)
    # --- la luz de la ventana en el piso: cuatro paños inclinados
    x0, x1 = 46, 106
    ya, yb = 120, 152
    corr = 38                                    # cuánto se corre a la derecha al bajar
    def punto(u, v):                             # u, v en 0..1 dentro del paralelogramo
        return (round(x0 + (x1 - x0) * u + corr * v), round(ya + (yb - ya) * v))
    for ua, ub in ((0.0, 0.47), (0.53, 1.0)):
        for va, vb in ((0.0, 0.46), (0.54, 1.0)):
            tenir(img, [punto(ua, va), punto(ub, va), punto(ub, vb), punto(ua, vb)], SOL, 0.62)
    dibujar_canasto(img)
    dibujar_cucha(img)
    dibujar_planta_grande(img)
    dibujar_baul(img)
    dibujar_puf(img)
    dibujar_libros_piso(img)
    dibujar_pantuflas(img)
    return img


def sombras_de_muebles(img):
    """Sombras planas en el piso, abajo y a la derecha de cada mueble."""
    x0, y0, x1, y1 = CAMA
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 3)
    sombra_rect(img, x1 + 1, y0 - 4, x1 + 3, y1)
    x0, y0, x1, y1 = MESITA
    sombra_rect(img, x0 + 2, y1 + 1, x1 + 2, y1 + 2)
    sombra_rect(img, x1 + 1, y0 + 4, x1 + 2, y1)
    x0, y0, x1, y1 = ESCRITORIO
    sombra_rect(img, x0 + 3, y1 + 1, x1 + 3, y1 + 3)
    sombra_rect(img, x1 + 1, y0 + 4, x1 + 3, y1)
    sombra_rect(img, x0 + 5, y0 + 11, x1 - 27, y1, 0.3)          # debajo de la tabla
    # macetas, canasto y cucha
    sombra_rect(img, 459, 135, 476, 136)
    sombra_rect(img, 8, 145, 29, 146)
    sombra_rect(img, 46, 251, 80, 252)
    sombra_rect(img, 7, 214, 30, 215)
    sombra_rect(img, 29, 184, 30, 213)
    sombra_rect(img, 411, 203, 427, 204)
    sombra_rect(img, 457, 246, 476, 247)


def cuarto_armado(fondo, con_corcho=True):
    """El fondo con lo que pone el juego encima (para el preview)."""
    img = fondo.copy()
    if con_corcho:
        pegar(img, sprite_corcho(), (CORCHO[0], CORCHO[1]))
        for i in range(ZONAS):
            px, py = pos_marco(i)
            pegar(img, sprite_marco(brilla=(i == 1)), (px - MARCO[0] // 2, py - MARCO[1]))
        # una "foto" de ejemplo en el primer marco (24x16, donde iría la polaroid)
        d = ImageDraw.Draw(img)
        px, py = pos_marco(0)
        R(d, px - 12, py - 18, px + 11, py - 3, h("#f9cfa6"))
        R(d, px - 12, py - 9, px + 11, py - 3, V3)
        R(d, px - 5, py - 13, px - 2, py - 6, R2)
        R(d, px + 1, py - 14, px + 4, py - 6, M2)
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
        rec, esquina = recortar(img)
        rec.save(SALIDA / "capas" / f"{nombre}.png")
        print(f"  {nombre}.png  {rec.size[0]}x{rec.size[1]}  en {esquina}")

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

    # --- preview: el cuarto armado con Rena y Duna en la alfombra, a 1x y a 3x
    escena = cuarto_armado(fondo)
    rena = Image.open(RAIZ / "personajes" / "rena" / "rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    duna = Image.open(RAIZ / "personajes" / "duna" / "duna_sentada_abajo.png").convert("RGBA")
    pies = (236, 204)                                  # los pies de Rena (dentro de `limites`)
    pies_duna = (pies[0] - 22, pies[1] + 6)
    pegar(escena, rena, (pies[0] - 12, pies[1] - 48))
    pegar(escena, duna, (pies_duna[0] - 12, pies_duna[1] - 24))
    margen = 8
    prev = Image.new("RGBA", (ANCHO * 3 + margen * 2, ALTO * 4 + margen * 3), h("#fff1c1"))
    prev.paste(escena, (margen, margen))
    prev.paste(escena.resize((ANCHO * 3, ALTO * 3), Image.NEAREST), (margen, ALTO + margen * 2))
    prev.save(SALIDA / "preview_cuarto.png")
    print("Listo:", SALIDA)
    return escena


if __name__ == "__main__":
    main()
