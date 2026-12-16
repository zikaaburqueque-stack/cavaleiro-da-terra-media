extends "res://scripts/actors/enemy.gd"
## Soldado corrompido: patrulha, persegue, avisa erguendo a lâmina e golpeia com avanço.

const ATTACK_RANGE := 34.0
var _cooldown := 0.0
var _growled := false


func _enemy_ready() -> void:
	enemy_name = "Soldado Corrompido"
	max_hp = 60.0
	hp = max_hp
	speed = 42.0
	detect = 160.0
	coin_drop = 4
	metal = true
	hurt_size = Vector2(14, 28)
	setup_body(Vector2(12, 28), Game.L_ENEMY)
	setup_sprite("enemies/soldado")
	play("idle")
	set_state("patrol")


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	match state:
		"idle", "patrol":
			_patrol(delta)
			if sees_player():
				if not _growled:
					_growled = true
					Sfx.play("soldier_growl", -6.0)
				set_state("chase")
		"chase":
			face_player()
			var dx := absf(player_dx())
			if not sees_player(detect * 1.5):
				set_state("patrol")
			elif dx < ATTACK_RANGE and _cooldown <= 0.0:
				set_state("windup")
				velocity.x = 0
				play("windup", true)
				telegraph()
			elif dx > ATTACK_RANGE * 0.7 and ground_ahead(facing) and not wall_ahead(facing):
				velocity.x = move_toward(velocity.x, facing * speed * 1.5, 400 * delta)
				play("walk")
			else:
				velocity.x = move_toward(velocity.x, 0, 600 * delta)
				play("idle")
		"windup":
			velocity.x = move_toward(velocity.x, 0, 800 * delta)
			if state_t > 0.55:
				set_state("attack")
				hit_list = []
				play("attack", true)
				Sfx.play("espadao_swing", -6.0, 0.15)
				attack_fx("effects/enemy_streak", Vector2(30, -22), true, true)
		"attack":
			var f := kf()
			if f <= 2:
				velocity.x = facing * 70.0 if ground_ahead(facing) else 0.0
			else:
				velocity.x = move_toward(velocity.x, 0, 900 * delta)
			if f >= 1 and f <= 2:
				strike([20, -16, 34, 30], 14.0, Vector2(170, -110))
			if anim_done():
				_cooldown = 0.9
				set_state("chase")


func _patrol(delta: float) -> void:
	if state_t > 2.5 or not ground_ahead(facing) or wall_ahead(facing) or absf(global_position.x - home.x) > 70.0 and sign(global_position.x - home.x) == facing:
		set_facing(-facing)
		state_t = 0.0
	velocity.x = move_toward(velocity.x, facing * speed, 300 * delta)
	play("walk")
