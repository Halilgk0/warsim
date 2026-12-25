# Crusader III, Anti-Aircraft, Mk I (crusaderaa1; 2026-12-25): Cruiser Tank Mk VI (A15) gövdesinde, üstü açık dört yanlı uzun
# kalkanın içinde tek 40 mm Bofors L/60. İngiliz ordusu, seri üretim 1943 (Morris Motors); 1944 Normandiya öncesi zırhlı
# birliklerin uçaksavar takımları. Kaynaklar S/arac/ref/crusaderaa1/kaynak.txt, ölçüler S/arac/cikti/crusaderaa1/plan.md.
#   - Gövde ve yürüyüş takımı: _crusader.py (Mk II ile ortak).
#   - Top: aa40.py'nin (40 mm M1, bitmiş sabit top) kovanı, doldurucusu ve yükseliş yayı salt okunur kullanılır; namlu
#     _bofors2x.barrel. Muylu çerçeveleri, dönüş ve yükseliş dişli kutuları, tabla, kalkan ve nişangâh burada.
#   - Parçalar: base (gövde), yaw (kalkan, sepet, çerçeveler), pitch (kovan, doldurucu, nişangâh borusu, yükseliş yayı),
#     recoil (namlu), la/lb (iki denge silindiri).
import math
import os
import sys

import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _crusader import *  # noqa: E402,F401,F403
import _crusader as H  # noqa: E402
import _bofors2x as Bx  # noqa: E402
import aa40 as B40  # noqa: E402

BOYA = H.SCC15
PRIMER = 0x6B3A2C      # kırmızı oksit astar
RUST = 0x6E4022
DUST = 0x746A52        # kuru toprak tozu (boyayla aynı ton: rengi soldurmasın)
MUD = 0x4B3F32
WEAR = 0.85
BEVEL = 0.011
SOOT = 0.40
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (27500, 5000)
PITCH = (0.0, 1.91, 0.12)
TIP = (0.0, 0.03, 2.60)
TIPS = [TIP]
ELEV = (-10.0, 70.0)   # valka.cz (Crusader AA Mk.I): -10 / +70
RECOIL = (0.20, 0.20)  # 40 mm Bofors L/60 (TM 9-252: 7,4-8,3 in)

B40.TY, B40.TZ = PITCH[1], PITCH[2]     # aa40'ın dünya listeleri (yağ, aşınma) bu muyluya göre dolsun
TY, TZ = PITCH[1], PITCH[2]
BY = TIP[1]

# ---------------------------------------------------------------- kalkan (yaw)
YB = 1.47                                  # alt kenar
FB, FT = (YB, 1.01), (2.605, 0.23)         # ön levha: alt ve üst (y, z)
RB, RT_ = (YB, -1.01), (2.535, -0.67)      # arka levha
XB, XTF, XTR = 0.96, 0.70, 0.716           # yarı enler: alt, ön üst, arka üst
T_SH = 0.0127                              # 1/2 in
LF = math.hypot(FT[0] - FB[0], FT[1] - FB[1])
LR = math.hypot(RT_[0] - RB[0], RT_[1] - RB[1])
N_F = Vector((0, FB[1] - FT[1], FT[0] - FB[0])).normalized()
N_R = Vector((0, RT_[1] - RB[1], -(RT_[0] - RB[0]))).normalized()
KS = (XB - XTF) / (FT[0] - YB)             # yan levhanın içe yatıklığı
N_S = Vector((1, KS, 0)).normalized()
M_F = basis((0, FB[0], FB[1]), N_F, (0, 1, 0))
M_R = basis((0, RB[0], RB[1]), N_R, (0, 1, 0))        # yerel x = -X
M_S = basis((XB, YB, 0), N_S, (0, 1, 0))              # yerel x = -z (sol yan)
VS = math.sqrt(1 + KS * KS)
SLOT_W, SLOT_V, SLOT_B = 0.125, 0.150, 0.105          # namlu yarığı: yarı en, dibi, dip yuvarlağının boyu
NOTCH = (-0.535, -0.405, 0.745)                       # nişangâh çentiği (x0, x1, dibi)


def shield(g):
    """Dört yanlı kalkan: ön levha (namlu yarığı ve sağda nişangâh çentiği üstten açık), yan levhalar (küçük bakış yarığı), arka
    levha (oval pencere); kenarlarda kalın sac ve kaynak dikişi."""
    foot = [(SLOT_W * math.cos(a), SLOT_V + SLOT_B - SLOT_B * math.sin(a)) for a in [PI * k / 12 for k in range(13)]]
    n0, n1, nv = NOTCH
    out = [(-XB, 0), (XB, 0), (XTF, LF), (SLOT_W, LF)] + foot + [(-SLOT_W, LF), (n1, LF), (n1, nv), (n0, nv), (n0, LF), (-XTF, LF)]
    with g.at(M_F):
        plate(Split(g, 60), out, [], -T_SH, 0.0, 'xy')
        # yarığın kabarık dudağı (üst kenarın 2 cm üstüne çıkar)
        path = [(SLOT_W, LF + 0.022)] + foot + [(-SLOT_W, LF + 0.022)]
        inn = [(u - (0.011 if u > 0.02 else -0.011 if u < -0.02 else 0.0) * min(1.0, abs(u) / SLOT_W * 1.4), v + (0.011 if v < SLOT_V + 0.06 else 0.0) * (1 - abs(u) / SLOT_W))
               for (u, v) in path]
        plate(Split(g, 60), path + inn[::-1], [], -0.020, 0.026, 'xy')
        # yarığın dibinde levhaya basan dört payanda
        for a in (-152, -112, -68, -28):
            r = math.radians(a)
            p0 = Vector((SLOT_W * math.cos(r), SLOT_V + SLOT_B + SLOT_B * math.sin(r), 0.0))
            d = Vector((math.cos(r), math.sin(r), 0))
            p1 = p0 + d * 0.085
            n = Vector((-d.y, d.x, 0)) * 0.008
            hexa(g, [tuple(q) for q in (p0 - n + Vector((0, 0, 0.0)), p0 + n + Vector((0, 0, 0.0)), p0 + n * 0.8 + Vector((0, 0, 0.024)),
                                        p0 - n * 0.8 + Vector((0, 0, 0.024)), p1 - n * 1.25, p1 + n * 1.25, p1 + n + Vector((0, 0, 0.007)),
                                        p1 - n + Vector((0, 0, 0.007)))])
            nut(g, tuple(p1 - d * 0.010 + Vector((0, 0, 0.008))), (0, 0, 1), 0.017)
    with g.at(M_R):
        oval = [(0.088 * math.cos(a), 0.462 + 0.212 * (1 if math.sin(a) >= 0 else -1) + 0.088 * math.sin(a)) for a in
                [PI * k / 9 for k in range(10)] + [PI + PI * k / 9 for k in range(10)]]
        plate(Split(g, 60), [(-XB, 0), (XB, 0), (XTR, LR), (-XTR, LR)], [oval[::-1]], -T_SH, 0.0, 'xy')
        inner = [(p[0] * 0.90, 0.462 + (p[1] - 0.462) * 0.97) for p in oval]
        rimo = [(p[0] * 1.10, 0.462 + (p[1] - 0.462) * 1.03) for p in oval]
        plate(Split(g, 50), rimo, [inner[::-1]], 0.0, 0.010, 'xy', lvl=1)

    def side(g):
        with g.at(M_S):
            sl = [(0.17 - 0.052, 0.88 * VS), (0.17 + 0.052, 0.88 * VS), (0.17 + 0.052, 0.88 * VS + 0.044), (0.17 - 0.052, 0.88 * VS + 0.044)]
            plate(Split(g, 60), [(-FB[1], 0), (-RB[1], 0), (-RT_[1], (RT_[0] - YB) * VS), (-FT[1], (FT[0] - YB) * VS)], [sl[::-1]], -T_SH, 0.0, 'xy')
        # kaynak dikişleri: ön ve arka köşeler
        e = 0.0025
        weld(g, [(XB + e, YB, FB[1] + e), (XTF + e, FT[0], FT[1] + e)], 0.0055)
        weld(g, [(XB + e, YB, RB[1] - e), (XTR + e, RT_[0], RT_[1] - e)], 0.0055)
    both(g, side)


def platform(g):
    """Taban levhası (yuvarlak delikli), kule halkasının bileziği, sepet duvarı, baklavalı zemin, ön köşelerdeki kapaklı raflar."""
    plate(Split(g, 60), [(-XB, FB[1]), (XB, FB[1]), (XB, RB[1]), (-XB, RB[1])], [circle(0, 0, 0.715, 36)[::-1]], YB - 0.012, YB + 0.001, 'xz')
    # bilezik (dış yüz) ve sepet (iç yüz)
    rev(g, [(0.70, 1.362), (0.765, 1.362), (0.765, 1.43), (0.79, 1.44), (0.79, YB - 0.010)], 40, axis='y', sectors=5)
    rev(g, [(0.716, YB + 0.001), (0.690, YB - 0.02), (0.690, 1.10)], 40, axis='y', sectors=5)
    flat(g, circle(0, 0, 0.692, 36), at=1.10, plane='xz', out=1, pat=P_TREAD, col=0x3D3E33)
    with g.lvl(1):
        rev(g, [(0.690, 1.30), (0.678, 1.31), (0.678, 1.325), (0.690, 1.335)][::-1], 40, axis='y', sectors=5)

    def side(g):
        # ön köşe rafı: üstü düz kapak, menteşeli
        boxr(g, 0.315, 0.835, YB + 0.001, 1.655, 0.385, 0.845, bev=0.008)
        raised(g, rect(0.47, 0.41), basis((0.575, 1.655, 0.612), (0, 1, 0), (0, 0, 1)), 0.008, lvl=1)
        with g.lvl(1):
            for x in (0.42, 0.73):
                strap_hinge(g, (x, 1.657, 0.825), (0, 1, 0), (1, 0, 0), L=0.07, r=0.010, leaf=0.03)
            handle(g, (0.53, 1.663, 0.43), (0.62, 1.663, 0.43), (0, 1, 0), h=0.03)
        with g.lvl(2):
            for a in range(6):
                t = 2 * PI * (a + 0.5) / 24 + 0.1
                nut(g, (0.745 * math.sin(t + 0.9), YB + 0.001, 0.745 * math.cos(t + 0.9)), (0, 1, 0), 0.020)
                nut(g, (0.745 * math.sin(t + 1.75), YB + 0.001, 0.745 * math.cos(t + 1.75)), (0, 1, 0), 0.020)
    both(g, side)


XFR = 0.275            # muylu çerçevesinin iç yüzü
EQ_A = (1.51, 0.655)   # denge silindirlerinin ön mili (y, z)


def frames(g):
    """Topun yan çerçeveleri: tabandan muyluya daralan, hafifletme delikli kenarı kalın levhalar, muylu yatakları, bağlantı boruları,
    ön denge mili ve yükseliş pinyonunun kovanı."""
    def side(g):
        # (z, y) çerçeve: ayak zeminde, öne denge mili kolu
        prof = Bx.fillet([(-0.40, 1.102), (0.50, 1.102), (0.60, 1.36), (0.72, 1.46), (0.72, 1.56), (0.60, 1.60), (0.36, 1.66), (0.20, 1.86), (0.20, 1.985),
                          (0.04, 1.985), (0.04, 1.86), (-0.20, 1.50)], [0, 0, 0.05, 0.03, 0.04, 0.05, 0.08, 0.05, 0.05, 0.05, 0.05, 0.10], 3)
        plate(Split(g, 60), prof, [circle(0.27, 1.27, 0.085, 14)[::-1], circle(0.02, 1.30, 0.095, 14)[::-1], circle(0.10, 1.60, 0.065, 12)[::-1]],
              XFR, XFR + 0.020, 'zy')
        # dış kenar takviyesi
        with g.lvl(1):
            for (a, b) in (((1.115, -0.385), (1.50, -0.19)), ((1.50, -0.19), (1.84, 0.028)), ((1.115, 0.505), (1.36, 0.60))):
                p0, p1 = Vector((XFR + 0.020, a[0], a[1])), Vector((XFR + 0.020, b[0], b[1]))
                rib(g, p0, p1, (1, 0, 0), w=0.036, h=0.012, lvl=1)
        # muylu yatağı ve başlığı
        cylp(g, (XFR - 0.010, TY, TZ), (XFR + 0.050, TY, TZ), 0.088, n=24, bev=0.006)
        cylp(g, (XFR + 0.050, TY, TZ), (XFR + 0.064, TY, TZ), 0.060, D, STEEL, n=20)
        with g.lvl(2):
            nut_ring(g, (XFR + 0.050, TY, TZ), (1, 0, 0), 0.073, 6, 0.017)
            nut_line(g, (XFR + 0.020, 1.13, -0.33), (XFR + 0.020, 1.13, 0.44), 6, (1, 0, 0), 0.020)
        # ayak köşebendi
        boxr(g, XFR + 0.018, XFR + 0.075, 1.101, 1.115, -0.39, 0.49, lvl=1)
    both(g, side)
    for (y, z, r) in ((1.20, -0.28, 0.026), (1.17, 0.42, 0.026)):
        cylp(g, (-XFR, y, z), (XFR, y, z), r, n=12)
    cylp(g, (-XFR - 0.03, EQ_A[0], EQ_A[1]), (XFR + 0.03, EQ_A[0], EQ_A[1]), 0.024, BRIGHT_C, BRIGHT, n=12)
    # yükseliş pinyonunun çapraz kovanı (yay ortasından geçer)
    py, pz = TY - 0.58 * math.sin(math.radians(65)), TZ + 0.58 * math.cos(math.radians(65))
    for s in (1, -1):
        cylp(g, (s * 0.030, py, pz), (s * XFR, py, pz), 0.046, n=16)
    cylp(g, (-0.032, py, pz), (0.032, py, pz), 0.058, D, STEEL, n=16)
    g.oil.append(((0, py, pz), 0.10))


def drives(g):
    """Güçlü dönüş ve yükseliş: solda hidrolik motorlu dişli kutusu ve ayak pedalı, sağda yatay el çarklı dişli kutusu; borular."""
    # sol: hidrolik motor ve dişli kutusu
    boxr(g, 0.300, 0.440, 1.36, 1.56, 0.10, 0.30, bev=0.010)
    cylp(g, (0.370, 1.46, 0.30), (0.370, 1.46, 0.44), 0.058, n=16, bev=0.006)
    cylp(g, (0.440, 1.46, 0.20), (0.520, 1.46, 0.20), 0.050, n=16, bev=0.006)
    raised(g, rect(0.115, 0.17), basis((0.370, 1.56, 0.20), (0, 1, 0), (0, 0, 1)), 0.010, lvl=1)
    with g.lvl(2):
        for a in (-0.045, 0.045):
            for b in (-0.07, 0.07):
                nut(g, (0.370 + a, 1.570, 0.20 + b), (0, 1, 0), 0.013)
        nut_ring(g, (0.520, 1.46, 0.20), (1, 0, 0), 0.036, 5, 0.012)
    # sağ: el çarklı kutu
    boxr(g, -0.450, -0.300, 1.34, 1.60, 0.14, 0.34, bev=0.012)
    cylp(g, (-0.375, 1.60, 0.24), (-0.375, 1.655, 0.24), 0.030, n=12)
    handwheel(g, (-0.375, 1.675, 0.24), (0, 1, 0), 0.085, spokes=4, rim=0.0075, hub=0.020, handle=True, rim_col=0x9A9A92)
    cylp(g, (-0.450, 1.44, 0.24), (-0.545, 1.44, 0.24), 0.042, n=14, bev=0.005)
    with g.lvl(1):
        tube(g, [(0.40, 1.40, 0.10), (0.42, 1.30, 0.02), (0.44, 1.16, -0.10), (0.44, 1.115, -0.25)], 0.010, BLACK_C, RUBBER, n=6)
        tube(g, [(0.34, 1.40, 0.10), (0.36, 1.28, 0.0), (0.37, 1.16, -0.12), (0.37, 1.115, -0.28)], 0.010, BLACK_C, RUBBER, n=6)
        tube(g, [(-0.40, 1.36, 0.14), (-0.42, 1.25, 0.02), (-0.43, 1.12, -0.15)], 0.010, BLACK_C, RUBBER, n=6)
        # ayak pedalları ve ahşap basamaklar
        for (x, z) in ((0.50, 0.34), (-0.50, 0.33)):
            box(g, (x, 1.150, z), (0.095, 0.014, 0.17), D, STEEL, M=Rx(0.32), bev=0.0)
            bx(g, (x, 1.122, z - 0.04), (0.02, 0.044, 0.03), drop=(0, -1, 0))
        for (x, z) in ((-0.47, -0.02), (-0.565, 0.07)):
            box(g, (x, 1.118, z), (0.115, 0.034, 0.030), WOOD_T, WOOD)
    # kumanda kutusu ve kolu (sol nişancının önünde)
    boxr(g, 0.315, 0.415, 1.585, 1.665, 0.03, 0.13, D, BLACK, bev=0.006, lvl=1)
    lever(g, (0.365, 1.665, 0.08), (0.40, 1.80, 0.02), 0.008, knob=0.018, lvl=1)
    # sol ateş çubuğu: pedaldan muyluya
    tube(g, [(0.335, 1.12, 0.32), (0.335, 1.36, 0.36), (0.335, 1.62, 0.22), (0.335, 1.90, 0.13)], 0.0065, D, STEEL, n=6, lvl=1)


def seats(g):
    """Sepetteki nişancı oturakları ve arka levhadaki katlanır oturak minderleri."""
    for s in (1, -1):
        seat(g, (s * 0.44, 1.50, -0.26), yaw=0.0, w=0.32, d=0.28, back=0.0, col=None)
        cylp(g, (s * 0.44, 1.488, -0.26), (s * 0.44, 1.102, -0.26), 0.026, n=10)
        with g.lvl(1):
            rev(g, [(0.075, 1.102), (0.070, 1.116), (0.030, 1.122)], 14, c=(s * 0.44, 0, -0.26), axis='y')
    # arka levhanın üst kenarının içinde üç kapaklı kutu (kullanıcının üstten resmi)
    zr = lambda y: RB[1] + (y - YB) * (RT_[1] - RB[1]) / (RT_[0] - YB) + T_SH
    yt, yb, zf = 2.440, 2.285, -0.505
    for (x0, x1) in ((-0.162, 0.394), (0.440, 0.610), (-0.500, -0.222)):
        skin(g, [[(x, yb, zr(yb) - 0.002), (x, yb, zf), (x, yt - 0.022, zf), (x, yt - 0.022, zr(yt - 0.022) - 0.002)] for x in (x0 + 0.006, x1 - 0.006)], skip=(3, 2))
        skin(g, [[(x, yt - 0.024, zr(yt) - 0.002), (x, yt - 0.024, zf + 0.008), (x, yt, zf + 0.008), (x, yt, zr(yt) - 0.002)] for x in (x0, x1)], skip=(3,))
        with g.lvl(1):
            n = 2 if x1 - x0 > 0.4 else 1
            for k in range(n):
                xc = x0 + (x1 - x0) * (k + 0.5) / n
                latch(g, (xc, yt - 0.030, zf + 0.001), (0, 0, 1), (0, 1, 0), 0.8)


def inner_fittings(g):
    """Kalkanın içi: yan duvarlarda boru tutamaklar, sağ duvarda tarak rafı, solda telsiz kablosu; mermi tarakları."""
    xw = lambda y: XB - (y - YB) * KS - T_SH
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            y0 = 2.18
            pts = [(xw(y0) + 0.004, y0, 0.10), (xw(y0) - 0.055, y0, 0.10), (xw(y0) - 0.055, y0, -0.18), (xw(y0) + 0.004, y0, -0.18)]
            tube(g, Bx_round(pts, 0.025), 0.0095, None, PAINT, n=8, caps=False)
            with g.lvl(1):
                for z in (0.10, -0.18):
                    raised(g, circle(0, 0, 0.026, 10), basis((xw(y0), y0, z), (-1, -KS, 0), (0, 1, 0)), 0.006)
    # sağ duvarda dörtlü tarak rafı
    y0 = 1.70
    x0 = -xw(y0 + 0.16) + 0.012
    for z in (-0.44, -0.22):
        boxr(g, x0, x0 + 0.115, y0 - 0.012, y0, z - 0.09, z + 0.09, lvl=1)
        boxr(g, x0 + 0.103, x0 + 0.115, y0, y0 + 0.05, z - 0.09, z + 0.09, lvl=1)
    Bx.clip4(g, x0 + 0.056, y0 + 0.031, -0.63, pitch_y=0.0625, lvl=1, proj=B40.PROJ_C, n=9)
    # sol duvarda küçük alet dolabı
    y1 = 1.72
    x1 = xw(y1 + 0.16) - 0.012
    boxr(g, x1 - 0.12, x1, y1, y1 + 0.17, -0.55, -0.22, bev=0.006)
    with g.lvl(1):
        latch(g, (x1 - 0.12, y1 + 0.13, -0.385), (-1, 0, 0), (0, 1, 0), 0.9)
        # köşebentler: levha birleşimlerinin içinde
        for s in (1, -1):
            for (P0, P1) in (((s * (xw(1.50) - 0.004), 1.50, 0.955), (s * (xw(2.56) - 0.004), 2.56, 0.227)),):
                cylp(g, P0, P1, 0.012, n=6)


def Bx_round(pts, r, n=3):
    """3B çokgen çizginin köşelerini yuvarlar."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b).normalized(), (c - b).normalized()
        for k in range(n + 1):
            t = k / n
            q = (b + u * r) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + v * r) * t * t
            out.append(q)
    out.append(P[-1])
    return [tuple(p) for p in out]


def outer_fittings(g):
    """Kalkanın dışı: ön üst kenarda projektör, iki anten ayağı, arkada kanvas kılıflı boru, katlanır basamaklar, üst kenarda
    sarılı branda."""
    # projektör (ön levhanın üst kenarında, namlunun solunda)
    c = (0.20, FT[0] + 0.088, FT[1] - 0.010)
    rev(g, [(0.0, -0.075), (0.030, -0.070), (0.056, -0.045), (0.070, -0.010), (0.072, 0.008), (0.077, 0.010), (0.077, 0.020), (0.070, 0.021)], 22, c=c, axis='z')
    rev(g, [(0.070, 0.019), (0.045, 0.023), (0.0, 0.025)], 22, SV.LENS_C, GLASS, c=c, axis='z')
    tube(g, Bx_round([(0.20 - 0.082, FT[0] + 0.088, FT[1] - 0.01), (0.20 - 0.082, FT[0] + 0.010, FT[1] - 0.01), (0.20 + 0.082, FT[0] + 0.010, FT[1] - 0.01),
                      (0.20 + 0.082, FT[0] + 0.088, FT[1] - 0.01)], 0.03), 0.007, n=6)
    cylp(g, (0.20, FT[0] + 0.012, FT[1] - 0.010), (0.20, FT[0] - 0.045, FT[1] - 0.010), 0.013, n=8, lvl=1)
    boxr(g, 0.165, 0.235, FT[0] - 0.05, FT[0] - 0.012, FT[1] - 0.030, FT[1] + 0.004, lvl=1)
    tube(g, H.catmull([(0.20, FT[0] + 0.07, FT[1] - 0.075), (0.235, FT[0] - 0.01, FT[1] - 0.10), (0.33, FT[0] - 0.15, FT[1] - 0.065), (0.45, FT[0] - 0.13, FT[1] - 0.065),
                       (0.545, FT[0] - 0.12, FT[1] - 0.12)], 4), 0.005, BLACK_C, RUBBER, n=5, lvl=1)
    # ön anten ayağı (No. 19 telsizin A anteni): kutu, koni, çubuk
    ax, az = 0.575, 0.085
    yt = FT[0] - (FT[1] - az) * 0.07 / 0.90
    rev(g, [(0.0, yt - 0.175), (0.052, yt - 0.175), (0.052, yt - 0.02), (0.060, yt - 0.015), (0.060, yt + 0.004), (0.046, yt + 0.010), (0.030, yt + 0.016),
            (0.012, yt + 0.085), (0.006, yt + 0.090)], 18, c=(ax, 0, az), axis='y')
    boxr(g, ax + 0.045, ax + 0.125, yt - 0.13, yt - 0.075, az - 0.03, az + 0.03, lvl=1)
    cylp(g, (ax, yt + 0.085, az), (ax + 0.02, yt + 1.35, az - 0.05), 0.0048, BLACK_C, BLACK, n=6, r2=0.0022)
    # arka anten ayağı (B anteni): cıvatalı taban, porselen, halka
    bxx, bz = 0.590, -0.44
    yt2 = FT[0] - (FT[1] - bz) * 0.07 / 0.90
    boxr(g, bxx - 0.045, bxx + 0.085, yt2 - 0.060, yt2 - 0.045, bz - 0.055, bz + 0.055)
    rev(g, [(0.030, yt2 - 0.045), (0.026, yt2 - 0.01), (0.016, yt2 + 0.0), (0.022, yt2 + 0.012), (0.014, yt2 + 0.03), (0.0, yt2 + 0.032)], 14, c=(bxx, 0, bz), axis='y')
    torus(g, (bxx, yt2 + 0.050, bz), 'y', 0.055, 0.0045, D, STEEL, n=18, m=5, lvl=1)
    with g.lvl(1):
        for k in range(3):
            a = 2 * PI * k / 3 + 0.4
            cylp(g, (bxx, yt2 + 0.012, bz), (bxx + 0.055 * math.cos(a), yt2 + 0.050, bz + 0.055 * math.sin(a)), 0.003, D, STEEL, n=5)
    cylp(g, (bxx, yt2 + 0.03, bz), (bxx + 0.005, yt2 + 0.62, bz - 0.02), 0.0042, BLACK_C, BLACK, n=6, r2=0.0022)
    with g.lvl(2):
        for (a, b) in ((-0.032, -0.042), (0.070, -0.042), (-0.032, 0.042), (0.070, 0.042)):
            nut(g, (bxx + a, yt2 - 0.045, bz + b), (0, 1, 0), 0.015)
    # arka levhadaki kılıflı boru (yerel: x = -X, y levha boyunca, z dışa)
    with g.at(M_R):
        x, r = -0.165, 0.066
        rev(g, [(0.0, 0.165), (r * 0.98, 0.165), (r * 1.03, 0.19), (r * 0.99, 0.30), (r * 1.02, 0.46), (r * 0.98, 0.62), (r * 1.02, 0.78), (r * 0.98, 0.955), (0.0, 0.955)],
            16, 0x5F5A40, CANVAS, c=(x, 0, r + 0.022), axis='y', pat=P_WEAVE)
        for (a, b) in ((0.150, 0.265), (0.860, 0.975)):
            rev(g, [(0.0, a), (r * 1.08, a), (r * 1.13, a + 0.008), (r * 1.13, b - 0.008), (r * 1.08, b), (r * 0.9, b)] if a < 0.5 else
                [(r * 0.9, a), (r * 1.08, a), (r * 1.13, a + 0.008), (r * 1.13, b - 0.008), (r * 1.08, b), (0.0, b)], 16, 0x57533A, CANVAS,
                c=(x, 0, r + 0.022), axis='y', pat=P_WEAVE)
        for v in (0.185, 0.235, 0.885, 0.945):
            rev(g, [(r * 1.12, v - 0.010), (r * 1.17, v - 0.009), (r * 1.17, v + 0.009), (r * 1.12, v + 0.010)], 16, 0x4B4632, LEATHER, c=(x, 0, r + 0.022), axis='y',
                lvl=1)
        with g.lvl(1):
            for v in (0.21, 0.915):
                bx(g, (x, v, 0.018), (0.11, 0.05, 0.036))
        # katlanır basamaklar
        for sx in (-1, 1):
            xc = sx * 0.47
            tube(g, Bx_round([(xc - 0.10, 0.315, 0.0), (xc - 0.10, 0.335, 0.085), (xc + 0.10, 0.335, 0.085), (xc + 0.10, 0.315, 0.0)], 0.018), 0.0085, None, PAINT, n=6, caps=False)
            box(g, (xc, 0.342, 0.050), (0.185, 0.008, 0.070), pat=P_TREAD)
            with g.lvl(1):
                for d in (-0.10, 0.10):
                    raised(g, rect(0.040, 0.11, xc + d, 0.275), H.ID_, 0.008)
                    cylp(g, (xc + d, 0.235, 0.008), (xc + d, 0.330, 0.065), 0.006, n=6)
            with g.lvl(2):
                for d in (-0.10, 0.10):
                    for v in (0.24, 0.30):
                        nut(g, (xc + d, v, 0.008), (0, 0, 1), 0.014)
    # sarılı branda (arka üst kenar)
    yk, zk = RT_[0] - 0.030, RT_[1] - 0.058
    # bez boyuna kıvrımlı: kesitteki dalgalar boru boyunca yavaşça kayar
    secs = []
    n, na = 34, 18
    for k in range(n + 1):
        t = k / n
        x = -0.70 + 1.40 * t
        near = min(abs(x - 0.39), abs(x + 0.39))
        w = 0.052 + 0.0022 * math.sin(t * 19.0) - (0.0065 if near < 0.03 else 0.003 if near < 0.07 else 0.0)
        if k in (0, n):
            w *= 0.80
        sag = 0.005 * math.sin(t * 9 + 0.7)
        row = []
        for j in range(na):
            a = 2 * PI * j / na
            fold = 0.075 * math.sin(5 * a + 2.6 * t + 0.8 * math.sin(6 * t)) + 0.035 * math.sin(8 * a - 4.1 * t)
            r = w * (1 + fold * (0.35 if near < 0.03 else 1.0))
            row.append((x + (0.006 * math.sin(4 * a) if k in (0, n) else 0.0), yk + sag + r * math.sin(a), zk + r * math.cos(a)))
        secs.append(row)
    skin(g, secs, col=0x5E593E, cls=CANVAS, pat=P_WEAVE)
    for x in (0.39, -0.39):
        rev(g, [(0.050, x - 0.015), (0.0545, x - 0.013), (0.0545, x + 0.013), (0.050, x + 0.015)], 14, 0x4B4632, LEATHER, c=(0, yk, zk), axis='x')
        with g.lvl(1):
            box(g, (x, yk - 0.004, zk - 0.056), (0.036, 0.030, 0.006), D, STEEL)
            tube(g, [(x, RT_[0] + 0.004, RT_[1] + 0.012), (x, RT_[0] + 0.016, RT_[1] - 0.004), (x, yk + 0.045, zk + 0.02)], 0.008, 0x4B4632, LEATHER, n=5)


def sight(g):
    """Nişangâh (beşikte): kovanın önündeki iki dikmeden sağa uzanan boru, çentikten öne geçen kol; ucunda cıvatalı kutu ve üç
    halkalı, sekiz kollu halka nişangâh; arkada küçük gez."""
    ty, tz = 0.300, 0.34
    for sx in (-1, 1):
        x = sx * 0.088
        boxr(g, x - 0.014, x + 0.014, 0.200, ty, tz - 0.030, tz + 0.030, bev=0.005)
        cylp(g, (x - 0.020, ty, tz), (x + 0.020, ty, tz), 0.028, n=14)
        with g.lvl(2):
            for dz in (-0.022, 0.022):
                nut(g, (x + sx * 0.014, 0.225, tz + dz), (sx, 0, 0), 0.012)
    xs = -0.470
    cylp(g, (0.115, ty, tz), (xs - 0.02, ty, tz), 0.0155, D, STEEL, n=10)
    cylp(g, (xs, ty, tz - 0.030), (xs, ty, tz + 0.030), 0.025, n=12)
    cylp(g, (xs, ty, -0.115), (xs, ty, 0.64), 0.0125, D, STEEL, n=9)
    # öndeki kutu ve halka
    zf = 0.655
    boxr(g, xs - 0.055, xs + 0.055, ty - 0.017, ty + 0.017, zf - 0.024, zf + 0.012, D, STEEL, bev=0.004)
    with g.lvl(2):
        for dx in (-0.026, 0.026):
            nut(g, (xs + dx, ty, zf + 0.012), (0, 0, 1), 0.014, col=STEEL_C, cls=STEEL)
    R = 0.079
    ring_sight(g, (xs, ty + 0.017 + R * 0.93, zf - 0.004), R, rings=3, spokes=8, col=0x55554C, cls=STEEL)
    # gez
    with g.lvl(1):
        boxr(g, xs - 0.020, xs + 0.020, ty - 0.012, ty + 0.012, -0.125, -0.085, D, STEEL)
        cylp(g, (xs, ty + 0.012, -0.105), (xs, ty + 0.055, -0.105), 0.005, D, STEEL, n=6)
        torus(g, (xs, ty + 0.072, -0.105), 'z', 0.017, 0.004, D, STEEL, n=12, m=5)


def pitch(g):
    with g.part('pitch'):
        B40.casing(g)
        B40.loader(g)
        B40.sector_arc(g)
        sight(g)
        # geri getirici yay kovanının oval pencereleri (üstte ve iki yanda; içinde yayın sarımları)
        for (nx, ny) in ((0, 1), (1, 0), (-1, 0)):
            nrm = Vector((nx, ny, 0))
            sd = Vector((ny, -nx, 0))
            c = Vector((0, BY, 0.575)) + nrm * 0.0948
            pts = [c + sd * (0.016 * math.cos(a)) + Vector((0, 0, (0.082 if math.sin(a) >= 0 else -0.082) + 0.016 * math.sin(a))) for a in
                   [PI * k / 5 for k in range(6)] + [PI + PI * k / 5 for k in range(6)]]
            quad(g, [tuple(p) for p in pts], tuple(nrm), WIN_C, BLACK, lvl=1)
            with g.lvl(2):
                for k in range(8):
                    z = 0.575 - 0.080 + k * 0.0229
                    q = Vector((0, BY, z)) + nrm * 0.0935
                    cylp(g, tuple(q - sd * 0.0145 + Vector((0, 0, -0.003))), tuple(q + sd * 0.0145 + Vector((0, 0, 0.003))), 0.0042, 0x6E7074, STEEL, n=6, caps=False)
        with g.lvl(2):
            Bx.tag1(g, (-0.1501, 0.10, 0.05), (-1, 0, 0), (0, 1, 0), 0.09, 0.05)


def recoil(g):
    with g.part('recoil'):
        Bx.barrel(g, 0.0, BY, z0=0.10, z_mz=TIP[2], col=None, cls=PAINT)
        with g.lvl(1):
            cyl(g, (0, BY, 0.86), 0.061, 0.03, 'z', n=20)


def equilibrators(g):
    """İki çekme tipi denge silindiri (40 mm Bofors): gövde çerçevelerin ön milinde, kol beşiğin altındaki çapraz çubukta."""
    for s in (-1, 1):
        A = (s * 0.09, EQ_A[0], EQ_A[1])
        B = (s * 0.09, TY + B40.EQ_B[0], TZ + B40.EQ_B[1])
        la, lb, info = strut(g, A, B, 0.050, 0.018, eye=0.032, bands=2, n=20)
        print(f'denge {s}: {info}')


def build(g):
    H.hull(g)
    n0 = g.tris()
    with g.part('yaw'):
        platform(g)
        frames(g)
        drives(g)
        seats(g)
        inner_fittings(g)
        shield(g)
        outer_fittings(g)
    pitch(g)
    recoil(g)
    equilibrators(g)
    print(f'ucgen: govde {n0}, kule ve top {g.tris() - n0}')
    print('gizli yuz:', cull_hidden(g), 'kapali yuz (sayi, m2):', cull_enclosed(g))



HANDWEAR = [
    ((0.70, 2.605, 0.23), 0.16, 0.90, True), ((0.125, 2.600, 0.25), 0.12, 0.80, True), ((-0.47, 2.600, 0.24), 0.12, 0.80, False), ((0.71, 2.570, -0.22), 0.15, 0.80, True),
    ((0.716, 2.535, -0.67), 0.15, 0.85, True), ((0.47, 1.810, -0.96), 0.13, 0.95, True), ((0.96, 1.470, 1.01), 0.14, 0.80, True), ((0.96, 1.470, -1.01), 0.13, 0.75, True),
    ((0.45, 1.470, 1.01), 0.12, 0.65, True), ((0.96, 1.470, 0.0), 0.12, 0.60, True), ((0.758, 2.375, -0.17), 0.08, 0.70, True), ((0.575, 1.665, 0.42), 0.13, 0.80, True),
    ((0.11, 2.500, -0.70), 0.10, 0.60, True), ((0.115, 2.360, -0.505), 0.09, 0.70, False), ((-0.36, 2.360, -0.505), 0.09, 0.70, False),
]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', H.Z1.unhide_ao(P))
    H.calm(P, WEAR)
    Q = H.Paint(P)
    base, yaw, gun, brl = Q.part('base'), Q.part('yaw'), Q.part(*[k for k in P.PID if k not in ('base', 'yaw', 'recoil')]), Q.part('recoil')
    x, y, z, nx, ny, nz = Q.x, Q.y, Q.z, Q.nx, Q.ny, Q.nz
    ax_ = np.abs(x)
    lin, nzf, ss = Q.lin, Q.nz_, H._ss
    H.weather_hull(Q, base)
    pn = Q.cls == PAINT
    H.mottle(Q, np.flatnonzero((yaw | gun) & pn), 1.0)
    # ---- kalkan: levha başına yağmur izi, alt kenarda savrulan toz ve kir
    of = (y - FB[0]) * N_F.y + (z - FB[1]) * N_F.z
    orr = (y - RB[0]) * N_R.y + (z - RB[1]) * N_R.z
    os_ = (ax_ - XB) * N_S.x + (y - YB) * N_S.y
    fo, ro = yaw & pn & (np.abs(of) < 0.003) & (ny * N_F.y + nz * N_F.z > 0.9), yaw & pn & (np.abs(orr) < 0.003) & (ny * N_R.y + nz * N_R.z > 0.9)
    so = yaw & pn & (np.abs(os_) < 0.003) & (np.abs(nx) * N_S.x + ny * N_S.y > 0.9) & (nx * x > 0)
    fi, ri = yaw & pn & (np.abs(of + T_SH) < 0.003) & (nz < -0.5), yaw & pn & (np.abs(orr + T_SH) < 0.003) & (nz > 0.5)
    si = yaw & pn & (np.abs(os_ + T_SH) < 0.003) & (nx * x < 0) & (np.abs(nx) > 0.8)
    H.rain(Q, np.flatnonzero(fo), 2.600, seed=11.0, L=(0.08, 0.62), dark=0.52)
    k = np.flatnonzero(so)
    H.rain(Q, k, 2.600 + (z[k] - 0.23) * 0.07778, seed=12.0, L=(0.08, 0.60), dark=0.52)
    H.rain(Q, np.flatnonzero(ro), 2.440, seed=13.0, L=(0.06, 0.50), dark=0.60)
    for (m, sd) in ((fi, 14.0), (ri, 15.0), (si, 16.0)):
        H.rain(Q, np.flatnonzero(m), 2.52, seed=sd, k=0.7, L=(0.06, 0.34), dark=0.7)
    k = np.flatnonzero(fo | so | ro)
    n = nzf(k, 6.0, (3.0, 1.0, 8.0), 3)
    Q.dirt(k, 0.34 * ss(YB + 0.32, YB, y[k]) * (0.10 + 1.0 * n), 0x3A3124)
    H.scratches(Q, np.flatnonzero(fo), 26, seed=41, L=(0.04, 0.42))
    H.chips(Q, np.flatnonzero(fo), 8, seed=51)
    for sg in (1, -1):
        H.scratches(Q, np.flatnonzero(so & (x * sg > 0)), 20, seed=42 + sg, L=(0.04, 0.42))
        H.chips(Q, np.flatnonzero(so & (x * sg > 0)), 8, seed=52 + sg)
    H.scratches(Q, np.flatnonzero(ro), 16, seed=45, L=(0.04, 0.34))
    H.chips(Q, np.flatnonzero(ro), 6, seed=55)
    k = np.flatnonzero(yaw & pn & (y < YB - 0.004) & (y > 1.34) & (np.hypot(x, z) > 0.74))          # taban levhasının altı, bilezik
    Q.dirt(k, 0.45 + 0.2 * nzf(k, 5.0, (1.0, 1.0, 3.0), 2))
    k = np.flatnonzero(yaw & pn & (y >= YB - 0.002) & (y < YB + 0.02) & (ny > 0.8))
    Q.dirt(k, 0.16 + 0.34 * ss(0.38, 0.70, nzf(k, 5.0, (2.0, 1.0, 6.0), 3)))
    # iç yüzler ve sepet: el, çizme ve yağ kiri
    k = np.flatnonzero(fi | ri | si)
    Q.dirt(k, 0.08 + 0.26 * ss(0.40, 0.72, nzf(k, 3.0, (7.0, 2.0, 1.0), 3)) + 0.16 * ss(1.95, 1.47, y[k]))
    ins = yaw & pn & (np.hypot(x, z) < 0.70) & (y < 1.48)
    k = np.flatnonzero(ins)
    Q.dirt(k, 0.18 + 0.34 * nzf(k, 4.0, (3.0, 3.0, 1.0), 3))
    fl = np.flatnonzero(yaw & (Q.pat == P_TREAD) & (ny > 0.8))
    Q.dirt(fl, 0.10 + 0.40 * ss(0.38, 0.70, nzf(fl, 4.0, (5.0, 2.0, 1.0), 3)))
    Q.walkway(fl, 1.0)
    H.drips(Q, yaw & pn, [s_ for s_ in H.SPOTS if s_[3] == 'yaw'], seed=2.0, k=0.9)
    # ---- top: beşik ve kovan yağlı, geri getirici kovanı ile namlu ısıdan ve yağdan koyulmuş
    k = np.flatnonzero(gun & (Q.cls == PAINT))
    n = nzf(k, 7.0, (1.0, 4.0, 2.0), 3)
    dk = ss(0.36, 0.52, z[k]) * (np.hypot(x[k], y[k] - (TY + BY)) < 0.125)
    Q.mixc(k, lin(0x312E26)[None] * (0.90 + 0.2 * Q.hi[k])[:, None], np.clip(0.82 * dk + 0.12 + 0.24 * n * (1 - dk), 0, 0.88))
    Q.GL[k] += (0.05 + 0.05 * dk).astype(np.float32)
    k = np.flatnonzero(brl & (Q.cls == PAINT))
    n = nzf(k, 9.0, (2.0, 2.0, 5.0), 3)
    Q.C[k] = (lin(0x2B2923)[None] * (1 - n)[:, None] + lin(0x38332A)[None] * n[:, None]) * (0.88 + 0.24 * Q.hi[k])[:, None]
    Q.GL[k] += 0.08
    # yükseliş yayı: dişte ve jantın kenarında koyu gres
    rT = np.hypot(y - TY, z - TZ)
    arc = gun & (ax_ < 0.022) & (y - TY < -0.15)
    k = np.flatnonzero(arc & (rT > 0.455) & (rT < 0.545))
    sm = ss(0.462, 0.500, rT[k]) * (0.40 + 0.6 * nzf(k, 24.0, (3.0, 1.0, 2.0), 2))
    Q.dirt(k, 0.72 * sm, 0x1E1B16)
    Q.GL[k] += (0.28 * sm).astype(np.float32)
    # ---- çelik: nötr, hafif sıcak
    H.gunmetal(Q, np.flatnonzero((yaw | gun) & (Q.cls == STEEL) & ~arc))
    # ---- kanvas ve branda: güneşte solmuş sırt, kıvrımda ve altta kir
    k = np.flatnonzero((yaw | base) & (Q.cls == CANVAS))
    n = nzf(k, 5.0, (2.0, 2.0, 8.0), 3)
    Q.C[k] *= 0.90
    Q.mixc(k, lin(0x6F674B)[None] * (0.9 + 0.2 * Q.hi[k])[:, None], np.clip(0.30 * ss(0.10, 0.85, ny[k]) + 0.20 * ss(0.48, 0.70, n), 0, 0.5))
    Q.mixc(k, lin(0x2F2C1E)[None], np.clip(0.30 * ss(0.50, 0.28, n) + 0.28 * ss(0.0, -0.8, ny[k]), 0, 0.6))
    bk = np.flatnonzero((yaw | gun) & Q.mark(H.WIN_C) & (Q.cls == H.BLACK))
    Q.C[bk] = lin(0x15110D)[None] * (0.75 + 0.5 * Q.hi[bk])[:, None]
    Q.set_cls(bk, H.EARTH)
    # ---- el ve ayak aşınması
    k = np.flatnonzero((yaw | gun) & (Q.cls == PAINT))
    for i, (c, r, kk, two) in enumerate(HANDWEAR):
        for sg in ((1, -1) if two else (1,)):
            Q.handwear(k, (c[0] * sg, c[1], c[2]), r, k=kk, seed=0.9 * i + sg)
    H.edges(Q, np.flatnonzero((yaw | gun | brl) & (Q.cls == PAINT)), 1.0, seed=33.0)
    pt = (base | yaw | gun | brl) & (Q.cls == PAINT)
    low = base & (((y < H.YF + 0.02) & (ax_ > H.XH - 0.02)) | (y < 1.0))          # çamurluk ve alt gövde: toz kalır
    H.settle(Q, np.flatnonzero(pt & low), WEAR, dustc=DUST)
    H.settle(Q, np.flatnonzero(pt & ~low), WEAR, dust=0.30, dustc=DUST)
