extends Node2D
## Baú com moedas. Fica aberto para sempre depois de saqueado.

var id := ""
var coins := 40
var opened := false
var treasure := false  # baú do tesouro: relíquia garantida, brilho dourado
var _glow: Sprite2D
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
	if treasure:
		spr.modulate = Color(1.15, 1.05, 0.8)
		if not opened:
			_glow = Sprite2D.new()
			_glow.texture = load("res://assets/ambient/glow.png")
			_glow.modulate = Color(1.0, 0.82, 0.35, 0.55)
			_glow.position = Vector2(0, -10)
			_glow.z_index = -1
			var mat := CanvasItemMaterial.new()
			mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
			_glow.material = mat
			add_child(_glow)


func can_interact() -> bool:
	return not opened


func get_prompt() -> String:
	return "Abrir baú do tesouro" if treasure else "Abrir baú"


func _process(_delta: float) -> void:
	if _glow:
		var k := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.004)
		_glow.scale = Vector2.ONE * (5.0 + 1.5 * k)
		_glow.modulate.a = 0.35 + 0.3 * k


func interact(_player) -> void:
	if opened:
		return
	opened = true
	Game.mark("opened", id)
	spr.play("default")
	Sfx.play("chest_open")
	if Game.level:
		Game.level.spawn_coin_burst(global_position + Vector2(0, -12), int(coins / 5.0))
		if treasure or randf() < 0.6:
			Game.level.spawn_relic(global_position + Vector2(0, -16))
		if treasure:
			Sfx.play("secret")
			if Game.main:
				Game.main.popup_text("Tesouro da Torre!", global_position + Vector2(0, -30), Color(1.0, 0.85, 0.4), 10)
	if _glow:
		_glow.queue_free()
		_glow = null
		Game.level.fx("effects/flare", global_position, false, true)
	Game.save_progress()
