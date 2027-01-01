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

ESTILO = ("Hand-painted background from a mature 1990s animated film, noir detective story in an old European port city, cinematic wide "
          "shot, muted desaturated colors, warm amber light against stormy blue shadows, fine line art, painted detail. ")
CIERRE = " Deserted place. Plain bare walls, unmarked surfaces. The lower third of the image is darker and calm."
# lo que hacía que el modelo pintara rótulos y carteles inventados (se vio en la primera tanda, 2027-01-01)
CAMBIOS = [(r"(buzzing |glowing )?neon (beer )?signs?", "plain warm lamps"), (r"cyberpunk|neon megacity", "city"), (r"neon", "city-light"),
           (r"holographic billboards", "lit windows"), (r"(framed )?(law |legal )?diplomas and certificates", "framed landscape paintings"),
           (r"[^,.]*(posters|billboards|flyers|chalkboard|bulletins|mugshots|news clippings|leaflets)[^,.]*", "pinned blank sheets"),
           (r"[^,.]*illuminated sign[^,.]*", "a distant lamp glowing far down the alley"), (r"highway lamps and overhead signs", "highway lamps"),
           (r"[^,.]*(illegible|corporate emblem|emblem|logo)[^,.]*", "a softly lit blank panel"), (r"numbered ", "")]
# frases de estilo antiguas y cosas que hacen que el modelo escriba letras o logotipos
FUERA = [r"Wide cinematic establishing shot, 16:9(, dark noir graphic-novel illustration)?\.", r'Consistent art style[^.]*\.?',
         r"No people[^.]*\.", r"Lower third[^.]*\.", r"Cinematic, atmospheric, painterly\.", r"(Cyberpunk noir|Noir cyberpunk|Intimate noir|Noir|noir)\.",
         r"High contrast[^.]*\.", r" ?\([\"“][^)]*\)", r",? ?(with )?(a |an )?(faint |faintly )?(snake-and-cup|corporate|modern|gilded|glowing corporate)[^,.]{0,25}(logo|emblem)s?[^,.]*",
         r",? ?with a faint modern logo", r"16:9[.,]?"]


# escenas que a la primera salieron mal: (descripción que sustituye a la del fichero, añadido)
CIUDAD = " The distant city is made of plain invented flat-roofed office blocks, without spires or famous towers."
EXTRA = {
    "azotea_nyxos": ("", CIUDAD),
    "consejo": ("An opulent boardroom at night, warm and dry indoors: a long polished mahogany table with twelve empty leather chairs, wood "
                "panelled walls and a plain coffered ceiling, one wide closed window with raindrops on the glass. Cold power and secrecy.", CIUDAD),
    "despacho_abogado": ("The elegant, cold office of a powerful lawyer at night: a huge lacquered dark-wood desk facing two austere chairs, "
                         "floor-to-ceiling shelves of uniform plain leather volumes behind glass, a single sculptural lamp, tall windows "
                         "with closed heavy curtains. Imposing, frosty, severe.", ""),
    "despacho_concejal": ("The office of a town councillor at night: a heavy old desk with a leather blotter and a pen stand, a plain dark red "
                          "flag draped on a pole in the corner, a plain carved wooden shield on the wall, glass-fronted cabinets of bound "
                          "volumes, a green-shaded lamp and a carafe of water. Formal, self-important, stuffy.", ""),
    "despacho_rrpp": ("The modern office of a communications executive at night: a wall of softly glowing screens showing smooth abstract "
                      "colour gradients, a cork board with plain colour swatches and fabric samples, a sleek desk with coloured markers in a "
                      "cup, designer lamps. Trendy, glossy, manipulative.", ""),
    "hospital": ("A dim old hospital ward at night, dry indoors with an intact plain white ceiling: two rows of empty iron beds with clean "
                 "sheets, drip stands, a long window with raindrops on the glass and blurred town lights beyond, one night lamp. Sterile, lonely.", ""),
    "laboratorio": ("A sleek pharmaceutical laboratory at night, a closed windowless indoor room with a low white ceiling and light panels: "
                    "stainless steel benches, racks of softly glowing vials, glass cabinets, machines, cold white and teal light. Sterile menace.", ""),
    "mansion": ("The dry indoor hall of an old aristocratic mansion at night: dark wood panelling and ceiling, a few old portraits in "
                "gilded frames, a grand staircase, one chandelier, tall closed stained-glass windows glowing pale blue from a flash outside. "
                "Opulent, cold, menacing.", ""),
    "muelle": ("An old rain-soaked cargo dock at night: dead cranes, stacks of plain rusty shipping containers without markings, amber lights "
               "reflected in oily puddles, an old boxy black delivery van from the 1970s seen from behind with its tail lights on, drizzle and mist.", ""),
    "oficina": ("A vast open-plan office at night, indoors: rows of empty desks with glowing blank monitors, glass partitions, low ceiling with "
                "light panels, a long window, cold blue light. Sterile corporate power.", CIUDAD),
    "piso_diego": ("A small messy apartment of an exhausted insomniac at night: unmade bed, pill bottles on the bedside table, one old television "
                   "glowing blue, clothes on the floor, rain on the window, outside only tiled roofs and chimneys of an old town.", ""),
    "puerto_pesca": ("The small quay of a fishing village on a calm dark night: three wooden fishing boats moored along a stone jetty, heaps of "
                     "nets and buoys, fish crates and coils of rope, a rusty capstan, a small white lighthouse with a lit lantern on the far "
                     "headland, a single lamp on a post. Salt-worn, quiet, humble.", ""),
    "redaccion": ("A chaotic old newspaper newsroom at night: rows of cluttered wooden desks with typewriters and old blank monitors, stacks of "
                  "paper, cigarette smoke haze, warm desk lamps, a big window with rain on the glass and only dark tiled roofs beyond.", ""),
    "tienda_dealer": ("The shabby front room of a run-down corner shop at night: half-empty grimy wooden shelves with a few plain cardboard "
                      "boxes and unlabelled dusty jars, a scratched wooden counter with an old mechanical till, a dirty fluorescent tube "
                      "giving sickly yellow light, a bead curtain half-revealing a dark back room, stained walls, cracked floor.", ""),
    "ciudad2": ("The downtown of a colder, greyer city at night in heavy rain: wide empty avenue between massive plain brutalist concrete "
                "blocks with flat roofs and rows of dim windows, blue-grey mist, wet asphalt, a few street lamps, no shops.", ""),
    "clinica_clausurada": ("An abandoned, shut-down clinic room at night: windows covered with bare wooden planks, peeling paint, intact "
                           "water-stained ceiling, an overturned gurney and a toppled wheelchair, dust and fallen plaster on the floor, "
                           "red and white tape across a doorway, pale light leaking between the planks.", ""),
    "comedor": ("The dining hall of a charity soup kitchen at night, dry indoors: long folding tables and plastic chairs, a steel serving "
                "counter with steaming pots, worn linoleum floor, hanging lamps, cardboard boxes of food against the wall, a faded mural "
                "of open hands, dark windows. Humble, tired, humane.", ""),
    "casa_marta": ("Interior of a small empty apartment at night, the home of a missing woman: worn sofa, a cold cup of tea on the low "
                   "table, an unmade bed seen through a doorway, one framed landscape on a shelf, scattered sheets of paper, rain on the "
                   "window behind half-open blinds. Intimate, melancholic.", ""),
}


# los mapas: el juego les pone encima los nombres y los pines, así que solo hace falta el dibujo, sin letras
ESTILO_MAPA = ("Hand-painted illustrated map seen straight from above, from a mature 1990s animated film, old investigation map, fine ink line art, "
               "muted deep blues and greys with small warm amber lights, aged paper texture, unlabelled, blank. ")
MAPAS = {
    "mapa": "A small old European town district at night: winding cobbled streets, a central square, tightly packed tiled rooftops, a large church "
            "with a bell tower at the top center, a small park beside it, a canal along one edge, open plain areas between the blocks.",
    "mapa_centro": "The business district of a city at night: a tight regular grid of wide avenues and plain flat-roofed office blocks seen from "
                   "above, one larger tower block in the middle, two paved plazas, an elevated ring road, open plain areas between the blocks.",
    "mapa_ciudad2": "A colder, larger city at night: long straight avenues, massive rectangular concrete blocks, a wide river with three bridges, "
                    "a big railway station with its tracks, ring roads, open plain areas between the blocks.",
    "mapa_costa": "A rocky coast at night: dark sea with fine wave lines on the left, a fishing village around a small harbour, a lighthouse on a "
                  "headland, a coastal road, cliffs, a large lone building by the sea, pine woods, open plain areas.",
    "mapa_montana": "A snowy mountain valley at night: a small village with a chapel, a winding road, pine forests, a large lone building higher up, "
                    "a tiny cabin among the trees, ridges and peaks drawn with fine hatching, open plain snow areas.",
}


def prompt(clave):
    if clave in MAPAS:
        return ESTILO_MAPA + MAPAS[clave]
    s = open(f"{arte.RAIZ}/prompts/backgrounds/{clave}.md", encoding="utf8", errors="replace").read()
    t = re.search(r"```\n(.*?)```", s, re.S).group(1).replace("\n", " ")
    for f in FUERA:
        t = re.sub(f, "", t)
    for a, b in CAMBIOS:
        t = re.sub(a, b, t, flags=re.I)
    return ESTILO + re.sub(r"\s+", " ", EXTRA.get(clave, ("", ""))[0] or t).strip() + EXTRA.get(clave, ("", ""))[1] + CIERRE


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
