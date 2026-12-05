extends Node
## SFX (autoload): sfx.py məntiqinin Godot variantı.
## Hadisə adı = fayl adı (roll, horn, scream, crunch, lever). Eyni hadisə üçün
## scream.wav, scream2.wav, scream_3.ogg kimi variantlar ola bilər: hər dəfə
## təsadüfi biri seçilir və pitch azca dəyişir. Fayl yoxdursa səs sadəcə çalınmır.

const DIR := "res://audio"
const EXTS := ["wav", "ogg", "mp3"]
const EVENTS := ["roll", "horn", "scream", "crunch", "lever"]

var _variants: Dictionary = {}   # ad -> Array[AudioStream]
var _loops: Dictionary = {}      # ad -> AudioStreamPlayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for ev in EVENTS:
		_variants[ev] = _find_variants(ev)
	_report()


## DIR içində "ad", "ad2", "ad_3" kimi fayllar tapır.
func _find_variants(ev: String) -> Array:
	var found: Array = []
	var dir := DirAccess.open(DIR)
	if dir == null:
		return found
	var names: Array = []
	for f in dir.get_files():
		# Export edilmiş layihədə fayllar ".import" / ".remap" şəkilçisi ilə görünür.
		var fn: String = f.trim_suffix(".import").trim_suffix(".remap")
		if fn.get_extension().to_lower() in EXTS:
			var base: String = fn.get_basename().to_lower().rstrip("0123456789_-")
			if base == ev and not names.has(fn):
				names.append(fn)
	names.sort()
	for fn in names:
		var stream := load(DIR + "/" + fn) as AudioStream
		if stream != null:
			found.append(stream)
	return found


func _report() -> void:
	print("--- SƏS DİAQNOSTİKASI ---")
	for ev in EVENTS:
		var n: int = _variants[ev].size()
		if n == 0:
			print("  %-7s: fayl TAPILMADI (audio/%s.wav və ya .ogg qoy)" % [ev, ev])
		else:
			print("  %-7s: %d variant" % [ev, n])
	print("-------------------------")


func has_event(ev: String) -> bool:
	return _variants.has(ev) and not _variants[ev].is_empty()


func _make_player(ev: String, vol: float, pitch: float) -> AudioStreamPlayer:
	var arr: Array = _variants.get(ev, [])
	if arr.is_empty():
		return null
	var p := AudioStreamPlayer.new()
	p.stream = arr.pick_random()
	p.volume_db = linear_to_db(maxf(vol, 0.0001))
	p.pitch_scale = pitch * randf_range(0.96, 1.04)
	add_child(p)
	return p


## Qısa səs. delay: gecikmə (s), maxlen: uzun fayl olsa bu saniyədən sonra kəs.
func play(ev: String, vol: float = 1.0, pitch: float = 1.0, delay: float = 0.0, maxlen: float = 0.0) -> void:
	if not has_event(ev):
		return
	if delay > 0.0:
		await get_tree().create_timer(delay).timeout
	var p := _make_player(ev, vol, pitch)
	if p == null:
		return
	p.finished.connect(p.queue_free)
	p.play()
	if maxlen > 0.0:
		# Lambda yox: p əvvəlcədən azad olunarsa (səs bitdi / stop_all) lambda tutumu "was freed" xətası verirdi.
		get_tree().create_timer(maxlen).timeout.connect(_cut_player.bind(p.get_instance_id()))


## maxlen vaxtı bitəndə səsi kəsir. Oyunçu artıq azad olunubsa heç nə etmir (instance id ilə yoxlanır).
func _cut_player(id: int) -> void:
	var p := instance_from_id(id) as AudioStreamPlayer
	if p != null and is_instance_valid(p):
		p.stop()
		p.queue_free()


## Fasiləsiz təkrarlanan səs (məs. roll).
func loop(ev: String, vol: float = 1.0, pitch: float = 1.0) -> void:
	stop_loop(ev)
	var p := _make_player(ev, vol, pitch)
	if p == null:
		return
	p.finished.connect(p.play)   # sonda yenidən başlat
	_loops[ev] = p
	p.play()


func set_loop_volume(ev: String, vol: float) -> void:
	if _loops.has(ev) and is_instance_valid(_loops[ev]):
		_loops[ev].volume_db = linear_to_db(maxf(vol, 0.0001))


func stop_loop(ev: String) -> void:
	if _loops.has(ev):
		var p: AudioStreamPlayer = _loops[ev]
		_loops.erase(ev)
		if is_instance_valid(p):
			p.stop()
			p.queue_free()


func stop_all() -> void:
	for ev in _loops.keys():
		stop_loop(ev)
	for c in get_children():
		if c is AudioStreamPlayer:
			c.stop()
			c.queue_free()


## F1: bütün səsləri ardıcıl çalır.
func test() -> void:
	var k := 0
	for ev in ["horn", "scream", "crunch", "lever"]:
		play(ev, 1.0, 1.0, k * 2.5 + 0.01, 2.2)
		k += 1
