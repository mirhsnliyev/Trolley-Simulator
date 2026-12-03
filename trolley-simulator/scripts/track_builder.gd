extends RefCounted
## Greybox rels: yol boyunca ballast zolağı + iki rels (SurfaceTool lent).
## pts: PathUtil-in (x, z) nöqtələri.


## Yol boyunca yastı lent: half_w yarım en, y hündürlük, offset yanal sürüşmə.
static func ribbon(pts: PackedVector2Array, half_w: float, y: float, color: Color,
		offset: float = 0.0, rough: float = 0.9, metal: float = 0.0) -> MeshInstance3D:
	var n := pts.size()
	var left := PackedVector3Array()
	var right := PackedVector3Array()
	for i in n:
		var t: Vector2
		if i == 0:
			t = pts[1] - pts[0]
		elif i == n - 1:
			t = pts[n - 1] - pts[n - 2]
		else:
			t = pts[i + 1] - pts[i - 1]
		t = t.normalized()
		var side := Vector2(-t.y, t.x)
		var c := pts[i] + side * offset
		left.append(Vector3(c.x - side.x * half_w, y, c.y - side.y * half_w))
		right.append(Vector3(c.x + side.x * half_w, y, c.y + side.y * half_w))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	for i in n - 1:
		st.add_vertex(left[i])
		st.add_vertex(right[i])
		st.add_vertex(right[i + 1])
		st.add_vertex(left[i])
		st.add_vertex(right[i + 1])
		st.add_vertex(left[i + 1])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metal
	m.cull_mode = BaseMaterial3D.CULL_DISABLED   # sarğı istiqaməti fərq etməsin
	mi.material_override = m
	return mi


## Şpallar: yol boyu hər `spacing` metrdən bir, relslərə perpendikulyar tünd taxta zolaq (tək MultiMesh).
static func sleepers(pts: PackedVector2Array, spacing: float = 0.9, y_off: float = 0.0) -> MultiMeshInstance3D:
	var xfs: Array = []
	var carry := 0.0
	for i in range(1, pts.size()):
		var a := pts[i - 1]
		var b := pts[i]
		var seg := a.distance_to(b)
		if seg < 0.000001:
			continue
		var d := (b - a) / seg
		var yaw := atan2(d.x, d.y)   # qutu lokal +Z-i yol istiqamətinə düşür, X oxu relslərin eni boyunca
		var s := carry
		while s < seg:
			var p := a + d * s
			xfs.append(Transform3D(Basis(Vector3.UP, yaw), Vector3(p.x, 0.07 + y_off, p.y)))
			s += spacing
		carry = s - seg
	var bm := BoxMesh.new()
	bm.size = Vector3(2.3, 0.1, 0.22)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("#3a342e")
	m.roughness = 0.95
	bm.material = m
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = bm
	mm.instance_count = xfs.size()
	for k in xfs.size():
		mm.set_instance_transform(k, xfs[k])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mmi


## Ballast + iki rels. y_off: üst-üstə düşən yollarda z-mübarizəsinin qarşısını alır.
static func build_track(pts: PackedVector2Array, y_off: float = 0.0) -> Node3D:
	var root := Node3D.new()
	root.add_child(ribbon(pts, 1.7, 0.03 + y_off, Color("#5a5650"), 0.0, 0.95))
	root.add_child(sleepers(pts, 0.9, y_off))
	root.add_child(ribbon(pts, 0.06, 0.16 + y_off, Color("#9aa0a8"), 0.72, 0.35, 0.8))
	root.add_child(ribbon(pts, 0.06, 0.16 + y_off, Color("#9aa0a8"), -0.72, 0.35, 0.8))
	return root
