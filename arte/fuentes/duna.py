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


def olfatea(dy=0, cola=COLA_P_ALTA):
    return cuadro((lejana(PATA_P_RECTA), 1, 16),
                  (CUERPO_OLF, 0, 10), (cola, 0, 6),
                  (PATA_P_RECTA, -2, 17), (PATA_P_RECTA, 5, 17), (CABEZA_OLF, 0, 7 + dy))


OLFATEA_DERECHA = [olfatea(0), olfatea(-1, COLA_P_MEDIA)]

TODO = [QUIETA_ABAJO, CAMINA_ABAJO, CAMINA_ARRIBA, QUIETA_DERECHA, CAMINA_DERECHA,
        SENTADA_ABAJO, OLFATEA_DERECHA]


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
ESCALA = 6
TINTA = (0x6B, 0x3E, 0x2E, 255)


def ampliar(img, e=ESCALA):
    return img.resize((img.width * e, img.height * e), Image.NEAREST)


def preview(hojas, retratos):
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    bloques = [(n, ampliar(h)) for n, h in hojas.items()]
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
    preview(hojas, retratos).save(SALIDA / "preview_duna.png")
    gif_caminatas(SALIDA / "preview_duna_camina.gif")
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))


if __name__ == "__main__":
    main()
