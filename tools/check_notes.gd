extends Node
func _ready() -> void:
	var errs := 0
	var N = get_node_or_null("/root/Notes")
	Global.set_dialogue_edit("plaza", 1, "detective", "ORIGINAL", "EDITADO")
	N.notes = [{"id":"t1","time":"t","context":"Mapa · Cap 1","text":"nota X"}]
	N._export()
	var f = FileAccess.open("user://sOC_export.json", FileAccess.READ)
	if f == null: print("FAIL no export"); errs+=1
	else:
		var d = JSON.parse_string(f.get_as_text()); f.close()
		var nn = (d.get("notes",[]) as Array).size()
		var ne = (d.get("dialogue_edits",[]) as Array).size()
		print("OK export: notas=%d dialogos=%d version=%s" % [nn, ne, str(d.get("version",""))])
		if nn != 1 or ne != 1: print("FAIL contenido"); errs+=1
	# limpieza
	Global.set_dialogue_edit("plaza", 1, "detective", "ORIGINAL", "")
	N.notes = []; N._save()
	print("RESULT errs=", errs); get_tree().quit(errs)
