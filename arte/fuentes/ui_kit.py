#!/usr/bin/env python3
"""Kit de interfaz en pixel art (paleta cálida de la guía de estilo).

Regenera todo con:  python3 arte/fuentes/ui_kit.py

Salidas (en arte/ui/). Las piezas "9-patch" se usan con StyleBoxTexture; los
márgenes de textura de cada una están en la tabla MARGENES de más abajo y el
script los imprime al terminar (izquierda, arriba, derecha, abajo).

  panel.png               panel general: papel crema con marco de madera y clavitos dorados
  panel_chico.png         lo mismo pero finito, para carteles chicos del HUD (contador, avisos)
  caja_dialogo.png        papel de carta con borde amarillo, línea rosa y un jazmín en la
                          esquina de arriba a la derecha (el jazmín sobresale 4 px: ver MARGENES)
  caja_dialogo_lisa.png   la misma caja sin el jazmín
  jazmin.png              el jazmín suelto (13x13), por si se quiere poner en otro lado
  placa_nombre.png        plaquita del nombre de quien habla
  boton_normal.png / boton_hover.png / boton_apretado.png / boton_deshabilitado.png
  cartel_objetivo.png     cinta amarilla con las puntas dobladas
  burbuja.png             globo de diálogo / tooltip
  burbuja_pico.png        el piquito del globo (9x5, apunta para abajo)
  barra_fondo.png / barra_relleno.png    barra de progreso (la "química")
  icono_*.png             íconos de 16x16 (icono_flecha.png es una hoja de 2 cuadros, 32x16)
  iconos.png              todos los íconos en una hoja, en el orden de ICONOS
  preview_ui.png          pantalla de ejemplo sobre el cuarto, a 1x y a 3x
  preview_piezas.png      todas las piezas sueltas ampliadas x4

Técnica: igual que los personajes. Los íconos se pintan sin contorno en grillas
de letras y `contornear()` les agrega 1 px de marrón #4a2f2a. Nada de
antialiasing ni de grises: las sombras son marrones, doradas o rosas.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "ui"
FONDO_CUARTO = RAIZ / "escenarios" / "cuarto" / "cuarto_fondo.png"
RETRATO_RENA = RAIZ / "retratos" / "rena" / "neutral.png"
ANCHO, ALTO = 480, 270


def hexa(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# --- Paleta (la de la guía de estilo) -----------------------------------------
NADA = (0, 0, 0, 0)
TINTA = hexa("#4a2f2a")          # contorno
MADERA_OSC = hexa("#6b3e2e")
MADERA_SOMBRA = hexa("#9c5b3a")
MADERA = hexa("#c98552")
MADERA_LUZ = hexa("#e8b07a")
ORO = hexa("#f2c14e")
AMARILLO = hexa("#f7d97e")
AMARILLO_LUZ = hexa("#fff1c1")
CREMA = hexa("#fff8e8")
CREMA_SOMBRA = hexa("#f3e6cf")
BORDO = hexa("#a8434a")
ROSA = hexa("#e07a7a")
ROSA_LUZ = hexa("#f4b6b0")
VERDE_OSC = hexa("#3f6b4a")
VERDE = hexa("#6f9a5a")
VERDE_LUZ = hexa("#a8c483")
TEXTO = hexa("#4a2f2a")

# Letras de las grillas de los íconos. La "o" es tinta suelta: se pinta DESPUÉS
# de contornear, así no engorda (para las onditas del parlante).
LETRAS = {
    ".": NADA, "O": TINTA, "m": MADERA_OSC, "M": MADERA_SOMBRA, "w": MADERA, "W": MADERA_LUZ,
    "y": ORO, "Y": AMARILLO, "L": AMARILLO_LUZ, "c": CREMA, "C": CREMA_SOMBRA,
    "r": BORDO, "R": ROSA, "P": ROSA_LUZ, "g": VERDE_OSC, "G": VERDE, "H": VERDE_LUZ,
}


# --- Herramientas -------------------------------------------------------------
def contornear(img, color=TINTA):
    """Agrega 1 px de contorno por fuera de la silueta (vecinos en cruz)."""
    w, alto = img.size
    src = img.load()
    out = img.copy()
    px = out.load()
    for y in range(alto):
        for x in range(w):
            if src[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < alto and src[nx, ny][3]:
                    px[x, y] = color
                    break
    return out


def grilla(filas, con_contorno=True):
    """Arma una imagen a partir de una grilla de letras (una letra = un píxel)."""
    ancho = len(filas[0])
    for i, f in enumerate(filas):
        assert len(f) == ancho, "fila %d mide %d y no %d: %r" % (i, len(f), ancho, f)
    img = Image.new("RGBA", (ancho, len(filas)), NADA)
    px = img.load()
    sueltos = []
    for y, f in enumerate(filas):
        for x, letra in enumerate(f):
            if letra == "o":
                sueltos.append((x, y))
            elif letra != ".":
                px[x, y] = LETRAS[letra]
    if con_contorno:
        img = contornear(img)
        px = img.load()
    for x, y in sueltos:
        px[x, y] = TINTA
    return img


# Cuánto se "come" cada fila de la esquina según el radio (esquinas en pixel).
ESQUINAS = {0: [], 1: [1], 2: [2, 1], 3: [3, 2, 1], 4: [4, 2, 1, 1]}


def redondeado(img, caja, radio, color):
    """Rectángulo relleno con esquinas de pixel art. `caja` = (x0, y0, x1, y1) inclusivo."""
    x0, y0, x1, y1 = caja
    px = img.load()
    come = ESQUINAS[radio]
    for y in range(y0, y1 + 1):
        i = min(y - y0, y1 - y)
        c = come[i] if i < len(come) else 0
        for x in range(x0 + c, x1 - c + 1):
            px[x, y] = color


def linea_h(img, x0, x1, y, color):
    px = img.load()
    for x in range(x0, x1 + 1):
        px[x, y] = color


def linea_v(img, x, y0, y1, color):
    px = img.load()
    for y in range(y0, y1 + 1):
        px[x, y] = color


def nueva(w, h):
    return Image.new("RGBA", (w, h), NADA)


def estirar(img, margenes, w, h):
    """Dibuja una pieza 9-patch a un tamaño dado, como hace StyleBoxTexture (estirando)."""
    izq, arr, der, aba = margenes
    tw, th = img.size
    w = max(w, izq + der)
    h = max(h, arr + aba)
    out = nueva(w, h)
    xs = [(0, izq, 0, izq), (izq, tw - der, izq, w - der), (tw - der, tw, w - der, w)]
    ys = [(0, arr, 0, arr), (arr, th - aba, arr, h - aba), (th - aba, th, h - aba, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            if sx1 <= sx0 or sy1 <= sy0 or dx1 <= dx0 or dy1 <= dy0:
                continue
            parte = img.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST)
            out.paste(parte, (dx0, dy0))
    return out


# --- Piezas 9-patch -----------------------------------------------------------
def panel():
    """Papel crema con marco de madera de 2 px, filete oscuro y un clavito dorado por esquina."""
    w = h = 24
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 2, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 1, MADERA)
    # Luz de arriba a la izquierda sobre la madera, sombra abajo a la derecha.
    linea_h(img, 2, w - 3, 1, MADERA_LUZ)
    linea_v(img, 1, 2, h - 3, MADERA_LUZ)
    linea_h(img, 2, w - 3, h - 2, MADERA_SOMBRA)
    linea_v(img, w - 2, 2, h - 3, MADERA_SOMBRA)
    redondeado(img, (3, 3, w - 4, h - 4), 1, MADERA_OSC)
    redondeado(img, (4, 4, w - 5, h - 5), 0, CREMA)
    # El marco le hace sombra al papel (arriba y a la izquierda).
    linea_h(img, 4, w - 5, 4, CREMA_SOMBRA)
    linea_v(img, 4, 4, h - 5, CREMA_SOMBRA)
    px = img.load()
    for x, y in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)):
        px[x, y] = AMARILLO
    return img


def panel_chico():
    """Versión finita: contorno, 1 px de madera y papel. Para el contador y los avisos."""
    w = h = 16
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 2, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 1, MADERA)
    linea_h(img, 2, w - 3, 1, MADERA_LUZ)
    linea_v(img, 1, 2, h - 3, MADERA_LUZ)
    redondeado(img, (2, 2, w - 3, h - 3), 1, CREMA)
    linea_h(img, 3, w - 4, h - 3, CREMA_SOMBRA)
    return img


JAZMIN = [
    ".............",
    "......c......",
    ".....ccC.....",
    ".....ccC.....",
    "..cc.cc.ccC..",
    ".ccccyYcccC..",
    "..CccYyccC...",
    "...ccyccC....",
    "..ccc.ccc....",
    "..ccC..ccC...",
    "..cC....cC...",
    ".............",
    ".............",
]

HOJITAS = [
    ".........",
    "..GG.....",
    ".GHGG....",
    ".GGHGG...",
    "..GGGg...",
    "...Ggg...",
    ".........",
]


def jazmin():
    return grilla(JAZMIN)


def caja_dialogo(con_flor=True):
    """Papel de carta: borde amarillo de 2 px y una línea rosa adentro, como la alfombra del cuarto.

    Con flor, la textura tiene 4 px de aire arriba y a la derecha para que el jazmín
    se asome por fuera del borde (en Godot: expand_margin_top = expand_margin_right = 4).
    """
    w, h = 48, 32
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 3, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 2, ORO)
    linea_h(img, 3, w - 4, 1, AMARILLO)
    linea_v(img, 1, 3, h - 4, AMARILLO)
    px = img.load()
    px[2, 2] = AMARILLO
    redondeado(img, (3, 3, w - 4, h - 4), 1, CREMA)
    # Línea rosa de papel de carta, a 2 px del borde del papel, con las esquinas abiertas.
    linea_h(img, 6, w - 7, 5, ROSA_LUZ)
    linea_h(img, 6, w - 7, h - 6, ROSA_LUZ)
    linea_v(img, 5, 6, h - 7, ROSA_LUZ)
    linea_v(img, w - 6, 6, h - 7, ROSA_LUZ)
    if not con_flor:
        return img
    aire = 4
    out = nueva(w + aire, h + aire)
    out.paste(img, (0, aire))
    hojas = grilla(HOJITAS)
    flor = jazmin()
    # La flor queda montada sobre la esquina de arriba a la derecha.
    fx, fy = w + aire - 13, 0
    out.alpha_composite(hojas, (fx - 6, fy + 5))
    out.alpha_composite(hojas.transpose(Image.ROTATE_270), (fx + 4, fy + 9))
    out.alpha_composite(flor, (fx, fy))
    return out


def placa_nombre():
    """Plaquita amarilla clara: el nombre va en el color de cada personaje y se tiene que leer."""
    w, h = 24, 14
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 2, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 1, AMARILLO_LUZ)
    linea_h(img, 2, w - 3, 1, CREMA)
    linea_h(img, 2, w - 3, h - 2, AMARILLO)
    return img


def boton(estado, tono="amarillo"):
    """Botón con "labio" de 2 px abajo. El apretado baja 2 px y pierde el labio.
    tono "rosa": el botón especial (la ayuda, "Que lo haga Oco", la opción elegida)."""
    w = h = 16
    img = nueva(w, h)
    if estado == "apretado":
        fondo, sombra, luz = (ORO, MADERA, AMARILLO) if tono == "amarillo" else (ROSA, BORDO, ROSA_LUZ)
        redondeado(img, (0, 2, w - 1, h - 1), 2, TINTA)
        redondeado(img, (1, 3, w - 2, h - 2), 1, fondo)
        linea_h(img, 2, w - 3, 3, sombra)          # sombra de adentro: está hundido
        linea_h(img, 2, w - 3, h - 2, luz)
        return img
    borde, cara, luz, base, labio = {
        ("amarillo", "normal"): (TINTA, AMARILLO, AMARILLO_LUZ, ORO, MADERA),
        ("amarillo", "hover"): (TINTA, AMARILLO_LUZ, CREMA, AMARILLO, ROSA),
        ("amarillo", "deshabilitado"): (MADERA_SOMBRA, CREMA_SOMBRA, CREMA_SOMBRA, CREMA_SOMBRA, MADERA_LUZ),
        ("rosa", "normal"): (TINTA, ROSA_LUZ, CREMA, ROSA, BORDO),
        ("rosa", "hover"): (TINTA, CREMA, CREMA, ROSA_LUZ, BORDO),
    }[(tono, estado)]
    redondeado(img, (0, 0, w - 1, h - 1), 2, borde)
    redondeado(img, (1, 1, w - 2, h - 2), 1, labio)
    redondeado(img, (1, 1, w - 2, h - 4), 1, cara)
    linea_h(img, 2, w - 3, 1, luz)
    linea_h(img, 2, w - 3, h - 4, base)
    px = img.load()
    px[1, h - 4] = labio
    px[w - 2, h - 4] = labio
    return img


def cartel_objetivo():
    """Cinta amarilla: la banda adelante y dos colas más oscuras, 3 px más abajo, con muesca."""
    w, h = 44, 19
    banda_x0, banda_x1 = 7, w - 8
    cola = nueva(w, h)
    px = cola.load()
    for y in range(4, h - 1):
        hondo = min(y - 4, (h - 2) - y) // 2          # la muesca en V de la punta
        for x in range(1 + hondo, 11):
            px[x, y] = ORO
            px[w - 1 - x, y] = ORO
    linea_h(cola, 1, 10, h - 2, MADERA)
    linea_h(cola, w - 11, w - 2, h - 2, MADERA)
    # El doblez: lo que se ve de la cola por debajo de la banda, en sombra.
    for y in range(16, h - 1):
        for x in range(banda_x0, 11):
            px[x, y] = MADERA_SOMBRA
            px[w - 1 - x, y] = MADERA_SOMBRA
    cola = contornear(cola)
    banda = nueva(w, h)
    redondeado(banda, (banda_x0, 1, banda_x1, 14), 0, AMARILLO)
    linea_h(banda, banda_x0, banda_x1, 1, AMARILLO_LUZ)
    linea_h(banda, banda_x0, banda_x1, 14, ORO)
    banda = contornear(banda)
    cola.alpha_composite(banda)
    return cola


def burbuja():
    w = h = 16
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 3, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 2, CREMA)
    return img


def burbuja_pico():
    """La primera fila tapa el contorno de abajo de la burbuja (se pone 1 px encimado)."""
    return grilla([
        "OcccccccO",
        ".OcccccO.",
        "..OcccO..",
        "...OcO...",
        "....O....",
    ], con_contorno=False)


def barra_fondo():
    w, h = 12, 8
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 1, TINTA)
    redondeado(img, (1, 1, w - 2, h - 2), 0, CREMA_SOMBRA)
    linea_h(img, 1, w - 2, 1, MADERA_LUZ)              # sombra de la canaleta
    return img


def barra_relleno():
    """Va adentro del fondo, 1 px más chica por lado (6 px de alto para una barra de 8)."""
    w, h = 6, 6
    img = nueva(w, h)
    redondeado(img, (0, 0, w - 1, h - 1), 0, ROSA)
    linea_h(img, 0, w - 1, 0, ROSA_LUZ)
    linea_h(img, 0, w - 1, h - 1, BORDO)
    linea_v(img, w - 1, 0, h - 1, BORDO)                # el borde donde termina el relleno
    return img


# Márgenes de TEXTURA (izquierda, arriba, derecha, abajo) para StyleBoxTexture.
MARGENES = {
    "panel": (6, 6, 6, 6),
    "panel_chico": (4, 4, 4, 4),
    "caja_dialogo": (8, 19, 20, 8),        # + expand_margin arriba 4 y derecha 4
    "caja_dialogo_lisa": (8, 8, 8, 8),
    "placa_nombre": (4, 4, 4, 4),
    "boton_normal": (4, 4, 4, 6),
    "boton_hover": (4, 4, 4, 6),
    "boton_apretado": (4, 6, 4, 4),
    "boton_deshabilitado": (4, 4, 4, 6),
    "boton_rosa_normal": (4, 4, 4, 6),
    "boton_rosa_hover": (4, 4, 4, 6),
    "boton_rosa_apretado": (4, 6, 4, 4),
    "cartel_objetivo": (13, 7, 13, 7),
    "burbuja": (5, 5, 5, 5),
    "barra_fondo": (3, 3, 3, 3),
    "barra_relleno": (1, 2, 2, 2),
}


# --- Íconos 16x16 (grillas sin contorno) --------------------------------------
ICONOS = {
    "pausa": [
        "................",
        "................",
        "................",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....LYy..LYy....",
        "....Yyy..Yyy....",
        "................",
        "................",
        "................",
    ],
    "olfato": [   # huellita de Duna
        "................",
        "................",
        ".....Ww..Ww.....",
        ".....ww..ww.....",
        "................",
        "..Ww........Ww..",
        "..ww..WWww..ww..",
        ".....Wwwwww.....",
        "....Wwwwwwww....",
        "....wwwwwwwM....",
        "....wwwwwwMM....",
        ".....wwMMMM.....",
        "................",
        "................",
        "................",
        "................",
    ],
    "sonido": [
        "................",
        "................",
        "................",
        "........Y.......",
        ".......YY.......",
        "......LYY...o...",
        "...LLLYYY....o..",
        "...LYYYYY..o.o..",
        "...YYYYYy..o.o..",
        "...yyyYYy....o..",
        "......yYy...o...",
        ".......yy.......",
        "........y.......",
        "................",
        "................",
        "................",
    ],
    "musica": [
        "................",
        "................",
        "................",
        "......PRRRRRR...",
        "......R.....R...",
        "......R.....R...",
        "......R.....R...",
        "......R.....R...",
        "......R.....R...",
        "....PRR...PRR...",
        "....RRr...RRr...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "corazon": [
        "................",
        "................",
        "................",
        "................",
        "....PRR..RRR....",
        "...PPRRRRRRRR...",
        "...PRRRRRRRRR...",
        "...RRRRRRRRRr...",
        "....RRRRRRRr....",
        ".....RRRRRr.....",
        "......RRRr......",
        ".......Rr.......",
        "................",
        "................",
        "................",
        "................",
    ],
    "estrella": [
        "................",
        "................",
        ".......LY.......",
        ".......LY.......",
        "......LYYy......",
        "......LYYy......",
        "..LLLLYYYYYYyy..",
        "...LYYYYYYYYy...",
        "....YYYYYYYy....",
        "....YYYYYYYy....",
        "....YYYYYYYy....",
        "...YYYy..yYYy...",
        "...Yy......yy...",
        "................",
        "................",
        "................",
    ],
    "sobre": [
        "................",
        "................",
        "................",
        "................",
        "..cccccccccccc..",
        "..McccccccccMc..",
        "..cMcccccccMcc..",
        "..ccMcccccMccc..",
        "..cccMcRRMcccc..",
        "..ccccMRrccccC..",
        "..cccccccccccC..",
        "..CCCCCCCCCCCC..",
        "................",
        "................",
        "................",
        "................",
    ],
    "vela": [
        "................",
        ".......y........",
        ".......Yy.......",
        "......yYLy......",
        "......yLLy......",
        ".......yy.......",
        ".......O........",
        "......cccC......",
        "......cccC......",
        "......PPPR......",
        "......cccC......",
        "......cccC......",
        "......cccC......",
        "....yYYYYYYy....",
        "................",
        "................",
    ],
}

FLECHA = [
    "................",
    "................",
    "................",
    "................",
    "...PRRRRRRRr....",
    "....PRRRRRr.....",
    ".....RRRRr......",
    "......RRr.......",
    ".......r........",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]


def flecha():
    """Hoja de 2 cuadros (32x16): en el segundo la flecha baja 2 px, para que rebote."""
    a = grilla(FLECHA)
    b = grilla(FLECHA[-2:] + FLECHA[:-2])
    hoja = nueva(32, 16)
    hoja.paste(a, (0, 0))
    hoja.paste(b, (16, 0))
    return hoja


# --- Previews -----------------------------------------------------------------
def fuente(tam):
    for ruta in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, tam)
    return ImageFont.load_default()


def escribir(img, pos, texto, color=TEXTO, tam=9):
    d = ImageDraw.Draw(img)
    d.fontmode = "1"                                   # sin antialiasing
    d.text(pos, texto, fill=color, font=fuente(tam))


def ancho_texto(texto, tam=9):
    return int(fuente(tam).getlength(texto))


def poner(img, pieza, pos):
    img.alpha_composite(pieza, pos)


def preview_pantalla(p):
    """`p` = diccionario con todas las piezas. Devuelve la pantalla de 480x270."""
    if FONDO_CUARTO.exists():
        img = Image.open(FONDO_CUARTO).convert("RGBA")
    else:
        img = Image.new("RGBA", (ANCHO, ALTO), AMARILLO_LUZ)

    # Contador y barra de química (arriba a la izquierda, como en hud.gd y facu.gd).
    poner(img, estirar(p["panel_chico"], MARGENES["panel_chico"], 80, 20), (6, 6))
    poner(img, p["icono_estrella"], (8, 8))
    escribir(img, (25, 10), "RIFAS 3/10", hexa("#6b3e2e"))
    poner(img, estirar(p["panel_chico"], MARGENES["panel_chico"], 124, 18), (6, 30))
    poner(img, p["icono_corazon"], (8, 31))
    escribir(img, (25, 34), "QUÍMICA", BORDO, 8)
    poner(img, estirar(p["barra_fondo"], MARGENES["barra_fondo"], 64, 8), (61, 35))
    poner(img, estirar(p["barra_relleno"], MARGENES["barra_relleno"], 40, 6), (62, 36))

    # Cartel de objetivo, centrado arriba.
    texto = "Buscá la carta en el buzón"
    w = ancho_texto(texto, 8) + 26
    poner(img, estirar(p["cartel_objetivo"], MARGENES["cartel_objetivo"], w, 19), (240 - w // 2, 5))
    escribir(img, (240 - w // 2 + 13, 8), texto, TEXTO, 8)

    # Botones de íconos arriba a la derecha: música (hover), sonido (apretado), pausa (normal).
    for i, (estado, icono) in enumerate((("hover", "musica"), ("apretado", "sonido"), ("normal", "pausa"))):
        x = 474 - 22 * (3 - i) - 2 * (2 - i)
        poner(img, estirar(p["boton_" + estado], MARGENES["boton_" + estado], 22, 22), (x, 6))
        poner(img, p["icono_" + icono], (x + 3, 6 + (4 if estado == "apretado" else 2)))

    # Panel general con marco de madera (un menú de ejemplo).
    poner(img, estirar(p["panel"], MARGENES["panel"], 104, 74), (368, 62))
    escribir(img, (377, 69), "Para vos, Rena", hexa("#6b3e2e"))
    for i, icono in enumerate(("sobre", "vela", "corazon", "estrella")):
        poner(img, p["icono_" + icono], (378 + 22 * i, 84))
    poner(img, estirar(p["boton_deshabilitado"], MARGENES["boton_deshabilitado"], 86, 19), (377, 107))
    escribir(img, (383, 110), "Todavía no...", MADERA_SOMBRA)

    # Burbuja sobre Duna (más o menos donde está en la alfombra).
    texto = "¡Guau!"
    w = ancho_texto(texto) + 12
    bx, by = 208, 150
    poner(img, estirar(p["burbuja"], MARGENES["burbuja"], w, 18), (bx, by))
    poner(img, p["burbuja_pico"], (bx + w // 2 - 4, by + 17))
    escribir(img, (bx + 6, by + 3), texto)

    # Botón del olfato, abajo a la derecha (acá arriba de la caja, para que se vea).
    texto = "Olfato de Duna"
    w = ancho_texto(texto, 8) + 30
    poner(img, estirar(p["boton_normal"], MARGENES["boton_normal"], w, 22), (474 - w, 150))
    poner(img, p["icono_olfato"], (474 - w + 3, 152))
    escribir(img, (474 - w + 21, 155), texto, TEXTO, 8)

    # Caja de diálogo con retrato, placa del nombre, dos opciones y la flecha.
    cx, cy, cw, ch = 10, 184, 460, 80
    if RETRATO_RENA.exists():
        retrato = Image.open(RETRATO_RENA).convert("RGBA").resize((112, 112), Image.LANCZOS)
        poner(img, retrato, (16, cy + 30 - 112))
    caja = estirar(p["caja_dialogo"], MARGENES["caja_dialogo"], cw + 4, ch + 4)
    poner(img, caja, (cx, cy - 4))
    texto = "Rena"
    w = ancho_texto(texto) + 14
    poner(img, estirar(p["placa_nombre"], MARGENES["placa_nombre"], w, 15), (132, cy - 12))
    escribir(img, (139, cy - 10), texto, hexa("#c84878"))
    escribir(img, (cx + 10, cy + 8), "Mirá, Duna... ¡llegó una carta! ¿La abrimos ahora o esperamos")
    escribir(img, (cx + 10, cy + 20), "a que vuelva Oco?")
    poner(img, p["icono_flecha"].crop((0, 0, 16, 16)), (cx + cw - 26, cy + 14))
    for i, (estado, texto) in enumerate((("hover", "1. La abrimos ya"), ("normal", "2. Esperamos a Oco"))):
        y = cy + 35 + i * 20
        poner(img, estirar(p["boton_" + estado], MARGENES["boton_" + estado], cw - 20, 18), (cx + 10, y))
        escribir(img, (cx + 16, y + 2), texto, BORDO if estado == "hover" else TEXTO)
    return img


def ampliar(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def preview_ui(p):
    pantalla = preview_pantalla(p)
    m = 8
    hoja = Image.new("RGBA", (ANCHO * 3 + 2 * m, ALTO * 4 + 3 * m), AMARILLO_LUZ)
    hoja.paste(pantalla, (m, m))
    # Al lado de la pantalla a 1x: los íconos a 1x sobre crema y sobre madera.
    x = m + ANCHO + 16
    escribir(hoja, (x, m), "Íconos a 1x", hexa("#6b3e2e"), 11)
    ImageDraw.Draw(hoja).rectangle((x, m + 44, x + 16 * 11, m + 44 + 19), fill=MADERA)
    ImageDraw.Draw(hoja).rectangle((x, m + 68, x + 16 * 11, m + 68 + 19), fill=hexa("#2f3557"))
    for i, nombre in enumerate(list(ICONOS) + ["flecha"]):
        ic = p["icono_" + nombre].crop((0, 0, 16, 16))
        for y in (m + 22, m + 46, m + 70):
            poner(hoja, ic, (x + 2 + i * 17, y))
    hoja.paste(ampliar(pantalla, 3), (m, ALTO + 2 * m))
    return hoja


def preview_piezas(p):
    k = 4
    nombres = [n for n in p if not n.startswith("preview") and n != "iconos"]
    hoja = Image.new("RGBA", (1000, 560), AMARILLO_LUZ)
    x, y, alto_fila = 8, 8, 0
    for n in nombres:
        pieza = ampliar(p[n], k)
        if x + pieza.width + 8 > hoja.width:
            x, y, alto_fila = 8, y + alto_fila + 22, 0
        hoja.alpha_composite(pieza, (x, y))
        escribir(hoja, (x, y + pieza.height + 2), n.replace("icono_", ""), hexa("#6b3e2e"), 10)
        x += max(pieza.width, ancho_texto(n.replace("icono_", ""), 10)) + 12
        alto_fila = max(alto_fila, pieza.height)
    return hoja.crop((0, 0, hoja.width, y + alto_fila + 24))


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    p = {
        "panel": panel(),
        "panel_chico": panel_chico(),
        "caja_dialogo": caja_dialogo(True),
        "caja_dialogo_lisa": caja_dialogo(False),
        "jazmin": jazmin(),
        "placa_nombre": placa_nombre(),
        "boton_normal": boton("normal"),
        "boton_hover": boton("hover"),
        "boton_apretado": boton("apretado"),
        "boton_deshabilitado": boton("deshabilitado"),
        "boton_rosa_normal": boton("normal", "rosa"),
        "boton_rosa_hover": boton("hover", "rosa"),
        "boton_rosa_apretado": boton("apretado", "rosa"),
        "cartel_objetivo": cartel_objetivo(),
        "burbuja": burbuja(),
        "burbuja_pico": burbuja_pico(),
        "barra_fondo": barra_fondo(),
        "barra_relleno": barra_relleno(),
    }
    for nombre, filas in ICONOS.items():
        p["icono_" + nombre] = grilla(filas)
    p["icono_flecha"] = flecha()
    hoja = nueva(16 * (len(ICONOS) + 2), 16)
    for i, nombre in enumerate(ICONOS):
        hoja.paste(p["icono_" + nombre], (16 * i, 0))
    hoja.paste(p["icono_flecha"], (16 * len(ICONOS), 0))
    p["iconos"] = hoja
    for nombre, img in p.items():
        img.save(SALIDA / (nombre + ".png"))
    preview_ui(p).save(SALIDA / "preview_ui.png")
    preview_piezas(p).save(SALIDA / "preview_piezas.png")

    print("Piezas en", SALIDA)
    print("Márgenes de textura (izq, arriba, der, abajo):")
    for nombre, m in MARGENES.items():
        print("  %-22s %-12s %s" % (nombre + ".png", "%dx%d" % p[nombre].size, m))


if __name__ == "__main__":
    main()
