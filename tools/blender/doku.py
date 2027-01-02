# Oyunun uçak geometrisine (geo_al.mjs çıktısı) Blender'da UV açar ve gerçekçi dokular pişirir: boya (albedo), normal
# haritası (panel, perçin, vida, kumaş kirişi ve nervür bandı), ortam gölgesi + parlaklık. Uçaklar (üçüncü argüman, modelin
# kimliği): hurricane, spitfire, bf109e, ju87b, bf110.
#   blender --background --factory-startup --python tools/blender/doku.py -- <geo.json> <çıktı klasörü>
# Çıktı: hurricane_skin.glb (aynı geometri + UV; parça adları 'solid', 'j:<eklem>'), hurricane_albedo.jpg (sRGB),
# hurricane_normal.png (teğet uzayı; three.js türev teğetine ve glTF'nin ters v'sine göre), hurricane_aos.png
# (R ortam gölgesi + dikiş kiri, G parlaklık çarpanı / 2).
# Desenler oyun ekseninde (m): x sol kanat, y yukarı, z burun. Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, hashlib, json, math, os, sys, time
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = args[0], args[1]
KIND = args[2] if len(args) > 2 else 'hurricane'
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
RES = 4096
TEX = 2048
# 4K doku (masaüstü uygulamasının Ultra'sı; dort_k.mjs sürer ve birleştirir) dört karoda pişer: tek parçada bellek 18 GB'ı aşıyordu.
# DOKU_KARO="u,v" (0 ya da 1): karo UV'nin dörtte birini 64 piksel payla kaplar, hesap yine çıkışın iki katında
KARO = tuple(int(v_) for v_ in os.environ['DOKU_KARO'].split(',')) if os.environ.get('DOKU_KARO') else None
if KARO:
    PAY = 64
    TEX = 2048 + 2 * PAY
    RES = 2 * TEX
rng = np.random.default_rng(1937)
SAAT = time.time()
if os.environ.get('DOKU_PROFIL'):
    import cProfile, pstats
    _pr = cProfile.Profile()
    _pr.enable()


def sure(ad):
    # Adımların süresi (sn)
    global SAAT
    print('SURE', ad, round(time.time() - SAAT))
    SAAT = time.time()


# DOKU_SAKLA=<klasör>: doku yerleşimi ile konum, normal, kimlik ve ortam gölgesi haritaları saklanır. Geometri ve yerleşim değişmedikçe
# sonraki pişirme onları yeniden hesaplamaz: boya denemesi yarıdan kısa sürer (uçak ya da karo başına ~0,5 GB)
SAKLI, SAKLA = {}, None
if os.environ.get('DOKU_SAKLA'):
    oz_ = hashlib.sha1(open(SRC, 'rb').read())
    yol_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"ozel_{ {'sabre': 'cl13', 'mig19pt': 'mig19', 'b29': 'tu4', 'f1': 't2', 'f104j': 'f104g'}.get(KIND, KIND)}.py")
    if os.path.exists(yol_):
        oz_.update(open(yol_, encoding='utf-8').read().split("if ADIM == 'dikis':")[0].encode())
        if 'metal_ortak' in open(yol_, encoding='utf-8').read():  # çıplak metal jetlerin ortak adımları
            oz_.update(open(os.path.join(os.path.dirname(yol_), 'metal_ortak.py'), encoding='utf-8').read().split("if ADIM == 'dikis':")[0].encode())
    os.makedirs(os.environ['DOKU_SAKLA'], exist_ok=True)
    SAKLA = os.path.join(os.environ['DOKU_SAKLA'], f"{KIND}_{RES}{'' if KARO is None else '_%d%d' % KARO}_{oz_.hexdigest()[:10]}")
    if os.path.exists(SAKLA + '_kim.npy'):  # kimlik en son yazılır: o varsa ötekiler tamdır (gölge ayrı, yoksa pişer)
        SAKLI = {k_: np.load(f'{SAKLA}_{k_}.npy') for k_ in ('uv', 'txo', 'pos', 'nrm', 'kim', 'ao') if os.path.exists(f'{SAKLA}_{k_}.npy')}
        print('SAKLI haritalar', SAKLA)
# Dört karonun yerleşimi aynıdır: ilk pişen karo karo dönüşümünden önceki köşeleri, piksel boyunu ve yüzlerin parça numarasını saklar
YER, ORTAK = None, {}
if SAKLA and KARO:
    YER = os.path.join(os.environ['DOKU_SAKLA'], f"{KIND}_{RES}_yer_{oz_.hexdigest()[:10]}")
    if not SAKLI and os.path.exists(YER + '_parca.npy'):  # parça numaraları en son yazılır
        ORTAK = {k_: np.load(f'{YER}_{k_}.npy') for k_ in ('uv', 'txo', 'parca')}
        print('SAKLI yerleşim', YER)


def sakla(**k):
    if SAKLA:
        for k_, a_ in k.items():
            np.save(f'{SAKLA}_{k_}.npy', a_)


# ---------------------------------------------------------------- geometri: üçgen çorbası → birleşik ağ, oyunun normalleri
data = json.load(open(SRC))
META = data.get('meta', {}) if isinstance(data, dict) else {}
data = data['parts'] if isinstance(data, dict) else data
# Genel yolun uçakları (2026-11-20): bölgeler META'dan (oyunun çizim satırları), boya ve ayrıntı buradaki ayarlardan.
#   scheme: plain (tek renk üst), raf (Dark Earth / Dark Green dalgalı), splinter3d (yanlar dahil kıymık), splinter2d (üstten kıymık)
#   top / camo: renkler (hex); under: alt renk; demarc: gövdede üst rengin indiği normal y sınırı (alçak = -0,5)
#   cowl: bu z'nin önü motor kaportası (Dzus vidaları; cowl_color ayrı renk); wood: ahşap gövde (perçin ve çerçeve yok)
#   fabric: kumaş kaplı kumanda yüzeyleri (ail, elev, rud, flap); spec: boya parlaklığı; walk_both: iki kanat kökünde basma yeri
#   le: hücum kenarı şeridi (le_span: açıklık oranı aralığı, yoksa dış kanat 0,42–0,86; le_w: veter oranı, yoksa 0,07); band: gövde bandı
#   (band_w: yarı genişlik, m; band_z: bandın ortası, yoksa yatay kuyruğun 0,45 m önü); antiglare: (z0, z1, renk), antiglare_ny: yüzey normalinin y eşiği (yoksa 0,35; büyüdükçe şerit daralır)
#   blotch: (renk, sıklık 0..1): boyanın üstüne benek (üst yüzler ve yanlar)
STYLES = {
    # I-16 tip 27 (1939–40): üst ve gövde yanları AII yeşil (kaporta ve göbek de), altı açık mavi; ahşap (kontrplak) gövde, dış
    # kanatların ön kirişten gerisi ve kumanda yüzeyleri kumaş (nervür bantları); çok yıpranmış servis boyası, kaportada iri dökülmeler
    'i16': dict(scheme='plain', top=0x5F763B, under=0x93B2C4, demarc=-0.45, cowl=0.62, cowl_color=0x5F763B, spinner=0x5F763B, wood=True,
                fabric=('ail', 'elev', 'rud', 'flap'), fabric_aft=0.2, fabric_x0=1.6, rib=0.22, spec=0.26, wear=0.7, cowl_wear=0.8),
    # A6M2 Model 21: her yeri ameiro (parlak gri-yeşil), motor kaportası mavi-siyah; kumaş kaplı kumanda yüzeyleri
    'a6m': dict(scheme='plain', top=0xB5B096, under=0xB5B096, demarc=-2, cowl=1.25, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.42),
    # A6M5 Model 52: üstte donanma koyu yeşili, altı gri-yeşil; siyah kaporta, iç kanat hücum kenarında sarı tanıma şeridi
    'a6m5': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=1.25, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3,
                 le=0xD8A23A, le_span=(0.09, 0.6), le_w=0.04),
    # D3A1 (Pearl Harbor dönemi): bütünüyle ameiro gri-yeşil, kaporta mavimsi siyah
    'd3a': dict(scheme='plain', top=0xB5B096, under=0xB5B096, demarc=-2, cowl=1.2, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.42),
    # Ki-43-I (1942, 64. Sentai düzeni): üst ordu koyu yeşili, alt gri-yeşil; kaportanın üstünde mavi-siyah parlama önleyici,
    # kanat hücum kenarının iç yarısında sarı tanıma şeridi, kuyruğun önünde beyaz muharebe bandı, göbek kırmızımsı kahve
    'ki43': dict(scheme='plain', top=0x3F4A33, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=0.87, fabric=('ail', 'elev', 'rud'), spec=0.3,
                 antiglare=(-0.08, 1.66, 0x1E2228), antiglare_ny=0.78, le=0xD8A23A, le_span=(0.13, 0.5), le_w=0.04, band=0xE6E6DE, band_w=0.1, spinner=0x6B3A2C),
    # Ki-61-I (Yeni Gine 1943): çıplak metal üstüne sık koyu yeşil benek, altı çıplak metal; burnun üstünde siyah parlama önleyici,
    # kanat hücum kenarının iç yarısında sarı tanıma şeridi; kumaş kaplı kumanda yüzeyleri
    # Ki-51 (1942–43): üst ordu koyu yeşili, alt gri-yeşil, kaporta koyu; kanat hücum kenarının iç yarısında sarı tanıma şeridi
    'ki51': dict(scheme='plain', top=0x3F4A33, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=1.02, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3,
                 le=0xD8A23A, le_span=(0.12, 0.45), le_w=0.04),
    'ki44': dict(scheme='plain', top=0x3F4A33, under=0xB4B8B6, demarc=-0.3, soft_demarc=True, cowl=0.56, fabric=('ail', 'elev', 'rud'), spec=0.35,
                 antiglare=(-0.74, 1.69, 0x1E2228), antiglare_ny=0.8, le=0xD8A23A, le_span=(0.12, 0.5), le_w=0.04),
    'ki61': dict(scheme='metal', demarc=-2, spec=0.5, blotch=(0x3A4630, 1.0), fabric=('ail', 'elev', 'rud'),
                 antiglare=(-0.05, 2.17, 0x1E2228), antiglare_ny=0.8, le=0xD8A23A, le_span=(0.1, 0.48), le_w=0.04),
    # Ki-84 (1944 fabrika boyası): üst koyu zeytin, alt gri-yeşil; burnun üstünde siyah parlama önleyici, sarı hücum kenarı şeridi
    # J2M3 Raiden (Donanma): üst koyu yeşil, alt açık gri; kaporta mavi-siyah, kanat kökü hücum kenarında sarı tanıma şeridi
    'j2m': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.35, soft_demarc=True, cowl=0.68, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3,
                le=0xD8A23A, le_span=(0.12, 0.55), le_w=0.04),
    'n1k2': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.5, soft_demarc=True, cowl=0.8, fabric=('ail', 'elev', 'rud'), spec=0.3,
                 le=0xD8A23A, le_span=(0.1, 0.48), le_w=0.04),
    'ki84': dict(scheme='plain', top=0x4F4D36, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=0.9, fabric=('ail', 'elev', 'rud'), spec=0.3,
                 antiglare=(-0.65, 2.04, 0x1E2228), antiglare_ny=0.8, le=0xD8A23A, le_span=(0.12, 0.5), le_w=0.04),
    # Blenheim IV (1940–41, gündüz bombardımanı): üst Dark Earth / Dark Green, altı Sky; gövdede ayrım alçakta, kaportada ortanın
    # biraz altında, burnun camın altındaki kısmı Sky; yıpranmış boya, basma yeri yalnız sol kanat kökünde (siyah)
    'blenheim': dict(scheme='raf', camo=(0x66523A, 0x435038), under=0xC4C8A4, demarc=-0.45, ndemarc=-0.15, fabric=('ail', 'elev', 'rud'), wear=0.35),
    # RAF 1941 sonrası gündüz avcısı: Ocean Grey / Dark Green, Medium Sea Grey alt, Sky göbek ve gövde bandı, sarı hücum kenarı
    'typhoon': dict(scheme='raf', camo=(0x6C7276, 0x435038), under=0x9DA3A6, demarc=-0.1, cowl=0.4, fabric=('elev', 'rud'), band=0xC4C8A4, spinner=0xC4C8A4, le=0xD8A23A),
    # Tempest V (1944): Typhoon'unkiyle aynı gündüz avcısı boyası; kaporta yakıt deposu bölmesinin önünden (motor 0,56 m önde);
    # sarı hücum kenarı dış topun hemen dışından elips ucun kıvrımına dek
    'tempest': dict(scheme='raf', camo=(0x6C7276, 0x435038), under=0x9DA3A6, demarc=-0.1, cowl=0.95, fabric=('elev', 'rud'), band=0xC4C8A4, spinner=0xC4C8A4, le=0xD8A23A,
                    le_span=(0.47, 0.97)),
    # Whirlwind Mk I (1941 ağustosundan gündüz avcısı): Ocean Grey / Dark Green, Medium Sea Grey alt, Sky göbekler ve gövde
    # bandı (dikey kuyruğun hemen önünde; yatay kuyruk yüksekte), dış kanatta sarı hücum kenarı
    'whirlwind': dict(scheme='raf', camo=(0x6C7276, 0x435038), under=0x9DA3A6, demarc=-0.1, band=0xC4C8A4, band_z=-5.05, spinner=0xC4C8A4,
                      le=0xD8A23A, le_span=(0.38, 0.9), walk_both=True),
    # Beaufighter Mk VIC (Akdeniz filoları): çöl boyası Dark Earth / Middle Stone, Azure Blue alt (yanların alt üçte biri);
    # kumaş kaplı irtifa ve yön dümenleri
    'beaufighter': dict(scheme='raf', camo=(0x66523A, 0xA98C5C), under=0x6F93B8, demarc=-0.35, fabric=('elev', 'rud'), walk_both=True),
    # Hornet F.3 (Malaya, 1951–55): High Speed Silver boya her yerde; gövde ahşap monokok (perçinsiz, kontrplak dalgası: cowl
    # gövdenin önünde, bütün gövde ahşap sayılır), kanadın üst yüzü ahşap, alt yüzü Redux ile yapıştırılmış alüminyum (perçin yok);
    # metal motor kaportaları nacelle kuralıyla (Dzus vidaları)
    'hornet': dict(scheme='plain', top=0xB0B4B6, under=0xB0B4B6, demarc=-2, spec=0.42, cowl=3.2, wood=True, wood_wing=True, walk_both=True),
    # Mosquito FB.VI: ahşap gövde ve kanat; Ocean Grey / Dark Green, Medium Sea Grey alt
    'mosquito': dict(scheme='raf', camo=(0x6C7276, 0x435038), under=0x9DA3A6, demarc=-0.1, wood=True, wood_wing=True, fabric=('elev', 'rud'), walk_both=True),
    # Lancaster: üst Dark Earth / Dark Green, yanlar, altlar ve dikey kuyruklar Night (ayrım yüksekte); naselin yanları da Night,
    # kamuflaj yalnız üstünde (egzoz örtüsünün üstünden). Mat gece boyası, yıpranmış servis boyası. Kuyruk bayrağı (C tipi,
    # 24 × 27 inç) yalnız dikey kuyrukların dış yüzünde, yatay kuyruk hizasında
    'lancaster': dict(scheme='raf', camo=(0x66523A, 0x435038), under=0x232427, demarc=0.45, ndemarc=0.65, fin_upper=0.0, walk_both=True, spec=0.2, wear=0.3,
                      fin_flash=(0.455, 1.145, -7.775, -7.165, False), fin_face=True),
    # Halifax B Mk III: Lancaster'la aynı gece düzeni (üst Dark Earth / Dark Green, yanlar, altlar ve dikey kuyruklar Night);
    # naselin yanları ve hava kanalları da Night. 640. Filo'nun 1945 gündüz akınları işareti: dikey kuyrukların sabit kısmında
    # siyah-sarı dama (B.III Series II; Gunston), C tipi kuyruk bayrağı damanın iki sırasında, iki yüzde. Yıpranmış servis boyası
    'halifax': dict(scheme='raf', camo=(0x66523A, 0x435038), under=0x232427, demarc=0.45, ndemarc=0.45, fin_upper=0.0, walk_both=True, spec=0.2, wear=0.4,
                    fin_check=(-0.312, 3.45, -10.53, -9.6, 3, 0x232427, 0xD8B63C), fin_flash=(1.858, 2.478, -10.53, -9.6, True), fin_face=True),
    # Sea Fury FB.11: Extra Dark Sea Grey üst yarı, Sky yanların altı ve altlar
    # Kore (1950–53): ayrım yüksekte (sırt ve kanat üstleri), dikey kuyruk da Sky; kanatlarda ve arka gövdede siyah-beyaz tanıma
    # şeritleri, kanat köklerinde siyah basma yeri, egzozun arkasında isli levha, kanat katlama dikişi
    'seafury': dict(scheme='plain', top=0x434B50, under=0xC4C8A4, demarc=0.72, pos_demarc=0.5, cowl=-0.15, fin_upper=0.0, wear=0.4,
                    stripes=((2.79, 4.49), (-5.45, -3.42)), walkway=(0.70, 1.07), exh_panel=(0.60, 0.435, 0.48, -0.27, 0.42), fold=2.64),
    # Alman bombardıman ve pike: RLM 70 / 71 kıymık, RLM 65 alt
    'ju87d': dict(scheme='splinter3d', camo=(0x3B4737, 0x505C42), under=0x9FB4C4, demarc=-0.05, cowl=0.6, cell=1.7, walk_both=True, spats=(1.46, -2.02)),
    # Hs 129 B-2 (Doğu Cephesi): kıymık desen, kuyruğun önünde sarı gövde bandı; burnun ucu ve kanat uçlarının altı sarı (aşağıda)
    'hs129': dict(scheme='splinter3d', camo=(0x3B4737, 0x505C42), under=0x9FB4C4, demarc=-0.1, ndemarc=-0.45, cell=1.8, walk_both=True, band=0xD8B43A, band_w=0.25),
    # Hs 123 A-1: iki renk, üstte RLM 70, altta RLM 65 (kıymık desen yok); kanatların arka kirişten sonrası, kumanda yüzeyleri kumaş;
    # tozlukların yanları üst renk; yıpranmış servis boyası
    'hs123': dict(scheme='plain', top=0x3B4737, under=0x9FB4C4, demarc=-0.3, cowl=0.69, fabric=('ail', 'elev', 'rud'), fabric_aft=0.64,
                  spars=(0.22, 0.64), rib=0.28, spec=0.32, wear=0.45, walk_both=True, spats=(1.12, -1.62), pos_demarc=-0.45),
    # He 112 B (1938, İspanya'daki B serisi gibi): üst ve yanlar savaş öncesi açık gri RLM 63, altı RLM 65; gövdede ayrım alçakta,
    # kaporta kanadın hücum kenarına dek (Dzus vidaları); hafif yıpranmış
    'he112': dict(scheme='plain', top=0x9C9D8A, under=0x9FB4C4, demarc=-0.4, cowl=0.75, spec=0.34, wear=0.25),
    # He 111 H-3 (1940): boyası el yazması dalda (LEGACY); yalnız yıpranmış servis boyası buradan
    'he111': dict(wear=0.4),
    # Ju 88 A-4 (Doğu cephesi, 1942): RLM 70 / 71 kıymık, RLM 65 alt; gövdede sarı cephe bandı (fotoğraflar), yıpranmış
    'ju88': dict(scheme='splinter3d', camo=(0x3B4737, 0x505C42), under=0x9FB4C4, demarc=-0.5, ndemarc=-0.4, cell=2.0, walk_both=True, band=0xD8B43A, band_w=0.3, band_z=-3.13, wear=0.4),
    # Do 217 E-2 (1941–42, gündüz bombardımanı): RLM 70 / 71 kıymık, RLM 65 alt; gövdede ayrım alçakta, hafif yıpranmış
    'do217': dict(scheme='splinter3d', camo=(0x3B4737, 0x505C42), under=0x9FB4C4, demarc=-0.55, ndemarc=-0.45, cell=2.2, walk_both=True, wear=0.3),
    # He 177 A-5 (1943–44): RLM 70 / 71 kıymık, RLM 65 alt; büyük uçak: kıymık hücresi geniş, gövdede ayrım alçakta, hafif yıpranmış
    'he177': dict(scheme='splinter3d', camo=(0x3B4737, 0x505C42), under=0x9FB4C4, demarc=-0.5, ndemarc=-0.4, cell=2.8, walk_both=True, wear=0.3),
    # Me 410 A-1 (1943–44; RAF Müzesi'ndeki Me 410 A-1/U2 gibi): üstte RLM 74 / 75 püskürtme, alt ve yanlar RLM 76, yanlarda ve
    # dikey kuyrukta 74/75 benekleri; gövdede ve naselde ayrım yüksekte, göbek siyah-yeşil (RLM 70), hafif yıpranmış
    'me410': dict(scheme='soft', camo=(0x4A5158, 0x6F7276), under=0xB7C4CC, demarc=0.4, ndemarc=0.35, sy=0.0, feather=0.06, cell=1.5,
                  fin_upper=0.0, mottle=(0x4A5158, 0x6F7276), spinner=0x2B3329, walk_both=True, wear=0.3),
    # Sovyet AMT püskürtme: Il-2 (arka gövde ahşap), Pe-2, Il-10; Yak-3 ve La-7 ahşap
    'il2': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.25, cowl=0.3, wood_aft=-1.2, cell=1.9, feather=0.14),
    'il2m3': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.25, cowl=0.3, wood_aft=-1.2, cell=1.9, feather=0.14),
    'pe2': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.3, cell=2.0, feather=0.14, walk_both=True),
    'il10': dict(scheme='soft', camo=(0x6F7F8A, 0x4C565D), under=0x93B2C4, demarc=-0.25, cowl=0.3, cell=1.8, feather=0.14),
    'yak1': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.25, cowl=0.4, wood_aft=-1.85, wood_wing=True, cell=1.6, feather=0.14, fabric=('ail', 'elev', 'rud')),
    # MiG-3 (1941): düz AII yeşili üst, AMT-7 açık mavi alt; ahşap dış kanat ve arka gövde (kokpitin arkası)
    # Il-4: AMT-4 / AMT-6 yaz boyası, altı AMT-7; dümenler kumaş
    'il4': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.3, cell=2.2, feather=0.14, fabric=('ail','elev','rud'), walk_both=True),
    # F4F-4: 1942 donanma boyası, mavi gri üst ve açık gri alt, yumuşak geçiş; kanat köklerinde koyu basamak şeridi
    'f4f': dict(scheme='plain', top=0x5C6F83, under=0xC7C9C4, demarc=-0.15, soft_demarc=True, cowl=0.95, fabric=('ail', 'elev', 'rud'), walk_both=True),
    # A-20G: 1943 Ordu Hava Kuvvetleri boyası, zeytin yeşili üst ve nötr gri alt, yumuşak geçiş; yıpranma; egzoz ağızlarının
    # gerisinde yalnız nacelle yanlarında, üst ve alt çiftin hizasında birer is şeridi (dış ve iç yan; |x| o yükseklikteki yan,
    # pişmiş modelden ölçüldü), akış boyunca çizgili ve koyu (zeytin yeşilinin üstünde soluk kalıyordu)
    'a20': dict(scheme='plain', top=0x4B4C35, under=0x8E9090, demarc=-0.35, soft_demarc=True, fabric=('elev', 'rud'), walk_both=True, wear=0.35,
                exh=((3.32, -0.22, 1.15, 2.0, 0.22, 1.25, 0.14), (3.27, -0.78, 1.15, 2.0, 0.22, 1.25, -0.44),
                     (1.85, -0.22, 1.15, 2.0, 0.22, 1.25, 0.14), (1.90, -0.78, 1.15, 2.0, 0.22, 1.25, -0.44)), exh_wing=False,
                exh_mix=1.0, exh_streak=0.5),
    # Pe-8: Il-4 ile aynı yaz boyası; büyük uçakta lekeler daha iri
    'tu2': dict(scheme='soft', camo=(0x4D5932, 0x7E5438, 0x6F7F8A), camo_w=(0.4, 0.3, 0.3), under=0x93B2C4, demarc=-0.3, ndemarc=-0.3, cell=2.4, feather=0.14, fabric=('ail','elev','rud'), walk_both=True),
    'pe8': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.3, cell=3.0, feather=0.14, fabric=('ail','elev','rud'), walk_both=True),
    # LaGG-3: 1942 yaz boyası; motor kaportası metal, kokpitten geriye gövde ve kanat ahşap (delta kontrplak)
    'lagg3': dict(scheme='soft', camo=(0x4D5932, 0x363634), under=0x93B2C4, demarc=-0.3, cowl=-0.35, wood_aft=-0.45, wood_wing=True, cell=1.6, feather=0.14, fabric=('ail', 'elev', 'rud')),
    'mig3': dict(scheme='plain', top=0x56653A, under=0x93B2C4, demarc=-0.3, soft_demarc=True, cowl=-0.2, wood_aft=-2.0, wood_wing=True, fabric=('ail', 'elev', 'rud'), spec=0.28),
    # Yak-9P: çıplak metal (tümüyle metal kanat); yükseklik ve yön dümenleri kumaş
    'yak9': dict(scheme='metal', demarc=-2, spec=0.55, fabric=('elev', 'rud')),
    'yak3': dict(scheme='soft', camo=(0x6F7F8A, 0x4C565D), under=0x93B2C4, demarc=-0.25, cowl=0.4, wood=True, wood_wing=True, cell=1.6, feather=0.14, fabric=('elev', 'rud')),
    # La-5FN: AMT-11 / AMT-12 gri iki ton, altı AMT-7; burun halkası ve göbek alayın sarısı (nose_col: bu z'nin önü)
    'la5fn': dict(scheme='soft', camo=(0x6F7F8A, 0x4C565D), under=0x93B2C4, demarc=-0.25, cowl=0.94, wood=True, wood_wing=True, cell=1.6, feather=0.14,
                  fabric=('elev', 'rud'), nose_col=(1.7, 0xD8AE2E), spinner=0xD8AE2E),
    'la7': dict(scheme='soft', camo=(0x6F7F8A, 0x4C565D), under=0x93B2C4, demarc=-0.25, cowl=1.1, wood=True, wood_wing=True, cell=1.6, feather=0.14, fabric=('elev', 'rud')),
    # ABD ordusu: zeytin yeşili üst, nötr gri alt, püskürtme ayrım
    'p40': dict(scheme='plain', top=0x4B4C35, under=0x8E9090, demarc=-0.25, soft_demarc=True, cowl=0.25, fabric=('elev', 'rud')),
    'd4y': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=1.72, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3),
    'b6n': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=0.65, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3, walk_both=True),
    'b5n': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, cowl=1.55, cowl_color=0x1E2228, fabric=('ail', 'elev', 'rud'), spec=0.3, walk_both=True),
    # Ki-21-Ic (Çin, 1940–41): her yeri ordu gri-yeşili (hairyokushoku); kumaş kaplı kumanda yüzeyleri
    # Ki-67-I (1944–45): ordunun koyu yeşili, altı gri-yeşil; iç kanadın hücum kenarında sarı tanıma şeridi
    'ki67': dict(scheme='plain', top=0x3F4A33, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, fabric=('elev', 'rud'), spec=0.3, walk_both=True, le=0xD8A23A, le_span=(0.06, 0.54), le_w=0.05),
    'ki21': dict(scheme='plain', top=0xA9AD9A, under=0xA9AD9A, demarc=-2, fabric=('ail', 'elev', 'rud'), spec=0.3, walk_both=True),
    # Ki-45 Kai Ko (1942): çıplak metal, burnun ve kaportaların üstünde mavi-siyah parlama önleyici; kumaş kaplı kumanda yüzeyleri
    # Ki-102b: geç dönem ordu boyası, üstü kahverengi (茶褐色), altı gri; iç kanatta sarı tanıma şeridi
    'ki102': dict(scheme='plain', top=0x5C4632, under=0xA9AD9A, demarc=-0.3, soft_demarc=True, fabric=('ail', 'elev', 'rud'), spec=0.3, walk_both=True, le=0xD8A23A, le_span=(0.06, 0.4), le_w=0.05),
    'ki45': dict(scheme='metal', demarc=-2, spec=0.5, fabric=('ail', 'elev', 'rud'), antiglare=(1.25, 2.7, 0x1E2228), antiglare_ny=0.8, walk_both=True),
    'g4m': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.35, ndemarc=-0.4, soft_demarc=True, fabric=('ail', 'elev', 'rud'), spec=0.3, walk_both=True),
    # B-25J-1: çıplak metal; zeytin yeşili parlama önleyici burnun üstünde (ön camdan cama dek) ve kaportaların iç üst yanında
    # (nac_glare: z0, z1; üstten içe 125°'ye dek); yıpranmış servis yüzeyi; egzoz yığınlarının gerisinde nacelle yanında ve kanadın
    # üstünde is (exh)
    'b25': dict(scheme='metal', demarc=-2, spec=0.55, fabric=('elev', 'rud'), walk_both=True, antiglare=(5.68, 6.33), nac_glare=(3.0, 4.36), wear=0.25,
                exh=((3.74, -0.35, 3.45, 2.6, 0.5), (2.18, -0.35, 3.45, 2.6, 0.5))),
    # ABD çıplak metal: zeytin yeşili parlama önleyici (P-47 burnun üstü, A-26 ve B-17 kokpit önü, P-38 gövde burnu)
    'p47': dict(scheme='metal', demarc=-2, cowl=0.9, spec=0.55, antiglare=(-0.53, 2.4)),
    'p38': dict(scheme='metal', demarc=-2, spec=0.55, antiglare=(2.1, 4.5)),
    'a26': dict(scheme='metal', demarc=-2, spec=0.55, antiglare=(3.5, 5.0), walk_both=True),
    'b17': dict(scheme='plain', top=0x4B4C35, under=0x8E9090, demarc=-0.35, soft_demarc=True, fabric=('ail', 'elev', 'rud'), walk_both=True),
    'b29': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='tu4', chip=False, jet=True),  # B-29 ve Tu-4 aynı model, aynı reçete (2026-12-31)
    'tu4': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='tu4', chip=False, jet=True),
    # ABD donanması: SBD-3 mavi-gri / açık gri; SB2C üç ton; F6F, F4U, F8F, AD-4 baştan sona parlak lacivert
    'sbd': dict(scheme='plain', top=0x5C6F83, under=0xC7C9C4, demarc=-0.15, soft_demarc=True, cowl=1.3, fabric=('elev', 'rud')),
    'sb2c': dict(scheme='plain', top=0x2D3B58, sides=0x50637C, under=0xE2E3DE, demarc=0.45, sdemarc=-0.45, cowl=1.0, fin_upper=0.0),
    'f6f': dict(scheme='plain', top=0x22304A, under=0x22304A, demarc=-2, cowl=1.0, spec=0.5),
    'f4u': dict(scheme='plain', top=0x22304A, under=0x22304A, demarc=-2, cowl=0.9, spec=0.5, wear=0.75, cowl_wear=0.35,
                walkway=(1.62, 1.82, -0.15), walk_both=True, fold=2.25, fin_cap=(1.84, 2.19, 0.15, -4.888, 0.8, -0.3166)),
    'f8f': dict(scheme='plain', top=0x22304A, under=0x22304A, demarc=-2, cowl=1.2, spec=0.5),
    'ad4': dict(scheme='plain', top=0x22304A, under=0x22304A, demarc=-2, cowl=0.9, spec=0.5),
}
# Jetler (kanat WingOpts'tan, nacelle NX/NY profilinden; geo_al)
STYLES.update({
    # Me 262 (A-1a ve U4): üstte RLM 81 / 82 püskürtme, gövde ve nacelle yanları ile dikey kuyruk RLM 76 üstünde sık 81/82 benekleri
    'me262': dict(scheme='soft', camo=(0x5C5644, 0x4B5B3C), under=0xB7C4CC, demarc=0.35, ndemarc=0.35, sy=0.0, feather=0.06, cell=1.4,
                  fin_upper=0.0, mottle=(0x5C5644, 0x4B5B3C)),
    # He 162 A-2 (1945): baştan sona düz açık gri, yarı mat (kullanıcının görselleri, 2026-12-22 kararı; eskiden 81/82 üstü, 76 yanlar);
    # kanat ahşap (perçinsiz kontrplak); gövde ve kaporta dikişleri gerçek yerlerinde (aşağıda he162 bloğu: frame 99 genel çerçeveleri kapatır)
    'he162': dict(scheme='plain', top=0x9FA2A1, under=0x9FA2A1, demarc=-2, spec=0.38, wood_wing=True, wear=0.3, frame=99),
    'ar234': dict(scheme='soft', camo=(0x5C5644, 0x4B5B3C), under=0xB7C4CC, demarc=0.3, ndemarc=-0.1, sy=0.0, feather=0.06, cell=1.6, walk_both=True),
    # Meteor F.3: Ocean Grey / Dark Green, Medium Sea Grey alt, Sky gövde bandı, sarı hücum kenarı
    # Meteor F.8: yüksek hız gümüşü (1950–55), burunda parlama önleyici yok
    'meteor8': dict(scheme='metal', demarc=-2, spec=0.5),
    # Attacker (Fleet Air Arm, 1951–54): Extra Dark Sea Grey üst, Sky yanlar, alt ve dikey kuyruk; ayrım gövde yanının üst üçte birinde
    'attacker': dict(scheme='plain', top=0x434B50, under=0xC4C8A4, demarc=0.1, fin_upper=0.0),
    'meteor': dict(scheme='raf', camo=(0x6C7276, 0x435038), under=0x9DA3A6, demarc=-0.1, ndemarc=-0.1, band=0xC4C8A4, le=0xD8A23A, walk_both=True),
    # Vampire FB.5: Dark Green / Dark Sea Grey üst, PRU Blue alt
    'vampire': dict(scheme='raf', camo=(0x435038, 0x525C60), under=0x5A7389, demarc=0.0, ndemarc=0.0),
    # Canberra B.2: Slate Grey / Dark Green üst, Night alt ve gövde yanlarının altı
    'canberra': dict(scheme='raf', camo=(0x5C6468, 0x435038), under=0x232427, demarc=0.0, ndemarc=-0.1, cell=2.2, walk_both=True),
    # Çıplak metal: F-86F, F-84G, F-80C (ön camın önünde zeytin yeşili parlama önleyici), Il-28
    # F-86F: CL-13 ile aynı gövde ve reçete (ozel_cl13.py'de US)
    'sabre': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='cl13', chip=False, jet=True),
    'f84': dict(scheme='metal', demarc=-2, spec=0.55, antiglare=(2.98, 4.6)),
    'p80': dict(scheme='metal', demarc=-2, spec=0.55, antiglare=(2.48, 4.6)),
    # Il-28 (Sovyet ve Doğu Alman; 2026-12-27'de baştan): dikiş, levha tonu, yazı ve kir ozel_il28.py'den
    'il28': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='il28', chip=False),
    # Ar 234 C-3: savaşın son ayları, 81/82 üstü 76; nacelle ayrımı motor ekseninin biraz altında
    'ar234c': dict(scheme='soft', camo=(0x5C5644, 0x4B5B3C), under=0xB7C4CC, demarc=0.3, ndemarc=-0.15, sy=0.0, feather=0.06, cell=1.5, walk_both=True),
    # B-57B: Güneydoğu Asya üç tonu (FS 30219 ten, 34102 orta yeşil, 34079 koyu yeşil), gece taarruzu için siyah alt; ayrım
    # gövde yanının alt üçte birinde (NMUSAF fotoğrafı)
    'b57b': dict(scheme='raf', camo=(0x9B8565, 0x5E6A40, 0x3F4835), camo_w=(0.38, 0.34, 0.28), under=0x222325, demarc=-0.3, ndemarc=-0.25, cell=2.6, walk_both=True),
    # B-66B: çıplak metal; dikiş, levha tonu, yazı ve kir ozel_b66.py'den
    'b66': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='b66', chip=False, jet=True),
    # ---- ABD, 1949–1959 (2026-12-25)
    # F9F-2
    'f9f': dict(scheme='plain', top=0x2B3F56, under=0x2B3F56, demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f9f'),
    #
    # F-84F
    'f84f': dict(scheme='plain', top=0xB3B9B2, under=0xB3B9B2, demarc=-2, spec=0.5, frame=99, spars=(), rib=99, ozel='f84f'),
    #
    # A-4B
    'a4': dict(scheme='plain', top=0xBDBCB2, under=0xE4E4DE, demarc=-0.1, spec=0.5, frame=99, spars=(), rib=99, ozel='a4'),
    #
    # F-104A
    'f104': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f104', chip=False),
    #
    # F-104G (Batı Almanya)
    'f104g': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f104g', chip=False, jet=True),
    # F-104J: aynı gövde ve aynı reçete; işaret, yazı ve uyarılar Japonya'nınki (ozel_f104g.py JPN)
    'f104j': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f104g', chip=False, jet=True),
    #
    # MiG-19S (Doğu Almanya): çıplak metal
    'mig19': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='mig19', chip=False, jet=True),
    'mig19pt': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='mig19', chip=False, jet=True),
    'mig17': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='mig17', chip=False, jet=True),
    'mig21': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='mig21', chip=False, jet=True),
    'su7b': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='su7b', chip=False, jet=True),
    'yak23': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='yak23', chip=False, jet=True),
    'yak28': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='yak28', chip=False, jet=True),
    'javelin': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='javelin', chip=False, jet=True),
    'scimitar': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='scimitar', chip=False, jet=True),
    # Buccaneer S.2: kendi reçetesi ozel_buccaneer.py (üstte koyu deniz grisi, altta beyaz)
    'buccaneer': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='buccaneer', chip=False, jet=True),
    'lightning': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='lightning', chip=False, jet=True),
    'venom': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='venom', chip=False, jet=True),
    # T-2 ve F-1 (Japonya): aynı gövde, ortak reçete ozel_t2.py
    't2': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='t2', chip=False, jet=True),
    'f1': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='t2', chip=False, jet=True),
    'hunter': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='hunter', chip=False, jet=True),
    #
    # G.91 R/3 (Batı Almanya): zeytin yeşili ve gri, altı açık gri
    'g91': dict(scheme='plain', top=0x6E6F55, under=0x9EA3A2, demarc=-0.1, spec=0.4, frame=99, spars=(), rib=99, ozel='g91', chip=False, jet=True),
    #
    # F-100D
    'f100': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f100', chip=False),
    #
    # CL-13 Sabre Mk.6 (Batı Almanya)
    'cl13': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='cl13', chip=False, jet=True),
    #
    # F-84F (Batı Almanya): çıplak metal, kendi süslemeleri
    'f84fde': dict(scheme='metal', demarc=-2, spec=0.55, frame=99, spars=(), rib=99, ozel='f84fde', chip=False, jet=True),
    #
    # F8U-2
    'f8u': dict(scheme='plain', top=0xB7B5A9, under=0xDAD8CD, demarc=-0.1, spec=0.5, frame=99, spars=(), rib=99, ozel='f8u'),
    #
    # Tu-14: Deniz Havacılığında çıplak metal
    'tu14': dict(scheme='metal', demarc=-2, spec=0.55, walk_both=True),
    # Su-9 (1946): deneme uçağı, çıplak metal; dümenler metal
    'su9': dict(scheme='metal', demarc=-2, spec=0.55, walk_both=True),
    'mig9': dict(scheme='metal', demarc=-2, spec=0.55, walk_both=True),
    # Kikka: donanma koyu yeşili üstte, gri-yeşil alt; nacellelerin altı açık, iç kanat hücum kenarında sarı tanıma şeridi
    'kikka': dict(scheme='plain', top=0x2E4034, under=0xA9AD9A, demarc=-0.5, ndemarc=0.05, soft_demarc=True, spec=0.3,
                  le=0xD8A23A, le_span=(0.05, 0.7), le_w=0.05),
})
for _k in ('me262', 'he162', 'ar234', 'meteor', 'meteor8', 'vampire', 'canberra', 'sabre', 'f84', 'p80', 'il28', 'ar234c', 'b57b', 'tu14', 'kikka', 'su9', 'mig9', 'attacker',
           'f9f', 'f84f', 'a4', 'f100', 'f8u'):
    STYLES[_k]['jet'] = True
STYLES['f104']['jet'] = True
STYLES['me262u4'] = STYLES['me262']
# F-86F-40 (Japon Hava Öz Savunma Kuvvetleri): F-86F gibi çıplak metal, burnun üstünde siyah parlama önleyici
STYLES['sabre40'] = dict(scheme='metal', demarc=-2, spec=0.55, antiglare=(4.1, 4.8))
STYLES['fw190'] = dict(scheme='soft', camo=(0x4A5158, 0x6F7276), under=0xB7C4CC, demarc=0.45, sy=0.0, feather=0.05, cell=1.3, cowl=0.75,
                       fin_upper=0.0, mottle=(0x4A5158, 0x6F7276, 0x7A7B6C), spinner=0x3B4737)
# Fw 190 D-9 (1944–45): üstte RLM 81 / 82 püskürtme, alt ve yanlar RLM 76, yanlarda ve dikey kuyrukta 81/82 benekleri; kaporta
# z 0'ın önünde (Dzus vidaları), göbek siyah-yeşil (RLM 70)
STYLES['fw190d'] = dict(scheme='soft', camo=(0x5C5644, 0x4B5B3C), under=0xB7C4CC, demarc=0.45, sy=0.0, feather=0.05, cell=1.3, cowl=0.0,
                        fin_upper=0.0, mottle=(0x5C5644, 0x4B5B3C), spinner=0x2B3329, wear=0.3)
STYLES['p51d'] = dict(scheme='metal', demarc=-2, spec=0.55, cowl=-0.3, antiglare=(-0.32, 2.4))
# Satırları kodda hesaplanan modeller (geo_al okuyamaz): models.ts'teki aynı hesap (Z: çizim pikselinden metre, yAt: dihedral)
_tan = lambda deg: math.tan(math.radians(deg))
_fwZ = lambda d: (920.9 - d) / 85.4
_p5Z = lambda d: (316.5 - d) / 74.5
META_FIX = {
    # A6M5: geo_al A6M2'nin kanat satırlarını (WR) okur; Model 52'nin kısaltılmış, yuvarlak uçlu kanadı (models.ts WR52 aynı satırlar)
    'a6m5': dict(WR=[[0.45, -0.437, 0.973, 2.725, 0.44], [0.6, -0.42, 0.869, 2.518, 0.42], [2, -0.26, 0.787, 2.156, 0.33], [4, -0.033, 0.631, 1.627, 0.2], [5, 0.081, 0.548, 1.368, 0.13],
                     [5.2, 0.104, 0.5, 1.3, 0.115], [5.35, 0.121, 0.4, 1.14, 0.095], [5.45, 0.133, 0.23, 0.83, 0.07], [5.52, 0.135, -0.12, 0.04, 0.012]]),
    # F-86F-40: geo_al temel kanadı (W) okur; uç 0,305 m uzun (models.ts sabre40 Object.assign ile aynı)
    'sabre40': dict(WR=[[0.72, -0.6, 2.44, 3.01, 0.32], [5.955, -0.6 + 5.235 * _tan(3), 2.44 - 4.354, 1.354, 0.32 * 0.45]]),
    # Ar 234 C: çift nacelle, iki BMW 003 yan yana (models.ts ar234c engine profili; dış motor 0,8 m dışarıda)
    'ar234c': dict(
        NR=[[z, r, r, -r, 0] for z, r in [[2.1, 0.37], [2.07, 0.41], [1.9, 0.43], [1.4, 0.44], [0.2, 0.44], [-0.7, 0.42], [-1.2, 0.35], [-1.52, 0.28], [-1.6, 0.27]]],
        pods=[dict(x=1.6, dy=-0.12, dz=0), dict(x=2.4, dy=-0.12, dz=0)], nacX=1.6),
    # Tu-14: VK-1 nacellesi (models.ts tu14 pod kesitleri, NY = −0,36 eklenmiş; dudaktan sonrası)
    'tu14': dict(
        NR=[[4.68, 0.55, 0.19, -0.91, -0.36], [4.63, 0.6, 0.24, -0.96, -0.36], [4.32, 0.64, 0.28, -1.01, -0.36], [3.2, 0.66, 0.3, -1.04, -0.36],
            [2.15, 0.66, 0.3, -1.18, -0.38], [0.3, 0.65, 0.29, -1.18, -0.4], [-0.45, 0.63, 0.27, -1.06, -0.38], [-1.6, 0.56, 0.2, -0.94, -0.36],
            [-2.65, 0.45, 0.09, -0.82, -0.36], [-3.28, 0.38, 0.02, -0.74, -0.36]],
        pods=[dict(x=3.05, dy=0, dz=0)], nacX=3.05),
    # B-66B: gövde, kanat ve kuyruk satırları işlevlerden (models.ts DES_HULL, DES_WING, DES_STAB; geo_al okuyamaz). Bölgeleri ozel_b66.py ayırır
    'b66': dict(
        hull=[[11.42, 0, 0.16, 0.14, 0.15], [11.38, 0.07, 0.225, 0.07, 0.15], [11.28, 0.155, 0.325, -0.02, 0.145], [11.15, 0.235, 0.41, -0.105, 0.14],
              [11, 0.31, 0.485, -0.195, 0.12], [10.8, 0.39, 0.575, -0.28, 0.09], [10.5, 0.51, 0.69, -0.37, 0.06], [10, 0.675, 0.83, -0.48, 0.03],
              [9.5, 0.785, 0.945, -0.56, 0.02], [9, 0.862, 1.03, -0.62, 0.02], [8.8, 0.888, 1.056, -0.65, 0.02], [8.55, 0.918, 1.18, -0.68, 0.02],
              [8.3, 0.945, 1.64, -0.705, 0.03], [8.1, 0.962, 1.65, -0.72, 0.03], [7.5, 1.01, 1.65, -0.78, 0.04], [7, 1.04, 1.62, -0.82, 0.05], [6, 1.07, 1.48, -0.89, 0.05],
              [5, 1.09, 1.365, -0.945, 0.05], [4, 1.1, 1.33, -1, 0.05], [3.4, 1.105, 1.295, -1.04, 0.05], [2.7, 1.11, 1.23, -1.09, 0.05], [2, 1.115, 1.225, -1.13, 0.05],
              [1, 1.12, 1.2, -1.17, 0.05], [0, 1.125, 1.17, -1.2, 0.05], [-1, 1.13, 1.135, -1.22, 0.04], [-2.5, 1.125, 1.078, -1.24, 0.02], [-3.5, 1.08, 1.035, -1.24, 0],
              [-4.5, 1.02, 0.99, -1.23, -0.04], [-5.5, 0.93, 0.945, -1.2, -0.1], [-6.25, 0.84, 0.912, -1.165, -0.16], [-7, 0.755, 0.88, -1.12, -0.23],
              [-8, 0.66, 0.835, -1.055, -0.32], [-9, 0.59, 0.79, -0.98, -0.4], [-9.5, 0.558, 0.767, -0.94, -0.42], [-10.2, 0.515, 0.735, -0.89, -0.42]],
        WR=[[0, 0.918, 4.05, 5.75, 0.552], [0.82, 0.918, 4.05, 5.75, 0.552], [1.1, 0.91, 3.82, 5.52, 0.552], [4.06, 0.808, 1.443, 3.693, 0.316],
            [6.37, 0.663, -0.412, 2.988, 0.249], [10.77, 0.248, -3.946, 1.645, 0.135], [10.87, 0.239, -4.05, 1.59, 0.124], [10.96, 0.229, -4.25, 1.43, 0.1],
            [11.02, 0.216, -4.55, 1.15, 0.064], [11.05, 0.198, -5, 0.7, 0.021]],
        TR=[[0.1, 1.613, -6.656, 2.615, 0.234], [3.55, 2.103, -9.903, 1.369, 0.098], [3.68, 2.12, -10.075, 1.275, 0.09], [3.79, 2.134, -10.32, 1, 0.07],
            [3.87, 2.145, -10.62, 0.58, 0.041], [3.92, 2.149, -10.93, 0.14, 0.01]]),
    # F8U-2: gövde, kanat ve kuyruk satırları işlevlerden (models.ts f8u; geo_al okuyamaz). Bölgeleri ozel_f8u.py ayırır
    'f8u': dict(
        hull=[[9.2, 0.007, 0.437, 0.426, 0.432], [9, 0.143, 0.545, 0.315, 0.43], [8.8, 0.243, 0.628, 0.215, 0.424], [8.5, 0.329, 0.714, 0.08, 0.397], [8.42, 0.339, 0.73, 0.055, 0.393],
              [8.3, 0.48, 0.761, -0.459, -0.119], [8.1, 0.496, 0.823, -0.487, -0.14], [7.8, 0.506, 0.94, -0.514, -0.16], [7.4, 0.522, 1.103, -0.554, -0.184], [7, 0.547, 1.214, -0.59, -0.2],
              [6.6, 0.585, 1.265, -0.632, -0.196], [6.2, 0.627, 1.279, -0.662, -0.169], [5.8, 0.666, 1.277, -0.691, -0.131], [5.4, 0.69, 1.248, -0.719, -0.086], [5, 0.704, 1.213, -0.743, -0.047],
              [4.4, 0.713, 1.153, -0.779, 0.006], [3.8, 0.717, 1.104, -0.809, 0.044], [3.2, 0.721, 1.065, -0.832, 0.072], [2.86, 0.722, 1.045, -0.845, 0.08], [2.4, 0.722, 1.023, -0.864, 0.078],
              [1.8, 0.721, 0.998, -0.891, 0.07], [1, 0.718, 0.957, -0.93, 0.053], [0.2, 0.715, 0.867, -0.976, -0.005], [-0.6, 0.71, 0.768, -1.021, -0.082], [-1.4, 0.703, 0.719, -1.06, -0.119],
              [-2.2, 0.703, 0.668, -1.07, -0.164], [-3, 0.708, 0.621, -1.06, -0.193], [-3.8, 0.718, 0.561, -1.034, -0.224], [-4.6, 0.722, 0.468, -0.995, -0.266], [-5.3, 0.703, 0.373, -0.958, -0.308],
              [-5.8, 0.686, 0.295, -0.932, -0.341], [-6.3, 0.61, 0.199, -0.925, -0.377], [-6.7, 0.53, 0.13, -0.93, -0.4]],
        WR=[[0.715, 0.75, 2.63, 4.49, 0.27], [3.39, 0.36, -0.267, 2.59, 0.13], [5.25, 0.14, -2.113, 1.43, 0.07], [5.36, 0.11, -2.62, 0.96, 0.03]],
        TR=[[0.5, -0.43, -3.83, 2.22, 0.11], [2.44, -0.33, -6.2, 0.56, 0.04], [2.75, -0.36, -6.7, 0.17, 0.02]],
        fins=[dict(x=0, ymin=0.5, ymax=3.2, zmax=-3.2, zmin=-7.17, hz=-5.95, t=0.1)]),
    'fw190': dict(
        hull=[[_fwZ(d), w, t, b, wy] for d, w, t, b, wy in [[740, 0.5, 0.47, -0.47, 0], [760, 0.55, 0.585, -0.64, -0.03], [850, 0.57, 0.667, -0.667, 0], [955, 0.5, 0.56, -0.67, -0.05],
                                                              [1090, 0.45, 0.5, -0.6, -0.05], [1180, 0.38, 0.47, -0.5, -0.03], [1300, 0.22, 0.27, -0.35, -0.02], [1412, 0.05, 0.15, -0.24, -0.04]]],
        WR=[[x, -0.5 + (x - 0.55) * _tan(5.5), le, c, t] for x, le, c, t in [[0.55, 1.06, 2.4, 0.36], [1.5, 0.95, 2.18, 0.3], [3.0, 0.77, 1.82, 0.22], [4.5, 0.6, 1.46, 0.15],
                                                                               [5.04, 0.52, 1.22, 0.1], [5.18, 0.38, 0.85, 0.06], [5.25, 0.16, 0.3, 0.02]]],
        TR=[[x, 0.14, le, c, 0.1 * (1 - 0.4 * x / 1.82)] for x, le, c in [[0.08, -4.66, 0.87], [1.2, -4.72, 0.8], [1.6, -4.86, 0.6], [1.78, -5.02, 0.32], [1.82, -5.12, 0.12]]],
        fins=[dict(x=0, ymin=-0.24, ymax=1.31, zmax=_fwZ(1290), zmin=_fwZ(1450), t=0.11)]),
    'p51d': dict(
        hull=[[_p5Z(d), w, t, b, wy] for d, w, t, b, wy in [[140, 0.33, 0.28, -0.33, 0], [170, 0.39, 0.37, -0.58, -0.06], [200, 0.44, 0.44, -0.71, -0.1], [270, 0.47, 0.5, -0.81, -0.15],
                                                              [340, 0.49, 0.54, -0.81, -0.15], [420, 0.48, 0.52, -0.81, -0.15], [510, 0.41, 0.55, -0.8, -0.15], [585, 0.35, 0.48, -0.72, -0.13],
                                                              [630, 0.3, 0.5, -0.6, -0.08], [710, 0.2, 0.62, -0.42, 0.02], [775, 0.05, 0.4, -0.25, 0.06]]],
        WR=[[x, -0.55 + (x - 0.45) * _tan(5), le, c, t] for x, le, c, t in [[0.45, 0.34, 2.68, 0.42], [1.5, 0.26, 2.45, 0.33], [3.0, 0.12, 1.98, 0.24], [4.5, -0.02, 1.5, 0.16],
                                                                             [5.3, -0.12, 1.29, 0.11], [5.52, -0.16, 1.0, 0.08], [5.62, -0.24, 0.62, 0.045], [5.66, -0.35, 0.25, 0.015]]],
        TR=[[x, 0.28, le, c, 0.13 * (1 - 0.4 * x / 2)] for x, le, c in [[0.1, -4.81, 1.22], [1.0, -5.09, 1.05], [1.7, -5.27, 0.76], [1.93, -5.36, 0.5], [2.0, -5.6, 0.2]]],
        fins=[dict(x=0, ymin=-0.25, ymax=1.64, zmax=_p5Z(690), zmin=_p5Z(820), t=0.12)]),
    # Tempest V: geo_al dikey kuyruğun alt ucunu dümenden okur (gövdenin altına dek iniyor, y −0,43); kuyruk maskesi arka gövdenin orta
    # şeridini kaplayıp Sky bandını üstte ve altta kesiyor, alt yüzü kamuflaja boyuyordu. Alt uç bant hizasında gövdenin üstüne (0,55)
    'tempest': dict(fins=[dict(x=0, ymin=0.64, ymax=1.795, zmax=-3.95, zmin=-6.692, hz=-6.034, t=0.14)]),
    # F9F-2: gövde, kanat ve kuyruk satırları işlevlerden (models.ts f9f; geo_al okuyamaz). Kanat satırlarının ilki hava ağızlı kökün;
    # dikey kuyruk maskesi sırtın üstünden başlar
    'f9f': dict(
        hull=[[5.3, 0, -0.07, -0.07, -0.07], [5.2, 0.155, 0.091, -0.256, -0.07], [5, 0.268, 0.19, -0.33, -0.07], [4.7, 0.371, 0.317, -0.421, -0.064],
              [4.4, 0.448, 0.399, -0.481, -0.053], [4, 0.538, 0.475, -0.55, -0.04], [3.5, 0.62, 0.565, -0.63, -0.033], [3, 0.68, 0.635, -0.7, -0.03],
              [2.5, 0.735, 0.685, -0.745, -0.03], [2, 0.775, 0.706, -0.783, -0.03], [1.5, 0.795, 0.735, -0.809, -0.034],
              [1, 0.795, 0.745, -0.82, -0.04], [0.5, 0.776, 0.74, -0.824, -0.046], [0, 0.725, 0.73, -0.825, -0.05], [-0.5, 0.725, 0.72, -0.82, -0.044],
              [-1, 0.725, 0.715, -0.79, -0.03], [-1.5, 0.721, 0.71, -0.76, -0.016], [-2, 0.7, 0.7, -0.725, -0.01], [-2.5, 0.645, 0.675, -0.69, -0.011],
              [-3, 0.575, 0.62, -0.65, -0.015], [-3.5, 0.505, 0.53, -0.615, -0.04], [-4, 0.43, 0.43, -0.575, -0.07],
              [-4.4, 0.385, 0.345, -0.542, -0.095], [-4.6, 0.354, 0.3, -0.499, -0.096], [-4.73, 0.31, 0.27, -0.35, -0.04]],
        WR=[[0.8, -0.157, 0.714, 3.879, 0.773], [0.95, -0.147, 0.698, 3.635, 0.679], [1.1, -0.135, 0.682, 3.39, 0.587],
            [1.25, -0.123, 0.666, 3.144, 0.498], [1.4, -0.11, 0.65, 2.904, 0.409], [1.53, -0.13, 0.636, 2.721, 0.33],
            [1.84, -0.112, 0.612, 2.476, 0.297], [3.5, -0.017, 0.4826, 1.941, 0.2333], [5.28, 0.085, 0.344, 1.372, 0.165]],
        TR=[[0.04, 1.43, -4.46, 1.57, 0.172], [2.14, 1.43, -5.165, 0.88, 0.102], [2.29, 1.43, -5.222, 0.818, 0.092], [2.4, 1.43, -5.295, 0.725, 0.08],
            [2.47, 1.43, -5.4, 0.57, 0.06], [2.505, 1.43, -5.56, 0.3, 0.03]],
        fins=[dict(x=0, ymin=0.62, ymax=2.64, zmax=-3.655, zmin=-6.14, hz=-5.6, t=0.2)]),
    # Meteor F.8: dümen gövde ucunun arkasına iner (y 0,4); kuyruk maskesi sırttan (y 0,58) başlasın
    'meteor8': dict(fins=[dict(x=0, ymin=0.58, ymax=2.53, zmax=-5.93, zmin=-8.2, hz=-7.42, t=0.15)]),
    # Attacker: sırt yüzgeci dikey kuyruğun satırlarında (z −2,2'den); kuyruk maskesi (Sky) sırtı da alıyordu. Maske asıl kuyruktan
    # (hücum kenarı z −4,42, y 0,66 üstü); sırt yüzgecinin yanları gövde kuralıyla zaten Sky
    'attacker': dict(fins=[dict(x=0, ymin=0.66, ymax=2.04, zmax=-4.42, zmin=-5.73, hz=-5.14, t=0.14)]),
    # F-84F: gövde, kanat ve kuyruk satırları işlevlerden (models.ts STREAK_BODY, streakWing, streakTail; geo_al okuyamaz). Dikey
    # kuyruk maskesi sırtın üstünden (y 0,52) ve kavisin bittiği yerden başlar
    'f84f': dict(
        hull=[[5.55, 0.33, 0.39, -0.41, -0.01], [5.42, 0.402, 0.441, -0.447, -0.01], [5, 0.455, 0.535, -0.53, -0.02], [4.4, 0.52, 0.65, -0.63, -0.04],
              [3.7, 0.59, 0.745, -0.705, -0.075], [3, 0.628, 0.845, -0.76, -0.1], [2.5, 0.64, 0.895, -0.79, -0.1], [2, 0.645, 0.92, -0.81, -0.1],
              [1.5, 0.642, 0.92, -0.825, -0.1], [0.5, 0.63, 0.85, -0.815, -0.1], [-0.5, 0.612, 0.77, -0.785, -0.1], [-1.5, 0.585, 0.665, -0.75, -0.1],
              [-2.5, 0.53, 0.54, -0.69, -0.07], [-3.5, 0.465, 0.47, -0.56, -0.03], [-4.4, 0.405, 0.45, -0.42, 0.015], [-5, 0.37, 0.43, -0.39, 0.02],
              [-5.6, 0.355, 0.395, -0.335, 0.03], [-6.07, 0.33, 0.36, -0.3, 0.03]],
        WR=[[x, -0.13 - 0.0612 * x, 2.934 - 0.9276 * x, 3.825 - 0.3345 * x, 0.318 - 0.0282 * x] for x in (0.3, 0.7, 2.65, 4.896, 5.12)],
        TR=[[x, 0.98, -4.665 - 0.8391 * x, 1.165, 0.104 - 0.012 * x] for x in (0.15, 1.02, 2.16)],
        fins=[dict(x=0, ymin=0.6, ymax=2.755, zmax=-3.95, zmin=-7.305, hz=-5.9, t=0.19)]),
    # Halifax: dikey kuyruklar ve naseller değişkenden (FIN/RUD, COWL + IN_TAIL; geo_al okuyamaz). Nasel satırları iç naselin (NY −0,12,
    # dudak z 3,4); dış nasel 0,38 m yukarıda ve 0,6 m geride (kuyruğu kanadın firar kenarında biter, arkasında yüzey yok)
    'halifax': dict(
        fins=[dict(x=4.36, ymin=-0.153, ymax=3.408, zmax=-9.6, zmin=-11.7, hz=-10.55, t=0.2)],
        NR=[[3.4, 0.62, 0.5, -0.74, -0.12], [3.35, 0.69, 0.57, -0.81, -0.12], [3.25, 0.7, 0.58, -0.82, -0.12], [2.15, 0.7, 0.58, -0.82, -0.12],
            [1.95, 0.715, 0.595, -0.84, -0.12], [1.75, 0.7, 0.5, -0.9, -0.16], [0.8, 0.66, 0.34, -0.98, -0.22], [-0.4, 0.6, 0.24, -1.0, -0.25],
            [-2.0, 0.48, 0.14, -0.94, -0.27], [-3.2, 0.3, 0.04, -0.76, -0.28], [-4.0, 0.06, -0.06, -0.44, -0.24]],
        pods=[dict(x=3.73, dy=0, dz=0), dict(x=7.74, dy=0.38, dz=-0.6)], nacX=3.73),
    # B-17E: dikey kuyruk ve naseller değişkenden (FIN/RUD, COWL + IN_TAIL; geo_al okuyamaz). Nasel satırları iç naselin (NY −0,3,
    # dudak z 8,13); dış nasel 0,32 m yukarıda ve 0,54 m geride (kuyruğu daha kısa: kanadın üstünde biter)
    'b17': dict(
        fins=[dict(x=0, ymin=1.14, ymax=4.95, zmax=0.69, zmin=-10.24, hz=-8.82, t=0.3)],
        NR=[[8.13, 0.6, 0.3, -0.9, -0.3], [8.08, 0.67, 0.37, -0.97, -0.3], [7.97, 0.705, 0.405, -1.005, -0.3], [7.38, 0.716, 0.416, -1.016, -0.3],
            [6.83, 0.716, 0.416, -1.02, -0.3], [6.71, 0.72, 0.42, -1.025, -0.3], [6.51, 0.7, 0.36, -1.02, -0.32], [5.73, 0.68, 0.34, -1.06, -0.34],
            [4.73, 0.62, 0.3, -1.08, -0.36], [3.53, 0.5, 0.18, -1.02, -0.38], [2.43, 0.36, 0.04, -0.9, -0.4], [1.53, 0.18, -0.1, -0.68, -0.38], [1.03, 0.04, -0.2, -0.45, -0.34]],
        pods=[dict(x=3.05, dy=0, dz=0), dict(x=6.55, dy=0.32, dz=-0.54)], nacX=3.05),
}
# CL-13 (F-86'nın 6-3 kanadı): kanat düz sivrilir (x, orta y, hücum kenarı z, veter, kalınlık), yatay kuyruk bütün hareketli
META_FIX['cl13'] = dict(
    hull=[[5, 0.286, 0.31, -0.44, -0.115], [4.7, 0.463, 0.448, -0.546, -0.106], [4.3, 0.591, 0.556, -0.645, -0.08], [3.594, 0.708, 0.662, -0.72, -0.15], [2.805, 0.774, 0.742, -0.771, -0.225],
          [2.016, 0.794, 0.742, -0.797, -0.24], [0.964, 0.787, 0.72, -0.81, -0.235], [-0.088, 0.77, 0.7, -0.816, -0.22], [-1.14, 0.739, 0.648, -0.816, -0.2], [-1.929, 0.699, 0.582, -0.796, -0.185],
          [-2.981, 0.612, 0.52, -0.729, -0.155], [-4.033, 0.473, 0.448, -0.61, -0.13], [-4.822, 0.378, 0.31, -0.516, -0.138], [-5.45, 0.32, 0.17, -0.47, -0.15]],
    WR=[[x_, -0.598 + 0.0527 * (x_ - 0.79), 2.28 - 0.8 * (x_ - 0.79), 3.065 - 0.8 * (x_ - 0.79) + 0.49 * (x_ - 0.8), 0.238 - 0.0308 * (x_ - 0.79)] for x_ in (0.48, 0.8, 1.4, 3.0, 5.385, 5.655)],
    TR=[[x_, 0.29 + 0.176 * (x_ - 0.2), -4.31 - 0.745 * (x_ - 0.2), 1.18 - 0.745 * (x_ - 0.2) + 0.378 * (x_ - 0.18), 0.105 - 0.0345 * (x_ - 0.1)] for x_ in (0.1, 1.0, 1.8, 1.94)],
    fins=[dict(x=0, ymin=0.42, ymax=2.70, zmax=-3.66, zmin=-6.23, hz=-5.8, t=0.17)])
# F-86F: kanadın hücum kenarı kökte 11 cm geride (models.ts ornNarrow)
META_FIX['sabre'] = dict(META_FIX['cl13'], WR=[[a_, y_, z_ - 0.11 * max(0, (5.385 - a_) / 4.595), c_ - 0.11 * max(0, (5.385 - a_) / 4.595), t_] for a_, y_, z_, c_, t_ in META_FIX['cl13']['WR']])
# F-104A: gövde kesitleri işlevlerden (models.ts f104 StaHull; geo_al okuyamaz). Bölgeleri ozel_f104.py ayırır
META_FIX['f104'] = dict(
    hull=[[9.262, 0.041, -0.047, -0.123, -0.085], [8.5, 0.203, 0.136, -0.255, -0.06], [7.5, 0.381, 0.337, -0.373, -0.018], [7.0, 0.454, 0.434, -0.431, 0.0015], [6.5, 0.515, 0.53, -0.479, 0.022],
          [6.0, 0.563, 0.622, -0.515, 0.04], [5.5, 0.598, 0.7, -0.541, 0.055], [5.0, 0.612, 0.765, -0.562, 0.066], [4.0, 0.612, 0.795, -0.59, 0.09], [3.0, 0.612, 0.812, -0.59, 0.1],
          [2.56, 0.6, 0.815, -0.59, 0.1], [2.36, 1.04, 0.815, -0.59, 0.1275], [1.75, 1.081, 0.815, -0.59, 0.153], [1.0, 1.068, 0.815, -0.59, 0.15], [0, 1.024, 0.815, -0.59, 0.142],
          [-1, 0.976, 0.815, -0.59, 0.13], [-2, 0.952, 0.842, -0.583, 0.135], [-2.62, 0.928, 0.866, -0.55, 0.145], [-2.9, 0.765, 0.88, -0.53, 0.16], [-3.3, 0.73, 0.895, -0.493, 0.2],
          [-4, 0.711, 0.922, -0.421, 0.25], [-5, 0.648, 0.942, -0.3, 0.321], [-6, 0.578, 0.946, -0.149, 0.398], [-6.87, 0.545, 0.998, -0.07, 0.43]],
    fins=[dict(x=0, ymin=0.9, ymax=2.67, zmax=-3.1, zmin=-6.9, hz=-6.1, t=0.13)])
# F-104G: kuyruk halkasının arkasında dümenin altına uzanan kaporta; bölgeleri ozel_f104g.py ayırır
META_FIX['f104g'] = dict(
    hull=[r_ for r_ in META_FIX['f104']['hull'] if r_[0] > -6.1] + [[-6.21, 0.56, 0.948, -0.109, 0.4], [-6.3, 0.413, 0.95, 0.4, 0.43], [-6.6, 0.178, 0.973, 0.8, 0.43], [-7.0, 0.044, 1.027, 0.95, 0.43], [-7.3, 0.004, 1.076, 1.0, 0.43]],
    fins=[dict(x=0, ymin=0.9, ymax=2.67, zmax=-3.1, zmin=-7.3, hz=-6.65, t=0.13)])
META_FIX['f104j'] = META_FIX['f104g']
META_FIX['f84fde'] = META_FIX['f84f']  # aynı geometri
# G.91 R/3: gövde kesitleri ve kanat işlevlerden (models.ts GinHull, ginWings; geo_al okuyamaz). Bölgeleri ozel_g91.py ayırır
META_FIX['g91'] = dict(
    hull=[[5.25, 0.001, 0.119, 0.117, 0.118], [5.19, 0.102, 0.215, 0.022, 0.118], [5.1, 0.14, 0.241, -0.025, 0.11], [4.83, 0.21, 0.317, -0.092, 0.113], [4.54, 0.287, 0.397, -0.157, 0.115],
          [4.30, 0.348, 0.455, -0.19, 0.11], [4.285, 0.37, 0.458, -0.512, -0.2], [4.1, 0.436, 0.505, -0.566, -0.22], [3.86, 0.487, 0.557, -0.592, -0.238], [3.6, 0.512, 0.612, -0.611, -0.235],
          [3.0, 0.572, 0.672, -0.658, -0.23], [2.3, 0.624, 0.69, -0.698, -0.228], [1.4, 0.683, 0.686, -0.7235, -0.21], [0.9, 0.69, 0.684, -0.7225, -0.195], [0.2, 0.672, 0.684, -0.7065, -0.17],
          [-0.6, 0.654, 0.675, -0.684, -0.13], [-1.21, 0.645, 0.667, -0.66, -0.09], [-1.8, 0.608, 0.643, -0.63, -0.05], [-2.6, 0.538, 0.567, -0.57, -0.032], [-3.4, 0.43, 0.455, -0.485, -0.032],
          [-4.15, 0.335, 0.335, -0.39, -0.032], [-4.5, 0.287, 0.336, -0.332, -0.032], [-4.8, 0.287, 0.336, -0.332, -0.032]],
    WR=[[x_, -0.327 - 0.0052 * (2.464 - 0.3443 * (x_ - 0.69)), 1.615 - 0.853 * (x_ - 0.691), 2.464 - 0.3443 * (x_ - 0.69), 2 * (0.105 - 0.0186 * (x_ - 0.69))] for x_ in (0.42, 0.69, 1.5, 2.8, 4.02, 4.26)],
    TR=[[x_, 0.385 + 0.007 * (x_ - 0.36), -3.1 - 0.723 * (x_ - 0.357), 1.02 - 0.1527 * (x_ - 0.36), 2 * (0.0435 - 0.009 * x_)] for x_ in (0.2, 0.36, 1.0, 1.58, 1.82)],
    fins=[dict(x=0, ymin=0.6, ymax=2.32, zmax=-2.95, zmin=-5.06, hz=-4.5, t=0.1)])
# MiG-19S: gövde kesitleri, kanat ve kuyruklar işlevlerden (models.ts NIN_HULL, NIN_WING, NIN_TAIL, NIN_FIN; geo_al okuyamaz). Bölgeleri ozel_mig19.py ayırır
META_FIX['mig19'] = dict(
    hull=[[6.035, 0.453, 0.441, -0.446, 0], [5.7, 0.527, 0.534, -0.546, 0], [5.22, 0.598, 0.617, -0.592, 0], [4.71, 0.66, 0.712, -0.645, 0], [4.1, 0.706, 0.72, -0.688, 0], [3.3, 0.745, 0.727, -0.713, 0],
          [2.62, 0.76, 0.73, -0.722, 0], [2.26, 0.763, 0.737, -0.768, 0], [1.72, 0.766, 0.749, -0.803, 0], [1.03, 0.768, 0.748, -0.777, 0], [0.23, 0.768, 0.738, -0.727, 0], [-0.45, 0.765, 0.724, -0.704, 0],
          [-1.6, 0.743, 0.703, -0.704, 0], [-2.6, 0.735, 0.645, -0.664, 0], [-3.27, 0.728, 0.59, -0.612, 0], [-3.8, 0.718, 0.494, -0.475, 0], [-4.22, 0.703, 0.387, -0.368, 0], [-4.45, 0.701, 0.362, -0.343, 0]],
    WR=[[x_, -0.063 - 0.0781 * (x_ - 0.8), 2.83 - 1.466 * (x_ - 1.32), 2.83 - 1.466 * (x_ - 1.32) - te_, 0.099 * (2.83 - 1.466 * (x_ - 1.32) - te_)]
        for x_, te_ in ((0.5, 0.38), (0.8, 0.104), (1.5, -0.54), (2.6, -1.552), (2.66, -1.6462), (3.5, -2.3887), (4.42, -3.202), (4.53, -3.2992))],
    TR=[[x_, 0.34 - 0.0314 * (x_ - 0.7), -2.62 - 1.55 * (x_ - 0.793), -2.62 - 1.55 * (x_ - 0.793) + 4.52 + 0.918 * (x_ - 0.675), 0.07 * (-2.62 - 1.55 * (x_ - 0.793) + 4.52 + 0.918 * (x_ - 0.675))] for x_ in (0.5, 0.8, 1.5, 2.29, 2.33)],
    fins=[dict(x=0, ymin=0.76, ymax=2.24, zmax=-2.81, zmin=-6.45, hz=-5.0, t=0.19)])
# MiG-17F: models.ts M17_HULL, M17_LE, m17TE, m17Empennage
M17L_ = lambda x_: float(np.interp(x_, [0.4, 0.62, 0.68, 0.74, 0.82, 0.95, 1.375, 2.0, 2.58, 3.19, 3.7, 4.2, 4.6], [2.72, 2.5, 2.405, 2.3, 2.17, 2.02, 1.57, 0.905, 0.262, -0.352, -0.863, -1.362, -1.762]))
M17T_ = lambda x_: -0.945 - 0.879 * max(0, x_ - 1.395)
META_FIX['mig17'] = dict(
    hull=[[4.075, 0.445, 0.487, -0.42, 0], [3.8, 0.507, 0.553, -0.49, 0], [3.4, 0.585, 0.625, -0.578, 0], [2.9, 0.647, 0.692, -0.685, 0], [2.2, 0.71, 0.735, -0.703, 0], [1.5, 0.735, 0.762, -0.71, 0], [0.3, 0.736, 0.757, -0.71, 0],
          [-0.5, 0.729, 0.742, -0.7, 0], [-1.55, 0.703, 0.714, -0.654, 0], [-2.35, 0.64, 0.668, -0.598, 0], [-3.3, 0.54, 0.594, -0.522, 0], [-4.2, 0.468, 0.482, -0.422, 0], [-4.84, 0.372, 0.338, -0.342, 0]],
    WR=[[x_, -0.078 - 0.066 * (x_ - 1.358), M17L_(x_), M17L_(x_) - M17T_(x_), 0.1 * (M17L_(x_) - M17T_(x_))] for x_ in (0.5, 0.95, 1.395, 2.0, 2.866, 3.7, 4.24, 4.6)],
    TR=[[x_, 1.683 - 0.018 * x_, z_, z_ - t_, 0.08 * (z_ - t_)] for x_, z_, t_ in ((0.11, -4.78, -6.04), (0.9, -5.62, -6.64), (1.57, -6.34, -7.11))],
    fins=[dict(x=0, ymin=0.45, ymax=2.62, zmax=-2.23, zmin=-6.9, hz=-5.0, t=0.13)])
# Yak-23: models.ts YAK_W, YAK_T, YAK_B, YAK_HLE
META_FIX['yak23'] = dict(
    hull=[[3.03, 0.345, 0.397, -0.30, 0], [2.72, 0.426, 0.50, -0.4215, 0], [2.23, 0.542, 0.601, -0.574, 0], [1.69, 0.594, 0.655, -0.663, 0], [1.16, 0.613, 0.687, -0.729, 0], [0.41, 0.627, 0.70, -0.777, 0], [-0.4, 0.624, 0.69, -0.816, 0], [-0.95, 0.599, 0.715, -0.825, 0],
          [-1.4, 0.566, 0.746, -0.797, 0], [-1.56, 0.55, 0.755, -0.78, 0], [-1.575, 0.549, 0.756, -0.336, 0], [-2.02, 0.501, 0.766, -0.3415, 0], [-2.84, 0.408, 0.7135, -0.3195, 0], [-3.7, 0.296, 0.6535, -0.2745, 0], [-4.3, 0.177, 0.631, -0.234, 0], [-4.738, 0.09, 0.80, -0.172, 0]],
    WR=[[0.6, -0.164, 0.452, 1.972, 0.26], [2.1, -0.079, 0.29, 1.495, 0.197], [3.0, -0.022, 0.193, 1.223, 0.161], [3.9, 0.044, 0.095, 0.973, 0.113], [4.2, 0.065, 0.063, 0.883, 0.09]],
    TR=[[0.1, 0.874, -3.84, 1.15, 0.11], [0.5, 0.911, -3.938, 1.025, 0.098], [1.0, 0.957, -4.061, 0.866, 0.083], [1.5, 1.003, -4.166, 0.727, 0.07], [1.65, 1.017, -4.201, 0.68, 0.065]],
    fins=[dict(x=0, ymin=0.45, ymax=2.07, zmax=-3.2, zmin=-5.17, hz=-4.735, t=0.18)])
# Yak-28B: models.ts Y28_HULL, y28LE, y28TE, Y28_FLE, Y28_FTE, y28TL, y28TT
META_FIX['yak28'] = dict(
    hull=[[6.93, 0.088, 0.086, -0.09, 0], [6.4, 0.245, 0.22, -0.225, 0], [5.6, 0.473, 0.412, -0.435, 0], [4.9, 0.612, 0.56, -0.575, 0], [4.0, 0.685, 0.644, -0.67, 0], [3.0, 0.7, 0.645, -0.712, 0], [1.0, 0.705, 0.635, -0.72, 0], [-3.0, 0.708, 0.625, -0.72, 0],
          [-5.0, 0.69, 0.605, -0.705, 0], [-6.0, 0.645, 0.57, -0.672, 0], [-7.0, 0.565, 0.495, -0.607, 0], [-8.0, 0.46, 0.41, -0.495, 0], [-9.0, 0.305, 0.27, -0.312, 0], [-9.64, 0.07, 0.055, -0.06, 0]],
    WR=[[0.5, 0.30, 2.282, 5.077, 0.18], [0.9, 0.27, 1.7, 4.495, 0.16], [1.93, 0.16, 0.201, 2.996, 0.12], [2.65, 0.10, -0.745, 2.507, 0.11], [2.9, 0.07, -0.97, 2.496, 0.12], [4.0, -0.06, -1.96, 2.449, 0.115], [5.42, -0.19, -3.238, 2.388, 0.11]],
    TR=[[0.1, 1.616, -7.66, 1.614, 0.09], [0.5, 1.616, -8.313, 1.702, 0.09], [1.0, 1.616, -9.129, 1.428, 0.077], [1.65, 1.616, -10.19, 1.071, 0.058]],
    fins=[dict(x=0, ymin=0.45, ymax=3.15, zmax=-5.8, zmin=-11.22, hz=-8.9, t=0.16)])
# Venom FB.4: models.ts VN_HULL, VN_LE, VN_TE
META_FIX['javelin'] = dict(
    hull=[[7.94, 0.19, 0.19, -0.19, 0], [7.29, 0.452, 0.4, -0.505, 0], [6.38, 0.633, 0.52, -0.745, 0], [5.0, 0.703, 0.63, -0.893, 0], [4.3, 0.73, 0.672, -0.955, 0], [3.0, 1.77, 0.45, -1.138, 0], [1.0, 1.7, 0.33, -1.19, 0], [-1, 1.55, 0.19, -1.26, 0], [-3.7, 1.315, 0.01, -1.283, 0], [-5.8, 1.06, -0.17, -1.225, 0], [-6.75, 0.95, -0.255, -1.165, 0]],
    WR=[[1.3, -0.24, 3.33, 8.06, 0.8], [1.84, -0.27, 2.83, 7.56, 0.756], [2.71, -0.32, 2.0, 6.73, 0.66], [3.55, -0.37, 1.15, 5.88, 0.54], [4.41, -0.41, 0.2, 4.93, 0.45], [5.2, -0.43, -0.52, 4.21, 0.387], [6.16, -0.45, -1.26, 3.47, 0.31], [6.99, -0.48, -1.92, 2.81, 0.24], [7.41, -0.5, -2.34, 2.39, 0.2], [7.95, -0.53, -3.4, 1.33, 0.1]],
    TR=[[0.1, 2.35, -5.3, 3.4, 0.22], [1.0, 2.35, -6.43, 2.4, 0.15], [1.86, 2.35, -7.5, 1.48, 0.095], [2.39, 2.35, -8.09, 0.97, 0.06], [2.65, 2.35, -8.55, 0.4, 0.03]],
    fins=[dict(x=0, ymin=0.0, ymax=2.4, zmax=-2.16, zmin=-8.66, hz=-6.1, t=0.3)])
# Scimitar F.1: models.ts SC_A, SC_B, SC_LE, SC_TE, SC_TLE, SC_TTE, SC_FLE
META_FIX['scimitar'] = dict(
    hull=[[7.63, 0.188, 0.192, -0.178, 0], [7.3, 0.262, 0.342, -0.288, 0], [6.9, 0.36, 0.492, -0.418, 0], [6.3, 0.45, 0.642, -0.543, 0], [5.6, 0.497, 0.765, -0.66, 0], [5.0, 0.515, 0.86, -0.717, 0], [4.8, 1.168, 0.742, -0.752, 0], [4.2, 1.235, 0.812, -0.797, 0], [3.5, 1.277, 0.905, -0.845, 0], [2.6, 1.26, 0.98, -0.886, 0], [1.2, 1.2, 1.012, -0.9, 0],
          [-0.6, 1.165, 0.975, -0.858, 0], [-2.1, 1.15, 0.885, -0.772, 0], [-3.1, 1.03, 0.835, -0.695, 0], [-3.57, 0.84, 0.824, -0.645, 0], [-4.2, 0.642, 0.806, -0.554, 0], [-5.1, 0.45, 0.73, -0.398, 0], [-5.66, 0.345, 0.668, -0.115, 0], [-6.8, 0.165, 0.622, 0.035, 0], [-7.56, 0.088, 0.64, 0.182, 0]],
    WR=[[1.1, -0.1, 2.64, 5.15, 0.41], [1.94, -0.097, 1.775, 4.67, 0.37], [2.84, -0.093, 0.83, 4.16, 0.33], [3.69, -0.09, -0.09, 3.64, 0.29], [4.23, -0.088, -0.72, 3.28, 0.26], [4.76, -0.086, -1.39, 2.85, 0.23], [5.06, -0.085, -1.84, 2.48, 0.2], [5.3, -0.084, -2.3, 2.05, 0.16], [5.5, -0.083, -2.87, 1.45, 0.11]],
    TR=[[0.1, 0.95, -6.1, 2.18, 0.14], [0.46, 0.917, -6.4, 2.03, 0.13], [0.84, 0.885, -6.76, 1.81, 0.115], [1.42, 0.837, -7.32, 1.47, 0.095], [1.96, 0.792, -7.84, 1.17, 0.075], [2.2, 0.772, -8.06, 1.02, 0.065], [2.45, 0.752, -8.5, 0.58, 0.04]],
    fins=[dict(x=0, ymin=1.05, ymax=3.05, zmax=-4.2, zmin=-8.42, hz=-7.4, t=0.14)])
META_FIX['venom'] = dict(
    hull=[[3.42, 0.255, 0.253, -0.264, 0], [3.0, 0.38, 0.416, -0.424, 0], [2.6, 0.472, 0.495, -0.5, 0], [2.05, 0.57, 0.552, -0.58, 0], [1.49, 0.632, 0.582, -0.65, 0], [0.5, 0.662, 0.583, -0.735, 0], [-0.49, 0.635, 0.487, -0.795, 0], [-1.01, 0.58, 0.387, -0.806, 0], [-1.55, 0.498, 0.228, -0.765, 0], [-2.09, 0.413, 0.049, -0.697, 0], [-2.6, 0.32, -0.046, -0.668, 0]],
    WR=[[0.5, -0.12, 1.54, 3.92, 0.42], [1.05, -0.12, 1.3, 3.17, 0.32], [1.46, -0.02, 1.085, 2.775, 0.28], [1.95, -0.01, 0.9, 2.55, 0.26], [2.8, 0, 0.66, 2.26, 0.22], [4.05, 0.03, 0.345, 1.85, 0.165], [5.25, 0.07, 0.045, 1.49, 0.12], [5.9, 0.1, -0.09, 1.31, 0.1]],
    TR=[[0.1, 0.05, -4.645, 1.105, 0.1], [1.0, 0.05, -4.645, 1.105, 0.1], [2.0, 0.05, -4.74, 0.93, 0.07]],
    fins=[dict(x=1.5, ymin=0.05, ymax=0.85, zmax=-4.68, zmin=-5.87, hz=-5.39, t=0.1)])
# Buccaneer S.2: models.ts BU_HULL, BU_LE, BU_TE, BU_FLE, BU_TLE
META_FIX['buccaneer'] = dict(
    hull=[[8.45, 0.165, 0.163, -0.168, 0], [8.0, 0.318, 0.3, -0.335, 0], [7.39, 0.47, 0.433, -0.49, 0], [6.6, 0.58, 0.578, -0.675, 0], [5.5, 0.657, 0.753, -0.81, 0], [4.3, 0.72, 1.019, -0.925, 0], [3.05, 0.782, 1.068, -1, 0],
          [1, 0.86, 0.902, -1.07, 0], [-0.5, 0.888, 0.924, -1.12, 0], [-2.6, 0.935, 0.987, -1.19, 0], [-4.2, 0.955, 1.011, -1.216, 0], [-5.1, 0.895, 0.795, -1.115, 0], [-6.1, 0.745, 0.529, -0.885, 0], [-7.53, 0.508, 0.345, -0.592, 0]],
    WR=[[1.3, 0.1, 2.0, 4.93, 0.45], [1.98, 0.03, 1.305, 4.218, 0.38], [2.46, 0.0, 0.86, 3.944, 0.35], [3.0, -0.05, 0.31, 3.578, 0.3], [3.96, -0.1, -0.41, 3.207, 0.26], [4.7, -0.15, -0.94, 2.953, 0.22], [5.57, -0.2, -1.55, 2.673, 0.18], [6.45, -0.22, -2.165, 2.325, 0.14]],
    TR=[[0.1, 2.42, -6.58, 1.92, 0.15], [1.0, 2.42, -7.04, 1.6, 0.13], [1.745, 2.42, -7.43, 1.31, 0.105], [2.12, 2.42, -7.65, 1.15, 0.09]],
    fins=[dict(x=0, ymin=0.43, ymax=2.6, zmax=-4.85, zmin=-8.85, hz=-7.5, t=0.25)])
# Lightning F.6: models.ts LI_HULL, LI_YL, LI_YT
META_FIX['lightning'] = dict(
    hull=[[6.88, 0.585, 0.577, -0.585, 0], [6.5, 0.607, 0.659, -0.675, 0], [5.8, 0.64, 0.802, -0.835, 0], [5.1, 0.655, 0.905, -0.935, 0], [4.0, 0.66, 0.94, -1.04, 0], [2.8, 0.663, 0.918, -1.1, 0], [2.16, 0.664, 0.912, -1.237, 0], [1.14, 0.655, 0.908, -1.435, 0], [0.22, 0.65, 0.905, -1.556, 0],
          [-0.63, 0.652, 0.9, -1.604, 0], [-2.3, 0.651, 0.887, -1.585, 0], [-3.2, 0.655, 0.87, -1.525, 0], [-4.2, 0.653, 0.852, -1.31, 0], [-4.6, 0.65, 0.845, -1.2, 0], [-5.5, 0.597, 0.825, -1.155, 0], [-6.2, 0.552, 0.81, -1.075, 0], [-7.2, 0.432, 0.78, -0.905, 0]],
    WR=[[0.66, 0.1, 3.79, 5.66, 0.30], [1.0, 0.09, 3.237, 5.493, 0.29], [1.5, 0.07, 2.421, 5.313, 0.27], [2.0, 0.05, 1.58, 5.106, 0.25], [2.5, 0.03, 0.738, 4.81, 0.23], [3.0, 0.01, -0.09, 4.5, 0.2], [4.0, -0.03, -1.667, 2.93, 0.14], [4.8, -0.06, -2.805, 1.74, 0.09], [5.25, -0.08, -3.466, 0.976, 0.05]],
    TR=[[0.6, -0.45, -4.42, 1.963, 0.09], [0.9, -0.45, -4.965, 1.84, 0.085], [1.5, -0.45, -5.86, 1.295, 0.06], [2.1, -0.45, -6.755, 0.49, 0.03]],
    fins=[dict(x=0, ymin=0.8, ymax=3.8, zmax=-3.72, zmin=-7.51, hz=-6.75, t=0.16)])
# T-2 ve F-1: models.ts T2_CORE, T2_BODY, T2_HUMP (kesitler ozel_t2.py'de)
META_FIX['t2'] = META_FIX['f1'] = dict(
    hull=[[9.1, 0.024, 0.046, -0.002, 0], [8.5, 0.192, 0.249, -0.132, 0], [7.9, 0.323, 0.44, -0.194, 0], [7.1, 0.422, 0.597, -0.236, 0], [6.3, 0.489, 0.693, -0.291, 0], [5.5, 0.515, 0.703, -0.31, 0], [4.7, 0.531, 0.866, -0.353, 0], [3.5, 0.572, 0.983, -0.408, 0], [2.84, 0.986, 1.377, -0.438, 0], [1.64, 0.991, 1.24, -0.543, 0], [0.04, 0.961, 1.097, -0.618, 0],
          [-1.56, 0.945, 0.973, -0.702, 0], [-3.16, 0.946, 0.874, -0.791, 0], [-4.36, 0.96, 0.748, -0.82, 0], [-5.06, 0.869, 0.671, -0.757, 0], [-5.21, 0.493, 0.655, -0.044, 0], [-6.46, 0.356, 0.548, -0.021, 0], [-7.26, 0.255, 0.515, 0.017, 0], [-7.86, 0.072, 0.455, 0.273, 0]],
    WR=[[0.95, 0.66, 1.5, 4.12, 0.1], [1.34, 0.6, 0.547, 3.208, 0.18], [1.9, 0.49, 0.002, 2.704, 0.14], [2.5, 0.385, -0.412, 2.338, 0.13], [2.97, 0.3, -0.72, 2.07, 0.12], [3.4, 0.21, -1.005, 1.827, 0.1], [3.75, 0.14, -1.28, 1.578, 0.08], [3.92, 0.105, -1.561, 1.2, 0.05]],
    TR=[[0.25, 0.377, -5.382, 2.218, 0.14], [0.9, 0.188, -5.974, 1.728, 0.11], [1.5, 0.014, -6.521, 1.275, 0.08], [2.15, -0.175, -7.114, 0.786, 0.045]],
    fins=[dict(x=0, ymin=0.6, ymax=2.66, zmax=-3.18, zmin=-7.38, hz=-6.654, t=0.13)])
# Hunter F.6: models.ts HF_HULL, HF_LE, HF_TE
META_FIX['hunter'] = dict(
    hull=[[6.29, 0.216, 0.217, -0.214, 0], [6.1, 0.303, 0.308, -0.303, 0], [5.8, 0.386, 0.41, -0.376, 0], [5.57, 0.423, 0.475, -0.407, 0], [5.1, 0.503, 0.589, -0.495, 0], [4.5, 0.565, 0.604, -0.553, 0], [3.93, 0.6, 0.6, -0.6, 0], [2.94, 0.63, 0.605, -0.645, 0], [1.0, 0.675, 0.66, -0.68, 0],
          [-2.2, 0.687, 0.665, -0.672, 0], [-3.9, 0.668, 0.645, -0.645, 0], [-5.0, 0.623, 0.575, -0.62, 0], [-5.7, 0.57, 0.502, -0.585, 0], [-6.35, 0.502, 0.435, -0.518, 0], [-7.05, 0.397, 0.292, -0.412, 0], [-7.45, 0.287, 0.198, -0.363, 0]],
    WR=[[0.5, 0.021, 2.802, 4.912, 0.418], [0.95, 0.013, 2.317, 4.076, 0.346], [1.352, 0.006, 1.885, 3.823, 0.325], [2, -0.005, 1.216, 3.446, 0.293], [2.7, -0.017, 0.494, 3.038, 0.258], [3.32, -0.028, -0.146, 2.677, 0.228], [3.34, -0.028, 0.005, 2.837, 0.241], [4.1, -0.042, -0.820, 2.353, 0.200], [4.62, -0.051, -1.370, 2.037, 0.173], [4.97, -0.057, -2.000, 1.565, 0.133]],
    TR=[[0.1, 0.9, -5.070, 1.800, 0.144], [0.5, 0.9, -5.503, 1.531, 0.123], [0.9, 0.9, -5.912, 1.279, 0.102], [1.3, 0.9, -6.317, 1.052, 0.084], [1.65, 0.9, -6.800, 0.731, 0.058]],
    fins=[dict(x=0, ymin=0.75, ymax=2.46, zmax=-3.2, zmin=-7.33, hz=-6.6, t=0.12)])
# B-29 ve Tu-4: models.ts SF_RAW, SF_LE, SF_TE, SF_TLE, SF_TTE, SF_FLE (geo_al ortak gövdeyi okuyamaz; motor gövdeleri ozel_tu4.py MO['tup'])
META_FIX['tu4'] = META_FIX['b29'] = dict(
    hull=[[14.93, 0.37, 0.45, -0.285, 0], [14.5, 0.845, 0.86, -0.78, 0], [14, 1.065, 1.1, -1.01, 0], [13, 1.305, 1.38, -1.235, 0], [12, 1.405, 1.456, -1.355, 0], [10, 1.46, 1.462, -1.46, 0], [2, 1.46, 1.46, -1.448, 0], [0, 1.43, 1.435, -1.42, 0], [-2, 1.31, 1.425, -1.23, 0], [-4, 1.195, 1.415, -0.99, 0], [-6, 1.03, 1.39, -0.71, 0], [-8, 0.888, 1.36, -0.43, 0], [-10, 0.765, 1.335, -0.15, 0], [-12, 0.63, 1.32, 0.14, 0], [-14, 0.5, 1.3, 0.417, 0], [-15, 0.3, 1.17, 0.68, 0]],
    WR=[[0.9, -0.22, 6.14, 5.45, 1.0], [3.4, -0.08, 5.87, 5.1, 0.95], [5.4, 0.06, 5.61, 4.66, 0.84], [8.65, 0.27, 5.25, 4.21, 0.7], [13, 0.56, 4.69, 3.53, 0.48], [17, 0.85, 4.21, 2.94, 0.34], [21.5, 1.18, 3.7, 2.3, 0.23]],
    TR=[[0.1, 1.21, -10.31, 3.5, 0.36], [3.5, 1.25, -11.16, 2.31, 0.24], [6.5, 1.28, -11.85, 1.4, 0.15]],
    fins=[dict(x=0, ymin=1.3, ymax=6.44, zmax=-3.71, zmin=-14.6, hz=-12.9, t=0.25)], NR=None, pods=None, nacX=None)
# Su-7B: models.ts SU7_HULL, su7LE, su7Tail
META_FIX['su7b'] = dict(
    hull=[[7.3, 0.503, 0.474, -0.487, 0], [6.9, 0.564, 0.538, -0.54, 0], [6.41, 0.618, 0.627, -0.599, 0], [5.8, 0.666, 0.699, -0.639, 0], [5.0, 0.709, 0.755, -0.648, 0], [4.0, 0.738, 0.79, -0.664, 0], [3.0, 0.75, 0.814, -0.673, 0], [1.5, 0.767, 0.81, -0.677, 0],
          [-0.5, 0.773, 0.811, -0.681, 0], [-2.2, 0.785, 0.845, -0.702, 0], [-3.45, 0.81, 0.892, -0.705, 0], [-4.75, 0.817, 0.898, -0.696, 0], [-5.6, 0.78, 0.88, -0.64, 0], [-6.3, 0.73, 0.85, -0.58, 0], [-7.045, 0.645, 0.762, -0.511, 0]],
    WR=[[0.5, -0.143, 3.757, 5.727, 0.332], [0.9, -0.159, 2.952, 4.922, 0.286], [1.4, -0.18, 2.05, 4.02, 0.233], [1.95, -0.202, 0.966, 3.518, 0.204], [2.45, -0.223, 0.036, 3.116, 0.181], [2.785, -0.236, -0.537, 2.897, 0.168], [3.4, -0.262, -1.588, 2.462, 0.143], [4, -0.286, -2.638, 2.012, 0.117], [4.53, -0.308, -3.565, 1.615, 0.094]],
    TR=[[0.65, -0.043, -4.357, 2.81, 0.14], [1, -0.059, -4.924, 2.407, 0.12], [1.4, -0.077, -5.579, 1.94, 0.097], [1.8, -0.095, -6.256, 1.465, 0.073], [2.2, -0.113, -6.918, 1.009, 0.05], [2.4, -0.122, -7.25, 0.78, 0.039]],
    fins=[dict(x=0, ymin=0.8, ymax=3.12, zmax=0.1, zmin=-8.44, hz=-6.9, t=0.2)])
# MiG-21F-13: models.ts M21_HULL, m21LE, m21Empennage
META_FIX['mig21'] = dict(
    hull=[[6.42, 0.336, 0.313, -0.372, 0], [6.0, 0.374, 0.39, -0.41, 0], [5.6, 0.406, 0.45, -0.452, 0], [5.2, 0.437, 0.505, -0.479, 0], [4.8, 0.467, 0.553, -0.514, 0], [4.37, 0.5, 0.588, -0.553, 0], [3.95, 0.533, 0.604, -0.587, 0],
          [3.3, 0.582, 0.614, -0.605, 0], [2.5, 0.616, 0.619, -0.625, 0], [1.47, 0.622, 0.62, -0.64, 0], [-0.6, 0.622, 0.62, -0.65, 0], [-2.0, 0.612, 0.596, -0.655, 0], [-3.25, 0.585, 0.538, -0.631, 0], [-4.3, 0.545, 0.47, -0.597, 0], [-5.05, 0.49, 0.402, -0.554, 0], [-5.6, 0.432, 0.342, -0.522, 0]],
    WR=[[x_, -0.045 - 0.052 * (x_ - 0.62), 2.5 - 1.509 * (x_ - 0.62), 4.955 - 1.509 * (x_ - 0.62), 0.042 * (4.955 - 1.509 * (x_ - 0.62))] for x_ in (0.5, 1.2, 2.0, 2.9, 3.55)],
    TR=[[x_, 0.01, z_, z_ - t_, 0.05 * (z_ - t_)] for x_, z_, t_ in ((0.5, -3.43, -5.77), (0.97, -4.2, -6.09), (1.47, -5.03, -6.42), (1.92, -5.8, -6.72))],
    fins=[dict(x=0, ymin=0.5, ymax=2.3, zmax=-1.88, zmin=-6.95, hz=-5.4, t=0.12)])
# MiG-19PT: yalnız burnu ayrı (models.ts NIN_HULL_PT)
META_FIX['mig19pt'] = dict(META_FIX['mig19'], hull=[[6.405, 0.49, 0.494, -0.486, 0], [6.1, 0.558, 0.573, -0.558, 0], [5.65, 0.606, 0.624, -0.61, 0], [5.15, 0.64, 0.66, -0.64, 0], [4.71, 0.667, 0.7, -0.66, 0]] + META_FIX['mig19']['hull'][4:])
# Il-28 (Sovyet ve Doğu Alman): gövde DesTube kesitlerinden, kanat ve yatay kuyruk profil işlevlerinden (models.ts ILY_HULL, ilyWing, ilyTail;
# geo_al okuyamaz). Bölgeleri ozel_il28.py ayırır
META_FIX['il28'] = dict(
    hull=[[8.4504, 0.035, -0.045, -0.1, -0.08], [8.4434, 0.071, -0.0155, -0.1155, -0.08], [8.4336, 0.094, -0.0028, -0.1336, -0.08],
          [8.4098, 0.1371, 0.0288, -0.1734, -0.08], [8.362, 0.2006, 0.1102, -0.2286, -0.07], [8.2, 0.34, 0.2551, -0.3649, -0.063], [8.104, 0.4, 0.3116, -0.4478, -0.07],
          [7.931, 0.475, 0.4051, -0.5301, -0.08], [7.757, 0.545, 0.4708, -0.5894, -0.08], [7.591, 0.6, 0.5217, -0.6233, -0.08], [7.408, 0.64, 0.5737, -0.6825, -0.08],
          [7.233, 0.675, 0.6048, -0.7234, -0.075], [6.881, 0.73, 0.6534, -0.7856, -0.07], [6.527, 0.775, 0.6947, -0.8349, -0.07], [6.172, 0.805, 0.7214, -0.8706, -0.075],
          [5.561, 0.83, 0.74, -0.901, -0.08], [5.031, 0.845, 0.755, -0.924, -0.085], [3.084, 0.85, 0.777, -0.94, -0.085], [1.9, 0.85, 0.761, -0.94, -0.09],
          [0.3, 0.85, 0.755, -0.945, -0.095], [-1.487, 0.85, 0.739, -0.95, -0.105], [-2.378, 0.845, 0.712, -0.95, -0.12], [-3.269, 0.84, 0.681, -0.948, -0.13],
          [-3.982, 0.82, 0.659, -0.947, -0.14], [-4.911, 0.79, 0.625, -0.905, -0.145], [-5.644, 0.745, 0.603, -0.853, -0.15], [-6.086, 0.715, 0.59, -0.824, -0.15],
          [-6.75, 0.675, 0.52, -0.792, -0.13], [-7.4, 0.64, 0.478, -0.787, -0.1], [-7.9, 0.61, 0.474, -0.789, -0.1], [-8.15, 0.591, 0.471, -0.786, -0.1],
          [-8.26, 0.583, 0.47, -0.75, -0.1], [-8.46, 0.566, 0.466, -0.655, -0.1]],
    WR=[[x, 0.44 + 0.0015 * x, 0.868 - 0.0085 * x, 3.929 - 0.1957 * x, (3.929 - 0.1957 * x) * (0.11 - 0.00096 * x)] for x in (0.8, 4.0, 7.2, 10.5)],
    TR=[[x, 1.155 + 0.1246 * (x - 0.37), -5.556 - 0.6345 * x, 2.055 - 0.292 * x, 0.23 - 0.045 * x] for x in (0.3, 2.0, 3.7)],
    fins=[dict(x=0, ymin=0.66, ymax=4.3, zmax=-3.99, zmin=-9.79, hz=-8.4, t=0.14)])
if KIND in META_FIX:
    META = {**META, **META_FIX[KIND]}
LEGACY = ('hurricane', 'spitfire', 'bf109e', 'ju87b', 'bf110', 'he111')
# Aynı gövdeyi paylaşan sürümler: bölgeler ve yüzey ayrıntısı temel modelden (RK), boya kendi dalından (KIND)
BASE = {'spitfire5': 'spitfire', 'spitfire9': 'spitfire', 'spitfire14': 'spitfire', 'bf109f': 'bf109e', 'bf109g': 'bf109e', 'seahurricane': 'hurricane', 'hurricane4': 'hurricane'}
RK = BASE.get(KIND, KIND)
ST = STYLES.get(KIND, {})
if RK not in LEGACY:
    assert ST and META.get('WR') and META.get('TR') and META.get('hull'), f'{KIND}: STYLES ayarı ya da model satırları (meta) yok'
objs = []
for part in data:
    pos = np.array(part['pos'], np.float64).reshape(-1, 3)
    nrm = np.array(part['nrm'], np.float64).reshape(-1, 3)
    key = np.round(pos / 2e-4).astype(np.int64)
    uniq, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    tri = inv.reshape(-1, 3)
    ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    tri = tri[ok]
    tn = nrm.reshape(-1, 3, 3)[ok]
    verts = [(p[0], -p[2], p[1]) for p in pos[first]]
    me = bpy.data.meshes.new(part['name'])
    me.from_pydata(verts, [], [tuple(int(i) for i in t) for t in tri])
    me.update()
    if len(me.polygons) == len(tri):
        ln = [(n[0], -n[2], n[1]) for t in tn for n in t]
        me.normals_split_custom_set(ln)
    ob = bpy.data.objects.new(part['name'], me)
    scene.collection.objects.link(ob)
    objs.append(ob)
print('PARCA', len(objs), 'UCGEN', sum(len(o.data.polygons) for o in objs))

PAINT2 = None  # çıplak metal uçakta boyalı yerler (0–1; _aos'un mavi kanalı: gölgelendirici orada metal saymaz)
OZEL = {}


def ozel(adim, *geri):
    # Uçağın kendi doku yerleşimi, bölge, dikiş ve boya adımları (STYLES 'ozel': ozel_<ad>.py, ADIM sırasıyla). Bu dosyanın değişkenleriyle
    # çalışır, yalnız adı verilenler geri alınır; anahtarı olmayan uçakta hiçbir şey yapmaz. 'uv' adımında piksel haritaları daha yoktur:
    # kendi yerleşimini kurmayan dosya o adımda hiç çalışmaz
    if ST.get('ozel'):
        yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"ozel_{ST['ozel']}.py")
        kod = open(yol, encoding='utf-8').read()
        if adim == 'uv' and "ADIM == 'uv'" not in kod and 'metal_ortak.py' not in kod:  # ortak dosya yerleşimi kendisi kurar
            return
        OZEL.update(globals(), ADIM=adim)
        exec(compile(kod, yol, 'exec'), OZEL)
        globals().update({k_: OZEL[k_] for k_ in geri})


# ---------------------------------------------------------------- UV (bütün parçalar tek dokuda)
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
if SAKLI or ORTAK:
    bpy.ops.uv.smart_project()  # yalnız UV katmanı açılsın; köşeler aşağıda saklı yerleşimden
else:
    bpy.ops.uv.smart_project(angle_limit=math.radians(52), island_margin=0.0015, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    ozel('uv')  # kendi yerleşimini kuran uçakta seçim boş kalır: sonraki paketleme bir şey değiştirmez
    bpy.ops.uv.pack_islands(margin=0.0015, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
if not SAKLI and not ORTAK:
    for o in objs:
        for d in o.data.uv_layers.active.data:
            d.uv = (0.02 + d.uv[0] * 0.98, 0.02 + d.uv[1] * 0.98)
if SAKLI:
    n_ = 0
    for o in objs:
        m_ = len(o.data.loops) * 2
        o.data.uv_layers.active.data.foreach_set('uv', SAKLI['uv'][n_:n_ + m_])
        n_ += m_
    KARO_TXO = float(SAKLI['txo'][0])
elif KARO:
    def karo_txo():
        # Doku pikselinin yüzeydeki boyu bütün uçaktan (karodan karoya çizgi kalınlığı değişmesin): UV alanıyla ağırlıklı ortanca.
        # İşlevin içinde: genel adlar uçağın reçetesindeki aynı adlı işlevi eziyordu (ozel, OZEL; F8U-2'nin c_'si)
        dn = []
        for o in objs:
            uv = o.data.uv_layers.active.data
            for p in o.data.polygons:
                a, b, c = (uv[i].uv for i in p.loop_indices)
                al = abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
                if al > 0 and p.area > 0:
                    dn.append((math.sqrt(p.area / al) / 4096, al))
        dn.sort()
        yar = np.cumsum([v[1] for v in dn])
        return dn[int(np.searchsorted(yar, yar[-1] / 2))][0]

    if ORTAK:
        n_ = f_ = 0
        for o in objs:
            m_, k_ = len(o.data.loops) * 2, len(o.data.polygons)
            o.data.uv_layers.active.data.foreach_set('uv', ORTAK['uv'][n_:n_ + m_])
            p_ = ORTAK['parca'][f_:f_ + k_]
            if k_ and not np.isnan(p_[0]):  # kendi parça numarası olmayan nesne NaN yazılır
                o.data.attributes.new('parca', 'FLOAT', 'FACE').data.foreach_set('value', p_)
            n_, f_ = n_ + m_, f_ + k_
        KARO_TXO = float(ORTAK['txo'][0])
    else:
        KARO_TXO = karo_txo()
        if YER:
            uv_, pr_ = [np.empty(len(o.data.loops) * 2, np.float32) for o in objs], [np.full(len(o.data.polygons), np.nan, np.float32) for o in objs]
            for o, a_, p_ in zip(objs, uv_, pr_):
                o.data.uv_layers.active.data.foreach_get('uv', a_)
                if 'parca' in o.data.attributes:
                    o.data.attributes['parca'].data.foreach_get('value', p_)
            np.save(YER + '_uv.npy', np.concatenate(uv_))
            np.save(YER + '_txo.npy', np.array([KARO_TXO]))
            np.save(YER + '_parca.npy', np.concatenate(pr_))
    m_ = PAY / TEX
    for o in objs:
        for d in o.data.uv_layers.active.data:
            d.uv = (m_ + (d.uv[0] * 2 - KARO[0]) * (1 - 2 * m_), m_ + (d.uv[1] * 2 - KARO[1]) * (1 - 2 * m_))
if SAKLA and not SAKLI:
    uv_ = [np.empty(len(o.data.loops) * 2, np.float32) for o in objs]
    for o, a_ in zip(objs, uv_):
        o.data.uv_layers.active.data.foreach_get('uv', a_)
    sakla(uv=np.concatenate(uv_), txo=np.array([KARO_TXO if KARO else 0.0]))
sure('yerleşim')

# ---------------------------------------------------------------- konum, normal, parça kimliği haritaları
def img(name, res, fill, flt=True):
    im = bpy.data.images.new(name, res, res, alpha=True, float_buffer=flt)
    im.generated_color = fill
    im.colorspace_settings.name = 'Non-Color'
    return im


scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.render.bake.margin = 8
def part_id(name):
    if name == 'solid':
        return 1
    for pre, i in (('j:aileron', 2), ('j:elevator', 3), ('j:rudder', 4), ('j:flap', 6)):
        if name.startswith(pre):
            return i
    return 5


def tek_ag():
    # Pişirici her nesne için bütün dokuyu baştan dolaşır (4K karoda nesne başına ~2 sn, 30–40 nesne × 3 harita): parçalar yalnız pişirirken
    # tek ağda birleşir, kimlik yüz özniteliğinde taşınır. Asıl nesneler yerinde durur, çizimden gizlenir
    kop = []
    for o in objs:
        k_ = o.copy()
        k_.data = o.data.copy()
        if 'parca' not in k_.data.attributes:
            a_ = k_.data.attributes.new('parca', 'FLOAT', 'FACE')
            a_.data.foreach_set('value', np.full(len(k_.data.polygons), part_id(o.name) / 10.0, np.float32))
        scene.collection.objects.link(k_)
        kop.append(k_)
    for o in objs:
        o.hide_render = True
    bpy.ops.object.select_all(action='DESELECT')
    for k_ in kop:
        k_.select_set(True)
    bpy.context.view_layer.objects.active = kop[0]
    bpy.ops.object.join()
    t_ = bpy.context.view_layer.objects.active
    t_.name = 'tek'
    return t_


def tek_sil():
    global TEK
    if TEK is not None:
        me_ = TEK.data
        bpy.data.objects.remove(TEK, do_unlink=True)
        bpy.data.meshes.remove(me_)
        TEK = None
        for o in objs:
            o.hide_render = False


TEK = None


def bake_emit(target, fn):
    global TEK
    if TEK is None:
        TEK = tek_ag()
    for o in (TEK,):
        mat = bpy.data.materials.new(f'b_{o.name}')
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(em.outputs[0], out.inputs[0])
        fn(o, nt, em)
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.image = target
        nt.nodes.active = tn
        o.data.materials.clear()
        o.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    TEK.select_set(True)
    bpy.context.view_layer.objects.active = TEK
    scene.cycles.samples = 1
    bpy.ops.object.bake(type='EMIT', margin=8, use_clear=False)  # tek nesnede varsayılan, parça aralarını da yazıp kaplı sayar
    return np.array(target.pixels[:], np.float32).reshape(target.size[1], target.size[0], 4)


def geo_fn(socket):
    def f(o, nt, em):
        g = nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(g.outputs[socket], em.inputs['Color'])
    return f


def id_fn(o, nt, em):
    if 'parca' in o.data.attributes:
        # Uçağın tarifi ('uv' adımı) yüzlere kendi parça numarasını yazdıysa: 10–29 sabit gövdenin parçaları, 30 ve üstü takım kapakları
        a_ = nt.nodes.new('ShaderNodeAttribute')
        a_.attribute_name = 'parca'
        nt.links.new(a_.outputs['Fac'], em.inputs['Color'])
        return
    em.inputs['Color'].default_value = (part_id(o.name) / 10.0, 0, 0, 1)


if SAKLI:
    Pp, Np = SAKLI.pop('pos'), SAKLI.pop('nrm')
    pid = SAKLI.pop('kim').astype(np.int32)
    cover = pid > 0
    Ip = None
else:
    Pp = bake_emit(img('pos', RES, (0, 0, 0, 0)), geo_fn('Position'))
    Np = bake_emit(img('nrm', RES, (0, 0, 0, 0)), geo_fn('Normal'))
    Ip = bake_emit(img('kimlik', RES, (0, 0, 0, 0)), id_fn)
    cover = Ip[..., 3] > 0.5
    pid = np.rint(Ip[..., 0] * 10).astype(np.int32) * cover
    sakla(pos=Pp[..., :3], nrm=Np[..., :3], kim=pid.astype(np.uint8))
    tek_sil()
sure('konum haritaları')
PARCA = pid  # uçağın tarifi için ham parça numaraları; bu dosyanın geri kalanı yalnız genel numaraları bilir
if pid.max() >= 10:
    PARCA = pid.astype(np.uint8)
    pid = np.where(pid >= 30, 5, np.where(pid >= 10, 1, pid)).astype(np.int32)
x, y, z = Pp[..., 0], Pp[..., 2], -Pp[..., 1]
nx, ny, nz = Np[..., 0], Np[..., 2], -Np[..., 1]
ax = np.abs(x)
del Ip

# Okunur dikiş ve perçin (2026-12-19): dikiş (2,2 mm) ve perçin (2,6 mm) çıkış dokusunun pikselinden (avcıda ~5 mm, ağır
# bombardımanda ~1 cm) inceydi; 4096'dan 2048'e küçültmede oluğun iki yamacı birbirini götürüyor, normal haritası ve dikiş kiri
# neredeyse düz kalıyordu (P-47'de panel çizgisi hiç görünmüyordu). Genişlikler çıkış pikseline göre büyür, derinlik eğim okunur
# kalacak kadar artar; dikiş ve perçin kiri boyaya da işlenir (aşağıda "Dikiş kiri").
_dd = np.linalg.norm(np.roll(Pp[..., :3], -1, 1) - np.roll(Pp[..., :3], 1, 1), axis=-1) / 2
_ok = cover & np.roll(cover, -1, 1) & np.roll(cover, 1, 1)
TXO = KARO_TXO if KARO else float(np.median(_dd[_ok])) * (RES // TEX)
del _dd, _ok
# 4K dokuda piksel başına daha geniş: çizgi yarıya inerse uzaktan silinir (gerçeğe yakın kalır: dikiş ~4 mm, perçin ~7 mm çap)
KQ = 1.42 if KARO else 1.0
SW = max(1.0, 0.8 * KQ * TXO / 0.0022)  # dikiş genişliği çarpanı
SG = min(SW ** 0.85, 3.6)  # dikiş derinliği çarpanı (büyük uçakta tavan: B-17'de ızgara ağırlaşıyordu)
RS = SW ** 0.5  # vida halkası çarpanı
RW = max(1.0, 0.7 * KQ * TXO / 0.0026)  # perçin yarıçapı çarpanı
RG = 1.6 * RW ** 0.85  # perçin derinliği çarpanı
print('DOKU PIKSELI', round(TXO * 1000, 2), 'mm', 'SW', round(SW, 2), 'RW', round(RW, 2))

# ---------------------------------------------------------------- bölgeler
solid = pid == 1
ail, elev, rud, flp = pid == 2, pid == 3, pid == 4, pid == 6
spat = np.zeros_like(solid)
nac = np.zeros_like(solid)  # motor nacelleri (çift motorlu)
NAC = False  # genel yolda nacelle var mı
nrel = np.zeros(nac.shape, np.float32)  # nacelle ekseninden yükseklik / yarıçap (genel yol)
if RK == 'hurricane':
    tailplane = solid & (z < -4.5) & (ax > 0.17) & (np.abs(y - 0.08) < 0.22)
    fin = solid & (z < -4.3) & (ax < 0.17) & (y > 0.12)
    wing = solid & (ax > 0.56) & (y < -0.05) & (y > -1.05) & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin
    fabric_fus = fus & (z < -1.45)
    fabric = fabric_fus | ail | elev | rud
elif RK == 'spitfire':
    # Spitfire Mk I: eliptik kanat (6° dihedral), kanat altı radyatör ve yağ soğutucu; metal gövde ve kanat, kumaş dümenler
    yAt = -0.7 + (ax - 0.47) * math.tan(math.radians(6))
    tailplane = solid & (z < -4.6) & (ax > 0.12) & (np.abs(y - 0.14) < 0.13)
    fin = solid & (z < -4.1) & (ax < 0.12) & (y > 0.3) & ~tailplane
    wing = solid & (ax > 0.45) & (np.abs(y - yAt) < 0.38) & (z > -1.9) & (z < 1.2) & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin
    fabric = ail | elev | rud
elif RK == 'bf109e':
    # Bf 109 E: alçak kanat (6,5° dihedral), kanat altı radyatörleri, destekli yatay kuyruk; bütünüyle metal
    yAt = -0.33 + (ax - 0.44) * math.tan(math.radians(6.5))
    tailplane = solid & (z < -4.4) & (ax > 0.13) & (np.abs(y - 0.82) < 0.13)
    fin = solid & (z < -4.1) & (ax < 0.13) & (y > 0.55) & ~tailplane
    wing = solid & (ax > 0.42) & (np.abs(y - yAt) < 0.32) & (z > -1.3) & (z < 0.95) & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin
    fabric = np.zeros_like(solid)
elif RK == 'bf110':
    # Bf 110 C: alçak kanat (~4,5° dihedral), x ±2,34'te DB 601 nacelleri (kesitleri oyunun NR satırları), yatay kuyruğun
    # uçlarında iki dikey kuyruk; bütünüyle metal. Kanat satırları oyunun WR'si: [x, y, hücum kenarı z, veter, kalınlık]
    WR = np.array([[0.4, -0.428, 1.943, 3.514, 0.5], [0.5, -0.42, 1.914, 3.428, 0.48], [2.6, -0.252, 1.629, 2.572, 0.38], [5, -0.06, 1.429, 2.043, 0.25],
                   [7.5, 0.14, 1.171, 1.428, 0.13], [8.08, 0.186, 1.071, 1.257, 0.09], [8.14, 0.191, 0.886, 0.857, 0.02]])
    NR = np.array([[-1.686, 0.04, -0.3, -0.56], [-0.971, 0.25, 0.07, -0.86], [0.171, 0.42, 0.21, -1.08], [1.6, 0.47, 0.29, -1.08], [2.6, 0.44, 0.24, -0.86], [3.171, 0.3, 0.2, -0.44]])
    wy_ = np.interp(ax, WR[:, 0], WR[:, 1])
    wle = np.interp(ax, WR[:, 0], WR[:, 2])
    wch = np.interp(ax, WR[:, 0], WR[:, 3])
    wt = np.interp(ax, WR[:, 0], WR[:, 4])
    nw, ntop, nbot = (np.interp(z, NR[:, 0], NR[:, i]) for i in (1, 2, 3))
    nac = solid & (np.abs(ax - 2.34) < nw + 0.03) & (y < ntop + 0.03) & (y > nbot - 0.03) & (z > -1.72) & (z < 3.62)
    tailplane = solid & (z < -5.9) & (ax > 0.1) & (ax < 2.22) & (np.abs(y - 0.257) < 0.1)
    fin = solid & (z < -5.9) & (np.abs(ax - 2.32) < 0.13) & (y > -0.36) & ~tailplane
    wing = solid & (ax > 0.45) & (np.abs(y - wy_) < wt * 0.7 + 0.05) & (z < wle + 0.08) & (z > wle - wch - 0.1) & ~nac & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin & ~nac
    fabric = np.zeros_like(solid)
elif RK == 'he111':
    # He 111 H: geniş eliptik kanat, kanadın önünde iki Jumo 211 nacellesi (x ±2,58, halka radyatörlü), tek dikey kuyruk,
    # karında nişancı gondolu (Bola); bütünüyle metal. Satırlar oyunun WR / NR'si
    WR = np.array([[0.75, -0.1, 5.822, 5.746, 0.9], [1, -0.1, 5.822, 4.496, 0.82], [3.2, -0.1, 5.822, 4.839, 0.72], [5.4, 0.087, 5.298, 4.154, 0.55],
                   [10.3, 0.504, 4.108, 2.661, 0.25], [11, 0.563, 3.503, 1.713, 0.12], [11.3, 0.589, 2.898, 0.242, 0.02]])
    NR = np.array([[3.342, 0.04, 0, -0.25], [4.41, 0.38, 0.22, -0.45], [5.721, 0.58, 0.35, -0.62], [6.83, 0.55, 0.42, -0.66], [7.374, 0.42, 0.3, -0.52]])
    NAC_X = 2.58
    wy_ = np.interp(ax, WR[:, 0], WR[:, 1])
    wle = np.interp(ax, WR[:, 0], WR[:, 2])
    wch = np.interp(ax, WR[:, 0], WR[:, 3])
    wt = np.interp(ax, WR[:, 0], WR[:, 4])
    nw, ntop, nbot = (np.interp(z, NR[:, 0], NR[:, i]) for i in (1, 2, 3))
    nac = solid & (np.abs(ax - NAC_X) < nw + 0.03) & (y < ntop + 0.03) & (y > nbot - 0.03) & (z > 3.3) & (z < 7.95)
    tailplane = solid & (z < -5.1) & (ax > 0.12) & (ax < 3.95) & (np.abs(y - 0.101) < 0.12)
    fin = solid & (z < -4.9) & (ax < 0.2) & (y > 0.45) & ~tailplane
    wing = solid & (ax > 0.88) & (np.abs(y - wy_) < wt * 0.6 + 0.05) & (z < wle + 0.08) & (z > wle - wch - 0.1) & ~nac & ~tailplane
    bola = solid & (ax < 0.36) & (y < -0.6) & (z > -0.85) & (z < 2.2)
    # Takım teknesi ve çene radyatörü (2026-12-22): nacellenin altında, kanadın altından aşağı (kapalı kapaklar teknenin altı)
    tub = solid & (np.abs(ax - NAC_X) < 0.56) & (y < -0.4) & (z > 2.0) & (z < 6.5) & ~wing
    fus = solid & ~wing & ~tailplane & ~fin & ~nac & ~tub
    fabric = np.zeros_like(solid)
elif RK == 'ju87b':  # ters martı kanat, sabit takım tozlukları, çene radyatörü; bütünüyle metal
    WR = np.array([[0.6, -0.38, 0.222, 3.358, 0.54], [1.5, -0.6, 0.198, 3.025, 0.5], [3, -0.35, 0.074, 2.691, 0.36], [5, -0.017, -0.049, 1.951, 0.22],
                   [6.5, 0.233, -0.173, 1.148, 0.13], [6.85, 0.292, -0.272, 0.74, 0.08], [6.9, 0.3, -0.457, 0.494, 0.02]])
    spat = solid & (ax > 1.1) & (ax < 1.85) & (y < -0.72)  # tozluk ve bacak kaportası
    tailplane = solid & (z < -6.15) & (ax > 0.15) & (np.abs(y - 0.593) < 0.16)
    fin = solid & (z < -5.5) & (ax < 0.18) & (y > 0.5) & ~tailplane
    wy_ = np.interp(ax, WR[:, 0], WR[:, 1])
    wing = solid & (ax > 0.5) & (np.abs(y - wy_) < 0.4) & (z < 0.45) & (z > -3.3) & ~spat & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin & ~spat
    fabric = np.zeros_like(solid)
else:
    # Genel yol: kanat WR'den (veter düzlemi, hücum kenarı, veter, kalınlık), yatay kuyruk TR'den, nacelle NR'den, dikey
    # kuyruklar hingedFin satırlarından, gövde kesitleri hull'dan (gövdenin ortası ve yarı eni z'ye göre)
    WR, TR, HULL = np.array(META['WR'], np.float64), np.array(META['TR'], np.float64), np.array(META['hull'], np.float64)
    wy_, wle, wch, wt = (np.interp(ax, WR[:, 0], WR[:, i]) for i in (1, 2, 3, 4))
    HZ = HULL[np.argsort(HULL[:, 0])]
    hcy = np.interp(z, HZ[:, 0], (HZ[:, 2] + HZ[:, 3]) / 2)
    hwz = np.maximum(np.interp(z, HZ[:, 0], HZ[:, 1]), 0.12)
    Z0, Z1 = float(HZ[0, 0]), float(HZ[-1, 0])
    TY = np.interp(ax, TR[:, 0], TR[:, 1])  # yatay kuyruğun yüksekliği açıklığa göre (dihedralli kuyruk)
    tailplane = solid & (z < TR[:, 2].max() + 0.12) & (ax > TR[:, 0].min() + 0.02) & (ax < TR[:, 0].max() + 0.05) & (np.abs(y - TY) < TR[:, 4].max() * 0.7 + 0.05)
    fin = np.zeros_like(solid)
    for f_ in META.get('fins', []):
        fin |= solid & (z < f_['zmax'] + 0.12) & (np.abs(ax - abs(f_['x'])) < f_['t'] + 0.1) & (y > f_['ymin'] - 0.08)
    fin &= ~tailplane
    if ST.get('fin_face'):
        # Yandaki dikey kuyrukların yatay kuyruk hizasındaki yan yüzleri dikey kuyruğa (Lancaster, Halifax; 2026-12-22): yatay
        # kuyruğun şeridi dikey kuyruğun kalınlığına uzanıyor, dikey kuyrukta kamuflaj kuşağı kalıyordu
        ff_ = np.zeros_like(solid)
        for f_ in META.get('fins', []):
            ff_ |= tailplane & (np.abs(ax - abs(f_['x'])) < f_['t'] + 0.1) & (np.abs(nx) > 0.6)
        tailplane &= ~ff_
        fin |= ff_
    PODS = META.get('pods') or ([{'x': META['nacX'], 'dy': 0, 'dz': 0}] if META.get('nacX') is not None else [])
    NAC = bool(META.get('NR')) and len(PODS) > 0
    if NAC:
        NR = np.array(META['NR'], np.float64)
        NR = NR[np.argsort(NR[:, 0])]
        NCY = float(((NR[:, 2] + NR[:, 3]) / 2).mean())
        for p_ in PODS:
            zz, yy = z - p_['dz'], y - p_['dy']
            nw_, nt_, nb_ = (np.interp(zz, NR[:, 0], NR[:, i]) for i in (1, 2, 3))
            m_ = solid & (np.abs(ax - p_['x']) < nw_ + 0.03) & (yy < nt_ + 0.03) & (yy > nb_ - 0.03) & (zz > NR[0, 0] - 0.05) & (zz < NR[-1, 0] + 0.6)
            # Nacellede yükseklik (eksenden, yarıçapa göre): boyanın üst ve alt ayrımı bundan (jet nacellelerinin normali içe bakıyor)
            nrel = np.where(m_, (yy - (nt_ + nb_) / 2) / np.maximum((nt_ - nb_) / 2, 0.08), nrel)
            nac |= m_
    zs_ = np.linspace(WR[0, 2] - WR[0, 3], WR[0, 2], 24)
    AXW = float(np.interp(zs_, HZ[:, 0], HZ[:, 1]).max()) + 0.03
    wing = solid & (ax > AXW) & (np.abs(y - wy_) < wt * 0.6 + 0.05) & (z < wle + 0.08) & (z > wle - wch - 0.1) & ~nac & ~tailplane
    if META.get('WR2'):
        # Çift kanatlı (Hs 123): alt kanat WR2'den. Kanat satırına bağlı her şey (kiriş, nervür, bakım kapağı, boya ayrımı) alt
        # kanatta onun satırlarından; üst kanat gövdenin üstünden geçer, ortası da kanat sayılır
        WR2 = np.array(META['WR2'], np.float64)
        YSPLIT = (float(WR[:, 1].mean()) + float(WR2[:, 1].mean())) / 2
        lw_ = y < YSPLIT
        wy_, wle, wch, wt = (np.where(lw_, np.interp(ax, WR2[:, 0], WR2[:, i]), a_) for i, a_ in zip((1, 2, 3, 4), (wy_, wle, wch, wt)))
        wing = solid & (lw_ & (ax > AXW) | ~lw_) & (np.abs(y - wy_) < wt * 0.6 + 0.05) & (z < wle + 0.08) & (z > wle - wch - 0.1) & ~nac & ~tailplane
    fus = solid & ~wing & ~tailplane & ~fin & ~nac
    ozel('bolge', 'tailplane', 'fin', 'fus')
    fabric = np.zeros_like(solid)
    for p_ in ST.get('fabric', ()):
        fabric |= {'ail': ail, 'elev': elev, 'rud': rud, 'flap': flp}[p_]
metal = cover & ~fabric


# ---------------------------------------------------------------- gürültü (değer gürültüsü, 3B)
def hash3(ix, iy, iz):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def vnoise(px, py, pz):
    ix, iy, iz = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64), np.floor(pz).astype(np.int64)
    fx, fy, fz = px - ix, py - iy, pz - iz
    sx, sy, sz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    # Sekiz köşenin hash3'ü: çarpımlar ve ağırlıkların ortak kısmı bir kez; karıştırmanın yalnız alt 32 biti gerekli (sonuç bit bit aynı)
    hx, hy, hz = ix * 73856093, iy * 19349663, iz * 83492791
    hx, hy, hz = (hx, hx + 73856093), (hy, hy + 19349663), (hz, hz + 83492791)
    wx, wy, wz = (1 - sx, sx), (1 - sy, sy), (1 - sz, sz)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            hxy, wxy = hx[dx] ^ hy[dy], wx[dx] * wy[dy]
            for dz in (0, 1):
                h = hxy ^ hz[dz]
                h = (h ^ (h >> 13)).astype(np.uint32)
                h *= np.uint32(1274126177)
                h ^= h >> 16
                h &= 0xFFFF
                v = h.astype(np.float32)
                v /= 65535.0
                out = out + wxy * wz[dz] * v
    return out


HAVUZ = None


def _havuz():
    global HAVUZ
    if HAVUZ is None:
        from concurrent.futures import ThreadPoolExecutor
        HAVUZ = ThreadPoolExecutor(int(os.environ.get('DOKU_IS', '8')))
    return HAVUZ


def satirlar(fn, n, n_=1 << 15):
    # Yerinde hesap: fn(ilk, son) satır dilimlerinde, birden çok iş parçacığında
    list(_havuz().map(lambda b_: fn(b_, min(b_ + n_, n)), range(0, n, n_)))


def parcali(fn, *dizi, n_=1 << 15):
    # Eleman eleman hesap küçük parçalarda ve birden çok iş parçacığında: önbelleğe sığar, büyük ara diziler kurulmaz; sonuç bölünmeden
    # yapılanla bit bit aynı (2027-01-01; 4K karoda boya adımının çoğu tek çekirdekte gürültüye gidiyordu)
    global HAVUZ
    dizi = np.broadcast_arrays(*dizi)
    n = dizi[0].size
    if n <= n_:
        return fn(*dizi)
    _havuz()
    duz = [a.reshape(-1) for a in dizi]
    ilk = fn(*(a[:n_] for a in duz))
    out = np.empty(n, ilk.dtype)
    out[:n_] = ilk

    def is_(b):
        out[b:b + n_] = fn(*(a[b:b + n_] for a in duz))
    list(HAVUZ.map(is_, range(n_, n, n_)))
    return out.reshape(dizi[0].shape)


def fbm(px, py, pz, oct=4):
    return parcali(lambda a_, b_, c_: fbm1(a_, b_, c_, oct), px, py, pz)


def fbm1(px, py, pz, oct):
    s, a, t = 1.0, 0.5, 0.0
    for _ in range(oct):
        t = t + a * vnoise(px * s, py * s, pz * s)
        s *= 2.03
        a *= 0.5
    return t / (1 - 0.5 ** oct)


# ---------------------------------------------------------------- yükseklik (m): panel, perçin, vida, kumaş
H = np.zeros((RES, RES), np.float32)
cav = np.zeros((RES, RES), np.float32)  # dikiş kiri için


def seam(d, w=0.0022):
    w = w * SW
    return np.clip(1 - np.abs(d) / w, 0, 1) ** 1.5


def rivet_row(along, across, pitch, r=0.0026, offs=(-0.011, 0.011)):
    r = r * RW

    def sira(along, across):
        a = np.mod(along, pitch) - pitch / 2
        out = np.zeros_like(along)
        for o in offs:
            out = np.maximum(out, np.clip(1 - np.sqrt(a * a + (across - o) ** 2) / r, 0, 1))
        return out
    return parcali(sira, along, across)



def rib_tapes(coord, mask, step=0.12):
    p_ = np.mod(coord, step) / step
    tape = np.clip(1 - np.abs(p_ - 0.5) / 0.09, 0, 1)
    return mask * (0.0016 * tape - 0.0013 * np.sin(math.pi * p_))


def rect(u0, u1, v0, v1, uu, vv, mask, w=0.0018):
    e = np.minimum.reduce([np.abs(uu - u0), np.abs(uu - u1), np.abs(vv - v0), np.abs(vv - v1)])
    inside = (uu > u0 - w) & (uu < u1 + w) & (vv > v0 - w) & (vv < v1 + w)
    return seam(e, w) * inside * mask


if RK == 'hurricane':
    # Metal gövde (burun ve kokpit): kaporta panelleri, Dzus vidaları (halka), kokpit kapakları (Mk IV'ün burnu 0,1 m uzun)
    th = np.arctan2(y + 0.2, x)
    arc = th * 0.5
    for zf in (2.45, 1.95, 1.6, 1.25, 0.62, 0.17, -0.14, -0.75, -1.45):
        zf = zf + (0.1 if KIND == 'hurricane4' and zf > 1.0 else 0.0)
        d = z - zf
        m_ = fus & (z > -1.6)
        g = seam(d) * m_
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
        a = np.mod(arc, 0.12) - 0.06
        rr = np.sqrt(a * a + (d - 0.018) ** 2)
        ring = np.clip(1 - np.abs(rr - 0.007 * RS) / (0.0022 * RS), 0, 1) * m_ * (z > 0.1)
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    for a0 in (0.45, 1.2, 1.95, 2.7, -0.45, -1.2, -1.95, -2.7):
        da = np.angle(np.exp(1j * (th - a0))) * 0.5
        m_ = fus & (z > -1.45) & (z < 2.5)
        g = seam(da) * m_
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(z, da, 0.05) * m_

    # Kumaş arka gövde: ahşap kirişlerin üstünde gerilmiş kumaş (kirişte sırt, arada hafif çöküntü), çerçeve bantları
    s_arc = np.angle(np.exp(1j * (th - math.pi / 2))) * 0.52
    per = 0.17
    ph = np.mod(s_arc, per) / per
    ridge = np.exp(-((ph - 0.5) / 0.07) ** 2)
    H += fabric_fus * (0.0035 * ridge - 0.0012 * np.sin(math.pi * ph))
    for zf in np.arange(-1.7, -6.0, -0.48):
        H += fabric_fus * 0.0004 * np.clip(1 - np.abs(z - zf) / 0.02, 0, 1)

    # Kumaş kumanda yüzeyleri: nervür bantları (veter yönünde), aralarında çekme çöküntüsü
    pass


    H += rib_tapes(ax, ail | elev)
    H += rib_tapes(y, rud, 0.11)

    # Metal kanat: kirişler, nervür perçinleri, silah bölmesi kapakları (dış kanat üstü), kök panel çizgileri
    W = dict(x0=1.45, z=1.02, root=2.406, tipX=5.57, tip=1.2, sweep=0.395)
    span = W['tipX'] - W['x0']
    f = np.clip((ax - W['x0']) / span, 0, 1)
    zle = W['z'] - W['sweep'] * f
    ch = W['root'] + (W['tip'] - W['root']) * f
    xc = (zle - z) / np.maximum(ch, 0.3)
    xc = np.where(ax < W['x0'], (1.02 - z) / 2.4, xc)
    for sp in (0.12, 0.6):
        d = (xc - sp) * ch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.05) * wing
    rr_ = np.mod(ax - 0.5, 0.42) - 0.21
    H -= 0.00015 * RG * rivet_row(z, rr_, 0.045, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    up_w = ny > 0.3


    def rect(u0, u1, v0, v1, uu, vv, mask, w=0.0018):
        e = np.minimum.reduce([np.abs(uu - u0), np.abs(uu - u1), np.abs(vv - v0), np.abs(vv - v1)])
        inside = (uu > u0 - w) & (uu < u1 + w) & (vv > v0 - w) & (vv < v1 + w)
        return seam(e, w) * inside * mask


    for (u0, u1, v0, v1) in ((1.85, 2.62, 0.16, 0.5), (3.0, 3.4, 0.08, 0.3), (0.7, 1.35, 0.15, 0.55)):
        g = rect(u0, u1, v0 * 1.0, v1, ax, xc, wing & up_w)
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    # Yatay ve dikey kuyruğun sabit kısmı (metal): kiriş hizası perçinleri
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00015 * RG * rivet_row(coord, np.mod(z + 10, 0.3) - 0.15, 0.045, offs=(0.0,)) * msk


elif RK == 'spitfire':
    # Spitfire: Merlin kaportası (yangın perdesinin önü, z > 0,99) panelleri ve vidaları; gövde çerçeveleri ve kirişleri perçinli
    th = np.arctan2(y + 0.25, x)
    arc = th * 0.45
    # Mk XIV'ün Griffon kaportası 0,74 m uzun: kaporta dikişleri yangın perdesinden göbeğe dek yeniden dağılır
    cowl = (3.13, 2.6, 2.05, 1.5, 0.99) if KIND == 'spitfire14' else (2.39, 1.95, 1.4, 0.99)
    for zf in cowl + (0.35, -0.25, -0.9, -1.45, -1.95, -2.45, -2.95, -3.45, -3.95, -4.45, -4.95, -5.45):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.036) * fus * (z < 0.99)
        a_ = np.mod(arc, 0.1) - 0.05
        ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * fus * (z > 0.97)
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    for a0 in (0.6, 1.3, 1.95, 2.6, -0.6, -1.3, -1.95, -2.6):
        da = np.angle(np.exp(1j * (th - a0))) * 0.45
        g = seam(da) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.04) * fus * (z < 0.99)
    # Kanat: ana kiriş (~%25, D kutusu), arka kiriş (~%65), nervürler, silah ve mermi kapakları
    WRs = np.array([[0.47, 468, 1000], [0.6, 468, 944], [0.8, 468, 919], [1.5, 470, 916], [2.3, 478, 903], [3.0, 488, 885],
                    [3.7, 503, 860], [4.3, 522, 828], [4.8, 549, 787], [5.2, 581, 743], [5.45, 606, 691], [5.615, 632, 654]])
    zle = np.interp(ax, WRs[:, 0], (673 - WRs[:, 1]) / 182)
    ch = np.interp(ax, WRs[:, 0], (WRs[:, 2] - WRs[:, 1]) / 174.5)
    xc = (zle - z) / np.maximum(ch, 0.25)
    for sp in (0.25, 0.65):
        d = (xc - sp) * ch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    rr_ = np.mod(ax - 0.47, 0.34) - 0.17
    H -= 0.00016 * RG * rivet_row(z, rr_, 0.042, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    for (u0, u1, v0, v1) in ((2.0, 3.15, 0.27, 0.5), (2.0, 3.15, 0.08, 0.24), (0.7, 1.2, 0.3, 0.55)):
        g = rect(u0, u1, v0, v1, ax, xc, wing & (ny > 0.3))
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    # Kumaş dümenler ve kanatçıklar: nervür bantları
    H += rib_tapes(ax, ail | elev)
    H += rib_tapes(y, rud, 0.11)
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.26) - 0.13, 0.04, offs=(0.0,)) * msk
elif RK == 'bf109e':
    # Bf 109 E: kaporta (yangın perdesinin önü, z > 0,92) panelleri ve vidaları; gövde çerçeveleri ve boyuna dikişler perçinli
    th = np.arctan2(y - 0.05, x)
    arc = th * 0.42
    for zf in (2.41, 2.0, 1.45, 0.92, 0.06, -0.55, -1.32, -1.75, -2.18, -2.61, -3.04, -3.47, -3.9, -4.33, -4.76, -5.15):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.036) * fus * (z < 0.92)
        a_ = np.mod(arc, 0.1) - 0.05
        ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * fus * (z > 0.9)
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    for a0 in (0.55, 1.25, 1.9, 2.6, -0.55, -1.25, -1.9, -2.6):
        da = np.angle(np.exp(1j * (th - a0))) * 0.42
        g = seam(da) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.04) * fus * (z < 0.92)
    # Kanat: ana kiriş (~%40) ve arka kiriş (~%70), dış kanatta slat dikişi, nervürler, MG FF kapağı
    WRe = np.array([[0.44, 0.875, 2.07], [1.5, 0.79, 1.85], [2.7, 0.68, 1.62], [3.9, 0.57, 1.38], [4.45, 0.5, 1.2], [4.75, 0.4, 0.92], [4.9, 0.22, 0.45], [4.935, 0.06, 0.12]])
    zle = np.interp(ax, WRe[:, 0], WRe[:, 1])
    ch = np.interp(ax, WRe[:, 0], WRe[:, 2])
    xc = (zle - z) / np.maximum(ch, 0.3)
    for sp in (0.4, 0.7):
        d = (xc - sp) * ch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    slat = wing & (ax > 2.3) & (ax < 4.6)
    g = seam((xc - 0.13) * ch, 0.0025) * slat
    H -= 0.0008 * SG * g
    cav = np.maximum(cav, g)
    rr_ = np.mod(ax - 0.44, 0.36) - 0.18
    H -= 0.00016 * RG * rivet_row(z, rr_, 0.042, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    for (u0, u1, v0, v1) in ((2.15, 2.75, 0.15, 0.42), (0.8, 1.25, 0.45, 0.68)):
        g = rect(u0, u1, v0, v1, ax, xc, wing & (ny > 0.3))
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    H -= 0.00016 * RG * rivet_row(z, np.mod(ax, 0.2) - 0.1, 0.04, offs=(0.0,)) * (ail | elev | flp)
    H -= 0.00016 * RG * rivet_row(z, np.mod(y, 0.2) - 0.1, 0.04, offs=(0.0,)) * rud
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.26) - 0.13, 0.04, offs=(0.0,)) * msk
elif RK == 'bf110':
    # Bf 110 C gövdesi: çerçeveler (~0,45 m) ve boyuna kirişler perçinli; burunda dört MG 17'nin üst kapağı ve yan cephane kapakları
    th = np.arctan2(y + 0.08, x)
    arc = th * 0.5
    for zf in (4.17, 3.62, 3.17, 2.67, 2.0, 1.2, 0.4, -0.61, -1.11, -1.55, -2.0, -2.45, -2.9, -3.35, -3.8, -4.25, -4.7, -5.15, -5.6, -6.05, -6.5):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.036) * fus
    for a0 in (0.6, 1.3, 1.85, 2.55, -0.6, -1.3, -1.85, -2.55):
        da = np.angle(np.exp(1j * (th - a0))) * 0.5
        g = seam(da) * fus * (z < 2.67)
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.04) * fus * (z < 2.67)
    for (u0, u1, v0, v1, uu, vv, msk) in ((3.25, 4.05, -0.2, 0.2, z, x, fus & (y > 0.05)), (2.72, 3.1, -0.3, 0.12, z, y, fus & (x > 0.2)),
                                          (2.72, 3.1, -0.3, 0.12, z, y, fus & (x < -0.2))):
        g = rect(u0, u1, v0, v1, uu, vv, msk)
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    # Nacelleler: DB 601 kaportası (yangın perdesinin önü, z > 0,35) panelleri ve Dzus vidaları; arkası perçinli
    for s_ in (1, -1):
        thn = np.arctan2(y + 0.36, x - s_ * 2.34)
        an = thn * 0.4
        m_ = nac & (s_ * x > 0)
        for zf in (3.1, 2.55, 1.85, 1.1, 0.35, -0.5, -1.2):
            d = z - zf
            g = seam(d) * m_
            H -= 0.0005 * SG * g
            cav = np.maximum(cav, g)
            a_ = np.mod(an, 0.1) - 0.05
            ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * m_ * (z > 0.3)
            H -= 0.0003 * SG * ring
            cav = np.maximum(cav, ring * 0.6)
            H -= 0.00016 * RG * rivet_row(an, d, 0.036) * m_ * (z < 0.35)
        for a0 in (0.0, 1.05, 2.1, -1.05, -2.1, math.pi):
            da = np.angle(np.exp(1j * (thn - a0))) * 0.4
            g = seam(da) * m_ * (z > 0.35)
            H -= 0.0005 * SG * g
            cav = np.maximum(cav, g)
    # Kanat: ana kiriş (~%28) ve arka kiriş (~%66), dış kanatta slat dikişi, nervürler; altta yakıt deposu ve radyatör kapakları
    xc = (wle - z) / np.maximum(wch, 0.3)
    for sp in (0.28, 0.66):
        d = (xc - sp) * wch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    slat = wing & (ax > 4.75) & (ax < 7.6)
    g = seam((xc - 0.12) * wch, 0.0025) * slat
    H -= 0.0008 * SG * g
    cav = np.maximum(cav, g)
    rr_ = np.mod(ax - 0.5, 0.36) - 0.18
    H -= 0.00016 * RG * rivet_row(z, rr_, 0.042, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    for (u0, u1, v0, v1) in ((0.95, 1.75, 0.18, 0.55), (3.0, 4.25, 0.12, 0.5), (5.3, 6.1, 0.2, 0.45)):
        g = rect(u0, u1, v0, v1, ax, xc, wing & (ny < -0.3))
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    H -= 0.00016 * RG * rivet_row(z, np.mod(ax, 0.2) - 0.1, 0.04, offs=(0.0,)) * (ail | elev | flp)
    H -= 0.00016 * RG * rivet_row(z, np.mod(y, 0.2) - 0.1, 0.04, offs=(0.0,)) * rud
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.26) - 0.13, 0.04, offs=(0.0,)) * msk
elif RK == 'he111':
    # He 111 H gövdesi: çerçeveler (~0,5 m) ve boyuna kirişler perçinli; karın gondolunun kenarı ve giriş kapağı
    th = np.arctan2(y - 0.05, x)
    arc = th * 0.85
    for zf in (6.0, 5.4, 4.8, 4.2, 3.6, 3.0, 2.4, 1.8, 1.2, 0.6, 0.0, -0.6, -1.2, -1.8, -2.4, -3.0, -3.6, -4.2, -4.8, -5.4, -6.0, -6.6, -7.2):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.04) * fus
    for a0 in (0.45, 0.95, 1.45, 2.2, 2.7, -0.45, -0.95, -1.45, -2.2, -2.7):
        da = np.angle(np.exp(1j * (th - a0))) * 0.85
        g = seam(da) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.044) * fus
    g = rect(-0.55, 1.95, -0.26, 0.26, z, x, bola) + rect(-0.2, 0.75, -0.2, 0.2, z, x, bola & (y < -1.2))
    H -= 0.0006 * SG * np.minimum(g, 1)
    cav = np.maximum(cav, np.minimum(g, 1))
    tx_ = ax - NAC_X
    g = (seam(tx_) * (z > 2.97) * (z < 5.28) + seam(z - 5.28) + seam(z - 2.97) * (np.abs(tx_) < 0.46)) * tub * (y < -0.9)
    g = g + seam(y + 0.68) * (z > 2.97) * (z < 5.28) * tub + seam(z - 5.9) * tub * ~nac
    H -= 0.0006 * SG * np.minimum(g, 1)
    cav = np.maximum(cav, np.minimum(g, 1))
    # Nacelleler: Jumo 211 kaportası (z > 4,4) panelleri ve Dzus vidaları; arkası kanada perçinli
    for s_ in (1, -1):
        thn = np.arctan2(y + 0.12, x - s_ * NAC_X)
        an = thn * 0.5
        m_ = nac & (s_ * x > 0)
        for zf in (7.25, 6.6, 5.9, 5.15, 4.4, 3.8):
            d = z - zf
            g = seam(d) * m_
            H -= 0.0005 * SG * g
            cav = np.maximum(cav, g)
            a_ = np.mod(an, 0.1) - 0.05
            ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * m_ * (z > 4.35)
            H -= 0.0003 * SG * ring
            cav = np.maximum(cav, ring * 0.6)
            H -= 0.00016 * RG * rivet_row(an, d, 0.036) * m_ * (z < 4.4)
        for a0 in (0.0, 1.05, 2.1, -1.05, -2.1, math.pi):
            da = np.angle(np.exp(1j * (thn - a0))) * 0.5
            g = seam(da) * m_ * (z > 4.4)
            H -= 0.0005 * SG * g
            cav = np.maximum(cav, g)
    # Kanat: iki kiriş (~%22 ve ~%60), nervürler; depo kapakları (gövdeyle nacelle arası ve dış kanatta, iki yüzde)
    xc = (wle - z) / np.maximum(wch, 0.3)
    for sp in (0.22, 0.6):
        d = (xc - sp) * wch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    rr_ = np.mod(ax - 0.9, 0.42) - 0.21
    H -= 0.00016 * RG * rivet_row(z, rr_, 0.044, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    for (u0, u1, v0, v1) in ((1.05, 2.0, 0.25, 0.55), (3.35, 4.9, 0.25, 0.55), (6.4, 7.6, 0.22, 0.5)):
        g = rect(u0, u1, v0, v1, ax, xc, wing)
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    H -= 0.00016 * RG * rivet_row(z, np.mod(ax, 0.2) - 0.1, 0.04, offs=(0.0,)) * (ail | elev | flp)
    H -= 0.00016 * RG * rivet_row(z, np.mod(y, 0.2) - 0.1, 0.04, offs=(0.0,)) * rud
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.3) - 0.15, 0.04, offs=(0.0,)) * msk
elif RK == 'ju87b':
    # Ju 87 B: gövde çerçeveleri ve boyuna kirişler (her birinde perçin sırası), Jumo 211 kaportası (paneller, vida başları)
    th = np.arctan2(y + 0.05, x)
    arc = th * 0.45
    for zf in (2.0, 1.55, 1.05, 0.4, -0.2, -0.75, -1.4, -2.05, -2.7, -3.3, -3.9, -4.5, -5.1, -5.7, -6.3, -6.9, -7.5):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.038) * fus * (z < 0.4)
        a_ = np.mod(arc, 0.11) - 0.055
        ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.017) ** 2) - 0.006 * RS) / (0.002 * RS), 0, 1) * fus * (z > 0.35)
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    for a0 in (0.5, 1.2, 1.94, 2.64, -0.5, -1.2, -1.94, -2.64):
        da = np.angle(np.exp(1j * (th - a0))) * 0.45
        g = seam(da) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.042) * fus * (z < 0.4)
    # Kaporta kapakları (iki yanda): motor bakım kapakları
    for (z0, z1) in ((2.1, 1.1), (1.0, 0.45)):
        for s_ in (1, -1):
            g = rect(z1, z0, -0.25, 0.32, z, y, fus & (s_ * x > 0.2))
            H -= 0.0006 * SG * g
            cav = np.maximum(cav, g)
    # Kanat: veter oranı satırlardan; kirişler, nervürler, silah kapağı
    zle = np.interp(ax, WR[:, 0], WR[:, 2])
    ch = np.interp(ax, WR[:, 0], WR[:, 3])
    xc = (zle - z) / np.maximum(ch, 0.3)
    for sp in (0.18, 0.58):
        d = (xc - sp) * ch
        g = seam(d) * wing
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    rr_ = np.mod(ax - 0.6, 0.36) - 0.18
    H -= 0.00016 * RG * rivet_row(z, rr_, 0.042, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95)
    for (u0, u1, v0, v1) in ((2.25, 2.7, 0.06, 0.32), (1.0, 1.4, 0.25, 0.5), (3.6, 4.1, 0.1, 0.3)):
        g = rect(u0, u1, v0, v1, ax, xc, wing & (ny > 0.3))
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    # Kumanda yüzeyleri (metal): nervür perçinleri
    H -= 0.00016 * RG * rivet_row(z, np.mod(ax, 0.2) - 0.1, 0.04, offs=(0.0,)) * (ail | elev | flp)
    H -= 0.00016 * RG * rivet_row(z, np.mod(y, 0.2) - 0.1, 0.04, offs=(0.0,)) * rud
    # Tozluk: ön-arka birleşim dikişi ve vidalar; kuyruk
    g = seam(z - 0.05) * spat
    H -= 0.0006 * SG * g
    cav = np.maximum(cav, g)
    for msk, coord in ((tailplane, ax), (fin, y)):
        H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.28) - 0.14, 0.04, offs=(0.0,)) * msk
else:
    # Genel yol. Gövde: çerçeveler ve boyuna kirişler (yay uzunluğu gövdenin o z'deki yarı eniyle); kaportanın (cowl) önünde
    # panel dikişleri ve Dzus vidaları, arkasında perçin; ahşap kısım (WOODZ'nin arkası: wood bütün gövde, wood_aft yalnız
    # arka gövde) perçinsiz ve çerçevesiz, kontrplak dalgası
    # Ortak jet reçetesi (metal_ortak.py) dikişi, perçini ve kiri baştan kurar: buradaki çizgiler hesaplanıp atılmaz (karo başına ~20 sn)
    BOS = False
    if ST.get('ozel'):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"ozel_{ST['ozel']}.py"), encoding='utf-8') as d_:
            BOS = 'metal_ortak.py' in d_.read()
    COWL = ST.get('cowl', -99.0)
    WOODZ = ST.get('wood_aft', COWL if ST.get('wood') else -99.0)
    th = np.arctan2(y - hcy, x)
    arc = th * hwz
    for zf in () if BOS else np.arange(Z1 - 0.25, Z0 + 0.3, -ST.get('frame', 0.45 if Z1 - Z0 < 11 else 0.5)):
        if zf < WOODZ:
            continue
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.036) * fus * (z < COWL) * (z > WOODZ)
        a_ = np.mod(arc, 0.1) - 0.05
        ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * fus * (z > COWL)
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    for a0 in () if BOS else (0.55, 1.25, 1.9, 2.6, -0.55, -1.25, -1.9, -2.6):
        da = np.angle(np.exp(1j * (th - a0))) * hwz
        g = seam(da) * fus * (z > WOODZ)
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(z, da, 0.04) * fus * (z < COWL) * (z > WOODZ)
    if not BOS:
        H += 0.0004 * (fbm(x * 6, y * 6, z * 6, 3) - 0.5) * fus * (z < WOODZ)
    # Nacelleler: kaportanın (önden ~%45) panelleri ve Dzus vidaları; arkası perçinli
    for p_ in (PODS if NAC and not BOS else []):
        zz = z - p_['dz']
        nw = np.interp(zz, NR[:, 0], NR[:, 1])
        ncowl = NR[-1, 0] - min(0.45 * (NR[-1, 0] - NR[0, 0]), 2.6)
        for s_ in (1, -1):
            thn = np.arctan2(y - NCY - p_['dy'], x - s_ * p_['x'])
            an = thn * np.maximum(nw, 0.12)
            m_ = nac & (s_ * x > 0) & (np.abs(ax - p_['x']) < 1.2)
            for zf in np.arange(NR[-1, 0] - 0.12, NR[0, 0] + 0.25, -0.6):
                d = zz - zf
                g = seam(d) * m_
                H -= 0.0005 * SG * g
                cav = np.maximum(cav, g)
                a_ = np.mod(an, 0.1) - 0.05
                ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * m_ * (zz > ncowl)
                H -= 0.0003 * SG * ring
                cav = np.maximum(cav, ring * 0.6)
                H -= 0.00016 * RG * rivet_row(an, d, 0.036) * m_ * (zz < ncowl)
            for a0 in (0.0, 1.05, 2.1, -1.05, -2.1, math.pi):
                da = np.angle(np.exp(1j * (thn - a0))) * np.maximum(nw, 0.12)
                g = seam(da) * m_ * (zz > ncowl)
                H -= 0.0005 * SG * g
                cav = np.maximum(cav, g)
    # Kanat: iki kiriş, nervür perçinleri; altta iki bakım kapağı (yarı açıklığın ~%16–28 ve ~%42–55'i). Ahşap kanatta
    # (wood_wing) perçin yok, kiriş birleşimi hafif, kontrplak dalgası
    xc = (wle - z) / np.maximum(wch, 0.3)
    ww = ST.get('wood_wing', False)
    fa_ = np.zeros_like(wing)
    if ST.get('fabric_aft'):
        # Kanadın arka kirişten sonrası kumaş kaplı (Hs 123): nervür bantları, perçin yok
        fa_ = wing & (xc > ST['fabric_aft'])
        if ST.get('fabric_x0') is not None:
            # Yalnız dış kanatlar kumaş (I-16: orta bölüm metal): açıklıkta bu x'in dışı
            fa_ &= ax > ST['fabric_x0']
        fabric |= fa_
        H += rib_tapes(ax, fa_, ST.get('rib', 0.3))
    for sp in () if BOS else ST.get('spars', (0.25, 0.62)):
        d = (xc - sp) * wch
        g = seam(d) * wing * (0.4 if ww else 1.0)
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        if not ww:
            H -= 0.00018 * RG * rivet_row(ax, d, 0.045) * wing
    if ST.get('fold') is not None and not BOS:
        # Kanat katlama yeri (gemi uçağı, fold: açıklıkta x): kanat ve flap boyunca derin dikiş, iki yanında perçin
        d = ax - ST['fold']
        g = seam(d, 0.0035) * (wing | flp)
        H -= 0.0009 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00018 * RG * rivet_row(z, d, 0.04, offs=(-0.03, 0.03)) * (wing | flp)
    if ST.get('exh_panel'):
        # Egzoz levhasının kenar dikişi ve vidaları (exh_panel: ön kenarın alt ve üst z'si, boy, alt ve üst y; renk aşağıda)
        zb_, zt_, el_, yb_, yt_ = ST['exh_panel']
        zf_ = zb_ + (zt_ - zb_) * (y - yb_) / (yt_ - yb_)
        e_ = np.minimum.reduce([np.abs(z - zf_), np.abs(z - zf_ + el_), np.abs(y - yb_), np.abs(y - yt_)])
        in_ = (z < zf_ + 0.004) & (z > zf_ - el_ - 0.004) & (y > yb_ - 0.004) & (y < yt_ + 0.004) & fus
        g = seam(e_) * in_
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(y + z, e_ - 0.014, 0.05, offs=(0.0,)) * in_
    if BOS:
        pass
    elif ww:
        H += 0.0004 * (fbm(x * 5, y * 5, z * 5, 3) - 0.5) * wing
    else:
        rr_ = np.mod(ax - AXW, ST.get('rib', 0.36)) - ST.get('rib', 0.36) / 2
        H -= 0.00016 * RG * rivet_row(z, rr_, 0.042, offs=(0.0,)) * wing * (xc > 0.03) * (xc < 0.95) * ~fa_
    s_span = float(WR[-1, 0])
    for (u0, u1, v0, v1) in () if BOS else ((0.16, 0.28, 0.2, 0.5), (0.42, 0.55, 0.18, 0.45)):
        g = rect(u0 * s_span, u1 * s_span, v0, v1, ax, xc, wing & (ny < -0.3))
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
    # Kumanda yüzeyleri: kumaşta nervür bantları, metalde perçin
    if not BOS:
        H += rib_tapes(ax, (ail | elev | flp) & fabric)
        H += rib_tapes(y, rud & fabric, 0.11)
        H -= 0.00016 * RG * rivet_row(z, np.mod(ax, 0.2) - 0.1, 0.04, offs=(0.0,)) * (ail | elev | flp) * ~fabric
        H -= 0.00016 * RG * rivet_row(z, np.mod(y, 0.2) - 0.1, 0.04, offs=(0.0,)) * rud * ~fabric
        for msk, coord in ((tailplane, ax), (fin, y)):
            H -= 0.00016 * RG * rivet_row(coord, np.mod(z + 10, 0.26) - 0.13, 0.04, offs=(0.0,)) * msk
if KIND == 'he162':
    # Gövde ve motor kaportasının dikişleri fotoğraflardaki yerlerinde (burun kapağı 3,37; kaporta 0,72 / −0,67 / −1,17): gövdede
    # perçin sırası, kaportada Dzus vidaları
    podm = fus & (y > 0.7) & (ax < 0.42) & (z > -1.95) & (z < 1.46)
    for zf in (3.37, 2.4, 1.85, 1.33, 0.72, 0.29, -0.2, -0.67, -1.17, -1.8, -2.5, -3.27, -4.02, -4.43):
        d = z - zf
        g = seam(d) * fus
        H -= 0.0005 * SG * g
        cav = np.maximum(cav, g)
        H -= 0.00016 * RG * rivet_row(arc, d, 0.036) * fus * ~podm
        a_ = np.mod(arc, 0.1) - 0.05
        ring = np.clip(1 - np.abs(np.sqrt(a_ * a_ + (d - 0.016) ** 2) - 0.0055 * RS) / (0.0018 * RS), 0, 1) * podm
        H -= 0.0003 * SG * ring
        cav = np.maximum(cav, ring * 0.6)
    # Kanat kökünün üstünde yakıt deposu kapağı (oval, ~0,3 × 0,95 m) ve içinde dolum kapağı; dış kanatta iki yuvarlak kapak
    for s_ in (1, -1):
        dx_, dz_ = s_ * x - 0.72, z - 0.12
        f_ = (dx_ / 0.15) ** 2 + (dz_ / 0.47) ** 2 - 1
        e_ = f_ / np.maximum(2 * np.sqrt(dx_ ** 2 / 0.15 ** 4 + dz_ ** 2 / 0.47 ** 4), 1e-3)
        m_ = wing & (ny > 0.3) & (s_ * x > 0)
        g = seam(e_) * m_
        H -= 0.0006 * SG * g
        cav = np.maximum(cav, g)
        for (cx_, cz_, r_) in ((0.75, -0.22, 0.035), (1.33, 0.23, 0.045), (1.94, 0.02, 0.035)):
            rr = np.sqrt((s_ * x - cx_) ** 2 + (z - cz_) ** 2)
            ring = np.clip(1 - np.abs(rr - r_) / (0.004 * RS), 0, 1) * m_
            H -= 0.0004 * SG * ring
            cav = np.maximum(cav, ring * 0.7)
    # Takım kapakları kapalıyken (uçuşta) karındaki çevreleri: ana kapaklar menteşe yanda y −0,16, iç kenar x ±0,16, ön z 0,27,
    # arka z −1,18; burun kapağı x −0,07…0,12, z 2,7…3,56 (models.ts salamanderGear)
    dz_ = (z < 0.274) & (z > -1.184)
    g = seam(y + 0.16) * fus * (ax > 0.25) * (np.abs(ny) < 0.6) * dz_
    g = np.maximum(g, seam(ax - 0.16) * fus * (y < -0.2) * dz_)
    g = np.maximum(g, (seam(z - 0.27) + seam(z + 1.18)) * fus * (y < -0.155) * (ax > 0.156))
    nz_ = (z < 3.564) & (z > 2.696)
    g = np.maximum(g, np.maximum(seam(x - 0.12), seam(x + 0.07)) * fus * (y < -0.25) * nz_)
    g = np.maximum(g, (seam(z - 3.56) + seam(z - 2.7)) * fus * (y < -0.25) * (x < 0.124) * (x > -0.074))
    H -= 0.0006 * SG * g
    cav = np.maximum(cav, g)

ozel('dikis')

# ---------------------------------------------------------------- normal haritası (teğet uzayı; v ters)
def nb(a, axis, d):
    return np.roll(a, -d, axis=axis)


def step_len(axis):
    d = np.linalg.norm(nb(Pp[..., :3], axis, 1) - nb(Pp[..., :3], axis, -1), axis=-1) / 2
    ok = cover & nb(cover, axis, 1) & nb(cover, axis, -1)
    med = float(np.median(d[ok]))
    return np.where(ok & (d > 1e-5) & (d < med * 4), d, med), ok


Lu, oku = step_len(1)
Lv, okv = step_len(0)
Hu = np.where(oku, (nb(H, 1, 1) - nb(H, 1, -1)) / 2, 0.0) / Lu
Hv = np.where(okv, (nb(H, 0, 1) - nb(H, 0, -1)) / 2, 0.0) / Lv
NN = np.stack([-Hu, Hv, np.ones_like(Hu)], -1)
NN /= np.linalg.norm(NN, axis=-1, keepdims=True)
NN = np.where(cover[..., None], NN, np.array([0, 0, 1], np.float32))
k = RES // TEX


def down(a):
    return a.reshape(TEX, k, TEX, k, *a.shape[2:]).mean(axis=(1, 3))


N2 = down(NN)
N2 /= np.linalg.norm(N2, axis=-1, keepdims=True)
del NN, Hu, Hv, Lu, Lv

# Oluk izi (dikiş, perçin, vida halkası): yüksekliğin yüksek geçirgeni (~1 cm'den dar çukurlar). Boyadaki kir çizgisi ve ortam
# gölgesi bundan; UV adası kenarında (komşusu boş) sayılmaz
_b = H.copy()
_c = cover.astype(np.float32)
for _ in range(3):
    _b = (_b + np.roll(_b, 2, 0) + np.roll(_b, -2, 0) + np.roll(_b, 2, 1) + np.roll(_b, -2, 1)) / 5
    _c = (_c + np.roll(_c, 2, 0) + np.roll(_c, -2, 0) + np.roll(_c, 2, 1) + np.roll(_c, -2, 1)) / 5
groove2 = down(np.clip(-(H - _b) / (0.0006 * SG), 0, 1) * (_c > 0.995))
del _b, _c


def save(name, arr, fmt, srgb=False):
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    px = np.ones((TEX, TEX, 4), np.float32)
    px[..., :3] = arr
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(OUT, name)
    im.file_format = fmt
    im.save()
    print('KAYIT', name, os.path.getsize(im.filepath_raw))


save(f'{KIND}_normal.png', N2 * 0.5 + 0.5, 'PNG')

# ---------------------------------------------------------------- boya (albedo), 2048'de
x2, y2, z2 = down(x), down(y), down(z)
nx2, ny2, nz2 = down(nx), down(ny), down(nz)
cov2 = down(cover.astype(np.float32)) > 0.25
if KARO:
    save(f'{KIND}_dolu.png', np.repeat(cov2[..., None], 3, -1).astype(np.float32), 'PNG')  # dort_k.mjs parça arası boşluğu buna göre doldurur
fabric2 = down(fabric.astype(np.float32)) > 0.5
wing2 = down(wing.astype(np.float32)) > 0.5
fus2 = down(fus.astype(np.float32)) > 0.5
fin2 = down((fin | (pid == 4)).astype(np.float32)) > 0.5  # dikey kuyruk ve istikamet dümeni: iki yüzü de kamuflaj
cav2 = down(cav)
del Pp, Np


def lin(h):
    c = np.array([((h >> s) & 255) / 255 for s in (16, 8, 0)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


ALU = lin(0x9EA2A4)
spat2 = down(spat.astype(np.float32)) > 0.5
nac2 = down(nac.astype(np.float32)) > 0.5
# Üç tonlu desen yalnız genel yolda kurulur; özel boya yolları (Hurricane, Bf 109, He 111…) için yok
CAMO3 = None
if RK in ('hurricane', 'spitfire'):
    EARTH, GREEN, SKY = lin(0x66523A), lin(0x435038), lin(0xC4C8A4)
    UNDER = SKY
    if KIND in ('spitfire5', 'spitfire9', 'spitfire14', 'hurricane4'):
        # 1941 sonrası gündüz avcısı: Ocean Grey / Dark Green, Medium Sea Grey alt (Sky bant ve göbek aşağıda)
        EARTH, GREEN, UNDER = lin(0x6C7276), lin(0x435038), lin(0x9DA3A6)
    if KIND == 'seahurricane':
        # Donanmanın ılıman deniz düzeni (1942): Extra Dark Sea Grey / Dark Slate Grey, altı Sky
        EARTH, GREEN, UNDER = lin(0x434B50), lin(0x4A5446), lin(0xC4C8A4)
    # Kamuflaj: uçağın üstünde kayan 3B hücreler (her biri toprak ya da yeşil), sınırlar hafif kıvrık, 2–4 cm püskürtme geçişi
    seeds = np.stack([rng.uniform(-6, 6, 90), rng.uniform(-1.6, 2.2, 90), rng.uniform(-7, 4, 90)], -1)
    cls = (rng.random(90) < 0.5).astype(np.float32)
    wx = x2 + 0.22 * (fbm(x2 * 0.7, y2 * 0.7, z2 * 0.7) - 0.5)
    wz = z2 + 0.22 * (fbm(x2 * 0.7 + 9, y2 * 0.7, z2 * 0.7) - 0.5)
    wy = y2 * 0.35  # üstten bakılınca desen; yanlarda yükseklik az katılır
    sy_, feather = 0.35, 0.06
    upper = np.where(fus2 | fin2, np.clip((ny2 + 0.72) / 0.18, 0, 1), np.clip((ny2 + 0.1) / 0.25, 0, 1))
    upper = np.where(fin2, 1.0, upper)
    if RK == 'spitfire':
        # Kanat ve yatay kuyruk: üst/alt yüz veter düzlemine göre (kök parçasında oyunun normali ters bakıyor)
        tp2 = down(tailplane.astype(np.float32)) > 0.5
        yw = -0.7 + (np.abs(x2) - 0.47) * math.tan(math.radians(6))
        upper = np.where(wing2, np.clip((y2 - yw + 0.005) / 0.012, 0, 1), upper)
        upper = np.where(tp2, np.clip((y2 - 0.14 + 0.004) / 0.008, 0, 1), upper)
    C0, C1 = EARTH, GREEN
    WALK = (0.5, 1.5, -0.6, 0.8) if RK == 'hurricane' else (0.47, 1.3, -0.5, 0.6)
    OIL = (-0.2, -0.35) if RK == 'hurricane' else (0.9, -0.5)
elif KIND == 'bf109e':
    # Bf 109 E (1940 yazı): kanat, yatay kuyruk ve gövde sırtında RLM 71 / 02 kıymık (keskin); gövde yanları ve dikey kuyruk
    # RLM 65, üstünde sahada püskürtülmüş 02 ve 71 benekleri (aşağı doğru seyrelir); altlar RLM 65; burun RLM 04 sarı
    C0, C1, UNDER = lin(0x505C42), lin(0x7A7B6C), lin(0x9FB4C4)
    seeds = np.stack([rng.uniform(-5.2, 5.2, 70), np.zeros(70), rng.uniform(-6, 3, 70)], -1)
    cls = (rng.random(70) < 0.5).astype(np.float32)
    wx, wy, wz = x2, y2 * 0, z2
    sy_, feather = 0.0, 0.006
    spine = np.clip((ny2 - 0.55) / 0.12, 0, 1) * (y2 > 0.15)
    upper = np.where(fus2, spine, np.clip((ny2 + 0.05) / 0.08, 0, 1))
    upper = np.where(fin2, 0.0, upper)
    WALK = (0.45, 1.2, -0.7, 0.6)
    OIL = (1.2, -0.3)
elif KIND in ('bf109f', 'bf109g'):
    # Bf 109 F/G (1941–43): kanat, yatay kuyruk ve gövde sırtında RLM 74 / 75 kıymık (püskürtme: yumuşak kenar); gövde
    # yanları ve dikey kuyruk RLM 76, üstünde 74, 75 ve 02 benekleri (aşağı doğru seyrelir); altlar RLM 76
    C0, C1, UNDER = lin(0x4A5158), lin(0x6F7276), lin(0xB7C4CC)
    seeds = np.stack([rng.uniform(-5.2, 5.2, 70), np.zeros(70), rng.uniform(-6, 3.4, 70)], -1)
    cls = (rng.random(70) < 0.5).astype(np.float32)
    wx = x2 + 0.12 * (fbm(x2 * 0.8, y2 * 0.8, z2 * 0.8) - 0.5)
    wz = z2 + 0.12 * (fbm(x2 * 0.8 + 9, y2 * 0.8, z2 * 0.8) - 0.5)
    wy = y2 * 0
    sy_, feather = 0.0, 0.05
    spine = np.clip((ny2 - 0.55) / 0.12, 0, 1) * (y2 > 0.15)
    upper = np.where(fus2, spine, np.clip((ny2 + 0.05) / 0.08, 0, 1))
    upper = np.where(fin2, 0.0, upper)
    WALK = (0.45, 1.2, -0.7, 0.6)
    OIL = (1.5, -0.3)
elif KIND == 'bf110':
    # Bf 110 C (1940 yazı): kanat, yatay kuyruk, gövdenin ve nacellerin sırtı RLM 71 / 02 kıymık (keskin); gövde ve nacelle
    # yanları ile dikey kuyruklar RLM 65, üstünde sahada püskürtülmüş 02 ve 71 benekleri; altlar RLM 65; pervane göbeği RLM 70
    C0, C1, UNDER = lin(0x505C42), lin(0x7A7B6C), lin(0x9FB4C4)
    seeds = np.stack([rng.uniform(-8.3, 8.3, 110), np.zeros(110), rng.uniform(-7.5, 4.6, 110)], -1)
    cls = (rng.random(110) < 0.5).astype(np.float32)
    wx, wy, wz = x2, y2 * 0, z2
    sy_, feather = 0.0, 0.006
    # Üst ve alt: kanatta ve yatay kuyrukta veter düzlemine göre (normal kökte ters bakabilir), gövdede sırt, nacellede tepe
    wg2 = down((wing | ail | flp).astype(np.float32)) > 0.5
    tp2 = down((tailplane | elev).astype(np.float32)) > 0.5
    wyd = np.interp(np.abs(x2), WR[:, 0], WR[:, 1])
    # Gövdede desen kapak eşiği hizasına iner (dar, yüksek gövde: sırt geniş); nacellenin üst yarısı kanatla birlikte desenli
    spine = np.clip((ny2 - 0.22) / 0.1, 0, 1) * (y2 > 0.12)
    upper = np.where(fus2, spine, np.clip((ny2 + 0.05) / 0.08, 0, 1))
    upper = np.where(nac2, np.clip((ny2 - 0.02) / 0.12, 0, 1), upper)
    upper = np.where(wg2, np.clip((y2 - wyd + 0.005) / 0.012, 0, 1), upper)
    upper = np.where(tp2, np.clip((y2 - 0.257 + 0.004) / 0.008, 0, 1), upper)
    upper = np.where(fin2, 0.0, upper)
    WALK = (0.5, 1.5, -0.9, 1.4)
    OIL = (1.0, -0.55)
elif KIND == 'he111':
    # He 111 H (1940): üst yüzler, gövde ve nacelle yanları, dikey kuyruk RLM 70 / 71 kıymık (maskeyle, keskin düz kenar);
    # altlar ve karın gondolu RLM 65, gövdede ayrım alçakta (alt eğrinin başında); pervane göbekleri RLM 70
    C0, C1, UNDER = lin(0x3B4737), lin(0x505C42), lin(0x9FB4C4)
    seeds = np.stack([rng.uniform(-11.6, 11.6, 200), rng.uniform(-1.3, 3.1, 200), rng.uniform(-8.3, 8.1, 200)], -1)
    cls = (rng.random(200) < 0.5).astype(np.float32)
    wx, wy, wz = x2, y2, z2
    sy_, feather = 1.0, 0.008
    wg2 = down((wing | ail | flp).astype(np.float32)) > 0.5
    tp2 = down((tailplane | elev).astype(np.float32)) > 0.5
    bola2 = down(bola.astype(np.float32)) > 0.5
    wyd = np.interp(np.abs(x2), WR[:, 0], WR[:, 1])
    upper = np.where(fus2, np.clip((ny2 + 0.5) / 0.1, 0, 1), np.clip((ny2 + 0.05) / 0.08, 0, 1))
    upper = np.where(nac2, np.clip((ny2 + 0.4) / 0.1, 0, 1), upper)
    upper = np.where(wg2, np.clip((y2 - wyd + 0.005) / 0.012, 0, 1), upper)
    upper = np.where(tp2, np.clip((y2 - 0.101 + 0.004) / 0.008, 0, 1), upper)
    upper = np.where(fin2, 1.0, upper)
    upper = np.where(bola2, 0.0, upper)
    upper = np.where(down(tub.astype(np.float32)) > 0.5, 0.0, upper)
    WALK = (0.9, 2.1, 1.6, 4.6)
    OIL = (5.2, -0.3)
elif KIND == 'ju87b':
    # Ju 87 B (1939–40): RLM 70 Schwarzgrün / 71 Dunkelgrün kıymık deseni (maskeyle boyanmış, keskin düz kenar), altı ve
    # gövde yanının alt yarısı RLM 65 Hellblau, ayrım çizgisi gövdede yüksek ve düz. Pervane göbeği RLM 70
    C0, C1, UNDER = lin(0x3B4737), lin(0x505C42), lin(0x9FB4C4)
    seeds = np.stack([rng.uniform(-7.3, 7.3, 120), rng.uniform(-1.3, 2.4, 120), rng.uniform(-8.4, 3.2, 120)], -1)
    cls = (rng.random(120) < 0.5).astype(np.float32)
    wx, wy, wz = x2, y2, z2
    sy_, feather = 1.0, 0.008
    # Gövdede ayrım: yanların üst yarısı desenli (kesitin ortasının biraz üstü), kanat ve kuyrukta üst yüz
    fus_up = np.clip((y2 - (-0.02 + 0.03 * (z2 < -4))) / 0.012, 0, 1)
    upper = np.where(fus2, fus_up, np.clip((ny2 + 0.05) / 0.08, 0, 1))
    upper = np.where(fin2, 1.0, upper)
    # Tozluk: oyun bu parçanın normalini aşağı eğer (underPaint); renk yüksekliğe göre (yanlar üst renk, alt kenar RLM 65)
    upper = np.where(spat2, np.clip((y2 + 1.86) / 0.06, 0, 1), upper)
    WALK = (0.55, 1.1, -1.1, -0.2)
    OIL = (0.6, -0.4)
else:
    # Genel yol: kamuflaj hücreleri uçağın boyutundan; üst ve alt kanatta ve yatay kuyrukta veter düzlemine göre, gövdede ve
    # nacellede normalin y'sine göre (demarc), dikey kuyruk fin_upper
    sch = ST['scheme']
    UNDER = lin(ST.get('under', ST.get('top', 0xADB3B8)))
    span_ = float(WR[-1, 0]) + 0.3
    n_ = int(np.clip(2 * span_ * (Z1 - Z0) / ST.get('cell', 1.8) ** 2, 60, 260))
    seeds = np.stack([rng.uniform(-span_, span_, n_), rng.uniform(float(HZ[:, 3].min()) - 0.3, float(HZ[:, 2].max()) + 1.5, n_), rng.uniform(Z0 - 0.3, Z1 + 0.6, n_)], -1)
    cls = (rng.random(n_) < 0.5).astype(np.float32)
    # Üç tonlu desen (B-57B Güneydoğu Asya): hücre sınıfı üç renkten biri, ağırlıklar camo_w
    CAMO3 = None
    if len(ST.get('camo', ())) == 3:
        CAMO3 = np.stack([lin(c) for c in ST['camo']])
        cls = rng.choice(3, n_, p=ST.get('camo_w', (0.4, 0.35, 0.25))).astype(np.float32)
    if sch == 'raf':
        C0, C1 = (lin(c) for c in ST['camo'][:2])
        wx = x2 + 0.22 * (fbm(x2 * 0.7, y2 * 0.7, z2 * 0.7) - 0.5)
        wz = z2 + 0.22 * (fbm(x2 * 0.7 + 9, y2 * 0.7, z2 * 0.7) - 0.5)
        wy = y2 * 0.35
        sy_, feather = 0.35, 0.06
    elif sch in ('splinter3d', 'splinter2d'):
        C0, C1 = (lin(c) for c in ST['camo'])
        wx, wy, wz = x2, y2 * (1.0 if sch == 'splinter3d' else 0.0), z2
        sy_, feather = (1.0 if sch == 'splinter3d' else 0.0), 0.008
    elif sch == 'soft':
        # Püskürtme (geç Luftwaffe 74/75, 81/82; Sovyet AMT): kıvrık sınırlı hücreler, geniş geçiş (üç tonluda ilk ikisi, üçüncüsü CAMO3)
        C0, C1 = (lin(c) for c in ST['camo'][:2])
        wx = x2 + 0.35 * (fbm(x2 * 0.6, y2 * 0.6, z2 * 0.6) - 0.5)
        wz = z2 + 0.35 * (fbm(x2 * 0.6 + 9, y2 * 0.6, z2 * 0.6) - 0.5)
        wy = y2
        sy_, feather = ST.get('sy', 1.0), ST.get('feather', 0.12)
    else:  # plain: tek renk üst; metal: çıplak alüminyum
        C0 = C1 = lin(ST['top'] if sch == 'plain' else 0xADB3B8)
        wx, wy, wz = x2, y2, z2
        sy_, feather = 1.0, 0.01
    wg2 = down((wing | ail | flp).astype(np.float32)) > 0.5
    tp2 = down((tailplane | elev).astype(np.float32)) > 0.5
    wyd = np.interp(np.abs(x2), WR[:, 0], WR[:, 1])
    if META.get('WR2'):
        wyd = np.where(y2 < YSPLIT, np.interp(np.abs(x2), WR2[:, 0], WR2[:, 1]), wyd)
    dm, dmw = ST.get('demarc', -0.4), 0.1
    if ST.get('soft_demarc'):
        # Püskürtme ayrım çizgisi (ABD zeytin yeşili / nötr gri): kıvrık ve yumuşak
        dm, dmw = dm + 0.14 * (fbm(x2 * 1.4, y2 * 1.4, z2 * 1.4, 3) - 0.5), 0.2
    ndm = dm + (ST['ndemarc'] - ST.get('demarc', -0.4)) if 'ndemarc' in ST else dm
    upper = np.where(fus2, np.clip((ny2 - dm) / dmw, 0, 1), np.clip((ny2 + 0.05) / 0.08, 0, 1))
    if ST.get('pos_demarc') is not None:
        # Gövdede ayrım yükseklikten (normalden değil): silindir kapağı çıkıntılarının ve dikmelerin aşağı bakan yüzü alt renge
        # boyanıyordu (Hs 123). Gövdenin yanından dışarıda kalan parçalar (I-dikme, kabin ve kuyruk dikmeleri) verilen yüksekliğin
        # üstünde üst renkte; aşağıdakiler (takım) normal kuralında, tozluklar aşağıda kendi kuralında
        hcy2 = np.interp(z2, HZ[:, 0], (HZ[:, 2] + HZ[:, 3]) / 2)
        hh2 = np.maximum(np.interp(z2, HZ[:, 0], (HZ[:, 2] - HZ[:, 3]) / 2), 0.1)
        inside = np.abs(x2) < np.interp(z2, HZ[:, 0], HZ[:, 1]) + 0.15
        upper = np.where(fus2 & inside, np.clip(((y2 - hcy2) / hh2 - dm) / dmw, 0, 1), upper)
        upper = np.where(fus2 & ~inside & (y2 > ST['pos_demarc']), 1.0, upper)
    # Nacelle: eksene göre yükseklikle (ndemarc yarıçapın kesri; dairesel kesitte normalin y'siyle aynı ölçü)
    upper = np.where(nac2, np.clip((down(nrel) - ndm) / 0.12, 0, 1), upper)
    upper = np.where(wg2, np.clip((y2 - wyd + 0.005) / 0.012, 0, 1), upper)
    upper = np.where(tp2, np.clip((y2 - np.interp(np.abs(x2), TR[:, 0], TR[:, 1]) + 0.004) / 0.008, 0, 1), upper)
    upper = np.where(fin2, ST.get('fin_upper', 1.0), upper)
    if KIND == 'blenheim':
        # Burnun camın altındaki metal kısmı (bomba nişancısı pencereleri, FN.54) Sky: ayrım cam eşiğinin hemen altında,
        # kabinin önünde (z 2,1–2,4) gövdenin kuralına geçer
        sill2 = np.interp(z2, HZ[:, 0], HZ[:, 4])
        wn = np.clip((z2 - 2.1) / 0.3, 0, 1)
        upper = np.where(fus2, upper * (1 - wn) + np.minimum(upper, np.clip((y2 - sill2 + 0.01) / 0.03, 0, 1)) * wn, upper)
        # Kaportanın altındaki karbüratör ağzı kaportanın alt yarısıyla Sky
        upper = np.where((np.abs(np.abs(x2) - 2.42) < 0.2) & (y2 < -0.42) & (z2 > 1.45) & (z2 < 2.4), 0.0, upper)
    if KIND == 'he162':
        # BMW 003: giriş dudağının önü ve içi aşınmış (çıplak metal), arka bölüm motorun boyasız çelik gövdesi; ikisi de benek
        # almaz (renkleri aşağıda)
        HE_R = np.sqrt(x2 ** 2 + (y2 - 1.085) ** 2)
        HE_LIP = fus2 & (y2 > 0.7) & (((z2 > 1.36) & (z2 < 1.45)) | ((z2 > 0.95) & (z2 <= 1.36) & (HE_R < 0.31)))
        HE_AFT = fus2 & ~fin2 & (z2 < -1.17) & (z2 > -1.9) & (y2 > 0.72)
        upper = np.where(HE_LIP | HE_AFT, 1.0, upper)
        # Aşağı kıvrık kanat uçları kanadın düzleminin altında kalıyor (kanat kuralıyla üstleri de alt renk oluyordu): üst ve alt
        # yüz normalden
        upper = np.where((wg2 | fus2) & (np.abs(x2) > 3.28) & (y2 < 1.0), np.clip((ny2 + 0.05) / 0.1, 0, 1), upper)
        # Dikey kuyruğun yatay kuyrukla birleştiği şerit yatay kuyruk sayılıyor (yeşil ya da kahve bant): dikey kuyruk gibi
        upper = np.where(tp2 & (np.abs(x2) > 1.5) & (np.abs(nx2) > 0.6), ST.get('fin_upper', 1.0), upper)
    if ST.get('spats'):
        # Sabit takım tozluğu (x, alt kenarın y'si): yanlar üst renk, yalnız alt kenar alt renk (normale göre değil)
        sx_, sy0 = ST['spats']
        sp2 = down((solid & (np.abs(ax - sx_) < 0.4) & (y < -0.7) & (z > -1.1) & (z < 0.75)).astype(np.float32)) > 0.5
        upper = np.where(sp2, np.clip((y2 - sy0) / 0.06, 0, 1), upper)
    WALK = (AXW, AXW + 1.0, WR[0, 2] - WR[0, 3] * 0.75, WR[0, 2] - 0.15)
    if META.get('WR2'):
        WALK = (AXW, AXW + 0.9, WR2[0, 2] - WR2[0, 3] * 0.8, WR2[0, 2] - 0.1)
    OIL = (float(NR[:, 0].mean()), NCY) if NAC else (min(ST.get('cowl', Z1), Z1) - 0.5, float(HZ[:, 3].mean()) * 0.5)
    if ST.get('jet'):
        OIL = (-999.0, -999.0)  # jette motor yağı izi yok (egzoz isi gölgelendiriciden)
camo = np.zeros((TEX, TEX), np.float32)
if CAMO3 is not None:
    cA = np.zeros((TEX, TEX), np.int32)
    cB = np.zeros((TEX, TEX), np.int32)
    cW = np.zeros((TEX, TEX), np.float32)
for r0 in range(0, TEX, 256):
    sl = slice(r0, r0 + 256)
    d = (wx[sl, :, None] - seeds[:, 0]) ** 2 + (wy[sl, :, None] * sy_ - seeds[:, 1] * sy_) ** 2 + (wz[sl, :, None] - seeds[:, 2]) ** 2
    o = np.argsort(d, axis=-1)[..., :2]
    d1 = np.sqrt(np.take_along_axis(d, o[..., :1], -1)[..., 0])
    d2 = np.sqrt(np.take_along_axis(d, o[..., 1:2], -1)[..., 0])
    c1, c2 = cls[o[..., 0]], cls[o[..., 1]]
    edge = np.clip((d2 - d1) / feather, 0, 1)
    camo[sl] = np.where(c1 == c2, c1, c1 * (0.5 + 0.5 * edge) + c2 * (0.5 - 0.5 * edge))
    if CAMO3 is not None:
        cA[sl], cB[sl] = c1.astype(np.int32), c2.astype(np.int32)
        cW[sl] = np.where(c1 == c2, 1.0, 0.5 + 0.5 * edge)
col = C0 * (1 - camo[..., None]) + C1 * camo[..., None]
if CAMO3 is not None:
    col = CAMO3[cA] * cW[..., None] + CAMO3[cB] * (1 - cW[..., None])
col = col * upper[..., None] + UNDER * (1 - upper[..., None])
if KIND == 'ju87b':
    col = np.where(((z2 > 2.33) & fus2)[..., None], C0 * 0.95, col)
if KIND == 'bf109e':
    # Yan benekleri: yumuşak kenarlı 15–35 cm lekeler; gövde yanında yukarıdan aşağı seyrelir, kuyrukta seyrek
    dens = np.where(fin2, 0.4, np.clip((y2 - 0.0) / 0.4, 0, 1) ** 1.5) * (fus2 | fin2) * (1 - spine)
    m1 = np.clip((fbm(x2 * 5.0, y2 * 5.0, z2 * 5.0, 3) - (0.7 - 0.16 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.85
    m2 = np.clip((fbm(x2 * 5.0 + 13, y2 * 5.0, z2 * 5.0, 3) - (0.72 - 0.14 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.8
    col = col * (1 - m1[..., None]) + lin(0x7A7B6C) * m1[..., None]
    col = col * (1 - m2[..., None]) + lin(0x505C42) * m2[..., None]
    nose = fus2 & (z2 > 1.8) & (z2 < 2.42)
    col = np.where(nose[..., None], lin(0xD9B13A), col)
    col = np.where((fus2 & (z2 >= 2.42))[..., None], lin(0x3B4737), col)
if KIND == 'bf110':
    # Yan benekleri: gövde ve nacelle yanında yukarıdan aşağı seyrelir, dikey kuyruklarda seyrek
    side = (fus2 | nac2) * (1 - upper)
    dens = np.where(fin2, 0.4, np.clip((y2 + 0.1) / 0.45, 0, 1) ** 1.5 * side)
    m1 = np.clip((fbm(x2 * 5.0, y2 * 5.0, z2 * 5.0, 3) - (0.7 - 0.16 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.85
    m2 = np.clip((fbm(x2 * 5.0 + 13, y2 * 5.0, z2 * 5.0, 3) - (0.72 - 0.14 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.8
    col = col * (1 - m1[..., None]) + lin(0x7A7B6C) * m1[..., None]
    col = col * (1 - m2[..., None]) + lin(0x505C42) * m2[..., None]
    col = np.where((nac2 & (z2 > 3.17))[..., None], lin(0x3B4737), col)
if KIND == 'he111':
    col = np.where((nac2 & (z2 > 7.37))[..., None], lin(0x3B4737), col)
if KIND == 'blenheim':
    # Egzoz toplayıcı halka (kaportanın ağzı): ısıdan kararmış bronz; sol kanat kökünde hücumdan firara siyah basma yeri
    heat = fbm(x2 * 6, y2 * 6, z2 * 6, 3)
    ring2 = nac2 & (z2 > 2.17) & ~((np.abs(np.abs(x2) - 2.42) < 0.2) & (y2 < -0.47))
    col = np.where(ring2[..., None], lin(0x5E4A32) * (0.75 + 0.5 * heat[..., None]), col)
    wk = wg2 & (x2 > AXW - 0.05) & (x2 < AXW + 0.42) & (ny2 > 0.3) & (z2 < WR[0, 2] - 0.05) & (z2 > WR[0, 2] - WR[0, 3] * 0.92)
    col = np.where(wk[..., None], lin(0x28292B) * (0.9 + 0.2 * fbm(x2 * 9, y2 * 9, z2 * 9, 2)[..., None]), col)
if KIND == 'he162':
    # BMW 003: dudağın önü ve içi aşınmış alüminyum (dışa doğru boyaya karışır); arka bölüm (z −1,17'den geride) ısıdan
    # kararmış çelik, hafif menevişli
    lw_ = np.clip((z2 - 1.36) / 0.03 + 0.6 * (fbm(x2 * 9, y2 * 9, z2 * 9, 2) - 0.5), 0, 1) * (HE_R >= 0.31) + (HE_R < 0.31)
    alu_ = lin(0xA7ACAF) * (0.92 + 0.16 * fbm(x2 * 8, y2 * 8, z2 * 8, 2)[..., None])
    col = np.where(HE_LIP[..., None], col * (1 - lw_[..., None]) + alu_ * lw_[..., None], col)
    heat = fbm(x2 * 5, y2 * 5, z2 * 5, 3)
    tint = lin(0x2E2F31) * (0.78 + 0.45 * heat[..., None]) + (lin(0x3A3040) - lin(0x2E2F31)) * np.clip((-1.4 - z2) / 0.4, 0, 1)[..., None] * 0.6
    col = np.where(HE_AFT[..., None], tint, col)
if KIND in ('bf109f', 'bf109g'):
    # Yan benekleri 74, 75 ve 02; göbek RLM 70 (F ve G'de burun 0,30 / 0,38 m uzun)
    dens = np.where(fin2, 0.4, np.clip((y2 - 0.0) / 0.4, 0, 1) ** 1.5) * (fus2 | fin2) * (1 - spine)
    for i_, mc in enumerate((0x4A5158, 0x6F7276, 0x7A7B6C)):
        mm = np.clip((fbm(x2 * 5.0 + 13 * i_, y2 * 5.0, z2 * 5.0, 3) - (0.7 + 0.02 * i_ - 0.16 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.8
        col = col * (1 - mm[..., None]) + lin(mc) * mm[..., None]
    col = np.where((fus2 & (z2 >= 2.42 + (0.38 if KIND == 'bf109g' else 0.3)))[..., None], lin(0x3B4737), col)
if KIND in ('spitfire5', 'spitfire9', 'spitfire14'):
    # Sky göbek ve gövde bandı (yatay kuyruğun önünde), dış kanatta sarı hücum kenarı
    zmax2 = float(z2[cov2].max())
    # (Göbek dokulu modelde değil: bu satır kaportanın önünü boyuyor; Mk XIV'te yok, Vb ve IX'ta eskisi gibi)
    if KIND != 'spitfire14':
        col = np.where((fus2 & (z2 > zmax2 - 0.6))[..., None], lin(0xC4C8A4), col)
    col = np.where((fus2 & (np.abs(z2 + 4.0) < 0.23))[..., None], lin(0xC4C8A4), col)
    col = np.where((wing2 & (np.abs(x2) > 2.0) & (np.abs(x2) < 4.0) & (nz2 > 0.45))[..., None], lin(0xD8A23A), col)
if KIND == 'hurricane4':
    # Sky gövde bandı (yatay kuyruğun önünde), dış kanatta sarı hücum kenarı (göbek kodda koyu)
    col = np.where((fus2 & (np.abs(z2 + 4.0) < 0.23))[..., None], lin(0xC4C8A4), col)
    col = np.where((wing2 & (np.abs(x2) > 2.9) & (np.abs(x2) < 5.85) & (nz2 > 0.45))[..., None], lin(0xD8A23A), col)
if KIND == 'hs129':
    # Doğu Cephesi tanıma sarısı (RLM 04): kanat uçlarının altı ve burnun ucu (ön camın önüne kadar)
    col = np.where((wing2 & (np.abs(x2) > 5.7) & (ny2 < -0.2))[..., None], lin(0xD8B43A), col)
    col = np.where((fus2 & (z2 > 1.45) & (np.abs(x2) < 0.7))[..., None], lin(0xD8B43A), col)
if RK not in LEGACY:
    if ST.get('sides') is not None:
        # Üç ton (ABD donanması 1943): üst renk sırtta, yanlar ve dikey kuyruk ara renk, altlar beyaz
        sidem = (fus2 | nac2) * (1 - upper) * np.clip((ny2 - ST.get('sdemarc', -0.45)) / 0.15, 0, 1)
        sidem = np.where(fin2, 1.0, sidem)
        col = col * (1 - sidem[..., None]) + lin(ST['sides']) * sidem[..., None]
    if ST.get('mottle'):
        # Yan benekleri (geç Luftwaffe avcıları): gövde yanında yukarıdan aşağı seyrelir, dikey kuyrukta seyrek
        side = (fus2 | nac2) * (1 - upper)
        hy = np.where(nac2, down(nrel), ny2)  # nacellede normal içe bakabilir: eksenden yükseklik
        dens = np.where(fin2, 0.45, np.clip((hy + 0.15) / 0.55, 0, 1) ** 1.5 * side)
        for i_, mc in enumerate(ST['mottle']):
            mm = np.clip((fbm(x2 * 5.0 + 13 * i_, y2 * 5.0, z2 * 5.0, 3) - (0.7 + 0.02 * i_ - 0.16 * dens)) / 0.09, 0, 1) * (dens > 0.02) * 0.8
            col = col * (1 - mm[..., None]) + lin(mc) * mm[..., None]
    if sch == 'metal':
        # Çıplak alüminyum: levhaların tonu farklı (haddeleme), bazısı sarımsı ya da mavimsi
        cx_, cy_, cz_ = np.floor(x2 / 0.85).astype(np.int64), np.floor((y2 + 3) / 0.55).astype(np.int64), np.floor((z2 + 30) / 0.6).astype(np.int64)
        pv, pw = hash3(cx_, cy_, cz_), hash3(cx_ + 7, cy_ + 3, cz_ + 11)
        col = col * (1 + 0.1 * (pv - 0.5))[..., None] * (1 + 0.05 * (pw - 0.5)[..., None] * np.array([1, 0, -1], np.float32))
    if ST.get('blotch'):
        # Çıplak metal üstüne sık boya benekleri (Japon ordusunun sahada boyadığı "madara"): üst yüzler ve yanlar, alt yüz temiz
        bc, bd = ST['blotch']
        mm = np.clip((fbm(x2 * 2.6, y2 * 2.6, z2 * 2.6, 3) - (0.6 - 0.14 * bd)) / 0.045, 0, 1) * upper * 0.94
        col = col * (1 - mm[..., None]) + lin(bc) * mm[..., None]
    if ST.get('antiglare'):
        # Parlama önleyici (zeytin yeşili): burnun üstü, ön camın önünde
        a0, a1 = ST['antiglare'][:2]
        col = np.where((fus2 & (z2 > a0) & (z2 < a1) & (ny2 > ST.get('antiglare_ny', 0.35)))[..., None], lin(ST['antiglare'][2] if len(ST['antiglare']) > 2 else 0x4B4C35), col)
    if ST.get('nac_glare'):
        # Nacellede parlama önleyici (yalnız bunu isteyen uçak): kaportanın ve nacellenin üstten gövdeye bakan yanı (açı üstte 0,
        # içte 90°; −10…125°), pilotun görüş çizgisinde
        g0, g1 = ST['nac_glare'][:2]
        ga = np.degrees(np.arctan2(-np.sign(x2) * nx2, ny2))
        col = np.where((nac2 & (z2 > g0) & (z2 < g1) & (ga > -10) & (ga < 125))[..., None], lin(ST['nac_glare'][2] if len(ST['nac_glare']) > 2 else 0x4B4C35), col)
    if ST.get('band'):
        # RAF gövde bandı (18 inç, Sky), yatay kuyruğun önünde
        bz = ST.get('band_z', float(TR[:, 2].max()) + 0.45)
        col = np.where((fus2 & (np.abs(z2 - bz) < ST.get('band_w', 0.23)))[..., None], lin(ST['band']), col)
    if ST.get('le'):
        # Dış kanatta sarı hücum kenarı şeridi (RAF 1941 sonrası)
        sp_ = float(WR[-1, 0])
        xc2 = (np.interp(np.abs(x2), WR[:, 0], WR[:, 2]) - z2) / np.maximum(np.interp(np.abs(x2), WR[:, 0], WR[:, 3]), 0.3)
        le0, le1 = ST.get('le_span', (0.42, 0.86))
        col = np.where((wg2 & (np.abs(x2) > le0 * sp_) & (np.abs(x2) < le1 * sp_) & (xc2 < ST.get('le_w', 0.07)))[..., None], lin(ST['le']), col)
    if ST.get('spinner') is not None:
        # Pervane göbeği: gövdenin en önünden ileri (tek motorlu) ya da nacellenin önü
        sm = fus2 & (z2 > Z1 + 0.02)
        if NAC:
            sm = sm | (nac2 & (z2 > NR[-1, 0] + min(p_['dz'] for p_ in PODS) + 0.02))
        col = np.where(sm[..., None], lin(ST['spinner']), col)
    if ST.get('cowl_color') is not None:
        # Ayrı renkli motor kaportası (göbek hariç: gövdenin en ön kesitine kadar)
        col = np.where((fus2 & (z2 > ST['cowl']) & (z2 < Z1 + 0.02))[..., None], lin(ST['cowl_color']), col)
    if ST.get('nose_col') is not None:
        # Kaportanın önünde renkli halka (alay işareti): z'si verilen yerden gövdenin en ön kesitine dek
        col = np.where((fus2 & (z2 > ST['nose_col'][0]) & (z2 < Z1 + 0.02))[..., None], lin(ST['nose_col'][1]), col)
    if ST.get('walkway'):
        # Kanat kökünde siyah kaymaz basma yeri (walkway: açıklıkta x0, x1), hücumdan firara üst yüz; pürüzlü, mat
        wk0, wk1 = ST['walkway'][:2]
        wkm = wg2 & (np.abs(x2) > wk0) & (np.abs(x2) < wk1) & (ny2 > 0.2)
        if len(ST['walkway']) > 2:
            wkm &= z2 < ST['walkway'][2]  # üçüncü öğe: yalnız bu z'nin gerisi (F4U: veterin üçte birinden firara)
        col = np.where(wkm[..., None], lin(0x1C1D1F) * (0.8 + 0.4 * fbm(x2 * 30, y2 * 30, z2 * 30, 2))[..., None], col)
    if ST.get('stripes'):
        # Siyah-beyaz tanıma şeritleri (Kore'deki İngiliz ve Avustralya donanma uçakları): kanatta açıklıkta (x0, x1), gövdede
        # boyda (z0, z1) beşer eşit bant, beyazla başlar; altta ve üstte, kumanda yüzeyleri dahil
        (sx0, sx1), (sz0, sz1) = ST['stripes']
        ws_ = wg2 & (np.abs(x2) > sx0) & (np.abs(x2) < sx1)
        wb_ = np.floor((np.abs(x2) - sx0) / (sx1 - sx0) * 5).astype(np.int64)
        fs_ = fus2 & (z2 > sz0) & (z2 < sz1)
        fb_ = np.floor((z2 - sz0) / (sz1 - sz0) * 5).astype(np.int64)
        for m_, b_ in ((ws_, wb_), (fs_, fb_)):
            col = np.where((m_ & (b_ % 2 == 0))[..., None], lin(0xE2E2DC), col)
            col = np.where((m_ & (b_ % 2 == 1))[..., None], lin(0x1E1F21), col)
    if ST.get('exh_panel'):
        # Egzoz borularının arkasında ısıdan kararmış levha (iki yanda): koyu, isli, arkaya doğru akan lekeler
        zb_, zt_, el_, yb_, yt_ = ST['exh_panel']
        zf2 = zb_ + (zt_ - zb_) * (y2 - yb_) / (yt_ - yb_)
        epm = fus2 & (z2 < zf2) & (z2 > zf2 - el_) & (y2 > yb_) & (y2 < yt_) & (np.abs(nx2) > 0.3)
        sn_ = np.clip((fbm(x2 * 4, y2 * 22, z2 * 2.5, 3) - 0.3) / 0.45, 0, 1)
        ec_ = lin(0x262524) * (1 - sn_[..., None]) + lin(0x6E675E) * sn_[..., None]
        ec_ *= (0.7 + 0.3 * np.clip((zf2 - z2) / el_, 0, 1))[..., None]  # borulara yakın kısım daha isli
        col = np.where(epm[..., None], ec_, col)
    if ST.get('fin_cap'):
        # Dikey kuyruğun tepesinde hücum kenarında açık renkli dielektrik kapak (F4U-4; fin_cap: alt ve üst y, alttaki genişlik,
        # hücum kenarı çizgisi z = za + kz·(y − ya)): alt kenarı yatay, tepeye doğru hücum kenarında sivrilir
        fy0, fy1, fw, fza, fya, fkz = ST['fin_cap']
        fcm = fin2 & (y2 > fy0) & (y2 < fy1) & (z2 > fza + fkz * (y2 - fya) - fw * (fy1 - y2) / (fy1 - fy0) - 0.01)
        col = np.where(fcm[..., None], lin(0xC6C3B4) * (0.9 + 0.15 * fbm(x2 * 9, y2 * 9, z2 * 9, 2))[..., None], col)
    if ST.get('fin_check') or ST.get('fin_flash'):
        # Yandaki dikey kuyrukların sabit kısmında boyalı işaretler (Lancaster, Halifax; 2026-12-22): oyun kuyruk bayrağını yalnız
        # ortadaki kuyruğa çizer (models.ts markSpots), yandaki kuyruklarınki dokuda. Menteşenin önünde, iki kuyrukta. Kuyruk yüzü
        # konumdan ve yandan bakan normalden (fin2 yatay kuyruğun kalınlığındaki şeridi yatay kuyruğa sayıyor, bayrak ikiye bölünüyordu)
        sol2 = down(solid.astype(np.float32)) > 0.5
        fx_ = np.zeros_like(fin2)
        for f_ in META.get('fins', []):
            fx_ |= sol2 & (np.abs(np.abs(x2) - abs(f_['x'])) < f_['t'] + 0.1) & (z2 > f_['hz'] + 0.02) & (z2 < f_['zmax'] + 0.12) & (np.abs(nx2) > 0.6)
        if ST.get('fin_check'):
            # Dama (birlik işareti): (y0, y1, arka z, ön z, sütun sayısı, renk A, renk B), iki yüzde; kareler önden ve alttan sayılır
            cy0, cy1, cz0, cz1, cn, cA, cB = ST['fin_check']
            s_ = (cz1 - cz0) / cn
            cm = fx_ & (y2 > cy0) & (y2 < cy1) & (z2 > cz0) & (z2 < cz1)
            par = (np.floor((cz1 - z2) / s_).astype(np.int64) + np.floor((y2 - cy0) / s_).astype(np.int64)) % 2 == 0
            col = np.where((cm & par)[..., None], lin(cA), np.where(cm[..., None], lin(cB), col))
        if ST.get('fin_flash'):
            # C tipi kuyruk bayrağı (1942 sonrası): önden kırmızı 11, beyaz 2, mavi 11 birim; (y0, y1, arka z, ön z, iki yüzde mi)
            fy0, fy1, fz0, fz1, both = ST['fin_flash']
            fm = fx_ & (y2 > fy0) & (y2 < fy1) & (z2 > fz0) & (z2 < fz1)
            if not both:
                fm &= nx2 * np.sign(x2) > 0.2  # yalnız dış yüz
            u_ = (fz1 - z2) / (fz1 - fz0)
            fc = np.where((u_ < 11 / 24)[..., None], lin(0xA8302C), np.where((u_ < 13 / 24)[..., None], lin(0xEEEEE8), lin(0x2B3A64)))
            col = np.where(fm[..., None], fc, col)
# Boya bölgeleri, metal tonu, ısı rengi ve yazılar (yalnız bunları isteyen uçak; ABD jetleri, 2026-12-25). Solma, kir ve yıpranma üstlerine gelir
if any(k_ in ST for k_ in ('metal_tone', 'heat', 'zones', 'yazi')):
    PART2 = {'fus': fus2 & ~fin2, 'fin': fin2, 'wing': down((wing | ail | flp).astype(np.float32)) > 0.5, 'tail': down((tailplane | elev).astype(np.float32)) > 0.5,
             'nac': nac2, 'all': np.ones_like(fus2)}
if ST.get('metal_tone'):
    # Çıplak metal levha levha ayrı alaşım ve cila: her panelin tonu biraz farklı (metal_tone: 0–1), geniş alanlarda hafif sıcak/soğuk kayma
    mt_ = ST['metal_tone']
    pn_ = hash3(np.floor(x2 / 0.8).astype(np.int64) + 7, np.floor((y2 + 3) / 0.55).astype(np.int64), np.floor((z2 + 12) / 0.95).astype(np.int64))
    col *= (1 + 0.34 * mt_ * (pn_ - 0.55))[..., None]
    wc_ = (fbm(x2 * 0.9 + 3, y2 * 0.9, z2 * 0.5, 3) - 0.5) * mt_
    col *= np.stack([1 + 0.16 * wc_, 1 + 0.04 * wc_, 1 - 0.14 * wc_], -1).astype(np.float32)
for h_ in ST.get('heat', ()):
    # Isıdan renk değiştiren metal (kuyruk, art yakıcı bölgesi): (ön z, arka z, güç[, |x| sınırı]). Arkaya doğru saman, kahve, mor, mavi-gri;
    # çerçeve hizalarında halka halka, akış yönünde lekeli
    a_ = np.clip((h_[0] - z2) / (h_[0] - h_[1]), 0, 1)
    a_ = np.clip(a_ + 0.22 * (fbm(x2 * 2.2, y2 * 2.2, z2 * 1.1 + 9, 3) - 0.5) + 0.06 * np.sin(z2 * 2 * math.pi / 0.42), 0, 1) * (z2 < h_[0])
    ramp_ = np.stack([lin(c) for c in (0xADB3B8, 0xB3A68A, 0x9A8468, 0x7D6E74, 0x68707F, 0x5F6468)])
    p_ = a_ * (len(ramp_) - 1)
    i_ = np.clip(p_.astype(np.int64), 0, len(ramp_) - 2)
    f_ = (p_ - i_)[..., None]
    tint_ = ramp_[i_] * (1 - f_) + ramp_[i_ + 1] * f_
    m_ = np.clip(a_ * 6, 0, 1) * h_[2] * PART2['fus'] * ((np.abs(x2) < h_[3]) if len(h_) > 3 else 1)
    col = col * (1 - m_[..., None]) + tint_ * m_[..., None]
for zn in ST.get('zones', ()):
    # Boya bölgesi: dict(part='fus'|'wing'|'tail' (yatay kuyruk)|'fin'|'nac'|'all', z=(arka, ön), y=(alt, üst), ax=(|x| iç, dış), ny=(en az, en çok), color=0x…,
    #   mix=1, soft=kenar geçişi (m; 0,004 keskin), le=(veter kesri, iki yüz)): hepsi isteğe bağlı. Eğik kenar: zy=(eğim) ile z sınırları y'ye göre kayar
    #   (z + zy·y); radom, camın önündeki mat şerit, kırmızı hava girişi dudağı, kuyruk şeritleri, siyah basamak yerleri
    sf_ = zn.get('soft', 0.004)
    m_ = PART2[zn.get('part', 'all')].astype(np.float32)
    zz_ = z2 + zn.get('zy', 0.0) * y2 + zn.get('zx', 0.0) * np.abs(x2)
    for key_, val_ in (('z', zz_), ('y', y2), ('ax', np.abs(x2)), ('ny', ny2)):
        if key_ in zn:
            lo_, hi_ = zn[key_]
            s2_ = sf_ if key_ != 'ny' else 0.06
            m_ = m_ * np.clip((val_ - lo_) / s2_ + 0.5, 0, 1) * np.clip((hi_ - val_) / s2_ + 0.5, 0, 1)
    if 'side' in zn:
        m_ = m_ * (np.sign(x2) == zn['side'])
    m_ = (m_ * zn.get('mix', 1.0))[..., None]
    col = col * (1 - m_) + lin(zn['color']) * m_
for t_ in ST.get('yazi', ()):
    # Yazı (tools/blender/yazi.mjs maskesi): dict(png='navy', yer='yan'|'sol'|'sag'|'ust'|'alt', at=(z, y) yanda, (x, z) kanatta, h=harf boyu (m),
    #   color=0x…, egim=derece, part='fus'|'fin'|'wing'). Yanda iki yüzde de burundan kuyruğa değil, bakana göre soldan sağa okunur;
    #   'ust' ve 'alt' harflerin tepesi hücum kenarına bakar
    im_ = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yazi', t_['png'] + '.png'))
    im_.colorspace_settings.name = 'Non-Color'
    W_, H_ = im_.size
    tex_ = np.array(im_.pixels[:], np.float32).reshape(H_, W_, 4)[..., 0]
    h_, w_ = t_['h'], t_['h'] * W_ / H_
    ca_, sa_ = math.cos(math.radians(t_.get('egim', 0))), math.sin(math.radians(t_.get('egim', 0)))
    yer_ = t_.get('yer', 'yan')
    jobs_ = []
    if yer_ in ('yan', 'sol', 'sag'):
        for sg_ in ((1, -1) if yer_ == 'yan' else (1,) if yer_ == 'sol' else (-1,)):
            jobs_.append((sg_ * (t_['at'][0] - z2), y2 - t_['at'][1], (nx2 * sg_ > 0.25) & (x2 * sg_ > -0.02) & PART2[t_.get('part', 'fus')]))
    else:
        up_ = 1 if yer_ == 'ust' else -1
        jobs_.append((up_ * (t_['at'][0] - x2), z2 - t_['at'][1], (ny2 * up_ > 0.25) & PART2[t_.get('part', 'wing')]))
    for du_, dv_, mk_ in jobs_:
        uu_ = (du_ * ca_ + dv_ * sa_) / w_ + 0.5
        vv_ = (dv_ * ca_ - du_ * sa_) / h_ + 0.5
        in_ = mk_ & (uu_ > 0) & (uu_ < 1) & (vv_ > 0) & (vv_ < 1)
        fx2_, fy2_ = np.clip(uu_ * W_ - 0.5, 0, W_ - 1.001), np.clip(vv_ * H_ - 0.5, 0, H_ - 1.001)
        ix_, iy_ = fx2_.astype(np.int64), fy2_.astype(np.int64)
        tx_, ty_ = fx2_ - ix_, fy2_ - iy_
        s_ = (tex_[iy_, ix_] * (1 - tx_) + tex_[iy_, ix_ + 1] * tx_) * (1 - ty_) + (tex_[iy_ + 1, ix_] * (1 - tx_) + tex_[iy_ + 1, ix_ + 1] * tx_) * ty_
        s_ = (np.clip((s_ - 0.3) / 0.4, 0, 1) * in_ * t_.get('mix', 0.94))[..., None]
        col = col * (1 - s_) + lin(t_.get('color', 0x1A1C1E)) * s_
ozel('boya', 'col')
# Solma (üst yüzler), levha tonu, kir izleri (akış yönünde), yağ (burun altı), kumaş
n1 = fbm(x2 * 1.3, y2 * 1.3, z2 * 1.3)
col *= (1 + 0.07 * upper * (n1 - 0.4))[..., None]
col = col * (1 - 0.08 * upper[..., None]) + 0.08 * upper[..., None] * col.mean(-1, keepdims=True) * 1.15
cellv = hash3(np.floor(x2 / 0.55).astype(np.int64), np.floor((y2 + 3) / 0.45).astype(np.int64), np.floor((z2 + 10) / 0.62).astype(np.int64))
col *= (1 + 0.035 * (cellv - 0.5) * ~fabric2)[..., None]
streak = fbm(x2 * 4.0, y2 * 4.0, z2 * 0.35, 3)
dirt = np.clip((streak - 0.52) / 0.3, 0, 1) * (0.5 + 0.5 * (1 - upper))
col *= (1 - 0.16 * dirt)[..., None]
oilm = nac2 if (KIND in ('bf110', 'he111') or NAC) else fus2  # yağ izi motorun altından: tek motorluda gövde, çift motorluda nacelle
oil = np.clip((fbm(x2 * 3, y2 * 3, z2 * 0.5 + 4, 3) - 0.45) / 0.3, 0, 1) * (z2 < OIL[0] + 3) * (z2 > OIL[0] - 3.5) * (y2 < OIL[1]) * oilm
col = col * (1 - 0.35 * oil[..., None]) + 0.35 * oil[..., None] * lin(0x2A2418)
col = np.where(fabric2[..., None], col * np.array([1.02, 1.0, 0.97], np.float32) * (0.98 + 0.04 * n1[..., None]), col)
# Dikiş kiri (bütün uçaklar, 2026-12-19): panel dikişi, perçin ve vida ince koyu çizgi, çıplak metalde daha belirgin (yıpranmış
# boyada aşağıdaki dal ayrıca ovar ve karartır)
if not ST.get('wear'):
    seamd = np.clip(np.maximum(cav2 * 1.2, groove2), 0, 1) * ~fabric2
    col *= (1 - (0.24 if ST.get('scheme') == 'metal' else 0.17) * min(1.0, 1.75 / SW ** 0.5) * seamd)[..., None]
# Boya dökülmesi: sol kanat kökünde basma yeri, hücum kenarları, kaporta dikişleri; altından alüminyum
hi = fbm(x2 * 38, y2 * 38, z2 * 38, 3)
walk = wing2 & ((y2 < YSPLIT) if META.get('WR2') else True) & (np.abs(x2) > WALK[0]) & (np.abs(x2) < WALK[1]) & (z2 > WALK[2]) & (z2 < WALK[3]) & (ny2 > 0.4) & ((x2 > 0) | (KIND in ('ju87b', 'he111')) | ST.get('walk_both', False))
# Basma yeri dökülmesi öbek öbek: düzgün serpilmiş benekler tuz gibi duruyordu (Do 217, 2026-12-08; 2026-12-19'dan beri bütün uçaklarda)
walk = walk * np.clip((fbm(x2 * 2.2 + 7, y2 * 2.2, z2 * 2.2, 2) - 0.48) / 0.18, 0, 1)
lead = np.clip((nz2 - 0.85) / 0.12, 0, 1) * (wing2 | fin2) * (fbm(x2 * 2, y2 * 2, z2 * 2, 2) > 0.55)
chip_m = np.maximum.reduce([walk * 0.5, lead * 0.3, (cav2 > 0.3) * (z2 > -1.4) * (fus2 | nac2) * 0.3])
# chip=False: boyasız uçakta dökülecek boya yoktur (parlak metalin üstünde koyu benek oluyordu)
chip = (hi > 0.8 - 0.12 * chip_m) * (chip_m > 0) * ~fabric2 * ST.get('chip', True)
col = np.where(chip[..., None], ALU * 0.62, col)
if ST.get('wear'):
    # Yıpranmış servis boyası (wear: 0–1): levhalar ayrı solmuş, üst yüzde geniş solma lekeleri, panel dikişlerinde kir çizgisi;
    # dikiş boyunca, hücum kenarında, nacelle ağzında ve basma yerinde dökülme (altından alüminyum). Tek tonlu koyu boya
    # pürüzsüz ve plastik gibi duruyordu (Kikka, 2026-12-07)
    wv = ST['wear']
    pan = hash3(np.floor(x2 / 0.7).astype(np.int64) + 31, np.floor((y2 + 3) / 0.5).astype(np.int64), np.floor((z2 + 10) / 0.8).astype(np.int64))
    col *= (1 + 0.32 * wv * (pan - 0.5) * ~fabric2)[..., None]
    col *= (1 + 0.24 * wv * (fbm(x2 * 0.8 + 5, y2 * 0.8, z2 * 0.8, 3) - 0.5) * upper)[..., None]
    # Dikişin iki yanı ovulmuş, açık (koyu boyada koyu çizgi kayboluyordu); ortası kirli, koyu
    band = np.clip(cav2 * 1.6, 0, 1)
    for _ in range(3):
        band = (band + np.roll(band, 1, 0) + np.roll(band, -1, 0) + np.roll(band, 1, 1) + np.roll(band, -1, 1)) / 5
    # Ovulma yer yer: düzenli açık ızgara kareli kâğıt gibi duruyordu
    rub = np.clip(band * 5, 0, 1) * np.clip((fbm(x2 * 1.6 + 2, y2 * 1.6, z2 * 1.6, 3) - 0.38) / 0.25, 0, 1) * ~fabric2
    col = col * (1 + 0.35 * wv * rub[..., None]) + 0.007 * wv * rub[..., None]
    col *= (1 - 0.5 * wv * np.clip(cav2 * 1.6, 0, 1))[..., None]
    hi2 = fbm(x2 * 22 + 3, y2 * 22, z2 * 22, 3)
    lead2 = np.clip((nz2 - 0.72) / 0.2, 0, 1) * (wing2 | fin2 | nac2)
    wm = np.maximum.reduce([np.clip(cav2 * 1.6, 0, 1) * 0.55, lead2, walk * 0.45]) * wv
    wchip = (hi2 > 0.8 - 0.22 * wm) * (wm > 0.05) * ~fabric2 * cov2
    col = np.where(wchip[..., None], ALU * 0.68, col)
    chip = chip | wchip
    if ST.get('cowl_wear'):
        # Kaportada öbek öbek dökülmüş boya (cowl_wear: 0–1; I-16: egzoz çevresi, ön levha), göbekte yok; altındaki metal kirli, koyu
        cwn = fbm(x2 * 8 + 13, y2 * 8, z2 * 8, 3) + 0.25 * (hi2 - 0.5)
        cwp = fus2 & (z2 > ST['cowl']) & (z2 < Z1 + 0.02) & ~fabric2 & cov2 & (cwn > 0.72 - 0.1 * ST['cowl_wear'])
        col = np.where(cwp[..., None], ALU * (0.5 + 0.25 * hi2[..., None]), col)
        chip = chip | cwp
# Tozlukların altı çamurlu (yalnız Ju 87)
if KIND == 'ju87b':
    mud = spat2 * np.clip((-1.5 - y2) / 0.35, 0, 1) * (0.5 + 0.5 * fbm(x2 * 9, y2 * 9, z2 * 9, 3))
    col = col * (1 - 0.45 * mud[..., None]) + 0.45 * mud[..., None] * lin(0x4A3F30)
if ST.get('exh'):
    # Egzoz isi (yalnız bunu isteyen uçak; exh: (x, y, z, boy, en[, güç[, üst y]]) listesi): yığınların gerisinde nacelle yanında ve
    # kanadın üstünde (exh_wing=False: yalnız nacelle), akış yönünde kıvrık koyu lekeler; x nacelle yanının |x|'i, z yığınların
    # arkası, y'nin altı temiz. Üst y verilirse leke y ile üst y arasında yumuşak kenarlı bir şerittir (ağız hizasında iz), akışla
    # hafifçe genişler
    lat_ = np.abs(x2)
    exs = np.zeros_like(x2)
    for e_ in ST['exh']:
        ex_, ey_, ez_, el_, ew_ = e_[:5]
        k_ = e_[5] if len(e_) > 5 else 1.0
        al_ = ez_ - z2
        w_ = ew_ * (0.6 + 0.6 * np.clip(al_ / el_, 0, 1))
        yb_ = (y2 > ey_) if len(e_) < 7 else np.clip(np.minimum(y2 - ey_, e_[6] - y2) / (0.04 + 0.06 * np.clip(al_ / el_, 0, 1)), 0, 1)
        exs = np.maximum(exs, k_ * np.clip(al_ / 0.15, 0, 1) * np.clip(1 - al_ / el_, 0, 1) ** 0.6 * np.clip(1 - np.abs(lat_ - ex_) / w_, 0, 1) ** 0.7 * yb_)
    exs = exs * np.clip(0.75 + 0.8 * (fbm(x2 * 6.0, y2 * 6.0, z2 * 0.6 + 3, 3) - 0.45), 0.4, 1) * (((wing2 & (ny2 > 0.25)) if ST.get('exh_wing', True) else False) | nac2)
    if ST.get('exh_streak'):
        # Akış boyunca çizgi çizgi (kesitte sık, boyda seyrek gürültü; ortalama aynı, en çok 1): is bulanık leke değil, ince izler.
        # Bu uçaklarda güç 1'den büyük olabilir; exh_mix koyuluk (yoksa 0,9)
        n_ = np.clip((fbm(x2 * 22.0 + 5, y2 * 22.0, z2 * 1.1, 3) - 0.5) * 3.0 + 0.5, 0, 1)
        exs = np.clip(exs * (1 + ST['exh_streak'] * (2 * n_ - 1)), 0, 1)
    mx_ = ST.get('exh_mix', 0.9)
    col = col * (1 - mx_ * exs[..., None]) + mx_ * exs[..., None] * lin(0x231F1A)
ozel('son', 'col')
col = np.where(cov2[..., None], col, UNDER)
srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 0, 1), 1 / 2.4) - 0.055)
save(f'{KIND}_albedo.png' if KARO else f'{KIND}_albedo.jpg', np.clip(srgb, 0, 1), 'PNG' if KARO else 'JPEG', srgb=True)
spec = np.where(fabric2, 0.12, ST.get('spec', 0.3)) * (1 - 0.5 * dirt) + chip * 0.7 + oil * 0.25
if ST.get('wear'):
    # Parlaklık lekeli: cilalı ve tozlu yerler, levha başına farklı (düz parlaklık plastik gibi)
    spec = spec * (0.6 + 0.8 * fbm(x2 * 2.5 + 11, y2 * 2.5, z2 * 2.5, 3)) * (0.85 + 0.3 * pan)
if ST.get('exh'):
    spec = spec * (1 - 0.8 * exs)  # is mat
ozel('parlaklik', 'spec', 'PAINT2')
del camo, n1, streak, hi

# ---------------------------------------------------------------- ortam gölgesi (Cycles AO) + dikiş kiri; parlaklık G'de
ao_img = img('ao', TEX, (1, 1, 1, 1))
if 'ao' not in SAKLI:
    TEK = tek_ag()
for o in (objs if TEK is None else (TEK,)):
    mat = bpy.data.materials.new(f'ao_{o.name}')
    mat.use_nodes = True
    tn = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tn.image = ao_img
    mat.node_tree.nodes.active = tn
    o.data.materials.clear()
    o.data.materials.append(mat)
scene.cycles.samples = 48
scene.world = scene.world or bpy.data.worlds.new('W')
scene.world.light_settings.distance = 0.8
bpy.ops.object.select_all(action='DESELECT')
for o in (objs if TEK is None else (TEK,)):
    o.select_set(True)
bpy.context.view_layer.objects.active = TEK or objs[0]
sure('boya')
if 'ao' in SAKLI:
    A = SAKLI.pop('ao')
else:
    bpy.ops.object.bake(type='AO', margin=8, use_clear=False)
    A = np.array(ao_img.pixels[:], np.float32).reshape(TEX, TEX, 4)[..., 0]
    sakla(ao=A)
    tek_sil()
sure('ortam gölgesi')
aov = np.clip(A, 0, 1) * (1 - 0.4 * np.maximum(cav2, 0.8 * groove2))
# Hareketli yüzeyler menteşede komşusunun içine girer: pişirmede sahte karanlık (alt sınır)
jm2 = down((pid >= 2).astype(np.float32)) > 0.5
aov = np.where(jm2, np.maximum(aov, 0.82), aov)
ozel('ao', 'aov')
aov = np.where(cov2, 0.35 + 0.65 * aov, 1.0)
ozel('golge', 'aov')
spec = np.where(cov2, spec, 0.5)
save(f'{KIND}_aos.png', np.stack([aov, np.clip(spec, 0, 1), np.zeros_like(aov) if PAINT2 is None else PAINT2], -1), 'PNG')
for o in objs:
    o.data.materials.clear()

if KARO:  # geometri ve UV 2K pişirmeninkiyle aynı
    print('BITTI')
    if os.environ.get('DOKU_PROFIL'):
        _pr.disable()
        pstats.Stats(_pr).sort_stats('tottime').print_stats(45)
    sys.exit()
glb = os.path.join(OUT, f'{KIND}_skin.glb')
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_yup=True, export_apply=True, export_materials='NONE',
                          export_texcoords=True, export_normals=True, export_vertex_color='NONE')
print('GLB', glb, os.path.getsize(glb))
print('BITTI')
