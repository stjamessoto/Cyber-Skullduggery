extends CharacterBody2D

signal npc_reached(npc_name: String, lines: Array[String])

enum PlayerState { MANUAL, AUTO_MOVING, IN_DIALOGUE }

const GRAVITY: float = 900.0
const MAX_SPEED: float = 300.0
const JUMP_VELOCITY: float = -520.0
const DEADZONE_X: float = 20.0
const JUMP_THRESHOLD_Y: float = 100.0
const WALK_SPEED: float = 280.0
const WALK_STOP_THRESHOLD: float = 72.0

@onready var _visuals: Node2D = $CharacterVisuals
@onready var _anim: AnimationPlayer = $AnimationPlayer

var _state: PlayerState = PlayerState.MANUAL
var _walk_target_x: float = 0.0
var _pending_npc_name: String = ""
var _pending_lines: Array[String] = []


func walk_to_npc(target_pos: Vector2, npc_name: String, lines: Array[String]) -> void:
	_walk_target_x = target_pos.x
	_pending_npc_name = npc_name
	_pending_lines = lines.duplicate()
	_state = PlayerState.AUTO_MOVING


func end_dialogue() -> void:
	_state = PlayerState.MANUAL


func _physics_process(delta: float) -> void:
	match _state:
		PlayerState.MANUAL:
			_apply_gravity(delta)
			_apply_mouse_movement()
			_check_jump()
			move_and_slide()
			_update_facing()
			_update_animation()
		PlayerState.AUTO_MOVING:
			_apply_gravity(delta)
			_auto_move()
			move_and_slide()
			_update_facing()
			_update_animation()
		PlayerState.IN_DIALOGUE:
			_apply_gravity(delta)
			velocity.x = 0.0
			move_and_slide()
			_stop_animation()


func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y += GRAVITY * delta


func _apply_mouse_movement() -> void:
	var mouse_pos: Vector2 = get_global_mouse_position()
	var diff_x: float = mouse_pos.x - global_position.x

	if abs(diff_x) <= DEADZONE_X:
		velocity.x = move_toward(velocity.x, 0.0, MAX_SPEED * 0.2)
		return

	var direction: float = sign(diff_x)
	var distance_ratio: float = clampf(abs(diff_x) / 200.0, 0.0, 1.0)
	velocity.x = direction * MAX_SPEED * distance_ratio


func _check_jump() -> void:
	if not is_on_floor():
		return
	var mouse_pos: Vector2 = get_global_mouse_position()
	var diff_y: float = global_position.y - mouse_pos.y
	if diff_y > JUMP_THRESHOLD_Y:
		velocity.y = JUMP_VELOCITY


func _auto_move() -> void:
	var diff_x: float = _walk_target_x - global_position.x
	if abs(diff_x) <= WALK_STOP_THRESHOLD:
		velocity.x = 0.0
		# Face toward the NPC (diff_x still has a valid sign here since we stop early).
		_visuals.scale.x = -1.0 if diff_x < 0.0 else 1.0
		_state = PlayerState.IN_DIALOGUE
		npc_reached.emit(_pending_npc_name, _pending_lines)
		_pending_npc_name = ""
		_pending_lines = []
	else:
		velocity.x = sign(diff_x) * WALK_SPEED


func _update_facing() -> void:
	if velocity.x > DEADZONE_X:
		_visuals.scale.x = 1.0
	elif velocity.x < -DEADZONE_X:
		_visuals.scale.x = -1.0


func _update_animation() -> void:
	if abs(velocity.x) > DEADZONE_X:
		if _anim.current_animation != "walk":
			_anim.play("walk")
	else:
		_stop_animation()


func _stop_animation() -> void:
	if _anim.current_animation == "walk":
		_anim.play("RESET")
