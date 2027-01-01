# -*- coding: utf-8 -*-
"""Cambia textos del guion en todas partes a la vez (historia, tablas de traducción y documentos).

  python tools/cambia_texto.py cambios.json    {"texto viejo": "texto nuevo", ...}

Las tablas usan el texto en español como clave: si se cambia solo en Story.gd, la traducción se pierde.
Las traducciones de las líneas tocadas se quedan como estaban y se listan para revisarlas.
"""
import glob, json, os, sys
sys.stdout.reconfigure(encoding="utf8")
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pairs = json.load(open(sys.argv[1], encoding="utf8"))
files = ["scripts/Story.gd", "DIALOGOS.md"] + glob.glob("capitulos/*.md") + glob.glob("assets/i18n/*.json")
texts = {f: open(f, encoding="utf8", newline="").read() for f in files}
for old, new in pairs.items():
    if old not in texts["scripts/Story.gd"]:
        sys.exit("NO ESTÁ en Story.gd: " + old)
    for f in files:
        texts[f] = texts[f].replace(old, new)
for f in files:
    open(f, "w", encoding="utf8", newline="").write(texts[f])
print(len(pairs), "cambios. Revisar su traducción.")
