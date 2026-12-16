extends "res://scripts/actors/enemy.gd"
## Bruto de Pedra: pesado e lento. Ergue a clava (aviso longo) e esmaga o chão com uma onda curta.
## Não é interrompido por golpes leves enquanto ataca.

const Projectile = preload("res://scripts/objects/projectile.gd")
var _cooldown := 0.8
var _did := false


func _enemy_ready() -> void:
	enemy_name = "Bruto de Pedra"
	max_hp = 150.0
	hp = max_hp
	speed = 30.0
	detect = 170.0
	coin_drop = 8
	metal = true
	kb_mult = 0.3
	stun_mult = 0.5
	hurt_size = Vector2(26, 44)
	setup_body(Vector2(22, 42), Game.L_ENEMY)
	setup_sprite("enemies/bruto")
	play("idle")
	set_state("idle")


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	super_armor = state == "windup" or state == "attack"
	match state:
		"idle", "patrol", "chase":
			if sees_player():
				face_player()
				var dx := absf(player_dx())
				if dx < 52.0 and _cooldown <= 0.0:
					set_state("windup")
					velocity.x = 0
					play("windup", true)
					telegraph()
					Sfx.play("soldier_growl", -2.0)
				elif dx > 40.0 and ground_ahead(facing) and not wall_ahead(facing):
					velocity.x = move_toward(velocity.x, facing * speed, 200 * delta)
					play("walk")
				else:
					velocity.x = move_toward(velocity.x, 0, 400 * delta)
					play("idle")
			else:
				velocity.x = move_toward(velocity.x, 0, 300 * delta)
				play("idle")
		"windup":
			velocity.x = 0
			if state_t > 0.9:
				set_state("attack")
				hit_list = []
				_did = false
				play("attack", true)
				Sfx.play("boss_swing", -4.0)
		"attack":
			velocity.x = 0
			if kf() >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam", -4.0)
				if level():
					level().add_shake(4.0)
					level().fx("effects/dust", global_position + Vector2(facing * 34, -6))
					attack_fx("effects/rock_burst", Vector2(38, -24), false)
				strike([34, -18, 52, 36], 24.0, Vector2(240, -200), false)
				var info := Combat.make(self, 10.0, Vector2(140, -160), 0.3, "impacto")
				info.imparavel = true
				var pr := Projectile.new()
				pr.setup("wave_stone", "enemy", Vector2(facing * 170, 0), info)
				pr.max_dist = 110.0
				pr.global_position = global_position + Vector2(facing * 40, 0)
				level().fx_root.add_child(pr)
			if anim_done():
				_cooldown = 1.6
				set_state("chase")
