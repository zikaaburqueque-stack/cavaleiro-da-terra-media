extends "res://scripts/actors/actor.gd"
## O herói — o Slime aventureiro: movimentação, esquiva, escadas, interação, dano e troca de armas.
## A lógica do Espadão (única arma) fica em scripts/weapons/espadao.gd.

const Combat = preload("res://scripts/combat/combat.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const SlimeHD = preload("res://scripts/actors/slime_hd.gd")
const WEAPON_SCRIPTS := {
	"espadao": preload("res://scripts/weapons/espadao.gd"),
}
const ABILITY_COUNT := 4

# Movimento
const RUN_SPEED := 132.0
const ACCEL := 1500.0
const DECEL := 1900.0
const AIR_ACCEL := 1000.0
const JUMP_VELOCITY := -430.0
const JUMP_CUT := 0.45
const COYOTE := 0.1
const JUMP_BUFFER := 0.13
const DODGE_SPEED := 265.0
const DODGE_TIME := 0.32
const DODGE_IFRAMES := 0.27
const DODGE_COOLDOWN := 0.42
const CLIMB_SPEED := 72.0
const HURT_IFRAMES := 1.0
const POTION_HEAL := 40.0

signal hp_changed
signal weapon_changed

var state := "normal"
var state_t := 0.0
var weapon_id := "espadao"
var weapon: RefCounted
var weapons := {}
var coyote_t := 0.0
var jump_buffer_t := 0.0
var dodge_cd := 0.0
var dodge_dir := 1
var opportunity_t := 0.0
var drop_t := 0.0
var last_safe := Vector2.ZERO
var potions := 3
var cooldowns := {}
var fury := 0.0      # 0..100: enche acertando golpes
var fury_t := 0.0    # tempo restante da Fúria ativa
const FURY_TIME := 8.0
var interact_target: Node = null
var _was_on_floor := true
var _step_t := 0.0
var _item_done := false
var input_enabled := true
var _ghost_t := 0.0
var _dust_t := 0.0
var _squash_tw: Tween
var air_jumps := 0
var stats := {"golpes": 0, "esquivas": 0, "aparos": 0}


func _ready() -> void:
	name = "Cavaleiro"
	team = "player"
	add_to_group("player")
	z_index = 1
	hurt_size = Vector2(18, 24)
	setup_body(Vector2(12, 28), Game.L_PLAYER)
	for w in Game.WEAPON_ORDER:
		weapons[w] = WEAPON_SCRIPTS[w].new(self, w)
		cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	max_hp = Game.max_hp()
	hp = max_hp
	potions = Game.potions_max()
	equip(String(Game.progress.weapon), true)
	# Slime desenhado em alta definição por cima do sprite (que continua guiando a animação)
	var hd := SlimeHD.new()
	hd.name = "SlimeHD"
	hd.setup(sprite, self)
	visual.add_child(hd)
	last_safe = global_position
	play("idle")


# ------------------------------------------------------------------ armas
func equip(w: String, silent := false) -> void:
	if not weapons.has(w):
		return
	if weapon != null:
		weapon.on_unequip()
	weapon_id = w
	weapon = weapons[w]
	setup_sprite(Game.knight_sheet())
	weapon.on_equip()
	Game.progress.weapon = w
	if not silent:
		flash(0.8, Color(1, 0.9, 0.6))
		Sfx.play("ui_select")
		if level():
			level().fx("effects/spark_magic", global_position + Vector2(0, -16))
	weapon_changed.emit()


## Enche a barra de fúria; cheia, ativa a Fúria por alguns segundos.
func add_fury(amount: float) -> void:
	if fury_t > 0.0 or dead:
		return
	fury = minf(100.0, fury + amount)
	if fury >= 100.0:
		fury = 0.0
		fury_t = FURY_TIME
		flash(0.9, Color(1.0, 0.55, 0.2))
		Sfx.play("checkpoint", -2.0)
		Game.vibrate(80)
		if Game.main:
			Game.main.popup_text("FÚRIA!", global_position + Vector2(0, -56), Color(1.0, 0.6, 0.2), 11)
		if level():
			level().fx("effects/sun_burst", global_position + Vector2(0, -24), false, true)
			level().add_shake(4.0)


func damage_mult() -> float:
	var m: float = WeaponsData.LEVEL_MULT[Game.weapon_level(weapon_id)] * (1.0 + 0.1 * Game.shop_level("forca"))
	if fury_t > 0.0:
		m *= 1.25
	if Game.has_relic("faminta") and hp < max_hp * 0.4:
		m *= 1.3
	return m


## Aplica compras da loja (vida máxima, armadura) imediatamente.
func apply_shop() -> void:
	var old_max := max_hp
	max_hp = Game.max_hp()
	hp = minf(max_hp, hp + maxf(0.0, max_hp - old_max))
	setup_sprite(Game.knight_sheet())
	hp_changed.emit()


func ability_ready(i: int) -> bool:
	var ab: Dictionary = WeaponsData.WEAPONS[weapon_id].habilidades[i]
	return cooldowns[weapon_id][i] <= 0.0 and Game.weapon_level(weapon_id) >= int(ab.nivel)


func start_cooldown(i: int) -> void:
	cooldowns[weapon_id][i] = float(WeaponsData.WEAPONS[weapon_id].habilidades[i].recarga) * Game.sword_cooldown()


# ------------------------------------------------------------------ ciclo
func _physics_process(delta: float) -> void:
	_process_flash(delta)
	_timers(delta)
	if dead:
		apply_gravity(delta)
		velocity.x = move_toward(velocity.x, 0, DECEL * delta)
		move_and_slide()
		return
	_trail(delta)
	match state:
		"normal":
			_state_normal(delta)
		"dodge":
			_state_dodge(delta)
		"hurt":
			_state_hurt(delta)
		"climb":
			_state_climb(delta)
		"item":
			_state_item(delta)
		"interact":
			_state_interact(delta)
		_:
			# estados controlados pela arma (attack, charge, block, ability, plunge...)
			weapon.update(delta)
	move_and_slide()
	_after_move()


var _calm_t := 99.0  # tempo desde o último dano recebido
var _regen_emit := 0.0


func _timers(delta: float) -> void:
	state_t += delta
	invuln = maxf(0.0, invuln - delta)
	dodge_cd = maxf(0.0, dodge_cd - delta)
	opportunity_t = maxf(0.0, opportunity_t - delta)
	coyote_t = maxf(0.0, coyote_t - delta)
	jump_buffer_t = maxf(0.0, jump_buffer_t - delta)
	for w in cooldowns.keys():
		for i in ABILITY_COUNT:
			# durante a Fúria as habilidades recarregam no dobro da velocidade
			cooldowns[w][i] = maxf(0.0, cooldowns[w][i] - delta * (2.0 if fury_t > 0.0 else 1.0))
	if fury_t > 0.0:
		fury_t = maxf(0.0, fury_t - delta)
	_calm_t += delta
	if Game.armor_passive() == "ferro" and _calm_t > 4.0 and hp < max_hp and not dead:
		hp = minf(max_hp, hp + 3.0 * delta)  # Fôlego do Viajante
		_regen_emit -= delta
		if _regen_emit <= 0.0 or hp >= max_hp:
			_regen_emit = 0.25
			hp_changed.emit()
	if drop_t > 0.0:
		drop_t -= delta
		if drop_t <= 0.0:
			set_collision_mask_value(Game.L_ONEWAY, true)
	# piscar durante invulnerabilidade
	if visual:
		visual.modulate.a = 0.45 if (invuln > 0.0 and state != "dodge" and int(invuln * 20) % 2 == 0) else 1.0
		# Fúria: o herói fica alaranjado e pulsando
		var fz := 0.0 if fury_t <= 0.0 else 0.6 + 0.4 * sin(fury_t * 12.0)
		visual.self_modulate = Color(1.0 + 0.35 * fz, 1.0 - 0.05 * fz, 1.0 - 0.35 * fz)


func pressed(action: String) -> bool:
	return input_enabled and Input.is_action_just_pressed(action)


func held(action: String) -> bool:
	return input_enabled and Input.is_action_pressed(action)


func released(action: String) -> bool:
	return input_enabled and Input.is_action_just_released(action)


func axis_x() -> float:
	if not input_enabled:
		return 0.0
	return Input.get_axis("mover_esquerda", "mover_direita")


func set_state(s: String) -> void:
	state = s
	state_t = 0.0


# ------------------------------------------------------------------ estado normal
func _state_normal(delta: float) -> void:
	var ax := axis_x()
	var on_floor := is_on_floor()
	if on_floor:
		coyote_t = COYOTE
		air_jumps = 1 if Game.progress.double_jump else 0
	if pressed("pular"):
		jump_buffer_t = JUMP_BUFFER
		# pulo duplo (liberado ao vencer a Bruxa do Lamento)
		if not on_floor and coyote_t <= 0.0 and air_jumps > 0 and not held("baixo"):
			air_jumps -= 1
			jump_buffer_t = 0.0
			velocity.y = JUMP_VELOCITY * 0.92
			squash(0.8, 1.22)
			play("jump", true)
			Sfx.play("dodge", -4.0)
			if level():
				var f = level().fx("effects/flare", global_position + Vector2(0, 4), false, true)
				if f:
					f.scale = Vector2(0.6, 0.4)
				level().fx("effects/dust", global_position + Vector2(0, -4))
	# movimento horizontal com aceleração/desaceleração
	var target := ax * RUN_SPEED * (1.1 if Game.has_relic("pena") else 1.0)
	var acc := ACCEL if on_floor else AIR_ACCEL
	if absf(ax) < 0.1:
		acc = DECEL if on_floor else AIR_ACCEL * 0.6
	velocity.x = move_toward(velocity.x, target, acc * delta)
	if absf(ax) > 0.1:
		set_facing(int(sign(ax)))
	# pulo, descer de plataforma
	if jump_buffer_t > 0.0 and coyote_t > 0.0:
		if held("baixo") and on_floor and _on_oneway():
			drop_t = 0.25
			set_collision_mask_value(Game.L_ONEWAY, false)
			position.y += 2
		else:
			velocity.y = JUMP_VELOCITY
			squash(0.82, 1.2)
			Sfx.play("jump", -4.0)
			if level():
				level().fx("effects/dust", global_position + Vector2(0, -6))
		jump_buffer_t = 0.0
		coyote_t = 0.0
	if released("pular") and velocity.y < 0.0:
		velocity.y *= JUMP_CUT
	apply_gravity(delta, 1.0 if velocity.y < 0 else 1.25)
	# escada
	if (held("cima") or (held("baixo") and not _on_oneway())) and _ladder_here():
		_start_climb()
		return
	if held("baixo") and on_floor and level() and level().is_ladder_at(global_position + Vector2(0, 4)):
		_start_climb()
		position.y += 4
		return
	# animação
	if on_floor:
		if absf(velocity.x) > 20.0:
			if sprite.animation == "idle" or sprite.animation == "run_stop" or sprite.animation == "land":
				play("run_start")
			elif sprite.animation == "run_start" and anim_done():
				play("run")
			elif sprite.animation != "run_start":
				play("run")
			_footsteps(delta)
		else:
			if sprite.animation == "run":
				play("run_stop")
			elif (sprite.animation == "run_stop" or sprite.animation == "land" or sprite.animation == "run_start") and anim_done():
				play("idle")
			elif sprite.animation not in ["run_stop", "land"]:
				play("idle")
	else:
		play("jump" if velocity.y < 0 else "fall")
	# ações
	if _handle_common_actions():
		return
	weapon.idle_update(delta)


func _handle_common_actions() -> bool:
	if pressed("esquivar") and dodge_cd <= 0.0:
		_start_dodge()
		return true
	# ataque automático: o Slime bate sozinho quando há um inimigo ao alcance
	if Game.auto_attack and weapon.auto_update(get_physics_process_delta_time()):
		return true
	if is_on_floor():
		if pressed("interagir") and interact_target != null and is_instance_valid(interact_target):
			set_state("interact")
			velocity.x = 0
			play("interact", true)
			interact_target.interact(self)
			return true
		if pressed("pocao"):
			_start_item()
			return true
	return false


## Amassar e esticar o sprite (a partir dos pés) e voltar ao normal suavemente.
func squash(sx: float, sy: float) -> void:
	if sprite == null:
		return
	if _squash_tw and _squash_tw.is_valid():
		_squash_tw.kill()
	sprite.scale = Vector2(sx, sy)
	_squash_tw = create_tween()
	_squash_tw.tween_property(sprite, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


## Rastro de imagens do cavaleiro durante movimentos rápidos (esquiva, investidas, mergulho).
func _trail(delta: float) -> void:
	var fast := state == "dodge" or state == "plunge"
	if state == "ability" and weapon and weapon.cur in ["ab2", "ab4"]:
		fast = true
	if state == "attack" and weapon and weapon.cur == "counter":
		fast = true
	if state == "attack" and weapon and weapon.cur == "charge_rel":
		fast = true
	_ghost_t -= delta
	if fast and _ghost_t <= 0.0 and level():
		_ghost_t = 0.035
		var tex := sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
		var g := Sprite2D.new()
		g.texture = tex
		g.centered = false
		g.offset = sprite.offset
		g.global_position = global_position
		g.scale = Vector2(facing * sprite.scale.x, sprite.scale.y)
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		g.material = mat
		g.modulate = Color(0.55, 1.0, 0.45, 0.45) if state != "dodge" else Color(0.6, 0.95, 0.7, 0.4)
		g.z_index = 0
		level().fx_root.add_child(g)
		var tw := g.create_tween()
		tw.tween_property(g, "modulate:a", 0.0, 0.22)
		tw.tween_callback(g.queue_free)


func _footsteps(delta: float) -> void:
	_step_t -= delta
	_dust_t -= delta
	if _dust_t <= 0.0 and absf(velocity.x) > 100.0 and level():
		_dust_t = 0.22
		var d = level().fx("effects/dust", global_position + Vector2(-8 * facing, -6), facing < 0)
		if d:
			d.modulate.a = 0.6
	if _step_t <= 0.0:
		_step_t = 0.3
		var below: String = "#"
		if level():
			below = level().cell_at(global_position + Vector2(0, 2))
		if below == "=":
			Sfx.play("step_wood", -10.0, 0.1)
		else:
			Sfx.play("step_stone_%d" % (randi() % 2), -10.0, 0.1)


func _on_oneway() -> bool:
	return level() != null and level().cell_at(global_position + Vector2(0, 3)) == "="


func _ladder_here() -> bool:
	return level() != null and level().is_ladder_at(global_position + Vector2(0, -10))


func _after_move() -> void:
	var on_floor := is_on_floor()
	if on_floor and not _was_on_floor and state != "dodge":
		squash(1.22, 0.8)
		Sfx.play("land", -6.0)
		if level():
			level().fx("effects/dust", global_position + Vector2(0, -6))
		if state == "normal":
			play("land", true)
		weapon.on_landed()
	_was_on_floor = on_floor
	if level() == null:
		return
	# espinhos e queda para fora do mapa
	var feet := global_position + Vector2(0, -3)
	if level().is_spike_at(feet) or level().is_spike_at(feet + Vector2(5, 0)) or level().is_spike_at(feet + Vector2(-5, 0)) \
			or global_position.y > level().H * 16 + 40:
		_spike_hit()
	elif on_floor and state == "normal":
		var safe := true
		for dx in [-16, 0, 16]:
			if level().is_spike_at(global_position + Vector2(dx, -3)) or level().cell_at(global_position + Vector2(dx, 4)) == " ":
				safe = false
		if safe:
			last_safe = global_position
	_find_interactable()


func _spike_hit() -> void:
	if dead:
		return
	hp -= 18.0
	hp_changed.emit()
	Sfx.play("hurt")
	flash(1.0, Color(1, 0.3, 0.3))
	if level():
		level().add_shake(3.0)
	if hp <= 0.0:
		die()
		return
	global_position = last_safe + Vector2(0, -2)
	velocity = Vector2.ZERO
	invuln = HURT_IFRAMES
	set_state("normal")


func _find_interactable() -> void:
	var best: Node = null
	var bd := 26.0
	for n in get_tree().get_nodes_in_group("interactable"):
		if not n.can_interact():
			continue
		var ip: Vector2 = n.interact_pos() if n.has_method("interact_pos") else n.global_position
		var d: float = ip.distance_to(global_position)
		if d < bd:
			bd = d
			best = n
	interact_target = best


# ------------------------------------------------------------------ esquiva
func _start_dodge() -> void:
	var ax := axis_x()
	dodge_dir = int(sign(ax)) if absf(ax) > 0.1 else facing
	set_facing(dodge_dir)
	set_state("dodge")
	invuln = DODGE_IFRAMES
	dodge_cd = DODGE_COOLDOWN * (1.0 - 0.2 * Game.shop_level("agilidade")) * (0.8 if Game.weapon_level(weapon_id) >= 4 else 1.0) + DODGE_TIME
	play("dodge", true)
	squash(1.15, 0.88)
	Sfx.play("dodge", -3.0)
	stats.esquivas += 1
	weapon.on_cancel()


func _state_dodge(delta: float) -> void:
	var k := 1.0 - clampf(state_t / DODGE_TIME, 0.0, 1.0) * 0.55
	velocity.x = dodge_dir * DODGE_SPEED * k * (1.2 if Game.has_relic("pena") else 1.0)
	apply_gravity(delta)
	if state_t >= DODGE_TIME:
		set_state("normal")
		opportunity_t = 0.45
		play("run" if absf(axis_x()) > 0.1 else "idle")


# ------------------------------------------------------------------ escada
func _start_climb() -> void:
	set_state("climb")
	velocity = Vector2.ZERO
	var c := int(floor(global_position.x / 16.0))
	global_position.x = c * 16 + 8
	play("climb")
	weapon.on_cancel()


func _state_climb(_delta: float) -> void:
	var v := 0.0
	if held("cima"):
		v = -CLIMB_SPEED
	elif held("baixo"):
		v = CLIMB_SPEED
	velocity = Vector2(0, v)
	if v == 0.0:
		sprite.pause()
	else:
		sprite.play("climb")
	set_collision_mask_value(Game.L_ONEWAY, false)
	if pressed("pular"):
		set_collision_mask_value(Game.L_ONEWAY, true)
		set_state("normal")
		velocity.y = JUMP_VELOCITY * 0.7
		velocity.x = axis_x() * RUN_SPEED
		return
	if not level().is_ladder_at(global_position + Vector2(0, -10)) and not level().is_ladder_at(global_position + Vector2(0, 2)):
		set_collision_mask_value(Game.L_ONEWAY, true)
		set_state("normal")
		if v < 0:
			velocity.y = -120
		return
	if v > 0 and is_on_floor() and not level().is_ladder_at(global_position + Vector2(0, 4)):
		set_collision_mask_value(Game.L_ONEWAY, true)
		set_state("normal")


# ------------------------------------------------------------------ itens e interação
func _start_item() -> void:
	if potions <= 0 or hp >= max_hp:
		Sfx.play("ui_back")
		return
	set_state("item")
	_item_done = false
	velocity.x = 0
	play("use_item", true)


func _state_item(delta: float) -> void:
	apply_gravity(delta)
	velocity.x = move_toward(velocity.x, 0, DECEL * delta)
	if not _item_done and kf() >= 2:
		_item_done = true
		potions -= 1
		hp = minf(max_hp, hp + (60.0 if Game.shop_level("elixir") > 0 else POTION_HEAL))
		hp_changed.emit()
		Sfx.play("potion")
		flash(0.7, Color(1, 0.5, 0.5))
		if Game.has_relic("sino"):
			_bell_wave()
	if anim_done():
		set_state("normal")


func _state_interact(delta: float) -> void:
	apply_gravity(delta)
	velocity.x = 0
	if state_t > 0.3:
		set_state("normal")


## Sino Partido: toque que empurra e fere inimigos próximos.
func _bell_wave() -> void:
	Sfx.play("shield_parry")
	if level():
		level().fx("effects/flare", global_position, false, true)
		level().add_shake(3.0)
	for e in get_tree().get_nodes_in_group("enemies"):
		if e.global_position.distance_to(global_position) < 80.0:
			var d := 1 if e.global_position.x >= global_position.x else -1
			var info := Combat.make(self, 30.0, Vector2(260 * d, -200), 0.8, "impacto")
			info.kb = Vector2(260 * d, -200)
			info.dir = d
			e.receive_hit(info)


func on_enemy_killed(_e) -> void:
	Game.add_xp(15 if _e != null and _e.get("is_elite") == true else 6)
	if Game.has_relic("presa"):
		hp = minf(max_hp, hp + 6.0)
		hp_changed.emit()
		flash(0.3, Color(0.6, 1, 0.6))


func refill() -> void:
	hp = max_hp
	potions = Game.potions_max()
	for w in cooldowns.keys():
		cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	hp_changed.emit()


# ------------------------------------------------------------------ dano
func receive_hit(info: Dictionary) -> String:
	if dead:
		return "ignorado"
	if state == "dodge" and invuln > 0.0:
		if state_t < PARRY_WINDOW and not info.get("projetil", false):
			_parry(info)
			return "aparado"
		return "esquivado"
	if invuln > 0.0:
		return "ignorado"
	var filtered: String = weapon.filter_hit(info)
	if filtered != "":
		return filtered
	take_damage(float(info.dano), info.kb)
	_thorns(info)
	return "acerto"


const PARRY_WINDOW := 0.18  # esquivar logo antes do golpe chegar = aparar


## Aparar: o golpe do inimigo é desviado; inimigos comuns ficam tontos.
func _parry(info: Dictionary) -> void:
	invuln = maxf(invuln, 0.4)
	stats.aparos = int(stats.get("aparos", 0)) + 1
	var src = info.get("origem", null)
	var pos := global_position + Vector2(facing * 14, -28)
	if src != null and is_instance_valid(src) and not src.get("dead"):
		pos = (global_position + src.global_position) / 2.0 + Vector2(0, -28)
		if src.get("is_boss") != true and src.has_method("parried"):
			src.parried()
	add_fury(25.0)
	Sfx.play("hit_metal", 2.0)
	Game.vibrate(40)
	if level():
		level().fx("effects/spark_metal", pos, false, true)
		level().fx("effects/glint", pos, false, true)
		level().hit_stop(0.12)
		level().add_shake(3.0)
	if Game.main:
		Game.main.popup_text("Aparado!", pos + Vector2(0, -10), Color(0.7, 0.95, 1.0), 10)


## Espinhos Negros: devolve metade do dano a quem acertou de perto.
func _thorns(info: Dictionary) -> void:
	if Game.armor_passive() != "negra" or info.get("projetil", false):
		return
	var src = info.get("origem", null)
	if src == null or not is_instance_valid(src) or not src.has_method("receive_hit") or src.get("dead"):
		return
	if src.global_position.distance_to(global_position) > 90.0:
		return
	var back := Combat.make(self, maxf(8.0, float(info.dano) * 0.5), Vector2(90, -60), 0.15, "magia")
	back.dir = 1 if src.global_position.x > global_position.x else -1
	back.kb = Vector2(90 * back.dir, -60)
	back.imparavel = true
	src.receive_hit(back)
	if level():
		level().fx("effects/spark_hit", src.global_position + Vector2(0, -16), false, true)


func take_damage(amount: float, kb: Vector2) -> void:
	_calm_t = 0.0
	Game.vibrate(70)
	amount *= 1.0 - Game.armor_defense()
	if Game.has_relic("escama"):
		amount *= 0.88
	hp -= amount
	hp_changed.emit()
	weapon.on_cancel()
	invuln = HURT_IFRAMES + (0.5 if Game.has_relic("escama") else 0.0)
	flash(1.0, Color(1, 0.35, 0.35))
	Sfx.play("hurt")
	if level():
		level().add_shake(4.0)
		level().hit_stop(0.05)
	if hp <= 0.0:
		die()
		return
	set_state("hurt")
	var dir := 1.0 if kb.x >= 0 else -1.0
	velocity = Vector2(dir * maxf(140.0, absf(kb.x) * 0.8), -170.0)
	set_facing(-int(dir))
	play("hurt", true)


func _state_hurt(delta: float) -> void:
	apply_gravity(delta)
	velocity.x = move_toward(velocity.x, 0, 500 * delta)
	if state_t > 0.32 and (is_on_floor() or state_t > 0.6):
		set_state("normal")


func die() -> void:
	if dead:
		return
	dead = true
	hp = 0
	hp_changed.emit()
	set_state("dead")
	play("death", true)
	Sfx.play("player_death")
	Game.progress.deaths = int(Game.progress.deaths) + 1
	if level():
		level().add_shake(5.0)
	get_tree().create_timer(1.8).timeout.connect(func():
		if Game.main:
			Game.main.on_player_died())


func revive() -> void:
	dead = false
	max_hp = Game.max_hp()
	refill()
	set_state("normal")
	velocity = Vector2.ZERO
	invuln = 1.0
	set_collision_mask_value(Game.L_ONEWAY, true)
	play("idle", true)
	weapon.on_cancel()
