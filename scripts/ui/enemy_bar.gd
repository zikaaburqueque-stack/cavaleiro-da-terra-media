extends Node2D
## Barra de vida em cima do inimigo (aparece quando ele já levou dano) e sombra suave nos pés.

var foe: Node2D
var _shown := 1.0
var _alpha := 0.0


func _ready() -> void:
	z_index = 7
	foe = get_parent()


func _process(delta: float) -> void:
	if foe == null or not is_instance_valid(foe):
		return
	var frac: float = clampf(foe.hp / maxf(1.0, foe.max_hp), 0.0, 1.0)
	_shown = move_toward(_shown, frac, delta * 0.8)
	var want := 1.0 if (frac < 0.999 and not foe.dead) else 0.0
	_alpha = move_toward(_alpha, want, delta * (6.0 if want > 0.0 else 2.5))
	queue_redraw()


func _draw() -> void:
	if foe == null or foe.is_boss or _alpha <= 0.01:
		return
	var r: Rect2 = foe.get_hurt_rect()
	var w := clampf(r.size.x + 6.0, 18.0, 40.0)
	var top := r.position - foe.global_position
	var pos := Vector2(-w / 2.0, top.y - 7.0)
	var frac: float = clampf(foe.hp / maxf(1.0, foe.max_hp), 0.0, 1.0)
	var a := _alpha
	draw_rect(Rect2(pos - Vector2(1, 1), Vector2(w + 2, 4)), Color(0.04, 0.03, 0.05, 0.85 * a))
	draw_rect(Rect2(pos, Vector2(w, 2)), Color(0.2, 0.12, 0.14, a))
	draw_rect(Rect2(pos, Vector2(w * _shown, 2)), Color(1.0, 0.92, 0.7, a))
	var col := Color(0.86, 0.2, 0.22, a) if not foe.is_elite else Color(1.0, 0.75, 0.2, a)
	draw_rect(Rect2(pos, Vector2(w * frac, 2)), col)
	draw_rect(Rect2(pos, Vector2(w * frac, 0.6)), Color(1, 0.6, 0.6, 0.7 * a))
