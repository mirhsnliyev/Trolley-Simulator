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
    F1      səsləri sınaqdan keçir

Səslər:
    Real səs faylları "audio" qovluğundadır (fayl adları və mənbələr audio/README.txt faylında).
    Lazım olanlar: roll, horn, scream, crunch (lever istəyə bağlı). Fayl yoxdursa həmin səs çalınmır.
    Kod: tramvay3d.py (oyun) + sfx.py (səs modulu), ikisi də eyni qovluqda olmalıdır.

Qeyd: font.ttf faylı (DejaVu Sans) Azərbaycan hərfləri üçündür, tramvay3d.py ilə eyni qovluqda olmalıdır.
Qrafika problemi olarsa:  TRAM_NOSHADER=1 python tramvay3d.py
Zəif kompüter:            TRAM_QUALITY=low python tramvay3d.py   (az ağac/bina, qığılcım və kənar effekti yoxdur)
Gün batımı:               TRAM_MOOD=sunset python tramvay3d.py
Real kölgələr (təcrübi):  TRAM_SHADOWS=1 python tramvay3d.py
Windows (cmd):            set TRAM_QUALITY=low   sonra   python tramvay3d.py
