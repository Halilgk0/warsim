# 90 mm top M1A1, M1A1 kundağında, ateş mevzisinde (2026-12-23 baştan kurulum). Düzen dönem ve müze fotoğraflarından
# (S/hava/ref/aa90: 01 Catalog 1944 resmi fotoğraf, 02-07 müze topları, 08-09 1942-43 dönem fotoğrafları, 10 mevzi, 11-12 FM 4-126
# şekil 2 ve 30-31, ek1 Catalog s. 211, ek2 silverhawk fotoğrafları, ek3 FM 4-126 yerleştirme sayfaları ve şekil 15 tapa ayar
# makinesi M13) ve S/hava/veri/mevcut_aa90.md'den; ölçüler ve tahminler S/hava/cikti/aa90/plan.md ve RAPOR.md.
#   - Taban (base): döküm kaide (zemine oturan flanş, yatak halkası), dört kol (iz kolu +z boji ucuna, arka kol -z dış mafsallı,
#     yan kollar teleskopik ve pimli), uçlarında su terazili tesviye krikoları, sekizgen delikli platform (karşılıklı kenarlar arası
#     3,8 m, dört yaprak, kenar köşebendi, ayaklar; delikler dokuda), kablo prizi ve yöneltme kablosu, tapa ayar makinesi M13
#     ayağı ve oturağıyla (sol arkada), boji (çift 10.00-22 tekerlek, eksantrik aks kolları, iki denge yayı silindiri, dişli
#     kutuları ve kolları), takozlar üstünde hazır M71 fişekleri ve fiber kaplar, platformda boş kovanlar.
#   - Dönen kısım (yaw): taban halkası, kafes yan duvarlar ve arka üstte muylu yatakları, ön kuşak, denge silindiri (yatay yay
#     silindiri, sol ön altta), solda yan doğrultma yeri (dişli kutusu, iki el çarkı, tahrik sütunu, pencereli gösterge-ayarlayıcı
#     ve sürgülü kapak, boş M28 dürbün yatağı (M24 takılı değil), katlanır 7 numara oturağı), sağda yükseliş yeri (dişli kutusu, iki
#     el çarkı, yükseliş pinyon kutusu, kadranlı gösterge-ayarlayıcı, topun bağlantı kutusu, katlanır 2 numara oturağı), kablo
#     boruları.
#   - Beşik (pitch): arka kama koruması (U, kalın döküm kenarlı), gövde, önde kutu kiriş, üstte delikli yaylı doldurucu (M8) gövdesi
#     ve kılavuz çubuğu, ön namlu desteği (kelepçe ve iki yarım halka levha: M1A1 kancası), namlunun altında iki geri tepme
#     silindiri, iki yükseliş dişli yayı (duvarların içinde), muylular, künye (sol), doldurucu tetiği (sol), nişancının ateş kolu
#     (sağ arka), beşiğin sağında T65 üstünde M26 dirsekli dürbün, sol geri tepme silindirinde doldurma valfi.
#   - Geri tepen kısım (recoil): kama halkası (dikey sürgülü kama, kol, üstte tesviye pabuçları), geri tepme pabucu ve piston
#     kolları, namlu, ağız kalınlaşması.
# Ölçek: muylu yerden 1,50 m, eksenin 0,40 m arkasında; namlu ekseni muylunun 0,30 m üstünde; namlu ağızdan kama halkasının arka
# yüzüne 4,737 m (Catalog of Standard Ordnance Items 1944 s. 211). Bağlantı (link) yok: denge yayı silindiri kundağa sabit, bağı içte.
import math
import os
import random
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _aa3790 import *  # noqa: E402,F401,F403
import toplar_kit as _K  # noqa: E402

BOYA = 0x5A5C38        # zeytin yeşili mat sentetik emaye (TM 9-294 "ENAMEL, synthetic, olive-drab, lusterless"; structures.ts od)
PRIMER = 0x7A3E2C      # kırmızı-kahve demir oksit astar (ton tahmin)
WEAR = 0.8             # sabit bataryada bakımlı ama kullanılmış
DUST = 0x9A8F78        # gri-kahve toprak tozu
MUD = 0x55493A
RUST = 0x6B3B1F
PITCH = (0.0, 1.50, -0.40)
TIP = (0.0, 0.30, 4.587)
TIPS = [TIP]
ELEV = (0.0, 80.0)     # Catalog s. 211
RECOIL = (0.75, 0.75)  # geri tepme boyu kaynakta yok: oyunun 0,75 m'si korundu, 80°'de sıkışma denetlendi
BEVEL = 0.008
SOOT = 0.7
LOD_TRIS = (18000, 3200)

TY, TZ = PITCH[1], PITCH[2]
set_T(TY, TZ)
BY = TIP[1]                        # namlu ekseni (muyluya göre)
D = 0x2E3133                       # koyu çelik (mekanizma)
OD_AMMO = 0x50533A                 # mermi gövdesi zeytin yeşili
FUZE_C = 0x8C7A4E                  # M43 tapası (pirinç tonu, tahmin)
GRY = 0x3C3F41                     # kauçuk kablo kılıfı, conta
FIBRE = 0x1E1F1C                   # siyah fiber kap
GERI = float(os.environ.get('AA90_GERI', '0') or 0.0)   # yalnız sıkışma denetimi çekimleri için (geri tepmiş duruş)
rnd = random.Random(9090)
UP, DOWN = (0, 1, 0), (0, -1, 0)
WEAR_SRC = []                      # el değen yerler: (nokta, yarıçap), mutlak
RUST_SRC = []                      # pas akıntısı: (nokta, en, boy), mutlak
HW = []                            # el çarkı jantları (merkez, eksen, yarıçap, jant kalınlığı), mutlak: elin değdiği yer parlar
CASES = []                         # boş kovanların ağzı, mutlak: is

# Küçük geometrik pah UV'yi ufalıyor (aa120, aa37m): BEV_MIN'den küçük pah atılır; pişirme kenarlara zaten yuvarlak normal veriyor.
BEV_MIN = 0.0125


def _bev(a, k, i):
    if 'bev' in k:
        if k['bev'] < BEV_MIN:
            k['bev'] = 0.0
    elif len(a) > i and a[i] < BEV_MIN:
        a = a[:i] + (0.0,) + a[i + 1:]
    return a, k


def box(g, *a, **k):
    a, k = _bev(a, k, 4)
    _K.box(g, *a, **k)


def boxr(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.boxr(g, *a, **k)


def cyl(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.cyl(g, *a, **k)


def cylp(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.cylp(g, *a, **k)


def prism(g, *a, **k):
    a, k = _bev(a, k, 6)
    _K.prism(g, *a, **k)


def plate(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.plate(g, *a, **k)


def hexa(g, *a, **k):
    a, k = _bev(a, k, 3)
    _K.hexa(g, *a, **k)


def hinge(g, c, axis, r, L, knuckles=3, col=None, cls=PAINT, lvl=None, pin=True):
    """Kitin menteşesi, pahsız (boğum pahları ayrı UV adalarıydı; aa120)."""
    with g.at(Tr(*c) @ frame(axis)):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', col, cls, n=12, lvl=lvl)
        if pin:
            cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', BRIGHT_C, BRIGHT, n=8, lvl=lvl)
            cyl(g, (0, 0, L / 2 + r * 0.3), r * 0.62, r * 0.25, 'z', STEEL_C, STEEL, n=8, lvl=2)


def oil(g, p, r):
    """Yağ lekesi: p parçanın ekseninde (pişirme dinlenme duruşunda mutlak konuma bakar)."""
    g.oil.append((tuple(g.world(p)), r))


def worn(g, p, r):
    WEAR_SRC.append((tuple(g.world(p)), r))


def rusty(g, p, w, L):
    RUST_SRC.append((tuple(g.world(p)), w, L))


def V3(*a):
    return Vector(a)


def offset_loop(poly, d):
    """Kapalı 2B çokgeni d kadar büyütür (d < 0 küçültür), köşeler gönyeli (aa120)."""
    n = len(poly)
    A = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sg = 1.0 if A > 0 else -1.0
    res = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = Vector((e0.y, -e0.x)) * sg, Vector((e1.y, -e1.x)) * sg
        m = n0 + n1
        m = m / max(1e-6, m.dot(n1))
        res.append(tuple(p1 + m * d))
    return res


def pan_seat(g, c, yaw=0.0, w=0.34, d=0.30, lip=0.0, lvl=None):
    """Pres sac oturak çanağı (delikli, kıvrık kenarlı, oval; aa37); lip > 0: arka yarıda kalkık kenar."""
    prof = [(0.0, -0.012), (w * 0.30, -0.010), (w * 0.42, -0.002), (w * 0.48, 0.014), (w * 0.52, 0.028), (w * 0.505, 0.034),
            (w * 0.465, 0.021), (w * 0.405, 0.004), (w * 0.28, -0.002), (0.0, -0.004)]
    with g.at(Tr(*c) @ Ry(yaw)):
        lathe(g, (0, 0, 0), 'y', prof, None, PAINT, n=28, M=Sc(1, 1, d / w), pat=P_PERF, lvl=lvl)
        if lip > 0:
            rx, rz = w * 0.512, d * 0.512
            arc = [(rx * math.cos(math.radians(a)), 0.028 + lip / 2, rz * math.sin(math.radians(a))) for a in range(195, 346, 15)]
            sweep(Split(g), arc, [(-0.002, -lip / 2), (0.002, -lip / 2), (0.002, lip / 2), (-0.002, lip / 2)], caps=True,
                  up=(0, 1, 0), lvl=lvl)


def oval_tag(g, c, normal, up, w, h, lvl=1):
    """Oval künye levhası (pirinç tonlu alüminyum): ince elips levha, kenarda iki perçin; kazınmış satırlar pişirmede."""
    with g.at(basis(c, normal, up)):
        cyl(g, (0, 0, 0.0015), w / 2, 0.003, 'z', 0xA8A496, BRIGHT, n=20, M=Sc(1, h / w, 1), lvl=lvl)
        for sx in (-1, 1):
            rivet(g, (sx * (w / 2 - 0.010), 0, 0.003), (0, 0, 1), 0.0035, 0xA8A496, BRIGHT, lvl=2)
        g.marks.append(('plate', tuple(g.world((0, 0, 0.003))), tuple(g.wdir((0, 0, 1))), tuple(g.wdir((0, 1, 0))), w * 0.78, h * 0.7))


def az_dir(az):
    """Azimut (derece, +z'den +x'e): yatay yön ve ona dik yan (sağ elde)."""
    a = math.radians(az)
    return Vector((math.sin(a), 0.0, math.cos(a))), Vector((math.cos(a), 0.0, -math.sin(a)))


# ================================================================ fişek ve kovan (M71 HE, 951 mm; M19 kovanı tahmin ölçüleri)
CASE90 = [(0.0, 0.0), (0.069, 0.0), (0.069, 0.010), (0.0625, 0.014), (0.0640, 0.022), (0.0610, 0.470), (0.0485, 0.515), (0.0470, 0.594)]


def round90(g, p, d, n=14, lvl=None, band=True):
    """M71 yüksek infilaklı fişek: kovan dibi p'de, d ileri. Pirinç kovan, zeytin yeşili mermi, bakır şerit, M43 tapası."""
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE90 + [(0.0455, 0.594), (0.0, 0.594)], BRASS_C, BRASS, n=n, lvl=lvl)
        pr = [(0.0, 0.590), (0.0449, 0.590), (0.0449, 0.700), (0.0442, 0.735), (0.0415, 0.770), (0.0370, 0.800), (0.0310, 0.826),
              (0.0245, 0.845), (0.0, 0.845)]
        lathe(g, (0, 0, 0), 'z', pr, OD_AMMO, PAINT, n=n, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.844), (0.0246, 0.844), (0.0230, 0.870), (0.0200, 0.900), (0.0150, 0.925), (0.0085, 0.943),
                                  (0.0, 0.951)], FUZE_C, BRASS, n=max(8, n - 4), lvl=lvl)
        if band:
            cyl(g, (0, 0, 0.616), 0.0462, 0.016, 'z', COPPER_C, COPPER, n=n, lvl=max(1, lvl or 0), caps=False)


def case90(g, M, lvl=2, n=12):
    """Boş kovan (pirinç, ağzı açık, dipte kapsül): yerel z boyunca, dip z=0'da."""
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', CASE90 + [(0.0440, 0.594), (0.0440, 0.560), (0.0, 0.560)], BRASS_C, BRASS, n=n, lvl=lvl)
        cyl(g, (0, 0, -0.0008), 0.010, 0.002, 'z', COPPER_C, COPPER, n=8, lvl=2)
        CASES.append(tuple(g.world((0, 0, 0.594))))


# ================================================================ taban (base): kaide, kollar, platform
RIN = 1.90                                            # platform: kenar ortasına uzaklık (karşılıklı kenarlar 3,8 m)
RC = RIN / math.cos(math.radians(22.5))               # köşeye uzaklık
DK, DT = 0.40, 0.008                                  # platform üstü, sac kalınlığı
ROPEN = 0.72                                          # ortadaki açıklık
SEAM = 0.006                                          # yaprak dikişinin yarı eni
OCT = [(RC * math.sin(math.radians(22.5 + 45 * k)), RC * math.cos(math.radians(22.5 + 45 * k))) for k in range(8)]
ARMS = {0: 4.40, 90: 4.90, 180: 4.90, 270: 4.90}      # kol azimutu: uç (kriko ekseni; iz kolunda kulak)
HR, HY = 0.80, 0.215                                  # kol menteşe pimi (yarıçap, yükseklik)
R0 = 0.70                                             # kol gövdesinin başı
PAD = 5.05                                            # kriko tablasının ekseni


def ped_r(y):
    """Kaide gövdesinin y'deki yarıçapı (profil ile aynı)."""
    pts = [(0.05, 0.78), (0.12, 0.72), (0.42, 0.645), (0.50, 0.63)]
    if y <= pts[0][0]:
        return pts[0][1]
    for (y0, r0), (y1, r1) in zip(pts, pts[1:]):
        if y <= y1:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return pts[-1][1]


def pedestal(g):
    # Döküm kaide: zemine oturan flanş, konik gövde, üstte yatak halkası (dönen kısmın halkası 0,60'ta oturur)
    lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (0.84, 0.0), (0.84, 0.03), (0.80, 0.05), (0.78, 0.05), (0.72, 0.12), (0.645, 0.42),
                              (0.63, 0.50), (0.635, 0.50), (0.635, 0.585), (0.60, 0.60), (0.40, 0.60), (0.0, 0.60)], n=48)
    with g.lvl(1):
        # Gövde kaburgaları (kol kulaklarının arasında) ve flanş cıvataları
        for k in range(8):
            az = 22.5 + 45 * k
            u, v = az_dir(az)
            p0, p1 = u * 0.80, u * ped_r(0.40)
            wedge(g, (p0.x, p0.z), (p1.x, p1.z), 0.03, 0.05, 0.07, 0.05, 0.40)
        bolt_ring(g, (0, 0.05, 0), 'y', 0.81, 24, 0.024, a0=0.13, lvl=2)
        # Gres nipelleri yatak halkasının altında (dönen kısmın toz eteği 0,53'e iner)
        for k in range(4):
            u, v = az_dir(45 + 90 * k)
            grease(g, tuple(u * 0.638 + V3(0, 0.46, 0)), tuple(u), 0.009)
    # Kol menteşe kulakları (her kolda iki kulak, yatay pim)
    for az in ARMS:
        u, v = az_dir(az)
        M = Matrix.Identity(4)
        for i in range(3):
            M[i][0], M[i][1], M[i][2] = u[i], (0, 1, 0)[i], v[i]
        for s in (-1, 1):
            q = v * (s * 0.135)
            pts = [(0.66, 0.06), (0.92, 0.10), (0.92, 0.32), (0.80, 0.37), (0.64, 0.37)]
            with g.at(Tr(*q) @ M):
                prism(g, pts, -0.018, 0.018, 'xy')
        cylp(g, tuple(u * HR + v * -0.17 + V3(0, HY, 0)), tuple(u * HR + v * 0.17 + V3(0, HY, 0)), 0.026, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(2):
            for s in (-1, 1):
                hexnut(g, tuple(u * HR + v * (s * 0.172) + V3(0, HY, 0)), tuple(v * s), 0.034, washer=True, col=D, cls=STEEL)
        oil(g, tuple(u * HR + V3(0, HY, 0)), 0.09)
    # Kablo prizleri (solda: yöneltme kablosu; arkada: tapa ayar makinesinin kablosu)
    for az, cap in ((52.0, True), (118.0, False)):
        u, v = az_dir(az)
        rr = ped_r(0.26)
        cylp(g, tuple(u * (rr - 0.02) + V3(0, 0.26, 0)), tuple(u * (rr + 0.09) + V3(0, 0.26, 0)), 0.055, n=16)
        cylp(g, tuple(u * (rr + 0.09) + V3(0, 0.26, 0)), tuple(u * (rr + 0.12) + V3(0, 0.26, 0)), 0.042, D, STEEL, n=14)
        with g.lvl(1):
            with g.at(Tr(*(u * (rr + 0.04) + V3(0, 0.26, 0))) @ frame(tuple(u))):
                for k in range(4):
                    a = math.pi / 4 + k * math.pi / 2
                    hexnut(g, (0.068 * math.cos(a), 0.068 * math.sin(a), -0.04), (0, 0, 1), 0.012, washer=False, lvl=2)
                box(g, (0, 0, -0.045), (0.15, 0.15, 0.012))
    return None


def arm_section(az, r):
    """Kol kesiti r'de: (yarı en, alt, üst)."""
    tip = ARMS[az]
    if r <= 2.0:
        t = (r - R0) / (2.0 - R0)
        return 0.11 - 0.01 * t, 0.06 + 0.03 * t, 0.355
    t = (r - 2.0) / max(0.1, tip - 2.0)
    return 0.10 - 0.025 * t, 0.09 + 0.06 * t, 0.355 - 0.03 * t


def arm_box(g, az, ra, rb, shrink=0.0, lvl=None, drop_top=False):
    """Kolun ra..rb arası kutu gövdesi (hexa); shrink: kesit içe (teleskopik iç kol)."""
    u, v = az_dir(az)
    P = []
    for r in (ra, rb):
        w, yb, yt = arm_section(az, r)
        w, yb, yt = w - shrink, yb + shrink, yt - shrink
        c = u * r
        P.append([c - v * w + V3(0, yb, 0), c + v * w + V3(0, yb, 0), c + v * w + V3(0, yt, 0), c - v * w + V3(0, yt, 0)])
    hexa(Split(g, 50), [tuple(p) for p in P[0] + P[1]], lvl=lvl)


def arm_point(az, r, side=0.0, y=None, top=False, bot=False):
    u, v = az_dir(az)
    w, yb, yt = arm_section(az, r)
    yy = yt if top else (yb if bot else (y if y is not None else (yb + yt) / 2))
    return u * r + v * side + V3(0, yy, 0)


def arm_handle(g, az, r, s):
    """Kolun yanında U tutamak (bükülmüş çubuk)."""
    u, v = az_dir(az)
    w, yb, yt = arm_section(az, r)
    yy = (yb + yt) / 2 + 0.02
    p0 = u * (r - 0.09) + v * (s * w) + V3(0, yy, 0)
    p1 = u * (r - 0.07) + v * (s * (w + 0.055)) + V3(0, yy, 0)
    p2 = u * (r + 0.07) + v * (s * (w + 0.055)) + V3(0, yy, 0)
    p3 = u * (r + 0.09) + v * (s * w) + V3(0, yy, 0)
    tube_segs(g, bend([tuple(p0), tuple(p1), tuple(p2), tuple(p3)], 0.025, 2), 0.010, cls=PAINT, n=8, lvl=1)
    for p in (p0, p3):
        with g.lvl(2):
            cyl(g, tuple(p), 0.018, 0.006, tuple(v * s), n=10)


def arm_jack(g, az, r):
    """Kol ucunda tesviye krikosu: kolun ucundaki dik kovan, vida, T kol, kaburgalı tabla; yanında su terazisi."""
    u, v = az_dir(az)
    w, yb, yt = arm_section(az, r)
    c = u * r
    # Kolun ucu: yuvarlak burun ve dik kovan
    cyl(g, tuple(c + V3(0, (yb + yt) / 2 + 0.01, 0)), w + 0.01, yt - yb + 0.03, 'y', n=20)
    cyl(g, tuple(c + V3(0, yt + 0.03, 0)), 0.055, 0.06, 'y', n=16)
    jack(g, tuple(c), 0.22, 0.42, screw_r=0.032, ang=math.radians(az) + 0.4, lvl=None)
    with g.lvl(1):
        # Su terazisi (pirinç yuva, cam tüp) kolun üstünde, krikonun önünde
        q = u * (r - 0.30) + V3(0, arm_section(az, r - 0.30)[2], 0)
        with g.at(Tr(*q) @ Ry(math.radians(az) + math.pi / 2)):
            box(g, (0, 0.010, 0), (0.12, 0.02, 0.035), BRASS_C, BRASS)
            cyl(g, (0, 0.024, 0), 0.008, 0.09, 'x', GLASS_C, GLASS, n=10)
            box(g, (0, 0.024, 0), (0.07, 0.012, 0.026), BRASS_C, BRASS, lvl=2)
    oil(g, tuple(c + V3(0, 0.45, 0)), 0.07)
    rusty(g, tuple(c + V3(0, yt, 0)), 0.04, 0.20)


def outrigger(g, az):
    u, v = az_dir(az)
    tip = ARMS[az]
    if az in (90, 270):
        # Yan kollar teleskopik: dış kol kaideden 2,7 m'ye, iç kol dışarı çekilmiş ve pimli
        arm_box(g, az, R0, 2.0)
        arm_box(g, az, 2.0, 2.70)
        w, yb, yt = arm_section(az, 2.70)
        c = u * 2.70
        P = [c - v * (w + 0.012) + V3(0, yb - 0.012, 0), c + v * (w + 0.012) + V3(0, yb - 0.012, 0),
             c + v * (w + 0.012) + V3(0, yt + 0.012, 0), c - v * (w + 0.012) + V3(0, yt + 0.012, 0)]
        Q = [p + u * 0.10 for p in P]
        hexa(g, [tuple(p) for p in P + Q])
        arm_box(g, az, 2.70, tip, shrink=0.022)
        # Kilit pimi (dik), halkası ve zinciri
        pc = u * 2.74 + V3(0, yt + 0.012, 0)
        cylp(g, tuple(pc + V3(0, -0.36, 0)), tuple(pc + V3(0, 0.05, 0)), 0.014, BRIGHT_C, BRIGHT, n=10)
        with g.lvl(1):
            torus(g, tuple(pc + V3(0, 0.075, 0)), tuple(v), 0.026, 0.006, BRIGHT_C, BRIGHT, n=12, m=5)
            pts = [pc + V3(0, 0.05, 0) + v * 0.02]
            for k in range(1, 8):
                t = k / 7
                pts.append(pc + v * (0.02 + 0.03 * t) + u * (-0.12 * t) + V3(0, 0.05 - 0.10 * math.sin(t * math.pi * 0.9), 0))
            tube(g, [tuple(p) for p in pts], 0.003, STEEL_C, STEEL, n=4, caps=False, lvl=2)
        worn(g, tuple(pc + V3(0, 0.07, 0)), 0.05)
        handles = (1.05, 2.25, 3.70)
    elif az == 180:
        # Arka kol: 3,0 m'de dış mafsal (iki kulak ve yatay pim)
        arm_box(g, az, R0, 2.0)
        arm_box(g, az, 2.0, 2.94)
        arm_box(g, az, 3.06, tip)
        for s in (-1, 1):
            w, yb, yt = arm_section(az, 3.0)
            c = u * 3.0 + v * (s * (w + 0.012))
            with g.at(Tr(*c) @ Ry(math.radians(az) - math.pi / 2)):
                plate(g, rrect(-0.15, yb - 0.01, 0.15, yt + 0.01, 0.04, 3), [], -0.012, 0.012, 'xy', bev=0.004)
        w, yb, yt = arm_section(az, 3.0)
        cylp(g, tuple(u * 3.0 + v * -(w + 0.05) + V3(0, (yb + yt) / 2, 0)), tuple(u * 3.0 + v * (w + 0.05) + V3(0, (yb + yt) / 2, 0)),
             0.024, BRIGHT_C, BRIGHT, n=12)
        with g.lvl(2):
            for s in (-1, 1):
                hexnut(g, tuple(u * 3.0 + v * (s * (w + 0.05)) + V3(0, (yb + yt) / 2, 0)), tuple(v * s), 0.03, col=D, cls=STEEL)
        oil(g, tuple(u * 3.0 + V3(0, (yb + yt) / 2, 0)), 0.08)
        handles = (1.05, 2.40, 3.70)
    else:
        # İz kolu (+z): boji ucuna uzanır; ucunda çeki halkası (kulak) ve iz krikosu
        arm_box(g, az, R0, 2.0)
        arm_box(g, az, 2.0, tip)
        handles = (1.05, 3.45)            # boji çatısının (z 2,18-2,92) dışında
    # Kolun üst kapak levhası (cıvatalı) ve yan el delik kapakları. Levhaların kola yaslanan yüzü silinir: orta görünüşün
    # seyreltmesi levhanın üst yüzünü atınca alt yüz kolun üstüyle aynı düzlemde kalıyor, iki yüzlü görünüşte titreşiyordu.
    with g.lvl(1):
        for (ra, rb) in ((R0 + 0.05, 1.95), (2.05, (2.62 if az in (90, 270) else (2.90 if az == 180 else tip - 0.25)))):
            pa, pb = arm_point(az, ra, top=True), arm_point(az, rb, top=True)
            beam(Drop(g, DOWN), tuple(pa + V3(0, 0.004, 0)), tuple(pb + V3(0, 0.004, 0)), 2 * arm_section(az, ra)[0] - 0.02, 0.008,
                 bev=0.0, up=(0, 1, 0))
        for rr in (1.45, 2.35):
            if az in (90, 270) and rr > 2.6:
                continue
            for s in (-1, 1):
                w, yb, yt = arm_section(az, rr)
                c = u * rr + v * (s * (w + 0.002)) + V3(0, (yb + yt) / 2, 0)
                with g.at(basis(tuple(c), tuple(v * s), (0, 1, 0))):
                    plate(Drop(g, (0, 0, -1)), rrect(-0.10, -0.06, 0.10, 0.06, 0.03, 3), [], 0.0, 0.006, 'xy')
                    with g.lvl(2):
                        for (px, py) in ((-0.08, -0.04), (0.08, -0.04), (-0.08, 0.04), (0.08, 0.04)):
                            hexnut(g, (px, py, 0.006), (0, 0, 1), 0.012, washer=False)
    for rr in handles:
        for s in (-1, 1):
            arm_handle(g, az, rr, s)
    if az == 0:
        # İz kolunun ucu: çeki kulağı (yuvarlak göz), iz krikosu, boji kancalarının pimleri
        w, yb, yt = arm_section(az, tip)
        c = u * tip + V3(0, (yb + yt) / 2, 0)
        plate(g, circle(0.0, 0.0, 0.10, 20), [circle(0.0, 0.0, 0.045, 16)], -0.03, 0.03, 'xz',
              M=Tr(*(c + u * 0.13)))
        hexa(g, [tuple(p) for p in (c - v * w + V3(0, -0.05, 0), c + v * w + V3(0, -0.05, 0), c + v * w + V3(0, 0.05, 0), c - v * w + V3(0, 0.05, 0),
                                    c + u * 0.06 - v * 0.06 + V3(0, -0.03, 0), c + u * 0.06 + v * 0.06 + V3(0, -0.03, 0),
                                    c + u * 0.06 + v * 0.06 + V3(0, 0.03, 0), c + u * 0.06 - v * 0.06 + V3(0, 0.03, 0))])
        jc = u * 3.90
        cyl(g, tuple(jc + V3(0, 0.30, 0)), 0.06, 0.10, 'y', n=16)
        jack(g, tuple(jc), 0.16, 0.30, screw_r=0.028, ang=0.3)
        # Boji kancalarının pimleri (yolda boji çatısı bunlara kenetlenir) ve denge silindiri bağlarının pimi (uçta)
        for rr in (2.30, 2.76, TRAIL_PIN):
            w2, yb2, yt2 = arm_section(az, rr)
            ym = (yb2 + yt2) / 2
            cylp(g, tuple(u * rr + v * -(w2 + 0.045) + V3(0, ym, 0)), tuple(u * rr + v * (w2 + 0.045) + V3(0, ym, 0)),
                 0.022, BRIGHT_C, BRIGHT, n=10)
            with g.lvl(1):
                for s in (-1, 1):
                    cyl(g, tuple(u * rr + v * (s * (w2 + 0.004)) + V3(0, ym, 0)), 0.042, 0.008, tuple(v), n=14)
            oil(g, tuple(u * rr + V3(0, ym, 0)), 0.05)
        oil(g, tuple(c + u * 0.13), 0.08)
    else:
        arm_jack(g, az, PAD)
        # Kolun ucunu krikoya bağlayan kısa uzantı
        arm_box(g, az, tip, PAD - 0.05, shrink=0.022 if az in (90, 270) else 0.0)
    # Platformu taşıyan kulaklar (kolun üstünden platformun altına)
    for rr in (1.05, 1.62):
        p = arm_point(az, rr, top=True)
        w = arm_section(az, rr)[0]
        boxr(g, p.x - (w if abs(u.z) > 0.5 else 0.05), p.x + (w if abs(u.z) > 0.5 else 0.05), p.y, DK - DT,
             p.z - (0.05 if abs(u.z) > 0.5 else w), p.z + (0.05 if abs(u.z) > 0.5 else w))
    rusty(g, tuple(arm_point(az, 1.95, top=True)), 0.03, 0.18)


def leaf(sx, sz):
    """Platformun çeyrek yaprağı (x, z): dikişler kol eksenlerinin üstünde, ortada kaideye açıklık."""
    ag = math.degrees(math.asin(SEAM / ROPEN))
    pts = [(SEAM, RIN), OCT[0], OCT[1], (RIN, SEAM), (math.sqrt(ROPEN ** 2 - SEAM ** 2), SEAM)]
    for k in range(1, 10):
        az = math.radians(90 - ag - (90 - 2 * ag) * k / 10)
        pts.append((ROPEN * math.sin(az), ROPEN * math.cos(az)))
    pts.append((SEAM, math.sqrt(ROPEN ** 2 - SEAM ** 2)))
    return [(sx * x, sz * z) for (x, z) in pts]


def platform(g):
    # Dört yaprak: üst yüz ve kenarlar (alt yüz silinir: hiç görünmez); delikler dokuda (boya kancası)
    for sx in (-1, 1):
        for sz in (-1, 1):
            plate(Drop(g, DOWN), leaf(sx, sz), [], DK - DT, DK, 'xz')
    # Dış kenar köşebendi (tek yüzlü dik etek) ve alt kenarında yatay ayak
    ring = offset_loop([(p[0], p[1]) for p in OCT], 0.004)
    band(g, ring, DK - 0.06, DK + 0.003)
    # Açıklığın kenarında halka (köşebent; yaprak kenarının 2 mm içinde)
    lathe(g, (0, 0, 0), 'y', [(ROPEN - 0.014, DK - 0.05), (ROPEN - 0.002, DK - 0.05), (ROPEN - 0.002, DK + 0.004),
                              (ROPEN - 0.014, DK + 0.004)], n=40, closed=True)
    # Yaprakların dikişleri boyunca menteşeler (iki yaprak birlikte katlanır) ve kilit mandalları
    with g.lvl(1):
        for az in (0, 90, 180, 270):
            u, v = az_dir(az)
            for rr in (1.10, 1.70):
                c = u * rr + V3(0, DK + 0.010, 0)
                hinge(g, tuple(c), tuple(u), 0.012, 0.16, knuckles=3, col=None, cls=PAINT)
                for s in (-1, 1):
                    q = c + v * (s * 0.04)
                    boxr(Drop(g, DOWN), q.x - (0.03 if abs(u.z) > 0.5 else 0.08), q.x + (0.03 if abs(u.z) > 0.5 else 0.08), DK,
                         DK + 0.004, q.z - (0.08 if abs(u.z) > 0.5 else 0.03), q.z + (0.08 if abs(u.z) > 0.5 else 0.03))
            # Köşegen kenarlarda katlanır kaldırma kulpu
            uu, vv = az_dir(az + 45)
            c = uu * (RIN - 0.10) + V3(0, DK, 0)
            for s in (-1, 1):
                hinge(g, tuple(c + vv * (s * 0.09) + V3(0, 0.008, 0)), tuple(vv), 0.008, 0.04, knuckles=2, lvl=2)
            tube_segs(g, bend([tuple(c + vv * -0.09 + V3(0, 0.010, 0)), tuple(c + vv * -0.09 - uu * 0.07 + V3(0, 0.012, 0)),
                               tuple(c + vv * 0.09 - uu * 0.07 + V3(0, 0.012, 0)), tuple(c + vv * 0.09 + V3(0, 0.010, 0))], 0.02, 2),
                      0.007, cls=PAINT, n=6, lvl=1)
    # Ayaklar: köşelerin altında boru ayak, üstte kelepçe, altta tabla
    for k in range(8):
        x, z = OCT[k]
        c = Vector((x, 0, z)) * 0.955
        cylp(g, tuple(c + V3(0, 0.02, 0)), tuple(c + V3(0, DK - DT, 0)), 0.021, n=10)
        with g.lvl(1):
            cyl(g, tuple(c + V3(0, 0.008, 0)), 0.065, 0.016, 'y', n=14)
            boxr(g, c.x - 0.05, c.x + 0.05, DK - 0.07, DK - DT, c.z - 0.05, c.z + 0.05)
            hexnut(g, tuple(c + V3(0, DK - 0.05, 0) + Vector((x, 0, z)).normalized() * 0.022), tuple(Vector((x, 0, z)).normalized()), 0.014,
                   washer=False, lvl=2)
        rusty(g, tuple(c + V3(0, 0.03, 0)), 0.03, 0.04)
    # Yaprakların altında kaburgalar (kollara dik, açıklıktan kenara; yalnız yandan görünür)
    with g.lvl(1):
        for k in range(8):
            u, v = az_dir(45 * k + 22.5)
            p0, p1 = u * (ROPEN + 0.02), u * (RC * 0.93)
            beam(Drop(g, (0, 1, 0)), tuple(p0 + V3(0, DK - DT - 0.03, 0)), tuple(p1 + V3(0, DK - DT - 0.03, 0)), 0.05, 0.06, bev=0.0)


# ================================================================ boji: iz kolunun dibinde, kancaları açık (FM 4-126 şekil 31 "bogie
# unclamped", Catalog s. 210 resmi fotoğrafı ve ref 02, 06, 08: tekerlekler platform kenarının hemen dışında, denge silindirleri
# dışa ve hafif yukarı uzanır, uçlarında dişli kutusu ve öne katlanmış krank kolu)
ZB, YB = 2.54, 0.53                   # aks
RT, WT = 0.53, 0.254                  # 10.00-22 lastik: yüksüz yarıçap, en (Catalog)
XW = (0.836, 1.116)                   # iç ve dış tekerleğin orta düzlemi (dış lastikler ortadan ortaya 2,232 m, Catalog)
XB, YC, ZC = 0.645, 0.635, 2.44       # eksantrik aks kirişi (krank kolunun öbür ucu)
XC = 0.42                             # denge silindirleri
CA_, CB_ = (0.655, 2.54), (0.90, 4.10)  # silindirin alt ucu (aks kirişinin üstünde mafsallı) ve üst ucu (y, z)
TRAIL_PIN = 4.22                      # silindir uçlarını iz koluna bağlayan pim


def bogie_wheel(g, x, outer):
    """Çift tekerleğin biri: lastik (kapalı kesit), jant halkası, delikli disk; dış tekerlekte göbek, bijonlar ve kapak."""
    s = 1.0 if x > 0 else -1.0
    h = WT / 2
    c = (x, YB, ZB)
    prof = [(0.290, -h * 0.82), (0.335, -h), (0.455, -h * 0.98), (RT - 0.012, -h * 0.80), (RT, -h * 0.55), (RT, h * 0.55),
            (RT - 0.012, h * 0.80), (0.455, h * 0.98), (0.335, h), (0.290, h * 0.82)]
    lathe(g, c, 'x', prof, RUBBER_C, RUBBER, n=40, pat=P_TYRE, wc=(x, YB, ZB, RT), closed=True)
    # Jant halkası (lastik dudaklarının arasında görünen kenar)
    rim = [(0.276, -h * 0.86), (0.302, -h * 0.92), (0.302, -h * 0.80), (0.284, -h * 0.72), (0.284, h * 0.72), (0.302, h * 0.80),
           (0.302, h * 0.92), (0.276, h * 0.86)]
    lathe(g, c, 'x', rim, None, PAINT, n=32, closed=True)
    # Disk: dışa bakan yüzü delikli (5 el deliği), arkada fren kampanası
    xd = x + s * h * 0.30
    holes = [circle(ZB + 0.19 * math.cos(2 * math.pi * k / 5 + 0.3), YB + 0.19 * math.sin(2 * math.pi * k / 5 + 0.3), 0.042, 10)
             for k in range(5)] if outer else []
    plate(Drop(Split(g, 50), (-s, 0, 0)), circle(ZB, YB, 0.280, 32), holes + [circle(ZB, YB, 0.105, 16)], xd - s * 0.010, xd,
          'zy')
    if outer:
        cyl(g, (xd - s * 0.06, YB, ZB), 0.25, 0.09, 'x', D, STEEL, n=28)          # fren kampanası (deliklerden görünür)
        lathe(g, (xd, YB, ZB), 'x', [(0.0, s * 0.075), (0.045, s * 0.075), (0.062, s * 0.058), (0.070, s * 0.030), (0.110, s * 0.012),
                                     (0.112, 0.0), (0.104, -s * 0.004)], None, PAINT, n=20)
        with g.lvl(2):
            for k in range(10):
                a = 2 * math.pi * k / 10
                hexnut(g, (xd + s * 0.004, YB + 0.140 * math.sin(a), ZB + 0.140 * math.cos(a)), (s, 0, 0), 0.026, washer=False,
                       col=D, cls=STEEL)
            cyl(g, (xd + s * 0.079, YB, ZB), 0.028, 0.008, 'x', D, STEEL, n=6)
        oil(g, (xd + s * 0.06, YB, ZB), 0.06)
        rusty(g, (xd, YB - 0.05, ZB), 0.03, 0.12)
    else:
        # İç tekerleğin iç yüzü: kampana ve fren tablası (göbek tarafı)
        xi = x - s * h * 0.55
        cyl(g, (xi - s * 0.03, YB, ZB), 0.24, 0.06, 'x', D, STEEL, n=28)
        cyl(g, (xi - s * 0.065, YB, ZB), 0.255, 0.012, 'x', n=28)


def bogie(g):
    for s in (-1, 1):
        for i, x in enumerate(XW):
            bogie_wheel(g, s * x, i == 1)
        # Aks başı (fren tablasından krank koluna), eksantrik krank kolu
        cylp(g, (s * 0.60, YB, ZB), (s * 0.72, YB, ZB), 0.075, n=18)
        cylp(g, (s * 0.645, YC, ZC), (s * 0.70, YC, ZC), 0.085, n=18)
        crank_pl = [(ZB + 0.08, YB), (ZB, YB + 0.08), (ZC - 0.07, YC + 0.06), (ZC - 0.09, YC - 0.02), (ZB - 0.02, YB - 0.075)]
        prism(Split(g), fillet_poly(crank_pl, 0.05, 3), s * 0.655, s * 0.695, 'zy')
        with g.lvl(2):
            hexnut(g, (s * 0.724, YB, ZB), (s, 0, 0), 0.05, washer=True, col=D, cls=STEEL)
            grease(g, (s * 0.70, YC + 0.085, ZC), (0, 1, 0), 0.009)
        oil(g, (s * 0.68, YC, ZC), 0.08)
    # Eksantrik aks kirişi
    cylp(g, (-0.66, YC, ZC), (0.66, YC, ZC), 0.072, n=20)
    # Çatı: izin iki yanında kancalı yan levhalar (kancalar açık, pimlerin üstünde), A çatı ve tampon
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.122, s * 0.140))
        # kancalar pimlerin içinde, açık (boji çözülmüş): dil pimin 1 cm yanında biter
        side = [(2.18, 0.62), (2.18, 0.30), (2.20, 0.21), (2.262, 0.21), (2.262, 0.30), (2.66, 0.30), (2.66, 0.21), (2.722, 0.21),
                (2.722, 0.30), (2.92, 0.36), (2.92, 0.60), (2.82, 0.70), (2.30, 0.72)]
        plate(Split(g, 50), side, [circle(2.55, 0.52, 0.06, 12)], x0, x1, 'zy')
        with g.lvl(1):
            edge_band(g, [(2.18, 0.56), (2.30, 0.72), (2.80, 0.68), (2.90, 0.56)], s * 0.118, s * 0.144, 0.010)
        # A çatı (kirişten tepedeki tampon yuvasına)
        pa = (s * 0.30, YC + 0.03, ZC + 0.02)
        pt = (s * 0.06, 0.99, 2.46)
        beam(g, pa, pt, 0.06, 0.05, up=(0, 0, 1))
        beam(g, (s * 0.13, 0.70, 2.70), pt, 0.05, 0.045, up=(0, 0, 1))
    box(g, (0, 0.99, 2.46), (0.20, 0.10, 0.12), bev=0.015)
    # Boji tamponu (yolda kaideye dayanır): kauçuk takoz, kaideye bakar
    box(g, (0, 0.99, 2.385), (0.14, 0.08, 0.03), BLACK_C, RUBBER, bev=0.006)
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * 0.085, 0.99, 2.40), (0, 0, -1), 0.016, washer=False)
    # Denge yayı silindirleri: alt uçta çatal ve pim, gövde, boyun bileziği, ince uç borusu, dişli kutusu, öne katlanmış krank kolu
    for s in (-1, 1):
        A = Vector((s * XC, CA_[0], CA_[1]))
        B = Vector((s * XC, CB_[0], CB_[1]))
        d = (B - A).normalized()
        M, L = look(A, B)
        with g.at(M):
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.01), (0.085, -0.01), (0.115, 0.03), (0.128, 0.08), (0.128, L - 0.42), (0.132, L - 0.40),
                                     (0.132, L - 0.34), (0.112, L - 0.32), (0.092, L - 0.30), (0.092, L - 0.10), (0.0, L - 0.10)], n=28)
            with g.lvl(1):
                for t in (0.30, 0.70):
                    torus(g, (0, 0, t), 'z', 0.129, 0.006, n=28, m=5)
            # Dişli kutusu: yuvarlak gövde, kapak, krank kolu (eksen boyunca öne katlanmış, kanat somunlu kilit cıvatası)
            lathe(g, (0, 0, 0), 'z', [(0.0, L - 0.12), (0.150, L - 0.12), (0.158, L - 0.10), (0.158, L + 0.02), (0.140, L + 0.04),
                                     (0.100, L + 0.05), (0.0, L + 0.05)], n=28)
            with g.lvl(2):
                for k in range(8):
                    a = 2 * math.pi * k / 8 + 0.2
                    hexnut(g, (0.125 * math.cos(a), 0.125 * math.sin(a), L + 0.045), (0, 0, 1), 0.014, washer=False)
            cyl(g, (0, 0, L + 0.075), 0.032, 0.05, 'z', D, STEEL, n=12)
            cylp(g, (0, 0, L + 0.09), (0.0, 0.07, L + 0.10), 0.022, D, STEEL, n=10)
            box(g, (0.0, 0.07, L + 0.24), (0.05, 0.03, 0.30), D, STEEL, bev=0.008)
            cylp(g, (0.0, 0.07, L + 0.37), (0.0, 0.17, L + 0.37), 0.016, STEEL_C, STEEL, n=10)
            cylp(g, (0.0, 0.17, L + 0.37), (0.0, 0.26, L + 0.37), 0.024, BLACK_C, BLACK, n=12)
            with g.lvl(1):
                cylp(g, (0.0, 0.0, L + 0.30), (0.0, 0.10, L + 0.30), 0.012, BRIGHT_C, BRIGHT, n=8)
                box(g, (0.0, 0.11, L + 0.30), (0.06, 0.012, 0.03), STEEL_C, STEEL)
        # Alt uç: kirişin üstündeki mafsal yatakları (silindirin iki yanında)
        for sx in (-1, 1):
            cyl(g, (s * XC + sx * 0.150, YC, ZC), 0.092, 0.035, 'x', n=18)
            with g.lvl(2):
                grease(g, (s * XC + sx * 0.150, YC + 0.092, ZC), (0, 1, 0), 0.008)
        WEAR_SRC.append((tuple(B + d * 0.40 + Vector((0, 0.26, 0))), 0.05))
        oil(g, tuple(A), 0.07)
        oil(g, tuple(B + d * 0.05), 0.10)
        # Silindir ucunu izin ucundaki pime bağlayan çubuk (çatallı)
        Q = B - d * 0.05 + Vector((0, -0.12, 0))
        w2, yb2, yt2 = arm_section(0, TRAIL_PIN)
        P = Vector((s * (w2 + 0.035), (yb2 + yt2) / 2, TRAIL_PIN))
        beam(g, tuple(Q), tuple(P), 0.05, 0.022, up=(1, 0, 0))
        with g.lvl(1):
            cyl(g, tuple(P), 0.035, 0.03, 'x', n=14)
            cyl(g, tuple(Q), 0.038, 0.06, 'x', n=14)
    # El freni kolları (her frene bir kol, Catalog) ve dişli dilimleri
    for s in (-1, 1):
        p0 = Vector((s * 0.585, YB + 0.02, ZB - 0.10))
        p1 = Vector((s * 0.585, 1.06, ZB - 0.28))
        cylp(g, tuple(p0), tuple(p1), 0.014, D, STEEL, n=8)
        sphere(g, tuple(p1), 0.024, BLACK_C, BLACK, n=10, m=5)
        with g.lvl(1):
            gear_sector(g, (s * 0.60, YB + 0.02, ZB - 0.10), (1, 0, 0), 0.11, 0.012, math.radians(60), math.radians(140), 10, 0.010,
                        col=D, cls=STEEL, web=0.07)
        WEAR_SRC.append((tuple(p1), 0.05))
    # Elektrik fren kablosu: çatıdan izdeki boş prize (yerleşmede fiş prize takılır, FM 4-126)
    with g.lvl(1):
        u0, v0 = az_dir(0)
        w2, yb2, yt2 = arm_section(0, 3.20)
        sock = Vector((w2 + 0.002, (yb2 + yt2) / 2, 3.20))
        box(g, tuple(sock + Vector((0.025, 0, 0))), (0.05, 0.09, 0.09), bev=0.008)
        cyl(g, tuple(sock + Vector((0.07, 0, 0))), 0.026, 0.04, 'x', D, STEEL, n=12)
        tube(g, [(0.14, 0.62, 2.80), (0.16, 0.50, 2.92), (0.15, 0.36, 3.05), (0.13, 0.29, 3.15), (sock.x + 0.09, sock.y, 3.20)], 0.011,
             RUBBER_C, RUBBER, n=6)


# ================================================================ tapa ayar makinesi M13 (FM 4-126 şekil 15) ayağı ve oturağıyla
FSA, FSR = 117.0, 1.62                # platformun sol arkasında (veri dosyası "on the LEFT"; yeri ve ayağın biçimi tahmin)


def fs_frame():
    """Yerel x: kadranın baktığı yön (arkaya doğru teğet), y yukarı, z dışa (ağız yönü)."""
    u, v = az_dir(FSA)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = v[i], (0, 1, 0)[i], u[i]
    c = u * FSR
    return Tr(c.x, 0.0, c.z) @ M


def fuze_setter(g):
    y0 = DK
    with g.at(fs_frame()):
        # Ayak: taban levhası (cıvatalı; platforma yaslanan alt yüzü yok), boru gövde, üst tabla, dört köşebent
        box(Drop(g, DOWN), (0, y0 + 0.006, 0), (0.34, 0.012, 0.34))
        with g.lvl(2):
            for (px, pz) in ((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)):
                hexnut(g, (px, y0 + 0.012, pz), (0, 1, 0), 0.016, washer=False)
        lathe(g, (0, 0, 0), 'y', [(0.0, y0 + 0.012), (0.085, y0 + 0.012), (0.060, y0 + 0.05), (0.048, y0 + 0.08), (0.048, 0.66),
                                  (0.070, 0.70), (0.0, 0.70)], n=18)
        box(g, (0, 0.708, 0), (0.26, 0.016, 0.32), bev=0.004)
        for sx in (-1, 1):
            prism(Split(g), [(0.047, y0 + 0.012), (0.15, y0 + 0.012), (0.047, 0.66)] if sx > 0 else
                  [(-0.047, y0 + 0.012), (-0.047, 0.66), (-0.15, y0 + 0.012)], -0.006, 0.006, 'xy')
            prism(Split(g), [(sx * 0.047, y0 + 0.012), (sx * 0.15, y0 + 0.012), (sx * 0.047, 0.66)], -0.006, 0.006, 'zy')
        # Gövde (dökme, köşeleri yuvarlak), üst kapak
        box(g, (0, 0.836, 0), (0.22, 0.24, 0.30), bev=0.03)
        with g.lvl(1):
            box(g, (0, 0.958, -0.03), (0.16, 0.008, 0.18), bev=0.004)
            with g.lvl(2):
                for (px, pz) in ((-0.07, -0.11), (0.07, -0.11), (-0.07, 0.05), (0.07, 0.05)):
                    hexnut(g, (px, 0.962, pz), (0, 1, 0), 0.012, washer=False)
        # Tapa göstergesi: yuvarlak kadran gövdesi, çerçeve vidaları, "X" kapağı, altta küçük kutu
        cyl(g, (0.14, 0.85, -0.04), 0.105, 0.06, 'x', n=28, bev=0.014)
        gauge(g, (0.171, 0.85, -0.04), (1, 0, 0), (0, 1, 0), 0.080, None, PAINT, needle=2.2, lvl=0)
        with g.lvl(2):
            for k in range(8):
                a = 2 * math.pi * k / 8 + 0.2
                hexnut(g, (0.170, 0.85 + 0.096 * math.sin(a), -0.04 + 0.096 * math.cos(a)), (1, 0, 0), 0.010, washer=False)
        box(g, (0.14, 0.952, -0.105), (0.045, 0.02, 0.05), bev=0.005)
        box(g, (0.14, 0.765, -0.125), (0.05, 0.05, 0.06), bev=0.006)
        # Ayar el çarkı (göstergenin altında, önde)
        cylp(g, (0.11, 0.745, 0.085), (0.15, 0.745, 0.085), 0.018, D, STEEL, n=10)
        hwheel(g, (0.155, 0.745, 0.085), (1, 0, 0), 0.068, spokes=4, dished=0.012, grip=0.035, n=24)
        HW.append((tuple(g.world((0.167, 0.745, 0.085))), tuple(g.wdir((1, 0, 0))), 0.068, 0.068 * 0.09))
        WEAR_SRC.append((tuple(g.world((0.17, 0.745, 0.085 + 0.068))), 0.03))
        # Ayar başlığı: eğik silindir, ağzı dışa ve yukarı (fişek tapası aşağı bakarak sokulur), ağız hunisi
        B0, B1 = Vector((0, 0.86, 0.04)), Vector((0, 1.02, 0.23))
        cylp(g, tuple(B0), tuple(B1), 0.072, n=22, bev=0.008)
        M, L = look(B1, B1 + (B1 - B0).normalized())
        with g.at(M):
            lathe(g, (0, 0, 0), 'z', [(0.060, -0.05), (0.072, -0.01), (0.090, 0.03), (0.084, 0.034), (0.066, 0.002), (0.052, -0.03),
                                      (0.0, -0.03)], n=22)
        with g.lvl(1):
            torus(g, tuple((B0 + B1) / 2), tuple((B1 - B0).normalized()), 0.073, 0.006, n=22, m=5)
        # Bırakma kolu (1 numara sağ eliyle), ayar krankı (3 numara)
        with g.lvl(1):
            lever(g, (0.078, 0.95, 0.14), (0.085, 1.07, 0.07), 0.009, knob=0.016)
        crank(g, (-0.11, 0.83, 0.0), (-1, 0, 0), 0.09)
        WEAR_SRC.append((tuple(g.world((-0.20, 0.83, 0.0))), 0.04))
        # Bağlantı kutusu (gövdede, dışa bakar) ve kablo ağzı
        box(g, (0, 0.56, 0.08), (0.10, 0.12, 0.06), bev=0.008)
        with g.lvl(1):
            cyl(g, (0, 0.488, 0.08), 0.016, 0.024, 'y', D, STEEL, n=10)
        # 5 numaranın oturağı: gövdeden kol, dik direk, ayak, delikli çanak (kadrana bakar)
        tube_segs(g, [(0.045, 0.52, 0.0), (0.33, 0.52, 0.0)], 0.022, None, PAINT, n=10)
        cylp(g, (0.34, y0 + 0.01, 0.0), (0.34, 0.84, 0.0), 0.024, n=12)
        cyl(g, (0.34, y0 + 0.006, 0.0), 0.06, 0.012, 'y', n=14)
        with g.lvl(1):
            cyl(g, (0.34, 0.52, 0.0), 0.034, 0.06, 'y', n=12)
            cylp(g, (0.34, 0.52, 0.0), (0.34, 0.52, 0.09), 0.009, STEEL_C, STEEL, n=8)
        pan_seat(g, (0.36, 0.856, 0.0), yaw=math.pi / 2, w=0.30, d=0.27)
        WEAR_SRC.append((tuple(g.world((0.36, 0.89, 0.0))), 0.16))


def fs_world(p):
    return fs_frame() @ Vector(p)


# ================================================================ kablolar, hazır mermi, boş kovanlar
def plug(g, az):
    """Kaide prizine takılı kablo fişi: gövde, tırtıllı bilezik; kablonun çıktığı noktayı döndürür."""
    u, v = az_dir(az)
    rr = ped_r(0.26)
    p0, p1 = u * (rr + 0.12) + V3(0, 0.26, 0), u * (rr + 0.21) + V3(0, 0.26, 0)
    cylp(g, tuple(p0), tuple(p1), 0.036, D, STEEL, n=14)
    cylp(g, tuple(p0), tuple(p0 + u * 0.03), 0.046, D, STEEL, n=16, pat=P_KNURL)
    cylp(g, tuple(p1), tuple(p1 + u * 0.03), 0.026, RUBBER_C, RUBBER, n=10, r2=0.018)
    return p1 + u * 0.03


def cables(g):
    rnd2 = random.Random(9091)
    # Yöneltme (veri) kablosu: kaide prizinden yere iner, platformun altından çıkıp çukurun kenarına uzanır
    e = plug(g, 52.0)
    u, v = az_dir(53.0)
    pts = [e, u * 1.02 + V3(0, 0.20, 0), u * 1.10 + V3(0, 0.07, 0), u * 1.22 + V3(0, 0.018, 0)]
    r = 1.6
    while r < 5.9:
        az = 53.0 + (r - 1.2) * 1.8 + rnd2.uniform(-1.2, 1.2)
        uu, vv = az_dir(az)
        pts.append(uu * r + vv * (0.04 * math.sin(r * 1.7)) + V3(0, 0.018, 0))
        r += 0.55
    uu, vv = az_dir(62.0)
    pts += [uu * 6.05 + V3(0, 0.012, 0), uu * 6.20 + V3(0, -0.03, 0)]
    tube(g, [tuple(p) for p in pts], 0.017, RUBBER_C, RUBBER, n=7)
    with g.lvl(2):
        for k in range(5, len(pts) - 2, 2):
            p = pts[k]
            d = (pts[k + 1] - pts[k - 1]).normalized()
            torus(g, (p.x, 0.0, p.z), tuple(d), 0.028, 0.004, STEEL_C, STEEL, n=10, m=5, a0=0.0, a1=math.pi)
    # Tapa ayar makinesinin kablosu: priz → yere → platformun altından dışarı → kenarın üstünden → makinenin bağlantı kutusuna
    e = plug(g, 118.0)
    pts = [e]
    for (az, rr, yy) in ((118.3, 1.02, 0.20), (118.5, 1.10, 0.07), (118.6, 1.22, 0.018), (118.8, 1.70, 0.018), (119.0, 2.05, 0.02),
                         (119.1, 2.11, 0.12), (119.0, 2.06, 0.30)):
        uu, vv = az_dir(az)
        pts.append(uu * rr + V3(0, yy, 0))
    uu, vv = az_dir(118.9)
    edge = uu * 2.005
    pts += [edge + V3(0, 0.418, 0), uu * 1.92 + V3(0, 0.413, 0)]
    pts += [fs_world((0.0, 0.413, 0.24)), fs_world((0.0, 0.43, 0.13)), fs_world((0.0, 0.476, 0.08))]
    tube(g, [tuple(p) for p in pts], 0.012, RUBBER_C, RUBBER, n=6)


def ammo(g):
    # Hazır fişekler: iki takoz üstünde dört M71, dipleri topa dönük (5 ve 1 numaralar buradan alır)
    u, v = az_dir(134.0)
    for rr in (2.66, 3.06):
        c = u * rr
        beam(g, tuple(c - v * 0.40 + V3(0, 0.03, 0)), tuple(c + v * 0.40 + V3(0, 0.03, 0)), 0.10, 0.06, WOOD_C, WOOD)
    d = Vector((u.x, -0.0078, u.z)).normalized()
    for k, off in enumerate((-0.24, -0.08, 0.08, 0.24)):
        p = u * 2.58 + v * off + V3(0, 0.1244, 0)
        round90(g, tuple(p), tuple(d), n=14, lvl=0 if k in (1, 2) else 1)
    # Fiber kaplar (siyah, uçları kapaklı, ortada bez bant): ikisi yerde, biri üstlerinde
    u, v = az_dir(106.0)
    for (rr, yy, tw) in ((3.00, 0.09, 0.03), (3.19, 0.09, -0.04), (3.095, 0.243, 0.06)):
        c = u * rr + V3(0, yy, 0)
        dv = (v * math.cos(tw) + u * math.sin(tw)).normalized()
        M, _ = look(c - dv * 0.52, c + dv * 0.52)
        with g.at(M):
            cyl(g, (0, 0, 0.52), 0.085, 0.96, 'z', FIBRE, PAINT, n=18)
            for zz in (0.02, 1.02):
                cyl(g, (0, 0, zz), 0.090, 0.04, 'z', FIBRE, PAINT, n=18, bev=0.006)
            with g.lvl(1):
                for zz in (0.33, 0.71):
                    cyl(g, (0, 0, zz), 0.0865, 0.04, 'z', 0x8E7E5C, CANVAS, n=18, caps=False)
    # Boş kovanlar: platformda kamanın arkasında ve arkada yerde
    for (az, rr, yy) in ((172.0, 1.30, DK), (205.0, 1.55, DK), (236.0, 1.32, DK), (196.0, 2.42, 0.0), (221.0, 2.64, 0.0)):
        uu, vv = az_dir(az)
        p = uu * rr
        case90(g, Tr(p.x, yy + 0.069, p.z) @ Ry(rnd.uniform(0, 2 * math.pi)) @ Rx(0.017) @ Tr(0, 0, -0.30), lvl=0, n=14)


# ================================================================ dönen kısım (yaw): taban halkası, kızaklar, kafes duvarlar, ön kuşak
WX0, WX1 = 0.30, 0.40                 # kafes duvarın iç ve dış yüzü (flanşlar)
WEB0, WEB1 = 0.335, 0.365             # duvarın gövde levhası
WALL = ([(0.50, 0.68), (0.50, 0.86), (0.40, 1.05), (0.05, 1.25), (-0.22, 1.47)] + [phi_pt(0.17, 160 - 14 * k) for k in range(11)]
        + [(-0.62, 1.38), (-0.72, 0.90), (-0.72, 0.68)])
_B = [(0.42, 0.80), (-0.17, 0.80), (-0.42, 0.80), (-0.62, 0.80)]          # kafesin alt düğümleri (z, y)
_T = [(0.22, 1.078), (-0.18, 1.33), (-0.57, 1.27)]                         # üst düğümler
HOLES = [fillet_poly(offset_loop(h, -0.035), 0.03, 3) for h in
         ([_B[0], _T[0], _B[1]], [_B[1], _T[0], _T[1]], [_B[1], _T[1], _B[2]], [_B[2], _T[1], _T[2]], [_B[2], _T[2], _B[3]])]
PIN_Z, PIN_Y = phi_pt(0.735, 252)     # yükseliş pinyonları: dişli yayların altında, muylunun önünde (B1 düğümünde)
AX_R = (0.906, 0.0, 0.423)            # arka el çarkının ekseni (sol; sağda x ters): ref 07'de yandan neredeyse tam daire
AX_F = (0.643, 0.0, 0.766)            # ön el çarkı öne dönük (ref 07'de yandan ince elips)


def wall(g, s):
    xa, xb = sorted((s * WX0, s * WX1))
    wa, wb = sorted((s * WEB0, s * WEB1))
    # Gövde levhası (beş üçgen boşluk) ve flanşlar (dış kenar boyunca ve boşlukların çevresinde, duvarın tam eninde)
    plate(Split(g, 50), WALL, HOLES, wa, wb, 'zy')
    edge_band(g, WALL, xa, xb, 0.016, lvl=0)
    for h in HOLES:
        edge_band(g, h + [h[0]], xa, xb, 0.012, lvl=1)
    # Muylu yatağı: duvarın tepesinde döküm göbek (dışa taşar), kapak ve dört cıvata, gres nipeli
    cyl(g, (s * 0.37, TY, TZ), 0.14, 0.14, 'x', n=28)
    cyl(g, (s * 0.45, TY, TZ), 0.115, 0.02, 'x', n=24)
    with g.lvl(2):
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            hexnut(g, (s * 0.46, TY + 0.088 * math.sin(a), TZ + 0.088 * math.cos(a)), (s, 0, 0), 0.02, washer=False)
        grease(g, (s * 0.37, TY + 0.14, TZ), (0, 1, 0), 0.010)
    oil(g, (s * 0.45, TY, TZ), 0.13)
    rusty(g, (s * 0.40, 0.70, -0.70), 0.03, 0.06)


def carriage(g):
    # Taban halkası (kaidenin üstünde döner), dışta toz eteği; duvarların altında kızaklar; alt yüzler görünmez
    lathe(Drop(g, DOWN), (0, 0, 0), 'y', [(0.40, 0.60), (0.62, 0.60), (0.62, 0.662), (0.605, 0.68), (0.40, 0.68)], n=56, closed=True)
    lathe(g, (0, 0, 0), 'y', [(0.645, 0.53), (0.665, 0.53), (0.665, 0.60), (0.62, 0.608), (0.62, 0.598), (0.645, 0.59)], n=56,
          closed=True)
    with g.lvl(2):
        for k in range(24):
            a = 0.07 + 2 * math.pi * k / 24
            px, pz = 0.51 * math.sin(a), 0.51 * math.cos(a)
            if 0.25 < abs(px) < 0.47:
                continue                                    # kızakların altında kalanlar
            hexnut(g, (px, 0.68, pz), (0, 1, 0), 0.022, washer=False)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.26, s * 0.46))
        boxr(Drop(g, DOWN), x0, x1, 0.605, 0.70, -0.74, 0.52, bev=0.015)
        with g.lvl(2):
            for xx in (0.275, 0.43):
                bolt_line(g, (s * xx, 0.70, -0.68), (s * xx, 0.70, 0.46), 8, (0, 1, 0), 0.018)
        wall(g, s)
    # Ön kuşak (duvarlar arası; önü duvarların ön kenarına koşut, denge silindirinin çanı önüne cıvatalı)
    prism(g, fillet_poly([(0.40, 0.68), (0.52, 0.68), (0.52, 0.92), (0.48, 1.00), (0.40, 1.00)], 0.02, 2), -0.30, 0.30, 'zy')
    rusty(g, (0.0, 0.70, 0.52), 0.05, 0.10)
    # Kundağın künyesi (sol kızağın dış yüzünde)
    tag1(g, (0.4605, 0.655, -0.50), (1, 0, 0), (0, 1, 0), 0.12, 0.05, lvl=1)


def equilibrator(g):
    # Yaylı denge silindiri (Catalog s. 211 "spring equilibrator, lower left front"; biçim ref 07): arkada ön kuşağa cıvatalı kare
    # flanş, düz gövde, önde büyük flanş ve cıvatalı kapak; altında köşebent taşıyıcı ve dışta çapraz destek. Beşiğe bağı içte
    # (görünmez). Dönem fotoğrafındaki (ref 08) üst boru müze topunda yok: konmadı.
    ex, ey = 0.24, 0.87
    plate(g, rrect(ex - 0.15, ey - 0.15, ex + 0.18, ey + 0.15, 0.03, 2), [], 0.52, 0.545, 'xy')
    with g.lvl(2):
        for (dx, dy) in ((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12), (0.0, 0.13), (0.0, -0.13)):
            hexnut(g, (ex + dx, ey + dy, 0.545), (0, 0, 1), 0.016, washer=False)
    lathe(g, (ex, ey, 0.0), 'z', [(0.15, 0.545), (0.15, 1.04)], n=32)
    lathe(g, (ex, ey, 0.0), 'z', [(0.149, 1.035), (0.185, 1.035), (0.185, 1.068), (0.165, 1.072), (0.165, 1.085), (0.14, 1.108),
                                  (0.085, 1.122), (0.0, 1.126)], n=32)
    with g.lvl(2):
        bolt_ring(g, (ex, ey, 1.068), 'z', 0.175, 12, 0.011, a0=0.13)
        cyl(g, (ex, ey, 1.129), 0.024, 0.008, 'z', D, STEEL, n=6)
        cyl(g, (ex, ey + 0.152, 0.62), 0.016, 0.012, 'y', D, STEEL, n=6)
    # Taşıyıcı köşebent (gövdenin altında, kare flanştan ön flanşa) ve dışta çapraz destek levhası
    boxr(g, ex - 0.09, ex + 0.17, ey - 0.165, ey - 0.15, 0.545, 1.035)
    boxr(g, ex + 0.155, ex + 0.17, ey - 0.165, ey - 0.08, 0.545, 1.035)
    beam(g, (ex + 0.168, ey + 0.12, 0.555), (ex + 0.168, ey - 0.10, 0.86), 0.05, 0.012, up=(1, 0, 0))
    oil(g, (ex, ey - 0.15, 0.60), 0.08)
    rusty(g, (ex + 0.17, ey - 0.165, 1.0), 0.03, 0.08)


def ind_window(g, c, s, rc):
    """Gösterge-ayarlayıcının ön penceresi (ref 07, 09): kalın yuvarlak köşeli çerçeve, çevresinde on altı küçük vida, içinde kara
    zemin ve iki kadran (altta büyük, üstte küçük; ref 07'de alttaki göbek görünüyor; cam yok: pişirmede opak). c ön yüzün ortası
    (+z'ye bakar)."""
    with g.at(basis(c, (0, 0, 1), (0, 1, 0))):
        plate(g, rrect(-0.085, -0.155, 0.085, 0.155, rc + 0.02, 3), [rrect(-0.062, -0.132, 0.062, 0.132, rc, 3)], 0.0, 0.018, 'xy')
        box(g, (0, 0, 0.001), (0.126, 0.266, 0.002), 0x1C1E20, BLACK)
        gauge(g, (0, -0.045, 0.006), (0, 0, 1), (0, 1, 0), 0.055, D, STEEL, needle=1.3 if s > 0 else 2.2, lvl=0, depth=0.004)
        gauge(g, (0, 0.078, 0.006), (0, 0, 1), (0, 1, 0), 0.042, D, STEEL, needle=4.1 if s > 0 else 0.6, lvl=0, depth=0.004)
        # vidalar çerçevenin orta çizgisinde eşit aralıkla
        path = rrect(-0.0735, -0.1435, 0.0735, 0.1435, rc + 0.0115, 8)
        L = [0.0]
        for i in range(len(path)):
            a, b = path[i], path[(i + 1) % len(path)]
            L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        with g.lvl(2):
            for k in range(16):
                t = L[-1] * (k + 0.5) / 16
                i = max(j for j in range(len(path)) if L[j] <= t)
                a, b = path[i], path[(i + 1) % len(path)]
                u = (t - L[i]) / max(L[i + 1] - L[i], 1e-9)
                rivet(g, (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 0.018), (0, 0, 1), 0.0055, lvl=2)


def station(g, s):
    """Sol (s = 1): yan doğrultma yeri (7 numara); sağ (s = -1): yükseliş yeri (2 numara). Dişli kutusu yatay boru (ref 07, 09)."""
    xg = s * 0.50
    xa, xb = sorted((s * 0.40, s * 0.44))
    # Taşıyıcı döküm dirsek (duvarın dış yüzünde, dişli kutusunu taşır)
    br = fillet_poly([(0.12, 1.47), (0.12, 1.15), (0.20, 1.06), (0.48, 0.92), (0.50, 0.95), (0.50, 1.05), (0.72, 1.40), (0.72, 1.47)],
                     0.03, 2)
    prism(Split(g), br, xa, xb, 'zy')
    with g.lvl(2):
        for (zz, yy) in ((0.24, 1.08), (0.40, 1.00), (0.20, 1.20), (0.62, 1.40)):
            hexnut(g, (s * 0.44, yy, zz), (s, 0, 0), 0.018, washer=False)
    # Dişli kutusu: yatay boru, iki flanşlı ek yeri, uçlarda kapak
    lathe(g, (xg, 1.50, 0.0), 'z', [(0.0, 0.162), (0.05, 0.162), (0.07, 0.170), (0.075, 0.185), (0.075, 0.725), (0.07, 0.738),
                                    (0.05, 0.746), (0.0, 0.746)], n=22)
    for zz in (0.25, 0.53):
        lathe(g, (xg, 1.50, 0.0), 'z', [(0.074, zz - 0.012), (0.087, zz - 0.012), (0.087, zz + 0.012), (0.074, zz + 0.012)], n=22,
              closed=True)
        with g.lvl(2):
            bolt_ring(g, (xg, 1.50, zz + 0.012), 'z', 0.081, 6, 0.010, a0=0.3)
    with g.lvl(1):
        grease(g, (xg, 1.575, 0.42), (0, 1, 0), 0.009)
    oil(g, (xg, 1.43, 0.45), 0.09)
    # İki el çarkı (milleri kutudan eğik çıkar), tutamaklı; jantları elle parlamış (boya kancası)
    zr, zf = (0.33, 0.66) if s > 0 else (0.26, 0.56)
    for (zc, ax, yc, ga) in ((zr, AX_R, 1.49 if s > 0 else 1.47, -0.7), (zf, AX_F, 1.50 if s > 0 else 1.52, 2.4)):
        a = Vector((s * ax[0], ax[1], ax[2]))
        p0 = Vector((xg, yc, zc))
        hub = p0 + a * 0.15
        cyl(g, tuple(p0 + a * 0.085), 0.036, 0.03, tuple(a), n=14)
        cylp(g, tuple(p0 + a * 0.07), tuple(hub), 0.017, D, STEEL, n=10)
        hwheel(g, tuple(hub), tuple(a), 0.13, spokes=4, dished=0.022, grip=0.065, grip_a=ga, n=30)
        HW.append((tuple(hub + a * 0.022), tuple(a), 0.13, 0.13 * 0.09))
        oil(g, tuple(p0 + a * 0.085), 0.05)
    if s > 0:
        # Yan doğrultma tahrik sütunu (dişli kutusundan halkadaki pinyona), ayak flanşı
        cylp(g, (0.505, 0.74, 0.22), (0.505, 1.43, 0.22), 0.062, n=18)
        lathe(g, (0.505, 0.0, 0.22), 'y', [(0.0, 0.70), (0.10, 0.70), (0.10, 0.735), (0.075, 0.76), (0.062, 0.79), (0.0, 0.79)], n=20)
        lathe(g, (0.505, 0.0, 0.22), 'y', [(0.062, 1.35), (0.082, 1.37), (0.082, 1.43), (0.0, 1.43)], n=20)
        with g.lvl(2):
            bolt_ring(g, (0.505, 0.735, 0.22), 'y', 0.085, 6, 0.012)
        rusty(g, (0.505, 0.74, 0.22 + 0.10), 0.03, 0.05)
        # Gösterge-ayarlayıcı (ref 07): dış üst kenarı büyük yarıçaplı kutu, ön yüzünde uzun yuvarlak köşeli pencere, dış yüzünde
        # mandallı sürgülü kapak, arkasında biraz taşan künyeli küçük kutu
        box(g, (0.47, 1.62, 0.49), (0.08, 0.10, 0.14), bev=0.015)
        sec = [(0.37, 1.66), (0.57, 1.66)] + [(0.51 + 0.06 * math.cos(t), 1.96 + 0.06 * math.sin(t))
                                              for t in (math.pi / 2 * k / 6 for k in range(7))] + [(0.37, 2.02)]
        prism(g, sec, 0.38, 0.60, 'xy', bev=0.008)
        ind_window(g, (0.47, 1.84, 0.60), 1, 0.035)
        with g.lvl(1):
            box(g, (0.5725, 1.83, 0.49), (0.005, 0.20, 0.15))
            for yy in (1.722, 1.938):
                box(g, (0.573, yy, 0.49), (0.008, 0.014, 0.17))
            box(g, (0.5770, 1.905, 0.545), (0.004, 0.032, 0.036))
            lever(g, (0.580, 1.905, 0.545), (0.580, 1.852, 0.522), 0.005, knob=0.009, col=None, cls=PAINT, knob_col=None)
        with g.lvl(2):
            hexnut(g, (0.579, 1.905, 0.545), (1, 0, 0), 0.008, washer=False)
        WEAR_SRC.append(((0.58, 1.88, 0.535), 0.025))
        box(g, (0.49, 1.79, 0.29), (0.18, 0.26, 0.18), bev=0.012)
        tag1(g, (0.5805, 1.80, 0.29), (1, 0, 0), (0, 1, 0), 0.055, 0.04, lvl=1)
        with g.lvl(2):
            for (yy, zz) in ((1.69, 0.36), (1.75, 0.36), (1.84, 0.36), (1.895, 0.36), (1.898, 0.30), (1.898, 0.225)):
                rivet(g, (0.58, yy, zz), (1, 0, 0), 0.005, lvl=2)
        # M28 dürbün yatağı (iki müze topunda da dürbünsüz: ref 05, 07; biçim FM 4-126 şek. 35): kutunun iç-ön köşesinde dik döküm,
        # içe bakan üç sıkma ve ayar vidası, altta boş dürbün yuvası, iç yanda ayar silindiri ve yükseliş düğmesi. M24 dirsekli
        # dürbünü takılmadı: kendi sandığında taşınır; şek. 35'teki yüksekliğinde göz merceği pencerenin önünden geçerdi
        boxr(g, 0.333, 0.383, 1.84, 2.03, 0.56, 0.68, bev=0.012)
        for yy in (2.005, 1.957, 1.909):
            cylp(g, (0.336, yy, 0.645), (0.314, yy, 0.645), 0.013, n=12)
            with g.lvl(1):
                knob(g, (0.314, yy, 0.645), (-1, 0, 0), 0.011, 0.012)
        cylp(g, (0.336, 1.862, 0.64), (0.31, 1.862, 0.64), 0.02, n=14)
        cyl(g, (0.358, 1.862, 0.684), 0.021, 0.012, 'z', n=16)
        with g.lvl(1):
            cyl(g, (0.358, 1.862, 0.6905), 0.014, 0.002, 'z', 0x1C1E20, BLACK, n=14)
            knob(g, (0.352, 1.84, 0.62), (0, -1, 0), 0.016, 0.014)
        # Pinyon milinin yatak kapağı (sol pinyon ara milden döner)
        cyl(g, (0.4125, PIN_Y, PIN_Z), 0.04, 0.025, 'x', n=16)
        with g.lvl(2):
            hexnut(g, (0.425, PIN_Y, PIN_Z), (1, 0, 0), 0.02, washer=False)
    else:
        # Yükseliş gösterge-ayarlayıcısı (ref 04, 09): kutu, ön yüzünde uzun yuvarlak pencere, dış yüzünde kapak, üstünde menteşeli
        # kapak
        box(g, (-0.47, 1.60, 0.48), (0.08, 0.08, 0.14), bev=0.015)
        box(g, (-0.48, 1.81, 0.48), (0.20, 0.34, 0.24), bev=0.015)
        ind_window(g, (-0.48, 1.81, 0.60), -1, 0.06)
        with g.lvl(1):
            box(g, (-0.5825, 1.81, 0.47), (0.005, 0.20, 0.16))
            box(g, (-0.48, 1.985, 0.48), (0.12, 0.01, 0.16))
            hinge(g, (-0.48, 1.99, 0.40), (1, 0, 0), 0.008, 0.10, knuckles=3, lvl=2)
            tag1(g, (-0.5855, 1.675, 0.48), (-1, 0, 0), (0, 1, 0), 0.07, 0.03, lvl=1)
        WEAR_SRC.append(((-0.59, 1.81, 0.47), 0.03))
        # Yükseliş pinyon kutusu (duvarın dış yüzünde) ve dişli kutusundan inen eğik mil gövdesi (iki mafsal)
        box(g, (-0.455, 0.84, PIN_Z - 0.01), (0.11, 0.17, 0.17), bev=0.02)
        with g.lvl(2):
            for (dy, dz) in ((-0.06, -0.06), (0.06, -0.06), (-0.06, 0.06), (0.06, 0.06)):
                hexnut(g, (-0.51, 0.84 + dy, PIN_Z - 0.01 + dz), (-1, 0, 0), 0.014, washer=False)
        A_, B_ = Vector((-0.47, 1.44, 0.24)), Vector((-0.47, 0.925, -0.13))
        cylp(g, tuple(A_), tuple(B_), 0.036, n=16)
        for P_ in (A_, B_):
            sphere(g, tuple(P_), 0.045, n=14, m=7)
        with g.lvl(1):
            for t in (0.3, 0.7):
                cyl(g, tuple(A_.lerp(B_, t)), 0.043, 0.02, tuple((B_ - A_).normalized()), n=16)
        oil(g, tuple(B_), 0.07)


def pinions(g):
    # Yükseliş pinyonları (iki yay, ara mil): duvarların arasında, beşiğin altında
    for s in (-1, 1):
        gear_ring(g, (s * 0.27, PIN_Y, PIN_Z), (1, 0, 0), 0.062, 0.03, 12, 0.014, col=D, cls=STEEL, inner=0.022, lvl=1)
        cyl(g, (s * 0.295, PIN_Y, PIN_Z), 0.045, 0.01, 'x', n=16, lvl=1)
    cylp(g, (-0.30, PIN_Y, PIN_Z), (0.30, PIN_Y, PIN_Z), 0.024, D, STEEL, n=12, lvl=1)
    g.oil.append(((0.27, PIN_Y, PIN_Z), 0.08))
    g.oil.append(((-0.27, PIN_Y, PIN_Z), 0.08))


def seats(g):
    # 7 (sol) ve 2 (sağ) numaraların oturağı: kızaktan kol, dik direk (T kilitli kelepçe), öne uzanan kol, delikli çanak (ref 07)
    for s in (1, -1):
        root, foot = V3(s * 0.46, 0.645, 0.30), V3(s * 0.95, 0.645, 0.61)
        beam(g, tuple(root), tuple(foot), 0.055, 0.045, up=(0, 1, 0))
        cylp(g, tuple(foot + V3(0, -0.035, 0)), tuple(foot + V3(0, 0.33, 0)), 0.024, n=12)
        cyl(g, tuple(foot), 0.042, 0.07, 'y', n=14)
        with g.lvl(1):
            cylp(g, tuple(foot + V3(0, 0, 0.04)), tuple(foot + V3(0, 0, 0.10)), 0.008, STEEL_C, STEEL, n=8)
            cylp(g, tuple(foot + V3(-0.04, 0, 0.10)), tuple(foot + V3(0.04, 0, 0.10)), 0.009, BLACK_C, BLACK, n=8)
        top = foot + V3(0, 0.33, 0)
        beam(g, tuple(top), (s * 0.95, 0.975, 0.78), 0.05, 0.022, up=(0, 1, 0))
        cylp(g, (s * 0.95, 0.97, 0.78), (s * 0.95, 1.012, 0.78), 0.02, n=10)
        pan_seat(g, (s * 0.95, 1.02, 0.78), yaw=-s * math.pi / 2, w=0.34, d=0.30, lip=0.03)
        WEAR_SRC.append(((s * 0.95, 1.05, 0.78), 0.17))
        WEAR_SRC.append((tuple(foot + V3(0, 0, 0.10)), 0.03))


def wiring(g):
    # Sol duvarda yuvarlak bağlantı kutusu (altı cıvatalı kapak, üstte rakor, altta fiş): sarmal kılıflı kablo muylu göbeğine, alttan
    # sert boru kızağa (ref 07)
    cyl(g, (0.4275, 0.94, 0.03), 0.065, 0.055, 'x', n=24)
    with g.lvl(2):
        bolt_ring(g, (0.455, 0.94, 0.03), (1, 0, 0), 0.052, 6, 0.010, a0=0.5)
    cylp(g, (0.43, 1.0, 0.03), (0.43, 1.035, 0.03), 0.016, D, STEEL, n=10)
    cylp(g, (0.43, 0.88, 0.03), (0.43, 0.855, 0.03), 0.02, D, STEEL, n=10)
    tube(g, [(0.43, 1.03, 0.03), (0.434, 1.10, 0.02), (0.44, 1.20, -0.04), (0.446, 1.30, -0.14), (0.45, 1.36, -0.24),
             (0.452, 1.40, -0.31)], 0.012, BLACK_C, BLACK, n=8, pat=P_THREAD)
    cylp(g, (0.452, 1.40, -0.31), (0.44, 1.40, -0.31), 0.016, D, STEEL, n=10)
    tube_segs(g, [(0.43, 0.86, 0.03), (0.43, 0.76, 0.04), (0.43, 0.70, 0.06)], 0.010, D, STEEL, n=8, lvl=1)
    # Sağda topun bağlantı kutusu: alttan kızağa, önden göstergenin altına çıkan borular
    cyl(g, (-0.435, 0.84, 0.33), 0.085, 0.07, 'x', n=24)
    with g.lvl(2):
        bolt_ring(g, (-0.47, 0.84, 0.33), (-1, 0, 0), 0.068, 6, 0.010, a0=0.4)
    tube_segs(g, [(-0.43, 0.755, 0.33), (-0.43, 0.72, 0.33), (-0.43, 0.70, 0.36)], 0.011, D, STEEL, n=8, lvl=1)
    tube_segs(g, [(-0.455, 0.92, 0.36), (-0.462, 1.00, 0.45), (-0.47, 1.10, 0.62), (-0.47, 1.30, 0.80), (-0.47, 1.58, 0.80),
                  (-0.47, 1.63, 0.70), (-0.47, 1.645, 0.585)], 0.012, D, STEEL, n=8)
    # Huni biçimli yuva (sol arkada, kızaktan çıkan kolun ucunda; ref 07; işlevi belirsiz)
    cx_, cz_ = 0.56, -0.30
    beam(g, (0.45, 0.695, cz_), (cx_ + 0.03, 0.695, cz_), 0.05, 0.03, up=(0, 1, 0))
    cylp(g, (cx_, 0.70, cz_), (cx_, 0.785, cz_), 0.026, n=12)
    lathe(g, (cx_, 0.0, cz_), 'y', [(0.026, 0.78), (0.05, 0.79), (0.095, 0.825), (0.118, 0.842), (0.122, 0.848), (0.122, 0.856),
                                    (0.0, 0.856)], n=24)
    with g.lvl(2):
        cyl(g, (cx_, 0.859, cz_), 0.012, 0.006, 'y', D, STEEL, n=6)
    rusty(g, (cx_, 0.84, cz_ + 0.12), 0.03, 0.05)


# ================================================================ beşik (pitch), muyluya göre: x yan, y (h) yukarı, z (s) namlu yönü
GUARD = fillet_poly([(-0.40, 0.02), (-0.1386, 0.0195)] + [(0.14 * math.cos(math.radians(a)), 0.14 * math.sin(math.radians(a)))
                                                          for a in range(186, 355, 14)]
                    + [(0.1386, 0.0195), (0.36, 0.02), (0.36, 0.60), (-0.40, 0.60)], 0.05, 2)
RH = [(-0.20, 0.53), (1.10, 0.53), (0.98, 0.70), (-0.20, 0.70)]   # doldurucu gövdesinin yan görünüşü (s, h): eğik ön


def cradle(g):
    # Arka kama koruması: iki yan levha (muylunun çevresinde aşağı uzanır), önde altta bağ levhası (geri tepen kısım üstünden geçer)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.20, s * 0.24))
        plate(Split(g, 50), GUARD, [], x0, x1, 'zy')
        cyl(g, (s * 0.27, 0.0, 0.0), 0.10, 0.06, 'x', n=28)                        # muylu göbeği (yatağın iç yüzüne dayanır)
        cyl(g, (s * 0.4675, 0.0, 0.0), 0.05, 0.015, 'x', D, STEEL, n=18)            # muylu ucu (yatak kapağının dışında)
        with g.lvl(2):
            grease(g, (s * 0.475, 0.0, 0.0), (s, 0, 0), 0.010)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                hexnut(g, (s * 0.475, 0.032 * math.sin(a), 0.032 * math.cos(a)), (s, 0, 0), 0.010, washer=False)
        # yan levhanın arka ve üst kenarında kalın yuvarlak döküm kenarı (ref 06); iç yüzü kama halkasının cıvatalarından 6 mm açık
        tube(g, [(s * 0.222, 0.075, -0.40), (s * 0.222, 0.55, -0.40), (s * 0.222, 0.5875, -0.3875), (s * 0.222, 0.60, -0.35),
                 (s * 0.222, 0.60, 0.31)], 0.024, None, PAINT, n=12)
    box(g, (0.0, 0.04, 0.24), (0.48, 0.03, 0.24))
    # Gövde (namlu kılıfı): yuvarlak köşeli blok, arka yüzünde namlu ve iki geri tepme silindiri deliği; yan kaburga ve cıvata sırası
    plate(g, rrect(-0.24, -0.16, 0.24, 0.53, 0.05, 3), [circle(0.0, BY, 0.122, 28), circle(0.085, -0.06, 0.077, 18),
                                                        circle(-0.085, -0.06, 0.077, 18)], 0.30, 1.12, 'xy')
    with g.lvl(1):
        for s in (-1, 1):
            box(g, (s * 0.2435, 0.08, 0.71), (0.007, 0.03, 0.78))
    with g.lvl(2):
        for s in (-1, 1):
            bolt_line(g, (s * 0.24, 0.46, 0.40), (s * 0.24, 0.46, 1.04), 7, (s, 0, 0), 0.014)
    # Yaylı doldurucu (M8) gövdesi: iki yanında beşer delik, içinde yay, eğik ön, önden çıkan kılavuz çubuğu ve topuzu
    holes = [circle(0.15 + 0.20 * k, 0.615, 0.0375, 16) for k in range(5)]
    for xx, sx in ((0.13, -1), (-0.11, 1)):
        x0, x1 = sorted((xx, xx + sx * 0.008))
        plate(Split(g, 50), RH, holes, x0, x1, 'zy')
    box(g, (0.01, 0.695, 0.39), (0.224, 0.01, 1.18))
    box(g, (0.01, 0.534, 0.05), (0.224, 0.008, 0.50))
    box(g, (0.01, 0.615, -0.196), (0.224, 0.162, 0.008))
    prism(g, [(1.10, 0.53), (1.11, 0.53), (0.99, 0.70), (0.98, 0.70)], -0.102, 0.122, 'zy')
    with g.lvl(1):
        spring(g, (0.01, 0.615, -0.17), (0.01, 0.615, 0.95), 0.052, 0.007, 15, D, STEEL, n=5)
    with g.lvl(2):
        for xx, sx in ((0.13, 1), (-0.11, -1)):
            bolt_line(g, (xx, 0.69, -0.15), (xx, 0.69, 0.92), 9, (sx, 0, 0), 0.009)
    cylp(g, (0.03, 0.64, 1.02), (0.03, 0.64, 1.31), 0.018, BRIGHT_C, BRIGHT, n=12)
    lathe(g, (0.03, 0.64, 0.0), 'z', [(0.0, 1.30), (0.026, 1.30), (0.030, 1.31), (0.030, 1.335), (0.022, 1.345), (0.0, 1.348)], D, STEEL,
          n=14)
    g.oil.append((tuple(g.world((0.03, 0.64, 1.05))), 0.05))
    # Kutu kiriş (namlunun altında, gövdeden ön desteğe), üstünde iki delikli küçük levha (ref 07)
    box(g, (0.0, 0.1125, 1.585), (0.20, 0.125, 0.93), bev=0.012)
    with g.lvl(2):
        for s in (-1, 1):
            bolt_line(g, (s * 0.10, 0.08, 1.18), (s * 0.10, 0.08, 1.98), 6, (s, 0, 0), 0.012)
    plate(g, rrect(1.52, 0.17, 1.60, 0.225, 0.012, 2), [circle(1.545, 0.20, 0.009, 8), circle(1.575, 0.20, 0.009, 8)], 0.084, 0.092,
          'zy')
    # Ön namlu desteği: kelepçe (namlu ve iki geri tepme silindiri geçer), üstte iki yarım halka levha (M1A1 kancası), kelepçe cıvataları
    CL = fillet_poly([(-0.185, -0.16), (0.185, -0.16), (0.185, 0.05), (0.16, 0.12), (0.16, 0.40), (0.12, 0.44), (-0.12, 0.44),
                      (-0.16, 0.40), (-0.16, 0.12), (-0.185, 0.05)], 0.03, 2)
    plate(g, CL, [circle(0.0, BY, 0.112, 28), circle(0.085, -0.06, 0.077, 18), circle(-0.085, -0.06, 0.077, 18)], 1.96, 2.10, 'xy')
    for s0 in (1.983, 2.073):
        lathe(g, (0, BY, 0), 'z', [(0.125, s0), (0.24, s0), (0.24, s0 + 0.014), (0.125, s0 + 0.014)], n=20, closed=True, a0=0.0,
              a1=math.pi)
    with g.lvl(2):
        for s in (-1, 1):
            hexnut(g, (s * 0.08, 0.44, 2.035), (0, 1, 0), 0.018, washer=False)
            hexnut(g, (s * 0.185, -0.05, 2.03), (s, 0, 0), 0.018, washer=False)
    g.oil.append((tuple(g.world((0.0, BY - 0.11, 2.10))), 0.10))
    # Geri tepme silindirleri (namlunun altında iki silindir): arkada salmastra somunu, önde kubbe kapak ve tapa
    for s in (-1, 1):
        c = (s * 0.085, -0.06, 0.0)
        lathe(g, c, 'z', [(0.03, 0.105), (0.068, 0.105), (0.075, 0.115), (0.075, 2.185), (0.068, 2.205), (0.045, 2.222), (0.0, 2.226)],
              n=22)
        cyl(g, (s * 0.085, -0.06, 0.09), 0.05, 0.03, 'z', D, STEEL, n=6)
        with g.lvl(1):
            for zz in (0.20, 1.40, 1.88):
                torus(g, (s * 0.085, -0.06, zz), 'z', 0.076, 0.006, n=22, m=5)
        with g.lvl(2):
            cyl(g, (s * 0.085, -0.06, 2.228), 0.014, 0.008, 'z', D, STEEL, n=6)
        g.oil.append((tuple(g.world((s * 0.085, -0.10, 0.10))), 0.07))
        g.oil.append((tuple(g.world((s * 0.085, -0.10, 2.20))), 0.06))
    # Sol geri tepme silindirinin dış yanında doldurma/boşaltma valfi (ref 07: gövdenin önünde, silindire oturan eyer, iki tapa ve
    # tırtıllı kapak)
    boxr(g, 0.145, 0.172, -0.10, -0.02, 1.20, 1.33)
    boxr(g, 0.172, 0.204, -0.085, -0.035, 1.22, 1.31, bev=0.006)
    with g.lvl(1):
        for zz in (1.245, 1.29):
            hexnut(g, (0.204, -0.06, zz), (1, 0, 0), 0.012, washer=False)
        knob(g, (0.188, -0.035, 1.30), (0, 1, 0), 0.011, 0.012)
    g.oil.append((tuple(g.world((0.19, -0.09, 1.27))), 0.04))
    # Yükseliş dişli yayları (duvarların içinde) ve muylu göbeğine iki kol
    for s in (-1, 1):
        gear_sector(g, (s * 0.27, 0.0, 0.0), (1, 0, 0), 0.68, 0.025, math.radians(246), math.radians(338), 36, 0.03, col=None, cls=PAINT,
                    web=0.56)
        for phi in (262, 330):
            a_, b_ = phi_pt(0.09, phi, 0.0, 0.0), phi_pt(0.57, phi, 0.0, 0.0)
            beam(g, (s * 0.27, a_[1], a_[0]), (s * 0.27, b_[1], b_[0]), 0.05, 0.022, up=(1, 0, 0))
        with g.lvl(2):
            for phi in (252, 275, 300, 325):
                zz, yy = phi_pt(0.60, phi, 0.0, 0.0)
                hexnut(g, (s * 0.2825, yy, zz), (s, 0, 0), 0.012, washer=False)
    # Sol: künye (oval), doldurucu kurma kolu, denge silindiri bağı için döküm çatal (gövdenin altında, önde)
    oval_tag(g, (0.2405, 0.32, 0.46), (1, 0, 0), (0, 1, 0), 0.13, 0.075, lvl=1)
    cyl(g, (0.2475, 0.10, 0.20), 0.03, 0.015, 'x', n=14)
    lever(g, (0.262, 0.10, 0.20), (0.262, -0.05, 0.27), 0.010, knob=0.018, col=None, cls=PAINT, knob_col=BLACK_C)
    WEAR_SRC.append((tuple(g.world((0.262, -0.05, 0.27))), 0.03))
    for xx in (0.12, 0.205):
        prism(g, fillet_poly([(0.98, -0.16), (1.10, -0.16), (1.08, -0.225), (1.00, -0.225)], 0.02, 2), xx, xx + 0.015, 'zy')
    cylp(g, (0.11, -0.20, 1.04), (0.23, -0.20, 1.04), 0.017, BRIGHT_C, BRIGHT, n=10)
    g.oil.append((tuple(g.world((0.165, -0.20, 1.04))), 0.06))
    # Sağ arka: nişancının ateş kolu
    cyl(g, (-0.2475, 0.22, -0.28), 0.028, 0.015, 'x', n=12)
    lever(g, (-0.262, 0.22, -0.28), (-0.262, 0.30, -0.48), 0.011, knob=0.02, col=None, cls=PAINT, knob_col=BLACK_C)
    WEAR_SRC.append((tuple(g.world((-0.262, 0.30, -0.48))), 0.03))
    # Sağ: T65 dirseği üstünde M26 dirsekli dürbün (ref 09): objektif namluya paralel öne, göz merceği dışa (2 numaraya)
    box(g, (-0.285, 0.30, 0.70), (0.09, 0.10, 0.14), bev=0.012)
    with g.lvl(2):
        for (dy, dz) in ((-0.035, -0.05), (0.035, -0.05), (-0.035, 0.05), (0.035, 0.05)):
            hexnut(g, (-0.33, 0.30 + dy, 0.70 + dz), (-1, 0, 0), 0.010, washer=False)
    box(g, (-0.38, 0.30, 0.70), (0.08, 0.07, 0.07), BLACK_C, BLACK, bev=0.012)
    scope(g, (-0.34, 0.30, 0.66), (-0.34, 0.30, 0.86), 0.024, eyecup=False)
    scope(g, (-0.61, 0.30, 0.70), (-0.42, 0.30, 0.70), 0.02)
    with g.lvl(1):
        knob(g, (-0.38, 0.335, 0.70), (0, 1, 0), 0.014, 0.012)
    WEAR_SRC.append((tuple(g.world((-0.61, 0.30, 0.70))), 0.025))


# ================================================================ geri tepen kısım (recoil), muyluya göre
BRR = [(-0.18, 0.13), (-0.15, 0.10), (0.15, 0.10), (0.18, 0.13), (0.18, 0.47), (0.15, 0.50), (-0.15, 0.50), (-0.18, 0.47)]


def piece(g):
    # Kama halkası: köşeleri pahlı blok, arka yüzde dikey sürgülü kama (kılavuz yarıkları, ateşleme mekanizması), sağ üstte kurma kolu,
    # üstte iki tesviye pabucu (nişancının dördülü için)
    prism(g, BRR, -0.15, 0.30, 'xy')
    box(g, (0.0, 0.30, -0.155), (0.21, 0.30, 0.012), D, STEEL)
    with g.lvl(1):
        for s in (-1, 1):
            box(g, (s * 0.11, 0.30, -0.1505), (0.008, 0.30, 0.003), 0x17181A, BLACK)
        cyl(g, (0.0, 0.30, -0.175), 0.036, 0.03, 'z', D, STEEL, n=16)
        cyl(g, (0.0, 0.30, -0.192), 0.016, 0.006, 'z', BRIGHT_C, BRIGHT, n=10)
        box(g, (0.0, 0.16, -0.165), (0.08, 0.025, 0.02), D, STEEL)
    for zz in (0.0, 0.20):
        box(g, (0.0, 0.503, zz), (0.08, 0.006, 0.05), BRIGHT_C, BRIGHT)
    cyl(g, (-0.165, 0.48, 0.10), 0.022, 0.03, 'x', D, STEEL, n=12)
    lever(g, (-0.17, 0.48, 0.10), (-0.17, 0.54, -0.12), 0.012, knob=0.018, col=D, cls=STEEL, knob_col=BLACK_C)
    WEAR_SRC.append((tuple(g.world((-0.17, 0.54, -0.12))), 0.03))
    with g.lvl(2):
        for s in (-1, 1):
            bolt_line(g, (s * 0.18, 0.44, -0.10), (s * 0.18, 0.44, 0.25), 4, (s, 0, 0), 0.012)
    g.oil.extend([(tuple(g.world((0.0, 0.30, -0.16))), 0.12), (tuple(g.world((0.0, 0.50, 0.10))), 0.08)])
    # Geri tepme pabucu (alt arka köşesi pahlı: 80°'de geri tepince halkaya değmesin) ve piston kolları
    prism(g, [(-0.06, 0.10), (0.06, 0.10), (0.06, -0.10), (-0.01, -0.10), (-0.06, 0.0)], -0.13, 0.13, 'zy')
    for s in (-1, 1):
        cylp(g, (s * 0.085, -0.06, 0.06), (s * 0.085, -0.06, 1.0), 0.028, BRIGHT_C, BRIGHT, n=14)
        hexnut(g, (s * 0.085, -0.06, 0.06), (0, 0, 1), 0.045, washer=False, col=D, cls=STEEL, lvl=1)
    g.oil.append((tuple(g.world((0.0, -0.06, 0.08))), 0.10))
    # Namlu (ağızda kalınlaşma) ve iç (karanlık)
    lathe(g, (0, BY, 0), 'z', [(0.118, 0.30), (0.118, 0.36), (0.115, 0.36), (0.115, 1.30), (0.108, 1.40), (0.105, 1.90), (0.096, 2.60),
                               (0.088, 3.30), (0.081, 4.00), (0.078, 4.44), (0.083, 4.46), (0.083, 4.575), (0.079, 4.587),
                               (0.045, 4.587)], n=32)
    lathe(g, (0, BY, 0), 'z', [(0.045, 4.587), (0.045, 4.32), (0.0, 4.32), (0.0, 4.322), (0.043, 4.322), (0.043, 4.585)], BLACK_C, BLACK,
          n=20, closed=True)


# ================================================================ kurulum
def build(g):
    del WEAR_SRC[:]
    del RUST_SRC[:]
    del HW[:]
    del CASES[:]
    with g.part('base'):
        counted(g, pedestal)
        for az in ARMS:
            counted(g, outrigger, az)
        counted(g, platform)
        counted(g, bogie)
        counted(g, fuze_setter)
        counted(g, cables)
        counted(g, ammo)
    with g.part('yaw'):
        counted(g, carriage)
        counted(g, equilibrator)
        for s in (1, -1):
            counted(g, station, s)
        counted(g, pinions)
        counted(g, seats)
        counted(g, wiring)
    with g.part('pitch'):
        counted(g, cradle)
    with g.part('recoil'):
        with g.at(Tr(0, 0, -GERI)):
            counted(g, piece)
    report_tris('AA90')


# ================================================================ boya kancası
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= np.roll(m, sh, (0, 1))
    return out


def _spread(src, A, B, region, iters):
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar (aa120)."""
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        okf = ok.astype(np.float32)
        a1, a2 = A * okf, B * okf
        s1, s2, cnt = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for sh in _SH8:
            s1 += np.roll(a1, sh, (0, 1))
            s2 += np.roll(a2, sh, (0, 1))
            cnt += np.roll(okf, sh, (0, 1))
        f = todo & (cnt > 0)
        A[f] = s1[f] / cnt[f]
        B[f] = s2[f] / cnt[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def unhide_ao(AO, AOS, cover, k=4, iters=48):
    """Gizli dokunun ortam gölgesi (aa120): temas eden yüzün kara AO'su orta ve uzak görünüşte açığa çıkmasın; gizli dokular parça
    yokmuş gibi doldurulur. Yerinde değiştirir; görünen dokulara dokunmaz."""
    hid = cover & (AOS < 0.06) & (AO < 0.12)
    vis = cover & ~hid
    edge1 = hid & _dil(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _dil(near) & cover
    far = cover & ~near
    An, Bn, okn = _spread(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _spread(far, AO, AOS, cover, iters)
    inner = hid & ~edge1
    use_f = inner & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85
    return int(hid.sum()), int(use_f.sum()), int(use_n.sum()), int(rest.sum())


def paint(P):
    print('AA90 GIZLI AO', unhide_ao(P.AO, P.AOS, P.cover))
    lin = P.lin_hex
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    fbm = P.fbm
    pid = P.pid
    K = P.K
    PAINTc = P.cls == K.PAINT
    ID_B, ID_Y, ID_P, ID_R = (P.PID.get(k, i + 1) for i, k in enumerate(('base', 'yaw', 'pitch', 'recoil')))
    f32 = np.float32

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    rr = np.sqrt(x * x + z * z)
    # ---- kolların üst kapak levhalarının altı: levha 8 mm, kolun üstüne yatık (kola yaslanan yüzü yok); orta ve uzak görünüşte
    # seyreltme levhayı yok edince altındaki gizli (kirli, kara AO'lu) kol üstü açığa çıkıyordu (_is/lodao). Bu dokular açık üst yüz
    # gibi boyanır (yakında görünmez).
    for az, tip in ARMS.items():
        u, v = az_dir(az)
        rl = x * u.x + z * u.z
        tl = x * v.x + z * v.z
        yt = np.where(rl <= 2.0, 0.355, 0.355 - 0.03 * (rl - 2.0) / max(0.1, tip - 2.0))
        rb2 = 2.62 if az in (90, 270) else (2.90 if az == 180 else tip - 0.25)
        # (platform altında kalan kısım da: yakında görünmez; orta görünüşte seyreltme kenarları kaydırırsa platform kenarında kara
        # şerit kalmasın)
        for (ra, rb, r0_) in ((R0 + 0.05, 1.95, R0 + 0.05), (2.05, rb2, 2.05)):
            hw = arm_section(az, ra)[0] - 0.01
            upf = (cov & (pid == ID_B) & (P.ny > 0.9) & (rl > r0_ - 0.012) & (rl < rb + 0.012) & (np.abs(tl) < hw + 0.006)
                   & (np.abs(y - yt) < 0.004))
            P.AO[upf], P.AOS[upf] = np.maximum(P.AO[upf], 0.88), np.maximum(P.AOS[upf], 0.9)
    # Platform ayaklarının kelepçe üstleri de (platformun 8 mm altında; orta görünüşte köşe inince kara kare olarak çıkıyordu)
    for (ox, oz) in OCT:
        cx, cz = ox * 0.955, oz * 0.955
        m_ = (cov & (pid == ID_B) & (P.ny > 0.9) & (np.abs(y - (DK - DT)) < 0.003) & (np.abs(x - cx) < 0.053)
              & (np.abs(z - cz) < 0.053))
        P.AO[m_], P.AOS[m_] = np.maximum(P.AO[m_], 0.88), np.maximum(P.AOS[m_], 0.9)
    F1 = fbm(x * 0.9 + 3.1, y * 1.3 + 1.7, z * 0.9 + 8.2, 3)
    fine = fbm(x * 24 + 1.3, y * 24 + 7.1, z * 24 + 2.9, 2)
    base = cov & (pid == ID_B)
    # ---- zeytin yeşili: püskürtmenin büyük yumuşak ton lekeleri; dökme parçalar (kaide, kundak, beşik) bir tık kahveye, sac (platform,
    # kollar) yeşile kaçar; güneşte solmuş üst yüzler açık haki-griye döner
    tone = (0.94 + 0.12 * F1 + 0.05 * (P.n2 - 0.5))[..., None]
    C = np.where(PAINTc[..., None], C * tone, C)
    cast = PAINTc & cov & ((pid == ID_Y) | (pid == ID_P) | (base & (rr < 0.95) & (y < 0.62)))
    C = np.where(cast[..., None], C * np.array([1.035, 1.0, 0.93], f32), C)
    sheet = PAINTc & base & (rr >= 0.95)
    C = np.where(sheet[..., None], C * np.array([0.975, 1.012, 0.985], f32), C)
    sun = ss(0.35, 0.95, P.ny) * (0.07 + 0.05 * F1) * PAINTc
    C = P.mix(C, lin(0x8C8C66) * (C.mean(-1, keepdims=True) / max(float(lin(BOYA).mean()), 1e-4)), sun)
    # ---- platform: delikli sac (45 mm delik, 85 mm aralık; her dokuzuncu sıra ve sütun dolu; dikişler, dış kenar ve açıklık çevresi
    # dolu). Deliklerden altındaki gölgeli toprak görünür.
    deck = base & (P.ny > 0.95) & (np.abs(y - DK) < 0.003)
    gx, gz = x / 0.085, z / 0.085
    ix, iz = np.floor(gx), np.floor(gz)
    fx, fz = gx - ix - 0.5, gz - iz - 0.5
    proj = x * 0.0 - 1e9
    for k in range(8):
        proj = np.maximum(proj, x * math.sin(math.radians(45 * k)) + z * math.cos(math.radians(45 * k)))
    solid = ((np.abs(x) < 0.07) | (np.abs(z) < 0.07) | (proj > RIN - 0.07) | (rr < ROPEN + 0.09) | (np.mod(ix, 9) == 0)
             | (np.mod(iz, 9) == 0))
    hd = np.hypot(fx, fz) * 0.085
    hole = deck & ~solid & (hd < 0.0225)
    lip = deck & ~solid & ~hole & (hd < 0.027)
    soil = lin(0x2E2820) * (0.5 + 0.55 * fbm(x * 9 + 2, y, z * 9 + 7, 2))[..., None]
    C = np.where(hole[..., None], soil, C)
    C = np.where(lip[..., None], C * 0.80, C)
    P.H = P.H - 0.004 * hole - 0.0005 * lip
    P.GL = P.GL * (1 - 0.8 * hole)
    # Platformda yürüme yolları (boya incelmiş, astar ve çelik görünür) ve kenarlara doğru artan toz; delik ağızlarında toz birikir
    top = deck & ~hole
    walk = top * (0.35 + 0.65 * fbm(x * 6 + 2, y, z * 6 + 4, 3)) * ss(0.45, 0.75, fbm(x * 2.2, y, z * 2.2 + 3, 2)) * ss(0.85, 1.25, rr)
    C = P.mix(C, P.mix(lin(PRIMER) * 0.9, lin(0x6E6C66), ss(0.5, 0.85, P.hi)), np.clip(walk * 0.5, 0, 0.5))
    dustD = top * (0.3 + 0.7 * fbm(x * 3 + 1, y, z * 3 + 2, 3)) * (0.35 + 0.65 * ss(1.2, 1.9, rr))
    C = P.mix(C, P.mix(lin(DUST), lin(0x7A6E5A), ss(0.4, 0.8, fine)), np.clip(dustD * 0.42 + 0.3 * lip, 0, 0.55))
    # ---- yere yakın her şey (kriko tablaları, kol altları, platform ayakları, boji): çamur ve toz; tekerlek yanakları tozlu
    low = base & (y < 0.17) & ~np.isin(P.cls, [K.BRASS, K.COPPER, K.WOOD, K.CANVAS, K.GLASS])
    mudN = fbm(x * 7 + 1, y * 7 + 3, z * 7 + 5, 3)
    wetM = P.mix(lin(0x3B3126), lin(MUD), ss(0.3, 0.75, fine))
    dryM = P.mix(lin(0x7B6E58), lin(0x948870), ss(0.4, 0.8, fine))
    ml = 0.10 + 0.06 * (mudN - 0.5)
    amt = low * np.clip(ss(ml + 0.03, ml - 0.03, y) * (0.75 + 0.25 * mudN), 0, 0.9)
    C = P.mix(C, P.mix(dryM, wetM, ss(ml - 0.01, ml - 0.07, y)), amt)
    P.H = P.H + 0.0008 * amt * (mudN - 0.35)
    P.GL = P.GL * (1 - 0.6 * amt)
    tyre = base & (P.cls == K.RUBBER) & (y < 1.1)
    C = P.mix(C, lin(0x6E6656), tyre * np.clip(0.12 + 0.55 * ss(0.70, 0.08, y) * fbm(x * 6, y * 6, z * 6, 3), 0, 0.6))
    # ---- el değen yerler: oturak kenarları, kollar, düğmeler (boya incelmiş, astar ve çelik); el çarkı jantları parlamış çelik
    # (kollar ve göbek boyalı kalır)
    for (pc, rad) in WEAR_SRC:
        if rad <= 0:
            continue
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.55 + 0.45 * P.hi) * cov * PAINTc
        C = P.mix(C, P.mix(lin(PRIMER), lin(0x77797A), ss(0.45, 0.85, w_)), np.clip(w_ * 1.3, 0, 0.8))
        P.GL = P.GL + 0.25 * w_
    for (hc, ha, R, rt) in HW:
        dx, dy, dz = x - hc[0], y - hc[1], z - hc[2]
        t = dx * ha[0] + dy * ha[1] + dz * ha[2]
        rad = np.sqrt(np.maximum(dx * dx + dy * dy + dz * dz - t * t, 0))
        rimm = cov & (np.abs(t) < rt * 1.6) & (np.abs(rad - R) < rt * 1.6) & PAINTc
        pol = rimm & (fbm(x * 30, y * 30, z * 30, 2) > 0.32)
        P.cls[pol] = K.BRIGHT
        C = np.where(pol[..., None], lin(0x8E9296) * (0.8 + 0.3 * P.hi[..., None]), C)
        C = np.where((rimm & ~pol)[..., None], P.mix(C, lin(PRIMER), 0.45), C)
    # ---- yükseliş dişli yaylarının dişleri: gresli çıplak çelik
    dyc, dzc = y - TY, z - TZ
    Rt = np.sqrt(dyc * dyc + dzc * dzc)
    teeth = cov & (pid == ID_P) & (np.abs(np.abs(x) - 0.27) < 0.016) & (Rt > 0.645) & (Rt < 0.69)
    P.cls[teeth] = K.STEEL
    C = np.where(teeth[..., None], lin(0x3A3B38) * (0.75 + 0.4 * P.hi[..., None]), C)
    P.GL = P.GL + 0.35 * teeth
    P.OIL = np.maximum(P.OIL, 0.5 * teeth)
    # ---- namlu: boyası uca doğru ısıyla grileşip kahveye kaçmış, ağza yakın lekeli yanık; ön destekte kayan yüzey (geri tepme boyu
    # kadar) boyasız, boyuna işleme ve yağ çizgili çelik; strok sonunda koyu gres halkası, boyanın kenarı düzensiz (incelmiş boya,
    # astar ve çelik lekeleri)
    ty_ = TY + BY
    zt = TZ + TIP[2]
    rad_ = np.sqrt(x * x + (y - ty_) ** 2)
    barrel = cov & (pid == ID_R) & (z > TZ + 0.36) & (rad_ > 0.07) & (rad_ < 0.125)
    heat = barrel * PAINTc * ss(TZ + 2.4, zt, z)
    C = P.mix(C, lin(0x6B6656) * (C.mean(-1, keepdims=True) / max(float(lin(BOYA).mean()), 1e-4)), heat * 0.34)
    scorch = barrel * PAINTc * ss(zt - 0.75, zt - 0.05, z) * (0.45 + 0.55 * fbm(x * 14 + 5.0, y * 14 + 2.0, z * 5.0, 3))
    C = P.mix(C, lin(0x4E4537), np.clip(scorch * 0.5, 0, 0.5))
    zs0 = TZ + 2.10
    ej = zs0 + RECOIL[0] + 0.022 * (fbm(x * 26 + 1.0, y * 26 + 4.0, z * 3.0, 2) - 0.47) * 2
    tube_ = barrel & PAINTc & (z > zs0)
    slide = tube_ & (z < ej)
    streak = fbm(x * 90 + 3.0, y * 90 + 1.0, z * 1.2, 2)
    P.cls[slide] = K.STEEL
    C = np.where(slide[..., None], lin(0x7A7B72) * (0.6 + 0.55 * streak)[..., None], C)
    ring = slide & (z > ej - 0.03)
    C = np.where(ring[..., None], P.mix(C, lin(0x2B261E), 0.72), C)
    P.GL = P.GL + 0.3 * slide - 0.2 * ring
    P.OIL = np.maximum(P.OIL, 0.3 * slide * (0.6 + 0.6 * streak) + 0.35 * ring)
    scuff = tube_ & ~slide & (z < ej + 0.08)
    sc = ss(ej + 0.08, ej, z) * (0.35 + 0.65 * fbm(x * 40 + 2.0, y * 40 + 6.0, z * 12.0, 2))
    worn_ = P.mix(lin(PRIMER) * 0.95, lin(0x6E6C66), ss(0.45, 0.8, fine))
    C = np.where(scuff[..., None], P.mix(C, worn_, np.clip(sc * 0.85, 0, 0.75)), C)
    # ---- ağızda ısı izi (boya yanmış, kahve-mavi çelik) ve namlunun üstünde geriye yelpaze biçiminde is
    dzm = zt - z
    burn = barrel * ss(zt - 0.16, zt - 0.02, z)
    C = P.mix(C, lin(0x4A3C30) * (0.8 + 0.3 * P.hi[..., None]), burn * 0.7)
    fan = cov & (pid == ID_R) & (z > zt - 0.9) & (z < zt + 0.01)
    soot = (fan * np.clip(1 - dzm / 0.85, 0, 1) ** 1.3 * (0.55 + 0.45 * fbm(x * 18, y * 18, z * 4, 3))
            * (0.55 + 0.45 * ss(-0.03, 0.07, y - ty_)))
    soot = np.maximum(soot, fan * ss(zt - 0.13, zt, z) * 0.7)
    C = P.mix(C, lin(0x1A1814), np.clip(soot * 0.85, 0, 0.85))
    P.GL = P.GL * (1 - 0.7 * soot)
    # ---- yağ akıntısı: geri tepme silindirlerinin ön kapaklarından ve salmastralarından aşağı
    mp = cov & np.isin(pid, [ID_P, ID_R]) & (np.abs(P.ny) < 0.6)
    drip = mp & (np.abs(np.abs(x) - 0.085) < 0.06) & (y < TY - 0.06) & (
        ((z > TZ + 2.0) & (z < TZ + 2.23)) | ((z > TZ + 0.06) & (z < TZ + 0.13))) & (fbm(x * 40, y * 3, z * 40, 2) > 0.55)
    C = np.where(drip[..., None], C * 0.55, C)
    P.GL = P.GL + 0.3 * drip
    # ---- boş kovanlar: ağızlarında barut isi
    for pc in CASES:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        m_ = cov & (P.cls == K.BRASS) & (d_ < 0.09)
        C = np.where(m_[..., None], P.mix(C, lin(0x2E2416), np.clip(1 - d_ / 0.09, 0, 1) ** 0.8 * 0.85), C)
    # ---- pas akıntısı (kol uçları, ayaklar, menteşeler): dik yüzlerde aşağı
    vert = cov & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy_ = pc[1] - y
        hx = np.sqrt((x - pc[0]) ** 2 + (z - pc[2]) ** 2)
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy_ > -0.01) & (dy_ < L) & (hx < wdt * (0.7 + 0.8 * st)) & (hx < 0.3)
        a_ = np.clip(1 - dy_ / L, 0, 1) ** 1.3 * (st > 0.42) * 0.5
        C = np.where(m_[..., None], P.mix(C, lin(RUST) * (0.8 + 0.4 * P.hi[..., None]), a_), C)
    P.C = C
