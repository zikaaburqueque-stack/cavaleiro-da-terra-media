extends "res://scripts/weapons/weapon_base.gd"
## ESPADÃO — força e impacto. Combo pesado de 2 golpes, mergulho aéreo com impacto no pouso,
## golpe carregado (segure o botão secundário) e quatro habilidades, uma por nível:
## Impacto Sísmico (Nv1), Corte Devastador (Nv2), Vendaval de Aço (Nv3) e Queda do Sol (Nv4).

var charge_t := 0.0
var _charge_full := false
var _plunge_phase := 0
var _slam_done := false
var _last_frame := -1
var _fury_phase := 0
var _spin_cycle := 0
var _rays: Array = []  # raios de sol pendentes: {"alvo", "pos", "t", "fase"}
const SPIN_CYCLES := 3
const RAY_LIMIT := 8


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
		if p.kf() >= 4:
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
	p.set_kf(5)
	p.sprite.play("air")
	p.set_kf(5)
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
	_spin_cycle = 0
	_rays = []
	_sfx_done = false
	if i == 1:
		Sfx.play("espadao_heavy", -4.0)
	elif i == 2:
		_wind_fx()
	elif i == 3:
		p.velocity.x = 0
		Sfx.play("telegraph", -6.0)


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
					var fx_node = level().fx("effects/slash_espadao", p.global_position + Vector2(10 * p.facing, -40), p.facing < 0, true)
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


## Vendaval de Aço (Nv3): o herói gira três vezes cortando dos dois lados, envolto num
## redemoinho. Dá para andar enquanto gira; quem está perto é puxado para dentro e,
## no último corte, todos são arremessados para longe.
func _update_spin(delta: float, f: int) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, p.axis_x() * 110.0, 700 * delta)
	p.invuln = maxf(p.invuln, 0.05)
	var final_cut := _spin_cycle == SPIN_CYCLES - 1 and f == 7
	if f in [1, 3, 5, 7] and f != _last_frame:
		hit_list = []
		var ab: Dictionary = data.habilidades[2]
		for side in [-1, 1]:
			var dano: float = float(ab.dano) * (2.5 if final_cut else 1.0)
			var info := make_info(dano, Vector2.ZERO, 1.0 if final_cut else 0.3)
			# cortes comuns puxam para o centro; o último arremessa
			info.kb = Vector2(300 * side, -230) if final_cut else Vector2(-70 * side, -40)
			info.dir = side
			if final_cut:
				info.imparavel = true
			strike_rect(Rect2(p.global_position + Vector2(0 if side > 0 else -60, -40), Vector2(60, 40)), info)
		Sfx.play("espadao_swing", -2.0 if not final_cut else 2.0, 0.12)
		if level() and (f == 1 or f == 5 or final_cut):
			var fx_node = level().fx("effects/slash_spin", p.global_position + Vector2(0, -20), p.facing < 0, true)
			if fx_node:
				fx_node.follow = p
				fx_node.follow_offset = Vector2(0, -20)
		if final_cut and level():
			level().add_shake(5.0)
			level().hit_stop(0.05)
			level().fx("effects/dust", p.global_position + Vector2(18, -6))
			level().fx("effects/dust", p.global_position + Vector2(-18, -6), true)
	_last_frame = f
	_pull_nearby(delta)
	if p.anim_done():
		_spin_cycle += 1
		if _spin_cycle < SPIN_CYCLES:
			p.play("ab3", true)
			p.set_kf(1)
			_last_frame = -1
			_wind_fx()
		else:
			end_action()


## O redemoinho puxa inimigos comuns que estão por perto (chefes não se mexem).
func _pull_nearby(delta: float) -> void:
	for e in p.get_tree().get_nodes_in_group("enemies"):
		if e.dead or e.is_boss or e.get("super_armor") == true:
			continue
		var dx: float = p.global_position.x - e.global_position.x
		if absf(dx) < 120.0 and absf(dx) > 14.0 and absf(p.global_position.y - e.global_position.y) < 60.0:
			e.velocity.x = move_toward(e.velocity.x, signf(dx) * 90.0, 900.0 * delta)


func _wind_fx() -> void:
	if level():
		var fx_node = level().fx("effects/vendaval", p.global_position + Vector2(0, -40), p.facing < 0, true)
		if fx_node:
			fx_node.follow = p
			fx_node.follow_offset = Vector2(0, -40)
			fx_node.speed_scale = 1.1


## Queda do Sol (Nv4): no chão, ergue a espada para o céu e a crava no chão. A luz explode
## em volta e raios de sol caem sobre cada inimigo que está na tela.
func _update_fury(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	p.invuln = maxf(p.invuln, 0.1)
	var f := frame()
	if _fury_phase == 0:
		if f >= 3 and not _sfx_done:
			_sfx_done = true
			Sfx.play("checkpoint", -4.0)
			p.flash(0.8, Color(1, 0.9, 0.55))
			if level():
				level().fx("effects/flare", p.global_position + Vector2(8 * p.facing, -62), false, true)
		if f >= 7:
			_sun_impact()
	elif _fury_phase == 1:
		_update_rays(delta)
		if f >= 9 and not _rays.is_empty():
			p.sprite.pause()
		elif not p.sprite.is_playing() and _rays.is_empty():
			p.sprite.play()
		if _rays.is_empty() and p.anim_done():
			end_action()


func _sun_impact() -> void:
	_fury_phase = 1
	var ab: Dictionary = data.habilidades[3]
	hit_list = []
	do_strike([0, -22, 110, 50], float(ab.dano) * 0.6, Vector2(240, -220), 0.8, "impacto", {"imparavel": true})
	Sfx.play("boss_slam")
	Sfx.play("shockwave", -2.0)
	if level():
		level().add_shake(7.0)
		level().hit_stop(0.07)
		level().fx("effects/sun_burst", p.global_position + Vector2(0, -24), false, true)
		level().fx("effects/shockwave", p.global_position + Vector2(20, -12), false, true)
		level().fx("effects/shockwave", p.global_position + Vector2(-20, -12), true, true)
		level().fx("effects/dust", p.global_position + Vector2(16, -6))
		level().fx("effects/dust", p.global_position + Vector2(-16, -6), true)
	# um raio para cada inimigo visível (três no chefe); sem inimigos, raios em volta do herói
	var view := Rect2(p.global_position - Vector2(320, 200), Vector2(640, 320))
	if level() and level().camera:
		var vs: Vector2 = p.get_viewport_rect().size
		view = Rect2(level().camera.get_screen_center_position() - vs / 2.0, vs).grow(16)
	var delay := 0.12
	for e in p.get_tree().get_nodes_in_group("enemies"):
		if _rays.size() >= RAY_LIMIT:
			break
		if e.dead or not view.has_point(e.global_position):
			continue
		var n := 3 if e.is_boss else 1
		for k in n:
			_rays.append({"alvo": e, "pos": e.global_position, "t": delay, "fase": 0})
			delay += 0.09
	if _rays.is_empty():
		for dx in [-110.0, 70.0, -50.0, 130.0]:
			_rays.append({"alvo": null, "pos": p.global_position + Vector2(dx, 0), "t": delay, "fase": 0})
			delay += 0.08


func _update_rays(delta: float) -> void:
	var ab: Dictionary = data.habilidades[3]
	for r in _rays:
		r.t -= delta
		if r.alvo != null and is_instance_valid(r.alvo) and not r.alvo.dead:
			r.pos = r.alvo.global_position
		if r.fase == 0 and r.t <= 0.0:
			r.fase = 1
			r.t = 0.16  # o raio leva um instante para chegar ao chão
			if level():
				level().fx("effects/sun_ray", r.pos + Vector2(0, -86), false, true)
		elif r.fase == 1 and r.t <= 0.0:
			r.fase = 2
			hit_list = []
			var info := make_info(float(ab.dano) * 0.55, Vector2(0, -160), 0.6, "magia")
			info.imparavel = true
			strike_rect(Rect2(r.pos + Vector2(-14, -48), Vector2(28, 52)), info)
			Sfx.play("shockwave", -8.0, 0.15)
			if level():
				level().add_shake(2.5)
	_rays = _rays.filter(func(r): return r.fase < 2)


func on_landed() -> void:
	if p.state == "plunge" and _plunge_phase == 1:
		_plunge_land()
