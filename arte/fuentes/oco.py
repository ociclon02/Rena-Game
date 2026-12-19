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

Ropa: la de "Diario" de la ficha (buzo gris con capucha, jean ancho celeste,
zapatillas blancas con detalle verde y suela de goma).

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
    # buzo gris cálido (violáceo, nada de gris neutro): sombra, base, luz
    "T": "#5d5262", "t": "#7b6f80", "u": "#9a8d9c",
    "c": "#b5a9b4",                                   # capucha / cordones
    # jean celeste: sombra, base, luz
    "J": "#6a82b4", "j": "#8eaad6", "l": "#b6cbea",
    # zapatillas: blanco, su sombra, detalle verde y suela de goma
    "w": "#fff8e8", "W": "#f3e6cf", "v": "#6f9a5a", "g": "#c98552", "G": "#9c5b3a",
}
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


def lejana(g):
    """La misma pierna, del lado de allá: más oscura."""
    t = str.maketrans({"l": "j", "j": "J", "w": "W", "g": "G"})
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
# El jopo: raya a la izquierda (de quien mira), volumen arriba y el flequillo
# cayendo en diagonal hacia la derecha sobre la frente.
CABEZA_F = grilla("""
...hhHHHD...
..hhHHHHHD..
.hhHHHHHHHD.
.hHsshHHHDD.
.HssssshHHD.
.SssEssEssS.
.SssEssEssS.
.spsssssspS.
.sssmwwmsSS.
..ssssssSS..
""")
CABEZA_F_PARPADEO = cambiar(CABEZA_F, {(4, 5): "s", (7, 5): "s"})

# cuello y buzo (14 de ancho, x=5): capucha como un rollo claro alrededor del
# cuello, dos cordones y el bolsillo canguro. Los brazos van aparte.
CUERPO_F = grilla("""
.....SssS.....
.uutccSSccttT.
uutttccccttTTT
...uttttttT...
...utcttctT...
...utcttctT...
...uttttttT...
...uttttttT...
...uttttttT...
...utTTTTtT...
...uTttttTT...
...uTttttTT...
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
.ljjJ
.ljjJ
.ljjJ
.ljjJ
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
ljjJ.
ljjJ.
ljjJ.
ljjJ.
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
# El jopo avanza por delante de la frente; oreja a la vista.
CABEZA_P = grilla("""
...hhHHHHh..
..hhHHHHHHHh
.hhHHHHHHHHh
.hHHHHHHHhs.
.HHHHHHHsss.
.HHHHHDssEs.
.DHHHSSssEs.
..DHDsssssss
...Dssspssm.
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
....ljjjJ...
....ljjjJ...
....ljjjJ...
....ljjjJ...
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


def preview(hojas):
    fuente = ImageFont.load_default()
    margen, alto_rotulo = 12, 14
    filas = [
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_quieto_abajo", "oco_camina_abajo", "oco_quieto_arriba")],
        [(n, ampliar(hojas[n], ESCALA)) for n in ("oco_camina_arriba", "oco_quieto_derecha", "oco_camina_derecha")],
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


def main():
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
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.iterdir())))


if __name__ == "__main__":
    main()
