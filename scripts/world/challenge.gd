extends Node
## Arena de Desafio: ondas de inimigos cada vez maiores. Entre as ondas o herói recupera
## um pouco de vida. O recorde de ondas fica salvo nas configurações.

const T := 16
var wave := 0
var _wait := 2.5
var _spawning: Array = []  # inimigos ainda por entrar nesta onda
var _spawn_t := 0.0


func lvl() -> Node:
	return get_parent()


func alive() -> int:
	var n := 0
	for e in lvl().enemies_root.get_children():
		if not e.is_queued_for_deletion() and not e.dead:
			n += 1
	return n


func _physics_process(delta: float) -> void:
	if Game.player == null or Game.player.dead:
		return
	if not _spawning.is_empty():
		_spawn_t -= delta
		if _spawn_t <= 0.0:
			_spawn_t = 0.35
			_spawn_one(String(_spawning.pop_back()))
		return
	if alive() == 0:
		_wait -= delta
		if _wait <= 0.0:
			_next_wave()


func _pool() -> Array:
	var pool := ["J", "S"]
	if wave >= 2:
		pool.append("A")
	if wave >= 3:
		pool += ["V", "W"]
	if wave >= 5:
		pool += ["K", "M"]
	return pool


func _next_wave() -> void:
	if wave > 0:
		if wave > int(Game.settings.get("arena_best", 0)):
			Game.settings.arena_best = wave
			Game.save_settings()
		var p = Game.player
		p.hp = minf(p.max_hp, p.hp + p.max_hp * 0.2)
		p.hp_changed.emit()
	wave += 1
	_wait = 2.5
	var n := mini(2 + wave, 12)
	var pool := _pool()
	_spawning = []
	for i in n:
		_spawning.append(pool[randi() % pool.size()])
	Sfx.play("telegraph", -2.0)
	if Game.main:
		Game.main.toast("Onda %d" % wave, 1.6)


func _spawn_one(tipo: String) -> void:
	var L = lvl()
	var e: Node2D = L.make_enemy(tipo)
	var w: float = L.W * T
	var px: float = Game.player.global_position.x
	# nasce longe do jogador, de um dos lados da arena
	var x := randf_range(3 * T, w * 0.3) if px > w * 0.5 else randf_range(w * 0.7, w - 3 * T)
	var y: float = 24 * T if tipo != "V" else 15 * T
	e.position = Vector2(x, y)
	L.enemies_root.add_child(e)
	var hp_mult := 1.0 + 0.1 * float(wave - 1)
	e.max_hp *= hp_mult
	e.hp = e.max_hp
	if wave >= 4 and randf() < 0.08 + 0.02 * wave:
		e.make_elite()
	L.fx("effects/corruption_burst", e.position + Vector2(0, -16), false, false)
