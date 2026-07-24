extends Node
func _ready() -> void:
	var errs := 0
	Global.set_dialogue_edit("plaza", 1, "detective", "Texto ORIGINAL de prueba.", "Texto EDITADO de prueba.")
	if Global.dialogue_edit("plaza", "Texto ORIGINAL de prueba.") != "Texto EDITADO de prueba.":
		print("FAIL get tras set"); errs += 1
	else: print("OK set/get")
	var p := Global.dialogue_edits_abs_path()
	print("PATH ", p)
	if not FileAccess.file_exists(Global.DIALOG_EDITS_PATH): print("FAIL fichero no escrito"); errs += 1
	else:
		var f := FileAccess.open(Global.DIALOG_EDITS_PATH, FileAccess.READ)
		var data = JSON.parse_string(f.get_as_text()); f.close()
		if typeof(data) != TYPE_DICTIONARY or not data.has("edits"): print("FAIL json"); errs += 1
		else: print("OK json edits=", (data["edits"] as Array).size())
	# recarga desde disco
	Global.dialogue_edits = {}
	Global._load_dialogue_edits()
	if Global.dialogue_edit("plaza", "Texto ORIGINAL de prueba.") != "Texto EDITADO de prueba.":
		print("FAIL recarga"); errs += 1
	else: print("OK recarga desde disco")
	# limpieza: borrar la edicion de prueba
	Global.set_dialogue_edit("plaza", 1, "detective", "Texto ORIGINAL de prueba.", "")
	print("RESULT errs=", errs)
	get_tree().quit(errs)
