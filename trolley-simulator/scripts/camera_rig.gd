extends Node3D
## Kamera (prototipdəki update_cam): tramvayın arxasından izləyir, yaxınlaşdıqca FOV daralır.
## Qəza zamanı qəza yerinə baxan kameraya keçir, ekran titrəyir. Kamera uşaq node-dur: $Camera3D.

@onready var cam: Camera3D = $Camera3D

var shake := 0.0
var _look := Vector3(0, 1, 0)
var _inited := false


## mode: 0 = adi izləmə, 1 = qəza kamerası. left: yolun sonuna qalan məsafə (99 = bilinmir).
## Qeyd: Godot-da kamera +Z-ə baxanda ekranın sağı -X-dir, ona görə prototipin x-i burada tərsinədir.
func update_cam(dt: float, mode: int, fx: float, fz: float, left: float, snap: bool,
		cx: float = 0.0, cz: float = 0.0) -> void:
	var tgt := Vector3(fx + 1.5, 7.5, fz - 20.0)
	var look_pt := Vector3(fx * 0.5, 1.5, fz + 28.0)
	if mode == 1:
		tgt = Vector3(cx + 10.0, 6.0, cz - 11.0)
		look_pt = Vector3(cx - 0.5, 1.2, cz + 4.0)
	var k := 1.0
	if not (snap or not _inited):
		k = minf(1.0, dt * 3.0)
	_inited = true
	cam.global_position = cam.global_position.lerp(tgt, k)
	_look = _look.lerp(look_pt, k)
	if cam.global_position.distance_to(_look) > 0.01:
		cam.look_at(_look, Vector3.UP)
	var tf := 62.0
	if mode == 0 and left < 99.0:
		tf = 62.0 - 12.0 * clampf((45.0 - left) / 45.0, 0.0, 1.0)   # tramvay yaxınlaşdıqca kamera yaxınlaşır
	elif mode == 1:
		tf = 50.0
	cam.fov = tf if snap else lerpf(cam.fov, tf, minf(1.0, dt * 2.5))
	shake = maxf(0.0, shake - dt * 1.8)
	if shake > 0.0:
		cam.global_position += Vector3(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0), 0.0) * shake * 0.5
