extends "res://scripts/weapons/weapon_base.gd"
## ORBE — magia e controle à distância. Dardos arcanos (gastam energia), esfera explosiva
## carregada (segure o botão secundário), Pulso Arcano e Chuva de Runas.

var charge_t := 0.0
var _shot := false
var _runes := 0
var _pulse_done := false


func _cost(a: Dictionary) -> float:
	return float(a.custo)


func on_attack() -> void:
	var atk_name: String = "atk1" if p.is_on_floor() else "air"
	if p.state == "attack" and cur == "atk1":
		atk_name = "atk2"
	var a: Dictionary = data.ataques[atk_name]
	if p.energy < _cost(a):
		_no_energy()
		return
	start_attack(atk_name)


func _no_energy() -> void:
	Sfx.play("ui_back", -4.0)
	p.flash(0.4, Color(0.4, 0.6, 1.0))
	if Game.main:
		Game.main.toast("Energia arcana insuficiente.")


func attack_started(_n: String) -> void:
	_shot = false


func update_attack(delta: float) -> void:
	var f := frame()
	var air: bool = not p.is_on_floor()
	p.apply_gravity(delta, 0.35 if air else 1.0)
	p.velocity.x = move_toward(p.velocity.x, 0, (700 if air else 1500) * delta)
	if not _shot and f >= int(atk.disparo):
		_shot = true
		_fire(atk)
	if p.pressed("atacar"):
		queued = String(atk.get("combo", ""))
	if queued != "" and f >= int(atk.get("combo_de", 99)):
		var nxt := queued
		queued = ""
		if p.energy >= _cost(data.ataques[nxt]) and p.is_on_floor():
			start_attack(nxt)
			return
	if f >= int(atk.get("cancelavel", 99)) and p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if p.anim_done():
		end_action()


func _fire(a: Dictionary) -> void:
	p.energy -= _cost(a)
	Sfx.play(String(a.som), -3.0)
	var ang := deg_to_rad(float(a.get("angulo", 0.0)))
	var dir := Vector2(cos(ang) * p.facing, sin(ang))
	var info := make_info(float(a.dano), Vector2(90, -40), 0.2, "magia")
	info.kb = Vector2(90 * p.facing, -40)
	var origin: Vector2 = p.orb_world_pos()
	if cur == "charge_rel":
		var pr = shoot("sphere", origin, dir * float(a.velocidade), info, {"radius": float(a.raio)})
		pr.info.kb = Vector2(220 * p.facing, -200)
		pr.info.atordoa = 0.8
	else:
		shoot("bolt", origin, dir * float(a.velocidade), info, {"pierce": 1 if lv() >= 3 else 0})
	if level():
		level().fx("effects/spark_magic", origin, false, true)


func on_secondary() -> void:
	if p.energy < _cost(data.ataques.charge_rel):
		_no_energy()
		return
	cur = "charge"
	charge_t = 0.0
	p.set_state("charge")
	p.play("charge", true)
	Sfx.play("orb_charge", -4.0)


func update_custom(delta: float) -> void:
	if p.state != "charge":
		end_action()
		return
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	charge_t += delta
	p.orb_sprite.scale = Vector2.ONE * (1.0 + minf(charge_t, 0.6))
	if p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if not p.held("secundario"):
		p.orb_sprite.scale = Vector2.ONE
		if charge_t >= 0.35:
			start_attack("charge_rel")
		else:
			end_action()


func on_cancel() -> void:
	super.on_cancel()
	if p and p.orb_sprite:
		p.orb_sprite.scale = Vector2.ONE


func ability_started(i: int) -> void:
	_pulse_done = false
	_runes = 0


func update_ability(delta: float) -> void:
	var f := frame()
	p.apply_gravity(delta, 0.5)
	p.velocity.x = move_toward(p.velocity.x, 0, 1400 * delta)
	if cur == "ab1":
		if f >= 2 and not _pulse_done:
			_pulse_done = true
			var ab: Dictionary = data.habilidades[0]
			Sfx.play("orb_pulse")
			var c: Vector2 = p.global_position + Vector2(0, -16)
			if level():
				level().fx("effects/pulse_ring", c, false, true)
				level().add_shake(3.0)
			# empurra para os dois lados
			for side in [-1, 1]:
				var info := make_info(float(ab.dano), Vector2(260, -180), 0.7, "magia")
				info.kb = Vector2(260 * side, -180)
				info.dir = side
				var r := Rect2(c + Vector2(0 if side > 0 else -56, -36), Vector2(56, 64))
				strike_rect(r, info)
			# desfaz projéteis inimigos
			for pr in p.get_tree().get_nodes_in_group("enemy_projectiles"):
				if pr.global_position.distance_to(c) < 70.0:
					pr.dissolve()
	else:
		if f >= 2 and f <= 6 and _runes < f - 1 and _runes < 5:
			_runes += 1
			var ab2: Dictionary = data.habilidades[1]
			var info2 := make_info(float(ab2.dano), Vector2(60, -60), 0.25, "magia")
			var start: Vector2 = p.global_position + Vector2(randf_range(-20, 20), -50 - randf_range(0, 14))
			shoot("rune", start, Vector2(p.facing * 40, -120), info2, {"homing": true})
			Sfx.play("rune_rain", -8.0)
	if p.anim_done():
		end_action()
