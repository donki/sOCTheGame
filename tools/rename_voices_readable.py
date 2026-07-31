# -*- coding: utf-8 -*-
"""Renombra los OGG de voz de assets/voices/<lang>/ de nombres por hash (sha1) a nombres
INTELIGIBLES: NNNN_<quien>_<fragmento-del-texto>.ogg, y escribe un manifiesto
assets/voices/voice_index.json = { clave_sha1 : nombre_fichero }.

El juego calcula la clave sha1(who|texto_es) y usa el manifiesto para saber qué fichero cargar
(ver Global.play_voice), así que puede reproducir voces con nombres legibles sin tabla en el código.

Reanudable: si el fichero ya está renombrado, lo cuenta como hecho. Borra el .import huérfano
para que Godot reimporte con el nombre nuevo.

Uso:  python tools/rename_voices_readable.py
Fuente de líneas: %APPDATA%/Godot/app_userdata/sOC/voice_lines.json (o env VOICE_JSON).
"""
import json, hashlib, os, re, unicodedata

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VL = os.environ.get("VOICE_JSON",
                    os.path.join(os.environ["APPDATA"], "Godot", "app_userdata", "sOC", "voice_lines.json"))
VOICES = os.path.join(REPO, "assets", "voices")
LANGS = ["es", "en"]


def slug(s, n=32):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:n].strip("-")


lines = json.load(open(VL, encoding="utf-8"))
print("%d líneas" % len(lines), flush=True)

manifest = {}
used = set()
for i, e in enumerate(lines):
    who = e.get("who", "narrador")
    text = str(e.get("text", "")).strip()
    if not text:
        continue
    key = hashlib.sha1((who + "|" + text).encode("utf-8")).hexdigest()[:16]
    name = "%04d_%s_%s" % (i, slug(who, 16), slug(text))
    name = name.rstrip("-") + ".ogg"
    base, c = name[:-4], 1
    while name in used:
        name = "%s_%d.ogg" % (base, c)
        c += 1
    used.add(name)
    manifest[key] = name

for lang in LANGS:
    d = os.path.join(VOICES, lang)
    if not os.path.isdir(d):
        continue
    renamed = already = missing = 0
    for key, name in manifest.items():
        src = os.path.join(d, key + ".ogg")
        dst = os.path.join(d, name)
        if os.path.exists(dst) and src != dst:
            already += 1
            if os.path.exists(src):
                os.remove(src)
            continue
        if os.path.exists(src):
            os.replace(src, dst)
            imp = src + ".import"
            if os.path.exists(imp):
                os.remove(imp)          # que Godot reimporte con el nombre nuevo
            renamed += 1
        else:
            missing += 1
    print("%s: renombrados=%d ya=%d faltan=%d" % (lang, renamed, already, missing), flush=True)

out = os.path.join(VOICES, "voice_index.json")
json.dump(manifest, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("manifiesto: %d entradas -> assets/voices/voice_index.json" % len(manifest), flush=True)
