extends "res://scripts/actors/actor.gd"
## Base dos inimigos: estados de IA, aviso visual antes de atacar, reação a golpes,
## atordoamento por aparo, morte com efeito de corrupção e moedas.

const Combat = preload("res://scripts/combat/combat.gd")

var enemy_name := "Inimigo"
var state := "idle"
var state_t := 0.0
var stun_t := 0.0
var home := Vector2.ZERO
var speed := 40.0
var detect := 150.0
var contact_damage := 0.0
var coin_drop := 3
var kb_mult := 1.0
var stun_mult := 1.0
var super_armor := false
var metal := false
var hurt_sfx := "enemy_hurt"
var passive := false
var is_boss := false
var is_elite := false
var dmg_mult := 1.0
var flying := false
var burn_t := 0.0
var burn_total := 0.0
var _burn_tick := 0.0  # usado pelo teste automático (alvo parado)
var hit_list: Array = []
var warn: AnimatedSprite2D
var _contact_cd := 0.0
var _death_t := 0.0


func _ready() -> void:
	add_to_group("enemies")
	team = "enemy"
	home = global_position
	set_facing(-1 if randf() < 0.5 else 1)
	warn = AnimatedSprite2D.new()
	warn.sprite_frames = Game.strip_frames("effects/warn")
	warn.play("default")
	warn.visible = false
	warn.position = Vector2(0, -hurt_size.y - 14)
	warn.z_index = 6
	add_child(warn)
	hp = max_hp
	is_boss = "phase" in self and "_poise" in self  # chefes (base e Sentinela)
	_enemy_ready()
	# barra de vida em cima da cabeça
	var bar := preload("res://scripts/ui/enemy_bar.gd").new()
	bar.name = "BarraDeVida"
	add_child(bar)
	queue_redraw()
	if enemy_name != "Sentinela do Portão":
		warn.position = Vector2(0, -hurt_size.y - 14)


func _enemy_ready() -> void:
	pass


func player():
	return Game.player


func player_dx() -> float:
	var p = player()
	return 9999.0 if p == null else p.global_position.x - global_position.x


func player_dy() -> float:
	var p = player()
	return 9999.0 if p == null else p.global_position.y - global_position.y


func sees_player(range_x := -1.0) -> bool:
	var p = player()
	if p == null or p.dead:
		return false
	var r := detect if range_x < 0 else range_x
	return absf(player_dx()) < r and absf(player_dy()) < 56.0


func face_player() -> void:
	set_facing(int(sign(player_dx())))


func set_state(s: String) -> void:
	state = s
	state_t = 0.0
	if s != "windup":
		warn.visible = false


func telegraph() -> void:
	warn.visible = true
	flash(0.6, Color(1.0, 0.3, 0.4))
	Sfx.play("telegraph", -8.0)
	# brilho vermelho na arma: é a hora de esquivar
	if level():
		var g = level().fx("effects/glint", global_position + Vector2(facing * hurt_size.x * 0.6, -hurt_size.y * 0.7), false, true)
		if g:
			g.follow = self
			g.follow_offset = Vector2(facing * hurt_size.x * 0.6, -hurt_size.y * 0.7)


## Efeito do golpe do inimigo, virado para o lado em que ele olha.
func attack_fx(key: String, off: Vector2, additive := true, follow_me := false) -> Node2D:
	if level() == null:
		return null
	var o := Vector2(off.x * facing, off.y)
	var f = level().fx(key, global_position + o, facing < 0, additive)
	if f and follow_me:
		f.follow = self
		f.follow_offset = o
	return f


## Existe chão logo à frente? Evita cair de beiradas durante a patrulha.
func ground_ahead(dir: int) -> bool:
	var lvl = level()
	if lvl == null:
		return true
	var probe := global_position + Vector2(dir * (hurt_size.x / 2 + 6), 4)
	var ch: String = lvl.cell_at(probe)
	return ch == "#" or ch == "="


func wall_ahead(dir: int) -> bool:
	var lvl = level()
	if lvl == null:
		return false
	return lvl.is_solid_at(global_position + Vector2(dir * (hurt_size.x / 2 + 4), -8))


func _physics_process(delta: float) -> void:
	_process_flash(delta)
	state_t += delta
	_contact_cd = maxf(0.0, _contact_cd - delta)
	if is_elite and sprite and not dead:
		var g := 0.5 + 0.5 * sin(state_t * 6.0 + position.x)
		visual.modulate = Color(1.0 + 0.3 * g, 0.95 + 0.2 * g, 0.7)  # brilho dourado (vale para a arte nova também)
	if burn_t > 0.0 and not dead:
		_update_burn(delta)
	if dead:
		_death_t += delta
		apply_gravity(delta)
		velocity.x = move_toward(velocity.x, 0, 600 * delta)
		move_and_slide()
		if anim_done() or _death_t > 2.0:
			queue_free()
		return
	apply_gravity(delta)
	match state:
		"hurt":
			velocity.x = move_toward(velocity.x, 0, 500 * delta)
			if state_t >= stun_t and (is_on_floor() or flying or state_t > stun_t + 0.8):
				set_state("chase")
		"stunned":
			velocity.x = move_toward(velocity.x, 0, 600 * delta)
			if int(state_t * 8) % 2 == 0:
				flash(0.25, Color(1, 0.9, 0.4))
			if state_t >= stun_t:
				set_state("chase")
		_:
			if passive:
				velocity.x = move_toward(velocity.x, 0, 600 * delta)
			else:
				think(delta)
	move_and_slide()
	_contact(delta)


func think(_delta: float) -> void:
	pass


func _contact(_delta: float) -> void:
	if contact_damage <= 0.0 or _contact_cd > 0.0 or state == "stunned" or state == "hurt":
		return
	var p = player()
	if p == null or p.dead:
		return
	if get_hurt_rect().grow(-2).intersects(p.get_hurt_rect()):
		_contact_cd = 0.6
		var info := Combat.make(self, contact_damage, Vector2(150, -120), 0.2, "impacto")
		info.kb = Vector2(150 * sign(p.global_position.x - global_position.x), -120)
		p.receive_hit(info)


## Aplica um golpe do inimigo usando uma caixa [cx, cy, w, h].
## Inimigo de elite: maior, mais forte, com brilho dourado; derrubado, deixa relíquia ou coração.
func make_elite() -> void:
	is_elite = true
	max_hp *= 2.5
	hp = max_hp
	dmg_mult = 1.4
	coin_drop = coin_drop * 3 + 3
	if sprite:
		sprite.scale *= 1.2


## Modo Pesadelo: mais vida e mais dano.
func apply_nightmare() -> void:
	max_hp *= 1.8
	hp = max_hp
	dmg_mult *= 1.5


func strike(box: Array, dano: float, kb: Vector2, parryable := true) -> Array:
	var info := Combat.make(self, dano * dmg_mult, kb, 0.3, "corte")
	info.imparavel = not parryable
	return Combat.strike(self, box_rect(box), info, hit_list, "player")


func receive_hit(info: Dictionary) -> String:
	if dead:
		return "ignorado"
	var dano := float(info.dano)
	if state == "stunned":
		dano *= 1.3
	hp -= dano
	flash(1.0)
	if metal:
		Sfx.play("hit_metal", -2.0)
	else:
		Sfx.play("hit_flesh", -2.0)
	if Game.main:
		var col := Color(1, 0.85, 0.3) if info.get("critico", false) else Color(1, 1, 1)
		Game.main.popup_text(str(int(round(dano))), get_hurt_rect().get_center() + Vector2(randf_range(-6, 6), -14), col)
	if hp <= 0.0:
		die(info)
		return "morto"
	Sfx.play(hurt_sfx, -6.0)
	var kb: Vector2 = info.kb
	if not super_armor or float(info.atordoa) >= 0.7:
		velocity = kb * kb_mult
		stun_t = float(info.atordoa) * stun_mult
		if stun_t > 0.05:
			set_state("hurt")
			play("hurt", true)
			hit_list = []
	on_hurt(info)
	return "acerto"


## Coração de Brasa: queima por 2 segundos.
func ignite(total: float) -> void:
	burn_t = 2.0
	burn_total = total
	_burn_tick = 0.0
	Sfx.play("orb_cast", -10.0)


func _update_burn(delta: float) -> void:
	burn_t -= delta
	_burn_tick -= delta
	if _burn_tick <= 0.0:
		_burn_tick = 0.4
		var d := burn_total / 5.0
		hp -= d
		flash(0.6, Color(1.0, 0.55, 0.2))
		if level():
			level().fx("effects/spark_hit", get_hurt_rect().get_center() + Vector2(randf_range(-5, 5), randf_range(-8, 4)), false, true)
		if Game.main:
			Game.main.popup_text(str(int(round(d))), get_hurt_rect().get_center() + Vector2(0, -10), Color(1, 0.6, 0.2))
		if hp <= 0.0 and not dead:
			die(Combat.make(self, 0.0, Vector2.ZERO, 0.0))


func on_hurt(_info: Dictionary) -> void:
	pass


## Chamado quando o cavaleiro apara um golpe deste inimigo com o Escudo.
func parried() -> void:
	if dead:
		return
	stun_t = 1.6
	set_state("stunned")
	velocity = Vector2(-facing * 120, -80)
	play("hurt", true)


func die(info: Dictionary) -> void:
	dead = true
	if Game.player and Game.player.has_method("on_enemy_killed"):
		Game.player.on_enemy_killed(self)
	remove_from_group("enemies")
	warn.visible = false
	set_state("dead")
	velocity = Vector2(info.kb.x * 0.6, -120)
	play("death", true)
	Sfx.play("enemy_death", -2.0)
	collision_layer = 0
	var lvl = level()
	if lvl:
		lvl.fx("effects/corruption_burst", get_hurt_rect().get_center(), false, false)
		lvl.spawn_coin_burst(global_position + Vector2(0, -12), coin_drop)
		lvl.add_shake(2.0)
		if is_elite:
			if randf() < 0.5 and Game.random_new_relic() != "":
				lvl.spawn_relic(global_position + Vector2(0, -20))
			elif Game.player and not Game.player.dead:
				# sem relíquia nova: recupera parte da vida
				Game.player.hp = minf(Game.player.max_hp, Game.player.hp + Game.player.max_hp * 0.3)
				Game.player.hp_changed.emit()
				lvl.fx("effects/spark_magic", Game.player.global_position + Vector2(0, -20), false, true)
			if Game.main:
				Game.main.popup_text("Elite derrotado!", global_position + Vector2(0, -50), Color(1, 0.85, 0.4), 9)
	on_death()


func on_death() -> void:
	pass


## Sombra suave embaixo dos pés (os voadores e as plantas penduradas não têm).
func _draw() -> void:
	if flying:
		return
	var w: float = clampf(hurt_size.x * 0.8, 8.0, 90.0)
	var n := 18
	var pts := PackedVector2Array()
	for i in n:
		var a := TAU * i / n
		pts.append(Vector2(cos(a) * w, sin(a) * 2.6 + 0.5))
	draw_colored_polygon(pts, Color(0, 0, 0, 0.25))
