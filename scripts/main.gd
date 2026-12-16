extends Node2D
## Controla as telas do jogo: menu inicial, escolha de estilo, jogo, pausa, descanso, forja,
## diário, configurações, controles, derrota e fim de etapa. Também mostra avisos e textos.

const UI = preload("res://scripts/ui/ui_kit.gd")
const Hud = preload("res://scripts/ui/hud.gd")
const Level = preload("res://scripts/world/level.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const RegionText = preload("res://scripts/data/region_text.gd")
const Autotest = preload("res://scripts/core/autotest.gd")

var ui_layer: CanvasLayer
var root: Control
var hud: Control
var menu_box: Control = null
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
	toast_label = UI.label("", 9, Color(1, 0.93, 0.75))
	toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	toast_label.set_anchors_preset(Control.PRESET_CENTER_TOP)
	toast_label.position = Vector2(-200, 40)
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
func show_title() -> void:
	in_game = false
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
		v.add_child(UI.button("Continuar", start_game))
	v.add_child(UI.button("Novo jogo", _confirm_new_game))
	v.add_child(UI.button("Configurações", func(): show_settings(show_title)))
	v.add_child(UI.button("Controles", func(): show_controls(show_title)))
	v.add_child(UI.button("Créditos", show_credits))
	if not OS.has_feature("web"):
		v.add_child(UI.button("Sair", func(): get_tree().quit()))
	var ver := UI.label("Etapa 1 — Vila em Ruínas", 6, UI.DIM)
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
		n.add_child(s)
	var knight := AnimatedSprite2D.new()
	knight.sprite_frames = Game.sheet_frames("characters/knight_espadao")
	knight.centered = false
	knight.offset = -Game.sheet_origin("characters/knight_espadao")
	knight.position = Vector2(330, 236)
	knight.play("idle")
	n.add_child(knight)
	var ground := ColorRect.new()
	ground.color = Color(0.11, 0.08, 0.12)
	ground.position = Vector2(0, 236)
	ground.size = Vector2(480, 40)
	n.add_child(ground)
	var cam := Camera2D.new()
	cam.anchor_mode = Camera2D.ANCHOR_MODE_FIXED_TOP_LEFT
	n.add_child(cam)
	return n


func _confirm_new_game() -> void:
	if not Game.has_save():
		show_weapon_choice()
		return
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Novo jogo", 12))
	v.add_child(UI.wrap_label("Começar um novo jogo apaga o progresso salvo atual. Deseja continuar?", 220, 8))
	v.add_child(UI.button("Sim, começar do zero", show_weapon_choice))
	v.add_child(UI.button("Voltar", show_title))
	_open(parts[0])


func show_weapon_choice() -> void:
	var parts := _centered_panel(420)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Escolha seu estilo de combate", 12))
	v.add_child(UI.wrap_label("As quatro categorias são independentes e podem ser trocadas a qualquer momento ([1]–[4]). Esta será a arma inicial.", 400, 7, UI.DIM))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	v.add_child(h)
	for w in Game.WEAPON_ORDER:
		var d: Dictionary = WeaponsData.WEAPONS[w]
		var card := VBoxContainer.new()
		card.custom_minimum_size = Vector2(98, 0)
		card.add_child(UI.icon("res://assets/%s.png" % d.icone, 1.0))
		var nm := UI.label(d.nome, 9, UI.GOLD, true)
		nm.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(nm)
		card.add_child(UI.wrap_label(d.forca, 96, 6, Color(0.75, 0.95, 0.75)))
		card.add_child(UI.wrap_label(d.fraqueza, 96, 6, Color(1, 0.7, 0.65)))
		var wid: String = w
		card.add_child(UI.button("Escolher", func():
			Game.new_game()
			Game.progress.weapon = wid
			Game.save_progress()
			start_game(), 8))
		h.add_child(card)
	v.add_child(UI.button("Voltar", show_title))
	_open(parts[0])


func show_credits() -> void:
	var parts := _centered_panel(300)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Créditos", 12))
	v.add_child(UI.wrap_label("Cavaleiro da Terra Média — projeto original de Léo.\nFeito em Godot 4 com GDScript.\nArte em pixel, efeitos, músicas e sons gerados de forma original para este jogo.\nFonte Lora (Cyreal) — SIL Open Font License 1.1.", 280, 8))
	v.add_child(UI.button("Voltar", show_title))
	_open(parts[0])


# ------------------------------------------------------------------ jogo
func start_game() -> void:
	_clear_menu()
	_menu_stack.clear()
	if _title_bg:
		_title_bg.visible = false
	if level:
		level.queue_free()
	level = Level.new()
	Game.level = level
	add_child(level)
	level.build(String(Game.progress.region))
	in_game = true
	hud.visible = true
	hud.boss = null
	get_tree().paused = false
	level.process_mode = Node.PROCESS_MODE_PAUSABLE
	Sfx.play_music(String(Game.progress.region))
	var rname: String = RegionText.REGION_NAMES.get(level.region, level.region)
	toast(rname + "\n" + String(RegionText.REGION_SUBTITLES.get(level.region, "")), 3.5)


func on_player_died() -> void:
	var lost := int(int(Game.progress.coins) * 0.25)
	Game.progress.coins = int(Game.progress.coins) - lost
	Game.save_progress()
	var parts := _centered_panel(240)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Você caiu", 16))
	v.add_child(UI.wrap_label("A névoa rosada tenta apagar seu nome... mas o estandarte de Valdora ainda queima.", 220, 8, UI.DIM))
	if lost > 0:
		v.add_child(UI.label("Moedas perdidas: %d" % lost, 8, Color(1, 0.7, 0.6)))
	v.add_child(UI.label("Melhorias, chaves e baús abertos foram mantidos.", 7, UI.DIM))
	v.add_child(UI.button("Levantar no último estandarte", func():
		close_menu()
		level.respawn_enemies()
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
	v.add_child(UI.button("Armas", func(): show_forge(show_pause, false)))
	v.add_child(UI.button("Configurações", func(): show_settings(show_pause)))
	v.add_child(UI.button("Controles", func(): show_controls(show_pause)))
	v.add_child(UI.button("Salvar e voltar ao menu", func():
		Game.save_progress()
		show_title()))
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
	v.add_child(UI.button("Forja (melhorar armas)", func(): show_forge(func(): open_rest_menu(false), true)))
	v.add_child(UI.button("Diário", func(): show_journal(func(): open_rest_menu(false))))
	v.add_child(UI.button("Seguir viagem", close_menu))
	_menu_stack.clear()
	_open(parts[0])


func show_forge(back: Callable, can_buy: bool) -> void:
	get_tree().paused = true
	var parts := _centered_panel(440)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Forja" if can_buy else "Armas", 12))
	var coins := UI.label("Moedas: %d" % int(Game.progress.coins), 8, UI.GOLD)
	v.add_child(coins)
	if not can_buy:
		v.add_child(UI.label("Melhorias só podem ser compradas na forja de um estandarte.", 7, UI.DIM))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	v.add_child(h)
	for w in Game.WEAPON_ORDER:
		var d: Dictionary = WeaponsData.WEAPONS[w]
		var lvl := Game.weapon_level(w)
		var card := VBoxContainer.new()
		card.custom_minimum_size = Vector2(102, 0)
		card.add_child(UI.icon("res://assets/%s.png" % d.icone))
		var nm := UI.label("%s  Nv %d" % [d.nome, lvl], 8, UI.GOLD, true)
		card.add_child(nm)
		for ab in d.habilidades:
			var col := UI.PARCH if lvl >= int(ab.nivel) else UI.DIM
			card.add_child(UI.wrap_label("• %s%s" % [ab.nome, "" if lvl >= int(ab.nivel) else " (Nv %d)" % int(ab.nivel)], 100, 6, col))
		if lvl < 3:
			var up: Dictionary = d.melhorias[lvl - 1]
			card.add_child(UI.wrap_label(String(up.desc), 100, 6, Color(0.75, 0.9, 0.75)))
			var wid: String = w
			var cost := int(up.custo)
			var b := UI.button("Melhorar (%d)" % cost, func():
				if int(Game.progress.coins) >= cost:
					Game.progress.coins = int(Game.progress.coins) - cost
					Game.progress.weapon_levels[wid] = Game.weapon_level(wid) + 1
					Game.save_progress()
					Sfx.play("level_up")
					if Game.player:
						Game.player._update_resources()
					show_forge(back, can_buy)
				else:
					Sfx.play("ui_back"), 7)
			b.disabled = not can_buy or int(Game.progress.coins) < cost
			card.add_child(b)
		else:
			card.add_child(UI.label("Nível máximo", 7, UI.GOLD))
		h.add_child(card)
	v.add_child(UI.button("Voltar", func(): back.call()))
	_menu_stack.clear()
	_menu_stack.append(back)
	_open(parts[0])


func show_journal(back: Callable) -> void:
	var parts := _centered_panel(340)
	var v: VBoxContainer = parts[1]
	v.add_child(_title_label("Diário de Aldren", 12))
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
	fs.text = "Tela cheia"
	fs.button_pressed = bool(Game.settings.fullscreen)
	fs.toggled.connect(func(on): Game.set_fullscreen(on))
	v.add_child(fs)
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
	v.add_child(UI.wrap_label("Aldren deixa Brumália para trás. Além do arco, as árvores colossais da Floresta dos Antigos esperam — e algo antigo se mexe sob suas raízes.", 300, 8))
	var mins := int(float(Game.progress.playtime) / 60.0)
	v.add_child(UI.label("Tempo: %d min   Moedas: %d   Quedas: %d" % [mins, int(Game.progress.coins), int(Game.progress.deaths)], 7, UI.DIM))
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


func popup_text(text: String, world_pos: Vector2, col := Color.WHITE) -> void:
	if level == null:
		return
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", UI.bold())
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_color_override("font_color", col)
	l.add_theme_color_override("font_outline_color", Color(0.05, 0.03, 0.06))
	l.add_theme_constant_override("outline_size", 3)
	l.position = world_pos - Vector2(20, 8)
	l.size = Vector2(40, 12)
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
