extends Node2D
## Monta uma região a partir do mapa ASCII feito à mão: arte, colisões, objetos e inimigos.

const Meta = preload("res://scripts/data/meta.gd")
const Player = preload("res://scripts/actors/player.gd")
const Soldier = preload("res://scripts/actors/soldier.gd")
const Archer = preload("res://scripts/actors/archer.gd")
const Plant = preload("res://scripts/actors/plant.gd")
const Waterfall = preload("res://scripts/objects/waterfall.gd")
const Fairy = preload("res://scripts/objects/fairy.gd")
const Jumper = preload("res://scripts/actors/jumper.gd")
const Bruto = preload("res://scripts/actors/bruto.gd")
const Flyer = preload("res://scripts/actors/flyer.gd")
const ShieldGuard = preload("res://scripts/actors/shield_guard.gd")
const Worm = preload("res://scripts/actors/worm.gd")
const Arvore = preload("res://scripts/actors/arvore.gd")
const Elevator = preload("res://scripts/objects/elevator.gd")
const RegionData = preload("res://scripts/data/region_data.gd")
const Checkpoint = preload("res://scripts/objects/checkpoint.gd")
const Chest = preload("res://scripts/objects/chest.gd")
const Pickup = preload("res://scripts/objects/pickup.gd")
const Gate = preload("res://scripts/objects/gate.gd")
const SignPost = preload("res://scripts/objects/sign_post.gd")
const ExitArch = preload("res://scripts/objects/exit_arch.gd")
const Fx = preload("res://scripts/objects/fx.gd")
const RegionText = preload("res://scripts/data/region_text.gd")

const T := 16

var region := ""
var rows: Array = []
var W := 0
var H := 0
var player: CharacterBody2D
var camera: Camera2D
var entities: Node2D
var enemies_root: Node2D
var fx_root: Node2D
var parallax: CanvasLayer
var _par_layers: Array = []
var checkpoints := {}
var spawn_point := Vector2.ZERO
var enemy_spawns: Array = []
const SAFE_RADIUS := 260.0
const ELITE_CHANCE := 0.1
var arena_rect := Rect2()
var challenge: Node = null  # controlador das ondas na Arena de Desafio
var arena_gates: Array = []
var boss: Node = null
var boss_spawn := Vector2.ZERO
var fragment_cells: Array = []  # Fragmentos da Luz desta região (posições no mapa, para o minimapa)
var arena_trigger_x := 0.0
var arena_active := false
var secret_sprite: Sprite2D
var secret_rect := Rect2()
var secret_found := false
var shake := 0.0
var _cam_limits_default := Rect2()
var hit_stop_t := 0.0


func build(region_name: String) -> void:
	region = region_name
	rows = Meta.LEVELS[region]
	H = rows.size()
	W = String(rows[0]).length()
	name = "Regiao_" + region
	_build_parallax()
	var back := Sprite2D.new()
	back.texture = Game.tex("res://assets/tilesets/%s_back.png" % region)
	back.centered = false
	back.z_index = -3
	add_child(back)
	var front := Sprite2D.new()
	front.texture = Game.tex("res://assets/tilesets/%s_front.png" % region)
	front.centered = false
	front.z_index = -1
	add_child(front)
	entities = Node2D.new()
	entities.name = "Objetos"
	entities.z_index = -2
	add_child(entities)
	enemies_root = Node2D.new()
	enemies_root.name = "Inimigos"
	add_child(enemies_root)
	fx_root = Node2D.new()
	fx_root.name = "Efeitos"
	fx_root.z_index = 5
	add_child(fx_root)
	secret_sprite = Sprite2D.new()
	secret_sprite.texture = Game.tex("res://assets/tilesets/%s_secret.png" % region)
	secret_sprite.centered = false
	secret_sprite.z_index = 3
	add_child(secret_sprite)
	_build_collision()
	_spawn_objects()
	_build_weather()
	_build_ambient()
	_spawn_player()
	_build_camera()
	if region == "arena":
		challenge = preload("res://scripts/world/challenge.gd").new()
		add_child(challenge)
	respawn_enemies(respawn_point() if Game.progress.checkpoint != "" else Vector2.INF)


# ------------------------------------------------------------------ consultas de tile
func cell(c: int, r: int) -> String:
	if r < 0:
		return " "
	if r >= H or c < 0 or c >= W:
		return "#"
	return String(rows[r])[c]


func cell_at(p: Vector2) -> String:
	return cell(int(floor(p.x / T)), int(floor(p.y / T)))


func is_solid_cell(c: int, r: int) -> bool:
	return cell(c, r) == "#"


func is_solid_at(p: Vector2) -> bool:
	if cell_at(p) == "#":
		return true
	for g in get_tree().get_nodes_in_group("gates"):
		if g.is_closed() and g.get_rect().has_point(p):
			return true
	return false


func is_ladder_at(p: Vector2) -> bool:
	return cell_at(p) == "H"


func is_spike_at(p: Vector2) -> bool:
	return cell_at(p) == "^"


func ground_y_below(x: float, from_y: float) -> float:
	var c := int(floor(x / T))
	var r := int(floor(from_y / T))
	while r < H:
		var ch := cell(c, r)
		if ch == "#" or ch == "=":
			return r * T
		r += 1
	return H * T


# ------------------------------------------------------------------ colisão
func _build_collision() -> void:
	var solid := StaticBody2D.new()
	solid.name = "Terreno"
	solid.collision_layer = 1 << (Game.L_WORLD - 1)
	solid.collision_mask = 0
	add_child(solid)
	var oneway := StaticBody2D.new()
	oneway.name = "Plataformas"
	oneway.collision_layer = 1 << (Game.L_ONEWAY - 1)
	oneway.collision_mask = 0
	add_child(oneway)
	# junta células sólidas em retângulos (linhas horizontais, depois mescla verticalmente)
	var used := {}
	for r in H:
		var c := 0
		while c < W:
			if cell(c, r) == "#" and not used.has(Vector2i(c, r)):
				var c2 := c
				while c2 + 1 < W and cell(c2 + 1, r) == "#" and not used.has(Vector2i(c2 + 1, r)):
					c2 += 1
				var r2 := r
				var ok := true
				while ok and r2 + 1 < H:
					for k in range(c, c2 + 1):
						if cell(k, r2 + 1) != "#" or used.has(Vector2i(k, r2 + 1)):
							ok = false
							break
					if ok:
						r2 += 1
				for rr in range(r, r2 + 1):
					for k in range(c, c2 + 1):
						used[Vector2i(k, rr)] = true
				_add_rect(solid, Rect2(c * T, r * T, (c2 - c + 1) * T, (r2 - r + 1) * T), false)
				c = c2 + 1
			else:
				c += 1
	# paredes invisíveis nas bordas do mapa
	_add_rect(solid, Rect2(-T, -T * 4, T, (H + 4) * T), false)
	_add_rect(solid, Rect2(W * T, -T * 4, T, (H + 4) * T), false)
	for r in H:
		var c := 0
		while c < W:
			if cell(c, r) == "=":
				var c2 := c
				while c2 + 1 < W and cell(c2 + 1, r) == "=":
					c2 += 1
				_add_rect(oneway, Rect2(c * T, r * T, (c2 - c + 1) * T, 5), true)
				c = c2 + 1
			else:
				c += 1


func _add_rect(body: StaticBody2D, rect: Rect2, one_way: bool) -> void:
	var cs := CollisionShape2D.new()
	var shape := RectangleShape2D.new()
	shape.size = rect.size
	cs.shape = shape
	cs.position = rect.position + rect.size / 2
	cs.one_way_collision = one_way
	body.add_child(cs)


# ------------------------------------------------------------------ objetos
func _spawn_objects() -> void:
	var counts := {}
	var texts: Array = RegionText.SIGNS.get(region, [])
	var lore: Array = RegionText.LORE.get(region, [])
	var secret_cells: Array = []
	for r in H:
		for c in W:
			var ch := cell(c, r)
			if ch == " " or ch == "#":
				continue
			var idx: int = counts.get(ch, 0)
			counts[ch] = idx + 1
			var id := "%s_%s%d" % [region, ch, idx]
			var foot := Vector2(c * T + T / 2.0, (r + 1) * T)
			match ch:
				"P":
					spawn_point = foot
				"C":
					var cp := Checkpoint.new()
					cp.setup(id, idx)
					cp.position = foot
					entities.add_child(cp)
					checkpoints[id] = cp
				"T", "U":
					var ch_node := Chest.new()
					ch_node.setup(id, 40 + idx * 15)
					# "U": baú do tesouro escondido (torre das Terras Cinzentas): relíquia garantida e brilho
					ch_node.treasure = ch == "U"
					ch_node.position = foot
					entities.add_child(ch_node)
				"$":
					if not Game.is_marked("collected", id):
						_add_pickup("coin", id, foot - Vector2(0, 6))
				"k":
					if not Game.is_marked("collected", id):
						_add_pickup("key", id, foot - Vector2(0, 8))
				"h":
					if not Game.is_marked("collected", id):
						_add_pickup("heart", id, foot - Vector2(0, 8))
				"G":
					if cell(c, r - 1) != "G":
						var g := Gate.new()
						var hh := 0
						while cell(c, r + hh) == "G":
							hh += 1
						g.setup(id, "locked", hh * T)
						g.position = Vector2(c * T, r * T)
						entities.add_child(g)
				"D":
					if cell(c, r - 1) != "D":
						var d := Gate.new()
						var hh2 := 0
						while cell(c, r + hh2) == "D":
							hh2 += 1
						d.setup(id, "arena", hh2 * T)
						d.position = Vector2(c * T, r * T)
						entities.add_child(d)
						arena_gates.append(d)
				"i":
					var s := SignPost.new()
					s.setup(id, "sign", texts[idx] if idx < texts.size() else "...")
					s.position = foot
					entities.add_child(s)
				"L":
					var l := SignPost.new()
					l.setup(id, "lore", lore[idx] if idx < lore.size() else {"titulo": "?", "texto": "..."})
					l.position = foot
					entities.add_child(l)
				"X":
					var x := ExitArch.new()
					x.setup(id)
					x.position = foot
					entities.add_child(x)
				"t":
					_add_torch(Vector2(c * T + 8, r * T + 6))
				"~":
					# cachoeira: desce do marcador até o chão (passa por trás das plataformas)
					var bot := r
					while bot < H - 1 and cell(c, bot + 1) != "#":
						bot += 1
					var wf := Waterfall.new()
					wf.setup((bot - r + 1) * T)
					wf.position = Vector2(c * T + T / 2.0, r * T)
					add_child(wf)
				"l":
					_add_light_ray(Vector2(c * T, 0))
				"1":
					fragment_cells.append(Vector2i(c, r))
					if not Game.is_marked("collected", id):
						_add_pickup("fragment", id, foot - Vector2(0, 10))
				"S", "A", "J", "W", "V", "K", "M", "Y", "Q":
					enemy_spawns.append({"tipo": ch, "pos": foot, "id": id})
				"B":
					boss_spawn = foot
				"R":
					arena_trigger_x = c * T
				"z":
					secret_cells.append(Vector2i(c, r))
				"E":
					if cell(c - 1, r) != "E":
						var c2 := c
						while cell(c2 + 1, r) == "E":
							c2 += 1
						var top := r
						while top > 0:
							var found := false
							for k in range(c - 1, c2 + 2):
								if cell(k, top) == "e":
									found = true
							if found:
								break
							top -= 1
						var el := Elevator.new()
						el.setup((c2 - c + 1) * T, r * T, top * T)
						el.position = Vector2(c * T, r * T)
						entities.add_child(el)
				"o":
					_add_glow(Vector2(c * T + 8, r * T + 10), Color(0.45, 0.85, 1.0, 0.35), 0.9)
	# arena: entre os dois portões D
	if arena_gates.size() >= 2:
		var a: Node2D = arena_gates[0]
		var b: Node2D = arena_gates[arena_gates.size() - 1]
		arena_rect = Rect2(a.position.x, 0, b.position.x - a.position.x + T, H * T)
	# segredo: retângulo das paredes falsas + o nicho atrás delas
	if secret_cells.size() > 0:
		var minc := 9999
		var maxc := -1
		var minr := 9999
		var maxr := -1
		for v in secret_cells:
			minc = mini(minc, v.x)
			maxc = maxi(maxc, v.x)
			minr = mini(minr, v.y)
			maxr = maxi(maxr, v.y)
		var lc := minc
		while lc > 0 and cell(lc - 1, minr) != "#":
			lc -= 1
		secret_rect = Rect2(lc * T, minr * T, (maxc - lc + 1) * T, (maxr - minr + 1) * T)


func _add_pickup(kind: String, id: String, pos: Vector2) -> void:
	var p := Pickup.new()
	p.setup(kind, id)
	p.position = pos
	entities.add_child(p)


## Faz cair uma relíquia sorteada entre as que o jogador ainda não tem.
func spawn_relic(pos: Vector2) -> void:
	var id := Game.random_new_relic()
	if id == "":
		return
	var p := Pickup.new()
	p.setup("relic", id)
	p.position = pos
	p.velocity = Vector2(0, -200)
	p.physical = true
	entities.add_child(p)


func spawn_coin_burst(pos: Vector2, n: int) -> void:
	for i in n:
		var p := Pickup.new()
		p.setup("coin", "")
		p.position = pos
		p.velocity = Vector2(randf_range(-90, 90), randf_range(-260, -160))
		p.physical = true
		p._dropped = true
		entities.add_child(p)


func _add_torch(pos: Vector2) -> void:
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/glow_warm.png")
	g.position = pos
	g.scale = Vector2(1.3, 1.3)
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = Color(1, 0.85, 0.6, 0.32)
	g.z_index = 4
	add_child(g)
	var f := AnimatedSprite2D.new()
	f.sprite_frames = Game.strip_frames("props/torch_flame")
	f.position = pos + Vector2(0, -4)
	f.play("default")
	f.frame = randi() % 6
	f.z_index = -2
	add_child(f)
	var tw := g.create_tween().set_loops()
	tw.tween_property(g, "modulate:a", 0.24, randf_range(0.3, 0.6))
	tw.tween_property(g, "modulate:a", 0.36, randf_range(0.3, 0.6))


func region_title() -> String:
	return String(RegionText.REGION_NAMES.get(region, region))


## Raio de luz entrando pela copa das árvores.
func _add_light_ray(pos: Vector2) -> void:
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/light_ray.png")
	g.centered = false
	g.position = pos
	g.scale = Vector2(1.6, 1.9)
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = Color(1, 1, 0.9, 0.55)
	g.z_index = 4
	add_child(g)


func _add_glow(pos: Vector2, col: Color, sc: float) -> void:
	var g := Sprite2D.new()
	g.texture = Game.tex("res://assets/effects/glow_magic.png")
	g.position = pos
	g.scale = Vector2(sc, sc)
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	g.material = mat
	g.modulate = col
	g.z_index = 4
	add_child(g)


func config() -> Dictionary:
	return RegionData.REGIONS.get(region, RegionData.REGIONS.vila)


func boss_flag() -> String:
	var b: Dictionary = config().chefe
	return String(b.get("flag", ""))


## Vida no cenário: pássaros, morcegos, vagalumes, borboletas, brasas e brilhos, atrás do mapa
## (entre o céu e as paredes), sem atrapalhar o jogo.
const AMBIENT := {
	"vila": [["bird", 3, Color(1, 1, 1)], ["butterfly", 6, Color(1.0, 0.85, 0.45)]],
	"floresta": [["glow", 22, Color(0.85, 1.0, 0.45)], ["butterfly", 5, Color(0.6, 0.85, 1.0)]],
	"minas": [["glow", 14, Color(0.55, 0.9, 1.0)]],
	"fortaleza": [["bat", 5, Color(1, 1, 1)], ["bird", 2, Color(0.8, 0.8, 0.9)]],
	"terras": [["glow", 26, Color(1.0, 0.55, 0.2)], ["bat", 3, Color(1, 1, 1)]],
	"santuario": [["glow", 22, Color(0.9, 0.75, 1.0)], ["butterfly", 4, Color(1.0, 0.95, 0.7)]],
	"arena": [["glow", 12, Color(1.0, 0.6, 0.4)]],
}


func _build_ambient() -> void:
	var list: Array = AMBIENT.get(region, [])
	if list.is_empty():
		return
	var layer := CanvasLayer.new()
	layer.layer = -1
	add_child(layer)
	var vw: float = get_viewport_rect().size.x
	for item in list:
		var kind: String = item[0]
		var p := CPUParticles2D.new()
		p.texture = Game.strip_frames("ambient/" + kind).get_frame_texture("default", 0)
		p.amount = int(item[1])
		p.color = item[2]
		p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
		p.gravity = Vector2.ZERO
		p.local_coords = false
		match kind:
			"bird", "bat":
				# atravessam o céu em bando
				var from_left := kind == "bird"
				p.position = Vector2(-20 if from_left else vw + 300, 70)
				p.emission_rect_extents = Vector2(10, 50)
				p.direction = Vector2(1 if from_left else -1, -0.05)
				p.spread = 6.0
				p.initial_velocity_min = 35.0 if from_left else 70.0
				p.initial_velocity_max = 55.0 if from_left else 95.0
				p.lifetime = 22.0 if from_left else 12.0
				p.preprocess = p.lifetime
				p.scale_amount_min = 0.8
				p.scale_amount_max = 1.1
				p.explosiveness = 0.0
				p.randomness = 0.5
			"butterfly":
				p.position = Vector2(vw / 2.0, 190)
				p.emission_rect_extents = Vector2(vw / 2.0, 50)
				p.direction = Vector2(0, -1)
				p.spread = 180.0
				p.initial_velocity_min = 6.0
				p.initial_velocity_max = 14.0
				p.lifetime = 7.0
				p.preprocess = 7.0
				p.angular_velocity_min = -120.0
				p.angular_velocity_max = 120.0
				p.scale_amount_min = 0.7
				p.scale_amount_max = 1.0
				p.hue_variation_min = -0.1
				p.hue_variation_max = 0.1
			_:
				# vagalumes / brilhos / brasas: sobem devagar e piscam
				p.position = Vector2(vw / 2.0, 150)
				p.emission_rect_extents = Vector2(vw / 2.0 + 20, 110)
				p.direction = Vector2(0, -1)
				p.spread = 60.0
				p.initial_velocity_min = 3.0
				p.initial_velocity_max = 12.0
				p.lifetime = 6.0
				p.preprocess = 6.0
				p.scale_amount_min = 0.6
				p.scale_amount_max = 1.2
				var ramp := Gradient.new()
				ramp.set_color(0, Color(1, 1, 1, 0))
				ramp.set_color(1, Color(1, 1, 1, 0))
				ramp.add_point(0.3, Color(1, 1, 1, 1))
				ramp.add_point(0.6, Color(1, 1, 1, 0.35))
				ramp.add_point(0.8, Color(1, 1, 1, 0.9))
				p.color_ramp = ramp
		layer.add_child(p)


## Clima próprio de cada região (folhas, poeira, chuva, cinzas, brilhos) e luz ambiente.
func _build_weather() -> void:
	var cm := CanvasModulate.new()
	cm.color = config().luz
	add_child(cm)
	var kind: String = config().clima
	if kind == "":
		return
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	var p := CPUParticles2D.new()
	p.position = Vector2(240, -10)
	p.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	p.emission_rect_extents = Vector2(380, 4)
	p.amount = 40
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.gravity = Vector2(0, 0)
	p.direction = Vector2(0, 1)
	p.spread = 15.0
	p.initial_velocity_min = 20.0
	p.initial_velocity_max = 40.0
	p.scale_amount_min = 1.0
	p.scale_amount_max = 2.0
	match kind:
		"folhas":
			p.color = Color(0.55, 0.8, 0.35, 0.8)
			p.direction = Vector2(-0.4, 1)
			p.angular_velocity_min = -90.0
			p.angular_velocity_max = 90.0
			p.scale_amount_max = 2.5
		"poeira":
			p.color = Color(0.8, 0.75, 0.9, 0.35)
			p.initial_velocity_min = 4.0
			p.initial_velocity_max = 10.0
			p.amount = 50
		"chuva":
			p.color = Color(0.7, 0.75, 1.0, 0.45)
			p.direction = Vector2(-0.25, 1)
			p.initial_velocity_min = 220.0
			p.initial_velocity_max = 280.0
			p.lifetime = 1.6
			p.preprocess = 2.0
			p.amount = 90
			p.scale_amount_min = 1.0
			p.scale_amount_max = 1.0
		"cinzas":
			p.color = Color(0.75, 0.7, 0.68, 0.7)
			p.direction = Vector2(-1, 0.6)
			p.initial_velocity_min = 30.0
			p.initial_velocity_max = 60.0
			p.amount = 70
		"brilhos":
			p.color = Color(1.0, 0.9, 0.6, 0.7)
			p.direction = Vector2(0, -1)
			p.position = Vector2(240, 280)
			p.initial_velocity_min = 8.0
			p.initial_velocity_max = 18.0
	layer.add_child(p)


func make_enemy(tipo: String) -> Node2D:
	match tipo:
		"S":
			return Soldier.new()
		"A":
			return Archer.new()
		"W":
			return Bruto.new()
		"V":
			return Flyer.new()
		"K":
			return ShieldGuard.new()
		"M":
			return Worm.new()
		"Y":
			return Arvore.new()
		"Q":
			return Plant.new()
	return Jumper.new()


func respawn_point() -> Vector2:
	var cp_id: String = Game.progress.checkpoint
	if cp_id != "" and checkpoints.has(cp_id):
		return checkpoints[cp_id].global_position
	return spawn_point


## Recria os inimigos. Os que nasceriam perto de `safe` (estandarte) ficam de fora,
## para nada aparecer em cima do jogador quando ele descansa ou levanta.
func respawn_enemies(safe: Vector2 = Vector2.INF) -> void:
	for e in enemies_root.get_children():
		e.queue_free()
	for s in enemy_spawns:
		if safe != Vector2.INF and Vector2(s.pos).distance_to(safe) < SAFE_RADIUS:
			continue
		var e: Node2D = make_enemy(String(s.tipo))
		e.position = s.pos
		enemies_root.add_child(e)
		# alguns inimigos aparecem como elite (nunca no teste automático)
		if not Game.autotest and randf() < ELITE_CHANCE * (2.0 if Game.nightmare() else 1.0):
			e.make_elite()
		if Game.nightmare():
			e.apply_nightmare()
	if boss != null and is_instance_valid(boss):
		boss.queue_free()
	boss = null
	arena_active = false
	for g in arena_gates:
		g.open(true)
	if camera:
		_set_cam_limits(_cam_limits_default)


# ------------------------------------------------------------------ jogador e câmera
func _spawn_player() -> void:
	player = Player.new()
	var cp_id: String = Game.progress.checkpoint
	if cp_id != "" and checkpoints.has(cp_id):
		player.position = checkpoints[cp_id].position + Vector2(14, 0)
		checkpoints[cp_id].set_lit(true, false)
	else:
		player.position = spawn_point
	add_child(player)
	Game.player = player
	var fairy := Fairy.new()  # fadinha companheira
	add_child(fairy)


func respawn_player() -> void:
	var cp_id: String = Game.progress.checkpoint
	if cp_id != "" and checkpoints.has(cp_id):
		player.global_position = checkpoints[cp_id].global_position + Vector2(14, 0)
	else:
		player.global_position = spawn_point
	player.revive()
	camera.global_position = player.global_position
	camera.reset_smoothing()


func _build_camera() -> void:
	camera = Camera2D.new()
	camera.position_smoothing_enabled = true
	camera.position_smoothing_speed = 7.0
	_cam_limits_default = Rect2(0, 0, W * T, H * T)
	_set_cam_limits(_cam_limits_default)
	add_child(camera)
	camera.global_position = player.global_position
	camera.make_current()
	camera.reset_smoothing()


func _set_cam_limits(r: Rect2) -> void:
	# se a tela for mais larga que a área (arena do chefe), abre o limite igualmente dos
	# dois lados para a câmera ficar centralizada em vez de travar num canto
	var vw: float = get_viewport_rect().size.x
	if r.size.x < vw:
		var extra := (vw - r.size.x) / 2.0
		r = Rect2(r.position.x - extra, r.position.y, vw, r.size.y)
	camera.limit_left = int(r.position.x)
	camera.limit_top = int(r.position.y)
	camera.limit_right = int(r.end.x)
	camera.limit_bottom = int(r.end.y)


func add_shake(amount: float) -> void:
	if Game.settings.screen_shake:
		shake = maxf(shake, amount)


func hit_stop(duration: float) -> void:
	if hit_stop_t > 0.0:
		return
	hit_stop_t = duration
	Engine.time_scale = 0.08
	get_tree().create_timer(duration, true, false, true).timeout.connect(func():
		Engine.time_scale = 1.0
		hit_stop_t = 0.0)


func fx(key: String, pos: Vector2, flip := false, additive := false, rot := 0.0) -> Node2D:
	var f := Fx.new()
	f.setup(key, additive)
	f.position = pos
	f.rotation = rot
	if flip:
		f.scale.x = -absf(f.scale.x)
	fx_root.add_child(f)
	return f


func _physics_process(delta: float) -> void:
	if player == null:
		return
	# câmera: segue o jogador olhando um pouco à frente
	var target := player.global_position + Vector2(player.facing * 36, -28)
	camera.global_position = target
	if shake > 0.0:
		camera.offset = Vector2(randf_range(-shake, shake), randf_range(-shake, shake))
		shake = maxf(0.0, shake - delta * 30.0)
	else:
		camera.offset = Vector2.ZERO
	_update_parallax()
	# segredo
	if secret_rect.size.x > 0:
		var inside := secret_rect.grow(2).has_point(player.global_position + Vector2(0, -8))
		var target_a := 0.0 if inside else 1.0
		secret_sprite.modulate.a = move_toward(secret_sprite.modulate.a, target_a, delta * 4.0)
		if inside and not secret_found:
			secret_found = true
			Sfx.play("secret")
	# arena do chefe
	if not arena_active and arena_trigger_x > 0 and player.global_position.x > arena_trigger_x and boss_flag() != "" \
			and not Game.is_marked("bosses", boss_flag()) and arena_rect.has_point(player.global_position):
		_start_boss()


# ------------------------------------------------------------------ chefe
func _start_boss() -> void:
	arena_active = true
	for g in arena_gates:
		g.close()
	var cfg: Dictionary = config().chefe
	boss = load(String(cfg.script)).new()
	boss.position = boss_spawn
	enemies_root.add_child(boss)
	_set_cam_limits(Rect2(arena_rect.position.x - 8, 0, arena_rect.size.x + 16, H * T))
	if Game.main:
		Game.main.show_boss_bar(boss)
	Sfx.play_music(String(cfg.musica))


func on_boss_defeated(boss_name := "O guardião") -> void:
	Game.mark("bosses", boss_flag())
	if region == "floresta" and not Game.progress.double_jump:
		Game.progress.double_jump = true
		get_tree().create_timer(2.5).timeout.connect(func():
			if Game.main:
				Game.main.show_unlock("Pulo Duplo", "O feitiço da Bruxa se desfaz e deixa o Slime mais leve. Aperte [%s] no ar para pular de novo." % Game.primary_key_name("pular")))
	Game.save_progress()
	arena_active = false
	_set_cam_limits(_cam_limits_default)
	for g in arena_gates:
		g.open()
	Sfx.play_music("vitoria")
	get_tree().create_timer(5.0).timeout.connect(func(): Sfx.play_music(String(config().musica)))
	if Game.main:
		Game.main.hide_boss_bar()
		var fem: bool = boss_name.begins_with("Bruxa") or boss_name.begins_with("Sentinela") or boss_name.begins_with("A ")
		Game.main.toast("%s foi %s. O caminho adiante está aberto." % [boss_name, "derrotada" if fem else "derrotado"])


func boss_already_defeated() -> bool:
	return boss_flag() == "" or Game.is_marked("bosses", boss_flag())


# ------------------------------------------------------------------ parallax
func _build_parallax() -> void:
	parallax = CanvasLayer.new()
	parallax.layer = -10
	parallax.follow_viewport_enabled = false
	add_child(parallax)
	var specs := [["sky", 0.05, 0], ["far", 0.15, 10], ["mid", 0.35, 30]]
	for s in specs:
		var spr := Sprite2D.new()
		var t := Game.tex("res://assets/backgrounds/%s_%s.png" % [region, s[0]])
		spr.texture = t
		spr.centered = false
		spr.region_enabled = true
		spr.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
		spr.region_rect = Rect2(0, 0, t.get_width() * 3, t.get_height())
		parallax.add_child(spr)
		_par_layers.append({"node": spr, "f": s[1], "w": t.get_width(), "dy": s[2]})
	var fog := Sprite2D.new()
	var ft := Game.tex("res://assets/backgrounds/%s_fog.png" % region)
	fog.texture = ft
	fog.centered = false
	fog.region_enabled = true
	fog.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	fog.region_rect = Rect2(0, 0, ft.get_width() * 3, ft.get_height())
	parallax.add_child(fog)
	_par_layers.append({"node": fog, "f": 0.6, "w": ft.get_width(), "dy": 210, "fog": true})


func _update_parallax() -> void:
	var cam_pos := camera.get_screen_center_position()
	var view := get_viewport_rect().size
	var top := cam_pos.y - view.y / 2
	for l in _par_layers:
		var n: Sprite2D = l.node
		var off := fmod(cam_pos.x * float(l.f) + (Time.get_ticks_msec() * 0.004 if l.has("fog") else 0.0), float(l.w))
		n.position.x = -off
		# leve deslocamento vertical conforme a altura da câmera
		n.position.y = float(l.dy) - (top - (H * T - view.y)) * float(l.f) * 0.3 - 18
