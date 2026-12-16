extends "res://scripts/actors/enemy.gd"
## Árvore Corrompida: anda devagar sobre as raízes. De perto, bate com o galho; de longe,
## faz uma raiz brotar do chão embaixo do herói (o chão é marcado antes).

const Projectile = preload("res://scripts/objects/projectile.gd")
var _cooldown := 0.8
var _did := false
var _target_x := 0.0
var _marker: Node2D = null


func _enemy_ready() -> void:
	enemy_name = "Árvore Corrompida"
	max_hp = 120.0
	hp = max_hp
	speed = 24.0
	detect = 220.0
	coin_drop = 7
	kb_mult = 0.35
	stun_mult = 0.6
	hurt_size = Vector2(26, 50)
	setup_body(Vector2(22, 46), Game.L_ENEMY)
	setup_sprite("enemies/arvore")
	play("idle")
	set_state("idle")


func think(delta: float) -> void:
	_cooldown = maxf(0.0, _cooldown - delta)
	super_armor = state == "windup" or state == "attack"
	match state:
		"idle", "patrol", "chase":
			if sees_player():
				face_player()
				var dx := absf(player_dx())
				if dx < 50.0 and _cooldown <= 0.0:
					set_state("windup")
					velocity.x = 0
					play("windup", true)
					telegraph()
				elif dx > 90.0 and dx < 220.0 and _cooldown <= 0.0:
					_start_cast()
				elif dx > 40.0 and ground_ahead(facing) and not wall_ahead(facing):
					velocity.x = move_toward(velocity.x, facing * speed, 150 * delta)
					play("walk")
				else:
					velocity.x = move_toward(velocity.x, 0, 300 * delta)
					play("idle")
			else:
				velocity.x = move_toward(velocity.x, 0, 300 * delta)
				play("idle")
		"windup":
			velocity.x = 0
			if state_t > 0.7:
				set_state("attack")
				hit_list = []
				_did = false
				play("attack", true)
				Sfx.play("boss_swing", -6.0)
		"attack":
			velocity.x = 0
			if kf() >= 1 and kf() <= 2:
				strike([30, -40, 46, 44], 18.0, Vector2(220, -160))
				if not _did:
					_did = true
					attack_fx("effects/enemy_slash", Vector2(24, -34), true)
			if anim_done():
				_cooldown = 1.4
				set_state("chase")
		"cast":
			velocity.x = 0
			if state_t > 0.8 and not _did:
				_did = true
				_spawn_root()
			if anim_done() and state_t > 1.0:
				_cooldown = 2.2
				set_state("chase")


func _start_cast() -> void:
	var p = Game.player
	if p == null or level() == null:
		return
	set_state("cast")
	velocity.x = 0
	_did = false
	play("cast", true)
	telegraph()
	_target_x = p.global_position.x
	# marca no chão onde a raiz vai sair
	_marker = Sprite2D.new()
	_marker.texture = Game.strip_frames("effects/telegraph").get_frame_texture("default", 0)
	_marker.position = Vector2(_target_x, global_position.y - 2)
	_marker.modulate = Color(1, 0.5, 0.7, 0.9)
	level().fx_root.add_child(_marker)


func _spawn_root() -> void:
	if is_instance_valid(_marker):
		_marker.queue_free()
	if level() == null:
		return
	var info := Combat.make(self, 14.0 * dmg_mult, Vector2(80, -280), 0.3, "impacto")
	info.imparavel = true
	var pr := Projectile.new()
	pr.setup("root", "enemy", Vector2.ZERO, info)
	pr.global_position = Vector2(_target_x, global_position.y + 3)
	level().fx_root.add_child(pr)
	level().fx("effects/dirt_burst", Vector2(_target_x, global_position.y - 18), false, false)


func on_death() -> void:
	if is_instance_valid(_marker):
		_marker.queue_free()
