extends Node2D
## Cachoeira da Floresta: água que rola para baixo (textura repetida), espuma e névoa embaixo.

var height := 64.0
var _spr: Sprite2D
var _scroll := 0.0
const SPEED := 90.0


func setup(h: float) -> void:
	height = h


func _ready() -> void:
	z_index = -3
	_spr = Sprite2D.new()
	_spr.texture = Game.tex("res://assets/props/waterfall.png")
	_spr.centered = false
	_spr.region_enabled = true
	_spr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_spr.region_rect = Rect2(0, 0, 28, height)
	_spr.position = Vector2(-14, 0)
	_spr.modulate.a = 0.85
	add_child(_spr)
	var foam := AnimatedSprite2D.new()
	foam.sprite_frames = Game.strip_frames("props/waterfall_foam")
	foam.play("default")
	foam.position = Vector2(0, height - 8)
	add_child(foam)
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/glow_magic.png")
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = Color(0.75, 0.95, 1.0, 0.35)
	g.scale = Vector2(1.6, 0.8)
	g.position = Vector2(0, height - 6)
	add_child(g)


func _process(delta: float) -> void:
	_scroll = fmod(_scroll + SPEED * delta, 64.0)
	_spr.region_rect = Rect2(0, -_scroll, 28, height)
