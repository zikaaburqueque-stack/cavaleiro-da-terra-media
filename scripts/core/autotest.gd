extends Node
## Teste automático: joga a Vila em Ruínas sozinho, apertando os botões de verdade,
## e confere movimento, o Espadão e seus 10 níveis, moedas ilimitadas, estandarte/salvamento,
## poção, morte e retorno, chefe, saída da região e todos os menus.
## Executar:  godot --headless --path . -- --autotest

const Soldier = preload("res://scripts/actors/soldier.gd")
const Jumper = preload("res://scripts/actors/jumper.gd")
const RegionText = preload("res://scripts/data/region_text.gd")
const RegionData = preload("res://scripts/data/region_data.gd")
const ENEMY_SCRIPTS := {
	"Bruto": preload("res://scripts/actors/bruto.gd"),
	"Voador": preload("res://scripts/actors/flyer.gd"),
	"Guardião": preload("res://scripts/actors/shield_guard.gd"),
	"Verme": preload("res://scripts/actors/worm.gd"),
	"Soldado": preload("res://scripts/actors/soldier.gd"),
	"Arqueiro": preload("res://scripts/actors/archer.gd"),
	"Saltador": preload("res://scripts/actors/jumper.gd"),
	"Árvore": preload("res://scripts/actors/arvore.gd"),
	"Lobinho": preload("res://scripts/actors/lobinho.gd"),
}
const Combat = preload("res://scripts/combat/combat.gd")
const WeaponsDataT = preload("res://scripts/data/weapons_data.gd")
const Meta = preload("res://scripts/data/meta.gd")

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


## Espera em quadros de física (tempo de jogo), para o teste não depender da velocidade da máquina.
func wait(sec: float) -> void:
	for i in maxi(1, int(round(sec * 60.0))):
		await get_tree().physics_frame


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


## Observa os golpes que o Slime usa sozinho durante um tempo.
func watch(p, sec: float, e: Node = null) -> Dictionary:
	var seen := {}
	for i in int(sec / 0.03):
		# o empurrão dos golpes afasta o boneco de treino: traz de volta para perto
		if e != null and is_instance_valid(e) and p.state == "normal" and absf(e.global_position.x - p.global_position.x) > 44.0:
			e.global_position = p.global_position + Vector2(34.0 * p.facing, -2)
			e.velocity = Vector2.ZERO
		if p.weapon.cur != "":
			seen[p.weapon.cur] = true
		if p.state == "charge":
			seen["charge"] = true
		await wait(0.03)
	return seen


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


func _buy(main, prefix: String) -> void:
	for b in main.menu_box.find_children("*", "Button", true, false):
		if String(b.text).begins_with(prefix) and not b.disabled:
			b.pressed.emit()
			break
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
	await hold("mover_direita", 0.6)
	check(p.global_position.x > x0 + 40.0, "andar para a direita")
	await wait(0.3)
	var y0: float = p.global_position.y
	Input.action_press("pular")
	await wait(0.28)
	check(p.global_position.y < y0 - 30.0, "pular (subiu %.0f px)" % (y0 - p.global_position.y))
	Input.action_release("pular")
	await wait(0.9)
	check(p.is_on_floor(), "aterrissar")
	var x1: float = p.global_position.x
	await tap("esquivar")
	await wait(0.1)
	check(p.state == "dodge" or absf(p.global_position.x - x1) > 20.0, "esquivar")
	await wait(0.6)

	# ---- Espadão: 10 níveis, cada um libera um ataque novo
	var w := "espadao"
	check(Game.WEAPON_ORDER.size() == 1 and p.weapon_id == w, "só existe o Espadão")
	check(not InputMap.has_action("trocar_arma") and not InputMap.has_action("arma2"), "sem troca de armas")
	check(Game.MAX_WEAPON_LEVEL == 10 and WeaponsDataT.WEAPONS[w].niveis.size() == 10, "Espadão tem 10 níveis")
	var nomes := {}
	for n in WeaponsDataT.WEAPONS[w].niveis:
		nomes[String(n.nome)] = true
	check(nomes.size() == 10, "cada nível tem um ataque diferente")
	check(Meta.SHEETS["characters/knight_espadao"].frame_w == 144 and Meta.SHEETS["characters/knight_espadao"].anims.has("uppercut"), "herói é o Slime (folha nova com todos os golpes)")
	check(not Meta.SHEETS["characters/knight_espadao"].anims.has("air"), "sem animação de ataque aéreo")
	var hd = p.visual.get_node_or_null("SlimeHD")
	check(hd != null and p.sprite.self_modulate.a < 0.01, "Slime Guerreiro desenhado com a arte em alta definição")
	var SlimeArt = preload("res://scripts/data/slime_art.gd")
	var frames_ok := true
	for an in p.sprite.sprite_frames.get_animation_names():
		if not SlimeArt.MAP.has(an) or p.sprite.sprite_frames.get_frame_count(an) != SlimeArt.MAP[an].size():
			frames_ok = false
	check(frames_ok, "arte do Slime Guerreiro cobre todos os quadros de cada animação")
	check(not InputMap.has_action("atacar") and not InputMap.has_action("secundario"), "sem botões/teclas de ataque")
	var sold_probe = dummy(p, 300.0)
	await wait(0.1)
	var sold_art = sold_probe.visual.get_node_or_null("ArtHD")
	check(sold_art != null and sold_probe.sprite.self_modulate.a < 0.01, "Soldado Corrompido com a arte nova em alta definição")
	sold_probe.queue_free()
	var arch_probe = ENEMY_SCRIPTS["Arqueiro"].new()
	arch_probe.position = p.global_position + Vector2(320, -4)
	Game.level.enemies_root.add_child(arch_probe)
	await wait(0.1)
	check(arch_probe.visual.get_node_or_null("ArtHD") != null, "Arqueiro Corrompido com a arte nova em alta definição")
	arch_probe.queue_free()
	for nm in ["Saltador", "Bruto", "Voador", "Guardião", "Verme", "Árvore", "Lobinho"]:
		var pr2 = ENEMY_SCRIPTS[nm].new()
		pr2.position = p.global_position + Vector2(320, -4)
		Game.level.enemies_root.add_child(pr2)
		await wait(0.1)
		check(pr2.visual.get_node_or_null("ArtHD") != null, "%s com a arte nova em alta definição" % nm)
		pr2.queue_free()
	check(Game.auto_attack, "ataque automático ligado")
	# lugar aberto, longe das paredes (os golpes de avanço andam bastante)
	p.global_position = Game.level.spawn_point + Vector2(120, -4)
	p.velocity = Vector2.ZERO
	await wait(0.3)
	p.set_facing(1)
	var e = dummy(p, 200.0)
	await wait(0.15)
	e.max_hp = 99999.0
	e.hp = 99999.0
	var hp0: float = e.hp
	# longe: não ataca o vento
	Game.progress.weapon_levels[w] = 1
	e.global_position = p.global_position + Vector2(200, -2)
	await wait(0.6)
	check(p.state == "normal" and e.hp == hp0, "sem inimigo perto, não ataca")
	# Nv1 — Corte Leve automático (e vira para o inimigo atrás dele)
	p.set_facing(1)
	await place(p, e, -34.0)
	var seen := await watch(p, 1.4)
	check(e.hp < hp0, "Nv1: ataca sozinho quando o inimigo chega perto (%.0f de dano)" % (hp0 - e.hp))
	check(p.facing == -1, "vira para o inimigo que está atrás")
	check(seen.has("atk1") and not seen.has("heavy") and not seen.has("atk2"), "Nv1 só usa o Corte Leve (%s)" % str(seen.keys()))
	# sem ataque aéreo
	await idle(p)
	await place(p, e, 34.0 * p.facing)
	Input.action_press("pular")
	await wait(0.15)
	Input.action_release("pular")
	await wait(0.05)
	check(p.state == "normal" and not p.is_on_floor(), "sem ataque aéreo (no ar não ataca)")
	await wait(0.9)
	# Nv2 — Golpe Pesado entra na rodada
	Game.progress.weapon_levels[w] = 2
	await idle(p)
	await place(p, e, 34.0 * p.facing)
	seen = await watch(p, 2.4, e)
	check(seen.has("heavy"), "Nv2: Golpe Pesado entra no ataque automático")
	# Nv3 — Combo Triplo
	Game.progress.weapon_levels[w] = 3
	seen = await watch(p, 3.0, e)
	check(seen.has("atk2") and seen.has("atk3"), "Nv3: Combo Triplo automático (atk1 → atk2 → atk3)")
	# Nv4 — Contra-Golpe depois da esquiva
	Game.progress.weapon_levels[w] = 4
	await idle(p)
	await wait(0.4)
	await place(p, e, 34.0 * p.facing)
	p._start_dodge()
	seen = await watch(p, 0.9)
	check(seen.has("counter"), "Nv4: depois da esquiva sai o Contra-Golpe sozinho")
	# Nv5 — Ataque Carregado
	Game.progress.weapon_levels[w] = 5
	await idle(p)
	await place(p, e, 34.0 * p.facing)
	seen = await watch(p, 4.0, e)
	check(seen.has("charge") and seen.has("charge_rel"), "Nv5: carrega e solta o Ataque Carregado sozinho")
	# Nv8 — Corte Ascendente
	Game.progress.weapon_levels[w] = 7
	await place(p, e, 34.0 * p.facing)
	seen = await watch(p, 3.0, e)
	check(not seen.has("uppercut"), "Corte Ascendente só a partir do Nv8")
	Game.progress.weapon_levels[w] = 8
	seen = await watch(p, 4.5, e)
	check(seen.has("uppercut"), "Nv8: Corte Ascendente no ataque automático")
	# habilidades automáticas: Nv6 Impacto no Chão, Nv7 Investida, Nv9 Redemoinho, Nv10 Lâmina Colossal
	Game.progress.weapon_levels[w] = 5
	p.cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	await place(p, e, 34.0 * p.facing)
	seen = await watch(p, 3.0)
	check(not seen.has("ab1") and not seen.has("ab4"), "golpes especiais bloqueados antes do nível certo")
	var dmg_lv1: float = p.damage_mult()
	Game.progress.weapon_levels[w] = 10
	check(p.damage_mult() > dmg_lv1, "nível 10 aumenta o dano (x%.2f)" % p.damage_mult())
	# Investida Gelatinosa: inimigo um pouco longe
	await idle(p)
	p.cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	p.global_position = Game.level.spawn_point + Vector2(120, -4)
	p.set_facing(1)
	await wait(0.2)
	await place(p, e, 100.0)
	hp0 = e.hp
	seen = await watch(p, 1.6)
	check(seen.has("ab2") and e.hp < hp0, "Nv7: Investida Gelatinosa alcança o inimigo longe (%.0f)" % (hp0 - e.hp))
	# Redemoinho: dois inimigos perto
	await idle(p)
	var e2 = dummy(p, -30.0)
	e2.max_hp = 99999.0
	e2.hp = 99999.0
	p.cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	await place(p, e, 30.0 * p.facing)
	seen = await watch(p, 2.5)
	check(seen.has("ab3") or seen.has("ab1"), "Nv9/Nv6: Redemoinho ou Impacto no Chão com inimigos em volta (%s)" % str(seen.keys()))
	# Lâmina Colossal: três ou mais na tela
	await idle(p)
	var e3 = dummy(p, 60.0)
	e3.max_hp = 99999.0
	e3.hp = 99999.0
	p.cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	hp0 = e.hp
	seen = await watch(p, 3.0)
	check(seen.has("ab4") and e.hp < hp0, "Nv10: Lâmina Colossal com vários inimigos na tela (%.0f)" % (hp0 - e.hp))
	await wait(2.5)
	check(p.state != "ability", "Lâmina Colossal termina (o slime não fica preso no golpe)")
	e2.queue_free()
	e3.queue_free()
	# Impacto no Chão aparece na rodada
	p.cooldowns[w] = [99.0, 99.0, 99.0, 99.0]
	p.cooldowns[w][0] = 0.0
	await idle(p)
	await place(p, e, 30.0 * p.facing)
	seen = await watch(p, 5.0, e)
	check(seen.has("ab1"), "Nv6: Impacto no Chão aparece na rodada automática")
	p.cooldowns[w] = [0.0, 0.0, 0.0, 0.0]
	await idle(p)
	check(p.state == "normal" and p.is_on_floor(), "volta ao normal depois dos golpes")

	# ---- aparar, combo final e fúria
	await idle(p)
	await place(p, e, 30.0)
	p.fury = 0.0
	p.fury_t = 0.0
	p._start_dodge()
	var pr: String = p.receive_hit(Combat.make(e, 10.0, Vector2(80, -60), 0.2))
	check(pr == "aparado" and e.state == "stunned", "esquivar na hora certa apara o golpe (%s)" % pr)
	check(p.fury >= 20.0, "aparar enche a fúria")
	await idle(p)
	await place(p, e, 30.0)
	hp0 = e.hp
	p.weapon.start_attack("atk3")
	p.weapon.start_finisher()
	check(p.weapon.atk.get("finalizador_ativo", false), "combo triplo + secundário vira golpe final")
	await wait(0.8)
	check(e.hp < hp0, "golpe final do combo causa dano (%.0f)" % (hp0 - e.hp))
	await idle(p)
	p.fury = 98.0
	p.add_fury(5.0)
	check(p.fury_t > 0.0, "fúria cheia ativa o modo Fúria")
	var fm: float = p.damage_mult()
	p.fury_t = 0.0
	check(fm > p.damage_mult(), "Fúria aumenta o dano")
	await clear_enemies()
	p.hp = p.max_hp

	# ---- pulo duplo
	Game.progress.double_jump = true
	await idle(p)
	Input.action_press("pular")
	await wait(0.1)
	Input.action_release("pular")
	await wait(0.25)
	var vy_before: float = p.velocity.y
	Input.action_press("pular")
	await wait(0.04)
	check(p.velocity.y < -250.0 and vy_before > -200.0, "pulo duplo no ar (%.0f → %.0f)" % [vy_before, p.velocity.y])
	Input.action_release("pular")
	await wait(1.2)
	Game.progress.double_jump = false

	# ---- relíquias
	var rel := Game.random_new_relic()
	check(rel != "", "sorteio de relíquia nova (%s)" % rel)
	Game.level.spawn_relic(p.global_position + Vector2(0, -20))
	await wait(1.2)
	check(Game.progress.relics.size() >= 1, "pegar relíquia (%s)" % str(Game.progress.relics))
	Game.progress.relics = ["faminta"]
	Game.progress.relics_on = []
	await wait(0.2)

	# ---- controles de toque (celular)
	Game.settings.touch_controls = 1
	await wait(0.1)
	check(main.touch.root_node.visible, "controles de toque aparecem no celular")
	await idle(p)
	# os golpes de avanço levaram o slime até uma parede: volta para um lugar aberto
	p.global_position = Game.level.checkpoints.values()[0].global_position + Vector2(10, -2)
	p.velocity = Vector2.ZERO
	await wait(0.3)
	var tx0: float = p.global_position.x
	var t_ev := InputEventScreenTouch.new()
	t_ev.index = 3
	# posição na tela real (o jogo é desenhado em 480x270 e esticado para a janela)
	t_ev.position = get_viewport().get_final_transform() * main.touch._stick_origin
	t_ev.pressed = true
	Input.parse_input_event(t_ev)
	await wait(0.05)
	# analógico fixo: arrastar o dedo para a direita anda
	var dr_ev := InputEventScreenDrag.new()
	dr_ev.index = 3
	dr_ev.position = get_viewport().get_final_transform() * (main.touch._stick_origin + Vector2(30, 0))
	Input.parse_input_event(dr_ev)
	await wait(0.5)
	check(p.global_position.x > tx0 + 20.0, "analógico de toque anda (%.0f px)" % (p.global_position.x - tx0))
	t_ev = t_ev.duplicate()
	t_ev.pressed = false
	Input.parse_input_event(t_ev)
	await wait(0.2)
	check(not Input.is_action_pressed("mover_direita"), "soltar o analógico para o herói")
	var btn = null
	for b in main.touch.buttons:
		if b.action == "atacar" or b.action == "secundario":
			btn = b
	check(btn == null and main.touch.ents.has("pular") and main.touch.ents.has("interagir") and main.touch.ents.has("esquivar"), "celular: joystick, pular, esquivar, interagir e poção — sem botões de bater")
	var pot_ev := InputEventScreenTouch.new()
	pot_ev.index = 3
	pot_ev.pressed = true
	pot_ev.position = get_viewport().get_final_transform() * main.touch.POTION_POS
	Input.parse_input_event(pot_ev)
	await wait(0.05)
	check(main.touch._stick_index == -1, "toque no botão da poção (F) não vira analógico")
	pot_ev = pot_ev.duplicate()
	pot_ev.pressed = false
	Input.parse_input_event(pot_ev)
	await wait(0.05)
	check(not main.touch.ents.has("habilidade1") and not main.touch.ents.has("_habilidades"), "celular sem botões de habilidades")
	main.touch.start_edit()
	check(get_tree().paused and main.touch.editing, "editor de botões abre e pausa o jogo")
	main.touch._move_to("pular", Vector2(400, 200))
	main.touch.stop_edit()
	check(not get_tree().paused and main.touch.ents.pular.b.action == "pular", "editor de botões fecha e os botões voltam a funcionar")
	main.touch.reset_layout()
	var tag_ok := false
	for t in main.touch.key_tags:
		if t[0] == "interagir" and t[1].text == Game.primary_key_name("interagir"):
			tag_ok = true
	check(tag_ok, "botão de interagir mostra a tecla do aviso (%s)" % Game.primary_key_name("interagir"))
	Game.settings.touch_controls = 2
	await wait(0.1)
	check(not main.touch.root_node.visible, "controles de toque somem quando desligados")
	Game.settings.touch_controls = 0

	# ---- moedas ilimitadas
	var c0 := int(Game.progress.coins)
	Game.add_coins(-50)
	check(Game.INFINITE_COINS and int(Game.progress.coins) == c0, "moedas ilimitadas")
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
	Game.progress.weapon_levels["espadao"] = 1
	main.show_forge(func(): main.open_rest_menu(false), true)
	await wait(0.1)
	var up_btn = null
	for b in main.menu_box.find_children("*", "Button", true, false):
		if String(b.text).begins_with("Melhorar"):
			up_btn = b
	check(up_btn != null and not up_btn.disabled, "forja permite melhorar de graça")
	if up_btn:
		up_btn.pressed.emit()
		await wait(0.1)
	check(Game.weapon_level("espadao") == 2, "forja sobe o Espadão de nível")
	# ---- loja do mercador
	var mhp: float = p.max_hp
	var pmax: int = Game.potions_max()
	main.show_shop(func(): main.open_rest_menu(false), "armaduras")
	await wait(0.1)
	await _buy(main, "Comprar")
	check(Game.progress.armor != "ferro", "loja: comprar e equipar espadão (%s)" % Game.progress.armor)
	check(p.sheet_key == Game.knight_sheet() and p.sheet_key != "characters/knight_espadao", "espadão da loja muda o visual")
	main.show_shop(func(): main.open_rest_menu(false), "pocoes")
	await wait(0.1)
	await _buy(main, "Comprar")
	check(Game.potions_max() == pmax + 1, "loja: frasco extra (%d poções)" % Game.potions_max())
	main.show_shop(func(): main.open_rest_menu(false), "melhorias")
	await wait(0.1)
	await _buy(main, "Comprar")
	check(p.max_hp > mhp, "loja: vigor aumenta a vida máxima (%.0f)" % p.max_hp)
	check(Game.INFINITE_COINS, "compras não gastam moedas (ilimitadas)")
	check(Game.sword_damage() > 1.0 and Game.sword_ability() > Game.sword_damage() and Game.sword_cooldown() < 1.0, "espadão da loja: mais dano, habilidades melhores e recarga menor")
	main.show_sign(null, "teste de placa")
	main.show_journal(func(): main.open_rest_menu(false))
	check(not main.sign_box.visible, "placa some quando um menu abre")
	await wait(0.1)
	Game.progress.relics = ["brasa", "olho", "presa"]
	main.show_relics(func(): main.open_rest_menu(false), true)
	await wait(0.1)
	await _buy(main, "Equipar")
	check(Game.progress.relics_on.size() == 1, "equipar relíquia no estandarte")
	Game.progress.relics_on = []
	main.close_menu()
	await wait(0.2)
	Game.load_progress()
	check(Game.progress.checkpoint == cp.id, "carregar progresso salvo")
	lvl.respawn_enemies(cp.global_position)
	await wait(0.1)
	var near_cp := 0
	for en in lvl.enemies_root.get_children():
		if not en.is_queued_for_deletion() and en.global_position.distance_to(cp.global_position) < lvl.SAFE_RADIUS - 20.0:
			near_cp += 1
	check(near_cp == 0, "nenhum inimigo renasce perto do estandarte")

	# ---- passivas das armaduras
	var armor0: String = Game.progress.armor
	Game.progress.armor = "ferro"
	var mhp_base: float = Game.max_hp()
	var pot_base: int = Game.potions_max()
	Game.progress.armor = "real"
	check(Game.max_hp() == mhp_base + 20.0 and Game.potions_max() == pot_base + 1, "Bênção Real: +20 de vida e +1 poção")
	Game.progress.armor = "bronze"
	p.weapon.cur = "atk1"
	var bronze_dmg: float = p.weapon.make_info(10.0, Vector2.ZERO, 0.0).dano
	Game.progress.armor = "ferro"
	var plain_dmg: float = p.weapon.make_info(10.0, Vector2.ZERO, 0.0).dano
	p.weapon.cur = ""
	check(bronze_dmg > plain_dmg * 1.05, "Luz do Amanhecer: golpes mais fortes")
	p.apply_shop()
	p.hp = p.max_hp - 30.0
	p._calm_t = 10.0
	await wait(0.6)
	check(p.hp > p.max_hp - 30.0, "Fôlego do Viajante: recupera vida fora de combate")
	Game.progress.armor = "negra"
	var thorn_e = dummy(p, 24.0)
	await wait(0.1)
	var thp: float = thorn_e.hp
	p.invuln = 0.0
	p.receive_hit(Combat.make(thorn_e, 10.0, Vector2(50, -50), 0.2))
	check(thorn_e.hp < thp, "Espinhos Negros: devolve dano a quem acerta de perto")
	thorn_e.queue_free()
	Game.progress.armor = armor0
	p.apply_shop()
	p.invuln = 1.0
	await wait(0.6)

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
	check(exit_node.next_region() == "floresta" and lvl.boss_already_defeated(), "Vila: saída leva à Floresta dos Antigos")

	# ---- todos os inimigos: cada um luta de verdade por alguns segundos (testa a IA e os golpes)
	main.close_menu()
	p.global_position = lvl.spawn_point + Vector2(120, -4)
	await wait(0.5)
	Game.auto_attack = false  # aqui o teste quer ver a IA do inimigo, sem o Slime bater nele
	for en in ENEMY_SCRIPTS.keys():
		await clear_enemies()
		p.invuln = 99.0
		p.hp = p.max_hp
		var foe = ENEMY_SCRIPTS[en].new()
		foe.position = p.global_position + Vector2(60, -30)
		lvl.enemies_root.add_child(foe)
		await wait(3.0)
		check(is_instance_valid(foe) and foe.state != "", "%s: IA funcionando (estado %s)" % [en, foe.state])
		var hp_e: float = foe.hp
		foe.state = "chase"
		foe.receive_hit(Combat.make(p, 5.0, Vector2(10, 0), 0.5, "impacto"))
		check(foe.hp < hp_e or foe.state == "hidden", "%s: recebe dano" % en)
		foe.receive_hit(Combat.make(p, 999.0, Vector2(10, 0), 0.5, "impacto"))
		await wait(0.3)
		check(not is_instance_valid(foe) or foe.dead or foe.state == "hidden", "%s: pode ser derrotado" % en)
	await clear_enemies()
	p.invuln = 0.0
	Game.auto_attack = true

	# ---- regiões 2 a 6: mapa, inimigos, chefe e saída
	for ri in range(1, RegionText.ORDER.size()):
		var rname: String = RegionText.ORDER[ri]
		main.go_to_region(rname)
		await wait(2.0)
		lvl = Game.level
		p = Game.player
		check(lvl != null and lvl.region == rname, "%s: região carregada" % RegionText.REGION_NAMES[rname])
		if rname == "floresta":
			await _floresta_nova(lvl)
		if rname == "terras":
			var spikes := 0
			for r in lvl.H:
				for c in lvl.W:
					if lvl.cell(c, r) == "^":
						spikes += 1
			var chests := 0
			for en in lvl.entities.get_children():
				if en.has_method("get_prompt") and en.get("coins") != null:
					chests += 1
			check(spikes <= 16 and chests >= 4, "Terras Cinzentas nova: poucos espinhos (%d) e vários baús (%d)" % [spikes, chests])
			check(Game.tex("res://assets/backgrounds/terras_sky.png").get_width() == 1024, "Terras Cinzentas: céu largo, um sol só")
		check(p != null and not p.dead, "%s: herói entra na região" % rname)
		check(lvl.enemy_spawns.size() >= 6, "%s: %d inimigos posicionados à mão" % [rname, lvl.enemy_spawns.size()])
		check(lvl.checkpoints.size() >= 1, "%s: tem estandarte" % rname)
		await wait(2.0)
		p.invuln = 99.0
		var cfg: Dictionary = RegionData.REGIONS[rname].chefe
		if cfg.has("flag"):
			await clear_enemies()
			p.global_position = Vector2(lvl.arena_trigger_x + 24, lvl.boss_spawn.y - 4)
			await wait(0.6)
			var bs = lvl.boss
			check(bs != null and is_instance_valid(bs), "%s: chefe aparece (%s)" % [rname, bs.display_name if bs else "?"])
			if rname == "floresta":
				check(bs != null and bs.display_name == "Bruxa do Lamento", "Floresta: o chefe agora é a Bruxa do Lamento")
			await wait(3.0)
			for k in 5:
				await wait(1.2)
				if is_instance_valid(bs) and not bs.dead and bs.state != "intro":
					var hit_i := Combat.make(p, bs.max_hp * 0.12, Vector2(10, 0), 0.0, "impacto")
					hit_i.imparavel = true
					bs.receive_hit(hit_i)
			check(is_instance_valid(bs) and bs.phase == 2, "%s: chefe chega à fase 2" % rname)
			await wait(3.0)
			for k2 in 3:
				if is_instance_valid(bs) and not bs.dead:
					var kill := Combat.make(p, 99999.0, Vector2(10, 0), 0.0, "impacto")
					kill.imparavel = true
					if bs.state == "intro" or bs.state == "roar":
						await wait(1.5)
					bs.receive_hit(kill)
			await wait(1.0)
			check(Game.is_marked("bosses", String(cfg.flag)), "%s: chefe derrotado e registrado" % rname)
		else:
			# regiões sem chefe: o elevador funciona (Minas) e a saída está liberada
			for el in lvl.entities.get_children():
				if el is AnimatableBody2D:
					var y0e: float = el.position.y
					await wait(2.5)
					check(absf(el.position.y - y0e) > 8.0, "%s: elevador se move" % rname)
					break
		check(lvl.boss_already_defeated(), "%s: saída liberada" % rname)
		p.invuln = 0.0
	# ---- final do jogo
	var ex = null
	for n in get_tree().get_nodes_in_group("interactable"):
		if n.get_script() != null and String(n.get_script().resource_path).ends_with("exit_arch.gd"):
			ex = n
	check(ex != null and ex.next_region() == "", "Santuário: arco final encerra a jornada")
	if ex:
		ex.interact(p)
	await wait(0.3)
	check(main.menu_box != null and Game.progress.stage_complete, "tela final do jogo")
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

	# ---- arena de desafio
	main.start_arena()
	await wait(4.0)
	var ch = main.level.challenge if main.level else null
	check(Game.challenge and ch != null and int(ch.wave) >= 1, "arena de desafio começa a primeira onda")
	check(ch != null and ch.alive() > 0, "arena: inimigos da onda entram")
	if ch:
		for en2 in main.level.enemies_root.get_children():
			if not en2.dead:
				en2.receive_hit(Combat.make(Game.player, 99999.0, Vector2(10, -10), 0.0))
		await wait(4.0)
		check(int(ch.wave) >= 2 and int(Game.settings.arena_best) >= 1, "arena: vencer a onda chama a próxima e guarda o recorde")
	main.on_player_died()
	await wait(0.1)
	check(main.menu_box != null, "arena: tela de fim do desafio")
	main.show_title()
	await wait(0.3)
	check(not Game.challenge, "sair da arena volta ao jogo normal")

	# ---- modo pesadelo
	Game.progress.weapon_levels["espadao"] = 4
	Game.start_nightmare()
	check(Game.nightmare() and Game.weapon_level("espadao") == 4 and Game.progress.region == "vila", "modo Pesadelo recomeça mantendo a espada")
	main.start_game()
	await wait(0.5)
	var nm_ok := false
	for en3 in main.level.enemies_root.get_children():
		if en3.dmg_mult >= 1.5:
			nm_ok = true
	check(nm_ok, "modo Pesadelo deixa os inimigos mais fortes")
	main.show_title()
	await wait(0.3)
	Game.progress.pesadelo = false

	# ---- salvamento corrompido não trava
	var f := FileAccess.open(Game.save_path, FileAccess.WRITE)
	f.store_string("{isto não é json")
	f.close()
	var fv := FileAccess.open(Game.save_path, FileAccess.WRITE)
	fv.store_string(JSON.stringify({"bosses": ["vila_sentinela", "floresta_fera"], "double_jump": false, "region": "minas"}))
	fv.close()
	Game.load_progress()
	check(Game.progress.double_jump, "save antigo que já venceu a Fera ganha o pulo duplo")
	f = FileAccess.open(Game.save_path, FileAccess.WRITE)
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



## Floresta no estilo da arte de referência: cachoeiras, fragmentos (missão), plantas, fadinha,
## minimapa e nível do herói.
func _floresta_nova(lvl) -> void:
	var p = Game.player
	var wfs := 0
	var fairies := 0
	for n in lvl.get_children():
		if n.get_script() == preload("res://scripts/objects/waterfall.gd"):
			wfs += 1
		if n.get_script() == preload("res://scripts/objects/fairy.gd"):
			fairies += 1
	check(wfs >= 4, "Floresta: cachoeiras animadas (%d)" % wfs)
	check(fairies == 1, "fadinha companheira acompanha o Slime")
	var plants := 0
	for sp in lvl.enemy_spawns:
		if sp.tipo == "Q":
			plants += 1
	check(plants >= 4, "Floresta: plantas cuspideiras posicionadas (%d)" % plants)
	check(Game.fragments_total("floresta") == 4 and lvl.fragment_cells.size() == 4, "Floresta: 4 Fragmentos da Luz no mapa")
	var m: Dictionary = Game.mission("floresta")
	check(String(m.titulo) == "Fragmentos da Luz", "painel de missão: Fragmentos da Luz (%s)" % m.desc)
	await wait(0.1)
	check(Game.main.hud._map_region == "floresta" and Game.main.hud._map_tex != null, "HUD desenha o minimapa da Floresta")
	# pegar os 4 fragmentos completa a missão e dá vida máxima
	var mhp: float = Game.max_hp()
	var got := 0
	for pk in lvl.entities.get_children():
		if pk.get("kind") == "fragment":
			p.global_position = pk.global_position + Vector2(0, 14)
			p.velocity = Vector2.ZERO
			await wait(0.15)
			got += 1
	await wait(0.2)
	check(Game.fragments_found("floresta") == 4, "pegar os fragmentos (%d/4)" % Game.fragments_found("floresta"))
	check(Game.max_hp() >= mhp + 25.0, "missão cumprida: +25 de vida máxima")
	if Game.main:
		Game.main.close_menu()
	# planta cospe semente
	var Plant = preload("res://scripts/actors/plant.gd")
	var pl = Plant.new()
	pl.position = p.global_position + Vector2(90, -30)
	lvl.enemies_root.add_child(pl)
	await wait(0.05)
	check(pl.visual.get_node_or_null("ArtHD") != null, "Planta Cuspideira com a arte nova em alta definição")
	var seeds := false
	for i in 60:
		await wait(0.05)
		for pr in lvl.fx_root.get_children():
			if pr.get("kind") == "seed":
				seeds = true
		if seeds:
			break
	check(seeds, "planta cospe sementes no herói")
	pl.queue_free()
	# nível do herói
	var lv0: int = Game.hero_level()
	var hp0: float = Game.max_hp()
	Game.add_xp(Game.xp_needed(lv0))
	check(Game.hero_level() == lv0 + 1 and Game.max_hp() > hp0, "nível do herói sobe com experiência (Nv %d)" % Game.hero_level())

