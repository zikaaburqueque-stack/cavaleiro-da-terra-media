extends "res://scripts/actors/actor.gd"
## O cavaleiro Aldren: movimentação, esquiva, escadas, interação, dano e troca de armas.
## A lógica de cada categoria de arma fica em scripts/weapons/.

const Combat = preload("res://scripts/combat/combat.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const WEAPON_SCRIPTS := {
	"espadao": preload("res://scripts/weapons/espadao.gd"),
	"orbe": preload("res://scripts/weapons/orbe.gd"),
	"adaga": preload("res://scripts/weapons/adaga.gd"),
	"escudo": preload("res://scripts/weapons/escudo.gd"),
}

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
var energy := 100.0
var energy_max := 100.0
var guard := 60.0
var guard_max := 60.0
var guard_delay := 0.0
var interact_target: Node = null
var _was_on_floor := true
var _step_t := 0.0
var _item_done := false
var orb_sprite: AnimatedSprite2D
var input_enabled := true
var stats := {"golpes": 0, "esquivas": 0, "aparos": 0}


func _ready() -> void:
	name = "Cavaleiro"
	team = "player"
	add_to_group("player")
	z_index = 1
	hurt_size = Vector2(12, 28)
	setup_body(Vector2(12, 28), Game.L_PLAYER)
	for w in Game.WEAPON_ORDER:
		weapons[w] = WEAPON_SCRIPTS[w].new(self, w)
		cooldowns[w] = [0.0, 0.0]
	orb_sprite = AnimatedSprite2D.new()
	orb_sprite.sprite_frames = Game.strip_frames("effects/orb")
	orb_sprite.play("default")
	orb_sprite.z_index = 2
	add_child(orb_sprite)
	var glow := Sprite2D.new()
	glow.texture = Game.tex("res://assets/effects/glow_magic.png")
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	glow.material = mat
	glow.modulate.a = 0.6
	orb_sprite.add_child(glow)
	max_hp = float(Game.progress.max_hp)
	hp = max_hp
	potions = int(Game.progress.potions_max)
	equip(String(Game.progress.weapon), true)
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
	setup_sprite(WeaponsData.WEAPONS[w].sheet)
	_update_resources()
	weapon.on_equip()
	orb_sprite.visible = w == "orbe"
	Game.progress.weapon = w
	if not silent:
		flash(0.8, Color(1, 0.9, 0.6))
		Sfx.play("ui_select")
		if level():
			level().fx("effects/spark_magic", global_position + Vector2(0, -16))
	weapon_changed.emit()


func _update_resources() -> void:
	var lv := Game.weapon_level("orbe")
	energy_max = 100.0 + (25.0 if lv >= 2 else 0.0)
	energy = minf(energy, energy_max)
	guard_max = 60.0 + (25.0 if Game.weapon_level("escudo") >= 2 else 0.0)
	guard = minf(guard, guard_max)


func cycle_weapon() -> void:
	var i := Game.WEAPON_ORDER.find(weapon_id)
	equip(Game.WEAPON_ORDER[(i + 1) % Game.WEAPON_ORDER.size()])


func damage_mult() -> float:
	return WeaponsData.LEVEL_MULT[Game.weapon_level(weapon_id)]


func ability_ready(i: int) -> bool:
	var ab: Dictionary = WeaponsData.WEAPONS[weapon_id].habilidades[i]
	return cooldowns[weapon_id][i] <= 0.0 and Game.weapon_level(weapon_id) >= int(ab.nivel)


func start_cooldown(i: int) -> void:
	cooldowns[weapon_id][i] = float(WeaponsData.WEAPONS[weapon_id].habilidades[i].recarga)


# ------------------------------------------------------------------ ciclo
func _physics_process(delta: float) -> void:
	_process_flash(delta)
	_timers(delta)
	_update_orb(delta)
	if dead:
		apply_gravity(delta)
		velocity.x = move_toward(velocity.x, 0, DECEL * delta)
		move_and_slide()
		return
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


func _timers(delta: float) -> void:
	state_t += delta
	invuln = maxf(0.0, invuln - delta)
	dodge_cd = maxf(0.0, dodge_cd - delta)
	opportunity_t = maxf(0.0, opportunity_t - delta)
	coyote_t = maxf(0.0, coyote_t - delta)
	jump_buffer_t = maxf(0.0, jump_buffer_t - delta)
	for w in cooldowns.keys():
		for i in 2:
			cooldowns[w][i] = maxf(0.0, cooldowns[w][i] - delta)
	var regen := 16.0 if Game.weapon_level("orbe") < 3 else 24.0
	energy = minf(energy_max, energy + regen * delta)
	guard_delay = maxf(0.0, guard_delay - delta)
	if guard_delay <= 0.0:
		guard = minf(guard_max, guard + 22.0 * delta)
	if drop_t > 0.0:
		drop_t -= delta
		if drop_t <= 0.0:
			set_collision_mask_value(Game.L_ONEWAY, true)
	# piscar durante invulnerabilidade
	if visual:
		visual.modulate.a = 0.45 if (invuln > 0.0 and state != "dodge" and int(invuln * 20) % 2 == 0) else 1.0


func _update_orb(delta: float) -> void:
	if not orb_sprite.visible:
		return
	var t := Time.get_ticks_msec() / 1000.0
	var target := Vector2(-12 * facing, -36 + sin(t * 3.0) * 2.5)
	if state == "attack" or state == "charge" or state == "ability":
		target = Vector2(14 * facing, -26)
	orb_sprite.position = orb_sprite.position.lerp(target, minf(1.0, delta * 12.0))


func orb_world_pos() -> Vector2:
	return orb_sprite.global_position if orb_sprite.visible else global_position + Vector2(14 * facing, -24)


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
	if pressed("pular"):
		jump_buffer_t = JUMP_BUFFER
	# movimento horizontal com aceleração/desaceleração
	var target := ax * RUN_SPEED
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
	if pressed("atacar"):
		weapon.on_attack()
		return true
	if pressed("secundario"):
		weapon.on_secondary()
		return true
	if pressed("habilidade1"):
		weapon.on_ability(0)
		return true
	if pressed("habilidade2"):
		weapon.on_ability(1)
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
		for i in 4:
			if pressed("arma%d" % (i + 1)) and Game.WEAPON_ORDER[i] != weapon_id:
				equip(Game.WEAPON_ORDER[i])
				return true
		if pressed("trocar_arma"):
			cycle_weapon()
			return true
	return false


func _footsteps(delta: float) -> void:
	_step_t -= delta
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
	dodge_cd = DODGE_COOLDOWN + DODGE_TIME
	play("dodge", true)
	Sfx.play("dodge", -3.0)
	stats.esquivas += 1
	weapon.on_cancel()


func _state_dodge(delta: float) -> void:
	var k := 1.0 - clampf(state_t / DODGE_TIME, 0.0, 1.0) * 0.55
	velocity.x = dodge_dir * DODGE_SPEED * k
	apply_gravity(delta)
	if state_t >= DODGE_TIME:
		set_state("normal")
		opportunity_t = 0.45 if Game.weapon_level("adaga") < 3 else 0.7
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
	if not _item_done and sprite.frame >= 2:
		_item_done = true
		potions -= 1
		hp = minf(max_hp, hp + POTION_HEAL)
		hp_changed.emit()
		Sfx.play("potion")
		flash(0.7, Color(1, 0.5, 0.5))
	if anim_done():
		set_state("normal")


func _state_interact(delta: float) -> void:
	apply_gravity(delta)
	velocity.x = 0
	if state_t > 0.3:
		set_state("normal")


func refill() -> void:
	hp = max_hp
	potions = int(Game.progress.potions_max)
	energy = energy_max
	guard = guard_max
	for w in cooldowns.keys():
		cooldowns[w] = [0.0, 0.0]
	hp_changed.emit()


# ------------------------------------------------------------------ dano
func receive_hit(info: Dictionary) -> String:
	if dead:
		return "ignorado"
	if state == "dodge" and invuln > 0.0:
		return "esquivado"
	if invuln > 0.0:
		return "ignorado"
	var filtered: String = weapon.filter_hit(info)
	if filtered != "":
		return filtered
	take_damage(float(info.dano), info.kb)
	return "acerto"


func take_damage(amount: float, kb: Vector2) -> void:
	hp -= amount
	hp_changed.emit()
	weapon.on_cancel()
	invuln = HURT_IFRAMES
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
	max_hp = float(Game.progress.max_hp)
	refill()
	set_state("normal")
	velocity = Vector2.ZERO
	invuln = 1.0
	set_collision_mask_value(Game.L_ONEWAY, true)
	play("idle", true)
	weapon.on_cancel()
