extends Node
## Capturas de las mecánicas para revisarlas a ojo (no es un test). Necesita ventana.
## Salida: build/capturas/*.png

var _out := "res://build/capturas/"


func _ready() -> void:
	Global.tool_mode = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(_out))
	Global.reset_case()
	for ch in range(0, 17):
		Global.chapter = ch
		for loc in Story.locations():
			for d in [Story.interact_data(String(loc.id)), Story.get_dialogue(String(loc.id))]:
				for c in [d.get("clue")] + d.get("clues", []):
					if c != null:
						Global.add_clue(c.title, c.text, c.get("false", false))
	var dv := DialogueView.new()
	add_child(dv)
	Global.chapter = 16
	dv.start({"bg": "puesto_policia", "beats": Story.get_dialogue("rh16").beats.filter(func(b): return b.has("refute"))})
	await _shot("senuelo")
	(dv.get_child(dv.get_child_count() - 1) as RefuteView)._on_evidence(false)
	await _shot("senuelo_fallo")
	(dv.get_child(dv.get_child_count() - 1) as RefuteView)._on_evidence(true)
	await _shot("senuelo_acierto")
	dv.queue_free()
	for p in [[7, "fin7"], [17, "fin17"], [13, "fin13"], [8, "fin8"], [12, "fin12"], [16, "fin16"], [9, "fin9"], [15, "fin15"]]:
		Global.chapter = p[0]
		var d := Story.interact_data(p[1])
		var v: Control = {"present": PresentView, "deduce": DeduceView, "examine": ExamineView, "puzzle": PuzzleView}[d.type].new()
		add_child(v)
		v.start(d)
		if v is ExamineView:
			await get_tree().process_frame
			v._set_zoom(1.5)
		await _shot(p[1])
		v.queue_free()
	Global.chapter = 0
	Global.clues = Global.clues.filter(func(c): return c.chapter == 0)
	for l in Story.locations():
		Global.set_flag("done_" + l.id, l.id != "cierre0" and l.id != "fin0")
	Global.set_flag("cap0_completo", true)
	var m: Control = load("res://scenes/CityMap.tscn").instantiate()
	add_child(m)
	await _shot("tutorial_mapa")
	m._toggle_notebook()
	await _shot("tutorial_tablero")
	get_tree().quit(0)


func _shot(n: String) -> void:
	await get_tree().create_timer(0.7).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(_out + n + ".png")
