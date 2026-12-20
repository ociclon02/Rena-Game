#!/usr/bin/env python3
"""Chaco 2: la tarde y la noche del día de misión en Lote 20.

Genera:
  escenarios/chaco/capas/misa_altar.png        el altar armado bajo la galería (sobre colegio_patio.png)
  escenarios/chaco/capas/misa_focos.png        los focos colgados del alero para la misa
  escenarios/chaco/capas/misa_fila_1..4.png    las filas de sillas y bancos con la gente sentada de espaldas
  escenarios/chaco/mastil_noche.png            el cantero del mástil visto de atrás, al anochecer (480x270)
  escenarios/chaco/senal_rena.png              Rena de frente, de la cintura para arriba (112x128)
  escenarios/chaco/senal_mano.png              su mano derecha, 2 cuadros de 16x16
  escenarios/chaco/senal_chicos.png            4 chicos x 5 poses de la señal de la cruz (40x48 cada uno)
  escenarios/chaco/posiciones.json             se le AGREGAN "misa", "mastil" y "senal" (lo demás no se toca)
  escenarios/chaco/preview_chaco_2.png         todo junto, x2
  personajes/gente/padre/padre_quieto_abajo.png      el cura, 2 cuadros de 24x48
  personajes/jesus/jesus_sentado_espaldas.png        2 cuadros de 24x48
  personajes/jesus/jesus_sentado_mira.png            2 cuadros de 24x48 (la cabeza girada a la izquierda)
  personajes/jesus/jesus_quieto_abajo.png            2 cuadros de 24x48
  personajes/abrazados/mastil_abrazados.png          Rena y Oco sentados de espaldas, 2 cuadros de 48x48

La misa se pinta con la luz normal de la tarde: el atardecer lo pone el juego (tiñe todo) y prende las
luces listadas en "misa.luces". El mástil sí está pintado ya de noche; las estrellas las pone el juego.

Uso:  python3 arte/fuentes/escenario_chaco_2.py
"""
from pathlib import Path
import json
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenario_chaco as CH                                           # noqa: E402
import escenario_colegio as CO                                         # noqa: E402
from escenario_cocina import (                                         # noqa: E402
    c, tn, P, rect, linea, capa, pegar, contornear, hsh, ruido, elipse, mezclar,
    CONT, TIERRA, LADR, CEMENTO, CAL, CELE, SECO, VERDE, PAJA, MADERA, PALO, HIERRO, ROJO, AZUL,
    AMAR, ROSA, BRONCE)
from escenario_colegio import sombrear_capa, recortar, cuadro, componer, COLUMNAS, GAL_Y   # noqa: E402
from gente import PIELES, PELOS, TELAS                                 # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "chaco"
PERS = RAIZ / "personajes"
W, H = 480, 270
TINTA = c("#2e1f1f")                                                   # el contorno de los sprites de personas


def hx(h):
    return c(h)


def tela(nombre):
    """(luz, base, sombra) de una tela de gente.py."""
    return [c(q) for q in TELAS[nombre]]


def pelo(nombre):
    """(luz, base, sombra) de un pelo de gente.py (allá vienen al revés)."""
    s, b, l = PELOS[nombre]
    return [c(l), c(b), c(s)]


def piel(nombre):
    return [c(q) for q in PIELES[nombre]]                              # base, sombra, rubor, boca, ojos


def fila(im, y, x0, txt, pal):
    """Pinta una fila de letras desde (x0, y); '.' no pinta."""
    for i, ch in enumerate(txt):
        if ch != ".":
            P(im, x0 + i, y, pal[ch])


def grilla(im, x0, y0, filas, pal):
    for j, f in enumerate(filas):
        fila(im, y0 + j, x0, f, pal)


def tinta(im):
    return contornear(im, TINTA)


# ============================================================================= GENTE SENTADA, DE ESPALDAS
# Misma convención que oco_chaco_sentado_espaldas.png: cuadro de 24x48, la cola apoya en la fila 37 y los
# pies (que no se ven) en la 47. Los chicos son el mismo dibujo corrido `dk` filas para abajo y más angosto.
CAB_CORTO = ["...hhHHHD...", "..hhHHHHHD..", ".hhHHhHHHHD.", ".hHHHhHHDHD.", ".hHHHHhHDHD.", ".HHHHHHHDDD.",
             ".sHHHHHHDDS.", ".sHHHHHDDDS.", "..DHHHDDDD..", "...DDssDD...", "....SssS...."]
CAB_RAPADO = ["...hHHHHD...", "..hHHHHHHD..", ".hHHHHHHHHD.", ".hHHHHHHHDD.", ".HHHHHHHHDD.", ".HHHHHHHDDD.",
              ".sHHHHHHDDS.", ".ssHHHHDDsS.", "..sssDDssS..", "...ssssSS...", "....SssS...."]
CAB_PELADO = ["...ssssSS...", "..sssssssS..", ".ssssssssSS.", ".ssssssssSS.", ".HsssssssSD.", ".HHssssSSDD.",
              ".sHHHHHHDDS.", ".sHHHHHDDDS.", "..sDHHDDSS..", "...ssssSS...", "....SssS...."]
CAB_RULOS = ["..hhHhHHHD..", ".hHhHHhHDHD.", "hHhHHDHhHDHD", "HhHHhHHDHHDD", "hHDHHhHHDHDD", "HHhHHDHHDHDD",
             ".sHHhHHDHDS.", ".sDHHHDHDDS.", "..DDHHDDDD..", "...DDssDD...", "....SssS...."]
CAB_GORRA = ["...kkKKKQ...", "..kkKKKKKQ..", ".kkKKKKKKKQ.", ".kKKKKKKKQQ.", ".KKKKssKKQQ.", ".HHKKHHKKDD.",
             ".sHHHHHHDDS.", ".sHHHHHDDDS.", "..DHHHDDDD..", "...DDssDD...", "....SssS...."]
CAB_PANUELO = ["...kkKKKQ...", "..kkKKKKKQ..", ".kkKKkKKKKQ.", ".kKKKKKKKQQ.", ".kKKkKKKKQQ.", ".KKKKKKKKQQ.",
               ".KKKKKKKQQQ.", ".QKKKKKKQQQ.", "..QKKkKQQQ..", "...QkKQQQ...", "....QKKQ...."]
DOMO = ["...hhHHHD...", "..hhHHHHHD..", ".hhHHhHHHHD."]
MECHAS = ".hHHHhHHDHD."


def cabeza_espaldas(im, p, dk):
    """La cabeza vista de atrás según el peinado; devuelve nada, pinta en el cuadro de 24x48."""
    hl, hb, hd = pelo(p["pelo"])
    pb, psom = piel(p["piel"])[:2]
    pal = {"h": hl, "H": hb, "D": hd, "s": pb, "S": psom}
    if "gorra" in p:
        k = tela(p["gorra"])
        pal.update({"k": k[0], "K": k[1], "Q": k[2]})
    x0, y0 = 6 + p.get("dx", 0), 9 + dk
    est = p["estilo"]
    if est in ("corto", "rapado", "pelado", "rulos", "gorra", "panuelo"):
        grilla(im, x0, y0, {"corto": CAB_CORTO, "rapado": CAB_RAPADO, "pelado": CAB_PELADO, "rulos": CAB_RULOS,
                            "gorra": CAB_GORRA, "panuelo": CAB_PANUELO}[est], pal)
        if est == "panuelo":                                           # la punta del pañuelo sobre la nuca
            grilla(im, x0, y0 + 11, ["....kKKQ....", ".....KQ....."], pal)
    elif est in ("largo", "medio"):
        n = p.get("largo", 9 if est == "largo" else 3)
        filas_ = DOMO + [MECHAS] * (8 + n) + [".hH.HhH.DH.."]
        grilla(im, x0, y0, filas_, pal)
    elif est == "colita":
        grilla(im, x0, y0, CAB_CORTO, pal)
        g = hx(p.get("gomita", "#e05a7a"))
        n = p.get("largo", 7)
        rect(im, x0 + 5, y0 + 5, x0 + 6, y0 + 5, g)
        for j in range(n):
            ancho_ = 4 if j < n - 3 else 3 if j < n - 1 else 2
            fila(im, y0 + 6 + j, x0 + 4, ("hHHD", "hHD", "HD")[4 - ancho_], pal)
    elif est == "rodete":
        grilla(im, x0, y0 - 3, ["....hHHD....", "...hHHHHD...", "...HHHDDD..."], pal)
        grilla(im, x0, y0, CAB_CORTO, pal)
        grilla(im, x0, y0 + 7, [".ssHHHDDsS.", "..sssDDsS..", "...ssssS..."], pal)
        P(im, x0 + 5, y0, hx(p.get("gomita", "#4a2f2a")))
        P(im, x0 + 6, y0, hx(p.get("gomita", "#4a2f2a")))
    elif est == "trenzas":
        grilla(im, x0, y0, CAB_CORTO[:8] + ["..DHHHDDDD..", "...ssssSS...", "....SssS...."], pal)
        for j in range(1, 6):
            P(im, x0 + 5, y0 + j, hl)                                  # la raya al medio
            P(im, x0 + 6, y0 + j, hd)
        g = hx(p.get("gomita", "#f2c14e"))
        n = p.get("largo", 8)
        for j in range(n):
            a, b = (hl, hb) if j % 2 == 0 else (hb, hd)
            for xx in (x0 + 1, x0 + 9):
                P(im, xx, y0 + 7 + j, a)
                P(im, xx + 1, y0 + 7 + j, b)
        for xx in (x0 + 1, x0 + 9):
            rect(im, xx, y0 + 7 + n, xx + 1, y0 + 7 + n, g)
            P(im, xx + (0 if xx < x0 + 5 else 1), y0 + 8 + n, hb)
    if p.get("vincha"):
        v = hx(p["vincha"])
        for i in range(1, 11):
            P(im, x0 + i, y0 + 3 - (1 if 3 < i < 8 else 0), v)


def espalda(p):
    """Una persona sentada vista de atrás. Cuadro de 24x48 sin contorno."""
    im = capa(24, 48)
    dk = p.get("dk", 0)
    chico = dk >= 5
    pb, psom = piel(p["piel"])[:2]
    tl, tb, ts = tela(p["top"])
    al, ab_, as_ = tela(p.get("abajo", "jean_oscuro"))
    manga = p.get("manga", 5)
    a0, a1 = (6, 17) if chico or p.get("fina") else (5, 18)
    y = 20 + dk
    raya = tela(p["rayas"])[1] if "rayas" in p else None

    def tono(x, r):
        col = tl if x <= a0 + 3 else ts if x >= a1 - 2 else tb
        if raya and (r - y) % 3 == 2:
            col = raya
        return col
    # cadera (apoya en la fila 37)
    for r in range(34, 38):
        for x in range(a0 + (1 if r < 36 else 0), a1 + (0 if r < 36 else 1)):
            col = al if x <= a0 + 2 else as_ if x >= a1 - 2 or r == 37 else ab_
            P(im, x, r, col)
    # hombros, torso y brazos
    for r in range(y, 34):
        k = r - y
        if k == 0:
            xs = range(a0 + 1, a1)
        else:
            xs = range(a0, a1 + 1)
        for x in xs:
            brazo = x <= a0 + 1 or x >= a1 - 1
            hueco = k >= 2 and x in (a0 + 2, a1 - 2)                    # el contorno entre brazo y torso
            if hueco:
                continue
            if brazo and (k >= manga + 1 or manga == 0):
                col = pb if x in (a0, a1 - 1) or (x == a0 + 1 and k < 6) else psom
            else:
                col = tono(x, r)
            P(im, x, r, col)
    if manga == 0:                                                    # musculosa: breteles
        for x in (a0 + 2, a0 + 3, a1 - 3, a1 - 2):
            P(im, x, y, tb if x > 11 else tl)
        for x in range(9, 15):
            P(im, x, y, pb)                                            # la espalda al aire entre los breteles
            if y + 1 < 34:
                P(im, x, y + 1, pb if x < 14 else psom)
    if p.get("estampa"):                                              # un número o dibujo en la espalda
        e = hx(p["estampa"])
        for (dx_, dy_) in ((0, 0), (1, 0), (2, 0), (2, 1), (1, 2), (0, 2), (0, 3), (1, 4), (2, 4)):
            if y + 4 + dy_ < 34:
                P(im, 10 + dx_, y + 4 + dy_, e)
    if p.get("tiras"):                                                # las tiras de una mochilita o un delantal
        e = hx(p["tiras"])
        for r in range(y, min(34, y + 9)):
            P(im, a0 + 3, r, e)
            P(im, a1 - 3, r, e)
    cabeza_espaldas(im, p, dk)
    return im


def silla_plastica(ton=None):
    """Silla de plástico apilable vista de atrás. 24x48, las patas apoyan en la fila 47."""
    b = ton or tn("#b8ad9c", "#d9d0c0", "#f4eee0", "#ffffff")
    im = capa(24, 48)
    rect(im, 7, 24, 16, 24, b[3])
    rect(im, 6, 25, 17, 25, b[2])
    rect(im, 5, 26, 18, 35, b[2])
    rect(im, 5, 26, 5, 35, b[3])
    rect(im, 18, 26, 18, 35, b[1])
    rect(im, 6, 25, 6, 25, b[3])
    for x in (8, 10, 13, 15):                                         # las ranuras del respaldo (se ve a través)
        for y in range(28, 34):
            im.putpixel((x, y), (0, 0, 0, 0))
    rect(im, 4, 35, 19, 36, b[1])                                     # el canto del asiento
    rect(im, 4, 35, 19, 35, b[2])
    for (x, s) in ((3, 1), (20, -1)):                                 # apoyabrazos
        rect(im, min(x, x + s), 30, max(x, x + s), 30, b[3] if s > 0 else b[2])
        rect(im, x, 31, x, 35, b[1])
    for y in range(37, 47):                                           # patas de atrás, abiertas
        d = 1 if y >= 42 else 0
        rect(im, 5 - d, y, 6 - d, y, b[2])
        P(im, 6 - d, y, b[1])
        rect(im, 17 + d, y, 18 + d, y, b[1])
        P(im, 17 + d, y, b[2])
    rect(im, 8, 37, 8, 43, b[0])                                      # patas de adelante, allá lejos
    rect(im, 15, 37, 15, 43, b[0])
    return im


def silla_escuela():
    """Silla de madera de escuela, vista de atrás: dos tablas de respaldo y el asiento."""
    m = MADERA
    im = capa(24, 48)
    rect(im, 6, 25, 17, 27, m[3])
    rect(im, 6, 27, 17, 27, m[2])
    rect(im, 6, 30, 17, 32, m[3])
    rect(im, 6, 32, 17, 32, m[2])
    rect(im, 5, 35, 18, 36, m[2])
    rect(im, 5, 35, 18, 35, m[3])
    for x in (5, 17):
        rect(im, x, 23, x + 1, 46, m[3] if x == 5 else m[2])
        P(im, x + 1, 23, m[2])
        rect(im, x + 1, 37, x + 1, 46, m[1])
    rect(im, 7, 42, 16, 42, m[1])
    rect(im, 8, 37, 8, 43, m[0])
    rect(im, 15, 37, 15, 43, m[0])
    for (x, y) in ((9, 26), (14, 31), (11, 25)):
        P(im, x, y, m[4])
    return im


def banco_largo(L, x0, x1, base):
    """Banco largo de escuela, de tablón, visto de atrás: el tablón queda a la altura de la cola."""
    m = MADERA
    y = base - 10
    rect(L, x0, y + 1, x1, y + 3, m[3])
    rect(L, x0, y + 1, x1, y + 1, m[4])
    rect(L, x0, y + 3, x1, y + 3, m[2])
    for x in range(x0 + 3, x1, 9):
        P(L, x + hsh(x, base, 3) % 4, y + 2, m[2])                    # vetas
    n = max(2, round((x1 - x0) / 46) + 1)
    for i in range(n):
        x = round(x0 + 5 + (x1 - x0 - 12) * i / (n - 1))
        rect(L, x, y + 4, x + 2, base, m[2])
        rect(L, x, y + 4, x, base, m[3])
        rect(L, x + 2, y + 4, x + 2, base, m[1])
    rect(L, x0 + 6, y + 7, x1 - 6, y + 7, m[1])                       # el travesaño


PLAST = {
    "blanca": None,
    "verde": tn("#3c6240", "#4c7a50", "#6c9a68", "#94b88c"),
    "bordo": tn("#6a2630", "#8c3640", "#ac4a50", "#c87068"),
    "azul": tn("#2f4f8a", "#3e62a0", "#5a80bc", "#86a8d8"),
    "crema": tn("#a89468", "#c8b484", "#e6d6a8", "#f6ecc8"),
}


def per(piel_, pelo_, estilo, top, **kw):
    d = {"piel": piel_, "pelo": pelo_, "estilo": estilo, "top": top}
    d.update(kw)
    return d


# ============================================================================= LA MISA
FILAS_Y = [184, 206, 228, 250]                                         # la base (patas) de cada fila
SILLA_RENA = (224, 206)
SILLA_OCO = (366, 250)
ALTAR = (240, 150)
PADRE = (240, 138)
FOCOS = [(70, 66), (158, 66), (246, 66), (334, 66), (422, 66)]
VELAS = [(220, 116), (260, 116)]

# Cada asiento: (x, mueble, persona). mueble: "banco" o el color de la silla de plástico o "escuela".
# Los misioneros (de Buenos Aires) son de piel clara; los vecinos y los chicos, mezclados.
GENTE = [
    # ---- fila 1: los chicos de la colonia adelante, en el banco largo, con una misionera
    [(124, "banco", per("morena", "negro", "corto", "rojo", dk=7)),
     (139, "banco", per("triguena", "negro", "trenzas", "amarillo", dk=8, manga=3, gomita="#e05a7a")),
     (155, "banco", per("clara", "castano", "largo", "verde_claro", manga=0, abajo="beige")),
     (171, "banco", per("morena", "negro", "rapado", "celeste", dk=9, dx=1)),
     (186, "banco", per("triguena", "castano_oscuro", "corto", "naranja", dk=6, rayas="blanco", abajo="azul")),
     (201, "banco", per("morena", "negro", "colita", "rosa", dk=8, largo=6, gomita="#f2c14e", dx=-1)),
     (217, "banco", per("clara", "castano_claro", "rulos", "verde", dk=7, abajo="beige")),
     (256, "blanca", per("clara", "castano_oscuro", "corto", "blanco")),
     (273, "blanca", per("clara", "rubio", "colita", "celeste", manga=3, fina=True)),
     (290, "escuela", per("morena", "gris", "panuelo", "beige", gorra="violeta", fina=True)),
     (307, "verde", per("triguena", "gris", "pelado", "celeste", manga=12)),
     (324, "blanca", per("triguena", "negro", "rodete", "bordo", fina=True, gomita="#f2c14e")),
     (341, "blanca", per("morena", "negro", "corto", "amarillo", dk=8, dx=1)),
     (358, "crema", per("morena", "negro", "largo", "naranja", manga=0, fina=True, largo=7))],
    # ---- fila 2: la silla vacía de Rena, sobre el pasillo
    [(122, "escuela", per("triguena", "gris", "corto", "beige", manga=12)),
     (139, "blanca", per("morena", "negro", "rodete", "verde", fina=True)),
     (156, "blanca", per("triguena", "negro", "trenzas", "blanco", dk=7, largo=7)),
     (173, "bordo", per("clara", "castano", "corto", "mostaza")),
     (190, "blanca", per("clara", "castano_claro", "largo", "rosa", manga=0, fina=True, largo=6)),
     (207, "blanca", per("clara", "negro", "rulos", "violeta", fina=True, manga=3)),
     (224, "blanca", None),
     (258, "banco", per("clara", "castano_oscuro", "rapado", "verde")),
     (275, "banco", per("clara", "castano", "medio", "amarillo", fina=True, manga=3, abajo="jean_oscuro")),
     (292, "banco", per("morena", "negro", "rapado", "celeste", dk=8, rayas="blanco", estampa="#2e1f1f", abajo="negro")),
     (309, "banco", per("triguena", "negro", "colita", "bordo", fina=True, largo=9, abajo="beige", gomita="#fff8e8")),
     (327, "banco", per("morena", "castano_oscuro", "corto", "blanco", abajo="marron")),
     (345, "banco", per("clara", "castano", "corto", "naranja", dk=6, dx=-1, abajo="azul"))],
    # ---- fila 3
    [(124, "banco", per("morena", "negro", "corto", "celeste", manga=12, abajo="marron")),
     (140, "banco", per("triguena", "negro", "largo", "bordo", fina=True, largo=5, abajo="negro")),
     (156, "banco", per("morena", "negro", "colita", "amarillo", dk=9, largo=5, gomita="#e05a7a")),
     (172, "banco", per("triguena", "negro", "corto", "rojo", dk=7, rayas="negro", abajo="azul")),
     (188, "banco", per("clara", "rubio", "largo", "blanco", manga=0, fina=True, largo=8, abajo="jean_oscuro")),
     (204, "banco", per("clara", "castano_oscuro", "corto", "azul", abajo="beige")),
     (220, "banco", per("morena", "negro", "rapado", "verde_claro", dk=10, abajo="azul")),   # chiquito: deja ver a Rena
     (256, "blanca", per("triguena", "gris", "rodete", "violeta", fina=True)),
     (273, "blanca", per("morena", "blanco", "pelado", "beige", manga=12)),
     (290, "verde", per("clara", "castano_claro", "corto", "rojo")),
     (307, "blanca", per("clara", "negro", "largo", "mostaza", fina=True, manga=3, largo=7, vincha="#e05a7a")),
     (324, "blanca", per("morena", "negro", "corto", "verde", dk=6)),
     (341, "escuela", per("triguena", "negro", "medio", "rosa", fina=True, largo=2)),
     (358, "blanca", per("morena", "negro", "corto", "beige"))],
    # ---- fila 4: la de atrás; Oco, solo, en la punta
    [(122, "blanca", per("morena", "gris", "corto", "blanco", manga=12)),
     (139, "blanca", per("triguena", "negro", "gorra", "naranja", dk=8, gorra="rojo")),
     (156, "crema", per("triguena", "castano_oscuro", "rodete", "celeste", fina=True, manga=0)),
     (173, "blanca", per("clara", "castano", "rulos", "verde")),
     (190, "blanca", per("clara", "castano_oscuro", "largo", "amarillo", fina=True, manga=0, largo=9)),
     (207, "azul", per("morena", "negro", "trenzas", "rosa", dk=6, largo=9, gomita="#fff8e8")),
     (224, "blanca", per("triguena", "negro", "corto", "bordo")),
     (256, "blanca", per("clara", "rubio", "corto", "celeste")),
     (273, "blanca", per("morena", "negro", "largo", "violeta", fina=True, manga=3, largo=4)),
     (290, "bordo", "mirón"),
     (307, "blanca", per("triguena", "gris", "panuelo", "verde_claro", gorra="mostaza", fina=True)),
     (366, "blanca", None)],
]
BANCOS = [[(115, 226)], [(249, 354)], [(115, 229)], []]


def miron(base_x, base):
    """El nene que se dio vuelta, arrodillado en la silla, y espía para atrás por arriba del respaldo."""
    src = cuadro(PERS / "gente" / "chico_02" / "chico_02_quieta_abajo.png")
    L = capa(24, 48)
    L.alpha_composite(src.crop((0, 19, 24, 33)), (0, 6))               # cabeza y hombros, ya con su contorno
    return L


def fila_misa(n):
    """Una fila entera: bancos, gente y sillas (el respaldo tapa la espalda de quien se sienta)."""
    base = FILAS_Y[n]
    R = random.Random(60 + n)
    L = capa()
    S = capa()                                                        # sombras en el piso (sin contorno)
    for (x0, x1) in BANCOS[n]:
        for x in range(x0 - 1, x1 + 6):
            for y in range(base - 1, base + 3):
                if (x + y) % 2 == 0 or y == base:
                    P(S, x, y, (120, 80, 70, 90))
    # los bancos van primero: la gente se sienta encima
    B = capa()
    for (x0, x1) in BANCOS[n]:
        banco_largo(B, x0, x1, base)
    L.alpha_composite(contornear(B))
    for (x, mueble, p) in GENTE[n]:
        jy = 0 if mueble == "banco" else R.choice((0, 0, 0, -1))
        esq = (x - 12, base - 47 + jy)
        if mueble != "banco":
            for xx in range(x - 8, x + 10):
                for yy in range(base - 2, base + 2):
                    if (xx + yy) % 2 == 0 or yy == base - 1:
                        P(S, xx, yy + jy, (120, 80, 70, 90))
        if p == "mirón":
            sil = contornear(silla_plastica(PLAST[mueble]))
            L.alpha_composite(sil, esq)
            L.alpha_composite(miron(x, base), esq)
            T = capa(24, 48)                                           # las manitos agarradas del respaldo
            pb, psom = piel("triguena")[:2]
            for xx in (7, 15):
                rect(T, xx, 23, xx + 1, 24, pb)
                P(T, xx + 1, 24, psom)
            L.alpha_composite(tinta(T), esq)
            continue
        if p is not None:
            L.alpha_composite(tinta(espalda(p)), esq)
        if mueble != "banco":
            sil = silla_escuela() if mueble == "escuela" else silla_plastica(PLAST[mueble])
            L.alpha_composite(contornear(sil), esq)
    out = capa()
    out.alpha_composite(S)
    out.alpha_composite(L)
    cositas_fila(out, n, base)
    return recortar(out, base + 1)


def cositas_fila(L, n, base):
    """Lo que la gente dejó en el piso al sentarse."""
    T = capa()
    if n == 0:                                                        # ojotas de un nene que se descalzó
        for (x, col) in ((168, AZUL), (173, AZUL)):
            rect(T, x, base - 1, x + 2, base, col[1])
            P(T, x + 1, base - 1, col[2])
        elipse(T, 208.5, base - 2.5, 2.6, 2.6, c("#f0e8d4"))           # una pelota abajo del banco
        P(T, 208, base - 3, c("#5a4a4a"))
        P(T, 209, base - 2, c("#5a4a4a"))
    if n == 1:                                                        # una mochila apoyada en la pata del banco
        m = tela("rojo")
        rect(T, 300, base - 7, 306, base, m[1])
        rect(T, 300, base - 7, 301, base, m[0])
        rect(T, 306, base - 6, 306, base, m[2])
        rect(T, 302, base - 4, 305, base - 2, m[2])
        rect(T, 302, base - 9, 304, base - 8, m[2])
        P(T, 303, base - 3, AMAR[1])
    if n == 2:                                                        # una botella de agua y un bolso de tela
        rect(T, 349, base - 5, 350, base, c("#bfe0ea"))
        rect(T, 349, base - 6, 350, base - 6, AZUL[1])
        P(T, 349, base - 3, c("#ffffff"))
        b = tela("mostaza")
        rect(T, 236, base - 5, 243, base, b[1])
        rect(T, 236, base - 5, 237, base, b[0])
        rect(T, 243, base - 4, 243, base, b[2])
        linea(T, [(238, base - 6), (239, base - 8), (241, base - 8), (242, base - 6)], b[2])
    if n == 3:                                                        # el termo y el mate, al lado de la silla
        rect(T, 237, base - 8, 239, base, c("#4e6a50"))
        rect(T, 237, base - 8, 237, base, c("#94ac8c"))
        rect(T, 237, base - 10, 239, base - 9, c("#c2c8ba"))
        elipse(T, 244, base - 1.5, 2.2, 2.2, MADERA[2])
        P(T, 243, base - 2, MADERA[4])
        P(T, 245, base - 4, c("#c2c8ba"))
        P(T, 246, base - 5, c("#c2c8ba"))
    L.alpha_composite(contornear(T))


BLANCOS = tn("#cdbfa8", "#e9decb", "#f8f1e2", "#ffffff")              # manteles: sombra -> luz
VERDE_LIT = tn("#3c6240", "#4c7a50", "#6f9a5a", "#94b88c")             # el verde del tiempo ordinario


def llama(L, x, y):
    """La llamita de una vela (punta en y-2)."""
    P(L, x, y, AMAR[2])
    P(L, x, y - 1, c("#fff1c1"))
    P(L, x, y - 2, c("#f2a04e"))


def capa_altar():
    """El altar bajo la galería: mesa con mantel hasta el piso, crucifijo, velas, cáliz, flores; el atril con
    el leccionario; el parlante viejo con su cable y el micrófono; la guitarra apoyada."""
    L = capa()
    S = capa()
    yy = ALTAR[1]
    x0, x1 = 216, 262
    for x in range(x0 - 3, x1 + 5):                                   # sombra en las baldosas
        for y in range(yy - 1, yy + 3):
            if (x + y) % 2 == 0 or y <= yy:
                P(S, x, y, (94, 66, 86, 110))
    # ---- la mesa con el mantel
    T = capa()
    b = BLANCOS
    rect(T, x0, 124, x1, 130, b[2])                                   # la tapa
    rect(T, x0, 124, x1, 124, b[3])
    rect(T, x0 + 6, 126, x1 - 6, 129, b[3])                           # el corporal, apenas más blanco
    rect(T, x0, 131, x1, yy, b[2])                                    # la caída de adelante
    rect(T, x0, 131, x1, 131, b[1])
    rect(T, x0, 131, x0 + 1, yy, b[1])
    rect(T, x1 - 1, 131, x1, yy, b[1])
    rect(T, x1, 133, x1, yy, b[0])
    for k, x in enumerate(range(x0 + 4, x1 - 2, 5)):                  # pliegues de la tela
        alto_ = 6 + hsh(x, 3, 71) % 11
        for y in range(yy - 3 - alto_, yy - 2):
            if hsh(x, y, 5) % 7:
                P(T, x, y, b[1])
        if k % 3 == 0:
            rect(T, x + 1, yy - alto_, x + 1, yy - 4, b[3])
    for x in range(x0, x1 + 1):                                       # la puntilla del ruedo
        P(T, x, yy - 3, b[1] if x % 2 else b[3])
        P(T, x, yy - 2, b[3] if x % 4 < 2 else b[1])
        if x % 4 == 3:
            T.putpixel((x, yy), (0, 0, 0, 0))                          # festón
        P(T, x, yy - 1, b[3])
    v = VERDE_LIT                                                     # el paño verde del frente, con su cruz
    rect(T, 233, 131, 245, 145, v[2])
    rect(T, 233, 131, 234, 145, v[3])
    rect(T, 245, 131, 245, 145, v[1])
    rect(T, 233, 131, 245, 131, v[1])
    rect(T, 239, 134, 239, 142, AMAR[1])
    rect(T, 236, 137, 242, 137, AMAR[1])
    P(T, 239, 137, AMAR[2])
    for x in range(233, 246):
        P(T, x, 146, AMAR[1] if x % 2 else AMAR[0])
        if x % 2:
            P(T, x, 147, AMAR[0])
    L.alpha_composite(contornear(T))
    # ---- lo que hay sobre la mesa
    T = capa()
    for (x, _) in VELAS:                                              # candelabros de bronce y velas
        rect(T, x - 1, 126, x + 2, 126, BRONCE[1])
        rect(T, x, 123, x + 1, 125, BRONCE[1])
        P(T, x, 124, BRONCE[2])
        rect(T, x - 1, 122, x + 2, 122, BRONCE[2])
        rect(T, x, 117, x + 1, 121, b[3])
        rect(T, x + 1, 118, x + 1, 121, b[1])
        P(T, x, 119, b[2])                                             # una gota de cera
    m = MADERA                                                        # el crucifijo de pie
    rect(T, 250, 125, 256, 126, m[1])
    rect(T, 251, 124, 255, 124, m[2])
    rect(T, 252, 106, 254, 123, m[2])
    rect(T, 252, 106, 252, 123, m[3])
    rect(T, 247, 110, 259, 112, m[2])
    rect(T, 247, 110, 259, 110, m[3])
    cr = tn("#d8bd9c", "#f3e6cf")                                     # el Cristo, apenas unos píxeles
    P(T, 253, 109, cr[1])
    rect(T, 250, 111, 256, 111, cr[1])
    rect(T, 253, 112, 253, 117, cr[1])
    P(T, 252, 114, cr[0])
    P(T, 254, 118, cr[0])
    P(T, 253, 108, m[0])
    rect(T, 242, 119, 245, 121, AMAR[1])                              # el cáliz
    rect(T, 242, 119, 242, 121, AMAR[2])
    rect(T, 243, 122, 244, 124, AMAR[1])
    rect(T, 242, 125, 245, 125, AMAR[0])
    P(T, 245, 120, AMAR[0])
    rect(T, 234, 126, 239, 127, AMAR[1])                              # la patena con la hostia
    rect(T, 235, 126, 238, 126, c("#fffaf0"))
    P(T, 234, 126, AMAR[2])
    L.alpha_composite(contornear(T))
    T = capa()                                                        # flores del monte en un frasco de mermelada
    vid = tn("#8fb8c4", "#bfe0ea", "#e8f6f8")
    rect(T, 226, 120, 230, 126, vid[1])
    rect(T, 226, 123, 230, 126, vid[0])
    P(T, 227, 121, vid[2])
    P(T, 227, 124, vid[1])
    rect(T, 226, 119, 230, 119, c("#c8ccd0"))
    L.alpha_composite(contornear(T))
    T = capa()
    for (x, y, col) in ((225, 112, AMAR), (229, 109, ROSA), (232, 113, CAL), (227, 115, ROJO), (231, 116, AMAR),
                        (223, 116, CAL), (228, 105, AMAR)):
        linea(T, [(228, 119), (x, y + 1)], VERDE[1])
    for (x, y, col) in ((225, 112, AMAR), (229, 109, ROSA), (232, 113, CAL), (227, 115, ROJO), (231, 116, AMAR),
                        (223, 116, CAL), (228, 105, AMAR)):
        P(T, x, y, col[2]); P(T, x - 1, y, col[1]); P(T, x + 1, y, col[1]); P(T, x, y - 1, col[1]); P(T, x, y + 1, col[1])
        if col is CAL:
            P(T, x, y, AMAR[1])
    P(T, 224, 118, VERDE[2]); P(T, 232, 118, VERDE[2]); P(T, 230, 112, VERDE[2])
    L.alpha_composite(contornear(T, CH.CONT_V))
    T = capa()                                                        # el micrófono, acostado en la punta de la mesa
    rect(T, 255, 128, 259, 128, HIERRO[1])
    rect(T, 253, 127, 254, 129, c("#a4acac"))
    P(T, 253, 127, c("#eef2ec"))
    L.alpha_composite(contornear(T))
    # ---- el atril con el leccionario
    T = capa()
    ax = 190
    rect(T, ax - 6, 150, ax + 6, 152, m[2])                           # el pie
    rect(T, ax - 6, 150, ax + 6, 150, m[3])
    rect(T, ax - 1, 133, ax + 1, 149, m[2])
    rect(T, ax - 1, 133, ax - 1, 149, m[3])
    rect(T, ax - 8, 121, ax + 8, 132, m[3])                           # el tablero, visto de adelante
    rect(T, ax - 8, 121, ax + 8, 121, m[4])
    rect(T, ax + 8, 122, ax + 8, 132, m[2])
    rect(T, ax - 8, 132, ax + 8, 132, m[2])
    rect(T, ax - 7, 118, ax + 7, 120, ROJO[1])                        # el leccionario abierto: tapas, hojas y la cinta
    rect(T, ax - 6, 118, ax + 6, 119, c("#fffaf0"))
    P(T, ax, 118, c("#e2dac4")); P(T, ax, 119, c("#e2dac4"))
    rect(T, ax - 7, 120, ax + 7, 120, ROJO[0])
    L.alpha_composite(contornear(T))
    T = capa()                                                        # el pañito verde del atril
    rect(T, ax - 5, 122, ax + 5, 139, v[2])
    rect(T, ax - 5, 122, ax - 4, 139, v[3])
    rect(T, ax + 5, 122, ax + 5, 139, v[1])
    rect(T, ax, 126, ax, 134, AMAR[1])
    rect(T, ax - 2, 129, ax + 2, 129, AMAR[1])
    for x in range(ax - 5, ax + 6):
        P(T, x, 140, AMAR[1] if x % 2 else AMAR[0])
    rect(T, ax + 3, 119, ax + 3, 124, AMAR[1])                        # la cinta señaladora cuelga por delante
    P(T, ax + 3, 125, AMAR[0])
    L.alpha_composite(contornear(T))
    # ---- el parlante viejo
    T = capa()
    px0, px1, py0, py1 = 273, 285, 133, 152
    caja = tn("#3a2c2c", "#54403c", "#6e5852", "#8a746a")
    rect(T, px0, py0, px1, py1, caja[1])
    rect(T, px0, py0, px1, py0, caja[3])
    rect(T, px0, py0, px0, py1, caja[2])
    rect(T, px1, py0 + 1, px1, py1, caja[0])
    rect(T, px0 + 2, py0 + 2, px1 - 2, py1 - 2, caja[0])              # la tela de la rejilla
    for y in range(py0 + 2, py1 - 1):
        for x in range(px0 + 2, px1 - 1):
            if (x + y) % 2 == 0:
                P(T, x, y, c("#2e2222"))
    elipse(T, 279.5, 145.5, 4.6, 4.6, caja[2])                        # el cono grande
    elipse(T, 279.5, 145.5, 3.6, 3.6, c("#2e2222"))
    elipse(T, 279.5, 145.5, 1.6, 1.6, caja[1])
    P(T, 278, 144, caja[3])
    elipse(T, 279.5, 137.5, 1.8, 1.8, caja[2])                        # el tweeter
    P(T, 279, 137, c("#2e2222"))
    for (x, y) in ((px0, py0), (px1, py0), (px0, py1), (px1, py1)):   # esquineros de chapa
        P(T, x, y, c("#c2c8ba"))
    P(T, px0 + 2, py0 + 1, ROJO[2])                                   # la lucecita de encendido
    rect(T, px0 + 4, py0 - 2, px1 - 4, py0 - 2, c("#2e2222"))         # la manija
    P(T, px0 + 4, py0 - 1, c("#2e2222")); P(T, px1 - 4, py0 - 1, c("#2e2222"))
    rect(T, px0 + 3, py1 - 1, px0 + 6, py1 - 1, CAL[2])               # una cinta de papel con algo escrito, ilegible
    L.alpha_composite(contornear(T))
    cab = c("#2e2222")                                                # cables: al micrófono y al enchufe de la pared
    pts = [(272, 151), (269, 154), (265, 155), (263, 153), (263, 140), (262, 131), (260, 129)]
    linea(L, pts, cab)
    pts = [(286, 149), (288, 150), (289, 141), (286, 132), (287, 126), (284, 122)]
    linea(L, pts, cab)
    rect(L, 283, 119, 285, 121, CAL[3])
    P(L, 284, 120, cab)
    # ---- la guitarra, apoyada contra el parlante
    T = capa()
    g = tn("#8a4a22", "#b86a30", "#dc9448", "#f0b870")
    elipse(T, 268.5, 147.5, 4.6, 5.2, g[2])
    elipse(T, 268.5, 141.5, 3.6, 3.6, g[2])
    elipse(T, 267.8, 147.0, 3.2, 3.8, g[3])
    for y in range(138, 153):                                         # el filo en sombra
        for x in range(262, 275):
            if T.getpixel((x, y))[3] and (x == 274 or not T.getpixel((min(x + 1, W - 1), y))[3]):
                P(T, x, y, g[1])
    elipse(T, 268.5, 144.5, 1.6, 1.6, c("#3a2420"))                   # la boca
    rect(T, 266, 149, 271, 149, m[0])                                 # el puente
    for i in range(14):                                               # el mango, inclinado hacia el parlante
        x = 268 + round(i * 0.30)
        y = 138 - i
        rect(T, x, y, x + 1, y, m[1])
        if i % 3 == 1:
            P(T, x + 1, y, c("#c2c8ba"))                               # trastes
    rect(T, 271, 121, 274, 124, m[2])                                 # la pala y las clavijas
    P(T, 271, 122, c("#eef2ec")); P(T, 274, 123, c("#eef2ec"))
    linea(T, [(268, 149), (269, 139)], c("#f6ecd0"))                  # las cuerdas
    L.alpha_composite(contornear(T))
    P(L, 266, 152, ROSA[1])                                           # la púa, que se cayó
    out = capa()
    out.alpha_composite(S)
    out.alpha_composite(L)
    im, esq, orden = recortar(out, ALTAR[1] + 3)
    im = sombrear_capa(im, esq)
    for (x, y) in VELAS:                                              # las llamas no se ensombrecen
        llama(im, x - esq[0], y - esq[1])
        llama(im, x + 1 - esq[0], y + 1 - esq[1])
    return im, esq, orden


def capa_focos():
    """Los focos que colgaron del alero para la misa: un cable de punta a punta y cinco lamparitas."""
    L = capa()
    cab = c("#3a2c2c")
    xs = [-10] + [x for (x, _) in FOCOS] + [W + 10]
    for xa, xb in zip(xs, xs[1:]):                                    # el cable, con su panza entre foco y foco
        for x in range(xa, xb + 1):
            t = (x - xa) / (xb - xa)
            P(L, x, round(47 + 3 * 4 * t * (1 - t)), cab)
    T = capa()
    for (x, y) in FOCOS:
        rect(T, x, 47, x, y - 5, cab)
        rect(T, x - 1, y - 4, x + 1, y - 3, c("#54403c"))             # el portalámparas
        rect(T, x - 1, y - 2, x + 1, y + 1, c("#fff1c1"))
        P(T, x, y + 2, c("#fff1c1"))
        P(T, x, y - 1, c("#ffffff")); P(T, x, y, c("#ffffff"))
        P(T, x + 1, y + 1, AMAR[1])
    L.alpha_composite(contornear(T))
    for (x, y) in FOCOS:                                              # un halo tenue (la luz de verdad la pone el juego)
        for dy in range(-6, 8):
            for dx in range(-7, 8):
                d = math.hypot(dx, dy - 0.5)
                if 2.6 < d < 6.5 and (dx + dy) % 2 == 0 and not L.getpixel((x + dx, y + dy))[3]:
                    P(L, x + dx, y + dy, (255, 236, 170, 110 if d < 4.5 else 60))
    return recortar(L, GAL_Y + 1)


# ============================================================================= PERSONAJES DE FRENTE CON TÚNICA
def tunica_frente(dy, tun, manos, cuello, pies, alto_manga=10):
    """Cuerpo de frente con ropa hasta los pies (alba, túnica). 24x48 sin contorno; la cabeza va aparte.
    dy: cuántas filas más bajo que Oco. tun = (luz, base, sombra); manos = (piel, sombra)."""
    im = capa(24, 48)
    l, b, s = tun
    y = 12 + dy
    for r in range(y, 44):
        k = r - y
        if k == 0:
            cols = range(6, 18)
        elif k == 1:
            cols = range(5, 19)
        elif k <= 14:
            cols = [x for x in range(5, 19) if x not in (7, 16)]
        elif k <= 16:
            cols = range(8, 16)
        elif r <= 38:
            cols = range(7, 17)
        else:
            cols = range(6, 18)
        for x in cols:
            col = b
            if x in (5, 8) or (k > 16 and x == min(cols)):
                col = l
            if x in (15, 18) or (k > 16 and x == max(cols)):
                col = s
            if 2 <= k <= 14 and x in (5, 6, 17, 18) and k > alto_manga:
                col = manos[0] if x in (5, 17) else manos[1]
            if r == 43:
                col = s
            P(im, x, r, col)
    for r in range(y + 18, 43):                                       # pliegues de la caída
        if hsh(r, 3, 12) % 9:
            P(im, 11, r, s)
        if r > y + 22 and hsh(r, 5, 12) % 7:
            P(im, 14, r, s)
        if r > y + 25:
            P(im, 9, r, l)
    P(im, 11, y, cuello[0]); P(im, 12, y, cuello[1])
    for x0 in (8, 13):                                                # los pies
        grilla(im, x0, 44, pies, PIES_PAL)
    return im


PIES_PAL = {}


def dos_cuadros(cuerpo, cabeza, y_cabeza, ojos, piel_ojo, corte=42):
    """Arma quieto_abajo: cuadro 1 normal; cuadro 2 el cuerpo baja 1 px y parpadea. Los pies no se mueven."""
    hoja = capa(48, 48)
    for f in (0, 1):
        im = capa(24, 48)
        if f == 0:
            im.alpha_composite(cuerpo)
        else:
            im.alpha_composite(cuerpo.crop((0, corte, 24, 48)), (0, corte))
            im.alpha_composite(cuerpo.crop((0, 0, 24, corte)), (0, 1))
        cab = cabeza.copy()
        if f == 1:
            for (x, y) in ojos:
                cab.putpixel((x, y), piel_ojo)
        im.alpha_composite(cab, (0, y_cabeza + f))
        hoja.alpha_composite(tinta(im), (f * 24, 0))
    return hoja


def padre():
    """El cura joven: alba blanca, estola verde, de frente. Piel clara, pelo castaño oscuro corto."""
    pb, psom, prub, pboca, pojo = piel("clara")
    hl, hb, hd = pelo("castano_oscuro")
    PIES_PAL.clear()
    PIES_PAL.update({"n": c("#453232"), "N": c("#33221f"), "w": c("#5a4444")})
    alba = tn("#ffffff", "#f4eee0", "#d6cbb8")
    cuerpo = tunica_frente(1, alba, (pb, psom), (c("#ffffff"), c("#e9decb")), ["...", "wnN", "nnN"], alto_manga=11)
    v = VERDE_LIT
    y = 13
    for r in range(y, 37):                                            # la estola: dos tiras que bajan del cuello
        for (x, col) in ((9, v[2]), (10, v[1]), (13, v[2]), (14, v[1])):
            P(cuerpo, x, r, col)
    P(cuerpo, 10, y, v[2]); P(cuerpo, 13, y, v[1])
    for x in (9, 13):                                                 # una cruz dorada en cada tira y los flecos
        P(cuerpo, x, 21, AMAR[1]); P(cuerpo, x + 1, 21, AMAR[1])
        P(cuerpo, x, 20, AMAR[2]); P(cuerpo, x, 22, AMAR[1])
        P(cuerpo, x, 37, AMAR[1]); P(cuerpo, x + 1, 37, AMAR[0])
    rect(cuerpo, 8, 26, 15, 26, c("#e9decb"))                         # el cíngulo
    P(cuerpo, 12, 27, c("#d6cbb8")); P(cuerpo, 12, 28, c("#d6cbb8"))
    cab = capa(24, 14)
    pal = {"h": hl, "H": hb, "D": hd, "s": pb, "S": psom, "p": prub, "m": pboca, "E": pojo}
    grilla(cab, 6, 1, ["...hHHHHD...", "..hHHhHHHD..", ".hHHHHhHHHD.", ".HHhssssHHD.", ".HssssssssD.",
                       ".sssEssEssS.", ".sssEssEssS.", ".spssssssps.", ".ssssmmssSS.", "..ssssssSS..",
                       "....SssS...."], pal)
    return dos_cuadros(cuerpo, cab, 1, [(10, 6), (13, 6)], pb)


# ============================================================================= JESÚS
J_PIEL = tn("#e0aa80", "#c08a62")                                      # trigueña cálida: base, sombra
J_PELO = tn("#7a4e36", "#553326", "#3a221c")                           # castaño oscuro: luz, base, sombra
J_BARBA = tn("#5e3a2a", "#4a2c22")
J_TUN = tn("#f6ecd2", "#e6d6b2", "#c4ae86")                            # lino crema
J_MAN = tn("#c48a4c", "#a56f3a", "#7c5030")                            # manto ocre-marrón


def jesus_frente():
    PIES_PAL.clear()
    PIES_PAL.update({"s": J_PIEL[0], "S": J_PIEL[1], "N": c("#6b3e2e"), "n": c("#9c5b3a")})
    cuerpo = tunica_frente(0, J_TUN, J_PIEL, J_PIEL, ["ssS", "nsn", "NNN"], alto_manga=10)
    ml, mb, md = J_MAN
    for r in range(12, 28):                                           # el manto: del hombro (a la derecha de la imagen) a la cadera
        k = r - 12
        for x in range(6, 19):
            if not cuerpo.getpixel((x, r))[3]:
                continue
            brazo = x >= 17
            if brazo and (r <= 19):
                P(cuerpo, x, r, mb if x == 17 else md)
            elif 8 <= x <= 16 and 13.0 - k * 0.62 <= x <= 17.2 - k * 0.62:
                borde_ = x - (13.0 - k * 0.62)
                P(cuerpo, x, r, ml if borde_ < 1 else md if borde_ > 3.2 else mb)
    for x in range(8, 16):                                            # la faja
        P(cuerpo, x, 25, md if x > 13 else mb)
        P(cuerpo, x, 24, mb if x % 3 else ml)
    for r in range(26, 33):                                           # y su punta, que cuelga
        P(cuerpo, 13, r, mb if r < 31 else md)
        if r < 30:
            P(cuerpo, 12, r, ml)
    cab = capa(24, 18)
    pal = {"h": J_PELO[0], "H": J_PELO[1], "D": J_PELO[2], "s": J_PIEL[0], "S": J_PIEL[1], "E": c("#3a2622"),
           "B": J_BARBA[1], "b": J_BARBA[0], "m": c("#a8605a")}
    grilla(cab, 6, 1, ["...hhHHHD...", "..hhHHHHHD..", ".hhHHhHHHHD.", ".hHHssssHHD.", ".hHssssssHD.",
                       ".HssEssEsSD.", ".HssEssEsSD.", ".HbssssssBD.", ".HBbBmmBBBD.", ".hHBBBBBBDD.",
                       ".hH.bBBB.HD.", "hHH......HHD", "hHD......HDD", ".HD......HD."], pal)
    return dos_cuadros(cuerpo, cab, 0, [(10, 6), (13, 6)], J_PIEL[0])


# La cabeza de jesus_sentado_mira: girada a la izquierda de la imagen, casi de perfil. Va desde x=5, fila 9.
J_CAB_MIRA = ["....hHHHHD...", "...hHHHHHHD..", "..hhHHHHHHHD.", ".sshhHHHHHDD.", ".sssshHHHDHD.",
              ".sEEshHHHDHD.", "sssspsHHHDDD.", ".bbmsSHhHDHD.", ".BmbbBHhHDHD.", ".bBBBBHHDHDD.",
              "..bBBSHHHDDD.", "...bB.HHDHDD.", "......hH.HD.."]


def jesus_espaldas(mira=False):
    """Sentado de espaldas en un borde, como oco_chaco_sentado_espaldas: la cola en la fila 37.
    mira=True: el mismo cuerpo, con la cabeza girada a la izquierda (los mira irse)."""
    hl, hb, hd = J_PELO
    tl, tb, ts = J_TUN
    ml, mb, md = J_MAN
    pal = {"h": hl, "H": hb, "D": hd, "t": tl, "T": tb, "U": ts, "m": ml, "M": mb, "N": md,
           "s": J_PIEL[0], "S": J_PIEL[1]}
    arriba = capa(24, 48)
    # hombros, espalda y brazos
    fila(arriba, 20, 6, "mMMTTTTTTTTU", pal)
    fila(arriba, 21, 5, "mmMMTTTTTTTTTU", pal)
    for r in range(22, 34):
        k = r - 22
        fila(arriba, r, 5, ("mM" if k < 6 else "tT") if r < 32 else "sS", pal)
        fila(arriba, r, 17, "TU" if r < 32 else "sS", pal)
        for x in range(8, 16):
            en_manto = -2.6 <= (x - 8) - k * 0.62 <= 1.6
            d = (x - 8) - k * 0.62
            col = (ml if d < -1.4 else md if d > 0.8 else mb) if en_manto else (tl if x == 8 else ts if x == 15 else tb)
            P(arriba, x, r, col)
    for x in range(8, 16):                                            # la faja, a la cintura
        P(arriba, x, 31, md if x > 12 else mb)
    for (x, r) in ((12, 25), (12, 26), (10, 28), (13, 29), (10, 29)):   # arrugas del lino
        if arriba.getpixel((x, r)) == tb:
            P(arriba, x, r, ts)
    # el pelo: ondulado, hasta los hombros
    if mira:
        pal.update({"E": c("#3a2622"), "B": J_BARBA[1], "b": J_BARBA[0], "m": c("#a8605a"), "p": c("#d6927a")})
        grilla(arriba, 5, 9, J_CAB_MIRA, pal)
    else:
        grilla(arriba, 6, 9, ["...hHHHHD...", "..hHHHHHHD..", ".hHHHHHHHHD.", ".hHHhHHHDHD.", ".hHHhHHHDHD.",
                              ".HHhHHHDHDD.", ".HHhHHHDHDD.", ".hHHhHHHDHD.", ".hHHhHHHDHD.", ".HHhHHHDHDD.",
                              ".HhHHHDHHDD.", ".hHHhHHDHDD.", "..hH.HD.HD.."], pal)
    abajo = capa(24, 48)                                              # la túnica sobre el borde
    grilla(abajo, 4, 34, [".tTTTTTTTTTTTU.", ".tTTTTTTTTTTMN.", "tTTTTUTTTTTTMNU", "TUUTUUUTUUUTNUU"][0:4], pal)
    cuadros = []
    for f in (0, 1):
        im = capa(24, 48)
        im.alpha_composite(abajo)
        im.alpha_composite(arriba, (0, f))
        cuadros.append(tinta(im))
    hoja = capa(48, 48)
    hoja.alpha_composite(cuadros[0], (0, 0))
    hoja.alpha_composite(cuadros[1], (24, 0))
    return hoja


# ============================================================================= EL MÁSTIL DE NOCHE
# Vista de frente (no top-down): el cantero en primer plano, el patio, el colegio y el cielo.
M_CX, M_CY, M_RX, M_RY = 236, 197, 130, 9                              # la boca del cantero (elipse de arriba)
M_ALTO = 22                                                            # alto del murito
EDIF = (64, 416)                                                       # el frente del colegio, de punta a punta
EDIF_K = (EDIF[1] - EDIF[0]) / 480.0                                   # escala respecto del patio de día
ALERO_N, PISO_N = 150, 181                                             # canto del techo y cordón de la galería
ASIENTO_Y = 214                                                        # los pies de los sprites sentados
ASIENTO_OCO, ASIENTO_RENA, ASIENTO_JESUS = (286, ASIENTO_Y), (270, ASIENTO_Y), (314, ASIENTO_Y)
ABRAZADOS = (278, ASIENTO_Y)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5


def ex(x):
    """x del patio de día -> x del frente del colegio visto de lejos."""
    return round(EDIF[0] + x * EDIF_K)


def bandas(v, cortes, colores):
    """Imagen RGBA por bandas: v se compara con los cortes (ya viene con su tramado sumado)."""
    pal = np.array(colores, np.uint8)
    return pal[np.digitize(v, cortes)]


def cielo_noche():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    tram = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    n = ruido(W, H, 50, 17) - 0.5
    # el último resplandor queda a la izquierda, detrás del monte: ahí las bandas cálidas suben más
    t = yy + 20 * np.exp(-((xx - 150) / 190.0) ** 2) + n * 12 + tram * 9
    cortes = (30, 54, 76, 96, 112, 124, 133, 140, 146, 152, 159)
    colores = tn("#1a2046", "#1f2650", "#262e5e", "#30386e", "#3e407c", "#514a88", "#6c5690", "#8c6292", "#b0708e",
                 "#d48682", "#eea274", "#f8c688")
    a = bandas(t, cortes, colores)
    img = Image.fromarray(a, "RGBA")
    # nubes finitas de atardecer: lomo violeta, panza encendida
    for (cx_, cy_, rx_, ry_) in ((338, 122, 48, 4.2), (376, 117, 28, 3.0), (300, 128, 24, 2.6), (96, 108, 42, 4.0),
                                 (134, 114, 26, 3.0), (44, 134, 30, 3.2), (196, 131, 32, 2.8), (434, 136, 30, 3.0),
                                 (20, 116, 18, 2.4), (262, 100, 24, 2.2)):
        for y in range(int(cy_ - ry_ - 2), int(cy_ + ry_ + 3)):
            for x in range(int(cx_ - rx_ - 2), int(cx_ + rx_ + 3)):
                ond = 1.2 * math.sin(x / 7.0 + cy_) + (hsh(x // 3, cy_, 5) % 3 - 1) * 0.5
                d = ((x - cx_) / rx_) ** 2 + ((y - cy_ - ond * 0.4) / ry_) ** 2
                if d <= 1:
                    abajo = ((x - cx_) / rx_) ** 2 + ((y + 1.2 - cy_ - ond * 0.4) / ry_) ** 2 > 1
                    calido = math.exp(-((x - 150) / 200.0) ** 2)
                    if abajo:
                        col = c("#f6b47c") if calido > 0.6 and cy_ > 112 else c("#e08a84") if calido > 0.3 else c("#b0708e")
                    else:
                        col = c("#6a5088") if cy_ > 126 else c("#54468a") if cy_ > 110 else c("#454078")
                        if ((x - cx_) / rx_) ** 2 + ((y - 1.4 - cy_ - ond * 0.4) / ry_) ** 2 > 1 and cy_ <= 126:
                            col = c("#3e3c74")                          # el lomo, ya sin luz
                    P(img, x, y, col)
    # la luna finita, recién salida de atrás del resplandor (el filo iluminado mira al sol que se fue)
    lx, ly = 88, 62
    for y in range(ly - 8, ly + 9):
        for x in range(lx - 8, lx + 9):
            d1 = math.hypot(x - lx, y - ly)
            d2 = math.hypot(x - (lx - 2.6), y - (ly - 3.2))
            if d1 <= 6.4 and d2 > 6.2:
                P(img, x, y, c("#fff6d8") if d1 < 5.6 else c("#e6dcc0"))
            elif d1 <= 6.4 and (x + y) % 2 == 0 and d2 > 5.0:
                P(img, x, y, c("#3a4078"))                              # la luz cenicienta, apenas
    for (dx, dy) in ((-11, 2), (10, -6), (4, 11), (-6, -11), (12, 6)):
        P(img, lx + dx, ly + dy, c("#30386e") if ly + dy < 66 else c("#3e407c"))
    # dos murciélagos que salieron a cazar bichos de la luz
    mur = c("#151833")
    for (x, y, alas) in ((332, 102, 0), (386, 106, 1), (166, 96, 1)):
        forma = (["X.....X", "XX.X.XX", ".XXXXX.", "..X.X.."] if alas == 0 else [".XX.XX.", "XXXXXXX", "X..X..X"])
        if x == 166:
            forma = ["X...X", ".XXX.", "..X.."]
        for j, f in enumerate(forma):
            for i, ch in enumerate(f):
                if ch == "X":
                    P(img, x + i, y + j, mur)
    return img


def monte_noche(img):
    """La línea del monte contra el resplandor, un eucalipto, el poste de la calle con su luz."""
    R = random.Random(77)
    osc, med, luz_ = c("#25234a"), c("#2e2a56"), c("#4a3a66")
    n = ruido(W, 8, 9, 3)[0]
    n2 = ruido(W, 8, 3, 4)[0]
    for x in range(W):
        tope = 166 - n[x] * 10 - n2[x] * 4
        for (cx_, r_, alto_) in ((300, 26, 12), (22, 22, 10), (462, 30, 9), (140, 18, 6), (392, 16, 7)):
            if abs(x - cx_) < r_:
                tope -= alto_ * math.sqrt(1 - ((x - cx_) / r_) ** 2)
        tope = int(tope)
        for y in range(tope, PISO_N + 1):
            col = osc if y > tope + 2 or hsh(x, y, 7) % 3 else med
            if y == tope and hsh(x, 1, 9) % 2:
                col = luz_ if x < 260 else med
            P(img, x, y, col)
        if hsh(x, 3, 11) % 9 == 0:
            P(img, x, tope - 1, osc)
    # un eucalipto alto, flaco, a la izquierda
    for y in range(118, 170):
        P(img, 38 + (1 if y < 140 else 0), y, osc)
    for (cx_, cy_, rx_, ry_) in ((39, 122, 5, 6), (35, 131, 5, 5), (43, 134, 5, 5), (38, 142, 6, 5), (44, 147, 4, 4),
                                 (33, 150, 4, 4)):
        for y in range(int(cy_ - ry_), int(cy_ + ry_ + 1)):
            for x in range(int(cx_ - rx_), int(cx_ + rx_ + 1)):
                if ((x - cx_) / rx_) ** 2 + ((y - cy_) / ry_) ** 2 <= 1 and hsh(x, y, 5) % 5:
                    P(img, x, y, osc if hsh(x, y, 6) % 4 else med)
    # el poste de la calle, atrás del colegio, con los cables y la luz de mercurio
    px = 446
    rect(img, px, 112, px + 1, 170, c("#1c1a3a"))
    rect(img, px - 5, 115, px + 6, 115, c("#1c1a3a"))
    for (xa, xb, caida) in ((px - 5, 300, 9), (px + 6, W + 30, 6), (px - 5, 0, 26)):
        for x in range(min(xa, xb), max(xa, xb) + 1):
            if 0 <= x < W:
                t = (x - xa) / (xb - xa)
                y = round(115 + (26 if xb == 300 else 6 if xb > W else 20) * t + caida * 4 * t * (1 - t))
                if (xb != 0 or x % 2) and y < 162:
                    P(img, x, y, c("#1c1a3a"))
    linea(img, [(px, 122), (px - 7, 119)], c("#1c1a3a"))
    rect(img, px - 10, 119, px - 7, 120, c("#1c1a3a"))
    rect(img, px - 10, 121, px - 8, 121, c("#eafff0"))
    for dy in range(-6, 9):
        for dx in range(-8, 9):
            d = math.hypot(dx, dy)
            if 1.5 < d < 7.5 and (dx + dy) % 2 == 0 and dy > -3:
                x, y = px - 9 + dx, 121 + dy
                p_ = img.getpixel((x, y))
                f = 0.42 if d < 4 else 0.2
                img.putpixel((x, y), tuple(round(p_[k] * (1 - f) + (200, 255, 220)[k] * f) for k in range(3)) + (255,))
    # una lucecita de una casa, lejos
    P(img, 18, 170, c("#ffd890")); P(img, 19, 170, c("#ffd890"))
    P(img, 470, 172, c("#ffd890"))


BAHIAS = []                                                            # x de los focos de la galería (se llena abajo)


def colegio_noche(img):
    """El frente del colegio: techo de chapa, galería con los focos prendidos, puertas abiertas con luz."""
    x0, x1 = EDIF
    cols = [ex(x) for x in COLUMNAS]
    focos = [(a + b) // 2 for a, b in zip(cols, cols[1:])]
    BAHIAS[:] = focos
    # el techo
    for y in range(143, ALERO_N):
        k = y - 143
        for x in range(x0 + 3 - k // 2, x1 - 2 + k // 2):
            col = c("#474670") if (x + k // 3) % 4 else c("#5a5682")
            if y == 143:
                col = c("#a07a92") if x < 230 else c("#7c6e98")         # el filo, con lo último del cielo
            if hsh(x // 3, y // 2, 31) % 11 == 0:
                col = c("#5e4660")                                     # óxido
            P(img, x, y, col)
    rect(img, x0 - 1, ALERO_N, x1 + 1, ALERO_N + 1, c("#2a274c"))      # la canaleta
    for x in range(x0, x1, 3):
        P(img, x, ALERO_N, c("#3c3a62"))
    rect(img, ex(330), 144, ex(330) + 1, 145, c("#b8b0c8"))            # la pelota que nadie fue a buscar, sigue ahí
    # la pared del fondo de la galería, alumbrada por los focos
    yy0, yy1 = ALERO_N + 2, 177
    luzp = tn("#7a4c4c", "#a86a4c", "#cc8c50", "#e8ae60", "#f8cf7e", "#ffe9a8")
    zoc = tn("#4c5478", "#647488", "#86988e", "#a8b490")
    for y in range(yy0, yy1 + 1):
        for x in range(x0, x1 + 1):
            I = 0.0
            for fx in focos:
                d = math.hypot((x - fx) / 1.25, (y - 158) * 1.15)
                I += math.exp(-(d / 17.0) ** 2)
            I = min(1.0, I) + BAYER[y % 4, x % 4] * 0.22 + (hsh(x // 5, y // 4, 41) % 5 - 2) * 0.015
            if y <= yy0 + 1:
                I -= 0.35                                              # la sombra del alero
            if y >= 170:
                col = zoc[max(0, min(3, int(I * 3.2 + 0.6)))]
            else:
                col = luzp[max(0, min(5, int(I * 4.6 + 0.9)))]
            if y == 169:
                col = zoc[max(0, min(3, int(I * 3.2)))]
            P(img, x, y, col)
    # manchas de la pared: descascarados, el mural del arco iris, la cartelera
    for (x, y) in ((ex(100), 160), (ex(101), 161), (ex(304), 166), (ex(305), 166), (ex(447), 157), (ex(12), 163),
                   (ex(366), 173), (ex(140), 173)):
        P(img, x, y, c("#a86250")); P(img, x + 1, y, c("#b87458"))
    for k, colr in enumerate((c("#d8706a"), c("#e8b860"), c("#86b08a"), c("#7c98c4"))):
        for x in range(ex(58), ex(92)):
            t = (x - ex(58)) / (ex(92) - ex(58) - 1)
            y = round(164 - 5 * math.sin(t * math.pi)) + k
            if y < 168:
                P(img, x, y, colr)
    rect(img, ex(110), 157, ex(126), 166, c("#7a5a4a"))                # cartelera
    rect(img, ex(110) + 1, 158, ex(126) - 1, 165, c("#b89a6a"))
    for (dx, dy, colr) in ((2, 1, "#f6ecd0"), (6, 2, "#f6ecd0"), (3, 5, "#e8b0a0"), (8, 5, "#f6ecd0")):
        rect(img, ex(110) + dx, 158 + dy, ex(110) + dx + 2, 159 + dy, c(colr))
    # ventanas: la de las mujeres con luz adentro, la otra a oscuras
    for (xa, xb, prendida) in ((ex(208), ex(250), True), (ex(304), ex(350), False), (ex(424), ex(462), False)):
        rect(img, xa - 1, 157, xb + 1, 169, c("#6a4a48"))
        for y in range(158, 169):
            for x in range(xa, xb + 1):
                if prendida:
                    col = c("#ffe9a8") if y % 2 == 0 else c("#c88a4c")
                    if (x - xa) % 6 == 5:
                        col = c("#6a4a48")
                else:
                    col = c("#5a4660") if y % 2 == 0 else c("#463a58")
                    if (x - xa) % 6 == 5:
                        col = c("#3a3050")
                P(img, x, y, col)
    for k in range(ex(300), ex(356), 4):                              # los cartelitos de BIENVENIDOS
        rect(img, k, 154, k + 2, 156, (c("#f0d890"), c("#e8a8a0"), c("#a8c8d8"), c("#f6ecd0"), c("#b8d0a0"))[(k // 4) % 5])
    # las puertas, abiertas de par en par
    for (cx_, nombre) in ((ex(CO.PUERTA_M), "m"), (ex(CO.PUERTA_V), "v")):
        rect(img, cx_ - 6, 156, cx_ + 6, 177, c("#5a3c3c"))            # marco
        for y in range(158, 178):
            for x in range(cx_ - 4, cx_ + 5):
                col = c("#fff3c0") if y < 166 else c("#ffe29a") if y < 173 or (x + y) % 2 else c("#f2c070")
                P(img, x, y, col)
        rect(img, cx_ - 4, 158, cx_ + 4, 158, c("#c89858"))
        hoja_x = cx_ - 6 if nombre == "m" else cx_ + 5                 # la hoja, de canto contra la pared
        rect(img, hoja_x, 158, hoja_x + 1, 177, c("#4a6a54"))
        rect(img, hoja_x, 158, hoja_x, 177, c("#6c8a68"))
        rect(img, cx_ - 7, 152, cx_ + 7, 154, c("#f6ecd0"))            # el cartel de arriba
        for x in range(cx_ - 5, cx_ + 6, 2):
            P(img, x, 153, c("#8a4a5a") if nombre == "m" else c("#4a5a8a"))
        if nombre == "m":                                             # adentro: una cucheta de colchonetas, una mochila colgada
            rect(img, cx_ + 1, 172, cx_ + 4, 174, c("#e89a7a"))
            rect(img, cx_ + 1, 175, cx_ + 4, 177, c("#8ab0c8"))
            rect(img, cx_ + 2, 162, cx_ + 3, 165, c("#d88a4a"))
    # banderines de la guirnalda, contra la luz
    k = 0
    for xa, xb in zip([x0 - 6] + cols, cols + [x1 + 6]):
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            y = round(153 + 3 * 4 * t * (1 - t))
            if x0 <= x <= x1:
                P(img, x, y, c("#5a3c3c"))
                if (x - xa) % 6 == 3:
                    k += 1
                    colr = (c("#e8b860"), c("#8ab0c8"), c("#d8706a"), c("#f6ecd0"), c("#86b08a"), c("#e89ab0"))[k % 6]
                    if hsh(k, 7, 99) % 7:
                        P(img, x, y + 1, colr); P(img, x - 1, y + 1, colr); P(img, x + 1, y + 1, colr)
                        P(img, x, y + 2, colr)
    # el piso de la galería y el cordón
    for x in range(x0, x1 + 1):
        I = sum(math.exp(-((x - fx) / 24.0) ** 2) for fx in focos)
        for y in (178, 179, 180):
            cuad = ((x - x0) // 5 + y) % 2
            col = (c("#e0a070") if cuad else c("#c8805a")) if I > 0.45 else (c("#a8685a") if cuad else c("#8a5454"))
            P(img, x, y, col)
        P(img, x, PISO_N, c("#5a4058") if x % 9 else c("#6e4e60"))
    # el altar, que quedó armado
    ax = ex(240)
    rect(img, ax - 11, 168, ax + 11, 179, c("#f6ecd0"))
    rect(img, ax - 11, 168, ax + 11, 169, c("#fff8e0"))
    rect(img, ax - 11, 178, ax + 11, 179, c("#d8c4a8"))
    rect(img, ax + 10, 170, ax + 11, 179, c("#d8c4a8"))
    rect(img, ax - 3, 170, ax + 3, 176, c("#6f9a5a"))
    P(img, ax, 172, c("#f2c14e")); P(img, ax, 173, c("#f2c14e")); P(img, ax - 1, 172, c("#f2c14e")); P(img, ax + 1, 172, c("#f2c14e"))
    rect(img, ax + 6, 161, ax + 6, 167, c("#6b3e2e")); rect(img, ax + 4, 163, ax + 8, 163, c("#6b3e2e"))
    for dx in (-9, 9):
        rect(img, ax + dx, 165, ax + dx, 167, c("#fff8e0"))
    # el banco largo contra la pared, con cosas apoyadas
    rect(img, ex(74), 173, ex(120), 174, c("#7a4a3a"))
    for x in (ex(76), ex(118)):
        rect(img, x, 175, x, 179, c("#5a3a34"))
    rect(img, ex(84), 170, ex(84) + 3, 172, c("#b84a4a"))
    # los focos: una lamparita por tramo, con sus bichos
    for fx in focos:
        rect(img, fx, ALERO_N + 2, fx, 155, c("#3a2c3c"))
        rect(img, fx - 1, 156, fx + 1, 158, c("#fffbe6"))
        P(img, fx, 159, c("#fffbe6"))
        for (dx, dy) in ((-3, 0), (3, 1), (0, 3), (-2, -2), (2, -2), (-2, 3), (2, 3)):
            P(img, fx + dx, 157 + dy, c("#fff3c0"))
        for k in range(4):
            dx, dy = hsh(fx, k, 5) % 13 - 6, hsh(fx, k, 6) % 9 - 4
            if abs(dx) > 2 or abs(dy) > 2:
                P(img, fx + dx, 158 + dy, c("#fffbe6") if k % 2 else c("#7a4c4c"))
    # las columnas, a contraluz
    for x in cols:
        rect(img, x, ALERO_N + 2, x + 1, 180, c("#8a7890"))
        rect(img, x, ALERO_N + 2, x, 180, c("#b09aa0"))
        rect(img, x, 171, x + 1, 180, c("#56608a"))
        rect(img, x - 1, ALERO_N + 2, x + 2, ALERO_N + 2, c("#6a5a7a"))
        rect(img, x - 1, 180, x + 2, 181, c("#6a5a7a"))
    # los tapiales a los costados, ya en penumbra, y el portón
    for (xa, xb) in ((0, x0 - 1), (x1 + 1, W - 1)):
        for y in range(166, PISO_N + 1):
            for x in range(xa, xb + 1):
                col = c("#4c4470") if (hsh(x // 6, y // 3, 3) % 5) else c("#585080")
                if y == 166:
                    col = c("#7a6a90")
                if (y - 166) % 4 == 3 and (x + (y // 4) * 3) % 7:
                    col = c("#423a64")
                P(img, x, y, col)
    rect(img, 22, 163, 23, PISO_N, c("#3a3258")); rect(img, 44, 163, 45, PISO_N, c("#3a3258"))
    for x in range(24, 44):
        for y in range(167, PISO_N + 1):
            P(img, x, y, c("#2e2a56") if x % 3 else c("#544a78"))       # las rejas del portón


def figura_lejos(img, x, yb, alto_=18, pose="parada", ropa="#3a2a50", espejo=False, borde_luz=True, pelo_l=False):
    """Una personita lejana a contraluz. (x, yb) = entre los pies."""
    osc = c("#2a2148")
    rp = c(ropa)
    luz_ = c("#f2b070")
    s = -1 if espejo else 1
    yc = yb - alto_ + 1
    T = []                                                            # (x, y, color)
    for dy in range(3):                                               # cabeza
        for dx in (-1, 0, 1):
            T.append((x + dx, yc + dy, osc))
    if pelo_l:
        T += [(x - 1, yc + 3, osc), (x + 1, yc + 3, osc), (x - 2, yc + 2, osc), (x + 2, yc + 2, osc)]
    torso = max(5, alto_ * 6 // 18)
    y_t = yc + 3
    if pose == "agachada":
        for dy in range(torso - 1):
            for dx in range(-1, 3):
                T.append((x + (dx + dy // 2) * s, y_t + 2 + dy, rp))
        T = [(a + 2 * s, b + 3, col) if col == osc else (a, b, col) for (a, b, col) in T]
        T += [(x + 4 * s, y_t + 5, osc), (x + 5 * s, y_t + 6, osc), (x + 5 * s, y_t + 7, osc)]
        y_p = y_t + torso + 1
    else:
        for dy in range(torso):
            for dx in (-2, -1, 0, 1):
                T.append((x + dx + (0 if s > 0 else 1), y_t + dy, rp))
        y_p = y_t + torso
        if pose == "parada":
            T += [(x - 3, y_t + k, osc) for k in range(1, torso - 1)] + [(x + 2, y_t + k, osc) for k in range(1, torso - 1)]
        elif pose == "lleva":                                         # carga algo adelante
            T += [(x + 2 * s, y_t + 2, osc), (x + 3 * s, y_t + 2, osc), (x + 3 * s, y_t + 3, osc)]
        elif pose == "brazo_arriba":
            T += [(x + 2 * s, y_t, osc), (x + 3 * s, y_t - 1, osc), (x + 3 * s, y_t - 2, osc), (x - 3 * s, y_t + 1, osc),
                  (x - 3 * s, y_t + 2, osc)]
        elif pose == "corre":
            T += [(x + 2 * s, y_t + 1, osc), (x + 3 * s, y_t, osc), (x - 3 * s, y_t + 2, osc), (x - 4 * s, y_t + 3, osc)]
    for y in range(y_p, yb + 1):                                      # piernas
        k = y - y_p
        if pose == "corre":
            T += [(x + (1 + k // 2) * s, y, osc), (x - (1 + k // 2) * s, y - (1 if k > 2 else 0), osc)]
        else:
            T += [(x - 2 + (0 if s > 0 else 1), y, osc), (x - 1 + (0 if s > 0 else 1), y, osc)]
            if pose != "agachada" or True:
                T += [(x + 1 + (0 if s > 0 else -1), y, osc)]
    for (a, b, col) in T:
        P(img, a, b, col)
    if borde_luz:                                                     # el filo que le da la luz de la galería
        P(img, x - 1, yc, luz_); P(img, x, yc, luz_)
        P(img, x - 2 + (0 if s > 0 else 1), y_t, luz_)


def silla_lejos(img, x, yb, de_frente=True, apiladas=1):
    b, s_ = c("#b8b0cc"), c("#7c789e")
    for k in range(apiladas):
        y = yb - k * 2
        rect(img, x - 2, y - 7, x + 2, y - 3, b)
        rect(img, x - 2, y - 3, x + 2, y - 3, s_)
        P(img, x - 1, y - 5, s_); P(img, x + 1, y - 5, s_)
        P(img, x - 2, y - 7, c("#f2c090")); P(img, x - 1, y - 7, c("#f2c090"))
    rect(img, x - 2, yb - 2, x - 2, yb, s_)
    rect(img, x + 2, yb - 2, x + 2, yb, s_)


def suelo_noche(img):
    """El patio de tierra: tibio donde llega la luz de la galería, azul violáceo de acá."""
    n = ruido(W, H, 22, 91)
    n2 = ruido(W, H, 6, 92)
    frio = tn("#352c4e", "#3e3358", "#483b62", "#54446c", "#624e74")
    tibio = tn("#6e4e6c", "#8a5a66", "#aa6c5e", "#c8885e", "#e2a868")
    cols = [ex(x) for x in COLUMNAS]
    for y in range(PISO_N + 1, H):
        for x in range(W):
            d = y - PISO_N
            I = 0.0
            for fx in BAHIAS:
                ancho_ = 22 + d * 1.6
                I += math.exp(-((x - fx - (x - fx) * 0.0) / ancho_) ** 2) * math.exp(-d / 9.0)
            for cx_ in cols:                                           # las sombras de las columnas, que se abren
                fx = min(BAHIAS, key=lambda q: abs(q - cx_))
                sx = cx_ + (cx_ - fx) * d / 26.0
                if abs(x - sx) < 1.2 + d * 0.12:
                    I *= 0.45
            for px_ in (ex(CO.PUERTA_M), ex(CO.PUERTA_V)):             # la luz de las puertas
                I += 0.5 * math.exp(-((x - px_) / (5 + d * 0.9)) ** 2) * math.exp(-d / 12.0)
            v = n[y, x] * 0.6 + n2[y, x] * 0.4
            I += BAYER[y % 4, x % 4] * 0.2
            if I > 0.16:
                col = tibio[max(0, min(4, int(I * 5.2 - 0.4)))]
            else:
                base = 3.4 - (y - PISO_N) / 30.0 + (v - 0.5) * 3.2 + BAYER[y % 4, x % 4] * 0.9
                base -= 1.2 * max(0, (abs(x - 240) - 170) / 70.0) * (y > 225)   # las esquinas de abajo, más oscuras
                col = frio[max(0, min(4, int(base)))]
            P(img, x, y, col)
    R = random.Random(5)
    for _ in range(150):                                              # piedritas y terrones
        x, y = R.randrange(W), R.randrange(PISO_N + 6, H)
        col = R.choice((c("#2c2544"), c("#6a5880"), c("#2c2544")))
        P(img, x, y, col)
        if R.random() < 0.3:
            P(img, x + 1, y, col)
    for _ in range(34):                                               # matas de pasto seco
        x, y = R.randrange(4, W - 4), R.randrange(PISO_N + 8, H - 1)
        if M_CX - M_RX - 4 < x < M_CX + M_RX + 4 and y < M_CY + M_RY + M_ALTO + 2:
            continue
        mata(img, x, y, R)


def mata(img, x, y, R, alto_=4):
    tonos_ = tn("#4c4668", "#5e5676", "#736880")
    for k in range(R.randint(3, 5)):
        dx = R.randint(-3, 3)
        h_ = R.randint(2, alto_)
        for j in range(h_):
            P(img, x + round(dx * j / max(1, h_)), y - j, tonos_[min(2, j * 3 // max(1, h_))])


def cantero_noche(img):
    """El cantero redondo, de ladrillo pintado a la cal y descascarado, y el mástil pelado."""
    cx_, cy_, rx_, ry_ = M_CX, M_CY, M_RX, M_RY
    n = ruido(W, H, 9, 55)
    n2 = ruido(W, H, 4, 56)
    cal = tn("#6a6690", "#817ea6", "#9895b8", "#b0acca", "#cbc6dc")
    lad = tn("#4e3858", "#684660", "#80546a", "#966474")
    tierra = tn("#2e2646", "#3a2f50", "#463858")
    for y in range(cy_ - ry_ - 1, cy_ + ry_ + M_ALTO + 2):
        for x in range(cx_ - rx_ - 1, cx_ + rx_ + 2):
            e = ((x + 0.5 - cx_) / rx_) ** 2
            if e > 1:
                continue
            raiz = math.sqrt(1 - e)
            yo = cy_ + ry_ * raiz                                      # borde de acá
            yf = cy_ - ry_ * raiz                                      # borde de allá
            ei = ((x + 0.5 - cx_) / (rx_ - 9.0)) ** 2
            adentro = ei < 1 and (cy_ - 1 - (ry_ - 3.2) * math.sqrt(1 - ei)) <= y + 0.5 <= (cy_ - 0.5 + (ry_ - 4.0) * math.sqrt(1 - ei))
            if yf <= y + 0.5 <= yo:
                if adentro:
                    col = tierra[1] if hsh(x, y, 3) % 4 else tierra[0]
                    if n2[y, x] > 0.62:
                        col = tierra[2]
                    if y + 0.5 > cy_ + 1 and ei < 1 and y + 0.5 > (cy_ - 0.5 + (ry_ - 4.0) * math.sqrt(1 - ei)) - 1.6:
                        col = tierra[0]                                # sombra del murito de acá
                else:                                                 # la tapa del murito
                    lejos = y + 0.5 < cy_
                    col = cal[3] if not lejos else c("#b8a4b4")        # allá le llega algo de la luz de la galería
                    if n[y, x] > 0.6:
                        col = cal[2] if not lejos else c("#a08ea8")
                    if y + 1.5 > yo:
                        col = cal[4]                                   # el filo
                    if hsh(x // 4, y // 2, 23) % 17 == 0:
                        col = lad[2]
                    ang = math.asin(max(-1, min(1, (x + 0.5 - cx_) / rx_)))
                    if int((ang * rx_) // 13) != int((math.asin(max(-1, min(1, (x - 0.5 - cx_) / rx_))) * rx_) // 13):
                        col = cal[1]                                   # juntas de los ladrillos de la tapa
                P(img, x, y, col)
            elif yo < y + 0.5 <= yo + M_ALTO:
                yrel = y + 0.5 - yo
                hil = int(yrel // 5)
                ang = math.asin(max(-1, min(1, (x + 0.5 - cx_) / rx_))) * rx_
                u = ang + (6 if hil % 2 else 0)
                junta = int(yrel) % 5 == 4 or int(u // 13) != int((u - 1.0 / max(0.25, raiz)) // 13)
                k = 2
                lado = (x - cx_) / rx_
                if lado < -0.45 and n[y, x] > 0.35:
                    k = 3
                if lado > 0.5 or n[y, x] < 0.3:
                    k = 1
                if yrel < 1.5:
                    k = max(0, k - 1)                                  # la sombra del vuelo de la tapa
                col = cal[k]
                if junta:
                    col = cal[max(0, k - 1)]
                pelado = n[y, x] * 0.6 + n2[y, x] * 0.4 + (0.18 if yrel > 14 else 0)
                if pelado > 0.69:                                      # la cal saltada: se ve el ladrillo
                    kb = 2 if hsh(int(u // 13), hil, 9) % 3 else 1
                    col = lad[kb] if not junta else lad[0]
                    if pelado < 0.72:
                        col = cal[max(0, k - 1)]                       # el borde del descascarado
                elif pelado > 0.63 and (x + y) % 2:
                    col = cal[max(0, k - 1)]
                if yrel > M_ALTO - 4 and hsh(x, y, 7) % 3 == 0:
                    col = c("#4a3c62")                                 # tierra salpicada
                if yrel > M_ALTO - 7 and n2[y, x] > 0.7 and hsh(x, y, 2) % 2:
                    col = c("#465a5e")                                 # verdín
                P(img, x, y, col)
    for x in range(cx_ - rx_ + 2, cx_ + rx_ - 1):                      # sombra de contacto en el piso
        e = ((x + 0.5 - cx_) / rx_) ** 2
        yb = int(cy_ + ry_ * math.sqrt(1 - e) + M_ALTO)
        for dy in (1, 2, 3):
            if dy < 3 or x % 2:
                P(img, x, yb + dy, c("#2a2342"))
    # una rajadura que baja en escalera por las juntas
    xr, yr = 322, int(M_CY + M_RY * math.sqrt(1 - ((322 - cx_) / rx_) ** 2)) + 2
    for k in range(15):
        P(img, xr, yr + k, c("#3a3058"))
        if k % 5 == 4:
            xr += 2
            P(img, xr - 1, yr + k, c("#3a3058"))
    # la hormiguita, con su hojita a cuestas, por la tapa
    hx_, hy_ = 174, int(M_CY + M_RY * math.sqrt(1 - ((174 - cx_) / rx_) ** 2)) - 3
    for (dx, dy) in ((0, 0), (1, 0), (2, 0), (3, -1), (0, 1), (2, 1)):
        P(img, hx_ + dx, hy_ + dy, c("#1c1630"))
    P(img, hx_ + 3, hy_ - 2, c("#7a9a6a")); P(img, hx_ + 4, hy_ - 2, c("#7a9a6a")); P(img, hx_ + 4, hy_ - 3, c("#5a7a5a"))
    # las plantas del cantero: malvones medio secos, yuyos
    R = random.Random(12)
    verd = tn("#2c3a4a", "#3a4c54", "#4e6460", "#6a7e6a")
    for (x, y, r_, flor) in ((150, 195, 6, True), (188, 199, 5, False), (212, 193, 4, True), (262, 192, 4, False),
                             (330, 196, 6, True), (298, 192, 3, False), (120, 196, 4, False), (352, 194, 3, False)):
        for k in range(r_ * 5):
            a_ = R.uniform(math.pi, 2 * math.pi)
            d = R.uniform(0, r_)
            xx, yy = x + round(math.cos(a_) * d * 1.3), y + round(math.sin(a_) * d * 0.9)
            P(img, xx, yy, verd[min(3, int(d / r_ * 2 + R.random() * 1.6))] if R.random() < 0.8 else c("#7c7690"))
        for k in range(3):                                            # tallos secos
            dx = R.randint(-r_, r_)
            for j in range(R.randint(r_, r_ + 4)):
                P(img, x + dx + (j // 4) * (1 if dx > 0 else -1), y - j, c("#6c6480") if j % 3 else c("#8a7e8c"))
        if flor:
            for (dx, dy) in ((-2, -r_), (3, -r_ + 1), (0, -r_ - 2)):
                P(img, x + dx, y + dy, c("#b85868")); P(img, x + dx + 1, y + dy, c("#d87880"))
                P(img, x + dx, y + dy + 1, c("#8a4058"))
    for x in (112, 131, 160, 205, 248, 338, 356):                     # pasto seco al pie del murito
        e = ((x + 0.5 - cx_) / rx_) ** 2
        mata(img, x, int(cy_ + ry_ * math.sqrt(1 - e) + M_ALTO + 1), R, 6)
    mastil_noche(img)


def mastil_noche(img):
    """El palo pelado: ya arriaron la bandera. Queda la driza, floja, con el mosquetón, y la roldana arriba."""
    x = M_CX
    ytop, ycup, ybase = 12, 118, 194
    luz_, med, osc = c("#c4bcd4"), c("#8a84ac"), c("#4e4a78")
    cal_l = c("#e0b8a8")                                              # el costado que mira al resplandor
    rect(img, x - 4, ybase - 1, x + 4, ybase + 2, c("#6a6488"))        # el dado de hormigón
    rect(img, x - 4, ybase - 1, x + 4, ybase - 1, c("#8a84a4"))
    rect(img, x + 3, ybase, x + 4, ybase + 2, c("#4a4468"))
    for y in range(ytop, ybase):
        grueso = y >= ycup
        xa, xb = (x - 2, x + 2) if grueso else (x - 1, x + 1)
        for xx in range(xa, xb + 1):
            col = med
            if xx == xa:
                col = cal_l if 120 < y < 186 else luz_
            elif xx == xb:
                col = osc
            elif grueso and xx == xb - 1:
                col = c("#6c6894")
            if hsh(xx, y, 88) % 23 == 0:
                col = c("#6a4660")                                     # óxido bajo la pintura
            P(img, xx, y, col)
        P(img, xa - 1, y, c("#2a2548"))                                # contorno
        P(img, xb + 1, y, c("#2a2548"))
    rect(img, x - 3, ycup - 1, x + 3, ycup + 1, c("#6c6894"))          # la cupla
    rect(img, x - 3, ycup - 1, x + 3, ycup - 1, luz_)
    rect(img, x - 2, 152, x + 2, 154, c("#5c78a8"))                    # la franja celeste
    P(img, x - 2, 152, c("#86a0c4")); P(img, x - 2, 153, c("#86a0c4")); P(img, x - 2, 154, c("#86a0c4"))
    # la roldana y la bocha
    rect(img, x - 2, ytop - 2, x + 3, ytop - 1, c("#2a2548"))
    rect(img, x + 2, ytop, x + 4, ytop + 2, c("#2a2548"))
    P(img, x + 3, ytop + 1, c("#8a84ac"))
    elipse(img, x + 0.5, ytop - 5.5, 3.2, 3.2, c("#2a2548"))
    elipse(img, x + 0.5, ytop - 5.5, 2.2, 2.2, c("#a88a58"))
    P(img, x - 1, ytop - 7, c("#f0d890")); P(img, x, ytop - 7, c("#d8b870"))
    P(img, x + 1, ytop - 4, c("#7a6248"))
    # la driza: baja de la roldana, floja, hasta la cornamusa; el otro ramal cuelga con el mosquetón
    soga, soga_s = c("#b0a4a8"), c("#7a7290")
    for y in range(ytop + 2, 166):
        dx = round(1.4 * math.sin((y - ytop) / 31.0) + 0.3)
        P(img, x + 4 + dx, y, soga if y % 3 else soga_s)
    for y in range(ytop + 3, 104):
        dx = round(2.2 * math.sin((y - ytop) / 24.0))
        P(img, x + 6 + dx, y, soga_s if y % 3 else soga)
    my_ = 104
    mx_ = x + 6 + round(2.2 * math.sin((my_ - ytop) / 24.0))
    rect(img, mx_ - 1, my_, mx_ + 1, my_ + 3, c("#d8d0e0"))            # el mosquetón donde iba la bandera
    P(img, mx_, my_ + 1, c("#2a2548")); P(img, mx_, my_ + 2, c("#2a2548"))
    P(img, mx_ + 1, my_ + 3, c("#8a84ac"))
    rect(img, x + 3, 164, x + 5, 164, c("#2a2548"))                    # la cornamusa, con las vueltas de soga
    rect(img, x + 3, 170, x + 5, 170, c("#2a2548"))
    rect(img, x + 3, 165, x + 4, 169, soga)
    P(img, x + 4, 166, soga_s); P(img, x + 3, 168, soga_s)
    for (dx, dy) in ((5, 171), (6, 172), (6, 173), (6, 174), (5, 175), (4, 174), (4, 173)):   # el sobrante, en un lazo
        P(img, x + dx, dy, soga)


def gente_lejos(img):
    """La ronda del rosario se está armando: sillas en media luna y gente que va y viene."""
    for (x, y, ap) in ((286, 187, 1), (297, 189, 1), (310, 190, 1), (324, 190, 1), (337, 189, 1), (392, 188, 3)):
        silla_lejos(img, x, y, apiladas=ap)
    figura_lejos(img, ex(CO.PUERTA_M), 178, 17, "lleva", "#2a2148", borde_luz=False, pelo_l=True)   # sale del aula
    silla_lejos(img, ex(CO.PUERTA_M) + 5, 176)
    figura_lejos(img, ex(CO.PUERTA_V) + 1, 178, 18, "parada", "#2a2148", borde_luz=False)            # apoyado en la puerta
    figura_lejos(img, 348, 189, 18, "agachada", "#3a2f5c", espejo=True)                              # acomoda una silla
    figura_lejos(img, 376, 187, 19, "lleva", "#40305a")                                              # trae más
    silla_lejos(img, 381, 182)
    figura_lejos(img, 271, 187, 17, "brazo_arriba", "#4a3460", pelo_l=True)                          # "¡acá, acá!"
    figura_lejos(img, 141, 186, 12, "corre", "#4a3460")                                              # dos chicos que no se fueron
    figura_lejos(img, 154, 188, 11, "corre", "#3a2f5c")
    figura_lejos(img, 108, 180, 18, "parada", "#5a3a50")                                             # charlando en la galería
    figura_lejos(img, 116, 180, 16, "parada", "#6a4a50", pelo_l=True)
    # una guitarra apoyada en una silla de la ronda
    for (dx, dy) in ((0, 0), (1, 0), (0, -1), (1, -1), (1, -2), (2, -3), (2, -4), (3, -5)):
        P(img, 313 + dx, 189 + dy, c("#8a5a50") if dy > -2 else c("#3a2a48"))


def primer_plano(img):
    """Lo que queda de este lado: pastos altos en las puntas, a contraluz, y la pelota que quedó tirada."""
    R = random.Random(31)
    osc, med = c("#221c3a"), c("#2e2646")
    for (x0, x1, alto_) in ((0, 58, 20), (420, 480, 24), (70, 96, 8), (396, 416, 9)):
        for x in range(x0, x1, 2):
            cerca = 1 - min(abs(x - x0), abs(x - x1 + 1)) / max(1, (x1 - x0) / 2)
            h_ = int(alto_ * (0.35 + 0.65 * (1 - cerca) ) * R.uniform(0.6, 1.0)) if alto_ > 10 else R.randint(3, alto_)
            if alto_ > 10:
                h_ = int(alto_ * R.uniform(0.35, 1.0) * (1.0 if (x < 40 or x > 440) else 0.6))
            incl = R.uniform(-0.35, 0.35)
            for j in range(h_):
                P(img, x + round(incl * j + 0.012 * j * j * (1 if incl > 0 else -1)), H - 1 - j, osc if j < h_ - 3 else med)
            if R.random() < 0.25 and alto_ > 10:                      # una espiga
                xx = x + round(incl * h_)
                for k in range(3):
                    P(img, xx, H - 1 - h_ - k, med); P(img, xx + 1, H - h_ - k, med)
    x, y = 132, 252                                                   # la pelota
    elipse(img, x + 0.5, y + 0.5, 3.6, 3.6, c("#2a2342"))
    elipse(img, x + 0.5, y + 0.5, 2.6, 2.6, c("#8e88ac"))
    P(img, x - 1, y - 1, c("#b8b0cc")); P(img, x, y - 2, c("#b8b0cc"))
    P(img, x + 1, y + 1, c("#5a5480")); P(img, x + 2, y, c("#5a5480")); P(img, x, y + 2, c("#5a5480"))
    for dx in range(-3, 6):
        if dx % 2:
            P(img, x + dx, y + 4, c("#2a2342"))
    # las huellas de la mancha de la tarde: la tierra removida
    for (hx_, hy_) in ((196, 246), (210, 251), (226, 244), (248, 256), (176, 258), (300, 249), (330, 258), (360, 246)):
        P(img, hx_, hy_, c("#2c2544")); P(img, hx_ + 1, hy_, c("#2c2544")); P(img, hx_ + 2, hy_ + 1, c("#2c2544"))
        P(img, hx_ + 1, hy_ - 1, c("#5a4a70"))


def mastil_escena():
    img = cielo_noche()
    monte_noche(img)
    colegio_noche(img)
    suelo_noche(img)
    gente_lejos(img)
    cantero_noche(img)
    primer_plano(img)
    return img


# ============================================================================= LOS DOS ABRAZADOS
def abrazados():
    """Rena y Oco sentados de espaldas en el cantero: ella apoyada en el hombro de él, el brazo de él
    alrededor de ella. Se arma con los píxeles de sus sprites sentados de espaldas (misma escala y colores).
    2 cuadros de 48x48; la cola en la fila 37 como en los sprites sueltos."""
    oco = cuadro(PERS / "oco_chaco" / "oco_chaco_sentado_espaldas.png")
    rena = cuadro(PERS / "rena_chaco" / "rena_chaco_sentada_espaldas.png")
    OX, RX = 19, 6                                                     # dónde cae cada cuadro de 24 en el de 48
    im = capa(48, 48)
    # --- Oco, sin el brazo izquierdo (el que la abraza) y sin la cabeza (va al final, apenas inclinada)
    cuerpo = oco.copy()
    for y in range(22, 35):
        for x in range(4, 7):
            cuerpo.putpixel((x, y), (0, 0, 0, 0))
    for y in range(0, 19):
        for x in range(24):
            cuerpo.putpixel((x, y), (0, 0, 0, 0))
    for x in range(9, 15):                                            # el cuello, que quedaba abierto
        cuerpo.putpixel((x, 18), TINTA if x in (9, 14) else oco.getpixel((x, 18)))
    im.alpha_composite(cuerpo, (OX, 0))
    # --- Rena: la cabeza baja 3 filas y todo el torso se vuelca hacia él
    R_ = capa(48, 48)
    for ys in range(9, 39):
        if 16 <= ys <= 18:
            continue                                                   # tres filas de pelo menos: la cabeza se hunde
        yd = ys + 3 if ys < 16 else ys
        corr = 2 if yd <= 19 else 1 if yd <= 26 else 0
        R_.alpha_composite(rena.crop((0, ys, 24, ys + 1)), (RX + corr, yd))
    for x in range(48):                                               # cerrar el contorno donde se corrió una fila
        for y in range(11, 30):
            if R_.getpixel((x, y))[3] == 0:
                vec = [R_.getpixel((x + dx, y + dy)) for (dx, dy) in ((0, 1), (0, -1)) if 0 <= y + dy < 48]
                if any(v[3] and v[:3] != TINTA[:3] for v in vec) and y == 11:
                    R_.putpixel((x, y), TINTA)
    im.alpha_composite(tinta(_sin_tinta(R_)))
    # --- la cabeza de Oco, inclinada hacia ella
    cab = oco.crop((0, 8, 24, 19))
    im.alpha_composite(cab, (OX - 1, 8))
    # --- el brazo de Oco por atrás de la espalda de ella, la mano en su hombro
    B = capa(48, 48)
    rm = tn("#d2cbd2", "#b5adb8", "#8f8696")                           # la remera gris de Oco
    pl = tn("#f6d3b8", "#e8b096")
    for x in range(12, 27):
        y = 22 + round((26 - x) * 0.27)
        manga = x >= 20
        P(B, x, y, rm[0] if manga else pl[0])
        P(B, x, y + 1, rm[1] if manga else pl[0])
        P(B, x, y + 2, rm[2] if manga else pl[1])
    for (x, y) in ((10, 25), (11, 25), (10, 26), (11, 26), (10, 27), (11, 27), (10, 28), (11, 28), (12, 28)):   # la mano
        P(B, x, y, pl[0] if y < 28 else pl[1])
    P(B, 19, 24, TINTA)                                               # el borde de la manga
    P(B, 19, 25, TINTA); P(B, 19, 26, TINTA)
    im.alpha_composite(tinta(B))
    for (x, y) in ((25, 20), (26, 20), (24, 21), (25, 21), (26, 21)):  # el hombro de él, que tapa el arranque del brazo
        im.putpixel((x, y), rm[0] if x < 26 else rm[1])
    hoja = capa(96, 48)
    hoja.alpha_composite(im, (0, 0))
    f2 = capa(48, 48)                                                 # respiración: de la cintura para arriba baja 1 px
    f2.alpha_composite(im.crop((0, 33, 48, 48)), (0, 33))
    f2.alpha_composite(im.crop((0, 0, 48, 33)), (0, 1))
    hoja.alpha_composite(f2, (48, 0))
    return hoja


def _sin_tinta(im):
    """Le saca el contorno a un sprite ya contorneado (para volver a contornearlo después de deformarlo)."""
    a = np.array(im)
    m = (a[:, :, 0] == TINTA[0]) & (a[:, :, 1] == TINTA[1]) & (a[:, :, 2] == TINTA[2])
    a[m] = 0
    return Image.fromarray(a, "RGBA")


# ============================================================================= LA SEÑAL DE LA CRUZ
SENAL_CAJA = (184, 26, 296, 154)                                       # 112x128 recortado del lienzo de trabajo
SENAL_K = 0.72


def senal_rena():
    """Rena de Chaco de frente, de la cintura para arriba: gorra verde, vestido beige sin mangas, rosario
    de madera. Misma cara y mismo pelo que las figuras grandes de la cena (figuras_grandes.py), achicados."""
    import figuras_grandes as FG
    t = FG.T(240, 60, SENAL_K)
    atras, frente = FG.pelo_rena(t, "suelto")
    cuerpo = FG.cuerpo_base(t, "rena")
    # --- el vestido beige, sin mangas
    ves = FG.capa()
    hw = FG.HOMBRO_R
    b, s_, lz = c("#d9bf96"), c("#b99a72"), c("#ecd9b4")
    FG.poli(ves, t.sim([(8, 31), (15, 28), (20, 31), (hw - 12, 58), (hw - 13, 100), (hw - 9, FG.FIN)]), b)
    ves = FG.quitar(ves, FG._mascara(lambda m: FG.poli(m, t.sim([(0, 47), (9, 41), (12, 30), (7, 30)]), FG.OSC)))
    FG.borde(ves, 1, 0, s_, n=2)
    FG.borde(ves, -1, 0, lz, solo=b, n=1)

    def pliegues(tmp):
        for (x_, y0_, y1_) in ((-14, 70, 130), (-5, 84, 132), (7, 76, 134), (16, 92, 130)):
            FG.linea(tmp, [t(x_, y0_), t(x_ + 1, y1_)], s_)
        FG.linea(tmp, [t(-12, 49), t(0, 53), t(12, 49)], s_)             # el borde del escote
    FG.adentro(ves, pliegues)
    ves = FG.contornear(ves)
    # --- el rosario de madera
    ros = FG.capa()
    m1, m2 = c("#9c5b3a"), c("#6b3e2e")
    n = 15
    for i in range(n):
        a = (i - (n - 1) / 2) / ((n - 1) / 2)
        x, y = t(a * 10, 62 - 30 * a * a)
        FG.punto(ros, (x, y), m1 if i % 2 else m2)
    x, y = t(0, 62)
    for dy in range(1, 4):
        FG.punto(ros, (x, y + dy), m2 if dy % 2 else m1)
    FG.rect(ros, (x, y + 4), (x, y + 10), m1)                            # la cruz
    FG.rect(ros, (x - 2, y + 6), (x + 2, y + 6), m1)
    FG.punto(ros, (x, y + 6), c("#c98552"))
    # --- la cabeza y la cara
    cab = FG.contornear(FG.cara(t, "rena"))
    cara = FG.capa()
    for lado in (-1, 1):
        ox, oy = t(10 * lado, 0)
        FG.rect(cara, (ox - 2, oy - 1), (ox + 2, oy + 1), FG.BLANCO_OJO)
        FG.rect(cara, (ox - 1, oy - 1), (ox + 1, oy + 1), FG.IRIS_R)
        FG.rect(cara, (ox, oy - 1), (ox, oy + 1), FG.OSC)
        FG.punto(cara, (ox - 1, oy - 1), FG.BLANCO_OJO)
        FG.rect(cara, (ox - 2, oy - 2), (ox + 2, oy - 2), FG.PEST)
        FG.punto(cara, (ox + 3 * lado, oy - 2), FG.PEST)
        FG.punto(cara, (ox + 3 * lado, oy - 1), FG.PEST)
        FG.rect(cara, (ox - 1, oy + 2), (ox + 1, oy + 2), FG.PIEL2)
        FG.linea(cara, [(ox - 3 * lado, oy - 5), (ox + 1 * lado, oy - 6), (ox + 3 * lado, oy - 5)], FG.CEJA_R)
    x, y = t(0, 14)
    FG.linea(cara, [(x - 4, y - 1), (x - 3, y), (x + 3, y), (x + 4, y - 1)], FG.LAB1)     # sonrisa suave
    FG.rect(cara, (x - 2, y + 1), (x + 2, y + 1), FG.LAB2)
    FG.punto(cara, (x - 5, y - 2), FG.PIEL2)
    FG.punto(cara, (x + 5, y - 2), FG.PIEL2)
    # --- la gorra verde, con el sol amarillo
    gor = FG.capa()
    gl, gb, gd = c("#6f9a5a"), c("#3f6b4a"), c("#2f5240")
    FG.poli(gor, t.sim([(0, -40), (11, -38), (20, -32), (25, -24), (26, -14), (22, -13), (0, -18)]), gb)
    FG.borde(gor, -1, -1, gl, n=2)
    FG.borde(gor, 1, 0, gd, solo=gb, n=2)
    vis = FG.capa()
    FG.poli(vis, t.sim([(0, -21), (12, -20), (21, -17), (23, -14), (14, -10), (0, -9)]), gd)
    FG.borde(vis, 0, 1, c("#25412f"), n=1)
    FG.adentro(vis, lambda tmp: FG.linea(tmp, [t(-20, -17), t(-10, -19), t(0, -20), t(10, -19), t(20, -17)], gb))
    FG.adentro(vis, lambda tmp: FG.linea(tmp, [t(-13, -13), t(0, -14), t(6, -14)], gl))
    x, y = t(0, -29)
    for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        FG.punto(gor, (x + dx, y + dy), c("#f2c14e"))
    for (dx, dy) in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):
        FG.punto(gor, (x + dx, y + dy), c("#f7d97e"))
    FG.punto(gor, (x, y), c("#fff1c1"))
    gor = FG.apilar(FG.contornear(gor), FG.contornear(vis))
    todo = FG.apilar(atras, cuerpo, ves, ros, cab, frente, gor, cara)
    return todo.crop(SENAL_CAJA)


def senal_puntos():
    """Dónde va la mano en cada toque, relativo a la esquina de senal_rena.png."""
    import figuras_grandes as FG
    t = FG.T(240, 60, SENAL_K)
    hw = FG.HOMBRO_R

    def rel(dx, dy):
        x, y = t(dx, dy)
        return [x - SENAL_CAJA[0], y - SENAL_CAJA[1]]
    return {"frente": rel(0, -12), "pecho": rel(0, 70), "hombro_izquierdo": rel(hw - 8, 40),
            "hombro_derecho": rel(-(hw - 8), 40)}


MANO = [["................", "......ss.ss.....", "...ss.ss.ss.ss..", "...ss.ss.ss.ss..", "...ss.ss.ss.sS..",
         "...ss.ss.ss.sS..", "...ss.ss.sS.sS..", ".s.sssssssssSS..", ".ss.ssssssssS...", ".sssssssssssS...",
         "..ssssssssssS...", "...sssssssSS....", "....ssssssS.....", "....sssssS......", "....ssssSS......",
         "................"],
        ["................", "................", "................", ".....ssssss.....", "....ssSsSsSs....",
         "....ssSsSsSS....", "....sssssssS....", "..sssssssssS....", "..ssssssssSS....", "...sssssssS.....",
         "....ssssssS.....", "....sssssS......", "....sssssS......", "....ssssSS......", "....ssssSS......",
         "................"]]


def senal_mano():
    """La mano derecha de Rena (se ve el dorso): abierta / con los dedos juntos, tocando."""
    hoja = capa(32, 16)
    pal = {"s": c("#f6d3b8"), "S": c("#e8b096")}
    for f in (0, 1):
        im = capa(16, 16)
        grilla(im, 0, 0, MANO[f], pal)
        im2 = tinta(im)
        im2.putpixel((6, 15), (0, 0, 0, 0)); im2.putpixel((7, 15), (0, 0, 0, 0))   # la muñeca queda abierta
        hoja.alpha_composite(im2, (f * 16, 0))
    return hoja


# --- los chicos de la colonia, de frente, de la cintura para arriba -------------------------------------------
CHICOS = [
    dict(nombre="nena chiquita", piel="morena", pelo="negro", tipo="colitas", ropa="vestido", top="amarillo",
         hy=26, rx=9.4, ry=8.8, hw=9),
    dict(nombre="nene con gorrita", piel="triguena", pelo="castano_oscuro", tipo="gorra", ropa="rayas", top="azul",
         hy=21, rx=9.4, ry=9.2, hw=10),
    dict(nombre="nena con trenzas", piel="clara", pelo="castano", tipo="trenzas", ropa="lisa", top="rosa",
         hy=18, rx=9.4, ry=9.6, hw=11),
    dict(nombre="nene más grande", piel="morena", pelo="negro", tipo="corto", ropa="camiseta", top="celeste",
         hy=15, rx=9.8, ry=10.2, hw=12),
]


def _brazo(L, pts, ancho_, col, col_s):
    """Un brazo como línea gruesa con el canto de abajo en sombra."""
    d = ImageDraw.Draw(L)
    d.line(pts, fill=col, width=ancho_)
    for (x, y) in pts:
        d.ellipse([x - ancho_ / 2 + 0.5, y - ancho_ / 2 + 0.5, x + ancho_ / 2 - 0.5, y + ancho_ / 2 - 0.5], fill=col)


def chico_senal(sp, pose):
    """Un chico en una de las 5 poses: 0 quieto, 1 frente, 2 pecho, 3 hombro a la izquierda de la imagen,
    4 hombro a la derecha de la imagen. Usan la mano derecha (el brazo que queda a la izquierda de la imagen)."""
    pb, psom, prub, pboca, pojo = piel(sp["piel"])
    hl, hb, hd = pelo(sp["pelo"])
    tl, tb, ts = tela(sp["top"])
    cx, hy, rx, ry, hw = 20, sp["hy"], sp["rx"], sp["ry"], sp["hw"]
    sy = int(hy + ry + 2)                                              # la línea de los hombros
    im = capa(40, 48)
    blanco = c("#fff8e8")
    # ---------- torso
    T_ = capa(40, 48)
    for y in range(sy, 48):
        k = y - sy
        medio = hw - (2 if k == 0 else 1 if k == 1 else 0) - 3
        for x in range(int(cx - medio), int(cx + medio) + 1):
            col = tb
            if x <= cx - medio + 1:
                col = tl
            if x >= cx + medio - 1:
                col = ts
            if sp["ropa"] == "rayas" and k % 4 >= 2:
                col = blanco if col != ts else c("#d8bd9c")
            if sp["ropa"] == "camiseta" and ((x - cx + 40) // 3) % 2 == 0:
                col = blanco if col != ts else c("#d8bd9c")
            P(T_, x, y, col)
    if sp["ropa"] == "vestido":                                       # breteles, canesú con una florcita
        for y in range(sy, sy + 4):
            for x in range(cx - 3, cx + 4):
                if abs(x - cx) <= 3 - (y - sy):
                    P(T_, x, y, pb)
        for x in range(cx - hw + 3, cx + hw - 2):
            if (x + sy) % 3 == 0 and sy + 9 < 48:
                P(T_, x, sy + 9, blanco)
        P(T_, cx + 3, sy + 6, c("#e05a7a")); P(T_, cx + 4, sy + 6, blanco); P(T_, cx + 3, sy + 5, blanco)
    elif sp["ropa"] == "camiseta":                                    # celeste y blanca, cuello en V
        for (dx, dy) in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
            P(T_, cx + dx, sy + dy, tb); P(T_, cx + dx, sy + dy + 1, ts) if dy == 2 else None
        for (dx, dy) in ((-1, 0), (0, 0), (1, 0), (0, 1)):
            P(T_, cx + dx, sy + dy, pb)
        P(T_, cx + 4, sy + 6, c("#f2c14e")); P(T_, cx + 5, sy + 6, c("#f2c14e")); P(T_, cx + 4, sy + 7, c("#f2c14e"))  # el escudito
    else:                                                             # cuello redondo
        for dx in range(-2, 3):
            P(T_, cx + dx, sy, pb)
            P(T_, cx + dx, sy + 1, tl if sp["ropa"] == "lisa" else blanco)
        if sp["ropa"] == "lisa":                                      # un corazoncito estampado
            for (dx, dy) in ((-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
                P(T_, cx + dx, sy + 7 + dy, c("#e05a7a"))
    # cuello
    N_ = capa(40, 48)
    rect(N_, cx - 2, sy - 3, cx + 2, sy, pb)
    rect(N_, cx - 2, sy - 3, cx + 2, sy - 2, psom)
    # ---------- brazos
    ancho_ = 4
    manga = sp["ropa"] != "vestido"

    def brazo_caido(lado):
        B = capa(40, 48)
        x0 = cx + lado * (hw - 1)
        for y in range(sy + 2, 48):
            for dx in range(-1, 2):
                x = x0 + dx + (0 if lado < 0 else 0)
                col = pb if dx * lado < 1 else psom
                if manga and y < sy + 8:
                    col = (tl if lado < 0 else ts) if dx * lado >= 0 else tb
                    if sp["ropa"] == "rayas" and (y - sy) % 4 >= 2:
                        col = blanco
                P(B, x, y, col)
        return B
    capas_b = [brazo_caido(1)]
    S = (cx - hw + 1, sy + 4)
    if pose == 0:
        capas_b.append(brazo_caido(-1))
        mano = None
    else:
        E, Hd = {
            1: ((cx - hw - 4, sy - 3), (cx - 2, int(hy - ry) + 4)),
            2: ((cx - hw - 2, sy + 12), (cx - 1, sy + 7)),
            3: ((cx - hw - 4, sy + 10), (cx - hw + 4, sy + 2)),
            4: ((cx - hw - 1, sy + 13), (cx + hw - 4, sy + 3)),
        }[pose]
        B = capa(40, 48)
        _brazo(B, [S, E], ancho_, pb, psom)
        if manga:
            mx_ = (S[0] * 0.45 + E[0] * 0.55, S[1] * 0.45 + E[1] * 0.55)
            _brazo(B, [S, mx_], ancho_ + 1, tb if sp["ropa"] != "rayas" else tb, ts)
        capas_b.append(B)
        B2 = capa(40, 48)
        _brazo(B2, [E, Hd], ancho_, pb, psom)
        mano = capa(40, 48)
        elipse(mano, Hd[0] + 0.5, Hd[1] + 0.5, 2.9, 2.9, pb)
        P(mano, Hd[0] + 1, Hd[1] + 2, psom); P(mano, Hd[0] + 2, Hd[1] + 1, psom)
        P(mano, Hd[0] - 1, Hd[1] - 1, c("#fde6d2") if sp["piel"] == "clara" else pb)
        capas_b.append(B2)
    # ---------- cabeza
    C_ = capa(40, 48)
    for y in range(int(hy - ry - 1), int(hy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - hy) / ry) ** 2
            if d <= 1:
                d2 = ((x + 2.0 - cx) / rx) ** 2 + ((y + 1.6 - hy) / ry) ** 2
                P(C_, x, y, psom if d2 > 1 else pb)
    for lado in (-1, 1):                                              # orejas
        rect(C_, int(cx + lado * rx) - (1 if lado > 0 else 0), hy, int(cx + lado * rx) + (0 if lado > 0 else 1), hy + 3, pb)
        P(C_, int(cx + lado * rx) + (0 if lado > 0 else 0), hy + 2, psom)
    # la cara
    for lado in (-1, 1):
        ox = cx + lado * 4 - (1 if lado < 0 else 0)
        rect(C_, ox, hy, ox + 1, hy + 2, pojo)
        P(C_, ox, hy, blanco)
        rect(C_, ox - (1 if lado < 0 else 0), hy + 5, ox + (1 if lado > 0 else 0) + 1, hy + 5, prub)
        if sp["tipo"] in ("corto", "trenzas"):
            rect(C_, ox - 1 + (1 if lado > 0 else 0), hy - 3, ox + 1 + (1 if lado > 0 else 0), hy - 3, hd)   # cejas
    P(C_, cx, hy + 3, psom)                                           # nariz
    if sp["tipo"] == "gorra":                                         # sonrisa con el diente que le falta
        rect(C_, cx - 2, hy + 6, cx + 2, hy + 7, pboca)
        rect(C_, cx - 2, hy + 6, cx - 1, hy + 6, blanco); P(C_, cx + 2, hy + 6, blanco); P(C_, cx + 1, hy + 6, blanco)
        P(C_, cx - 3, hy + 5, pboca); P(C_, cx + 3, hy + 5, pboca)
    elif sp["tipo"] == "colitas":                                     # boquita chica
        rect(C_, cx - 1, hy + 6, cx + 1, hy + 6, pboca)
        P(C_, cx - 2, hy + 5, pboca); P(C_, cx + 2, hy + 5, pboca)
    else:
        linea(C_, [(cx - 3, hy + 5), (cx - 2, hy + 6), (cx + 2, hy + 6), (cx + 3, hy + 5)], pboca)
    # ---------- pelo
    Hh = capa(40, 48)
    At = capa(40, 48)                                                 # lo que va por detrás de la cabeza
    tope = int(hy - ry)

    def casco(hasta, flequillo=None, extra=0.6):
        for y in range(tope - 2, hasta + 1):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                d = ((x + 0.5 - cx) / (rx + extra)) ** 2 + ((y + 0.5 - hy) / (ry + extra + 0.6)) ** 2
                if d <= 1 and (flequillo is None or flequillo(x, y)):
                    col = hb
                    if x < cx - 2 and y < hy - ry * 0.45:
                        col = hl if (x + y) % 3 == 0 else hb
                    if x > cx + rx * 0.55:
                        col = hd
                    P(Hh, x, y, col)
    if sp["tipo"] == "colitas":
        casco(hy - 2, lambda x, y: y <= hy - 5 or abs(x - cx) > rx - 2.5 or (y <= hy - 3 and (x - cx) % 3 != 0))
        for lado in (-1, 1):                                          # dos colitas paradas, con gomitas
            ccx, ccy = cx + lado * (rx + 0.5), tope + 2.5
            elipse(At, ccx + 0.5, ccy - 1.5, 3.2, 3.6, hb)
            P(At, int(ccx) - 1, int(ccy) - 3, hl)
            P(At, int(ccx + lado * 2), int(ccy) - 4, hd)
            rect(Hh, int(ccx - lado * 2) - (0 if lado > 0 else 1), int(ccy) + 1, int(ccx - lado * 2) + (1 if lado > 0 else 0), int(ccy) + 2, c("#e05a7a"))
    elif sp["tipo"] == "gorra":
        k = tela("rojo")
        for lado in (-1, 1):                                          # el pelo que asoma a los costados
            rect(Hh, int(cx + lado * (rx - 1)) - (1 if lado > 0 else 0), hy - 4, int(cx + lado * (rx - 1)) + (0 if lado > 0 else 1), hy + 1, hb)
            P(Hh, int(cx + lado * (rx - 1)), hy + 2, hd)
        for y in range(tope - 3, hy - 4):                             # la copa
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                d = ((x + 0.5 - cx) / (rx + 1.0)) ** 2 + ((y + 0.5 - hy + 1) / (ry + 2.2)) ** 2
                if d <= 1:
                    P(Hh, x, y, k[0] if x < cx - 3 and y < hy - 8 else k[2] if x > cx + rx * 0.5 else k[1])
        for y in range(hy - 5, hy - 2):                               # la visera, torcida hacia un costado
            for x in range(cx - 8, cx + 14):
                if abs(x - (cx + 3)) <= 10 - (y - (hy - 5)) * 1.5:
                    P(Hh, x, y, k[2] if y > hy - 5 else k[1])
        P(Hh, cx, tope - 3, k[2]); P(Hh, cx + 1, tope - 3, k[2])      # el botón de arriba y las costuras
        for y in range(tope - 2, hy - 5):
            if y % 2:
                P(Hh, cx + 1 + (y - tope) // 5, y, k[2])
    elif sp["tipo"] == "trenzas":
        casco(hy - 3, lambda x, y: y <= hy - 7 or abs(x - cx) > 1.5 + (y - (hy - 7)) * 2.2)   # raya al medio
        for y in range(tope, hy - 4):
            P(Hh, cx, y, hd)
        for lado in (-1, 1):                                          # el pelo tirante a los costados de la cara
            for y in range(hy - 3, hy + 6):
                x = int(cx + lado * (rx - 0.5)) - (1 if lado > 0 else 0)
                rect(Hh, x, y, x + 1, y, hb if lado < 0 else hd)
            bx = int(cx + lado * (rx - 1.5))                           # la trenza, por delante del hombro
            for j, y in enumerate(range(hy + 6, min(47, sy + 15))):
                a_, b_ = (hl, hb) if (j // 2) % 2 == 0 else (hb, hd)
                for dx in (-1, 0, 1):
                    P(Hh, bx + dx + (1 if (j // 2) % 2 and dx == 0 else 0) * 0, y, a_ if dx <= 0 else b_)
                if j % 2 == 1:
                    P(Hh, bx + (1 if (j // 2) % 2 else -1), y, hd)
            yfin = min(47, sy + 15)
            rect(Hh, bx - 2, yfin, bx + 2, yfin + 1, c("#f2c14e"))    # moño
            P(Hh, bx, yfin, c("#c98a2a"))
            rect(Hh, bx - 1, yfin + 2, bx + 1, min(47, yfin + 3), hb)
    else:                                                             # corto, con el jopo despeinado
        casco(hy - 5, lambda x, y: y <= hy - 7 or (x - cx) % 4 != 1 or x < cx - 4)
        for (dx, dy) in ((-4, -1), (-2, -2), (1, -2), (3, -1), (5, -2)):
            P(Hh, cx + dx, tope - 2 + dy + 1, hb)
        for lado in (-1, 1):
            rect(Hh, int(cx + lado * (rx - 0.6)) - (1 if lado > 0 else 0), hy - 5, int(cx + lado * (rx - 0.6)) - (1 if lado > 0 else 0) + 1, hy - 1, hb if lado < 0 else hd)
    # ---------- armado (cada parte con su contorno, como las figuras grandes)
    cont = CONT
    im.alpha_composite(contornear(At, cont))
    im.alpha_composite(contornear(capas_b[0], cont))
    if pose == 0:
        im.alpha_composite(contornear(capas_b[1], cont))
    im.alpha_composite(contornear(T_, cont))
    im.alpha_composite(contornear(N_, cont))
    im.alpha_composite(contornear(C_, cont))
    if pose != 0:
        im.alpha_composite(contornear(capas_b[1], cont))
    im.alpha_composite(contornear(Hh, cont))
    if pose != 0:
        im.alpha_composite(contornear(capas_b[2], cont))
        im.alpha_composite(contornear(mano, cont))
    return im


def senal_chicos():
    hoja = capa(200, 192)
    for f, sp in enumerate(CHICOS):
        for col in range(5):
            hoja.alpha_composite(chico_senal(sp, col), (col * 40, f * 48))
    return hoja


# ============================================================================= ARMADO
LUCES_MISA = [[x, y, 56, "#ffd9a0"] for (x, y) in FOCOS] + [[x, y - 1, 18, "#ffb85a"] for (x, y) in VELAS]
MARCAS_MISA = {
    "silla_rena": list(SILLA_RENA),
    "silla_oco": list(SILLA_OCO),
    "entrada": [12, 202],
    "altar": list(ALTAR),
    "padre": list(PADRE),
}
LIM_MASTIL = [10, 234, 460, 30]
MARCAS_MASTIL = {
    "entrada": [14, 250],
    "asiento_oco": list(ASIENTO_OCO),
    "asiento_rena": list(ASIENTO_RENA),
    "asiento_jesus": list(ASIENTO_JESUS),
    "abrazados": list(ABRAZADOS),
    "parada_rena": [272, 237],
}
CIELO = [250, 4, 476, 110]                                             # a la derecha del palo, arriba de las nubes
CIELO_IZQ = [4, 4, 224, 98]                                            # a la izquierda (ahí está la luna)
LUNA = [88, 62]
TINTE_NOCHE = "#a49ccc"                                                # con qué teñir los sprites en el mástil


def capas_misa():
    capas = {"misa_altar": capa_altar(), "misa_focos": capa_focos()}
    for i in range(4):
        capas[f"misa_fila_{i + 1}"] = fila_misa(i)
    return capas


def tenir(im, col):
    a = np.array(im).astype(float)
    a[:, :, :3] *= np.array(col[:3]) / 255.0
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def preview(capas, mastil, pa, jf, je, ab, s_rena, s_mano, s_chicos, puntos):
    # --- la misa, con un atardecer aproximado y las luces prendidas
    pat = Image.open(SALIDA / "colegio_patio.png").convert("RGBA")
    pos = json.loads((SALIDA / "posiciones.json").read_text())["patio"]["capas"]
    todas = {n: (Image.open(SALIDA / "capas" / f"{n}.png").convert("RGBA"), tuple(d["esquina"]), d["orden_y"])
             for n, d in pos.items()}
    todas.update(capas)
    rena = cuadro(PERS / "rena_chaco" / "rena_chaco_sentada_espaldas.png")
    oco = cuadro(PERS / "oco_chaco" / "oco_chaco_sentado_espaldas.png")
    extras = [(rena, *SILLA_RENA), (oco, *SILLA_OCO), (pa.crop((0, 0, 24, 48)), *PADRE)]
    misa = componer(pat, todas, extras)
    a = np.array(misa).astype(float)
    a[:, :, :3] *= np.array([0.80, 0.62, 0.72])
    yy, xx = np.mgrid[0:H, 0:W]
    for (x, y, r, col) in LUCES_MISA:
        f = np.clip(1 - np.hypot(xx - x, (yy - y) * 0.8) / (r * 1.5), 0, 1) ** 2
        for k in range(3):
            a[:, :, k] += f * c(col)[k] * 0.42
    misa = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    # --- el mástil, con estrellas de prueba, los dos abrazados y Jesús
    mas = mastil.copy()
    R = random.Random(3)
    for caja in (CIELO, CIELO_IZQ):
        for _ in range(46 if caja is CIELO else 34):
            x, y = R.randint(caja[0], caja[2]), R.randint(caja[1], caja[3])
            P(mas, x, y, R.choice((c("#ffffff"), c("#c9c6e0"), c("#8a87b8"), c("#fff1c1"))))
    t_ = c(TINTE_NOCHE)
    mas.alpha_composite(tenir(ab.crop((0, 0, 48, 48)), t_), (ABRAZADOS[0] - 24, ABRAZADOS[1] - 47))
    mas.alpha_composite(tenir(je.crop((0, 0, 24, 48)), t_), (ASIENTO_JESUS[0] - 12, ASIENTO_JESUS[1] - 47))
    # --- la variante "todavía no la abrazó": los tres sueltos, y Rena parada atrás
    mas2 = mastil.copy()
    for (im, (x, y)) in ((oco, ASIENTO_OCO), (je.crop((0, 0, 24, 48)), ASIENTO_JESUS),
                         (cuadro(PERS / "rena_chaco" / "rena_chaco_quieta_arriba.png"), MARCAS_MASTIL["parada_rena"])):
        mas2.alpha_composite(tenir(im, t_), (x - 12, y - 47))
    # --- el panel de la señal
    pan = Image.new("RGBA", (W, H), c("#f3e6cf"))
    rect(pan, 0, 200, W - 1, H - 1, c("#ecd9b4"))
    pan.alpha_composite(s_rena, (40, 72))
    fx, fy = puntos["frente"]
    pan.alpha_composite(s_mano.crop((16, 0, 32, 16)), (40 + fx - 8, 72 + fy - 10))
    pan.alpha_composite(s_chicos, (180, 6))
    for n, (x, y) in puntos.items():
        P(pan, 40 + x, 72 + y, (255, 0, 255, 255))
    for (spr, caja, xy) in ((pa, (0, 0, 24, 48), (384, 4)), (jf, (0, 0, 24, 48), (432, 4)),
                            (je, (0, 0, 48, 48), (384, 104))):          # los sprites nuevos, al doble
        g = spr.crop(caja)
        pan.alpha_composite(g.resize((g.width * 2, g.height * 2), Image.NEAREST), xy)
    hoja = Image.new("RGBA", (W * 2 + 4, H * 2 + 4), c("#4a2f2a"))
    hoja.alpha_composite(misa, (0, 0))
    hoja.alpha_composite(mas, (W + 4, 0))
    hoja.alpha_composite(pan, (0, H + 4))
    hoja.alpha_composite(mas2, (W + 4, H + 4))
    hoja.alpha_composite(ab.crop((0, 8, 96, 40)).resize((192, 64), Image.NEAREST), (W + 8, H + 8))
    return hoja.resize((hoja.width * 2, hoja.height * 2), Image.NEAREST)


def main():
    (SALIDA / "capas").mkdir(parents=True, exist_ok=True)
    for d in ("gente/padre", "jesus", "abrazados"):
        (PERS / d).mkdir(parents=True, exist_ok=True)
    capas = capas_misa()
    e_misa = {"capas": {}, "marcas": MARCAS_MISA, "luces": LUCES_MISA}
    for n, (im, esquina, orden) in capas.items():
        im.save(SALIDA / "capas" / f"{n}.png")
        e_misa["capas"][n] = {"esquina": [int(esquina[0]), int(esquina[1])], "orden_y": int(orden)}
    mastil = mastil_escena()
    mastil.save(SALIDA / "mastil_noche.png")
    e_mastil = {"capas": {}, "limites": LIM_MASTIL, "marcas": MARCAS_MASTIL, "cielo": CIELO,
                "cielo_izquierda": CIELO_IZQ, "luna": LUNA, "tinte_sprites": TINTE_NOCHE}
    pa, jf, je, ab = padre(), jesus_frente(), jesus_espaldas(), abrazados()
    pa.save(PERS / "gente" / "padre" / "padre_quieto_abajo.png")
    jf.save(PERS / "jesus" / "jesus_quieto_abajo.png")
    je.save(PERS / "jesus" / "jesus_sentado_espaldas.png")
    jesus_espaldas(mira=True).save(PERS / "jesus" / "jesus_sentado_mira.png")
    ab.save(PERS / "abrazados" / "mastil_abrazados.png")
    s_rena, s_mano, s_chicos = senal_rena(), senal_mano(), senal_chicos()
    s_rena.save(SALIDA / "senal_rena.png")
    s_mano.save(SALIDA / "senal_mano.png")
    s_chicos.save(SALIDA / "senal_chicos.png")
    puntos = senal_puntos()
    ruta = SALIDA / "posiciones.json"
    pos = json.loads(ruta.read_text())
    pos["misa"] = e_misa                                              # sólo estas tres claves: lo demás queda como está
    pos["mastil"] = e_mastil
    pos["senal"] = puntos
    ruta.write_text(json.dumps(pos, indent=2, ensure_ascii=False) + "\n")
    preview(capas, mastil, pa, jf, je, ab, s_rena, s_mano, s_chicos, puntos).save(SALIDA / "preview_chaco_2.png")
    for n, (im, esquina, orden) in capas.items():
        print(f"  capas/{n}.png  {im.width}x{im.height}  esquina {esquina}  orden_y {orden}")
    print("  senal:", puntos, s_rena.size, s_mano.size, s_chicos.size)
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
