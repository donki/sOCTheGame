# -*- coding: utf-8 -*-
"""Fondos con FLUX Schnell (ComfyUI en marcha). La escena sale de prompts/backgrounds/<clave>.md; el estilo, de aquí.

  python tools/fondos.py --ver [clave ...]   enseña los prompts sin generar
  python tools/fondos.py [clave ...]         genera en build/arte/fondos/ los que falten (o los pedidos, de nuevo)
  SEMILLA=302 python tools/fondos.py plaza   otra semilla

Se miran uno a uno; solo los aprobados pasan a assets/ y entonces se recolocan sus zonas tocables.
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte

ESTILO = ("Background painting from a mature 1990s Japanese anime film, cyberpunk noir detective story, cinematic wide shot, "
          "muted desaturated colors, warm amber light against stormy blue shadows, very restrained neon, fine line art, painted detail. ")
CIERRE = (" Empty place with nobody in it. Every sign, paper, screen and label is blank, without any lettering or numbers. "
          "The lower third of the image is darker and calm.")
# frases de estilo antiguas y cosas que hacen que el modelo escriba letras o logotipos
FUERA = [r"Wide cinematic establishing shot, 16:9(, dark noir graphic-novel illustration)?\.", r'Consistent art style[^.]*\.?',
         r"No people[^.]*\.", r"Lower third[^.]*\.", r"Cinematic, atmospheric, painterly\.", r"(Cyberpunk noir|Noir cyberpunk|Intimate noir|Noir|noir)\.",
         r"High contrast[^.]*\.", r" ?\([\"“][^)]*\)", r",? ?(with )?(a |an )?(faint |faintly )?(snake-and-cup|corporate|modern|gilded|glowing corporate)[^,.]{0,25}(logo|emblem)s?[^,.]*",
         r",? ?with a faint modern logo", r"16:9[.,]?"]


def prompt(clave):
    s = open(f"{arte.RAIZ}/prompts/backgrounds/{clave}.md", encoding="utf8", errors="replace").read()
    t = re.search(r"```\n(.*?)```", s, re.S).group(1).replace("\n", " ")
    for f in FUERA:
        t = re.sub(f, "", t)
    return ESTILO + re.sub(r"\s+", " ", t).strip() + CIERRE


if __name__ == "__main__":
    a = sys.argv[1:]
    ver = "--ver" in a
    a = [x for x in a if x != "--ver"]
    semilla = int(os.environ.get("SEMILLA", "201"))
    a_hacer = a or sorted(os.path.basename(f)[:-3] for f in glob.glob(f"{arte.RAIZ}/prompts/backgrounds/*.md"))
    if not ver:
        arte.textos(prompt(k) for k in a_hacer)
    for k in a_hacer:
        f = f"{arte.RAIZ}/build/arte/fondos/{k}{'' if semilla == 201 else '_%d' % semilla}.png"
        if ver:
            print(k, "|", prompt(k)[len(ESTILO):-len(CIERRE)])
        elif a or not os.path.exists(f):
            arte.genera("flux", f, semilla, "1344x768", prompt(k))
