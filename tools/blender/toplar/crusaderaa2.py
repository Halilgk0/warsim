# Crusader III, Anti-Aircraft, Mk II (crusaderaa2; 2026-12-25): Cruiser Tank Mk VI (A15) gövdesinde kapalı, köşeli, güçle dönen
# kulede ikiz 20 mm Oerlikon. İngiliz ordusu, 1943–44; zırhlı alayların uçaksavar takımları. Mk III'ten farkı: telsiz (ve iki anteni)
# kulede. Kaynaklar S/arac/ref/crusaderaa2/kaynak.txt, ölçüler S/arac/cikti/crusaderaa2/plan.md (kullanıcının beş görselinden kamera
# çözülerek, hata 1,7 px).
#   - Gövde ve yürüyüş takımı: _crusader.py (Mk I ile ortak); burada yalnız motor güvertesindeki iki battaniye rulosu eklenir.
#   - Parçalar: base (gövde), yaw (kule), pitch (döner beşik ve iki namlu; Oerlikon'da namlu geri tepmez), lp0 (nişan çerçevesi:
#     nişancının gözü çevresinde namlularla aynı açıyla döner).
import math
import os
import sys

import bmesh
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _crusader import *  # noqa: E402,F401,F403
import _crusader as H  # noqa: E402

BOYA = H.SCC15
PRIMER = 0x6B3A2C      # kırmızı oksit astar
RUST = 0x6E4022
DUST = 0x746A52
MUD = 0x4B3F32
WEAR = 0.85
BEVEL = 0.011
SOOT = 0.40
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (27500, 5000)
PITCH = (0.0, 1.86, 0.63)
GX, GY = 0.0985, -0.123
TIPS = [(GX, GY, 1.367), (-GX, GY, 1.367)]
TIP = TIPS[0]
ELEV = (-10.0, 70.0)   # Quartermaster Section (Crusader AA Mk II)
RECOIL = (0.0, 0.0)    # 20 mm Oerlikon: namlu gövdeye sabit, kapak geri tepmeyi içeride alır

GUNC = 0x2F3235        # fosfatlı top çeliği
YB = 1.466             # kulenin alt kenarı


# ---------------------------------------------------------------- kule levhaları (sol yan; sağ yan ayna)
def _pl3(p, q, r, out):
    n = (q - p).cross(r - p).normalized()
    if n.dot(Vector(out)) < 0:
        n = -n
    return n, n.dot(p)


B_ = Vector((0.636, YB, 0.838))        # ön alt
C_ = Vector((0.925, YB, 0.033))        # sırt altı
D_ = Vector((0.844, 1.992, 0.021))     # sırt üstü
S1 = Vector((0.354, 1.990, 0.815))     # tavan şeridinin ön köşesi
P4 = Vector((0.354, 2.2207, -0.220))   # tavanın en yüksek köşesi
F_ = Vector((0.483, 2.133, -0.984))    # arka üst köşe
N1, D1 = _pl3(B_, C_, D_, (1, 0, 0))   # ön yan levha
N2, D2 = _pl3(D_, C_, F_, (1, 0, 0))   # arka yan levha
N3, D3 = _pl3(S1, D_, P4, (0, 1, 0))   # ön tavan levhası
N4, D4 = _pl3(P4, D_, F_, (0, 1, 0))   # arka tavan levhası
KR = (P4.y - S1.y) / (S1.z - P4.z)     # orta tavan şeridinin eğimi


def YR(z):
    """Orta tavan şeridinin yüksekliği."""
    return S1.y + (S1.z - max(z, P4.z)) * KR


def zr(y):
    """Arka levha: kırıma dek dik, üstte öne eğik (kabarık kapağın arkasına kadar tek levha)."""
    return -1.173 + 0.80 * (y - 1.897) if y >= 1.897 else -1.216 + (y - YB) * 0.0998


def y3(x, z):
    return (D3 - N3.x * abs(x) - N3.z * z) / N3.y


def y4(x, z):
    return (D4 - N4.x * abs(x) - N4.z * z) / N4.y


def x1(y, z):
    return (D1 - N1.y * y - N1.z * z) / N1.x


def x2(y, z):
    return (D2 - N2.y * y - N2.z * z) / N2.x


def _corner(z):
    """Ön yan levha ile ön tavan levhasının kesişimi (verilen z'de)."""
    a = np.array([[N1.x, N1.y], [N3.x, N3.y]])
    x, y = np.linalg.solve(a, [D1 - N1.z * z, D3 - N3.z * z])
    return Vector((x, y, z))


A_ = _corner(0.815)
E_ = Vector((x2(YB, zr(YB)), YB, zr(YB)))
E2 = Vector((x2(1.897, -1.173), 1.897, -1.173))
XC_ = 0.325                            # kabarık kapağın yarı eni
_g = 2.21
for _ in range(20):
    _g = y4(XC_, zr(_g))
G_ = Vector((XC_, _g, zr(_g)))
N_R = Vector((0, 1, KR)).normalized()  # orta şeridin dik yönü
N_B = Vector((0, 0.80, -1)).normalized()       # arka levhanın üst kısmı
N_P = Vector((0, 0.0472, 0.9989)).normalized()         # ön levha
M_P = basis((0, 1.456, 0.905), N_P, (0, 1, 0))         # yerel x = +X, y levha boyunca yukarı
PLATE = [(0.640, 1.456), (0.571, 1.919), (0.354, 1.985), (0.192, 1.985), (0.191, 1.642), (0.125, 1.603), (0.070, 1.641), (0.042, 1.696)]
T_P = 0.066
REC, CH = 0.198, 0.1225                # top girintisinin ve nişan kanalının yarı eni
SLOT = (0.367, 0.432, -0.610, -0.432)  # nişan çerçevesinin geçtiği yarık (x0, x1, z0, z1)
FRAME_P = (0.0, 2.093, -0.502)         # nişan çerçevesinin dönme ekseni (nişancının gözü)


def refl(p):
    return Vector((-p[0], p[1], p[2]))


def rounded(pts, r, n=4):
    """3B çokgen çizginin köşelerini yuvarlar."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b)
        q = min(r, u.length * 0.49, v.length * 0.49)
        u, v = u.normalized(), v.normalized()
        for k in range(n + 1):
            t = k / n
            out.append((b + u * q) * (1 - t) ** 2 + b * 2 * t * (1 - t) + (b + v * q) * t * t)
    out.append(P[-1])
    return [tuple(p) for p in out]


def turret(g):
    """Kaynaklı zırh kule: yan levhalar, tavan levhaları, arka levha, taban, halka bileziği; kenarlarda kaynak dikişi."""
    sx0, sx1, sz0, sz1 = SLOT

    def side(g):
        quad(g, [B_, C_, D_, A_], (1, 0, 0))
        quad(g, [D_, C_, E_, E2, F_], (1, 0, 0))
        quad(g, [S1, A_, D_, P4], (0, 1, 0))
        # arka tavan levhası: nişan çerçevesinin yarığı delik; iç kenarı kabarık kapağın 2 cm altına girer
        p = lambda x, z: Vector((x, y4(x, z), z))
        joined(g, [([P4, D_, F_, G_, p(0.305, -0.900), p(0.305, -0.310), p(0.354, -0.310)],
                    [[p(sx0, sz0), p(sx1, sz0), p(sx1, sz1), p(sx0, sz1)]], (0, 1, 0))])
        # yarığın içi: koyu
        yb = 2.112
        c = [(sx0, sz0), (sx1, sz0), (sx1, sz1), (sx0, sz1)]
        for (x0, z0), (x1_, z1) in zip(c, c[1:] + c[:1]):
            n = Vector((-(z1 - z0), 0, x1_ - x0))
            m = Vector(((sx0 + sx1) / 2 - (x0 + x1_) / 2, 0, (sz0 + sz1) / 2 - (z0 + z1) / 2))
            quad(g, [(x0, yb, z0), (x1_, yb, z1), p(x1_, z1), p(x0, z0)], n if n.dot(m) > 0 else -n)
        quad(g, [(x, yb, z) for (x, z) in c], (0, 1, 0), WIN_C, BLACK)
        with g.lvl(1):       # yarığın ince pervazı
            o = 0.007
            q = [p(sx0 - o, sz0 - o), p(sx1 + o, sz0 - o), p(sx1 + o, sz1 + o), p(sx0 - o, sz1 + o)]
            tube(g, [v + N4 * 0.001 for v in q + q[:1]], 0.0045, None, PAINT, n=5, caps=False)
        # ön levhanın üstüyle tavan arasındaki dar alın
        quad(g, [(REC, S1.y, 0.8152), (S1.x, S1.y, 0.8152), (A_.x, A_.y, 0.8152), (A_.x, A_.y - 0.02, 0.8152), (S1.x, 1.968, 0.8152), (REC, 1.968, 0.8152)], (0, 0, 1))
        weld(g, [(REC + 0.004, S1.y - 0.003, 0.818), (S1.x, S1.y - 0.003, 0.818), (A_.x, A_.y - 0.002, 0.818)], 0.0058)
        weld(g, [A_, D_, F_], 0.0060)
        weld(g, [C_, D_], 0.0062)
        weld(g, [F_, E2, E_], 0.0055)
        weld(g, [S1, P4], 0.0052)
        weld(g, [P4, D_], 0.0050)
        weld(g, [F_, G_, (XC_, G_.y + 0.02, zr(G_.y + 0.02))], 0.0050)
        weld(g, [(B_.x, B_.y + 0.004, B_.z), (A_.x, A_.y - 0.004, A_.z)], 0.0060)
    both(g, side)
    flat(g, [(0.354, 0.815), (0.354, P4.z), (-0.354, P4.z), (-0.354, 0.815), (-REC, 0.815), (-REC, 0.40), (-CH, 0.40), (-CH, -0.21), (CH, -0.21), (CH, 0.40), (REC, 0.40), (REC, 0.815)],
         plane='xz', out=1, fn=lambda q: (q[0], YR(q[2]), q[2]))
    e = y4(0.354, -0.31)
    quad(g, [(0.354, P4.y, P4.z), (0.354, e, -0.31), (-0.354, e, -0.31), (-0.354, P4.y, P4.z)], (0, 1, 0))
    # arka levha: kırımın üstünden kabarık kapağın tepesine tek levha; altı kutunun arkasında
    right = [E2, F_, G_, Vector((XC_, 2.336, zr(2.336)))]
    flat(g, [(p.x, p.y) for p in right] + [(-p.x, p.y) for p in reversed(right)], plane='xy', out=-1, fn=lambda q: (q[0], q[1], zr(q[1])))
    quad(g, [E2, refl(E2), refl(E_), E_], (0, 0, -1))
    # taban ve bilezik
    out = [B_, C_, E_]
    flat(g, [(p.x, p.z) for p in out] + [(-p.x, p.z) for p in reversed(out)], [circle(0, 0, 0.755, 36)], at=YB, plane='xz', out=-1)
    rev(g, [(0.72, 1.358), (0.762, 1.358), (0.762, 1.385), (0.752, 1.390), (0.752, YB + 0.001)], 40, axis='y', sectors=5)


def recess(g):
    """Topların girintisi (yan duvarlar, eğik arka yüz, döner bloğun cebi, karanlık dip) ve tavandaki nişan kanalı."""
    yb = 2.046
    zb = 0.40 + (YR(0.40) - yb) / (YR(0.40) - 1.90) * 0.125          # eğik yüzün kanal ağzı hizası

    def side(g):
        X = REC
        quad(g, [(X, 1.60, 0.840), (X, 1.60, 0.390), (X, 1.77, 0.390), (X, 1.79, 0.527), (X, 1.90, 0.525), (X, YR(0.40), 0.40), (X, YR(0.815), 0.815), (X, 1.968, 0.840)], (-1, 0, 0))
        quad(g, [(0.088, yb, zb), (CH, yb, zb), (CH, YR(0.40), 0.40), (X, YR(0.40), 0.40), (X, 1.90, 0.525), (0.088, 1.90, 0.525)], (0, 1, 1))
        quad(g, [(0.088, 1.90, 0.525), (X, 1.90, 0.525), (X, 1.79, 0.527), (0.088, 1.79, 0.527)], (0, 0, 1))
        quad(g, [(0.088, 1.975, 0.4735), (0.088, 1.90, 0.525), (0.088, 1.79, 0.527), (0.088, 1.79, 0.462), (0.088, 1.93, 0.462)], (-1, 0, 0))
        # muylu yatağının yanağı
        c = [(0.445, 1.985), (0.470, 2.008), (0.690, 2.000), (0.735, 1.945), (0.735, 1.660), (0.700, 1.634), (0.470, 1.634), (0.445, 1.66)]
        plate(Split(g, 60), c, [], 0.1843, 0.1905, 'zy')
        with g.lvl(2):
            for (z, y) in ((0.480, 1.965), (0.700, 1.965), (0.710, 1.70)):
                nut(g, (0.1843, y, z), (-1, 0, 0), 0.015)
        # kanalın yan duvarı
        quad(g, [(CH, yb, zb), (CH, 2.071, 0.38), (CH, 2.059, -0.205), (CH, YR(-0.205), -0.205), (CH, YR(0.40), 0.40)], (-1, 0, 0))
        # arka bloklar: aralarında nişancının bakış yarığı
        boxr(g, 0.021, CH - 0.001, 2.052, 2.241, -0.275, -0.205, bev=0.008)
        # gazete mandalı gibi küçük T destek (namlunun altında, ön levhanın arkasında)
        with g.lvl(1):
            boxr(g, 0.056, 0.110, 1.666, 1.675, 0.795, 0.807, D, STEEL)
            boxr(g, 0.078, 0.090, 1.630, 1.666, 0.795, 0.807, D, STEEL)
    both(g, side)
    quad(g, [(0.088, yb, zb), (-0.088, yb, zb), (-0.088, 1.975, 0.4735), (0.088, 1.975, 0.4735)], (0, 1, 1))
    quad(g, [(0.088, 1.975, 0.4735), (-0.088, 1.975, 0.4735), (-0.088, 1.93, 0.462), (0.088, 1.93, 0.462)], (0, 0, 1))
    quad(g, [(0.088, 1.93, 0.462), (-0.088, 1.93, 0.462), (-0.088, 1.79, 0.462), (0.088, 1.79, 0.462)], (0, 0, 1))
    quad(g, [(REC, 1.60, 0.390), (-REC, 1.60, 0.390), (-REC, 1.77, 0.390), (REC, 1.77, 0.390)], (0, 0, 1), WIN_C, BLACK)
    quad(g, [(REC, 1.60, 0.390), (-REC, 1.60, 0.390), (-REC, 1.60, 0.840), (REC, 1.60, 0.840)], (0, 1, 0), WIN_C, BLACK)
    # kanalın ağzı ve dibi
    quad(g, [(CH, yb, zb), (-CH, yb, zb), (-CH, 2.071, 0.38), (CH, 2.071, 0.38)], (0, 1, 1))
    quad(g, [(CH, 2.071, 0.38), (-CH, 2.071, 0.38), (-CH, 2.059, -0.205), (CH, 2.059, -0.205)], (0, 1, 0))
    quad(g, [(0.021, 2.055, -0.207), (-0.021, 2.055, -0.207), (-0.021, 2.130, -0.207), (0.021, 2.130, -0.207)], (0, 0, 1))
    quad(g, [(0.021, 2.130, -0.207), (-0.021, 2.130, -0.207), (-0.021, 2.130, -0.262), (0.021, 2.130, -0.262)], (0, 1, 0))
    quad(g, [(0.021, 2.130, -0.262), (-0.021, 2.130, -0.262), (-0.021, 2.232, -0.262), (0.021, 2.232, -0.262)], (0, 0, 1), WIN_C, BLACK)
    quad(g, [(0.021, 2.232, -0.262), (-0.021, 2.232, -0.262), (-0.021, 2.232, -0.275), (0.021, 2.232, -0.275)], (0, 1, 0))
    with g.lvl(1):       # yarığın pervazı
        tube(g, [(0.024, 2.235, -0.2035), (0.024, 2.128, -0.2035), (-0.024, 2.128, -0.2035), (-0.024, 2.235, -0.2035)], 0.0035, None, PAINT, n=5)


def cone_bolt(g, c, ang, r=0.054):
    """Ön levhayı tutan büyük konik başlı cıvata: alçak koni, iki yanı düz kesik (kesik yüzler levhaya dik), ortada kademeli göbek ve ucunda
    yuvarlak mil."""
    N = N_P
    H._spot(g, c, N, 0.050)
    f, n = 0.0425, 28
    hh = lambda q: 0.0245 + (0.031 - min(q, r)) / (r - 0.031) * 0.0130          # koninin yüksekliği
    bm = bmesh.new()
    lo, hi, inn = [], [], []
    for k in range(n):
        a = 2 * PI * k / n
        c_, s_ = math.cos(a), math.sin(a)
        R = min(r, f / max(1e-6, abs(c_)))
        lo.append(bm.verts.new((R * c_, R * s_, 0.0)))
        hi.append(bm.verts.new((R * c_, R * s_, hh(R))))
        inn.append(bm.verts.new((0.031 * c_, 0.031 * s_, hh(0.031))))
    for A, B in ((lo, hi), (hi, inn)):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    with g.at(basis(c, N, (0, 1, 0)) @ Rz(ang)):
        g.put(bm)
        lathe(g, (0, 0, 0), 'z', [(0.0312, 0.0243), (0.0295, 0.0295), (0.0185, 0.0340), (0.0150, 0.0342), (0.0145, 0.0430), (0.0095, 0.0490), (0.0, 0.0510)], None, PAINT, n=16)


def front_plate(g):
    """66 mm kalınlığında ön levha: topların W biçimli yarığı, altı konik cıvata."""
    out = [(x, (y - 1.456) / N_P.z) for (x, y) in PLATE]
    out = out + [(-x, v) for (x, v) in reversed(out)]
    with g.at(M_P):
        plate(Split(g, 60), out, [], -T_P, 0.0, 'xy')
    for (x, y, a, b) in ((0.478, 1.865, 0.55, -0.62), (0.400, 1.707, -0.50, 0.42), (0.510, 1.546, 0.95, -1.05)):
        z = 0.905 - (y - 1.456) * N_P.y / N_P.z
        cone_bolt(g, (x, y, z), a)
        cone_bolt(g, (-x, y, z), b)


def cover(g):
    """Tavanın arkasındaki kabarık bölüm: yan duvarlar, taşan kapak sacı, arkada iki uzun menteşe."""
    def side(g):
        quad(g, [(XC_, 2.175, -0.288), (XC_, 2.224, -0.288), (XC_, 2.337, -0.575), (XC_, 2.337, zr(2.336)), (XC_, G_.y, G_.z), (XC_, 2.175, zr(2.175))], (1, 0, 0))
        weld(g, [(XC_ + 0.002, y4(XC_, z) + 0.002, z) for z in (-0.30, -0.60, -0.905)], 0.0050)
        c = Vector((0.1415, 2.3005, zr(2.3005)))
        H._spot(g, c, N_B, 0.02)
        with g.at(basis(c, N_B, (0, 1, 0))), g.lvl(1):
            raised(g, rrect(-0.0235, -0.056, 0.0235, 0.048, 0.022, n=5), ID_, 0.0080, slope=0.6)
            cylp(g, (-0.0285, 0.0, 0.010), (0.0285, 0.0, 0.010), 0.0095, n=8)
            with g.lvl(2):
                for (x, y) in ((-0.0105, 0.031), (0.0105, 0.031), (-0.0105, -0.030), (0.0105, -0.030)):
                    nut(g, (x, y, 0.0080), (0, 0, 1), 0.0145)
    both(g, side)
    w = 0.357
    sheet(g, [[(w, 2.2275, -0.283), (-w, 2.2275, -0.283), (-w, 2.350, -0.575), (w, 2.350, -0.575)], [(w, 2.350, -0.575), (-w, 2.350, -0.575), (-w, 2.351, -0.832), (w, 2.351, -0.832)]],
          [(0, 1, 0.4), (0, 1, 0)], t=0.0125)


def periscopes(g):
    """Tavandaki dört dönmez gözetleme: ortada ikişer kapaklı kutu, dışta yuvarlak gövdeli, rüzgârlıklı iki periskop."""
    def mid(g):
        with g.at(basis((0.2465, YR(-0.0038), -0.0038), N_R, (0, 0, 1))):       # yerel y ileri
            raised(g, rrect(-0.0885, -0.1555, 0.0885, 0.1555, 0.018, n=3), ID_, 0.0185, slope=0.10)
            for (y0, y1) in ((-0.0086, 0.1490), (-0.1420, -0.0320)):
                ym, hl = (y0 + y1) / 2, (y1 - y0) / 2
                raised(g, rrect(-0.071, ym - hl + 0.006, 0.071, ym + hl - 0.006, 0.012, n=2), Tr(0, 0, 0.0180), 0.0045, slope=0.02, col=0x2C2A22)
                raised(g, rrect(-0.0775, ym - hl, 0.0775, ym + hl, 0.019, n=4), Tr(0, 0, 0.0215), 0.0145, slope=0.42)
            # ön yüzdeki cam şeridi
            quad(g, [(-0.058, 0.1552, 0.004), (0.058, 0.1552, 0.004), (0.058, 0.1540, 0.0155), (-0.058, 0.1540, 0.0155)], (0, 1, 0.1), WIN_C, BLACK, lvl=2)
            with g.lvl(2):
                for (x, y) in ((0.0825, -0.0203), (-0.0825, -0.0203), (0.0825, 0.144), (-0.0825, 0.144), (0.0825, -0.146), (-0.0825, -0.146)):
                    rv(g, (x, y, 0.0185), (0, 0, 1), 0.0042)

    def outer(g):
        cx, cz, zf, w = 0.6225, 0.150, 0.221, 0.052
        c = Vector((0.6195, y3(0.6195, 0.163), 0.163))
        with g.at(basis(c, N3, (0, 0, 1))):
            rev(g, [(0.1020, -0.001), (0.0985, 0.009), (0.0910, 0.011), (0.0845, 0.009), (0.0835, -0.001)], 28, axis='z', sectors=2)
            flat(g, circle(0, 0, 0.0845, 24), at=0.0012, plane='xy', out=1, col=0x2C2A22)
        top, n = 2.069, 24

        def ring(r, y, e=0.0):          # yuvarlak gövde, önünde düz yüzlü pencere kutusu
            a = math.asin(w / r)
            arc = [(r * math.sin(a + (2 * PI - 2 * a) * k / n), r * math.cos(a + (2 * PI - 2 * a) * k / n)) for k in range(n + 1)]
            return [(cx + x, y, cz + z) for (x, z) in arc] + [(cx - w + e, y, zf - e), (cx + w - e, y, zf - e)]
        rows = [ring(0.0735, 1.965), ring(0.0735, 2.0455), ring(0.0785, 2.0465), ring(0.0785, 2.0650), ring(0.0745, top, 0.004)]
        bm = bmesh.new()
        V_ = [[bm.verts.new(p) for p in r] for r in rows]
        m = len(rows[0])
        mid_ = Vector((cx, 2.02, cz + 0.02))
        for i, (A, B) in enumerate(zip(V_, V_[1:])):
            for k in range(m):
                q = [A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]]
                f = bm.faces.new(q)
                f.normal_update()
                d = f.calc_center_median() - mid_
                if f.normal.dot(Vector((d.x, 0, d.z))) < 0 and abs(f.normal.y) < 0.9:
                    f.normal_flip()
                elif i == 1 and abs(f.normal.y) >= 0.9 and f.normal.y > 0:
                    f.normal_flip()
        f = bm.faces.new(V_[-1])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        g.put(bm)
        # pencere, çerçevesi ve yanakları
        quad(g, [(cx - 0.040, 2.012, zf + 0.0012), (cx + 0.040, 2.012, zf + 0.0012), (cx + 0.040, 2.046, zf + 0.0012), (cx - 0.040, 2.046, zf + 0.0012)], (0, 0, 1), WIN_C, GLASS)
        for x in (-0.0485, 0.0485):
            boxr(g, cx + x - 0.0080, cx + x + 0.0080, 1.998, 2.062, zf - 0.008, zf + 0.016, 0x857F69, bev=0.0)
        boxr(g, cx - 0.041, cx + 0.041, 2.000, 2.0115, zf - 0.004, zf + 0.010, 0x857F69, lvl=1)
        boxr(g, cx - 0.041, cx + 0.041, 2.0465, 2.058, zf - 0.004, zf + 0.008, 0x857F69, lvl=1)
        # kalkık rüzgârlık
        q = [(cx - 0.0635, 2.0725, 0.206), (cx + 0.0635, 2.0725, 0.206), (cx + 0.0635, 2.1060, 0.303), (cx - 0.0635, 2.1060, 0.303)]
        sheet(g, [q], (0, 1, -0.3), t=0.006, inner=False)
        quad(g, [(x, y - 0.0058, z + 0.002) for (x, y, z) in q], (0, -1, 0.3), 0x23221D, BLACK)
        with g.lvl(1):
            cylp(g, (cx - 0.056, 2.0715, 0.206), (cx + 0.056, 2.0715, 0.206), 0.0070, n=7)
            for x in (-0.030, 0.030):
                nut(g, (cx + x, top, 0.160), (0, 1, 0), 0.014)
    both(g, mid)
    both(g, outer)


def lifting_eyes(g):
    """Dört kaldırma kulağı: yan levhaya iki yuvarlak başlı cıvatayla bağlı, üstü dışa bükük üçgen levha."""
    def eye(g, c, N, tilt):
        with g.at(basis(c, N, (0, 1, 0))):
            plate(Split(g, 60), rrect(-0.0625, -0.0215, 0.0625, 0.024, 0.019, n=3), [], 0.0, 0.012, 'xy')
            for x in (-0.0375, 0.0375):
                H._spot(g, (x, 0.0, 0.012), (0, 0, 1), 0.016)
                lathe(g, (x, 0.0, 0.012), 'z', [(0.0168, 0.0), (0.0158, 0.0045), (0.0105, 0.0088), (0.0, 0.0105)], None, PAINT, n=12, lvl=1)
            with g.at(Tr(0, 0.0225, 0.0) @ Rx(tilt)):
                arc = [(0.0415 * math.cos(a), 0.0760 + 0.0415 * math.sin(a)) for a in [math.radians(14 + 152 * k / 9) for k in range(10)]]
                plate(Split(g, 60), [(-0.0605, 0.0), (0.0605, 0.0)] + arc, [circle(0, 0.0760, 0.0232, 14)[::-1]], 0.0, 0.012, 'xy')

    def side(g):
        for (y, z, N, X, t) in ((1.8535, 0.7385, N1, x1, 0.42), (2.050, -0.7645, N2, x2, 0.40)):
            eye(g, (X(y, z), y, z), N, t)
    both(g, side)


def spotlight(g):
    """Sağda, tavana cıvatalı kol üstünde ışıldak: yassı çanak, dikey dişli cam, arkada tutamak."""
    y = 2.157
    P = [(-0.455, -0.200), (-0.462, -0.343), (-0.534, -0.343), (-0.611, -0.300), (-0.690, -0.300), (-0.706, -0.284), (-0.706, -0.210), (-0.690, -0.192), (-0.600, -0.192), (-0.534, -0.205)]
    plate(Split(g, 60), P, [], y - 0.008, y, 'xz')
    # kolun içteki ucunu eğik tavana bağlayan takoz
    hexa(g, [(-0.455, y4(0.455, -0.20) - 0.01, -0.208), (-0.500, y4(0.500, -0.20) - 0.01, -0.208), (-0.500, y - 0.008, -0.208), (-0.455, y - 0.008, -0.208),
             (-0.455, y4(0.455, -0.33) - 0.01, -0.336), (-0.500, y4(0.500, -0.33) - 0.01, -0.336), (-0.500, y - 0.008, -0.336), (-0.455, y - 0.008, -0.336)])
    for (x, z) in ((-0.476, -0.226), (-0.474, -0.320)):
        nut(g, (x, y, z), (0, 1, 0), 0.024, lvl=1)
    cx, cz = -0.645, -0.246
    cyl(g, (cx, y - 0.020, cz), 0.0110, 0.026, 'y', n=10)
    nut(g, (cx, y - 0.030, cz), (0, -1, 0), 0.030, lvl=1)
    # ayak: koldan çanağın altına
    rev(g, [(0.031, 0.0), (0.031, 0.007), (0.0235, 0.010), (0.0205, 0.030), (0.0225, 0.052), (0.0225, 0.066)], 16, c=(cx, y, cz), axis='y')
    L = (cx, 2.2585, -0.200)
    with g.at(Tr(*L)):       # yerel z ileri (ışık yönü)
        rev(g, [(0.0, -0.0870), (0.020, -0.0855), (0.040, -0.0780), (0.056, -0.0605), (0.0665, -0.0385), (0.0735, -0.0165), (0.0795, -0.0145), (0.0795, 0.0080), (0.0720, 0.0100), (0.0710, 0.0055), (0.0700, -0.0010)], 26, axis='z')
        # dikey dişli mercek; kenarı bileziğin içine girer (arada boşluk görünmesin)
        n, Rl = 14, 0.0745
        xs = [0.0725 * (k / n - 1) for k in range(2 * n + 1)]
        bm = bmesh.new()
        up, dn = [], []
        for k, x in enumerate(xs):
            h_ = math.sqrt(max(0.0, Rl ** 2 - x * x)) + 1e-4
            z = 0.0012 + 0.0045 * (1 - (x / Rl) ** 2) + (0.0016 if k % 2 else 0.0)
            up.append(bm.verts.new((x, h_, z)))
            dn.append(bm.verts.new((x, -h_, z)))
        for k in range(2 * n):
            f = bm.faces.new((up[k], up[k + 1], dn[k + 1], dn[k]))
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        g.put(bm, LENS_C, GLASS)
        with g.lvl(1):
            cyl(g, (0, 0, 0.0070), 0.0085, 0.004, 'z', LENS_C, GLASS, n=10)
            # üstteki kilit, arkadaki tutamak
            boxr(g, -0.011, 0.011, 0.066, 0.0865, -0.045, 0.004, bev=0.0)
            cylp(g, (0.0, 0.008, -0.080), (0.0, 0.006, -0.128), 0.0085, n=8)
            cylp(g, (-0.036, 0.0055, -0.140), (0.036, 0.0055, -0.140), 0.0070, D, STEEL, n=7)
            cyl(g, (0, 0.0055, -0.139), 0.0125, 0.026, 'z', n=9)
    # besleme kablosu: çanağın altından kola, oradan kabarık kapağın yanına
    tube(g, H.catmull([(cx + 0.006, 2.222, -0.268), (cx + 0.014, 2.214, -0.305), (cx + 0.022, 2.188, -0.330), (cx + 0.050, 2.166, -0.322), (-0.545, 2.166, -0.312), (-0.440, 2.194, -0.324), (-0.360, 2.232, -0.322), (-0.326, 2.236, -0.322)], 3),
         0.0042, BLACK_C, RUBBER, n=5)
    with g.lvl(2):
        cyl(g, (-0.329, 2.236, -0.322), 0.012, 0.012, 'x', n=8)
LENS_C = 0x7E7F75


def aerials(g):
    """Telsizin iki anteni: solda koni dipli, sağda tel halka siperli; ikisi de eğik tavana iki bükük ayakla oturan, yanı açık düz tablada."""
    def stand(x0, x1_, z0, z1, y):
        a, b = min(x0, x1_), max(x0, x1_)
        boxr(g, a, b, y - 0.010, y, z0, z1, bev=0.0)
        for (zf, s) in ((z1, 1), (z0, -1)):          # ön ve arka ayak, dibinde cıvatalı kulak
            q = lambda x, z, dy: (x, y4(x, z) + dy, z)
            zi = zf - s * 0.011
            lo = [q(x, z, -0.006) for (x, z) in ((a, zi), (b, zi), (b, zf), (a, zf))]
            up = [(x, y - 0.010, z) for (x, _, z) in lo]
            skin(g, [lo, up], caps=(False, False))
            o = 0.5 * (a + b)
            f = [(a, zf + s * 0.028), (b, zf + s * 0.028), (b, zf - s * 0.002), (a, zf - s * 0.002)]
            raised3(g, [q(x, z, 0.0) for (x, z) in f], N4 if o > 0 else refl(N4), 0.007, slope=0.3)
            with g.lvl(2):
                for x in (a + 0.018, b - 0.018):
                    nut(g, q(x, zf + s * 0.014, 0.0075), N4 if o > 0 else refl(N4), 0.0165)
    # sol: cıvatalı bilezik ve koni
    y = 2.192
    stand(0.3935, 0.5235, -0.782, -0.634, y)
    c = (0.4585, y, -0.712)
    cyl(g, (c[0], c[1] + 0.006, c[2]), 0.0565, 0.012, 'y', n=22)
    nut_ring(g, (c[0], c[1] + 0.012, c[2]), 'y', 0.0445, 6, 0.0145, lvl=2)
    rev(g, [(0.0345, 0.0115), (0.0330, 0.0210), (0.0120, 0.0760), (0.0100, 0.0820), (0.0060, 0.0835)], 18, c=c, axis='y', col=0x5B563F)
    whip(g, (c[0], c[1] + 0.080, c[2]))
    # sağ: taban, yalıtkan gövde, üç telli halka siper
    stand(-0.3940, -0.5220, -0.782, -0.632, y)
    c = (-0.452, y, -0.700)
    cyl(g, (c[0], c[1] + 0.004, c[2]), 0.0500, 0.008, 'y', n=18)
    nut_ring(g, (c[0], c[1] + 0.008, c[2]), 'y', 0.0390, 4, 0.0145, a0=PI / 4, lvl=2)
    rev(g, [(0.0245, 0.007), (0.0245, 0.020), (0.0180, 0.023), (0.0180, 0.068), (0.0220, 0.071), (0.0220, 0.096), (0.0180, 0.100), (0.0125, 0.120), (0.0070, 0.128)], 14, c=c, axis='y', col=0x4A4636)
    with g.lvl(1):
        boxr(g, c[0] - 0.012, c[0] + 0.012, c[1] + 0.066, c[1] + 0.112, c[2] + 0.017, c[2] + 0.030, 0x5B563F, bev=0.0)
        torus(g, (c[0], 2.372, c[2]), 'y', 0.0620, 0.0036, D, STEEL, n=22, m=5)
        for k in range(3):
            a = 2 * PI * k / 3 + 0.5
            tube(g, [(c[0] + 0.020 * math.sin(a), c[1] + 0.082, c[2] + 0.020 * math.cos(a)), (c[0] + 0.042 * math.sin(a), 2.325, c[2] + 0.042 * math.cos(a)),
                     (c[0] + 0.062 * math.sin(a), 2.372, c[2] + 0.062 * math.cos(a))], 0.0028, D, STEEL, n=5, caps=False)
    whip(g, (c[0], c[1] + 0.124, c[2]))


def round_shovel(g, p, d, up, L, blade=0.170, w=0.083):
    """Yuvarlak ağızlı kısa kürek (kutunun arkasında): p ağzın ucu, d sapa doğru."""
    with g.at(basis(p, up, d)):
        n, bm = 9, bmesh.new()
        q0 = 0.066
        out = [(-w * math.sin(PI / 2 * k / n), q0 - q0 * math.cos(PI / 2 * k / n)) for k in range(n, 0, -1)] + [(0.0, 0.0)] + [(w * math.sin(PI / 2 * k / n), q0 - q0 * math.cos(PI / 2 * k / n)) for k in range(1, n + 1)]
        out += [(w, blade - 0.012), (w - 0.012, blade), (-w + 0.012, blade), (-w, blade - 0.012)]
        z = lambda x, y: 0.004 + 0.014 * (x / w) ** 2 + 0.004 * y / blade
        rim = [bm.verts.new((x, y, z(x, y))) for (x, y) in out]
        inn = [bm.verts.new((x * 0.45, 0.075 + (y - 0.075) * 0.45, z(x * 0.45, y) + 0.0005)) for (x, y) in out]
        for k in range(len(out)):
            bm.faces.new((rim[k], rim[(k + 1) % len(out)], inn[(k + 1) % len(out)], inn[k]))
        bm.faces.new(inn)
        for f in bm.faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        bk = bm.copy()      # ağzın arkası ve ince kenarı
        bmesh.ops.reverse_faces(bk, faces=bk.faces[:])
        bmesh.ops.translate(bk, verts=bk.verts[:], vec=(0, 0, -0.0025))
        bk.verts.ensure_lookup_table()
        b0 = [bk.verts[k] for k in range(len(out))]
        b1 = [bk.verts.new(b.co + Vector((0, 0, 0.0025))) for b in b0]
        for k in range(len(out)):
            k2 = (k + 1) % len(out)
            f = bk.faces.new((b0[k], b0[k2], b1[k2], b1[k]))
            f.normal_update()
            e_ = b0[k2].co - b0[k].co
            if f.normal.dot(Vector((e_.y, -e_.x, 0))) * (1 if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(out, out[1:] + out[:1])) > 0 else -1) < 0:
                f.normal_flip()
        g.put(bm, 0x3F3C38, STEEL)
        g.put(bk, 0x3F3C38, STEEL)
        cylp(g, (0, blade - 0.050, 0.012), (0, blade + 0.150, 0.022), 0.0120, BLACK_C, BLACK, n=8, r2=0.0185)
        cylp(g, (0, blade + 0.140, 0.022), (0, L - 0.030, 0.022), 0.0155, WOOD_T, WOOD, n=8)
        cylp(g, (0, L - 0.050, 0.022), (0, L - 0.008, 0.022), 0.0185, BLACK_C, BLACK, n=8)
        cylp(g, (-0.065, L, 0.022), (0.065, L, 0.022), 0.0140, BLACK_C, BLACK, n=8)


def whip(g, p, L=1.22):
    """Kamçı anten: tek 4 ft'lik çubuk (Aerial Rod F), dibinde bilezik."""
    x, y, z = p
    cyl(g, (x, y + 0.018, z), 0.0068, 0.036, 'y', D, STEEL, n=8)
    tube(g, [(x, y, z), (x, y + L * 0.5, z - 0.002), (x, y + L, z - 0.010)], 0.0046, D, STEEL, n=6, r1=0.0026)


def rear_box(g):
    """Arkadaki istif kutusu (kıvrık kapak, perçinli dikiş, arkasında kürek) ve iki yanındaki yangın söndürücüler."""
    prof = [(-1.170, 1.925), (-1.300, 1.916), (-1.400, 1.904), (-1.421, 1.897), (-1.432, 1.880), (-1.436, 1.858), (-1.4660, 1.604), (-1.4755, 1.603), (-1.4775, 1.580), (-1.4685, 1.578), (-1.4725, 1.500),
            (-1.4660, 1.490), (-1.250, 1.470), (-1.170, 1.470)]
    W = 0.410
    xs = (-W, -0.21, 0.02, 0.23, W)
    # kapağın kenarı hafif eğri büğrü (kullanıcının görselindeki çarpık sac)
    dents = {1: 0.006, 2: -0.003, 3: 0.005}
    secs = []
    for i, x in enumerate(xs):
        d = dents.get(i, 0.0)
        secs.append([(x, y + (d if 1.85 < y < 1.905 else 0.0), z + (d * 0.6 if 1.85 < y < 1.905 else 0.0)) for (z, y) in prof])
    skin(g, secs, skip=(len(prof) - 2,), caps=(True, True))
    N = Vector((0, 0.030, -0.254)).normalized()
    with g.lvl(2):
        for k in range(17):
            x = -0.388 + 0.776 * k / 16
            rv(g, (x, 1.616, -1.4650), N, 0.0056)
            rv(g, (x, 1.562, -1.4695), (0, 0.05, -1), 0.0056)
    with g.lvl(1):       # yan uçlarda katlı sac kenarı
        for s in (1, -1):
            tube(g, [(s * (W + 0.001), y, z) for (z, y) in prof[2:11]], 0.0045, None, PAINT, n=5, caps=False)
    # kürek: ağzı sağda, sapı solda; iki kelepçe
    zf = lambda y: -1.436 - (1.858 - y) * 0.1181
    round_shovel(g, (-0.376, 1.708, zf(1.708) + 0.001), (1, 0, 0), N, L=0.728)
    for x in (0.258, -0.157):
        with g.at(basis((x, 1.708, zf(1.708)), N, (1, 0, 0))), g.lvl(1):
            raised(g, rrect(-0.050, -0.0165, 0.050, 0.0165, 0.012, n=3), ID_, 0.005, slope=0.4)
            tube(g, [(-0.023, 0, 0.0), (-0.023, 0, 0.030), (-0.012, 0, 0.0425), (0.012, 0, 0.0425), (0.023, 0, 0.030), (0.023, 0, 0.0)], 0.0060, D, STEEL, n=6, caps=False)
            with g.lvl(2):
                for s in (-0.038, 0.038):
                    nut(g, (s, 0, 0.005), (0, 0, 1), 0.0155)

    def bottle(g):
        x = 0.4765
        u = Vector((0, 0.83, 0.558)).normalized()
        p = Vector((x, 1.532, -1.431))
        M, _ = H.K.look(p, p + u)
        with g.at(M):
            rev(g, [(0.0, 0.0), (0.022, 0.003), (0.037, 0.013), (0.047, 0.033), (0.0512, 0.060), (0.0520, 0.098), (0.0500, 0.140), (0.0440, 0.172), (0.0340, 0.200), (0.0220, 0.221), (0.0170, 0.231)], 20, axis='z', col=0x5F5A41)
            rev(g, [(0.0170, 0.230), (0.0170, 0.243), (0.0205, 0.245), (0.0205, 0.254), (0.0160, 0.256), (0.0160, 0.267), (0.0205, 0.269), (0.0205, 0.278), (0.0160, 0.280), (0.0160, 0.297),
                    (0.0215, 0.299), (0.0215, 0.314), (0.0, 0.318)], 14, axis='z', col=D, cls=STEEL)
            with g.lvl(1):
                t = 0.121
                rev(g, [(0.0510, t - 0.0125), (0.0548, t - 0.0115), (0.0548, t + 0.0115), (0.0508, t + 0.0125)], 20, axis='z', col=D, cls=STEEL)
                cylp(g, (0.0, 0.0205, 0.306), (0.0, 0.050, 0.282), 0.0055, D, STEEL, n=6)
        # kuşağın tokası, kutunun yanına giden kol; boyundaki askı
        q = p + u * 0.121
        v = Vector((0, -0.558, 0.83)).normalized()
        with g.at(basis(tuple(q + Vector((0.054, 0, 0))), (1, 0, 0), tuple(v))), g.lvl(1):
            raised(g, rrect(-0.0165, -0.026, 0.0165, 0.026, 0.005, n=2), ID_, 0.008, slope=0.3, col=D, cls=STEEL)
            with g.lvl(2):
                for s in (-0.015, 0.015):
                    nut(g, (0, s, 0.008), (0, 0, 1), 0.013)
        boxr(g, W - 0.001, x - 0.045, q.y - 0.013, q.y + 0.013, q.z - 0.013, q.z + 0.013, D, STEEL)
        q = p + u * 0.288
        boxr(g, W - 0.001, x + 0.020, q.y - 0.0065, q.y + 0.0065, q.z - 0.013, q.z + 0.013, D, STEEL)
    both(g, bottle)


# ---------------------------------------------------------------- toplar ve nişan
def sleeve(g):
    """Namlu yayının delikli kovanı: iki sıra altışar uzun oval pencere, içeride yay."""
    R, R0, m, hw = 0.0465, 0.0385, 6, 0.0155
    a_ = 2 * PI / m
    rev(g, [(R, 0.105), (R, 0.217)], 24, GUNC, STEEL, axis='z')
    rev(g, [(R, 0.515), (0.0450, 0.5195), (0.0420, 0.5225), (0.0310, 0.5235)], 24, GUNC, STEEL, axis='z')
    rev(g, [(R0, 0.205), (R0, 0.515)], 14, 0x1F2123, STEEL, axis='z', pat=P_THREAD, lvl=1)
    rev(g, [(R0 - 0.0005, 0.205), (R0 - 0.0005, 0.515)], 8, 0x1F2123, STEEL, axis='z')
    for (za, zb) in ((0.227, 0.355), (0.375, 0.505)):
        for k in range(m):
            ac = a_ * k
            f = lambda u, z, r=R: (r * math.sin(u / R + ac), r * math.cos(u / R + ac), z)
            U = R * a_ / 2
            zz0, zz1 = (0.217, 0.365) if za < 0.3 else (0.365, 0.515)
            outer = [(-U, zz0), (-U / 2, zz0), (0, zz0), (U / 2, zz0), (U, zz0), (U, zz1), (U / 2, zz1), (0, zz1), (-U / 2, zz1), (-U, zz1)]
            slot = rrect(-hw, za, hw, zb, hw, n=3)
            bm = bmesh.new()
            loops = [outer, slot]
            vs = [bm.verts.new(f(*p)) for lp in loops for p in lp]
            for t in H.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops]):
                fc = bm.faces.new([vs[i] for i in t])
                fc.normal_update()
                c = fc.calc_center_median()
                if fc.normal.dot(Vector((c.x, c.y, 0))) < 0:
                    fc.normal_flip()
            g.put(bm, GUNC, STEEL)
            # pencerenin kalınlığı
            bm = bmesh.new()
            A = [bm.verts.new(f(*p)) for p in slot]
            B = [bm.verts.new(f(p[0], p[1], R0)) for p in slot]
            n = len(slot)
            mid = Vector(f(0, (za + zb) / 2, (R + R0) / 2))
            for i in range(n):
                fc = bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
                fc.normal_update()
                c = fc.calc_center_median()
                if fc.normal.dot(mid - c) < 0:
                    fc.normal_flip()
            g.put(bm, GUNC, STEEL, lvl=1)


def rotor(g):
    """Döner beşik: iki yanda ince, ortada kalın silindir, öne inen eğik siper ve altındaki yay yüzey; ortada nişan dürbününün deliği."""
    ar = lambda r, a0, a1, n: [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    body = ar(0.0985, 190, 10, 14) + [(0.150, -0.115), (0.165, -0.150)] + ar(0.223, -44.5, -125, 9)
    skin(g, [[(x, y, z) for (z, y) in body] for x in (-0.183, 0.183)])
    # orta blok: ön yüzü delikli
    blk = ar(0.155, 150, 12, 12) + [(0.163, 0.033), (0.163, -0.040), (0.060, -0.040), (-0.110, 0.020)]
    n = len(blk)
    iF = [k for k in range(n) if abs(blk[k][0] - 0.163) < 1e-6 and abs(blk[(k + 1) % n][0] - 0.163) < 1e-6][0]
    skin(g, [[(x, y, z) for (z, y) in blk] for x in (-0.082, 0.082)], skip=(iF,))
    flat(g, rect(0.164, 0.073, 0, -0.0035), [circle(0, 0.0, 0.0285, 18)], at=0.163, plane='xy', out=1)
    rev(g, [(0.0285, 0.163), (0.0285, 0.126)], 18, axis='z', col=0x26251F)
    flat(g, circle(0, 0, 0.0285, 18), at=0.126, plane='xy', out=1, col=0x15161A, cls=BLACK)
    with g.lvl(1):
        rev(g, [(0.034, 0.1632), (0.034, 0.1665), (0.0285, 0.1665)], 18, axis='z')
        for s in (1, -1):       # yan silindirlerin iç bilezikleri
            rev(g, [(0.0985, s * 0.1445 - 0.006), (0.1015, s * 0.1445 - 0.004), (0.1015, s * 0.1445 + 0.004), (0.0985, s * 0.1445 + 0.006)], 26, arc=PI * 0.94, a0=-1.35)

    def gun(g):
        with g.at(Tr(GX, GY, 0)):
            sleeve(g)
            rev(g, [(0.0310, 0.520), (0.0310, 0.788), (0.0295, 0.796), (0.0190, 0.836), (0.0180, 0.846), (0.0170, 1.290), (0.0185, 1.318), (0.0205, 1.345), (0.0205, 1.362), (0.0190, 1.367), (0.0105, 1.367),
                    (0.0100, 1.290)], 18, GUNC, STEEL, axis='z')
            flat(g, circle(0, 0, 0.0102, 10), at=1.291, plane='xy', out=1, col=WIN_C, cls=BLACK)
            # namlu bileziği: 45° yatık kelepçe bloğu; üst iç ucu beşiğin renginde, alt dış ucu çelik
            with g.at(Rz(PI / 4)):       # yerel y: içe-yukarı (sol topta -x, +y)
                boxr(g, -0.0275, 0.0275, -0.082, 0.034, 0.128, 0.166, GUNC, STEEL, bev=0.0)
                boxr(g, -0.0300, 0.0300, 0.032, 0.0850, 0.126, 0.170, bev=0.0)
                nut(g, (0, 0.0610, 0.170), (0, 0, 1), 0.020, lvl=1)
                nut(g, (0, -0.0690, 0.166), (0, 0, 1), 0.018, col=GUNC, cls=STEEL, lvl=1)
            rev(g, [(R_ + 0.0465, z) for (R_, z) in ((0.0, 0.176), (0.005, 0.179), (0.005, 0.190), (0.0, 0.193))], 24, GUNC, STEEL, axis='z', lvl=1)
            # namlu altındaki kısa kurma çubuğu
            cylp(g, (0.0, -0.058, 0.100), (0.0, -0.058, 0.205), 0.0075, GUNC, STEEL, n=8, lvl=1)
    both(g, gun)


def aim_frame(g):
    """Nişan çerçevesi: tavandaki iki yarıktan çıkan boru; önünde asılı üç halkalı nişangâh. Nişancının gözü çevresinde döner."""
    bez = lambda A, B, C, n: [A * (1 - t) ** 2 + B * 2 * t * (1 - t) + C * t * t for t in [k / n for k in range(n + 1)]]
    with g.part(g.parallel(FRAME_P)):
        X, zf, yt = 0.404, -0.062, 2.3570
        a, b, c = Vector((X, 2.095, -0.5196)), Vector((X, 2.3385, -0.3950)), Vector((X, yt, zf))
        u, v = (b - a).normalized(), (c - b).normalized()
        pts = [a] + bez(b - u * 0.064, b, b + v * 0.064, 5) + bez(c - v * 0.175, c, Vector((X - 0.145, yt, zf)), 8)
        pts = [tuple(p) for p in pts]
        tube(g, pts + [(-x, y, z) for (x, y, z) in reversed(pts)], 0.0125, None, PAINT, n=10)
        boxr(g, -0.0235, 0.0235, 2.3065, 2.3440, -0.0880, -0.0610, 0x55513C, bev=0.0)
        c = (0.0, 2.2280, -0.0735)
        for r in (0.0785, 0.0490, 0.0205):
            torus(g, c, 'z', r, 0.0023, BLACK_C, BLACK, n=max(14, int(r * 420)), m=5, lvl=None if r > 0.07 else 1)
        for (dx, dy) in ((1, 0), (0, 1)):
            cylp(g, (c[0] - dx * 0.0785, c[1] - dy * 0.0785, c[2]), (c[0] + dx * 0.0785, c[1] + dy * 0.0785, c[2]), 0.0016, BLACK_C, BLACK, n=4, lvl=1)


# ---------------------------------------------------------------- motor güvertesindeki battaniye ruloları
def roll(g, x0, x1_, y0, y1, z0, z1, straps, seed, pinch):
    """Kayışla sıkılmış battaniye rulosu: yassı kesit, kayışların arasında şişkin, kayışa toplanan kırışıklar, uçlarında sarmal kat."""
    cx, cy, a, b = (x0 + x1_) / 2, (y0 + y1) / 2, (x1_ - x0) / 2, (y1 - y0) / 2
    n, L = 34, z1 - z0
    st = [(z0 + L * s) for s in straps]
    zs = sorted(set([z0, z0 + 0.012, z0 + 0.035, z1 - 0.035, z1 - 0.012, z1] + [z0 + L * k / 12 for k in range(1, 12)] + [s + d for s in st for d in (-0.055, -0.030, -0.013, 0.013, 0.030, 0.055)]))
    zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > 0.006]

    def sec(z, k=1.0, bare=False):
        e = min(z - z0, z1 - z)
        k *= 0.955 + 0.045 * min(1.0, max(0.0, e / 0.035)) ** 0.5
        near = 0.0
        for s in st:
            k *= 1 - pinch * math.exp(-((z - s) / 0.050) ** 2)
            near = max(near, math.exp(-((abs(z - s) - 0.035) / 0.045) ** 2))
        out = []
        for j in range(n):
            t = 2 * PI * j / n
            c_, s_ = math.cos(t), math.sin(t)
            q = (abs(c_) ** 2.5 + abs(s_) ** 2.5) ** (-1 / 2.5)
            w = 1 + 0.022 * math.sin(3 * t + seed + 9 * z) + 0.016 * math.sin(7 * t + 2.3 * seed - 14 * z) + 0.012 * math.sin(5 * t - 21 * z + seed)
            if not bare:
                w += 0.026 * near * math.sin(9 * t + 3.1 * seed + 4 * z) + 0.010 * math.sin(2 * t + 37 * z + seed)
            x, y = a * q * c_ * k * w, b * q * s_ * k * w
            out.append((cx + x + 0.006 * math.sin(7 * z + seed), max(y0, cy + y - (1 - k) * b * 0.6), z))
        return out
    rows = [sec(z) for z in zs]
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in r] for r in rows]
    for A, B in zip(R, R[1:]):
        for j in range(n):
            bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    bm.normal_update()
    f0 = bm.faces[:][0]
    c = f0.calc_center_median()
    if f0.normal.dot(Vector((c.x - cx, c.y - cy, 0))) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g.put(bm, ROLL_C, CANVAS)
    for (z, d) in ((z0, -1), (z1, 1)):
        ring = sec(z)
        # uç: içeri göçük koyu taban, üstünde sarılmış katların kenarı
        zi = z - d * 0.016
        bm = bmesh.new()
        A = [bm.verts.new(p) for p in ring]
        B = [bm.verts.new((cx + (p[0] - cx) * 0.93, cy + (p[1] - cy) * 0.93, zi)) for p in ring]
        for j in range(n):
            f = bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
            f.normal_update()
            if f.normal.dot(Vector((0, 0, d))) < 0:
                f.normal_flip()
        f = bm.faces.new(B)
        f.normal_update()
        if f.normal.z * d < 0:
            f.normal_flip()
        g.put(bm, ROLL_D, CANVAS)
        turns, m = 2.6, 64
        pts = []
        for k in range(m + 1):
            t = k / m
            r = 0.93 - 0.80 * t
            th = 2 * PI * turns * t + seed
            c_, s_ = math.cos(th), math.sin(th)
            q = (abs(c_) ** 2.5 + abs(s_) ** 2.5) ** (-1 / 2.5)
            pts.append((cx + a * q * c_ * r * 0.955, max(y0 + 0.014, cy + b * q * s_ * r * 0.955 - 0.002), zi + d * 0.007))
        tube(g, pts, 0.0125, ROLL_C, CANVAS, n=6, r1=0.010)
    for s in st:       # kayış ve tokası
        bm = bmesh.new()
        w = 0.0125
        A = [[bm.verts.new((cx + (p[0] - cx) * k, max(y0 - 0.001, cy + (p[1] - cy) * k), s + dz)) for p in sec(s, bare=True)] for (k, dz) in ((0.985, -w), (1.040, -w * 0.9), (1.040, w * 0.9), (0.985, w))]
        for P_, Q_ in zip(A, A[1:]):
            for j in range(n):
                f = bm.faces.new((P_[j], P_[(j + 1) % n], Q_[(j + 1) % n], Q_[j]))
        bm.normal_update()
        f0 = max(bm.faces, key=lambda f_: abs(f_.normal.y))
        if f0.normal.y * (f0.calc_center_median().y - cy) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        g.put(bm, H.CANV, CANVAS)
        top = max(sec(s, bare=True), key=lambda p: p[1])
        with g.lvl(2):
            boxr(g, cx - 0.018, cx + 0.018, top[1] + 0.003, top[1] + 0.013, s - 0.017, s + 0.017, D, STEEL)


ROLL_C, ROLL_D = 0x6B664D, 0x37331F


def blankets(g):
    roll(g, 0.443, 0.781, 1.388, 1.614, -2.355, -1.668, (0.36, 0.64), 0.6, 0.085)
    roll(g, -0.781, -0.441, 1.386, 1.624, -2.355, -1.690, (0.52,), 2.4, 0.150)


# ================================================================ boya
# El ve ayakla aşınan yerler (kule): (merkez, yarıçap, güç, iki yanda da mı)
HANDWEAR = [
    ((0.0, 2.350, -0.575), 0.17, 0.55, False), ((0.20, 2.351, -0.832), 0.14, 0.75, True), ((0.350, 2.235, -0.290), 0.11, 0.80, True),
    ((0.404, 2.340, -0.360), 0.13, 0.85, True), ((0.365, 2.357, -0.105), 0.12, 0.85, True), ((0.0, 2.357, -0.062), 0.20, 0.70, False),
    ((0.690, 1.930, 0.740), 0.10, 0.90, True), ((0.640, 2.120, -0.765), 0.10, 0.90, True),
    ((0.6225, 2.100, 0.285), 0.10, 0.85, True), ((0.6225, 2.066, 0.090), 0.09, 0.75, True), ((0.2465, 2.175, 0.145), 0.10, 0.75, True), ((0.2465, 2.235, -0.145), 0.09, 0.65, True),
    ((0.844, 1.990, 0.020), 0.13, 0.80, True), ((0.920, 1.480, 0.033), 0.12, 0.75, True), ((0.490, 2.130, -0.985), 0.11, 0.75, True),
    ((0.600, 1.925, 0.880), 0.11, 0.90, True), ((0.640, 1.470, 0.905), 0.11, 0.90, True), ((0.190, 1.985, 0.880), 0.09, 0.85, True), ((0.190, 1.650, 0.895), 0.09, 0.75, True),
    ((0.390, 1.905, -1.415), 0.13, 0.90, True), ((0.0, 1.905, -1.415), 0.17, 0.65, False), ((0.410, 1.550, -1.470), 0.11, 0.75, True),
    ((0.4585, 2.192, -0.710), 0.09, 0.65, True), ((-0.645, 2.335, -0.200), 0.09, 0.75, False), ((0.0, 1.895, 0.790), 0.09, 0.65, False),
]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', H.Z1.unhide_ao(P))
    H.calm(P, WEAR)
    Q = H.Paint(P)
    base, yaw, gun = Q.part('base'), Q.part('yaw'), Q.part(*[k for k in P.PID if k not in ('base', 'yaw')])
    x, y, z, nx, ny, nz = Q.x, Q.y, Q.z, Q.nx, Q.ny, Q.nz
    ax_, sx = np.abs(x), np.where(x < 0, -1.0, 1.0).astype(np.float32)
    lin, nzf, ss = Q.lin, Q.nz_, H._ss
    H.weather_hull(Q, base)
    pn = Q.cls == PAINT
    H.mottle(Q, np.flatnonzero((yaw | gun) & pn), 1.0)

    # ---- kule levhaları: her levha kendi düzleminde aranır
    def face(N, d):
        return yaw & pn & (np.abs(ax_ * N.x + y * N.y + z * N.z - d) < 0.003) & (nx * sx * N.x + ny * N.y + nz * N.z > 0.93)
    fo = face(N_P, N_P.y * 1.456 + N_P.z * 0.905)
    s1, s2, r3, r4 = face(N1, D1), face(N2, D2), face(N3, D3), face(N4, D4)
    rr = yaw & pn & (np.abs(z - np.where(y >= 1.897, -1.173 + 0.80 * (y - 1.897), -1.216 + (y - YB) * 0.0998)) < 0.003) & (nz < -0.5)
    strip = face(N_R, N_R.y * S1.y + N_R.z * S1.z)
    lid = yaw & pn & (z < -0.28) & (z > -0.84) & (y > 2.22) & (ny > 0.7)
    bx_ = yaw & pn & (z < -1.38) & (ax_ < 0.412) & (nz < -0.6) & (y < 1.88)          # istif kutusunun arka yüzü
    bs = yaw & pn & (z < -1.18) & (np.abs(ax_ - 0.410) < 0.003) & (np.abs(nx) > 0.9)
    H.rain(Q, np.flatnonzero(fo), 1.985 - np.maximum(0, ax_[fo] - 0.354) * 0.304, seed=11.0, L=(0.06, 0.42), dark=0.54)
    k = np.flatnonzero(s1)
    H.rain(Q, k, A_.y + (0.815 - z[k]) / (0.815 - D_.z) * (D_.y - A_.y), seed=12.0, L=(0.06, 0.44), dark=0.54)
    k = np.flatnonzero(s2)
    H.rain(Q, k, np.where(z[k] > F_.z, D_.y + (D_.z - z[k]) / (D_.z - F_.z) * (F_.y - D_.y), F_.y + (z[k] - F_.z) * (F_.y - E2.y) / (F_.z - E2.z)), seed=13.0, L=(0.06, 0.46), dark=0.56)
    H.rain(Q, np.flatnonzero(rr), 2.332, seed=14.0, L=(0.06, 0.40), dark=0.60)
    H.rain(Q, np.flatnonzero(bx_), 1.862, seed=15.0, L=(0.05, 0.28), dark=0.62)
    H.rain(Q, np.flatnonzero(bs), 1.905, seed=16.0, L=(0.05, 0.28), dark=0.62)
    side = fo | s1 | s2 | rr | bx_ | bs
    k = np.flatnonzero(side)
    n = nzf(k, 6.0, (3.0, 1.0, 8.0), 3)
    Q.dirt(k, 0.36 * ss(YB + 0.26, YB, y[k]) * (0.10 + 1.0 * n), 0x3A3124)
    # yan levhalarda el ve omuz kiri: birkaç santimlik yumuşak koyu lekeler, aşağıda sıklaşır (kullanıcının görselleri)
    k = np.flatnonzero(s1 | s2)
    n, c_ = nzf(k, 15.0, (4.0, 7.0, 1.0), 3), nzf(k, 2.7, (8.0, 2.0, 5.0), 2)
    Q.dirt(k, 0.17 * ss(0.58, 0.72, n) * ss(0.46, 0.66, c_) * (0.20 + 0.80 * ss(1.98, 1.62, y[k])), 0x2E2A1F)
    for (m, ns, nc, sd) in ((fo, 14, 5, 41), (rr, 11, 4, 45), (bx_ | bs, 8, 5, 46), (strip, 6, 3, 47), (lid, 7, 4, 48)):
        H.scratches(Q, np.flatnonzero(m), ns, seed=sd, L=(0.04, 0.24), k=0.62)
        H.chips(Q, np.flatnonzero(m), nc, seed=sd + 10)
    for sg in (1, -1):
        for (m, ns, nc, sd) in ((s1, 11, 4, 61), (s2, 14, 5, 64), (r3, 8, 3, 67), (r4, 7, 3, 70)):
            j = np.flatnonzero(m & (x * sg > 0))
            H.scratches(Q, j, ns, seed=sd + sg, L=(0.04, 0.26), k=0.62)
            H.chips(Q, j, nc, seed=sd + sg + 20)
    # ön levhanın konik cıvataları: çevresinde kahverengi kir halkası
    k = np.flatnonzero(fo)
    for (bx0, by0) in ((0.478, 1.865), (0.400, 1.707), (0.510, 1.546)):
        d = np.hypot(ax_[k] - bx0, y[k] - by0)
        near = d < 0.11
        j = k[near]
        Q.dirt(j, 0.34 * ss(0.100, 0.056, d[near]) * (0.25 + 0.9 * nzf(j, 14.0, (2.0, 5.0, 1.0), 3)), 0x4A3923)
    # ---- tavan: ayak ve el kiri
    k = np.flatnonzero(r3 | r4 | strip | lid)
    Q.dirt(k, 0.03 + 0.13 * ss(0.46, 0.74, nzf(k, 3.6, (6.0, 1.0, 4.0), 3)))
    # kanal ve top girintisi: yağlı is, dibinde koyulaşır
    k = np.flatnonzero(yaw & pn & (ax_ < REC + 0.004) & (z > -0.21) & (z < 0.842) & (y > 1.58) & (y < YR(0) + 0.02) & ~fo & ~strip)
    n = nzf(k, 5.0, (1.0, 6.0, 3.0), 3)
    Q.dirt(k, 0.14 + 0.30 * n + 0.22 * ss(1.95, 1.62, y[k]))
    Q.GL[k] += 0.04
    # taban ve bilezik
    k = np.flatnonzero(yaw & pn & (y < YB + 0.004) & (y > 1.34) & (ny < 0.5) & ~side)
    Q.dirt(k, 0.45 + 0.2 * nzf(k, 5.0, (1.0, 1.0, 3.0), 2))
    H.drips(Q, yaw & pn, [s_ for s_ in H.SPOTS if s_[3] == 'yaw'], seed=2.0, k=1.0)
    # ---- döner beşik: yağlı kir, altta gres; nişan çerçevesi: elde koyulaşmış boya
    k = np.flatnonzero(gun & pn)
    n = nzf(k, 7.0, (1.0, 4.0, 2.0), 3)
    Q.dirt(k, 0.07 + 0.26 * ss(0.36, 0.70, n))
    Q.GL[k] += 0.04
    # ---- çelik: nötr, hafif sıcak; kürek ağzı paslı kahverengi
    H.gunmetal(Q, np.flatnonzero((yaw | gun) & (Q.cls == STEEL)), tone=(0.052, 0.046, 0.039))
    k = np.flatnonzero(yaw & Q.mark(0x3F3C38) & (Q.cls == STEEL))
    if len(k):
        n = nzf(k, 9.0, (2.0, 2.0, 5.0), 3)
        Q.C[k] = (lin(0x2C2823)[None] * (1 - n)[:, None] + lin(0x433828)[None] * n[:, None]) * (0.80 + 0.35 * Q.hi[k])[:, None]
        Q.set_cls(k, H.EARTH)
        Q.GL[k] += 0.10
    # ---- battaniyeler: güneşte solmuş sırt, kıvrım diplerinde kahverengi, altta kir
    k = np.flatnonzero((yaw | base) & (Q.cls == CANVAS))
    n = nzf(k, 5.0, (2.0, 2.0, 8.0), 3)
    f_ = np.asarray(P.fbm(x[k] * 7.0 + 3.0, y[k] * 7.0 + 1.0, z[k] * 17.0 + 5.0, 3), np.float32)
    Q.mixc(k, lin(0x7C765D)[None] * (0.9 + 0.2 * Q.hi[k])[:, None], np.clip(0.24 * ss(0.05, 0.85, ny[k]) * ss(0.30, 0.70, n), 0, 0.5))
    Q.mixc(k, lin(0x4F4330)[None] * (0.9 + 0.2 * Q.hi[k])[:, None], 0.24 * ss(0.44, 0.72, f_))
    Q.mixc(k, lin(0x2F2A1D)[None], np.clip(0.26 * ss(0.48, 0.28, n) + 0.30 * ss(0.0, -0.8, ny[k]), 0, 0.6))
    bk = np.flatnonzero((yaw | gun) & Q.mark(H.WIN_C) & (Q.cls == H.BLACK))
    Q.C[bk] = lin(0x15110D)[None] * (0.75 + 0.5 * Q.hi[bk])[:, None]
    Q.set_cls(bk, H.EARTH)
    # ---- el ve ayak aşınması, kenarda açılmış boya (ön levhada belirgin)
    k = np.flatnonzero((yaw | gun) & (Q.cls == PAINT))
    for i, (c, r, kk, two) in enumerate(HANDWEAR):
        for sg in ((1, -1) if two else (1,)):
            Q.handwear(k, (c[0] * sg, c[1], c[2]), r, k=kk, seed=0.9 * i + sg)
    H.edges(Q, k, 1.0, seed=33.0)
    H.edges(Q, np.flatnonzero(yaw & (Q.cls == PAINT) & (z > 0.80) & (y > 1.44)), 0.8, seed=35.0)
    pt = (base | yaw | gun) & (Q.cls == PAINT)
    low = base & (((y < H.YF + 0.02) & (ax_ > H.XH - 0.02)) | (y < 1.0))          # çamurluk ve alt gövde: toz kalır
    H.settle(Q, np.flatnonzero(pt & low), WEAR, dustc=DUST)
    H.settle(Q, np.flatnonzero(pt & ~low), WEAR, dust=0.30, dustc=DUST)


def build(g):
    H.hull(g, travel_lock=False, shovels=(1,))
    # kutunun altında, orta güverte kapağının ön menteşeleri (kullanıcının 4. görseli)
    for x in (-0.300, 0.004, 0.310):
        H.lug_hinge(g, (x, H.ROOF + 0.006, -1.245), (0, 1, 0), (0, 0, -1), 0.80)
    blankets(g)
    n0 = g.tris()
    with g.part('yaw'):
        turret(g)
        recess(g)
        front_plate(g)
        cover(g)
        periscopes(g)
        lifting_eyes(g)
        spotlight(g)
        aerials(g)
        rear_box(g)
    aim_frame(g)
    with g.part('pitch'):
        rotor(g)
    print(f'ucgen: govde {n0}, kule ve top {g.tris() - n0}')
    print('gizli yuz:', cull_hidden(g), 'kapali yuz (sayi, m2):', cull_enclosed(g, keep=[((-0.645, 2.2585, -0.203), 0.084)]))      # ışıldağın bileziği camla iç içe: dokunma
