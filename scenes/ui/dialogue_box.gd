extends CanvasLayer

signal dialogue_finished

var _lines: Array[String] = []
var _current_index: int = 0

@onready var _name_label: Label = $Panel/VBox/NPCName
@onready var _text_label: RichTextLabel = $Panel/VBox/DialogueText
@onready var _hint_label: Label = $Panel/VBox/AdvanceHint


func _ready() -> void:
	hide()


func display_text(speaker_name: String, lines: Array[String]) -> void:
	_lines = lines
	_current_index = 0
	_name_label.text = speaker_name
	_show_line()
	show()


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		get_viewport().set_input_as_handled()
		_advance()


func _advance() -> void:
	_current_index += 1
	if _current_index >= _lines.size():
		_close()
	else:
		_show_line()


func _show_line() -> void:
	_text_label.text = _lines[_current_index]
	var is_last: bool = _current_index >= _lines.size() - 1
	_hint_label.text = "[Click to close]" if is_last else "[Click to continue]"


func _close() -> void:
	hide()
	_lines = []
	_current_index = 0
	dialogue_finished.emit()
