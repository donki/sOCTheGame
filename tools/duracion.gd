extends Node
## Duración estimada de cada caso, sin jugarlo: voz real de cada línea (o 15 letras por
## segundo si aún no está grabada), más 60 s por minijuego, 30 s por señuelo, 60 s por
## triángulo y 12 s por viaje. Da dos cifras: leyendo deprisa (sin voz) y con la voz entera.

func _ready() -> void:
	Global.tool_mode = true
	for ch in Story.CHAPTERS:
		Global.reset_case()
		Global.chapter = ch
		var voz := 0.0
		var lectura := 0.0
		var juego := Story.links().size() * 60.0
		for loc in Story.locations():
			var id := String(loc.id)
			juego += 12.0
			if Story.has_interact(id): juego += 60.0
			if Story.REFUTE.has(id): juego += 30.0
			for t in _texts(Story._base_dialogue(id).get("beats", [])):
				var p: String = "res://assets/voz/es/%s.ogg" % ("%s|%s" % t).sha1_text().left(16)
				var a := AudioStreamOggVorbis.load_from_file(ProjectSettings.globalize_path(p)) if FileAccess.file_exists(p) else null
				voz += (a.get_length() if a else String(t[1]).length() / 15.0) + 0.6
				lectura += String(t[1]).length() / 25.0 + 0.5
		print("caso %2d: %4.1f min leyendo deprisa · %4.1f min con la voz entera" % [ch, (lectura + juego) / 60.0, (voz + juego) / 60.0])
	get_tree().quit()


## Líneas que oye el jugador: en una decisión, solo una rama (la primera).
func _texts(beats: Array) -> Array:
	var out: Array = []
	for b in beats:
		if b.has("choices"):
			out.append_array(_texts(b.choices[0].get("then", [])))
		elif b.has("text"):
			out.append([b.get("who", "narrador"), b.text])
	return out
