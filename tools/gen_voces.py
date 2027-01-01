# -*- coding: utf-8 -*-
"""Voces del juego con Kokoro (Apache 2.0), en local. Reanudable: solo rehace lo que cambia.

  python tools/gen_voces.py es            todas las líneas que falten
  python tools/gen_voces.py es 0 2        la mitad de las líneas (parte 0 de 2), para repartir el trabajo
  python tools/gen_voces.py --reparto     escribe licenses/voces.md

Entrada: user://voice_lines.json (tools/ExtractVoices.tscn). Salida: assets/voz/<idioma>/<clave>.ogg
(OGG Vorbis, 24 kHz, mono, -16 LUFS). La clave es la del juego: sha1("quien|texto en español")[:16].
"""
import hashlib, json, os, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\dev\pytools\pyloudnorm")
MODELS = os.environ.get("KOKORO_MODELS", r"D:\dev\kokoro_models")
LINES = os.environ.get("VOICE_JSON", os.path.join(os.environ["APPDATA"], "Godot", "app_userdata", "sOC Neón y Ceniza", "voice_lines.json"))
LUFS, SR = -16.0, 24000
KLANG = {"es": "es", "en": "en-us", "fr": "fr-fr", "it": "it", "pt_BR": "pt-br"}
# Voz base según el tipo: f femenina, m masculina, g masculina mayor o grave.
BASE = {
    "es": {"f": "ef_dora", "m": "em_alex", "g": "em_santa"},
    "en": {"f": "af_heart", "m": "am_michael", "g": "am_onyx"},
    "fr": {"f": "ff_siwis", "m": "ff_siwis", "g": "ff_siwis"},
    "it": {"f": "if_sara", "m": "im_nicola", "g": "im_nicola"},
    "pt_BR": {"f": "pf_dora", "m": "pm_alex", "g": "pm_santa"},
}
# personaje: (tipo, semitonos, velocidad). Fijo en los 20 casos.
CAST = {
    "narrador": ("m", -1.0, 0.95), "detective": ("f", 0.0, 1.00),
    "rosa": ("f", -1.0, 1.04), "carmen": ("f", -2.0, 0.92), "marta": ("f", 1.0, 0.96), "laura": ("f", 1.5, 0.98),
    "sonia": ("f", -0.5, 1.06), "clara": ("f", -1.5, 1.02), "madame": ("f", -2.0, 0.95),
    "periodista": ("f", 0.5, 1.08), "adler": ("f", -1.0, 0.93), "testigo": ("f", 2.0, 0.92),
    "emilio": ("g", 1.0, 0.92), "nunez": ("g", 0.0, 1.00), "padre": ("g", 1.5, 0.94), "comisario": ("g", -1.5, 0.95),
    "magnate": ("g", -2.0, 0.93), "ruben": ("g", -0.5, 0.96), "contable": ("g", 2.0, 1.02), "vidal": ("g", 0.5, 1.05),
    "tomas": ("m", 0.5, 1.05), "nano": ("m", -2.0, 1.02), "marco": ("m", -1.5, 1.00), "diego": ("m", 2.0, 0.98),
    "kessler": ("m", -0.5, 0.94), "voluntario": ("m", 1.5, 1.08), "chivato": ("m", 1.0, 1.08),
    "corredor": ("m", -1.0, 1.05), "encapuchado": ("g", -2.0, 0.92), "anonimo": ("m", 0.0, 0.92),
    "sospechoso": ("m", 0.5, 0.97), "concejal": ("g", 0.8, 1.06), "letrado": ("m", -0.8, 0.92), "camello": ("m", 1.8, 1.10),
}

def key_of(who, text):
    return hashlib.sha1((who + "|" + text).encode("utf-8")).hexdigest()[:16]

def write_cast():
    import re
    src = open(os.path.join(REPO, "scripts", "Story.gd"), encoding="utf-8").read()
    names = dict(re.findall(r'"(\w+)":\s*\{"name":\s*"([^"]*)"', src))
    out = ["# Reparto de voces", "", "Kokoro TTS (Apache 2.0), generado en local. Sin clonación de personas reales.",
           "Lo escribe `python tools/gen_voces.py --reparto`; los datos están en `tools/gen_voces.py`.", "",
           "| Personaje | " + " | ".join(BASE) + " | Tono (semitonos) | Velocidad |", "|---|" + "---|" * (len(BASE) + 2)]
    for who, (kind, semi, speed) in CAST.items():
        shown = {"narrador": "Narrador", "encapuchado": "Encapuchado (¿?)", "anonimo": "Anónimo (¿?)", "testigo": "Irene (testigo)"}.get(who, names.get(who, who))
        out.append(f"| {shown} | " + " | ".join(f"`{BASE[l][kind]}`" for l in BASE) + f" | {semi:+g} | {speed:.2f} |")
    open(os.path.join(REPO, "licenses", "voces.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")

def main():
    lang = sys.argv[1]
    part, parts = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    limit = int(os.environ.get("LIMIT", "0"))
    if os.name == "nt":                       # prioridad baja: el PC se sigue usando mientras tanto
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
    import numpy as np, onnxruntime as ort, pyloudnorm
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = int(os.environ.get("THREADS", "4"))
    session = ort.InferenceSession(os.path.join(MODELS, "kokoro-v1.0.onnx"), opts, providers=["CPUExecutionProvider"])
    kokoro = Kokoro.from_session(session, os.path.join(MODELS, "voices-v1.0.bin"))
    meter = pyloudnorm.Meter(SR)
    texts = {} if lang == "es" else json.load(open(os.path.join(REPO, "assets", "i18n", f"dlg_{lang}.json"), encoding="utf-8"))
    out = os.path.join(REPO, "assets", "voz", lang)
    os.makedirs(out, exist_ok=True)
    # Huella de lo locutado: si cambia el texto traducido o el reparto, la línea se rehace.
    stamp_path = os.path.join(REPO, "build", "voz", f"{lang}_{part}de{parts}.json")
    os.makedirs(os.path.dirname(stamp_path), exist_ok=True)
    stamps = {}
    folder = os.path.dirname(stamp_path)
    for f in os.listdir(folder):
        if f.startswith(lang + "_"):
            stamps.update(json.load(open(os.path.join(folder, f), encoding="utf-8")))
    mine, done, kept, errors, seconds = {}, 0, 0, 0, 0.0
    lines = [l for i, l in enumerate(json.load(open(LINES, encoding="utf-8"))) if i % parts == part]
    for l in lines:
        who, text = l["who"], l["text"].strip()
        spoken = (text if lang == "es" else texts.get(text, "")).strip()
        if not spoken:
            print("SIN TRADUCCION", who, text[:70], flush=True)
            continue
        kind, semi, speed = CAST[who]
        voice = BASE[lang][kind]
        if lang == "fr" and kind != "f":
            semi -= 2.0                       # una sola voz francesa: los hombres, más graves
        key = key_of(who, text)
        path = os.path.join(out, key + ".ogg")
        stamp = hashlib.sha1(f"{spoken}|{voice}|{semi}|{speed}".encode()).hexdigest()[:12]
        if os.path.exists(path) and stamps.get(key) == stamp:
            mine[key] = stamp
            kept += 1
            continue
        try:
            ratio = 2 ** (semi / 12)
            wave, _ = kokoro.create(spoken, voice=voice, speed=speed / ratio, lang=KLANG[lang])
            wave = np.asarray(wave, dtype="float64")
            if semi:
                wave = resample_poly(wave, 1000, round(1000 * ratio))
            padded = np.pad(wave, (0, max(0, int(SR * 0.45) - len(wave))))
            loud = meter.integrated_loudness(padded)
            gain = 10 ** ((LUFS - loud) / 20) if np.isfinite(loud) else 1.0
            wave = np.tanh(wave * gain * 0.98) if np.max(np.abs(wave * gain)) > 0.98 else wave * gain
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                            "-c:a", "libvorbis", "-q:a", "2", path + ".tmp.ogg"], input=wave.astype("float32").tobytes(), check=True)
            os.replace(path + ".tmp.ogg", path)
            mine[key] = stamp
            done += 1
            seconds += len(wave) / SR
        except Exception as ex:
            errors += 1
            print("ERROR", who, text[:60], ex, flush=True)
        if done % 20 == 0:
            json.dump(mine, open(stamp_path, "w", encoding="utf-8"))
            print(f"{lang} {part}/{parts}: {done} hechas, {kept} ya estaban, {len(lines)} en total", flush=True)
        if limit and done >= limit:
            break
    json.dump(mine, open(stamp_path, "w", encoding="utf-8"))
    print(f"FIN {lang} {part}/{parts}: {done} hechas, {kept} ya estaban, {errors} errores, {seconds / 60:.1f} min de audio", flush=True)

if __name__ == "__main__":
    write_cast() if sys.argv[1] == "--reparto" else main()
