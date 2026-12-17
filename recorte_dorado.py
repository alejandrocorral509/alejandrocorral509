#!/usr/bin/env python3
"""Recorta una foto a la cartulina dorada del fondo (detecta el color dorado).

Uso:
    python3 recorte_dorado.py foto.jpg salida.jpg [--arriba PX] [--caja x0,y0,x1,y1]
Con --caja se recorta a mano a esas coordenadas.
"""
import argparse
import colorsys

from PIL import Image, ImageOps


def es_dorado(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return 0.09 < h < 0.16 and s > 0.28 and v > 0.35


def caja_dorada(img, umbral=0.35):
    peq = img.copy()
    peq.thumbnail((300, 300))
    w, h = peq.size
    px = peq.load()
    mapa = [[es_dorado(*px[x, y]) for x in range(w)] for y in range(h)]
    filas = [sum(f) / w for f in mapa]
    cols = [sum(mapa[y][x] for y in range(h)) / h for x in range(w)]

    def rango(v, u):
        idx = [i for i, a in enumerate(v) if a > u]
        return (idx[0], idx[-1]) if idx else (0, len(v) - 1)

    y0, y1 = rango(filas, umbral * max(filas))
    x0, x1 = rango(cols, umbral * max(cols))
    # columnas: medir solo dentro de las filas doradas para evitar suelo/pared
    cols = [sum(mapa[y][x] for y in range(y0, y1 + 1)) / (y1 - y0 + 1) for x in range(w)]
    x0, x1 = rango(cols, 0.6 * max(cols))
    f = img.width / w
    return [int(x0 * f), int(y0 * f), int((x1 + 1) * f), int((y1 + 1) * f)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("entrada")
    p.add_argument("salida")
    p.add_argument("--arriba", type=int, default=0, help="píxeles extra por arriba (p. ej. para la estrella)")
    p.add_argument("--margen", type=float, default=0.02, help="recorte extra hacia dentro, en fracción")
    p.add_argument("--caja")
    a = p.parse_args()
    img = ImageOps.exif_transpose(Image.open(a.entrada)).convert("RGB")
    if a.caja:
        caja = [int(v) for v in a.caja.split(",")]
    else:
        caja = caja_dorada(img)
        dx = int((caja[2] - caja[0]) * a.margen)
        caja = [caja[0] + dx, max(0, caja[1] - a.arriba), caja[2] - dx, caja[3]]
    img.crop(caja).save(a.salida, quality=95)
    print(a.salida, caja)


if __name__ == "__main__":
    main()
