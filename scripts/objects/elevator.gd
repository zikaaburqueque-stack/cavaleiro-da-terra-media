extends AnimatableBody2D
## Elevador da mina: plataforma de madeira que sobe e desce entre dois pontos.
## Espera um pouco em cada ponta. O jogador é carregado pela física da plataforma.

var width := 48.0
var bottom_y := 0.0
var top_y := 0.0
var _dir := -1
var _wait := 1.0
const SPEED := 55.0


func setup(w: float, by: float, ty: float) -> void:
	width = w
	bottom_y = by
	top_y = ty


func _ready() -> void:
	sync_to_physics = true
	collision_layer = 1 << (Game.L_ONEWAY - 1)
	collision_mask = 0
	var cs := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = Vector2(width, 6)
	cs.shape = shape
	cs.position = Vector2(width / 2, 3)
	cs.one_way_collision = true
	add_child(cs)
	var vis := Node2D.new()
	add_child(vis)
	vis.draw.connect(func():
		vis.draw_rect(Rect2(0, 0, width, 6), Color(0.48, 0.34, 0.21))
		vis.draw_rect(Rect2(0, 0, width, 1), Color(0.65, 0.48, 0.3))
		vis.draw_rect(Rect2(0, 5, width, 1), Color(0.3, 0.21, 0.13))
		for k in range(0, int(width), 8):
			vis.draw_rect(Rect2(k, 1, 1, 4), Color(0.3, 0.21, 0.13))
		# cordas
		vis.draw_line(Vector2(3, 0), Vector2(3, -400), Color(0.55, 0.45, 0.32), 1.0)
		vis.draw_line(Vector2(width - 3, 0), Vector2(width - 3, -400), Color(0.55, 0.45, 0.32), 1.0))
	vis.queue_redraw()
	z_index = -1


func _physics_process(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		return
	position.y += _dir * SPEED * delta
	if _dir < 0 and position.y <= top_y:
		position.y = top_y
		_dir = 1
		_wait = 1.2
	elif _dir > 0 and position.y >= bottom_y:
		position.y = bottom_y
		_dir = -1
		_wait = 1.2
