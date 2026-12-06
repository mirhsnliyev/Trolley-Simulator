@tool
extends Node
## Birdəfəlik generator: audio/lever.wav (qısa metal "klik-klak") sintez edir. Oyun bu faylı yükləmir.
## İşlətmək: skripti redaktordakı hər hansı node-a qoş və `run()` metodunu çağır (sonra ayır; səhnəni saxlama). Xarici fayl/internet lazım deyil, nəticə deterministikdir.
## Metod: hər "klik" = qısa süzülmüş səs-küy partlayışı + 4 qeyri-harmonik metal tonu (sürətlə sönən sinuslar).

const RATE := 44100
const LEN := 0.22          # saniyə
const PARTIALS := [1850.0, 2960.0, 4380.0, 6100.0]
const P_AMP := [1.0, 0.7, 0.45, 0.25]
const P_DECAY := [60.0, 80.0, 110.0, 140.0]   # 1/s


func run(path: String = "res://audio/lever.wav") -> String:
	var n := int(RATE * LEN)
	var buf := PackedFloat32Array()
	buf.resize(n)
	var rng := RandomNumberGenerator.new()
	rng.seed = 20260206
	# klik (yüksək, yüngül) və klak (daha alçaq, güclü), 70 ms fasilə ilə
	_click(buf, rng, 0.000, 1.00, 0.55)
	_click(buf, rng, 0.070, 0.78, 1.00)
	var peak := 0.0
	for v in buf:
		peak = maxf(peak, absf(v))
	var gain := 0.8 / maxf(peak, 0.0001)
	var fade := int(RATE * 0.006)
	var pcm := PackedByteArray()
	pcm.resize(n * 2)
	for i in n:
		var v: float = buf[i] * gain
		if i > n - fade:
			v *= float(n - i) / float(fade)
		pcm.encode_s16(i * 2, int(clampf(v, -1.0, 1.0) * 32767.0))
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		return "XƏTA: açılmadı " + path
	f.store_buffer("RIFF".to_ascii_buffer())
	f.store_32(36 + pcm.size())
	f.store_buffer("WAVEfmt ".to_ascii_buffer())
	f.store_32(16)
	f.store_16(1)           # PCM
	f.store_16(1)           # mono
	f.store_32(RATE)
	f.store_32(RATE * 2)
	f.store_16(2)
	f.store_16(16)
	f.store_buffer("data".to_ascii_buffer())
	f.store_32(pcm.size())
	f.store_buffer(pcm)
	f.close()
	var fs = Engine.get_singleton("EditorInterface")
	if fs != null:
		fs.get_resource_filesystem().scan()
	return "OK %s: %d nümunə, %d bayt, pik(əvvəl)=%.3f" % [path, n, 44 + pcm.size(), peak]


func _click(buf: PackedFloat32Array, rng: RandomNumberGenerator, t0: float, pitch: float, amp: float) -> void:
	var s0 := int(t0 * RATE)
	var lp := 0.0
	for i in range(s0, buf.size()):
		var t := float(i - s0) / RATE
		var v := 0.0
		for k in PARTIALS.size():
			v += P_AMP[k] * exp(-t * P_DECAY[k]) * sin(TAU * PARTIALS[k] * pitch * t)
		# süzülmüş səs-küy partlayışı (ilk ~8 ms): mexaniki zərbə hissi
		lp += (rng.randf_range(-1.0, 1.0) - lp) * 0.35
		v += 1.4 * lp * exp(-t * 650.0)
		buf[i] += v * amp
