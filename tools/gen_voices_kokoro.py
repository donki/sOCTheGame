# -*- coding: utf-8 -*-
"""Voz para TODOS los diálogos + narración de sOC con Kokoro (Apache-2.0, comercial).
Voz por personaje (género + variación de velocidad por personaje). Reanudable.
Salida: assets/voices/<LANG>/<sha1("who|text")[:16]>.wav  (mono 22.05 kHz 16-bit).
Uso: python tools/gen_voices_kokoro.py [es|en]   (por defecto es)
"""
import json, hashlib, os, sys
import numpy as np
from kokoro_onnx import Kokoro
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD   = os.environ.get("KOKORO_MODELS", r"D:\dev\kokoro_models")
JSON = os.environ.get("VOICE_JSON", os.path.join(os.environ["APPDATA"], "Godot", "app_userdata", "sOC", "voice_lines.json"))
LANG = (sys.argv[1] if len(sys.argv) > 1 else "es").lower()
OUT  = os.path.join(REPO, "assets", "voices", LANG)
os.makedirs(OUT, exist_ok=True)
TARGET_SR = 22050

# Género por personaje (CHARS no lo trae). Lo no listado se trata como masculino.
FEMALE = {"detective", "rosa", "carmen", "marta", "laura", "sonia", "clara", "madame", "periodista"}
# Voces Kokoro: es -> ef_dora(f)/em_alex(m)/em_santa(narrador); en -> af_heart(f)/am_adam(m)/am_onyx(narr).
VOICES = {
    "es": {"f": "ef_dora", "m": "em_alex", "narr": "em_santa"},
    "en": {"f": "af_heart", "m": "am_adam", "narr": "am_onyx"},
}
KLANG = {"es": "es", "en": "en-us"}

def voice_for(who: str) -> str:
    v = VOICES.get(LANG, VOICES["es"])
    if who == "narrador":
        return v["narr"]
    return v["f"] if who in FEMALE else v["m"]

def speed_for(who: str) -> float:
    h = int(hashlib.md5(who.encode()).hexdigest()[:6], 16)
    return round(0.92 + (h % 17) / 100.0, 3)   # 0.92 .. 1.08, estable por personaje

print(f"cargando Kokoro... lang={LANG} out={OUT}", flush=True)
kok = Kokoro(os.path.join(MD, "kokoro-v1.0.onnx"), os.path.join(MD, "voices-v1.0.bin"))
lines = json.load(open(JSON, encoding="utf-8"))
print(f"{len(lines)} líneas", flush=True)

done = skip = err = 0
for i, e in enumerate(lines):
    who = e.get("who", "narrador"); text = str(e.get("text", "")).strip()
    if not text:
        continue
    key = hashlib.sha1((who + "|" + text).encode("utf-8")).hexdigest()[:16]
    path = os.path.join(OUT, key + ".wav")
    if os.path.exists(path):
        skip += 1; continue
    try:
        samples, sr = kok.create(text, voice=voice_for(who), speed=speed_for(who), lang=KLANG[LANG])
        samples = np.asarray(samples, dtype="float32")
        if sr != TARGET_SR:
            g = gcd(int(sr), TARGET_SR)
            samples = resample_poly(samples, TARGET_SR // g, int(sr) // g).astype("float32")
        sf.write(path, np.clip(samples, -1.0, 1.0), TARGET_SR, subtype="PCM_16")
        done += 1
        if done % 25 == 0:
            print(f"[{i+1}/{len(lines)}] generadas={done} saltadas={skip}", flush=True)
    except Exception as ex:
        err += 1
        print(f"ERR {who}: {ex}", flush=True)

print(f"HECHO {LANG}. generadas={done} saltadas={skip} errores={err} -> {OUT}", flush=True)
