extends "res://scripts/actors/enemy.gd"
## Chefe: Sentinela do Portão — armadura antiga animada pela corrupção, armada com alabarda.
## Fase 1: varredura, golpe no chão com ondas e investida. Fase 2 (metade da vida): mais rápida,
## ondas duplas e chuva de destroços. Fica vulnerável ao bater na parede durante a investida.

const Projectile = preload("res://scripts/objects/projectile.gd")

var phase := 1
var _next_attack := 1.2
var _attack := ""
var _did := false
var _poise := 0.0
var _charge_dir := 1
var _summoned := 0
var _markers: Array = []
var _last_attack := ""


func _enemy_ready() -> void:
	enemy_name = "Sentinela do Portão"
	max_hp = 900.0
	hp = max_hp
	speed = 46.0
	detect = 999.0
	coin_drop = 0
	metal = true
	super_armor = true
	kb_mult = 0.0
	stun_mult = 0.0
	contact_damage = 10.0
	hurt_sfx = "hit_metal"
	hurt_size = Vector2(36, 66)
	setup_body(Vector2(30, 64), Game.L_ENEMY)
	setup_sprite("bosses/sentinela")
	warn.position = Vector2(0, -84)
	set_facing(-1)
	set_state("intro")
	play("roar", true)
	Sfx.play("boss_roar")
	if level():
		level().add_shake(5.0)


func speed_mult() -> float:
	return 1.0 if phase == 1 else 1.3


func think(delta: float) -> void:
	sprite.speed_scale = speed_mult()
	match state:
		"intro":
			velocity.x = 0
			if state_t > 2.0:
				set_state("chase")
		"chase":
			face_player()
			var dx := absf(player_dx())
			_next_attack -= delta
			if _next_attack <= 0.0:
				_choose_attack(dx)
				return
			if dx > 70.0 and not wall_ahead(facing):
				velocity.x = move_toward(velocity.x, facing * speed * speed_mult(), 300 * delta)
				play("walk")
			else:
				velocity.x = move_toward(velocity.x, 0, 500 * delta)
				play("idle")
		"windup":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			_update_windup()
		"attack":
			_update_attack(delta)
		"staggered":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			if state_t > 1.6:
				set_state("chase")
				_next_attack = 0.6
		"roar":
			velocity.x = 0
			if state_t > 1.0 and not _did:
				_did = true
				Sfx.play("boss_roar")
				if level():
					level().add_shake(7.0)
					level().fx("effects/explosion_corrupt", global_position + Vector2(0, -40), false, true)
			if anim_done() or state_t > 2.2:
				set_state("chase")
				_next_attack = 0.5


func _choose_attack(dx: float) -> void:
	var options: Array = []
	if dx < 95.0:
		options += ["sweep", "sweep", "slam"]
	elif dx < 170.0:
		options += ["slam", "charge"]
	else:
		options += ["charge", "slam"]
	if phase == 2:
		options.append("summon")
	if options.size() > 1 and randf() < 0.6:
		options.erase(_last_attack)
		if options.is_empty():
			options.append("slam")
	_attack = options[randi() % options.size()]
	_last_attack = _attack
	_did = false
	hit_list = []
	face_player()
	set_state("windup")
	match _attack:
		"sweep":
			play("sweep_wind", true)
		"slam":
			play("slam_wind", true)
		"charge":
			play("charge_wind", true)
		"summon":
			play("summon", true)
	telegraph()


func _windup_time() -> float:
	var t := 0.75
	match _attack:
		"sweep":
			t = 0.7
		"slam":
			t = 0.85
		"charge":
			t = 0.65
		"summon":
			t = 0.5
	return t / speed_mult()


func _update_windup() -> void:
	if _attack == "summon" and state_t > 0.1 and _markers.is_empty():
		_prepare_debris()
	if state_t >= _windup_time():
		set_state("attack")
		_did = false
		hit_list = []
		match _attack:
			"sweep":
				play("sweep", true)
				Sfx.play("boss_swing")
				var sw = attack_fx("effects/enemy_slash", Vector2(40, -40), true, true)
				if sw:
					sw.scale = Vector2(1.6 * (-1 if facing < 0 else 1), 1.6)
			"slam":
				play("slam", true)
				Sfx.play("boss_swing", -4.0)
			"charge":
				play("charge", true)
				_charge_dir = facing
				Sfx.play("boss_roar", -8.0)
			"summon":
				_drop_debris()


func _update_attack(delta: float) -> void:
	var f := kf()
	match _attack:
		"sweep":
			velocity.x = facing * 60.0 if f <= 1 else move_toward(velocity.x, 0, 600 * delta)
			if f >= 1 and f <= 3:
				strike([46, -34, 104, 60], 22.0, Vector2(260, -180))
			if anim_done():
				_end_attack(1.1)
		"slam":
			velocity.x = 0
			if f >= 1 and not _did:
				_did = true
				Sfx.play("boss_slam")
				if level():
					level().add_shake(8.0)
					level().fx("effects/dust", global_position + Vector2(facing * 60, -6))
					attack_fx("effects/rock_burst", Vector2(64, -26), false)
				strike([62, -20, 72, 40], 26.0, Vector2(230, -220), false)
				_waves()
			if anim_done():
				_end_attack(1.2)
		"charge":
			velocity.x = _charge_dir * 300.0 * speed_mult()
			play("charge")
			strike([18, -32, 40, 60], 20.0, Vector2(300, -200), false)
			if wall_ahead(_charge_dir) or state_t > 2.2:
				velocity.x = 0
				if wall_ahead(_charge_dir):
					# bate na parede: fica atordoado e vulnerável
					Sfx.play("boss_slam")
					Sfx.play("hit_metal")
					if level():
						level().add_shake(9.0)
						level().fx("effects/spark_metal", global_position + Vector2(_charge_dir * 24, -40), false, true)
						_rubble_fall()
					_stagger()
				else:
					_end_attack(0.9)
		"summon":
			velocity.x = 0
			if anim_done():
				_end_attack(1.0)


func _end_attack(wait: float) -> void:
	set_state("chase")
	_next_attack = wait / speed_mult() + randf_range(0.0, 0.5)


func _waves() -> void:
	var dirs := [facing] if phase == 1 else [-1, 1]
	for d in dirs:
		var info := Combat.make(self, 15.0, Vector2(160, -220), 0.3, "impacto")
		info.kb = Vector2(160 * d, -220)
		info.imparavel = true
		var pr := Projectile.new()
		pr.setup("wave_boss", "enemy", Vector2(200 * d * speed_mult(), 0), info)
		pr.skin = "effects/wave_enemy"
		pr.max_dist = 320.0
		pr.global_position = global_position + Vector2(d * 70, 0)
		level().fx_root.add_child(pr)


func _prepare_debris() -> void:
	var lvl = level()
	if lvl == null:
		return
	var r: Rect2 = lvl.arena_rect
	var xs: Array = []
	var p = player()
	if p:
		xs.append(p.global_position.x)
	for i in 5:
		xs.append(randf_range(r.position.x + 24, r.end.x - 24))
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


func _drop_debris() -> void:
	var lvl = level()
	for m in _markers:
		if is_instance_valid(m):
			var info := Combat.make(self, 12.0, Vector2(80, -100), 0.2, "impacto")
			info.imparavel = true
			var pr := Projectile.new()
			pr.setup("debris", "enemy", Vector2(0, 60), info)
			pr.global_position = Vector2(m.position.x, global_position.y - 200)
			lvl.fx_root.add_child(pr)
			m.queue_free()
	_markers.clear()
	Sfx.play("debris", -2.0)


func _rubble_fall() -> void:
	if phase == 2:
		_prepare_debris()
		get_tree().create_timer(0.7).timeout.connect(_drop_debris)


func _stagger() -> void:
	set_state("staggered")
	play("stagger", true)
	_poise = 0.0
	warn.visible = false
	if Game.main:
		Game.main.popup_text("Vulnerável!", global_position + Vector2(0, -90), Color(1, 0.9, 0.4))


func parried() -> void:
	if dead or state == "staggered":
		return
	if _attack == "sweep":
		_stagger()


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
	if _poise >= 140.0 and state == "chase":
		_stagger()
	if phase == 1 and hp <= max_hp * 0.5:
		phase = 2
		for m in _markers:
			if is_instance_valid(m):
				m.queue_free()
		_markers.clear()
		set_state("roar")
		_did = false
		play("roar", true)
		if Game.main:
			Game.main.toast("A Sentinela se enfurece!")
	return r


func die(info: Dictionary) -> void:
	for m in _markers:
		if is_instance_valid(m):
			m.queue_free()
	_markers.clear()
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
			var off := Vector2(randf_range(-26, 26), randf_range(-70, -10))
			get_tree().create_timer(i * 0.25).timeout.connect(func():
				if is_instance_valid(lvl):
					lvl.fx("effects/explosion_corrupt", global_position + off, false, true))
		lvl.spawn_coin_burst(global_position + Vector2(0, -30), 30)
		lvl.spawn_relic(global_position + Vector2(0, -40))
		lvl.on_boss_defeated("A Sentinela do Portão")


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
