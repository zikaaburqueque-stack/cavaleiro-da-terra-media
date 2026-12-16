extends Node2D
## Fadinha companheira: voa ao lado do Slime, ilumina em volta e solta brilhos. Só enfeite.

var _t := 0.0
var _spr: AnimatedSprite2D
var _spark_t := 0.0


func _ready() -> void:
	z_index = 4
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/glow_warm.png")
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = Color(1.0, 0.95, 0.75, 0.4)
	g.scale = Vector2(1.1, 1.1)
	add_child(g)
	_spr = AnimatedSprite2D.new()
	_spr.sprite_frames = Game.strip_frames("props/fada")
	_spr.play("default")
	add_child(_spr)
	var p = Game.player
	if p:
		global_position = p.global_position + Vector2(-16, -36)


func _process(delta: float) -> void:
	_t += delta
	var p = Game.player
	if p == null or not is_instance_valid(p):
		return
	var target: Vector2 = p.global_position + Vector2(-18 * p.facing + sin(_t * 1.3) * 6, -38 + sin(_t * 2.6) * 4)
	global_position = global_position.lerp(target, minf(1.0, delta * 4.0))
	_spr.flip_h = p.facing < 0
	_spark_t -= delta
	if _spark_t <= 0.0 and Game.level:
		_spark_t = 0.35
		var f = Game.level.fx("effects/glint", global_position + Vector2(randf_range(-4, 4), randf_range(2, 6)), false, true)
		if f:
			f.modulate = Color(1.0, 0.95, 0.7, 0.7)
			f.scale = Vector2(0.6, 0.6)
