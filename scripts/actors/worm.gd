extends "res://scripts/actors/enemy.gd"
## Verme das Profundezas: escondido sob um monte de terra. O chão treme (aviso), ele emerge,
## dá botes e volta a se enterrar. Só pode ser ferido quando está fora da terra.

var _cooldown := 0.0
var _bites := 0


func _enemy_ready() -> void:
	enemy_name = "Verme das Profundezas"
	max_hp = 60.0
	hp = max_hp
	detect = 110.0
	coin_drop = 5
	kb_mult = 0.0
	stun_mult = 0.4
	hurt_size = Vector2(18, 40)
	setup_body(Vector2(16, 10), Game.L_ENEMY)
	setup_sprite("enemies/verme")
	play("hidden")
	set_state("hidden")


func get_hurt_rect() -> Rect2:
	if state == "hidden":
		return Rect2(global_position + Vector2(-1, -1), Vector2(1, 1))
	return super.get_hurt_rect()


func receive_hit(info: Dictionary) -> String:
	if state == "hidden" or state == "rumble":
		return "ignorado"
	return super.receive_hit(info)


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	velocity.x = 0
	match state:
		"hidden":
			play("hidden")
			if _cooldown <= 0.0 and sees_player(detect):
				set_state("rumble")
				telegraph()
				Sfx.play("debris", -6.0)
				if level():
					level().add_shake(1.5)
		"rumble":
			position.x += sin(state_t * 60.0) * 0.3
			if state_t > 0.6:
				set_state("emerge")
				play("emerge", true)
				Sfx.play("jumper_screech", -2.0)
				if level():
					level().fx("effects/dust", global_position + Vector2(0, -4))
					level().fx("effects/dirt_burst", global_position + Vector2(0, -20), false, false)
		"emerge":
			if anim_done():
				set_state("chase")
				_bites = 0
		"chase", "idle", "patrol":
			face_player()
			play("idle")
			if state_t > 0.5:
				set_state("windup")
				play("windup", true)
				telegraph()
		"windup":
			if state_t > 0.45:
				set_state("attack")
				hit_list = []
				play("attack", true)
				attack_fx("effects/claw", Vector2(22, -30), true)
		"attack":
			if kf() >= 0 and kf() <= 2:
				strike([18, -32, 30, 26], 13.0, Vector2(160, -140))
			if anim_done():
				_bites += 1
				if _bites >= 2:
					set_state("burrow")
					play("burrow", true)
					if level():
						level().fx("effects/dirt_burst", global_position + Vector2(0, -20), false, false)
				else:
					set_state("chase")
		"burrow":
			if anim_done():
				_cooldown = 1.6
				set_state("hidden")
