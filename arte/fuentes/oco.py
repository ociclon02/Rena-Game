#!/usr/bin/env python3
"""Oco -- sprites 24x48.

Regenera todo con:  python3 arte/fuentes/oco.py

Misma técnica y mismas convenciones que rena.py: cada parte es una grilla de
letras (cada letra es un color de PALETA), las grillas NO llevan contorno (lo
agrega `contornear` al final, 1 px por fuera de la silueta) y los cuadros se
arman pegando partes con corrimientos, así la cabeza es la misma píxel a píxel
en toda la animación.

Escala: Oco es el más alto y ocupa el cuadro entero (contorno de la fila 0 a
la 47, 48 px; Rena mide 44). La cintura le queda en la fila 23.

Ropa: la de "Diario" de la ficha, v2 del 19/12/2026, según la foto
referencias/oco/oco_ropa_base_buzo_crema.jpg: buzo crema/hueso con capucha,
bolsillo canguro y un estampado chiquito oscuro en el pecho; jean cargo ancho
azul medio con bolsillos a los costados de la pierna; zapatillas blancas con
detalles beige. (La v1 era un buzo gris que Oco no tiene, y los cordones con
el bolsillo armaban una carita triste en el pecho: por eso ya no hay cordones
y el bolsillo es una línea recta.)

Otras ropas: las de "Ropa por época" de la ficha están en oco_ropas.py (chaco,
madero, grupo, invierno, areco), con el mismo mecanismo que Rena: este archivo se
vuelve a ejecutar una vez por ropa con la variable ROPA puesta y `_vestir`
cambia las partes de ropa justo antes de armar los cuadros. Salen en
personajes/oco_<ropa>/oco_<ropa>_<animacion>_<direccion>.png.
  python3 arte/fuentes/oco.py            todo (diario + ropas + previews)
  python3 arte/fuentes/oco.py chaco      sólo esa ropa

Diferencias de silueta con Rena, a propósito, para que se lea "él":
  * buzo largo y holgado: tapa la cadera (llega a la fila 25) y la manga le
    cubre el brazo entero, sólo asoma la mano;
  * cara de 10 px de piel a la altura de los ojos (la de Rena tiene 8 porque
    el pelo le tapa los costados): cara redonda y orejas a la vista;
  * jean ancho: piernas de 4 px que se abren 1 px por debajo de las manos.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duna import cambiar, hoja, ampliar, CREMA, TINTA  # noqa: E402
from duna import gif_animaciones  # noqa: E402
from oco_ropas import ROPAS, PALETA_ROPAS, OSCURECER_ROPAS  # noqa: E402

# Qué ropa se está armando. Importado o ejecutado normal es "diario";
# `hojas_de_ropa` vuelve a ejecutar el archivo con ROPA ya definida.
ROPA = globals().get("ROPA", "diario")

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "personajes" / "oco"
ANCHO, ALTO = 24, 48
ESCALA = 6
CINTURA = 23          # fila de la cintura (para comparar con Rena y Duna)

PALETA = {
    ".": None,
    "o": "#2e1f1f",                                   # contorno
    # pelo castaño oscuro: sombra, base, luz
    "D": "#3f2823", "H": "#5c3729", "h": "#7e4e36",
    # piel (la de la guía), rubor y boca
    "s": "#f6d3b8", "S": "#e8b096", "p": "#eeb09a", "m": "#c8766c",
    "E": "#4a2f2a",                                   # ojos
    # buzo crema/hueso: sombra, base, luz
    "T": "#cdb088", "t": "#ecdcbc", "u": "#fbf0d8",
    "c": "#dcc7a0",                                   # capucha (un tono más tostado)
    # jean cargo azul medio: sombra, base, luz
    "J": "#4f6a9c", "j": "#6f8ec2", "l": "#97b3dc",
    # zapatillas: blanco, su sombra, detalle beige y suela
    "w": "#fff8e8", "W": "#f3e6cf", "v": "#d2b78f", "g": "#dcc7a0", "G": "#b99a72",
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
    t = str.maketrans({"l": "j", "j": "J", "w": "W", "g": "G", **OSCURECER_ROPAS})
    return [f.translate(t) for f in g]


def sin_filas(g, *quitar):
    return [f for i, f in enumerate(g) if i not in quitar]


# Filas del cuadro (48 de alto; el contorno ocupa la 0 y la 47):
#   cabeza 1..10 · cuello 11 · buzo 12..25 · jean 26..43 · zapatillas 44..46
Y_CABEZA, Y_CUERPO, Y_BRAZOS, Y_CADERA, Y_PIERNAS = 1, 11, 13, 26, 31

# ======================================================================
#  DE FRENTE (abajo)
# ======================================================================
# Cabeza: 10 de ancho (columnas 7..16), 10 de alto. Va en x=6.
# Pelo corto peinado hacia arriba y al costado (v2): volumen arriba, más alto
# del lado derecho de quien mira, y la frente despejada. Sonrisa cerrada de 2 px. (Se probaron cejas oscuras de
# 1 px: pegadas a los ojos le daban cara de enojado, igual que a Rena.)
CABEZA_F = grilla("""
....hhHHHD..
..hhHhHHHHD.
.hHHhHHHHHD.
.HhssssssHD.
.DssssssssD.
.SssEssEssS.
.SssEssEssS.
.spsssssspS.
.ssssmmssSS.
..ssssssSS..
""")
CABEZA_F_PARPADEO = cambiar(CABEZA_F, {(4, 5): "s", (7, 5): "s"})

# cuello y buzo (14 de ancho, x=5): capucha como un rollo claro alrededor del
# cuello, dos cordones y el bolsillo canguro. Los brazos van aparte.
CUERPO_F = grilla("""
.....SssS.....
.uutccSSccttT.
uutttccccttTTT
...uttccttT...
...uttttttT...
...uttEEttT...
...uttEEttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uTTTTTTT...
...uttttttT...
...uttttttT...
...uttttttT...
...TTTTTTTT...
""")

# mangas largas de 2 px, puño y mano
BRAZO_F_IZQ = grilla("""
uu
ut
ut
ut
ut
ut
ut
ut
ut
ut
uT
TT
ss
sS
""")
BRAZO_F_DER = grilla("""
TT
tT
tT
tT
tT
tT
tT
tT
tT
tT
TT
TT
sS
SS
""")

# cadera del jean (x=7): sale de abajo del buzo y se abre 1 px por lado
CADERA_F = grilla("""
.ljjjjjjJ.
.ljjjjjjJ.
ljjjjjjjJJ
ljjjjJjjJJ
ljjjJJjjJJ
""")

# piernas del jean ancho (4 px) con la zapatilla (5 px) abajo
PIERNA_F_IZQ = grilla("""
.ljjJ
.ljjJ
.ljjJ
lJJjJ
lljjJ
lljjJ
JJJjJ
.ljjJ
.ljjJ
.ljjJ
.ljjJ
.ljjJ
.ljJJ
wwwwW
wvwwW
ggggG
""")
PIERNA_F_DER = grilla("""
ljjJ.
ljjJ.
ljjJ.
ljJJJ
ljjjJ
ljjjJ
ljJJJ
ljjJ.
ljjJ.
ljjJ.
ljjJ.
ljjJ.
ljJJ.
wwwwW
wwwvW
ggggG
""")


_vestir(globals())


def frente(dy=0, corta_izq=0, corta_der=0, brazos=0, cabeza=CABEZA_F):
    """corta_*: px que se acorta esa pierna (la que está atrás/en el aire).
    brazos: +1 adelanta el brazo izquierdo (de quien mira), -1 el derecho."""
    izq = sin_filas(PIERNA_F_IZQ, *range(1, 1 + corta_izq))
    der = sin_filas(PIERNA_F_DER, *range(1, 1 + corta_der))
    b_izq = BRAZO_F_IZQ if brazos >= 0 else sin_filas(BRAZO_F_IZQ, 6)
    b_der = BRAZO_F_DER if brazos <= 0 else sin_filas(BRAZO_F_DER, 6)
    return cuadro((izq, 6, Y_PIERNAS), (der, 13, Y_PIERNAS),
                  (CADERA_F, 7, Y_CADERA + dy),
                  (CUERPO_F, 5, Y_CUERPO + dy),
                  (b_izq, 5, Y_BRAZOS + dy + (brazos > 0)),
                  (b_der, 17, Y_BRAZOS + dy + (brazos < 0)),
                  (cabeza, 6, Y_CABEZA + dy))


QUIETO_ABAJO = [
    frente(),
    frente(1, cabeza=CABEZA_F_PARPADEO),
]
CAMINA_ABAJO = [
    frente(1, 0, 2, -1),
    frente(0, 0, 1, 0),
    frente(1, 2, 0, 1),
    frente(0, 1, 0, 0),
]

# ======================================================================
#  DE ESPALDAS (arriba)
# ======================================================================
# Pelo corto: se ve la nuca y las orejas, y la capucha colgando en la espalda.
CABEZA_E = grilla("""
...hhHHHD...
..hhHHHHHD..
.hhHHhHHHHD.
.hHHHhHHDHD.
.hHHHHhHDHD.
.HHHHHHHDDD.
.SHHHHHHDDS.
.sHHHHHDDDS.
..DHHHDDDD..
...DDssDD...
""")
TORSO_E = grilla("""
.....SssS.....
.uutccccccTTT.
uuuccccccccTTT
...cuuuuuuc...
...tcuuuuct...
...uttccttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uttttttT...
...uttttttT...
...TTTTTTTT...
""")
CADERA_E = grilla("""
.ljjjjjjJ.
.ljjjjjjJ.
ljjjjjjjJJ
ljjjjJjjJJ
ljjjJJjjJJ
""")
# de atrás no se ve el detalle verde de adelante: talón liso
PIERNA_E_IZQ = cambiar(PIERNA_F_IZQ, {(1, 14): "w"})
PIERNA_E_DER = cambiar(PIERNA_F_DER, {(3, 14): "w"})


_vestir(globals())


def espaldas(dy=0, corta_izq=0, corta_der=0, brazos=0):
    izq = sin_filas(PIERNA_E_IZQ, *range(1, 1 + corta_izq))
    der = sin_filas(PIERNA_E_DER, *range(1, 1 + corta_der))
    b_izq = BRAZO_F_IZQ if brazos >= 0 else sin_filas(BRAZO_F_IZQ, 6)
    b_der = BRAZO_F_DER if brazos <= 0 else sin_filas(BRAZO_F_DER, 6)
    return cuadro((izq, 6, Y_PIERNAS), (der, 13, Y_PIERNAS),
                  (CADERA_E, 7, Y_CADERA + dy),
                  (TORSO_E, 5, Y_CUERPO + dy),
                  (b_izq, 5, Y_BRAZOS + dy + (brazos > 0)),
                  (b_der, 17, Y_BRAZOS + dy + (brazos < 0)),
                  (CABEZA_E, 6, Y_CABEZA + dy))


QUIETO_ARRIBA = [espaldas(), espaldas(1)]
CAMINA_ARRIBA = [
    espaldas(1, 0, 2, -1),
    espaldas(0, 0, 1, 0),
    espaldas(1, 2, 0, 1),
    espaldas(0, 1, 0, 0),
]

# ======================================================================
#  DE PERFIL (derecha)
# ======================================================================
# x=6: cráneo en las columnas 7..16, la nariz sobresale en la 17.
# Pelo peinado hacia arriba (más alto adelante), frente despejada y oreja a la vista.
CABEZA_P = grilla("""
....hHHHHh..
..hhHHHHHHh.
.hHHHHHHHHh.
.HHHHHHHhss.
.HHHHHHssss.
.DHHHDsssEs.
..DHSSsssEs.
..DDssssssss
...Sssspssm.
....Ssssss..
""")
CABEZA_P_PARPADEO = cambiar(CABEZA_P, {(9, 5): "s"})

# cuello y buzo de perfil; x=8 (la capucha asoma atrás, columnas 8..9)
TORSO_P = grilla("""
.....SSs..
.cctttttT.
cccttttttT
.ccttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..tttttttT
..ttttttTT
..TTTTTTTT
""")
# x=11
CADERA_P = grilla("""
ljjjjJ
ljjjjJ
ljjjjJ
ljjjjJ
ljjjjJ
""")
# brazos de perfil (manga de 3 px); x=11
BRAZO_P = grilla("""
.uuu..
.uutT.
.uutT.
.uutT.
.uutT.
.uutT.
.uutT.
.uutT.
.uutT.
.uutT.
.utTT.
..TT..
..sS..
..ss..
""")
BRAZO_P_ADELANTE = grilla("""
.uuu..
.uutT.
.uutT.
.uutT.
..uutT
..uutT
..uutT
..uutT
...utT
...uTT
...TT.
....sS
....ss
......
""")
BRAZO_P_ATRAS = grilla("""
.uuu..
.uutT.
.uutT.
.uutT.
uutT..
uutT..
uutT..
uutT..
utT...
uTT...
TT....
sS....
ss....
......
""")
# piernas de perfil: jean de 5 px (columnas 4..8 de la grilla), zapatilla de 6; x=8
PIERNA_P_RECTA = grilla("""
....ljjjJ...
....ljjjJ...
....ljjjJ...
....lJJJJ...
....ljjjJ...
....ljjjJ...
....lJJJJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....wwwwww..
....wwwvwW..
....gggggg..
""")
PIERNA_P_ADELANTE = grilla("""
....ljjjJ...
....ljjjJ...
....ljjjJ...
.....ljjjJ..
.....ljjjJ..
.....ljjjJ..
.....ljjjJ..
......ljjjJ.
......ljjjJ.
......ljjjJ.
......ljjjJ.
......ljjjJ.
......ljjjJw
......wwwwww
......wwwvwW
......ggggg.
""")
PIERNA_P_ATRAS = grilla("""
....ljjjJ...
....ljjjJ...
....ljjjJ...
...ljjjJ....
...ljjjJ....
...ljjjJ....
..ljjjJ.....
..ljjjJ.....
..ljjjJ.....
.ljjjJ......
.ljjjJ......
.ljjjJ......
wljjjJ......
wwwwww......
gwwvwW......
.ggggg......
""")
PIERNA_P_ALZADA = grilla("""
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
...ljjjJJ...
...ljjjJ....
..ljjjJ.....
..ljjjJ.....
..ljjjJ.....
.wwwwww.....
.wwwvwW.....
.gggggg.....
............
............
""")


_vestir(globals())


def perfil(dy=0, cerca=PIERNA_P_RECTA, lejos=PIERNA_P_RECTA, brazo=BRAZO_P,
           cabeza=CABEZA_P):
    return cuadro((lejana(lejos), 7, Y_PIERNAS), (cerca, 8, Y_PIERNAS),
                  (CADERA_P, 11, Y_CADERA + dy),
                  (TORSO_P, 8, Y_CUERPO + dy),
                  (brazo, 11, Y_BRAZOS + dy), (cabeza, 6, Y_CABEZA + dy))


QUIETO_DERECHA = [
    perfil(),
    perfil(1, cabeza=CABEZA_P_PARPADEO),
]
CAMINA_DERECHA = [
    perfil(1, PIERNA_P_ADELANTE, PIERNA_P_ATRAS, BRAZO_P_ATRAS),
    perfil(0, PIERNA_P_RECTA, PIERNA_P_ALZADA, BRAZO_P),
    perfil(1, PIERNA_P_ATRAS, PIERNA_P_ADELANTE, BRAZO_P_ADELANTE),
    perfil(0, PIERNA_P_ALZADA, PIERNA_P_RECTA, BRAZO_P),
]

# ======================================================================
#  ANIMACIONES NUEVAS (19/12/2026): correr, sentado de costado (en el pasto
#  y en un banco) y sentado de espaldas en un banco.
# ======================================================================
def pierna_corta(g, n):
    """La pierna de frente acortada n px (levantada): se le sacan filas de jean."""
    return sin_filas(g, *range(1, 1 + n))


def brazo_doblado(g, n):
    """Brazo de frente con el codo doblado: media manga, `n` filas de antebrazo
    y la mano."""
    return g[:6] + g[6:6 + n] + g[-2:]


# ---------- correr de frente y de espaldas ----------
# Cuatro cuadros: en el aire (una pierna adelante y la otra bien recogida),
# apoyo (el cuerpo baja 2 px), y lo mismo con la otra pierna. Oco ocupa el
# cuadro entero, así que no puede subir: en el aire el cuerpo queda en su
# lugar y son los pies los que se despegan 1 px del piso. Los brazos van
# doblados y se alternan al revés que las piernas.
def _partes_corre(dy, corta_izq, corta_der, brazos, izq, der):
    b_izq = brazo_doblado(BRAZO_F_IZQ, 3 if brazos > 0 else 2 if brazos == 0 else 1)
    b_der = brazo_doblado(BRAZO_F_DER, 3 if brazos < 0 else 2 if brazos == 0 else 1)
    return ([(pierna_corta(izq, corta_izq), 6, Y_PIERNAS),
             (pierna_corta(der, corta_der), 13, Y_PIERNAS)],
            [(b_izq, 5, Y_BRAZOS + dy), (b_der, 17, Y_BRAZOS + dy)])


def frente_corre(dy=0, corta_izq=0, corta_der=0, brazos=0):
    piernas, brazos_ = _partes_corre(dy, corta_izq, corta_der, brazos, PIERNA_F_IZQ, PIERNA_F_DER)
    return cuadro(*piernas, (CADERA_F, 7, Y_CADERA + dy), (CUERPO_F, 5, Y_CUERPO + dy),
                  *brazos_, (CABEZA_F, 6, Y_CABEZA + dy))


def espaldas_corre(dy=0, corta_izq=0, corta_der=0, brazos=0):
    piernas, brazos_ = _partes_corre(dy, corta_izq, corta_der, brazos, PIERNA_E_IZQ, PIERNA_E_DER)
    return cuadro(*piernas, (CADERA_E, 7, Y_CADERA + dy), (TORSO_E, 5, Y_CUERPO + dy),
                  *brazos_, (CABEZA_E, 6, Y_CABEZA + dy))


CORRE_ABAJO = [
    frente_corre(0, 1, 5, -1),
    frente_corre(2, 0, 2, 0),
    frente_corre(0, 5, 1, 1),
    frente_corre(2, 2, 0, 0),
]
CORRE_ARRIBA = [
    espaldas_corre(0, 1, 5, -1),
    espaldas_corre(2, 0, 2, 0),
    espaldas_corre(0, 5, 1, 1),
    espaldas_corre(2, 2, 0, 0),
]

# ---------- correr de perfil ----------
# El tronco y la cabeza van 1 px adelantados (inclinado).
# zancada adelante (rodilla arriba): cadera en las columnas 6..10; va en x=6
PIERNA_P_ZANCADA = grilla("""
......ljjjJ.....
......ljjjjJ....
.......ljjjjJ...
........ljjjjJ..
.........ljjjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJw.
..........wwwww.
..........wwvwW.
..........ggggg.
................
................
""")
# la de atrás, con el talón arriba después de empujar: cadera en las columnas 10..14; x=2
PIERNA_P_EMPUJE = grilla("""
..........ljjjJ.
..........ljjjJ.
.........ljjjJ..
.........ljjjJ..
........ljjjJ...
........ljjjJ...
.......ljjjJ....
..wwlljjjjJ.....
.gwwjjjjjJ......
.gvwjJJJJ.......
..gwW...........
................
................
................
................
................
""")
# la que pasa por abajo del cuerpo, con la rodilla adelante; x=8 como las de caminar
PIERNA_P_PASANDO = grilla("""
....ljjjJ...
....ljjjJ...
....ljjjjJ..
.....ljjjJ..
.....ljjjJ..
.....ljjjJ..
....ljjjJ...
....ljjjJ...
...ljjjJ....
...ljjjJ....
..ljjjJ.....
..wwwww.....
.gwwvwW.....
..ggggg.....
............
............
""")
# brazos doblados (manga larga, asoma la mano); x=11 (+1 de inclinación), como BRAZO_P
BRAZO_P_CORRE_ADELANTE = grilla("""
.uuu.....
.uutT....
.uutT....
.uutT....
..uuttT..
..uutttss
...TTTTsS
.........
""")
BRAZO_P_CORRE_MEDIO = grilla("""
.uuu.....
.uutT....
.uutT....
.uutT....
.uutT....
.uuttT...
..utTss..
..TTTsS..
""")
# codo atrás: esta grilla va 2 px más a la izquierda (x=9 +1)
BRAZO_P_CORRE_ATRAS = grilla("""
...uuu...
...uutT..
..uutT...
.uutT....
uutT.....
uuttT....
.uTTss...
..TTsS...
""")


_vestir(globals())


def perfil_corre(dy=0, cerca=PIERNA_P_RECTA, x_cerca=8, lejos=PIERNA_P_RECTA, x_lejos=8,
                 brazo=BRAZO_P_CORRE_MEDIO, x_brazo=11):
    y_p = Y_PIERNAS - (dy == 0)          # en el aire los pies se despegan 1 px
    return cuadro((lejana(lejos), x_lejos - 1, y_p), (cerca, x_cerca, y_p),
                  (CADERA_P, 11, Y_CADERA + dy),
                  (TORSO_P, 9, Y_CUERPO + dy),
                  (brazo, x_brazo + 1, Y_BRAZOS + dy), (CABEZA_P, 7, Y_CABEZA + dy))


CORRE_DERECHA = [
    perfil_corre(0, PIERNA_P_ZANCADA, 6, PIERNA_P_EMPUJE, 2, BRAZO_P_CORRE_ATRAS, 9),
    perfil_corre(2, PIERNA_P_RECTA, 8, PIERNA_P_PASANDO, 8, BRAZO_P_CORRE_MEDIO, 11),
    perfil_corre(0, PIERNA_P_EMPUJE, 2, PIERNA_P_ZANCADA, 6, BRAZO_P_CORRE_ADELANTE, 11),
    perfil_corre(2, PIERNA_P_PASANDO, 8, PIERNA_P_RECTA, 8, BRAZO_P_CORRE_MEDIO, 11),
]

# ---------- sentado de costado ----------
# En el piso (pasto): la cola apoya en la fila 46, las rodillas arriba y la
# mano sobre la rodilla. Todo el cuerpo va 3 px a la izquierda para que entren
# las piernas. Sentado queda 1 px más alto que Rena (ella: cabeza en la fila 19).
# el jean que asoma debajo del buzo; x=6, y=44
ASIENTO_PISO = grilla("""
.ljjjjjjj
ljjjjjjjJ
JJJJJJJJJ
""")
# muslo en diagonal hasta la rodilla, canilla derecha y zapatilla apoyada; x=12, y=35
PIERNA_SENTADO = grilla("""
......ljjJ.
.....ljjjJ.
....ljjjjJ.
...ljjjjjJ.
..ljjjJjjJ.
.ljjjJljjJ.
ljjjJ.ljjJ.
jjjJ..ljjJ.
jjJ...ljjJ.
J.....wwwww
......wwvwW
......ggggg
""")
# brazo estirado con la mano sobre la rodilla; x=8, y=31
BRAZO_SENTADO = grilla("""
.uuu.......
.uutT......
.uuttT.....
..uutttT...
...uTTTtss.
.....TTTsS.
""")

Y_ASIENTO_BANCO = 38           # fila del cuadro donde va el asiento (igual que Rena)
# En el banco: la cola apoya en la fila 37, el muslo horizontal y la canilla
# colgando hasta el piso (es alto: los pies le llegan). x=6, y=33
PIERNA_BANCO = grilla("""
.........ljjjj..
.ljjjjjjjjjjjjJ.
ljjjjjjjjjjjjjJ.
ljjjjjjjjjjjjjJ.
JJJJJJJJJJljjjJ.
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........ljjJ..
..........wwwww.
..........wwvwW.
..........ggggg.
""")
# De espaldas en el banco se ve la cola del jean apoyada, un poco más ancha
# que la cadera; x=6, y=34 (filas 34..37)
CADERA_BANCO_E = grilla("""
.ljjjjjjjjJ.
ljjjjjjjjjJJ
ljjjjJjjjjJJ
JJJJJJJJJJJJ
""")


_vestir(globals())


def sentado_piso(dy=0, cabeza=CABEZA_P):
    dx, y0 = -3, 18            # corrimiento de todo el cuerpo respecto de parado
    return cuadro((lejana(PIERNA_SENTADO), 11, 34), (ASIENTO_PISO, 6, 44),
                  (PIERNA_SENTADO, 12, 35),
                  (TORSO_P, 8 + dx, Y_CUERPO + y0 + dy),
                  (BRAZO_SENTADO, 8, Y_BRAZOS + y0 + dy),
                  (cabeza, 6 + dx, Y_CABEZA + y0 + dy))


SENTADO_DERECHA = [sentado_piso(), sentado_piso(1, CABEZA_P_PARPADEO)]


def sentado_banco(dy=0, cabeza=CABEZA_P):
    dx, y0 = -3, 8
    # de la pierna de allá sólo asoma la canilla (el muslo queda tapado)
    lejos = ["." * 9 + f[9:] for f in lejana(PIERNA_BANCO)]
    return cuadro((lejos, 5, 33), (PIERNA_BANCO, 6, 33),
                  (TORSO_P, 8 + dx, Y_CUERPO + y0 + dy),
                  (BRAZO_P_ADELANTE, 11 + dx, Y_BRAZOS + y0 + dy),
                  (cabeza, 6 + dx, Y_CABEZA + y0 + dy))


SENTADO_BANCO_DERECHA = [sentado_banco(), sentado_banco(1, CABEZA_P_PARPADEO)]


# ---------- sentado de espaldas (mirando el cielo desde un banco) ----------
# Visto de atrás: cabeza, espalda, brazos a los costados y la cola apoyada en
# la fila 37 (el asiento va en la 38, como en sentado_banco). De ahí para
# abajo no se dibuja nada: las piernas cuelgan del otro lado y las tapa el
# banco. El respaldo, si el banco tiene, lo dibuja la escena POR DELANTE del
# personaje. Dos cuadros: respiración (la espalda y la cabeza bajan 1 px).
def sentado_espaldas(dy=0):
    y0 = 8
    return cuadro((TORSO_E, 5, Y_CUERPO + y0 + dy),
                  (CADERA_BANCO_E, 6, 34),
                  (BRAZO_F_IZQ, 5, Y_BRAZOS + y0 + dy), (BRAZO_F_DER, 17, Y_BRAZOS + y0 + dy),
                  (CABEZA_E, 6, Y_CABEZA + y0 + dy))


SENTADO_ESPALDAS = [sentado_espaldas(), sentado_espaldas(1)]

NUEVAS = {
    "oco_corre_abajo": CORRE_ABAJO,
    "oco_corre_arriba": CORRE_ARRIBA,
    "oco_corre_derecha": CORRE_DERECHA,
    "oco_sentado_derecha": SENTADO_DERECHA,
    "oco_sentado_banco_derecha": SENTADO_BANCO_DERECHA,
    "oco_sentado_espaldas": SENTADO_ESPALDAS,
}

# ======================================================================
#  SALIDA
# ======================================================================
HOJAS = {
    "oco_quieto_abajo": QUIETO_ABAJO,
    "oco_camina_abajo": CAMINA_ABAJO,
    "oco_quieto_arriba": QUIETO_ARRIBA,
    "oco_camina_arriba": CAMINA_ARRIBA,
    "oco_quieto_derecha": QUIETO_DERECHA,
    "oco_camina_derecha": CAMINA_DERECHA,
}
HOJAS.update(NUEVAS)

# Con otra ropa los archivos llevan el prefijo de su carpeta: oco_chaco_...
PREFIJO = "oco" if ROPA == "diario" else f"oco_{ROPA}"
if ROPA != "diario":
    assert _VESTIDAS == set(ROPAS[ROPA]), f"partes sin usar: {set(ROPAS[ROPA]) - _VESTIDAS}"
    HOJAS = {PREFIJO + n[len("oco"):]: c for n, c in HOJAS.items()}


def hojas_de_ropa(ropa):
    """{nombre de archivo sin .png: [cuadros]} de Oco con esa ropa."""
    if ropa == ROPA:
        return HOJAS
    import runpy
    return runpy.run_path(str(Path(__file__).resolve()), init_globals={"ROPA": ropa},
                          run_name="oco_ropa")["HOJAS"]


def guardar_ropa(ropa):
    """Escribe el set completo de hojas en personajes/oco_<ropa>/."""
    carpeta = RAIZ / "personajes" / f"oco_{ropa}"
    carpeta.mkdir(parents=True, exist_ok=True)
    cuadros = hojas_de_ropa(ropa)
    for n, c in cuadros.items():
        hoja(c).save(carpeta / f"{n}.png")
    return cuadros


def preview_ropas(por_ropa):
    """Las ropas lado a lado: quieto de frente, de perfil y de espaldas."""
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    w, h = ANCHO * ESCALA, ALTO * ESCALA
    anims = ("quieto_abajo", "quieto_derecha", "quieto_arriba")
    img = Image.new("RGBA", (len(por_ropa) * (w + margen) + margen,
                             len(anims) * (h + margen) + alto_rotulo + margen), CREMA)
    d = ImageDraw.Draw(img)
    for i, (ropa, cuadros) in enumerate(por_ropa.items()):
        x = margen + i * (w + margen)
        pre = "oco" if ropa == "diario" else f"oco_{ropa}"
        d.text((x, margen), ropa, fill=TINTA, font=fuente)
        for j, anim in enumerate(anims):
            b = ampliar(cuadros[f"{pre}_{anim}"][0], ESCALA)
            img.paste(b, (x, margen + alto_rotulo + j * (h + margen)), b)
    return img


def preview(hojas):
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    filas = [
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_quieto_abajo", "oco_camina_abajo", "oco_quieto_arriba")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_camina_arriba", "oco_quieto_derecha", "oco_camina_derecha")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_corre_abajo", "oco_corre_derecha")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_corre_arriba", "oco_sentado_derecha",
                                                  "oco_sentado_banco_derecha", "oco_sentado_espaldas")],
    ]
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


def primer_cuadro(ruta, ancho):
    """Primer cuadro de una hoja ya exportada (se lee el PNG, no el script del
    otro personaje, así esta preview no depende de rena.py ni de duna.py)."""
    return Image.open(ruta).convert("RGBA").crop((0, 0, ancho, Image.open(ruta).height))


def preview_escala():
    """Oco, Rena y Duna parados sobre el mismo piso, de frente y de perfil."""
    pers = RAIZ / "personajes"
    grupos = []
    for direccion, oco in (("abajo", QUIETO_ABAJO[0]), ("derecha", QUIETO_DERECHA[0])):
        rena = primer_cuadro(pers / "rena" / f"rena_quieta_{direccion}.png", 24)
        duna = primer_cuadro(pers / "duna" / f"duna_quieta_{direccion}.png", 24)
        grupos.append([oco, rena, duna])
    margen, sep = 4, 1
    piso = margen + ALTO                      # fila donde apoyan los pies
    W = margen + sum(sum(s.width + sep for s in g) + margen * 2 for g in grupos)
    img = Image.new("RGBA", (W, piso + margen + 2), CREMA)
    d = ImageDraw.Draw(img)
    d.rectangle((0, piso, W, img.height), fill=(0xE8, 0xB0, 0x7A, 255))
    x = margen
    for g in grupos:
        # línea punteada a la altura de la cintura de Oco
        for px in range(x, x + sum(s.width + sep for s in g), 2):
            img.putpixel((px, margen + CINTURA), (0xC9, 0x85, 0x52, 255))
        for s in g:
            img.paste(s, (x, piso - s.height), s)
            x += s.width + sep
        x += margen * 2
    return ampliar(img, ESCALA)


def preview_espaldas():
    """Oco y Rena sentados de espaldas en un banco (dibujado acá sólo como
    guía: asiento en la fila Y_ASIENTO_BANCO y el respaldo por delante)."""
    rena = Image.open(RAIZ / "personajes" / "rena" / "rena_sentada_espaldas.png").convert("RGBA")
    img = Image.new("RGBA", (2 * 64, ALTO + 6), (0x2F, 0x35, 0x57, 255))
    for i in range(2):
        x0 = i * 64
        banco = Image.new("RGBA", (64, ALTO + 6), (0, 0, 0, 0))
        d = ImageDraw.Draw(banco)
        d.rectangle((5, Y_ASIENTO_BANCO, 58, Y_ASIENTO_BANCO + 3), fill=(0x9C, 0x5B, 0x3A, 255))
        d.rectangle((8, Y_ASIENTO_BANCO + 4, 10, 47), fill=(0x6B, 0x3E, 0x2E, 255))
        d.rectangle((53, Y_ASIENTO_BANCO + 4, 55, 47), fill=(0x6B, 0x3E, 0x2E, 255))
        img.alpha_composite(banco, (x0, 0))
        img.alpha_composite(SENTADO_ESPALDAS[i], (x0 + 9, 0))
        img.alpha_composite(rena.crop((i * ANCHO, 0, (i + 1) * ANCHO, ALTO)), (x0 + 31, 0))
        resp = Image.new("RGBA", (64, ALTO + 6), (0, 0, 0, 0))
        ImageDraw.Draw(resp).rectangle((5, 30, 58, 32), fill=(0xC9, 0x85, 0x52, 255))
        img.alpha_composite(resp, (x0, 0))
    return ampliar(img, ESCALA)


def main():
    pedidas = sys.argv[1:]
    if pedidas:                                   # sólo las ropas nombradas
        for ropa in pedidas:
            assert ropa in ROPAS and ropa != "diario", f"ropa desconocida: {ropa}"
            guardar_ropa(ropa)
            print("Listo:", f"personajes/oco_{ropa}/")
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    hojas = {n: hoja(c) for n, c in HOJAS.items()}
    for n, h in hojas.items():
        h.save(SALIDA / f"{n}.png")
    preview(hojas).save(SALIDA / "preview_oco.png")
    gif_caminatas(SALIDA / "preview_oco_camina.gif")
    try:
        preview_escala().save(SALIDA / "preview_escala_oco_rena_duna.png")
    except FileNotFoundError as e:
        print("Sin preview de escala (falta un PNG de Rena o Duna):", e)
    gif_animaciones(SALIDA / "preview_oco_nuevas.gif",
                    [CORRE_ABAJO, CORRE_DERECHA, CORRE_ARRIBA, SENTADO_DERECHA,
                     SENTADO_BANCO_DERECHA, SENTADO_ESPALDAS],
                    por_fila=6, tam=(ANCHO, ALTO), escala=ESCALA)
    try:
        preview_espaldas().save(SALIDA / "preview_sentados_espaldas.png")
    except FileNotFoundError as e:
        print("Sin preview de espaldas (falta el PNG de Rena):", e)
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))
    por_ropa = {"diario": HOJAS}
    for ropa in ROPAS:
        if ropa != "diario":
            por_ropa[ropa] = guardar_ropa(ropa)
            print("Listo:", f"personajes/oco_{ropa}/")
    preview_ropas(por_ropa).save(RAIZ / "personajes" / "oco_ropas_preview.png")


if __name__ == "__main__":
    main()
