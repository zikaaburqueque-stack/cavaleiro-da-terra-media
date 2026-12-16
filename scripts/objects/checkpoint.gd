extends Node2D
## Estandarte de Valdora: ponto de descanso. Acende ao ser tocado, salva o progresso,
## recupera vida e poções, faz os inimigos voltarem e abre o menu de descanso (forja, diário).

var id := ""
var index := 0
var lit := false
var spr: AnimatedSprite2D
var glow: Sprite2D


func setup(cp_id: String, idx: int) -> void:
	id = cp_id
	index = idx


func _ready() -> void:
	add_to_group("interactable")
	spr = AnimatedSprite2D.new()
	spr.sprite_frames = Game.strip_frames("props/banner")
	spr.offset = Vector2(0, -24)
	spr.stop()
	spr.frame = 0
	add_child(spr)
	glow = Sprite2D.new()
	glow.texture = Game.tex("res://assets/effects/glow_warm.png")
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = mat
	glow.position = Vector2(0, -46)
	glow.scale = Vector2(1.1, 1.1)
	glow.modulate.a = 0.0
	glow.z_index = 4
	add_child(glow)
	if Game.progress.checkpoint == id:
		set_lit(true, false)


func set_lit(on: bool, animate := true) -> void:
	lit = on
	if on:
		spr.play("default")
		if not animate:
			spr.frame = 5
		glow.modulate.a = 0.6
	else:
		spr.stop()
		spr.frame = 0
		glow.modulate.a = 0.0


func _process(_delta: float) -> void:
	if lit and spr.frame >= 8:
		spr.frame = 5


func can_interact() -> bool:
	return true


func get_prompt() -> String:
	return "Descansar"


func interact(player) -> void:
	var first := not lit
	for cp in get_tree().get_nodes_in_group("interactable"):
		if cp != self and cp.has_method("set_lit") and cp.lit:
			cp.set_lit(false)
	set_lit(true)
	Game.progress.checkpoint = id
	Sfx.play("checkpoint")
	if Game.level:
		Game.level.fx("effects/flare", global_position + Vector2(0, -2), false, true)
	player.refill()
	if Game.level:
		Game.level.respawn_enemies(global_position)
	Game.save_progress()
	if Game.main:
		Game.main.open_rest_menu(first)
