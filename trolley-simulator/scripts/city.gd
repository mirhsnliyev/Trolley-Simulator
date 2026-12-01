extends Node3D
## Bakı bulvarı mühiti: daş döşəmə, səkilər, bej daş binalar (iki cərgə) və piyada körpüsü.
## Modellər Blender-dən gəlir (assets/models/bridge.glb, bld_a/b/c.glb); yoxdursa həmin hissə buraxılır.
## Yol x=0-dadır, tramvay +Z-ə gedir. Binalar x=±14 xəttində cərgələnir, fasad yola baxır.
##
## Koordinat qeydi: Blender-də modellərin ön tərəfi -Y idi, glTF-də +Z olur. Sol cərgə (x<0) +90°,
## sağ cərgə (x>0) -90° fırlanır ki, fasadlar yola baxsın.

const MODEL_DIR := "res://assets/models/"
const BRIDGE_Z := 16.0           # körpünün z mövqeyi (2 və 4-cü ssenarilərdə tramvay z=12.8-də dayanır)
const GAP := Vector2(6.0, 26.0)  # körpü pilləkəni üçün binasız z aralığı
const ROW_X := 14.0              # fasadın x mövqeyi
const DEPTH := 9.0               # bina dərinliyi (Blender modeli ilə eyni)
const Z_MIN := -140.0
const Z_MAX := 190.0
## Variantın enliyi (Blender-də: bays * 3.3)
const LOTS := {"a": 19.8, "b": 13.2, "c": 26.4}

var _scenes := {}


func _ready() -> void:
	_build_ground()
	_build_sidewalks()
	_build_bridge()
	_build_buildings()


func _load(model_name: String) -> PackedScene:
	if _scenes.has(model_name):
		return _scenes[model_name]
	var path := MODEL_DIR + model_name + ".glb"
	var ps: PackedScene = null
	if ResourceLoader.exists(path):
		ps = load(path) as PackedScene
	_scenes[model_name] = ps
	return ps


func _mat(color: Color, rough: float = 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	return m


func _build_ground() -> void:
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(700, 700)
	g.mesh = pm
	g.material_override = _mat(Color("#6a6660"))
	add_child(g)


## İki səki: bir qədər hündür, açıq rəngli daş zolaq + bordyur.
func _build_sidewalks() -> void:
	for side in [-1.0, 1.0]:
		var sw := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(ROW_X - 8.0, 0.16, Z_MAX - Z_MIN)
		sw.mesh = bm
		sw.position = Vector3(side * (8.0 + bm.size.x / 2.0), 0.08, (Z_MAX + Z_MIN) / 2.0)
		sw.material_override = _mat(Color("#9a9184"))
		add_child(sw)
		var curb := MeshInstance3D.new()
		var cm := BoxMesh.new()
		cm.size = Vector3(0.3, 0.2, Z_MAX - Z_MIN)
		curb.mesh = cm
		curb.position = Vector3(side * 7.95, 0.1, (Z_MAX + Z_MIN) / 2.0)
		curb.material_override = _mat(Color("#bdb6aa"))
		add_child(curb)


func _build_bridge() -> void:
	var ps := _load("bridge")
	if ps == null:
		return
	var b := ps.instantiate() as Node3D
	b.position = Vector3(0.0, 0.0, BRIDGE_Z)
	add_child(b)


## Binalar: sabit seed ilə təsadüfi variant seçilir, körpü pilləkəni aralığı boş saxlanılır.
func _build_buildings() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var names := LOTS.keys()
	for side in [-1.0, 1.0]:
		var z := Z_MIN
		while z < Z_MAX:
			var n: String = names[rng.randi() % names.size()]
			var w: float = LOTS[n]
			if z + w > GAP.x and z < GAP.y:
				z = GAP.y   # körpü aralığını keç
				continue
			var ps := _load("bld_" + n)
			if ps != null:
				var bld := ps.instantiate() as Node3D
				bld.position = Vector3(side * (ROW_X + DEPTH / 2.0), 0.0, z + w / 2.0)
				bld.rotation_degrees.y = 90.0 if side < 0.0 else -90.0
				add_child(bld)
			z += w + 0.4
