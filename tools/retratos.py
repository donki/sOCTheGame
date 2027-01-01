# -*- coding: utf-8 -*-
"""Hojas de referencia del reparto con FLUX Schnell (ComfyUI en marcha), todas con el mismo estilo que la de Lucía.

  python tools/retratos.py [clave ...]     genera en build/arte/reparto/ las que falten (o las pedidas, de nuevo)
  SEMILLA=302 python tools/retratos.py bru otra semilla

Se miran una a una y solo las aprobadas pasan a assets/.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte

ESTILO = ("Still frame from a mature 1990s Japanese anime film, cinematic noir mood, muted desaturated colors, thin delicate "
          "line art, soft two-tone cel shading. Waist-up portrait with headroom, one single person facing the viewer, mouth closed. ")
CIERRE = " Even soft frontal light, plain flat dark slate blue background, no text, no lettering."
# Lucía: el mismo texto de su hoja (assets/referencias/lucia.png) con la expresión y el encuadre cambiados
LUCIA = ("Still frame from a mature 1990s Japanese anime film, cinematic noir mood, muted desaturated colors, thin delicate line art, "
         "soft two-tone cel shading. Waist-up portrait with headroom, one woman facing the viewer, %s. Lucía Vega, tall elegant modern "
         "detective aged 35, mature face, slender nose. Golden blonde %s, calm green eyes, strong eyebrows, almost no makeup, matte muted "
         "brown-rose lips. Fitted long midnight-blue trench coat, thin glowing cyan neon piping along the edge of the collar, fine black "
         "turtleneck sweater, tiny silver stud earrings. Even neutral frontal light, plain flat dark slate blue background, symmetrical face.")
SUELTO = "shoulder-length loose hair with soft waves"
COLETA = "hair tied up in a high ponytail, a few loose strands"
POSES = {
    "detective": LUCIA % ("closed lips and a calm, dry look, arms relaxed at her sides", SUELTO),
    "detective_ceja": LUCIA % ("closed lips, disbelieving look, one eyebrow arched high and the other eyebrow low", SUELTO),
    "detective_sonrisa": LUCIA % ("closed lips, smirking, amused confident smile with one corner of the lips raised, relaxed eyebrows", SUELTO),
    "detective_brazos": LUCIA % ("closed lips, arms firmly crossed over her chest, listening with a calm serious look", SUELTO),
    "detective_coleta": LUCIA % ("closed lips and an alert determined look", COLETA),
}
REPARTO = {
    "emilio": "A 75 year old man, slightly hunched, white moustache, round glasses, dark wool beret, worn brown overcoat and knitted grey scarf, warm but frightened uneasy eyes.",
    "rosa": "A 68 year old working-class woman, honest deeply lined face, grey hair pulled back in a bun, green dress under a knitted cardigan, headscarf resting over her shoulders, watchful and sincere.",
    "tomas": "A 55 year old corner-shop grocer, balding with grey hair at the sides, grey stubble, tired kind brown eyes, plain dark green apron over a checked shirt, slight friendly look.",
    "carmen": "A dignified 80 year old woman, snow-white hair pinned in a neat bun, deeply lined wise face, dark heavy shawl, small antique brooch, piercing knowing eyes, faint secretive smile.",
    "nunez": "A 50 year old police sergeant, weary guarded face, thick dark moustache, short greying hair, plain dark navy police uniform shirt and jacket, top button undone.",
    "marta": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A 34 year old woman, shoulder-length wavy dark brown hair parted on one side, forehead visible, gentle thoughtful hazel eyes, camel coat, white patterned scarf, calm and a little melancholic.",
    "laura": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A grieving woman in her thirties, straight dark brown hair tied back, forehead visible, tired eyes with dark circles, buttoned burgundy knitted cardigan with a round collar, sorrowful and dignified.",
    "padre": "A 65 year old priest, gaunt guilt-ridden face, thin grey hair, kind haunted eyes, black cassock with white clerical collar.",
    "vidal": "A 45 year old charity administrator, slicked-back chestnut hair, clean-shaven, polished empty smile, cold eyes, light grey tailored suit with a burgundy tie.",
    "comisario": "A 55 year old police commissioner, heavyset, square jaw, short iron-grey hair, trimmed grey beard, dark formal police dress uniform with plain silver buttons, arrogant hard stare.",
    "magnate": "A 62 year old tycoon, tall and very thin, long narrow clean-shaven face, slicked-back pure white hair, sharp cheekbones, black tuxedo with bow tie, large signet ring, ice-cold refined smile.",
    "nano": "A 38 year old burly bartender, shaved head, broken nose, simple faded geometric tattoo on his neck, dark grey work shirt, mean distrustful look.",
    "periodista": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A 36 year old investigative journalist, short black bob hair tucked behind her ears, forehead visible, thin silver glasses, olive green raincoat, determined intelligent stare.",
    "corredor": "A 50 year old gaunt man with a pale narrow face, plain black fedora hat casting a shadow over his grey eyes, black high-buttoned coat, hands not visible, cold unreadable expression.",
    "madame": "A 56 year old society hostess, upswept silver hair, pearl necklace and large earrings, high-necked dark plum evening gown with long sleeves, cold predatory smile.",
    "chivato": "A 43 year old wiry street informant, flat tweed cap, stubble, darting anxious eyes, worn brown jacket, twitchy face.",
    "voluntario": "A 23 year old man, thin and pale, damp tousled brown hair, beads of sweat on his brow, guilty sideways glance, plain orange volunteer vest over a worn grey hoodie, blank lanyard.",
    "contable": "Shoulders-up close portrait of a 48 year old accountant, thinning grey hair combed flat, wire-rimmed glasses, dark circles under tired brown eyes, plain rumpled brown suit with loosened dark tie, sweating, arms at his sides.",
    "diego": "A 28 year old man, gentle tired face, messy dark blond hair, green eyes, dark circles under his eyes, unshaven, faded teal hoodie, fragile and kind.",
    "sonia": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A 39 year old forensic doctor, curly auburn hair tied back, forehead visible, thin round glasses, freckles, plain green surgical scrubs, wry confident smile.",
    "clara": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A 38 year old defense lawyer, sleek long straight black hair parted in the middle, forehead visible, dark brown eyes, charcoal tailored blazer over a white blouse, knowing half-smile, poised and formidable.",
    "ruben": "A 66 year old retired police inspector, weathered lined face, neat grey moustache, short grey hair, tired wise kind eyes, rumpled brown coat over a shirt and loosened tie.",
    "marco": "A 35 year old private security guard, dark buzz cut, short stubble, plain black uniform shirt, bare ears, conflicted guilty expression, brown eyes.",
    "kessler": "A 54 year old physician, thin-rimmed glasses, receding sandy hair, sweaty nervous guilty look, white doctor's coat over a shirt and tie.",
    "adler": "Shoulders-up close portrait of a 60 year old woman, elegant old lady scientist, feminine face with fine wrinkles, lipstick, chin-length smooth silver bob haircut, pearl earrings, white lab coat over a black high-collar blouse, cold superior smile, ruthless intelligent grey eyes.",
    "testigo": "Shoulders-up close portrait, tall adult woman with realistic adult proportions, mature angular face, slender nose, small eyes. A 27 year old woman, short messy chestnut hair, pale tired face with hollow cheeks, frightened but resolute hazel eyes, grey wool blanket around her shoulders over a plain pale blue sweater.",
    "sospechoso": "A 40 year old man with a hard jaw and stubble, black messy hair, half of his face in shadow and the other half clearly lit, dark brown coat with the collar turned up, evasive sideways look.",
    "concejal": "A 54 year old overweight city councillor, clean-shaven round face with double chin, thinning brown hair combed over, navy suit with a plain green tie, offended nervous look, brown eyes.",
    "letrado": "A 47 year old corporate lawyer, smooth elegant face, black hair with grey temples, rimless glasses, black suit, black shirt, thin silver tie, polite soulless smile.",
    "camello": "A 26 year old petty street dealer, skinny, bleached short hair, chipped tooth hidden by closed mouth, mustard yellow puffer jacket, sweaty and scared look.",
    "encapuchado": "Shoulders-up figure in an elegant dark purple hooded coat with the collar up, hood raised, face completely lost in black shadow, pale blue rim light outlining the hood and shoulders, arms not visible, threatening and anonymous.",
    "anonimo": "A figure in a plain grey rain hood, face completely lost in black shadow under the hood, one gloved hand holding a blank unmarked envelope, faint cold rim light.",
}

if __name__ == "__main__":
    pedidas = sys.argv[1:]
    semilla = int(os.environ.get("SEMILLA", "201"))
    todos = {**POSES, **{k: ESTILO + v + CIERRE for k, v in REPARTO.items()}}
    arte.textos(todos[k] for k in pedidas or todos)
    for k in pedidas or todos:
        f = f"{arte.RAIZ}/build/arte/reparto/{k}{'' if semilla == 201 else '_%d' % semilla}.png"
        if pedidas or not os.path.exists(f):
            arte.genera("flux", f, semilla, "896x1152", todos[k])
