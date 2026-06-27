extends Node

signal inventory_changed

var current_island: String = ""
var inventory: Dictionary = {}  # item_id -> quantity
var quest_flags: Dictionary = {}


func add_item(item_id: String) -> void:
	if inventory.has(item_id):
		inventory[item_id] += 1
	else:
		inventory[item_id] = 1
	inventory_changed.emit()


func has_item(item_id: String) -> bool:
	return inventory.has(item_id) and inventory[item_id] > 0


func remove_item(item_id: String) -> void:
	if not has_item(item_id):
		return
	inventory[item_id] -= 1
	if inventory[item_id] <= 0:
		inventory.erase(item_id)
	inventory_changed.emit()


func set_flag(flag_name: String, value: bool) -> void:
	quest_flags[flag_name] = value


func get_flag(flag_name: String) -> bool:
	return quest_flags.get(flag_name, false)
