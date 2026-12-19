#!/usr/bin/env python3
"""Duna -- sprites 24x24 (y los retratos 64x64, que están en duna_retratos.py).

Regenera todo con:  python3 arte/fuentes/duna.py

Cada cuadro es una grilla de caracteres: cada letra es un color de PALETA.
Las animaciones se arman pegando "partes" (cabeza+tronco, patas, cola) con
pequeños corrimientos, para que la cabeza sea siempre la misma píxel a píxel.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "personajes" / "duna"
CREMA = (0xFF, 0xF1, 0xC1, 255)

PALETA = {
    ".": None,
    # contorno
    "o": "#2e1f1f", "O": "#4a2f2a",
    # manto negro (negro cálido violáceo) y su gris "azulado" del lomo
    "k": "#43333f", "g": "#66535f", "m": "#8a7480",
    # fuego
    "F": "#9c5b3a", "f": "#c98552", "h": "#e8b07a",
    # blanco cálido
    "w": "#fff8e8", "W": "#f3e6cf", "c": "#d8bd9c",
    # rosas (manchita del hocico, oreja por dentro, lengua, boca)
    "p": "#f4b6b0", "P": "#e07a7a", "R": "#a8434a",
    # collar y chapita
    "V": "#3f6b4a", "v": "#6f9a5a", "l": "#a8c483",
    "s": "#e4ddd0", "S": "#a89c98",
    # ojos ámbar
    "a": "#e39a3c", "A": "#a8602c", "y": "#f7d97e",
    # nariz
    "n": "#2e1f1f", "N": "#5e4a55",
}
RGBA = {c: (None if v is None else tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        for c, v in PALETA.items()}


def grilla(texto):
    filas = [f for f in texto.strip("\n").split("\n")]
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


def cuadro(*capas, tam=(24, 24)):
    img = Image.new("RGBA", tam, (0, 0, 0, 0))
    for capa in capas:
        if capa is None:
            continue
        g, x, y = capa if isinstance(capa, tuple) else (capa, 0, 0)
        pegar(img, g, x, y)
    return img


def cambiar(g, cambios):
    """Copia de la grilla con píxeles sueltos cambiados: {(x, y): 'c'}."""
    filas = [list(f) for f in g]
    for (x, y), ch in cambios.items():
        filas[y][x] = ch
    return ["".join(f) for f in filas]


def espejo(g):
    return [f[::-1] for f in g]


def hoja(cuadros):
    w, h = cuadros[0].size
    img = Image.new("RGBA", (w * len(cuadros), h), (0, 0, 0, 0))
    for i, c in enumerate(cuadros):
        img.paste(c, (i * w, 0))
    return img


# ======================================================================
#  SPRITES 24x24
# ======================================================================

# ---------- de frente (abajo) ----------
CABEZA_F = grilla("""
...o...............o....
..oko.............oko...
..okfo...........ofko...
..okfpo.........opfko...
..okfppo.......oppfko...
...okfpkoooooookpfko....
...okfkggkkwkkkkkfko....
....okgffkkwkkffkko.....
....okkkkkkwkkkkkko.....
....okkakkkwkkkakko.....
....okkkkkwwwkkkkko.....
....offkkwwpwwkkffo.....
....offfwwnnnwwfffo.....
.....offwwwnwwwFfo......
......oofwwwwWfoo.......
""")
CABEZA_F_PARPADEO = cambiar(CABEZA_F, {(7, 9): "O", (15, 9): "O"})

TRONCO_F = grilla("""
......oVvvvvvvvVo.......
......okfwwswwfko.......
......okfwwwwWfko.......
......offwwwwWfFo.......
......offoWwWoffo.......
......offoooooffo.......
""")
COLA_F_1 = grilla("""
..o.
.oko
okko
oko.
""")
COLA_F_2 = grilla("""
....
..oo
okko
oko.
""")
PATA_F_LARGA = grilla("""
offo
offo
offo
owwo
oooo
""")
PATA_F_CORTA = grilla("""
offo
offo
owwo
oooo
""")


def frente(dy=0, izq=PATA_F_LARGA, der=PATA_F_LARGA, cabeza=CABEZA_F, cola=COLA_F_1):
    return cuadro((cola, 16, 14 + dy), (TRONCO_F, 0, 15 + dy),
                  (izq, 6, 19), (der, 13, 19), (cabeza, 0, dy))


QUIETA_ABAJO = [
    frente(),
    frente(1, cabeza=CABEZA_F_PARPADEO, cola=COLA_F_2),
]
CAMINA_ABAJO = [
    frente(1, PATA_F_LARGA, PATA_F_CORTA, cola=COLA_F_2),
    frente(0),
    frente(1, PATA_F_CORTA, PATA_F_LARGA, cola=COLA_F_2),
    frente(0),
]

# ---------- de espaldas (arriba) ----------
CABEZA_E = grilla("""
...o...............o....
..ogo.............oko...
..ogko...........okko...
..ogkko.........okkko...
..okkkko.......okkkko...
...okkkkoooooookkkko....
...okkkOkgggkkkkOkko....
....oOkggkkkkkkkkOo.....
....okgkkkkkkkkkkko.....
....okkkkkkkkkkkkko.....
....okkkkkkkkkkkkko.....
.....okkkkkkkkkkko......
......ookkkkkkkoo.......
""")
TRONCO_E = grilla("""
......oVvvvvvvvVo.......
.....okkggggkkkkko......
.....okgggmgkkkkko......
.....okggkkkkkkkko......
.....ofkgkkkkkkkfo......
.....offkkkkkkkffo......
......offoooooffo.......
""")
COLA_E = grilla("""
.o.
oko
oko
oko
oko
.o.
""")


def espaldas(dy=0, izq=PATA_F_LARGA, der=PATA_F_LARGA, dx_cola=0):
    return cuadro((TRONCO_E, 0, 13 + dy), (izq, 6, 19), (der, 13, 19),
                  (COLA_E, 10 + dx_cola, 15 + dy), (CABEZA_E, 0, dy))


CAMINA_ARRIBA = [
    espaldas(1, PATA_F_LARGA, PATA_F_CORTA, 0),
    espaldas(0, PATA_F_LARGA, PATA_F_LARGA, 1),
    espaldas(1, PATA_F_CORTA, PATA_F_LARGA, 0),
    espaldas(0, PATA_F_LARGA, PATA_F_LARGA, -1),
]

# ---------- de perfil (derecha) ----------
TRONCO_P = grilla("""
.........oo.............
........okfo....o.......
........okfpo..oko......
........okfppo.okko.....
.......okkfppfokkkoo....
.......okkkfffgggkko....
.......okkkkkkkkkkkko...
.......okkkkkkkkkffko...
.......okkkkkkkkkkkkoooo
.......okkkkkkkkkakwwwnn
.......okkkkkkfffffwwwnn
........okkffffffwwwwwwo
...oooooookfffffwwoooooo
..okggggkVvvvvvvvo......
..okkgkkkkkkkkfswo......
..okkkkkkkkkkffwo.......
..offffWWWWWffffo.......
..offoooooooooffo.......
""")
# Sin la manchita fuego arriba del ojo: con la raya oscura de abajo parecía una ceja fruncida
# (Oco, 19/12: "parece que está enojada"). Queda negro alrededor del ojo, como es ella.
TRONCO_P = cambiar(TRONCO_P, {(17, 7): "k", (18, 7): "k", (20, 8): "k", (18, 9): "f"})
TRONCO_P_PARPADEO = cambiar(TRONCO_P, {(17, 9): "O"})
COLA_P_ALTA = grilla("""
.o...
oko..
okko.
.okko
..okk
""")
COLA_P_MEDIA = grilla("""
.....
.....
oo...
okko.
.ookk
""")
PATA_P_RECTA = grilla("""
....offo....
....offo....
....offo....
....offo....
....offo....
....owwwo...
....ooooo...
""")
PATA_P_ADELANTE = grilla("""
....offo....
....offfo...
.....offo...
.....offfo..
......offo..
......owwwo.
......ooooo.
""")
PATA_P_ATRAS = grilla("""
....offo....
...offo.....
...offo.....
..offo......
..offo......
..owwo......
..oooo......
""")
PATA_P_ALZADA = grilla("""
....offo....
....offfo...
.....offo...
....offo....
....owwo....
....oooo....
............
""")


def lejana(g):
    """La misma pata, del lado de allá: más oscura."""
    t = str.maketrans({"f": "F", "w": "c"})
    return [f.translate(t) for f in g]


def perfil(dy=0, cd=PATA_P_RECTA, ct=PATA_P_RECTA, ld=PATA_P_RECTA, lt=PATA_P_RECTA,
           cola=COLA_P_ALTA, tronco=TRONCO_P, dy_cola=0):
    # cd/ct = pata cercana delantera/trasera, ld/lt = lejanas (un píxel más arriba)
    return cuadro((lejana(lt), 1, 16), (lejana(ld), 6, 16),
                  (tronco, 0, dy), (cola, 0, 8 + dy + dy_cola),
                  (ct, -2, 17), (cd, 9, 17))


QUIETA_DERECHA = [
    perfil(),
    perfil(cola=COLA_P_MEDIA, tronco=TRONCO_P_PARPADEO),
]
CAMINA_DERECHA = [
    perfil(1, PATA_P_ADELANTE, PATA_P_ATRAS, PATA_P_ATRAS, PATA_P_ADELANTE),
    perfil(0, PATA_P_RECTA, PATA_P_ALZADA, PATA_P_ALZADA, PATA_P_RECTA, dy_cola=1),
    perfil(1, PATA_P_ATRAS, PATA_P_ADELANTE, PATA_P_ADELANTE, PATA_P_ATRAS),
    perfil(0, PATA_P_ALZADA, PATA_P_RECTA, PATA_P_RECTA, PATA_P_ALZADA, dy_cola=1),
]

# ---------- sentada ----------
CUERPO_SENTADA = grilla("""
......oVvvvvvvvVo.......
.....okkfwwswwfkko......
....okkffwwwwWffkko.....
....okfffwwwwWfffko.....
...offfffwwwwWfffffo....
...offffofWwWfoffffo....
...offfhoffoffohfffo....
...ofwwwowwowwowwwfo....
...ooooooooooooooooo....
""")
SENTADA_ABAJO = [cuadro((CUERPO_SENTADA, 0, 15), CABEZA_F)]

# ---------- olfateando ----------
CUERPO_OLF = grilla("""
...ooooooo..............
..okgggggkooo...........
..okkgkkkkkVvo..........
..okkkkkkkkkVvo.........
..offkkkkkkffVvk........
..offfkkkffffoVk........
..offfWWWWfffoo.........
..offoooooooffo.........
""")
CABEZA_OLF = grilla("""
.............o..........
............oko..o......
............okfooko.....
............okfpkkoo....
...........ookkffkkko...
.............okkkkkkko..
..............okkkkffko.
...............kkkkkkko.
...............kkkkakko.
..............okkfffkko.
..............ookffffwo.
................offwwwo.
.................ofwwwwo
.................owwwwno
..................owwnno
...................oooo.
""")
CABEZA_OLF = cambiar(CABEZA_OLF, {(19, 6): "k", (20, 6): "k"})   # lo mismo: sin ceja



def olfatea(dy=0, cola=COLA_P_ALTA):
    return cuadro((lejana(PATA_P_RECTA), 1, 16),
                  (CUERPO_OLF, 0, 10), (cola, 0, 6),
                  (PATA_P_RECTA, -2, 17), (PATA_P_RECTA, 5, 17), (CABEZA_OLF, 0, 7 + dy))


OLFATEA_DERECHA = [olfatea(0), olfatea(-1, COLA_P_MEDIA)]

TODO = [QUIETA_ABAJO, CAMINA_ABAJO, CAMINA_ARRIBA, QUIETA_DERECHA, CAMINA_DERECHA,
        SENTADA_ABAJO, OLFATEA_DERECHA]


# ======================================================================
#  ANIMACIONES NUEVAS (19/12/2026): correr, llevar, ladrar, sentada de
#  perfil, acostada y durmiendo. Todo lo de arriba queda como estaba.
# ======================================================================
def con_filas(g, filas):
    """Copia de la grilla con filas enteras cambiadas: {y: 'fila nueva'}."""
    nuevo = list(g)
    for y, f in filas.items():
        assert len(f) == len(g[0]), f"fila {y} mide {len(f)}, no {len(g[0])}: {f!r}"
        for ch in f:
            assert ch in RGBA, f"color desconocido {ch!r} en fila {y}"
        nuevo[y] = f
    return nuevo


# ---------- correr de frente y de espaldas ----------
# Igual que la caminata pero con más rebote: en el apoyo el cuerpo baja 2 px y
# una pata queda recogida contra el pecho; entre apoyo y apoyo va en el aire
# (las dos patas a 1 px del piso). De frente corre con la lengua afuera.
PATA_F_RECOGIDA = grilla("""
offo
owwo
oooo
""")
CABEZA_F_LENGUA = con_filas(CABEZA_F, {14: "......oofwwPPWfoo......."})


def frente_corre(dy=0, izq=PATA_F_CORTA, der=PATA_F_CORTA, cola=COLA_F_1, cabeza=CABEZA_F_LENGUA):
    y_patas = 19 + (dy > 1)
    return cuadro((cola, 16, 14 + dy), (TRONCO_F, 0, 15 + dy),
                  (izq, 6, y_patas), (der, 13, y_patas), (cabeza, 0, dy))


def espaldas_corre(dy=0, izq=PATA_F_CORTA, der=PATA_F_CORTA, dx_cola=0):
    y_patas = 19 + (dy > 1)
    return cuadro((TRONCO_E, 0, 13 + dy), (izq, 6, y_patas), (der, 13, y_patas),
                  (COLA_E, 10 + dx_cola, 15 + dy), (CABEZA_E, 0, dy))


CORRE_ABAJO = [
    frente_corre(2, PATA_F_CORTA, PATA_F_RECOGIDA, COLA_F_2),
    frente_corre(0),
    frente_corre(2, PATA_F_RECOGIDA, PATA_F_CORTA, COLA_F_2),
    frente_corre(0),
]
CORRE_ARRIBA = [
    espaldas_corre(2, PATA_F_CORTA, PATA_F_RECOGIDA, 1),
    espaldas_corre(0, dx_cola=0),
    espaldas_corre(2, PATA_F_RECOGIDA, PATA_F_CORTA, -1),
    espaldas_corre(0, dx_cola=0),
]

# ---------- correr de perfil (galope) ----------
# Cuatro cuadros: estirada en el aire, caen las manos, recogida (las cuatro
# patas juntas bajo la panza) e impulso con las de atrás.
PATA_P_EST_ADELANTE = grilla("""
....offo....
....offfoo..
.....offffoo
......ooowwo
.........oo.
............
............
""")
PATA_P_EST_ATRAS = grilla("""
....offo....
..oofffo....
oofffoo.....
owwooo......
.oo.........
............
............
""")
PATA_P_REC_ADELANTE = grilla("""
....offo....
....offfo...
.....offfo..
......offo..
......owwwo.
......ooooo.
............
""")
PATA_P_REC_ATRAS = grilla("""
....offo....
...offo.....
..offo......
.offo.......
.owwo.......
.oooo.......
............
""")
COLA_P_RECTA = grilla("""
.....
.....
ooo..
okkoo
oookk
""")


def perfil_corre(dy=0, cd=PATA_P_RECTA, ct=PATA_P_RECTA, ld=None, lt=None,
                 cola=COLA_P_RECTA, tronco=TRONCO_P, dy_cola=0, x_ct=0, x_lt=3):
    """Como perfil(), pero las patas acompañan al cuerpo (suben y bajan con él).
    Las lejanas repiten la pose de las cercanas si no se dice otra cosa."""
    ld = cd if ld is None else ld
    lt = ct if lt is None else lt
    return cuadro((lejana(lt), x_lt, 16 + dy), (lejana(ld), 6, 16 + dy),
                  (tronco, 0, dy), (cola, 0, 8 + dy + dy_cola),
                  (ct, x_ct, 17 + dy), (cd, 9, 17 + dy))


CORRE_DERECHA = [
    perfil_corre(0, PATA_P_EST_ADELANTE, PATA_P_EST_ATRAS),
    perfil_corre(1, PATA_P_ALZADA, PATA_P_EST_ATRAS, dy_cola=-1),
    perfil_corre(1, PATA_P_REC_ATRAS, PATA_P_REC_ADELANTE, x_ct=-2, x_lt=1),
    perfil_corre(0, PATA_P_EST_ADELANTE, PATA_P_ATRAS, x_ct=-2, x_lt=1, dy_cola=-1),
]

# ---------- llevar algo en la boca ----------
# La caminata de perfil con la boca entreabierta. El objeto NO va dibujado:
# se pega encima en el juego (o con `con_objeto`), colgando de BOCA_P.
TRONCO_P_LLEVA = con_filas(TRONCO_P, {
    11: "........okkffffffwwOOOoo",
    12: "...oooooookfffffwwwwwwo.",
    13: "..okggggkVvvvvvvvoooooo.",
})
BOCA_P = (20, 11)            # píxel de la boca (cuadro sin bajar), mirando a la derecha
LLEVA_DY = [1, 0, 1, 0]      # cuánto baja la cabeza en cada cuadro de LLEVA_DERECHA
LLEVA_DERECHA = [
    perfil(1, PATA_P_ADELANTE, PATA_P_ATRAS, PATA_P_ATRAS, PATA_P_ADELANTE, tronco=TRONCO_P_LLEVA),
    perfil(0, PATA_P_RECTA, PATA_P_ALZADA, PATA_P_ALZADA, PATA_P_RECTA, tronco=TRONCO_P_LLEVA, dy_cola=1),
    perfil(1, PATA_P_ATRAS, PATA_P_ADELANTE, PATA_P_ADELANTE, PATA_P_ATRAS, tronco=TRONCO_P_LLEVA),
    perfil(0, PATA_P_ALZADA, PATA_P_RECTA, PATA_P_RECTA, PATA_P_ALZADA, tronco=TRONCO_P_LLEVA, dy_cola=1),
]
# Objeto de muestra (una media), sólo para la preview. Su "agarre" es el
# píxel (2, 0): ese punto va en BOCA_P + (0, dy del cuadro).
OBJETO_MEDIA = grilla("""
.ooo..
.owo..
.oPo..
.opo..
.opoo.
.oppPo
..ooo.
""")
AGARRE_MEDIA = (2, 0)


def con_objeto(cuadros, objeto=OBJETO_MEDIA, agarre=AGARRE_MEDIA, dys=LLEVA_DY, boca=BOCA_P):
    """Copia de los cuadros con el objeto colgando de la boca."""
    salida = []
    for c, dy in zip(cuadros, dys):
        c = c.copy()
        pegar(c, objeto, boca[0] - agarre[0], boca[1] + dy - agarre[1])
        salida.append(c)
    return salida


# ---------- ladrar ----------
# Dos cuadros: toma aire (agachada, boca cerrada) y "¡guau!" (sube 1 px con la
# boca abierta). Para un ladrido: cuadro 1 un instante y volver al 0.
TRONCO_P_LADRA = con_filas(TRONCO_P, {
    11: "........okkffffffwRRRRoo",
    12: "...oooooookfffffwwRPPo..",
    13: "..okggggkVvvvvvvvowwwo..",
    14: "..okkgkkkkkkkkfswoooo...",
})
LADRA_DERECHA = [
    perfil(1, cola=COLA_P_MEDIA),
    perfil(0, PATA_P_ALZADA, ld=PATA_P_ALZADA, tronco=TRONCO_P_LADRA),
]
CABEZA_F_LADRA = con_filas(CABEZA_F, {
    13: ".....offwwwnwwwFfo......",
    14: "......oofoRPRofoo.......",
}) + grilla("""
.........owwwo..........
..........ooo...........
""")
LADRA_ABAJO = [
    frente(1, cola=COLA_F_2),
    frente(0, cabeza=CABEZA_F_LADRA),
]

# ---------- sentada de perfil ----------
# La cabeza y el collar son los de TRONCO_P (filas 0 a 11); cambia el cuerpo.
CABEZA_P_SOLA = TRONCO_P[:12]
CABEZA_P_SOLA_PARPADEO = TRONCO_P_PARPADEO[:12]
CABEZA_P_SOLA_DORMIDA = cambiar(CABEZA_P_SOLA, {(16, 9): "O", (17, 9): "O"})
CUERPO_SENTADA_P = grilla("""
.......okkkfffffwwoooooo
......okkVvvvvvvvo......
.....okgkkkkkkfswo......
.....okggkkkkffwwo......
....okgggkkkkffwwo......
....okggkkkkkfffwo......
...okkgkkkkfkoffo.......
...okkkkkfffkoffo.......
..okkkkffffffoffo.......
..okkkfffffffoffo.......
..offfffffwwwowwwo......
..oooooooooooooooo......
""")


def sentada_p(cabeza=CABEZA_P_SOLA, y_cola=18):
    return cuadro((COLA_P_MEDIA, 0, y_cola), (CUERPO_SENTADA_P, 0, 12), cabeza)


SENTADA_DERECHA = [sentada_p(), sentada_p(CABEZA_P_SOLA_PARPADEO, 19)]

# ---------- acostada y durmiendo ----------
# Hecha un bollito: el lomo es un montículo detrás de la cabeza, que apoya el
# hocico sobre una mano. La base (fila 23) es donde toca la cama o el piso.
LOMO_ACOSTADA = grilla("""
....ooooooo.............
..ookggggkkoo...........
.okkggmggkkkko..........
.okgggggkkkkkko.........
okkggkkkkkkkkkko........
okkkkkkkkkkkkkko........
okkkkkkkkkkkkkko........
offkkkkkkkkkkkko........
offfkkkkkkkkkkko........
offffkkkkkkkkkko........
offfffkkkkkkkooooooooooo
okkkkffffwwwofffffwwwwwo
.oooooooooooooooooooooo.
""")


def acostada(cabeza=CABEZA_P_SOLA, dy_lomo=0):
    lomo = LOMO_ACOSTADA if not dy_lomo else LOMO_ACOSTADA[:4] + LOMO_ACOSTADA[5:]
    return cuadro((lomo, 0, 11 + dy_lomo), (cabeza, 0, 9))


ACOSTADA_DERECHA = [acostada(), acostada(CABEZA_P_SOLA_PARPADEO)]
DUERME_DERECHA = [acostada(CABEZA_P_SOLA_DORMIDA), acostada(CABEZA_P_SOLA_DORMIDA, 1)]

NUEVAS = {
    "duna_corre_abajo": CORRE_ABAJO,
    "duna_corre_arriba": CORRE_ARRIBA,
    "duna_corre_derecha": CORRE_DERECHA,
    "duna_lleva_derecha": LLEVA_DERECHA,
    "duna_ladra_derecha": LADRA_DERECHA,
    "duna_ladra_abajo": LADRA_ABAJO,
    "duna_sentada_derecha": SENTADA_DERECHA,
    "duna_acostada_derecha": ACOSTADA_DERECHA,
    "duna_duerme_derecha": DUERME_DERECHA,
}


# ======================================================================
#  RETRATOS 64x64
# ======================================================================
# Los retratos de diálogo son semi-realistas y se dibujan con otra técnica
# (polígonos medidos sobre las fotos), así que viven en duna_retratos.py.
from duna_retratos import RETRATOS  # noqa: E402


# ======================================================================
#  SALIDA
# ======================================================================
HOJAS = {
    "duna_quieta_abajo": QUIETA_ABAJO,
    "duna_camina_abajo": CAMINA_ABAJO,
    "duna_camina_arriba": CAMINA_ARRIBA,
    "duna_quieta_derecha": QUIETA_DERECHA,
    "duna_camina_derecha": CAMINA_DERECHA,
    "duna_sentada_abajo": SENTADA_ABAJO,
    "duna_olfatea_derecha": OLFATEA_DERECHA,
}
HOJAS.update(NUEVAS)
ESCALA = 6
TINTA = (0x6B, 0x3E, 0x2E, 255)


def ampliar(img, e=ESCALA):
    return img.resize((img.width * e, img.height * e), Image.NEAREST)


def preview(hojas, retratos, muestras=None):
    """muestras: hojas que se ven en la preview pero no son archivos del juego."""
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    bloques = [(n, ampliar(h)) for n, h in hojas.items()]
    bloques += [(n, ampliar(h)) for n, h in (muestras or {}).items()]
    bloques += [(f"duna_retrato_{n}", ampliar(r)) for n, r in retratos.items()]
    # filas: se van acomodando hasta ~900 px de ancho
    filas, fila, ancho = [], [], margen
    for n, b in bloques:
        if fila and (ancho + b.width + margen > 900 or n == "duna_retrato_contenta"):
            filas.append(fila)
            fila, ancho = [], margen
        fila.append((n, b))
        ancho += b.width + margen
    filas.append(fila)
    W = max(sum(b.width + margen for _, b in f) for f in filas) + margen
    H = sum(max(b.height for _, b in f) + alto_rotulo + margen for f in filas) + margen
    img = Image.new("RGBA", (W, H), CREMA)
    d = ImageDraw.Draw(img)
    y = margen
    for f in filas:
        x = margen
        for n, b in f:
            d.text((x, y), n if n.startswith("(") else n + ".png", fill=TINTA, font=fuente)
            img.paste(b, (x, y + alto_rotulo), b)
            x += b.width + margen
        y += max(b.height for _, b in f) + alto_rotulo + margen
    return img


def gif_animaciones(ruta, animaciones, por_fila=5, paso=100, tam=(24, 24), escala=ESCALA):
    """Un GIF con varias animaciones a la vez, en grilla. Las de 4 cuadros
    cambian en cada paso; las de 2 (o 1) cada dos pasos, más tranquilas."""
    margen = 12
    w, h = tam[0] * escala + margen, tam[1] * escala + margen
    n_filas = -(-len(animaciones) // por_fila)
    cuadros = []
    for t in range(8):
        img = Image.new("RGBA", (min(len(animaciones), por_fila) * w + margen,
                                 n_filas * h + margen), CREMA)
        for j, c in enumerate(animaciones):
            i = t % 4 if len(c) == 4 else (t // 2) % len(c)
            b = ampliar(c[i], escala)
            img.paste(b, (margen + (j % por_fila) * w, margen + (j // por_fila) * h), b)
        cuadros.append(img.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=64))
    cuadros[0].save(ruta, save_all=True, append_images=cuadros[1:], duration=paso, loop=0)


def gif_caminatas(ruta):
    caminatas = [CAMINA_ABAJO, CAMINA_DERECHA, CAMINA_ARRIBA]
    margen = 12
    cuadros = []
    for i in range(4):
        img = Image.new("RGBA", (len(caminatas) * (24 * ESCALA + margen) + margen,
                                 24 * ESCALA + 2 * margen), CREMA)
        for j, c in enumerate(caminatas):
            b = ampliar(c[i])
            img.paste(b, (margen + j * (24 * ESCALA + margen), margen), b)
        cuadros.append(img.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=64))
    cuadros[0].save(ruta, save_all=True, append_images=cuadros[1:], duration=120, loop=0)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    hojas = {n: hoja(c) for n, c in HOJAS.items()}
    for n, h in hojas.items():
        h.save(SALIDA / f"{n}.png")
    retratos = {n: f() for n, f in RETRATOS.items()}
    for n, r in retratos.items():
        r.save(SALIDA / f"duna_retrato_{n}.png")
    muestras = {"(muestra) duna_lleva_derecha + una media pegada en BOCA_P":
                hoja(con_objeto(LLEVA_DERECHA))}
    preview(hojas, retratos, muestras).save(SALIDA / "preview_duna.png")
    gif_caminatas(SALIDA / "preview_duna_camina.gif")
    gif_animaciones(SALIDA / "preview_duna_nuevas.gif",
                    [CORRE_ABAJO, CORRE_DERECHA, CORRE_ARRIBA, con_objeto(LLEVA_DERECHA),
                     LLEVA_DERECHA, LADRA_DERECHA, LADRA_ABAJO, SENTADA_DERECHA,
                     ACOSTADA_DERECHA, DUERME_DERECHA])
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))


if __name__ == "__main__":
    main()
