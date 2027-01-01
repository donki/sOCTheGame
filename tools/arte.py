# -*- coding: utf-8 -*-
"""Genera el arte con ComfyUI en local (127.0.0.1:8188), sin servicios externos.

  python tools/arte.py flux  <salida.png> <semilla> <ancho>x<alto> "<prompt>"
  python tools/arte.py sdxl  <salida.png> <semilla> <ancho>x<alto> "<prompt>" [referencia.png] [peso]
  python tools/arte.py flux  <salida.png> <semilla> <ancho>x<alto> "<prompt>" <referencia.png> <cambio>

flux con referencia: parte de esa imagen y la cambia en la medida <cambio> (0,5 expresión; 0,8 pose). Conserva
la cara mejor que SDXL + IP-Adapter, que inventaba marcas en la piel e ignoraba la pose (2027-01-01).
flux: FLUX.1 Schnell (Apache 2.0). sdxl: SDXL 1.0 (OpenRAIL++-M) + IP-Adapter Plus (Apache 2.0).
Nunca FLUX Dev ni FaceID. Prompt, semilla y modelo de cada imagen quedan en licenses/arte.json.
"""
import hashlib, json, os, shutil, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMFY = os.environ.get("COMFY", "D:/dev/comfyui")
URL = "http://127.0.0.1:8188"
NEG = ("photo, photorealistic, 3d render, text, letters, watermark, signature, logo, extra fingers, deformed hands, "
       "face marks, facial tattoo, scars, moles, face paint, large earrings, armor, crossed eyes, asymmetric eyes, cleavage, lowres, blurry, multiple people, duplicate")


def n(cls, **inputs):
    return {"class_type": cls, "inputs": inputs}


def grafo(modo, semilla, w, h, prompt, ref=None, peso=0.7):
    if modo == "flux":
        g = {"m": n("UnetLoaderGGUF", unet_name="flux1-schnell-Q4_K_S.gguf"),
             "v": n("VAELoader", vae_name="ae.safetensors"),
             "p": n("CargaTexto", clave=clave(prompt)), "q": n("CargaTexto", clave=clave(""))}
        modelo, vae, pasos, cfg, sampler, sch = ["m", 0], ["v", 0], 4, 1.0, "euler", "simple"
        if ref:
            shutil.copy(ref, f"{COMFY}/input/ref_neon.png")
            g["r"] = n("LoadImage", image="ref_neon.png")
            g["e"] = n("ImageScale", image=["r", 0], upscale_method="lanczos", width=w, height=h, crop="center")
    else:
        g = {"m": n("CheckpointLoaderSimple", ckpt_name="sd_xl_base_1.0.safetensors"),
             "p": n("CLIPTextEncode", clip=["m", 1], text=prompt), "q": n("CLIPTextEncode", clip=["m", 1], text=NEG)}
        modelo, vae, pasos, cfg, sampler, sch = ["m", 0], ["m", 2], 30, 6.0, "dpmpp_2m", "karras"
        if ref:
            shutil.copy(ref, f"{COMFY}/input/ref_neon.png")
            g["r"] = n("LoadImage", image="ref_neon.png")
            g["i"] = n("IPAdapterModelLoader", ipadapter_file="ip-adapter-plus_sdxl_vit-h.safetensors")
            g["cv"] = n("CLIPVisionLoader", clip_name="CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors")
            g["a"] = n("IPAdapterAdvanced", model=modelo, ipadapter=["i", 0], image=["r", 0], clip_vision=["cv", 0],
                       weight=peso, weight_type="linear", combine_embeds="concat", start_at=0.0, end_at=1.0, embeds_scaling="V only")
            modelo = ["a", 0]
    parte = modo == "flux" and ref
    g["l"] = n("VAEEncode", pixels=["e", 0], vae=vae) if parte else n("EmptyLatentImage", width=w, height=h, batch_size=1)
    if parte:
        pasos = 6
    g["k"] = n("KSampler", model=modelo, seed=semilla, steps=pasos, cfg=cfg, sampler_name=sampler, scheduler=sch,
               positive=["p", 0], negative=["q", 0], latent_image=["l", 0], denoise=peso if parte else 1.0)
    g["d"] = n("VAEDecodeTiled", samples=["k", 0], vae=vae, tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8)
    g["s"] = n("SaveImage", images=["d", 0], filename_prefix="neon")
    return g


def clave(texto):
    return hashlib.sha1(texto.encode("utf8")).hexdigest()[:16]


def textos(prompts):
    """Codifica de una vez los textos que falten (nodo propio tools/comfyui/textos_neon, copiado en custom_nodes):
    con 16 GB no caben T5 y FLUX a la vez, y cambiar de modelo en cada imagen triplicaba el tiempo."""
    faltan = [p for p in dict.fromkeys([""] + list(prompts)) if not os.path.exists(f"{COMFY}/textos/{clave(p)}.pt")]
    if faltan:
        g = {"c": n("DualCLIPLoaderGGUF", clip_name1="clip_l.safetensors", clip_name2="t5-v1_1-xxl-encoder-Q4_K_M.gguf", type="flux")}
        for i, p in enumerate(faltan):
            g[f"t{i}"] = n("CLIPTextEncode", clip=["c", 0], text=p)
            g[f"g{i}"] = n("GuardaTexto", texto=[f"t{i}", 0], clave=clave(p))
        t = time.time()
        espera(pide("/prompt", {"prompt": g})["prompt_id"])
        print(f"{len(faltan)} textos  {time.time() - t:.0f} s", flush=True)


def espera(pid):
    while True:
        h = pide("/history/" + pid).get(pid)
        if h and h["status"]["completed"]:
            return h
        if h and h["status"]["status_str"] == "error":
            sys.exit(str(h["status"]["messages"][-1])[:1500])
        time.sleep(2)


def pide(ruta, datos=None):
    r = urllib.request.Request(URL + ruta, json.dumps(datos).encode() if datos else None, {"Content-Type": "application/json"})
    for intento in range(10):            # con poca memoria el servidor tarda en contestar; un encargo no se repite
        try:
            return json.load(urllib.request.urlopen(r, timeout=180 if datos else 60))
        except (TimeoutError, OSError):
            if datos or intento == 9:
                raise
            time.sleep(5)


def genera(modo, salida, semilla, tam, prompt, ref=None, peso=0.7):
    w, h = map(int, tam.split("x"))
    if modo == "flux":
        textos([prompt])
    t = time.time()
    pid = pide("/prompt", {"prompt": grafo(modo, int(semilla), w, h, prompt, ref, float(peso))})["prompt_id"]
    h_ = espera(pid)
    img = h_["outputs"]["s"]["images"][0]
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    shutil.move(f"{COMFY}/output/{img['subfolder']}/{img['filename']}", salida)
    print(f"{salida}  {time.time() - t:.0f} s", flush=True)
    rel = os.path.relpath(os.path.abspath(salida), RAIZ).replace("\\", "/")
    if rel.startswith("assets/"):        # los descartes de build/ no se registran
        reg = f"{RAIZ}/licenses/arte.json"
        d = json.load(open(reg, encoding="utf8")) if os.path.exists(reg) else {}
        d[rel] = {"modelo": "FLUX.1 Schnell (Apache 2.0)" + (" desde referencia" if ref else "") if modo == "flux" else "SDXL 1.0 (OpenRAIL++-M)" + (" + IP-Adapter Plus (Apache 2.0)" if ref else ""),
                  "semilla": int(semilla), "tamano": tam, "prompt": prompt,
                  **({"referencia": os.path.relpath(ref, RAIZ).replace("\\", "/"), "peso": float(peso)} if ref else {})}
        json.dump(d, open(reg, "w", encoding="utf8"), ensure_ascii=False, indent=1, sort_keys=True)


def genera_lote(trabajos, tam, al_guardar=None):
    """trabajos: [(salida, semilla, prompt)], con FLUX. Muestrea todas con el modelo cargado una sola vez y después las decodifica:
    de una en una, cada imagen perdía 5 minutos recargando FLUX para 20 segundos de trabajo (2027-01-01)."""
    w, h = map(int, tam.split("x"))
    textos([p for _, _, p in trabajos])
    g = {"m": n("UnetLoaderGGUF", unet_name="flux1-schnell-Q4_K_S.gguf"), "q": n("CargaTexto", clave=clave("")),
         "l": n("EmptyLatentImage", width=w, height=h, batch_size=1)}
    for i, (_, semilla, prompt) in enumerate(trabajos):
        g[f"p{i}"] = n("CargaTexto", clave=clave(prompt))
        g[f"k{i}"] = n("KSampler", model=["m", 0], seed=int(semilla), steps=4, cfg=1.0, sampler_name="euler", scheduler="simple",
                       positive=[f"p{i}", 0], negative=["q", 0], latent_image=["l", 0], denoise=1.0)
        g[f"s{i}"] = n("SaveLatent", samples=[f"k{i}", 0], filename_prefix="neonlote")
    t = time.time()
    hechas = espera(pide("/prompt", {"prompt": g})["prompt_id"])["outputs"]
    print(f"{len(trabajos)} pintadas  {time.time() - t:.0f} s", flush=True)
    g = {"v": n("VAELoader", vae_name="ae.safetensors")}
    for i in range(len(trabajos)):
        f = hechas[f"s{i}"]["latents"][0]
        shutil.move(f"{COMFY}/output/{f['subfolder']}/{f['filename']}", f"{COMFY}/input/neonlote_{i}.latent")
        g[f"c{i}"] = n("LoadLatent", latent=f"neonlote_{i}.latent")
        g[f"d{i}"] = n("VAEDecodeTiled", samples=[f"c{i}", 0], vae=["v", 0], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8)
        g[f"s{i}"] = n("SaveImage", images=[f"d{i}", 0], filename_prefix="neon")
    fin = espera(pide("/prompt", {"prompt": g})["prompt_id"])["outputs"]
    for i, (salida, semilla, prompt) in enumerate(trabajos):
        f = fin[f"s{i}"]["images"][0]
        os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
        shutil.move(f"{COMFY}/output/{f['subfolder']}/{f['filename']}", salida)
        os.remove(f"{COMFY}/input/neonlote_{i}.latent")
        if al_guardar:
            al_guardar(salida, semilla, prompt)
    print(f"{len(trabajos)} guardadas  {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    genera(*sys.argv[1:])
