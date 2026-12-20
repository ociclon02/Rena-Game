#!/usr/bin/env python3
"""Las escondidas, adentro del cuarto de las mujeres (el aula-dormitorio): las PISTAS de cada escondite.

Mismo contrato que escondidas_colegio.py (el patio). No toca nada de lo que ya existe: lee
colegio_aula.png y genera
  arte/escenarios/chaco/escondidas/cuarto_<id>.png   tira horizontal de N cuadros; el 0 es transparente
                                                     ("no pasa nada"), los cuadros 1..N-1 son la pista
  posiciones.json                                    se le AGREGA la clave "escondidas_cuarto"
  (opcional) una preview: el aula x3 con zonas y puntos + las tiras x6:
      python3 arte/fuentes/escondidas_cuarto.py --preview /ruta/escondidas_cuarto_preview.png

El aula se ilumina al final (penumbra + el sol de la ventana), así que cada cuadro se arma repitiendo la
receta de escenario_colegio.aula() con la pista metida en el medio, y después se le resta el fondo
guardado: quedan sólo los pixeles que cambian, ya con la luz del lugar.

Las nenas (las de `escondidas.gd`, OCUPADOS_CUARTO):
  bolsa       chico_06: pelo largo castaño claro. La bolsa naranja se abulta, se retuerce y se le escapa
              un mechón sobre la almohada.
  escritorio  chico_02: dos rodetes, vestido amarillo. Asoma un rodete y un ojo por el costado.
  pupitres    chico_02, la chiquita: el pupitre de arriba se tambalea, una manito agarra la pata y
              asoma el rodete.

Uso:  python3 arte/fuentes/escondidas_cuarto.py
"""
from pathlib import Path
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenario_colegio as EC                                         # noqa: E402
from escenario_colegio import (                                        # noqa: E402
    c, tn, P, rect, capa, contornear, mezclar, sello, borrar,
    CONT, PALO, OXIDO, ROSA, NEGRO, VIOLETA, W, H, LIM_AULA, VENT_A, PUERTA_A, COLCHONETAS, PELOS)
from escondidas_colegio import tira, TRIGUE, PELO_N, OJO               # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CHACO = RAIZ / "escenarios" / "chaco"
SALIDA = CHACO / "escondidas"

PELO_L = tn("#8a5a34", "#b5834a", "#d8ad6c")                           # el pelo largo de chico_06
AMARILLO = tn("#d49a2e", "#f2c14e", "#f7d97e")                         # el vestido de chico_02
K_BOLSA = 2                                                           # la colchoneta inflable gris, bolsa naranja
ESCR_X1 = 250                                                         # canto derecho del escritorio
PILA_X1 = 468                                                         # canto derecho de la pila de pupitres


# ----------------------------------------------------------------------------- la receta del aula
def render(muebles=None, colch=None, pupitres_fn=None):
    """Igual que EC.aula(), con tres ganchos: `pupitres_fn(img, R)` en vez de EC.pupitres,
    `muebles(img, F)` después de las sombras de los muebles (F = la capa de escritorio + pupitres, para
    poder meter algo ATRÁS) y `colch(img)` justo después de la colchoneta K_BOLSA."""
    pup = pupitres_fn or EC.pupitres
    R = random.Random(1500)
    img = Image.new("RGBA", (W, H), EC.PARED_A[2])
    EC.pared_aula(img, R)
    EC.piso_aula(img, R)
    EC.cosas_de_pared_aula(img, R)
    EC.escritorio(img, R)
    pup(img, R)
    img = EC.sombras_aula(img)
    if muebles:
        F = capa()
        EC.escritorio(F, R)
        pup(F, R)
        muebles(img, F)
    for k, (cx, cy, tipo, tonm, cab, est, bolsa, pelo, almo, forro) in enumerate(COLCHONETAS):
        yy, xx = np.mgrid[0:H, 0:W]
        m = (xx >= cx - 23) & (xx <= cx + 24) & (yy >= cy + 9) & (yy <= cy + 12)
        img = mezclar(img, m, (110, 52, 44), 0.25)
        EC.colchoneta(img, cx, cy, tipo, tonm, cab, est, bolsa, PELOS.get(pelo), almo, forro, sem=k)
        if colch and k == K_BOLSA:
            colch(img)
    EC.cositas_aula(img, R)
    EC.pared_de_abajo(img)
    return EC.luz_aula(img)


def atras(img, G, F, desde_x):
    """Estampa la capa G ATRÁS de los muebles F, y sólo de `desde_x` para la derecha."""
    a = np.array(contornear(G))
    a[np.array(F)[:, :, 3] > 0] = 0
    a[:, :desde_x] = 0
    img.alpha_composite(Image.fromarray(a, "RGBA"))


# ----------------------------------------------------------------------------- la nena de los rodetes
def cabeza(L, hx, hy, w, mira=0, cerrados=False):
    """La cabeza de chico_02 de frente, de w x w pixeles (10 la grande, 8 la chiquita), con los rodetes."""
    h = w
    rect(L, hx, hy + 1, hx + w - 1, hy + 2, PELO_N[1])                # el pelo
    rect(L, hx + 1, hy, hx + w - 2, hy, PELO_N[1])
    rect(L, hx + 2, hy, hx + w - 4, hy, PELO_N[2])
    rect(L, hx, hy + 3, hx + w - 1, hy + h - 2, TRIGUE[1])            # la cara
    rect(L, hx + 1, hy + h - 1, hx + w - 2, hy + h - 1, TRIGUE[1])
    for x in (hx, hx + w - 1):
        rect(L, x, hy + 3, x, hy + 4, PELO_N[1])
    ye = hy + (5 if w >= 10 else 4)
    for xo in (hx + 2 + (w >= 10), hx + w - 3 - (w >= 10)):
        if cerrados:
            P(L, xo, ye + 1, TRIGUE[0])
        else:
            P(L, xo + mira, ye, OJO)
            P(L, xo + mira, ye + 1, OJO)
    P(L, hx + 1, ye + 2, c("#dd9c84"))                                # cachetes
    P(L, hx + w - 2, ye + 2, c("#dd9c84"))
    b = 3 if w >= 10 else 2                                           # los rodetes
    for xa in (hx - b, hx + w):
        rect(L, xa, hy + 1, xa + b - 1, hy + 1 + b + 1, PELO_N[1])
        P(L, xa + (b - 1 if xa > hx else 0), hy + 1, PELO_N[2])
        P(L, xa + (0 if xa > hx else b - 1), hy + 1 + b + 1, PELO_N[0])
    return L


def escritorio():
    """Por el costado del escritorio asoma un rodete, después media cara con un ojo; mira y se esconde."""
    hy = 98
    esc = []
    #        x de la cabeza, mira, ojos cerrados
    for (hx, mira, cerr) in ((242, 0, False), (245, 0, False), (247, 0, False), (247, 1, False), (247, 0, True),
                             (247, 0, False), (245, 0, False), (242, 0, False)):
        def poner(img, F, hx=hx, mira=mira, cerr=cerr):
            G = capa()
            rect(G, hx + 1, hy + 10, hx + 9, 112, AMARILLO[1])        # el hombro del vestido
            rect(G, hx + 8, hy + 10, hx + 9, 112, AMARILLO[0])
            cabeza(G, hx, hy, 10, mira, cerr)
            atras(img, G, F, ESCR_X1 + 2)
        esc.append(render(muebles=poner))
    return esc


# ----------------------------------------------------------------------------- los pupitres
def pupitres_con(tilt):
    """EC.pupitres, pero el pupitre patas arriba de la derecha se inclina `tilt` pixeles."""
    def pupitres(img, R):
        CA = tn("#2e2a28", "#4e4a46", "#6e6a64")
        VF = tn("#6a8a70", "#8aa88c", "#a8c0a4")

        def pupitre(x, yb, patas_arriba=False, incl=0):
            L = capa()
            if not patas_arriba:
                rect(L, x, yb - 15, x + 17, yb - 12, VF[1])
                rect(L, x, yb - 15, x + 17, yb - 15, VF[2])
                rect(L, x, yb - 11, x + 17, yb - 11, PALO[1])
                rect(L, x + 2, yb - 9, x + 15, yb - 8, CA[1])
                for px in (x + 1, x + 15):
                    rect(L, px, yb - 10, px + 1, yb, CA[1])
                    P(L, px, yb - 4, OXIDO[1])
                rect(L, x + 3, yb - 3, x + 14, yb - 3, CA[0])
                P(L, x + 5, yb - 14, VF[0])
                P(L, x + 11, yb - 13, PALO[2])
            else:
                rect(L, x, yb - 2, x + 17, yb, PALO[2])
                rect(L, x, yb - 2, x + 17, yb - 2, PALO[3])
                for px in (x + 1, x + 15):
                    rect(L, px, yb - 13, px + 1, yb - 3, CA[1])
                    rect(L, px, yb - 14, px + 1, yb - 14, NEGRO)
                rect(L, x + 2, yb - 6, x + 15, yb - 5, CA[1])
                rect(L, x + 3, yb - 10, x + 14, yb - 10, CA[0])
                P(L, x + 8, yb - 1, ROSA[1])
            if incl:                                                 # se inclina: las patas se van de costado
                a = np.array(L)
                b = np.zeros_like(a)
                for y in range(H):
                    dx = incl * (2 if y <= yb - 9 else 1 if y <= yb - 3 else 0)
                    b[y] = np.roll(a[y], dx, axis=0)
                if abs(incl) > 0:                                    # y la tapa se levanta de una punta
                    xs = slice(x, x + 9) if incl > 0 else slice(x + 9, x + 18)
                    b[yb - 16:yb, xs] = b[yb - 15:yb + 1, xs]
                    b[yb, xs] = 0
                L = Image.fromarray(b, "RGBA")
            sello(img, L)

        def silla(x, yb, n_=1):
            L = capa()
            for k in range(n_):
                y = yb - k * 4
                rect(L, x, y - 21, x + 9, y - 16, PALO[2])
                rect(L, x, y - 21, x + 9, y - 21, PALO[3])
                rect(L, x, y - 15, x, y - 9, CA[1])
                rect(L, x + 9, y - 15, x + 9, y - 9, CA[1])
                rect(L, x - 1, y - 10, x + 10, y - 8, PALO[2])
                rect(L, x - 1, y - 10, x + 10, y - 10, PALO[3])
            rect(L, x, yb - 7, x, yb, CA[1])
            rect(L, x + 9, yb - 7, x + 9, yb, CA[1])
            rect(L, x + 1, yb - 3, x + 8, yb - 3, CA[0])
            sello(img, L)

        silla(394, 110, 5)
        for x in (411, 431, 451):
            pupitre(x, 96, False)
        pupitre(413, 81, True)
        pupitre(433, 81, True)
        pupitre(453, 81, True, incl=tilt)
        for x in (409, 429, 449):
            pupitre(x, 112, False)
        L = capa()
        rect(L, 438, 59, 447, 67, VIOLETA[1])
        rect(L, 438, 59, 447, 60, VIOLETA[2])
        rect(L, 440, 63, 445, 66, VIOLETA[0])
        borrar(L, 438, 59)
        borrar(L, 447, 59)
        sello(img, L)
    return pupitres


def pupitres():
    """El pupitre de arriba se tambalea; una manito agarra la pata de abajo y asoma el rodete y un ojo."""
    hy = 93
    esc = []
    #        tilt, mano, x de la cabeza (None = no asoma), ojos cerrados
    for (tilt, mano, hx, cerr) in ((1, 0, None, False), (-1, 1, None, False), (1, 1, 461, False), (0, 1, 464, False),
                                   (0, 1, 464, True), (0, 1, 464, False), (-1, 1, 461, False), (0, 1, None, False)):
        def poner(img, F, mano=mano, hx=hx, cerr=cerr):
            if hx is not None:
                G = capa()
                rect(G, hx + 1, hy + 8, hx + 7, 106, AMARILLO[1])     # el vestidito
                rect(G, hx + 6, hy + 8, hx + 7, 106, AMARILLO[0])
                rect(G, hx + 5, 107, hx + 6, 111, TRIGUE[1])          # una pierna
                cabeza(G, hx, hy, 8, 0, cerr)
                atras(img, G, F, PILA_X1)
            if mano:                                                 # los deditos, por delante de la pata
                M = capa()
                rect(M, 463, 104, 466, 105, TRIGUE[1])
                rect(M, 463, 104, 466, 104, TRIGUE[2])
                M = contornear(M)
                P(M, 464, 105, TRIGUE[0])
                img.alpha_composite(M)
        esc.append(render(muebles=poner, pupitres_fn=pupitres_con(tilt)))
    return esc


# ----------------------------------------------------------------------------- la bolsa de dormir
def bolsa():
    """La bolsa naranja se abulta, se retuerce, se le escapa un mechón sobre la almohada y se queda quieta."""
    cx, cy, _, _, _, _, ton, _, _, _ = COLCHONETAS[K_BOLSA]
    x0, y0 = cx - 23, cy - 8
    borde = tuple((ton[0][k] + CONT[k]) // 2 for k in range(3)) + (255,)
    esc = []
    #        alto del bulto, fase del retorcerse, largo del mechón
    for (A, fase, mech) in ((2.5, 0.0, 0), (4.5, 0.0, 0), (6.5, 1.6, 0), (6.5, 3.2, 2), (6.5, 1.6, 4), (6.5, 0.0, 4),
                            (6.5, 0.0, 4), (4.5, 0.0, 2), (2.5, 0.0, 0)):
        def poner(img, A=A, fase=fase, mech=mech):
            m = np.zeros((H, W), bool)
            L = capa()
            for i in range(17, 44):
                t = (i - 17) / 26.0
                alto = A * math.sin(math.pi * t) ** 0.55 * (1 - 0.22 * t)
                medio = 7.0 + 1.5 * math.sin(t * 5.0 + fase) * min(1.0, A / 5.0)
                if alto < 1:
                    continue
                for j in range(-1, 15):
                    rel = (j + 0.5 - medio) / alto
                    if abs(rel) <= 1:
                        col = ton[2] if rel < -0.3 else ton[0] if rel > 0.5 else ton[1]
                        if i % 6 == 1 and j % 2 and abs(rel) < 0.85:
                            col = ton[0]
                        P(L, x0 + i, y0 + j, col)
                        m[y0 + j, x0 + i] = True
            p = np.pad(m, 1)
            vec = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m
            a = np.array(L)
            yy, xx = np.mgrid[0:H, 0:W]
            adentro = (xx >= x0 + 14) & (xx <= x0 + 44) & (yy >= y0 + 1) & (yy <= y0 + 14)
            a[vec & adentro] = borde                                 # el pliegue, adentro de la bolsa
            a[vec & ~adentro] = CONT                                 # donde el bulto se sale del borde
            img.alpha_composite(Image.fromarray(a, "RGBA"))
            if mech:
                Lm = capa()
                pts = [(13, 6), (12, 6), (13, 7), (12, 8), (13, 8)]
                if mech >= 4:
                    pts += [(12, 7), (11, 6), (10, 5), (11, 7), (10, 7), (9, 7), (11, 8), (10, 9), (9, 10)]
                for (i, j) in pts:
                    P(Lm, x0 + i, y0 + j, PELO_L[1])
                for (i, j) in ((12, 6), (10, 5), (10, 7)):
                    if (i, j) in pts:
                        P(Lm, x0 + i, y0 + j, PELO_L[2])
                for (i, j) in ((13, 8), (10, 9), (9, 10)):
                    if (i, j) in pts:
                        P(Lm, x0 + i, y0 + j, PELO_L[0])
                sello(img, Lm)
        esc.append(render(colch=poner))
    return esc


# ----------------------------------------------------------------------------- los datos
PREFIJO = "cuarto_"


def escondites(base):
    cx, cy = COLCHONETAS[K_BOLSA][:2]
    xa, xb = PUERTA_A
    #  id: (tira+esquina | None, buscar, zona, sale, orden_y)
    return {
        "bolsa": (tira(base, bolsa()), (50, 186), (cx - 24, cy - 9, 48, 20), (70, 188), cy - 8),
        "escritorio": (tira(base, escritorio()), (266, 120), (195, 84, 66, 30), (256, 118), 113),
        "pupitres": (tira(base, pupitres()), (438, 120), (392, 56, 86, 58), (466, 118), 113),
        "ventana": (None, (366, 116), (VENT_A[0] - 4, VENT_A[1] - 4, VENT_A[2] - VENT_A[0] + 9, 58), None, None),
        "rincon": (None, (68, 118), (56, 80, 26, 34), None, None),
        "mochilas": (None, (452, 220), (460, 186, 14, 58), None, None),
        "puerta": (None, (41, 254), (xa - 2, 248, xb - xa + 5, 22), None, None),
    }


def json_escondidas(datos):
    out = {}
    for id_, (pista, buscar, zona, sale, orden) in datos.items():
        if id_ == "puerta":                                          # la salida: no es un escondite
            out[id_] = {"buscar": list(buscar), "zona": list(zona)}
            continue
        d = {"buscar": list(buscar), "zona": list(zona), "sale": list(sale) if sale else None}
        if pista:
            im, esq = pista
            n = N_CUADROS[id_]
            assert im.width % n == 0
            d.update({"pista": f"escondidas/{PREFIJO}{id_}.png", "esquina": list(esq), "cuadros": n,
                      "orden_y": int(orden), "temblar_capa": None})
        else:
            d.update({"pista": None, "esquina": None, "cuadros": 0, "orden_y": None, "temblar_capa": None})
        out[id_] = d
    return out


N_CUADROS = {"bolsa": 10, "escritorio": 9, "pupitres": 9}


def verificar(esc):
    lx, ly, lw, lh = LIM_AULA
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
def preview(base, datos, esc, ruta):
    Z, ZT = 3, 6
    medio = {"bolsa": 5, "escritorio": 3, "pupitres": 4}
    con_p = base.copy()
    for id_, d in esc.items():
        if d.get("pista"):
            im = datos[id_][0][0]
            w = im.width // d["cuadros"]
            k = medio[id_]
            con_p.alpha_composite(im.crop((k * w, 0, (k + 1) * w, im.height)), tuple(d["esquina"]))
    limpio = con_p.resize((W * Z, H * Z), Image.NEAREST)
    marc = limpio.copy()
    dr = ImageDraw.Draw(marc)
    lx, ly, lw, lh = LIM_AULA
    dr.rectangle([lx * Z, ly * Z, (lx + lw) * Z, (ly + lh) * Z], outline=(255, 255, 255, 255))
    for id_, d in esc.items():
        x, y, w, h = d["zona"]
        colz = (255, 60, 200, 255) if d.get("pista") else (0, 220, 255, 255) if id_ == "puerta" else (90, 90, 255, 255)
        dr.rectangle([x * Z, y * Z, (x + w) * Z - 1, (y + h) * Z - 1], outline=colz)
        dr.text((x * Z + 2, y * Z + 2), id_, fill=colz)
        bx, by = d["buscar"]
        dr.ellipse([bx * Z - 4, by * Z - 4, bx * Z + 4, by * Z + 4], fill=(255, 230, 0, 255), outline=(0, 0, 0, 255))
        if d.get("sale"):
            sx, sy = d["sale"]
            dr.rectangle([sx * Z - 3, sy * Z - 3, sx * Z + 3, sy * Z + 3], fill=(0, 230, 120, 255),
                         outline=(0, 0, 0, 255))
    filas = []
    for id_, d in esc.items():
        if not d.get("pista"):
            continue
        im = datos[id_][0][0]
        n = d["cuadros"]
        w = im.width // n
        ex, ey = d["esquina"]
        m = 6
        fila = Image.new("RGBA", ((w + 2 * m + 1) * n, im.height + 2 * m), (40, 40, 48, 255))
        for k in range(n):
            e = base.copy()
            e.alpha_composite(im.crop((k * w, 0, (k + 1) * w, im.height)), (ex, ey))
            fila.paste(e.crop((ex - m, ey - m, ex + w + m, ey + im.height + m)), ((w + 2 * m + 1) * k, 0))
        filas.append((id_, fila.resize((fila.width * ZT, fila.height * ZT), Image.NEAREST)))
    ancho = max([W * Z] + [f.width + 20 for _, f in filas])
    alto = 2 * H * Z + 10 + sum(f.height + 22 for _, f in filas) + 10
    out = Image.new("RGBA", (ancho, alto), (24, 24, 30, 255))
    out.paste(marc, (0, 0))
    out.paste(limpio, (0, H * Z + 10))
    dr = ImageDraw.Draw(out)
    y = 2 * H * Z + 16
    for id_, f in filas:
        dr.text((10, y), f"cuarto_{id_}  ({esc[id_]['cuadros']} cuadros, el 0 vacio)", fill=(255, 255, 255, 255))
        out.paste(f, (10, y + 14))
        y += f.height + 22
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    out.save(ruta)


# ----------------------------------------------------------------------------- main
def main():
    base = Image.open(CHACO / "colegio_aula.png").convert("RGBA")
    assert np.array_equal(np.array(render()), np.array(base)), "la receta no reproduce colegio_aula.png"
    assert np.array_equal(np.array(render(pupitres_fn=pupitres_con(0))), np.array(base)), "pupitres_con(0) != EC.pupitres"
    datos = escondites(base)
    for id_, t in datos.items():
        if t[0]:
            assert t[0][0].width % N_CUADROS[id_] == 0, f"{id_}: N_CUADROS no coincide con la tira"
    esc = json_escondidas(datos)
    verificar(esc)
    SALIDA.mkdir(parents=True, exist_ok=True)
    for id_, t in datos.items():
        if t[0]:
            im, esq = t[0]
            im.save(SALIDA / f"{PREFIJO}{id_}.png")
            n = esc[id_]["cuadros"]
            print(f"  escondidas/{PREFIJO}{id_}.png  {n} cuadros de {im.width // n}x{im.height}  esquina {esq}")
    ruta = CHACO / "posiciones.json"
    pos = json.loads(ruta.read_text())
    pos["escondidas_cuarto"] = esc                                   # sólo esta clave: lo demás queda como está
    ruta.write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    if "--preview" in sys.argv:
        r = sys.argv[sys.argv.index("--preview") + 1]
        preview(base, datos, esc, r)
        print("preview:", r)
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
