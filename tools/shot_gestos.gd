extends Node
## Capturas de los gestos de Lucía en diálogo. bash tools/capturas.sh ShotGestos → build/capturas/gesto_*.png

func _ready() -> void:
	Global.tool_mode = true
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://build/capturas/"))
	Global.reset_case()
	Global.chapter = 11
	var ref: Dictionary = Story.get_dialogue("rh11").beats.filter(func(b): return b.has("refute"))[0]
	var v := DialogueView.new()
	add_child(v)
	v.start({"bg": "despacho_concejal", "beats": [
		{"who": "detective", "text": "Usted firmó la planta la misma semana en que le pagaron la campaña."},
		{"who": "concejal", "text": "Detective, esto es un atropello."},
		{"who": "concejal", "text": "Yo no sé nada de sótanos."}, ref,
		{"who": "detective", "text": "Ahí está. Gracias, concejal."}]})
	await _shot("1_habla")
	v._advance(); await _shot("2_escucha")
	v._advance(); await _shot("3_mentira")
	v._advance(); await get_tree().process_frame
	(v.get_child(v.get_child_count() - 1) as RefuteView)._on_evidence(true)
	await get_tree().create_timer(0.3).timeout
	(v.get_child(v.get_child_count() - 1) as RefuteView).finished.emit({})
	(v.get_child(v.get_child_count() - 1) as RefuteView).queue_free()
	await _shot("4_contradiccion")
	v.queue_free()
	v = DialogueView.new()
	add_child(v)
	v.start({"bg": "muelle", "beats": [{"who": "detective", "text": "Quieto todo el mundo."}]})
	await _shot("5_accion")
	get_tree().quit()


func _shot(n: String) -> void:
	await get_tree().create_timer(1.3).timeout
	get_viewport().get_texture().get_image().save_png("res://build/capturas/gesto_%s.png" % n)
