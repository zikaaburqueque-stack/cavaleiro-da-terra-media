extends Control
## HUD: vida, poções, moedas (ilimitadas), chave, Espadão com nível e as quatro habilidades
## com recarga, aviso de interação e barra do chefe.

const UI = preload("res://scripts/ui/ui_kit.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")

var boss: Node = null
var _boss_shown_hp := 1.0
var _hp_shown := 1.0
var _tex := {}
var _font: Font


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_font = UI.font()
	for k in ["heart_full", "coin", "potion", "potion_empty", "key", "panel", "select"]:
		_tex[k] = load("res://assets/ui/%s.png" % k)
	for w in Game.WEAPON_ORDER:
		_tex["w_" + w] = load("res://assets/ui/weapon_%s.png" % w)
		for ab in WeaponsData.WEAPONS[w].habilidades:
			_tex["a_" + ab.id] = load("res://assets/%s.png" % ab.icone)


func _process(delta: float) -> void:
	var p = Game.player
	if p != null:
		_hp_shown = move_toward(_hp_shown, p.hp / p.max_hp, delta * 1.5)
	if boss != null and is_instance_valid(boss):
		_boss_shown_hp = move_toward(_boss_shown_hp, maxf(0.0, boss.hp / boss.max_hp), delta)
	queue_redraw()


func _text(pos: Vector2, s: String, size := 8, col := Color.WHITE, align := HORIZONTAL_ALIGNMENT_LEFT, width := -1.0) -> void:
	draw_string_outline(_font, pos, s, align, width, size, 3, Color(0.05, 0.03, 0.06))
	draw_string(_font, pos, s, align, width, size, col)


func _bar(r: Rect2, frac: float, ghost: float, col: Color, back := Color(0.12, 0.08, 0.1)) -> void:
	draw_rect(r.grow(1), Color(0.05, 0.03, 0.06))
	draw_rect(r, back)
	if ghost > frac:
		draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(ghost, 0, 1), r.size.y)), Color(0.95, 0.85, 0.7))
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(frac, 0, 1), r.size.y)), col)
	draw_rect(Rect2(r.position, Vector2(r.size.x * clampf(frac, 0, 1), 1)), col.lightened(0.35))


func _draw() -> void:
	var p = Game.player
	if p == null:
		return
	var vs := get_viewport_rect().size
	# ---- vida
	var hp_w: float = 70.0 + (p.max_hp - 100.0) * 0.5
	draw_texture(_tex.heart_full, Vector2(8, 8))
	_bar(Rect2(20, 9, hp_w, 6), p.hp / p.max_hp, _hp_shown, Color(0.78, 0.18, 0.24))
	_text(Vector2(24 + hp_w, 15), "%d/%d" % [int(ceil(p.hp)), int(p.max_hp)], 7, UI.PARCH)
	# ---- fúria (enche acertando; cheia, deixa o herói mais forte por alguns segundos)
	if p.fury_t > 0.0:
		var pulse := 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.015)
		_bar(Rect2(20, 17, hp_w, 3), p.fury_t / p.FURY_TIME, 0.0, Color(1.0, 0.55 * pulse + 0.2, 0.15))
	else:
		_bar(Rect2(20, 17, hp_w, 3), p.fury / 100.0, 0.0, Color(0.95, 0.45, 0.15))
	var y := 23.0
	if Game.challenge and Game.level and Game.level.challenge:
		var txt := "Onda %d   •   Recorde %d" % [int(Game.level.challenge.wave), int(Game.settings.get("arena_best", 0))]
		_text(Vector2(vs.x / 2.0 - 40.0, 40), txt, 8, UI.GOLD)
	# ---- poções
	for i in Game.potions_max():
		draw_texture(_tex.potion if i < p.potions else _tex.potion_empty, Vector2(8 + i * 11, y + 2))
	_text(Vector2(12 + Game.potions_max() * 11, y + 11), Game.primary_key_name("pocao"), 6, UI.DIM)
	# ---- relíquias equipadas
	for i in Game.progress.relics_on.size():
		var rid: String = Game.progress.relics_on[i]
		if not _tex.has("r_" + rid):
			_tex["r_" + rid] = load("res://assets/ui/relic_%s.png" % rid)
		draw_texture(_tex["r_" + rid], Vector2(vs.x - 50 - (i + 1) * 20, 6))
	# ---- moedas e chave
	draw_texture(_tex.coin, Vector2(vs.x - 50, 8))
	_text(Vector2(vs.x - 38, 16), "∞" if Game.INFINITE_COINS else str(int(Game.progress.coins)), 9 if Game.INFINITE_COINS else 8, UI.GOLD)
	if int(Game.progress.keys) > 0:
		draw_texture(_tex.key, Vector2(vs.x - 50, 21))
	# ---- espadão + quatro habilidades (uma por nível)
	var base := Vector2(8, vs.y - 38)
	if Game.main and Game.main.touch and Game.main.touch.root_node.visible:
		base = Vector2(8, 52)  # no celular o canto de baixo é do analógico
	var lvl := Game.weapon_level(p.weapon_id)
	draw_texture(_tex["w_" + p.weapon_id], base)
	_text(base + Vector2(0, -3), "%s  Nv %d" % [WeaponsData.WEAPONS[p.weapon_id].nome, lvl], 7, UI.PARCH)
	var habs: Array = WeaponsData.WEAPONS[p.weapon_id].habilidades
	for i in habs.size():
		var ab: Dictionary = habs[i]
		var pos := base + Vector2(38 + i * 24, 8)
		var locked := lvl < int(ab.nivel)
		draw_texture(_tex["a_" + ab.id], pos, Color(1, 1, 1, 0.3 if locked else 1.0))
		var cd: float = p.cooldowns[p.weapon_id][i]
		if cd > 0.0:
			var frac := cd / float(ab.recarga)
			draw_rect(Rect2(pos + Vector2(0, 20 * (1.0 - frac)), Vector2(20, 20 * frac)), Color(0, 0, 0, 0.6))
		if locked:
			_text(pos + Vector2(3, 13), "Nv%d" % int(ab.nivel), 6, UI.DIM)
		_text(pos + Vector2(0, -2), Game.primary_key_name("habilidade%d" % (i + 1)), 6, UI.DIM)
	# ---- interação
	var it = p.interact_target
	if it != null and is_instance_valid(it) and p.state == "normal":
		var spos: Vector2 = it.get_global_transform_with_canvas().origin
		var msg := "[%s] %s" % [Game.primary_key_name("interagir"), it.get_prompt()]
		_text(spos + Vector2(-80, -58), msg, 8, Color(1, 0.95, 0.8), HORIZONTAL_ALIGNMENT_CENTER, 160)
	# ---- chefe
	if boss != null and is_instance_valid(boss):
		var bw := 260.0
		var br := Rect2((vs.x - bw) / 2, vs.y - 18, bw, 5)
		_bar(br, boss.hp / boss.max_hp, _boss_shown_hp, Color(0.72, 0.2, 0.5))
		_text(Vector2(br.position.x, br.position.y - 3), boss.enemy_name, 8, Color(1, 0.85, 0.9))
