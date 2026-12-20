#!/usr/bin/env python3
"""Las escondidas en el patio del colegio de Lote 20: las PISTAS de cada escondite.

No toca nada de lo que genera escenario_colegio.py (lee el fondo y las capas ya guardados). Genera:
  arte/escenarios/chaco/escondidas/<id>.png   tira horizontal de N cuadros; el cuadro 0 es transparente
                                              ("no pasa nada"), los cuadros 1..N-1 son la pista
  posiciones.json                             se le AGREGA la clave "escondidas" (lo demás no se toca)
  (opcional) una preview x3 con las zonas, los puntos y las tiras x6:
      python3 arte/fuentes/escondidas_colegio.py --preview /ruta/escondidas_preview.png

Cada pista se arma dibujando "la escena con la pista" a pantalla completa y quedándose sólo con los
pixeles que cambian respecto de lo que el juego ya muestra debajo (el fondo, o el fondo más la capa
que le queda atrás). Así el overlay es mínimo y en el cuadro 0 no hay nada que se pueda notar.

Uso:  python3 arte/fuentes/escondidas_colegio.py
"""
from pathlib import Path
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenario_colegio as EC                                         # noqa: E402
from escenario_colegio import (                                        # noqa: E402
    c, tn, P, rect, capa, contornear, mezclar, elipse, persiana,
    CONT, CAL, MADERA, CEMENTO, HIERRO, OXIDO, AZUL, VERDE, ROJO, CELE, AMAR, PVERDE, SOMBRA,
    W, H, PARED_Y, GAL_Y, SOMBRA_Y, MESA_T, MASTIL, ARBOL, PUERTA_M, PUERTA_V, LIM_PATIO)

RAIZ = Path(__file__).resolve().parent.parent
CHACO = RAIZ / "escenarios" / "chaco"
SALIDA = CHACO / "escondidas"

# los chicos del pueblo: piel morena / trigueña, pelo negro (las claves de gente.py)
MORENA = tn("#b07458", "#cf9474", "#e0aa8a")
TRIGUE = tn("#d09a78", "#e9bb98", "#f4d0b0")
PELO_N = tn("#33221f", "#46302a", "#5e4238")
PELO_C = tn("#4a2f2a", "#6b3e2e", "#8a5238")
OJO = c("#3a2622")
BLANCO = c("#fbf6e6")
OSCURO = c("#3a3038")                                                 # adentro de las aulas, a oscuras
VENT_B = (314, 76, 352, 100)                                          # la ventana de "Bienvenidos"
COL_OCO = 378                                                         # la columna de Oco


# ----------------------------------------------------------------------------- utilidades
def som(col, f=0.24):
    """El mismo color, bajo la sombra de la galería."""
    return tuple(int(col[k] * (1 - f) + SOMBRA[k] * f) for k in range(3)) + (255,)


def sombrear_todo(L, f=0.24):
    return mezclar(L, np.array(L)[:, :, 3] > 0, SOMBRA, f)


def cargar():
    pos = json.loads((CHACO / "posiciones.json").read_text())["patio"]
    fondo = Image.open(CHACO / "colegio_patio.png").convert("RGBA")
    capas = {}
    for n, d in pos["capas"].items():
        L = capa()
        L.alpha_composite(Image.open(CHACO / "capas" / f"{n}.png").convert("RGBA"), tuple(d["esquina"]))
        capas[n] = (L, d["orden_y"])
    return fondo, capas


def con(fondo, *capas_):
    out = fondo.copy()
    for L in capas_:
        out.alpha_composite(L)
    return out


def tira(base, escenas, tapa=None, margen=0):
    """De las escenas completas saca la tira: cuadro 0 vacío + un cuadro por escena, sólo con lo que
    cambia respecto de `base`. `tapa` es una capa del juego que queda ADELANTE: lo que tape, no va."""
    b = np.array(base)
    difs = []
    for e in escenas:
        a = np.array(e)
        d = (a != b).any(axis=2)
        if tapa is not None:
            d &= np.array(tapa)[:, :, 3] == 0
        difs.append((a, d))
    todo = np.zeros((H, W), bool)
    for _, d in difs:
        todo |= d
    ys, xs = np.nonzero(todo)
    x0, x1, y0, y1 = xs.min() - margen, xs.max() + margen, ys.min() - margen, ys.max() + margen
    w, h = x1 - x0 + 1, y1 - y0 + 1
    out = Image.new("RGBA", (w * (len(escenas) + 1), h), (0, 0, 0, 0))
    for k, (a, d) in enumerate(difs):
        a = a.copy()
        a[~d] = 0
        out.alpha_composite(Image.fromarray(a, "RGBA").crop((x0, y0, x1 + 1, y1 + 1)), ((k + 1) * w, 0))
    return out, (int(x0), int(y0))


# ----------------------------------------------------------------------------- las puertas
def puerta_rendija(base, cx, g):
    """La hoja se entorna hacia adentro: se angosta `g` pixeles y deja una rendija a oscuras del lado
    del picaporte. Devuelve la escena y la x donde empieza la rendija."""
    x0, x1, y0, y1 = cx - 12, cx + 11, 76 + 8, PARED_Y - 1
    out = base.copy()
    if g <= 0:
        return out, x1 + 1
    a = np.array(base)
    hoja = a[y0:y1 + 1, x0:x1 + 1].copy()
    n = x1 - x0 + 1
    idx = np.round(np.linspace(0, n - 1, n - g)).astype(int)
    nueva = np.array(out)
    nueva[y0:y1 + 1, x0:x0 + n - g] = hoja[:, idx]
    xr = x0 + n - g                                                   # primera columna de la rendija
    nueva[y0:y1 + 1, xr:x1 + 1] = som(OSCURO, 0.45)
    nueva[y0:y1 + 1, xr] = som(CONT)                                  # el canto de la hoja
    return Image.fromarray(nueva, "RGBA"), xr


def bano_mujeres(base):
    """La puerta se abre una rendija, asoman unos ojitos, pestañean y se cierra."""
    esc = []
    for (g, ojos) in ((2, None), (4, None), (6, "abiertos"), (6, "cerrados"), (6, "abiertos"), (6, "de_costado"),
                      (4, None), (2, None)):
        e, xr = puerta_rendija(base, PUERTA_M, g)
        if ojos:
            y = 93
            xa = xr + 1
            piel = som(MORENA[1], 0.42)
            rect(e, xa, y - 3, xa + 4, y - 2, som(PELO_N[0], 0.3))    # flequillo
            rect(e, xa, y - 1, xa + 4, y + 3, piel)
            P(e, xa + 2, y + 2, som(MORENA[0], 0.42))                 # nariz
            if ojos == "cerrados":
                P(e, xa + 1, y, som(MORENA[0], 0.5))
                P(e, xa + 3, y, som(MORENA[0], 0.5))
            else:
                d = 1 if ojos == "de_costado" else 0
                for xo in (xa + 1, xa + 3):
                    P(e, xo, y, som(BLANCO, 0.12))
                    P(e, xo, y + 1, OJO)
                if d:
                    P(e, xa + 1, y, OJO)
                    P(e, xa + 1, y + 1, som(BLANCO, 0.12))
                    P(e, xa + 3, y, OJO)
                    P(e, xa + 3, y + 1, som(BLANCO, 0.12))
        esc.append(e)
    return tira(base, esc)


def bano_varones(base):
    """La puerta se mueve sola; se ve la mano que la agarra del canto y la cierra de un tirón."""
    esc = []
    for (g, mano) in ((1, 0), (3, 0), (5, 2), (5, 3), (3, 3), (1, 2)):
        e, xr = puerta_rendija(base, PUERTA_V, g)
        if mano:                                                     # deditos agarrados del canto
            y = 91
            L = capa()
            for k in range(mano):
                rect(L, xr - 2, y + k * 2, xr, y + k * 2, som(TRIGUE[1]))
                P(L, xr - 2, y + k * 2, som(TRIGUE[2]))
            L = contornear(L, som(CONT))
            for k in range(mano - 1):                                # separación entre dedos
                rect(L, xr - 2, y + k * 2 + 1, xr, y + k * 2 + 1, som(TRIGUE[0]))
            e.alpha_composite(L)
        esc.append(e)
    return tira(base, esc)


# ----------------------------------------------------------------------------- la ventana del aula
def ventana(abierta, cara=None):
    """La ventana de "Bienvenidos", igual que EC.ventana_reja pero con la persiana a la altura que
    se pida y, si hay, una carita atrás de la reja. Devuelve la capa ya sombreada."""
    x0, y0, x1, y1 = VENT_B
    L = capa()
    rect(L, x0 - 3, y0 - 3, x1 + 3, y1 + 2, CAL[2])
    rect(L, x0 - 3, y0 - 3, x1 + 3, y0 - 3, CAL[3])
    rect(L, x0 - 3, y1 + 2, x1 + 3, y1 + 2, CAL[0])
    rect(L, x0 - 1, y0 - 1, x1 + 1, y1, MADERA[1])
    persiana(L, x0, y0, x1, y1, abierta, 8)
    if cara:
        cx, ytop, mira = cara                                        # la cabeza: flequillo, ojos, cachetes
        tope = y1 - abierta + 1
        C = capa()
        rect(C, cx - 4, ytop, cx + 4, ytop + 2, PELO_N[1])
        rect(C, cx - 3, ytop, cx + 3, ytop, PELO_N[2])
        rect(C, cx - 4, ytop + 3, cx + 4, y1, MORENA[1])
        P(C, cx - 4, ytop + 3, PELO_N[1])
        P(C, cx + 4, ytop + 3, PELO_N[1])
        for xo in (cx - 2, cx + 2):
            P(C, xo + mira, ytop + 4, OJO)
            P(C, xo + mira, ytop + 5, OJO)
            P(C, xo - mira if mira else xo - 1, ytop + 4, BLANCO)
        rect(C, cx - 3, ytop + 6, cx - 2, ytop + 6, c("#bf7a64"))     # cachetes
        rect(C, cx + 2, ytop + 6, cx + 3, ytop + 6, c("#bf7a64"))
        if ytop + 8 <= y1:
            rect(C, cx - 1, ytop + 8, cx + 1, ytop + 8, c("#94544a"))
        a = np.array(mezclar(C, np.array(C)[:, :, 3] > 0, OSCURO, 0.15))   # adentro está oscuro
        a[:tope] = 0                                                  # lo que tapa la persiana
        L.alpha_composite(Image.fromarray(a, "RGBA"))
    rect(L, x0 - 5, y1 + 3, x1 + 5, y1 + 4, CEMENTO[3])
    rect(L, x0 - 5, y1 + 5, x1 + 5, y1 + 5, CEMENTO[1])
    L = contornear(L)
    for x in range(x0 + 3, x1, 6):
        rect(L, x, y0 - 1, x, y1 + 2, HIERRO[2])
        for y in range(y0, y1, 4):
            if EC.hsh(x, y, 8) % 3 == 0:
                P(L, x, y, OXIDO[1])
    for y in (y0 + 8, y1 - 8):
        rect(L, x0 - 1, y, x1 + 1, y, HIERRO[1])
        for x in range(x0 + 3, x1, 6):
            P(L, x, y, HIERRO[0])
    return sombrear_todo(L)


def aula(base):
    """La persiana sube unos dedos, asoma una carita pegada a la reja, mira para los dos lados y baja."""
    cerrada = con(base, ventana(0))
    assert np.array_equal(np.array(cerrada), np.array(base)), "la ventana redibujada no coincide con el fondo"
    cx = 332
    esc = []
    for (ab, cara) in ((3, None), (7, (cx, 96, 0)), (10, (cx, 92, 0)), (10, (cx, 92, -1)), (10, (cx, 92, 1)),
                       (10, (cx, 92, 0)), (6, (cx, 95, 0)), (3, None)):
        esc.append(con(base, ventana(ab, cara)))
    return tira(base, esc)


# ----------------------------------------------------------------------------- la mesa del mantel
def zapatilla(L, x, y, ton, w=4):
    """Zapatillita vista de frente: la puntera blanca hacia acá. (x, y) = esquina de arriba."""
    T = capa()
    rect(T, x, y, x + w - 1, y + 1, ton[1])
    rect(T, x, y + 1, x + w - 1, y + 1, BLANCO)
    P(T, x, y, ton[2])
    L.alpha_composite(contornear(T))


def mesa(base):
    """El mantel se abulta (alguien se acomoda abajo) y asoman dos zapatillas chiquitas, que se esconden."""
    x0, y0, x1, y1 = MESA_T
    a0 = np.array(base)

    def abultar(e, xa, xb, d):
        a = np.array(e)
        for x in range(xa, xb + 1):
            dd = d if xa + 2 <= x <= xb - 2 else max(0, d - 1)
            if not dd:
                continue
            for y in range(y1 + 6 + dd, y1 + 1, -1):
                a[y, x] = a0[max(y1 + 2, y - dd), x]
            if tuple(a[y1 + 6 + dd, x][:3]) != tuple(CONT[:3]):
                a[y1 + 6 + dd, x] = CONT if dd > 1 else a[y1 + 6 + dd, x]
        return Image.fromarray(a, "RGBA")

    esc = []
    xa, xb = 313, 333
    #        bulto, (x zap izq, x zap der, y) o None
    for (d, zap) in ((1, None), (2, None), (2, (318, 325, 172)), (1, (318, 325, 173)), (0, (317, 325, 173)),
                     (0, (318, 326, 173)), (1, (318, 325, 172)), (2, None), (1, None)):
        e = base.copy()
        if zap:
            for xz in zap[:2]:
                zapatilla(e, xz, zap[2], ROJO)
        e = abultar(e, xa, xb, d)
        esc.append(e)
    return tira(base, esc)


# ----------------------------------------------------------------------------- el tacho azul
def tacho(tilt):
    L = capa()
    rect(L, 458, 190, 468, 203, AZUL[1])
    rect(L, 458, 190, 459, 203, AZUL[2])
    rect(L, 467, 190, 468, 203, AZUL[0])
    for y in (194, 199):
        rect(L, 458, y, 468, y, AZUL[0])
    elipse(L, 463.5, 190, 5.5, 2, c("#3a3038"))
    rect(L, 461, 188, 464, 189, CAL[2])
    P(L, 466, 189, VERDE[2])
    for q in ((460, 201), (464, 202), (466, 197), (462, 196)):
        P(L, *q, OXIDO[1])
    if tilt:
        a = np.array(L)
        b = np.zeros_like(a)
        for y in range(H):
            dx = tilt * (2 if y < 192 else 1 if y < 199 else 0)
            b[y] = np.roll(a[y], dx, axis=0)
        L = Image.fromarray(b, "RGBA")
    L = contornear(L)
    rect(L, 457, 204, 469, 204, EC.TIERRA[1])                         # la sombrita de contacto
    return L


def tanque(base):
    """El tacho se tambalea y por arriba asoma un mechón de pelo, que se agacha."""
    T0 = tacho(0)
    assert np.array_equal(np.array(con(base, T0)), np.array(base)), "el tacho redibujado no coincide con el fondo"
    a = np.array(base)
    m = np.array(T0)[:, :, 3] > 0
    limpio = a.copy()                                                 # el suelo sin tacho: tierra de al lado
    ys, xs = np.nonzero(m)
    limpio[ys, xs] = a[ys, xs - 15]
    limpio = Image.fromarray(limpio, "RGBA")
    esc = []
    for (tilt, pelo) in ((1, 0), (1, 2), (0, 4), (-1, 5), (0, 5), (1, 3), (0, 1)):
        e = limpio.copy()
        if pelo:
            Lp = capa()
            yt = 189 - pelo
            rect(Lp, 460, yt + 1, 466, 190, PELO_N[1])
            rect(Lp, 461, yt, 465, yt, PELO_N[1])
            rect(Lp, 461, yt + 1, 463, yt + 1, PELO_N[2])
            P(Lp, 464, yt - 1, PELO_N[1])                             # el mechón parado
            P(Lp, 465, yt - 2, PELO_N[1])
            if pelo >= 5:
                rect(Lp, 461, yt + 4, 465, 190, MORENA[1])            # un cachito de frente
            e.alpha_composite(contornear(Lp))
        e.alpha_composite(tacho(tilt))
        esc.append(e)
    return tira(base, esc)


# ----------------------------------------------------------------------------- el cantero del mástil
def cantero(fondo, capa_mastil):
    """Atrás del cantero asoma una cabecita (el pelo y los ojos), mira y se agacha."""
    esc = []
    cx = 80
    for (alto, mira) in ((3, 0), (6, 0), (9, 0), (9, 1), (9, 0), (6, 0), (3, 0)):
        e = fondo.copy()
        yt = 204 - alto
        L = capa()
        rect(L, cx - 4, yt + 1, cx + 4, 206, PELO_C[1])
        rect(L, cx - 3, yt, cx + 3, yt, PELO_C[1])
        rect(L, cx - 2, yt + 1, cx + 1, yt + 1, PELO_C[2])
        P(L, cx + 2, yt - 1, PELO_C[1])                               # remolino
        if alto >= 5:
            rect(L, cx - 3, yt + 4, cx + 3, 206, TRIGUE[1])
            P(L, cx - 3, yt + 4, PELO_C[1])
            P(L, cx + 3, yt + 4, PELO_C[1])
            if alto >= 9:
                for xo in (cx - 2, cx + 1):
                    P(L, xo + mira, yt + 5, OJO)
                    P(L, xo + mira, yt + 6, OJO)
        e.alpha_composite(contornear(L))
        esc.append(e)
    return tira(fondo, esc, tapa=capa_mastil)


# ----------------------------------------------------------------------------- el paraíso
def arbol(base):
    """Caen hojitas y, entre las hojas de abajo, cuelga un momento una zapatilla."""
    bx, by = ARBOL[0] - 28, ARBOL[1] - 61                             # esquina de la capa (390, 189)
    hojas = [(bx + 22, by + 44, 1, AMAR), (bx + 40, by + 43, -1, VERDE), (bx + 8, by + 37, 1, VERDE),
             (bx + 50, by + 38, 1, AMAR), (bx + 31, by + 45, -1, VERDE)]
    #        y de la zapatilla respecto de su posición colgada (None = no se ve), balanceo
    pasos = ((None, 0), (-4, 0), (-1, 0), (0, 1), (0, -1), (0, 0), (-2, 0), (-5, 0), (None, 0), (None, 0))
    esc = []
    for k, (dz, bal) in enumerate(pasos):
        e = base.copy()
        if dz is not None:                                           # la pierna y la zapatilla
            x, y = bx + 12 + bal, by + 40 + dz
            L = capa()
            rect(L, x, y - 7, x + 1, y - 1, MORENA[1])
            rect(L, x, y - 7, x, y - 1, MORENA[2])
            rect(L, x, y - 2, x + 1, y - 2, BLANCO)                   # media
            rect(L, x - 2, y, x + 2, y + 2, CELE[1])
            rect(L, x - 2, y + 2, x + 2, y + 2, BLANCO)               # suela
            rect(L, x - 2, y, x - 1, y, CELE[2])
            L = contornear(L)
            a = np.array(L)
            a[:by + 33 + max(0, dz + 3)] = 0                          # lo de arriba queda entre las hojas
            e.alpha_composite(Image.fromarray(a, "RGBA"))
        for j, (hx, hy, s, ton) in enumerate(hojas):                 # las hojitas
            t = k - j % 3                                             # no salen todas juntas
            if t < 0:
                continue
            y = hy + round(t * 2.6)
            x = hx + s * round(1.6 * math.sin(t * 1.3 + j))
            if y >= ARBOL[1] + 6 + j % 3:                             # ya en el suelo: se queda un cuadro y se va
                if k < len(pasos) - 1 and y - 3 < ARBOL[1] + 6 + j % 3:
                    P(e, x, ARBOL[1] + 6 + j % 3, ton[1] if ton is AMAR else VERDE[1])
                continue
            P(e, x, y, ton[2] if ton is VERDE else ton[1])
            P(e, x + (1 if t % 2 else -1), y + 1, ton[1] if ton is VERDE else ton[0])
            P(e, x, y + 1, VERDE[0] if ton is VERDE else c("#b08a30"))
        esc.append(e)
    return tira(base, esc)


# ----------------------------------------------------------------------------- Oco y la columna
def columna(fondo, capa_columnas):
    """Oco no entra atrás de la columna: se le escapa el brazo y la panza por el costado, y se acomoda."""
    spr = Image.open(RAIZ / "personajes" / "oco_chaco" / "oco_chaco_quieto_abajo.png").convert("RGBA")
    spr = spr.crop((0, 0, 24, 48))
    borde = COL_OCO + 4                                               # primera x libre a la derecha de la columna
    esc = []
    for (v, dy) in ((3, 0), (5, 0), (7, 0), (8, -1), (7, 0), (5, 0), (3, 0)):
        # v = cuántas columnas del cuerpo (de la 19 para atrás) se ven a la derecha de la columna
        x_izq = borde + v - 20
        L = capa()
        L.alpha_composite(spr, (x_izq, GAL_Y - 4 - 47 + dy))
        a = np.array(L)
        ytop = GAL_Y - 4 - 47 + dy
        a[:ytop + 12] = 0                                             # sólo del hombro a la mano
        a[ytop + 29:] = 0
        a[:, :borde - 3] = 0
        e = fondo.copy()
        e.alpha_composite(sombrear_todo(Image.fromarray(a, "RGBA")))
        esc.append(e)
    return tira(fondo, esc, tapa=capa_columnas)


# ----------------------------------------------------------------------------- los datos
def escondites(fondo, capas):
    col, mesa_c, mast, arb = (capas[n][0] for n in ("colegio_columnas", "colegio_mesa_truco", "colegio_mastil",
                                                    "colegio_arbol"))
    x0, y0, x1, y1 = MESA_T
    #  id: (tira+esquina | None, buscar, zona, sale, orden_y, temblar_capa, extras)
    datos = {
        "arbol": (arbol(con(fondo, arb)), (418, 256), (391, 189, 58, 62), (440, 256), ARBOL[1] + 1, "colegio_arbol"),
        "bano_mujeres": (bano_mujeres(fondo), (160, 130), (156, 74, 28, 47), (178, 126), PARED_Y, None),
        "bano_varones": (bano_varones(fondo), (410, 130), (386, 74, 28, 47), (394, 126), PARED_Y, None),
        "mesa": (mesa(con(fondo, mesa_c)), (324, 184), (x0 - 1, y0 - 4, x1 - x0 + 3, 33), (300, 186), y1 + 11, None),
        "tanque": (tanque(fondo), (452, 212), (457, 186, 13, 19), (438, 208), 204, None),
        "cantero": (cantero(fondo, mast), (90, 224), (73, 200, 35, 19), (112, 214), MASTIL[1] - 1, None),
        "aula": (aula(fondo), (326, 128), (311, 73, 45, 31), (346, 128), PARED_Y, None),
        "columna": (columna(fondo, col), (COL_OCO, 188), (COL_OCO - 4, 45, 9, 134), (COL_OCO + 14, 176), GAL_Y - 2,
                    None),
        "sube_y_baja": (None, (57, 258), (33, 239, 48, 17), None, None, None),
        "galpon": (None, (16, 202), (0, 182, 11, 45), None, None, None),
        "banco": (None, (60, 128), (37, 98, 45, 26), None, None, None),
    }
    return datos


def json_escondidas(datos):
    out = {}
    for id_, (pista, buscar, zona, sale, orden, temblar) in datos.items():
        d = {"buscar": list(buscar), "zona": list(zona), "sale": list(sale) if sale else None}
        if pista:
            im, esq = pista
            n = N_CUADROS[id_]
            assert im.width % n == 0
            d.update({"pista": f"escondidas/{id_}.png", "esquina": list(esq), "cuadros": n, "orden_y": int(orden),
                      "temblar_capa": temblar})
        else:
            d.update({"pista": None, "esquina": None, "cuadros": 0, "orden_y": None, "temblar_capa": None})
        out[id_] = d
    out["mesa"]["sale_2"] = [348, 186]                                # abajo de la mesa hay dos: el segundo sale acá
    return out


N_CUADROS = {"arbol": 11, "bano_mujeres": 9, "bano_varones": 7, "mesa": 10, "tanque": 8, "cantero": 8, "aula": 9,
             "columna": 8}


def verificar(esc):
    lx, ly, lw, lh = LIM_PATIO
    ids = list(esc)
    for i in ids:
        for clave in ("buscar", "sale", "sale_2"):
            p = esc[i].get(clave)
            if p:
                assert lx <= p[0] <= lx + lw and ly <= p[1] <= ly + lh, f"{i}.{clave} fuera de los límites"
    for k, a in enumerate(ids):
        for b in ids[k + 1:]:
            d = math.dist(esc[a]["buscar"], esc[b]["buscar"])
            assert d >= 45, f"buscar de {a} y {b} a {d:.1f} px"


# ----------------------------------------------------------------------------- preview
def preview(fondo, capas, datos, esc, ruta):
    Z, ZT = 3, 6
    # el patio con un cuadro intermedio de cada pista, ordenado por orden_y como en el juego
    cosas = [(o, 0, L) for (L, o) in capas.values()]
    for id_, d in esc.items():
        if d["pista"]:
            im = datos[id_][0][0]
            w = im.width // d["cuadros"]
            k = {"arbol": 4, "bano_mujeres": 3, "bano_varones": 4, "mesa": 4, "tanque": 4, "cantero": 3, "aula": 3,
                 "columna": 4}[id_]
            L = capa()
            L.alpha_composite(im.crop((k * w, 0, (k + 1) * w, im.height)), tuple(d["esquina"]))
            cosas.append((d["orden_y"], 1, L))
    pat = fondo.copy()
    for _, _, L in sorted(cosas, key=lambda t: (t[0], t[1])):
        pat.alpha_composite(L)
    limpio = pat.resize((W * Z, H * Z), Image.NEAREST)
    marc = limpio.copy()
    dr = ImageDraw.Draw(marc)
    lx, ly, lw, lh = LIM_PATIO
    dr.rectangle([lx * Z, ly * Z, (lx + lw) * Z, (ly + lh) * Z], outline=(255, 255, 255, 255))
    for id_, d in esc.items():
        x, y, w, h = d["zona"]
        colz = (255, 60, 200, 255) if d["pista"] else (120, 120, 255, 255)
        dr.rectangle([x * Z, y * Z, (x + w) * Z - 1, (y + h) * Z - 1], outline=colz)
        dr.text((x * Z + 2, y * Z + 2), id_, fill=colz)
        bx, by = d["buscar"]
        dr.ellipse([bx * Z - 4, by * Z - 4, bx * Z + 4, by * Z + 4], fill=(255, 230, 0, 255), outline=(0, 0, 0, 255))
        for clave in ("sale", "sale_2"):
            if d.get(clave):
                sx, sy = d[clave]
                dr.rectangle([sx * Z - 3, sy * Z - 3, sx * Z + 3, sy * Z + 3], fill=(0, 230, 120, 255),
                             outline=(0, 0, 0, 255))
    # las tiras x6, sobre lo que tienen debajo
    filas = []
    for id_, d in esc.items():
        if not d["pista"]:
            continue
        im = datos[id_][0][0]
        n = d["cuadros"]
        w = im.width // n
        ex, ey = d["esquina"]
        m = 3
        abajo = fondo.copy()
        for o, _, L in sorted(cosas, key=lambda t: (t[0], t[1])):
            if _ == 0:
                abajo.alpha_composite(L)
        fila = Image.new("RGBA", ((w + 2 * m + 1) * n, im.height + 2 * m), (40, 40, 48, 255))
        for k in range(n):
            # como en el juego: fondo, capas de atrás, overlay, capas de adelante
            esc_k = fondo.copy()
            L = capa()
            L.alpha_composite(im.crop((k * w, 0, (k + 1) * w, im.height)), (ex, ey))
            for o, _, C in sorted([(o, 0, C) for (C, o) in capas.values()] + [(d["orden_y"], 1, L)],
                                  key=lambda t: (t[0], t[1])):
                esc_k.alpha_composite(C)
            fila.paste(esc_k.crop((ex - m, ey - m, ex + w + m, ey + im.height + m)), ((w + 2 * m + 1) * k, 0))
        fila = fila.resize((fila.width * ZT, fila.height * ZT), Image.NEAREST)
        filas.append((id_, fila))
    ancho_t = max(f.width for _, f in filas) + 20
    alto_t = sum(f.height + 22 for _, f in filas) + 10
    out = Image.new("RGBA", (W * Z + ancho_t, max(2 * H * Z + 10, alto_t)), (24, 24, 30, 255))
    out.paste(marc, (0, 0))
    out.paste(limpio, (0, H * Z + 10))
    dr = ImageDraw.Draw(out)
    y = 6
    for id_, f in filas:
        dr.text((W * Z + 10, y), f"{id_}  ({esc[id_]['cuadros']} cuadros, el 0 vacio)", fill=(255, 255, 255, 255))
        out.paste(f, (W * Z + 10, y + 14))
        y += f.height + 22
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    out.save(ruta)


# ----------------------------------------------------------------------------- main
def main():
    fondo, capas = cargar()
    datos = escondites(fondo, capas)
    for id_, t in datos.items():
        if t[0]:
            assert t[0][0].width % N_CUADROS[id_] == 0, f"{id_}: N_CUADROS no coincide con la tira"
    esc = json_escondidas(datos)
    verificar(esc)
    SALIDA.mkdir(parents=True, exist_ok=True)
    for id_, t in datos.items():
        if t[0]:
            im, esq = t[0]
            im.save(SALIDA / f"{id_}.png")
            n = esc[id_]["cuadros"]
            print(f"  escondidas/{id_}.png  {n} cuadros de {im.width // n}x{im.height}  esquina {esq}")
    ruta = CHACO / "posiciones.json"
    pos = json.loads(ruta.read_text())
    pos["escondidas"] = esc                                          # sólo esta clave: lo demás queda como está
    ruta.write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    if "--preview" in sys.argv:
        r = sys.argv[sys.argv.index("--preview") + 1]
        preview(fondo, capas, datos, esc, r)
        print("preview:", r)
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
