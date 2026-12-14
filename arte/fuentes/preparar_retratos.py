"""Prepara los retratos de diálogo para el juego.

Toma las ilustraciones originales (las de Nano Banana, con fondo liso #F3E6CF) de
    arte/retratos/originales/<personaje>/<expresion>.(jpg|jpeg|png|webp)
les saca el fondo (queda transparente), las achica a 384×384 y las guarda en
    arte/retratos/<personaje>/<expresion>.png

Las subcarpetas de originales/<personaje>/ (por ejemplo "descartes/") se ignoran.
Sólo procesa lo que cambió desde la última vez, salvo con --todo.

Uso:
    python3 arte/fuentes/preparar_retratos.py           # lo nuevo o cambiado
    python3 arte/fuentes/preparar_retratos.py --todo    # todo de nuevo
    python3 arte/fuentes/preparar_retratos.py --ver     # además, arma una hoja de control
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

RAIZ = Path(__file__).resolve().parents[2]
ORIGINALES = RAIZ / "arte" / "retratos" / "originales"
SALIDA = RAIZ / "arte" / "retratos"
LADO = 448                       # 112 px del juego × 4 (se ve nítido hasta 1920×1080)
EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp"}

TOLERANCIA_FONDO = 30.0          # distancia de color al fondo para considerarlo fondo
BORDE_SUAVE = (14.0, 46.0)       # entre estas distancias, el borde queda semitransparente
HUECO_MINIMO = 0.00015           # huecos de fondo encerrados (entre el pelo y el hombro) más grandes que esto (fracción del área)
HUECO_PARECIDO = 5.8             # ...cuyo color promedio está a menos de esto del fondo. Medido: los huecos de verdad dan
                                 # 4-5,5; los dientes de Oco, 6,5; un brillo crema de la remera, 10.


def color_fondo(rgb: np.ndarray) -> np.ndarray:
    """El color del fondo: la mediana del borde de la imagen."""
    borde = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    return np.median(borde, axis=0)


def sacar_fondo(img: Image.Image) -> Image.Image:
    rgb = np.asarray(img.convert("RGB"), dtype=np.float32)
    fondo = color_fondo(rgb)
    dist = np.sqrt(((rgb - fondo) ** 2).sum(axis=2))

    # 1. Fondo = lo parecido al color del fondo que toca el borde de la imagen...
    parecido = dist < TOLERANCIA_FONDO
    etiquetas, _ = ndimage.label(parecido)
    del_borde = np.unique(np.concatenate([etiquetas[0], etiquetas[-1], etiquetas[:, 0], etiquetas[:, -1]]))
    es_fondo = np.isin(etiquetas, del_borde[del_borde > 0])
    # ...más los huecos encerrados grandes y muy parecidos al fondo (entre un mechón y el cuello).
    etiq2, n2 = ndimage.label((dist < BORDE_SUAVE[0]) & ~es_fondo)
    if n2:
        indices = np.arange(1, n2 + 1)
        areas = ndimage.sum(np.ones_like(dist), etiq2, index=indices)
        medias = ndimage.mean(dist, etiq2, index=indices)
        huecos = indices[(areas > HUECO_MINIMO * dist.size) & (medias < HUECO_PARECIDO)]
        es_fondo |= np.isin(etiq2, huecos)

    # 2. Borde suave: cerca del fondo, la transparencia depende de cuánto se parece al fondo.
    alfa = np.where(es_fondo, 0.0, 1.0)
    cerca = ndimage.binary_dilation(es_fondo, iterations=3) & ~es_fondo
    suave = np.clip((dist - BORDE_SUAVE[0]) / (BORDE_SUAVE[1] - BORDE_SUAVE[0]), 0.0, 1.0)
    alfa = np.where(cerca, suave, alfa)
    alfa = ndimage.gaussian_filter(alfa, 0.7)
    alfa = np.where(es_fondo & ~ndimage.binary_dilation(~es_fondo, iterations=2), 0.0, alfa)

    # 3. Sacarle al borde el tinte crema del fondo (si no, queda un halo claro).
    a = np.clip(alfa, 1e-3, 1.0)[..., None]
    limpio = np.clip((rgb - (1.0 - a) * fondo) / a, 0, 255)
    limpio = np.where(alfa[..., None] > 0.98, rgb, limpio)

    rgba = np.dstack([limpio, alfa * 255.0]).round().astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def preparar(origen: Path, destino: Path) -> None:
    img = Image.open(origen)
    w, h = img.size
    lado = min(w, h)
    img = img.crop(((w - lado) // 2, h - lado, (w - lado) // 2 + lado, h))   # cuadrado, pegado abajo
    sin_fondo = sacar_fondo(img)
    sin_fondo = sin_fondo.resize((LADO, LADO), Image.LANCZOS)
    destino.parent.mkdir(parents=True, exist_ok=True)
    sin_fondo.save(destino, optimize=True)


def hoja_de_control(archivos: list) -> Path:
    """Cada retrato sobre un fondo oscuro y uno claro, para ver si quedaron halos."""
    celdas = []
    for f in archivos:
        img = Image.open(f)
        for color in [(60, 40, 40), (255, 250, 240)]:
            fondo = Image.new("RGBA", img.size, color + (255,))
            fondo.alpha_composite(img)
            celdas.append(fondo.convert("RGB"))
    hoja = Image.new("RGB", (LADO * 2, LADO * len(archivos)), "white")
    for i, c in enumerate(celdas):
        hoja.paste(c, ((i % 2) * LADO, (i // 2) * LADO))
    ruta = SALIDA / "originales" / "_control.png"
    hoja.save(ruta)
    return ruta


def main() -> None:
    todo = "--todo" in sys.argv
    hechos = []
    for carpeta in sorted(p for p in ORIGINALES.iterdir() if p.is_dir()):
        for origen in sorted(carpeta.iterdir()):
            if not origen.is_file() or origen.suffix.lower() not in EXTENSIONES:
                continue
            destino = SALIDA / carpeta.name / (origen.stem + ".png")
            if not todo and destino.exists() and destino.stat().st_mtime >= origen.stat().st_mtime:
                hechos.append(destino)
                continue
            preparar(origen, destino)
            print(f"  {origen.relative_to(RAIZ)}  ->  {destino.relative_to(RAIZ)}")
            hechos.append(destino)
    if "--ver" in sys.argv and hechos:
        print("Hoja de control:", hoja_de_control(hechos).relative_to(RAIZ))


if __name__ == "__main__":
    main()
