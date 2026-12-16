extends Node2D
## Controla as telas do jogo: menu inicial, escolha de estilo, jogo, pausa, descanso, forja,
## diário, configurações, controles, derrota e fim de etapa. Também mostra avisos e textos.

const UI = preload("res://scripts/ui/ui_kit.gd")
const Hud = preload("res://scripts/ui/hud.gd")
const Level = preload("res://scripts/world/level.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const RegionText = preload("res://scripts/data/region_text.gd")
const RegionData = preload("res://scripts/data/region_data.gd")
const ShopData = preload("res://scripts/data/shop_data.gd")
const RelicData = preload("res://scripts/data/relic_data.gd")
const Autotest = preload("res://scripts/core/autotest.gd")
const SlimeArt = preload("res://scripts/data/slime_art.gd")
const TouchControls = preload("res://scripts/ui/touch_controls.gd")

var ui_layer: CanvasLayer
var root: Control
var hud: Control
var menu_box: Control = null
var _active_tab_btn: Button = null
var sign_box: PanelContainer
var sign_label: Label
var _sign_owner: Node = null
var toast_label: Label
var _toast_t := 0.0
var level: Node2D = null
var in_game := false
var _menu_stack: Array = []
var _rebinding := ""
var _rebind_label: Label = null
var _title_bg: Node2D = null
var touch: CanvasLayer


func _ready() -> void:
	Game.main = self
	process_mode = Node.PROCESS_MODE_ALWAYS
	ui_layer = CanvasLayer.new()
	ui_layer.layer = 10
	add_child(ui_layer)
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = UI.theme()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui_layer.add_child(root)
	hud = Hud.new()
	hud.visible = false
	root.add_child(hud)
	_build_sign_box()
	touch = TouchControls.new()
	add_child(touch)
	toast_label = UI.label("", 9, Color(1, 0.93, 0.75))
	toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast_label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toast_label.position = Vector2(-200, 48)
	toast_label.size = Vector2(400, 20)
	toast_label.modulate.a = 0.0
	root.add_child(toast_label)
	if Game.autotest:
		var at := Autotest.new()
		add_child(at)
		return
	show_title()


func _process(delta: float) -> void:
	if _toast_t > 0.0:
		_toast_t -= delta
		toast_label.modulate.a = clampf(_toast_t * 2.0, 0.0, 1.0)
	if in_game and level and not Game.autotest:
		Game.progress.playtime = float(Game.progress.playtime) + delta


func _unhandled_input(event: InputEvent) -> void:
	if _rebinding != "":
		if event is InputEventKey and event.pressed and not event.echo:
			if event.physical_keycode != KEY_ESCAPE:
				Game.rebind(_rebinding, event.physical_keycode)
			_rebinding = ""
			get_viewport().set_input_as_handled()
			show_controls()
		return
	if event.is_action_pressed("pausar"):
		if in_game and menu_box == null and Game.player and not Game.player.dead:
			show_pause()
			get_viewport().set_input_as_handled()
		elif menu_box != null and in_game:
			_back()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("ui_cancel") and menu_box != null and _menu_stack.size() > 0:
		_back()
		get_viewport().set_input_as_handled()


# ------------------------------------------------------------------ utilitários de menu
func _clear_menu() -> void:
	if menu_box != null:
		menu_box.queue_free()
	menu_box = null


func _open(box: Control, back_cb := Callable()) -> void:
	_clear_menu()
	hide_sign(null)
	menu_box = box
	root.add_child(box)
	if back_cb.is_valid():
		_menu_stack.append(back_cb)
	# foco no primeiro botão para jogar com teclado/controle
	var first := _first_button(box)
	if first:
		first.call_deferred("grab_focus")


func _first_button(n: Node) -> Button:
	for c in n.get_children():
		if c is Button and not c.disabled:
			return c
		var b := _first_button(c)
		if b:
			return b
	return null


func _back() -> void:
	Sfx.play("ui_back")
	if _menu_stack.size() > 0:
		var cb: Callable = _menu_stack.pop_back()
		cb.call()
	else:
		close_menu()


func close_menu() -> void:
	_clear_menu()
	_menu_stack.clear()
	if in_game:
		get_tree().paused = false
		if Game.player:
			Game.player.input_enabled = true


func _centered_panel(min_w := 220.0) -> Array:
	var shade := ColorRect.new()
	shade.color = Color(0.02, 0.01, 0.03, 0.55)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	center.set_anchors_preset(Control.PRESET_FULL_RECT)
	shade.add_child(center)
	var p := UI.panel()
	p.custom_minimum_size = Vector2(min_w, 0)
	center.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	p.add_child(v)
	return [shade, v]


func _title_label(text: String, size := 14) -> Label:
	var l := UI.label(text, size, UI.GOLD, true)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


# ------------------------------------------------------------------ tela inicial
## Arena de Desafio: ondas de inimigos sem fim, usando a espada e as melhorias do jogo salvo.
func start_arena() -> void:
	if not (Game.has_save() and Game.load_progress()):
		Game.progress = Game.default_progress()
	Game.challenge = true
	start_game("arena")


func show_arena_result(wave: int) -> void:
	get_tree().paused = true
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Fim do desafio", 14))
	v.add_child(UI.label("Você aguentou %d onda%s." % [wave, "" if wave == 1 else "s"], 9, UI.PARCH))
	v.add_child(UI.label("Recorde: %d" % int(Game.settings.get("arena_best", 0)), 9, UI.GOLD, true))
	v.add_child(UI.button("Tentar de novo", start_arena))
	v.add_child(UI.button("Voltar ao menu", show_title))
	_menu_stack.clear()
	_open(parts[0])


func show_title() -> void:
	in_game = false
	Game.challenge = false
	get_tree().paused = false
	hud.visible = false
	hide_sign(null)
	if level:
		level.queue_free()
		level = null
		Game.level = null
		Game.player = null
	_menu_stack.clear()
	if _title_bg == null:
		_title_bg = _make_title_bg()
		add_child(_title_bg)
	_title_bg.visible = true
	# o slime fica à direita, longe dos botões do menu (antes aparecia atrás do "Sair")
	var ts: Node2D = _title_bg.get_node_or_null("TitleSlime")
	if ts:
		ts.position.x = maxf(400.0, get_viewport().get_visible_rect().size.x - 70.0)
	Sfx.play_music("menu")
	var box := Control.new()
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.set_anchors_preset(Control.PRESET_CENTER)
	v.position = Vector2(-110, -100)
	v.custom_minimum_size = Vector2(220, 0)
	v.add_theme_constant_override("separation", 4)
	box.add_child(v)
	var t1 := _title_label("Cavaleiro", 22)
	var t2 := _title_label("da Terra Média", 14)
	t2.add_theme_color_override("font_color", UI.PARCH)
	var sub := UI.label("As crônicas do Sol Partido — reino de Valdora", 7, UI.DIM)
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t1)
	v.add_child(t2)
	v.add_child(sub)
	var sp := Control.new()
	sp.custom_minimum_size = Vector2(0, 10)
	v.add_child(sp)
	if Game.has_save() and Game.load_progress():
		v.add_child(UI.button("Continuar — " + String(RegionText.REGION_NAMES.get(String(Game.progress.region), "")), start_game))
	v.add_child(UI.button("Novo jogo", _confirm_new_game))
	var modes := HBoxContainer.new()
	modes.add_theme_constant_override("separation", 4)
	var ab := UI.button("Arena de Desafio", start_arena, 7)
	ab.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	modes.add_child(ab)
	if bool(Game.settings.get("zerou", false)):
		var nb := UI.button("Modo Pesadelo", func():
			Game.load_progress()
			Game.start_nightmare()
			start_game(), 7)
		nb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		modes.add_child(nb)
	v.add_child(modes)
	v.add_child(UI.button("Configurações", func(): show_settings(show_title)))
	v.add_child(UI.button("Controles", func(): show_controls(show_title)))
	v.add_child(UI.button("Créditos", show_credits))
	if not OS.has_feature("web"):
		v.add_child(UI.button("Sair", func(): get_tree().quit()))
	var ver := UI.label("6 regiões de Valdora", 6, UI.DIM)
	ver.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	ver.position = Vector2(-120, -14)
	box.add_child(ver)
	_open(box)


func _make_title_bg() -> Node2D:
	var n := Node2D.new()
	n.z_index = -20
	for k in ["sky", "far", "mid"]:
		var s := Sprite2D.new()
		s.texture = Game.tex("res://assets/backgrounds/vila_%s.png" % k)
		s.centered = false
		s.position = Vector2(-16, -10)
		s.region_enabled = true
		s.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		s.region_rect = Rect2(0, 0, 1024, s.texture.get_height())
		n.add_child(s)
	var knight := AnimatedSprite2D.new()
	knight.name = "TitleSlime"
	knight.sprite_frames = Game.sheet_frames("characters/knight_espadao")
	knight.centered = false
	knight.offset = -Game.sheet_origin("characters/knight_espadao")
	knight.position = Vector2(330, 236)
	knight.play("idle")
	n.add_child(knight)
	var hd = preload("res://scripts/actors/slime_hd.gd").new()
	hd.setup(knight)
	knight.add_child(hd)
	hd.position = Vector2.ZERO
	var ground := ColorRect.new()
	ground.color = Color(0.11, 0.08, 0.12)
	ground.position = Vector2(0, 236)
	ground.size = Vector2(1024, 40)
	n.add_child(ground)
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	n.add_child(cam)
	return n


func _confirm_new_game() -> void:
	if not Game.has_save():
		_begin_new_game()
		return
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Novo jogo", 12))
	v.add_child(UI.wrap_label("Começar um novo jogo apaga o progresso salvo atual. Deseja continuar?", 220, 8))
	v.add_child(UI.button("Sim, começar do zero", _begin_new_game))
	v.add_child(UI.button("Voltar", show_title))
	_open(parts[0])


func _begin_new_game() -> void:
	Game.new_game()
	start_game()


func show_credits() -> void:
	var parts := _centered_panel(300)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Créditos", 12))
	v.add_child(UI.wrap_label("Cavaleiro da Terra Média — projeto original de Léo.\nFeito em Godot 4 com GDScript.\nArte em pixel, efeitos, músicas e sons gerados de forma original para este jogo.\nFonte Lora (Cyreal) — SIL Open Font License 1.1.", 280, 8))
	v.add_child(UI.button("Voltar", show_title))
	_open(parts[0])


# ------------------------------------------------------------------ jogo
func start_game(region_override := "") -> void:
	if region_override == "":
		Game.challenge = false
	_clear_menu()
	_menu_stack.clear()
	if _title_bg:
		_title_bg.visible = false
	if level:
		level.queue_free()
	level = Level.new()
	Game.level = level
	add_child(level)
	level.build(String(Game.progress.region) if region_override == "" else region_override)
	in_game = true
	hud.visible = true
	hud.boss = null
	get_tree().paused = false
	level.process_mode = Node.PROCESS_MODE_PAUSABLE
	Sfx.play_music(String(RegionData.REGIONS.get(level.region, {}).get("musica", level.region)))
	if Game.nightmare():
		toast("Modo Pesadelo: os inimigos estão bem mais fortes.", 3.0)
	var rname: String = RegionText.REGION_NAMES.get(level.region, level.region)
	toast(rname + "\n" + String(RegionText.REGION_SUBTITLES.get(level.region, "")), 3.5)


## Vai para a próxima região: salva o progresso e recomeça na entrada dela.
func go_to_region(region_name: String) -> void:
	Game.progress.region = region_name
	Game.progress.checkpoint = ""
	Game.save_progress()
	Sfx.play("checkpoint")
	var fade := ColorRect.new()
	fade.color = Color(0, 0, 0, 0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(fade)
	var tw := create_tween()
	tw.tween_property(fade, "color:a", 1.0, 0.6)
	tw.tween_callback(func():
		start_game()
		var tw2 := create_tween()
		tw2.tween_property(fade, "color:a", 0.0, 0.8)
		tw2.tween_callback(fade.queue_free))


func show_ending() -> void:
	get_tree().paused = true
	Sfx.play_music("final")
	var parts := _centered_panel(340)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Amanhece em Valdora", 14))
	v.add_child(UI.wrap_label(RegionText.ENDING, 320, 8))
	var mins := int(float(Game.progress.playtime) / 60.0)
	v.add_child(UI.label("Tempo de jornada: %d min   Quedas: %d   Espadão Nv %d" % [mins, int(Game.progress.deaths), Game.weapon_level("espadao")], 7, UI.DIM))
	v.add_child(UI.label("Fim — obrigado por jogar, Léo!", 9, UI.GOLD, true))
	Game.settings.zerou = true
	Game.save_settings()
	v.add_child(UI.button("Modo Pesadelo (recomeçar mais difícil)", func():
		Game.start_nightmare()
		start_game()))
	v.add_child(UI.button("Continuar explorando", close_menu))
	v.add_child(UI.button("Voltar ao menu", show_title))
	_menu_stack.clear()
	_open(parts[0])


func on_player_died() -> void:
	if Game.challenge and level and level.challenge:
		show_arena_result(int(level.challenge.wave))
		return
	var lost := 0
	if not Game.INFINITE_COINS:
		lost = int(int(Game.progress.coins) * 0.25)
		Game.progress.coins = int(Game.progress.coins) - lost
	Game.save_progress()
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Você caiu", 16))
	v.add_child(UI.wrap_label("A névoa rosada tenta apagar seu nome... mas o estandarte de Valdora ainda queima.", 220, 8, UI.DIM))
	if lost > 0:
		v.add_child(UI.label("Moedas perdidas: %d" % lost, 8, Color(1, 0.7, 0.6)))
	v.add_child(UI.label("Melhorias, chaves e segredos encontrados foram mantidos.", 7, UI.DIM))
	v.add_child(UI.button("Levantar no último estandarte", func():
		close_menu()
		level.respawn_enemies(level.respawn_point())
		level.respawn_player()
		Sfx.play_music(level.region)
		hud.boss = null))
	v.add_child(UI.button("Voltar ao menu", show_title))
	get_tree().paused = true
	_open(parts[0])


func show_pause() -> void:
	get_tree().paused = true
	var parts := _centered_panel(200)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Pausa", 14))
	v.add_child(UI.button("Continuar", close_menu))
	v.add_child(UI.button("Diário", func(): show_journal(show_pause)))
	v.add_child(UI.button("Espadão", func(): show_forge(show_pause, false)))
	v.add_child(UI.button("Relíquias", func(): show_relics(show_pause, false)))
	v.add_child(UI.button("Configurações", func(): show_settings(show_pause)))
	v.add_child(UI.button("Controles", func(): show_controls(show_pause)))
	v.add_child(UI.button("Salvar e voltar ao menu", func():
		Game.save_progress()
		show_title()))
	var dbg := UI.label("versão %s\n%s" % [Game.BUILD, Game.screen_debug], 5, UI.DIM)
	dbg.autowrap_mode = TextServer.AUTOWRAP_WORD
	dbg.custom_minimum_size = Vector2(190, 0)
	v.add_child(dbg)
	_menu_stack.clear()
	_open(parts[0])


func open_rest_menu(first: bool) -> void:
	get_tree().paused = true
	var parts := _centered_panel(230)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Estandarte de Valdora", 12))
	var msg := "Você descansa. Vida e poções restauradas, progresso salvo."
	if first:
		msg = "O estandarte volta a queimar. " + msg
	v.add_child(UI.wrap_label(msg + "\nOs corrompidos da região voltaram a se erguer.", 210, 7, UI.DIM))
	v.add_child(UI.button("Relíquias (%d)" % Game.progress.relics.size(), func(): show_relics(func(): open_rest_menu(false), true)))
	v.add_child(UI.button("Loja do Mercador", func(): show_shop(func(): open_rest_menu(false), "armaduras")))
	v.add_child(UI.button("Forja (melhorar o Espadão)", func(): show_forge(func(): open_rest_menu(false), true)))
	v.add_child(UI.button("Diário", func(): show_journal(func(): open_rest_menu(false))))
	v.add_child(UI.button("Seguir viagem", close_menu))
	_menu_stack.clear()
	_open(parts[0])


func show_forge(back: Callable, can_buy: bool) -> void:
	get_tree().paused = true
	var w := "espadao"
	var d: Dictionary = WeaponsData.WEAPONS[w]
	var lvl := Game.weapon_level(w)
	var parts := _centered_panel(360)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Forja — Espadão" if can_buy else "Espadão", 12))
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 8)
	top.add_child(UI.icon("res://assets/%s.png" % d.icone))
	var info := VBoxContainer.new()
	info.add_child(UI.label("Nível %d de %d" % [lvl, Game.MAX_WEAPON_LEVEL], 9, UI.GOLD, true))
	info.add_child(UI.label("Moedas: ∞ (ilimitadas)" if Game.INFINITE_COINS else "Moedas: %d" % int(Game.progress.coins), 7, UI.GOLD))
	top.add_child(info)
	v.add_child(top)
	v.add_child(UI.label("O Slime ataca sozinho e alterna entre os golpes liberados.", 6, UI.DIM))
	# os 10 níveis: cada um libera um ataque novo do Espadão
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(350, 130)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 3)
	scroll.add_child(list)
	v.add_child(scroll)
	var icons := {}
	for ab in d.habilidades:
		icons[int(ab.nivel)] = String(ab.icone)
	for n in d.niveis:
		var nv := int(n.nivel)
		var unlocked := lvl >= nv
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		var ic := UI.icon("res://assets/%s.png" % icons.get(nv, d.icone))
		ic.modulate.a = 1.0 if unlocked else 0.35
		row.add_child(ic)
		var col := VBoxContainer.new()
		var cor := UI.PARCH if unlocked else UI.DIM
		col.add_child(UI.label("Nv %d — %s%s" % [nv, n.nome, "" if unlocked else "  (bloqueado)"], 8, UI.GOLD if nv == lvl else cor, true))
		col.add_child(UI.wrap_label(String(n.desc), 280, 6, cor))
		if n.has("bonus"):
			col.add_child(UI.wrap_label("+ " + String(n.bonus), 280, 6, Color(0.6, 0.95, 0.9) if unlocked else UI.DIM))
		row.add_child(col)
		list.add_child(row)
	if lvl < Game.MAX_WEAPON_LEVEL:
		var nx: Dictionary = d.niveis[lvl]
		v.add_child(UI.wrap_label("Próximo nível: %s (+dano)" % String(nx.nome), 340, 7, Color(0.75, 0.9, 0.75)))
		var cost := 0 if Game.INFINITE_COINS else 60 * lvl
		var b := UI.button("Melhorar para o nível %d" % (lvl + 1) + ("" if Game.INFINITE_COINS else " (%d moedas)" % cost), func():
			if int(Game.progress.coins) >= cost:
				Game.progress.coins = int(Game.progress.coins) - cost
				Game.progress.weapon_levels[w] = lvl + 1
				Game.save_progress()
				Sfx.play("level_up")
				show_forge(back, can_buy)
			else:
				Sfx.play("ui_back"))
		b.disabled = not can_buy or int(Game.progress.coins) < cost
		v.add_child(b)
		if not can_buy:
			v.add_child(UI.label("Melhorias só na forja de um estandarte ([%s] para descansar)." % Game.primary_key_name("interagir"), 6, UI.DIM))
	else:
		v.add_child(UI.label("Nível máximo — todos os ataques liberados.", 8, UI.GOLD))
	v.add_child(UI.button("Voltar", func(): back.call()))
	_menu_stack.clear()
	_menu_stack.append(back)
	_open(parts[0])


func show_shop(back: Callable, tab: String) -> void:
	get_tree().paused = true
	var parts := _centered_panel(380)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Loja do Mercador", 12))
	v.add_child(UI.label("Moedas: ∞ (ilimitadas)" if Game.INFINITE_COINS else "Moedas: %d" % int(Game.progress.coins), 8, UI.GOLD))
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 4)
	_active_tab_btn = null
	for t in [["armaduras", "Espadões"], ["pocoes", "Poções"], ["melhorias", "Melhorias"]]:
		var tid: String = t[0]
		var tb := UI.button(String(t[1]), func(): show_shop(back, tid), 8)
		if tid == tab:
			tb.add_theme_color_override("font_color", UI.GOLD)
			tb.add_theme_color_override("font_focus_color", UI.GOLD)
			_active_tab_btn = tb
		tabs.add_child(tb)
	v.add_child(tabs)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(360, 140)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 3)
	scroll.add_child(list)
	v.add_child(scroll)
	var refresh := func(): show_shop(back, tab)
	match tab:
		"armaduras":
			for a in ShopData.ARMORS:
				var id: String = a.id
				var owned: bool = id in Game.progress.armors
				var equipped: bool = Game.progress.armor == id
				var label := "Equipado" if equipped else ("Equipar" if owned else "Comprar (%d)" % int(a.preco))
				var prev := TextureRect.new()
				# retrato do slime com o espadão daquela cor (arte em alta definição)
				var at := AtlasTexture.new()
				at.atlas = Game.tex("res://assets/characters/slime_art%s.png" % String(a.sheet))
				var fr: Array = SlimeArt.FRAMES.get(String(a.sheet), SlimeArt.FRAMES[""])[0]
				at.region = Rect2(fr[0], fr[1], fr[2], fr[3])
				prev.texture = at
				prev.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				prev.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				prev.custom_minimum_size = Vector2(52, 44)
				prev.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
				prev.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
				var desc: String = String(a.desc) + "."
				if float(a.dano) > 1.0:
					desc += " Dano +%d%%, habilidades +%d%%, recarga %d%% mais rápida." % [
						int(round((float(a.dano) - 1.0) * 100)), int(round((float(a.hab) - 1.0) * 100)), int(round((1.0 - float(a.recarga)) * 100))]
				desc += "\nPassiva — %s: %s" % [String(a.passiva), String(a.passiva_desc)]
				var row := _shop_row(a.nome, desc, label, not equipped, func():
					if not owned:
						if not _pay(int(a.preco)):
							return
						Game.progress.armors.append(id)
					Game.progress.armor = id
					_after_purchase()
					refresh.call())
				row.add_child(prev)
				row.move_child(prev, 0)
				list.add_child(row)
		"pocoes":
			for it in ShopData.POTIONS:
				var iid: String = it.id
				var lv := Game.shop_level(iid)
				var maxed := lv >= int(it.max)
				var label2 := "Esgotado" if maxed else "Comprar (%d)" % int(it.preco)
				list.add_child(_shop_row("%s  (%d/%d)" % [it.nome, lv, int(it.max)], String(it.desc), label2, not maxed, func():
					if not _pay(int(it.preco)):
						return
					Game.progress.shop[iid] = Game.shop_level(iid) + 1
					_after_purchase()
					if Game.player:
						Game.player.potions = Game.potions_max()
					refresh.call()))
			list.add_child(_shop_row("Encher frascos", "Reabastece todas as poções agora.", "Encher", true, func():
				if Game.player:
					Game.player.potions = Game.potions_max()
				Sfx.play("potion")))
		_:
			for it in ShopData.UPGRADES:
				var uid: String = it.id
				var lv2 := Game.shop_level(uid)
				var maxed2 := lv2 >= int(it.max)
				var label3 := "Máximo" if maxed2 else "Comprar (%d)" % int(it.preco)
				list.add_child(_shop_row("%s  (%d/%d)" % [it.nome, lv2, int(it.max)], String(it.desc), label3, not maxed2, func():
					if not _pay(int(it.preco)):
						return
					Game.progress.shop[uid] = Game.shop_level(uid) + 1
					_after_purchase()
					refresh.call()))
	v.add_child(UI.button("Voltar", func(): back.call()))
	_menu_stack.clear()
	_menu_stack.append(back)
	_open(parts[0])
	if _active_tab_btn:
		_active_tab_btn.call_deferred("grab_focus")  # o destaque fica na aba aberta


func _shop_row(title: String, desc: String, btn_text: String, enabled: bool, cb: Callable) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_child(UI.label(title, 8, UI.GOLD, true))
	col.add_child(UI.wrap_label(desc, 200, 6))
	row.add_child(col)
	var b := UI.button(btn_text, cb, 7)
	b.custom_minimum_size = Vector2(100, 0)
	b.disabled = not enabled
	row.add_child(b)
	return row


func _pay(price: int) -> bool:
	if Game.INFINITE_COINS:
		return true
	if int(Game.progress.coins) < price:
		Sfx.play("ui_back")
		return false
	Game.progress.coins = int(Game.progress.coins) - price
	return true


func _after_purchase() -> void:
	Game.save_progress()
	Sfx.play("coin")
	Sfx.play("level_up", -4.0)
	if Game.player:
		Game.player.apply_shop()


func show_relics(back: Callable, can_change: bool) -> void:
	get_tree().paused = true
	var parts := _centered_panel(360)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Relíquias", 12))
	v.add_child(UI.label("Equipadas: %d de %d. Relíquias caem de baús (às vezes) e de todo chefe." % [Game.progress.relics_on.size(), RelicData.MAX_EQUIPPED], 6, UI.DIM))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(340, 150)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var list := VBoxContainer.new()
	scroll.add_child(list)
	v.add_child(scroll)
	for id in RelicData.RELICS.keys():
		var rd: Dictionary = RelicData.RELICS[id]
		var owned: bool = id in Game.progress.relics
		var on: bool = id in Game.progress.relics_on
		var rid: String = id
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		var ic := UI.icon("res://assets/ui/relic_%s.png" % id)
		ic.modulate = Color(1, 1, 1, 1.0 if owned else 0.25)
		row.add_child(ic)
		var col := VBoxContainer.new()
		col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		col.add_child(UI.label(String(rd.nome) if owned else "???", 8, UI.GOLD if owned else UI.DIM, true))
		col.add_child(UI.wrap_label(String(rd.desc) if owned else "Ainda não encontrada.", 200, 6, UI.PARCH if owned else UI.DIM))
		row.add_child(col)
		if owned:
			var b := UI.button("Tirar" if on else "Equipar", func():
				if rid in Game.progress.relics_on:
					Game.progress.relics_on.erase(rid)
				elif Game.progress.relics_on.size() < RelicData.MAX_EQUIPPED:
					Game.progress.relics_on.append(rid)
				else:
					Sfx.play("ui_back")
					return
				Game.save_progress()
				show_relics(back, can_change), 7)
			b.custom_minimum_size = Vector2(70, 0)
			b.disabled = not can_change or (not on and Game.progress.relics_on.size() >= RelicData.MAX_EQUIPPED)
			row.add_child(b)
		list.add_child(row)
	if not can_change:
		v.add_child(UI.label("Troque as relíquias descansando num estandarte.", 6, UI.DIM))
	v.add_child(UI.button("Voltar", func(): back.call()))
	_menu_stack.clear()
	_menu_stack.append(back)
	_open(parts[0])


## Aviso grande de algo novo (relíquia, pulo duplo...).
func show_unlock(titulo: String, texto: String) -> void:
	if Game.autotest:
		toast(titulo)
		return
	get_tree().paused = true
	var parts := _centered_panel(280)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label(titulo, 12))
	v.add_child(UI.wrap_label(UI.fill_text(texto), 260, 8))
	v.add_child(UI.button("Continuar", close_menu))
	_menu_stack.clear()
	_open(parts[0])


func show_journal(back: Callable) -> void:
	var parts := _centered_panel(340)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Diário de Pingo", 12))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(320, 150)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var inner := VBoxContainer.new()
	scroll.add_child(inner)
	v.add_child(scroll)
	inner.add_child(UI.wrap_label(RegionText.JOURNAL_INTRO, 300, 7))
	var found := 0
	for region in RegionText.LORE.keys():
		var list: Array = RegionText.LORE[region]
		for i in list.size():
			var lid := "%s_L%d" % [region, i]
			if Game.is_marked("lore", lid):
				found += 1
				inner.add_child(UI.label(list[i].titulo, 8, UI.GOLD, true))
				inner.add_child(UI.wrap_label(list[i].texto, 300, 7))
	if found == 0:
		inner.add_child(UI.wrap_label("(Pedras de memória espalhadas pelo reino guardam a história de Valdora.)", 300, 7, UI.DIM))
	var mins := int(float(Game.progress.playtime) / 60.0)
	inner.add_child(UI.label("Tempo de jornada: %d min  •  Quedas: %d" % [mins, int(Game.progress.deaths)], 6, UI.DIM))
	v.add_child(UI.button("Voltar", func(): back.call()))
	_menu_stack.clear()
	_menu_stack.append(back)
	_open(parts[0])


func show_settings(back := Callable()) -> void:
	if back.is_valid():
		_menu_stack.clear()
		_menu_stack.append(back)
	var parts := _centered_panel(260)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Configurações", 12))
	v.add_child(_slider("Música", "music_volume"))
	v.add_child(_slider("Efeitos", "sfx_volume"))
	var fs := CheckButton.new()
	fs.text = "Tela cheia (no próximo toque)" if OS.has_feature("web") else "Tela cheia"
	fs.button_pressed = bool(Game.settings.fullscreen)
	fs.toggled.connect(func(on): Game.set_fullscreen(on))
	v.add_child(fs)
	var opts := HBoxContainer.new()
	for pair in [["Tremor do celular", "vibrate"], ["Números de dano", "damage_numbers"]]:
		var cb := CheckButton.new()
		cb.text = pair[0]
		var key: String = pair[1]
		cb.add_theme_font_size_override("font_size", 7)
		cb.button_pressed = bool(Game.settings.get(key, true))
		cb.toggled.connect(func(on):
			Game.settings[key] = on
			Game.save_settings())
		opts.add_child(cb)
	v.add_child(opts)
	if in_game and touch and touch.is_wanted():
		v.add_child(UI.button("Editar botões na tela", func():
			close_menu()
			touch.start_edit(), 8))
	if not OS.has_feature("web"):
		var res := HBoxContainer.new()
		res.add_child(UI.label("Tamanho da janela", 8))
		for s in [2, 3, 4]:
			var sc: int = s
			res.add_child(UI.button("%dx" % s, func():
				Game.settings.window_scale = sc
				Game.save_settings()
				Game._apply_video(), 7))
		v.add_child(res)
	var tc := HBoxContainer.new()
	tc.add_child(UI.label("Controles de toque", 8))
	var tnames := ["Automático", "Sempre", "Nunca"]
	for i in 3:
		var ti: int = i
		var tb := UI.button(tnames[i], func():
			Game.settings.touch_controls = ti
			Game.save_settings()
			Game._setup_input()
			show_settings(), 7)
		if int(Game.settings.get("touch_controls", 0)) == i:
			tb.add_theme_color_override("font_color", UI.GOLD)
		tc.add_child(tb)
	v.add_child(tc)
	v.add_child(_toggle("Tremor de tela", "screen_shake"))
	v.add_child(_toggle("Clarões intensos", "flashes"))
	var ts := HBoxContainer.new()
	ts.add_child(UI.label("Tamanho do texto", 8))
	var names := ["Pequeno", "Médio", "Grande"]
	for i in 3:
		var idx: int = i
		ts.add_child(UI.button(names[i], func():
			Game.settings.text_size = idx
			Game.save_settings()
			show_settings(), 7))
	v.add_child(ts)
	v.add_child(UI.button("Apagar progresso salvo", _confirm_erase))
	v.add_child(UI.button("Voltar", _back))
	_open(parts[0])


func _slider(text: String, key: String) -> Control:
	var h := HBoxContainer.new()
	var l := UI.label(text, 8)
	l.custom_minimum_size = Vector2(70, 0)
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = 0.0
	s.max_value = 1.0
	s.step = 0.05
	s.value = float(Game.settings[key])
	s.custom_minimum_size = Vector2(140, 10)
	s.value_changed.connect(func(val):
		Game.settings[key] = val
		Game.save_settings()
		Sfx.play("ui_move"))
	h.add_child(s)
	return h


func _toggle(text: String, key: String) -> CheckButton:
	var c := CheckButton.new()
	c.text = text
	c.button_pressed = bool(Game.settings[key])
	c.toggled.connect(func(on):
		Game.settings[key] = on
		Game.save_settings())
	return c


func _confirm_erase() -> void:
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Apagar progresso?", 12))
	v.add_child(UI.wrap_label("Todo o progresso salvo será apagado. Esta ação não pode ser desfeita.", 220, 8))
	v.add_child(UI.button("Sim, apagar", func():
		Game.erase_progress()
		show_title()))
	v.add_child(UI.button("Cancelar", func(): show_settings()))
	_open(parts[0])


func show_controls(back := Callable()) -> void:
	if back.is_valid():
		_menu_stack.clear()
		_menu_stack.append(back)
	var parts := _centered_panel(300)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Controles", 12))
	v.add_child(UI.label("Clique em uma ação e aperte a nova tecla (Esc cancela). Controle/gamepad funciona automaticamente.", 6, UI.DIM))
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(280, 150)
	var grid := GridContainer.new()
	grid.columns = 2
	scroll.add_child(grid)
	v.add_child(scroll)
	for a in Game.ACTIONS.keys():
		var l := UI.label(Game.ACTIONS[a], 7)
		l.custom_minimum_size = Vector2(150, 0)
		grid.add_child(l)
		var act: String = a
		var b := UI.button(Game.primary_key_name(a), func():
			_rebinding = act
			show_rebind_prompt(act), 7)
		b.custom_minimum_size = Vector2(110, 0)
		grid.add_child(b)
	v.add_child(UI.button("Restaurar padrão", func():
		Game.reset_bindings()
		show_controls()))
	v.add_child(UI.button("Voltar", _back))
	_open(parts[0])


func show_rebind_prompt(action: String) -> void:
	var parts := _centered_panel(220)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Nova tecla", 12))
	v.add_child(UI.wrap_label("Aperte a tecla para: %s" % Game.ACTIONS[action], 200, 8))
	_clear_menu()
	menu_box = parts[0]
	root.add_child(menu_box)


func show_stage_complete() -> void:
	get_tree().paused = true
	Sfx.play_music("vitoria")
	var parts := _centered_panel(320)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Vila em Ruínas — concluída", 13))
	v.add_child(UI.wrap_label("Pingo deixa Brumália para trás. Além do arco, as árvores colossais da Floresta dos Antigos esperam — e algo antigo se mexe sob suas raízes.", 300, 8))
	var mins := int(float(Game.progress.playtime) / 60.0)
	v.add_child(UI.label("Tempo: %d min   Nível do Espadão: %d   Quedas: %d" % [mins, Game.weapon_level("espadao"), int(Game.progress.deaths)], 7, UI.DIM))
	v.add_child(UI.wrap_label("Fim da Etapa 1. A Floresta dos Antigos chega na próxima etapa do desenvolvimento.", 300, 7, UI.GOLD))
	v.add_child(UI.button("Continuar explorando a vila", close_menu))
	v.add_child(UI.button("Voltar ao menu", show_title))
	_menu_stack.clear()
	_open(parts[0])


# ------------------------------------------------------------------ avisos e textos
func _build_sign_box() -> void:
	sign_box = UI.panel()
	sign_box.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	sign_box.position = Vector2(-170, -86)
	sign_box.custom_minimum_size = Vector2(340, 0)
	sign_box.visible = false
	sign_label = UI.wrap_label("", 320, 8)
	sign_box.add_child(sign_label)
	root.add_child(sign_box)


func show_sign(owner_node: Node, text: String) -> void:
	_sign_owner = owner_node
	sign_label.text = UI.fill_text(text)
	sign_box.visible = true
	sign_box.modulate.a = 0.0
	create_tween().tween_property(sign_box, "modulate:a", 1.0, 0.2)


func hide_sign(owner_node) -> void:
	if owner_node == null or owner_node == _sign_owner:
		sign_box.visible = false
		_sign_owner = null


func show_lore(titulo: String, texto: String, new_entry: bool) -> void:
	get_tree().paused = true
	var parts := _centered_panel(300)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label(titulo, 11))
	v.add_child(UI.wrap_label(texto, 280, 8))
	if new_entry:
		v.add_child(UI.label("Registrado no Diário.", 7, UI.GOLD))
	v.add_child(UI.button("Fechar", close_menu))
	_menu_stack.clear()
	_open(parts[0])


func toast(text: String, duration := 2.5) -> void:
	toast_label.text = text
	_toast_t = duration
	toast_label.modulate.a = 1.0


func popup_text(text: String, world_pos: Vector2, col := Color.WHITE, size := 8) -> void:
	if level == null:
		return
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", UI.bold())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.06))
	l.add_theme_constant_override("outline_size", 3)
	l.position = world_pos - Vector2(30, 8)
	l.size = Vector2(60, 14)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.z_index = 20
	level.fx_root.add_child(l)
	var tw := l.create_tween()
	tw.tween_property(l, "position:y", l.position.y - 14, 0.6).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.6).set_delay(0.3)
	tw.tween_callback(l.queue_free)


func show_boss_bar(b: Node) -> void:
	hud.boss = b
	toast(b.enemy_name, 2.5)


func hide_boss_bar() -> void:
	hud.boss = null
