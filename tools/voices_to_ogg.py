# -*- coding: utf-8 -*-
"""Comprime las voces de assets/voices/<lang>/*.wav a *.ogg (Vorbis mono 48k) con el
ffmpeg embebido (imageio-ffmpeg), y BORRA los WAV. Reduce ~6x el peso para que el build
sea viable. Reanudable (salta las que ya tienen .ogg).
Uso: python tools/voices_to_ogg.py [es en ...]   (por defecto es en)
"""
import os, glob, subprocess, sys
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
langs = sys.argv[1:] or ["es", "en"]

for lang in langs:
    d = os.path.join(REPO, "assets", "voices", lang)
    if not os.path.isdir(d):
        continue
    wavs = sorted(glob.glob(os.path.join(d, "*.wav")))
    done = 0
    for i, w in enumerate(wavs):
        o = w[:-4] + ".ogg"
        if not os.path.exists(o):
            r = subprocess.run([FF, "-y", "-i", w, "-ac", "1", "-c:a", "libvorbis", "-b:a", "48k", o],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if r.returncode != 0 or not os.path.exists(o):
                print("ERR", os.path.basename(w), flush=True); continue
        os.remove(w)                      # borra el WAV origen
        imp = w + ".import"               # y su .import huérfano
        if os.path.exists(imp):
            os.remove(imp)
        done += 1
        if done % 150 == 0:
            print("%s %d/%d" % (lang, done, len(wavs)), flush=True)
    print("%s HECHO -> %d oggs" % (lang, len(glob.glob(os.path.join(d, "*.ogg")))), flush=True)

print("COMPRESION COMPLETA", flush=True)
