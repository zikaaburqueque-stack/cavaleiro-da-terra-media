extends "res://scripts/weapons/weapon_base.gd"
## ESPADÃO — força e impacto. Combo pesado de 2 golpes, mergulho aéreo com impacto no pouso,
## golpe carregado (segure o botão secundário) e quatro habilidades, uma por nível:
## Impacto Sísmico (Nv1), Corte Devastador (Nv2), Lâmina Giratória (Nv3) e Fúria do Sol Partido (Nv4).

var charge_t := 0.0
var _charge_full := false
var _plunge_phase := 0
var _slam_done := false
var _last_frame := -1
var _fury_phase := 0


func charge_time() -> float:
	return 0.9 if lv() < 3 else 0.6


func on_attack() -> void:
	if p.is_on_floor():
		start_attack("atk1")
	else:
		_start_plunge()


func on_secondary() -> void:
	if not p.is_on_floor():
		return
	cur = "charge"
	charge_t = 0.0
	_charge_full = false
	p.set_state("charge")
	p.play("charge", true)
	Sfx.play("espadao_swing", -10.0)


func update_custom(delta: float) -> void:
	match p.state:
		"charge":
			_update_charge(delta)
		"plunge":
			_update_plunge(delta)
		_:
			end_action()


func _update_charge(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	charge_t += delta
	if not _charge_full and charge_t >= charge_time():
		_charge_full = true
		p.flash(0.9, Color(1, 0.85, 0.5))
		Sfx.play("telegraph", -4.0)
		if level():
			level().fx("effects/spark_hit", p.global_position + Vector2(-10 * p.facing, -30), false, true)
	if p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if not p.held("secundario"):
		var k := clampf(charge_t / charge_time(), 0.0, 1.0)
		start_attack("charge_rel")
		# dano proporcional à carga
		atk = atk.duplicate()
		atk.dano = lerpf(float(atk.dano), float(atk.dano_max), k)
		if k >= 1.0:
			atk.atordoa = 1.0


func _start_plunge() -> void:
	cur = "plunge"
	atk = data.ataques.air
	hit_list = []
	_plunge_phase = 0
	p.set_state("plunge")
	p.play("air", true)
	p.velocity = Vector2(p.velocity.x * 0.3, -90)


func _update_plunge(delta: float) -> void:
	if _plunge_phase == 0:
		p.velocity.y = move_toward(p.velocity.y, 0, 900 * delta)
		p.velocity.x = move_toward(p.velocity.x, 0, 600 * delta)
		if p.state_t > 0.16:
			_plunge_phase = 1
			Sfx.play("espadao_swing", -4.0)
	elif _plunge_phase == 1:
		p.velocity.y = 520
		p.velocity.x = 0
		if p.sprite.frame >= 4:
			p.sprite.pause()
		do_strike(atk.box, float(atk.dano), Vector2(atk.kb[0], atk.kb[1]), float(atk.atordoa), "impacto")
		if p.is_on_floor():
			_plunge_land()
	else:
		p.apply_gravity(delta)
		p.velocity.x = 0
		if p.state_t > 0.32:
			end_action()


func _plunge_land() -> void:
	_plunge_phase = 2
	p.state_t = 0.0
	p.sprite.frame = 5
	p.sprite.play("air")
	p.sprite.frame = 5
	var pa: Dictionary = data.ataques.pouso
	hit_list = []
	do_strike(pa.box, float(pa.dano), Vector2(pa.kb[0], pa.kb[1]), float(pa.atordoa), "impacto")
	Sfx.play("espadao_slam")
	if level():
		level().add_shake(4.0)
		level().fx("effects/shockwave_stone", p.global_position + Vector2(14, -14), false)
		level().fx("effects/shockwave_stone", p.global_position + Vector2(-14, -14), true)
		level().fx("effects/dust", p.global_position + Vector2(0, -6))


func ability_started(i: int) -> void:
	_slam_done = false
	_last_frame = -1
	_fury_phase = 0
	if i == 1:
		Sfx.play("espadao_heavy", -4.0)
	elif i == 3:
		p.velocity.x = 0
		p.sprite.pause()
		p.sprite.frame = 0


func update_ability(delta: float) -> void:
	var f := frame()
	if cur == "ab3":
		_update_spin(delta, f)
		return
	if cur == "ab4":
		_update_fury(delta)
		return
	p.apply_gravity(delta)
	if cur == "ab1":
		p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
		if f >= 4 and not _slam_done:
			_slam_done = true
			var ab: Dictionary = data.habilidades[0]
			Sfx.play("espadao_slam")
			Sfx.play("shockwave", -4.0)
			if level():
				level().add_shake(6.0)
				level().hit_stop(0.06)
			hit_list = []
			do_strike([0, -10, 48, 22], float(ab.dano), Vector2(160, -220), 0.6, "impacto")
			var dist := 150.0 if lv() < 3 else 220.0
			ground_waves("wave_stone", float(ab.dano) * 0.8, 230.0, dist)
	else:
		# Corte Devastador: investida imparável
		if f >= 3 and f <= 5:
			p.velocity.x = p.facing * 250.0
			p.invuln = maxf(p.invuln, 0.08)
			var ab2: Dictionary = data.habilidades[1]
			var res := do_strike([30, -18, 60, 40], float(ab2.dano), Vector2(280, -200), 1.2, "corte", {"imparavel": true})
			if not _fx_done:
				_fx_done = true
				if level():
					var fx_node = level().fx("effects/slash_espadao", p.global_position + Vector2(10 * p.facing, -40), p.facing < 0)
					if fx_node:
						fx_node.follow = p
						fx_node.follow_offset = Vector2(10 * p.facing, -40)
						fx_node.modulate = Color(1, 0.75, 0.75)
			if res.size() > 0 and level():
				level().add_shake(4.0)
		else:
			p.velocity.x = move_toward(p.velocity.x, 0, 1400 * delta)
	if p.anim_done():
		end_action()


## Lâmina Giratória (Nv3): cada giro é um novo golpe que acerta dos dois lados.
func _update_spin(delta: float, f: int) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, p.axis_x() * 60.0, 600 * delta)
	if f >= 1 and f <= 8 and f != _last_frame:
		hit_list = []
		var ab: Dictionary = data.habilidades[2]
		for side in [-1, 1]:
			var info := make_info(float(ab.dano), Vector2(170, -120), 0.35)
			info.kb = Vector2(170 * side, -120)
			info.dir = side
			strike_rect(Rect2(p.global_position + Vector2(0 if side > 0 else -48, -36), Vector2(48, 36)), info)
		if f == 1 or f == 5:
			Sfx.play("espadao_swing", -2.0, 0.12)
			if level():
				var fx_node = level().fx("effects/slash_spin", p.global_position + Vector2(0, -20), p.facing < 0)
				if fx_node:
					fx_node.follow = p
					fx_node.follow_offset = Vector2(0, -20)
	_last_frame = f
	if p.anim_done():
		end_action()


## Fúria do Sol Partido (Nv4): agacha, salta, mergulha e explode em luz ao tocar o chão.
func _update_fury(delta: float) -> void:
	match _fury_phase:
		0:
			# agachado, juntando força
			p.velocity.x = 0
			p.apply_gravity(delta)
			p.sprite.frame = 0 if p.state_t < 0.1 else 1
			p.invuln = maxf(p.invuln, 0.1)
			if p.state_t > 0.2:
				_fury_phase = 1
				p.velocity = Vector2(p.facing * 60.0, -470.0)
				p.sprite.frame = 2
				Sfx.play("jump")
				Sfx.play("espadao_heavy", -4.0)
				if level():
					level().fx("effects/dust", p.global_position + Vector2(0, -6))
		1:
			# subindo com a lâmina erguida
			p.apply_gravity(delta, 0.8)
			p.invuln = maxf(p.invuln, 0.1)
			p.sprite.frame = 2 if p.velocity.y < -200 else (3 if p.velocity.y < -40 else 4)
			if p.velocity.y > 0.0:
				_fury_phase = 2
				hit_list = []
				Sfx.play("espadao_swing")
		2:
			# mergulho
			p.velocity = Vector2(0, 640)
			p.invuln = maxf(p.invuln, 0.1)
			p.sprite.frame = 5 if int(p.state_t * 12) % 2 == 0 else 6
			var ab: Dictionary = data.habilidades[3]
			do_strike([4, -10, 26, 30], float(ab.dano) * 0.4, Vector2(80, 120), 0.4, "impacto")
			if p.is_on_floor():
				_fury_impact()
		3:
			p.apply_gravity(delta)
			p.velocity.x = 0
			if p.anim_done():
				end_action()


func _fury_impact() -> void:
	_fury_phase = 3
	p.sprite.frame = 7
	p.sprite.play(cur)
	p.sprite.frame = 7
	var ab: Dictionary = data.habilidades[3]
	hit_list = []
	do_strike([0, -20, 120, 50], float(ab.dano), Vector2(260, -260), 1.0, "impacto", {"imparavel": true})
	ground_waves("wave_gold", float(ab.dano) * 0.5, 260.0, 230.0)
	Sfx.play("boss_slam")
	Sfx.play("shockwave")
	Sfx.play("checkpoint", -6.0)
	if level():
		level().add_shake(9.0)
		level().hit_stop(0.09)
		level().fx("effects/sun_burst", p.global_position + Vector2(0, -24), false, true)
		level().fx("effects/flare", p.global_position, false, true)
		level().fx("effects/dust", p.global_position + Vector2(16, -6))
		level().fx("effects/dust", p.global_position + Vector2(-16, -6), true)


func on_landed() -> void:
	if p.state == "plunge" and _plunge_phase == 1:
		_plunge_land()
	elif p.state == "ability" and cur == "ab4" and _fury_phase == 2:
		_fury_impact()
