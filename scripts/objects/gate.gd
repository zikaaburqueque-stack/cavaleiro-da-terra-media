extends Node2D
## Portões de grade: "locked" (abre com a chave) e "arena" (fecha durante a luta com o chefe).

var id := ""
var mode := "locked"
var height := 48
var closed := true
var spr: AnimatedSprite2D
var body: StaticBody2D
var shape: CollisionShape2D


func setup(gate_id: String, m: String, h: int) -> void:
	id = gate_id
	mode = m
	height = h


func _ready() -> void:
	add_to_group("gates")
	if mode == "locked":
		add_to_group("interactable")
	spr = AnimatedSprite2D.new()
	spr.sprite_frames = Game.strip_frames("props/gate" if height <= 48 else "props/arena_gate")
	spr.centered = false
	spr.position = Vector2(0, height - spr.sprite_frames.get_frame_texture("default", 0).get_height())
	add_child(spr)
	body = StaticBody2D.new()
	body.collision_layer = 1 << (Game.L_WORLD - 1)
	shape = CollisionShape2D.new()
	var r := RectangleShape2D.new()
	r.size = Vector2(16, height)
	shape.shape = r
	shape.position = Vector2(8, height / 2.0)
	body.add_child(shape)
	add_child(body)
	if mode == "locked":
		if Game.is_marked("gates", id):
			open(true)
		else:
			_set_closed(true)
	else:
		open(true)


func _set_closed(c: bool) -> void:
	closed = c
	shape.set_deferred("disabled", not c)


func interact_pos() -> Vector2:
	return global_position + Vector2(8, height)


func is_closed() -> bool:
	return closed


func get_rect() -> Rect2:
	return Rect2(global_position, Vector2(16, height))


func open(instant := false) -> void:
	_set_closed(false)
	if instant:
		spr.stop()
		spr.frame = spr.sprite_frames.get_frame_count("default") - 1
	else:
		spr.play("default")
		Sfx.play("gate_open")


func close() -> void:
	_set_closed(true)
	spr.play_backwards("default")
	Sfx.play("gate_open", -2.0)
	if Game.level:
		Game.level.add_shake(3.0)


func can_interact() -> bool:
	return mode == "locked" and closed


func get_prompt() -> String:
	return "Destrancar" if int(Game.progress.keys) > 0 else "Trancado"


func interact(_player) -> void:
	if int(Game.progress.keys) <= 0:
		Sfx.play("ui_back")
		if Game.main:
			Game.main.toast("O portão está trancado. Procure a chave.")
		return
	Game.progress.keys = int(Game.progress.keys) - 1
	Game.mark("gates", id)
	Game.save_progress()
	open()
	remove_from_group("interactable")
