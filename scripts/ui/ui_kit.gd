extends RefCounted
## Tema visual e construtores de interface (painéis, botões, textos) usados pelos menus e HUD.

const FONT_PATH := "res://assets/ui/fonts/Lora.ttf"
const GOLD := Color(0.91, 0.72, 0.31)
const PARCH := Color(0.93, 0.88, 0.78)
const DIM := Color(0.65, 0.6, 0.55)
const DARK := Color(0.07, 0.05, 0.09, 0.92)

static var _theme: Theme = null
static var _font: Font = null
static var _bold: FontVariation = null


static func font() -> Font:
	if _font == null:
		_font = load(FONT_PATH)
	return _font


static func bold() -> FontVariation:
	if _bold == null:
		_bold = FontVariation.new()
		_bold.base_font = font()
		_bold.variation_opentype = {"wght": 700}
	return _bold


static func text_scale() -> float:
	return [0.85, 1.0, 1.2][clampi(int(Game.settings.get("text_size", 1)), 0, 2)]


static func theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = font()
	t.default_font_size = 9
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(0.13, 0.1, 0.15, 0.95)
	normal.border_color = Color(0.42, 0.33, 0.25)
	normal.set_border_width_all(1)
	normal.set_corner_radius_all(1)
	normal.content_margin_left = 8
	normal.content_margin_right = 8
	normal.content_margin_top = 2
	normal.content_margin_bottom = 2
	var hover: StyleBoxFlat = normal.duplicate()
	hover.bg_color = Color(0.25, 0.17, 0.14, 0.98)
	hover.border_color = GOLD
	var pressed: StyleBoxFlat = hover.duplicate()
	pressed.bg_color = Color(0.36, 0.22, 0.15, 1)
	var disabled: StyleBoxFlat = normal.duplicate()
	disabled.bg_color = Color(0.1, 0.08, 0.1, 0.8)
	disabled.border_color = Color(0.25, 0.22, 0.22)
	for s in ["normal"]:
		t.set_stylebox(s, "Button", normal)
	t.set_stylebox("hover", "Button", hover)
	t.set_stylebox("focus", "Button", hover)
	t.set_stylebox("pressed", "Button", pressed)
	t.set_stylebox("disabled", "Button", disabled)
	t.set_color("font_color", "Button", PARCH)
	t.set_color("font_hover_color", "Button", Color(1, 0.92, 0.7))
	t.set_color("font_focus_color", "Button", Color(1, 0.92, 0.7))
	t.set_color("font_disabled_color", "Button", Color(0.45, 0.42, 0.4))
	t.set_color("font_color", "Label", PARCH)
	t.set_color("font_outline_color", "Label", Color(0.05, 0.03, 0.06))
	t.set_constant("outline_size", "Label", 2)
	var panel := StyleBoxTexture.new()
	panel.texture = load("res://assets/ui/panel.png")
	panel.set_texture_margin_all(6)
	panel.content_margin_left = 10
	panel.content_margin_right = 10
	panel.content_margin_top = 8
	panel.content_margin_bottom = 8
	t.set_stylebox("panel", "PanelContainer", panel)
	var slider_bg := StyleBoxFlat.new()
	slider_bg.bg_color = Color(0.2, 0.16, 0.2)
	slider_bg.content_margin_top = 2
	slider_bg.content_margin_bottom = 2
	t.set_stylebox("slider", "HSlider", slider_bg)
	var grab := StyleBoxFlat.new()
	grab.bg_color = GOLD
	t.set_stylebox("grabber_area", "HSlider", grab)
	t.set_stylebox("grabber_area_highlight", "HSlider", grab)
	t.set_color("font_color", "CheckButton", PARCH)
	t.set_stylebox("normal", "CheckButton", normal)
	t.set_stylebox("hover", "CheckButton", hover)
	t.set_stylebox("focus", "CheckButton", hover)
	t.set_stylebox("pressed", "CheckButton", normal)
	t.set_stylebox("hover_pressed", "CheckButton", hover)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.2, 0.16, 0.2)
	t.set_stylebox("scroll", "VScrollBar", sb)
	var gb := StyleBoxFlat.new()
	gb.bg_color = Color(0.5, 0.4, 0.3)
	t.set_stylebox("grabber", "VScrollBar", gb)
	_theme = t
	return t


static func label(text: String, size := 9, col := PARCH, is_bold := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", int(round(size * text_scale())))
	l.add_theme_color_override("font_color", col)
	if is_bold:
		l.add_theme_font_override("font", bold())
	return l


static func wrap_label(text: String, width: float, size := 8, col := PARCH) -> Label:
	var l := label(text, size, col)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(width, 0)
	return l


static func button(text: String, cb: Callable, size := 9) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_size_override("font_size", int(round(size * text_scale())))
	b.pressed.connect(func():
		Sfx.play("ui_select")
		cb.call())
	b.focus_entered.connect(func(): Sfx.play("ui_move", -6.0, 0.0))
	b.mouse_entered.connect(func(): b.grab_focus())
	return b


static func panel() -> PanelContainer:
	return PanelContainer.new()


static func icon(path: String, scale := 1.0) -> TextureRect:
	var r := TextureRect.new()
	r.texture = load(path)
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.custom_minimum_size = r.texture.get_size() * scale
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return r


static func fill_text(s: String) -> String:
	## Substitui {acao} pela tecla configurada.
	var out := s
	for a in Game.ACTIONS.keys():
		out = out.replace("{%s}" % a, "[" + Game.primary_key_name(a) + "]")
	return out
