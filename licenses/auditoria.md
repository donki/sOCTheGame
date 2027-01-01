# Auditoría de licencias — sOC Neón y Ceniza

**Fecha:** 2027-01-01 · **Regla:** lo que no esté claro, se sustituye. No se publica con dudas.

Se ha mirado la fuente original de cada recurso (ficha del modelo, texto de la licencia o condiciones del servicio).

## Estado a 2027-01-01: todo sustituido

Desde la versión 2027.01.01.5. Las anteriores todavía llevaban los fondos de Pollinations: no se publican.

| Recurso | Cantidad | Antes | Ahora | Licencia |
|---|---|---|---|---|
| Fondos, mapas, menú y portada | 74 | Pollinations, sin derechos acreditados | FLUX.1 Schnell en local, ampliados con Real-ESRGAN | Apache 2.0 y BSD-3-Clause |
| Retratos y fotos de pistas | 37 y 43 | Pollinations, sin derechos acreditados | FLUX.1 Schnell en local | Apache 2.0 |
| Voces | Ver `voces.md` | Piper, varias no comerciales | Kokoro en local | Apache 2.0 |
| Ambientes | 46 | stable-audio-open-1.0, con condiciones | Síntesis propia, Kenney y voces del juego | MIT, CC0, Apache 2.0 |
| Efectos | 152 | Kenney | Sin cambios | CC0 1.0 |
| Tipografías | 3 familias | Audiowide, Orbitron, Play | Con su texto en `tipografias/` | SIL OFL 1.1 |
| Música, iconos, marco y banderas | — | Propio | Sin cambios | MIT |
| Motor | — | Godot 4.7 | Aviso en `CREDITS.md` | MIT |
| Traducción al inglés | 2.082 textos | OPUS-MT en local | Sin cambios; pendiente de revisión | Apache 2.0 |

Los apartados siguientes explican por qué se cambió cada cosa.

## Detalle

### 1. Imágenes
- Todas se pidieron a Pollinations con `model=flux` (`tools/gen_assets.py`, `tools/gen_objects.py`).
- Las condiciones del servicio (versión del 2026-12-25) no dicen de quién son las imágenes ni autorizan su uso
  comercial o redistribución. Solo indican: «Model licences vary; verify before commercial use».
- El servicio no dejó constancia de qué versión de FLUX atendió cada petición, así que no se puede acreditar.
- **Ilustración de la iglesia (`church2.png`) y figuras de la introducción (`people/`):** ya no están en el proyecto
  ni en su historial. La introducción actual usa `splash.png`, que entra en la sustitución general.
- **Hecho:** retratos, pistas y fondos con FLUX.1 Schnell en local.

### 2. Voces Piper

| Voz | Datos de entrenamiento | Base del ajuste | Uso comercial |
|---|---|---|---|
| es_ES-davefx-medium | CC0 | rdh (CC0) | Sí |
| es_MX-ald-medium | Unlicense | rdh (CC0) | Sí |
| es_ES-sharvard-medium | CC BY 3.0 | hifi_tts_92 | Con atribución; base no comprobada |
| es_MX-claude-high | Apache 2.0 según la ficha | No consta | No acreditado |
| en_US-amy-medium | «See URL» | hifi_tts_92 | No acreditado |
| en_US-joe-medium | CC0 | rdh (CC0) | Sí |
| en_US-hfc_female-medium | **CC BY-NC-SA 4.0** | hifi_tts_92 | **No** |
| en_US-hfc_male-medium | **CC BY-NC-SA 4.0** | rdh (CC0) | **No** |
| en_US-ryan-high | **CC BY-NC-SA 4.0** | Desde cero | **No** |

El narrador inglés usa `hfc_male`. **Hecho:** todas las voces se rehicieron con Kokoro (Apache 2.0).

### 3. Ambientes
- La licencia deja la propiedad del audio a quien lo genera y permite el uso comercial por debajo de un millón de dólares
  de ingresos anuales, pero **exige registrarse** en Stability AI para ese uso. No consta ese registro.
- **Hecho:** las 46 se sintetizan con `tools/gen_ambience.py`; no queda ninguna de las anteriores.

### 4. Otros hallazgos
- `assets/License.txt` era una imagen PNG con otro nombre: retirado.
- `CREDITS.md` reescrito.

## Fuentes
- Pollinations: https://pollinations.ai/terms
- Fichas de Piper: https://huggingface.co/rhasspy/piper-voices (`MODEL_CARD` de cada voz)
- Stability AI: https://huggingface.co/stabilityai/stable-audio-open-1.0/blob/main/LICENSE.md
- Kokoro: https://huggingface.co/hexgrad/Kokoro-82M
- OPUS-MT: https://huggingface.co/Helsinki-NLP/opus-mt-es-en
- Kenney: https://kenney.nl
