# M19A1 çift 40 mm motorlu top arabası (ABD; M19 1944, A1 1950'ler): M24 hafif tank yürüyüş takımı, motor ortada, açık
# üstlü M4 kulesi arkada, iki 40 mm M2 topu. A1 farkı: sağ çamurlukta yardımcı motor-jeneratör (kafesli koruma), iki ana
# motorun egzozu sol çamurlukta tek çıkış (tel kafesli eğik koruma). Kaynaklar plan.md ve S/arac/veri/m19a1.md'de.
# Eksen (oyun, m): x yan (+x aracın SOLU), y yukarı (y=0 paletin altı), z ileri; köken kulenin dönüş ekseni.
# Dinlenme: kule 0, namlular ileri, yükseliş 0. Parçalar: base (gövde, yürüyüş, donanım), yaw (kule: halka, sandıklar,
# kalkan, kulaklar, oturaklar, kumandalar), pitch (beşik, kovanlar, doldurucular, nişangâhlar), recoil (namlular).
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bofors2x import *          # noqa: F401,F403  kit + ortak parçalar (pah sınırlı box/cyl/prism/plate)
import _bofors2x as Bx           # noqa: E402
import toplar_kit as K           # noqa: E402
from mathutils import Vector, Matrix   # noqa: E402

# ---------------------------------------------------------------- modül sabitleri (toplar.py okur)
BOYA = 0x5A5C38        # Olive Drab: ABD ordusu "Lusterless Olive Drab No. 9" / AN 319 (1943), 1956'dan FS 595 34087 (24087); oyunun ABD topları
PRIMER = 0x7A4632      # kırmızı oksit astar (tahmin)
RUST = 0x6B3B1F
DUST = 0x8E846C        # kuru toprak tozu (gri-kahve)
MUD = 0x4C4032         # yaş çamur
WEAR = 1.15            # sahada yıpranmış; ağır kir ve çamur boya kancasında (kullanıcının resimleri)
BEVEL = 0.008
SOOT = 0.30
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (26000, 5000)

TY, TZ = 2.12, 0.30                 # muylu ekseni (y, z): FM 44-62 "gun trunnion 83 in" (2,108); z fotoğraftan
PITCH = (0.0, TY, TZ)
BX, BY, ZMZ = 0.12, -0.07, 2.45     # namlu ekseni: x ±0,12, muylunun 0,07 altı; ağız muylunun 2,45 m önü
TIP = (0.0, BY, ZMZ)
TIPS = [(BX, BY, ZMZ), (-BX, BY, ZMZ)]
ELEV = (-5.0, 87.0)                 # FM 44-62: mekanik dayanaklar −5…+87
RECOIL = (0.20, 0.20)               # FM 44-62: 7,87 in (200 mm)

# ---------------------------------------------------------------- gövde ölçüleri
XL, XS, XF = 0.98, 1.14, 1.40       # alt gövde, üst gövde (sponson), çamurluk dış kenarı (yarı en)
YB, YS, YD, YR = 0.451, 1.27, 1.50, 1.40    # gövde altı (FM 17,75 in), çamurluk (TM foto), ön güverte (FM "hull top 59 in"), arka güverte
YS0, YD0, YR0 = 1.235, 1.44, 1.34          # donanım kodunun yazıldığı eski seviyeler (öteleme ile taşınır)
DYM = YR - YR0                             # kule ötelemesi
ZR, ZN, ZG, ZST = -1.20, 3.88, 3.205, 1.30  # arka levha, burun kırımı, ön eğik levhanın üst kenarı, güverte basamağı
ZYS = ZN - (YS - 1.03) * (ZN - ZG) / (YD - 1.03)   # eğik levhanın çamurluk seviyesindeki z'si
# yürüyüş takımı (TM fotoğrafı RA PD 122707 ölçüsü, palet adımı 5,5 in ile)
TX = 1.219
RWZ = (2.894, 2.111, 1.328, 0.545, -0.238)
RWY, RWR = 0.386, 0.324
SPZ, SPY, SPR = 3.573, 0.68, 0.2919
IDZ0, IDY, IDR = -0.90, 0.624, 0.29
RRZ = (2.55, 1.74, 0.93, 0.13)
RRY, RRR = 0.80, 0.115
N_SHOES = 80
SPEC = TrackSpec()

D = 0x2E3134          # koyu çelik (namlu)
DK = 0x3A3C3A         # koyu boya gölgesi yok: çelik parçalar
RED = 0x8A2A22        # yangın söndürücü
GLW = 0x2A3A44        # cam
LAMP = 0xC9C3A6       # far camı

_GL = math.hypot(ZN - ZG, YD - 1.03)
GN = Vector((0.0, (ZN - ZG) / _GL, (YD - 1.03) / _GL))       # ön eğik levha normali (~35°)
GU = Vector((0.0, (YD - 1.03) / _GL, -(ZN - ZG) / _GL))      # eğik levhada yukarı
NN = Vector((0.0, -0.7071, 0.7071))      # alt burun levhası normali (45°)
NU = Vector((0.0, 0.7071, 0.7071))


def gp(x, s, h=0.0):
    """Ön eğik levhada nokta: s burun kırımından yukarı (m), h normal boyunca."""
    return (x, 1.03 + GU.y * s + GN.y * h, ZN + GU.z * s + GN.z * h)


def npt(x, s, h=0.0):
    """Alt burun levhasında nokta: s alt kenardan yukarı, h normal boyunca."""
    return (x, YB + 0.7071 * s - 0.7071 * h, 3.30 + 0.7071 * s + 0.7071 * h)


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
    """Kule ekseninde yay kesitli kapalı blok (sandık, önlük, kalkan dilimi). step dereceden uzun yay ayrı köşeli parçalara
    bölünür (aradaki kapaklar yok): ince uzun yay UV'de koca, boş kutulu tek ada oluyordu. drop: atılan yüzler (0 alt, 1 dış,
    2 üst, 3 iç): üstüne kapak oturan gizli yüz uzak görünüşte kara kalmasın."""
    a0, a1 = sorted((la(az0), la(az1)))
    k = max(1, math.ceil(math.degrees(a1 - a0) / step - 1e-6))
    for j in range(k):
        lathe2(g, (0, 0, 0), 'y', [(r0, y0), (r1, y0), (r1, y1), (r0, y1)], col, cls, n=max(1, round(n / k)), closed=True,
               a0=a0 + (a1 - a0) * j / k, a1=a0 + (a1 - a0) * (j + 1) / k, lvl=lvl, pat=pat, caps=(j == 0, j == k - 1),
               drop=drop)


# ================================================================ GÖVDE
def hull(g):
    PA = [(-1.05, YB), (3.30, YB), (ZN, 1.03), (ZYS, YS), (ZR, YS), (ZR, 0.85)]
    prism(Drop(g, UP), PA, -XL, XL, 'zy')
    PB = [(ZR, YS), (ZYS, YS), (ZG, YD - 0.015), (ZST, YD - 0.015), (ZST, YR - 0.015), (ZR, YR - 0.015)]
    prism(Drop(g, UP, DOWN, (1, 0, 0), (-1, 0, 0)), PB, -XL, XL, 'zy')
    prism(Drop(g, UP, (-1, 0, 0)), PB, XL, XS, 'zy')
    prism(Drop(g, UP, (1, 0, 0)), PB, -XS, -XL, 'zy')
    PC = [(3.45, 1.03), (ZN, 1.03), (ZYS, YS), (3.45, YS)]
    for s in (1, -1):
        prism(g, PC, *sorted((s * XL, s * XS)), 'zy')
    # güverteler: ön (sürücü, radyatör, motor) ve arka (kule halkası çevresi, 1 cm alçak)
    prism(Drop(g, DOWN), [(ZST, YD - 0.015), (ZG + 0.001, YD - 0.015), (ZG - 0.025, YD), (ZST, YD)], -XS, XS, 'zy')
    # arka güverte iki yarım (halka deliği UV'de boş kalmasın: yarımların oyuğuna başka adalar girer)
    for s in (1, -1):
        arc = [(s * 0.95 * math.sin(math.pi * k / 24), 0.95 * math.cos(math.pi * k / 24)) for k in range(25)]
        poly = [(0.0, ZR), (s * XS, ZR), (s * XS, ZST), (0.0, ZST)] + arc
        plate(Drop(g, DOWN), poly if s > 0 else poly[::-1], [], YR - 0.015, YR, 'xz')
    # çamurluklar ve aşağı kıvrık dış kenar
    PF = [(-1.36, 1.10), (ZR, 1.222), (3.45, 1.222), (3.95, 1.047), (3.95, 1.06), (3.45, YS), (ZR, YS), (-1.36, 1.113)]
    PL = [(-1.36, 1.053), (ZR, YS - 0.06), (3.45, YS - 0.06), (3.95, 1.00), (3.95, 1.06), (3.45, YS), (ZR, YS), (-1.36, 1.113)]
    for s in (1, -1):
        prism(g, PF, *sorted((s * XS, s * XF)), 'zy')
        prism(g, PL, *sorted((s * XF, s * (XF + 0.008))), 'zy')
        with g.lvl(1):
            for zz in (-0.25, 0.85, 1.95, 3.05):
                boxr(g, *sorted((s * (XF + 0.008), s * (XF + 0.016))), YS - 0.062, YS + 0.002, zz - 0.04, zz + 0.04)
        with g.lvl(2):
            nut_line(g, (s * (XF + 0.008), YS - 0.03, -1.10), (s * (XF + 0.008), YS - 0.03, 3.40), 26, (s, 0, 0), 0.016)
        # çamurluk altı payandaları (gövde yanına kaynaklı üçgen sac)
        with g.lvl(1):
            for zz in (3.0, 2.0, 1.0, 0.0, -0.9):
                prism(g, [(s * XL, YS - 0.013), (s * 1.30, YS - 0.013), (s * XL, 1.06)], zz - 0.004, zz + 0.004, 'xy')
    # kaynak dikişleri
    with g.lvl(1):
        for s in (1, -1):
            weld(g, [(s * XS, YD, 3.18), (s * XS, YD, ZST)])
            weld(g, [(s * XS, YR, ZST), (s * XS, YR, ZR)])
            weld(g, [(s * XS, 1.03, ZN), (s * XS, YD - 0.008, ZG - 0.01)])
            weld(g, [(s * XS, YS, 3.45), (s * XS, YS, ZR)])
            weld(g, [(s * XS, YS, ZR), (s * XS, YR, ZR)])
            weld(g, [(s * XL, 0.85, ZR), (s * XL, YS, ZR)])
        weld(g, [(-XS, YD - 0.008, ZG - 0.01), (XS, YD - 0.008, ZG - 0.01)])
        weld(g, [(-XS, 1.03, ZN), (XS, 1.03, ZN)])
        weld(g, [(-XS, YR, ZR), (XS, YR, ZR)])
        weld(g, [(-XL, 0.85, ZR), (XL, 0.85, ZR)])
        weld(g, [(-XS, YD, ZST), (XS, YD, ZST)])
        weld(g, [(-XL, YB + 0.002, 3.30), (XL, YB + 0.002, 3.30)])
    # kule taban halkası (gövdede, cıvatalı)
    lathe2(g, (0, 0, 0), 'y', [(0.99, YR), (1.12, YR), (1.12, YR + 0.013), (0.99, YR + 0.013)], closed=True, n=64, drop=(0,), split=(2,), ns=8)
    with g.lvl(2):
        for k in range(24):
            nut(g, azp(1.075, 7.5 + 15 * k, YR + 0.013), (0, 1, 0), 0.022)


# ================================================================ YÜRÜYÜŞ TAKIMI
def track_nodes(zi):
    e = SPEC.ein
    nodes = [((zi, IDY), IDR + e, 0.0)]
    for z in RWZ[::-1]:
        nodes.append(((z, RWY), RWR + e, 0.0))
    nodes.append(((SPZ, SPY), SPR, 0.026))
    for z, sg in zip(RRZ, (0.012, 0.012, 0.012, 0.024)):
        nodes.append(((z, RRY), RRR + e, sg))
    return nodes


IDZ, _NODES, _PTS = None, None, None


def loop_pins():
    global IDZ, _NODES, _PTS
    if _PTS is None:
        IDZ, _NODES, _PTS = fit_loop(track_nodes, N_SHOES, SPEC.pitch, IDZ0, span=0.25)
    return resample(_PTS, N_SHOES, 0.37)


def arm(g, s, pv, wh, w0=0.105, w1=0.09, x0=1.02, x1=1.066):
    """Burulma çubuğu kolu: pv (z, y) mafsal, wh (z, y) teker mili; kol x0..x1 düzleminde (düzey 1: uzakta tekerin arkasında)."""
    with g.lvl(1):
        _arm(g, s, pv, wh, w0, w1, x0, x1)


def _arm(g, s, pv, wh, w0, w1, x0, x1):
    P0, P1 = Vector(pv), Vector(wh)
    u = (P1 - P0).normalized()
    nrm = Vector((-u.y, u.x))
    poly = [tuple(P0 + nrm * w0 / 2), tuple(P1 + nrm * w1 / 2), tuple(P1 - nrm * w1 / 2), tuple(P0 - nrm * w0 / 2)]
    prism(g, poly, *sorted((s * x0, s * x1)), 'zy')
    cyl(g, (s * (x0 + x1) / 2, P1.y, P1.x), 0.07, x1 - x0 + 0.012, 'x', n=16)
    # mafsal: gövde yanındaki burulma çubuğu yatağı ve flanşı
    cyl(g, (s * (XL + x1) / 2, P0.y, P0.x), 0.074, x1 - XL, 'x', n=16)
    cyl(g, (s * (XL + 0.009), P0.y, P0.x), 0.115, 0.018, 'x', n=20, lvl=1)
    with g.lvl(2):
        nut_ring(g, (s * (XL + 0.018), P0.y, P0.x), (s, 0, 0), 0.093, 6, 0.02)
        grease(g, (s * x1, P0.y + 0.03, P0.x), (s, 0, 0), 0.008)


def running_gear(g, pins):
    sph = sprocket_phase(pins, (SPZ, SPY), SPR)
    for s in (1, -1):
        xc = s * TX
        track(g, xc, s, pins, SPEC)
        # yol tekerlekleri ve kolları: ilk ikisi arkaya (mafsal önde), son üçü öne (mafsal arkada) uzanır (TM 9-1729C)
        for i, z in enumerate(RWZ):
            road_wheel(g, xc, z, RWY, s, R=RWR, w=0.115, gap=0.07, nuts=12)
            pz = z + 0.30 if i < 2 else z - 0.30
            arm(g, s, (pz, 0.55), (z, RWY))
            # tampon (volüt yay): kolun üstünde gövdeye bağlı
            bz = z + 0.17 if i < 2 else z - 0.17
            with g.lvl(1):
                boxr(g, s * XL, s * 1.07, 0.74, 0.80, bz - 0.06, bz + 0.06, bev=0.006)
                cyl(g, (s * 1.045, 0.67, bz), 0.042, 0.13, 'y', n=12, r2=0.036)
                cyl(g, (s * 1.045, 0.615, bz), 0.03, 0.02, 'y', BLACK_C, RUBBER, n=10)
            # amortisör (çift etkili): 1., 2., 4. ve 5. kolda
            if i != 2:
                t = 0.42
                lo = (s * 1.043, RWY + (0.55 - RWY) * t, z + (pz - z) * t)
                hz = z - 0.20 if i < 2 else z + 0.20
                hi_ = (s * 1.043, 0.85, hz)
                strut_static(g, lo, hi_, 0.03, eye=0.028, lvl=1)
                with g.lvl(1):
                    boxr(g, s * XL, s * 1.07, 0.83, 0.87, hz - 0.035, hz + 0.035, bev=0.005)
        # üst makaralar (gövde yanındaki dökme ayaklarda)
        for z in RRZ:
            roller(g, xc, z, RRY, s)
            with g.lvl(1):
                boxr(g, s * XL, s * 1.075, RRY - 0.06, RRY + 0.06, z - 0.05, z + 0.05, bev=0.008)
                cyl(g, (s * 1.09, RRY, z), 0.034, 0.04, 'x', n=10)
        # ön dişli ve son tahrik yuvası
        cyl(g, (s * (XL + 1.10) / 2, SPY, SPZ), 0.20, 1.10 - XL, 'x', n=24)
        with g.lvl(2):
            nut_ring(g, (s * 1.10, SPY, SPZ), (s, 0, 0), 0.175, 12, 0.022)
        sprocket(g, xc, SPZ, SPY, s, sph, n_teeth=13, r_pitch=SPR, hub_to=s * 1.10)
        # gergi (dengeleyici) tekerleği: krank kolu arka tekerleğin koluna çubukla bağlı (TM 9-1729C par. 3d)
        road_wheel(g, xc, IDZ, IDY, s, R=IDR, w=0.115, gap=0.07, nuts=8)
        cp = (IDZ + 0.26, 0.74)
        arm(g, s, cp, (IDZ, IDY), w0=0.11, w1=0.09)
        lv = (cp[0] + 0.06, 0.585)
        with g.lvl(1):
            prism(g, [(cp[0] - 0.035, cp[1]), (cp[0] + 0.035, cp[1]), (lv[0] + 0.028, lv[1]), (lv[0] - 0.028, lv[1])], *sorted((s * 1.02, s * 1.064)), 'zy')
        a5 = (RWZ[4] - 0.09, RWY + 0.049)
        with g.lvl(1):
            cylp(g, (s * 1.012, lv[1], lv[0]), (s * 1.012, a5[1], a5[0]), 0.018, n=8)
            for p in (lv, a5):
                cyl(g, (s * 1.012, p[1], p[0]), 0.028, 0.03, 'x', n=10)


# ================================================================ ÖN: eğik levha, burun, farlar, aletler
def tool_frame(g):
    """Öncü aletleri (kürek, balta, kazma, levye) eğik levhanın ortasında çerçevede (TM RA PD 122706)."""
    with g.at(Tr(*gp(0.0, 0.0)) @ Matrix(((1, 0, 0, 0), (0, GU.y, GN.y, 0), (0, GU.z, GN.z, 0), (0, 0, 0, 1)))):
        # çerçeve: köşebent dikdörtgen, dört ayak
        for (y0, y1) in ((0.10, 0.115), (0.635, 0.65)):
            boxr(g, -0.42, 0.42, y0, y1, 0.02, 0.05)
        for x0 in (-0.42, 0.405):
            boxr(g, x0, x0 + 0.015, 0.10, 0.65, 0.02, 0.05)
        with g.lvl(1):
            for (xx, yy) in ((-0.40, 0.11), (0.40, 0.11), (-0.40, 0.64), (0.40, 0.64)):
                boxr(g, xx - 0.025, xx + 0.025, yy - 0.02, yy + 0.02, 0.0, 0.02)
        WOOD = WOOD_C
        # kürek: sap enine, ağız sağda
        cylp(g, (-0.36, 0.22, 0.075), (0.12, 0.22, 0.075), 0.017, WOOD, K.WOOD, n=8)
        with g.lvl(1):
            box(g, (-0.385, 0.22, 0.075), (0.05, 0.10, 0.02), WOOD, K.WOOD, bev=0.006)
            prism(g, [(0.12, 0.17), (0.34, 0.15), (0.38, 0.22), (0.34, 0.29), (0.12, 0.27)], 0.066, 0.074, 'xy', STEEL_C, STEEL)
        # balta
        cylp(g, (-0.30, 0.34, 0.075), (0.22, 0.34, 0.075), 0.016, WOOD, K.WOOD, n=8)
        with g.lvl(1):
            prism(g, [(0.20, 0.31), (0.30, 0.30), (0.30, 0.42), (0.26, 0.40), (0.20, 0.37)], 0.066, 0.086, 'xy', STEEL_C, STEEL)
        # kazma
        cylp(g, (-0.34, 0.46, 0.075), (0.20, 0.46, 0.075), 0.019, WOOD, K.WOOD, n=8)
        with g.lvl(1):
            hexa(g, [(0.19, 0.38, 0.06), (0.23, 0.38, 0.06), (0.23, 0.38, 0.09), (0.19, 0.38, 0.09),
                     (0.20, 0.56, 0.064), (0.22, 0.56, 0.064), (0.22, 0.56, 0.086), (0.20, 0.56, 0.086)], STEEL_C, STEEL)
        # levye
        cylp(g, (-0.38, 0.56, 0.072), (0.36, 0.56, 0.072), 0.013, STEEL_C, STEEL, n=8)
        # kayışlar ve tokalar
        with g.lvl(2):
            for xx in (-0.22, 0.02):
                for yy in (0.22, 0.34, 0.46, 0.56):
                    box(g, (xx, yy, 0.096), (0.03, 0.06, 0.006), CANVAS_C, CANVAS)
                    box(g, (xx, yy - 0.03, 0.099), (0.034, 0.012, 0.004), BRIGHT_C, BRIGHT)


def headlight(g, s):
    """Far (kapaklı sızdırmaz far) ve çalı koruması; yanında karartma lambası (düzey 1)."""
    with g.lvl(1):
        _headlight(g, s)


def _headlight(g, s):
    c = Vector(gp(s * 0.80, 0.24))
    with g.at(Tr(*c)):
        boxr(g, -0.05, 0.05, 0.0, 0.035, -0.06, 0.04, bev=0.006)
        cylp(g, (0, 0.03, -0.02), (0, 0.11, -0.02), 0.022, n=10)
        lathe(g, (0, 0.17, -0.02), 'z', [(0.0, -0.06), (0.06, -0.06), (0.085, -0.035), (0.09, 0.03), (0.083, 0.05), (0.0, 0.05)], n=20)
        cyl(g, (0, 0.17, 0.034), 0.074, 0.01, 'z', LAMP, GLASS, n=20)
        with g.lvl(1):
            torus(g, (0, 0.17, 0.04), 'z', 0.08, 0.006, n=20, m=5)
            # koruma: iki kavisli çubuk ve taban
            for dx in (-0.075, 0.075):
                tube(g, [(dx, 0.02, 0.02), (dx, 0.10, 0.10), (dx, 0.22, 0.12), (dx * 0.6, 0.28, 0.07), (dx * 0.3, 0.29, -0.04)], 0.009, None, PAINT, n=6)
            tube(g, [(-0.075, 0.22, 0.12), (0.075, 0.22, 0.12)], 0.009, None, PAINT, n=6)
    # karartma lambası (küçük, içeride)
    c2 = Vector(gp(s * 0.62, 0.20))
    with g.at(Tr(*c2)), g.lvl(1):
        boxr(g, -0.035, 0.035, 0.0, 0.03, -0.03, 0.03)
        box(g, (0, 0.075, 0.0), (0.07, 0.06, 0.05), bev=0.008)
        box(g, (0, 0.075, 0.026), (0.05, 0.022, 0.004), 0x6A2020, GLASS)


def front(g):
    tool_frame(g)
    for s in (1, -1):
        headlight(g, s)
        # kaldırma gözü (eğik levhanın üst köşesi)
        with g.lvl(1):
            c = Vector(gp(s * 1.00, 0.70))
            box(g, tuple(c + GN * 0.01), (0.10, 0.02, 0.12), M=Matrix.Rotation(rad(30), 4, 'X'))
            torus(g, tuple(c + GN * 0.06), (1, 0, 0), 0.045, 0.014, n=12, m=6)
        # çeki demiri ve pimi (alt burun)
        p = Vector(npt(s * 0.52, 0.16))
        with g.at(basis(p, NN, NU)):
            boxr(g, -0.075, 0.075, -0.06, 0.06, 0.0, 0.03, bev=0.006)
            for dx in (-0.045, 0.045):
                boxr(g, dx - 0.012, dx + 0.012, -0.045, 0.045, 0.03, 0.11, bev=0.004)
            cyl(g, (0, 0, 0.085), 0.016, 0.13, 'x', STEEL_C, STEEL, n=8)
            torus(g, (0, -0.02, 0.135), (1, 0, 0), 0.05, 0.016, STEEL_C, STEEL, n=12, m=6, lvl=1)
        # son tahrik muayene kapağı (alt burunda cıvatalı yuvarlak kapak)
        p = Vector(npt(s * 0.60, 0.46))
        with g.at(basis(p, NN, NU)):
            cyl(g, (0, 0, 0.008), 0.17, 0.016, 'z', n=24, bev=0.005)
            with g.lvl(2):
                for k in range(12):
                    a = 2 * math.pi * k / 12
                    nut(g, (0.145 * math.cos(a), 0.145 * math.sin(a), 0.016), (0, 0, 1), 0.024)
            with g.lvl(1):
                box(g, (0, 0, 0.03), (0.12, 0.03, 0.03), bev=0.006)
        # yedek palet pabuçları (ön çamurlukta, çerçevede iki pabuç)
        ang = math.atan2(YS - 1.06, 0.5)
        up = Vector((0, math.sin(ang), -math.cos(ang)))
        nrm = Vector((0, math.cos(ang), math.sin(ang)))
        for k, t in enumerate((0.13, 0.30)):
            cz = 3.45 + t * math.cos(ang)
            M = Matrix.Identity(4)
            X = Vector((1, 0, 0))
            for r_ in range(3):
                M[r_][0], M[r_][1], M[r_][2] = X[r_], up[r_], nrm[r_]
            cy = YS - t * math.sin(ang) + 0.10 / math.cos(ang) * 0 + 0.10 * nrm.y
            cz = cz + 0.10 * nrm.z
            Mw = Tr(s * 1.205, cy, cz) @ M
            spare_shoe(g, Mw, SPEC, side=s, lvl=1)
            with g.at(Mw):
                box(g, (0, 0, -0.061), (0.35, 0.06, 0.082))
                with g.lvl(1):
                    box(g, (0, 0, 0.046), (0.42, 0.03, 0.01), STEEL_C, STEEL)
                    for dx in (-0.205, 0.205):
                        box(g, (dx, 0, -0.0), (0.012, 0.03, 0.10), STEEL_C, STEEL)
    # sirenin (sol) ve anten ayağı (sağ)
    c = Vector(gp(0.58, 0.55))
    with g.at(Tr(*c)):
        boxr(g, -0.04, 0.04, 0.0, 0.02, -0.04, 0.04)
        cylp(g, (0, 0.0, 0), (0, 0.12, 0), 0.016, n=8)
        cylp(g, (0, 0.14, -0.10), (0, 0.14, 0.04), 0.055, n=16, r2=0.045)
        lathe(g, (0, 0.14, 0.04), 'z', [(0.045, 0.0), (0.05, 0.03), (0.075, 0.07), (0.07, 0.072), (0.04, 0.03), (0.035, 0.0)], n=16, closed=True)
        with g.lvl(1):
            cyl(g, (0, 0.14, -0.10), 0.05, 0.02, 'z', n=14)
    c = Vector(gp(-0.58, 0.55))
    with g.at(Tr(*c)):
        cylp(g, (0, 0.0, 0), (0, 0.05, 0), 0.07, n=16)
        cylp(g, (0, 0.05, 0), (0, 0.13, 0), 0.04, BLACK_C, BLACK, n=12)
        cylp(g, (0, 0.13, 0), (0, 0.48, 0), 0.012, STEEL_C, STEEL, n=6)
        with g.lvl(2):
            nut_ring(g, (0, 0.05, 0), (0, 1, 0), 0.055, 4, 0.016)
    # sürücü bölmesi: ilk yardım çantası (sol ön köşe)
    with g.lvl(1):
        boxr(g, 0.98, 1.12, YD, YD + 0.12, 2.96, 3.16, bev=0.012)
        box(g, (1.05, YD + 0.12, 3.06), (0.12, 0.012, 0.16), bev=0.004)


# ================================================================ GÜVERTE
def hatch(g, x, z, side):
    """Sürücü / yardımcı sürücü kapağı: yükseltilmiş çerçeve, yandaki dikey mil çevresinde kalkıp dönen kapak, kapakta
    döner periskop ve koruması, tutamak, kilit."""
    y0 = YD
    lathe(g, (x, y0, z), 'y', [(0.268, 0.0), (0.31, 0.0), (0.31, 0.026), (0.296, 0.036), (0.268, 0.036)], n=32, closed=True)
    lathe(g, (x, y0, z), 'y', [(0.0, 0.074), (0.19, 0.07), (0.25, 0.062), (0.266, 0.052), (0.266, 0.036), (0.0, 0.036)], n=32)
    # periskop (M6) dönen yuvada, kapağın önünde
    pz = z + 0.11
    with g.lvl(1):
        cyl(g, (x, y0 + 0.085, pz), 0.075, 0.03, 'y', n=18)
        box(g, (x, y0 + 0.15, pz), (0.17, 0.11, 0.075), bev=0.01)
        box(g, (x, y0 + 0.155, pz + 0.038), (0.13, 0.05, 0.004), GLW, GLASS)
        # koruma: önde kavisli çubuk
        tube(g, [(x - 0.11, y0 + 0.072, pz - 0.05), (x - 0.12, y0 + 0.17, pz + 0.04), (x - 0.06, y0 + 0.235, pz + 0.10),
                 (x + 0.06, y0 + 0.235, pz + 0.10), (x + 0.12, y0 + 0.17, pz + 0.04), (x + 0.11, y0 + 0.072, pz - 0.05)], 0.011, None, PAINT, n=6)
        # tutamak ve kilit kolu
        tube(g, [(x - 0.07, y0 + 0.072, z - 0.12), (x - 0.06, y0 + 0.11, z - 0.13), (x + 0.06, y0 + 0.11, z - 0.13), (x + 0.07, y0 + 0.072, z - 0.12)],
             0.01, STEEL_C, STEEL, n=6)
        box(g, (x + side * 0.15, y0 + 0.078, z - 0.06), (0.09, 0.012, 0.025), STEEL_C, STEEL)
    # dönme mili (kapak yana açılır): dış yanda
    mx = x + side * 0.30
    with g.lvl(1):
        cylp(g, (mx, y0, z - 0.05), (mx, y0 + 0.11, z - 0.05), 0.035, n=12)
        box(g, (mx - side * 0.05, y0 + 0.06, z - 0.05), (0.10, 0.035, 0.05), bev=0.008)
    with g.lvl(2):
        for k in range(10):
            a = 2 * math.pi * (k + 0.5) / 10
            nut(g, (x + 0.289 * math.sin(a), y0 + 0.036, z + 0.289 * math.cos(a)), (0, 1, 0), 0.016)


def grille(g, x0, x1, z0, z1, n, frame_h=0.022, slat=0.0075):
    """Panjurlu ızgara: çerçeve, koyu dip, eğik panjur çubukları (enine)."""
    t = 0.022
    boxr(g, x0, x1, YD, YD + frame_h, z0, z0 + t)
    boxr(g, x0, x1, YD, YD + frame_h, z1 - t, z1)
    boxr(g, x0, x0 + t, YD, YD + frame_h, z0 + t, z1 - t)
    boxr(g, x1 - t, x1, YD, YD + frame_h, z0 + t, z1 - t)
    quad(g, [(x0 + t, YD + 0.005, z0 + t), (x1 - t, YD + 0.005, z0 + t), (x1 - t, YD + 0.005, z1 - t), (x0 + t, YD + 0.005, z1 - t)], UP, 0x151515, BLACK)
    with g.lvl(1):
        step = (z1 - z0 - 2 * t) / n
        for k in range(n):
            zz = z0 + t + step * (k + 0.5)
            box(g, ((x0 + x1) / 2, YD + frame_h * 0.55, zz), (x1 - x0 - 2 * t, slat * 0.6, step * 0.86), M=Matrix.Rotation(rad(35), 4, 'X'))
    with g.lvl(2):
        nut_line(g, (x0 + 0.011, YD + frame_h, z0 + 0.04), (x0 + 0.011, YD + frame_h, z1 - 0.04), 4, (0, 1, 0), 0.015)
        nut_line(g, (x1 - 0.011, YD + frame_h, z0 + 0.04), (x1 - 0.011, YD + frame_h, z1 - 0.04), 4, (0, 1, 0), 0.015)


def cap(g, x, z, r=0.075, hinge_side=1):
    """Yuvarlak dolum kapağı: kapak düzey 0'da (altındaki güverte uzak görünüşte kara leke olmasın), halka, menteşe, kulp
    düzey 1."""
    lathe(g, (x, YD, z), 'y', [(0.0, 0.03), (r * 0.7, 0.028), (r, 0.02), (r, 0.004)], n=14)
    with g.lvl(1):
        _cap(g, x, z, r, hinge_side)


def _cap(g, x, z, r, hinge_side):
    lathe(g, (x, YD, z), 'y', [(r + 0.012, 0.0), (r + 0.024, 0.0), (r + 0.024, 0.008), (r + 0.012, 0.012)], n=20, closed=True)
    with g.lvl(1):
        hinge(g, (x + hinge_side * (r + 0.02), YD + 0.014, z), (0, 0, 1), 0.011, 0.07, 2)
        box(g, (x - hinge_side * (r - 0.01), YD + 0.034, z), (0.03, 0.012, 0.04), STEEL_C, STEEL)


BBT = 1.525 + (YS - YS0)      # akü kutusu kapağının üstü (dünya)
BCY = BBT + 0.04 + 0.075       # yedek namlu kabı ekseni: akü kutularının üstüne oturur


def barrel_case(g, z):
    """Yedek namlu kabı: güverteye enine yatar, uçlarda kapak, eyerler ve kayışlar (TM RA PD 122704/122706)."""
    y = BCY
    cyl(g, (0, y, z), 0.075, 2.50, 'x', n=20, caps=False)
    for s in (1, -1):
        lathe(g, (s * 1.25, y, z), (s, 0, 0), [(0.0, 0.07), (0.07, 0.068), (0.084, 0.055), (0.084, 0.0), (0.077, -0.01)], n=20)
        with g.lvl(1):
            cyl(g, (s * 1.24, y, z), 0.088, 0.02, 'x', n=20)
            box(g, (s * 1.24, y + 0.088, z), (0.02, 0.02, 0.05), STEEL_C, STEEL)
        # eyerler: güvertede iki, akü kutusunun üstünde bir
        for xx in (0.52, 1.27):
            yb = YD if xx < XS else BBT
            boxr(g, s * (xx - 0.03), s * (xx + 0.03), yb, y - 0.045, z - 0.07, z + 0.07)
            prism(g, [(z - 0.075, y - 0.06), (z + 0.075, y - 0.06), (z + 0.06, y - 0.03), (z - 0.06, y - 0.03)], *sorted((s * (xx - 0.032), s * (xx + 0.032))), 'zy')
            with g.lvl(1):
                lathe(g, (s * xx, y, z), (1, 0, 0), [(0.077, -0.018), (0.082, -0.018), (0.082, 0.018), (0.077, 0.018)], CANVAS_C, CANVAS, n=20, closed=True)
                box(g, (s * xx, y + 0.083, z), (0.045, 0.008, 0.03), BRIGHT_C, BRIGHT)


def battery_box(g, s):
    """Akü kutusu (çamurlukta, yuvarlak üst kenarlı), kapak menteşesi ve iki mandal."""
    x0, x1 = sorted((s * 1.155, s * 1.385))
    z0, z1 = 1.64, 2.30
    # kapak gövdeyle tek kapalı cisim: ayrı ince kapak levhası orta görünüşte kararıyordu
    boxr(g, x0, x1, YS, 1.525, z0, z1, bev=0.03, seg=2)
    with g.lvl(1):
        for zz in (z0 + 0.16, z1 - 0.16):
            box(g, (s * 1.389, 1.43, zz), (0.012, 0.06, 0.04), STEEL_C, STEEL, bev=0.003)
            box(g, (s * 1.391, 1.475, zz), (0.008, 0.03, 0.028), STEEL_C, STEEL)
        hinge(g, (s * 1.16, 1.525, (z0 + z1) / 2), (0, 0, 1), 0.012, 0.5, 4)
        tube(g, [(s * 1.39, 1.33, 1.85), (s * 1.42, 1.33, 1.88), (s * 1.42, 1.33, 2.06), (s * 1.39, 1.33, 2.09)], 0.009, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        tag1(g, (s * 1.386, 1.38, 1.75), (s, 0, 0), (0, 1, 0), 0.09, 0.05)


def exhaust_left(g):
    """M19A1: iki ana motorun ortak egzozu sol çamurlukta, aşağı eğik tel kafesli koruma içinde (afv_m19a1exhaust)."""
    x0, x1 = 1.152, 1.372
    band = [(0.98, YS + 0.004), (1.60, 1.40), (1.60, 1.64), (0.98, 1.36)]
    # koruma: iç yan ve üst dolu sac, dış yan ve arka ağız tel kafes (delikli sac deseni), kalın çerçeve
    prism(g, band, x0, x0 + 0.006, 'zy')
    prism(g, band, x1 - 0.005, x1, 'zy', pat=P_PERF)
    a = Vector((0.98, 1.36))
    b = Vector((1.60, 1.64))
    u = (b - a).normalized()
    nrm = Vector((-u.y, u.x))
    top = [tuple(a), tuple(b), tuple(b - nrm * 0.006), tuple(a - nrm * 0.006)]
    prism(g, top, x0, x1, 'zy')
    with g.lvl(1):
        for (p, q) in ((a, b), (Vector((0.98, YS + 0.004)), Vector((1.60, 1.40)))):
            for xx in (x0, x1):
                cylp(g, (xx, p.y, p.x), (xx, q.y, q.x), 0.012, n=6)
        boxr(g, x0, x1, 1.40, 1.64, 1.582, 1.645)
        boxr(g, x0, x1, YS + 0.004, 1.36, 0.98, 0.998, pat=P_PERF)
    # egzoz borusu: gövde yanından çıkar, korumanın altından arkaya ağzı açık
    cylp(g, (1.14, 1.33, 1.56), (1.26, 1.33, 1.56), 0.06, STEEL_C, STEEL, n=14)
    cylp(g, (1.26, 1.33, 1.56), (1.26, 1.30, 0.92), 0.058, STEEL_C, STEEL, n=14)
    lathe(g, (1.26, 1.30, 0.92), (0, -0.08, -1), [(0.058, 0.0), (0.06, 0.02), (0.048, 0.02), (0.046, 0.0)], 0x1A1816, STEEL, n=14, closed=True)
    with g.lvl(1):
        for zz in (1.18, 1.45):
            boxr(g, 1.20, 1.32, YS, 1.30 - (1.45 - zz) * 0.05, zz - 0.02, zz + 0.02, STEEL_C, STEEL)


def aux_gen(g):
    """M19A1 yardımcı motor-jeneratörü (sağ çamurluk, akü kutusunun arkası): tek silindirli hava soğutmalı motor, fan
    kapağı, karbüratör ve hava filtresi, jeneratör, şalter kutusu ve saat, susturucu, boru koruma kafesi
    (afv_m19a1auxgen, afv_m19a1front)."""
    xo, xi = -1.385, -1.155
    xc = (xo + xi) / 2
    boxr(g, xo, xi, YS, YS + 0.016, 0.80, 1.62)
    # motor karteri ve silindir (kanatçıklı)
    boxr(g, -1.36, -1.19, YS + 0.016, 1.43, 1.00, 1.26, bev=0.012)
    cyl(g, (xc + 0.01, 1.53, 1.13), 0.062, 0.20, 'y', STEEL_C, STEEL, n=14)
    with g.lvl(1):
        for k in range(7):
            cyl(g, (xc + 0.01, 1.45 + 0.025 * k, 1.13), 0.088, 0.008, 'y', STEEL_C, STEEL, n=14)
        box(g, (xc + 0.01, 1.645, 1.13), (0.15, 0.03, 0.15), STEEL_C, STEEL, bev=0.01)
        cylp(g, (xc + 0.01, 1.66, 1.13), (xc - 0.02, 1.70, 1.18), 0.01, BLACK_C, RUBBER, n=6)
    # fan kapağı (arka): yuvarlak sac kabuk, delikli ön
    lathe(g, (xc, 1.40, 0.95), 'z', [(0.0, -0.06), (0.13, -0.06), (0.15, -0.04), (0.15, 0.06), (0.12, 0.07), (0.0, 0.07)], n=22)
    with g.lvl(1):
        cyl(g, (xc, 1.40, 0.888), 0.11, 0.006, 'z', 0x262624, PAINT, n=20, pat=P_PERF)
    # jeneratör (öne bağlı), uç kapağı, bağlantı kutusu
    cyl(g, (xc, 1.36, 1.38), 0.10, 0.22, 'z', n=20)
    with g.lvl(1):
        cyl(g, (xc, 1.36, 1.495), 0.085, 0.02, 'z', n=18)
        box(g, (xc, 1.47, 1.38), (0.08, 0.03, 0.10), bev=0.006)
        for zz in (1.30, 1.46):
            cyl(g, (xc, 1.36, zz), 0.104, 0.014, 'z', n=20)
    # karbüratör ve yağ banyolu hava filtresi (iç yanda)
    with g.lvl(1):
        box(g, (-1.18, 1.40, 1.10), (0.05, 0.06, 0.06), STEEL_C, STEEL, bev=0.005)
        cyl(g, (-1.18, 1.50, 1.10), 0.045, 0.13, 'y', n=14)
        cyl(g, (-1.18, 1.57, 1.10), 0.05, 0.015, 'y', n=14)
    # şalter kutusu, saat (dışa bakar)
    boxr(g, -1.385, -1.20, YS + 0.016, 1.47, 1.505, 1.60, bev=0.008)
    with g.lvl(1):
        gauge(g, (-1.385, 1.41, 1.555), (-1, 0, 0), (0, 1, 0), 0.025, col=BLACK_C, cls=BLACK)
        box(g, (-1.39, 1.33, 1.53), (0.01, 0.03, 0.02), BLACK_C, BLACK)
        tag1(g, (-1.386, 1.33, 1.575), (-1, 0, 0), (0, 1, 0), 0.04, 0.03)
    # susturucu ve çıkış (dışa, arkaya)
    with g.lvl(1):
        cylp(g, (xc + 0.02, 1.47, 1.02), (-1.30, 1.60, 0.90), 0.02, STEEL_C, STEEL, n=8)
        cyl(g, (-1.30, 1.62, 0.86), 0.04, 0.14, 'z', STEEL_C, STEEL, n=12)
        cylp(g, (-1.30, 1.62, 0.79), (-1.37, 1.60, 0.78), 0.015, 0x1A1816, STEEL, n=8)
        # yakıt borusu
        tube(g, [(-1.18, 1.40, 1.05), (-1.17, 1.30, 0.98), (-1.16, 1.26, 0.90)], 0.006, BRASS_C, BRASS, n=5)
    # boru koruma kafesi (dört dikme, üst çerçeve, çapraz)
    R_ = 0.016
    zs = (0.82, 1.615)
    xs = (-1.375, -1.165)
    for xx in xs:
        for zz in zs:
            cylp(g, (xx, YS + 0.016, zz), (xx, 1.72, zz), R_, n=8)
    for zz in zs:
        cylp(g, (xs[0], 1.72, zz), (xs[1], 1.72, zz), R_, n=8)
    for xx in xs:
        cylp(g, (xx, 1.72, zs[0]), (xx, 1.72, zs[1]), R_, n=8)
    with g.lvl(1):
        cylp(g, (xs[0], 1.50, zs[0]), (xs[0], 1.50, zs[1]), R_ * 0.8, n=6)
        for xx in xs:
            for zz in zs:
                boxr(g, xx - 0.03, xx + 0.03, YS + 0.016, YS + 0.026, zz - 0.03, zz + 0.03)


def _fender(g, fn):
    """Çamurluk donanımı eski çamurluk seviyesinde (YS0) yazıldı: YS'yi geçici geri alıp farkı öteleyerek kurar."""
    global YS
    keep = YS
    YS = YS0
    try:
        with g.at(Tr(0, keep - YS0, 0)):
            fn()
    finally:
        YS = keep


def deck(g):
    # sürücü (sol) ve yardımcı sürücü (sağ) kapakları
    hatch(g, 0.64, 2.86, 1)
    hatch(g, -0.64, 2.86, -1)
    # havalandırma kubbesi (kapakların arası)
    lathe(g, (0, YD, 3.00), 'y', [(0.0, 0.09), (0.07, 0.085), (0.105, 0.06), (0.118, 0.03), (0.118, 0.0), (0.0, 0.0)], n=20)
    with g.lvl(2):
        nut_ring(g, (0, YD + 0.005, 3.00), (0, 1, 0), 0.13, 8, 0.016)
    # radyatör ızgarası (kapakların arkası) ve motor ızgaraları (kulenin önü)
    grille(g, -0.58, 0.58, 2.28, 2.52, 8)
    grille(g, 0.07, 0.62, 1.36, 1.78, 13)
    grille(g, -0.62, -0.07, 1.36, 1.78, 13)
    with g.lvl(1):
        boxr(g, -0.07, 0.07, YD, YD + 0.012, 1.36, 1.78)
        for s in (1, -1):
            hinge(g, (s * 0.64, YD + 0.012, 1.57), (0, 0, 1), 0.012, 0.34, 3)
    # radyatör dolum kapakları (iki kabın arası) ve yakıt depo dolum kapakları
    cap(g, 0.30, 2.00, 0.065, 1)
    cap(g, -0.30, 2.00, 0.065, -1)
    cap(g, 0.88, 1.50, 0.08, 1)
    cap(g, -0.88, 1.50, 0.08, -1)
    g.oil.extend([((0.30, YD, 2.00), 0.16), ((-0.30, YD, 2.00), 0.16), ((0.88, YD, 1.50), 0.22), ((-0.88, YD, 1.50), 0.22)])
    # yedek namlu kapları (enine iki)
    barrel_case(g, 1.84)
    barrel_case(g, 2.16)
    _fender(g, lambda: (battery_box(g, 1), battery_box(g, -1), exhaust_left(g), aux_gen(g)))
    g.oil.append(((-1.27, 1.25 + YS - YS0, 1.10), 0.30))
    # motor bölmesi kapağı (arka güvertenin sol ön köşesi, kule sandıklarının altında kalan ince levha)
    boxr(g, 0.62, 1.08, YR, YR + 0.008, 0.98, 1.27)
    with g.lvl(1):
        for zz in (1.02, 1.23):
            hinge(g, (1.075, YR + 0.006, zz), (0, 0, 1), 0.006, 0.06, 2)
        box(g, (0.66, YR + 0.011, 1.12), (0.03, 0.006, 0.06), STEEL_C, STEEL)
    with g.lvl(2):
        nut_line(g, (0.64, YR + 0.008, 1.00), (1.06, YR + 0.008, 1.00), 6, (0, 1, 0), 0.013)
        nut_line(g, (0.64, YR + 0.008, 1.25), (1.06, YR + 0.008, 1.25), 6, (0, 1, 0), 0.013)
    # güverte cıvata sıraları (ön güverte erişim levhaları)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 1.10, YD, 1.34), (s * 1.10, YD, 2.56), 12, (0, 1, 0), 0.016)
            nut_line(g, (s * 0.92, YD, 2.56), (s * 0.92, YD, 3.16), 6, (0, 1, 0), 0.016)


# ================================================================ ARKA
def rear(g):
    zf = ZR
    # istif bölmesi çift kapağı
    for s in (1, -1):
        x0, x1 = sorted((s * 0.012, s * 0.78))
        boxr(g, x0, x1, 0.90, 1.28, zf - 0.014, zf, bev=0.005)
        with g.lvl(1):
            for yy in (0.97, 1.21):
                hinge(g, (s * 0.80, yy, zf - 0.012), (0, 1, 0), 0.014, 0.09, 3)
            tube(g, [(s * 0.08, 1.06, zf - 0.014), (s * 0.08, 1.06, zf - 0.05), (s * 0.08, 1.14, zf - 0.05), (s * 0.08, 1.14, zf - 0.014)],
                 0.009, STEEL_C, STEEL, n=6)
        # stop lambası ve koruması
        c = (s * 0.92, 1.12, zf)
        with g.at(Tr(*c)):
            boxr(g, -0.055, 0.055, -0.05, 0.05, -0.05, 0.0, bev=0.008)
            with g.lvl(1):
                box(g, (0, 0.022, -0.052), (0.07, 0.03, 0.004), 0x7A1E1A, GLASS)
                box(g, (0, -0.022, -0.052), (0.07, 0.03, 0.004), 0xB89A5A, GLASS)
                tube(g, [(-0.07, -0.05, 0.0), (-0.075, -0.06, -0.08), (-0.075, 0.07, -0.09), (0.075, 0.07, -0.09), (0.075, -0.06, -0.08), (0.07, -0.05, 0.0)],
                     0.008, None, PAINT, n=6)
        # kaldırma gözü (uzun, arka güverte köşesinde)
        with g.lvl(0):
            prism(g, [(-1.21, YR), (-1.03, YR), (-1.07, YR + 0.22), (-1.17, YR + 0.22)], *sorted((s * 1.03, s * 1.055)), 'zy')
            cyl(g, (s * 1.043, YR + 0.21, -1.12), 0.05, 0.026, 'x', n=14)
        with g.lvl(1):
            cyl(g, (s * 1.043, YR + 0.21, -1.12), 0.026, 0.03, 'x', 0x111111, BLACK, n=10)
        # çeki demirleri (alt arka levha)
        with g.lvl(1):
            p = Vector((s * 0.55, 0.70, -1.13))
            nrm = Vector((0, -0.352, -0.936))
            with g.at(basis(p, nrm, (0, 1, 0))):
                boxr(g, -0.06, 0.06, -0.05, 0.05, 0.0, 0.025, bev=0.005)
                for dx in (-0.035, 0.035):
                    boxr(g, dx - 0.01, dx + 0.01, -0.04, 0.04, 0.025, 0.09)
                cyl(g, (0, 0, 0.07), 0.014, 0.10, 'x', STEEL_C, STEEL, n=8)
    # çeki kancası (pintle)
    with g.at(Tr(0, 0.80, zf)):
        boxr(g, -0.09, 0.09, -0.08, 0.08, -0.03, 0.03, bev=0.006)
        box(g, (0, 0, -0.07), (0.07, 0.09, 0.08), bev=0.012)
        with g.lvl(1):
            torus(g, (0, -0.02, -0.14), (1, 0, 0), 0.045, 0.018, STEEL_C, STEEL, n=12, m=6, a0=rad(-30), a1=rad(210))
            box(g, (0, 0.05, -0.12), (0.03, 0.02, 0.04), STEEL_C, STEEL)
    with g.lvl(2):
        nut_line(g, (-0.80, YR - 0.03, zf), (0.80, YR - 0.03, zf), 10, (0, 0, -1), 0.018)


# ================================================================ KULE (dönen): halka, taban, sandıklar, kalkan, kulaklar
YF0, YF1 = 1.378, 1.40      # taban levhası
YSH = 2.20                  # kalkan üst kenarı (ötelemeden önce; dünyada 2,26: TM foto)
TY0 = TY - DYM              # muylu yüksekliği kule çerçevesinde
RSH0, RSH1 = 0.925, 0.937   # kalkan
OPN0, OPN1 = 164.0, 196.0   # kalkanın arka açıklığı (TM: arka kenar z -0,90)
SB0, SB1, SBR, SBY0 = 93.0, 128.0, 1.19, 1.91   # A1 yan sandıkları: açı, dış yarıçap, alt kenar (TM foto z -0,07…-0,64)
NET_C = 0x55573E


def container(g, az0, az1, side):
    """Kutu halkasının cephane sandığı: eğik kapak, menteşe, iki mandal, gömme kulp."""
    a0, a1 = (az0, az1) if side > 0 else (-az1, -az0)
    # gövdenin üstü atılır, kapak düzey 0'da (kapağın altındaki gizli üst yüz uzak görünüşte kara halka oluyordu)
    lathe(Drop(g, UP), (0, 0, 0), 'y', [(0.945, YF0), (1.27, YF0), (1.27, 1.662), (1.255, 1.675), (0.945, 1.722)], closed=True, n=4,
          a0=min(la(a0), la(a1)), a1=max(la(a0), la(a1)))
    lathe(Drop(g, DOWN), (0, 0, 0), 'y', [(0.95, 1.728), (1.258, 1.682), (1.278, 1.666), (1.278, 1.642), (1.272, 1.642), (1.272, 1.656), (1.255, 1.671), (0.95, 1.718)],
          closed=True, n=4, a0=min(la(a0), la(a1)) + 0.004, a1=max(la(a0), la(a1)) - 0.004)
    with g.lvl(1):
        w = a1 - a0
        for f in (0.25, 0.75):
            az = a0 + w * f
            c = Vector(azp(1.276, az, 1.635))
            nrm = Vector(azp(1.0, az, 0.0))
            with g.at(basis(c, nrm, (0, 1, 0))):
                box(g, (0, 0, 0.006), (0.04, 0.05, 0.012), STEEL_C, STEEL, bev=0.003)
                box(g, (0, 0.03, 0.009), (0.03, 0.02, 0.01), STEEL_C, STEEL)
        c = Vector(azp(1.271, a0 + w * 0.5, 1.53))
        nrm = Vector(azp(1.0, a0 + w * 0.5, 0.0))
        with g.at(basis(c, nrm, (0, 1, 0))):
            box(g, (0, 0, -0.001), (0.10, 0.045, 0.008), 0x1C1C1A, BLACK)
    with g.lvl(2):
        c = Vector(azp(1.271, a0 + (a1 - a0) * 0.5, 1.53))
        nrm = Vector(azp(1.0, a0 + (a1 - a0) * 0.5, 0.0))
        with g.at(basis(c, nrm, (0, 1, 0))):
            cylp(g, (-0.04, 0.0, 0.008), (0.04, 0.0, 0.008), 0.007, STEEL_C, STEEL, n=6)
        for f in (0.2, 0.8):
            hinge(g, azp(0.952, a0 + (a1 - a0) * f, 1.726), Vector(azp(1.0, a0 + (a1 - a0) * f + 90, 0.0)), 0.008, 0.06, 2)


def mount_yaw(g):
    # dönen halka, taban levhası (baklava sac), kovan kuyusu
    lathe2(g, (0, 0, 0), 'y', [(0.97, 1.355), (1.10, 1.355), (1.10, YF0), (0.97, YF0)], closed=True, n=40, drop=(0,), split=(2,), ns=8)
    plate(g, circle(0, 0, 0.975, 40), [rrect(-0.255, -0.35, 0.255, 0.72, 0.03)[::-1]], YF0, YF1, 'xz', pat=P_TREAD)
    open_box(g, -0.255, 0.255, 0.98, YF0, -0.35, 0.72, 0.008)
    with g.lvl(2):
        for k in range(7):
            nut(g, azp(1.035, -31.5 + 10.5 * k, YF0), (0, 1, 0), 0.02)
    # kutu halkası: 12 cephane sandığı (6 sol, 6 sağ; FM 44-62), arkada basamak, önde önlük ve kovan çıkışları
    A0, A1, GAP = 36.0, 177.0, 1.2
    w = (A1 - A0) / 6
    for side in (1, -1):
        for k in range(6):
            container(g, A0 + k * w + GAP / 2, A0 + (k + 1) * w - GAP / 2, side)
        # basamak (arka orta)
    arcb(g, 0.945, 1.27, YF0, 1.46, 177.6, 182.4, n=2)
    arcb(g, 1.00, 1.27, 1.46, 1.475, 177.6, 182.4, n=2, pat=P_PERF)
    arcb(g, 0.945, 0.975, YF0, 1.65, -36.0, 36.0, n=12)
    with g.lvl(1):
        for az in (-14.0, 14.0):
            c = Vector(azp(0.976, az, 1.47))
            nrm = Vector(azp(1.0, az, 0.0))
            with g.at(basis(c, nrm, (0, 1, 0))):
                box(g, (0, 0, -0.004), (0.13, 0.10, 0.008), 0x121212, BLACK)
                boxr(g, -0.075, 0.075, 0.05, 0.065, -0.004, 0.06)
    # kalkan (8 mm), üst kenarda kıvrık çubuk, birleşim lamaları ve cıvataları, tutamaklar
    for (a0, a1) in ((40.0, OPN0), (OPN1, 320.0)):
        arcb(g, RSH0, RSH1, YF1, YSH, a0, a1, n=26)
    arcb(g, RSH0, RSH1, YF1, 1.62, OPN0, OPN1, n=6)
    with g.lvl(1):
        for (a0, a1) in ((40.0, OPN0), (OPN1, 320.0)):
            arcb(g, RSH0 - 0.004, RSH1 + 0.006, YSH - 0.012, YSH + 0.006, a0, a1, n=26)
        lathe(g, (0, 0, 0), 'y', [(RSH0 - 0.004, 1.608), (RSH1 + 0.006, 1.608), (RSH1 + 0.006, 1.626), (RSH0 - 0.004, 1.626)],
              closed=True, n=6, a0=la(OPN0), a1=la(OPN1))
        # açıklığın kenar köşebentleri
        for (a0, a1) in ((OPN0 - 1.8, OPN0), (OPN1, OPN1 + 1.8)):
            arcb(g, RSH1, RSH1 + 0.012, YF1 + 0.06, YSH - 0.012, a0, a1, n=1)
    with g.lvl(2):
        for az in (OPN0 - 0.9, OPN1 + 0.9):
            for yy in (1.66, 1.78, 1.90, 2.02, 2.14):
                nut(g, azp(RSH1 + 0.012, az, yy), Vector(azp(1.0, az, 0.0)), 0.015)
        for az in (60.0, 135.0, 225.0, 300.0):
            arcb(g, RSH1, RSH1 + 0.01, 1.68, YSH - 0.012, az - 2.2, az + 2.2, n=2)
        for az in (72.0, 150.0, 210.0, 288.0):
            p0 = Vector(azp(RSH1, az - 4.0, 2.06))
            p1 = Vector(azp(RSH1, az + 4.0, 2.06))
            o0 = Vector(azp(RSH1 + 0.06, az - 4.0, 2.06))
            o1 = Vector(azp(RSH1 + 0.06, az + 4.0, 2.06))
            tube(g, [tuple(p0), tuple(o0), tuple(o1), tuple(p1)], 0.011, None, PAINT, n=6)
    with g.lvl(2):
        for az in (60.0, 135.0, 225.0, 300.0):
            for yy in (1.74, 1.86, 1.98, 2.10):
                nut(g, azp(RSH1 + 0.01, az, yy), Vector(azp(1.0, az, 0.0)), 0.016)
    # ön bölmeler: kalkanın ön uçları, içte dikey duvar + kulak (ön zırh; FM 44-62 "front shields")
    for s in (1, -1):
        xe = RSH0 * math.sin(rad(40.0))
        ze = RSH0 * math.cos(rad(40.0))
        boxr(g, *sorted((s * 0.44, s * xe)), YF1, YSH, ze - 0.012, ze)
        low = [(0.12, YF1), (0.86, YF1), (0.93, 1.60), (0.95, YSH - 0.09), (0.94, YSH), (0.12, YSH)]
        prism(g, low, *sorted((s * 0.44, s * 0.4527)), 'zy')
        # kulak: kalkan üstünde, dışa 12° yatık
        tip = bez((0.94, YSH), (0.66, YSH + 0.18), (0.13, YSH + 0.64), 10)
        ear = tip + [(0.07, YSH + 0.60), (0.36, YSH)]
        hole = circle(0.17, YSH + 0.53, 0.032, 10)[::-1]
        with g.at(Tr(s * 0.44, YSH, 0) @ Matrix.Rotation(rad(-12.0 * s), 4, 'Z') @ Tr(-s * 0.44, -YSH, 0)):
            plate(g, ear, [hole], *sorted((s * 0.44, s * 0.4527)), 'zy')
            with g.lvl(1):
                cylp(g, (s * 0.44, YSH + 0.006, 0.38), (s * 0.44, YSH + 0.006, 0.92), 0.012, n=6)
        with g.lvl(2):
            nut_line(g, (s * 0.4527, YSH - 0.03, 0.20), (s * 0.4527, YSH - 0.03, 0.86), 7, (s, 0, 0), 0.016)
            nut_line(g, (s * 0.4527, 1.44, 0.20), (s * 0.4527, 1.44, 0.80), 6, (s, 0, 0), 0.016)
        # bölme dışı: kalkan ön ucuyla iç duvar arası üst kenar lamaları
        with g.lvl(1):
            boxr(g, *sorted((s * 0.4527, s * (xe - 0.01))), YSH - 0.012, YSH, ze - 0.04, ze)
    # M19A1 hazır tarak sandıkları: kalkanın iki yanında, üstü kalkanla aynı, menteşeli kapak (TM RA PD 122707, 114725B)
    for s_ in (1, -1):
        b0, b1 = sorted((s_ * SB0, s_ * SB1))
        arcb(g, RSH1, SBR, SBY0, YSH + 0.01, b0, b1, n=6, drop=(2,))
        arcb(g, RSH1 - 0.004, SBR + 0.008, YSH + 0.01, YSH + 0.024, b0 - 0.6, b1 + 0.6, n=6, drop=(0,))
        with g.lvl(1):
            for f in (0.08, 0.92):
                az = b0 + (b1 - b0) * f
                arcb(g, RSH1, SBR - 0.02, SBY0 - 0.05, SBY0, az - 1.0, az + 1.0, n=1)
            for f in (0.3, 0.7):
                az = b0 + (b1 - b0) * f
                c = Vector(azp(SBR + 0.004, az, YSH - 0.03))
                with g.at(basis(c, Vector(azp(1.0, az, 0.0)), (0, 1, 0))):
                    box(g, (0, 0, 0.004), (0.04, 0.05, 0.01), STEEL_C, STEEL, bev=0.003)
                    box(g, (0, 0.03, 0.008), (0.03, 0.02, 0.01), STEEL_C, STEEL)
        with g.lvl(2):
            for f in (0.2, 0.5, 0.8):
                hinge(g, azp(RSH1 + 0.01, b0 + (b1 - b0) * f, YSH + 0.026), Vector(azp(1.0, b0 + (b1 - b0) * f + 90, 0.0)), 0.008, 0.07, 2)
            c = Vector(azp((RSH1 + SBR) / 2 + 0.06, (b0 + b1) / 2, YSH + 0.024))
            tube(g, [tuple(c + Vector(azp(0.06, (b0 + b1) / 2 + 90, 0.0))), tuple(c + Vector(azp(0.06, (b0 + b1) / 2 + 90, 0.03))),
                     tuple(c + Vector(azp(0.06, (b0 + b1) / 2 - 90, 0.03))), tuple(c + Vector(azp(0.06, (b0 + b1) / 2 - 90, 0.0)))], 0.007, STEEL_C, STEEL, n=5)
    # kamuflaj ağı rulosu (arka sağ, sandık kapaklarının üstünde, iki kayışla kalkana bağlı)
    with g.lvl(1):
        ra0, ra1 = -161.0, -133.0
        torus(g, (0, 1.80, 0), 'y', 1.035, 0.088, NET_C, CANVAS, n=14, m=10, a0=la(ra0), a1=la(ra1), pat=P_WEAVE)
        for az in (ra0, ra1):
            c = Vector(azp(1.035, az, 1.80))
            t = Vector(azp(1.0, az + (90.0 if az == ra1 else -90.0), 0.0))
            lathe(g, tuple(c), tuple(t), [(0.088, 0.0), (0.07, 0.025), (0.035, 0.038), (0.0, 0.04)], NET_C, CANVAS, n=14)
        for az in (ra0 + 7.0, ra1 - 7.0):
            c = Vector(azp(1.035, az, 1.80))
            t = Vector(azp(1.0, az + 90.0, 0.0))
            lathe(g, tuple(c), tuple(t), [(0.090, -0.02), (0.095, -0.02), (0.095, 0.02), (0.090, 0.02)], LEATHER_C, LEATHER, n=14, closed=True)
            b0 = Vector(azp(RSH1, az, 1.94))
            b1 = Vector(azp(1.03, az, 1.89))
            cylp(g, tuple(b0), tuple(b1), 0.01, LEATHER_C, LEATHER, n=5)
    # alt dönme taşıyıcısı (üst kundak yan çerçeveleri, muylu yatakları)
    for s in (1, -1):
        fr = [(-0.30, YF1), (0.62, YF1), (0.62, 1.70), (0.46, 2.0), (0.40, 2.12), (0.20, 2.12), (0.10, 2.0), (-0.30, 1.62)]
        prism(g, fr, *sorted((s * 0.272, s * 0.302)), 'zy')
        cyl(g, (s * 0.3, TY0, TZ), 0.085, 0.07, 'x', n=20)
        with g.lvl(1):
            cyl(g, (s * 0.338, TY0, TZ), 0.07, 0.012, 'x', n=20)
            boxr(g, *sorted((s * 0.272, s * 0.302)), YF1, YF1 + 0.03, -0.34, 0.66)
            boxr(g, *sorted((s * 0.302, s * 0.44)), 1.60, 1.63, 0.48, 0.52)
            boxr(g, *sorted((s * 0.302, s * 0.44)), 1.95, 1.98, 0.48, 0.52)
        with g.lvl(2):
            nut_ring(g, (s * 0.344, TY0, TZ), (s, 0, 0), 0.055, 6, 0.016)
            nut_line(g, (s * 0.302, YF1 + 0.03, -0.25), (s * 0.302, YF1 + 0.03, 0.55), 6, (s, 0, 0), 0.014)
    # kundak ön alt kuşağı (iki çerçeveyi bağlar)
    boxr(g, -0.272, 0.272, YF1, 1.55, 0.58, 0.62)
    yaw_controls(g)


def yaw_controls(g):
    """Kulenin içi (hepsi düzey 1: uzak görünüşte yer kaplamasın)."""
    with g.lvl(1):
        _yaw_controls(g)


def _yaw_controls(g):
    """Nişancılar ve kumandalar (TM RA PD 114724B/114725B): sol yükseliş nişancısı (sürüş kumandası M12, yükseliş yağ dişlisi
    M6A1 ve el krankı), sağ dönüş nişancısı (dönüş yağ dişlisi M6A1, el krankı, sapma çarkı), arkada iki doldurucu oturağı,
    çevirici (arka orta), yangın söndürücü (sağ arka), hazır tarak rafları."""
    # nişancı oturakları (bölmelerin arkasında, ileri bakar)
    for s in (1, -1):
        seat(g, (s * 0.64, 1.70, -0.30), 0.0, w=0.34, d=0.30, back=0.28, post=0.29, cushion=True)
        with g.lvl(1):
            box(g, (s * 0.64, 1.47, -0.30), (0.12, 0.02, 0.12), STEEL_C, STEEL)
    # doldurucu oturakları (katlanır, kalkana bağlı)
    for s in (1, -1):
        az = s * 138.0
        c = Vector(azp(0.80, az, 1.68))
        seat(g, tuple(c), rad(az + 180.0), w=0.30, d=0.26, back=0.0, cushion=True, lvl=1)
        with g.lvl(1):
            p0 = Vector(azp(RSH0, az, 1.66))
            cylp(g, tuple(p0), tuple(c + Vector((0, -0.02, 0))), 0.016, STEEL_C, STEEL, n=6)
            cylp(g, tuple(Vector(azp(RSH0, az, 1.45))), tuple(c + Vector((0, -0.03, 0))), 0.013, STEEL_C, STEEL, n=6)
    # sol bölme: sürüş kumandası M12 (gidon), yükseliş yağ dişlisi ve krankı
    boxr(g, 0.50, 0.74, YF1, 1.72, 0.28, 0.56, bev=0.012)
    with g.lvl(1):
        box(g, (0.62, 1.76, 0.30), (0.16, 0.08, 0.14), bev=0.012)
        cylp(g, (0.62, 1.80, 0.30), (0.62, 1.95, 0.22), 0.022, n=10)
        cylp(g, (0.50, 1.96, 0.21), (0.74, 1.96, 0.21), 0.017, STEEL_C, STEEL, n=8)
        for dx in (0.50, 0.74):
            cylp(g, (dx, 1.96, 0.21), (dx + (0.04 if dx > 0.6 else -0.04), 1.96, 0.19), 0.02, BLACK_C, RUBBER, n=10)
        crank(g, (0.62, 1.56, 0.278), (0, 0, -1), 0.11, ang=0.6)
        box(g, (0.62, 1.60, 0.42), (0.10, 0.14, 0.2), STEEL_C, STEEL, bev=0.01)
        # pinyon kutusu ve mil (yükseliş yayına)
        boxr(g, 0.34, 0.44, 1.70, 1.84, -0.02, 0.14, STEEL_C, STEEL, bev=0.01)
        cylp(g, (0.44, 1.77, 0.08), (0.50, 1.70, 0.30), 0.02, STEEL_C, STEEL, n=8)
        # ateşleme pedalı
        boxr(g, 0.56, 0.70, YF1, YF1 + 0.02, 0.00, 0.10, STEEL_C, STEEL, pat=P_TREAD)
        box(g, (0.63, 1.44, 0.03), (0.12, 0.012, 0.07), STEEL_C, STEEL, M=Matrix.Rotation(rad(-15), 4, 'X'))
    # sağ bölme: dönüş yağ dişlisi, dönüş mekanizması, el krankı, sapma çarkı
    boxr(g, -0.74, -0.50, YF1, 1.70, 0.30, 0.58, bev=0.012)
    with g.lvl(1):
        boxr(g, -0.58, -0.46, YF1, 1.62, 0.60, 0.69, STEEL_C, STEEL, bev=0.01)
        crank(g, (-0.62, 1.55, 0.298), (0, 0, -1), 0.11, ang=2.2)
        handwheel(g, (-0.60, 1.92, 0.10), (0, 0.25, -1), 0.11, spokes=3)
        cylp(g, (-0.60, 1.90, 0.18), (-0.60, 1.70, 0.36), 0.02, STEEL_C, STEEL, n=8)
        dial_box(g, (-0.62, 1.84, 0.50), (0, 0.3, -1), (0, 1, 0.3), 0.16, 0.10, 0.06, n=2)
        cylp(g, (-0.62, 1.70, 0.53), (-0.62, 1.80, 0.53), 0.018, STEEL_C, STEEL, n=8)
    # çevirici (arka orta) ve yangın söndürücü (sağ arka, kalkanda)
    boxr(g, -0.20, 0.20, YF1, 1.62, -0.88, -0.64, bev=0.015)
    with g.lvl(1):
        for k in range(5):
            boxr(g, -0.17 + k * 0.085, -0.15 + k * 0.085, 1.45, 1.58, -0.885, -0.875, STEEL_C, STEEL)
        tag1(g, (0.0, 1.55, -0.637), (0, 0, 1), (0, 1, 0), 0.10, 0.05)
    c = Vector(azp(0.86, -160.0, 1.66))
    cyl(g, tuple(c), 0.065, 0.42, 'y', RED, PAINT, n=14, bev=0.012)
    with g.lvl(1):
        cyl(g, tuple(c + Vector((0, 0.24, 0))), 0.025, 0.06, 'y', BRASS_C, BRASS, n=10)
        cylp(g, tuple(c + Vector((0, 0.25, 0))), tuple(c + Vector((0.06, 0.26, 0.04))), 0.01, BLACK_C, RUBBER, n=6)
        for dy in (-0.12, 0.12):
            lathe(g, tuple(c + Vector((0, dy, 0))), 'y', [(0.067, -0.012), (0.072, -0.012), (0.072, 0.012), (0.067, 0.012)], STEEL_C, STEEL, n=14, closed=True)
    # hazır taraklar (nişancı oturaklarının dışında, kalkana dayalı raf; fişekler ileri bakar)
    for s_ in (1, -1):
        with g.lvl(2):
            clip4(g, s_ * 0.80, 1.47, -0.08, lvl=2, n=8)
        with g.lvl(1):
            boxr(g, *sorted((s_ * 0.77, s_ * 0.83)), YF1, 1.445, -0.10, 0.36, STEEL_C, STEEL)
            for zz in (-0.06, 0.30):
                boxr(g, *sorted((s_ * 0.76, s_ * 0.84)), 1.445, 1.70, zz - 0.01, zz + 0.01, STEEL_C, STEEL)


# ================================================================ BEŞİK (pitch, muylu eksenine göre)
def mount_pitch(g):
    # beşik yan levhaları, alt levha, ön levha (namlu delikli), muylu pimleri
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
        # kama kovanı (breech casing)
        boxr(g, bx - 0.105, bx + 0.105, -0.23, 0.05, -0.56, 0.14, bev=0.012)
        with g.lvl(1):
            boxr(g, bx - 0.095, bx + 0.095, 0.05, 0.065, -0.50, 0.10, bev=0.004)
            # kama kolu (dış yanda) ve ateşleme selenoidi
            cylp(g, (bx + sb * 0.105, -0.06, -0.30), (bx + sb * 0.15, -0.06, -0.30), 0.02, STEEL_C, STEEL, n=8)
            box(g, (bx + sb * 0.16, -0.02, -0.33), (0.025, 0.16, 0.035), STEEL_C, STEEL, bev=0.004, M=Matrix.Rotation(rad(20), 4, 'X'))
            box(g, (bx + sb * 0.13, -0.16, -0.14), (0.05, 0.08, 0.10), BLACK_C, BLACK, bev=0.008)
            cylp(g, (bx + sb * 0.13, -0.12, -0.14), (bx + sb * 0.13, -0.06, -0.14), 0.008, BLACK_C, RUBBER, n=5)
        # geri tepme yayı kovanı (beşiğe bağlı)
        spring_housing(g, bx, BY, 0.14, 0.72)
        # geri tepme tamponu (kovanın altında, siyah)
        cylp(g, (bx, -0.32, -0.50), (bx, -0.32, 0.10), 0.04, BLACK_C, BLACK, n=14)
        with g.lvl(1):
            for zz in (-0.42, 0.02):
                boxr(g, bx - 0.02, bx + 0.02, -0.30, -0.28, zz - 0.03, zz + 0.03, BLACK_C, BLACK)
        # otomatik doldurucu: iki yan kılavuz levhası, arka levha (pencereli), içinde 4'lü tarak
        for dx in (-0.075, 0.075):
            prism(g, [(-0.52, 0.05), (-0.10, 0.05), (-0.06, 0.25), (-0.10, 0.47), (-0.48, 0.47), (-0.52, 0.30)], *sorted((bx + dx - 0.004, bx + dx + 0.004)), 'zy')
        plate(g, [(bx - 0.079, 0.05), (bx + 0.079, 0.05), (bx + 0.079, 0.47), (bx - 0.079, 0.47)],
              [rrect(bx - 0.045, 0.18, bx + 0.045, 0.40, 0.012)[::-1]], -0.53, -0.52, 'xy')
        with g.lvl(1):
            clip4(g, bx, 0.10, -0.49, lvl=1, n=10)
            for dx in (-0.06, 0.06):
                box(g, (bx + dx, 0.462, -0.30), (0.03, 0.012, 0.40), STEEL_C, STEEL)
            # kovan saptırıcı (siyah): kovanın arkasında aşağı-arkaya eğik oluk
            for dx in (-0.085, 0.085):
                prism(g, [(-0.50, -0.23), (-0.56, -0.23), (-0.80, -0.43), (-0.72, -0.44)], *sorted((bx + dx - 0.004, bx + dx + 0.004)), 'zy', BLACK_C, BLACK)
            hexa(g, [(bx - 0.089, -0.23, -0.53), (bx + 0.089, -0.23, -0.53), (bx + 0.089, -0.23, -0.56), (bx - 0.089, -0.23, -0.56),
                     (bx - 0.089, -0.445, -0.765), (bx + 0.089, -0.445, -0.765), (bx + 0.089, -0.43, -0.80), (bx - 0.089, -0.43, -0.80)], BLACK_C, BLACK)
            # geri tepme göstergesi
            cylp(g, (bx + sb * 0.06, 0.065, 0.06), (bx + sb * 0.06, 0.065, -0.10), 0.008, BRIGHT_C, BRIGHT, n=6)
        with g.lvl(2):
            rv_line(g, (bx - 0.105, -0.20, -0.52), (bx - 0.105, -0.20, 0.10), 6, (-1, 0, 0), 0.006)
            rv_line(g, (bx + 0.105, -0.20, -0.52), (bx + 0.105, -0.20, 0.10), 6, (1, 0, 0), 0.006)
            nut_line(g, (bx - 0.06, 0.065, -0.48), (bx - 0.06, 0.065, 0.08), 5, (0, 1, 0), 0.014)
    # nişangâh kolu (beşik üstünden enine boru) ve iki yansıtmalı nişangâh: solda M24 (yükseliş), sağda M23 (dönüş)
    cylp(g, (-0.42, 0.20, 0.02), (0.42, 0.20, 0.02), 0.025, n=12)
    for s in (1, -1):
        cylp(g, (s * 0.24, 0.06, 0.02), (s * 0.24, 0.20, 0.02), 0.022, n=10)
        with g.at(Tr(s * 0.38, 0.20, 0.02)):
            box(g, (0, 0.06, 0.0), (0.07, 0.09, 0.14), BLACK_C, BLACK, bev=0.01)
            cylp(g, (0, 0.0, 0), (0, 0.03, 0), 0.03, BLACK_C, BLACK, n=10)
            with g.lvl(1):
                box(g, (0, 0.14, -0.01), (0.06, 0.07, 0.004), GLW, GLASS, M=Matrix.Rotation(rad(-35), 4, 'X'))
                box(g, (0, 0.105, -0.05), (0.066, 0.012, 0.02), BLACK_C, BLACK)
                cylp(g, (0, 0.06, -0.07), (0, 0.06, -0.11), 0.018, BLACK_C, RUBBER, n=10)
    # hesaplayıcı nişangâh M13 (orta sağ, kolun üstünde) ve gösterge takımı (sağ uçta)
    boxr(g, -0.24, -0.02, 0.225, 0.33, -0.02, 0.15, bev=0.012)
    with g.lvl(1):
        handwheel(g, (-0.245, 0.29, 0.06), (-1, 0, 0), 0.045, spokes=3)
        handwheel(g, (-0.13, 0.335, 0.06), (0, 1, 0), 0.04, spokes=3)
        dial_box(g, (-0.13, 0.30, -0.025), (0, 0, -1), (0, 1, 0), 0.16, 0.07, 0.03, n=2)
        dial_box(g, (-0.33, 0.30, 0.02), (0, 0.2, -1), (0, 1, 0.2), 0.10, 0.07, 0.04, n=1)
        cylp(g, (-0.33, 0.20, 0.02), (-0.33, 0.265, 0.02), 0.012, STEEL_C, STEEL, n=6)
    # karşı ağırlık (sağ uçta, altta)
    box(g, (-0.40, 0.12, 0.02), (0.07, 0.11, 0.12), STEEL_C, STEEL, bev=0.01)
    # yükseliş yayı (sol, muylu yatağının dışında)
    gear_sector(g, (0.325, 0, 0), (-1, 0, 0), 0.38, 0.02, rad(140.0), rad(238.0), 40, 0.02, web=0.30)
    with g.lvl(1):
        for a in (150.0, 189.0, 228.0):
            p = (0.325, 0.31 * math.sin(rad(a)), 0.31 * math.cos(rad(a)))
            cylp(g, (0.30, 0, 0), p, 0.018, STEEL_C, STEEL, n=8)


def mount_recoil(g):
    for bx in (BX, -BX):
        barrel(g, bx, BY, 0.06, ZMZ, D)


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
        with g.at(Tr(0, DYM, 0)):
            mount_yaw(g)
    with g.part('pitch'):
        mount_pitch(g)
    with g.part('recoil'):
        mount_recoil(g)
    print('PALET', N_SHOES, 'pabuç, gergi z', round(IDZ, 3), 'döngü', round(loop_len(_PTS), 3))
    print('GIZLI yuz atildi', cull_hidden(g))


# ================================================================ BOYA KANCASI
def _star_mask(P, c, nrm, up, R, part, depth=0.04, aa=0.012):
    """Beş köşeli yıldızın yumuşak kenarlı örtüsü (0–1): kenarda bir doku pikseli kadar geçiş (keskin maske tırtıklıydı)."""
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
    # açıyı 72°'lik dilime katla; uç (R, 0) ile iç köşe arasındaki kenara işaretli uzaklık (içeride artı)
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
    """Sahada yıpranmış Olive Drab (kullanıcının resimlerindeki gibi ağır): toz örtüsü, alt gövdede ve yürüyüşte kat kat
    kuru çamur (aşağıdan yukarı azalır), çamurluk üstünde paletin attığı çamur, alt burunda çamur ve pas, dik yüzlerde üst
    kenardan inen pas ve kir akıntıları, güvertede köşe tozu, egzoz isi yelpazesi, ızgaralarda yağlı is, elle aşınmış boya,
    yıldızlar (yıpranmış). Sıra: önce yıldız, sonra kir (yıldız kirin altında kalır)."""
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
    DRY = L(0x7E6E52)      # kurumuş açık çamur
    DRY2 = L(0x5E5040)     # kurumuş koyu çamur
    WET = L(MUD)
    MUDR = L(0x6A4A30)     # pası karışmış çamur (alt burun)

    # ---- yıldızlar (beyaz, çembersiz; 1950'ler): alt burunda ve kulenin iki yanındaki hazır sandıklarda
    stars = [((0.0, YB + 0.7071 * 0.46, 3.30 + 0.7071 * 0.46), (0, -0.7071, 0.7071), (0, 0.7071, 0.7071), 0.17, 'base', 0.03),
             (azp(SBR, 110.5, 2.10), azp(1.0, 110.5, 0.0), (0, 1, 0), 0.13, 'yaw', 0.04),
             (azp(SBR, -110.5, 2.10), azp(1.0, -110.5, 0.0), (0, 1, 0), 0.13, 'yaw', 0.04)]
    white = L(0xE2DED0)
    chipS = P.fbm(x * 23 + 2.0, y * 23, z * 23 + 5.0, 3)
    for (c, nrm, up_, R, part, dep) in stars:
        a = _star_mask(P, c, nrm, up_, R, part, dep)
        if not a.any():
            continue
        # boya atığı (küçük kümeler) ve kenarda incelme: beyaz yer yer altındaki yeşile döner
        a = a * (1 - 0.9 * np.clip((0.34 - chipS) / 0.06, 0, 1))
        wcol = white * (0.84 + 0.16 * nB)[..., None]
        C = P.mix(C, wcol, a)
    # ---- toz örtüsü: aylarca sahada kalmış araçta bütün boya kahveye çalar, üst yüzlerde daha çok
    veil = cov & painted & (base | yawp)
    C = np.where(veil[..., None], P.mix(C, DUSTc, np.clip(0.05 + 0.06 * nC + 0.07 * up, 0, 0.18)), C)

    # ---- palet: manganlı döküm çelik; koyu, paslı, tırnak ve kılavuz uçları parlamış (runner kenar aşınması), çamur oyuklarda
    trk = cov & base & (np.abs(C - L(Bx.TRACK_C)).sum(-1) < 0.004)
    if trk.any():
        tcol = P.mix(L(0x2F2B27), L(0x5A3B26), np.clip((nA - 0.35) / 0.4, 0, 1) * 0.75)
        tcol = P.mix(tcol, L(0x6E4A2E), np.clip((nB - 0.62) / 0.2, 0, 1) * 0.5)
        C = np.where(trk[..., None], tcol, C)
        cav = np.clip((0.9 - P.AOS) / 0.4, 0, 1)
        mudT = trk & ((cav * (0.5 + 0.8 * nB) > 0.32) | ((y < 0.14) & (nA > 0.5)))
        C = np.where(mudT[..., None], P.mix(L(MUD), L(0x6E6048), np.clip(nB * 1.3 - 0.3, 0, 1)), C)
        P.H = P.H + 0.0015 * mudT * (0.5 + nB)
    # ---- tekerlek lastikleri: koyu kauçuk kalır (tozu runner, koyuluğu aşağıdaki toz sonrası kir verir)
    rub = cov & base & (P.cls == P.K.RUBBER)
    # ---- alt gövde ve yürüyüş takımı: aşağıdan yukarı azalan sürekli toz-çamur geçişi
    lowg = cov & base & ~trk & ~rub & (y < 1.40)
    gA = np.clip((1.40 - y) / 1.05, 0, 1) ** 1.4 * (0.35 + 0.50 * nA) * (0.7 + 0.3 * side)
    lcol = P.mix(L(0x40362A), DRY2, np.clip(nC * 1.4 - 0.35, 0, 1)) * (0.88 + 0.24 * nB)[..., None]
    C = np.where(lowg[..., None], P.mix(C, lcol, np.clip(gA, 0, 0.75)), C)
    # yürüyüş takımının kuytuları (tekerlek göbekleri, kollar, dişli): pas karışmış koyu çamur
    rg = cov & base & ~trk & ~rub & (y < 1.0) & (ax > 0.9)
    cavR = np.clip((0.9 - P.AOS) / 0.35, 0, 1)
    C = np.where(rg[..., None], P.mix(C, MUDR * (0.8 + 0.4 * nB)[..., None], np.clip(0.55 * cavR * (0.5 + 0.7 * nA), 0, 0.6)), C)
    # kat kat kurumuş çamur lekeleri, çamurluk altı
    low = cov & base & ~trk & (y < YS - 0.02)
    hgt = np.clip((1.0 - y) / 0.9, 0, 1)
    under = (P.ny < -0.5) & (y > 1.0) & (y < YS)
    mudA = low & ((nA * 0.6 + nB * 0.5) * hgt > 0.45)
    mudA = mudA | (under & (nA > 0.35))
    dry = P.mix(DRY2, DRY, np.clip(nC * 1.4 - 0.2, 0, 1))
    C = np.where(mudA[..., None], P.mix(C, dry, np.clip(0.6 + 0.4 * nB, 0, 0.95)), C)
    wet = mudA & (y < 0.50) & (nB > 0.55)
    C = np.where(wet[..., None], P.mix(C, WET, 0.72), C)
    P.H = P.H + 0.0012 * mudA * nB
    # ---- çamurluk üstü: paletin attığı çamur; uçlarda (dişli ve gergi üstü) ve dış kenarda kalın, öbek öbek
    fen = cov & base & (ax > XS - 0.03) & (ax < XF + 0.03) & (np.abs(y - YS) < 0.06) & (P.ny > 0.5)
    endz = np.maximum(np.clip((z - 2.85) / 0.8, 0, 1), np.clip((-0.25 - z) / 0.7, 0, 1))
    edge = np.clip((ax - XS) / (XF - XS), 0, 1)
    fA = np.clip((0.30 + 0.45 * endz + 0.25 * edge) * (0.45 + 0.8 * nD) - 0.12, 0, 0.92)
    fcol = P.mix(DRY, DRY2, np.clip((nB - 0.45) / 0.25, 0, 1))
    C = np.where(fen[..., None], P.mix(C, fcol, fA), C)
    P.H = P.H + 0.0010 * fen * (fA > 0.5) * nB
    # çamurluğun dış dudağı ve uçları: boya aşınmış, pas
    lip = cov & base & painted & (np.abs(ax - XF) < 0.035) & (y > YS - 0.14) & (y < YS + 0.02)
    lipR = lip & (nD > 0.5)
    C = np.where(lipR[..., None], P.mix(C, L(RUST) * (0.8 + 0.4 * nB)[..., None], np.clip((nD - 0.5) / 0.2, 0, 1) * 0.7), C)
    # çamurluğun dış kenarı: ayak ve dal sürtmesiyle çeliğe dek aşınmış ince şerit
    fe = cov & base & painted & (ax > XF - 0.035) & (ax < XF + 0.035) & (y > YS - 0.05) & (y < YS + 0.012) & (nB > 0.42)
    C = np.where(fe[..., None], P.mix(C, L(0x6A6A64) * (0.8 + 0.4 * P.hi)[..., None], np.clip((nB - 0.42) / 0.15, 0, 1) * 0.75), C)
    P.GL = P.GL + 0.15 * fe
    # ---- alt burun levhası (kullanıcının resimlerinde koyu kahve): çamur ve pas; aşağıda kalın
    nose = cov & base & (z > 3.20) & (y < 1.08) & (P.nz > 0.35)
    nA_ = np.clip((1.08 - y) / 0.55, 0, 1) * (0.45 + 0.55 * nD)
    C = np.where(nose[..., None], P.mix(C, P.mix(DRY2, MUDR, np.clip(nB * 1.6 - 0.5, 0, 1)), np.clip(nA_, 0, 0.88)), C)
    # ---- arka levhanın altı: paletten sıçrayan çamur
    rear = cov & base & (z < ZR + 0.06) & (P.nz < -0.5) & (y < 1.05)
    rA = np.clip((1.05 - y) / 0.6, 0, 1) * (0.35 + 0.6 * nD)
    C = np.where(rear[..., None], P.mix(C, P.mix(DRY2, DRY, nC), np.clip(rA, 0, 0.85)), C)
    # ---- güverte ve kule tabanı: köşelerde birikmiş toz, geniş lekeler; kule tabanında ayak izi kiri
    deckm = cov & painted & (base | yawp) & (P.ny > 0.7) & (y > YS + 0.04)
    corner = np.clip((0.92 - P.AOS) / 0.35, 0, 1)
    dA = np.clip(corner * (0.45 + 0.6 * nB) + 0.18 * np.clip((nC - 0.45) / 0.3, 0, 1) * (0.5 + 0.5 * nA), 0, 0.75)
    C = np.where(deckm[..., None], P.mix(C, DUSTc * (0.9 + 0.2 * nB)[..., None], dA), C)
    floor = cov & yawp & (P.ny > 0.8) & (y < YF1 + DYM + 0.03) & (np.hypot(x, z) < 0.93)
    fl = floor & (nB > 0.48)
    C = np.where(fl[..., None], P.mix(C, L(0x4A463A), np.clip((nB - 0.48) / 0.25, 0, 1) * 0.6), C)
    # ---- dik yüzlerde üst kenardan inen pas ve kir akıntıları (gövde yanı, sandık halkası, kalkan ve yan sandıklar)
    vert = cov & painted & (np.abs(P.ny) < 0.3)
    stk = P.fbm(x * 26 + 1.3, y * 0.45 + 2.2, z * 26 + 4.1, 3)
    thinS = np.clip((stk - 0.58) / 0.1, 0, 1)
    ytopB = np.where(z > ZST, YD, YR)
    fallB = np.clip(1 - (ytopB - y) / 0.24, 0, 1) * (y > YS + 0.01) * (y < ytopB + 0.005) * (ax > XS - 0.05)
    ytopY = np.where(y < 1.79, 1.78, YSH + DYM)
    fallY = np.clip(1 - (ytopY - y) / 0.26, 0, 1) * (y < ytopY + 0.005)
    fall = np.where(base, fallB, np.where(yawp, fallY, 0)) ** 1.2
    sA = vert * thinS * fall
    rustS = sA * (nA > 0.42)
    C = P.mix(C, L(RUST) * (0.85 + 0.3 * nB)[..., None], np.clip(0.7 * rustS, 0, 0.7))
    C = P.mix(C, L(0x3A3426), np.clip(0.35 * sA * (nA <= 0.42), 0, 0.35))
    # ---- egzoz isi: sol çıkıştan geriye yelpaze (çamurluk, gövde yanı), koruma ve borunun ağzı; yardımcı motorun susturucusu
    ox, oy, oz = 1.26, 1.30 + (YS - YS0), 0.92
    t = np.clip((oz - z) / 1.5, 0, 1)
    w2 = (0.07 + 0.32 * t) ** 2
    fan = np.exp(-((x - ox) ** 2 + 0.5 * (y - oy) ** 2) / w2) * (1 - t) ** 0.7 * (z < oz + 0.05)
    d0 = np.sqrt((x - ox) ** 2 + (y - oy) ** 2 + (z - oz) ** 2)
    near = np.clip(1 - d0 / 0.30, 0, 1) ** 1.2
    guard = (ax > 1.14) & (ax < 1.39) & (x > 0) & (z > 0.95) & (z < 1.66) & (y > YS) & (y < 1.70)
    sootA = np.clip((1.0 * fan + 0.9 * near) * (0.65 + 0.45 * nB) + 0.75 * guard * (0.5 + 0.5 * nA), 0, 0.93) * (base & cov) * (y > YS - 0.08)
    hs = cov & base & (np.abs(P.nx) > 0.6) & (x > 0) & (ax < XS + 0.03) & (ax > XS - 0.06) & (y > YS) & (y < YD + 0.02)
    hsA = hs * np.clip(1 - np.abs(z - 1.05) / 0.75, 0, 1) * np.clip(1 - (y - YS) / 0.3, 0, 1) * (0.5 + 0.6 * nB)
    sootA = np.maximum(sootA, np.clip(0.75 * hsA, 0, 0.8))
    C = P.mix(C, L(0x1A1714), sootA)
    P.GL = P.GL - 0.08 * sootA
    for (sx_, sy_, sz_, rr, k) in ((-1.37, 1.635, 0.78, 0.38, 0.7),):
        d = np.sqrt((x - sx_) ** 2 + (y - sy_) ** 2 + (z - sz_) ** 2)
        a = np.clip(np.clip(1 - d / rr, 0, 1) ** 1.2 * (0.6 + 0.5 * nB), 0, 0.9) * k * (base & cov)
        C = P.mix(C, L(0x1A1714), a)
        P.GL = P.GL - 0.08 * a
    # ---- radyatör ve motor ızgaraları: yağlı is
    grl = cov & base & (np.abs(y - YD) < 0.05) & (P.ny > 0.3) & (
        ((ax > 0.06) & (ax < 0.64) & (z > 1.34) & (z < 1.80)) | ((ax < 0.60) & (z > 2.26) & (z < 2.54)))
    C = np.where(grl[..., None], P.mix(C, L(0x221E18), np.clip(0.25 + 0.4 * nB, 0, 0.6)), C)
    P.OIL = np.maximum(P.OIL, 0.35 * grl * np.clip((nA - 0.45) / 0.3, 0, 1))
    # ---- elle aşınmış boya: kapak çerçeveleri, tutamaklar, basamak, akü kapakları, kule girişi, çamurluk basamakları
    for (cx, cy, cz, rr) in ((0.64, YD + 0.05, 2.86, 0.38), (-0.64, YD + 0.05, 2.86, 0.38), (0.0, 1.46 + DYM, -1.10, 0.38),
                             (1.27, BBT, 1.97, 0.25), (-1.27, BBT, 1.97, 0.25), (0.88, YD, 1.50, 0.15), (-0.88, YD, 1.50, 0.15),
                             (0.0, YF1 + DYM, -0.55, 0.50), (1.27, YS, 2.70, 0.30), (-1.27, YS, 2.70, 0.30)):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        hw = cov & painted & (d < rr) & (P.ny > 0.3) & (nB > 0.50 + 0.35 * d / rr)
        C = np.where(hw[..., None], P.mix(C, L(0x6E705A), 0.55), C)
        hw2 = hw & (nB > 0.72)
        C = np.where(hw2[..., None], L(0x5E5A52), C)
    # ---- namlu ağzı isi ve ısı rengi (iki namlu): alev gizleyicinin içi ve dışı kararmış, namlu ucu mavimsi-kahve
    if gun.any():
        for bx in (BX, -BX):
            ty, tz = TY + BY, TZ + ZMZ
            dax = np.sqrt((x - bx) ** 2 + (y - ty) ** 2)
            along = np.clip(1 - (tz - z) / 0.55, 0, 1)
            m = gun & cov & (dax < 0.11) & (z > tz - 0.6)
            C = np.where(m[..., None], P.mix(C, L(0x14120E), np.clip(along ** 1.6 * (0.75 + 0.3 * nB), 0, 0.92)), C)
            heat = gun & cov & (dax < 0.07) & (z > tz - 1.3) & (z < tz - 0.35)
            C = np.where(heat[..., None], P.mix(C, L(0x3A3440), 0.25 * np.clip(nA + 0.2, 0, 1)), C)
    # ---- toz sonrası koyu kir: runner'ın yere yakın tozu yürüyüş takımını ağartıyordu (ölçüm: tekerlek diski 165, lastik 154
    # sRGB; kullanıcının resimlerinde koyu, paslı). OIL rengi tozdan SONRA koyulaştırır; yağ parlaması istenmediği için
    # parlaklık aynı fbm ile geri alınır: kuru-ıslak çamur kiri, alacalı.
    oilF = 0.55 + 0.45 * P.fbm(x * 9 + 3, y * 9, z * 9, 3)
    rgm = cov & base & (ax > XL - 0.02) & (y < 1.0)
    hgt2 = np.clip((1.0 - y) / 0.7, 0, 1)
    k = np.zeros_like(x)
    # ölçüm (sRGB, gerçek): disk 86, lastik 65, kule üstü 70 → hedef disk ~70, lastik ~45 (OIL 1'in üstü kırpılır: 0,54×)
    k = np.where(rgm & painted, np.clip((0.45 + 0.65 * nA) * (0.6 + 0.4 * hgt2), 0, 1.1), k)
    k = np.where(rgm & (P.cls == P.K.STEEL), np.clip(0.45 + 0.5 * nA, 0, 1.0), k)
    k = np.where(rub, np.clip(1.25 + 0.4 * nB, 0, 1.8), k)
    k = np.where(trk, np.clip(0.60 + 0.45 * nA, 0, 1.1), k)
    nosek = cov & base & (z > 3.2) & (y < 1.08) & (P.nz > 0.35)
    k = np.where(nosek, np.maximum(k, np.clip(0.25 + 0.4 * nD, 0, 0.6) * np.clip((1.08 - y) / 0.5, 0, 1)), k)
    k = np.where(rear, np.maximum(k, np.clip(0.2 + 0.4 * nD, 0, 0.55) * np.clip((1.05 - y) / 0.5, 0, 1)), k)
    k = k.astype(f32)
    P.OIL = np.maximum(P.OIL, k)
    P.GL = P.GL - 0.55 * k * oilF
    P.C = C
