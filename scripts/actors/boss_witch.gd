extends "res://scripts/actors/boss_base.gd"
## Chefe da Floresta: Bruxa do Lamento (substitui o Lobo Sombrio — pedido do Léo, 16/12/2026).
## Flutua pela clareira e luta de longe:
## - Leque de Lamentos: atira bolas de energia roxa em leque.
## - Chuva de Almas: marca o chão e almas caem do céu nos lugares marcados.
## - Grito do Lamento: quando o herói chega perto, grita e solta um anel de energia e ondas no chão.
## - Passo Sombrio: some num redemoinho e reaparece do outro lado da clareira.
## Fase 2: mais bolas, mais almas e reaparece atirando.

var _blink_shots := false


func _setup_boss() -> void:
	display_name = "Bruxa do Lamento"
	wave_skin = "effects/wave_shadow"
	max_hp = 1050.0
	speed = 42.0
	contact_damage = 10.0
	hurt_sfx = "enemy_hurt"
	metal = false
	hurt_size = Vector2(34, 74)
	setup_body(Vector2(26, 40), Game.L_ENEMY)
	setup_sprite("bosses/bruxa")
	warn.position = Vector2(6, -118)


func attacks_for(dx: float) -> Array:
	var o: Array = []
	if dx < 90.0:
		o += ["lament", "lament", "blink"]
	else:
		o += ["orbs", "orbs", "rain"]
	if phase == 2:
		o += ["rain", "blink"]
	return o


func windup_anim(a: String) -> String:
	return {"orbs": "orb_wind", "rain": "rain_wind", "lament": "lament_wind", "blink": "blink_wind"}[a]


func attack_anim(a: String) -> String:
	return {"orbs": "orbs", "rain": "rain", "lament": "lament", "blink": "blink"}[a]


func windup_time(a: String) -> float:
	return {"orbs": 0.6, "rain": 0.7, "lament": 0.75, "blink": 0.5}[a]


func on_attack_start(a: String) -> void:
	match a:
		"orbs":
			Sfx.play("orb_cast")
		"rain":
			mark_ground(arena_xs(5 if phase == 1 else 8))
			Sfx.play("rune_rain")
		"lament":
			Sfx.play("boss_roar", -2.0)
			if level():
				level().add_shake(6.0)
				level().fx("effects/shockwave", global_position + Vector2(40, -40), false, true)
				level().fx("effects/shockwave", global_position + Vector2(-40, -40), true, true)
				level().fx("effects/explosion_corrupt", global_position + Vector2(0, -60), false, true)
		"blink":
			_blink()


func update_attack(a: String, delta: float, f: int) -> void:
	velocity.x = move_toward(velocity.x, 0, 800 * delta)
	match a:
		"orbs":
			if f >= 1 and not _did:
				_did = true
				_fan(3 if phase == 1 else 5, 160.0)
			if anim_done():
				end_attack(1.0)
		"rain":
			if f >= 1 and not _did:
				_did = true
				get_tree().create_timer(0.55).timeout.connect(_rain)
			if anim_done() and state_t > 1.0:
				end_attack(0.9)
		"lament":
			# anel de energia em volta dela nos primeiros quadros
			if f <= 2:
				strike([0, -46, 170, 96], 18.0, Vector2(300, -220), false)
			if f >= 1 and not _did:
				_did = true
				if level():
					ground_wave("wave_boss", 1, 14.0, 230.0 * speed_mult(), 240.0, 30.0)
					ground_wave("wave_boss", -1, 14.0, 230.0 * speed_mult(), 240.0, 30.0)
			if anim_done():
				end_attack(1.0)
		"blink":
			if f >= 1 and not _did:
				_did = true
				if _blink_shots:
					_fan(3, 190.0)
			if anim_done():
				end_attack(0.8)


## Bolas de lamento em leque, na direção do herói.
func _fan(n: int, spd: float) -> void:
	if level() == null:
		return
	var origin := global_position + Vector2(facing * 22, -86)
	var p = player()
	var base_ang := 0.0 if facing > 0 else PI
	if p:
		base_ang = (p.global_position + Vector2(0, -12) - origin).angle()
	for i in n:
		var ang := base_ang + deg_to_rad(-24.0 + i * (48.0 / maxf(1.0, n - 1.0)))
		shoot_projectile("dark_orb", origin, Vector2(cos(ang), sin(ang)) * spd * speed_mult(), 13.0)


func _rain() -> void:
	if not is_instance_valid(self) or dead:
		clear_markers()
		return
	for m in _markers:
		if is_instance_valid(m):
			shoot_projectile("dark_orb", Vector2(m.position.x, global_position.y - 210), Vector2(0, 210), 12.0, 200.0)
	clear_markers()


## Some num redemoinho e reaparece do outro lado do herói, longe dele.
func _blink() -> void:
	var p = player()
	if p == null or level() == null:
		return
	level().fx("effects/corruption_burst", global_position + Vector2(0, -50), false, false)
	level().fx("effects/smoke_trail", global_position + Vector2(0, -40), false, true)
	var r: Rect2 = level().arena_rect
	var nx: float = p.global_position.x + (160.0 if p.global_position.x < global_position.x else -160.0)
	if r.size.x > 0.0:
		nx = clampf(nx, r.position.x + 30, r.end.x - 30)
		# se o lado escolhido não cabe, vai para o outro
		if absf(nx - p.global_position.x) < 80.0:
			nx = clampf(p.global_position.x - (nx - p.global_position.x) * 2.0, r.position.x + 30, r.end.x - 30)
	global_position.x = nx
	face_player()
	_blink_shots = phase == 2
	level().fx("effects/corruption_burst", global_position + Vector2(0, -50), false, false)
	Sfx.play("orb_pulse", -2.0)


func on_phase_two() -> void:
	poise_max = 200.0
	speed = 55.0
