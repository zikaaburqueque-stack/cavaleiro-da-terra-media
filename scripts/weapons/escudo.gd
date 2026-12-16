extends "res://scripts/weapons/weapon_base.gd"
## ESCUDO — defesa e contra-ataque. Empurrões, queda esmagadora, bloqueio frontal com medidor
## de Guarda, aparo no tempo certo (atordoa e devolve flechas), contra-ataque, Investida de Escudo
## e Onda de Choque. Funciona sozinho: não depende de nenhuma outra arma.

var counter_t := 0.0
var _plunge_phase := 0
var _slam_done := false


func parry_window() -> float:
	return 0.2 if lv() < 3 else 0.3


func idle_update(delta: float) -> void:
	counter_t = maxf(0.0, counter_t - delta)


func on_attack() -> void:
	if counter_t > 0.0 and p.is_on_floor():
		counter_t = 0.0
		start_attack("counter")
		return
	if p.is_on_floor():
		start_attack("atk1")
	else:
		_start_slam()


func on_secondary() -> void:
	if not p.is_on_floor():
		return
	cur = "block"
	p.set_state("block")
	p.play("parry", true)


func _front(info: Dictionary) -> bool:
	var src = info.get("origem", null)
	if src == null or not is_instance_valid(src):
		return true
	var dx: float = src.global_position.x - p.global_position.x
	if absf(dx) < 2.0:
		return true
	return sign(dx) == p.facing


func filter_hit(info: Dictionary) -> String:
	var protecting: bool = p.state == "block" or (p.state == "ability" and cur == "ab1")
	if not protecting or info.get("imparavel", false) or not _front(info):
		return ""
	if p.state == "block" and p.state_t <= parry_window():
		_parry(info)
		return "aparado"
	# bloqueio comum: gasta Guarda
	var cost := float(info.dano) * 1.2
	p.guard -= cost
	p.guard_delay = 0.9
	Sfx.play("shield_block")
	if level():
		level().fx("effects/spark_metal", p.global_position + Vector2(10 * p.facing, -18), false, true)
		level().add_shake(1.5)
	p.velocity.x = -p.facing * 90.0
	if p.guard <= 0.0:
		p.guard = 0.0
		if Game.main:
			Game.main.popup_text("Guarda quebrada!", p.global_position + Vector2(0, -40), Color(1, 0.5, 0.4))
		on_cancel()
		p.take_damage(float(info.dano) * 0.5, info.kb)
		return "quebrou"
	return "bloqueado"


func _parry(info: Dictionary) -> void:
	p.stats.aparos += 1
	counter_t = 1.2
	Sfx.play("shield_parry")
	p.flash(0.8, Color(1, 0.9, 0.5))
	p.invuln = maxf(p.invuln, 0.25)
	if level():
		level().fx("effects/parry_ring", p.global_position + Vector2(10 * p.facing, -18), false, true)
		level().hit_stop(0.1)
		level().add_shake(2.0)
	var src = info.get("origem", null)
	if src != null and is_instance_valid(src) and src.has_method("parried") and not info.get("projetil", false):
		src.parried()
	if Game.main:
		Game.main.popup_text("Aparo!", p.global_position + Vector2(0, -42), Color(1, 0.9, 0.5))


func update_custom(delta: float) -> void:
	match p.state:
		"block":
			_update_block(delta)
		"plunge":
			_update_slam(delta)
		_:
			end_action()


func _update_block(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1400 * delta)
	if p.sprite.animation == "parry" and p.anim_done():
		p.play("block")
	var ax: float = p.axis_x()
	if absf(ax) > 0.1:
		p.set_facing(int(sign(ax)))
	if p.pressed("atacar") and counter_t > 0.0:
		counter_t = 0.0
		start_attack("counter")
		return
	if p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if not p.held("secundario"):
		end_action()


func _start_slam() -> void:
	cur = "slam"
	atk = data.ataques.air
	hit_list = []
	_plunge_phase = 0
	p.set_state("plunge")
	p.play("air", true)
	p.velocity = Vector2(p.velocity.x * 0.3, -60)


func _update_slam(delta: float) -> void:
	if _plunge_phase == 0:
		p.velocity.y = move_toward(p.velocity.y, 0, 900 * delta)
		if p.state_t > 0.12:
			_plunge_phase = 1
	elif _plunge_phase == 1:
		p.velocity.y = 480
		p.velocity.x = 0
		if p.sprite.frame >= 3:
			p.sprite.pause()
		do_strike(atk.box, float(atk.dano), Vector2(atk.kb[0], atk.kb[1]), float(atk.atordoa), "impacto")
		if p.is_on_floor():
			_slam_land()
	else:
		p.apply_gravity(delta)
		p.velocity.x = 0
		if p.state_t > 0.3:
			end_action()


func _slam_land() -> void:
	_plunge_phase = 2
	p.state_t = 0.0
	p.sprite.play("air")
	p.sprite.frame = 4
	var pa: Dictionary = data.ataques.pouso
	hit_list = []
	do_strike(pa.box, float(pa.dano), Vector2(pa.kb[0], pa.kb[1]), float(pa.atordoa), "impacto")
	Sfx.play("shockwave", -3.0)
	if level():
		level().add_shake(3.0)
		level().fx("effects/shockwave", p.global_position + Vector2(14, -14), false)
		level().fx("effects/shockwave", p.global_position + Vector2(-14, -14), true)


func on_landed() -> void:
	if p.state == "plunge" and _plunge_phase == 1:
		_slam_land()


func ability_started(i: int) -> void:
	_slam_done = false
	if i == 0:
		Sfx.play("shield_bash")


func update_ability(delta: float) -> void:
	var f := frame()
	p.apply_gravity(delta)
	if cur == "ab1":
		if f >= 1 and f <= 4:
			p.velocity.x = p.facing * 250.0
			var ab: Dictionary = data.habilidades[0]
			do_strike([12, -15, 22, 30], float(ab.dano), Vector2(300, -160), 0.8, "impacto")
		else:
			p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	else:
		p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
		if f >= 4 and not _slam_done:
			_slam_done = true
			var ab2: Dictionary = data.habilidades[1]
			Sfx.play("shockwave")
			if level():
				level().add_shake(5.0)
			hit_list = []
			do_strike([0, -10, 44, 22], float(ab2.dano), Vector2(220, -200), 0.8, "impacto")
			ground_waves("wave_gold", float(ab2.dano) * 0.8, 240.0, 170.0)
	if p.anim_done():
		end_action()
