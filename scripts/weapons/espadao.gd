extends "res://scripts/weapons/weapon_base.gd"
## ESPADÃO — força e impacto. Combo pesado de 2 golpes, mergulho aéreo com impacto no pouso,
## golpe carregado (segure o botão secundário), Impacto Sísmico e Corte Devastador.

var charge_t := 0.0
var _charge_full := false
var _plunge_phase := 0
var _slam_done := false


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


func on_landed() -> void:
	if p.state == "plunge" and _plunge_phase == 1:
		_plunge_land()


func ability_started(i: int) -> void:
	_slam_done = false
	if i == 1:
		Sfx.play("espadao_heavy", -4.0)


func update_ability(delta: float) -> void:
	var f := frame()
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
