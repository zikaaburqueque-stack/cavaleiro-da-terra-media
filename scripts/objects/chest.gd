extends Node2D
## Baú com moedas. Fica aberto para sempre depois de saqueado.

var id := ""
var coins := 40
var opened := false
var spr: AnimatedSprite2D


func setup(chest_id: String, amount: int) -> void:
	id = chest_id
	coins = amount


func _ready() -> void:
	add_to_group("interactable")
	spr = AnimatedSprite2D.new()
	spr.sprite_frames = Game.strip_frames("props/chest")
	spr.offset = Vector2(0, -10)
	add_child(spr)
	opened = Game.is_marked("opened", id)
	spr.stop()
	spr.frame = 4 if opened else 0


func can_interact() -> bool:
	return not opened


func get_prompt() -> String:
	return "Abrir baú"


func interact(_player) -> void:
	if opened:
		return
	opened = true
	Game.mark("opened", id)
	spr.play("default")
	Sfx.play("chest_open")
	if Game.level:
		Game.level.spawn_coin_burst(global_position + Vector2(0, -12), int(coins / 5.0))
		if randf() < 0.6:
			Game.level.spawn_relic(global_position + Vector2(0, -16))
		Game.level.fx("effects/flare", global_position, false, true)
	Game.save_progress()
