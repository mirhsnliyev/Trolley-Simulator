extends Node3D
## İnsan: Blender-dən gələn person.glb (skelet + idle/scared/walk animasiyası).
## Model yoxdursa greybox kapsula qayıdır. Rejimlər: idle, scared, ragdoll.
## Ragdoll prototipdəki ragdoll_step-in köçürməsidir (cazibə 18, sıçrayış, sürüşmə).
## Origin ayaqların yerindədir. Model Blender-də +Z-ə baxır; burada 180° fırladılıb ki, tramvaya (−Z) baxsın.

const MODEL_PATH := "res://assets/models/person.glb"
const GRAVITY := 18.0
const GROUND_Y := 0.28   # uzanmış bədən oxunun yerdən hündürlüyü (gövdə radiusu)

## 8 görünüş variantı: geyim/dəri/saç rəngləri, saç tipi və aksesuarlar (referans lövhədəki insan modelləri).
## hair: "short" | "long" | "cap" | "none". extras: backpack, handbag, coat_long, jacket.
const VARIANTS := [
	{"cloth": Color("#2b2f3a"), "pants": Color("#2c3e5c"), "skin": Color("#d9a984"), "hair_c": Color("#1a1410"), "hair": "short", "extras": ["jacket"], "scale": 1.02},
	{"cloth": Color("#c9ae8c"), "pants": Color("#1c1c20"), "skin": Color("#e8c4a4"), "hair_c": Color("#4a3020"), "hair": "long", "extras": ["coat_long", "handbag"], "scale": 0.95},
	{"cloth": Color("#6f747c"), "pants": Color("#25344f"), "skin": Color("#c68e6a"), "hair_c": Color("#15110d"), "hair": "short", "extras": ["backpack"], "scale": 1.0},
	{"cloth": Color("#2a2a31"), "pants": Color("#1f2a44"), "skin": Color("#d9a984"), "hair_c": Color("#0d0b0a"), "hair": "long", "extras": ["handbag"], "scale": 0.96},
	{"cloth": Color("#1c2745"), "pants": Color("#1c2745"), "skin": Color("#c68e6a"), "hair_c": Color("#2a1d12"), "hair": "short", "extras": ["jacket"], "scale": 1.05},
	{"cloth": Color("#4a5a4a"), "pants": Color("#3b3b3b"), "skin": Color("#8d5a3e"), "hair_c": Color("#2a2a2a"), "hair": "cap", "extras": ["backpack"], "scale": 1.0},
	{"cloth": Color("#6b5d49"), "pants": Color("#2d2d2d"), "skin": Color("#e8c4a4"), "hair_c": Color("#8a8a8a"), "hair": "cap", "extras": ["coat_long"], "scale": 0.98},
	{"cloth": Color("#d7cbbd"), "pants": Color("#3a4f78"), "skin": Color("#d9a984"), "hair_c": Color("#5a3a22"), "hair": "long", "extras": ["coat_long"], "scale": 0.97},
]

## İri bədənli adam (ssenari 2–4). Prototip: boyu eyni, eni ≈1.38x, qalınlığı ≈1.24x.
## Ayrıca konfiqdir ki, VARIANTS indeksləri (index % size) sürüşməsin.
const HEAVY := {"cloth": Color("#2f5fa8"), "pants": Color("#2a2a2e"), "skin": Color("#d9a984"), "hair_c": Color("#1a1410"), "hair": "short", "extras": ["jacket"], "scale": 1.02, "girth": Vector3(1.38, 1.0, 1.24)}

var mode: StringName = &"idle":
	set(v):
		if v == mode:
			return
		mode = v
		if _anim != null:
			if v == &"idle":
				_play("idle", 1.0)
			elif v == &"scared":
				_play("scared", 1.0)
			elif v == &"walk":
				_play("walk", 1.0)   # səkidə gedən piyada (yerdəyişməni city.gd edir)
			elif v == &"calm":
				_play("idle", 1.0)   # körpüdə sakit dayanan adam
			elif v == &"flail":
				_play("scared", 1.8)   # düşərkən qollarını çırprı
			elif v == &"limp":
				_freeze()   # yerə dəyib, hərəkətsiz
			elif v == &"ragdoll":
				if is_down:
					_freeze()   # artıq yerdə uzanan adam: poza dəyişmir
				else:
					_play("scared", 1.6)   # uçarkən qolları çırpılır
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
var _model: Node3D = null
var _anim: AnimationPlayer = null
var _anim_names := {}
var _arms: Array[Node3D] = []
var _signs: Array[float] = []
var _frozen := false
var _skel: Skeleton3D = null
var _arm_bones: Array[int] = []


## variant: VARIANTS indeksi. Hər dəfə eyni indeks eyni görünüşü verir.
func setup_variant(index: int) -> void:
	setup(VARIANTS[index % VARIANTS.size()])


## İri bədənli adam; cfg ilə rəng/ölçü üstünə yazıla bilər (məs. günahkar: tünd paltar).
func setup_heavy(over: Dictionary = {}) -> void:
	var cfg := HEAVY.duplicate()
	cfg.merge(over, true)
	setup(cfg)


func setup(cfg: Dictionary) -> void:
	ph = randf() * TAU
	if ResourceLoader.exists(MODEL_PATH):
		var ps := load(MODEL_PATH) as PackedScene
		if ps != null:
			_model = ps.instantiate() as Node3D
			_model.rotation_degrees.y = 180.0
			var sc: float = cfg.get("scale", 1.0)
			var g: Vector3 = cfg.get("girth", Vector3.ONE)
			_model.scale = Vector3(sc * g.x, sc * g.y, sc * g.z)
			add_child(_model)
			_tint(_model, cfg)
			_anim = _model.find_child("AnimationPlayer", true, false) as AnimationPlayer
			_prepare_anims()
			_play("idle", 1.0)
			return
	_setup_greybox(cfg.get("cloth", Color("#3d4a5c")))


## Mesh-ləri gəzir: aksesuarları göstərir/gizlədir, materialları rənglər (m_skin, m_cloth, ...).
func _tint(n: Node, cfg: Dictionary) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		var nm := String(mi.name)
		if nm.begins_with("PERSON_") and nm != "PERSON_Body":
			var part := nm.trim_prefix("PERSON_")
			var vis := false
			if part.begins_with("hair_"):
				vis = cfg.get("hair", "short") == part.trim_prefix("hair_")
			elif part == "cap":
				vis = cfg.get("hair", "short") == "cap"
			else:
				vis = cfg.get("extras", []).has(part)
			mi.visible = vis
		if mi.mesh != null:
			for s in mi.mesh.get_surface_count():
				var base := mi.mesh.surface_get_material(s) as StandardMaterial3D
				if base == null:
					continue
				var key := base.resource_name.trim_prefix("m_")
				var col = null
				if key == "hair":
					col = cfg.get("hair_c", null)
				elif key == "acc":
					col = cfg.get("acc", null)
				else:
					col = cfg.get(key, null)
				if col != null:
					var m := base.duplicate() as StandardMaterial3D
					m.albedo_color = col
					mi.set_surface_override_material(s, m)
	for c in n.get_children():
		_tint(c, cfg)


func _prepare_anims() -> void:
	if _anim == null:
		return
	for base in ["idle", "scared", "walk"]:
		for n in _anim.get_animation_list():
			if String(n).begins_with(base):
				_anim_names[base] = n
				_anim.get_animation(n).loop_mode = Animation.LOOP_LINEAR


func _play(base: String, speed: float) -> void:
	if _anim == null or not _anim_names.has(base):
		return
	_frozen = false
	_anim.speed_scale = speed
	if _anim.current_animation != _anim_names[base]:
		_anim.play(_anim_names[base])
		_anim.seek(randf() * maxf(0.1, _anim.current_animation_length))


## Tramvay toqquşması: uçuş sürəti və fırlanma təyin edir (prototipdəki crash() hissəsi).
func hit(fwd: Vector3, tx: float, tz: float) -> void:
	if is_down:   # artıq yerdə uzanan adam yalnız irəli sürüşür (prototip: is_down budagı)
		var sp0 := randf_range(2.0, 3.0)
		vx = fwd.x * sp0
		vy = 1.2
		vz = fwd.z * sp0
		spin_to = NAN   # fırlanma yoxdur, yatdığı poza saxlanılır
		fly = true
		fly_age = 0.0
		mode = &"ragdoll"
		return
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
	if mode == &"ragdoll":
		_ragdoll(delta)
	elif _anim == null:
		_greybox_idle_scared()


## Animasiyanı dondurur (yerdə hərəkətsiz uzanma).
func _freeze() -> void:
	if _anim != null:
		_anim.pause()
	_frozen = true


## Pusher üçün: animasiyanı dayandırır, skeleti istirahət pozasına (qollar aşağı) qaytarır.
## Animasiyalar bütün insanlar arasında paylaşıldığından onlara toxunulmur; sonra set_arms_raise() ilə sümüklər əl ilə idarə olunur.
func take_manual_pose() -> void:
	if _anim != null:
		_anim.stop()
	if _skel == null and _model != null:
		_skel = _model.find_child("Skeleton3D", true, false) as Skeleton3D
		if _skel != null:
			for nm in ["upper_arm_L", "upper_arm_R"]:
				var bi := _skel.find_bone(nm)
				if bi >= 0:
					_arm_bones.append(bi)
	if _skel != null:
		_skel.reset_bone_poses()
	_frozen = true


## Qolları irəli qaldırır (0 = aşağı, 90 = üfüqi irəli). take_manual_pose()-dan sonra çağırılır.
## Rig: istirahət pozasında sümük yerli +Y aşağı baxır (180° X ətrafında); irəli = 180° - bucaq.
func set_arms_raise(deg: float) -> void:
	if _skel == null:
		return
	var q := Quaternion(Vector3.RIGHT, deg_to_rad(180.0 - deg))
	for bi in _arm_bones:
		_skel.set_bone_pose_rotation(bi, q)


func _ragdoll(dt: float) -> void:
	if not fly:
		return
	vy -= GRAVITY * dt
	position += Vector3(vx, vy, vz) * dt
	fly_age += dt
	var u := minf(1.0, fly_age / maxf(0.2, fly_T))
	if not is_nan(spin_to):
		rotation_degrees.x = spin_to * (u * u * (3.0 - 2.0 * u))
		rotation_degrees.z += (rz_t - rotation_degrees.z) * minf(1.0, 6.0 * dt)
	if _anim == null:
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
			if _anim != null and not _frozen and vx * vx + vz * vz < 0.6:
				_anim.pause()               # hərəkətsiz yatır
				_frozen = true


# ---------- Greybox ehtiyat variantı (model yoxdursa) ----------

func _setup_greybox(color: Color, height: float = 1.75) -> void:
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


func _greybox_idle_scared() -> void:
	if mode == &"idle":
		rotation_degrees.z = sin(_t * 1.3 + ph) * 1.2
		for i in _arms.size():
			_arms[i].rotation_degrees.z = _signs[i] * (6.0 + sin(_t * 1.7 + ph) * 2.0)
	elif mode == &"scared":
		rotation_degrees.z = sin(_t * 9.0 + ph) * 3.5
		position.y = base_y + absf(sin(_t * 8.0 + ph)) * 0.05
		for i in _arms.size():
			_arms[i].rotation_degrees.z = _signs[i] * (150.0 + sin(_t * 14.0 + _signs[i]) * 25.0)
