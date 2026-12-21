"""Genera los sonidos y la música PROVISORIOS del juego, sintetizados por código.

Sirven para tener el sistema de sonido andando y probar el "feel" del juego. Los definitivos van a
ser de bancos gratuitos con licencia libre (o mejores versiones de estos), con el mismo nombre de
archivo: se reemplazan y listo.

    python3 audio/fuentes/sonidos_provisorios.py

Efectos -> audio/sfx/<nombre>.wav   Música -> audio/musica/<nombre>.ogg (necesita ffmpeg)
"""

import subprocess
import wave
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
SFX = RAIZ / "audio" / "sfx"
MUSICA = RAIZ / "audio" / "musica"
SR = 22050
rng = np.random.default_rng(7)


# --- Herramientas -------------------------------------------------------------

def t(segundos):
    return np.arange(int(SR * segundos)) / SR


def env(n, ataque=0.005, caida=None, sostener=0.0):
    """Envolvente: sube en `ataque` segundos y cae exponencial."""
    x = np.ones(n)
    a = max(1, int(SR * ataque))
    x[:a] = np.linspace(0, 1, a)
    if caida is not None:
        k = np.arange(n - a) / SR
        x[a:] = np.exp(-np.maximum(0, k - sostener) / caida)
    fin = min(n, int(SR * 0.004))
    x[-fin:] *= np.linspace(1, 0, fin)
    return x


def tono(frec, segundos, forma="seno"):
    """`frec` puede ser un número o un array (barrido)."""
    n = int(SR * segundos)
    f = np.broadcast_to(np.asarray(frec, dtype=float), (n,))
    fase = 2 * np.pi * np.cumsum(f) / SR
    if forma == "seno":
        return np.sin(fase)
    if forma == "triangulo":
        return 2 / np.pi * np.arcsin(np.sin(fase))
    if forma == "cuadrada":
        return np.sign(np.sin(fase)) * 0.6
    raise ValueError(forma)


def ruido(segundos):
    return rng.uniform(-1, 1, int(SR * segundos))


def filtro_pasabajos(x, corte):
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def pasaaltos(x, corte):
    return x - filtro_pasabajos(x, corte)


def guardar_wav(ruta, x, volumen=0.8):
    x = np.asarray(x, dtype=float)
    pico = np.max(np.abs(x)) or 1.0
    datos = (x / pico * volumen * 32767).astype(np.int16)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(datos.tobytes())


def mezclar(*partes):
    n = max(len(p) for p in partes)
    out = np.zeros(n)
    for p in partes:
        out[: len(p)] += p
    return out


def seguido(*partes):
    return np.concatenate(partes)


def nota(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# --- Efectos ------------------------------------------------------------------

def efectos():
    s = {}
    n = lambda seg: int(SR * seg)  # noqa: E731

    # Una "letra" del texto que se va escribiendo (el juego le cambia el tono según quién habla).
    s["letra"] = tono(620, 0.045, "triangulo") * env(n(0.045), 0.002, 0.018)
    # Click en la interfaz / en algo que se puede tocar.
    s["click"] = tono(1400, 0.03) * env(n(0.03), 0.001, 0.008) + 0.3 * ruido(0.03) * env(n(0.03), 0.001, 0.004)
    # El mouse pasa por arriba de algo que se puede tocar.
    s["hover"] = tono(2100, 0.025) * env(n(0.025), 0.001, 0.006) * 0.5
    # Click en el piso: Rena va para allá.
    s["paso"] = tono(np.linspace(260, 160, n(0.07)), 0.07) * env(n(0.07), 0.002, 0.03)
    # Elegir una opción.
    s["elegir"] = seguido(tono(880, 0.05, "triangulo") * env(n(0.05), 0.002, 0.03),
                          tono(1175, 0.08, "triangulo") * env(n(0.08), 0.002, 0.05))
    # Una venta (moneda).
    s["venta"] = seguido(tono(988, 0.07, "cuadrada") * env(n(0.07), 0.001, 0.05),
                         tono(1319, 0.25, "cuadrada") * env(n(0.25), 0.001, 0.12))
    # Aparece un globito.
    s["pop"] = tono(np.linspace(380, 1100, n(0.07)), 0.07) * env(n(0.07), 0.002, 0.03)
    # Cambiar de sala.
    w = filtro_pasabajos(ruido(0.42), 1800) * np.sin(np.linspace(0, np.pi, n(0.42))) ** 2
    s["puerta"] = w
    # Golpe (temblor de pantalla).
    s["golpe"] = mezclar(tono(np.linspace(140, 55, n(0.2)), 0.2) * env(n(0.2), 0.001, 0.08),
                         0.5 * filtro_pasabajos(ruido(0.12), 900) * env(n(0.12), 0.001, 0.03))
    # Duna contenta (acariciarla).
    s["duna"] = seguido(tono(np.linspace(520, 760, n(0.08)), 0.08, "triangulo") * env(n(0.08), 0.003, 0.05),
                        tono(np.linspace(700, 900, n(0.07)), 0.07, "triangulo") * env(n(0.07), 0.003, 0.04))
    # Ladrido (provisorio de verdad: un "guau" sintético).
    b = tono(np.linspace(620, 280, n(0.16)), 0.16, "cuadrada") * env(n(0.16), 0.004, 0.06)
    s["guau"] = filtro_pasabajos(b + 0.4 * ruido(0.16) * env(n(0.16), 0.002, 0.04), 2500)
    # "Shhh".
    s["shh"] = pasaaltos(ruido(0.7), 2500) * np.sin(np.linspace(0, np.pi, n(0.7))) ** 0.6
    # Campanita (foto nueva, pedazo de carta).
    tt = t(1.2)
    s["campanita"] = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d)
                         for f, a, d in [(1568, 1.0, 0.5), (2093, 0.6, 0.35), (3136, 0.3, 0.2), (4186, 0.15, 0.12)])
    # Papel (la carta que se abre).
    p = np.zeros(n(0.45))
    for _ in range(9):
        i = rng.integers(0, n(0.38))
        largo = n(rng.uniform(0.01, 0.04))
        p[i:i + largo] += pasaaltos(ruido(largo / SR), 1500)[: len(p[i:i + largo])] * rng.uniform(0.3, 1)
    s["papel"] = p
    # Aparece "Que lo haga Oco".
    s["ayuda"] = seguido(*[tono(nota(m), 0.09, "triangulo") * env(n(0.09), 0.002, 0.06) for m in (72, 76, 79)],
                         tono(nota(84), 0.25, "triangulo") * env(n(0.25), 0.002, 0.12))
    # Un fallo (gracioso, no triste).
    tt = t(0.35)
    s["fallo"] = tono(np.linspace(420, 180, len(tt)) * (1 + 0.06 * np.sin(2 * np.pi * 18 * tt)), 0.35, "triangulo") \
        * env(len(tt), 0.003, 0.15)
    # La flechita.
    tt = t(0.5)
    s["ding"] = (np.sin(2 * np.pi * 1760 * tt) + 0.4 * np.sin(2 * np.pi * 2640 * tt)) * np.exp(-tt / 0.18)
    # Confeti / brillitos.
    c = np.zeros(n(0.5))
    for k in range(7):
        i = n(k * 0.05 + rng.uniform(0, 0.02))
        b = tono(rng.uniform(2000, 3600), 0.06) * env(n(0.06), 0.001, 0.02)
        c[i:i + len(b)] += b[: len(c) - i]
    s["brillo"] = c
    # (Los que siguen no usan `rng`: así los de arriba salen siempre iguales.)
    # La bocina de una lancha (Puerto Madero): dos notas graves juntas, un poco desafinadas.
    tt = t(0.7)
    bb = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (196, 247, 249))
    s["bocina"] = filtro_pasabajos(bb, 1200) * env(len(tt), 0.03, None) * np.minimum(1, (0.7 - tt) / 0.12)
    # Hipo: un "hip" corto que sube.
    s["hipo"] = tono(np.linspace(520, 980, n(0.09)), 0.09, "triangulo") * env(n(0.09), 0.003, 0.03)

    for nombre, x in s.items():
        guardar_wav(SFX / f"{nombre}.wav", x, 0.7)
    print(f"{len(s)} efectos en {SFX.relative_to(RAIZ)}")


# --- Música -------------------------------------------------------------------

def piano(frec, segundos, brillo=0.35):
    """Un "piano eléctrico" suave: seno con un poco de armónicos y caída lenta."""
    tt = t(segundos)
    x = np.sin(2 * np.pi * frec * tt) + brillo * np.sin(2 * np.pi * 2 * frec * tt) * np.exp(-tt / 0.3)
    x += 0.15 * np.sin(2 * np.pi * 3 * frec * tt) * np.exp(-tt / 0.15)
    return x * env(len(tt), 0.01, 0.9)


def pluck(frec, segundos):
    tt = t(segundos)
    x = tono(frec, segundos, "triangulo") + 0.3 * np.sin(2 * np.pi * 2 * frec * tt)
    return x * env(len(tt), 0.003, 0.12)


def pista(compases, bpm, eventos):
    """`eventos`: lista de (tiempo en negras, función que devuelve el sonido, volumen).
    Lo que se pasa del final vuelve al principio: así el loop no tiene cortes."""
    negra = 60.0 / bpm
    total = int(SR * compases * 4 * negra)
    out = np.zeros(total)
    for cuando, sonido, vol in eventos:
        x = sonido() * vol
        i = int(SR * cuando * negra) % total
        fin = i + len(x)
        if fin <= total:
            out[i:fin] += x
        else:
            corte = total - i
            out[i:] += x[:corte]
            out[: len(x) - corte] += x[corte:]
    return out


def musica_cuarto():
    # Tranquila y cálida: Fmaj7 - Em7 - Dm7 - Cmaj7, 76 bpm, arpegio lento.
    acordes = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]
    ev = []
    for vuelta in range(2):
        for c, acorde in enumerate(acordes):
            base = (vuelta * 4 + c) * 4
            for m in acorde:
                ev.append((base, lambda f=nota(m): piano(f, 3.5, 0.2), 0.16))
            ev.append((base, lambda f=nota(acorde[0] - 12): piano(f, 3.5, 0.1), 0.22))
            for k, m in enumerate([acorde[1] + 12, acorde[2] + 12, acorde[3] + 12, acorde[2] + 12]):
                ev.append((base + k + 0.5 * (k % 2), lambda f=nota(m): pluck(f, 1.2), 0.09))
    return pista(8, 76, ev)


def musica_rifas():
    # Movida y un poco nerviosa: C - Am - F - G, 126 bpm, bajo, arpegio y platillo.
    acordes = [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]
    ev = []
    for vuelta in range(2):
        for c, acorde in enumerate(acordes):
            base = (vuelta * 4 + c) * 4
            for k in range(4):
                ev.append((base + k, lambda f=nota(acorde[0] - 12): pluck(f, 0.35), 0.35))
            patron = [acorde[0] + 24, acorde[1] + 24, acorde[2] + 24, acorde[1] + 24]
            for k in range(8):
                ev.append((base + k * 0.5, lambda f=nota(patron[k % 4]): pluck(f, 0.25), 0.12))
            for k in range(8):
                ev.append((base + k * 0.5 + 0.25,
                           lambda: pasaaltos(ruido(0.05), 5000) * env(int(SR * 0.05), 0.001, 0.015), 0.05))
    return pista(8, 126, ev)


def musicas():
    for nombre, x in [("cuarto", musica_cuarto()), ("rifas", musica_rifas())]:
        wav = MUSICA / f"{nombre}.wav"
        guardar_wav(wav, x, 0.6)
        ogg = MUSICA / f"{nombre}.ogg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "4", str(ogg)],
                       check=True)
        wav.unlink()
        print(f"música {ogg.relative_to(RAIZ)}: {len(x) / SR:.1f} s")


if __name__ == "__main__":
    efectos()
    musicas()
