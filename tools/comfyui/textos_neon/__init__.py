"""Guarda y carga textos ya codificados, para no tener T5 y FLUX en memoria a la vez (sOC Neón y Ceniza)."""
import os, re, torch
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "textos")

def ruta(clave):
    assert re.fullmatch(r"[0-9a-f]{16}", clave)
    return os.path.join(DIR, clave + ".pt")

class GuardaTexto:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"texto": ("CONDITIONING",), "clave": ("STRING",)}}
    RETURN_TYPES, FUNCTION, OUTPUT_NODE, CATEGORY = (), "va", True, "neon"
    def va(self, texto, clave):
        limpio = lambda v: torch.from_numpy(v.detach().cpu().float().numpy().copy()) if torch.is_tensor(v) else v  # sin subclases GGUF
        torch.save([[limpio(t), {k: limpio(v) for k, v in d.items()}] for t, d in texto], ruta(clave))
        return {}

class CargaTexto:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"clave": ("STRING",)}}
    RETURN_TYPES, FUNCTION, CATEGORY = ("CONDITIONING",), "va", "neon"
    def va(self, clave):
        return (torch.load(ruta(clave), weights_only=True),)

NODE_CLASS_MAPPINGS = {"GuardaTexto": GuardaTexto, "CargaTexto": CargaTexto}
