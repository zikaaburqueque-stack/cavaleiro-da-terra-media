extends "res://scripts/weapons/weapon_base.gd"
## ADAGA — velocidade e precisão. Combo de 4 golpes, golpes aéreos, estocada (botão secundário),
## Golpe Oportuno (crítico logo após esquivar), Investida Precisa e Tempestade de Lâminas.

var _air_hits := 0
var _thrust_cd := 0.0
var _last_frame := -1


func on_attack() -> void:
	if p.is_on_floor():
		start_attack("atk1")
	elif _air_hits < 3:
		_air_hits += 1
		start_attack("air")


func on_landed() -> void:
	_air_hits = 0


func idle_update(delta: float) -> void:
	_thrust_cd = maxf(0.0, _thrust_cd - delta)


func on_secondary() -> void:
	if _thrust_cd > 0.0 or not p.is_on_floor():
		return
	_thrust_cd = 0.35
	start_attack("thrust")


func make_info(dano: float, kb: Vector2, atordoa: float, tipo := "corte") -> Dictionary:
	var info := super.make_info(dano, kb, atordoa, tipo)
	if p.opportunity_t > 0.0:
		info.critico = true
		info.dano *= 2.0
		info.atordoa = maxf(info.atordoa, 0.6)
	return info


func on_hit(target: Node, result: String, info: Dictionary) -> void:
	super.on_hit(target, result, info)
	if info.get("critico", false) and (result == "acerto" or result == "morto"):
		p.opportunity_t = 0.0
		Sfx.play("hit_crit", -2.0)
		if Game.main:
			Game.main.popup_text("Golpe Oportuno!", target.get_hurt_rect().get_center() + Vector2(0, -16), Color(1, 0.85, 0.4))


func ability_started(i: int) -> void:
	_last_frame = -1
	if i == 0:
		Sfx.play("dodge", -2.0)
		Sfx.play("adaga_swing")


func update_ability(delta: float) -> void:
	var f := frame()
	p.apply_gravity(delta)
	if cur == "ab1":
		# Investida Precisa: avanço invulnerável que corta tudo no caminho
		if f >= 1 and f <= 3:
			p.velocity.x = p.facing * 330.0
			p.invuln = maxf(p.invuln, 0.1)
			var ab: Dictionary = data.habilidades[0]
			do_strike([4, -15, 30, 28], float(ab.dano), Vector2(120, -120), 0.5)
			if f != _last_frame and level():
				level().fx("effects/thrust_adaga", p.global_position + Vector2(-14 * p.facing, -20), p.facing < 0)
		else:
			p.velocity.x = move_toward(p.velocity.x, 0, 1800 * delta)
	else:
		# Tempestade de Lâminas: oito cortes, cada quadro é um novo golpe
		p.velocity.x = p.facing * 22.0
		if f >= 1 and f <= 8 and f != _last_frame:
			hit_list = []
			var ab2: Dictionary = data.habilidades[1]
			do_strike([16, -16, 30, 26], float(ab2.dano), Vector2(30, -20), 0.3)
			Sfx.play("adaga_swing", -6.0, 0.2)
			if level():
				var off := Vector2(randf_range(4, 18) * p.facing, randf_range(-34, -22))
				level().fx("effects/slash_adaga", p.global_position + off, (f % 2 == 0) != (p.facing < 0), false, randf_range(-0.6, 0.6))
	_last_frame = f
	if p.anim_done():
		end_action()
