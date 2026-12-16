extends CharacterBody2D
## Base comum para o cavaleiro e os inimigos: vida, sprite, direção, piscar ao sofrer dano.

const GRAVITY := 1150.0
const MAX_FALL := 440.0
const FLASH_SHADER := """
shader_type canvas_item;
uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	COLOR = vec4(mix(c.rgb, flash_color.rgb, flash), c.a * COLOR.a);
}
"""
static var _shader: Shader = null
const ArtHD = preload("res://scripts/actors/art_hd.gd")

var max_hp := 100.0
var hp := 100.0
var facing := 1
var team := "enemy"
var hurt_size := Vector2(14, 28)
var visual: Node2D
var sprite: AnimatedSprite2D
var sheet_key := ""
var anim_sub := 1  # quadros por quadro-chave (o cavaleiro tem quadros intermediários)
var dead := false
var invuln := 0.0
var _flash := 0.0
var _mat: ShaderMaterial


func level() -> Node:
	return Game.level


func setup_sprite(key: String) -> void:
	sheet_key = key
	if visual == null:
		visual = Node2D.new()
		visual.name = "Visual"
		add_child(visual)
		sprite = AnimatedSprite2D.new()
		sprite.centered = false
		visual.add_child(sprite)
		if _shader == null:
			_shader = Shader.new()
			_shader.code = FLASH_SHADER
		_mat = ShaderMaterial.new()
		_mat.shader = _shader
		sprite.material = _mat
	var cur := sprite.animation
	var cur_frame := sprite.frame
	anim_sub = Game.sheet_sub(key)
	sprite.sprite_frames = Game.sheet_frames(key)
	sprite.offset = -Game.sheet_origin(key)
	if sprite.sprite_frames.has_animation(cur):
		sprite.play(cur)
		sprite.frame = mini(cur_frame, sprite.sprite_frames.get_frame_count(cur) - 1)
	# arte nova em alta definição (inimigos que já têm a arte do Léo)
	var old := visual.get_node_or_null("ArtHD")
	if old:
		old.queue_free()
	if ArtHD.has_art(key):
		var art = ArtHD.new()
		art.name = "ArtHD"
		art.setup(sprite, self, key)
		visual.add_child(art)


func setup_body(size: Vector2, layer: int) -> void:
	var cs := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = size
	cs.shape = shape
	cs.position = Vector2(0, -size.y / 2)
	add_child(cs)
	collision_layer = 1 << (layer - 1)
	collision_mask = (1 << (Game.L_WORLD - 1)) | (1 << (Game.L_ONEWAY - 1))
	floor_snap_length = 4.0
	floor_max_angle = deg_to_rad(50)


func set_facing(d: int) -> void:
	if d == 0:
		return
	facing = 1 if d > 0 else -1
	if visual:
		visual.scale.x = facing


func play(anim: String, restart := false) -> void:
	if sprite == null or not sprite.sprite_frames.has_animation(anim):
		return
	if sprite.animation != anim or restart or not sprite.is_playing():
		sprite.play(anim)
		if restart:
			sprite.frame = 0
			sprite.play(anim)


## Quadro-chave atual (independe de quantos quadros intermediários a animação tem).
func kf() -> int:
	return int(sprite.frame / anim_sub)


func set_kf(k: int) -> void:
	sprite.frame = k * anim_sub


func anim_done() -> bool:
	return not sprite.is_playing() or (not sprite.sprite_frames.get_animation_loop(sprite.animation) and sprite.frame >= sprite.sprite_frames.get_frame_count(sprite.animation) - 1 and sprite.frame_progress >= 0.95)


func get_hurt_rect() -> Rect2:
	return Rect2(global_position + Vector2(-hurt_size.x / 2, -hurt_size.y), hurt_size)


func apply_gravity(delta: float, mult := 1.0) -> void:
	velocity.y = minf(velocity.y + GRAVITY * mult * delta, MAX_FALL)


func flash(amount := 1.0, col := Color.WHITE) -> void:
	if not Game.settings.flashes:
		amount *= 0.5
	_flash = amount
	if _mat:
		_mat.set_shader_parameter("flash_color", col)


func _process_flash(delta: float) -> void:
	if _mat:
		_flash = maxf(0.0, _flash - delta * 8.0)
		_mat.set_shader_parameter("flash", _flash)


## Retângulo de ataque no espaço do mundo a partir de [cx, cy, w, h] (olhando para a direita).
func box_rect(box: Array) -> Rect2:
	var cx := float(box[0]) * facing
	var cy := float(box[1])
	var w := float(box[2])
	var h := float(box[3])
	return Rect2(global_position + Vector2(cx - w / 2, cy - h / 2), Vector2(w, h))


func receive_hit(_info: Dictionary) -> String:
	return "ignorado"
