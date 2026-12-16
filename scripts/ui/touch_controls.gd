extends CanvasLayer
## Controles de toque para celular: analógico à esquerda e botões de ação à direita.
## Aparecem só em tela de toque (ou se ligados nas configurações) e somem quando há um menu aberto.

const T := "res://assets/ui/touch/"
const STICK_CENTER := Vector2(62, 206)
const STICK_RADIUS := 34.0

var stick_base: Sprite2D
var stick_knob: Sprite2D
var _stick_index := -1
var _stick_vec := Vector2.ZERO
var buttons: Array = []
var root_node: Node2D


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	root_node = Node2D.new()
	add_child(root_node)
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
	_button("pocao", "res://assets/ui/potion.png", Vector2(22, 136), 13.0)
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
	root_node.add_child(b)
	var ic := Sprite2D.new()
	ic.texture = load(icon_path)
	ic.position = Vector2(tex.get_width(), tex.get_height()) / 2.0
	var isz: float = maxf(ic.texture.get_width(), ic.texture.get_height())
	ic.scale = Vector2.ONE * (tex.get_width() * 0.62 / isz)
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	b.add_child(ic)
	buttons.append(b)


func is_wanted() -> bool:
	return Game.touch_mode()


func refresh_visibility() -> void:
	var main = Game.main
	var show: bool = is_wanted() and main != null and main.in_game and main.menu_box == null and not get_tree().paused
	root_node.visible = show
	if not show and _stick_index != -1:
		_release_stick()


func _process(_delta: float) -> void:
	refresh_visibility()
	stick_knob.position = STICK_CENTER + _stick_vec * STICK_RADIUS


func _input(event: InputEvent) -> void:
	if not root_node.visible:
		return
	if event is InputEventScreenTouch:
		if event.pressed and _stick_index == -1 and event.position.x < 200 and event.position.y > 110:
			_stick_index = event.index
			_update_stick(event.position)
			get_viewport().set_input_as_handled()
		elif not event.pressed and event.index == _stick_index:
			_release_stick()
	elif event is InputEventScreenDrag and event.index == _stick_index:
		_update_stick(event.position)
		get_viewport().set_input_as_handled()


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
