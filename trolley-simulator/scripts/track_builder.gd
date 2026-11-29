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


## Ballast + iki rels. y_off: üst-üstə düşən yollarda z-mübarizəsinin qarşısını alır.
static func build_track(pts: PackedVector2Array, y_off: float = 0.0) -> Node3D:
	var root := Node3D.new()
	root.add_child(ribbon(pts, 1.7, 0.03 + y_off, Color("#5a5650"), 0.0, 0.95))
	root.add_child(ribbon(pts, 0.06, 0.16 + y_off, Color("#9aa0a8"), 0.72, 0.35, 0.8))
	root.add_child(ribbon(pts, 0.06, 0.16 + y_off, Color("#9aa0a8"), -0.72, 0.35, 0.8))
	return root
