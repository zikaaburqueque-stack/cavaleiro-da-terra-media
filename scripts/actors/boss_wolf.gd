extends "res://scripts/actors/boss_base.gd"
## Chefe da Floresta: Lobo Sombrio dos Antigos.
## Investida pela clareira, salto com mordida em cima do herói, patada com as garras e
## uivo que chama lobinhos. Fase 2: mais rápido e chama mais lobinhos.

const Cub = preload("res://scripts/actors/lobinho.gd")
var _charge_dir := 1
var _leap_phase := 0
const MAX_CUBS := 3


func _setup_boss() -> void:
	display_name = "Lobo Sombrio dos Antigos"
	wave_skin = "effects/wave_root"
	max_hp = 1100.0
	speed = 60.0
	contact_damage = 12.0
	hurt_sfx = "enemy_hurt"
	metal = false
	hurt_size = Vector2(100, 54)
	setup_body(Vector2(90, 50), Game.L_ENEMY)
	setup_sprite("bosses/lobo")
	warn.position = Vector2(40, -96)


func cubs_alive() -> int:
	var n := 0
	for e in get_tree().get_nodes_in_group("enemies"):
		if e.get_script() == Cub and not e.dead:
			n += 1
	return n


func attacks_for(dx: float) -> Array:
	var o: Array = []
	if dx < 100.0:
		o += ["claw", "claw", "leap"]
	else:
		o += ["charge", "leap", "charge"]
	if cubs_alive() < (1 if phase == 1 else 2):
		o.append("howl")
	return o


func windup_anim(a: String) -> String:
	return {"charge": "charge_wind", "leap": "leap_wind", "claw": "claw_wind", "howl": "howl"}[a]


func attack_anim(a: String) -> String:
	return {"charge": "charge", "leap": "leap", "claw": "claw", "howl": "idle"}[a]


func windup_time(a: String) -> float:
	return {"charge": 0.65, "leap": 0.6, "claw": 0.55, "howl": 0.9}[a]


func on_attack_start(a: String) -> void:
	match a:
		"charge":
			_charge_dir = facing
			Sfx.play("boss_roar", -8.0)
			attack_fx("effects/claw_big", Vector2(60, -44), true, true)
		"leap":
			# salta na direção do herói
			_leap_phase = 0
			var p = player()
			var dx := 0.0 if p == null else clampf(p.global_position.x - global_position.x, -230.0, 230.0)
			velocity = Vector2(dx * 1.6, -430.0)
			Sfx.play("jumper_screech", -2.0)
		"claw":
			Sfx.play("boss_swing")
		"howl":
			Sfx.play("boss_roar", 2.0)
			if level():
				level().add_shake(5.0)
				level().fx("effects/shockwave", global_position + Vector2(facing * 60, -70), facing < 0, true)


func update_attack(a: String, delta: float, f: int) -> void:
	match a:
		"charge":
			velocity.x = _charge_dir * 300.0 * speed_mult()
			play("charge")
			strike([30, -30, 70, 50], 22.0, Vector2(320, -220), false)
			if wall_ahead(_charge_dir) or state_t > 2.2:
				velocity.x = 0
				if wall_ahead(_charge_dir):
					Sfx.play("boss_slam")
					if level():
						level().add_shake(9.0)
					stagger()
				else:
					end_attack(1.0)
		"leap":
			if _leap_phase == 0:
				strike([20, -40, 60, 50], 20.0, Vector2(240, -200), false)
				if velocity.y > 0:
					_leap_phase = 1
			elif _leap_phase == 1:
				strike([20, -40, 60, 50], 20.0, Vector2(240, -200), false)
				if is_on_floor():
					_leap_phase = 2
					velocity.x = 0
					Sfx.play("boss_slam")
					hit_list = []
					# mordida ao cair
					strike([40, -36, 60, 44], 24.0, Vector2(260, -220), false)
					attack_fx("effects/claw_big", Vector2(56, -30), true)
					attack_fx("effects/dirt_burst", Vector2(30, -14), false)
					if level():
						level().add_shake(7.0)
					if phase == 2:
						ground_wave("wave_boss", facing, 14.0, 220.0 * speed_mult(), 260.0, 50.0)
						ground_wave("wave_boss", -facing, 14.0, 220.0 * speed_mult(), 260.0, 50.0)
			elif anim_done() or state_t > 1.6:
				end_attack(0.9)
		"claw":
			velocity.x = facing * 90.0 if f <= 1 else move_toward(velocity.x, 0, 900 * delta)
			if f >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam", -4.0)
				attack_fx("effects/claw_big", Vector2(66, -40), true)
				if level():
					level().add_shake(4.0)
			if f >= 1 and f <= 2:
				strike([40, -50, 62, 56], 24.0, Vector2(260, -180), false)
			if anim_done():
				end_attack(0.8)
		"howl":
			velocity.x = 0
			play("howl")
			if state_t > 0.5 and not _did:
				_did = true
				_summon_cubs()
			if state_t > 1.4:
				end_attack(0.7)


func _summon_cubs() -> void:
	if level() == null:
		return
	var n := mini(2 if phase == 1 else 3, MAX_CUBS - cubs_alive())
	var r: Rect2 = level().arena_rect
	for i in n:
		var c = Cub.new()
		var x: float = r.position.x + 40.0 if i % 2 == 0 else r.end.x - 40.0
		if r.size.x <= 0.0:
			x = global_position.x + (i * 2 - 1) * 120.0
		c.position = Vector2(x, global_position.y)
		level().enemies_root.add_child(c)
		level().fx("effects/corruption_burst", c.position + Vector2(0, -12), false, false)


func on_phase_two() -> void:
	poise_max = 220.0
