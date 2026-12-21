#!/usr/bin/env python3
"""Las FIGURAS GRANDES de las escenas que no son top-down (la cena y el parque).

Regenera todo con:  python3 arte/fuentes/figuras_grandes.py

Mismo estilo que los fondos de `escenario_cena_parque.py`: contorno #4a2f2a por fuera de
cada parte, luz de arriba a la izquierda, 2 o 3 tonos planos por color, sin antialiasing.

Todo se dibuja en COORDENADAS DEL SCRIPT de Godot (las del mundo de cada sala) sobre un
lienzo de 480x270 y al final se recorta siempre la misma caja, así todas las capas de una
figura miden lo mismo y se apilan con la misma posición:

LA MESA (scripts/zonas/cena/mesa.gd) -> cena/figuras/mesa_*.png, todas de 200x210.
    Posición en el mundo de la mesa: esquina en (140, 0)  [= CABEZA + (-100, -74)].
    Las capas de la CABEZA (cabeza, pelo, ojos, cejas, boca, rubor, aros, vincha, lentes)
    se corren además `giro` px en x, como hace hoy `_dibujar_el_otro`.
    Orden de abajo hacia arriba:
      Oco:   mesa_oco_cuerpo, mesa_oco_cabeza, ojos, cejas, boca, rubor
             (Puerto Madero: mesa_oco_cuerpo_madero en vez del cuerpo, la camisa crema; además
             mesa_oco_boca_trompita y mesa_oco_gota, la gotita de sudor, que es capa de cabeza)
      Rena:  mesa_rena_pelo_<id>_atras, mesa_rena_cuerpo, mesa_rena_ropa_<id>,
             mesa_rena_abrigo_<id>, mesa_rena_detalle_collar, mesa_rena_cabeza,
             mesa_rena_pelo_<id>_frente, mesa_rena_detalle_<aros|vincha|lentes>,
             ojos, cejas, boca, rubor
    Todo va entre mesa_pared.png y mesa_mesa.png (el mantel tapa de la fila 196 para abajo).
  mesa_mozo.png: hoja de 2 cuadros de 52x124 (camina hacia la derecha; alternar cada ~0,3 s).
    Esquina en (_mozo_x - 20, 78). Va entre mesa_pared.png y el de enfrente.

EL VESTIDOR (vestidor.gd) -> cena/figuras/vestidor_*.png, todas de 120x204.
    Esquina en CENTRO_ESPEJO + (-60, -102) = (76, 48).
    Orden: pelo_<id>_atras, cuerpo, ropa_<id>, abrigo_<id>, detalle_collar,
           pelo_<id>_frente, detalle_<aros|vincha|lentes>.

EL PARQUE (scripts/zonas/sueno/parque.gd) -> sueno/figuras/parque_*.png, de 80x88.
    Esquina en p + (-44, -84) para Rena y p + (-35, -84) para Oco (está espejado), con p = (206, 214) para Rena (mira a la derecha) y (270, 214)
    para Oco (mira a la izquierda). Variantes: _mira (se miran) y _baja (mira el pasto).
    Van entre parque_fondo.png y parque_frente.png.

Las anclas quedan también en cena/figuras/anclas.json y sueno/figuras/anclas.json.
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from escenario_cuarto import TINTA, VACIO, contornear, h  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CENA = RAIZ / "escenarios" / "cena"
SUENO = RAIZ / "escenarios" / "sueno"
F_CENA = CENA / "figuras"
F_SUENO = SUENO / "figuras"

# --- Paleta (la de la guía de estilo) ------------------------------------------------
PIEL0, PIEL1, PIEL2, PIEL3 = h("#fde6d2"), h("#f6d3b8"), h("#e8b096"), h("#c98a72")
PECA, RUBOR, RUBOR2 = h("#e0a384"), h("#f4ae9f"), h("#ee9a92")
LAB0, LAB1, LAB2 = h("#7a3a3c"), h("#9a4a48"), h("#cf7672")
BLANCO_OJO, DIENTE = h("#fff8e8"), h("#fff8e8")
OSC = h("#2e1f1f")
# pelo cobrizo de Rena (sombra -> brillo) y castaño oscuro de Oco
RP0, RP1, RP2, RP3 = h("#74341c"), h("#9a4526"), h("#c86a34"), h("#e59356")
OP0, OP1, OP2, OP3 = h("#2e1f1f"), h("#3f2823"), h("#5c3729"), h("#7e4e36")
IRIS_R, IRIS_O = h("#7a5228"), h("#5a3a20")
CEJA_R, CEJA_O = h("#8a5636"), h("#3f2823")
PEST = h("#422a24")
# buzo de Oco: crema/hueso con capucha y un estampado chiquito oscuro (ropa base del 19/12, la del sprite)
BZ0, BZ1, BZ2, BZ3 = h("#b99a72"), h("#cdb088"), h("#ecdcbc"), h("#fbf0d8")
CORDON = h("#b99a72")
ESTAMPA = h("#4a2f2a")
JEAN0, JEAN1, JEAN2 = h("#4f6a9c"), h("#6f8ec2"), h("#97b3dc")
CREMA0, CREMA1, CREMA2 = h("#d8bd9c"), h("#f3e6cf"), h("#fff8e8")
ORO0, ORO1, ORO2 = h("#a8742c"), h("#f2c14e"), h("#fff1c1")
LENTE0, LENTE1 = h("#3a2622"), h("#8f6048")
MARR0, MARR1, MARR2 = h("#5e4030"), h("#80583f"), h("#9c7452")
BOTA0, BOTA1, BOTA2 = h("#4a5a2c"), h("#6f8440"), h("#a3b062")
NEGRO0, NEGRO1, NEGRO2 = h("#33262a"), h("#4d3b40"), h("#75606a")


def tonos(c, osc=0.22, cla=0.2):
    """(sombra, base, luz) de un color: sombra tirando a bordó y luz a crema (nunca gris)."""
    c = h(c) if isinstance(c, str) else c
    s = tuple(round(c[i] * (1 - osc) + (70, 30, 45)[i] * osc) for i in range(3)) + (255,)
    lz = tuple(round(c[i] * (1 - cla) + (255, 244, 214)[i] * cla) for i in range(3)) + (255,)
    return s, c, lz


# --- Herramientas ----------------------------------------------------------------------
def capa(w=480, alto=270):
    return Image.new("RGBA", (w, alto), VACIO)


class T:
    """Transformación 'cara -> lienzo': (dx, dy) medidos desde el punto medio de los ojos, en
    píxeles de la figura de la mesa; `k` los achica para el vestidor."""

    def __init__(self, cx, cy, k=1.0):
        self.cx, self.cy, self.k = cx, cy, k

    def __call__(self, dx, dy):
        return (round(self.cx + dx * self.k), round(self.cy + dy * self.k))

    def pts(self, lista):
        return [self(x, y) for x, y in lista]

    def sim(self, lista):
        """Polígono simétrico: los puntos de la mitad derecha, de arriba hacia abajo."""
        return self.pts(lista + [(-x, y) for x, y in reversed(lista)])

    def r(self, v):
        return max(1, round(v * self.k))


def poli(img, pts, c):
    ImageDraw.Draw(img).polygon(pts, fill=c)


def elip(img, centro, rx, ry, c):
    x, y = centro
    ImageDraw.Draw(img).ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)


def rect(img, a, b, c):
    x0, y0 = a
    x1, y1 = b
    ImageDraw.Draw(img).rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=c)


def linea(img, pts, c, w=1):
    ImageDraw.Draw(img).line(pts, fill=c, width=w)


def punto(img, p, c):
    if 0 <= p[0] < img.size[0] and 0 <= p[1] < img.size[1]:
        img.putpixel(p, c)


def adentro(img, pintar):
    """Pinta sólo sobre lo que ya está pintado (para sombras y dibujos de la tela)."""
    tmp = capa(*img.size)
    pintar(tmp)
    a = ImageChops.multiply(tmp.getchannel("A"), img.getchannel("A"))
    tmp.putalpha(a)
    img.alpha_composite(tmp)


def borde(img, dx, dy, color, solo=None, n=1):
    """Sombra (o luz) de forma: tiñe los píxeles cuyo vecino a (dx, dy) está vacío.
    Con dx, dy > 0 es la sombra de abajo a la derecha; con < 0, la luz de arriba a la izquierda."""
    w, alto = img.size
    src = img.copy().load()
    px = img.load()
    for y in range(alto):
        for x in range(w):
            p = src[x, y]
            if not p[3] or (solo is not None and p != solo):
                continue
            for i in range(1, n + 1):
                nx, ny = x + dx * i, y + dy * i
                if not (0 <= nx < w and 0 <= ny < alto) or not src[nx, ny][3]:
                    px[x, y] = color
                    break


def recortar_a(img, mascara):
    """Deja de `img` sólo lo que cae donde `mascara` es opaca."""
    a = ImageChops.multiply(img.getchannel("A"), mascara.getchannel("A"))
    img.putalpha(a)
    return img


def quitar(img, mascara):
    a = ImageChops.subtract(img.getchannel("A"), mascara.getchannel("A"))
    img.putalpha(a)
    return img


def apilar(*capas):
    out = capa(*capas[0].size)
    for c in capas:
        if c is not None:
            out.alpha_composite(c)
    return out


def ampliar(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


# =========================================================================================
# LA CABEZA DE FRENTE (mesa y, achicada, vestidor)
# =========================================================================================
def cara(t, quien):
    """La cabeza pelada: piel, orejas, nariz, sombras. Sin ojos, cejas ni boca."""
    img = capa()
    if quien == "oco":           # cara redonda
        elip(img, t(0, -2), t.r(23), t.r(24), PIEL1)
        elip(img, t(0, 8), t.r(21.5), t.r(19.4), PIEL1)
    else:                        # más ovalada, mentón fino
        elip(img, t(0, -2), t.r(22), t.r(24), PIEL1)
        elip(img, t(0, 8), t.r(19), t.r(17), PIEL1)
        elip(img, t(0, 14), t.r(13), t.r(13.4), PIEL1)
    for lado in (-1, 1):         # orejas
        elip(img, t(23 * lado, 3), t.r(3), t.r(5), PIEL1)
    borde(img, 1, 1, PIEL2, n=t.r(3))
    borde(img, -1, -1, PIEL0, solo=PIEL1, n=1)
    for lado in (-1, 1):
        x, y = t(23 * lado, 3)
        punto(img, (x, y), PIEL2)
        punto(img, (x, y + 1), PIEL2)
    # nariz: sombra chica del lado de la sombra y un punto de luz
    x, y = t(1, 6)
    for p in ((x + 1, y - 2), (x + 2, y - 1), (x + 2, y), (x + 1, y + 1), (x, y + 1)) if t.k == 1 else \
            ((x + 1, y - 1), (x + 1, y), (x, y + 1)):
        punto(img, p, PIEL2)
    if t.k == 1:
        punto(img, (x - 1, y - 1), PIEL0)
        punto(img, (x - 2, y + 1), PIEL2)
    if quien == "rena":          # pecas en la nariz y los cachetes
        pecas = [(-13, 5), (-10, 7), (-15, 8), (-7, 5), (-11, 3), (8, 5), (11, 7), (14, 4), (16, 8), (12, 3),
                 (-3, 3), (4, 2), (-17, 5)]
        for dx, dy in pecas[::1 if t.k == 1 else 2]:
            punto(img, t(dx, dy), PECA)
        for lado in (-1, 1):     # un rubor suave de base
            x, y = t(14 * lado, 10)
            rect(img, (x - 2, y), (x + 2, y + (1 if t.k == 1 else 0)), RUBOR)
    else:
        for lado in (-1, 1):
            x, y = t(15 * lado, 10)
            rect(img, (x - 2, y), (x + 2, y + 1), h("#f2bba4"))
    return img


def pelo_oco(t):
    """Castaño oscuro, corto, con el jopo peinado hacia un costado."""
    img = capa()
    fuera = [(-24, -2), (-26, -12), (-25, -22), (-20, -30), (-12, -35), (-2, -37), (6, -39), (14, -40),
             (21, -37), (26, -29), (28, -18), (27, -8), (25, -2)]
    dentro = [(23, -6), (22, -12), (17, -17), (9, -15), (1, -12), (-7, -15), (-14, -17), (-20, -12), (-22, -6)]
    poli(img, t.pts(fuera + dentro), OP2)
    borde(img, 1, 1, OP1, n=2)
    # mechones: el jopo barre de izquierda (raya) a derecha
    for a, b, c in [((-16, -28), (-21, -14), OP1), ((-9, -32), (-15, -18), OP3), ((-10, -30), (4, -20), OP1),
                    ((-4, -34), (12, -22), OP3), ((2, -35), (17, -24), OP1), ((8, -37), (21, -27), OP3),
                    ((14, -37), (24, -26), OP1), ((-14, -31), (-19, -20), OP3), ((-2, -31), (8, -24), OP3)]:
        linea(img, [t(*a), t(*b)], c)
    poli(img, t.pts([(-22, -6), (-20, -13), (-14, -17), (-18, -11), (-21, -5)]), OP1)
    return img


def ojos(t, quien, dx=0, dy=0, parpado=0, cerrados=False, abiertos=False):
    """Los dos ojos (blanco, iris, pestañas). dx, dy: adónde mira; parpado: filas que baja."""
    img = capa()
    iris = IRIS_O if quien == "oco" else IRIS_R
    for lado in (-1, 1):
        ox, oy = t(10 * lado, 0)
        if cerrados:
            linea(img, [(ox - 4, oy), (ox - 2, oy + 1), (ox + 2, oy + 1), (ox + 4, oy)], PEST)
            continue
        arriba = oy - (4 if abiertos else 3) + parpado
        abajo = oy + 2
        for y in range(arriba, abajo + 1):
            corta = 1 if y in (arriba, abajo) else 0
            rect(img, (ox - 4 + corta, y), (ox + 4 - corta, y), BLANCO_OJO)
        # iris de 5x5 con pupila y reflejo
        ix, iy = ox + dx, oy + dy
        for y in range(iy - 2, iy + 3):
            for x in range(ix - 2, ix + 3):
                if arriba <= y <= abajo and abs(x - ox) <= 4 - (1 if y in (arriba, abajo) else 0):
                    centro = abs(x - ix) <= 1 and abs(y - iy) <= 1
                    punto(img, (x, y), OSC if centro else iris)
        if arriba <= iy - 1:
            punto(img, (ix - 1, iy - 1), BLANCO_OJO)
        # pestañas (línea de arriba) y sombra del párpado de abajo
        rect(img, (ox - 4, arriba - 1), (ox + 4, arriba - 1), PEST)
        punto(img, (ox - 5 * 1, arriba), PEST)
        punto(img, (ox + 5, arriba), PEST)
        if quien == "rena":
            punto(img, (ox + 5 * lado + lado, arriba - 1), PEST)     # pestaña de afuera
        if parpado:
            rect(img, (ox - 4, arriba - 1 - parpado), (ox + 4, arriba - 2), PIEL2 if parpado > 1 else PIEL1)
            rect(img, (ox - 3, arriba - 1 - parpado), (ox + 3, arriba - 1 - parpado), PIEL2)
        rect(img, (ox - 3, abajo + 1), (ox + 3, abajo + 1), PIEL2)
    return img


def cejas(t, quien, sube=0, pregunta=False):
    img = capa()
    c = CEJA_O if quien == "oco" else CEJA_R
    for lado in (-1, 1):
        ox, oy = t(10 * lado, -9)
        oy -= sube
        if pregunta:      # arqueadas, con la punta de adentro más alta
            linea(img, [(ox - 5 * lado, oy - 1), (ox - 1 * lado, oy - 2), (ox + 3 * lado, oy - 1), (ox + 5 * lado, oy + 1)], c)
            if quien == "oco":
                linea(img, [(ox - 5 * lado, oy), (ox - 1 * lado, oy - 1), (ox + 3 * lado, oy)], c)
        else:
            linea(img, [(ox - 5 * lado, oy), (ox + 2 * lado, oy - 1), (ox + 5 * lado, oy + 1)], c)
            if quien == "oco":
                linea(img, [(ox - 5 * lado, oy + 1), (ox + 2 * lado, oy), (ox + 4 * lado, oy + 1)], c)
    return img


def boca(t, quien, cual):
    img = capa()
    x, y = t(0, 14)
    if cual == "sonrisa":           # cerrada, comisuras para arriba
        ancho = 7 if quien == "oco" else 6
        linea(img, [(x - ancho, y - 1), (x - ancho + 2, y + 1), (x + ancho - 2, y + 1), (x + ancho, y - 1)], LAB1)
        punto(img, (x - ancho - 1, y - 2), PIEL2)
        punto(img, (x + ancho + 1, y - 2), PIEL2)
        rect(img, (x - 2, y + 3), (x + 2, y + 3), PIEL2)
        if quien == "rena":
            rect(img, (x - 3, y + 2), (x + 3, y + 2), LAB2)
    elif cual == "risa":            # sonrisa grande con dientes
        ancho = 8 if quien == "oco" else 7
        poli(img, [(x - ancho, y - 1), (x + ancho, y - 1), (x + ancho - 3, y + 4), (x - ancho + 3, y + 4)], LAB0)
        rect(img, (x - ancho + 2, y), (x + ancho - 2, y + 1), DIENTE)
        rect(img, (x - 2, y + 3), (x + 2, y + 3), LAB2)
        punto(img, (x - ancho - 1, y - 2), LAB1)
        punto(img, (x + ancho + 1, y - 2), LAB1)
    elif cual == "timida":          # chiquita, apretada (después del cruce)
        linea(img, [(x - 3, y), (x + 3, y)], LAB1)
        punto(img, (x + 4, y - 1), LAB1)
        rect(img, (x - 1, y + 2), (x + 1, y + 2), PIEL2)
    elif cual == "aire":            # toma aire: está por preguntar
        elip(img, (x, y + 1), 2, 2, LAB0)
        punto(img, (x, y + 2), LAB2)
        rect(img, (x - 1, y + 4), (x + 1, y + 4), PIEL2)
    elif cual == "habla":
        elip(img, (x, y + 1), 4, 3, LAB0)
        rect(img, (x - 2, y - 1), (x + 2, y - 1), DIENTE)
        rect(img, (x - 1, y + 3), (x + 1, y + 3), LAB2)
    elif cual in ("mastica_1", "mastica_2"):
        d = -1 if cual == "mastica_1" else 1
        linea(img, [(x - 3 + d, y + (d > 0)), (x + 3 + d, y + (d < 0))], LAB1)
        rect(img, (x - 1 + d, y + 2), (x + 1 + d, y + 2), PIEL2)
        # el cachete lleno, de un lado y del otro
        cx_, cy_ = t(15 * d, 11)
        linea(img, [(cx_ - 2, cy_ + 4), (cx_ + 1, cy_ + 4), (cx_ + 3, cy_ + 2), (cx_ + 3, cy_ - 1)] if d > 0 else
              [(cx_ + 2, cy_ + 4), (cx_ - 1, cy_ + 4), (cx_ - 3, cy_ + 2), (cx_ - 3, cy_ - 1)], PIEL2)
    elif cual == "trompita":        # los labios juntos y para adelante (la selfie de Puerto Madero)
        elip(img, (x, y + 1), 3, 3, LAB1)
        rect(img, (x - 4, y), (x + 4, y + 2), LAB1)
        rect(img, (x - 2, y - 2), (x + 2, y + 4), LAB1)
        rect(img, (x - 3, y + 1), (x + 3, y + 1), LAB0)
        rect(img, (x - 2, y - 1), (x, y - 1), LAB2)
        rect(img, (x - 1, y + 3), (x + 1, y + 3), LAB2)
        rect(img, (x - 1, y + 6), (x + 1, y + 6), PIEL2)
        for lado in (-1, 1):        # los cachetes chupados
            linea(img, [(x + 7 * lado, y - 1), (x + 8 * lado, y + 2)], PIEL2)
    return img


def rubor(t):
    img = capa()
    for lado in (-1, 1):
        x, y = t(15 * lado, 9)
        rect(img, (x - 4, y - 2), (x + 4, y + 2), RUBOR2)
        rect(img, (x - 5, y - 1), (x + 5, y + 1), RUBOR2)
        for i in (-3, 0, 3):       # rayitas de vergüenza
            linea(img, [(x + i + 1, y - 1), (x + i - 1, y + 1)], h("#d9737a"))
    return img


# --- El pelo de Rena -------------------------------------------------------------------
def _mechones(img, t, xs, y0, y1, c, paso=1):
    def pintar(tmp):
        for i, x in enumerate(xs):
            a = t(x, y0 + (i * 7) % 11)
            b = t(x + (0.5 if x > 0 else -0.5), y1 - (i * 5) % 13)
            linea(tmp, [a, b], c)
    adentro(img, pintar)


CASCO = [(0, -34), (10, -33), (20, -28), (26, -19), (28, -6)]           # borde de arriba del pelo
FRENTE_V = [(19, -4), (18, -12), (12, -20), (0, -25)]                  # raya al medio, V invertida
FRENTE_ATADO = [(21, -2), (20, -12), (13, -21), (0, -24)]              # tirado para atrás


def pelo_rena(t, cual):
    """Devuelve (atrás, frente). El largo es el de siempre: casi hasta la cintura."""
    atras, frente = capa(), capa()
    largo = 104
    if cual in ("suelto", "media_cola"):
        # atrás: la cortina entera, oscura (se ve entre el cuello y los mechones de adelante)
        poli(atras, t.sim([(0, -30), (24, -24), (28, -6), (29, 40), (28, largo - 4)]), RP1)
        _mechones(atras, t, [-22, -16, -9, 9, 15, 23], 20, largo - 6, RP0)
        if cual == "suelto":
            cort = CASCO + [(29, 30), (28, largo - 8), (25, largo), (20, largo - 3), (17, largo - 1),
                            (16, 60), (17, 26), (19, 8)] + FRENTE_V
        else:      # media cola: la parte de arriba atada atrás, lo de abajo cae desde atrás de la oreja
            cort = CASCO + [(29, 30), (28, largo - 8), (25, largo), (20, largo - 3), (18, largo - 1),
                            (17, 60), (19, 26), (22, 12), (25, 8), (24, 2)] + FRENTE_ATADO
        poli(frente, t.sim(cort), RP2)
        borde(frente, 1, 0, RP1, n=1)
        _mechones(frente, t, [-26, -22, 20, 24, -19], -10, largo - 3, RP1)
        _mechones(frente, t, [-24, 22], -14, largo - 20, RP3)
        for a, b, c in [((-2, -31), (-14, -22), RP3), ((-8, -31), (-20, -18), RP1), ((3, -31), (15, -22), RP1),
                        ((9, -30), (22, -16), RP3), ((-14, -29), (-25, -10), RP3), ((16, -28), (26, -10), RP1)]:
            adentro(frente, lambda tmp, a=a, b=b, c=c: linea(tmp, [t(*a), t(*b)], c))
        linea(frente, [t(0, -33), t(0, -26)], RP1)          # la raya
        if cual == "media_cola":
            elip(frente, t(0, -34), t.r(5), t.r(3), RP1)   # el nudito
            rect(frente, t(-3, -32), t(3, -31), h("#e05a7a"))
    else:
        # atado: sólo el casco, con las orejas a la vista
        cort = CASCO + [(27, 0), (25, 2), (24, -2)] + FRENTE_ATADO
        poli(frente, t.sim(cort), RP2)
        borde(frente, 1, 0, RP1, n=1)
        for a, b, c in [((-2, -31), (-12, -24), RP3), ((-8, -31), (-20, -18), RP1), ((3, -31), (14, -23), RP1),
                        ((9, -30), (22, -16), RP3), ((-14, -29), (-25, -8), RP3), ((16, -28), (26, -8), RP1),
                        ((-4, -27), (-17, -17), RP1), ((6, -27), (18, -17), RP3)]:
            adentro(frente, lambda tmp, a=a, b=b, c=c: linea(tmp, [t(*a), t(*b)], c))
        linea(frente, [t(0, -33), t(0, -25)], RP1)
        poli(atras, t.sim([(0, -30), (24, -24), (26, -6), (22, 12)]), RP1)    # la nuca
        if cual == "colita":       # la cola cae sobre el hombro (a la derecha de la pantalla)
            poli(atras, t.pts([(22, -20), (33, -16), (38, -2), (39, 40), (36, 72), (31, 80), (28, 66),
                               (28, 20), (24, 0)]), RP2)
            borde(atras, 1, 0, RP1, n=2)
            _mechones(atras, t, [31, 35], -8, 74, RP3)
            _mechones(atras, t, [33], -8, 76, RP1)
            rect(frente, t(25, -14), t(29, -8), h("#e05a7a"))          # la gomita
            rect(frente, t(28, -14), t(29, -8), h("#b8405e"))
        elif cual == "trenza":     # trenza por adelante del hombro
            for i in range(9):
                y = 6 + i * 9
                x = 27 - i * 0.9 + (1 if i % 2 else -1)
                elip(frente, t(x, y), t.r(5 - i * 0.2), t.r(6), RP2)
                adentro(frente, lambda tmp, x=x, y=y, i=i: linea(
                    tmp, [t(x - 4, y + 3 * (1 if i % 2 else -1)), t(x + 4, y - 3 * (1 if i % 2 else -1))], RP1))
                punto(frente, t(x - 2, y - 3), RP3)
            rect(frente, t(18, 86), t(23, 89), h("#e05a7a"))
            poli(frente, t.pts([(18, 90), (23, 90), (22, 99), (20, 101), (18, 97)]), RP2)
            poli(atras, t.pts([(20, -16), (30, -8), (31, 8), (24, 8)]), RP1)
        elif cual == "rodete":
            elip(frente, t(0, -39), t.r(11), t.r(9), RP2)
            adentro(frente, lambda tmp: (ImageDraw.Draw(tmp).arc(
                [t(-8, -45)[0], t(-8, -45)[1], t(8, -33)[0], t(8, -33)[1]], 200, 80, fill=RP1),
                ImageDraw.Draw(tmp).arc([t(-5, -43)[0], t(-5, -43)[1], t(4, -36)[0], t(4, -36)[1]], 180, 300, fill=RP3)))
            borde(frente, 1, 1, RP1, solo=RP2, n=1)
            for lado in (-1, 1):   # dos mechoncitos sueltos
                linea(frente, [t(22 * lado, -2), t(23 * lado, 8), t(22 * lado, 14)], RP2)
    return contornear(atras), contornear(frente)


# =========================================================================================
# EL BUSTO: cuello, hombros, brazos y la ropa (mesa y, achicado, vestidor)
# =========================================================================================
HOMBRO_R, HOMBRO_O = 39, 50          # medio ancho de hombros (con brazos)
FIN = 140                            # hasta dónde baja el busto (dy)


def _torso_pts(hw, cuello=12, y0=29, caida=9, fin=FIN, ancho_abajo=None):
    """Medio contorno (lado derecho) de un torso con hombros caídos y brazos pegados."""
    ab = ancho_abajo if ancho_abajo is not None else hw + 3
    return [(cuello, y0), (hw - 8, y0 + 4), (hw, y0 + caida + 3), (hw + 2, y0 + 30), (ab, fin)]


def cuerpo_base(t, quien):
    """Cuello, escote y brazos de piel (Rena lleva una musculosa crema por si falta la ropa)."""
    img = capa()
    hw = HOMBRO_R if quien == "rena" else HOMBRO_O
    cu = 9 if quien == "rena" else 11
    poli(img, t.sim([(cu, 18), (cu, 29), (hw - 10, 33), (hw - 2, 40), (hw, 60), (hw, 112), (hw - 3, 120),
                     (hw - 9, 120), (hw - 11, 112), (hw - 12, FIN)]), PIEL1)
    borde(img, 1, 0, PIEL2, n=t.r(2))
    adentro(img, lambda tmp: poli(tmp, t.sim([(cu + 1, 17), (cu, 25), (0, 29)]), PIEL2))     # sombra del mentón
    adentro(img, lambda tmp: (linea(tmp, [t(4, 31), t(14, 33)], PIEL2), linea(tmp, [t(-4, 31), t(-14, 33)], PIEL2)))
    if quien == "rena":
        def musculosa(tmp):
            poli(tmp, t.sim([(8, 33), (16, 31), (19, 31), (hw - 13, 60), (hw - 13, FIN)]), CREMA1)
            poli(tmp, t.sim([(0, 46), (10, 40), (13, 33), (8, 33)]), PIEL1)
            linea(tmp, [t(hw - 13, 62), t(hw - 13, FIN)], CREMA0)
        adentro(img, musculosa)
        for lado in (-1, 1):       # la mano
            adentro(img, lambda tmp, lado=lado: linea(tmp, [t((hw - 11) * lado, 108), t((hw - 11) * lado, 119)], PIEL3))
    return contornear(img)


def buzo(t, hw, col, fin=FIN, capucha=True, cordon=CORDON, gigante=False, cordon_largo=26):
    """Buzo con capucha: el de Oco y el 'buzo gigante' de Rena."""
    s, b, lz = col
    img = capa()
    ext = 6 if gigante else 0
    poli(img, t.sim([(11, 27), (hw - 8, 31), (hw + ext, 41), (hw + 3 + ext, 70), (hw + 4 + ext, fin - 14),
                     (hw - 6, fin - 10), (hw - 9, fin)]), b)
    borde(img, 1, 0, s, n=t.r(3))
    borde(img, -1, -1, lz, solo=b, n=1)

    def pliegues(tmp):
        for lado in (-1, 1):
            linea(tmp, [t((hw - 12) * lado, 58), t((hw - 13) * lado, fin)], s)           # el brazo
            linea(tmp, [t((hw - 4) * lado + ext * lado, 52), t((hw - 9) * lado, 62)], s)
        linea(tmp, [t(hw - 20, 60), t(hw - 15, 84)], s)
        poli(tmp, t.pts([(-hw + 2, 44), (-hw + 14, 36), (-hw + 16, 40), (-hw + 5, 50)]), lz)
        # el cuello en V con la remera de abajo
        poli(tmp, t.sim([(0, 43), (9, 29), (12, 27)]), CREMA1)
        poli(tmp, t.sim([(0, 36), (8, 27), (10, 27)]), PIEL1)
        poli(tmp, t.sim([(0, 33), (8, 26), (10, 26)]), PIEL2)
    adentro(img, pliegues)
    img = contornear(img)
    if capucha:        # la capucha caída: dos rollos a los lados del cuello
        cap = capa()
        for lado in (-1, 1):
            poli(cap, t.pts([(8 * lado, 26), (16 * lado, 22), (25 * lado, 26), (28 * lado, 34), (20 * lado, 40),
                             (8 * lado, 46), (2 * lado, 46), (1 * lado, 42), (9 * lado, 34)]), b)
        borde(cap, 1, 1, s, n=2)
        borde(cap, -1, -1, lz, solo=b, n=1)
        img.alpha_composite(contornear(cap))
        for lado in (-1, 1):       # los cordones
            x, y = t(7 * lado, 46)
            rect(img, (x, y), (x, y + t.r(cordon_largo + 4 * lado)), cordon)
            rect(img, (x, y + t.r(cordon_largo + 4 * lado)), (x, y + t.r(cordon_largo + 3 + 4 * lado)), s)
    return img


def cuerpo_oco(t):
    img = apilar(cuerpo_base(t, "oco"), buzo(t, HOMBRO_O, (BZ1, BZ2, BZ3), cordon_largo=14))
    # el estampado chiquito del pecho: una figurita oscura, sin texto (y lejos de los cordones,
    # para que no arme una carita)
    x, y = t(0, 74)
    rect(img, (x - 4, y - 5), (x + 4, y - 4), ESTAMPA)       # un renglón
    rect(img, (x - 2, y - 2), (x + 2, y + 3), ESTAMPA)       # el dibujito
    rect(img, (x - 3, y), (x + 3, y + 1), ESTAMPA)
    punto(img, (x - 1, y - 1), BZ2)
    punto(img, (x + 1, y - 1), BZ2)
    return img


# --- La ropa de Rena (ids de dialogos/cena.txt) ---------------------------------------
def ropa_busto(t, cual, color):
    """La parte de arriba de cada conjunto. Devuelve la capa ya contorneada."""
    s, b, lz = tonos(color)
    hw = HOMBRO_R
    img = capa()
    if cual == "vestido":          # floreado, de breteles: hombros y brazos al aire
        poli(img, t.sim([(9, 30), (15, 28), (19, 31), (hw - 13, 58), (hw - 13, 100), (hw - 9, FIN)]), b)
        adentro(img, lambda tmp: poli(tmp, t.sim([(0, 48), (9, 42), (12, 30), (9, 30)]), VACIO))
        img = quitar(img, _mascara(lambda m: poli(m, t.sim([(0, 46), (9, 41), (12, 30), (8, 29)]), OSC)))
        borde(img, 1, 0, s, n=t.r(2))

        def flores(tmp):
            linea(tmp, [t(-hw + 14, 92), t(hw - 14, 92)], s)       # la cintura
            for i, (dx, dy) in enumerate([(-18, 52), (-6, 60), (8, 50), (19, 62), (-14, 74), (2, 76), (16, 82),
                                          (-21, 104), (-8, 98), (6, 108), (20, 100), (-14, 122), (0, 128), (14, 120),
                                          (-22, 136), (24, 132), (-2, 46)]):
                x, y = t(dx, dy)
                c = CREMA2 if i % 3 else ORO2
                for p in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)):
                    punto(tmp, p, c)
                punto(tmp, (x, y), ORO1 if i % 3 else h("#e05a7a"))
        adentro(img, flores)
    elif cual == "jean_camisa":    # camisa clara, con cuello y botones
        poli(img, t.sim(_torso_pts(hw, cuello=10, y0=28, fin=FIN - 10) + [(hw - 6, FIN - 8), (hw - 9, FIN)]), b)
        borde(img, 1, 0, CREMA0, n=t.r(3))

        def det(tmp):
            for lado in (-1, 1):
                linea(tmp, [t((hw - 12) * lado, 58), t((hw - 13) * lado, FIN)], CREMA0)
                linea(tmp, [t((hw - 3) * lado, 50), t((hw - 9) * lado, 60)], CREMA0)
            poli(tmp, t.sim([(0, 42), (7, 30), (10, 28)]), PIEL1)
            poli(tmp, t.sim([(0, 36), (7, 28), (10, 27)]), PIEL2)
            linea(tmp, [t(0, 42), t(0, FIN)], CREMA0)
            for dy in (52, 66, 80, 94, 108, 122):
                punto(tmp, t(1, dy), h("#c9a57e"))
                punto(tmp, t(2, dy), h("#c9a57e"))
        adentro(img, det)
        img = contornear(img)
        cu = capa()                # el cuello de la camisa
        for lado in (-1, 1):
            poli(cu, t.pts([(8 * lado, 25), (13 * lado, 25), (17 * lado, 33), (9 * lado, 42), (2 * lado, 40)]), CREMA2)
        borde(cu, 1, 1, CREMA0, n=1)
        img.alpha_composite(contornear(cu))
        return img
    elif cual == "buzo":
        return buzo(t, hw + 3, (s, b, lz), cordon=CREMA2, gigante=True)
    elif cual == "enterito":       # jardinero: pechera y breteles sobre una remera crema
        rem = capa()
        poli(rem, t.sim([(10, 28), (hw - 8, 32), (hw + 1, 42), (hw + 2, 66), (hw - 11, 68), (hw - 12, FIN)]), CREMA1)
        borde(rem, 1, 0, CREMA0, n=t.r(2))
        adentro(rem, lambda tmp: (poli(tmp, t.sim([(0, 36), (8, 29), (10, 28)]), PIEL1),
                                  linea(tmp, [t(hw - 12, 56), t(hw - 12, 68)], CREMA0),
                                  linea(tmp, [t(-hw + 12, 56), t(-hw + 12, 68)], CREMA0)))
        img.alpha_composite(contornear(rem))
        ent = capa()
        poli(ent, t.sim([(13, 52), (17, 52), (hw - 13, 84), (hw - 12, FIN)]), b)
        for lado in (-1, 1):
            poli(ent, t.pts([(12 * lado, 52), (17 * lado, 52), (20 * lado, 30), (15 * lado, 29)]), b)
        borde(ent, 1, 0, s, n=t.r(2))

        def det(tmp):
            rect(tmp, t(-7, 62), t(7, 74), lz)                     # el bolsillo de la pechera
            rect(tmp, t(-6, 63), t(6, 73), b)
            linea(tmp, [t(-7, 66), t(7, 66)], lz)
            linea(tmp, [t(-hw + 13, 96), t(hw - 13, 96)], s)
            linea(tmp, [t(-hw + 13, 99), t(hw - 13, 99)], lz)
            for lado in (-1, 1):
                x, y = t(15 * lado, 54)
                rect(tmp, (x - 1, y - 1), (x + 1, y + 1), ORO1)
        adentro(ent, det)
        img.alpha_composite(contornear(ent))
        return img
    else:                          # "pollera": el sweater de lana
        poli(img, t.sim(_torso_pts(hw + 1, cuello=11, y0=27, fin=FIN - 12) + [(hw - 6, FIN - 10), (hw - 9, FIN)]), b)
        borde(img, 1, 0, s, n=t.r(3))
        borde(img, -1, -1, lz, solo=b, n=1)

        def lana(tmp):
            for lado in (-1, 1):
                linea(tmp, [t((hw - 11) * lado, 58), t((hw - 12) * lado, FIN)], s)
            for dx in range(-hw + 14, hw - 13, 6):                 # el tejido: ochos
                for dy in range(48, FIN, 6):
                    x, y = t(dx + (3 if (dy // 6) % 2 else 0), dy)
                    punto(tmp, (x, y), lz)
                    punto(tmp, (x + 1, y + 1), s)
            poli(tmp, t.sim([(0, 40), (10, 36), (15, 27), (10, 26)]), lz)       # el cuello redondo
            poli(tmp, t.sim([(0, 35), (8, 32), (11, 26), (8, 26)]), PIEL1)
            poli(tmp, t.sim([(0, 31), (8, 28), (10, 26), (8, 26)]), PIEL2)
            for dx in range(-12, 13, 3):
                x, y = t(dx, 37 - abs(dx) * 0.5)
                punto(tmp, (x, y), s)
            for lado in (-1, 1):                                    # el puño
                rect(tmp, t((hw + 4) * lado, FIN - 18), t((hw - 8) * lado, FIN - 13), lz)
        adentro(img, lana)
    return contornear(img)


def _mascara(pintar):
    m = capa()
    pintar(m)
    return m


def abrigo_busto(t, cual, color):
    s, b, lz = tonos(color)
    hw = HOMBRO_R
    img = capa()
    if cual in ("campera", "tapado"):
        fin = FIN
        ext = 3 if cual == "campera" else 5
        for lado in (-1, 1):       # dos paños abiertos, con la manga
            poli(img, t.pts([(10 * lado, 26), ((hw - 7) * lado, 30), ((hw + ext) * lado, 40),
                             ((hw + ext + 3) * lado, 70), ((hw + ext + 3) * lado, fin - 12), ((hw - 6) * lado, fin - 8),
                             ((hw - 9) * lado, fin), (15 * lado, fin), (14 * lado, 80), (12 * lado, 48)]), b)
        borde(img, 1, 0, s, n=t.r(2))
        borde(img, -1, -1, lz, solo=b, n=1)

        def det(tmp):
            for lado in (-1, 1):
                linea(tmp, [t((hw - 11) * lado, 58), t((hw - 12) * lado, fin)], s)
                if cual == "campera":      # costuras y bolsillo con botón
                    linea(tmp, [t(17 * lado, 50), t(17 * lado, fin)], lz)
                    rect(tmp, t(19 * lado, 66), t((hw - 15) * lado, 67), lz)
                    punto(tmp, t((hw - 20) * lado + lado, 70), ORO1)
                    rect(tmp, t((hw + 6) * lado, fin - 20), t((hw - 8) * lado, fin - 19), lz)
                else:                      # botones grandes
                    for dy in (70, 92, 114):
                        x, y = t(18 * lado, dy)
                        if lado == 1:
                            rect(tmp, (x - 1, y - 1), (x, y), s)
        adentro(img, det)
        img = contornear(img)
        sol = capa()                       # las solapas
        for lado in (-1, 1):
            if cual == "campera":
                poli(sol, t.pts([(9 * lado, 24), (16 * lado, 24), (24 * lado, 33), (17 * lado, 46), (11 * lado, 40)]), lz)
            else:
                poli(sol, t.pts([(9 * lado, 24), (17 * lado, 24), (27 * lado, 38), (22 * lado, 50), (24 * lado, 54),
                                 (13 * lado, 74), (11 * lado, 44)]), b)
        borde(sol, 1, 1, s if cual == "tapado" else b, n=1)
        img.alpha_composite(contornear(sol))
        return img
    if cual == "bufanda":                  # enorme: tapa el cuello y medio pecho
        poli(img, t.sim([(0, 17), (12, 16), (22, 20), (27, 28), (26, 38), (18, 46), (0, 50)]), b)
        poli(img, t.pts([(-24, 30), (-8, 34), (-6, 96), (-10, 100), (-22, 98), (-25, 60)]), b)   # la punta que cuelga
        borde(img, 1, 1, s, n=t.r(2))
        borde(img, -1, -1, lz, solo=b, n=1)

        def det(tmp):
            linea(tmp, [t(-24, 26), t(-6, 31), t(10, 30), t(25, 24)], s)
            linea(tmp, [t(-26, 34), t(-8, 40), t(8, 40), t(24, 34)], s)
            linea(tmp, [t(-16, 42), t(-15, 92)], s)
            for dy in range(50, 92, 8):
                punto(tmp, t(-20, dy), lz)
                punto(tmp, t(-11, dy + 4), lz)
        adentro(img, det)
        img = contornear(img)
        for dx in (-22, -18, -14, -10):    # los flecos
            x, y = t(dx, 100)
            rect(img, (x, y), (x, y + t.r(5)), b)
        return img
    return img


# --- Los detalles ---------------------------------------------------------------------
def detalle(t, cual):
    """Devuelve (capa, pegada_a) con pegada_a = "cabeza" o "cuerpo"."""
    img = capa()
    if cual == "aros":             # argollas doradas
        for lado in (-1, 1):
            x, y = t(24 * lado, 11)
            r = t.r(3)
            ImageDraw.Draw(img).ellipse([x - r, y - r, x + r, y + r], outline=ORO1)
            punto(img, (x - r + 1, y - r + 1), ORO2)
            punto(img, (x + r, y + 1), ORO0)
        return img, "cabeza"
    if cual == "collar":           # perlitas
        n = 11
        for i in range(n):
            a = (i - (n - 1) / 2) / ((n - 1) / 2)
            x, y = t(a * 12, 42 - 10 * a * a)
            punto(img, (x, y), h("#fff8e8"))
            punto(img, (x, y + 1), h("#d9cfe0"))
        x, y = t(0, 44)
        rect(img, (x - 1, y), (x + 1, y + 2), ORO1)
        punto(img, (x, y + 1), ORO2)
        return img, "cuerpo"
    if cual == "vincha":
        c0, c1, c2 = tonos("#e05a7a")
        pts = [(-27, -6), (-25, -18), (-19, -27), (-10, -32), (0, -34), (10, -32), (19, -27), (25, -18), (27, -6)]
        linea(img, t.pts(pts), c1, w=t.r(4))
        linea(img, t.pts([(x * 0.96, y + 2.6) for x, y in pts]), c0, w=1)
        linea(img, t.pts([(x, y - 1) for x, y in pts[2:5]]), c2, w=1)
        return contornear(img), "cabeza"
    if cual == "lentes":           # los de sol, sobre la cabeza (su firma): marco amarillo, lentes oscuras
        for lado in (-1, 1):
            x, y = t(10 * lado, -29)
            elip(img, (x, y), t.r(7), t.r(5), ORO1)
            elip(img, (x, y), t.r(5), t.r(3), LENTE0)
            punto(img, (x - 2, y - 1), LENTE1)
            punto(img, (x - 1, y - 2), LENTE1)
            linea(img, [t(17 * lado, -28), t(25 * lado, -20)], ORO1)
        rect(img, t(-3, -30), t(3, -29), ORO1)
        borde(img, 1, 1, ORO0, solo=ORO1, n=1)
        return contornear(img), "cabeza"
    return img, "cabeza"


# --- Oco en Puerto Madero: la camisa crema de la noche de La Parolaccia -------------------
CAM0, CAM1, CAM2 = h("#d6c2a4"), h("#f6ecd8"), h("#fffaf0")


def camisa(t, hw, fin=FIN):
    """Camisa crema/blanca abotonada, con el cuello abierto y sin saco."""
    s, b, lz = CAM0, CAM1, CAM2
    img = capa()
    poli(img, t.sim([(11, 27), (hw - 8, 31), (hw, 41), (hw + 3, 70), (hw + 4, fin - 14),
                     (hw - 6, fin - 10), (hw - 9, fin)]), b)
    borde(img, 1, 0, s, n=t.r(3))
    borde(img, -1, -1, lz, solo=b, n=1)

    def pliegues(tmp):
        for lado in (-1, 1):
            linea(tmp, [t((hw - 12) * lado, 58), t((hw - 13) * lado, fin)], s)           # el brazo
            linea(tmp, [t((hw - 4) * lado, 52), t((hw - 9) * lado, 62)], s)
            linea(tmp, [t((hw - 16) * lado, 70), t((hw - 24) * lado, 78)], s)            # arrugas de la tela
            linea(tmp, [t((hw - 15) * lado, 96), t((hw - 26) * lado, 102)], s)
            linea(tmp, [t(9 * lado, 66), t(14 * lado, 84)], s)
        poli(tmp, t.pts([(-hw + 2, 44), (-hw + 14, 36), (-hw + 16, 40), (-hw + 5, 50)]), lz)
        # el cuello abierto: se le ve el pecho
        poli(tmp, t.sim([(0, 52), (9, 29), (12, 27)]), PIEL1)
        poli(tmp, t.sim([(0, 36), (8, 26), (11, 26)]), PIEL2)
        linea(tmp, [t(2, 40), t(1, 52)], PIEL2)
        linea(tmp, [t(-7, 34), t(0, 43), t(7, 34)], ORO0)                                # la cadenita
        punto(tmp, t(0, 43), ORO1)
        # la cartera con los botones
        linea(tmp, [t(-4, 52), t(-4, fin)], s)
        linea(tmp, [t(4, 52), t(4, fin)], s)
        for y in (60, 76, 92, 108, 124):
            x0, y0 = t(0, y)
            rect(tmp, (x0 - 1, y0), (x0, y0 + 1), lz)
            punto(tmp, (x0, y0 + 1), s)
            punto(tmp, (x0 - 1, y0 + 2), s)
            punto(tmp, (x0, y0 + 2), s)
        # el bolsillo del pecho
        linea(tmp, [t(18, 66), t(18, 80), t(24, 83), t(30, 80), t(30, 66)], s)
        linea(tmp, [t(18, 66), t(30, 66)], s)
    adentro(img, pliegues)
    img = contornear(img)
    cuello = capa()                # las dos solapas del cuello, abiertas
    for lado in (-1, 1):
        poli(cuello, t.pts([(8 * lado, 25), (14 * lado, 22), (22 * lado, 27), (20 * lado, 44), (4 * lado, 52),
                            (9 * lado, 36)]), b)
    borde(cuello, 1, 1, s, n=2)
    borde(cuello, -1, -1, lz, solo=b, n=1)
    img.alpha_composite(contornear(cuello))
    return img


def cuerpo_oco_madero(t):
    return apilar(cuerpo_base(t, "oco"), camisa(t, HOMBRO_O))


def gota_sudor(t):
    """Una gotita de sudor en la sien (capa de cabeza)."""
    img = capa()
    x, y = t(19, -9)
    agua, luz_, osc = h("#a8dcf0"), h("#ffffff"), h("#4f8fb8")
    for dx, dy in ((0, 0), (0, 1), (-1, 2), (0, 2), (1, 2), (-1, 3), (0, 3), (1, 3), (-1, 4), (0, 4), (1, 4), (0, 5)):
        punto(img, (x + dx, y + dy), agua)
    punto(img, (x - 1, y + 3), luz_)
    punto(img, (x + 1, y + 4), osc)
    punto(img, (x, y + 5), osc)
    return contornear(img, osc)


# =========================================================================================
# LA MESA
# =========================================================================================
CABEZA = (240, 74)
CAJA_MESA = (140, 0, 340, 210)
MIRA = {"plato": (0, 2, 2), "ventana": (-2, 0, 0), "mozo": (2, -1, 0), "vos": (0, 0, 0)}     # dx, dy, párpado
BOCAS = ["sonrisa", "risa", "timida", "aire", "habla", "mastica_1", "mastica_2"]
ROPA = {"vestido": "#e88aa8", "jean_camisa": "#f2efe6", "buzo": "#8a9fd6", "enterito": "#6fa88a", "pollera": "#c9785a"}
PELOS = ["suelto", "colita", "trenza", "rodete", "media_cola"]
DETALLES = ["aros", "collar", "vincha", "lentes"]
ABRIGOS = {"campera": "#5a74a8", "tapado": "#8a6a5a", "bufanda": "#d6a64a"}


def guardar(img, carpeta, nombre, caja):
    carpeta.mkdir(parents=True, exist_ok=True)
    img.crop(caja).save(carpeta / (nombre + ".png"))


def cabeza_entera(t, quien):
    c = contornear(cara(t, quien))
    if quien == "oco":
        c.alpha_composite(contornear(pelo_oco(t)))
    return c


def expresiones(t, quien):
    """Todas las capas de la cara, por nombre."""
    e = {}
    for nombre, (dx, dy, parp) in MIRA.items():
        e["ojos_" + nombre] = ojos(t, quien, dx, dy, parp)
    e["ojos_cerrados"] = ojos(t, quien, cerrados=True)
    e["ojos_sorpresa"] = ojos(t, quien, abiertos=True)
    e["cejas"] = cejas(t, quien)
    e["cejas_pregunta"] = cejas(t, quien, sube=3, pregunta=True)
    for b in BOCAS:
        e["boca_" + b] = boca(t, quien, b)
    e["rubor"] = rubor(t)
    return e


def mesa():
    t = T(*CABEZA)
    salida = {}
    # --- Oco, visto desde la silla de Rena
    salida["mesa_oco_cuerpo"] = cuerpo_oco(t)
    salida["mesa_oco_cuerpo_madero"] = cuerpo_oco_madero(t)       # Puerto Madero: camisa crema
    salida["mesa_oco_boca_trompita"] = boca(t, "oco", "trompita")
    salida["mesa_oco_gota"] = gota_sudor(t)
    salida["mesa_oco_cabeza"] = cabeza_entera(t, "oco")
    for k, v in expresiones(t, "oco").items():
        salida["mesa_oco_" + k] = v
    # --- Rena, vista desde la silla de Oco, con lo que eligió en el vestidor
    salida["mesa_rena_cuerpo"] = cuerpo_base(t, "rena")
    salida["mesa_rena_cabeza"] = cabeza_entera(t, "rena")
    for k, v in expresiones(t, "rena").items():
        salida["mesa_rena_" + k] = v
    for rid, col in ROPA.items():
        salida["mesa_rena_ropa_" + rid] = ropa_busto(t, rid, col)
    for pid in PELOS:
        a, f = pelo_rena(t, pid)
        salida["mesa_rena_pelo_%s_atras" % pid] = a
        salida["mesa_rena_pelo_%s_frente" % pid] = f
    for did in DETALLES:
        salida["mesa_rena_detalle_" + did] = detalle(t, did)[0]
    for aid, col in ABRIGOS.items():
        salida["mesa_rena_abrigo_" + aid] = abrigo_busto(t, aid, col)
    for nombre, img in salida.items():
        guardar(img, F_CENA, nombre, CAJA_MESA)
    return salida


def armar_oco(s, ojos_="vos", cejas_="cejas", boca_="sonrisa", con_rubor=False):
    return apilar(s["mesa_oco_cuerpo"], s["mesa_oco_cabeza"], s["mesa_oco_ojos_" + ojos_], s["mesa_oco_" + cejas_],
                  s["mesa_oco_boca_" + boca_], s["mesa_oco_rubor"] if con_rubor else None)


def armar_rena(s, ropa="vestido", pelo="suelto", det="nada", abrigo="nada", ojos_="vos", cejas_="cejas",
               boca_="sonrisa", con_rubor=False, pre="mesa_rena_"):
    g = lambda n: s.get(pre + n)       # noqa: E731
    cara_ = [g("ojos_" + ojos_), g(cejas_), g("boca_" + boca_), g("rubor") if con_rubor else None] if pre.startswith("mesa") else []
    return apilar(g("pelo_%s_atras" % pelo), g("cuerpo"), g("ropa_" + ropa), g("abrigo_" + abrigo),
                  g("detalle_collar") if det == "collar" else None, g("cabeza"), g("pelo_%s_frente" % pelo),
                  g("detalle_" + det) if det != "collar" else None, *cara_)


def preview_mesa(s):
    pared = Image.open(CENA / "mesa_pared.png").convert("RGBA")
    mantel = Image.open(CENA / "mesa_mesa.png").convert("RGBA")

    def escena(fig):
        e = capa(480, 270)
        e.alpha_composite(pared)
        if "mesa_mozo" in s:
            e.alpha_composite(s["mesa_mozo"].crop((0, 0, MOZO_W, MOZO_H)), (352, 78))
        e.alpha_composite(fig)
        e.alpha_composite(mantel.crop((0, 0, 480, 270 - 186)), (0, 186))
        return e.crop((100, 0, 420, 230))

    figs = [
        armar_oco(s), armar_oco(s, "plato"), armar_oco(s, "ventana", boca_="mastica_1"),
        armar_oco(s, "mozo", boca_="habla"), armar_oco(s, "vos", "cejas_pregunta", "aire"),
        armar_oco(s, "sorpresa", boca_="timida", con_rubor=True), armar_oco(s, "cerrados", boca_="risa"),
        armar_oco(s, "plato", boca_="mastica_2"),
        armar_rena(s), armar_rena(s, "jean_camisa", "colita", "aros", "campera", "plato"),
        armar_rena(s, "buzo", "trenza", "vincha", "nada", "ventana", boca_="mastica_1"),
        armar_rena(s, "enterito", "rodete", "collar", "nada", "mozo", boca_="habla"),
        armar_rena(s, "pollera", "media_cola", "lentes", "nada", "vos", "cejas_pregunta", "aire"),
        armar_rena(s, "vestido", "suelto", "collar", "tapado", "sorpresa", boca_="timida", con_rubor=True),
        armar_rena(s, "pollera", "suelto", "aros", "bufanda", "cerrados", boca_="risa"),
        armar_rena(s, "vestido", "trenza", "lentes", "campera", "plato", boca_="mastica_2"),
    ]
    hoja = Image.new("RGBA", (4 * 324 + 4, 4 * 234 + 4), h("#fff1c1"))
    for i, f in enumerate(figs):
        hoja.alpha_composite(escena(f), (4 + (i % 4) * 324, 4 + (i // 4) * 234))
    ampliar(hoja, 2).save(F_CENA / "preview_mesa_figuras.png")


# --- El mozo ---------------------------------------------------------------------------
MOZO_W, MOZO_H = 52, 124


def mozo_cuadro(paso):
    """De perfil, caminando hacia la derecha con la bandeja. Origen local: x=20 es `_mozo_x`,
    y=0 es la fila 78 del mundo (la cabeza queda centrada en y=92, como el círculo del script)."""
    img = capa(MOZO_W, MOZO_H)
    b = paso            # 0 o 1: el cuerpo baja 1 px
    x0 = 20
    # el cuerpo: camisa blanca, chaleco oscuro, delantal
    cuerpo = capa(MOZO_W, MOZO_H)
    poli(cuerpo, [(x0 - 9, 28 + b), (x0 + 5, 27 + b), (x0 + 10, 34 + b), (x0 + 11, 70), (x0 + 11, 123), (x0 - 11, 123),
                  (x0 - 12, 60), (x0 - 12, 36 + b)], NEGRO1)
    adentro(cuerpo, lambda tmp: (
        poli(tmp, [(x0 + 2, 27 + b), (x0 + 10, 34 + b), (x0 + 11, 62), (x0 + 5, 62)], CREMA2),      # la pechera
        rect(tmp, (x0 - 12, 74), (x0 + 11, 123), CREMA1),                                           # el delantal
        rect(tmp, (x0 - 12, 74), (x0 - 9, 123), CREMA0),
        rect(tmp, (x0 - 12, 72), (x0 + 11, 73), NEGRO0),
        linea(tmp, [(x0 + 4, 80), (x0 + 4, 123)], CREMA0),
        rect(tmp, (x0 - 12, 36 + b), (x0 - 10, 72), NEGRO0)))
    img.alpha_composite(contornear(cuerpo))
    # el moño bordó
    rect(img, (x0 + 5, 28 + b), (x0 + 8, 30 + b), h("#a8434a"))
    punto(img, (x0 + 6, 29 + b), h("#6e2a34"))
    # la cabeza de perfil
    cab = capa(MOZO_W, MOZO_H)
    elip(cab, (x0 + 1, 14 + b), 9, 10, PIEL1)
    rect(cab, (x0 - 2, 22 + b), (x0 + 4, 28 + b), PIEL1)       # cuello
    rect(cab, (x0 + 10, 14 + b), (x0 + 11, 16 + b), PIEL1)     # nariz
    borde(cab, 1, 1, PIEL2, n=2)
    cab = contornear(cab)
    pelo = capa(MOZO_W, MOZO_H)
    poli(pelo, [(x0 + 8, 6 + b), (x0 + 3, 3 + b), (x0 - 4, 4 + b), (x0 - 9, 9 + b), (x0 - 9, 18 + b), (x0 - 5, 20 + b),
                (x0 - 4, 12 + b), (x0 + 2, 9 + b), (x0 + 8, 9 + b)], NEGRO1)
    adentro(pelo, lambda tmp: (linea(tmp, [(x0 - 3, 6 + b), (x0 + 5, 5 + b)], NEGRO2),
                               linea(tmp, [(x0 - 7, 10 + b), (x0 - 7, 17 + b)], NEGRO0)))
    cab.alpha_composite(contornear(pelo))
    rect(cab, (x0 + 5, 13 + b), (x0 + 6, 15 + b), OSC)         # ojo
    rect(cab, (x0 + 4, 11 + b), (x0 + 7, 11 + b), NEGRO1)      # ceja
    rect(cab, (x0 + 6, 18 + b), (x0 + 10, 19 + b), NEGRO1)     # bigote
    punto(cab, (x0 + 11, 20 + b), NEGRO1)
    punto(cab, (x0 - 1, 15 + b), PIEL2)                        # oreja
    punto(cab, (x0 - 1, 16 + b), PIEL2)
    punto(cab, (x0 + 3, 17 + b), RUBOR)
    img.alpha_composite(cab)
    # el brazo que lleva la bandeja (manga blanca) y la bandeja con dos copas
    brazo = capa(MOZO_W, MOZO_H)
    poli(brazo, [(x0 - 4, 34 + b), (x0 + 3, 34 + b), (x0 + 6, 46 + b), (x0 + 18, 44 + b), (x0 + 18, 49 + b),
                 (x0 + 4, 53 + b), (x0 - 3, 50 + b)], CREMA2)
    borde(brazo, 1, 1, CREMA0, n=1)
    rect(brazo, (x0 + 19, 43 + b), (x0 + 22, 47 + b), PIEL1)
    img.alpha_composite(contornear(brazo))
    band = capa(MOZO_W, MOZO_H)
    y = 41 + b - paso * 0      # la bandeja acompaña el paso
    rect(band, (x0 + 9, y), (x0 + 30, y + 1), h("#d9cfe0"))
    rect(band, (x0 + 9, y + 1), (x0 + 30, y + 1), h("#a59ab0"))
    for cx_ in (x0 + 14, x0 + 24):
        rect(band, (cx_ - 2, y - 9), (cx_ + 2, y - 5), h("#f4f0fa"))
        rect(band, (cx_ - 2, y - 7), (cx_ + 2, y - 5), h("#b0545a"))
        rect(band, (cx_, y - 4), (cx_, y - 2), h("#f4f0fa"))
        rect(band, (cx_ - 1, y - 1), (cx_ + 1, y - 1), h("#f4f0fa"))
    img.alpha_composite(contornear(band))
    # el otro brazo, con el repasador
    rep = capa(MOZO_W, MOZO_H)
    rect(rep, (x0 - 13, 56 + 2 * paso), (x0 - 7, 76 + 2 * paso), CREMA2)
    rect(rep, (x0 - 13, 56 + 2 * paso), (x0 - 12, 76 + 2 * paso), CREMA0)
    return img


def mozo():
    hoja = capa(MOZO_W * 2, MOZO_H)
    for i in range(2):
        hoja.alpha_composite(mozo_cuadro(i), (i * MOZO_W, 0))
    F_CENA.mkdir(parents=True, exist_ok=True)
    hoja.save(F_CENA / "mesa_mozo.png")
    return hoja


# =========================================================================================
# EL VESTIDOR: Rena de cuerpo entero en el espejo, por capas
# =========================================================================================
CENTRO_ESPEJO = (136, 150)
CAJA_VEST = (76, 48, 196, 252)
K_VEST = 0.75
PISO_V = 247                     # donde apoyan los pies


def _piernas(img, x, y0, y1, medio, c, sombra):
    for lado in (-1, 1):
        a = x + lado * 3 if lado > 0 else x - 3 - medio
        rect(img, (a, y0), (a + medio, y1), c)
        rect(img, (a + medio - 1, y0), (a + medio, y1), sombra)


def _zapatos(img, x, tonos_, alto=4, ancho=13):
    s, b, lz = tonos_
    for lado in (-1, 1):
        a = x + 2 if lado > 0 else x - 2 - ancho
        rect(img, (a, PISO_V - alto), (a + ancho, PISO_V), b)
        rect(img, (a, PISO_V - 1), (a + ancho, PISO_V), s)
        rect(img, (a + 1, PISO_V - alto), (a + 4, PISO_V - alto), lz)


def vestidor():
    cx, cy = CENTRO_ESPEJO[0], CENTRO_ESPEJO[1] - 62
    t = T(cx, cy, K_VEST)
    s = {}
    # --- el cuerpo: piernas, busto, cabeza con la cara
    piernas = capa()
    _piernas(piernas, cx, 186, PISO_V - 3, 10, PIEL1, PIEL2)
    for lado in (-1, 1):
        a = cx + 2 if lado > 0 else cx - 15
        rect(piernas, (a, PISO_V - 3), (a + 13, PISO_V), PIEL1)
    rect(piernas, (cx - 15, 178), (cx + 15, 198), CREMA1)            # un shortcito crema
    rect(piernas, (cx - 1, 190), (cx + 1, 198), VACIO)
    cuerpo = apilar(contornear(piernas), cuerpo_base(t, "rena"), contornear(cara(t, "rena")))
    for lado in (-1, 1):                                             # la cara, chiquita
        ox, oy = t(10 * lado, 0)
        rect(cuerpo, (ox - 1, oy - 2), (ox + 1, oy + 1), OSC)
        punto(cuerpo, (ox - 1, oy - 2), BLANCO_OJO)
        rect(cuerpo, (ox - 2, oy - 3), (ox + 2, oy - 3), PEST)
        linea(cuerpo, [(ox - 3 * lado, oy - 7), (ox + 3 * lado, oy - 7)], CEJA_R)
    mx, my = t(0, 14)
    linea(cuerpo, [(mx - 4, my - 1), (mx - 2, my + 1), (mx + 2, my + 1), (mx + 4, my - 1)], LAB1)
    rect(cuerpo, (mx - 1, my + 2), (mx + 1, my + 2), LAB2)
    s["vestidor_cuerpo"] = cuerpo
    # --- la ropa
    blancas = (CREMA0, CREMA2, CREMA2)
    for rid, col in ROPA.items():
        so, b, lz = tonos(col)
        abajo = capa()
        if rid == "vestido":
            poli(abajo, [(cx - 19, 156), (cx + 19, 156), (cx + 33, 214), (cx - 33, 214)], b)
            borde(abajo, 1, 0, so, n=2)

            def flores(tmp):
                for i, (dx, dy) in enumerate([(-12, 164), (4, 168), (15, 176), (-20, 180), (-4, 184), (10, 192),
                                              (24, 196), (-26, 200), (-12, 202), (0, 206), (18, 208), (-18, 192)]):
                    x, y = cx + dx, dy
                    c = CREMA2 if i % 3 else ORO2
                    for p in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)):
                        punto(tmp, p, c)
                    punto(tmp, (x, y), ORO1 if i % 3 else h("#e05a7a"))
                for x in range(cx - 30, cx + 31, 8):
                    linea(tmp, [(x, 210), (x + 3, 213)], so)
            adentro(abajo, flores)
            _zapatos(abajo, cx, tonos("#c9785a"), alto=3)
        elif rid == "jean_camisa":
            poli(abajo, [(cx - 21, 180), (cx + 21, 180), (cx + 23, PISO_V - 4), (cx + 2, PISO_V - 4), (cx + 1, 200),
                         (cx - 1, 200), (cx - 2, PISO_V - 4), (cx - 23, PISO_V - 4)], JEAN1)
            borde(abajo, 1, 0, JEAN0, n=2)
            adentro(abajo, lambda tmp: (rect(tmp, (cx - 21, 180), (cx + 21, 181), JEAN0),
                                        linea(tmp, [(cx - 14, 190), (cx - 15, PISO_V - 6)], JEAN2),
                                        linea(tmp, [(cx + 8, 190), (cx + 9, PISO_V - 6)], JEAN2),
                                        linea(tmp, [(cx, 182), (cx, 200)], JEAN0)))
            _zapatos(abajo, cx, blancas)
        elif rid == "buzo":
            _piernas(abajo, cx, 190, PISO_V - 4, 10, NEGRO1, NEGRO0)
            _zapatos(abajo, cx, blancas)
        elif rid == "enterito":
            poli(abajo, [(cx - 21, 176), (cx + 21, 176), (cx + 24, PISO_V - 4), (cx + 2, PISO_V - 4), (cx + 1, 202),
                         (cx - 1, 202), (cx - 2, PISO_V - 4), (cx - 24, PISO_V - 4)], b)
            borde(abajo, 1, 0, so, n=2)
            adentro(abajo, lambda tmp: (linea(tmp, [(cx - 14, 190), (cx - 16, PISO_V - 6)], lz),
                                        rect(tmp, (cx - 24, PISO_V - 8), (cx + 24, PISO_V - 8), so),
                                        linea(tmp, [(cx, 180), (cx, 202)], so)))
            _zapatos(abajo, cx, blancas)
        else:                      # pollera oscura corta y borcegos
            poli(abajo, [(cx - 20, 176), (cx + 20, 176), (cx + 28, 212), (cx - 28, 212)], NEGRO1)
            borde(abajo, 1, 0, NEGRO0, n=2)
            adentro(abajo, lambda tmp: [linea(tmp, [(cx + d, 182), (cx + d * 1.3, 212)], NEGRO2) for d in (-12, 0, 12)])
            for lado in (-1, 1):
                a = cx + 2 if lado > 0 else cx - 14
                rect(abajo, (a, PISO_V - 16), (a + 12, PISO_V), NEGRO1)
                rect(abajo, (a + 10, PISO_V - 16), (a + 12, PISO_V), NEGRO0)
                rect(abajo, (a + 2, PISO_V - 13), (a + 6, PISO_V - 13), NEGRO2)
                rect(abajo, (a + 2, PISO_V - 9), (a + 6, PISO_V - 9), NEGRO2)
        arriba = ropa_busto(t, rid, col)
        if rid in ("vestido", "enterito"):
            if rid == "vestido":       # la pollera sigue al corpiño sin costura: se corta el busto en la cintura
                arriba.paste(VACIO, (0, 158, 480, 270))
            s["vestidor_ropa_" + rid] = apilar(arriba, contornear(abajo))
        else:
            s["vestidor_ropa_" + rid] = apilar(contornear(abajo), arriba)
    # --- pelo, detalles, abrigos
    for pid in PELOS:
        a, f = pelo_rena(t, pid)
        s["vestidor_pelo_%s_atras" % pid] = a
        s["vestidor_pelo_%s_frente" % pid] = f
    for did in DETALLES:
        s["vestidor_detalle_" + did] = detalle(t, did)[0]
    for aid, col in ABRIGOS.items():
        img = abrigo_busto(t, aid, col)
        if aid == "tapado":        # largo, hasta abajo de la rodilla
            so, b, lz = tonos(col)
            largo = capa()
            for lado in (-1, 1):
                a, c = (cx + 11, cx + 31) if lado > 0 else (cx - 31, cx - 11)
                rect(largo, (a, 186), (c, 222), b)
                rect(largo, (c - 1, 186), (c, 222), so)
            img = apilar(contornear(largo), img)
        s["vestidor_abrigo_" + aid] = img
    for nombre, img in s.items():
        guardar(img, F_CENA, nombre, CAJA_VEST)
    return s


def preview_vestidor(s):
    fondo = Image.open(CENA / "vestidor_fondo.png").convert("RGBA")
    combos = [("vestido", "suelto", "nada", "nada"), ("jean_camisa", "colita", "aros", "campera"),
              ("buzo", "trenza", "vincha", "nada"), ("enterito", "rodete", "collar", "nada"),
              ("pollera", "media_cola", "lentes", "nada"), ("vestido", "media_cola", "collar", "tapado"),
              ("pollera", "suelto", "aros", "bufanda"), ("jean_camisa", "rodete", "lentes", "tapado"),
              ("enterito", "trenza", "aros", "campera"), ("buzo", "colita", "nada", "bufanda")]
    hoja = Image.new("RGBA", (5 * 172 + 4, 2 * 254 + 4), h("#fff1c1"))
    for i, (r, p, d, a) in enumerate(combos):
        e = fondo.copy()
        e.alpha_composite(armar_rena(s, r, p, d, a, pre="vestidor_"))
        hoja.alpha_composite(e.crop((50, 10, 218, 260)), (4 + (i % 5) * 172, 4 + (i // 5) * 254))
    ampliar(hoja, 2).save(F_CENA / "preview_vestidor_figuras.png")


# =========================================================================================
# EL PARQUE: los dos sentados en el pasto, de perfil
# =========================================================================================
P_W, P_H, P_OX, P_OY = 80, 88, 44, 84        # el punto `p` del script cae en (44, 84) del PNG
P_ATRAS = 6                                  # la figura se dibuja 6 px más atrás que `p`: así no se pisan los pies


def _sentado(quien, baja):
    """De perfil mirando a la DERECHA (Oco se espeja al guardar). Origen: `p` del script."""
    def P(x, y):
        return (P_OX - P_ATRAS + x, P_OY + y)

    def PP(lista):
        return [P(x, y) for x, y in lista]
    rena = quien == "rena"
    img = capa(P_W, P_H)
    hy = -60 if rena else -64              # centro de la cabeza
    hx = 2
    inc = 1 if baja else 0                 # la cabeza baja 1 px y se adelanta
    # la pierna de atrás (más oscura)
    atras = capa(P_W, P_H)
    if rena:
        poli(atras, PP([(2, -12), (16, -30), (22, -28), (25, -4), (30, -2), (30, 1), (16, 1), (15, -14), (6, -4)]), BOTA0)
    else:
        poli(atras, PP([(-2, -12), (14, -8), (30, -8), (33, 1), (6, 1), (-6, -2)]), JEAN0)
        poli(atras, PP([(27, -9), (34, -10), (35, 1), (27, 1)]), CREMA0)
    img.alpha_composite(contornear(atras))
    # el pelo largo de Rena, por la espalda
    if rena:
        pelo_a = capa(P_W, P_H)
        poli(pelo_a, PP([(hx - 2, hy - 12), (hx - 9, hy - 9), (hx - 12, hy), (hx - 14, hy + 20), (hx - 15, hy + 40),
                         (hx - 10, hy + 43), (hx - 5, hy + 40), (hx - 4, hy + 16), (hx, hy + 6)]), RP2)
        borde(pelo_a, -1, 0, RP1, n=2)
        adentro(pelo_a, lambda tmp: (linea(tmp, [P(hx - 8, hy + 4), P(hx - 9, hy + 38)], RP3),
                                     linea(tmp, [P(hx - 6, hy + 10), P(hx - 7, hy + 40)], RP1)))
        img.alpha_composite(contornear(pelo_a))
    # el torso
    if rena:
        ts, tb, tl = MARR0, MARR1, MARR2
        torso = PP([(-9, -47), (3, -48), (8, -40), (7, -12), (-9, -9), (-11, -30)])
    else:
        ts, tb, tl = BZ1, BZ2, BZ3
        torso = PP([(-11, -50), (4, -51), (10, -42), (9, -10), (-10, -7), (-13, -30)])
    tor = capa(P_W, P_H)
    poli(tor, torso, tb)
    borde(tor, -1, 0, ts, n=2)             # la espalda queda a contraluz del otro
    borde(tor, 0, -1, tl, solo=tb, n=1)
    if not rena:                           # la capucha caída
        poli(tor, PP([(-13, -50), (-5, -53), (-2, -48), (-6, -42), (-14, -42)]), tb)
        adentro(tor, lambda tmp: (linea(tmp, [P(-13, -43), P(-6, -43)], ts), rect(tmp, P(4, -34), P(6, -31), ESTAMPA)))
    img.alpha_composite(contornear(tor))
    # la pollera con volados de Rena / la cadera del jean de Oco
    cad = capa(P_W, P_H)
    if rena:
        poli(cad, PP([(-11, -14), (8, -16), (12, -8), (10, 1), (-12, 1)]), CREMA2)
        adentro(cad, lambda tmp: (linea(tmp, [P(-11, -7), P(11, -8)], CREMA0), linea(tmp, [P(-12, -1), P(10, -1)], CREMA0),
                                  linea(tmp, [P(-4, -12), P(-4, -8)], CREMA0), linea(tmp, [P(3, -6), P(3, -2)], CREMA0)))
    else:
        poli(cad, PP([(-11, -12), (9, -13), (12, 1), (-12, 1)]), JEAN1)
        adentro(cad, lambda tmp: rect(tmp, P(-11, -12), P(-9, 1), JEAN0))
    img.alpha_composite(contornear(cad))
    # la pierna de adelante: rodilla arriba
    ade = capa(P_W, P_H)
    if rena:
        poli(ade, PP([(4, -13), (17, -33), (23, -31), (21, -24), (12, -4), (5, -5)]), PIEL1)      # el muslo
        adentro(ade, lambda tmp: linea(tmp, [P(6, -6), P(20, -25)], PIEL2))
        img.alpha_composite(contornear(ade))
        bota = capa(P_W, P_H)
        poli(bota, PP([(16, -29), (23, -31), (26, -6), (32, -4), (33, 1), (18, 1)]), BOTA1)
        adentro(bota, lambda tmp: (rect(tmp, P(18, -1), P(33, 1), BOTA0), linea(tmp, [P(18, -27), P(20, -4)], BOTA2),
                                   linea(tmp, [P(16, -28), P(23, -30)], BOTA2)))
        img.alpha_composite(contornear(bota))
    else:
        poli(ade, PP([(2, -13), (19, -35), (27, -33), (30, -6), (22, -5), (20, -20), (10, -3), (2, -3)]), JEAN1)
        adentro(ade, lambda tmp: (linea(tmp, [P(5, -5), P(21, -25)], JEAN0), linea(tmp, [P(22, -31), P(25, -8)], JEAN2),
                                  linea(tmp, [P(8, -16), P(18, -30)], JEAN2),
                                  poli(tmp, PP([(23, -24), (28, -24), (29, -14), (24, -14)]), JEAN2),      # bolsillo cargo
                                  linea(tmp, [P(23, -21), P(28, -21)], JEAN0)))
        img.alpha_composite(contornear(ade))
        zap = capa(P_W, P_H)
        poli(zap, PP([(21, -6), (30, -7), (35, -3), (36, 1), (21, 1)]), CREMA2)
        adentro(zap, lambda tmp: (rect(tmp, P(21, 0), P(36, 1), h("#d2b78f")), rect(tmp, P(24, -3), P(27, -3), h("#dcc7a0"))))
        img.alpha_composite(contornear(zap))
    # el brazo: abraza la rodilla
    br = capa(P_W, P_H)
    if rena:
        poli(br, PP([(-4, -45), (4, -45), (7, -36), (3, -33), (-3, -35)]), tb)                 # la manga
        poli(br, PP([(1, -35), (6, -36), (17, -30), (20, -31), (22, -27), (17, -25), (3, -30)]), PIEL1)
        adentro(br, lambda tmp: (linea(tmp, [P(3, -31), P(16, -26)], PIEL2), linea(tmp, [P(-3, -36), P(6, -36)], ts)))
    else:
        poli(br, PP([(-5, -47), (4, -47), (9, -38), (20, -33), (20, -27), (6, -29), (-3, -36)]), tb)
        adentro(br, lambda tmp: (linea(tmp, [P(-1, -34), P(19, -28)], ts), linea(tmp, [P(-3, -46), P(3, -46)], tl)))
        rect(br, P(21, -33), P(24, -28), PIEL1)
    img.alpha_composite(contornear(br))
    # la cabeza de perfil
    cab = capa(P_W, P_H)
    hx += inc
    hy += inc
    rect(cab, P(hx - 3, hy + 8), P(hx + 3, hy + 13), PIEL1)                                    # cuello
    elip(cab, P(hx, hy), 10 if rena else 11, 11, PIEL1)
    rect(cab, P(hx + 10, hy), P(hx + (11 if rena else 12), hy + 2), PIEL1)                      # nariz
    if not rena:
        elip(cab, P(hx + 1, hy + 4), 10, 8, PIEL1)                                             # cachete redondo
    adentro(cab, lambda tmp: rect(tmp, P(hx - 3, hy + 9), P(hx + 3, hy + 10), PIEL2))
    borde(cab, 0, 1, PIEL2, n=1)
    cab = contornear(cab)
    ey = hy - 1 + (1 if baja else 0)
    if baja:
        rect(cab, P(hx + 5, ey + 1), P(hx + 7, ey + 1), PEST)              # mirada baja: párpado
    else:
        rect(cab, P(hx + 6, ey - 1), P(hx + 7, ey + 1), OSC)
        punto(cab, P(hx + 6, ey - 1), PEST)
    rect(cab, P(hx + 5, ey - 4), P(hx + 8, ey - 4), CEJA_R if rena else CEJA_O)
    rect(cab, P(hx + 3, hy + 4), P(hx + 5, hy + 5), RUBOR)
    if baja:
        rect(cab, P(hx + 7, hy + 6), P(hx + 9, hy + 6), LAB1)
    else:
        rect(cab, P(hx + 7, hy + 6), P(hx + 9, hy + 6), LAB1)
        punto(cab, P(hx + 6, hy + 5), LAB1)                                # media sonrisa
    if rena:
        for dx, dy in ((2, 3), (5, 2), (7, 3), (4, 6)):
            punto(cab, P(hx + dx, hy + dy), PECA)
    punto(cab, P(hx - 1, hy + 1), PIEL2) if not rena else None             # oreja
    img.alpha_composite(cab)
    pelo = capa(P_W, P_H)
    if rena:       # casco y el mechón de adelante, que cae por delante del hombro
        poli(pelo, PP([(hx + 7, hy - 9), (hx + 1, hy - 13), (hx - 7, hy - 12), (hx - 12, hy - 5), (hx - 13, hy + 8),
                       (hx - 6, hy + 14), (hx - 2, hy + 30), (hx + 2, hy + 31), (hx + 3, hy + 14), (hx + 2, hy + 2),
                       (hx + 3, hy - 4), (hx + 8, hy - 6)]), RP2)
        borde(pelo, 1, 0, RP1, n=1)
        adentro(pelo, lambda tmp: (linea(tmp, [P(hx - 1, hy - 11), P(hx - 9, hy - 2)], RP3),
                                   linea(tmp, [P(hx - 5, hy - 10), P(hx - 10, hy + 6)], RP1),
                                   linea(tmp, [P(hx, hy - 4), P(hx - 1, hy + 28)], RP1),
                                   linea(tmp, [P(hx - 3, hy + 2), P(hx - 3, hy + 14)], RP3)))
        pelo = contornear(pelo)
        rect(pelo, P(hx - 2, hy - 15), P(hx + 1, hy - 14), ORO1)           # los anteojos de sol en la cabeza
        rect(pelo, P(hx + 2, hy - 14), P(hx + 5, hy - 12), LENTE0)
        rect(pelo, P(hx - 6, hy - 15), P(hx - 3, hy - 13), LENTE0)
        punto(pelo, P(hx + 2, hy - 14), LENTE1)
    else:          # corto, con el jopo hacia adelante
        poli(pelo, PP([(hx + 11, hy - 8), (hx + 9, hy - 13), (hx + 2, hy - 15), (hx - 6, hy - 13), (hx - 12, hy - 6),
                       (hx - 12, hy + 4), (hx - 8, hy + 8), (hx - 5, hy + 3), (hx - 4, hy - 3), (hx + 3, hy - 5),
                       (hx + 9, hy - 5)]), OP2)
        borde(pelo, 1, 1, OP1, n=1)
        adentro(pelo, lambda tmp: (linea(tmp, [P(hx - 6, hy - 10), P(hx + 6, hy - 9)], OP3),
                                   linea(tmp, [P(hx - 9, hy - 5), P(hx - 9, hy + 4)], OP1),
                                   linea(tmp, [P(hx - 2, hy - 12), P(hx + 8, hy - 11)], OP3)))
        pelo = contornear(pelo)
    img.alpha_composite(pelo)
    return img


def parque():
    s = {}
    for quien in ("rena", "oco"):
        for var in ("mira", "baja"):
            img = _sentado(quien, var == "baja")
            if quien == "oco":
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            s["parque_%s_%s" % (quien, var)] = img
            F_SUENO.mkdir(parents=True, exist_ok=True)
            img.save(F_SUENO / ("parque_%s_%s.png" % (quien, var)))
    fondo = Image.open(SUENO / "parque_fondo.png").convert("RGBA")
    frente = Image.open(SUENO / "parque_frente.png").convert("RGBA")
    hoja = Image.new("RGBA", (2 * 244 + 4, 164), h("#fff1c1"))
    for i, (a, b) in enumerate([("mira", "mira"), ("baja", "baja")]):
        e = fondo.copy()
        e.alpha_composite(s["parque_rena_" + a], (206 - P_OX, 214 - P_OY))
        e.alpha_composite(s["parque_oco_" + b], (270 - (P_W - 1 - P_OX), 214 - P_OY))
        e.alpha_composite(frente, (0, 270 - frente.height))
        hoja.alpha_composite(e.crop((120, 110, 360, 270)), (4 + i * 244, 2))
    ampliar(hoja, 3).save(F_SUENO / "preview_parque_figuras.png")
    return s


def main():
    anclas = {}
    s = mesa()
    s["mesa_mozo"] = mozo()
    preview_mesa(s)
    for n in s:
        if n == "mesa_mozo":
            anclas[n] = {"esquina": "(_mozo_x - 20, 78)", "cuadros": 2, "tam_cuadro": [MOZO_W, MOZO_H], "capa": "entre la pared y el de enfrente"}
            continue
        anclas[n] = {"esquina": [140, 0], "tam": [200, 210],
                     "sigue": "cabeza (sumar giro en x)" if any(p in n for p in (
                         "cabeza", "pelo", "ojos", "cejas", "boca", "rubor", "aros", "vincha", "lentes", "gota")) else "cuerpo (fijo)"}
    v = vestidor()
    preview_vestidor(v)
    for n in v:
        anclas[n] = {"esquina": [CAJA_VEST[0], CAJA_VEST[1]], "tam": [120, 204], "respecto_de": "CENTRO_ESPEJO + (-60, -102)"}
    (F_CENA / "anclas.json").write_text(json.dumps(anclas, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    p = parque()
    ap = {n: {"esquina": "p + (%d, %d)" % (-(P_OX if "rena" in n else P_W - 1 - P_OX), -P_OY), "tam": [P_W, P_H],
              "p": [206, 214] if "rena" in n else [270, 214]} for n in p}
    (F_SUENO / "anclas.json").write_text(json.dumps(ap, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
