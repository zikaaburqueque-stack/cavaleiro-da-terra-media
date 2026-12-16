extends "res://scripts/actors/boss_base.gd"
## Chefe da Fortaleza: Guardião da Fortaleza Caída — maça e escudo de torre.
## Postura de guarda bloqueia golpes de frente. Ataques: golpe de maça com onda, investida de escudo
## (bate na parede = vulnerável) e salto esmagador. Fase 2: ondas duplas e chuva de pedras.

var _charge_dir := 1
var _guard_t := 0.0
var _leap_phase := 0


func _setup_boss() -> void:
	display_name = "Guardião da Fortaleza Caída"
	wave_skin = "effects/wave_crystal"
	max_hp = 1400.0
	speed = 40.0
	contact_damage = 10.0
	hurt_size = Vector2(46, 86)
	poise_max = 200.0
	setup_body(Vector2(40, 84), Game.L_ENEMY)
	setup_sprite("bosses/guardiao_fortaleza")
	warn.position = Vector2(0, -110)


func attacks_for(dx: float) -> Array:
	var o: Array = []
	if dx < 110.0:
		o += ["slam", "slam", "guard"]
	elif dx < 200.0:
		o += ["bash", "leap", "slam"]
	else:
		o += ["bash", "leap"]
	if phase == 2:
		o.append("rocks")
	return o


func windup_anim(a: String) -> String:
	return {"slam": "slam_wind", "bash": "bash_wind", "leap": "idle", "guard": "guard", "rocks": "roar"}[a]


func attack_anim(a: String) -> String:
	return {"slam": "slam", "bash": "bash", "leap": "leap", "guard": "guard", "rocks": "slam"}[a]


func windup_time(a: String) -> float:
	return {"slam": 0.85, "bash": 0.6, "leap": 0.5, "guard": 0.2, "rocks": 0.5}[a]


func on_attack_start(a: String) -> void:
	match a:
		"bash":
			_charge_dir = facing
			Sfx.play("shield_bash")
		"leap":
			_leap_phase = 0
			var p = player()
			var dx := 0.0 if p == null else clampf(p.global_position.x - global_position.x, -220.0, 220.0)
			velocity = Vector2(dx * 1.6, -520.0)
			Sfx.play("jump")
		"guard":
			_guard_t = 1.6
		"rocks":
			mark_ground(arena_xs(6))


func receive_hit(info: Dictionary) -> String:
	var src = info.get("origem", null)
	if state == "attack" and _attack == "guard" and src != null and is_instance_valid(src) \
			and sign(src.global_position.x - global_position.x) == facing and not info.get("imparavel", false):
		Sfx.play("shield_block")
		if level():
			level().fx("effects/spark_metal", global_position + Vector2(facing * 30, -50), false, true)
		if Game.main:
			Game.main.popup_text("Bloqueado", global_position + Vector2(0, -100), Color(0.75, 0.8, 1.0))
		return "bloqueado"
	return super.receive_hit(info)


func update_attack(a: String, delta: float, f: int) -> void:
	match a:
		"slam":
			velocity.x = 0
			if f >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam")
				if level():
					level().add_shake(8.0)
				strike([64, -30, 80, 60], 28.0, Vector2(240, -220), false)
				attack_fx("effects/crystal_burst", Vector2(70, -26), true)
				ground_wave("wave_boss", facing, 16.0, 220.0 * speed_mult(), 340.0, 90.0)
				if phase == 2:
					ground_wave("wave_boss", -facing, 16.0, 220.0 * speed_mult(), 340.0, 40.0)
			if anim_done():
				end_attack(1.0)
		"bash":
			velocity.x = _charge_dir * 300.0 * speed_mult()
			if sprite.animation == "bash" and anim_done():
				play("bash", true)
			strike([30, -44, 50, 80], 20.0, Vector2(320, -200), false)
			if wall_ahead(_charge_dir) or state_t > 2.0:
				velocity.x = 0
				if wall_ahead(_charge_dir):
					Sfx.play("boss_slam")
					Sfx.play("hit_metal")
					if level():
						level().add_shake(9.0)
					stagger()
				else:
					end_attack(0.9)
		"leap":
			if _leap_phase == 0 and velocity.y > 0:
				_leap_phase = 1
			if _leap_phase == 1 and is_on_floor():
				_leap_phase = 2
				velocity.x = 0
				Sfx.play("boss_slam")
				if level():
					level().add_shake(9.0)
					level().fx("effects/dust", global_position + Vector2(20, -6))
					level().fx("effects/dust", global_position + Vector2(-20, -6), true)
				strike([0, -20, 130, 40], 26.0, Vector2(260, -240), false)
				attack_fx("effects/crystal_burst", Vector2(0, -26), true)
				ground_wave("wave_boss", 1, 14.0, 200.0, 260.0, 50.0)
				ground_wave("wave_boss", -1, 14.0, 200.0, 260.0, 50.0)
			if _leap_phase == 2:
				velocity.x = 0
				if state_t > 1.4:
					end_attack(1.0)
			elif state_t > 3.0:
				end_attack(0.5)
		"guard":
			velocity.x = 0
			face_player()
			_guard_t -= delta
			if _guard_t <= 0.0:
				end_attack(0.2)
		"rocks":
			velocity.x = 0
			if f >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam")
				if level():
					level().add_shake(7.0)
				get_tree().create_timer(0.5).timeout.connect(_drop_rocks)
			if anim_done() and state_t > 1.2:
				end_attack(0.9)


func _drop_rocks() -> void:
	for m in _markers:
		if is_instance_valid(m):
			shoot_projectile("debris", Vector2(m.position.x, global_position.y - 220), Vector2(0, 60), 13.0, 520.0)
	clear_markers()
	Sfx.play("debris")


func apply_gravity(delta: float, mult := 1.0) -> void:
	super.apply_gravity(delta, mult)
