# -*- coding: utf-8 -*-
"""Voz para TODOS los diálogos + narración de sOC con Piper (MIT, comercial).
Voz por personaje: género correcto (clasificado por tono), rotación de timbre dentro del
género y variación de ritmo (length_scale) estable por personaje. Reanudable.
Salida: assets/voices/<LANG>/<sha1("who|text")[:16]>.wav
Uso: python tools/gen_voices_piper.py [es|en]   (por defecto es)
Requiere los modelos en %LOCALAPPDATA%/piper_voices (ver README).
"""
import json, hashlib, os, sys, wave
from piper import PiperVoice, SynthesisConfig

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PV   = os.environ.get("PIPER_VOICES", r"D:\dev\piper_voices")
JSON = os.environ.get("VOICE_JSON", os.path.join(os.environ["APPDATA"], "Godot", "app_userdata", "sOC", "voice_lines.json"))
LANG = (sys.argv[1] if len(sys.argv) > 1 else "es").lower()
OUT  = os.path.join(REPO, "assets", "voices", LANG)
os.makedirs(OUT, exist_ok=True)

# Personajes claramente femeninos (el resto -> masculino por defecto).
FEMALE = {"detective", "rosa", "carmen", "marta", "laura", "sonia", "clara", "madame"}

# Voces por idioma: (modelo, speaker). Masculinas y femeninas, clasificadas por F0.
POOLS = {
    "es": {
        "male":   [("es_ES-davefx-medium", 0), ("es_MX-ald-medium", 0), ("es_ES-sharvard-medium", 0)],
        "female": [("es_MX-claude-high", 0), ("es_ES-sharvard-medium", 1)],
        "narr":   ("es_ES-davefx-medium", 0, 1.12),   # narrador: pausado
    },
    "en": {
        "male":   [("en_US-ryan-high", 0), ("en_US-joe-medium", 0), ("en_US-hfc_male-medium", 0)],
        "female": [("en_US-amy-medium", 0), ("en_US-hfc_female-medium", 0)],
        "narr":   ("en_US-hfc_male-medium", 0, 1.12),
    },
}
pool = POOLS.get(LANG, POOLS["es"])

# Para idiomas != es se locuta la TRADUCCIÓN (assets/i18n/dlg_<lang>.json: texto_es -> texto_idioma),
# pero el fichero se nombra con la clave del texto ORIGINAL español (para que el juego lo encuentre).
TRANS = {}
if LANG != "es":
    _tp = os.path.join(REPO, "assets", "i18n", "dlg_%s.json" % LANG)
    if os.path.exists(_tp):
        TRANS = json.load(open(_tp, encoding="utf-8"))
    print(f"traducciones cargadas: {len(TRANS)}", flush=True)

# Carga cada modelo una sola vez.
names = set()
for k in ("male", "female"):
    for n, _ in pool[k]:
        names.add(n)
names.add(pool["narr"][0])
VOICES = {n: PiperVoice.load(os.path.join(PV, n + ".onnx")) for n in names}
print(f"cargadas {len(VOICES)} voces | lang={LANG} -> {OUT}", flush=True)

def assign(who):
    if who == "narrador":
        n, spk, ls = pool["narr"]
        return n, spk, ls
    h = int(hashlib.md5(who.encode()).hexdigest(), 16)
    lst = pool["female"] if who in FEMALE else pool["male"]
    n, spk = lst[h % len(lst)]
    ls = round(0.95 + (h % 14) / 100.0, 3)   # 0.95 .. 1.08, estable por personaje
    return n, spk, ls

lines = json.load(open(JSON, encoding="utf-8"))
print(f"{len(lines)} líneas", flush=True)
done = skip = err = 0
for i, e in enumerate(lines):
    who = e.get("who", "narrador"); text = str(e.get("text", "")).strip()
    if not text:
        continue
    text_syn = text if LANG == "es" else str(TRANS.get(text, "")).strip()
    if not text_syn:
        skip += 1; continue   # sin traducción -> el juego usa el respaldo en español
    key = hashlib.sha1((who + "|" + text).encode("utf-8")).hexdigest()[:16]   # clave = texto ORIGINAL es
    path = os.path.join(OUT, key + ".wav")
    if os.path.exists(path):
        skip += 1; continue
    try:
        n, spk, ls = assign(who)
        with wave.open(path, "wb") as w:
            VOICES[n].synthesize_wav(text_syn, w, SynthesisConfig(speaker_id=spk, length_scale=ls))
        done += 1
        if done % 25 == 0:
            print(f"[{i+1}/{len(lines)}] generadas={done} saltadas={skip}", flush=True)
    except Exception as ex:
        err += 1
        print(f"ERR {who}: {ex}", flush=True)

print(f"HECHO {LANG}. generadas={done} saltadas={skip} errores={err} -> {OUT}", flush=True)
