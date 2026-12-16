extends Control
## HUD: vida, recurso da arma (Energia arcana ou Guarda), poções, moedas, chave,
## arma atual com as quatro categorias, habilidades com recarga, aviso de interação e barra do chefe.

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
	# ---- recurso da arma
	var res_name: String = WeaponsData.WEAPONS[p.weapon_id].recurso
	var y := 20.0
	if p.weapon_id == "orbe":
		_bar(Rect2(20, y, 56, 3), p.energy / p.energy_max, 0.0, Color(0.35, 0.7, 1.0))
		_text(Vector2(80, y + 4), res_name, 6, Color(0.6, 0.85, 1.0))
		y += 7
	elif p.weapon_id == "escudo":
		_bar(Rect2(20, y, 56, 3), p.guard / p.guard_max, 0.0, Color(0.9, 0.72, 0.3))
		_text(Vector2(80, y + 4), res_name, 6, UI.GOLD)
		y += 7
	# ---- poções
	for i in int(Game.progress.potions_max):
		draw_texture(_tex.potion if i < p.potions else _tex.potion_empty, Vector2(8 + i * 11, y + 2))
	_text(Vector2(10 + int(Game.progress.potions_max) * 11, y + 12), "[" + Game.primary_key_name("pocao") + "]", 6, UI.DIM)
	# ---- moedas e chave
	draw_texture(_tex.coin, Vector2(vs.x - 50, 8))
	_text(Vector2(vs.x - 38, 16), str(int(Game.progress.coins)), 8, UI.GOLD)
	if int(Game.progress.keys) > 0:
		draw_texture(_tex.key, Vector2(vs.x - 50, 21))
	# ---- arma atual + quatro categorias
	var base := Vector2(8, vs.y - 34)
	draw_texture(_tex["w_" + p.weapon_id], base)
	_text(base + Vector2(0, -3), WeaponsData.WEAPONS[p.weapon_id].nome, 7, UI.PARCH)
	for i in 4:
		var w: String = Game.WEAPON_ORDER[i]
		var r := Rect2(base + Vector2(36 + i * 11, 22), Vector2(9, 9))
		draw_texture_rect(_tex["w_" + w], r, false, Color(1, 1, 1, 1.0 if w == p.weapon_id else 0.45))
		if w == p.weapon_id:
			draw_rect(r.grow(1), UI.GOLD, false, 1.0)
		_text(r.position + Vector2(2, -1), str(i + 1), 5, UI.DIM)
	# ---- habilidades
	var habs: Array = WeaponsData.WEAPONS[p.weapon_id].habilidades
	for i in 2:
		var ab: Dictionary = habs[i]
		var pos := base + Vector2(36 + i * 22, 0)
		var locked := Game.weapon_level(p.weapon_id) < int(ab.nivel)
		draw_texture(_tex["a_" + ab.id], pos, Color(1, 1, 1, 0.35 if locked else 1.0))
		var cd: float = p.cooldowns[p.weapon_id][i]
		if cd > 0.0:
			var frac := cd / float(ab.recarga)
			draw_rect(Rect2(pos + Vector2(0, 20 * (1.0 - frac)), Vector2(20, 20 * frac)), Color(0, 0, 0, 0.6))
		if locked:
			_text(pos + Vector2(4, 13), "Nv%d" % int(ab.nivel), 6, UI.DIM)
		_text(pos + Vector2(0, -2), Game.primary_key_name("habilidade%d" % (i + 1)), 6, UI.DIM)
	# ---- golpe oportuno
	if p.weapon_id == "adaga" and p.opportunity_t > 0.0:
		var sp: Vector2 = p.get_global_transform_with_canvas().origin
		_text(sp + Vector2(-20, -44), "Oportuno!", 7, Color(1, 0.85, 0.4))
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
