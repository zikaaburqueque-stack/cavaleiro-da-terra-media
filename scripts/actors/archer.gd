extends "res://scripts/actors/enemy.gd"
## Arqueiro: mantém distância, recua quando o cavaleiro se aproxima e dispara flechas.
## As flechas podem ser aparadas com o Escudo e voltam contra ele.

const Projectile = preload("res://scripts/objects/projectile.gd")
var _cooldown := 0.6


func _enemy_ready() -> void:
	enemy_name = "Arqueiro Corrompido"
	max_hp = 40.0
	hp = max_hp
	speed = 46.0
	detect = 210.0
	coin_drop = 4
	hurt_size = Vector2(12, 26)
	setup_body(Vector2(12, 26), Game.L_ENEMY)
	setup_sprite("enemies/arqueiro")
	play("idle")
	set_state("idle")


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	match state:
		"idle", "patrol", "chase":
			velocity.x = move_toward(velocity.x, 0, 500 * delta)
			if sees_player():
				face_player()
				var dx := absf(player_dx())
				if dx < 70.0 and ground_ahead(-facing) and not wall_ahead(-facing):
					# recua sem virar as costas
					velocity.x = -facing * speed
					play("walk")
				elif _cooldown <= 0.0:
					set_state("windup")
					play("draw", true)
					Sfx.play("bow_draw", -6.0)
					telegraph()
				else:
					play("idle")
			else:
				play("idle")
		"windup":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			face_player()
			if state_t > 0.75:
				_shoot()
				set_state("attack")
				play("shoot", true)
		"attack":
			if anim_done():
				_cooldown = 1.5
				set_state("idle")


func _shoot() -> void:
	Sfx.play("arrow_shoot", -3.0)
	var p = player()
	var origin := global_position + Vector2(facing * 12, -18)
	var aim := Vector2(facing, 0)
	if p != null:
		var to: Vector2 = p.get_hurt_rect().get_center() - origin
		aim = to.normalized()
		if sign(aim.x) != facing:
			aim = Vector2(facing, 0)
	var info := Combat.make(self, 10.0, Vector2(110, -80), 0.2, "flecha")
	var pr := Projectile.new()
	pr.setup("arrow", "enemy", aim * 240.0, info)
	pr.global_position = origin
	if level():
		level().fx_root.add_child(pr)
