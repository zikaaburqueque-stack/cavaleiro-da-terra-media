extends "res://scripts/weapons/weapon_base.gd"
## ESPADÃO — a única arma do Slime. Dez níveis, cada um libera um ataque novo:
## Nv1 Corte Leve · Nv2 Golpe Pesado · Nv3 Combo Triplo · Nv4 Contra-Golpe · Nv5 Ataque Carregado
## Nv6 Impacto no Chão (Q) · Nv7 Investida Gelatinosa (R) · Nv8 Corte Ascendente (cima + atacar)
## Nv9 Redemoinho (C) · Nv10 Lâmina Colossal (V). Sem ataque aéreo (pedido do Léo).

var charge_t := 0.0
var _charge_full := false
var _slam_done := false
var _last_frame := -1
var _fury_phase := 0
var _spin_cycle := 0
var _rays: Array = []  # cortes pendentes da Lâmina Colossal: {"alvo", "pos", "t", "fase"}
const SPIN_CYCLES := 3
const RAY_LIMIT := 8
const TAP_TIME := 0.2  # soltar a carga antes disso = Golpe Pesado
var _auto_release := 0.0   # tempo de carga escolhido pelo ataque automático
var _auto_cd := 0.0        # pausa entre um golpe automático e o próximo
var _turn := 0             # vez na rodada de golpes
const ATK_REACH := 56.0    # alcance dos golpes comuns (a partir dos pés)
const DASH_REACH := 130.0  # a Investida Gelatinosa busca inimigos mais longe


func charge_time() -> float:
	return 0.8


## Tenta usar um ataque; se o nível ainda não chegou, avisa qual nível precisa.
func _locked(nivel: int, nome: String) -> bool:
	if lv() >= nivel:
		return false
	if Game.main:
		Game.main.toast("%s: melhore o Espadão na forja (nível %d)." % [nome, nivel])
	Sfx.play("ui_back", -6.0)
	return true


func on_attack() -> void:
	if not p.is_on_floor():
		return  # sem ataque aéreo
	if p.opportunity_t > 0.0 and lv() >= 4:
		p.opportunity_t = 0.0
		start_attack("counter")
		p.flash(0.5, Color(0.7, 1.0, 0.95))
		return
	if p.held("cima") and lv() >= 8:
		start_attack("uppercut")
		return
	start_attack("atk1")


func combo_next(nome: String) -> String:
	## Combo Triplo só a partir do nível 3; antes disso, atacar de novo repete o Corte Leve.
	if lv() < 3:
		return "atk1"
	return nome


func on_secondary() -> void:
	if not p.is_on_floor():
		return
	if _locked(2, "Golpe Pesado"):
		return
	if lv() < 5:
		start_attack("heavy")
		return
	cur = "charge"
	charge_t = 0.0
	_charge_full = false
	_sfx_done = false
	p.set_state("charge")
	p.play("charge", true)


func attack_started(n: String) -> void:
	if n == "uppercut":
		p.velocity.y = -150.0
	elif n == "counter":
		p.invuln = maxf(p.invuln, 0.2)


## Bônus das melhorias do espadão (Gume Afiado, Lâmina Pesada, Corte Devastador).
func bonus_mult() -> float:
	var m := 1.0
	if cur in ["atk1", "atk2", "atk3"] and lv() >= 3:
		m *= 1.15
	if cur == "charge_rel" and lv() >= 5:
		m *= 1.15
	if cur == "heavy" and lv() >= 7:
		m *= 1.2
	return m


func stun_mult() -> float:
	return 1.3 if lv() >= 8 else 1.0  # Força do Gigante


# ------------------------------------------------------------------ ataque automático
## O Slime ataca sozinho: procura o inimigo mais perto, vira para ele e escolhe um golpe entre
## os que o nível do Espadão já liberou, alternando para mostrar todos.
func auto_update(delta: float) -> bool:
	_auto_cd -= delta
	if _auto_cd > 0.0 or not p.is_on_floor() or p.velocity.y < -10.0:
		return false  # no ar (ou saindo do chão num pulo) não ataca
	var info := _scan()
	var alvo: Node = info.alvo
	if alvo == null:
		return false
	var dx: float = alvo.global_position.x - p.global_position.x
	var dist := absf(dx)
	if dist > 6.0:
		p.set_facing(int(signf(dx)))
	var l := lv()
	auto_chain = false
	auto_finisher = false
	# habilidades fortes primeiro (têm recarga própria)
	if l >= 10 and p.ability_ready(3) and (info.na_tela >= 3 or alvo.is_boss) and dist < 200.0:
		return _auto_ability(3)
	if l >= 9 and p.ability_ready(2) and info.perto >= 2:
		return _auto_ability(2)
	if l >= 7 and p.ability_ready(1) and dist > ATK_REACH and dist < DASH_REACH:
		return _auto_ability(1)
	if dist > ATK_REACH:
		return false
	if l >= 6 and p.ability_ready(0) and (info.perto >= 2 or _turn % 4 == 3):
		return _auto_ability(0)
	if l >= 4 and p.opportunity_t > 0.0:
		on_attack()  # vira Contra-Golpe
		return _started()
	var voador: bool = alvo.global_position.y < p.global_position.y - 22.0
	if l >= 8 and (voador or _turn % 3 == 1):
		_turn += 1
		start_attack("uppercut")
		return _started()
	var opcoes := ["atk1"]
	if l >= 2:
		opcoes.append("heavy")
	if l >= 5:
		opcoes.append("carga")
	var escolha: String = opcoes[_turn % opcoes.size()]
	_turn += 1
	match escolha:
		"heavy":
			start_attack("heavy")
		"carga":
			_auto_release = TAP_TIME + charge_time() * (1.0 if alvo.is_boss or _turn % 2 == 0 else 0.5)
			on_secondary()
		_:
			auto_chain = l >= 3
			auto_finisher = l >= 5 and _turn % 3 == 0
			start_attack("atk1")
	return _started()


func _started() -> bool:
	_auto_cd = 0.12
	return p.state != "normal"


func _auto_ability(i: int) -> bool:
	_turn += 1
	on_ability(i)
	_auto_cd = 0.12
	return p.state != "normal"


## Inimigo mais perto à frente ou atrás (na mesma altura), quantos estão perto e quantos na tela.
func _scan() -> Dictionary:
	var best: Node = null
	var bd := 1e9
	var perto := 0
	var na_tela := 0
	for e in p.get_tree().get_nodes_in_group("enemies"):
		if e.dead or e.get("passive_hidden") == true:
			continue
		var d: Vector2 = e.global_position - p.global_position
		if absf(d.x) < 240.0 and absf(d.y) < 140.0:
			na_tela += 1
		if absf(d.y) > 48.0:
			continue
		var ax := absf(d.x)
		if ax < 64.0:
			perto += 1
		if ax < DASH_REACH and ax < bd:
			bd = ax
			best = e
	return {"alvo": best, "perto": perto, "na_tela": na_tela}


func update_custom(delta: float) -> void:
	match p.state:
		"charge":
			_update_charge(delta)
		_:
			end_action()


func _update_charge(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	charge_t += delta
	if charge_t > TAP_TIME and not _sfx_done:
		_sfx_done = true
		Sfx.play("espadao_swing", -10.0)
	if not _charge_full and charge_t >= TAP_TIME + charge_time():
		_charge_full = true
		p.flash(0.9, Color(1, 0.85, 0.5))
		Sfx.play("telegraph", -4.0)
		if level():
			level().fx("effects/spark_hit", p.global_position + Vector2(-10 * p.facing, -30), false, true)
	if p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if charge_t >= _auto_release:
		if charge_t < TAP_TIME:
			start_attack("heavy")
			return
		var k := clampf((charge_t - TAP_TIME) / charge_time(), 0.0, 1.0)
		start_attack("charge_rel")
		# dano proporcional à carga
		atk = atk.duplicate()
		atk.dano = lerpf(float(atk.dano), float(atk.dano_max), k)
		if k >= 1.0:
			atk.atordoa = 1.0
			atk.ondas = lv() >= 6  # Ondas Crescentes


## Efeitos extras no momento do impacto de alguns golpes.
func on_active_frame() -> void:
	if cur == "heavy" or cur == "atk3":
		if level():
			level().add_shake(3.5 if cur == "heavy" else 2.0)
			level().fx("effects/dust", p.global_position + Vector2(40 * p.facing, -6), p.facing < 0)
			level().fx("effects/goo_splash", p.global_position + Vector2(4 * p.facing, -10), p.facing < 0, true)
		if cur == "heavy":
			Sfx.play("espadao_slam", -4.0)
	elif cur == "charge_rel" and atk.get("ondas", false):
		ground_waves("wave_stone", float(atk.dano) * 0.5, 240.0, 170.0)
	elif cur == "counter" or cur == "uppercut":
		if level():
			level().fx("effects/goo_splash", p.global_position + Vector2(-6 * p.facing, -8), p.facing < 0, true)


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
			var dist := 160.0 if lv() < 9 else 240.0  # Nv9: ondas mais longas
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


## Lâmina Colossal (Nv10): ergue o espadão, que cresce e brilha; o corte gigante atravessa a
## tela e cada inimigo à vista leva um corte (três nos chefes).
func _update_fury(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1600 * delta)
	p.invuln = maxf(p.invuln, 0.1)
	var f := frame()
	if _fury_phase == 0:
		if f >= 3 and not _sfx_done:
			_sfx_done = true
			Sfx.play("checkpoint", -4.0)
			p.flash(0.8, Color(1, 0.95, 0.7))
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
	do_strike([60, -30, 180, 70], float(ab.dano) * 0.6, Vector2(240, -220), 0.8, "impacto", {"imparavel": true})
	Sfx.play("boss_slam")
	Sfx.play("shockwave", -2.0)
	if level():
		level().add_shake(7.0)
		level().hit_stop(0.07)
		var big = level().fx("effects/colossal_slash", p.global_position + Vector2(70 * p.facing, -40), p.facing < 0, true)
		if big:
			big.follow = p
			big.follow_offset = Vector2(70 * p.facing, -40)
		level().fx("effects/shockwave", p.global_position + Vector2(20, -12), false, true)
		level().fx("effects/shockwave", p.global_position + Vector2(-20, -12), true, true)
		level().fx("effects/dust", p.global_position + Vector2(16, -6))
		level().fx("effects/dust", p.global_position + Vector2(-16, -6), true)
	# um corte para cada inimigo visível (três no chefe); sem inimigos, cortes em volta do slime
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
			r.t = 0.1  # o corte leva um instante para fechar
			if level():
				level().fx("effects/colossal_cut", r.pos + Vector2(0, -24), randf() < 0.5, true)
		elif r.fase == 1 and r.t <= 0.0:
			r.fase = 2
			hit_list = []
			var info := make_info(float(ab.dano) * 0.55, Vector2(0, -160), 0.6, "corte")
			info.imparavel = true
			strike_rect(Rect2(r.pos + Vector2(-14, -48), Vector2(28, 52)), info)
			Sfx.play("shockwave", -8.0, 0.15)
			if level():
				level().add_shake(2.5)
	_rays = _rays.filter(func(r): return r.fase < 2)


func end_action() -> void:
	super.end_action()
	_auto_cd = 0.15
