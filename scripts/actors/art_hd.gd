extends Node2D
## Arte em alta definição de um inimigo (feita pelo Léo, importada por tools/import_enemy_art.py).
## O AnimatedSprite2D antigo continua tocando a animação (a IA e os golpes usam os quadros dele),
## mas fica invisível; este nó desenha o quadro correspondente da arte nova, com filtro suave.

const EnemyArt = preload("res://scripts/data/enemy_art.gd")

const FLASH_SHADER := """
shader_type canvas_item;
uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	COLOR = vec4(mix(c.rgb, flash_color.rgb, flash), c.a);
}
"""

var src: AnimatedSprite2D
var actor: Node = null
var key := ""
var _data: Dictionary
var _tex: Texture2D
var _mat: ShaderMaterial


static func has_art(sheet_key: String) -> bool:
	return EnemyArt.ART.has(sheet_key)


func setup(sprite: AnimatedSprite2D, owner_actor: Node, sheet_key: String) -> void:
	src = sprite
	actor = owner_actor
	key = sheet_key
	_data = EnemyArt.ART[key]
	_tex = load(String(_data.atlas))


func _ready() -> void:
	var sh := Shader.new()
	sh.code = FLASH_SHADER
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	material = _mat
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func _process(_delta: float) -> void:
	if src == null or not is_instance_valid(src):
		return
	src.self_modulate.a = 0.0
	visible = src.visible
	scale = src.scale
	if actor and actor.get("_flash") != null:
		_mat.set_shader_parameter("flash", float(actor._flash))
		var am = actor.get("_mat")
		if am:
			_mat.set_shader_parameter("flash_color", am.get_shader_parameter("flash_color"))
	queue_redraw()


func _draw() -> void:
	if src == null or not _data.map.has(src.animation):
		return
	var m: Array = _data.map[src.animation]
	var fr: Array = _data.frames[int(m[clampi(src.frame, 0, m.size() - 1)])]
	var hd := float(EnemyArt.HD)
	var rect := Rect2(-float(fr[4]) / hd, -float(fr[5]) / hd, float(fr[2]) / hd, float(fr[3]) / hd)
	draw_texture_rect_region(_tex, rect, Rect2(fr[0], fr[1], fr[2], fr[3]))
