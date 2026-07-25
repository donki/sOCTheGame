extends Node
func _ready() -> void:
	var raw := FileAccess.get_file_as_string("user://voice_lines.json")
	var lines = JSON.parse_string(raw)
	if lines == null: print("FAIL: no voice_lines.json"); get_tree().quit(1); return
	# 1) clave de la linea 0 == la de Python
	var k0 = Global._voice_key(String(lines[0]["who"]), String(lines[0]["text"]))
	print("key linea0 (godot)=", k0, "  esperado=dec090b9323af4a9  ->", "OK" if k0=="dec090b9323af4a9" else "MISMATCH")
	# 2) cobertura: primeras 40 lineas tienen wav importado
	var checked := 0; var missing := 0
	for i in mini(lines.size(), 40):
		var key = Global._voice_key(String(lines[i]["who"]), String(lines[i]["text"]))
		checked += 1
		if not ResourceLoader.exists("res://assets/voices/es/%s.ogg" % key): missing += 1
	print("cobertura: %d/%d con voz (faltan %d)" % [checked-missing, checked, missing])
	# 3) play_voice no crashea y carga el stream
	Global.settings["voice_volume"] = 1.0
	Global.play_voice(String(lines[0]["who"]), String(lines[0]["text"]))
	print("play_voice OK, stream=", Global._voice.stream != null)
	get_tree().quit(1 if (k0!="dec090b9323af4a9" or missing>0) else 0)
