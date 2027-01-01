# -*- coding: utf-8 -*-
"""Iguala una pose de Lucía con su hoja: tono de piel, labios naturales oscuros y cerrados, anillo cian en el iris
izquierdo del personaje.  python tools/iguala_lucia.py <entrada> <salida>"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, binary_opening, gaussian_filter, label
ent, sal = sys.argv[1:3]
PIEL, LABIO = np.array([233, 182, 148.]), np.array([126, 77, 70.])
a = np.asarray(Image.open(ent).convert("RGB")).astype(float)
H, W = a.shape[:2]
R, G, B = a[..., 0], a[..., 1], a[..., 2]


def mayor(m):
    lab, n = label(m)
    t = np.bincount(lab.ravel()); t[0] = 0
    return lab == t.argmax()


# piel: por proporción entre canales (el pelo tiene mucho menos azul)
r1 = np.maximum(R, 1); g1 = np.maximum(G, 1)
piel = (R > 75) & (G / r1 > 0.5) & (G / r1 < 0.88) & (B / r1 > 0.36) & (B / r1 < 0.82) & (B / g1 > 0.64)
lab_, _ = label(binary_opening(piel, iterations=1))             # fuera los bordes sueltos del pelo
grandes = np.bincount(lab_.ravel()) > H * W // 4000; grandes[0] = False
piel &= binary_dilation(grandes[lab_], iterations=2)
piel = binary_closing(piel, iterations=2) & (R > 75) & (B / g1 > 0.6)
cara = mayor(piel)
ys, xs = np.nonzero(cara)
x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
med = np.median(a[cara], 0)
m = gaussian_filter((binary_dilation(piel, iterations=1)).astype(float), 0.7)[..., None]
b = a * (1 - m) + np.clip(a * (PIEL / med), 0, 255) * m

# labios: lo más rojo de la mitad baja de la cara
caja = np.zeros((H, W), bool); caja[(y0 + y1) // 2:y1, x0:x1] = True
lab_, _ = label((R > 80) & (G < R * 0.42) & caja)              # los dos labios pueden venir separados
t = np.bincount(lab_.ravel()); t[0] = 0
rojo = (t > t.max() * 0.15)[lab_]
rojo |= (R > 60) & (G < R * 0.5) & binary_dilation(rojo, iterations=6)
boca = binary_fill_holes(binary_closing(rojo, iterations=max(4, (y1 - y0) // 40)))
luz = a[..., 0] / np.median(R[rojo])
lab = LABIO * np.clip(luz, 0.25, 1.15)[..., None]
dientes = boca & ~rojo & (a.min(2) > 55)
dientes &= ~binary_dilation(piel & ~boca, iterations=1)
brillo = dientes & ~mayor(dientes)                            # los brillos del labio no son dientes
dientes &= ~brillo
lab[binary_dilation(brillo, iterations=1) & boca] = LABIO
lab[binary_dilation(dientes, iterations=1) & boca] = LABIO * 0.35          # boca cerrada: solo la línea oscura
m = gaussian_filter(binary_dilation(boca, iterations=1).astype(float), 0.7)[..., None]
b = b * (1 - m) + lab * m

# lagrimales amarillentos: piel
am = (R > 190) & (G > 120) & (B < 120) & binary_dilation(cara, iterations=3); am[(y0 + y1) // 2:] = False
if med[0] > 200:                                             # con la piel ya clara, ese color es sombra
    am[:] = False
b[binary_dilation(am, iterations=2)] = PIEL * 0.9

# anillo cian en el iris de la derecha del dibujo (su ojo izquierdo)
verde = (G > R * 1.25) & (G > B * 1.08) & (G > 60); verde[:, :(x0 + x1) // 2] = False
verde[:y0] = False; verde[y1:] = False
ys, xs = np.nonzero(mayor(binary_closing(verde, iterations=2)))
cx, cy, r = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min()) / 2
K = 4
an = Image.new("L", (W * K, H * K)); g = max(1.6, r * 0.13)
ImageDraw.Draw(an).ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], outline=255, width=int(g * K))
an = np.asarray(an.resize((W, H), Image.LANCZOS)).astype(float) / 255
an *= binary_closing(binary_dilation(verde, iterations=2), iterations=3)          # el párpado lo tapa
b = b * (1 - an[..., None]) + np.array([64, 224, 238.]) * an[..., None]
Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(sal)
print("piel", med.round(), "iris", round(cx), round(cy), round(r, 1))
