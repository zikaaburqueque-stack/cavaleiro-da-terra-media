extends "res://scripts/actors/boss_base.gd"
## Chefe da Floresta: Fera das Raízes Antigas.
## Investida pela clareira, empinada com pisão (ondas), espinhos de raiz que brotam do chão
## (marcados antes) e rajada de espinhos pela boca. Fase 2: mais rápida e com mais raízes.

var _charge_dir := 1


func _setup_boss() -> void:
	display_name = "Fera das Raízes Antigas"
	wave_skin = "effects/wave_root"
	max_hp = 1100.0
	speed = 52.0
	contact_damage = 12.0
	hurt_sfx = "enemy_hurt"
	metal = false
	hurt_size = Vector2(110, 60)
	setup_body(Vector2(96, 58), Game.L_ENEMY)
	setup_sprite("bosses/fera")
	warn.position = Vector2(40, -96)


func attacks_for(dx: float) -> Array:
	var o: Array = []
	if dx < 110.0:
		o += ["slam", "slam", "roots"]
	else:
		o += ["charge", "spit", "roots"]
	if phase == 2:
		o.append("roots")
	return o


func windup_anim(a: String) -> String:
	return {"charge": "charge_wind", "slam": "slam_wind", "roots": "roar", "spit": "spit"}[a]


func attack_anim(a: String) -> String:
	return {"charge": "charge", "slam": "slam", "roots": "idle", "spit": "spit"}[a]


func windup_time(a: String) -> float:
	return {"charge": 0.7, "slam": 0.8, "roots": 0.4, "spit": 0.5}[a]


func on_attack_start(a: String) -> void:
	match a:
		"charge":
			_charge_dir = facing
			Sfx.play("boss_roar", -8.0)
			attack_fx("effects/claw_big", Vector2(60, -44), true, true)
		"slam":
			Sfx.play("boss_swing")
		"roots":
			var n := 4 if phase == 1 else 7
			mark_ground(arena_xs(n))


func update_attack(a: String, delta: float, f: int) -> void:
	match a:
		"charge":
			velocity.x = _charge_dir * 280.0 * speed_mult()
			play("charge")
			strike([40, -30, 70, 54], 22.0, Vector2(320, -220), false)
			if wall_ahead(_charge_dir) or state_t > 2.4:
				velocity.x = 0
				if wall_ahead(_charge_dir):
					Sfx.play("boss_slam")
					if level():
						level().add_shake(9.0)
					stagger()
				else:
					end_attack(1.0)
		"slam":
			velocity.x = 0
			if f >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam")
				if level():
					level().add_shake(8.0)
				strike([70, -20, 80, 40], 26.0, Vector2(240, -220), false)
				attack_fx("effects/claw_big", Vector2(78, -30), true)
				attack_fx("effects/dirt_burst", Vector2(74, -20), false)
				ground_wave("wave_boss", facing, 15.0, 210.0 * speed_mult(), 320.0, 80.0)
				if phase == 2:
					ground_wave("wave_boss", -facing, 15.0, 210.0 * speed_mult(), 320.0, 60.0)
			if anim_done():
				end_attack(1.1)
		"roots":
			velocity.x = 0
			if state_t > 0.75 and not _did:
				_did = true
				Sfx.play("debris")
				for m in _markers:
					if is_instance_valid(m):
						var info := Combat.make(self, 16.0, Vector2(80, -300), 0.3, "impacto")
						info.imparavel = true
						var pr := Projectile.new()
						pr.setup("root", "enemy", Vector2.ZERO, info)
						pr.global_position = m.position + Vector2(0, 3)
						level().fx_root.add_child(pr)
				clear_markers()
			if state_t > 1.4:
				end_attack(0.8)
		"spit":
			velocity.x = 0
			if f >= 1 and not _did:
				_did = true
				Sfx.play("arrow_shoot")
				var n := 3 if phase == 1 else 5
				var mouth := global_position + Vector2(facing * 84, -64)
				for i in n:
					var ang := deg_to_rad(-35.0 + i * (40.0 / max(1, n - 1)))
					shoot_projectile("thorn", mouth, Vector2(cos(ang) * facing, sin(ang)) * 230.0, 12.0, 420.0)
			if anim_done():
				end_attack(1.0)


func on_phase_two() -> void:
	poise_max = 220.0
