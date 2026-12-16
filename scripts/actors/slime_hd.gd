extends Node2D
## Slime Guerreiro em alta definição, com a arte feita pelo Léo (importada por tools/import_slime_art.py).
## A animação continua sendo tocada pelo AnimatedSprite2D de sempre (mesmos quadros e tempos — a lógica
## de combate usa esses quadros); este nó lê o quadro atual e desenha o quadro correspondente da arte,
## a partir de um atlas 3x maior, com filtro suave. O sprite pequeno fica invisível.

const ART = preload("res://scripts/data/slime_art.gd")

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
var armor := ""
var _mat: ShaderMaterial
var _atlas := {}


func setup(sprite: AnimatedSprite2D, owner_actor: Node = null) -> void:
	src = sprite
	actor = owner_actor


func _ready() -> void:
	var sh := Shader.new()
	sh.code = FLASH_SHADER
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	material = _mat
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR


func _tex(suffix: String) -> Texture2D:
	if not _atlas.has(suffix):
		_atlas[suffix] = load("res://assets/characters/slime_art%s.png" % suffix)
	return _atlas[suffix]


func _process(_delta: float) -> void:
	if src == null or not is_instance_valid(src):
		return
	# o sprite pequeno continua tocando a animação (a lógica usa os quadros), mas fica invisível
	src.self_modulate.a = 0.0
	visible = src.visible
	scale = src.scale
	if actor and actor.get("_flash") != null:
		_mat.set_shader_parameter("flash", float(actor._flash))
		var am = actor.get("_mat")
		if am:
			_mat.set_shader_parameter("flash_color", am.get_shader_parameter("flash_color"))
	if actor and actor.get("sheet_key") != null:
		var k: String = String(actor.sheet_key)
		var i := k.find("knight_espadao")
		armor = k.substr(i + 14) if i >= 0 else ""
	queue_redraw()


## Quadro da arte usado agora: [x, y, largura, altura, pé_x, pé_y] no atlas.
func current_frame() -> Array:
	if src == null or not ART.MAP.has(src.animation):
		return []
	var m: Array = ART.MAP[src.animation]
	var j := int(m[clampi(src.frame, 0, m.size() - 1)])
	var frames: Array = ART.FRAMES.get(armor, ART.FRAMES[""])
	return frames[j]


func _draw() -> void:
	var fr := current_frame()
	if fr.is_empty():
		return
	var hd := float(ART.HD)
	# sombra suave no chão
	var n := 20
	var pts := PackedVector2Array()
	for i in n:
		var a := TAU * i / n
		pts.append(Vector2(cos(a) * 15.0, sin(a) * 2.4 + 0.6))
	draw_colored_polygon(pts, Color(0, 0, 0, 0.26))
	var rect := Rect2(-float(fr[4]) / hd, -float(fr[5]) / hd, float(fr[2]) / hd, float(fr[3]) / hd)
	draw_texture_rect_region(_tex(armor), rect, Rect2(fr[0], fr[1], fr[2], fr[3]))
