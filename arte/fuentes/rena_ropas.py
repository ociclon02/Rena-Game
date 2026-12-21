#!/usr/bin/env python3
"""Ropas de Rena por época (datos para rena.py; este archivo no dibuja nada solo).

Cada ropa es un diccionario {NOMBRE_DE_PARTE: reemplazo} que rena.py aplica
sobre sus partes de "diario" justo antes de armar los cuadros (ver `_vestir`).
El reemplazo puede ser:
  * una grilla nueva (lista de filas) con el MISMO origen que la parte original
    (puede ser más alta o más ancha hacia la derecha/abajo, nunca hacia arriba
    o la izquierda, porque rena.py la pega en el mismo x, y);
  * un dict {letra: letra}: la parte original recoloreada;
  * una función grilla -> grilla.
El cuerpo, la cara, el pelo y las animaciones no cambian: sólo la ropa (y el
accesorio de la cabeza: gorra en Chaco, lentes blancos en invierno).

Ropas (tabla "Ropa por época" de arte/referencias/fichas.md):
  chaco    gorra verde, vestido largo beige sin mangas, rosario de madera
  madero   top amarillo, campera de gamuza bordó, pollera blanca, borcegos negros
  grupo    remera azul marino, pantalón ancho blanco
  invierno campera de corderito azul, remera rayada, jean cargo celeste, lentes blancos
  jobs     top negro corto con florcitas blancas, anudado adelante; pollera blanca
           larga hasta los tobillos; cadenita con dije dorado; gomita negra en la
           muñeca; zapatillas blancas
  areco    campera inflable azul casi negro de cuello alto (le tapa el mentón),
           anteojos de sol negros sobre la cabeza, aros dorados; pantalón negro
           y botas oscuras (inventados: en la foto no se ven)
"""
from duna import cambiar

# Colores nuevos (se suman a la PALETA de rena.py; ninguna letra se repite).
PALETA_ROPAS = {
    # gorra verde (Chaco): sombra, base, luz
    "K": "#2f5240", "k": "#3f6b4a", "q": "#6f9a5a",
    # vestido beige: sombra, base, luz
    "Z": "#b99a72", "z": "#d9bf96", "x": "#ecd9b4",
    # madera (rosario, zapatos marrones): base, sombra
    "r": "#9c5b3a", "R": "#6b3e2e",
    # top amarillo: sombra y luz (la base es la "y" de la cadenita)
    "Y": "#d49a2e", "a": "#f7d97e",
    # gamuza bordó: sombra, base, luz
    "M": "#6e2a34", "n": "#8f3a44", "N": "#b0545a",
    # borcegos negros (negro cálido): sombra, base, brillo
    "J": "#33262a", "j": "#4d3b40", "i": "#75606a",
    # azul marino: sombra, base, luz
    "A": "#262a47", "v": "#353b60", "V": "#4b4e7a",
    # corderito azul: sombra, base, luz
    "C": "#46507e", "d": "#6470a4", "F": "#8a93c4",
    # jean celeste (el mismo de Oco): sombra, base, luz
    "Q": "#6a82b4", "U": "#8eaad6", "P": "#b6cbea",
    # marco blanco de los lentes
    "X": "#fff8e8",
    # sombra profunda de la campera inflable (Areco); su base es la "A" y su luz la "v"
    "I": "#1b1d33",
}

# Cómo se oscurece la pierna "de allá" (se suma al mapa de `lejana` de rena.py).
OSCURECER_ROPAS = {
    "w": "W", "W": "c",            # pantalón blanco / zapatillas
    "P": "U", "U": "Q",            # jean
    "i": "j", "j": "J",            # borcegos
    "r": "R",                      # zapatos marrones
}


def g(texto):
    return texto.strip("\n").split("\n")


def tr(grilla, mapa):
    t = str.maketrans(mapa)
    return [f.translate(t) for f in grilla]


def recolor(mapa):
    return lambda grilla: tr(grilla, mapa)


def pasos(cuerpo, sombra, luz):
    """Los dos cuerpos de frente con el mechón hamacado (igual que en rena.py)."""
    izq = cambiar(cuerpo, {(2, 9): "D", (3, 9): "D", (10, 8): sombra, (11, 8): "."})
    der = cambiar(cuerpo, {(10, 9): "D", (11, 9): "D", (3, 8): luz, (2, 8): "."})
    return izq, der


def _tramos(fila):
    """[(inicio, fin)] de cada tramo de píxeles pintados de la fila."""
    out, i = [], 0
    while i < len(fila):
        if fila[i] != ".":
            j = i
            while j < len(fila) and fila[j] != ".":
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def _filas_pintadas(grilla):
    return [i for i, f in enumerate(grilla) if f.strip(".")]


def pantalon(luz, base, sombra, zap, zap_sombra, ancho=True):
    """Pierna de perfil (o sentada) con pantalón largo: las dos últimas filas
    pintadas son el zapato y todo lo demás tela. `ancho` le suma 1 px atrás."""
    def f(grilla):
        pintadas = _filas_pintadas(grilla)
        zapato = set(pintadas[-2:])
        out = []
        for i, fila in enumerate(grilla):
            if i in zapato:
                out.append(fila.translate(str.maketrans({"l": zap, "b": zap, "B": zap_sombra})))
                continue
            px = list(fila)
            for a, b in _tramos(fila):
                for k in range(a, b):
                    px[k] = base
                px[a] = luz
                if b - a > 1:
                    px[b - 1] = sombra
                if ancho and a > 0 and px[a - 1] == ".":
                    px[a - 1] = luz
                    if b - a > 1:
                        px[a] = base
            out.append("".join(px))
        return out
    return f


def botas_cortas(n_piel, luz="i", base="j", sombra="J"):
    """Borcegos: las primeras `n_piel` filas de la pierna quedan de piel y el
    resto de la bota cambia de color."""
    def f(grilla):
        piel = str.maketrans({"l": "s", "b": "s", "B": "S"})
        bota = str.maketrans({"l": luz, "b": base, "B": sombra})
        return [fila.translate(piel if i < n_piel else bota) for i, fila in enumerate(grilla)]
    return f


def manga_larga(luz, base, sombra):
    """Brazo de perfil con manga hasta la muñeca: sólo queda de piel la mano
    (las últimas 2 filas de piel; 1 si el antebrazo es corto)."""
    def f(grilla):
        con_piel = [i for i, fila in enumerate(grilla) if "s" in fila or "S" in fila]
        mano = set(con_piel[-2:] if len(con_piel) >= 4 else con_piel[-1:])
        tela = str.maketrans({"u": base, "t": base, "T": sombra})
        todo = str.maketrans({"u": base, "t": base, "T": sombra, "s": base, "S": sombra})
        out = [fila.translate(tela if i in mano else todo) for i, fila in enumerate(grilla)]
        # un poco de luz en el borde de arriba del hombro
        out[0] = out[0].replace(base, luz, 1)
        return out
    return f


def moteado(base, luz, sombra):
    """Textura de corderito: píxeles sueltos de luz y sombra sobre la base."""
    def f(grilla):
        out = []
        for y, fila in enumerate(grilla):
            px = list(fila)
            for x, ch in enumerate(px):
                if ch == base:
                    k = (x * 3 + y * 5) % 7
                    px[x] = luz if k == 0 else sombra if k == 4 else base
            out.append("".join(px))
        return out
    return f


def tras(*fs):
    """Compone funciones grilla -> grilla, de izquierda a derecha."""
    def f(grilla):
        for h in fs:
            grilla = h(grilla) if callable(h) else tr(grilla, h)
        return grilla
    return f


# Nombres de las partes de rena.py, por grupo.
PIERNAS_P = ["PIERNA_P_RECTA", "PIERNA_P_ADELANTE", "PIERNA_P_ATRAS", "PIERNA_P_ALZADA",
             "PIERNA_P_ZANCADA", "PIERNA_P_EMPUJE", "PIERNA_P_PASANDO",
             "PIERNA_SENTADA", "PIERNA_BANCO"]
BRAZOS_P = ["BRAZO_P", "BRAZO_P_ADELANTE", "BRAZO_P_ATRAS", "BRAZO_P_CORRE_ADELANTE",
            "BRAZO_P_CORRE_MEDIO", "BRAZO_P_CORRE_ATRAS", "BRAZO_SENTADA"]
POLLERAS_SENTADA = ["POLLERA_SENTADA", "POLLERA_BANCO"]

# ======================================================================
#  PANTALÓN ANCHO (genérico: 1 luz, 2 base, 3 sombra, 4 zapato, 5 su sombra)
# ======================================================================
# cadera, en el lugar de la pollera (x=5, filas 28..33)
PANT_CADERA_F = g("""
..1222222223..
..1222222223..
..1222222223..
..1222332223..
..1222..2223..
..1222..2223..
""")
# piernas de 4 px (x=7 y x=13): tapan casi todo el zapato
PANT_PIERNA_F_IZQ = g("""
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
4445
""")
PANT_PIERNA_F_DER = g("""
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
1223
4455
""")
# de perfil (x=8, filas 28..33)
PANT_CADERA_P = g("""
..1222223.
..1222223.
..1222223.
..122223..
..122223..
..12223...
""")


# sentada de espaldas en un banco (x=5, filas 33..37): la cola del pantalón
PANT_ASIENTO_E = g("""
..1222222223..
.122222222223.
.122222222223.
.122222322223.
.333333333333.
""")


def pantalon_ancho(luz, base, sombra, zap, zap_sombra, cargo=False):
    m = {"1": luz, "2": base, "3": sombra, "4": zap, "5": zap_sombra}
    izq, der = PANT_PIERNA_F_IZQ, PANT_PIERNA_F_DER
    if cargo:      # bolsillo del costado: la solapa y el fondo, en sombra
        izq = cambiar(izq, {(0, 5): "3", (1, 5): "3", (0, 8): "3", (1, 8): "3"})
        der = cambiar(der, {(2, 5): "3", (1, 5): "3", (2, 8): "3", (1, 8): "3"})
    partes = {
        "POLLERA_F": tr(PANT_CADERA_F, m),
        "PIERNA_F_IZQ": tr(izq, m),
        "PIERNA_F_DER": tr(der, m),
        "POLLERA_P": tr(PANT_CADERA_P, m),
        "POLLERA_BANCO_E": tr(PANT_ASIENTO_E, m),
    }
    for n in PIERNAS_P:
        partes[n] = pantalon(luz, base, sombra, zap, zap_sombra)
    for n in POLLERAS_SENTADA:
        partes[n] = {"w": luz, "W": base, "c": sombra}
    return partes


# ======================================================================
#  CHACO: gorra verde, vestido largo beige sin mangas, rosario de madera
# ======================================================================
# La gorra reemplaza a los anteojos: copa en las 3 filas de arriba (con el
# sol amarillo del frente) y la visera oscura sobre la frente.
CHACO_CABEZA_F = g("""
..qkkkkkkK..
.qkkkyykkkK.
.qkkkkkkkkK.
.hKKKKKKKKD.
.HHssssssHD.
.HssEssEssD.
.HssEssEssD.
.HspsssspsD.
.HHssmmssHD.
.HHHssssHHD.
""")
CHACO_CABEZA_E = g("""
..qkkkkkkK..
.qkkkkkkkkK.
.qkkkkkkkkK.
.hHKKkkKKHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
""")
CHACO_CABEZA_P = g("""
..qkkkkkkK..
.qkkkkkkkkK.
.hqkkkkkkkK.
.hHHHKKKKKKK
.HHHHHHHses.
.HHHHHHssEs.
.HHHHDHssEs.
.HHHHDHspsss
.HHHHDHHssm.
.HHHHDHHsss.
""")
# hombros al aire, breteles, y el rosario que cuelga en Y hasta el pecho
CHACO_CUERPO_F = g("""
..HHHSssSHHD..
.sHHzrssrzHDS.
ssHHzrzzrzHDSS
..HhzzrrzzHD..
..HhzzzrzzHD..
..HhzzzRzzHD..
..HHzzzzzzHD..
..HHzzzzzzHD..
..DHxzzzzZDD..
...xzzzzzzZ...
...xzzzzzzZ...
...xzzzzzzZ...
...xzzzzzzZ...
""")
CHACO_PASO_IZQ, CHACO_PASO_DER = pasos(CHACO_CUERPO_F, "Z", "x")
# el vestido sigue hasta los tobillos (filas 28..43) y tapa las piernas
CHACO_VESTIDO_F = g("""
...xzzzzzzZ...
...xzzzzzzZ...
..xzzzzzzzzZ..
..xzzzzzzzzZ..
..xzzzZzzzzZ..
..xzzzZzzzzZ..
..xzzzZzzZzZ..
..xzzzZzzZzZ..
..xzzzZzzZzZ..
..xzzzZzzZzZ..
..xzzzzzzZzZ..
.xzzzzzzzZzZZ.
.xzzzZzzzZzzZ.
.xzzzZzzzzzzZ.
.xzzzZzzzzzzZ.
.zZZzZZZzZZZZ.
""")
CHACO_VESTIDO_P = g("""
..xzzzzzZ.
..xzzzzzZ.
..xzzzzzZ.
..xzzzzzZ.
.xzzzzzzZ.
.xzzzzzzZ.
.xzzzZzzZ.
.xzzzZzzZ.
.xzzzZzzZ.
.xzzzZzzZZ
.xzzzZzzzZ
xzzzzZzzzZ
xzzzzZzzzZ
xzzzzzzzzZ
xzzzzzzzzZ
ZZzZZZzZZZ
""")
_SIN_MANGA = {"u": "s", "t": "s", "T": "S"}
_VESTIDO = {"u": "x", "t": "z", "T": "Z"}
_BOTITAS = {"l": "r", "b": "r", "B": "R"}       # calzado marrón (en la foto no se ve)

CHACO = {
    "CABEZA_F": CHACO_CABEZA_F,
    "CABEZA_F_PARPADEO": cambiar(CHACO_CABEZA_F, {(4, 5): "s", (7, 5): "s"}),
    "CABEZA_E": CHACO_CABEZA_E,
    "CABEZA_P": CHACO_CABEZA_P,
    "CABEZA_P_PARPADEO": cambiar(CHACO_CABEZA_P, {(9, 5): "s"}),
    "CUERPO_F": CHACO_CUERPO_F,
    "CUERPO_F_PASO_IZQ": CHACO_PASO_IZQ,
    "CUERPO_F_PASO_DER": CHACO_PASO_DER,
    "BRAZO_F_IZQ": _SIN_MANGA, "BRAZO_F_DER": _SIN_MANGA,
    "POLLERA_F": CHACO_VESTIDO_F,
    "PIERNA_F_IZQ": _BOTITAS, "PIERNA_F_DER": _BOTITAS,
    # de espaldas: el vestido con los hombros al aire
    "TORSO_E": lambda t: cambiar(tr(t, _VESTIDO), {
        (1, 1): "s", (0, 2): "s", (1, 2): "s", (12, 1): "S", (12, 2): "S", (13, 2): "S"}),
    "TORSO_P": _VESTIDO,
    "POLLERA_P": CHACO_VESTIDO_P,
    "POLLERA_SENTADA": {"w": "x", "W": "z", "c": "Z"},
    "POLLERA_BANCO": {"w": "x", "W": "z", "c": "Z"},
    # sentada de espaldas: la falda del vestido apoyada en el banco
    "POLLERA_BANCO_E": g("""
..xzzzzzzzzZ..
.xzzzzzzzzzzZ.
.xzzzzzzzzzzZ.
xzzzzZzzzzzzZZ
ZZzZZZzZZZzZZZ
"""),
}
for _n in BRAZOS_P:
    CHACO[_n] = _SIN_MANGA
for _n in PIERNAS_P:
    CHACO[_n] = _BOTITAS

# ======================================================================
#  PUERTO MADERO: top amarillo, campera de gamuza bordó, pollera blanca
#  con volados (la de siempre) y borcegos negros
# ======================================================================
MADERO_CUERPO_F = g("""
..HHHSssSHHD..
.NHHnsssSnHDM.
NNHHnyyyynHDMM
..HhnayyYnHD..
..HhnayyYnHD..
..HhnayyYnHD..
..HHnayyYnHD..
..HHnayyYnHD..
..DHNnyyYMDD..
...NnnyYnnM...
...NnnyYnnM...
...NnnnnnMM...
...MMMMMMMM...
""")
MADERO_PASO_IZQ, MADERO_PASO_DER = pasos(MADERO_CUERPO_F, "M", "N")
MADERO_BRAZO_F_IZQ = ["NN", "Nn", "Nn", "Nn", "Nn", "Nn", "Nn", "Nn", "NM", "ss", "sS"]
MADERO_BRAZO_F_DER = ["MM", "nM", "nM", "nM", "nM", "nM", "nM", "nM", "MM", "sS", "SS"]
# de perfil se asoma el top amarillo por la campera abierta
MADERO_TORSO_P = g("""
...SSs.
.NnnnM.
NnnnnMy
nnnnnMy
nnnnnMy
nnnnnMy
nnnnnMy
nnnnnMy
nnnnnMy
nnnnnMY
nnnnnMY
nnnnMMM
MMMMMMM
""")
_BORDO = {"u": "N", "t": "n", "T": "M"}

MADERO = {
    "CUERPO_F": MADERO_CUERPO_F,
    "CUERPO_F_PASO_IZQ": MADERO_PASO_IZQ,
    "CUERPO_F_PASO_DER": MADERO_PASO_DER,
    "BRAZO_F_IZQ": MADERO_BRAZO_F_IZQ, "BRAZO_F_DER": MADERO_BRAZO_F_DER,
    "PIERNA_F_IZQ": botas_cortas(8), "PIERNA_F_DER": botas_cortas(8),
    "TORSO_E": _BORDO,
    "TORSO_P": MADERO_TORSO_P,
}
for _n in BRAZOS_P:
    MADERO[_n] = manga_larga("N", "n", "M")
for _n in PIERNAS_P:
    MADERO[_n] = botas_cortas(7)

# ======================================================================
#  GRUPO / PARROQUIA: remera azul marino, pantalón ancho blanco
# ======================================================================
_MARINO = {"u": "V", "t": "v", "T": "A"}
GRUPO = {n: _MARINO for n in ["CUERPO_F", "CUERPO_F_PASO_IZQ", "CUERPO_F_PASO_DER",
                              "BRAZO_F_IZQ", "BRAZO_F_DER", "TORSO_E", "TORSO_P"] + BRAZOS_P}
GRUPO.update(pantalon_ancho("w", "w", "W", "r", "R"))       # zapatos marrones (no se ven en la foto)

# ======================================================================
#  INVIERNO: campera de corderito azul, remera rayada, jean cargo celeste,
#  lentes blancos (sobre la cabeza, como los de siempre)
# ======================================================================
# puente y puntas del marco en blanco; las lentes oscuras quedan como siempre
INVIERNO_CABEZA_F = g("""
..hHHHHHHD..
.hXfLXXfLXD.
.hHLLHDLLHD.
.hHHssssHHD.
.HHssssssHD.
.HssEssEssD.
.HssEssEssD.
.HspsssspsD.
.HHssmmssHD.
.HHHssssHHD.
""")
INVIERNO_CABEZA_P = g("""
..hhHHHHHD..
.hhHHHXXLLX.
.hHHHHHXLfX.
.hHHHHHHsss.
.HHHHHHHses.
.HHHHHHssEs.
.HHHHDHssEs.
.HHHHDHspsss
.HHHHDHHssm.
.HHHHDHHsss.
""")
INVIERNO_CUERPO_F = g("""
..HHHSssSHHD..
.FHHdsssSdHDC.
FdHHFwwwwdHDCC
..HhdppppCHD..
..HhFwwwwdHD..
..HhdppppdHD..
..HHdwwwwCHD..
..HHFppppdHD..
..DHdFwwdCDD..
...FddppFdC...
...dFdwwddC...
...FdddFdCC...
...CCCCCCCC...
""")
INVIERNO_PASO_IZQ, INVIERNO_PASO_DER = pasos(INVIERNO_CUERPO_F, "C", "F")
INVIERNO_BRAZO_F_IZQ = ["FF", "Fd", "dF", "Fd", "dd", "Fd", "dF", "Fd", "dC", "ss", "sS"]
INVIERNO_BRAZO_F_DER = ["CC", "dC", "FC", "dC", "dC", "FC", "dC", "dC", "CC", "sS", "SS"]
INVIERNO_TORSO_P = g("""
...SSs.
.FdddC.
FddFdCw
dFdddCp
ddddFCw
dFdddCp
dddFdCw
FddddCp
ddFddCw
dFdddCp
ddddFCw
ddFdCCC
CCCCCCC
""")
_CORDERITO = {"u": "d", "t": "d", "T": "C"}

INVIERNO = {
    "CABEZA_F": INVIERNO_CABEZA_F,
    "CABEZA_F_PARPADEO": cambiar(INVIERNO_CABEZA_F, {(4, 5): "s", (7, 5): "s"}),
    "CABEZA_P": INVIERNO_CABEZA_P,
    "CABEZA_P_PARPADEO": cambiar(INVIERNO_CABEZA_P, {(9, 5): "s"}),
    "CUERPO_F": INVIERNO_CUERPO_F,
    "CUERPO_F_PASO_IZQ": INVIERNO_PASO_IZQ,
    "CUERPO_F_PASO_DER": INVIERNO_PASO_DER,
    "BRAZO_F_IZQ": INVIERNO_BRAZO_F_IZQ, "BRAZO_F_DER": INVIERNO_BRAZO_F_DER,
    "TORSO_E": tras(_CORDERITO, moteado("d", "F", "C")),
    "TORSO_P": INVIERNO_TORSO_P,
}
for _n in BRAZOS_P:
    INVIERNO[_n] = tras(manga_larga("F", "d", "C"), moteado("d", "F", "C"))
INVIERNO.update(pantalon_ancho("P", "U", "Q", "w", "W", cargo=True))   # zapatillas blancas

# ======================================================================
#  JOBS (pool y bowling): top negro corto con florcitas blancas, de mangas
#  cortitas y anudado adelante (las tiras del nudo cuelgan sobre la pollera);
#  pollera blanca larga hasta los tobillos, con un volado abajo; cadenita con
#  dije dorado; gomita negra en la muñeca; zapatillas blancas (el calzado no
#  se ve en la foto). No usa colores nuevos: el negro es el de los borcegos.
# ======================================================================
JOBS_CUERPO_F = g("""
..HHHSssSHHD..
.jHHjyssyjHDJ.
jjHHjsyysjHDJJ
..HhjjsYjjHD..
..HhwjjjwJHD..
..HhjjwjjJHD..
..HHjwjjwJHD..
..HHsJjjJSHD..
..DHssjjsSDD..
....ssjwsS....
...wwwjjwwW...
...wwwwjwwW...
...wwwjwwwW...
""")
# el pelo se hamaca igual que siempre, pero al lado de la cintura no hay tela
JOBS_PASO_IZQ = cambiar(JOBS_CUERPO_F, {(2, 9): "D", (3, 9): "D", (10, 8): ".", (11, 8): "."})
JOBS_PASO_DER = cambiar(JOBS_CUERPO_F, {(10, 9): "D", (11, 9): "D", (3, 8): ".", (2, 8): "."})
# manguita de 3 filas; la gomita va en la muñeca de la izquierda de quien mira
JOBS_BRAZO_F_IZQ = ["ij", "jw", "jJ", "ss", "ss", "ss", "ss", "ss", "JJ", "ss", "sS"]
JOBS_BRAZO_F_DER = ["JJ", "wJ", "JJ", "sS", "sS", "sS", "sS", "sS", "sS", "sS", "SS"]
# la pollera baja hasta los tobillos (filas 28..43), con la costura del volado
JOBS_POLLERA_F = g("""
...wwwwwwwW...
...wwwwwwwW...
..wwwwwwwwwW..
..wwwwwwwwwW..
..wwwwWwwwwW..
..wwwwWwwwwW..
..wwwwWwwWwW..
..wwwwWwwWwW..
..wwwwWwwWwW..
..wwwwWwwWwW..
..WcWWcWWcWW..
.wwwwwwwwWwWW.
.wwwwWwwwWwwW.
.wwwwWwwwwwwW.
.wwwwWwwwwwwW.
.WcWWcWWcWWcW.
""")
# de espaldas casi todo lo tapa el pelo: se ven las manguitas y el arranque
# de la pollera
JOBS_TORSO_E = g("""
..............
.jjjjjjjjjjjJ.
jjjwjjjjwjjjJJ
..jjjwjjjjjJ..
..jwjjjjwjjJ..
..jjjjwjjjjJ..
..jjwjjjjwjJ..
...sssssssS...
...sssssssS...
....sssssS....
...wwwwwwwW...
...wwwwwwwW...
...wwwwwwwW...
""")
# de perfil: escote con la cadenita, el nudo adelante y las tiras colgando
JOBS_TORSO_P = g("""
...SSs.
.jjjjs.
jjjjwjy
jwjjjjJ
jjjwjjJ
jjwjjjJ
jjjjwjJ
.SSsjjJ
.SSsssj
.SSsssw
wwwwwWj
wwwwwWj
wwwwwWW
""")
JOBS_POLLERA_P = g("""
..wwwwwwW.
..wwwwwwW.
..wwwwwwW.
..wwwwwwW.
.wwwwwwwW.
.wwwwwwwW.
.wwwwWwwW.
.wwwwWwwW.
.wwwwWwwW.
.wwwwWwwWW
.cWWcWWcWW
wwwwwWwwwW
wwwwwWwwwW
wwwwwwwwwW
wwwwwwwwwW
WcWWcWWcWc
""")

_PIEL_PIERNA = str.maketrans({"l": "s", "b": "s", "B": "S"})
_TELA_PIERNA = str.maketrans({"l": "w", "b": "w", "B": "W", "s": "w", "S": "W"})
_ZAPA_ARRIBA = str.maketrans({"l": "w", "b": "w", "B": "W"})
_ZAPA_SUELA = str.maketrans({"l": "W", "b": "W", "B": "c"})


def zapatillas(n_zapa=2, tapada=False):
    """Pierna con zapatilla blanca: las últimas `n_zapa` filas pintadas son la
    zapatilla (la de más abajo, la suela) y el resto queda de piel. Con
    `tapada` la pollera larga cubre la pierna (sentada): todo tela menos el
    tobillo, la fila de arriba de la zapatilla."""
    def f(grilla):
        pintadas = _filas_pintadas(grilla)
        zapa, suela = set(pintadas[-n_zapa:]), pintadas[-1]
        tobillo = pintadas[-n_zapa - 1]
        out = []
        for i, fila in enumerate(grilla):
            if i == suela:
                out.append(fila.translate(_ZAPA_SUELA))
            elif i in zapa:
                out.append(fila.translate(_ZAPA_ARRIBA))
            elif tapada and i != tobillo:
                out.append(fila.translate(_TELA_PIERNA))
            else:
                out.append(fila.translate(_PIEL_PIERNA))
        return out
    return f


def manga_corta(base, sombra, punto, gomita=None, n_manga=3):
    """Brazo de perfil con manguita de `n_manga` filas (con un puntito del
    estampado) y el resto del brazo al aire. `gomita`: color de la gomita de
    la muñeca, justo arriba de la mano (si el antebrazo se ve entero)."""
    def f(grilla):
        con_piel = [i for i, fila in enumerate(grilla) if "s" in fila or "S" in fila]
        tela = str.maketrans({"u": base, "t": base, "T": sombra})
        piel = str.maketrans({"u": "s", "t": "s", "T": "S"})
        out = [fila.translate(tela if i < n_manga else piel) for i, fila in enumerate(grilla)]
        k = out[n_manga - 1].find(base)
        if k >= 0 and out[n_manga - 1][k + 1:k + 2] == base:
            out[n_manga - 1] = out[n_manga - 1][:k + 1] + punto + out[n_manga - 1][k + 2:]
        if gomita and len(con_piel) >= 4:
            i = con_piel[-3]
            out[i] = out[i].translate(str.maketrans({"s": gomita, "S": gomita}))
        return out
    return f


JOBS = {
    "CUERPO_F": JOBS_CUERPO_F,
    "CUERPO_F_PASO_IZQ": JOBS_PASO_IZQ,
    "CUERPO_F_PASO_DER": JOBS_PASO_DER,
    "BRAZO_F_IZQ": JOBS_BRAZO_F_IZQ, "BRAZO_F_DER": JOBS_BRAZO_F_DER,
    "POLLERA_F": JOBS_POLLERA_F,
    "PIERNA_F_IZQ": zapatillas(), "PIERNA_F_DER": zapatillas(),
    "TORSO_E": JOBS_TORSO_E,
    "TORSO_P": JOBS_TORSO_P,
    "POLLERA_P": JOBS_POLLERA_P,
}
for _n in BRAZOS_P:
    JOBS[_n] = manga_corta("j", "J", "w", gomita="J")
for _n in PIERNAS_P:
    JOBS[_n] = zapatillas()
JOBS["PIERNA_P_EMPUJE"] = zapatillas(3)
JOBS["PIERNA_SENTADA"] = zapatillas(tapada=True)
JOBS["PIERNA_BANCO"] = zapatillas(tapada=True)

# ======================================================================
#  ARECO (día de invierno, en el taller del pintor; foto
#  referencias/areco/taller_pintor.jpg): campera inflable azul casi negro,
#  de cuello alto que le tapa el mentón; el pelo suelto por encima; anteojos
#  de sol NEGROS apoyados en la cabeza; aros dorados. El pantalón negro y
#  las botas oscuras son inventados (en la foto no se ven).
#  Colores: I sombra (las costuras del acolchado), A base, v luz.
# ======================================================================
# marco negro en vez de carey, un aro dorado a cada lado de la cara y, en la
# última fila, el cuello de la campera donde iba el mentón
ARECO_CABEZA_F = g("""
..hHHHHHHD..
.hHfLjjfLHD.
.hHLLHDLLHD.
.hHHssssHHD.
.HHssssssHD.
.HssEssEssD.
.HssEssEssD.
.HspsssspsD.
.HyssmmssyD.
.HHvAAAAIHD.
""")
ARECO_CABEZA_P = g("""
..hhHHHHHD..
.hhHHHjjLLL.
.hHHHHHHLfL.
.hHHHHHHsss.
.HHHHHHHses.
.HHHHHHssEs.
.HHHHDHssEs.
.HHHHDHspsss
.HHHHDHyssm.
.HHHHDHvAAA.
""")
# gajos del acolchado: una costura oscura cada 3 filas y un toque de luz en
# el borde de cada gajo
ARECO_CUERPO_F = g("""
..HHHvAAIHHD..
.vHHAvAAAAHDI.
vvHHAAAAAAHDII
..HhIIIIIIHD..
..HhvAAAAAHD..
..HhAAAAAAHD..
..HHIIIIIIHD..
..HHvAAAAAHD..
..DHAAAAAAID..
...IIIIIIII...
...vAAAAAAI...
...vAAAAAAI...
...IIIIIIII...
""")
ARECO_PASO_IZQ, ARECO_PASO_DER = pasos(ARECO_CUERPO_F, "I", "v")
ARECO_BRAZO_F_IZQ = ["vv", "vA", "II", "vA", "vA", "II", "vA", "vA", "II", "ss", "sS"]
ARECO_BRAZO_F_DER = ["II", "AI", "II", "AI", "AI", "II", "AI", "AI", "II", "sS", "SS"]
ARECO_TORSO_P = g("""
..vAAAI
.vAAAAI
vAAAAAI
IIIIIII
vAAAAAI
AAAAAAI
IIIIIII
vAAAAAI
AAAAAAI
IIIIIII
vAAAAAI
vAAAAII
IIIIIII
""")
_INFLABLE = {"u": "v", "t": "A", "T": "I"}


def acolchado(base, sombra, cada=3, desde=2):
    """Costuras de campera inflable: una fila de cada `cada` pasa a sombra."""
    def f(grilla):
        return [fila.replace(base, sombra) if i % cada == desde else fila
                for i, fila in enumerate(grilla)]
    return f


ARECO = {
    "CABEZA_F": ARECO_CABEZA_F,
    "CABEZA_F_PARPADEO": cambiar(ARECO_CABEZA_F, {(4, 5): "s", (7, 5): "s"}),
    "CABEZA_P": ARECO_CABEZA_P,
    "CABEZA_P_PARPADEO": cambiar(ARECO_CABEZA_P, {(9, 5): "s"}),
    "CUERPO_F": ARECO_CUERPO_F,
    "CUERPO_F_PASO_IZQ": ARECO_PASO_IZQ,
    "CUERPO_F_PASO_DER": ARECO_PASO_DER,
    "BRAZO_F_IZQ": ARECO_BRAZO_F_IZQ, "BRAZO_F_DER": ARECO_BRAZO_F_DER,
    "TORSO_E": tras(_INFLABLE, acolchado("A", "I", desde=0)),
    "TORSO_P": ARECO_TORSO_P,
}
for _n in BRAZOS_P:
    ARECO[_n] = tras(manga_larga("v", "A", "I"), acolchado("A", "I"))
# pantalón negro (cálido, para que se despegue del azul de la campera) y
# botas oscuras: inventados
ARECO.update(pantalon_ancho("j", "j", "J", "i", "j"))

ROPAS = {
    "diario": {},
    "chaco": CHACO,
    "madero": MADERO,
    "grupo": GRUPO,
    "invierno": INVIERNO,
    "jobs": JOBS,
    "areco": ARECO,
}
