extends Control
## Nəticə ekranı: qərar mətni, iki Sİ-nin mühakiməsi, uyğunluq hesabı və refleksiya sualı.
## Panel sol-aşağıda durur ki, qəza səhnəsini örtməsin. game.gd show_result / hide_result çağırır.

const PANEL_COLOR := Color(0.03, 0.05, 0.08, 0.78)
const REFLECTION := "Bu qərarı niyə verdin?"

var _msg: Label
var _judges: Label
var _score: Label
var _refl: Label
var _hint: Label
var _panel: Panel


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel = Panel.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = PANEL_COLOR
	sb.set_corner_radius_all(16)
	_panel.add_theme_stylebox_override("panel", sb)
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	_panel.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_panel.offset_left = 20
	_panel.offset_top = -330
	_panel.offset_right = 1000
	_panel.offset_bottom = -70

	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	_panel.add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	box.offset_left = 24
	box.offset_top = 18
	box.offset_right = -24
	box.offset_bottom = -18

	_msg = _label(28, Color.WHITE)
	_judges = _label(23, Color(0.88, 0.91, 0.94))
	_score = _label(24, Color("#ffcf3a"))
	_refl = _label(26, Color("#9fd0ff"))
	_hint = _label(20, Color(0.8, 0.84, 0.9))
	for l in [_msg, _judges, _score, _refl, _hint]:
		box.add_child(l)
	visible = false


func show_result(msg: String, judges: String, score: String) -> void:
	_msg.text = msg
	_judges.text = judges
	_score.text = score
	_refl.text = REFLECTION
	_hint.text = "ENTER: yenidən    1-4: başqa ssenari    ESC: çıxış"
	visible = true


func hide_result() -> void:
	visible = false


func _label(font_px: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", font_px)
	l.add_theme_color_override("font_color", color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l
