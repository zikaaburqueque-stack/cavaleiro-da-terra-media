extends Node2D
## Arco de saída da região. Leva para a próxima região (ou ao final do jogo, no Santuário).
## Só pode ser usado depois de derrotar o guardião da área, quando houver um.

const RegionData = preload("res://scripts/data/region_data.gd")
const RegionText = preload("res://scripts/data/region_text.gd")

var id := ""


func setup(exit_id: String) -> void:
	id = exit_id


func _ready() -> void:
	add_to_group("interactable")
	var spr := AnimatedSprite2D.new()
	spr.sprite_frames = Game.strip_frames("props/exit_arch")
	spr.offset = Vector2(0, -32)
	add_child(spr)
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/glow_warm.png")
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = Color(0.6, 1.0, 0.6, 0.35)
	g.position = Vector2(0, -24)
	g.scale = Vector2(1.5, 2.0)
	add_child(g)


func next_region() -> String:
	var lvl = Game.level
	if lvl == null:
		return ""
	return String(RegionData.REGIONS[lvl.region].proxima)


func can_interact() -> bool:
	return true


func get_prompt() -> String:
	var nxt := next_region()
	if nxt == "":
		return "Encerrar a jornada"
	return "Seguir para " + String(RegionText.REGION_NAMES[nxt])


func interact(_player) -> void:
	if Game.level and not Game.level.boss_already_defeated():
		if Game.main:
			Game.main.toast("O guardião desta região ainda bloqueia o caminho.")
		return
	var nxt := next_region()
	if Game.main:
		if nxt == "":
			Game.progress.stage_complete = true
			Game.save_progress()
			Game.main.show_ending()
		else:
			Game.main.go_to_region(nxt)
