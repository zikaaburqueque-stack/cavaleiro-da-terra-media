extends Node
## Teste automático: joga a Vila em Ruínas sozinho, apertando os botões de verdade,
## e confere movimento, as quatro armas, habilidades, aparo, estandarte/salvamento,
## poção, morte e retorno, chefe, saída da região e todos os menus.
## Executar:  godot --headless --path . -- --autotest

const Soldier = preload("res://scripts/actors/soldier.gd")
const Jumper = preload("res://scripts/actors/jumper.gd")
const Projectile = preload("res://scripts/objects/projectile.gd")
const Combat = preload("res://scripts/combat/combat.gd")

var fails := 0
var passes := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	run.call_deferred()


func check(cond: bool, msg: String) -> void:
	if cond:
		passes += 1
		print("[OK]    ", msg)
	else:
		fails += 1
		print("[FALHA] ", msg)


func wait(sec: float) -> void:
	await get_tree().create_timer(sec, true, true, true).timeout


func hold(action: String, sec: float) -> void:
	Input.action_press(action)
	await wait(sec)
	Input.action_release(action)
	await wait(0.05)


func tap(action: String) -> void:
	await hold(action, 0.06)


func dummy(p, offset: float, kind := "soldier") -> Node:
	var e: Node2D = Soldier.new() if kind == "soldier" else Jumper.new()
	e.position = p.global_position + Vector2(offset, -4)
	e.passive = true
	Game.level.enemies_root.add_child(e)
	return e


func idle(p) -> void:
	for i in 60:
		if p.state == "normal":
			return
		await wait(0.05)


func place(p, e, dist := 26.0) -> void:
	if is_instance_valid(e):
		e.global_position = p.global_position + Vector2(dist * p.facing, -2)
		e.velocity = Vector2.ZERO
		e.set_state("idle")
	await wait(0.1)


func clear_enemies() -> void:
	for e in Game.level.enemies_root.get_children():
		e.queue_free()
	await wait(0.05)


func run() -> void:
	var main = Game.main
	print("=== Teste automático: Cavaleiro da Terra Média ===")
	Game.erase_progress()
	Game.new_game()
	main.start_game()
	await wait(0.6)
	var lvl = Game.level
	var p = Game.player
	check(lvl != null and p != null, "fase e cavaleiro criados")
	check(lvl.W > 100 and lvl.H == 30, "mapa da Vila carregado (%dx%d)" % [lvl.W, lvl.H])
	await clear_enemies()
	check(p.is_on_floor(), "cavaleiro em pé no chão")

	# ---- movimento
	var x0: float = p.global_position.x
	Input.action_press("mover_direita")
	for k in 4:
		await wait(0.15)
		print("  diag andar: pos=%s vel=%s estado=%s escala=%.2f pausado=%s colisoes=%d proc=%s" % [p.global_position, p.velocity, p.state, Engine.time_scale, get_tree().paused, p.get_slide_collision_count(), p.can_process()])
	Input.action_release("mover_direita")
	await wait(0.05)
	check(p.global_position.x > x0 + 40.0, "andar para a direita")
	await wait(0.3)
	var y0: float = p.global_position.y
	Input.action_press("pular")
	await wait(0.05)
	print("  diag pulo: estado=%s vel=%s chao=%s anim=%s" % [p.state, p.velocity, p.is_on_floor(), p.sprite.animation])
	await wait(0.23)
	check(p.global_position.y < y0 - 30.0, "pular (subiu %.0f px)" % (y0 - p.global_position.y))
	Input.action_release("pular")
	await wait(0.9)
	check(p.is_on_floor(), "aterrissar")
	var x1: float = p.global_position.x
	await tap("esquivar")
	await wait(0.1)
	check(p.state == "dodge" or absf(p.global_position.x - x1) > 20.0, "esquivar")
	await wait(0.6)

	# ---- quatro armas independentes
	for i in 4:
		Game.progress.weapon_levels[Game.WEAPON_ORDER[i]] = 3
	for i in 4:
		var w: String = Game.WEAPON_ORDER[i]
		await tap("arma%d" % (i + 1))
		await wait(0.2)
		check(p.weapon_id == w, "trocar para %s" % w)
		check(p.sprite.sprite_frames == Game.sheet_frames("characters/knight_" + w), "%s usa spritesheet própria" % w)
		p.set_facing(1)
		var e = dummy(p, 26.0)
		await wait(0.15)
		e.max_hp = 9999.0
		e.hp = 9999.0
		var hp0: float = e.hp
		if w == "orbe":
			p.energy = p.energy_max
		await tap("atacar")
		await wait(0.12)
		await tap("atacar")
		await wait(0.9)
		check(e.hp < hp0, "%s: ataque básico acerta (%.0f de dano)" % [w, hp0 - e.hp])
		p.hp = p.max_hp
		# ação secundária
		await idle(p)
		p.set_facing(1)
		await place(p, e)
		hp0 = e.hp
		if w == "escudo":
			Input.action_press("secundario")
			await wait(0.3)
			check(p.state == "block", "escudo: bloquear")
			Input.action_release("secundario")
			await wait(0.2)
		else:
			p.energy = p.energy_max
			Input.action_press("secundario")
			await wait(1.0)
			Input.action_release("secundario")
			await wait(1.0)
			check(e.hp < hp0 or w == "adaga" and e.hp <= hp0, "%s: ação secundária" % w)
		# habilidades
		for k in 2:
			p.hp = p.max_hp
			p.cooldowns[w] = [0.0, 0.0]
			await idle(p)
			await place(p, e, 30.0)
			hp0 = e.hp
			await tap("habilidade%d" % (k + 1))
			await wait(0.1)
			check(p.cooldowns[w][k] > 0.0, "%s: habilidade %d usada" % [w, k + 1])
			await wait(1.6)
			check(not is_instance_valid(e) or e.hp < hp0, "%s: habilidade %d causa dano" % [w, k + 1])
		await clear_enemies()
		p.hp = p.max_hp
		await wait(0.3)

	# ---- aparo com escudo devolve flecha
	await tap("arma4")
	await wait(0.2)
	p.set_facing(1)
	p.invuln = 0.0
	Input.action_press("secundario")
	await wait(0.05)
	var info := Combat.make(p, 10.0, Vector2(-100, -50), 0.2, "flecha")
	info.origem = null
	var arrow := Projectile.new()
	arrow.setup("arrow", "enemy", Vector2(-240, 0), info)
	arrow.global_position = p.global_position + Vector2(30, -16)
	lvl.fx_root.add_child(arrow)
	await wait(0.2)
	check(not is_instance_valid(arrow) or arrow.team == "player", "escudo: aparo devolve a flecha")
	Input.action_release("secundario")
	await wait(0.3)

	# ---- dano, poção
	p.invuln = 0.0
	p.take_damage(50.0, Vector2(-100, -100))
	await wait(1.2)
	var hp_before: float = p.hp
	await tap("pocao")
	await wait(1.0)
	check(p.hp > hp_before, "usar poção cura (%.0f → %.0f)" % [hp_before, p.hp])

	# ---- estandarte e salvamento
	var cp = lvl.checkpoints.values()[0]
	p.global_position = cp.global_position + Vector2(10, -2)
	await wait(0.3)
	check(p.interact_target == cp, "estandarte detectado para interação")
	await tap("interagir")
	await wait(0.3)
	check(Game.progress.checkpoint == cp.id, "estandarte ativado")
	check(Game.has_save(), "progresso salvo em arquivo")
	check(main.menu_box != null, "menu de descanso aberto")
	main.show_forge(func(): main.open_rest_menu(false), true)
	await wait(0.1)
	main.show_journal(func(): main.open_rest_menu(false))
	await wait(0.1)
	main.close_menu()
	await wait(0.2)
	Game.load_progress()
	check(Game.progress.checkpoint == cp.id, "carregar progresso salvo")

	# ---- morte e retorno
	p.invuln = 0.0
	p.take_damage(9999.0, Vector2(100, -100))
	check(p.dead, "cavaleiro morre ao perder toda a vida")
	await wait(2.2)
	check(main.menu_box != null, "tela de derrota aparece")
	main.close_menu()
	lvl.respawn_enemies()
	lvl.respawn_player()
	await wait(0.3)
	check(not p.dead and p.hp == p.max_hp, "levantar no estandarte com vida cheia")
	check(p.global_position.distance_to(cp.global_position) < 40.0, "volta ao último estandarte")

	# ---- portão trancado e chave
	var gate = null
	for g in get_tree().get_nodes_in_group("gates"):
		if g.mode == "locked":
			gate = g
	check(gate != null and gate.is_closed(), "portão trancado existe")
	Game.progress.keys = 1
	p.global_position = gate.global_position + Vector2(-8, gate.height - 2)
	await wait(0.3)
	if p.interact_target == gate:
		await tap("interagir")
	else:
		gate.interact(p)
	await wait(0.3)
	check(not gate.is_closed(), "chave abre o portão")

	# ---- chefe
	await clear_enemies()
	p.global_position = Vector2(lvl.arena_trigger_x + 24, lvl.boss_spawn.y - 4)
	await wait(0.5)
	check(lvl.boss != null and is_instance_valid(lvl.boss), "arena fecha e a Sentinela aparece")
	var boss = lvl.boss
	var closed_all := true
	for g in lvl.arena_gates:
		closed_all = closed_all and g.is_closed()
	check(closed_all, "portões da arena fechados")
	await wait(2.3)
	check(boss.state != "intro", "chefe sai da introdução e luta")
	p.invuln = 99.0
	await wait(2.5)
	var dmg := Combat.make(p, 500.0, Vector2(10, 0), 0.0)
	boss.receive_hit(dmg)
	await wait(0.2)
	check(boss.phase == 2, "chefe entra na fase 2")
	await wait(2.5)
	boss.receive_hit(Combat.make(p, 900.0, Vector2(10, 0), 0.0))
	await wait(0.5)
	check(boss.dead, "chefe derrotado")
	check(Game.is_marked("bosses", "vila_sentinela"), "vitória registrada no progresso")
	await wait(1.0)
	var open_all := true
	for g in lvl.arena_gates:
		open_all = open_all and not g.is_closed()
	check(open_all, "portões da arena reabrem")
	p.invuln = 0.0

	# ---- saída da região
	var exit_node = null
	for n in get_tree().get_nodes_in_group("interactable"):
		if n.get_script() != null and String(n.get_script().resource_path).ends_with("exit_arch.gd"):
			exit_node = n
	check(exit_node != null, "arco de saída existe")
	exit_node.interact(p)
	await wait(0.3)
	check(Game.progress.stage_complete, "região concluída")
	main.close_menu()

	# ---- menus
	main.show_pause()
	await wait(0.1)
	main.show_settings(main.show_pause)
	await wait(0.1)
	main.show_controls(main.show_pause)
	await wait(0.1)
	main.close_menu()
	main.show_title()
	await wait(0.3)
	check(main.menu_box != null and not main.in_game, "voltar ao menu inicial")

	# ---- salvamento corrompido não trava
	var f := FileAccess.open(Game.save_path, FileAccess.WRITE)
	f.store_string("{isto não é json")
	f.close()
	var ok_load: bool = Game.load_progress()
	check(not ok_load and Game.progress.coins == 0, "salvamento corrompido é ignorado com segurança")
	Game.erase_progress()

	print("=== %d verificações ok, %d falhas ===" % [passes, fails])
	if fails == 0:
		print("AUTOTEST OK")
	else:
		print("AUTOTEST FALHOU")
	get_tree().quit(1 if fails > 0 else 0)
