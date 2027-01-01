extends PresentView
class_name RefuteView
## Señuelo jugable: un sospechoso o un rumor sostiene algo y el jugador elige qué pista
## de la libreta lo desmiente. Si falla, Lucía duda y se reintenta sin castigo.
## Se abre DENTRO de un diálogo (beat {"refute": id}); los datos están en Story.REFUTE.


func start(data: Dictionary) -> void:
	_data = data
	_lie = String(data.claim)
	_apply_bg(String(data.get("bg", "")))
	_build_phase2()
	modulate.a = 0.0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.35)


func _accepted() -> Array:
	return _data.accept


func _on_evidence(is_correct: bool) -> void:
	if _finished:
		return
	var line := String(_data.ok if is_correct else _data.doubt)
	Global.play_sfx(Global.SFX_CONFIRM if is_correct else Global.SFX_BACK, -4.0)
	Global.play_voice("detective", line)
	_flash_toast(Global.loc(line), Global.COL_WARM if is_correct else Global.COL_TEXT)
	if is_correct:
		_finish()
