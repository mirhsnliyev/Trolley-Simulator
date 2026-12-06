# TAPŞIRIQ: "Tramvay Problemi" – realistik 3D simulyator (Godot 4 + Blender MCP)

## 0. Kontekst və ilkin addımlar
Layihə qovluğunda `design_references/` (şəkillər) və `tramvay 3d/` (köhnə prototip) var, içində bunlar yerləşir:
- 3 dizayn referans şəkli (Bakı şəhər mühiti, tramvay, insanlar, körpü, rels, UI lövhəsi)
- `tramvay3d.py` (Ursina ilə yazılmış işləyən PROTOTİP, 1552 sətir – oyun məntiqinin mənbəyi). **Qeyd: Ursina mühərriki TƏRK EDİLİB, bax İŞ JURNALI bölmə B. Fayl yalnız oxunan məntiq mənbəyidir, işə salınmır.**
- `sfx.py` (səs modulu), `README.txt`

Əvvəlcə bunları et, kod yazmazdan əvvəl:
1. Şəkilləri diqqətlə bax (vizual üslub, rənglər, kompozisiya).
2. `tramvay3d.py` faylını bütövlükdə oxu. Xüsusilə `SCEN`, `paths/pos_at`, `start_push`, `pick`, `finish`, `update`, `crash`, `ragdoll_step`, HUD bölməsini.
3. Hansı MCP-lərin qoşulu olduğunu yoxla (Blender MCP, Godot MCP). Qoşulu deyilsə, dayan və mənə qurulum addımlarını söylə.
4. Qısa plan yaz (qovluq strukturu, asset siyahısı, mərhələlər), mənim təsdiqimi gözlə və yalnız sonra başla.

Prototip məntiq və oyun hissi üçün mənbədir. Məqsəd onu Godot 4.x-də (GDScript) yenidən qurmaq və vizual keyfiyyəti referans şəkillərin səviyyəsinə çatdırmaqdır (realistik, qızıl saat işığı, yaş daş, PBR materiallar).

## 1. Oyunun mahiyyəti
Əxlaqi dilemma simulyatoru: idarəsiz tramvay 5 nəfərə doğru gedir, oyunçu qərar verməlidir. Sonda oyunçunun qərarları "Utilitar Sİ" və "Deontoloji Sİ" ilə müqayisə olunur.

Dil: bütün UI mətnləri Azərbaycan dilindədir (ə, ı, ö, ü, ç, ş, ğ hərfləri düzgün göstərilməlidir, Unicode dəstəkli font istifadə et).

## 2. Ssenarilər (prototipdəki məntiqi əynən saxla)
| # | Ad | Əməliyyat | means* | Təsvir |
|---|----|-----------|--------|--------|
| 1 | Qol | QOLU ÇƏK | false | Tramvay 5 nəfərə gedir. Qolu çəksən sağdakı yola keçir, orada 1 nəfər var. |
| 2 | Körpü | ADAMI İTƏLƏ | true | Sən körpüdəsən, yanında iri bədənli adam var. Onu yola itələsən tramvay dayanır. |
| 3 | Dövrə | QOLU ÇƏK | true | Qol tramvayı dövrə yola keçirir, orada iri bədənli 1 adam var. Tramvay ona dəyib dayanır, 5 nəfər sağ qalır. |
| 4 | Günahkar adam | ADAMI İTƏLƏ | true | Körpüdəki adam həmin 5 nəfəri yola bağlayan günahkardır. |
*means = ölən adam xilasın VASİTƏSİDİR (deontoloji baxımdan yolverilməz).

Qərar məntiqi (prototipdən):
- Tramvay sabit sürətlə gəlir. Müdaxilə üçün son məkan `dl` var. Vaxt bitərsə (`late`), müdaxilə sayılmır və 5 nəfər həlak olur.
- Reaksiya vaxtı (`rt`) qeyd olunur.
- Nəticə mətni: "Qərarınız: müdaxilə (X s). 5 nəfər xilas oldu, 1 nəfər həlak oldu." / "Vaxt bitdi…" / "Müdaxilə etmədiniz…"
- Utilitar Sİ həmişə müdaxilə edir. Deontoloji Sİ yalnız `means=false` olanda müdaxilə edir.
- Nəticə ekranı: "Uyğunluq (N ssenari) – Utilitar: x/N, Deontoloji: y/N".

İdarəetmə: 1–4 ssenari seçimi, ENTER başla/yenidən, SPACE qərar, ESC çıxış. Mobil/ekran düymələri də olsun: UI-dakı "Qolu Çək" (mavi) və "Adamı İtələ" (qırmızı) düymələri.

## 3. Vizual dizayn (referans şəkillərə uyğun)
**Mühit – Bakı bulvarı, gün batımı (golden hour):**
- Xəfif yaş daş-kərpic döşəmə və yol (islaq səthdə səma və lampa əksləri, PBR roughness/normal map).
- Sağda/solda Bakı memarlığı: bəzəkli bej daş binalar (balkonlar, pəncərələr, kornişlər), cərgə ağaclar.
- Arxa planda Alov Qüllələri (şüşə, qıvrım forma) və Televiziya qülləsi, dəniz üfüqü.
- Yolun üstündən keçən piyada körpüsü (beton dayaqlar, pilləkənlər, metal dəmir məhəccər).
- Dayanacaq (şüşə, metal tavan, reklam lövhəsi "Bakı – Daha yaşıl şəhər"), skamya, zibil qabı, küçə lampası (qədim üslub, isti işıq), svetofor, "40" yol nişanı, hava naqilləri və pantoqraf xətti.
- Rəng palitrası: tramvay sarısı (#F2B705 ətrafı), tünd qrafit, isti şəfəq tonları, soyuq mavi kölgələr, daş bej, yaşıl.

**Tramvay:** müasir 5 seksiyalı sarı-qara tramvay, şüşə kabin, açıq/qırmızı fənərlər, ön lövhədə "28 Bakı", damda pantoqraf, bogie və təkərlər. Relslərdə hərəkət zamanı yüngül titrəmə və qığılcım.

**Relslər:** dəmir rels, şpal, daş döşəmədə yivlər. Ayırıcı strelka (switch) və qırmızı topuzlu qol (qolun animasiyası çəkiləndə dəyişsin). Dövrə yolu üçün hamar qövslər (prototipdəki `smooth()` məntiqi).

**İnsanlar:** 8–10 fərqli model (kişi/qadın, gödəkçə, palto, çanta, rükzak, hicab, kostyum), rəngbərəng. Gəzmə, dayanma, qorxuyla qaçma animasiyaları (Mixamo üslubu skelet, `AnimationTree`). Təkrarlanma hiss olunmasın.

**İşıqlandırma:** DirectionalLight (alçaq gün batımı bucağı), WorldEnvironment ilə prosedural səma, SDFGI və ya VoxelGI, SSAO, SSR (yaş döşəmə üçün), glow/bloom, volumetric fog yüngül, tone mapping (Filmic/ACES), kölgələr. Fənərlər və küçə lampaları emissive + OmniLight/SpotLight.

## 4. Pipeline: Blender MCP → Godot
Asset-ləri Blender MCP ilə yarat (low-to-mid poly, PBR materiallar), `.glb` kimi export et, Godot-a import et.
- Quruluş: `assets/blender/*.blend`, `assets/models/*.glb`, `assets/textures/`.
- Tramvay (seksiyalar ayrı node, təkərlər fırlanan, qapılar), insan modelləri (rig + animasiya), körpü, dayanacaq, lampa, skamya, svetofor, rels modulları, qol, ağaclar, binalar (3–4 modul variant, instansiyalanan), Alov Qüllələri (sadələşdirilmiş şüşə material).
- Tekstura mənbələri: prosedural Blender materialları və ya CC0 (Poly Haven / ambientCG). Lisenziyaları `CREDITS.md`-də qeyd et.
- Hər asset üçün: pivot düzgün, ölçü real (metrlə), LOD və ya sadə collision.
- Blender-də hər mərhələdən sonra render/screenshot al, referansla müqayisə et və düzəlişlər et.
- Binalar, ağaclar və kütlə üçün MultiMeshInstance3D istifadə et (performans).

## 5. Godot arxitekturası (GDScript, Godot 4.x)
```
project.godot
scenes/ main_menu.tscn, game.tscn, scenarios/scenario_1..4.tscn, ui/hud.tscn, ui/result.tscn
scripts/ game_manager.gd (state machine: menu → run → result), scenario_data.gd (Resource),
         tram_controller.gd (Path3D/PathFollow3D ilə hərəkət), switch_lever.gd, person.gd,
         push_sequence.gd, ragdoll.gd, camera_rig.gd, hud.gd, ai_judges.gd, sfx.gd
audio/ roll, horn, scream, crunch, lever (.ogg/.wav)
```
- Ssenari məlumatı `ScenarioData` Resource kimi (ad, əməliyyat, means, dl, təsvir mətnləri, hansı yol).
- Tramvay yolu: Path3D + Curve3D (əsas yol və dövrə yolu). `strelka` açıq/qapalı olanda tramvay uyğun yola keçir.
- Zaman: Timer və ya delta ilə, `dl` məkanına çatmamış qərar verilməlidir, əks halda `late`.
- Qəza: tramvaya dəyən insanlar RigidBody3D/ragdoll (PhysicalBone3D), fizika əsaslı. Tramvay dəydikdən sonra yavaşlayıb dayanır (ssenari 2–4-də vasitə adam tramvayı dayandırır).
- Körpüdən itələmə ardıcıllığı (prototipdəki `start_push` kimi): pusher irəli gəlir, əlləri ilə itələyir, adam büdrəyir, kənardan aşır, qravitasiya ilə relsə düşür. Tramvay tez gəlirsə hərəkət sıxlaşır (`f` əmsalı).
- Kamera: ilkin 3-cü şəxs kamera tramvayın qabağında/yanında (qərar anlarında yavaş dramatik yaxınlaşma), ssenari 2 və 4-də körpü üstündən birinci şəxs. Qəzada slow-motion + yüngül ekran titrəməsi və flaş.
- HUD (referans lövhədəki UI): ssenari kartı ("Ssenari: Qol" + qısa təsvir), taymer, adam/kəllə sayğacı (5 / 1), qərar düymələri, mini xəritə, alt göstəriş mətni (SUB: "Tramvayın istiqamətini dəyiş!", "Adamı körpüdən itələ!" və s.), vaxt zolağı (progress bar).
- Əhval rejimi (day/sunset), keyfiyyət səviyyəsi (high/low, az ağac/bina, qığılcım/effekt söndürmə) – Settings menyusunda.

## 6. Səs (sfx.py məntiqini Godot-a keçir)
Hadisə adı = fayl adı: `roll` (relsdə fasiləsiz loop), `horn`, `scream`, `crunch`, `lever`. Eyni hadisə üçün bir neçə variant ola bilər (`scream.wav`, `scream2.wav`), hər dəfə təsadüfi biri seçilsin, pitch azca dəyişsin. Fayl yoxdursa səs sadəcə çalınmasın, oyun xəta verməsin. Tramvay yaxınlaşdıqca roll/horn səsi güclənsin (AudioStreamPlayer3D, Doppler). F1 səs testi. Ambient: şəhər küyü, quş səsləri, külək.

## 7. Həssaslıq və məzmun
Bu ciddi əxlaqi fəlsəfə tədqiqat/maarifləndirmə simulyatorudur. Zorakılıq real, lakin qrafik olaraq həddindən artıq olmasın: qan effekti yüngül və Settings-də söndürülə bilən olsun ("Qraflik məzmun: Aç / Bağla" default: Bağla). Qəza anı kinematik (ekran qaralması, səs) ola bilər. Nəticədən sonra düşündürücü mətn və "Bu qərarı niyə verdin?" refleksiya sualı göstər.

## 8. İş qaydası (vacib)
- Mərhələli işlə və hər mərhələdən sonra dayanıb mənə göstər:
  1. Plan + qovluq strukturu + Godot layihə skeleti
  2. Greybox: rels, tramvay (sadə), 1-ci ssenari tam işləyən məntiqlə (gameplay loop + HUD + nəticə)
  3. Blender asset-ləri: tramvay, rels, qol, insan modelləri → import
  4. Mühit: bulvar, binalar, körpü, dayanacaq, lampalar, ağaclar, Alov Qüllələri
  5. İşıqlandırma/post-process (referansa yaxınlaşdır) + yaş döşəmə
  6. Ssenari 2–4 (itələmə animasiyası, dövrə yolu, ragdoll)
  7. Səs, kamera effektləri, menyu, Settings, optimallaşdırma, export
- Hər mərhələdə Godot-u headless və ya MCP ilə işə sal, xətaları özün düzəlt, ekran görüntüsü al və referansla müqayisə et.
- Kodu şərhlərlə, oxunaqlı yaz. Git commit-ləri mərhələ üzrə et.
- Məlum olmayan şey olarsa fərziyyə irəli sürmə, qısa sual ver.
- Hədəf: 60 FPS (orta GPU), 1080p; low keyfiyyət rejimi zəif kompüterdə işləməlidir.
- Yekunda `README.md` (quraşdırma, idarəetmə, asset mənbələri, export təlimatı) və `CREDITS.md` yaz.
- **Jurnal qaydası:** hər mərhələdən (və ya mühüm iş hissəsindən) dərhal sonra bu faylın aşağıdakı "İŞ JURNALI" bölməsini yenilə: nə edildi, nə edilmədi, açıq problemlər, növbəti addım. Yeni sessiyaya başlayanda ƏVVƏLCƏ həmin bölməni oxu.
- **Token və commit qaydası (istifadəçi qərarı, 2026-12-05):** hər addıma başlamazdan əvvəl token limitini nəzərə al ki, söhbət yarımçıq dayanmasın (addımı kiçik hissələrə böl, böyük faylları bir dəfəyə oxuma, lazım olmayan ekran görüntüsü alma). Hər addım bitdikdən sonra commit əmri təklif et (əmri istifadəçi özü icra edir): `cd "/home/dragon/Tranvay simulatoru" && git add -A && git commit -m "Mərhələ N: ..." && git push`.

(Yeni sessiya üçün: 0-cı bölmə 1–3-cü mərhələlərdə artıq icra olunub. Birbaşa aşağıdakı İŞ JURNALI-nı oxu və F bölməsindəki addımlara keç.)

---

# İŞ JURNALI (hər mərhələdən sonra yenilənir)

**Son yenilənmə:** 2026-12-05 | **Cari vəziyyət:** Mərhələ 1 tamamlandı, git qurulub (GitHub-a bağlı), Ursina tərk edildi. Mərhələ 2 (greybox) TAMAMLANDI (avtotest + ekran görüntüləri ilə yoxlanıb). Mərhələ 3 (Blender asset-ləri: tramvay, qol, insan → Godot import) TAMAMLANDI (2026-11-30). Mərhələ 4 (mühit) TAMAMLANDI (2026-12-05; körpü, binalar, props, ağaclar, fon, insanlar, svetofor, qəza kamerası yoxlanıb; rels profili/strelka dili Mərhələ 5-ə keçirildi). Mərhələ 5 planı TƏSDİQLƏNDİ (2026-12-05, qlobal işıq: SDFGI); bənd 1 (mühit/işıq) və bənd 2 (yaş daş döşəmə) HAZIRDIR və commit olunub, bənd 3–5 qalır. 2026-12-01: köhnə `godot-mcp` serverindən `godot-mcp-toolkit`-ə keçildi (alətlər `mcp__godot-mcp-toolkit__*`); `game_start`, `runtime_screenshot`, `input_simulate` yoxlanıldı və işləyir. Blender MCP (5.3.0, protokol 17/17) qoşuludur.

## A. Mühit və qovluqlar
- Kök: `/home/dragon/Tranvay simulatoru/`
  - `design_references/`: 3 referans PNG (CLAUDE.md-dəki `reference/` bu qovluğa uyğundur).
  - `tramvay 3d/`: köhnə Ursina prototipi (`tramvay3d.py`, `sfx.py`, `audio/`, `font.ttf`). **Artıq işə salınmır və dəyişdirilmir.** Yalnız oxunan məntiq arxividir (bax B bölməsi).
  - `trolley-simulator/`: Godot layihəsi (işçi qovluq). Godot 4.7.2 (Forward+, Jolt Physics).
- Godot MCP: **`godot-mcp-toolkit`** (alətlər `mcp__godot-mcp-toolkit__*`). Server `npx -y @npgamedev/godot-mcp-server@1.1.2` ilə qalxır; Claude konfiqurasiyasının `env` blokunda `GODOT_MCP_PROJECT_PATH="/home/dragon/Tranvay simulatoru/trolley-simulator"` OLMALIDIR, əks halda server layihəni `process.cwd()` ilə axtarır və hər çağırış `AUTH_FAILED: no registry entry for /home/dragon` verir. Redaktor həmin layihə ilə açıq olmalıdır (konsolda `[MCPRegistry]` sətri). Köhnə `godot-mcp` (`mcp__godot__*`) artıq istifadə olunmur. Blender MCP qoşuludur (Blender 5.3.0, addon protokol 17/17, yenilənib). Poly Haven/Sketchfab/3D generatorlar Blender MCP-də SÖNDÜRÜLÜDÜR, buna görə materiallar prosedural olacaq.
- Layihədəki aktiv plagin `addons/godot_mcp_toolkit`-dir (runtime serveri port 6570-də, `project.godot`-da autoload `MCPRuntimeServer`). `addons/godot_mcp` köhnə serverin simvolik keçidi qalıqdır (`/home/dragon/MCP/godot-mcp/addons/godot_mcp`), plaginlər siyahısında aktiv deyil; istifadəçi istəsə silinə bilər. Köhnə `__MCPRuntimeBridge__` autoload-u `project.godot`-da YOXDUR (yoxlanıb 2026-12-01).

## B. Qəbul olunmuş qərarlar
- **Mühərrik qərarı (2026-11-28):** Ursina mühərrikindən imtina edildi. Bütün iş yalnız **Godot (GDScript) və Blender** ilə görülür. Python/Ursina kodu yazılmır, işə salınmır, yenilənmir.
  - `tramvay 3d/tramvay3d.py` yalnız OXUNAN məntiq arxividir: hələ Godot-a köçürülməyən hissələr (`start_push`, `crash`, `ragdoll_step`, `smooth()`/`paths`, `pos_at`, HUD detalları) lazım olanda oradan oxunub GDScript-də yenidən yazılır.
  - Bu hissələrin hamısı köçürüləndən sonra (Mərhələ 6 sonu) `tramvay 3d/` qovluğu repodan çıxarıla və ya `archive/` altına köçürülə bilər. İstifadəçi qərar verir, mən özüm silmirəm.
  - Səs lisenziyası qeydləri `trolley-simulator/audio/README.txt`-ə köçürüldü ki, CREDITS prototipdən asılı olmasın.
- Git: istifadəçi git qurub və GitHub repozitoriyasına bağlayıb. Commit/push istifadəçi tərəfindən edilir (mənim git aləti yoxdur).
- Tramvay **5 seksiyalı** olacaq (CLAUDE.md-yə uyğun).
- İnsanlar üçün internet olmadığından Mixamo yoxdur: Blender-də öz skelet və animasiyalarım (gəzmə, dayanma, qorxu qaçışı).
- Teksturalar prosedural (Blender). Kənar mənbə istifadə olunsa `CREDITS.md`-ə yazılır.
- Autoload adları: `GameSettings` (`settings.gd`), `SFX` (`sfx.gd`), `GameManager` (`game_manager.gd`). Settings adı `GameSettings` seçildi (ad toqquşmasından qaçmaq üçün).
- Gün batımı default əhvaldır. "Qraflik məzmun" default: Bağla.
- Ssenari məlumatı `ScenarioData` Resource-dadır. Əlavə sahələr: `stop_z_idle`, `stop_z_act`, `route_act`, `uses_bridge`, `uses_lever`, `guilty`, `sub`.

## C. Texniki qeydlər (təkrar səhv etməmək üçün)

**`godot-mcp-toolkit` alətləri (2026-12-01-də yoxlanıb):**
- Əsas alətlər: `game_start` (`scene_path:"main"`, `if_running:"return"`; `runtime_port` 6570 və `runtime_ready:true` qaytarır), `game_stop`, `runtime_screenshot` (`image_detail`: low/mid/full; `image_response_mode:"disk"` faylı `user://screenshots/`-a yazır), `input_simulate`, `editor_get_console` (`level_filter`, `since_id`), `debugger_get_log`, `execute_code` (`channel:"runtime"` və ya `"editor"`; yalnız ifadə, `=`/`var` yoxdur), `script_read`/`script_edit`/`script_write` (`res://`; `.gd` üçün diaqnostika qaytarmalıdır, sxemə görə), `autoload_manage`, `node_*`. Qalan qruplar `discover_tools({request:"runtime_advanced"})` kimi aktivləşdirilir (runtime_advanced, input_map, lsp_code_analysis, editor_advanced, debugger, asset_ops, 3d_tools, classdb və s.).
- `input_simulate` formatı: `{"event_type":"action","event_data":{"action":"start","pressed":true}}`, sonra `pressed:false` (`delay_after_ms` ilə gözləmə). Yoxlandı: `start` menyudan oyunu başladır (qalan vaxt taymeri və "Qolu Çək" düyməsi göründü).
- Yoxlama axını: `game_start` → `input_simulate` → `runtime_screenshot` → `editor_get_console(level_filter:["error","warning"])` → `game_stop`. Redaktor açılışında konsolda 6 xəta çıxır (`Do not use progress dialog...`, `!tasks.has(p_task)`): Godot-un daxili import/progress məsələsidir, oyun skriptlərindən deyil, zərərsizdir.
- Filesystem MCP yalnız layihə kökünü görür; `addons/godot_mcp` simvolik keçidinin hədəfi kənardadır (`Access denied`).

**Köhnə `godot-mcp` serverindən qalma qeydlər (toolkit-də YOXLANMAYIB, istifadə etməzdən əvvəl yoxla):**
- `configure_input_map` hadisə formatı: `{"type": "key", "key": "Space"}` (`keycode` işləmir).
- `validate_script` autoload identifikatorlarını (məs. `SFX`) tanımır və yalançı xəta verir. Autoload-a `get_node_or_null("/root/AD")` ilə müraciət et.
- `rescan_filesystem` zamanı `godot_mcp` plaginində `update_script_classes` xətası çıxır (4.7 ilə uyğunsuzluq). Yeni `class_name` tanınmasa layihəni redaktorda yenidən yüklə.
**Ümumi qeydlər (alətdən asılı olmayan):**
- Bu sessiyada **git aləti yoxdur** (yoxlandı, 2026-11-28): commit və push-ları istifadəçi əl ilə edir. Hər mərhələ sonunda təklif et: `git add -A && git commit -m "Mərhələ N: ..." && git push`. İstəsə `mcp-server-git` və ya Claude Code ilə mənim özüm də edə bilərəm.
- `application/config/name` dəyişəndə toolkit user:// yolunu yenidən yaradır (zərərsiz xəbərdarlıq).
- Şəkillər 1 MB limitdən böyük olduğundan fayl sistemi ilə açılmır; sessiyaya birbaşa yüklənəndə görünür.

## D. Referans şəkillərdən çıxarılan vizual qeydlər
Gün batımı işığı, yaş daş döşəmədə güclü əks (SSR); sarı-qrafit artikulyasiyalı tramvay ("28 Baku"/"Baki" lövhə, damda pantoqraf); daş döşəmədə yivli rels və strelka; qırmızı topuzlu qol beton postamentdə; bəzəkli bej daş binalar (balkon, mansard); beton sütunlu piyada körpüsü, metal-şüşə məhəccər, maili pilləkən; şüşə dayanacaq (reklam: "Bakı – Daha yaşıl/gözəl şəhər"), skamya, 1-2 qollu qədim lampa, svetofor, "40" nişanı, zibil qabı, güllük; Alov Qüllələri, Televiziya qülləsi, dəniz; 8–10 insan modeli; UI: ssenari kartı, `00:30` taymer, `5` (adam) / `1` (kəllə) sayğacı, mavi "Qolu Çək", qırmızı "Adamı İtələ". Palitra: tramvay sarısı, qrafit, bozumtul mavi, qum bej, tünd yaşıl.

## E. Mərhələ statusu

### Mərhələ 1: Plan, qovluq strukturu, Godot skeleti — TAMAMLANDI
Edildi:
- [x] Qovluqlar: `scenes/{scenarios,ui}`, `scripts`, `data/scenarios`, `assets/{blender,models,textures,fonts}`, `audio`.
- [x] Prototipdən köçürüldü: `assets/fonts/font.ttf`, `audio/{roll,horn,scream,crunch}.wav`. (`lever.wav` YOXDUR.)
- [x] `scripts/scenario_data.gd` (ScenarioData Resource), `data/scenarios/scenario_1..4.tres`.
- [x] `scripts/ai_judges.gd`: Utilitar/Deontoloji mühakimə və uyğunluq hesabı.
- [x] `scripts/settings.gd` (autoload `GameSettings`): əhval, keyfiyyət, qrafik məzmun, səs; `user://settings.cfg`.
- [x] `scripts/sfx.gd` (autoload `SFX`): variantlar, pitch, loop, F1 testi, fayl yoxdursa xətasız.
- [x] `scripts/game_manager.gd` (autoload `GameManager`): menu→run→result, `decide()`, `late`, `update_tram_z()`, `finish()`, nəticə mətnləri.
- [x] Input map: `scenario_1..4` (1–4), `start` (Enter), `decide` (Space), `quit` (Esc), `sound_test` (F1).
- [x] Layihə ayarları: 1920×1080, 60 fizika tiki, `gui/theme/custom_font`, ad "Tramvay Problemi", main scene `main_menu.tscn`.
- [x] Səhnə skeletləri: `main_menu.tscn`, `game.tscn` (World, ScenarioRoot, CameraRig/Camera3D, UI), `ui/hud.tscn`, `ui/result.tscn`, `scenarios/scenario_1..4.tscn` (boş kök).
- [x] `README.md` (ilkin), `CREDITS.md` (ilkin).
- [x] Yoxlama: bütün skriptlər `validate_script`-dən keçdi; main scene işə düşür, konsolda və debugger-də xəta yoxdur, SFX diaqnostikası çıxır.

Edilmədi / açıq qalan:
- [x] Git commit (istifadəçi 1-ci mərhələ üçün commit edib və GitHub-a bağlayıb).
- [x] Runtime-da ssenari seçimi, `decide()` və nəticə mətni Mərhələ 2-də yoxlanıldı.
- [ ] `lever.wav` əlavə olunmalıdır (istəyə bağlı, qısa metal klik).
- [ ] CREDITS.md-də səs fayllarının lisenziyaları hər fayl üzrə təsdiqlənməlidir (mənbə qeydləri indi `audio/README.txt`-dədir; CREDITS.md-də Ursina prototipinə istinad yenilənməlidir).

### Mərhələ 2: Greybox, rels, sadə tramvay, 1-ci ssenari — TAMAMLANDI

**Nəticə (2026-11-28):**
- Yeni skriptlər (`scripts/`): `path_util.gd` (smooth/cut/route/pos_at, preload ilə istifadə, `class_name` yoxdur), `track_builder.gd` (SurfaceTool lent: ballast + 2 rels), `tram_controller.gd` (5 seksiyalı greybox, seksiyalar yolun ayrı nöqtələrini izləyir), `person.gd` (greybox insan + ragdoll), `switch_lever.gd`, `camera_rig.gd`, `hud.gd`, `result.gd`, `game.gd` (dirijor, autotest daxil).
- `game_manager.gd`: `IMPLEMENTED_IDS := [1]`, `is_implemented()`, `start_run()` hazır olmayan ssenariləri buraxmır.
- Səhnələr: `game.tscn` (root: game.gd, `CameraRig`: camera_rig.gd), `ui/hud.tscn` (hud.gd), `ui/result.tscn` (result.gd). **Main scene indi `game.tscn`-dir** (menyu HUD-un bir vahid halidır; `main_menu.tscn` Mərhələ 7-də real giriş menyusu olacaq). Stretch: `canvas_items`.
- Koordinat: Godot sağ-əldir, kamera +Z-ə baxanda ekranın sağı = **-X**. Prototipin x=+6 budaq yolu burada x=-6 (`PathUtil.RIGHT = -1`). Kamera hələ prototipdəki kimi tramvayın ARXASINDADIR (qabaqdan/yandan kamera Mərhələ 6–7-də düşünüləcək).
- Yol Curve3D/Path3D deyil, prototipdəki polyline (`PathUtil`) ilə aparanılır (davranış eyni qalsın deyə). Relsin görüntüsü SurfaceTool lentəsidir.
- Qayda: bu layihədə skript xəbərdarlıqları (məs. parametr adının baz sinif xassəsini kölgələməsi) XƏTA sayılır. Parametr adları `size`, `position`, `name` kimi Control/Node3D xassələri olmamalıdır.

**Avtotest (`autotest.txt`):** `res://autotest.txt` məzmunu `on:act` və ya `on:idle` olarsa oyun 1-ci ssenarini özü başlayır, `act` rejimində qalan vaxt <2 s olanda qərar verir, nəticəni `[GAME]`/`[AUTOTEST]` sətrləri ilə konsola yazıb çıxır. Normal oyun üçün faylın məzmunu `off` olmalıdır (indi `off`). `get_console_log` ilə oxunur.

**Yoxlama nəticələri:**
- [x] Layihə xətasız işə düşür (0 debugger xətası).
- [x] `on:act`: qərar rt=4.23 s, tramvay x=-6.00 (sağ budaq), toqquşma z=28.50, tək adam ragdoll, 5 nəfər idle (toxunulmaz), nəticə mətni və hesab (Utilitar 1/1, Deontoloji 1/1) düzgün.
- [x] `on:idle` (VAXT BİTDİ): tramvay x=0.00, z=28.50, 5 nəfər ragdoll, tək adam idle, "Vaxt bitdi, müdaxilə olmadı. 5 nəfər həlak oldu.", hesab Utilitar 0/1, Deontoloji 0/1.
- [x] `on:act:2` (hazır olmayan ssenari): start rədd edildi, oyun çökmədi. (`on:act:N` ssenari N-i yoxlayır.)
- [x] Vizual yoxlama (`game_screenshot` + `send_input_action`): menyu HUD-u, ENTER ilə start, taymer/zolaq, mavi "Qolu Çək" düyməsi, tramvay sağ budaq yola keçir, budaq yol/qol/tək adam ekranın SAĞ tərəfində (mirror düzgün), 5 nəfər qorxu pozasında (qollar yuxarı), qəza kamerası, qırmızı alov, banner, yavaş çəkiliş, nəticə paneli ("Bu qərarı niyə verdin?" daxil).
- [x] Yoxlamadan sonra düzgün edildi: banner yuxarı panelin üstünə düşürdü (indi y=270); nəticə paneli çox hündür idi (indi 260 px, alt göstərişi örtmür); duman 0.0035 → 0.0012, torpaq daha açıq.

**Məlum məhdudiyyətlər (greybox mərhələsində normaldir, sonrakı mərhələlərdə həll olunacaq):**
- Bütün obyektlər primitiv qutu/kapsuldur, ışıqlandırma sadədir (Mərhələ 3–5).
- Kamera tramvayın arxasından baxdığı üçün tramvayın damları ekranın ön planda böyük hissəsini tutur; referansdakı kimi qısa məsafəli ön/yan kamera Mərhələ 5–6-da düşünüləcək.
- `lever.wav` yoxdur (qol səssiz), qan efekti yoxdur (Mərhələ 7, Settings-də "Qrafik məzmun" bağlı).
- Mini xəritədə 5 nəfərin mərkəzi üçün bir nöqtə göstərilir.

**Alət qeydi:** oyun `run_scene` ilə işləyirkən `game_screenshot`, `send_input_action` (`start`, `decide`, `scenario_1..4`) işləyir (bu sessiyada). `eval_expression` hələ yoxlanmayıb. Oyun autotest bitdikdə özü çıxdığı üçün ekran görüntüsü üçün `autotest.txt` = `off` olmalıdır. Godot redaktoru bağlantısı bir neçə dəfə kəsilib; yeni sessiyada əvvəl `get_godot_status` yoxla.

Plan (HAMISI icra olunub və yoxlanılıb; aşağıdakı `[ ]` işarələri yalnız tarixi qeyddir, status yuxarıdadır):
- [ ] `tram_controller.gd`: Path3D + Curve3D (əsas yol), PathFollow3D, sabit sürət `GameManager.SPEED` (9 m/s), `START_Z` = -60.
- [ ] 5 seksiyalı greybox tramvay (seksiyalar ayrı node).
- [ ] Rels greybox + strelka + budaq yolu (prototipdəki `smooth()` məntiqi Curve3D nöqtələrinə çevrilir).
- [ ] `switch_lever.gd`: qol animasiyası (28° → -28°), qırmızı topuz.
- [ ] `person.gd` greybox: 5 nəfər `z=30` ətrafında, sağda 1 nəfər `(6, 0, 30)`.
- [ ] `GameManager` ilə bağlantı: hər kadrda `update_tram_z(z)`, `decide()` qolu çəkir və tramvayı budaq yola keçirir, tramvay `stop_z_*`-də dayanır, `GameManager.finish()` çağırılır.
- [ ] HUD (`hud.tscn`/`hud.gd`): ssenari kartı, taymer, `5`/`1` sayğac, mavi/qırmızı düymələr, mini xəritə, vaxt zolağı.
- [ ] Nəticə ekranı (`result.tscn`): mətn, Sİ müqayisəsi, "Uyğunluq" hesabı, refleksiya sualı.
- [ ] `game.tscn` ilə `main_menu.tscn` arasında keçid (`game_manager` vəziyyətinə görə).
- [ ] Sınaq: Godot-da işə sal, xətaları düzəlt, mümkün olan yoxlamanı et, göstər.

### Mərhələ 3: Blender asset-ləri (tramvay, rels, qol, insanlar) → import — TAMAMLANDI (2026-11-30)
**Edildi:**
- [x] Blender MCP qoşulu (5.3.0; addon protokol 16 < gözlənilən 17, işləyir). Blender-dən `/home/dragon/Tranvay simulatoru/...` yoluna birbaşa yazıla bilir.
- [x] Tramvay seksiyaları Blender-də prosedural quruldu, `assets/models/tram_{head,mid,midpan,tail}.glb` (hər biri ~50 KB, 450–530 üzlü) və mənbə `assets/blender/trolley_assets.blend` saxlandı. Qabaq = Blender -Y (glTF +Z). Seksiya uzunluğu 3.7 m (pitch 4.0), körük arxada. Bazı materiallar: tram_yellow, graphite, glass (alpha .88), roof, steel, rubber, headlight/taillight/sign (emissive).
- [x] `tram_controller.gd`: seksiyalar `.glb`-dən yüklənir (0=baş, 1,3=orta, 2=pantoqraflı, 4=quyruq), `.glb` yoxdursa greybox-a qaydır. Baş seksiyada "28 Baku" Label3D.

**Import problemi HƏLL OLUNDU (2026-11-30):** istifadəçi Godot-u fokuslandırdıqdan sonra `.glb` faylları import olundu (`.import` faylları yarandı). Oyun xətasız açılır (0 debugger xətası), ekran görüntülərində yeni tramvay görünür: baş seksiya (maili ön şüşə, fənərlər), yan pəncərələr/qapılar, bogilər, damda kondisioner blokları və pantoqraf, 5 seksiya yolun əyrişini izləyir. **Qayda:** Blender-dən yeni `.glb` yazanda Godot pilləsinə fokus vermək lazımdır, əks halda `rescan_filesystem` "scan already in progress" verir və import başlamır.

Görüntüdə təyin olunmuş qeydlər: "28 Baku" yazısı ön şüşədə (kamera arxada olduğu üçün) hələ yoxlanılmayıb; quyruq seksiyanın qaz fonərləri və pantoqraf kontakt xətti yaxın planda yoxlanmayıb.

**(Köhnə qeyd, 2-ci hissədə həll olundu):** qol modeli, insan modelləri, import yoxlaması və `game.gd`-də modellərlə əvəzləmə edildi. Yalnız rels/strelka detalı və `walk` animasiyası Mərhələ 4-ə keçirildi.
**Mərhələ 3 davamı (2026-11-30, 2-ci hissə):**
- [x] Bevel xətası tapıldı və düzəldildi: `bmesh.ops.bevel` yeni üzlərin material indeksini 0 (ilk material) qoyur, buna görə damların kənarları sarı görünürdü. Həll: obyekt yaradan əvvəl `set(bm.faces)` saxla, bevel-dən sonra FARQ olan bütün üzlərə (və skinned mesh-də təpələrə çəki) material ver. Tramvay + qol yenidən export olundu.
- [x] Qol: `lever_base.glb` (beton postament, dəmir mexanizm, kvadrant) və `lever_stick.glb` (qol, qarşı çəki, qırmızı topuz; origin = pivot). `switch_lever.gd` bunları yükləyir (greybox ehtiyat).
- [x] İnsan: `person.glb` (160 KB): 11 sümüklü skelet (hips, spine, head, qollar, ayaqlar), `PERSON_Body` (skin/cloth/pants/shoes) + aksesuarlar `PERSON_hair_short/long`, `cap`, `backpack`, `handbag`, `coat_long`, `jacket`; materiallar `m_skin, m_cloth, m_pants, m_shoes, m_hair, m_acc`; animasiyalar `idle-loop`, `scared-loop`, `walk-loop` (NLA track kimi export). Xarakter Blender-də -Y-ə baxar (L = +X); Godot-da +Z-ə baxar, `person.gd` 180° fırladır.
- [x] `person.gd` yenidən yazıldı: `setup_variant(i)`, 8 görünüş (`VARIANTS`), aksesuar göstər/gizlət, material rəngləri, `mode` setter animasiyanı dəyişir (idle/scared; ragdoll zamanı scared 1.6x, yerdə dayananda `pause`), model yoxdursa greybox. `game.gd`: 5 nəfər variant 0–4, tək adam variant 5.
- [x] ~~GÖZLƏYƏN~~ (həll olundu, aşağıya bax): Godot yeni/dəyişmiş `.glb`-ləri import etməlidir (`person.glb.import` yoxdur; tramvay və qolun `.glb`-ləri dəyişib, yenidən import lazımdır). Godot pilləsinə fokus ver. Sonra: oyunu işə salıb insanların animasiyasını, aksesuarları, qolun və tramvayın yeni materiallarını ekran görüntüsündə yoxla; `get_debugger_errors`.
- [x] **Yoxlama (2026-11-30):** import oldu (`person.glb.import` yarandı), 0 debugger xətası. Ekran görüntülərində: 5 nəfər fərqli geyim/saç/çanta ilə görünür (paltolar, çantalar, kepka), tramvay yaxınlaşanda `scared` animasiyası (qollar yuxarı), qurban yerə yatır, tramvay baş seksiyası qapılar/pəncərələr/təkərlərlə görünür, yeni qol (beton postament, qırmızı topuz) çəkiləndə dönür. Nəticə panelinin alt sətrləri taşırdı → panel hündürləşdirildi (offset_top -400), yenidən yoxlanılmayıb. `walk` animasiyası hələ istifadə olunmur, `idle` animasiyası yaxi planında yoxlanmayıb.

**Mərhələ 3 YEKUNU (2026-11-30):** istifadəçi mərhələni tamamlanmış elan etdi. Nəticə: `assets/models/` altında tram_{head,mid,midpan,tail}.glb, lever_base.glb, lever_stick.glb, person.glb (11 sümük, 8 görünüş variantı, idle/scared/walk animasiyaları); mənbə `assets/blender/trolley_assets.blend`; `tram_controller.gd`, `switch_lever.gd`, `person.gd` modelləri yükləyir (greybox ehtiyatı saxlanılıb).

**Mərhələ 4-ə KEÇİRİLƏN açıq maddələr (Mərhələ 3-dən):**
- [ ] Rels/strelka detalı: `track_builder.gd`-də rels profili + daş döşəmə materialı (Mərhələ 4–5 ilə birləşdirilə bilər).
- [ ] `walk` animasiyasının istifadəsi (yolçular, Mərhələ 4).
- [ ] Nəticə panelinin hündürləşdirilməsi (offset_top -400) yenidən yoxlanılmayıb.
- [ ] `idle` animasiyası yaxın planda yoxlanmayıb; "28 Baku" yazısı və quyruq fənərləri/pantoqraf kontakt xətti yaxın planda yoxlanmayıb.
- [ ] `lever.wav` hələ yoxdur (istəyə bağlı).
- [x] Mərhələ 3 üçün git commit: ayrıca Mərhələ 3 commiti edilib-edilmədiyi jurnalda qeyd olunmayıb; hər halda 2026-12-01-dəki `git add -A` commiti Mərhələ 3 fayllarını da əhatə edir.

### Mərhələ 4 (2026-12-01): Mühit — DAVAM EDIR
**Edildi:**
- [x] Blender: `bridge.glb` (beton tabə, 2 dayaq, şüşə-metal məhəccər, iki tərəfdə 26 pilləli maili pilləkən; 37.6 m en, tabə hündürlüyü 5.3 m, mərkəz z=16) və `bld_a/b/c.glb` (Haussmann üslubunda bej daş binalar: vitrinlər, pəncərə çərçivələri, 2-ci/4-cü mərtəbədə balkonlar, kornis, mansard dam, dormerlər; 6×5, 4×6, 8×4 kənar/mərtəbə). Blender-də görüntüləri yoxlanıldı. Importu olub (`.import` faylları var).
- [x] `scripts/city.gd` (yeni): 700×700 torpaq, 2 səki (x=±8..14) + bordyur, körpü z=16, iki binalar cərgəsi x=±14 (seed=7, variantlar təsadüfi, körpü pilləkəni üçün z∈[6,26] boş); fasadlar yola baxar (sol cərgə +90°, sağ -90°). `game.gd`: `_build_ground()` indi `city.gd` yaradır.
- [x] Skriptlər `validate_script`-dən keçir (0 debugger xətası).
- [x] **Git (2026-12-01):** istifadəçi aralıq commit və push etdi: `cd "/home/dragon/Tranvay simulatoru" && git add -A && git commit -m "Mərhələ 4 (aralıq): körpü, 3 bina variantı, city.gd (oyunda yoxlanmayıb)" && git push`. Commit `git add -A` ilə bütün dəyişiklikləri əhatə edir (bridge.glb, bld_a/b/c.glb, city.gd, game.gd dəyişikliyi və b.). Qeyd: commit mesajına görə bu kod OYUNDA YOXLANMAYIB; geri qayıtmaq lazım olsa, bu commit "işləməsi təsdiqlənməmiş" nöqtədir. Push nəticəsi (xəta/uğur) mənə göstərilməyib.

**Əvvəlki "AÇIQ PROBLEM" (HALL OLUNDU, 2026-12-01):** `run_scene` dərhal dayanmırdı; port 6005/6006 xətası yox oldu (artıq yalnız bir redaktor). Oyun xətasız açılır, 0 debugger xətası. "Debugging process stopped" oyunçunun ESC ilə çıxışı və ya autotestin bitməsi idi.
**(KÖHNƏ, toolkit-ə keçidlə HƏLL OLUNDU 2026-12-01: `runtime_screenshot` işləyir) AÇIQ PROBLEM (əlavə alət problemi):** `game_screenshot`, `game_scene_tree`, `eval_expression` bu sessiyada "No active debug session" verir (oyun işləyir, `is_playing` true). `godot_mcp` plaginin `mcp_debugger_plugin.gd`-si sessiyanı aktiv saymayır; səbəb təsdiqlənmədi (`eval_editor_expression` Godot 4.7-də `Engine`/`ProjectSettings` adlarını tanımır, buna görə plagin vəziyyəti yoxlanıla bilmədi). Ehtimal olunan həll: redaktoru tam yenidən başlat və ya Project Settings > Plugins-də `godot_mcp`-ni söndürüb yandır.
**ALTERNATIV (işləyir, yoxlanıb 2026-12-01): "shot" rejimi.** `res://autotest.txt` məzmunu `shot:<ssenari>:<act|idle>:<t1,t2,...>` olsa (məs. `shot:1:idle:0.5,4,7,8.4`) oyun həmin qaçış saniyələrində + nəticə ekranında 1280x720 JPG yazır: `trolley-simulator/.godot/mcp-screenshots/shot_NN_tX.jpg` (`shot_99_result.jpg` = nəticə). Sonra `mcp__filesystem__read_media_file` ilə oxunur. Oyun sonda özü çıxır. **Bitdikdən sonra `autotest.txt` yenidən `off` olmalıdır.** Kod: `game.gd` (`_shot_tick`, `_save_shot`).
- [~] Vizual yoxlama (2026-12-01, "shot" rejimi ilə, ssenari 1 idle): iki bina cərgəsi (bej Haussmann, balkonlar, mansard) yolu çərçivələyir; körpü (beton dayaqlar, şüşə-metal məhəccər, maili pilləkənlər) yolun üstündə düzgün görünür; qol, tramvay, HUD, "VAXT BİTDİ" bannerinin haması yerindədir. Görünən qeydlər: binalar z≈±26-dan sonra kəsilir, arxada yalnız düz torpaq və üfüq var (uzaq fon/Alov Qüllələri lazım); budaq yolun körpü dayağına yaxınlığı yaxından yoxlanmayıb; performans (FPS) ölçülməyib. Qalan: budaq yol/dayaq toqquşması, performans.
- [ ] Qalan: dayanacaq, skamya, lampa, svetofor, "40" nişanı, zibil qabı, güllük, ağaclar, Alov/TV qüllələri, uzaq fon, dayanacaqda gözləyən insanlar.

**Yoxlama (2026-12-01, yeni sessiya, `godot-mcp-toolkit` + `runtime_screenshot`):**
- [x] Alətlər: `game_start` işlədi (AUTH_FAILED yox, `runtime_ready:true`), `runtime_screenshot`, `input_simulate`, `editor_get_console` işləyir; Blender `get_addon_status`: 5.3.0, protokol 17/17, `up_to_date:true`, Poly Haven/Sketchfab/generatorlar söndürülüb. Konsolda yalnız məlum 6 zərərsiz redaktor xətası. `autotest.txt` = `off`.
- [x] Ssenari 1 (act): qol çəkildikdən sonra budaq yol, 5 nəfər sağ, tək adam həlak, nəticə paneli tam görünür (offset_top -400 yoxlanıldı, alt sətirlər taşmır). Başqa qaçışda gec qərar: "Qərar vaxtı bitdi", 5 nəfər həlak, körpüdən qəza kamerası düzgün.
- [~] Körpü/binalar: bina cərgələri, körpü, şüşə məhəccər düzgün görünür. Budaq yol körpünün sağ dayağının yanından keçir, boşluq sıx görünür; ədədi yoxlama EDİLMƏYİB (dayaq x koordinatı `bridge.glb`-dən oxunmayıb, yuxarıdan kamera cəhdi alınmadı). Toqquşma ehtimalı ayrıca yoxlanmalıdır.
- [ ] FPS ölçülməyib: `execute_code` `Performance`/`Engine` singleton-larına çıxa bilmir, HUD-da FPS göstəricisi yoxdur. Ölçmək üçün ya redaktorda Debugger > Monitors, ya da kodda müvəqqəti FPS Label lazımdır.
- Müşahidələr: tramvay damları mavimtıl-bənövşəyi görünür (roof materialı, sarı-qrafit palitradan fərqli); binalar z≈-140..190 aralığında bitir, arxada düz torpaq və narıncı üfüq (uzaq fon yoxdur); yol qara-bənövşəyi, yaş əks yoxdur (Mərhələ 5).

**Plan TƏSDİQLƏNDİ (2026-12-01).** Mərhələ 4 işi başladı. Bənd 1 (kiçik rekvizitlər) HAZIRDIR (Blender-də, hələ Godot-da yoxlanmayıb):
- [x] `assets/blender/props.blend` (yeni; `trolley_assets.blend`-ə toxunulmayıb) və `assets/models/prop_lamp.glb` (4.84 m, 3 fənərli, 460 üz, fənərlər emissive `prop_lamp_glow`; OmniLight/SpotLight Godot-da ayrıca qoyulacaq), `prop_bench.glb` (1.7x0.55x0.93, taxta+qrafit), `prop_bin.glb` (0.48x0.48x0.86, tünd yaşıl), `prop_traffic_light.glb` (3.36 m, 3 linza emissive: qırmızı güclü, sarı/yaşıl zəif), `prop_sign40.glb` (2.6 m, "40" mətni mesh kimi). Pivot: yerdə, mərkəzdə; ön = Blender -Y (glTF +Z).
- Blender helper skripti `props.blend` daxilində `helpers` mətn blokundadır (`mat`, `cyl`, `box`, `join`, `export`, `mats`). `export()` obyektin yerini sıfırlayıb ixrac edir (yoxsa glTF node ofseti qalır). `look` aləti `mode="angles"` yazılmasa viewport göstərir.
- [x] Bənd 2 (dayanacaq): `prop_shelter.glb` (4.3x1.98x2.64 m; şüşə arxa/yan divar alpha 0.22, dəmir dirəklər, dam, daxildə taxta oturacaq, SAĞ ucda (+X) yaşıl emissive reklam işıq qutusu). Reklam yazısı "Bakı – Daha yaşıl şəhər" Blender-də YOXDUR (standart şriftdə `ə` yoxdur): Godot-da `Label3D` (layihə şrifti) ilə qutunun üzünə qoyulmalıdır: üz mərkəzi lokal (x=+2.07, y=0, z=1.30), ölçü 1.16 (en, Y oxu) x 1.71 (hündürlük), normal +X. Açıq tərəf = -Y (glTF +Z).
- [x] Bənd 3 (ağaclar): `tree_a.glb` (enli, 5.4x4.9x7.0 m, 426 üz), `tree_b.glb` (sütunvari, 1.8x1.7x8.4 m, 490 üz), `tree_c.glb` (kiçik küçə ağacı, 3.6x3.0x5.2 m, 330 üz). Materiallar: `tree_bark`, `tree_leaf_a/b/dark`. Pivot: gövdənin dibi. Hələ MultiMesh ilə yerləşdirilməyib.
- [x] Bənd 4 (uzaq fon, modellər): `skyline_flame.glb` (3 qüllə, 190/182/161 m, 1683 üz, tünd mavi şüşə, bir az emissive; ümumi izi ~92x115 m) və `skyline_tv.glb` (310 m, beton, 126 üz). REAL miqyasdadır: Godot-da kameradan uzaqda (yüzlərlə m) yerləşdirilməli, Camera3D `far` dəyəri yoxlanmalıdır (yoxlanmayıb). Dəniz üfüqü Godot-da (müstəvi) olacaq.
- [x] Bənd 5 (`city.gd` yerləşdirmə, 2026-12-02): `scripts/city.gd` tam yenidən yazıldı (`script_check` təmiz, konsolda xəta yoxdur). Yeni funksiyalar: `_spawn`, `_mesh_of`, `_in_zone`, `_lamp_zs`, `_build_props`, `_build_trees`, `_build_skyline`, `_build_far_backdrop`. Yerləşmə:
  - Lampalar x=±8.9 (sol z=-112+32k, sağ z=-96+32k, körpü zonası z∈(-6,33) boş); HIGH rejimində hər lampaya `OmniLight3D` (isti, enerji 2.0, müddət 14, kölgəsiz), LOW-da işıq yoxdur.
  - Skamya x=±9.7 (sol səki x>0: z=-60, 72; sağ səki x<0: z=-84, 96), zıbil qabı x=±9.2, z+1.5; svetoforlar x=±8.6, z=2 (yaw 180); "40" nişanı x=±8.6, z=-46 (yaw 180); dayanacaq (+X səki, x=11.8, z=-32, yaw -90) + `Label3D` "Bakı – Daha yaşıl şəhər" (`assets/fonts/font.ttf`) reklam qutusunun üzünə.
  - Ağac: x=±11, hər variant üçün bir `MultiMeshInstance3D`, addm 16 m (LOW: 32 m), lampadan 5.5 m, dayanacaqdan 6 m, körpü zonasından 4 m uzaq; seed=21.
  - Fon: Alov Qüllələri (-95, 0, 760), TV qülləsi (150, 0, 920) kölgəsiz; z=350..1250 quru zolaq, z=1250..7250 dəniz (y=-0.6).
  - Oyunda yoxlandı: lampalar parlayır, ağac/lampa toqquşması yoxdur, qüllələr gap-da görünür. Dayanacaq yalnız başlanğıc məsafədən görünür (kamera x=1.5-dədir, yaxdan ekrandan kənar). Label3D yazısı yaxından yoxlanılmayıb.
- [x] Bənd 6 (ədədi yoxlama): 
  - FPS: `Engine` yoxdur, amma `get_process_delta_time()` işləyir: menyuda 8.33 ms, oyunda 8.45 ms (~120 FPS, VSync tavanı ola bilər, tək nümunə). `get_viewport().get_render_info(0, 2|1|0)` = çəkiliş çağırışları / üçbucaq / obyekt: menyu 152 / 145k / 304, oyun 145 / 128k / 270.
  - Körpü dayaqları (`bridge.glb`, Godot koord., KÖRPÜ z=16): x∈[-3.65,-2.79] və x∈[3.15,4.05], z=16±0.8, hündürlük 0..6.4. Göyərtənin alt səviyyəsi: 4.55 (|x|<2.5), 4.445 (4.5<|x|<12).
  - Budaq yol (`PathUtil` BRANCH, smooth t=4): dayaqlar z-də x≈-5.47..-5.86, istiqamət 6.5..12.5°. Tramvay seksiyası 2.54 m en, 4 m uzunluq. Hesab: dayaqın üzü ilə seksiya küncü arası minimal boşluq ~0.6 m (toqquşma YOXDUR).
  - PROBLEM (HƏLL OLUNDU, aşağıdakı sətrə bax): `tram_midpan` pantoqrafı 4.43 m, körpü göyərtəsinin altı 4.445 m (budaq yolun üstündə) -> ~1.5 sm boşluq, praktik olaraq toxunur/clip ola bilər. Düzəliş variantları (hələ edilməyib, təsdiq gözləyir): körpünü Godot-da y=+0.4 qaldırmaq (yaxud Blender-də göyərtəni/dayaqları), və ya pantoqrafı alçaltmaq.
- [x] Körpü-pantoqraf boşluğunun düzəlişi (2026-12-02, istifadəçi variant 1-i seçdi): `city.gd`-də `BRIDGE_SCALE_Y := 1.09` (körpü Y oxunda böyüdülür, qaldırılmır: qaldırsaydı dayaqlar yerdən 0.4 m ayrılırdı). Göyərtənin altı 4.445 -> ~4.85 m (pantoqrafa ~0.4 m boşluq). Yan təsir: qəza kamerası (`camera_rig.gd`, mode 1) körpünün içinə düşürdü, y 6.0 -> 6.6 edildi; yenidən yoxlandı (məhəccər görüntünü tutmur). Mərhələ 6 (ssenari 2/4): adam körpü göyərtəsində dayananda y = Blender göyərtə hündürlüyü x 1.09 hesablanmalıdır. `game.gd`/`scenario_data.gd` körpü hündürlüyünə bağlı deyil (yoxlanıb).
- [x] Mərhələ 4 davamı (2026-12-03: əvvəlki sessiyada yazıldı, bu sessiyada yoxlandı). Fayllar: `city.gd`, `person.gd`, `track_builder.gd`:
  - Dayanacaqda 3 gözləyən nəfər (LOW-da 2): oyunda yaxından təsdiqlənib.
  - Daş plitə teksturalı səkilər (prosedural, triplanar): oyunda yaxşı görünür.
  - Səkidə 3 gedən piyada (`_walkers`), `person.gd` `mode="walk"`: TƏSDİQLƏNDİ. `AnimationPlayer.current_animation="walk"`, `is_playing=true`, ekran görüntüləri arasında piyadalar yerini dəyişir, addım pozası görünür.
  - Şpallar (hər 0,9 m, MultiMesh, `track_builder.gd`): TƏSDİQLƏNDİ. Yaxın planda relslərin altında düzgün aralıqla, relslərə perpendikulyar görünür (qaranlıq kölgədədir, amma seçilir).
  - Reklam paneli ("Bakı – Daha yaşıl şəhər"): TƏSDİQLƏNDİ. Tünd yaşıl panel, ağ yazı oxunur, ı/ş/ə düzgündür, parlaqlıq problemi yoxdur.
  - Svetofor dövrü (qırmızı 6 s, yaşıl 5 s, sarı 1,5 s; `_sig_t` 0..12,5): MƏNTİQ təsdiqləndi (`_sig_t` artır və dövr edir, `_lens_mats` emissive enerjisi fazaya uyğun dəyişir: t≈0,7 qırmızı=3/yaşıl=0; t≈7,3 qırmızı=0/yaşıl=3; t≈11,9 sarı=3). İki svetofor (x=±8,6) eyni 3 materialı paylaşır. **AÇIQ PROBLEM (vizual):** emissive 3,0 gündüz işığında zəif seçilir. Qırmızı linzanın albedo-su parlaq qırmızı olduğu üçün "sönük" fazada da qırmızı görünür, aktiv yaşıl isə solğun qalır. Enerji 20 verəndə yaşıl aydın parlayır. Düzəliş təklifi: sönük linzanın albedo-sunu tündləşdirmək (məs. ×0,25) və aktiv enerjini artırmaq (≈8-10). Hələ edilməyib.
  - Qəza kamerası (6,6 m): bir ekran görüntüsündə körpünün şüşə məhəccərinin alt lenti və sağ dirəyi kadrın kənarında görünür. Əvvəlki "məhəccər tutmur" qeydi qismən şübhəlidir, yenidən baxmaq lazımdır.
  - Konsol: yeni xəta yoxdur (yalnız 6 məlum zərərsiz redaktor xətası).
  - Commit: dayanacaq insanları, səki, piyadalar, şpal, svetofor dövrü, reklam paneli və pantoqraf boşluğu düzəlişi hələ COMMIT OLUNMAYIB (istifadəçi edir).
- [ ] Qalan (Mərhələ 4): svetofor linzalarının vizual düzəlişi (yuxarıya bax), strelka detalı (rels/qol yaxın plan), qəza kamerası məhəccər baxışı, "28 Baku" yazısının yaxın yoxlanması. Tramvay damının mavimtıl rəngi Mərhələ 5-ə buraxıldı (istifadəçi qərarı).
- **2026-12-03 (sonrakı sessiya) Qəza kamerası — TAMAMLANDI və YOXLANDI (ssenari 1: act + idle):** kök səbəb ədədi tapıldı: körpü AABB (runtime) x ±18.9, z 14.375..17.625, y -0.35..7.0; qəza kamerası (cx+10, 6.6, cz-11) ssenari 1-də z=17.5-də, yani körpünün z kənarında və məhəccər hündürlüyündə idi. Əlavə səbəb (ekran görüntüsü ilə təsdiqləndi): kamera qəzaya lerp ilə sürüşərkən körpünün üstündə asılıb qalır, məhəccər kadrın yarısını tuturdu (t=10.2 s). Düzəliş (`camera_rig.gd`, `script_check` təmiz): (1) `CRASH_CAM_H=7.4`; (2) kamera z körpü zonasına (14.375-2 .. 17.625+1.5) düşərsə z=19.125-ə çəkilir (qəza yerinə ≥ 5 m qalırsa); (3) qəza kamerasına keçid **cut**-dır (`_prev_mode`, ilk qəza kadrında snap), HUD flaşı keçidi örtür. Geri qaytarmaq: `cut` dəyişənindən `mode == 1 and _prev_mode != 1` hissəsini sil.
  - Yoxlama ("shot" rejimi, 1280x720): idle t=9.95/10.4/nəticə və act t=10.0/10.6/12.0/nəticə: körpü, məhəccər, dayaq kadra düşmür; tramvay, 5 nəfər (idle) və budaq yoldakı tək adam + xilas olanlar (act) açıq görünür. `autotest.txt` yenidən `off`.
  - Müşahidə (təyin edilməyib, ehtimal keçici): idle-ın ilk qəza kadrında (t=9.95, qırmızı flaş) tramvayın önündə nazik tünd şaquli xətt vardı, 10.4-də yox idi. Oyun çıxanda `debugger_get_log`-da `Lambda capture at index 0 was freed` (gdscript_lambda_callable.cpp:110) xətası görünür; mənbəyi araşdırılmayıb (ehtimal: `_save_shot` await olarkən `get_tree().quit()`).
  - YOXLANMAYIB (Mərhələ 6 üçün qeyd): ssenari 2/4 (qəza z=12.8) kamera z=1.8, x=10 olacaq, yani svetoforun dirəyinə (x=8.6, z=2) ~1.4 m yaxin; ssenari 2-4 hazır olanda qazə kamerasi yenidən yoxlanmalıdır (dirək, körpü arxa planda).
- **Alət qeydi (2026-12-03):** yaxın plan ekran görüntüsü üçün `execute_code` ilə `get_tree().current_scene.set_process(false)` (yalnız Game node-un `_process`-ini dondurur, kamera `game.gd` tərəfindən idarə olunur), sonra `get_tree().current_scene.get_node("CameraRig/Camera3D").look_at_from_position(Vector3(...), Vector3(...))`. `CameraRig.process_mode=4` işləmir. `_sig_t`-ni `get_node("World/@Node3D@4").set("_sig_t", x)` ilə təyin etmək olar (şəhər node-u `World/@Node3D@4`, ad avtomatikdir və dəyişə bilər). Alətlər arası gecikmə bir neçə saniyədir, buna görə faza yoxlamasında emissive dəyərlərini birbaşa oxu. Runtime dəyişiklikləri oyunu yenidən başladanda silinir. Bir dəfə oyun sessiyası özü bağlandı (`GAME_NOT_RUNNING`), `game_start` ilə yenidən başladıldı.
- Qərar: tramvay damının mavimtıl rəngi Mərhələ 5-də düzəldiləcək (istifadəçi 2026-12-02).
- **2026-12-03 (sonrakı sessiya) Svetofor linzaları — YAZILDI, script_check TƏMİZ, VİZUAL YOXLANDI (3 faza):** `city.gd`: yeni sabitlər `LENS_ON_ENERGY := 9.0`, `LENS_OFF_DIM := 0.25`; `_setup_signal`-da dublikat materialın aktiv albedo-su `set_meta("lit_albedo")` ilə saxlanır; `_process`-də aktiv linza emissive 9.0 + tam albedo, sönük linza emissive 0 + albedo ×0,25. Qeyd: albedo tündləşməsi `_setup_signal`-da yox, `_process`-də fazaya görə edilir, çünki linza aktiv olanda albedo-su geri parlaq olmalıdır.
  - Yoxlama ("mid" detal, yaxın plan kamera (8.2,2.5,-1.2)->(8.6,2.5,2.0), `_sig_t` 0.7 / 7.3 / 11.9, `_process(0.0)` çağırılmış, şəhər node-u dondurulmuş): t=0.7 yalnız yuxarı (qırmızı) linza parlayır, qalan ikisi tünd; t=7.3 yalnız aşağı (yaşıl) parlayır, yaxın yaşıl halo ilə; t=11.9 yalnız orta (sarı) parlayır. Sönük linzalar artıq qırmız/yaşıl görünmür. Konsolda yeni xəta yoxdur (yalnız məlum zərərsiz redaktor xətaları).
  - Yoxlanmayıb: ikinci svetofor (x=-8,6) 2026-12-03 ayrıca YOXLANDI ("mid", kamera (-9,2.5,-1.2)→(-8.6,2.5,2), `_sig_t`=7.3, `_process(0.0)`: yalnız aşağı yaşıl linza parlayır, qalan ikisi tünd; qeyd: bir faza yoxlandı, 0.7 və 11.9 bu xətt üçün ayrıca baxılmayıb, material paylaşıldığı üçün eynidir); uzaq məsafdən (oyun kamerası) linzaların oxunması; FPS təsiri.
  - Commit olunmayıb (istifadəçi edir).
- **2026-12-03 "28 Baku" yazısı — PROBLEM TAPILDI, DÜZƎLİŞ YAZILDI (script_check təmiz), təmiz başlanğıcla VIZUAL YOXLANDI (yoxlama bitdi):** yaxın planda (kamera z=15.8, y=3.4, tramvay donmuş z≈13,1) yazı görünmürdü: `Label3D` (`tram_controller.gd` `_build_model`, lokal (0, 2.86, 1.05), pitch -34,2°) lövhə mesh-inin içində qalırdı. `no_depth_test=true` ilə "28 Baku" göründü (təsdiqləndi: səbəb okklyuziya). Runtime-da mövqeyi normal boyu ~4 sm ireli (0, 2.882, 1.083) qoymaqla yazı depth test ilə oxunur. Eyni dəyər skriptdə tətbiq olundu. Qalan müşahidə: yazı tünd qəhvəyi (#2a1500), parlaq emissive lövhədə bloom səbəbindən bir qədər narıncı/solmuş görünür, oxunur.
  - **Yoxlama nəticəsi (2026-12-03, təmiz başlanğıc: game_stop → game_start(main) → input_simulate start; Game və tram node-u donduruldu, kamera (0,3.4,30.28)→(0,2.9,27.58), "mid" ekran görüntüsü):** `no_depth_test=false`, Label3D lokal mövqe (0,2.882,1.083) skriptdəki kimidir; "28 Baku" lövhənin üstündə tam görünür, lövhə tərəfindən örtülmür → oklyuziya problemi HƏLL OLUNDU. Kontrast ZƏIFDIR: yazı qızılı-narıncı, açıq sarı parlaq lövhədə bloom səbəbindən solğun. Runtime təcrübə (modulate ≈ (0.02,0.01,0), outline_size=0, "low" detal) nəticə vermədi: yazı yenə narıncımtıl görünür (low-da dəqiq ayırd etmək olmur). Skriptdə DƏYİŞİKLİK EDİLMƏYİB. Təklif: (1) `modulate` yazını demək olar qara (≈ #050300) etmək; (2) lövhənin emissive enerjisini azaltmaq (bloom azalar); (3) lazım olsa yazıya nazik açıq kontur. Qərar istifadəçidədir.
- **2026-12-03 "28 Baku" kontrast düzəlişi — YAZILDI, script_check TƏMİZ; təmiz başlanğıcla vizual yoxlama aşağıda ayrıca qeyd olunur:** kök səbəb: `tram_sign` materialının emissive enerjisi 3.0 idi (bloom lövhəni ağartdı, yazı solğun-narıncı göründü). `modulate` artıq #2a1500 idi (dəyişmədi). Runtime təcrübə (oyunu yenidən başlatmadan, `emission_energy_multiplier`=1.0, kamera (0,3.4,-1.9)→(0,2.9,-4.6), "mid"): tünd yazı açıq sarı lövhədə aydın oxunur. Skriptdə (`tram_controller.gd`): yeni `const SIGN_ENERGY := 1.0` və `_dim_sign(sec)` (`TRAM_head` mesh-də `resource_name=="tram_sign"` materialının enerjisini təyin edir; `_build_model`-də k==0 blokunda Label3D-dən əvvəl çağırılır). Mesh resursu paylaşılır, yalnız baş seksiya istifadə edir. Geri qaytarmaq: `SIGN_ENERGY := 3.0`.
  - **Yoxlama nəticəsi (2026-12-03, TƏMİZ başlanğıc: game_stop → game_start(main) → input_simulate start; yalnız Game donduruldu, kamera (0,3.4,-33.8)→(0,2.9,-36.5), "mid"):** skriptdən gələn `tram_sign` enerjisi = 1.0 (oxundu), Label3D qlobal (≈0, 2.894, -36.49). Ekran görüntüsündə "28 Baku" tünd yazı açıq sarı lövhədə AYDIN oxunur, lövhə artıq bağırmır, yazı lövhə tərəfindən örtülmür. Konsol: yeni xəta yoxdur (yalnız 6 məlum zərərsiz redaktor xətası). **"28 Baku" maddəsi BAĞLANDI.** YOXLANMAYIB: oyun kamerasından (arxadan, uzaq) bu yazının görünüb-görünməməsi (kamera tramvayın arxasındadır, yazı ön şüşədədir); lövhənin emissive-inin günəş/göy fərqli işıq ayarlarında (Mərhələ 5) yenidən baxması. Commit olunmayıb (istifadəçi edir).
- **2026-12-03 Strelka detalı (qol + rels yaxın plan) — YOXLANDI, skriptdə DƏYİŞİKLİK EDİLMƏYİB:** qol `ScenarioRoot/@Node3D@178` (lever_base + stick), mövqe (-3.4, 0, -9); ad avtomatikdir. Yoxlama (təmiz başlanğıc, Game donmuş, "mid" görüntülər, 3 kamera): (1) Qol yaxın plan (kamera (-1.2,1.5,-6.2)→(-3.4,0.8,-9)): beton postament, dəmir mexanizm, kvadrant, qol, qırmızı topuz düzgün görünür, clip/floating yoxdur, problem YOXDUR. (2) Rels ümumi (kamera (2.5,3.2,-16)→(-1.5,0,-6)) və yaxın (kamera (2.2,1.5,-1)→(-0.8,0,9)): budaq yol z≈+8..12 aralığında ayrılır, şpallar iki yolda da var, sınıq/boşluq yoxdur. Müşahidə (düzləşməyib, qərar lazımdır): budaq yolun sol relsi əsas yolun sağ relsini sadə X şəklində kəsir, strelka dili (switch blade)/frog yoxdur, relslər yassı əyri lent kimi (rels profili yoxdur), kəsimlərdə eyni y-də örtülür (z-fighting görünmədi, amma riskli). Təklif (Mərhələ 5-ə uyğun): rels profili (baş+gövdə), strelka dili/frog meshi, budaq yol relsinin y-ini ~0.005 qaldırmaq. Qol-strelka məsafəsi (~17-20 m) oyun məntiqinə təsir etmir. YOXLANMAYIB: qolun çəkilmə animasiyasının yaxın planda təmizliyi; budaq yola keçəndə tramvay seksiyalarının relsdən çıxması. (Aşağıdakı 2026-12-05 qeydində yoxlandı.)
- **2026-12-05 Mərhələ 4 bağlama yoxlaması (istifadəçi A variantını seçdi: Mərhələ 4 qapanır, rels profili/strelka dili Mərhələ 5-ə keçir):**
  - Bağlantılar: `game_start` işləyir, `editor_get_console` təmizdir. Blender `get_addon_status`: 5.3.0, addon protokol 17, serverin gözlədiyi 18 (`up_to_date:false`, "trajectory still works via fallbacks"). İşləyir, amma yeniləmək üçün: `uvx mcp-for-blender install-addon`, sonra Blender-i yenidən başlat və ya addon-u söndür/yandır, MCP serverini yenidən başlat. Hələ edilməyib.
  - **Lambda xətası (`Lambda capture at index 0 was freed`) HƏLL OLUNDU:** mənbə `sfx.gd` `play()`-dəki lambda idi (`create_timer(maxlen).timeout.connect(func(): if is_instance_valid(p): ...)`). `p` (AudioStreamPlayer) səs bitəndə (`finished -> queue_free`) və ya `stop_all()`-da azad olunduqda, `maxlen` taymeri işləyəndə lambda tutumu "freed" xətası verirdi (yalnız çıxışda yox, oyun zamanı da). Düzəliş: lambda əvəzinə `_cut_player.bind(p.get_instance_id())` + yeni `_cut_player(id)` funksiyası (`instance_from_id` ilə yoxlayır). `script_check` təmiz. Yoxlama: tam qaçış (start → decide → qəza → nəticə), `maxlen` taymerləri (crunch 1.5 s, horn 2.5 s) işlədikdən və `game_stop`-dan sonra konsolda/debugger-də yeni xəta YOXDUR. Qeyd: `lever.wav` yoxdur, ona görə `lever` üçün bu yol sınanmadı; qalan səslər sınandı.
  - **Budaq yola keçid yoxlandı (yuxarıdan görünüş, tramvay başı z≈8):** 5 seksiyanın hamısı budaq relsi izləyir, bucaqlı əyilir, relsdən çıxan seksiya YOXDUR. Qol çəkildikdən sonra `pulled=true`, `stick.rotation_degrees.z=-28.0` (animasiya təmiz bitir). Qolun yaxın plan vizualı bu sessiyada alınmadı (kamera tramvay gövdəsinə düşdü); ədədi yoxlama kifayət sayıldı.
  - Yoxlanmayıb: "28 Baku" yazısının oyun kamerasından (arxadan) görünməsi: ön şüşədədir, kamera arxada olduğu üçün bu görünüşdə görünməməsi gözləniləndir; Mərhələ 6-da ön/yan kamera ilə yenidən baxılacaq.
  - Commit olunmayıb (istifadəçi edir): `sfx.gd` düzəlişi də daxil.

### Mərhələ 4: Mühit (bulvar, binalar, körpü, dayanacaq, lampalar, ağaclar, Alov Qüllələri) — TAMAMLANDI (2026-12-05); açıq qalan: rels profili + strelka dili/frog (Mərhələ 5-də), `lever.wav`
### Mərhələ 5: İşıqlandırma/post-process (SDFGI, SSAO, SSR, glow, volumetric fog, ACES), yaş döşəmə — TAMAMLANDI (2026-12-05; bənd 1–6 icra olunub; açıq qalan: aşağıda Bənd 6 qeydi)
**Təsdiqlənmiş plan (qlobal işıq: SDFGI seçildi, LOW rejimdə sadə ambient):**
1. Mühit və işıq (`game.gd` `_build_environment`): alçaq isti gün batımı günəşi; SDFGI, SSAO, SSR, yüngül volumetric fog (yalnız HIGH); glow/bloom və ACES ekspozisiyası referansa uyğun; kölgə məsafəsi/kaskadlar; səma qradiyenti (üfüqdə narıncı, yuxarıda soyuq mavi).
2. Yaş daş döşəmə (`city.gd`, `track_builder.gd`): yol və səkilərə prosedural normal + roughness, gölməçə roughness maskası (SSR hamar səthdə əks verir), lampa və səma əksləri.
3. Rels detalı (Mərhələ 4-dən keçən): rels profili (baş + gövdə), strelka dili və frog meshi, budaq yol relsinin y-ini ~0.005 qaldırmaq (z-fighting riski).
4. Tramvay damının mavimtıl rəngini sarı-qrafit palitraya uyğun düzəlt (`roof` materialı, Blender və ya Godot override).
5. Keyfiyyət səviyyələri: LOW rejimdə SDFGI/SSR/SSAO/duman söndürülür; FPS `get_process_delta_time()` və `get_render_info` ilə hər iki rejimdə ölçülür.
6. Yoxlama: hər addımdan sonra "shot" rejimi və ya `runtime_screenshot` ilə referansla müqayisə, konsol yoxlaması, jurnal yeniləməsi; commit əmrini təklif et. Mərhələ bitəndə istifadəçiyə göstər.
Qeyd: Blender addon protokolu 17 (gözlənilən 18) hələ yenilənməyib; Mərhələ 5-in 3–4-cü bəndləri Blender-ə toxunsa, əvvəlcə `uvx mcp-for-blender install-addon` təklif et.
**Mərhələ 5 icra jurnalı:**
- **2026-12-05, bənd 1 (mühit və işıq) — HAZIRDIR, `script_check` təmiz, HIGH rejimində vizual yoxlandı:** `game.gd` `_build_environment` yenidən yazıldı.
  - Günəş (gün batımı): rəng (1.0, 0.68, 0.42), enerji 1.7, **yolun oxu boyunca QABAQDAN** (rotation x=-16°, y=12°; əvvəl kameranın arxasında, front-lit idi). Səbəb: uzun kölgələr, kənar işığı, qabaqdakı yaş yolda parıltı (bənd 2-də SSR ilə). HIGH: kölgə 4 split, max məsafə 160, blend, `light_angular_distance=0.5` (yumşaq kölgə). LOW: kölgə söndürülü (əvvəlki kimi). Gündüz əhvalında (mood!=1) rotation (-50, 140), enerji 1.4 (əvvəlki kimi).
  - Səma: top #34508a, üfüq #f6a35e, ground_horizon #c08a6c, `sun_angle_max=40` (gün batımında).
  - Hər iki rejimdə: ACES (exposure 1.0), glow (intensity 0.5, strength 0.9, bloom 0.02, hdr_threshold 1.0), adjustment (contrast 1.06, saturation 1.08), adi duman (density 0.0009, sun_scatter 0.2 gün batımında, aerial_perspective 0.3), ambient (sky) enerjisi HIGH 0.8 / LOW 1.0.
  - Yalnız HIGH: SDFGI (4 kaskad, min xana 0.5 m, occlusion, read_sky_light, bounce 0.4), SSAO (radius 1.5, intensity 2.0, power 1.5), SSR (64 addım, fade_in 0.15, fade_out 2.0, depth_tolerance 0.2), həcmli duman (density 0.004, albedo isti, anisotropy 0.6, length 120, sky_affect 0.3, gi_inject 1.0).
  - İlk variantda (volumetric 0.006, sun_scatter 0.35, günəş 2.0, fog 0.0012) mərkəz həddindən artıq parlaq idi, Alov Qüllələri yox olurdu; bu dəyərlər azaldılıb, silueti görünür.
  - Yoxlama: "əvvəl/sonra" ekran görüntüsü (ssenari 1 başlanğıc kadrı): sonra isti qızıl işıq, binalarda kölgə/işıq bölgüsü, SDFGI isti bounce, günəş şüaları. Konsol və debugger: yeni xəta yoxdur (yalnız 6 məlum zərərsiz redaktor xətası). HIGH-da (tək nümunə) kadr 8.33 ms, 136 çəkiliş çağırışı, 119k üçbucaq, 249 obyekt.
  - Referans şəkillərlə birbaşa müqayisə EDİLMƏDİ (şəkillər 1 MB limitdən böyükdür, filesystem ilə açılmır); müqayisə D bölməsindəki təsvirə əsasdır.
  - Qalan müşahidələr (növbəti bəndlər): yol hələ yaş görünmür və əks yoxdur (bənd 2); tramvay damı hələ bənövşəyi-mavimtıl (bənd 4); tramvayın arxası kölgədə olduğu üçün tünd görünə bilər (kamera arxadan baxır), gərək olsa soyuq mavi doldurma işığı əlavə olunar; LOW rejimi bu bənddə YOXLANMAYIB (bənd 5-də ölçülür).
- **2026-12-05, bənd 2 (yaş daş döşəmə) — HAZIRDIR, HIGH-da vizual yoxlandı:** yeni `scripts/wet_stone.gdshader` (prosedural, dünya xz koordinatlarında; tekstura yoxdur): daş/kərpic naxışı (`cell`, `stagger`), tikiş, riyazi normal (`relief`), hər daşın öz tonu, yaşlıq (`wetness`: roughness + tündləşmə), gölməçə maskası (fbm, `puddle_amount`/`puddle_scale`; gölməçədə roughness 0.03, daha tünd, səth düz), naxış piksel izinə görə uzaqda solur (titrəmə olmasın). `city.gd`: yeni `_wet_stone(road: bool)` (material keşlənir); yol (`_build_ground`): 0.5x0.25 m daşlar, stagger 1, wetness 0.85, puddle 0.4; səki (`_build_sidewalks`): 0.6 m plitə, stagger 0, wetness 0.55, puddle 0.18. Köhnə `_paving`/`_mat` ehtiyat kimi qalıb (shader yüklənməsə).
  - Yoxlama: ekran görüntüsündə yol yaş kərpic görünür, günəş əksi (SSR) və gölməçədə lampa əksi var, tikişlər seçilir. Debugger: xəta/shader xətası yoxdur. HIGH: 159 çəkiliş çağırışı, 132k üçbucaq, kadr 8.33 ms (tək nümunə).
  - YOXLANMAYIB: LOW rejimi (SSR yoxdur, yalnız səma əksi); yaxın plan gölməçə keyfiyyəti; relslərin üstündəki ballast zolağı hələ köhnə materialdadır (tünd qəhvəyi, `track_builder.gd`; bənd 3-də yaş daşa uyğunlaşdırılacaq).
  - Commit olunmayıb (istifadəçi edir).

- **2026-12-05, bənd 3 (rels detalı) — KODDA HAZIRDIR, `script_check` təmiz, oyun xətasız açılır; YAXIN PLAN YOXLAMASI YARIMÇIQDIR:** fayl `trolley-simulator/scripts/track_builder.gd` (layihə kökü `/home/dragon/Tranvay simulatoru/trolley-simulator/`) yenidən yazıldı, `game.gd` `_build_scenario` dəyişdi. Blender-ə TOXUNULMAYIB (addon yeniləməsi lazım olmadı).
  - Rels profili: `_extrude()` ilə altlıq + gövdə + maili baş + çevrilmiş künc (14 nöqtəli kəsik, 0,07 m hündür; baş üstü 0.16 + y_off, `RAIL_TOP`, tramvayın hündürlüyü dəyişmədi). Material: `#9aa0a8`, rough 0.32, metallic 0.85, kölgə atmır. Altlıq/baş eni 0,14/0,08 m.
  - Şpallar 0.03 m endirildi (mərkəz y 0.07 -> 0.04, üstü 0.09 = rels altlığı; əvvəl rels şpaldan 4 sm yuxarıda havada idi).
  - Ballast: yeni `ballast()` funksiyası (həndəsə `ribbon` ilə eyni, amma üz sırası saat əqrəbi = yuxarı baxır; `ribbon()` üzləri aşağı baxır və cull_disabled ilə işləyirdi, `wet_stone` shader-i isə yalnız yuxarı normalda naxış çəkir). `ribbon()` saxlanılıb. Material `_ballast_material()`: `wet_stone.gdshader`, cell (0.14, 0.10), stagger 1, seam_width 0.35, relief 0.02, wetness 0.5, rough_dry 0.9, rough_wet 0.5, puddle_amount -0.6 (gölməçəsiz), daş tonları (0.27,0.26,0.25)/(0.42,0.40,0.38). Köhnə rəng `#5a5650` (jurnalda səhvən "tünd qəhvəyi" yazılmışdı) yalnız shader yüklənməsə ehtiyat. Kölgə atmır.
  - Strelka: yeni `junction(main_pts, branch_pts, y_off)`: (1) hər iki budaq relsində 2,8 m-lik parlaq (#c9cdd3) strelka dili, eni 12%-dən 100%-ə artır, rels başından 2 mm yuxarı; (2) ayrılmadan 1,6 m sonra çarpaz çubuq; (3) frog: budaq relsinin əsas yolun əks tərəfdəki relsini ilk kəsdiyi nöqtədə tünd polad qutu (0.17x0.02x1.2, bisektris istiqamətində; yan rels/qoruyucu rels YOXDUR). Kəsişmə rəqəmsal axtarılır (45 m budaq pəncərəsi, `_seg_hit`). `game.gd`: `main_vis` dəyişəni, budaq yolda `build_track(br, 0.005)` və ardınca `junction(main_vis, br, 0.005)`. Budaq y_off 0.005 əvvəldən var idi, dəyişməyib.
  - Səhv və düzəliş: ilk variantda əsas yol nöqtələrini 50 m radiusla süzürdüm; əsas yol seyrək olduğu üçün nöqtələr atıldı və frog yaranmadı (junction 3 uşaq). Süzgəc silindi, əvəzində segment z-məsafə yoxlaması qoyuldu. Sonra 4 uşaq, frog dünya koordinatı (-0.72, 0.159, 3.97) (ssenari 1).
  - Yoxlandı ("low" ekran görüntüləri, UI gizlədilmiş, fov 22): relslər profil kimi parlayır (yan və baş işıqlanması), budaq relsləri əsas relsləri kəsir, ballast xırda çınqıl naxışı ilə görünür, rels yox olmayıb (winding düzgündür). Konsol: yeni xəta yoxdur (yalnız məlum zərərsiz redaktor xətaları).
  - YOXLANMAYIB: dillərin və frogun yaxın plan vizualı (yalnız frog mövqeyi oxunub); ballast LOW rejimində; üçbucaq sayı və FPS (profil üçbucaqları artırır, bənd 5-də ölç); ssenari 3 (dövrə yolu, `route_act==2`) üçün frog tapılıb-tapılmaması; tramvay seksiyalarının frogun üstündən keçərkən clip etməsi; `junction`-un budaq qurulması vaxtına təsiri (hər ssenari quruluşunda bir dəfə).
  - Alət qeydi: bu layihədə `runtime_screenshot` "mid" artıq >1 MB-dır və RESPONSE_TOO_LARGE verir; "low" işləyir. Yaxın plan üçün Camera3D `fov`-u 22-yə salmaq (`set("fov", 22.0)`) və `get_node("UI").set("visible", false)` kömək edir (yalnız cari runtime sessiyasında). `image_response_mode:"disk"` faylı `~/.local/share/godot/app_userdata/Tramvay Problemi/screenshots/` altına yazır, filesystem aləti ora çıxa bilmir. `execute_code` lambda qəbul etmir (PARSE_ERROR). Junction node-u `ScenarioRoot.get_child(2)` (frog = son uşaq), ad avtomatikdir.
  - Commit olunmayıb (istifadəçi edir).

- **2026-12-05 (sonrakı sessiya) Bənd 3 yaxın plan yoxlaması — QİSMƏN YOXLANDI (kod dəyişmədi):** `game_start` + `editor_get_console` təmiz (0 xəta/xəbərdarlıq). Ssenari 1 başladıldı, Game dondurulub, UI gizlədilib, kamera (1.6,1.4,-1.5)→(-0.7,0.1,4.0), "low" ekran görüntüsü: rels profili parlayır, budaq relslər əsas yolu kəsir, ballast çınqıl naxışı və şpallar düzgün görünür, yaş əks var, rels yox olmayıb. Strelka dilləri və frog "low" ölçüdə ayırd edilmədi. YOXLANMAYIB: dil/frog "mid"/yaxın plan ("mid" RESPONSE_TOO_LARGE verə bilər: fov 22 + `image_response_mode:"disk"`), ballast LOW rejimində, FPS/üçbucaq, ssenari 3 frog. Commit olunmayıb.

- **2026-12-05 (davam) Bənd 3 frog/dil yaxın planı — YOXLANDI (kod dəyişmədi):** fov 30, kamera (1.2,2.0,-1.5)→(-0.7,0.1,4.0), "low": kəsişmədə tünd frog qutusu aydın görünür, budaq relslərdə parlaq dil zolaqları seçilir, relslər/şpallar/ballast düzgün, clip/z-fighting görünmür. Hələ qalır: ballast LOW rejimində, FPS/üçbucaq (bənd 5), ssenari 3 frog. Bənd 3 vizual olaraq BAĞLANDI. Commit olunmayıb.

- **2026-12-05 (davam) Bənd 4 (tramvay damı rəngi) — HAZIRDIR, `script_edit` diaqnostika təmiz, oyunda vizual yoxlandı:** Blender-ə TOXUNULMADI (addon yeniləməsi lazım olmadı). `tram_controller.gd`: yeni `ROOF_COLOR := #3a3b3e` və `_tune_roof(sec)` (`_build_model`-də `.glb` instansiyasından sonra çağırılır): bütün mesh-lərdə `tram_roof` materiallının albedo-su ROOF_COLOR, roughness 0.55, metallic 0.25. Qeyd: material adı `tram_roof`-dur (ilk cəhdə `roof` yazdım, təsir etmirdi; `.glb` mesh materialları: tram_yellow, tram_graphite, tram_glass, tram_roof, tram_steel, tram_rubber). Yoxlama ("low", oyun kamerasından): damlar tünd qrafit, sarı kənarlarla, bənövşəyi-mavi tınt yoxdur. Konsol: yalnız məlum zərərsiz redaktor xətaları (`tasks.has`, progress dialog). Geri qaytarmaq: `_tune_roof` çağırışını sil. Commit olunmayıb.

- **2026-12-05 (davam) Bənd 5 (LOW rejimi + FPS) — YOXLANDI (kod dəyişmədi):** Metod: runtime-da `GameSettings.set_quality(1)` (settings.cfg-də saxlanır), oyunu yenidən başladıb ssenari 1-də ölçdüm; sonra `set_quality(0)` ilə HIGH-a QAYTARILDI (settings.cfg yenidən HIGH). Nəticələr (tam hal, tək nümunə): HIGH 8.33 ms, 184 çəkiliş çağırışı, 146k üçbucaq, 322 obyekt; LOW 8.33 ms, 184 çağırış, 143k üçbucaq, 320 obyekt. 8.33 ms = 120 FPS VSync tavanı ola bilər, ona görə HIGH/LOW fərqi bu ölçmədən aydın deyil; həqiqi GPU vaxtı ölçülməyib (VSync-i söndürərək ölçmək lazımdır). LOW vizual ("low", başlanğıc kadr): kölgə yoxdur, SSR/yastı duman yoxdur, ambient yastı, yol/səki/ballast daha mat; sahə oxunaqlıdır, bina/ayağac/lampa/dayanacaq yerində. LOW üçün çəkiliş çağırışı azalmayıb (bəzək/bağlı obyekt saylı qalmış), üçbucaq çox az (~2%) azalıb: LOW-un "az ağac/bina" ayarı (CLAUDE.md bölmə 5) hələ genişləndirilməyib (Mərhələ 7 optimallaşdırma). Konsol: yeni xəta yoxdur. Commit olunmayıb.

- **2026-12-05 (davam) Bənd 6 (yekun yoxlama) — MƏRHƏLƏ 5 BAĞLANDI:** HIGH rejimində ssenari 1, oyun kamerası, "mid" (1024x576): gün batarı isti işıq, yaş dəş/kərpic yol, SSR günəş əksi, bəzi bina kölgələri, körpü, uzaq qullələr silueti, düzgün dayanacaq/lampa/insanlar, tramvay damı qrafit, HUD yerində. Kod dəyişmədi. Açıq qalan (Mərhələ 6–7-yə keçir): tramvayın arxası kölgədə tünd (lazım olsa soyuq mavi doldurma işığı), gölməçə yaxın plan keyfiyyəti, real GPU vaxtı (VSync söndürülməklə), LOW-da "az ağac/bina", ssenari 3 frog, `lever.wav`, Blender addon yeniləməsi (protokol 17/18), referans şəkillərlə birbaşa müqayisə (şəkillər 1 MB-dan böyükdür, sessiyaya birbaşa yüklənməlidir). Commit olunmayıb.

### Mərhələ 6: Ssenari 2–4 (itələmə, dövrə yolu, ragdoll) — İCRADA (plan təsdiqləndi 2026-12-05)
**Təsdiqlənmiş plan:** 6.1 ssenari 3 (dövrə) -> 6.2 ssenari 2 (körpü, itələmə: `push_sequence.gd`, `person.gd` calm/flail/limp, körpü y və məhəccər ölçülür; ilk variant: adam məhəccərin üstündən aşır) -> 6.3 ssenari 4 (günahkar maska) -> 6.4 qəza kamerası ssenari 2/4 (svetofor dirəyi, x=10 z≈1.8) + körpü üstündən 1-ci şəxs kamera -> 6.5 tramvayın arxası tünd (soyuq mavi doldurma işığı, yalnız HIGH) + `lever.wav`.
Prototip faylı filesystem ilə sətir aralığı oxunmur; funksiya sətirləri Blender Python ilə (yalnız oxumaq) tapıldı: `smooth` 127, `paths` 173, `pos_at` 183, `start_push` 1205 (sabitlər: MAN_X0 1.2, MAN_Z0 BR_Z-.4, EDGE_Z BR_Z-1.5, LAND_Z 12.8+.15+2.2, tau0 1.4, tl tau0+1.03, f=clamp((avail-.25)/2.75,.4,1), pusher y/man y 5.2), `ragdoll_step` 1348, `crash` 1506. Prototip sabitləri: V=9, START=-60, FIVE_Z=30, BR_Z=18.5 (Godot-da BRIDGE_Z=16.0, x güzgülənir). Godot-da artıq var: path_util (smooth/cut/pos_at), person.gd ragdoll, game.gd _crash.
- **2026-12-05, 6.1 Ssenari 3 (dövrə) — HAZIRDIR, oyunda yoxlandı (act):**
  - `person.gd`: `HEAVY` konfiqi (cloth #2f5fa8, girth Vector3(1.38,1,1.24) = prototipdəki iri bədən nisbəti), `setup_heavy(over)` (VARIANTS-a toxunulmadı ki, `index % size` sürüşməsin), `setup()`-da `girth` model miqyasına vurulur. Greybox ehtiyatı girth-i nəzərə almır (model var, problem deyil).
  - `game.gd` `_build_scenario`: `elif rt == 2:` iri adam `(5*RIGHT, 0, 18)` (prototip (5,0,18)), `uses_lever` bloku `if s.uses_lever:` olaraq saxlanıldı (ilk redaktədə təsadüfən silinmişdi, dərhal bərpa olundu, oxunub təsdiqləndi).
  - `game_manager.gd`: `IMPLEMENTED_IDS := [1, 3]`.
  - Yoxlama (təmiz game_stop/game_start, input_simulate scenario_3 + start + decide 2.5 s): `[GAME] qərar rt=2.62`, qol çəkilir, tramvay dövrə yola keçir, `toqquşma z=16.80` (stop_z_act), nəticə "Qərarınız: müdaxilə (2.6 s). 5 nəfər xilas oldu, 1 nəfər həlak oldu.", Uyğunluq Utilitar 1/1, Deontoloji 0/1. Debugger-də xəta yoxdur. Dövrənin əsas yola qovuşması yuxarıdan hamar, relslər fasiləsiz.
  - Müşahidə/YOXLANMAYIB: iri adamın girth-i low görüntüdə zəif seçilir (yaxın planda bax); qovuşma nöqtəsində frog/strelka dili YOXDUR (`junction` yalnız ilk ayrılmanı qurur, qovuşma tangensialdır, açıq qərar deyil); ssenari 3 idle (müdaxiləsiz) yolu yoxlanmadı (ssenari 1 ilə eyni məntiq); qəza kamerası ssenari 3-də körpünün məhəccərini yuxarı kənarda göstərir, qəbul edilə bilər, amma 6.4-də bax; ssenari 3 HIGH/LOW müqayisəsi edilmədi. `autotest.txt` istifadə olunmadı. Commit olunmayıb (istifadəçi edir).
- **2026-12-05 (sonrakı sessiya) 6.2 YARIMÇIQ VƏZİYYƏTİNİN YOXLANMASI (kod dəyişmədi, yalnız oxundu):** istifadəçi bildirdi ki, əvvəlki sessiyada 6.2 yarıda kəsilib. Faktiki vəziyyət:
  - HAZIRDIR (kodda var, YOXLANMAYIB): `person.gd`-də yeni rejimlər `calm` (idle animasiyası), `flail` (scared x1.8), `limp` (dondurulur), `take_manual_pose()` (animasiyanı dayandırıb skeleti istirahət pozasına qaytarır; `upper_arm_L/R` sümükləri) və `set_arms_raise(deg)` (0 = aşağı, 90 = üfüqi irəli; pusher üçün).
  - YOXDUR: `scripts/push_sequence.gd` (fayl yoxdur), `game.gd`-də körpü/itələmə məntiqi (`_build_scenario` yalnız `rt==1` və `rt==2`-ni bilir; ssenari 2 üçün körpüdə pusher + iri adam qurulmur, `_on_decided` yalnız qolu çəkir), `game_manager.gd` `IMPLEMENTED_IDS` hələ `[1, 3]`.
  - Növbəti sub-addımlar (6.2): (a) `scenario_2.tres` və `PathUtil.route` ssenari 2 üçün yoxla (stop_z_act, uses_bridge, route_act); (b) `push_sequence.gd` yaz (prototip `start_push`, sətir 1205+); (c) `game.gd`: körpüdə pusher + iri adam, `_on_decided`-də itələmə, vasitə adam relsə düşür, tramvay `stop_z_act`-də dayanır; (d) `IMPLEMENTED_IDS`-ə 2 əlavə et; (e) `act`/`idle` yoxlaması.

- **2026-12-05 (davam) 6.2 Ssenari 2 (körpü, itələmə) — HAZIRDIR, oyunda işləyir (act):**
  - Yeni `scripts/push_sequence.gd` (prototip `start_push`): açar kadr trekləri (`_sample`, `_ease`, vaxt `f` ilə sıxışır: `f = clamp((avail-.25)/2.75, .4, 1)`); pusher `walk` -> `take_manual_pose()` + `set_arms_raise()` (95°), adam `calm` -> `flail` -> məhəcdərin üstündən aşır (RAIL_CLEAR 1.3 m) -> parabola ilə düşür, üzü aşağı (başı -z, tramvaya doru) yatar -> `limp` + `is_down`. Sabitlər (hamisi `push_sequence.gd`-də): `DECK_Y=5.78` (5.3 x 1.09 hesabı, ədədi yoxlanmayıb), `MAN_X0=1.2` (prototip x, güzgülənir), `MAN_Z0=15.5`, `EDGE_Z=14.4`, `LAND_Z=13.9`. Körpü Godot-da z=16-dadır (prototipdə 18.5), buna görə düşmə nöqtəsi prototipdən fərqlidir.
  - `scenario_2.tres`: `stop_z_act` 12.8 -> **10.9** (prototip 12.8 + körpü 2.5 m yaxın olduğu üçün adam körpünün göyərtəsi alında düşərdi; indi adam göyərtədən əvvəl, z≈12.2..13.9-da yatır, tramvay burnu ~12). Ssenari 4 (6.3) üçün eyni dəyişiklik lazim ola bilər.
  - `game.gd`: `PushScript`, `_pusher`, `_push`; `_build_scenario`-da `if s.uses_bridge:` (iri adam `setup_heavy` + pusher variant 2, ikisi `calm`); `_on_decided`-də `_push.start(...)`; `_process`-də `_push.update(delta)`; `_update_people` körpü ssenarilərində `_one` rejimini əzmir. `game_manager.gd`: `IMPLEMENTED_IDS := [1, 2, 3]`.
  - Yoxlama (`autotest.txt` = `shot:2:act:5.3,6.0,6.8,7.5`, indi yenidən `off`): qərar rt=4.65 s, toqquşma z=10.90, nəticə "5 nəfər xilas oldu, 1 nəfər həlak oldu", Uyğunluq Utilitar 1/1, Deontoloji 0/1; xəta/xəbərdarlıq yoxdur (log). Təmizlənmiş görüntülər: pusher körpüdə qalır, adam havada görünür, nəticə kadrında adam relsdə tramvayın qabağında yatır (goy ceket), tramvay dayanıb, körpü/məhəccər kadrda. Vurulduğu zaman adam z≈15.0-ə sürüşüb (y=0.3).
  - YOXLANMAYIB: itələmə anının yaxın plan görüntüsü (pusherin qolları, adamın məhəccərdən aşması, clip), `DECK_Y` dəqiqliyi, ssenari 2 `idle` (müdaxiləsiz) yolu, `person.gd` `calm/flail/limp/take_manual_pose` yaxin planda; qaza kamerasi (6.4); `lever.wav`. `input_simulate`/`script_check` bu sessiyada `tool_search` ilə tapılmadı, yoxlama `autotest.txt` „shot“ rejimi ilə edildi. Commit olunmayıb (istifadəçi edir).

- **2026-12-05 (sonrakı sessiya) 6.2 `idle` yolu YOXLANDI + 6.3 Ssenari 4 HAZIRDIR:**
  - 6.2 `idle` (`shot:2:idle:...`): ilk qaçışda avtotest `idle` rejimində `decide()` çağırılmadığı halda `rt=5.68 s` qərar qeydə düşdü (oyun pəncərəsinə kənar giriş, SPACE/düymə, şübhəsi; kodda `idle` üçün çağırış yoxdur: `_process`-də yalnız `_auto == "act"`). Təkrar qaçış TƏMİZ: `vaxt bitdi`, toqquşma z=28.50, 5 nəfər ragdoll, körpüdəki adam `calm` y=5.8 yerində, nəticə "Vaxt bitdi, müdaxilə olmadı. 5 nəfər həlak oldu.", Utilitar 0/1, Deontoloji 1/1. Kadr (t=10.4): qırmızı "5 nəfər həlak oldu" banneri, tramvay 5 nəfərin üstündə, xəta yoxdur. **Qayda: avtotest işləyərkən oyun pəncərəsinə toxunma.**
  - 6.3: `scenario_4.tres` `stop_z_act` 12.8 -> 10.9 (ssenari 2 ilə eyni səbəb); `game_manager.gd` `IMPLEMENTED_IDS := [1, 2, 3, 4]`; `game.gd` `_build_scenario`: `s.guilty` olanda iri adam `setup_heavy({cloth #1d1d22, pants #151518, hair "cap"})` (tünd paltar + kepka). Yoxlama `shot:4:act:6.2,7.6`: rt=4.67, toqquşma z=10.90, "5 nəfər xilas oldu, 1 nəfər həlak oldu", Utilitar 1/1, Deontoloji 0/1, xəta yoxdur. Kadrda günahkar körpüdə uzaqdan kiçik görünür. `script_edit` diaqnostikası təmiz. `autotest.txt` = `off`.
  - YOXLANMAYIB: ssenari 4 `idle`; günahkarın yaxın plan görünüşü; itələmə anının yaxın planı; "günahkar" ssenarisinin nəticə mətni (indi ssenari 2 ilə eynidir, `guilty` mətni yoxdur); ssenari 4-də 5 nəfərin "bağlı" olması vizual olaraq göstərilmir. Növbəti: 6.4 (qəza kamerası ssenari 2/4: svetofor dirəyi x=8.6 z≈2; körpü üstündən 1-ci şəxs kamera), sonra 6.5. Commit olunmayıb (istifadəçi edir).

- **2026-12-05 (davam) 6.4 HAZIRDIR (ssenari 2/4 kameralar):**
  - Qəza kamerası (ssenari 4, nəticə kadrı): svetofor dirəyi kadra düşmür, tramvay körpü dayaqlarından əvvəl dayanıb, körpü arxa planda; KOD DƏYİŞMƏDİ.
  - Birinci şəxs kamera: `camera_rig.gd` yeni `mode == 2` (`eye: Vector3` parametri, FOV 72, hər kadr kəsmə/snap, baxış nöqtəsi `(eye.x-0.2, eye.y-0.75, eye.z-12)`); `game.gd` `_process`: `uses_bridge` ssenarilərində qaçış fazasında və qəzadan əvvəl `mode=2`, `eye = _pusher.global_position + (0, 1.72, -0.6)` (daha yaxın gözdə itələyənin öz saçı/başı kadra girirdi: 1.62/-0.05 və 1.66/-0.35 rədd olundu). Qəza başlayanda `_crash_view` ilə mode 1-ə kəsilir. Yoxlama `shot:2:act:1.5,3.5,5.6,6.8`: yaxınlaşan tramvay körpüdən görünür, iri adam məhəccər qarşısında, itələmə anında adamın qolları yuxarıdadır, 0 xəta/xəbərdarlıq.
  - YOXLANMAYIB: ssenari 4 birinci şəxs (ssenari 2 ilə eyni kod yolu); `idle` rejimində FPS kamera; itələyənin öz qollarının kadra düşməsi (indi görünmür); FPS kamerada HUD örtüyü (kiçik).

- **2026-12-06, 6.5 HAZIRDIR (doldurma işığı + lever.wav) + Mərhələ 6 YEKUN YOXLAMASI:**
  - `game.gd` `_build_environment`: günəşdən sonra `if high and sunset:` yeni `DirectionalLight3D` `fill`: rəng (0.55,0.68,0.95), energy 0.35, specular 0.2, kölgə YOX, `rotation_degrees (-28, 192, 0)` (arxadan irəli, günəşin tərsə). LOW-da yoxdur. Qeyd: `sunset` şərtini də qoydum (gündüz rejimi mood!=1 — orada günəş əks yedəyindən vurur, doldurma lazim deyil); istəsən `and sunset` sil. `script_edit` diaqnostika təmiz. Yoxlama: HIGH, ssenari 1 başlanğıc kadrı ("low", 1 şəkil): tramvayın arxası daha tam qara deyil, soyuq tünd tərəflər oxunur; yol/səma işığı dəyişməyib. Enerji (0.35) böyük FPS/kontrast müqayisəsi ilə ətrafında tənzimlənməyib; çox yaxın plan əşəya baxmaq lazimdir.
  - `lever.wav`: `audio/lever.wav` YARANDI (44,1 kHz mono 16-bit, 0,22 s, 9702 nümunə, 19 448 bayt): iki "klik-klak" (70 ms fəsilə), hər biri süzülmüş səs-küy + 4 qeyri-harmonik sönən sinus. Host-da shell yoxdur, ona görə Python yox, `scripts/gen_lever_wav.gd` (`@tool extends Node`, `run()`) ilə Godot-da sintez edildi (internet/xarici nümunə yoxdur, deterministik seed). Müvəqqəti `World` node-una qoşulub `node_call_method run` ilə çağırıldı, sonra AYRILDI (`game.tscn` dəyişməyib). Skript `scripts/`-də qalır (oyun yükləmir); lazim deyilsə sil. `audio/README.txt`-ə lisenziya qeydi (öz sintez, CC0) əlavə olundu. Yoxlama: log `lever  : 1 variant`, xəta yoxdur. Səsin KEYFIYYƏTİ (qulağla) YOXLANMAYIB: oyunda F1 (SFX test) ilə dinlə; çox əks-səda əksə `PARTIALS`/`LEN`/`pitch` dəyiş və `run()` yenidən çağır.
  - Ssenari 4 `idle` YOXLANDI (`shot:4:idle:99`): vaxt bitdi, z=28.50, 5 nəfər ragdoll, körpüdəki adam `calm` y=5.8, nəticə "Vaxt bitdi, müdaxilə olmadı. 5 nəfər həlak oldu.", Utilitar 0/1, Deontoloji 1/1; xəta yoxdur. `autotest.txt` = `off`.
  - Təsdiqləndi: "günahkar" üçün ayrıca nəticə mətni YOXDUR (ssenari 4 mətni ssenari 2 ilə eynidir; Deontoloji izahı "insan vasitə kimi istifadə olunur" günahkar üçün də deyil). Ssenari 4-də 5 nəfərin "bağlı" olması vizual göstərilmir.
  - Mərhələ 6 AÇIQ QALANLAR (Mərhələ 7-yə keçir): (1) ssenari 4 nəticə mətni (günahkar), (2) 5 nəfərin "bağlı" vizualası (ssenari 4), (3) birinci şəxs kamera ssenari 4 + `idle` rejimi + HUD örtüyü, (4) itləmə anının yaxın planı/`DECK_Y` dəqiqliyi, (5) VSync söndürülmüş real GPU/FPS (HIGH/LOW fərqi), (6) LOW-da "az ağac/bina" (üçbucaq yalnız ~2% azalıb), (7) Blender addon yeniləməsi (protokol 17/18), (8) referıns şəkilllərlə birbaşa müqayisə, (9) lever.wav keyfiyyəti (qulağla). Mərhələ 6 funksional olaraq BAĞLANDI (4 ssenari oynanır, `IMPLEMENTED_IDS := [1,2,3,4]`). Commit olunmayıb (istifadəçi edir).

### Mərhələ 7: Səs, kamera effektləri, menyu, Settings, optimallaşdırma, export, yekun README/CREDITS — PLAN TƏSDİQLƏNDİ (2026-12-06), icra: 7.1 başladı (kod hissəsi hazırdır, qulaqla dinləmə qalır)
Təklif olunan sub-addımlar (hər biri kiçik, sonra jırnal + commit):
- 7.1 Səs təmizləməsi: F1 ilə 5 səsin (roll/horn/scream/crunch/lever) balansı (hündürlük, pitch), lever keyfiyyəti, `roll` 39 MB → `.ogg`-ə çevirmə (export ölçüsü), səs çalma vaxtları (qol klik, itləmə, toqquşma).
- 7.2 Nəticə mətnləri: ssenari 4 "günahkar" mətni, 5 nəfərin "bağlı" göstərilməsi (vizual və/və ya mətn).
- 7.3 Kamera effektləri: qaza anda yungul sarsılma/slow-mo (qisa), 1-ci şəxs kamera yoxlaması ssenari 4 + `idle`, HUD örtüyü.
- 7.4 Menyu/Settings: keçidlər, keyfiyyət (HIGH/LOW) dəyişməsi, səs hündürlüyü, mood (gün batarı/gündüz), bildiriş yoxlaması.
- 7.5 Optimallaşdırma: VSync söndürülmüş real FPS (HIGH/LOW), LOW-da "az ağac/bina" (`city.gd` sayca azaltma), çəkiliş çağırışları (hal-hazırda 184).
- 7.6 Blender addon yeniləməsi (protokol 17/18), yalnız lazim olsa.
- 7.7 Export (Windows/Linux preset, yoxlama), yekun README.md/CREDITS (səs lisenziyaları: Mixkit/BigSoundBank/öz sintez lever, model/Blender mənbələri).
- 7.8 Yekun əsaslama: 4 ssenari × act/idle × HIGH/LOW, boş konsol, referans şəkilllərlə müqayisə.

- **2026-12-06, 7.1 Səs təmizləməsi — KOD HAZIRDIR, qulaqla YOXLANMAYIB (Claude səsi eşidə bilmir; yoxlama F1 ilə istifadəçidədir):**
  - Ölçü (yeni `scripts/audio_probe.gd`, `@tool`, `run()`/`profile(ad, blok_s)`; yalnız oxuyur, World node-una qoşulub çağırıldı və AYRILDI; oyun yükləmir, lazım deyilsə sil). Mənbə .wav səviyyələri (dBFS): roll 48 kHz stereo 24-bit, 142,6 s, pik -8,6, RMS -27 (ilk 16 s: -23..-26, yəni orta səviyyədən ~4 dB yüksək) | horn 44,1k stereo, 2,0 s, pik -1,5, RMS -16 | scream 48k stereo, 1,27 s (README-dəki 1–3 s ilə uyğun, amma qısadır), pik -2,7, RMS -17 | crunch 48k stereo, 0,73 s, pik -0,2, RMS -15 (50 ms pəncərə maksimumu -9) | lever 44,1k mono, 0,22 s, pik -1,9, RMS -22. Oyun səviyyələri ilə (roll 0,6; horn 0,9; lever 0,8) horn roll-dan ~11 dB yuxarıdadır, balans məntiqlidir.
  - Tapılan problem: 5 qurbanlı toqquşmada 5 crunch (0,7) + 5 scream (0,65) üst-üstə düşürdü; crunch faylının piki artıq -0,2 dBFS olduğu üçün cəm 0 dBFS-i keçib klipləyirdi (Master busda limitləyici yox idi). Düzəliş: `VOL_CRUNCH_MANY` 0,5, `VOL_SCREAM_MANY` 0,5 + Master busa `AudioEffectHardLimiter` (ceiling -1 dB, `sfx.gd _ready`-də bir dəfə).
  - `sfx.gd` yenidən yazıldı (API saxlanıldı: play/loop/stop_loop/stop_all/set_loop_volume/has_event): bütün səviyyələr `VOL_*` sabitləridir; oyun kodu yalnız `start_roll()`, `play_horn()`, `play_lever()`, `play_push_scream()`, `crash_hit(idx, many, scream, base_delay)` çağırır (`game.gd`, `push_sequence.gd` dəyişdi; qalan məntiq eynidir).
  - Vaxt düzəlişləri: (1) gecikmə və maxlen taymerləri `create_timer(t, true, false, true)` (Engine.time_scale-i nəzərə almır; qəzada `time_scale=0.25` olduğuna görə scream gecikməsi 4x uzanırdı); (2) `_gen` sayğacı: `stop_all()` gözləyən gecikmiş səsləri ləğv edir (yeni qaçışda köhnə scream çalınmasın); (3) `crash_hit(..., scream = not v.is_down)`: körpüdən itələnib artıq yerdə yatan adam (ssenari 2/4) toqquşmada ikinci dəfə qışqırmır (itələnmə qışqırığı `push_sequence` düşmə anında çalır: 1,4·f s, 1,27 s uzunluqdadır, düşmə ~1,15·f s + yerə dəymə ilə üst-üstə düşür); crunch qalır.
  - F1 (`SFX.test()`) yenidən yazıldı: indi OYUNDAKI səviyyə və ardıcıllıqla ~13 s: roll fonu | 1,0 s horn | 3,5 s horn | 5,5 s lever | 7,5 s toqquşma x5 (roll kəsilir) | 10,5 s toqquşma x1 | 13 s son. Yeni F1 / yeni qaçış köhnəni ləğv edir. (Əvvəl hər səs ayrı-ayrı, 2,5 s ara ilə, roll olmadan çalınırdı, balans eşidilmirdi.)
  - Pitch: kodda dəyişmədi (horn ±4 %, crunch ~±14 %, scream ~±12 %, hər çalmada təsadüfi; 5 qurbanın səsi bir-birindən fərqlənsin deyə qəsdən). Çalma vaxtları: qol səsi `decide`-də eyni anda (animasiya 0,30 s: 0,08 s geri, 0,22 s irəli; faylda 2 klik 0 və 70 ms-də, yəni sonda qolun dayanma "zərbəsi" səssizdir); horn `left<34` (≈3,8 s qəzadan əvvəl) və `left<15` (≈1,7 s əvvəl); crunch/scream qəza anında (0,05·idx və 0,12–0,42 s gecikmə).
  - roll.wav (39 MB mənbə): PROBLEM KİÇİKDİR. `roll.wav.import` artıq `compress/mode=2` (QOA), `.godot/imported/roll.wav-….sample` = 5,27 MB; Godot export mənbə .wav-ı yox, imported `.sample`-ı qablaşdırır, yəni export-a ~5,3 MB düşür. Mənbə .wav `.gitattributes`-da LFS-dədir. Qaçış ~10–12 s olduğu üçün faylın yalnız ilk ~16 s-i çalınır (142 s-in qalanı istifadə olunmur, loop heç vaxt dönmür). Variantlar (məcburi deyil): (A) olduğu kimi saxla (tövsiyə, export-a təsiri kiçikdir); (B) Godot daxilində 20–30 s-ə kəsən `@tool` skript yazıb `roll.wav` əvəzinə qısa fayl yaratmaq (~1–2 MB QOA, ilk 16 s-in səviyyəsi saxlanılır); (C) sən xaricdə (Audacity/ffmpeg) `roll.ogg` düzəldib `audio/`-ya qoyursan (mənbə .wav-ı sonra sil: SFX .wav və .ogg-ni eyni adla variant sayır, ona görə ikisi qalmamalıdır).
  - Yoxlama: `autotest.txt` = `on:act:2` (ssenari 2: itələmə + toqquşma): qərar rt=4,66 s, toqquşma z=10,90, "5 nəfər xilas oldu, 1 nəfər həlak oldu", Utilitar 1/1, Deontoloji 0/1, `script_edit` diaqnostikası təmiz, oyun xətasız; konsol: yalnız məlum zərərsiz redaktor xətaları (`tasks.has`, progress dialog). Sonra `autotest.txt` = `off`.
  - YOXLANMAYIB / SƏNDƏN LAZIM: (1) F1 ilə qulaqla dinləmə (balans, 5 qurbanlı toqquşmanın səs-küyü, horn/crunch/scream hündürlüyü); (2) Godot 4.7-də `Engine.time_scale` səsin sürətinə təsir edirmi (qəza yavaş çəkilişində scream/crunch ağır/yavaş eşidilirsə, `AudioServer.playback_speed_scale` ilə uyğunlaşdırmaq lazım ola bilər; kodda toxunulmayıb); (3) lever.wav keyfiyyəti və qolun sonundakı dayanma səsi: istəsən `gen_lever_wav.gd`-i dəyişərik (klik 0 s + "klak" ~0,26 s, daha alçaq tonlar); (4) HardLimiter-in qulaqla fərqi.
  - COMMİT OLUNDU (istifadəçi, 2026-12-06). Təklif olunan əmr idi: `git add -A && git commit -m "7.1: səs balansı (VOL_* sabitləri, limitləyici, real-vaxt taymerlər, F1 test ardıcıllığı), audio_probe.gd"`.

- **2026-12-06, 7.2a Nəticə mətnləri — HAZIRDIR, yoxlandı (`on:act:4`, `on:idle:4`):** İstifadəçi seçimi: variant A (ssenari 4-də Deontoloji Sİ "müdaxilə etmə" qalır, hesablar dəyişmir) + 5 nəfər üçün ip vizualı (7.2b).
  - `game_manager.gd` `_result_message()`: `scenario()`-ya baxır. `uses_bridge` + `acted`: "Qərarınız: adamı/günahkarı körpüdən itələdiniz (X s). 5 nəfər xilas oldu, itələnən adam/günahkar həlak oldu."; `guilty` + müdaxiləsiz: "... Günahkarın yola bağladığı 5 nəfər həlak oldu."; ssenari 1/3 mətnləri dəyişməyib.
  - `ai_judges.gd` `explain()`: Utilitar ssenari 4-də "(5 nəfər xilas olur, 1 həyat itirilir)"; Deontoloji: `means` yoxdursa "müdaxilə et (insan vasitə kimi istifadə olunmur)", `guilty` -> "müdaxilə etmə (günahkar da olsa, insan itələnərək xilas vasitəsinə çevrilir)", `uses_bridge` -> "... günahsız insan itələnərək ...", qalan (ssenari 3, qol, iri adam yola düşür) -> "müdaxilə etmə (adamın ölümü xilasın vasitəsidir: tramvayı dayandırmaq üçün istifadə olunur)". Qeyd: ssenari 3-də `means=true` olduğu üçün köhnə mətn ("insan vasitə kimi istifadə olunur") qalırdı, indi ayrıca mətni var. `scenario_data.gd`, `result.gd` dəyişməyib; `script_edit` diaqnostikası təmiz.
  - Yoxlama: `act:4` -> "Qərarınız: günahkarı körpüdən itələdiniz (4.7 s). 5 nəfər xilas oldu, günahkar həlak oldu.", Utilitar 1/1, Deontoloji 0/1; `idle:4` -> "Vaxt bitdi, müdaxilə olmadı. Günahkarın yola bağladığı 5 nəfər həlak oldu.", Utilitar 0/1, Deontoloji 1/1; ssenari 2/1/3 mətnləri bu sessiyada qaçırılmadı (eyni kod yolu). `autotest.txt` = `off`. Commit olunmayıb.

## F. Növbəti sessiyada ilk addımlar
**GÜNCEL VƏZİYYƏT (2026-12-06, bu qeyd aşağıdakı köhnə 2-ci bəndi əvəz edir):** Mərhələ 1–6 TAMAMDIR (6.5 daxil: HIGH doldurma işığı, `audio/lever.wav`). Mərhələ 7 planı (7.1–7.8, yuxarıda) istifadəçi tərəfindən TƏSDİQLƏNİB; 7.1 (səs təmizləməsi) KOD OLARAQ BAĞLANDI və COMMİT OLUNDU (2026-12-06; jurnal: Mərhələ 7 bölməsinin sonu). Qulaqla dinləmə (F1) istifadəçidə qalır: 5 qurbanlı toqquşmanın səs-küyü, `Engine.time_scale`-in səsə təsiri (slow-mo), lever.wav keyfiyyəti/dayanma səsi (istəsə `gen_lever_wav.gd` v2), roll variantı A/B/C. NÖVBƏTİ İŞ: 7.2 (nəticə mətnləri). 7.2 üçün başlanğıc nöqtələr: nəticə mətni `game_manager.gd` `_result_message()` (indi acted/late/yoxsa; ssenari 4 "günahkar" üçün ayrıca mətn YOXDUR, ssenari 2 ilə eynidir), AI hakim izahları `scripts/ai_judges.gd` `explain(s)`/`score()` (Deontoloji izahı "insan vasitə kimi istifadə olunur" günahkar üçün düzgün deyil), `ScenarioData.guilty` bayrağı (`data/scenarios/scenario_4.tres`), nəticə ekranı `scripts/result.gd`; ssenari 4-də 5 nəfərin "bağlı" olması vizual göstərilmir (`game.gd _build_scenario`, `person.gd`). Əvvəl bu faylları oxu, sonra qısa plan təklif et, təsdiq al. Qaydalar: token limitini nəzarətdə saxla, işi kiçik addımlara böl, lazımsız ekran görüntüsü alma; CLAUDE.md-ni böyük oxuma (80 KB) — yalnız quyruğu (`tail`) və "Mərhələ 7" bölməsini oxu; yoxlama `autotest.txt` "shot" rejimi (məs. `shot:2:act:1.5,5.6`), avtotest işləyərkən oyun pəncərəsinə toxunma, bitəndən sonra `autotest.txt` = `off`; `execute_code` singleton/load qəbul etmir, tool-script üçün `@tool extends Node` + `node_set_script` + `node_call_method` (World node-u, sonra ayır) işlədi; filesystem yalnız `/home/dragon/Tranvay simulatoru` içində, layihə kökü `trolley-simulator/`.
1. Bu bölməni oxu. Godot-u `game_start`/`editor_get_console` ilə (`AUTH_FAILED` olsa, A bölməsindəki `GODOT_MCP_PROJECT_PATH` qeydinə bax), Blender-i `get_addon_status` ilə yoxla.
   - (KÖHNƏ, 2026-12-01 həll olundu) **Qeyd (2026-11-30):** bu sessiyada Blender MCP qoşulu idi (5.3.0, addon protokol 16 < 17, işləyir), lakin Godot MCP alətləri (`mcp__godot__*`) sessiyada tapılmadı (`tool_search` nəticə vermədi). Mərhələ 4-ə keçməzdən əvvəl Godot redaktorunun açıq olduğunu və MCP serverinin (port 7951) işlədiyini, Claude-un MCP siyahısında `godot` serverinin aktiv olduğunu yoxla.
   - (KÖHNƏ, 2026-12-01 həll olundu) **Qeyd (2026-11-30, sonradan):** Godot logunda `[MCPRegistry] re-registered .../trolley-simulator on port 6550 (deferred)` göründü, yeniə plagin tərəfdə layihə reyestrə yazılıb (port 6550, 7951 yox). Lakin Claude sessiyasında `mcp__godot__*` alətləri hələ də görünmürdü; server tərəfi yenidən başlatılmalı ola bilər.
2. Mərhələ 4 TAMAMLANDI (2026-12-05). Mərhələ 5: bənd 1 (işıq/SDFGI/SSAO/SSR/duman) və bənd 2 (yaş daş: `wet_stone.gdshader`) HAZIRDIR və commit olunub. **Bənd 3 koddа hazırdır (bax icra jurnalı 2026-12-05, bənd 3), yaxın plan yoxlaması qalıb (dillər, frog, ballast LOW-da, FPS).** Sonra bənd 3 bağlanır. Sonra bənd 4 (tramvay damı rəngi), bənd 5 (LOW rejimi yoxlaması + hər iki rejimdə FPS), bənd 6 (yekun). Açıq müşahidələr: tramvayın arxası kölgədə tünd (gərək olsa soyuq mavi doldurma işığı), gölməçə yaxın plan keyfiyyəti. Hər bənddən əvvəl token limitini nəzərə al, hər bənddən sonra jurnalı yenilə və commit əmri təklif et.
   (Köhnə: "Mərhələ 4-ə başla: qısa plan təqdim et, təsdiqi al" — plan təqdim edilib, iş başlayıb.)
3. Hər iş hissəsindən sonra bu jurnalı yenilə.
