extends Control
## HUD: retrato do slime com o nível do herói, vida, energia (fúria), experiência, poções, moedas
## (ilimitadas), chave, Espadão com nível, minimapa, painel da missão, aviso de interação e barra do chefe.

const UI = preload("res://scripts/ui/ui_kit.gd")
const WeaponsData = preload("res://scripts/data/weapons_data.gd")

var boss: Node = null
var _boss_shown_hp := 1.0
var _hp_shown := 1.0
var _tex := {}
var _font: Font
var _map_tex: ImageTexture = null
var _map_region := ""
const MAP_W := 100   # minimapa: 100 x 30 células do mapa, 1 pixel por célula
const MAP_H := 30

var _portrait: TextureRect


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_font = UI.font()
	for k in ["heart_full", "slime_portrait", "coin", "potion", "potion_empty", "key", "panel", "select"]:
		_tex[k] = load("res://assets/ui/%s.png" % k)
	for w in Game.WEAPON_ORDER:
		_tex["w_" + w] = load("res://assets/ui/weapon_%s.png" % w)
	# retrato em alta definição (3x), suavizado
	_portrait = TextureRect.new()
	_portrait.texture = load("res://assets/ui/slime_portrait_hd.png")
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_portrait.position = Vector2(6, 5)
	_portrait.size = Vector2(26, 26)
	_portrait.show_behind_parent = true
	add_child(_portrait)


func _process(delta: float) -> void:
	var p = Game.player
	if _portrait:
		_portrait.visible = p != null and visible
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
	# retrato do slime (pisca de vermelho com pouca vida)
	var low: bool = p.hp < p.max_hp * 0.3
	var pc := Color(1, 0.6 + 0.4 * absf(sin(Time.get_ticks_msec() * 0.008)), 0.6 + 0.4 * absf(sin(Time.get_ticks_msec() * 0.008))) if low else Color.WHITE
	_portrait.modulate = pc
	_bar(Rect2(36, 7, hp_w, 7), p.hp / p.max_hp, _hp_shown, Color(0.78, 0.18, 0.24))
	_text(Vector2(36, 14), "%d / %d" % [int(ceil(p.hp)), int(p.max_hp)], 6, UI.PARCH, HORIZONTAL_ALIGNMENT_CENTER, hp_w)
	# ---- fúria (enche acertando; cheia, deixa o herói mais forte por alguns segundos)
	if p.fury_t > 0.0:
		var pulse := 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.015)
		_bar(Rect2(36, 18, hp_w, 4), p.fury_t / p.FURY_TIME, 0.0, Color(0.4 * pulse + 0.4, 0.85, 1.0))
	else:
		_bar(Rect2(36, 18, hp_w, 4), p.fury / 100.0, 0.0, Color(0.25, 0.5, 0.95))
	# ---- experiência (linha fina) e nível do herói embaixo do retrato
	var need := float(Game.xp_needed(Game.hero_level()))
	_bar(Rect2(36, 25, hp_w, 1), float(Game.progress.get("hero_xp", 0.0)) / need, 0.0, Color(0.6, 0.95, 1.0))
	draw_circle(Vector2(19, 33), 7.5, Color(0.05, 0.03, 0.06))
	draw_circle(Vector2(19, 33), 6.5, Color(0.14, 0.2, 0.3))
	_text(Vector2(9, 36), str(Game.hero_level()), 7, Color(0.85, 0.95, 1.0), HORIZONTAL_ALIGNMENT_CENTER, 20)
	var y := 31.0
	if Game.challenge and Game.level and Game.level.challenge:
		var txt := "Onda %d   •   Recorde %d" % [int(Game.level.challenge.wave), int(Game.settings.get("arena_best", 0))]
		_text(Vector2(vs.x / 2.0 - 40.0, 40), txt, 8, UI.GOLD)
	# ---- poções
	var px0 := 30.0
	for i in Game.potions_max():
		draw_texture(_tex.potion if i < p.potions else _tex.potion_empty, Vector2(px0 + i * 11, y + 2))
	var xx := px0 + Game.potions_max() * 11 + 2
	_text(Vector2(xx, y + 11), Game.primary_key_name("pocao"), 6, UI.DIM)
	# ---- moedas, chave e relíquias (ao lado das poções)
	xx += 12
	draw_texture(_tex.coin, Vector2(xx, y + 2))
	_text(Vector2(xx + 12, y + 10), "∞" if Game.INFINITE_COINS else str(int(Game.progress.coins)), 9 if Game.INFINITE_COINS else 8, UI.GOLD)
	xx += 26
	if int(Game.progress.keys) > 0:
		draw_texture(_tex.key, Vector2(xx, y + 1))
		xx += 14
	for i in Game.progress.relics_on.size():
		var rid: String = Game.progress.relics_on[i]
		if not _tex.has("r_" + rid):
			_tex["r_" + rid] = load("res://assets/ui/relic_%s.png" % rid)
		draw_texture_rect(_tex["r_" + rid], Rect2(xx + i * 14, y, 13, 13), false)
	# ---- minimapa e missão (canto de cima, à direita)
	if Game.level and not Game.challenge:
		_draw_map_and_mission(p, vs)
	# ---- espadão
	var base := Vector2(8, vs.y - 38)
	if Game.main and Game.main.touch and Game.main.touch.root_node.visible:
		base = Vector2(8, 60)  # no celular o canto de baixo é do analógico
	var lvl := Game.weapon_level(p.weapon_id)
	draw_texture(_tex["w_" + p.weapon_id], base)
	_text(base + Vector2(0, -3), "%s  Nv %d" % [WeaponsData.WEAPONS[p.weapon_id].nome, lvl], 7, UI.PARCH)
	# ---- interação
	var it = p.interact_target
	if it != null and is_instance_valid(it) and p.state == "normal":
		var spos: Vector2 = it.get_global_transform_with_canvas().origin
		var msg := "[%s] %s" % [Game.primary_key_name("interagir"), it.get_prompt()]
		# o aviso nunca sai da tela (perto da borda ele encosta para dentro)
		var tx := clampf(spos.x - 80.0, 4.0, vs.x - 164.0)
		_text(Vector2(tx, spos.y - 58), msg, 8, Color(1, 0.95, 0.8), HORIZONTAL_ALIGNMENT_CENTER, 160)
	# ---- chefe
	if boss != null and is_instance_valid(boss):
		var bw := 260.0
		var br := Rect2((vs.x - bw) / 2, vs.y - 18, bw, 5)
		if Game.main and Game.main.touch and Game.main.touch.root_node.visible:
			# no celular a barra embaixo ficava atrás do analógico e do botão de esquiva
			bw = 220.0
			br = Rect2((vs.x - bw) / 2, 36, bw, 5)
		_bar(br, boss.hp / boss.max_hp, _boss_shown_hp, Color(0.72, 0.2, 0.5))
		_text(Vector2(br.position.x, br.position.y - 3), boss.enemy_name, 8, Color(1, 0.85, 0.9))


# ------------------------------------------------------------------ minimapa e missão
## Imagem do mapa da região: 1 pixel por célula (pedra, plataforma, escada, espinhos).
func _build_map_tex(lvl) -> void:
	var img := Image.create(lvl.W, lvl.H, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	for r in lvl.H:
		for c in lvl.W:
			var ch: String = lvl.cell(c, r)
			var col := Color(0, 0, 0, 0)
			if ch == "#" or ch == "z":
				col = Color(0.42, 0.52, 0.46, 1)
				if r > 0 and lvl.cell(c, r - 1) != "#" and lvl.cell(c, r - 1) != "z":
					col = Color(0.62, 0.8, 0.52, 1)  # chão com grama
			elif ch == "=":
				col = Color(0.72, 0.58, 0.38, 1)
			elif ch == "H":
				col = Color(0.6, 0.5, 0.35, 0.8)
			elif ch == "^":
				col = Color(0.85, 0.3, 0.3, 1)
			elif ch == "~":
				col = Color(0.6, 0.85, 1.0, 0.8)
			img.set_pixel(c, r, col)
	# cachoeiras descendo
	for r in lvl.H:
		for c in lvl.W:
			if lvl.cell(c, r) == "~":
				var rr: int = r + 1
				while rr < lvl.H and lvl.cell(c, rr) != "#":
					img.set_pixel(c, rr, Color(0.55, 0.8, 1.0, 0.45))
					rr += 1
	_map_tex = ImageTexture.create_from_image(img)
	_map_region = lvl.region


func _draw_map_and_mission(p, vs: Vector2) -> void:
	var lvl = Game.level
	if _map_region != lvl.region or _map_tex == null:
		_build_map_tex(lvl)
	var T := 16.0
	var pc := Vector2i(int(p.global_position.x / T), int(p.global_position.y / T) - 1)
	var x0: int = clampi(pc.x - MAP_W / 2, 0, maxi(0, lvl.W - MAP_W))
	var y0: int = clampi(pc.y - MAP_H / 2, 0, maxi(0, lvl.H - MAP_H))
	var w: int = mini(MAP_W, lvl.W)
	var h: int = mini(MAP_H, lvl.H)
	# o painel tem sempre a mesma largura (mapas estreitos, como a Arena, cortavam o texto)
	var pw := MAP_W
	var box := Rect2(vs.x - pw - 8 + (pw - w) / 2.0, 15, w, h)
	var px0: float = vs.x - pw - 8
	# nome da região e dificuldade
	_text(Vector2(px0, 11), lvl.region_title(), 7, UI.PARCH)
	_text(Vector2(px0, 11), "Pesadelo" if Game.nightmare() else "Normal", 6, UI.GOLD, HORIZONTAL_ALIGNMENT_RIGHT, pw)
	draw_rect(box.grow(2), Color(0.05, 0.03, 0.06, 0.85))
	draw_rect(box.grow(1), Color(0.55, 0.62, 0.7, 0.9), false)
	draw_rect(box, Color(0.06, 0.12, 0.14, 0.75))
	draw_texture_rect_region(_map_tex, box, Rect2(x0, y0, w, h))
	var blink := int(Time.get_ticks_msec() / 300) % 2 == 0
	# fragmentos que faltam (azul), estandartes (laranja), herói (branco)
	for fc in lvl.fragment_cells:
		var fid := "%s_1%d" % [lvl.region, lvl.fragment_cells.find(fc)]
		if Game.is_marked("collected", fid):
			continue
		var q := Vector2(fc.x - x0, fc.y - y0)
		if q.x >= 0 and q.y >= 0 and q.x < w and q.y < h and blink:
			draw_rect(Rect2(box.position + q - Vector2(1, 1), Vector2(3, 3)), Color(0.5, 0.85, 1.0))
	for cp in lvl.checkpoints.values():
		var q2 := Vector2(int(cp.global_position.x / T) - x0, int(cp.global_position.y / T) - 1 - y0)
		if q2.x >= 0 and q2.y >= 0 and q2.x < w and q2.y < h:
			draw_rect(Rect2(box.position + q2 - Vector2(0, 1), Vector2(2, 2)), Color(1.0, 0.6, 0.2))
	var hp_ := Vector2(pc.x - x0, pc.y - y0)
	draw_rect(Rect2(box.position + hp_ - Vector2(1, 1), Vector2(3, 3)), Color(1, 1, 1) if blink else Color(0.6, 1.0, 0.95))
	# missão atual
	var m: Dictionary = Game.mission(lvl.region)
	var my := box.end.y + 6
	draw_rect(Rect2(px0 - 2, my, pw + 4, 36), Color(0.06, 0.05, 0.1, 0.72))
	draw_rect(Rect2(px0 - 2, my, pw + 4, 36), Color(0.55, 0.62, 0.7, 0.5), false)
	# losango dourado desenhado (a fonte do jogo não tem o símbolo ◆)
	var dc := Vector2(px0 + 4, my + 5)
	draw_colored_polygon(PackedVector2Array([dc + Vector2(0, -3), dc + Vector2(3, 0), dc + Vector2(0, 3), dc + Vector2(-3, 0)]), UI.GOLD)
	_text(Vector2(px0 + 10, my + 8), "Missão Atual", 7, UI.PARCH)
	_text(Vector2(px0 + 1, my + 17), String(m.titulo), 6, UI.GOLD)
	draw_multiline_string(_font, Vector2(px0 + 1, my + 25), String(m.desc), HORIZONTAL_ALIGNMENT_LEFT, pw + 1, 6, 2, Color(0.85, 0.85, 0.9))
