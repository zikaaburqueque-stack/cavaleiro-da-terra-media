extends "res://scripts/actors/enemy.gd"
## Planta Cuspideira (Floresta): bulbo verde pendurado por um cipó embaixo das plataformas.
## Não se mexe; quando o herói chega perto, incha (aviso) e cospe uma semente em arco.

const Projectile = preload("res://scripts/objects/projectile.gd")
var _cooldown := 0.8


func _enemy_ready() -> void:
	enemy_name = "Planta Cuspideira"
	max_hp = 36.0
	hp = max_hp
	detect = 170.0
	coin_drop = 3
	kb_mult = 0.0
	stun_mult = 0.5
	flying = true
	hurt_size = Vector2(20, 22)
	setup_body(Vector2(14, 14), Game.L_ENEMY)
	collision_mask = 0  # pendurada: não cai nem é empurrada
	setup_sprite("enemies/planta")
	play("idle")
	set_state("idle")
	_cooldown = randf_range(0.4, 1.2)


func apply_gravity(_delta: float, _mult := 1.0) -> void:
	pass  # pendurada no cipó


func get_hurt_rect() -> Rect2:
	return Rect2(global_position + Vector2(-hurt_size.x / 2, -28), hurt_size)


func think(delta: float) -> void:
	velocity = Vector2.ZERO
	_cooldown = maxf(0.0, _cooldown - delta)
	var p = player()
	match state:
		"idle", "patrol", "chase":
			play("idle")
			if p != null and not p.dead and absf(player_dx()) < detect and absf(player_dy()) < 140.0:
				face_player()
				if _cooldown <= 0.0:
					set_state("windup")
					play("windup", true)
					telegraph()
		"windup":
			face_player()
			if state_t > 0.7:
				_spit()
				set_state("attack")
				play("shoot", true)
		"attack":
			if anim_done():
				_cooldown = 1.8
				set_state("idle")


## Cospe uma semente em arco na direção do herói.
func _spit() -> void:
	var p = player()
	if p == null or level() == null:
		return
	Sfx.play("arrow_shoot", -6.0)
	var origin := global_position + Vector2(facing * 8, -14)
	var target: Vector2 = p.get_hurt_rect().get_center()
	var t := clampf(absf(target.x - origin.x) / 150.0, 0.45, 1.3)  # tempo de voo
	var g := 360.0
	var vel := Vector2((target.x - origin.x) / t, (target.y - origin.y) / t - 0.5 * g * t)
	var info := Combat.make(self, 9.0, Vector2(100, -80), 0.2, "flecha")
	var pr := Projectile.new()
	pr.setup("seed", "enemy", vel, info)
	pr.gravity = g
	pr.global_position = origin
	level().fx_root.add_child(pr)
