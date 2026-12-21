#!/usr/bin/env python3
"""Rena -- sprites 24x48 (y los retratos 96x96, que están en rena_retratos.py).

Regenera todo con:  python3 arte/fuentes/rena.py

Misma técnica que duna.py: cada parte es una grilla de letras (cada letra es un
color de PALETA) y los cuadros se arman pegando partes con corrimientos, así la
cabeza es la misma píxel a píxel en toda la animación.

Dos diferencias con Duna:
  * las grillas NO llevan contorno: se dibuja solo al final (`contornear`),
    1 px por fuera de la silueta. Así las partes se pueden mover sin dejar
    líneas oscuras adentro del dibujo. Un hueco de 1 px entre dos partes
    (brazo y cuerpo) se llena solo de contorno y las separa.
  * las partes son grillas angostas que se pegan en (x, y) del cuadro.

Escala (v2): cuadro de 24x48, Rena mide 44 px (contorno de la fila 4 a la 47)
y su cintura queda en la fila CINTURA, a la altura de las puntas de las orejas
de Duna (24x24) parada al lado.

Ropa: la de "Diario" de la ficha (remera marrón oversize, pollera blanca con
volados, botas de lluvia verdes) con los anteojos de sol redondos SOBRE la
cabeza, para que se le vean los ojos.

Otras ropas (20/12/2026): las de "Ropa por época" de la ficha están en
rena_ropas.py (chaco, madero, grupo, invierno, jobs, areco). Este mismo archivo se vuelve
a ejecutar una vez por ropa con la variable ROPA puesta (ver `hojas_de_ropa`):
`_vestir` cambia las partes de ropa justo antes de armar los cuadros, y el
cuerpo, la cabeza y las animaciones son los mismos. Salen en
personajes/rena_<ropa>/rena_<ropa>_<animacion>_<direccion>.png.
  python3 arte/fuentes/rena.py            todo (diario + ropas + preview)
  python3 arte/fuentes/rena.py chaco      sólo esa ropa
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duna import cambiar, hoja, ampliar, CREMA, TINTA  # noqa: E402
from duna import gif_animaciones  # noqa: E402
from rena_ropas import ROPAS, PALETA_ROPAS, OSCURECER_ROPAS  # noqa: E402

# Qué ropa se está armando. Importado o ejecutado normal es "diario";
# `hojas_de_ropa` vuelve a ejecutar el archivo con ROPA ya definida.
ROPA = globals().get("ROPA", "diario")

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "personajes" / "rena"
ANCHO, ALTO = 24, 48
ESCALA = 6
CINTURA = 25          # fila de la cintura (para comparar con Duna)

PALETA = {
    ".": None,
    "o": "#2e1f1f",                                   # contorno
    # pelo cobrizo (v2, menos naranja): sombra, base, luz
    "D": "#9a4526", "H": "#c86a34", "h": "#e59356",
    # piel (la de la guía), rubor/pecas y boca
    "s": "#f6d3b8", "S": "#e8b096", "p": "#eeb09a", "m": "#d4857a",
    "E": "#4a2f2a",                                   # ojos
    "e": "#a06a48",                                   # cejas castañas
    # anteojos de sol: marco carey/ámbar, lente oscuro y su reflejo
    "g": "#c9772e", "G": "#f2b544", "L": "#3a2622", "f": "#8f6048",
    # remera marrón: sombra, base, luz
    "T": "#5e4030", "t": "#80583f", "u": "#9c7452",
    "y": "#f2c14e",                                   # cadenita
    # pollera blanca
    "w": "#fff8e8", "W": "#f3e6cf", "c": "#d8bd9c",
    # botas de lluvia verde oliva: sombra, base, brillo
    "B": "#4a5a2c", "b": "#6f8440", "l": "#a3b062",
}
assert not set(PALETA) & set(PALETA_ROPAS), "letra repetida entre PALETA y PALETA_ROPAS"
PALETA.update(PALETA_ROPAS)       # colores de las otras ropas (diario no los usa)
RGBA = {c: (None if v is None else tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        for c, v in PALETA.items()}


def grilla(texto):
    filas = texto.strip("\n").split("\n")
    ancho = len(filas[0])
    for i, f in enumerate(filas):
        assert len(f) == ancho, f"fila {i} mide {len(f)}, no {ancho}: {f!r}"
        for ch in f:
            assert ch in RGBA, f"color desconocido {ch!r} en fila {i}"
    return filas


def pegar(img, g, x=0, y=0):
    for j, fila in enumerate(g):
        for i, ch in enumerate(fila):
            col = RGBA[ch]
            if col is None:
                continue
            px, py = x + i, y + j
            if 0 <= px < img.width and 0 <= py < img.height:
                img.putpixel((px, py), col)


def contornear(img):
    """Contorno de 1 px por fuera de la silueta (vecinos en cruz)."""
    w, h = img.size
    src = img.load()
    out = img.copy()
    for y in range(h):
        for x in range(w):
            if src[x, y][3]:
                continue
            for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= qx < w and 0 <= qy < h and src[qx, qy][3]:
                    out.putpixel((x, y), RGBA["o"])
                    break
    return out


def cuadro(*capas):
    img = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    for capa in capas:
        if capa is None:
            continue
        g, x, y = capa if isinstance(capa, tuple) else (capa, 0, 0)
        pegar(img, g, x, y)
    return contornear(img)


_VESTIDAS = set()


def _vestir(g):
    """Cambia en `g` (los globals del módulo) las partes que la ropa actual
    redefine. Se llama después de definir cada grupo de partes y antes de las
    funciones que arman los cuadros. Con ROPA == "diario" no hace nada."""
    for nombre, v in ROPAS[ROPA].items():
        if nombre not in g or nombre in _VESTIDAS:
            continue
        if isinstance(v, dict):                      # la misma parte, recoloreada
            t = str.maketrans(v)
            nueva = [f.translate(t) for f in g[nombre]]
        elif callable(v):
            nueva = v(g[nombre])
        else:
            nueva = list(v)
        g[nombre] = grilla("\n".join(nueva))          # valida letras y ancho
        _VESTIDAS.add(nombre)


def lejana(g):
    """La misma pierna, del lado de allá: más oscura."""
    t = str.maketrans({"b": "B", "l": "b", "s": "S", **OSCURECER_ROPAS})
    return [f.translate(t) for f in g]


# Filas del cuadro (48 de alto; el contorno ocupa la 4 y la 47):
#   cabeza 5..14 · cuello 15 · remera 16..27 · pollera 28..33
#   piernas 34..37 · botas 38..46
Y_CABEZA, Y_CUERPO, Y_BRAZOS, Y_POLLERA, Y_PIERNAS = 5, 15, 17, 28, 34


def sin_filas(g, *quitar):
    return [f for i, f in enumerate(g) if i not in quitar]


# ======================================================================
#  DE FRENTE (abajo)
# ======================================================================
# Cabeza: 10 de ancho (columnas 7..16), 10 de alto. Va en x=6.
CABEZA_F = grilla("""
..hHHHHHHD..
.hHfLGGfLHD.
.hHLLHDLLHD.
.hHHssssHHD.
.HHssssssHD.
.HssEssEssD.
.HssEssEssD.
.HspsssspsD.
.HHssmmssHD.
.HHHssssHHD.
""")
CABEZA_F_PARPADEO = cambiar(CABEZA_F, {(4, 5): "s", (7, 5): "s"})

# cuello y remera, con los dos mechones cayendo por delante de los hombros.
# Va en x=5 (columnas 5..18). Los brazos van aparte.
CUERPO_F = grilla("""
..HHHSssSHHD..
.uHHtyssytHDT.
uuHHttyyttHDTT
..HhttttttHD..
..HhttttttHD..
..HhttttttHD..
..HHttttttHD..
..HHttttttHD..
..DHuttttTDD..
...uttttttT...
...uttttttT...
...utttttTT...
...TTTTTTTT...
""")
# al caminar el pelo se hamaca: un mechón queda 1 px más largo y el otro más corto
CUERPO_F_PASO_IZQ = cambiar(CUERPO_F, {(2, 9): "D", (3, 9): "D", (10, 8): "T", (11, 8): "."})
CUERPO_F_PASO_DER = cambiar(CUERPO_F, {(10, 9): "D", (11, 9): "D", (3, 8): "u", (2, 8): "."})

BRAZO_F_IZQ = grilla("""
uu
ut
ut
ut
uT
ss
ss
ss
ss
ss
sS
""")
BRAZO_F_DER = grilla("""
TT
tT
tT
tT
TT
sS
sS
sS
sS
sS
SS
""")

POLLERA_F = grilla("""
..wwwwwwwwwW..
.wwwwwwwwwwWW.
.WcWWcWWcWWcW.
wwwwwwwwwwwwWW
wwWwwwWwwwWwwW
WcWWcWWcWWcWWc
""")

PIERNA_F_IZQ = grilla("""
.SSs
.sss
.sss
.sss
.lbb
.lbB
.lbB
.lbB
.lbB
.lbB
.lbB
lbbB
bbBB
""")
PIERNA_F_DER = grilla("""
SSS.
ssS.
ssS.
ssS.
lbB.
lbB.
lbB.
lbB.
lbB.
lbB.
lbB.
lbbB
bbBB
""")


_vestir(globals())


def frente(dy=0, corta_izq=0, corta_der=0, brazos=0, cabeza=CABEZA_F, cuerpo=CUERPO_F):
    """corta_*: px que se acorta esa pierna (la que está atrás/en el aire).
    brazos: +1 adelanta el brazo izquierdo (de quien mira), -1 el derecho."""
    izq = sin_filas(PIERNA_F_IZQ, *range(1, 1 + corta_izq))
    der = sin_filas(PIERNA_F_DER, *range(1, 1 + corta_der))
    b_izq = BRAZO_F_IZQ if brazos >= 0 else sin_filas(BRAZO_F_IZQ, 6)
    b_der = BRAZO_F_DER if brazos <= 0 else sin_filas(BRAZO_F_DER, 6)
    return cuadro((izq, 7, Y_PIERNAS), (der, 13, Y_PIERNAS),
                  (POLLERA_F, 5, Y_POLLERA + dy),
                  (cuerpo, 5, Y_CUERPO + dy),
                  (b_izq, 5, Y_BRAZOS + dy + (brazos > 0)),
                  (b_der, 17, Y_BRAZOS + dy + (brazos < 0)),
                  (cabeza, 6, Y_CABEZA + dy))


QUIETA_ABAJO = [
    frente(),
    frente(1, cabeza=CABEZA_F_PARPADEO),
]
CAMINA_ABAJO = [
    frente(1, 0, 2, -1, cuerpo=CUERPO_F_PASO_IZQ),
    frente(0, 0, 1, 0),
    frente(1, 2, 0, 1, cuerpo=CUERPO_F_PASO_DER),
    frente(0, 1, 0, 0),
]

# ======================================================================
#  DE ESPALDAS (arriba)
# ======================================================================
# De atrás es casi todo pelo: una cortina cobriza hasta la cintura.
CABEZA_E = grilla("""
..hHHHDHHD..
.hhHhHDHHDD.
.hHHhHHHDHD.
.hHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
.HHHhHHHDHD.
""")
TORSO_E = grilla("""
..............
.uttttttttttT.
uuttttttttttTT
..tttttttttT..
..tttttttttT..
..tttttttttT..
..tttttttttT..
..tttttttttT..
..tttttttttT..
...uttttttT...
...uttttttT...
...utttttTT...
...TTTTTTTT...
""")
# la cortina de pelo sobre la espalda (se pega aparte para poder hamacarla); x=7
PELO_E = grilla("""
HHHhHHHDHD
HHHhHHHDHD
hHHhHHHDHD
hHHhHHHDHD
hHhHHHDHHD
hHhHHHDHHD
HHhHHHDHDD
HHhHHDHHDD
DHhHHDHHD.
.DH.HD.DD.
""")
N_PELO_FIJO = 5      # filas de arriba de la cortina que no se hamacan


_vestir(globals())


def espaldas(dy=0, corta_izq=0, corta_der=0, brazos=0, dx_pelo=0):
    izq = sin_filas(PIERNA_F_IZQ, *range(1, 1 + corta_izq))
    der = sin_filas(PIERNA_F_DER, *range(1, 1 + corta_der))
    b_izq = BRAZO_F_IZQ if brazos >= 0 else sin_filas(BRAZO_F_IZQ, 6)
    b_der = BRAZO_F_DER if brazos <= 0 else sin_filas(BRAZO_F_DER, 6)
    return cuadro((izq, 7, Y_PIERNAS), (der, 13, Y_PIERNAS),
                  (POLLERA_F, 5, Y_POLLERA + dy),
                  (TORSO_E, 5, Y_CUERPO + dy),
                  (b_izq, 5, Y_BRAZOS + dy + (brazos > 0)),
                  (b_der, 17, Y_BRAZOS + dy + (brazos < 0)),
                  (PELO_E[N_PELO_FIJO:], 7 + dx_pelo, Y_CUERPO + N_PELO_FIJO + dy),
                  (PELO_E[:N_PELO_FIJO], 7, Y_CUERPO + dy),
                  (CABEZA_E, 6, Y_CABEZA + dy))


QUIETA_ARRIBA = [espaldas(), espaldas(1)]
CAMINA_ARRIBA = [
    espaldas(1, 0, 2, -1, 0),
    espaldas(0, 0, 1, 0, 1),
    espaldas(1, 2, 0, 1, 0),
    espaldas(0, 1, 0, 0, -1),
]

# ======================================================================
#  DE PERFIL (derecha)
# ======================================================================
# x=6: cráneo en las columnas 7..16, la nariz sobresale en la 17.
CABEZA_P = grilla("""
..hhHHHHHD..
.hhHHHGGLLL.
.hHHHHHHLfL.
.hHHHHHHsss.
.HHHHHHHses.
.HHHHHHssEs.
.HHHHDHssEs.
.HHHHDHspsss
.HHHHDHHssm.
.HHHHDHHsss.
""")
CABEZA_P_PARPADEO = cambiar(CABEZA_P, {(9, 5): "s"})
# cuello y remera; x=10
TORSO_P = grilla("""
...SSs.
.ttttT.
ttttttT
ttttttT
ttttttT
ttttttT
ttttttT
ttttttT
ttttttT
ttttttT
ttttttT
ttttTTT
TTTTTTT
""")
# x=8
POLLERA_P = grilla("""
..wwwwwwW.
.wwwwwwwWW
.cWWcWWcWW
wwwwwwwwwW
wwWwwwWwwW
cWWcWWcWWc
""")
# el pelo que cae por la espalda, aparte para que quede atrás al caminar; x=7
PELO_P = grilla("""
HHHDH
hHHDH
hHHDH
hHHDH
hHHD.
hHHD.
HHHD.
HHDD.
.HD..
.D...
""")
# brazos de perfil; x=11
BRAZO_P = grilla("""
.uu...
.uuT..
.uuT..
.uuT..
.uTT..
..sS..
..sS..
..sS..
..sS..
..sS..
..ss..
""")
BRAZO_P_ADELANTE = grilla("""
.uu...
.uuT..
.uuT..
..uuT.
..uTT.
...sS.
...sS.
....sS
....sS
....ss
......
""")
BRAZO_P_ATRAS = grilla("""
.uu...
.uuT..
.uuT..
uuT...
uTT...
sS....
sS....
sS....
ss....
......
......
""")
# piernas de perfil: la cadera está en las columnas 4..6 de la grilla; x=8
PIERNA_P_RECTA = grilla("""
....SSs.....
....sss.....
....sss.....
....sss.....
....lbB.....
....lbB.....
....lbB.....
....lbB.....
....lbB.....
....lbB.....
....lbB.....
....lbbbb...
....bBBBB...
""")
PIERNA_P_ADELANTE = grilla("""
....SSs.....
....sss.....
.....sss....
.....sss....
.....lbB....
.....lbB....
......lbB...
......lbB...
......lbB...
.......lbB..
.......lbB.b
.......lbbbb
.......bBBB.
""")
PIERNA_P_ATRAS = grilla("""
....SSs.....
....sss.....
...sss......
...sss......
...lbB......
..lbB.......
..lbB.......
..lbB.......
.lbB........
.lbB........
lbbB........
lbbbb.......
.BBBB.......
""")
PIERNA_P_ALZADA = grilla("""
....SSs.....
....sss.....
....sss.....
....sss.....
....lbB.....
....lbB.....
...lbbB.....
...lbB......
..lbbB......
..lbBb......
..bBBbb.....
............
............
""")


_vestir(globals())


def perfil(dy=0, cerca=PIERNA_P_RECTA, lejos=PIERNA_P_RECTA, brazo=BRAZO_P,
           dx_pelo=0, cabeza=CABEZA_P):
    return cuadro((lejana(lejos), 7, Y_PIERNAS), (cerca, 8, Y_PIERNAS),
                  (POLLERA_P, 8, Y_POLLERA + dy),
                  (TORSO_P, 10, Y_CUERPO + dy),
                  (PELO_P[N_PELO_FIJO:], 7 + dx_pelo, Y_CUERPO + N_PELO_FIJO + dy),
                  (PELO_P[:N_PELO_FIJO], 7, Y_CUERPO + dy),
                  (brazo, 11, Y_BRAZOS + dy), (cabeza, 6, Y_CABEZA + dy))


QUIETA_DERECHA = [
    perfil(),
    perfil(1, cabeza=CABEZA_P_PARPADEO),
]
CAMINA_DERECHA = [
    perfil(1, PIERNA_P_ADELANTE, PIERNA_P_ATRAS, BRAZO_P_ATRAS, -1),
    perfil(0, PIERNA_P_RECTA, PIERNA_P_ALZADA, BRAZO_P, 0),
    perfil(1, PIERNA_P_ATRAS, PIERNA_P_ADELANTE, BRAZO_P_ADELANTE, -1),
    perfil(0, PIERNA_P_ALZADA, PIERNA_P_RECTA, BRAZO_P, 0),
]

# ======================================================================
#  ANIMACIONES NUEVAS (19/12/2026): correr y sentada de costado.
#  Todo lo de arriba queda como estaba.
# ======================================================================
def pierna_corta(g, n):
    """La pierna de frente acortada n px (levantada): primero se va la piel
    (hasta 3 filas) y después caña de la bota."""
    return sin_filas(g, *range(1, 1 + min(n, 3)), *range(5, 5 + max(0, n - 3)))


def brazo_doblado(g, piel):
    """Brazo de frente con el codo doblado: la manga y `piel` filas de antebrazo."""
    return g[:5] + g[5:4 + piel] + g[-1:]


# ---------- correr de frente y de espaldas ----------
# Cuatro cuadros: en el aire (todo sube 1 px, una pierna adelante y la otra
# bien recogida), apoyo (baja 1 px), y lo mismo con la otra pierna. Los
# brazos van doblados y se alternan al revés que las piernas.
def _partes_corre(dy, corta_izq, corta_der, brazos):
    y_p = Y_PIERNAS + min(dy, 0)          # en el aire las piernas suben con el cuerpo
    b_izq = brazo_doblado(BRAZO_F_IZQ, 3 if brazos > 0 else 2 if brazos == 0 else 1)
    b_der = brazo_doblado(BRAZO_F_DER, 3 if brazos < 0 else 2 if brazos == 0 else 1)
    return [(pierna_corta(PIERNA_F_IZQ, corta_izq), 7, y_p),
            (pierna_corta(PIERNA_F_DER, corta_der), 13, y_p),
            (POLLERA_F, 5, Y_POLLERA + dy)], [(b_izq, 5, Y_BRAZOS + dy), (b_der, 17, Y_BRAZOS + dy)]


def frente_corre(dy=0, corta_izq=0, corta_der=0, brazos=0, cuerpo=CUERPO_F):
    abajo, brazos_ = _partes_corre(dy, corta_izq, corta_der, brazos)
    return cuadro(*abajo, (cuerpo, 5, Y_CUERPO + dy), *brazos_, (CABEZA_F, 6, Y_CABEZA + dy))


def espaldas_corre(dy=0, corta_izq=0, corta_der=0, brazos=0, dx_pelo=0):
    abajo, brazos_ = _partes_corre(dy, corta_izq, corta_der, brazos)
    return cuadro(*abajo, (TORSO_E, 5, Y_CUERPO + dy), *brazos_,
                  (PELO_E[N_PELO_FIJO:], 7 + dx_pelo, Y_CUERPO + N_PELO_FIJO + dy),
                  (PELO_E[:N_PELO_FIJO], 7, Y_CUERPO + dy),
                  (CABEZA_E, 6, Y_CABEZA + dy))


CORRE_ABAJO = [
    frente_corre(-1, 0, 4, -1, CUERPO_F_PASO_IZQ),
    frente_corre(1, 0, 2, 0),
    frente_corre(-1, 4, 0, 1, CUERPO_F_PASO_DER),
    frente_corre(1, 2, 0, 0),
]
CORRE_ARRIBA = [
    espaldas_corre(-1, 0, 4, -1, 1),
    espaldas_corre(1, 0, 2, 0, 0),
    espaldas_corre(-1, 4, 0, 1, -1),
    espaldas_corre(1, 2, 0, 0, 0),
]

# ---------- correr de perfil ----------
# El tronco y la cabeza van 1 px adelantados (inclinada), el pelo queda atrás.
# zancada adelante (rodilla arriba): cadera en las columnas 6..8; va en x=6
PIERNA_P_ZANCADA = grilla("""
......SSs.......
......ssss......
.......ssss.....
........sslbB...
..........lbB...
..........lbB...
..........lbB...
...........lbB..
...........lbB..
...........lbbb.
...........bBBB.
................
................
""")
# la de atrás, con el talón arriba después de empujar: cadera en las columnas 10..12; x=2
PIERNA_P_EMPUJE = grilla("""
..........SSs...
..........sss...
.........sss....
.........sss....
........lbB.....
......llbbB.....
...llbbbbB......
..lbbbBB........
..lbB...........
...B............
................
................
................
""")
# la que pasa por abajo del cuerpo, con la rodilla adelante; x=8 como las de caminar
PIERNA_P_PASANDO = grilla("""
....SSs.....
....ssss....
.....sss....
.....sss....
.....lbB....
....lbbB....
....lbB.....
...lbbB.....
...lbB......
..lbbB......
..bBB.......
............
............
""")
# brazos doblados; x=11 (+1 de inclinación), como BRAZO_P
BRAZO_P_CORRE_ADELANTE = grilla("""
.uu.....
.uuT....
.uuT....
..uuT...
...uTss.
....sSs.
........
""")
BRAZO_P_CORRE_MEDIO = grilla("""
.uu.....
.uuT....
.uuT....
.uuT....
.uTT....
..ss....
..sSs...
...ss...
""")
# codo atrás: esta grilla va 2 px más a la izquierda (x=9 +1)
BRAZO_P_CORRE_ATRAS = grilla("""
...uu...
...uuT..
..uuT...
.uuT....
uuT.....
usS.....
.ssS....
""")


_vestir(globals())


def perfil_corre(dy=0, cerca=PIERNA_P_RECTA, x_cerca=8, lejos=PIERNA_P_RECTA, x_lejos=8,
                 brazo=BRAZO_P_CORRE_MEDIO, x_brazo=11, dx_pelo=-1):
    y_p = Y_PIERNAS + min(dy, 0)
    return cuadro((lejana(lejos), x_lejos - 1, y_p), (cerca, x_cerca, y_p),
                  (POLLERA_P, 8, Y_POLLERA + dy),
                  (TORSO_P, 11, Y_CUERPO + dy),
                  (PELO_P[N_PELO_FIJO:], 7 + dx_pelo, Y_CUERPO + N_PELO_FIJO + dy),
                  (PELO_P[:N_PELO_FIJO], 8, Y_CUERPO + dy),
                  (brazo, x_brazo + 1, Y_BRAZOS + dy), (CABEZA_P, 7, Y_CABEZA + dy))


CORRE_DERECHA = [
    perfil_corre(-1, PIERNA_P_ZANCADA, 6, PIERNA_P_EMPUJE, 2, BRAZO_P_CORRE_ATRAS, 9, -1),
    perfil_corre(1, PIERNA_P_RECTA, 8, PIERNA_P_PASANDO, 8, BRAZO_P_CORRE_MEDIO, 11, 0),
    perfil_corre(-1, PIERNA_P_EMPUJE, 2, PIERNA_P_ZANCADA, 6, BRAZO_P_CORRE_ADELANTE, 11, -1),
    perfil_corre(1, PIERNA_P_PASANDO, 8, PIERNA_P_RECTA, 8, BRAZO_P_CORRE_MEDIO, 11, 0),
]

# ---------- sentada de costado ----------
# En el piso (pasto): la cola apoya en la fila 46, las rodillas arriba y la
# mano sobre la rodilla. Todo el cuerpo va 3 px a la izquierda para que entren
# las piernas. En el banco: los muslos horizontales y las botas colgando; el
# asiento del banco tiene que quedar en la fila Y_ASIENTO_BANCO.
POLLERA_SENTADA = grilla("""
........wwW....
......wwwwwW...
....wwwwwwWcW..
..wwwwwwwcWW...
.wwwwwwwWWc....
wwWwwwWwwW.....
cWWcWWcWWc.....
""")
# rodilla arriba y bota apoyada; x=14, y=36
PIERNA_SENTADA = grilla("""
....ss...
...sslbB.
..ss.lbB.
.....lbB.
.....lbB.
.....lbB.
.....lbB.
.....lbB.
.....lbB.
.....lbbb
.....bBBB
""")
BRAZO_SENTADA = grilla("""
.uu.......
.uuT......
.uuT......
..uuT.....
..uuTT....
....ssss..
......sSs.
""")


_vestir(globals())


def sentada_piso(dy=0, cabeza=CABEZA_P):
    dx, y0 = -3, 15            # corrimiento de todo el cuerpo respecto de parada
    return cuadro((lejana(PIERNA_SENTADA), 13, 35), (POLLERA_SENTADA, 5, 40),
                  (PIERNA_SENTADA, 14, 36),
                  (TORSO_P, 10 + dx, Y_CUERPO + y0 + dy),
                  (PELO_P, 7 + dx, Y_CUERPO + y0 + dy),
                  (BRAZO_SENTADA, 11 + dx, Y_BRAZOS + y0 + dy),
                  (cabeza, 6 + dx, Y_CABEZA + y0 + dy))


SENTADA_DERECHA = [sentada_piso(), sentada_piso(1, CABEZA_P_PARPADEO)]

Y_ASIENTO_BANCO = 38           # fila del cuadro donde va el asiento (10 px sobre el piso)
POLLERA_BANCO = grilla("""
..wwwwwwwwwW..
.wwwwwwwwwwwW.
.cWWcWWcWWcWW.
wwwwwwwwwwwwwW
wWwwwWwwwWwwWc
""")
# rodilla y bota colgando; x=15, y=34
PIERNA_BANCO = grilla("""
..ss..
..sss.
..sss.
..lbB.
..lbB.
..lbB.
..lbB.
..lbB.
..lbB.
..lbB.
..lbbb
..bBBB
""")


_vestir(globals())


def sentada_banco(dy=0, cabeza=CABEZA_P):
    dx, y0 = -3, 5
    return cuadro((lejana(PIERNA_BANCO), 14, 34), (PIERNA_BANCO, 15, 35),
                  (POLLERA_BANCO, 5, 33),
                  (TORSO_P, 10 + dx, Y_CUERPO + y0 + dy),
                  (PELO_P, 7 + dx, Y_CUERPO + y0 + dy),
                  (BRAZO_P_ADELANTE, 11 + dx, Y_BRAZOS + y0 + dy),
                  (cabeza, 6 + dx, Y_CABEZA + y0 + dy))


SENTADA_BANCO_DERECHA = [sentada_banco(), sentada_banco(1, CABEZA_P_PARPADEO)]

# ---------- sentada de espaldas (mirando el cielo desde un banco) ----------
# Agregada el 19/12/2026, igual que oco_sentado_espaldas. Vista de atrás:
# cabeza, la cortina de pelo, la espalda, los brazos a los costados y la
# pollera apoyada en el asiento (cola en la fila 37, asiento en la
# Y_ASIENTO_BANCO). De ahí para abajo no se dibuja nada: las piernas cuelgan
# del otro lado y las tapa el banco. El respaldo, si lo hay, lo dibuja la
# escena POR DELANTE. Dos cuadros: respiración (espalda y cabeza bajan 1 px).
# la pollera abierta sobre el asiento; x=5, y=33
POLLERA_BANCO_E = grilla("""
..wwwwwwwwwW..
.wwwwwwwwwwWW.
.WcWWcWWcWWcW.
wwwwwwwwwwwwWW
WcWWcWWcWWcWWc
""")


_vestir(globals())


def sentada_espaldas(dy=0):
    y0 = 5
    return cuadro((TORSO_E, 5, Y_CUERPO + y0 + dy),
                  (POLLERA_BANCO_E, 5, 33),
                  (BRAZO_F_IZQ, 5, Y_BRAZOS + y0 + dy), (BRAZO_F_DER, 17, Y_BRAZOS + y0 + dy),
                  (PELO_E, 7, Y_CUERPO + y0 + dy),
                  (CABEZA_E, 6, Y_CABEZA + y0 + dy))


SENTADA_ESPALDAS = [sentada_espaldas(), sentada_espaldas(1)]

NUEVAS = {
    "rena_sentada_espaldas": SENTADA_ESPALDAS,
    "rena_corre_abajo": CORRE_ABAJO,
    "rena_corre_arriba": CORRE_ARRIBA,
    "rena_corre_derecha": CORRE_DERECHA,
    "rena_sentada_derecha": SENTADA_DERECHA,
    "rena_sentada_banco_derecha": SENTADA_BANCO_DERECHA,
}

# ======================================================================
#  RETRATOS 96x96 (calcados de las fotos, en rena_retratos.py)
# ======================================================================
from rena_retratos import RETRATOS  # noqa: E402

# ======================================================================
#  SALIDA
# ======================================================================
HOJAS = {
    "rena_quieta_abajo": QUIETA_ABAJO,
    "rena_camina_abajo": CAMINA_ABAJO,
    "rena_quieta_arriba": QUIETA_ARRIBA,
    "rena_camina_arriba": CAMINA_ARRIBA,
    "rena_quieta_derecha": QUIETA_DERECHA,
    "rena_camina_derecha": CAMINA_DERECHA,
}
HOJAS.update(NUEVAS)

# Con otra ropa los archivos llevan el prefijo de su carpeta: rena_chaco_...
PREFIJO = "rena" if ROPA == "diario" else f"rena_{ROPA}"
if ROPA != "diario":
    assert _VESTIDAS == set(ROPAS[ROPA]), f"partes sin usar: {set(ROPAS[ROPA]) - _VESTIDAS}"
    HOJAS = {PREFIJO + n[len("rena"):]: c for n, c in HOJAS.items()}


def hojas_de_ropa(ropa):
    """{nombre de archivo sin .png: [cuadros]} de Rena con esa ropa."""
    if ropa == ROPA:
        return HOJAS
    import runpy
    return runpy.run_path(str(Path(__file__).resolve()), init_globals={"ROPA": ropa},
                          run_name="rena_ropa")["HOJAS"]


def guardar_ropa(ropa):
    """Escribe el set completo de hojas en personajes/rena_<ropa>/."""
    carpeta = RAIZ / "personajes" / f"rena_{ropa}"
    carpeta.mkdir(parents=True, exist_ok=True)
    cuadros = hojas_de_ropa(ropa)
    for n, c in cuadros.items():
        hoja(c).save(carpeta / f"{n}.png")
    return cuadros


def preview_ropas(por_ropa):
    """Las ropas lado a lado: arriba quietas de frente, abajo de perfil."""
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    w, h = ANCHO * ESCALA, ALTO * ESCALA
    img = Image.new("RGBA", (len(por_ropa) * (w + margen) + margen,
                             2 * (h + margen) + alto_rotulo + margen), CREMA)
    d = ImageDraw.Draw(img)
    for i, (ropa, cuadros) in enumerate(por_ropa.items()):
        x = margen + i * (w + margen)
        pre = "rena" if ropa == "diario" else f"rena_{ropa}"
        d.text((x, margen), ropa, fill=TINTA, font=fuente)
        for j, anim in enumerate(("quieta_abajo", "quieta_derecha")):
            b = ampliar(cuadros[f"{pre}_{anim}"][0], ESCALA)
            img.paste(b, (x, margen + alto_rotulo + j * (h + margen)), b)
    return img


# Ropas con vista previa propia: {ropa: la ropa parecida que va al lado}.
PREVIEW_JUNTO_A = {"jobs": "madero"}


def preview_junto_a(ropa, otra, escala=4):
    """personajes/rena_<ropa>_preview.png: quieta y camina (abajo y derecha)
    de `ropa`, con los mismos cuadros de `otra` al lado para comparar."""
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    anims = ("quieta_abajo", "camina_abajo", "quieta_derecha", "camina_derecha")
    filas = []
    for anim in anims:
        filas.append([(f"rena_{r}_{anim}", ampliar(hoja(hojas_de_ropa(r)[f"rena_{r}_{anim}"]), escala))
                      for r in (ropa, otra)])
    W = max(sum(b.width + margen for _, b in f) for f in filas) + margen
    H = sum(max(b.height for _, b in f) + alto_rotulo + margen for f in filas) + margen
    img = Image.new("RGBA", (W, H), CREMA)
    d = ImageDraw.Draw(img)
    y = margen
    for f in filas:
        x = margen
        for n, b in f:
            d.text((x, y), n + ".png", fill=TINTA, font=fuente)
            img.paste(b, (x, y + alto_rotulo), b)
            x += max(b.width, 4 * ANCHO * escala) + margen
        y += max(b.height for _, b in f) + alto_rotulo + margen
    img.save(RAIZ / "personajes" / f"rena_{ropa}_preview.png")


def preview(hojas, retratos):
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    filas = [
        [(n, ampliar(hojas[n], ESCALA)) for n in ("rena_quieta_abajo", "rena_camina_abajo", "rena_quieta_arriba")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("rena_camina_arriba", "rena_quieta_derecha", "rena_camina_derecha")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("rena_corre_abajo", "rena_corre_derecha")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("rena_corre_arriba", "rena_sentada_derecha",
                                                  "rena_sentada_banco_derecha")],
    ]
    nombres = list(retratos)
    for i in range(0, len(nombres), 3):
        filas.append([(f"rena_retrato_{n}", ampliar(retratos[n], ESCALA)) for n in nombres[i:i + 3]])
    W = max(sum(b.width + margen for _, b in f) for f in filas) + margen
    H = sum(max(b.height for _, b in f) + alto_rotulo + margen for f in filas) + margen
    img = Image.new("RGBA", (W, H), CREMA)
    d = ImageDraw.Draw(img)
    y = margen
    for f in filas:
        x = margen
        for n, b in f:
            d.text((x, y), n + ".png", fill=TINTA, font=fuente)
            img.paste(b, (x, y + alto_rotulo), b)
            x += b.width + margen
        y += max(b.height for _, b in f) + alto_rotulo + margen
    return img


def gif_caminatas(ruta):
    caminatas = [CAMINA_ABAJO, CAMINA_DERECHA, CAMINA_ARRIBA]
    margen = 12
    cuadros = []
    for i in range(4):
        img = Image.new("RGBA", (len(caminatas) * (ANCHO * ESCALA + margen) + margen,
                                 ALTO * ESCALA + 2 * margen), CREMA)
        for j, c in enumerate(caminatas):
            b = ampliar(c[i], ESCALA)
            img.paste(b, (margen + j * (ANCHO * ESCALA + margen), margen), b)
        cuadros.append(img.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=64))
    cuadros[0].save(ruta, save_all=True, append_images=cuadros[1:], duration=150, loop=0)


def main():
    pedidas = sys.argv[1:]
    if pedidas:                                   # sólo las ropas nombradas
        for ropa in pedidas:
            assert ropa in ROPAS and ropa != "diario", f"ropa desconocida: {ropa}"
            guardar_ropa(ropa)
            print("Listo:", f"personajes/rena_{ropa}/")
            if ropa in PREVIEW_JUNTO_A:
                preview_junto_a(ropa, PREVIEW_JUNTO_A[ropa])
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    hojas = {n: hoja(c) for n, c in HOJAS.items()}
    for n, h in hojas.items():
        h.save(SALIDA / f"{n}.png")
    retratos = {n: f() for n, f in RETRATOS.items()}
    for n, r in retratos.items():
        r.save(SALIDA / f"rena_retrato_{n}.png")
    preview(hojas, retratos).save(SALIDA / "preview_rena.png")
    gif_caminatas(SALIDA / "preview_rena_camina.gif")
    gif_animaciones(SALIDA / "preview_rena_nuevas.gif",
                    [CORRE_ABAJO, CORRE_DERECHA, CORRE_ARRIBA, SENTADA_DERECHA, SENTADA_BANCO_DERECHA],
                    tam=(ANCHO, ALTO), escala=ESCALA)
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))
    por_ropa = {"diario": HOJAS}
    for ropa in ROPAS:
        if ropa != "diario":
            por_ropa[ropa] = guardar_ropa(ropa)
            print("Listo:", f"personajes/rena_{ropa}/")
    preview_ropas(por_ropa).save(RAIZ / "personajes" / "rena_ropas_preview.png")
    for ropa, otra in PREVIEW_JUNTO_A.items():
        preview_junto_a(ropa, otra)


if __name__ == "__main__":
    main()
