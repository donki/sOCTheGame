# -*- coding: utf-8 -*-
"""Pasa a assets/portraits los retratos APROBADOS de build/arte/reparto y los anota en licenses/arte.json.
Los de Lucía no: esos salen de su hoja (tools/expresiones_lucia.py y tools/iguala_lucia.py)."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte, retratos
# iris que salieron rojos: caja de los ojos (x0, y0, x1, y1); pasan a castaño con la misma luz
ROJOS = {"laura": (330, 440, 620, 520), "emilio": (310, 440, 590, 525), "comisario": (300, 330, 620, 415)}
reg = f"{arte.RAIZ}/licenses/arte.json"
d = json.load(open(reg, encoding="utf8"))
for k, texto in retratos.REPARTO.items():
    im = Image.open(f"{arte.RAIZ}/build/arte/reparto/{k}.png").convert("RGB")
    if k in ROJOS:
        x0, y0, x1, y1 = ROJOS[k]
        a = np.asarray(im).astype(float)
        c = a[y0:y1, x0:x1]
        m = (c[..., 0] > 70) & (c[..., 1] < c[..., 0] * 0.55) & (c[..., 2] < c[..., 0] * 0.5)
        c[m] = np.clip(c[m].max(1, keepdims=True) * np.array([0.62, 0.42, 0.27]), 0, 255)
        im = Image.fromarray(a.astype(np.uint8))
    im.save(f"{arte.RAIZ}/assets/portraits/{k}.png")
    d[f"assets/portraits/{k}.png"] = {"modelo": "FLUX.1 Schnell (Apache 2.0)", "semilla": 201, "tamano": "896x1152",
                                      "prompt": retratos.ESTILO + texto + retratos.CIERRE,
                                      **({"retoque": "tools/instala_retratos.py"} if k in ROJOS else {})}
json.dump(d, open(reg, "w", encoding="utf8"), ensure_ascii=False, indent=1, sort_keys=True)
print(len(retratos.REPARTO), "retratos")
