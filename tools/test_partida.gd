extends Node
## Juega el tutorial y los 20 casos seguidos sobre el mapa REAL (CityMap), con las vistas
## reales: abre cada localización cuando el mapa la ofrece, falla una vez cada minijuego,
## lo resuelve, tiende los triángulos del tablero y pasa de caso. Si un caso se queda sin
## nada que hacer antes de cerrarse, falla.
##
##   godot --headless --path . res://tools/TestPartida.tscn            (todos)
##   godot --headless --path . res://tools/TestPartida.tscn -- 13 14   (del 13 al 14)

var _fails := 0
var _checks := 0
var _map: Control
var _pick := 0          # alterna la opción elegida en las decisiones
var _wrong_done := {}   # vistas en las que ya se ha fallado a propósito
var _types := {}
var _killed := ""       # última escena en la que se ha simulado un cierre


func _ready() -> void:
	Engine.time_scale = 30.0
	Global.tool_mode = true
	var args := OS.get_cmdline_user_args()
	var first := int(args[0]) if args.size() > 0 else 0
	var last := int(args[1]) if args.size() > 1 else 20
	Global.reset_case()
	# Empezando a media partida, la libreta trae lo de los casos anteriores.
	for ch in range(0, first):
		Global.chapter = ch
		for loc in Story.locations():
			for d in [Story.interact_data(String(loc.id)), Story.get_dialogue(String(loc.id))]:
				for c in [d.get("clue")] + d.get("clues", []):
					if c != null:
						Global.add_clue(c.title, c.text, c.get("false", false))
	Global.chapter = first
	_map = load("res://scenes/CityMap.tscn").instantiate()
	add_child(_map)
	await _frames(3)
	for ch in range(first, last + 1):
		if not await _play_chapter(ch):
			break
	print("PARTIDA casos %d-%d: %d comprobaciones, %d fallos" % [first, last, _checks, _fails])
	# Cierre ordenado: con sonidos sonando, Godot se cae a veces al salir.
	_map.free()
	for p in get_tree().root.find_children("*", "AudioStreamPlayer", true, false):
		p.stop()
		p.stream = null
	await _frames(10)
	get_tree().quit(1 if _fails > 0 else 0)


func _check(ok: bool, msg: String) -> void:
	_checks += 1
	if not ok:
		_fails += 1
		print("  [FAIL] ", msg)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## Datos de los señuelos y de los recuerdos: que el ancla exista, que haya opciones entre
## las que elegir y que la pista buena ya se tenga cuando el señuelo aparece.
func _check_refute(v: RefuteView) -> void:
	var n: int = v._list.get_child_count()
	_check(n >= 2, "señuelo «%s»: solo %d opciones" % [v._lie, n])
	_check(Global.clues.any(func(c): return String(c.title) in v._accepted()),
		"señuelo «%s»: el jugador aún no tiene la pista que lo desmiente" % v._lie)


func _on_screen(v: DialogueView) -> String:
	for c in v.get_children():
		if c is RefuteView:
			return "señuelo: " + c._lie
	if v._choices.visible:
		return "decisión: " + (v._choices.get_child(v._choices.get_child_count() - 1) as Button).text
	return v._full


## Como cerrar la aplicación a mitad de escena y pulsar «Continuar»: el estado pasa por
## JSON, el mapa se crea de nuevo y debe abrirse la misma escena en la misma línea.
func _kill_and_continue(what: String) -> void:
	var before := ""
	for c in _map.get_children():
		if c is DialogueView:
			before = _on_screen(c)
	var j: Dictionary = JSON.parse_string(JSON.stringify({"c": Global.clues, "f": Global.flags,
		"m": Global.met_chars, "r": Global.resume, "ch": Global.chapter}))
	_map.free()
	Global.reset_case()
	Global.clues = j.c
	Global.flags = j.f
	Global.met_chars = j.m
	Global.resume = j.r
	Global.chapter = int(j.ch)
	_map = load("res://scenes/CityMap.tscn").instantiate()
	add_child(_map)
	await _frames(3)
	var after := ""
	for c in _map.get_children():
		if c is DialogueView:
			after = _on_screen(c)
	_check(_map._busy and after == before, "%s: al continuar no vuelve a la misma línea («%s» / «%s»)" % [what, before.left(40), after.left(40)])


func _play_chapter(ch: int) -> bool:
	_types.clear()
	for loc in Story.locations():
		for table in [Story.REFUTE, Story.MEMORY]:
			if table.has(String(loc.id)):
				var found := false
				for b in Story._base_dialogue(String(loc.id)).beats:
					found = found or String(b.get("text", "")).begins_with(String(table[loc.id].before))
				_check(found, "%s: no existe la línea ancla" % loc.id)
		if bool(loc.get("red_herring", false)) or loc.id == "rh0":
			_check(Story.REFUTE.has(String(loc.id)), "%s: el señuelo no se juega" % loc.id)
	var order: Array = []
	var end_flag := Story.end_flag()
	for turn in 40:
		if Global.has_flag(end_flag):
			break
		var next := ""
		for loc in Story.locations():
			if Story.location_state(String(loc.id)) == "available":
				next = String(loc.id)
				break
		if next != "":
			order.append(next)
			_map._busy = true
			_map._open_dialogue(next)
			await _drive("cap %d · %s" % [ch, next])
		elif not Story.links().is_empty() and not Global.has_flag(Story.links_flag()):
			order.append("tablero")
			await _board(ch)
		else:
			break
	var ok := Global.has_flag(end_flag)
	_check(ok, "cap %d: no se puede terminar; atascado tras %s" % [ch, str(order)])
	if ok and not ch == 20:
		_check(Global.chapter == ch + 1, "cap %d: pasa al siguiente" % ch)
	if ch >= 7:
		_check(_types.keys().any(func(k): return String(k) in ["ExamineView", "PuzzleView", "PresentView", "DeduceView"]),
			"cap %d: el lugar clave no tiene minijuego" % ch)
	print("cap %2d %s  %s  minijuegos=%s" % [ch, "OK" if ok else "ATASCADO", " > ".join(order), str(_types.keys())])
	return ok


func _find(kind: Variant) -> Node:
	for c in _map.find_children("*", "Control", true, false):
		if is_instance_of(c, kind) and not c.is_queued_for_deletion():
			return c
	return null


## Conduce lo que haya en pantalla hasta volver al mapa.
func _drive(what: String) -> void:
	for guard in 4000:
		await get_tree().process_frame
		if not _map._busy:
			return
		var v: Node = null
		for c in _map.get_children():
			if (c is DialogueView or c is SearchView or c is ExamineView or c is PuzzleView \
					or c is PresentView or c is DeduceView) and not c.is_queued_for_deletion():
				v = c
		if v == null:
			continue
		if v is DialogueView and v._id != _killed and v._steps == 4 and not v._is_repeat:
			_killed = v._id
			await _kill_and_continue(what)
			continue
		if v is DialogueView:
			_dialogue(v)
		else:
			_mini(v)
	_check(false, what + ": no termina")
	_map._busy = false


func _dialogue(v: DialogueView) -> void:
	for c in v.get_children():
		if c is PresentView and not c.is_queued_for_deletion():
			_mini(c)
			return
	if v._choosing:
		var n := v._choices.get_child_count()
		if v._choices.visible and n > 0:
			_pick += 1
			(v._choices.get_child(_pick % n) as Button).pressed.emit()
	elif v._typing:
		v._finish_typing()
	elif not v.has_meta("fin"):
		if v._queue.is_empty():
			v.set_meta("fin", true)
		v._advance()


func _mini(v: Node) -> void:
	_types[v.get_script().get_global_name()] = true
	var id := v.get_instance_id()
	if v is RefuteView and not _wrong_done.has(id):
		_check_refute(v)
	var fail := not _wrong_done.has(id)
	_wrong_done[id] = true
	if v is SearchView:
		if v._done:
			for b in v.find_children("*", "Button", true, false):
				if not b in v._hotspots and not b.disabled and not v.has_meta("fin"):
					v.set_meta("fin", true)
					b.pressed.emit()
			return
		for b in v._hotspots:
			if bool(b.get_meta("target", false)) != fail:
				v._on_hotspot(b)
				return
	elif v is ExamineView:
		if not v._done:
			v._set_zoom(2.0)
			v._on_detail_pressed()
	elif v is PuzzleView:
		if not v._done:
			for d in ("0" if fail else String(v._code)):
				v._on_key(d)
			v._submit()
	elif v is DeduceView:
		if not v._finished:
			var i: int = (v._solution + 1) % v._conclusion_buttons.size() if fail else v._solution
			v._on_conclusion_pressed(i, v._conclusion_buttons[i])
	elif v is PresentView:
		if v._finished:
			v._close()
		elif v._phase == 1:
			v._on_statement(not fail)
		else:
			v._on_evidence(not fail)


func _board(ch: int) -> void:
	_map._toggle_notebook()
	await _frames(3)
	var b: EvidenceBoard = _map._board
	_check(b != null and b._play, "cap %d: el tablero se puede jugar" % ch)
	if b == null or not b._play:
		return
	for l in Story.links():
		var ck := "clue:" + String(l["clue"])
		var pk := "person:" + String(l["who"])
		var zk := "zone:" + String(l["zone"])
		b._try_triangle_edge(ck, pk)
		b._try_triangle_edge(pk, zk)
		b._try_triangle_edge(ck, zk)
	await _frames(5)
	_check(Global.has_flag(Story.links_flag()), "cap %d: los triángulos cierran el tablero" % ch)
	b.case_closed.emit()
	b.queue_free()
	await _drive("cap %d · epílogo" % ch)
