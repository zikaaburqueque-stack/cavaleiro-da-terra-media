extends Node2D
## Itens coletáveis: moeda, chave e fragmento de vida (aumenta a vida máxima para sempre).

var kind := "coin"
var id := ""
var velocity := Vector2.ZERO
var physical := false
var _t := 0.0
var _base_y := 0.0
var spr: AnimatedSprite2D
var _magnet := false
var _dropped := false  # moeda que caiu de um inimigo ou baú
var _speed := 120.0


func setup(k: String, pick_id: String) -> void:
	kind = k
	id = pick_id


func _ready() -> void:
	spr = AnimatedSprite2D.new()
	var key := "props/coin"
	if kind == "key":
		key = "props/key"
	elif kind == "heart":
		key = "props/heart_piece"
	elif kind == "fragment":
		key = "props/fragment"
	if kind == "relic":
		key = "ui/relic_" + id
	spr.sprite_frames = Game.strip_frames(key)
	spr.play("default")
	spr.frame = randi() % 4
	add_child(spr)
	_base_y = position.y
	if kind != "coin":
		var g := Sprite2D.new()
		g.texture = Game.tex("res://assets/effects/glow_magic.png" if kind == "fragment" else "res://assets/effects/glow_warm.png")
		var mat := CanvasItemMaterial.new()
		mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		g.material = mat
		g.modulate.a = 0.45
		g.scale = Vector2(0.8, 0.8)
		add_child(g)


func _physics_process(delta: float) -> void:
	_t += delta
	var p = Game.player
	if physical:
		velocity.y += 700 * delta
		var lvl = Game.level
		var nxt := position + velocity * delta
		if lvl and (lvl.is_solid_at(nxt + Vector2(0, 4)) or (velocity.y > 0 and lvl.cell_at(nxt + Vector2(0, 4)) == "=" and lvl.cell_at(position + Vector2(0, 4)) != "=")):
			velocity.y = -velocity.y * 0.35
			velocity.x *= 0.6
			if absf(velocity.y) < 30:
				velocity = Vector2.ZERO
				physical = false
				_base_y = position.y
		else:
			if lvl and lvl.is_solid_at(nxt + Vector2(sign(velocity.x) * 4, 0)):
				velocity.x = -velocity.x * 0.5
			position = nxt
	elif not _magnet:
		position.y = _base_y + sin(_t * 3.0) * 1.5
	if p == null or p.dead:
		return
	var center: Vector2 = p.global_position + Vector2(0, -14)
	var d := global_position.distance_to(center)
	# moedas voam até o herói: as que caem dos inimigos sempre, as do mapa quando ele chega perto
	var pull := 90.0 if not _dropped else 420.0
	if (kind == "coin" or kind == "relic") and (d < pull or _magnet) and _t > 0.5:
		_magnet = true
		physical = false
		_speed = minf(_speed + 900.0 * delta, 520.0)
		global_position = global_position.move_toward(center, _speed * delta)
	if d < 12.0 and _t > 0.2:
		_collect()


func _collect() -> void:
	match kind:
		"coin":
			Game.add_coins(1)
			Sfx.play("coin", -6.0, 0.15)
		"key":
			Game.progress.keys = int(Game.progress.keys) + 1
			Sfx.play("key")
			if Game.main:
				Game.main.toast("Você encontrou a Chave do Guarda.")
		"relic":
			Game.gain_relic(id)
			Sfx.play("heart")
			if Game.main:
				var rd: Dictionary = Game.RelicData.RELICS[id]
				Game.main.show_unlock("Relíquia: " + String(rd.nome), String(rd.desc) + "\nTroque as relíquias equipadas descansando num estandarte.")
			queue_free()
			return
		"fragment":
			Sfx.play("heart")
			if Game.level:
				Game.level.fx("effects/spark_magic", global_position, false, true)
				Game.add_fragment(Game.level.region, id)
		"heart":
			Game.progress.max_hp = int(Game.progress.max_hp) + 20
			if Game.player:
				Game.player.max_hp = Game.max_hp()
				Game.player.hp = Game.player.max_hp
				Game.player.hp_changed.emit()
			Sfx.play("heart")
			if Game.main:
				Game.main.toast("Fragmento de Vida! Sua vida máxima aumentou para sempre.")
	if id != "" and kind != "relic":
		Game.mark("collected", id)
		Game.save_progress()
	if Game.level and kind != "coin":
		Game.level.fx("effects/flare", global_position + Vector2(0, 10), false, true)
	queue_free()
