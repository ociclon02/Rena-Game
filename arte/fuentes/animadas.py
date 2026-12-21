#!/usr/bin/env python3
"""Las tiras "animadas" de los fondos: banderines que se mecen, globos, cortinas, lucecitas, la cola del
caballo, ropa al viento, copas de árboles ("que el mundo se mueva", Oco, 21/12).

Cómo funciona (y por qué no hay agujeros): NO se recorta ni se deforma el PNG del fondo. Cada cuadro
se saca VOLVIENDO A DIBUJAR la sala entera con su propio script (escenario_*.py), pero con la cosa
que se mueve corrida un poquito: los banderines torcidos, la cortina más ancha, la cola del caballo
más afuera. Después se compara con el fondo quieto y la tira se queda sólo con los píxeles que
cambian en algún cuadro (lo demás, transparente). Así:

  - el cuadro 0 es, píxel por píxel, el pedazo del fondo;
  - lo que queda al descubierto al moverse algo (la pared atrás del banderín) lo pinta el mismo
    script de la sala, con su textura y su luz;
  - lo que está dibujado ADELANTE (una planta, el perchero) sigue adelante.

Los scripts de las salas no se tocan ni se pisan sus PNG: se corren con SALIDA en una carpeta
temporal. Si el fondo del disco no coincide con lo que dibuja su script, este script avisa y corta.

Salida:
  arte/escenarios/<zona>/animadas/<nombre>.png   tira horizontal: N cuadros iguales lado a lado
  arte/escenarios/animadas.json                  {"zona/fondo": [{"img", "esquina", "cuadros", "fps", "adelante"}]}
  arte/escenarios/animadas_preview_<zona>.png    cada cuadro pegado sobre el fondo, x2, para revisar

El juego (scripts/comun/ambiente.gd, tipo "animada") las pasa ida y vuelta: 0 1 2 … 2 1 0. Por eso
algunas tiras repiten el cuadro quieto al principio: es la pausa entre un coletazo y el otro.

Uso:  python3 arte/fuentes/animadas.py
"""
import contextlib
import importlib
import inspect
import io
import json
import math
import multiprocessing
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

FUENTES = Path(__file__).resolve().parent
ESCENARIOS = FUENTES.parent / "escenarios"
W, H = 480, 270

# Qué script dibuja qué fondos (rutas dentro de arte/escenarios/<zona>/).
MODULOS = {
    "escenario_facu": ("facu", ["living_fondo.png"]),
    "escenario_rifas": ("rifas", ["patio_fondo.png", "buffet_fondo.png"]),
    "escenario_cocina": ("chaco", ["cocina.png"]),
    "escenario_cuarto": ("cuarto", ["cuarto_fondo.png", "capas/cuarto_base.png"]),
    "escenario_areco": ("areco", ["calle.png"]),
    "escenario_chaco": ("chaco", ["calle_1.png", "calle_2.png"]),
    "escenario_retiro": ("retiro", ["arboleda_fondo.png", "parque_fondo.png"]),
}


# =====================================================================================================
# Herramientas para meterse en el dibujo de una sala
# =====================================================================================================
def sin_huecos(mascara):
    """La máscara con sus huecos de adentro tapados (lo que no se alcanza desde el borde)."""
    alto, ancho = mascara.shape
    lienzo = Image.new("L", (ancho + 2, alto + 2), 0)
    lienzo.paste(Image.fromarray((mascara * 255).astype(np.uint8), "L"), (1, 1))
    ImageDraw.floodfill(lienzo, (0, 0), 128)
    return np.array(lienzo)[1:-1, 1:-1] != 128


def envolver(m, nombre, deformar, cuando=None, macizo=False):
    """Reemplaza m.<nombre>(img, …): la deja dibujar, separa lo que dibujó (la "capa": los píxeles que
    cambiaron), lo deforma con `deformar(capa, args, kw)` y lo vuelve a pegar sobre lo que había
    antes. Todo lo que la sala dibuje después cae encima, como siempre.
    macizo: la cosa es una forma cerrada (un globo); si algún píxel suyo cayó sobre otro del mismo
    color, igual es suyo (si no, al moverla se le vería un agujerito)."""
    orig = getattr(m, nombre)

    def envuelta(img, *a, **kw):
        if cuando is not None and not cuando(a, kw):
            return orig(img, *a, **kw)
        antes = img.copy()
        r = orig(img, *a, **kw)
        A, D = np.array(antes), np.array(img)
        cambio = (A != D).any(2)
        if cambio.any():
            if macizo:
                cambio = sin_huecos(cambio)
            capa = np.zeros_like(D)
            capa[cambio] = D[cambio]
            nueva = deformar(capa, a, kw)
            if nueva is not None:
                img.paste(antes)
                img.alpha_composite(Image.fromarray(nueva, "RGBA"))
        return r

    setattr(m, nombre, envuelta)
    return orig


def parchear(m, nombre, cambios):
    """Vuelve a definir m.<nombre> con unos renglones cambiados (cada `viejo` tiene que estar una
    sola vez: si el script de la sala cambió, que se note acá y no en un dibujo roto)."""
    src = inspect.getsource(getattr(m, nombre))
    for viejo, nuevo in cambios:
        assert src.count(viejo) == 1, f"{m.__name__}.{nombre}: no encuentro (una sola vez) {viejo!r}"
        src = src.replace(viejo, nuevo)
    exec(compile(src, f"<{m.__name__}.{nombre} animada>", "exec"), m.__dict__)


def mover(capa, dx, dy=None):
    """Corre cada píxel de la capa (dx, dy) píxeles; dx y dy son matrices del tamaño de la capa."""
    out = np.zeros_like(capa)
    ys, xs = np.nonzero(capa[:, :, 3])
    nx = xs + dx[ys, xs]
    ny = ys + (dy[ys, xs] if dy is not None else 0)
    ok = (nx >= 0) & (nx < capa.shape[1]) & (ny >= 0) & (ny < capa.shape[0])
    out[ny[ok], nx[ok]] = capa[ys[ok], xs[ok]]
    return out


def redondear(v):
    return np.floor(np.asarray(v) + 0.5).astype(int)


def vaiven(capa, f, signo=1, ancla="abajo", tope=1, fuerza=1.6, y0=None, y1=None):
    """Mece la capa por renglones enteros (así no se abre ningún agujero adentro): lo que está lejos del
    ancla se corre hasta `tope` px, lo que está pegado al ancla no se mueve. f: 0 quieto … 1 a fondo."""
    ys = np.nonzero(capa[:, :, 3].any(1))[0]
    if f <= 0 or len(ys) == 0:
        return capa
    y0 = ys.min() if y0 is None else y0
    y1 = ys.max() if y1 is None else y1
    y = np.arange(capa.shape[0])
    g = (y1 - y) / max(1, y1 - y0) if ancla == "abajo" else (y - y0) / max(1, y1 - y0)
    d = np.clip(redondear(fuerza * f * np.clip(g, 0, 1)), 0, tope) * signo
    return mover(capa, np.repeat(d[:, None], capa.shape[1], 1))


# =====================================================================================================
# Los parches: cada uno prepara el script de una sala para dibujar el estado `e` (1, 2, 3…) de una tira
# =====================================================================================================
def _banderines(capa, centros, ganchos, f, sem=0.0, alto=8):
    """Guirnalda: cada banderín se tuerce desde el hilo (la punta, hasta 2 px; cada uno a su manera) y
    el hilo sube o baja 1 px en la panza de cada tramo, un tramo para arriba y el otro para abajo."""
    centros = np.array(sorted(centros))
    ganchos = np.array(sorted(ganchos))
    ys, xs = np.nonzero(capa[:, :, 3])
    ci = np.abs(xs[:, None] - centros[None, :]).argmin(1)
    cx = centros[ci]
    en = np.abs(xs - cx) <= 4                                  # píxeles del banderín (y su pedacito de hilo)
    tope = np.full(len(centros), 10 ** 6)
    np.minimum.at(tope, ci[en], ys[en])
    g = np.clip((ys - tope[ci]) / alto, 0, 1)
    amp = 2.2 * np.sin(1.3 * np.arange(len(centros)) + sem)
    amp[(centros < 6) | (centros > W - 7)] = 0                 # los cortados por el borde, quietos
    dxp = np.where(en, redondear(amp[ci] * f * g), 0)
    xr = np.where(en, cx, xs)                                  # el banderín sube y baja entero, con su centro
    tramo = np.clip(np.searchsorted(ganchos, xr, side="right") - 1, 0, len(ganchos) - 2)
    t = (xr - ganchos[tramo]) / (ganchos[tramo + 1] - ganchos[tramo])
    dyp = redondear(np.where(tramo % 2 == 0, 1, -1) * f * np.sin(np.pi * np.clip(t, 0, 1)))
    dx = np.zeros(capa.shape[:2], int)
    dy = np.zeros(capa.shape[:2], int)
    dx[ys, xs], dy[ys, xs] = dxp, dyp
    return mover(capa, dx, dy)


def p_facu_banderines(m, e, n):
    f = e / (n - 1)
    ganchos = list(range(-8, W + 96, 96))
    centros = [x for x in range(-8, W + 96) if (x + 8) % 12 == 6]
    envolver(m, "dibujar_banderines", lambda capa, a, kw: _banderines(capa, centros, ganchos, f, 0.4))


def grupo_globo(cx, cy):
    return "piso" if cy > 200 else "izq" if cx <= 306 else "der" if cx >= 422 else "arco"


def p_facu_globos(m, e, n, grupo):
    """Cada globo sube 1 px; la mitad del grupo sube un cuadro antes que la otra. Los del piso no
    flotan: se bambolean (la mitad de arriba, 1 px al costado)."""
    def deformar(capa, a, kw):
        cx, cy = a[0], a[1]
        if grupo_globo(cx, cy) != grupo:
            return None
        if e < 1 + (cx * 7 + cy * 3) % 2:                      # los "tardíos" esperan al segundo cuadro
            return None
        dx = np.zeros(capa.shape[:2], int)
        dy = np.zeros(capa.shape[:2], int)
        if grupo == "piso":
            dx[:cy, :] = 1 if cx % 2 else -1
        else:
            dy[:] = -1
        return mover(capa, dx, dy)
    envolver(m, "globito", deformar, macizo=True)


def p_rifas_banderines(m, e, n):
    f = e / (n - 1)
    ganchos = list(range(0, W + 97, 96))
    centros = list(range(0, W, 10))
    envolver(m, "banderines", lambda capa, a, kw: _banderines(capa, centros, ganchos, f, 1.1, alto=7))


def p_cocina_banderines(m, e, n):
    f = e / (n - 1)
    clavos = [-4, 135, 270, 405, 484]
    centros = []
    for xa, xb in zip(clavos, clavos[1:]):
        centros += [xa + i for i in range(5, (xb - xa + 1) - 6, 9)]
    envolver(m, "guirnalda", lambda capa, a, kw: _banderines(capa, centros, clavos, f, 2.0))


def p_cuarto_cortinas(m, e, n):
    """La gasa se infla apenas: se ensancha hasta 2 px en el ruedo (debajo de la cinta) y 1 px en la
    panza de arriba. La de la derecha va un cuadro atrasada. Los pliegues quedan en su lugar."""
    def extra(y, tope, ata, ruedo, lado):
        f = e / (n - 1) if lado < 0 else max(0, e - 1) / (n - 2)
        if y < ata:
            return int(math.floor(1.2 * f * math.sin(math.pi * (y - tope) / (ata - tope)) + 0.5))
        return int(math.floor(2.0 * f * (y - ata) / (ruedo - ata) + 0.5))
    m._anim_cortina = extra
    parchear(m, "dibujar_ventana", [(
        "                xa, xb = (borde, borde + ancho) if lado < 0 else (borde - ancho, borde)\n",
        "                _e = _anim_cortina(y, y0 - 5, ata, y1 + 13, lado)\n"
        "                xa, xb = (borde, borde + ancho + _e) if lado < 0 else (borde - ancho - _e, borde)\n")])


def p_cuarto_lucecitas(m, e, n):
    """Titilan: en cada cuadro, una de cada tres lucecitas se apaga un poco y otra se enciende con un
    halo. (Sólo cambia el color: el cable y los foquitos no se mueven.)"""
    cable = [tuple(m.MAD[0]), tuple(m.MAD[1])]
    blanco = np.array([255, 250, 228])
    apagado = np.array(m.MAD[2][:3])

    def deformar(capa, a, kw):
        out = capa.copy()
        halo = np.zeros_like(capa)
        ys, xs = np.nonzero(capa[:, :, 3])
        for y, x in zip(ys, xs):
            if x % 10 not in (6, 7, 8) or tuple(capa[y, x]) in cable:
                continue
            j = (x - 6) // 10
            modo = (j + e) % 3
            c = capa[y, x, :3].astype(float)
            if modo == 0:
                out[y, x, :3] = (c * 0.62 + apagado * 0.38).astype(np.uint8)
            elif modo == 2:
                out[y, x, :3] = (c * 0.45 + blanco * 0.55).astype(np.uint8)
                for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    yy, xx = y + ddy, x + ddx
                    if 0 <= yy < H and 0 <= xx < W and not capa[yy, xx, 3]:
                        halo[yy, xx] = (255, 244, 200, 80)
        out[halo[:, :, 3] > 0] = halo[halo[:, :, 3] > 0]
        return out
    envolver(m, "dibujar_lucecitas", deformar)


CABALLO = (216, 151)             # el de la pulpería, en escenario_areco.calle()


def _girar(p, grados, pivote=(-17, -6)):
    a = math.radians(-grados)
    x, y = p[0] - pivote[0], p[1] - pivote[1]
    return (pivote[0] + x * math.cos(a) - y * math.sin(a), pivote[1] + x * math.sin(a) + y * math.cos(a))


def p_areco_caballo(m, e, n, parte):
    """El caballo se vuelve a dibujar con los mismos trazos, cambiando sólo los puntos de la cola (un
    coletazo hacia atrás) o los del cuello y la cabeza (la baja un poco, y el cabestro la sigue)."""
    grados = {0: 0, 1: 6, 2: 12}[e] if parte == "cabeza" else 0
    d = e * 2.5 if parte == "cola" else 0

    def pose(ox, oy, cola, cuello, cabeza, oreja, crin, ojo):
        if (ox, oy) != CABALLO:
            return cola, cuello, cabeza, oreja, crin, ojo
        cola = [cola[0], (cola[1][0] + d * 0.3, cola[1][1]), (cola[2][0] + d * 0.7, cola[2][1] - d * 0.1),
                (cola[3][0] + d, cola[3][1] - d * 0.3)]
        g = lambda p: _girar(p, grados)                                     # noqa: E731
        cuello = [cuello[0], cuello[1], g(cuello[2]), g(cuello[3])]
        crin = [crin[0], g(crin[1]), g(crin[2]), crin[3]]
        return cola, cuello, [g(p) for p in cabeza], [g(p) for p in oreja], crin, g(ojo)

    m._anim_caballo = pose
    m._anim_hocico = lambda T: T(_girar((-34, -24), grados))
    parchear(m, "caballo", [(
        "    for pl in lejos:\n",
        "    cola, cuello, cabeza, oreja, crin, ojo = _anim_caballo(ox, oy, cola, cuello, cabeza, oreja, crin, ojo)\n"
        "    for pl in lejos:\n")])
    parchear(m, "calle", [("lz.raya([T((-34, -24)), T((-36, -6))", "lz.raya([_anim_hocico(T), T((-36, -6))")])


def p_areco_ramas(m, e, n):
    """Las copas peladas que asoman atrás de los techos: 1 px de vaivén, más cuanto más arriba."""
    f = e / (n - 1)
    m._anim_ramas = lambda L: Image.fromarray(vaiven(np.array(L), f, 1, "abajo", tope=1, fuerza=2.0, y1=100), "RGBA")
    parchear(m, "lejos", [("    a = np.array(L).astype(float)", "    L = _anim_ramas(L)\n    a = np.array(L).astype(float)")])


def p_chaco_ropa(m, e, n):
    """La ropa de la soga se va para un costado con el viento (el ruedo, hasta 2 px); la soga y el palo, quietos."""
    f = e / (n - 1)

    def deformar(capa, a, kw):
        _, x0, y0, x1, y1, yb = a                              # tendedero(img, R, x0, y0, x1, y1, yb_palo)
        ropa = capa.copy()
        palo = capa.copy()
        ropa[:, x1 - 1:] = 0
        palo[:, :x1 - 1] = 0
        tope = max(y0, y1) + 5
        nueva = vaiven(ropa, f, -1, "arriba", tope=2, fuerza=2.2, y0=tope, y1=tope + 12)
        nueva[palo[:, :, 3] > 0] = palo[palo[:, :, 3] > 0]
        return nueva
    envolver(m, "tendedero", deformar)


def p_chaco_cortina(m, e, n):
    """La cortina de la puerta de la casa de la calle 2: el ruedo se abre hasta 2 px con la brisa."""
    f = e / (n - 1)
    m._anim_cortina = lambda t: int(math.floor(2.0 * f * (t - 0.62) / 0.38 + 0.5)) if t >= 0.62 else \
        int(math.floor(1.0 * f * math.sin(math.pi * t / 0.62) + 0.5))
    viejo = ("            ancho_c = int(ancho * (0.78 - 0.5 * min(1, t * 1.6))) if t < 0.62 "
             "else int(ancho * 0.30 + (t - 0.62) * 8)\n")
    parchear(m, "puerta", [(viejo, viejo + "            ancho_c += _anim_cortina(t)\n")])


FRENTE_ARBOLEDA = [34, 100, 162, 232, 268, 344, 412, 452]      # la fila de adelante de fondo_arboleda()


def p_retiro_copas(m, e, n, xs):
    """Las copas de la fila de adelante de la arboleda: 1 px al costado, primero la punta y después
    casi toda la copa; el tronco no se mueve. Un árbol de cada dos va un cuadro atrasado."""
    estado = {"dentro": False, "antes": None, "x": None}
    fondo_orig = m.fondo_arboleda

    def fondo_arboleda(img, rng):
        estado["dentro"] = True
        try:
            return fondo_orig(img, rng)
        finally:
            estado["dentro"] = False
    m.fondo_arboleda = fondo_arboleda

    libre_orig, decorar_orig = m.arbol_libre, m.decorar_copa

    def arbol_libre(img, x, *a, **kw):
        estado["antes"] = img.copy() if estado["dentro"] and x in xs else None
        estado["x"] = x
        return libre_orig(img, x, *a, **kw)

    def decorar_copa(img, *a, **kw):
        r = decorar_orig(img, *a, **kw)
        antes, estado["antes"] = estado["antes"], None
        if antes is None:
            return r
        A, D = np.array(antes), np.array(img)
        cambio = (A != D).any(2)
        capa = np.zeros_like(D)
        capa[cambio] = D[cambio]
        k = FRENTE_ARBOLEDA.index(estado["x"])
        ee = e - (k % 2)
        if ee <= 0:
            return r
        ys = np.nonzero(cambio.any(1))[0]
        y0, y1 = ys.min(), ys.max()
        corte = y0 + (y1 - y0) * (0.30 if ee == 1 else 0.55)   # de acá para arriba, la copa se corre
        dx = np.zeros(capa.shape[:2], int)
        dx[:int(corte), :] = 1 if k % 3 else -1
        img.paste(antes)
        img.alpha_composite(Image.fromarray(mover(capa, dx), "RGBA"))
        return r

    m.arbol_libre, m.decorar_copa = arbol_libre, decorar_copa


def p_retiro_flores(m, e, n, lado):
    """Parque: los girasoles, las espigas y las lavandas del alambrado cabecean 1 px (la punta primero)."""
    estado = {"dentro": False, "k": 0}
    fondo_orig = m.fondo_parque

    def fondo_parque(img, rng):
        estado["dentro"] = True
        try:
            return fondo_orig(img, rng)
        finally:
            estado["dentro"] = False
    m.fondo_parque = fondo_parque

    def deformar(capa, a, kw):
        estado["k"] += 1
        ee = e - estado["k"] % 2
        if ee <= 0:
            return None
        return vaiven(capa, 1.0, 1 if estado["k"] % 3 else -1, "abajo", tope=1, fuerza=0.9 if ee == 1 else 1.25)

    def cuando(a, kw):
        return estado["dentro"] and (a[0] < 236) == (lado == "izq")
    for nombre in ("p_girasol", "p_espigas", "p_lavanda"):
        envolver(m.cu, nombre, deformar, cuando)


PARCHES = {f.__name__: f for f in (
    p_facu_banderines, p_facu_globos, p_rifas_banderines, p_cocina_banderines, p_cuarto_cortinas, p_cuarto_lucecitas,
    p_areco_caballo, p_areco_ramas, p_chaco_ropa, p_chaco_cortina, p_retiro_copas, p_retiro_flores)}


# =====================================================================================================
# Las tiras
#   fondos: los PNG donde va (clave del json); estados: qué estado muestra cada cuadro (0 = quieto)
# =====================================================================================================
def tira(mod, fondos, nombre, parche, estados, fps, *params):
    return {"mod": mod, "fondos": fondos, "nombre": nombre, "parche": parche, "estados": estados, "fps": fps,
            "params": params}


TIRAS = [
    tira("escenario_facu", ["living_fondo.png"], "banderines", "p_facu_banderines", [0, 1, 2, 3], 3.0),
    tira("escenario_facu", ["living_fondo.png"], "globos_arco", "p_facu_globos", [0, 1, 2], 1.6, "arco"),
    tira("escenario_facu", ["living_fondo.png"], "globos_izq", "p_facu_globos", [0, 1, 2], 2.1, "izq"),
    tira("escenario_facu", ["living_fondo.png"], "globos_der", "p_facu_globos", [0, 1, 2], 1.3, "der"),
    tira("escenario_facu", ["living_fondo.png"], "globos_piso", "p_facu_globos", [0, 0, 1, 2], 1.8, "piso"),
    tira("escenario_rifas", ["patio_fondo.png"], "patio_banderines", "p_rifas_banderines", [0, 1, 2, 3], 3.0),
    tira("escenario_rifas", ["buffet_fondo.png"], "buffet_banderines", "p_rifas_banderines", [0, 1, 2, 3], 2.6),
    tira("escenario_cocina", ["cocina.png"], "cocina_banderines", "p_cocina_banderines", [0, 1, 2, 3], 2.6),
    tira("escenario_cuarto", ["cuarto_fondo.png", "capas/cuarto_base.png"], "cortinas", "p_cuarto_cortinas",
         [0, 1, 2, 3], 2.2),
    tira("escenario_cuarto", ["cuarto_fondo.png", "capas/cuarto_base.png"], "lucecitas", "p_cuarto_lucecitas",
         [0, 1, 2, 3], 2.0),
    tira("escenario_areco", ["calle.png"], "caballo_cola", "p_areco_caballo", [0, 0, 0, 1, 2, 3], 6.0, "cola"),
    tira("escenario_areco", ["calle.png"], "caballo_cabeza", "p_areco_caballo", [0, 0, 0, 0, 0, 0, 1, 2, 2], 2.5,
         "cabeza"),
    tira("escenario_areco", ["calle.png"], "ramas", "p_areco_ramas", [0, 1, 2], 1.6),
    tira("escenario_chaco", ["calle_1.png"], "calle_1_ropa", "p_chaco_ropa", [0, 1, 2, 3], 3.0),
    tira("escenario_chaco", ["calle_2.png"], "calle_2_cortina", "p_chaco_cortina", [0, 1, 2], 2.2),
    tira("escenario_retiro", ["arboleda_fondo.png"], "arboleda_copas_1", "p_retiro_copas", [0, 1, 2], 1.4,
         (34, 100, 162)),
    tira("escenario_retiro", ["arboleda_fondo.png"], "arboleda_copas_2", "p_retiro_copas", [0, 1, 2], 1.1,
         (232, 268)),
    tira("escenario_retiro", ["arboleda_fondo.png"], "arboleda_copas_3", "p_retiro_copas", [0, 1, 2], 1.7,
         (344, 412, 452)),
    tira("escenario_retiro", ["parque_fondo.png"], "parque_flores_1", "p_retiro_flores", [0, 1, 2], 1.8, "izq"),
    tira("escenario_retiro", ["parque_fondo.png"], "parque_flores_2", "p_retiro_flores", [0, 1, 2], 1.5, "der"),
]


# =====================================================================================================
# Dibujar una sala (en un proceso aparte: los parches no se pisan entre sí)
# =====================================================================================================
def dibujar(trabajo):
    mod, parche, params, e, n = trabajo
    sys.path.insert(0, str(FUENTES))
    m = importlib.import_module(mod)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "capas").mkdir()
        m.SALIDA = tmp                                         # los PNG de verdad no se tocan
        if parche:
            PARCHES[parche](m, e, n, *params)
        sys.argv = sys.argv[:1]
        with contextlib.redirect_stdout(io.StringIO()):
            m.main()
        return {f: np.array(Image.open(tmp / f).convert("RGBA")) for f in MODULOS[mod][1]}


def main():
    trabajos = [(mod, None, (), 0, 0) for mod in MODULOS]
    for t in TIRAS:
        n = max(t["estados"]) + 1
        trabajos += [(t["mod"], t["parche"], t["params"], e, n) for e in range(1, n)]
    trabajos = list(dict.fromkeys(trabajos))
    with multiprocessing.get_context("fork").Pool(min(os.cpu_count() or 2, 10), maxtasksperchild=1) as pool:
        hechos = dict(zip(trabajos, pool.map(dibujar, trabajos, chunksize=1)))

    # El fondo del disco tiene que ser el que dibuja su script: si no, las tiras no calzarían.
    quietos = {}
    for mod, (zona, fondos) in MODULOS.items():
        for f in fondos:
            disco = np.array(Image.open(ESCENARIOS / zona / f).convert("RGBA"))
            dif = int((disco != hechos[(mod, None, (), 0, 0)][f]).any(2).sum())
            if dif:
                sys.exit(f"{zona}/{f} no coincide con lo que dibuja {mod}.py ({dif} px): regeneralo primero.")
            quietos[(mod, f)] = disco

    indice, avisos, por_zona = {}, [], {}
    for t in TIRAS:
        mod = t["mod"]
        zona = MODULOS[mod][0]
        n = max(t["estados"]) + 1
        f0 = t["fondos"][0]
        quieto = quietos[(mod, f0)]
        cuadros = {0: quieto}
        for e in range(1, n):
            res = hechos[(mod, t["parche"], t["params"], e, n)]
            cuadros[e] = res[f0]
            for f in t["fondos"][1:]:                          # el mismo pedazo en los otros fondos (cuarto_base)
                assert ((res[f] != quietos[(mod, f)]) == (res[f0] != quieto)).all() and \
                    (res[f][(res[f0] != quieto).any(2)] == res[f0][(res[f0] != quieto).any(2)]).all(), (t["nombre"], f)
        huella = np.zeros((H, W), bool)                        # los píxeles que cambian en algún cuadro
        for e in range(1, n):
            huella |= (cuadros[e] != quieto).any(2)
        if not huella.any():
            avisos.append(f"{zona}/{t['nombre']}: no cambia nada, no se guarda")
            continue
        ys, xs = np.nonzero(huella)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        w, alto = x1 - x0, y1 - y0
        hoja = np.zeros((alto, w * len(t["estados"]), 4), np.uint8)
        for i, e in enumerate(t["estados"]):
            rec = cuadros[e][y0:y1, x0:x1].copy()
            rec[~huella[y0:y1, x0:x1]] = 0
            hoja[:, i * w:(i + 1) * w] = rec
        destino = ESCENARIOS / zona / "animadas" / f"{t['nombre']}.png"
        destino.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(hoja, "RGBA").save(destino)
        entrada = {"img": f"res://arte/escenarios/{zona}/animadas/{t['nombre']}.png", "esquina": [int(x0), int(y0)],
                   "cuadros": len(t["estados"]), "fps": t["fps"], "adelante": False}
        for f in t["fondos"]:
            indice.setdefault(f"{zona}/{f[:-4]}", []).append(entrada)
            por_zona.setdefault(zona, {}).setdefault(f, []).append((t, hoja, (x0, y0, w, alto)))
        print(f"{zona}/animadas/{t['nombre']}.png  {len(t['estados'])} cuadros de {w}x{alto} en ({x0}, {y0}),"
              f" {int(huella.sum())} px vivos")

    (ESCENARIOS / "animadas.json").write_text(json.dumps(indice, indent=1, ensure_ascii=False) + "\n")

    # Previews: por cada fondo, el recorte donde hay tiras con el cuadro 0, 1, 2… pegado encima, x2.
    for zona, fondos in por_zona.items():
        filas = []
        for f, lista in fondos.items():
            mod = lista[0][0]["mod"]
            quieto = quietos[(mod, f)]
            bx0 = max(0, min(c[0] for _, _, c in lista) - 6)
            by0 = max(0, min(c[1] for _, _, c in lista) - 6)
            bx1 = min(W, max(c[0] + c[2] for _, _, c in lista) + 6)
            by1 = min(H, max(c[1] + c[3] for _, _, c in lista) + 6)
            nmax = max(len(t["estados"]) for t, _, _ in lista)
            pasos = []
            for i in range(nmax):
                escena = Image.fromarray(quieto, "RGBA")
                for t, hoja, (x0, y0, w, alto) in lista:
                    k = min(i, len(t["estados"]) - 1)
                    escena.alpha_composite(Image.fromarray(hoja[:, k * w:(k + 1) * w].copy(), "RGBA"), (int(x0), int(y0)))
                if i == 0:                                     # el cuadro 0 tiene que dejar el fondo como estaba
                    assert (np.array(escena) == quieto).all(), (zona, f)
                pasos.append(escena.crop((bx0, by0, bx1, by1)))
            # si el recorte es ancho, los cuadros van uno abajo del otro; si es angosto, lado a lado
            apilar = (bx1 - bx0) > 240
            pw, ph = pasos[0].size
            fila = Image.new("RGBA", (pw if apilar else pw * nmax + 4 * (nmax - 1),
                                      ph * nmax + 4 * (nmax - 1) if apilar else ph), (255, 0, 255, 255))
            for i, p in enumerate(pasos):
                fila.paste(p, (0, i * (ph + 4)) if apilar else (i * (pw + 4), 0))
            filas.append(fila)
        ancho = max(x.width for x in filas)
        prev = Image.new("RGBA", (ancho, sum(x.height for x in filas) + 8 * (len(filas) - 1)), (40, 40, 40, 255))
        y = 0
        for x in filas:
            prev.paste(x, (0, y))
            y += x.height + 8
        prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(ESCENARIOS / f"animadas_preview_{zona}.png")
    for a in avisos:
        print("AVISO:", a)
    print(f"Listo: {len(indice)} fondos con tiras, índice en {ESCENARIOS / 'animadas.json'}")


if __name__ == "__main__":
    main()
