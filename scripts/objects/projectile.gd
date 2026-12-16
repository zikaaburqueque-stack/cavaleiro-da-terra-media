extends Node2D
## Projéteis e ondas: dardo arcano, esfera explosiva, runa teleguiada, flecha, ondas de chão,
## destroços do chefe. Usa retângulos para acertar e o mapa da fase para colidir com paredes.

const Combat = preload("res://scripts/combat/combat.gd")

var kind := "bolt"
var team := "player"
var velocity := Vector2.ZERO
var info: Dictionary = {}
var life := 3.0
var gravity := 0.0
var pierce := 0
var homing := false
var radius := 0.0
var max_dist := 9999.0
var size := Vector2(8, 6)
var hit_list: Array = []
var _start := Vector2.ZERO
var _sprite: AnimatedSprite2D
var _dead := false
var _target: Node2D = null
var _t := 0.0


func setup(k: String, t: String, vel: Vector2, inf: Dictionary) -> void:
	kind = k
	team = t
	velocity = vel
	info = inf
	info.projetil = true


func _ready() -> void:
	_start = global_position
	var key := ""
	match kind:
		"bolt":
			key = "effects/bolt"
			size = Vector2(10, 8)
			life = 1.6
		"sphere":
			key = "effects/sphere"
			size = Vector2(16, 16)
			life = 2.0
		"rune":
			key = "effects/rune"
			size = Vector2(10, 10)
			life = 3.0
		"arrow":
			key = "effects/arrow"
			size = Vector2(12, 4)
			life = 2.5
		"wave_stone":
			key = "effects/shockwave_stone"
			size = Vector2(22, 24)
			life = 2.0
		"wave_gold":
			key = "effects/shockwave"
			size = Vector2(22, 24)
			life = 2.0
		"wave_boss":
			key = "effects/shockwave_stone"
			size = Vector2(24, 26)
			life = 3.0
		"debris":
			key = "props/debris"
			size = Vector2(14, 14)
			life = 4.0
			gravity = 520.0
	_sprite = AnimatedSprite2D.new()
	_sprite.sprite_frames = Game.strip_frames(key)
	_sprite.play("default")
	add_child(_sprite)
	if kind.begins_with("wave"):
		_sprite.offset = Vector2(0, -14)
		_sprite.speed_scale = 0.6
		if velocity.x < 0:
			_sprite.flip_h = true
		if kind == "wave_boss":
			_sprite.modulate = Color(1, 0.6, 0.85)
	if kind in ["bolt", "sphere", "rune"]:
		var g := Sprite2D.new()
		g.texture = Game.tex("res://assets/effects/glow_magic.png")
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		g.material = mat
		g.modulate.a = 0.5
		g.scale = Vector2.ONE * (0.6 if kind != "sphere" else 1.1)
		add_child(g)
	if team == "enemy":
		add_to_group("enemy_projectiles")
	_orient()


func _orient() -> void:
	if kind in ["bolt", "arrow", "rune"]:
		rotation = velocity.angle()


func _physics_process(delta: float) -> void:
	if _dead:
		return
	_t += delta
	life -= delta
	if life <= 0.0:
		_finish(false)
		return
	if homing:
		_home(delta)
	velocity.y += gravity * delta
	global_position += velocity * delta
	if kind in ["arrow", "bolt", "rune"]:
		_orient()
	if kind == "debris":
		rotation += delta * 6.0
	var lvl = Game.level
	if lvl == null:
		return
	if kind.begins_with("wave"):
		# ondas seguem o chão e param em paredes ou buracos
		var ahead := global_position + Vector2(sign(velocity.x) * 8, -6)
		if lvl.is_solid_at(ahead) or not lvl.is_solid_at(global_position + Vector2(0, 4)) and lvl.cell_at(global_position + Vector2(0, 4)) != "=":
			_finish(false)
			return
		if global_position.distance_to(_start) > max_dist:
			_finish(false)
			return
		_sprite.modulate.a = clampf(1.2 - global_position.distance_to(_start) / max_dist, 0.2, 1.0)
	elif lvl.is_solid_at(global_position):
		_finish(true)
		return
	var rect := Rect2(global_position - size / 2 + (Vector2(0, -12) if kind.begins_with("wave") else Vector2.ZERO), size)
	var group := "enemies" if team == "player" else "player"
	var res := Combat.strike(self, rect, info, hit_list, group)
	for r in res:
		var target: Node = r[0]
		var result: String = r[1]
		if result == "aparado" and team == "enemy":
			_reflect()
			return
		if result == "esquivado" or result == "ignorado":
			hit_list.erase(target)
			continue
		if team == "player" and (result == "acerto" or result == "morto") and lvl:
			lvl.hit_stop(0.03)
			lvl.fx("effects/spark_magic" if info.tipo == "magia" else "effects/spark_hit", global_position, false, true)
		if kind.begins_with("wave"):
			continue
		if pierce > 0:
			pierce -= 1
			continue
		_finish(true)
		return


func _home(delta: float) -> void:
	if _t < 0.25:
		velocity = velocity.move_toward(Vector2(velocity.x, -20), 400 * delta)
		return
	if _target == null or not is_instance_valid(_target) or _target.dead:
		_target = Combat.nearest(self, "enemies", 260.0)
	if _target:
		var to: Vector2 = (_target.get_hurt_rect().get_center() - global_position).normalized()
		velocity = velocity.lerp(to * 300.0, minf(1.0, delta * 6.0))
	else:
		velocity = velocity.lerp(Vector2(velocity.x, 200), delta * 2.0)


func _reflect() -> void:
	team = "player"
	remove_from_group("enemy_projectiles")
	velocity = -velocity * 1.4
	info = info.duplicate()
	info.dano = float(info.dano) * 2.0
	info.kb = Vector2(-info.kb.x, info.kb.y)
	info.origem = Game.player
	hit_list = []
	life = 2.0
	modulate = Color(1, 0.9, 0.5)
	_orient()


## Desfeito pelo Pulso Arcano.
func dissolve() -> void:
	if Game.level:
		Game.level.fx("effects/spark_magic", global_position, false, true)
	queue_free()
	_dead = true


func _finish(impact: bool) -> void:
	_dead = true
	var lvl = Game.level
	if lvl:
		match kind:
			"sphere":
				_explode(lvl)
			"bolt", "rune":
				lvl.fx("effects/spark_magic", global_position, false, true)
			"arrow":
				if impact:
					lvl.fx("effects/spark_metal", global_position, false, true)
			"debris":
				lvl.fx("effects/dust", global_position)
				Sfx.play("debris", -6.0)
	queue_free()


func _explode(lvl) -> void:
	Sfx.play("orb_explode")
	lvl.fx("effects/explosion_magic", global_position, false, true)
	lvl.add_shake(3.0)
	var r := radius if radius > 0 else 40.0
	var rect := Rect2(global_position - Vector2(r, r), Vector2(r * 2, r * 2))
	var inf := info.duplicate()
	hit_list = []
	for t in get_tree().get_nodes_in_group("enemies" if team == "player" else "player"):
		if t.dead or t in hit_list:
			continue
		if rect.intersects(t.get_hurt_rect()):
			var d := 1 if t.global_position.x >= global_position.x else -1
			inf.kb = Vector2(220 * d, -200)
			inf.dir = d
			hit_list.append(t)
			t.receive_hit(inf)
