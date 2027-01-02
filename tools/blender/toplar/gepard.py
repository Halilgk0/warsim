# Gepard: Leopard 1 gövdesinde iki 35 mm toplu, iki radarlı kule (Almanya). Gövde ve yürüyüş takımı: _leopard1.py.
# (2027-01-02, gepard modelcisi.) Ölçüler kullanıcının altı görselinden çözülen kameralarla (arac/cikti/gepard/plan.md).
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; yer y = 0; köken taretin dönüş ekseni. Toplar ortak muylu üstünde döner;
# izleme radarı 'lp0' (kendi ekseninde, toplarla aynı açı), arama radarı 'sp0' (sürekli döner).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import numpy as np
from mathutils import Vector, Matrix
import toplar_kit as K
import _abbot as A
import _m113 as H
import _sovpalet as SP
import _leopard1 as L1
from _leopard1 import *  # noqa: F401,F403

BOYA = 0x47402E                              # RAL 6014 (sarımsı zeytin)
PITCH = (0.0, 2.36, 0.10)
GX = 0.895
TIP = (-GX, 0.0, 4.131)
TIPS = [(-GX, 0.0, 4.131), (GX, 0.0, 4.131)]
RECOIL = (0.055, 0.055)
ELEV = (-10, 85)
LOD_TRIS = (26000, 4900)
BEVEL = 0.008
SHARP = 38

TRK = (0.0, 2.288, 2.339)                    # izleme radarının ekseni
SRC = (0.0, 2.960, -1.385)                   # arama radarının dönüş ekseni
GUN_C = 0x2B2C2C                             # namlu (koyu çelik)
GUN2_C = 0x36362F
RAD_C = 0x201F1C                             # radar parçaları (koyu boz)
RAD2_C = 0x28251F
UNIT_C = 0x33383D                            # besleme düzeninin mavi gri gövdesi
YEL_C = 0x9C7A26
SIGN_C = 0xA8331F
GLASS_P = 0x6C665F


def fr(A_, B_, C_, out):
    """Düz yüzün yerel çerçevesi: a = A→B boyunca, b = C tarafına, h = dışa. at(a, b, h), normal, 4x4 matris (a, b, h)."""
    A_, B_, C_ = Vector(A_), Vector(B_), Vector(C_)
    u = (B_ - A_).normalized()
    n = u.cross(C_ - A_).normalized()
    if n.dot(Vector(out)) < 0:
        n = -n
    v = n.cross(u)
    if v.dot(C_ - A_) < 0:
        v = -v
    at = lambda a, b, h=0.0: tuple(A_ + u * a + v * b + n * h)
    M = Matrix.Identity(4)
    M.col[0][:3], M.col[1][:3], M.col[2][:3], M.col[3][:3] = u, v, n, A_
    return at, tuple(n), M


def facets(g, VV, F, cen, **k):
    """Köşe sözlüğünden düz yüzler; dış yön merkezden dışa."""
    c = Vector(cen)
    for f in F:
        names, kw = (f, {}) if isinstance(f, str) else f
        P = [Vector(VV[n]) for n in names.split()]
        m = sum(P, Vector()) / len(P)
        poly(g, [P], tuple(m - c), **{**k, **kw})


def down(g):
    return Drop(g, tuple(g.wdir((0, -1, 0))))


def zdrop(g):
    return Drop(g, tuple(g.wdir((0, 0, -1))))


def latch(g, w=0.060, h=0.052):
    """Kapak mandalı: dip sacı, silindir göbek, kol, altta küçük tırnak (yerel: x boyunca, z dışa)."""
    zd = zdrop(g)
    boxr(zd, -w / 2, w / 2, -h * 0.30, h * 0.30, 0.0, 0.010, lvl=1)
    cyl(g, (0.004, 0.0, 0.020), 0.0105, w * 0.72, 'x', n=8, lvl=1)
    boxr(zd, -w * 0.36, -w * 0.12, -h * 0.46, h * 0.52, 0.006, 0.030, lvl=1)
    boxr(zd, w * 0.20, w * 0.34, -h * 0.40, h * 0.42, 0.006, 0.026, lvl=2)
    boxr(zd, -w * 0.34, w * 0.10, -h * 0.98, -h * 0.66, 0.0, 0.016, lvl=2)
    boxr(zd, -w * 0.20, -w * 0.06, -h * 1.10, -h * 0.58, 0.012, 0.020, lvl=2)


def hinge_line(g, p0, p1, n, r=0.009, gap=0.006, lvl=1):
    """Boğumlu menteşe: p0'dan p1'e n boğum."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    u = (p1 - p0) / L
    s = L / n
    for k in range(n):
        cylp(g, p0 + u * (k * s + gap / 2), p0 + u * ((k + 1) * s - gap / 2), r, n=8, lvl=lvl)


def door(g, at, n, M, pts, t=0.009):
    """Yüzeye oturan kapak: kalınlığı görünür sac, çevresinde ince koyu aralık izi."""
    slab(g, pts, t, lambda a, b, h: at(a, b, h), n)


# ================================================================ toplar: gövdeler (pitch)
def housing(g):
    """Bir topun zırhlı gövdesi (sol; mutlak ölçülerle, PITCH çerçevesine taşınmış): köşeli ana gövde, burun, sırt, arka kutu, beşik."""
    V_ = dict(
        P1=(1.360, 2.402, 0.345), P2=(1.360, 2.402, -0.076), P3=(1.366, 2.211, 0.345), P4=(1.366, 2.211, -0.076),
        U1=(1.272, 2.560, 0.345), U2=(1.272, 2.560, -0.076), L1=(1.170, 2.095, 0.345), L2=(1.170, 2.095, -0.076),
        D1=(1.073, 2.560, 0.637), D2=(1.076, 2.153, 0.637), B1=(1.069, 2.591, -0.481), B2=(1.094, 2.362, -0.493),
        C1=(0.738, 2.560, 0.640), C2=(0.738, 2.153, 0.637), C3=(0.738, 2.560, -0.076), C4=(0.738, 2.591, -0.481),
        N1=(1.063, 2.447, 0.738), N2=(1.030, 2.396, 1.221), N3=(1.024, 2.282, 1.221), N4=(1.060, 2.254, 0.770),
        N5=(0.973, 2.446, 1.226), N6=(0.959, 2.540, 0.700),
        M1=(0.745, 2.455, 0.740), M2=(0.764, 2.396, 1.221), M3=(0.768, 2.282, 1.221), M4=(0.742, 2.254, 0.770),
        M5=(0.832, 2.446, 1.226), M6=(0.844, 2.540, 0.700),
        E1=(1.060, 2.578, -0.600), E0=(0.738, 2.588, -0.593), E2=(1.060, 2.497, -0.646), E2i=(0.738, 2.497, -0.620), E3=(1.060, 2.357, -0.637), E3i=(0.738, 2.357, -0.612),
        G2=(1.056, 2.114, -0.610), G3=(1.052, 2.098, -0.510), G4=(1.044, 2.033, -0.215), G5=(1.046, 2.130, -0.172), G6=(1.048, 2.190, -0.120), G7=(1.056, 2.357, -0.470),
        H2=(0.745, 2.114, -0.600), H3=(0.745, 2.098, -0.510), H4=(0.745, 2.033, -0.215), H5=(0.745, 2.130, -0.172), H3u=(0.745, 2.357, -0.612))
    c0, cn, cb = (1.03, 2.34, 0.13), (0.90, 2.37, 0.95), (0.90, 2.24, -0.38)
    facets(g, V_, ('P1 P2 P4 P3', 'P1 P2 U2 U1', 'P3 P4 L2 L1', 'P1 D1 D2 P3', 'U1 P1 D1', 'P3 D2 L1', 'P2 B1 B2 P4', 'U2 P2 B1', 'P4 B2 L2'), c0)
    facets(g, V_, ('D1 U1 U2 C3 C1', 'U2 B1 C4 C3', 'B1 E1 E0 C4', 'B1 E1 E2 E3 B2'), (1.0, 2.40, -0.1))
    facets(g, V_, ('E0 E1 E2 E2i', 'E2i E2 E3 E3i'), (0.9, 2.45, -0.3))
    facets(g, V_, ('N1 N2 N3 N4', 'N6 N5 N2 N1', 'N6 N5 M5 M6', 'M6 M5 M2 M1', 'M1 M2 M3 M4', 'N4 N3 M3 M4'), cn)
    facets(g, V_, ('D1 N6 N1', 'D1 N1 N4 D2', 'D1 N6 M6 C1', 'C1 M6 M1', 'C1 M1 M4 C2', 'D2 N4 M4 C2'), (0.90, 2.36, 0.45))
    poly(g, [[V_[k] for k in 'N2 N5 M5 M2 M3 N3'.split()]], (0, 0, 1))
    facets(g, V_, ('E3 G2 G3 G4 G5 G6 G7', 'E3 E3i H2 G2', 'G2 G3 H3 H2', 'G3 G4 H4 H3', 'G4 G5 H5 H4', 'H3u H2 H3 H4 H5'), cb)
    facets(g, V_, (('B2 L2 G6 G7', {}), ('E3 B2 G7', {})), (1.1, 2.5, -0.2), lvl=1)
    poly(g, [[V_['L1'], V_['L2'], (0.99, 2.095, -0.076), (0.99, 2.095, 0.345)]], (0, -1, 0))
    poly(g, [[V_['L1'], V_['D2'], (0.99, 2.140, 0.637), (0.99, 2.095, 0.345)]], (0, -1, 0.2))
    # iç yan (kuleye bakan yüz)
    poly(g, [[(0.738, 2.560, 0.640), (0.738, 2.591, -0.481), (0.738, 2.588, -0.593), (0.738, 2.497, -0.620), (0.738, 2.357, -0.612), (0.738, 2.150, -0.30), (0.738, 2.150, 0.637)]], (-1, 0, 0))
    # beşik: muylu çevresinde davul, buruna teğet karın
    R = 0.385
    q = (1.121, -0.078)
    d = math.hypot(*q)
    aT = math.atan2(q[1], q[0]) - math.acos(R / d)
    arc = [(0.10 + R * math.cos(t), 2.36 + R * math.sin(t)) for t in [aT - k * math.radians(12.5) for k in range(15)]]
    side = [(1.221, 2.284)] + arc + [(0.10, 2.45), (1.00, 2.40)]
    for x0, x1, o in ((0.744, 0.966, 1),):
        poly(g, [[(x1, y, z) for z, y in side]], (1, 0, 0), 0x3A3426)
        rows = [[(x, y, z) for z, y in side[:-2]] for x in (x0, x1)]
        surf(g, rows, 0x3F3929, out=lambda p: (0, p.y - 2.60, (p.z - 0.10) * 0.45))
    with g.lvl(1):                            # karındaki iki enine kiriş ve davulun kenar bileziği
        u = (Vector((0, arc[0][1], arc[0][0])) - Vector((0, 2.284, 1.221)))
        for t in (0.30, 0.56):
            p = Vector((0.855, 2.284, 1.221)) + u * t
            box(g, tuple(p + Vector((0, -0.006, 0))), (0.222, 0.024, 0.030), 0x3F3929, M=Rx(-math.atan2(u.y, u.z)))
        ring = [(0.966, 2.36 + (R + 0.006) * math.sin(t), 0.10 + (R + 0.006) * math.cos(t)) for t in [aT - k * math.radians(12.5) for k in range(14)]]
        sweep(g, ring, [(-0.012, -0.004), (0.010, -0.004), (0.010, 0.008), (-0.012, 0.008)], caps=True, up=(1, 0, 0))
    lathe(g, (0, 2.36, 0.10), 'x', [(0.30, 0.700), (0.30, 0.744)], 0x3A3426, n=24)


def hump(g):
    """Gövdenin sırtı: besleme yarıklı eğik sac örtü, arkadaki kepçe, üst kapaklar, tutamaklar."""
    V_ = dict(
        A0=(0.738, 2.655, 0.470), A1=(1.058, 2.640, 0.445), F0=(0.738, 2.560, 0.486), F1=(1.056, 2.560, 0.478),
        R0=(0.800, 2.794, 0.241), R0i=(0.738, 2.794, 0.236), S1=(1.062, 2.682, 0.173), S3=(1.046, 2.686, -0.011), S4=(0.800, 2.792, -0.023), R1i=(0.738, 2.792, -0.030),
        Q0=(0.738, 2.606, -0.400), Q1=(1.062, 2.600, -0.370), K1=(1.071, 2.625, -0.126), K2=(1.238, 2.617, -0.140), K3=(1.160, 2.664, -0.325),
        K1b=(1.071, 2.560, -0.126), K2b=(1.246, 2.560, -0.140), K3b=(1.150, 2.574, -0.325), B1=(1.069, 2.592, -0.478),
        S1b=(1.062, 2.560, 0.173), S3b=(1.050, 2.560, -0.011), S3c=(1.062, 2.560, -0.126), P0=(0.738, 2.593, -0.560), P1=(1.062, 2.588, -0.545))
    c = (0.90, 2.50, 0.05)
    facets(g, V_, ('F0 F1 A1 A0', 'A0 A1 R0 R0i', 'A1 S1 R0', 'R1i S4 Q1 Q0', 'S4 S3 K1 Q1'), c)
    poly(g, [[V_[k] for k in 'A1 F1 S1b S1'.split()]], (1, 0, 0))
    poly(g, [[V_[k] for k in 'S3 S3b S3c K1'.split()]], (1, 0, 0))
    poly(g, [[V_[k] for k in 'R0i R0 S4 R1i'.split()]], (0, 1, 0))
    poly(g, [[V_[k] for k in 'F0 A0 R0i R1i Q0'.split()] + [(0.738, 2.560, -0.40)]], (-1, 0, 0))
    # arka kepçe
    facets(g, V_, ('K1 K2 K3 Q1', 'K2 K3 K3b K2b', 'K3 B1 Q1', 'K3 B1 K3b'), (1.10, 2.45, -0.25))
    poly(g, [[V_[k] for k in 'K1b K1 K2 K2b'.split()]], (0, 0, 1))
    # yarığın içi: koyu kuyu ve besleme düzeni
    poly(g, [[(0.800, 2.794, 0.241), (0.800, 2.600, 0.200), (0.800, 2.600, -0.02), (0.800, 2.792, -0.023)]], (1, 0, 0), IN_C, BLACK)
    poly(g, [[(0.800, 2.794, 0.241), (1.062, 2.682, 0.173), (1.062, 2.600, 0.173), (0.800, 2.600, 0.200)]], (0, 0, -1), IN_C, BLACK)
    poly(g, [[(0.800, 2.792, -0.023), (1.046, 2.686, -0.011), (1.050, 2.600, -0.011), (0.800, 2.600, -0.02)]], (0, 0, 1), IN_C, BLACK)
    poly(g, [[(0.800, 2.604, 0.22), (1.062, 2.604, 0.173), (1.050, 2.604, -0.011), (0.800, 2.604, -0.02)]], (0, 1, 0), IN_C, BLACK)
    with g.at(Tr(1.040, 2.606, 0) @ Rz(math.radians(41)) @ Sc(1, 1.25, 1) @ Tr(-1.040, -2.606, 0)):
        feed_unit(g)
    with g.lvl(1):
        # üst yüzdeki kapak (önde menteşe, arkada mandal)
        slab(g, [(1.082, 0.330), (1.256, 0.330), (1.256, -0.060), (1.082, -0.060)], 0.008, lambda x, z, h: (x, 2.560 + h, z), (0, 1, 0))
        hinge_line(g, (1.090, 2.570, 0.338), (1.250, 2.570, 0.338), 4, 0.008)
        with g.at(basis((1.168, 2.568, -0.020), (0, 1, 0), (0, 0, 1))):
            latch(g, 0.066, 0.050)
        with g.at(basis((1.165, 2.560, 0.430), (0, 1, 0), (0, 0, 1))):
            lathe(zdrop(g), (0, 0, 0), 'z', [(0.022, 0.0), (0.022, 0.010), (0.014, 0.014), (0.012, 0.006), (0.0, 0.006)], n=12)
        # burun kapağının enine menteşesi, sarı uyarı plakası (yazısız), orta mandal, iki küçük boynuz
        hinge_line(g, (0.790, 2.566, 0.628), (1.050, 2.566, 0.628), 5, 0.009)
        quad(g, [(0.838, 2.5580, 0.648), (0.957, 2.5580, 0.648), (0.957, 2.5425, 0.697), (0.838, 2.5425, 0.697)], (0, 1, 0.3), YEL_C)
        with g.at(basis((0.930, 2.560, 0.545), (0, 1, 0), (0, 0, 1))):
            latch(g, 0.064, 0.050)
        boxr(down(g), 0.770, 0.835, 2.560, 2.600, 0.515, 0.545)
        tube(g, [(0.755, 2.585, 0.50), (0.785, 2.612, 0.545), (0.830, 2.606, 0.560)], 0.008, n=6)
        staple(g, (0.887, 2.618, 0.477), (1, 0, 0), (0, 0.10, 1.0), 0.126, 0.024, r=0.006)
        # arka kapak: menteşe çizgisi, büyük tutamak, çapraz ek çıtası
        staple(g, (0.925, 2.602, -0.445), (1, 0, 0), (0, 1, 0), 0.190, 0.040, r=0.010)
        hinge_line(g, (0.760, 2.600, -0.535), (1.040, 2.596, -0.535), 3, 0.010, 0.020)
        poly(g, [[(0.738, 2.600, -0.410), (1.060, 2.598, -0.392), (1.060, 2.594, -0.520), (0.738, 2.598, -0.520)]], (0, 1, 0))
        sweep(g, [(0.745, 2.690, -0.215), (1.046, 2.610, -0.345)], [(-0.010, 0.0), (0.010, 0.0), (0.006, 0.007), (-0.006, 0.007)], up=(0, 1, -0.3))
        # yarığın iki yanındaki çatal kılavuzlar
        for z in (-0.055, 0.215):
            boxr(g, 1.040, 1.068, 2.560, 2.606, z - 0.008, z + 0.008)


def feed_unit(g):
    """Yarıktaki mavi gri besleme düzeni: iki yanak, orta direk, iki makara, üstte çatal kulaklar."""
    c = UNIT_C
    with g.lvl(1):
        boxr(g, 1.020, 1.062, 2.604, 2.626, -0.008, 0.168, c)
        for z in (0.010, 0.150):
            boxr(g, 0.992, 1.056, 2.620, 2.756, z - 0.007, z + 0.007, c)
        boxr(g, 0.990, 1.054, 2.700, 2.716, 0.0, 0.16, c)
        boxr(g, 1.004, 1.056, 2.604, 2.792, 0.072, 0.088, c)
        boxr(g, 0.955, 1.040, 2.742, 2.756, 0.012, 0.148, c)
        for z in (0.044, 0.116):
            cyl(g, (1.040, 2.660, z), 0.0155, 0.090, 'y', STEEL_C, STEEL, n=10)
        for z, s in ((-0.004, -1), (0.164, 1)):
            prism(g, [(z, 2.690), (z + s * 0.014, 2.710), (z + s * 0.022, 2.764), (z, 2.764)], 1.012, 1.050, 'zy', c)
    with g.lvl(2):
        for z in (0.020, 0.080, 0.140):
            nut(g, (1.060, 2.614, z), (1, 0, 0), 0.014, col=c)
        boxr(g, 0.965, 1.00, 2.756, 2.776, 0.056, 0.104, c)


def housing_doors(g):
    """Ön ve arka yan kapaklar (menteşe, mandal), üst pahtaki mapalar, alttaki çıplak pabuçlar, burun sacı, arka mandal."""
    # ön kapak
    at, n, M = fr((1.366, 2.211, 0.345), (1.0756, 2.211, 0.637), (1.360, 2.402, 0.345), (0.7, 0, 0.7))
    door(g, at, n, M, [(0.052, 0.008), (0.052, 0.160), (0.066, 0.180), (0.292, 0.268), (0.302, 0.258), (0.302, -0.012), (0.292, -0.020)])
    with g.at(M):
        hinge_line(g, (0.312, -0.010, 0.010), (0.312, 0.256, 0.010), 5, 0.0095)
        boxr(zdrop(g), 0.314, 0.332, -0.010, 0.256, 0.0, 0.006, lvl=1)
        with g.at(Tr(0.092, 0.094, 0.009)):
            latch(g)
    # arka kapak
    at, n, M = fr((1.366, 2.211, -0.076), (1.094, 2.211, -0.493), (1.360, 2.402, -0.076), (0.8, 0, -0.5))
    door(g, at, n, M, [(0.030, 0.034), (0.030, 0.150), (0.046, 0.172), (0.400, 0.290), (0.410, 0.280), (0.410, 0.146), (0.396, 0.134)])
    with g.at(M):
        hinge_line(g, (0.420, 0.150, 0.010), (0.420, 0.278, 0.010), 3, 0.0095)
        with g.at(Tr(0.056, 0.098, 0.009) @ Sc(-1, 1, 1)):
            latch(g)
    # üst pahtaki üç mapa
    nb = Vector((0.158, 0.088, 0)).normalized()
    with g.lvl(1):
        staple(g, tuple(Vector((1.290, 2.528, 0.130)) + nb * 0.001), (0, 0, 1), nb, 0.052, 0.014, r=0.0045)
        for a, b, c_, z in (((1.272, 2.560, 0.345), (1.073, 2.560, 0.637), (1.360, 2.402, 0.345), 0.30), ((1.272, 2.560, -0.076), (1.069, 2.591, -0.481), (1.360, 2.402, -0.076), 0.27)):
            at, n, M = fr(a, b, c_, (1, 1, 0))
            with g.at(M):
                staple(g, (z * 0.72, 0.022, 0.0), (1, 0, 0), (0, 0, 1), 0.052, 0.014, r=0.0045)
        for z in (-0.036, 0.305):             # alt pahtaki iki pabuç (çıplak metal)
            p = Vector((1.366, 2.211, z)).lerp(Vector((1.170, 2.095, z)), 0.42)
            nn = Vector((0.116, -0.196, 0)).normalized()
            with g.at(basis(tuple(p), tuple(nn), (0, 1, 0))):
                boxr(zdrop(g), -0.014, 0.014, -0.014, 0.014, 0.0, 0.016, 0x8A8878, PAINT)
    # burnun yanındaki alt sac
    at, n, M = fr((1.060, 2.254, 0.770), (1.024, 2.282, 1.221), (1.063, 2.447, 0.738), (1, 0, 0))
    door(g, at, n, M, [(0.090, 0.008), (0.090, 0.066), (0.446, 0.044), (0.446, 0.004)], 0.007)
    with g.lvl(2):
        for a, b in ((0.110, 0.022), (0.270, 0.020), (0.428, 0.018)):
            rv(g, at(a, b, 0.007), n, 0.007)
    # arka kutunun mandalı ve tutamağı
    with g.at(basis((1.0605, 2.322, -0.598), (1, 0, 0), (0, 1, 0))), g.lvl(1):
        zd = zdrop(g)
        boxr(zd, -0.020, 0.018, -0.036, 0.034, 0.0, 0.014)
        boxr(zd, -0.012, 0.010, -0.026, 0.022, 0.014, 0.022, 0x8A8878, PAINT, lvl=2)
        boxr(zd, -0.060, -0.044, -0.038, 0.030, 0.0, 0.014)
        nut(g, (-0.052, -0.004, 0.014), (0, 0, 1), 0.016)
    with g.lvl(1):                            # arka yüzün alt kenarında askı ve kablo ucu
        tube(g, [(1.000, 2.114, -0.600), (1.000, 2.050, -0.560), (0.985, 2.020, -0.500), (0.985, 2.075, -0.470)], 0.007, n=6)
        for x in (0.800, 1.000):
            tube(g, [(x, 2.575, -0.606), (x, 2.580, -0.625), (x, 2.540, -0.640)], 0.005, n=5)
    with g.lvl(2):                            # dikişlerdeki cıvata başları
        for z in (-0.55, -0.40):
            nut(g, (1.0605, 2.470, z), (1, 0, 0), 0.014)
    # burun yüzü: iki gömme panel, namlu bileziği
    with g.at(Tr(0, 0, 1.221)):
        for x in (0.790, 1.000):
            with g.lvl(1):
                boxr(zdrop(g), x - 0.021, x + 0.021, 2.292, 2.386, 0.0, 0.010)
                boxr(zdrop(g), x - 0.012, x + 0.012, 2.330, 2.352, 0.010, 0.024)
        lathe(Drop(g, tuple(g.wdir((0, 0, -1)))), (GX, 2.36, 0.0), 'z', [(0.074, 0.0), (0.074, 0.012), (0.066, 0.016), (0.0, 0.016)], n=24)


# ================================================================ namlular (recoil)
def fluted(g, z0, z1, r0, r1, nf=10, dep=0.15, lvl=None, ends=(True, True)):
    """Yivli namlu parçası: nf oluk; uçlarda oluk sıfıra iner."""
    zz = [z0] + ([z0 + 0.030] if ends[0] else []) + ([z1 - 0.030] if ends[1] else []) + [z1]
    rows = []
    for z in zz:
        r = lerp(r0, r1, (z - z0) / (z1 - z0))
        k = 0.0 if (ends[0] and z == z0) or (ends[1] and z == z1) else dep
        row = []
        for i in range(nf):
            a = 2 * math.pi * i / nf
            w = math.pi / nf
            for da, kk in ((-0.62 * w, 0.0), (0.62 * w, 0.0), (0.86 * w, k), (1.14 * w, k)):
                row.append((GX + r * (1 - kk) * math.cos(a + da), 2.36 + r * (1 - kk) * math.sin(a + da), z))
        rows.append(row)
    surf(g, rows, GUN_C, PAINT, closed_u=True, out=lambda p: (p.x - GX, p.y - 2.36, 0), lvl=lvl)


def barrel(g):
    """Namlu (sol): düz dip, yivli gövde, üç kelepçe, iç yanda ölçüm kablosunun borusu, ağızda hız ölçme düzeni."""
    c = (GX, 2.36, 0)
    lathe(g, c, 'z', [(0.0600, 1.190), (0.0600, 1.440), (0.0585, 1.452)], GUN_C, PAINT, n=40)
    R = lambda z: 0.0585 + (0.0365 - 0.0585) * (z - 1.452) / (3.455 - 1.452)
    fluted(g, 1.452, 3.455, R(1.452), R(3.455))      # oluklar kelepçelerin altından kesintisiz geçer
    # kelepçeler
    for z in (1.713, 2.572, 3.353):
        r = R(z) + 0.0095
        lathe(g, c, 'z', [(R(z) - 0.004, z - 0.023), (r, z - 0.021), (r, z + 0.021), (R(z) - 0.004, z + 0.023)], GUN2_C, PAINT, n=20)
        with g.lvl(1):
            for s in (-1, 1):
                boxr(g, GX + s * (r + 0.006) - 0.012, GX + s * (r + 0.006) + 0.012, 2.335, 2.385, z - 0.020, z + 0.020, GUN2_C, PAINT, bev=0.003)
                with g.lvl(2):
                    for zz in (-0.010, 0.010):
                        nut(g, (GX + s * (r + 0.008), 2.385, z + zz), (0, 1, 0), 0.013, col=GUN2_C)
            xt = 0.895 - r - 0.040
            boxr(g, xt - 0.004, GX - r, 2.352, 2.376, z - 0.012, z + 0.012, GUN2_C, PAINT)
            lathe(g, (xt, 2.364, 0), 'z', [(0.012, z - 0.019), (0.021, z - 0.017), (0.021, z + 0.017), (0.012, z + 0.019)], GUN2_C, PAINT, n=12)
    # kablo borusu: konnektör, boru, ince uç
    X = lambda z: GX - R(min(z, 3.455)) - 0.0495
    tube(g, [(X(z), 2.364, z) for z in (1.760, 2.20, 2.572, 3.0, 3.353, 3.60)], 0.0135, GUN_C, PAINT, n=10)
    with g.lvl(1):
        lathe(g, (X(1.66), 2.364, 0), 'z', [(0.008, 1.500), (0.017, 1.505), (0.017, 1.560), (0.022, 1.565), (0.022, 1.690), (0.016, 1.700), (0.014, 1.765)], GUN2_C, PAINT, n=12)
        tube(g, smooth([(X(1.5), 2.364, 1.505), (X(1.5) - 0.006, 2.368, 1.42), (X(1.5) - 0.018, 2.380, 1.32), (X(1.5) - 0.014, 2.392, 1.226)], 3), 0.0055, GUN_C, PAINT, n=6)
        for z in (2.05, 2.92):
            lathe(g, (X(z), 2.364, 0), 'z', [(0.0135, z - 0.020), (0.0175, z - 0.018), (0.0175, z + 0.018), (0.0135, z + 0.020)], GUN2_C, PAINT, n=10)
        tube(g, smooth([(X(3.6), 2.364, 3.600), (X(3.6) + 0.004, 2.372, 3.66), (X(3.6) - 0.006, 2.370, 3.74), (GX - 0.066, 2.362, 3.80)], 3), 0.006, GUN_C, PAINT, n=6)
    # ağız: düz bilezik, delikli koni, iki halka ve dört boyuna çubuk
    lathe(g, c, 'z', [(0.0365, 3.455), (0.0365, 3.545), (0.0430, 3.552), (0.0430, 3.672), (0.0385, 3.684), (0.0350, 3.692), (0.0300, 3.842), (0.0225, 3.846)], GUN_C, PAINT, n=24)
    lathe(g, c, 'z', [(0.0225, 3.846), (0.0215, 3.800), (0.0, 3.700)], BLACK_C, BLACK, n=14, lvl=1)
    with g.lvl(2):
        for k in range(8):
            for j, z in enumerate((3.715, 3.748, 3.781, 3.814)):
                a = 2 * math.pi * (k + 0.5 * (j % 2)) / 8
                r = lerp(0.0350, 0.0300, (z - 3.692) / 0.15) + 0.0006
                n = (math.cos(a), math.sin(a), 0)
                e = (-math.sin(a), math.cos(a), 0)
                quad(g, [(GX + r * n[0] + 0.0068 * (math.cos(t) * e[0]), 2.36 + r * n[1] + 0.0068 * math.cos(t) * e[1], z + 0.0085 * math.sin(t)) for t in [math.pi * i / 3 for i in range(6)]], n, IN_C, BLACK)
    for z in (3.915, 4.175):                  # halkalar: içi açık
        lathe(g, c, 'z', [(0.0385, z - 0.030), (0.0500, z - 0.026), (0.0510, z + 0.022), (0.0455, z + 0.030), (0.0385, z + 0.028), (0.0375, z), (0.0385, z - 0.030)], GUN2_C, PAINT, n=24)
    with g.lvl(1):
        for k in range(4):
            a = k * math.pi / 2
            with g.at(Tr(GX, 2.36, 0) @ Rz(a)):
                boxr(g, 0.0560, 0.0700, -0.0075, 0.0075, 3.735, 4.205, GUN2_C, PAINT, lvl=2)      # ortada yerine L1.serit (build'in sonunda)
                for z in (3.915, 4.175):
                    boxr(g, 0.0480, 0.0745, -0.0130, 0.0130, z - 0.024, z + 0.024, 0x4B4A42, PAINT, bev=0.003)
                boxr(g, 0.0300, 0.0620, -0.0060, 0.0060, 3.735, 3.765, GUN2_C, PAINT)
                with g.lvl(2):
                    for z in (3.915, 4.175):
                        nut(g, (0.0745, 0, z), (1, 0, 0), 0.012, col=GUN2_C)
                    boxr(g, 0.0545, 0.0715, -0.0095, 0.0095, 4.020, 4.050, GUN2_C, PAINT)


# ================================================================ kule (yaw)
YR = 2.795                                   # çatı
ROOF = [(0.732, 1.620), (0.733, 1.300), (0.724, 0.970), (0.710, 0.840), (0.684, 0.745), (0.661, 0.665), (0.650, 0.590), (0.660, -0.157), (0.632, -0.925), (0.632, -0.985)]


def yfs(z):
    """Ön üst eğik levha (çatı kenarından radar yuvasının üstüne)."""
    return YR - (z - 1.620) * (YR - 2.686) / (1.989 - 1.620)


def cut_disc(g, prof, yc, cy=2.36, cz=0.10, n=40):
    """Yan duvardaki yatak kapağı: x ekseninde basamaklı disk, üstü y = yc'de düz kesik. prof: (yarıçap, x) dıştan içe."""
    rows = []
    for r, x in prof:
        al = math.asin(min(1.0, (yc - cy) / r))
        rows.append([(x, cy + r * math.sin(t), cz + r * math.cos(t)) for t in [math.pi - al + (math.pi + 2 * al) * k / n for k in range(n + 1)]])
    c = Vector((0, cy, cz))
    for a, b, (r0, x0), (r1, x1) in zip(rows, rows[1:], prof, prof[1:]):
        d = Vector((r0 - r1, x1 - x0))        # (radyal, x) : halkanın dış yönü
        strip(g, a, b, lambda p, d=d: Vector((d.x, 0, 0)) + Vector((0, p.y - cy, p.z - cz)).normalized() * d.y)
    poly(g, [rows[-1]], (1, 0, 0))
    top = [rows[k][0] for k in range(len(rows))] + [rows[k][-1] for k in range(len(rows) - 1, -1, -1)]
    poly(g, [top], (0, 1, 0))


def turret_body(g):
    up = (0, 1, 0)
    L = [(x, YR, z) for x, z in ROOF]
    poly(g, [L + [mx(p) for p in L[::-1]]], up)
    # ön eğik levha: köşeleri yuvarlak
    fs = [(0.732, 1.620), (0.733, 1.715), (0.722, 1.790), (0.692, 1.870), (0.652, 1.945), (0.616, 1.989)]
    F_ = [(x, yfs(z), z) for x, z in fs]
    poly(g, [F_ + [mx(p) for p in F_[::-1]]], (0, 0.96, 0.28))
    # ön yüz: radarın arkasında sığ yuvarlak yuva
    nf = Vector((0, 0.2, 1.065)).normalized()
    zf = lambda y: 1.989 + (2.686 - y) * 0.200 / 1.065
    hole = [(0.372 * math.cos(t), 2.288 + 0.372 * math.sin(t)) for t in [2 * math.pi * k / 32 for k in range(32)]]
    poly(g, [[(0.616, 2.686, zf(2.686)), (-0.616, 2.686, zf(2.686)), (-0.424, 1.621, zf(1.621)), (0.424, 1.621, zf(1.621))], [(x, y, zf(y)) for x, y in hole]], tuple(nf))
    hc = hole + hole[:1]
    strip(g, [(x, y, zf(y)) for x, y in hc], [(x, y, 1.950) for x, y in hc], lambda p: (-p.x, 2.288 - p.y, 0))
    poly(g, [[(x, y, 1.950) for x, y in hole]], (0, 0, 1))
    for s in sides(g):
        # yanak: yan duvarın önünden ön yüzün eğik kenarına kıvrılan levha
        rows = []
        for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            a = Vector((0.733, yfs(1.715), 1.715)).lerp(Vector((0.731, 1.940, 1.700)), t)
            b = Vector((0.667, yfs(1.835), 1.835)).lerp(Vector((0.668, 1.874, 1.802)), t)
            m = Vector((0.643, yfs(1.930), 1.925)).lerp(Vector((0.550, 1.750, 2.000)), t)
            f = Vector((0.616, 2.686, 1.989)).lerp(Vector((0.424, 1.621, 2.189)), t)
            rows.append((a, b, m, f))
        surf(g, [(r[0], r[1]) for r in rows], out=((0, 2.2, 0), (0.85, 0, 0.5)))
        surf(g, [(r[1], r[2], r[3]) for r in rows], out=((0, 2.2, 0), (0.8, 0, 0.6)))
        with g.lvl(1):
            weld(g, [tuple(r[1] + Vector((0.001, 0, 0.0005))) for r in rows], r=0.005)
            weld(g, [tuple(r[3] + Vector((0.001, 0, 0.0005))) for r in rows], r=0.006)
        # yan duvar
        W = ROOF[:]
        W[0] = (0.732, 1.700)
        R_ = ROOF[1:-2] + [(0.6493, -0.450)] + ROOF[-2:]
        top = [(0.733, yfs(1.715), 1.715), (0.732, YR, 1.620)] + [(x, YR, z) for x, z in R_]
        yb = lambda z: 1.90 if z > 0.70 else (1.60 if z > -0.45 else lerp(1.60, 1.755, min(1.0, (-0.45 - z) / 0.45)))
        bot = [(0.731, 1.940, 1.700), (0.732, 1.90, 1.620)] + [(x, yb(z), z) for x, z in R_]
        strip(g, top, bot, (1, 0, 0))
        # arka kısmın altı (taret halkasından geriye yükselir)
        quad(g, [(0.0, 1.60, -0.45), (0.6493, 1.60, -0.45), (0.632, 1.755, -0.925), (0.0, 1.755, -0.925)], (0, -1, 0), lvl=1)
        # yan duvardaki sabit yuvarlak yatak kapağı ve çember
        cut_disc(g, [(0.600, 0.640), (0.600, 0.700), (0.587, 0.713), (0.522, 0.713), (0.507, 0.694)], 2.575)
        with g.lvl(1):
            a = [math.radians(d) for d in range(205, 350, 12)]
            rows = [[(0.672 - 0.012 * math.cos(u), 2.36 + (0.655 + 0.012 * math.sin(u)) * math.sin(t), 0.10 + (0.655 + 0.012 * math.sin(u)) * math.cos(t)) for u in [2 * math.pi * k / 6 for k in range(6)]] for t in a]
            surf(g, rows, closed_u=True, out=lambda p: p - Vector((0.672, 2.36 + 0.655 * (p.y - 2.36) / max(1e-6, math.hypot(p.y - 2.36, p.z - 0.10)), 0.10 + 0.655 * (p.z - 0.10) / max(1e-6, math.hypot(p.y - 2.36, p.z - 0.10)))))
            for z, y, r in ((-0.400, 1.700, 0.050), (-0.560, 1.745, 0.062)):
                lathe_sec(g, (0, y, z), 'x', [(r, 0.640), (r, 0.668), (r * 0.80, 0.672), (r * 0.78, 0.660), (0.0, 0.660)], 18)
    with g.lvl(1):                            # çatının dikişi, ön kenar kaynağı
        weld(g, [(-0.655, YR, -0.330), (0.655, YR, -0.330)], r=0.005)
        weld(g, [(-0.730, YR - 0.001, 1.620), (0.730, YR - 0.001, 1.620)], r=0.006)


def chin(g):
    """Ön alttaki tekne: kule yanaklarından dolanan alçak duvar; altını geriye alçalan, hafif şişkin karın keser (köşeleri yuvarlak görünür).
    Üstünde ince tabla ve izleme radarının U oyuklu beşiği."""
    N = 32
    T = [math.pi * k / N for k in range(N + 1)]
    pw = lambda v, p: math.copysign(abs(v) ** p, v)
    yb = lambda z: float(np.interp(z, (2.186, 2.25, 2.380, 2.428, 2.518, 2.610, 2.712), (1.583, 1.604, 1.654, 1.684, 1.721, 1.746, 1.748)))
    yc = lambda z: float(np.interp(z, (2.186, 2.322, 2.712), (1.583, 1.617, 1.741)))
    tp = [(0.441, 2.150)] + [(0.436 * math.cos(t), 2.272 + 0.436 * math.sin(t)) for t in T] + [(-0.441, 2.150)]
    bt = [(0.398, 2.186)] + [(0.392 * pw(math.cos(t), 0.85), 2.264 + 0.440 * abs(math.sin(t)) ** 0.85) for t in T] + [(-0.398, 2.186)]
    Y1, Y2 = 1.838, 1.866
    bot = [(x, yb(z), z) for x, z in bt]
    surf(g, [[(x, Y1, z) for x, z in tp], bot], out=((0, 1.78, 2.05), None))
    rows = []                                 # karın: ortası kenarlarından biraz alçak
    for k in range(len(bt) // 2 + 1):
        x, z = abs(bt[k][0]), bt[k][1]
        w = min(1.0, x / 0.25)
        rows.append([(x * u, yb(z) - (yb(z) - yc(z)) * w * (1 - u * u), z) for u in (1, 0.75, 0.4, 0, -0.4, -0.75, -1)])
    surf(g, rows, out=lambda p: (0, -1, 0.2))
    lp = [(0.360, 2.150)] + [(max(-0.360, min(0.360, 0.429 * math.cos(t))), 2.272 + 0.426 * math.sin(t)) for t in T] + [(-0.360, 2.150)]
    strip(g, [(x, Y1, z) for x, z in tp], [(x, Y1, z) for x, z in lp], (0, 1, 0))
    lq = [(x * 0.988, z - 0.005 * (z > 2.3)) for x, z in lp]
    surf(g, [[(x, Y1, z) for x, z in lp], [(x, Y2 - 0.006, z) for x, z in lp], [(x, Y2, z) for x, z in lq]], out=((0, 1.80, 2.30), None))
    poly(g, [[(x, Y2, z) for x, z in lq]], (0, 1, 0))
    with g.lvl(1):
        weld(g, [(x * 1.004, y - 0.001, z + 0.002) for x, y, z in bot[1:-1]], r=0.005)
        with g.at(basis((0, yc(2.50) + 0.001, 2.50), (0, -0.957, 0.291), (0, 0.291, 0.957))):
            lathe_sec(g, (0, 0, 0), 'z', [(0.126, 0.0), (0.126, 0.005), (0.119, 0.007), (0.0, 0.007)], 26)
    # beşik: iki yanak, önde U oyuklu levha (oyuğun dibi tablanın üstü)
    zf = 2.482
    U = [(0.310, 2.215), (0.306, 2.072), (0.285, 2.007), (0.243, 1.945), (0.195, 1.908), (0.145, 1.882), (0.105, Y2)]
    for s in sides(g):
        pr = [(2.060, Y2), (2.476, Y2), (2.476, 1.970), (2.452, 2.060), (2.455, 2.200), (2.440, 2.330), (2.390, 2.440), (2.310, 2.470), (2.230, 2.440), (2.190, 2.330), (2.150, 2.10)]
        plate(g, pr, [], 0.292, 0.340, 'zy')
        poly(g, [[(0.105, Y2, zf), (0.350, Y2, zf), (0.350, 2.215, zf)] + [(x, y, zf) for x, y in U[:-1]]], (0, 0, 1))
        strip(g, [(x, y, zf) for x, y in U], [(x, y, zf - 0.030) for x, y in U], lambda p: (-p.x, 2.35 - p.y, 0))
        quad(g, [(0.350, Y2, zf), (0.350, 2.215, zf), (0.350, 2.215, zf - 0.030), (0.350, Y2, zf - 0.030)], (1, 0, 0), lvl=1)
        with g.lvl(1):                        # yanağın dışındaki ince sac ve cıvataları
            slab(g, rrect(2.215, 1.880, 2.395, 2.040, 0.012, 2), 0.008, lambda z, y, h: (0.340 + h, y, z), (1, 0, 0))
        with g.lvl(2):
            for z in (2.235, 2.375):
                for y in (1.900, 2.020):
                    rv(g, (0.348, y, z), (1, 0, 0), 0.007)


def lip_and_ring(g):
    """Kulenin dönen alt eteği ve taret halkası. Eteğin ön kenarı iki yanda ayrı: sağda sürücü kapağının yatağı için girintili (iki görselden)."""
    cyl(Drop(g, (0, 1, 0), (0, -1, 0)), (0, 1.572, 0), 1.010, 0.060, 'y', 0x26231B, n=48)
    a = [(1.140, 0.180), (1.200, 0.342), (1.262, 0.700), (1.410, 0.980)]
    Pl = a + [(1.400, 1.275), (1.374, 1.410), (1.264, 1.519), (1.071, 1.762), (0.876, 1.983), (0.546, 2.113), (0.463, 2.148), (0.398, 2.186)]
    Pr = a + [(1.395, 1.275), (1.328, 1.462), (1.226, 1.722), (1.054, 1.782), (0.944, 1.857), (0.846, 1.938), (0.760, 2.003), (0.712, 2.133), (0.517, 2.140), (0.398, 2.186)]
    P = Pl + [(-x, z) for x, z in Pr[::-1]]
    back = [(-1.03 * math.cos(t), 1.03 * math.sin(-t)) for t in [math.radians(a) for a in range(0, 181, 15)]]
    ring = P + [(x, z) for x, z in back if z < 0.10]
    poly(g, [[(x, 1.6005, z) for x, z in ring]], (0, 1, 0))
    poly(g, [[(x, 1.586, z) for x, z in ring]], (0, -1, 0), 0x2E2A1F)
    rc = ring + ring[:1]
    strip(g, [(x, 1.6005, z) for x, z in rc], [(x, 1.586, z) for x, z in rc], lambda p: (p.x, 0, p.z))
    with g.lvl(2):                            # üstündeki gömme cıvata başları
        for x, z in ((-1.166, 1.481), (-0.827, 1.897), (-0.640, 2.021), (0.631, 2.030), (0.812, 1.906), (1.160, 1.484)):
            lathe(down(g), (x, 1.6005, z), 'y', [(0.013, 0.0), (0.011, 0.003), (0.0, 0.003)], 0x211C14, n=8)
    for s in sides(g):
        with g.lvl(1):                        # eteğin altındaki conta pabuçları
            for x, z in ((1.205, 0.420), (1.345, 1.120), (1.000, 1.690)):
                boxr(g, x - 0.030, x - 0.010, 1.560, 1.588, z - 0.014, z + 0.014, 0x2E2A1F)
                boxr(g, x - 0.055, x - 0.004, 1.573, 1.588, z + 0.020, z + 0.075, 0x2E2A1F)


def shoulder(g):
    """Omuz (sol; aynalanır): eğik yan duvar, ön levha, arkaya inen kaymaz levha, raf, sis tüpleri, küçük donanım."""
    T1, T2 = (1.100, 2.018, 0.549), (1.100, 2.018, 1.030)
    F1, F2 = (1.143, 1.940, 1.147), (0.731, 1.940, 1.744)
    W1, W2 = (1.255, 1.730, 0.288), (1.255, 1.730, 0.985)
    B1, B2, B3 = (1.262, 1.600, 0.171), (1.265, 1.600, 0.972), (0.424, 1.600, 2.190)
    M1, M2 = (1.262, 1.644, 0.211), (1.265, 1.600, 0.972)
    c = (0.9, 1.75, 0.9)
    poly(g, [[(0.66, 2.018, 0.549), T1, T2, (0.735, 2.018, 1.030)]], (0, 1, 0))
    poly(g, [[T2, F1, F2, (0.732, 1.965, 1.50), (0.735, 2.018, 1.030)]], (0, 1, 0.2))
    poly(g, [[T1, W1, W2, F1, T2]], (1, 0.5, 0))
    poly(g, [[W1, M1, B1, B2, W2]], (1, 0, 0))
    poly(g, [[F1, W2, B2, B3, (0.424, 1.621, 2.1885), (0.668, 1.874, 1.802 + 0.015), F2]], (0.82, 0, 0.57))
    # arkaya inen eğik levha: kenarı dışa taşan kalın sac
    e0, e1 = Vector((0, 2.018, 0.549)), Vector((0, 1.600, 0.173))
    n = Vector((0, 0.376, -0.418)).normalized()
    x0t, x0b, x1t, x1b = 0.66, 0.66, 1.118, 1.278
    t = 0.022
    F = [Vector((x0t, e0.y, e0.z)), Vector((x1t, e0.y, e0.z)), Vector((x1b, e1.y, e1.z)), Vector((x0b, e1.y, e1.z))]
    Ft = [p + n * t for p in F]
    poly(g, [Ft], tuple(n), 0x3A3528)
    for a, b in ((0, 1), (1, 2)):
        quad(g, [F[a], F[b], Ft[b], Ft[a]], (0, 1, 0.5) if a == 0 else (1, 0.5, 0))
    with g.lvl(1):
        poly(g, [[F[1], F[2], F[2] - Vector((0.03, 0, 0)), F[1] - Vector((0.03, 0, 0))]], tuple(-n))
        weld(g, [(1.101, 2.018, 1.030), (1.256, 1.730, 0.986), (1.266, 1.600, 0.973)], r=0.005)
        weld(g, [(1.144, 1.940, 1.148), (1.256, 1.732, 0.988)], r=0.004)
        weld(g, [(1.256, 1.730, 0.300), (1.256, 1.730, 0.985)], r=0.005)
        weld(g, [(0.740, 1.940, 1.733), (1.143, 1.940, 1.148)], r=0.005)
        # yan duvardaki düşey dikiş
        weld(g, [(1.101, 2.018, 0.690), (1.256, 1.730, 0.690), (1.263, 1.602, 0.690)], r=0.0045)
        # duvarla tavanın birleştiği köşedeki sac
        boxr(down(g), 0.665, 0.700, 2.018, 2.040, 0.60, 1.00)
    # ön levhadaki çerçeveli kapak ve yuvarlak cıvata
    at, n_, M = fr((0.731, 1.940, 1.744), (1.143, 1.940, 1.147), (0.731, 1.60, 1.744), (0.82, 0, 0.57))
    with g.at(M):
        slab(g, [(0.040, 0.026), (0.322, 0.026), (0.322, 0.222), (0.040, 0.222)], 0.006, lambda a, b, h: (a, b, h), (0, 0, 1))
        zd = zdrop(g)
        for a0, a1, b0, b1 in ((0.018, 0.048, 0.016, 0.240), (0.048, 0.350, 0.006, 0.026), (0.048, 0.330, 0.214, 0.240), (0.318, 0.340, 0.026, 0.214)):
            boxr(zd, a0, a1, b0, b1, 0.0, 0.020, lvl=1)
        with g.lvl(1):                        # çekme halkası
            torus(g, (0.120, 0.140, 0.034), 'x', 0.020, 0.0035, n=10, m=5)
            boxr(zd, 0.108, 0.132, 0.114, 0.128, 0.0, 0.022)
        lathe(zd, (0.287, 0.095, 0.008), 'z', [(0.040, 0.0), (0.040, 0.008), (0.030, 0.012), (0.027, 0.006), (0.016, 0.008), (0.012, 0.022), (0.0, 0.024)], n=16, lvl=1)
    shelf(g)
    # raf altındaki iki üçgen destek
    with g.lvl(1):
        for A3, B3_, C3 in (((1.258, 1.872, 0.985), (1.336, 1.872, 1.088), (1.258, 1.777, 0.985)), ((0.940, 1.872, 1.434), (1.054, 1.872, 1.512), (0.940, 1.787, 1.434))):
            A3, B3_, C3 = Vector(A3), Vector(B3_), Vector(C3)
            p = (B3_ - A3).cross(C3 - A3).normalized() * 0.005
            for sg in (1, -1):
                poly(g, [[q + p * sg for q in (A3, B3_, C3)]], tuple(p * sg))
            strip(g, [B3_ + p, C3 + p], [B3_ - p, C3 - p], (0.6, -1, 0.4))
    # kayış kutusu: yan duvarda içi koyu çerçeve, içinde katlı kayış
    dw = Vector((1.255 - 1.100, 1.730 - 2.018, 0)).normalized()
    nw = Vector((-dw.y, dw.x, 0))
    p0 = Vector((1.100, 2.018, 0))
    at2 = lambda z, d_, h: tuple(p0 + dw * d_ + nw * h + Vector((0, 0, z)))
    z0, z1, d0, d1, h = 0.862, 0.998, 0.140, 0.352, 0.062
    with g.lvl(1):
        for (za, zb_) in ((z0, z0 + 0.012), (z1 - 0.012, z1)):
            hexa(g, [at2(za, d0, -0.005), at2(zb_, d0, -0.005), at2(zb_, d1, -0.005), at2(za, d1, -0.005), at2(za, d0, h), at2(zb_, d0, h), at2(zb_, d1, h), at2(za, d1, h)])
        hexa(g, [at2(z0 - 0.004, d1 - 0.004, -0.005), at2(z1 + 0.004, d1 - 0.004, -0.005), at2(z1 + 0.004, d1 + 0.018, -0.005), at2(z0 - 0.004, d1 + 0.018, -0.005), at2(z0 - 0.004, d1 - 0.004, h + 0.014), at2(z1 + 0.004, d1 - 0.004, h + 0.014), at2(z1 + 0.004, d1 + 0.018, h + 0.014), at2(z0 - 0.004, d1 + 0.018, h + 0.014)])
        quad(g, [at2(z0, d0, 0.002), at2(z1, d0, 0.002), at2(z1, d1, 0.002), at2(z0, d1, 0.002)], tuple(nw), IN_C, BLACK)
        loft(g, [[at2(z0 + 0.016, d, 0.010), at2(z0 + 0.016, d, k), at2(z0 + 0.030, d, k + 0.010), at2(z0 + 0.050, d, k + 0.008), at2(z0 + 0.060, d, k - 0.006), at2(z0 + 0.060, d, 0.010)] for d, k in ((d0 + 0.006, 0.040), (d0 + 0.05, 0.056), (d1 - 0.05, 0.060), (d1 - 0.006, 0.052))], 0x6A6350, WOOD)
    with g.lvl(2):
        nut(g, at2((z0 + z1) / 2, d1 + 0.018 + 0.001, h * 0.6), tuple(dw), 0.018)


def shelf(g):
    """Sis bombaatar rafı: kalın kenarlı sac, dört takoz ve eğik tüp, üstte oyuklu örtü sacı, pencereli dikme."""
    yt, yb = 1.916, 1.870
    O = [(1.344, 1.110), (1.344, 1.246), (1.253, 1.455), (1.170, 1.623), (1.076, 1.759), (1.004, 1.687), (1.080, 1.245), (1.135, 1.110)]
    poly(g, [[(x, yt, z) for x, z in O]], (0, 1, 0))
    poly(g, [[(x, yt - 0.008, z) for x, z in O]], (0, -1, 0), 0x2E2A1F)
    oc = O + O[:1]
    strip(g, [(x, yt, z) for x, z in O[:6]], [(x, yb, z) for x, z in O[:6]], lambda p: (p.x - 1.0, 0, p.z - 1.0))
    O_ = [(1.130 + (x - 1.130) * 0.945, 1.300 + (z - 1.300) * 0.970) for x, z in O[:6]]
    strip(g, [(x, yt - 0.006, z) for x, z in O_], [(x, yb, z) for x, z in O_], lambda p: (1.0 - p.x, 0, 1.0 - p.z), 0x2E2A1F, lvl=1)
    with g.lvl(1):
        strip(g, [(x, yb, z) for x, z in O[:6]], [(x, yb, z) for x, z in O_], (0, -1, 0))
    TUB = [((1.318, 2.130, 1.112), 30, 45), ((1.290, 2.122, 1.318), 27, 44), ((1.190, 2.116, 1.515), 10, 44), ((1.073, 2.112, 1.671), 3, 43)]
    for (c, az, el) in TUB:
        a, e = math.radians(az), math.radians(el)
        h = Vector((math.sin(a), 0, math.cos(a)))
        u = h * math.cos(e) + Vector((0, 1, 0)) * math.sin(e)
        side = Vector((h.z, 0, -h.x))
        m = Vector(c)
        b = m - u * 0.119
        with g.at(basis(tuple(b), tuple(u), (0, 1, 0))):
            lathe(g, (0, 0, 0), 'z', [(0.0450, -0.006), (0.0450, 0.108), (0.0475, 0.110), (0.0475, 0.119), (0.0405, 0.119), (0.0395, 0.100)], n=20)
            lathe_sec(g, (0, 0, 0), 'z', [(0.0395, 0.100), (0.0390, 0.030), (0.0, 0.030)], 16, col=0x1D1B15, cls=BLACK)
            with g.lvl(2):
                lathe(g, (0, 0, 0), 'z', [(0.0450, 0.010), (0.0468, 0.012), (0.0468, 0.018), (0.0450, 0.020)], n=20)
        # takoz: tüpe dik eğik yüz, dudak, yan saclar
        w = 0.050
        t = -h * math.sin(e) + Vector((0, 1, 0)) * math.cos(e)      # yüz boyunca yukarı-geri
        top = b + t * 0.040
        q = (top.y - (yt + 0.036)) / t.y
        lip = top - t * q
        foot = Vector((lip.x, yt, lip.z))
        tb = top - u * 0.062                  # takoz eğik duran kalın bir sac kutu: arka yüzü ön yüze koşut
        back = tb - t * ((tb.y - yt) / t.y)
        for sg in (-1, 1):
            k = side * w * sg
            poly(g, [[top + k, lip + k, foot + k, back + k, tb + k]], tuple(side * sg))
        quad(g, [top - side * w, top + side * w, lip + side * w, lip - side * w], tuple(u), 0x5D5543)
        quad(g, [lip - side * w, lip + side * w, foot + side * w, foot - side * w], tuple(h), 0x5D5543)
        quad(g, [tb - side * w, tb + side * w, back + side * w, back - side * w], tuple(-u))
        quad(g, [tb - side * w, tb + side * w, top + side * w, top - side * w], tuple(t))
        with g.lvl(1):                        # yandaki küçük kilit dili
            p = b + side * 0.052 + Vector((0, 0.004, 0))
            box(g, tuple(p), (0.012, 0.036, 0.016), M=Ry(a))
    # örtü sacı: iki tüp için oyuklu
    o1 = [(1.308, 1.030), (1.262, 1.046), (1.240, 1.082), (1.246, 1.124), (1.276, 1.148), (1.320, 1.150)]
    o2 = [(1.348, 1.285), (1.300, 1.282), (1.262, 1.300), (1.232, 1.330), (1.218, 1.352)]
    C_ = [(1.117, 0.930), (1.304, 0.930), (1.350, 1.010)] + o1 + [(1.352, 1.170)] + o2 + [(1.186, 1.352), (1.111, 1.266)]
    poly(g, [[(x, 2.168, z) for x, z in C_]], (0, 1, 0))
    poly(g, [[(x, 2.160, z) for x, z in C_]], (0, -1, 0), 0x2E2A1F)
    cc = Vector((1.18, 0, 1.12))
    al_ = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(C_, C_[1:] + C_[:1]))
    for a, b in zip(C_, C_[1:] + C_[:1]):
        quad(g, [(a[0], 2.168, a[1]), (b[0], 2.168, b[1]), (b[0], 2.160, b[1]), (a[0], 2.160, a[1])], ((b[1] - a[1]) * (1 if al_ > 0 else -1), 0, (a[0] - b[0]) * (1 if al_ > 0 else -1)), lvl=1)
    with g.lvl(1):
        quad(g, [(1.114, 2.160, 0.935), (1.109, 2.160, 1.262), (1.109, 2.066, 1.262), (1.114, 2.018, 0.935)], (-1, 0, 0))
        quad(g, [(1.118, 2.160, 0.935), (1.113, 2.160, 1.262), (1.113, 2.066, 1.262), (1.118, 2.018, 0.935)], (1, 0, 0))
        quad(g, [(1.112, 2.160, 1.266), (1.186, 2.160, 1.350), (1.180, 2.072, 1.342), (1.112, 2.072, 1.262)], (-0.6, 0, 0.7))
        quad(g, [(1.114, 2.160, 1.262), (1.188, 2.160, 1.346), (1.182, 2.072, 1.338), (1.114, 2.072, 1.258)], (0.6, 0, -0.7))
    # pencereli dikme
    plate(g, [(0.925, 1.983), (1.035, 1.983), (1.035, 2.167), (0.925, 2.167)], [[(0.956, 2.010), (1.016, 2.010), (1.016, 2.136), (0.956, 2.136)]], 1.148, 1.158, 'zy')
    with g.lvl(1):
        boxr(g, 1.098, 1.166, 1.985, 1.999, 0.845, 1.040)
        boxr(g, 1.100, 1.160, 2.000, 2.018, 0.860, 0.900)


def cup(g):
    """Yalnız sağ omuzda: koni ayaklı küçük anten yuvası ve iki kısa pim."""
    c = Vector((1.205, 1.868, 0.535))
    with g.lvl(1):
        dw = Vector((1.255 - 1.100, 1.730 - 2.018, 0)).normalized()
        nw = Vector((-dw.y, dw.x, 0))
        M = Matrix.Identity(4)
        M.col[0][:3], M.col[1][:3], M.col[2][:3], M.col[3][:3] = Vector((0, 0, 1)), -dw, nw, Vector((1.100, 2.018, 0.560)) + dw * 0.100
        with g.at(M):
            pts = [(-0.075, -0.075), (0.075, -0.075), (0.075, 0.020)] + [(0.075 * math.cos(t), 0.020 + 0.055 * math.sin(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(-0.075, 0.020)]
            slab(g, pts, 0.008, lambda a, b, h: (a, b, h), (0, 0, 1))
        loft(g, [[(c.x + r * math.sin(t), y, c.z + r * math.cos(t)) for t in [2 * math.pi * k / 14 for k in range(14)]] for r, y in ((0.0705, 1.886), (0.0705, 1.868), (0.060, 1.862), (0.052, 1.815), (0.030, 1.762), (0.012, 1.746))])
        for z in (-0.026, 0.026):
            cyl(down(g), (c.x, 1.908, c.z + z), 0.015, 0.046, 'y', n=10)
    with g.lvl(2):
        for z in (-0.026, 0.026):
            cyl(down(g), (c.x, 1.934, c.z + z), 0.011, 0.008, 'y', n=8)


# ================================================================ kulenin arkası
def rear_blocks(g):
    """Arkada iki elektronik dolabı, aralarında radar boynunun yuvası, altta kapaklı sandık."""
    zt, zc, yc_ = -1.368, -1.441, 2.740      # üst arka kenar; pahın altı
    zr = lambda y: zc - (yc_ - y) * 0.115     # arka yüz hafifçe geriye yatık
    for s in sides(g):
        # dolap: üst, arka yüz (üstte pah), iç yan, dış yan
        xo, xi = 0.600, 0.250
        yt = 2.806
        poly(g, [[(xi, yt, -1.000), (xo, yt, -1.000), (xo, yt, zt), (xi, yt, zt)]], (0, 1, 0))
        quad(g, [(xi, yt, zt), (xo, yt, zt), (xo, yc_, zc), (xi, yc_, zc)], (0, 0.7, -0.7), 0x3A372C)
        poly(g, [[(xo, yt, -1.000), (xo, yt, zt), (xo, yc_, zc), (xo, 1.800, zr(1.80)), (xo, 1.765, -1.000)]], (1, 0, 0))
        poly(g, [[(xi, yt, -1.000), (xi, yt, zt), (xi, yc_, zc), (xi, 2.348, zr(2.348)), (xi, 2.348, -1.000)]], (-1, 0, 0), 0x211E17)
        quad(g, [(xi, yt, -1.000), (xo, yt, -1.000), (xo, YR - 0.03, -1.000), (xi, YR - 0.03, -1.000)], (0, 0, 1))
        # çatının arka kenarı ile dolap arasındaki dar boşluk
        quad(g, [(xi, YR - 0.03, -0.980), (xo, YR - 0.03, -0.980), (xo, YR - 0.03, -1.000), (xi, YR - 0.03, -1.000)], (0, 1, 0), IN_C, BLACK, lvl=1)
        quad(g, [(xi, YR, -0.985), (xo, YR, -0.985), (xo, YR - 0.03, -0.985), (xi, YR - 0.03, -0.985)], (0, 0, -1), lvl=1)
        poly(g, [[(0.632, YR, -0.985), (0.632, 1.755, -0.985), (xo, 1.765, -0.985), (xo, YR, -0.985)]], (0, 0, -1))
        with g.lvl(1):
            weld(g, [(xi + 0.01, yc_, zc - 0.001), (xo, yc_, zc - 0.001)], r=0.005)
            lathe(Drop(g, (0, 0, 1)), (0.527, 2.690, zr(2.69) + 0.002), 'z', [(0.024, 0.0), (0.024, -0.010), (0.019, -0.015), (0.013, -0.015), (0.011, -0.007), (0.0, -0.007)], n=14)
            # yandaki düşey boru ve kelepçeler
            tube(g, [(0.618, 2.700, zt - 0.020), (0.618, 2.20, zt - 0.060), (0.618, 1.90, zt - 0.090)], 0.012, None, PAINT, n=7)
            for y in (2.62, 2.30, 2.06, 1.94):
                zz = zt - 0.020 - (2.70 - y) * 0.085
                boxr(g, 0.598, 0.636, y - 0.022, y + 0.022, zz - 0.020, zz + 0.020)
    # arka yüz: U boşluklu levha
    U = [(0.250, yc_), (0.250, 2.348), (0.120, 2.228), (-0.120, 2.228), (-0.250, 2.348), (-0.250, yc_)]
    poly(g, [[(0.600, yc_, zc), (0.600, 1.800, zr(1.80)), (-0.600, 1.800, zr(1.80)), (-0.600, yc_, zc)] + [(x, y, zr(y)) for x, y in U[::-1]]], (0, 0, -1))
    V_ = [(x, y) for x, y in U[1:5]]
    strip(g, [(x, y, zr(y)) for x, y in V_], [(x, y, -0.985) for x, y in V_], (0, 1, 0), 0x211E17)
    poly(g, [[(0.250, 2.795, -0.985), (-0.250, 2.795, -0.985)] + [(x, y, -0.985) for x, y in ((-0.250, 2.348), (-0.120, 2.228), (0.120, 2.228), (0.250, 2.348))]], (0, 0, -1), 0x1B1913)
    with g.lvl(1):                            # sağ dolabın üstündeki ince pim ve halkası
        lathe(down(g), (-0.318, 2.806, -1.087), 'y', [(0.034, 0.0), (0.034, 0.004), (0.030, 0.008), (0.016, 0.009), (0.015, 0.016), (0.0095, 0.018), (0.0090, 0.112), (0.0, 0.114)], n=12)
        lathe(Drop(g, (0, 0, 1)), (-0.345, 2.625, zr(2.625) + 0.002), 'z', [(0.027, 0.0), (0.027, -0.006), (0.021, -0.010), (0.015, -0.008), (0.013, -0.018), (0.0, -0.018)], n=12)
    z = zr(2.0)
    # alttaki sandık: sol yarısı yüksek, sağ yarısı alçak
    zl = -1.572
    for x0, x1, yt in ((0.255, 0.580, 2.355), (-0.548, 0.255, 2.178)):
        boxr(Drop(g, (0, 0, 1)), x0, x1, 1.835, yt, zl, z, bev=0.008)
    hexa(g, [(-0.590, 1.800, -0.985), (0.590, 1.800, -0.985), (0.590, 1.800, zl + 0.012), (-0.590, 1.800, zl + 0.012), (-0.586, 1.836, -0.985), (0.586, 1.836, -0.985), (0.586, 1.836, zl - 0.006), (-0.586, 1.836, zl - 0.006)])
    with g.lvl(1):
        boxr(Drop(g, (0, 0, 1)), 0.372, 0.405, 1.845, 2.380, zl - 0.014, zl)          # kilit çıtası
        boxr(Drop(g, (0, 0, 1)), 0.360, 0.418, 2.325, 2.372, zl - 0.024, zl)
        boxr(Drop(g, (0, 0, 1)), 0.354, 0.424, 2.205, 2.225, zl - 0.022, zl)
        boxr(Drop(g, (0, 0, 1)), -0.345, -0.322, 1.845, 2.200, zl - 0.012, zl)
        slab(g, [(-0.360, 1.872), (-0.535, 1.872), (-0.535, 2.158), (-0.360, 2.158)], 0.012, lambda x, y, h: (x, y, zl - h), (0, 0, -1))
        for (cx, cy, an) in ((0.272, 2.010, -0.20), (-0.110, 2.056, -0.12)):       # eğik duran iki küçük kapak
            with g.at(Tr(cx, cy, zl) @ Ry(math.pi) @ Rz(an)):
                slab(g, [(-0.112, -0.082), (0.112, -0.082), (0.112, 0.082), (-0.112, 0.082)], 0.010, lambda a, b, h: (a, b, h), (0, 0, 1))
                slab(g, [(-0.100, -0.070), (0.100, -0.070), (0.100, 0.070), (-0.100, 0.070)], 0.014, lambda a, b, h: (a, b, h), (0, 0, 1))
                with g.lvl(2):
                    lathe(zdrop(g), (0.045, -0.108, 0.0), 'z', [(0.020, 0.0), (0.020, 0.008), (0.012, 0.012), (0.0, 0.012)], n=8)
        slab(g, rrect(-0.478, 2.245, -0.305, 2.462, 0.012, 2), 0.010, lambda x, y, h: (x, y, zr(y) - h), (0, 0, -1))
        slab(g, rrect(-0.466, 2.258, -0.318, 2.450, 0.010, 2), 0.014, lambda x, y, h: (x, y, zr(y) - h), (0, 0, -1))
        for s in (1, -1):                     # yol kilidi: sandığın altından inen iki kulak, aralarında bağ sacı
            for x in (0.640, 0.420):
                plate(g, [(-1.400, 1.800), (-1.572, 1.800), (-1.655, 1.772), (-1.662, 1.742), (-1.560, 1.738), (-1.460, 1.752)], [], s * x - 0.006, s * x + 0.006, 'zy')
            boxr(g, s * 0.414, s * 0.646, 1.784, 1.800, -1.560, -1.470)
        for s in (1, -1):                     # alttaki iki ayak
            boxr(g, s * 0.520, s * 0.600, 1.765, 1.800, -1.18, -1.02)
    with g.lvl(2):
        nut_line(g, (-0.545, 1.825, zl - 0.006), (0.545, 1.825, zl - 0.006), 7, (0, 0, -1), 0.016)


def rear_side_right(g):
    """Sağ arka yan (aynalı çerçevede, +x dışa): fan gövdesi, tarak ızgaralar, mapa, mandallar, yan kutu."""
    cy, cz = 2.634, -1.235
    R = 0.168
    arc = [(cz + R * math.cos(t), cy + R * math.sin(t)) for t in [math.radians(a) for a in range(-52, 118, 10)]]
    out = [(-1.168, 2.450)] + arc + [(-1.395, 2.765), (-1.452, 2.705), (-1.452, 2.450)]
    x1 = 0.714
    plate(Drop(g, tuple(g.wdir((-1, 0, 0)))), out, [], 0.600, x1, 'zy')
    lathe(Drop(g, tuple(g.wdir((-1, 0, 0)))), (0, cy, cz), 'x', [(0.152, x1), (0.152, x1 + 0.006), (0.136, x1 + 0.008), (0.136, x1 + 0.016), (0.130, x1 + 0.022), (0.0, x1 + 0.022)], n=36)
    with g.lvl(1):
        for k in range(14):                   # alt tarak ızgara
            z = -1.448 + k * 0.0212
            boxr(g, 0.660, 0.717, 2.402, 2.450, z - 0.0045, z + 0.0045)
        quad(g, [(0.662, 2.404, -1.455), (0.662, 2.450, -1.455), (0.662, 2.450, -1.160), (0.662, 2.404, -1.160)], (1, 0, 0), IN_C, BLACK)
        boxr(g, 0.640, 0.721, 2.392, 2.404, -1.460, -1.158)
        lug(g, (0.660, 2.868, -1.318), (1, 0, 0), (0, -1, 0), 0.047, 0.024, 0.016, 0.10)
    # alt başlık: yuvarlak köşeli kutu, dört cıvata, tarak
    zz0, zz1 = -1.378, -1.122
    h = [(zz0, 2.205), (zz0, 2.300), (zz0 + 0.040, 2.338), (zz1 - 0.040, 2.338), (zz1, 2.300), (zz1, 2.205)]
    plate(Drop(g, tuple(g.wdir((-1, 0, 0)))), h, [], 0.600, 0.690, 'zy')
    with g.lvl(1):
        for k in range(12):
            z = zz0 + 0.010 + k * (zz1 - zz0 - 0.020) / 11
            boxr(g, 0.640, 0.694, 2.170, 2.206, z - 0.0045, z + 0.0045)
        boxr(g, 0.630, 0.698, 2.160, 2.172, zz0 - 0.004, zz1 + 0.004)
        quad(g, [(0.642, 2.172, zz0), (0.642, 2.206, zz0), (0.642, 2.206, zz1), (0.642, 2.172, zz1)], (1, 0, 0), IN_C, BLACK)
    with g.lvl(2):
        for z in (zz0 + 0.030, zz1 - 0.030):
            for y in (2.252, 2.298):
                rv(g, (0.690, y, z), (1, 0, 0), 0.009, 0x8A8878)
    with g.lvl(1):                            # arka kenara yakın küçük sürgü
        boxr(Drop(g, tuple(g.wdir((-1, 0, 0)))), 0.600, 0.622, 2.122, 2.168, -1.448, -1.392)
        boxr(Drop(g, tuple(g.wdir((-1, 0, 0)))), 0.622, 0.634, 2.138, 2.156, -1.440, -1.380)
    side_common(g)


def rear_side_left(g):
    """Sol arka yan: düz yuvarlak kapaklı sac, mapa, altta büyük başlık, mandallar."""
    cy, cz = 2.632, -1.237
    out = [(-1.055, 2.790), (-1.055, 2.440), (-1.345, 2.440), (-1.345, 2.700), (-1.290, 2.790)]
    slab(g, out, 0.012, lambda z, y, h: (0.604 + h, y, z), (1, 0, 0))
    lathe(Drop(g, (-1, 0, 0)), (0, cy, cz), 'x', [(0.143, 0.616), (0.143, 0.623), (0.140, 0.626), (0.135, 0.626), (0.131, 0.620), (0.0, 0.620)], n=36)
    with g.lvl(1):
        lug(g, (0.630, 2.871, -1.318), (1, 0, 0), (0, -1, 0), 0.047, 0.024, 0.016, 0.10)
    boxr(Drop(g, (-1, 0, 0)), 0.600, 0.690, 1.826, 2.038, -1.352, -1.216, bev=0.010)
    boxr(Drop(g, (-1, 0, 0)), 0.590, 0.668, 1.826, 2.030, -1.520, -1.352, bev=0.010)
    with g.lvl(1):
        prism(Drop(g, (-1, 0, 0)), [(-1.020, 1.800), (-1.200, 1.786), (-1.200, 1.820), (-1.110, 1.868), (-1.030, 1.868)], 0.600, 0.668, 'zy')
        cyl(g, (0.690, 1.830, -1.060), 0.020, 0.040, 'x', n=10)
    with g.lvl(2):
        for z in (-1.33, -1.24):
            for y in (1.85, 2.01):
                rv(g, (0.690, y, z), (1, 0, 0), 0.007)
    side_common(g)


def side_common(g):
    """Her iki yanda: eğik ek yeri çıtası ve mandalları, üst kelepçe kutusu, düz yan kutu, anten kutusu, çanak, çubuk anten."""
    left = tuple(g.wdir((-1, 0, 0)))
    with g.lvl(1):
        sweep(g, [(0.634, 2.703, -1.014), (0.634, 2.221, -1.054), (0.634, 1.800, -1.098)], [(-0.012, 0.0), (0.012, 0.0), (0.012, 0.018), (-0.012, 0.018)], up=(1, 0, 0))
        for y, z0, z1 in ((2.409, -1.133, -1.050), (2.103, -1.162, -1.086), (1.832, -1.161, -1.025)):
            boxr(Drop(g, left), 0.625, 0.664, y - 0.018, y + 0.018, z0, z1, bev=0.004)
            cyl(g, (0.664, y, (z0 + z1) / 2 - 0.006), 0.010, 0.050, 'z', n=8)
        # çatı kenarında ince şerit ve üstünde halka
        boxr(down(g), 0.598, 0.640, YR - 0.006, YR + 0.016, -1.036, -0.827)
        tube(g, [(0.620, YR + 0.012, -0.958)] + [(0.620, YR + 0.062 + 0.036 * math.sin(t), -0.922 - 0.036 * math.cos(t)) for t in [math.pi * k / 8 for k in range(9)]] + [(0.620, YR + 0.012, -0.886)], 0.0095, None, PAINT, n=7, caps=False)
        # üst kelepçe kutusu
        boxr(Drop(g, left), 0.630, 0.700, 2.692, 2.800, -1.055, -0.872, bev=0.006)
        boxr(g, 0.640, 0.706, 2.730, 2.772, -1.040, -0.985, 0x211E17)
        cyl(g, (0.700, 2.752, -1.000), 0.018, 0.034, 'z', n=10)
        # yan kutu
        boxr(Drop(g, left), 0.620, 0.742, 1.772, 2.044, -1.046, -0.666, bev=0.010)
        for z, y in ((-0.740, 1.815), (-0.930, 1.815), (-0.850, 1.920)):
            lathe(Drop(g, left), (0.742, y, z), 'x', [(0.032, 0.0), (0.032, 0.003), (0.029, 0.006), (0.0, 0.006)], n=14)
        boxr(Drop(g, left), 0.742, 0.764, 1.905, 1.945, -1.056, -1.020)
        cyl(g, (0.762, 1.925, -1.040), 0.010, 0.060, 'z', n=8)
    # anten kutusu: duvardan dışarı uzanan kiriş
    sg = g.wdir((1, 0, 0))[0]
    x0, x1, y0, y1, z0, z1 = 0.640, 1.060 if sg > 0 else 1.088, 2.080, 2.265, -0.953, -0.777
    k = 0.030
    pr = [(x0, y0), (x1, y0), (x1, y1 - k), (x1 - k, y1), (x0, y1)]
    bm_pts = [[(x, y, z) for x, y in pr] for z in (z0, z1)]
    loft(g, bm_pts)
    with g.lvl(1):
        xl = 0.866 if sg > 0 else 0.782
        slab(g, [(xl, 2.122), (xl + 0.160, 2.122), (xl + 0.160, 2.234), (xl, 2.234)], 0.005, lambda x, y, h: (x, y, z0 - h), (0, 0, -1), 0x8A6512)
        boxr(Drop(g, left), x1, x1 + 0.010, 2.110, 2.200, -0.930, -0.800)
        quad(g, [(0.650, 2.300, -0.700), (0.650, 2.300, -1.000), (0.650, 2.060, -1.000), (0.650, 2.060, -0.700)], (1, 0, 0))
    with g.lvl(2):
        for x in (0.690, x1 - 0.022):
            for y in (2.100, 2.235):
                nut(g, (x, y, z0), (0, 0, -1), 0.016)
        for y in (2.120, 2.190):
            for z in (-0.915, -0.815):
                nut(g, (x1 + 0.010, y, z), (1, 0, 0), 0.014)
    # çanak: hafif yatık boru, içinden anten dibi
    b, t = Vector((0.972, 2.262, -0.885)), Vector((0.962, 2.396, -0.872))
    u = (t - b).normalized()
    with g.at(basis(tuple(b), tuple(u), (0, 0, 1))):
        lathe(zdrop(g), (0, 0, 0), 'z', [(0.064, 0.0), (0.062, 0.134), (0.054, 0.134), (0.053, 0.050), (0.0, 0.050)], n=20)
        with g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.030, 0.050), (0.026, 0.085), (0.018, 0.090)], BLACK_C, RUBBER, n=12)
    a = Vector((0.970, 2.310, -0.884))
    e = Vector((1.155, 4.010, -1.110))
    d = (e - a).normalized()
    m = a + d * 0.300
    cylp(g, a, m, 0.0125, GUN2_C, PAINT, n=8, r2=0.0095)
    with g.lvl(1):
        cylp(g, m, m + d * 0.030, 0.0120, GUN2_C, PAINT, n=8)
    cylp(g, m, e, 0.0048, GUN_C, PAINT, n=5, r2=0.0026)


# ================================================================ çatı
def vision(g, p0, p1, y0, y1, w=0.72):
    """Kapak bileziğinin dış yüzünde görüş bloğu: çerçeve ve mavi gri cam."""
    a, b = Vector((p0[0], y0, p0[1])), Vector((p1[0], y0, p1[1]))
    u = (b - a).normalized()
    n = u.cross(Vector((0, 1, 0)))
    mid = (a + b) / 2
    if n.dot(Vector((mid.x, 0, mid.z - 0.95))) < 0:
        n = -n
    L = (b - a).length * w / 2
    h = y1 - y0
    with g.at(basis(tuple(mid), tuple(n), (0, 1, 0))):
        zd = zdrop(g)
        for (xa, xb, ya, yb_) in ((-L, L, 0.0, 0.008), (-L, L, h - 0.012, h), (-L, -L + 0.010, 0.008, h - 0.012), (L - 0.010, L, 0.008, h - 0.012)):
            boxr(zd, xa, xb, ya, yb_, 0.0, 0.012, lvl=1)
        quad(g, [(-L + 0.010, 0.008, 0.003), (L - 0.010, 0.008, 0.003), (L - 0.010, h - 0.012, 0.003), (-L + 0.010, h - 0.012, 0.003)], (0, 0, 1), GLASS_L, GLASS)


def roof(g):
    up = (0, 1, 0)
    # kapak bileziği ve görüş blokları
    hf = [(0.0, 1.262), (0.478, 1.262), (0.552, 1.178), (0.617, 1.000), (0.617, 0.940), (0.592, 0.720), (0.500, 0.606), (0.370, 0.560), (0.0, 0.556)]
    O = hf + [(-x, z) for x, z in hf[-2:0:-1]]
    y1 = 2.856
    rows = [[(x, YR, z) for x, z in O], [(x * 0.998, y1 - 0.010, 0.91 + (z - 0.91) * 0.998) for x, z in O], [(x * 0.975, y1, 0.91 + (z - 0.91) * 0.965) for x, z in O]]
    surf(g, rows, closed_u=True, out=((0, YR - 0.2, 0.91), None))
    poly(g, [rows[-1]], up)
    for s in (1, -1):
        for a, b, w in (((0.552, 1.178), (0.617, 1.000), 0.74), ((0.617, 0.940), (0.592, 0.720), 0.62), ((0.478, 1.262), (0.552, 1.178), 0.80)):
            vision(g, (s * a[0], a[1]), (s * b[0], b[1]), YR + 0.008, y1 - 0.008, w)
    # oval kapak: pahlı kenar
    lid = rrect(-0.505, 0.752, 0.505, 1.244, 0.238, 8)
    sc = lambda k: [(x * (1 - (1 - k) * 0.5), 0.998 + (z - 0.998) * k) for x, z in lid]
    rows = [[(x, y1 - 0.002, z) for x, z in sc(1.0)], [(x, y1 + 0.016, z) for x, z in sc(1.0)], [(x, y1 + 0.026, z) for x, z in sc(0.95)]]
    surf(g, rows, closed_u=True, out=((0, y1 - 0.3, 0.998), None))
    poly(g, [rows[-1]], up)
    with g.lvl(1):
        slab(g, rrect(-0.560, 0.700, 0.560, 1.252, 0.250, 6), 0.007, lambda x, z, h: (x, y1 + h, z), up)
    with g.lvl(2):
        for x in (-0.28, 0.28):
            rv(g, (x, y1 + 0.026, 1.20), up, 0.011)
        rv(g, (0.0, y1 + 0.026, 0.79), up, 0.011)
    # sağ arkada burulma çubuklu menteşe, yanında duran sac
    zz, yh, hx = 0.692, y1 + 0.026, 0.044
    cyl(g, (-0.235 + hx, yh, zz), 0.0235, 0.380, 'x', 0x5A4632, PAINT, n=16)
    with g.lvl(1):
        for x0, x1, r in ((-0.515, -0.480, 0.022), (-0.480, -0.425, 0.036), (-0.045, 0.000, 0.031), (0.000, 0.024, 0.018)):
            cyl(g, ((x0 + x1) / 2 + hx, yh, zz), r, x1 - x0, 'x', n=12)
        for x in (-0.452 + hx, -0.022 + hx):
            boxr(down(g), x - 0.024, x + 0.024, y1 - 0.004, yh + 0.014, zz - 0.030, zz + 0.060)
        boxr(down(g), -0.475 + hx, -0.05 + hx, y1 - 0.004, y1 + 0.006, zz - 0.045, zz + 0.045)
        boxr(down(g), 0.030 + hx, 0.044 + hx, y1 - 0.060, yh + 0.045, zz - 0.075, zz + 0.048)
    # iki periskop başı
    for xc in (-0.290, 0.290):
        periscope(g, xc)
    sight(g, 0.300)
    with g.lvl(1):                            # ortadaki cam kutusu ve halkası
        boxr(down(g), -0.034, 0.140, YR, 2.900, 1.215, 1.316, bev=0.005)
        boxr(g, -0.040, 0.146, 2.898, 2.912, 1.208, 1.338, bev=0.004)
        quad(g, [(0.022, 2.826, 1.3168), (0.126, 2.826, 1.3168), (0.126, 2.878, 1.3168), (0.022, 2.878, 1.3168)], (0, 0, 1), GLASS_P, GLASS)
        boxr(g, 0.012, 0.136, 2.878, 2.886, 1.314, 1.324)
        boxr(g, 0.012, 0.136, 2.818, 2.826, 1.314, 1.324)
        lathe(down(g), (-0.140, YR, 1.290), 'y', [(0.046, 0.0), (0.046, 0.030), (0.036, 0.034), (0.032, 0.016), (0.0, 0.016)], n=14)
        # çatının çevresindeki kaynaklı çerçeve çizgisi (kapağın önü ve yanları)
        weld(g, smooth([(-0.610, YR, 0.62), (-0.630, YR, 0.95), (-0.628, YR, 1.30), (-0.560, YR, 1.48), (-0.420, YR, 1.575), (0.0, YR, 1.585), (0.420, YR, 1.575), (0.560, YR, 1.48), (0.628, YR, 1.30), (0.630, YR, 0.95), (0.610, YR, 0.62)], 3), r=0.0045)
        # ön köşelerdeki halkalı bağlantılar, ön kenardaki iki pim, kısa çubuklar
        for x, a in ((-0.560, 0.5), (0.560, -0.4)):
            with g.at(Tr(x, YR, 1.405) @ Ry(a)):
                boxr(down(g), -0.052, 0.052, 0.0, 0.012, -0.034, 0.034)
                tube(g, [(-0.034, 0.006, 0.0), (-0.038, 0.038, 0.0), (-0.022, 0.064, 0.0), (0.0, 0.072, 0.0), (0.022, 0.064, 0.0), (0.038, 0.038, 0.0), (0.034, 0.006, 0.0)], 0.014, None, PAINT, n=8)
        for x in (-0.313, 0.271):
            cyl(down(g), (x, YR + 0.026, 1.612), 0.013, 0.060, 'y', n=10)
        for x, z, a in ((-0.570, 1.535, 0.62), (0.560, 1.535, -0.62), (-0.185, 1.500, -0.7)):
            with g.at(Tr(x, YR, z) @ Ry(a)):
                boxr(down(g), -0.062, 0.062, 0.0, 0.012, -0.012, 0.012)
    # ön eğik levhadaki korkuluk çubuğu
    pts = [(0.0, 2.785, 1.640), (0.0, 2.828, 1.664), (0.0, 2.834, 1.712), (0.0, 2.782, 1.900), (0.0, 2.738, 1.986), (0.0, 2.700, 1.994)]
    tube(g, smooth(pts, 3), 0.026, None, PAINT, n=10)
    # kaldırma halkaları: sol arkadakinin yanında kalın pim
    for x, a in ((-0.570, 0.30), (0.570, -0.30)):
        with g.at(Tr(x, YR, -0.185) @ Ry(a)):
            r = 0.019
            tube(g, [(0, -0.004, -0.056), (0, 0.050, -0.056)] + [(0, 0.050 + 0.056 * math.sin(t), -0.056 * math.cos(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(0, 0.050, 0.056), (0, -0.004, 0.056)], r, None, PAINT, n=9, caps=False)
            with g.lvl(1):
                for z in (-0.056, 0.056):
                    lathe(down(g), (0, 0, z), 'y', [(0.030, 0.0), (0.024, 0.010), (0.019, 0.014)], n=10)
    with g.lvl(1):
        lathe(down(g), (0.480, YR, 0.055), 'y', [(0.046, 0.0), (0.044, 0.012), (0.026, 0.016), (0.026, 0.118), (0.021, 0.124), (0.0, 0.124)], n=14)
        # ortadaki yuvarlak kapak
        lathe(down(g), (0, YR, 0.149), 'y', [(0.187, 0.0), (0.187, 0.011), (0.182, 0.0165), (0.0, 0.0165)], n=40)
        lathe(down(g), (-0.005, YR + 0.0165, 0.222), 'y', [(0.040, 0.0), (0.040, 0.003), (0.037, 0.006), (0.0, 0.006)], n=16)
        for s in (1, -1):
            boxr(down(g), s * 0.435, s * 0.580, YR, YR + 0.016, -0.515, -0.275)
            boxr(down(g), s * 0.480, s * 0.540, YR + 0.016, YR + 0.024, -0.430, -0.350)
            for z in (-0.123, 0.369):
                lathe(down(g), (s * 0.360, YR, z), 'y', [(0.027, 0.0), (0.024, 0.008), (0.012, 0.010), (0.010, 0.018), (0.0, 0.018)], n=10)
            boxr(down(g), s * 0.413, s * 0.430, YR, YR + 0.010, -0.752, -0.568)
            weld(g, [(s * 0.430, YR, -0.655), (s * 0.528, YR, -0.655)], r=0.0045)
        for x in (-0.218, 0.004, 0.222):      # çatının arka kenarındaki üç menteşe: önde cıvatalı pabuç, arkaya uzanan blok
            boxr(down(g), x - 0.041, x + 0.041, YR, YR + 0.010, -0.935, -0.832)
            boxr(down(g), x - 0.029, x + 0.029, YR - 0.02, YR + 0.050, -1.062, -0.886, bev=0.006)
            cyl(g, (x, YR + 0.040, -1.046), 0.017, 0.072, 'x', n=10)
            lathe(down(g), (x, YR + 0.010, -0.860), 'y', [(0.017, 0.0), (0.015, 0.007), (0.0, 0.009)], n=10)
        # menteşelerin yanında: cıvata, saplama, yatık halka, küçük kutu
        lathe(down(g), (-0.316, YR, -0.834), 'y', [(0.038, 0.0), (0.035, 0.010), (0.019, 0.012), (0.017, 0.024), (0.0, 0.024)], n=12)
        lathe(down(g), (-0.313, YR, -1.034), 'y', [(0.040, 0.0), (0.038, 0.008), (0.026, 0.011), (0.023, 0.028), (0.011, 0.031), (0.011, 0.088), (0.0, 0.090)], n=12)
        torus(g, (-0.161, YR + 0.012, -1.120), 'y', 0.031, 0.0095, n=16, m=6)
        boxr(down(g), 0.032, 0.106, YR, YR + 0.052, -1.160, -1.108, bev=0.004)
        tube(g, [(0.628, 2.790, -0.60), (0.640, 2.806, -0.66), (0.640, 2.800, -0.74), (0.632, 2.770, -0.80)], 0.011, None, PAINT, n=7)
    with g.lvl(2):
        for k in range(6):
            t = 2 * math.pi * k / 6 + 0.35
            rv(g, (0.165 * math.cos(t), YR + 0.016, 0.149 + 0.165 * math.sin(t)), up, 0.009)


def periscope(g, xc):
    """Dengelenmiş nişan dürbünü başı: halka taban, eğik camlı kutu, yan kapak, sağda kol (iki başta da aynı yanda)."""
    lathe(down(g), (xc, YR, 1.420), 'y', [(0.150, 0.0), (0.150, 0.018), (0.140, 0.024), (0.128, 0.026), (0.124, 0.052), (0.0, 0.054)], n=28)
    pr = [(1.545, 2.846), (1.558, 2.872), (1.428, 3.024), (1.398, 3.030), (1.322, 3.012), (1.282, 2.900), (1.290, 2.846)]
    prism(down(g), pr, xc - 0.070, xc + 0.072, 'zy')
    pr2 = [(1.520, 2.846), (1.536, 2.880), (1.430, 3.004), (1.340, 2.996), (1.300, 2.900), (1.305, 2.846)]
    prism(down(g), pr2, xc + 0.076, xc + 0.152, 'zy')
    at, n, M = fr((xc - 0.070, 2.872, 1.558), (xc + 0.072, 2.872, 1.558), (xc - 0.070, 3.024, 1.428), (0, 0.6, 0.8))
    with g.at(M):                             # cam ve çerçevesi
        W, Hh = 0.142, 0.200
        quad(g, [(0.030, 0.008, 0.004), (W - 0.020, 0.008, 0.004), (W - 0.020, Hh - 0.014, 0.004), (0.030, Hh - 0.014, 0.004)], (0, 0, 1), GLASS_P, GLASS)
        zd = zdrop(g)
        for a0, a1, b0, b1 in ((0.0, 0.030, 0.0, Hh), (W - 0.020, W, 0.0, Hh), (0.030, W - 0.020, 0.0, 0.008), (0.030, W - 0.020, Hh - 0.014, Hh)):
            boxr(zd, a0, a1, b0, b1, 0.0, 0.012, 0x6B6350, PAINT, lvl=1)
        with g.lvl(2):
            for b in (0.03, 0.08, 0.13, 0.175):
                boxr(zd, W - 0.012, W + 0.006, b - 0.008, b + 0.008, 0.010, 0.018, 0x6B6350, PAINT)
                boxr(zd, -0.006, 0.010, b - 0.008, b + 0.008, 0.010, 0.018, 0x6B6350, PAINT)
    with g.lvl(1):                            # yandaki açık renkli kol ve mili
        xl = xc - 0.070
        c = 0x6B6350
        cyl(Drop(g, (1, 0, 0)), (xl - 0.020, 2.930, 1.400), 0.030, 0.042, 'x', n=14)
        loft(g, [[(xl - 0.040, 2.905, 1.400), (xl - 0.040, 2.950, 1.400), (xl - 0.014, 2.950, 1.400), (xl - 0.014, 2.905, 1.400)],
                 [(xl - 0.095, 2.915, 1.420), (xl - 0.095, 2.962, 1.420), (xl - 0.060, 2.975, 1.440), (xl - 0.060, 2.930, 1.440)],
                 [(xl - 0.090, 2.890, 1.462), (xl - 0.090, 2.930, 1.470), (xl - 0.055, 2.935, 1.480), (xl - 0.055, 2.895, 1.475)]], c, PAINT)
        boxr(down(g), xl - 0.050, xl - 0.002, 2.846, 2.905, 1.330, 1.450)
        cyl(g, (xc + 0.160, 2.940, 1.410), 0.026, 0.018, 'x', n=12)
        boxr(g, xc - 0.060, xc + 0.140, 2.860, 2.985, 1.270, 1.300)
    with g.lvl(2):
        for y in (2.875, 2.965):
            for x in (xc - 0.045, xc + 0.045, xc + 0.120):
                nut(g, (x, y, 1.270), (0, 0, -1), 0.014)
        nut_ring(g, (xc, YR + 0.022, 1.420), (0, 1, 0), 0.139, 8, 0.012)
        rv(g, (xc + 0.152, 2.900, 1.450), (1, 0, 0), 0.007)
        rv(g, (xc + 0.152, 2.900, 1.350), (1, 0, 0), 0.007)


def sight(g, xc):
    """Sol başın arkasındaki küçük yedek nişangâh: açık çerçeve ayak, göz yatağı ve yana uzanan tüpü, üstte delikli baş, ince tel."""
    z = 1.262
    with g.lvl(1):
        c = 0x6B6350
        boxr(g, xc - 0.037, xc + 0.037, 2.950, 3.046, z - 0.006, z + 0.010, c)
        for x in (-0.031, 0.031):
            boxr(g, xc + x - 0.006, xc + x + 0.006, 3.040, 3.136, z - 0.014, z + 0.014, c)
        boxr(g, xc - 0.037, xc + 0.037, 3.030, 3.046, z - 0.018, z + 0.018, c)
        boxr(g, xc - 0.037, xc + 0.037, 3.130, 3.146, z - 0.018, z + 0.018, c)
        boxr(g, xc - 0.026, xc + 0.030, 3.146, 3.176, z - 0.016, z + 0.016, c, bev=0.003)
        cyl(g, (xc - 0.055, 3.161, z), 0.0105, 0.062, 'x', c, PAINT, n=8)
        p = [(-0.019, 3.174), (0.021, 3.174), (0.021, 3.212), (0.015, 3.230), (0.001, 3.238), (-0.013, 3.230), (-0.019, 3.212)]
        prism(g, [(xc + a, b) for a, b in p], z - 0.012, z + 0.012, 'xy', c)
        for s in (1, -1):
            lathe(g, (xc + 0.001, 3.210, z), 'z', [(0.0115, s * 0.0122), (0.0, s * 0.0124)], 0x17150F, PAINT, n=10)
        tube(g, [(xc + 0.034, 3.168, z), (xc + 0.050, 3.205, z + 0.004), (xc + 0.068, 3.238, z + 0.008)], 0.0032, c, PAINT, n=4)
        lathe(g, (xc + 0.069, 3.240, z + 0.008), 'y', [(0.0, -0.007), (0.007, 0.0), (0.0, 0.007)], c, PAINT, n=6)


# ================================================================ radarlar
def neck(g):
    """Arama radarının kuleye bağlı boynu: dikey silindir, arkada yuvarlak dudak, önde kol."""
    zc = SRC[2]
    lathe(g, (0, 0, zc), 'y', [(0.0, 2.490), (0.150, 2.492), (0.205, 2.510), (0.214, 2.535), (0.214, 2.835), (0.218, 2.842), (0.218, 2.937), (0.212, 2.944), (0.0, 2.944)], n=40)
    fa = [(0.2185 * math.sin(t), zc + 0.2185 * math.cos(t)) for t in [math.radians(a) for a in range(-75, 76, 10)]]
    poly(g, [[(-0.246, YR + 0.001, -0.985), (0.246, YR + 0.001, -0.985), (0.246, YR + 0.001, zc + 0.0565)] + [(x, YR + 0.001, z) for x, z in fa[::-1]] + [(-0.246, YR + 0.001, zc + 0.0565)]], (0, 1, 0))
    pr = [(-1.560, 2.872), (-1.690, 2.876), (-1.708, 2.890), (-1.712, 2.908), (-1.704, 2.926), (-1.684, 2.936), (-1.560, 2.938)]
    prism(g, pr, -0.205, 0.205, 'zy')
    with g.lvl(1):
        for s in (1, -1):
            boxr(g, s * 0.208, s * 0.250, 2.760, 2.830, zc - 0.060, zc + 0.060)
            boxr(g, s * 0.208, s * 0.250, 2.560, 2.620, zc - 0.060, zc + 0.060)
    with g.lvl(2):
        for k in range(12):
            t = 2 * math.pi * k / 12 + 0.26
            nut(g, (0.218 * math.cos(t), 2.902, zc + 0.218 * math.sin(t)), (math.cos(t), 0, math.sin(t)), 0.014)


def dish_z(x, y):
    """Yansıtıcının arka yüzü: ortada düşey eğri, yanlara öne kıvrılır."""
    Y = (3.34, 3.443, 3.606, 3.700, 3.793, 3.956, 4.10)
    Zc = (-1.672, -1.690, -1.703, -1.708, -1.697, -1.645, -1.565)
    Yk = (3.34, 3.42, 3.47, 3.64, 3.80, 3.925, 4.02, 4.10)
    Kx = (0.74, 0.717, 0.66, 0.664, 0.674, 0.700, 0.655, 0.60)
    return float(np.interp(y, Y, Zc)) + float(np.interp(y, Yk, Kx)) * x * x


def search_radar(g):
    c, c2 = RAD_C, RAD2_C
    zc = SRC[2]
    # döner tabla
    lathe(g, (0, 0, zc), 'y', [(0.196, 2.946), (0.214, 2.950), (0.216, 2.966), (0.210, 2.973), (0.0, 2.973)], c, PAINT, n=40)
    # dişli kutusu: üst ön kenarı pahlı, yanlarında cıvatalı kapak
    xo, za, zb = 0.122, -1.487, -1.278
    pr = [(za, 2.973), (zb, 2.973), (zb, 3.126), (zb - 0.030, 3.170), (za, 3.172)]
    prism(g, pr, -xo, xo, 'zy', c2, bev=0.005)
    with g.lvl(1):
        for s in (1, -1):
            slab(g, [(za + 0.016, 2.990), (zb - 0.012, 2.990), (zb - 0.012, 3.116), (zb - 0.038, 3.156), (za + 0.016, 3.156)], 0.008, lambda z, y, h: (s * (xo + h), y, z), (s, 0, 0), c2)
            boxr(g, s * 0.046, s * 0.060, 2.980, 3.120, zb - 0.004, zb + 0.012, c)
        boxr(g, -0.100, 0.100, 2.974, 2.992, zb - 0.02, zb + 0.024, c)
        boxr(g, -0.030, 0.030, 3.100, 3.135, zb - 0.01, zb + 0.020, c2)
        quad(g, [(0.1305, 3.055, -1.445), (0.1305, 3.055, -1.395), (0.1305, 3.063, -1.395), (0.1305, 3.063, -1.445)], (1, 0, 0), 0x6A3A22, PAINT)
        quad(g, [(-0.1305, 3.072, -1.440), (-0.1305, 3.072, -1.385), (-0.1305, 3.080, -1.385), (-0.1305, 3.080, -1.440)], (-1, 0, 0), 0x6A3A22, PAINT)
    with g.lvl(2):
        for s in (1, -1):
            for z, y in ((za + 0.030, 3.006), (za + 0.030, 3.140), (zb - 0.028, 3.006), (zb - 0.050, 3.134)):
                nut(g, (s * (xo + 0.008), y, z), (s, 0, 0), 0.014, col=c2)
    # ayak: kutunun arkasında düşey levha, iki çatal kol, yansıtıcının sırtına oturan pahlı başlık
    prism(g, [(-1.487, 2.974), (-1.527, 2.978), (-1.592, 3.150), (-1.487, 3.150)], -0.130, 0.130, 'zy', c)
    for s in (1, -1):
        loft(g, [[(s * 0.062, 3.140, -1.506), (s * 0.100, 3.140, -1.506), (s * 0.100, 3.140, -1.590), (s * 0.062, 3.140, -1.590)],
                 [(s * 0.082, 3.270, -1.510), (s * 0.120, 3.270, -1.510), (s * 0.120, 3.270, -1.642), (s * 0.082, 3.270, -1.642)],
                 [(s * 0.098, 3.376, -1.524), (s * 0.136, 3.376, -1.524), (s * 0.136, 3.376, -1.692), (s * 0.098, 3.376, -1.692)]], c)
    loft(g, [[(-0.138, 3.366, -1.600), (0.138, 3.366, -1.600), (0.138, 3.366, -1.690), (-0.138, 3.366, -1.690)],
             [(-0.142, 3.474, -1.640), (0.142, 3.474, -1.640), (0.142, 3.474, -1.712), (-0.142, 3.474, -1.712)],
             [(-0.134, 3.500, -1.660), (0.134, 3.500, -1.660), (0.134, 3.500, -1.700), (-0.134, 3.500, -1.700)]], c)
    with g.lvl(1):
        for s in (1, -1):                     # kutunun arka köşelerindeki kulaklar
            boxr(g, s * 0.118, s * 0.140, 2.976, 3.168, -1.500, -1.486, c)
            cyl(g, (s * 0.134, 3.160, -1.588), 0.014, 0.020, 'x', c, PAINT, n=10)
    with g.lvl(2):
        for s in (1, -1):
            for x, y, z in ((0.068, 3.136, -1.588), (0.042, 3.010, -1.541)):
                nut(g, (s * x, y, z), (0, 0.33, -0.94), 0.022, col=0x5A5548)
    # yansıtıcı: yuvarlatılmış dikdörtgen, arka ve ön yüz, kalın yuvarlak kenar
    yc, hh = 3.7315, 0.356
    nx, ny = 24, 16

    def W(y):                                 # satırın yarı genişliği: üst köşeler dar, alt köşeler geniş yarıçaplı
        t = (y - yc) / hh
        r = 0.135 if t > 0 else 0.215
        d = hh - abs(y - yc)
        return 0.706 - 0.022 * max(0.0, -t) - (r - math.sqrt(max(0.0, r * r - max(0.0, r - d) ** 2)) if d < r else 0.0)
    ys = [yc + hh * math.sin(math.pi / 2 * (2 * j / ny - 1)) for j in range(ny + 1)]
    th = 0.026
    bk, ft = [], []
    for y in ys:
        w = W(y)
        rb, rf = [], []
        for i in range(nx + 1):
            x = w * math.sin(math.pi / 2 * (2 * i / nx - 1) * 0.94) / math.sin(math.pi / 2 * 0.94)
            z = dish_z(x, y)
            rb.append((x, y, z))
            rf.append((x * 0.992, yc + (y - yc) * 0.992, z + th))
        bk.append(rb)
        ft.append(rf)
    surf(g, bk, c, out=((0, yc, 0.0), (0, 0, -1)))
    surf(g, ft, 0x272523, out=((0, yc, 0.0), (0, 0, 1)))
    per = [bk[0][i] for i in range(nx + 1)] + [bk[j][nx] for j in range(1, ny + 1)] + [bk[ny][i] for i in range(nx - 1, -1, -1)] + [bk[j][0] for j in range(ny - 1, 0, -1)]
    keep = []
    for p in per:
        p = Vector(p) + Vector((0, 0, th / 2))
        if not keep or (p - keep[-1]).length > 0.022:
            keep.append(p)
    tube(g, keep + keep[:1], 0.0155, 0x272523, PAINT, n=8, caps=False)
    # arkadaki kırmızı yasak işareti (levha değil, boya): halka ve eğik çubuk

    def onb(x, y):
        return (x, y, dish_z(x, y) - 0.0012)
    cx, cy, R0, R1 = 0.0, 3.787, 0.097, 0.112
    ring = [[onb(cx + r * math.cos(t), cy + r * math.sin(t)) for t in [2 * math.pi * k / 36 for k in range(37)]] for r in (R0, R1)]
    surf(g, ring, SIGN_C, out=((0, 0, 0), (0, 0, -1)), lvl=1)
    d = Vector((math.cos(math.radians(-45)), math.sin(math.radians(-45))))      # arkadan bakınca sol üstten sağ alta
    e = Vector((-d.y, d.x))
    bar = [[onb(cx - (d.x * a + e.x * b), cy + (d.y * a + e.y * b)) for a in [-0.098 + 0.196 * k / 10 for k in range(11)]] for b in (-0.0075, 0.0075)]
    surf(g, bar, SIGN_C, out=((0, 0, 0), (0, 0, -1)), lvl=1)
    # tepe: disk ve kısa direk, yansıtıcının sırtında küçük kaideyle
    lathe(g, (0, 0, -1.552), 'y', [(0.040, 4.072), (0.040, 4.110), (0.030, 4.116), (0.030, 4.146), (0.086, 4.150), (0.089, 4.158), (0.083, 4.165), (0.028, 4.166), (0.027, 4.256), (0.023, 4.262), (0.0, 4.262)], c, PAINT, n=20)
    # besleme: ayna levhası, arkasında mercek, öne uzanan huni, dirsek boru
    a, b = Vector((0, 3.812, -1.148)), Vector((0, 3.328, -1.186))
    v = (a - b).normalized()
    nrm = Vector((0, -v.z, v.y))
    nrm = nrm if nrm.z > 0 else -nrm
    M = Matrix.Identity(4)
    M.col[0][:3], M.col[1][:3], M.col[2][:3], M.col[3][:3] = Vector((1, 0, 0)), v, nrm, (a + b) / 2
    with g.at(M):
        pl = rrect(-0.200, -0.242, 0.200, 0.242, 0.040, 4)
        loft(g, [[(x, y, -0.008) for x, y in pl], [(x, y, 0.008) for x, y in pl]], 0x302C24)
        tube(g, [(x, y, 0.004) for x, y in pl + pl[:1]], 0.0085, 0x5A4C38, PAINT, n=6, caps=False, lvl=1)
        rows = [[(x * k, y * k, -0.008 - h) for x, y in pl] for k, h in ((0.95, 0.0), (0.90, 0.026), (0.74, 0.056), (0.48, 0.076), (0.20, 0.085), (0.002, 0.086))]
        surf(g, rows, 0x4A4130, closed_u=True, out=((0, 0, 0.10), None))
        # huni çerçevesi
        with g.lvl(1):
            for (x0, x1, y0, y1) in ((-0.092, 0.092, 0.112, 0.128), (-0.092, 0.092, -0.112, -0.096), (-0.092, -0.076, -0.096, 0.112), (0.076, 0.092, -0.096, 0.112)):
                boxr(g, x0, x1, y0, y1, 0.006, 0.022, 0x5A4C38)
    loft(g, [[(-0.090, 3.458, -1.170), (0.090, 3.458, -1.170), (0.090, 3.702, -1.153), (-0.090, 3.702, -1.153)],
             [(-0.066, 3.464, -1.030), (0.066, 3.464, -1.030), (0.066, 3.640, -1.020), (-0.066, 3.640, -1.020)],
             [(-0.062, 3.452, -0.892), (0.062, 3.452, -0.892), (0.062, 3.598, -0.896), (-0.062, 3.598, -0.896)]], c2)
    with g.lvl(1):
        # huninin ön yüzündeki gömme boru ağzı ve küçük bağlantılar
        hexa(g, [(-0.046, 3.520, -0.893), (0.046, 3.520, -0.893), (0.046, 3.520, -0.886), (-0.046, 3.520, -0.886), (-0.046, 3.584, -0.896), (0.046, 3.584, -0.896), (0.046, 3.584, -0.888), (-0.046, 3.584, -0.888)], c)
        hexa(g, [(-0.022, 3.470, -0.893), (0.022, 3.470, -0.893), (0.022, 3.470, -0.884), (-0.022, 3.470, -0.884), (-0.022, 3.545, -0.895), (0.022, 3.545, -0.895), (0.022, 3.545, -0.882), (-0.022, 3.545, -0.882)], 0x4A4436)
        for (x0, x1, y0, y1) in ((-0.062, 0.062, 3.452, 3.458), (-0.062, -0.055, 3.458, 3.598), (0.055, 0.062, 3.458, 3.598), (-0.062, 0.062, 3.592, 3.599)):
            boxr(g, x0, x1, y0, y1, -0.897, -0.886, 0x5A4C38)
        poly(g, [[(-0.046, 3.586, -0.8855), (0.046, 3.586, -0.8855), (0.026, 3.552, -0.8850), (-0.026, 3.552, -0.8850)]], (0, 0, 1), 0x15130F)
        for a_, b_ in (((-0.048, 3.588), (-0.027, 3.551)), ((0.048, 3.588), (0.027, 3.551)), ((-0.027, 3.551), (0.027, 3.551))):
            tube(g, [(*a_, -0.886), (*b_, -0.885)], 0.0035, 0x5A4C38, PAINT, n=5)
        for x, y in ((0.048, 3.476), (0.040, 3.505), (-0.044, 3.470)):
            cyl(g, (x, y, -0.888), 0.009, 0.016, 'z', c2, PAINT, n=8)
        for s in (1, -1):                     # flanştan ayna levhasına iki gergi çubuğu, uçları topuzlu
            tube(g, [(s * 0.066, 3.424, -1.000), (s * 0.090, 3.430, -1.070), (s * 0.152, 3.503, -1.158)], 0.0055, 0x4A4436, PAINT, n=6)
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.011), (0.009, -0.007), (0.011, 0.0), (0.009, 0.007), (0.0, 0.011)], 0x5A4C38, PAINT, n=8, M=Tr(s * 0.152, 3.503, -1.158))
        for x in (-0.030, 0.0, 0.032):        # alttaki ince kablolar
            tube(g, smooth([(x, 3.436, -1.046), (x * 1.3, 3.430, -1.090), (x * 1.8, 3.440, -1.135), (x * 2.0, 3.446, -1.170)], 3), 0.0042, BLACK_C, RUBBER, n=5)
    lathe(g, (0, 0, -0.978), 'y', [(0.056, 3.462), (0.070, 3.456), (0.072, 3.436), (0.064, 3.430), (0.064, 3.420), (0.075, 3.414), (0.075, 3.390), (0.056, 3.384)], c2, PAINT, n=24)
    with g.lvl(2):
        for k in range(8):
            t = 2 * math.pi * k / 8 + 0.2
            nut(g, (0.069 * math.cos(t), 3.390, -0.978 + 0.069 * math.sin(t)), (0, -1, 0), 0.014, col=c2)
    bend = smooth([(0, 3.400, -0.980), (0, 3.345, -0.988), (0, 3.285, -1.001), (0, 3.210, -1.036), (0, 3.140, -1.096), (0, 3.086, -1.173), (0, 3.060, -1.245), (0, 3.054, -1.285)], 3)
    rows = []                                 # oval kesitli dalga kılavuzu: üstte geniş, kutunun yanında ince
    for i, p in enumerate(bend):
        t = (Vector(bend[min(i + 1, len(bend) - 1)]) - Vector(bend[max(i - 1, 0)])).normalized()
        n, k = Vector((0, -t.z, t.y)), i / (len(bend) - 1)
        rows.append([tuple(Vector(p) + Vector((lerp(0.050, 0.036, k) * math.cos(a), 0, 0)) + n * (lerp(0.064, 0.039, k) * math.sin(a))) for a in [2 * math.pi * j / 16 for j in range(16)]])
    surf(g, rows, c, closed_u=True, out=lambda p: p - min((Vector(q) for q in bend), key=lambda q: (q - p).length))
    with g.lvl(1):
        lathe(g, (0, 3.054, 0), 'z', [(0.036, -1.240), (0.052, -1.244), (0.052, -1.266), (0.044, -1.272)], c2, PAINT, n=18)


def track_radar(g):
    """İzleme radarı (kendi ekseninde yükselir): sığ kubbe, kenar bileziği, iki yan davul kapağı, arkada kutu."""
    x0, yc, zc = TRK
    yd_ = 2.307
    prof = [(0.300, 2.490), (0.338, 2.494), (0.353, 2.510), (0.353, 2.534), (0.345, 2.539), (0.345, 2.552), (0.353, 2.557), (0.353, 2.586), (0.347, 2.590), (0.350, 2.594), (0.347, 2.612), (0.334, 2.655), (0.302, 2.700), (0.245, 2.743), (0.173, 2.776), (0.092, 2.798), (0.0, 2.806)]
    lathe(g, (0, yd_, 0), 'z', prof, n=56)
    lathe_sec(g, (0, yd_, 0), 'z', [(0.0, 2.488), (0.300, 2.490)], 32)
    with g.lvl(1):
        for k in range(6):
            t = math.pi / 6 + k * math.pi / 3
            r = 0.303
            n = Vector((math.cos(t) * 0.60, math.sin(t) * 0.60, 0.80))
            lathe(g, (0, 0, 0), 'z', [(0.0095, -0.002), (0.0090, 0.006), (0.0, 0.008)], n=8, M=Tr(r * math.cos(t), yd_ + r * math.sin(t), 2.6985) @ frame(tuple(n)))
    # yan davul kapakları
    for s in sides(g):
        lathe(g, (0, yc, zc), 'x', [(0.190, 0.344), (0.232, 0.346), (0.240, 0.354), (0.240, 0.372), (0.232, 0.384), (0.190, 0.402), (0.120, 0.413), (0.0, 0.416)], n=40)
        with g.lvl(1):
            for d in (-130, -40, 48, 140):
                t = math.radians(d)
                with g.at(Tr(0.386, yc + 0.222 * math.sin(t), zc + 0.222 * math.cos(t)) @ Rx(-t)):
                    boxr(g, -0.014, 0.004, -0.014, 0.014, -0.012, 0.016)
    lathe(g, (0, yc, zc), 'x', [(0.190, -0.349), (0.226, -0.345), (0.226, -0.300), (0.222, -0.296), (0.222, 0.296), (0.226, 0.300), (0.226, 0.345), (0.190, 0.349)], n=44)
    # davuldan kubbeye giden gövde ve üstteki elektronik kutu
    hexa(g, [(-0.255, 2.120, 2.360), (0.255, 2.120, 2.360), (0.255, 2.120, 2.495), (-0.255, 2.120, 2.495), (-0.255, 2.500, 2.360), (0.255, 2.500, 2.360), (0.255, 2.500, 2.495), (-0.255, 2.500, 2.495)], 0x38332A)
    boxr(g, -0.270, 0.285, 2.420, 2.590, 2.205, 2.492, bev=0.010)
    with g.lvl(1):
        boxr(down(g), -0.185, -0.055, 2.590, 2.632, 2.250, 2.480, bev=0.006)
        boxr(down(g), 0.190, 0.262, 2.590, 2.640, 2.380, 2.470, bev=0.005)
        boxr(g, 0.285, 0.330, 2.470, 2.585, 2.300, 2.450, 0x2E2A20)
        for z in (2.235, 2.275, 2.315):
            boxr(g, 0.060, 0.270, 2.590, 2.604, z - 0.010, z + 0.010, 0x2E2A20)
        lathe(down(g), (0.020, 2.590, 2.440), 'y', [(0.030, 0.0), (0.030, 0.008), (0.020, 0.012), (0.017, 0.004), (0.0, 0.004)], n=14)
        cyl(down(g), (0.165, 2.602, 2.350), 0.018, 0.024, 'y', n=10)
        tube(g, smooth([(0.300, 2.520, 2.300), (0.315, 2.560, 2.230), (0.290, 2.530, 2.170), (0.255, 2.470, 2.150)], 3), 0.012, BLACK_C, RUBBER, n=7)
        tube(g, smooth([(-0.240, 2.560, 2.205), (-0.250, 2.590, 2.170), (-0.255, 2.540, 2.130), (-0.235, 2.470, 2.130)], 3), 0.010, BLACK_C, RUBBER, n=7)
    with g.lvl(2):
        for x in (-0.245, 0.255):
            for z in (2.235, 2.465):
                nut(g, (x, 2.590, z), (0, 1, 0), 0.016)


# (duz16)
# ================================================================ boya
WEAR = 0.62
SOOT = 0.42
PRIMER = 0x553528                            # boya atığının altındaki kızıl kahve astar
RUST = 0x50351F
DUST = 0x6A604A
MUD = 0x4A3F30
FADE_C = 0x5B523D                            # güneşte solmuş üst ton: RAL 6014'ün renginde, bir basamak açık (daha sıcağı oyunun ışığında kahverengi duruyordu)
_ISLE = {}                                   # build'in bıraktığı keskin kenarlar ve cıvata başları (L1.keskinler)


def _kapak_cizgileri():
    """Boyayla çizilen ince oluklar (parça, noktalar, yarı en): tavan kapağının çevresi, güverte ek yerleri."""
    lid = rrect(-0.505, 0.752, 0.505, 1.244, 0.238, 8)
    o = [('yaw', [(x * 1.018, 2.8635, 0.998 + (z - 0.998) * 1.03) for x, z in lid + lid[:1]], 0.0085)]
    return o + [(p, pts, w) for p, pts, w in L1.SEAMS]


def paint(P):
    """Federal Almanya zeytini (RAL 6014) solmuş ve ısınmış: kuytuda ve gölgede özgün koyuluğu, levhada kir ve ovulma lekeleri; kenarlarda ince açık
    atık ve çevresinde kızıl kahve benekler; tavanda ve güvertede sürtünme çizikleri; cıvata dibinde pas; halka, kule dibi ve kuytularda koyu kir;
    eteklerde ve yürüyüş takımında toz, çamur. Kaynak: kullanıcının altı görseli (birlik işareti, numara ve plaka çizilmez)."""
    K_ = P.K
    f, L, mix = P.fbm, P.lin_hex, P.mix
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    cov = np.asarray(P.cover, bool)
    C = P.C.copy()
    C0 = P.C.copy()                            # işaret renkleri boyamadan önceki köşe renginden tanınır
    near = lambda h: np.all(np.abs(C0 - L(h)) < 0.0004, axis=-1)
    PT = {k: cov & (P.pid == v) for k, v in P.PID.items()}
    no = np.zeros_like(cov)
    base, yaw, pit_, rec, rl_, rs = (PT.get(k, no) for k in ('base', 'yaw', 'pitch', 'recoil', 'lp0', 'sp0'))
    pnt = P.cls == K_.PAINT
    trk = cov & (near(L1.TRACK_C) | near(L1.PAD_C) | near(L1.CONN_C))
    msh = cov & near(L1.MESH_C)
    body = cov & pnt & near(BOYA)
    dull = cov & pnt & (near(0x3A3426) | near(0x3F3929) | near(0x3A3528) | near(0x3A372C) | near(0x3A3123) | near(L1.LOUV_C))      # kuytudaki koyu boyalı saclar
    lite = cov & pnt & (near(0x5D5543) | near(0x6B6350))
    allp = body | dull | lite
    H, G = P.H.copy(), P.GL.copy()
    sat = lambda v: np.clip(v, 0, 1)
    shp = x.shape

    def put(ii, col, a):
        """C[ii] ← col, a payında (dizin dizisi üstünde; col tek renk ya da nokta başına)."""
        a = np.broadcast_to(np.asarray(sat(a), np.float32), (len(ii[0]),))[:, None]
        C[ii] = C[ii] * (1 - a) + col * a

    def at(m):
        ii = np.nonzero(m)
        return ii, x[ii], y[ii], z[ii]

    def shade(h, ii, lo=0.8, d=0.4):
        return L(h)[None] * (lo + d * P.hi[ii])[:, None]

    # ---- orta ve uzak görünüş: kapakların ve sacların altı (yakında görünmez) çevresi gibi boyanır
    solid = ~np.isin(P.cls, [K_.BLACK, K_.GLASS, K_.DIAL])
    L1.unhide_ao(P, solid & ((base & (y > 1.16)) | yaw | pit_ | rl_ | rs | near(L1.HID_C)))
    L1.unhide_ao(P, rec, ring=0)

    # ---- keskin kenara ve ek yerine uzaklık
    (E0, E1, Ew, Ep, Ec), (Bc, Bn, Br, Bp) = _ISLE['E'], _ISLE['B']
    sh = lambda p, n=3: np.stack([np.asarray(p, np.float64) * 60.0] + [np.zeros(len(p))] * (n - 1), 1)      # parçalar birbirinden ayrılır
    tx = np.nonzero(cov & ~trk & np.isin(P.cls, [K_.PAINT, K_.RUBBER]))
    Q = np.stack([x[tx], y[tx], z[tx]], 1)
    Qp = Q + sh(P.pid[tx])
    pg = np.array([P.PID.get(nm, -1) for nm in _ISLE['parts']])
    d_, j_, t_ = L1.yakin(Qp, E0 + sh(pg[Ep]), E1 + sh(pg[Ep]), 0.05)
    Ed, Ej = np.full(shp, 9.0, np.float32), np.full(shp, -1, np.int64)
    Ed[tx], Ej[tx] = d_, j_
    s0, s1, sw, sp_ = [], [], [], []
    for part, pts, w in _kapak_cizgileri():
        for a, b in zip(pts, pts[1:]):
            s0.append(a)
            s1.append(b)
            sw.append(w)
            sp_.append(P.PID[part])
    s0, s1, sw, sp_ = np.array(s0, np.float64), np.array(s1, np.float64), np.array(sw), np.array(sp_)
    d_, j_, t_ = L1.yakin(Qp, s0 + sh(sp_), s1 + sh(sp_), 0.05)
    Sd, Sw = np.full(shp, 9.0, np.float32), np.full(shp, 0.004, np.float32)
    Sd[tx], Sw[tx] = d_, sw[np.maximum(j_, 0)]
    px_ = 1.0 / max(float(globals().get('_DENS', 0) or 0), 80.0)          # bir dokunun boyu (m), yumuşatma için

    # ---- boya: RAL 6014 altta; görünen ton solmuş boz zeytin. Kuytuda özgün koyuluğu, levhada kir ve ovulma lekeleri
    ii, a, b, c = at(body | dull)
    up = sat((ny[ii] - 0.25) / 0.6)
    m1 = f(a * 0.9 + 3.1, b * 0.9 + 1.2, c * 0.9 + 7.4, 3)
    m2 = f(a * 4.3 + 5.2, b * 4.3 + 0.7, c * 4.3 + 2.9, 3)
    ao = sat((0.92 - P.AO[ii]) / 0.5)
    fa = 0.72 + 0.42 * (m1 - 0.5) + 0.36 * (m2 - 0.5) + 0.14 * up - 0.40 * ao
    put(ii, L(FADE_C)[None] * (0.95 + 0.10 * P.n2[ii])[:, None], np.clip(fa, 0.16, 0.94) * np.where(dull[ii], 0.35, 1.0))
    m3 = f(a * 2.1 + 1.9, b * 2.1 + 6.6, c * 2.1 + 0.8, 4)
    put(ii, shade(0x3A3126, ii), 0.17 * sat((m3 - 0.50) / 0.15) * (0.5 + m2))
    m4 = f(a * 3.3 + 7.3, b * 3.3 + 2.8, c * 3.3 + 4.9, 4)
    put(ii, shade(0x70603F, ii, 0.9, 0.2), 0.08 * sat((m4 - 0.55) / 0.12))
    G[ii] += 0.075 + 0.06 * (m2 - 0.5) - 0.03 * sat((m3 - 0.50) / 0.15)

    # ---- dik levhalar: 1–3 cm'lik düz akıntı (en çok %8), üst kenardan inen damla izleri, yatay sürtünme atıkları
    side = body & (np.abs(ny) < 0.93) & (y > 0.95)
    ii, a, b, c = at(side)
    n_ = np.stack([nx[ii], ny[ii], nz[ii]], -1)
    h_ = np.hypot(n_[:, 0], n_[:, 2]) + 1e-6
    u = (a * n_[:, 2] - c * n_[:, 0]) / h_
    q = np.round(n_[:, 0] * 4) * 13.7 + np.round(n_[:, 2] * 4) * 7.3 + np.round(n_[:, 1] * 4) * 3.1
    w = sat((0.93 - np.abs(n_[:, 1])) / 0.12)
    s1_ = f(u * 24 + q, b * 0.55 + q * 0.3, q * 1.7, 2)
    s2_ = f(u * 47 + 3.3 + q, b * 0.8 + 5.1, q * 0.9, 2)
    c1 = f(u * 3.1 + 1.7 + q, b * 1.6 + 2.2, q, 2)
    st = np.maximum(sat((s1_ - 0.58) / 0.08), 0.7 * sat((s2_ - 0.60) / 0.08)) * sat((c1 - 0.38) / 0.2) * w
    lt = sat((0.40 - s1_) / 0.06) * sat((c1 - 0.48) / 0.2) * w
    C[ii] = C[ii] * (1 - 0.085 * st + 0.045 * lt)[:, None]
    # sürtünme atıkları: kümeler halinde, boyu enine göre uzun koyu lekeler ve benekler; kenar yakınında sık
    ek = np.exp(-np.minimum(Ed[ii], 0.2) / 0.030)
    cl = f(u * 2.0 + q, b * 2.6 + q * 0.7 + 4.0, q * 1.3, 3)
    d1 = f(u * 11 + q * 2, b * 74 + q, q * 0.7, 2) + 1.0 * cl + 0.10 * ek
    d2 = f(a * 46 + 2, b * 46 + 5, c * 46 + 8, 2) + 0.8 * cl + 0.16 * ek
    old = f(a * 6 + 4, b * 6 + 1, c * 6 + 9, 2)
    for dd, pay in ((d1, 0.022), (d2, 0.020)):
        t0, t1 = np.quantile(dd, 1 - pay), np.quantile(dd, 1 - pay * 1.7)
        put(ii, C[ii] * 1.09 + 0.0015, 0.6 * ((dd > t1) & (dd <= t0)))
        m_ = dd > t0
        put(ii, np.where((old > 0.52)[:, None], shade(0x503527, ii), shade(0x352E25, ii)), 0.66 * m_)
        G[ii] += 0.04 * m_

    # ---- tavan ve güverte: enine uzun çizik lekeleri (kızıl kahve, koyu), kenar ve ek yerinde sıklaşan kızıl benekler, açık ovulma
    flat = body & (ny > 0.55) & (y > 1.2)
    ii, a, b, c = at(flat)
    hull_ = b < 1.9
    ek = np.exp(-np.minimum(np.minimum(Ed[ii], Sd[ii]), 0.2) / 0.035)
    cl = f(a * 1.9 + 6.1, b, c * 2.3 + 2.3, 3)
    d1 = f(a * 15 + 1.5, b * 5, c * 62 + 3.5, 2) + 0.8 * cl + 0.10 * ek
    d2 = f(a * 34 + 4.5, b * 5, c * 34 + 7.5, 2) + 0.7 * cl + 0.24 * ek
    hot = f(a * 2.6 + 9.2, b * 0.7, c * 2.6 + 1.4, 2)
    for dd, pay, k_ in ((d1, 0.050, 0.62), (d2, 0.045, 0.66)):
        t0, t1 = np.quantile(dd, 1 - pay), np.quantile(dd, 1 - pay * 1.6)
        put(ii, C[ii] * 1.10 + 0.002, 0.55 * ((dd > t1) & (dd <= t0)))
        m_ = dd > t0
        red = (hot > 0.47) | (ek > 0.45)
        put(ii, np.where(red[:, None], shade(0x5C3A2B, ii), shade(0x3A3228, ii)), k_ * m_)
    sc = f(a * 9 + 2, b, c * 9 + 1, 3)
    put(ii, shade(0x786847, ii, 0.9, 0.2), 0.10 * sat((sc - 0.60) / 0.10) + 0.20 * ek * sat((sc - 0.46) / 0.12))
    G[ii] += 0.05 * ek * (sc > 0.5)

    # ---- kuytuda kir: donanımın, menteşenin, kabarıklığın dibi (küçük ve büyük ortam gölgesi)
    ii, a, b, c = at(allp & ((y > 1.16) | (z > 3.3) | (z < -2.9)))
    g_ = sat(1.15 * sat((0.92 - P.AOS[ii]) / 0.45) + 0.75 * sat((0.90 - P.AO[ii]) / 0.45))
    n = f(a * 8 + 1.2, b * 8 + 3.4, c * 8 + 5.6, 3)
    yv = yaw[ii] & (np.abs(a) < 0.64) & (c > 1.15) & (b < 2.80) & (b > 1.80)
    put(ii, shade(0x2A2219, ii), np.where(yv, 0.26, 0.58) * g_ * (0.40 + 1.2 * sat((n - 0.30) / 0.4)))

    # ---- ek yerleri: koyu ince oluk, iki yanında açılmış dudak
    ii, a, b, c = at(cov & pnt & (Sd < 0.03))
    d, wh = Sd[ii], Sw[ii]
    n = f(a * 19 + 1.3, b * 19 + 4.1, c * 19 + 2.7, 3)
    put(ii, shade(0x877C68, ii), 0.55 * sat(1.4 - np.abs(d - wh - 0.007) / 0.008) * sat((n - 0.38) / 0.15))
    put(ii, shade(0x1F1A13, ii), 0.88 * sat((wh + 0.5 * px_ - d) / px_ + 0.3))
    H[ii] -= 0.0018 * sat((wh + 0.004 - d) / 0.006)

    # ---- kenarlar: ince açık atık (altında koyu çerçeve), kızıl kahve benekler
    ii, a, b, c = at((Ed < 0.05) & pnt & ~msh)
    d, j = Ed[ii], Ej[ii]
    k_ = Ew[j] * np.where(rs[ii], 0.55, 1.0) * np.where(b < 1.15, 0.7, 1.0) * np.where(rl_[ii], 0.8, 1.0)
    n1 = f(a * 19 + 1.3, b * 19 + 4.1, c * 19 + 2.7, 3)
    n0 = f(a * 2.6 + 8.3, b * 2.6 + 1.1, c * 2.6 + 6.7, 2)
    n3 = f(a * 37 + 0.8, b * 37 + 6.3, c * 37 + 3.9, 2)
    hi_ = P.hi[ii]
    wd = k_ * (0.0019 + 0.0088 * sat((n1 - 0.42) / 0.25) ** 1.4 * (0.35 + 1.2 * sat((n0 - 0.30) / 0.4)))
    cov_ = lambda w_: sat((w_ - d) / px_ + 0.5) * sat(w_ / (0.35 * px_))
    dk = rs[ii] | near(GUN_C)[ii] | near(GUN2_C)[ii]
    put(ii, C[ii] * 1.10 + 0.002, 0.55 * cov_(wd + 0.004) * (n1 > 0.45))
    put(ii, np.where((n3 > 0.5)[:, None], shade(0x56382A, ii), shade(0x3F3327, ii)), 0.62 * cov_(wd + 0.002))
    met = np.where(dk[:, None], L(0x5E564B)[None] * (0.8 + 0.4 * hi_)[:, None],
                   L(0x7C6E58)[None] * (1 - sat((hi_ - 0.30) / 0.4))[:, None] + L(0xA89983)[None] * sat((hi_ - 0.30) / 0.4)[:, None])
    put(ii, met, 0.80 * cov_(wd * 0.72))
    G[ii] += 0.12 * cov_(wd * 0.72)
    fl = (n3 + 0.55 * f(a * 7.5 + 2.2, b * 7.5 + 0.6, c * 7.5 + 5.1, 3)) * np.exp(-d / 0.055)
    put(ii, shade(0x4F3226, ii), 0.68 * sat((fl - 0.63) / 0.05) * k_ * ~dk)
    # lastik çamurluk ve kanatların kenarı: ovulmuş boz kahve
    ii, a, b, c = at(cov & near(L1.RUB_C))
    d = np.minimum(Ed[ii], 0.2)
    put(ii, shade(0x241E17, ii), 0.55)
    C[ii] = C[ii] * np.where(c < 0, 0.70, 1.0)[:, None]
    n = f(a * 6 + 1.1, b * 6 + 7.2, c * 6 + 3.3, 3)
    n3 = f(a * 29 + 0.8, b * 29 + 6.3, c * 29 + 3.9, 2)
    put(ii, shade(0x5F5340, ii), (0.48 * np.exp(-d / 0.016) * sat((n3 - 0.34) / 0.2) + 0.12 * sat((n - 0.48) / 0.2)) * np.where(c < 0, 0.6, 1.0))
    bn = f(a * 43 + 3, b * 43, c * 43 + 8, 2)
    put(ii, shade(0x6B5C45, ii), 0.42 * (bn > (np.quantile(bn, 0.975) if len(bn) else 1)))

    # ---- cıvata dibinde koyu halka ve pas, dik yüzde aşağı akan ince iz
    hh = f(Bc[:, 0] * 31 + 0.3, Bc[:, 1] * 31 + 1.9, Bc[:, 2] * 31 + 4.4, 1)
    tx = np.nonzero(cov & pnt & ~trk & ~(rec | rs))
    Q = np.stack([x[tx], y[tx], z[tx]], 1)
    Qp = Q + sh(P.pid[tx])
    bo = Bc + sh(pg[Bp])
    d_, j_, _t = L1.yakin(Qp, bo, bo, 0.045)
    ok = d_ < 1
    I_ = (tx[0][ok], tx[1][ok])
    j, d = j_[ok], d_[ok]
    r = Br[j]
    n = f(x[I_] * 23 + 1.3, y[I_] * 23 + 4.1, z[I_] * 23 + 2.7, 3)
    put(I_, shade(0x2E251B, I_), 0.55 * sat(1.5 - np.abs(d - r - 0.002) / 0.009) * (0.5 + n))
    put(I_, shade(0x5A3B26, I_), 0.60 * sat((hh[j] - 0.38) / 0.2) * sat(1.3 - (d - r) / 0.014) * sat((n - 0.34) / 0.2))
    vert = np.nonzero((np.abs(Bn[:, 1]) < 0.75) & (hh > 0.44))[0]
    if len(vert):
        dn = np.stack([Bn[vert, 0] * Bn[vert, 1], Bn[vert, 1] ** 2 - 1, Bn[vert, 2] * Bn[vert, 1]], 1)
        dn /= np.linalg.norm(dn, axis=1)[:, None]
        ln = 0.03 + 0.16 * sat((hh[vert] - 0.44) / 0.3) * (0.5 + f(Bc[vert, 2] * 17, Bc[vert, 0] * 17, Bc[vert, 1] * 17, 1))
        a0 = bo[vert] + dn * Br[vert][:, None]
        d_, j_, t_ = L1.yakin(Qp, a0, a0 + dn * ln[:, None], 0.03)
        ok = d_ < 1
        I_ = (tx[0][ok], tx[1][ok])
        j, d, t = j_[ok], d_[ok], t_[ok]
        fib = f(x[I_] * 70 + z[I_] * 70, y[I_] * 1.2, np.zeros(len(j)) + 2.2, 2)
        hw = np.maximum(Br[vert][j] * (0.95 - 0.5 * t), 0.5 * px_)
        put(I_, shade(0x58391F, I_), 0.46 * (1 - t) ** 0.9 * sat(1.35 - d / hw) * (0.4 + 0.9 * fib))

    def leke(m, dd, w_, k_, col, seed=0.0):
        """Uzaklık alanı dd (dizi) çevresinde w_ yarıçaplı, düzensiz kenarlı leke."""
        jj = np.nonzero(m & (dd < w_ * 1.5))
        if len(jj[0]):
            n_ = f(x[jj] * 13 + seed, y[jj] * 13 + 2 * seed, z[jj] * 13 + 1.7, 3)
            put(jj, shade(col, jj), k_ * sat(1.35 - dd[jj] / w_ * (0.65 + 0.9 * n_)) * (0.45 + 0.8 * n_))

    # ---- tavan: yuvarlak kapak (kızıl kahve, açık çemberli), oval kapağın çizikleri, nişan dürbünlerinin dibi
    rf = yaw & pnt & (ny > 0.5) & (y > 2.78)
    rd = np.hypot(x, z + 0.005)
    ii, a, b, c = at(rf & (np.hypot(x, z) < 0.45))
    for cx, cz in ((0.0, 0.0),):
        rr = np.hypot(a - cx, c - cz)
    n = f(a * 21 + 2, b, c * 21 + 5, 3)
    ii2, a2, b2, c2 = at(rf & (z > 0.74) & (z < 1.26) & (np.abs(x) < 0.52) & (y > 2.865))
    d1 = f(a2 * 13 + 3.5, b2, c2 * 58 + 1.5, 2) + 0.5 * f(a2 * 3 + 2, b2, c2 * 3 + 6, 2)
    t0 = np.quantile(d1, 0.88) if len(d1) else 1.0
    put(ii2, shade(0x4E3428, ii2), 0.60 * (d1 > t0))
    for xc in (-0.290, 0.290):
        leke(rf, np.hypot(x - xc, z - 1.42), 0.19, 0.42, 0x382C1F, xc * 7)
    leke(rf, np.hypot(np.maximum(np.abs(x - 0.01) - 0.22, 0), z - 0.69), 0.075, 0.45, 0x402C1E, 3.0)
    leke(rf, np.hypot(x, z + 1.10), 0.24, 0.35, 0x352A1E, 5.0)

    # ---- delikli basamaklar: ovulmuş açık metal, şaşırtmalı yuvarlak delikler, kenarında kızıl kahve
    stp = body & (ny > 0.9) & (np.abs(y - 1.606) < 0.006) & (np.abs(x) > 0.745) & (np.abs(x) < 1.372) & (z < -0.085) & (z > -0.78)
    ii, a, b, c = at(stp)
    if len(a):
        put(ii, shade(0x5A3628, ii), 0.42 * sat((f(a * 15 + 7, b, c * 15 + 1, 3) - 0.60) / 0.06))
    # kulenin arka omzunda, antenin yanındaki delik kümesi
    shp_ = yaw & pnt & (near(0x3A3528) | body) & (ny > 0.35) & (ny < 0.95) & (y > 1.60) & (y < 2.04) & (z > 0.16) & (z < 0.56) & (np.abs(x) > 0.80)
    ii, a, b, c = at(shp_)
    if len(a):
        v = np.hypot(b - 1.6, c - 0.173)
        row = np.round(v / 0.040)
        cx = (np.abs(a) - 0.80) / 0.042 + 0.5 * np.mod(row, 2)
        rr = np.hypot((cx - np.round(cx)) * 0.042, v - row * 0.040)
        put(ii, L(0x17130D)[None], 0.80 * sat((0.0085 - rr) / px_ + 0.5) * (v > 0.05) * (v < 0.52) * (np.abs(a) < 1.16))

    # ---- motor güvertesinin ızgarası: sık kare tel; altında pervane halkaları. Sol yandaki egzoz kapağı: delikli sac
    gr = msh & (ny > 0.5)
    ii, a, b, c = at(gr)
    n = f(a * 9, b * 9 + 4, c * 9, 3)
    put(ii, L(FADE_C)[None] * (0.86 + 0.25 * P.hi[ii])[:, None], 0.85)
    put(ii, shade(0x3A3022, ii), 0.40 * sat((n - 0.46) / 0.2) + 0.25 * sat((0.9 - P.AO[ii]) / 0.5))
    ii, a, b, c = at(cov & near(L1.VANE_C))
    n = f(a * 9, b * 9 + 4, c * 9, 3)
    put(ii, shade(0x3A3022, ii), 0.45 * sat((n - 0.44) / 0.2))
    ii, a, b, c = at(msh & (ny <= 0.5))
    if len(a):
        n = f(a * 9, b * 9 + 4, c * 5, 3)
        put(ii, L(FADE_C)[None] * 0.62, 0.70)
        put(ii, shade(0x3A2A1E, ii), 0.40 * sat((n - 0.45) / 0.2))

    # ---- yan pancurlar: kanatların arası kirli, dudakları açılmış, dikey kara akıntılar (sıcak hava ve egzoz isi)
    lv = base & pnt & (np.abs(x) > 1.33) & (np.abs(x) < 1.66) & (z < -1.868) & (z > -3.062) & (y > 1.25) & (y < 1.70)
    ii, a, b, c = at(lv)
    if len(a):
        n_o = np.abs(nx[ii]) * 0.853 + ny[ii] * 0.522                # dışa bakma payı
        s1_ = f(c * 21 + 1.7, b * 0.9 + np.sign(a) * 3.1, np.zeros(len(a)) + 0.4, 3)
        s2_ = f(c * 6 + 4.7, b * 0.4, np.sign(a) * 2.0, 2)
        put(ii, shade(0x1E1913, ii), 0.72 * sat((0.55 - n_o) / 0.4))
        put(ii, shade(0x3A3023, ii), 0.50 * sat((n_o - 0.35) / 0.3))
        put(ii, shade(0x271F16, ii), 0.60 * sat((s1_ - 0.46) / 0.14) * (0.45 + 0.8 * s2_))
        put(ii, shade(0x6E6049, ii), 0.34 * sat((0.44 - s1_) / 0.12) * sat((n_o - 0.6) / 0.2))
        put(ii, shade(0x9A8B73, ii), 0.50 * sat(1.4 - Ed[ii] / 0.006) * sat((f(a * 23, b * 23, c * 11 + 3, 2) - 0.40) / 0.15))

    # ---- güverte: kule halkasının çevresi, iki yakıt kapağı, motor kapağının kilitleri, çekme halatının altı
    dkm = base & pnt & (ny > 0.5) & (y > 1.40)
    rr = np.hypot(x, z)
    leke(dkm, np.abs(rr - 1.10), 0.15, 0.42, 0x2C2419, 2.0)
    for s in (1, -1):
        leke(dkm, np.abs(np.hypot(x - s * 0.851, z + 1.41) - 0.10), 0.045, 0.42, 0x33281C, 1.5 + s)
    leke(dkm, np.abs(np.hypot(x + 0.637, z + 1.75) - 0.088), 0.020, 0.70, 0x5E3427, 4.0)
    leke(dkm, np.abs(np.hypot(x - 0.800, z + 2.90) - 0.090), 0.020, 0.60, 0x5E3427, 6.0)
    leke(dkm, np.abs(np.hypot(x, z + 2.372) - 0.112), 0.045, 0.45, 0x4A3226, 7.0)
    # sürücü kapağının çevresi
    leke(dkm, np.abs(np.hypot((x + 0.52), (z - 2.15) * 1.1) - 0.34), 0.05, 0.38, 0x33281C, 8.0)
    # ön yüzde (glasis) far ve kancaların dibi
    gls = base & pnt & (nz > 0.3) & (y > 0.90) & (y < 1.46) & (z > 2.75) & (np.abs(x) < 1.02)
    for s in (1, -1):
        leke(gls, np.hypot(x - s * 0.808, y - 1.16), 0.12, 0.40, 0x33281C, 2.2 + s)
        leke(gls, np.hypot(x - s * 0.565, y - 1.00), 0.11, 0.42, 0x3A291C, 5.2 + s)

    wb = base & pnt & (np.abs(x) < 1.0) & (z > 3.3) & (y > 0.895) & (y < 0.985) & (nz > 0.1)
    ii, a, b, c = at(wb)
    n = f(a * 37 + 1.3, b * 37 + 2.2, c * 37 + 5.1, 2)
    tt = np.exp(-((b - 0.934) / 0.020) ** 2)
    put(ii, shade(0x8C7C62, ii), 0.50 * tt * sat((n - 0.28) / 0.3))
    put(ii, shade(0x4A3022, ii), 0.50 * tt * sat((n - 0.60) / 0.08))
    put(ii, shade(0x2A2219, ii), 0.55 * np.exp(-((b - 0.962) / 0.006) ** 2))

    # ---- arka levha ve ön alt levha: enine değil dikine paslı kahve lekeler, damla izleri
    bk = base & pnt & (nz < -0.6) & (z < -3.0) & (y > 0.55)
    ii, a, b, c = at(bk)
    s1_ = f(a * 9 + 2.7, b * 1.1 + 0.4, np.zeros(len(a)) + 1.9, 3)
    s2_ = f(a * 5 + 7.7, b * 6 + 1.4, np.zeros(len(a)) + 4.9, 3)
    put(ii, shade(0x53392A, ii), 0.42 * sat((s1_ - 0.47) / 0.18) * sat(0.35 + 1.0 * s2_))
    put(ii, shade(0x2B231A, ii), 0.40 * sat((s2_ - 0.54) / 0.14))
    fr_ = base & pnt & (nz > 0.25) & (z > 3.0) & (y < 1.02) & (y > 0.45) & (np.abs(x) < 1.02)
    ii, a, b, c = at(fr_)
    n = f(a * 5 + 3.3, b * 5 + 1.1, c * 5 + 0.9, 3)
    s1_ = f(a * 31 + 1.3, b * 2.0, np.zeros(len(a)) + 5.5, 2)
    put(ii, shade(0x67583F, ii, 0.9, 0.2), 0.14 * sat((n - 0.30) / 0.35))
    put(ii, shade(0x352B1F, ii), 0.30 * sat((s1_ - 0.56) / 0.10) * sat((n - 0.40) / 0.2))
    put(ii, shade(0x2A2118, ii), 0.26 * (nz[ii] > 0.3) * (ny[ii] < 0))

    # ---- kulenin yan duvarı: gövdelerin arkasında kuru toz ve açık ovulma, alt yarısında kir benekleri
    tw = yaw & body & (np.abs(nx) > 0.7) & (np.abs(x) > 0.60) & (np.abs(x) < 0.74)
    ii, a, b, c = at(tw)
    n = f(a * 4 + 3.3, b * 4 + 1.1, c * 4 + 0.9, 3)
    bn = f(a * 33 + 3.3, b * 33 + 1.1, c * 33 + 0.9, 2)
    put(ii, shade(0x2E251B, ii), 0.50 * sat((2.15 - b) / 0.35) * sat((bn - 0.60) / 0.06))
    put(ii, shade(0x7B7059, ii, 0.9, 0.2), 0.26 * sat((n - 0.46) / 0.2) * sat((b - 2.45) / 0.15))
    crd = pit_ & pnt & (near(0x3A3426) | near(0x3F3929))               # beşiğin karnı: dönerken ovulan yüz, yağlı toz
    ii, a, b, c = at(crd)
    br = f(a * 80 + 1.1, np.arctan2(b - PITCH[1], c - PITCH[2]) * 1.6, np.sign(a) * 3.3, 2)
    put(ii, shade(0x5E5340, ii), 0.14 + 0.55 * (br - 0.5))

    # ---- sarı yansıtıcılar: alacalı turuncu sarı, kirli kenarlı (yazısız)
    ii, a, b, c = at(cov & (near(0x8A6512) | near(YEL_C)))
    n = f(a * 31 + 3.3, b * 31 + 1.1, c * 31 + 0.9, 3)
    put(ii, L(0xC48E1E)[None] * (0.8 + 0.4 * P.hi[ii])[:, None], 0.80 * sat((n - 0.34) / 0.2))
    put(ii, shade(0x5A3A18, ii), 0.60 * sat((n - 0.60) / 0.08) + 0.35 * sat((0.9 - P.AOS[ii]) / 0.3))

    # ---- arama radarı: neredeyse kara, soluk dikey akıntı, kenarında ince kahve sürtünme; işaret mat kırmızı
    ii, a, b, c = at(rs & pnt & ~near(SIGN_C))
    s1_ = f(a * 17 + 2.1, b * 0.9 + 1.0, np.sign(nz[ii]) * 4.0, 3)
    n = f(a * 5 + 3.3, b * 5 + 1.1, c * 5 + 0.9, 3)
    put(ii, shade(0x3A3B3C, ii), 0.15 * sat((s1_ - 0.52) / 0.15) + 0.10 * sat((n - 0.5) / 0.2))
    put(ii, shade(0x141414, ii), 0.26 * sat((0.44 - s1_) / 0.12) + 0.45 * sat((-nz[ii] - 0.2) / 0.4))
    G[ii] += 0.05
    ii, a, b, c = at(cov & near(SIGN_C))
    n = f(a * 33 + 3.3, b * 33 + 1.1, c * 33 + 0.9, 3)
    put(ii, shade(0x3A211B, ii), 0.55 * sat((n - 0.50) / 0.15))

    # ---- izleme radarının kubbesi: ince çizikler, üstünde toz
    dm = rl_ & body & (z > 2.50)
    ii, a, b, c = at(dm)
    put(ii, shade(0x5E4A2C, ii, 0.9, 0.2), 0.34)
    d1 = f(a * 9 + 2, b * 60 + c * 20, c * 9, 2) + 0.7 * f(a * 3, b * 3 + 2, c * 3, 2)
    t0 = np.quantile(d1, 0.975) if len(d1) else 1.0
    put(ii, shade(0x8D826D, ii), 0.30 * (d1 > t0))
    G[ii] += 0.11

    # ---- yürüyüş takımı: palet koyu çelik-kahve, kenarları parlamış; tekerler kirli koyu kahve, göbek ve jant dudağı ovulmuş
    P.H, P.GL = H, G
    C = L1.track_paint(P, C, near)
    wl = L1.wheels_list()
    WR_, WD_ = np.full(shp, 9.0, np.float32), np.zeros(shp, np.float32)
    wm = base & pnt & (np.abs(x) > 1.02) & (np.abs(x) < 1.66) & (y < 1.12)
    for (xc, zc, yc, R_, kd_) in wl:
        jj = np.nonzero(wm & (x * xc > 0) & (np.abs(z - zc) < R_ * 1.03) & (np.abs(y - yc) < R_ * 1.03))
        r_ = np.hypot(z[jj] - zc, y[jj] - yc) / R_
        ok = r_ < 1.03
        jj = (jj[0][ok], jj[1][ok])
        WR_[jj] = r_[ok]
        WD_[jj] = sat(0.5 - 0.5 * (y[jj] - yc) / R_)
    red = near(L1.REDDOT_C)
    ii, a, b, c = at((WR_ < 2) & ~red)
    n = f(a * 7 + 1.9, b * 7 + 0.4, c * 7 + 3.8, 3)
    put(ii, shade(0x352A1A, ii), 0.70 + 0.45 * (n - 0.5))
    C[ii] = C[ii] * (1 - 0.25 * sat((0.64 - WR_[ii]) / 0.10))[:, None]
    C = SP.wheel_paint(P, C, wl, dust=0x6B5A3C, mud=0x38291B, dried=0x564530, kd=0.15, km=0.50, steel=0x85755E, rust=0x4A2F1E, polish=0xA08C70)
    ii, a, b, c = at((WR_ < 2) & (P.cls == K_.EARTH) & ~trk)
    r_, lo_ = WR_[ii], WD_[ii]
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    n = f(a * 21 + 0.9, b * 21 + 4.4, c * 21 + 7.1, 3)
    out_ = np.abs(nx[ii]) > 0.5
    put(ii, shade(0x7A6F5A, ii) / en[:, None], 0.46 * (r_ < 0.20) * out_ * sat((n - 0.34) / 0.2))
    put(ii, shade(0x7D705A, ii) / en[:, None], 0.46 * np.exp(-((r_ - 0.885) / 0.030) ** 2) * (0.35 + 0.9 * lo_) * sat((n - 0.30) / 0.3))
    put(ii, shade(0x5E4C38, ii) / en[:, None], 0.40 * np.exp(-((r_ - 0.66) / 0.13) ** 2) * lo_ * sat((n - 0.38) / 0.25))
    ii = np.nonzero(cov & red)
    C[ii] = shade(0x8E2A1E, ii)
    C = SP.tyre_paint(P, C, near, [w_[:4] for w_ in wl if w_[4] != 's'], rubber=0x201B14, dust=0x5E4D36, mud=0x30261B, dried=0x4A3E2E, k=0.50, kd=0.25)
    H, G = P.H.copy(), P.GL.copy()

    # ---- toz ve çamur: alt gövde, süspansiyon, yan taşmanın altı
    low = cov & base & ~trk & (P.cls == K_.PAINT) & pnt
    P.H, P.GL = H, G
    ii, a, b, c = at(low & (y < 1.05) & (np.abs(x) < 1.30) & (z < 3.2) & (z > -2.9))          # tekerlerin arkası: karanlık, kirli
    n = f(a * 6 + 1.9, b * 6 + 0.4, c * 6 + 3.8, 3)
    put(ii, shade(0x32281B, ii), 0.64 + 0.40 * (n - 0.5))
    dg = sat((1.16 - y) / 0.60) ** 1.2 * (0.35 + 0.65 * f(x * 2.7 + 5.5, y * 2.7, z * 2.7 + 1.2, 3))
    C = np.where(low[..., None], mix(C, L(DUST) * (0.85 + 0.25 * P.n2)[..., None], 0.15 * dg), C)
    hp = low & (np.abs(x) < 1.06) & (y < 1.05) & (np.abs(ny) < 0.9)
    C = SP.mud_band(P, C, hp & (z < 3.0) & (z > -2.9), 0.42, 1.05, k=0.70, mud=0x3E3428, dried=0x5F523F)
    C = SP.mud_band(P, C, hp & ((z >= 3.0) | (z <= -2.9)), 0.45, 0.95, k=0.42, mud=0x3E3428, dried=0x63553F)
    lip = low & (np.abs(x) > 1.56) & (y < 1.30) & (y > 1.10)
    C = SP.mud_band(P, C, lip, 1.14, 1.34, k=0.34, mud=0x43382A, dried=0x6B5D46)
    fend = cov & base & near(L1.RUB_C)
    C = SP.mud_band(P, C, fend, 0.70, 1.20, k=0.22, mud=0x33291D, dried=0x55452F)
    under = low & (ny < -0.5) & (y < 1.30)
    C = SP.mud_band(P, C, under, 0.0, 2.4, k=0.70, mud=0x3E3428, dried=0x5F523F)

    # ---- egzoz ve sıcak hava: sol yanda kapağın arka ucundan pancura uzanan is
    so = base & (x > 1.40) & (y > 1.22) & (y < 1.52) & pnt
    ii, a, b, c = at(so)
    n = f(a * 7, b * 7, c * 4, 3)
    put(ii, L(0x17130E)[None] * (0.85 + 0.3 * P.n2[ii])[:, None], 0.66 * np.exp(-((c + 1.72) / 0.22) ** 2) * (0.45 + 0.8 * n))

    # ---- silah çeliği: koyu, sıcak gri; yiv sırtları ve kelepçeler ovulmuş; ikinci ağızda is (koşucu yalnız TIP'i işler)
    gun = rec & pnt & (near(GUN_C) | near(GUN2_C))
    ii, a, b, c = at(gun)
    n = f(a * 26, b * 26, c * 9, 3)
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    g2 = near(GUN2_C)[ii]
    col = np.where(g2[:, None], shade(0x47423A, ii), shade(0x444240, ii, 0.84, 0.32))
    col = col + (shade(0x4A3828, ii) - col) * (0.35 * sat((n - 0.52) / 0.2))[:, None]
    crv = sat((P.AOS[ii] - 0.80) / 0.15)
    wr = (n > np.where(g2, 0.62, 0.68)) & (crv > 0.5)
    C[ii] = col / en[:, None]
    P.cls[ii] = np.where(wr, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    I_ = (ii[0][wr], ii[1][wr])
    C[I_] = L(0x80705A)[None] * (0.72 + 0.40 * P.hi[I_])[:, None]
    G[ii] += np.where(wr, -0.08, 0.15)
    t2 = np.array(PITCH) + np.array(TIPS[1])
    d2 = np.sqrt((a - t2[0]) ** 2 + (b - t2[1]) ** 2 + (c - t2[2]) ** 2)
    put(ii, L(0x17150F)[None], 0.85 * sat(1 - d2 / SOOT) ** 1.5)

    upf = (sat((ny - 0.25) / 0.6) * (cov & (body | lite) & (P.cls == K_.PAINT)))[..., None]
    lum = (C @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    C = np.clip(lum + (C - lum) * (1 + 0.18 * upf), 0, 1)

    # ---- koşucunun 7 cm aralıklı dikey şeridi geniş düz levhada oluklu sac gibi duruyor: yalnız izi kalır
    P.H, P.GL = H, G
    P.C = SP.soften_streaks(P, C, WEAR, keep=0.12, mask=cov & (P.cls == K_.PAINT))
    print('KENAR duzeyi 1 olan yuz', L1.drop_rims(), flush=True)   # yalnız uzak görünüş: saclar yerinde kalsın


# ================================================================ kurulum
def build(g):
    with g.part('base'):
        print('PALET', L1.build_hull(g))
    with g.part('yaw'):
        turret_body(g)
        chin(g)
        lip_and_ring(g)
        for s in sides(g):
            shoulder(g)
            if s < 0:
                cup(g)
        rear_blocks(g)
        rear_side_left(g)
        with g.at(Sc(-1, 1, 1)):
            rear_side_right(g)
        roof(g)
        neck(g)
    T_ = Tr(-PITCH[0], -PITCH[1], -PITCH[2])
    with g.part('pitch'):
        with g.at(T_):
            for s in sides(g):
                housing(g)
                hump(g)
                housing_doors(g)
    with g.part('recoil'):
        with g.at(T_):
            for s in sides(g):
                barrel(g)
    lp = g.parallel(TRK)
    with g.part(lp):
        track_radar(g)
    sp = g.spin(SRC)
    with g.part(sp):
        search_radar(g)
    cull_hidden(g)
    L1.uzak_duzey(g, kalan=(sp,))
    with g.part('pitch'), g.at(T_):
        for s in sides(g):
            L1.yem(g, (0.90, 2.34, 0.13))
    with g.part('recoil'), g.at(T_):          # ağızdaki halkaları taşıyan çubuklar
        for s in sides(g):
            for k in range(4):
                with g.at(Tr(GX, 2.36, 0) @ Rz(k * math.pi / 2)):
                    L1.serit(g, (0.063, 0, 3.738), (0.063, 0, 4.202), 0.0125, col=GUN2_C, lvl=k % 2)      # ikisi uzakta da kalır: namlunun boyu değişmesin
    with g.part('yaw'):                       # yedek nişangâhın iki dikmesi
        for x in (0.269, 0.331):
            L1.serit(g, (x, 2.952, 1.262), (x, 3.134, 1.262), 0.011, col=0x6B6350)
    if any('toplar.py' in a for a in sys.argv) and not any(a.startswith('--sekil') for a in sys.argv):
        _ISLE['E'], _ISLE['B'] = L1.keskinler(g)
        _ISLE['parts'] = list(g.parts)
        print('KENAR', len(_ISLE['E'][0]), 'CIVATA', len(_ISLE['B'][0]), flush=True)
        A.kes(g)
