#!/usr/bin/env python3
"""Marco navideño infantil: borde ondulado, estrellas, gorro de Papá Noel y "Feliz Navidad".

Uso:
    python3 marco_infantil.py foto1.jpg foto2.png ... [-o carpeta_salida] [-t "Texto"]
"""
import argparse
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
CREMA = (251, 243, 224)
SALVIA = (160, 181, 172)
TINTA = (40, 36, 34)
AMARILLO = (248, 214, 122)
NARANJA = (226, 140, 52)
ROJO = (200, 32, 38)
ROJO_OSC = (150, 18, 26)
PIEL_GORRO = (240, 214, 196)


def fuente(nombre, tam):
    for f in (os.path.join(AQUI, "fuentes", nombre),
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def contorno(cx, cy, ax, ay, ruido, semilla, n=720, esquina=0.18):
    """Rectángulo redondeado con bordes ondulados, como dibujado a mano."""
    rnd = random.Random(semilla)
    fases = [(rnd.uniform(2, 4), rnd.uniform(0, 6.3)), (rnd.uniform(5, 9), rnd.uniform(0, 6.3)),
             (rnd.uniform(11, 15), rnd.uniform(0, 6.3))]
    r = min(ax, ay) * esquina * 2
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        # superelipse: forma rectangular de esquinas suaves
        c, s = math.cos(t), math.sin(t)
        p = 0.22
        x = cx + ax * math.copysign(abs(c) ** p, c)
        y = cy + ay * math.copysign(abs(s) ** p, s)
        off = ruido * (0.6 * math.sin(fases[0][0] * t + fases[0][1])
                       + 0.3 * math.sin(fases[1][0] * t + fases[1][1])
                       + 0.15 * math.sin(fases[2][0] * t + fases[2][1]))
        nx, ny = x - cx, y - cy
        L = math.hypot(nx, ny) or 1
        pts.append((x + nx / L * off, y + ny / L * off))
    return pts


def estrella(d, cx, cy, r, giro, relleno=AMARILLO, borde=NARANJA, puntas=5, interior=0.45):
    pts = []
    for i in range(puntas * 2):
        rr = r if i % 2 == 0 else r * interior
        a = math.radians(giro) - math.pi / 2 + i * math.pi / puntas
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=relleno)
    d.line(pts + [pts[0]], fill=borde, width=max(2, int(r * 0.09)), joint="curve")


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def nube(d, centros, r, ancho):
    """Bolas de pelo blanco con contorno."""
    for x, y in centros:
        d.ellipse([x - r - ancho, y - r - ancho, x + r + ancho, y + r + ancho], fill=TINTA)
    for x, y in centros:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))


def gorro(lienzo, bx, by, s):
    """Gorro de Papá Noel con la punta caída hacia la derecha; (bx, by) es el centro del ribete."""
    capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    lw = max(2, int(s * 0.025))
    izq, der = (bx - s * 0.48, by - s * 0.02), (bx + s * 0.42, by + s * 0.22)
    punta = (bx + s * 0.62, by + s * 0.55)
    cuerpo = (bezier(izq, (bx - s * 0.35, by - s * 0.55), (bx + s * 0.2, by - s * 0.75), (bx + s * 0.45, by - s * 0.45))
              + bezier((bx + s * 0.45, by - s * 0.45), (bx + s * 0.62, by - s * 0.2), (bx + s * 0.62, by + s * 0.2), punta)
              + bezier(punta, (bx + s * 0.55, by + s * 0.35), (bx + s * 0.48, by + s * 0.28), der))
    d.polygon(cuerpo, fill=ROJO)
    d.line(cuerpo + [cuerpo[0]], fill=TINTA, width=lw, joint="curve")
    # sombra del pliegue
    pl = bezier((bx + s * 0.3, by - s * 0.5), (bx + s * 0.45, by - s * 0.2), (bx + s * 0.48, by + s * 0.1), (bx + s * 0.5, by + s * 0.3))
    pl += bezier((bx + s * 0.5, by + s * 0.3), (bx + s * 0.42, by + s * 0.05), (bx + s * 0.35, by - s * 0.2), (bx + s * 0.3, by - s * 0.5))
    d.polygon(pl, fill=ROJO_OSC)
    # lunares
    rnd = random.Random(5)
    for _ in range(16):
        x = rnd.uniform(bx - s * 0.3, bx + s * 0.45)
        y = rnd.uniform(by - s * 0.55, by - s * 0.05)
        if 0 <= x < capa.width and 0 <= y < capa.height and capa.getpixel((int(x), int(y))) == ROJO + (255,):
            r = s * 0.022
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    # ribete de pelo
    n = 9
    cs = [(izq[0] + (der[0] - izq[0]) * i / (n - 1) + rnd.uniform(-1, 1) * s * 0.01,
           izq[1] + (der[1] - izq[1]) * i / (n - 1) + (s * 0.06 if i % 2 else 0)) for i in range(n)]
    nube(d, cs, s * 0.085, lw)
    # pompón
    px, py = punta[0] + s * 0.02, punta[1] + s * 0.06
    nube(d, [(px + s * 0.05 * math.cos(a), py + s * 0.05 * math.sin(a)) for a in (0, 2.1, 4.2)], s * 0.08, lw)
    # sombra suave
    sombra = capa.split()[3].point(lambda v: 60 if v else 0).filter(ImageFilter.GaussianBlur(s * 0.03))
    base = lienzo.convert("RGBA")
    base.paste((0, 0, 0, 255), (int(s * 0.02), int(s * 0.03)), sombra)
    return Image.alpha_composite(base, capa)


def cubrir(img, w, h):
    return ImageOps.fit(img, (w, h), Image.LANCZOS, centering=(0.5, 0.4))


def enmarcar(ruta, salida, texto="Feliz Navidad"):
    img = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    escala = 1400 / max(img.size)
    w, h = int(img.width * escala), int(img.height * escala)
    m = int((w + h) / 2 * 0.12)                 # margen alrededor de la foto
    txt_h = int(m * 1.5)                      # espacio para el texto
    W, H = w + 2 * m, h + 2 * m + txt_h
    cx, cy = W / 2, m + h / 2

    lienzo = Image.new("RGB", (W, H), CREMA)
    d = ImageDraw.Draw(lienzo)

    # foto dentro de una forma ondulada
    ax, ay = w / 2 + m * 0.15, h / 2 + m * 0.15
    interior = contorno(cx, cy, ax, ay, m * 0.12, 1)
    mascara = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mascara).polygon(interior, fill=255)
    foto = cubrir(img, int(ax * 2 + m * 0.3), int(ay * 2 + m * 0.3))
    capa_foto = Image.new("RGB", (W, H), CREMA)
    capa_foto.paste(foto, (int(cx - foto.width / 2), int(cy - foto.height / 2)))
    lienzo.paste(capa_foto, (0, 0), mascara.filter(ImageFilter.GaussianBlur(1)))

    # banda verde ondulada
    banda = contorno(cx, cy, ax + m * 0.28, ay + m * 0.28, m * 0.1, 2)
    d.line(banda + banda[:2], fill=SALVIA, width=int(m * 0.36), joint="curve")
    # trazos de lápiz sueltos
    for k, (dd, sem) in enumerate(((0.5, 3), (0.08, 4), (0.4, 6))):
        linea = contorno(cx, cy, ax + m * dd, ay + m * dd, m * 0.16, sem)
        rnd = random.Random(sem)
        i = 0
        while i < len(linea):
            largo = rnd.randint(60, 200)
            d.line(linea[i:i + largo], fill=TINTA, width=max(2, int(m * 0.018)), joint="curve")
            i += largo + rnd.randint(10, 80)

    # estrellas grandes sobre la banda y pequeñas alrededor
    rnd = random.Random(11)
    acum = [0.0]
    for a_, b_ in zip(banda, banda[1:] + banda[:1]):
        acum.append(acum[-1] + math.dist(a_, b_))
    total = acum[-1]
    paso = m * 1.7
    k = 0
    pos = rnd.uniform(0, paso)
    while pos < total:
        j = next(i for i, v in enumerate(acum) if v >= pos) % len(banda)
        x, y = banda[j]
        pos += paso * rnd.uniform(0.8, 1.25)
        k += 1
        if x > W - m * 3.4 and y < m * 3.6:      # zona del gorro
            continue
        grande = k % 2 == 0
        estrella(d, x + rnd.uniform(-1, 1) * m * 0.1, y + rnd.uniform(-1, 1) * m * 0.1,
                 m * (rnd.uniform(0.42, 0.55) if grande else rnd.uniform(0.2, 0.28)), rnd.uniform(-25, 25))
    for _ in range(45):
        x, y = rnd.uniform(m * 0.15, W - m * 0.15), rnd.uniform(m * 0.15, H - txt_h * 0.9)
        dentro = abs(x - cx) < ax + m * 0.55 and abs(y - cy) < ay + m * 0.55
        fuera = abs(x - cx) > ax - m * 0.2 or abs(y - cy) > ay - m * 0.2
        if not fuera:
            # dentro de la foto: solo pocos y cerca del borde
            continue
        if x > W - m * 3.4 and y < m * 3.6:
            continue
        tipo = rnd.random()
        r = m * rnd.uniform(0.04, 0.08)
        if tipo < 0.45:
            d.ellipse([x - r, y - r, x + r, y + r], fill=NARANJA)
        elif tipo < 0.7:
            d.ellipse([x - r * 1.3, y - r * 1.6, x + r * 1.3, y + r * 1.6], outline=NARANJA, width=max(2, int(r * 0.6)))
        else:
            estrella(d, x, y, r * 2.6, rnd.uniform(0, 40), relleno=NARANJA, borde=NARANJA, puntas=4, interior=0.3)

    # gorro en la esquina superior derecha
    lienzo = gorro(lienzo, W - m * 2.05, m * 1.35, m * 2.3)

    # texto
    d = ImageDraw.Draw(lienzo)
    tam = int(txt_h * 0.85)
    f = fuente("MountainsofChristmas.ttf", tam)
    while d.textlength(texto, font=f) > W * 0.8:
        tam -= 2
        f = fuente("MountainsofChristmas.ttf", tam)
    ty = H - txt_h * 0.62
    d.text((W / 2, ty), texto, font=f, anchor="mm", fill=ROJO,
           stroke_width=max(2, tam // 28), stroke_fill=(255, 255, 255))
    tl = d.textlength(texto, font=f)
    for lado in (-1, 1):
        estrella(d, W / 2 + lado * (tl / 2 + tam * 0.45), ty, tam * 0.28, lado * 12)

    lienzo.convert("RGB").save(salida, quality=95)
    return salida


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("imagenes", nargs="+")
    p.add_argument("-o", "--salida", default="navidad")
    p.add_argument("-t", "--texto", default="Feliz Navidad")
    a = p.parse_args()
    os.makedirs(a.salida, exist_ok=True)
    for ruta in a.imagenes:
        base = os.path.splitext(os.path.basename(ruta))[0]
        out = os.path.join(a.salida, f"{base}_infantil.jpg")
        enmarcar(ruta, out, a.texto)
        print("✓", out)


if __name__ == "__main__":
    main()
