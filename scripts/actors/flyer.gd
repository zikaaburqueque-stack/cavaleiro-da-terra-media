extends "res://scripts/actors/enemy.gd"
## Corvo de Névoa: voa em ondas perto do jogador, para no ar (aviso) e mergulha em linha reta.

var _cooldown := 1.0
var _dive_dir := Vector2.ZERO
var _t := 0.0


var _trail_t := 0.0


func _enemy_ready() -> void:
	enemy_name = "Corvo de Névoa"
	max_hp = 28.0
	hp = max_hp
	speed = 70.0
	detect = 190.0
	coin_drop = 3
	hurt_size = Vector2(18, 14)
	flying = true
	setup_body(Vector2(14, 10), Game.L_ENEMY)
	collision_mask = 1 << (Game.L_WORLD - 1)
	setup_sprite("enemies/voador")
	play("fly")
	set_state("idle")
	_t = randf() * 6.0


func apply_gravity(_delta: float, _mult := 1.0) -> void:
	pass  # voa


func get_hurt_rect() -> Rect2:
	return Rect2(global_position + Vector2(-hurt_size.x / 2, -hurt_size.y - 4), hurt_size)


func think(delta: float) -> void:
	_t += delta
	_cooldown = maxf(0.0, _cooldown - delta)
	var p = player()
	match state:
		"idle", "patrol":
			velocity = Vector2(sin(_t * 0.8) * 30.0, sin(_t * 2.0) * 18.0)
			set_facing(int(sign(velocity.x)) if absf(velocity.x) > 2 else facing)
			play("fly")
			if p != null and not p.dead and global_position.distance_to(p.global_position) < detect:
				set_state("chase")
		"chase":
			if p == null or p.dead:
				set_state("idle")
				return
			var target: Vector2 = p.global_position + Vector2(-facing * 50, -60 + sin(_t * 3.0) * 10)
			velocity = velocity.lerp((target - global_position).limit_length(speed), minf(1.0, delta * 3.0))
			face_player()
			play("fly")
			if _cooldown <= 0.0 and global_position.distance_to(p.global_position) < 120.0:
				set_state("windup")
				play("windup", true)
				telegraph()
				Sfx.play("jumper_screech", -6.0)
		"windup":
			velocity = velocity.move_toward(Vector2.ZERO, 300 * delta)
			if state_t > 0.5 and p != null:
				_dive_dir = (p.get_hurt_rect().get_center() - global_position).normalized()
				set_state("attack")
				hit_list = []
				play("dive", true)
				Sfx.play("dodge", -6.0)
		"attack":
			velocity = _dive_dir * 260.0
			_trail_t -= delta
			if _trail_t <= 0.0 and level():
				_trail_t = 0.06
				level().fx("effects/smoke_trail", global_position + Vector2(0, -6), false, false)
			strike([4, -8, 20, 16], 10.0, Vector2(120, -100))
			if state_t > 0.7 or is_on_floor() or is_on_wall():
				_cooldown = 1.4
				velocity = Vector2(0, -60)
				set_state("chase")


func _physics_process(delta: float) -> void:
	super._physics_process(delta)
	if state == "hurt" or state == "stunned":
		velocity.y = move_toward(velocity.y, 0, 400 * delta)
