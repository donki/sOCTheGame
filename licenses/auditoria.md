# Auditoría de licencias — sOC Neón y Ceniza

**Fecha:** 2027-01-01 · **Regla:** lo que no esté claro, se sustituye. No se publica con dudas.

Se ha mirado la fuente original de cada recurso (ficha del modelo, texto de la licencia o condiciones del servicio).

## Resultado

| Recurso | Cantidad | Origen | Licencia | Veredicto |
|---|---|---|---|---|
| Fondos, mapas, menú y portada | 74 | Pollinations, modelo `flux` | El servicio no concede derechos sobre las imágenes | **Sustituir** |
| Retratos | 30 | Pollinations, modelo `flux` | Ídem | **Sustituir** |
| Fotos de pistas | 43 | Pollinations, modelo `flux` | Ídem | **Sustituir** |
| Voces en español | 1.433 | Piper, 4 voces | Mezcla de licencias | **Sustituir** |
| Voces en inglés | 1.433 | Piper, 5 voces | 3 de 5 prohíben el uso comercial | **Sustituir** |
| Ambientes | 46 | stable-audio-open-1.0 | Stability AI Community License, con condiciones | **Sustituir** |
| Efectos | 152 | Kenney, Interface Sounds y RPG Audio | CC0 1.0 | Válido |
| Tipografías | 3 familias | Audiowide, Orbitron, Play | SIL OFL 1.1 | Válido; falta incluir el texto de la OFL |
| Música, campanas, lluvia y truenos | — | Código propio (`Music.gd`, `SplashIntro.gd`, `MainMenu.gd`) | MIT | Válido |
| Iconos, marco y banderas | 7 | Dibujados para el proyecto | MIT | Válido |
| Motor | — | Godot 4.7 | MIT | Válido; su aviso debe figurar en créditos |
| Traducción al inglés | 2.082 textos | Helsinki-NLP/opus-mt-es-en, en local | Apache 2.0 | Válido; pendiente de revisión |
| Ampliación de imágenes | — | Real-ESRGAN | BSD-3-Clause | Válido como herramienta |

## Detalle

### 1. Imágenes
- Todas se pidieron a Pollinations con `model=flux` (`tools/gen_assets.py`, `tools/gen_objects.py`).
- Las condiciones del servicio (versión del 2026-12-25) no dicen de quién son las imágenes ni autorizan su uso
  comercial o redistribución. Solo indican: «Model licences vary; verify before commercial use».
- El servicio no dejó constancia de qué versión de FLUX atendió cada petición, así que no se puede acreditar.
- **Ilustración de la iglesia (`church2.png`) y figuras de la introducción (`people/`):** ya no están en el proyecto
  ni en su historial. La introducción actual usa `splash.png`, que entra en la sustitución general.
- **Destino:** fondos y pistas con FLUX.1 Schnell; retratos con SDXL + IP-Adapter Plus. Todo en local.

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

El narrador inglés usa `hfc_male`. **Destino:** todas las voces se rehacen con Kokoro (Apache 2.0).

### 3. Ambientes
- La licencia deja la propiedad del audio a quien lo genera y permite el uso comercial por debajo de un millón de dólares
  de ingresos anuales, pero **exige registrarse** en Stability AI para ese uso. No consta ese registro.
- **Destino:** pistas de OpenGameArt (CC0 o CC BY) o Pixabay, anotadas en `licenses/credits.csv`.

### 4. Otros hallazgos
- `assets/License.txt` no es un texto: es una imagen PNG con otro nombre. No acredita nada y no debe ir en el paquete.
- `CREDITS.md` está desfasado: cita las fuentes de Kenney, ya retiradas, y no cita las voces ni los ambientes.
- Las descripciones de arte nombran a un director y a un estudio de animación reales. Se quitan al regenerar.

## Fuentes
- Pollinations: https://pollinations.ai/terms
- Fichas de Piper: https://huggingface.co/rhasspy/piper-voices (`MODEL_CARD` de cada voz)
- Stability AI: https://huggingface.co/stabilityai/stable-audio-open-1.0/blob/main/LICENSE.md
- Kokoro: https://huggingface.co/hexgrad/Kokoro-82M
- OPUS-MT: https://huggingface.co/Helsinki-NLP/opus-mt-es-en
- Kenney: https://kenney.nl
