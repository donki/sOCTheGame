# -*- coding: utf-8 -*-
"""NO USAR: era el paso 2 de stable-audio-open. Lo sustituye tools/gen_ambience.py (2027-01-01).

Empaqueta las camas de ambiente para el juego: build/ambientes/*.wav (estereo
44.1 kHz, ~3.4 MB c/u) -> assets/ambient/*.wav (MONO 22.05 kHz 16-bit, ~0.9 MB c/u).
Reduce ~4x el peso conservando el ambiente; Godot lo importa y puede comprimirlo mas.
(La ruta OGG via soundfile/libsndfile crashea en este equipo; por eso WAV reducido.)
Uso: python tools/pack_ambientes.py
"""
import os, glob
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.environ.get("SRC", os.path.join(REPO, "build", "ambientes"))
DST = os.environ.get("DST", os.path.join(REPO, "assets", "ambient"))
TARGET_SR = int(os.environ.get("TARGET_SR", "22050"))
os.makedirs(DST, exist_ok=True)

wavs = sorted(glob.glob(os.path.join(SRC, "*.wav")))
if not wavs:
    raise SystemExit(f"No hay .wav en {SRC}")

done = 0
for w in wavs:
    name = os.path.splitext(os.path.basename(w))[0]
    out = os.path.join(DST, name + ".wav")
    data, sr = sf.read(w, dtype="float32")
    if data.ndim == 2:                      # estereo -> mono
        data = data.mean(axis=1)
    if sr != TARGET_SR:                     # remuestreo con anti-aliasing
        g = gcd(sr, TARGET_SR)
        data = resample_poly(data, TARGET_SR // g, sr // g).astype("float32")
    data = np.clip(data, -1.0, 1.0)
    sf.write(out, data, TARGET_SR, subtype="PCM_16")
    done += 1
    print(f"[{done}/{len(wavs)}] {name}.wav  {os.path.getsize(out)//1024} KB", flush=True)

total = sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST) if f.endswith(".wav"))
print(f"HECHO. {done} -> {DST}  (total {total/1024/1024:.1f} MB)", flush=True)
