Tramvay testi - 3D simulyator (Python + Ursina)

Quraşdırma:
    python -m venv venv
    source venv/bin/activate        (Windows: venv\Scripts\activate)
    pip install ursina

İşə salma:
    python tramvay3d.py

İdarəetmə:
    1-4     ssenari seç (Qol, Körpü, Dövrə, Günahkar adam)
    ENTER   başla / yenidən
    SPACE   qərar (qolu çək / adamı itələ)
    ESC     çıxış

Səslər:
    Real səs faylları "audio" qovluğundadır (fayl adları və mənbələr audio/README.txt faylında).
    Lazım olanlar: roll, horn, scream, crunch (lever istəyə bağlı). Fayl yoxdursa həmin səs çalınmır.
    Kod: tramvay3d.py (oyun) + sfx.py (səs modulu), ikisi də eyni qovluqda olmalıdır.

Qeyd: font.ttf faylı (DejaVu Sans) Azərbaycan hərfləri üçündür, tramvay3d.py ilə eyni qovluqda olmalıdır.
Qrafika problemi olarsa:  TRAM_NOSHADER=1 python tramvay3d.py
