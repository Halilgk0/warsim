# M42A1 çift 40 mm kundağı motorlu top ("Duster"; ABD, M42 1953, M42A1 1956): M41 hafif tank yürüyüş takımı (beş çift
# tekerlek, arkada 12 dişli, önde dengeleyici gergi tekerleği, üç üst makara, T91E3 lastik yastıklı palet), kule ortada,
# motor arkada; açık üstlü M4E1 kulesi, iki 40 mm M2A1 topu (üç dişli alev gizleyici), sağ kalkanın içinde M38 hesaplayıcı
# nişangâh, muylu uzantılarında hız halkaları ve gezler. A1 (geç üretim): sağ arka susturucu kutusunun üstünde yardımcı
# jeneratörün susturucusu. Kaynaklar S/arac/cikti/m42/plan.md ve S/arac/veri/m42.md'de.
# Eksen (oyun, m): x yan (+x aracın SOLU), y yukarı (y=0 paletin altı), z ileri; köken kulenin dönüş ekseni.
# Dinlenme: kule 0, namlular ileri, yükseliş 0. Parçalar: base (gövde, yürüyüş, çamurluk sandıkları, donanım), yaw (kule:
# çanak, taban, kalkanlar, M38, antenler, oturaklar, kumandalar, hazır taraklar, makineli tüfek), pitch (beşik, kovanlar,
# doldurucular, nişangâh milleri, hız halkaları, gezler), recoil (namlular).
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bofors2x import *          # noqa: F401,F403  kit + ortak parçalar (pah sınırlı box/cyl/prism/plate)
import _bofors2x as Bx           # noqa: E402
import toplar_kit as K           # noqa: E402
from mathutils import Vector, Matrix   # noqa: E402

# ---------------------------------------------------------------- modül sabitleri (toplar.py okur)
BOYA = 0x5A5C38        # Olive Drab FS 24087 / 34087 (1956–1970'ler ABD ordusu); M19A1 ile aynı aile
PRIMER = 0x7A4632      # kırmızı oksit astar (tahmin)
RUST = 0x6B3B1F
DUST = 0x8A7C64        # kuru toz (gri-kahve)
MUD = 0x4E3E30         # yaş çamur
WEAR = 1.15
BEVEL = 0.008
SOOT = 0.30
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (26000, 5000)

TY, TZ = 2.18, 0.42                 # muylu ekseni (y, z): namlu ekseni 0,07 altta (2,11 ≈ ateş yüksekliği 82,5 in)
PITCH = (0.0, TY, TZ)
BX, BY, ZMZ = 0.12, -0.07, 2.48     # namlu ekseni x ±0,12; ağız muylunun 2,48 m önü (kesit RA PD 133982: 2,93 m dönüş ekseninden)
TIP = (0.0, BY, ZMZ)
TIPS = [(BX, BY, ZMZ), (-BX, BY, ZMZ)]
ELEV = (-5.0, 87.0)                 # TM: el ile −5…+87 (güçle −3…+85)
RECOIL = (0.20, 0.20)               # M2A1 = M2: 7,87 in

# ---------------------------------------------------------------- gövde ölçüleri (kesit RA PD 133982, 307 px/m)
XL, XH, XF = 0.96, 1.12, 1.61       # alt gövde, üst gövde (sponson), çamurluk dış kenarı (yarı en; toplam en 3,23)
YB, YS, YFT, YD, YE = 0.44, 1.21, 1.30, 1.59, 1.565   # karın (17,3 in), sponson altı, çamurluk, tavan, motor güvertesi
TP = 0.015                          # tavan ve güverte levhası kalınlığı
ZNS, YNS = 2.235, 0.88              # burun kırımı
ZBF = 1.97                          # karnın ön kenarı
ZDF = 1.78                          # üst ön levhanın üst kenarı (32°: dikeyden)
ZE0, ZE1 = -1.22, -2.49             # motor güvertesi
ZRS, YRS = -3.30, 1.09              # arka eğik güvertenin altı (arka levhanın üstü)
ZRB = -3.07                         # arka levhanın altı
ZFT0, ZFT1 = 2.40, -3.42            # çamurluk uçları (boy 5,82)
RH = 1.09                           # tavandaki kule deliği
ZHF = 1.10                          # tavanın delikli yarıları ile ön şeridi arasındaki ek

# yürüyüş takımı: tekerlek aralığı 127 in / 4; gergi tekerleği z'si 75 pabuç × 6 in döngüden
TX = 1.302                          # palet ortası (iz genişliği 102,5 in)
RWZ = (1.166, 0.352, -0.463, -1.277, -2.091)
RWY, RWR, RWW, RWG = 0.405, 0.325, 0.125, 0.085
SPZ, SPY, SPR = -2.90, 0.75, 0.2944       # 12 diş, adım çapı 6 in / sin 15°
IDZ0, IDY, IDR = 1.68, 0.86, 0.30
RRZ = (0.68, -0.85, -1.86)
RRY, RRR = 0.93, 0.115
N_SHOES = 75
SPEC = TrackSpec(pitch=0.1524, width=0.533, ein=0.028, eout=0.022, guide=(0.095, 0.05, 0.12, 0.055), knuckle=0.024,
                 pads=(0.030, 0.80, 0.70, 0.028))

D = 0x2E3134          # koyu çelik (namlu)
RED = 0x8A2A22        # yangın söndürücü
GLW = 0x2A3A44        # cam
LAMP = 0xC9C3A6       # far camı
NET_C = 0x55573E


def zf(y):
    """Üst ön levhanın y yüksekliğindeki z'si."""
    return ZNS - (y - YNS) * (ZNS - ZDF) / (YD - YNS)


ZSF = zf(YS)
ZSR = ZE1 + (YE - YS) * (ZRS - ZE1) / (YE - YRS)


def zr(y):
    """Arka eğik güvertenin y yüksekliğindeki z'si."""
    return ZE1 + (YE - y) * (ZRS - ZE1) / (YE - YRS)


_GL = math.hypot(ZNS - ZDF, YD - YNS)
GU = Vector((0.0, (YD - YNS) / _GL, -(ZNS - ZDF) / _GL))      # üst ön levhada yukarı
GN = Vector((0.0, (ZNS - ZDF) / _GL, (YD - YNS) / _GL))       # üst ön levha normali
MG = Matrix(((1, 0, 0, 0), (0, GU.y, GN.y, 0), (0, GU.z, GN.z, 0), (0, 0, 0, 1)))
_LL = math.hypot(ZNS - ZBF, YNS - YB)
NU = Vector((0.0, (YNS - YB) / _LL, (ZNS - ZBF) / _LL))       # alt ön levhada yukarı
NN = Vector((0.0, -(ZNS - ZBF) / _LL, (YNS - YB) / _LL))      # alt ön levha normali (öne-aşağı)
_RL = math.hypot(ZSR - ZE1, YS - YE)
RU = Vector((0.0, (YS - YE) / _RL, (ZSR - ZE1) / _RL))        # arka eğik güvertede aşağı
RN = Vector((0.0, -RU.z, RU.y))                               # arka eğik güverte normali (yukarı-arkaya)
if RN.y < 0:
    RN = -RN
_PL = math.hypot(ZRB - ZRS, YB - YRS)
PU = Vector((0.0, (YRS - YB) / _PL, (ZRS - ZRB) / _PL))       # arka levhada yukarı
PN = Vector((0.0, -PU.z, PU.y))
if PN.z > 0:
    PN = -PN                                                  # arka levha normali (arkaya)


def gp(x, s, h=0.0):
    """Üst ön levhada nokta: s burun kırımından yukarı, h normal boyunca."""
    return (x, YNS + GU.y * s + GN.y * h, ZNS + GU.z * s + GN.z * h)


def npt(x, s, h=0.0):
    """Alt ön levhada nokta: s karından yukarı, h normal boyunca."""
    return (x, YB + NU.y * s + NN.y * h, ZBF + NU.z * s + NN.z * h)


def rp(x, s, h=0.0):
    """Arka eğik güvertede nokta: s motor güvertesinin arka kenarından aşağı."""
    return (x, YE + RU.y * s + RN.y * h, ZE1 + RU.z * s + RN.z * h)


def pp(x, s, h=0.0):
    """Arka levhada nokta: s karından yukarı, h normal (arkaya) boyunca."""
    return (x, YB + PU.y * s + PN.y * h, ZRB + PU.z * s + PN.z * h)


def slope_frame(x, s):
    """Arka eğik güvertede yerel çerçeve: x yan, y eğim boyunca yukarı (güverteye doğru), z normal."""
    M = Matrix.Identity(4)
    X = Vector((1, 0, 0))
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], -RU[r_], RN[r_]
    return Tr(*rp(x, s)) @ M


def rad(a):
    return math.radians(a)


def azp(r, az, y):
    """Kule ekseninde açı (derece, +z'den +x'e) ve yarıçapta nokta."""
    return (r * math.sin(rad(az)), y, r * math.cos(rad(az)))


def la(az):
    """lathe('y') açısı: dünya açısı az (+z'den +x'e) → yerel a."""
    return rad(az - 90.0)


def bez(p0, p1, p2, n=8):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [k / n for k in range(n + 1)]]


def arcb(g, r0, r1, y0, y1, az0, az1, col=None, cls=PAINT, n=4, lvl=None, pat=None, step=32.0, drop=()):
    """Kule ekseninde yay kesitli kapalı blok (m19a1.py ile aynı): uzun yay köşeli parçalara bölünür, drop: atılan yüzler
    (0 alt, 1 dış, 2 üst, 3 iç)."""
    a0, a1 = sorted((la(az0), la(az1)))
    k = max(1, math.ceil(math.degrees(a1 - a0) / step - 1e-6))
    for j in range(k):
        lathe2(g, (0, 0, 0), 'y', [(r0, y0), (r1, y0), (r1, y1), (r0, y1)], col, cls, n=max(1, round(n / k)), closed=True,
               a0=a0 + (a1 - a0) * j / k, a1=a0 + (a1 - a0) * (j + 1) / k, lvl=lvl, pat=pat, caps=(j == 0, j == k - 1),
               drop=drop)


# ================================================================ GÖVDE
def hull(g):
    # alt gövde (paletlerin arası): karın, alt ön levha, üst ön levhanın alt kısmı, arka eğik güvertenin altı, arka levha
    PA = [(ZRB, YB), (ZBF, YB), (ZNS, YNS), (ZSF, YS), (ZSR, YS), (ZRS, YRS)]
    prism(Drop(g, UP), PA, -XL, XL, 'zy')
    # üst gövde (paletlerin üstüne taşan sponson): ön levha, tavan ve güverte levhalarının altına kadar, arka eğik güverte
    YDt, YEt = YD - TP, YE - TP
    PB = [(ZSR, YS), (ZSF, YS), (zf(YDt), YDt), (ZE0, YDt), (ZE0, YEt), (zr(YEt), YEt)]
    prism(Drop(g, UP, DOWN, (1, 0, 0), (-1, 0, 0)), PB, -XL, XL, 'zy')
    prism(Drop(g, UP, (-1, 0, 0)), PB, XL, XH, 'zy')
    prism(Drop(g, UP, (1, 0, 0)), PB, -XH, -XL, 'zy')
    # tavan: önde delik dışı şerit (eğik ön kenar), arkada iki yarım (kule deliği: UV'de halka adası boş kalmasın)
    prism(Drop(g, DOWN), [(ZHF, YDt), (zf(YDt), YDt), (ZDF, YD), (ZHF, YD)], -XH, XH, 'zy')
    for s in (1, -1):
        arc = [(s * RH * math.sin(math.pi * k / 24), RH * math.cos(math.pi * k / 24)) for k in range(25)]
        poly = [(0.0, ZE0), (s * XH, ZE0), (s * XH, ZHF), (0.0, ZHF)] + arc
        plate(Drop(g, DOWN), poly if s > 0 else poly[::-1], [], YDt, YD, 'xz')
    # motor güvertesi levhası (arka kenarı eğimle aynı)
    prism(Drop(g, DOWN, (0, 0, 1)), [(zr(YEt), YEt), (ZE0, YEt), (ZE0, YE), (ZE1, YE)], -XH, XH, 'zy')
    # çamurluklar ve aşağı kıvrık dış kenar (uçlarda aşağı eğik)
    PF = [(ZFT1, 1.215), (ZFT1 + 0.20, YFT - 0.015), (ZFT0 - 0.36, YFT - 0.015), (ZFT0, 1.165), (ZFT0, 1.18), (ZFT0 - 0.36, YFT),
          (ZFT1 + 0.20, YFT), (ZFT1, 1.23)]
    PL = [(ZFT1, 1.17), (ZFT1 + 0.20, YFT - 0.075), (ZFT0 - 0.36, YFT - 0.075), (ZFT0, 1.11), (ZFT0, 1.18), (ZFT0 - 0.36, YFT),
          (ZFT1 + 0.20, YFT), (ZFT1, 1.23)]
    for s in (1, -1):
        prism(g, PF, *sorted((s * XH, s * XF)), 'zy')
        prism(g, PL, *sorted((s * XF, s * (XF + 0.008))), 'zy')
        with g.lvl(2):
            nut_line(g, (s * (XF + 0.008), YFT - 0.035, ZFT1 + 0.30), (s * (XF + 0.008), YFT - 0.035, ZFT0 - 0.45), 30, (s, 0, 0), 0.016)
        # çamurluk altı payandaları (sponson yanına kaynaklı üçgen sac)
        with g.lvl(1):
            for zz in (1.75, 0.80, -0.15, -1.10, -2.05, -2.95):
                prism(g, [(s * XH, YFT - 0.014), (s * 1.42, YFT - 0.014), (s * XH, YFT - 0.075)], zz - 0.004, zz + 0.004, 'xy')
    # kaynak dikişleri
    with g.lvl(1):
        for s in (1, -1):
            weld(g, [(s * XH, YD, ZDF - 0.01), (s * XH, YD, ZE0)])
            weld(g, [(s * XH, YE, ZE0), (s * XH, YE, ZE1)])
            weld(g, [(s * XH, YS, ZSF), (s * XH, YD - 0.008, ZDF - 0.01)])
            weld(g, [(s * XH, YE, ZE1), (s * XH, YS, ZSR)])
            weld(g, [(s * XL, YB + 0.002, ZBF), (s * XL, YNS, ZNS)])
            weld(g, [(s * XL, YRS, ZRS), (s * XL, YB + 0.002, ZRB)])
        weld(g, [(-XH, YD - 0.008, ZDF - 0.01), (XH, YD - 0.008, ZDF - 0.01)])
        weld(g, [(-XL, YNS, ZNS), (XL, YNS, ZNS)])
        weld(g, [(-XL, YB + 0.002, ZBF), (XL, YB + 0.002, ZBF)])
        weld(g, [(-XH, YE, ZE1), (XH, YE, ZE1)])
        weld(g, [(-XL, YRS, ZRS), (XL, YRS, ZRS)])
        weld(g, [(-XL, YB + 0.002, ZRB), (XL, YB + 0.002, ZRB)])
    # tavan cıvata sıraları (kule halkasının dış çevresi, ön güverte kenarı)
    with g.lvl(2):
        for k in range(28):
            a = 360.0 * (k + 0.5) / 28
            p = azp(RH + 0.035, a, YD)
            if abs(p[0]) < XH - 0.02 and ZE0 + 0.02 < p[2] < ZDF - 0.02:
                nut(g, p, (0, 1, 0), 0.02)
        nut_line(g, (-0.95, YD, ZDF - 0.03), (0.95, YD, ZDF - 0.03), 12, (0, 1, 0), 0.017)


# ================================================================ YÜRÜYÜŞ TAKIMI
def track_nodes(zi):
    """Döngü (saat yönünün tersi: altta öne, üstte arkaya): arkada dişli, beş tekerlek, önde gergi, üç makara."""
    e = SPEC.ein
    n = [((SPZ, SPY), SPR, 0.0)]
    for z in RWZ[::-1]:
        n.append(((z, RWY), RWR + e, 0.0))
    n.append(((zi, IDY), IDR + e, 0.02))
    for z, sg in zip(RRZ, (0.012, 0.012, 0.03)):
        n.append(((z, RRY), RRR + e, sg))
    return n


IDZ, _NODES, _PTS = None, None, None


def loop_pins():
    global IDZ, _NODES, _PTS
    if _PTS is None:
        IDZ, _NODES, _PTS = fit_loop(track_nodes, N_SHOES, SPEC.pitch, IDZ0, span=0.25)
    return resample(_PTS, N_SHOES, 0.37)


AX0, AX1 = 1.04, 1.088     # kol düzlemi (yarı en)


def arm(g, s, pv, wh, w0=0.11, w1=0.095, ft=0.018):
    """Burulma çubuğu kolu (önde mafsal, arkada teker: M41'de beş kolun hepsi), göbek mili, mafsal yatağı ve flanşı (ft)."""
    with g.lvl(1):
        P0, P1 = Vector(pv), Vector(wh)
        u = (P1 - P0).normalized()
        nrm = Vector((-u.y, u.x))
        poly = [tuple(P0 + nrm * w0 / 2), tuple(P1 + nrm * w1 / 2), tuple(P1 - nrm * w1 / 2), tuple(P0 - nrm * w0 / 2)]
        prism(g, poly, *sorted((s * AX0, s * AX1)), 'zy')
        cyl(g, (s * (AX0 + AX1) / 2, P1.y, P1.x), 0.072, AX1 - AX0 + 0.012, 'x', n=16)
        cyl(g, (s * (AX1 + 1.136) / 2, P1.y, P1.x), 0.062, 1.136 - AX1, 'x', n=16, caps=False)
        cyl(g, (s * (XL + AX1) / 2, P0.y, P0.x), 0.078, AX1 - XL, 'x', n=16)
        cyl(g, (s * (XL + ft / 2), P0.y, P0.x), 0.12, ft, 'x', n=20)
    with g.lvl(2):
        nut_ring(g, (s * (XL + ft), P0.y, P0.x), (s, 0, 0), 0.098, 6, 0.02)
        grease(g, (s * AX1, P0.y + 0.03, P0.x), (s, 0, 0), 0.008)


def running_gear(g, pins):
    sph = sprocket_phase(pins, (SPZ, SPY), SPR)
    for s in (1, -1):
        xc = s * TX
        track(g, xc, s, pins, SPEC)
        for i, z in enumerate(RWZ):
            road_wheel(g, xc, z, RWY, s, R=RWR, w=RWW, gap=RWG, nuts=10)
            pz = z + 0.32
            arm(g, s, (pz, 0.60), (z, RWY))
            # tampon: kolun üstünde, mafsala yakın gövdeye bağlı dökme yuva ve lastik
            bz = z + 0.24
            with g.lvl(1):
                boxr(g, *sorted((s * XL, s * 1.07)), 0.672, 0.735, bz - 0.055, bz + 0.055, bev=0.006)
                cyl(g, (s * 1.035, 0.645, bz), 0.032, 0.06, 'y', BLACK_C, RUBBER, n=10)
            # amortisör (çift etkili): 1., 2. ve 5. kolda (afvdatabase M41)
            if i in (0, 1, 4):
                t = 0.45
                lo = (s * 1.064, RWY + (0.60 - RWY) * t, z + (pz - z) * t)
                hz = z - 0.22
                hi_ = (s * 1.064, 0.93, hz)
                strut_static(g, lo, hi_, 0.032, eye=0.03, lvl=1)
                with g.lvl(1):
                    boxr(g, *sorted((s * XL, s * 1.09)), 0.90, 0.96, hz - 0.04, hz + 0.04, bev=0.005)
        # üst makaralar (gövde yanındaki dökme ayaklarda)
        for z in RRZ:
            roller(g, xc, z, RRY, s, R=RRR, w=0.08, gap=0.085)
            with g.lvl(1):
                boxr(g, *sorted((s * XL, s * 1.16)), RRY - 0.055, RRY + 0.055, z - 0.05, z + 0.05, bev=0.008)
        # arka dişli ve son tahrik yuvası
        cyl(g, (s * (XL + 1.10) / 2, SPY, SPZ), 0.22, 1.10 - XL, 'x', n=24)
        with g.lvl(1):
            cyl(g, (s * (XL + 0.01), SPY, SPZ), 0.26, 0.02, 'x', n=28)
        with g.lvl(2):
            nut_ring(g, (s * 1.10, SPY, SPZ), (s, 0, 0), 0.19, 12, 0.022)
            nut_ring(g, (s * (XL + 0.02), SPY, SPZ), (s, 0, 0), 0.24, 14, 0.022)
        sprocket(g, xc, SPZ, SPY, s, sph, n_teeth=12, r_pitch=SPR, ring_dx=0.12, hub_to=s * 1.10)
        # dengeleyici gergi tekerleği (önde): kısa krank kolu, aşağı kol ve 1. tekerleğin koluna bağ çubuğu
        road_wheel(g, xc, IDZ, IDY, s, R=IDR, w=RWW, gap=RWG, nuts=8)
        cp = (IDZ - 0.05, IDY - 0.17)
        arm(g, s, cp, (IDZ, IDY), w0=0.12, w1=0.10, ft=0.026)
        lv = (cp[0] - 0.06, cp[1] - 0.13)
        p0 = Vector((RWZ[0] + 0.32, 0.60))
        a1 = p0 + (Vector((RWZ[0], RWY)) - p0).normalized() * 0.10
        with g.lvl(1):
            prism(g, [(cp[0] - 0.04, cp[1]), (cp[0] + 0.04, cp[1]), (lv[0] + 0.03, lv[1]), (lv[0] - 0.03, lv[1])], *sorted((s * AX0, s * AX1)), 'zy')
            cylp(g, (s * 1.03, lv[1], lv[0]), (s * 1.03, a1.y, a1.x), 0.02, n=8)
            for (pz_, py_) in (lv, (a1.x, a1.y)):
                cyl(g, (s * 1.03, py_, pz_), 0.03, 0.034, 'x', n=10)


# ================================================================ ÖN: kapı, far grupları, çeki kancaları
def front_door(g):
    """Büyük ön kapı (üst ön levhada, üstten menteşeli; RA PD 365406, afv_m42dusterglacis): solda dik denge yayı ve kolu,
    sağda dik tutamak."""
    with g.at(Tr(*gp(0.0, 0.0)) @ MG):
        plate(g, rrect(-0.56, 0.10, 0.56, 0.71, 0.07), [], 0.0, 0.022, 'xy', bev=0.006)
        with g.lvl(1):
            for xx in (-0.34, 0.34):
                hinge(g, (xx, 0.725, 0.03), (1, 0, 0), 0.022, 0.18, 3)
                boxr(g, xx - 0.10, xx + 0.10, 0.70, 0.735, 0.0, 0.026)
            # tutamak (sağ yanda, dik) ve kilit yuvası
            tube(g, [(-0.49, 0.30, 0.022), (-0.51, 0.31, 0.07), (-0.51, 0.47, 0.07), (-0.49, 0.48, 0.022)], 0.011, STEEL_C, STEEL, n=6)
            boxr(g, -0.44, -0.38, 0.36, 0.42, 0.022, 0.034)
            # denge yayı (sol): üstte menteşe kolundan, altta levhadaki ayaktan; içinde çubuk
            boxr(g, 0.58, 0.70, 0.74, 0.80, 0.0, 0.07)
            tube(g, [(0.44, 0.725, 0.05), (0.56, 0.76, 0.06), (0.64, 0.77, 0.06)], 0.014, STEEL_C, STEEL, n=6)
            boxr(g, 0.60, 0.68, 0.24, 0.30, 0.0, 0.06)
            spring(g, (0.64, 0.73, 0.055), (0.64, 0.32, 0.055), 0.04, 0.009, 16, n=6)
            cylp(g, (0.64, 0.75, 0.055), (0.64, 0.29, 0.055), 0.012, STEEL_C, STEEL, n=6)
        with g.lvl(2):
            for xx in (-0.40, -0.28, 0.28, 0.40):
                nut(g, (xx, 0.717, 0.026), (0, 0, 1), 0.016)
            for (xx, yy) in ((0.62, 0.27), (0.66, 0.27), (0.62, 0.78), (0.66, 0.78)):
                nut(g, (xx, yy, 0.06), (0, 0, 1), 0.012)


def _lamp(g, c, r, lens, depth=0.07, ears=3, lvl_ear=1):
    """Yuvarlak lamba gövdesi (ileri bakar: +z): arkası kubbe, ön çerçeve, cam, çerçevede üç kulak (RA PD 365437)."""
    with g.at(Tr(*c)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -depth), (r * 0.55, -depth), (r * 0.86, -depth * 0.72), (r, -depth * 0.32), (r, 0.0), (r * 1.06, 0.004),
                                  (r * 1.06, 0.022), (r * 0.9, 0.026), (0.0, 0.026)], n=20)
        cyl(g, (0, 0, 0.023), r * 0.84, 0.008, 'z', lens, GLASS, n=20)
        with g.lvl(lvl_ear):
            for k in range(ears):
                a = math.pi / 2 + 2 * math.pi * k / ears
                box(g, (r * 1.08 * math.cos(a), r * 1.08 * math.sin(a), 0.012), (0.034, 0.034, 0.016), bev=0.004,
                    M=Matrix.Rotation(a, 4, 'Z'))
        with g.lvl(2):
            for k in range(ears):
                a = math.pi / 2 + 2 * math.pi * k / ears
                nut(g, (r * 1.12 * math.cos(a), r * 1.12 * math.sin(a), 0.020), (0, 0, 1), 0.012)


def headlight_cluster(g, s):
    """Far grubu (RA PD 365437, afv_m42dusterglacis): levhaya kaynaklı açık sac kova, üstündeki dökme ayakta yan yana iki
    yuvarlak lamba (dışta servis farı, içte karartma farı, ikisi de ileri bakar), dışta altta karartma işaret lambası, üstte
    ortada sağ grupta korna, sol grupta karartma sürüş lambası; çevresinde bükme çubuktan ters U koruma."""
    o = s          # dış yan
    with g.at(Tr(*gp(s * 0.84, 0.0)) @ MG):
        # kova: üstü açık sac kutu (ön ve yan duvarlar, taban)
        x0, x1, y0, y1, h = -0.17, 0.17, 0.12, 0.30, 0.13
        boxr(g, x0, x1, y0, y0 + 0.006, 0.0, h)
        boxr(g, x0, x0 + 0.006, y0, y1, 0.0, h)
        boxr(g, x1 - 0.006, x1, y0, y1, 0.0, h)
        boxr(g, x0, x1, y0, y1, h - 0.006, h)
        with g.lvl(1):
            boxr(g, x0 - 0.004, x1 + 0.004, y1 - 0.004, y1 + 0.006, h - 0.01, h + 0.004)
        # lamba ayağı: kovanın üst kenarında enine lama ve iki dikme
        with g.lvl(1):
            boxr(g, -0.15, 0.15, 0.30, 0.33, 0.035, 0.075, STEEL_C, STEEL, bev=0.004)
            for xx in (-0.085, 0.085):
                boxr(g, xx - 0.02, xx + 0.02, 0.32, 0.36, 0.04, 0.10, STEEL_C, STEEL, bev=0.004)
        with g.lvl(2):
            for xx in (-0.13, -0.04, 0.04, 0.13):
                nut(g, (xx, 0.315, 0.075), (0, 0, 1), 0.012)
        # koruma: bükme çubuk (iki ayak tabanda, üstte yuvarlatılmış köşeler), levhadan 0,20 yüksekte
        R_, hg = 0.013, 0.20
        X, Y0, Y1, rc = 0.235, 0.12, 0.74, 0.07
        pts = [(-X, Y0, 0.0), (-X, Y0, hg * 0.7), (-X, Y0 + 0.03, hg)]
        for k in range(5):
            a = math.pi / 2 * k / 4
            pts.append((-X + rc - rc * math.cos(a), Y1 - rc + rc * math.sin(a), hg))
        for k in range(5):
            a = math.pi / 2 * k / 4
            pts.append((X - rc + rc * math.sin(a), Y1 - rc + rc * math.cos(a), hg))
        pts += [(X, Y0 + 0.03, hg), (X, Y0, hg * 0.7), (X, Y0, 0.0)]
        tube(g, pts, R_, None, PAINT, n=8)
        with g.lvl(1):
            for xx in (-X, X):
                boxr(g, xx - 0.028, xx + 0.028, Y0 - 0.028, Y0 + 0.028, 0.0, 0.008)
    # lambalar (ileri bakar): dışta servis farı (açık cam), içte karartma farı (koyu cam)
    for (dx, lens) in ((0.085, LAMP), (-0.085, 0x161816)):
        _lamp(g, gp(s * 0.84 + o * dx, 0.46, 0.12), 0.078, lens)
    # karartma işaret lambası (dışta, kovanın üst kenarında)
    with g.lvl(1):
        c = Vector(gp(s * 0.84 + o * 0.20, 0.34, 0.07))
        box(g, tuple(c), (0.075, 0.06, 0.07), bev=0.008)
        box(g, tuple(c + Vector((0, 0.004, 0.036))), (0.045, 0.014, 0.004), 0x8A7E66, GLASS)
        cylp(g, gp(s * 0.84 + o * 0.20, 0.30, 0.0), tuple(c), 0.01, n=6)
    # üstte ortada: sağda korna (çan ağızlı), solda karartma sürüş lambası (siperlikli)
    if s < 0:
        c = Vector(gp(s * 0.84, 0.62, 0.11))
        with g.at(Tr(*c)):
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.06), (0.035, -0.06), (0.04, -0.03), (0.062, 0.01), (0.068, 0.03), (0.06, 0.034), (0.02, 0.004),
                                      (0.0, 0.004)], n=16)
            with g.lvl(2):
                nut_ring(g, (0, 0, 0.032), (0, 0, 1), 0.05, 6, 0.008)
    else:
        _lamp(g, gp(s * 0.84, 0.64, 0.11), 0.068, 0x2A2A26, depth=0.06)
        with g.lvl(1):
            c = Vector(gp(s * 0.84, 0.64, 0.11)) + Vector((0, 0.06, 0.035))
            box(g, tuple(c), (0.13, 0.008, 0.05), bev=0.003, M=Matrix.Rotation(rad(-20), 4, 'X'))
    with g.lvl(1):
        cylp(g, gp(s * 0.84, 0.56, 0.0), gp(s * 0.84, 0.60, 0.07), 0.018, n=8)


def front(g):
    front_door(g)
    for s in (1, -1):
        headlight_cluster(g, s)
        # çeki kancası (üst ön levhanın altında, burnun iki yanında)
        p = Vector(gp(s * 0.62, 0.07))
        with g.at(basis(p, GN, GU)):
            boxr(g, -0.08, 0.08, -0.06, 0.07, 0.0, 0.035, bev=0.006)
            for dx in (-0.05, 0.05):
                boxr(g, dx - 0.013, dx + 0.013, -0.05, 0.06, 0.035, 0.12, bev=0.004)
            cyl(g, (0, 0.0, 0.09), 0.018, 0.14, 'x', STEEL_C, STEEL, n=8)
            torus(g, (0, -0.03, 0.14), (1, 0, 0), 0.055, 0.018, STEEL_C, STEEL, n=12, m=6, lvl=1, a0=rad(-200), a1=rad(60))
        # kaldırma gözü (üst ön levhanın üst köşesi)
        with g.lvl(1):
            c = Vector(gp(s * 1.02, 0.74))
            box(g, tuple(c + GN * 0.012), (0.10, 0.12, 0.024), M=Matrix.Rotation(math.atan2(GU.z, GU.y), 4, 'X'))
            torus(g, tuple(c + GN * 0.06), (1, 0, 0), 0.045, 0.015, n=12, m=6)
        # alt ön levhada iki çeki gözü
        p = Vector(npt(s * 0.40, 0.26))
        with g.at(basis(p, NN, NU)), g.lvl(1):
            boxr(g, -0.05, 0.05, -0.04, 0.04, 0.0, 0.025, bev=0.004)
            torus(g, (0, 0.0, 0.05), (1, 0, 0), 0.035, 0.013, STEEL_C, STEEL, n=10, m=6)
        with g.lvl(2):
            nut_line(g, npt(s * 0.20, 0.06, 0.0), npt(s * 0.86, 0.06, 0.0), 6, tuple(NN), 0.018)


# ================================================================ ÇAMURLUK SANDIKLARI (iki sıra) VE DONANIM
ZB0, ZB1 = -1.24, 1.40        # üst sıra (afv m42top11: kulenin önünden hava filtresine)
YB1, YB2 = 1.585, 1.90
XB0, XB1 = 1.135, 1.60
NLID = 3                      # üç kapak (her birinde iki gömme kulp)
ZM0, ZM1 = -3.32, -2.40       # susturucu korumasının arka ve ön ucu
YM = 1.66                     # koruma üstü
YT = 1.71                     # alet rafındaki aletlerin yüksekliği


def _shield_handle(g, c, normal, up, w=0.09, h=0.09):
    """Kalkan biçimli gömme kulp (RA PD 133876): koyu çukur, içinde yatık tutamak."""
    nrm = Vector(normal).normalized()
    upv = Vector(up).normalized()
    sv = upv.cross(nrm)
    C = Vector(c) + nrm * 0.0009
    shp = [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h * 0.05), (0.0, -h / 2), (-w / 2, -h * 0.05)]
    quad(g, [tuple(C + sv * u + upv * v) for (u, v) in shp], tuple(nrm), 0x1C1C1A, BLACK)
    a = C + nrm * 0.006 + upv * (h * 0.1)
    cylp(g, tuple(a - sv * (w * 0.33)), tuple(a + sv * (w * 0.33)), 0.007, STEEL_C, STEEL, n=6)


def fender_boxes(g, s):
    """Üst sıra: cephane sandıkları, üç kapak (dış kenarda menteşeli, açılınca dışa sarkar; iç kenara yakın iki gömme kulp:
    RA PD 133876/77, afv m42top11). Alt sıra: sağda altı kapaklı sandık (kalkan biçimli gömme kulplar), solda üç açık bölme
    (kapak eklemlerinde dikmeler, içinde yatık temizleme çubukları)."""
    x0, x1 = sorted((s * XB0, s * XB1))
    xo, xi = s * XB1, s * XB0
    closed = s < 0
    boxr(Drop(g, UP, DOWN) if closed else Drop(g, UP), x0, x1, YB1, YB2 - 0.012, ZB0, ZB1, bev=0.006)
    L = (ZB1 - ZB0) / NLID
    for k in range(NLID):
        z0, z1 = ZB0 + k * L + 0.003, ZB0 + (k + 1) * L - 0.003
        # kapağın altı atılır: seyreltmede ince kapağın iki yüzü çakışınca üst yüz siliniyor, kapak orta görünüşte yok oluyordu
        boxr(Drop(g, DOWN), *sorted((s * (XB0 - 0.004), s * (XB1 + 0.008))), YB2 - 0.012, YB2, z0, z1, bev=0.005)
        with g.lvl(1):
            zm = (z0 + z1) / 2
            boxr(g, *sorted((xi + s * 0.03, xo - s * 0.03)), YB2, YB2 + 0.006, zm - 0.015, zm + 0.015, bev=0.002)
            for zz in (z0 + 0.16, z1 - 0.16):
                _shield_handle(g, (xi + s * 0.085, YB2, zz), (0, 1, 0), (-s, 0, 0))
        with g.lvl(2):
            for zz in (z0 + 0.14, z1 - 0.14):
                hinge(g, (s * (XB1 + 0.004), YB2 + 0.004, zz), (0, 0, 1), 0.008, 0.12, 3)
    with g.lvl(1):
        weld(g, [(xo, YB1, ZB0), (xo, YB2 - 0.012, ZB0)])
        weld(g, [(xo, YB1, ZB1), (xo, YB2 - 0.012, ZB1)])
    if closed:
        # alt sıra kapalı: altı kapak dış yüzde (aşağıdan menteşeli)
        boxr(Drop(g, UP, DOWN), x0, x1, YFT, YB1, ZB0, ZB1)
        L6 = (ZB1 - ZB0) / 6
        for k in range(6):
            z0, z1 = ZB0 + k * L6 + 0.004, ZB0 + (k + 1) * L6 - 0.004
            zc = (z0 + z1) / 2
            boxr(g, *sorted((xo, xo + s * 0.008)), YFT + 0.02, YB1 - 0.02, z0, z1, bev=0.004)
            with g.lvl(1):
                _shield_handle(g, (xo + s * 0.008, 1.495, zc), (s, 0, 0), (0, 1, 0))
            with g.lvl(2):
                for zz in (z0 + 0.09, z1 - 0.09):
                    hinge(g, (xo + s * 0.012, YFT + 0.024, zz), (0, 0, 1), 0.007, 0.08, 2)
        # temizleme çubukları demeti (üst sıranın dış yüzünde, iki kayışla) ve üst kenarda çekme halatı (iki ucu gözlü)
        with g.lvl(1):
            for k in range(4):
                yy = 1.69 + 0.028 * (k % 2)
                xx = xo + s * (0.018 + 0.026 * (k // 2))
                cylp(g, (xx, yy, -1.20), (xx, yy, -0.12), 0.012, WOOD_C if k == 0 else STEEL_C, K.WOOD if k == 0 else STEEL, n=6)
            for zz in (-1.02, -0.30):
                boxr(g, *sorted((xo, xo + s * 0.07)), 1.665, 1.735, zz - 0.02, zz + 0.02, LEATHER_C, LEATHER)
            xr = xo + s * 0.022
            cable(g, (xr, 1.865, -0.40), (xr, 1.865, 1.26), 0.012, 0.014, STEEL_C, STEEL, n=6, steps=20)
            for zz in (-0.40, 1.26):
                torus(g, (xr, 1.865, zz + (0.05 if zz > 0 else -0.05)), (1, 0, 0), 0.045, 0.012, STEEL_C, STEEL, n=12, m=5)
            for zz in (0.12, 0.84):
                boxr(g, *sorted((xo, xo + s * 0.04)), 1.835, 1.895, zz - 0.015, zz + 0.015, STEEL_C, STEEL)
    else:
        # alt sıra açık: uç duvarları, kapak eklemlerinde dikmeler ve bölmeler, dış kenarda alçak bordür
        for zz in (ZB0, ZB1):
            boxr(g, x0, x1, YFT, YB1, zz - 0.004, zz + 0.004)
        for k in range(1, NLID):
            zz = ZB0 + k * L
            boxr(g, *sorted((xo - s * 0.04, xo)), YFT, YB1, zz - 0.025, zz + 0.025)
            with g.lvl(1):
                boxr(g, x0, x1, YFT, YB1, zz - 0.003, zz + 0.003)
        boxr(g, *sorted((xo - s * 0.006, xo)), YFT, YFT + 0.05, ZB0, ZB1)
        with g.lvl(1):
            for k in range(NLID):
                za, zb = ZB0 + k * L + 0.07, ZB0 + (k + 1) * L - 0.07
                xx = s * (XB0 + 0.10 + 0.07 * k)
                cylp(g, (xx, YFT + 0.025, za), (xx + s * 0.08, YB1 - 0.06, zb), 0.012, WOOD_C if k == 1 else STEEL_C,
                     K.WOOD if k == 1 else STEEL, n=6)
    # ön köşe sandığı (üst sıranın önünde, alçak, kapaklı)
    zc0, zc1 = 1.46, 1.92
    boxr(Drop(g, UP), *sorted((s * 1.15, s * 1.58)), YFT, 1.53, zc0, zc1, bev=0.008)
    boxr(Drop(g, DOWN), *sorted((s * 1.146, s * 1.588)), 1.53, 1.545, zc0 - 0.006, zc1 + 0.006, bev=0.005)
    with g.lvl(1):
        tube(g, [(s * 1.588, 1.50, zc0 + 0.14), (s * 1.62, 1.50, zc0 + 0.16), (s * 1.62, 1.50, zc1 - 0.16), (s * 1.588, 1.50, zc1 - 0.14)], 0.009,
             STEEL_C, STEEL, n=6)
        for zz in (zc0 + 0.08, zc1 - 0.08):
            box(g, (s * 1.592, 1.515, zz), (0.012, 0.04, 0.035), STEEL_C, STEEL)
    with g.lvl(2):
        hinge(g, (s * 1.16, 1.551, (zc0 + zc1) / 2), (0, 0, 1), 0.008, 0.34, 3)


def air_cleaner(g, s):
    """Ana motor hava filtresi (çamurlukta, kulenin arkasında): tambur, kelepçe bantları, üst kapak, gövdeye çıkış hortumu."""
    x, z = s * 1.37, -1.53
    lathe(g, (x, YFT, z), 'y', [(0.0, 0.0), (0.205, 0.0), (0.22, 0.02), (0.22, 0.42), (0.205, 0.45), (0.16, 0.50), (0.0, 0.51)], n=28)
    with g.lvl(1):
        torus(g, (x, YFT + 0.32, z), 'y', 0.222, 0.012, n=28, m=6)
        torus(g, (x, YFT + 0.08, z), 'y', 0.222, 0.010, n=28, m=6)
        box(g, (x, YFT + 0.32, z - 0.226), (0.05, 0.035, 0.03), STEEL_C, STEEL, bev=0.004)
        cyl(g, (x, YFT + 0.525, z), 0.05, 0.03, 'y', n=12)
        # çıkış hortumu (gövde yanına) ve kelepçeleri
        cylp(g, (s * 1.20, YFT + 0.25, z), (s * 1.10, YFT + 0.25, z), 0.07, BLACK_C, RUBBER, n=14, pat=P_THREAD)
        for xx in (1.18, 1.13):
            torus(g, (s * xx, YFT + 0.25, z), (1, 0, 0), 0.072, 0.008, STEEL_C, STEEL, n=14, m=5)
        # ayak bantları (çamurluğa)
        for dz in (-0.16, 0.16):
            boxr(g, *sorted((x - s * 0.24, x + s * 0.24)), YFT, YFT + 0.012, z + dz - 0.02, z + dz + 0.02)
    g.oil.append(((x, YFT, z), 0.30))


def tool_rack(g):
    """Alet rafı (sol çamurlukta, hava filtresinin arkası ile susturucu korumasının üstü; afv m42top11): önde çamurluğa basan,
    arkada korumanın üstündeki iki ayak; kürek, balta, kazma sapı, levye; brandadan kayışlarla."""
    xc = 1.37
    with g.lvl(1):
        for xx in (xc - 0.17, xc + 0.17):
            boxr(g, xx - 0.012, xx + 0.012, YFT, YT - 0.03, -1.92, -1.88)
        boxr(g, xc - 0.19, xc + 0.19, YT - 0.035, YT - 0.02, -1.93, -1.87)
        boxr(g, xc - 0.19, xc + 0.19, YM + 0.012, YT - 0.02, -2.88, -2.82)
    # kürek: sap ve ağız
    cylp(g, (xc - 0.12, YT, -1.82), (xc - 0.12, YT, -2.44), 0.017, WOOD_C, K.WOOD, n=8)
    with g.lvl(1):
        hexa(g, [(xc - 0.20, YT - 0.006, -2.44), (xc - 0.04, YT - 0.006, -2.44), (xc - 0.04, YT + 0.002, -2.44), (xc - 0.20, YT + 0.002, -2.44),
                 (xc - 0.17, YT - 0.006, -2.70), (xc - 0.07, YT - 0.006, -2.70), (xc - 0.07, YT + 0.002, -2.70), (xc - 0.17, YT + 0.002, -2.70)],
             STEEL_C, STEEL)
    # balta: sap ve baş
    cylp(g, (xc + 0.02, YT, -1.82), (xc + 0.02, YT, -2.62), 0.016, WOOD_C, K.WOOD, n=8)
    with g.lvl(1):
        hexa(g, [(xc - 0.02, YT - 0.015, -2.56), (xc + 0.09, YT - 0.015, -2.56), (xc + 0.09, YT + 0.015, -2.56), (xc - 0.02, YT + 0.015, -2.56),
                 (xc - 0.02, YT - 0.015, -2.66), (xc + 0.07, YT - 0.015, -2.66), (xc + 0.07, YT + 0.015, -2.66), (xc - 0.02, YT + 0.015, -2.66)],
             STEEL_C, STEEL)
    # kazma sapı ve levye
    cylp(g, (xc + 0.09, YT, -1.84), (xc + 0.09, YT, -2.76), 0.018, WOOD_C, K.WOOD, n=8, r2=0.022)
    cylp(g, (xc + 0.15, YT, -1.80), (xc + 0.15, YT, -2.96), 0.013, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for zz in (-1.90, -2.85):
            box(g, (xc, YT + 0.022, zz), (0.40, 0.006, 0.03), CANVAS_C, CANVAS)
            box(g, (xc + 0.18, YT + 0.024, zz), (0.012, 0.004, 0.034), BRIGHT_C, BRIGHT)


def muffler_box(g, s):
    """Susturucu koruması (arka köşede, çamurlukta; afv m42dustermuffler, m42rear, m42rear5): dış yüzü eğik sac kutu, üstte
    kapak levhası; arka yüzde yuvarlatılmış açıklık, içinden egzoz borusu arkaya çıkar, altında saptırıcı kaşık. Sağda üstte
    yardımcı jeneratörün susturucusu (M42A1, RA PD 365346): iki bantla ayaklarda, esnek borusu güverte kenarından gelir, çıkış
    borusu arkada aşağı-dışa kıvrılır."""
    xi_, xt, xb = s * 1.14, s * 1.54, s * 1.60
    z0, z1 = ZM0, ZM1
    sec = [(xi_, YFT), (xb, YFT), (xb, YFT + 0.06), (xt, YM), (xi_, YM)]
    # gövdenin ve arka levhanın üstü atılır, üst levha düzey 0'da ve altsız (uzak görünüşte gizli üst yüz kara kalmasın)
    prism(Drop(g, DOWN, (0, 0, -1), UP), sec, z0 + 0.12, z1, 'xy', bev=0.008)
    ha, hb = sorted((s * 1.25, s * 1.50))
    hole = rrect(ha, 1.37, hb, 1.58, 0.06, 4)
    plate(Drop(g, (0, 0, 1), UP), sec, [hole[::-1]], z0, z0 + 0.12, 'xy', bev=0.006)
    ox, oy = s * 1.375, 1.475
    quad(g, [(ha, 1.37, z0 + 0.119), (hb, 1.37, z0 + 0.119), (hb, 1.58, z0 + 0.119), (ha, 1.58, z0 + 0.119)], (0, 0, -1), 0x1C1A18, STEEL)
    boxr(Drop(g, DOWN), *sorted((xi_ - s * 0.004, xt + s * 0.012)), YM, YM + 0.012, z0 - 0.004, z1 + 0.004, bev=0.004)
    with g.lvl(1):
        for zz in (z0 + 0.22, z1 - 0.20):
            boxr(g, *sorted((xi_ - s * 0.006, xt + s * 0.014)), YM + 0.012, YM + 0.02, zz - 0.022, zz + 0.022)
        weld(g, [(xb, YFT + 0.06, z0 + 0.02), (xb, YFT + 0.06, z1 - 0.02)], r=0.005)
    with g.lvl(2):
        for zz in (z0 + 0.22, z1 - 0.20):
            nut_line(g, (s * 1.17, YM + 0.02, zz), (s * 1.50, YM + 0.02, zz), 4, (0, 1, 0), 0.015)
        nut_line(g, (s * 1.18, 1.62, z0), (s * 1.50, 1.62, z0), 4, (0, 0, -1), 0.014)
    # egzoz borusu (açıklıkta, arkaya) ve altında saptırıcı kaşık
    cylp(g, (ox, oy, z0 + 0.12), (ox, oy, z0 - 0.07), 0.064, STEEL_C, STEEL, n=16)
    lathe(g, (ox, oy, z0 - 0.07), 'z', [(0.064, 0.0), (0.068, -0.004), (0.068, -0.016), (0.054, -0.016), (0.054, 0.0)], 0x221E1A, STEEL, n=16,
          closed=True)
    cyl(g, (ox, oy, z0 - 0.074), 0.054, 0.002, 'z', 0x0E0D0C, BLACK, n=16)
    with g.lvl(1):
        lathe(g, (ox, oy, z0 - 0.17), 'z', [(0.088, 0.0), (0.096, 0.0), (0.096, 0.155), (0.088, 0.155)], STEEL_C, STEEL, n=8, closed=True,
              a0=math.pi * 1.08, a1=math.pi * 1.92)
    if s < 0:
        # yardımcı jeneratör susturucusu (M42A1): iki bant, ayaklar (önde çamurluğa, arkada koruma üstüne), çıkış borusu arkada
        xa, ya = -1.37, 1.75
        za0, za1 = -3.06, -2.12
        # gövde, bantlar ve ayaklar araç boyasında (müze fotoğrafı afv m42dustermuffler); ısı ve is boya kancasında
        cyl(g, (xa, ya, (za0 + za1) / 2), 0.072, za1 - za0, 'z', None, PAINT, n=16, bev=0.014)
        with g.lvl(1):
            for zz in (za0 + 0.22, za1 - 0.22):
                torus(g, (xa, ya, zz), 'z', 0.075, 0.009, None, PAINT, n=16, m=5)
                ybase = YM + 0.012 if zz < ZM1 else YFT
                for dx in (-0.05, 0.05):
                    boxr(g, xa + dx - 0.01, xa + dx + 0.01, ybase, ya - 0.055, zz - 0.016, zz + 0.016)
                box(g, (xa - 0.085, ya, zz), (0.02, 0.03, 0.03), None, PAINT, bev=0.003)
            tube(g, [(xa, ya, za0 + 0.02), (xa, ya, za0 - 0.06), (xa - 0.05, ya - 0.01, za0 - 0.12), (xa - 0.15, ya - 0.04, za0 - 0.16),
                     (xa - 0.23, ya - 0.09, za0 - 0.18)], 0.024, STEEL_C, STEEL, n=10)
            lathe(g, (xa - 0.23, ya - 0.09, za0 - 0.18), (-0.84, -0.53, -0.21), [(0.024, 0.0), (0.027, 0.008), (0.02, 0.008), (0.018, 0.0)],
                  0x1A1816, STEEL, n=10, closed=True)
            # esnek egzoz borusu: susturucunun önünden güverte kenarına, oradan egzoz siperliğine (RA PD 365346)
            tube(g, [(xa, ya, za1 - 0.02), (xa, ya, za1 + 0.08), (xa + 0.13, YE + 0.10, za1 + 0.26), (-1.035, YE + 0.05, -1.78),
                     (-1.035, YE + 0.05, -1.66)], 0.024, STEEL_C, STEEL, n=10, pat=P_THREAD)
            boxr(g, -1.065, -1.005, YE, YE + 0.035, -1.742, -1.718, STEEL_C, STEEL)
        # egzoz siperliği (güverte kenarında üçgen sac kutu)
        prism(Drop(g, DOWN), [(-1.10, YE), (-0.98, YE), (-1.10, YE + 0.14)], -1.70, -1.54, 'xy', bev=0.006)
        g.oil.append(((-1.04, YE, -1.62), 0.16))


def hatch(g, x, z, side):
    """Sürücü / komutan kapağı: yükseltilmiş çerçeve, yana açılan kapak, kapakta döner periskop ve kafesli koruması,
    tutamak, menteşe."""
    y0 = YD
    lathe(g, (x, y0, z), 'y', [(0.25, 0.0), (0.29, 0.0), (0.29, 0.03), (0.276, 0.04), (0.25, 0.04)], n=32, closed=True)
    # kapak altsız (gizli alt yüz seyreltmede üste çıkıp kapağı karartıyordu)
    lathe(g, (x, y0, z), 'y', [(0.0, 0.085), (0.17, 0.08), (0.23, 0.07), (0.248, 0.058), (0.248, 0.04)], n=32)
    pz = z + 0.10
    with g.lvl(1):
        cyl(g, (x, y0 + 0.10, pz), 0.07, 0.03, 'y', n=18)
        box(g, (x, y0 + 0.16, pz), (0.16, 0.10, 0.08), bev=0.01)
        box(g, (x, y0 + 0.165, pz + 0.041), (0.12, 0.05, 0.004), GLW, GLASS)
        # kafes: dört dikme, üst çerçeve, önde ara çubuk
        R_ = 0.011
        xs, zs = (x - 0.13, x + 0.13), (pz - 0.10, pz + 0.12)
        for xx in xs:
            for zz in zs:
                cylp(g, (xx, y0 + 0.08, zz), (xx, y0 + 0.26, zz), R_, n=6)
        for zz in zs:
            cylp(g, (xs[0], y0 + 0.26, zz), (xs[1], y0 + 0.26, zz), R_, n=6)
        for xx in xs:
            cylp(g, (xx, y0 + 0.26, zs[0]), (xx, y0 + 0.26, zs[1]), R_, n=6)
        cylp(g, (xs[0], y0 + 0.17, zs[1]), (xs[1], y0 + 0.17, zs[1]), R_ * 0.8, n=6)
        tube(g, [(x - 0.07, y0 + 0.085, z - 0.12), (x - 0.06, y0 + 0.12, z - 0.13), (x + 0.06, y0 + 0.12, z - 0.13), (x + 0.07, y0 + 0.085, z - 0.12)],
             0.01, STEEL_C, STEEL, n=6)
    mx = x + side * 0.28
    with g.lvl(1):
        cylp(g, (mx, y0, z - 0.04), (mx, y0 + 0.12, z - 0.04), 0.034, n=12)
        box(g, (mx - side * 0.05, y0 + 0.07, z - 0.04), (0.10, 0.035, 0.05), bev=0.008)
    with g.lvl(2):
        for k in range(10):
            a = 2 * math.pi * (k + 0.5) / 10
            nut(g, (x + 0.27 * math.sin(a), y0 + 0.04, z + 0.27 * math.cos(a)), (0, 1, 0), 0.016)


def grille(g, x0, x1, z0, z1, n, y0, frame_h=0.022, slat=0.0075):
    """Panjurlu ızgara: çerçeve, koyu dip, eğik panjur çubukları (enine)."""
    t = 0.024
    boxr(g, x0, x1, y0, y0 + frame_h, z0, z0 + t)
    boxr(g, x0, x1, y0, y0 + frame_h, z1 - t, z1)
    boxr(g, x0, x0 + t, y0, y0 + frame_h, z0 + t, z1 - t)
    boxr(g, x1 - t, x1, y0, y0 + frame_h, z0 + t, z1 - t)
    quad(g, [(x0 + t, y0 + 0.005, z0 + t), (x1 - t, y0 + 0.005, z0 + t), (x1 - t, y0 + 0.005, z1 - t), (x0 + t, y0 + 0.005, z1 - t)], UP, 0x151515, BLACK)
    with g.lvl(1):
        step = (z1 - z0 - 2 * t) / n
        for k in range(n):
            zz = z0 + t + step * (k + 0.5)
            box(g, ((x0 + x1) / 2, y0 + frame_h * 0.55, zz), (x1 - x0 - 2 * t, slat * 0.6, step * 0.86), M=Matrix.Rotation(rad(35), 4, 'X'))
    with g.lvl(2):
        nut_line(g, (x0 + 0.012, y0 + frame_h, z0 + 0.05), (x0 + 0.012, y0 + frame_h, z1 - 0.05), 6, (0, 1, 0), 0.015)
        nut_line(g, (x1 - 0.012, y0 + frame_h, z0 + 0.05), (x1 - 0.012, y0 + frame_h, z1 - 0.05), 6, (0, 1, 0), 0.015)


def cap(g, x, z, r, hinge_side, y0):
    """Yuvarlak dolum kapağı: kapak düzey 0'da, halka, menteşe, kulp düzey 1."""
    lathe(g, (x, y0, z), 'y', [(0.0, 0.03), (r * 0.7, 0.028), (r, 0.02), (r, 0.004)], n=14)
    with g.lvl(1):
        lathe(g, (x, y0, z), 'y', [(r + 0.012, 0.0), (r + 0.024, 0.0), (r + 0.024, 0.008), (r + 0.012, 0.012)], n=20, closed=True)
        hinge(g, (x + hinge_side * (r + 0.02), y0 + 0.014, z), (0, 0, 1), 0.011, 0.07, 2)
        box(g, (x - hinge_side * (r - 0.01), y0 + 0.034, z), (0.03, 0.012, 0.04), STEEL_C, STEEL)


def deck(g):
    # sürücü (sol) ve komutan (sağ) kapakları
    hatch(g, 0.52, 1.45, 1)
    hatch(g, -0.52, 1.45, -1)
    # motor güvertesi: iki büyük panjurlu ızgara, ortada lama, dolum kapakları, cıvatalı şeritler
    grille(g, 0.06, 0.82, -2.39, -1.32, 18, YE)
    grille(g, -0.82, -0.06, -2.39, -1.32, 18, YE)
    with g.lvl(1):
        boxr(g, -0.06, 0.06, YE, YE + 0.012, -2.39, -1.32)
    cap(g, 0.97, -1.42, 0.08, 1, YE)
    cap(g, -0.97, -1.42, 0.08, -1, YE)
    g.oil.extend([((0.97, YE, -1.42), 0.22), ((-0.97, YE, -1.42), 0.22)])
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.90, YE, -1.30), (s * 0.90, YE, -2.40), 10, (0, 1, 0), 0.016)
            nut_line(g, (s * 1.08, YE, -1.30), (s * 1.08, YE, -2.40), 10, (0, 1, 0), 0.016)
    # kaldırma gözleri (motor güvertesinin arka köşeleri)
    for s in (1, -1):
        with g.lvl(1):
            prism(g, [(ZE1 + 0.02, YE), (ZE1 + 0.16, YE), (ZE1 + 0.12, YE + 0.14), (ZE1 + 0.06, YE + 0.14)], *sorted((s * 1.00, s * 1.024)), 'zy')
            cyl(g, (s * 1.012, YE + 0.115, ZE1 + 0.09), 0.026, 0.03, 'x', 0x111111, BLACK, n=10)
    for s in (1, -1):
        fender_boxes(g, s)
        air_cleaner(g, s)
        muffler_box(g, s)
    tool_rack(g)


# ================================================================ ARKA: eğik güverte, arka levha
def _slope_grille(g, x0, x1, s0, s1, n):
    """Arka eğik güvertede panjurlu ızgara (çerçeve, koyu dip, panjurlar)."""
    with g.at(slope_frame(0.0, 0.0)):
        t = 0.024
        ya, yb = -s1, -s0
        boxr(g, x0, x1, ya, ya + t, 0.0, 0.022)
        boxr(g, x0, x1, yb - t, yb, 0.0, 0.022)
        boxr(g, x0, x0 + t, ya + t, yb - t, 0.0, 0.022)
        boxr(g, x1 - t, x1, ya + t, yb - t, 0.0, 0.022)
        quad(g, [(x0 + t, ya + t, 0.004), (x1 - t, ya + t, 0.004), (x1 - t, yb - t, 0.004), (x0 + t, yb - t, 0.004)], (0, 0, 1), 0x151515, BLACK)
        with g.lvl(1):
            step = (yb - ya - 2 * t) / n
            for k in range(n):
                yy = ya + t + step * (k + 0.5)
                box(g, ((x0 + x1) / 2, yy, 0.012), (x1 - x0 - 2 * t, step * 0.86, 0.0045), M=Matrix.Rotation(rad(-35), 4, 'X'))
        with g.lvl(2):
            nut_line(g, (x0 + 0.012, ya + 0.04, 0.022), (x0 + 0.012, yb - 0.04, 0.022), 4, (0, 0, 1), 0.015)
            nut_line(g, (x1 - 0.012, ya + 0.04, 0.022), (x1 - 0.012, yb - 0.04, 0.022), 4, (0, 0, 1), 0.015)


def rear(g):
    # arka eğik güvertede iki köşe ızgarası (soğutma havası çıkışı) ve sağda roketatar sandığı
    for s in (1, -1):
        xa, xb = sorted((s * 0.52, s * 0.98))
        _slope_grille(g, xa, xb, 0.06, 0.52, 10)
    with g.at(slope_frame(-0.28, 0.30)):
        boxr(Drop(g, (0, 0, -1)), -0.18, 0.18, -0.25, 0.25, 0.0, 0.13, bev=0.01)
        boxr(g, -0.186, 0.186, -0.256, 0.256, 0.13, 0.142, bev=0.005)
        with g.lvl(1):
            for xx in (-0.10, 0.10):
                box(g, (xx, -0.258, 0.11), (0.04, 0.012, 0.035), STEEL_C, STEEL)
        with g.lvl(2):
            hinge(g, (0.0, 0.255, 0.142), (1, 0, 0), 0.008, 0.26, 3)
    # arka eğik güvertenin alt kısmında bakım kapağı (solda; afv m42top11, m42rear5): üstten menteşeli, kulplu, cıvatalı kenar
    with g.at(slope_frame(0.0, 0.0)):
        plate(g, rrect(-0.06, -0.90, 0.62, -0.60, 0.03), [], 0.0, 0.012, 'xy', bev=0.004)
        with g.lvl(1):
            for xx in (0.06, 0.50):
                hinge(g, (xx, -0.592, 0.014), (1, 0, 0), 0.01, 0.10, 2)
            tube(g, [(0.22, -0.865, 0.012), (0.23, -0.865, 0.05), (0.34, -0.865, 0.05), (0.35, -0.865, 0.012)], 0.008, STEEL_C, STEEL, n=6)
        with g.lvl(2):
            nut_line(g, (-0.02, -0.885, 0.012), (0.58, -0.885, 0.012), 6, (0, 0, 1), 0.012)
            nut_line(g, (-0.02, -0.615, 0.012), (0.58, -0.615, 0.012), 6, (0, 0, 1), 0.012)
    # arka levha: lamba grupları (üst köşelerde korumalı), çeki zinciri gözleri, çeki kancası, kaldırma gözleri, telefon kutusu
    for s in (1, -1):
        c = Vector(pp(s * 0.76, 0.56))
        with g.at(Tr(*c)):
            boxr(g, -0.09, 0.09, -0.07, 0.07, -0.06, 0.0, bev=0.008)
            with g.lvl(1):
                box(g, (0, 0.03, -0.062), (0.10, 0.04, 0.004), 0x7A1E1A, GLASS)
                box(g, (0, -0.03, -0.062), (0.10, 0.04, 0.004), 0xB89A5A, GLASS)
                for xx in (-0.11, 0.11):
                    boxr(g, xx - 0.005, xx + 0.005, -0.09, 0.09, -0.16, 0.0)
                boxr(g, -0.115, 0.115, 0.085, 0.095, -0.16, 0.0)
                for xx in (-0.04, 0.04):
                    cylp(g, (xx, -0.09, -0.155), (xx, 0.09, -0.155), 0.006, n=5)
        # çeki zinciri gözleri (alt köşelerde)
        p = Vector(pp(s * 0.56, 0.16))
        with g.at(basis(p, PN, PU)):
            boxr(g, -0.07, 0.07, -0.06, 0.06, 0.0, 0.03, bev=0.005)
            for dx in (-0.045, 0.045):
                boxr(g, dx - 0.012, dx + 0.012, -0.05, 0.05, 0.03, 0.10)
            cyl(g, (0, 0, 0.08), 0.016, 0.13, 'x', STEEL_C, STEEL, n=8)
            with g.lvl(1):
                torus(g, (0, -0.06, 0.10), (1, 0, 0), 0.055, 0.016, STEEL_C, STEEL, n=12, m=6, a0=rad(-120), a1=rad(120))
        # kaldırma gözü (eğik güvertenin alt köşesi)
        with g.lvl(1):
            c = Vector(rp(s * 1.00, 0.62, 0.0))
            prism(g, [(c.z + 0.07, c.y - 0.03), (c.z - 0.07, c.y + 0.05), (c.z - 0.05, c.y + 0.17), (c.z + 0.05, c.y + 0.12)], *sorted((s * 0.99, s * 1.015)), 'zy')
            cyl(g, (s * 1.002, c.y + 0.11, c.z - 0.01), 0.025, 0.03, 'x', 0x111111, BLACK, n=10)
    # çeki kancası (pintle)
    p = Vector(pp(0.0, 0.26))
    with g.at(basis(p, PN, PU)):
        boxr(g, -0.10, 0.10, -0.09, 0.09, 0.0, 0.04, bev=0.006)
        box(g, (0, 0, 0.08), (0.08, 0.10, 0.08), bev=0.012)
        with g.lvl(1):
            torus(g, (0, -0.02, 0.15), (1, 0, 0), 0.05, 0.02, STEEL_C, STEEL, n=12, m=6, a0=rad(-30), a1=rad(210))
            box(g, (0, 0.06, 0.13), (0.03, 0.02, 0.04), STEEL_C, STEEL)
    # piyade telefonu kutusu (sağda, kapaklı)
    p = Vector(pp(-0.40, 0.42))
    with g.at(basis(p, PN, PU)):
        boxr(g, -0.10, 0.10, -0.11, 0.11, 0.0, 0.10, bev=0.01)
        with g.lvl(1):
            boxr(g, -0.104, 0.104, -0.114, 0.114, 0.10, 0.11, bev=0.004)
            box(g, (0, -0.10, 0.115), (0.05, 0.02, 0.01), STEEL_C, STEEL)
        with g.lvl(2):
            hinge(g, (0, 0.112, 0.105), (1, 0, 0), 0.006, 0.14, 2)
    with g.lvl(2):
        nut_line(g, pp(-0.85, 0.66, 0.0), pp(0.85, 0.66, 0.0), 10, tuple(PN), 0.018)


# ================================================================ KULE (dönen): çanak, taban, kalkanlar, iç donanım
RT0, RT1 = 1.068, 1.080     # çanak duvarı iç ve dış yarıçapı
YT0, YTF, YTR = 1.38, 1.40, 2.32   # taban levhası, çanak üst kenarı
YSL = 1.94                  # kalkanların arasındaki ön eşik (namlu açıklığı)
XS0, XS1 = 0.36, 0.66       # kalkanın iç ve dış yüzü (yarı en)
AZS = math.degrees(math.asin(XS0 / RT1))
AZH = math.degrees(math.asin(XS1 / RT1))
YSH0 = 2.02                 # kalkanın ön alt kenarı
YSHT = 2.86                 # kalkan tepesi (TM: kalkan üstü 112,1 in = 2,85)
ZSH_R0, ZSH_R1 = 0.16, 0.22  # kalkanın arka kenarı (alt, üst)


def shield_curve(x):
    zw = math.sqrt(RT1 ** 2 - x ** 2) - 0.004
    return zw, bez((zw, YSH0), (zw, 2.80), (0.34, YSHT), 12) + [(ZSH_R1, YSHT)]


def shields(g):
    """İki nişancı kalkanı (RA PD 365603, 134151): kutu kesitli başlık (ön eğri ve tepe tek levha, iki yan levha), arkası
    açık; yan levhalarda nişangâh mili yatakları; tepede anten ayağı ve çubuk anten."""
    for s in (1, -1):
        xm = s * (XS0 + XS1) / 2
        hw = (XS1 - XS0) / 2
        zw, cv = shield_curve(xm)
        sweep(g, [(xm, y, z) for (z, y) in cv], [(-0.012, -hw), (0.0, -hw), (0.0, hw), (-0.012, hw)], up=(1, 0, 0))
        for (xp, ybot) in ((XS0, YSL), (XS1, YSH0)):
            zwp, cvp = shield_curve(xp)
            poly = [(zwp, ybot)] + [(z - 0.002, y - 0.006) for (z, y) in cvp[1:]] + [(ZSH_R0, ybot)]
            xa = s * xp
            prism(g, poly, *sorted((xa, xa - s * 0.012)), 'zy')
            # nişangâh mili yatağı (muylu ekseninde)
            cyl(g, (s * (xp - 0.006), TY, TZ), 0.048, 0.034, 'x', n=16)
        with g.lvl(1):
            # arka kenarın katlı lamaları
            for xp in (XS0, XS1):
                xa = s * xp
                prism(g, [(ZSH_R0, YSH0), (ZSH_R1, YSHT - 0.012), (ZSH_R1 + 0.03, YSHT - 0.012), (ZSH_R0 + 0.03, YSH0)], *sorted((xa, xa - s * 0.02)), 'zy')
        with g.lvl(2):
            for xp in (XS0, XS1):
                nut_line(g, (s * xp, YSH0 + 0.04, ZSH_R0 + 0.05), (s * xp, YSH0 + 0.04, shield_curve(xp)[0] - 0.05), 6, (s, 0, 0), 0.015)
                nut_ring(g, (s * (xp + 0.011), TY, TZ), (s, 0, 0), 0.036, 4, 0.01)
        # anten ayağı ve anten (kalkan tepesinin arka dış köşesi)
        ax_, az_ = s * 0.58, 0.30
        cyl(g, (ax_, YSHT + 0.025, az_), 0.04, 0.05, 'y', n=14)
        with g.lvl(1):
            spring(g, (ax_, YSHT + 0.05, az_), (ax_, YSHT + 0.17, az_), 0.022, 0.006, 9, n=5)
            cyl(g, (ax_, YSHT + 0.19, az_), 0.02, 0.04, 'y', BLACK_C, BLACK, n=10)
            cylp(g, (ax_, YSHT + 0.21, az_), (ax_, YSHT + 1.70, az_), 0.0065, BLACK_C, BLACK, n=6, r2=0.0035)
        with g.lvl(2):
            nut_ring(g, (ax_, YSHT, az_), (0, 1, 0), 0.032, 4, 0.012)


def hood_fittings(g):
    """Kalkanların içi: solda sandık (RA PD 134151), sağda nişangâh bağlama levhası ve M38 hesaplayıcı (RA PD 365407,
    afv_m42sight): taban silindiri, flanş, kubbe (üstte yarık), iki yanda tırtıllı halkalar, arkada dişli kutusu ve el çarkı."""
    # sol kalkan: sandık (arka yüzde tutamak, üstte iki mandal), yan levhalara iki köşebentle
    x0, x1, y0, y1, z0, z1 = 0.374, 0.634, 2.26, 2.58, 0.20, 0.62
    boxr(g, x0, x1, y0, y1, z0, z1, bev=0.01)
    with g.lvl(1):
        boxr(g, x0 - 0.003, x1 + 0.003, y1, y1 + 0.012, z0 - 0.004, z1 + 0.004, bev=0.004)
        tube(g, [(0.46, y0 + 0.16, z0), (0.47, y0 + 0.16, z0 - 0.04), (0.54, y0 + 0.16, z0 - 0.04), (0.55, y0 + 0.16, z0)], 0.009, STEEL_C, STEEL, n=6)
        for xx in (0.42, 0.59):
            box(g, (xx, y1 - 0.03, z0 - 0.007), (0.035, 0.05, 0.012), STEEL_C, STEEL, bev=0.003)
        for xx in (0.366, 0.642):
            prism(g, [(z0 + 0.02, y0), (z1 - 0.02, y0), (z1 - 0.02, y0 - 0.07)], xx - 0.006, xx + 0.006, 'zy')
    with g.lvl(2):
        hinge(g, (0.504, y1 + 0.012, z1 - 0.01), (1, 0, 0), 0.007, 0.18, 2)
    # sağ kalkan: bağlama levhası (iki yan levhanın arasında, mili aşar), M38
    x, yb, z = -0.505, 2.24, 0.27
    boxr(g, -0.646, -0.362, yb - 0.02, yb, 0.12, 0.40, bev=0.004)
    with g.lvl(1):
        for xx in (-0.37, -0.638):
            prism(g, [(0.12, yb - 0.02), (0.40, yb - 0.02), (0.40, yb - 0.09)], xx - 0.006, xx + 0.006, 'zy')
    cyl(g, (x, yb + 0.012, z), 0.135, 0.024, 'y', n=24, bev=0.004)
    cyl(g, (x, yb + 0.06, z), 0.118, 0.072, 'y', n=24, bev=0.008)
    lathe(g, (x, yb + 0.095, z), 'y', [(0.112, 0.0), (0.112, 0.025), (0.104, 0.07), (0.085, 0.105), (0.05, 0.13), (0.0, 0.137)], n=24)
    with g.lvl(1):
        torus(g, (x, yb + 0.096, z), 'y', 0.116, 0.010, n=24, m=5)
        for sx in (1, -1):
            cyl(g, (x + sx * 0.112, yb + 0.15, z), 0.055, 0.03, 'x', STEEL_C, STEEL, n=16, pat=P_KNURL)
        box(g, (x, yb + 0.231, z), (0.012, 0.004, 0.13), 0x101010, BLACK)
        boxr(g, x - 0.06, x + 0.06, yb + 0.02, yb + 0.11, z - 0.19, z - 0.115, bev=0.006)
        handwheel(g, (x, yb + 0.065, z - 0.20), (0, 0, -1), 0.05, spokes=3)
        dial_box(g, (x - 0.09, yb + 0.07, z - 0.13), (0, 0, -1), (0, 1, 0), 0.07, 0.07, 0.03, n=1)
    with g.lvl(2):
        nut_ring(g, (x, yb + 0.024, z), (0, 1, 0), 0.127, 8, 0.012)


def tub(g):
    # taban levhası (baklava sac)
    plate(g, circle(0, 0, RT0, 40), [], YT0, YTF, 'xz', pat=P_TREAD)
    # çanak duvarı: önde eşik (kalkanların arası), kalkan bölgesi, geri kalanı tam yükseklik
    arcb(g, RT0, RT1, YT0, YSL, -AZS, AZS, n=6)
    for s in (1, -1):
        a0, a1 = sorted((s * AZS, s * AZH))
        arcb(g, RT0, RT1, YT0, YSH0, a0, a1, n=4)
    arcb(g, RT0, RT1, YT0, YTR, AZH, 360.0 - AZH, n=48)
    # dış kuşak (yatak halkası örtüsü), üst kenar kıvrığı, eşik dudağı
    arcb(g, RT1, 1.10, 1.59, 1.76, 0.0, 360.0, n=64, drop=(3,))
    with g.lvl(1):
        torus(g, (0, YTR, 0), 'y', RT1 - 0.006, 0.014, n=48, m=6, a0=la(AZH), a1=la(360.0 - AZH))
        arcb(g, RT0 - 0.004, RT1 + 0.006, YSL - 0.010, YSL + 0.006, -AZS, AZS, n=6)
        arcb(g, 1.10, 1.105, 1.70, 1.73, 0.0, 360.0, n=64)
    with g.lvl(2):
        for k in range(32):
            nut(g, azp(1.10, 5.625 + 11.25 * k, 1.66), Vector(azp(1.0, 5.625 + 11.25 * k, 0.0)), 0.018)
    # tutamaklar (dış duvarda) ve üst kenarda U kulplar (RA PD 134151)
    with g.lvl(1):
        for az in (58.0, 128.0, 232.0, 302.0):
            p0 = Vector(azp(RT1, az - 4.5, 2.20))
            p1 = Vector(azp(RT1, az + 4.5, 2.20))
            o0 = Vector(azp(RT1 + 0.06, az - 4.5, 2.20))
            o1 = Vector(azp(RT1 + 0.06, az + 4.5, 2.20))
            tube(g, [tuple(p0), tuple(o0), tuple(o1), tuple(p1)], 0.011, None, PAINT, n=6)
        for az in (152.0, 166.0, 194.0, 208.0):
            a, b = Vector(azp(1.074, az - 2.2, YTR)), Vector(azp(1.074, az + 2.2, YTR))
            tube(g, [tuple(a), tuple(a + Vector((0, 0.07, 0))), tuple(b + Vector((0, 0.07, 0))), tuple(b)], 0.01, None, PAINT, n=6)
    # branda kancaları: dış duvarda iki sıra küçük köprü (pafta_kule)
    with g.lvl(2):
        for (yy, n0) in ((2.27, 24), (1.84, 20)):
            for k in range(n0):
                az = 360.0 * (k + 0.5) / n0
                if min(abs(((az - 90.0 + 180) % 360) - 180), abs(((az + 90.0 + 180) % 360) - 180)) < 14.0:
                    continue          # yıldızların yeri
                if abs(((az + 180) % 360) - 180) < AZH + 2.0 and yy > YSH0:
                    continue          # kalkanların önü (duvar orada alçak)
                if yy > YSH0 and (117.0 <= az <= 149.0 or 235.0 <= az <= 263.0):
                    continue          # arka sandıkların üstü
                a, b = Vector(azp(RT1, az - 1.6, yy)), Vector(azp(RT1, az + 1.6, yy))
                o = Vector(azp(1.0, az, 0.0)) * 0.022
                tube(g, [tuple(a), tuple(a + o), tuple(b + o), tuple(b)], 0.006, None, PAINT, n=5)
    # sağ önde küçük sandık (dış duvarda, afv_m42dusterglacis)
    arcb(g, RT1, 1.19, 2.05, 2.25, -66.0, -52.0, n=3, drop=(3,))
    with g.lvl(1):
        arcb(g, RT1 - 0.002, 1.196, 2.25, 2.262, -66.4, -51.6, n=3, drop=(0,))
    # arka dış sandıklar (dönerken çamurluk sandıklarının kapak menteşelerinin üstünden geçer: y ≥ 1,93)
    for (b0, b1) in ((118.0, 148.0), (236.0, 262.0)):
        arcb(g, RT1, 1.26, 1.98, 2.24, b0, b1, n=4, drop=(2,))
        arcb(g, RT1 - 0.004, 1.268, 2.24, 2.254, b0 - 0.6, b1 + 0.6, n=4, drop=(0,))
        with g.lvl(1):
            for f in (0.3, 0.7):
                az = b0 + (b1 - b0) * f
                c = Vector(azp(1.264, az, 2.21))
                with g.at(basis(c, Vector(azp(1.0, az, 0.0)), (0, 1, 0))):
                    box(g, (0, 0, 0.004), (0.04, 0.05, 0.01), STEEL_C, STEEL, bev=0.003)
                    box(g, (0, 0.03, 0.008), (0.03, 0.02, 0.01), STEEL_C, STEEL)
            for az in (b0 + 2.0, b1 - 2.0):
                arcb(g, RT1, 1.24, 1.93, 1.98, az - 1.0, az + 1.0, n=1)
        with g.lvl(2):
            for f in (0.25, 0.75):
                hinge(g, azp(RT1 + 0.01, b0 + (b1 - b0) * f, 2.256), Vector(azp(1.0, b0 + (b1 - b0) * f + 90, 0.0)), 0.007, 0.07, 2)
    # kamuflaj ağı rulosu (arka orta, iki kayışla)
    with g.lvl(1):
        ra0, ra1 = 156.0, 204.0
        torus(g, (0, 2.05, 0), 'y', 1.17, 0.085, NET_C, CANVAS, n=16, m=10, a0=la(ra0), a1=la(ra1), pat=P_WEAVE)
        for az in (ra0, ra1):
            c = Vector(azp(1.17, az, 2.05))
            t = Vector(azp(1.0, az + (90.0 if az == ra1 else -90.0), 0.0))
            lathe(g, tuple(c), tuple(t), [(0.085, 0.0), (0.068, 0.025), (0.035, 0.036), (0.0, 0.038)], NET_C, CANVAS, n=14)
        for az in (ra0 + 9.0, ra1 - 9.0):
            c = Vector(azp(1.17, az, 2.05))
            t = Vector(azp(1.0, az + 90.0, 0.0))
            lathe(g, tuple(c), tuple(t), [(0.087, -0.02), (0.092, -0.02), (0.092, 0.02), (0.087, 0.02)], LEATHER_C, LEATHER, n=14, closed=True)
            cylp(g, azp(RT1, az, 2.26), azp(1.17, az, 2.13), 0.01, LEATHER_C, LEATHER, n=5)


def mg_pintles(g):
    """İki makineli tüfek ayağı (RA PD 134151: arka ortada dış duvarda, sağ arkada kenarda) ve sağ arkadaki M1919A4."""
    c = Vector(azp(RT1 + 0.05, 180.0, 2.06))
    with g.lvl(1):
        boxr(g, -0.05, 0.05, 1.98, 2.10, -(RT1 + 0.06), -(RT1 - 0.002), bev=0.006)
        cyl(g, (0, 2.16, c.z - 0.02), 0.032, 0.14, 'y', n=12)
        lathe(g, (0, 2.23, c.z - 0.02), 'y', [(0.032, 0.0), (0.042, 0.01), (0.042, 0.03), (0.024, 0.03)], n=12, closed=True)
    az = 215.0
    c = Vector(azp(RT0 - 0.03, az, 2.20))
    with g.lvl(1):
        boxr(g, c.x - 0.04, c.x + 0.04, 2.12, 2.30, c.z - 0.04, c.z + 0.04, bev=0.006)
        cyl(g, (c.x, 2.33, c.z), 0.032, 0.10, 'y', n=12)
        lathe(g, (c.x, 2.38, c.z), 'y', [(0.032, 0.0), (0.04, 0.01), (0.04, 0.02), (0.022, 0.02)], n=12, closed=True)
    # M1919A4: ayakta, dışa (az 215) bakar
    with g.at(Tr(c.x, 0.0, c.z) @ Matrix.Rotation(rad(az), 4, 'Y')), g.lvl(1):
        y = 2.47
        cylp(g, (0, 2.40, 0), (0, y - 0.03, 0), 0.016, STEEL_C, STEEL, n=8)
        box(g, (0, y - 0.025, 0.02), (0.05, 0.03, 0.16), STEEL_C, STEEL, bev=0.004)
        # gövde, delikli namlu ceketi, namlu ucu, nişangâhlar, tabanca kabzası, fişek kutusu ve fişek şeridi
        box(g, (0, y + 0.03, -0.02), (0.06, 0.10, 0.30), BLACK_C, BLACK, bev=0.006)
        cyl(g, (0, y + 0.045, 0.34), 0.026, 0.42, 'z', BLACK_C, BLACK, n=12, pat=P_PERF)
        cylp(g, (0, y + 0.045, 0.55), (0, y + 0.045, 0.60), 0.011, BLACK_C, BLACK, n=8)
        cyl(g, (0, y + 0.045, 0.555), 0.02, 0.012, 'z', BLACK_C, BLACK, n=10)
        box(g, (0, y + 0.085, 0.52), (0.006, 0.03, 0.012), BLACK_C, BLACK)
        box(g, (0, y + 0.09, -0.06), (0.02, 0.022, 0.03), BLACK_C, BLACK)
        cylp(g, (0, y - 0.02, -0.17), (0, y - 0.11, -0.20), 0.016, WOOD_C, K.WOOD, n=8)
        box(g, (0, y + 0.04, -0.20), (0.03, 0.05, 0.06), BLACK_C, BLACK, bev=0.004)
        box(g, (0.095, y - 0.02, 0.0), (0.10, 0.17, 0.28), 0x4E5232, PAINT, bev=0.008)
        box(g, (0.05, y + 0.05, 0.0), (0.05, 0.012, 0.05), BRASS_C, BRASS)
        with g.lvl(2):
            box(g, (0.095, y + 0.066, 0.0), (0.06, 0.006, 0.12), STEEL_C, STEEL)


def carriage(g):
    """M4E1 kundağının alt kısmı: dönen tabana cıvatalı yan çerçeveler, muylu yatakları, önde alçak kuşak (87°'de beşiğin
    ve kovan saptırıcının arkası önüne iner), döner bağlantı, arka çerçeve kilidi; solda yükseliş dişli kutusu ve pinyonu."""
    for s in (1, -1):
        fr = [(-0.32, YTF), (0.86, YTF), (0.86, 1.62), (0.70, 1.90), (0.56, 2.10), (0.52, TY + 0.06), (0.32, TY + 0.06), (0.24, 2.10),
              (-0.32, 1.66)]
        prism(g, fr, *sorted((s * 0.272, s * 0.302)), 'zy')
        cyl(g, (s * 0.30, TY, TZ), 0.085, 0.07, 'x', n=20)
        with g.lvl(1):
            cyl(g, (s * 0.336, TY, TZ), 0.07, 0.008, 'x', n=20)
            boxr(g, *sorted((s * 0.272, s * 0.302)), YTF, YTF + 0.03, -0.36, 0.90)
        with g.lvl(2):
            nut_ring(g, (s * 0.34, TY, TZ), (s, 0, 0), 0.055, 6, 0.016)
            nut_line(g, (s * 0.302, YTF + 0.03, -0.25), (s * 0.302, YTF + 0.03, 0.80), 7, (s, 0, 0), 0.014)
    boxr(g, -0.272, 0.272, YTF, 1.56, 0.82, 0.86)
    boxr(g, -0.272, 0.272, YTF, 1.50, -0.32, -0.28)
    # döner bağlantı (slip ring) ve arka çerçeve kilit kolu
    cyl(g, (0, YTF + 0.06, -0.08), 0.10, 0.12, 'y', n=18)
    with g.lvl(1):
        cyl(g, (0, YTF + 0.13, -0.08), 0.07, 0.03, 'y', BLACK_C, BLACK, n=14)
        lever(g, (0.0, 1.46, -0.33), (0.0, 1.62, -0.42), 0.012, knob=0.022)
        # yükseliş dişli kutusu (sol çerçevenin dışında) ve beşikteki dişli yayına giren pinyon (230°: her açıda yayın içinde)
        boxr(g, 0.33, 0.43, 1.60, 1.84, 0.08, 0.30, bev=0.01)
        pz, py = TZ + 0.412 * math.cos(rad(230.0)), TY + 0.412 * math.sin(rad(230.0))
        cylp(g, (0.33, py, pz), (0.308, py, pz), 0.034, STEEL_C, STEEL, n=12)
        cylp(g, (0.38, 1.84, 0.19), (0.38, py, pz + 0.02), 0.03, n=10)


def yaw_controls(g):
    """Kulenin içi (hepsi düzey 1): solda nişancı (yükseliş yağ dişlisi, sürüş kumandası M12E2, el krankı, ateşleme pedalı),
    sağda nişangâh ayarcısı (dönüş yağ dişlisi, el krankı), oturaklar, yangın söndürücü (RA PD 365407/365408)."""
    with g.lvl(1):
        _yaw_controls(g)


def _yaw_controls(g):
    for s in (1, -1):
        seat(g, (s * 0.64, 1.80, -0.22), 0.0, w=0.34, d=0.30, back=0.26, post=0.39, cushion=True)
        box(g, (s * 0.64, 1.42, -0.22), (0.14, 0.02, 0.14), STEEL_C, STEEL)
    # sol: yükseliş yağ dişlisi (önde, alçak), üstünde sürüş kumandası M12E2 (gidonlu), arkasında el krankı
    boxr(g, 0.40, 0.64, YTF, 1.70, 0.34, 0.62, bev=0.012)
    tag1(g, (0.52, 1.62, 0.338), (0, 0, -1), (0, 1, 0), 0.08, 0.04)
    crank(g, (0.52, 1.50, 0.338), (0, 0, -1), 0.11, ang=0.6)
    box(g, (0.55, 1.75, 0.42), (0.14, 0.08, 0.12), bev=0.012)
    cylp(g, (0.55, 1.79, 0.40), (0.55, 1.95, 0.24), 0.022, n=10)
    cylp(g, (0.45, 1.96, 0.23), (0.65, 1.96, 0.23), 0.017, STEEL_C, STEEL, n=8)
    for dx in (0.45, 0.65):
        cylp(g, (dx, 1.96, 0.23), (dx + (0.035 if dx > 0.55 else -0.035), 1.96, 0.21), 0.02, BLACK_C, RUBBER, n=10)
    boxr(g, 0.50, 0.66, YTF, YTF + 0.02, 0.02, 0.14, STEEL_C, STEEL, pat=P_TREAD)
    box(g, (0.58, 1.44, 0.06), (0.12, 0.012, 0.07), STEEL_C, STEEL, M=Matrix.Rotation(rad(-15), 4, 'X'))
    # sağ: dönüş yağ dişlisi, el krankı, mekanizma kutusu
    boxr(g, -0.62, -0.40, YTF, 1.72, 0.30, 0.58, bev=0.012)
    boxr(g, -0.54, -0.42, YTF, 1.62, 0.60, 0.70, STEEL_C, STEEL, bev=0.01)
    crank(g, (-0.51, 1.55, 0.298), (0, 0, -1), 0.11, ang=2.2)
    tag1(g, (-0.51, 1.68, 0.302), (0, 0, -1), (0, 1, 0), 0.08, 0.04)
    boxr(g, -0.66, -0.52, YTF, YTF + 0.02, 0.02, 0.14, STEEL_C, STEEL, pat=P_TREAD)
    # yangın söndürücü (arkada iç duvarda)
    c = Vector(azp(0.98, 172.0, 1.62))
    cyl(g, tuple(c), 0.065, 0.40, 'y', RED, PAINT, n=14, bev=0.012)
    cyl(g, tuple(c + Vector((0, 0.23, 0))), 0.025, 0.06, 'y', BRASS_C, BRASS, n=10)
    cylp(g, tuple(c + Vector((0, 0.24, 0))), tuple(c + Vector((0.05, 0.25, 0.04))), 0.01, BLACK_C, RUBBER, n=6)
    for dy in (-0.11, 0.11):
        lathe(g, tuple(c + Vector((0, dy, 0))), 'y', [(0.067, -0.012), (0.072, -0.012), (0.072, 0.012), (0.067, 0.012)], STEEL_C, STEEL, n=14, closed=True)


def ready_racks(g):
    """Hazır tarak rafları: çanağın iç duvarında arka yarıda, taraklar dik (fişek uçları yukarı), alt tepsi ve üst tutucu
    lama (RA PD 133835)."""
    for (a0, a1) in ((100.0, 160.0), (200.0, 260.0)):
        # arka sac (düzey 0): taraklar uzak görünüşte atılınca arkalarındaki gölgeli duvar kara şerit olmasın
        arcb(g, 1.050, 1.056, 1.50, 1.82, a0, a1, n=8, drop=(1,))
        with g.lvl(1):
            arcb(g, 0.93, RT0, 1.50, 1.515, a0, a1, n=8)
            arcb(g, 1.035, RT0, 1.80, 1.815, a0, a1, n=8)
            for az in (a0 + 0.5, a1 - 0.5):
                arcb(g, 0.93, RT0, 1.40, 1.82, az - 0.5, az + 0.5, n=1)
        n_clip = int((a1 - a0) / 15.0)
        for k in range(n_clip):
            azc = a0 + (k + 0.5) * (a1 - a0) / n_clip
            for j in range(4):
                az = azc + (j - 1.5) * 3.8
                round40(g, azp(1.012, az, 1.517), (0, 1, 0), lvl=1, n=8)
            with g.lvl(1):
                lathe(g, (0, 0, 0), 'y', [(0.99, 1.525), (1.034, 1.525), (1.034, 1.535), (0.99, 1.535)], STEEL_C, STEEL, n=2, closed=True,
                      a0=la(azc - 7.0), a1=la(azc + 7.0))


def mount_yaw(g):
    tub(g)
    shields(g)
    hood_fittings(g)
    carriage(g)
    mg_pintles(g)
    yaw_controls(g)
    ready_racks(g)


# ================================================================ BEŞİK (pitch, muylu eksenine göre)
def mount_pitch(g):
    # beşik yan levhaları, alt levha, ön levha (namlu delikli), muylu pimleri (M19A1'in M4 kundağıyla aynı yapı)
    side = [(-0.56, -0.26), (0.42, -0.26), (0.42, -0.02), (0.30, 0.06), (0.06, 0.08), (-0.10, 0.10), (-0.56, 0.06)]
    for s in (1, -1):
        prism(g, side, *sorted((s * 0.232, s * 0.252)), 'zy')
        cyl(g, (s * 0.29, 0, 0), 0.05, 0.076, 'x', STEEL_C, STEEL, n=16)
        with g.lvl(2):
            rv_line(g, (s * 0.252, -0.24, -0.50), (s * 0.252, -0.24, 0.38), 9, (s, 0, 0), 0.007)
    boxr(g, -0.252, 0.252, -0.28, -0.26, -0.56, 0.42)
    plate(g, [(-0.232, -0.26), (0.232, -0.26), (0.232, -0.02), (-0.232, -0.02)],
          [circle(BX, BY, 0.088, 16)[::-1], circle(-BX, BY, 0.088, 16)[::-1]], 0.40, 0.42, 'xy')
    for bx in (BX, -BX):
        sb = 1 if bx > 0 else -1
        # kama kovanı
        boxr(g, bx - 0.105, bx + 0.105, -0.23, 0.05, -0.56, 0.14, bev=0.012)
        with g.lvl(1):
            boxr(g, bx - 0.095, bx + 0.095, 0.05, 0.065, -0.50, 0.10, bev=0.004)
            cylp(g, (bx + sb * 0.105, -0.06, -0.30), (bx + sb * 0.15, -0.06, -0.30), 0.02, STEEL_C, STEEL, n=8)
            box(g, (bx + sb * 0.16, -0.02, -0.33), (0.025, 0.16, 0.035), STEEL_C, STEEL, bev=0.004, M=Matrix.Rotation(rad(20), 4, 'X'))
            # ateşleme selenoidi (RA PD 365407/8: sol ve sağ)
            box(g, (bx + sb * 0.13, -0.16, -0.14), (0.05, 0.08, 0.10), BLACK_C, BLACK, bev=0.008)
            cylp(g, (bx + sb * 0.13, -0.12, -0.14), (bx + sb * 0.13, -0.06, -0.14), 0.008, BLACK_C, RUBBER, n=5)
        spring_housing(g, bx, BY, 0.14, 0.72)
        cylp(g, (bx, -0.32, -0.50), (bx, -0.32, 0.10), 0.04, BLACK_C, BLACK, n=14)
        with g.lvl(1):
            for zz in (-0.42, 0.02):
                boxr(g, bx - 0.02, bx + 0.02, -0.30, -0.28, zz - 0.03, zz + 0.03, BLACK_C, BLACK)
        # otomatik doldurucu: kılavuz levhaları, arka levha (pencereli), içinde 4'lü tarak, üst kapak
        for dx in (-0.075, 0.075):
            prism(g, [(-0.52, 0.05), (-0.10, 0.05), (-0.06, 0.25), (-0.10, 0.47), (-0.48, 0.47), (-0.52, 0.30)], *sorted((bx + dx - 0.004, bx + dx + 0.004)), 'zy')
        plate(g, [(bx - 0.079, 0.05), (bx + 0.079, 0.05), (bx + 0.079, 0.47), (bx - 0.079, 0.47)],
              [rrect(bx - 0.045, 0.18, bx + 0.045, 0.40, 0.012)[::-1]], -0.53, -0.52, 'xy')
        with g.lvl(1):
            clip4(g, bx, 0.10, -0.49, lvl=1, n=10)
            for dx in (-0.06, 0.06):
                box(g, (bx + dx, 0.462, -0.30), (0.03, 0.012, 0.40), STEEL_C, STEEL)
            # kovan saptırıcı (kısa: 87°'de tabana değmesin)
            for dx in (-0.085, 0.085):
                prism(g, [(-0.50, -0.23), (-0.56, -0.23), (-0.72, -0.37), (-0.66, -0.38)], *sorted((bx + dx - 0.004, bx + dx + 0.004)), 'zy', BLACK_C, BLACK)
            hexa(g, [(bx - 0.089, -0.23, -0.53), (bx + 0.089, -0.23, -0.53), (bx + 0.089, -0.23, -0.56), (bx - 0.089, -0.23, -0.56),
                     (bx - 0.089, -0.385, -0.685), (bx + 0.089, -0.385, -0.685), (bx + 0.089, -0.37, -0.72), (bx - 0.089, -0.37, -0.72)], BLACK_C, BLACK)
            # geri tepme göstergesi
            cylp(g, (bx + sb * 0.06, 0.065, 0.06), (bx + sb * 0.06, 0.065, -0.10), 0.008, BRIGHT_C, BRIGHT, n=6)
        with g.lvl(2):
            rv_line(g, (bx - 0.105, -0.20, -0.52), (bx - 0.105, -0.20, 0.10), 6, (-1, 0, 0), 0.006)
            rv_line(g, (bx + 0.105, -0.20, -0.52), (bx + 0.105, -0.20, 0.10), 6, (1, 0, 0), 0.006)
            nut_line(g, (bx - 0.06, 0.065, -0.48), (bx - 0.06, 0.065, 0.08), 5, (0, 1, 0), 0.014)
    sights(g)
    # yükseliş dişli yayı (sol, muylu yatağının dışında; pinyon kundakta 230°'de)
    gear_sector(g, (0.318, 0, 0), (-1, 0, 0), 0.38, 0.02, rad(140.0), rad(238.0), 40, 0.02, web=0.30)
    with g.lvl(1):
        for a in (150.0, 189.0, 228.0):
            p = (0.318, 0.31 * math.sin(rad(a)), 0.31 * math.cos(rad(a)))
            cylp(g, (0.30, 0, 0), p, 0.018, STEEL_C, STEEL, n=8)


SRR = 0.135   # hız halkası yarıçapı


def sights(g):
    """Hız halkaları ve gezler (RA PD 134151, 365407, 365408): muylunun dışa uzantısı (nişangâh mili) kalkanın iki yan
    levhasından geçer; ucundaki göbekten kalkanın dışında yukarı-arkaya halka kolu ve arkaya gez kolu. Solda yükseliş, sağda
    dönüş hız halkası; halka ve gez muylu ekseniyle birlikte döner. Solda göbekte nişancı açıölçeri (quadrant M1)."""
    for s in (1, -1):
        cylp(g, (s * 0.335, 0, 0), (s * 0.735, 0, 0), 0.028, STEEL_C, STEEL, n=12)
        cyl(g, (s * 0.755, 0, 0), 0.052, 0.04, 'x', n=16, bev=0.006)
        with g.lvl(1):
            tube(g, [(s * 0.77, 0.02, -0.02), (s * 0.80, 0.12, -0.10), (s * 0.84, 0.17, -0.20)], 0.016, None, PAINT, n=8)
            tube(g, [(s * 0.77, -0.01, -0.04), (s * 0.82, 0.08, -0.36), (s * 0.86, 0.24, -0.60)], 0.012, None, PAINT, n=6)
        ring_sight(g, (s * 0.86, 0.32, -0.22), SRR, rings=3, spokes=8, post=0.015, axis='z', lvl=1)
        with g.lvl(1):
            cylp(g, (s * 0.84, 0.17, -0.20), (s * 0.86, 0.17, -0.22), 0.012, BLACK_C, BLACK, n=6)
            cyl(g, (s * 0.86, 0.32, -0.62), 0.024, 0.012, 'z', BLACK_C, BLACK, n=12)
            cyl(g, (s * 0.86, 0.32, -0.6135), 0.006, 0.002, 'z', 0x080808, BLACK, n=8)
            cylp(g, (s * 0.86, 0.24, -0.60), (s * 0.86, 0.296, -0.62), 0.009, BLACK_C, BLACK, n=6)
        with g.lvl(2):
            nut_ring(g, (s * 0.775, 0, 0), (s, 0, 0), 0.036, 4, 0.01)
    with g.lvl(2):
        box(g, (0.70, 0.07, -0.03), (0.05, 0.08, 0.10), BLACK_C, BLACK, bev=0.006)
        cyl(g, (0.70, 0.07, 0.022), 0.025, 0.004, 'z', DIAL_C, K.DIAL, n=12)


def mount_recoil(g):
    for bx in (BX, -BX):
        barrel_m2a1(g, bx, BY, 0.06, ZMZ, D)


# ================================================================ KURULUM
def build(g):
    pins = loop_pins()
    with g.part('base'):
        hull(g)
        running_gear(g, pins)
        front(g)
        deck(g)
        rear(g)
    with g.part('yaw'):
        mount_yaw(g)
    with g.part('pitch'):
        mount_pitch(g)
    with g.part('recoil'):
        mount_recoil(g)
    print('PALET', N_SHOES, 'pabuç, gergi z', round(IDZ, 3), 'döngü', round(loop_len(_PTS), 3))
    print('GIZLI yuz atildi', cull_hidden(g))


# ================================================================ BOYA KANCASI
def _star_mask(P, c, nrm, up, R, part, depth=0.04, aa=0.012):
    """Beş köşeli yıldızın yumuşak kenarlı örtüsü (0–1; m19a1.py ile aynı)."""
    import numpy as np
    c = np.array(c, np.float64)
    nrm = np.array(nrm, np.float64)
    nrm /= np.linalg.norm(nrm)
    upv = np.array(up, np.float64)
    upv = upv - nrm * (upv @ nrm)
    upv /= np.linalg.norm(upv)
    sv = np.cross(upv, nrm)
    dx, dy, dz = P.x - c[0], P.y - c[1], P.z - c[2]
    dn = dx * nrm[0] + dy * nrm[1] + dz * nrm[2]
    u = dx * sv[0] + dy * sv[1] + dz * sv[2]
    v = dx * upv[0] + dy * upv[1] + dz * upv[2]
    facing = (P.nx * nrm[0] + P.ny * nrm[1] + P.nz * nrm[2]) > 0.75
    m = P.cover & facing & (np.abs(dn) < depth) & (P.pid == P.PID[part]) & (np.hypot(u, v) < R * 1.1)
    a = np.arctan2(u, v)
    seg = 2 * np.pi / 5
    af = np.abs(np.mod(a + seg / 2, seg) - seg / 2)
    rho = np.hypot(u, v)
    pu, pv = rho * np.cos(af), rho * np.sin(af)
    ri = R * 0.382
    ax_, ay_ = R, 0.0
    bx_, by_ = ri * np.cos(seg / 2), ri * np.sin(seg / 2)
    el = math.hypot(bx_ - ax_, by_ - ay_)
    sd = ((bx_ - ax_) * (pv - ay_) - (by_ - ay_) * (pu - ax_)) / el
    return (np.clip(0.5 + sd / aa, 0, 1) * m).astype(np.float32)


def paint(P):
    """Sahada yıpranmış Olive Drab: toz örtüsü, alt gövdede ve yürüyüşte aşağıdan yukarı azalan kuru çamur, çamurlukların
    açık uçlarında paletin attığı çamur, alt ön levhada çamur ve pas, dik yüzlerde pas ve kir akıntıları, güvertede köşe
    tozu, arka köşelerdeki egzoz çıkışlarından is yelpazesi, ızgaralarda yağlı is, elle aşınmış boya, yıldızlar (ön kapıda
    ve kulenin iki yanında, beyaz, çembersiz, yıpranmış). Sıra: önce yıldız, sonra kir."""
    import numpy as np
    f32 = np.float32

    def L(h):
        return np.array(P.lin_hex(h), f32)

    x, y, z = P.x, P.y, P.z
    ax = np.abs(x)
    cov = P.cover
    base = P.pid == P.PID['base']
    yawp = P.pid == P.PID['yaw']
    gun = (P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil'])
    painted = (P.cls == P.K.PAINT)
    C = P.C
    nA = P.fbm(x * 5.3 + 1.7, y * 5.3 + 3.1, z * 5.3 + 5.3, 3)
    nB = P.fbm(x * 17 + 4.1, y * 17 + 1.9, z * 17 + 7.7, 3)
    nC = P.fbm(x * 1.3 + 9.1, y * 1.3 + 4.4, z * 1.3 + 2.2, 2)
    nD = P.fbm(x * 9.0 + 6.2, y * 9.0 + 2.8, z * 9.0 + 3.9, 3)
    up = np.clip((P.ny - 0.3) / 0.5, 0, 1)
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    DUSTc = L(DUST)
    DRY = L(0x7C6C54)      # kurumuş açık çamur
    DRY2 = L(0x5C4E3E)     # kurumuş koyu çamur
    WET = L(MUD)
    MUDR = L(0x684A32)     # pası karışmış çamur

    # ---- yıldızlar (beyaz, çembersiz): ön kapı ve kulenin iki yanı (Vietnam fotoğrafları, plan.md)
    stars = [(gp(0.0, 0.42, 0.022), tuple(GN), tuple(GU), 0.20, 'base', 0.03),
             (azp(RT1, 90.0, 2.04), azp(1.0, 90.0, 0.0), (0, 1, 0), 0.15, 'yaw', 0.03),
             (azp(RT1, -90.0, 2.04), azp(1.0, -90.0, 0.0), (0, 1, 0), 0.15, 'yaw', 0.03)]
    white = L(0xE2DED0)
    chipS = P.fbm(x * 23 + 2.0, y * 23, z * 23 + 5.0, 3)
    for (c, nrm, up_, R, part, dep) in stars:
        a = _star_mask(P, c, nrm, up_, R, part, dep)
        if not a.any():
            continue
        a = a * (1 - 0.9 * np.clip((0.34 - chipS) / 0.06, 0, 1))
        wcol = white * (0.84 + 0.16 * nB)[..., None]
        C = P.mix(C, wcol, a)
    # ---- toz örtüsü
    veil = cov & painted & (base | yawp)
    C = np.where(veil[..., None], P.mix(C, DUSTc, np.clip(0.05 + 0.06 * nC + 0.07 * up, 0, 0.18)), C)

    # ---- palet: manganlı çelik koyu ve paslı, çamur oyuklarda; lastik yastıklar tozlu
    trk = cov & base & (np.abs(C - L(Bx.TRACK_C)).sum(-1) < 0.004)
    if trk.any():
        tcol = P.mix(L(0x2F2B27), L(0x5A3B26), np.clip((nA - 0.35) / 0.4, 0, 1) * 0.75)
        tcol = P.mix(tcol, L(0x6E4A2E), np.clip((nB - 0.62) / 0.2, 0, 1) * 0.5)
        C = np.where(trk[..., None], tcol, C)
        cav = np.clip((0.9 - P.AOS) / 0.4, 0, 1)
        mudT = trk & ((cav * (0.5 + 0.8 * nB) > 0.32) | ((y < 0.14) & (nA > 0.5)))
        C = np.where(mudT[..., None], P.mix(L(MUD), L(0x6E6048), np.clip(nB * 1.3 - 0.3, 0, 1)), C)
        P.H = P.H + 0.0015 * mudT * (0.5 + nB)
    pad = cov & base & (np.abs(C - L(Bx.PAD_C)).sum(-1) < 0.004)
    if pad.any():
        C = np.where(pad[..., None], P.mix(L(Bx.PAD_C), L(0x5C5244), np.clip(0.25 + 0.5 * nB, 0, 0.6)), C)
    rub = cov & base & (P.cls == P.K.RUBBER)
    # ---- alt gövde ve yürüyüş takımı: aşağıdan yukarı azalan toz-çamur geçişi
    lowg = cov & base & ~trk & ~rub & (y < 1.32)
    gA = np.clip((1.32 - y) / 1.0, 0, 1) ** 1.4 * (0.35 + 0.50 * nA) * (0.7 + 0.3 * side)
    lcol = P.mix(L(0x40362A), DRY2, np.clip(nC * 1.4 - 0.35, 0, 1)) * (0.88 + 0.24 * nB)[..., None]
    C = np.where(lowg[..., None], P.mix(C, lcol, np.clip(gA, 0, 0.75)), C)
    rg = cov & base & ~trk & ~rub & (y < 1.10) & (ax > XL - 0.02)
    cavR = np.clip((0.9 - P.AOS) / 0.35, 0, 1)
    C = np.where(rg[..., None], P.mix(C, MUDR * (0.8 + 0.4 * nB)[..., None], np.clip(0.55 * cavR * (0.5 + 0.7 * nA), 0, 0.6)), C)
    low = cov & base & ~trk & (y < YFT - 0.02)
    hgt = np.clip((1.05 - y) / 0.95, 0, 1)
    under = (P.ny < -0.5) & (y > 1.0) & (y < YFT)
    mudA = low & ((nA * 0.6 + nB * 0.5) * hgt > 0.45)
    mudA = mudA | (under & (nA > 0.35))
    dry = P.mix(DRY2, DRY, np.clip(nC * 1.4 - 0.2, 0, 1))
    C = np.where(mudA[..., None], P.mix(C, dry, np.clip(0.6 + 0.4 * nB, 0, 0.95)), C)
    wet = mudA & (y < 0.50) & (nB > 0.55)
    C = np.where(wet[..., None], P.mix(C, WET, 0.72), C)
    P.H = P.H + 0.0012 * mudA * nB
    # ---- çamurlukların açık uçları (sandıkların önü ve arkası): paletin attığı çamur, dış kenarda kalın
    fen = cov & base & (ax > XH - 0.03) & (ax < XF + 0.03) & (np.abs(y - YFT) < 0.06) & (P.ny > 0.5)
    endz = np.maximum(np.clip((z - 1.85) / 0.5, 0, 1), np.clip((-1.30 - z) / 0.9, 0, 1))
    edge = np.clip((ax - XH) / (XF - XH), 0, 1)
    fA = np.clip((0.30 + 0.45 * endz + 0.25 * edge) * (0.45 + 0.8 * nD) - 0.12, 0, 0.92)
    fcol = P.mix(DRY, DRY2, np.clip((nB - 0.45) / 0.25, 0, 1))
    C = np.where(fen[..., None], P.mix(C, fcol, fA), C)
    P.H = P.H + 0.0010 * fen * (fA > 0.5) * nB
    # sandıkların alt kenarı ve alt sıra: sıçrayan çamur
    bxl = cov & base & painted & (ax > XB1 - 0.02) & (ax < XB1 + 0.03) & (y > YFT) & (y < YB1) & (np.abs(P.nx) > 0.6)
    bA = np.clip((YB1 - y) / 0.28, 0, 1) ** 1.5 * (0.3 + 0.7 * nD)
    C = np.where(bxl[..., None], P.mix(C, P.mix(DRY2, DRY, nC), np.clip(bA * 0.7, 0, 0.6)), C)
    lip = cov & base & painted & (np.abs(ax - XF) < 0.035) & (y > YFT - 0.14) & (y < YFT + 0.02)
    lipR = lip & (nD > 0.5)
    C = np.where(lipR[..., None], P.mix(C, L(RUST) * (0.8 + 0.4 * nB)[..., None], np.clip((nD - 0.5) / 0.2, 0, 1) * 0.7), C)
    fe = cov & base & painted & (ax > XF - 0.035) & (ax < XF + 0.035) & (y > YFT - 0.05) & (y < YFT + 0.012) & (nB > 0.42)
    C = np.where(fe[..., None], P.mix(C, L(0x6A6A64) * (0.8 + 0.4 * P.hi)[..., None], np.clip((nB - 0.42) / 0.15, 0, 1) * 0.75), C)
    P.GL = P.GL + 0.15 * fe
    # ---- alt ön levha ve üst ön levhanın altı: çamur ve pas, aşağıda kalın
    nose = cov & base & (z > 1.90) & (y < 1.12) & (P.nz > 0.35)
    nA_ = np.clip((1.12 - y) / 0.6, 0, 1) * (0.45 + 0.55 * nD)
    C = np.where(nose[..., None], P.mix(C, P.mix(DRY2, MUDR, np.clip(nB * 1.6 - 0.5, 0, 1)), np.clip(nA_, 0, 0.88)), C)
    # ---- arka levha: paletten sıçrayan çamur
    rear = cov & base & (z < ZRB + 0.05) & (P.nz < -0.5) & (y < 1.12)
    rA = np.clip((1.12 - y) / 0.6, 0, 1) * (0.35 + 0.6 * nD)
    C = np.where(rear[..., None], P.mix(C, P.mix(DRY2, DRY, nC), np.clip(rA, 0, 0.85)), C)
    # ---- güverte, sandık kapakları ve kule tabanı: köşe tozu, ayak izi kiri
    deckm = cov & painted & (base | yawp) & (P.ny > 0.7) & (y > YFT + 0.04)
    corner = np.clip((0.92 - P.AOS) / 0.35, 0, 1)
    dA = np.clip(corner * (0.45 + 0.6 * nB) + 0.18 * np.clip((nC - 0.45) / 0.3, 0, 1) * (0.5 + 0.5 * nA), 0, 0.75)
    C = np.where(deckm[..., None], P.mix(C, DUSTc * (0.9 + 0.2 * nB)[..., None], dA), C)
    floor = cov & yawp & (P.ny > 0.8) & (y < YTF + 0.03) & (np.hypot(x, z) < RT0)
    fl = floor & (nB > 0.48)
    C = np.where(fl[..., None], P.mix(C, L(0x4A463A), np.clip((nB - 0.48) / 0.25, 0, 1) * 0.6), C)
    # ---- dik yüzlerde üst kenardan inen pas ve kir akıntıları (sandıklar, gövde yanı, çanak, kalkanlar)
    vert = cov & painted & (np.abs(P.ny) < 0.3)
    stk = P.fbm(x * 26 + 1.3, y * 0.45 + 2.2, z * 26 + 4.1, 3)
    thinS = np.clip((stk - 0.58) / 0.1, 0, 1)
    boxz = (z > ZB0 - 0.02) & (z < ZB1 + 0.02) & (ax > XB0)
    guardz = (z > ZM0 - 0.01) & (z < ZM1 + 0.01) & (ax > 1.13)
    aclz = np.hypot(ax - 1.37, z + 1.53) < 0.235          # hava filtresi tamburu: akıntı omzundan başlar
    ytopB = np.where(boxz, YB2, np.where(guardz, YM, np.where(aclz, YFT + 0.44, np.where(z > ZE0, YD, YE))))
    fallB = np.clip(1 - (ytopB - y) / 0.24, 0, 1) * (y > YFT + 0.01) * (y < ytopB + 0.005)
    rr_ = np.hypot(x, z)
    ytopY = np.where(rr_ > RT0 - 0.01, YTR, YSHT)
    fallY = np.clip(1 - (ytopY - y) / 0.28, 0, 1) * (y < ytopY + 0.005)
    fall = np.where(base, fallB, np.where(yawp, fallY, 0)) ** 1.2
    sA = vert * thinS * fall
    rustS = sA * (nA > 0.42)
    C = P.mix(C, L(RUST) * (0.85 + 0.3 * nB)[..., None], np.clip(0.7 * rustS, 0, 0.7))
    C = P.mix(C, L(0x3A3426), np.clip(0.35 * sA * (nA <= 0.42), 0, 0.35))
    # ---- egzoz isi: iki arka köşe çıkışından arkaya-aşağıya yelpaze (susturucu kutusu, çamurluk ucu, arka levhanın köşesi);
    # sağda yardımcı jeneratör susturucusunun çıkışı
    sootA = np.zeros_like(x)
    for s in (1, -1):
        ox, oy, oz = s * 1.375, 1.44, -3.40
        d0 = np.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2)
        near = np.clip(1 - d0 / 0.42, 0, 1) ** 1.2
        # korumanın arka yüzü: açıklığın çevresi koyu, aşağı doğru yayılır (saptırıcı aşağı yöneltir)
        face = (z < ZM0 + 0.02) & (P.nz < -0.5) & (ax > 1.12) & (ax < 1.62) & (x * s > 0)
        dh = np.hypot(x - ox, (y - oy) * np.where(y < oy, 0.7, 1.4))
        fc = face * np.clip(1 - (dh - 0.10) / 0.22, 0, 1)
        boxm = (ax > 1.12) & (ax < 1.62) & (x * s > 0) & (z < ZM1) & (y > YFT - 0.1) & (y < YM + 0.03)
        bk = boxm * np.clip((ZM1 - 0.30 - z) / 0.6, 0, 1) * np.clip((YM + 0.03 - y) / 0.45, 0, 1)
        sootA = np.maximum(sootA, np.clip((0.95 * near + 0.75 * fc + 0.40 * bk) * (0.6 + 0.5 * nB), 0, 0.92))
        rpl = (z < ZRS + 0.25) & (x * s > 0.55) & (y > 0.75) & (y < 1.25)
        sootA = np.maximum(sootA, np.clip(rpl * np.clip(1 - np.abs(ax - 1.0) / 0.5, 0, 1) * 0.45 * (0.5 + 0.6 * nB), 0, 0.5))
    d = np.sqrt((x + 1.62) ** 2 + (y - 1.66) ** 2 + (z + 3.25) ** 2)
    sootA = np.maximum(sootA, np.clip(np.clip(1 - d / 0.30, 0, 1) ** 1.2 * (0.6 + 0.5 * nB), 0, 0.9) * 0.8)
    sootA = sootA * (base & cov)
    # yardımcı susturucunun gövdesi: ısıdan kahveye dönmüş boya, arka ucunda koyu is, bantların çevresinde pas
    mfl = cov & base & (np.hypot(x + 1.37, y - 1.75) < 0.095) & (z > -3.10) & (z < -2.08)
    if mfl.any():
        hz = np.clip((-2.30 - z) / 0.75, 0, 1)
        C = np.where(mfl[..., None], P.mix(C, L(0x5A4430) * (0.85 + 0.3 * nB)[..., None], np.clip(0.30 + 0.45 * nA, 0, 0.7)), C)
        C = np.where(mfl[..., None], P.mix(C, L(RUST) * (0.8 + 0.4 * nD)[..., None], np.clip((nD - 0.55) / 0.2, 0, 1) * 0.6), C)
        sootA = np.maximum(sootA, mfl * np.clip(hz * (0.45 + 0.5 * nB), 0, 0.75))
    # ana egzoz boruları ve saptırıcılar (çelik): ısı pası ve is
    for s in (1, -1):
        ex = cov & base & (P.cls == P.K.STEEL) & (np.hypot(x - s * 1.375, y - 1.40) < 0.15) & (z < ZM0 + 0.13) & (z > ZM0 - 0.20) & \
            ~((np.abs(z - (ZM0 + 0.119)) < 0.004) & (P.nz < -0.9))          # açıklığın koyu dibi kalır
        if ex.any():
            C = np.where(ex[..., None], P.mix(L(0x3A2A20), L(0x6B4026), np.clip(nA * 1.3 - 0.25, 0, 1)) * (0.8 + 0.35 * nB)[..., None], C)
            sootA = np.maximum(sootA, ex * np.clip(np.clip((ZM0 - 0.02 - z) / 0.12, 0, 1) * (0.5 + 0.5 * nB), 0, 0.8))
    C = P.mix(C, L(0x1A1714), sootA)
    P.GL = P.GL - 0.08 * sootA
    # ---- motor ızgaraları ve arka ızgaralar: yağlı is
    grl = cov & base & (((np.abs(y - YE) < 0.05) & (P.ny > 0.3) & (ax > 0.05) & (ax < 0.84) & (z > -2.41) & (z < -1.30)) |
                        ((z < ZE1 - 0.02) & (z > ZSR + 0.05) & (ax > 0.50) & (ax < 1.0) & (P.ny > 0.5)))
    C = np.where(grl[..., None], P.mix(C, L(0x221E18), np.clip(0.25 + 0.4 * nB, 0, 0.6)), C)
    P.OIL = np.maximum(P.OIL, 0.35 * grl * np.clip((nA - 0.45) / 0.3, 0, 1))
    # ---- elle aşınmış boya: kapaklar, ön kapının tutamağı, sandık kapakları, kule kenarının arkası, taban, kalkan kenarları
    hp = gp(-0.50, 0.40)
    for (cx, cy, cz, rr) in ((0.52, YD + 0.05, 1.45, 0.36), (-0.52, YD + 0.05, 1.45, 0.36), (0.0, YTR, -1.06, 0.45),
                             (1.37, YB2, -0.60, 0.40), (-1.37, YB2, -0.60, 0.40), (1.37, YB2, 0.60, 0.35), (-1.37, YB2, 0.60, 0.35),
                             (0.0, YTF, -0.40, 0.55), (hp[0], hp[1], hp[2], 0.18),
                             (0.97, YE, -1.42, 0.15), (-0.97, YE, -1.42, 0.15), (0.51, 2.10, 0.19, 0.20), (-0.51, 2.10, 0.19, 0.20)):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        hw = cov & painted & (d < rr) & (nB > 0.50 + 0.35 * d / rr)
        C = np.where(hw[..., None], P.mix(C, L(0x6E705A), 0.55), C)
        hw2 = hw & (nB > 0.72)
        C = np.where(hw2[..., None], L(0x5E5A52), C)
    # sandık mandallarının çevresi (dış yüzün üst kenarı): elle aşınmış şerit
    lat = cov & base & painted & (np.abs(ax - XB1) < 0.03) & (y > YB2 - 0.09) & (y < YB2 + 0.01) & (z > ZB0) & (z < ZB1) & (nB > 0.55)
    C = np.where(lat[..., None], P.mix(C, L(0x6E705A), 0.5), C)
    # ---- namlu ağzı isi ve ısı rengi (iki namlu): alev gizleyicinin dişleri ve namlu ucu
    if gun.any():
        for bx in (BX, -BX):
            ty, tz = TY + BY, TZ + ZMZ
            dax = np.sqrt((x - bx) ** 2 + (y - ty) ** 2)
            along = np.clip(1 - (tz - z) / 0.55, 0, 1)
            m = gun & cov & (dax < 0.11) & (z > tz - 0.6)
            C = np.where(m[..., None], P.mix(C, L(0x14120E), np.clip(along ** 1.6 * (0.75 + 0.3 * nB), 0, 0.92)), C)
            heat = gun & cov & (dax < 0.07) & (z > tz - 1.3) & (z < tz - 0.35)
            C = np.where(heat[..., None], P.mix(C, L(0x3A3440), 0.25 * np.clip(nA + 0.2, 0, 1)), C)
    # ---- toz sonrası koyu kir (m19a1.py ile aynı yol): OIL toz SONRA koyulaştırır, parlaklık aynı fbm ile geri alınır
    oilF = 0.55 + 0.45 * P.fbm(x * 9 + 3, y * 9, z * 9, 3)
    rgm = cov & base & (ax > XL - 0.02) & (y < 1.10)
    hgt2 = np.clip((1.10 - y) / 0.75, 0, 1)
    k = np.zeros_like(x)
    k = np.where(rgm & painted, np.clip((0.45 + 0.65 * nA) * (0.6 + 0.4 * hgt2), 0, 1.1), k)
    k = np.where(rgm & (P.cls == P.K.STEEL), np.clip(0.45 + 0.5 * nA, 0, 1.0), k)
    k = np.where(rub & ~pad, np.clip(1.25 + 0.4 * nB, 0, 1.8), k)
    k = np.where(trk, np.clip(0.60 + 0.45 * nA, 0, 1.1), k)
    k = np.where(pad, np.clip(0.35 + 0.4 * nA, 0, 0.8), k)
    nosek = cov & base & (z > 1.90) & (y < 1.12) & (P.nz > 0.35)
    k = np.where(nosek, np.maximum(k, np.clip(0.25 + 0.4 * nD, 0, 0.6) * np.clip((1.12 - y) / 0.5, 0, 1)), k)
    k = np.where(rear, np.maximum(k, np.clip(0.2 + 0.4 * nD, 0, 0.55) * np.clip((1.12 - y) / 0.5, 0, 1)), k)
    k = k.astype(f32)
    P.OIL = np.maximum(P.OIL, k)
    P.GL = P.GL - 0.55 * k * oilF
    P.C = C
