# -*- coding: utf-8 -*-
"""Fotos de las pistas con FLUX Schnell (ComfyUI en marcha). Sustituye a gen_objects.py, que usaba Pollinations.

  python tools/pistas.py              genera en build/arte/pistas/ las que falten
  python tools/pistas.py <slug> ...   repite esas (SEMILLA=702 para otra versión)
  python tools/pistas.py --instala    pasa a assets/objects/ las revisadas y las apunta en licenses/arte.json

El slug es el título de la pista, como lo calcula Global.clue_slug(). Se miran una a una antes de instalar.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arte

SEMILLA, TAM = int(os.environ.get("SEMILLA", 701)), "768x768"
ESTILO = ("Hand-painted still from a mature 1990s animated film, noir detective story, muted desaturated colors, fine line art, painted detail. "
          "Close-up of a police evidence item, centered, dark surroundings, warm amber lamp light with a cold blue rim light. ")
ESCENA = ("Hand-painted still from a mature 1990s animated film, noir detective story, muted desaturated colors, fine line art, painted detail, "
          "cold blue night shadows with a little warm light. ")      # sin lámpara ni «objeto»: las escenas salían con una mesa delante
CIERRE = " Nobody in the picture. Unmarked surfaces; any writing is only tiny blurred pen strokes."
PISTAS = {          # con * delante, estilo de escena en vez de objeto sobre una mesa
    "la-cita-sin-nombre": "An open leather personal diary on a desk, both pages almost empty, one single short line of handwriting, a fountain pen beside it.",
    "el-panuelo": "A crumpled white cloth handkerchief with a small embroidered border, lying on wet stone steps.",
    "la-agenda-de-misas": "An old worn black prayer book lying open, a folded sheet of paper tucked between its pages, a rosary beside it.",
    "el-soplo-anonimo": "A creased letter half out of a plain torn envelope on a dark table, under a desk lamp.",
    "las-tres-campanas": "Three old bronze church bells displayed on wooden stands like trophies in a dark room.",
    "la-marca-del-gremio": "A heavy brass seal stamp lying on its side, its round face engraved with a simple balance scale, next to red wax.",
    "el-metodo-heredado": "A fresh round blob of red sealing wax pressed on a folded blank parchment, still glossy.",
    "el-libro-de-envios": "A big old warehouse ledger lying open, ruled columns with faint pen strokes, a brass desk lamp and a coil of rope.",
    "la-lista-de-clientes": "A single sheet of paper covered with rows of tiny dots and dashes like a cipher, under a magnifying glass.",
    "el-sello-de-la-casa": "An elegant cream card in a black envelope closed with a golden wax seal, on dark velvet.",
    "el-cuaderno-de-pujas": "A small worn pocket notebook half hidden under loose papers, next to a wooden auction gavel.",
    "los-pagos": "A long printed paper sheet with blurred columns, several lines marked with a yellow highlighter, a calculator beside it.",
    "el-farmaco-somnia": "A small plain glass medicine vial with pale blue liquid and a smooth clean surface, beside a thin glass tube of dark red blood closed with a cork, on a steel tray.",
    "los-blisters-vacios": "An open wooden bedside drawer filled with many crumpled used silver foil blister packs, every bubble burst open and hollow, torn foil, not a single pill left.",
    "ensayos-con-personas": "A tall stack of thick manila folders tied with string on a table, a stethoscope lying on top.",
    "el-consentimiento-falso": "A stack of forms on a desk with an ink signature scribble at the bottom, a fountain pen and a round rubber stamp.",
    "n-p-nyxos-pharma": "Plain sealed cardboard boxes stacked in an abandoned clinic room, one open and showing rows of small glass vials.",
    "la-marca-nyxos": "A laboratory rack holding neat rows of identical glass ampoules with plain blue caps, glowing faintly.",
    "el-albaran-interno": "A carbon-copy delivery slip on a clipboard, one line circled in red pencil, resting on a cardboard box.",
    "el-lote-humano": "A guard's thick logbook open on a metal table, a torch and a bunch of keys lying on it.",
    "el-memorandum-interno": "A single white sheet of paper lying exactly in the middle of an empty black desk, a cold lamp above it.",
    "el-codigo-del-proyecto": "A closed grey folder with a large smeared red ink stamp across its cover, closed with a metal clasp.",
    "los-desaparecidos-del-sur": "An old thick town registry book lying open, yellowed pages with faint ruled lines, a dried flower between them.",
    "el-sanatorio-de-lo-alto": "*Wide distant view of one lonely old sanatorium on top of a bare hill at night, smoke rising from its tall chimney, a single lit window, dark sky with clouds.",
    "el-acta-secreta": "A document folder with a black ribbon and a wax seal lying open on a polished boardroom table, blurred pages.",
    "el-acta-incompleta": "A sheet of paper on a desk with a large piece roughly torn out of its middle, ragged edges.",
    "la-votacion-del-consejo": "A sheet with two columns of hand-drawn tick marks on a polished table, twelve small black voting balls in a wooden bowl.",
    "la-grabadora-oculta": "*View from below the underside of a polished wooden table, a tiny black voice recorder stuck there with two strips of silver tape, one tiny red light on, chair legs in the background.",
    "el-detalle-del-callejon": "*Extreme close-up of an old brick wall, a small simple snake emblem with head and tongue chiselled into one brick, wet with rain, side light.",
    "el-reflejo-en-el-charco": "*Looking down at a large rain puddle on a cobbled street at night, the water mirrors the upside-down blurred silhouette of a person in a long coat under a street lamp, raindrop ripples.",
    "la-taza-a-medias": "A half-full white cup of cold black coffee on a saucer on a small side table, round coffee stains on the wood, blank papers around it.",
    "el-registro-tachado": "An open register book on a counter, several lines heavily crossed out with black ink.",
    "cera-fresca": "A row of votive candles on an iron stand in a dark chapel, fresh wax dripping, one just blown out and smoking.",
    "el-cuadro-torcido": "*An old room wall with dark green wallpaper, one small framed landscape painting hanging strongly tilted to the left, next to it an empty bright rectangle of unfaded wallpaper with a bare nail.",
    "aranazos-en-la-reja": "*Extreme close-up of two thick rusty iron bars, the paint scraped away by many long parallel fingernail scratches showing bright bare metal, black darkness behind.",
    "el-lacre-en-el-suelo": "*Close-up of a small round flat drop of hardened dark red sealing wax stuck on grey stone floor tiles, the first step of a stone staircase behind it, low side light.",
    "el-informe-corregido": "A typed report page with blurred lines, one line struck through in red ink and a handwritten scribble above it, on a steel counter.",
    "el-coche-sin-matricula": "A black luxury car from the 1970s seen from behind on a wet street at night, a smooth empty bumper, steam rising.",
    "el-post-it-garabateado": "One small yellow sticky note with a short pen scribble stuck on the edge of an old computer monitor.",
    "la-barca-de-mas": "*A small empty wooden rowing boat tied to a wooden dock on dark water at night, seen from above, new brown leather straps and a folded grey tarpaulin lying on its bottom boards.",
    "el-mismo-cartel": "*Low angle view of a weathered stone building facade at night, a big round bronze emblem of a coiled snake fixed on the wall above a closed door, rain.",
    "la-tarjeta-olvidada": "One small flat rectangular ivory card with a thin gold edge lying flat on a wet wooden bar counter, an empty whisky glass next to it, dark blurred background.",
    "la-escalera-a-la-azotea": "*Close view of dusty wooden stair steps going up, clear shoe footprints pressed in the thick grey dust on every step, a half-open door with night sky at the top.",
}


def main(args):
    salida = f"{arte.RAIZ}/build/arte/pistas"
    notas = f"{salida}/semillas.json"
    semillas = json.load(open(notas, encoding="utf8")) if os.path.exists(notas) else {}
    texto = lambda s: (ESCENA + PISTAS[s][1:] if PISTAS[s][0] == "*" else ESTILO + PISTAS[s]) + CIERRE
    if args == ["--instala"]:
        reg = f"{arte.RAIZ}/licenses/arte.json"
        d = json.load(open(reg, encoding="utf8"))
        for s in PISTAS:
            shutil.copy(f"{salida}/{s}.png", f"{arte.RAIZ}/assets/objects/{s}.png")
            d[f"assets/objects/{s}.png"] = {"modelo": "FLUX.1 Schnell (Apache 2.0)", "tamano": TAM, **semillas[s]}
        json.dump(d, open(reg, "w", encoding="utf8"), ensure_ascii=False, indent=1, sort_keys=True)
        return print(len(PISTAS), "instaladas")
    lista = args or [s for s in PISTAS if s not in semillas or not os.path.exists(f"{salida}/{s}.png")]
    def apunta(ruta, semilla, prompt):
        semillas[os.path.basename(ruta)[:-4]] = {"semilla": semilla, "prompt": prompt}
        json.dump(semillas, open(notas, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    for k in range(0, len(lista), 13):       # en tandas, para no perderlo todo si algo falla
        arte.genera_lote([(f"{salida}/{s}.png", SEMILLA, texto(s)) for s in lista[k:k + 13]], TAM, apunta)


if __name__ == "__main__":
    main(sys.argv[1:])
