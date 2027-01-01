# -*- coding: utf-8 -*-
"""Lámina para revisar: python tools/lamina.py <salida.jpg> <ancho de cada una> <imagen> ..."""
import sys
from PIL import Image
sal, w, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = [Image.open(f).convert("RGB") for f in fs]
ims = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in ims]
col = max(1, 1900 // w)
h = max(i.height for i in ims)
L = Image.new("RGB", (w * min(col, len(ims)), h * ((len(ims) + col - 1) // col)))
for n, i in enumerate(ims):
    L.paste(i, (n % col * w, n // col * h))
L.save(sal, quality=90)
