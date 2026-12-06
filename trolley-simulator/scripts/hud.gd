extends Control
## HUD (referans lövhədəki UI): ssenari kartı, taymer və zolaq, 5 / 1 sayğacı, mini xəritə,
## "Qolu Çək" (mavi) və "Adamı İtələ" (qırmızı) düymələri, alt göstəriş, banner, zərbə alovu.
## Hamısı kodla qurulur. game.gd bu skriptin show_* / tick / set_* funksiyalarını çağırır.

const PANEL_COLOR := Color(0.03, 0.05, 0.08, 0.62)
const BLUE := Color("#2f6df0")
const RED := Color("#e23b3b")
const AMBER := Color("#f4961a")
const GREEN := Color("#3ac45a")


## Mini xəritə: tramvay mərkəzdə, qırmızı nöqtə = 5 nəfər, sarı nöqtə = tək adam.
class MiniMap extends Control:
	const R := 80.0
	var five := Vector2.ZERO
	var one := Vector2.ZERO
	var has_one := false

	func _draw() -> void:
		var c := Vector2(R + 3.0, R + 3.0)
		draw_circle(c, R + 3.0, Color(1, 1, 1, 0.6))
		draw_circle(c, R, Color(0.04, 0.06, 0.09, 0.88))
		draw_line(c + Vector2(0, -R * 0.85), c + Vector2(0, R * 0.85), Color(0.78, 0.8, 0.82, 0.55), 3.0)
		draw_circle(c + five, 7.0, Color(0.92, 0.2, 0.2))
		if has_one:
			draw_circle(c + one, 6.0, Color(1.0, 0.78, 0.16))
		draw_colored_polygon(PackedVector2Array([c + Vector2(0, -12), c + Vector2(-8, 10), c + Vector2(8, 10)]), Color.WHITE)


var _gm: Node
var _badge: Label
var _title: Label
var _sub: Label
var _timer: Label
var _bar: ProgressBar
var _bar_fill: StyleBoxFlat
var _body: Label
var _banner: Label
var _hint: Label
var _five: Label
var _one: Label
var _mm: MiniMap
var _btn_act: Button
var _btn_start: Button
var _flash: ColorRect


func _ready() -> void:
	_gm = get_node("/root/GameManager")
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_flash = ColorRect.new()
	_flash.color = Color(0.85, 0.0, 0.0, 0.0)
	_flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_flash)
	_flash.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	# Üst-sol: ssenari paneli
	var tp := _mk_panel(PANEL_COLOR, 14)
	add_child(tp)
	_place(tp, Control.PRESET_TOP_LEFT, 20, 20, 800, 225)
	var bp := _mk_panel(AMBER, 30)
	tp.add_child(bp)
	bp.position = Vector2(20, 16)
	bp.size = Vector2(60, 60)
	_badge = _mk_label("1", 34)
	bp.add_child(_badge)
	_badge.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_badge.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_badge.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_title = _mk_label("", 34)
	tp.add_child(_title)
	_title.position = Vector2(100, 10)
	_sub = _mk_label("", 21, Color(0.88, 0.91, 0.94))
	tp.add_child(_sub)
	_sub.position = Vector2(100, 62)
	_timer = _mk_label("", 28)
	tp.add_child(_timer)
	_timer.position = Vector2(24, 108)
	_bar = ProgressBar.new()
	_bar.min_value = 0.0
	_bar.max_value = 1.0
	_bar.value = 0.0
	_bar.show_percentage = false
	_bar.custom_minimum_size = Vector2(500, 16)
	_bar.position = Vector2(24, 164)
	_bar.size = Vector2(500, 16)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0, 0, 0, 0.55)
	bg.set_corner_radius_all(8)
	_bar_fill = StyleBoxFlat.new()
	_bar_fill.bg_color = GREEN
	_bar_fill.set_corner_radius_all(8)
	_bar.add_theme_stylebox_override("background", bg)
	_bar.add_theme_stylebox_override("fill", _bar_fill)
	tp.add_child(_bar)

	# Mini xəritə
	_mm = MiniMap.new()
	_mm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_mm)
	_mm.position = Vector2(30, 245)
	_mm.size = Vector2(166, 166)

	# Üst-sağ: 5 / 1 sayğacı
	var pill := _mk_panel(PANEL_COLOR, 14)
	add_child(pill)
	_place(pill, Control.PRESET_TOP_RIGHT, -300, 20, -20, 90)
	_five = _mk_label("● 5", 32, Color("#ff5a5a"))
	pill.add_child(_five)
	_five.position = Vector2(24, 12)
	_one = _mk_label("● 1", 32, Color("#ffcf3a"))
	pill.add_child(_one)
	_one.position = Vector2(150, 12)

	# Təsvir mətni (menyuda)
	_body = _mk_label("", 26)
	var sb := StyleBoxFlat.new()
	sb.bg_color = PANEL_COLOR
	sb.set_corner_radius_all(12)
	sb.content_margin_left = 18
	sb.content_margin_right = 18
	sb.content_margin_top = 12
	sb.content_margin_bottom = 12
	_body.add_theme_stylebox_override("normal", sb)
	_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	add_child(_body)
	_place(_body, Control.PRESET_TOP_LEFT, 20, 520, 980, 760)

	# Banner
	_banner = _mk_label("", 56)
	_banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	add_child(_banner)
	_place(_banner, Control.PRESET_CENTER_TOP, -700, 270, 700, 360)

	# Alt göstəriş
	_hint = _mk_label("SPACE - Qərar   |   ESC - Çıxış   |   F1 - Səs testi", 20, Color(0.9, 0.93, 0.97))
	add_child(_hint)
	_place(_hint, Control.PRESET_BOTTOM_LEFT, 30, -60, 900, -20)

	# Düymələr (mobil / siçan üçün)
	_btn_act = _mk_button("Qolu Çək", BLUE)
	add_child(_btn_act)
	_place(_btn_act, Control.PRESET_BOTTOM_RIGHT, -360, -130, -40, -50)
	_btn_act.pressed.connect(func(): _gm.decide())
	_btn_start = _mk_button("Başla (ENTER)", GREEN)
	add_child(_btn_start)
	_place(_btn_start, Control.PRESET_BOTTOM_RIGHT, -360, -130, -40, -50)
	_btn_start.pressed.connect(func(): _gm.start_run())
	_btn_act.visible = false
	_btn_start.visible = false


func _process(delta: float) -> void:
	if _flash.color.a > 0.0:
		# real vaxtla (slow-mo 0.25 zamanı delta 4x kiçikdir, flaş 2+ s qalırdı): ~0.35 s real
		_flash.color.a = maxf(0.0, _flash.color.a - delta / maxf(Engine.time_scale, 0.001) * 1.3)


# ---------- Vəziyyətlər ----------

## Menyu: ssenari kartı + təsvir. ready_ok=false: ssenari hələ hazır deyil.
func show_menu(s, names: String, ready_ok: bool) -> void:
	_badge.text = str(s.id)
	_title.text = "Ssenari: " + s.ad
	_sub.text = names
	_timer.text = ""
	_bar.value = 0.0
	_banner.text = ""
	var txt := "\n".join(s.desc)
	if ready_ok:
		txt += "\n\nENTER: başla    SPACE: " + s.act + "    1-4: ssenari seç    ESC: çıxış"
	else:
		txt += "\n\nBu ssenari hələ hazır deyil (Mərhələ 6).    1-4: ssenari seç    ESC: çıxış"
	_body.text = txt
	_body.visible = true
	_btn_act.visible = false
	_btn_start.text = "Başla (ENTER)"
	_btn_start.visible = ready_ok


## Qaçış: alt göstəriş, qərar düyməsi.
func show_run(s) -> void:
	_badge.text = str(s.id)
	_title.text = "Ssenari: " + s.ad
	_sub.text = s.sub
	_body.visible = false
	_btn_start.visible = false
	_btn_act.text = "Qolu Çək" if s.uses_lever else "Adamı İtələ"
	_set_button_color(_btn_act, BLUE if s.uses_lever else RED)
	_btn_act.visible = true


## Nəticə ekranı: düymə "Yenidən"-ə çevrilir.
func show_result_state() -> void:
	_btn_act.visible = false
	_btn_start.text = "Yenidən (ENTER)"
	_btn_start.visible = true


## state: 0 = qərar gözlənilir, 1 = qərar verildi, 2 = vaxt bitdi.
func tick(state: int, rem: float, frac: float, rt: float) -> void:
	if state == 0:
		_timer.text = "Qərar üçün qalan vaxt: %.1f s" % rem
		_bar.value = frac
		_bar_fill.bg_color = GREEN if frac > 0.5 else (AMBER if frac > 0.25 else RED)
	elif state == 1:
		_timer.text = "Qərar verildi: %.1f s" % rt
		_bar.value = 0.0
	else:
		_timer.text = "Qərar vaxtı bitdi"
		_bar.value = 0.0


func set_counts(five: int, one: int) -> void:
	_five.text = "● %d" % five
	_one.text = "● %d" % one


func set_banner(text: String, color: Color = Color.WHITE) -> void:
	_banner.text = text
	_banner.add_theme_color_override("font_color", color)


func flash() -> void:
	_flash.color.a = 0.45


## Mini xəritə: tramvay (tx, tz), 5 nəfərin və tək adamın dünya mövqeyi.
func set_minimap(tx: float, tz: float, five_w: Vector2, one_w: Vector2, has_one: bool) -> void:
	_mm.five = _to_map(tx, tz, five_w)
	_mm.one = _to_map(tx, tz, one_w)
	_mm.has_one = has_one
	_mm.queue_redraw()


func _to_map(tx: float, tz: float, w: Vector2) -> Vector2:
	var k := MiniMap.R / 45.0
	# Ekranda yuxarı = +Z; kameraya görə sağ = -X (Godot), buna görə x işarəsi tərsdir.
	var d := Vector2(-(w.x - tx) * k, -(w.y - tz) * k)
	var lim := MiniMap.R * 0.85
	if d.length() > lim:
		d = d * lim / d.length()
	return d


# ---------- Köməkçilər ----------

func _place(c: Control, preset: Control.LayoutPreset, l: float, t: float, r: float, b: float) -> void:
	c.set_anchors_preset(preset)
	c.offset_left = l
	c.offset_top = t
	c.offset_right = r
	c.offset_bottom = b


func _mk_label(text: String, font_px: int, color: Color = Color.WHITE) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", font_px)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	l.add_theme_constant_override("outline_size", 4)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _mk_panel(color: Color, radius: int) -> Panel:
	var p := Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = color
	sb.set_corner_radius_all(radius)
	p.add_theme_stylebox_override("panel", sb)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return p


func _mk_button(text: String, color: Color) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE   # SPACE/ENTER düyməni ikinci dəfə işə salmasın
	b.add_theme_font_size_override("font_size", 28)
	_set_button_color(b, color)
	return b


func _set_button_color(b: Button, color: Color) -> void:
	for st in ["normal", "hover", "pressed"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = color if st == "normal" else (color.lightened(0.15) if st == "hover" else color.darkened(0.2))
		sb.set_corner_radius_all(14)
		b.add_theme_stylebox_override(st, sb)
