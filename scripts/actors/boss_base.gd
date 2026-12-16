extends "res://scripts/actors/enemy.gd"
## Base dos chefes das regiões: escolha de ataques por distância e fase, aviso antes de cada
## ataque, atordoamento por "quebra de postura", troca de fase com rugido e morte com recompensa.
## Cada chefe define: _setup_boss(), attacks_for(dx), windup_anim/attack_anim, update_attack().

const Projectile = preload("res://scripts/objects/projectile.gd")

var phase := 1
var phase2_at := 0.5
var poise_max := 160.0
var display_name := "Chefe"
var _poise := 0.0
var _next_attack := 1.5
var _attack := ""
var _last_attack := ""
var _did := false
var _markers: Array = []
var _intro_time := 2.0


func _enemy_ready() -> void:
	detect = 999.0
	coin_drop = 0
	super_armor = true
	kb_mult = 0.0
	stun_mult = 0.0
	_setup_boss()
	enemy_name = display_name
	hp = max_hp
	set_facing(-1)
	set_state("intro")
	play("roar", true)
	Sfx.play("boss_roar")
	if level():
		level().add_shake(5.0)


func _setup_boss() -> void:
	pass


func speed_mult() -> float:
	return 1.0 if phase == 1 else 1.3


func attacks_for(_dx: float) -> Array:
	return []


func windup_anim(_a: String) -> String:
	return "idle"


func attack_anim(_a: String) -> String:
	return "idle"


func windup_time(_a: String) -> float:
	return 0.7


func on_attack_start(_a: String) -> void:
	pass


func update_attack(_a: String, _delta: float, _f: int) -> void:
	pass


func move_anim() -> String:
	return "walk"


func on_phase_two() -> void:
	pass


func think(delta: float) -> void:
	sprite.speed_scale = speed_mult()
	match state:
		"intro":
			velocity.x = 0
			if state_t > _intro_time:
				set_state("chase")
		"chase":
			face_player()
			var dx := absf(player_dx())
			_next_attack -= delta
			if _next_attack <= 0.0:
				_choose(dx)
				return
			if dx > 80.0 and not wall_ahead(facing):
				velocity.x = move_toward(velocity.x, facing * speed * speed_mult(), 300 * delta)
				play(move_anim())
			else:
				velocity.x = move_toward(velocity.x, 0, 500 * delta)
				play("idle")
		"windup":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			if state_t >= windup_time(_attack) / speed_mult():
				set_state("attack")
				_did = false
				hit_list = []
				play(attack_anim(_attack), true)
				on_attack_start(_attack)
		"attack":
			update_attack(_attack, delta, kf())
		"staggered":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			if state_t > 1.6:
				set_state("chase")
				_next_attack = 0.6
		"roar":
			velocity.x = 0
			if state_t > 0.8 and not _did:
				_did = true
				Sfx.play("boss_roar")
				if level():
					level().add_shake(7.0)
					level().fx("effects/explosion_corrupt", global_position + Vector2(0, -hurt_size.y * 0.6), false, true)
				on_phase_two()
			if anim_done() or state_t > 2.2:
				set_state("chase")
				_next_attack = 0.5


func _choose(dx: float) -> void:
	var options := attacks_for(dx)
	if options.size() > 1 and randf() < 0.6:
		options.erase(_last_attack)
	if options.is_empty():
		options = attacks_for(dx)
	_attack = options[randi() % options.size()]
	_last_attack = _attack
	_did = false
	hit_list = []
	face_player()
	set_state("windup")
	play(windup_anim(_attack), true)
	telegraph()


func end_attack(wait: float) -> void:
	set_state("chase")
	_next_attack = wait / speed_mult() + randf_range(0.0, 0.4)


# ------------------------------------------------------------------ utilitários de ataque
var wave_skin := ""  # cada chefe tem a sua onda (raízes, cristais, sombra)


func ground_wave(kind: String, d: int, dano: float, speed: float, dist: float, offset := 40.0) -> void:
	var info := Combat.make(self, dano, Vector2(160 * d, -220), 0.3, "impacto")
	info.kb = Vector2(160 * d, -220)
	info.imparavel = true
	var pr := Projectile.new()
	pr.setup(kind, "enemy", Vector2(speed * d, 0), info)
	pr.skin = wave_skin
	pr.max_dist = dist
	pr.global_position = global_position + Vector2(d * offset, 0)
	level().fx_root.add_child(pr)


func shoot_projectile(kind: String, pos: Vector2, vel: Vector2, dano: float, grav := 0.0) -> Node:
	var info := Combat.make(self, dano, Vector2(120 * sign(vel.x), -120), 0.2, "magia")
	info.imparavel = true
	var pr := Projectile.new()
	pr.setup(kind, "enemy", vel, info)
	pr.gravity = grav
	pr.global_position = pos
	level().fx_root.add_child(pr)
	return pr


## Marca pontos do chão (aviso vermelho) que serão atingidos logo depois.
func mark_ground(xs: Array) -> void:
	var lvl = level()
	for x in xs:
		var gy: float = lvl.ground_y_below(x, global_position.y - 80)
		var m := AnimatedSprite2D.new()
		m.sprite_frames = Game.strip_frames("effects/telegraph")
		m.play("default")
		m.position = Vector2(x, gy - 3)
		m.z_index = 4
		lvl.fx_root.add_child(m)
		_markers.append(m)
	Sfx.play("telegraph", -2.0)


func clear_markers() -> void:
	for m in _markers:
		if is_instance_valid(m):
			m.queue_free()
	_markers.clear()


func arena_xs(n: int, include_player := true) -> Array:
	var r: Rect2 = level().arena_rect
	var xs: Array = []
	var p = player()
	if include_player and p:
		xs.append(p.global_position.x)
	for i in n:
		xs.append(randf_range(r.position.x + 24, r.end.x - 24))
	return xs


func stagger() -> void:
	set_state("staggered")
	play("stagger", true)
	_poise = 0.0
	warn.visible = false
	clear_markers()
	if Game.main:
		Game.main.popup_text("Vulnerável!", global_position + Vector2(0, -hurt_size.y - 20), Color(1, 0.9, 0.4))


func parried() -> void:
	pass


func receive_hit(info: Dictionary) -> String:
	if state == "intro":
		return "bloqueado"
	if state == "staggered":
		info = info.duplicate()
		info.dano = float(info.dano) * 1.5
	var r := super.receive_hit(info)
	if dead:
		return r
	_poise += float(info.dano)
	if _poise >= poise_max and state == "chase":
		stagger()
	if phase == 1 and hp <= max_hp * phase2_at:
		phase = 2
		clear_markers()
		set_state("roar")
		_did = false
		play("roar", true)
		if Game.main:
			Game.main.toast("%s se enfurece!" % display_name)
	return r


func die(_info: Dictionary) -> void:
	clear_markers()
	dead = true
	remove_from_group("enemies")
	warn.visible = false
	set_state("dead")
	velocity = Vector2.ZERO
	play("death", true)
	Sfx.play("boss_roar")
	Sfx.play("enemy_death")
	collision_layer = 0
	var lvl = level()
	if lvl:
		lvl.add_shake(10.0)
		lvl.hit_stop(0.25)
		for i in 5:
			var off := Vector2(randf_range(-30, 30), randf_range(-hurt_size.y, -10))
			get_tree().create_timer(i * 0.25).timeout.connect(func():
				if is_instance_valid(lvl):
					lvl.fx("effects/explosion_corrupt", global_position + off, false, true))
		lvl.spawn_coin_burst(global_position + Vector2(0, -30), 30)
		lvl.spawn_relic(global_position + Vector2(0, -40))
		lvl.on_boss_defeated(display_name)
	Game.add_xp(60)


func _physics_process(delta: float) -> void:
	if dead:
		_process_flash(delta)
		_death_t += delta
		apply_gravity(delta)
		move_and_slide()
		if _death_t > 3.0:
			queue_free()
		return
	super._physics_process(delta)
