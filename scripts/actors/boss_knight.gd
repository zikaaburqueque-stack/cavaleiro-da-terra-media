extends "res://scripts/actors/boss_base.gd"
## Chefe final: Sir Kaelen, o Cavaleiro Corrompido.
## Rápido: combos de espadão, investidas, mergulho com ondas, esferas de corrupção.
## Fase 2: some e reaparece atrás do jogador, chuva de corrupção, tudo mais rápido.

var _dash_dir := 1
var _plunge_phase := 0
var _combo := 0


func _setup_boss() -> void:
	display_name = "Sir Kaelen, o Cavaleiro Corrompido"
	max_hp = 1800.0
	speed = 90.0
	contact_damage = 8.0
	hurt_size = Vector2(22, 40)
	poise_max = 180.0
	phase2_at = 0.55
	_intro_time = 2.4
	setup_body(Vector2(18, 40), Game.L_ENEMY)
	setup_sprite("bosses/cavaleiro_corrompido")
	warn.position = Vector2(0, -64)


func move_anim() -> String:
	return "run"


func attacks_for(dx: float) -> Array:
	var o: Array = []
	if dx < 70.0:
		o += ["combo", "combo", "plunge"]
	elif dx < 170.0:
		o += ["dash", "orbs", "plunge"]
	else:
		o += ["dash", "orbs"]
	if phase == 2:
		o += ["blink", "rain"]
	return o


func windup_anim(a: String) -> String:
	return {"combo": "slash_wind", "dash": "slash_wind", "plunge": "idle", "orbs": "cast", "blink": "cast", "rain": "cast"}[a]


func attack_anim(a: String) -> String:
	return {"combo": "slash", "dash": "dash", "plunge": "plunge", "orbs": "cast", "blink": "slash", "rain": "cast"}[a]


func windup_time(a: String) -> float:
	return {"combo": 0.55, "dash": 0.5, "plunge": 0.35, "orbs": 0.5, "blink": 0.45, "rain": 0.5}[a]


func on_attack_start(a: String) -> void:
	match a:
		"combo":
			_combo = 0
			Sfx.play("espadao_swing")
			attack_fx("effects/shadow_slash", Vector2(14, -40), true, true)
		"dash":
			_dash_dir = facing
			Sfx.play("dodge")
			Sfx.play("espadao_heavy", -4.0)
			attack_fx("effects/enemy_streak", Vector2(30, -30), true, true)
		"plunge":
			_plunge_phase = 0
			var p = player()
			var dx := 0.0 if p == null else clampf(p.global_position.x - global_position.x, -200.0, 200.0)
			velocity = Vector2(dx * 1.8, -480.0)
			Sfx.play("jump")
		"blink":
			# some e reaparece atrás do jogador
			var p2 = player()
			if p2 and level():
				level().fx("effects/corruption_burst", global_position + Vector2(0, -24), false, false)
				var r: Rect2 = level().arena_rect
				var nx: float = clampf(p2.global_position.x - p2.facing * 40.0, r.position.x + 24, r.end.x - 24)
				global_position.x = nx
				face_player()
				level().fx("effects/corruption_burst", global_position + Vector2(0, -24), false, false)
				Sfx.play("orb_pulse", -4.0)
		"rain":
			mark_ground(arena_xs(7))


func update_attack(a: String, delta: float, f: int) -> void:
	match a:
		"combo", "blink":
			velocity.x = facing * 120.0 if f <= 1 else move_toward(velocity.x, 0, 800 * delta)
			if f >= 1 and f <= 2:
				strike([30, -24, 50, 40], 18.0, Vector2(200, -140))
			if anim_done():
				_combo += 1
				var max_combo := 2 if phase == 1 else 3
				if _combo < max_combo:
					hit_list = []
					face_player()
					play("slash2" if _combo % 2 == 1 else "slash", true)
					Sfx.play("espadao_swing")
					attack_fx("effects/shadow_slash", Vector2(14, -40), true, true)
				else:
					end_attack(0.8)
		"dash":
			if f <= 2:
				velocity.x = _dash_dir * 340.0 * speed_mult()
				strike([20, -22, 44, 40], 20.0, Vector2(240, -160), false)
			else:
				velocity.x = move_toward(velocity.x, 0, 1400 * delta)
			if wall_ahead(_dash_dir):
				velocity.x = 0
			if anim_done():
				end_attack(0.8)
		"plunge":
			if _plunge_phase == 0:
				set_kf_safe(0)
				if velocity.y > 0:
					_plunge_phase = 1
					velocity = Vector2(0, 560)
			elif _plunge_phase == 1:
				set_kf_safe(2)
				velocity.x = 0
				strike([0, -20, 30, 40], 20.0, Vector2(160, -160), false)
				if is_on_floor():
					_plunge_phase = 2
					set_kf_safe(3)
					Sfx.play("boss_slam")
					if level():
						level().add_shake(7.0)
					hit_list = []
					strike([0, -16, 90, 30], 22.0, Vector2(240, -220), false)
					ground_wave("wave_boss", 1, 14.0, 230.0 * speed_mult(), 260.0, 20.0)
					ground_wave("wave_boss", -1, 14.0, 230.0 * speed_mult(), 260.0, 20.0)
			else:
				velocity.x = 0
				if state_t > 1.6 or (anim_done() and _plunge_phase == 2):
					end_attack(0.9)
			if state_t > 3.0:
				end_attack(0.5)
		"orbs":
			velocity.x = 0
			if f >= 2 and not _did:
				_did = true
				Sfx.play("orb_cast")
				var n := 3 if phase == 1 else 5
				for i in n:
					var ang := deg_to_rad(-20.0 + i * (40.0 / max(1, n - 1)))
					shoot_projectile("dark_orb", global_position + Vector2(facing * 18, -44), Vector2(cos(ang) * facing, sin(ang)) * 170.0, 13.0)
			if anim_done():
				end_attack(1.0)
		"rain":
			velocity.x = 0
			if f >= 2 and not _did:
				_did = true
				Sfx.play("rune_rain")
				get_tree().create_timer(0.5).timeout.connect(_rain)
			if anim_done() and state_t > 1.0:
				end_attack(0.9)


func set_kf_safe(k: int) -> void:
	if sprite.animation == "plunge":
		sprite.pause()
		sprite.frame = mini(k * anim_sub, sprite.sprite_frames.get_frame_count("plunge") - 1)


func _rain() -> void:
	for m in _markers:
		if is_instance_valid(m):
			shoot_projectile("dark_orb", Vector2(m.position.x, global_position.y - 200), Vector2(0, 200), 12.0, 200.0)
	clear_markers()


func on_phase_two() -> void:
	speed = 120.0
