# -*- coding: utf-8 -*-
"""Retrato y expresiones de Lucía a partir de su hoja única (assets/referencias/lucia.png): misma cara, solo se
desplazan la ceja y la comisura.  python tools/expresiones_lucia.py <carpeta de salida>"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, label, map_coordinates
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAL = sys.argv[1]
ref = np.asarray(Image.open(f"{RAIZ}/assets/referencias/lucia.png").convert("RGB")).astype(float)
H, W = ref.shape[:2]
Y, X = np.mgrid[0:H, 0:W].astype(float)


def suave(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bulto(x0, x1, x2, x3, y0, y1, y2, y3, dx, dy):
    """Desplaza (dx, dy) lo que hay entre x1-x2, y1-y2; se apaga suavemente hasta x0/x3, y0/y3."""
    m = suave(X, x0, x1) * (1 - suave(X, x2, x3)) * suave(Y, y0, y1) * (1 - suave(Y, y2, y3))
    return m * dx, m * dy


def guarda(nombre, *bultos):
    dx = sum((b[0] for b in bultos), np.zeros((H, W)))
    dy = sum((b[1] for b in bultos), np.zeros((H, W)))
    im = np.stack([map_coordinates(ref[..., c], [Y - dy, X - dx], order=3, mode="nearest") for c in range(3)], -1)
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).crop((134, 0, 902, 1024))      # 3:4
    im.resize((1200, 1600), Image.LANCZOS).save(f"{SAL}/{nombre}.png")


guarda("detective")
# mentira: la ceja de la izquierda del dibujo se recorta, el hueco se rellena con la piel de al lado y se pega más arriba
base = ref.copy()
caja = (X > 375) & (X < 486) & (Y > 318) & (Y < 358)
lab, _ = label((ref.max(2) < 120) & caja)
tam = np.bincount(lab.ravel()); tam[0] = 0
ceja = binary_dilation(lab == tam.argmax(), iterations=3) & caja
cerca = distance_transform_edt(ceja, return_distances=False, return_indices=True)
ref = base[cerca[0], cerca[1]]
alfa = gaussian_filter((binary_dilation(lab == tam.argmax(), iterations=1)).astype(float), 0.8)
sube = 12 + 14 * np.clip((X - 374) / 60, 0, 1) - 4 * np.clip((X - 440) / 45, 0, 1)      # arco: el centro sube más
m_ = map_coordinates(alfa, [Y + sube, X], order=1)[..., None]
c_ = np.stack([map_coordinates(base[..., c], [Y + sube, X], order=3) for c in range(3)], -1)
ref = ref * (1 - m_) + c_ * m_
guarda("detective_ceja", bulto(530, 550, 620, 665, 300, 322, 345, 362, 0, 4))
ref = base
# contradicción cazada: una comisura arriba
guarda("detective_sonrisa", bulto(512, 572, 585, 625, 490, 530, 560, 625, 3, -12), bulto(440, 470, 480, 520, 500, 535, 560, 610, -2, -3))
