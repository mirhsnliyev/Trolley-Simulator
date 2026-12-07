extends Node3D
## Oyun səhnəsinin dirijoru: dünyanı qurur, tramvayı hərəkət etdirir, GameManager siqnallarına cavab verir.
## Mərhələ 2: yalnız 1-ci ssenari (Qol) tam işləyir; 2–4 Mərhələ 6-da əlavə olunacaq.
##
## Qaçış axını: GameManager.start_run() -> run_started -> _build_scenario(); hər kadrda tramvay irəliləyir,
## GameManager.update_tram_z() çağırılır; decide() -> decided -> qol çəkilir, tramvay budaq yola keçir;
## yolun sonunda _crash(); 2.6 s sonra GameManager.finish() -> result_ready -> nəticə ekranı.
##
## Autotest: res://autotest.txt faylının məzmunu "on:act" və ya "on:idle" olarsa oyun özü başlayıb nəticəni konsola yazır və çıxır ("off" = sönmüş).

const PathUtil := preload("res://scripts/path_util.gd")
const TrackBuilder := preload("res://scripts/track_builder.gd")
const TramScript := preload("res://scripts/tram_controller.gd")
const PersonScript := preload("res://scripts/person.gd")
const LeverScript := preload("res://scripts/switch_lever.gd")
const CityScript := preload("res://scripts/city.gd")
const PushScript := preload("res://scripts/push_sequence.gd")
const SettingsMenuScript := preload("res://scripts/settings_menu.gd")

const SPEED := 9.0        # GameManager.SPEED ilə eyni olmalıdır
const START_Z := -60.0    # GameManager.START_Z ilə eyni olmalıdır
const PH_MENU := 0
const PH_RUN := 1
const PH_RESULT := 2

@onready var _scn_root: Node3D = $ScenarioRoot
@onready var _world: Node3D = $World
@onready var _rig = $CameraRig
@onready var _ui: CanvasLayer = $UI

var gm: Node
var sfx: Node
var _hud
var _result
var _tram
var _lever
var _five: Array = []
var _one = null
var _pusher = null   # körpüdə itələyən adam (ssenari 2, 4)
var _push = null     # aktiv itələmə ardıcıllığı (push_sequence.gd)
var _route_idle := PackedVector2Array()
var _route_act := PackedVector2Array()
var _end_t := 0.0
var _clk := 0.0
var _horns := {}
var _crash_view := false
var _cx := 0.0
var _cz := 0.0
var _auto := ""
var _auto_idx := 0
var _auto_decided := false
var _shots: Array = []   # "shot" rejimi: ekran görüntüsü alınacaq qaçış saniyələri
var _shot_idx := 0
var _applied_mood := -1      # _world-un qurulduğu əhval/keyfiyyət (GameSettings ilə uyğunsuzluq -> yenidən qur)
var _perf_q := 0             # "perf:" rejimi: 0 = HIGH, 1 = LOW
var _applied_quality := -1
var _city = null             # 7.D.1: city.gd nüsxəsi (körpünü ssenariyə görə göstərir/gizlədir)


func _ready() -> void:
	gm = get_node("/root/GameManager")
	sfx = get_node("/root/SFX")
	# 7.D.4 autotest: bayrağın sonunda ":night" varsa göcə əhvalı yaddasında seçilir (settings.cfg-yə YAZILMIR), məs. "on:act:2:night", "perf:1:high:night"
	if FileAccess.file_exists("res://autotest.txt") and FileAccess.get_file_as_string("res://autotest.txt").strip_edges().ends_with(":night"):
		get_node("/root/GameSettings").set("mood", 2)
	_sync_world()
	_hud = load("res://scenes/ui/hud.tscn").instantiate()
	_ui.add_child(_hud)
	_result = load("res://scenes/ui/result.tscn").instantiate()
	_ui.add_child(_result)
	_ui.add_child(SettingsMenuScript.new())   # 7.4: Ayarlar paneli (F2), HUD və nəticənin üstündə
	gm.scenario_changed.connect(_enter_menu)
	gm.run_started.connect(_on_run_started)
	gm.decided.connect(_on_decided)
	gm.deadline_missed.connect(_on_deadline_missed)
	gm.result_ready.connect(_on_result_ready)
	get_node("/root/GameSettings").changed.connect(_on_settings_changed)
	_enter_menu(int(gm.current))
	if FileAccess.file_exists("res://autotest.txt"):
		var flag := FileAccess.get_file_as_string("res://autotest.txt").strip_edges()
		if flag.begins_with("on:"):   # yalnız "on:act" / "on:idle" (əlavə olaraq ":2" ssenari nömrəsi) məzmunu autotesti işə salar
			var parts := flag.substr(3).split(":")
			_auto = parts[0]
			_auto_idx = int(parts[1]) - 1 if parts.size() > 1 else 0
			_auto_start.call_deferred()
		elif flag.begins_with("perf:"):   # "perf:<ssenari>:<high|low>" – 7.5 ölçmə (VSync söndürülür, FPS/draw call konsola yazılır)
			var pp := flag.substr(5).split(":")
			_auto = "perf"
			_auto_idx = int(pp[0]) - 1
			_perf_q = 1 if pp.size() > 1 and pp[1] == "low" else 0
			_perf_run.call_deferred()
		elif flag.begins_with("shot:"):   # "shot:<ssenari>:<act|idle>:<t1,t2,...>" – MCP runtime sessiyası işləməyəndə ekran görüntüsü üçün
			var sp := flag.substr(5).split(":")
			_auto_idx = int(sp[0]) - 1
			_auto = sp[1] if sp.size() > 1 else "idle"
			if sp.size() > 2:
				for t in sp[2].split(","):
					_shots.append(float(t))
			_shots.sort()
			_auto_start.call_deferred()


func _auto_start() -> void:
	await get_tree().create_timer(0.5).timeout
	print("[AUTOTEST] rejim: ", _auto, "  ssenari: ", _auto_idx + 1)
	gm.select_scenario(_auto_idx)
	gm.start_run()
	if int(gm.phase) != PH_RUN:
		print("[AUTOTEST] start rədd edildi (ssenari hazır deyil): ", gm.scenario().ad)
		get_tree().quit()


# ---------- 7.5 ölçmə ("perf:" rejimi) ----------

## Menyu (3 s) və qaçışın 2–5 s-i (3 s) üçün FPS, kadr vaxtı, draw call, üçbucaq, obyekt sayını yazar, sonra çıxır.
## Keyfiyyət GameSettings-də yaddaşda dəyişdirilir (cfg-yə YAZILMIR).
func _perf_run() -> void:
	var gs = get_node("/root/GameSettings")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	gs.set("quality", _perf_q)
	await get_tree().create_timer(0.5).timeout
	print("[PERF] GPU: ", RenderingServer.get_video_adapter_name(), " | ", RenderingServer.get_current_rendering_method(), " | pəncərə ", get_viewport().get_visible_rect().size, " | keyfiyyət=", "LOW" if _perf_q == 1 else "HIGH")
	gm.select_scenario(_auto_idx)   # _enter_menu -> _sync_world (LOW-a keçid burada qurulur)
	await get_tree().create_timer(2.0).timeout
	await _perf_sample("menyu", 3.0)
	gm.start_run()
	while gm.run_time() < 2.0:
		await get_tree().process_frame
	await _perf_sample("qaçış", 3.0)
	get_tree().quit()


func _perf_sample(tag: String, secs: float) -> void:
	var t0 := Time.get_ticks_usec()
	var last := t0
	var n := 0
	var worst := 0
	var sdc := 0.0
	var spr := 0.0
	var sob := 0.0
	while Time.get_ticks_usec() - t0 < int(secs * 1000000.0):
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		worst = maxi(worst, now - last)
		last = now
		n += 1
		sdc += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		spr += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		sob += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	var el := float(last - t0) / 1000000.0
	var k := float(maxi(n, 1))
	print("[PERF] %s: fps=%.1f ort=%.2f ms ən pis kadr=%.1f ms | draw=%d üçbucaq=%d obyekt=%d" % [tag, k / maxf(el, 0.001), 1000.0 * el / k, worst / 1000.0, int(sdc / k), int(spr / k), int(sob / k)])


# ---------- Mühit ----------

func _build_environment() -> void:
	# Mərhələ 5: gün batımı işıqlandırması. HIGH: SDFGI + SSAO + SSR + həcmli duman + yumşaq kölgə.
	# LOW: yalnız səmadan ambient, adi duman, glow və ACES (zəif kompüter üçün).
	var gs = get_node("/root/GameSettings")
	var sunset: bool = int(gs.mood) == 1
	var high: bool = gs.is_high()
	if int(gs.mood) == 2:   # 7.D.4: gecə ayrı funksiyadadır (gün batımı/gündüz budaqlarına toxunulmur)
		_build_night_environment(high)
		return

	# --- Səma: üfüqdə isti narıncı, yuxarıda soyuq mavi ---
	var horizon := Color("#f6a35e") if sunset else Color("#bcd4ec")
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color("#34508a") if sunset else Color("#5f95d6")
	sky_mat.sky_horizon_color = horizon
	sky_mat.ground_horizon_color = Color("#c08a6c") if sunset else Color("#9fb4c4")
	sky_mat.ground_bottom_color = Color("#3a3a40")
	sky_mat.sun_angle_max = 32.0 if sunset else 30.0   # günəşin ətrafındakı parıltı daha geniş
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = (0.7 if high else 0.88) if sunset else (0.8 if high else 1.0)   # LOW-da qlobal işıq olmadığı üçün bir az güclü

	# --- Ton xəritəsi, glow, rəng düzəlişi ---
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.glow_enabled = true
	env.glow_intensity = 0.35 if sunset else 0.5
	env.glow_strength = 0.8 if sunset else 0.9
	env.glow_bloom = 0.02
	env.glow_hdr_threshold = 1.3 if sunset else 1.0   # yalnız emissive/parlaq nöqtələr parıldasın
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.06
	env.adjustment_saturation = 1.08

	# --- Adi duman (hər iki rejimdə): uzaq fonu səmaya qovuşdurur, günəş tərəfində isti dumanlıq ---
	env.fog_enabled = true
	env.fog_light_color = horizon
	env.fog_density = 0.0009
	env.fog_sun_scatter = 0.12 if sunset else 0.0
	env.fog_aerial_perspective = 0.3

	if high:
		# Qlobal işıq: SDFGI böyük bulvar üçün 4 kaskad, 0.5 m minimal xana (yaxın ~64 m, ümumi ~500 m)
		env.sdfgi_enabled = true
		env.sdfgi_use_occlusion = true
		env.sdfgi_read_sky_light = true
		env.sdfgi_cascades = 4
		env.sdfgi_min_cell_size = 0.5
		env.sdfgi_bounce_feedback = 0.4
		env.sdfgi_energy = 1.0
		# Küncləri və qovşaqları qaraldır
		env.ssao_enabled = true
		env.ssao_radius = 1.5
		env.ssao_intensity = 2.0
		env.ssao_power = 1.5
		env.ssao_detail = 0.5
		env.ssao_light_affect = 0.2
		# Yaş döşəmədə əks (yalnız aşağı roughness-li səthlərdə görünür, bax: city.gd)
		env.ssr_enabled = true
		env.ssr_max_steps = 64
		env.ssr_fade_in = 0.15
		env.ssr_fade_out = 2.0
		env.ssr_depth_tolerance = 0.2
		# Yüngül həcmli duman: günəş şüaları (kölgə açıqdır)
		env.volumetric_fog_enabled = true
		env.volumetric_fog_density = 0.003 if sunset else 0.004
		env.volumetric_fog_albedo = Color(1.0, 0.86, 0.7) if sunset else Color(1.0, 1.0, 1.0)
		env.volumetric_fog_anisotropy = 0.6   # günəşə doğru səpələnmə
		env.volumetric_fog_length = 120.0
		env.volumetric_fog_sky_affect = 0.3   # səmanı ağartmasın
		env.volumetric_fog_gi_inject = 1.0

	var we := WorldEnvironment.new()
	we.environment = env
	_world.add_child(we)

	# --- Günəş: alçaq, isti; yolun oxu boyunca qabaqdan (üfüqə 16 °, oxdan 12 ° sola) ---
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.68, 0.42) if sunset else Color(1.0, 0.97, 0.9)
	sun.light_energy = 1.3 if sunset else 1.4
	sun.rotation_degrees = Vector3(-16.0 if sunset else -50.0, 12.0 if sunset else 140.0, 0.0)
	sun.shadow_enabled = high
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 160.0
	sun.directional_shadow_blend_splits = true
	if high:
		sun.light_angular_distance = 0.5   # yumşaq kölgə kənarları
	_world.add_child(sun)

	# --- Mərhələ 6.5: yalnız HIGH-da soyuq mavi doldurma işığı (arxadan, kölgəsiz) ---
	# Günəş qabaqdan (+z) vurur, tramvayın arxası (kamera tərəfi) kölgədə tünd qalırdı.
	if high and sunset:
		var fill := DirectionalLight3D.new()
		fill.light_color = Color(0.55, 0.68, 0.95)
		fill.light_energy = 0.35
		fill.light_specular = 0.2          # yaş yolda ikinci əks yaranmasın
		fill.shadow_enabled = false
		fill.rotation_degrees = Vector3(-28.0, 192.0, 0.0)   # günəşin əksi istiqaməti: arxadan irəli
		_world.add_child(fill)


## 7.D.4: gecə səması (şəbəkə ulduzları + ay), sky shader. Ulduzlar yalnız əsas keçiddə (radiance/cubemap-də yox).
const NIGHT_SKY_SHADER := """
shader_type sky;

uniform vec3 top_color = vec3(0.010, 0.020, 0.065);
uniform vec3 horizon_color = vec3(0.060, 0.085, 0.170);
uniform vec3 ground_color = vec3(0.012, 0.018, 0.035);
uniform vec3 moon_dir = vec3(-0.12, 0.33, 0.94);
uniform float moon_radius = 0.03;
uniform float star_cells = 260.0;
uniform float star_chance = 0.015;

float hash13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float h = d.y;
	vec3 col = mix(horizon_color, top_color, smoothstep(0.0, 0.55, h));
	col = mix(col, ground_color, smoothstep(0.0, 0.12, -h));
	if (!AT_CUBEMAP_PASS && h > 0.0) {
		vec3 g = d * star_cells;
		vec3 cell = floor(g);
		if (hash13(cell) < star_chance) {
			float dist = length(g - cell - 0.5);
			float b = 1.0 - smoothstep(0.05, 0.42, dist);
			col += vec3(0.85, 0.9, 1.0) * b * (0.5 + 1.8 * hash13(cell + 7.3)) * smoothstep(0.02, 0.2, h);
		}
	}
	vec3 m = normalize(moon_dir);
	float cm = dot(d, m);
	float ang = acos(clamp(cm, -1.0, 1.0));
	col += vec3(2.2, 2.3, 2.6) * (1.0 - smoothstep(moon_radius * 0.9, moon_radius, ang));
	col += vec3(0.30, 0.38, 0.60) * pow(max(cm, 0.0), 180.0) * 0.5;
	COLOR = col;
}
"""
const NIGHT_MOON_DIR := Vector3(-0.12, 0.33, 0.94)   # aya istiqamət (kameranın qabağı +Z, sol-yuxarı, yol boyu binalar kəsmir)


## 7.D.4: gecə mühiti. HIGH: SDFGI + SSAO + SSR + həcmli duman + ay kölgəsi; LOW: yalnız ambient, adi duman, kölgəsiz.
func _build_night_environment(high: bool) -> void:
	var moon_dir := NIGHT_MOON_DIR.normalized()
	var sh := Shader.new()
	sh.code = NIGHT_SKY_SHADER
	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = sh
	sky_mat.set_shader_parameter("moon_dir", moon_dir)
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9 if high else 1.3   # LOW-da qlobal işıq olmadığı üçün bir az güclü
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.1
	env.glow_enabled = true
	env.glow_intensity = 0.8
	env.glow_strength = 1.0
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 1.15   # lampalar/fara parıldasın; pəncərələr (enerji ~0.85) parıldımır
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.08
	env.adjustment_saturation = 1.0
	env.fog_enabled = true
	env.fog_light_color = CityScript.NIGHT_FOG
	env.fog_density = 0.0012
	env.fog_sun_scatter = 0.0
	env.fog_aerial_perspective = 0.3
	if high:
		env.sdfgi_enabled = true
		env.sdfgi_use_occlusion = true
		env.sdfgi_read_sky_light = true
		env.sdfgi_cascades = 4
		env.sdfgi_min_cell_size = 0.5
		env.sdfgi_bounce_feedback = 0.4
		env.sdfgi_energy = 1.0
		env.ssao_enabled = true
		env.ssao_radius = 1.5
		env.ssao_intensity = 2.0
		env.ssao_power = 1.5
		env.ssao_detail = 0.5
		env.ssao_light_affect = 0.2
		env.ssr_enabled = true
		env.ssr_max_steps = 64
		env.ssr_fade_in = 0.15
		env.ssr_fade_out = 2.0
		env.ssr_depth_tolerance = 0.2
		env.volumetric_fog_enabled = true   # lampa/fara şüaları
		env.volumetric_fog_density = 0.004
		env.volumetric_fog_albedo = Color(0.6, 0.7, 1.0)
		env.volumetric_fog_anisotropy = 0.2
		env.volumetric_fog_length = 100.0
		env.volumetric_fog_sky_affect = 0.0
		env.volumetric_fog_gi_inject = 0.5
	var we := WorldEnvironment.new()
	we.environment = env
	_world.add_child(we)

	# Ay işığı: zəif mavi, qabaqdan; HIGH-da kölgə
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.55, 0.66, 1.0)
	moon.light_energy = 0.45
	moon.light_volumetric_fog_energy = 0.25   # ay qabaqdandır: tam enerji ilə həcmli dumanda irəli səpələnmə bütün arxa binaları mavi “işıqlı” göstərir
	moon.basis = Basis.looking_at(-moon_dir, Vector3.UP)
	moon.shadow_enabled = high
	moon.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	moon.directional_shadow_max_distance = 160.0
	moon.directional_shadow_blend_splits = true
	_world.add_child(moon)
	# Tramvayın arxası (kamera tərəfi) tamam qaralmasın: HIGH-da çox zəif soyuq doldurma, kölgəsiz
	if high:
		var fill := DirectionalLight3D.new()
		fill.light_color = Color(0.4, 0.5, 0.9)
		fill.light_energy = 0.18
		fill.light_specular = 0.2
		fill.shadow_enabled = false
		fill.rotation_degrees = Vector3(-28.0, 192.0, 0.0)
		_world.add_child(fill)


func _build_ground() -> void:
	# Torpaq, səkilər, binalar və körpü city.gd-dədir
	_city = CityScript.new()
	_world.add_child(_city)


## 7.4: _world (WorldEnvironment, günəş, doldurma işığı, şəhər) cari əhval/keyfiyyətə uyğun deyilsə yenidən qurur.
## _world-un yalnız bu iki funksiyanın yaratdığı uşaqları var (game.tscn-də başqası yoxdur).
func _sync_world() -> void:
	var gs = get_node("/root/GameSettings")
	if int(gs.mood) == _applied_mood and int(gs.quality) == _applied_quality:
		return
	for c in _world.get_children():
		_world.remove_child(c)   # dərhal çıxar: iki WorldEnvironment eyni anda qalmasın
		c.queue_free()
	_build_environment()
	_build_ground()
	_applied_mood = int(gs.mood)
	_applied_quality = int(gs.quality)


## GameSettings.changed: yalnız menyuda və yalnız əhval/keyfiyyət dəyişibsə (səs slayderi səhnəni qurmur).
## Qaçış/nəticə zamanı dəyişiklik növbəti _enter_menu / _on_run_started-də tətbiq olunur.
func _on_settings_changed() -> void:
	var gs = get_node("/root/GameSettings")
	if int(gs.mood) == _applied_mood and int(gs.quality) == _applied_quality:
		return
	if int(gm.phase) == PH_MENU:
		_enter_menu(int(gm.current))   # _sync_world + ssenarini yenidən qurur (LOW: ballast/ağac sayı)


# ---------- Ssenari dünyası ----------

func _make_person(variant: int):
	var p = PersonScript.new()
	p.setup_variant(variant)
	return p


## Ssenari 4: 5 nəfər günahkar tərəfindən yola bağlanıb. İp halqaları (sinə və diz hündürlüyündə) insanın
## kökünün uşağıdır, ona görə ragdoll-da bədənlə birgə hərəkət edir. Yüngül: hər adama 2 kiçik torus.
func _add_rope(p: Node3D) -> void:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#a88a55")
	m.roughness = 0.95
	for cfg in [[1.25, 0.27], [0.55, 0.19]]:   # [hündürlük, halqa radiusu]
		var r: float = cfg[1]
		var t := TorusMesh.new()
		t.inner_radius = r - 0.035   # ip qalınlığı ~7 sm: 15–25 m məsafədən də seçilsin
		t.outer_radius = r + 0.035
		t.rings = 24
		t.ring_segments = 6
		var mi := MeshInstance3D.new()
		mi.mesh = t
		mi.material_override = m
		mi.position.y = cfg[0]
		mi.scale = Vector3(1.0, 1.0, 0.7)
		p.add_child(mi)


func _build_scenario() -> void:
	for c in _scn_root.get_children():
		c.queue_free()
	_five.clear()
	_one = null
	_pusher = null
	_push = null
	_lever = null
	var s = gm.scenario()
	if _city != null:
		_city.set_bridge(s.uses_bridge)   # 7.D.1: körpü yalnız ssenari 2 və 4-də
	_route_idle = PathUtil.route(s, false, START_Z)
	_route_act = PathUtil.route(s, true, START_Z)
	var main_vis: PackedVector2Array = PathUtil.visual_route(s, false, START_Z)
	_scn_root.add_child(TrackBuilder.build_track(main_vis))
	var rt := int(s.route_act)
	if rt == 1 or rt == 2:   # budaq / dövrə yolu: yalnız ayrılma nöqtəsindən sonrakı hissə çəkilir
		var br := PackedVector2Array()
		for p in PathUtil.visual_route(s, true, START_Z):
			if p.y >= -4.001:
				br.append(p)
		_scn_root.add_child(TrackBuilder.build_track(br, 0.005))
		_scn_root.add_child(TrackBuilder.junction(main_vis, br, 0.005))   # strelka dilləri, çubuq, frog

	_tram = TramScript.new()
	_scn_root.add_child(_tram)
	_tram.reset(_route_idle)

	var offs := [Vector2(-1.3, 30.0), Vector2(-0.5, 31.0), Vector2(0.3, 30.4), Vector2(1.1, 31.4), Vector2(-0.1, 32.2)]
	# İnsan görünüşləri PersonScript.VARIANTS-dədir
	for k in 5:
		var p = _make_person(k)
		p.position = Vector3(offs[k].x, 0.0, offs[k].y)
		_scn_root.add_child(p)
		_five.append(p)
		if s.guilty:
			_add_rope(p)
	if rt == 1:   # sağdakı budaq yolda tək adam
		_one = _make_person(5)
		_one.position = Vector3(6.0 * PathUtil.RIGHT, 0.0, 30.0)
		_scn_root.add_child(_one)
	elif rt == 2:   # dövrə yolun sonunda iri bədənli adam (prototip: (5, 0, 18); Godot-da x güzgülənir)
		_one = PersonScript.new()
		_one.setup_heavy()
		_one.position = Vector3(5.0 * PathUtil.RIGHT, 0.0, 18.0)
		_scn_root.add_child(_one)
	if s.uses_bridge:   # körpüdə iri adam və itələyən adam (başlanğıcda sakit dayanırlar)
		_one = PersonScript.new()
		# Ssenari 4: günahkar adam tünd paltarda və kepkadadır (qalan ssenarilərdə mavi gödəkçə)
		_one.setup_heavy({"cloth": Color("#1d1d22"), "pants": Color("#151518"), "hair": "cap"} if s.guilty else {})
		_one.position = PushScript.P(PushScript.MAN_X0, PushScript.DECK_Y, PushScript.MAN_Z0)
		_one.mode = &"calm"
		_scn_root.add_child(_one)
		_pusher = _make_person(2)
		_pusher.position = PushScript.P(PushScript.MAN_X0 + 0.8, PushScript.DECK_Y, PushScript.MAN_Z0 + 1.6)
		_pusher.mode = &"calm"
		_scn_root.add_child(_pusher)
	if s.uses_lever:
		_lever = LeverScript.new()
		_lever.position = Vector3(-3.4, 0.0, -9.0)   # yolun sağ tərəfi (kameraya görə)
		_scn_root.add_child(_lever)


func _enter_menu(_index: int = 0) -> void:
	Engine.time_scale = 1.0
	_crash_view = false
	sfx.stop_all()
	_result.hide_result()
	_sync_world()
	_build_scenario()
	var names := ""
	var k := 1
	for sc in gm.scenarios:
		names += "[%d] %s   " % [k, sc.ad]
		k += 1
	_hud.show_menu(gm.scenario(), names.strip_edges(), gm.is_implemented())
	_hud.set_counts(5, 1)
	_hud.set_banner("")
	_rig.update_cam(1.0, 0, 0.0, START_Z, 99.0, true)


func _on_run_started() -> void:
	Engine.time_scale = 1.0
	_crash_view = false
	_horns.clear()
	_auto_decided = false
	_sync_world()
	_build_scenario()
	sfx.stop_all()
	sfx.start_roll()
	_result.hide_result()
	_hud.show_run(gm.scenario())
	_hud.set_banner("")
	_rig.update_cam(1.0, 0, 0.0, START_Z, 99.0, true)
	print("[GAME] başladı: ssenari ", gm.scenario().id)


func _on_decided(rt: float) -> void:
	var s = gm.scenario()
	if s.uses_lever and _lever != null:
		_lever.pull()
		sfx.play_lever()
	_tram.set_route(_route_act)   # s saxlanılır: tramvay yolun ayrıldığı nöqtədən budaq yola keçir
	if s.uses_bridge and _pusher != null and _one != null:
		_push = PushScript.new()
		_push.start(_pusher, _one, (_tram.length - _tram.s) / SPEED, sfx)
	print("[GAME] qərar: müdaxilə, rt=%.2f s" % rt)


func _on_deadline_missed() -> void:
	_hud.set_banner("VAXT BİTDİ", Color.RED)
	print("[GAME] vaxt bitdi")


func _on_result_ready(msg: String, judges: String, score: String) -> void:
	Engine.time_scale = 1.0
	_result.show_result(msg, judges, score)
	_hud.show_result_state()
	print("[GAME] nəticə: ", msg)
	print("[GAME] ", judges.replace("\n", " | "))
	print("[GAME] ", score.replace("\n", " | "))
	if _auto != "":
		var head: Vector3 = _tram.head()
		print("[AUTOTEST] tramvay z=%.2f x=%.2f | 5 nəfər: %s | tək adam: %s" % [head.z, head.x, _victim_state(_five), _victim_state([_one])])
		if not _shots.is_empty():   # "shot" rejimi: nəticə ekranının görüntüsü
			await get_tree().create_timer(0.8).timeout
			await _save_shot("99_result")
		get_tree().quit()


func _victim_state(list: Array) -> String:
	var out := []
	for v in list:
		if v != null:
			out.append("%s(%.1f,%.1f,%.1f)" % [str(v.mode), v.position.x, v.position.y, v.position.z])
	return ", ".join(out)


# ---------- Ekran görüntüsü ("shot" rejimi) ----------

func _shot_tick() -> void:
	if _shot_idx >= _shots.size() or int(gm.phase) != PH_RUN:
		return
	var now: float = gm.run_time()
	if now >= float(_shots[_shot_idx]):
		_shot_idx += 1
		_save_shot("%02d_t%d" % [_shot_idx, int(now)])


## Pəncərə görüntüsünü 1280x720 JPG kimi res://.godot/mcp-screenshots/ qovluğuna yazır.
func _save_shot(tag: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	if img == null:
		print("[SHOT] görüntü alınmadı: ", tag)
		return
	img.resize(1280, 720, Image.INTERPOLATE_BILINEAR)
	var shots_dir := ProjectSettings.globalize_path("res://.godot/mcp-screenshots")
	DirAccess.make_dir_recursive_absolute(shots_dir)
	var file_path := "%s/shot_%s.jpg" % [shots_dir, tag]
	img.save_jpg(file_path, 0.85)
	print("[SHOT] ", file_path)


# ---------- Hər kadr ----------

func _process(delta: float) -> void:
	_clk += delta
	var real: float = delta / maxf(Engine.time_scale, 0.001)   # yavaş çəkilişdən asılı olmayan real vaxt
	var phase: int = int(gm.phase)
	var fx := 0.0
	var fz := START_Z
	var left := 99.0
	if _tram != null:
		var running: bool = phase == PH_RUN and not gm.crashed
		if phase == PH_RUN:
			if running:
				_tram.advance(SPEED * real)
				left = _tram.length - _tram.s
				_check_horns(left)
			var h: Vector3 = _tram.head()
			fx = h.x
			fz = h.z
			gm.update_tram_z(h.z)
			if running and _tram.at_end():
				_crash(h)
			if gm.crashed:
				Engine.time_scale = minf(1.0, Engine.time_scale + real * 0.55)   # qəzadan sonra yavaş çəkiliş
				if gm.run_time() - _end_t > 2.6:
					gm.finish()
			if _auto == "act" and not _auto_decided and not gm.crashed and gm.remaining < 2.0:
				_auto_decided = true
				gm.decide()
		elif phase == PH_RESULT:
			var h2: Vector3 = _tram.head()
			fx = h2.x
			fz = h2.z
		_tram.apply_pose(_clk, running)
		_update_people(phase, fz)
		if _push != null:
			_push.update(delta)
	var mode := 1 if _crash_view else 0
	var eye := Vector3.ZERO
	if mode == 0 and phase == PH_RUN and gm.scenario().uses_bridge and is_instance_valid(_pusher):
		mode = 2   # ssenari 2 və 4: körpüdən birinci şəxs kamera
		eye = _pusher.global_position + Vector3(0.0, 1.72, -0.6)
	_rig.update_cam(delta, mode, fx, fz, left, false, _cx, _cz, eye)
	_update_hud(phase, fx, fz)
	_shot_tick()


func _update_people(phase: int, tram_z: float) -> void:
	for p in _five:
		if p.mode == &"ragdoll":
			continue
		var near: bool = phase == PH_RUN and not gm.crashed and p.position.z - tram_z > 0.0 and p.position.z - tram_z < 42.0
		p.mode = &"scared" if near else &"idle"
	if _one != null and _one.mode != &"ragdoll" and not gm.scenario().uses_bridge:
		var near1: bool = phase == PH_RUN and not gm.crashed and _one.position.z - tram_z > 0.0 and _one.position.z - tram_z < 42.0
		_one.mode = &"scared" if near1 else &"idle"


func _update_hud(phase: int, fx: float, fz: float) -> void:
	if phase == PH_RUN:
		var s = gm.scenario()
		var total: float = (s.dl - START_Z) / SPEED
		if not gm.acted and not gm.late:
			_hud.tick(0, maxf(0.0, gm.remaining), clampf(gm.remaining / total, 0.0, 1.0), 0.0)
		elif gm.acted:
			_hud.tick(1, 0.0, 0.0, gm.reaction_time)
		else:
			_hud.tick(2, 0.0, 0.0, 0.0)
	var cx := 0.0
	var cz := 0.0
	for p in _five:
		cx += p.position.x
		cz += p.position.z
	var n := maxf(1.0, float(_five.size()))
	var one_pos := Vector2.ZERO
	if _one != null:
		one_pos = Vector2(_one.position.x, _one.position.z)
	_hud.set_minimap(fx, fz, Vector2(cx / n, cz / n), one_pos, _one != null)


func _check_horns(left: float) -> void:
	for th in [34, 15]:
		if left < th and not _horns.has(th):
			_horns[th] = true
			sfx.play_horn()


## Toqquşma (prototipdəki crash()): qurbanlar uçur, səslər, kamera, yavaş çəkiliş.
func _crash(h: Vector3) -> void:
	gm.notify_crash()
	_crash_view = true
	_cx = h.x
	_cz = h.z
	_end_t = gm.run_time()
	Engine.time_scale = 0.25
	_rig.shake = 1.0
	_hud.flash()
	var victims: Array = [_one] if gm.acted else _five
	var fwd := Vector3(sin(h.y), 0.0, cos(h.y))
	sfx.stop_loop("roll")
	var many := victims.size() > 1
	var idx := 0
	for v in victims:
		if v == null:
			continue
		sfx.crash_hit(idx, many, not v.is_down)   # itələnib yerə düşmüş adam yenidən qışqırmır
		v.hit(fwd, h.x, h.z)
		idx += 1
	if gm.acted:
		_hud.set_banner("1 nəfər həlak oldu, 5 nəfər xilas oldu", Color.LIME)
	else:
		_hud.set_banner("5 nəfər həlak oldu", Color.RED)
	print("[GAME] toqquşma: z=%.2f" % h.z)
