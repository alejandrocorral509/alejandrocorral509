#!/usr/bin/env python3
"""Añade un marco navideño con el texto "Feliz Navidad" a una o varias imágenes.

Uso:
    python3 marco_navidad.py foto1.jpg foto2.png ... [-o carpeta_salida] [-t "Texto"]
"""
import argparse
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

VERDE = (16, 74, 44)
VERDE_OSC = (9, 48, 28)
ROJO = (190, 22, 34)
ORO = (232, 190, 92)
BLANCO = (255, 255, 255)

FUENTES = [
    "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]


def fuente(tam):
    for f in FUENTES:
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def copo(d, cx, cy, r, color, ancho):
    for i in range(6):
        a = math.pi / 3 * i
        x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (x2, y2)], fill=color, width=ancho)
        # ramitas
        for t in (0.55,):
            bx, by = cx + r * t * math.cos(a), cy + r * t * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4
                d.line([(bx, by), (bx + r * 0.3 * math.cos(b), by + r * 0.3 * math.sin(b))],
                       fill=color, width=ancho)


def acebo(d, cx, cy, s, giro):
    """Dos hojas de acebo y tres bayas."""
    for ang in (giro - 35, giro + 35):
        a = math.radians(ang)
        pts = []
        largo, ancho = s * 1.6, s * 0.55
        for k in range(0, 21):
            t = k / 20
            x = largo * t
            w = ancho * math.sin(math.pi * t) * (1 + 0.18 * math.cos(t * math.pi * 8))
            pts.append((x, w))
        for k in range(20, -1, -1):
            t = k / 20
            x = largo * t
            w = -ancho * math.sin(math.pi * t) * (1 + 0.18 * math.cos(t * math.pi * 8))
            pts.append((x, w))
        rot = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
               for x, y in pts]
        d.polygon(rot, fill=(34, 120, 60), outline=(12, 60, 30))
        d.line([(cx, cy), (cx + largo * math.cos(a), cy + largo * math.sin(a))],
               fill=(12, 70, 34), width=max(1, int(s * 0.06)))
    rb = s * 0.28
    for dx, dy in ((0, 0), (-rb * 1.3, rb * 0.9), (rb * 1.3, rb * 0.9)):
        x, y = cx + dx, cy + dy
        d.ellipse([x - rb, y - rb, x + rb, y + rb], fill=ROJO, outline=(110, 0, 10))
        d.ellipse([x - rb * 0.45, y - rb * 0.55, x - rb * 0.05, y - rb * 0.15], fill=(255, 140, 140))


def destello(capa, cx, cy, r, color=(255, 244, 200)):
    """Destello brillante: halo difuso + estrella de 4 puntas."""
    W, H = capa.size
    caja = int(r * 2.4)
    t = Image.new("RGBA", (caja * 2, caja * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    c = caja
    # halo
    d.ellipse([c - r * 0.9, c - r * 0.9, c + r * 0.9, c + r * 0.9], fill=color + (110,))
    t = t.filter(ImageFilter.GaussianBlur(r * 0.35))
    d = ImageDraw.Draw(t)
    # rayos largos (vertical/horizontal) y cortos (diagonales)
    for ang, largo, gros in ((0, 1.0, 0.13), (90, 1.0, 0.13), (45, 0.5, 0.09), (135, 0.5, 0.09)):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        L, G = r * largo, r * gros
        d.polygon([(c + ux * L, c + uy * L), (c + px * G, c + py * G),
                   (c - ux * L, c - uy * L), (c - px * G, c - py * G)], fill=(255, 255, 240, 235))
    cr = r * 0.12
    d.ellipse([c - cr, c - cr, c + cr, c + cr], fill=(255, 255, 255, 255))
    capa.alpha_composite(t, (int(cx - c), int(cy - c)))


def anadir_destellos(lienzo, foto_box, b, semilla=3):
    """Destellos en el marco y unos pocos, discretos, en los bordes de la foto."""
    W, H = lienzo.size
    fx0, fy0, fx1, fy1 = foto_box
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rnd = random.Random(semilla)
    puestos = []

    def libre(x, y, dist):
        return all((x - px) ** 2 + (y - py) ** 2 > dist ** 2 for px, py in puestos)

    # en el marco
    n = int(2 * (W + H) / b * 0.9)
    intentos = 0
    while n > 0 and intentos < 5000:
        intentos += 1
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        if fx0 - b * 0.2 < x < fx1 + b * 0.2 and fy0 - b * 0.2 < y < fy1 + b * 0.2:
            continue
        if not libre(x, y, b * 0.9):
            continue
        puestos.append((x, y))
        destello(capa, x, y, rnd.uniform(b * 0.15, b * 0.38))
        n -= 1
    # sobre la foto, solo cerca de los bordes (sin tapar el centro)
    fw, fh = fx1 - fx0, fy1 - fy0
    n = 10
    intentos = 0
    while n > 0 and intentos < 5000:
        intentos += 1
        x, y = rnd.uniform(fx0, fx1), rnd.uniform(fy0, fy1)
        if abs(x - (fx0 + fx1) / 2) < fw * 0.3 and abs(y - (fy0 + fy1) / 2) < fh * 0.42:
            continue
        if not libre(x, y, b * 1.5):
            continue
        puestos.append((x, y))
        destello(capa, x, y, rnd.uniform(b * 0.2, b * 0.45))
        n -= 1
    return Image.alpha_composite(lienzo.convert("RGBA"), capa)


def enmarcar(ruta, salida, texto="Feliz Navidad", destellos=True):
    img = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    w, h = img.size
    m = min(w, h)
    b = max(40, int(m * 0.08))          # grosor del marco
    abajo = int(b * 2.4)                # franja inferior para el texto
    W, H = w + 2 * b, h + b + abajo

    lienzo = Image.new("RGB", (W, H), VERDE)
    d = ImageDraw.Draw(lienzo)

    # degradado suave de fondo
    for y in range(H):
        t = y / H
        c = tuple(int(VERDE[i] * (1 - t) + VERDE_OSC[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

    # copos de nieve en el marco
    rnd = random.Random(7)
    for _ in range(int((W * H - w * h) / (b * b) * 1.2)):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        if b * 0.6 < x < W - b * 0.6 and b * 0.6 < y < h + b * 1.4:
            continue
        if y > h + b * 1.6 and abs(x - W / 2) < W * 0.4 and y < H - b * 0.3:
            continue  # no tapar el texto
        r = rnd.uniform(b * 0.08, b * 0.2)
        copo(d, x, y, r, (230, 240, 255), max(1, int(r / 6)))

    # borde bastón de caramelo alrededor de la foto
    g = max(6, int(b * 0.18))
    x0, y0, x1, y1 = b - g, b - g, b + w + g, b + h + g
    d.rectangle([x0, y0, x1, y1], fill=BLANCO)
    franja = Image.new("RGB", (x1 - x0, y1 - y0), BLANCO)
    fd = ImageDraw.Draw(franja)
    paso = g * 2
    for k in range(-(y1 - y0), (x1 - x0) + (y1 - y0), paso):
        fd.polygon([(k, 0), (k + g, 0), (k + g - (y1 - y0), y1 - y0), (k - (y1 - y0), y1 - y0)], fill=ROJO)
    lienzo.paste(franja, (x0, y0))
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=ORO, width=max(2, g // 4))

    # sombra y foto
    lienzo.paste(img, (b, b))
    d.rectangle([b, b, b + w - 1, b + h - 1], outline=ORO, width=max(1, g // 5))

    # acebo en las esquinas superiores e inferiores de la foto
    s = b * 0.75
    acebo(d, x0, y0, s, 45)
    acebo(d, x1, y0, s, 135)
    acebo(d, x0, y1, s, -45)
    acebo(d, x1, y1, s, -135)

    # texto
    zona_y0 = y1 + g
    zona_h = H - zona_y0
    tam = int(zona_h * 0.62)
    f = fuente(tam)
    while d.textlength(texto, font=f) > W * 0.82 and tam > 10:
        tam -= 2
        f = fuente(tam)
    tx = W / 2
    ty = zona_y0 + zona_h / 2

    sombra = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sombra)
    off = max(2, tam // 25)
    sd.text((tx + off, ty + off), texto, font=f, anchor="mm", fill=(0, 0, 0, 170))
    sombra = sombra.filter(ImageFilter.GaussianBlur(off))
    lienzo = Image.alpha_composite(lienzo.convert("RGBA"), sombra)
    d = ImageDraw.Draw(lienzo)
    d.text((tx, ty), texto, font=f, anchor="mm", fill=ORO,
           stroke_width=max(1, tam // 40), stroke_fill=(120, 80, 20))

    # estrellitas a los lados del texto
    tl = d.textlength(texto, font=f)
    for lado in (-1, 1):
        cx = tx + lado * (tl / 2 + tam * 0.55)
        if 0 < cx < W:
            r = tam * 0.28
            pts = []
            for i in range(10):
                rr = r if i % 2 == 0 else r * 0.42
                a = -math.pi / 2 + i * math.pi / 5
                pts.append((cx + rr * math.cos(a), ty + rr * math.sin(a)))
            d.polygon(pts, fill=ORO)

    if destellos:
        lienzo = anadir_destellos(lienzo, (b, b, b + w, b + h), b)
    lienzo.convert("RGB").save(salida, quality=95)
    return salida


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("imagenes", nargs="+")
    p.add_argument("-o", "--salida", default="navidad")
    p.add_argument("-t", "--texto", default="Feliz Navidad")
    p.add_argument("--sin-destellos", action="store_true")
    a = p.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    for ruta in a.imagenes:
        base = os.path.splitext(os.path.basename(ruta))[0]
        out = os.path.join(a.salida, f"{base}_navidad.jpg")
        enmarcar(ruta, out, a.texto, not a.sin_destellos)
        print("✓", out)


if __name__ == "__main__":
    main()
