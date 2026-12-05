extends Node3D
## Tramvay (greybox): 5 ayrı seksiya, hər biri yolun öz nöqtəsini izləyir (rels dönəndə seksiyalar əyilir).
## Hərəkət: advance(ds) ilə yol boyu s məsafəsi artır, apply_pose() seksiyaları yerləşdirir.
## Model +Z-ə baxır (qabaq = +Z).

const PathUtil := preload("res://scripts/path_util.gd")
const SECTION_COUNT := 5
const PITCH := 4.0            # seksiyaların mərkəzləri arası məsafə
const YELLOW := Color("#F2B705")
const GRAPHITE := Color("#2b2e33")
const ROOF_COLOR := Color("#3a3b3e")   # dam: isti qrafit (əvvəl mavimtıl/bənövşəyi idi)
const SIGN_ENERGY := 1.0      # lövhənin emissive enerjisi (3.0 idi: bloom yazını solğun göstərirdi)

var route := PackedVector2Array()
var length := 0.0
var s := 0.0                  # qabaq ucun yol boyu məsafəsi
var _secs: Array[Node3D] = []


const MODEL_DIR := "res://assets/models/"


func _ready() -> void:
	for k in SECTION_COUNT:
		var sec := Node3D.new()
		add_child(sec)
		_secs.append(sec)
		if not _build_model(sec, k):
			_build_section(sec, k)   # model yoxdursa greybox


## Blender-dən export olunmuş .glb seksiyasını qoşur. Tapmasa false qaytarır (greybox istifadə olunur).
## Seksiya növləri: 0 = baş, 1–3 = orta (2-ci pantoqraflı), 4 = quyruq.
func _build_model(sec: Node3D, k: int) -> bool:
	var kind := "mid"
	if k == 0:
		kind = "head"
	elif k == SECTION_COUNT - 1:
		kind = "tail"
	elif k == 2:
		kind = "midpan"
	var path := MODEL_DIR + "tram_%s.glb" % kind
	if not ResourceLoader.exists(path):
		return false
	var ps := load(path) as PackedScene
	if ps == null:
		return false
	sec.add_child(ps.instantiate())
	_tune_roof(sec)
	if k == 0:   # "28 Baku" yazısı baş seksiyanın lövhəsinin üstündə
		_dim_sign(sec)
		var lbl := Label3D.new()
		lbl.text = "28 Baku"
		lbl.font_size = 48
		lbl.pixel_size = 0.0045
		lbl.modulate = Color("#2a1500")
		lbl.outline_size = 0
		# Lövhə mesh-inin 4 sm qarşısında (normal boyu), yoxsa yazı lövhənin içində gizlənir (depth test)
		lbl.position = Vector3(0, 2.882, 1.083)
		lbl.rotation_degrees.x = -34.2
		sec.add_child(lbl)
	return true


## Bütün mesh-lərdə "roof" materialının rəngini sarı-qrafit palitraya uyğunlaşdırır.
func _tune_roof(sec: Node3D) -> void:
	for n in sec.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		for i in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(i) as StandardMaterial3D
			if mat != null and mat.resource_name == "tram_roof":
				mat.albedo_color = ROOF_COLOR
				mat.roughness = 0.55
				mat.metallic = 0.25


## Baş seksiyanın "tram_sign" materialının emissive enerjisini azaldır (yazı kontrastı üçün).
func _dim_sign(sec: Node3D) -> void:
	var mi := sec.find_child("TRAM_head", true, false) as MeshInstance3D
	if mi == null or mi.mesh == null:
		return
	for i in mi.mesh.get_surface_count():
		var mat := mi.mesh.surface_get_material(i) as StandardMaterial3D
		if mat != null and mat.resource_name == "tram_sign":
			mat.emission_energy_multiplier = SIGN_ENERGY


func set_route(r: PackedVector2Array) -> void:
	route = r
	length = PathUtil.seglen(r)


## Yeni yolla başa qaytarır.
func reset(r: PackedVector2Array) -> void:
	set_route(r)
	s = 0.0
	apply_pose(0.0, false)


func advance(ds: float) -> void:
	s = minf(length, s + ds)


func at_end() -> bool:
	return s >= length


## Qabaq ucun mövqeyi: Vector3(x, istiqamət_radian, z)
func head() -> Vector3:
	return PathUtil.pos_at(route, s)


func apply_pose(clk: float, moving: bool) -> void:
	for k in SECTION_COUNT:
		var p := PathUtil.pos_at(route, s - 2.0 - PITCH * k)
		var sec := _secs[k]
		sec.position = Vector3(p.x, 0.0, p.z)
		sec.rotation.y = p.y
		if moving:   # yüngül yırğalanma və titrəmə
			sec.rotation.z = sin(clk * 2.3 + k * 0.4) * deg_to_rad(0.35)
			sec.position.y = absf(sin(clk * 7.1 + k)) * 0.012
		else:
			sec.rotation.z = 0.0


func _build_section(sec: Node3D, k: int) -> void:
	_box(sec, Vector3(2.5, 0.6, 3.7), Vector3(0, 0.6, 0), GRAPHITE, false, 0.6, 0.3)     # ətək
	_box(sec, Vector3(2.6, 2.0, 3.7), Vector3(0, 1.9, 0), YELLOW, false, 0.35, 0.1)      # gövdə
	_box(sec, Vector3(2.64, 0.8, 3.0), Vector3(0, 2.2, 0), GRAPHITE, false, 0.15, 0.5)   # pəncərə zolağı
	_box(sec, Vector3(2.3, 0.2, 3.5), Vector3(0, 3.0, 0), Color("#8a8f96"), false, 0.6)  # dam
	if k == 0:   # baş seksiya: şüşə, fənərlər, lövhə
		_box(sec, Vector3(2.2, 1.1, 0.06), Vector3(0, 2.2, 1.86), Color("#14181d"), false, 0.1, 0.6)
		_box(sec, Vector3(0.3, 0.18, 0.06), Vector3(-0.9, 1.0, 1.87), Color(1.0, 0.95, 0.8), true)
		_box(sec, Vector3(0.3, 0.18, 0.06), Vector3(0.9, 1.0, 1.87), Color(1.0, 0.95, 0.8), true)
		var lbl := Label3D.new()
		lbl.text = "28 Baku"
		lbl.font_size = 64
		lbl.pixel_size = 0.006
		lbl.modulate = Color("#ffb020")
		lbl.outline_size = 8
		lbl.position = Vector3(0, 2.85, 1.9)
		sec.add_child(lbl)
	if k == SECTION_COUNT - 1:   # son seksiya: qırmızı fənərlər
		_box(sec, Vector3(0.3, 0.18, 0.06), Vector3(-0.9, 1.0, -1.87), Color(0.9, 0.1, 0.1), true)
		_box(sec, Vector3(0.3, 0.18, 0.06), Vector3(0.9, 1.0, -1.87), Color(0.9, 0.1, 0.1), true)


func _box(parent: Node3D, size: Vector3, pos: Vector3, color: Color, glow: bool = false,
		rough: float = 0.5, metal: float = 0.0) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	if glow:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = 2.0
	mi.material_override = m
	parent.add_child(mi)
