#!/usr/bin/env python3
"""Personajes y objetos del nivel de Puerto Madero (la noche del ramo).

Regenera todo con:  python3 arte/fuentes/puerto_madero_personajes.py

Qué escribe (todo con fondo transparente, contorno de 1 px, pies en la fila 47):

  personajes/ramo/ramo.png                  14x20, el ramo chico (espalda / manos de Oco)
  personajes/ramo/ramo_grande.png           28x40, el mismo ramo con más detalle
  personajes/senor_rosario/senor_rosario_{camina_derecha,camina_abajo}.png   4 cuadros de 24x48
  personajes/senor_rosario/senor_rosario_{quieto_derecha,quieto_abajo}.png   2 cuadros (parpadeo)
  personajes/abrazados/madero_abrazados.png 2 cuadros de 48x48 (balanceo; en el 2.º cierran los ojos de la risa)
  personajes/oco_madero/oco_madero_ramo_derecha.png   2 cuadros de 24x48: Oco de perfil con
                                            los dos brazos extendidos (el ramo NO está
                                            pintado: lo pone el juego, ver ANCLA_RAMO)
  personajes/preview_puerto_madero.png      todo x4 sobre azul noche (no es del juego)

Cómo está hecho:
  * El señor del rosario es una `Persona` de gente.py (mismo cuerpo generado,
    misma caminata) con tres agregados: gorro de lana, campera gastada con un
    remiendo y el rosario colgado al cuello sobre la campera.
  * Los abrazados y Oco con el ramo se arman con las PARTES de rena.py / oco.py
    ya vestidas de "madero" (se ejecutan con runpy, igual que `hojas_de_ropa`),
    así que la cara, el pelo y los colores son idénticos a sus otros sprites.
  * El ramo se dibuja a mano: flores de 3x3 (chico) o 5x5 (grande) sobre un
    cono de papel kraft con moño.
"""
import runpy
import sys
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gente  # noqa: E402
from gente import Persona, grilla, superponer, CARA_F, CARA_P  # noqa: E402
from duna import cambiar, hoja, ampliar  # noqa: E402
from oco import contornear  # noqa: E402

RAIZ = AQUI.parent
PERS = RAIZ / "personajes"
NADA = (0, 0, 0, 0)


def rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def lienzo(w, h):
    return Image.new("RGBA", (w, h), NADA)


def P(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


# ======================================================================
#  1. EL RAMO
# ======================================================================
# flor: (luz, base, sombra, centro)
FLORES = {
    "rosa":     ("#f9d2cc", "#f4a6ac", "#d97a88", "#f7d97e"),
    "amarillo": ("#fbe9a8", "#f2c14e", "#d49a2e", "#e08a4e"),
    "blanco":   ("#fffdf4", "#fff8e8", "#e2d3c0", "#f2c14e"),
    "lila":     ("#d8c4e6", "#b497cf", "#8a6fa8", "#fbe9a8"),
    "naranja":  ("#f7c08e", "#ee9450", "#c46a34", "#f7d97e"),
    "fucsia":   ("#f08aa0", "#d9577a", "#a83a5c", "#f7d97e"),
}
FLORES = {k: tuple(rgba(c) for c in v) for k, v in FLORES.items()}
HOJA_L, HOJA, HOJA_S = rgba("#a8c483"), rgba("#6f9a5a"), rgba("#3f6b4a")
KRAFT_L, KRAFT, KRAFT_S, KRAFT_SS = rgba("#ecd2a4"), rgba("#d8b584"), rgba("#b88f5e"), rgba("#96704a")
CINTA_L, CINTA, CINTA_S = rgba("#f08aa0"), rgba("#d9577a"), rgba("#a83a5c")

FLOR_3 = ["Lbb",
          "bCb",
          "bbD"]
FLOR_5 = [".LLb.",
          "LLbbb",
          "LbCCb",
          "bbCbD",
          ".bDD."]


def flor(img, x, y, color, forma):
    L, b, D, C = FLORES[color]
    for j, fila in enumerate(forma):
        for i, ch in enumerate(fila):
            if ch != ".":
                P(img, x + i, y + j, {"L": L, "b": b, "D": D, "C": C}[ch])


def ramo_chico():
    """12x18 de dibujo + contorno = 14x20. Flores arriba (filas 0..8), cono de
    kraft (8..15) con el moño en la 12..13 y los tallos abajo (16..17)."""
    im = lienzo(12, 18)
    # el cono de papel: se angosta hacia abajo; solapa clara a la izquierda
    for y, (x0, x1) in enumerate([(0, 11), (1, 10), (1, 10), (2, 9), (2, 9), (3, 8), (4, 7), (4, 7), (4, 7)], start=7):
        for x in range(x0, x1 + 1):
            pliegue = x0 + (y - 7) + 3
            col = KRAFT_L if x < pliegue - 1 else KRAFT_S if x == pliegue - 1 or x == x1 else KRAFT
            P(im, x, y, col)
    # el verde que asoma entre las flores
    for (x, y) in ((2, 1), (9, 1), (2, 2), (9, 2), (5, 0), (6, 0), (0, 6), (11, 6), (0, 3), (11, 3),
                   (4, 9), (7, 9), (10, 7), (1, 7)):
        P(im, x, y, HOJA if (x + y) % 2 else HOJA_S)
    P(im, 1, 2, HOJA_L); P(im, 10, 2, HOJA_L)
    # las flores: 2 arriba, 4 al medio, 3 abajo
    for (x, y, c) in ((3, 0, "rosa"), (6, 0, "amarillo"),
                      (0, 3, "naranja"), (3, 3, "blanco"), (6, 3, "lila"), (9, 3, "rosa"),
                      (1, 6, "lila"), (4, 6, "amarillo"), (7, 6, "blanco"),
                      ):
        flor(im, x, y, c, FLOR_3)
    P(im, 10, 6, FLORES["naranja"][1]); P(im, 10, 7, FLORES["naranja"][2]); P(im, 11, 6, HOJA)
    P(im, 0, 6, HOJA); P(im, 0, 7, HOJA_S)
    # el moño
    for x in range(3, 9):
        P(im, x, 13, CINTA if x not in (5, 6) else CINTA_L)
    for (x, y, c) in ((2, 12, CINTA_L), (2, 13, CINTA), (2, 14, CINTA_S), (9, 12, CINTA), (9, 13, CINTA),
                      (9, 14, CINTA_S), (3, 12, CINTA), (8, 12, CINTA_S), (3, 14, CINTA_S), (8, 14, CINTA_S),
                      (4, 15, CINTA), (7, 15, CINTA_S)):
        P(im, x, y, c)
    # los tallos
    for y in (16, 17):
        P(im, 5, y, HOJA); P(im, 6, y, HOJA_S)
    P(im, 5, 15, KRAFT); P(im, 6, 15, KRAFT_S)
    out = lienzo(14, 20)
    out.alpha_composite(im, (1, 1))
    return contornear(out)


def ramo_grande():
    """26x38 de dibujo + contorno = 28x40: el mismo ramo al doble, con pétalos,
    hojas, el pliegue del papel y el moño con sus dos cintas."""
    W, H = 26, 38
    im = lienzo(W, H)
    # --- el cono de kraft (filas 12..31)
    for y in range(12, 32):
        k = (y - 12) / 19
        x0 = round(0 + 10 * k)
        x1 = round(25 - 10 * k)
        pl = x0 + round((y - 12) * 0.55) + 6          # el pliegue: la solapa de adelante
        for x in range(x0, x1 + 1):
            if x == x1 or x == x1 - 1 and y % 3 == 0:
                col = KRAFT_SS
            elif x == pl:
                col = KRAFT_SS
            elif x == pl - 1:
                col = KRAFT_S
            elif x < pl:
                col = KRAFT_L if x > x0 else KRAFT
            else:
                col = KRAFT if (x + y) % 7 else KRAFT_S
            P(im, x, y, col)
    for x in range(0, 26):                               # el borde de arriba del papel, en picos
        if x % 4 in (0, 1):
            P(im, x, 11, KRAFT_L if x < 13 else KRAFT)
    # --- el follaje: una cúpula verde detrás de las flores
    cx, cy, rx, ry = 12.5, 8.5, 12.2, 9.2
    for y in range(0, 19):
        for x in range(W):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                P(im, x, y, HOJA_S if (x * 3 + y * 5) % 4 == 0 else HOJA if (x + y) % 3 else HOJA_L)
    for (x, y) in ((0, 9), (0, 10), (25, 9), (25, 10), (1, 13), (24, 13), (12, 0), (13, 0), (3, 2), (22, 2)):
        P(im, x, y, HOJA)
    # --- las flores (2, 4, 3, 2) y florcitas blancas sueltas
    for (x, y, c) in ((7, 0, "rosa"), (14, 0, "amarillo"),
                      (1, 4, "naranja"), (7, 5, "blanco"), (13, 5, "lila"), (19, 4, "fucsia"),
                      (4, 9, "lila"), (10, 10, "amarillo"), (16, 10, "blanco"), (21, 9, "naranja"),
                      (7, 14, "rosa"), (14, 15, "lila")):
        flor(im, x, y, c, FLOR_5)
    for (x, y) in ((12, 3), (5, 3), (20, 2), (0, 12), (24, 7), (13, 13), (20, 15), (4, 15), (25, 12)):
        P(im, x, y, FLORES["blanco"][0])
    for (x, y) in ((12, 4), (6, 4), (3, 14), (21, 15), (12, 14), (19, 9)):
        P(im, x, y, HOJA_L)
    # --- el moño
    for y in (26, 27):                                   # la cinta que aprieta el papel
        for x in range(8, 18):
            P(im, x, y, CINTA_L if y == 26 else CINTA)
    lazo = ["..LL.",
            ".LccS",
            "LccSS",
            ".cSS.",
            "..S.."]
    for j, fila in enumerate(lazo):
        for i, ch in enumerate(fila):
            if ch == ".":
                continue
            col = {"L": CINTA_L, "c": CINTA, "S": CINTA_S}[ch]
            P(im, 6 + i, 24 + j, col)                    # lazo izquierdo
            P(im, 19 - i, 24 + j, CINTA if ch == "L" else col)   # lazo derecho
    for (x, y) in ((12, 25), (13, 25), (12, 26), (13, 26), (12, 27), (13, 27), (12, 28), (13, 28)):   # el nudo
        P(im, x, y, CINTA_S if x == 13 or y == 28 else CINTA_L)
    for k in range(5):                                   # las dos cintas que cuelgan
        P(im, 10 - (k > 2), 29 + k, CINTA); P(im, 11 - (k > 2), 29 + k, CINTA_S)
        P(im, 14 + (k > 1), 29 + k, CINTA_L); P(im, 15 + (k > 1), 29 + k, CINTA)
    # --- los tallos (filas 32..37), cortados en bisel
    for y in range(32, 38):
        for x, col in ((11, HOJA_L), (12, HOJA), (13, HOJA_S), (14, HOJA)):
            if y == 37 and x in (11, 14):
                continue
            P(im, x, y, col)
    P(im, 10, 36, HOJA); P(im, 15, 35, HOJA_S)
    out = lienzo(28, 40)
    out.alpha_composite(im, (1, 1))
    return contornear(out)


# ======================================================================
#  2. EL SEÑOR DEL ROSARIO
# ======================================================================
# Telas propias (se agregan al kit de gente.py sólo en memoria: gente.py no cambia).
gente.TELAS["campera_gastada"] = ("#8d8a6a", "#6c6b52", "#4c4d40")     # verde seco, desteñido
gente.TELAS["pantalon_gastado"] = ("#7d7386", "#5b5266", "#3f3a4c")    # gris violáceo oscuro
gente.TELAS["buzo_abajo"] = ("#c9a67a", "#b08a62", "#8a6a4a")          # lo que asoma por el cuello

# Letras nuevas de la paleta del señor:
#   G K k  gorro: base, sombra, luz      b B  vuelta del gorro (tejido acanalado)
#   R r    cuentas del rosario (clara / en sombra)     X  la crucecita
#   q      remiendo de la campera
PALETA_SENOR = {"G": "#56678f", "K": "#3c476c", "k": "#7486ae", "b": "#a3afd0", "B": "#6577a0",
                "R": "#fff8e8", "r": "#dcc7a0", "X": "#f7d97e", "q": "#8a7a5a"}

GORRO_F = grilla("""
..kGGGGGGK..
.kGGGGGGGGK.
.kGGGGGGGGK.
.bBbBbBbBbB.
............
............
............
............
............
............
""")
GORRO_P = grilla("""
..kGGGGGGK..
.kGGGGGGGGK.
.kGGGGGGGGK.
.bBbBbBbBbB.
.HHH........
.DHH........
.DH.........
............
............
............
""")
# barba gris entera pero prolija: patillas, bigote y mentón; la boca queda a la vista
BARBA_SENOR_F = grilla("""
............
............
............
............
............
............
.H........D.
.HHhhhhhhHD.
.HHHH..HHHD.
..HHHHHHDD..
""")
BARBA_SENOR_P = grilla("""
............
............
............
............
............
............
.....H......
....HHHhhh..
...HHHHHH...
....DHHHHH..
""")
GORRO_TOPE = ["...kGGGGK..."]            # una fila más arriba de la cabeza: el gorro abulta


class Senor(Persona):
    def _paleta(self):
        super()._paleta()
        self.rgba.update({k: rgba(v) for k, v in PALETA_SENOR.items()})

    def _cabezas(self):
        f = superponer(superponer(CARA_F, GORRO_F), BARBA_SENOR_F)
        p = superponer(superponer(CARA_P, GORRO_P), BARBA_SENOR_P)
        self.cab_f, self.cab_p = f, p
        self.cab_f_parp = cambiar(f, {(4, 5): "s", (7, 5): "s"})
        self.cab_p_parp = cambiar(p, {(9, 5): "s"})

    def _imagen(self, capas):
        cabezas = (self.cab_f, self.cab_f_parp, self.cab_p, self.cab_p_parp)
        extra = [(GORRO_TOPE, x, y - 1) for g, x, y in capas if any(g is c for c in cabezas)]
        return super()._imagen(capas + extra)

    def _torso_f(self):
        g = super()._torso_f()
        # el rosario: dos hilos de cuentas que bajan del cuello y se juntan en
        # el pecho, una cuenta más y la cruz
        cuentas = {(4, 2): "R", (4, 3): "r", (5, 4): "R", (5, 5): "r", (6, 6): "R",
                   (9, 2): "R", (9, 3): "r", (8, 4): "R", (8, 5): "r", (7, 6): "R",
                   (7, 7): "r",
                   (7, 8): "X", (6, 9): "X", (7, 9): "X", (8, 9): "X", (7, 10): "X"}
        remiendo = {(4, 11): "q", (5, 11): "q", (4, 12): "q", (5, 12): "q"}
        return cambiar(g, {**remiendo, **cuentas})

    def _torso_p(self):
        g, x = super()._torso_p()
        cuentas = {(5, 2): "R", (6, 3): "r", (6, 4): "R", (6, 5): "r", (6, 6): "R", (6, 7): "r",
                   (6, 8): "X", (6, 9): "X", (5, 9): "X", (6, 10): "X"}
        return cambiar(g, cuentas), x

    def _brazo_f(self, lado):
        g = super()._brazo_f(lado)
        if lado == "der":                      # un remiendo en el codo
            g = cambiar(g, {(0, 6): "q", (0, 7): "q"})
        return g


SENOR = Senor("senor_rosario",
              "señor en situación de calle: gorro de lana, barba gris, campera gastada y un rosario al cuello",
              alt=44, piel="triguena", pelo=("corto", "gris"), barba="barba",
              arriba=("buzo", "campera_gastada", "buzo_abajo"), mangas="largas",
              abajo=("pantalon", "pantalon_gastado"), calzado="marron")


def hojas_senor():
    h = SENOR.hojas()
    return {"senor_rosario_quieto_abajo": h["quieta_abajo"],
            "senor_rosario_quieto_derecha": h["quieta_derecha"],
            "senor_rosario_camina_abajo": h["camina_abajo"],
            "senor_rosario_camina_derecha": h["camina_derecha"]}


# ======================================================================
#  3 y 4. RENA Y OCO CON LA ROPA DE ESA NOCHE (partes de rena.py / oco.py)
# ======================================================================
def _modulo(nombre, ropa="madero"):
    return runpy.run_path(str(AQUI / f"{nombre}.py"), init_globals={"ROPA": ropa},
                          run_name=f"{nombre}_ropa")


_R = _O = None


def partes():
    global _R, _O
    if _R is None:
        _R, _O = _modulo("rena"), _modulo("oco")
    return _R, _O


def capa(mod, w, h, *piezas):
    """Pega grillas del módulo (rena u oco) en un lienzo de w x h y lo contornea."""
    img = lienzo(w, h)
    for g, x, y in piezas:
        mod["pegar"](img, g, x, y)
    return contornear(img)


# ---------------------------------------------------------------- abrazados
def abrazo(dx=0, rie=False):
    """Un cuadro de 48x48. Oco de frente a la izquierda; Rena a su lado,
    pegada, con la cabeza volcada hacia él y el brazo cruzándole la cintura
    (como en la foto de la costanera); la mano de él asoma en el hombro de
    ella. `dx`: cuánto se hamacan de la cintura para arriba."""
    R, O = partes()
    OX, RX = 8, 20
    im = lienzo(48, 48)
    # --- Oco: piernas quietas; torso, brazo libre y cabeza se hamacan
    cab_o = O["CABEZA_F_PARPADEO"] if rie else O["CABEZA_F"]
    im.alpha_composite(capa(
        O, 48, 48,
        (O["PIERNA_F_IZQ"], OX + 6, 31), (O["PIERNA_F_DER"], OX + 13, 31),
        (O["CADERA_F"], OX + 7, 26),
        (O["CUERPO_F"], OX + 5 + dx, 11),
        (O["BRAZO_F_IZQ"], OX + 5 + dx, 13),
        (cab_o, OX + 6 + dx + 1, 1)))
    # --- Rena: sin brazos (van aparte), el torso 1 px hacia él y la cabeza 2
    cab_r = R["CABEZA_F_PARPADEO"] if rie else R["CABEZA_F"]
    im.alpha_composite(capa(
        R, 48, 48,
        (R["PIERNA_F_IZQ"], RX + 7, 34), (R["PIERNA_F_DER"], RX + 13, 34),
        (R["POLLERA_F"], RX + 5, 28),
        (R["CUERPO_F"], RX + 4 + dx, 15),
        (cab_r, RX + 4 + dx, 5)))
    # --- la mano de Oco en el hombro de ella (el brazo le pasa por la espalda)
    x0 = RX + 16 + dx
    im.alpha_composite(capa(O, 48, 48, (["nN.", "nnN", "sSN", "sS."], x0, 16)))
    # --- el brazo de Rena: baja del hombro y cruza hasta la cintura de él
    brazo = ["................NNnM",
             "................NnnM",
             "................NnnM",
             "................NnnM",
             ".ssNNNNNNNNNNNNNNnnM",
             "ssSNnnnnnnnnnnnnnnMM",
             ".sSMMMMMMMMMMMMMMMM."]
    im.alpha_composite(capa(R, 48, 48, (brazo, RX - 3 + dx, 19)))
    return im


def hoja_abrazados():
    return hoja([abrazo(0), abrazo(1, rie=True)])


# ---------------------------------------------------------------- Oco con el ramo
# Dónde poner ramo.png (su esquina de arriba a la izquierda) en cada cuadro de
# oco_madero_ramo_derecha.png para que quede agarrado: el juego dibuja primero
# el ramo y encima a Oco (las manos tapan el pie del cono).
ANCLA_RAMO = [(19, 3), (19, 4)]

BRAZO_RAMO_CERCA = [".VVV........",
                    ".VVnnnN.....",
                    ".VnnnnnnnNss",
                    "..NNnnnnnNss",
                    "....NNNNNN.."]
BRAZO_RAMO_LEJOS = ["NNNNN.",
                    "NNNNNS"]


def oco_ramo(dy=0, parpadeo=False):
    _, O = partes()
    lej = O["lejana"]
    cab = O["CABEZA_P_PARPADEO"] if parpadeo else O["CABEZA_P"]
    return capa(O, 24, 48,
                (lej(O["PIERNA_P_RECTA"]), 7, 31), (O["PIERNA_P_RECTA"], 8, 31),
                (O["CADERA_P"], 11, 26 + dy),
                (O["TORSO_P"], 8, 11 + dy),
                (BRAZO_RAMO_LEJOS, 17, 14 + dy),
                (BRAZO_RAMO_CERCA, 11, 13 + dy),
                (cab, 6, 1 + dy))


def hoja_oco_ramo():
    return hoja([oco_ramo(), oco_ramo(1, True)])


# ======================================================================
#  SALIDA
# ======================================================================
NOCHE = (0x1c, 0x22, 0x44, 255)
PISO = (0x3a, 0x3e, 0x5c, 255)


def preview(ramo, grande, senor, abrazados, oco_r, e=4):
    R, O = partes()
    piezas = [ramo, grande]
    piezas += [hoja(senor[n]) for n in ("senor_rosario_quieto_abajo", "senor_rosario_quieto_derecha",
                                        "senor_rosario_camina_abajo", "senor_rosario_camina_derecha")]
    fila1 = piezas
    # fila 2: los abrazados, Oco con el ramo (suelto y con el ramo puesto en su
    # ancla), y la escala: el señor entre Rena y Oco, Oco con el ramo a la espalda
    con_ramo = lienzo(40 * 2, 48)
    for i in range(2):
        ax, ay = ANCLA_RAMO[i]
        con_ramo.alpha_composite(ramo, (i * 40 + ax, ay))
        con_ramo.alpha_composite(oco_r.crop((i * 24, 0, i * 24 + 24, 48)), (i * 40, 0))
    escala = lienzo(24 * 5, 48)
    rq = Image.open(PERS / "rena_madero" / "rena_madero_quieta_derecha.png").convert("RGBA").crop((0, 0, 24, 48))
    oq = Image.open(PERS / "oco_madero" / "oco_madero_quieto_abajo.png").convert("RGBA").crop((0, 0, 24, 48))
    escala.alpha_composite(con_ramo.crop((0, 0, 40, 48)), (0, 0))
    escala.alpha_composite(rq.transpose(Image.FLIP_LEFT_RIGHT), (34, 0))
    escala.alpha_composite(senor["senor_rosario_quieto_abajo"][0], (66, 0))
    escala.alpha_composite(oq, (92, 0))
    fila2 = [abrazados, oco_r, con_ramo, escala]
    m = 6
    W = max(sum(p.width + m for p in f) for f in (fila1, fila2)) + m
    H = 48 * 2 + m * 3
    img = Image.new("RGBA", (W, H), NOCHE)
    for k, f in enumerate((fila1, fila2)):
        y0 = m + k * (48 + m)
        for x in range(W):
            for y in range(y0 + 47, y0 + 48 + 2):
                P(img, x, y, PISO)
        x = m
        for p in f:
            img.alpha_composite(p, (x, y0 + 48 - p.height))
            x += p.width + m
    return ampliar(img, e)


def main():
    for d in ("ramo", "senor_rosario", "abrazados", "oco_madero"):
        (PERS / d).mkdir(parents=True, exist_ok=True)
    ramo, grande = ramo_chico(), ramo_grande()
    ramo.save(PERS / "ramo" / "ramo.png")
    grande.save(PERS / "ramo" / "ramo_grande.png")
    senor = hojas_senor()
    for n, cuadros in senor.items():
        hoja(cuadros).save(PERS / "senor_rosario" / f"{n}.png")
    abrazados = hoja_abrazados()
    abrazados.save(PERS / "abrazados" / "madero_abrazados.png")
    oco_r = hoja_oco_ramo()
    oco_r.save(PERS / "oco_madero" / "oco_madero_ramo_derecha.png")
    preview(ramo, grande, senor, abrazados, oco_r).save(PERS / "preview_puerto_madero.png")
    print("ramo", ramo.size, "· ramo_grande", grande.size, "· abrazados", abrazados.size,
          "· oco_ramo", oco_r.size, "· ancla del ramo", ANCLA_RAMO)


if __name__ == "__main__":
    main()
