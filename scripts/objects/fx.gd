extends AnimatedSprite2D
## Efeito visual de uma só vez (faíscas, poeira, cortes, explosões). Some ao terminar.

var follow: Node2D = null
var follow_offset := Vector2.ZERO


func setup(key: String, additive := false) -> void:
	sprite_frames = Game.strip_frames(key)
	if additive:
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		material = mat


func _ready() -> void:
	play("default")
	animation_finished.connect(queue_free)
	if sprite_frames.get_animation_loop("default"):
		get_tree().create_timer(1.0).timeout.connect(queue_free)


func _process(_delta: float) -> void:
	if follow != null and is_instance_valid(follow):
		global_position = follow.global_position + follow_offset
