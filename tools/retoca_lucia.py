# -*- coding: utf-8 -*-
"""Retoque de la hoja de Lucía: labios en tono natural oscuro y anillo cian en su iris izquierdo.
  python tools/retoca_lucia.py <entrada.png> <salida.png>   (coordenadas de la semilla 201)"""
import colorsys, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
im = Image.open(sys.argv[1]).convert("RGB")
a = np.asarray(im).astype(float)
x0, y0, x1, y1 = 462, 522, 578, 580                      # labios
z = a[y0:y1, x0:x1]
m = (z[..., 0] - z[..., 1] > 62) & (z[..., 0] > 130)       # solo el rojo del carmín
gris = z.mean(2, keepdims=True) / 130
nuevo = np.clip(np.array([158, 98, 88]) * gris, 0, 255)
mm = np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1)))[..., None] / 255
a[y0:y1, x0:x1] = z * (1 - mm) + nuevo * mm
im = Image.fromarray(a.astype("uint8"))
# brillos del lagrimal que parecían lágrimas: se cubren con el tono de piel de al lado
for bx0, by0, bx1, by1, px, py in [(462, 411, 477, 420, 470, 424), (554, 395, 565, 412, 558, 416)]:
    b = np.asarray(im).copy()
    t = b[by0:by1, bx0:bx1]
    t[t.min(2) > 165] = b[py, px]
    im = Image.fromarray(b)
# anillo: se dibuja a 4x y solo sobre el verde del iris, para no pisar párpado ni brillo
cx, cy, r = 603, 385, 19
capa = Image.new("L", (im.width * 4, im.height * 4))
ImageDraw.Draw(capa).ellipse([(cx - r) * 4, (cy - r) * 4, (cx + r) * 4, (cy + r) * 4], outline=255, width=12)
capa = np.asarray(capa.resize(im.size, Image.LANCZOS)).astype(float) / 255
b = np.asarray(im).astype(float)
verde = (b[..., 1] > b[..., 0] + 8) & (b[..., 1] > 50)
verde = np.asarray(Image.fromarray((verde * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3))) / 255
k = (capa * verde)[..., None]
Image.fromarray((b * (1 - k) + np.array([70, 225, 240]) * k).astype("uint8")).save(sys.argv[2])
