extends CanvasLayer
## Controles de toque para celular: analógico à esquerda e botões de ação à direita.
## Aparecem só em tela de toque (ou se ligados nas configurações) e somem quando há um menu aberto.

const T := "res://assets/ui/touch/"
const UI := preload("res://scripts/ui/ui_kit.gd")
const STICK_CENTER := Vector2(70, 204)   # lugar de descanso do analógico
const STICK_RADIUS := 34.0
const POTION_POS := Vector2(26, 118)
const BTN_ALPHA := 0.78
const ABILITY_ROW := [Vector2(296, 120), Vector2(336, 120), Vector2(376, 120), Vector2(416, 120)]

var stick_base: Sprite2D
var stick_knob: Sprite2D
var _stick_index := -1
var _stick_vec := Vector2.ZERO
var _stick_origin := STICK_CENTER  # o analógico aparece onde o dedo encostou
var abilities_open := false
var buttons: Array = []
var key_tags: Array = []  # [ação, Label]: letra do teclado no canto de cada botão
var _tag_t := 0.0
var root_node: Node2D
var right_node: Node2D  # botões presos no canto direito (acompanham telas mais largas)
var center_node: Node2D
var ents := {}  # ação -> {"b", "tag", "def", "r", "holder", "center"}
var editing := false
var _drag := ""
var _drag_idx := -1
var edit_ui: Control


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	root_node = Node2D.new()
	add_child(root_node)
	right_node = Node2D.new()
	root_node.add_child(right_node)
	center_node = Node2D.new()
	root_node.add_child(center_node)
	stick_base = _sprite(T + "stick_base.png", STICK_CENTER, 1.0)
	stick_knob = _sprite(T + "stick_knob.png", STICK_CENTER, 1.0)
	# botões principais (direita), maiores e bem separados para o dedo não pegar o vizinho
	_button("atacar", T + "ic_atacar.png", Vector2(432, 214), 30.0)
	_button("pular", T + "ic_pular.png", Vector2(370, 240), 23.0)
	_button("esquivar", T + "ic_esquivar.png", Vector2(448, 150), 20.0)
	_button("secundario", T + "ic_carregar.png", Vector2(366, 180), 20.0)
	_button("interagir", T + "ic_interagir.png", Vector2(306, 184), 17.0)
	# um botão só para as habilidades: abre a fileira com as 4 (Q, R, C e V)
	_button("_habilidades", "res://assets/ui/ability_furia.png", Vector2(310, 238), 19.0)
	var hab_icons := ["ability_sismico", "ability_devastador", "ability_giratoria", "ability_furia"]
	for i in 4:
		_button("habilidade%d" % (i + 1), "res://assets/ui/%s.png" % hab_icons[i], ABILITY_ROW[i], 16.0)
	_button("pocao", "res://assets/ui/potion.png", POTION_POS, 16.0)
	_button("pausar", T + "ic_pausa.png", Vector2(240, 14), 11.0)
	stick_base.modulate.a = 0.45
	stick_knob.modulate.a = 0.55
	_show_abilities(false)
	refresh_visibility()


func _sprite(path: String, pos: Vector2, sc: float) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(path)
	s.position = pos
	s.scale = Vector2(sc, sc)
	root_node.add_child(s)
	return s


## Cria um botão de toque ligado a uma ação do jogo (o próprio Godot aperta a ação).
## A posição pode ter sido mudada pelo jogador no editor de botões.
func _button(action: String, icon_path: String, pos: Vector2, radius: float) -> void:
	var default_pos := pos
	var holder := _holder(pos)
	var lay: Dictionary = Game.settings.get("touch_layout", {})
	if lay.has(action):
		pos += Vector2(float(lay[action][0]), float(lay[action][1]))
	var b := TouchScreenButton.new()
	var tex: Texture2D = load(T + "btn.png")
	b.texture_normal = tex
	b.texture_pressed = load(T + "btn_on.png")
	var sc := radius * 2.0 / float(tex.get_width())
	b.scale = Vector2(sc, sc)
	b.position = pos - Vector2(radius, radius)
	var shape := CircleShape2D.new()
	shape.radius = tex.get_width() / 2.0  # do tamanho do desenho: sem sobra para o vizinho
	b.shape = shape
	b.shape_centered = true
	b.action = action if not action.begins_with("_") else ""
	b.passby_press = false
	b.modulate.a = BTN_ALPHA
	if action == "_habilidades":
		b.pressed.connect(func(): _show_abilities(not abilities_open))
	holder.add_child(b)
	var ic := Sprite2D.new()
	ic.texture = load(icon_path)
	ic.position = Vector2(tex.get_width(), tex.get_height()) / 2.0
	var isz: float = maxf(ic.texture.get_width(), ic.texture.get_height())
	ic.scale = Vector2.ONE * (tex.get_width() * 0.62 / isz)
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	b.add_child(ic)
	buttons.append(b)
	ents[action] = {"b": b, "tag": null, "def": default_pos, "r": radius, "holder": holder, "center": pos}
	if action != "pausar" and not action.begins_with("_"):
		_key_tag(action, pos + Vector2(radius * 0.62, -radius * 0.95), holder)
		ents[action].tag = key_tags[-1][1]


## Etiqueta com a tecla da ação (a mesma que aparece nos avisos, como "[E] Descansar").
func _key_tag(action: String, pos: Vector2, holder: Node2D) -> void:
	var l := Label.new()
	l.theme = UI.theme()
	l.add_theme_font_override("font", UI.bold())
	l.add_theme_font_size_override("font_size", 7)
	l.add_theme_color_override("font_color", UI.GOLD)
	l.add_theme_color_override("font_outline_color", Color(0.06, 0.04, 0.08))
	l.add_theme_constant_override("outline_size", 3)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size = Vector2(36, 10)
	l.position = pos - Vector2(18, 5)
	holder.add_child(l)
	key_tags.append([action, l])
	_refresh_tags()


func _refresh_tags() -> void:
	for t in key_tags:
		t[1].text = Game.primary_key_name(t[0])


## Botões à direita da metade da tela ficam no nó que acompanha a borda direita.
func _holder(pos: Vector2) -> Node2D:
	if absf(pos.x - 240.0) < 1.0:
		return center_node
	return right_node if pos.x > 240.0 else root_node


func _layout() -> void:
	var extra := get_viewport().get_visible_rect().size.x - 480.0
	right_node.position.x = extra
	center_node.position.x = extra * 0.5


func is_wanted() -> bool:
	return Game.touch_mode()


func refresh_visibility() -> void:
	var main = Game.main
	var show: bool = editing or (is_wanted() and main != null and main.in_game and main.menu_box == null and not get_tree().paused)
	root_node.visible = show
	if not show and _stick_index != -1:
		_release_stick()


func _process(delta: float) -> void:
	refresh_visibility()
	_layout()
	_tag_t -= delta
	if _tag_t <= 0.0 and root_node.visible:
		_tag_t = 0.5
		_refresh_tags()
	stick_base.position = _stick_origin
	stick_knob.position = _stick_origin + _stick_vec * STICK_RADIUS
	if abilities_open and not editing:
		for i in 4:
			if Input.is_action_just_pressed("habilidade%d" % (i + 1)):
				_show_abilities(false)


## Mostra ou esconde a fileira das 4 habilidades.
func _show_abilities(on: bool) -> void:
	abilities_open = on
	for i in 4:
		var a := "habilidade%d" % (i + 1)
		if ents.has(a):
			ents[a].b.visible = on or editing
			if ents[a].tag:
				ents[a].tag.visible = on or editing


func _input(event: InputEvent) -> void:
	if not root_node.visible:
		return
	if editing:
		_edit_input(event)
		return
	if event is InputEventScreenTouch:
		if event.pressed and _stick_index == -1 and _in_stick_zone(event.position):
			_stick_index = event.index
			_stick_origin = event.position
			stick_base.modulate.a = 0.9
			stick_knob.modulate.a = 1.0
			_update_stick(event.position)
			get_viewport().set_input_as_handled()
		elif not event.pressed and event.index == _stick_index:
			_release_stick()
	elif event is InputEventScreenDrag and event.index == _stick_index:
		_update_stick(event.position)
		get_viewport().set_input_as_handled()


## Área do analógico: perto do círculo ou na parte de baixo à esquerda. Fica longe do botão
## da poção (F), senão o analógico "rouba" o toque e a poção não funciona.
func _in_stick_zone(pos: Vector2) -> bool:
	var pot: Vector2 = ents.pocao.center if ents.has("pocao") else POTION_POS
	if pos.distance_to(pot) < 24.0:
		return false
	# analógico móvel: qualquer ponto da metade esquerda, abaixo do painel da vida
	var vw: float = get_viewport().get_visible_rect().size.x
	return pos.x < vw * 0.42 and pos.y > 64.0


func _update_stick(pos: Vector2) -> void:
	var v := (pos - _stick_origin) / STICK_RADIUS
	# se o dedo vai longe, o analógico acompanha
	if v.length() > 1.4:
		_stick_origin = pos - v.normalized() * STICK_RADIUS * 1.4
		v = (pos - _stick_origin) / STICK_RADIUS
	if v.length() > 1.0:
		v = v.normalized()
	_stick_vec = v
	_set_axis("mover_direita", v.x)
	_set_axis("mover_esquerda", -v.x)
	_set_axis("baixo", v.y if v.y > 0.55 else 0.0)
	_set_axis("cima", -v.y if v.y < -0.55 else 0.0)


func _set_axis(action: String, val: float) -> void:
	if val > 0.25:
		Input.action_press(action, clampf(val * 1.3, 0.0, 1.0))
	elif Input.is_action_pressed(action):
		Input.action_release(action)


func _release_stick() -> void:
	_stick_index = -1
	_stick_vec = Vector2.ZERO
	_stick_origin = STICK_CENTER
	stick_base.modulate.a = 0.45
	stick_knob.modulate.a = 0.55
	for a in ["mover_direita", "mover_esquerda", "cima", "baixo"]:
		if Input.is_action_pressed(a):
			Input.action_release(a)


# ------------------------------------------------------------------ editor de botões
## Abre o modo de edição: o jogo pausa e cada botão pode ser arrastado para outro lugar.
func start_edit() -> void:
	editing = true
	get_tree().paused = true
	for a in ents.keys():
		ents[a].b.action = ""  # não aperta nada enquanto edita
	_show_abilities(true)
	if edit_ui == null:
		edit_ui = Control.new()
		edit_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
		edit_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
		edit_ui.theme = UI.theme()
		var v := VBoxContainer.new()
		v.position = Vector2(170, 52)
		v.custom_minimum_size = Vector2(140, 0)
		v.add_child(UI.label("Arraste os botões para onde quiser", 8, UI.GOLD, true))
		var h := HBoxContainer.new()
		h.add_child(UI.button("Pronto", stop_edit, 8))
		h.add_child(UI.button("Restaurar", reset_layout, 8))
		v.add_child(h)
		edit_ui.add_child(v)
		add_child(edit_ui)
	edit_ui.visible = true
	root_node.visible = true


func stop_edit() -> void:
	editing = false
	_drag = ""
	for a in ents.keys():
		ents[a].b.action = a if not a.begins_with("_") else ""
	_show_abilities(false)
	if edit_ui:
		edit_ui.visible = false
	Game.save_settings()
	get_tree().paused = false


func reset_layout() -> void:
	Game.settings.touch_layout = {}
	for a in ents.keys():
		_move_to(a, ents[a].def)
	Game.save_settings()


func _move_to(a: String, center: Vector2) -> void:
	var e: Dictionary = ents[a]
	var r: float = e.r
	e.center = center
	e.b.position = center - Vector2(r, r)
	if e.tag:
		e.tag.position = center + Vector2(r * 0.62, -r * 0.95) - Vector2(18, 5)


func _edit_input(event: InputEvent) -> void:
	var pos := Vector2.ZERO
	var pressed := false
	var released := false
	var moved := false
	var idx := 0
	if event is InputEventScreenTouch:
		pos = event.position
		idx = event.index
		pressed = event.pressed
		released = not event.pressed
	elif event is InputEventScreenDrag:
		pos = event.position
		idx = event.index
		moved = true
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		pos = event.position
		idx = 99
		pressed = event.pressed
		released = not event.pressed
	elif event is InputEventMouseMotion and _drag != "" and _drag_idx == 99:
		pos = event.position
		idx = 99
		moved = true
	else:
		return
	if pressed and _drag == "":
		var best := ""
		var bd := 9999.0
		for a in ents.keys():
			var c: Vector2 = ents[a].holder.position + ents[a].center
			var d := pos.distance_to(c)
			if d < float(ents[a].r) + 8.0 and d < bd:
				best = a
				bd = d
		if best != "":
			_drag = best
			_drag_idx = idx
			get_viewport().set_input_as_handled()
	elif moved and _drag != "" and idx == _drag_idx:
		var vs := get_viewport().get_visible_rect().size
		var p := Vector2(clampf(pos.x, 10, vs.x - 10), clampf(pos.y, 10, vs.y - 10))
		_move_to(_drag, p - ents[_drag].holder.position)
		get_viewport().set_input_as_handled()
	elif released and _drag != "" and idx == _drag_idx:
		var e: Dictionary = ents[_drag]
		var lay: Dictionary = Game.settings.get("touch_layout", {})
		var off: Vector2 = e.center - e.def
		lay[_drag] = [off.x, off.y]
		Game.settings.touch_layout = lay
		_drag = ""
		get_viewport().set_input_as_handled()
