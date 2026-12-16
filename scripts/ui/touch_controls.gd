extends CanvasLayer
## Controles de toque para celular: analógico à esquerda e botões de ação à direita.
## Aparecem só em tela de toque (ou se ligados nas configurações) e somem quando há um menu aberto.

const T := "res://assets/ui/touch/"
const UI := preload("res://scripts/ui/ui_kit.gd")
const STICK_CENTER := Vector2(62, 206)
const STICK_RADIUS := 34.0
const POTION_POS := Vector2(24, 134)

var stick_base: Sprite2D
var stick_knob: Sprite2D
var _stick_index := -1
var _stick_vec := Vector2.ZERO
var buttons: Array = []
var key_tags: Array = []  # [ação, Label]: letra do teclado no canto de cada botão
var _tag_t := 0.0
var root_node: Node2D
var right_node: Node2D  # botões presos no canto direito (acompanham telas mais largas)
var center_node: Node2D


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
	# botões principais (direita)
	_button("atacar", T + "ic_atacar.png", Vector2(436, 214), 26.0)
	_button("pular", T + "ic_pular.png", Vector2(388, 242), 21.0)
	_button("esquivar", T + "ic_esquivar.png", Vector2(448, 160), 18.0)
	_button("secundario", T + "ic_carregar.png", Vector2(386, 194), 18.0)
	# habilidades (arco acima dos botões)
	var hab_icons := ["ability_sismico", "ability_devastador", "ability_giratoria", "ability_furia"]
	var hab_pos := [Vector2(322, 140), Vector2(350, 118), Vector2(384, 106), Vector2(420, 112)]
	for i in 4:
		_button("habilidade%d" % (i + 1), "res://assets/ui/%s.png" % hab_icons[i], hab_pos[i], 13.0)
	_button("interagir", T + "ic_interagir.png", Vector2(334, 246), 14.0)
	_button("pocao", "res://assets/ui/potion.png", POTION_POS, 15.0)
	_button("pausar", T + "ic_pausa.png", Vector2(240, 14), 11.0)
	refresh_visibility()


func _sprite(path: String, pos: Vector2, sc: float) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(path)
	s.position = pos
	s.scale = Vector2(sc, sc)
	root_node.add_child(s)
	return s


## Cria um botão de toque ligado a uma ação do jogo (o próprio Godot aperta a ação).
func _button(action: String, icon_path: String, pos: Vector2, radius: float) -> void:
	var b := TouchScreenButton.new()
	var tex: Texture2D = load(T + "btn.png")
	b.texture_normal = tex
	b.texture_pressed = load(T + "btn_on.png")
	var sc := radius * 2.0 / float(tex.get_width())
	b.scale = Vector2(sc, sc)
	b.position = pos - Vector2(radius, radius)
	var shape := CircleShape2D.new()
	shape.radius = tex.get_width() / 2.0 + 4.0
	b.shape = shape
	b.shape_centered = true
	b.action = action
	b.passby_press = false
	_holder(pos).add_child(b)
	var ic := Sprite2D.new()
	ic.texture = load(icon_path)
	ic.position = Vector2(tex.get_width(), tex.get_height()) / 2.0
	var isz: float = maxf(ic.texture.get_width(), ic.texture.get_height())
	ic.scale = Vector2.ONE * (tex.get_width() * 0.62 / isz)
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	b.add_child(ic)
	buttons.append(b)
	if action != "pausar":
		_key_tag(action, pos + Vector2(radius * 0.62, -radius * 0.95))


## Etiqueta com a tecla da ação (a mesma que aparece nos avisos, como "[E] Descansar").
func _key_tag(action: String, pos: Vector2) -> void:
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
	_holder(pos).add_child(l)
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
	var show: bool = is_wanted() and main != null and main.in_game and main.menu_box == null and not get_tree().paused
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
	stick_knob.position = STICK_CENTER + _stick_vec * STICK_RADIUS


func _input(event: InputEvent) -> void:
	if not root_node.visible:
		return
	if event is InputEventScreenTouch:
		if event.pressed and _stick_index == -1 and _in_stick_zone(event.position):
			_stick_index = event.index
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
	if pos.distance_to(POTION_POS) < 26.0:
		return false
	return pos.distance_to(STICK_CENTER) < STICK_RADIUS * 2.0 or (pos.x < 200.0 and pos.y > 160.0)


func _update_stick(pos: Vector2) -> void:
	var v := (pos - STICK_CENTER) / STICK_RADIUS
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
	for a in ["mover_direita", "mover_esquerda", "cima", "baixo"]:
		if Input.is_action_pressed(a):
			Input.action_release(a)
