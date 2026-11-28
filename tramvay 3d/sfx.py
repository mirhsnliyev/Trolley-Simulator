# Səs modulu: "audio" qovluğundakı real səs faylları oxuyur (.wav, .ogg, .mp3).
#
# Hadisə adı = fayl adı. Eyni hadisə üçün bir neçə variant qoya bilərsən, hər dəfə təsadüfi biri seçilir:
#   scream.wav, scream2.wav, scream_3.ogg  ->  hamısı "scream" hadisəsinə aiddir.
# Fayl yoxdursa həmin səs sadəcə çalınmır (oyun işləməyə davam edir).
#
# Hadisələr:  roll (relsdə hərəkət, fasiləsiz təkrarlanır), horn (siqnal), scream (qışqırıq),
#             crunch ("xırç" / sümük çatı), lever (qol)
import os, random, builtins
from ursina import invoke

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio')
EXT = ('.wav', '.ogg', '.mp3')
EVENTS = ('roll', 'horn', 'scream', 'crunch', 'lever')

_cache = {}
_active = []
_loops = {}
_warned = set()

def variants(name):
    if name not in _cache:
        found = []
        if os.path.isdir(DIR):
            for f in sorted(os.listdir(DIR)):
                b, e = os.path.splitext(f)
                if e.lower() in EXT and b.lower().rstrip('0123456789_-') == name:
                    found.append(os.path.join(DIR, f))
        _cache[name] = found
    return _cache[name]

def _fname(path):
    return __import__('panda3d.core', fromlist=['Filename']).Filename.fromOsSpecific(path)

def check():
    """Başlanğıcda səs sistemini və faylları yoxlayıb konsolda yazır."""
    print('--- SƏS DİAQNOSTİKASI ---')
    print('audio qovluğu:', DIR, '(var)' if os.path.isdir(DIR) else '(YOXDUR! bu qovluğu yarat və faylları qoy)')
    try:
        m = builtins.base.sfxManagerList[0]
        print('səs sistemi:', 'işləyir' if m.isValid() else 'İŞLƏMİR (OpenAL qurulmayıb/audio cihazı yoxdur)')
    except Exception as ex:
        print('səs sistemi yoxlanmadı:', ex)
    for n in EVENTS:
        v = variants(n)
        if not v:
            print('  %-7s: fayl TAPILMADI (audio/%s.wav və ya .ogg qoy)' % (n, n)); continue
        for p in v:
            try:
                snd = builtins.base.loader.loadSfx(_fname(p))
                ln = snd.length()
            except Exception as ex:
                ln = 0; print('   ', ex)
            print('  %-7s: %s -> %s' % (n, os.path.basename(p),
                  ('OK, %.1f san.' % ln) if ln > 0 else 'OXUNMADI (formatı .wav və ya .ogg-ə çevir)'))
    print('-------------------------')

def _load(name, vol, rate, loop):
    v = variants(name)
    if not v:
        return None
    try:
        s = builtins.base.loader.loadSfx(_fname(random.choice(v)))
        s.setVolume(vol); s.setPlayRate(rate); s.setLoop(loop); s.play()
    except Exception as ex:
        if name not in _warned:
            _warned.add(name); print('Səs xətası (%s): %s' % (name, ex))
        return None
    global _active
    _active = [x for x in _active if x.status() == 2] + [s]
    return s

def _play_now(name, vol, rate, maxlen):
    s = _load(name, vol, rate, False)
    if s and maxlen:                       # uzun fayl olsa, maxlen saniyədən sonra kəs
        invoke(s.stop, delay=maxlen)

def play(name, vol=1.0, rate=1.0, delay=0, maxlen=None):
    if delay > 0:
        invoke(_play_now, name, vol, rate, maxlen, delay=delay)
    else:
        _play_now(name, vol, rate, maxlen)

def loop(name, vol=1.0, rate=1.0):
    stop_loop(name)
    s = _load(name, vol, rate, True)
    if s: _loops[name] = s

def stop_loop(name):
    s = _loops.pop(name, None)
    if s:
        try: s.stop()
        except Exception: pass

def stop_all():
    global _active
    for s in _active:
        try: s.stop()
        except Exception: pass
    _active = []; _loops.clear()

def test():
    """F1 düyməsi: bütün səsləri ardıcıl çalır."""
    for k, n in enumerate(('horn', 'scream', 'crunch', 'lever')):
        play(n, 1.0, delay=k * 2.5 + .01, maxlen=2.2)
