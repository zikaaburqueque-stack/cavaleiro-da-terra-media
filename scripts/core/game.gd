extends Node
## Estado global do jogo (autoload "Game"): progresso, configurações, controles,
## salvamento e utilitários para montar animações a partir das spritesheets.

const Meta = preload("res://scripts/data/meta.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")
const ShopData = preload("res://scripts/data/shop_data.gd")
const RelicData = preload("res://scripts/data/relic_data.gd")
const RegionData = preload("res://scripts/data/region_data.gd")

const SAVE_PATH := "user://salvamento.json"
const SETTINGS_PATH := "user://configuracoes.json"
const WEAPON_ORDER := ["espadao"]
const MAX_WEAPON_LEVEL := 10
## Moedas ilimitadas (pedido do Léo): a forja não cobra e cair não tira moedas.
const MAX_VIEW_W := 820  # largura máxima da tela do jogo (celulares bem compridos)
const INFINITE_COINS := true

# Camadas de colisão
const L_WORLD := 1
const L_ONEWAY := 2
const L_PLAYER := 3
const L_ENEMY := 4
const L_PLAYER_HURT := 5
const L_ENEMY_HURT := 6

signal progress_changed
signal settings_changed

var autotest := false
var auto_attack := true  # o Slime ataca sozinho (pedido do Léo: sem botões de ataque)
var challenge := false
var screen_debug := ""  # medidas da tela (aparece pequeno no menu de pausa)
const BUILD := "16/12 17h00"  # Arena de Desafio: nada é salvo, só o recorde de ondas
var save_path := SAVE_PATH
var progress: Dictionary = {}
var settings: Dictionary = {}
var player: Node = null
var level: Node = null
var main: Node = null

var _tex_cache := {}
var _frames_cache := {}

# Ações de entrada com nome em português (para o menu de controles)
const ACTIONS := {
	"mover_esquerda": "Mover para a esquerda",
	"mover_direita": "Mover para a direita",
	"cima": "Cima / subir escada",
	"baixo": "Baixo / descer",
	"pular": "Pular",
	"esquivar": "Esquivar",
	"interagir": "Interagir",
	"pocao": "Usar poção",
	"pausar": "Pausar",
}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	autotest = "--autotest" in OS.get_cmdline_user_args()
	if autotest:
		save_path = "user://autotest_salvamento.json"
	_load_settings()
	_setup_input()
	load_progress()
	_apply_video()
	get_tree().root.size_changed.connect(fit_screen)
	fit_screen()
	# no navegador do celular o tamanho muda ao girar, ao esconder a barra ou ao entrar
	# em tela cheia, e nem sempre avisa: conferimos de novo de tempos em tempos
	var t := Timer.new()
	t.wait_time = 0.4
	t.autostart = true
	t.timeout.connect(fit_screen)
	add_child(t)


# ------------------------------------------------------------------ progresso
func default_progress() -> Dictionary:
	return {
		"version": 1,
		"region": "vila",
		"checkpoint": "",
		"coins": 0,
		"max_hp": 100,
		"potions_max": 3,
		"weapon": "espadao",
		"weapon_levels": {"espadao": 1},
		"opened": [],
		"collected": [],
		"keys": 0,
		"gates": [],
		"lore": [],
		"bosses": [],
		"stage_complete": false,
		"armor": "ferro",
		"relics": [],
		"relics_on": [],
		"double_jump": false,
		"armors": ["ferro"],
		"shop": {"frasco": 0, "elixir": 0, "vigor": 0, "forca": 0, "agilidade": 0},
		"deaths": 0,
		"playtime": 0.0,
		"hero_level": 1.0,   # nível do herói (sobe com experiência de inimigos derrotados)
		"hero_xp": 0.0,
		"fragments": {},     # Fragmentos da Luz por região (missão): região -> [ids]
	}


func has_save() -> bool:
	return FileAccess.file_exists(save_path)


func new_game() -> void:
	progress = default_progress()
	save_progress()


func load_progress() -> bool:
	progress = default_progress()
	if not FileAccess.file_exists(save_path):
		return false
	var txt := FileAccess.get_file_as_string(save_path)
	var data = JSON.parse_string(txt)
	if typeof(data) != TYPE_DICTIONARY:
		push_warning("Salvamento corrompido; começando um novo jogo.")
		return false
	# mescla com o padrão para tolerar versões antigas ou campos faltando
	for k in data.keys():
		if progress.has(k) and typeof(progress[k]) == typeof(data[k]):
			progress[k] = data[k]
		elif progress.has(k) and typeof(progress[k]) == TYPE_FLOAT and typeof(data[k]) == TYPE_INT:
			progress[k] = float(data[k])
	for w in WEAPON_ORDER:
		if not progress.weapon_levels.has(w):
			progress.weapon_levels[w] = 1
		progress.weapon_levels[w] = clampi(int(progress.weapon_levels[w]), 1, MAX_WEAPON_LEVEL)
	var shop_default: Dictionary = default_progress().shop
	for k in shop_default.keys():
		if not progress.shop.has(k):
			progress.shop[k] = 0
	# quem já venceu a Fera das Raízes antes do pulo duplo existir também ganha o pulo
	if "floresta_fera" in progress.bosses:
		progress.double_jump = true
	if not progress.armor in progress.armors:
		progress.armor = "ferro"
	if not progress.weapon in WEAPON_ORDER:
		progress.weapon = "espadao"
	return true


func nightmare() -> bool:
	return bool(progress.get("pesadelo", false)) and not challenge


## Modo Pesadelo (Novo Jogo+): recomeça a jornada mantendo espada, mantos, relíquias e
## melhorias; os inimigos ficam bem mais fortes.
func start_nightmare() -> void:
	var keep := {}
	for k in ["weapon_levels", "armors", "armor", "relics", "relics_on", "shop", "max_hp", "potions_max", "double_jump", "deaths", "playtime", "hero_level", "hero_xp"]:
		keep[k] = progress[k]
	progress = default_progress()
	for k in keep.keys():
		progress[k] = keep[k]
	progress.pesadelo = true
	challenge = false
	save_progress()


func save_progress() -> void:
	if challenge:
		return
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		push_warning("Não foi possível salvar o progresso.")
		return
	f.store_string(JSON.stringify(progress, "\t"))
	f.close()
	progress_changed.emit()


func erase_progress() -> void:
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
	progress = default_progress()
	progress_changed.emit()


func mark(list_name: String, id: String) -> void:
	if not id in progress[list_name]:
		progress[list_name].append(id)


func is_marked(list_name: String, id: String) -> bool:
	return id in progress[list_name]


func weapon_level(w: String) -> int:
	return int(progress.weapon_levels.get(w, 1))


func has_relic(id: String) -> bool:
	return id in progress.relics_on


## Sorteia uma relíquia que o jogador ainda não tem ("" se já tem todas).
func random_new_relic() -> String:
	var pool: Array = []
	for k in RelicData.RELICS.keys():
		if not k in progress.relics:
			pool.append(k)
	if pool.is_empty():
		return ""
	return pool[randi() % pool.size()]


func gain_relic(id: String) -> void:
	if id == "" or id in progress.relics:
		return
	progress.relics.append(id)
	if progress.relics_on.size() < RelicData.MAX_EQUIPPED:
		progress.relics_on.append(id)
	save_progress()


func shop_level(id: String) -> int:
	return int(progress.shop.get(id, 0))


func max_hp() -> float:
	return float(progress.max_hp) + 20.0 * shop_level("vigor") + (20.0 if armor_passive() == "real" else 0.0) \
			+ 5.0 * (hero_level() - 1)


# ------------------------------------------------------------------ nível do herói
func hero_level() -> int:
	return int(progress.get("hero_level", 1))


func xp_needed(lvl: int) -> int:
	return 20 + lvl * 12


## Experiência por inimigo derrotado. Cada nível dá +5 de vida máxima e cura tudo.
func add_xp(n: int) -> void:
	progress.hero_xp = float(progress.get("hero_xp", 0.0)) + n
	var subiu := false
	while float(progress.hero_xp) >= xp_needed(hero_level()) and hero_level() < 99:
		progress.hero_xp = float(progress.hero_xp) - xp_needed(hero_level())
		progress.hero_level = float(hero_level() + 1)
		subiu = true
	if subiu:
		Sfx.play("level_up")
		if player:
			player.max_hp = max_hp()
			player.hp = player.max_hp
			player.hp_changed.emit()
			if main:
				main.popup_text("Nível %d!" % hero_level(), player.global_position + Vector2(0, -50), Color(0.6, 0.95, 1.0), 11)
		save_progress()


# ------------------------------------------------------------------ missão da região
func fragments_found(region: String) -> int:
	return (progress.fragments.get(region, []) as Array).size()


func fragments_total(region: String) -> int:
	var n := 0
	if Meta.LEVELS.has(region):
		for r in Meta.LEVELS[region]:
			n += String(r).count("1")
	return n


## Pega um Fragmento da Luz. Com todos da região, a missão termina com recompensa.
func add_fragment(region: String, id: String) -> void:
	if not progress.fragments.has(region):
		progress.fragments[region] = []
	if id in progress.fragments[region]:
		return
	progress.fragments[region].append(id)
	var got := fragments_found(region)
	var total := fragments_total(region)
	if main:
		main.toast("Fragmento da Luz (%d/%d)" % [got, total])
	if got >= total:
		progress.max_hp = int(progress.max_hp) + 25
		if player:
			player.max_hp = max_hp()
			player.hp = player.max_hp
			player.hp_changed.emit()
		if main:
			main.show_unlock("Missão cumprida: Fragmentos da Luz", "Os fragmentos espirituais se juntam e iluminam a floresta.\n+25 de vida máxima para sempre.")


## Texto da missão atual (painel no canto da tela).
func mission(region: String) -> Dictionary:
	if region == "arena":
		return {"titulo": "Arena de Desafio", "desc": "Sobreviva às ondas e bata o seu recorde."}
	var total := fragments_total(region)
	if total > 0 and fragments_found(region) < total:
		return {"titulo": "Fragmentos da Luz", "desc": "Encontre todos os fragmentos espirituais (%d/%d)" % [fragments_found(region), total]}
	var cfg: Dictionary = RegionData.REGIONS.get(region, {})
	var boss: Dictionary = cfg.get("chefe", {})
	if not boss.is_empty() and not String(boss.flag) in progress.bosses:
		return {"titulo": "Guardião da região", "desc": "Atravesse a região e vença o chefe."}
	if String(cfg.get("proxima", "")) != "":
		return {"titulo": "Seguir viagem", "desc": "Encontre a saída para a próxima região."}
	return {"titulo": "Valdora", "desc": "Explore e descubra os segredos do reino."}


func potions_max() -> int:
	return int(progress.potions_max) + shop_level("frasco") + (1 if armor_passive() == "real" else 0)


## Id da armadura equipada (cada uma tem uma passiva: ferro regenera, bronze fortalece
## os golpes, negra devolve dano, real dá vida e poção).
func armor_passive() -> String:
	return String(ShopData.armor(String(progress.armor)).id)


## Espadão da loja: multiplicador de dano de todos os golpes, das habilidades e da recarga.
func sword_damage() -> float:
	return float(ShopData.armor(String(progress.armor)).get("dano", 1.0))


func sword_ability() -> float:
	return float(ShopData.armor(String(progress.armor)).get("hab", 1.0))


func sword_cooldown() -> float:
	return float(ShopData.armor(String(progress.armor)).get("recarga", 1.0))


func armor_defense() -> float:
	return float(ShopData.armor(String(progress.armor)).defesa)


## Chave da spritesheet do cavaleiro conforme a armadura equipada.
func knight_sheet() -> String:
	return "characters/knight_espadao" + String(ShopData.armor(String(progress.armor)).sheet)


func add_coins(n: int) -> void:
	if INFINITE_COINS:
		progress_changed.emit()
		return
	progress.coins = max(0, int(progress.coins) + n)
	progress_changed.emit()


# ------------------------------------------------------------------ configurações
func default_settings() -> Dictionary:
	return {
		"music_volume": 0.7,
		"sfx_volume": 0.8,
		"fullscreen": OS.has_feature("web_android") or OS.has_feature("web_ios"),
		"window_scale": 3,
		"text_size": 1,
		"screen_shake": true,
		"vibrate": true,
		"damage_numbers": true,
		"flashes": true,
		"touch_controls": 0,
		"arena_best": 0,
		"touch_layout": {},
		"zerou": false,
		"bindings": {},
	}


func _load_settings() -> void:
	settings = default_settings()
	if FileAccess.file_exists(SETTINGS_PATH) and not autotest:
		var data = JSON.parse_string(FileAccess.get_file_as_string(SETTINGS_PATH))
		if typeof(data) == TYPE_DICTIONARY:
			for k in data.keys():
				if settings.has(k):
					settings[k] = data[k]


func save_settings() -> void:
	if autotest:
		return
	var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(settings, "\t"))
		f.close()
	settings_changed.emit()


## Ajusta a largura da tela do jogo ao formato do aparelho: em telas mais largas (celular
## deitado) o jogo mostra mais cenário dos lados em vez de faixas pretas. Altura fixa em 270.
## Tremor do celular (só em aparelhos que vibram; no PC não faz nada).
func vibrate(ms: int) -> void:
	if autotest or not bool(settings.get("vibrate", true)):
		return
	if OS.has_feature("web_android") or OS.has_feature("android") or OS.has_feature("web_ios") or OS.has_feature("ios"):
		Input.vibrate_handheld(ms)


func fit_screen() -> void:
	if autotest:
		return
	var win := get_tree().root
	var sz: Vector2i = win.size
	if sz.y <= 0:
		sz = DisplayServer.window_get_size()
	if sz.y <= 0:
		return
	var ratio := float(sz.x) / float(sz.y)
	if OS.has_feature("web"):
		# no navegador do celular o tamanho que o Godot recebe às vezes fica atrasado;
		# perguntamos direto à página qual é o tamanho visível agora
		var info = JavaScriptBridge.eval("""(function(){
			var c = document.querySelector('canvas');
			var fs = !!(document.fullscreenElement || document.webkitFullscreenElement);
			var vv = window.visualViewport;
			return JSON.stringify({iw: window.innerWidth, ih: window.innerHeight,
				vw: vv ? vv.width : 0, vh: vv ? vv.height : 0,
				sw: screen.width, sh: screen.height, fs: fs,
				cw: c ? c.clientWidth : 0, ch: c ? c.clientHeight : 0,
				dpr: window.devicePixelRatio || 1});
		})()""", true)
		if info != null:
			var d = JSON.parse_string(String(info))
			if d is Dictionary:
				var pw := float(d.get("iw", 0))
				var ph := float(d.get("ih", 0))
				if float(d.get("vw", 0)) > 0.0 and float(d.get("vh", 0)) > 0.0:
					pw = float(d.vw)
					ph = float(d.vh)
				if bool(d.get("fs", false)) and float(d.get("sh", 0)) > 0.0:
					var sw := maxf(float(d.sw), float(d.sh))
					var sh := minf(float(d.sw), float(d.sh))
					if pw > ph:
						pw = sw
						ph = sh
				if ph > 0.0:
					ratio = pw / ph
				screen_debug = "janela %dx%d  página %dx%d  tela %dx%d  canvas %dx%d  %s" % [sz.x, sz.y, int(pw), int(ph),
						int(float(d.get("sw", 0))), int(float(d.get("sh", 0))), int(float(d.get("cw", 0))), int(float(d.get("ch", 0))),
						"cheia" if bool(d.get("fs", false)) else "normal"]
	# A tela do jogo tem altura fixa de 270 e a largura acompanha o formato da tela
	# (modo "expand" do projeto): o próprio Godot ajusta no mesmo instante em que a tela
	# muda, então não sobram faixas pretas ao girar o celular ou entrar em tela cheia.
	if win.content_scale_size != Vector2i(480, 270):
		win.content_scale_size = Vector2i(480, 270)
	if win.content_scale_aspect != Window.CONTENT_SCALE_ASPECT_EXPAND:
		win.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	var view_w := int(round(win.get_visible_rect().size.x))
	screen_debug = screen_debug.split("  jogo")[0] + "  jogo %dx%d" % [view_w, int(round(win.get_visible_rect().size.y))]


## No navegador, a tela cheia só pode ser pedida durante um toque/clique do jogador,
## então deixamos um ouvinte em JavaScript que pede tela cheia no próximo toque.
func _sync_web_fullscreen() -> void:
	if not OS.has_feature("web") or autotest:
		return
	var on := "true" if bool(settings.fullscreen) else "false"
	JavaScriptBridge.eval("""
	(function(){
	  window.__cavFS = %s;
	  if (!window.__cavFSInst) {
	    window.__cavFSInst = true;
	    var go = function(){
	      if (!window.__cavFS) return;
	      var d = document, el = d.documentElement;
	      if (d.fullscreenElement || d.webkitFullscreenElement) return;
	      var req = el.requestFullscreen || el.webkitRequestFullscreen;
	      if (!req) return;
	      try {
	        var p = req.call(el, {navigationUI: 'hide'});
	        var lock = function(){ try { screen.orientation.lock('landscape').catch(function(){}); } catch(e){} };
	        if (p && p.then) { p.then(lock).catch(function(){}); } else { lock(); }
	      } catch(e) {}
	    };
	    document.addEventListener('touchend', go, true);
	    document.addEventListener('click', go, true);
	  }
	  if (!window.__cavFS && (document.fullscreenElement || document.webkitFullscreenElement)) {
	    try { (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch(e) {}
	  }
	})();
	""" % on, true)


func _apply_video() -> void:
	if autotest:
		return
	if OS.has_feature("web"):
		_sync_web_fullscreen()
		return
	if settings.fullscreen:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		var s := int(settings.window_scale)
		DisplayServer.window_set_size(Vector2i(480 * s, 270 * s))


func set_fullscreen(on: bool) -> void:
	settings.fullscreen = on
	_apply_video()
	save_settings()


# ------------------------------------------------------------------ controles
func _key(code: int) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	return e


func _mouse(btn: int) -> InputEventMouseButton:
	var e := InputEventMouseButton.new()
	e.button_index = btn
	return e


func _joy(btn: int) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = btn
	return e


func _axis(axis: int, v: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = v
	return e


func default_bindings() -> Dictionary:
	return {
		"mover_esquerda": [_key(KEY_A), _key(KEY_LEFT), _joy(JOY_BUTTON_DPAD_LEFT), _axis(JOY_AXIS_LEFT_X, -1.0)],
		"mover_direita": [_key(KEY_D), _key(KEY_RIGHT), _joy(JOY_BUTTON_DPAD_RIGHT), _axis(JOY_AXIS_LEFT_X, 1.0)],
		"cima": [_key(KEY_W), _key(KEY_UP), _joy(JOY_BUTTON_DPAD_UP), _axis(JOY_AXIS_LEFT_Y, -1.0)],
		"baixo": [_key(KEY_S), _key(KEY_DOWN), _joy(JOY_BUTTON_DPAD_DOWN), _axis(JOY_AXIS_LEFT_Y, 1.0)],
		"pular": [_key(KEY_SPACE), _joy(JOY_BUTTON_A)],
		"esquivar": [_key(KEY_SHIFT), _joy(JOY_BUTTON_B)],
		"interagir": [_key(KEY_E), _joy(JOY_BUTTON_DPAD_UP)],
		"pocao": [_key(KEY_F), _axis(JOY_AXIS_TRIGGER_LEFT, 1.0)],
		"pausar": [_key(KEY_ESCAPE), _key(KEY_P), _joy(JOY_BUTTON_START)],
	}


func _setup_input() -> void:
	var defs := default_bindings()
	for action in ACTIONS.keys():
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action, 0.4)
		var custom = settings.bindings.get(action, null)
		for ev in defs[action]:
			# no celular, o toque também vira clique de mouse: sem isso, tocar na tela atacaria
			if ev is InputEventMouseButton and touch_mode():
				continue
			# a primeira tecla do teclado pode ser substituída pelo jogador
			if custom != null and ev is InputEventKey and _first_key(defs[action]) == ev:
				ev = _key(int(custom))
			InputMap.action_add_event(action, ev)
	# atalhos de menu do próprio Godot também aceitam o controle
	for pair in [["ui_accept", _joy(JOY_BUTTON_A)], ["ui_cancel", _joy(JOY_BUTTON_B)]]:
		if InputMap.has_action(pair[0]):
			InputMap.action_add_event(pair[0], pair[1])


## Controles de toque ligados? (configuração: 0 automático, 1 sempre, 2 nunca)
func touch_mode() -> bool:
	var mode := int(settings.get("touch_controls", 0))
	if mode == 1:
		return true
	if mode == 2:
		return false
	return DisplayServer.is_touchscreen_available() or OS.has_feature("mobile") or OS.has_feature("web_android") \
			or OS.has_feature("web_ios")


func _first_key(list: Array) -> InputEvent:
	for e in list:
		if e is InputEventKey:
			return e
	return null


func _key_label(k: String) -> String:
	match k:
		"Space":
			return "Espaço"
		"Escape":
			return "Esc"
		"Up":
			return "Cima"
		"Down":
			return "Baixo"
		"Left":
			return "Esquerda"
		"Right":
			return "Direita"
	return k


func primary_key_name(action: String) -> String:
	for e in InputMap.action_get_events(action):
		if e is InputEventKey:
			return _key_label(OS.get_keycode_string(e.physical_keycode))
		if e is InputEventMouseButton:
			return "Mouse " + ("esquerdo" if e.button_index == MOUSE_BUTTON_LEFT else "direito")
	return "?"


func rebind(action: String, keycode: int) -> void:
	settings.bindings[action] = keycode
	save_settings()
	_setup_input()


func reset_bindings() -> void:
	settings.bindings = {}
	save_settings()
	_setup_input()


# ------------------------------------------------------------------ sprites
func tex(path: String) -> Texture2D:
	if not _tex_cache.has(path):
		_tex_cache[path] = load(path)
	return _tex_cache[path]


## Animações a partir de uma tira horizontal registrada em SPRITES (ex.: "effects/dust").
func strip_frames(key: String) -> SpriteFrames:
	if _frames_cache.has(key):
		return _frames_cache[key]
	var m: Dictionary = Meta.SPRITES[key]
	var t := tex("res://assets/%s.png" % key)
	var sf := SpriteFrames.new()
	sf.set_animation_speed("default", float(m.fps))
	sf.set_animation_loop("default", bool(m.loop))
	for i in int(m.frames):
		var at := AtlasTexture.new()
		at.atlas = t
		at.region = Rect2(i * int(m.w), 0, int(m.w), int(m.h))
		sf.add_frame("default", at)
	_frames_cache[key] = sf
	return sf


func strip_size(key: String) -> Vector2:
	var m: Dictionary = Meta.SPRITES[key]
	return Vector2(m.w, m.h)


## Animações de personagem a partir de uma spritesheet com várias linhas (ex.: "characters/knight_espadao").
func sheet_frames(key: String) -> SpriteFrames:
	if _frames_cache.has(key):
		return _frames_cache[key]
	var m: Dictionary = Meta.SHEETS[key]
	var t := tex("res://assets/%s.png" % key)
	var sf := SpriteFrames.new()
	var fw := int(m.frame_w)
	var fh := int(m.frame_h)
	var wrap := int(m.get("wrap", 100000))
	for anim in m.anims.keys():
		var a: Dictionary = m.anims[anim]
		sf.add_animation(anim)
		sf.set_animation_speed(anim, float(a.fps))
		sf.set_animation_loop(anim, bool(a.loop))
		for i in int(a.frames):
			var at := AtlasTexture.new()
			at.atlas = t
			if a.has("start"):  # folha compacta: quadros em sequência, "wrap" por linha
				var idx := int(a.start) + i
				at.region = Rect2((idx % wrap) * fw, (idx / wrap) * fh, fw, fh)
			else:
				at.region = Rect2(i * fw, int(a.row) * fh, fw, fh)
			sf.add_frame(anim, at)
	if sf.has_animation("default"):
		sf.remove_animation("default")
	_frames_cache[key] = sf
	return sf


func sheet_sub(key: String) -> int:
	return int(Meta.SHEETS[key].get("sub", 1))


func sheet_origin(key: String) -> Vector2:
	var m: Dictionary = Meta.SHEETS[key]
	return Vector2(m.origin[0], m.origin[1])


func anim_length(key: String, anim: String) -> float:
	var a: Dictionary = Meta.SHEETS[key].anims[anim]
	return float(a.frames) / float(a.fps)
