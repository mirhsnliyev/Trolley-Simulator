extends Node3D
## Greybox insan: kapsul gövdə + baş + 2 qol. Rejimlər: idle (sakit), scared (qorxur), ragdoll (zərbədən sonra).
## Ragdoll prototipdəki ragdoll_step-in köçürməsidir (cazibə 18, sıçrayış, sürüşmə).
## Origin ayaqların yerindədir. Model +Z-ə baxır.

const GRAVITY := 18.0
const GROUND_Y := 0.28   # uzanmış bədən oxunun yerdən hündürlüyü (gövdə radiusu)

var mode: StringName = &"idle"
var base_y := 0.0
var ph := 0.0
var is_down := false

# Ragdoll vəziyyəti
var fly := false
var vx := 0.0
var vy := 0.0
var vz := 0.0
var fly_age := 0.0
var fly_T := 0.5
var spin_to := 88.0
var rz_t := 0.0

var _t := 0.0
var _arms: Array[Node3D] = []
var _signs: Array[float] = []


## Gövdəni qurur. color: geyim rəngi.
func setup(color: Color, height: float = 1.75) -> void:
	ph = randf() * TAU
	var cloth := StandardMaterial3D.new()
	cloth.albedo_color = color
	cloth.roughness = 0.85
	var skin := StandardMaterial3D.new()
	skin.albedo_color = Color("#d9a984")
	skin.roughness = 0.8

	var body := MeshInstance3D.new()
	var cap := CapsuleMesh.new()
	cap.radius = 0.26
	cap.height = height - 0.3
	body.mesh = cap
	body.material_override = cloth
	body.position.y = (height - 0.3) * 0.5
	add_child(body)

	var head := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 0.14
	sph.height = 0.28
	head.mesh = sph
	head.material_override = skin
	head.position.y = height - 0.12
	add_child(head)

	for sgn in [-1.0, 1.0]:
		var pivot := Node3D.new()
		pivot.position = Vector3(sgn * 0.33, height - 0.4, 0.0)
		var arm := MeshInstance3D.new()
		var ac := CapsuleMesh.new()
		ac.radius = 0.06
		ac.height = 0.62
		arm.mesh = ac
		arm.material_override = cloth
		arm.position.y = -0.3
		pivot.add_child(arm)
		add_child(pivot)
		_arms.append(pivot)
		_signs.append(sgn)
		pivot.rotation_degrees.z = sgn * 6.0


## Tramvay toqquşması: uçuş sürəti və fırlanma təyin edir (prototipdəki crash() hissəsi).
func hit(fwd: Vector3, tx: float, tz: float) -> void:
	var along := (position.x - tx) * fwd.x + (position.z - tz) * fwd.z
	var st := maxf(0.4, 1.0 - along / 10.0)   # tramvaya nə qədər yaxındırsa, o qədər güclü atılır
	var sp := randf_range(8.0, 12.0) * st
	vy = randf_range(3.8, 5.8) * (0.6 + 0.4 * st)
	vx = fwd.x * sp + randf_range(-1.5, 1.5)
	vz = fwd.z * sp
	fly_T = 2.0 * vy / GRAVITY * 0.9
	spin_to = 88.0
	rz_t = randf_range(-30.0, 30.0)
	rotation_degrees.y = randf_range(-40.0, 40.0)
	fly = true
	fly_age = 0.0
	mode = &"ragdoll"


func _process(delta: float) -> void:
	_t += delta
	if mode == &"idle":
		rotation_degrees.z = sin(_t * 1.3 + ph) * 1.2
		for i in _arms.size():
			_arms[i].rotation_degrees.z = _signs[i] * (6.0 + sin(_t * 1.7 + ph) * 2.0)
	elif mode == &"scared":
		rotation_degrees.z = sin(_t * 9.0 + ph) * 3.5
		position.y = base_y + absf(sin(_t * 8.0 + ph)) * 0.05
		for i in _arms.size():
			_arms[i].rotation_degrees.z = _signs[i] * (150.0 + sin(_t * 14.0 + _signs[i]) * 25.0)
	elif mode == &"ragdoll":
		_ragdoll(delta)


func _ragdoll(dt: float) -> void:
	if not fly:
		return
	vy -= GRAVITY * dt
	position += Vector3(vx, vy, vz) * dt
	fly_age += dt
	var u := minf(1.0, fly_age / maxf(0.2, fly_T))
	rotation_degrees.x = spin_to * (u * u * (3.0 - 2.0 * u))
	rotation_degrees.z += (rz_t - rotation_degrees.z) * minf(1.0, 6.0 * dt)
	for i in _arms.size():
		_arms[i].rotation_degrees.z = _signs[i] * (50.0 + 55.0 * sin(fly_age * 20.0 + _signs[i]) * exp(-fly_age * 2.2))
	if position.y <= GROUND_Y and vy <= 0.0:
		position.y = GROUND_Y
		if vy < -3.0:                       # yerə dəyib sıçrayır
			vx *= 0.55
			vz *= 0.55
			vy = -vy * 0.25
		else:                               # sürüşüb dayanır
			var f := maxf(0.0, 1.0 - 4.0 * dt)
			vx *= f
			vz *= f
			vy = 0.0
