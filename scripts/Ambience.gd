extends Node
## Capa de PAISAJE SONORO por localización (autoload `Ambience`).
##
## Reproduce, en bucle y por debajo de la música generativa (`Music`), la cama de
## ambiente del lugar actual (lluvia, pasos, zumbido de nevera, oleaje…), generada
## en local con stable-audio-open (ver `tools/gen_ambience.py` + `tools/pack_ambientes.py`,
## ADR-051). Los ficheros viven en `res://assets/ambient/<id>.wav`.
##
## Uso:
##   Ambience.play_place("comisaria")   # por CLAVE de fondo (Story.BGS) — resuelve al arquetipo
##   Ambience.play_map(Story.chapter_map())  # cama del mapa según la región del capítulo
##   Ambience.stop()
##
## Diseño: dos reproductores que hacen CROSSFADE (sin cortes) al cambiar de lugar.
## El volumen sigue el ajuste `music_volume` de Global y se asienta bajo la música
## (`BASE_DB`). Persiste entre escenas (es autoload); si el lugar no cambia, no hace nada.

const DIR := "res://assets/ambient/"
const BASE_DB := -9.0          # la cama se asienta por debajo de la música
const FADE := 1.6              # segundos de crossfade

# Clave de fondo (Story.BGS) -> arquetipo de ambiente (uno de los 46 .wav). Varios
# fondos comparten cama (todos los despachos suenan a "despacho", etc.).
const PLACE := {
	# --- Barrio Viejo (Cap. 1) ---
	"plaza": "plaza_barrio", "casa_emilio": "casa_barrio", "casa_marta": "casa_barrio",
	"casa_carmen": "casa_barrio", "iglesia_ext": "iglesia_ext", "iglesia_int": "iglesia_int",
	"tienda": "tienda", "comisaria": "comisaria", "archivo": "archivo_policial",
	# --- Personajes / recurrentes ---
	"casa_laura": "casa_barrio", "comedor": "casa_barrio", "piso_diego": "piso_modesto",
	"piso_franco": "piso_modesto", "bar": "bar", "bar_clara": "bar", "cafe_ruben": "bar",
	"bufete_clara": "despacho", "refugio": "sotano",
	# --- Corporativo / Nyxos ---
	"oficina": "oficina_corporativa", "sede_regional": "oficina_corporativa",
	"despacho": "despacho", "despacho_secretario": "despacho", "despacho_concejal": "despacho",
	"despacho_abogado": "despacho", "despacho_consejero": "sala_consejo",
	"despacho_rrpp": "oficina_corporativa", "gestoria": "despacho", "consejo": "sala_consejo",
	"subasta": "salon_subasta", "salon_privado": "salon_subasta", "mansion": "salon_subasta",
	"redaccion": "redaccion", "centro": "ciudad2", "ciudad2": "ciudad2",
	# --- Médico / farmacéutico ---
	"hospital": "hospital", "morgue": "morgue", "laboratorio": "laboratorio", "planta": "laboratorio",
	"clinica": "clinica", "clinica_kessler": "clinica", "clinica_clausurada": "clinica",
	"sala_ensayos": "sala_ensayos", "sanatorio_costa": "sanatorio", "sanatorio_montana": "sanatorio",
	"archivo_medico": "archivo_medico", "archivo_becario": "archivo_medico", "balneario": "balneario",
	# --- Exteriores / industrial / regiones ---
	"muelle": "muelle", "puerto_pesca": "muelle", "callejon": "callejon",
	"azotea": "azotea", "azotea_nyxos": "azotea", "torre": "torre", "sotano": "sotano",
	"almacen": "almacen", "nave_industrial": "almacen", "chatarreria": "chatarreria",
	"trastienda": "trastienda", "capilla": "capilla", "barrio_alto": "barrio_alto",
	"costa": "costa", "montana": "montana", "cabana_ermitano": "cabana_ermitano",
	"local_voluntario": "local_voluntario", "tienda_dealer": "tienda_dealer",
	"puesto_policia": "puesto_policia", "ruta_clara": "ruta_clara",
	# --- Vista del tablero de pruebas ---
	"tablero": "tablero_pistas",
}

const MAP_IDS := ["mapa_barrio", "mapa_centro", "mapa_costa", "mapa_montana", "mapa_ciudad2"]

var _p: Array = [null, null]   # dos AudioStreamPlayer para el crossfade
var _in := -1                  # reproductor entrante (el activo)
var _out := -1                 # reproductor saliente (fundiéndose)
var _k := 1.0                  # progreso del crossfade: 1 = entrante al 100%
var _cur_id := ""
var _vol := -1.0


func _ready() -> void:
	for i in 2:
		var pl := AudioStreamPlayer.new()
		pl.volume_db = -80.0
		add_child(pl)
		_p[i] = pl
	set_process(false)


# ---------------------------------------------------------------------------
#  API pública
# ---------------------------------------------------------------------------
## Ambiente por CLAVE de fondo (Story.BGS). Resuelve al arquetipo del diccionario PLACE.
func play_place(bg_key: String) -> void:
	if bg_key.is_empty():
		return
	play_id(String(PLACE.get(bg_key, "")))


## Ambiente del mapa según la región del capítulo (ruta de Story.chapter_map()).
func play_map(map_path: String) -> void:
	var base := map_path.get_file().get_basename()   # p.ej. "mapa_centro" o "mapa"
	var id := base if base in MAP_IDS else "mapa_barrio"
	play_id(id)


## Reproduce (o cruza a) la cama con ese id (<id>.wav). Si ya suena, no hace nada.
func play_id(id: String) -> void:
	if id.is_empty() or id == _cur_id:
		return
	var path := DIR + id + ".wav"
	if not ResourceLoader.exists(path):
		push_warning("Ambience: falta '%s' (¿sin importar assets/ambient?)" % path)
		return
	var stream := load(path)
	if stream == null:
		return
	_loopify(stream)
	_cur_id = id
	# El reproductor libre pasa a ser el entrante; el actual, el saliente.
	var free_idx := 0 if _in != 0 else 1
	_out = _in
	_in = free_idx
	var pl: AudioStreamPlayer = _p[_in]
	pl.stream = stream
	pl.volume_db = -80.0
	pl.play()
	_k = 0.0
	set_process(true)


## Silencia el ambiente con un fundido.
func stop(fade: float = FADE) -> void:
	if _in < 0:
		return
	_out = _in
	_in = -1
	_cur_id = ""
	_k = 0.0
	set_process(true)


func current_id() -> String:
	return _cur_id


# ---------------------------------------------------------------------------
#  Fundido
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	var slider := clampf(float(Global.settings.get("music_volume", 0.8)), 0.0, 1.0)
	_k = minf(_k + delta / FADE, 1.0)

	# Entrante: sube hasta el volumen objetivo.
	if _in >= 0:
		_apply_vol(_p[_in], slider, _k)
	# Saliente: baja y, al terminar, se para.
	if _out >= 0:
		_apply_vol(_p[_out], slider, 1.0 - _k)

	if _k >= 1.0:
		if _out >= 0:
			_p[_out].stop()
			_out = -1
		if _in < 0:            # era un stop(): ya no queda nada activo
			set_process(false)


## Volumen del reproductor = base + slider + fracción de crossfade (todo en dB).
func _apply_vol(pl: AudioStreamPlayer, slider: float, frac: float) -> void:
	if pl == null:
		return
	if frac <= 0.001 or slider <= 0.001:
		pl.volume_db = -80.0
		return
	pl.volume_db = BASE_DB + linear_to_db(slider) + linear_to_db(frac)


## Marca el WAV para que reproduzca en bucle continuo.
func _loopify(stream) -> void:
	if stream is AudioStreamWAV:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0
		stream.loop_end = int(round(stream.get_length() * stream.mix_rate))
	elif stream is AudioStreamOggVorbis or stream is AudioStreamMP3:
		stream.loop = true
