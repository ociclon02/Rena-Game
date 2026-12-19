#!/usr/bin/env python3
"""Las calles de Lote 20 (Villa Ángela, Chaco) para el nivel "Chaco 1".

Genera en arte/escenarios/chaco/:
  calle_1.png, calle_2.png      el piso, las casas y el muro (480x270), SIN sombras proyectadas
  capas/*.png                   copas de árboles (con tronco), la galería de la casa C, postes altos
  posiciones.json               dónde va cada capa, árboles, casas, aleros y límites
  silla_madera.png, silla_plastico.png, vecina_sentada.png, termo.png, sol.png
  preview_chaco.png, preview_chaco_x3.png

Lo real (docs/zonas/chaco.md): calles de tierra, sol impresionante, casas chiquititas de ladrillo,
muy poquita sombra, la gente saca sillas afuera. Todo lo demás es ambientación.

Las sombras de árboles y casas NO se pintan acá: las dibuja el juego y las mueve con la hora.
Sólo hay sombra de contacto (1-2 px) y la penumbra de la pared bajo los aleros.

Uso:  python3 arte/fuentes/escenario_chaco.py
"""
from pathlib import Path
import json
import math
import random

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "chaco"
W, H = 480, 270
CALLE_Y0 = 150            # donde empieza la calle (se camina de y=150 a y=255)
LIMITES = [0, 150, 480, 105]
HORIZONTE = 54


def c(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def tn(*hs):
    return [c(h) for h in hs]


# ----------------------------------------------------------------------------- paleta (calor)
CONT = c("#4a2f2a")
CONT_V = c("#3a4428")                                              # contorno de plantas: oliva oscuro
TIERRA = tn("#c48556", "#dca572", "#ecc08c", "#f8dcae", "#fff0cf")  # calle: ocre colorado, blanqueado de sol
PATIO = tn("#b8744a", "#cf9160", "#e0aa78", "#efc594")              # tierra de los fondos, más colorada
LADR = tn("#8c4326", "#b65a2e", "#d2733c", "#e8935a", "#f6b47c")    # ladrillo sin revocar
JUNTA = c("#e9bd94")
CHAPA = tn("#6c787c", "#93a0a2", "#bcc7c6", "#e4ebe6", "#ffffff")
OXIDO = tn("#8a4a2c", "#b46a3c", "#cf8a54")
CEMENTO = tn("#8f877c", "#b3aa9c", "#d2c9b8", "#ebe3d2")
CAL = tn("#cdbfa8", "#e9decb", "#f8f1e2", "#ffffff")                # blanco gastado
CELE = tn("#4f88a8", "#72aac4", "#9ccbdc", "#c9e6ee")               # celeste de escuela
SECO = tn("#4a5a34", "#6f8040", "#9aa654", "#c8cc7c")               # verde seco (algarrobo)
VERDE = tn("#3c6240", "#5c8848", "#8aae58", "#bcd080")              # verde de planta regada
PAJA = tn("#b0923e", "#d2b458", "#e8d07c", "#f6e6a8")               # pasto seco
MADERA = tn("#4a2f2a", "#6b3e2e", "#9c5b3a", "#c98552", "#e8b07a")
PALO = tn("#5a4636", "#806650", "#a88a6c", "#c8ac8c")               # madera vieja, gris de sol
TRONCO = tn("#3a2a22", "#5c4434", "#86684e", "#ae8e6c")
HIERRO = tn("#2e2424", "#4a3a38", "#6e5c58")
ROJO = tn("#8f2f3a", "#cf4a4a", "#ee7d6e")
AZUL = tn("#2f4f8a", "#4a78b8", "#7fa8dc")
AMAR = tn("#c98a2a", "#f2c14e", "#f7d97e")
ROSA = tn("#b8507c", "#e284a8", "#f6b8cc")
NEGRO = c("#2e1f1f")
PIEL = tn("#a86a4c", "#c98a64", "#e0a882")


# ----------------------------------------------------------------------------- utilidades
def P(img, x, y, col):
    x, y = int(x), int(y)
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    if x1 < x0 or y1 < y0:
        return
    ImageDraw.Draw(img).rectangle([x0, y0, x1, y1], fill=col)


def linea(img, pts, col, ancho=1):
    ImageDraw.Draw(img).line(pts, fill=col, width=ancho)


def capa(w=W, h=H):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def pegar(img, lay, x0=0, y0=0):
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(lay.width, img.width - x0), min(lay.height, img.height - y0)
    if ex <= sx or ey <= sy:
        return
    img.alpha_composite(lay.crop((sx, sy, ex, ey)), (x0 + sx, y0 + sy))


def contornear(lay, col=CONT):
    a = np.array(lay)
    op = a[:, :, 3] > 0
    p = np.pad(op, 1)
    vec = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[vec & ~op] = col
    return Image.fromarray(a, "RGBA")


def hsh(x, y, s=0):
    return ((int(x) * 73856093) ^ (int(y) * 19349663) ^ (int(s) * 83492791)) & 1023


def ruido(w, h, esc, semilla):
    r = np.random.RandomState(semilla)
    g = r.rand(h // esc + 3, w // esc + 3)
    ys, xs = np.arange(h) / esc, np.arange(w) / esc
    yi, xi = ys.astype(int), xs.astype(int)
    fy, fx = (ys - yi)[:, None], (xs - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]
    d, e = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (d * (1 - fx) + e * fx) * fy


def manchon(img, circ, tonos, borde=None, grano=0.2, sem=0, umbr=(-0.38, 0.2, 0.68)):
    """Masa de hojas: elipses encimadas, iluminadas desde arriba a la izquierda."""
    cs = [(q[0], q[1], q[2], q[3] if len(q) > 3 else q[2]) for q in circ]
    x0 = int(math.floor(min(q[0] - q[2] for q in cs))) - 1
    x1 = int(math.ceil(max(q[0] + q[2] for q in cs))) + 1
    y0 = int(math.floor(min(q[1] - q[3] for q in cs))) - 1
    y1 = int(math.ceil(max(q[1] + q[3] for q in cs))) + 1
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    V = np.full(yy.shape, -9.0)
    M = np.zeros(yy.shape, bool)
    for cx, cy, rx, ry in cs:
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        v = (cx - xx) * 0.5 / rx + (cy - yy) * 0.85 / ry
        V[m] = v[m]
        M |= m
    hh = ((xx * 73856093) ^ (yy * 19349663) ^ (sem * 83492791)) & 1023
    V = V + (hh / 1023.0 - 0.5) * 2 * grano
    idx = np.minimum(np.digitize(V, umbr), len(tonos) - 1)
    out = np.zeros(yy.shape + (4,), np.uint8)
    out[M] = np.array(tonos, np.uint8)[idx[M]]
    if borde is not None:
        p = np.pad(M, 1)
        dentro = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        out[M & ~dentro] = borde
    pegar(img, Image.fromarray(out, "RGBA"), x0, y0)
    return x0, y0, M


def puntos_en(info, n, R, margen=2, sep=4):
    x0, y0, M = info
    m = M.copy()
    for _ in range(margen):
        p = np.pad(m, 1)
        m = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:] & m
    ys, xs = np.nonzero(m)
    cand = list(zip(xs.tolist(), ys.tolist()))
    R.shuffle(cand)
    pts = []
    for x, y in cand:
        if all((x - a) ** 2 + (y - b) ** 2 >= sep * sep for a, b in pts):
            pts.append((x, y))
            if len(pts) >= n:
                break
    return [(x + x0, y + y0) for x, y in pts]


def multiplicar(img, caja, f):
    """Oscurece (o aclara) un rectángulo: penumbra de pared bajo un alero."""
    x0, y0, x1, y1 = caja
    a = np.array(img).astype(float)
    a[y0:y1 + 1, x0:x1 + 1, :3] *= np.array(f)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def sprite(filas, pal, cont=None):
    """Grilla de letras -> imagen. '.' es transparente."""
    im = capa(len(filas[0]), len(filas))
    for j, fila in enumerate(filas):
        for i, ch in enumerate(fila):
            if ch != ".":
                im.putpixel((i, j), pal[ch])
    if cont is not None:
        g = capa(im.width + 2, im.height + 2)
        g.alpha_composite(im, (1, 1))
        im = contornear(g, cont)
    return im


def poner(img, spr, x, yb, espejo=False):
    """Pega un sprite con el centro de abajo en (x, yb)."""
    if espejo:
        spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
    pegar(img, spr, int(x) - spr.width // 2, int(yb) - spr.height + 1)


# ----------------------------------------------------------------------------- cielo y suelo
def cielo(img, R, numero):
    bandas = tn("#a9d8e4", "#bfe2e6", "#d3ebe4", "#e6f1dc", "#f4f3d2", "#fdf3c8", "#fff8dc")
    a = np.array(img)
    for y in range(HORIZONTE + 2):
        t = (y / (HORIZONTE + 1)) ** 0.8 * (len(bandas) - 1)
        i = int(t)
        f = t - i
        for x in range(W):
            k = i + (1 if (hsh(x, y, 5) / 1023.0) < f and i < len(bandas) - 1 else 0)
            a[y, x] = bandas[min(k, len(bandas) - 1)]
    img = Image.fromarray(a, "RGBA")
    # nubes: pocas, finitas, deshilachadas (no va a llover)
    for _ in range(3):
        cx, cy = R.randint(40, W - 40), R.randint(8, 30)
        for k in range(R.randint(3, 5)):
            x0 = cx + R.randint(-22, 14)
            largo = R.randint(10, 30)
            rect(img, x0, cy + k, x0 + largo, cy + k, c("#ffffff") if k < 2 else c("#f2f6ea"))
    return img


def monte(img, R, numero):
    """El horizonte: una línea de monte chato, lavada por la resolana, con palmas y un tanque lejos."""
    lejos = tn("#b5c298", "#c6d0a4", "#d9dfb6")
    y0 = HORIZONTE
    for x in range(-4, W + 4, 3):
        h = 3 + int(3 * ruido(W + 8, 1, 14, 70 + numero)[0, x + 4] * 2) + R.randint(0, 2)
        rx = R.randint(3, 6)
        ImageDraw.Draw(img).ellipse([x - rx, y0 - h - 2, x + rx, y0 + 3], fill=lejos[0 if R.random() < 0.5 else 1])
    for _ in range(60):
        x = R.randint(0, W - 1)
        P(img, x, y0 - R.randint(1, 6), lejos[2])
    for px in ([70, 96, 342, 420] if numero == 1 else [30, 180, 204, 448]):     # palmas caranday
        px += R.randint(-4, 4)
        alto = R.randint(9, 13)
        rect(img, px, y0 - alto, px, y0, c("#a3aa86"))
        for dx, dy in ((-3, 1), (-2, -1), (0, -2), (2, -1), (3, 1), (-1, 0), (1, 0)):
            P(img, px + dx, y0 - alto + dy, c("#93a57a"))
    tx = 300 if numero == 1 else 110                                            # tanque de agua del pueblo
    rect(img, tx, y0 - 15, tx + 6, y0 - 10, c("#c9cfc0"))
    rect(img, tx, y0 - 15, tx + 6, y0 - 15, c("#e6eadc"))
    rect(img, tx + 6, y0 - 15, tx + 6, y0 - 10, c("#aab2a2"))
    for dx in (0, 6):
        rect(img, tx + dx, y0 - 9, tx + dx, y0, c("#aab2a2"))
    linea(img, [(tx, y0 - 2), (tx + 6, y0 - 9)], c("#aab2a2"))


def suelo(img, R, numero):
    """Toda la tierra: el campo seco del fondo, los patios y la calle."""
    yy, xx = np.mgrid[0:H, 0:W]
    n = 0.6 * ruido(W, H, 30, 10 + numero) + 0.4 * ruido(W, H, 8, 20 + numero)
    fino = ((xx * 73856093) ^ (yy * 19349663)) & 1023
    n2 = n + (fino / 1023.0 - 0.5) * 0.10
    a = np.array(img)
    # --- patios y campo (arriba de la calle)
    ip = np.where(n2 > 0.64, 3, np.where(n2 > 0.50, 2, np.where(n2 > 0.36, 1, 0)))
    pal = np.array(PATIO, np.uint8)
    a[HORIZONTE:] = pal[ip[HORIZONTE:]]
    # --- la calle: más clara, pisada; el centro casi blanco de sol
    borde = CALLE_Y0 - 4 + np.round(2.0 * np.sin(xx / 23.0 + numero) + 1.5 * np.sin(xx / 7.0 + 2 * numero))
    calle = yy >= borde
    centro = np.clip(1 - np.abs((yy - 204) / 56.0), 0, 1)
    v = n2 * 0.75 + 0.42 * centro
    it = np.where(v > 0.80, 4, np.where(v > 0.60, 3, np.where(v > 0.33, 2, 1)))
    palt = np.array(TIERRA, np.uint8)
    a[calle] = palt[it[calle]]
    # franja de transición con dither entre patio y calle
    for dy in (0, 1):
        fila = (yy == borde + dy) & (((xx + dy) % 2) == 0)
        a[fila] = PATIO[3]
    # --- campo del fondo: pasto seco y los surcos del algodón
    campo = (yy >= HORIZONTE) & (yy < 98)
    ps = 0.5 * ruido(W, H, 18, 50 + numero) + 0.5 * ruido(W, H, 5, 60 + numero)
    lim = 0.36 + 0.004 * (yy - HORIZONTE)
    seco = campo & (ps > lim)
    ipj = np.where(ps > lim + 0.22, 3, np.where(ps > lim + 0.10, 2, 1))
    a[seco] = np.array(PAJA, np.uint8)[ipj[seco]]
    img = Image.fromarray(a, "RGBA")
    rect(img, 0, HORIZONTE, W - 1, HORIZONTE, c("#d6c890"))
    for y in range(HORIZONTE + 3, HORIZONTE + 16, 3):                            # algodonal
        for x in range((y * 5) % 4, W, 4):
            if hsh(x, y, numero) % 5:
                P(img, x, y, c("#8c9a58"))
                if hsh(x, y, 9) % 3 == 0:
                    P(img, x, y - 1, c("#ffffff"))
    return img, calle


def mata_seca(img, x, y, R, grande=False):
    """Matita de pasto seco: tres o cuatro hebras."""
    t = PAJA
    P(img, x, y, t[0])
    P(img, x - 1, y - 1, t[1])
    P(img, x + 1, y - 1, t[2])
    P(img, x, y - 2, t[2])
    if grande:
        P(img, x - 2, y - 2, t[2])
        P(img, x + 2, y - 2, t[1])
        P(img, x + 1, y - 3, t[3])
        P(img, x - 1, y - 3, t[2])
        P(img, x + 1, y, t[0])
        if R.random() < 0.5:
            P(img, x - 1, y - 4, SECO[2])


def yuyo(img, x, y, R):
    """Yuyo verde seco, bajito."""
    info = manchon(img, [(x, y - 2, R.uniform(2.5, 4.5), R.uniform(2, 3))], SECO, CONT_V, sem=R.randint(0, 999))
    return info


def piedrita(img, x, y, R):
    P(img, x, y, c("#b98058"))
    P(img, x + 1, y, c("#a06a48"))
    P(img, x, y - 1, TIERRA[4])
    if R.random() < 0.4:
        P(img, x + 1, y - 1, TIERRA[3])


def detalles_calle(img, R, numero, libres=()):
    """Huellas, grietas, piedritas, polvo y pastito seco en los bordes."""
    def libre(x, y):
        return not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in libres)
    # huellas de carro y de moto: dos surcos que cruzan toda la calle, ondulando
    for base, fase in ((196, 0.0), (214, 0.6)):
        for x in range(W):
            y = base + round(2.5 * math.sin(x / 55.0 + fase + numero) + 1.2 * math.sin(x / 17.0 + fase * 3))
            k = hsh(x // 3, base, numero) % 10
            if k < 7:
                P(img, x, y, TIERRA[1] if k < 5 else TIERRA[2])
                P(img, x, y + 1, TIERRA[4])
            if k == 0:
                P(img, x, y - 1, TIERRA[1])
    for _ in range(2):                                                           # huella finita de bici
        y0, ph = R.randint(165, 240), R.uniform(0, 6)
        for x in range(W):
            y = y0 + round(4 * math.sin(x / 40.0 + ph))
            if hsh(x // 2, y0, 3) % 4 > 0:
                P(img, x, y, TIERRA[2] if img.getpixel((x, min(H - 1, y)))[:3] != TIERRA[2][:3] else TIERRA[1])
    for _ in range(46):                                                          # rayitas de polvo claro
        x, y = R.randint(0, W - 14), R.randint(160, 250)
        largo = R.randint(4, 12)
        for i in range(largo):
            P(img, x + i, y, TIERRA[4] if R.random() < 0.8 else TIERRA[3])
    for _ in range(11):                                                          # grietas de barro seco
        x, y = R.randint(10, W - 14), R.randint(160, 250)
        col = TIERRA[0]
        for i in range(R.randint(3, 6)):
            P(img, x + i, y + (i // 2) % 2, col)
        P(img, x + 2, y - 1, col)
        P(img, x + 3, y - 2, col)
        if R.random() < 0.5:
            P(img, x + 1, y + 2, col)
            P(img, x, y + 3, col)
    for _ in range(54):
        x, y = R.randint(2, W - 4), R.randint(154, 266)
        piedrita(img, x, y, R)
    for _ in range(170):                                                         # granitos
        x, y = R.randint(0, W - 1), R.randint(152, H - 1)
        P(img, x, y, TIERRA[1] if R.random() < 0.5 else TIERRA[4])
    # pasto seco: tupido contra las casas y en la banquina de abajo, ralo hacia el medio
    for _ in range(600):
        x = R.randint(0, W - 1)
        t = R.random()
        if t < 0.42:
            y = int(CALLE_Y0 - 4 + abs(R.gauss(0, 5)))
        elif t < 0.9:
            y = int(H - 1 - abs(R.gauss(0, 7)))
        else:
            y = R.randint(160, 250)
        if not (CALLE_Y0 - 5 <= y < H) or not libre(x, y):
            continue
        mata_seca(img, x, y, R, grande=R.random() < 0.3 and (y < 158 or y > 256))
    for _ in range(16):                                                          # yuyos en la banquina
        x, y = R.randint(4, W - 4), R.randint(260, 269)
        yuyo(img, x, y, R)
    for _ in range(14):                                                          # hojitas secas
        x, y = R.randint(0, W - 2), R.randint(156, 262)
        P(img, x, y, c("#b0703c"))
        P(img, x + 1, y, c("#cf8a4a"))
    return img


# ----------------------------------------------------------------------------- construcción
def ladrillos(L, x0, y0, x1, y1, sem=0, tonos=LADR, junta=JUNTA):
    for y in range(y0, y1 + 1):
        fila, sub = (y - y0) // 3, (y - y0) % 3
        off = 3 if fila % 2 else 0
        for x in range(x0, x1 + 1):
            k = (x - x0 + off) % 7
            if sub == 2:
                col = junta if hsh(x // 2, fila, sem) % 6 else tonos[3]
            elif k == 6:
                col = junta if hsh(x, y, sem) % 5 else tonos[3]
            else:
                h = hsh((x - x0 + off) // 7, fila, sem + 3) % 100
                col = tonos[2] if h < 46 else tonos[1] if h < 72 else tonos[3] if h < 92 else tonos[0]
                if sub == 0 and h >= 20 and col == tonos[2]:
                    col = tonos[3] if hsh(x, y, sem) % 3 == 0 else col
            P(L, x, y, col)


def revoque(L, R, x0, y0, x1, y1, ton=CAL):
    """Un parche de revoque viejo encima del ladrillo (bordes rotos)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            bx = min(x - x0, x1 - x)
            by = min(y - y0, y1 - y)
            if min(bx, by) == 0 and hsh(x, y, 7) % 3 == 0:
                continue
            h = hsh(x // 3, y // 2, 11) % 10
            P(L, x, y, ton[1] if h < 6 else ton[2] if h < 9 else ton[0])


def techo_chapa(L, x0, x1, y0, y1, sem=0, oxido=0.5, cosas=True, R=None):
    """Techo de chapa acanalada visto desde arriba: ondas verticales, chapas encimadas, óxido,
    brillo de sol y los ladrillos/cubiertas que la sostienen contra el viento."""
    nr = ruido(x1 - x0 + 2, y1 - y0 + 2, 9, 300 + sem)
    for y in range(y0, y1 + 1):
        ins = (y1 - y) // 6
        for x in range(x0 + ins, x1 - ins + 1):
            k = (x - x0) % 3
            hoja = (x - x0) // 17
            col = CHAPA[3] if k == 0 else CHAPA[2] if k == 1 else CHAPA[1]
            if (x - x0) % 17 == 16:
                col = CHAPA[0]
            v = nr[y - y0, x - x0] + (hsh(hoja, 0, sem) % 100) / 400.0
            if v > 1.0 - oxido * 0.42:
                col = OXIDO[2] if k == 0 else OXIDO[1] if k == 1 else OXIDO[0]
            elif v > 0.93 - oxido * 0.42 and k != 0:
                col = OXIDO[2]
            elif v < 0.30 and k == 0:
                col = CHAPA[4]                                     # el sol rebotando
            P(L, x, y, col)
    ins = (y1 - y0) // 6
    ym = (y0 + y1) // 2 + 1                                        # solape entre dos hileras de chapas
    for x in range(x0 + (y1 - ym) // 6, x1 - (y1 - ym) // 6 + 1):
        if (x - x0) % 3 != 0:
            P(L, x, ym, CHAPA[0])
        P(L, x, ym + 1, CHAPA[4] if (x - x0) % 3 == 0 else CHAPA[3])
    rect(L, x0 + ins, y0, x1 - ins, y0, CHAPA[4])
    rect(L, x0, y1, x1, y1, CHAPA[0])                              # canto de adelante
    rect(L, x0, y1 - 1, x1, y1 - 1, CHAPA[4])
    if cosas and R is not None:
        for _ in range(max(2, (x1 - x0) // 28)):
            x, y = R.randint(x0 + 8, x1 - 12), R.randint(y0 + 2, y1 - 5)
            if R.random() < 0.7:                                   # ladrillo
                rect(L, x, y, x + 4, y + 1, LADR[2])
                rect(L, x, y, x + 4, y, LADR[4])
                rect(L, x, y + 2, x + 4, y + 2, CHAPA[0])
            else:                                                  # cubierta vieja
                rect(L, x, y, x + 6, y + 3, NEGRO)
                rect(L, x + 2, y + 1, x + 4, y + 2, CHAPA[1])
                rect(L, x + 1, y, x + 5, y, c("#5a4a4a"))


def puerta(L, cx, yb, ton, ancho=16, alto=42, tipo="tablas", R=None):
    x0, x1, y0 = cx - ancho // 2, cx + ancho // 2 - 1, yb - alto
    rect(L, x0 - 2, y0 - 3, x1 + 2, y0 - 1, CEMENTO[2])            # dintel
    rect(L, x0 - 2, y0 - 1, x1 + 2, y0 - 1, CEMENTO[0])
    rect(L, x0 - 1, y0, x1 + 1, yb - 1, MADERA[1])                 # marco
    if tipo == "tablas":
        rect(L, x0, y0 + 1, x1, yb - 1, ton[1])
        for x in range(x0, x1 + 1):
            k = (x - x0) % 4
            if k == 3:
                rect(L, x, y0 + 1, x, yb - 1, ton[0])
            elif k == 0:
                rect(L, x, y0 + 1, x, yb - 1, ton[2])
        for y in (y0 + 6, yb - 8):                                 # travesaños
            rect(L, x0, y, x1, y, ton[0])
            rect(L, x0, y - 1, x1, y - 1, ton[2])
        for _ in range(6):                                         # pintura saltada
            x, y = R.randint(x0, x1), R.randint(y0 + 2, yb - 2)
            P(L, x, y, PALO[2])
            P(L, x, y + 1, PALO[3])
        rect(L, x1 - 2, yb - 18, x1 - 1, yb - 17, HIERRO[0])       # picaporte
        P(L, x1 - 2, yb - 18, CHAPA[3])
    elif tipo == "cortina":
        rect(L, x0, y0 + 1, x1, yb - 1, c("#4a2f2a"))              # adentro, fresco y oscuro
        rect(L, x0, yb - 6, x1, yb - 1, c("#6b4436"))
        # cortina de tela floreada, corrida y atada a un costado
        for y in range(y0 + 1, yb - 2):
            t = (y - y0) / alto
            ancho_c = int(ancho * (0.78 - 0.5 * min(1, t * 1.6))) if t < 0.62 else int(ancho * 0.30 + (t - 0.62) * 8)
            for x in range(x0, min(x1, x0 + ancho_c) + 1):
                k = (x - x0 + (y // 5)) % 4
                col = ton[2] if k == 0 else ton[1] if k < 3 else ton[0]
                P(L, x, y, col)
            if (y * 3) % 7 == 0:
                P(L, x0 + 1 + (y % 4), y, AMAR[2])
            if (y * 5) % 9 == 0:
                P(L, x0 + 2 + (y % 3), y, c("#ffffff"))
        yn = y0 + int(alto * 0.62)
        rect(L, x0, yn, x0 + int(ancho * 0.3), yn, ton[0])
        rect(L, x0, y0 + 1, x1, y0 + 1, PALO[1])                   # el barral
    rect(L, x0 - 2, yb - 1, x1 + 2, yb, CEMENTO[2])                # umbral
    rect(L, x0 - 2, yb, x1 + 2, yb, CEMENTO[0])


def ventana(L, cx, yb, ton, ancho=14, alto=14, tipo="postigos", R=None, cortina=None):
    """yb = borde de abajo de la ventana."""
    x0, x1, y0 = cx - ancho // 2, cx + ancho // 2 - 1, yb - alto
    rect(L, x0 - 2, y0 - 3, x1 + 2, y0 - 1, CEMENTO[2])
    rect(L, x0 - 2, y0 - 1, x1 + 2, y0 - 1, CEMENTO[0])
    rect(L, x0 - 1, y0, x1 + 1, yb, MADERA[1])
    if tipo == "postigos":                                         # cerrados (no hay nadie)
        rect(L, x0, y0 + 1, x1, yb - 1, ton[1])
        for x in range(x0, x1 + 1, 3):
            rect(L, x, y0 + 1, x, yb - 1, ton[2])
        rect(L, cx - 1, y0 + 1, cx, yb - 1, ton[0])
        rect(L, x0, y0 + 4, x1, y0 + 4, ton[0])
        rect(L, x0, yb - 4, x1, yb - 4, ton[0])
        for _ in range(4):
            P(L, R.randint(x0, x1), R.randint(y0 + 1, yb - 1), PALO[3])
    else:                                                          # abierta, con reja y cortina
        rect(L, x0, y0 + 1, x1, yb - 1, c("#4a2f2a"))
        rect(L, x0, yb - 4, x1, yb - 1, c("#6b4436"))
        if cortina:
            for y in range(y0 + 1, yb):
                w2 = 4 + (1 if (y - y0) > alto // 2 else 0)
                rect(L, x0, y, x0 + w2 - 1 - ((y - y0) // 5), y, cortina[1])
                P(L, x0, y, cortina[2])
                rect(L, x1 - w2 + 1 + ((y - y0) // 5), y, x1, y, cortina[1])
                P(L, x1 - 1, y, cortina[0])
        if tipo == "reja":
            for x in range(x0 + 2, x1, 3):
                rect(L, x, y0 + 1, x, yb - 1, HIERRO[1])
            rect(L, x0, y0 + alto // 2, x1, y0 + alto // 2, HIERRO[1])
    rect(L, x0 - 2, yb + 1, x1 + 2, yb + 2, CEMENTO[2])            # antepecho
    rect(L, x0 - 2, yb + 2, x1 + 2, yb + 2, CEMENTO[0])


def casa(img, R, x0, x1, yb, alto, puerta_cx, puerta_ton, ventanas, puerta_tipo="tablas", techo=15,
         oxido=0.5, parches=(), sem=0, encadenado=True, penumbra=False, pintada=None):
    """Casita de ladrillo a la vista con techo de chapa. Devuelve la capa (ya pegada)."""
    yt = yb - alto
    L = capa()
    ladrillos(L, x0, yt, x1, yb - 1, sem)
    if pintada:                                                    # zócalo pintado a la cal, gastado
        ton, hz = pintada
        for y in range(yb - hz, yb):
            for x in range(x0, x1 + 1):
                if hsh(x // 2, y, sem + 5) % 9 > 1 or y > yb - hz + 2:
                    if hsh(x // 3, y // 2, sem + 9) % 13:
                        P(L, x, y, ton[1] if hsh(x // 4, y // 3, sem) % 4 else ton[2])
    for (px0, py0, px1, py1) in parches:
        revoque(L, R, px0, py0, px1, py1)
    if encadenado:                                                 # viga de cemento arriba
        rect(L, x0, yt, x1, yt + 2, CEMENTO[2])
        rect(L, x0, yt + 2, x1, yt + 2, CEMENTO[0])
    rect(L, x0, yt, x0, yb - 1, LADR[4])                           # canto al sol
    rect(L, x1, yt, x1, yb - 1, LADR[0])
    for y in range(yb - 4, yb):                                    # el polvo que salpica la base
        for x in range(x0, x1 + 1):
            if hsh(x, y, sem + 1) % (2 + (yb - y)) == 0:
                P(L, x, y, PATIO[3] if (x + y) % 2 else PATIO[2])
    puerta(L, puerta_cx, yb, puerta_ton, alto=alto - 8, tipo=puerta_tipo, R=R)
    for v in ventanas:
        ventana(L, v[0], yb - 20, v[2] if len(v) > 2 else puerta_ton, tipo=v[1], R=R,
                cortina=v[3] if len(v) > 3 else None)
    techo_chapa(L, x0 - 4, x1 + 4, yt - techo, yt + 1, sem=sem, oxido=oxido, R=R)
    L = contornear(L, CONT)
    L = multiplicar(L, (x0, yt + 2, x1, yt + 4), (0.72, 0.68, 0.72))            # sombra pegada al alero
    if penumbra:
        L = multiplicar(L, (x0, yt + 5, x1, yb), (0.80, 0.77, 0.84))
    pegar(img, L)
    rect(img, x0 - 1, yb + 1, x1 + 1, yb + 1, TIERRA[0])                        # sombra de contacto
    for x in range(x0 - 1, x1 + 2, 2):
        P(img, x, yb + 2, TIERRA[1])
    return L


def antena(img, x, yb):
    rect(img, x, yb - 18, x, yb, HIERRO[1])
    for k, y in enumerate((yb - 18, yb - 15, yb - 12)):
        rect(img, x - 4 + k, y, x + 4 - k, y, HIERRO[2])
    P(img, x, yb - 19, HIERRO[0])


def poste_luz(R, alto=92):
    """Poste de madera de la luz, con cruceta, aisladores y un farolito. Devuelve (capa, base_x, base_y)."""
    L = capa(30, alto + 6)
    x, yb = 14, alto + 3
    rect(L, x, yb - alto, x + 2, yb, PALO[1])
    rect(L, x, yb - alto, x, yb, PALO[3])
    rect(L, x + 2, yb - alto, x + 2, yb, PALO[0])
    for y in range(yb - alto + 6, yb, 9):
        P(L, x + 1, y, PALO[0])
    rect(L, x - 8, yb - alto + 4, x + 10, yb - alto + 5, PALO[1])              # cruceta
    rect(L, x - 8, yb - alto + 4, x + 10, yb - alto + 4, PALO[3])
    for dx in (-7, -3, 5, 9):
        rect(L, x + dx, yb - alto + 1, x + dx, yb - alto + 3, CAL[2])
        P(L, x + dx, yb - alto + 1, c("#ffffff"))
    linea(L, [(x + 2, yb - alto + 16), (x + 9, yb - alto + 13)], HIERRO[1])    # brazo del farol
    rect(L, x + 8, yb - alto + 13, x + 11, yb - alto + 14, CHAPA[2])
    rect(L, x + 9, yb - alto + 15, x + 10, yb - alto + 15, AMAR[2])
    return contornear(L, CONT), x + 1, yb


def cables(img, x, ytop, lados=(-1, 1)):
    """Los cables entre poste y poste: catenarias finitas contra el cielo."""
    for lado in lados:
        for dx, dy in ((-7, 0), (9, 0)):
            xa = x + dx
            xb = (-20 if lado < 0 else W + 20)
            n = abs(xb - xa)
            for i in range(n + 1):
                t = i / n
                px = xa + (xb - xa) * t
                py = ytop + dy + 1 + 22 * 4 * t * (1 - t) * 0.55 + t * 3
                P(img, round(px), round(py), c("#6e5c58") if (i % 9) else c("#8a7a72"))


def alambrado(img, R, x0, x1, yb, alto=13, paso=15, hilos=4, tranquera=None):
    """Alambrado de postes de palo, torcidos, con varillas."""
    L = capa()
    for k in range(hilos):
        y = yb - alto + 2 + k * 3
        for x in range(x0, x1 + 1):
            P(img, x, y + (1 if (x // 11) % 3 == 0 else 0), c("#7a6658") if x % 5 else c("#a8968a"))
    x = x0
    i = 0
    while x <= x1:
        h = alto + R.randint(-1, 2)
        if i % 3 == 0 or x + paso > x1:
            rect(L, x, yb - h, x + 1, yb, PALO[1])
            rect(L, x, yb - h, x, yb, PALO[3])
            P(L, x + 1, yb - h, PALO[2])
            x += R.randint(paso - 2, paso + 3)
        else:
            rect(L, x, yb - alto + 1, x, yb - 1, PALO[2])                      # varilla
            x += R.randint(5, 8)
        i += 1
    pegar(img, contornear(L, CONT))


def tendedero(img, R, x0, y0, x1, y1, yb_palo):
    """Soga con ropa. De (x0,y0) (clavada en la pared) a un palo en x1."""
    L = capa()
    rect(L, x1, y1 - 2, x1 + 1, yb_palo, PALO[1])
    rect(L, x1, y1 - 2, x1, yb_palo, PALO[3])
    linea(L, [(x1 + 1, y1 + 6), (x1 + 6, yb_palo)], PALO[1])                   # puntal
    n = x1 - x0
    soga = {}
    for i in range(n + 1):
        t = i / n
        y = round(y0 + (y1 - y0) * t + 5 * 4 * t * (1 - t) * 0.6)
        soga[x0 + i] = y
        P(L, x0 + i, y, CAL[1])
    prendas = [("remera", ROJO), ("sabana", CAL[1:]), ("pantalon", AZUL), ("vestido", AMAR), ("media", CAL[1:]),
               ("remera", tn("#3f8a7a", "#5fb09a", "#9cd4c0"))]
    x = x0 + 3
    for tipo, t in prendas:
        if x + 9 > x1 - 2:
            break
        y = soga[x + 3]
        if tipo == "remera":
            rect(L, x, y + 1, x + 7, y + 9, t[1])
            rect(L, x - 1, y + 1, x - 1, y + 3, t[1])
            rect(L, x + 8, y + 1, x + 8, y + 3, t[0])
            rect(L, x + 6, y + 2, x + 7, y + 9, t[0])
            rect(L, x, y + 1, x + 1, y + 9, t[2])
            rect(L, x + 3, y + 1, x + 4, y + 1, t[0])
            w = 10
        elif tipo == "sabana":
            for xx in range(x, x + 14):
                ys = soga.get(xx, y)
                rect(L, xx, ys + 1, xx, ys + 14 + ((xx - x) // 5) % 2, t[1] if (xx - x) % 5 else t[0])
            rect(L, x, y + 1, x + 1, y + 13, t[2])
            for yy in range(y + 4, y + 13, 4):                                 # rayitas celestes
                rect(L, x, yy, x + 13, yy, CELE[2])
            w = 16
        elif tipo == "pantalon":
            rect(L, x, y + 1, x + 6, y + 5, t[1])
            rect(L, x, y + 6, x + 2, y + 15, t[1])
            rect(L, x + 4, y + 6, x + 6, y + 15, t[1])
            rect(L, x, y + 1, x, y + 15, t[2])
            rect(L, x + 6, y + 1, x + 6, y + 15, t[0])
            rect(L, x, y + 1, x + 6, y + 1, t[0])
            w = 9
        elif tipo == "vestido":
            for k in range(11):
                a2 = 1 + k // 3
                rect(L, x + 2 - a2, y + 1 + k, x + 3 + a2, y + 1 + k, t[1] if k % 4 else t[2])
            rect(L, x + 3 + 1, y + 3, x + 3 + 3, y + 11, t[0])
            P(L, x + 1, y + 1, t[0])
            w = 10
        else:
            rect(L, x, y + 1, x + 1, y + 6, t[1])
            rect(L, x + 4, y + 1, x + 5, y + 6, t[1])
            rect(L, x, y + 6, x + 2, y + 6, t[0])
            rect(L, x + 4, y + 6, x + 6, y + 6, t[0])
            w = 8
        P(L, x + 1, y, MADERA[3])                                              # broches
        P(L, x + min(5, w - 4), soga.get(x + 5, y), MADERA[3])
        x += w + R.randint(1, 2)
    pegar(img, contornear(L, CONT))


# ----------------------------------------------------------------------------- cositas de vida
def lata(img, x, yb, R, color=None, planta="mata", grande=False):
    """Una lata (de tomate, de leche, de pintura) con una planta cuidada."""
    color = color or R.choice([ROJO, AZUL, AMAR, CHAPA[1:4], tn("#3f8a7a", "#5fb09a", "#9cd4c0")])
    L = capa()
    w, h = (6, 6) if grande else (4, 5)
    x0 = x - w // 2
    if planta == "suegra":                                         # lengua de suegra
        for k in range(-2, 3):
            alto = (9 if grande else 7) - abs(k) * 2 + (hsh(x, k) % 2)
            for j in range(alto):
                P(L, x + k + (1 if (k > 0 and j > alto - 3) else -1 if (k < 0 and j > alto - 3) else 0),
                  yb - h - j, VERDE[1] if j % 3 else VERDE[0])
            P(L, x + k, yb - h - alto, AMAR[2])
    elif planta == "aloe":
        for k, (dx, dy) in enumerate(((-3, -2), (-2, -4), (0, -6), (2, -4), (3, -2), (-1, -3), (1, -3))):
            linea(L, [(x, yb - h), (x + dx, yb - h + dy)], SECO[2] if k % 2 else VERDE[2])
    elif planta == "helecho":
        for dx, dy in ((-5, 0), (-4, -3), (-2, -5), (0, -6), (2, -5), (4, -3), (5, 0)):
            linea(L, [(x, yb - h - 1), (x + dx, yb - h + dy)], VERDE[2])
            P(L, x + dx, yb - h + dy + 1, VERDE[1])
        manchon(L, [(x, yb - h - 2, 3, 2)], VERDE, None, sem=x)
    else:
        r = 4.5 if grande else 3.2
        info = manchon(L, [(x, yb - h - r + 1, r, r - 0.6), (x - 2, yb - h - 1, 2.4, 2)], VERDE, None, sem=x * 7)
        if planta == "malvon":
            t = R.choice([ROJO, ROSA])
            for fx, fy in puntos_en(info, 3 if grande else 2, R, margen=0, sep=3):
                P(L, fx, fy, t[1])
                P(L, fx + 1, fy, t[2])
        elif planta == "potus":
            for dx in (-w // 2 - 1, w // 2 + 1):
                for j in range(R.randint(3, 5)):
                    P(L, x + dx, yb - h + j, VERDE[2] if j % 2 else VERDE[1])
    rect(L, x0, yb - h + 1, x0 + w - 1, yb, color[1])
    rect(L, x0, yb - h + 1, x0, yb, color[2])
    rect(L, x0 + w - 1, yb - h + 1, x0 + w - 1, yb, color[0])
    rect(L, x0, yb - h + 1, x0 + w - 1, yb - h + 1, CHAPA[3])       # el borde de lata
    if grande:
        rect(L, x0 + 1, yb - 3, x0 + w - 2, yb - 2, CAL[2])         # etiqueta
    pegar(img, contornear(L, CONT_V if False else CONT))


GALLINA = ["....r..",
           "...wwy.",
           "d.wwk..",
           "dwwww..",
           ".wwww..",
           "..y.y.."]
POLLITO = ["yk.",
           "yyo"]
PERRO = ["...........qq..",
         "....ppppp.qppp.",
         "..pppppppppppk.",
         ".pPpppqppppPp..",
         "qpPPppqqppPPp..",
         ".pppppppppp...."]
PELOTA = [".wk.",
          "wwwk",
          "kwww",
          ".kw."]
MATE = [".s.",
        "mmm",
        "mMm",
        ".m."]
PAVA = [".hh..",
        "ccccs",
        "cCcc.",
        "cccc."]
BALDE = ["h...h",
         "bbbbb",
         "bBbbd",
         ".bbd."]


def gallina(img, x, yb, R, espejo=False, color=None):
    col = color or R.choice(["blanca", "colorada", "bataraza"])
    pal = {"r": ROJO[1], "y": AMAR[1], "k": NEGRO,
           "w": {"blanca": CAL[2], "colorada": c("#b86a3a"), "bataraza": c("#8a8480")}[col],
           "d": {"blanca": CAL[0], "colorada": c("#7a4226"), "bataraza": c("#4a4444")}[col]}
    poner(img, sprite(GALLINA, pal, CONT), x, yb, espejo)


def perro_dormido(img, x, yb, espejo=False):
    pal = {"p": c("#d9a86c"), "P": c("#f0cc96"), "q": c("#a8743e"), "k": NEGRO}
    poner(img, sprite(PERRO, pal, CONT), x, yb, espejo)


def bici(img, x, yb):
    """Bicicleta vieja apoyada contra la pared (de costado). x = centro."""
    L = capa()
    d = ImageDraw.Draw(L)
    for cx in (x - 9, x + 9):
        d.ellipse([cx - 6, yb - 12, cx + 6, yb], outline=NEGRO)
        d.ellipse([cx - 5, yb - 11, cx + 5, yb - 1], outline=c("#8a7a72"))
        P(L, cx, yb - 6, CHAPA[1])
        for dx, dy in ((-3, -3), (3, 3), (-3, 3), (3, -3)):
            P(L, cx + dx, yb - 6 + dy, CHAPA[2])
    t = ROJO
    d.line([(x - 9, yb - 6), (x - 3, yb - 15)], fill=t[1])          # vaina
    d.line([(x - 3, yb - 15), (x + 6, yb - 15)], fill=t[1])         # caño de arriba
    d.line([(x - 3, yb - 15), (x + 1, yb - 6)], fill=t[0])
    d.line([(x + 1, yb - 6), (x + 6, yb - 15)], fill=t[1])
    d.line([(x - 9, yb - 6), (x + 1, yb - 6)], fill=t[0])
    d.line([(x + 9, yb - 6), (x + 6, yb - 17)], fill=CHAPA[1])      # horquilla
    d.line([(x + 4, yb - 18), (x + 8, yb - 18)], fill=NEGRO)        # manubrio
    rect(L, x - 6, yb - 17, x - 2, yb - 16, NEGRO)                  # asiento
    P(L, x - 4, yb - 16, MADERA[2])
    P(L, x + 1, yb - 6, CHAPA[3])
    rect(L, x + 10, yb - 20, x + 14, yb - 17, PALO[2])              # canastito de alambre adelante
    pegar(img, L)


def tambor(img, x, yb, R, ton=AZUL, bajada=0):
    """Tambor de 200 litros para juntar agua (el agua vale)."""
    L = capa()
    rect(L, x - 4, yb - 13, x + 4, yb, ton[1])
    rect(L, x - 4, yb - 13, x - 3, yb, ton[2])
    rect(L, x + 3, yb - 13, x + 4, yb, ton[0])
    for y in (yb - 9, yb - 4):
        rect(L, x - 4, y, x + 4, y, ton[0])
    rect(L, x - 4, yb - 14, x + 4, yb - 13, ton[2])
    rect(L, x - 3, yb - 14, x + 3, yb - 14, c("#cfe6ee"))           # el agua arriba
    P(L, x - 1, yb - 14, c("#ffffff"))
    if bajada:
        rect(L, x - 1, yb - bajada, x, yb - 15, CHAPA[2])
        rect(L, x - 1, yb - bajada, x - 1, yb - 15, CHAPA[3])
    pegar(img, contornear(L, CONT))


def horno(img, x, yb):
    """Horno de barro sobre una base de ladrillos."""
    L = capa()
    barro = tn("#a8744e", "#c9966a", "#e2b488", "#f2d0a4")
    ladrillos(L, x - 9, yb - 6, x + 9, yb, sem=4)
    rect(L, x - 10, yb - 7, x + 10, yb - 7, CEMENTO[2])
    manchon(L, [(x, yb - 8, 9, 8)], barro, None, grano=0.12, sem=3)
    L2 = np.array(L)
    L2[yb - 6:, :, :] = np.array(L)[yb - 6:, :, :]
    L = Image.fromarray(L2, "RGBA")
    ladrillos(L, x - 9, yb - 6, x + 9, yb, sem=4)
    rect(L, x - 10, yb - 7, x + 10, yb - 7, CEMENTO[2])
    rect(L, x - 3, yb - 12, x + 2, yb - 8, NEGRO)                   # la boca
    rect(L, x - 2, yb - 13, x + 1, yb - 13, NEGRO)
    rect(L, x - 2, yb - 10, x + 1, yb - 8, c("#5a2f24"))
    rect(L, x + 5, yb - 19, x + 6, yb - 14, barro[1])               # chimeneíta
    pegar(img, contornear(L, CONT))


BANANO = ["......c..c.....",
          ".....cb.cb..c..",
          "..cc.cb.cb.cb..",
          ".cbbccbcbccb...",
          ".cb.cbbbbbbccc.",
          "cb...cbbbb.bbbc",
          "c..ccbbdbbc..bc",
          "..cbb.bdbbbc..c",
          ".cb...bd..bbc..",
          ".c....bd...bc..",
          "c.....bd....c..",
          "......cd.......",
          "......cd.......",
          "......cd.......",
          "......cd.......",
          ".....acda......"]


def banano(img, x, yb, espejo=False):
    pal = {"a": VERDE[0], "b": VERDE[1], "c": VERDE[2], "d": VERDE[3]}
    poner(img, sprite(BANANO, pal, CONT_V), x, yb, espejo)


def mamon(img, x, yb, R):
    """Mamón (papaya): tronco fino y un penacho de hojas arriba."""
    L = capa()
    rect(L, x, yb - 20, x + 1, yb, c("#b0a884"))
    rect(L, x, yb - 20, x, yb, c("#cfc8a4"))
    for y in range(yb - 16, yb, 4):
        P(L, x + 1, y, c("#8a8464"))
    for dx, dy in ((-6, -1), (-5, -5), (-2, -7), (2, -7), (5, -5), (6, -1), (-4, 2), (4, 2)):
        linea(L, [(x, yb - 20), (x + dx, yb - 20 + dy)], VERDE[1])
        manchon(L, [(x + dx, yb - 20 + dy, 2.2, 1.8)], VERDE, None, sem=dx)
    for dx, dy in ((-1, -17), (2, -18), (0, -15)):                  # frutas verdes
        rect(L, x + dx, yb + dy, x + dx + 1, yb + dy + 1, c("#c8cc7c"))
    pegar(img, contornear(L, CONT_V))


def arbusto(img, x, yb, R, r=7, ton=SECO):
    cs = [(x, yb - r * 0.7, r, r * 0.7)]
    for _ in range(4):
        cs.append((x + R.uniform(-r, r) * 0.7, yb - r * R.uniform(0.5, 1.2), r * 0.5, r * 0.42))
    manchon(img, cs, ton, CONT_V, grano=0.3, sem=R.randint(0, 999))


def pila_ladrillos(img, x, yb):
    L = capa()
    for j in range(3):
        for i in range(3 - (j == 2)):
            x0 = x + i * 6 + (3 if j % 2 else 0)
            rect(L, x0, yb - 2 - j * 3, x0 + 4, yb - j * 3, LADR[2] if (i + j) % 2 else LADR[1])
            rect(L, x0, yb - 2 - j * 3, x0 + 4, yb - 2 - j * 3, LADR[4])
    pegar(img, contornear(L, CONT))


def cubierta_planta(img, x, yb, R):
    """Cubierta de auto pintada a la cal, con una planta adentro."""
    L = capa()
    ImageDraw.Draw(L).ellipse([x - 7, yb - 6, x + 7, yb], fill=CAL[1])
    ImageDraw.Draw(L).ellipse([x - 4, yb - 5, x + 4, yb - 2], fill=PATIO[0])
    rect(L, x - 6, yb - 1, x + 6, yb, CAL[0])
    info = manchon(L, [(x, yb - 7, 5, 4), (x - 3, yb - 5, 3, 2.5), (x + 3, yb - 5, 3, 2.5)], VERDE, None, sem=x)
    for fx, fy in puntos_en(info, 3, R, margen=0, sep=3):
        P(L, fx, fy, ROJO[1])
    pegar(img, contornear(L, CONT))


def banco_largo(img, x0, x1, yb):
    L = capa()
    rect(L, x0, yb - 8, x1, yb - 6, PALO[2])
    rect(L, x0, yb - 8, x1, yb - 8, PALO[3])
    rect(L, x0, yb - 6, x1, yb - 6, PALO[0])
    for x in (x0 + 2, x1 - 3):
        rect(L, x, yb - 5, x + 1, yb, PALO[1])
    pegar(img, contornear(L, CONT))


def mesita(img, x, yb):
    """Mesita baja con el mate, la pava y un repasador."""
    L = capa()
    rect(L, x - 7, yb - 9, x + 7, yb - 6, PALO[2])
    rect(L, x - 7, yb - 9, x + 7, yb - 9, PALO[3])
    rect(L, x - 7, yb - 6, x + 7, yb - 6, PALO[0])
    for dx in (-6, 5):
        rect(L, x + dx, yb - 5, x + dx + 1, yb, PALO[1])
    rect(L, x - 6, yb - 9, x - 2, yb - 8, CAL[2])                   # repasador a cuadritos
    P(L, x - 5, yb - 9, ROJO[1])
    P(L, x - 3, yb - 8, ROJO[1])
    L = contornear(L, CONT)
    pegar(img, L)
    poner(img, sprite(PAVA, {"c": CHAPA[2], "C": CHAPA[4], "s": CHAPA[1], "h": NEGRO}, CONT), x + 3, yb - 9)
    poner(img, sprite(MATE, {"m": MADERA[2], "M": MADERA[4], "s": CHAPA[3]}, CONT), x - 3, yb - 9)


def cruz(img, x, y):
    rect(img, x, y, x, y + 6, MADERA[1])
    rect(img, x - 2, y + 2, x + 2, y + 2, MADERA[1])
    P(img, x, y, MADERA[3])
    P(img, x - 2, y + 2, MADERA[3])


def almanaque(img, x, y):
    rect(img, x, y, x + 6, y + 8, CAL[2])
    rect(img, x, y, x + 6, y + 3, CELE[1])
    P(img, x + 2, y + 1, AMAR[2])
    for j in (5, 7):
        for i in (1, 3, 5):
            P(img, x + i, y + j, CEMENTO[0])
    rect(img, x - 1, y - 1, x + 7, y - 1, CONT)
    rect(img, x - 1, y + 9, x + 7, y + 9, CONT)
    rect(img, x - 1, y, x - 1, y + 8, CONT)
    rect(img, x + 7, y, x + 7, y + 8, CONT)


def escoba(img, x, yb):
    linea(img, [(x, yb - 4), (x + 4, yb - 22)], PALO[2])
    rect(img, x - 2, yb - 5, x + 2, yb - 4, MADERA[1])
    for dx in range(-3, 3):
        rect(img, x + dx, yb - 3, x + dx, yb, PAJA[1] if dx % 2 else PAJA[2])
    rect(img, x - 3, yb + 1, x + 2, yb + 1, CONT)


def medidor(img, x, yb):
    """Pilarcito de la luz."""
    L = capa()
    rect(L, x, yb - 22, x + 5, yb, CEMENTO[2])
    rect(L, x, yb - 22, x, yb, CEMENTO[3])
    rect(L, x + 5, yb - 22, x + 5, yb, CEMENTO[0])
    rect(L, x + 1, yb - 19, x + 4, yb - 14, CHAPA[1])
    rect(L, x + 2, yb - 18, x + 3, yb - 16, NEGRO)
    rect(L, x + 2, yb - 30, x + 2, yb - 23, CHAPA[1])
    pegar(img, contornear(L, CONT))


def gallinero(img, R, x, yb):
    """Gallinero de palos, tejido y un pedazo de chapa."""
    L = capa()
    rect(L, x, yb - 12, x + 22, yb, c("#6b4a3a"))
    for yy in range(yb - 11, yb, 2):
        for xx in range(x + 1 + (yy % 4) // 2, x + 22, 2):
            P(L, xx, yy, c("#b0a298"))
    for xx in (x, x + 11, x + 22):
        rect(L, xx, yb - 13, xx, yb, PALO[2])
    techo_chapa(L, x - 2, x + 24, yb - 18, yb - 12, sem=x, oxido=0.9, cosas=False)
    pegar(img, contornear(L, CONT))
    poner(img, sprite(GALLINA, {"r": ROJO[1], "y": AMAR[1], "k": NEGRO, "w": CAL[1], "d": CAL[0]}), x + 7, yb - 1)


def letrina(img, x, yb):
    L = capa()
    rect(L, x, yb - 18, x + 9, yb, CHAPA[2])
    for xx in range(x, x + 10, 3):
        rect(L, xx, yb - 18, xx, yb, CHAPA[3])
    rect(L, x + 2, yb - 14, x + 7, yb, PALO[1])
    rect(L, x + 2, yb - 14, x + 2, yb, PALO[3])
    rect(L, x - 1, yb - 20, x + 10, yb - 19, OXIDO[1])
    rect(L, x - 1, yb - 20, x + 10, yb - 20, CHAPA[3])
    pegar(img, contornear(L, CONT))


def huerta(img, R, x0, x1, y0, y1):
    """Canteritos: tierra removida oscura y plantitas en fila (mandioca, zapallo, cebollita)."""
    for y in range(y0, y1 + 1, 4):
        rect(img, x0, y, x1, y + 1, PATIO[0])
        rect(img, x0, y + 2, x1, y + 2, c("#a0623e"))
        for x in range(x0 + 1 + (y % 3), x1, 4):
            P(img, x, y, VERDE[2])
            P(img, x, y - 1, VERDE[1] if hsh(x, y) % 2 else VERDE[3])
            if hsh(x, y, 4) % 4 == 0:
                P(img, x + 1, y - 1, VERDE[2])
                P(img, x - 1, y - 2, VERDE[2])


def casita_lejos(img, R, x, yb, w=22, sem=0):
    """Otra casita del lote, atrás: más chica y lavada por la luz."""
    L = capa()
    ton = tn("#b8744a", "#cf8a5a", "#e0a276", "#eeb88c", "#f6c89c")
    ladrillos(L, x, yb - 13, x + w, yb, sem=sem, tonos=ton, junta=c("#efc8a0"))
    rect(L, x + w // 2 - 2, yb - 9, x + w // 2 + 1, yb, c("#6b4436"))
    rect(L, x + 3, yb - 9, x + 6, yb - 6, c("#6b4436"))
    techo_chapa(L, x - 2, x + w + 2, yb - 19, yb - 13, sem=sem, oxido=0.6, cosas=False)
    pegar(img, contornear(L, c("#7a5244")))


# ----------------------------------------------------------------------------- árboles (capas)
def copa(cx, cy, rx, ry, R, n=14):
    cs = [(cx, cy, rx * 0.62, ry * 0.7)]
    for i in range(n):
        ang = 2 * math.pi * i / n + R.uniform(-0.2, 0.2)
        d = R.uniform(0.5, 0.72)
        r = min(rx, ry) * R.uniform(0.36, 0.5)
        cs.append((cx + math.cos(ang) * rx * d, cy + math.sin(ang) * ry * d, r * 1.15, r))
    for i in range(n // 2):
        cs.append((cx + R.uniform(-0.4, 0.4) * rx, cy + R.uniform(-0.4, 0.3) * ry,
                   min(rx, ry) * R.uniform(0.3, 0.42)))
    return sorted(cs, key=lambda q: q[1] + q[3] * 0.3 if len(q) > 3 else q[1])


def arbol_capa(R, radio, tipo="algarrobo"):
    """Árbol entero (tronco y copa) en su propia capa. Devuelve (imagen recortada, (dx, dy) de la
    esquina respecto de la base del tronco)."""
    S = 160
    L = capa(S, S)
    x, yb = S // 2, S - 12
    d = ImageDraw.Draw(L)
    rx, ry = radio * (1.08 if tipo == 'algarrobo' else 1.0), radio * 0.70
    if tipo == "borracho":                                          # palo borracho: tronco botellón verde-gris
        ton = tn("#666650", "#908c6c", "#b4ae8c", "#d4ceac")
        alto = 34
        perfil = [(0, 5), (4, 6.5), (10, 8.5), (16, 8), (22, 5.5), (28, 3.5), (alto, 3)]
        for i in range(len(perfil) - 1):
            (h0, a0), (h1, a1) = perfil[i], perfil[i + 1]
            for h in range(h0, h1 + 1):
                a = a0 + (a1 - a0) * (h - h0) / max(1, h1 - h0)
                rect(L, round(x - a), yb - h, round(x + a), yb - h, ton[1])
                rect(L, round(x - a), yb - h, round(x - a) + 1, yb - h, ton[3])
                rect(L, round(x + a) - 1, yb - h, round(x + a), yb - h, ton[0])
                if a > 5:
                    P(L, round(x - a) + 3, yb - h, ton[2])
        for _ in range(14):                                         # espinas
            h = R.randint(3, 26)
            P(L, x + R.randint(-5, 5), yb - h, ton[0])
        for h in range(4, 26, 5):                                   # vetas verdes
            P(L, x - 2 + (h % 3), yb - h, ton[3])
        cy = yb - alto - ry * 0.45
        ramas = [(x - rx * 0.55, cy + ry * 0.25), (x + rx * 0.5, cy + ry * 0.15), (x, cy)]
        for bx, by in ramas:
            d.line([(x, yb - alto + 2), (bx, by)], fill=ton[1], width=3)
        tonos, borde = VERDE, CONT_V
    else:
        ton = TRONCO
        alto = 30 if radio >= 22 else 24
        ancho = 9 if radio >= 24 else 7 if radio >= 20 else 6
        a = ancho / 2
        # tronco torcido de algarrobo / paraíso
        tor = 3 if tipo == "algarrobo" else 1
        pts_i, pts_d = [], []
        for h in range(0, alto + 1):
            t = h / alto
            off = tor * math.sin(t * 3.0)
            an = a * (1.35 - 0.5 * t) if h > 3 else a * 1.35 + (3 - h) * 0.8
            pts_i.append((x + off - an, yb - h))
            pts_d.append((x + off + an, yb - h))
        d.polygon(pts_i + pts_d[::-1], fill=ton[1])
        cy = yb - alto - ry * 0.40
        xt = x + tor * math.sin(3.0)
        ramas = [(x - rx * 0.5, cy + ry * 0.25, 3), (x + rx * 0.45, cy + ry * 0.15, 3), (x + rx * 0.05, cy, 4)]
        for bx, by, g in ramas:
            d.line([(xt, yb - alto * 0.8), (bx, by)], fill=ton[1], width=g if radio >= 22 else g - 1)
        arr = np.array(L)
        op = arr[:, :, 3] > 0
        p = np.pad(op, ((0, 0), (2, 2)))
        izq = op & ~p[:, 1:-3]
        der = op & ~(p[:, 3:-1] & p[:, 4:])
        arr[der] = ton[0]
        arr[izq] = ton[3]
        L = Image.fromarray(arr, "RGBA")
        for k in range(alto // 4):
            P(L, x - 1 + (k % 3) + round(tor * math.sin(k * 4 / alto * 3.0)), yb - 3 - k * 4, ton[0])
            if k % 2:
                P(L, x + (k % 2) + round(tor * math.sin(k * 4 / alto * 3.0)), yb - 5 - k * 4, ton[2])
        tonos = SECO if tipo == "algarrobo" else tn("#40603c", "#648a44", "#92b056", "#c4d27c")
        borde = CONT_V
    L = contornear(L, CONT)
    # raíces y sombra de contacto mínima (2 px)
    rect(L, x - 7, yb + 1, x + 7, yb + 1, TIERRA[0])
    for xx in range(x - 9, x + 10, 2):
        P(L, xx, yb + 2, TIERRA[0])
    info = manchon(L, copa(x, cy, rx, ry, R, 16 if radio > 22 else 12), tonos, borde, grano=0.34,
                   sem=R.randint(0, 999))
    # la luz dura de arriba: motas casi blancas en lo alto de la copa, y huecos oscuros abajo
    for fx, fy in puntos_en(info, int(rx * ry / 7), R, margen=2, sep=3):
        if fy < cy - ry * 0.1:
            P(L, fx, fy, c("#e6e6a4"))
            if R.random() < 0.4:
                P(L, fx + 1, fy, tonos[3])
        elif fy > cy + ry * 0.25:
            P(L, fx, fy, tonos[0])
            P(L, fx + 1, fy, tonos[0])
        elif tipo == "algarrobo" and R.random() < 0.5:              # vainas amarillas colgando
            P(L, fx, fy, AMAR[2])
            P(L, fx, fy + 1, AMAR[1])
    caja = L.getbbox()
    return L.crop(caja), (caja[0] - x, caja[1] - yb)


# ----------------------------------------------------------------------------- la escuela
LETRAS3 = {"E": ["111", "100", "110", "100", "111"], "S": ["111", "100", "111", "001", "111"],
           "C": ["111", "100", "100", "100", "111"], "U": ["101", "101", "101", "101", "111"],
           "L": ["100", "100", "100", "100", "111"], "A": ["111", "101", "111", "101", "101"]}


def texto3(img, x, y, txt, col):
    for ch in txt:
        for j, fila in enumerate(LETRAS3[ch]):
            for i, b in enumerate(fila):
                if b == "1":
                    P(img, x + i, y + j, col)
        x += 4


def escuela(img, R):
    """El colegio que les prestaron: edificio bajo atrás, muro pintado a la cal con guarda celeste y
    el portón de hierro abierto (x 36..79). El mástil está en el patio, en otra pantalla."""
    yb, alto = 148, 40
    yt = yb - alto
    # --- el edificio, atrás del muro
    E = capa()
    ex1, ey0, ey1 = 108, 80, 122
    OCRE = tn("#d2a45c", "#ecc680", "#f6dba0", "#fdecc0")
    rect(E, 0, ey0, ex1, ey1, OCRE[2])
    for _ in range(40):
        x, y = R.randint(0, ex1 - 6), R.randint(ey0 + 2, ey1 - 2)
        rect(E, x, y, x + R.randint(2, 7), y, OCRE[1] if R.random() < 0.7 else OCRE[3])
    rect(E, 0, ey1 - 11, ex1, ey1, CELE[1])
    rect(E, 0, ey1 - 11, ex1, ey1 - 11, CELE[0])
    rect(E, ex1 - 1, ey0, ex1, ey1, OCRE[0])
    rect(E, 0, ey0, ex1, ey0 + 2, OCRE[0])                          # sombra del alero
    for vx in (16, 96):                                            # ventanas con reja
        rect(E, vx - 9, ey0 + 7, vx + 8, ey0 + 23, MADERA[1])
        rect(E, vx - 8, ey0 + 8, vx + 7, ey0 + 22, c("#4a3a44"))
        rect(E, vx - 8, ey0 + 8, vx + 7, ey0 + 11, c("#6b5a66"))
        for x in range(vx - 6, vx + 7, 3):
            rect(E, x, ey0 + 8, x, ey0 + 22, CAL[2])
        rect(E, vx - 8, ey0 + 15, vx + 7, ey0 + 15, CAL[2])
    px = 57                                                        # puerta doble, celeste
    rect(E, px - 9, ey0 + 6, px + 8, ey1, MADERA[1])
    rect(E, px - 8, ey0 + 7, px + 7, ey1, CELE[1])
    rect(E, px - 8, ey0 + 7, px + 7, ey0 + 12, c("#4a3a44"))       # banderola
    rect(E, px - 1, ey0 + 13, px, ey1, CELE[0])
    for x in (px - 6, px + 3):
        rect(E, x, ey0 + 16, x + 2, ey0 + 26, CELE[2])
        rect(E, x, ey0 + 29, x + 2, ey1 - 3, CELE[2])
    techo_chapa(E, -6, ex1 + 4, ey0 - 14, ey0, sem=77, oxido=0.25, cosas=False)
    pegar(img, contornear(E, CONT))
    rect(img, 0, ey1 + 1, ex1, ey1 + 1, PATIO[0])
    # el patio que se ve por el portón: tierra barrida y un caminito de ladrillos hasta la puerta
    for y in range(ey1 + 2, yb + 2):
        for x in range(46, 69):
            fila = (y - ey1) // 3
            if (y - ey1) % 3 == 2 or (x + fila * 3) % 7 == 0:
                P(img, x, y, c("#e2b08a"))
            else:
                P(img, x, y, LADR[3] if hsh((x + fila * 3) // 7, fila, 2) % 3 else LADR[2])
    # --- el muro
    M = capa()
    for (x0, x1) in ((0, 35), (80, 95)):
        rect(M, x0, yt, x1, yb - 1, CAL[2])
        for _ in range((x1 - x0) // 2):                            # la cal gastada, manchas y descascarado
            x, y = R.randint(x0, x1 - 3), R.randint(yt + 3, yb - 15)
            rect(M, x, y, min(x1, x + R.randint(1, 6)), y, CAL[1] if R.random() < 0.75 else CAL[3])
        rect(M, x0, yb - 12, x1, yb - 1, CELE[1])                  # zócalo celeste
        rect(M, x0, yb - 12, x1, yb - 12, CELE[2])
        rect(M, x0, yb - 15, x1, yb - 14, CELE[2])                 # guarda
        for x in range(x0, x1 + 1):
            if hsh(x // 2, 3, 8) % 7 == 0:                         # se le ve el ladrillo abajo
                P(M, x, yb - 2 - hsh(x, 1) % 3, LADR[2])
                P(M, x + 1, yb - 2, LADR[3])
            if hsh(x, 2, 8) % 3 == 0:
                P(M, x, yb - 1, PATIO[3])
        rect(M, x0, yt, x1, yt + 1, CEMENTO[3])                    # albardilla
        rect(M, x0, yt + 2, x1, yt + 2, CAL[0])
    # manitos de colores de los chicos (el muro de la derecha) y un sol pintado (izquierda)
    for i, col in enumerate((ROJO[1], AMAR[1], AZUL[1], c("#5fb09a"))):
        hx, hy = 85 + (i % 2) * 5, yt + 8 + (i // 2) * 8 + (i % 2) * 2
        rect(M, hx, hy + 1, hx + 2, hy + 3, col)
        for k in range(3):
            P(M, hx + k, hy - (k % 2), col)
        P(M, hx - 1, hy + 2, col)
    sx, sy = 14, yt + 13
    ImageDraw.Draw(M).ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=AMAR[1])
    ImageDraw.Draw(M).ellipse([sx - 3, sy - 3, sx + 1, sy + 1], fill=AMAR[2])
    for k in range(8):
        ang = k * math.pi / 4
        P(M, sx + round(6.5 * math.cos(ang)), sy + round(6.5 * math.sin(ang)), AMAR[0])
        P(M, sx + round(7.5 * math.cos(ang)), sy + round(7.5 * math.sin(ang)), AMAR[1])
    for hx in (5, 10, 22, 27):                                     # y una hilera de florcitas/manitos
        rect(M, hx, yt + 23, hx + 1, yt + 24, R.choice([ROJO[1], AZUL[1], c("#5fb09a")]))
    # pilares del portón
    for x0 in (31, 80):
        rect(M, x0, yt - 7, x0 + 4, yb - 1, CAL[2])
        rect(M, x0, yt - 7, x0, yb - 1, CAL[3])
        rect(M, x0 + 4, yt - 7, x0 + 4, yb - 1, CAL[0])
        rect(M, x0, yb - 12, x0 + 4, yb - 1, CELE[1])
        rect(M, x0, yb - 12, x0, yb - 1, CELE[2])
        rect(M, x0 - 1, yt - 9, x0 + 5, yt - 8, CEMENTO[3])
        rect(M, x0 - 1, yt - 8, x0 + 5, yt - 8, CEMENTO[1])
    # arco de hierro con el cartel
    for x in range(36, 80):
        y = yt - 10 - round(7 * math.sin((x - 36) / 43 * math.pi))
        P(M, x, y, HIERRO[1])
        if x in (36, 79):
            rect(M, x, y, x, yt - 9, HIERRO[1])
    rect(M, 42, yt - 23, 73, yt - 14, CAL[2])
    rect(M, 42, yt - 23, 73, yt - 23, CAL[3])
    rect(M, 42, yt - 14, 73, yt - 14, CAL[0])
    texto3(M, 44, yt - 21, "ESCUELA", CELE[0])
    # hojas del portón, abiertas hacia adentro (de canto)
    for (xa, xb) in ((36, 43), (72, 79)):
        for x in range(xa, xb + 1, 2):
            sub = (x - xa) if xa == 36 else (xb - x)
            rect(M, x, yt + 4 - sub // 2, x, yb - 3 - sub, HIERRO[1])
        for t in (0.0, 0.5, 1.0):
            ya = yt + 4 + round((yb - 7 - yt) * t)
            if xa == 36:
                linea(M, [(xa, ya), (xb, ya - 4 if t < 1 else ya - 8)], HIERRO[0])
            else:
                linea(M, [(xb, ya), (xa, ya - 4 if t < 1 else ya - 8)], HIERRO[0])
    pegar(img, contornear(M, CONT))
    for (x0, x1) in ((0, 35), (80, 96)):
        rect(img, x0, yb + 1, x1, yb + 1, TIERRA[0])
        for x in range(x0, x1 + 1, 2):
            P(img, x, yb + 2, TIERRA[1])


# ----------------------------------------------------------------------------- las dos calles
def fondo_comun(numero, R):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img = cielo(img, R, numero)
    img, calle = suelo(img, R, numero)
    monte(img, R, numero)
    return img


def patio_relleno(img, R, zonas):
    """Pasto seco y yuyos en los fondos (entre el campo y las casas)."""
    for (x0, x1, y0, y1, n) in zonas:
        for _ in range(n):
            x, y = R.randint(x0, x1), R.randint(y0, y1)
            mata_seca(img, x, y, R, grande=R.random() < 0.4)
        for _ in range(n // 6):
            x, y = R.randint(x0, x1), R.randint(y0, y1)
            piedrita(img, x, y, R)


def calle_1():
    R = random.Random(2011)
    img = fondo_comun(1, R)
    capas = {}
    patio_relleno(img, R, [(0, W - 1, 60, 146, 520)])
    # --- el fondo: otras casitas del lote, monte bajo, fondos de las casas
    casita_lejos(img, R, 236, 80, 24, sem=5)
    casita_lejos(img, R, 404, 82, 26, sem=9)
    for x, y, r in ((118, 86, 6), (170, 80, 8), (196, 84, 5), (268, 80, 7), (286, 84, 6), (384, 86, 6),
                    (444, 84, 8), (470, 90, 6), (330, 78, 9), (352, 82, 5)):
        arbusto(img, x, y, R, r)
    letrina(img, 276, 106)
    alambrado(img, R, 100, 300, 112, alto=11)
    huerta(img, R, 226, 246, 118, 130)
    mamon(img, 282, 128, R)
    banano(img, 234, 116)
    alambrado(img, R, 398, 479, 104, alto=11)
    gallinero(img, R, 448, 124)
    banano(img, 420, 122, espejo=True)
    arbusto(img, 470, 140, R, 7)
    # --- el colegio
    escuela(img, R)
    cubierta_planta(img, 104, 149, R)
    # --- casa A (cerrada): postigos cerrados, candado, nadie
    verde_p = tn("#4a6a50", "#6f9072", "#98b494")
    casa(img, R, 120, 220, 148, 50, 168, verde_p, [(140, "postigos", verde_p), (198, "postigos", verde_p)],
         oxido=0.7, parches=[(124, 106, 133, 114)], sem=1)
    rect(img, 174, 128, 175, 130, AMAR[1])                          # candado
    antena(img, 206, 85)
    tambor(img, 226, 147, R, bajada=48)
    pila_ladrillos(img, 100, 139)
    lata(img, 151, 148, R, planta="aloe", color=CHAPA[1:4])          # una plantita que nadie riega
    mata_seca(img, 160, 149, R, True)
    mata_seca(img, 183, 150, R, True)
    # --- entre A y B: fondo con alambrado y gallinas
    alambrado(img, R, 232, 298, 141, alto=12)
    gallina(img, 270, 147, R, color="colorada")
    gallina(img, 284, 146, R, espejo=True, color="blanca")
    poner(img, sprite(POLLITO, {"y": AMAR[2], "k": NEGRO, "o": AMAR[0]}), 277, 148)
    # --- casa B: vive gente. Ropa colgada al costado, plantas, la bici.
    cele_p = tn("#4f88a8", "#7ab0c8", "#a8d0de")
    casa(img, R, 300, 395, 148, 50, 356, cele_p, [(322, "reja", cele_p, tn("#d98a4a", "#f2b46a", "#f7d49a"))],
         oxido=0.4, parches=[(372, 102, 391, 112)], sem=2, pintada=(CAL, 9))
    tendedero(img, R, 396, 106, 442, 104, 147)
    bici(img, 381, 148)
    lata(img, 311, 149, R, planta="malvon", color=ROJO, grande=True)
    lata(img, 333, 149, R, planta="suegra", color=AZUL)
    lata(img, 340, 149, R, planta="mata", color=AMAR)
    lata(img, 369, 150, R, planta="potus", color=CHAPA[1:4])
    poner(img, sprite(BALDE, {"b": ROJO[1], "B": ROJO[2], "d": ROJO[0], "h": CHAPA[1]}, CONT), 411, 148)
    poner(img, sprite(PELOTA, {"w": CAL[2], "k": NEGRO}, CONT), 428, 150)
    medidor(img, 456, 147)
    # el poste de la luz y los cables
    pl, bx, by = poste_luz(R)
    cables(img, 468, 146 - 92 + 4)
    linea(img, [(468, 64), (399, 85)], c("#6e5c58"))
    pegar(img, pl, 468 - bx, 146 - by)
    rect(img, 466, 147, 472, 147, TIERRA[0])
    # --- la banquina de abajo: alambrado caído, yuyos
    img = detalles_calle(img, R, 1, libres=[(36, 146, 79, 160), (160, 146, 176, 154), (348, 146, 364, 154)])
    alambrado(img, R, 196, 420, 271, alto=13, paso=17)
    cubierta_suelta(img, 78, 264)
    gallina(img, 300, 266, R, color="bataraza")
    # --- árboles (capas)
    for nombre, (bx, by), radio, tipo, sem in (("arbol_t1", (255, 146), 26, "algarrobo", 31),
                                                ("arbol_t2", (445, 250), 22, "paraiso", 32),
                                                ("arbol_t3", (165, 262), 18, "algarrobo", 33)):
        im, (dx, dy) = arbol_capa(random.Random(sem), radio, tipo)
        capas[nombre] = (im, (bx + dx, by + dy), by)
    datos = {
        "arboles": [{"base": [255, 146], "radio": 26}, {"base": [445, 250], "radio": 22},
                    {"base": [165, 262], "radio": 18}],
        "casas": [{"x0": 120, "x1": 220, "frente_y": 148, "alto": 50},
                  {"x0": 300, "x1": 395, "frente_y": 148, "alto": 50}],
        "muros": [{"x0": 0, "x1": 35, "frente_y": 148, "alto": 40},
                  {"x0": 80, "x1": 95, "frente_y": 148, "alto": 40}],
        "aleros": [],
        "limites": LIMITES,
    }
    return luz(img), capas, datos


def cubierta_suelta(img, x, yb):
    L = capa()
    ImageDraw.Draw(L).ellipse([x - 6, yb - 5, x + 6, yb], fill=c("#4a3f3f"))
    ImageDraw.Draw(L).ellipse([x - 3, yb - 4, x + 3, yb - 2], fill=TIERRA[1])
    rect(L, x - 4, yb - 5, x + 2, yb - 5, c("#7a6c6a"))
    pegar(img, contornear(L, NEGRO))


def calle_2():
    R = random.Random(2012)
    img = fondo_comun(2, R)
    capas = {}
    patio_relleno(img, R, [(0, W - 1, 60, 146, 520)])
    # --- fondo
    casita_lejos(img, R, 6, 86, 26, sem=3)
    casita_lejos(img, R, 196, 82, 24, sem=6)
    casita_lejos(img, R, 446, 84, 28, sem=8)
    for x, y, r in ((44, 86, 7), (176, 84, 6), (232, 84, 8), (402, 84, 6), (428, 80, 7), (20, 112, 6),
                    (474, 108, 6)):
        arbusto(img, x, y, R, r)
    alambrado(img, R, 0, 50, 112, alto=11)
    alambrado(img, R, 166, 244, 108, alto=11)
    alambrado(img, R, 386, 479, 106, alto=11)
    letrina(img, 26, 130)
    banano(img, 12, 140)
    gallinero(img, R, 394, 128)
    huerta(img, R, 448, 478, 114, 134)
    banano(img, 440, 126, espejo=True)
    horno(img, 186, 132)
    mamon(img, 208, 124, R)
    rect(img, 170, 138, 176, 139, PALO[1])                           # leña apilada
    rect(img, 171, 136, 177, 137, PALO[2])
    rect(img, 170, 140, 178, 141, PALO[2])
    for x in (170, 173, 176):
        P(img, x, 138, PALO[3])
    # --- casa D
    rosa_p = tn("#8a4a3a", "#b86a50", "#d99072")
    casa(img, R, 50, 165, 148, 50, 112, rosa_p,
         [(76, "reja", rosa_p, tn("#c9c0a8", "#efe6cf", "#fff8e8")), (146, "postigos", rosa_p)],
         oxido=0.8, parches=[(54, 104, 62, 110), (150, 100, 162, 106)], sem=4)
    antena(img, 66, 85)
    perro_dormido(img, 98, 151)
    lata(img, 131, 149, R, planta="suegra", color=ROJO, grande=True)
    lata(img, 139, 149, R, planta="mata", color=CHAPA[1:4])
    banco_largo(img, 62, 86, 149)
    tambor(img, 171, 148, R, ton=tn("#3a3a44", "#5a5a66", "#8a8a96"))
    alambrado(img, R, 0, 48, 142, alto=12)
    gallina(img, 30, 148, R, color="colorada", espejo=True)
    gallina(img, 16, 147, R, color="bataraza")
    alambrado(img, R, 180, 243, 143, alto=12)
    # --- casa C: la de la galería. Querida: piso de ladrillo barrido, plantas en latas, cortina, mate.
    x0, x1, yb = 245, 385, 140
    for y in range(yb, 171):                                         # piso de ladrillos de la galería
        for x in range(x0 - 2, x1 + 3):
            fila = (y - yb) // 3
            if (y - yb) % 3 == 2 or (x + fila * 4) % 8 == 0:
                col = c("#e6b48c") if hsh(x, y, 3) % 5 else TIERRA[3]
            else:
                h = hsh((x + fila * 4) // 8, fila, 6) % 10
                col = LADR[4] if h < 5 else LADR[3] if h < 8 else c("#f8c898")
            if (x in (x0 - 2, x1 + 2) or y == 170) and hsh(x, y, 2) % 4 == 0:
                col = TIERRA[2]                                      # borde comido
            P(img, x, y, col)
    for _ in range(26):                                              # tierrita sobre el piso
        P(img, R.randint(x0, x1), R.randint(yb + 4, 170), TIERRA[3])
    cort = tn("#b8507c", "#e284a8", "#f6b8cc")
    casa(img, R, x0, x1, yb, 54, 352, cort,
         [(284, "abierta", None, tn("#c9c0a8", "#efe6cf", "#fff8e8"))],
         puerta_tipo="cortina", oxido=0.3, parches=[], sem=6, penumbra=True, pintada=(CAL, 8), techo=11)
    cruz(img, 337, 107)
    almanaque(img, 305, 109)
    banco_largo(img, 255, 277, 141)
    poner(img, sprite(BALDE, {"b": AZUL[1], "B": AZUL[2], "d": AZUL[0], "h": CHAPA[1]}, CONT), 262, 134)
    lata(img, 273, 134, R, planta="helecho", color=AMAR)
    escoba(img, 368, 140)
    lata(img, 377, 141, R, planta="malvon", color=ROJO, grande=True)
    lata(img, 332, 141, R, planta="suegra", color=tn("#3f8a7a", "#5fb09a", "#9cd4c0"), grande=True)
    lata(img, 324, 141, R, planta="malvon", color=AZUL)
    lata(img, 298, 141, R, planta="potus", color=CHAPA[1:4])
    mesita(img, 274, 160)
    # latas al pie de la galería, del lado de la calle
    lata(img, 252, 172, R, planta="malvon", color=ROJO, grande=True)
    lata(img, 260, 173, R, planta="mata", color=AMAR)
    lata(img, 377, 172, R, planta="aloe", color=AZUL, grande=True)
    lata(img, 369, 173, R, planta="malvon", color=CHAPA[1:4])
    cubierta_planta(img, 396, 150, R)
    tambor(img, 239, 139, R, bajada=52)
    # el poste de la luz y los cables
    pl, bx, by = poste_luz(R)
    cables(img, 222, 146 - 92 + 4)
    linea(img, [(222, 64), (169, 85)], c("#6e5c58"))
    linea(img, [(223, 64), (241, 76)], c("#6e5c58"))
    pegar(img, pl, 222 - bx, 146 - by)
    rect(img, 220, 147, 226, 147, TIERRA[0])
    medidor(img, 40, 147)
    img = detalles_calle(img, R, 2, libres=[(240, 138, 390, 176), (104, 146, 120, 154)])
    alambrado(img, R, 150, 400, 271, alto=13, paso=17)
    pila_ladrillos(img, 430, 266)
    gallina(img, 60, 266, R, color="blanca")
    # --- capas: la galería (techo de chapa + postes de palo) y los árboles
    capas["galeria"] = galeria(R, x0, x1, yb)
    for nombre, (bx, by), radio, tipo, sem in (("arbol_t4", (425, 150), 24, "borracho", 41),
                                                ("arbol_t5", (120, 256), 20, "paraiso", 42)):
        im, (dx, dy) = arbol_capa(random.Random(sem), radio, tipo)
        capas[nombre] = (im, (bx + dx, by + dy), by)
    datos = {
        "arboles": [{"base": [425, 150], "radio": 24}, {"base": [120, 256], "radio": 20}],
        "casas": [{"x0": 50, "x1": 165, "frente_y": 148, "alto": 50},
                  {"x0": 245, "x1": 385, "frente_y": 140, "alto": 54}],
        "muros": [],
        "aleros": [{"x0": 245, "x1": 385, "y0": 140, "y1": 170}],
        "limites": LIMITES,
        "sillas": {"vecina": [300, 162], "visita": [334, 166]},
    }
    return luz(img), capas, datos


def galeria(R, x0, x1, yb):
    """Techo de chapa de la galería + tres postes de palo. Capa aparte: Rena pasa por debajo."""
    L = capa()
    yt = yb - 54
    y_a, y_b = yt - 1, yt + 13                                       # el techo, en pantalla
    techo_chapa(L, x0 - 5, x1 + 5, y_a, y_b, sem=21, oxido=0.85, R=R)
    rect(L, x0 - 4, y_b + 1, x1 + 4, y_b + 3, PALO[1])               # la solera (el palo largo de adelante)
    rect(L, x0 - 4, y_b + 1, x1 + 4, y_b + 1, PALO[3])
    rect(L, x0 - 4, y_b + 3, x1 + 4, y_b + 3, PALO[0])
    for px in (x0 + 1, (x0 + x1) // 2 + 1, x1 - 3):                  # postes (horcones)
        rect(L, px, y_b + 4, px + 2, 170, PALO[1])
        rect(L, px, y_b + 4, px, 170, PALO[3])
        rect(L, px + 2, y_b + 4, px + 2, 170, PALO[0])
        for y in range(y_b + 9, 168, 11):
            P(L, px + 1, y, PALO[0])
            P(L, px + 1, y + 4, PALO[2])
        for k in range(1, 5):                                        # horqueta
            P(L, px - k, y_b + 3 + k, PALO[1])
            P(L, px + 2 + k, y_b + 3 + k, PALO[1])
        rect(L, px - 1, 170, px + 3, 170, PALO[0])
    L = contornear(L, CONT)
    # cosas colgadas de la solera: un helecho en lata y una ristra
    hx = x0 + 34
    rect(L, hx, y_b + 5, hx, y_b + 9, HIERRO[2])
    lata(L, hx, y_b + 16, R, planta="helecho", color=AZUL, grande=True)
    for dx in (-5, -3, 3, 5):
        for j in range(R.randint(3, 6)):
            P(L, hx + dx, y_b + 14 + j, VERDE[2] if j % 2 else VERDE[1])
    hx = x1 - 26
    rect(L, hx, y_b + 5, hx, y_b + 8, HIERRO[2])
    lata(L, hx, y_b + 15, R, planta="potus", color=ROJO, grande=True)
    for dx in (-4, 4):
        for j in range(R.randint(5, 9)):
            P(L, hx + dx, y_b + 12 + j, VERDE[2] if j % 2 else VERDE[1])
    caja = L.getbbox()
    return L.crop(caja), (caja[0], caja[1]), 170


def luz(img):
    """El sol: blanquea apenas el cielo cerca del horizonte y lava el fondo (resolana)."""
    a = np.array(img).astype(float)
    for y in range(HORIZONTE - 10, 100):
        t = max(0.0, 1 - abs(y - HORIZONTE - 4) / 46.0) * 0.20
        a[y, :, :3] += (np.array([255, 250, 226]) - a[y, :, :3]) * t
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


# ----------------------------------------------------------------------------- sprites sueltos
def silla_madera():
    """Silla de madera con asiento de paja, en 3/4, mirando a la derecha. 16x26, pie en (7, 25)."""
    L = capa(14, 24)
    m = MADERA
    rect(L, 4, 0, 5, 12, m[2])                                       # parante de atrás, el de lejos
    rect(L, 4, 14, 5, 20, m[1])
    rect(L, 12, 13, 13, 21, m[1])                                    # pata de adelante, la de lejos
    for y in (2, 3, 7, 8):                                           # travesaños del respaldo
        rect(L, 1, y, 4, y, m[3] if y in (2, 7) else m[2])
    rect(L, 0, 1, 1, 23, m[3])                                       # parante de atrás, el de cerca
    rect(L, 1, 1, 1, 23, m[2])
    P(L, 0, 0, m[3]); P(L, 1, 0, m[2])
    for k, y in enumerate((10, 11, 12)):                             # asiento de paja (totora)
        for x in range(3 - k, 14 - k):
            P(L, x, y, PAJA[2] if (x + y) % 2 else PAJA[3])
        P(L, 13 - k, y, PAJA[1])
    for x in range(4, 12, 3):
        P(L, x, 11, PAJA[0])
    rect(L, 0, 13, 11, 14, m[3])                                     # bastidor
    rect(L, 0, 14, 11, 14, m[2])
    rect(L, 10, 15, 11, 23, m[3])                                    # pata de adelante, la de cerca
    rect(L, 11, 15, 11, 23, m[2])
    rect(L, 2, 19, 9, 19, m[2])                                      # travesaño de abajo
    g = capa(16, 26)
    g.alpha_composite(L, (1, 1))
    return contornear(g, CONT)


def silla_plastico():
    """Silla blanca de plástico (de las apilables), en 3/4, mirando a la derecha. 16x26."""
    L = capa(14, 24)
    b = tn("#b8ad9c", "#d9d0c0", "#f4eee0", "#ffffff")
    for y in range(0, 12):                                           # respaldo (con ranuras)
        x0 = 0 if y > 1 else 1
        rect(L, x0, y, 4, y, b[2])
        P(L, x0, y, b[3])
    for y in range(3, 9):
        P(L, 2, y, b[0])
        P(L, 4, y, b[1])
    rect(L, 1, 0, 3, 0, b[3])
    for k, y in enumerate((10, 11, 12)):                             # asiento
        rect(L, 3 - k, y, 13 - k, y, b[3] if k < 2 else b[2])
    rect(L, 0, 13, 11, 13, b[1])
    linea(L, [(1, 6), (10, 7)], b[2])                                # apoyabrazos
    rect(L, 10, 7, 11, 9, b[2])
    rect(L, 10, 8, 10, 12, b[1])
    for (xa, xb) in ((0, 0), (10, 11)):                              # patas abiertas (cerca)
        for y in range(14, 24):
            d = (y - 14) // 5
            if xa == 0:
                rect(L, xa - 0, y, xa + 1, y, b[2])
            else:
                rect(L, xa + d - 1, y, xb + d - 1, y, b[2])
                P(L, xb + d - 1, y, b[1])
    rect(L, 4, 14, 5, 20, b[0])                                      # patas de lejos
    rect(L, 12, 13, 13, 20, b[1])
    g = capa(16, 26)
    g.alpha_composite(L, (1, 1))
    return contornear(g, CONT)


CABEZA_VECINA = [          # canosa, con rodete; perfil a la derecha
    "....AAAAAAAA....",
    "...ABCDBCCDBA...",
    "..ABCCCCBCCCCA..",
    ".AABCCBCCCCBCCA.",
    "ABBACBCCCBCCDDA.",
    "ABCACCCCBCCDDDA.",
    "AGGABCCCCCDDEDA.",
    ".AAACBCCCFDDEDA.",
    "...AGCCCDDHDDDDA",
    "....AGCDDHHDDIA.",
    ".....AAFDDDIIA..",
    ".......AAFFDA...",
]


def vecina_cuadro(abanica):
    """Señora mayor sentada en su silla de paja, mirando a la derecha. 24x48, pies en y=47."""
    L = capa(24, 48)
    A = NEGRO
    piel, piel_s, piel_l = PIEL[1], PIEL[0], PIEL[2]
    bat = tn("#4f7f9c", "#7fb0c8", "#b4d6e2")                        # batón celeste floreado
    m = MADERA
    # --- la silla (de costado)
    rect(L, 4, 21, 5, 46, m[3])                                      # parante de atrás
    rect(L, 5, 21, 5, 46, m[2])
    rect(L, 4, 20, 5, 20, m[3])
    rect(L, 4, 33, 16, 34, PAJA[2])                                  # asiento
    rect(L, 4, 35, 16, 35, m[2])
    rect(L, 15, 36, 16, 46, m[3])                                    # pata de adelante
    rect(L, 16, 36, 16, 46, m[2])
    rect(L, 6, 42, 14, 42, m[2])
    # --- piernas y pollera del batón
    rect(L, 7, 30, 18, 35, bat[1])                                   # falda sobre los muslos
    rect(L, 14, 36, 19, 41, bat[1])                                  # cae por delante de las rodillas
    rect(L, 14, 41, 19, 41, bat[0])
    rect(L, 7, 35, 13, 35, bat[0])
    rect(L, 18, 31, 19, 36, bat[2])                                  # rodilla al sol
    rect(L, 15, 42, 17, 44, piel)                                    # canilla
    P(L, 15, 42, piel_s); P(L, 15, 43, piel_s)
    rect(L, 14, 45, 19, 46, c("#3a3a44"))                            # alpargatas
    rect(L, 14, 46, 20, 46, c("#e8d9b4"))
    P(L, 20, 45, c("#3a3a44"))
    # --- torso
    rect(L, 7, 20, 14, 30, bat[1])
    rect(L, 7, 20, 8, 30, bat[0])                                    # espalda en sombra
    rect(L, 13, 22, 14, 29, bat[2])
    rect(L, 6, 22, 6, 29, bat[0])
    rect(L, 12, 20, 13, 20, piel)                                    # escote
    for (fx, fy) in ((10, 23), (12, 27), (9, 28), (11, 32), (15, 33), (17, 38), (15, 39), (9, 33), (17, 32)):
        P(L, fx, fy, c("#fff8e8"))                                   # florcitas del batón
    for (fx, fy) in ((11, 25), (13, 31), (16, 36), (8, 31)):
        P(L, fx, fy, ROSA[1])
    # --- cabeza
    pal = {"A": A, "B": c("#e6dcd8"), "C": c("#bdb0b0"), "D": piel, "E": c("#4a2f2a"), "F": piel_s,
           "G": c("#8d7f86"), "H": c("#d98a72"), "I": piel_l}
    cab = sprite(CABEZA_VECINA, pal)
    L.alpha_composite(cab, (1, 8))
    P(L, 13, 18, piel)                                               # la sonrisa
    P(L, 12, 18, c("#a8544a"))
    P(L, 13, 17, c("#a8544a"))
    # --- brazo y cartón
    carton = tn("#a8744a", "#cf9a66", "#e6ba88")
    if not abanica:
        rect(L, 9, 22, 11, 28, bat[2])                               # brazo apoyado
        rect(L, 9, 22, 9, 28, bat[1])
        rect(L, 10, 28, 15, 30, piel)                                # antebrazo sobre la falda
        rect(L, 10, 30, 14, 30, piel_s)
        rect(L, 15, 27, 20, 32, carton[1])                           # el cartón, descansando
        rect(L, 15, 27, 20, 27, carton[2])
        rect(L, 20, 27, 20, 32, carton[0])
        P(L, 17, 30, carton[0])
        rect(L, 15, 29, 16, 30, piel_l)                              # la mano que lo tiene
    else:
        rect(L, 9, 22, 11, 26, bat[2])
        rect(L, 9, 22, 9, 26, bat[1])
        rect(L, 11, 24, 13, 26, bat[2])
        rect(L, 13, 22, 16, 24, piel)                                # antebrazo levantado
        rect(L, 13, 24, 15, 24, piel_s)
        rect(L, 17, 20, 18, 22, piel_l)                              # la mano
        for k in range(7):                                           # el cartón, inclinado, cerca de la cara
            rect(L, 18 + (k // 3), 14 + k, 22 - (0 if k > 1 else 1) + (k // 4) - (k // 6) * 2, 14 + k,
                 carton[1] if k else carton[2])
        P(L, 22, 17, carton[0]); P(L, 23, 18, carton[0])
        P(L, 20, 16, carton[2])
    g = contornear(L, A)
    # el contorno no debe salirse del cuadro: ya está adentro de 24x48
    if abanica:                                                      # airecito
        P(g, 22, 12, c("#ffffff")); P(g, 23, 11, c("#ffffff"))
    return g


def vecina_sentada():
    hoja = capa(48, 48)
    hoja.alpha_composite(vecina_cuadro(False), (0, 0))
    hoja.alpha_composite(vecina_cuadro(True), (24, 0))
    return hoja


# íconos del kit de interfaz (arte/fuentes/ui_kit.py): grilla 14x14 + 1 px de contorno #4a2f2a
TINTA = c("#4a2f2a")
UI = {"o": c("#f2c14e"), "a": c("#f7d97e"), "l": c("#fff1c1"), "c": c("#fff8e8"), "s": c("#f3e6cf"),
      "b": c("#a8434a"), "r": c("#e07a7a"), "R": c("#f4b6b0"), "v": c("#6f9a5a"), "V": c("#a8c483"),
      "w": c("#8fc7d6"), "W": c("#c4e6ec"), "h": c("#5f9fb4"), "m": c("#c98552"), "t": TINTA}
SOL = ["......a.......",
       "......a.......",
       ".a....o....a..",
       "..o.......o...",
       "....aaaaa.....",
       "...alllaao....",
       "aa.allaaao.oaa",
       "...alaaaoo....",
       "...aaaaooo....",
       "....ooooo.....",
       "..o.......o...",
       ".a....o....a..",
       "......a.......",
       "......a......."]
TERMO = [".....bbbb.....",
         "....rRrrrb....",
         "....rrrrrb....",
         "...tttttttt...",
         "...cXXXXXXstt.",
         "...cXXXXXXs.st",
         "...cXXXXXXs.st",
         "...cXXXXXXs.st",
         "...cXXXXXXs.st",
         "...cXXXXXXs.st",
         "...cXXXXXXstt.",
         "...cXXXXXXs...",
         "...rrrrrrrb...",
         "....bbbbbb...."]


def icono(filas, pal):
    im = capa(16, 16)
    for j, fila in enumerate(filas):
        for i, ch in enumerate(fila):
            if ch != ".":
                im.putpixel((i + 1, j + 1), pal[ch])
    return contornear(im, TINTA)


def termo():
    """Termito de plástico, 3 cuadros de 16x16: lleno, a la mitad, vacío."""
    hoja = capa(48, 16)
    for k, nivel in enumerate((0, 4, 8)):                            # filas vacías desde arriba
        filas = []
        for j, fila in enumerate(TERMO):
            if "X" in fila:
                jj = j - 4
                if jj < nivel:
                    rel = "csssss"                                   # plástico vacío, traslúcido
                elif jj == nivel:
                    rel = "WWWWWW"                                   # la superficie del agua
                else:
                    rel = "Wwwwwh"
                fila = fila.replace("XXXXXX", rel)
            filas.append(fila)
        hoja.alpha_composite(icono(filas, UI), (k * 16, 0))
    return hoja


# ----------------------------------------------------------------------------- previews
def componer(base, capas, extras=()):
    """Base + capas + personajes, ordenados por la y del pie (como va a hacer el juego)."""
    cosas = [(orden, im, pos) for (im, pos, orden) in capas.values()]
    cosas += [(yb, im, (x - im.width // 2, yb - im.height + 1)) for (im, x, yb) in extras]
    out = base.copy()
    for _, im, pos in sorted(cosas, key=lambda q: q[0]):
        pegar(out, im, pos[0], pos[1])
    return out


def sombras_de_muestra(base, datos):
    """SÓLO para el preview: una idea de las sombras que va a dibujar el juego (media mañana)."""
    m = np.zeros((H, W), bool)
    yy, xx = np.mgrid[0:H, 0:W]
    for a in datos["arboles"]:
        bx, by = a["base"]
        r = a["radio"]
        m |= ((xx - (bx - r * 0.9)) / (r * 1.25)) ** 2 + ((yy - (by + r * 0.30)) / (r * 0.55)) ** 2 <= 1
    for al in datos["aleros"]:
        m |= (xx >= al["x0"] - 6) & (xx <= al["x1"]) & (yy >= al["y0"]) & (yy <= al["y1"])
    m &= yy >= 140
    a = np.array(base).astype(float)
    for k, f in enumerate((0.70, 0.66, 0.80)):
        a[:, :, k][m] *= f
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def cuadro(ruta, i=0, w=24):
    im = Image.open(ruta).convert("RGBA")
    return im.crop((i * w, 0, i * w + w, im.height))


def preview(c1, capas1, d1, c2, capas2, d2, sprites):
    pers = RAIZ / "personajes"
    rena_ab = cuadro(pers / "rena_chaco" / "rena_chaco_quieta_abajo.png")
    rena_de = cuadro(pers / "rena_chaco" / "rena_chaco_quieta_derecha.png")
    rena_se = cuadro(pers / "rena_chaco" / "rena_chaco_sentada_banco_derecha.png")
    oco = cuadro(pers / "oco_chaco" / "oco_chaco_quieto_abajo.png")
    vec = sprites["vecina_sentada"].crop((24, 0, 48, 48))
    e1 = [(rena_ab, 150, 200), (oco, 196, 214), (rena_de, 60, 168)]
    e2 = [(vec, 300, 162), (sprites["silla_madera"], 334, 166),
          (rena_de, 214, 196), (oco, 190, 206),
          (sprites["silla_plastico"], 150, 170)]
    p1 = componer(sombras_de_muestra(c1, d1), capas1, e1)
    p2 = componer(sombras_de_muestra(c2, d2), capas2, e2)
    hoja = Image.new("RGBA", (W, H * 2 + 4), c("#4a2f2a"))
    hoja.alpha_composite(p1, (0, 0))
    hoja.alpha_composite(p2, (0, H + 4))
    return hoja


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "capas").mkdir(exist_ok=True)
    c1, capas1, d1 = calle_1()
    c2, capas2, d2 = calle_2()
    c1.save(SALIDA / "calle_1.png")
    c2.save(SALIDA / "calle_2.png")
    pos = {}
    for nombre, capas, d in (("calle_1", capas1, d1), ("calle_2", capas2, d2)):
        entrada = {"capas": {}}
        for n, (im, esquina, orden) in capas.items():
            im.save(SALIDA / "capas" / f"{n}.png")
            entrada["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
        entrada.update(d)
        pos[nombre] = entrada
    (SALIDA / "posiciones.json").write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    sprites = {"silla_madera": silla_madera(), "silla_plastico": silla_plastico(),
               "vecina_sentada": vecina_sentada(), "termo": termo(), "sol": icono(SOL, UI)}
    for n, im in sprites.items():
        im.save(SALIDA / f"{n}.png")
    hoja = preview(c1, capas1, d1, c2, capas2, d2, sprites)
    hoja.save(SALIDA / "preview_chaco.png")
    hoja.resize((hoja.width * 3, hoja.height * 3), Image.NEAREST).save(SALIDA / "preview_chaco_x3.png")
    # hoja de sprites sueltos, ampliada (para mirar)
    hs = Image.new("RGBA", (150, 52), c("#ecc08c"))
    x = 2
    for n in ("silla_madera", "silla_plastico", "vecina_sentada", "termo", "sol"):
        hs.alpha_composite(sprites[n], (x, 50 - sprites[n].height))
        x += sprites[n].width + 4
    hs.resize((hs.width * 6, hs.height * 6), Image.NEAREST).save(SALIDA / "preview_sprites_x6.png")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
