#!/usr/bin/env python3
"""Puerto Madero de noche: el nivel donde se ponen de novios. Dos salas y una lanchita.

Genera en arte/escenarios/puerto_madero/:
  dique.png                la caminatita hasta La Parolaccia: el dique, el Puente de la Mujer, la luna (480x270)
  costanera.png            la baranda de los candados frente a los rascacielos, donde le pidió ser su novia (480x270)
  lancha.png               lanchita de paseo, 2 cuadros de 48x16 lado a lado (las luces titilan), mira a la derecha
  capas/*.png              lo que tapa a los personajes por orden Y (los canteros de adelante del dique)
  posiciones.json          claves "dique" y "costanera": limites, marcas, capas (+ obstaculos)
  preview_puerto_madero.png  las dos salas lado a lado, x2, con las marcas como puntitos

Lo inconfundible: el mástil blanco inclinado del Puente de la Mujer con su arpa de cables, los docks de ladrillo,
las grúas viejas del puerto, las torres con las ventanitas prendidas y su reflejo temblando en el agua, la baranda
de tubos con los candados, el asfalto con piedritas y la hilera de adoquines de granito en diagonal.

Cómo está hecho: primero se pinta la otra orilla entera (cielo, torres, docks); el agua se arma espejando esas
mismas filas con un temblor por fila y cortes de onda, y arriba se suman las estelas largas de los faroles.

Uso:  python3 arte/fuentes/escenario_puerto_madero.py
"""
from pathlib import Path
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cocina import (                                         # noqa: E402
    c, tn, P, rect, linea, capa, pegar, contornear, hsh, ruido, elipse, componer, cuadro)
from escenario_colegio import LET                                      # noqa: E402
from escenario_jobs import dt, B4, texto_e, ancho_e, recortar, punto   # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "puerto_madero"
W, H = 480, 270

# ----------------------------------------------------------------------------- dique: medidas
D_ORILLA = 118                   # donde la otra orilla toca el agua
D_MUELLE = 174                   # el borde de este lado (cordón de granito)
D_VEREDA = 184                   # desde acá se camina
D_FAROLES = (36, 224, 316)
RESTO_X = 398                    # donde arranca la fachada de La Parolaccia
RESTO_Y = 207                    # el pie de la fachada
LIM_DIQUE = [8, 184, 464, 78]
MARCAS_DIQUE = {
    "entrada": [24, 226],
    "puerta": [452, 214],
    "puente": [130, 200],
    "luna": [330, 200],
    "lancha_y": [0, 150],
}
OBST_DIQUE = [[RESTO_X, 184, W - RESTO_X, RESTO_Y - 183], [346, 184, 52, 19]]   # la fachada y la mesita de la terraza

# ----------------------------------------------------------------------------- costanera: medidas
C_ORILLA = 112
C_MUELLE = 174                   # la cornisa de piedra del otro lado de la baranda
C_BARANDA = (165, 190)           # pasamanos, pie de los parantes
C_VEREDA = 197
C_FAROL = 340
LIM_COSTA = [8, 197, 464, 65]
MARCAS_COSTA = {
    "entrada": [20, 236],
    "lugar": [300, 212],
    "oco_lugar": [276, 214],
    "senor_entrada": [474, 244],
    "senor": [350, 232],
}

# ----------------------------------------------------------------------------- paletas
NOCHE = tn("#04050c", "#070914", "#0a0e1e", "#0e1429", "#131c36", "#1a2644", "#22325a")
AGUA = tn("#04060e", "#070b18", "#0a1122", "#0e1830", "#14223e", "#1c2e50")
PIEDRA_T = tn("#2a2c3a", "#444652", "#62626c", "#86848a", "#a8a49c", "#c8c2b0")     # torres claras
HORMI = tn("#12141c", "#1c1e28", "#2a2c36", "#3c3c46", "#525056")                   # torres oscuras
VIDRIO = tn("#070a14", "#0c111e", "#121a2c", "#1a243e", "#243252")                  # torres de vidrio
VIDRIO_AZ = tn("#0c1830", "#142648", "#1e3864", "#2c4e86", "#4670b0")
LEJOS = tn("#0b0f1e", "#101628", "#161e34", "#1e2842")                              # siluetas del fondo
CALIDAS = [c("#ffcf7a"), c("#ffb850"), c("#ffe6a8"), c("#f09a40"), c("#fff2cc")]
FRIAS = [c("#b8dcff"), c("#e4f4ff"), c("#8ec0f0")]
LADR = tn("#1e1018", "#2c161c", "#3e1e22", "#522826", "#6a322a", "#864432", "#a65a3c", "#c67a4c", "#e09e62")
GRANITO = tn("#1c1d26", "#282932", "#363740", "#48484e", "#5e5c60", "#787474", "#96908a")
ASFALTO = tn("#131318", "#1a1a20", "#232228", "#2d2b30", "#39363a", "#474346")
PIEDRA_L = tn("#34342e", "#4e4e42", "#6c6a58", "#8c886c", "#aaa482", "#c6be98")     # la cornisa, luz amarillenta
ACERO = tn("#262a36", "#424856", "#687080", "#949ca8", "#c4c8cc", "#eef0ee")
HIERRO = tn("#0a0a12", "#14141c", "#22222c", "#343440", "#4c4a54")
OXIDO = tn("#2a1a16", "#44281c", "#623a24", "#84522e")
CREMA = tn("#74664c", "#a08e68", "#c8b486", "#e6d6a8", "#f8ecc8", "#fffae8")
VERDE_N = tn("#0a1812", "#10261a", "#183822", "#24502c", "#387036", "#5a9444")
BLANCO_P = tn("#4a5468", "#7c869a", "#b4bcca", "#e8ecf2", "#ffffff")                # el puente
MADERA_N = tn("#241612", "#382018", "#523020", "#70442a", "#926036", "#b88046")
TOLDO = tn("#30080f", "#4c0e18", "#6e1622", "#92222e", "#b4363e")
NEON_R = tn("#6a0c46", "#b81a80", "#ff3eb8", "#ff8ada", "#ffdcf4")
LUZ = c("#ffd088")
LUZ_F = c("#fff4d0")
TINTA = c("#06070e")
CANDADOS = [tn("#7a5a1c", "#c8982e", "#f4d468"), tn("#5a6270", "#98a2b0", "#e0e6ec"), tn("#7a1c28", "#c83a44", "#ff8a80"),
            tn("#1c3c7a", "#3a6ac8", "#8ab4ff"), tn("#8a2a66", "#e060a8", "#ffb0dc"), tn("#6a4a1a", "#a87a2a", "#dcb450")]

_BAY = np.array(B4)


# ----------------------------------------------------------------------------- utilidades
def esc(pasos):
    """Perfil de una torre por escalones: [(y_desde, x_izq, x_der), ...] de arriba hacia abajo."""
    def f(y):
        r = (0, -1)
        for (y0, xl, xr) in pasos:
            if y >= y0:
                r = (xl, xr)
        return r
    return f


def baja(tonos, col, k=1):
    return tonos[max(0, tonos.index(col) - k)]


def sube(tonos, col, k=1):
    return tonos[min(len(tonos) - 1, tonos.index(col) + k)]


def sello(img, L, col=TINTA):
    img.alpha_composite(contornear(L, col))


def halo(img, cx, cy, rx, ry, col, f, pot=1.6, niveles=5, modo="mezcla", caja=None):
    """Luz redonda tramada. modo "mezcla": tiñe hacia el color (resplandores en el aire).
    modo "luz": aclara lo que hay debajo sin borrarle la textura (charcos de luz en el piso)."""
    a = np.array(img).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2)
    t = np.clip(1 - d, 0, 1) ** pot
    bay = (_BAY[yy % 4, xx % 4] + 0.5) / 16
    q = np.clip(np.floor(t * niveles + bay) / niveles, 0, 1) * f
    if caja:
        m = np.zeros((h, w), bool)
        m[max(0, caja[1]):caja[3] + 1, max(0, caja[0]):caja[2] + 1] = True
        q = q * m
    q = q[..., None]
    rgb = a[:, :, :3]
    cc = np.array(col[:3], float)
    if modo == "luz":
        rgb = rgb + q * (rgb * 1.5 * cc / 255 + cc * 0.14)
    else:
        rgb = rgb * (1 - q) + cc * q
    a[:, :, :3] = np.clip(rgb, 0, 255)
    img.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))


def sombra(img, x0, y0, x1, y1, f=0.4):
    halo(img, (x0 + x1) / 2 + 0.5, (y0 + y1) / 2 + 0.5, (x1 - x0) / 2 + 1, (y1 - y0) / 2 + 1, (4, 4, 10), f, pot=0.7,
         niveles=3)


def mezcla_px(img, x, y, col, f):
    if 0 <= x < img.width and 0 <= y < img.height:
        p = img.getpixel((x, y))
        img.putpixel((x, y), (int(p[0] * (1 - f) + col[0] * f), int(p[1] * (1 - f) + col[1] * f),
                              int(p[2] * (1 - f) + col[2] * f), 255))


# ----------------------------------------------------------------------------- cielo
def cielo(img, y1, horizonte, sem, brillo=1.0):
    n = ruido(W, H, 46, sem)
    n2 = ruido(W, H, 12, sem + 1)
    for y in range(y1):
        t = y / horizonte
        for x in range(W):
            v = 0.06 + 0.50 * (t ** 2.2) * brillo + 0.10 * n[y][x] + 0.04 * n2[y][x]
            P(img, x, y, dt(NOCHE, v, x, y))


def estrellas(img, y_max, cant, sem, evitar=None):
    r = random.Random(sem)
    for k in range(cant):
        x, y = r.randrange(2, W - 2), r.randrange(2, y_max)
        if evitar and evitar(x, y):
            continue
        m = (1 - y / y_max) ** 0.6                                    # cerca de la ciudad se apagan
        cl = r.random() * m
        if cl > 0.80:
            P(img, x, y, c("#ffffff"))
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                mezcla_px(img, x + dx, y + dy, c("#a8bce8"), 0.45)
        elif cl > 0.36:
            P(img, x, y, c("#c4d2f2") if r.random() < 0.7 else c("#f4e6c0"))
        elif cl > 0.08:
            P(img, x, y, c("#6c7ca8"))
        else:
            P(img, x, y, c("#3a4670"))


def luna(img, cx, cy, r=9.5):
    halo(img, cx, cy, 44, 44, c("#3c5488"), 0.40, pot=1.8, niveles=6)
    halo(img, cx, cy, 20, 20, c("#8ea8d8"), 0.42, pot=1.4, niveles=4)
    crateres = [(-3.5, -2.5, 2.2), (2.5, 1.5, 2.6), (-1.5, 4.0, 1.6), (4.0, -4.0, 1.4), (-5.5, 2.5, 1.2)]
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            col = c("#f6efd0")
            if math.hypot(dx + 2.5, dy + 2.5) < r * 0.62:
                col = c("#fffbea")
            if math.hypot(dx + 2.0, dy + 2.0) > r * 1.02:
                col = c("#dcd3b0")
            if d > r - 1.0 and (dx > 0 or dy > 0):
                col = c("#c8c0a4")
            for (qx, qy, qr) in crateres:
                if math.hypot(dx - qx, dy - qy) < qr:
                    col = c("#d6cca8") if math.hypot(dx - qx + 0.6, dy - qy + 0.6) < qr * 0.9 else c("#e8dfbc")
            P(img, x, y, col)


# ----------------------------------------------------------------------------- torres
def torre(img, perfil, top, base, pal, sem, paso=(3, 3), p=0.22, redonda=False, frio=0.12, lado=0.70, vent=1,
          apag=True, filo=True):
    """Torre con su grilla de ventanitas. perfil(y) -> (x_izq, x_der)."""
    for y in range(top, base):
        xl, xr = perfil(y)
        if xr < xl:
            continue
        an = max(1, xr - xl)
        for x in range(xl, xr + 1):
            r = (x - xl) / an
            if redonda:
                v = 0.84 - abs(r - 0.30) * 1.30
            else:
                v = 0.66 if r < lado else 0.28
            v += (hsh(x // 6, y // 9, sem) % 5 - 2) * 0.025
            P(img, x, y, dt(pal, v, x, y))
        if filo and not redonda:
            P(img, xl, y, pal[-1] if y % 3 else pal[-2])              # el filo que agarra la luz de la ciudad
    for gy in range(top + 2, base - 1, paso[1]):
        xl, xr = perfil(gy)
        for gx in range(xl + 2, xr - vent, paso[0]):
            h = hsh(gx, gy, sem + 7)
            zona = (hsh(gx // 10, gy // 13, sem + 3) % 8) / 8
            if h / 1023 < p * (0.25 + 1.6 * zona):
                col = FRIAS[h % 3] if (h >> 3) % 100 < frio * 100 else CALIDAS[h % 5]
                if (h >> 5) % 3 == 0:                                 # algunas, con la cortina corrida
                    col = (col[0] * 2 // 3, col[1] * 2 // 3, col[2] * 2 // 3, 255)
                for k in range(vent):
                    P(img, gx + k, gy, col)
            elif apag:
                for k in range(vent):
                    P(img, gx + k, gy, pal[0])


def silueta(img, x0, x1, top, base, sem, p=0.10):
    """Edificio lejano, casi una sombra, con alguna ventanita."""
    for y in range(top, base):
        for x in range(x0, x1 + 1):
            v = 0.35 + (0.25 if x - x0 < (x1 - x0) * 0.6 else 0.0) + (hsh(x // 4, y // 5, sem) % 3) * 0.05
            P(img, x, y, dt(LEJOS, v, x, y))
    for gy in range(top + 2, base - 1, 3):
        for gx in range(x0 + 1, x1, 3):
            h = hsh(gx, gy, sem)
            if h / 1023 < p:
                col = CALIDAS[h % 5]
                P(img, gx, gy, (col[0] * 3 // 5, col[1] * 3 // 5, col[2] * 3 // 5, 255))


def antena(img, x, y0, y1, luz=c("#ff4a4a")):
    linea(img, [(x, y0), (x, y1)], HORMI[3])
    P(img, x, y0, luz)
    mezcla_px(img, x - 1, y0, luz, 0.35)
    mezcla_px(img, x + 1, y0, luz, 0.35)


# ----------------------------------------------------------------------------- agua
def agua(img, y0, y1, eje, sem, k=1.3):
    """El agua: espeja las filas de arriba del eje, con temblor por fila y cortes de onda."""
    src = np.array(img)[:, :, :3].astype(float)
    n = ruido(W, H, 12, sem)
    n2 = ruido(W, H, 40, sem + 1)
    for y in range(y0, y1 + 1):
        d = y - y0
        prof = d / max(1, y1 - y0)
        ys = eje - 1 - int(d * k)
        amp = 0.5 + prof * 2.4
        for x in range(W):
            v = 0.16 + 0.26 * n[y][x] + 0.20 * n2[y][x] + 0.16 * prof
            base = dt(AGUA, v, x, y)
            col = base
            if ys >= 0:
                dx = int(round(math.sin(y * 1.7 + x * 0.06 + sem) * amp * 0.55 + (hsh(x // 2, y, sem) % 3 - 1) * amp * 0.45))
                s = src[ys, min(W - 1, max(0, x + dx))]
                lum = max(s) / 255
                f = 0.20 + 0.66 * lum ** 0.8
                if hsh(x // (3 + d // 9), y, sem + 5) % 4 == 0:        # la onda corta el reflejo
                    f *= 0.25
                elif d > 6 and y % 2 and hsh(x // 5, y, sem + 9) % 3 == 0:
                    f *= 0.5
                f *= 1 - 0.30 * prof
                col = tuple(int(base[i] * (1 - f) + s[i] * f) // 4 * 4 for i in range(3)) + (255,)
            P(img, x, y, col)
    r = random.Random(sem)                                            # rayitas de las ondas, más largas adelante
    for k_ in range(230):
        y = y0 + 2 + int((r.random() ** 0.7) * (y1 - y0 - 2))
        x = r.randrange(0, W)
        largo = 2 + int((y - y0) / (y1 - y0) * 5 * r.random())
        for i in range(largo):
            mezcla_px(img, x + i, y, AGUA[5] if r.random() < 0.8 else c("#3a5078"), 0.55)
    for x in range(W):                                                # la sombra del muelle de enfrente sobre el agua
        mezcla_px(img, x, y0, TINTA, 0.6)
        mezcla_px(img, x, y0 + 1, TINTA, 0.3)


def estela(img, x, y0, largo, col, sem, ancho=1, f0=0.85):
    """El reflejo largo y tembloroso de una luz puntual."""
    for d in range(largo):
        y = y0 + d
        fade = (1 - d / largo) ** 0.8
        if hsh(x, y, sem) % 9 < 2 + (3 if d > largo * 0.45 else 0):   # cortes
            continue
        dx = int(round(math.sin(y * 1.3 + sem) * (0.4 + d * 0.035)))
        a = ancho if d < largo * 0.5 else max(1, ancho - 1)
        for i in range(a):
            mezcla_px(img, x + dx + i - a // 2, y, col, f0 * fade)
        if d > 4 and hsh(x, y, sem + 3) % 5 == 0:                     # chispitas a los costados
            mezcla_px(img, x + dx + (2 if hsh(x, y, 1) % 2 else -2), y, col, 0.35 * fade)


def reflejar_capa(img, L, eje, y1, f, sem):
    """Refleja una capa suelta (el puente) sobre el agua ya pintada."""
    a = np.array(L)
    for y in range(eje + 1, y1 + 1):
        d = y - eje
        ys = eje - d
        if ys < 0:
            break
        amp = 0.5 + d * 0.035
        for x in range(W):
            dx = int(round(math.sin(y * 1.9 + x * 0.05 + sem) * amp + (hsh(x // 2, y, sem) % 3 - 1) * 0.5))
            xs = min(W - 1, max(0, x + dx))
            s = a[ys, xs]
            if s[3] == 0:
                continue
            ff = f * (1 - d / 90)
            if hsh(x // 3, y, sem + 4) % 4 == 0:
                ff *= 0.3
            mezcla_px(img, x, y, s, ff)


# ----------------------------------------------------------------------------- baranda y candados
def baranda(img, x0, x1, y_top, y_base, postes, cables, tubo_bajo=True):
    """Baranda de tubos: pasamanos grueso, cables finitos, tubo de abajo y parantes con la punta curvada."""
    for cy in cables:                                                 # los cables no llevan contorno (son un hilo)
        for x in range(x0, x1 + 1):
            h = hsh(x // 9, cy, 3) % 5
            P(img, x, cy, ACERO[3] if h == 0 else ACERO[1] if h == 1 else ACERO[2])
    L = capa()
    if tubo_bajo:
        rect(L, x0, y_base - 5, x1, y_base - 5, ACERO[3])
        rect(L, x0, y_base - 4, x1, y_base - 4, ACERO[1])
    rect(L, x0, y_top, x1, y_top, ACERO[4])                           # pasamanos
    rect(L, x0, y_top + 1, x1, y_top + 1, ACERO[3])
    rect(L, x0, y_top + 2, x1, y_top + 2, ACERO[1])
    for x in range(x0, x1 + 1):
        if hsh(x // 13, 7, 2) % 3 == 0:
            P(L, x, y_top, ACERO[5])
        if hsh(x // 17, 9, 4) % 4 == 0:
            P(L, x, y_top + 1, ACERO[2])
    for px in postes:
        rect(L, px, y_top + 5, px, y_base, ACERO[3])                  # parante: una cara con luz y otra en sombra
        rect(L, px + 1, y_top + 5, px + 1, y_base, ACERO[1])
        rect(L, px + 1, y_top + 3, px + 1, y_top + 4, ACERO[3])       # la curva de arriba, hacia el pasamanos
        rect(L, px + 2, y_top + 3, px + 2, y_top + 4, ACERO[1])
        P(L, px + 2, y_top + 2, ACERO[2])
        for cy in cables:                                             # los pasacables
            P(L, px, cy, ACERO[5])
        rect(L, px - 2, y_base + 1, px + 3, y_base + 1, ACERO[2])     # la placa del pie, con sus bulones
        rect(L, px - 2, y_base + 2, px + 3, y_base + 2, ACERO[0])
        P(L, px - 2, y_base + 1, ACERO[4])
        P(L, px + 3, y_base + 1, ACERO[4])
    sello(img, L)


def candado(img, x, y, pal, grande=False):
    """Un candado colgando de un cable (y = la fila del cable)."""
    L = capa()
    P(L, x - 1, y, ACERO[4])
    P(L, x + 1, y, ACERO[4])
    P(L, x, y - 1, ACERO[5])
    alto = 3 if grande else 2
    rect(L, x - 1, y + 1, x + 1, y + alto, pal[1])
    P(L, x - 1, y + 1, pal[2])
    P(L, x + 1, y + alto, pal[0])
    if grande:
        P(L, x, y + 2, pal[0])
    sello(img, L)


def candado_corazon(img, x, y):
    L = capa()
    P(L, x, y - 1, ACERO[5])
    P(L, x - 1, y, ACERO[4])
    P(L, x + 1, y, ACERO[4])
    for (dx, dy, k) in ((-2, 1, 1), (-1, 1, 2), (1, 1, 1), (2, 1, 1), (-2, 2, 1), (-1, 2, 1), (0, 2, 1), (1, 2, 1),
                        (2, 2, 0), (-1, 3, 1), (0, 3, 1), (1, 3, 0), (0, 4, 0)):
        P(L, x + dx, y + dy, CANDADOS[2][k])
    sello(img, L)


# ----------------------------------------------------------------------------- faroles
def farol(img, x, yb, alto, charco=True):
    """Farol de fundición de dos brazos, con los dos globos prendidos. x = eje, yb = pie."""
    yt = yb - alto
    L = capa()
    rect(L, x - 2, yb - 2, x + 2, yb, HIERRO[2])                      # el pie
    rect(L, x - 2, yb - 2, x - 2, yb, HIERRO[4])
    rect(L, x - 1, yb - 7, x + 1, yb - 3, HIERRO[2])
    rect(L, x - 1, yb - 7, x - 1, yb - 3, HIERRO[4])
    rect(L, x - 2, yb - 8, x + 2, yb - 8, HIERRO[3])
    rect(L, x, yt + 6, x, yb - 9, HIERRO[2])                          # el fuste
    rect(L, x - 1, yt + 6, x - 1, yb - 9, HIERRO[4])
    for yy in (yb - 26, yb - 27, yt + 16):                            # anillos
        rect(L, x - 2, yy, x + 1, yy, HIERRO[3])
    for s in (-1, 1):                                                 # los brazos en S
        linea(L, [(x - (1 if s < 0 else 0), yt + 10), (x + s * 4, yt + 5), (x + s * 7, yt + 3), (x + s * 9, yt + 5)],
              HIERRO[3])
        P(L, x + s * 3, yt + 9, HIERRO[3])
    rect(L, x - 1, yt + 1, x, yt + 6, HIERRO[3])                      # el remate
    P(L, x - 1, yt, HIERRO[4])
    sello(img, L)
    for s in (-1, 1):                                                 # los faroles colgantes
        cx = x + s * 9 - (1 if s < 0 else 0)
        G = capa()
        rect(G, cx - 2, yt + 6, cx + 2, yt + 6, HIERRO[3])            # sombrerito
        rect(G, cx - 1, yt + 5, cx + 1, yt + 5, HIERRO[3])
        rect(G, cx - 2, yt + 7, cx + 2, yt + 11, LUZ)
        rect(G, cx - 1, yt + 7, cx + 1, yt + 10, LUZ_F)
        P(G, cx, yt + 8, c("#ffffff"))
        P(G, cx, yt + 9, c("#ffffff"))
        rect(G, cx - 1, yt + 12, cx + 1, yt + 12, c("#f0a848"))
        P(G, cx, yt + 13, HIERRO[3])
        sello(img, G)
    for s in (-1, 1):
        cx = x + s * 9
        halo(img, cx, yt + 9, 22, 20, LUZ, 0.20, pot=1.7, niveles=5)
        halo(img, cx, yt + 9, 9, 9, LUZ_F, 0.42, pot=1.2, niveles=3)
    for s in (-1, 1):                                                 # el globo vuelve a quedar nítido arriba del halo
        cx = x + s * 9 - (1 if s < 0 else 0)
        rect(img, cx - 1, yt + 7, cx + 1, yt + 10, LUZ_F)
        P(img, cx, yt + 8, c("#ffffff"))
        P(img, cx, yt + 9, c("#ffffff"))


def banco(img, x, yb):
    """Banco de listones con patas de fundición, de frente. x = borde izquierdo, yb = pie. 31 px de ancho."""
    sombra(img, x - 1, yb - 1, x + 31, yb + 3, 0.45)
    L = capa()
    for k, y in enumerate((yb - 14, yb - 11)):                        # respaldo: dos listones
        rect(L, x + 1, y, x + 29, y + 1, MADERA_N[4])
        rect(L, x + 1, y, x + 29, y, MADERA_N[5])
        for xx in range(x + 1, x + 30):
            if hsh(xx // 5, y, 2) % 3 == 0:
                P(L, xx, y + 1, MADERA_N[3])
    rect(L, x, yb - 7, x + 30, yb - 6, MADERA_N[5])                   # asiento
    rect(L, x, yb - 5, x + 30, yb - 5, MADERA_N[3])
    rect(L, x, yb - 4, x + 30, yb - 4, MADERA_N[1])
    for px in (x + 2, x + 27):                                        # patas y apoyabrazos
        rect(L, px, yb - 15, px + 1, yb, HIERRO[2])
        rect(L, px, yb - 15, px, yb, HIERRO[4])
        rect(L, px - 1, yb, px + 2, yb, HIERRO[2])
    rect(L, x, yb - 9, x + 3, yb - 9, HIERRO[4])
    rect(L, x + 27, yb - 9, x + 30, yb - 9, HIERRO[4])
    sello(img, L)


def mata(L, cx, cy, rx, ry, sem, flores=None, tonos=VERDE_N):
    """Manchón de hojas: luz arriba a la izquierda, sombra abajo a la derecha, y florcitas."""
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            borde = 1.0 - (hsh(x // 2, y // 2, sem) % 4) * 0.07
            if d > borde:
                continue
            v = 0.50 - dx * 0.26 - dy * 0.34 + (hsh(x, y, sem) % 5 - 2) * 0.07
            P(L, x, y, dt(tonos, v, x, y))
    if flores:
        r = random.Random(sem)
        for k in range(int(rx * ry / 7)):
            a, rr = r.random() * 6.283, r.random() ** 0.5 * 0.82
            x, y = int(cx + math.cos(a) * rx * rr), int(cy + math.sin(a) * ry * rr - 1)
            P(L, x, y, flores[k % len(flores)])


# ============================================================================= EL DIQUE
def orilla_dique(img):
    """La otra orilla: torres al fondo, los docks de ladrillo, las grúas y el muelle."""
    luces = []
    # el fondo lejano: sombras bajas, para que el mástil blanco del puente recorte contra lo oscuro
    for (x0, x1, top, sem) in ((40, 62, 80, 1), (64, 92, 86, 2), (96, 118, 76, 3), (122, 150, 84, 4), (154, 176, 78, 5),
                               (180, 200, 72, 6), (316, 338, 74, 7), (340, 364, 68, 8), (300, 316, 80, 9)):
        silueta(img, x0, x1, top, 98, sem)
    # torres
    torre(img, esc([(40, 10, 22), (46, 6, 28), (54, 2, 32)]), 40, 98, PIEDRA_T, 11, p=0.15)
    antena(img, 16, 32, 40)
    torre(img, esc([(26, 214, 224), (32, 210, 230), (40, 206, 234), (58, 202, 238)]), 26, 98, PIEDRA_T, 12, p=0.16)
    torre(img, esc([(46, 244, 272)]), 46, 98, HORMI, 13, p=0.30)
    rect(img, 248, 42, 266, 46, FRIAS[1])                             # corona de vidrio prendida
    rect(img, 248, 42, 266, 42, c("#ffffff"))
    for k in range(5):
        rect(img, 248, 42 + k, 248 + k * 2, 42 + k, NOCHE[2])
    antena(img, 259, 33, 41)
    halo(img, 258, 44, 15, 10, FRIAS[0], 0.30, niveles=4)
    torre(img, esc([(54, 282, 300), (60, 278, 304)]), 54, 98, VIDRIO, 14, p=0.12, frio=0.5)
    for y in range(56, 96, 2):                                        # una tira de luz en el canto
        P(img, 303, y, CALIDAS[y % 5] if hsh(y, 3, 1) % 4 else VIDRIO[3])
    torre(img, esc([(38, 370, 392), (62, 366, 396)]), 38, 98, PIEDRA_T, 15, paso=(2, 3), p=0.3, redonda=True)
    rect(img, 370, 39, 392, 40, LUZ_F)
    halo(img, 381, 40, 18, 9, LUZ, 0.30, niveles=4)
    torre(img, esc([(60, 178, 200)]), 60, 98, HORMI, 16, p=0.24)
    # los docks: galpones largos de ladrillo, con las ventanas en arco prendidas
    for k, x0 in enumerate(range(-14, W, 62)):
        dock(img, x0, x0 + 55, 96, 114, 20 + k)
    # las grúas viejas del puerto
    grua(img, 235, 115, 1)
    grua(img, 297, 115, -1)
    # la recova y el muelle
    for x in range(W):
        P(img, x, 114, c("#2a1c1c"))
        P(img, x, 115, GRANITO[4] if x % 11 else GRANITO[2])
        P(img, x, 116, GRANITO[2] if (x // 4) % 3 else GRANITO[3])
        P(img, x, 117, GRANITO[0])
    for x in range(10, W, 21):                                        # faroles de la otra vereda
        P(img, x, 111, c("#fff4d0"))
        P(img, x, 112, HIERRO[3])
        P(img, x, 113, HIERRO[3])
        mezcla_px(img, x - 1, 111, LUZ, 0.5)
        mezcla_px(img, x + 1, 111, LUZ, 0.5)
        mezcla_px(img, x, 110, LUZ, 0.4)
        luces.append((x, c("#ffdc98"), 20 + hsh(x, 1, 2) % 16, 1))
    # veleritos amarrados (los mástiles con su lucecita)
    for (x, alto) in ((330, 18), (338, 13), (346, 21), (355, 15)):
        linea(img, [(x, 116 - alto), (x, 115)], c("#8c96a8"))
        P(img, x, 116 - alto, c("#ffffff") if alto % 2 else c("#ff6a5a"))
        rect(img, x - 3, 115, x + 3, 116, c("#c0c8d4"))
        rect(img, x - 3, 116, x + 3, 116, c("#5a6478"))
    return luces


def dock(img, x0, x1, top, base, sem):
    n = ruido(W, H, 9, sem)
    for y in range(top, base):
        for x in range(max(0, x0), min(W, x1 + 1)):
            v = 0.34 + 0.14 * n[y][x] + (0.10 if (x - x0) % 11 < 2 else 0)        # pilastras
            if y == top:
                v = 0.62
            P(img, x, y, dt(LADR[:7], v, x, y))
    rect(img, x0, top - 1, x1, top - 1, c("#3a2a2c"))                 # cornisa y techo
    rect(img, x0 + 3, top - 3, x1 - 3, top - 2, c("#1a1418"))
    rect(img, x0 + 3, top - 3, x1 - 3, top - 3, c("#3a3038"))
    for bx in range(x0 + 3, x1 - 3, 11):                              # tres pisos de ventanas de dos hojas
        for k, wy in enumerate((top + 2, top + 6, top + 10)):
            h = hsh(bx, wy, sem)
            if h % 10 < 6:
                col = CALIDAS[h % 5]
                if h % 3 == 0:
                    col = (col[0] * 3 // 4, col[1] * 3 // 4, col[2] * 3 // 4, 255)
            else:
                col = c("#140c14")
            rect(img, bx, wy, bx + 5, wy + 2, col)
            rect(img, bx + 2, wy, bx + 3, wy + 2, LADR[2])            # el entrepaño
            rect(img, bx, wy - 1, bx + 5, wy - 1, LADR[5])            # el dintel en arco
    for x in range(max(0, x0), min(W, x1 + 1)):                       # la planta baja: restaurantes prendidos
        h = hsh(x // 3, 5, sem)
        if (x - x0) % 11 >= 2:
            rect(img, x, base - 4, x, base - 1, CALIDAS[h % 5] if h % 7 else c("#ff8a5a"))
            if h % 4 == 0:
                P(img, x, base - 2, c("#5a2a1c"))                     # gente, mesas
    for bx in range(x0 + 2, x1 - 6, 22):                              # algún toldo
        rect(img, bx, base - 5, bx + 7, base - 5, TOLDO[3] if hsh(bx, 1, sem) % 2 else c("#2e5a4a"))


def grua(img, x, yb, s):
    """Grúa portuaria vieja, de las que quedaron de adorno. s = hacia dónde apunta la pluma."""
    am, os_, lz = c("#8a7a30"), c("#3c3620"), c("#c4b048")
    linea(img, [(x - 5, yb), (x - 2, yb - 11)], os_)
    linea(img, [(x + 5, yb), (x + 2, yb - 11)], os_)
    linea(img, [(x - 4, yb - 4), (x + 4, yb - 4)], os_)
    linea(img, [(x - 4, yb), (x + 3, yb - 4)], os_)
    rect(img, x - 4, yb - 12, x + 4, yb - 11, am)
    rect(img, x - 3, yb - 18, x + 3, yb - 13, am)                     # la cabina
    rect(img, x - 3, yb - 18, x + 3, yb - 18, lz)
    rect(img, x - 3 if s < 0 else x + 1, yb - 16, x - 1 if s < 0 else x + 3, yb - 15, c("#ffd088"))
    linea(img, [(x + s * 2, yb - 17), (x + s * 17, yb - 31)], am)     # la pluma
    linea(img, [(x + s * 2, yb - 14), (x + s * 17, yb - 31)], os_)
    linea(img, [(x - s * 2, yb - 18), (x - s * 3, yb - 25), (x + s * 17, yb - 31)], os_)   # tensores
    linea(img, [(x + s * 17, yb - 30), (x + s * 17, yb - 22)], os_)   # el cable y el gancho
    P(img, x + s * 17, yb - 21, lz)
    rect(img, x - s * 6, yb - 15, x - s * 4, yb - 13, os_)            # el contrapeso
    P(img, x + s * 17, yb - 32, c("#ff4a4a"))
    mezcla_px(img, x + s * 17, yb - 33, c("#ff4a4a"), 0.4)


def puente_de_la_mujer():
    """El Puente de la Mujer en su propia capa: tablero blanco, mástil a 39° y el arpa de cables."""
    L = capa()
    X0, X1, YT = 58, 206, 127                                         # el tablero
    bx, by, tx, ty = 122, 128, 60, 78                                 # pie y punta del mástil
    # los cables: del mástil al tablero, hacia el lado opuesto a la inclinación
    n = 8
    for i in range(n):
        t = 0.27 + 0.71 * i / (n - 1)
        mx, my = bx + (tx - bx) * t, by + (ty - by) * t
        dx_ = 136 + (198 - 136) * i / (n - 1)
        pasos = int(max(abs(dx_ - mx), abs(YT - my)))
        for k in range(pasos + 1):
            x = int(round(mx + (dx_ - mx) * k / pasos))
            y = int(round(my + (YT - my) * k / pasos))
            P(L, x, y, BLANCO_P[2] if (k + i * 3) % 7 == 0 else BLANCO_P[1])   # hilos finos, con algún brillo
    # el tablero, apenas arqueado
    for x in range(X0, X1 + 1):
        arco = int(round(1.4 * (1 - ((x - 132) / 74) ** 2)))
        y = YT - max(0, arco) + 1
        P(L, x, y - 2, BLANCO_P[1] if x % 2 else (0, 0, 0, 0))       # la barandita
        P(L, x, y - 1, BLANCO_P[4])
        P(L, x, y, BLANCO_P[3])
        P(L, x, y + 1, BLANCO_P[2])
        P(L, x, y + 2, BLANCO_P[0])
        if x % 9 == 4:                                                # las lucecitas de abajo del tablero
            P(L, x, y + 2, c("#bfe4ff"))
    # las pilas
    for (px, an, alto) in ((122, 7, 8), (86, 3, 6), (170, 3, 6)):
        for y in range(YT + 3, YT + 3 + alto):
            for x in range(px - an, px + an + 1):
                r = (x - px + an) / (2 * an)
                P(L, x, y, BLANCO_P[3] if r < 0.3 else BLANCO_P[2] if r < 0.65 else BLANCO_P[1])
        rect(L, px - an, YT + 2 + alto, px + an, YT + 2 + alto, BLANCO_P[0])
    for (x0, x1) in ((50, 59), (205, 214)):                           # los estribos de piedra
        rect(L, x0, YT - 2, x1, YT + 6, GRANITO[4])
        rect(L, x0, YT - 2, x1, YT - 2, GRANITO[6])
        rect(L, x0, YT - 1, x0, YT + 6, GRANITO[5])
        for y in range(YT + 1, YT + 6, 3):
            rect(L, x0 + 1, y, x1, y, GRANITO[2])
        rect(L, x0, YT + 6, x1, YT + 6, GRANITO[1])
    # el mástil: grueso en el pie, una aguja en la punta
    largo = math.hypot(tx - bx, ty - by)
    for k in range(int(largo * 2) + 1):
        t = k / (largo * 2)
        cx, cy = bx + (tx - bx) * t, by + (ty - by) * t
        g = 3.3 * (1 - t) ** 0.8 + 0.55
        for j in range(int(-g - 1), int(g + 2)):
            if abs(j) <= g:
                col = BLANCO_P[4] if j <= -g + 1.2 else BLANCO_P[3] if j < g - 1.0 else BLANCO_P[1]
                P(L, int(round(cx)), int(round(cy + j)), col)
    for (dx, dy) in ((0, 0), (-1, 0), (0, -1)):
        P(L, tx + dx, ty + dy, BLANCO_P[4])
    P(L, tx - 1, ty - 2, c("#ff5a4a"))                                # la baliza de la punta
    for y in range(by - 6, by + 1):                                   # el pie macizo
        a = (y - (by - 6))
        rect(L, bx - 2 - a // 2, y, bx + 6 + a // 2, y, BLANCO_P[3])
        P(L, bx + 6 + a // 2, y, BLANCO_P[1])
    return L


def piso_dique(img):
    n = ruido(W, H, 30, 51)
    n2 = ruido(W, H, 6, 52)
    for y in range(D_MUELLE, H):
        for x in range(W):
            g = n2[y][x]
            if y < D_MUELLE + 4:                                      # el cordón de granito del muelle
                v = 0.60 + 0.18 * g + (hsh(x // 26, 1, 5) % 3) * 0.04
                col = dt(GRANITO, v, x, y)
                if y == D_MUELLE:
                    col = GRANITO[6]
                elif y == D_MUELLE + 3:
                    col = GRANITO[1]
                elif x % 26 == 0:
                    col = GRANITO[2]
            elif y < 187:                                             # losas grandes de granito
                bx = (x + 6) // 18
                v = 0.36 + (hsh(bx, 2, 5) % 5) * 0.035 + 0.12 * g + 0.08 * n[y][x]
                col = dt(GRANITO, v, x, y)
                if (x + 6) % 18 == 0 or y == 186:
                    col = GRANITO[1]
                elif hsh(x, y, 9) % 37 == 0:
                    col = sube(GRANITO, col)
            elif y < 246:                                             # ladrillos de vereda: hiladas trabadas
                if (x + 30) % 120 < 5:                                # cada tanto, una guarda de granito
                    v = 0.40 + 0.14 * g + (hsh(x, (y - 187) // 6, 3) % 3) * 0.04
                    col = dt(GRANITO, v, x, y)
                    if (y - 187) % 6 == 5 or (x + 30) % 120 in (0, 4):
                        col = GRANITO[1]
                else:
                    f = (y - 187) // 3
                    xx = x + (f % 2) * 4
                    v = 0.20 + (hsh(xx // 8, f, 7) % 6) * 0.034 + 0.12 * n[y][x] + 0.05 * g
                    col = dt(LADR[:7], v, x, y)
                    if (y - 187) % 3 == 2 or xx % 8 == 0:
                        col = baja(LADR, col, 2)
                    elif (y - 187) % 3 == 0 and hsh(xx // 8, f, 8) % 3 == 0:
                        col = sube(LADR, col)
            elif y < 250:                                             # guarda de granito
                v = 0.46 + 0.14 * g
                col = dt(GRANITO, v, x, y)
                if y == 246:
                    col = GRANITO[5]
                elif y == 249 or x % 14 == 3:
                    col = GRANITO[1]
            else:                                                     # adoquines del puerto
                f = (y - 250) // 5
                xx = x + (f % 2) * 4 + (hsh(f, 1, 3) % 3)
                v = 0.34 + (hsh(xx // 8, f, 4) % 6) * 0.045 + 0.10 * n[y][x]
                col = dt(GRANITO, v, x, y)
                if (y - 250) % 5 == 4 or xx % 8 == 0:
                    col = GRANITO[0]
                elif (y - 250) % 5 == 0:
                    col = sube(GRANITO, col)
            P(img, x, y, col)
    for yr in (257, 265):                                             # el riel viejo de las grúas, entre los adoquines
        for x in range(W):
            P(img, x, yr - 1, OXIDO[0])
            P(img, x, yr, ACERO[2] if hsh(x // 6, yr, 2) % 3 else ACERO[3])
            P(img, x, yr + 1, OXIDO[1] if hsh(x // 4, yr, 5) % 2 else OXIDO[0])


def ventana_dock(img, x0, y0, w, h, prendida, sem):
    """Ventanal de dock: arco de ladrillo, carpintería de hierro en cuadritos, balconcito."""
    for x in range(x0 - 1, x0 + w + 1):                               # el arco rebajado
        a = int(round(2.2 * (1 - ((x - (x0 + w / 2 - 0.5)) / (w / 2 + 1)) ** 2)))
        P(img, x, y0 - 2 - a, LADR[6] if x % 2 else LADR[4])
        P(img, x, y0 - 1 - a, LADR[5] if x % 2 else LADR[3])
        for yy in range(y0 - a, y0):
            P(img, x, yy, HIERRO[1])
    rect(img, x0 - 1, y0, x0 + w, y0 + h, HIERRO[1])
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if prendida:
                t = (y - y0) / h
                v = 0.35 + 0.5 * t + (hsh(x // 3, y // 4, sem) % 3) * 0.06
                col = dt([c("#b0622c"), c("#e08a3a"), c("#ffb850"), c("#ffd88a"), c("#fff0c0")], v, x, y)
                if prendida == 2 and x - x0 < w * 0.36:               # la cortina
                    col = dt([c("#8a4a2a"), c("#b86a3a"), c("#d88a4c")], 0.3 + 0.5 * ((x - x0) % 3 == 0), x, y)
            else:
                v = 0.30 + 0.5 * max(0.0, 1 - abs((x - x0) + (y - y0) * 0.6 - w * 0.9) / 7)   # brillo de luna en el vidrio
                col = dt(VIDRIO_AZ, v, x, y)
            P(img, x, y, col)
    for k in range(1, 3):                                             # los parteluces
        xx = x0 + w * k // 3
        rect(img, xx, y0, xx, y0 + h - 1, HIERRO[1])
    for yy in range(y0 + 7, y0 + h - 1, 8):
        rect(img, x0, yy, x0 + w - 1, yy, HIERRO[1])
    rect(img, x0 - 2, y0 + h, x0 + w + 1, y0 + h + 1, GRANITO[5])    # el antepecho de piedra
    rect(img, x0 - 2, y0 + h + 1, x0 + w + 1, y0 + h + 1, GRANITO[2])
    for x in range(x0 - 1, x0 + w + 1, 2):                            # la baranda del balconcito
        rect(img, x, y0 + h - 7, x, y0 + h - 1, HIERRO[0])
    rect(img, x0 - 2, y0 + h - 8, x0 + w + 1, y0 + h - 8, HIERRO[2])


def maceta(img, cx, yb, sem, alto=16):
    """Arbolito podado en bola, en su maceta de barro."""
    L = capa()
    rect(L, cx - 2, yb - 4, cx + 2, yb, c("#8a4a2c"))
    rect(L, cx - 3, yb - 5, cx + 3, yb - 5, c("#b06a3c"))
    rect(L, cx - 2, yb - 4, cx - 2, yb, c("#b06a3c"))
    rect(L, cx, yb - alto + 6, cx, yb - 6, MADERA_N[3])
    mata(L, cx + 0.5, yb - alto + 3.5, 4.4, 4.4, sem, tonos=VERDE_N[1:])
    sello(img, L)


def parolaccia(img):
    """La fachada de ladrillo del dock, con el cartel, el toldo, los ventanales y la puerta."""
    X0, X1, YT, YB = RESTO_X, W - 1, 38, RESTO_Y
    n = ruido(W, H, 14, 61)
    for y in range(YT, YB + 1):
        for x in range(X0, X1 + 1):
            f = (y - YT) // 3
            xx = x + (f % 2) * 3
            v = 0.26 + 0.16 * n[y][x] + (hsh(xx // 6, f, 6) % 5) * 0.03
            if y > 150:                                               # abajo pega la luz del local
                v += 0.26
            else:
                v += 0.10 * max(0.0, 1 - abs(y - 150) / 60)
            col = dt(LADR, v, x, y)
            if (y - YT) % 3 == 2 or xx % 6 == 0:
                col = baja(LADR, col, 1 if y <= 150 else 2)
            P(img, x, y, col)
    for y in range(YT, YB + 1):                                       # la esquina: sillares de piedra trabados
        an = 5 if ((y - YT) // 7) % 2 else 3
        for x in range(X0, X0 + an):
            col = dt(GRANITO, 0.55 + (0.2 if y > 150 else 0) + (hsh(x, y, 3) % 3) * 0.05, x, y)
            if (y - YT) % 7 == 6:
                col = GRANITO[1]
            P(img, x, y, col)
        P(img, X0, y, GRANITO[6] if y > 150 else GRANITO[5])
    # cornisa con dentículos
    rect(img, X0 - 2, YT - 4, X1, YT - 3, GRANITO[5])
    rect(img, X0 - 2, YT - 4, X1, YT - 4, GRANITO[6])
    rect(img, X0 - 1, YT - 2, X1, YT, GRANITO[3])
    for x in range(X0, X1 + 1, 4):
        rect(img, x, YT - 1, x + 1, YT, GRANITO[5])
    rect(img, X0, YT + 1, X1, YT + 1, LADR[0])
    for yy in (96, 146):                                              # las fajas de piedra entre pisos
        rect(img, X0, yy, X1, yy + 2, GRANITO[4])
        rect(img, X0, yy, X1, yy, GRANITO[6])
        rect(img, X0, yy + 2, X1, yy + 2, GRANITO[1])
        for x in range(X0 + 2, X1, 16):
            P(img, x, yy + 1, GRANITO[2])
    ventana_dock(img, 411, 54, 24, 34, 0, 1)
    ventana_dock(img, 448, 54, 24, 34, 1, 2)
    ventana_dock(img, 411, 106, 24, 34, 2, 3)
    ventana_dock(img, 448, 106, 24, 34, 0, 4)
    for (wx, wy) in ((448, 54), (411, 106)):                          # la luz de las ventanas prendidas baña el ladrillo
        halo(img, wx + 12, wy + 18, 22, 26, LUZ, 0.14, niveles=3, caja=(X0, YT, X1, 148))
    # ---- planta baja
    # el cartel
    cx0, cx1, cy0 = 408, 471, 150
    rect(img, cx0, cy0, cx1, cy0 + 10, TINTA)
    rect(img, cx0 + 1, cy0 + 1, cx1 - 1, cy0 + 9, c("#143424"))
    for x in range(cx0 + 1, cx1):
        t = 1 - min(abs(x - 424), abs(x - 456)) / 16
        P(img, x, cy0 + 1, CREMA[3] if t > 0.3 else CREMA[1])
        P(img, x, cy0 + 9, CREMA[1])
        for y in range(cy0 + 2, cy0 + 9):
            P(img, x, y, dt(tn("#102a1c", "#163a26", "#1e4c30", "#286040"), 0.25 + 0.6 * max(0, t), x, y))
    P(img, cx0 + 1, cy0 + 5, CREMA[2])
    P(img, cx1 - 1, cy0 + 5, CREMA[2])
    txt = "LA PAROLACCIA"
    tx = (cx0 + cx1 + 1) // 2 - ancho_e(txt) // 2
    texto_e(img, tx, cy0 + 3, txt, CREMA[5])
    for lx in (424, 456):                                             # dos braceros que lo alumbran
        linea(img, [(lx, cy0 - 5), (lx, cy0 - 3)], HIERRO[3])
        rect(img, lx - 1, cy0 - 3, lx + 1, cy0 - 2, HIERRO[2])
        P(img, lx, cy0 - 1, LUZ_F)
    # la pared de abajo del toldo: ventanal, puerta, ventana
    interior(img, 404, 177, 437, 199, 1)
    interior(img, 467, 177, 479, 199, 2)
    puerta(img, 443, 175, 462, RESTO_Y)
    for (x0, x1) in ((404, 437), (467, 479)):                         # jardineras con flores bajo los ventanales
        rect(img, x0 - 1, 201, x1 + 1, 206, MADERA_N[3])
        rect(img, x0 - 1, 201, x1 + 1, 201, MADERA_N[5])
        rect(img, x0 - 1, 206, x1 + 1, RESTO_Y, MADERA_N[1])
        for x in range(x0 + 3, x1, 6):
            rect(img, x, 202, x, 205, MADERA_N[2])
        L = capa()
        for x in range(x0 + 2, x1, 5):
            mata(L, x + 0.5, 198.5, 3.6, 2.8, x, [c("#ff8ab0"), c("#fff6dc"), c("#ffd088")], tonos=VERDE_N[2:])
        sello(img, L)
    # el toldo bordó, con la caída festoneada
    for y in range(162, 174):
        for x in range(X0 + 1, X1 + 1):
            v = 0.72 - (y - 162) * 0.045 + (0.14 if (x // 5) % 2 else 0)
            P(img, x, y, dt(TOLDO, v, x, y))
    rect(img, X0 + 1, 162, X1, 162, TOLDO[4])
    rect(img, X0 + 1, 161, X1, 161, TINTA)
    for x in range(X0 + 1, X1 + 1):
        m = (x - X0) % 6
        P(img, x, 174, CREMA[3])
        P(img, x, 175, TOLDO[3] if m not in (0, 5) else TINTA)
        if m in (2, 3):
            P(img, x, 176, TOLDO[2])
        elif m in (1, 4):
            P(img, x, 176, TINTA)
        if m in (2, 3):
            P(img, x, 177, TINTA)
    rect(img, X0, 161, X0, 176, TINTA)
    # apliques de pared y macetas a los costados de la puerta
    for ax in (440, 465):
        rect(img, ax - 1, 180, ax + 1, 184, LUZ)
        rect(img, ax, 181, ax, 183, LUZ_F)
        rect(img, ax - 1, 179, ax + 1, 179, HIERRO[2])
        P(img, ax, 185, HIERRO[2])
        halo(img, ax + 0.5, 182.5, 9, 9, LUZ, 0.35, niveles=3)
    maceta(img, 440, RESTO_Y, 5)
    maceta(img, 465, RESTO_Y, 6)


def interior(img, x0, y0, x1, y1, sem):
    """Ventanal del salón: luz cálida, mesas con mantel, botellas, gente comiendo."""
    rect(img, x0 - 1, y0 - 1, x1 + 1, y1 + 1, MADERA_N[1])
    cal = [c("#a8582a"), c("#d88038"), c("#f4a84a"), c("#ffcc7a"), c("#ffe8b0")]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            v = 0.50 + 0.36 * (1 - (y - y0) / (y1 - y0)) + (hsh(x // 4, y // 3, sem) % 3) * 0.05
            P(img, x, y, dt(cal, v, x, y))
    for x in range(x0 + 2, x1, 9):                                    # lámparas colgantes
        P(img, x + 2, y0, MADERA_N[1])
        rect(img, x + 1, y0 + 1, x + 3, y0 + 2, c("#fffae8"))
    rect(img, x0, y0 + 8, x1, y0 + 8, c("#b86a34"))                   # un estante con botellas al fondo
    for x in range(x0 + 1, x1, 3):
        if hsh(x, sem, 3) % 3:
            rect(img, x, y0 + 5, x, y0 + 7, (c("#3c6240"), c("#6a2a2a"), c("#8a5a2a"))[hsh(x, 1, sem) % 3])
    for k, x in enumerate(range(x0 + 3, x1 - 6, 14)):                 # mesas con mantel y dos comensales
        rect(img, x, y1 - 5, x + 9, y1, c("#fff6dc"))
        rect(img, x, y1 - 5, x + 9, y1 - 5, c("#ffffff"))
        rect(img, x + 9, y1 - 4, x + 9, y1, c("#dcc898"))
        P(img, x + 4, y1 - 7, c("#fffae8"))                           # la velita
        P(img, x + 4, y1 - 6, c("#c8442a"))
        for (px, pelo) in ((x - 2, c("#3a2a2a")), (x + 11, c("#5a3420"))):
            if x0 <= px and px + 2 <= x1:
                rect(img, px, y1 - 11, px + 2, y1 - 9, pelo)
                rect(img, px, y1 - 9, px + 2, y1 - 8, c("#c88a64"))
                rect(img, px - 1, y1 - 7, px + 3, y1, (c("#3a2a3a"), c("#6a2a34"), c("#2a3a5a"))[(k + px) % 3])
    xm = (x0 + x1) // 2                                               # la carpintería
    if x1 - x0 > 20:
        rect(img, xm, y0, xm, y1, MADERA_N[1])
    rect(img, x0, y0 + 4, x1, y0 + 4, MADERA_N[1])
    rect(img, x0 - 1, y1 + 1, x1 + 1, y1 + 1, MADERA_N[4])


def puerta(img, x0, y0, x1, y1):
    rect(img, x0 - 2, y0 - 2, x1 + 2, y1, MADERA_N[1])
    rect(img, x0 - 1, y0 - 1, x1 + 1, y1, MADERA_N[3])
    rect(img, x0 - 1, y0 - 1, x1 + 1, y0 - 1, MADERA_N[5])
    xm = (x0 + x1) // 2
    cal = [c("#c87434"), c("#f0a046"), c("#ffc874"), c("#ffe8b0")]
    for y in range(y0, y1 - 1):
        for x in range(x0, x1 + 1):
            v = 0.85 - 0.5 * (y - y0) / (y1 - y0) + (hsh(x // 3, y // 5, 4) % 3) * 0.05
            P(img, x, y, dt(cal, v, x, y))
    rect(img, x0, y0 + 5, x1, y0 + 5, MADERA_N[2])                    # el montante
    rect(img, xm, y0 + 6, xm + 1, y1, MADERA_N[2])                    # las dos hojas
    rect(img, x0, y1 - 8, x1, y1 - 1, MADERA_N[3])                    # el zócalo de madera
    rect(img, x0, y1 - 8, x1, y1 - 8, MADERA_N[5])
    rect(img, x0 + 2, y1 - 6, xm - 2, y1 - 3, MADERA_N[2])
    rect(img, xm + 3, y1 - 6, x1 - 2, y1 - 3, MADERA_N[2])
    rect(img, xm - 1, y0 + 16, xm - 1, y0 + 20, c("#f4d468"))         # los tiradores de bronce
    rect(img, xm + 2, y0 + 16, xm + 2, y0 + 20, c("#f4d468"))
    for (px, pelo) in ((x0 + 2, c("#2a1c1c")),):                      # el mozo, adentro
        rect(img, px, y0 + 9, px + 2, y0 + 11, pelo)
        rect(img, px, y0 + 11, px + 2, y0 + 12, c("#c88a64"))
        rect(img, px - 1, y0 + 13, px + 3, y1 - 9, c("#fff6dc"))
        rect(img, px + 1, y0 + 13, px + 1, y0 + 16, c("#2a1c1c"))
    rect(img, x0 - 3, y1, x1 + 3, y1, GRANITO[6])                     # el umbral


def sombrilla(img, cx, yt, r, yb, sem=0):
    """Sombrilla crema de terraza, con su palo. yt = la punta, yb = el pie."""
    L = capa()
    rect(L, cx, yt + 4, cx, yb, MADERA_N[3])
    alto = 9
    for j in range(alto + 1):
        a = int(round(r * (j / alto) ** 0.85)) if j else 1
        for x in range(cx - a, cx + a + 1):
            rr = (x - cx) / max(1, a)
            gajo = int((rr + 1) * 2.999)                               # seis gajos: cada uno con su luz
            v = (0.78, 0.92, 0.70, 0.56, 0.44, 0.34)[min(5, gajo)] - j * 0.012
            P(L, x, yt + j, dt(CREMA, v, x, yt + j))
        if j > 1:
            for k in (-2, -1, 0, 1, 2):                               # las varillas
                P(L, int(round(cx + k * a / 3)), yt + j, CREMA[2] if k < 1 else CREMA[1])
    for x in range(cx - r, cx + r + 1):                               # la caída con ondas
        P(L, x, yt + alto + 1, CREMA[3] if (x - cx) < r * 0.2 else CREMA[1])
        if (x - cx + r) % 5 not in (0, 4):
            P(L, x, yt + alto + 2, CREMA[2] if (x - cx) < r * 0.2 else CREMA[0])
    P(L, cx, yt - 1, MADERA_N[4])
    sello(img, L)


def mesita(img, cx, yb, sem=0):
    """Mesa redonda con mantel blanco, velita y dos copas; dos sillas de hierro."""
    sombra(img, cx - 15, yb - 2, cx + 15, yb + 2, 0.4)
    for s in (-1, 1):                                                 # sillas
        L = capa()
        x = cx + s * 13
        rect(L, x - 2, yb - 9, x + 2, yb - 8, HIERRO[3])
        rect(L, x - 2, yb - 7, x - 2, yb, HIERRO[2])
        rect(L, x + 2, yb - 7, x + 2, yb, HIERRO[2])
        xr = x + s * 2
        rect(L, xr, yb - 20, xr, yb - 9, HIERRO[3])                   # respaldo
        rect(L, xr - (1 if s > 0 else 0), yb - 20, xr + (1 if s < 0 else 0), yb - 19, HIERRO[4])
        P(L, xr - s, yb - 16, HIERRO[3])
        P(L, xr - s, yb - 13, HIERRO[3])
        rect(L, x - 2, yb - 10, x + 2, yb - 10, c("#b8a47a"))         # almohadón
        sello(img, L)
    L = capa()
    rect(L, cx - 8, yb - 14, cx + 8, yb - 13, c("#fffae8"))
    rect(L, cx - 9, yb - 12, cx + 9, yb - 5, c("#f4e6bc"))
    for x in range(cx - 9, cx + 10):
        if (x - cx) % 4 == 0:
            rect(L, x, yb - 11, x, yb - 5, c("#dcc898"))
        if (x - cx) % 4 != 2:
            P(L, x, yb - 4, c("#dcc898"))
    rect(L, cx + 6, yb - 12, cx + 9, yb - 5, c("#c8b486"))
    rect(L, cx, yb - 4, cx, yb, HIERRO[2])
    rect(L, cx - 2, yb, cx + 2, yb, HIERRO[2])
    sello(img, L)
    rect(img, cx, yb - 17, cx, yb - 15, c("#c8442a"))                 # la velita en su vasito
    P(img, cx, yb - 18, c("#fffae8"))
    for s in (-5, 5):                                                 # las copas
        P(img, cx + s, yb - 17, c("#e4f4ff"))
        P(img, cx + s, yb - 16, c("#6a1a2a"))
        P(img, cx + s, yb - 15, c("#b8dcff"))
    halo(img, cx + 0.5, yb - 17.5, 10, 8, LUZ, 0.32, niveles=3)
    P(img, cx, yb - 18, c("#ffffff"))


def guirnalda(img, x0, y0, x1, y1, caida, sem=0):
    """Guirnalda de lamparitas, colgando en catenaria."""
    pts = []
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        y = y0 + (y1 - y0) * t + caida * 4 * t * (1 - t)
        pts.append((x, int(round(y))))
    for (x, y) in pts:
        P(img, x, y, HIERRO[3])
    for k, (x, y) in enumerate(pts):
        if k % 6 == 3:
            halo(img, x + 0.5, y + 1.5, 6, 6, LUZ, 0.50, niveles=3)
    for k, (x, y) in enumerate(pts):
        if k % 6 == 3:
            P(img, x, y + 1, LUZ_F if (k // 6) % 3 else c("#ffb850"))
            P(img, x, y + 2, LUZ)


def cantero(x0, x1, y_top, sem, flores):
    """Cantero de piedra del primer plano, con matas y flores. Devuelve la capa entera."""
    L = capa()
    yb = H - 1
    for y in range(y_top + 12, yb + 1):
        for x in range(x0, x1 + 1):
            v = 0.50 + (hsh(x // 13, 1, sem) % 4) * 0.04 + (hsh(x, y, sem) % 5) * 0.02
            col = dt(GRANITO, v, x, y)
            if y == y_top + 12:
                col = GRANITO[6]
            elif y == y_top + 13:
                col = GRANITO[5]
            elif (x - x0) % 13 == 0 or y == y_top + 15:
                col = GRANITO[2]
            P(L, x, y, col)
    rect(L, x0, y_top + 12, x0, yb, GRANITO[6])
    rect(L, x1, y_top + 13, x1, yb, GRANITO[2])
    L = contornear(L, TINTA)
    M = capa()
    r = random.Random(sem)
    x = x0 + 5
    while x < x1 - 4:
        rx = 6 + r.random() * 5
        ry = 5 + r.random() * 5
        mata(M, x, y_top + 13 - ry * 0.55, rx, ry, sem + int(x), flores if r.random() < 0.75 else None)
        x += rx * 1.15
    for k in range((x1 - x0) // 6):                                   # hojitas largas que asoman
        xx = x0 + 3 + r.randrange(x1 - x0 - 6)
        h = 3 + r.randrange(5)
        linea(M, [(xx, y_top + 12), (xx + r.choice((-2, -1, 1, 2)), y_top + 12 - h)], VERDE_N[3 + r.randrange(3)])
    L.alpha_composite(contornear(M, TINTA))
    return L


def dique():
    img = Image.new("RGBA", (W, H), NOCHE[0])
    cielo(img, D_ORILLA, 104, 3, brillo=1.05)
    estrellas(img, 92, 150, 8, evitar=lambda x, y: math.hypot(x - 340, y - 35) < 16)
    luna(img, 340.5, 35.5)
    luces = orilla_dique(img)
    agua(img, D_ORILLA, D_MUELLE - 1, D_ORILLA, 5, k=1.25)
    for (x, col, largo, an) in luces:
        estela(img, x, D_ORILLA + 1, largo, col, x, an)
    for k in range(70):                                               # el camino de la luna sobre el agua
        y = D_ORILLA + 3 + hsh(k, 1, 4) % (D_MUELLE - D_ORILLA - 6)
        an = 2 + (y - D_ORILLA) // 7
        x = 340 + hsh(k, 2, 4) % (an * 2 + 1) - an
        for i in range(1 + hsh(k, 3, 4) % (2 + (y - D_ORILLA) // 14)):
            mezcla_px(img, x + i, y, c("#c8d8f8"), 0.60 if hsh(k, 5, 4) % 3 else 0.9)
    PL = puente_de_la_mujer()
    reflejar_capa(img, PL, 131, D_MUELLE - 1, 0.50, 7)
    for x in range(64, 204, 9):                                       # las lucecitas del tablero, en el agua
        estela(img, x + 3, 132, 10 + hsh(x, 1, 1) % 8, c("#bfe4ff"), x, 1, 0.5)
    img.alpha_composite(contornear(PL, c("#0c1222")))
    halo(img, 59.5, 76.5, 5, 5, c("#ff5a4a"), 0.4, niveles=2)

    piso_dique(img)
    for fx in D_FAROLES:                                              # los charcos de luz cálida
        halo(img, fx, 204, 62, 30, LUZ, 0.95, pot=1.5, niveles=7, modo="luz", caja=(0, D_MUELLE, W - 1, H - 1))
    halo(img, 440, 220, 70, 24, LUZ, 0.95, pot=1.3, niveles=6, modo="luz", caja=(0, 184, W - 1, H - 1))
    halo(img, 372, 204, 34, 12, LUZ, 0.5, pot=1.2, niveles=4, modo="luz", caja=(0, 184, W - 1, H - 1))
    baranda(img, 0, RESTO_X - 1, 157, 175, list(range(14, RESTO_X, 46)), (163, 167), tubo_bajo=True)
    for (x, y, k) in ((128, 163, 0), (133, 167, 2), (139, 163, 1), (262, 167, 0), (268, 163, 4)):
        candado(img, x, y, CANDADOS[k])
    L = capa()                                                        # cantero del fondo, contra la baranda
    mata(L, 150, 176, 8, 6, 3, [c("#fff6dc"), c("#ffd088")])
    mata(L, 163, 175, 9, 7, 4, [c("#fff6dc")])
    mata(L, 176, 177, 7, 5, 5, [c("#ff8ab0"), c("#fff6dc")])
    rect(L, 140, 179, 185, 183, GRANITO[4])
    rect(L, 140, 179, 185, 179, GRANITO[6])
    rect(L, 140, 183, 185, 183, GRANITO[2])
    sello(img, L)
    banco(img, 66, 183)
    banco(img, 254, 183)
    for fx in D_FAROLES:
        sombra(img, fx - 5, 182, fx + 5, 185, 0.4)
        farol(img, fx, 183, 84)
    # La Parolaccia y su terraza
    sombra(img, RESTO_X - 6, RESTO_Y - 1, W - 1, RESTO_Y + 4, 0.35)
    parolaccia(img)
    guirnalda(img, 318, 106, RESTO_X, 138, 10)
    L = capa()                                                        # la jardinera que cierra la terraza
    rect(L, 346, 191, 351, 201, MADERA_N[3])
    rect(L, 346, 191, 351, 191, MADERA_N[5])
    rect(L, 351, 192, 351, 201, MADERA_N[1])
    mata(L, 349, 187, 4.5, 5.5, 9, [c("#fff6dc")], tonos=VERDE_N[1:])
    sello(img, L)
    mesita(img, 374, 201)
    sombrilla(img, 374, 150, 21, 197)
    # capas: los canteros de adelante
    capas = {}
    flores = [c("#fff6dc"), c("#ffffff"), c("#ff8ab0"), c("#ffd088")]
    for nombre, (x0, x1, sem) in (("dique_cantero_izq", (86, 176, 31)), ("dique_cantero_der", (262, 338, 47))):
        C = cantero(x0, x1, 244, sem, flores)
        for fx in D_FAROLES:                                          # les llega algo de la luz de los faroles
            halo(C, fx, 236, 90, 44, LUZ, 0.55, pot=1.4, niveles=5, modo="luz")
        capas[nombre] = recortar(C, H)
    return img, capas


# ============================================================================= LA COSTANERA
def neon_rosa(img, x, y):
    """Cartel de neón rosa: un corazón y un garabato (sin marca)."""
    rect(img, x - 3, y - 3, x + 27, y + 9, c("#14081a"))
    rect(img, x - 3, y - 3, x + 27, y - 3, c("#2a1430"))
    cor = [".##.##.", "#..#..#", "#.....#", ".#...#.", "..#.#..", "...#..."]
    gar = [".##...##...#", "#..#.#..#.#.", "....#....#.."]                    # una ondita, no letras
    halo(img, x + 12, y + 3, 26, 15, NEON_R[2], 0.42, pot=1.3, niveles=5)
    for j, fila in enumerate(cor):
        for i, ch in enumerate(fila):
            if ch == "#":
                P(img, x + i, y + j, NEON_R[3] if (i + j) % 3 else NEON_R[4])
    for j, fila in enumerate(gar):
        for i, ch in enumerate(fila):
            if ch == "#":
                P(img, x + 10 + i, y + 2 + j, NEON_R[3] if (i + j) % 4 else NEON_R[4])


def orilla_costanera(img):
    """La otra orilla, como en las fotos: torres claras, la torre de vidrio, las mellizas, la redonda."""
    luces = []
    B = 100                                                           # el pie de las torres
    # --- las de atrás
    torre(img, esc([(62, 0, 14)]), 62, B, HORMI, 1, p=0.22)
    torre(img, esc([(56, 304, 322)]), 56, B, VIDRIO_AZ[:4], 2, p=0.16, frio=0.7)
    rect(img, 304, 56, 322, 57, FRIAS[1])
    torre(img, esc([(63, 324, 346)]), 63, B, VIDRIO_AZ[:4], 3, p=0.18, frio=0.6)
    rect(img, 324, 63, 346, 65, FRIAS[0])
    rect(img, 324, 63, 346, 63, FRIAS[1])
    halo(img, 326, 61, 24, 8, FRIAS[2], 0.25, niveles=3)
    torre(img, esc([(40, 402, 414), (46, 396, 420)]), 40, B, HORMI, 4, p=0.2)
    for y in (41, 43, 45):                                            # la del remate a rayas naranjas
        rect(img, 402, y, 414, y, c("#ff9a40"))
    halo(img, 408, 43, 12, 7, c("#ff9a40"), 0.28, niveles=3)
    torre(img, esc([(64, 462, 479)]), 64, B, HORMI, 5, p=0.25)
    torre(img, esc([(52, 420, 442), (58, 418, 462)]), 52, B, HORMI, 6, p=0.30)
    P(img, 458, 57, c("#ffffff"))
    # --- torre A: clara, con el remate escalonado
    torre(img, esc([(20, 50, 60), (24, 47, 63), (29, 44, 66), (37, 40, 70), (62, 37, 73)]), 20, B, PIEDRA_T, 7, p=0.15)
    for (y, xl, xr) in ((24, 47, 63), (29, 44, 66), (37, 40, 70), (62, 37, 73)):
        rect(img, xl, y, xr, y, PIEDRA_T[5])
    rect(img, 53, 16, 57, 19, PIEDRA_T[3])
    rect(img, 53, 16, 53, 19, PIEDRA_T[5])
    # --- torre B: clara, de remate redondeado
    torre(img, esc([(24, 127, 137), (27, 124, 140), (32, 121, 143), (54, 118, 146)]), 24, B, PIEDRA_T, 8, p=0.20)
    for (y, xl, xr) in ((27, 124, 140), (32, 121, 143), (54, 118, 146)):
        rect(img, xl, y, xr, y, PIEDRA_T[5])
    rect(img, 129, 21, 135, 23, PIEDRA_T[4])
    rect(img, 130, 20, 134, 20, PIEDRA_T[3])
    # --- la de vidrio oscuro que se angosta arriba
    tap = lambda y: int(178 - (y - 40) * 0.62)                        # noqa: E731
    torre(img, lambda y: (tap(y), 195), 40, B, VIDRIO, 9, paso=(3, 4), p=0.10, frio=0.3, lado=0.8)
    for y in range(40, B):                                            # el filo inclinado y el canto derecho
        P(img, tap(y), y, VIDRIO[4])
    rect(img, 178, 39, 195, 39, VIDRIO[4])
    rect(img, 196, 44, 197, B, VIDRIO[3])
    for y in range(50, 92, 2):                                        # la tira vertical de luces cálidas
        if hsh(y, 5, 2) % 5:
            P(img, 192, y, CALIDAS[y % 5])
            if hsh(y, 6, 2) % 2:
                P(img, 191, y, CALIDAS[(y + 2) % 5])
    for (x, y, col) in ((180, 45, "#c070ff"), (184, 46, "#ff70c0"), (188, 45, "#c070ff"), (178, 50, "#8a5cff")):
        P(img, x, y, c(col))
    for y in range(56, 84, 4):                                        # pisos prendidos, en tiras
        xl = tap(y) + 3
        for x in range(xl, 188, 2):
            if hsh(x // 4, y, 7) % 4 == 0:
                P(img, x, y, CALIDAS[hsh(x, y, 1) % 5])
    # el basamento claro con su cartel dorado (ilegible a propósito)
    for y in range(84, B):
        for x in range(124, 180):
            P(img, x, y, dt(PIEDRA_T[1:], 0.62 + (hsh(x // 5, y // 3, 4) % 3) * 0.05 - (0.2 if x > 170 else 0), x, y))
    rect(img, 124, 84, 179, 84, PIEDRA_T[5])
    for x in range(128, 176, 6):
        for y in (87, 90):
            rect(img, x, y, x + 2, y + 1, CALIDAS[hsh(x, y, 2) % 5] if hsh(x, y, 3) % 3 == 0 else PIEDRA_T[0])
    for x in range(141, 163):
        if hsh(x, 1, 9) % 4:
            P(img, x, 95, c("#ffe08a"))
            if hsh(x, 2, 9) % 2:
                P(img, x, 96, c("#f4c050"))
    # --- las mellizas, con la corona de vidrio prendida
    for (xl, xr, top, sem) in ((208, 244, 44, 10), (260, 298, 36, 11)):
        torre(img, esc([(top, xl + 8, xr - 8), (top + 5, xl + 3, xr - 3), (top + 12, xl, xr)]), top, B, HORMI, sem,
              p=0.34, lado=0.62)
        cx = (xl + xr) // 2
        for j in range(7):                                            # la cuña de vidrio blanca
            rect(img, cx - 9 + j, top - 7 + j, cx + 6, top - 7 + j, FRIAS[1] if j < 4 else FRIAS[0])
        rect(img, cx - 2, top - 7, cx + 6, top - 7, c("#ffffff"))
        rect(img, cx + 7, top - 6, cx + 8, top - 1, FRIAS[2])
        antena(img, cx + 3, top - 15, top - 8)
        halo(img, cx, top - 3, 17, 11, FRIAS[0], 0.30, niveles=4)
    # --- la redonda, altísima, con la corona iluminada
    torre(img, esc([(10, 359, 387), (44, 355, 391)]), 10, B, PIEDRA_T, 12, paso=(2, 3), p=0.34, redonda=True)
    for y in range(13, B, 3):                                         # las fajas de balcones
        xl, xr = (359, 387) if y < 44 else (355, 391)
        for x in range(xl, xr + 1):
            if hsh(x, y, 3) % 5:
                mezcla_px(img, x, y, TINTA, 0.30)
    torre(img, esc([(58, 344, 358)]), 58, B, PIEDRA_T[:5], 13, p=0.2)                # el ala baja
    rect(img, 359, 6, 387, 9, PIEDRA_T[1])
    rect(img, 361, 4, 385, 5, PIEDRA_T[1])
    rect(img, 359, 7, 387, 8, LUZ_F)                                  # el anillo de luz
    rect(img, 361, 5, 385, 5, LUZ)
    rect(img, 363, 11, 364, 14, LUZ_F)                                # el emblema (una lucecita)
    halo(img, 373, 7, 26, 12, LUZ, 0.34, niveles=5)
    rect(img, 359, 7, 387, 8, LUZ_F)
    # --- adelante, a la izquierda: el edificio bajo y largo, de losas blancas
    for y in range(80, 104):
        for x in range(0, 200):
            if y < 86 and not (x < 96 or 100 < x < 132):
                continue
            fila = (y - 80) % 6
            if fila == 0:
                col = c("#a4a8b6") if hsh(x // 9, y, 1) % 5 else c("#c4c8d2")
            elif fila == 1:
                col = c("#5c6274")
            else:
                h = hsh(x // 4, y // 6, 14)
                oficina = y >= 92 and y < 98 and 52 < x < 150
                if oficina:
                    col = FRIAS[h % 3] if h % 6 else c("#16203a")
                elif h % 9 < 3:
                    col = CALIDAS[h % 5]
                    if fila > 3:
                        col = (col[0] * 3 // 5, col[1] * 3 // 5, col[2] * 3 // 5, 255)
                else:
                    col = c("#0e1422") if (x // 4) % 2 else c("#141c2e")
                if x % 4 == 0:
                    col = c("#262c3c")
            P(img, x, y, col)
    rect(img, 198, 86, 199, 103, c("#2a3040"))
    neon_rosa(img, 142, 76)
    luces.append((148, NEON_R[2], 46, 3))
    luces.append((158, NEON_R[3], 34, 2))
    # --- adelante, a la derecha: el edificio oscuro escalonado, con sus terrazas
    for y in range(80, 104):
        for x in range(212, W):
            top = 91 if x < 236 else 87 if x < 320 else 90 if x < 410 else 84
            if y < top:
                continue
            fila = (y - top) % 4
            if fila == 0:
                col = c("#2c3446") if hsh(x // 7, y, 2) % 4 else c("#3c4458")
            else:
                h = hsh(x // 3, (y - top) // 4, 15 + (y - top) // 4)
                if h % 11 < 3 and fila < 3:
                    col = CALIDAS[h % 5]
                    if h % 2:
                        col = (col[0] * 2 // 3, col[1] * 2 // 3, col[2] * 2 // 3, 255)
                else:
                    col = VIDRIO[1] if (x // 3) % 2 else VIDRIO[2]
            P(img, x, y, col)
    rect(img, 368, 91, 376, 92, c("#8a5cff"))                         # una luz violeta en una terraza
    halo(img, 372, 92, 10, 5, c("#8a5cff"), 0.4, niveles=3)
    # --- la recova: locales prendidos, arbolitos, faroles; y el muelle
    for x in range(W):
        h = hsh(x // 2, 3, 16)
        rect(img, x, 104, x, 107, c("#0c0e18"))
        if h % 5 < 3:
            col = CALIDAS[h % 5] if h % 13 else (c("#ff5a6a"), c("#6ad0ff"), c("#ff8ada"))[h % 3]
            P(img, x, 105, col)
            P(img, x, 106, (col[0] * 2 // 3, col[1] * 2 // 3, col[2] * 2 // 3, 255))
        if hsh(x // 9, 4, 16) % 4 == 0:                               # copas de árboles y palmeras, a contraluz
            rect(img, x, 102, x, 104, VERDE_N[1] if x % 2 else VERDE_N[2])
        P(img, x, 108, GRANITO[4] if x % 13 else GRANITO[2])
        P(img, x, 109, GRANITO[2])
        P(img, x, 110, GRANITO[1] if (x // 5) % 2 else GRANITO[2])
        P(img, x, 111, GRANITO[0])
    for x in range(7, W, 23):
        rect(img, x, 101, x, 107, HIERRO[3])
        P(img, x, 100, c("#ffffff"))
        for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            mezcla_px(img, x + dx, 100 + dy, LUZ_F, 0.5)
        luces.append((x, c("#fff0c0") if x % 2 else c("#ffd890"), 28 + hsh(x, 5, 1) % 28, 2 if x % 3 == 0 else 1))
    for (x, col) in ((92, "#bfe4ff"), (188, "#ffb850"), (286, "#bfe4ff"), (372, "#8a5cff"), (236, "#fff4d0"),
                     (444, "#ffb850"), (40, "#ffcf7a")):
        luces.append((x, c(col), 16 + hsh(x, 2, 2) % 14, 1))
    return luces


def piso_costanera(img):
    n = ruido(W, H, 34, 71)
    n2 = ruido(W, H, 7, 72)
    n3 = ruido(W, H, 16, 73)
    for y in range(C_MUELLE, H):
        for x in range(W):
            g = n2[y][x]
            if y < 183:                                               # la cornisa de piedra, del otro lado de la baranda
                v = 0.52 + 0.20 * g + 0.14 * n3[y][x] + (hsh((x + 9) // 44, 1, 2) % 3) * 0.04
                col = dt(PIEDRA_L, v, x, y)
                if y == C_MUELLE:
                    col = PIEDRA_L[5] if hsh(x // 3, 1, 1) % 4 else PIEDRA_L[4]
                elif (x + 9) % 44 == 0:
                    col = PIEDRA_L[1]
                elif hsh(x, y, 4) % 41 == 0:
                    col = PIEDRA_L[1]
            elif y < 186:                                             # el canto y su sombra
                col = (PIEDRA_L[3], PIEDRA_L[1], PIEDRA_L[0])[y - 183]
            elif y < 190:                                             # la canaleta de hierro oxidado (el riel viejo)
                k = y - 186
                col = (OXIDO[0], OXIDO[2], OXIDO[1], TINTA)[k]
                if k == 1 and hsh(x // 5, 2, 3) % 3 == 0:
                    col = OXIDO[3]
                if k == 2 and hsh(x // 7, 3, 3) % 4 == 0:
                    col = ACERO[1]
            elif y < C_VEREDA:                                        # la hilera de adoquines de granito del borde
                xx = x + 3
                b = xx // 10
                v = 0.50 + (hsh(b, 4, 6) % 6) * 0.05 + 0.12 * g
                col = dt(GRANITO, v, x, y)
                if xx % 10 == 0 or y == C_VEREDA - 1:
                    col = GRANITO[0]
                elif y == 190:
                    col = sube(GRANITO, col)
                elif hsh(x, y, 8) % 13 == 0:
                    col = baja(GRANITO, col)
            else:
                col = asfalto(x, y, n, g, n3)
            P(img, x, y, col)
    # la hilera de adoquines grandes en diagonal
    for x in range(352, W):
        yc = C_VEREDA + (x - 352) * 0.31
        u = x - 352
        for j in range(0, 9):
            y = int(yc) + j
            b = u // 12
            v = 0.36 + (hsh(b, 7, 9) % 6) * 0.06 + 0.14 * n2[min(H - 1, y)][x]
            col = dt(GRANITO, v, x, y)
            if u % 12 == 0 or j == 8:
                col = GRANITO[0]
            elif j == 0:
                col = GRANITO[1]
            elif j == 1:
                col = sube(GRANITO, col)
            elif hsh(x, y, 5) % 11 == 0:
                col = baja(GRANITO, col)
            P(img, x, y, col)
    # grietas del asfalto
    r = random.Random(5)
    for (x, y, largo) in ((60, 214, 38), (182, 250, 46), (236, 226, 22), (418, 252, 34)):
        for k in range(largo):
            P(img, x, y, ASFALTO[0])
            x += 1
            y += r.choice((-1, 0, 0, 0, 1))
    # un yuyito entre los adoquines, como en la foto
    for (x, y) in ((360, 196), (362, 197), (361, 195), (364, 196), (214, 196), (215, 195)):
        P(img, x, y, VERDE_N[4])
    P(img, 362, 195, VERDE_N[5])


def asfalto(x, y, n, g, n3):
    """Asfalto gastado con piedritas."""
    v = 0.40 + 0.22 * n[y][x] + 0.12 * g + 0.10 * n3[y][x]
    if x > 352 and y < C_VEREDA + (x - 352) * 0.31:                   # del otro lado de la diagonal: más claro y liso
        v += 0.12
    col = dt(ASFALTO, v, x, y)
    h = hsh(x, y, 11)
    if h % 43 == 0:
        col = c("#5a5650") if h % 3 else c("#74706a")                 # piedritas claras
    elif h % 17 == 1:
        col = sube(ASFALTO, col, 1)
    elif h % 19 == 2:
        col = baja(ASFALTO, col, 2)
    elif h % 131 == 3:
        col = c("#8c8678")
    return col


def costanera():
    img = Image.new("RGBA", (W, H), NOCHE[0])
    cielo(img, C_ORILLA, 108, 9, brillo=0.62)
    estrellas(img, 70, 70, 4)
    luces = orilla_costanera(img)
    agua(img, C_ORILLA, C_MUELLE - 1, C_ORILLA, 3, k=1.45)
    for (x, col, largo, an) in luces:
        estela(img, x, C_ORILLA + 1, largo, col, x, an)
    piso_costanera(img)
    # la luz del farol: un charco cálido que llega hasta donde se paran
    halo(img, C_FAROL - 14, 222, 190, 54, LUZ, 0.85, pot=1.3, niveles=7, modo="luz", caja=(0, C_MUELLE, W - 1, H - 1))
    halo(img, C_FAROL, 204, 56, 20, LUZ, 0.45, pot=1.2, niveles=4, modo="luz", caja=(0, C_MUELLE, W - 1, H - 1))
    yt, yb = C_BARANDA
    cables = (171, 175, 179, 183)
    baranda(img, 0, W - 1, yt, yb, list(range(26, W, 62)), cables)
    # los candados
    r = random.Random(12)
    for (xa, xb, cant) in ((222, 262, 9), (318, 346, 5), (52, 80, 4), (424, 452, 4), (128, 140, 2)):
        usados = []
        for k in range(cant):
            for _ in range(20):
                x = r.randrange(xa, xb)
                cy = r.choice(cables[1:] if k % 3 else cables[:3])
                if all(abs(x - ux) > 3 or uy != cy for (ux, uy) in usados) and all((x - 26) % 62 > 3 for _ in (0,)):
                    break
            usados.append((x, cy))
            candado(img, x, cy, CANDADOS[r.randrange(len(CANDADOS))], grande=(k % 3 == 0))
    candado_corazon(img, 290, 175)                                    # el del corazón, justo donde se paran
    # el farol
    sombra(img, C_FAROL - 6, yb + 4, C_FAROL + 6, yb + 8, 0.45)
    farol(img, C_FAROL, yb + 6, 92)
    return img, {}


# ============================================================================= LA LANCHA
def lancha():
    """Lanchita de paseo de costado, mirando a la derecha. Dos cuadros: titilan las ventanitas y la baliza."""
    hoja = capa(96, 16)
    casco = tn("#6a7890", "#a8b4c8", "#dce4ee", "#ffffff")
    for f in range(2):
        L = capa(48, 16)
        # el casco: popa recta, proa que sube
        for y in range(9, 14):
            x0 = 2 + (1 if y > 11 else 0) + (1 if y > 12 else 0)
            x1 = 45 - (y - 9) * 2 - (1 if y > 11 else 0)
            for x in range(x0, x1 + 1):
                P(L, x, y, casco[2] if y < 12 else casco[1])
        rect(L, 2, 9, 46, 9, casco[3])                                # la regala
        P(L, 46, 8, casco[3])
        P(L, 45, 8, casco[2])
        rect(L, 3, 11, 40, 11, c("#2a4a8a"))                          # franja azul
        rect(L, 5, 13, 36, 13, c("#a83a3a"))                          # línea de flotación
        # la cabina con sus ventanitas
        rect(L, 9, 4, 34, 8, casco[2])
        rect(L, 9, 8, 34, 8, casco[1])
        rect(L, 7, 3, 36, 3, c("#1c2a4a"))                            # el techo
        rect(L, 7, 2, 35, 2, c("#3a5078"))
        for x in range(35, 38):                                       # el parabrisas inclinado
            P(L, x, 4 + (x - 35), casco[2])
            P(L, x, 5 + (x - 35), c("#8ec0f0"))
        for k, x in enumerate(range(11, 33, 4)):
            lit = (k + f) % 4 != 0
            col = c("#ffe6a8") if lit else c("#d88a3a")
            rect(L, x, 5, x + 2, 7, col)
            if lit:
                P(L, x + 1, 5, c("#fffae8"))
            if (k * 2 + f) % 5 == 1:
                P(L, x + 1, 7, c("#5a3420"))                          # un pasajero
        rect(L, 4, 5, 4, 8, c("#8c96a8"))                             # popa: toldito y banderita
        rect(L, 3, 4, 9, 4, c("#1c2a4a"))
        rect(L, 2, 3, 2, 8, c("#8c96a8"))
        for j, col in enumerate(("#74acdf", "#ffffff", "#74acdf")):
            rect(L, 0, 2 + j + f, 0, 2 + j + f, c(col))               # flamea: la punta baja un pixel
            P(L, 1, 2 + j, c(col))
        for x in range(39, 45, 2):                                    # barandita de proa
            P(L, x, 8, c("#8c96a8"))
        rect(L, 38, 7, 45, 7, c("#c0c8d4"))
        rect(L, 21, 0, 21, 1, c("#8c96a8"))                           # palito con la baliza
        P(L, 21, 0, c("#ff5a4a") if f == 0 else c("#7a2a2a"))
        P(L, 46, 9, c("#fffae8") if f == 0 else c("#ffd088"))         # luz de proa
        L = contornear(L, c("#0a0e1c"))
        # la espuma y el reflejo de las ventanas en el agua (fila de abajo)
        for x in range(1, 47):
            h = hsh(x, f, 9)
            if x < 6 or x > 40:
                if h % 2:
                    P(L, x, 14, c("#c8d8f8", 200))
            if 10 < x < 34 and (x + f) % 4 in (0, 1):
                P(L, x, 15, c("#ffcf7a", 110))
            elif h % 5 == 0:
                P(L, x, 15, c("#8ea8d8", 120))
        hoja.alpha_composite(L, (48 * f, 0))
    return hoja


# ============================================================================= salida
def preview(d, cd, co, cc, lan):
    pers = RAIZ / "personajes"
    rena = cuadro(pers / "rena_madero" / "rena_madero_quieta_abajo.png")
    oco = cuadro(pers / "oco_madero" / "oco_madero_quieto_abajo.png")
    d = d.copy()
    pegar(d, lan.crop((0, 0, 48, 16)), 252, MARCAS_DIQUE["lancha_y"][1] - 15)
    p1 = componer(d, cd, [(rena, *MARCAS_DIQUE["puente"]), (oco, 104, 204), (rena, *MARCAS_DIQUE["puerta"]),
                          (oco, *MARCAS_DIQUE["luna"]), (rena, 300, 258), (oco, *MARCAS_DIQUE["entrada"])])
    p2 = componer(co, cc, [(rena, *MARCAS_COSTA["lugar"]), (oco, *MARCAS_COSTA["oco_lugar"]),
                           (oco, *MARCAS_COSTA["senor"]), (rena, *MARCAS_COSTA["entrada"])])
    for (im, marcas, lim) in ((p1, MARCAS_DIQUE, LIM_DIQUE), (p2, MARCAS_COSTA, LIM_COSTA)):
        dr = ImageDraw.Draw(im)
        dr.rectangle([lim[0], lim[1], lim[0] + lim[2] - 1, lim[1] + lim[3] - 1], outline=(255, 255, 0, 255))
        for (x, y) in marcas.values():
            punto(im, x, y)
    dr = ImageDraw.Draw(p1)
    for (x, y, w, h) in OBST_DIQUE:
        dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(255, 120, 0, 255))
    hoja = Image.new("RGBA", (W * 2 + 4, H), c("#4a2f2a"))
    hoja.alpha_composite(p1, (0, 0))
    hoja.alpha_composite(p2, (W + 4, 0))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    d, cd = dique()
    co, cc = costanera()
    lan = lancha()
    d.save(SALIDA / "dique.png")
    co.save(SALIDA / "costanera.png")
    lan.save(SALIDA / "lancha.png")
    pos = {}
    for clave, lim, marcas, capas, obst in (("dique", LIM_DIQUE, MARCAS_DIQUE, cd, OBST_DIQUE),
                                            ("costanera", LIM_COSTA, MARCAS_COSTA, cc, [])):
        e = {"limites": lim, "marcas": marcas, "capas": {}, "obstaculos": obst}
        for n, (im, esquina, orden) in capas.items():
            im.save(SALIDA / "capas" / f"{n}.png")
            e["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
            print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
        pos[clave] = e
    (SALIDA / "posiciones.json").write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    preview(d, cd, co, cc, lan).save(SALIDA / "preview_puerto_madero.png")
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
