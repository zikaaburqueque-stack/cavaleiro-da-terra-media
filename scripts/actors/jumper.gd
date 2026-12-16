extends "res://scripts/actors/enemy.gd"
## Saltador Cinzento: criatura rápida das ruínas. Saltita até o alvo, se agacha (aviso) e dá um bote.

var _cooldown := 0.5
var _leaping := false


func _enemy_ready() -> void:
	enemy_name = "Saltador Cinzento"
	max_hp = 30.0
	hp = max_hp
	speed = 70.0
	detect = 150.0
	coin_drop = 2
	contact_damage = 6.0
	hurt_size = Vector2(18, 12)
	setup_body(Vector2(16, 12), Game.L_ENEMY)
	setup_sprite("enemies/saltador")
	play("idle")
	set_state("idle")


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	match state:
		"idle", "patrol":
			velocity.x = move_toward(velocity.x, 0, 400 * delta)
			play("idle")
			if sees_player():
				set_state("chase")
				Sfx.play("jumper_screech", -8.0)
		"chase":
			if is_on_floor():
				face_player()
				var dx := absf(player_dx())
				if not sees_player(detect * 1.6):
					set_state("idle")
				elif dx < 90.0 and _cooldown <= 0.0:
					set_state("windup")
					velocity.x = 0
					play("crouch", true)
					telegraph()
				elif state_t > 0.45 and ground_ahead(facing):
					# pequeno pulo para frente
					velocity = Vector2(facing * speed, -170)
					state_t = 0.0
					play("hop", true)
				else:
					velocity.x = move_toward(velocity.x, 0, 500 * delta)
		"windup":
			velocity.x = 0
			if state_t > 0.45:
				set_state("attack")
				face_player()
				var dist := clampf(absf(player_dx()), 40.0, 120.0)
				velocity = Vector2(facing * dist * 2.1, -250)
				play("leap", true)
				Sfx.play("jumper_screech", -4.0)
				attack_fx("effects/claw", Vector2(16, -10), true, true)
				hit_list = []
				_leaping = true
		"attack":
			if _leaping:
				strike([10, -8, 22, 14], 11.0, Vector2(140, -120))
			if state_t > 0.15 and is_on_floor():
				_leaping = false
				velocity.x = 0
				_cooldown = 1.1
				set_state("chase")
				play("idle")


func parried() -> void:
	_leaping = false
	super.parried()
