extends Node
## Áudio (autoload "Sfx"): efeitos com várias vozes simultâneas e música com transição suave.

const SFX_DIR := "res://assets/audio/sfx/"
const MUSIC_DIR := "res://assets/audio/music/"
const VOICES := 16

var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _cache := {}
var _music_a: AudioStreamPlayer
var _music_b: AudioStreamPlayer
var _current_music := ""
var _last_play := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_ensure_bus("Musica")
	_ensure_bus("Efeitos")
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = "Efeitos"
		add_child(p)
		_players.append(p)
	_music_a = AudioStreamPlayer.new()
	_music_b = AudioStreamPlayer.new()
	for m in [_music_a, _music_b]:
		m.bus = "Musica"
		add_child(m)
	apply_volumes()
	Game.settings_changed.connect(apply_volumes)


## Os canais "Musica" e "Efeitos" já vêm de default_bus_layout.tres (no navegador eles
## precisam existir desde o início, senão o som não sai). Isto é só uma garantia extra.
func _ensure_bus(bus_name: String) -> void:
	if AudioServer.get_bus_index(bus_name) == -1:
		AudioServer.add_bus()
		var idx := AudioServer.bus_count - 1
		AudioServer.set_bus_name(idx, bus_name)
		AudioServer.set_bus_send(idx, "Master")


func _db(v: float) -> float:
	return linear_to_db(maxf(0.0001, v))


func apply_volumes() -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Musica"), _db(float(Game.settings.music_volume)))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Efeitos"), _db(float(Game.settings.sfx_volume)))


func _stream(path: String) -> AudioStream:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path]


## Toca um efeito. pitch_var sorteia uma pequena variação de tom para evitar repetição.
func play(sfx_name: String, volume_db := 0.0, pitch_var := 0.06) -> void:
	var now := Time.get_ticks_msec()
	if _last_play.get(sfx_name, -1000) > now - 30:
		return  # evita empilhar o mesmo som no mesmo quadro
	_last_play[sfx_name] = now
	var s := _stream(SFX_DIR + sfx_name + ".wav")
	if s == null:
		return
	var p := _players[_next]
	_next = (_next + 1) % VOICES
	p.stream = s
	p.volume_db = volume_db
	p.pitch_scale = 1.0 + randf_range(-pitch_var, pitch_var)
	p.play()


func play_music(track: String, fade := 1.2) -> void:
	if track == _current_music:
		return
	_current_music = track
	var s := _stream(MUSIC_DIR + track + ".ogg")
	var old := _music_a
	_music_a = _music_b
	_music_b = old
	if s != null:
		if s is AudioStreamOggVorbis:
			s.loop = track != "vitoria"
		_music_a.stream = s
		_music_a.volume_db = -40.0
		_music_a.play()
		var tw := create_tween()
		tw.tween_property(_music_a, "volume_db", 0.0, fade)
	var tw2 := create_tween()
	tw2.tween_property(_music_b, "volume_db", -40.0, fade)
	tw2.tween_callback(_music_b.stop)


func stop_music(fade := 1.0) -> void:
	_current_music = ""
	var tw := create_tween()
	tw.tween_property(_music_a, "volume_db", -40.0, fade)
	tw.tween_callback(_music_a.stop)
