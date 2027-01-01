extends Node
## Test de usuario automatizado del TABLERO JUGABLE (headless).
##
## Juega el tablero de los 20 casos como lo haría una jugadora: monta el EvidenceBoard
## real con el estado real del juego y TIENDE HILOS de verdad, mandando los eventos de
## ratón que mandaría la mano (press sobre una pista, mover, soltar sobre otra). No
## llama a la lógica por dentro: entra por _on_viewport_input, igual que el juego.
##
## Cubre los 44 triángulos de los 20 casos: que no se juegue mientras falten pistas, que el
## hilo malo caiga, que el bueno se quede, que cerrarlos todos cierre el caso y que el
## progreso sobreviva a cerrar y reabrir el tablero.
##
## Ejecutar:  godot --headless res://tools/TestBoard.tscn

var _pass := true
var _log: Array = []


func _ready() -> void:
	await _run()
	_report()
	get_tree().quit(0 if _pass else 1)


func _check(cond: bool, msg: String) -> void:
	_log.append(("  [OK]   " if cond else "  [FAIL] ") + msg)
	if not cond:
		_pass = false


func _run() -> void:
	Global.tool_mode = true   # el test NO debe pisar la partida real
	Global.reset_case()
	Global.chapter = 1

	print("\n=== Tablero: sin todas las pistas no se juega ===")
	await _test_incompleto()

	print("=== Tablero: tender hilos ===")
	await _test_jugable()

	print("=== Tablero: el progreso sobrevive a reabrirlo ===")
	await _test_persistencia()


# ---------------------------------------------------------------------------
#  Utilidades
# ---------------------------------------------------------------------------
## Todas las pistas que los triángulos del capítulo necesitan, sacadas de Story.links()
## para que el test no se quede atrás cuando cambien los datos del capítulo.
func _add_all_clues() -> void:
	for l in Story.links():
		Global.add_clue(String(l["clue"]), "…")


func _make_board() -> EvidenceBoard:
	var b := EvidenceBoard.new()
	add_child(b)
	await get_tree().process_frame
	return b


## Las tres esquinas del triángulo i, con las claves que usa el tablero.
func _corners(i: int) -> Array:
	var l: Dictionary = Story.links()[i]
	return ["clue:" + String(l["clue"]), "person:" + String(l["who"]), "zone:" + String(l["zone"])]


## Manda el gesto completo de tender un hilo entre dos elementos, en coordenadas de
## pantalla, como haría la mano: pulsar sobre uno, arrastrar, soltar sobre el otro.
func _drag_thread(b: EvidenceBoard, from_key: String, to_key: String) -> void:
	var from_vp: Vector2 = _pin_vp(b, from_key)
	var to_vp: Vector2 = _pin_vp(b, to_key)
	var down := InputEventMouseButton.new()
	down.button_index = MOUSE_BUTTON_LEFT
	down.pressed = true
	down.position = from_vp
	b._on_viewport_input(down)

	var move := InputEventMouseMotion.new()
	move.position = to_vp
	b._on_viewport_input(move)

	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_LEFT
	up.pressed = false
	up.position = to_vp
	b._on_viewport_input(up)


## Centro de un elemento, en coordenadas del viewport del tablero. Se apunta al
## CENTRO (no a la chincheta): es donde pincharía una persona.
func _pin_vp(b: EvidenceBoard, key: String) -> Vector2:
	var node: Control = b._nodes[key]["node"]
	return b._content_host.get_transform() * (node.position + node.size * 0.5)


func _solve(b: EvidenceBoard, i: int) -> void:
	var c := _corners(i)
	_drag_thread(b, c[0], c[1])
	_drag_thread(b, c[1], c[2])
	_drag_thread(b, c[0], c[2])


# ---------------------------------------------------------------------------
#  Casos
# ---------------------------------------------------------------------------
## Con pistas a medias el tablero es escaparate: no se puede cerrar el caso antes
## de haber investigado.
func _test_incompleto() -> void:
	Global.clues.clear()
	Global.flags.clear()
	Global.add_clue(String(Story.links()[0]["clue"]), "…")
	var b := await _make_board()
	_check(not b._play, "faltando pistas: el tablero NO es jugable")
	b.free()


## Los 20 casos: cada triángulo se cierra de verdad, arrastrando sus tres hilos.
func _test_jugable() -> void:
	var total := 0
	for ch in range(1, 21):
		Global.reset_case()
		Global.chapter = ch
		_add_all_clues()
		var n: int = Story.links().size()
		var b := await _make_board()
		_check(b._play, "Caso %d: con todas las pistas, el tablero ES jugable" % ch)
		for i in n:
			for k in _corners(i):
				_check(b._nodes.has(k), "Caso %d · triángulo %d: '%s' está en el tablero" % [ch, i + 1, k])
		# Un hilo que no cuadra (pista con una persona ajena) cae sin castigo.
		var first := _corners(0)
		for k in b._nodes:
			if String(k).begins_with("person:") and not _is_good(String(Story.links()[0]["clue"]), String(k)):
				_drag_thread(b, first[0], k)
				_check(b._solved_count() == 0, "Caso %d: el hilo malo no cuenta" % ch)
				break
		var closed := [false]
		b.case_closed.connect(func() -> void: closed[0] = true)
		for i in n:
			_solve(b, i)
			_check(b._solved_count() == i + 1, "Caso %d · triángulo %d/%d cerrado" % [ch, i + 1, n])
			_check(Global.has_flag(Story.link_flag(i)), "Caso %d · triángulo %d se recuerda" % [ch, i + 1])
			total += 1
		_check(Global.has_flag(Story.links_flag()), "Caso %d: el tablero cierra el caso" % ch)
		_check(not Global.has_flag(Story.end_flag()), "Caso %d: el avance es del epílogo, no del tablero" % ch)
		b.free()
	_check(total == 44, "jugados los 44 triángulos (%d)" % total)


func _is_good(clue: String, person_key: String) -> bool:
	for l in Story.links():
		if String(l["clue"]) == clue and "person:" + String(l["who"]) == person_key:
			return true
	return false


## Cerrar el tablero a medias no obliga a rehacer los triángulos ya ganados.
func _test_persistencia() -> void:
	Global.reset_case()
	Global.chapter = 1
	_add_all_clues()
	var b := await _make_board()
	_solve(b, 0)
	_check(b._solved_count() == 1, "un triángulo cerrado antes de salir")
	b.free()
	var b2 := await _make_board()
	_check(b2._solved_count() == 1, "al reabrir: el triángulo sigue cerrado")
	_check(b2._play, "al reabrir: se puede seguir jugando")
	b2.free()


func _report() -> void:
	print("\n".join(_log))
	var fails := 0
	for l in _log:
		if String(l).begins_with("  [FAIL]"):
			fails += 1
	print("----------------------------------------------------------------")
	print("Comprobaciones: %d   ·   Fallos: %d   ·   %s"
		% [_log.size(), fails, "TODO OK ✅" if _pass else "HAY FALLOS ❌"])
	print("----------------------------------------------------------------")
