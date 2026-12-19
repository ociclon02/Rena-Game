#!/usr/bin/env python3
"""Gente genérica -- sprites 24x48 para invitados, estudiantes, mozos, chicos...

Regenera todo con:  python3 arte/fuentes/gente.py

NO son personas reales: es un kit de extras que no tienen que parecerse a
nadie ni robarle protagonismo a Rena y Oco (menos detalle, sin accesorios
firma, nada de pelo cobrizo ni buzo gris).

Misma técnica que rena.py / oco.py: partes en grillas de letras SIN contorno,
que se pegan con corrimientos, y `contornear()` al final. La diferencia es que
acá las letras son ROLES (piel, pelo, prenda de arriba, prenda de abajo...) y
cada persona trae su propia paleta, y que el cuerpo no está dibujado a mano
sino que se arma con funciones según la estatura y la ropa:

    cabeza  = CARA (piel) + una grilla de PELO encima      (dibujadas a mano)
    cuerpo  = torso + brazos + cadera/pollera + piernas    (generados)

Así una ficha de diez renglones (ver ELENCO) alcanza para una persona nueva.
`al_azar(semilla)` arma fichas combinando partes con una semilla fija, por si
hace falta más relleno:  python3 arte/fuentes/gente.py --extra 8

Convenciones de la guía que se respetan: pies en la fila 47, cabeza de 12x11
con contorno (10x10 de dibujo, 10x9 los chicos), ojos de 1x2 en las columnas
10 y 13, hombros de 14 px, torso de 8, brazos de 2, caminata de 4 cuadros
(contacto baja 1 px, paso, contacto, paso) y quieta de 2 con parpadeo.
"""
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duna import cambiar, hoja, ampliar, CREMA, TINTA  # noqa: E402
from oco import contornear, sin_filas  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "personajes" / "gente"
ANCHO, ALTO = 24, 48

# ======================================================================
#  PALETAS  (todas cálidas, de la guía o vecinas)
# ======================================================================
# Roles (letras de las grillas):
#   s S p m E   piel, sombra de piel, rubor, boca, ojos
#   h H D       pelo: luz, base, sombra
#   u t T c     prenda de arriba: luz, base, sombra, detalle (cuello, rayas)
#   l j J       prenda de abajo: luz, base, sombra
#   w W g       calzado: base, sombra, suela
#   n           medias        a A  delantal       y  dorado      z  moño
PIELES = {  # base, sombra, rubor, boca, ojos
    "clara":    ("#f6d3b8", "#e8b096", "#eeb09a", "#c8766c", "#4a2f2a"),
    "triguena": ("#e9bb98", "#d09a78", "#dd9c84", "#b56a5c", "#4a2f2a"),
    "morena":   ("#cf9474", "#b07458", "#bf7a64", "#94544a", "#3a2622"),
    "oscura":   ("#a8704f", "#8a563c", "#9a5e48", "#70402f", "#2e1f1f"),
}
PELOS = {  # sombra, base, luz
    "negro":          ("#33221f", "#46302a", "#5e4238"),
    "castano_oscuro": ("#3f2823", "#5c3729", "#7e4e36"),
    "castano":        ("#6b3e2e", "#8a5636", "#b27a4e"),
    "castano_claro":  ("#8a5a34", "#b5834a", "#d8ad6c"),
    "rubio":          ("#b88a3e", "#e0b85a", "#f7d97e"),
    "gris":           ("#8d7f86", "#b3a6a8", "#d6cbc8"),
    "blanco":         ("#b3a6a8", "#ddd2cc", "#fff8e8"),
}
TELAS = {  # luz, base, sombra
    "rojo":        ("#e07a7a", "#c4545a", "#a8434a"),
    "rosa":        ("#f9d2cc", "#f4b6b0", "#d98a88"),
    "bordo":       ("#a8434a", "#86343c", "#5e2630"),
    "amarillo":    ("#f7d97e", "#f2c14e", "#d49a2e"),
    "mostaza":     ("#e8b860", "#d49a2e", "#a8742c"),
    "naranja":     ("#f2b07a", "#e08a4e", "#b8642e"),
    "verde":       ("#a8c483", "#6f9a5a", "#3f6b4a"),
    "verde_claro": ("#c8dca8", "#a8c483", "#6f9a5a"),
    "azul":        ("#8a87b8", "#6a6a9c", "#4b4e7a"),
    "celeste":     ("#b6cbea", "#8eaad6", "#6a82b4"),
    "jean_oscuro": ("#7a86b8", "#4b4e7a", "#2f3557"),
    "blanco":      ("#fff8e8", "#f3e6cf", "#d8bd9c"),
    "beige":       ("#f3e6cf", "#e8cfa8", "#c9a67a"),
    "marron":      ("#c98552", "#9c5b3a", "#6b3e2e"),
    "violeta":     ("#b8a0c8", "#8a6fa8", "#5e4a7a"),
    "negro":       ("#5a4444", "#453232", "#33221f"),   # "negro" cálido
}
CALZADOS = {  # base, sombra, suela
    "blanco": ("#fff8e8", "#f3e6cf", "#c98552"),
    "marron": ("#9c5b3a", "#6b3e2e", "#4a2f2a"),
    "negro":  ("#5a4444", "#453232", "#33221f"),
    "rojo":   ("#c4545a", "#a8434a", "#fff8e8"),
    "verde":  ("#6f9a5a", "#3f6b4a", "#f3e6cf"),
}


def _rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


# ======================================================================
#  CABEZAS (a mano). 12 de ancho, van en x=6: cráneo en las columnas 7..16.
# ======================================================================
def grilla(texto):
    filas = texto.strip("\n").split("\n")
    for i, f in enumerate(filas):
        assert len(f) == len(filas[0]), f"fila {i} mide {len(f)}: {f!r}"
    return filas


CARA_F = grilla("""
...ssssss...
..ssssssss..
.ssssssssss.
.ssssssssss.
.ssssssssss.
.SssEssEssS.
.SssEssEssS.
.spsssssspS.
.ssssmmssSS.
..ssssssSS..
""")
# de perfil mirando a la derecha: la nariz sobresale en la columna 11
CARA_P = grilla("""
...ssssss...
..ssssssss..
.sssssssss..
.ssssssssss.
.ssssssssss.
.ssssssssEs.
.ssssSSssEs.
..ssssssssss
...sssspssm.
....Ssssss..
""")

# --- pelo de frente ('.' deja ver la cara) ---
PELO_F = {
    "corto": grilla("""
...hhHHHD...
..hhHHHHHD..
.hhHHHHHHHD.
.hHHHhHHHDD.
.HH......DD.
.H........D.
............
............
............
............
"""),
    "medio": grilla("""
...hhHHHD...
..hhHHHHHHD.
.hhHHHHHHHD.
.hHHhHHhHDD.
.HHh..H..HD.
.HH......HD.
.H........D.
.D........D.
............
............
"""),
    "rapado": grilla("""
...HHHHHD...
..HHHHHHHD..
.HHHHHHHHDD.
.HD......DD.
............
............
............
............
............
............
"""),
    "pelado": grilla("""
............
............
............
.H........D.
.H........D.
.D........D.
............
............
............
............
"""),
    "largo": grilla("""
...hHHHHD...
..hHHHHHHD..
.hHHHHHHHHD.
.hHHh..HHHD.
.HH......HD.
.H........D.
.H........D.
.H........D.
.HH......HD.
.HH......HD.
"""),
    "flequillo": grilla("""
...hHHHHD...
..hHHHHHHD..
.hHHHHHHHHD.
.hHHHHHHHHD.
.HHhHHhHHHD.
.H........D.
.H........D.
.H........D.
.HH......HD.
.HH......HD.
"""),
    "recogido": grilla("""
...hHHHHD...
..hHHHHHHD..
.hHHHHHHHHD.
.HHH....HDD.
.H........D.
............
............
............
............
............
"""),
    "rulos": grilla("""
..hH.hHH.D..
.hHHHHhHHHD.
hHHhHHHHhHHD
hHhHHHhHHHDD
HHH......HHD
hH........HD
.H........D.
............
............
............
"""),
    "rulos_largos": grilla("""
..hH.hHH.D..
.hHHHHhHHHD.
hHHhHHHHhHHD
hHhHHHhHHHDD
HHH......HHD
hH........HD
HH........HD
hH........hD
HH........HD
Hh........HD
"""),
}
# --- pelo de perfil ---
PELO_P = {
    "corto": grilla("""
...hhHHHH...
..hhHHHHHH..
.hhHHHHHHHH.
.hHHHHHHHH..
.HHHHHHH....
.HHHHHD.....
.DHHH.......
..DHD.......
...D........
............
"""),
    "medio": grilla("""
...hhHHHH...
..hhHHHHHHh.
.hhHHHHHHHH.
.hHHHHHHHH..
.HHHHHHHh...
.HHHHHHH....
.HHHHHH.....
.DHHHD......
..DHD.......
............
"""),
    "rapado": grilla("""
...HHHHHH...
..HHHHHHHH..
.HHHHHHHHH..
.HHHHHHH....
.HHHHHH.....
.DHHHH......
.DHH........
..D.........
............
............
"""),
    "pelado": grilla("""
............
............
............
.H..........
.HHH........
.HHHH.......
.DHH........
..DH........
............
............
"""),
    "largo": grilla("""
...hhHHHH...
..hhHHHHHH..
.hhHHHHHHHH.
.hHHHHHHH...
.HHHHHHH....
.HHHHHH.....
.HHHHDH.....
.HHHHDH.....
.HHHHDHH....
.HHHHDHH....
"""),
    "flequillo": grilla("""
...hhHHHH...
..hhHHHHHH..
.hhHHHHHHHH.
.hHHHHHHHHh.
.HHHHHHHHH..
.HHHHHH.....
.HHHHDH.....
.HHHHDH.....
.HHHHDHH....
.HHHHDHH....
"""),
    "recogido": grilla("""
...hhHHHH...
..hhHHHHHH..
.hhHHHHHHH..
.hHHHHHHH...
.HHHHHHH....
.HHHHHD.....
.DHHH.......
..DH........
............
............
"""),
    "rulos": grilla("""
..hH.hHH.h..
.hHHHHhHHHH.
hHHhHHHHhHHh
hHhHHHhHHH..
HHHHhHHH....
hHHHHHH.....
.HhHHH......
.DHHH.......
..DH........
............
"""),
    "rulos_largos": grilla("""
..hH.hHH.h..
.hHHHHhHHHH.
hHHhHHHHhHHh
hHhHHHhHHH..
HHHHhHHH....
hHHHHHH.....
HHhHHHH.....
hHHHHhH.....
HHHhHHH.....
HhHHHHH.....
"""),
}
BARBA_F = grilla("""
............
............
............
............
............
............
.H........D.
.HH......HD.
.HHHH..HHHD.
..HHHHHHDD..
""")
BARBA_P = grilla("""
............
............
............
............
............
............
............
....HH......
...HHHHHHH..
....DHHHHH..
""")
BIGOTE_F = {(4, 7): "D", (5, 7): "D", (6, 7): "D", (7, 7): "D"}
BIGOTE_P = {(9, 8): "D", (10, 8): "D"}
# rodete arriba de la cabeza (de frente) y arriba-atrás (de perfil)
RODETE_F = grilla("""
.hHD.
hHHHD
hHHDD
""")
RODETE_P = grilla("""
.hH..
hHHD.
HHDD.
.DD..
""")
# colita de caballo: de frente asoma por un costado del cuello
COLITA_P = grilla("""
.H
HH
hH
HD
HD
.D
""")
# dos colitas (nenas)
DOS_COLITAS_IZQ = grilla("""
hH
HH
hH
HD
.D
""")
DOS_COLITAS_DER = grilla("""
HD
HD
HD
HD
D.
""")

PELO_LARGO = {"largo", "flequillo", "rulos_largos"}


def superponer(base, encima):
    return ["".join(b if e == "." else e for b, e in zip(fb, fe))
            for fb, fe in zip(base, encima)]


# ======================================================================
#  LA PERSONA
# ======================================================================
class Persona:
    """Ficha -> cuadros. Campos (todos con valor por defecto menos `id`):

    alt       alto total en px, con contorno (adultos 41..46, chicos 27..31)
    chico     True = proporción de nene: cabeza de 9 filas, cuerpo angosto
    piel      clave de PIELES
    pelo      (estilo, color[, largo]): estilo de PELO_F, color de PELOS y
              largo = filas de pelo que caen bajo el cuello (pelos largos)
    extra_pelo  None | "rodete" | "colita" | "dos_colitas"
    barba     None | "barba" | "bigote"
    arriba    (tipo, color[, color_detalle]); tipo: remera | camisa | buzo
    mangas    "cortas" | "largas" | "sin"
    detalle   None | "rayas" | "estampa" | "cruz" | "mono"
    abajo     (tipo, color); tipo: pantalon | short | pollera | pollera_larga
              | vestido (usa el color de arriba)
    calzado   clave de CALZADOS;  medias: True = una fila de media blanca
    delantal  color de TELAS o None
    """

    def __init__(self, id, nota="", alt=44, chico=False, piel="clara",
                 pelo=("corto", "castano"), extra_pelo=None, barba=None,
                 arriba=("remera", "rojo"), mangas="cortas", detalle=None,
                 abajo=("pantalon", "celeste"), calzado="blanco", medias=False,
                 delantal=None):
        self.id, self.nota, self.alt, self.chico = id, nota, alt, chico
        self.piel = piel
        self.estilo, self.color_pelo = pelo[0], pelo[1]
        self.largo_pelo = pelo[2] if len(pelo) > 2 else None
        self.extra_pelo, self.barba = extra_pelo, barba
        self.arriba, self.color_arriba = arriba[0], arriba[1]
        self.color_detalle = arriba[2] if len(arriba) > 2 else "blanco"
        self.mangas, self.detalle = mangas, detalle
        self.abajo, self.color_abajo = abajo[0], abajo[1]
        self.calzado, self.medias, self.delantal = calzado, medias, delantal
        self._medidas()
        self._paleta()
        self._cabezas()

    # ------------------------------------------------------------ medidas
    def _medidas(self):
        d = self.alt - 2                       # filas de dibujo (sin contorno)
        self.yc = ALTO - self.alt + 1          # primera fila de la cabeza
        self.hc = 9 if self.chico else 10      # alto de la cabeza
        self.yn = self.yc + self.hc            # fila del cuello
        resto = d - self.hc - 1
        self.T = round(resto * (0.47 if self.chico else 0.40))   # filas de torso
        self.L = resto - self.T                # filas de pierna (con calzado)
        self.yl = self.yn + 1 + self.T         # primera fila de las piernas
        if self.chico:   # hombros 12 (6..17), torso 6 (9..14), piernas de 2
            self.hx, self.hw, self.tx, self.tw, self.lw = 6, 12, 9, 6, 2
        else:            # hombros 14 (5..18), torso 8 (8..15), piernas de 3
            self.hx, self.hw, self.tx, self.tw, self.lw = 5, 14, 8, 8, 3
        self.buzo = self.arriba == "buzo"
        self.n_cadera = 2 if self.chico else 3
        self.amp = 2 if self.chico else 3      # zancada de perfil
        # filas de la pierna, de arriba a abajo: P pantalón, K piel, M media,
        # Z calzado, G suela
        zap = ["Z", "G"] if self.chico else ["Z", "Z", "G"]
        n = self.L - len(zap)
        if self.abajo == "pantalon":
            self.tira = ["P"] * n
        elif self.abajo == "short":
            p = max(3, round(self.L * 0.38))
            self.tira = ["P"] * p + ["K"] * (n - p)
        else:
            self.tira = ["K"] * n
        if self.medias and self.tira[-1] == "K":
            self.tira[-1] = "M"
        self.tira += zap
        # pollera: cuántas filas
        self.n_pollera = {"pollera": 4 if self.chico else 6,
                          "vestido": round(self.L * 0.55),
                          "pollera_larga": self.L - 5}.get(self.abajo, 0)

    def _paleta(self):
        s, S, p, m, E = PIELES[self.piel]
        D, H, h = PELOS[self.color_pelo]
        u, t, T = TELAS[self.color_arriba]
        c = TELAS[self.color_detalle][1 if self.color_detalle != "blanco" else 0]
        l, j, J = TELAS[self.color_arriba if self.abajo == "vestido" else self.color_abajo]
        w, W, g = CALZADOS[self.calzado]
        a, _, A = TELAS[self.delantal or "blanco"]
        if self.delantal and self.delantal != "blanco":
            a, A = TELAS[self.delantal][1], TELAS[self.delantal][2]
        pal = dict(s=s, S=S, p=p, m=m, E=E, D=D, H=H, h=h, u=u, t=t, T=T, c=c,
                   l=l, j=j, J=J, w=w, W=W, g=g, a=a, A=A,
                   n="#fff8e8", y="#f2c14e", z="#453232")
        self.rgba = {k: _rgba(v) for k, v in pal.items()}

    def _cabezas(self):
        f = superponer(CARA_F, PELO_F[self.estilo])
        p = superponer(CARA_P, PELO_P[self.estilo])
        if self.barba == "barba":
            f, p = superponer(f, BARBA_F), superponer(p, BARBA_P)
        elif self.barba == "bigote":
            f, p = cambiar(f, BIGOTE_F), cambiar(p, BIGOTE_P)
        fp = cambiar(f, {(4, 5): "s", (7, 5): "s"})       # parpadeo
        pp = cambiar(p, {(9, 5): "s"})
        # los chicos tienen la cabeza una fila más baja (se va una de pelo)
        q = (lambda g: sin_filas(g, 2)) if self.chico else (lambda g: g)
        self.cab_f, self.cab_f_parp, self.cab_p, self.cab_p_parp = q(f), q(fp), q(p), q(pp)

    # ------------------------------------------------------------ lienzo
    def _imagen(self, capas):
        img = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
        for g, x, y in capas:
            for j, fila in enumerate(g):
                for i, ch in enumerate(fila):
                    if ch == ".":
                        continue
                    px, py = x + i, y + j
                    if 0 <= px < ANCHO and 0 <= py < ALTO:
                        img.putpixel((px, py), self.rgba[ch])
        return contornear(img)

    # ============================================================ FRENTE
    def _torso_f(self):
        """Cuello + prenda de arriba, del ancho de los hombros."""
        hw, tw = self.hw, self.tw
        m = (hw - tw) // 2
        n = self.T + (2 if self.buzo else 0)
        filas = ["." * ((hw - 4) // 2) + "SssS" + "." * ((hw - 4) // 2)]
        sin = self.mangas == "sin"
        for i in range(n):
            if i == 0:      # hombros, 1 px más angostos
                e = 2 if sin else 1
                f = "." * e + "u" + "t" * (hw - 2 * e - 2) + "T" + "." * e
            elif i == 1:    # hombros completos (los brazos se pegan encima)
                e = 1 if sin else 0
                f = "." * e + "uu" + "t" * (hw - 2 * e - 4) + "TT" + "." * e
            elif i == n - 1:
                f = "." * m + "T" * tw + "." * m
            else:
                f = "." * m + "u" + "t" * (tw - 2) + "T" + "." * m
            filas.append(f)
        g = filas
        cx = hw // 2 - 1            # las dos columnas del medio: cx, cx+1
        if self.arriba == "buzo":   # cuello redondo cerrado y puño/cintura
            g = cambiar(g, {(cx - 1, 1): "c", (cx, 1): "c", (cx + 1, 1): "c", (cx + 2, 1): "c"})
        else:                        # escote: 2 px de piel
            g = cambiar(g, {(cx, 1): "s", (cx + 1, 1): "S"})
            if self.arriba == "camisa":      # cuello de camisa y un botón
                g = cambiar(g, {(cx - 1, 1): "c", (cx + 2, 1): "c",
                                (cx, 2): "c", (cx + 1, 2): "c"})
        if self.detalle == "rayas":
            for i in range(3, n, 2):
                g = cambiar(g, {(x, i + 1): "c" for x in range(m, m + tw)})
        elif self.detalle == "estampa":
            g = cambiar(g, {(cx, 4): "c", (cx + 1, 4): "c", (cx, 5): "c", (cx + 1, 5): "c"})
        elif self.detalle == "cruz":
            g = cambiar(g, {(cx, 2): "y", (cx + 1, 2): "y", (cx, 3): "y"})
        elif self.detalle == "mono":
            g = cambiar(g, {(cx, 1): "z", (cx + 1, 1): "z"})
        return g

    def _n_brazo(self):
        return self.T - 1 + (1 if self.buzo else 0)

    def _n_manga(self):
        n = self._n_brazo()
        if self.mangas == "sin":
            return 0
        if self.mangas == "largas" or self.buzo:
            return n - (1 if self.chico else 2)
        return 3 if self.chico else 4

    def _brazo_f(self, lado):
        n, nm = self._n_brazo(), self._n_manga()
        filas = []
        for i in range(n):
            if i < nm:
                ult = i == nm - 1
                if lado == "izq":
                    f = "uu" if i == 0 else ("uT" if ult else "ut")
                else:
                    f = "TT" if (i == 0 or ult) else "tT"
            else:
                ult = i == n - 1
                f = ("sS" if ult else "ss") if lado == "izq" else ("SS" if ult else "sS")
            filas.append(f)
        return filas

    def _pierna_f(self, lado):
        lw = self.lw
        filas, antes = [], None
        for k in self.tira:
            if k == "P":
                f = ("l" + "j" * (lw - 2) + "J") if lw > 2 else ("lj" if lado == "izq" else "jJ")
            elif k == "K":
                f = "s" * lw if lado == "izq" else "s" * (lw - 1) + "S"
                if antes != "K":          # sombra de la pollera / el short
                    f = "S" * (lw - 1) + "s" if lado == "izq" else "S" * lw
            elif k == "M":
                f = "n" * lw
            if k in "PKM":
                f = "." + f if lado == "izq" else f + "."
            elif k == "Z":
                f = "w" * lw + "W"
            else:
                f = "g" * (lw + 1)
            filas.append(f)
            antes = k
        return filas

    def _cadera_f(self):
        tw = self.tw
        filas = ["l" + "j" * (tw - 2) + "J" for _ in range(self.n_cadera)]
        c = tw // 2
        filas[-1] = filas[-1][:c - 1] + "JJ" + filas[-1][c + 1:]    # entrepierna
        return filas, self.tx

    def _pollera_f(self):
        """Trapecio: arranca 1 px más ancha que el torso y se abre 1 más."""
        tw, n = self.tw, self.n_pollera
        filas = []
        for i in range(n):
            e = 1 if i < max(1, n // 3) else 2
            w = tw + 2 * e
            f = "l" + "j" * (w - 2) + "J"
            if i >= n // 2:        # pliegues
                f = "".join("J" if (x % 3 == 2 and 0 < x < w - 1) else ch for x, ch in enumerate(f))
            if i == n - 1:
                f = "".join("J" if x % 3 == 2 else ch for x, ch in enumerate(f))
            filas.append("." * (2 - e) + f + "." * (2 - e))
        return filas, self.tx - 2

    def _mechones_f(self, alarga_izq=0, alarga_der=0):
        """El pelo largo que cae por delante de los hombros (x=6, 12 de ancho)."""
        n = self.largo_pelo or 0
        if self.estilo not in PELO_LARGO or n <= 0:
            return None
        rul = self.estilo == "rulos_largos"
        filas = []
        for i in range(n + 1):
            izq = i < n + alarga_izq
            der = i < n + alarga_der
            if i == 0:
                a, b = (".HHH", "HHD.") if not rul else ("HHHH", "HHHD")
            elif rul:
                a, b = (("HhH.", ".HHD") if i % 2 else ("hHH.", ".HhD"))
                if i == n + alarga_izq - 1:
                    a = ".HD."
                if i == n + alarga_der - 1:
                    b = ".HD."
            else:
                a, b = ".Hh.", ".HD."
                if i == n + alarga_izq - 1:
                    a = ".DH."
                if i == n + alarga_der - 1:
                    b = ".DD."
            filas.append((a if izq else "....") + "...." + (b if der else "...."))
        return filas

    def frente(self, dy=0, corta_izq=0, corta_der=0, brazos=0, parpadeo=False, mechon=0):
        """corta_*: px que se acorta esa pierna (la que está en el aire).
        brazos: +1 baja el brazo izquierdo (de quien mira), -1 el derecho.
        mechon: +1 alarga el mechón izquierdo y acorta el derecho, -1 al revés."""
        yn, yl = self.yn + dy, self.yl
        izq = sin_filas(self._pierna_f("izq"), *range(1, 1 + corta_izq))
        der = sin_filas(self._pierna_f("der"), *range(1, 1 + corta_der))
        b_izq, b_der = self._brazo_f("izq"), self._brazo_f("der")
        medio = len(b_izq) // 2
        if brazos < 0:
            b_izq = sin_filas(b_izq, medio)
        if brazos > 0:
            b_der = sin_filas(b_der, medio)
        capas = [(izq, self.tx - 1, yl), (der, self.tx + self.tw - self.lw, yl)]
        if self.n_pollera:
            g, x = self._pollera_f()
        else:
            g, x = self._cadera_f()
        capas.append((g, x, yl + dy))
        capas.append((self._torso_f(), self.hx, yn))
        if self.delantal:
            n = 4 + self.n_cadera + (5 if not self.chico else 3)
            capas.append((["a" * (self.tw - 3) + "A"] * n, self.tx + 1, yl + dy - 4))
        capas.append((b_izq, self.hx, yn + 2 + (brazos > 0)))
        capas.append((b_der, self.hx + self.hw - 2, yn + 2 + (brazos < 0)))
        m = self._mechones_f(max(0, mechon) - max(0, -mechon), max(0, -mechon) - max(0, mechon))
        if m:
            capas.append((m, 6, yn))
        y_cab = self.yc + dy
        if self.extra_pelo == "colita":
            capas.append((["H", "D", "D"], 17, yn - 1))
        capas.append((self.cab_f_parp if parpadeo else self.cab_f, 6, y_cab))
        if self.extra_pelo == "rodete":
            capas.append((RODETE_F, 10, y_cab - 2))
        elif self.extra_pelo == "dos_colitas":
            # a 1 px de la cabeza: el hueco se vuelve contorno y las separa
            capas.append((DOS_COLITAS_IZQ, 4, y_cab + 4))
            capas.append((DOS_COLITAS_DER, 18, y_cab + 4))
        return self._imagen(capas)

    # ============================================================ PERFIL
    def _torso_p(self):
        w = 5 if self.chico else 7
        n = self.T + (2 if self.buzo else 0)
        filas = ["." * (w - 4) + "SSs."]
        for i in range(n):
            if i == 0:
                f = "." + "t" * (w - 3) + "T."
            elif i == n - 1:
                f = "T" * w
            else:
                f = "t" * (w - 1) + "T"
            filas.append(f)
        g = filas
        if self.arriba in ("buzo", "camisa"):
            g = cambiar(g, {(w - 3, 1): "c", (w - 2, 1): "c"})
        if self.detalle == "rayas":
            for i in range(3, n, 2):
                g = cambiar(g, {(x, i + 1): "c" for x in range(w)})
        elif self.detalle == "mono":
            g = cambiar(g, {(w - 2, 1): "z"})
        return g, (11 if self.chico else 10)

    def _brazo_p(self, pose="recto"):
        n, nm = self._n_brazo(), self._n_manga()
        filas = []
        for i in range(n):
            if pose == "adelante":
                dx = 0 if i < n * 0.3 else (1 if i < n * 0.7 else 2)
            elif pose == "atras":
                dx = 0 if i < n * 0.3 else -1
            else:
                dx = 0
            if i < nm:
                f = ".uu." if i == 0 else (".uTT" if i == nm - 1 else ".uuT")
            else:
                f = "..ss" if i == n - 1 else "..sS"
            filas.append("." * (1 + dx) + f + "." * (2 - dx))
        if pose == "adelante":
            filas = sin_filas(filas, n // 2)
        elif pose == "atras":
            filas = sin_filas(filas, n // 2, n // 2 + 1)
        return filas          # se pega en x=10

    def _pierna_p(self, pose="recta", lejos=False):
        """Grilla de 14 de ancho que se pega en x=6: la pierna recta de piel
        ocupa las columnas 12.. del cuadro y la de pantalón una más atrás."""
        tira = list(self.tira)
        if pose == "alzada":
            tira = sin_filas(tira, 1, 2)
        n, lw = len(tira), self.lw
        n_zap = sum(k in "ZG" for k in tira)
        ult = n - n_zap - 1                       # última fila de pierna
        pant_ancho = lw + 1                       # el pantalón de perfil es 1 px más ancho
        x_pant = 5 if not self.chico else 6
        x_piel = 6
        pant_abajo = tira[ult] == "P"
        filas = []
        for i, k in enumerate(tira):
            r = min(i, ult) / max(1, ult)
            if pose == "adelante":
                dx = round(self.amp * r)
            elif pose == "atras":
                dx = -round((self.amp + 0.5) * r)
            elif pose == "alzada":
                dx = 0 if r < 0.5 else -round(2 * (r - 0.5) / 0.5 + 0.01)
            else:
                dx = 0
            if k == "P":
                f, x = "l" + "j" * (pant_ancho - 2) + "J", x_pant
            elif k == "K":
                f, x = "s" * (lw - 1) + "S", x_piel
            elif k == "M":
                f, x = "n" * lw, x_piel
            else:
                x = x_pant if pant_abajo else x_piel
                w = (pant_ancho if pant_abajo else lw) + 2
                f = ("w" * (w - 1) + "W") if k == "Z" else "g" * w
            x += dx
            filas.append("." * x + f + "." * (14 - x - len(f)))
        if lejos:    # la del lado de allá: más oscura
            t = str.maketrans({"l": "j", "j": "J", "s": "S", "w": "W", "g": "W", "n": "W"})
            filas = [f.translate(t) for f in filas]
        return filas

    def _cadera_p(self):
        if self.chico:
            return ["ljjJ"] * self.n_cadera, 11
        return ["ljjjjJ"] * self.n_cadera, 10

    def _pollera_p(self):
        n = self.n_pollera
        w0 = 5 if self.chico else 7
        x0 = 11 if self.chico else 10
        filas = []
        for i in range(n):
            e = 0 if i < max(1, n // 3) else 1
            w = w0 + 2 * e
            f = "l" + "j" * (w - 2) + "J"
            if i >= n // 2:
                f = "".join("J" if (x % 3 == 2 and 0 < x < w - 1) else ch for x, ch in enumerate(f))
            if i == n - 1:
                f = "".join("J" if x % 3 == 2 else ch for x, ch in enumerate(f))
            filas.append("." * (1 - e) + f + "." * (1 - e))
        return filas, x0 - 1

    def _cortina_p(self):
        """El pelo largo cayendo por la espalda (x=7; con rulos, x=6)."""
        n = self.largo_pelo or 0
        if self.estilo not in PELO_LARGO or n <= 0:
            return None, 0
        n += 1
        if self.estilo == "rulos_largos":
            filas = [("HhHHH." if i % 2 else "hHHhH.") for i in range(n)]
            filas[-1] = ".HHD.."
            return filas, 6
        filas = ["hHHD." for _ in range(n)]
        filas[0] = "HHHDH"
        if n > 2:
            filas[1] = "hHHDH"
            filas[-1] = ".HD.."
        return filas, 7

    def perfil(self, dy=0, cerca="recta", lejos="recta", brazo="recto",
               parpadeo=False, dx_pelo=0):
        yn, yl = self.yn + dy, self.yl
        capas = [(self._pierna_p(lejos, True), 5, yl), (self._pierna_p(cerca), 6, yl)]
        if self.n_pollera:
            g, x = self._pollera_p()
        else:
            g, x = self._cadera_p()
        capas.append((g, x, yl + dy))
        g, x = self._torso_p()
        capas.append((g, x, yn))
        if self.delantal:     # de costado se ve el canto del delantal, adelante
            n = 4 + self.n_cadera + (5 if not self.chico else 3)
            capas.append((["aA"] * n, x + len(g[0]) - 2, yl + dy - 4))
        cortina, xc = self._cortina_p()
        if cortina:
            capas.append((cortina[2:], xc + dx_pelo, yn + 2))
            capas.append((cortina[:2], xc, yn))
        capas.append((self._brazo_p(brazo), 10, yn + 2))
        y_cab = self.yc + dy
        if self.extra_pelo == "colita":
            capas.append((COLITA_P, 5 + dx_pelo, y_cab + 3))
        capas.append((self.cab_p_parp if parpadeo else self.cab_p, 6, y_cab))
        if self.extra_pelo == "rodete":
            capas.append((RODETE_P, 6, y_cab - 1))
        elif self.extra_pelo == "dos_colitas":
            capas.append((DOS_COLITAS_IZQ, 9 + dx_pelo, y_cab + 5))
        return self._imagen(capas)

    # ============================================================ HOJAS
    def hojas(self):
        qa = [self.frente(), self.frente(1, parpadeo=True)]
        ca = [self.frente(1, 0, 2, -1, mechon=1), self.frente(0, 0, 1, 0),
              self.frente(1, 2, 0, 1, mechon=-1), self.frente(0, 1, 0, 0)]
        qd = [self.perfil(), self.perfil(1, parpadeo=True)]
        cd = [self.perfil(1, "adelante", "atras", "atras", dx_pelo=-1),
              self.perfil(0, "recta", "alzada", "recto"),
              self.perfil(1, "atras", "adelante", "adelante", dx_pelo=-1),
              self.perfil(0, "alzada", "recta", "recto")]
        return {"quieta_abajo": qa, "quieta_derecha": qd,
                "camina_abajo": ca, "camina_derecha": cd}


# ======================================================================
#  EL ELENCO (fichas fijas: lo que se usa en el juego)
# ======================================================================
ELENCO = [
    Persona("persona_01", "varón joven, pelo negro corto, remera roja y jean oscuro",
            alt=46, piel="triguena", pelo=("corto", "negro"),
            arriba=("remera", "rojo"), abajo=("pantalon", "jean_oscuro"), calzado="blanco"),
    Persona("persona_02", "mujer joven, pelo castaño largo, remera amarilla y jean celeste",
            alt=43, piel="clara", pelo=("largo", "castano", 7),
            arriba=("remera", "amarillo"), abajo=("pantalon", "celeste"), calzado="blanco"),
    Persona("persona_03", "varón joven de rulos negros, buzo verde y pantalón beige",
            alt=45, piel="clara", pelo=("rulos", "negro"),
            arriba=("buzo", "verde", "verde_claro"), abajo=("pantalon", "beige"), calzado="marron"),
    Persona("persona_04", "mujer joven de rodete, vestido bordó sin mangas",
            alt=42, piel="triguena", pelo=("recogido", "castano_oscuro"), extra_pelo="rodete",
            arriba=("remera", "bordo"), mangas="sin", abajo=("vestido", "bordo"), calzado="marron"),
    Persona("persona_05", "varón de barba y pelo castaño claro, camisa verde clara y pantalón marrón",
            alt=46, piel="clara", pelo=("medio", "castano_claro"), barba="barba",
            arriba=("camisa", "verde_claro", "blanco"), abajo=("pantalon", "marron"), calzado="marron"),
    Persona("persona_06", "mujer joven de rulos largos, remera naranja y pollera de jean",
            alt=44, piel="triguena", pelo=("rulos_largos", "negro", 3),
            arriba=("remera", "naranja"), abajo=("pollera", "jean_oscuro"), calzado="blanco"),
    Persona("persona_07", "MOZO: camisa blanca de manga larga, moño, delantal bordó, pantalón negro",
            alt=45, piel="triguena", pelo=("corto", "castano_oscuro"),
            arriba=("camisa", "blanco", "blanco"), mangas="largas", detalle="mono",
            abajo=("pantalon", "negro"), calzado="negro", delantal="bordo"),
    Persona("persona_08", "SEÑORA mayor (parroquia): rulos grises, saquito violeta, pollera larga beige, crucecita",
            alt=41, piel="clara", pelo=("rulos", "gris"),
            arriba=("buzo", "violeta", "blanco"), detalle="cruz",
            abajo=("pollera_larga", "beige"), calzado="marron"),
    Persona("persona_09", "SEÑOR mayor: pelado con costados y bigote grises, buzo marrón, pantalón azul",
            alt=44, piel="clara", pelo=("pelado", "gris"), barba="bigote",
            arriba=("buzo", "marron", "beige"), abajo=("pantalon", "jean_oscuro"), calzado="negro"),
    Persona("persona_10", "mujer joven rubia, melena con flequillo, vestido verde claro",
            alt=43, piel="clara", pelo=("flequillo", "rubio", 1),
            arriba=("remera", "verde_claro"), abajo=("vestido", "verde_claro"), calzado="blanco"),
    Persona("persona_11", "varón joven rapado, remera blanca rayada mostaza y short azul",
            alt=44, piel="clara", pelo=("rapado", "castano_oscuro"),
            arriba=("remera", "blanco", "mostaza"), detalle="rayas",
            abajo=("short", "azul"), calzado="blanco", medias=True),
    Persona("persona_12", "mujer alta de colita castaño claro, buzo rosa y jean oscuro",
            alt=45, piel="triguena", pelo=("recogido", "castano_claro"), extra_pelo="colita",
            arriba=("buzo", "rosa", "blanco"), abajo=("pantalon", "jean_oscuro"), calzado="blanco"),
    Persona("persona_13", "SANTI (provisorio, ❓ cómo era): varón joven, pelo castaño, remera celeste y bermuda beige",
            alt=46, piel="clara", pelo=("medio", "castano"),
            arriba=("remera", "celeste"), abajo=("short", "beige"), calzado="blanco"),
    # ------------------------------------------------------------ chicos
    Persona("chico_01", "nene castaño, remera roja rayada y short azul",
            alt=29, chico=True, piel="clara", pelo=("corto", "castano"),
            arriba=("remera", "rojo", "blanco"), detalle="rayas",
            abajo=("short", "azul"), calzado="blanco", medias=True),
    Persona("chico_02", "nena de dos colitas negras, vestido amarillo",
            alt=28, chico=True, piel="triguena", pelo=("recogido", "negro"), extra_pelo="dos_colitas",
            arriba=("remera", "amarillo"), abajo=("vestido", "amarillo"), calzado="rojo"),
    Persona("chico_03", "nene chiquito de rulos rubios, remera verde y short beige",
            alt=27, chico=True, piel="clara", pelo=("rulos", "rubio"),
            arriba=("remera", "verde"), abajo=("short", "beige"), calzado="marron"),
    Persona("chico_04", "nena de pelo largo, remera rosa y pollera violeta",
            alt=30, chico=True, piel="triguena", pelo=("largo", "castano_oscuro", 4),
            arriba=("remera", "rosa"), abajo=("pollera", "violeta"), calzado="blanco", medias=True),
    Persona("chico_05", "nene grande rapado, buzo naranja y jean",
            alt=31, chico=True, piel="clara", pelo=("rapado", "negro"),
            arriba=("buzo", "naranja", "amarillo"), abajo=("pantalon", "celeste"), calzado="blanco"),
    Persona("chico_06", "nena de melena castaña clara con flequillo, remera blanca con estampa y short rojo",
            alt=29, chico=True, piel="triguena", pelo=("flequillo", "castano_claro", 1),
            arriba=("remera", "blanco", "naranja"), detalle="estampa",
            abajo=("short", "rojo"), calzado="verde"),
]


# ======================================================================
#  RELLENO AL AZAR (semilla fija -> siempre la misma persona)
# ======================================================================
def al_azar(semilla, id=None, chico=False, mujer=None, chaco=False):
    r = random.Random(semilla)
    if mujer is None:
        mujer = r.random() < 0.5
    # El grupo de Buenos Aires (cumple, rifas, retiro, cena…) es todo de piel clara (Oco, 19/12).
    # Sólo algunos chaqueños (no todos) tienen la piel más morena: para ellos, `chaco=True`.
    piel = r.choice(["clara", "clara", "triguena", "triguena", "morena", "oscura"] if chaco else ["clara", "clara", "triguena"])
    color = r.choice(["negro", "negro", "castano_oscuro", "castano_oscuro", "castano",
                      "castano", "castano_claro", "rubio"])
    extra = None
    if mujer:
        estilo = r.choice(["largo", "flequillo", "recogido", "rulos_largos", "rulos"])
        if estilo == "recogido":
            extra = r.choice(["dos_colitas", "colita"] if chico else ["rodete", "colita"])
        pelo = (estilo, color, r.choice([1, 3, 5] if chico else [1, 4, 7]))
    else:
        pelo = (r.choice(["corto", "corto", "medio", "rapado", "rulos"]), color)
    calidos = ["rojo", "rosa", "bordo", "amarillo", "mostaza", "naranja", "verde",
               "verde_claro", "blanco", "violeta", "azul"]
    tipo = r.choice(["remera", "remera", "buzo", "camisa"])
    arriba = (tipo, r.choice(calidos), r.choice(["blanco", "amarillo", "beige"]))
    abajo = (r.choice(["pantalon", "pantalon", "short"] + (["pollera", "vestido"] if mujer else [])),
             r.choice(["celeste", "jean_oscuro", "beige", "marron", "azul"]))
    alt = r.randint(27, 31) if chico else (r.randint(41, 45) if mujer else r.randint(43, 46))
    return Persona(id or f"extra_{semilla:02d}", f"al azar, semilla {semilla}",
                   alt=alt, chico=chico, piel=piel, pelo=pelo, extra_pelo=extra,
                   barba=(None if mujer or chico else r.choice([None, None, None, "barba"])),
                   arriba=arriba, mangas=("largas" if tipo == "buzo" else "cortas"),
                   detalle=r.choice([None, None, "rayas", "estampa"]) if tipo == "remera" else None,
                   abajo=abajo, calzado=r.choice(["blanco", "blanco", "marron", "negro"]),
                   medias=r.random() < 0.3)


# ======================================================================
#  SALIDA
# ======================================================================
def guardar(p):
    carpeta = SALIDA / p.id
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, cuadros in p.hojas().items():
        hoja(cuadros).save(carpeta / f"{p.id}_{nombre}.png")


def preview(personas, e=4):
    """Todos de frente en fila (x4), todos de perfil, y Rena y Oco entre
    algunos para ver la escala."""
    fuente = ImageFont.load_default()
    margen, paso, rot = 12, ANCHO * e + 8, 12
    n = len(personas)
    filas_extra = []
    try:
        rena = Image.open(RAIZ / "personajes/rena/rena_quieta_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
        oco = Image.open(RAIZ / "personajes/oco/oco_quieto_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
        por_id = {p.id: p for p in personas}
        orden = ["persona_08", "persona_02", "chico_03", "persona_01", "chico_05", "persona_07"]
        filas_extra = [("Rena", rena), ("Oco", oco)] + \
                      [(i, por_id[i].frente()) for i in orden if i in por_id]
        filas_extra = [filas_extra[2], filas_extra[3], filas_extra[0], filas_extra[4],
                       filas_extra[1], filas_extra[5], filas_extra[6], filas_extra[7]]
    except (FileNotFoundError, IndexError) as ex:
        print("Sin fila de escala:", ex)
    alto_f = ALTO * e + rot + margen
    W = margen * 2 + n * paso
    H = margen + alto_f * (3 if filas_extra else 2) + 20
    img = Image.new("RGBA", (W, H), CREMA)
    d = ImageDraw.Draw(img)

    def fila(items, y, x0=margen):
        d.rectangle([0, y + ALTO * e - 1, W, y + ALTO * e + 3], fill=(0xE8, 0xB0, 0x7A, 255))
        for i, (rotulo, c) in enumerate(items):
            b = ampliar(c, e)
            x = x0 + i * paso
            img.paste(b, (x, y), b)
            d.text((x, y + ALTO * e + 6), rotulo.replace("persona_", "p_").replace("chico_", "ch_"),
                   fill=TINTA, font=fuente)

    fila([(p.id, p.frente()) for p in personas], margen)
    fila([(p.id, p.perfil(1, "adelante", "atras", "atras", dx_pelo=-1)) for p in personas],
         margen + alto_f)
    if filas_extra:
        y = margen + 2 * alto_f
        d.text((margen, y + ALTO * e + 20), "escala: al lado de Rena y Oco", fill=TINTA, font=fuente)
        fila(filas_extra, y, margen)
    return img


def main():
    personas = list(ELENCO)
    if "--extra" in sys.argv:
        k = int(sys.argv[sys.argv.index("--extra") + 1])
        personas += [al_azar(100 + i, chico=(i % 3 == 2)) for i in range(k)]
    for p in personas:
        guardar(p)
    SALIDA.mkdir(parents=True, exist_ok=True)
    preview(ELENCO).save(SALIDA / "preview_gente.png")
    for p in personas:
        print(f"{p.id}: {p.nota}  (alto {p.alt})")


if __name__ == "__main__":
    main()
