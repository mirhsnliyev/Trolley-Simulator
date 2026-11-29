extends Node3D
## Strelka qolu (greybox): beton postament, mexanizm, qırmızı topuzlu qol.
## pull(): prototipdəki animasiya (28° -> 31° -> -28°).

var stick: Node3D
var pulled := false


func _ready() -> void:
	_box(Vector3(0.9, 0.35, 0.9), Vector3(0, 0.175, 0), Color("#8d8a84"), 0.95)   # beton postament
	_box(Vector3(0.5, 0.25, 0.35), Vector3(0, 0.47, 0), Color("#2b2e33"), 0.6, 0.6)  # dəmir mexanizm
	stick = Node3D.new()
	stick.position = Vector3(0, 0.6, 0)
	add_child(stick)
	var rod := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.04
	cyl.bottom_radius = 0.05
	cyl.height = 1.1
	rod.mesh = cyl
	rod.position.y = 0.55
	rod.material_override = _mat(Color("#1f2226"), 0.5, 0.7)
	stick.add_child(rod)
	var knob := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 0.12
	sph.height = 0.24
	knob.mesh = sph
	knob.position.y = 1.15
	knob.material_override = _mat(Color("#d62828"), 0.35)
	stick.add_child(knob)
	reset()


func reset() -> void:
	pulled = false
	if stick != null:
		stick.rotation_degrees.z = 28.0


## Qolu çəkir (SPACE / düymə).
func pull() -> void:
	if pulled:
		return
	pulled = true
	var tw := create_tween()
	tw.tween_property(stick, "rotation_degrees:z", 31.0, 0.08).set_ease(Tween.EASE_OUT)
	tw.tween_property(stick, "rotation_degrees:z", -28.0, 0.22).set_ease(Tween.EASE_IN)


func _mat(color: Color, rough: float, metal: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	return m


func _box(size: Vector3, pos: Vector3, color: Color, rough: float, metal: float = 0.0) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.position = pos
	mi.material_override = _mat(color, rough, metal)
	add_child(mi)
