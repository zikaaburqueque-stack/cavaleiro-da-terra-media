extends Node2D
func _ready() -> void:
	if "--autotest" in OS.get_cmdline_user_args():
		print("AUTOTEST OK")
		get_tree().quit()
