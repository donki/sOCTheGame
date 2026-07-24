extends Node
## Validación headless de la integración de Ambience (autoload real).
## Ejecutar: godot --headless res://tools/CheckAmbience.tscn
func _ready() -> void:
	var errs := 0
	var amb = get_node_or_null("/root/Ambience")
	if amb == null:
		print("FAIL: autoload Ambience no registrado"); get_tree().quit(1); return
	print("OK autoload Ambience presente")
	var cases := {
		"despacho_concejal": "despacho", "clinica_kessler": "clinica",
		"cafe_ruben": "bar", "azotea_nyxos": "azotea", "nave_industrial": "almacen",
		"comisaria": "comisaria",
	}
	for k in cases:
		amb.play_place(k)
		if amb.current_id() != cases[k]:
			print("FAIL map %s -> %s (esperado %s)" % [k, amb.current_id(), cases[k]]); errs += 1
		else:
			print("OK %s -> %s" % [k, cases[k]])
	amb.play_map("res://assets/backgrounds/mapa.png")
	if amb.current_id() != "mapa_barrio": print("FAIL mapa default"); errs += 1
	else: print("OK mapa.png -> mapa_barrio")
	amb.play_map("res://assets/backgrounds/mapa_costa.png")
	if amb.current_id() != "mapa_costa": print("FAIL mapa_costa"); errs += 1
	else: print("OK mapa_costa")
	# cobertura: TODA clave de Story.BGS debe tener ambiente y el .wav debe existir
	var faltan := []
	for key in Story.BGS.keys():
		var id = amb.PLACE.get(key, "")
		if id == "" or not ResourceLoader.exists("res://assets/ambient/%s.wav" % id):
			faltan.append(key)
	if faltan.is_empty(): print("OK cobertura: los %d fondos tienen ambiente" % Story.BGS.size())
	else: print("FAIL sin ambiente:", faltan); errs += 1
	# loop marcado
	var s = load("res://assets/ambient/comisaria.wav")
	amb._loopify(s)
	if s.loop_mode != AudioStreamWAV.LOOP_FORWARD or s.loop_end <= 0: print("FAIL loopify"); errs += 1
	else: print("OK loop end=%d frames" % s.loop_end)
	print("RESULT errs=", errs)
	get_tree().quit(errs)
