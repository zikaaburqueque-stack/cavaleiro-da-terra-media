extends Node2D
## Placas (tutorial integrado ao cenário) e Pedras de Memória (registram a história no Diário).

var id := ""
var kind := "sign"
var content = ""
var spr: AnimatedSprite2D
var _shown := false


func setup(sign_id: String, k: String, c) -> void:
	id = sign_id
	kind = k
	content = c


func _ready() -> void:
	spr = AnimatedSprite2D.new()
	spr.sprite_frames = Game.strip_frames("props/sign" if kind == "sign" else "props/lore_stone")
	spr.offset = Vector2(0, -10 if kind == "sign" else -14)
	spr.play("default")
	add_child(spr)
	if kind == "lore":
		add_to_group("interactable")


func _process(_delta: float) -> void:
	if kind != "sign" or Game.player == null or Game.main == null:
		return
	if _shown and not Game.main.sign_box.visible:
		_shown = false  # um menu escondeu a placa; ela volta quando o jogo continuar
	var near: bool = global_position.distance_to(Game.player.global_position) < 44.0
	if near and not _shown:
		_shown = true
		Game.main.show_sign(self, String(content))
	elif not near and _shown:
		_shown = false
		Game.main.hide_sign(self)


func can_interact() -> bool:
	return kind == "lore"


func get_prompt() -> String:
	return "Ler pedra de memória"


func interact(_player) -> void:
	var new_entry := not Game.is_marked("lore", id)
	Game.mark("lore", id)
	Game.save_progress()
	Sfx.play("secret" if new_entry else "ui_select")
	if Game.main:
		Game.main.show_lore(content.titulo, content.texto, new_entry)
