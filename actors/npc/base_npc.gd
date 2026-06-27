extends CharacterBody2D

signal interaction_requested(npc_position: Vector2, npc_name: String, lines: Array[String])

@export var npc_name: String = "NPC"
@export var dialogue_lines: Array[String] = [
	"Ahoy there, cyber-deck hand!",
	"Welcome to the Neon Slums.",
	"Watch your step around the high-voltage lines.",
]


func _ready() -> void:
	add_to_group("npc")


func _input_event(_viewport: Viewport, event: InputEvent, _shape_idx: int) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		print("NPC Clicked! Dialogue array size: ", dialogue_lines.size())
		if not dialogue_lines.is_empty():
			interaction_requested.emit(global_position, npc_name, dialogue_lines)
