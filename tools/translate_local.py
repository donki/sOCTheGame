# -*- coding: utf-8 -*-
"""Traduce assets/i18n/_es_strings.json a inglés en LOCAL con OPUS-MT (Helsinki-NLP,
transformers+torch CPU), sin API ni rate-limits. Reanudable (salta lo ya traducido).
Ejecutar con el venv 3.11:  D:\\dev\\mt311\\Scripts\\python.exe tools/translate_local.py
Salida: assets/i18n/dlg_en.json
"""
import os, io, json, sys
os.environ.setdefault("HF_HOME", r"D:\dev\hf")
from transformers import MarianMTModel, MarianTokenizer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "assets", "i18n")
SRC = os.path.join(I18N, "_es_strings.json")
OUT = os.path.join(I18N, "dlg_en.json")
BATCH = int(os.environ.get("MT_BATCH", "24"))

src = json.load(io.open(SRC, encoding="utf-8"))
table = {}
if os.path.exists(OUT):
    try: table = json.load(io.open(OUT, encoding="utf-8"))
    except Exception: table = {}
pending = [s for s in src if s and s.strip() and s not in table]
print("Total %d · ya %d · pendientes %d" % (len(src), len(table), len(pending)), flush=True)

MODEL = "Helsinki-NLP/opus-mt-es-en"
tok = MarianTokenizer.from_pretrained(MODEL)
model = MarianMTModel.from_pretrained(MODEL)
print("modelo cargado", flush=True)

def translate_batch(texts):
    inp = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=512)
    out = model.generate(**inp, max_length=512, num_beams=4)
    return tok.batch_decode(out, skip_special_tokens=True)

done = 0
for i in range(0, len(pending), BATCH):
    batch = pending[i:i + BATCH]
    try:
        res = translate_batch(batch)
    except Exception as ex:
        print("ERR batch:", ex, flush=True); continue
    for s, t in zip(batch, res):
        t = (t or "").strip()
        if t and t != s:
            table[s] = t
    done += len(batch)
    json.dump(table, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("  %d/%d (tabla %d)" % (done, len(pending), len(table)), flush=True)

print("LISTO -> %s (%d entradas)" % (OUT, len(table)), flush=True)
