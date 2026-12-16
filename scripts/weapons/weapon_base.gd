extends RefCounted
## Base de arma. O jogo usa só o Espadão (espadao.gd), mas a base continua separada para manter o código organizado.
## herda daqui e define seus próprios golpes, habilidades e reações a dano.
## O cavaleiro chama: on_attack, on_secondary, on_ability, update, filter_hit, on_landed, on_cancel.

const Combat = preload("res://scripts/combat/combat.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const Projectile = preload("res://scripts/objects/projectile.gd")

var p  # o cavaleiro (player.gd)
var id := ""
var data: Dictionary
var cur := ""
var atk: Dictionary = {}
var hit_list: Array = []
var queued := ""
var _fx_done := false
var _sfx_done := false
var auto_chain := false     # ataque automático: emenda o próximo golpe do combo sozinho
var auto_finisher := false  # ...e termina com o golpe final


func _init(player, weapon_id: String) -> void:
	p = player
	id = weapon_id
	data = WeaponsData.WEAPONS[id]


func lv() -> int:
	return Game.weapon_level(id)


func level() -> Node:
	return Game.level


# ------------------------------------------------------------------ ganchos
func on_equip() -> void:
	pass


func on_unequip() -> void:
	on_cancel()


func on_cancel() -> void:
	cur = ""
	queued = ""


func on_landed() -> void:
	pass


func idle_update(_delta: float) -> void:
	pass


func filter_hit(_info: Dictionary) -> String:
	return ""


func on_attack() -> void:
	if p.is_on_floor():
		start_attack("atk1")


## Ataque automático (chamado no estado normal). Devolve true se começou um golpe.
func auto_update(_delta: float) -> bool:
	return false


## Próximo golpe do combo (a arma pode trocar, ex.: combo só a partir de um nível).
func combo_next(nome: String) -> String:
	return nome


## Multiplicadores das melhorias passivas da arma.
func bonus_mult() -> float:
	return 1.0


func stun_mult() -> float:
	return 1.0


## Chamado uma vez quando o golpe entra nos quadros ativos.
func on_active_frame() -> void:
	pass


func on_secondary() -> void:
	pass


func on_ability(i: int) -> void:
	var ab: Dictionary = data.habilidades[i]
	if lv() < int(ab.nivel):
		if Game.main:
			Game.main.toast("%s: melhore a arma na forja (nível %d) para liberar." % [ab.nome, int(ab.nivel)])
		Sfx.play("ui_back")
		return
	if not p.ability_ready(i):
		Sfx.play("ui_back", -6.0)
		return
	p.start_cooldown(i)
	cur = "ab%d" % (i + 1)
	hit_list = []
	_fx_done = false
	p.set_state("ability")
	p.play(cur, true)
	ability_started(i)


func ability_started(_i: int) -> void:
	pass


func update(delta: float) -> void:
	match p.state:
		"attack":
			update_attack(delta)
		"ability":
			update_ability(delta)
		_:
			update_custom(delta)


func update_custom(_delta: float) -> void:
	end_action()


func update_ability(delta: float) -> void:
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0, 1200 * delta)
	if p.anim_done():
		end_action()


# ------------------------------------------------------------------ ataques comuns
func start_attack(atk_name: String) -> void:
	if not data.ataques.has(atk_name):
		return
	atk = data.ataques[atk_name]
	cur = atk_name
	hit_list = []
	queued = ""
	_fx_done = false
	_sfx_done = false
	p.set_state("attack")
	p.play(atk_name, true)
	attack_started(atk_name)


func attack_started(_n: String) -> void:
	pass


## Golpe final do combo (atacar, atacar, secundário): mais forte, atordoa e solta ondas.
func start_finisher() -> void:
	auto_finisher = false
	var nome: String = String(atk.finalizador)
	start_attack(nome)
	atk = atk.duplicate()
	atk.dano = float(atk.get("dano_max", atk.dano)) * 1.3
	atk.atordoa = 1.2
	atk.finalizador_ativo = true
	p.flash(0.6, Color(0.6, 0.95, 1.0))
	if Game.main:
		Game.main.popup_text("Combo!", p.global_position + Vector2(p.facing * 10, -58), Color(0.6, 0.95, 1.0), 10)
	if level():
		level().fx("effects/shockwave", p.global_position + Vector2(p.facing * 30, -12), p.facing < 0, true)


func frame() -> int:
	return p.kf()


func in_active() -> bool:
	if not atk.has("frames"):
		return false
	var f := frame()
	return f >= int(atk.frames[0]) and f <= int(atk.frames[1])


func update_attack(delta: float) -> void:
	var f := frame()
	var air: bool = not p.is_on_floor()
	p.apply_gravity(delta)
	# avanço do golpe até o fim dos quadros ativos
	if atk.has("avanco") and atk.has("frames") and f <= int(atk.frames[1]) and f >= int(atk.frames[0]) - 1:
		p.velocity.x = p.facing * float(atk.avanco) * (1.0 if f < int(atk.frames[1]) else 0.4)
	else:
		p.velocity.x = move_toward(p.velocity.x, 0, (900 if air else 1600) * delta)
	if air and absf(p.axis_x()) > 0.1:
		p.velocity.x = move_toward(p.velocity.x, p.axis_x() * 90.0, 600 * delta)
	if not _sfx_done and atk.has("som") and atk.has("frames") and f >= int(atk.frames[0]) - 1:
		_sfx_done = true
		Sfx.play(String(atk.som), -2.0)
	if auto_chain and String(atk.get("combo", "")) != "":
		queued = combo_next(String(atk.combo))
	if in_active():
		if not _fx_done:
			_fx_done = true
			if atk.has("fx"):
				spawn_attack_fx()
			on_active_frame()
		do_strike(atk.box, float(atk.dano), Vector2(atk.kb[0], atk.kb[1]), float(atk.atordoa))
	# combo: atacar, atacar e o golpe secundário logo em seguida = golpe final
	if atk.has("finalizador") and lv() >= 5 and f >= int(atk.get("combo_de_final", 99)) and auto_finisher:
		start_finisher()
		return
	if queued != "" and f >= int(atk.get("combo_de", 99)):
		start_attack(queued)
		return
	if f >= int(atk.get("cancelavel", 99)) and p.pressed("esquivar") and p.dodge_cd <= 0.0:
		on_cancel()
		p._start_dodge()
		return
	if p.anim_done():
		end_action()


func spawn_attack_fx() -> void:
	if level() == null:
		return
	var fp: Array = atk.get("fx_pos", [0, -30])
	var pos: Vector2 = p.global_position + Vector2(float(fp[0]) * p.facing, float(fp[1]))
	var key := "effects/" + String(atk.fx)
	var f = level().fx(key, pos, p.facing < 0, true)
	# o efeito acompanha o cavaleiro durante o golpe
	if f:
		f.follow = p
		f.follow_offset = pos - p.global_position


func make_info(dano: float, kb: Vector2, atordoa: float, tipo := "corte") -> Dictionary:
	var mult: float = p.damage_mult() * bonus_mult()
	atordoa *= stun_mult()
	if Game.armor_passive() == "bronze":
		mult *= 1.1  # Luz do Amanhecer
	var info := Combat.make(p, dano * mult, kb, atordoa, tipo)
	if Game.has_relic("olho") and randf() < 0.15:
		info.critico = true
		info.dano *= 1.8
	return info


func do_strike(box: Array, dano: float, kb: Vector2, atordoa: float, tipo := "corte", extra := {}) -> Array:
	var info := make_info(dano, kb, atordoa, tipo)
	if atk.get("finalizador_ativo", false) and p.state == "attack":
		info.finalizador = true
		info.imparavel = true
	for k in extra.keys():
		info[k] = extra[k]
	return strike_rect(p.box_rect(box), info)


func strike_rect(rect: Rect2, info: Dictionary) -> Array:
	var res := Combat.strike(p, rect, info, hit_list, "enemies")
	for r in res:
		on_hit(r[0], String(r[1]), info)
	return res


func on_hit(target: Node, result: String, info: Dictionary) -> void:
	if result == "acerto" or result == "morto" or result == "quebrou":
		p.stats.golpes += 1
		if Game.has_relic("brasa") and result == "acerto" and target.has_method("ignite") and randf() < 0.2:
			target.ignite(info.dano * 0.6)
		if info.get("critico", false) and Game.main:
			Game.main.popup_text("Crítico!", target.get_hurt_rect().get_center() + Vector2(0, -22), Color(1, 0.8, 0.3))
		if Game.main and bool(Game.settings.get("damage_numbers", true)):
			var crit: bool = info.get("critico", false)
			var np: Vector2 = target.get_hurt_rect().get_center() + Vector2(randf_range(-8, 8), -12)
			Game.main.popup_text(str(int(round(float(info.dano)))), np, Color(1, 0.82, 0.3) if crit else Color(1, 1, 1), 11 if crit else 8)
		p.add_fury(15.0 if info.get("finalizador", false) else (2.0 if cur.begins_with("ab") else 5.0))
		if info.dano >= 25.0:
			Game.vibrate(25)
		var heavy: bool = info.dano >= 25.0 or info.get("critico", false)
		if level():
			level().hit_stop(0.075 if heavy else 0.035)
			level().add_shake(3.0 if heavy else 1.2)
			var c: Rect2 = target.get_hurt_rect()
			level().fx("effects/spark_energy" if info.tipo != "magia" else "effects/spark_magic", c.get_center() + Vector2(randf_range(-4, 4), randf_range(-6, 6)), false, true)
	elif result == "bloqueado" and level():
		level().fx("effects/spark_metal", target.get_hurt_rect().get_center(), false, true)


func end_action() -> void:
	cur = ""
	queued = ""
	p.set_state("normal")
	p.play("idle")


func shoot(kind: String, pos: Vector2, vel: Vector2, info: Dictionary, extra := {}) -> Node:
	var pr := Projectile.new()
	pr.setup(kind, "player", vel, info)
	for k in extra.keys():
		pr.set(k, extra[k])
	pr.global_position = pos
	if level():
		level().fx_root.add_child(pr)
	return pr


func ground_waves(kind: String, dano: float, speed := 220.0, dist := 150.0) -> void:
	for d in [-1, 1]:
		var info := make_info(dano, Vector2(170, -200), 0.6, "impacto")
		info.kb = Vector2(170 * d, -200)
		info.dir = d
		shoot(kind, p.global_position + Vector2(10 * d, 0), Vector2(speed * d, 0), info, {"max_dist": dist})
