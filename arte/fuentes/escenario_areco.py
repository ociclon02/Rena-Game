#!/usr/bin/env python3
"""San Antonio de Areco: la esquina de las baldosas pintadas y el taller del pintor.

Genera en arte/escenarios/areco/:
  calle.png                la esquina de día de invierno: la vereda con las 8 baldosas pintadas y la ochava
                           de ladrillo con la puerta del taller (480x270)
  taller.png               el taller por dentro: ladrillo a la vista con arcos, vigas, el mural, los cuadros,
                           la carta enmarcada, la mesa del pintor (480x270)
  capas/*.png              lo que tapa a los personajes por orden Y (el atril, el banquito)
  mural_color.png          el mural terminado, en primer plano (440x200)
  mural_boceto.png         el mismo mural en carbonilla sobre el muro claro, sin color (440x200)
  mural.json               el rectángulo [x, y, w, h] de cada uno de los cuatro paneles
  obra_iglesia.png, obra_calle.png, obra_jinete.png, obra_puente.png   los cuatro óleos con su marco (160x120)
  baldosa_1.png … baldosa_8.png   las baldosas pintadas a mano, de frente (64x64)
  posiciones.json          claves "calle" y "taller": limites, marcas, capas, obstaculos
  preview_areco.png        las dos salas x2 con las marcas
  preview_obras.png        mural boceto/color + obras + baldosas

Lo inconfundible: el ladrillo rojo anaranjado con sus arcos, las vigas oscuras, la pared amarilla, los cuadros
por todos lados y el mural ocre de trazo suelto; afuera, la ochava, las rejas, los faroles negros y las
baldosas pintadas incrustadas en la vereda.

Cómo está hecho: el mural, los óleos y las baldosas se dibujan en un "lienzo" de dos capas (color + línea).
Del mismo dibujo salen el mural en color (color pincelado + línea sepia) y el boceto (sólo la línea, en
carbonilla, con un rayado donde el color es oscuro). Las versiones chicas que cuelgan en el taller y las
baldositas de la vereda son esas mismas imágenes achicadas, así lo de lejos y lo de cerca coinciden.

La foto de referencia (arte/referencias/areco/taller_pintor.jpg) es privada: no se copia ni se lee desde acá.

Uso:  python3 arte/fuentes/escenario_areco.py
"""
from pathlib import Path
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cocina import (                                         # noqa: E402
    c, tn, P, rect, linea, capa, pegar, contornear, hsh, ruido, elipse, mezclar, componer, cuadro)
from escenario_colegio import LET                                      # noqa: E402
from escenario_jobs import dt, sello, texto_e, ancho_e, recortar, punto, tinte   # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "areco"
W, H = 480, 270
MW, MH = 440, 200                # el mural en primer plano
PANELES = {"pago": [0, 0, 110, 200], "capilla": [110, 0, 110, 200],
           "pueblo": [220, 0, 110, 200], "gauchos": [330, 0, 110, 200]}

# ----------------------------------------------------------------------------- paleta del mural
OC = tn("#4a2e1a", "#7a4e28", "#a8702f", "#cf9440", "#e6b85c", "#f3d68a", "#fbecc0")   # ocres y dorados
TE = tn("#7c3520", "#a84c28", "#c96c3a", "#de9460", "#eebb90")                         # terracota
AZ = tn("#3e5a68", "#5f808a", "#8eaaa6", "#bccdbc")                                    # azul apagado
VE = tn("#44542e", "#66763a", "#8e9a52", "#b6bb78")                                    # verde apagado
CA = tn("#cdb98c", "#e6d6ae", "#f6ecd0", "#fffaea")                                    # cal
SEP = c("#3a2214")
PIEL_M = tn("#b87a4a", "#d8a070", "#ecc49a")
ZAINO = tn("#3a2214", "#6a3e22", "#96602e")
BAYO = tn("#8a5a2e", "#c89850", "#ecd088")
TORDO = tn("#8a8478", "#c8c0ac", "#f0e8d4")
ALAZAN = tn("#5a3018", "#8e5226", "#bc783a")


# ----------------------------------------------------------------------------- el lienzo de dos capas
class Masa:
    """Una forma suelta (unión de polígonos, elipses y tubos) para sellar de una vez en el lienzo."""

    def __init__(self, w, h):
        self.im = Image.new("L", (w, h), 0)
        self.d = ImageDraw.Draw(self.im)

    def poli(self, pts):
        self.d.polygon([(round(x), round(y)) for x, y in pts], fill=255)
        return self

    def elip(self, cx, cy, rx, ry):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
        return self

    def rect(self, x0, y0, x1, y1):
        self.d.rectangle([x0, y0, x1, y1], fill=255)
        return self

    def tubo(self, pts, ancho):
        pts = [(round(x), round(y)) for x, y in pts]
        self.d.line(pts, fill=255, width=ancho, joint="curve")
        if ancho > 2:
            r = (ancho - 1) / 2
            for (x, y) in pts:
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return self


class Lienzo:
    """Capa de color + capa de línea. Cada forma tapa la línea de lo que quedó abajo, como al pintar."""

    def __init__(self, w, h, fondo=(0, 0, 0, 0)):
        self.w, self.h = w, h
        self.col = Image.new("RGBA", (w, h), fondo)
        self.lin = np.zeros((h, w), np.uint8)
        self.dc = ImageDraw.Draw(self.col)

    def M(self):
        return Masa(self.w, self.h)

    def sella(self, m, col, b=255):
        mk = np.array(m.im) > 0
        if col is not None:
            self.col.paste(col, (0, 0), m.im.point(lambda v: 255 if v else 0))
            self.dc = ImageDraw.Draw(self.col)
        self.lin[mk] = 0
        if b:
            p = np.pad(mk, 1)
            borde = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~mk
            self.lin[borde] = np.maximum(self.lin[borde], b)

    # formas con contorno
    def poli(self, pts, col, b=255):
        self.sella(self.M().poli(pts), col, b)

    def elip(self, cx, cy, rx, ry, col, b=255):
        self.sella(self.M().elip(cx, cy, rx, ry), col, b)

    def caja(self, x0, y0, x1, y1, col, b=255):
        self.sella(self.M().rect(x0, y0, x1, y1), col, b)

    def tubo(self, pts, ancho, col, b=255):
        self.sella(self.M().tubo(pts, ancho), col, b)

    # sólo color (manchas, luces, sombras): no toca la línea
    def c_poli(self, pts, col):
        self.dc.polygon([(round(x), round(y)) for x, y in pts], fill=col)

    def c_elip(self, cx, cy, rx, ry, col):
        self.dc.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)

    def c_caja(self, x0, y0, x1, y1, col):
        self.dc.rectangle([x0, y0, x1, y1], fill=col)

    def c_raya(self, pts, col, ancho=1):
        self.dc.line([(round(x), round(y)) for x, y in pts], fill=col, width=ancho)

    def c_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.col.putpixel((int(x), int(y)), col)

    # sólo línea (trazos de detalle)
    def raya(self, pts, b=255, col=None):
        im = Image.fromarray(self.lin)
        ImageDraw.Draw(im).line([(round(x), round(y)) for x, y in pts], fill=b)
        self.lin = np.maximum(self.lin, np.array(im))
        if col is not None:
            self.c_raya(pts, col)

    def punto(self, x, y, b=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.lin[int(y), int(x)] = b

    def bandas(self, caja, tonos, sem, fn=None, amp=1.0, esc=10):
        """Franjas planas de borde irregular (así pinta un cielo una brocha). fn(x, y) → 0..1 o None."""
        x0, y0, x1, y1 = caja
        n = ruido(self.w, self.h * 2, esc, sem)[::2]
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                t = fn(x, y) if fn else (y - y0) / max(1, y1 - y0)
                if t is None:
                    continue
                i = int(math.floor(t * len(tonos) + (n[y, x] - 0.5) * 2 * amp))
                self.col.putpixel((x, y), tonos[min(max(i, 0), len(tonos) - 1)])


def pincelada(img, sem, fuerza=10, corr=1, largo=6):
    """Pinceladas visibles: corre un pixel los bordes y sube/baja el tono por manchones alargados."""
    a = np.array(img).astype(float)
    h, w = a.shape[:2]
    if corr:
        dx = np.clip(np.round((ruido(w, h * 2, 5, sem + 1)[::2] - 0.5) * 3.2), -1, 1).astype(int) * corr
        dy = np.clip(np.round((ruido(w, h * 2, 7, sem + 2)[::2] - 0.5) * 2.6), -1, 1).astype(int)
        yy, xx = np.mgrid[0:h, 0:w]
        a = a[np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)]
    n = ruido(w, h * 3, largo, sem)[::3]
    n2 = ruido(w, h * 2, 3, sem + 5)[::2]
    lvl = np.clip(np.round((n - 0.5) * 5.5), -1, 1) + np.clip(np.round((n2 - 0.5) * 3.4), -1, 1) * 0.5
    a[:, :, :3] += lvl[:, :, None] * np.array([fuerza, fuerza * 0.85, fuerza * 0.6])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def con_linea(img, lin, col=SEP, f_suave=0.5, f_fuerte=0.88):
    """Pone la línea arriba del color: la fuerte entera, la suave mezclada."""
    a = np.array(img).astype(float)
    fuerte, suave = lin >= 200, (lin > 0) & (lin < 200)
    for k in range(3):
        ch = a[:, :, k]
        ch[fuerte] = ch[fuerte] * (1 - f_fuerte) + col[k] * f_fuerte
        ch[suave] = ch[suave] * (1 - f_suave) + col[k] * f_suave
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def muro(w, h, sem, base=(236, 226, 200)):
    """Revoque claro con manchas de humedad suaves."""
    n = ruido(w, h, 14, sem) * 0.6 + ruido(w, h, 4, sem + 1) * 0.4
    a = np.zeros((h, w, 4), np.uint8)
    for k in range(3):
        a[:, :, k] = np.clip(base[k] + np.round((n - 0.5) * 5) * 4, 0, 255)
    a[:, :, 3] = 255
    return a


def boceto_de(lz, sem=11):
    """La versión a carbonilla: muro claro, la línea en grafito con el pulso flojo y rayado en las sombras."""
    a = muro(lz.w, lz.h, sem).astype(float)
    colr = np.array(lz.col).astype(float)
    lum = colr[:, :, 0] * 0.3 + colr[:, :, 1] * 0.59 + colr[:, :, 2] * 0.11
    yy, xx = np.mgrid[0:lz.h, 0:lz.w]
    r = np.random.RandomState(sem)
    azar = r.rand(lz.h, lz.w)
    raya1 = ((xx + yy) % 4 == 0) & (lum < 150) & (azar > 0.18)
    raya2 = ((xx - yy) % 4 == 0) & (lum < 95) & (azar > 0.18)
    a[raya1 | raya2] = a[raya1 | raya2] * 0.45 + np.array([150, 140, 128, 255]) * 0.55
    fuerte, suave = (lz.lin >= 200) & (azar > 0.06), (lz.lin > 0) & (lz.lin < 200) & (azar > 0.22)
    a[suave] = a[suave] * 0.4 + np.array([120, 110, 100, 255]) * 0.6
    a[fuerte] = np.where(azar[fuerte][:, None] > 0.3, np.array([62, 54, 50, 255]), np.array([96, 86, 78, 255]))
    a[:, :, 3] = 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def color_de(lz, sem=7, fuerza=7):
    """El mural terminado: color al temple sobre el muro (se le nota el revoque) + línea sepia."""
    im = pincelada(lz.col, sem, fuerza=fuerza, corr=0, largo=7)
    a = np.array(im).astype(float)
    n = ruido(lz.w, lz.h, 12, sem + 3)
    a[:, :, :3] += (np.round((n - 0.5) * 4) * 3)[:, :, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return con_linea(im, lz.lin)


# ----------------------------------------------------------------------------- motivos que se repiten
def caballo(lz, ox, oy, s, ton, pose="parado", flip=False, b=255):
    """Caballo de perfil mirando a la izquierda (flip: a la derecha). (ox, oy) es el centro del cuerpo."""
    k = -1 if flip else 1

    def T(p):
        return (ox + k * s * p[0], oy + s * p[1])

    def TT(pts):
        return [T(p) for p in pts]

    g = max(2, int(round(4 * s)))
    osc, med, cla = ton
    if pose == "galope":
        lejos = [[(-14, 6), (-26, 15), (-34, 23)], [(15, 4), (27, 16), (38, 21)]]
        cerca = [[(-17, 6), (-31, 11), (-43, 7)], [(18, 4), (31, 13), (45, 10)]]
        cuello = [(-26, -2), (-8, -11), (-27, -28), (-38, -20)]
        cabeza = [(-36, -30), (-29, -30), (-26, -23), (-33, -18), (-44, -13), (-47, -15), (-45, -20)]
        oreja = [(-31, -30), (-27, -36), (-25, -28)]
        cola = [(25, -7), (38, -13), (50, -9), (57, -1)]
        crin = [(-8, -12), (-27, -30), (-20, -30), (-2, -11)]
        ojo = (-38, -24)
    else:
        lejos = [[(-11, 8), (-9, 24), (-11, 40)], [(12, 6), (16, 24), (13, 40)]]
        cerca = [[(-17, 8), (-18, 24), (-17, 40)], [(18, 6), (22, 23), (19, 40)]]
        if pose == "paso":
            cerca[0] = [(-17, 8), (-24, 17), (-21, 27)]
            lejos[1] = [(12, 6), (20, 22), (24, 38)]
        cuello = [(-27, -1), (-7, -11), (-17, -38), (-29, -32)]
        cabeza = [(-28, -40), (-21, -40), (-18, -33), (-25, -27), (-34, -19), (-38, -20), (-38, -25), (-32, -33)]
        oreja = [(-23, -40), (-21, -46), (-19, -38)]
        cola = [(26, -6), (33, 0), (35, 14), (32, 28)]
        crin = [(-6, -12), (-16, -40), (-11, -36), (-1, -10)]
        ojo = (-28, -34)
    for pl in lejos:
        lz.tubo(TT(pl), g, osc, b)
    lz.tubo(TT(cola), g + 1, osc, b)
    m = lz.M()
    m.elip(*T((0, 0)), 22 * s, 12 * s).elip(*T((-15, -1)), 10 * s, 12 * s).elip(*T((16, -1)), 11 * s, 12 * s)
    m.poli(TT(cuello)).poli(TT(cabeza)).poli(TT(oreja))
    lz.sella(m, med, b)
    for pl in cerca:
        lz.tubo(TT(pl), g, med, b)
        hx, hy = T(pl[-1])
        lz.c_caja(hx - g / 2, hy - 1, hx + g / 2 - 1, hy + g / 2 - 1, osc)
    lz.c_elip(*T((0, 7)), 17 * s, 3 * s, osc)
    lz.c_elip(*T((3, -6)), 13 * s, 3 * s, cla)
    lz.c_elip(*T((-15, -5)), 4 * s, 5 * s, cla)
    lz.poli(TT(crin), osc, b and 140)
    ex, ey = T(ojo)
    lz.c_px(ex, ey, SEP)
    lz.punto(ex, ey)
    return T


def gaucho(lz, T, s, poncho, galope=False, b=255, boina=None, flip=False):
    """El jinete: bombacha, poncho con listas, pañuelo, boina y el facón cruzado atrás."""
    g = max(2, int(round(4 * s)))
    boina = boina or SEP
    k = -1 if flip else 1

    def TT(pts):
        return [T(p) for p in pts]

    inc = -5 if galope else 0                                         # al galope va echado para adelante
    lz.tubo(TT([(-1, -10), (-7, 4), (-6, 15)]), g + 1, CA[1], b)      # bombacha
    lz.tubo(TT([(-6, 15), (-10, 17)]), g, OC[0], b)                   # bota
    cuerpo = [(-13, -8), (11, -8), (6 + inc, -33), (-6 + inc, -33)]
    if galope:
        cuerpo = [(-13, -8), (12, -8), (26, -20), (22, -27), (4 + inc, -33), (-6 + inc, -33)]   # el poncho vuela
    lz.poli(TT(cuerpo), poncho[1], b)
    for yy in (-13, -17):                                             # listas del poncho
        lz.c_raya(TT([(-12 + (-8 - yy) * 0.3, yy), (10 - (-8 - yy) * 0.2, yy)]), poncho[0])
    lz.c_raya(TT([(-11, -10), (10, -10)]), poncho[2])
    lz.tubo(TT([(9, -13), (19, -5)]), max(1, int(s)), CA[3], b)       # el facón, cruzado atrás en la cintura
    lz.tubo(TT([(5, -16), (9, -13)]), max(2, g - 1), OC[0], b)
    lz.tubo(TT([(-3 + inc, -29), (-12 + inc, -18), (-19 + inc, -15)]), g, poncho[2], b)          # brazo de las riendas
    hx, hy = T((0 + inc, -39))
    lz.poli(TT([(-4 + inc, -33), (4 + inc, -33), (0 + inc, -29)]), TE[1], b and 140)             # pañuelo
    lz.elip(hx, hy, 4.4 * s, 4.6 * s, PIEL_M[1], b)
    lz.c_elip(hx + k * 1.5 * s, hy + 1 * s, 2.5 * s, 3 * s, PIEL_M[0])
    bx, by = T((1 + inc, -43))
    lz.elip(bx, by, 6.2 * s, 2.3 * s, boina, b)                       # la boina, chata y caída para atrás
    lz.c_caja(bx - 1, by - 3.2 * s, bx, by - 2.4 * s, boina)
    lz.c_px(*T((-2 + inc, -39)), SEP)
    lz.raya(TT([(-19 + inc, -15), (-34, -19) if galope else (-27, -28)]), b and 140)             # riendas
    return (hx, hy)


def mate(lz, x, yb, s=1.0, b=255):
    """Mate de calabaza con virola y bombilla; (x, yb) es el centro de la base."""
    lz.tubo([(x + 1 * s, yb - 14 * s), (x + 7 * s, yb - 27 * s)], max(1, int(s + 0.5)), CA[1], b and 140)   # bombilla
    lz.elip(x, yb - 7 * s, 7.5 * s, 7.5 * s, OC[1], b)
    lz.c_elip(x - 2.5 * s, yb - 8 * s, 3 * s, 4 * s, OC[2])
    lz.c_elip(x + 3 * s, yb - 4 * s, 3 * s, 3 * s, OC[0])
    lz.caja(x - 5 * s, yb - 16 * s, x + 5 * s, yb - 13 * s, CA[1], b)                                       # virola
    lz.c_caja(x - 4 * s, yb - 16 * s, x + 3 * s, yb - 16 * s, VE[1])                                        # la yerba
    lz.c_caja(x - 5 * s, yb - 14 * s, x + 5 * s, yb - 13 * s, CA[0])


def guitarra(lz, x, y, s=1.0, ang=-0.6, b=255, ton=None):
    """Guitarra criolla: (x, y) es el centro de la caja; ang es hacia dónde apunta el mástil."""
    ton = ton or (OC[2], OC[3], OC[5])
    ca, sa = math.cos(ang), math.sin(ang)

    def R(u, v=0.0):
        return (x + s * (u * ca - v * sa), y + s * (u * sa + v * ca))

    lz.poli([R(8, -2), R(34, -1.5), R(34, 1.5), R(8, 2)], OC[0], b)                    # mástil
    lz.poli([R(34, -3), R(42, -3.5), R(42, 3.5), R(34, 3)], OC[1], b)                  # clavijero
    m = lz.M()
    m.elip(*R(-6), 11 * s, 11 * s).elip(*R(7), 8 * s, 8 * s)
    lz.sella(m, ton[1], b)
    lz.c_elip(*R(-8, -3), 6 * s, 5 * s, ton[2])
    lz.c_elip(*R(-5, 6), 6 * s, 3 * s, ton[0])
    lz.elip(*R(3), 3.2 * s, 3.2 * s, SEP, b and 140)                                   # la boca
    lz.c_raya([R(-12, -3), R(-12, 3)], OC[0], max(1, int(s)))                          # puente
    for v in (-1, 1):
        lz.raya([R(-12, v), R(40, v * 0.6)], 110)                                      # cuerdas


def sauce(lz, x, yb, alto, ancho, sem, ton=None, b=255):
    """Sauce llorón: tronco torcido y la melena cayendo en mechones."""
    ton = ton or VE
    lz.tubo([(x, yb), (x - 2, yb - alto * 0.35), (x + 2, yb - alto * 0.7)], max(3, int(ancho / 9)), OC[1], b)
    lz.c_raya([(x - 1, yb), (x - 3, yb - alto * 0.35)], OC[0])
    m = lz.M()
    m.elip(x + 2, yb - alto * 0.78, ancho * 0.45, alto * 0.22)
    n = max(5, int(ancho / 3.2))
    mech = []
    for i in range(n):
        fx = x + 2 - ancho / 2 + ancho * (i + 0.5) / n
        d = abs((i + 0.5) / n - 0.5) * 2
        largo = alto * (0.42 + 0.34 * d) + (hsh(i, sem, 5) % 9) - 4
        y0 = yb - alto * (0.80 - 0.14 * d * d)
        m.tubo([(fx, y0), (fx + (d - 0.3) * 3 * (1 if i >= n / 2 else -1), y0 + largo)], 4)
        mech.append((fx, y0, largo, i))
    lz.sella(m, ton[1], b)
    for (fx, y0, largo, i) in mech:
        lz.c_raya([(fx - 1, y0 + 2), (fx - 1, y0 + largo - 2)], ton[2 if i % 2 else 0])
        if i % 2:
            lz.c_raya([(fx + 1, y0 + largo * 0.3), (fx + 1, y0 + largo - 1)], ton[3])
        lz.raya([(fx + 2, y0 + 4), (fx + 2, y0 + largo - 3)], 110)
    lz.c_elip(x - ancho * 0.12, yb - alto * 0.86, ancho * 0.2, alto * 0.07, ton[3])


def arbol_m(lz, x, yb, r, alto, ton=None, b=255):
    """Árbol de copa redonda, como los dibuja un muralista: tres bollos y el tronco."""
    ton = ton or VE
    lz.tubo([(x, yb), (x, yb - alto + r)], max(2, int(r / 3)), OC[1], b)
    m = lz.M()
    m.elip(x, yb - alto, r, r * 0.85).elip(x - r * 0.7, yb - alto + r * 0.45, r * 0.7, r * 0.6)
    m.elip(x + r * 0.7, yb - alto + r * 0.4, r * 0.7, r * 0.6)
    lz.sella(m, ton[1], b)
    lz.c_elip(x - r * 0.3, yb - alto - r * 0.25, r * 0.5, r * 0.35, ton[2])
    lz.c_elip(x + r * 0.5, yb - alto + r * 0.6, r * 0.6, r * 0.3, ton[0])
    lz.raya([(x - r * 0.5, yb - alto + r * 0.3), (x, yb - alto + r * 0.55), (x + r * 0.4, yb - alto + r * 0.2)], 110)


def personita(lz, x, yb, alto, ropa, sombrero=None, falda=False, b=255, piel=None):
    """Figura de pie, chiquita (pobladores de la plaza)."""
    piel = piel or PIEL_M[1]
    a = alto
    if falda:
        lz.poli([(x - a * 0.14, yb - a * 0.62), (x + a * 0.14, yb - a * 0.62), (x + a * 0.26, yb), (x - a * 0.26, yb)], ropa[0], b)
    else:
        lz.tubo([(x - a * 0.07, yb - a * 0.45), (x - a * 0.08, yb)], max(2, int(a * 0.1)), ropa[0], b)
        lz.tubo([(x + a * 0.07, yb - a * 0.45), (x + a * 0.09, yb)], max(2, int(a * 0.1)), ropa[0], b)
    lz.poli([(x - a * 0.17, yb - a * 0.8), (x + a * 0.17, yb - a * 0.8), (x + a * 0.15, yb - a * 0.42), (x - a * 0.15, yb - a * 0.42)], ropa[1], b)
    lz.elip(x, yb - a * 0.9, a * 0.1, a * 0.1, piel, b)
    if sombrero:
        lz.caja(x - a * 0.16, yb - a * 0.97, x + a * 0.16, yb - a * 0.95, sombrero, b and 140)
        lz.caja(x - a * 0.08, yb - a * 1.04, x + a * 0.08, yb - a * 0.97, sombrero, b and 140)


def orante(lz, x, yb, s, ropa, tipo="mantilla", flip=False, b=255):
    """Poblador de rodillas, las manos juntas, mirando a la derecha (flip: a la izquierda)."""
    k = -1 if flip else 1

    def T(u, v):
        return (x + k * s * u, yb + s * v)

    g = max(2, int(round(3.4 * s)))
    lz.tubo([T(-11, -2), T(1, -2)], g, ropa[0], b)                                     # la pierna doblada atrás
    lz.poli([T(-8, 0), T(5, 0), T(6, -8), T(4, -21), T(-4, -21), T(-8, -10)], ropa[1], b)
    lz.c_poli([T(-8, 0), T(-2, 0), T(-3, -12), T(-8, -10)], ropa[0])
    lz.tubo([T(0, -17), T(6, -14), T(9, -20)], max(2, g - 1), ropa[2] if len(ropa) > 2 else ropa[1], b)
    lz.elip(*T(9, -21), 1.6 * s, 2 * s, PIEL_M[2], b and 140)                          # las manos
    hx, hy = T(1, -25)
    lz.elip(hx, hy, 3.6 * s, 3.8 * s, PIEL_M[1], b)
    if tipo == "mantilla":
        lz.poli([T(-3, -29), T(2, -30), T(3, -27), T(-1, -24), T(-5, -12), T(-9, -13), T(-6, -24)], AZ[0], b)
    elif tipo == "pelo":
        lz.poli([T(-3, -29), T(3, -29), T(2, -26), T(-2, -25), T(-3, -21)], SEP, b and 140)
    else:                                                                              # varón: pelo corto y sombrero en el piso
        lz.poli([T(-3, -29), T(3, -29), T(1, -27), T(-3, -24)], OC[0], b and 140)
        lz.elip(*T(12, -1), 6 * s, 1.6 * s, OC[1], b)
        lz.elip(*T(12, -3), 3 * s, 2.4 * s, OC[1], b)
    lz.c_px(*T(3, -25), SEP)


def puente_viejo(lz, x0, x1, y_tabla, y_agua, ton, agua, b=255, lomo=10):
    """El Puente Viejo: lomo de burro, tres arcos, pretil y el portalito del medio."""
    cx, w = (x0 + x1) / 2, x1 - x0

    def yt(x):
        t = (x - cx) / (w / 2)
        return y_tabla + lomo * t * t

    pts = [(x, yt(x)) for x in range(int(x0), int(x1) + 1, 2)] + [(x1, y_agua), (x0, y_agua)]
    lz.poli(pts, ton[1], b)
    for x in range(int(x0), int(x1) + 1):                                              # pretil claro
        yy = int(round(yt(x)))
        lz.c_caja(x, yy, x, yy + max(1, int(w / 40)), ton[2])
        lz.c_px(x, yy + max(2, int(w / 40) + 1), ton[0])
    arcos = [(cx - w * 0.29, w * 0.105), (cx, w * 0.13), (cx + w * 0.29, w * 0.105)]
    for (ax, r) in arcos:
        alto = min(r * 1.25, (y_agua - yt(ax)) - max(4, w / 18))
        m = lz.M()
        m.elip(ax, y_agua - alto + r, r, r).rect(ax - r, y_agua - alto + r, ax + r, y_agua)
        m.d.rectangle([0, y_agua + 1, lz.w, lz.h], fill=0)
        lz.sella(m, agua[1], b)
        lz.c_elip(ax, y_agua - alto + r * 0.75, r * 0.92, r * 0.7, agua[0])
        lz.c_caja(ax - r + 1, y_agua - alto * 0.3, ax + r - 1, y_agua, agua[1])
    for i in range(int(w / 7)):                                                        # ladrillitos sueltos
        hx = x0 + 3 + (hsh(i, 3, int(w)) % max(1, int(w - 8)))
        hy = yt(hx) + 4 + (hsh(i, 9, int(w)) % max(1, int((y_agua - y_tabla) * 0.5)))
        if all(abs(hx - ax) > r + 2 for ax, r in arcos):
            lz.c_caja(hx, hy, hx + 2, hy, ton[0] if i % 3 else ton[2])
    p = max(3, w / 16)                                                                 # el portalito del medio
    yy = yt(cx)
    lz.poli([(cx - p, yy + 1), (cx - p, yy - p * 1.1), (cx, yy - p * 2.0), (cx + p, yy - p * 1.1), (cx + p, yy + 1)], ton[2], b)
    lz.c_caja(cx - p * 0.4, yy - p * 0.9, cx + p * 0.4, yy, ton[0])
    for sx in (x0 + w * 0.12, x1 - w * 0.12):                                          # pilarcitos de los extremos
        lz.caja(sx - 1, yt(sx) - p * 0.8, sx + 1, yt(sx), ton[2], b and 140)


def pasto(lz, x, y, n, sem, tonos, alto=5, b=110):
    for i in range(n):
        dx = (hsh(i, sem, 1) % 9) - 4
        lz.c_raya([(x + i * 2 - n, y), (x + i * 2 - n + dx * 0.4, y - alto + (hsh(i, sem, 2) % 3))], tonos[i % len(tonos)])
    if b:
        lz.raya([(x - n, y), (x - n - 2, y - alto)], b)
        lz.raya([(x + n - 2, y), (x + n, y - alto + 1)], b)


# ----------------------------------------------------------------------------- el mural
def horizonte(x):
    pts = [(0, 104), (60, 102), (110, 106), (165, 104), (220, 108), (330, 112), (362, 126), (440, 122)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    return 122


def mural():
    """Los cuatro paneles en un lienzo de 440x200: el pago, la capilla, el pueblo, los gauchos."""
    lz = Lienzo(MW, MH, CA[2])
    cielo = [AZ[3], CA[1], OC[6], OC[6], OC[5], OC[5], OC[4], TE[3], TE[2]]

    def f_cielo(x, y):
        hz = horizonte(x)
        if y > hz:
            return None
        k = min(1.0, max(0.0, (x - 300) / 60))                        # hacia el cuarto panel, atardece
        t = y / hz
        return (0.06 + t * 0.62) * (1 - k) + (1.0 - t * 0.62) * k

    lz.bandas((0, 0, MW - 1, 130), cielo, 21, f_cielo, amp=0.9, esc=14)
    suelo = [OC[5], OC[4], OC[4], OC[3], OC[4], OC[3], OC[3], TE[3], OC[2]]

    def f_suelo(x, y):
        hz = horizonte(x)
        return None if y <= hz else (y - hz) / (MH - hz)

    lz.bandas((0, 100, MW - 1, MH - 1), suelo, 22, f_suelo, amp=0.8, esc=16)
    lz.raya([(x, horizonte(x)) for x in range(0, MW, 4)] + [(MW - 1, horizonte(MW - 1))], 140)

    # nubes de trazo suelto (celeste viejo y cal)
    for (cx, cy, rx, col) in ((34, 22, 22, CA[3]), (84, 40, 16, AZ[3]), (128, 18, 18, AZ[3]), (236, 26, 24, CA[3]),
                              (292, 44, 15, AZ[3]), (302, 14, 14, CA[2])):
        m = lz.M()
        m.elip(cx, cy, rx, 5).elip(cx - rx * 0.4, cy - 4, rx * 0.4, 5).elip(cx + rx * 0.25, cy - 5, rx * 0.45, 6)
        lz.sella(m, col, 110)
        lz.raya([(cx - rx * 0.5, cy + 1), (cx + rx * 0.3, cy + 2)], 90)

    # ---------------------------------------------------------------- 1. el pago de Areco
    for (r, col, bb) in ((17, CA[3], 140), (12, OC[6], 0)):            # el sol saliendo
        m = lz.M().elip(32, 104, r, r)
        m.d.rectangle([0, 103, MW, MH], fill=0)
        lz.sella(m, col, bb)
    for i in range(9):
        a = math.pi * (1.06 + 0.11 * i)
        lz.raya([(32 + math.cos(a) * 21, 103 + math.sin(a) * 21), (32 + math.cos(a) * (29 + 5 * (i % 2)), 103 + math.sin(a) * (29 + 5 * (i % 2)))], 120)
    lz.raya([(x, horizonte(x)) for x in range(0, 112, 4)], 140)
    # el río Areco, que baja en ese hacia el frente
    rio_i = [(60, 104), (57, 114), (44, 126), (30, 142), (26, 160), (36, 180), (40, 200)]
    rio_d = [(63, 104), (64, 114), (60, 126), (56, 142), (62, 160), (82, 180), (92, 200)]
    lz.poli(rio_i + rio_d[::-1], AZ[1], 255)
    lz.c_poli([(61, 106), (60, 124), (46, 142), (42, 160), (52, 182), (58, 200), (70, 200), (58, 178), (50, 160), (53, 142), (61, 124)], AZ[2])
    for (xa, ya, xb) in ((34, 150, 46), (44, 168, 60), (52, 188, 72), (50, 134, 56), (62, 196, 80)):
        lz.raya([(xa, ya), ((xa + xb) / 2, ya - 1), (xb, ya)], 110)
        lz.c_raya([(xa + 2, ya + 2), (xb - 2, ya + 2)], AZ[3])
    # la estancia: casco largo con galería, el monte y la tranquera
    arbol_m(lz, 8, 103, 6, 18, b=140)
    lz.caja(12, 92, 42, 103, CA[2])
    lz.poli([(10, 92), (16, 85), (40, 85), (45, 92)], TE[1])
    lz.c_caja(12, 96, 42, 96, CA[0])
    for px in range(14, 42, 5):
        lz.raya([(px, 93), (px, 103)], 140)
    lz.c_caja(25, 97, 28, 103, OC[0])
    lz.caja(34, 80, 36, 85, TE[2], 140)
    # vacas en el campo
    for (vx, vy, col) in ((14, 114, OC[1]), (24, 121, CA[2]), (8, 128, TE[1])):
        lz.elip(vx, vy, 5, 2.6, col, 255)
        lz.caja(vx - 7, vy - 3, vx - 5, vy - 1, col, 255)
        lz.raya([(vx - 3, vy + 3), (vx - 3, vy + 5)], 200)
        lz.raya([(vx + 3, vy + 3), (vx + 3, vy + 5)], 200)
    # el fortín: empalizada de palo a pique, el rancho y el mangrullo
    lz.poli([(80, 97), (92, 97), (95, 104), (77, 104)], OC[2], 200)   # rancho
    lz.poli([(78, 97), (86, 91), (94, 97)], PAJA_M[0], 200)
    m = lz.M()
    for px in range(68, 108, 3):
        hp = 9 + hsh(px, 2, 7) % 3
        m.poli([(px, 106), (px, 106 - hp), (px + 1, 104 - hp), (px + 2, 106 - hp), (px + 2, 106)])
    lz.sella(m, OC[1], 255)
    for px in range(68, 108, 3):
        lz.c_raya([(px + 2, 98), (px + 2, 106)], OC[0])
    lz.raya([(98, 104), (96, 72)], 255)                               # mangrullo
    lz.raya([(106, 104), (106, 72)], 255)
    lz.raya([(97, 92), (106, 84)], 200)
    lz.raya([(97, 84), (106, 92)], 200)
    lz.caja(94, 69, 108, 71, OC[1])
    lz.poli([(93, 63), (101, 57), (109, 63)], PAJA_M[0])
    lz.raya([(95, 69), (95, 63)], 200)
    lz.raya([(107, 69), (107, 63)], 200)
    lz.raya([(101, 57), (101, 47)], 255)
    lz.poli([(102, 47), (110, 49), (102, 52)], TE[1], 200)            # la banderola
    personita(lz, 101, 69, 7, (SEP, TE[1]), b=140)                    # el centinela
    # sauces de la orilla
    sauce(lz, 16, 170, 44, 30, 3)
    pasto(lz, 30, 197, 6, 4, (VE[1], VE[2], OC[2]), 7)
    pasto(lz, 76, 168, 4, 5, (VE[1], VE[2]), 5)
    for (jx, jy) in ((22, 182), (66, 150), (70, 136)):                # juncos
        for d in (-2, 0, 2):
            lz.raya([(jx + d, jy), (jx + d * 1.6, jy - 8)], 140)
            lz.c_px(int(jx + d * 1.6), jy - 9, OC[0])
    sauce(lz, 104, 186, 74, 44, 8)                                    # el sauce grande, que cose el panel 1 con el 2

    # ---------------------------------------------------------------- 2. la capilla y la promesa
    # camino de tierra que baja de la puerta
    lz.c_poli([(158, 128), (172, 128), (192, 200), (136, 200)], OC[5])
    lz.raya([(158, 130), (140, 196)], 90)
    lz.raya([(172, 130), (190, 196)], 90)
    # rayos de gloria desde la cruz
    for i in range(13):
        a = -math.pi * (0.04 + 0.92 * i / 12)
        r0, r1 = 13, 30 + 9 * (i % 2)
        if i % 2 == 0:
            a2 = a + 0.09
            lz.c_poli([(165 + math.cos(a) * r0, 36 + math.sin(a) * r0), (165 + math.cos(a) * r1, 36 + math.sin(a) * r1),
                       (165 + math.cos(a2) * r1, 36 + math.sin(a2) * r1)], CA[3])
        lz.raya([(165 + math.cos(a) * r0, 36 + math.sin(a) * r0), (165 + math.cos(a) * r1, 36 + math.sin(a) * r1)], 110)
    # la nave que se va para atrás
    lz.poli([(189, 88), (212, 94), (212, 128), (189, 128)], CA[1])
    lz.poli([(186, 78), (189, 78), (214, 87), (214, 94), (189, 88)], TE[1])
    lz.c_caja(198, 104, 201, 112, AZ[0])
    # el frente
    lz.poli([(141, 128), (141, 80), (147, 78), (147, 62), (153, 62), (153, 52), (159, 45), (171, 45), (177, 52), (177, 62),
             (183, 62), (183, 78), (189, 80), (189, 128)], CA[3])
    lz.c_caja(181, 80, 189, 128, CA[1])
    lz.c_caja(141, 123, 189, 128, OC[4])                              # zócalo
    lz.raya([(141, 123), (189, 123)], 110)
    lz.raya([(141, 80), (189, 80)], 200)                              # cornisa
    lz.raya([(147, 62), (183, 62)], 140)
    for px in (144, 186):                                             # pináculos
        lz.poli([(px - 2, 79), (px, 71), (px + 2, 79)], CA[2], 200)
    m = lz.M()                                                        # el vano de la campana
    m.elip(165, 56, 5, 5).rect(160, 56, 170, 68)
    lz.sella(m, AZ[0], 255)
    lz.poli([(163, 58), (167, 58), (169, 66), (161, 66)], OC[4], 255)  # la campana
    lz.c_px(165, 67, SEP)
    lz.c_px(165, 68, OC[3])
    lz.raya([(165, 53), (165, 58)], 200)
    lz.caja(164, 30, 166, 44, OC[0], 0)                               # la cruz
    lz.caja(160, 34, 170, 36, OC[0], 0)
    m = lz.M()                                                        # la puerta
    m.elip(165, 106, 8, 8).rect(157, 106, 173, 128)
    lz.sella(m, TE[0], 255)
    lz.raya([(165, 99), (165, 128)], 200)
    lz.c_raya([(160, 108), (160, 127)], TE[1])
    lz.c_raya([(170, 108), (170, 127)], TE[1])
    lz.elip(165, 90, 3, 3, AZ[0], 255)                                # óculo
    for px in (149, 181):                                             # ventanitas
        lz.caja(px - 2, 100, px + 2, 110, AZ[0], 200)
    lz.raya([(143, 84), (143, 120)], 90)
    arbol_m(lz, 128, 128, 7, 24, b=200)
    arbol_m(lz, 206, 130, 6, 20, b=200)
    # San Antonio en su nube: hábito franciscano, el Niño en brazos, la azucena
    m = lz.M()
    m.elip(198, 62, 15, 5).elip(190, 58, 7, 5).elip(205, 57, 8, 6)
    lz.sella(m, CA[3], 140)
    lz.elip(199, 30, 7, 7, OC[5], 110)                                # aureola
    lz.poli([(194, 58), (193, 42), (196, 36), (202, 36), (205, 42), (205, 58)], OC[1], 255)   # hábito
    lz.c_raya([(196, 49), (204, 49)], CA[2])                          # el cordón
    lz.c_raya([(197, 49), (197, 56)], CA[2])
    lz.elip(199, 32, 3.4, 3.6, PIEL_M[1], 255)
    lz.c_caja(196, 28, 202, 29, OC[0])
    lz.elip(203, 42, 2.4, 2.4, PIEL_M[2], 200)                        # el Niño
    lz.caja(201, 44, 205, 48, CA[3], 200)
    lz.raya([(193, 48), (190, 36)], 200)                              # la azucena
    lz.c_caja(189, 33, 191, 35, CA[3])
    # los pobladores, de rodillas
    orante(lz, 132, 170, 1.25, (AZ[0], AZ[1], AZ[2]), "mantilla")
    orante(lz, 150, 186, 1.35, (TE[0], TE[2], TE[3]), "varon")
    orante(lz, 200, 172, 1.25, (OC[1], OC[3], OC[5]), "mantilla", flip=True)
    orante(lz, 184, 190, 1.2, (VE[0], VE[1], VE[2]), "pelo", flip=True)
    orante(lz, 168, 162, 0.95, (TE[1], CA[1], CA[2]), "pelo")         # la nena, más cerca de la puerta
    pasto(lz, 120, 198, 5, 7, (VE[1], OC[2], VE[2]), 6)
    pasto(lz, 214, 196, 4, 9, (OC[2], VE[1]), 6)

    # ---------------------------------------------------------------- 3. el pueblo que crece
    # la cuadra del fondo
    lz.caja(222, 74, 254, 110, CA[3])                                 # casa blanca
    lz.c_caja(222, 104, 254, 110, AZ[2])
    lz.raya([(222, 78), (254, 78)], 140)
    lz.caja(230, 90, 236, 110, TE[0], 255)
    lz.caja(243, 86, 250, 98, AZ[0], 255)
    for d in (2, 4, 6):
        lz.raya([(243 + d, 86), (243 + d, 98)], 200)
    lz.caja(255, 62, 296, 110, OC[4])                                 # la de la esquina, alta, ocre
    lz.c_caja(255, 104, 296, 110, OC[2])
    lz.raya([(255, 68), (296, 68)], 200)
    for px in range(258, 296, 4):                                     # balaustres del pretil
        lz.raya([(px, 63), (px, 67)], 110)
    m = lz.M()
    m.elip(275, 86, 5, 5).rect(270, 86, 280, 110)
    lz.sella(m, TE[0], 255)
    for px in (262, 289):
        lz.caja(px - 3, 80, px + 3, 96, AZ[0], 255)
        for d in (-1, 1):
            lz.raya([(px + d, 80), (px + d, 96)], 200)
        lz.raya([(px - 3, 88), (px + 3, 88)], 200)
    lz.raya([(296, 76), (301, 76)], 255)                              # farol de brazo
    lz.caja(300, 77, 303, 82, OC[6], 255)
    lz.caja(297, 76, 330, 110, TE[3])                                 # la rosada
    lz.c_caja(297, 104, 330, 110, TE[2])
    lz.raya([(297, 80), (330, 80)], 140)
    lz.caja(306, 90, 312, 110, OC[0], 255)
    lz.caja(318, 86, 325, 98, AZ[0], 255)
    lz.raya([(321, 86), (321, 98)], 200)
    lz.poli([(222, 74), (226, 70), (252, 70), (254, 74)], TE[1], 200)  # tejas
    lz.poli([(297, 76), (300, 72), (330, 72), (330, 76)], TE[1], 200)
    # la plaza
    lz.c_poli([(236, 114), (300, 113), (326, 118), (322, 142), (280, 147), (238, 144), (228, 128)], OC[5])
    lz.raya([(222, 111), (330, 113)], 110)
    arbol_m(lz, 226, 138, 9, 34, b=255)                               # cose el panel 2 con el 3
    arbol_m(lz, 322, 124, 6, 20, b=200)
    lz.caja(249, 134, 257, 137, CA[1])                                # la pirámide de la plaza
    lz.poli([(250, 134), (253, 112), (256, 134)], CA[3])
    lz.c_raya([(255, 118), (255, 133)], CA[1])
    personita(lz, 266, 136, 13, (AZ[0], TE[2]), falda=True, b=200)
    personita(lz, 273, 138, 14, (OC[0], CA[1]), sombrero=OC[0], b=200)
    personita(lz, 240, 130, 11, (TE[0], AZ[1]), falda=True, b=200)
    # la carreta de bueyes
    lz.tubo([(290, 134), (282, 133)], 1, OC[0], 0)                    # pértigo
    lz.raya([(302, 132), (280, 132)], 255)
    lz.elip(284, 131, 7, 4.5, TORDO[1], 255)                          # el buey
    lz.elip(277, 128, 3.2, 3, TORDO[1], 255)
    lz.raya([(275, 125), (273, 122)], 255)
    lz.raya([(279, 125), (281, 122)], 255)
    lz.raya([(281, 135), (281, 140)], 255)
    lz.raya([(288, 135), (288, 140)], 255)
    lz.c_elip(285, 133, 5, 2, TORDO[0])
    lz.caja(300, 124, 322, 133, OC[1], 255)                           # la caja
    m = lz.M()
    m.elip(311, 122, 12, 10).rect(299, 122, 323, 125)
    m.d.rectangle([296, 126, 326, 140], fill=0)
    lz.sella(m, CA[2], 255)                                           # el toldo de cuero
    for px in (305, 311, 317):
        lz.raya([(px, 113), (px, 125)], 90)
    for wx in (306,):                                                 # la rueda enorme
        lz.elip(wx + 6, 134, 9, 9, OC[3], 255)
        lz.elip(wx + 6, 134, 6.4, 6.4, OC[5], 200)
        for i in range(8):
            a = math.pi * i / 4
            lz.raya([(wx + 6, 134), (wx + 6 + math.cos(a) * 8, 134 + math.sin(a) * 8)], 200)
        lz.elip(wx + 6, 134, 1.6, 1.6, OC[0], 0)
    # el Puente Viejo
    lz.poli([(226, 180), (326, 180), (333, 190), (331, 200), (214, 200), (218, 190)], AZ[1], 140)
    puente_viejo(lz, 224, 328, 150, 182, (TE[1], TE[2], TE[4]), (AZ[0], AZ[1]), lomo=9)
    lz.raya([(224, 182), (328, 182)], 140)
    for (xa, ya, xb) in ((232, 188, 252), (262, 192, 290), (298, 187, 320), (240, 196, 262), (296, 197, 318)):
        lz.raya([(xa, ya), (xb, ya)], 110)
        lz.c_raya([(xa + 2, ya + 1), (xb - 3, ya + 1)], AZ[2])
    for ax in (245, 276, 307):                                        # el reflejo de los arcos
        lz.c_caja(ax - 7, 184, ax + 7, 185, AZ[0])
        lz.c_caja(ax - 4, 187, ax + 4, 187, AZ[0])
    lz.c_caja(258, 184, 262, 186, TE[3])
    lz.c_caja(290, 184, 294, 186, TE[3])

    # ---------------------------------------------------------------- 4. los gauchos y la tradición
    lz.elip(392, 76, 36, 36, OC[6], 140)                              # el sol grande del atardecer
    lz.c_elip(392, 76, 29, 29, CA[3])
    lz.raya([(392 + math.cos(a / 10) * 32.5, 76 + math.sin(a / 10) * 32.5) for a in range(-34, -4)], 110)
    lz.bandas((330, 110, MW - 1, 132), suelo, 22, f_suelo, amp=0.8, esc=16)
    lz.raya([(x, horizonte(x)) for x in range(330, MW, 4)] + [(MW - 1, horizonte(MW - 1))], 140)
    lz.poli([(336, 127), (338, 112), (341, 121), (344, 108), (347, 126)], VE[0], 200)   # cardos y un ombú lejos
    m = lz.M()
    m.elip(430, 108, 9, 6).elip(424, 112, 6, 5).rect(428, 112, 431, 122)
    lz.sella(m, VE[0], 200)
    lz.c_elip(390, 163, 44, 5, OC[2])                                 # la sombra en el suelo
    T = caballo(lz, 390, 118, 1.1, ALAZAN, "paso")
    lz.poli([T((-14, -9)), T((13, -9)), T((14, 1)), T((-12, 2))], TE[0], 255)           # el recado, con su jerga
    lz.c_raya([T((-12, -1)), T((13, -2))], OC[4])
    lz.raya([T((-2, 2)), T((-4, 14))], 200)                           # estribera
    gaucho(lz, T, 1.1, (TE[0], TE[2], TE[3]))
    lz.raya([T((-27, -28)), T((-36, -22))], 140)                      # la rienda a la boca
    lz.raya([T((-27, -31)), T((-34, -24))], 110)                      # bozal
    # adelante: el mate, la pava y la guitarra
    lz.c_elip(352, 190, 13, 3, OC[2])
    mate(lz, 350, 190, 1.0)
    lz.elip(368, 186, 6, 5, AZ[0], 255)                               # la pava tiznada
    lz.raya([(363, 182), (359, 178)], 255)
    lz.raya([(366, 180), (369, 177), (372, 180)], 255)
    lz.c_px(366, 184, AZ[2])
    lz.c_elip(416, 191, 20, 4, OC[2])
    guitarra(lz, 420, 182, 1.0, ang=-2.55)
    pasto(lz, 338, 198, 4, 12, (VE[1], OC[2], VE[2]), 6)
    pasto(lz, 384, 197, 5, 13, (OC[2], VE[1], OC[1]), 6)
    pasto(lz, 434, 170, 3, 14, (VE[1], OC[2]), 6)
    for (bx, by) in ((346, 40), (356, 34), (432, 30)):                # teros volando
        lz.raya([(bx - 3, by - 1), (bx, by + 1), (bx + 3, by - 2)], 200)
    return lz


PAJA_M = tn("#a8843a", "#d0b05a", "#ecd488")


# ----------------------------------------------------------------------------- los óleos
OW, OH = 144, 104                # la tela; con el marco de 8 queda en 160x120
CAL_O = tn("#c9bda6", "#ebe1cb", "#fcf7e8")
ROSA_P = tn("#b8604e", "#d88a70", "#f0b89c")                           # el rosado del Puente Viejo
AGUA_O = tn("#3c6466", "#5a8a82", "#86aa96", "#b6c8a6")
VERDE_O = tn("#2e4a30", "#4a6c3a", "#74903e", "#a4b452", "#d0d070")
MARCO_MAD = tn("#3e2416", "#6a4026", "#8e5c34", "#b48048", "#d4a868")
MARCO_NEG = tn("#120e10", "#241c1e", "#342a2c", "#52443e", "#d8b050")
MARCO_ORO = tn("#5a3e16", "#8e6a24", "#b8923a", "#dcbc5c", "#f6e49a")


def halo(lz, cx, cy, r, col, f=0.6):
    """Resplandor de un farol: mezcla el color en dos anillos planos."""
    a = np.array(lz.col).astype(float)
    yy, xx = np.mgrid[0:lz.h, 0:lz.w]
    d = np.hypot(xx - cx, yy - cy) / r
    for lim, ff in ((1.0, f * 0.3), (0.62, f * 0.4), (0.3, f * 0.5)):
        mk = d < lim
        a[mk, :3] = a[mk, :3] * (1 - ff) + np.array(col[:3]) * ff
    lz.col = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    lz.dc = ImageDraw.Draw(lz.col)


def nube(lz, cx, cy, rx, col, som, b=0):
    m = lz.M()
    m.elip(cx, cy, rx, rx * 0.26).elip(cx - rx * 0.4, cy - rx * 0.18, rx * 0.42, rx * 0.28)
    m.elip(cx + rx * 0.22, cy - rx * 0.25, rx * 0.45, rx * 0.32)
    lz.sella(m, col, b)
    lz.c_elip(cx + rx * 0.1, cy + rx * 0.14, rx * 0.7, rx * 0.1, som)


def parroquia(lz, cx, yb, s, b=255, cal=CAL_O, cupula=None, puerta=None):
    """La parroquia de San Antonio de Padua: frente con frontis, tres puertas y la torre con su cúpula."""
    cupula = cupula or tn("#4e5e7c", "#6e82a0", "#a0b4c8")
    puerta = puerta or c("#5a3420")

    def X(u):
        return cx + u * s

    def Y(v):
        return yb - v * s

    g = max(1, int(round(2 * s)))
    lz.caja(X(-10), Y(84), X(10), Y(44), cal[1], b)                    # la torre
    lz.c_caja(X(5), Y(84), X(10), Y(44), cal[0])
    m = lz.M()
    m.elip(X(0), Y(72), 4 * s, 4 * s).rect(X(-4), Y(72), X(4), Y(63))
    lz.sella(m, cupula[0], b and 200)
    lz.c_caja(X(-1), Y(69), X(0), Y(66), c("#e8c050"))                 # la campana
    lz.c_caja(X(-12), Y(87), X(12), Y(84), cal[2])
    lz.raya([(X(-12), Y(84)), (X(12), Y(84))], b and 200)
    m = lz.M().elip(X(0), Y(87), 9 * s, 11 * s)
    m.d.rectangle([0, Y(87) + 1, lz.w, lz.h], fill=0)
    lz.sella(m, cupula[1], b)
    lz.c_elip(X(-3), Y(92), 3 * s, 4 * s, cupula[2])
    lz.caja(X(-2), Y(102), X(1), Y(97), cal[1], b and 200)             # linterna
    lz.c_caja(X(-0.5), Y(110), X(-0.5) + g - 1, Y(102), SEP)           # la cruz
    lz.c_caja(X(-3), Y(107), X(2) + g - 1, Y(107) + g - 1, SEP)
    lz.caja(X(-36), Y(42), X(36), yb, cal[1], b)                       # el cuerpo
    lz.c_caja(X(22), Y(42), X(36), yb, cal[0])
    for u in (-35, -21, -9, 7, 19, 33):                                # pilastras
        lz.c_caja(X(u), Y(42), X(u) + g - 1, yb, cal[2])
        lz.c_caja(X(u) + g, Y(42), X(u) + g, yb, cal[0])
    lz.poli([(X(-32), Y(45)), (X(0), Y(60)), (X(32), Y(45))], cal[1], b)   # frontis
    lz.c_poli([(X(4), Y(57)), (X(30), Y(45)), (X(10), Y(45))], cal[0])
    lz.elip(X(0), Y(50), 2.6 * s, 2.6 * s, cupula[0], b and 200)
    lz.caja(X(-38), Y(45), X(38), Y(42), cal[2], b and 200)            # cornisa
    for u in (-36, 36):                                                # copones de las esquinas
        lz.caja(X(u) - g, Y(50), X(u) + g - 1, Y(45), cal[2], b and 200)
    for (u, r, v) in ((0, 6, 20), (-24, 4, 15), (24, 4, 15)):          # las tres puertas
        m = lz.M()
        m.elip(X(u), Y(v), r * s, r * s).rect(X(u - r), Y(v), X(u + r), yb)
        lz.sella(m, puerta, b)
        lz.c_caja(X(u), Y(v + r - 1), X(u), yb, SEP)
    for u in (-24, 24):                                                # ventanas altas
        m = lz.M()
        m.elip(X(u), Y(33), 2.6 * s, 2.6 * s).rect(X(u - 2.6), Y(33), X(u + 2.6), Y(27))
        lz.sella(m, cupula[0], b and 200)
    lz.c_caja(X(-36), Y(3), X(36), yb, cal[0])                         # escalinata
    lz.raya([(X(-36), Y(3)), (X(36), Y(3))], b and 140)


def copa_o(lz, cx, cy, rx, ry, ton, sem):
    """Fronda al óleo: bollos superpuestos de oscuro a claro."""
    m = lz.M()
    for i in range(7):
        m.elip(cx + ((hsh(i, sem, 1) % 100) / 50 - 1) * rx * 0.6, cy + ((hsh(i, sem, 2) % 100) / 50 - 1) * ry * 0.5,
               rx * 0.55, ry * 0.6)
    lz.sella(m, ton[0], 0)
    for i in range(9):
        k = 1 + i % 3
        lz.c_elip(cx - rx * 0.25 + ((hsh(i, sem, 3) % 100) / 50 - 1) * rx * 0.6,
                  cy - ry * 0.25 + ((hsh(i, sem, 4) % 100) / 50 - 1) * ry * 0.5, rx * (0.36 - 0.07 * k), ry * (0.3 - 0.05 * k), ton[k])


def obra_iglesia():
    lz = Lienzo(OW, OH, c("#9cc0dc"))
    lz.bandas((0, 0, OW - 1, 90), tn("#4e86bc", "#6a9ccc", "#88b4d8", "#a8c8e0", "#c8dce6", "#e6ece0"), 31, amp=0.8, esc=12)
    nube(lz, 28, 22, 22, c("#fdf8ea"), c("#d2d6dc"))
    nube(lz, 118, 34, 18, c("#fdf8ea"), c("#d2d6dc"))
    nube(lz, 100, 12, 12, c("#f2f0e6"), c("#c4ccd8"))
    lz.bandas((0, 86, OW - 1, OH - 1), tn("#e2c890", "#d8b878", "#c8a468", "#b48c58"), 32, amp=0.7, esc=10)
    copa_o(lz, 14, 66, 20, 22, VERDE_O, 1)
    copa_o(lz, 132, 62, 18, 24, VERDE_O, 2)
    lz.c_caja(12, 80, 14, 92, c("#4a3020"))
    lz.c_caja(130, 78, 132, 92, c("#4a3020"))
    lz.c_poli([(72, 92), (144, 92), (144, 100), (96, 100)], c("#9a8478"))          # la sombra larga del frente
    parroquia(lz, 72, 92, 0.8, b=140)
    lz.c_poli([(64, 92), (80, 92), (92, 104), (52, 104)], c("#f0dca8"))            # el camino de la plaza
    copa_o(lz, 4, 92, 12, 9, VERDE_O[1:], 5)
    copa_o(lz, 140, 94, 12, 8, VERDE_O[1:], 6)
    personita(lz, 108, 99, 11, (c("#2e3a5a"), c("#a83a30")), falda=True, b=0)
    personita(lz, 114, 100, 12, (c("#3a2a20"), c("#e8dcc0")), sombrero=c("#2a1c14"), b=0)
    lz.c_raya([(108, 99), (116, 102)], c("#8a7468"))
    for i, (px, py) in enumerate(((34, 30), (40, 27), (52, 44))):                  # palomas
        lz.c_raya([(px - 2, py), (px, py + 1), (px + 2, py - 1)], c("#f8f4ec"))
    return lz


def obra_calle():
    lz = Lienzo(OW, OH, c("#f8b85c"))
    vx, vy = 88, 60
    lz.bandas((0, 0, OW - 1, 66), tn("#4e4478", "#7a5488", "#b0627e", "#dc7860", "#f09a50", "#f8bc5a", "#fde29a"), 41,
              fn=lambda x, y: (y / 64) ** 0.8, amp=0.8, esc=12)
    nube(lz, 40, 20, 20, c("#e88868"), c("#9a5a84"))
    nube(lz, 112, 14, 16, c("#f0a060"), c("#b0627e"))
    nube(lz, 96, 38, 14, c("#fcd078"), c("#f09a50"))
    lz.c_elip(90, 56, 11, 9, c("#fee8a8"))
    lz.c_elip(90, 57, 6, 6, c("#fffbe0"))                                          # el sol, al fondo de la calle
    copa_o(lz, 80, 54, 7, 9, tn("#3a2c44", "#56385a", "#7a4a5a", "#a8624e"), 3)
    lz.c_caja(96, 44, 99, 62, c("#4a3454"))                                        # la torre de la iglesia, lejos
    lz.c_poli([(95, 44), (97.5, 38), (100, 44)], c("#4a3454"))

    def izq(x, v):
        return 98 - 38 * x / vx + ((6 + 54 * x / vx) - (98 - 38 * x / vx)) * v

    def der(x, v):
        t = (OW - x) / (OW - vx)
        return 96 - 36 * t + ((12 + 48 * t) - (96 - 36 * t)) * v

    def tramo(f, xa, xb, v0, v1, col, b=0):
        lz.poli([(xa, f(xa, v0)), (xb, f(xb, v0)), (xb, f(xb, v1)), (xa, f(xa, v1))], col, b)

    # vereda en sombra (izquierda): cal azulada, ocre apagado, rosa viejo
    casas_i = [(0, 30, tn("#6e6a94", "#8e8cb0", "#b4b0c8"), 0.92), (30, 52, tn("#7a5a5a", "#a07868", "#c49a78"), 1.0),
               (52, 66, tn("#7a4e66", "#a06a78", "#c08c90"), 0.86), (66, 77, tn("#5a4a6e", "#7a6688", "#9a86a0"), 0.95)]
    for (xa, xb, ton, alto) in casas_i:
        tramo(izq, xa, xb, 0, alto, ton[1], 110)
        tramo(izq, xa, xb, alto - 0.06, alto, ton[2])
        tramo(izq, xa, xb, 0, 0.1, ton[0])
        w = xb - xa
        tramo(izq, xa + w * 0.18, xa + w * 0.4, 0.02, 0.56, c("#3a2434"), 110)     # puerta
        tramo(izq, xa + w * 0.58, xa + w * 0.84, 0.26, 0.62, c("#2e2a4a"), 110)    # ventana con reja
        for k in (0.66, 0.74):
            lz.c_raya([(xa + w * k, izq(xa + w * k, 0.26)), (xa + w * k, izq(xa + w * k, 0.62))], ton[0])
    # vereda al sol (derecha): amarillo, blanco tibio, terracota
    casas_d = [(OW, 120, tn("#c8783a", "#f0b050", "#fcd880"), 0.9), (120, 106, tn("#d09a70", "#f6d4a0", "#fff0cc"), 1.0),
               (106, 98, tn("#a8482e", "#d8703e", "#f09a5a"), 0.86)]
    for (xa, xb, ton, alto) in casas_d:
        tramo(der, xa, xb, 0, alto, ton[1], 110)
        tramo(der, xa, xb, alto - 0.06, alto, ton[2])
        tramo(der, xa, xb, 0, 0.1, ton[0])
        w = xb - xa
        tramo(der, xa + w * 0.2, xa + w * 0.42, 0.02, 0.56, c("#5a2c1e"), 110)
        tramo(der, xa + w * 0.6, xa + w * 0.86, 0.26, 0.62, c("#4a3a5a"), 110)
        for k in (0.68, 0.77):
            lz.c_raya([(xa + w * k, der(xa + w * k, 0.26)), (xa + w * k, der(xa + w * k, 0.62))], ton[0])
    # el empedrado, con el reflejo del sol en el medio
    lz.poli([(12, 104), (80, 65), (97, 65), (138, 104)], c("#7a5a6a"), 0)
    lz.c_poli([(0, 98), (77, 64), (80, 65), (12, 104), (0, 104)], c("#9a8098"))    # veredas
    lz.c_poli([(97, 65), (99, 64), (144, 96), (144, 104), (138, 104)], c("#d8a070"))
    for i in range(34):
        y = 67 + i * 1.1 + (i * i) * 0.012
        if y > 103:
            break
        an = (y - 62) * 0.55
        cxm = 88 + (y - 64) * 0.06
        for j in range(3):
            xx = cxm + ((hsh(i, j, 4) % 100) / 50 - 1) * an
            largo = 1 + (y - 64) * 0.12
            lz.c_raya([(xx - largo, y), (xx + largo, y)], (c("#fcd078"), c("#f09a50"), c("#c8705a"))[(i + j) % 3])
        for j in range(4):
            xx = cxm + ((hsh(i, j, 7) % 100) / 50 - 1) * (y - 62) * 1.25
            lz.c_raya([(xx, y), (xx + 1 + (y - 64) * 0.08, y)], (c("#5a4458"), c("#96707a"))[j % 2])
    personita(lz, 74, 78, 9, (c("#2e2238"), c("#3a2a44")), sombrero=c("#2e2238"), b=0)   # un paisano que vuelve
    lz.c_raya([(74, 78), (62, 84)], c("#4a3850"))
    # el farol de brazo, prendido
    halo(lz, 37, 39, 22, c("#ffd070"), 0.75)
    lz.raya([(22, 30), (37, 30)], 255)
    lz.raya([(22, 36), (28, 30)], 255)
    lz.raya([(37, 30), (37, 33)], 255)
    lz.poli([(33, 35), (37, 32), (41, 35)], c("#1e161e"), 255)
    lz.caja(34, 36, 40, 44, c("#fff2a8"), 255)
    lz.c_caja(36, 38, 38, 42, c("#ffffff"))
    lz.raya([(37, 36), (37, 44)], 110)
    lz.caja(35, 45, 39, 46, c("#1e161e"), 255)
    halo(lz, 113, 46, 9, c("#ffd070"), 0.6)                                        # y otro más lejos, enfrente
    lz.raya([(116, 42), (112, 42), (112, 44)], 255)
    lz.caja(111, 45, 113, 48, c("#fff2a8"), 255)
    return lz


def obra_jinete():
    lz = Lienzo(OW, OH, c("#d6dcc8"))
    hz = 72
    lz.bandas((0, 0, OW - 1, hz), tn("#5e8cb8", "#7ea4c4", "#a4bccc", "#ccd6c8", "#ecdcb0", "#f6cc90"), 51, amp=0.8, esc=12)
    nube(lz, 30, 24, 26, c("#fbeed8"), c("#e0b49a"))
    nube(lz, 104, 16, 24, c("#fbeed8"), c("#e0b49a"))
    nube(lz, 126, 44, 18, c("#f8dcb8"), c("#d8a088"))
    nube(lz, 62, 50, 16, c("#f8e4c4"), c("#dcae98"))
    lz.bandas((0, hz, OW - 1, OH - 1), tn("#c4b45c", "#aaa850", "#8e9a48", "#76883e", "#5e7436", "#4a5e30"), 52, amp=0.9, esc=10)
    lz.c_raya([(0, hz), (OW, hz)], c("#7a8a5a"))
    copa_o(lz, 18, 66, 9, 6, VERDE_O, 7)                                           # un ombú y un molino, lejos
    lz.c_caja(17, 69, 19, 73, c("#3e2c20"))
    lz.c_raya([(126, 72), (126, 60)], c("#5a5a62"))
    lz.c_raya([(123, 58), (129, 62)], c("#e8e8e8"))
    lz.c_raya([(129, 58), (123, 62)], c("#e8e8e8"))
    for (dx, dy, r) in ((112, 82, 8), (124, 78, 7), (134, 84, 6), (104, 86, 5)):   # la polvareda
        lz.c_elip(dx, dy, r, r * 0.6, c("#e6d6a0"))
        lz.c_elip(dx - 1, dy - 2, r * 0.6, r * 0.35, c("#f6ecc8"))
    lz.c_elip(72, 87, 36, 3, c("#3e4e2c"))                                         # la sombra
    T = caballo(lz, 74, 62, 1.0, ZAINO, "galope", b=140)
    lz.poli([T((-12, -10)), T((12, -10)), T((13, -1)), T((-10, 0))], c("#2a2a40"), 140)
    gaucho(lz, T, 1.0, tn("#7a1e22", "#c0342c", "#e8604a"), galope=True, b=140, boina=c("#1e1a22"))
    lz.tubo([T((2, -30)), T((14, -38)), T((22, -34))], 2, tn("#7a1e22", "#c0342c", "#e8604a")[2], 140)   # el brazo del rebenque
    lz.raya([T((22, -34)), T((30, -26))], 200)
    for i in range(26):                                                            # pasto en pinceladas
        px = (hsh(i, 5, 3) % OW)
        py = 80 + (hsh(i, 6, 3) % 24)
        lz.c_raya([(px, py), (px + 2, py - 3 - (py - 78) // 6)], (c("#d8cc70"), c("#3a4e2a"), c("#a8b458"))[i % 3])
    for i in range(7):
        lz.c_px(8 + i * 21, 96 + (i * 5) % 7, c("#e85a4a") if i % 2 else c("#f6f0d0"))   # florcitas
    return lz


def obra_puente():
    lz = Lienzo(OW, OH, c("#b4cfd8"))
    lz.bandas((0, 0, OW - 1, 60), tn("#7aa6c8", "#98bcd2", "#b8d0d8", "#d8e2d4", "#f0ecd0"), 61, amp=0.8, esc=12)
    nube(lz, 44, 16, 22, c("#fdf8ea"), c("#d0d8d8"))
    nube(lz, 112, 24, 18, c("#fdf8ea"), c("#d0d8d8"))
    for (cx, cy, rx, ry, s_) in ((20, 46, 24, 18, 1), (60, 50, 20, 12, 2), (98, 48, 22, 14, 3), (134, 44, 20, 18, 4)):
        copa_o(lz, cx, cy, rx, ry, VERDE_O, s_)                                    # el monte de la otra orilla
    lz.bandas((0, 66, OW - 1, OH - 1), [AGUA_O[1], AGUA_O[2], AGUA_O[1], AGUA_O[2], AGUA_O[3], AGUA_O[1], AGUA_O[0]], 62, amp=0.9, esc=8)
    lz.c_poli([(0, 60), (30, 62), (30, 70), (0, 72)], VERDE_O[2])                  # barrancas
    lz.c_poli([(118, 62), (144, 60), (144, 72), (118, 70)], VERDE_O[2])
    puente_viejo(lz, 24, 124, 44, 70, ROSA_P, (c("#2c4a50"), AGUA_O[0]), b=140, lomo=9)
    for i in range(24):                                                            # el reflejo rosado, cortado por la corriente
        y = 71 + i
        if i % 3 == 2:
            continue
        for (xa, xb) in ((26, 34), (57, 62), (87, 92), (114, 122)):
            d = (hsh(i, xa, 2) % 3) - 1
            if i < 14 or (hsh(i, xa, 3) % 3):
                lz.c_raya([(xa + d, y), (xb + d - i // 6, y)], ROSA_P[1] if i < 9 else ROSA_P[0])
    for (ax, r) in ((45, 10), (74, 13), (103, 10)):
        for i in range(0, 12, 2):
            ww = r * math.sqrt(max(0.0, 1 - (i / 12) ** 2))
            lz.c_raya([(ax - ww, 72 + i), (ax + ww, 72 + i)], c("#2c4a50"))
    for i in range(16):                                                            # brillos del agua
        px, py = hsh(i, 1, 9) % OW, 74 + hsh(i, 2, 9) % 28
        lz.c_raya([(px, py), (px + 4 + i % 4, py)], c("#dce8cc") if i % 2 else AGUA_O[3])
    sauce(lz, 10, 100, 78, 46, 4, ton=VERDE_O[1:], b=140)
    sauce(lz, 136, 92, 62, 36, 6, ton=VERDE_O[1:], b=140)
    lz.c_poli([(0, 92), (26, 96), (40, 104), (0, 104)], VERDE_O[1])                # la orilla de acá
    lz.c_poli([(0, 95), (20, 98), (30, 104), (0, 104)], VERDE_O[2])
    for i in range(8):
        px = 2 + i * 5
        lz.c_raya([(px, 98 + i % 3), (px + (i % 3) - 1, 91 + i % 4)], VERDE_O[3 + i % 2])
    lz.c_raya([(92, 90), (96, 90)], c("#fffdf4"))                                  # una garza
    lz.c_raya([(96, 90), (97, 85)], c("#fffdf4"))
    lz.c_px(98, 85, c("#e8b040"))
    lz.c_raya([(94, 91), (94, 94)], c("#3a3a3a"))
    return lz


def oleo(lz, sem):
    im = pincelada(lz.col, sem, fuerza=11, corr=1, largo=5)
    im = con_linea(im, lz.lin, col=c("#2a1c1c"), f_suave=0.42, f_fuerte=0.8)
    a = np.array(im).astype(float)                                                  # un barniz tibio
    a[:, :, :3] = a[:, :, :3] * 0.96 + np.array([255, 226, 170]) * 0.04
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def enmarcar(pint, ton, g=8, filete=None):
    """Marco con moldura: canto, bisel de luz y sombra, cuerpo veteado, filete y sombra sobre la tela."""
    w, h = pint.width + 2 * g, pint.height + 2 * g
    im = Image.new("RGBA", (w, h), ton[2])
    for i in range(g):
        if i == 0:
            arr, aba = ton[0], ton[0]
        elif i <= max(1, g // 4):
            arr, aba = ton[3], ton[1]
        elif i >= g - 1:
            arr, aba = ton[0], ton[0]
        elif i == g - 2:
            arr, aba = filete or ton[1], filete or ton[3]
        else:
            arr, aba = ton[2], ton[2]
        d = ImageDraw.Draw(im)
        d.line([(i, i), (w - 1 - i, i)], fill=arr)
        d.line([(i, i), (i, h - 1 - i)], fill=arr)
        d.line([(i, h - 1 - i), (w - 1 - i, h - 1 - i)], fill=aba)
        d.line([(w - 1 - i, i), (w - 1 - i, h - 1 - i)], fill=aba)
    if g >= 6:
        for i in range(w * h // 60):                                               # veta
            x, y = hsh(i, 1, w) % w, hsh(i, 2, h) % h
            if min(x, y, w - 1 - x, h - 1 - y) in range(g // 4 + 1, g - 2):
                horiz = min(y, h - 1 - y) < min(x, w - 1 - x)
                for k in range(3 + i % 4):
                    P(im, x + (k if horiz else 0), y + (0 if horiz else k), ton[1] if i % 2 else ton[3])
        for i in range(g):                                                         # ingletes
            for (x, y) in ((i, i), (w - 1 - i, i), (i, h - 1 - i), (w - 1 - i, h - 1 - i)):
                P(im, x, y, ton[0] if i in (0, g - 1) else ton[1])
    im.alpha_composite(pint, (g, g))
    return im


def achicar(im, w, h, colores=24):
    """Versión chica de una pintura: se promedia y se vuelve a pocos colores para que siga siendo pixel art."""
    ch = im.convert("RGB").resize((w, h), Image.LANCZOS)
    ch = ch.quantize(colors=colores, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    return ch


OBRAS = {"iglesia": (obra_iglesia, MARCO_ORO, None, 71), "calle": (obra_calle, MARCO_MAD, None, 72),
         "jinete": (obra_jinete, MARCO_NEG, MARCO_NEG[4], 73), "puente": (obra_puente, MARCO_MAD, MARCO_ORO[3], 74)}


# ----------------------------------------------------------------------------- las baldosas pintadas
COB = tn("#1e3470", "#2e50a0", "#5a84cc", "#a8c4ec")                   # azul cobalto de mayólica
ESMALTE = tn("#d2c4a2", "#eadfc2", "#f6eeda", "#fffaf0")
AM_B = tn("#c88a1e", "#f0bc3a", "#fbe07c")
VE_B = tn("#2e6a3a", "#4c9a4a", "#8cc864")
RO_B = tn("#8a1e24", "#d03030", "#f0685a")


def b_caballo(lz):
    lz.c_elip(50, 14, 6, 6, AM_B[2])
    lz.elip(50, 14, 4, 4, AM_B[1], 140)
    lz.poli([(8, 50), (20, 47), (44, 48), (57, 50), (57, 56), (8, 56)], VE_B[1], 200)
    T = caballo(lz, 34, 30, 0.52, ALAZAN, "parado")
    lz.raya([T((-27, -31)), T((-34, -24))], 140)
    pasto(lz, 14, 50, 3, 2, (VE_B[0], VE_B[2]), 5, b=0)
    pasto(lz, 52, 50, 3, 3, (VE_B[0], VE_B[2]), 5, b=0)


def b_mate(lz):
    lz.c_elip(32, 51, 17, 4, COB[3])
    mate(lz, 30, 52, 1.7)
    lz.poli([(46, 40), (52, 36), (51, 43)], VE_B[1], 200)              # unas hojitas de yerba
    lz.poli([(48, 46), (55, 45), (51, 50)], VE_B[2], 200)
    for (vx, vy) in ((42, 14), (45, 10), (41, 7)):                     # el vaporcito
        lz.punto(vx, vy, 200)
        lz.c_px(vx, vy, COB[2])


def b_iglesia(lz):
    lz.c_elip(16, 16, 7, 3, COB[3])
    lz.c_elip(50, 22, 6, 3, COB[3])
    lz.poli([(8, 54), (56, 54), (56, 57), (8, 57)], VE_B[1], 200)
    parroquia(lz, 32, 54, 0.42, cal=tn("#d8cfb8", "#fbf6e6", "#ffffff"), cupula=COB)
    lz.elip(12, 48, 4, 5, VE_B[1], 200)
    lz.elip(52, 48, 4, 5, VE_B[1], 200)


def b_gaucho(lz):
    lz.poli([(12, 57), (16, 44), (26, 39), (38, 39), (48, 44), (52, 57)], RO_B[1], 255)       # poncho
    lz.c_poli([(14, 50), (50, 50), (51, 53), (13, 53)], COB[0])
    lz.c_poli([(40, 40), (48, 44), (52, 57), (44, 57)], RO_B[0])
    lz.poli([(26, 39), (38, 39), (32, 47)], ESMALTE[3], 255)                                  # pañuelo
    lz.caja(28, 33, 36, 40, PIEL_M[0], 255)                                                   # cuello
    lz.elip(32, 26, 9, 10, PIEL_M[1], 255)
    lz.c_elip(36, 28, 4, 7, PIEL_M[0])
    lz.poli([(26, 30), (32, 28), (38, 30), (37, 32), (32, 30), (27, 32)], SEP, 0)             # bigote
    lz.c_px(28, 24, SEP)
    lz.c_px(35, 24, SEP)
    lz.raya([(26, 22), (30, 22)], 255)
    lz.raya([(33, 22), (37, 22)], 255)
    lz.c_px(32, 27, PIEL_M[0])
    m = lz.M()                                                                                # la boina
    m.elip(31, 15, 13, 5).elip(27, 13, 9, 5)
    lz.sella(m, COB[0], 255)
    lz.c_elip(27, 12, 5, 2, COB[1])
    lz.c_caja(30, 8, 31, 9, COB[0])


def b_hornero(lz):
    lz.tubo([(8, 52), (26, 48), (56, 50)], 4, OC[1], 255)                                     # la rama
    lz.c_raya([(10, 51), (54, 49)], OC[2])
    lz.poli([(40, 47), (46, 40), (48, 46)], VE_B[1], 200)
    lz.poli([(8, 49), (4, 43), (12, 46)], VE_B[2], 200)
    lz.elip(26, 34, 15, 13, c("#a87048"), 255)                                                # el nido de barro
    lz.c_elip(22, 29, 8, 6, c("#c89060"))
    lz.c_elip(30, 41, 9, 4, c("#8a5636"))
    m = lz.M()
    m.elip(30, 36, 5, 6).rect(25, 36, 35, 44)
    lz.sella(m, SEP, 200)                                                                     # la puerta
    for (hx, hy) in ((16, 36), (20, 42), (36, 28), (14, 30)):
        lz.raya([(hx, hy), (hx + 3, hy)], 110)
    lz.elip(46, 22, 6, 4.5, c("#b0642e"), 255)                                                # el hornero, arriba del nido
    lz.c_elip(45, 24, 4, 2, c("#e8c8a0"))
    lz.elip(51, 18, 3, 3, c("#b0642e"), 255)
    lz.poli([(53, 17), (58, 18), (53, 19)], OC[0], 200)
    lz.poli([(40, 21), (34, 17), (41, 24)], c("#8a3e1e"), 255)                                # la cola levantada
    lz.c_px(52, 17, SEP)
    lz.raya([(45, 26), (44, 29)], 255)
    lz.raya([(48, 26), (48, 29)], 255)


def b_ceibo(lz):
    lz.tubo([(10, 56), (22, 40), (34, 22), (52, 10)], 2, OC[1], 255)                          # la rama
    for (hx, hy, a) in ((14, 44, 2.6), (40, 28, 0.4), (26, 24, 3.6), (48, 20, 1.0), (20, 54, 0.2)):   # hojas
        lz.poli([(hx, hy), (hx + math.cos(a) * 6 - math.sin(a) * 3, hy + math.sin(a) * 6 + math.cos(a) * 3),
                 (hx + math.cos(a) * 12, hy + math.sin(a) * 12),
                 (hx + math.cos(a) * 6 + math.sin(a) * 3, hy + math.sin(a) * 6 - math.cos(a) * 3)], VE_B[1], 255)
        lz.c_raya([(hx + 1, hy), (hx + math.cos(a) * 10, hy + math.sin(a) * 10)], VE_B[2])
    for i, (fx, fy, a) in enumerate(((26, 36, 2.0), (34, 42, 1.2), (42, 36, 0.5), (32, 30, 2.6), (44, 46, 1.5), (22, 28, 3.2), (50, 28, 0.2))):
        ca, sa = math.cos(a), math.sin(a)                                                     # las flores: quilla curva y estandarte
        lz.poli([(fx, fy), (fx + ca * 4 - sa * 4, fy + sa * 4 + ca * 4), (fx + ca * 11 - sa * 2, fy + sa * 11 + ca * 2),
                 (fx + ca * 9 + sa * 2, fy + sa * 9 - ca * 2), (fx + ca * 3 + sa * 2, fy + sa * 3 - ca * 2)], RO_B[1], 255)
        lz.c_raya([(fx + ca * 3, fy + sa * 3), (fx + ca * 8 - sa, fy + sa * 8 + ca)], RO_B[2])
        lz.c_px(fx, fy, RO_B[0])


def b_guitarra(lz):
    lz.poli([(8, 54), (56, 54), (56, 57), (8, 57)], COB[3], 0)
    guitarra(lz, 24, 40, 1.05, ang=-0.82, ton=(AM_B[0], AM_B[1], AM_B[2]))
    for (nx, ny) in ((14, 16), (22, 10)):                                                     # unas corcheas
        lz.elip(nx, ny + 6, 2.2, 1.8, COB[0], 0)
        lz.c_raya([(nx + 2, ny + 6), (nx + 2, ny - 2)], COB[0])
        lz.c_raya([(nx + 2, ny - 2), (nx + 5, ny)], COB[0])
    lz.poli([(46, 44), (52, 46), (48, 51)], RO_B[1], 200)                                     # un clavel
    lz.raya([(48, 51), (46, 56)], 200, VE_B[0])


def b_puente(lz):
    lz.c_elip(46, 14, 6, 6, AM_B[2])
    lz.elip(46, 14, 4, 4, AM_B[1], 140)
    lz.c_elip(20, 16, 8, 3, COB[3])
    lz.poli([(7, 44), (57, 44), (57, 57), (7, 57)], COB[2], 200)
    puente_viejo(lz, 9, 55, 28, 44, ROSA_P, (COB[0], COB[1]), lomo=5)
    for (xa, ya, xb) in ((12, 49, 24), (30, 52, 46), (40, 47, 52), (14, 54, 28)):
        lz.c_raya([(xa, ya), (xb, ya)], COB[3])
    for (sx, k) in ((10, 1), (54, -1)):                                                       # mechones de sauce
        for i in range(4):
            lz.c_raya([(sx + k * i * 2, 16 + i), (sx + k * i * 2 - k, 30 - i * 2)], VE_B[1 + i % 2])
        lz.raya([(sx, 16), (sx - k, 30)], 140)


BALDOSAS = [("caballo", b_caballo), ("mate", b_mate), ("iglesia", b_iglesia), ("gaucho", b_gaucho),
            ("hornero", b_hornero), ("ceibo", b_ceibo), ("guitarra", b_guitarra), ("puente", b_puente)]


def baldosa(i):
    """Baldosa de 64x64: esmalte crema, guarda azul, el dibujito, el borde gastado y tierra en la junta."""
    nombre, fn = BALDOSAS[i]
    lz = Lienzo(64, 64, ESMALTE[2])
    lz.bandas((0, 0, 63, 63), [ESMALTE[2], ESMALTE[3], ESMALTE[2], ESMALTE[1], ESMALTE[2]], 80 + i,
              fn=lambda x, y: ruido_b[y, x], amp=0.0)
    fn(lz)
    im = pincelada(lz.col, 90 + i, fuerza=5, corr=0, largo=4)
    im = con_linea(im, lz.lin, col=COB[0], f_suave=0.55, f_fuerte=0.92)
    d = ImageDraw.Draw(im)
    borde = [COB[1], AM_B[1], VE_B[1], RO_B[1]][i % 4]
    d.rectangle([4, 4, 59, 59], outline=COB[1])                        # la guarda
    d.rectangle([6, 6, 57, 57], outline=borde)
    for (qx, qy) in ((4, 4), (59, 4), (4, 59), (59, 59)):              # esquineros
        d.rectangle([qx - 1, qy - 1, qx + 1, qy + 1], fill=AM_B[1], outline=COB[0])
    for k in range(10, 54, 6):                                         # puntitos de la guarda
        for (x, y) in ((k, 5), (k, 58), (5, k), (58, k)):
            P(im, x, y, COB[0])
    # gastado: junta con tierra, cantos saltados, rayones y el esmalte cuarteado
    r = np.random.RandomState(100 + i)
    n = ruido(64, 64, 5, 110 + i)
    tierra = tn("#5a4636", "#7a6248", "#96805c")
    for y in range(64):
        for x in range(64):
            borde_d = min(x, y, 63 - x, 63 - y)
            esq = min(x, 63 - x) + min(y, 63 - y)
            if borde_d < 1 + (n[y, x] > 0.56) + (n[y, x] > 0.74) or esq < 3 + int(n[y, x] * 5):
                P(im, x, y, tierra[(hsh(x, y, i) % 5) // 2])
            elif borde_d < 3:
                P(im, x, y, ESMALTE[0] if (x + y) % 3 else ESMALTE[1])
    for k in range(5):                                                 # cuarteado fino
        x, y = int(r.randint(8, 56)), int(r.randint(8, 56))
        for j in range(int(r.randint(5, 12))):
            px = im.getpixel((x, y))
            P(im, x, y, tuple(int(v * 0.86) for v in px[:3]) + (255,))
            x += int(r.randint(-1, 2))
            y += 1 if k % 2 else int(r.randint(0, 2))
            x, y = min(max(x, 3), 60), min(max(y, 3), 60)
    for k in range(26):                                                # motas de tierra
        x, y = int(r.randint(2, 62)), int(r.randint(2, 62))
        if min(x, y, 63 - x, 63 - y) < 6 + (k % 3) * 8:
            px = im.getpixel((x, y))
            P(im, x, y, tuple(int(v * 0.8 + t * 0.2) for v, t in zip(px[:3], tierra[1][:3])) + (255,))
    return im


ruido_b = ruido(64, 64, 9, 5)


# ----------------------------------------------------------------------------- las dos salas: medidas y paletas
FACH_Y = 176                     # el pie de las fachadas
VEREDA_Y = 178                   # primera fila de baldosas
CORDON_Y = 242                   # el cordón de granito
BW, BH = 12, 8                   # una baldosa de la vereda
OCHAVA = (396, 456)              # la ochava de ladrillo, con la puerta del taller
BALD_CELDAS = [(5, 3), (9, 5), (13, 2), (17, 6), (21, 4), (25, 2), (29, 5), (33, 3)]   # (columna, fila) de cada pintada
LIM_CALLE = [8, 182, 464, 80]
MARCAS_CALLE = {"entrada": [24, 230], "puerta_taller": [426, 190]}
for _i, (_c, _f) in enumerate(BALD_CELDAS):
    MARCAS_CALLE[f"baldosa_{_i + 1}"] = [_c * BW + BW // 2, VEREDA_Y + _f * BH + BH // 2]
ARBOL_X, FAROL_X = 282, 132      # los dos que están al borde del cordón (capas)

T_TECHO = 30                     # donde las vigas llegan a la pared del fondo
T_PISO = 180                     # donde la pared toca el piso
MURAL_CAJA = (10, 88, 160, 73)   # el mural chico en la pared amarilla
ARCO1 = (235, 53, 84, 26)        # centro x, medio ancho, arranque, flecha
ARCO2 = (408, 66, 84, 30)
CARTA = (302, 92, 26, 36)
ATRIL = (406, 205)               # centro y pie del atril
BANCO = (448, 201)
LIM_TALLER = [8, 186, 464, 76]
MARCAS_TALLER = {"entrada": [30, 236], "mural": [96, 214], "obras": [214, 210], "carta": [314, 210],
                 "atril": [400, 222], "pintor": [250, 214]}

LAD = tn("#7a3420", "#a0452a", "#bf5b34", "#d67644", "#ea9862")        # ladrillo a la vista, rojo anaranjado
JUN = c("#d9b596")
AMA = tn("#b88a2c", "#d8ac3e", "#ecc656", "#f6da7a", "#fce9a4")        # la pared amarilla
CAL_C = tn("#aeb0b4", "#ccccc8", "#e6e2d8", "#f8f4ea")                 # cal con luz fría
OCRE_C = tn("#a88240", "#c8a254", "#dfbe72", "#efd698")
ROSA_C = tn("#a87060", "#c8907c", "#deae98", "#eecab6")
HIE = tn("#16141a", "#2a262e", "#4c4650")                              # hierro negro
MADV = tn("#3a2418", "#5a3a24", "#7c5432", "#a07444", "#c49c64")       # madera vieja
VERDE_P = tn("#1e3a2c", "#2e5440", "#467256", "#6a9070")               # verde inglés
VIDRIO = tn("#262e3c", "#3c485a", "#627286", "#a6b6c2")
PIEDRA = tn("#4c4850", "#645e66", "#7e787e", "#9a9498", "#b8b2b0")     # empedrado
GRANITO = tn("#8a8684", "#a8a4a0", "#c6c2ba", "#e2ded4")
VER_A = tn("#9a8c7a", "#b2a490", "#c6b9a4", "#d8cdb8")                 # baldosa común gris
VER_B = tn("#a48a72", "#ba9e84", "#ceb298", "#dec6ac")                 # baldosa común rosada
TRONCO = tn("#322826", "#4e3e38", "#70594c", "#98826e")
VIGA = tn("#1e1410", "#2e2018", "#422e20", "#5a402c", "#76583c")       # vigas oscuras
BALD_T = tn("#7a3e2a", "#96503a", "#b0664a", "#c47c5c", "#d6966e")     # baldosa colorada del taller
PAPEL = tn("#cdbf9c", "#e6dcc0", "#f6f0dc", "#fffbf0")
LATON = tn("#7a5a1e", "#b88e30", "#e8c458", "#fff0a0")
TRAPO = tn("#8a8478", "#b4ae9e", "#d8d2c0")
N1 = ruido(W, H, 22, 301)
N2 = ruido(W, H, 6, 302)
N3 = ruido(W, H, 3, 303)


def de_lienzo(lz, col=None):
    """Aplana un Lienzo con fondo transparente (para estampar un motivo en una sala)."""
    a = np.array(lz.col)
    a[lz.lin > 0] = col or c("#3a2420")
    return Image.fromarray(a, "RGBA")


def oscurecer(img, mk, f, hacia=(40, 30, 60)):
    return mezclar(img, mk & (np.array(img)[:, :, 3] > 0), hacia, f)


def pared(img, x0, y0, x1, y1, ton, sem=0, luz=0.0):
    """Revoque viejo: manchones grandes, grano fino y la humedad que sube desde el zócalo."""
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            v = 0.62 + luz + (N1[(y + sem * 7) % H, (x + sem * 31) % W] - 0.5) * 0.7 + (N3[y % H, x % W] - 0.5) * 0.22
            v -= max(0, (y - (y1 - 14)) / 14) * 0.25
            P(img, x, y, dt(ton, v, x, y))


def ladrillos(img, x0, y0, x1, y1, sem=0, ton=LAD, junta=JUN, bw=8, bh=4, luz=0.0, mk=None):
    """Ladrillo a la vista en aparejo trabado: cada ladrillo con su tono, algunos quemados, la junta clara."""
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        fila = (y - y0) // bh
        corr = (fila % 2) * (bw // 2) + (hsh(fila, sem, 9) % 2)
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            if mk is not None and not mk(x, y):
                continue
            col = (x - x0 + corr) // bw
            if (y - y0) % bh == bh - 1 or (x - x0 + corr) % bw == bw - 1:
                j = junta if N2[y % H, x % W] > 0.36 else ton[1]
                P(img, x, y, j if luz >= -0.1 else tuple(int(v * 0.8) for v in j[:3]) + (255,))
                continue
            h = hsh(col, fila, sem + 3)
            v = 0.5 + luz + ((h % 7) - 3) * 0.075 + (N1[y % H, x % W] - 0.5) * 0.5
            if h % 23 == 0:
                v -= 0.3                                               # uno requemado
            if h % 31 == 1:
                v += 0.25
            if (y - y0) % bh == 0:
                v += 0.1                                               # el canto de arriba agarra luz
            P(img, x, y, dt(ton, v, x, y))


def arco_de_ladrillo(img, cx, cy, r0, r1, sem=0, luz=0.0, y_max=None, ton=LAD):
    """La rosca del arco: ladrillos de canto, en abanico."""
    for y in range(int(cy - r1 - 1), int(y_max if y_max is not None else cy) + 1):
        for x in range(int(cx - r1 - 1), int(cx + r1 + 2)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if not (r0 <= d < r1):
                continue
            a = math.atan2(cy - y - 0.5, x + 0.5 - cx)
            u = a * (r0 + r1) / 2 / 4.0
            k = int(math.floor(u))
            if u - k < 0.22 or d - r0 < 0.9 and False:
                P(img, x, y, JUN)
                continue
            v = 0.56 + luz + ((hsh(k, sem, 5) % 7) - 3) * 0.08 + (0.12 if d > r1 - 1.5 else 0) - (0.15 if d < r0 + 1.2 else 0)
            P(img, x, y, dt(ton, v, x, y))


def y_arco(arco, x, extra=0.0):
    """La altura del intradós de un arco escarzano en la columna x (None si cae afuera)."""
    cx, a, arr, fl = arco
    R = (a * a + fl * fl) / (2 * fl)
    cy = arr - fl + R
    d = abs(x + 0.5 - cx)
    if d > a + extra:
        return None
    return cy - math.sqrt(max(0.0, (R + extra) ** 2 - d * d))


def cornisa(img, x0, x1, y, ton, alto=6):
    rect(img, x0 - 2, y, x1 + 2, y + 1, ton[3])
    rect(img, x0 - 1, y + 2, x1 + 1, y + alto - 2, ton[2])
    rect(img, x0, y + alto - 1, x1, y + alto - 1, ton[0])
    rect(img, x0 - 2, y + 2, x1 + 2, y + 2, ton[1])
    for x in range(x0, x1 + 1):
        if (x + y) % 2:
            P(img, x, y + alto, ton[1])


def ventana_reja(img, x0, y0, x1, y1, marco, sem=0, cortina=True, postigo=None):
    """Ventana colonial: guardapolvo, vidrio oscuro con visillo y la reja de hierro que sobresale."""
    rect(img, x0 - 3, y0 - 3, x1 + 3, y1 + 1, marco[3])
    rect(img, x0 - 3, y0 - 3, x1 + 3, y0 - 3, marco[2])
    rect(img, x1 + 3, y0 - 3, x1 + 3, y1 + 1, marco[1])
    rect(img, x0 - 4, y0 - 5, x1 + 4, y0 - 4, marco[3])
    rect(img, x0 - 4, y0 - 4, x1 + 4, y0 - 4, marco[1])
    rect(img, x0 - 4, y1 + 2, x1 + 4, y1 + 4, marco[3])                # alféizar
    rect(img, x0 - 4, y1 + 4, x1 + 4, y1 + 4, marco[0])
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            P(img, x, y, dt(VIDRIO, 0.15 + 0.5 * (y - y0) / (y1 - y0) + (hsh(x // 3, y // 5, sem) % 3) * 0.06, x, y))
    xm = (x0 + x1) // 2
    if postigo:
        for (a, b) in ((x0, x0 + (x1 - x0) // 3), (x1 - (x1 - x0) // 3, x1)):
            rect(img, a, y0, b, y1, postigo[1])
            for y in range(y0 + 2, y1, 3):
                rect(img, a + 1, y, b - 1, y, postigo[0])
    elif cortina:
        for y in range(y0 + 1, y0 + (y1 - y0) * 2 // 3):
            for x in range(x0 + 1, x1):
                if x != xm and (x + y) % 2 == 0 or (x - x0) % 4 == 1:
                    P(img, x, y, PAPEL[2] if (x - x0) % 4 != 1 else PAPEL[3])
    rect(img, xm, y0, xm, y1, MADV[1])
    rect(img, x0, (y0 + y1) // 2, x1, (y0 + y1) // 2, MADV[1])
    for x in range(x0 - 1, x1 + 2, 3):                                 # la reja
        rect(img, x, y0 - 1, x, y1 + 2, HIE[0])
        P(img, x, y0 - 2, HIE[1])
        P(img, x, y0 + 1, HIE[2])
    for y in (y0 + 3, (y0 + y1) // 2 + 2, y1 - 2):
        rect(img, x0 - 2, y, x1 + 2, y, HIE[0])
    for x in range(x0 + 1, x1, 6):                                     # volutas
        P(img, x, y0 + 5, HIE[0])
        P(img, x + 1, y0 + 6, HIE[0])
        P(img, x - 1, y0 + 6, HIE[1])


def puerta(img, x0, y0, x1, y1, ton, marco, banderola=True, abierta=None, interior=None):
    """Puerta de dos hojas con tableros; abierta: 'der' o 'izq' deja ver el interior."""
    rect(img, x0 - 3, y0 - 3, x1 + 3, y1, marco[3])
    rect(img, x1 + 3, y0 - 3, x1 + 3, y1, marco[1])
    rect(img, x0 - 4, y0 - 5, x1 + 4, y0 - 4, marco[3])
    rect(img, x0 - 4, y0 - 4, x1 + 4, y0 - 4, marco[1])
    rect(img, x0, y0, x1, y1, ton[0])
    yb = y0
    if banderola:
        yb = y0 + 9
        for y in range(y0 + 1, yb - 1):
            for x in range(x0 + 1, x1):
                P(img, x, y, dt(VIDRIO, 0.25 + (x - x0) / (x1 - x0) * 0.4, x, y))
        for x in range(x0 + 3, x1, 4):
            rect(img, x, y0 + 1, x, yb - 2, HIE[0])
        rect(img, x0, yb - 1, x1, yb - 1, ton[0])
    xm = (x0 + x1) // 2
    for (a, b, lado) in ((x0 + 1, xm - 1, "izq"), (xm + 1, x1 - 1, "der")):
        if abierta == lado:
            for y in range(yb, y1 + 1):
                for x in range(a, b + 1):
                    P(img, x, y, dt(interior or tn("#1e1410", "#3a2416", "#6a421e", "#a86e2a"),
                                    0.1 + 0.55 * (y - yb) / (y1 - yb) + (b - x) * 0.02, x, y))
            rect(img, b - 1 if lado == "der" else a, yb, b if lado == "der" else a + 1, y1, ton[1])   # la hoja de canto
            continue
        rect(img, a, yb, b, y1, ton[1])
        rect(img, a, yb, a, y1, ton[2])
        h = (y1 - yb - 6) // 3
        for k in range(3):
            ya = yb + 2 + k * (h + 1)
            rect(img, a + 2, ya, b - 2, ya + h - 1, ton[0])
            rect(img, a + 3, ya + 1, b - 2, ya + h - 1, ton[1])
            rect(img, a + 3, ya + h - 1, b - 2, ya + h - 1, ton[2])
        P(img, b - 1 if lado == "izq" else a + 1, (yb + y1) // 2 + 2, LATON[2])
    rect(img, x0 - 4, y1 + 1, x1 + 4, y1 + 2, GRANITO[3])              # umbral
    rect(img, x0 - 4, y1 + 2, x1 + 4, y1 + 2, GRANITO[1])


def farol_brazo(img, x, y, lado=1, prendido=False):
    """Farol negro de brazo, con su voluta y la tulipa de cuatro vidrios."""
    L = capa(img.width, img.height)
    for i in range(12):
        P(L, x + lado * i, y, HIE[1])
    for i in range(7):
        P(L, x + lado * i, y + 7 - i, HIE[1])
    P(L, x + lado * 8, y + 1, HIE[1])
    P(L, x + lado * 9, y + 2, HIE[1])
    P(L, x + lado * 8, y + 3, HIE[1])
    fx = x + lado * 12
    rect(L, fx, y, fx, y + 2, HIE[1])
    rect(L, fx - 1, y + 3, fx + 1, y + 3, HIE[1])
    rect(L, fx - 3, y + 4, fx + 3, y + 4, HIE[1])
    rect(L, fx - 4, y + 5, fx + 4, y + 5, HIE[2])
    for yy in range(y + 6, y + 14):
        a_ = 4 - (yy - y - 6) // 3
        rect(L, fx - a_, yy, fx + a_, yy, LATON[3] if prendido else VIDRIO[3])
        P(L, fx - a_, yy, HIE[1])
        P(L, fx + a_, yy, HIE[1])
        P(L, fx, yy, HIE[1] if not prendido else LATON[2])
    rect(L, fx - 2, y + 7, fx - 2, y + 10, (255, 255, 255, 255))
    rect(L, fx - 2, y + 14, fx + 2, y + 14, HIE[1])
    P(L, fx, y + 15, HIE[1])
    img.alpha_composite(contornear(L, HIE[0]))


def rama(L, x, y, ang, largo, g, prof, sem):
    x2, y2 = x + math.cos(ang) * largo, y - math.sin(ang) * largo
    linea(L, [(round(x), round(y)), (round(x2), round(y2))], TRONCO[1] if g > 1 else TRONCO[(sem + prof) % 2], g)
    if g >= 2:
        linea(L, [(round(x) - 1, round(y)), (round(x2) - 1, round(y2))], TRONCO[2 if g == 2 else 3], 1)
    if prof <= 0:
        return
    n = 3 if (hsh(sem, prof, 1) % 3 == 0 and prof > 1) else 2
    for k in range(n):
        d = (k - (n - 1) / 2) * (0.62 if n == 2 else 0.5) * 1.6
        d += ((hsh(sem, prof, k + 2) % 100) / 100 - 0.5) * 0.4
        na = ang + d
        na = na * 0.86 + (math.pi / 2) * 0.14                          # tira para arriba
        rama(L, x2, y2, na, largo * (0.68 + (hsh(sem, k, prof + 4) % 20) / 100), max(1, g - 1), prof - 1, sem * 3 + k + 1)


def arbol_pelado(L, x, yb, alto, sem, g=5, abre=0.24):
    """Plátano podado de vereda, sin una hoja: tronco manchado y la horqueta de ramas finas."""
    ht = int(alto * 0.36)
    for y in range(yb - ht, yb + 1):
        a = g // 2 + (1 if y > yb - 4 else 0)
        for xx in range(x - a, x + a + 1):
            v = 0.2 + 0.6 * (1 - (xx - (x - a)) / (2 * a + 0.01)) + ((hsh(xx // 2, y // 3, sem) % 5) - 2) * 0.12
            P(L, xx, y, dt(TRONCO, v, xx, y))
    for k, a in enumerate((2.25, 1.62, 0.95)):
        rama(L, x + (k - 1), yb - ht, a, alto * abre, max(2, g - 3), 4, sem + k * 7)


def empedrado(img, y0, y1, mk=None, sem=0):
    """Adoquín de granito en hiladas, más grande cuanto más cerca."""
    for y in range(y0, y1 + 1):
        for x in range(W):
            if mk is not None and not mk(x, y):
                continue
            fila = (y - y0) // 5 if mk is None else (y + x // 40) // 5
            corr = (fila % 2) * 4 + hsh(fila, sem, 2) % 3
            col = (x + corr) // 8
            h = hsh(col, fila, sem + 11)
            jx = (x + corr) % 8 == 7 - (h % 2)
            jy = ((y - y0) if mk is None else (y + x // 40)) % 5 == 4
            if jx or jy:
                P(img, x, y, PIEDRA[0] if (x + y) % 3 else PIEDRA[1])
                continue
            v = 0.5 + ((h % 7) - 3) * 0.09 + (N1[y % H, x % W] - 0.5) * 0.5
            if ((y - y0) if mk is None else (y + x // 40)) % 5 == 0:
                v += 0.16
            P(img, x, y, dt(PIEDRA, v, x, y))


def y_cordon(x):
    """El cordón: derecho y, llegando a la esquina, dobla para la otra calle."""
    if x <= 430:
        return CORDON_Y
    d = x - 430
    if d <= 40:
        return CORDON_Y - d * d / 80
    return CORDON_Y - 20 - (d - 40)


def vereda(img, balds):
    """Baldosas calcáreas gastadas, y entre ellas las ocho pintadas."""
    for y in range(140, H):
        for x in range(W):
            if y > y_cordon(x):
                continue
            col, fila = x // BW, (y - VEREDA_Y) // BH
            h = hsh(col, fila, 17)
            ton = VER_B if (col + fila) % 2 else VER_A
            if x % BW == BW - 1 or (y - VEREDA_Y) % BH == BH - 1:
                P(img, x, y, c("#6e6052") if N2[y, x] > 0.4 else c("#5a6a44"))            # junta: tierra y algún musguito
                continue
            v = 0.56 + ((h % 5) - 2) * 0.07 + (N1[y, x] - 0.5) * 0.5 + (N3[y, x] - 0.5) * 0.14
            if (y - VEREDA_Y) % BH == 0 or x % BW == 0:
                v += 0.12
            if h % 29 == 0 and ((x % BW) + (y - VEREDA_Y) % BH * 2 + h // 29) % 9 == 4:
                v -= 0.5                                                                  # rajadura
            P(img, x, y, dt(ton, v, x, y))
    for (cc, ff) in ((3, 6), (15, 1), (27, 7), (36, 5), (11, 7)):                         # alguna baldosa rota, con cemento
        for y in range(VEREDA_Y + ff * BH, VEREDA_Y + ff * BH + BH - 1):
            for x in range(cc * BW, cc * BW + BW - 1):
                if y <= y_cordon(x) and N2[y, x] > 0.42:
                    P(img, x, y, dt(GRANITO, 0.2 + N3[y, x] * 0.5, x, y))
    for i, (cc, ff) in enumerate(BALD_CELDAS):                                            # las pintadas
        mini = Image.new("RGBA", (BW - 1, BH - 1), COB[1])                                # guarda azul, como el azulejo
        dentro = ImageEnhance.Color(achicar(balds[i].crop((8, 8, 56, 56)), BW - 3, BH - 3, 12)).enhance(1.7)
        mini.alpha_composite(dentro, (1, 1))
        x0, y0 = cc * BW, VEREDA_Y + ff * BH
        img.alpha_composite(mini, (x0, y0))
        P(img, x0, y0, COB[2])
        P(img, x0 + 1, y0 + 1, ESMALTE[3])                                                # el brillo del esmalte
        P(img, x0 + BW - 2, y0 + BH - 2, COB[0])
    for i in range(26):                                                                   # hojas secas del invierno
        x, y = hsh(i, 3, 71) % W, VEREDA_Y + 2 + hsh(i, 4, 71) % 60
        if y < y_cordon(x) - 1 and not any(abs(x - m[0]) < 9 and abs(y - m[1]) < 6 for m in list(MARCAS_CALLE.values())[2:]):
            P(img, x, y, (c("#a8642a"), c("#c89040"), c("#8a4a22"))[i % 3])
            P(img, x + 1, y + (i % 2), (c("#c89040"), c("#8a4a22"), c("#b87a34"))[i % 3])


def cielo_invierno(img):
    tonos = tn("#9cbcd6", "#b0cadc", "#c6d8e2", "#dae4e4", "#ebece0", "#f6f0dc", "#fcf4de")
    nub = ruido(W, H * 4, 16, 77)[::4]
    for y in range(0, 180):
        for x in range(W):
            v = (y / 118) ** 0.85 + (N1[y, x] - 0.5) * 0.08
            if nub[y, x] > 0.62 and y < 100:
                v += (nub[y, x] - 0.62) * 1.1                                              # cirros finitos
            P(img, x, y, dt(tonos, v, x, y))


def lejos(img):
    """Lo que asoma atrás de los techos: la torre de la parroquia en la bruma y copas peladas."""
    bruma = tn("#a8b4c4", "#bcc4cc", "#d2d4d0")
    L = capa()
    for (x, yb, alto, sem) in ((60, 96, 60, 4), (128, 100, 50, 9), (286, 92, 58, 14), (236, 98, 40, 21)):
        for k, a in enumerate((2.2, 1.55, 1.0)):
            rama(L, x, yb - alto * 0.3, a, alto * 0.26, 2, 4, sem + k * 5)
        rect(L, x - 1, yb - int(alto * 0.3), x, yb, TRONCO[1])
    a = np.array(L).astype(float)                                                         # se van con la bruma
    mk = a[:, :, 3] > 0
    a[mk, :3] = a[mk, :3] * 0.45 + np.array([196, 204, 208]) * 0.55
    img.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    lz = Lienzo(W, H)
    parroquia(lz, 222, 120, 0.62, b=0, cal=bruma, cupula=tn("#8494ac", "#98a6ba", "#b4c0cc"), puerta=bruma[0])
    img.alpha_composite(lz.col)


def cartel_paleta(img, x, y):
    """La paleta de pintor de madera, colgada de un brazo de hierro."""
    for i in range(12):
        P(img, x + i, y, HIE[0])
    for i in range(4):
        P(img, x + i, y + 4 - i, HIE[0])
    for cx in (x + 4, x + 10):
        rect(img, cx, y + 1, cx, y + 3, HIE[1])
    L = capa()
    elipse(L, x + 7.5, y + 10.5, 8, 6.5, MADV[3])
    elipse(L, x + 6.5, y + 9.5, 6, 4.5, MADV[4])
    elipse(L, x + 12, y + 13, 1.6, 1.6, (0, 0, 0, 0))
    for (dx, dy, col) in ((3, 8, c("#d03030")), (6, 6, c("#f0bc3a")), (10, 7, c("#2e50a0")), (3, 12, c("#4c9a4a")), (7, 14, c("#fffaf0"))):
        rect(L, x + dx, y + dy, x + dx + 1, y + dy + 1, col)
    a = np.array(L)
    a[int(y + 12):int(y + 15), int(x + 11):int(x + 14), 3] = np.where(
        np.hypot(*np.mgrid[-1:2, -1:2]) < 1.2, 0, a[int(y + 12):int(y + 15), int(x + 11):int(x + 14), 3])   # el agujero del pulgar
    sello(img, Image.fromarray(a, "RGBA"))


def sesgar(panel, dy_total):
    """Inclina un panel columna a columna (la ochava y la pared que dobla se ven en escorzo)."""
    w, h = panel.size
    out = Image.new("RGBA", (w, h + abs(dy_total)), (0, 0, 0, 0))
    for i in range(w):
        col = panel.crop((i, 0, i + 1, h))
        out.alpha_composite(col, (i, abs(dy_total) - int(round(abs(dy_total) * (i + 1) / w))))
    return out


def calle(balds):
    img = capa()
    cielo_invierno(img)
    lejos(img)
    vereda(img, balds)
    # el empedrado de las dos calles y el cordón
    empedrado(img, 150, H - 1, mk=lambda x, y: y > y_cordon(x) + 4, sem=5)
    for x in range(W):
        yc = int(round(y_cordon(x)))
        for k, col in enumerate((GRANITO[3], GRANITO[2], GRANITO[2], GRANITO[1], GRANITO[0])):
            P(img, x, yc + k, col if (x % 37 != 36 or k == 0) else GRANITO[0])
        P(img, x, yc + 5, PIEDRA[0])
    # ------------------------------------------------ A. la casa blanca
    pared(img, 0, 84, 103, FACH_Y, CAL_C, 1, luz=0.12)
    rect(img, 0, 162, 103, FACH_Y, c("#8c949c"))
    rect(img, 0, 162, 103, 162, c("#a8b0b6"))
    for x in range(0, 104):
        if hsh(x // 3, 1, 5) % 4 == 0:
            P(img, x, 164 + hsh(x, 2, 5) % 10, c("#7a828a"))
    cornisa(img, 0, 103, 80, CAL_C, 7)
    for x in range(4, 100, 9):                                                            # pretil con balaustres
        rect(img, x, 70, x + 2, 79, CAL_C[2])
        rect(img, x + 2, 70, x + 2, 79, CAL_C[0])
    rect(img, 0, 67, 103, 69, CAL_C[3])
    rect(img, 0, 69, 103, 69, CAL_C[1])
    puerta(img, 16, 118, 40, FACH_Y - 1, VERDE_P, CAL_C)
    ventana_reja(img, 60, 110, 90, 154, CAL_C, 3)
    farol_brazo(img, 46, 98, 1)
    for i, col in enumerate((c("#c8483a"), c("#e87a5a"), c("#c8483a"))):                  # malvones en la reja
        P(img, 66 + i * 9, 153, col)
        P(img, 67 + i * 9, 152, col)
        P(img, 66 + i * 9, 154, VERDE_P[2])
    # ------------------------------------------------ B. la pulpería
    pared(img, 104, 96, 249, FACH_Y, OCRE_C, 2)
    ladrillos(img, 104, 96, 249, FACH_Y, 3, luz=-0.05,
              mk=lambda x, y: N1[y, (x * 2) % W] + N2[y, x] * 0.3 > 0.9 + (0.1 if y < 150 else 0))   # el revoque caído
    rect(img, 104, 160, 249, FACH_Y, c("#8a3a2e"))
    rect(img, 104, 160, 249, 160, c("#a85040"))
    for x in range(104, 250):                                                             # el alero de tejas
        for y in range(84, 97):
            k = (x + (y // 4) * 3) % 6
            P(img, x, y, dt(tn("#7a3626", "#a04c30", "#c0643c", "#d88654"), 0.3 + (0.4 if k < 3 else 0) + (y - 84) * 0.02 + (0.3 if (y - 84) % 4 == 0 else 0), x, y))
    rect(img, 104, 97, 249, 98, MADV[1])
    rect(img, 104, 99, 249, 100, tuple(int(v * 0.82) for v in OCRE_C[1][:3]) + (255,))
    rect(img, 138, 106, 138 + 46, 116, PAPEL[2])                                          # el cartel pintado
    rect(img, 138, 106, 138 + 46, 106, PAPEL[3])
    rect(img, 138, 116, 138 + 46, 116, PAPEL[0])
    rect(img, 138, 106, 138, 116, PAPEL[0])
    texto_e(img, 146, 109, "PULPERIA", c("#8a2a22"))
    puerta(img, 144, 122, 180, FACH_Y - 1, MADV, OCRE_C, banderola=False, abierta="der",
           interior=tn("#16100e", "#2a1c14", "#4a301c", "#6e4a26"))
    for (bx, by, col) in ((166, 138, c("#4a7a4a")), (170, 138, c("#a87a2a")), (174, 138, c("#8a3a2a")), (167, 148, c("#c8c0a0")), (173, 148, c("#4a7a4a"))):
        rect(img, bx, by, bx + 1, by + 4, col)                                            # botellas en la estantería
        P(img, bx, by - 1, col)
    rect(img, 164, 144, 177, 144, MADV[2])
    rect(img, 164, 154, 177, 154, MADV[2])
    rect(img, 164, 160, 178, 162, MADV[3])                                                # el mostrador
    ventana_reja(img, 112, 124, 130, 152, OCRE_C, 5, cortina=False)
    ventana_reja(img, 196, 124, 214, 152, OCRE_C, 6, cortina=False, postigo=MADV)
    L = capa()                                                                            # el barril y el banco
    rect(L, 232, 158, 243, FACH_Y + 2, MADV[2])
    rect(L, 233, 158, 235, FACH_Y + 2, MADV[3])
    rect(L, 241, 158, 243, FACH_Y + 2, MADV[1])
    for y in (160, 168, 175):
        rect(L, 232, y, 243, y, HIE[1])
    rect(L, 233, 157, 242, 157, MADV[4])
    sello(img, L)
    L = capa()                                                                            # el palenque
    for x in (188, 226):
        rect(L, x, 163, x + 2, 181, MADV[2])
        rect(L, x, 163, x, 181, MADV[3])
    rect(L, 186, 166, 230, 167, MADV[3])
    rect(L, 186, 168, 230, 168, MADV[1])
    sello(img, L)
    # ------------------------------------------------ C. la casa rosada
    pared(img, 250, 80, 311, FACH_Y, ROSA_C, 4, luz=0.05)
    rect(img, 250, 162, 311, FACH_Y, ROSA_C[0])
    rect(img, 250, 162, 311, 162, ROSA_C[1])
    cornisa(img, 250, 311, 76, ROSA_C, 7)
    rect(img, 250, 70, 311, 75, ROSA_C[2])
    rect(img, 250, 69, 311, 69, ROSA_C[3])
    puerta(img, 258, 120, 278, FACH_Y - 1, tn("#3a2a3e", "#54405a", "#705a76"), ROSA_C)
    ventana_reja(img, 288, 114, 304, 152, ROSA_C, 8)
    rect(img, 249, 80, 250, FACH_Y, ROSA_C[0])
    # ------------------------------------------------ D. el taller: ladrillo a la vista y la ochava
    ladrillos(img, 312, 66, OCHAVA[0] - 1, FACH_Y, 7, luz=0.06)
    rect(img, 312, 60, OCHAVA[0] - 1, 62, LAD[3])
    rect(img, 312, 63, OCHAVA[0] - 1, 65, LAD[1])
    for x in range(312, OCHAVA[0], 4):                                                    # cornisa dentada de ladrillo
        rect(img, x, 66, x + 1, 68, LAD[3])
        rect(img, x + 2, 66, x + 3, 68, LAD[0])
    rect(img, 312, 164, OCHAVA[0] - 1, FACH_Y, LAD[1])
    rect(img, 312, 164, OCHAVA[0] - 1, 164, LAD[3])
    rect(img, 311, 66, 312, FACH_Y, LAD[0])
    arco_de_ladrillo(img, 348, 122, 17, 24, 3, y_max=121)                                 # ventana con arco
    for y in range(104, 123):
        for x in range(331, 366):
            if math.hypot(x + 0.5 - 348, y + 0.5 - 122) < 17:
                P(img, x, y, dt(VIDRIO, 0.2 + (y - 104) * 0.02, x, y))
    ventana_reja(img, 333, 122, 363, 154, tn(*["#7a3420", "#a0452a", "#bf5b34", "#bf5b34"]), 9, cortina=False)
    for (px, py, col) in ((338, 140, c("#f0bc3a")), (344, 136, c("#d03030")), (352, 142, c("#5a84cc")), (357, 137, PAPEL[3])):
        rect(img, px, py, px + 3, py + 4, col)                                            # cuadritos apoyados adentro
    cartel_paleta(img, 372, 92)
    farol_brazo(img, 322, 92, 1)
    # la ochava (en escorzo) con la puerta del taller
    ow = OCHAVA[1] - OCHAVA[0]
    pan = Image.new("RGBA", (ow, FACH_Y - 60 + 1), (0, 0, 0, 0))
    ladrillos(pan, 0, 6, ow - 1, pan.height - 1, 11, luz=-0.08)
    rect(pan, 0, 0, ow - 1, 2, LAD[2])
    rect(pan, 0, 3, ow - 1, 5, LAD[0])
    for x in range(0, ow, 4):
        rect(pan, x, 6, x + 1, 8, LAD[2])
        rect(pan, x + 2, 6, x + 3, 8, LAD[0])
    rect(pan, 0, pan.height - 13, ow - 1, pan.height - 1, LAD[1])
    py1 = pan.height - 1
    arco_de_ladrillo(pan, 30, 78, 18, 25, 4, luz=-0.04, y_max=64)
    puerta(pan, 16, 62, 44, py1 - 1, MADV, tn("#7a3420", "#8c3c24", "#a0452a", "#a0452a"), banderola=True, abierta="der",
           interior=tn("#2a1a10", "#5a3418", "#96601e", "#d89a34"))
    rect(pan, 12, 40, 48, 50, MADV[1])                                                    # el cartelito
    rect(pan, 13, 41, 47, 49, PAPEL[2])
    rect(pan, 13, 49, 47, 49, PAPEL[0])
    texto_e(pan, 19, 43, "TALLER", c("#3a2418"))
    for (px, col) in ((14, c("#d03030")), (45, c("#2e50a0"))):
        rect(pan, px, 44, px + 1, 46, col)
    rect(pan, 0, 0, 0, py1, LAD[4])                                                       # la arista con luz
    img.alpha_composite(sesgar(pan, 10), (OCHAVA[0], 60 - 10))
    lw = W - OCHAVA[1]
    pan = Image.new("RGBA", (lw, FACH_Y - 60 + 1 - 10), (0, 0, 0, 0))
    ladrillos(pan, 0, 6, lw - 1, pan.height - 1, 13, luz=-0.3)
    rect(pan, 0, 0, lw - 1, 5, LAD[0])
    ventana_reja(pan, 8, 50, lw + 4, 80, tn("#5a2818", "#7a3420", "#8c3c24", "#8c3c24"), 2, cortina=False)
    rect(pan, 0, 0, 0, pan.height - 1, LAD[0])
    img.alpha_composite(sesgar(pan, lw), (OCHAVA[1], 60 - 10 - lw + 10 - 10))
    # el caballo criollo atado al palenque
    lz = Lienzo(W, H)
    T = caballo(lz, 216, 151, 0.72, ALAZAN, "parado")
    lz.poli([T((-13, -10)), T((12, -10)), T((13, 0)), T((-11, 1))], c("#3a3050"), 255)     # recado con cojinillo
    lz.c_caja(*T((-10, -12)), *T((10, -9)), PAPEL[1])
    lz.raya([T((-34, -24)), T((-36, -6)), T((-38, 20))], 255)                             # el cabestro al palenque
    img.alpha_composite(de_lienzo(lz))
    # sombras largas de la tarde de invierno (el sol bajo, de la izquierda)
    a = np.array(img)
    mk = np.zeros((H, W), bool)
    for (bx, by, largo) in ((ARBOL_X, CORDON_Y - 2, 70), (FAROL_X, CORDON_Y - 2, 46), (216, 181, 34)):
        for i in range(largo):
            for k in range(3 if bx == ARBOL_X else 2):
                yy, xx = by - i // 3 + k, bx + 3 + i
                if 0 <= yy < H and xx < W and yy <= y_cordon(xx):
                    mk[yy, xx] = True
    L = capa()                                                                            # la sombra de las ramas en la pulpería
    for k, a_ in enumerate((2.0, 1.4, 0.9)):
        rama(L, 326, 156, a_, 20, 2, 3, 40 + k)
    mk |= (np.array(L)[:, :, 3] > 0) & (np.arange(H)[:, None] > 100)
    img = oscurecer(img, mk, 0.2, (50, 50, 90))
    yy, xx = np.mgrid[0:H, 0:W]                                                           # pie de fachada: una sombrita
    img = oscurecer(img, (yy >= FACH_Y + 1) & (yy <= FACH_Y + 2) & (xx < OCHAVA[0]), 0.16, (50, 50, 90))
    # capas: el plátano pelado y el farol de pie, en el borde del cordón
    capas = {}
    L = capa()
    rect(L, ARBOL_X - 7, CORDON_Y - 6, ARBOL_X + 7, CORDON_Y - 1, c("#5a4636"))           # la cazuela de tierra
    for x in range(ARBOL_X - 7, ARBOL_X + 8):
        P(L, x, CORDON_Y - 6 + hsh(x, 1, 3) % 5, c("#7a6248"))
    arbol_pelado(L, ARBOL_X, CORDON_Y - 3, 150, 5, g=5, abre=0.2)
    capas["calle_arbol"] = recortar(contornear(L, c("#2a2020")), CORDON_Y - 1)
    L = capa()
    fx, fb = FAROL_X, CORDON_Y - 1
    rect(L, fx - 3, fb - 3, fx + 3, fb, HIE[1])
    rect(L, fx - 2, fb - 8, fx + 2, fb - 4, HIE[1])
    rect(L, fx - 1, fb - 62, fx + 1, fb - 9, HIE[1])
    rect(L, fx - 1, fb - 62, fx - 1, fb - 4, HIE[2])
    for y in (fb - 30, fb - 48):
        rect(L, fx - 2, y, fx + 2, y + 1, HIE[2])
    rect(L, fx - 5, fb - 63, fx + 5, fb - 63, HIE[1])
    for i in range(10):
        a_ = 5 - i // 4
        rect(L, fx - a_ + (0 if i < 8 else 1), fb - 73 + i, fx + a_ - (0 if i < 8 else 1), fb - 73 + i, VIDRIO[3])
        P(L, fx - a_, fb - 73 + i, HIE[0])
        P(L, fx + a_, fb - 73 + i, HIE[0])
        P(L, fx, fb - 73 + i, HIE[1])
    rect(L, fx - 2, fb - 72, fx - 2, fb - 68, (255, 255, 255, 255))
    rect(L, fx - 6, fb - 74, fx + 6, fb - 74, HIE[1])
    rect(L, fx - 4, fb - 76, fx + 4, fb - 75, HIE[1])
    rect(L, fx - 2, fb - 78, fx + 2, fb - 77, HIE[1])
    rect(L, fx, fb - 81, fx, fb - 79, HIE[1])
    capas["calle_farol"] = recortar(contornear(L, HIE[0]), fb)
    return img, capas


# ----------------------------------------------------------------------------- el taller
def techo_vigas(img):
    """Tablas oscuras y las vigas que vienen hacia uno, en fuga."""
    for y in range(0, T_TECHO + 1):
        d = 78 - y
        for x in range(W):
            u = (x - 240) / d * 78 / 50 + 100.5
            fu = (u - math.floor(u)) * 50 * d / 78                     # px desde el borde de la viga
            ancho = 9 * d / 78 + 1
            if fu < ancho:
                t = fu / ancho
                v = 0.18 + (0.3 if t < 0.3 else 0.0) + (N3[y, x] - 0.5) * 0.2 - (0.12 if t > 0.75 else 0)
                P(img, x, y, dt(VIGA[:4], v, x, y))
            else:
                vv = 900 / d
                k = int(u) * 7 + int(vv)
                v = 0.62 + ((hsh(k, 3, 1) % 5) - 2) * 0.07 + (N2[y, x] - 0.5) * 0.3 - (0.25 if fu < ancho + 2 else 0)
                if (vv - math.floor(vv)) * d * d / 900 < 1:
                    v = 0.2
                P(img, x, y, dt(VIGA[1:], v * 0.8, x, y))
    rect(img, 0, T_TECHO - 1, W - 1, T_TECHO + 3, VIGA[1])             # el tirante contra la pared
    rect(img, 0, T_TECHO - 1, W - 1, T_TECHO - 1, VIGA[3])
    rect(img, 0, T_TECHO + 3, W - 1, T_TECHO + 3, VIGA[0])
    for x in range(W):
        if hsh(x // 5, 2, 8) % 3 == 0:
            P(img, x, T_TECHO + 1, VIGA[2])


def piso_taller(img):
    """Baldosa colorada gastada, en fuga; más lavada por donde se camina."""
    yv = 122
    for y in range(T_PISO, H):
        d = y - yv
        for x in range(W):
            u = (x - 240) / d * 150 / 38 + 100
            v_ = 150 * 11.5 / d
            iu, iv = int(math.floor(u)), int(math.floor(v_))
            ju = (u - iu) * 38 * d / 150
            jv = (v_ - iv) * d * d / (150 * 11.5)
            if ju < 1 or jv < 1:
                P(img, x, y, BALD_T[0] if N2[y, x] > 0.35 else c("#5a3424"))
                continue
            h = hsh(iu, iv, 23)
            v = 0.5 + ((h % 7) - 3) * 0.07 + (N1[y, x] - 0.5) * 0.55 + (N3[y, x] - 0.5) * 0.16
            v += 0.16 * math.exp(-((y - 222) / 26) ** 2)               # el paso de la gente
            if ju < 2 or jv < 2:
                v += 0.14
            if h % 19 == 0 and N2[y, x] > 0.55:
                v -= 0.3                                               # saltada
            P(img, x, y, dt(BALD_T, v, x, y))
    rect(img, 0, T_PISO, W - 1, T_PISO, c("#4a2a1c"))
    for x in range(W):
        if (x + 1) % 2:
            P(img, x, T_PISO + 1, c("#5a3424"))


def cuadrito(img, x, y, w, h, ton, pintar, g=2, filete=None, sombra=True):
    """Un cuadro de relleno: pintar(tela) dibuja adentro. Deja su sombra en la pared."""
    tela = Image.new("RGBA", (w - 2 * g, h - 2 * g), PAPEL[2])
    pintar(tela)
    m = enmarcar(tela, ton, g, filete)
    if sombra:
        a = np.zeros((H, W), bool)
        a[y + 2:y + h + 2, x + 1:x + w + 2] = True
        nuevo = oscurecer(img, a, 0.28, (40, 20, 20))
        img.paste(nuevo)
    img.alpha_composite(m, (x, y))


def t_boceto(sem, tipo="cara"):
    """Dibujo a lápiz: una cara, un caballo o una figura, cuatro rayas bien puestas."""
    def f(t):
        w, h = t.size
        g1, g2 = c("#5a524c"), c("#a09688")
        cx, cy = w / 2, h / 2
        if tipo in ("cara", "cristo"):
            rx, ry = w * 0.24, h * 0.27
            for y in range(h):
                for x in range(w):
                    d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy + 1) / ry) ** 2
                    if d <= 1:
                        P(t, x, y, PAPEL[3] if x < cx + 1 else PAPEL[1])                # media cara en sombra
                        if 0.72 < d:
                            P(t, x, y, g2 if x < cx else g1)
            ey = int(cy - 2)
            for sx in (-2, 2):
                P(t, cx + sx, ey, g1)
                P(t, cx + sx - (1 if sx < 0 else 0), ey - 2, g2)                         # cejas
            P(t, cx, ey + 1, g2)
            P(t, cx, ey + 2, g2)
            if tipo == "cara":                                                           # boina y bigote
                rect(t, int(cx - rx - 2), int(cy - ry - 2), int(cx + rx + 1), int(cy - ry), g1)
                rect(t, int(cx - rx), int(cy - ry - 3), int(cx + rx - 2), int(cy - ry - 3), g1)
                rect(t, int(cx - 2), ey + 4, int(cx + 2), ey + 4, g1)
                P(t, cx - 3, ey + 5, g1)
                P(t, cx + 3, ey + 5, g1)
            else:                                                                        # melena, barba y un resplandor
                for y in range(int(cy - ry - 1), int(cy + ry + 4)):
                    for sx in (-1, 1):
                        P(t, cx + sx * (rx + 1 + (y % 2) * 0.6), y, g1)
                        if y > cy - ry + 2:
                            P(t, cx + sx * (rx + 2.4), y, g2)
                rect(t, int(cx - rx), int(cy - ry - 2), int(cx + rx), int(cy - ry - 1), g1)
                for y in range(ey + 4, int(cy + ry + 2)):
                    for x in range(int(cx - 3 + (y - ey - 4) * 0.6), int(cx + 4 - (y - ey - 4) * 0.6)):
                        P(t, x, y, g1 if (x + y) % 2 else g2)
                for a_ in range(200, 341, 20):
                    P(t, cx + math.cos(math.radians(a_)) * (rx + 4.5), cy - 1 + math.sin(math.radians(a_)) * (ry + 4), g2)
            for i in range(int(w * 0.3)):                                                # los hombros
                P(t, cx - 2 - i, min(h - 1, cy + ry + 2 + i * 0.5), g1)
                P(t, cx + 2 + i, min(h - 1, cy + ry + 2 + i * 0.5), g2)
        elif tipo == "caballo":
            lz = Lienzo(w, h)
            caballo(lz, w * 0.56, h * 0.5, min(w / 90, h / 95), (PAPEL[1], PAPEL[2], PAPEL[3]), "paso")
            a = np.array(t)
            a[lz.lin > 0] = g1
            t.paste(Image.fromarray(a, "RGBA"))
        else:
            rect(t, int(cx), 2, int(cx), h - 3, g1)
            rect(t, int(cx - w * 0.3), int(h * 0.3), int(cx + w * 0.3), int(h * 0.3), g1)
            P(t, cx, 1, g2)
        for i in range(w * h // 24):                                   # sombreado
            x, y = hsh(i, sem, 1) % w, hsh(i, sem, 2) % h
            if (x + y) % 3 == 0 and t.getpixel((x, y)) == PAPEL[2]:
                P(t, x, y, PAPEL[1])
    return f


def t_paisaje(sem, cielo, campo, extra=None):
    """Paisajito al óleo: cielo, horizonte, campo y un motivo."""
    def f(t):
        w, h = t.size
        hz = int(h * (0.45 + (sem % 3) * 0.08))
        for y in range(h if cielo else 0):
            for x in range(w):
                if y < hz:
                    P(t, x, y, dt(cielo, y / hz + ((hsh(x // 3, y // 2, sem) % 3) - 1) * 0.12, x, y))
                else:
                    P(t, x, y, dt(campo, (y - hz) / max(1, h - hz) + ((hsh(x // 3, y, sem) % 3) - 1) * 0.15, x, y))
        if extra == "ombu":
            elipse(t, w * 0.3, hz - 2.5, w * 0.2, 3.5, VERDE_O[0])
            elipse(t, w * 0.26, hz - 3.5, w * 0.12, 2, VERDE_O[2])
            rect(t, int(w * 0.3), hz - 1, int(w * 0.3) + 1, hz + 1, MADV[0])
        elif extra == "rancho":
            rect(t, int(w * 0.5), hz - 4, int(w * 0.8), hz, CAL_O[2])
            rect(t, int(w * 0.46), hz - 6, int(w * 0.84), hz - 5, PAJA_M[1])
            P(t, int(w * 0.62), hz - 1, MADV[0])
            P(t, int(w * 0.62), hz, MADV[0])
        elif extra == "sol":
            elipse(t, w * 0.68, hz - 0.5, 3.5, 3.5, c("#fff2b0"))
        elif extra == "virgen":                                         # la Virgen de Luján, con su manto celeste
            for y in range(h):
                for x in range(w):
                    P(t, x, y, dt(tn("#1e2a4e", "#2e3e6e", "#4a5c94"), 0.3 + ((x + y) % 5) * 0.1, x, y))
            cx = w // 2
            for i in range(h - 6):
                a = 1 + i * (w * 0.36) / (h - 6)
                rect(t, int(cx - a), 5 + i, int(cx + a), 5 + i, c("#6a9ad0") if (i // 2) % 2 else c("#8ab4e0"))
            rect(t, cx - 1, 6, cx + 1, h - 2, PAPEL[3])
            rect(t, cx - 1, 3, cx + 1, 5, PIEL_M[1])
            rect(t, cx - 2, 1, cx + 2, 2, LATON[2])
            for (dx, dy) in ((-4, 3), (4, 3), (-3, 0), (3, 0), (0, -0)):
                P(t, cx + dx, dy, LATON[3])
    return f


def carta_del_papa(img):
    """La carta enmarcada: papel crema, membrete, letra manuscrita ilegible, la firma y el sellito."""
    x, y, w, h = CARTA
    a = np.zeros((H, W), bool)
    a[y + 2:y + h + 3, x + 1:x + w + 2] = True
    img.paste(oscurecer(img, a, 0.3, (40, 20, 20)))
    rect(img, x, y, x + w - 1, y + h - 1, HIE[0])
    rect(img, x + 1, y + 1, x + w - 2, y + h - 2, HIE[1])
    rect(img, x + 1, y + 1, x + w - 2, y + 1, HIE[2])
    rect(img, x + 2, y + 2, x + w - 3, y + h - 3, LATON[1])            # filete dorado
    rect(img, x + 3, y + 3, x + w - 4, y + h - 4, PAPEL[3])            # paspartú
    rect(img, x + 5, y + 5, x + w - 6, y + h - 6, PAPEL[2])
    rect(img, x + 5, y + h - 6, x + w - 6, y + h - 6, PAPEL[1])
    cx = x + w // 2
    rect(img, cx - 2, y + 6, cx - 1, y + 8, c("#f2c83a"))              # el escudito: amarillo y blanco
    rect(img, cx, y + 6, cx + 1, y + 8, (255, 255, 255, 255))
    P(img, cx - 1, y + 5, c("#c8961e"))
    P(img, cx, y + 5, c("#c8961e"))
    tinta = (c("#3a3442"), c("#6a6470"), c("#8e8890"))
    for i, yy in enumerate(range(y + 11, y + h - 12, 2)):              # renglones de letra apretada
        xx = x + 7 + (3 if i == 0 else 0)
        fin = x + w - 8 - (hsh(i, 4, 7) % 5 if i % 3 == 2 else 0)
        while xx < fin:
            n = 1 + hsh(xx, yy, 3) % 3
            for k in range(n):
                if xx + k < fin:
                    P(img, xx + k, yy, tinta[hsh(xx + k, yy, 5) % 3 if k else 0])
            xx += n + 1
    for k, (dx, dy) in enumerate(((0, 0), (1, -1), (2, 0), (3, 1), (4, 0), (5, -1), (6, -1), (7, 0))):   # la firma
        P(img, x + 8 + dx, y + h - 9 + dy, tinta[0])
    rect(img, x + 8, y + h - 7, x + 15, y + h - 7, tinta[2])
    elipse(img, x + w - 9.5, y + h - 9.5, 2.5, 2.5, c("#a8282a"))      # el sello
    P(img, x + w - 10, y + h - 10, c("#e06a5a"))
    # la lucecita de bronce que la destaca
    rect(img, cx, y - 8, cx, y - 6, LATON[0])
    rect(img, cx - 7, y - 6, cx + 7, y - 5, LATON[1])
    rect(img, cx - 7, y - 6, cx + 7, y - 6, LATON[2])
    rect(img, cx - 6, y - 4, cx + 6, y - 4, LATON[3])
    img.paste(tinte(img, lambda px, py: py > y - 4 and abs(px - cx) < 9 + (py - y + 4) * 0.42 and py < y + h + 10,
                    (255, 236, 170), 0.2, (x - 16, y - 4, x + w + 16, y + h + 10)))
    img.paste(tinte(img, lambda px, py: x + 3 <= px <= x + w - 4 and y + 3 <= py <= y + h // 2, (255, 248, 210), 0.22,
                    (x, y, x + w, y + h)))


def frasco_pinceles(L, x, yb, col, n=4, sem=0):
    """Frasco o lata con los pinceles parados."""
    for i in range(n):
        px = x + 1 + i * 2 - (n - 3)
        alto = 9 + hsh(i, sem, 1) % 5
        linea(L, [(px, yb - 6), (px + (i - n // 2), yb - 6 - alto)], MADV[3 if i % 2 else 2])
        P(L, px + (i - n // 2), yb - 7 - alto, (c("#d03030"), c("#2e50a0"), PAPEL[3], c("#f0bc3a"), SEP)[hsh(i, sem, 2) % 5])
        P(L, px + (i - n // 2), yb - 6 - alto, CAL_C[1])
    rect(L, x, yb - 7, x + 6, yb, col[1])
    rect(L, x, yb - 7, x + 1, yb, col[2])
    rect(L, x + 6, yb - 7, x + 6, yb, col[0])
    rect(L, x, yb - 7, x + 6, yb - 7, col[2])


def pomo(L, x, y, col, lado=1):
    rect(L, x, y, x + 5, y + 2, CAL_C[2])
    rect(L, x, y + 2, x + 5, y + 2, CAL_C[0])
    rect(L, x + 1, y, x + 3, y + 1, col)
    P(L, x + (6 if lado > 0 else -1), y + 1, HIE[1])


def lampara_colgante(img, cx, y):
    rect(img, cx, 0, cx, y - 1, HIE[1])
    L = capa()
    for i in range(7):
        rect(L, cx - 2 - i * 1.4, y + i, cx + 2 + i * 1.4, y + i, VERDE_P[1] if i < 6 else PAPEL[3])
        P(L, cx - 2 - i * 1.4 + 1, y + i, VERDE_P[3])
    rect(L, cx - 1, y - 2, cx + 1, y - 1, LATON[1])
    elipse(L, cx + 0.5, y + 8.5, 2.5, 2.5, LATON[3])
    sello(img, L, HIE[0])


def taller(mc, telas):
    img = capa()
    rect(img, 0, 0, W - 1, H - 1, LAD[1])
    techo_vigas(img)
    piso_taller(img)
    y0 = T_TECHO + 4
    ladrillos(img, 0, y0, W - 1, T_PISO - 1, 21, luz=0.04)
    # ------------------------------------------------ los dos arcos
    for k, arco in enumerate((ARCO1, ARCO2)):
        cx, a, arr, fl = arco
        R = (a * a + fl * fl) / (2 * fl)
        cy = arr - fl + R
        L = capa()
        if k == 0:
            pared(L, cx - a, 40, cx + a, T_PISO - 1, AMA, 5, luz=0.04)                   # nicho revocado, amarillo
            rect(L, cx - a, 166, cx + a, T_PISO - 1, AMA[1])
            rect(L, cx - a, 166, cx + a, 166, AMA[0])
        else:
            ladrillos(L, cx - a, 40, cx + a, T_PISO - 1, 31, luz=-0.2, junta=c("#b89478"))   # nicho de ladrillo, más hondo
        al = np.array(L)
        for x in range(cx - a, cx + a + 1):
            ya = y_arco(arco, x)
            ya = int(round(ya)) if ya is not None else T_PISO
            al[:ya, x, 3] = 0
        L = Image.fromarray(al, "RGBA")
        img.alpha_composite(L)
        mk = np.zeros((H, W), bool)                                                      # la sombra del intradós
        for x in range(cx - a, cx + a + 1):
            ya = y_arco(arco, x)
            if ya is not None:
                mk[int(round(ya)):int(round(ya)) + 4, x] = True
        mk[int(arr - fl):T_PISO, cx - a:cx - a + 3] = True
        img = oscurecer(img, mk, 0.3, (60, 30, 20))
        arco_de_ladrillo(img, cx, cy, R, R + 9, 40 + k, luz=0.1, y_max=arr + 2)
        for sx in (cx - a - 9, cx + a + 1):                                              # impostas
            rect(img, sx - 1, arr + 2, sx + 9, arr + 4, LAD[4])
            rect(img, sx - 1, arr + 5, sx + 9, arr + 5, LAD[0])
    # ------------------------------------------------ la pared amarilla del mural
    L = capa()
    pared(L, 0, y0, 171, T_PISO - 1, AMA, 2, luz=0.06)
    rect(L, 0, 166, 171, T_PISO - 1, AMA[1])
    rect(L, 0, 166, 171, 166, AMA[0])
    al = np.array(L)
    for y in range(y0, T_PISO):
        for x in range(0, 172):
            borde = min(171 - x, (y - y0) * 1.5, 30)
            if N1[y, x] * 0.8 + N2[y, x] * 0.5 > 0.62 + borde * 0.035 or 171 - x < 2 + N2[y, x] * 5:
                al[y, x, 3] = 0                                                          # el revoque saltado deja ver el ladrillo
    L = Image.fromarray(al, "RGBA")
    mk = np.zeros((H, W), bool)
    mk[1:, 1:] = (al[:-1, :-1, 3] > 0) & (al[1:, 1:, 3] == 0)
    img = oscurecer(img, mk, 0.3, (60, 30, 20))
    img.alpha_composite(L)
    mx, my, mw, mh = MURAL_CAJA
    chico = achicar(mc, mw, mh, 56)
    rect(img, mx - 2, my - 2, mx + mw + 1, my + mh + 1, c("#5a3a22"))                    # guarda pintada
    rect(img, mx - 1, my - 1, mx + mw, my + mh, OC[5])
    img.alpha_composite(chico, (mx, my))
    # debajo del mural: el tablón con los tarros, los rollos de bocetos y la silla de paja
    L = capa()
    rect(L, 18, 170, 86, 172, MADV[3])
    rect(L, 18, 173, 86, 173, MADV[1])
    for x in (22, 80):
        rect(L, x, 174, x + 2, 184, MADV[2])
    for i, (tx, col) in enumerate(((24, OC[3]), (34, TE[1]), (44, AZ[1]), (54, CA[2]), (66, VE[1]))):
        rect(L, tx, 162, tx + 7, 169, CAL_C[1])
        rect(L, tx, 162, tx + 1, 169, CAL_C[3])
        rect(L, tx, 161, tx + 7, 162, col)
        rect(L, tx + 2, 164 + i % 3, tx + 3, 168, col)                                   # chorreadura
    linea(L, [(76, 169), (82, 156)], MADV[4])
    rect(L, 82, 153, 83, 156, SEP)
    sello(img, L)
    L = capa()
    rect(L, 104, 170, 118, 184, MADV[2])                                                 # canasto con rollos
    for y in range(170, 185, 2):
        rect(L, 104, y, 118, y, MADV[3])
    for i, rx in enumerate((105, 109, 113)):
        rect(L, rx, 154 + i * 3, rx + 3, 170, PAPEL[2])
        rect(L, rx, 154 + i * 3, rx, 170, PAPEL[3])
        rect(L, rx + 3, 154 + i * 3, rx + 3, 170, PAPEL[0])
    sello(img, L)
    L = capa()                                                                           # la silla
    rect(L, 142, 150, 143, 186, MADV[2])
    rect(L, 158, 150, 159, 186, MADV[2])
    for y in (153, 159):
        rect(L, 142, y, 159, y + 1, MADV[3])
    rect(L, 140, 170, 161, 173, PAJA_M[1])
    for x in range(140, 162, 2):
        P(L, x, 171, PAJA_M[2])
        P(L, x + 1, 172, PAJA_M[0])
    rect(L, 140, 174, 141, 187, MADV[3])
    rect(L, 160, 174, 161, 187, MADV[1])
    rect(L, 142, 180, 159, 180, MADV[1])
    sello(img, L)
    # ------------------------------------------------ el pilar angosto: la boina colgada de un clavo
    L = capa()
    elipse(L, 177, 112.5, 5, 2.5, c("#22202a"))
    elipse(L, 177, 115, 4, 3, c("#34303c"))
    P(L, 176, 109, c("#22202a"))
    sello(img, L, HIE[0])
    # ------------------------------------------------ nicho 1: las cuatro obras y dibujos
    cajas = {}
    for i, (nombre, (fn, ton, fil, sem)) in enumerate(OBRAS.items()):
        ox, oy = 188 + (i % 2) * 50, 87 + (i // 2) * 38
        mini = enmarcar(achicar(telas[nombre], 40, 29, 32), ton, 3, fil)
        mk = np.zeros((H, W), bool)
        mk[oy + 2:oy + 37, ox + 1:ox + 48] = True
        img = oscurecer(img, mk, 0.25, (60, 30, 10))
        img.alpha_composite(mini, (ox, oy))
        P(img, ox + 23, oy - 1, HIE[0])
        cajas[nombre] = [ox, oy, 46, 35]
    cuadrito(img, 221, 65, 28, 17, MARCO_NEG, t_paisaje(4, tn("#c8b8a0", "#e0d4bc", "#f2ead6"), tn("#b8a888", "#8a7c64", "#5a5044"), "ombu"), 2)
    L = capa()                                                                           # telas apoyadas contra la pared
    rect(L, 190, 164, 212, 184, PAPEL[1])
    rect(L, 192, 166, 210, 182, PAPEL[2])
    rect(L, 200, 164, 201, 184, MADV[3])
    rect(L, 190, 173, 212, 174, MADV[3])
    for y in range(162, 185):
        rect(L, 206 + (184 - y) // 6, y, 228 + (184 - y) // 6, y, dt(OC[3:6], (y - 162) / 22, 0, y))
    rect(L, 214, 168, 226, 172, AZ[2])
    rect(L, 212, 176, 228, 178, VE[1])
    sello(img, L)
    L = capa()                                                                           # el cajón de bastidores
    rect(L, 246, 170, 280, 185, MADV[2])
    rect(L, 246, 170, 280, 171, MADV[4])
    for x in (246, 262, 279):
        rect(L, x, 170, x + 1, 185, MADV[1])
    rect(L, 248, 176, 278, 176, MADV[1])
    for i, bx in enumerate((250, 256, 266, 272)):
        rect(L, bx, 160 - i % 2 * 3, bx + 3, 170, (PAPEL[2], MADV[3], PAPEL[1], MADV[4])[i])
    sello(img, L)
    # ------------------------------------------------ el pilar de la carta
    L = capa()                                                                           # el crucifijo
    rect(L, 314, 48, 316, 76, MADV[1])
    rect(L, 308, 55, 322, 57, MADV[1])
    rect(L, 314, 48, 314, 76, MADV[3])
    rect(L, 308, 55, 322, 55, MADV[3])
    rect(L, 315, 57, 315, 68, PAPEL[2])
    rect(L, 310, 56, 320, 56, PAPEL[2])
    P(L, 315, 54, PAPEL[3])
    sello(img, L, MADV[0])
    carta_del_papa(img)
    cuadrito(img, 304, 137, 22, 28, MARCO_MAD, t_boceto(5, "cristo"), 2)
    cuadrito(img, 290, 60, 14, 18, MARCO_NEG, t_boceto(8, "cruz"), 2)
    cuadrito(img, 327, 62, 13, 16, MARCO_ORO, t_paisaje(2, [], [], "virgen"), 2)
    # ------------------------------------------------ nicho 2: el rincón de trabajo
    cuadrito(img, 388, 62, 40, 28, MARCO_MAD, t_paisaje(1, tn("#e8a060", "#f4c078", "#fbe0a0"), tn("#8e9a52", "#66763a", "#44542e"), "sol"), 3, MARCO_ORO[3])
    cuadrito(img, 356, 76, 24, 22, MARCO_NEG, t_paisaje(3, tn("#7ea4c4", "#a4bccc", "#dce0c8"), tn("#c4b45c", "#8e9a48", "#5e7436"), "ombu"), 2)
    cuadrito(img, 436, 76, 24, 22, MARCO_ORO, t_paisaje(5, tn("#98bcd2", "#c8dcd8", "#f0ecd0"), tn("#d8b878", "#b48c58", "#8a6a3c"), "rancho"), 2)
    L = capa()                                                                           # la repisa con los pigmentos
    rect(L, 350, 110, 466, 111, MADV[3])
    rect(L, 350, 112, 466, 112, MADV[1])
    for x in (356, 458):
        rect(L, x, 113, x + 1, 117, HIE[1])
    for i, (fx, col, alto) in enumerate(((354, c("#d03030"), 7), (361, c("#f0bc3a"), 6), (368, c("#2e50a0"), 8), (375, c("#4c9a4a"), 6),
                                         (382, c("#e8dcc0"), 9), (430, c("#8a3a8a"), 6), (437, c("#c96c3a"), 8), (444, c("#3e5a68"), 7))):
        rect(L, fx, 110 - alto, fx + 4, 109, col)
        rect(L, fx, 110 - alto, fx, 109, tuple(min(255, v + 50) for v in col[:3]) + (255,))
        rect(L, fx, 110 - alto - 1, fx + 4, 110 - alto - 1, CAL_C[1] if i % 2 else LATON[1])
    for i, (lx, col) in enumerate(((452, c("#7a2a22")), (455, c("#2e4a30")), (458, c("#c8b888")), (461, c("#2a3a5a")))):   # libros
        rect(L, lx, 99 + i % 2, lx + 2, 109, col)
    sello(img, L)
    L = capa()                                                                           # bocetos clavados y la paleta colgada
    rect(L, 350, 120, 366, 142, PAPEL[2])
    rect(L, 368, 124, 380, 140, PAPEL[1])
    sello(img, L, c("#8a7a64"))
    t_boceto(2, "cara")(img.crop((351, 121, 366, 142)))
    for (px, py, w_, h_, tipo, s_) in ((351, 121, 15, 21, "cara", 2), (369, 125, 11, 15, "cruz", 4)):
        t = img.crop((px, py, px + w_, py + h_))
        t2 = Image.new("RGBA", t.size, PAPEL[2])
        t_boceto(s_, tipo)(t2)
        img.alpha_composite(t2, (px, py))
    P(img, 358, 120, c("#c03030"))
    P(img, 374, 124, c("#c03030"))
    L = capa()
    elipse(L, 448, 130.5, 10, 8, MADV[3])
    elipse(L, 447, 129.5, 8, 6, MADV[4])
    for (dx, dy, col) in ((-5, -3, c("#d03030")), (-1, -5, c("#f0bc3a")), (3, -4, c("#2e50a0")), (-6, 1, c("#4c9a4a")), (-2, 3, PAPEL[3])):
        rect(L, 448 + dx, 130 + dy, 449 + dx, 131 + dy, col)
    sello(img, L)
    rect(img, 452, 132, 453, 133, LAD[0])
    P(img, 448, 120, HIE[0])
    # la mesa del pintor
    L = capa()
    for y in range(152, 160):
        for x in range(346 - (y - 152) // 3, 470 + (y - 152) // 3):
            P(L, x, y, dt(MADV[2:], 0.5 + (hsh(x // 9, 0, 4) % 3) * 0.12 + (N2[y, x] - 0.5) * 0.4, x, y))
    rect(L, 344, 160, 472, 161, MADV[4])
    rect(L, 344, 162, 472, 167, MADV[2])
    rect(L, 344, 167, 472, 167, MADV[1])
    for x in (346, 466):
        rect(L, x, 168, x + 4, 189, MADV[2])
        rect(L, x, 168, x, 189, MADV[3])
    rect(L, 351, 180, 465, 181, MADV[1])
    for (sx, sy, col) in ((372, 155, c("#d03030")), (380, 157, c("#f0bc3a")), (436, 154, c("#2e50a0")), (458, 157, PAPEL[3]), (350, 163, c("#4c9a4a")), (432, 164, c("#d03030"))):
        rect(L, sx, sy, sx + 2, sy, col)                                                 # manchas de pintura
        P(L, sx + 1, sy + 1, col)
    frasco_pinceles(L, 350, 157, VIDRIO[1:], 5, 1)
    frasco_pinceles(L, 360, 158, tn("#8a4a2a", "#b86a3a", "#d88e56"), 4, 2)
    frasco_pinceles(L, 462, 157, CAL_C[1:], 4, 3)
    for i, (px, py, col) in enumerate(((370, 153, c("#d03030")), (378, 155, c("#2e50a0")), (432, 156, c("#f0bc3a")), (441, 153, c("#4c9a4a")),
                                       (448, 156, c("#c96c3a")), (372, 158, PAPEL[3]))):
        pomo(L, px, py, col, 1 if i % 2 else -1)
    rect(L, 455, 144, 458, 157, c("#3c6a4a"))                                            # la trementina
    rect(L, 456, 140, 457, 143, c("#3c6a4a"))
    P(L, 455, 146, c("#8ab49a"))
    rect(L, 456, 139, 457, 139, MADV[4])
    for y in range(158, 174):                                                            # el trapo, colgando del borde
        for x in range(438, 448 - (y - 158) // 5):
            P(L, x, y, dt(TRAPO, 0.4 + ((x + y // 2) % 4) * 0.15, x, y))
    for (sx, sy, col) in ((440, 162, c("#d03030")), (443, 167, c("#2e50a0")), (441, 170, c("#f0bc3a"))):
        rect(L, sx, sy, sx + 1, sy + 1, col)
    sello(img, L)
    L = capa()                                                                           # debajo de la mesa: el balde y un cajón
    rect(L, 354, 172, 364, 186, CAL_C[0])
    rect(L, 354, 172, 356, 186, CAL_C[2])
    rect(L, 353, 171, 365, 172, CAL_C[1])
    rect(L, 438, 174, 460, 187, MADV[1])
    rect(L, 438, 174, 460, 175, MADV[3])
    rect(L, 448, 174, 449, 187, MADV[0])
    sello(img, L)
    mk = np.zeros((H, W), bool)
    mk[168:190, 351:466] = True
    img = oscurecer(img, mk, 0.22, (30, 15, 15))
    # ------------------------------------------------ luces
    lampara_colgante(img, 90, 50)
    lampara_colgante(img, 406, 40)
    for (lx, ly, r, f) in ((90, 64, 96, 0.10), (406, 56, 80, 0.10)):
        img = tinte(img, lambda x, y: math.hypot(x - lx, (y - ly) * 1.2) < r and y > T_TECHO + 3, (255, 224, 150), f,
                    (lx - r, T_TECHO, lx + r, min(H - 1, ly + r)))
        img = tinte(img, lambda x, y: math.hypot(x - lx, (y - ly) * 1.2) < r * 0.55 and y > T_TECHO + 3, (255, 236, 180), f,
                    (lx - r, T_TECHO, lx + r, min(H - 1, ly + r)))
    img = tinte(img, lambda x, y: y > 214 + x * 0.04 and y < 240 + x * 0.3 and x < 40 + (y - 214) * 0.7, (214, 228, 240), 0.16,
                (0, 200, 70, 262))                                                       # la claridad fría de la puerta
    yy, xx = np.mgrid[0:H, 0:W]
    viñ = ((np.abs(xx - 240) / 240) ** 3 * 0.5 + np.clip((yy - 236) / 34, 0, 1) * 0.3 + np.clip((T_TECHO + 26 - yy) / 26, 0, 1) * 0.3)
    a = np.array(img).astype(float)
    b4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
    paso = np.floor(viñ * 6 + (np.tile(b4, (H // 4 + 1, W // 4))[:H, :W] + 0.5) / 16) / 6 * 0.38
    a[:, :, :3] = a[:, :, :3] * (1 - paso[:, :, None]) + np.array([30, 16, 20]) * paso[:, :, None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    # ------------------------------------------------ capas: el atril con el lienzo en blanco y el banquito
    capas = {}
    ax, ab = ATRIL
    L = capa()
    linea(L, [(ax + 2, ab - 66), (ax + 9, ab - 8)], MADV[1], 2)                          # pata de atrás
    for lado in (-1, 1):
        linea(L, [(ax + lado * 4, ab - 68), (ax + lado * 13, ab)], MADV[2], 3)
        linea(L, [(ax + lado * 4 - 1, ab - 68), (ax + lado * 13 - 1, ab)], MADV[3], 1)
    rect(L, ax - 1, ab - 74, ax + 1, ab - 20, MADV[2])                                   # mástil
    rect(L, ax - 1, ab - 74, ax - 1, ab - 20, MADV[4])
    rect(L, ax - 16, ab - 62, ax + 16, ab - 20, PAPEL[3])                                # el lienzo en blanco
    for y in range(ab - 62, ab - 19):
        for x in range(ax - 16, ax + 17):
            v = 0.85 - (x - ax + 16) * 0.008 + (N3[y, x] - 0.5) * 0.3
            P(L, x, y, dt(PAPEL[1:], v, x, y))
    rect(L, ax + 16, ab - 62, ax + 16, ab - 20, PAPEL[0])
    rect(L, ax - 16, ab - 20, ax + 16, ab - 20, PAPEL[0])
    rect(L, ax - 4, ab - 65, ax + 4, ab - 63, MADV[3])                                   # la mordaza de arriba
    rect(L, ax - 18, ab - 19, ax + 18, ab - 17, MADV[3])                                 # la bandeja
    rect(L, ax - 18, ab - 16, ax + 18, ab - 16, MADV[1])
    rect(L, ax - 12, ab - 21, ax - 6, ab - 20, c("#2e50a0"))                             # un pincel y un pomo en la bandeja
    rect(L, ax + 6, ab - 21, ax + 13, ab - 21, MADV[4])
    P(L, ax + 14, ab - 21, SEP)
    rect(L, ax - 11, ab - 9, ax + 11, ab - 8, MADV[2])                                   # travesaño
    capas["taller_atril"] = recortar(contornear(L), ab)
    lienzo = [ax - 16, ab - 62, 33, 42]
    bx, bb = BANCO
    L = capa()
    rect(L, bx - 8, bb - 17, bx + 8, bb - 15, MADV[3])
    rect(L, bx - 8, bb - 14, bx + 8, bb - 14, MADV[1])
    for lado in (-1, 1):
        linea(L, [(bx + lado * 5, bb - 13), (bx + lado * 7, bb)], MADV[2], 2)
    rect(L, bx - 5, bb - 6, bx + 5, bb - 6, MADV[1])
    rect(L, bx - 5, bb - 20, bx + 3, bb - 18, TRAPO[1])                                  # un trapo arriba
    rect(L, bx - 3, bb - 20, bx - 2, bb - 19, c("#d03030"))
    capas["taller_banco"] = recortar(contornear(L), bb)
    mk = np.zeros((H, W), bool)                                                          # sombras de las capas en el piso
    for (sx, sy, rx) in ((ax, ab, 17), (bx, bb, 10)):
        mk |= ((xx - sx) / rx) ** 2 + ((yy - sy) / 3.5) ** 2 < 1
    img = oscurecer(img, mk, 0.28, (30, 15, 15))
    return img, capas, {"mural": list(MURAL_CAJA), "carta": list(CARTA), "lienzo": lienzo, "obras": cajas}


# ----------------------------------------------------------------------------- previews y salida
def hoja_obras(mc, mb, obras, balds):
    hoja = Image.new("RGBA", (MW * 2 + 12, MH + 120 + 64 + 20), c("#4a2f2a"))
    hoja.alpha_composite(mb, (4, 4))
    hoja.alpha_composite(mc, (MW + 8, 4))
    d = ImageDraw.Draw(hoja)
    for (x, y, w, h) in PANELES.values():
        d.line([(4 + x + w - 1, 4 + y), (4 + x + w - 1, 4 + y + 5)], fill=(255, 60, 200, 255))
    for i, im in enumerate(obras):
        hoja.alpha_composite(im, (4 + i * 164, MH + 8))
    for i, im in enumerate(balds):
        hoja.alpha_composite(im, (4 + i * 68, MH + 132))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def preview(ca, cc, ta, tc):
    pers = RAIZ / "personajes"
    rena = cuadro(pers / "rena_invierno" / "rena_invierno_quieta_abajo.png")
    oco = cuadro(pers / "oco_invierno" / "oco_invierno_quieto_abajo.png")
    rena_a = cuadro(pers / "rena_invierno" / "rena_invierno_quieta_arriba.png")
    p1 = componer(ca, cc, [(rena, MARCAS_CALLE["baldosa_5"][0], MARCAS_CALLE["baldosa_5"][1] + 10), (oco, 286, 226),
                           (oco, *MARCAS_CALLE["entrada"]), (rena, *MARCAS_CALLE["puerta_taller"])])
    p2 = componer(ta, tc, [(rena_a, *MARCAS_TALLER["atril"]), (oco, *MARCAS_TALLER["obras"]), (rena, *MARCAS_TALLER["mural"]),
                           (oco, *MARCAS_TALLER["entrada"]), (oco, *MARCAS_TALLER["pintor"]), (rena, *MARCAS_TALLER["carta"])])
    for (im, marcas, lim) in ((p1, MARCAS_CALLE, LIM_CALLE), (p2, MARCAS_TALLER, LIM_TALLER)):
        d = ImageDraw.Draw(im)
        d.rectangle([lim[0], lim[1], lim[0] + lim[2] - 1, lim[1] + lim[3] - 1], outline=(255, 255, 0, 255))
        for (x, y) in marcas.values():
            punto(im, x, y)
    hoja = Image.new("RGBA", (W * 2 + 4, H), c("#4a2f2a"))
    hoja.alpha_composite(p1, (0, 0))
    hoja.alpha_composite(p2, (W + 4, 0))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    lz = mural()
    mc, mb = color_de(lz), boceto_de(lz)
    mc.save(SALIDA / "mural_color.png")
    mb.save(SALIDA / "mural_boceto.png")
    (SALIDA / "mural.json").write_text(json.dumps(
        {"tamano": [MW, MH], "orden": list(PANELES), "paneles": PANELES}, indent=2, ensure_ascii=False) + "\n")
    telas, obras = {}, []
    for nombre, (fn, ton, fil, sem) in OBRAS.items():
        telas[nombre] = oleo(fn(), sem)
        obras.append(enmarcar(telas[nombre], ton, 8, fil))
        obras[-1].save(SALIDA / f"obra_{nombre}.png")
    balds = [baldosa(i) for i in range(8)]
    for i, im in enumerate(balds):
        im.save(SALIDA / f"baldosa_{i + 1}.png")
    ca, cc = calle(balds)
    ta, tc, anclas = taller(mc, telas)
    ca.save(SALIDA / "calle.png")
    ta.save(SALIDA / "taller.png")
    ax, ab = ATRIL
    bx, bb = BANCO
    obst = {"calle": [[ARBOL_X - 5, CORDON_Y - 6, 11, 6], [FAROL_X - 4, CORDON_Y - 5, 9, 5]],
            "taller": [[ax - 15, ab - 6, 31, 7], [bx - 8, bb - 5, 17, 6]]}
    pos = {}
    for clave, lim, marcas, capas in (("calle", LIM_CALLE, MARCAS_CALLE, cc), ("taller", LIM_TALLER, MARCAS_TALLER, tc)):
        e = {"limites": lim, "marcas": marcas, "capas": {}, "obstaculos": obst[clave]}
        for n, (im, esquina, orden) in capas.items():
            im.save(SALIDA / "capas" / f"{n}.png")
            e["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
            print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
        pos[clave] = e
    pos["calle"]["baldosas"] = {f"baldosa_{i + 1}": {"motivo": BALDOSAS[i][0],
                                                     "caja": [cc_ * BW, VEREDA_Y + ff * BH, BW - 1, BH - 1]}
                                for i, (cc_, ff) in enumerate(BALD_CELDAS)}
    pos["taller"]["anclas"] = anclas
    (SALIDA / "posiciones.json").write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    preview(ca, cc, ta, tc).save(SALIDA / "preview_areco.png")
    hoja_obras(mc, mb, obras, balds).save(SALIDA / "preview_obras.png")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
