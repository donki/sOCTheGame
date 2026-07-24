extends CanvasLayer
## BLOC DE NOTAS DEL AUTOR (autoload `Notes`).
##
## Un botón flotante "📝" visible en TODAS las pantallas. Al abrirlo, escribes notas
## que se GUARDAN SOLAS (auto-save con pequeño retardo) en user://notes.json, y cada
## nota queda ETIQUETADA automáticamente con la pantalla en la que estás (menú, mapa,
## diálogo, tablero…) y la fecha/hora. Pensado para anotar ajustes mientras se juega
## y pasar el fichero para aplicarlos.

const PATH := "user://notes.json"

var _btn: Button
var _overlay: Control = null
var _te: TextEdit
var _saved_lbl: Label
var _timer: Timer

var notes: Array = []       # [{id, time, context, text}]
var _cur: Dictionary = {}   # nota que se está escribiendo ahora
var _seq := 0


func _ready() -> void:
	layer = 128
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load()
	_timer = Timer.new()
	_timer.one_shot = true
	_timer.wait_time = 0.5
	_timer.timeout.connect(_commit)
	add_child(_timer)
	_build_button()


# ---------------------------------------------------------------------------
#  BOTÓN FLOTANTE
# ---------------------------------------------------------------------------
func _build_button() -> void:
	_btn = Button.new()
	_btn.text = "📝"
	_btn.tooltip_text = "Notas (se guardan solas, con la pantalla actual)"
	_btn.focus_mode = Control.FOCUS_NONE
	_btn.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_btn.offset_left = 14
	_btn.offset_top = 14
	_btn.offset_right = 52
	_btn.offset_bottom = 50
	_btn.add_theme_font_size_override("font_size", 18)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.08, 0.09, 0.12, 0.82)
	sb.set_corner_radius_all(6)
	sb.set_border_width_all(1)
	sb.border_color = Global.COL_ACCENT_DIM
	sb.set_content_margin_all(6)
	_btn.add_theme_stylebox_override("normal", sb)
	var hb := sb.duplicate() as StyleBoxFlat
	hb.border_color = Global.COL_WARM
	_btn.add_theme_stylebox_override("hover", hb)
	_btn.pressed.connect(_toggle)
	add_child(_btn)


func _toggle() -> void:
	if _overlay != null and is_instance_valid(_overlay):
		_close()
	else:
		_open()


# ---------------------------------------------------------------------------
#  PANEL DE NOTAS
# ---------------------------------------------------------------------------
func _open() -> void:
	Global.input_locked = true
	Global.play_sfx(Global.SFX_CLICK, -6.0)
	var ctx := _detect_context()
	# Nueva nota, etiquetada con la pantalla actual.
	_seq += 1
	_cur = {"id": "%s#%d" % [Time.get_datetime_string_from_system(false, true), _seq],
			"time": Time.get_datetime_string_from_system(false, true),
			"context": ctx, "text": ""}

	_overlay = Control.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_overlay)
	# Un Control bajo un CanvasLayer NO hereda el tamaño del viewport con FULL_RECT
	# (salía cuadrado 1152×1152 y empujaba el panel fuera de pantalla). Lo fijamos al
	# tamaño BASE del proyecto (donde viven los controles con stretch=canvas_items).
	_overlay.position = Vector2.ZERO
	_overlay.size = Vector2(
		float(ProjectSettings.get_setting("display/window/size/viewport_width", 1152)),
		float(ProjectSettings.get_setting("display/window/size/viewport_height", 648)))
	var dim := ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0, 0, 0, 0.66)
	_overlay.add_child(dim)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.add_child(center)
	var panel := PanelContainer.new()
	var psb := StyleBoxFlat.new()
	psb.bg_color = Color(0.09, 0.10, 0.13, 0.98)
	psb.set_corner_radius_all(10)
	psb.set_border_width_all(2)
	psb.border_color = Global.COL_ACCENT_DIM
	psb.set_content_margin_all(18)
	panel.add_theme_stylebox_override("panel", psb)
	center.add_child(panel)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 10)
	vb.custom_minimum_size = Vector2(760, 0)
	panel.add_child(vb)

	var head := Label.new()
	head.text = "📝 Nota — %s" % ctx
	head.add_theme_font_override("font", Global.font_body)
	head.add_theme_font_size_override("font_size", 19)
	head.add_theme_color_override("font_color", Global.COL_WARM)
	vb.add_child(head)

	_te = TextEdit.new()
	_te.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_te.placeholder_text = "Escribe aquí… se guarda solo."
	_te.custom_minimum_size = Vector2(760, 220)
	_te.add_theme_font_override("font", Global.font_body)
	_te.add_theme_font_size_override("font_size", 18)
	_te.text_changed.connect(_on_text_changed)
	vb.add_child(_te)
	_te.grab_focus()

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	vb.add_child(row)
	_saved_lbl = Label.new()
	_saved_lbl.text = "%d notas · %s" % [notes.size(), Global.dialogue_edits_abs_path().get_base_dir().path_join("notes.json")]
	_saved_lbl.add_theme_font_size_override("font_size", 12)
	_saved_lbl.add_theme_color_override("font_color", Global.COL_TEXT_MUTED)
	_saved_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_saved_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	row.add_child(_saved_lbl)
	var export := Button.new()
	export.text = "Exportar todo"
	export.tooltip_text = "Junta notas + ediciones de diálogo en un fichero para pasarlo"
	export.focus_mode = Control.FOCUS_NONE
	export.custom_minimum_size = Vector2(0, 40)
	export.add_theme_font_size_override("font_size", 16)
	export.add_theme_color_override("font_color", Global.COL_WARM)
	var esb := StyleBoxFlat.new()
	esb.bg_color = Color(0.13, 0.14, 0.18, 0.96)
	esb.set_corner_radius_all(6)
	esb.set_border_width_all(1)
	esb.border_color = Global.COL_ACCENT_DIM
	esb.set_content_margin_all(10)
	export.add_theme_stylebox_override("normal", esb)
	var ehb := esb.duplicate() as StyleBoxFlat
	ehb.border_color = Global.COL_WARM
	export.add_theme_stylebox_override("hover", ehb)
	export.pressed.connect(_export)
	row.add_child(export)
	var email := Button.new()
	email.text = "✉ Email"
	email.tooltip_text = "Exporta y abre el correo a jsoladelarosa@gmail.com"
	email.focus_mode = Control.FOCUS_NONE
	email.custom_minimum_size = Vector2(0, 40)
	email.add_theme_font_size_override("font_size", 16)
	email.add_theme_color_override("font_color", Global.COL_WARM)
	email.add_theme_stylebox_override("normal", esb)
	email.add_theme_stylebox_override("hover", ehb)
	email.pressed.connect(_email_export)
	row.add_child(email)
	var close := Button.new()
	close.text = "Cerrar"
	close.focus_mode = Control.FOCUS_NONE
	close.custom_minimum_size = Vector2(0, 40)
	close.add_theme_font_size_override("font_size", 16)
	var csb := StyleBoxFlat.new()
	csb.bg_color = Color(0.13, 0.14, 0.18, 0.96)
	csb.set_corner_radius_all(6)
	csb.set_border_width_all(1)
	csb.border_color = Global.COL_ACCENT_DIM
	csb.set_content_margin_all(10)
	close.add_theme_stylebox_override("normal", csb)
	close.pressed.connect(_close)
	row.add_child(close)


func _on_text_changed() -> void:
	_cur["text"] = _te.text
	_timer.start()   # auto-save con pequeño retardo (debounce)


## Persiste la nota actual y todo el fichero.
func _commit() -> void:
	if _cur.is_empty():
		return
	var txt := String(_cur.get("text", "")).strip_edges()
	var idx := _index_of(_cur.get("id", ""))
	if txt == "":
		# Nota vacía: no la guardamos (y si existía, la quitamos).
		if idx >= 0:
			notes.remove_at(idx)
	else:
		if idx >= 0:
			notes[idx] = _cur
		else:
			notes.append(_cur)
	_save()
	if _saved_lbl != null and is_instance_valid(_saved_lbl):
		_flash_saved()


func _close() -> void:
	_timer.stop()
	_commit()
	if _overlay != null and is_instance_valid(_overlay):
		_overlay.queue_free()
	_overlay = null
	_cur = {}
	Global.input_locked = false


func _flash_saved() -> void:
	_saved_lbl.text = "guardado ✓  ·  %d notas" % notes.size()
	_saved_lbl.add_theme_color_override("font_color", Global.COL_WARM)
	var tw := create_tween()
	tw.tween_interval(0.8)
	tw.tween_callback(func() -> void:
		if _saved_lbl != null and is_instance_valid(_saved_lbl):
			_saved_lbl.add_theme_color_override("font_color", Global.COL_TEXT_MUTED))


# ---------------------------------------------------------------------------
#  EXPORTAR (notas + ediciones de diálogo juntas)
# ---------------------------------------------------------------------------
const EMAIL_TO := "jsoladelarosa@gmail.com"

## Construye el payload (notas + ediciones de diálogo) y lo escribe a user://sOC_export.json.
func _write_export() -> Dictionary:
	_commit()   # asegura la nota que se está escribiendo
	var edits: Array = []
	for k in Global.dialogue_edits:
		edits.append(Global.dialogue_edits[k])
	var payload := {
		"app": "sOC",
		"version": str(ProjectSettings.get_setting("application/config/version", "")),
		"exported": Time.get_datetime_string_from_system(false, true),
		"notes": notes,
		"dialogue_edits": edits,
	}
	var f := FileAccess.open("user://sOC_export.json", FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(payload, "\t"))
		f.close()
	return payload

## Junta TODO en user://sOC_export.json, listo para pasar y aplicar los cambios.
func _export() -> void:
	var p := _write_export()
	Global.play_sfx(Global.SFX_NOTE, -3.0)
	_status("Exportado ✓  %d notas + %d diálogos → sOC_export.json" % [(p["notes"] as Array).size(), (p["dialogue_edits"] as Array).size()])

## Exporta y abre el correo (a EMAIL_TO) con el contenido en el cuerpo, listo para enviar.
func _email_export() -> void:
	var p := _write_export()
	var json := JSON.stringify(p, "\t")
	var nn := (p["notes"] as Array).size()
	var ne := (p["dialogue_edits"] as Array).size()
	var subject := "sOC export %s — %d notas, %d diálogos" % [str(p["version"]), nn, ne]
	var url := "mailto:%s?subject=%s&body=%s" % [EMAIL_TO, subject.uri_encode(), json.uri_encode()]
	Global.play_sfx(Global.SFX_NOTE, -3.0)
	var ok := OS.shell_open(url) == OK
	if ok:
		_status("Abriendo email a %s… (revisa y envía)" % EMAIL_TO)
	else:
		_status("No pude abrir el correo. El fichero está guardado: sOC_export.json")

func _status(txt: String) -> void:
	if _saved_lbl != null and is_instance_valid(_saved_lbl):
		_saved_lbl.text = txt
		_saved_lbl.add_theme_color_override("font_color", Global.COL_WARM)


# ---------------------------------------------------------------------------
#  CONTEXTO + PERSISTENCIA
# ---------------------------------------------------------------------------
func _detect_context() -> String:
	if Global.screen_context != "":
		return Global.screen_context
	var sc := get_tree().current_scene
	return sc.name if sc != null else "?"


func _index_of(id: Variant) -> int:
	for i in notes.size():
		if String((notes[i] as Dictionary).get("id", "")) == String(id):
			return i
	return -1


func _save() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({"notes": notes}, "\t"))
	f.close()


func _load() -> void:
	notes = []
	if not FileAccess.file_exists(PATH):
		return
	var f := FileAccess.open(PATH, FileAccess.READ)
	if f == null:
		return
	var data: Variant = JSON.parse_string(f.get_as_text())
	f.close()
	if typeof(data) == TYPE_DICTIONARY and data.has("notes"):
		notes = data["notes"] as Array
