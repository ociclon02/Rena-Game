#!/usr/bin/env python3
"""Objetos del nivel de San Antonio de Areco: el taller del pintor y el minijuego de pintar.

Genera en arte/escenarios/areco/objetos/:
  dibujo_jesus.png          el retrato de Jesús a lápiz que les hizo el pintor (150x190, hoja crema)
  dibujo_jesus_trazos.png   la misma hoja en grises: el valor dice EN QUÉ ORDEN se dibuja cada píxel
                            (0 = primero ... 250 = último; 255 = papel, nunca). Fases: ver objetos.json
  dibujo_jesus_papel.png    la hoja en blanco (para ir revelando el dibujo arriba)
  carta_papa.png            la carta enmarcada del Papa (200x150), con letra ilegible
  atril_lienzo.png          el atril grande de frente con el lienzo (área pintable 160x112)
  paleta.png                la paleta de pintor con 12 colores + blanco y negro
  pincel_chico/mediano/grande.png, balde.png, goma.png, deshacer.png, listo.png   íconos de 22x22
  cursor_pincel.png         12x12, la punta está en (1, 10)
  fondo_pintar.png          el taller desenfocado y oscurecido (480x270), fondo del minijuego
  oco_dibuja_rena/kipper/sanlorenzo.png   lo que dibuja Oco al lado (160x112): le sale mal, con cariño
  objetos.json              anclas para el juego
  preview_objetos.png       todo junto x2
y en arte/escenarios/cuarto/:
  marco_galeria.png         marco de madera clara para las pinturas de Rena (interior 160x112)

Uso:  python3 arte/fuentes/areco_objetos.py
"""
from pathlib import Path
import json
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "escenarios" / "areco" / "objetos"
CUARTO = RAIZ / "escenarios" / "cuarto"
W, H = 480, 270


def c(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def tn(*hs):
    return [c(h) for h in hs]


# ----------------------------------------------------------------------------- paleta (guía de estilo / ui_kit)
NADA = (0, 0, 0, 0)
TINTA = c("#4a2f2a")
NEGRO = c("#2e1f1f")
MADERA = tn("#4a2f2a", "#6b3e2e", "#9c5b3a", "#c98552", "#e8b07a")
MADC = tn("#a8683e", "#c98552", "#e8b07a", "#f4cc9a", "#fbdcae")       # madera clara
ORO = tn("#8a5e2a", "#c98a2a", "#f2c14e", "#f7d97e", "#fff1c1")
CREMA = tn("#d8bd9c", "#f3e6cf", "#fff8e8", "#ffffff")
LADR = tn("#8c4326", "#b65a2e", "#d2733c", "#e8935a")
METAL = tn("#7a6e68", "#a89c92", "#d2c8ba", "#f2ece0")
ROSA = tn("#a8434a", "#e07a7a", "#f4b6b0", "#fde3e0")
VERDE = tn("#3f6b4a", "#6f9a5a", "#a8c483", "#cfe09a")
LIENZO = c("#fffdf6")

# los colores para pintar (el centro de cada mancha tiene exactamente este color)
COLORES = [
    ("rojo", "#cf4a4a"), ("naranja", "#ee8a4e"), ("amarillo", "#f2c14e"), ("manteca", "#f7e08a"),
    ("verde_claro", "#a8c483"), ("verde", "#6f9a5a"), ("verde_oscuro", "#3f6b4a"), ("celeste", "#9ccbdc"),
    ("azul", "#4a78b8"), ("lila", "#a98bd0"), ("rosa", "#f09ab0"), ("marron", "#9c5b3a"),
]
BLANCO, NEGRO_HEX = "#fffdf6", "#2e1f1f"

# pantalla del minijuego (480x270): atril un poco a la derecha, paleta a la izquierda,
# y a la derecha del lienzo queda libre la columna de botones (x = lienzo_x + 186, 24 de ancho)
ATRIL_PANTALLA = (226, 38)
PALETA_ESQUINA = (62, 104)
# el lienzo del caballete que ya está en el cuarto (escenario_cuarto.py: ESCRITORIO = (338,174,401,199))
ATRIL_CUARTO = (408, 148, 22, 28)


# ----------------------------------------------------------------------------- utilidades
def capa(w, h, col=NADA):
    return Image.new("RGBA", (w, h), col)


def R(d, x0, y0, x1, y1, col):
    if x1 >= x0 and y1 >= y0:
        d.rectangle([x0, y0, x1, y1], fill=col)


def contornear(img, color=TINTA):
    a = np.array(img)
    op = a[:, :, 3] > 0
    p = np.pad(op, 1)
    vec = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[vec & ~op] = color
    return Image.fromarray(a, "RGBA")


def mezclar(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3)) + (255,)


def spline(pts, paso=0.35):
    """Catmull-Rom por los puntos, muestreada fino."""
    if len(pts) < 3:
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / paso))
        return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / paso))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                       + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def pixeles(curva):
    """Curva -> lista de píxeles sin repetidos y sin codos en L (línea de pixel art limpia)."""
    px = []
    for x, y in curva:
        q = (int(round(x)), int(round(y)))
        if not px or px[-1] != q:
            px.append(q)
    i = 1
    while i < len(px) - 1:
        a, b = px[i - 1], px[i + 1]
        if abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1:
            del px[i]
        else:
            i += 1
    return px


# ============================================================================= 1. el dibujo de Jesús
JW, JH = 150, 190
PAPEL = c("#f6ecd6")
GRAFITO = [PAPEL, c("#e2d5bb"), c("#c4b49c"), c("#9a8878"), c("#6b5a52"), c("#3e302e")]
EJE = 77                       # eje de simetría de la cara (antes de inclinar la cabeza)
PIVOTE = (EJE, 152)
INCLINA = math.radians(5.0)    # la cabeza un poquito inclinada


def doblar(x, y):
    """Inclina la cabeza: gira todo lo que está arriba del cuello, de a poco."""
    k = min(1.0, max(0.0, (PIVOTE[1] - y) / 55.0))
    k = k * k * (3 - 2 * k)
    a = -INCLINA * k
    dx, dy = x - PIVOTE[0], y - PIVOTE[1]
    return (PIVOTE[0] + dx * math.cos(a) - dy * math.sin(a), PIVOTE[1] + dx * math.sin(a) + dy * math.cos(a))


def esp(pts):
    return [(2 * EJE - x, y) for x, y in pts]


class Lapiz:
    def __init__(self, semilla=7):
        self.niv = np.zeros((JH, JW), np.uint8)
        self.orden = np.full((JH, JW), -1, np.int64)
        self.t = 0
        self.rnd = random.Random(semilla)
        self.fases = []

    def fase(self, nombre):
        self.fases.append([nombre, self.t])

    def punto(self, x, y, tono):
        if 2 <= x < JW - 2 and 2 <= y < JH - 2:
            self.t += 1
            if self.niv[y, x] == 0:
                self.orden[y, x] = self.t
            if tono > self.niv[y, x]:
                self.niv[y, x] = tono

    def trazo(self, pts, tono, grueso=1, falla=0.0, afinar=True, doblado=True):
        cur = spline(pts)
        if doblado:
            cur = [doblar(x, y) for x, y in cur]
        px = pixeles(cur)
        n = len(px)
        for i, (x, y) in enumerate(px):
            t = tono
            if afinar and n > 8 and (i < n * 0.1 or i > n * 0.88):
                t = max(1, tono - 1)
            if falla and self.rnd.random() < falla:
                continue
            self.punto(x, y, t)
            if grueso == 2 and n * 0.15 < i < n * 0.85:
                self.punto(x, y + 1, t)

    def mascara(self, poligono, doblado=True):
        m = Image.new("1", (JW, JH), 0)
        pts = [doblar(*p) for p in poligono] if doblado else poligono
        ImageDraw.Draw(m).polygon(pts, fill=1)
        return np.array(m)

    def rayado(self, poligono, tono, paso=3, ang=-1, falla=0.12, solo_papel=False, menos=None):
        """Sombreado a lápiz: rayitas en diagonal dentro del polígono."""
        m = self.mascara(poligono)
        if menos is not None:
            m = m & ~menos
        ys, xs = np.nonzero(m)
        lineas = {}
        for x, y in zip(xs.tolist(), ys.tolist()):
            k = x - ang * y            # ang=-1: rayas "/" ; ang=1: rayas "\"
            if k % paso == 0:
                lineas.setdefault(k, []).append((y, x))
        for k in sorted(lineas):
            l = sorted(lineas[k])
            a = self.rnd.randint(0, 2)
            b = len(l) - self.rnd.randint(0, 2)
            for y, x in l[a:b]:
                if self.rnd.random() < falla:
                    continue
                if solo_papel and self.niv[y, x]:
                    continue
                self.punto(x, y, tono)


def dibujar_jesus():
    L = Lapiz()
    rnd = L.rnd
    E = EJE

    # contornos base (lado izquierdo de la imagen; el derecho es el espejo con variaciones)
    pelo_ext_i = [(E, 37), (65, 38), (53, 44), (45, 57), (42, 74), (42, 94), (39, 114), (36, 132), (33, 148), (35, 158)]
    pelo_ext_d = esp([(E, 37), (65, 38), (53, 44), (45, 58), (42, 75), (43, 95), (40, 113), (38, 131), (35, 149), (38, 159)])
    pelo_int_i = [(E, 48), (68, 52), (60, 61), (56, 73), (55, 88), (55, 101), (54, 114), (52, 130), (53, 146), (56, 157)]
    pelo_int_d = esp([(E, 48), (68, 52), (60, 61), (56, 73), (55, 88), (55, 101), (54, 114), (52, 130), (53, 147), (57, 157)])
    barba_i = [(55.5, 92), (55.5, 104), (58, 117), (64, 127), (71, 132), (E, 133.5)]
    barba_d = esp(barba_i)

    # ---------------------------------------------------------------- fase 1: contorno de la cabeza y el pelo
    L.fase("contorno")
    L.trazo(pelo_ext_i, 4, grueso=2)
    L.trazo(pelo_ext_d, 4, grueso=2)
    L.trazo(pelo_int_i[:6], 3)
    L.trazo(pelo_int_d[:6], 3)
    L.trazo(barba_i, 3, falla=0.08)
    L.trazo(list(reversed(barba_d)), 3, falla=0.08)
    L.trazo(pelo_int_i[5:], 3, falla=0.05)
    L.trazo(pelo_int_d[5:], 3, falla=0.05)
    # la raya al medio
    L.trazo([(E, 37.5), (E - 0.5, 43), (E, 48)], 3)
    # hombros y túnica: pocas líneas
    L.trazo([(34, 154), (24, 159), (12, 167), (3, 178)], 4)
    L.trazo([(2 * E - 36, 155), (2 * E - 25, 160), (2 * E - 13, 168), (2 * E - 4, 179)], 4)
    L.trazo([(57, 152), (65, 160), (E, 163.5), (2 * E - 65, 160), (2 * E - 57, 152)], 3)
    L.trazo([(61, 128), (60, 140), (58, 152)], 2, falla=0.1)
    L.trazo([(2 * E - 61, 128), (2 * E - 60, 140), (2 * E - 58, 152)], 2, falla=0.1)

    # ---------------------------------------------------------------- fase 2: los ojos y la cara
    L.fase("cara")
    for lado in (0, 1):
        f = (lambda p: p) if lado == 0 else esp
        # ceja (dos pasadas)
        L.trazo(f([(58, 76.4), (62, 74.2), (67, 74), (72, 75.4)]), 4)
        L.trazo(f([(60, 75.6), (64, 75.0), (69, 75.4)]), 3, afinar=False)
        # párpado: los ojos mirando hacia abajo, casi cerrados
        L.trazo(f([(60, 81.2), (63, 79.6), (67, 79.6), (71, 81)]), 2)
        L.trazo(f([(59.4, 83.2), (62, 85), (65.5, 85.6), (69, 85), (71.6, 83.6)]), 5, afinar=False)
        L.trazo(f([(59.4, 83.2), (58.6, 84)]), 4, afinar=False)
        L.trazo(f([(62, 86.4), (65.5, 87), (68.6, 86.4)]), 1, afinar=False)       # pestañas / ojera suave
    # nariz
    L.trazo([(80.4, 78), (80, 86), (80.6, 93), (82.6, 97), (82, 99.6)], 3)
    L.trazo([(73.2, 79), (73.6, 88), (73.2, 94)], 1, falla=0.15)
    L.trazo([(72, 96.4), (71.4, 99), (73.4, 100.2)], 3, afinar=False)
    L.trazo([(74, 100.6), (77, 101.8), (80.4, 100.8), (82, 99.6)], 4, afinar=False)
    # boca
    L.trazo([(72, 109), (74.5, 109.8), (77, 109.4), (79.5, 109.8), (82, 109)], 5, afinar=False)
    L.trazo([(74, 113), (77, 113.8), (80, 113)], 2, afinar=False)

    # ---------------------------------------------------------------- fase 3: la barba (y los mechones del pelo)
    L.fase("barba")
    # bigote
    for lado in (0, 1):
        f = (lambda p: p) if lado == 0 else esp
        L.trazo(f([(76, 103.4), (70, 105), (65, 108.4), (62.6, 112)]), 4)
        L.trazo(f([(76, 106.6), (71, 107.6), (67, 110), (64.6, 113)]), 3)
        L.trazo(f([(75, 105), (70, 106.4), (66, 109.4)]), 3, falla=0.2)
    m_barba = L.mascara(barba_i + list(reversed(barba_d)) + esp([(56, 96), (62, 104), (66, 110)])[::-1]
                        + [(E, 115.5)] + [(66, 110), (62, 104), (56, 96)])
    ys, xs = np.nonzero(m_barba)
    cand = list(zip(xs.tolist(), ys.tolist()))
    cx0, _ = doblar(E, 115)
    for _ in range(170):
        x, y = rnd.choice(cand)
        largo = rnd.uniform(4, 8)
        dx = (cx0 - x) * 0.012 * largo
        lejos = abs(x - cx0) / 22.0
        abajo = (y - 100) / 34.0
        tono = 2 + (rnd.random() < 0.35 + 0.4 * max(lejos, abajo)) + (rnd.random() < 0.22 * (lejos + abajo))
        cur = [(x, y), (x + dx * 0.4 + rnd.uniform(-0.6, 0.6), y + largo * 0.5), (x + dx, y + largo)]
        for (px_, py_) in pixeles(spline(cur)):
            if 0 <= px_ < JW and 0 <= py_ < JH and m_barba[py_, px_]:
                L.punto(px_, py_, min(4, tono))
    # mosquita debajo del labio y el mentón más cargado
    L.trazo([(75, 115.4), (77, 117.6), (79, 115.4)], 4, afinar=False)
    L.trazo([(77, 116), (77, 121)], 3, afinar=False)
    L.trazo([(70, 130), (E, 132), (2 * E - 70, 130)], 4, falla=0.2)
    # mechones: curvas entre el borde de afuera y el de adentro del pelo
    for ext, inte, extra in ((pelo_ext_i, pelo_int_i, 0), (pelo_ext_d, pelo_int_d, 1)):
        a, b = spline(ext, 1.0), spline(inte, 1.0)
        for k in (0.18, 0.36, 0.52, 0.68, 0.84):
            n = 26
            pts = []
            for i in range(n + 1):
                u = i / n
                pa, pb = a[int(u * (len(a) - 1))], b[int(u * (len(b) - 1))]
                kk = k + 0.05 * math.sin(u * 9 + k * 20)
                pts.append((pa[0] + (pb[0] - pa[0]) * kk, pa[1] + (pb[1] - pa[1]) * kk))
            i0 = rnd.randint(0, 3)
            L.trazo(pts[i0:], 3 if (k > 0.6 or extra and k > 0.4) else 2, falla=0.12)
    # puntas del pelo sobre los hombros
    L.trazo([(35, 158), (38, 163), (44, 162)], 3)
    L.trazo([(47, 150), (46, 160), (50, 164)], 2)
    L.trazo([(2 * E - 38, 159), (2 * E - 41, 164), (2 * E - 46, 162)], 3)
    L.trazo([(2 * E - 48, 150), (2 * E - 47, 160), (2 * E - 51, 164)], 2)
    # pliegues de la túnica y el manto cruzado
    L.trazo([(2 * E - 54, 156), (2 * E - 62, 170), (66, 186)], 3)
    L.trazo([(2 * E - 40, 163), (2 * E - 50, 176), (2 * E - 58, 187)], 2, falla=0.1)
    L.trazo([(2 * E - 24, 164), (2 * E - 30, 176), (2 * E - 34, 187)], 2, falla=0.15)
    L.trazo([(22, 164), (26, 176), (28, 187)], 2, falla=0.15)
    L.trazo([(52, 162), (50, 174), (52, 186)], 2, falla=0.15)
    L.trazo([(E - 2, 164), (E - 4, 174)], 2, falla=0.1)

    # ---------------------------------------------------------------- fase 4: el sombreado
    L.fase("sombreado")
    m_pelo = L.mascara(pelo_ext_i + list(reversed(pelo_int_i))) | L.mascara(pelo_ext_d + list(reversed(pelo_int_d)))
    # el pelo: más oscuro cerca de la cara y del lado derecho (la luz viene de la izquierda)
    L.rayado(pelo_ext_d[2:] + list(reversed(pelo_int_d[2:])), 2, paso=3)
    L.rayado(esp([(68, 52), (60, 61), (56, 73), (55, 101), (53, 146), (49, 146), (51, 100), (52, 72), (57, 60), (64, 53), (68, 52)]), 3, paso=2)
    L.rayado([(68, 52), (60, 61), (56, 73), (55, 101), (53, 146), (50, 146), (52, 100), (53, 72), (58, 61), (65, 54)], 2, paso=3)
    L.rayado([(47, 60), (52, 62), (47, 100), (44, 130), (40, 150), (36, 150), (42, 110), (43, 80)], 1, paso=3, solo_papel=True)
    # la cara: la mejilla derecha, la sien, el costado de la nariz, las cuencas de los ojos
    L.rayado(esp([(55.5, 74), (61, 78), (62, 90), (66, 100), (62, 103), (56, 96)]), 2, paso=3, ang=1, solo_papel=True)
    L.rayado(esp([(60, 61), (68, 53), (70, 58), (62, 68), (57, 74), (56, 72)]), 1, paso=3, ang=1, solo_papel=True)
    L.rayado([(81, 82), (84.6, 88), (85, 97), (81.6, 95)], 2, paso=2, ang=1, solo_papel=True)
    L.rayado([(72.6, 76), (80, 76), (80, 79.6), (73, 79.6)], 1, paso=2, solo_papel=True)
    for f in ((lambda p: p), esp):
        L.rayado(f([(59, 77.6), (71.6, 77), (72, 79.4), (60, 80)]), 1, paso=2, solo_papel=True)
    L.rayado([(60, 61), (68, 53), (70, 57), (62, 66)], 1, paso=3, solo_papel=True)
    # debajo de la barba: el cuello
    L.rayado([(63, 124), (2 * E - 63, 124), (2 * E - 62, 140), (E + 4, 147), (E - 6, 145), (63, 138)], 2, paso=2, solo_papel=True)
    L.rayado([(62, 138), (E - 6, 145), (E + 4, 147), (2 * E - 61, 140), (2 * E - 59, 150), (2 * E - 66, 158), (E, 161), (66, 158), (59, 150)], 1,
             paso=3, solo_papel=True)
    # la barba, del lado de la sombra
    L.rayado(esp([(55.5, 100), (58, 117), (64, 127), (71, 132), (72, 122), (64, 112)]), 3, paso=3, ang=1)
    # el manto
    L.rayado([(2 * E - 54, 157), (2 * E - 40, 163), (2 * E - 57, 188), (67, 188), (2 * E - 62, 170)], 2, paso=3, solo_papel=True)
    L.rayado([(2 * E - 36, 157), (2 * E - 14, 168), (2 * E - 4, 180), (2 * E - 4, 188), (2 * E - 34, 188), (2 * E - 30, 172)], 1, paso=4,
             solo_papel=True)
    L.rayado([(36, 158), (48, 163), (50, 187), (30, 187), (26, 172)], 1, paso=4, solo_papel=True)

    # ---------------------------------------------------------------- fase 5: el halo, apenas
    L.fase("halo")
    hx, hy, hr = E, 77, 52
    for r, tono, a_on, a_off in ((hr, 2, 5, 3), (hr + 4, 1, 2, 4)):
        n = int(2 * math.pi * r * 1.6)
        ult = None
        for i in range(n):
            ang = -math.pi * 0.5 - 2.25 + 4.5 * i / n          # un arco por arriba, de hombro a hombro
            x, y = doblar(hx + r * math.cos(ang), hy + r * math.sin(ang))
            q = (int(round(x)), int(round(y)))
            if q == ult:
                continue
            ult = q
            if (i * 10 // 16) % (a_on + a_off) >= a_on:
                continue
            if 0 <= q[0] < JW and 0 <= q[1] < JH and not m_pelo[q[1], q[0]] and L.niv[q[1], q[0]] == 0:
                L.punto(q[0], q[1], tono)
    for k in range(13):                                            # rayitos cortos
        ang = -math.pi * 0.5 - 1.9 + 3.8 * k / 12
        for rr in range(hr + 8, hr + 13 + (k % 2) * 3):
            x, y = doblar(hx + rr * math.cos(ang), hy + rr * math.sin(ang))
            q = (int(round(x)), int(round(y)))
            if 0 <= q[0] < JW and 0 <= q[1] < JH and L.niv[q[1], q[0]] == 0:
                L.punto(q[0], q[1], 1)
    L.fase("fin")

    # ---------------------------------------------------------------- la hoja
    papel = capa(JW, JH, PAPEL)
    pp = papel.load()
    r2 = random.Random(3)
    for y in range(JH):
        for x in range(JW):
            v = r2.random()
            if v < 0.05:
                pp[x, y] = c("#f1e5cb")
            elif v < 0.08:
                pp[x, y] = c("#faf2e0")
    d = ImageDraw.Draw(papel)
    R(d, 0, JH - 1, JW - 1, JH - 1, c("#d9c7a4"))
    R(d, JW - 1, 0, JW - 1, JH - 1, c("#d9c7a4"))
    R(d, 0, 0, JW - 2, 0, c("#fdf7ea"))
    R(d, 0, 0, 0, JH - 2, c("#fdf7ea"))
    dib = papel.copy()
    dp = dib.load()
    ys, xs = np.nonzero(L.niv)
    for x, y in zip(xs.tolist(), ys.tolist()):
        dp[x, y] = GRAFITO[L.niv[y, x]]
    tr = np.full((JH, JW), 255, np.uint8)
    tmax = max(1, L.t)
    hay = L.orden >= 0
    tr[hay] = np.round(L.orden[hay] / tmax * 250).astype(np.uint8)
    fases = {n: int(round(t / tmax * 250)) for n, t in L.fases}
    return dib, Image.fromarray(tr, "L"), papel, fases


# ============================================================================= 2. la carta del Papa
def garabato(d, x0, x1, y, col, rnd, alto=2):
    """Un renglón de letra manuscrita ilegible."""
    x = x0
    while x < x1 - 4:
        largo = min(rnd.randint(3, 13), x1 - x)
        yy = 0
        for i in range(largo):
            ant = yy
            yy = rnd.choice([0, 0, -1, -1, -alto, -alto, -1])
            a, b = sorted((ant, yy))
            R(d, x + i, y + a, x + i, y + b, col)
            v = rnd.random()
            if v < 0.10:
                R(d, x + i, y - alto - 3, x + i, y, col)          # una l, una t, una d
            elif v < 0.16:
                R(d, x + i, y, x + i, y + 2, col)                  # una p, una g
        x += largo + rnd.randint(2, 4)


def escudo(img, cx, y0):
    """Escudo pontificio sencillo: dos llaves cruzadas y la mitra arriba. 25x27."""
    d = ImageDraw.Draw(img)
    o0, o1, o2, o3 = ORO[0], ORO[1], ORO[2], ORO[3]
    pl = c("#b9b2a4")
    # llaves: del ojo (abajo) al paletón (arriba), cruzadas
    for s, a, b in ((1, o1, o2), (-1, c("#8f8a80"), pl)):
        for i in range(17):
            x, y = cx - s * 8 + s * i, y0 + 24 - i
            d.point((x, y), fill=b)
            d.point((x, y + 1), fill=a)
        ex, ey = cx - s * 9, y0 + 24                                # el ojo de la llave
        d.ellipse([ex - 2, ey - 1, ex + 2, ey + 3], outline=a)
        d.point((ex, ey - 1), fill=b)
        px_, py_ = cx + s * 8, y0 + 8                               # el paletón
        R(d, min(px_, px_ + s * 3), py_ - 1, max(px_, px_ + s * 3), py_ + 1, b)
        d.point((px_ + s * 3, py_), fill=NADA if False else a)
        d.point((px_ + s * 2, py_ + 2), fill=a)
    # cordón rojo donde se cruzan
    R(d, cx - 1, y0 + 15, cx + 1, y0 + 16, c("#b8434a"))
    d.point((cx - 2, y0 + 18), fill=c("#b8434a"))
    d.point((cx + 2, y0 + 18), fill=c("#b8434a"))
    # mitra
    filas = [1, 3, 5, 5, 7, 7, 7, 7, 7]
    for i, w in enumerate(filas):
        y = y0 + 2 + i
        R(d, cx - w // 2, y, cx + w // 2, y, CREMA[2])
        d.point((cx - w // 2, y), fill=o1)
        d.point((cx + w // 2, y), fill=o1)
    R(d, cx, y0 + 3, cx, y0 + 10, o2)
    R(d, cx - 3, y0 + 9, cx + 3, y0 + 10, o1)
    R(d, cx - 3, y0 + 9, cx + 3, y0 + 9, o2)
    d.point((cx, y0), fill=o1)
    d.point((cx, y0 + 1), fill=o2)
    d.point((cx - 1, y0 + 1), fill=o1)
    d.point((cx + 1, y0 + 1), fill=o1)
    # ínfulas (las cintas de la mitra)
    d.point((cx - 4, y0 + 11), fill=o1)
    d.point((cx + 4, y0 + 11), fill=o1)
    d.point((cx - 5, y0 + 12), fill=o0)
    d.point((cx + 5, y0 + 12), fill=o0)


def carta_papa():
    w, h = 200, 150
    img = capa(w, h)
    d = ImageDraw.Draw(img)
    rnd = random.Random(1936)
    # marco: madera oscura con filete dorado
    R(d, 0, 0, w - 1, h - 1, TINTA)
    R(d, 1, 1, w - 2, h - 2, MADERA[2])
    R(d, 1, 1, w - 2, 2, MADERA[3])
    R(d, 1, 1, 2, h - 2, MADERA[3])
    R(d, 3, h - 4, w - 2, h - 2, MADERA[1])
    R(d, w - 4, 3, w - 2, h - 2, MADERA[1])
    for i in range(1, 9):                                           # ingletes
        for (x, y) in ((i, i), (w - 1 - i, i), (i, h - 1 - i), (w - 1 - i, h - 1 - i)):
            d.point((x, y), fill=MADERA[0])
    for k in range(60):                                             # veta
        x, y = rnd.randint(8, w - 14), rnd.choice([3, 4, 5, 6, h - 7, h - 6, h - 5])
        R(d, x, y, x + rnd.randint(2, 6), y, MADERA[1] if y < 10 else MADERA[0])
    for k in range(40):
        y, x = rnd.randint(8, h - 14), rnd.choice([3, 4, 5, 6, w - 7, w - 6, w - 5])
        R(d, x, y, x, y + rnd.randint(2, 6), MADERA[1] if x < 10 else MADERA[0])
    R(d, 8, 8, w - 9, h - 9, ORO[0])
    R(d, 9, 9, w - 10, h - 10, ORO[2])
    R(d, 9, 9, w - 10, 9, ORO[3])
    R(d, 9, 9, 9, h - 10, ORO[3])
    R(d, 10, h - 10, w - 10, h - 10, ORO[1])
    R(d, w - 10, 10, w - 10, h - 10, ORO[1])
    R(d, 11, 11, w - 12, h - 12, ORO[0])
    # paspartú
    R(d, 12, 12, w - 13, h - 13, c("#e6d6b4"))
    R(d, 12, 12, w - 13, 13, c("#c9b68e"))
    R(d, 12, 12, 13, h - 13, c("#c9b68e"))
    # la hoja
    hx0, hy0, hx1, hy1 = 24, 19, w - 25, h - 20
    R(d, hx0 + 1, hy0 + 1, hx1 + 1, hy1 + 1, c("#c9b68e"))
    R(d, hx0, hy0, hx1, hy1, c("#fbf3e0"))
    for k in range(260):
        d.point((rnd.randint(hx0, hx1), rnd.randint(hy0, hy1)), fill=c("#f5ead2"))
    R(d, hx0, hy0 + 37, hx1, hy0 + 37, c("#f3e7cd"))                # el doblez de la carta
    R(d, hx0, hy0 + 74, hx1, hy0 + 74, c("#f3e7cd"))
    # membrete
    cx = w // 2
    escudo(img, cx, hy0 + 4)
    tinta_m = c("#9a7a3a")
    garabato(d, cx - 26, cx + 27, hy0 + 37, tinta_m, rnd, alto=1)
    R(d, cx - 16, hy0 + 41, cx + 16, hy0 + 41, ORO[1])
    # la letra
    tinta = c("#3b3550")
    y = hy0 + 50
    garabato(d, hx0 + 10, hx0 + 52, y, tinta, rnd)                  # el encabezado ("querido ...")
    y += 9
    for i in range(5):
        ini = hx0 + (18 if i == 0 else 10)
        fin = hx1 - 9 - (rnd.randint(18, 50) if i == 4 else rnd.randint(0, 5))
        garabato(d, ini, fin, y, tinta, rnd)
        y += 8
    # la firma, grande y con rúbrica
    fx, fy = hx1 - 62, hy1 - 9
    pts = [(fx, fy), (fx + 3, fy - 7), (fx + 6, fy + 1), (fx + 9, fy - 4), (fx + 12, fy), (fx + 16, fy - 3), (fx + 19, fy),
           (fx + 23, fy - 6), (fx + 25, fy + 1), (fx + 29, fy - 2), (fx + 33, fy), (fx + 37, fy - 3), (fx + 42, fy - 1)]
    for (x, yy) in pixeles(spline(pts)):
        d.point((x, yy), fill=tinta)
    for (x, yy) in pixeles(spline([(fx - 4, fy + 4), (fx + 20, fy + 2), (fx + 46, fy + 4), (fx + 50, fy + 1), (fx + 44, fy)])):
        d.point((x, yy), fill=tinta)
    garabato(d, hx0 + 10, hx0 + 44, hy1 - 6, c("#8a8296"), rnd, alto=1)   # lugar y fecha
    # el vidrio: reflejos en diagonal
    a = np.array(img).astype(np.int32)
    for y in range(12, h - 12):
        for x in range(12, w - 12):
            k = x + y
            f = 0.0
            if 70 <= k < 86 or 92 <= k < 97:
                f = 0.34
            elif 250 <= k < 258:
                f = 0.22
            if f:
                a[y, x, :3] = a[y, x, :3] + (255 - a[y, x, :3]) * f
    img = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    for (x, y) in ((15, 15), (16, 15), (15, 16), (17, 15), (15, 17)):
        d.point((x, y), fill=CREMA[3])
    return img


# ============================================================================= 3. el minijuego de pintar
LIENZO_EN_ATRIL = (20, 18)
ATRIL_TAM = (200, 196)


def tabla(d, x0, y0, x1, y1, t=MADERA, veta=None, vertical=False):
    R(d, x0, y0, x1, y1, t[3])
    if vertical:
        R(d, x0, y0, x0, y1, t[4])
        R(d, x1, y0, x1, y1, t[2])
    else:
        R(d, x0, y0, x1, y0, t[4])
        R(d, x0, y1, x1, y1, t[2])
    if veta:
        for _ in range(max(1, (x1 - x0 + 1) * (y1 - y0 + 1) // 60)):
            x, y = veta.randint(x0 + 1, max(x0 + 1, x1 - 1)), veta.randint(y0 + 1, max(y0 + 1, y1 - 1))
            if vertical:
                R(d, x, y, x, min(y1 - 1, y + veta.randint(2, 6)), t[2])
            else:
                R(d, x, y, min(x1 - 1, x + veta.randint(2, 6)), y, t[2])


def atril_lienzo():
    w, h = ATRIL_TAM
    lx, ly = LIENZO_EN_ATRIL
    rnd = random.Random(11)
    img = capa(w, h)
    # --- atrás: la pata de atrás y el travesaño
    atras = capa(w, h)
    d = ImageDraw.Draw(atras)
    R(d, 96, 140, 103, 184, MADERA[2])
    R(d, 96, 140, 96, 184, MADERA[3])
    img.alpha_composite(contornear(atras))
    # --- las dos patas de adelante, abiertas
    patas = capa(w, h)
    d = ImageDraw.Draw(patas)
    for s in (1, -1):
        for y in range(8, h - 1):
            xc = 100 - s * (10 + (y - 8) * 0.34)
            x0 = int(round(xc - 4))
            R(d, x0, y, x0 + 8, y, MADERA[3])
            d.point((x0 if s == 1 else x0 + 8, y), fill=MADERA[4])
            d.point((x0 + 8 if s == 1 else x0, y), fill=MADERA[2])
            if rnd.random() < 0.10:
                d.point((x0 + rnd.randint(2, 6), y), fill=MADERA[2])
        xb = int(round(100 - s * (10 + (h - 2 - 8) * 0.34) - 4))
        R(d, xb - 1, h - 3, xb + 9, h - 2, MADERA[1])               # regatón
    tabla(d, 44, 160, 155, 166, veta=rnd)                           # travesaño de abajo
    img.alpha_composite(contornear(patas))
    # --- el mástil del medio con la mordaza de arriba
    mast = capa(w, h)
    d = ImageDraw.Draw(mast)
    tabla(d, 95, 1, 104, 150, veta=rnd, vertical=True)
    R(d, 95, 1, 104, 1, MADERA[4])
    img.alpha_composite(contornear(mast))
    # --- el lienzo (bastidor): el área pintable es EXACTAMENTE lx..lx+159, ly..ly+111
    lien = capa(w, h)
    d = ImageDraw.Draw(lien)
    R(d, lx, ly, lx + 159, ly + 111, LIENZO)
    lien = contornear(lien)
    d = ImageDraw.Draw(lien)
    R(d, lx + 1, ly + 113, lx + 161, ly + 113, c("#d8bd9c"))        # el canto del bastidor
    R(d, lx + 161, ly + 1, lx + 161, ly + 113, c("#d8bd9c"))
    R(d, lx + 1, ly + 114, lx + 162, ly + 114, TINTA)
    R(d, lx + 162, ly + 1, lx + 162, ly + 114, TINTA)
    img.alpha_composite(lien)
    # --- la mordaza de arriba y la bandeja de abajo, por delante del lienzo
    del_ = capa(w, h)
    d = ImageDraw.Draw(del_)
    tabla(d, 88, 9, 111, 15, veta=rnd)
    R(d, 88, 16, 111, 16, MADERA[2])
    d.ellipse([97, 3, 102, 8], fill=ORO[2])                         # la mariposa de bronce
    d.point((99, 4), fill=ORO[4])
    d.point((100, 7), fill=ORO[1])
    d.point((101, 6), fill=ORO[1])
    tabla(d, 8, ly + 115, 191, ly + 121, veta=rnd)                  # bandeja
    R(d, 8, ly + 122, 191, ly + 124, MADERA[2])
    R(d, 8, ly + 124, 191, ly + 124, MADERA[1])
    img.alpha_composite(contornear(del_))
    d = ImageDraw.Draw(img)
    R(d, lx, ly + 112, lx + 159, ly + 112, TINTA)
    # un pincel y un pomo apoyados en la bandeja
    cosas = capa(w, h)
    d = ImageDraw.Draw(cosas)
    by = ly + 114
    R(d, 148, by - 2, 172, by - 1, MADC[2])                         # pincel acostado
    R(d, 148, by - 2, 172, by - 2, MADC[4])
    R(d, 142, by - 2, 147, by - 1, METAL[2])
    R(d, 136, by - 3, 141, by - 1, ROSA[1])
    R(d, 136, by - 3, 138, by - 2, ROSA[2])
    R(d, 26, by - 4, 37, by - 1, c("#9ccbdc"))                      # pomo celeste
    R(d, 26, by - 4, 37, by - 4, c("#c9e6ee"))
    R(d, 38, by - 3, 40, by - 2, METAL[1])
    R(d, 24, by - 5, 25, by, METAL[2])
    cosas = contornear(cosas)
    # (sólo lo que queda por fuera del área pintable)
    ca = np.array(cosas)
    ca[ly:ly + 112, lx:lx + 160] = 0
    img.alpha_composite(Image.fromarray(ca, "RGBA"))
    # sombrita del lienzo sobre la bandeja no hace falta; verificación del área pintable
    a = np.array(img)
    assert (a[ly:ly + 112, lx:lx + 160] == np.array(LIENZO, np.uint8)).all(), "el lienzo tiene que quedar limpio"
    return img


PALETA_TAM = (144, 100)


def paleta():
    """La paleta de pintor. Devuelve (imagen, [(x, y, hex, nombre)])."""
    w, h = PALETA_TAM
    rnd = random.Random(5)
    img = capa(w, h)
    d = ImageDraw.Draw(img)
    cx, cy, rx, ry = 71.5, 49.5, 69.0, 47.0
    hueco = (112, 70, 7.5, 5.5)                                     # el agujero del pulgar
    for y in range(h):
        for x in range(w):
            u, v = (x - cx) / rx, (y - cy) / ry
            r = u * u + v * v
            # borde ondulado, con la muesca de la paleta abajo a la derecha
            ang = math.atan2(v, u)
            lim = 1.0 + 0.025 * math.sin(ang * 3 + 1) - 0.22 * math.exp(-((ang - 0.25) / 0.2) ** 2)
            if r > lim * lim:
                continue
            hu, hv = (x - hueco[0]) / hueco[2], (y - hueco[1]) / hueco[3]
            if hu * hu + hv * hv <= 1:
                continue
            rr = math.sqrt(r) / lim
            col = MADC[3]
            if rr > 0.93 and (v > 0.15 or u > 0.5):
                col = MADC[1]
            elif rr > 0.93 and (v < -0.15 or u < -0.5):
                col = MADC[4]
            elif (hu * hu + hv * hv) < 1.6 and hv < 0:
                col = MADC[1]
            img.putpixel((x, y), col)
    # veta de la madera
    a = np.array(img)
    for _ in range(46):
        x, y = rnd.randint(8, w - 16), rnd.randint(6, h - 7)
        for i in range(rnd.randint(4, 12)):
            if x + i < w and a[y, x + i, 3] and tuple(a[y, x + i]) == MADC[3]:
                a[y, x + i] = MADC[2] if rnd.random() < 0.8 else MADC[4]
    img = contornear(Image.fromarray(a, "RGBA"))
    d = ImageDraw.Draw(img)
    manchas = []

    def mancha(x, y, hexa, nombre, r):
        base = c(hexa)
        osc = mezclar(base, TINTA, 0.35)
        luz = mezclar(base, CREMA[3], 0.55)
        for yy in range(y - r - 1, y + r + 2):
            for xx in range(x - r - 1, x + r + 2):
                dd = math.hypot(xx - x, yy - y) + 0.7 * math.sin(xx * 1.7 + yy * 2.3 + x)
                if dd <= r + 0.3:
                    col = base
                    if dd > r - 1.1 and (yy - y) + (xx - x) * 0.5 > 0.5:
                        col = osc
                    img.putpixel((xx, yy), col)
                elif dd <= r + 1.3 and img.getpixel((xx, yy))[3]:
                    img.putpixel((xx, yy), mezclar(osc, TINTA, 0.5))
        for (ox, oy) in ((-2, -3), (-3, -2), (-1, -3)) if r >= 5 else ((-1, -2), (-2, -1)):
            img.putpixel((x + ox, y + oy), luz)
        img.putpixel((x, y), base)
        manchas.append((x, y, hexa, nombre))

    n = len(COLORES)
    # repartidas a distancias iguales sobre un anillo (por longitud de arco, no por ángulo)
    arco = [(cx + 53 * math.cos(math.radians(a / 4)), cy + 33 * math.sin(math.radians(a / 4))) for a in range(56 * 4, 352 * 4)]
    largo = [0.0]
    for a, b in zip(arco, arco[1:]):
        largo.append(largo[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for i, (nombre, hexa) in enumerate(COLORES):
        meta = largo[-1] * i / (n - 1)
        j = min(range(len(largo)), key=lambda q: abs(largo[q] - meta))
        mancha(int(round(arco[j][0])), int(round(arco[j][1])), hexa, nombre, 6)
    mancha(52, 50, BLANCO, "blanco", 8)
    mancha(78, 47, NEGRO_HEX, "negro", 6)
    # salpicaduras
    for (x, y, hexa) in ((66, 62, "#f09ab0"), (91, 58, "#f2c14e"), (63, 37, "#9ccbdc"), (95, 40, "#cf4a4a")):
        img.putpixel((x, y), c(hexa))
        img.putpixel((x + 1, y), c(hexa))
    return img, manchas


def _icono(pintar, tam=22):
    im = capa(tam, tam)
    pintar(ImageDraw.Draw(im), im)
    return contornear(im)


def icono_pincel(tam):
    """tam 0/1/2: el mango en diagonal, la punta abajo a la izquierda; un puntito muestra el grosor."""
    def pintar(d, im):
        # mango
        for i in range(10):
            x, y = 19 - i, 2 + i
            R(d, x - 1, y, x, y + 1, MADC[2])
            d.point((x - 1, y), fill=MADC[4])
            d.point((x, y + 1), fill=MADC[1])
        # virola
        for i in range(3):
            x, y = 9 - i, 12 + i
            R(d, x - 1 - (tam > 0), y - (tam > 1), x + (tam > 1), y + 1 + (tam > 0), METAL[2])
            d.point((x - 1 - (tam > 0), y - (tam > 1)), fill=METAL[3])
            d.point((x + (tam > 1), y + 1 + (tam > 0)), fill=METAL[0])
        # pelos con pintura
        r = (1.6, 2.5, 3.4)[tam]
        px_, py_ = (4.5, 16.5) if tam < 2 else (4.8, 16.2)
        for y in range(22):
            for x in range(22):
                u, v = (x - px_ + (y - py_)) * 0.7071, (x - px_ - (y - py_)) * 0.7071   # v: a lo largo del pincel
                if abs(u) <= r * (1 - max(0, -v - 0.5) / (r + 2.5)) and -r - 2.5 <= v <= r + 0.6:
                    col = ROSA[1] if u > 0.3 else ROSA[2]
                    if v < -r:
                        col = ROSA[0]
                    d.point((x, y), fill=col)
        # el grosor
        rr = (0.6, 1.5, 2.6)[tam]
        d.ellipse([16 - rr, 17 - rr, 16 + rr, 17 + rr], fill=ROSA[1])
    return _icono(pintar)


def icono_balde():
    def pintar(d, im):
        for y in range(8, 20):                                      # el balde, un tronco de cono
            k = (y - 8) / 11
            x0, x1 = int(round(3 + k * 2)), int(round(16 - k * 2))
            R(d, x0, y, x1, y, METAL[2])
            R(d, x0, y, x0 + 1, y, METAL[3])
            R(d, x1 - 1, y, x1, y, METAL[1])
        R(d, 3, 11, 16, 11, METAL[1])
        d.ellipse([3, 5, 16, 10], fill=c("#9ccbdc"))                # la pintura
        R(d, 5, 6, 9, 6, c("#c9e6ee"))
        d.arc([2, 0, 17, 13], 185, 355, fill=METAL[1])              # la manija
        R(d, 14, 9, 15, 14, c("#9ccbdc"))                           # el chorreado
        R(d, 14, 15, 14, 15, c("#72aac4"))
        R(d, 19, 14, 19, 16, c("#9ccbdc"))                          # la gota
        R(d, 18, 16, 20, 18, c("#9ccbdc"))
        d.point((18, 16), fill=c("#c9e6ee"))
    return _icono(pintar)


def icono_goma():
    def pintar(d, im):
        for i in range(11):                                         # un bloque inclinado
            x, y = 4 + i, 14 - i
            for k in range(7):
                col = ROSA[2] if i >= 5 else c("#9ccbdc")
                if i == 5:
                    col = CREMA[2]
                if k == 0:
                    col = mezclar(col, CREMA[3], 0.5)
                if k == 6:
                    col = mezclar(col, TINTA, 0.25)
                d.point((x + k * 0.5 + (k // 2), y + (k + 1) // 2 + k // 2 * 0), fill=col)
                d.point((x + (k + 1) // 2, y + k // 2 + (k % 2) * 0), fill=col)
        R(d, 2, 20, 12, 20, c("#d8bd9c"))                           # lo borrado
    return _icono(pintar)


def icono_deshacer():
    def pintar(d, im):
        d.arc([5, 6, 18, 19], 200, 90, fill=ORO[2], width=3)
        d.arc([5, 6, 18, 19], 200, 300, fill=ORO[3], width=1)
        d.polygon([(1, 9), (9, 3), (9, 14)], fill=ORO[2])
        d.line([(2, 9), (8, 4)], fill=ORO[3])
        d.line([(3, 10), (8, 13)], fill=ORO[1])
    return _icono(pintar)


def icono_listo():
    def pintar(d, im):
        for i in range(6):                                          # el tilde
            x, y = 3 + i, 11 + i
            R(d, x, y - 2, x, y + 2, VERDE[1])
            d.point((x, y - 2), fill=VERDE[2])
            d.point((x, y + 2), fill=VERDE[0])
        for i in range(11):
            x, y = 9 + i, 16 - i
            R(d, x, y - 2, x, y + 2, VERDE[1])
            d.point((x, y - 2), fill=VERDE[2])
            d.point((x, y + 2), fill=VERDE[0])
        d.point((8, 18), fill=VERDE[0])
    return _icono(pintar)


CURSOR = [
    "..........mm",
    ".........mWw",
    "........mWwm",
    ".......mWwm.",
    "......mWwm..",
    ".....OgGm...",
    "....OgGO....",
    "...OrRO.....",
    "..OrRpO.....",
    ".OrRpO......",
    "OrrOO.......",
    ".OO.........",
]
CURSOR_PUNTA = (1, 10)


def cursor_pincel():
    pal = {".": NADA, "O": TINTA, "m": TINTA, "W": MADC[4], "w": MADC[1], "g": METAL[3], "G": METAL[1],
           "r": ROSA[1], "R": ROSA[2], "p": ROSA[0]}
    im = capa(12, 12)
    for y, f in enumerate(CURSOR):
        assert len(f) == 12
        for x, l in enumerate(f):
            im.putpixel((x, y), pal[l])
    return im


# ============================================================================= 4. el marco de la galería
MARCO_INTERIOR = (10, 12)


def marco_galeria():
    ix, iy = MARCO_INTERIOR
    w, h = 160 + ix * 2, 112 + iy + 10
    rnd = random.Random(21)
    img = capa(w, h)
    d = ImageDraw.Draw(img)
    y0 = iy - 10
    # el clavito y el piolín
    d.line([(w // 2, 0), (w // 2 - 16, y0)], fill=MADERA[2])
    d.line([(w // 2, 0), (w // 2 + 16, y0)], fill=MADERA[2])
    R(d, w // 2 - 1, 0, w // 2, 1, ORO[2])
    R(d, 0, y0, w - 1, h - 1, TINTA)
    R(d, 1, y0 + 1, w - 2, h - 2, MADC[2])
    R(d, 1, y0 + 1, w - 2, y0 + 2, MADC[4])
    R(d, 1, y0 + 1, 2, h - 2, MADC[4])
    R(d, 3, h - 3, w - 2, h - 2, MADC[0])
    R(d, w - 3, y0 + 3, w - 2, h - 2, MADC[0])
    for i in range(1, 9):
        for (x, y) in ((i, y0 + i), (w - 1 - i, y0 + i), (i, h - 1 - i), (w - 1 - i, h - 1 - i)):
            d.point((x, y), fill=MADC[1])
    for _ in range(50):
        if rnd.random() < 0.6:
            x, y = rnd.randint(10, w - 18), rnd.choice([y0 + 4, y0 + 5, h - 6, h - 5])
            R(d, x, y, x + rnd.randint(3, 8), y, MADC[1])
        else:
            y, x = rnd.randint(y0 + 10, h - 18), rnd.choice([4, 5, w - 6, w - 5])
            R(d, x, y, x, y + rnd.randint(3, 8), MADC[1])
    # filete dorado y canto interior
    R(d, ix - 3, iy - 3, ix + 162, iy + 114, ORO[1])
    R(d, ix - 3, iy - 3, ix + 162, iy - 3, ORO[3])
    R(d, ix - 3, iy - 3, ix - 3, iy + 114, ORO[3])
    R(d, ix - 2, iy - 2, ix + 161, iy + 113, MADC[0])
    R(d, ix - 1, iy - 1, ix + 160, iy + 112, TINTA)
    R(d, ix, iy, ix + 159, iy + 111, CREMA[2])                      # el interior: 160x112, crema
    return img


# ============================================================================= 5. el fondo del minijuego
def fondo_pintar():
    """El taller del pintor (ladrillo, vigas, pared amarilla con cuadros), desenfocado y oscurecido."""
    rnd = random.Random(1880)
    img = Image.new("RGB", (W, H), LADR[1][:3])
    d = ImageDraw.Draw(img)
    # pared de ladrillo
    for fila, y in enumerate(range(0, 200, 6)):
        des = (fila % 2) * 7
        for x in range(-des, W, 14):
            col = rnd.choice([LADR[1], LADR[1], LADR[2], LADR[2], LADR[0], LADR[3]])
            R(d, x, y, x + 12, y + 4, col[:3])
        R(d, 0, y + 5, W, y + 5, (201, 150, 116))
    # paño de pared amarilla a la izquierda
    R(d, 0, 30, 150, 200, (226, 178, 58))
    R(d, 150, 30, 158, 200, LADR[0][:3])
    # techo: tirantes oscuros
    R(d, 0, 0, W, 26, (52, 38, 34))
    for x in range(10, W, 46):
        R(d, x, 0, x + 12, 30, (34, 26, 24))
    R(d, 0, 26, W, 32, (70, 48, 38))
    # un arco de ladrillo
    d.arc([300, 20, 520, 330], 180, 300, fill=LADR[0][:3], width=10)
    # cuadros colgados
    cuadros = [(14, 44, 78, 110, (238, 224, 190)), (92, 40, 136, 100, (120, 150, 170)), (20, 122, 70, 170, (236, 216, 150)),
               (84, 112, 140, 176, (150, 120, 90)), (176, 60, 226, 120, (160, 184, 200)), (182, 130, 232, 176, (240, 226, 200)),
               (392, 70, 450, 150, (214, 190, 140))]
    for (x0, y0, x1, y1, col) in cuadros:
        R(d, x0, y0, x1, y1, (74, 47, 42))
        R(d, x0 + 3, y0 + 3, x1 - 3, y1 - 3, col)
        for _ in range(7):
            cx_, cy_ = rnd.randint(x0 + 6, x1 - 6), rnd.randint(y0 + 6, y1 - 6)
            cc = rnd.choice([(207, 74, 74), (242, 193, 78), (111, 154, 90), (74, 120, 184), (156, 91, 58), (255, 248, 232)])
            R(d, cx_ - 4, cy_ - 3, cx_ + 4, cy_ + 3, cc)
    # piso de madera
    R(d, 0, 200, W, H, (142, 92, 58))
    for y in range(200, H, 12):
        R(d, 0, y, W, y, (110, 68, 46))
    R(d, 0, 196, W, 201, (86, 54, 40))
    # luz cálida de una ventana, de la izquierda
    luz = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(luz).polygon([(0, 60), (200, 150), (260, 270), (0, 270)], fill=(70, 50, 20))
    img = Image.blend(img, Image.composite(Image.new("RGB", (W, H), (255, 220, 150)), img, luz.convert("L")), 0.6)
    img = img.filter(ImageFilter.GaussianBlur(3.2))
    a = np.array(img).astype(np.float32)
    # oscurecer y entibiar; viñeta suave
    yy, xx = np.mgrid[0:H, 0:W]
    vin = 1.0 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    a = a * np.array([0.50, 0.42, 0.42], np.float32) * vin[:, :, None] + np.array([18, 9, 10], np.float32)
    # pocos niveles por canal, para que no desentone con el pixel art
    a = np.round(a / 6) * 6
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ============================================================================= 6. los dibujos de Oco (le salen mal)
OW, OH = 160, 112
CRAY = {"cobre": "#c9642c", "piel": "#f6c9a0", "rojo": "#d8433e", "rosa": "#f08aa8", "negro": "#3a2e2e",
        "caramelo": "#c68442", "marron": "#8a5630", "verde": "#5c9a4a", "verde2": "#8ab85a", "celeste": "#4ab4d8",
        "azul": "#2c4a9a", "amarillo": "#f2c14e", "grana": "#c8303a"}
TRAZOS_LETRA = {
    "C": [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 5)]],
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "S": [[(4, 1), (2, 0), (0, 1.5), (2, 3), (4, 4.5), (2, 6), (0, 5)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)], [(1.5, 3), (4, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3.5), (4, 6)]],
    "I": [[(2, 0), (2, 6)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)]],
}


class Crayon:
    """Trazo torpe: líneas gordas que tiemblan, con huequitos, y rellenos garabateados que se salen."""

    def __init__(self, semilla):
        self.img = capa(OW, OH, LIENZO)
        self.rnd = random.Random(semilla)

    def _pt(self, x, y, col, g):
        for dy in range(g):
            for dx in range(g):
                xx, yy = int(round(x)) + dx, int(round(y)) + dy
                if 0 <= xx < OW and 0 <= yy < OH:
                    self.img.putpixel((xx, yy), col)

    def linea(self, pts, color, g=2, tiemblo=1.0, recto=False, falla=0.05):
        col = c(CRAY.get(color, color))
        if recto:
            cur = []
            for a, b in zip(pts, pts[1:]):
                cur += spline([a, b], 0.5)
        else:
            cur = spline(pts, 0.5)
        f1, f2 = self.rnd.uniform(0, 6), self.rnd.uniform(0, 6)
        ult = None
        for i, (x, y) in enumerate(cur):
            x += tiemblo * (math.sin(i * 0.11 + f1) * 0.7 + math.sin(i * 0.31 + f2) * 0.5)
            y += tiemblo * (math.cos(i * 0.13 + f2) * 0.7 + math.sin(i * 0.27 + f1) * 0.5)
            q = (int(round(x)), int(round(y)))
            if q == ult:
                continue
            ult = q
            if self.rnd.random() < falla:
                continue
            self._pt(q[0], q[1], col, g)

    def relleno(self, poligono, color, paso=3, g=2, sale=2, falla=0.07, recorte=None):
        col = c(CRAY.get(color, color))
        m = Image.new("1", (OW, OH), 0)
        ImageDraw.Draw(m).polygon(poligono, fill=1)
        m = np.array(m)
        if recorte is not None:
            m = m & recorte
        fase = self.rnd.uniform(0, 6)
        for y in range(0, OH, paso):
            xs = np.nonzero(m[y])[0]
            if not len(xs):
                continue
            cortes = np.nonzero(np.diff(xs) > 1)[0]
            ini = [xs[0]] + [xs[k + 1] for k in cortes]
            fin = [xs[k] for k in cortes] + [xs[-1]]
            for a, b in zip(ini, fin):
                a2, b2 = a - self.rnd.randint(0, sale), b + self.rnd.randint(-1, sale)
                for x in range(a2, b2 + 1):
                    if self.rnd.random() < falla:
                        continue
                    self._pt(x, y + round(math.sin(x * 0.35 + fase + y) * 0.8), col, g)

    def mascara(self, poligono):
        m = Image.new("1", (OW, OH), 0)
        ImageDraw.Draw(m).polygon(poligono, fill=1)
        return np.array(m)

    def circulo(self, cx, cy, rx, ry, color, g=2, vueltas=1.08, tiemblo=1.0, ini=0.0):
        n = 14
        pts = []
        for i in range(int(n * vueltas) + 1):
            a = ini + 2 * math.pi * i / n
            k = 1 + self.rnd.uniform(-0.07, 0.07) + 0.04 * i / n
            pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
        self.linea(pts, color, g, tiemblo)

    def corazon(self, cx, cy, s, color="rojo", lleno=True):
        pts = [(cx, cy + s), (cx - s, cy - s * 0.1), (cx - s * 0.75, cy - s * 0.9), (cx - s * 0.2, cy - s * 0.8), (cx, cy - s * 0.3),
               (cx + s * 0.3, cy - s * 0.95), (cx + s * 0.95, cy - s * 0.75), (cx + s * 0.9, cy), (cx + s * 0.1, cy + s * 1.05)]
        if lleno:
            self.relleno([(int(x), int(y)) for x, y in pts], color, paso=2, g=1, sale=1)
        self.linea(pts, color, 2, 0.5)

    def texto(self, txt, x, y, escala, color, g=2, sep=None):
        sep = sep or escala * 5.6
        for i, l in enumerate(txt):
            ox = x + i * sep + self.rnd.uniform(-1, 1)
            oy = y + self.rnd.uniform(-2.5, 2.5)
            e = escala * self.rnd.uniform(0.85, 1.15)
            inc = self.rnd.uniform(-0.18, 0.18)
            for tr in TRAZOS_LETRA[l]:
                pts = [(ox + px_ * e + py_ * e * inc, oy + py_ * e) for px_, py_ in tr]
                self.linea(pts, color, g, 0.5, recto=(l not in "CS"))


def oco_dibuja_rena():
    k = Crayon(41)
    # sol en la esquina, como en todo dibujo
    k.relleno([(0, 0), (20, 0), (16, 12), (6, 18), (0, 20)], "amarillo", paso=2)
    for (x0, y0, x1, y1) in ((24, 4, 36, 5), (22, 14, 33, 20), (14, 22, 19, 33), (3, 24, 4, 36)):
        k.linea([(x0, y0), (x1, y1)], "amarillo", 2, 0.5)
    # pastito
    k.linea([(0, 104), (30, 101), (70, 105), (110, 101), (159, 104)], "verde", 3, 1.2)
    for x in range(4, 158, 9):
        k.linea([(x, 104), (x + 2, 97 + (x % 4))], "verde2", 2, 0.4)
    hx, hy = 66, 38
    # el pelo: espagueti cobrizo larguísimo, de la coronilla al piso
    for i in range(15):
        s = -1 if i % 2 else 1
        j = i // 2
        x0 = hx + s * (2 + j * 2.2)
        xa = hx + s * (22 + j * 2.4)
        amp = 3 + (i % 3)
        pts = [(x0, hy - 21 + j * 0.6), (xa - s * 4, hy - 12), (xa + s * 2, hy + 6)]
        for n, yy in enumerate(range(hy + 18, 104 - (i * 5) % 9, 10)):
            pts.append((xa + s * (4 + j * 0.5) + amp * (1 if n % 2 else -1), yy))
        k.linea(pts, "cobre", 2, 0.9)
    # cuerpito: vestido triángulo, brazos y piernas de palito
    k.linea([(66, 60), (67, 66)], "negro", 2, 0.4)
    ves = [(66, 65), (50, 91), (84, 93)]
    k.relleno(ves, "rosa", paso=3)
    k.linea(ves + [(66, 65)], "negro", 2, 0.7, recto=True)
    k.linea([(60, 72), (48, 68), (39, 74)], "negro", 2, 0.7)
    k.linea([(73, 72), (88, 66), (97, 58)], "negro", 2, 0.7)
    for (a, b) in (((39, 74), (35, 71)), ((39, 74), (35, 76)), ((39, 74), (37, 79)), ((97, 58), (100, 54)), ((97, 58), (102, 58)),
                   ((97, 58), (100, 62))):
        k.linea([a, b], "negro", 1, 0.2)
    k.linea([(60, 92), (59, 103), (53, 104)], "negro", 2, 0.5)
    k.linea([(74, 93), (76, 103), (83, 103)], "negro", 2, 0.5)
    # la cabeza, redonda (más o menos), tapando el arranque del pelo
    d = ImageDraw.Draw(k.img)
    d.ellipse([hx - 19, hy - 19, hx + 19, hy + 20], fill=LIENZO)
    k.circulo(hx, hy, 20, 21, "negro", 2, vueltas=1.1, ini=-1.2)
    # flequillo espagueti
    for i in range(5):
        x = hx - 12 + i * 6
        k.linea([(hx + (i - 2) * 2, hy - 20), (x, hy - 14), (x + (i - 2), hy - 8)], "cobre", 2, 0.5)
    # ojitos de punto (uno más grande), cachetes, y la sonrisa enorme
    d.rectangle([hx - 9, hy - 5, hx - 7, hy - 3], fill=c(CRAY["negro"]))
    d.rectangle([hx + 7, hy - 6, hx + 10, hy - 3], fill=c(CRAY["negro"]))
    k.circulo(hx - 13, hy + 5, 2.5, 2, "rosa", 2, tiemblo=0.3)
    k.circulo(hx + 14, hy + 4, 2.5, 2, "rosa", 2, tiemblo=0.3)
    k.linea([(hx - 13, hy + 1), (hx - 9, hy + 11), (hx + 1, hy + 15), (hx + 10, hy + 10), (hx + 14, hy - 1)], "rojo", 2, 0.6)
    # corazón y el nombre, por las dudas
    k.corazon(118, 34, 9)
    k.corazon(147, 56, 4, lleno=False)
    k.texto("RENA", 98, 5, 1.9, "negro")
    return k.img


def oco_dibuja_kipper():
    k = Crayon(2012)
    d = ImageDraw.Draw(k.img)
    # el pasto
    k.relleno([(0, 90), (159, 88), (159, 111), (0, 111)], "verde2", paso=4, g=2)
    # la cola, parada, con la punta blanca
    k.linea([(34, 74), (24, 64), (20, 50), (23, 42)], "negro", 2, 0.8)
    k.linea([(38, 70), (30, 62), (27, 50), (25, 42)], "negro", 2, 0.8)
    k.relleno([(33, 72), (25, 62), (22, 52), (27, 52), (31, 62), (38, 70)], "marron", paso=2, g=1, sale=0)
    # el cuerpo: una papa acostada
    cuerpo = [(33, 82), (36, 64), (58, 55), (88, 58), (103, 70), (103, 90), (40, 92)]
    mc = k.mascara(cuerpo)
    k.relleno([(36, 64), (58, 55), (88, 58), (97, 66), (92, 76), (44, 78), (34, 74)], "negro", paso=3, recorte=mc)   # el lomo negro
    k.relleno([(34, 74), (44, 78), (62, 80), (58, 88), (36, 88)], "caramelo", paso=3, recorte=mc)                 # el anca caramelo
    k.linea(cuerpo + [(33, 82)], "negro", 2, 1.0)
    # pata de atrás
    k.linea([(44, 84), (40, 92), (52, 95), (60, 92)], "negro", 2, 0.6)
    # las patas de adelante, blancas, estiradas
    for (y0, x1) in ((80, 132), (87, 126)):
        d.polygon([(96, y0), (x1, y0 + 2), (x1 + 2, y0 + 8), (96, y0 + 8)], fill=LIENZO)
        k.linea([(96, y0), (x1 - 4, y0 + 1), (x1 + 2, y0 + 5), (x1 - 3, y0 + 9), (96, y0 + 8)], "negro", 2, 0.6)
        for dx in (-4, -1):
            k.linea([(x1 + dx, y0 + 5), (x1 + dx + 1, y0 + 8)], "negro", 1, 0.1)
    # la cabeza: grande, redonda, caramelo arriba y hocico blanco
    hx, hy = 116, 50
    d.ellipse([hx - 17, hy - 16, hx + 17, hy + 17], fill=LIENZO)
    mh = k.mascara([(hx + 18 * math.cos(a / 10), hy + 18 * math.sin(a / 10)) for a in range(63)])
    k.relleno([(hx - 18, hy - 18), (hx + 2, hy - 18), (hx + 1, hy + 2), (hx - 6, hy + 14), (hx - 18, hy + 10)], "caramelo", paso=4, recorte=mh, sale=0)
    k.relleno([(hx + 7, hy - 18), (hx + 18, hy - 18), (hx + 18, hy - 2), (hx + 8, hy - 3)], "caramelo", paso=4, recorte=mh, sale=0)
    k.circulo(hx, hy, 17, 17, "negro", 2, vueltas=1.07, ini=2.0)
    # hocico
    d.ellipse([hx + 4, hy + 1, hx + 27, hy + 17], fill=LIENZO)
    k.circulo(hx + 16, hy + 9, 11, 8, "negro", 2, vueltas=1.05, tiemblo=0.6, ini=3.3)
    k.relleno([(hx + 22, hy + 1), (hx + 29, hy + 2), (hx + 29, hy + 8), (hx + 23, hy + 8)], "negro", paso=2, g=2, sale=0)   # la trufa
    k.linea([(hx + 8, hy + 12), (hx + 14, hy + 15), (hx + 21, hy + 12)], "negro", 1, 0.3)                       # sonríe
    # los ojos: entrecerrados, contento
    k.linea([(hx - 4, hy - 6), (hx - 1, hy - 3), (hx + 3, hy - 6)], "negro", 2, 0.2)
    k.linea([(hx + 10, hy - 6), (hx + 13, hy - 3), (hx + 16, hy - 6)], "negro", 2, 0.2)
    # la oreja: larga y caída, marrón más oscuro
    oreja = [(hx - 18, hy - 11), (hx - 10, hy - 13), (hx - 9, hy + 4), (hx - 11, hy + 21), (hx - 17, hy + 27), (hx - 23, hy + 20), (hx - 22, hy)]
    d.polygon(oreja, fill=LIENZO)
    k.relleno(oreja, "marron", paso=2, g=1, sale=0)
    k.relleno(oreja, "caramelo", paso=4, g=1, sale=0)
    k.linea(oreja + [oreja[0]], "negro", 2, 0.7)
    # el juguete celeste en la boca
    k.linea([(hx + 15, hy + 15), (hx + 17, hy + 24), (hx + 14, hy + 33), (hx + 18, hy + 42)], "celeste", 3, 0.8)
    k.circulo(hx + 16, hy + 17, 2.5, 2.5, "celeste", 2, tiemblo=0.2)
    k.circulo(hx + 18, hy + 43, 3, 2.5, "celeste", 2, tiemblo=0.2)
    # pastitos por delante
    for x in range(3, 158, 7):
        y = 98 + (x * 7) % 9
        k.linea([(x, y + 6), (x + 1, y)], "verde", 2, 0.3)
        k.linea([(x + 3, y + 6), (x + 5, y + 1)], "verde", 1, 0.3)
    # el nombre y un corazón
    k.texto("KIPPER", 10, 10, 1.9, "negro")
    k.corazon(92, 24, 7)
    k.corazon(142, 22, 4, lleno=False)
    return k.img


def oco_dibuja_sanlorenzo():
    k = Crayon(1908)
    d = ImageDraw.Draw(k.img)
    escudo_ = [(44, 16), (62, 12), (80, 15), (99, 11), (117, 14), (119, 40), (116, 64), (104, 86), (83, 103), (60, 88), (47, 66), (43, 40)]
    m = k.mascara(escudo_)
    # franjas azulgrana, desparejas
    bordes = [43, 53, 65, 74, 86, 97, 108, 120]
    for i in range(7):
        col = "azul" if i % 2 == 0 else "grana"
        k.relleno([(bordes[i], 8), (bordes[i + 1] - 1, 8), (bordes[i + 1] + (i % 2), 106), (bordes[i] + (i % 3) - 1, 106)], col,
                  paso=2, g=2, sale=1, recorte=m, falla=0.10)
    k.linea(escudo_ + [escudo_[0], escudo_[1]], "negro", 2, 1.0)
    # la banda del medio con las letras, torcida
    banda = [(36, 44), (124, 37), (127, 58), (39, 66)]
    d.polygon(banda, fill=LIENZO)
    k.linea(banda + [banda[0]], "negro", 2, 0.8, recto=True)
    k.rnd = random.Random(5)
    for i, l in enumerate("CASLA"):
        ox, oy = 44 + i * 16.5, 48.5 - i * 1.3 + (2.5 if i % 2 else 0)
        e = 2.1 + (0.35 if i == 2 else 0) - (0.25 if i == 4 else 0)
        inc = (-0.2, 0.15, -0.05, 0.2, -0.15)[i]
        for tr in TRAZOS_LETRA[l]:
            pts = [(ox + px_ * e + py_ * e * inc, oy + py_ * e) for px_, py_ in tr]
            k.linea(pts, "azul" if i % 2 == 0 else "grana", 2, 0.4, recto=(l not in "CS"))
    # hinchada: rayitos y un corazón
    for (a, b) in (((30, 20), (22, 14)), ((26, 34), (16, 32)), ((132, 18), (140, 11)), ((136, 32), (146, 30))):
        k.linea([a, b], "amarillo", 2, 0.3)
    k.corazon(140, 84, 7, "grana")
    k.corazon(20, 86, 5, "azul", lleno=False)
    return k.img



# ============================================================================= preview
def preview(p, manchas):
    fondo = c("#fff1c1")
    m = 10
    fila1 = [p["dibujo_jesus"], p["trazos"].convert("RGBA"), p["carta_papa"], p["marco_galeria"]]
    w1 = sum(i.width for i in fila1) + m * (len(fila1) + 1)
    wtot = max(w1, W + m * 3 + 190)
    h1 = max(i.height for i in fila1)
    prev = capa(wtot, m * 4 + h1 + H + OH, fondo)
    x = m
    for i in fila1:
        prev.alpha_composite(i, (x, m))
        x += i.width + m
    # la pantalla del minijuego armada
    pant = p["fondo_pintar"].copy()
    pant.alpha_composite(p["atril_lienzo"], ATRIL_PANTALLA)
    pant.alpha_composite(p["paleta"], PALETA_ESQUINA)
    lx, ly = ATRIL_PANTALLA[0] + LIENZO_EN_ATRIL[0], ATRIL_PANTALLA[1] + LIENZO_EN_ATRIL[1]
    d = ImageDraw.Draw(pant)
    nombres = ["pincel_chico", "pincel_mediano", "pincel_grande", "balde", "goma", "deshacer", "listo"]
    for k, n in enumerate(nombres):
        bx, by = lx + 160 + 26, ly + 2 + k * 26
        R(d, bx, by, bx + 23, by + 23, TINTA)
        R(d, bx + 1, by + 1, bx + 22, by + 22, CREMA[2] if k != 1 else ORO[3])
        R(d, bx + 1, by + 21, bx + 22, by + 22, CREMA[1] if k != 1 else ORO[2])
        pant.alpha_composite(p[n], (bx + 1, by + 1))
    # una pintura de ejemplo, para ver el lienzo en uso
    for (x0, y0, x1, y1, col) in ((0, 0, 159, 70, "#9ccbdc"), (0, 71, 159, 111, "#a8c483"), (112, 12, 132, 32, "#f7e08a"),
                                   (40, 50, 80, 90, "#f09ab0"), (52, 34, 68, 50, "#cf4a4a")):
        R(d, lx + x0, ly + y0, lx + x1, ly + y1, c(col))
    pant.alpha_composite(p["cursor_pincel"], (lx + 90 - CURSOR_PUNTA[0], ly + 60 - CURSOR_PUNTA[1]))
    prev.alpha_composite(pant, (m, m * 2 + h1))
    # íconos sueltos x3 y la paleta
    x = W + m * 2
    y = m * 2 + h1
    for k, n in enumerate(nombres + ["cursor_pincel"]):
        ic = p[n]
        prev.alpha_composite(ic.resize((ic.width * 2, ic.height * 2), Image.NEAREST), (x + (k % 4) * 48, y + (k // 4) * 48))
    prev.alpha_composite(p["paleta"], (x, y + 100))
    for k, n in enumerate(("oco_dibuja_rena", "oco_dibuja_kipper", "oco_dibuja_sanlorenzo")):
        prev.alpha_composite(p[n], (m + k * (OW + m), m * 3 + h1 + H))
    return prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST)


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    p = {}
    dib, trazos, papel, fases = dibujar_jesus()
    p["dibujo_jesus"], p["trazos"] = dib, trazos
    dib.save(SALIDA / "dibujo_jesus.png")
    trazos.save(SALIDA / "dibujo_jesus_trazos.png")
    papel.save(SALIDA / "dibujo_jesus_papel.png")
    p["carta_papa"] = carta_papa()
    p["atril_lienzo"] = atril_lienzo()
    p["paleta"], manchas = paleta()
    for i, n in enumerate(("pincel_chico", "pincel_mediano", "pincel_grande")):
        p[n] = icono_pincel(i)
    p["balde"], p["goma"], p["deshacer"], p["listo"] = icono_balde(), icono_goma(), icono_deshacer(), icono_listo()
    p["cursor_pincel"] = cursor_pincel()
    p["fondo_pintar"] = fondo_pintar()
    p["oco_dibuja_rena"], p["oco_dibuja_kipper"] = oco_dibuja_rena(), oco_dibuja_kipper()
    p["oco_dibuja_sanlorenzo"] = oco_dibuja_sanlorenzo()
    for n in ("carta_papa", "atril_lienzo", "paleta", "pincel_chico", "pincel_mediano", "pincel_grande", "balde", "goma",
              "deshacer", "listo", "cursor_pincel", "fondo_pintar", "oco_dibuja_rena", "oco_dibuja_kipper", "oco_dibuja_sanlorenzo"):
        p[n].save(SALIDA / f"{n}.png")
    p["marco_galeria"] = marco_galeria()
    p["marco_galeria"].save(CUARTO / "marco_galeria.png")

    lienzo_pant = [ATRIL_PANTALLA[0] + LIENZO_EN_ATRIL[0], ATRIL_PANTALLA[1] + LIENZO_EN_ATRIL[1]]
    datos = {
        "atril_pantalla": list(ATRIL_PANTALLA),
        "lienzo_pantalla": lienzo_pant,
        "lienzo_en_atril": list(LIENZO_EN_ATRIL),
        "lienzo_tam": [160, 112],
        "lienzo_color": BLANCO,
        "paleta_esquina": list(PALETA_ESQUINA),
        "paleta_pantalla": [[PALETA_ESQUINA[0] + x, PALETA_ESQUINA[1] + y, hx] for (x, y, hx, _) in manchas],
        "paleta_en_imagen": [[x, y, hx, n] for (x, y, hx, n) in manchas],
        "paleta_radio": 6,
        "atril_cuarto": list(ATRIL_CUARTO),
        "marco_galeria_interior": list(MARCO_INTERIOR),
        "marco_galeria_tam": list(p["marco_galeria"].size),
        "cursor_punta": list(CURSOR_PUNTA),
        "oco_dibujos": ["oco_dibuja_rena.png", "oco_dibuja_kipper.png", "oco_dibuja_sanlorenzo.png"],
        "dibujo_jesus_fases": fases,
        "tamanos": {n: list(p[n].size) for n in p if n != "trazos"},
    }
    (SALIDA / "objetos.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    preview(p, manchas).save(SALIDA / "preview_objetos.png")

    print("Listo:", SALIDA)
    for n, im in p.items():
        print(f"  {n:16s} {im.width}x{im.height}")
    print("lienzo dentro de atril_lienzo.png:", LIENZO_EN_ATRIL, " en pantalla:", lienzo_pant)
    print("interior de marco_galeria.png:", MARCO_INTERIOR, p["marco_galeria"].size)
    print("fases del dibujo (gris en el que EMPIEZA cada una):", fases)
    print("manchas de la paleta (x, y en paleta.png):")
    for (x, y, hx, n) in manchas:
        print(f"  {n:13s} ({x:3d}, {y:3d})  {hx}")


if __name__ == "__main__":
    main()
