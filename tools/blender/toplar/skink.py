# Skink (Tank, AA, 20 mm Quad; Kanada, 1944): Grizzly I gövdesinde (Kanada yapımı M4A1; _grizzly.py) kapalı döküm kule
# (Dominion Foundries, 57/50/25 mm), her biri kendi muylusunda ve kendi silindir kalkanında dört 20 mm Polsten: iki alt (iç),
# iki üst (dış). SKC 1001'in Temmuz 1944 hâli: geç kule, Polsten, CDP palet. Kaynaklar S/arac/cikti/skink/plan.md ve
# S/arac/veri/skink.md'de.
# Eksen (oyun, m): x yan (+x aracın SOLU), y yukarı (y=0 paletin altı), z ileri; köken kulenin dönüş ekseni.
# Dinlenme: kule 0, namlular ileri, yükseliş 0. Parçalar: base (gövde, yürüyüş, donanım), yaw (kule dökümü, kapaklar, yedek
# palet, antenler), pitch (alt çiftin kalkan silindirleri ve kılıfları), recoil (alt çiftin namluları; geri tepme yok), lp0
# (üst çift: kendi muylusunda aynı açıyla döner, g.parallel).
import math
import os
import sys
import numpy as np
import bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bofors2x import *          # noqa: F401,F403  kit + ortak parçalar (pah sınırlı box/cyl/prism/plate)
import _bofors2x as Bx           # noqa: E402
import toplar_kit as K           # noqa: E402
import _grizzly as G             # noqa: E402
from _grizzly import Cast, catmull, hoop, sd_poly, s_and, s_or, s_max, peri, rad, nut, nut_ring, rv, cast_text, box, boxr, prism, plate, cyl, cylp, hexa   # noqa: E402
from mathutils import Vector, Matrix   # noqa: E402

# ---------------------------------------------------------------- modül sabitleri (toplar.py okur)
BOYA = 0x564F32        # S.C.C. 15 Olive Drab (A.C.I. 533, 12 Nisan 1944): Kanada ve İngiliz araçlarının temel rengi; sıcak, koyu zeytin
PRIMER = 0x74412F      # kırmızı oksit astar (Kanada yapımı araçlarda; ton tahmin)
RUST = 0x6B3B1F
DUST = 0x7C6E52        # kuru toz (sıcak gri-kahve)
MUD = 0x4E4032         # yaş çamur
WEAR = 0.75            # tek renk boya, hafif toz (kullanıcının resimleri)
BEVEL = 0.008
SOOT = 0.02            # namlu isi paint'te, dört ağızda da
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (27000, 4800)

GX1, GX2 = 0.395, 0.637             # alt (iç) ve üst (dış) çiftin namlu eksenleri |x|
T1 = (0.0, 2.100, 0.485)            # alt çiftin muylusu (pitch)
T2 = (0.0, 2.386, 0.290)            # üst çiftin muylusu (lp0)
PITCH = T1
ZMZ = 1.170                         # namlu ağzı (muyluya göre)
TIP = (GX1, 0.0, ZMZ)
_DY, _DZ = T2[1] - T1[1], T2[2] - T1[2]
# Namlu ağızları PITCH'e göre, dinlenmede. muzzle2 ve muzzle3 üst çiftte (lp0, eksen T2): oyunda lp0 düğümüne bağlanır
TIPS = [(GX1, 0.0, ZMZ), (-GX1, 0.0, ZMZ), (GX2, _DY, _DZ + ZMZ), (-GX2, _DY, _DZ + ZMZ)]
ELEV = (-5.0, 77.5)                 # ölçülen −4°52′ … +77°34′ (Temmuz 1944 kule tanıtımı; nominal +80)
RECOIL = (0.0, 0.0)                 # Polsten: API blowback, namlu geri tepmez

D = 0x2A2C2E                        # namlu çeliği
RDR = 0.183                         # kalkan silindiri
RSL = 0.195                         # yuva
W1, W2 = 0.086, 0.121               # silindirin ana bandı, yan bandın dışı
SLW = 0.084                         # kılıfın yarı eni
YRING = 1.976                       # kule tabanı
XSK_, YF_ = G.XSK, G.YF             # eteğin dış yüzü, çamurluk kotu (paint)

# ================================================================ KULE DÖKÜMÜ
_EGG = [(-1.150, 0.0), (-1.140, 0.140), (-1.100, 0.375), (-1.030, 0.550), (-0.920, 0.712), (-0.760, 0.862), (-0.560, 0.968), (-0.300, 1.030),
        (-0.050, 1.045), (0.150, 1.022), (0.300, 0.962), (0.420, 0.872), (0.520, 0.745), (0.600, 0.585), (0.650, 0.400), (0.664, 0.200), (0.666, 0.0)]


def _egg():
    P = [(p.x, p.y) for p in catmull([Vector((w, z, 0)) for (z, w) in _EGG], 3)]
    return P + [(-a, b) for (a, b) in P[::-1][1:-1]]


_EGGP = _egg()
_INY = [1.970, 2.150, 2.350, 2.500, 2.600, 2.660, 2.700, 2.730]
_IND = [0.000, 0.012, 0.045, 0.100, 0.158, 0.208, 0.262, 0.350]
# yan görünüş (z, y): arka duvar, çatı, ön (yuvaların arkasında kalan gövde)
_SIDE = [(-1.146, 1.90), (-1.146, 2.180), (-1.140, 2.300), (-1.126, 2.400), (-1.092, 2.486), (-1.046, 2.550), (-0.941, 2.610), (-0.817, 2.650),
         (-0.694, 2.682), (-0.570, 2.700), (-0.320, 2.718), (-0.080, 2.721), (0.050, 2.700), (0.170, 2.650), (0.290, 2.588), (0.395, 2.500),
         (0.455, 2.380), (0.480, 2.300), (0.600, 2.200), (0.650, 2.100), (0.664, 1.970), (0.664, 1.90)]
_HUMP = [(0.05, 1.90), (0.05, 2.690), (0.170, 2.652), (0.290, 2.590), (0.520, 2.400), (0.660, 2.325), (0.800, 2.258), (0.870, 2.190), (0.910, 2.110),
         (0.928, 1.990), (0.928, 1.90)]


# üst yuva omuzları ve alt yanaklar, üstten (|x|, z)
_UPL = [(0.300, -0.30), (0.300, 0.330), (0.315, 0.400), (0.350, 0.450), (0.400, 0.480), (0.455, 0.490), (0.740, 0.490), (0.800, 0.476), (0.862, 0.440), (0.912, 0.380),
        (0.950, 0.295), (0.974, 0.180), (0.984, 0.040), (0.980, -0.30)]
_LPL = [(-0.50, -0.30), (-0.50, 0.685), (0.560, 0.685), (0.650, 0.668), (0.740, 0.622), (0.822, 0.550), (0.895, 0.450), (0.952, 0.320), (0.988, 0.180),
        (1.004, 0.030), (1.000, -0.30)]


def turret_f(x, y, z):
    ax = np.abs(x)
    ins = np.interp(y, _INY, _IND) * (1 - 0.65 * G.smooth(-z, 0.70, 1.08))
    d = s_and(sd_poly(x, z, _EGGP) + ins, sd_poly(z, y, _SIDE), 0.055)
    # üst silindir yuvaları: önü muylu eksenli çeyrek silindir, dış köşesi yana döner, iç ucu çıkıntıya karışır
    u = s_and(sd_poly(ax, z, _UPL), y - (T2[1] + 0.200), 0.200)
    d = s_or(d, s_and(u, (T2[1] - 0.150) - y, 0.090), 0.055)
    # alt yanaklar: üst kenarı 0,20 yarıçaplı, köşede yana döner
    d = s_or(d, s_and(sd_poly(ax, z, _LPL), y - (T1[1] + 0.200), 0.195), 0.050)
    # ortadaki çıkıntı (nişancı kapağının önü)
    w = np.interp(y, [1.97, 2.25, 2.42, 2.60], [0.312, 0.285, 0.240, 0.205])
    d = s_or(d, s_and(sd_poly(z, y, _HUMP), ax - w, 0.070), 0.100)
    # arka taşmanın altı: taban silindirine çekilir
    yb = np.interp(z, [-1.16, -1.10, -1.00, -0.70, -0.62, -0.54, -0.46, -0.36], [2.150, 2.112, 2.100, 2.110, 2.095, 2.045, 1.990, 1.900])
    d = s_max(d, yb - y, 0.040)
    ring = np.maximum(np.maximum(np.hypot(x, z) - 0.925, y - 2.30), z + 0.30)
    return np.maximum(s_or(d, ring, 0.018), YRING - y)


def _slot(xg, T, a, b, upper):
    """Silah yuvası kesicisi: muylu çevresinde silindir oyuk ve öne açılan kama (x a..b)."""
    ty, tz = T[1], T[2]
    top, low = (108.0, -28.0) if upper else (95.0, -33.0)
    P = []
    for k in range(25):
        t = rad(top + (360.0 + low - top) * k / 24)
        P.append((tz + RSL * math.cos(t), ty + RSL * math.sin(t)))
    P.append((tz + 0.75 * math.cos(rad(low)), ty + 0.75 * math.sin(rad(low))))
    P.append((tz + 0.95, ty + 0.30))
    if upper:
        P += [(tz + 0.60, ty + 0.75), (tz + 0.62 * math.cos(rad(top)), ty + 0.62 * math.sin(rad(top)))]
    else:
        P += [(tz + 0.60, ty + 0.75), (tz + 0.033, ty + 0.75), (tz + 0.017, ty + 0.40), (tz - 0.002, ty + 0.300), (tz - 0.016, ty + 0.205)]
    bm = bmesh.new()
    A = [bm.verts.new((xg + a, y, z)) for (z, y) in P]
    B = [bm.verts.new((xg + b, y, z)) for (z, y) in P]
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], B[i], B[j], A[j]))
    return bm


SLOTS = [(GX2, T2, -0.094, 0.129, True), (-GX2, T2, -0.094, 0.129, True), (GX1, T1, -0.094, 0.129, False), (-GX1, T1, -0.094, 0.094, False)]
_T = {}


def turret_cast():
    if 't' not in _T:
        # Yuvaların silindir arkasındaki içbükey duvarı kalır: cep kapalı olmazsa oyunda (arka yüzler çizilmez) aralıktan gök görünür
        def kill(c, n):
            return c.y < YRING + 0.004 and n.y < -0.7
        _T['t'] = Cast(turret_f, (-1.14, 1.90, -1.24), (1.14, 2.80, 1.02), 0.0215, 9600, cutters=[_slot(*s) for s in SLOTS], kill=kill, name='kule')
        # kapak levhalarının altı kesilir (Cast.kes)
        for P in (rh_poly(1), rh_poly(-1), GH_POLY):
            cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            _T['t'].kes(_disbukey([(cx + (a - cx) * 0.91, cz + (b - cz) * 0.91) for (a, b) in P]))
    return _T['t']


def _disbukey(P):
    """Dışbükey örtü (x, z)."""
    P = sorted(set(P))

    def yari(Q):
        R = []
        for p in Q:
            while len(R) > 1 and (R[-1][0] - R[-2][0]) * (p[1] - R[-2][1]) - (R[-1][1] - R[-2][1]) * (p[0] - R[-2][0]) <= 1e-9:
                R.pop()
            R.append(p)
        return R[:-1]
    return yari(P) + yari(P[::-1])


# Nişancı kapağının ve çatı kapaklarının çevresi, üstten (x, z)
GH_POLY = [(-0.120, 0.284), (0.120, 0.284), (0.124, 0.235), (0.150, 0.195), (0.172, 0.160), (0.174, 0.080), (0.174, -0.075), (0.160, -0.108), (0.130, -0.122),
           (-0.130, -0.122), (-0.160, -0.108), (-0.174, -0.075), (-0.174, 0.080), (-0.172, 0.160), (-0.150, 0.195), (-0.124, 0.235)]


def rh_poly(s):
    """0,226 yarıçaplı, dış yanı düz kesik yuvarlak kapak."""
    cx, cz = s * 0.235, -0.460
    P = []
    for k in range(28):
        a = 2 * math.pi * k / 28
        x, z = 0.226 * math.cos(a), 0.226 * math.sin(a)
        P.append((cx + s * min(x, 0.150), cz + z))
    Q = [P[0]]
    for p in P[1:]:
        if abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 0.012:
            Q.append(p)
    # düz kenardaki fazla noktalar atılır
    P = [p for i, p in enumerate(Q) if not (abs(p[0] - (cx + s * 0.150)) < 1e-6 and abs(Q[i - 1][0] - p[0]) < 1e-6 and abs(Q[(i + 1) % len(Q)][0] - p[0]) < 1e-6)]
    return P[::-1] if s < 0 else P


def patch(g, C, poly, lift, col=None, cls=PAINT, rings=(0.72, 0.40), edge=0.004, lvl=None, down=0.010):
    """Dökümün üstüne oturan ince levha: poly (x, z) üstten bakışta; kenarı pahlı, yüzü dökümü izler."""
    n = len(poly)
    cx, cz = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
    bm = bmesh.new()

    def ring(k, h):
        out = []
        for (px, pz) in poly:
            p, m = C.top(cx + (px - cx) * k, cz + (pz - cz) * k)
            out.append(bm.verts.new(p + m * h))
        return out

    ext = max(math.hypot(p[0] - cx, p[1] - cz) for p in poly)
    R = [ring(1.0, -down), ring(1.0, lift - edge), ring(1.0 - edge / ext, lift)] + [ring(k, lift) for k in rings]
    p, m = C.top(cx, cz)
    c = bm.verts.new(p + m * lift)
    for A, B in zip(R[:-1], R[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))
    for i in range(n):
        bm.faces.new((R[-1][i], R[-1][(i + 1) % n], c))
    bm.normal_update()
    if c.normal.y < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g.put(bm, col, cls, None, lvl=lvl)


def outline(g, C, poly, r, lift=0.001, k=1.0, lvl=1, col=None):
    """Dökümün üstünde kapalı kabarık kenar (poly (x, z))."""
    n = len(poly)
    cx, cz = sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n
    pts = []
    for (px, pz) in poly + poly[:1]:
        p, m = C.top(cx + (px - cx) * k, cz + (pz - cz) * k)
        pts.append(p + m * lift)
    tube(g, pts, r, col, PAINT, n=5, caps=False, lvl=lvl)


# ================================================================ KULE DONANIMI
def gunner_hatch(g, C):
    """Nişancı kapağı (çıkıntının üstünde, öne açılır): menteşeye doğru daralan levha, ön kenarda kalın menteşe, periskop kutusu;
    çıkıntının önünde açık kapağı tutan mandal ve kaldırma halkası."""
    P = GH_POLY
    patch(g, C, P, 0.0075)
    outline(g, C, P, 0.0055, 0.0, 1.055, lvl=1)
    # menteşe
    p, n = C.top(0.0, 0.312)
    c = p + Vector((0, 0.010, 0.006))
    cyl(g, tuple(c), 0.0245, 0.330, 'x', None, PAINT, n=16, bev=0.003)
    with g.lvl(1):
        for (x, w) in ((-0.118, 0.034), (0.062, 0.030), (0.118, 0.034)):
            cyl(g, tuple(c + Vector((x, 0, 0))), 0.0290, w, 'x', None, PAINT, n=16, bev=0.0)
        for s in (1, -1):
            box(g, tuple(c + Vector((s * 0.118, -0.020, 0.012))), (0.040, 0.040, 0.050), bev=0.006)
            cyl(g, tuple(c + Vector((s * 0.168, 0, 0))), 0.012, 0.010, 'x', STEEL_C, STEEL, n=8, lvl=2)
    # periskop / nişangâh penceresi: çerçeveli kutu, önü camlı
    p, n = C.top(0.0, 0.055)
    M = basis(p + n * 0.006, (n + Vector((0, 0.4, 0))).normalized(), (0, 0, 1))
    with g.at(M):
        w, h, d = 0.128, 0.090, 0.100
        y0, y1 = -d / 2, d / 2
        hexa(Drop(g, (0, 0, -1)), [(-w / 2, y0, -0.01), (w / 2, y0, -0.01), (w / 2, y1, -0.01), (-w / 2, y1, -0.01),
                                   (-w / 2 + 0.002, y0 + 0.006, h), (w / 2 - 0.002, y0 + 0.006, h), (w / 2 - 0.002, y1 - 0.012, h), (-w / 2 + 0.002, y1 - 0.012, h)], bev=0.003)
        ny = Vector((0, h + 0.01, 0.012)).normalized()
        f = lambda u, v, t: Vector((u, y1 - 0.012 * (v + 0.01) / (h + 0.01), v)) + ny * t      # noqa: E731
        with g.lvl(1):
            # çerçeve
            for (u0, u1, v0, v1) in ((-0.054, 0.054, 0.008, 0.020), (-0.054, 0.054, 0.070, 0.082), (-0.054, -0.042, 0.020, 0.070), (0.042, 0.054, 0.020, 0.070)):
                hexa(g, [f(u0, v0, -0.002), f(u1, v0, -0.002), f(u1, v1, -0.002), f(u0, v1, -0.002), f(u0, v0, 0.009), f(u1, v0, 0.009), f(u1, v1, 0.009), f(u0, v1, 0.009)])
        quad(g, [f(-0.043, 0.019, 0.0015), f(0.043, 0.019, 0.0015), f(0.043, 0.071, 0.0015), f(-0.043, 0.071, 0.0015)], tuple(ny), G.GLW, GLASS)
        with g.lvl(1):
            box(g, (0, y1 + 0.010, 0.006), (0.104, 0.030, 0.012), bev=0.003)
        with g.lvl(2):
            for (u, v) in ((-0.080, -0.030), (0.080, -0.030), (-0.080, 0.030), (0.080, 0.030)):
                nut(g, (u, v, 0.004), (0, 0, 1), 0.014, h=0.006)
    # kapak kolu yuvası
    with g.lvl(2):
        p, n = C.top(0.120, -0.075)
        nut(g, tuple(p + n * 0.006), tuple(n), 0.022, h=0.008, n=10)
    # kapağı tutan mandal: ayak levhası ve yatık kapsül
    p, n = C.top(0.0, 0.585)
    with g.at(basis(p, n, (0, 0, 1))):
        prism(Drop(g, (0, 0, -1)), rrect(-0.070, -0.042, 0.070, 0.042, 0.008, 2), -0.012, 0.009, 'xy')
    with g.at(basis(p, n, (0, 0, 1))), g.lvl(1):
        lathe(g, (0, 0.004, 0.026), 'y', [(0.0, -0.042), (0.011, -0.040), (0.0165, -0.032), (0.0165, 0.030), (0.011, 0.040), (0.0, 0.043)], None, PAINT, n=12)
        box(g, (0, 0.002, 0.012), (0.016, 0.050, 0.020), bev=0.0)
    # çıkıntının önündeki kaldırma halkası (dik)
    a, _ = C.front(0.0, 2.195)
    b, _ = C.front(0.0, 2.040)
    hoop(g, a, b, (0, 0.05, 1), 0.070, 0.0150, m=8, steps=8)
    with g.lvl(1):
        for y in (2.195, 2.040):
            q, m = C.front(0.0, y)
            lathe(g, tuple(q), tuple(m), [(0.032, -0.006), (0.025, 0.007), (0.016, 0.020)], None, PAINT, n=14)


def roof_hatch(g, C, s):
    """Komutan / doldurucu kapağı: dışı düz yuvarlak kapak, ortasında döner periskop bileziği, dış yanda burulma yayı kovanı."""
    cx, cz = s * 0.235, -0.460
    P = rh_poly(s)
    patch(g, C, P, 0.013, edge=0.006)
    outline(g, C, P, 0.0065, 0.0, 1.050, lvl=1)
    # periskop bileziği
    p, n = C.top(cx, cz + 0.040)
    n = (n + Vector((0, 1.2, 0))).normalized()
    M = basis(p + n * 0.012, n, (0, 0, 1))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.130, -0.012), (0.128, 0.044), (0.124, 0.049), (0.116, 0.049), (0.112, 0.044), (0.112, 0.016), (0.0, 0.016)], None, PAINT, n=28)
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.140, -0.006), (0.140, 0.006), (0.129, 0.010)], None, PAINT, n=28)
    peri(g, M @ Tr(0, 0.030, 0.006), w=0.150, d=0.078, h=0.086, base=False)
    with g.at(M), g.lvl(2):
        cyl(g, (0.0, -0.050, 0.022), 0.014, 0.014, 'z', STEEL_C, STEEL, n=10)
        tube(g, [(-0.055, -0.040, 0.016), (-0.055, -0.062, 0.030), (0.055, -0.062, 0.030), (0.055, -0.040, 0.016)], 0.004, STEEL_C, STEEL, n=6)
    # burulma yayı kovanı: üç bilezik, uçlarda ayak
    xs = s * 0.432
    a, na = C.top(xs, -0.225)
    b, nb = C.top(xs, -0.700)
    m, nm = C.top(xs, -0.460)
    lift = max(0.030, 0.030 + (m - (a + b) / 2).y)
    A, B = a + na * lift, b + nb * lift
    u = (B - A).normalized()
    cylp(g, A, B, 0.0255, None, PAINT, n=14, bev=0.003)
    with g.lvl(1):
        for t in (0.02, 0.20, 0.78, 0.97):
            q = A.lerp(B, t)
            cylp(g, q - u * 0.012, q + u * 0.012, 0.0300, None, PAINT, n=14)
        for t in (0.085, 0.90):
            q = A.lerp(B, t)
            box(g, tuple(q - na * 0.022), (0.046, 0.040, 0.052), bev=0.006)
        # kapağa giden iki kol
        for t in (0.12, 0.86):
            q = A.lerp(B, t)
            r_, nr = C.top(s * 0.345, q.z)
            hexa(g, [q + Vector((0, -0.012, -0.018)), q + Vector((0, -0.012, 0.018)), q + Vector((0, 0.012, 0.018)), q + Vector((0, 0.012, -0.018)),
                     r_ + nr * 0.008 + Vector((0, 0, -0.020)), r_ + nr * 0.008 + Vector((0, 0, 0.020)), r_ + nr * 0.024 + Vector((0, 0, 0.020)), r_ + nr * 0.024 + Vector((0, 0, -0.020))])
        # kapağı açık tutan durdurucu
        q, nq = C.top(s * 0.512, -0.275)
        with g.at(basis(q, nq, (0, 0, 1))):
            hexa(g, [(-0.013, -0.040, -0.01), (0.013, -0.040, -0.01), (0.013, 0.040, -0.01), (-0.013, 0.040, -0.01),
                     (-0.011, -0.034, 0.040), (0.011, -0.034, 0.040), (0.011, 0.026, 0.040), (-0.011, 0.026, 0.040)], bev=0.004)
    with g.lvl(2):
        for q in (A - u * 0.004, B + u * 0.004):
            nut(g, tuple(q), tuple(u if (q - B).length < 0.1 else -u), 0.026, h=0.010)


def rear_fittings(g, C):
    """Arkada iki kaldırma kolu, iki anten ayağı, döküm markası."""
    for s in (1, -1):
        a, na = C.near((s * 0.700, 2.640, -0.700))
        b, nb = C.near((s * 0.815, 2.470, -0.770))
        n = (na + nb).normalized()
        hoop(g, a, b, n, 0.082, 0.0150, m=8, steps=8)
        with g.lvl(1):
            for (q, m) in ((a, na), (b, nb)):
                lathe(g, tuple(q), tuple(m), [(0.036, -0.008), (0.030, 0.008), (0.018, 0.024)], None, PAINT, n=14)
    # solda 19 numaralı telsizin ana anteni: kabarık tabla, lastik koni, çubuk
    p, n = C.top(0.365, -0.940)
    n = (n * 0.35 + Vector((0, 0.65, 0))).normalized()
    M = basis(p, n, (0, 0, 1))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.128, -0.050), (0.112, 0.004), (0.090, 0.020), (0.074, 0.040), (0.070, 0.052), (0.062, 0.056), (0.054, 0.052)], None, PAINT, n=24)
        lathe(g, (0, 0, 0), 'z', [(0.0545, 0.040), (0.050, 0.060), (0.034, 0.082), (0.018, 0.112), (0.010, 0.140), (0.0, 0.142)], 0x1C1C1A, RUBBER, n=16)
    q = M @ Vector((0, 0, 0.13))
    cylp(g, q, q + Vector((0.012, 0.62, -0.030)), 0.0046, 0x2A2C28, STEEL, n=6, r2=0.0040)
    cylp(g, q + Vector((0.012, 0.62, -0.030)), q + Vector((0.034, 1.22, -0.075)), 0.0040, 0x2A2C28, STEEL, n=6, r2=0.0026)
    with g.lvl(2):
        cylp(g, q + Vector((0.012, 0.605, -0.029)), q + Vector((0.0125, 0.640, -0.031)), 0.0068, STEEL_C, STEEL, n=6)
        with g.at(M):
            nut_ring(g, (0, 0, 0.012), (0, 0, 1), 0.100, 6, 0.016)
    # sağda ikinci (B) anten: dört köşe ayak, tel halkalı tutucu, kısa çubuk
    p, n = C.top(-0.400, -0.985)
    n = (n * 0.55 + Vector((0, 0.45, 0))).normalized()
    M = basis(p, n, (0, 0, 1))
    with g.at(M):
        prism(Drop(g, (0, 0, -1)), rrect(-0.042, -0.055, 0.042, 0.055, 0.006, 2), -0.045, 0.012, 'xy', bev=0.004)
        lathe(g, (0, 0.010, 0), 'z', [(0.026, 0.010), (0.026, 0.040), (0.016, 0.052), (0.011, 0.095), (0.0, 0.097)], 0x24241F, RUBBER, n=12)
        with g.lvl(1):
            for a in (0.4, 1.97, 3.54, 5.11):
                tube(g, [(0.028 * math.cos(a), 0.010 + 0.028 * math.sin(a), 0.014), (0.044 * math.cos(a), 0.010 + 0.044 * math.sin(a), 0.110)], 0.0035, None, PAINT, n=5)
            pts = [(0.046 * math.cos(2 * math.pi * k / 16), 0.010 + 0.046 * math.sin(2 * math.pi * k / 16), 0.112) for k in range(17)]
            tube(g, pts, 0.0036, None, PAINT, n=5, caps=False)
        with g.lvl(2):
            for (u, v) in ((-0.032, -0.044), (0.032, -0.044), (-0.032, 0.044), (0.032, 0.044)):
                nut(g, (u, v, 0.016), (0, 0, 1), 0.012, h=0.006)
    q = M @ Vector((0, 0.010, 0.090))
    cylp(g, q, q + Vector((-0.004, 0.50, -0.020)), 0.0040, 0x2A2C28, STEEL, n=6, r2=0.0028)
    # döküm markası: sekizgen içinde D (Dominion Foundries), üstünde kalıp numarası 80
    p, n = C.back(0.0, 2.290)
    with g.lvl(2):
        with g.at(basis(p, n, (0, 1, 0))):
            R0 = 0.052
            O = [(R0 * math.cos(rad(22.5 + 45 * k)), R0 * math.sin(rad(22.5 + 45 * k))) for k in range(8)]
            I = [(a * 0.86, b * 0.86) for (a, b) in O]
            plate(Drop(g, (0, 0, -1)), O, [I[::-1]], -0.006, 0.0045, 'xy')
    cast_text(g, lambda u, v: C.back(-u, 2.290 + v), 'D', 0.050, 0.0040)
    cast_text(g, lambda u, v: C.back(-u, 2.385 + v), '80', 0.042, 0.0036)


def spare_links(g, C, s):
    """Yanlarda yedek CDP pabuçları: iki köşebent, genişliği dik üç pabuç (kılavuz dişleri dışta), yedi kare sıkma levhası."""
    Pa, Pb = C.side(s, 2.325, -0.340)[0], C.side(s, 2.325, 0.270)[0]
    Pu, Pl = C.side(s, 2.520, -0.040)[0], C.side(s, 2.130, -0.040)[0]
    n = (Pb - Pa).cross(Pu - Pl).normalized()
    if n.x * s < 0:
        n = -n
    # düzlem: rafın altındaki bütün yüzün dışında
    zs, ys = (-0.34, -0.19, -0.04, 0.11, 0.26), (2.14, 2.24, 2.33, 2.42, 2.51)
    far = max((C.side(s, yy, zz)[0] - Pa).dot(n) for yy in ys for zz in zs)
    p = C.side(s, 2.325, -0.040)[0]
    p = p + n * (far - (p - Pa).dot(n))
    M = basis(p, n, (0, 1, 0))           # yerel x: solda −z, sağda +z
    k = -s                               # oyun +z yönü yerelde
    with g.at(M):
        # iki köşebent: duvara kaynaklı yatay kanat, dışta dik kanat; aralarında iki dik lama
        for dn in (1, -1):
            yo = dn * 0.243
            y0, y1 = sorted((yo, yo - dn * 0.009))
            boxr(G.Ayrik(g), -0.338, 0.338, y0, y1, -0.135, 0.016, bev=0.0)
            y0, y1 = sorted((yo - dn * 0.002, yo - dn * 0.076))
            boxr(G.Ayrik(g), -0.338, 0.338, y0, y1, 0.007, 0.016, bev=0.0)
        with g.lvl(1):
            for u in (-0.312, 0.105, 0.306):
                boxr(g, k * u - 0.022, k * u + 0.022, -0.170, 0.170, 0.004, 0.012, bev=0.0)
        for i, zz in enumerate((-0.215, -0.005, 0.190)):
            # pabuç: genişliği dik (yerel y), adımı x'te, tekerlek yüzü dışa
            R = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
            with g.at(Tr(k * zz, 0.0, 0.044) @ R):
                spare_shoe_cdp(g, 1 if i % 2 else -1)
        # sıkma levhaları ve cıvatalar
        for (zz, yy) in ((-0.312, 0.118), (0.092, 0.118), (-0.110, 0.0), (0.290, 0.0), (-0.312, -0.118), (0.092, -0.118)):
            with g.lvl(1):
                box(g, (k * zz, yy, 0.074), (0.098, 0.098, 0.012), bev=0.003)
                cyl(g, (k * zz, yy, 0.040), 0.010, 0.060, 'z', STEEL_C, STEEL, n=8)
            nut(g, (k * zz, yy, 0.080), (0, 0, 1), 0.026, h=0.016, lvl=1)


def spare_shoe_cdp(g, side):
    """Yedek pabuç (cdp_shoe çerçevesi): düzey 0 gövde levhası ve G.cdp_shoe ayrıntısı."""
    L = G.PITCH_T
    c, k = TRACK_C, TRACK_K
    box(G.Ayrik(g), (0, 0, -0.002), (0.366, L * 0.80, 0.028), c, k, bev=0.0)
    G.cdp_shoe(g, L, side)
    with g.lvl(1):
        # tırnağın tabanı (zincirde komşu pabuç örter, burada açıkta)
        quad(g, [(-0.186, L * 0.39, 0.006), (0.186, L * 0.39, 0.006), (0.186, L / 2 + 0.032, 0.006), (-0.186, L / 2 + 0.032, 0.006)], (0, 0, -1), c, k)
        # öbür kenardaki pim gözleri (zincirdeki komşusu yok)
        for x in (-0.150, 0.0, 0.150):
            K.cylp(g, (x - 0.028, -L / 2, 0.010), (x + 0.028, -L / 2, 0.010), 0.021, c, k, n=8)


def turret(g):
    C = turret_cast()
    C.put(g)
    # taban flanşı: önde yanakların altından çıkan yuvarlak kenar
    lathe(g, (0, 0, 0), 'y', [(0.84, YRING), (0.928, YRING), (0.932, YRING + 0.005), (0.932, YRING + 0.012), (0.927, YRING + 0.017), (0.84, YRING + 0.017)], None, PAINT, n=56, closed=False)
    gunner_hatch(g, C)
    for s in (1, -1):
        roof_hatch(g, C, s)
        spare_links(g, C, s)
        # taban flanşındaki kaldırma halkaları (alt topların dışında)
        x = s * 0.512
        hoop(g, (x, YRING + 0.016, 0.672), (x, YRING + 0.016, 0.768), (0, 1, 0), 0.098, 0.0145, m=8, steps=8)
        with g.lvl(1):
            for z in (0.672, 0.768):
                lathe(g, (x, YRING + 0.016, z), 'y', [(0.026, -0.002), (0.021, 0.008), (0.015, 0.018)], None, PAINT, n=10)
    rear_fittings(g, C)


# ================================================================ TOPLAR
def _outline(dx, dz):
    """Kılıfın üstten çevresi (x, z): arkası silindirin içinde, önü yuvarlak köşeli."""
    W, z1, rc = SLW - dx, 0.640 - dz, max(0.006, 0.040 - dx)
    P = [(-W, 0.120), (-W, 0.300), (-W, z1 - rc)]
    for k in range(1, 4):
        a = math.pi / 2 * k / 3
        P.append((-W + rc - rc * math.cos(a), z1 - rc + rc * math.sin(a)))
    Q = [(-x, z) for (x, z) in P[::-1]]
    return P + [(-0.030, z1), (0.0, z1), (0.030, z1)] + Q


def sleeve(g):
    """Kalkanın namlu kılıfı: üstü açık tekne, ön alt köşesi yuvarlak, ön duvarında namlu yarığı."""
    rows = []
    n = len(_outline(0, 0))
    lab = list(range(n))
    mid = n // 2

    def yy(i, y, x):
        t = 1.0 if abs(i - mid) <= 1 else (0.45 if abs(i - mid) == 2 else 0.0)
        return min(y, 0.045 - t * 0.066) if y > -0.04 else y

    for (y, dx, dz) in ((-0.070, 0.024, 0.085), (-0.067, 0.008, 0.062), (-0.056, 0.002, 0.034), (-0.034, 0.0, 0.010), (-0.012, 0.0, 0.0), (0.0415, 0.0, 0.0), (0.045, 0.003, 0.003),
                        (0.045, 0.010, 0.010), (0.041, 0.013, 0.013), (-0.030, 0.013, 0.018), (-0.050, 0.018, 0.050), (-0.058, 0.034, 0.090)):
        O = _outline(dx, dz)
        rows.append([Vector((x, yy(i, y, x), z)) for i, (x, z) in zip(lab, O)])
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rows]
    for A, B in zip(V[:-1], V[1:]):
        for i in range(n - 1):
            bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bm.faces.new(V[0][::-1])
    bm.faces.new(V[-1])
    bm.normal_update()
    # yön: dış kabuk dışa, iç yüz içe bakar; alt yüz aşağı
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    low = min(bm.faces, key=lambda f: f.calc_center_median().y)
    if low.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g.put(bm)
    # yanlarda cıvata başları
    with g.lvl(2):
        for s in (1, -1):
            for z in (0.245, 0.470):
                nut(g, (s * SLW, -0.012, z), (s, 0, 0), 0.016, h=0.007, n=8)


def drum(g, band):
    """Silindir kalkan: ana bant, bir yanda dar yan bant (band: +1 solda, 0 yok)."""
    lathe(g, (0, 0, 0), 'x', [(0.150, -W1), (RDR - 0.004, -W1), (RDR, -W1 + 0.004), (RDR, W1 - 0.004), (RDR - 0.004, W1), (0.150, W1)], None, PAINT, n=46)
    if band:
        lathe(g, (0, 0, 0), 'x', [(0.150, W1 + 0.003), (0.168, W1 + 0.003), (0.171, W1 + 0.006), (0.171, W2 - 0.003), (0.168, W2), (0.150, W2)], None, PAINT, n=40)


def polsten(g):
    """20 mm Polsten namlusu: kılıfın içinde yarıklı yay gömleği, arka bilezik, koni; ucu hafif geniş namlu, açık ağız."""
    lathe(g, (0, 0, 0), 'z', [(0.041, 0.150), (0.041, 0.235), (0.050, 0.238), (0.050, 0.262), (0.046, 0.266), (0.046, 0.560), (0.050, 0.563), (0.050, 0.590), (0.046, 0.602),
                              (0.030, 0.655), (0.0245, 0.664)], D, STEEL, n=20)
    lathe(g, (0, 0, 0), 'z', [(0.0245, 0.655), (0.0235, 0.80), (0.0205, 1.04), (0.0196, 1.120), (0.0222, 1.134), (0.0238, 1.142), (0.0238, 1.164), (0.0222, 1.170),
                              (0.0112, 1.170), (0.0100, 1.10), (0.0, 1.10)], D, STEEL, n=16)
    with g.lvl(2):
        # gömleğin yarıkları: boyuna dört sıra
        for a in (90, 38, 142, -14, 194):
            ca, sa = math.cos(rad(a)), math.sin(rad(a))
            for z in (0.318, 0.388, 0.458, 0.528):
                L, w, r = 0.025, 0.0085, 0.0466
                P = []
                for (u, v) in ((-w, -L * 0.7), (-w * 0.6, -L), (w * 0.6, -L), (w, -L * 0.7), (w, L * 0.7), (w * 0.6, L), (-w * 0.6, L), (-w, L * 0.7)):
                    P.append((r * ca - u * sa, r * sa + u * ca, z + v))
                quad(g, P, (ca, sa, 0), 0x0B0B0A, BLACK)


def gun_pair(g, gx, T, part_mount, part_barrel, bands):
    """T: parçanın eksenine göre muylu (pitch ve recoil'de eksen zaten muylu: 0, 0, 0; lp0'da mutlak)."""
    for s in (1, -1):
        with g.part(part_mount), g.at(Tr(s * gx, T[1], T[2])):
            drum(g, bands[s])
            sleeve(g)
        with g.part(part_barrel), g.at(Tr(s * gx, T[1], T[2])):
            polsten(g)


# ================================================================ KUR
def ring_seat(g):
    """Bileziğin oturma halkası: gövde dökümünün çatıdan yükselen işlenmiş kenarı. Yalnız çatının alçaldığı yerde (önde ve arkada)
    çıkar; altı çatıya gömülür."""
    C = G.hull_cast()
    n, R, top = 72, 0.906, 1.958
    bm = bmesh.new()
    rows = []
    for k in range(n):
        a = 2 * math.pi * k / n
        sn, cs = math.sin(a), math.cos(a)
        h = C.ray(Vector((sn * R, 2.3, cs * R)), Vector((0, -1, 0)))[0].y
        rows.append((h, [bm.verts.new((sn * r, y, cs * r)) for (r, y) in ((R, min(h - 0.090, top - 0.002)), (R, top), (R - 0.007, top + 0.007), (0.886, top + 0.007))]))
    for k in range(n):
        (h0, A), (h1, B) = rows[k], rows[(k + 1) % n]
        if min(h0, h1) > top - 0.004:
            continue
        for i in range(3):
            bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    bad = [f for f in bm.faces if f.normal.dot(Vector((f.calc_center_median().x, 0.6, f.calc_center_median().z))) < 0]
    bmesh.ops.reverse_faces(bm, faces=bad)
    g.put(bm, BOYA, PAINT)
    # çatının önünde, çıkıntının altında kalan dar aralığı kapatan şerit (çatı yüzünün hemen altında)
    P = [(x, C.top(x, z)[0].y - 0.003, z) for (x, z) in ((-0.27, 0.876), (0.27, 0.876), (0.27, 0.940), (-0.27, 0.940))]
    quad(g, P, (0, 1, 0), BOYA, PAINT)
    # açıklığın karanlık tabanı: silah yuvalarının ve çıkıntının yanındaki dar aralıklardan aracın altı görünmesin
    quad(g, [(0.890 * math.sin(2 * math.pi * k / 32), 1.905, 0.890 * math.cos(2 * math.pi * k / 32)) for k in range(32)], (0, 1, 0), D, STEEL)


def cull(g):
    """cull_hidden + denetim: iki yüzün düzlem uzaklığını köke göre karşılaştırdığı için, kökten uzakta tam paralel olmayan ince şeridin
    (arka lamba koruması) görünen yüzünü de atıyordu. Gerçekte örten yüzü olmayan geri konur."""
    ad = [k for k in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag') if hasattr(g, k)]
    eski = {k: list(getattr(g, k)) for k in ad}
    n = cull_hidden(g)
    kalan = {id(f) for f in g.F}
    V = np.array(g.V, float)

    def yuz(f):
        P = V[list(f)]
        a = sum((np.cross(P[t] - P[0], P[t + 1] - P[0]) for t in range(1, len(P) - 1)), np.zeros(3))
        L = max(1e-12, float(np.linalg.norm(a)))
        return P.mean(0), a / L, L / 2, float(np.abs(P - P.mean(0)).max())

    Y = [yuz(f) for f in eski['F']]
    C, N, A, R = (np.array([y[i] for y in Y]) for i in range(4))
    pa = np.array(eski['fpart'])
    geri = []
    for i, f in enumerate(eski['F']):
        if id(f) in kalan or (N[i][1] < -0.99 and C[i][1] < 0.0015):
            continue
        q = C[i] - C
        ort = (pa == pa[i]) & (A > A[i]) & (N @ N[i] < -0.9995) & (np.abs((q * N).sum(1)) < 0.0015) & (np.linalg.norm(q, axis=1) < 2.0 * R)
        if not ort.any():
            geri.append(i)
    for k in ad:
        getattr(g, k).extend(eski[k][i] for i in geri)
    return n - len(geri), len(geri)


def build(g):
    lp = g.parallel(T2)
    with g.part('base'):
        G.grizzly(g)
        ring_seat(g)
        # kule bileziği (taban ile çatı arasındaki dar karanlık aralık)
        cyl(Drop(g, (0, 1, 0), (0, -1, 0)), (0, 1.968, 0), 0.880, 0.040, 'y', D, STEEL, n=48)
    with g.part('yaw'):
        turret(g)
    gun_pair(g, GX1, (0, 0, 0), 'pitch', 'recoil', {1: 1, -1: 0})
    gun_pair(g, GX2, T2, lp, lp, {1: 1, -1: 1})
    print('GIZLI yuz atildi, geri konan', cull(g))


# ================================================================ BOYA
def _paletten(P, m):
    """Palet pikselinin pim çizgisinden dışa uzaklığı (m): en yakın pabucun yerel yüksekliği."""
    _, _, pins = G.loop_pins()
    A = np.array([(p.x, p.y) for p in pins], np.float32)
    Bq = np.roll(A, -1, axis=0)
    U = Bq - A
    LL = np.linalg.norm(U, axis=1)
    U = U / LL[:, None]
    q = np.stack([P.z[m], P.y[m]], -1).astype(np.float32)
    out = np.zeros(len(q), np.float32)
    for i in range(0, len(q), 60000):
        w = q[i:i + 60000]
        d = w[:, None, :] - A[None]
        t = np.clip((d * U[None]).sum(-1), 0, LL[None])
        r = d - t[..., None] * U[None]
        j = (r * r).sum(-1).argmin(1)
        k = np.arange(len(w))
        out[i:i + 60000] = d[k, j, 0] * U[j, 1] - d[k, j, 1] * U[j, 0]
    H = np.zeros_like(P.x)
    H[m] = out
    return H


def _halat(P, m):
    """Halat pikselinin (boy, açı) koordinatı: büküm çizgileri için."""
    A = np.array(G.CABLE, np.float32)
    U = A[1:] - A[:-1]
    LL = np.linalg.norm(U, axis=1)
    U = U / LL[:, None]
    S0 = np.concatenate([[0], np.cumsum(LL)[:-1]]).astype(np.float32)
    E1 = np.cross(U, np.array([1, 0, 0], np.float32))
    E1 /= np.linalg.norm(E1, axis=1)[:, None]
    E2 = np.cross(U, E1)
    q = np.stack([P.x[m], P.y[m], P.z[m]], -1).astype(np.float32)
    ss, th = np.zeros(len(q), np.float32), np.zeros(len(q), np.float32)
    for i in range(0, len(q), 60000):
        w = q[i:i + 60000]
        d = w[:, None, :] - A[None, :-1]
        t = np.clip((d * U[None]).sum(-1), 0, LL[None])
        r = d - t[..., None] * U[None]
        j = (r * r).sum(-1).argmin(1)
        k = np.arange(len(w))
        rr = r[k, j]
        ss[i:i + 60000] = S0[j] + t[k, j]
        th[i:i + 60000] = np.arctan2((rr * E2[j]).sum(-1), (rr * E1[j]).sum(-1))
    a, b = np.zeros_like(P.x), np.zeros_like(P.x)
    a[m], b[m] = ss, th
    return a, b


def paint(P):
    """S.C.C. 15, tek ve sıcak bir zeytin yeşili: dökümde ince pürüz (asıl kabartmada, renkte çok az), ayrıntıların dibinde ince
    toz çizgisi, alt gövdede ve bojilerde aşağıdan yukarı azalan hafif çamur tozu, eteğin alt kenarında toz, uçlarında birkaç
    çizik, dudakta pas, flanşlarda ve kapak kenarlarında küçük boya atıkları, arkada egzoz isi, dolum kapaklarında yakıt lekesi;
    ön çamurlukta ve ön yüzde kısa ince çizikler; bilezikte ve güvertenin ek yerlerinde koyu kir. Lastik ve palet koyu, tırnak
    tepeleri, kılavuz dişleri ve çeker dişlinin uçları parlak çelik. Yıldız, numara ve yazı yok:
    Skink'in fotoğraflarında (SKC 1001) yıldız görülmüyor."""
    f32 = np.float32

    def L(h):
        return np.array(P.lin_hex(h), f32)

    def band(a, lo, hi):
        return np.clip((a - lo) / (hi - lo), 0, 1)

    def put(C, m, col, a):
        """m maskesinde col rengini a örtücülüğüyle karıştırır."""
        return np.where(m[..., None], P.mix(C, col, a), C)

    x, y, z = P.x, P.y, P.z
    ax = np.abs(x)
    cov = P.cover
    base = cov & (P.pid == P.PID['base'])
    yawp = cov & (P.pid == P.PID['yaw'])
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']) | (P.pid == P.PID['lp0']))
    painted = P.cls == P.K.PAINT
    steel = P.cls == P.K.STEEL
    rub = cov & (P.cls == P.K.RUBBER)
    C = P.C
    nA = P.fbm(x * 5.3 + 1.7, y * 5.3 + 3.1, z * 5.3 + 5.3, 3)
    nB = P.fbm(x * 17 + 4.1, y * 17 + 1.9, z * 17 + 7.7, 3)
    nC = P.fbm(x * 1.3 + 9.1, y * 1.3 + 4.4, z * 1.3 + 2.2, 2)
    nD = P.fbm(x * 9.0 + 6.2, y * 9.0 + 2.8, z * 9.0 + 3.9, 3)
    nE = P.fbm(x * 38 + 2.7, y * 38 + 5.1, z * 38 + 8.3, 2)
    up = band(P.ny, 0.3, 0.8)
    side = 1 - band(np.abs(P.ny), 0.35, 0.70)
    cav1 = band(0.96 - P.AOS, 0.0, 0.30)              # ayrıntıların dibi (yakın kapalılık)
    SAND = L(0x8A7C5C)      # kuru toz
    KHAKI = L(0x6C6244)     # boyaya oturmuş toz
    DRY = L(0x6E604A)       # kurumuş açık çamur
    DRY2 = L(0x50453A)      # kurumuş koyu çamur
    WET = L(MUD)
    RST = L(RUST)
    PRM = L(PRIMER)
    WORN = L(0x6A6448)      # elle aşınmış, cilalanmış boya
    DIRT = L(0x342E20)      # koyu kir
    STEELW = L(0x8C877E)    # sürtünmeyle parlamış çelik

    # ---- bölgeler
    trk = cov & (np.abs(C - L(TRACK_C)).sum(-1) < 0.004)
    rope = base & steel & (np.abs(C - L(G.ROPE_C)).sum(-1) < 0.004)
    jcan = base & painted & (z < -2.690) & (z > -2.900) & (ax > 0.700) & (ax < 1.170) & (y > 1.284) & (y < 1.640)
    deckpl = base & painted & (ax < 0.803) & (z < -0.897) & (z > -2.294) & (y > 1.60)
    sk_ = base & painted & (ax > XSK_ - 0.012) & (y < 1.212)
    skin = sk_ & (P.nx * np.sign(x) < -0.4)           # eteğin iç yüzü (paletin attığı çamur)
    skirt = sk_ & ~skin
    fend = base & painted & (z > 2.02) & (ax > 0.775) & (y < 1.225) & ~sk_
    difc = base & painted & (z > 1.95) & (ax < 0.795) & (y < 1.330)
    hullc = base & painted & (y > 1.212) & ~deckpl & ~jcan & ~difc & ~fend
    rgear = base & ~trk & ~rub & (y < 1.10) & (ax > 0.775) & ~sk_ & ~fend & ~difc
    bog = rgear & (ax > 1.10) & (np.abs(z) < 2.2)
    lowh = base & painted & (y < 1.212) & (ax < 0.80) & ~difc
    turc = yawp & painted & ~trk
    cast = hullc | difc | turc

    # ---- ton: 1 metrelik çok hafif oynama (tek renk; leke değil)
    big = base | yawp | gun
    C = put(C, big & painted & ~trk, L(0x5E5436), 0.22 * band(nC, 0.50, 0.85))
    C = put(C, big & painted & ~trk, L(0x46442B), 0.18 * band(0.50 - nC, 0.0, 0.35))
    C = put(C, jcan, L(0x454A2A), 0.50)

    # ---- döküm pürüzü: 4–12 cm dalga, 2–3 cm pütür, seyrek küçük çukur (kabartmada); renkte yalnız ince tane ve çukurda az toz
    r1 = P.fbm(x * 8.3 + 5.5, y * 8.3 + 2.5, z * 8.3 + 1.5, 2)
    r2 = P.fbm(x * 24 + 1.1, y * 24 + 8.4, z * 24 + 3.6, 2)
    r3 = P.fbm(x * 44 + 7.1, y * 44 + 3.3, z * 44 + 6.9, 1)
    pitN = P.fbm(x * 21 + 9.9, y * 21 + 4.9, z * 21 + 2.9, 2)
    pit = band(0.34 - pitN, 0.0, 0.08)
    amp = np.where(cast, 1.0, np.where(bog | (rgear & painted), 0.45, 0.0)) * (P.AOS > 0.80)
    P.H = P.H + (amp * (0.0024 * (r1 - 0.5) + 0.0030 * (r2 - 0.5) + 0.0017 * (r3 - 0.5) - 0.0022 * pit)).astype(f32)
    C = np.where(cast[..., None], C * (1 + 0.16 * (r3 - 0.5) + 0.10 * (r2 - 0.5))[..., None], C)
    low3 = np.where(yawp, band(2.55 - y, 0.0, 0.55), band(1.75 - y, 0.0, 0.45)) * (0.4 + 0.6 * side)     # alt yarıda biraz daha çok
    C = put(C, cast, SAND, np.clip(pit * band(nA, 0.40, 0.62) * (0.08 + 0.16 * low3), 0, 0.24))

    # ---- toz örtüsü ve ayrıntıların dibinde açık toz çizgisi
    veil = big & painted & ~trk
    C = put(C, veil, KHAKI, np.clip(0.03 + 0.05 * nC + 0.05 * up, 0, 0.12))
    crev = band(cav1, 0.14, 0.60) * (0.30 + 0.75 * nB)
    C = put(C, veil & ~skirt, SAND, np.clip(crev * (0.22 + 0.16 * up) * (1 - 0.6 * band(cav1, 0.80, 1.0)) * np.where(deckpl | rgear, 0.45, 1.0), 0, 0.42))

    # ---- dikey akıntılar: çok hafif toz ve kir; pas yalnız takım kelepçelerinin ve yedek pabuçların altında
    stk = P.fbm(x * 26 + 1.3, y * 0.45 + 2.2, z * 26 + 4.1, 3)
    stk3 = P.fbm(x * 17 + 7.3, y * 0.30 + 1.2, z * 17 + 2.1, 3)
    ys = np.where(yawp, 2.12 + 0.45 * P.fbm(x * 7, y * 0 + 2.0, z * 7, 2), 1.42 + 0.50 * P.fbm(x * 7 + 3, y * 0 + 5.0, z * 7, 2))
    fallS = np.clip(1 - (ys - y) / 0.40, 0, 1) * (y < ys)
    wall = (hullc | turc) & (np.abs(P.ny) < 0.55)
    # koşucunun geniş yağmur bantları (toplar.py stk) düz sacda ve gövde yanında perde gibi duruyordu: önceden büyük ölçüde geri alınır
    rn_ = np.clip((P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3) - 0.47) / 0.22, 0, 1) * side * WEAR * 0.26
    C = np.where((skirt | hullc | turc | difc | fend)[..., None], C / (1 - 0.70 * rn_)[..., None], C)
    C = put(C, wall, SAND, 0.07 * band(stk3, 0.56, 0.72) * np.clip(0.4 + fallS, 0, 1))
    C = put(C, wall, DIRT, 0.12 * band(stk, 0.58, 0.70) * fallS)

    def drip(C, m, u, u0, w, y0, ln, a, col=RST):
        sh = np.clip(1 - np.abs(u - u0) / (w * (0.6 + 0.9 * nE)), 0, 1)
        fl = np.clip(1 - (y0 - y) / (ln * (0.6 + 0.8 * nB)), 0, 1) * (y < y0)
        return put(C, m, col, np.clip(a * sh * fl ** 0.8, 0, 0.6))
    for s in (1, -1):
        wl = turc & (x * s > 0.70) & (P.nx * s > 0.35)
        for k, zz in enumerate((-0.335, -0.215, -0.110, -0.005, 0.092, 0.190, 0.290)):
            C = drip(C, wl, z, zz, 0.018, 2.105, 0.06 + 0.02 * (k % 3), 0.34)
    wr = hullc & (x < -1.10) & (P.nx < -0.25)
    for zz in (-1.19, -1.62, -2.21):
        C = drip(C, wr, z, zz, 0.014, 1.70, 0.13, 0.26)
    wl = hullc & (x > 1.08) & (P.nx > 0.25)
    for zz in (-1.35, -1.46, 0.62):
        C = drip(C, wl, z, zz, 0.014, 1.78, 0.14, 0.22)

    # ---- küçük boya atıkları: diferansiyel flanşının kenarı, yol kilidi levhasının kenarı, kapakların çemberi (astar ya da koyu)
    chN = P.fbm(x * 31 + 3.3, y * 31 + 7.7, z * 31 + 1.2, 2)
    chip = band(chN, 0.66, 0.71)
    prom = (difc & (ax > 0.250) & (ax < 0.315) & (z > 2.05)) | (hullc & (np.abs(x - 0.452) < 0.011) & (z > 1.6))
    C = put(C, prom, PRM * (0.85 + 0.35 * nE)[..., None], 0.60 * chip)
    rims = np.zeros_like(cov)
    for (cx, cy, cz, r0, r1_) in ((0.545, 1.94, 1.18, 0.235, 0.300), (-0.545, 1.94, 1.18, 0.235, 0.300), (0.235, 2.72, -0.46, 0.205, 0.265), (-0.235, 2.72, -0.46, 0.205, 0.265)):
        d = np.sqrt((x - cx) ** 2 + (z - cz) ** 2)
        rims |= (base | yawp) & painted & (d > r0) & (d < r1_) & (np.abs(y - cy) < 0.10)
    C = put(C, rims, L(0x3A3528), 0.55 * band(chN, 0.63, 0.68))
    C = put(C, rims, PRM * 0.95, 0.50 * band(1 - chN, 0.68, 0.72))
    spr = (hullc | difc | turc | fend | deckpl) & (P.AOS > 0.90)
    C = put(C, spr, L(0x3A3528), 0.45 * band(P.fbm(x * 33 + 3.1, y * 33 + 12.7, z * 33 + 9.2, 2), 0.775, 0.80))      # tek tük koyu nokta

    # ---- palet ve yedek pabuçlar: manganlı çelik koyu, ceplerde çamur; basma yüzünün kenarı ve kılavuz dişleri parlak
    pol = np.zeros_like(cov)
    if trk.any():
        tb = trk & base
        tcol = P.mix(L(0x302D27), L(0x3F3529), band(nA, 0.36, 0.72) * 0.75)
        tcol = P.mix(tcol, L(0x533D2B), band(nB, 0.66, 0.84) * 0.28)
        C = np.where(tb[..., None], tcol, C)
        hd = _paletten(P, tb)
        mudT = tb & (((cav1 * (0.45 + 0.8 * nB)) > 0.42) | ((hd < 0.026) & (hd > 0.004) & (nD > 0.54)))
        C = put(C, mudT, P.mix(L(0x40372D), L(0x564A3B), np.clip(nB * 1.3 - 0.3, 0, 1)), np.clip(0.20 + 0.40 * nB, 0, 0.55))
        P.H = P.H + 0.0013 * mudT * (0.5 + nB)
        pol = tb & (hd > 0.0395) & (np.abs(P.nx) < 0.5) & (nE > 0.36) & ~mudT
        C = put(C, tb & (hd < -0.080), L(0x69645B), 0.34 * band(-hd, 0.080, 0.098) * band(nE, 0.34, 0.60))
        C = put(C, pol, STEELW * (0.62 + 0.45 * P.hi)[..., None], np.clip(0.35 + 0.85 * band(nE, 0.36, 0.62), 0, 0.80))
        P.GL = P.GL + 0.32 * pol
        ts = trk & yawp                                      # kuledeki yedek pabuçlar: boyalı, aralarında kir, kenarında pas
        sc = P.mix(L(0x47422C), L(0x3E3226), band(nA, 0.45, 0.68) * 0.8)
        sc = P.mix(sc, L(0x5E4029), band(nB, 0.62, 0.80) * 0.45)
        C = np.where(ts[..., None], sc, C)
        C = put(C, ts, SAND, np.clip(0.30 * band(cav1, 0.10, 0.60) * (0.4 + 0.7 * nB) + 0.10 * up, 0, 0.35))

    # ---- çekme halatı: altı kollu büküm, kollar arasında kir, tepesinde aşınma
    if rope.any():
        ss, th = _halat(P, rope)
        w = 0.5 + 0.5 * np.cos(6 * th - 2 * math.pi * ss / 0.036)
        C = put(C, rope, P.mix(L(0x1E1B17), L(0x5C564A), w ** 0.8), 0.92)
        C = put(C, rope, L(0x5E422C), 0.35 * band(nD, 0.52, 0.72))
        P.H = P.H + (0.0016 * w * rope).astype(f32)

    # ---- alt gövde ve yürüyüş takımı: zeytin kalır; aşağıya doğru hafif çamur tozu, kaburgalarda ve jantlarda toz çizgisi
    lg = (rgear | lowh | (difc & (P.nz < 0.2)))
    gA = np.clip((1.15 - y) / 1.0, 0, 1) ** 1.4 * (0.12 + 0.30 * nA) * (0.7 + 0.3 * side)
    lcol = P.mix(L(0x3C3429), DRY2, np.clip(nC * 1.4 - 0.35, 0, 1)) * (0.88 + 0.24 * nB)[..., None]
    C = put(C, lg, lcol, np.clip(gA, 0, 0.36))
    C = put(C, rgear & painted, L(0x2E281D), np.clip(0.24 + 0.22 * nA, 0, 0.42))
    C = put(C, rgear, L(0x2A231A), np.clip(0.55 * band(cav1, 0.45, 1.0) * (0.5 + 0.7 * nA), 0, 0.55))
    hgt = np.clip((0.95 - y) / 0.85, 0, 1)
    mudA = (lg & ((nA * 0.6 + nB * 0.5) * hgt > 0.52)) | (lowh & (P.ny < -0.5) & (y > 0.9) & (nA > 0.42))
    dry = P.mix(DRY2, DRY, np.clip(nC * 1.4 - 0.2, 0, 1))
    C = put(C, mudA, dry, np.clip(0.30 + 0.35 * nB, 0, 0.62))
    P.H = P.H + 0.0012 * mudA * nB
    edgeD = band(cav1, 0.10, 0.50) * (1 - 0.7 * band(cav1, 0.75, 1.0)) * (0.35 + 0.8 * nB)
    C = put(C, rgear & painted, SAND, np.clip(0.34 * edgeD * (0.6 + 0.5 * band(y, 0.2, 0.9)), 0, 0.38))
    # eteğin iç yüzü ve sponsonun altı: paletin attığı koyu çamur
    under = base & painted & (y > 1.08) & (y < 1.24) & (ax > 0.79) & (P.ny < -0.5) & ~sk_
    C = put(C, skin | under, P.mix(L(0x2B251B), L(0x453A2D), np.clip(nD * 1.5 - 0.35, 0, 1)), np.clip(0.45 + 0.35 * nA, 0, 0.75))
    P.H = P.H + 0.0010 * (skin | under) * nB
    rmin = np.full_like(x, 9.0)
    for zc in G.RWZ0:
        for d in (-1, 1):
            rmin = np.minimum(rmin, np.hypot(z - zc - d * G.RWD, y - G.RWY))
    ring = rgear & painted & (ax > 1.05) & (rmin > 0.196) & (rmin < 0.232)
    C = put(C, ring, SAND, np.clip(0.10 + 0.28 * nB, 0, 0.34) * band(nA, 0.28, 0.50))
    ri = np.hypot(z + 2.396, y - G.IDY)
    C = put(C, rgear & painted & (ri > 0.215) & (ri < 0.265), SAND, np.clip(0.12 + 0.32 * nB, 0, 0.38) * band(nA, 0.30, 0.52))
    grease = rgear & (ax > 1.15) & ((rmin < 0.085) | (ri < 0.075) | (np.hypot(z - G.SPZ, y - G.SPY) < 0.085))
    C = put(C, grease & (nB > 0.45), L(0x211D17), 0.55 * band(nB, 0.45, 0.65))
    P.OIL = np.maximum(P.OIL, 0.45 * grease * band(nB, 0.42, 0.62))
    leak = rgear & (ax > 1.05) & (rmin < 0.21) & (rmin > 0.06)
    ang = np.arctan2(y - G.RWY, z)
    C = put(C, leak, L(0x211D17), 0.35 * band(P.fbm(ang * 6 + 3, x * 0 + 1, np.round(z / 0.8) * 3.7, 2), 0.55, 0.70) * np.clip(1 - rmin / 0.22, 0, 1))
    # çeker dişli: diş uçları ve yanakları parlak
    rsp = np.hypot(z - G.SPZ, y - G.SPY)
    tooth = rgear & (rsp > G.SPR - 0.022) & (rsp < G.SPR + 0.03) & (z > 2.15)
    C = put(C, tooth, STEELW * (0.66 + 0.45 * P.hi)[..., None], np.where(rsp > G.SPR - 0.004, 0.80, 0.40) * band(nE, 0.22, 0.42))
    P.GL = P.GL + 0.28 * tooth
    # lastikler: koyu; yalnız yanakta jant kenarında ince toz
    C = put(C, rub & base, L(0x171614), 0.55)
    C = put(C, rub & base & (ax > 1.05), L(0x5A5142), np.clip(0.20 * nB * band(rmin, 0.246, 0.234), 0, 0.14))

    # ---- diferansiyel dökümü: aşağı doğru hafif çamur tozu, birkaç sıçrama
    dA = np.clip((0.98 - y) / 0.55, 0, 1) * (0.10 + 0.30 * nD)
    C = put(C, difc & (P.nz > 0.1), P.mix(DRY2, DRY, np.clip(nB * 1.5 - 0.3, 0, 1)), np.clip(dA, 0, 0.36))
    C = put(C, difc & (P.nz > 0.25), SAND, 0.08 * band(stk3, 0.55, 0.70) * band(1.20 - y, 0.0, 0.25))
    spl = difc & (y < 0.74) & (P.fbm(x * 30, y * 30, z * 30, 2) > 0.70)
    C = put(C, spl, WET, 0.45)

    # ---- kum etekleri ve çamurluklar
    yl = np.interp(z, [-3.03, -2.89, -1.35, 1.70, 2.87, 3.08], [0.765, 0.770, 0.978, 0.978, 0.740, 0.722]).astype(f32)
    dl = y - yl
    endz = np.maximum(band(z, 1.8, 2.9), band(-z, 1.3, 2.7))

    def cizik(C, m, u, v, segs, a, col=SAND, w=0.0055):
        """Belirli yerde ince sürtme çizikleri: (u0, v0, u1, v1) doğru parçaları, uçlara doğru söner."""
        A = np.zeros_like(x)
        for (u0, v0, u1, v1) in segs:
            du, dv = u1 - u0, v1 - v0
            ln = math.hypot(du, dv)
            du, dv = du / ln, dv / ln
            t = (u - u0) * du + (v - v0) * dv
            d = np.abs(-(u - u0) * dv + (v - v0) * du + 0.010 * (nA - 0.5))
            e = np.clip(np.minimum(t, ln - t) / min(0.35 * ln, 0.15), 0, 1)
            A = np.maximum(A, np.clip(1.4 - d / w, 0, 1) * e * (0.35 + 0.9 * nB))
        return put(C, m, col, np.clip(a * A, 0, 0.6))
    if skirt.any():
        sm = skirt & (np.abs(P.nx) > 0.5)
        # alt kenar boyunca toz, uçlarda biraz daha yüksek
        C = put(C, sm, P.mix(KHAKI, DRY, nA), np.clip((0.12 + 0.26 * endz) * np.clip(1 - dl / (0.08 + 0.20 * endz), 0, 1) * (0.45 + 0.8 * nA), 0, 0.36))
        sR = [(-2.72, 1.10, -2.62, 1.02), (-2.60, 1.13, -2.52, 1.07), (-2.35, 1.06, -2.22, 1.00), (-2.45, 0.97, -2.28, 0.90), (-2.05, 1.12, -1.93, 1.05),
              (-1.86, 1.03, -1.75, 1.09), (-1.62, 1.10, -1.50, 1.06), (1.86, 1.10, 2.02, 1.03), (2.15, 1.08, 2.33, 1.00), (2.40, 1.02, 2.52, 0.93), (2.62, 0.98, 2.76, 0.90), (2.30, 0.93, 2.46, 0.96)]
        sL = [(-2.80, 1.04, -2.66, 1.09), (-2.50, 1.10, -2.36, 1.02), (-2.12, 1.00, -1.98, 1.07), (-1.74, 1.12, -1.60, 1.04), (1.80, 1.04, 1.98, 1.09), (2.08, 1.12, 2.20, 1.03),
              (2.46, 1.06, 2.62, 0.97), (2.70, 1.00, 2.80, 0.88), (2.22, 0.95, 2.40, 0.90)]
        lR = [(-1.20, 1.045, 0.35, 1.050), (-0.60, 1.100, 0.90, 1.092), (0.20, 1.015, 1.45, 1.020), (-2.70, 1.075, -1.62, 1.085)]
        lL = [(-1.05, 1.085, 0.75, 1.078), (-0.20, 1.030, 1.30, 1.036), (-1.30, 1.010, -0.35, 1.014), (1.80, 1.062, 2.55, 1.050)]
        for s, kisa, uzun in ((-1, sR, lR), (1, sL, lL)):
            m = sm & (x * s > 0)
            C = cizik(C, m, z, y, kisa, 0.42)
            C = cizik(C, m, z, y, uzun, 0.26, w=0.0045)
        # birkaç perçinin altında ve ek yerlerinde pas
        zk = -2.62 + 0.2305 * np.round((z + 2.62) / 0.2305)
        rn = P.fbm(zk * 9.7 + 2.0, x * 0 + np.sign(x) * 4, x * 0 + 1.0, 1)
        rl = 0.02 + 0.08 * band(rn, 0.45, 0.80)
        rm = np.clip(1 - np.abs(z - zk - 0.004 * (nE - 0.5)) / 0.009, 0, 1) * np.clip(1 - (1.170 - y) / rl, 0, 1) * (y < 1.172)
        C = put(C, sm, RST, np.clip(0.34 * rm * band(rn, 0.48, 0.66), 0, 0.34))
        for zj in (-1.398, 1.700):
            C = put(C, sm, RST, 0.34 * np.clip(1 - np.abs(z - zj) / 0.010, 0, 1) * (0.3 + 0.8 * nB))
        # kenarında küçük boya atığı
        C = put(C, sm & ((dl < 0.030) | (y > 1.190)) & (P.AOS > 0.9), L(0x3A3528), 0.50 * band(chN, 0.66, 0.70))
    lipm = base & painted & (ax > XSK_ - 0.016) & (dl < 0.011) & (dl > -0.02) & (y < 1.0)
    C = put(C, lipm, RST * (0.8 + 0.5 * nB)[..., None], 0.55 * band(nD, 0.42, 0.60))
    C = put(C, lipm & (nB > 0.55), L(0x86827A) * (0.8 + 0.4 * P.hi)[..., None], 0.60 * band(nB, 0.55, 0.66))
    P.GL = P.GL + 0.15 * (lipm & (nB > 0.58))
    if fend.any():
        fr = fend & (z > 2.55) & (P.nz + P.ny > 0.5)
        C = put(C, fr, P.mix(KHAKI, SAND, nB), np.clip((0.08 + 0.08 * band(stk3, 0.45, 0.65)) * band(1.20 - y, 0.0, 0.18), 0, 0.18))
        mf = fr & ((nD * 0.7 + nB * 0.4) * np.clip((0.95 - y) / 0.24, 0, 1) > 0.50)
        C = put(C, mf, DRY, np.clip(0.20 + 0.3 * nB, 0, 0.42))
        for s, seg in ((-1, [(0.93, 1.06, 1.17, 1.19), (1.02, 1.38, 1.12, 1.30), (1.10, 1.72, 1.16, 1.80)]),
                       (1, [(0.92, 1.24, 1.14, 1.10), (1.00, 1.42, 1.20, 1.36), (1.06, 1.33, 1.24, 1.31), (0.90, 1.66, 0.98, 1.74)])):
            C = cizik(C, fend & (x * s > 0) & (P.ny + P.nz > 0.5), ax, z - y, seg, 0.46, w=0.006)
    def ince(C, m, u, v, segs, a, col, w=0.0050):
        """Çok sayıda kısa çizik, yalnız maskedeki piksellerde: (u0, v0, u1, v1, güç)."""
        j = np.nonzero(m)
        if not len(j[0]):
            return C
        U, V, N1, N2 = u[j], v[j], nA[j], nE[j]
        A = np.zeros(len(U), f32)
        for (u0, v0, u1, v1, q) in segs:
            du, dv = u1 - u0, v1 - v0
            ln = math.hypot(du, dv)
            du, dv = du / ln, dv / ln
            t = (U - u0) * du + (V - v0) * dv
            d = np.abs(-(U - u0) * dv + (V - v0) * du + 0.012 * (N1 - 0.5))
            A = np.maximum(A, q * np.clip(1.4 - d / w, 0, 1) * np.clip(np.minimum(t, ln - t) / (0.30 * ln), 0, 1) * (0.45 + 0.8 * N2))
        A = np.clip(a * A, 0, 0.62)[:, None]
        C = C.copy()
        C[j] = C[j] * (1 - A) + col * A
        return C

    def serp(seed, n, u0, u1, v0, v1, l0, l1, yon, sac):
        """n kısa çizik: bölge, boy aralığı, ana yön (v ekseninden, rad) ve sapması; yarısı iki üç kümede."""
        R = np.random.RandomState(seed)
        km = [(R.uniform(u0, u1), R.uniform(v0, v1)) for _ in range(3)]
        out = []
        for i in range(n):
            if i % 2:
                c = km[i % 3]
                a_, b_ = c[0] + R.normal(0, 0.16) * (u1 - u0), c[1] + R.normal(0, 0.12) * (v1 - v0)
            else:
                a_, b_ = R.uniform(u0, u1), R.uniform(v0, v1)
            ln, th = l0 + (l1 - l0) * R.rand() ** 2, yon + R.normal(0, sac)
            out.append((a_, b_, a_ + ln * math.sin(th), b_ + ln * math.cos(th), R.uniform(0.45, 1.0)))
        return out
    PALE, KOYU = L(0x90845F), L(0x39341F)
    fu = fend & (P.ny + P.nz > 0.5)
    for s, sd in ((-1, 11), (1, 29)):
        m = fu & (x * s > 0)
        C = ince(C, m, ax, z - y, serp(sd, 34, 0.86, 1.31, 0.95, 2.22, 0.035, 0.17, 0.35, 0.55), 0.42, PALE)
        C = ince(C, m, ax, z - y, serp(sd + 1, 14, 0.82, 1.31, 0.90, 2.22, 0.03, 0.10, -0.3, 0.8), 0.40, KOYU)
        m = skirt & (x * s > 0) & (np.abs(P.nx) > 0.5)
        C = ince(C, m, z, y, serp(sd + 2, 26, 1.75, 2.95, 0.84, 1.18, 0.03, 0.13, 1.15, 0.5), 0.38, PALE)
        C = ince(C, m, z, y, serp(sd + 3, 26, -2.88, -1.45, 0.84, 1.18, 0.03, 0.13, 1.15, 0.5), 0.38, PALE)
        C = ince(C, m, z, y, serp(sd + 4, 24, -1.35, 1.65, 1.00, 1.18, 0.04, 0.22, 1.50, 0.12), 0.26, PALE)
    gl = hullc & (z > 1.05) & (P.ny + P.nz > 0.75) & (P.nz > 0.18) & (P.AOS > 0.80)
    C = ince(C, gl, x, z - y, serp(51, 58, -0.95, 0.95, -0.55, 0.75, 0.025, 0.12, 0.5, 0.9), 0.46, PALE)
    C = ince(C, gl, x, z - y, serp(52, 22, -0.95, 0.95, -0.55, 0.75, 0.02, 0.08, -0.4, 0.9), 0.42, KOYU)
    C = ince(C, gl, x, z - y, [(-0.18, 0.02, -0.10, 0.10, 0.8), (0.21, 0.24, 0.27, 0.36, 0.7), (-0.33, 0.42, -0.29, 0.52, 0.8)], 0.50, PRM)
    df = difc & (P.nz > 0.2) & (P.AOS > 0.85)
    C = ince(C, df, x, z - y, serp(61, 30, -0.70, 0.70, 0.95, 1.95, 0.025, 0.10, 0.6, 0.8), 0.34, PALE)
    C = ince(C, df, x, z - y, serp(62, 14, -0.70, 0.70, 0.95, 1.95, 0.02, 0.07, -0.5, 0.8), 0.40, KOYU)
    dk = deckpl & (P.ny > 0.8) & (P.AOS > 0.88)
    C = ince(C, dk, x, z, serp(66, 34, -0.75, 0.75, -2.26, -0.95, 0.03, 0.16, 0.9, 0.8), 0.32, PALE)
    C = ince(C, dk, x, z, serp(67, 16, -0.75, 0.75, -2.26, -0.95, 0.03, 0.12, -0.4, 0.9), 0.36, KOYU)
    tf = turc & (P.AOS > 0.85)
    C = ince(C, tf & (P.nz > 0.35), x, y - 0.4 * z, serp(71, 26, -0.90, 0.90, 1.80, 2.55, 0.02, 0.09, 0.9, 0.8), 0.30, PALE)
    C = ince(C, tf & (P.ny > 0.75), x, z, serp(72, 34, -0.75, 0.75, -0.95, 0.35, 0.02, 0.10, 0.8, 0.9), 0.30, PALE)
    for s, sd in ((1, 81), (-1, 91)):
        sd_ = (hullc | turc) & (P.nx * s > 0.45) & (P.AOS > 0.85)
        C = ince(C, sd_ & (y < 1.72), z, y, serp(sd, 34, -2.55, 1.75, 1.26, 1.66, 0.03, 0.20, 1.45, 0.25), 0.26, PALE)
        C = ince(C, sd_ & yawp, z, y, serp(sd + 1, 14, -1.00, 0.50, 2.05, 2.55, 0.02, 0.09, 1.2, 0.7), 0.26, PALE)
    # ince aşınmış kenarlar: kapakların çevresi, çamurluğun dış kenarı, ön ve arka dudak
    WEDGE, CELIK = L(0x857A58), L(0x8A867C)
    kd = np.full_like(x, 9.0)
    for s in (1, -1):
        e = (np.hypot((x - s * 0.545) / 0.248, (z - 1.18) / 0.216) - 1) * 0.232
        kd = np.where((np.abs(y - 1.94) < 0.12) & base, np.minimum(kd, np.abs(e + 0.005)), kd)
        u_, v_ = s * (x - s * 0.235), z + 0.460
        e = np.maximum(np.hypot(u_, v_) - 0.226, u_ - 0.150)
        kd = np.where((np.abs(y - 2.72) < 0.08) & yawp, np.minimum(kd, np.abs(e + 0.005)), kd)
    GP = [(-0.120, 0.284), (0.120, 0.284), (0.124, 0.235), (0.150, 0.195), (0.172, 0.160), (0.174, 0.080), (0.174, -0.075), (0.160, -0.108), (0.130, -0.122),
          (-0.130, -0.122), (-0.160, -0.108), (-0.174, -0.075), (-0.174, 0.080), (-0.172, 0.160), (-0.150, 0.195), (-0.124, 0.235)]
    j = np.nonzero(turc & (ax < 0.20) & (z > -0.15) & (z < 0.32) & (y > 2.45))
    if len(j[0]):
        kd[j] = np.minimum(kd[j], np.abs(np.asarray(G.sd_poly(x[j].astype(np.float64), z[j].astype(np.float64), GP), f32) + 0.004))
    ke = painted & (kd < 0.0075) & (P.ny > 0.35) & (P.AOS > 0.70)
    C = put(C, ke, WEDGE, 0.62 * band(nB, 0.40, 0.62))
    C = put(C, ke & (nD > 0.52), CELIK * (0.75 + 0.4 * P.hi)[..., None], 0.60 * band(nD, 0.52, 0.62))
    P.GL = P.GL + 0.10 * (ke & (nD > 0.56))
    fk = base & painted & (ax > XSK_ - 0.012) & (y > 0.735) & ((z > 1.95) | (z < -2.60)) & (np.abs(P.nx) < 0.55) & (P.ny > 0.15)
    C = put(C, fk, WEDGE, 0.60 * band(nD, 0.40, 0.60))
    C = put(C, fk & (nB > 0.58), CELIK * (0.75 + 0.4 * P.hi)[..., None], 0.55)
    lipf = base & painted & (ax > 0.770) & ((z > 3.055) | (z < -3.018))
    lipe = lipf & ((z > 3.096) | (z < -3.046) | (ax > XSK_ + 0.010))          # dudağın uç kenarı
    C = put(C, lipf & ~lipe, RST * (0.8 + 0.5 * nB)[..., None], 0.42 * band(nD, 0.44, 0.60))
    C = put(C, lipe, RST * (0.8 + 0.5 * nB)[..., None], 0.45 * band(1 - nD, 0.46, 0.62))
    C = put(C, lipe & (nD > 0.42), CELIK * (0.75 + 0.4 * P.hi)[..., None], 0.62 * band(nD, 0.42, 0.52))
    P.GL = P.GL + 0.15 * (lipe & (nD > 0.48))
    # arka etek uçları: içe bakan yüzlerde paletin attığı çamur
    rfl = base & painted & (z < -2.75) & (ax > 0.77) & (y < 1.24) & (P.nz < -0.3)
    C = put(C, rfl, P.mix(DRY2, DRY, nB), np.clip(np.clip((1.16 - y) / 0.38, 0, 1) * (0.10 + 0.40 * nD), 0, 0.42))

    # ---- arka levha: hafif çamur, yağ sızıntısı; çıkıntının altında ve hava filtrelerinde egzoz isi
    rear = base & painted & (z < -2.33) & (ax < 0.80) & (y < 1.24)
    C = put(C, rear, P.mix(DRY2, DRY, nC), np.clip(np.clip((0.95 - y) / 0.5, 0, 1) * (0.12 + 0.32 * nD), 0, 0.42))
    C = put(C, rear & (P.nz < -0.5), L(0x2A251D), 0.32 * band(stk, 0.56, 0.68) * np.clip(1 - (1.16 - y) / 0.5, 0, 1))
    sootA = np.zeros_like(x)
    for s in (1, -1):
        ox, oy, oz = s * 0.405, 1.180, -2.475
        d0 = np.sqrt((x - ox) ** 2 + ((y - oy) * np.where(y > oy, 0.75, 1.1)) ** 2 + (z - oz) ** 2)
        sootA = np.maximum(sootA, np.clip(1.0 * np.clip(1 - d0 / 0.33, 0, 1) ** 1.2 * (0.60 + 0.6 * nB), 0, 0.80))
        ov = (P.ny < 0.30) & (z < -2.36) & (y > 1.20) & (y < 1.62)
        sootA = np.maximum(sootA, np.clip(ov * np.clip(1 - np.abs(x - ox) / 0.36, 0, 1) * np.clip(1 - (y - 1.20) / 0.30, 0, 1) * (0.20 + 0.5 * nD), 0, 0.50))
    ovh = (P.ny < -0.4) & (z < -2.36) & (y > 1.05) & (y < 1.40) & (ax < 0.95)
    sootA = np.maximum(sootA, ovh * np.clip(0.25 + 0.45 * nB, 0, 0.60))
    sootA = sootA * base
    C = P.mix(C, L(0x1A1714), sootA)
    P.GL = P.GL - 0.08 * sootA
    exh = base & steel & (np.hypot(ax - 0.405, y - 1.185) < 0.05) & (z < -2.35)
    C = put(C, exh, P.mix(L(0x3A2A20), L(0x6B4026), np.clip(nA * 1.3 - 0.25, 0, 1)), 0.75)

    # ---- motor güvertesi: köşelerde az toz, dolum kapaklarında yakıt ve yağ lekesi
    corner = band(cav1, 0.05, 0.55)
    C = put(C, (deckpl | (hullc & (P.ny > 0.75))) & (P.ny > 0.6), SAND, np.clip(corner * (0.14 + 0.26 * nB), 0, 0.32))
    # koyu kir: kule bileziğinin çevresi, kulenin eteği, güverte levhalarının ek yerleri, sıçratma duvarının ve kapağın dibi
    KIR = L(0x241F16)
    rq = np.hypot(x, z)
    C = put(C, hullc & (y > 1.84) & (rq < 1.06), KIR, np.clip(0.70 * np.clip(1 - (rq - 0.900) / 0.13, 0, 1) ** 1.3 * (0.45 + 0.75 * nB), 0, 0.68))
    C = put(C, turc & (y < 2.06) & (P.ny < 0.5), KIR, np.clip(0.50 * band(2.060 - y, 0.0, 0.075) * (0.35 + 0.8 * nB), 0, 0.50))
    zin = np.clip(np.maximum(-2.292 - z, z + 0.900), 0, None)
    jd = np.hypot(ax - 0.800, zin)
    xin = np.clip(ax - 0.800, 0, None)
    for zz in (-1.795, -2.292, -0.900):
        jd = np.minimum(jd, np.hypot(z - zz, xin))
    C = put(C, (deckpl | hullc) & (P.ny > 0.45) & (y > 1.55), KIR, np.clip(0.72 * np.clip(1 - jd / 0.030, 0, 1) * (0.40 + 0.8 * nB), 0, 0.66))
    UW = [(0.700, -1.060), (0.700, -1.360), (0.555, -1.655), (0.0, -1.655)]
    ud = np.full_like(x, 9.0)
    for (a_, b_) in zip(UW[:-1], UW[1:]):
        dx_, dz_ = b_[0] - a_[0], b_[1] - a_[1]
        t = np.clip(((ax - a_[0]) * dx_ + (z - a_[1]) * dz_) / (dx_ * dx_ + dz_ * dz_), 0, 1)
        ud = np.minimum(ud, np.hypot(ax - a_[0] - t * dx_, z - a_[1] - t * dz_))
    bx, bz = np.abs(x) - 0.485, np.maximum(-1.565 - z, z + 1.112)
    ud = np.minimum(ud, np.where((bx > 0) | (bz > 0), np.hypot(np.clip(bx, 0, None), np.clip(bz, 0, None)), 9.0))
    C = put(C, deckpl & (P.ny > 0.6) & (P.AOS < 0.985), KIR, np.clip(0.50 * np.clip(1 - (ud - 0.008) / 0.050, 0, 1) * (0.35 + 0.8 * nB), 0, 0.48))
    foot = (deckpl | (hullc & (y > 1.60) & (P.ny > 0.8)) | (turc & (P.ny > 0.85))) & (P.fbm(x * 4.2 + 4, y * 4.2, z * 4.2 + 9, 2) > 0.56)
    C = put(C, foot, L(0x453F29), 0.12 * band(nB, 0.35, 0.60))
    fuel = np.zeros_like(x)
    for (fx, fz, rr) in ((0.905, -1.300, 0.19), (-0.905, -1.300, 0.17), (0.605, -1.335, 0.14), (-0.605, -1.335, 0.13), (-0.800, -1.000, 0.17), (0.800, -1.030, 0.13)):
        d = np.hypot((x - fx) * np.where(ax > abs(fx), 0.62, 1.0), (z - fz) * np.where(z < fz, 0.72, 1.1))
        fuel = np.maximum(fuel, np.clip(1 - d / rr + 0.45 * (nD - 0.5), 0, 1) * ((base & painted) & (y > 1.55)))
    for (fx, fz) in ((0.905, -1.33), (-0.905, -1.33)):
        run = (hullc & (x * np.sign(fx) > 0.93)) * np.clip(1 - np.abs(z - fz - 0.02 * (nA - 0.5)) / 0.030, 0, 1) * np.clip(1 - (1.80 - y) / 0.32, 0, 1)
        fuel = np.maximum(fuel, 0.55 * run * (0.5 + 0.7 * nB))
    C = P.mix(C, L(0x2E2A1C), 0.45 * fuel)
    P.OIL = np.maximum(P.OIL, 0.55 * fuel)

    # ---- elle ve ayakla aşınmış boya: kapaklar, tutamaklar, kapak kulpları, dolum kapakları, kaldırma halkaları
    for (cx, cy, cz, rr) in ((0.545, 1.94, 1.18, 0.32), (-0.545, 1.94, 1.18, 0.32), (0.235, 2.72, -0.46, 0.30), (-0.235, 2.72, -0.46, 0.30),
                             (0.0, 2.62, 0.18, 0.26), (0.432, 2.70, -0.46, 0.20), (-0.432, 2.70, -0.46, 0.20), (0.48, 1.69, -2.185, 0.12), (-0.48, 1.69, -2.185, 0.12),
                             (0.605, 1.85, -1.335, 0.11), (-0.605, 1.85, -1.335, 0.11), (0.905, 1.79, -1.30, 0.11), (-0.905, 1.79, -1.30, 0.11),
                             (0.985, 1.50, 1.86, 0.16), (-0.985, 1.50, 1.86, 0.16), (1.075, 1.80, -2.16, 0.16), (-1.075, 1.80, -2.16, 0.16), (0.0, 0.88, -2.43, 0.11)):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        hw = (base | yawp) & painted & (P.AOS > 0.80) & (d < rr) & (nB > 0.52 + 0.32 * d / rr)
        C = put(C, hw, WORN, 0.32)
        C = put(C, hw & (nB > 0.72), L(0x66645C), 0.50)
        P.GL = P.GL + 0.08 * hw

    # ---- toplar: silindir kalkanda dönüş yönünde ince sürtme izi, kılıflarda is, dört namlu ağzında is ve ısı rengi
    if gun.any():
        for (T, gx, pids) in ((T1, GX1, ('pitch', 'recoil')), (T2, GX2, ('lp0',))):
            pm = np.zeros_like(cov)
            for q in pids:
                pm = pm | (P.pid == P.PID[q])
            pm = pm & cov
            ry, rz = y - T[1], z - T[2]
            r = np.hypot(ry, rz)
            for s in (1, -1):
                hx = x - s * gx
                m = pm & (np.abs(hx) < 0.14)
                dr = m & painted & (np.abs(r - RDR) < 0.012)
                lin = P.fbm(x * 95 + 3, np.arctan2(ry, rz) * 0.8 + 5, x * 0 + s * 3 + gx * 7, 2)
                C = put(C, dr, WORN, 0.28 * band(lin, 0.55, 0.68))
                C = put(C, dr, L(0x36321F), 0.22 * band(0.42 - lin, 0.0, 0.12))
                sl = m & painted & (rz > 0.19)
                C = put(C, sl, L(0x1C1914), np.clip(band(rz, 0.36, 0.64) * (0.08 + 0.32 * nB) * np.where(P.ny > 0.3, 1.0, 0.45), 0, 0.4))
                da = np.sqrt(hx ** 2 + ry ** 2)
                al = np.clip(1 - (ZMZ - rz) / 0.30, 0, 1)
                b = m & steel & (da < 0.06)
                C = put(C, b & (rz > ZMZ - 0.32), L(0x14120E), np.clip(al ** 1.6 * (0.75 + 0.3 * nB), 0, 0.92))
                C = put(C, b & (rz > ZMZ - 0.50) & (rz < ZMZ - 0.18), L(0x3E3444), 0.28 * np.clip(nA + 0.2, 0, 1))
                C = put(C, b & (rz < 0.62), L(0x5A4632), 0.22 * band(nD, 0.50, 0.72))

    # ---- toz sonrası koyu kir (m42.py ile aynı yol): OIL toz SONRA koyulaştırır, parlaklık aynı fbm ile geri alınır. Parlamış
    # çelik (basma yüzü, kılavuz dişi, çeker dişli ucu) koyulmaz: palet, teker ve boji birbirinden ayrılsın
    oilF = 0.55 + 0.45 * P.fbm(x * 9 + 3, y * 9, z * 9, 3)
    k = np.zeros_like(x)
    k = np.where(rgear & painted, np.clip((0.32 + 0.46 * nA) * (0.60 + 0.40 * np.clip((1.10 - y) / 0.75, 0, 1)), 0, 0.75), k)
    k = np.where(skin | under, 0.45 + 0.3 * nA, k)
    k = np.where(lowh, np.maximum(k, 0.30 + 0.3 * nA), k)
    k = np.where(ring, 0.35 * k, k)
    pinh = base & steel & (ax > 1.250) & (ax < 1.285) & (y < 1.10) & (rmin > 0.262) & (rsp > 0.285) & (ri > 0.285)          # palet pimi başları
    k = np.where(rgear & steel, np.clip(0.45 + 0.5 * nA, 0, 1.0), k)
    k = np.where(pinh, 1.7, k)
    k = np.where((gun & steel) | (base & steel & (y > 1.24)), np.maximum(k, 0.42), k)
    k = np.where(rub & base, 1.8, k)
    k = np.where(trk & base, np.clip(0.70 + 0.6 * nA, 0, 1.3), k)
    k = np.where(pol | (tooth & (rsp > G.SPR - 0.004)), 0.0, k)
    k = np.where(difc, np.maximum(k, np.clip(0.05 + 0.30 * nD, 0, 0.35) * np.clip((1.0 - y) / 0.5, 0, 1)), k)
    k = np.where(rear, np.maximum(k, np.clip(0.15 + 0.35 * nD, 0, 0.45) * np.clip((1.12 - y) / 0.5, 0, 1)), k)
    k = np.maximum(k, 0.60 * sootA).astype(f32)
    P.OIL = np.maximum(P.OIL, k)
    P.GL = P.GL - 0.55 * k * oilF
    P.C = C
    # Koşucunun paint'ten SONRA koyduğu katmanlar bu dizileri okur; yerinde değiştirilir (desen ve toz; dokunun yeri değişmez):
    # palet, lastik ve bojiler yerden toz bandının (y < 1,1) üstünde sayılır (kahverengiye dönmesin), rastgele çıplak çelik
    # benekleri (scratch) düz dökümde mavimsi nokta gibi durduğu için söndürülür
    P.y[:] = y + np.where(trk & base, 1.30, np.where(rub & base, 0.55, np.where(rgear, 0.32, 0.0))).astype(P.y.dtype)
    P.ny[:] = P.ny * np.where(trk & base, 0.55, np.where((rgear | rub) & base, 0.75, 1.0)).astype(P.ny.dtype)
    P.hi[(np.abs(P.fbm(P.x * 3 + 9, P.y * 30, P.z * 3, 2) - 0.5) < 0.0045) & (P.hi > 0.54)] = 0.54
