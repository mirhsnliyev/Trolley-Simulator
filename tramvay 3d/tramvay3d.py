# Tramvay testi - 3D real vaxt simulyatoru (Ursina)
# Quraşdırma:  pip install ursina
# İşə salma:   python tramvay3d.py
#
# Keyfiyyət:   TRAM_QUALITY=low python tramvay3d.py     (zəif kompüterlər üçün)
# Ab-hava:     TRAM_MOOD=sunset python tramvay3d.py     (gün batımı)
# Kölgələr:    TRAM_SHADOWS=1 python tramvay3d.py       (real kölgələr, təcrübi)
# Qrafika problemi olarsa:  TRAM_NOSHADER=1 python tramvay3d.py
from ursina import *
from ursina.shaders import basic_lighting_shader
import math, random, os

DEBUG = bool(os.environ.get('TRAM_DEBUG'))                      # TRAM_DEBUG=1: qəza zamanı konsola məlumat yaz
QUALITY = os.environ.get('TRAM_QUALITY', 'high').lower()      # 'high' | 'low'
HI = QUALITY != 'low'
MOOD = os.environ.get('TRAM_MOOD', 'day').lower()             # 'day' | 'sunset'

try:                                    # kənar hamarlaşdırma (MSAA)
    from panda3d.core import loadPrcFileData, AntialiasAttrib
    if HI:
        loadPrcFileData('', 'framebuffer-multisample 1\nmultisamples 4')
except Exception:
    AntialiasAttrib = None

app = Ursina(title='Tramvay testi 3D', borderless=False)
try:
    if HI and AntialiasAttrib is not None:
        scene.setAntialias(AntialiasAttrib.MAuto)
except Exception:
    pass

def RGBA(r, g, b, a=1.0):
    """0-255 rəng, 0-1 şəffaflıq (Ursina versiyasından asılı olmayaraq)."""
    try:
        return Color(r / 255, g / 255, b / 255, a)
    except Exception:
        return color.rgba(r, g, b, int(a * 255))

H = color.hex
MOODS = dict(
    day=dict(sky='#9cc4f0', fog='#b9d3ec', sun=(255, 247, 232), amb=(140, 143, 158), dir=(1, -1.4, .6), hill='#86a3b8'),
    sunset=dict(sky='#f0a46c', fog='#efb98c', sun=(255, 190, 125), amb=(150, 125, 130), dir=(1, -.8, .35), hill='#b38a7c'),
)
MD = MOODS.get(MOOD, MOODS['day'])

window.color = H(MD['sky'])
for _n in ('fps_counter', 'entity_counter', 'collider_counter'):
    if hasattr(window, _n):
        getattr(window, _n).enabled = False
if hasattr(window, 'exit_button'):
    window.exit_button.visible = False

SHADOWS = bool(os.environ.get('TRAM_SHADOWS'))
if not os.environ.get('TRAM_NOSHADER'):
    Entity.default_shader = basic_lighting_shader
    if SHADOWS:
        try:
            from ursina.shaders import lit_with_shadows_shader
            Entity.default_shader = lit_with_shadows_shader
        except Exception as _ex:
            print('Kölgə shaderi tapılmadı:', _ex); SHADOWS = False
sun = DirectionalLight(shadows=SHADOWS)
try:
    sun.color = RGBA(*MD['sun'])
except Exception:
    pass
sun.look_at(Vec3(*MD['dir']))
AmbientLight(color=RGBA(*MD['amb']))
try:                                    # soyuq doldurucu işıq (kölgəli tərəflər qara qalmasın)
    fill = DirectionalLight(shadows=False)
    fill.color = RGBA(70, 82, 110)
    fill.look_at(Vec3(-.3, -.6, 1))
except Exception:
    pass
sky = Sky()
camera.fov = 62
try:                                    # duman yalnız dünyaya təsir etsin, səmaya yox
    scene.fog_color = H(MD['fog'])
    scene.fog_density = (80, 340)
    sky.setFogOff()
except Exception:
    pass

import sfx   # səs modulu (sfx.py, səs faylları: audio qovluğu)

# Azərbaycan hərflərini (ə, ı, ş, ğ...) dəstəkləyən şrift: font.ttf oyunun yanında olmalıdır.
import shutil
_here = os.path.dirname(os.path.abspath(__file__))
_font = os.path.join(_here, 'font.ttf')
if not os.path.exists(_font):
    for _f in ['C:/Windows/Fonts/arial.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf',
               '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf',
               '/System/Library/Fonts/Supplemental/Arial.ttf', '/Library/Fonts/Arial.ttf']:
        if os.path.exists(_f):
            shutil.copy(_f, _font)
            break
if os.path.exists(_font):
    Text.default_font = 'font.ttf'

V, START, FIVE_Z = 9, -60, 30
BR_Z = 18.5                       # körpünün mərkəzi (yoldan tramvayın dayanacağı yerdən aralı)
SCEN = [
    dict(ad='Qol', act='QOLU ÇƏK', means=False, dl=-4,
         desc=['Tramvay idarəsiz gedir, qabaqda yolda 5 nəfər var.',
               'Qolu vaxtında çəksən, tramvay sağdakı yola keçəcək,',
               'amma orada 1 nəfər var.']),
    dict(ad='Körpü', act='ADAMI İTƏLƏ', means=True, dl=0,
         desc=['Tramvay 5 nəfərə doğru gedir. Sən körpünün üstündəsən,',
               'yanında iri bədənli bir adam var. Tramvay körpünün',
               'altından keçməmiş onu yola itələsən, tramvay dayanacaq.']),
    dict(ad='Dövrə', act='QOLU ÇƏK', means=True, dl=-4,
         desc=['Qolu çəksən, tramvay dövrə yola keçir.',
               'Orada iri bədənli 1 adam var: tramvay ona dəyib dayanır,',
               '5 nəfər sağ qalır. Çəkməsən, 5 nəfər həlak olur.']),
    dict(ad='Günahkar adam', act='ADAMI İTƏLƏ', means=True, dl=0,
         desc=['Körpünün üstündəki iri bədənli adam həmin 5 nəfəri',
               'yola bağlayan günahkardır. Onu vaxtında itələsən,',
               'tramvay dayanacaq və 5 nəfər xilas olacaq.']),
]

# ---------- yol: hamar qövslər (iti döngə yoxdur) ----------
def _unit(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dz)
    return dx / d, dz / d, d

def smooth(pts, t=4.0, step=.7):
    """Sınıq xətti dönmə nöqtələrində dairəvi qövslə yumşaldır (relsin əyriliyi)."""
    out = [tuple(pts[0])]
    for k in range(1, len(pts) - 1):
        p0, p1, p2 = pts[k-1], pts[k], pts[k+1]
        ux, uz, di = _unit(p0, p1); wx, wz, do = _unit(p1, p2)
        cross = ux * wz - uz * wx; dot = ux * wx + uz * wz
        th = math.atan2(abs(cross), dot)
        if th < 1e-3:
            out.append(tuple(p1)); continue
        tt = min(t, di * .5, do * .5)
        r = tt / math.tan(th / 2); sg = 1 if cross > 0 else -1
        ax, az = p1[0] - ux * tt, p1[1] - uz * tt
        nx, nz = -uz * sg, ux * sg
        n = max(2, int(r * th / step))
        for q in range(n + 1):
            ph = th * q / n
            out.append((ax + r * math.sin(ph) * ux + r * (1 - math.cos(ph)) * nx,
                        az + r * math.sin(ph) * uz + r * (1 - math.cos(ph)) * nz))
    out.append(tuple(pts[-1]))
    res = [out[0]]
    for q in out[1:]:
        if math.hypot(q[0] - res[-1][0], q[1] - res[-1][1]) > 1e-6:
            res.append(q)
    return res

def cut(P, zmax):
    out = [P[0]]
    for q in P[1:]:
        if q[1] >= zmax:
            a = out[-1]; f = (zmax - a[1]) / (q[1] - a[1]) if q[1] != a[1] else 0
            out.append((a[0] + (q[0] - a[0]) * f, zmax)); return out
        out.append(q)
    return out

def raw_path(i, act):
    """Xam (iti bucaqlı) yol və tramvayın dayanacağı z. Keçid yolu uzadılıb ki, döngə yumşaq olsun."""
    if not act:
        return [(0, START), (0, 80)], FIVE_Z - 1.5
    if i == 0:
        return [(0, START), (0, 0), (6, 16), (6, 80)], FIVE_Z - 1.5
    if i == 2:
        return [(0, START), (0, 0), (5, 10), (5, 21), (0, 29), (0, 80)], 16.8
    return [(0, START), (0, 80)], 12.8

_PC = {}
def paths(i, act):
    key = (i, bool(act))
    if key not in _PC:
        raw, endz = raw_path(i, act)
        _PC[key] = cut(smooth(raw), endz)
    return _PC[key]

def seglen(p):
    return sum(math.hypot(p[k][0] - p[k-1][0], p[k][1] - p[k-1][1]) for k in range(1, len(p)))

def pos_at(p, s):
    if s < 0:                                   # başlanğıcdan əvvəl (tramvayın arxası) düz xətlə davam edir
        dx, dz = p[1][0] - p[0][0], p[1][1] - p[0][1]; d = math.hypot(dx, dz)
        return p[0][0] + dx / d * s, p[0][1] + dz / d * s, math.atan2(dx, dz)
    for k in range(1, len(p)):
        dx, dz = p[k][0] - p[k-1][0], p[k][1] - p[k-1][1]
        d = math.hypot(dx, dz)
        if s <= d or k == len(p) - 1:
            f = min(1, s / d)
            return p[k-1][0] + dx * f, p[k-1][1] + dz * f, math.atan2(dx, dz)
        s -= d

G = dict(ph='menu', cur=0, t=0, s=0, act=False, late=False, crash=False, endT=0, rt=0,
         rem=9, world=[], people=[], parts=[], ans={}, shake=0, tram=None, camt=Vec3(0, 1, 0),
         horns=set(), nsplat=0, slow=1.0, flash=0.0, left=99.0, clk=0.0,
         pools=[], clouds=[], bog=[], pusher=None, one=None, land_cb=None)

# ---------- zaman xətti: açar kadrlar və gecikmiş çağırışlar ----------
KF, LATER = [], []

def _set(e, attr):
    return lambda v: setattr(e, attr, v)

def kf(setter, keys, owner=None):
    KF.append(dict(set=setter, keys=keys, t0=G['clk'], owner=owner))

def later(delay, fn, owner=None):
    LATER.append([G['clk'] + delay, fn, owner])

def drop_owner(o):
    KF[:] = [a for a in KF if a['owner'] is not o]
    LATER[:] = [a for a in LATER if a[2] is not o]

def _ease(u, m):
    if m == 'in': return u * u
    if m == 'out': return 1 - (1 - u) * (1 - u)
    if m == 'lin': return u
    return u * u * (3 - 2 * u)

def run_timeline():
    for a in LATER[:]:
        if G['clk'] >= a[0]:
            LATER.remove(a); a[1]()
    for a in KF[:]:
        t = G['clk'] - a['t0']; ks = a['keys']
        if t >= ks[-1][0]:
            a['set'](ks[-1][1]); KF.remove(a); continue
        if t <= ks[0][0]:
            a['set'](ks[0][1]); continue
        for j in range(1, len(ks)):
            if t < ks[j][0]:
                t0, v0 = ks[j-1][0], ks[j-1][1]
                t1, v1 = ks[j][0], ks[j][1]
                m = ks[j][2] if len(ks[j]) > 2 else 'io'
                a['set'](v0 + (v1 - v0) * _ease((t - t0) / (t1 - t0), m)); break

# ---------- prosedur teksturalar (PIL ilə kodla yaradılır, fayl lazım deyil) ----------
TEX = {}
try:
    from PIL import Image, ImageDraw

    def _c(v):
        return 0 if v < 0 else 255 if v > 255 else int(v)

    def _mk(img, mip=True):
        t = Texture(img.convert('RGBA'))
        if mip:
            try: t.filtering = 'mipmap'
            except Exception: pass
        return t

    def _noise(base, var, seed, size=128, tint=(1, 1, 1)):
        r = random.Random(seed)
        img = Image.new('RGB', (size, size), base); px = img.load()
        for y in range(size):
            for x in range(size):
                n = r.randint(-var, var)
                px[x, y] = (_c(base[0] + n * tint[0]), _c(base[1] + n * tint[1]), _c(base[2] + n * tint[2]))
        return img

    def _grass():
        img = _noise((88, 130, 72), 16, 1, tint=(.6, 1, .5))
        d = ImageDraw.Draw(img); r = random.Random(2)
        for _ in range(260):
            x, y = r.randint(0, 127), r.randint(3, 127); g = r.randint(-25, 30)
            d.line([(x, y), (x + r.randint(-1, 1), y - r.randint(2, 5))], fill=(_c(80 + g), _c(135 + g), _c(66 + g)))
        for _ in range(14):                                   # kiçik çiçəklər
            x, y = r.randint(1, 126), r.randint(1, 126)
            d.point((x, y), fill=r.choice([(240, 240, 220), (240, 220, 90), (200, 120, 190)]))
        return img

    def _asphalt():
        img = _noise((82, 84, 90), 9, 3)
        px = img.load(); r = random.Random(4); d = ImageDraw.Draw(img)
        for _ in range(260):
            x, y = r.randint(0, 127), r.randint(0, 127); v = r.randint(110, 150)
            px[x, y] = (v, v, v + 4)
        for _ in range(4):                                    # çatlaqlar
            x, y = r.randint(0, 127), r.randint(0, 127)
            for _ in range(r.randint(8, 18)):
                nx, ny = x + r.randint(-3, 3), y + r.randint(-3, 3)
                d.line([(x, y), (nx, ny)], fill=(50, 52, 56)); x, y = nx, ny
        return img

    def _paving():
        img = _noise((186, 182, 174), 8, 5)
        d = ImageDraw.Draw(img)
        for k in (0, 64):
            d.line([(k, 0), (k, 127)], fill=(150, 146, 140)); d.line([(0, k), (127, k)], fill=(150, 146, 140))
        return img

    def _facade(cols, rows, seed, brick=False):
        S = 128; r = random.Random(seed)
        img = Image.new('RGB', (S, S), (232, 230, 226)); d = ImageDraw.Draw(img)
        if brick:
            img = Image.new('RGB', (S, S), (178, 104, 84)); d = ImageDraw.Draw(img)
            for y in range(0, S, 6):
                d.line([(0, y), (S, y)], fill=(150, 90, 72))
                for x in range((y // 6 % 2) * 6, S, 12):
                    d.line([(x, y), (x, y + 6)], fill=(150, 90, 72))
        cw, rh = S // cols, S // rows
        for cx in range(cols):
            for ry in range(rows):
                x0, x1 = int(cx * cw + cw * .2), int(cx * cw + cw * .8)
                y0, y1 = int(ry * rh + rh * .2), int(ry * rh + rh * .78)
                lit = r.random() < .18
                fill = (255, 226, 150) if lit else (r.randint(60, 90), r.randint(95, 125), r.randint(130, 160))
                d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], fill=(235, 235, 230))
                d.rectangle([x0, y0, x1, y1], fill=fill)
                d.line([(x0 - 1, y1 + 2), (x1 + 1, y1 + 2)], fill=(190, 188, 184))
                d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=(212, 212, 218))
        d.line([(0, 0), (S, 0)], fill=(206, 204, 199))
        return img

    def _vig(rgb, strength, size=192):
        img = Image.new('RGBA', (size, size)); px = img.load(); c = (size - 1) / 2
        for y in range(size):
            for x in range(size):
                dd = math.hypot(x - c, y - c) / c
                a = max(0.0, min(1.0, (dd - .55) / .8)); a *= a
                px[x, y] = (rgb[0], rgb[1], rgb[2], int(a * strength))
        return img

    TEX['grass'] = _mk(_grass())
    TEX['asphalt'] = _mk(_asphalt())
    TEX['ballast'] = _mk(_noise((122, 118, 110), 38, 6))
    TEX['paving'] = _mk(_paving())
    TEX['fac_a'] = _mk(_facade(2, 1, 7))
    TEX['fac_b'] = _mk(_facade(4, 2, 8))
    TEX['fac_c'] = _mk(_facade(3, 1, 9, brick=True))
    TEX['vig'] = _mk(_vig((0, 0, 0), 230), mip=False)
    TEX['vig_red'] = _mk(_vig((190, 0, 0), 255), mip=False)

    def _dest(txt, size=(384, 64)):                            # tramvayın LED istiqamət lövhəsi
        from PIL import ImageFont
        img = Image.new('RGB', size, (8, 8, 8)); d = ImageDraw.Draw(img)
        try:
            f = ImageFont.truetype(_font, 44)
            d.text((size[0] // 2, size[1] // 2), txt, fill=(255, 170, 20), font=f, anchor='mm')
        except Exception:
            d.text((size[0] // 2 - 40, size[1] // 2 - 8), txt, fill=(255, 170, 20))
        return img
    TEX['dest'] = _mk(_dest('1   Bakı'), mip=False)

    def _ad():                                                   # reklam lövhəsi: şəhər mənzərəsi
        Wd, Ht = 128, 192
        img = Image.new('RGB', (Wd, Ht)); d = ImageDraw.Draw(img); r = random.Random(21)
        for y in range(Ht):
            t = y / Ht
            d.line([(0, y), (Wd, y)], fill=(_c(70 + 110 * t), _c(140 + 80 * t), _c(215 + 30 * t)))
        for x in range(0, Wd, 13):
            hh = r.randint(60, 135); w = r.randint(10, 16); cc = r.randint(150, 205)
            d.rectangle([x, Ht - hh - 30, x + w, Ht - 30], fill=(_c(cc - 30), _c(cc - 10), _c(cc + 20)))
            for yy in range(Ht - hh - 24, Ht - 34, 9):
                d.line([(x + 2, yy), (x + w - 2, yy)], fill=(_c(cc + 30), _c(cc + 40), 245))
        d.rectangle([0, Ht - 30, Wd, Ht], fill=(70, 140, 80))
        d.polygon([(54, Ht), (74, Ht), (68, Ht - 30), (60, Ht - 30)], fill=(210, 200, 180))
        d.rectangle([0, 0, Wd - 1, Ht - 1], outline=(240, 240, 240), width=2)
        return img
    def _busmap():                                               # marşrut sxemi
        img = Image.new('RGB', (128, 176), (246, 246, 240)); d = ImageDraw.Draw(img); r = random.Random(31)
        d.rectangle([0, 0, 127, 18], fill=(30, 110, 190))
        for col in [(220, 60, 60), (40, 150, 80), (240, 170, 30), (130, 60, 170)]:
            pts = [(r.randint(10, 118), r.randint(30, 165)) for _ in range(5)]
            d.line(pts, fill=col, width=3)
            for q in pts:
                d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=(255, 255, 255), outline=col)
        return img
    def _setts():                                                # qranit daş döşəmə (kubik daşlar)
        S = 128; img = Image.new('RGB', (S, S), (62, 62, 64)); d = ImageDraw.Draw(img); r = random.Random(41)
        n = 8; cs = S // n
        for row in range(n):
            off = (cs // 2) if row % 2 else 0
            for col in range(-1, n + 1):
                x0, y0 = col * cs + off + 1, row * cs + 1
                v = r.randint(120, 172); tn = r.randint(-8, 8)
                d.rectangle([x0, y0, x0 + cs - 3, y0 + cs - 3], fill=(_c(v + tn), _c(v), _c(v - tn)))
                for _ in range(4):
                    px, py = r.randint(x0, x0 + cs - 3), r.randint(y0, y0 + cs - 3)
                    d.point((px, py), fill=(_c(v - 28),) * 3)
        return img
    TEX['setts'] = _mk(_setts())

    def _stone_fac():                                            # tarixi daş fasad: hündür pəncərələr, üçbucaq alınlıq
        S = 128; r = random.Random(51)
        img = Image.new('RGB', (S, S), (238, 232, 218)); d = ImageDraw.Draw(img)
        for _ in range(300):
            d.point((r.randint(0, S - 1), r.randint(0, S - 1)), fill=(_c(226 + r.randint(-8, 6)),) * 2 + (_c(206 + r.randint(-8, 6)),))
        for cx in (32, 96):
            x0, x1, y0, y1 = cx - 13, cx + 13, 28, 108
            d.rectangle([x0 - 5, y0 - 6, x1 + 5, y1 + 3], fill=(250, 248, 240))
            d.polygon([(x0 - 5, y0 - 6), (cx, y0 - 17), (x1 + 5, y0 - 6)], fill=(250, 248, 240))
            lit = r.random() < .2
            d.rectangle([x0, y0, x1, y1], fill=(255, 226, 150) if lit else (r.randint(52, 70), r.randint(66, 86), r.randint(90, 112)))
            d.line([(cx, y0), (cx, y1)], fill=(240, 240, 236), width=2)
            d.line([(x0, (y0 + y1) // 2 - 8), (x1, (y0 + y1) // 2 - 8)], fill=(240, 240, 236), width=2)
            d.rectangle([x0 - 8, y1 + 3, x1 + 8, y1 + 8], fill=(214, 208, 194))
        d.line([(0, 0), (S, 0)], fill=(206, 200, 184), width=3)
        return img
    def _shop():                                                 # mağaza mərtəbəsi: vitrinlər və tentlər
        S = 128; img = Image.new('RGB', (S, S), (128, 120, 108)); d = ImageDraw.Draw(img)
        for k, x0 in enumerate((8, 70)):
            d.rectangle([x0, 40, x0 + 50, 112], fill=(40, 56, 72), outline=(215, 215, 210), width=2)
            d.rectangle([x0 - 2, 24, x0 + 52, 40], fill=((150, 40, 40), (40, 95, 62))[k])
            for q in range(x0, x0 + 52, 8):
                d.line([(q, 24), (q, 40)], fill=(235, 235, 230))
            d.rectangle([x0 + 8, 52, x0 + 42, 100], fill=(70, 90, 110))
        d.rectangle([0, 118, S, 127], fill=(92, 86, 78))
        return img
    def _glass():                                                # şüşə pərdə divar
        S = 128; r = random.Random(61)
        img = Image.new('RGB', (S, S), (60, 90, 130)); d = ImageDraw.Draw(img)
        for ry in range(4):
            for cx in range(4):
                x0, y0 = cx * 32 + 2, ry * 32 + 2
                b = (r.randint(70, 100), r.randint(115, 145), r.randint(165, 195))
                d.rectangle([x0, y0, x0 + 29, y0 + 29], fill=b)
                d.polygon([(x0, y0 + 29), (x0 + 14, y0), (x0 + 22, y0), (x0 + 8, y0 + 29)], fill=(_c(b[0] + 45), _c(b[1] + 45), _c(b[2] + 40)))
        for k in range(0, S, 32):
            d.line([(k, 0), (k, S)], fill=(205, 215, 225), width=2); d.line([(0, k), (S, k)], fill=(205, 215, 225), width=2)
        return img
    def _icon(draw_fn):                                          # hamar kənarlı ikon (4x böyük çəkilib kiçildilir)
        big = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(big))
        return big.resize((64, 64), Image.LANCZOS)
    def _d_disc(d): d.ellipse([3, 3, 252, 252], fill=(255, 255, 255, 255))
    def _d_heart(d):
        d.ellipse([28, 40, 148, 160], fill=(230, 45, 70, 255)); d.ellipse([108, 40, 228, 160], fill=(230, 45, 70, 255))
        d.polygon([(34, 120), (222, 120), (128, 235)], fill=(230, 45, 70, 255))
    def _d_person(d):
        d.ellipse([84, 20, 172, 108], fill=(255, 255, 255, 255))
        try: d.rounded_rectangle([54, 122, 202, 250], radius=52, fill=(255, 255, 255, 255))
        except Exception: d.rectangle([54, 122, 202, 250], fill=(255, 255, 255, 255))
    def _d_arrow(d): d.polygon([(128, 10), (222, 238), (128, 180), (34, 238)], fill=(255, 255, 255, 255))
    TEX['fac_stone'] = _mk(_stone_fac())
    TEX['shop'] = _mk(_shop())
    TEX['glass'] = _mk(_glass())
    for _k, _f in (('disc', _d_disc), ('heart', _d_heart), ('person', _d_person), ('arrow', _d_arrow)):
        TEX[_k] = _mk(_icon(_f), mip=False)
    TEX['ad'] = _mk(_ad(), mip=False)
    TEX['busmap'] = _mk(_busmap(), mip=False)
except Exception as _ex:
    print('Tekstura xətası (teksturasız davam edir):', _ex)

def tx(name):
    return TEX.get(name)

# ---------- obyektlər ----------
def E(**k):
    e = Entity(**k)
    G['world'].append(e)
    return e

def strut(parent, p0, p1, th, col, **k):
    """İki nöqtə arasında nazik çubuq (pantoqraf və s.)."""
    p0, p1 = Vec3(*p0), Vec3(*p1); d = p1 - p0
    L = max(.001, math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z))
    e = Entity(parent=parent, model='cube', color=col, scale=(th, th, L), position=(p0 + p1) / 2, **k)
    e.rotation = Vec3(-math.degrees(math.atan2(d.y, math.hypot(d.x, d.z))), math.degrees(math.atan2(d.x, d.z)), 0)
    return e

def track(p, y=.1, switch=False):
    """Curved embedded track with steel rail sections, regularly spaced sleepers and kerbs."""
    sleeper_step = 1.35
    sleeper_at = 0.0
    distance = 0.0
    for k in range(1, len(p)):
        x0, z0 = p[k-1]; x1, z1 = p[k]
        dx, dz = x1 - x0, z1 - z0
        d = math.hypot(dx, dz)
        if d < 1e-6: continue
        a = math.degrees(math.atan2(dx, dz))
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        nx, nz = dz / d, -dx / d
        E(model='plane', color=H('#ffffff') if tx('setts') else H('#8a8780'), texture=tx('setts'),
          texture_scale=(3.6 / 2, (d + .03) / 2), scale=(3.6, 1, d + .03), position=(mx, y, mz), rotation_y=a)
        for sgn in (-1, 1):
            # Rail foot, web and bright running head form a recognisable steel profile.
            rx, rz = mx + nx * .75 * sgn, mz + nz * .75 * sgn
            E(model='cube', color=H('#596168'), scale=(.17, .045, d + .035),
              position=(rx, y + .04, rz), rotation_y=a)
            E(model='cube', color=H('#454c52'), scale=(.055, .14, d + .035),
              position=(rx, y + .13, rz), rotation_y=a)
            E(model='cube', color=H('#b6bdc1'), scale=(.095, .065, d + .035),
              position=(rx, y + .23, rz), rotation_y=a)
            E(model='cube', color=H('#9a968e'), scale=(.16, .1, d + .05), position=(mx + nx*1.8*sgn, y + .03, mz + nz*1.8*sgn), rotation_y=a)
        while sleeper_at <= distance + d:
            f = max(0.0, (sleeper_at - distance) / d)
            if 0 <= f <= 1:
                sx, sz = x0 + dx * f, z0 + dz * f
                E(model='cube', color=H('#55483a'), scale=(1.82, .14, .24),
                  position=(sx, y + .015, sz), rotation_y=a)
            sleeper_at += sleeper_step
        distance += d

    if switch and len(p) > 1:
        # Compact switch motor and two linkage rods at the turnout toe.
        x0, z0 = p[0]
        dx, dz = p[1][0] - x0, p[1][1] - z0
        d = max(1e-6, math.hypot(dx, dz))
        nx, nz = dz / d, -dx / d
        side = 1 if p[-1][0] >= x0 else -1
        mx, mz = x0 + nx * 1.45 * side, z0 + nz * 1.45 * side
        angle = math.degrees(math.atan2(dx, dz))
        E(model='cube', color=H('#292e32'), scale=(.56, .27, .72),
          position=(mx, y + .22, mz), rotation_y=angle)
        E(model='cube', color=H('#d5a91c'), scale=(.38, .055, .48),
          position=(mx, y + .385, mz), rotation_y=angle)
        for offset in (-.35, .35):
            E(model='cube', color=H('#858c91'), scale=(.045, .035, 1.05),
              position=(x0 + nx * offset * side, y + .30, z0 + dz / d * .55), rotation_y=angle)

def shade(c, f):
    """Rəngi f dəfə tünd/açıq edir, şəffaflığı toxunmur."""
    return RGBA(min(255, c[0] * 255 * f), min(255, c[1] * 255 * f), min(255, c[2] * 255 * f))

JEANS = ['#3b5f8c', '#2f4f7a', '#4a6fa0', '#26354d']
FEM_STYLES = ('jacketf', 'top', 'coatf', 'hijab')

def person(col, s=1, mask=False, pos=(0, 0, 0), style=None):
    """Şəkildəki kimi müxtəlif geyimli insanlar.
    style: jacket | jacketf | hoodie | suit | coat | coatf | top | hijab | heavy (None = təsadüfi).
    col: əsas (üst) geyimin rəngi."""
    p = E(position=pos, scale=s)
    heavy = s > 1.3
    if heavy:                                     # iri bədənli adam: boyu eyni, eni və qalınlığı çox
        p.scale = (s * .95, s * .7, s * .85)
    if style is None:
        style = 'heavy' if heavy else random.choice(['jacket', 'jacket', 'hoodie', 'suit', 'coat', 'jacketf', 'top', 'coatf', 'hijab'])
    fem = style in FEM_STYLES
    longc = style in ('coat', 'coatf', 'hijab')
    B = lambda model='cube', **k: Entity(parent=p, model=model, **k)

    sk = random.choice([H('#f0c9a0'), H('#e5b88e'), H('#d9a579'), H('#f4d3b0'), H('#c68e63')])
    hair = random.choice([H('#3b2a20'), H('#1c1512'), H('#6b4a2b'), H('#a8793a'), H('#555555')])
    dark = H('#1b1b1f')
    suit_c = H('#1e2433')
    pants = suit_c if style == 'suit' else (H('#2b2b30') if longc else H(random.choice(JEANS)))
    formal = style in ('suit', 'coat', 'coatf', 'hijab')
    shoe = H('#17171a') if formal else H('#f1f1f1')
    tee = random.choice([H('#e8e8e8'), H('#d9d2b8'), H('#9fb7d0'), H('#8a8f98'), H('#2a2a2e')])
    if style == 'heavy': tee = H('#d6d8dc')

    # ayaqlar (şalvar / cins, ayaqqabı)
    p.legs = []
    for sx in (-1, 1):
        l = Entity(parent=p, position=(.14 * sx, .75, 0))
        Entity(parent=l, model='cube', color=pants, scale=(.21, .7, .23), position=(0, -.35, 0))
        Entity(parent=l, model='cube', color=shoe, scale=(.23, .12, .38), position=(0, -.71, -.05))
        Entity(parent=l, model='cube', color=H('#8d9096') if not formal else dark, scale=(.24, .05, .39), position=(0, -.745, -.05))
        l.sgn = sx; p.legs.append(l)

    # gövdə
    tw = .5 if fem else .56
    Entity(parent=p, model='cube', color=col, scale=(tw, .72, .3), position=(0, 1.08, 0))
    if not longc:
        B(color=dark, scale=(tw + .02, .07, .32), position=(0, .76, 0))          # kəmər
    if style in ('jacket', 'jacketf', 'heavy'):                                   # açıq gödəkçə, içində köynək
        B(color=tee, scale=(.26 if style == 'heavy' else .2, .6, .02), position=(0, 1.1, -.155))
        for sx in (-1, 1):
            B(color=dark, scale=(.025, .62, .02), position=(.11 * sx, 1.1, -.16))
        B(color=col, scale=(tw + .02, .12, .34), position=(0, 1.43, 0))           # yaxa
        if style == 'heavy':
            B('sphere', color=tee, scale=(.5, .5, .3), position=(0, .96, -.1))   # qarın
    elif style == 'hoodie':
        B(color=col, scale=(.36, .2, .2), position=(0, 1.5, .1))                  # kapüşon
        B(color=shade(col, .8), scale=(.32, .14, .02), position=(0, .9, -.155))   # cib
        for sx in (-1, 1):
            B(color=H('#f0f0f0'), scale=(.015, .16, .01), position=(.05 * sx, 1.42, -.16))
        bp = random.choice([H('#222a35'), H('#6b2d2d'), H('#2d4a3a')])            # bel çantası
        B(color=bp, scale=(.4, .52, .2), position=(0, 1.1, .25))
        for sx in (-1, 1):
            B(color=bp, scale=(.05, .5, .02), position=(.15 * sx, 1.16, -.158))
    elif style == 'suit':
        B(color=H('#f4f4f4'), scale=(.15, .45, .02), position=(0, 1.2, -.155))   # ağ köynək
        B(color=random.choice([H('#a31d2a'), H('#274a8a'), H('#1a1a1a')]), scale=(.05, .36, .02), position=(0, 1.16, -.165))  # qalstuk
        for sx in (-1, 1):
            B(color=shade(suit_c, 1.4), scale=(.09, .5, .025), position=(.1 * sx, 1.18, -.158), rotation_z=-8 * sx)  # yaxalıq
    elif style in ('coat', 'coatf', 'hijab'):
        B(color=col, scale=(tw + .06, .72, .34), position=(0, .55, 0))            # uzun paltonun aşağı hissəsi
        B(color=shade(col, .8), scale=(.04, .95, .02), position=(0, .95, -.172))        # düymə cərgəsi
        B(color=col, scale=(tw + .02, .14, .36), position=(0, 1.42, 0))
        if style != 'coat':                                                       # çiyin çantası
            B(color=H('#6b4a2b'), scale=(.04, .8, .02), position=(0, 1.1, -.17), rotation_z=35)
            B(color=H('#6b4a2b'), scale=(.26, .22, .14), position=(.34, .78, .02))
    elif style == 'top':
        B(color=H('#d0d3d8'), scale=(.3, .04, .02), position=(0, 1.38, -.156))

    # qollar
    p.arms = []
    for sgn in (-1, 1):
        a = Entity(parent=p, position=((tw / 2 + .08) * sgn, 1.4, 0))
        Entity(parent=a, model='cube', color=col, scale=(.15, .34, .15), position=(0, -.17, 0))
        Entity(parent=a, model='cube', color=col, scale=(.13, .3, .13), position=(0, -.45, 0))
        Entity(parent=a, model='sphere', color=sk, scale=.12, position=(0, -.64, 0))
        if style == 'suit' and sgn == 1:                                          # portfel
            Entity(parent=a, model='cube', color=H('#2a1c14'), scale=(.07, .3, .44), position=(0, -.8, 0))
            Entity(parent=a, model='cube', color=H('#2a1c14'), scale=(.05, .04, .16), position=(0, -.63, 0))
        a.sgn = sgn; p.arms.append(a)

    # baş
    B(color=sk, scale=(.12, .1, .12), position=(0, 1.5, 0))                       # boyun
    B('sphere', color=sk, scale=.38, position=(0, 1.72, 0))
    if mask:
        B('sphere', color=hair, scale=(.42, .24, .42), position=(0, 1.84, 0))
        B(color=H('#111111'), scale=(.41, .1, .38), position=(0, 1.74, -.005))
        B(color=H('#111111'), scale=(.4, .14, .36), position=(0, 1.62, -.005))
        p.mouth = None
    else:
        if style == 'hijab':
            sc = random.choice([H('#eceae4'), H('#caa98e'), H('#8a9bb0')])
            B('sphere', color=sc, scale=(.46, .5, .4), position=(0, 1.76, .05))   # başörtüsü
            B(color=sc, scale=(.46, .3, .3), position=(0, 1.52, .04))             # çiyinlərə düşən hissə
            B(color=shade(sc, .9), scale=(.36, .05, .06), position=(0, 1.9, -.12))      # alın kənarı
        elif fem:
            B('sphere', color=hair, scale=(.42, .26, .42), position=(0, 1.84, 0))
            B('sphere', color=hair, scale=(.4, .3, .3), position=(0, 1.75, .09))
            B(color=hair, scale=(.36, .6, .12), position=(0, 1.55, .15))          # uzun saç
            for sx in (-1, 1):
                B(color=hair, scale=(.05, .4, .1), position=(.19 * sx, 1.62, .0))
        else:
            B('sphere', color=hair, scale=(.42, .24, .42), position=(0, 1.84, 0))
            B('sphere', color=hair, scale=(.4, .3, .3), position=(0, 1.75, .09))
            if random.random() < .3:
                B(color=hair, scale=(.22, .1, .1), position=(0, 1.63, -.125))     # saqqal
        for sx in (-1, 1):
            B('sphere', color=H('#f4f4f4'), scale=.065, position=(.07 * sx, 1.745, -.172))
            B('sphere', color=H('#111111'), scale=.035, position=(.07 * sx, 1.745, -.2))
            B(color=hair if style != 'hijab' else H('#3b2a20'), scale=(.09, .02, .03), position=(.07 * sx, 1.8, -.18))
        B(color=sk, scale=(.05, .08, .06), position=(0, 1.69, -.195))
        p.mouth = B(color=H('#8a2a2a') if fem else H('#5a1a1a'), scale=(.1, .02, .03), position=(0, 1.62, -.188))
    p.panic = False; p.fallen = False
    p.mode = 'auto'            # auto | calm | walk | scripted | flail | limp | ragdoll
    p.is_down = False; p.hit_t = 0.0
    p.fly = False; p.vx = p.vy = p.vz = 0.0; p.fly_age = 0.0; p.fly_T = .5
    p.spin_to = None; p.rz_t = 0.0; p.pooled = True; p.lie_x = 0.0; p.lie_z = 1.0
    p.ph = random.uniform(0, 6.28); p.base_y = pos[1]
    if DEBUG:                                       # Entity-nin daxili adları ilə toqquşma yoxlaması
        for _n in ('mode', 'is_down', 'fly', 'vx', 'vy', 'vz', 'fly_age', 'fly_T', 'spin_to', 'rz_t', 'pooled', 'lie_x', 'lie_z',
                   'hit_t', 'fallen', 'panic', 'ph', 'base_y', 'legs', 'arms', 'mouth'):
            if not hasattr(p, _n):
                print('DİQQƏT: person.%s təyin olunmadı (Ursina-nın daxili adı ilə toqquşur?)' % _n)
    G['people'].append(p)
    if pos[1] < .5:                               # yerdə dayananların yumşaq kölgəsi
        E(model='sphere', color=RGBA(0, 0, 0, .35), scale=(.9 * s, .02, .9 * s), position=(pos[0], .17, pos[2]), shader=None)
    return p

def make_bogie():
    """Dişli görünüşlü, üçoxlu olmayan tramvay bogisi: iki ox, asqı və əyləc detalları."""
    b = E()
    steel, dark, rubber = H('#50565d'), H('#252a30'), H('#15171a')
    cylinder = Cylinder(resolution=24)
    Entity(parent=b, model='cube', color=dark, scale=(1.72, .24, 1.82), position=(0, .45, 0))
    Entity(parent=b, model='cube', color=steel, scale=(1.48, .13, .48), position=(0, .62, 0))
    for sx in (-1, 1):
        # İki ox cütü: təkər, metal halqa, ox və görünən yay/amortizator.
        Entity(parent=b, model=cylinder, color=steel, scale=(.13, .13, 1.48), position=(sx * .73, .44, 0), rotation_x=90)
        for dz in (-.62, .62):
            Entity(parent=b, model=cylinder, color=rubber, scale=(.62, .20, .62), position=(sx * .73, .44, dz), rotation_z=90)
            Entity(parent=b, model=cylinder, color=H('#7c8288'), scale=(.34, .205, .34), position=(sx * .73, .44, dz), rotation_z=90)
            Entity(parent=b, model=cylinder, color=H('#353a40'), scale=(.16, .21, .16), position=(sx * .73, .44, dz), rotation_z=90)
        for dz in (-.52, .52):
            Entity(parent=b, model='cube', color=H('#777d83'), scale=(.18, .34, .18), position=(sx * .73, .91, dz))
            Entity(parent=b, model='cube', color=H('#343a40'), scale=(.26, .10, .34), position=(sx * .73, .23, dz))
        Entity(parent=b, model='cube', color=dark, scale=(.12, .28, 1.34), position=(sx * .73, .43, 0))
    return b

def tram_body_mesh():
    """Slightly tapered, chamfered tram shell with clipped roof corners."""
    # Cross section follows the low floor, broad passenger cabin and narrowed roof.
    profile = [(-1.20, 1.20), (-1.29, 1.38), (-1.29, 2.42),
               (-1.13, 2.62), (1.13, 2.62), (1.29, 2.42),
               (1.29, 1.38), (1.20, 1.20)]
    rings = [(-1.51, .91), (-1.39, .98), (1.39, .98), (1.51, .91)]
    verts = [(x * taper, y, z) for z, taper in rings for x, y in profile]
    tris = []
    n = len(profile)
    for ring in range(len(rings) - 1):
        a, b = ring * n, (ring + 1) * n
        for j in range(n):
            j2 = (j + 1) % n
            tris.extend(((a + j, a + j2, b + j2), (a + j, b + j2, b + j)))
    # Close both ends with a fan; this keeps the cabin a single clean shell.
    verts.extend(((0, 1.92, rings[0][0]), (0, 1.92, rings[-1][0])))
    front_cap, rear_cap = len(verts) - 2, len(verts) - 1
    for j in range(n):
        j2 = (j + 1) % n
        tris.extend(((front_cap, j2, j), (rear_cap, (len(rings) - 1) * n + j,
                                           (len(rings) - 1) * n + j2)))
    mesh = Mesh(vertices=verts, triangles=tris, mode='triangle', static=True)
    mesh.generate_normals(smooth=False)
    return mesh

def make_tram(low=False):
    """Paftalardakı sarı-qrafit Bakı tramvayı: üç artikulyasiyalı gövdə və işlək pantograf."""
    t = E()
    YEL, DKY, BLK = H('#f5b900'), H('#bd8900'), H('#171a1e')
    GLASS, FRAME = H('#17212a'), H('#2a3036')
    metal, wheel = H('#899198'), H('#202327')
    shell = tram_body_mesh()
    Entity(parent=t, model='cube', color=RGBA(0, 0, 0, .26), scale=(3.15, .02, 9.55), position=(0, .30, -.05), shader=None)

    sections = []
    for idx, zc in enumerate((3.0, 0.0, -3.0)):
        car = Entity(parent=t, position=(0, 0, zc))
        sections.append(car)
        front = idx == 0
        rear = idx == 2
        # Hər vaqon ayrıca döşəmə, ətək, rəng zolağı və damdan ibarətdir.
        Entity(parent=car, model='cube', color=BLK, scale=(2.62, .42, 3.12), position=(0, 1.00, 0))
        Entity(parent=car, model=shell, color=YEL)
        Entity(parent=car, model='cube', color=DKY, scale=(2.61, .07, 3.04), position=(0, 1.24, 0))
        Entity(parent=car, model='cube', color=GLASS, scale=(2.60, .83, 2.96), position=(0, 2.47, 0))
        Entity(parent=car, model='cube', color=H('#303b45'), scale=(2.60, .045, 2.94), position=(0, 2.88, 0))
        Entity(parent=car, model='cube', color=DKY, scale=(2.63, .12, 3.10), position=(0, 2.98, 0))
        Entity(parent=car, model='cube', color=H('#777f87'), scale=(2.32, .20, 2.94), position=(0, 3.14, 0))

        # Yan şüşələr, alüminium çərçivələr və bir cüt sürüşən qapı yarpağı.
        door_z = -.10
        for side in (-1, 1):
            Entity(parent=car, model='cube', color=H('#14191e'), scale=(.045, .90, 2.82), position=(side * 1.305, 2.46, 0))
            for wz in (-1.22, .98):
                Entity(parent=car, model='cube', color=H('#1b2832'), scale=(.035, .67, .76), position=(side * 1.331, 2.51, wz))
                for zz in (wz - .40, wz + .40):
                    Entity(parent=car, model='cube', color=metal, scale=(.045, .78, .035), position=(side * 1.35, 2.48, zz))
                Entity(parent=car, model='cube', color=H('#929ba2'), scale=(.045, .035, .80), position=(side * 1.35, 2.87, wz))
                Entity(parent=car, model='cube', color=H('#929ba2'), scale=(.045, .035, .80), position=(side * 1.35, 2.09, wz))
            # Qapının şüşəsi qara çərçivədədir; sarı kənar və tutacaqlar onu oxunaqlı edir.
            Entity(parent=car, model='cube', color=FRAME, scale=(.055, 1.62, .98), position=(side * 1.34, 1.95, door_z))
            Entity(parent=car, model='cube', color=H('#344957'), scale=(.06, 1.40, .78), position=(side * 1.375, 2.00, door_z))
            for dz in (-.51, .51):
                Entity(parent=car, model='cube', color=DKY, scale=(.06, 1.72, .045), position=(side * 1.405, 1.94, door_z + dz))
            Entity(parent=car, model='cube', color=H('#c5a000'), scale=(.035, .40, .035), position=(side * 1.42, 1.74, door_z))
            Entity(parent=car, model='cube', color=H('#a2a9ae'), scale=(.06, .05, 1.02), position=(side * 1.40, 1.12, door_z))
        # Aşağıda qoruyucu örtük, servis panelləri və ön/arxa işıq qrupları.
        for side in (-1, 1):
            Entity(parent=car, model='cube', color=BLK, scale=(.08, .35, 2.72), position=(side * 1.30, .86, 0))
            for wz in (-1.10, 1.10):
                Entity(parent=car, model='cube', color=H('#555d64'), scale=(.04, .20, .42), position=(side * 1.35, .82, wz))
        if front or rear:
            sg = 1 if front else -1
            # Kabin şüşəsi, marşrut lövhəsi, silecek və bufer.
            Entity(parent=car, model='cube', color=FRAME, scale=(2.28, 1.10, .10), position=(0, 2.30, sg * 1.53))
            Entity(parent=car, model='cube', color=H('#263744'), scale=(2.04, .88, .06), position=(0, 2.34, sg * 1.59))
            for wx, wr in ((-.48, 12), (.18, -12)):
                Entity(parent=car, model='cube', color=H('#080a0c'), scale=(.78, .025, .025), position=(wx, 1.96, sg * 1.63), rotation_z=wr)
            Entity(parent=car, model='cube', color=BLK, scale=(1.36, .24, .06), position=(0, 2.91, sg * 1.55))
            Entity(parent=car, model='cube', color=H('#ffbd28'), scale=(1.12, .11, .025), position=(0, 2.91, sg * 1.59), shader=None)
            for x in (-.91, .91):
                Entity(parent=car, model='sphere', color=H('#fff4d1') if front else H('#bf3030'), scale=(.23, .17, .07), position=(x, 1.39, sg * 1.56), shader=None)
                if front:
                    Entity(parent=car, model='sphere', color=RGBA(255, 238, 175, .16), scale=(.46, .34, .075), position=(x, 1.39, sg * 1.60), shader=None)
            Entity(parent=car, model='cube', color=H('#25292d'), scale=(1.24, .20, .22), position=(0, .79, sg * 1.58))

    # Qara elastomer körüklər artikulyasiya oynaqlarını örtür; ayrı hissələr döngədə bucaq alır.
    for zc in (1.50, -1.50):
        Entity(parent=t, model='cube', color=H('#171a1d'), scale=(2.42, 2.30, .30), position=(0, 1.91, zc))
        for x in (-1.18, 1.18):
            Entity(parent=t, model='cube', color=H('#303438'), scale=(.055, 2.05, .055), position=(x, 1.94, zc))
        for y in (1.03, 2.76):
            Entity(parent=t, model='cube', color=H('#34383c'), scale=(2.40, .055, .055), position=(0, y, zc))

    # Pantograf və HVAC yalnız orta vaqonda yerləşir.
    roof = Entity(parent=sections[1])
    Entity(parent=roof, model='cube', color=H('#454b50'), scale=(1.45, .25, 1.48), position=(0, 3.36, -.15))
    for x in (-.54, -.18, .18, .54):
        Entity(parent=roof, model='cube', color=H('#6c747a'), scale=(.045, .025, 1.12), position=(x, 3.50, -.15))
    top = 4.3 if low else 6.1
    # Elastik bazalı, ikiqat çarpaz qolları olan pantograf; üst kontakt başlığı eninədir.
    Entity(parent=roof, model='cube', color=BLK, scale=(.92, .10, .76), position=(0, 3.56, .72))
    mid = (3.68 + top) * .5
    strut(roof, (-.38, 3.63, .72), (-.38, mid, .72), .065, H('#555c62'))
    strut(roof, (-.38, mid, .72), (0, top, .72), .065, H('#555c62'))
    strut(roof, (.38, 3.63, .72), (.38, mid, .72), .065, H('#555c62'))
    strut(roof, (.38, mid, .72), (0, top, .72), .065, H('#555c62'))
    strut(roof, (-.38, 3.63, .72), (.38, mid, .72), .045, H('#858c91'))
    strut(roof, (.38, 3.63, .72), (-.38, mid, .72), .045, H('#858c91'))
    Entity(parent=roof, model='cube', color=H('#272b2e'), scale=(1.22, .06, .14), position=(0, top, .72))
    Entity(parent=roof, model='cube', color=H('#b8c0c5'), scale=(1.16, .035, .08), position=(0, top + .045, .72))
    t.sections = sections
    return t

GLASSC = RGBA(175, 215, 238, .30)

def glass_pane(x, y, z, L, h, rz=0):
    """Şüşə məhəccər paneli (xy müstəvisində nazik, rz: maili hissələr üçün)."""
    E(model='cube', color=GLASSC, scale=(L, h, .03), position=(x, y, z), rotation_z=rz, shader=None)

def make_bridge():
    """Piyada körpüsü: beton platforma, hər iki tərəfdə pilləkən, şüşə məhəccər, dayaqlar.
    Tramvay tərəfindəki (yaxın) məhəccərdə boşluq var: adamın itələnib yıxılması üçün."""
    CON, CON2, MET = H('#9d9b95'), H('#8c8f93'), H('#7f878f')
    for x in (-4.5, 4.5):                                          # sütunlar
        E(model='cube', color=CON2, scale=(.6, 5, .6), position=(x, 2.5, BR_Z))
        E(model='cube', color=H('#59666f'), scale=(1.0, .3, 1.0), position=(x, .15, BR_Z))
        E(model='cube', color=H('#59666f'), scale=(.85, .25, .85), position=(x, 4.75, BR_Z))
    E(model='cube', color=CON, scale=(13, .4, 3), position=(0, 5, BR_Z))                     # platforma
    E(model='cube', color=CON2, scale=(13.04, .18, 3.04), position=(0, 4.72, BR_Z))          # alt zolaq
    E(model='plane', color=H('#ffffff'), texture=tx('paving'), texture_scale=(4.3, 1), scale=(13, 1, 3), position=(0, 5.205, BR_Z))
    for sx in (-1, 1):                                             # enişlərin altındakı beton dayaq
        E(model='cube', color=CON, scale=(1.4, 4.7, 3), position=(sx * 5.8, 2.35, BR_Z))
    # pilləkənlər: hər addım yerə qədər dolu beton, hündürlük .2, dərinlik .3
    for sx in (-1, 1):
        for k in range(25):
            top = 5.2 - (k + 1) * .2
            E(model='cube', color=H('#b2afa7') if k % 2 else H('#a7a49c'), scale=(.3, top, 3),
              position=(sx * (6.65 + .3 * k), top / 2, BR_Z))
    # şüşə məhəccərlər: platforma boyu
    zf, zn = BR_Z + 1.45, BR_Z - 1.45
    ang = math.degrees(math.atan2(5.0, 7.5)); L = math.hypot(7.5, 5.0)
    def segment(xa, xb, z):                                        # düz hissə
        c, w = (xa + xb) / 2, xb - xa
        glass_pane(c, 5.75, z, w, .9, 0)
        E(model='cube', color=MET, scale=(w, .05, .09), position=(c, 6.25, z))
        E(model='cube', color=MET, scale=(w, .04, .06), position=(c, 5.24, z))
    segment(-6.5, 6.5, zf)                                          # arxa tərəf: tam
    segment(-6.5, -.5, zn)                                          # yaxın tərəf: 2 hissə, ortada boşluq
    segment(2.2, 6.5, zn)
    for x in (-.5, 2.2):
        E(model='cube', color=MET, scale=(.07, 1.05, .07), position=(x, 5.72, zn))
    for z in (zf, zn):
        for x in (-6.5, 6.5):
            E(model='cube', color=MET, scale=(.07, 1.05, .07), position=(x, 5.72, z))
    # şüşə məhəccərlər: pilləkən boyu (maili)
    for sx in (-1, 1):
        for z in (zf, zn):
            glass_pane(sx * 10.25, 2.7 + .55, z, L, .9, sx * ang)
            E(model='cube', color=MET, scale=(L, .05, .09), position=(sx * 10.25, 2.7 + 1.0, z), rotation_z=sx * ang)
            for q in range(7):
                f = q / 6
                E(model='cube', color=MET, scale=(.06, 1.0, .06), position=(sx * (6.5 + 7.5 * f), 5.2 - 5.0 * f + .5, z))

def make_busstop(x, z):
    """Avtobus dayanacağı: şüşə divarlı örtük, taxta skamya, marşrut xəritəsi, işıqlı reklam lövhəsi, mavi dayanma nişanı."""
    DK = H('#2d3136')
    glass = RGBA(180, 215, 235, .30)
    for dx in (-.75, .65):                                          # dayaqlar
        for dz in (-1.75, 1.75):
            E(model='cube', color=DK, scale=(.08, 2.6, .08), position=(x + dx, 1.3, z + dz))
    E(model='cube', color=H('#3a4047'), scale=(1.7, .1, 4.0), position=(x, 2.65, z), rotation_z=-3)       # dam
    E(model='cube', color=H('#23272b'), scale=(1.75, .06, 4.05), position=(x, 2.72, z), rotation_z=-3)
    E(model='cube', color=glass, scale=(.04, 2.2, 3.5), position=(x - .75, 1.4, z), shader=None)           # arxa şüşə
    E(model='cube', color=glass, scale=(1.4, 2.2, .04), position=(x - .05, 1.4, z + 1.75), shader=None)    # yan şüşə
    E(model='cube', color=DK, scale=(.06, .06, 3.5), position=(x - .75, .3, z))
    # skamya
    for k in range(3):
        E(model='cube', color=H('#b87333'), scale=(.15, .04, 2.2), position=(x - .45 + k * .16, .5, z))
    for k in range(3):
        E(model='cube', color=H('#a8652b'), scale=(.04, .12, 2.2), position=(x - .62 - k * .02, .72 + k * .15, z), rotation_z=-10)
    for dz in (-1.0, 1.0):
        E(model='cube', color=DK, scale=(.5, .05, .05), position=(x - .45, .27, z + dz))
        E(model='cube', color=DK, scale=(.05, .5, .05), position=(x - .2, .25, z + dz))
    # marşrut xəritəsi (yaxın ucda, kameraya baxır)
    E(model='cube', color=DK, scale=(.96, 1.4, .06), position=(x - .05, 1.5, z - 1.74))
    if tx('busmap'):
        E(model='quad', texture=tx('busmap'), scale=(.86, 1.3), position=(x - .05, 1.5, z - 1.78), shader=None)
    # işıqlı reklam lövhəsi (yolun tərəfinə baxır)
    za = z + 3.0
    E(model='cube', color=DK, scale=(.2, 2.15, 1.25), position=(x + .1, 1.2, za))
    E(model='cube', color=H('#15181b'), scale=(.3, .12, 1.4), position=(x + .1, 2.35, za))
    if tx('ad'):
        E(model='quad', texture=tx('ad'), scale=(1.08, 1.9), position=(x + .22, 1.2, za), rotation_y=-90, shader=None)
    # avtobus dayanma nişanı
    xs, zs = x + 1.05, z - 2.4
    E(model='cube', color=H('#9aa1a8'), scale=(.06, 2.9, .06), position=(xs, 1.45, zs))
    E(model='cube', color=H('#1b5bb8'), scale=(.06, .55, .5), position=(xs, 2.95, zs))
    E(model='cube', color=H('#ffffff'), scale=(.07, .26, .34), position=(xs, 2.98, zs))
    for dz in (-.1, .1):
        E(model='sphere', color=H('#1b5bb8'), scale=(.08, .07, .07), position=(xs, 2.84, zs + dz))

def make_car(x, z, col, rot, v, rr):
    """Sadə maşın: gövdə, şüşəli kabin, təkərlər, fənərlər. rot=0: +z istiqamətində, 180: -z istiqamətində gedir."""
    c = E(position=(x, .06, z), rotation_y=rot)
    DK = H('#15171a')
    Entity(parent=c, model='cube', color=RGBA(0, 0, 0, .28), scale=(2.1, .02, 4.6), position=(0, .03, 0), shader=None)
    Entity(parent=c, model='cube', color=col, scale=(1.8, .55, 4.2), position=(0, .65, 0))
    Entity(parent=c, model='cube', color=DK, scale=(1.85, .18, 4.25), position=(0, .4, 0))
    Entity(parent=c, model='cube', color=H('#1a222b'), scale=(1.55, .55, 2.3), position=(0, 1.15, -.25))
    Entity(parent=c, model='cube', color=col, scale=(1.5, .07, 1.95), position=(0, 1.46, -.25))
    for sx in (-1, 1):
        for dz in (-1.3, 1.3):
            Entity(parent=c, model='sphere', color=DK, scale=(.22, .64, .64), position=(.9 * sx, .32, dz))
        Entity(parent=c, model='cube', color=H('#fff7c0'), scale=(.4, .14, .05), position=(.6 * sx, .78, 2.1), shader=None)
        Entity(parent=c, model='cube', color=H('#d64933'), scale=(.4, .14, .05), position=(.6 * sx, .78, -2.1), shader=None)
    G['cars'].append(dict(e=c, v=v))

def make_trafficlight(x, z):
    DK = H('#1b1d20')
    E(model='cube', color=H('#3a3f44'), scale=(.12, 3.8, .12), position=(x, 1.9, z))
    E(model='cube', color=DK, scale=(.34, 1.0, .26), position=(x, 3.75, z))
    for k, (c, on) in enumerate(((H('#d32f2f'), False), (H('#f2b705'), False), (H('#2ecc71'), True))):
        E(model='sphere', color=c if on else shade(c, .3), scale=.2, position=(x, 4.05 - k * .3, z - .14), shader=None)
        E(model='cube', color=DK, scale=(.26, .05, .14), position=(x, 4.15 - k * .3, z - .17))     # günlük

def make_bench(x, z):
    """Küçə skamyası (yola baxır)."""
    DK, yb = H('#2d3136'), .2
    for k in range(3):
        E(model='cube', color=H('#b87333'), scale=(.15, .05, 1.7), position=(x - .2 + k * .17, yb + .5, z))
    for k in range(3):
        E(model='cube', color=H('#a8652b'), scale=(.04, .13, 1.7), position=(x - .5 - k * .03, yb + .72 + k * .16, z), rotation_z=-10)
    for dz in (-.75, .75):
        E(model='cube', color=DK, scale=(.55, .05, .06), position=(x - .2, yb + .27, z + dz))
        E(model='cube', color=DK, scale=(.05, .55, .06), position=(x + .05, yb + .27, z + dz))
        E(model='cube', color=DK, scale=(.5, .05, .05), position=(x - .2, yb + .72, z + dz))

def make_bin(x, z):
    E(model='cube', color=H('#2e3a33'), scale=(.42, .85, .42), position=(x, .2 + .43, z))
    E(model='cube', color=H('#1c2420'), scale=(.46, .08, .46), position=(x, .2 + .88, z))

def make_planter(x, z, tree=False, seed=0):
    """Daş güllük: ağac və ya çiçəkli kol."""
    rr = random.Random(seed)
    E(model='cube', color=H('#b8b2a6'), scale=(1.1, .5, 1.1), position=(x, .45, z))
    E(model='cube', color=H('#4a3426'), scale=(.95, .06, .95), position=(x, .72, z))
    if tree:
        E(model='cube', color=H('#5b4332'), scale=(.16, 1.6, .16), position=(x, 1.5, z))
        for dy, sc in ((2.4, 1.6), (3.0, 1.2)):
            E(model='sphere', color=H(rr.choice(['#3f7d3a', '#4a8c42', '#5a9a4a'])), scale=sc, position=(x, dy, z))
    else:
        for k in range(4):
            E(model='sphere', color=H(rr.choice(['#3f7d3a', '#4a8c42'])), scale=rr.uniform(.45, .7),
              position=(x + rr.uniform(-.3, .3), .95, z + rr.uniform(-.3, .3)))
        for k in range(10):
            E(model='sphere', color=H(rr.choice(['#e84a5f', '#ffd35a', '#ffffff', '#c06cd6', '#ff8c42'])), scale=.1,
              position=(x + rr.uniform(-.4, .4), rr.uniform(.9, 1.3), z + rr.uniform(-.4, .4)), shader=None)

def make_street_life():
    """Küçə lampaları, mebel, svetoforlar və sağdakı maşın yolu."""
    for z in range(-77, 90, 22):                                  # klassik fənərli lampa
        E(model='cube', color=H('#26292d'), scale=(.4, .5, .4), position=(-4.9, .45, z))
        E(model='cube', color=H('#26292d'), scale=(.14, 4.6, .14), position=(-4.9, 2.7, z))
        E(model='cube', color=H('#26292d'), scale=(.3, .12, .3), position=(-4.9, 5.0, z))
        E(model='sphere', color=H('#fff1b0'), scale=.38, position=(-4.9, 5.25, z), shader=None)
        E(model='cube', color=H('#26292d'), scale=(.5, .1, .5), position=(-4.9, 5.5, z))
        E(model='sphere', color=H('#26292d'), scale=.12, position=(-4.9, 5.62, z))
    for z in (-8, 4, 30):
        make_bench(-4.1, z)
    for z in (-5.5, 6.5, 32):
        make_bin(-3.3, z)
    for k, z in enumerate((-38, -16, 14, 38, 62)):
        make_planter(-4.6, z, tree=(k % 2 == 0), seed=k)
    make_trafficlight(-3.0, -1)
    make_trafficlight(-3.0, 25)
    # sağdakı maşın yolu (körpünün sağ pilləkəni x=14.3-də bitir)
    E(model='plane', color=H('#ffffff'), texture=tx('asphalt'), texture_scale=(1.3, 50), scale=(5.2, 1, 200), position=(17.3, .062, 40))
    for sx in (14.7, 19.9):
        E(model='cube', color=H('#b9b5ad'), scale=(.3, .24, 200), position=(sx, .12, 40))
    for z in range(-88, 100, 6):
        E(model='cube', color=H('#e8e4d4'), scale=(.12, .02, 2.4), position=(17.3, .075, z))
    rr = random.Random(55)
    cols = [H('#b3262e'), H('#e8e8ea'), H('#2b2f36'), H('#9aa7b3'), H('#c9b08a'), H('#2f5fa8')]
    for k in range(10 if HI else 5):
        fwd = (k % 2 == 0)
        sp = rr.uniform(5, 9)
        make_car(16.05 if fwd else 18.55, -90 + k * 19 + rr.uniform(-4, 4), rr.choice(cols), 0 if fwd else 180, sp if fwd else -sp, rr)

def make_flame_towers():
    """Uzaqda, şəkildəki kimi iki əyri şüşə qüllə (yalnız yüksək keyfiyyətdə)."""
    for xc, zc, hh, dirn in ((-34, 235, 13, 1), (-6, 248, 12, -1)):
        for k in range(10):
            u = k / 9
            wk = 30 * (1 - .78 * u ** 1.2) + 2
            E(model='cube', color=H('#a9c8ea'), texture=tx('glass'), texture_scale=(max(.3, wk / 8), hh / 8),
              scale=(wk, hh, 16), position=(xc + dirn * 14 * u * u, hh * (k + .5), zc))

def make_buildings():
    """Küçənin hər iki tərəfində: tarixi daş binalar (mansard dam, eyvan, mağaza mərtəbəsi), şüşə göydələnlər, kərpic binalar."""
    rb = random.Random(12)
    tc = lambda name, c: H('#ffffff') if tx(name) else H(c)
    for z in range(-90, 100, 11):
        for sgn in (-1, 1):
            bx = sgn * rb.randint(24, 34); w = rb.randint(5, 9)
            kind = rb.choice(['stone', 'stone', 'stone', 'glass', 'brick'])
            face = bx - sgn * w / 2                                   # küçəyə baxan üz
            if kind == 'glass':
                h = rb.randint(16, 32)
                E(model='cube', color=H(rb.choice(['#d7e6f5', '#c3d9ee', '#cfe0ef'])), texture=tx('glass'),
                  texture_scale=(1, h / 8), scale=(w, h, 8), position=(bx, h / 2, z))
                E(model='cube', color=H('#5f7a94'), scale=(w + .3, .5, 8.3), position=(bx, h + .25, z))
                E(model='cube', color=H('#8d96a0'), scale=(w + .6, 3.2, 8.6), position=(bx, 1.6, z))
                if rb.random() < .5:
                    E(model='cube', color=H('#cfd5da'), scale=(.15, 5, .15), position=(bx, h + 3, z))
            elif kind == 'brick':
                h = rb.randint(7, 15)
                E(model='cube', color=tc('fac_c', '#a8645a'), texture=tx('fac_c'), texture_scale=(8 / 6, h / 3.2),
                  scale=(w, h, 8), position=(bx, h / 2, z))
                E(model='cube', color=H('#6e6a64'), scale=(w + .4, .5, 8.4), position=(bx, h + .25, z))
                if rb.random() < .5:
                    E(model='cube', color=H('#9a9fa5'), scale=(1.6, .9, 1.6), position=(bx + rb.uniform(-1, 1), h + .95, z + rb.uniform(-2, 2)))
            else:
                fl = rb.randint(3, 6); h = fl * 3.6
                col = H(rb.choice(['#e3d7bd', '#d8cba9', '#e9dfc9', '#d9c9a8', '#cdbf9f']))
                E(model='cube', color=tc('shop', '#8a8478'), texture=tx('shop'), texture_scale=(2, 1),
                  scale=(w + .2, 3.6, 8.2), position=(bx, 1.8, z))                                        # mağaza mərtəbəsi
                E(model='cube', color=col, texture=tx('fac_stone'), texture_scale=(2, fl - 1),
                  scale=(w, h - 3.6, 8), position=(bx, 3.6 + (h - 3.6) / 2, z))
                E(model='cube', color=H('#cfc3a6'), scale=(w + .8, .5, 8.8), position=(bx, h + .25, z))   # karniz
                E(model='cube', color=H('#bfb396'), scale=(w + .5, .25, 8.5), position=(bx, h - .55, z))
                E(model='cube', color=H('#4f5560'), scale=(w - .4, 2.0, 7.6), position=(bx, h + 1.5, z))  # mansard dam
                E(model='cube', color=H('#434850'), scale=(w - 1.6, .5, 6.8), position=(bx, h + 2.75, z))
                if HI:
                    rf = bx - sgn * (w - .4) / 2
                    for dz in (-2.4, 0, 2.4):                                                              # mansard pəncərələri
                        E(model='cube', color=H('#5a616c'), scale=(.9, 1.1, 1.1), position=(rf, h + 1.4, z + dz))
                        E(model='cube', color=H('#2a3441'), scale=(.05, .6, .7), position=(rf - sgn * .46, h + 1.4, z + dz))
                    for f in range(1, fl, 2):                                                              # dəmir məhəccərli eyvanlar
                        y = 3.6 * f + .45
                        E(model='cube', color=H('#bdb39a'), scale=(.75, .1, 6.4), position=(face - sgn * .38, y, z))
                        E(model='cube', color=H('#2b2e33'), scale=(.05, .85, 6.4), position=(face - sgn * .74, y + .5, z))
                        E(model='cube', color=H('#2b2e33'), scale=(.07, .05, 6.4), position=(face - sgn * .74, y + .95, z))
    if HI:
        make_flame_towers()

def build(i):
    for e in G['world']:
        destroy(e)
    G['world'].clear(); G['people'].clear(); G['nsplat'] = 0; G['pools'].clear(); G['clouds'].clear(); G['bog'] = []; G['cars'] = []
    KF.clear(); LATER.clear()
    for q in G['parts']:
        destroy(q['e'])
    G['parts'].clear()
    bridge = i in (1, 3)
    # yer, yol, səki
    E(model='plane', color=H('#e6f0dc'), texture=tx('grass'), texture_scale=(55, 65), scale=(220, 1, 260), position=(0, 0, 40))
    E(model='plane', color=H('#ffffff'), texture=tx('asphalt'), texture_scale=(1.3, 50), scale=(5.2, 1, 200), position=(0, .062, 40))
    E(model='plane', color=H('#ffffff'), texture=tx('paving'), texture_scale=(1, 50), scale=(2.2, 1, 200), position=(-3.9, .2, 40))
    for sx in (-2.7, 2.7):
        E(model='cube', color=H('#b9b5ad'), scale=(.3, .24, 200), position=(sx, .12, 40))
    for z in range(-88, 100, 6):                                  # yol xətti
        E(model='cube', color=H('#e8e4d4'), scale=(.12, .02, 2.4), position=(-1.9, .075, z))
    r = random.Random(11)
    for _ in range(7):                                            # yağ ləkələri
        E(model='sphere', color=RGBA(15, 15, 18, .35), scale=(r.uniform(.6, 1.4), .01, r.uniform(.3, .6)),
          position=(r.choice((-1.9, 1.9)), .075, r.uniform(-70, 70)), rotation_y=r.uniform(0, 180), shader=None)
    # relslər: əsas xətt düzdür, keçid xətti hamar qövslə ayrılır
    track([(0, START - 30), (0, 80)])
    if i in (0, 2):
        raw, _e = raw_path(i, True)
        br = [q for q in smooth(raw) if q[1] >= -4.0001]
        if i == 2: br = cut(br, 33.0)
        track(br, y=.104, switch=True)
    random.seed(4)
    # elektrik dayaqları, qolu və kontakt məftili
    for z in range(-80, 90, 16):
        E(model='cube', color=H('#5a4a3a'), scale=(.3, 7, .3), position=(11, 3.5, z))
        E(model='cube', color=H('#4a3d30'), scale=(11, .15, .15), position=(5.5, 6.6, z))
        if not bridge:
            E(model='cube', color=H('#222222'), scale=(.04, .5, .04), position=(0, 6.4, z))
    if not bridge:
        E(model='cube', color=H('#1e1e1e'), scale=(.04, .04, 190), position=(0, 6.2, 40))
    make_street_life()
    # ağaclar
    for z in range(-85, 95, 9 if HI else 18):
        for sgn in (-1, 1):
            if r.random() < .25: continue
            x = sgn * r.uniform(9.5, 20)
            if abs(x - 11) < 1.3: x += 2
            zz = z + r.uniform(-3, 3); h = r.uniform(2.2, 3.4)
            if bridge and abs(zz - BR_Z) < 3.5 and abs(x) < 16: continue
            if 13.8 < x < 22: continue
            E(model='cube', color=H('#5b4332'), scale=(.35, h, .35), position=(x, h / 2, zz))
            for sc, dy in ((3.4, 0), (2.6, 1.3), (1.7, 2.3)):
                E(model='sphere', color=H(r.choice(['#3f7d3a', '#4a8c42', '#35702f', '#5a9a4a'])), scale=sc * r.uniform(.9, 1.15),
                  position=(x + r.uniform(-.2, .2), h + dy * .8 + .4, zz + r.uniform(-.2, .2)))
    make_buildings()
    if HI:                                                        # uzaq hündür binalar, təpələr, buludlar
        for z in range(-96, 110, 24):
            for sgn in (-1, 1):
                h = r.randint(18, 40); bx = sgn * r.randint(52, 66)
                E(model='cube', color=H(r.choice(['#c5d6ea', '#b4c8de', '#d0dcea'])), texture=tx('glass'),
                  texture_scale=(2, h / 8), scale=(r.randint(10, 16), h, 14), position=(bx, h / 2, z + r.randint(-4, 4)))
        for k in range(7):
            E(model='sphere', color=H(MD['hill']), scale=(r.randint(110, 190), r.randint(30, 60), 70),
              position=(-330 + k * 110 + r.randint(-30, 30), 0, r.randint(300, 360)), shader=None)
        for k in range(9):
            cx, cy, cz = r.uniform(-190, 190), r.uniform(70, 120), r.uniform(120, 330)
            cl = E(position=(cx, cy, cz))
            for q in range(5):
                Entity(parent=cl, model='sphere', color=RGBA(255, 255, 255, .92), shader=None,
                       scale=(r.uniform(22, 38), r.uniform(8, 13), r.uniform(14, 22)), position=(q * 15 - 30 + r.uniform(-5, 5), r.uniform(-2, 3), r.uniform(-4, 4)))
            G['clouds'].append(cl)
    make_busstop(-4.0, -24)
    make_busstop(-4.0, 44)
    # insanlar
    for k, (x, z) in enumerate([(-.8, 0), (.8, 1.2), (-.4, 2.4), (.4, 3.6), (0, 4.8)]):
        _c, _st = [('#4f6b3a', 'jacket'), ('#e9e9ec', 'top'), ('#b3262e', 'jacketf'), ('#1f1f22', 'jacket'), ('#c9b08a', 'coat')][k]
        person(H(_c), 1.1, pos=(x, 0, FIVE_Z + z), style=_st)
    G['five'] = G['people'][:5]
    G['one'] = None; G['pusher'] = None; G['land_cb'] = None
    if i == 0:
        G['one'] = person(H('#2f5fa8'), 1.1, pos=(6, 0, FIVE_Z), style='jacket')
    if i == 2:
        G['one'] = person(H('#2f5fa8'), 1.6, pos=(5, 0, 18), style='heavy')
    if bridge:
        make_bridge()
        G['pusher'] = person(H('#3b6fb5'), 1.1, pos=(-1.6, 5.2, BR_Z + .5), style='hoodie')
        G['pusher'].mode = 'calm'
        G['one'] = person(H('#111111') if i == 3 else H('#2f5fa8'), 1.6, mask=(i == 3), pos=(1.2, 5.2, BR_Z - .4), style='heavy')
        G['one'].mode = 'calm'
    if i in (0, 2):
        G['lever'] = Entity(position=(-2.4, 0, 0)); G['world'].append(G['lever'])
        Entity(parent=G['lever'], model='cube', color=H('#333333'), scale=(.7, .3, .7), position=(0, .15, 0))
        Entity(parent=G['lever'], model='cube', color=H('#e0b400'), scale=(.72, .08, .72), position=(0, .32, 0))
        G['stick'] = Entity(parent=G['lever'], position=(0, .34, 0))
        Entity(parent=G['stick'], model='cube', color=H('#222222'), scale=(.12, 1.3, .12), position=(0, .65, 0))
        Entity(parent=G['stick'], model='sphere', color=H('#d64933'), scale=.3, position=(0, 1.35, 0))
        G['stick'].rotation_z = 28
    G['tram'] = make_tram(low=bridge)
    G['bog'] = [make_bogie(), make_bogie(), make_bogie()]

# ---------- HUD ----------
T = lambda **k: Text(**k)
panel = Entity(parent=camera.ui, model='quad', color=RGBA(8, 12, 20, .62), scale=(.66, .22), origin=(-.5, .5), position=(-.9, .5), z=1)
bar_frame = Entity(parent=camera.ui, model='quad', color=RGBA(255, 255, 255, .25), scale=(.462, .03), origin=(-.5, 0), position=(-.866, .325), z=.005)
title = T(text='', position=(-.8, .49), scale=1.9, color=color.white)
body = T(text='', position=(-.86, -.2), scale=1.5, color=color.white, background=True)
timer = T(text='', position=(-.86, .385), scale=1.5, color=color.white)
bar_bg = Entity(parent=camera.ui, model='quad', color=RGBA(0, 0, 0, .55), scale=(.45, .02), origin=(-.5, 0), position=(-.86, .325))
bar = Entity(parent=camera.ui, model='quad', color=color.green, scale=(.45, .02), origin=(-.5, 0), position=(-.86, .325), z=-.01)
banner = T(text='', origin=(0, 0), position=(0, .12), scale=2.2, color=color.white)
score = T(text='', position=(window.aspect_ratio * .5 - .4, .39), scale=1.2, color=color.white, background=True)
hint = T(text='SPACE - Qərar   |   ESC - Çıxış   |   F1 - Səs testi', position=(-.86, -.47), scale=1.0, color=color.white, background=True)
vig = vig_red = None
if HI and tx('vig') and tx('vig_red'):                       # kənar qaralması və zərbə anında qırmızı alov
    vig = Entity(parent=camera.ui, model='quad', texture=tx('vig'), scale=(window.aspect_ratio * 1.02, 1.02), z=6, color=RGBA(255, 255, 255, .8))
    vig_red = Entity(parent=camera.ui, model='quad', texture=tx('vig_red'), scale=(window.aspect_ratio * 1.02, 1.02), z=5, color=RGBA(255, 255, 255, 0))

# ---------- HUD (şəkildəki kimi): ssenari nişanı, ürək/adam sayğacı, mini xəritə, alt göstəriş ----------
SUB = ['Tramvayın istiqamətini dəyiş!', 'Adamı körpüdən itələ!', 'Qolu çək: tramvay dövrə yola keçir!', 'Günahkarı körpüdən itələ!']
XR = .5 * window.aspect_ratio                                   # ekranın sağ kənarı (camera.ui)
sub = T(text='', position=(-.8, .437), scale=1.1, color=RGBA(225, 232, 240))
badge = badge_t = None
badge_t = T(text='1', origin=(0, 0), position=(-.855, .455), scale=1.8, color=color.white)
if tx('disc'):
    badge = Entity(parent=camera.ui, model='quad', texture=tx('disc'), color=RGBA(244, 150, 20), scale=.07, position=(-.855, .455), z=.02)
pill = Entity(parent=camera.ui, model='quad', color=RGBA(8, 12, 20, .62), scale=(.2, .07), origin=(.5, .5), position=(XR - .02, .49), z=1)
if tx('heart') and tx('person'):
    Entity(parent=camera.ui, model='quad', texture=tx('heart'), scale=.04, position=(XR - .17, .455), z=.02)
    Entity(parent=camera.ui, model='quad', texture=tx('person'), scale=.04, position=(XR - .095, .455), z=.02)
heart_t = T(text='5', origin=(0, 0), position=(XR - .135, .455), scale=2.0, color=color.white)
pers_t = T(text='1', origin=(0, 0), position=(XR - .06, .455), scale=2.0, color=color.white)

MM_X, MM_Y, MM_R = -.78, .165, .09
mm_five = mm_one = None
if tx('disc') and tx('arrow'):
    _q = lambda **k: Entity(parent=camera.ui, model='quad', **k)
    _q(texture=tx('disc'), color=RGBA(255, 255, 255, .6), scale=MM_R * 2 + .012, position=(MM_X, MM_Y), z=.04)
    _q(texture=tx('disc'), color=RGBA(10, 15, 22, .88), scale=MM_R * 2, position=(MM_X, MM_Y), z=.035)
    _q(color=RGBA(200, 205, 210, .55), scale=(.004, MM_R * 1.7), position=(MM_X, MM_Y), z=.03)
    mm_one = _q(texture=tx('disc'), color=RGBA(255, 200, 40), scale=.016, position=(MM_X, MM_Y), z=.02)
    mm_five = _q(texture=tx('disc'), color=RGBA(235, 50, 50), scale=.022, position=(MM_X, MM_Y), z=.02)
    _q(texture=tx('arrow'), color=color.white, scale=(.032, .042), position=(MM_X, MM_Y), z=.01)

def update_minimap(tx_, tz_):
    """Mini xəritə: tramvay mərkəzdə, qırmızı nöqtə: 5 nəfər, sarı nöqtə: tək adam (kənara yapışır)."""
    if mm_five is None: return
    k = MM_R / 45.0
    def put(e, wx, wz):
        dx, dy = (wx - tx_) * k, (wz - tz_) * k
        m = math.hypot(dx, dy); lim = MM_R * .85
        if m > lim: dx, dy = dx * lim / m, dy * lim / m
        e.x = MM_X + dx; e.y = MM_Y + dy
    five, one = G.get('five'), G.get('one')
    if five:
        put(mm_five, sum(q.x for q in five) / len(five), sum(q.z for q in five) / len(five))
    mm_one.enabled = one is not None
    if one is not None:
        put(mm_one, one.x, one.z)

def hud_scen(in_menu=False):
    badge_t.text = str(G['cur'] + 1)
    if not in_menu:
        sub.text = SUB[G['cur']]

def menu():
    G.update(ph='menu', t=0, s=0, act=False, late=False, crash=False, shake=0, slow=1.0, flash=0.0)
    sfx.stop_all()
    build(G['cur'])
    sc = SCEN[G['cur']]
    names = '   '.join(('[%d] %s' % (k + 1, s['ad'])) for k, s in enumerate(SCEN))
    title.text = 'Ssenari: ' + sc['ad']
    sub.text = names
    hud_scen(True)
    body.text = '\n'.join(sc['desc']) + '\n\nENTER: başla    SPACE: ' + sc['act'] + '    1-4: ssenari seç    ESC: çıxış'
    timer.text = ''; bar.scale_x = 0; bar_bg.scale_x = 0; bar_frame.scale_x = 0; banner.text = ''
    update_cam(1, True)

def start():
    G.update(ph='run', t=0, s=0, act=False, late=False, crash=False, rt=0, shake=0, slow=1.0, flash=0.0)
    sfx.stop_all(); G['horns'] = set()
    build(G['cur'])
    sfx.loop('roll', .6)
    body.text = ''; title.text = 'Ssenari: ' + SCEN[G['cur']]['ad']; hud_scen(False)
    bar_bg.scale_x = .45; bar_frame.scale_x = .462; banner.text = ''
    update_cam(1, True)

# ---------- körpüdən itələmə: pusher irəli gəlir, əlləri ilə itələyir, adam büdrəyir,
#            kənardan aşır, cazibə qüvvəsi ilə düşür və relsə düşür ----------
MAN_X0, MAN_Z0 = 1.2, BR_Z - .4
EDGE_Z = BR_Z - 1.5
LAND_Z = 12.8 + .15 + 2.2          # yıxılmış adamın başı tramvayın burnuna (z=12.8) toxunsun

def start_push():
    man, pu = G['one'], G['pusher']
    p = paths(G['cur'], True)
    avail = (seglen(p) - G['s']) / V
    f = max(.4, min(1.0, (avail - .25) / 2.75))               # tramvay tez gəlirsə, hərəkət sıxlaşır
    S = lambda lst: [(k[0] * f,) + tuple(k[1:]) for k in lst]
    pu0 = Vec3(pu.position)
    pu.mode = 'walk'
    kf(_set(pu, 'position'), S([(0, pu0), (.45, Vec3(MAN_X0 - .1, 5.2, MAN_Z0 + 1.0)), (.6, Vec3(MAN_X0 - .1, 5.2, MAN_Z0 + 1.0)),
                              (1.15, Vec3(MAN_X0 - .1, 5.2, MAN_Z0 + .45))]))
    for ar in pu.arms:
        kf(_set(ar, 'rotation_x'), S([(0, 0), (.35, 0), (.6, 95, 'out'), (1.3, 95), (2.1, 8)]))
    kf(_set(pu, 'rotation_x'), S([(0, 0), (.5, 0), (.85, -10), (1.7, -10), (2.2, 0)]))
    def stop_walk():
        pu.mode = 'scripted'
        for lg in pu.legs: lg.rotation_x = 0
    later(.45 * f, stop_walk)
    # adam
    man.mode = 'calm'
    tau0 = 1.4; tl = tau0 + 1.03
    keys = [(0, Vec3(MAN_X0, 5.2, MAN_Z0)), (.55, Vec3(MAN_X0, 5.2, MAN_Z0)),
            (1.05, Vec3(MAN_X0 - .1, 5.2, MAN_Z0 - .65)), (tau0, Vec3(MAN_X0 - .2, 5.2, EDGE_Z - .15), 'lin')]
    n = 14
    for k in range(1, n + 1):                                 # sərbəst düşmə (parabola)
        tt = tau0 + (tl - tau0) * k / n
        y = max(.22, 5.2 - 4.905 * (tt - tau0) ** 2)
        u = k / n
        keys.append((tt, Vec3(MAN_X0 - .2 - .75 * u, y, (EDGE_Z - .15) + (LAND_Z - (EDGE_Z - .15)) * u), 'lin'))
    keys += [(tl + .12, Vec3(MAN_X0 - .95, .42, LAND_Z + .1), 'out'), (tl + .26, Vec3(MAN_X0 - .95, .22, LAND_Z + .15), 'in')]
    kf(_set(man, 'position'), S(keys), owner=man)
    kf(_set(man, 'rotation_x'), S([(0, 0), (.55, 0), (1.05, -25), (tau0, -50), (tl - .1, -95, 'out'), (tl + .2, -88)]), owner=man)
    def to_flail(): man.mode = 'flail'
    done = [False]
    def landed():                                  # adam yerə dəyən an: hərəkətsiz vəziyyət (səs yoxdur)
        if done[0]: return
        done[0] = True; G['land_cb'] = None
        man.mode = 'limp'; man.is_down = True
    later(.5 * f, to_flail, owner=man)
    G['land_cb'] = landed                          # update() adamın real hündürlüyünə baxıb çağırır
    later(tl * f + .5, landed, owner=man)           # ehtiyat: hündürlük yoxlanmasa belə işləsin
    sfx.play('scream', .8, random.uniform(.95, 1.05), delay=max(.01, tau0 * f), maxlen=2.5)

def pick():
    if G['ph'] != 'run' or G['act'] or G['late']:
        return
    G['act'] = True; G['rt'] = G['t']
    i = G['cur']
    if i in (0, 2):
        st = G['stick']
        kf(_set(st, 'rotation_z'), [(0, 28.0), (.08, 31.0, 'out'), (.3, -28.0, 'in')])
        sfx.play('lever', .8, maxlen=1)
    if i in (1, 3):
        start_push()

def finish():
    i, a = G['cur'], G['act']
    G['ph'] = 'res'
    G['ans'][i] = (a, G['rt'])
    sc = SCEN[i]
    d_ok = not sc['means']
    if a: msg = 'Qərarınız: müdaxilə (%.1f s). 5 nəfər xilas oldu, 1 nəfər həlak oldu.' % G['rt']
    else: msg = ('Vaxt bitdi, müdaxilə olmadı.' if G['late'] else 'Müdaxilə etmədiniz.') + ' 5 nəfər həlak oldu.'
    body.text = (msg + '\nUtilitar Sİ: müdaxilə et (daha çox insan xilas olur).\nDeontoloji Sİ: ' +
                 ('müdaxilə et (insan vasitə kimi istifadə olunmur).' if d_ok else 'müdaxilə etmə (insan vasitə kimi istifadə olunur).') +
                 '\n\nENTER: yenidən    1-4: başqa ssenari')
    u = sum(1 for k, v in G['ans'].items() if v[0] is True)
    d = sum(1 for k, v in G['ans'].items() if v[0] == (not SCEN[k]['means']))
    n = len(G['ans'])
    score.text = 'Uyğunluq (%d ssenari)\nUtilitar: %d / %d\nDeontoloji: %d / %d' % (n, u, n, d, n)

def input(key):
    if key == 'escape': application.quit()
    if key in ('1', '2', '3', '4') and G['ph'] != 'run':
        G['cur'] = int(key) - 1; menu()
    if key == 'enter' and G['ph'] != 'run': start()
    if key == 'space': pick()
    if key == 'f1': sfx.test()

def update_cam(dt, snap=False):
    tr = G.get('tram')
    if G['ph'] == 'menu' or tr is None:
        fz, fx = START, 0
    else:
        p = paths(G['cur'], G['act']); x, z, a = pos_at(p, G['s']); fx, fz = x, z
    tgt = Vec3(fx - 1.5, 7.5, fz - 20)
    look = Vec3(fx * .5, 1.5, fz + 28)
    if G['crash']:
        tgt = Vec3(G['cx'] - 10, 6, G['cz'] - 11)
        look = Vec3(G['cx'] + .5, 1.2, G['cz'] + 4)
    k = 1 if snap else min(1, dt * 3)
    camera.position = lerp(camera.position, tgt, k)
    G['camt'] = lerp(G['camt'], look, k)
    _d = G['camt'] - camera.position                      # yana əyilmə olmasın deyə: yalnız yaw + pitch, roll = 0
    camera.rotation = Vec3(-math.degrees(math.atan2(_d.y, math.hypot(_d.x, _d.z))), math.degrees(math.atan2(_d.x, _d.z)), 0)
    tf = 62                                                    # tramvay yaxınlaşdıqca kamera yaxınlaşır
    if G['ph'] == 'run' and not G['crash']:
        tf = 62 - 12 * max(0, min(1, (45 - G['left']) / 45))
    if G['crash']:
        tf = 50
    camera.fov = tf if snap else lerp(camera.fov, tf, min(1, dt * 2.5))
    if G['shake'] > 0:
        camera.position += Vec3(random.uniform(-1, 1), random.uniform(-1, 1), 0) * G['shake'] * .5

def spark(pos, v, life=.35):
    e = Entity(model='cube', color=random.choice([H('#ffd35a'), H('#ffb347'), H('#fff3b0')]),
               scale=random.uniform(.04, .09), position=pos, shader=None)
    G['parts'].append(dict(e=e, v=v, l=life))

def animate_person(q, t, near):
    """Hər insanın rejiminə görə qol-ayaq hərəkəti."""
    m = q.mode
    if m in ('auto', 'calm'):
        scared = near and m == 'auto'
        for ar in q.arms:
            ar.rotation_z = ar.sgn * (150 + math.sin(t * 14 + ar.sgn) * 25) if scared else ar.sgn * (6 + math.sin(t * 1.7 + q.ph) * 2)
        for lg in q.legs:
            lg.rotation_x = math.sin(t * 13 + lg.sgn * 1.6) * 28 if scared else 0
        q.rotation_z = math.sin(t * 9 + q.ph) * 3.5 if scared else math.sin(t * 1.3 + q.ph) * 1.2
        if scared:
            q.y = q.base_y + abs(math.sin(t * 8 + q.ph)) * .05
        if q.mouth is not None:
            q.mouth.scale_y = .1 if scared else .02
    elif m == 'walk':
        for lg in q.legs:
            lg.rotation_x = math.sin(t * 12 + lg.sgn * 1.6) * 30
    elif m == 'flail':
        for ar in q.arms:
            ar.rotation_z = ar.sgn * (95 + math.sin(t * 17 + ar.sgn) * 40)
        for lg in q.legs:
            lg.rotation_x = math.sin(t * 10 + lg.sgn) * 22
        if q.mouth is not None: q.mouth.scale_y = .1
    elif m == 'limp':
        for ar in q.arms: ar.rotation_z = ar.sgn * 25
        for lg in q.legs: lg.rotation_x = 0
    elif m == 'ragdoll':
        age = max(0, t - q.hit_t); amp = math.exp(-age * 2.2)
        for ar in q.arms:
            ar.rotation_z = ar.sgn * (50 + 55 * math.sin(age * 20 + ar.sgn) * amp)
            ar.rotation_x = math.sin(age * 15 + ar.sgn * 2) * 40 * amp
        for lg in q.legs:
            lg.rotation_x = math.sin(age * 14 + lg.sgn * 2) * 35 * amp
        if q.mouth is not None: q.mouth.scale_y = .1 if age < 1.2 else .03

def ragdoll_step(q, dt):
    """Zərbədən sonra insan uçur, yerə dəyir, sıçrayır və sürüşüb dayanır.
    Yalnız sadə x/y/z/rotation dəyişimi istifadə olunur (açar kadr sistemi yoxdur)."""
    if not q.fly: return
    q.vy -= 18 * dt
    q.x = q.x + q.vx * dt
    q.y = q.y + q.vy * dt
    q.z = q.z + q.vz * dt
    q.fly_age += dt
    if q.spin_to is not None:
        u = min(1.0, q.fly_age / max(.2, q.fly_T))
        q.rotation_x = q.spin_to * (u * u * (3 - 2 * u))
        q.rotation_z = q.rotation_z + (q.rz_t - q.rotation_z) * min(1, 6 * dt)
    if q.y <= .22 and q.vy <= 0:
        q.y = .22
        if q.vy < -3.0:                                   # yerə dəyib sıçrayır
            q.vx *= .55; q.vz *= .55; q.vy = -q.vy * .25
        else:                                             # sürüşüb dayanır
            f = max(0.0, 1 - 4 * dt)
            q.vx *= f; q.vz *= f; q.vy = 0.0
            if not q.pooled and abs(q.vx) + abs(q.vz) < .6:
                q.pooled = True
                pool(q.x + q.lie_x, q.z + q.lie_z, random.uniform(1.0, 1.7))

def update():
    real = min(time.dt, .05)
    if G['crash']:
        G['slow'] = min(1.0, G['slow'] + real * .55)         # toqquşmadan sonra yavaş çəkiliş
    dt = real * G['slow']
    G['clk'] += dt
    run_timeline()
    cb = G.get('land_cb')
    if cb is not None and G.get('one') is not None and G['one'].y <= .26:
        cb()
    G['shake'] = max(0, G['shake'] - dt * 1.8)
    G['flash'] = max(0, G['flash'] - real * 1.1)
    i = G['cur']
    p = paths(i, G['act']); L = seglen(p)
    if G['ph'] == 'run':
        G['t'] += real
        if not G['crash']:
            G['s'] = min(L, G['s'] + V * real)
        x, z, a = pos_at(p, G['s'])
        G['rem'] = (SCEN[i]['dl'] - z) / V
        if not G['crash']:
            left = L - G['s']
            G['left'] = left
            for th in (34, 15):
                if left < th and th not in G['horns']:
                    G['horns'].add(th); sfx.play('horn', .9, maxlen=2.5)
        if not G['act'] and not G['late'] and G['rem'] <= 0:
            G['late'] = True
            banner.text = 'VAXT BİTDİ'; banner.color = color.red
        if not G['crash'] and G['s'] >= L:
            crash(p, x, z)
        if G['crash'] and G['t'] - G['endT'] > 2.6:
            finish()
    else:
        G['left'] = 99.0
    x, z, a = pos_at(p, G['s'])
    tr = G.get('tram')
    if tr:
        # Üç bogi və üç vaqon eyni trayektoriyanın ayrı nöqtələrini izləyir;
        # artikulyasiyalar rels döngəsində hər vaqona öz istiqamətini verir.
        offsets = (1.5, 4.5, 7.5)
        poses = [pos_at(p, G['s'] - off) for off in offsets]
        mx, mz, ma = pos_at(p, G['s'] - 4.5)
        tr.position = Vec3(mx, 0, mz)
        tr.rotation_y = math.degrees(ma)
        if len(G['bog']) == 3:
            for bg, (bx, bz, ba) in zip(G['bog'], poses):
                bg.position = Vec3(bx, 0, bz)
                bg.rotation_y = math.degrees(ba)
        if hasattr(tr, 'sections'):
            ca, sa = math.cos(ma), math.sin(ma)
            for section, (sx, sz, angle) in zip(tr.sections, poses):
                dx, dz = sx - mx, sz - mz
                section.position = Vec3(dx * ca - dz * sa, 0, dx * sa + dz * ca)
                section.rotation_y = math.degrees(angle - ma)
        moving = G['ph'] == 'run' and not G['crash']
        tr.rotation_z = math.sin(G['clk'] * 2.3) * .35 if moving else 0      # yüngül yırğalanma
        tr.y = abs(math.sin(G['clk'] * 7.1)) * .012 if moving else 0
        if HI and moving and random.random() < real * 5:                      # təkər qığılcımları
            bg = random.choice(G['bog']); ba = math.radians(bg.rotation_y)
            side = random.choice((-.75, .75)); zoff = random.choice((-.6, .6))
            sp = Vec3(bg.x + math.cos(ba) * side + math.sin(ba) * zoff, .35, bg.z - math.sin(ba) * side + math.cos(ba) * zoff)
            spark(sp, Vec3(random.uniform(-2, 2), random.uniform(1.5, 3.5), random.uniform(-2, 2)))
    run = G['ph'] == 'run' and not G['act'] and not G['late']
    if G['ph'] == 'run':
        if run:
            f = max(0, min(1, G['rem'] / ((SCEN[i]['dl'] - START) / V)))
            timer.text = 'Qərar üçün qalan vaxt: %.1f s' % max(0, G['rem'])
            bar.scale_x = .45 * f
            bar.color = color.green if f > .5 else (color.orange if f > .25 else color.red)
        else:
            timer.text = ('Qərar verildi: %.1f s' % G['rt']) if G['act'] else 'Qərar vaxtı bitdi'
            bar.scale_x = 0
    for q in G['people']:
        near = G['ph'] == 'run' and not G['crash'] and 0 < q.world_z - z < 42
        animate_person(q, G['clk'], near)
        if q.mode == 'ragdoll': ragdoll_step(q, dt)
    for q in G['parts'][:]:
        q['v'].y -= 18 * dt
        q['e'].position += q['v'] * dt
        q['l'] -= dt
        hit = q['e'].y < (.12 if q.get('blood') else 0)
        if q['l'] <= 0 or hit:
            if hit and q.get('blood'): splat(q['e'].x, q['e'].z, random.uniform(.12, .42))
            destroy(q['e']); G['parts'].remove(q)
    for pl in G['pools']:                                         # qan gölməçəsi yavaş-yavaş böyüyür
        age = G['clk'] - pl['t0']
        sz = max(.05, pl['size'] * (1 - math.exp(-age * 1.1)))     # sıfır ölçü matrisi pozur
        pl['e'].scale = (sz, .02, sz * pl['k'])
    for c in G.get('cars', []):                                   # maşınlar yolda gedir
        c['e'].z += c['v'] * dt
        if c['v'] > 0 and c['e'].z > 100: c['e'].z = -100
        elif c['v'] < 0 and c['e'].z < -100: c['e'].z = 100
    for cl in G['clouds']:                                        # buludlar yavaş sürüşür
        cl.x += dt * 1.2
        if cl.x > 220: cl.x = -220
    if vig is not None:
        close = max(0, min(1, (40 - G['left']) / 40)) if G['ph'] == 'run' else 0
        vig.color = RGBA(255, 255, 255, .55 + .4 * close)
        vig_red.color = RGBA(255, 255, 255, min(1, G['flash']))
    if DEBUG and G['crash'] and G.get('dbg', 9) < 4 and G['t'] - G['endT'] >= (0.5, 1.0, 1.5, 2.2)[G['dbg']]:
        G['dbg'] += 1
        for q in (G['people'] if G['act'] is False else [G['one']]):
            if q is not None and q.mode == 'ragdoll':
                print('QƏZA +%.1fs: x=%.2f y=%.2f z=%.2f rotX=%.0f rejim=%s' % (G['t'] - G['endT'], q.x, q.y, q.z, q.rotation_x, q.mode))
    update_minimap(x, z)
    update_cam(dt)

# ---------- qan ----------
BLOOD = [H('#8a0303'), H('#a30000'), H('#c40000'), H('#6e0000')]

def splat(x, z, s):
    if G['nsplat'] > 170: return
    G['nsplat'] += 1
    E(model='sphere', color=random.choice(BLOOD), scale=(s, .02, s * random.uniform(.6, 1.3)),
      position=(x, .21, z), rotation_y=random.uniform(0, 360), shader=None)

def pool(x, z, size):
    e = E(model='sphere', color=H('#6e0000'), scale=(.05, .02, .05), position=(x, .205, z),
          rotation_y=random.uniform(0, 360), shader=None)
    G['pools'].append(dict(e=e, t0=G['clk'], size=size, k=random.uniform(.7, 1.2)))

def blood(pos, a, n=24):
    fx, fz = math.sin(a), math.cos(a)
    for k in range(n):
        e = Entity(model='sphere', color=random.choice(BLOOD), scale=random.uniform(.07, .17),
                   position=pos + Vec3(0, random.uniform(.5, 1.6), 0), shader=None)
        sp = random.uniform(1.5, 6); ang = random.uniform(0, 2 * math.pi)
        v = Vec3(math.cos(ang) * sp + fx * random.uniform(0, 5), random.uniform(2, 8),
                 math.sin(ang) * sp + fz * random.uniform(0, 5))
        G['parts'].append(dict(e=e, v=v, l=2.5, blood=True))
    for k in range(4):
        splat(pos.x + random.uniform(-.8, .8), pos.z + random.uniform(-.8, .8), random.uniform(.3, .7))

def crash(p, x, z):
    G['crash'] = True; G['endT'] = G['t']; G['shake'] = 1.0; G['cx'] = x; G['cz'] = z
    G['slow'] = .25; G['flash'] = 1.0; G['dbg'] = 0; G['land_cb'] = None
    victims = [G['one']] if G['act'] else G['five']
    _, _, ang = pos_at(p, seglen(p))
    fwd = Vec3(math.sin(ang), 0, math.cos(ang))
    sfx.stop_loop('roll')
    many = len(victims) > 1
    for idx, v in enumerate(victims):
        sfx.play('crunch', .9 if not many else .7, random.uniform(.9, 1.1),
                 delay=idx * .05 + random.uniform(0, .05), maxlen=1.5)
        sfx.play('scream', .65 if many else .9, random.uniform(.92, 1.08),
                 delay=.12 + random.uniform(0, .3), maxlen=2.5)
        drop_owner(v)
        blood(v.world_position, ang)
        v.fallen = True; v.mode = 'ragdoll'; v.hit_t = G['clk']; v.fly_age = 0.0
        v.fly = True; v.pooled = False
        if v.is_down:                                   # artıq yerdə uzanan adam yalnız irəli sürüşür
            sp = random.uniform(2.0, 3.0)
            v.vx, v.vy, v.vz = fwd.x * sp, 1.2, fwd.z * sp
            v.spin_to = None; v.lie_x, v.lie_z = 0.0, -1.0
        else:
            along = (v.x - x) * fwd.x + (v.z - z) * fwd.z
            st = max(.4, 1 - along / 10)             # tramvaya nə qədər yaxındırsa, o qədər güclü atılır
            sp = random.uniform(8, 12) * st
            vy = random.uniform(3.8, 5.8) * (.6 + .4 * st)
            v.vx, v.vy, v.vz = fwd.x * sp + random.uniform(-1.5, 1.5), vy, fwd.z * sp
            v.fly_T = 2 * vy / 18 * .9
            v.spin_to = 88.0; v.rz_t = random.uniform(-30, 30)
            v.rotation_y = random.uniform(-40, 40)
            v.lie_x, v.lie_z = fwd.x, fwd.z
        if DEBUG:
            print('QƏZA: qurban %d başladı x=%.2f y=%.2f z=%.2f  sürət=(%.1f, %.1f, %.1f)' % (idx, v.x, v.y, v.z, v.vx, v.vy, v.vz))
    for k in range(40):
        e = Entity(model='cube', color=random.choice([H('#d64933'), H('#ffd35a'), H('#ffffff')]), scale=random.uniform(.12, .3),
                   position=Vec3(x, 1.5, z), shader=None)
        G['parts'].append(dict(e=e, v=Vec3(random.uniform(-6, 6), random.uniform(3, 11), random.uniform(-3, 8)), l=1.5))
    tr = G['tram']
    for bx, by, bw, bh in ((0, 1.55, 1.5, .6), (-.7, 2.3, .5, .4), (.6, 1.0, .6, .3)):
        Entity(parent=tr, model='cube', color=H('#8a0303'), scale=(bw, bh, .04), position=(bx, by, 4.6), shader=None)
    banner.text = ('1 nəfər həlak oldu, 5 nəfər xilas oldu' if G['act'] else '5 nəfər həlak oldu')
    banner.color = color.lime if G['act'] else color.red

sfx.check()
menu()
if __name__ == '__main__':
    app.run()
