#!/usr/bin/env python3
"""Personajes del nivel de San Antonio de Areco (el taller del pintor).

Regenera todo con:  python3 arte/fuentes/areco_personajes.py

Qué escribe (fondo transparente, contorno de 1 px, pies en la fila 47):

  personajes/pintor/pintor_{camina_derecha,camina_abajo}.png   4 cuadros de 24x48
  personajes/pintor/pintor_{quieto_derecha,quieto_abajo}.png   2 cuadros (parpadeo)
  personajes/pintor/pintor_pinta_derecha.png     2 cuadros: el brazo con el pincel va y
                                                 viene (el atril NO está pintado: va
                                                 pegado a su derecha, ver PUNTA_PINCEL)
  personajes/pintor/pintor_muestra_derecha.png   2 cuadros: el brazo extendido señalando
                                                 a su derecha (ver PUNTA_MANO)
  personajes/rena_areco/, personajes/oco_areco/  el set completo con la ropa "areco"
                                                 (lo mismo que rena.py areco / oco.py areco)
  personajes/preview_areco.png                   todo x4 sobre ladrillo (no es del juego)

Cómo está hecho:
  * El pintor es una `Persona` de gente.py (mismo cuerpo generado, misma
    caminata), igual que el señor del rosario, con sus agregados: boina negra,
    pelo y barba candado blancos, bufanda color camello con flecos, campera
    de cuero abierta sobre un suéter marrón. Referencia: la foto
    referencias/areco/taller_pintor.jpg (de ahí salen la boina, la barba, la
    bufanda y la campera; el pantalón oscuro y los zapatos son inventados).
  * Las dos poses nuevas son el mismo perfil quieto con otro brazo.
"""
import sys
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import gente  # noqa: E402
from gente import Persona, grilla, superponer, CARA_F, CARA_P  # noqa: E402
from duna import cambiar, hoja, ampliar  # noqa: E402

RAIZ = AQUI.parent
PERS = RAIZ / "personajes"


def rgba(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


# ======================================================================
#  EL PINTOR
# ======================================================================
# Telas propias (se agregan al kit de gente.py sólo en memoria: gente.py no cambia).
gente.TELAS["cuero"] = ("#cf7e44", "#a8582c", "#733a20")          # campera de cuero, marrón rojizo
gente.TELAS["sueter_marron"] = ("#8a5a30", "#6e4326", "#4e2e1c")  # el suéter de abajo
gente.TELAS["pantalon_oscuro"] = ("#5e5266", "#453c4c", "#2f2a38")

# Letras nuevas de la paleta del pintor:
#   G K k   boina: base, sombra, luz
#   f F q   bufanda: base, luz, sombra
#   b P     pincel: mango de madera y la punta cargada de pintura
PALETA_PINTOR = {"G": "#4d3b40", "K": "#33262a", "k": "#6f5c66",
                 "f": "#e6c486", "F": "#f7e3b4", "q": "#bd9452",
                 "b": "#c98552", "P": "#6a82b4"}

# La boina: chata y más ancha que la cabeza (sobresale 1 px a cada lado), con
# su sombra sobre la frente. Abajo, el pelo blanco corto en las sienes.
BOINA_F = grilla("""
.kGGGGGGGGK.
kkGGGGGGGGGK
kGGGGGGGGGKK
.hKKKKKKKKD.
.H........D.
.H........D.
............
............
............
............
""")
BOINA_TOPE = ["...kkGGGG..."]           # una fila más arriba de la cabeza: la boina abulta
BOINA_RABITO = ["G"]                    # el rabito del medio
# de perfil cae un poco hacia adelante; atrás, el pelo blanco y la patilla
BOINA_P = grilla("""
.kkGGGGGGK..
kGGGGGGGGGK.
KGGGGGGGGGGK
.HKKKKKKKK..
.HHh........
.DHH........
.DHh........
..D.........
............
............
""")
# Barba candado: bigote que baja por los costados de la boca hasta la pera.
# Las mejillas quedan limpias y la boca (la sonrisa) a la vista.
CANDADO_F = grilla("""
............
............
............
............
............
............
............
....hhhh....
....h..H....
....hHHD....
""")
CANDADO_P = grilla("""
............
............
............
............
............
............
............
.........hh.
........hH..
.......hHH..
""")

# Cuello + campera abierta, de frente (14 de ancho, va en hx=5). De afuera
# hacia adentro: cuero (u t / t T) y la bufanda (F f q) que da una vuelta al
# cuello y cuelga por el medio hasta la cintura; abajo, los flecos (hebras
# sueltas) sobre el suéter (c), que asoma hasta el borde de la campera.
TORSO_F = grilla("""
....qFfffq....
.uttFFfffqttT.
uuttqfFffqttTT
...utFffqtT...
...utFffqtT...
...utFffqtT...
...utFffqtT...
...utFffqtT...
...utFffqtT...
...utFffqtT...
...utqqqqtT...
...utFcfctT...
...utFcfctT...
...utcccctT...
...TTccccTT...
""")
# de perfil (7 de ancho, va en x=10): la vuelta de la bufanda en el cuello y
# la punta colgando por delante
TORSO_P = grilla("""
..qfffF
.tqffFF
tttttfF
tttttfF
tttttfF
tttttfF
tttttfF
tttttfF
tttttfF
tttttqq
tttttcF
tttttcF
tttttTc
ttttTTc
TTTTTTT
""")

# ---- brazos de las dos poses nuevas (12 de ancho; se pegan en x=11, y=yn:
#      el hombro queda en las columnas 1..3, igual que en el perfil quieto) ----
# pintando, pincelada arriba: el antebrazo sube y el pincel apunta al atril
BRAZO_PINTA_ARRIBA = grilla("""
...........P
..........b.
.uuu...ssb..
.uutuuTss...
..TtttT.....
...TTT......
............
""")
# pincelada abajo: el brazo baja y el pincel apunta un poco hacia abajo
BRAZO_PINTA_ABAJO = grilla("""
............
............
.uuu........
.uutuu......
..Ttttuss...
...TTtTssb..
.....TT...bP
""")
# mostrando: el brazo extendido y la mano abierta hacia la derecha
BRAZO_MUESTRA = grilla("""
............
............
.uuu........
.uutuuuuTss.
..TtttttTsss
...TTTTT....
............
""")
# el mismo gesto un poco más arriba (acompaña lo que dice)
BRAZO_MUESTRA_ALTO = grilla("""
............
.........ss.
.uuu..uuTsss
.uutuutT....
..TtttT.....
...TTT......
............
""")
X_BRAZO_POSE = 11


class Pintor(Persona):
    def _paleta(self):
        super()._paleta()
        self.rgba.update({k: rgba(v) for k, v in PALETA_PINTOR.items()})

    def _cabezas(self):
        f = superponer(superponer(CARA_F, BOINA_F), CANDADO_F)
        p = superponer(superponer(CARA_P, BOINA_P), CANDADO_P)
        self.cab_f, self.cab_p = f, p
        self.cab_f_parp = cambiar(f, {(4, 5): "s", (7, 5): "s"})
        self.cab_p_parp = cambiar(p, {(9, 5): "s"})

    def _imagen(self, capas):
        cabezas = (self.cab_f, self.cab_f_parp, self.cab_p, self.cab_p_parp)
        extra = []
        for g, x, y in capas:
            if any(g is c for c in cabezas):
                extra += [(BOINA_TOPE, x, y - 1), (BOINA_RABITO, x + 6, y - 2)]
        return super()._imagen(capas + extra)

    def _torso_f(self):
        assert len(super()._torso_f()) == len(TORSO_F), "cambió la estatura: rehacer TORSO_F"
        return TORSO_F

    def _torso_p(self):
        g, x = super()._torso_p()
        assert len(g) == len(TORSO_P), "cambió la estatura: rehacer TORSO_P"
        return TORSO_P, x

    def pose(self, brazo, dy=0, parpadeo=False):
        """El perfil quieto con otro brazo (las piernas y la cadera no se mueven)."""
        yn, yl = self.yn + dy, self.yl
        g_cad, x_cad = self._cadera_p()
        g_tor, x_tor = self._torso_p()
        return self._imagen([
            (self._pierna_p("recta", True), 5, yl), (self._pierna_p("recta"), 6, yl),
            (g_cad, x_cad, yl + dy), (g_tor, x_tor, yn),
            (brazo, X_BRAZO_POSE, yn),
            (self.cab_p_parp if parpadeo else self.cab_p, 6, self.yc + dy)])


PINTOR = Pintor("pintor",
                "el pintor de Areco: boina negra, pelo y barba candado blancos, bufanda camello "
                "con flecos, campera de cuero marrón sobre suéter marrón, pantalón oscuro",
                alt=43, piel="triguena", pelo=("pelado", "blanco"),
                arriba=("buzo", "cuero", "sueter_marron"), mangas="largas",
                abajo=("pantalon", "pantalon_oscuro"), calzado="marron")

# Para quien programa: el píxel de la punta del pincel en cada cuadro de
# pintor_pinta_derecha.png, y el de la punta de la mano en
# pintor_muestra_derecha.png (x, y dentro del cuadro de 24x48). El atril o el
# cuadro que muestra van pegados al borde derecho del sprite.
PUNTA_PINCEL = [(X_BRAZO_POSE + 11, PINTOR.yn), (X_BRAZO_POSE + 11, PINTOR.yn + 6)]
PUNTA_MANO = [(X_BRAZO_POSE + 11, PINTOR.yn + 4), (X_BRAZO_POSE + 11, PINTOR.yn + 2)]


def hojas_pintor():
    h = PINTOR.hojas()
    return {
        "pintor_quieto_abajo": h["quieta_abajo"],
        "pintor_quieto_derecha": h["quieta_derecha"],
        "pintor_camina_abajo": h["camina_abajo"],
        "pintor_camina_derecha": h["camina_derecha"],
        "pintor_pinta_derecha": [PINTOR.pose(BRAZO_PINTA_ARRIBA), PINTOR.pose(BRAZO_PINTA_ABAJO)],
        "pintor_muestra_derecha": [PINTOR.pose(BRAZO_MUESTRA), PINTOR.pose(BRAZO_MUESTRA_ALTO)],
    }


# ======================================================================
#  PREVIEW (todo x4 sobre una pared de ladrillo, como la del taller)
# ======================================================================
LADRILLOS = [rgba(c) for c in ("#a85a44", "#b0644a", "#9c5040", "#b86e52")]
JUNTA = rgba("#c9a58c")
PISO = rgba("#6b3e2e")


def pared(w, h):
    img = Image.new("RGBA", (w, h), JUNTA)
    for fila, y in enumerate(range(0, h, 5)):
        corr = 0 if fila % 2 == 0 else -6
        for k, x in enumerate(range(corr, w, 12)):
            col = LADRILLOS[(k * 7 + fila * 3 + (k * fila) % 5) % len(LADRILLOS)]
            for yy in range(y, min(y + 4, h)):
                for xx in range(max(x, 0), min(x + 11, w)):
                    img.putpixel((xx, yy), col)
    return img


def preview(rena, oco, pintor, e=4):
    """Una fila por personaje (todas sus hojas) y al final los tres juntos."""
    orden = ("quiet", "camina_abajo", "camina_derecha", "camina_arriba", "corre", "sentad",
             "pinta", "muestra")

    def clave(n):
        return next((i for i, o in enumerate(orden) if o in n), len(orden)), n

    filas = [[hoja(h[n]) for n in sorted(h, key=clave)] for h in (rena, oco, pintor)]
    juntos = Image.new("RGBA", (24 * 3 + 6, 48), (0, 0, 0, 0))
    juntos.alpha_composite(oco["oco_areco_quieto_abajo"][0], (0, 0))
    juntos.alpha_composite(pintor["pintor_quieto_abajo"][0], (27, 0))
    juntos.alpha_composite(rena["rena_areco_quieta_abajo"][0], (54, 0))
    filas[2].append(juntos)
    m = 6
    W = max(sum(p.width + m for p in f) for f in filas) + m
    # si una fila queda demasiado larga se parte en dos
    renglones = []
    for f in filas:
        if sum(p.width + m for p in f) > 700:
            renglones += [f[:len(f) // 2], f[len(f) // 2:]]
        else:
            renglones.append(f)
    W = max(sum(p.width + m for p in f) for f in renglones) + m
    H = len(renglones) * (48 + m + 2) + m
    img = pared(W, H)
    for k, f in enumerate(renglones):
        y0 = m + k * (48 + m + 2)
        for x in range(W):
            for y in range(y0 + 47, y0 + 50):
                img.putpixel((x, y), PISO)
        x = m
        for p in f:
            img.alpha_composite(p, (x, y0))
            x += p.width + m
    return ampliar(img, e)


def main():
    import rena
    import oco
    (PERS / "pintor").mkdir(parents=True, exist_ok=True)
    pintor = hojas_pintor()
    for n, cuadros in pintor.items():
        hoja(cuadros).save(PERS / "pintor" / f"{n}.png")
    r, o = rena.guardar_ropa("areco"), oco.guardar_ropa("areco")
    preview(r, o, pintor).save(PERS / "preview_areco.png")
    print("pintor:", ", ".join(f"{n} {hoja(c).size}" for n, c in pintor.items()))
    print("punta del pincel", PUNTA_PINCEL, "· punta de la mano", PUNTA_MANO)


if __name__ == "__main__":
    main()
