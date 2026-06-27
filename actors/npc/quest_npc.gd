extends Area2D

@export var npc_name: String = "Unknown"
@export var required_item: String = ""
@export var reward_item: String = ""
@export var dialogue_before_trade: Array[String] = []
@export var dialogue_after_trade: Array[String] = []

var _player_in_range: bool = false
var _trade_completed: bool = false

# Flag key written to GlobalState after a successful trade.
var _trade_flag: String:
	get: return "trade_done_%s" % npc_name.to_lower().replace(" ", "_")


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _unhandled_input(event: InputEvent) -> void:
	if not _player_in_range:
		return
	if event.is_action_pressed("interact"):
		_handle_interaction()


func _handle_interaction() -> void:
	if _trade_completed or GlobalState.get_flag(_trade_flag):
		_speak(dialogue_after_trade)
		return

	if not GlobalState.has_item(required_item):
		_speak(dialogue_before_trade)
		return

	# Execute trade
	GlobalState.remove_item(required_item)
	GlobalState.add_item(reward_item)
	GlobalState.set_flag(_trade_flag, true)
	_trade_completed = true
	_speak(dialogue_after_trade)


func _speak(lines: Array[String]) -> void:
	# Placeholder — wire this to your dialogue UI node.
	for line in lines:
		print("[%s]: %s" % [npc_name, line])


func _on_body_entered(body: Node2D) -> void:
	if body.is_in_group("player"):
		_player_in_range = true


func _on_body_exited(body: Node2D) -> void:
	if body.is_in_group("player"):
		_player_in_range = false
