extends "res://scripts/actors/enemy.gd"
## Guardião Blindado: escudo de torre bloqueia golpes que vêm de frente.
## Para vencê-lo: ataque pelas costas, use habilidades imparáveis, o mergulho, ou acerte logo depois da estocada dele.

var _cooldown := 0.8
var _open_t := 0.0


func _enemy_ready() -> void:
	enemy_name = "Guardião Blindado"
	max_hp = 90.0
	hp = max_hp
	speed = 34.0
	detect = 170.0
	coin_drop = 6
	metal = true
	kb_mult = 0.5
	hurt_size = Vector2(16, 30)
	setup_body(Vector2(14, 30), Game.L_ENEMY)
	setup_sprite("enemies/guardiao")
	play("idle")
	set_state("idle")


func receive_hit(info: Dictionary) -> String:
	if dead:
		return "ignorado"
	var src = info.get("origem", null)
	var from_front := true
	if src != null and is_instance_valid(src):
		from_front = sign(src.global_position.x - global_position.x) == facing
	var guarded := state != "attack" and state != "stunned" and state != "hurt" and _open_t <= 0.0
	if guarded and from_front and not info.get("imparavel", false) and info.get("tipo", "") != "impacto":
		Sfx.play("shield_block", -2.0)
		play("block", true)
		velocity.x = -facing * 40.0
		if level():
			level().fx("effects/spark_metal", global_position + Vector2(facing * 12, -18), false, true)
		if Game.main:
			Game.main.popup_text("Bloqueado", global_position + Vector2(0, -40), Color(0.75, 0.8, 1.0))
		return "bloqueado"
	return super.receive_hit(info)


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	_open_t = maxf(0.0, _open_t - delta)
	match state:
		"idle", "patrol", "chase":
			if sees_player():
				face_player()
				var dx := absf(player_dx())
				if dx < 46.0 and _cooldown <= 0.0:
					set_state("windup")
					velocity.x = 0
					play("windup", true)
					telegraph()
				elif dx > 34.0 and ground_ahead(facing) and not wall_ahead(facing):
					velocity.x = move_toward(velocity.x, facing * speed, 250 * delta)
					play("walk")
				else:
					velocity.x = move_toward(velocity.x, 0, 400 * delta)
					if sprite.animation != "block" or anim_done():
						play("idle")
			else:
				velocity.x = move_toward(velocity.x, 0, 300 * delta)
				play("idle")
		"windup":
			velocity.x = 0
			if state_t > 0.6:
				set_state("attack")
				hit_list = []
				play("attack", true)
				Sfx.play("adaga_stab", -2.0)
				attack_fx("effects/enemy_streak", Vector2(34, -20), true, true)
				attack_fx("effects/shield_wave", Vector2(18, -2), true)
		"attack":
			var f := kf()
			velocity.x = facing * 90.0 if f <= 1 and ground_ahead(facing) else move_toward(velocity.x, 0, 600 * delta)
			if f >= 1 and f <= 2:
				strike([26, -18, 34, 10], 16.0, Vector2(200, -80))
			if anim_done():
				_cooldown = 1.3
				_open_t = 0.7  # guarda aberta logo depois da estocada
				set_state("chase")
