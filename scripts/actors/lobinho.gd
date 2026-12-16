extends "res://scripts/actors/jumper.gd"
## Lobinho Sombrio: chamado pelo uivo do Lobo. Corre rápido e dá botes como o Saltador.


func _enemy_ready() -> void:
	enemy_name = "Lobinho Sombrio"
	max_hp = 40.0
	hp = max_hp
	speed = 95.0
	detect = 260.0
	coin_drop = 2
	contact_damage = 6.0
	hurt_size = Vector2(22, 14)
	setup_body(Vector2(18, 13), Game.L_ENEMY)
	setup_sprite("enemies/lobinho")
	play("idle")
	set_state("chase")
