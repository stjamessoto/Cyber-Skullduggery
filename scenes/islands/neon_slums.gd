extends Node2D

const PLAYER_SCENE: PackedScene = preload("res://actors/player/player.tscn")
const DIALOGUE_SCENE: PackedScene = preload("res://scenes/ui/dialogue_box.tscn")

# Temporary floor dimensions for playtesting — replace once real collision geometry exists.
const FLOOR_WIDTH: float = 2000.0
const FLOOR_HEIGHT: float = 40.0
const FLOOR_Y_OFFSET: float = 20.0

var _player: CharacterBody2D = null
var _dialogue_box: CanvasLayer = null


func _ready() -> void:
	_spawn_player()
	_spawn_temp_floor()
	_setup_dialogue()
	# Defer NPC wiring so all scene-file nodes have finished _ready().
	call_deferred("_connect_npcs")


func _spawn_player() -> void:
	var player: CharacterBody2D = PLAYER_SCENE.instantiate()
	add_child(player)
	_player = player
	_player.npc_reached.connect(_on_npc_reached)

	var spawn: Marker2D = $SpawnPoint
	player.global_position = spawn.global_position

	var cam := Camera2D.new()
	cam.enabled = true
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 8.0
	player.add_child(cam)


func _spawn_temp_floor() -> void:
	var body := StaticBody2D.new()

	var shape := RectangleShape2D.new()
	shape.size = Vector2(FLOOR_WIDTH, FLOOR_HEIGHT)

	var col := CollisionShape2D.new()
	col.shape = shape

	var rect := ColorRect.new()
	rect.color = Color(0.18, 0.82, 0.98)
	rect.size = Vector2(FLOOR_WIDTH, FLOOR_HEIGHT)
	rect.position = Vector2(-FLOOR_WIDTH / 2.0, -FLOOR_HEIGHT / 2.0)
	# Prevent this rect from consuming mouse events and blocking NPC click detection.
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE

	body.add_child(col)
	body.add_child(rect)
	add_child(body)

	var spawn: Marker2D = $SpawnPoint
	body.global_position = Vector2(
		spawn.global_position.x,
		spawn.global_position.y + FLOOR_Y_OFFSET + (FLOOR_HEIGHT / 2.0)
	)


func _setup_dialogue() -> void:
	_dialogue_box = DIALOGUE_SCENE.instantiate()
	add_child(_dialogue_box)
	_dialogue_box.dialogue_finished.connect(_on_dialogue_finished)


func _connect_npcs() -> void:
	for npc in get_tree().get_nodes_in_group("npc"):
		npc.interaction_requested.connect(_on_interaction_requested)


func _on_interaction_requested(npc_pos: Vector2, npc_name: String, lines: Array[String]) -> void:
	if _dialogue_box.visible:
		return
	_player.walk_to_npc(npc_pos, npc_name, lines)


func _on_npc_reached(npc_name: String, lines: Array[String]) -> void:
	_dialogue_box.display_text(npc_name, lines)


func _on_dialogue_finished() -> void:
	_player.end_dialogue()
