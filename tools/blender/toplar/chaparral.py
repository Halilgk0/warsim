# Improved Chaparral (M54A2 atış istasyonu, M730A2 paletli taşıyıcı; 1986'dan sonraki görünüş: ısıl görüş başlıklı)
# (2027-01-02, chaparral modelcisi). Taşıyıcı _m730.py'de; burada kaide, kule, atış kolları, raydaki dört füze (yalnız dış
# görünüş) ve boya kancası.
# Düzen (kullanıcının altı resmi; gerçek fotoğraflar ve ölçüler plan.md'de):
#   kaide: sekizgen iki katlı taban (üst katı kaburgalı), yuvarlak gövde, önünde ve arkasında bakım kapağı
#   kule: dik yanaklı kutu gövde, iki yanında yuvarlak omuzlar, ortada yatık yarım silindir kapak (önü cam, arkası sac), önde
#       aşağı sarkan sivri önlük, arkada iklim cihazı (kabartma panjur ve fan), iki kırbaç anten, boru basamaklar
#   kollar: iki yanda göbek ve yamuk kulaklar; her yanda altlı üstlü iki ray, rayları içten kavrayan üçgen kesitli taşıyıcılar;
#       solda iki rayın arasında ısıl görüş başlığı (açık duran iki parçalı kapağıyla)
# Parçalar: base taşıyıcı ve kaide; yaw kule; pitch kollar, raylar, ısıl görüş; ms0..ms3 füzeler (sol üst, sağ üst, sol alt,
# sağ alt); recoil boş.
import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import _m730 as C7  # noqa: E402
from _m730 import *  # noqa: E402,F401,F403

BOYA = 0x4E5540        # Forest Green, FS 34079 (tek renk; 1975'ten sonraki ABD Ordusu yeşili)
PRIMER = 0x979070
RUST = 0x5E4630
DUST = 0x5C5342
MUD = 0x54483A
WEAR = 0.60
BEVEL = 0.008
SOOT = 0.01
PITCH = (0.0, 2.942, -0.030)
DX = 0.859                     # füzelerin yan yeri
DYS = {(1, 1): 0.320, (1, -1): -0.294, (-1, 1): 0.262, (-1, -1): -0.263}      # dikey yer (solda ısıl görüş için açık)
ZN, LR = 1.448, 2.91           # füze ucu (beşik ekseninde) ve boyu
TIP = (0.0, 0.0, ZN)
TIPS = [(DX, DYS[1, 1], ZN), (-DX, DYS[-1, 1], ZN), (DX, DYS[1, -1], ZN), (-DX, DYS[-1, -1], ZN)]
RECOIL = (0.0, 0.0)
ELEV = (-9.0, 90.0)
LOD_TRIS = (26000, 4800)
UV_SHAPE = 'CONCAVE'

# kaide ve kule ölçüleri
RD, YB0, YF0, YB1, YB2, YBS, YDL, YDR = 0.540, C7.YD, 1.426, 1.440, 1.496, 1.526, 2.048, 2.121
TX, TY0, TYF, TYR, TZ0, TZ1 = 0.566, 2.130, 2.895, 2.882, -0.628, 0.745
CY, CZ, CR = 2.940, -0.015, 0.492          # camlı kapağın silindiri
RF = CR + 0.020                            # kapağın yan çerçevesinin yarıçapı
CX, XG = 0.436, 0.400                      # çerçevenin dış yüzü, camın yarı eni
SHO = [(-0.628, 2.882), (-0.485, 2.949), (-0.376, 3.070), (-0.290, 3.162), (-0.190, 3.228), (-0.080, 3.260), (0.020, 3.259), (0.110, 3.219), (0.210, 3.160),
       (0.325, 3.094), (0.622, 2.924), (0.745, 2.895)]      # omuz profili (z, y)
OLV = 0x69633F         # füze gövdesi
OLV2 = 0x746C45        # füze kanadı
GREY_N = 0x4A4D52      # başlık (koyu gri)
RAIL_C = 0x26241F       # raylar: kahverengiye çalan siyah (siyah sınıf: boya kancası bunu tanır)
ALU_C = 0x8E9089


def octo(a, c):
    return [(a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a), (c, -a), (a, -c)]


def on_deck(y):
    """Yatay levha çerçevesi: x yana, yerel y = −z, z yukarı."""
    return frame_of(Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), (0, y, 0))


# ================================================================ kaide (base)
def pedestal(g):
    """Sekizgen taban: dibinde cıvatalı etek, alt kat, çıkıntılı flanş, kaburgalı üst kat, eğik geçiş; yuvarlak gövde,
    üstünde bilezik; önde ve arkada cıvatalı kapak."""
    flat = lambda a, c: [(x, -z) for (x, z) in octo(a, c)]
    T = on_deck(YB0)
    ring_slab(g, T, flat(0.604, 0.476), flat(0.580, 0.460), 0.012)                      # etek
    for i in range(8):                                                               # alt kat (üstü flanşın altında)
        o = octo(0.582, 0.462)
        (xa, za), (xb, zb) = o[i], o[(i + 1) % 8]
        poly(g, [[(xa, YB0 + 0.012, za), (xb, YB0 + 0.012, zb), (xb, YF0, zb), (xa, YF0, za)]], (xa + xb, 0, za + zb))
    ring_slab(g, T, flat(0.622, 0.494), flat(0.598, 0.478), YB1 - YB0, t0=YF0 - YB0)  # flanş
    poly(g, [[(x, YF0, z) for (x, z) in octo(0.622, 0.494)], [(x, YF0, z) for (x, z) in octo(0.582, 0.462)]], (0, -1, 0), lvl=1)
    slab(g, T, flat(0.600, 0.480), YB2 - YB0, [[(0.566 * math.cos(2 * math.pi * k / 48), 0.566 * math.sin(2 * math.pi * k / 48)) for k in range(48)]], t0=YB1 - YB0)
    # eğik geçiş ve gövde
    prof = [(0.566, YB2), (RD + 0.004, YBS), (RD, YBS + 0.004), (RD, YDL - 0.004), (RD - 0.004, YDL), (RD + 0.001, YDL + 0.006), (RD + 0.001, YDR - 0.006), (RD - 0.006, YDR), (0.49, YDR)]
    lathe_sec(g, (0, 0, 0), 'y', prof, 48)
    with g.lvl(1):
        U, F = octo(0.600, 0.480), octo(0.604, 0.476)
        long_ribs = (-0.350, -0.297, -0.196, -0.107, -0.024, 0.024, 0.107, 0.201, 0.300, 0.352)
        for i in range(8):
            a, b = Vector((U[i][0], 0, U[i][1])), Vector((U[(i + 1) % 8][0], 0, U[(i + 1) % 8][1]))
            mid, L = (a + b) / 2, (b - a).length
            n = Vector((mid.x, 0, mid.z)).normalized()
            M = basis((mid.x, 0, mid.z), tuple(n), (0, 1, 0))
            for x in (long_ribs if L > 0.4 else (-0.020, 0.020)):
                with g.at(M):
                    hexa(Drop(g, tuple(-n), (0, -1, 0)), [(x - 0.0055, YB1, 0), (x + 0.0055, YB1, 0), (x + 0.0055, YB2 + 0.001, 0), (x - 0.0055, YB2 + 0.001, 0),
                                                          (x - 0.0055, YB1, 0.021), (x + 0.0055, YB1, 0.021), (x + 0.0055, YB2 + 0.001, 0.015), (x - 0.0055, YB2 + 0.001, 0.015)])
            slab(g, M, rc(-L / 2, YB2 - 0.007, L / 2, YB2 + 0.002), 0.006)
            with g.lvl(2):
                # eteğin ve flanş altının cıvataları
                fa, fb = Vector((F[i][0], 0, F[i][1])), Vector((F[(i + 1) % 8][0], 0, F[(i + 1) % 8][1]))
                fm, fl_ = (fa + fb) / 2, (fb - fa).length
                u = (fb - fa).normalized()
                nb = 7 if fl_ > 0.4 else 2
                for k in range(nb):
                    p = fm + u * (fl_ * ((k + 0.5) / nb - 0.5)) - n * 0.010
                    rv(g, (p.x, YB0 + 0.012, p.z), (0, 1, 0), 0.0105)
                    q = fm + u * (fl_ * ((k + 0.5) / nb - 0.5)) + n * 0.008
                    rv(g, (q.x, YF0, q.z), (0, -1, 0), 0.0095)
        # bakım kapakları: gövdeye oturan kavisli sac (arkada ve önde)
        ha = math.asin(0.253 / RD)
        for sg in (-1, 1):
            ang = [math.pi / 2 - ha + 2 * ha * k / 10 for k in range(11)]
            ring = lambda r, y: [(r * math.cos(a), y, sg * r * math.sin(a)) for a in ang]
            rad = lambda c: Vector((c.x, 0, c.z))
            y0, y1 = 1.538, 2.036
            strip(g, ring(RD + 0.006, y0), ring(RD + 0.006, y1), rad)
            strip(g, ring(RD, y0), ring(RD + 0.006, y0), (0, -1, 0))
            strip(g, ring(RD, y1), ring(RD + 0.006, y1), (0, 1, 0))
            for e in (0, -1):
                a = ang[e]
                p, q = (RD * math.cos(a), sg * RD * math.sin(a)), ((RD + 0.006) * math.cos(a), sg * (RD + 0.006) * math.sin(a))
                poly(g, [[(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]], (1 if e == 0 else -1, 0, sg * 0.5))
            with g.lvl(2):
                for a in (ang[0] + 0.070, ang[-1] - 0.070):
                    for y in (y0 + 0.055, y1 - 0.065):
                        rv(g, ((RD + 0.006) * math.cos(a), y, sg * (RD + 0.006) * math.sin(a)), (math.cos(a), 0, sg * math.sin(a)), 0.0125)
        # önde kısa silindir (kablo kutusu), iki yanda güverte kapakları
        cyl(g, (-0.010, 1.424, 0.655), 0.058, 0.140, 'y', n=18, bev=0.007)
        cyl(g, (-0.010, 1.498, 0.655), 0.034, 0.010, 'y', n=12)
        cyl(g, (0.130, 1.404, 0.700), 0.034, 0.100, 'y', n=14, bev=0.006)
        for s in (1, -1):
            cyl(g, (s * 0.668, YB0 + 0.008, -0.010), 0.052, 0.016, 'y', n=20, bev=0.003)
            cyl(g, (s * 0.668, YB0 + 0.022, -0.010), 0.026, 0.014, 'y', n=12, bev=0.003)
            with g.lvl(2):
                box(g, (s * 0.668, YB0 + 0.032, -0.010), (0.030, 0.008, 0.008), STEEL_C, STEEL)


# ================================================================ kule (yaw)
def arc(R, a0, a1, n):
    """Camlı kapağın yayı: 0° arka, 90° tepe, 180° ön → [(y, z)]."""
    return [(CY + R * math.sin(math.radians(a0 + (a1 - a0) * k / n)), CZ - R * math.cos(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def arc_m(R, a, x=0.0):
    """Yayın a açısındaki noktasında yüzey çerçevesi: z dışa, x = +x, y teğet (yukarı)."""
    (y, z), = arc(R, a, a, 1)[:1]
    n = Vector((0, math.sin(math.radians(a)), -math.cos(math.radians(a))))
    up = Vector((0, math.cos(math.radians(a)), math.sin(math.radians(a))))
    return frame_of(Vector((-1, 0, 0)), up, n, (x, y, z)), n


def shell_x(g, x0, x1, R, a0, a1, n, col=None, cls=PAINT, lvl=None, pat=None):
    P = arc(R, a0, a1, n)
    strip(g, [(x0, y, z) for (y, z) in P], [(x1, y, z) for (y, z) in P], lambda c: Vector((0, c.y - CY, c.z - CZ)), col, cls, pat=pat, lvl=lvl)


def edge_x(g, x, R0, R1, a0, a1, n, sx, lvl=None):
    """Yayın yan kenarı (x düzleminde halka dilimi), sx yönüne bakar."""
    A, B = arc(R0, a0, a1, n), arc(R1, a0, a1, n)
    strip(g, [(x, y, z) for (y, z) in A], [(x, y, z) for (y, z) in B], (sx, 0, 0), lvl=lvl)


def edge_a(g, x0, x1, R0, R1, a, sgn, lvl=None):
    """Yayın uç kenarı (a açısında), teğet yönüne (sgn) bakar."""
    (y0, z0), = arc(R0, a, a, 1)[:1]
    (y1, z1), = arc(R1, a, a, 1)[:1]
    t = Vector((0, math.cos(math.radians(a)), math.sin(math.radians(a)))) * sgn
    poly(g, [[(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]], tuple(t), lvl=lvl)


def roof_y(z):
    """Ortadaki ön çatının yüksekliği (kapağın önü ile önlük arası)."""
    return 2.942 + (2.880 - 2.942) * (z - 0.44) / (TZ1 - 0.44)


def turret_body(g):
    ring = [(0.500 * math.cos(2 * math.pi * k / 32), TY0, 0.500 * math.sin(2 * math.pi * k / 32)) for k in range(32)]
    poly(g, [[(TX, TY0, TZ0), (TX, TY0, TZ1), (-TX, TY0, TZ1), (-TX, TY0, TZ0)], ring], (0, -1, 0))
    for s in (1, -1):
        X = s * TX
        side = [(X, TY0, TZ0), (X, TY0, TZ1)] + [(X, y, z) for (z, y) in reversed(SHO)]
        poly(g, [side], (s, 0, 0))
        # omuzun yuvarlak üstü
        strip(g, [(X, y, z) for (z, y) in SHO], [(s * CX, y, z) for (z, y) in SHO], lambda c: Vector((0, c.y - 2.80, (c.z + 0.02) * 0.9)))
        M = basis((X, 0, 0), (s, 0, 0), (0, 1, 0))
        u = lambda z: -s * z
        with g.lvl(1):
            # dikey dikişler, alt ve ön kenar katı, omuzun kenar fitili
            for z in (-0.480, 0.621):
                slab(g, M, rc(u(z) - 0.006, TY0 + 0.014, u(z) + 0.006, 2.922 if z > 0 else 2.944), 0.005)
            a, b = sorted((u(TZ0), u(TZ1)))
            slab(g, M, rc(a, TY0, b, TY0 + 0.014), 0.006)
            a, b = sorted((u(TZ1), u(TZ1 - 0.012)))
            slab(g, M, rc(a, TY0 + 0.014, b, TYF - 0.002), 0.005)
            a, b = sorted((u(TZ0), u(TZ0 + 0.012)))
            slab(g, M, rc(a, TY0 + 0.014, b, TYR), 0.005)
            out = [(u(z), y) for (z, y) in SHO[1:-1]]
            low = [(u(z), y - 0.012) for (z, y) in SHO[1:-1]]
            slab(g, M, out + low[::-1], 0.004)
            # omuzun arkasındaki tutamak
            hp = [(s * 0.506, 3.135, -0.318), (s * 0.506, 3.190, -0.352), (s * 0.506, 3.125, -0.440), (s * 0.506, 3.030, -0.525), (s * 0.506, 2.955, -0.590), (s * 0.506, 2.905, -0.578)]
            tube(g, rounded(hp, 0.045), 0.0095, None, PAINT, n=8)
        with g.lvl(2):
            for (z, y) in ((-0.318, 3.136), (-0.578, 2.903)):
                cyl(g, (s * 0.506, y + 0.002, z), 0.017, 0.006, 'y', n=10)
            # kenar boyunca çizgi cıvatalar
            for z in (-0.56, 0.69):
                for y in (2.24, 2.52, 2.78):
                    rv(g, (X, y, z), (s, 0, 0), 0.0095)
    poly(g, [[(TX, TY0, TZ1), (-TX, TY0, TZ1), (-TX, TYF, TZ1), (-CX, TYF, TZ1), (-CX, 2.880, TZ1), (CX, 2.880, TZ1), (CX, TYF, TZ1), (TX, TYF, TZ1)]], (0, 0, 1))
    poly(g, [[(TX, TY0, TZ0), (-TX, TY0, TZ0), (-TX, TYR, TZ0), (TX, TYR, TZ0)]], (0, 0, -1))
    # omuzların iç yanakları (çatı ile omuz arasında, ön tarafta açıkta kalan)
    for s in (1, -1):
        f = [(s * CX, y, z) for (z, y) in SHO if z > 0.30]
        poly(g, [f + [(s * CX, roof_y(TZ1), TZ1), (s * CX, roof_y(0.44), 0.44), (s * CX, 2.90, 0.325)]], (-s, 0, 0))
    # ön çatı: kapağın önünden önlüğe; kat kuşakları
    poly(g, [[(CX, roof_y(0.43), 0.43), (-CX, roof_y(0.43), 0.43), (-CX, roof_y(TZ1), TZ1), (CX, roof_y(TZ1), TZ1)]], (0, 1, 0.2))
    vz = Vector((0, roof_y(TZ1) - roof_y(0.44), TZ1 - 0.44)).normalized()
    nz = Vector((1, 0, 0)).cross(vz) * -1
    Mr = frame_of(Vector((-1, 0, 0)), vz, nz, (0, roof_y(0.44), 0.44))
    vv = lambda z: (z - 0.44) / vz.z
    with g.lvl(1):
        slab(g, Mr, rc(-CX + 0.006, vv(0.565), CX - 0.006, vv(0.602)), 0.006)
        slab(g, Mr, rc(-CX + 0.006, vv(0.612), CX - 0.006, vv(0.622)), 0.010)
        slab(g, Mr, rc(-CX + 0.012, vv(0.688), CX - 0.012, vv(0.738)), 0.006)
    with g.lvl(2):
        for k in range(9):
            rv(g, tuple(Mr @ Vector((-0.400 + 0.100 * k, vv(0.583), 0.006))), tuple(nz), 0.0075)
        for x in (0.384, 0.274, 0.164, 0.056):
            for s in (1, -1):
                rv(g, tuple(Mr @ Vector((s * x, vv(0.708), 0.006))), tuple(nz), 0.0095)
    # ön yüz: dikey kuşaklar, yarıklar, cıvatalar; üstte kaldırma gözü ve kulağı
    Mf = basis((0, 0, TZ1), (0, 0, 1), (0, 1, 0))
    with g.lvl(1):
        for s in (1, -1):
            a, b = sorted((s * 0.471, s * 0.535))
            slab(g, Mf, rc(a, TY0 + 0.004, b, TYF - 0.006), 0.010)
            a, b = sorted((s * 0.438, s * 0.461))
            slab(g, Mf, rc(a, TY0 + 0.004, b, 2.868), 0.014)
            a, b = sorted((s * 0.548, s * 0.566))
            slab(g, Mf, rc(a, TY0 + 0.004, b, TYF - 0.002), 0.005)
            for (y0, y1) in ((2.694, 2.741), (2.583, 2.652), (2.16, 2.31)):
                slab(g, Mf, rc(s * 0.505 - 0.0035, y0, s * 0.505 + 0.0035, y1), 0.0112, col=DARK_C, t0=0.010)
            # kulak: çatının önüne taşan köşebent; halkalı cıvata
            boxr(g, min(s * 0.478, s * 0.532), max(s * 0.478, s * 0.532), TYF - 0.014, TYF - 0.004, TZ1 - 0.002, TZ1 + 0.034)
            cyl(g, (s * 0.505, TYF - 0.030, TZ1 + 0.018), 0.008, 0.090, 'y', STEEL_C, STEEL, n=8)
            cyl(g, (s * 0.505, TYF + 0.004, TZ1 + 0.018), 0.017, 0.012, 'y', STEEL_C, STEEL, n=6)
            torus(g, (s * 0.505, TYF + 0.034, TZ1 + 0.018), 'z', 0.019, 0.0065, STEEL_C, STEEL, n=14, m=6)
        cyl(g, (0.505, TYF + 0.006, 0.690), 0.014, 0.008, 'y', STEEL_C, STEEL, n=8)
        cyl(g, (-0.505, TYF + 0.006, 0.690), 0.014, 0.008, 'y', STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for s in (1, -1):
            for (x, y) in ((0.526, 2.838), (0.482, 2.838), (0.482, 2.512), (0.526, 2.512), (0.482, 2.215), (0.526, 2.215)):
                rv(g, (s * x, y, TZ1 + 0.010), (0, 0, 1), 0.0085)
            for y in (2.800, 2.641, 2.484, 2.330, 2.180):
                rv(g, (s * 0.4485, y, TZ1 + 0.014), (0, 0, 1), 0.0085)


def canopy(g):
    """Yatık yarım silindir kapak: önü cam, arkası sac; iki yanda perçinli yay çerçeve; havalandırma kutusu, mandal kolu."""
    A0, A1 = -2.0, 178.0
    for s in (1, -1):
        X = s * CX
        up = [(X, y, z) for (y, z) in arc(RF, A0, A1, 32)]
        low = [(X, y - 0.010, z) for (z, y) in reversed(SHO) if -0.54 < z < 0.46]
        poly(g, [up + [(X, roof_y(0.47) - 0.004, 0.47)] + low + [(X, 2.915, -0.545)]], (s, 0, 0))
        shell_x(g, s * XG, X, RF, A0, A1, 32)
        edge_x(g, s * XG, CR - 0.004, RF, A0, A1, 32, -s)
        with g.lvl(1):
            # çerçevenin dış kenar fitili
            edge_pts = [(s * (CX - 0.002), y, z) for (y, z) in arc(RF + 0.001, A0 + 2, A1 - 2, 30)]
            tube(g, edge_pts, 0.0038, None, PAINT, n=5)
        with g.lvl(2):
            for k in range(19):
                a = 7 + 9.35 * k
                (y, z), = arc(RF, a, a, 1)[:1]
                rv(g, (s * (XG + 0.015), y, z), (0, y - CY, z - CZ), 0.0078)
            for k in range(6):
                a = 78 + 17 * k
                (y, z), = arc(RF - 0.022, a, a, 1)[:1]
                if y > 3.0:
                    rv(g, (X, y, z), (s, 0, 0), 0.0078)
    xi = XG
    shell_x(g, -xi, xi, CR - 0.003, 54, 175, 24, 0x66707A, GLASS)
    shell_x(g, -xi, xi, CR, 0, 51, 12)
    # cam ile sacın birleştiği perçinli kuşak; camın ön alt kuşağı; sacın alt eteği
    shell_x(g, -xi, xi, CR + 0.007, 50, 56, 2)
    edge_a(g, -xi, xi, CR - 0.003, CR + 0.007, 56, 1)
    edge_a(g, -xi, xi, CR, CR + 0.007, 50, -1)
    shell_x(g, -xi, xi, CR + 0.008, 173.4, 178, 1)
    edge_a(g, -xi, xi, CR - 0.003, CR + 0.008, 173.4, -1)
    boxr(Drop(g, (0, -1, 0), (0, 0, -1)), -CX - 0.004, CX + 0.004, roof_y(0.47) - 0.004, CY + 0.008, 0.462, CZ + RF + 0.004)
    # arkada: sacın altındaki eğik sahanlık (mandalın durduğu yer) ve eteği
    yl = lambda z: 2.948 + (TYR + 0.008 - 2.948) * (z + 0.500) / (TZ0 + 0.500)
    poly(g, [[(CX, yl(-0.49), -0.49), (-CX, yl(-0.49), -0.49), (-CX, yl(TZ0), TZ0), (CX, yl(TZ0), TZ0)]], (0, 1, -0.4))
    poly(g, [[(CX, TYR - 0.002, TZ0 - 0.0005), (-CX, TYR - 0.002, TZ0 - 0.0005), (-CX, yl(TZ0), TZ0), (CX, yl(TZ0), TZ0)]], (0, 0, -1), lvl=1)
    for s in (1, -1):
        zs = [z for z in (-0.49, -0.545, TZ0)]
        poly(g, [[(s * CX, yl(z), z) for z in zs] + [(s * CX, 2.882, TZ0), (s * CX, 2.90, -0.545), (s * CX, 2.93, -0.49)]], (s, 0, 0))
    with g.lvl(1):
        edge_a(g, -xi, xi, CR - 0.012, CR + 0.004, 1.2, -1)
        shell_x(g, -xi, xi, CR + 0.004, 1.2, 4.0, 1)
        # havalandırma kutusu: flanş ve öne (yukarı) sığlaşan kutu
        M, n = arc_m(CR, 34.0)
        slab(g, M, rc(-0.0985, -0.100, 0.0985, 0.102), 0.012, t0=-0.006)
        with g.at(M):
            hexa(Drop(g, tuple(-n)), [(-0.079, -0.086, 0.010), (0.079, -0.086, 0.010), (0.079, 0.074, 0.010), (-0.079, 0.074, 0.010),
                                      (-0.077, -0.084, 0.056), (0.077, -0.084, 0.056), (0.077, 0.068, 0.046), (-0.077, 0.068, 0.046)], bev=0.005)
        # mandal: taban, dik mil, sola uzanan kol
        zl = -0.583
        nl = Vector((0, TZ0 + 0.500, -(TYR + 0.008 - 2.948))).normalized()
        nl = nl if nl.y > 0 else -nl
        Ml = frame_of(Vector((1, 0, 0)), nl.cross(Vector((1, 0, 0))), nl, (0.0, yl(zl), zl))
        slab(g, Ml, rrect(-0.026, -0.026, 0.026, 0.026, 0.008, 2), 0.007)
        cyl(g, (0.0, yl(zl) + 0.034, zl), 0.0105, 0.062, 'y', STEEL_C, STEEL, n=10)
        tube(g, [(-0.004, yl(zl) + 0.060, zl), (0.060, yl(zl) + 0.062, zl + 0.004), (0.108, yl(zl) + 0.058, zl - 0.004)], 0.0085, 0x8C9090, BRIGHT, n=8)
    with g.lvl(2):
        for k in range(12):
            x = -0.374 + 0.748 * k / 11
            (y, z), = arc(CR + 0.007, 53, 53, 1)[:1]
            rv(g, (x, y, z), (0, y - CY, z - CZ), 0.0078)
        for k in range(10):
            (y, z), = arc(CR + 0.008, 175.7, 175.7, 1)[:1]
            rv(g, (-0.368 + 0.736 * k / 9, y, z), (0, y - CY, z - CZ), 0.0078)
        for s in (1, -1):
            rv(g, (s * 0.383, yl(-0.578), -0.578), tuple(nl), 0.0115)
            for a in (4.5, 26, 47):
                (y, z), = arc(CR, a, a, 1)[:1]
                rv(g, (s * 0.386, y, z), (0, y - CY, z - CZ), 0.0078)
            for yy in (-0.088, -0.005, 0.090):
                rv(g, tuple(M @ Vector((s * 0.089, yy, 0.012))), tuple(n), 0.0065)
        rv(g, tuple(M @ Vector((0, 0.090, 0.012))), tuple(n), 0.0065)


# önlük (sivri ön kalkan): kök düzlemi z = SZ0, ön düzlem SZ1
SZ0, SZ1 = 0.762, 1.324
SX0, SX1 = 0.433, 0.322
SYT0, SYT1, SYB, SYL = 2.880, 2.764, 2.284, 1.974
SZL = 1.024


def sx(z):
    return SX0 + (SX1 - SX0) * (z - SZ0) / (SZ1 - SZ0)


def front_shield(g):
    """Önden sarkan sivri önlük: üst yüz öne eğik, yanlar içe daralır, altı geriye kaçar; ucunda çıkıntılı kutu."""
    poly(g, [[(SX0, SYT0, SZ0), (-SX0, SYT0, SZ0), (-SX1, SYT1, SZ1), (SX1, SYT1, SZ1)]], (0, 1, 0.3))
    # kökte çatıya oturan dudak
    poly(g, [[(SX0, SYT0, SZ0), (-SX0, SYT0, SZ0), (-SX0, SYT0 - 0.004, TZ1 - 0.002), (SX0, SYT0 - 0.004, TZ1 - 0.002)]], (0, 1, -0.1))
    for s in (1, -1):
        n = Vector((SZ1 - SZ0, 0, SX0 - SX1)).normalized()
        nn = (s * n.x, 0, n.z)
        M = basis((s * SX0, 0, SZ0), nn, (0, 1, 0))
        Mi = M.inverted()
        loc = lambda z, y: tuple((Mi @ Vector((s * sx(z), y, z)))[:2])
        poly(g, [[(s * SX0, SYT0, SZ0), (s * SX0, SYL, SZ0), (s * SX0, SYL, TZ1), (s * SX0, SYT0 - 0.004, TZ1)]], (s, 0, 0))
        out = [loc(SZ0, SYT0), loc(SZ1, SYT1), loc(SZ1, SYB), loc(SZL, SYL), loc(SZ0, SYL)]
        ca, cb = loc(0.866, 2.030), loc(0.998, 2.100)
        cut = rc(min(ca[0], cb[0]), 2.030, max(ca[0], cb[0]), 2.100)
        poly(g, [loop3(M, out), loop3(M, cut)], nn)
        pocket(g, M, cut, 0.030, bcol=0x3A3C31)
        with g.lvl(1):
            frame_strips(g, M, *(cut[0] + cut[2]), 0.010, 0.006)
            cx, cy = (cut[0][0] + cut[2][0]) / 2, (cut[0][1] + cut[2][1]) / 2
            with g.at(M):
                box(g, (cx, cy, -0.016), (0.080, 0.026, 0.018), STEEL_C, STEEL)
                cyl(g, (cx - 0.018, cy, -0.006), 0.013, 0.018, 'z', BRIGHT_C, BRIGHT, n=10)
                box(g, (cx + 0.022, cy, -0.006), (0.034, 0.012, 0.014), STEEL_C, STEEL)
            # kök kenarının katı, ön ve alt kenar dikişi
            slab(g, M, [loc(SZ0 + 0.002, SYT0 - 0.012), loc(SZ0 + 0.002, SYL + 0.004), loc(SZ0 + 0.026, SYL + 0.004), loc(SZ0 + 0.026, SYT0 - 0.018)], 0.005)
            weld(g, [(s * sx(SZ1), SYT1 - 0.005, SZ1), (s * sx(SZ1), SYB + 0.005, SZ1)], 0.004)
            weld(g, [(s * sx(SZ1), SYB, SZ1 - 0.002), (s * sx(SZL), SYL, SZL)], 0.004)
            weld(g, [(s * SX0, SYT0 - 0.002, SZ0 + 0.005), (s * SX1, SYT1, SZ1)], 0.004)
            if s < 0:
                p = loc(0.982, 2.619)
                cyl(g, tuple(M @ Vector((p[0], p[1], 0.008))), 0.019, 0.016, tuple(nn), STEEL_C, STEEL, n=12, bev=0.004)
        with g.lvl(2):
            for y in (2.02, 2.18, 2.34, 2.50, 2.66, 2.82):
                rv(g, tuple(M @ Vector((loc(SZ0 + 0.014, y)[0], y, 0.005))), nn, 0.0085)
    poly(g, [[(SX1, SYB, SZ1), (-SX1, SYB, SZ1), (-sx(SZL), SYL, SZL), (sx(SZL), SYL, SZL)]], (0, -0.7, 0.7))
    poly(g, [[(SX0, SYL, TZ1), (-SX0, SYL, TZ1), (-SX0, SYL, SZ0), (-sx(SZL), SYL, SZL), (sx(SZL), SYL, SZL), (SX0, SYL, SZ0)]], (0, -1, 0))
    poly(g, [[(SX0, SYL, TZ1), (-SX0, SYL, TZ1), (-SX0, TY0, TZ1), (SX0, TY0, TZ1)]], (0, 0, -1))
    poly(g, [[(SX1, SYB, SZ1), (-SX1, SYB, SZ1), (-SX1, SYT1, SZ1), (SX1, SYT1, SZ1)]], (0, 0, 1))
    with g.lvl(2):
        # eğik alt yüzün iki kenar cıvatası sırası
        for s in (1, -1):
            for t in (0.12, 0.5, 0.88):
                z, y = SZ1 + (SZL - SZ1) * t, SYB + (SYL - SYB) * t
                nn2 = Vector((0, -(SZ1 - SZL), SYB - SYL)).normalized()
                rv(g, (s * (sx(z) - 0.024), y, z), tuple(nn2), 0.0085)
    # uçtaki kutu: kökte geniş, üstü öne eğik
    w0, w1 = 0.319, 0.271
    zz0, zz1 = SZ1, 1.602
    P = [(-w0 + 0.004, 2.268, zz0), (w0 - 0.004, 2.268, zz0), (w0 - 0.004, 2.660, zz0), (-w0 + 0.004, 2.660, zz0), (-w1, 2.292, zz1), (w1, 2.292, zz1), (w1, 2.592, zz1), (-w1, 2.592, zz1)]
    hexa(Drop(g, (0, 0, -1)), P, bev=0.009)
    # üst yüzün çerçevesi
    v = Vector((0, SYT0 - SYT1, SZ0 - SZ1)).normalized()
    L = math.hypot(SYT0 - SYT1, SZ1 - SZ0)
    M = frame_of(Vector((1, 0, 0)), v, Vector((1, 0, 0)).cross(v), (0, SYT0, SZ0))
    nt = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    wx = lambda t: SX0 + (SX1 - SX0) * t / L
    tz = lambda z: -(z - SZ0) / (SZ1 - SZ0) * L
    with g.lvl(1):
        # kökte boydan menteşe: iki lata, arada mil
        slab(g, M, rc(-SX0 + 0.014, tz(0.782), SX0 - 0.014, tz(0.772)), 0.008)
        cylp(g, tuple(M @ Vector((-SX0 + 0.020, tz(0.790), 0.006))), tuple(M @ Vector((SX0 - 0.020, tz(0.790), 0.006))), 0.0075, None, PAINT, n=8)
        slab(g, M, rc(-SX0 + 0.018, tz(0.812), SX0 - 0.018, tz(0.798)), 0.006)
        # kabartma kapak: yassı flanş ve üstünde kalın pano
        slab(g, M, rc(-0.352, tz(1.166), 0.352, tz(0.908)), 0.005)
        with g.at(M):
            hexa(Drop(g, (0, -nt[1], -nt[2])), [(-0.338, tz(1.152), 0.005), (0.338, tz(1.152), 0.005), (0.338, tz(0.926), 0.005), (-0.338, tz(0.926), 0.005),
                                                (-0.326, tz(1.138), 0.024), (0.326, tz(1.138), 0.024), (0.330, tz(0.938), 0.020), (-0.330, tz(0.938), 0.020)], bev=0.004)
        # uçtaki dil: ortada öne taşan saçak; iki yanda kat çizgisi
        dil = [(-0.183, tz(1.403)), (0.183, tz(1.403)), (0.190, tz(1.318)), (-0.190, tz(1.318))]
        with g.at(M):
            prism(g, dil, -0.004, 0.005, 'xy')
        slab(g, M, [(-wx(tz(1.318) * -1) + 0.002, tz(1.320)), (wx(tz(1.318) * -1) - 0.002, tz(1.320)), (wx(0.52) - 0.004, tz(1.296)), (-wx(0.52) + 0.004, tz(1.296))], 0.005)
        # kutunun kök kuşağı ve alt kenarı
        slab(g, basis((0, 0, SZ1), (0, 0, 1), (0, 1, 0)), rc(-w0 - 0.001, 2.660, w0 + 0.001, 2.672), 0.006)
        for s in (1, -1):
            a = Vector((s * (w0 - 0.004), 0, zz0)); b = Vector((s * w1, 0, zz1))
            weld(g, [(a.x, 2.660, a.z + 0.004), (b.x, 2.592, b.z)], 0.0035)
        boxr(Drop(g, (0, 1, 0)), -0.150, 0.150, 2.262, 2.284, 1.40, 1.50)
    with g.lvl(2):
        for x in (-0.395, -0.290, -0.180, 0.0, 0.180, 0.290, 0.395):
            rv(g, tuple(M @ Vector((x, tz(0.805), 0.006))), nt, 0.0068)
        for x in (-0.082, 0.082):
            rv(g, tuple(M @ Vector((x, tz(1.285), 0.0))), nt, 0.0085)
        for (x, z) in ((-0.344, 0.935), (0.344, 0.935), (-0.344, 1.04), (0.344, 1.04), (-0.18, 0.913), (0.0, 0.913), (0.18, 0.913), (-0.25, 1.160), (0.25, 1.160), (0.0, 1.160)):
            rv(g, tuple(M @ Vector((x, tz(z), 0.005))), nt, 0.0055)
        # kutunun üst yüzündeki vidalar
        nk = Vector((0, zz1 - zz0, 2.660 - 2.592)).normalized()
        for (x, k) in ((-0.285, 0.06), (0.285, 0.06), (-0.16, 0.05), (0.16, 0.05), (-0.272, 0.50), (0.272, 0.50), (-0.245, 0.93), (-0.085, 0.94), (0.085, 0.94), (0.245, 0.93)):
            rv(g, (x, 2.660 + (2.592 - 2.660) * k, zz0 + (zz1 - zz0) * k), tuple(nk), 0.0072)


def rear_gear(g):
    """Kulenin arkası: iklim cihazı (kabartma panjur, fan), sol yanda kapaklar ve ızgara, boru basamaklar, antenler."""
    z0, z1 = TZ0, -0.880
    xa, xb = -0.346, 0.319
    yb, yt = 2.237, 2.758
    P = [(xb, yb, z0), (xa, yb, z0), (xa, 2.797, z0), (xb, 2.797, z0), (xb, yb + 0.018, z1), (xa, yb + 0.018, z1), (xa, yt, z1), (xb, yt, z1)]
    for f in ((4, 0, 3, 7), (5, 6, 2, 1), (7, 3, 2, 6), (4, 5, 1, 0)):
        q = [P[i] for i in f]
        c = sum((Vector(p) for p in q), Vector()) / 4
        poly(g, [q], tuple(c - Vector(((xa + xb) / 2, (yb + yt) / 2, (z0 + z1) / 2))))
    M = basis((0, 0, z1), (0, 0, -1), (0, 1, 0))      # yerel x = −x
    fan = circle(0.222, 2.388, 0.092, 24)
    with g.at(M):
        poly(g, [[(p[0], p[1], 0) for p in rc(-xb, yb + 0.018, -xa, yt)], [(p[0], p[1], 0) for p in fan]], (0, 0, 1))
    pocket(g, M, fan, 0.052, DARK_C, PAINT, DARK_C, PAINT)
    V4 = lambda u, v: (-(0.319 - (u - 443) / 1281.0), 2.758 - (v - 240) / 1281.0)      # resim 4 kesitinden yüzeye
    with g.lvl(1):
        # panjur levhası: sağ köşeleri yuvarlak; üstünde 11 eğik kabartma
        x0, y0 = V4(447, 604)
        x1, y1 = V4(1059, 243)
        pan = rrect(x0, y0, x1, y1, 0.022, 4)
        slab(g, M, pan, 0.006)
        for k in range(-2, 9):
            u0 = 505 + 55 * k
            f = lambda v: u0 + 0.49 * (v - 275)
            va = max(275, 275 + (490 - u0) / 0.49)
            vb = min(560, 275 + (1030 - u0) / 0.49)
            A, B = Vector((*V4(f(va), va), 0)), Vector((*V4(f(vb), vb), 0))
            d = (B - A).normalized()
            n = Vector((-d.y, d.x, 0))
            n = n if n.x > 0 else -n
            w = 0.0105
            Q = lambda p, a, h: tuple(Vector((p.x, p.y, h)) + n * a)
            with g.at(M):
                # taban dörtgeni ve sola yatık sırt: sağ yüz dik (gölgeli), sol yüz yatık
                a0, b0 = A, B
                a1, b1 = A + d * 0.010, B - d * 0.008
                hexa(Drop(g, (0, 0, 1)), [Q(a0, -w, 0.006), Q(b0, -w, 0.006), Q(b0, w, 0.006), Q(a0, w, 0.006),
                                         Q(a1, w * 0.35, 0.017), Q(b1, w * 0.35, 0.017), Q(b1, w * 0.80, 0.0165), Q(a1, w * 0.80, 0.0165)])
        with g.at(M):
            # fan: bilezik, göbek, sekiz kanat, tel kafes
            torus(g, (0.222, 2.388, 0.002), 'z', 0.0945, 0.0055, n=26, m=6)
            cyl(g, (0.222, 2.388, -0.020), 0.034, 0.030, 'z', 0x3A3C35, PAINT, n=16, bev=0.006)
            for k in range(8):
                a = math.radians(45 * k + 8)
                ca, sa = math.cos(a), math.sin(a)
                pt = lambda r, w, h: (0.222 + ca * r - sa * w, 2.388 + sa * r + ca * w, h)
                hexa(Drop(g, (0, 0, 1)), [pt(0.030, 0.011, -0.036), pt(0.030, -0.011, -0.024), pt(0.086, -0.022, -0.020), pt(0.086, 0.022, -0.040),
                                         pt(0.030, 0.011, -0.033), pt(0.030, -0.011, -0.021), pt(0.086, -0.022, -0.017), pt(0.086, 0.022, -0.037)], 0x45473E)
        # alt dudak ve gövdenin arka kenarları
        slab(g, M, rc(-xb + 0.004, yb + 0.020, -xa - 0.004, yb + 0.040), 0.006)
        # sağda boydan köşebent
        slab(g, basis((0, 0, TZ0), (0, 0, -1), (0, 1, 0)), rc(0.346, 2.242, 0.374, 2.736), 0.010)
    with g.lvl(2):
        for (u, v) in ((460, 295), (460, 412), (460, 540), (1043, 295), (1043, 540), (500, 592), (625, 592), (750, 592), (920, 592), (1005, 592), (640, 252), (820, 252)):
            x, y = V4(u, v)
            rv(g, tuple(M @ Vector((x, y, 0.006))), (0, 0, -1), 0.0058)
        for v in (308, 387, 473):
            x, y = V4(1090, v)
            rv(g, tuple(M @ Vector((x, y, 0.0))), (0, 0, -1), 0.0105)
        for (u, v) in ((462, 710), (462, 800), (462, 612), (585, 880), (720, 880), (800, 880), (890, 880), (970, 880), (1055, 880), (1165, 880), (1282, 660), (1282, 540), (1282, 300), (1282, 800),
                       (1072, 600), (1200, 600), (1005, 716), (1266, 716), (1072, 832), (1200, 832), (1130, 252), (1250, 252)):
            x, y = V4(u, v)
            rv(g, tuple(M @ Vector((x, y, 0.0))), (0, 0, -1), 0.0068)
        for y in (2.265, 2.37, 2.48, 2.60, 2.71):
            rv(g, (-0.360, y, TZ0 - 0.010), (0, 0, -1), 0.0085)
        for s in (-1, 1):
            for z in (-0.68, -0.83):
                for y in (2.29, 2.50, 2.71):
                    rv(g, (xb if s > 0 else xa, y, z), (s, 0, 0), 0.0075)
        # fanın tel kafesi
        with g.at(M):
            for r in (0.052, 0.074):
                torus(g, (0.222, 2.388, 0.001), 'z', r, 0.0016, 0x3A3C35, PAINT, n=20, m=4)
            for a in (0.4, 0.4 + math.pi / 2):
                box(g, (0.222, 2.388, 0.001), (0.186, 0.0035, 0.0035), 0x3A3C35, PAINT, M=Rz(a))
    # kulenin arka yüzü: sol yanda ızgara, kapak levhaları, alt kutu
    Mr = basis((0, 0, TZ0), (0, 0, -1), (0, 1, 0))      # yerel x = −x
    R4 = lambda u, v: (-(0.557 - (u - 150) / 1216.0), 2.874 - (v - 127) / 1216.0)
    q = lambda u0, v0, u1, v1: rc(R4(u0, v1)[0], R4(u0, v1)[1], R4(u1, v0)[0], R4(u1, v0)[1])
    boxr(Drop(g, (0, 0, 1)), 0.330, 0.455, 2.229, 2.391, TZ0 - 0.040, TZ0, bev=0.005)
    with g.lvl(1):
        gr = q(170, 345, 335, 480)
        slab(g, Mr, gr, 0.012, [q(186, 370, 320, 452)])
        slab(g, Mr, q(184, 368, 322, 454), 0.004, col=0x2A2722, pat=P_PERF)
        slab(g, Mr, q(186, 512, 343, 718), 0.008)
        slab(g, Mr, q(192, 520, 337, 710), 0.012, t0=0.008)
        out = [R4(242, 280), R4(442, 280), R4(442, 505), R4(362, 505), R4(362, 332), R4(242, 332)]
        slab(g, Mr, out, 0.014)
        # iki mandal, anten kablosu
        for (u, v) in ((405, 320), (408, 858)):
            x, y = R4(u, v)
            h = 0.014 if v < 400 else 0.040
            slab(g, Mr, rc(x - 0.014, y - 0.030, x + 0.014, y + 0.030), h + 0.007, t0=h)
            with g.at(Mr):
                box(g, (x, y, h + 0.013), (0.011, 0.044, 0.012), STEEL_C, STEEL)
        kb = [(0.512, 2.790, TZ0 - 0.040), (0.512, 2.772, TZ0 - 0.020), (0.495, 2.766, TZ0 - 0.012), (0.400, 2.767, TZ0 - 0.010), (0.322, 2.768, TZ0 - 0.012)]
        tube(g, rounded(kb, 0.012), 0.0055, BLACK_C, RUBBER, n=6)
    with g.lvl(2):
        for (u, v) in ((182, 352), (313, 352), (182, 470), (313, 470)):
            x, y = R4(u, v)
            rv(g, tuple(Mr @ Vector((x, y, 0.012))), (0, 0, -1), 0.0068)
        for (x, y) in ((0.446, 2.381), (0.345, 2.381), (0.446, 2.240), (0.345, 2.240), (0.345, 2.335)):
            rv(g, (x, y, TZ0 - 0.040), (0, 0, -1), 0.0068)
        for (x, y) in ((0.45, 2.858), (0.20, 2.858), (-0.04, 2.858), (0.33, 2.820), (-0.27, 2.820)):
            rv(g, (x, y, TZ0), (0, 0, -1), 0.0085)
        for (x, y) in ((-0.548, 2.42), (-0.548, 2.60), (-0.548, 2.25), (-0.41, 2.160), (-0.20, 2.160), (0.0, 2.160), (0.20, 2.160)):
            rv(g, (x, y, TZ0), (0, 0, -1), 0.0078)
    # boru basamaklar: U boru, ızgara, duvar levhaları
    for s in (1, -1):
        xi, xo, zs, ys = 0.300, 0.540, -0.832, 2.156
        tube(g, rounded([(s * xo, ys, TZ0), (s * xo, ys, zs), (s * xi, ys, zs), (s * xi, ys, TZ0)], 0.045), 0.0125, None, PAINT, n=8)
        with g.lvl(1):
            for k in range(2):
                x = xi + (xo - xi) * (k + 1) / 3
                box(g, (s * x, ys - 0.004, (TZ0 + zs) / 2), (0.006, 0.020, TZ0 - zs))
            for k in range(2):
                z = TZ0 + (zs - TZ0) * (k + 1) / 3
                box(g, (s * (xi + xo) / 2, ys - 0.004, z), (xo - xi, 0.020, 0.006))
            for x in (xi, xo):
                slab(g, Mr, rc(-s * x - 0.017, ys - 0.030, -s * x + 0.017, ys + 0.026), 0.007)
        with g.lvl(2):
            for x in (xi, xo):
                for dy in (-0.023, 0.019):
                    rv(g, (s * x + 0.011, ys + dy, TZ0 - 0.007), (0, 0, -1), 0.0058)
                    rv(g, (s * x - 0.011, ys + dy, TZ0 - 0.007), (0, 0, -1), 0.0058)
    # sağ anten: L biçimli kutu, flanş, kademeli kovan, kalın lastik yay, kırbaç
    zk = -0.816
    Lp = [(-0.569, 2.772), (-0.240, 2.772), (-0.208, 2.870), (-0.377, 2.870), (-0.377, 2.949), (-0.569, 2.949)]
    with g.at(ID):
        poly(g, [[(x, y, zk) for (x, y) in Lp]], (0, 0, -1))
        cen = Vector((-0.42, 2.83, 0))
        for i in range(len(Lp)):
            (xA, yA), (xB, yB) = Lp[i], Lp[(i + 1) % len(Lp)]
            e = Vector((xB - xA, yB - yA, 0))
            nrm = Vector((e.y, -e.x, 0))
            poly(g, [[(xA, yA, zk), (xB, yB, zk), (xB, yB, TZ0 if yA < 2.88 and yB < 2.90 else -0.600), (xA, yA, TZ0 if yA < 2.88 and yB < 2.90 else -0.600)]], tuple(nrm))
    with g.lvl(1):
        boxr(Drop(g, (0, 0, -1)), -0.569, -0.377, 2.862, 2.949, -0.602, -0.598)
        weld(g, [(-0.569, 2.949, zk), (-0.377, 2.949, zk), (-0.377, 2.870, zk), (-0.208, 2.870, zk), (-0.240, 2.772, zk)], 0.0030)
        # kutudan çıkan kablo
        tube(g, rounded([(-0.212, 2.826, -0.72), (-0.180, 2.830, -0.72), (-0.165, 2.842, -0.67), (-0.170, 2.850, TZ0 - 0.002)], 0.02), 0.0065, BLACK_C, RUBBER, n=6)
    ax, az = -0.475, -0.735
    lathe_sec(g, (ax, 0, az), 'y', [(0.074, 2.949), (0.074, 2.957), (0.050, 2.960), (0.040, 2.966), (0.0375, 2.972), (0.0375, 3.086), (0.034, 3.092), (0.0275, 3.094), (0.0270, 3.218), (0.0215, 3.233), (0.0155, 3.238)], 20)
    lathe_sec(g, (ax, 0, az), 'y', [(0.0155, 3.238), (0.0140, 3.242), (0.0135, 3.345), (0.0105, 3.362), (0.0060, 3.368), (0.0060, 3.372)], 12, col=BLACK_C, cls=RUBBER)
    cylp(g, (ax, 3.366, az), (ax - 0.012, 4.72, az - 0.024), 0.0050, BLACK_C, BLACK, n=6, r2=0.0026)
    # sol anten: köşede çan biçimli kovan, altında kelepçe
    bx, bz = 0.518, -0.680
    lathe_sec(g, (bx, 0, bz), 'y', [(0.020, 2.795), (0.034, 2.800), (0.042, 2.818), (0.042, 2.882), (0.037, 2.904), (0.026, 2.913), (0.015, 2.915)], 18)
    lathe_sec(g, (bx, 0, bz), 'y', [(0.0150, 2.915), (0.0135, 2.920), (0.0125, 3.030), (0.0095, 3.046), (0.0055, 3.052), (0.0055, 3.056)], 12, col=BLACK_C, cls=RUBBER)
    cylp(g, (bx, 3.050, bz), (bx + 0.014, 4.40, bz - 0.018), 0.0048, BLACK_C, BLACK, n=6, r2=0.0025)
    with g.lvl(1):
        slab(g, Mr, rc(-0.560, 2.778, -0.474, 2.868), 0.012)
        boxr(Drop(g, (0, 0, 1)), 0.482, 0.554, 2.826, 2.856, -0.690, TZ0 - 0.008, bev=0.004)
        boxr(Drop(g, (0, 0, 1)), 0.490, 0.546, 2.800, 2.822, -0.664, TZ0 - 0.008)
        cyl(g, (0.512, 2.792, -0.668), 0.010, 0.020, 'y', BRASS_C, BRASS, n=10)
    with g.lvl(2):
        for k in range(6):
            a = 2 * math.pi * (k + 0.3) / 6
            rv(g, (ax + 0.060 * math.cos(a), 2.957, az + 0.060 * math.sin(a)), (0, 1, 0), 0.0075)
        for (x, y) in ((-0.545, 2.915), (-0.400, 2.915), (-0.545, 2.786), (-0.400, 2.786), (-0.300, 2.786)):
            rv(g, (x, y, zk), (0, 0, -1), 0.0070)
        for (x, y) in ((0.550, 2.788), (0.484, 2.788), (0.550, 2.860), (0.484, 2.860)):
            rv(g, (x, y, TZ0 - 0.012), (0, 0, -1), 0.0060)


def trunnions(g):
    """Kulenin iki yanındaki yatak halkaları (kolların diskleri bunların önünde döner)."""
    for s in (1, -1):
        lathe_sec(g, (0, PITCH[1], PITCH[2]), 'x', ([(0.20, s * (TX + 0.010)), (0.352, s * (TX + 0.010)), (0.352, s * TX)] if s < 0 else [(0.352, s * TX), (0.352, s * (TX + 0.010)), (0.20, s * (TX + 0.010))]), 40)


# ================================================================ kollar ve raylar (pitch: PITCH ekseninde)
RX, RR_ = 0.720, 0.056                 # rayın yan yeri, gövde yarıçapı
RZ0, RZ1 = -1.215, 1.262
GZ0_, GZ1_ = -0.553, 0.545             # taşıyıcının uçları


def rail_prof(k=1.0, m=0.0):
    """Ray kesiti (x dışa, y yukarı): içte yarım daire, dışta incelen yüz ve kızak."""
    r = RR_ * k + m
    out = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(90, 271, 20)]
    out += [(0.020 * k, -r), (r, -0.036 * k), (r, 0.036 * k), (0.020 * k, r)]
    return out


def rail(g, s, d):
    """Bir ray: koyu gövde, önde iki delikli alüminyum yüz ve iki tırnak, arkada koyu ağız, füze tarafında üç kısa kızak."""
    P = lambda k=1.0, m=0.0: [(s * x, y) for (x, y) in rail_prof(k, m)]
    with g.at(Tr(s * RX, DYS[s, d], 0)):
        sweep(g, [(0, 0, RZ0), (0, 0, RZ1 - 0.006)], P(), RAIL_C, BLACK, caps=False)
        sweep(Drop(g, (0, 0, -1)), [(0, 0, RZ1 - 0.006), (0, 0, RZ1)], P(0.96), RAIL_C, BLACK)
        sweep(Drop(g, (0, 0, -1)), [(0, 0, RZ1), (0, 0, RZ1 + 0.005)], P(0.87), ALU_C, STEEL)
        # arka ağız: dişli bilezik ve koyu taban
        lathe_sec(g, (0, 0, RZ0), 'z', [(0.0, 0.030), (0.048, 0.030), (0.048, 0.0), (0.0555, 0.0)], 20, col=0x1C1D1F, cls=STEEL)
        for x in (-0.028, 0.028):
            cyl(Drop(g, (0, 0, -1)), (x, 0, RZ1 + 0.0055), 0.0115, 0.002, 'z', DARK_C, PAINT, n=14)
            with g.lvl(1):
                torus(g, (x, 0, RZ1 + 0.005), 'z', 0.0135, 0.0026, BRIGHT_C, BRIGHT, n=14, m=5)
        with g.lvl(1):
            # üstte ve altta boydan oluk, kızak çıtaları
            for e in (1, -1):
                box(Drop(g, (0, -e, 0)), (s * 0.012, e * (RR_ + 0.001), (GZ1_ + RZ1) / 2 - 0.05), (0.016, 0.005, RZ1 - GZ1_ - 0.18), 0x232529, STEEL)
                box(Drop(g, (0, -e, 0)), (s * 0.012, e * (RR_ + 0.001), (GZ0_ + RZ0) / 2 + 0.02), (0.016, 0.005, GZ0_ - RZ0 - 0.10), 0x232529, STEEL)
                box(g, (s * (RR_ + 0.003), e * 0.026, 0.0), (0.010, 0.012, RZ1 - RZ0 - 0.06), 0x3E4044, STEEL)
            # ön uçta bilezik çizgisi, altında yarık, füzeye bakan iki parlak tırnak
            sweep(g, [(0, 0, RZ1 - 0.108), (0, 0, RZ1 - 0.102)], P(1.0, 0.0018), 0x46484C, STEEL, caps=False)
            box(Drop(g, (0, 1, 0)), (s * 0.014, -RR_, RZ1 - 0.070), (0.012, 0.005, 0.066), 0x0E0F10, PAINT)
            for e in (1, -1):
                box(g, (s * (RR_ + 0.012), e * 0.017, RZ1 - 0.018), (0.026, 0.012, 0.030), 0xA3A79F, BRIGHT, bev=0.003)
            box(g, (s * (RR_ + 0.010), 0.0, RZ1 - 0.030), (0.012, 0.022, 0.050), DARK_C, PAINT)
            # içte düğme, uzun somunlu yuva, kilit
            cyl(g, (-s * (RR_ + 0.001), 0.004, 0.592), 0.014, 0.010, 'x', 0x7C8266, PAINT, n=12)
            box(g, (-s * (RR_ + 0.001), 0.006, 0.672), (0.008, 0.022, 0.058), 0x7C8266, PAINT, bev=0.003)
            box(g, (-s * (RR_ - 0.006), -0.030, 1.035), (0.018, 0.030, 0.040), 0x55564E, STEEL, bev=0.003)
            # raydan füzeye kızaklar
            for z in (0.905, 0.10, -0.64):
                box(g, (s * (RR_ + 0.0105), 0.0, z), (0.020, 0.040, 0.085), 0x4A4C4E, STEEL, bev=0.004)
        with g.lvl(2):
            for z in (0.63, 0.80, 0.97, -0.64, -0.80, -0.96, -1.12):
                for e in (1, -1):
                    rv(g, (-s * 0.018, e * (RR_ - 0.0032), z), (-s * 0.3, e, 0), 0.0068, STEEL_C, STEEL)
            for k in range(10):
                a = 2 * math.pi * k / 10
                box(g, (0.0518 * math.cos(a), 0.0518 * math.sin(a), RZ0 - 0.003), (0.010, 0.008, 0.008), RAIL_C, BLACK, M=None)


def bracket(g, s, d):
    """Rayı içten kavrayan taşıyıcı: üstte (altta) cıvatalı düz şerit, içe alçalan eğik levha, geri dönen alt levha, ters yanda
    ikinci cıvatalı şerit; alt levhadan göbeğe inen bacak. Kesit ray merkezine göre (x dışa, y göbekten uzağa)."""
    y0 = DYS[s, d]
    W = lambda p, z: (s * (RX + p[0]), y0 + d * p[1], z)
    C = [(0.004, 0.0655), (-0.046, 0.0655), (-0.130, 0.0120), (-0.066, -0.0520), (-0.048, -0.0645), (0.004, -0.0645)]
    outs = [(0, 1), (-0.55, 0.84), (-0.7, -0.7), (-0.5, -0.8), (0, -1)]
    for i, (ox, oy) in enumerate(outs):
        a, b = C[i], C[i + 1]
        poly(g, [[W(a, GZ0_), W(a, GZ1_), W(b, GZ1_), W(b, GZ0_)]], (s * ox, d * oy, 0))
    # şeritlerin dış kenarı
    for (p, q) in (((0.004, 0.0655), (0.004, 0.0555)), ((0.004, -0.0645), (0.004, -0.0555))):
        poly(g, [[W(p, GZ0_), W(p, GZ1_), W(q, GZ1_), W(q, GZ0_)]], (s, 0, 0), lvl=1)
    # uç levhaları: rayın sırtına oyulmuş
    bow = [(RR_ * 1.01 * math.cos(math.radians(a)), RR_ * 1.01 * math.sin(math.radians(a))) for a in range(270, 89, -20)]
    for (z, n) in ((GZ1_, 1), (GZ0_, -1)):
        poly(g, [[W(p, z) for p in C] + [W(p, z) for p in bow]], (0, 0, n))
    # bacak: alt levhanın köşesinden içe ve göbeğe; iki yüzü görünür
    A, B = Vector((-0.064, -0.0530)), Vector((-0.117, -0.1160))
    u = (B - A).normalized()
    nrm = Vector((u.y, -u.x)) * 0.005
    for sg in (1, -1):
        a, b = A + nrm * sg, B + nrm * sg
        poly(g, [[W(a, GZ0_), W(a, GZ1_), W(b, GZ1_ - 0.004), W(b, GZ0_ + 0.004)]], (s * nrm.x * sg, d * nrm.y * sg, 0))
    for (z, n) in ((GZ1_, 1), (GZ0_, -1)):
        poly(g, [[W(A + nrm, z), W(B + nrm, z), W(B - nrm, z), W(A - nrm, z)]], (0, 0, n), lvl=1)
    # göbeğe inen dik etek: uçlarda dar, ortada derin
    X0, X1 = s * (RX + B.x - 0.006), s * (RX + B.x + 0.006)
    ye, yc = d * (abs(y0) - 0.126), d * 0.098
    yt = d * (abs(y0) - 0.114)
    sk = [(GZ0_ + 0.004, yt), (GZ1_ - 0.004, yt), (GZ1_ - 0.004, ye), (0.250, yc), (-0.250, yc), (GZ0_ + 0.004, ye)]
    prism(g, sk, min(X0, X1), max(X0, X1), 'zy')
    with g.lvl(1):
        # eğik levhanın iç kenarına yakın iki oval delik, kenar fitili
        ua = (Vector(C[2]) - Vector(C[1])).normalized()
        na = Vector((-ua.y * -1, ua.x * -1))
        na = na if na.y > 0 else -na
        for z in (-0.050, 0.124):
            c = Vector(C[1]) + ua * 0.082
            Mz = basis(W(c, z), (s * na.x, d * na.y, 0), (0, 0, 1))
            slab(g, Mz, rrect(-0.012, -0.019, 0.012, 0.019, 0.010, 3), 0.0012, col=0x16130F)
        weld(g, [W((-0.1305, 0.0120), GZ0_), W((-0.1305, 0.0120), GZ1_)], 0.0042)
        weld(g, [W((-0.064, -0.0530), GZ0_), W((-0.064, -0.0530), GZ1_)], 0.0042)
    with g.lvl(2):
        zs = (-0.532, -0.484, -0.436, -0.388, -0.340, -0.292, -0.090, -0.041, 0.008, 0.232, 0.284, 0.336, 0.390, 0.444, 0.498)
        for z in zs:
            rv(g, W((-0.023, 0.0655), z), (0, d, 0), 0.0112)
            rv(g, W((-0.020, -0.0645), z), (0, -d, 0), 0.0112)


def hub(g, s):
    """Bir yanın göbeği: döner disk, orta levha, altta ve üstte yamuk kulaklar (dokuz iri cıvata, yan kenarları bükük)."""
    xd0, xd1 = TX + 0.010, 0.600
    prof = [(0.338, xd0), (0.338, xd1 - 0.004), (0.334, xd1), (0.0, xd1)]
    lathe_sec(g, (0, 0, 0), 'x', [(r, s * t) for (r, t) in (prof if s > 0 else prof[::-1])], 40)
    X = lambda t: s * (xd1 + t)
    with g.lvl(1):
        boxr(g, min(X(0), X(0.005)), max(X(0), X(0.005)), -0.060, 0.060, -0.322, 0.322)
        torus(g, (X(0.0), 0, 0), 'x', 0.331, 0.0045, n=40, m=5)
    for d in (1, -1):
        yo = d * (abs(DYS[s, d]) - 0.072)
        yi = d * 0.062
        wo, wi = 0.168, 0.240
        prism(g, [(-wi, yi), (wi, yi), (wo, yo), (-wo, yo)], min(X(0.002), X(0.014)), max(X(0.002), X(0.014)), 'zy')
        with g.lvl(1):
            # bükük yan kenarlar ve dip latası
            for e in (1, -1):
                t = 0.008
                hexa(g, [(X(0.013), yi, e * wi), (X(0.013), yi, e * (wi - t)), (X(0.013), yo, e * (wo - t)), (X(0.013), yo, e * wo),
                         (X(0.034), yi + d * 0.006, e * wi), (X(0.034), yi + d * 0.006, e * (wi - t)), (X(0.056), yo, e * (wo - t)), (X(0.056), yo, e * wo)])
            boxr(g, min(X(0.012), X(0.022)), max(X(0.012), X(0.022)), min(yi, yi + d * 0.008), max(yi, yi + d * 0.008), -wi + 0.004, wi - 0.004)
            # yarım ay boşluk
            yc = d * 0.178
            half = [(0.053 * math.cos(math.radians(a)), yc - d * 0.053 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
            M = basis((X(0.0145), 0, 0), (s, 0, 0), (0, 1, 0))
            slab(g, M, [(-s * z, y) for (z, y) in half], 0.0012, col=DARK_C)
            weld(g, [(X(0.0145), y, z) for (z, y) in half], 0.0038)
        with g.lvl(2):
            for z in (-0.174, -0.056, 0.0, 0.055, 0.172):
                nut(g, (X(0.014), d * 0.0955, z), (s, 0, 0), 0.032, h=0.015, washer=True)
            for z in (-0.139, -0.081, 0.083, 0.139):
                nut(g, (X(0.014), d * 0.150, z), (s, 0, 0), 0.032, h=0.015, washer=True)
    with g.lvl(2):
        for (z, y) in ((-0.040, 0.040), (0.047, 0.040), (-0.040, -0.040), (0.047, -0.040)):
            rv(g, (X(0.005), y, z), (s, 0, 0), 0.0115)
        for z in (-0.304, 0.304):
            for y in (0.058, -0.058):
                rv(g, (X(0.005 if abs(y) < 0.05 else 0.0), y * 1.3, z * 0.985), (s, 0, 0), 0.0150)


def flir(g):
    """Isıl görüş başlığı (sol, iki rayın arasında): önde yuvarlatılmış kılıf ve büyük yuvarlak pencere, iki parçalı açık kapak,
    arkada sekizgen gövde ve kutu; göbeğe iki kollu ayakla bağlı."""
    cx = 0.868
    w, h = 0.130, 0.186

    def sec(w_, h_, cw, ch):
        return [(cx + w_, -h_ + ch), (cx + w_, h_ - ch), (cx + w_ - cw, h_), (cx - w_ + cw, h_), (cx - w_, h_ - ch), (cx - w_, -h_ + ch), (cx - w_ + cw, -h_), (cx + w_ - cw, -h_)]

    def rsec(w_, h_, cw, ch, k):
        # köşeleri yuvarlatılmış sekizgen (her köşe k oranında iki noktaya ayrılır)
        S_ = sec(w_, h_, cw, ch)
        out = []
        for i in range(8):
            p0, p1, p2 = Vector(S_[i - 1]), Vector(S_[i]), Vector(S_[(i + 1) % 8])
            a, b = p1 + (p0 - p1) * k, p1 + (p2 - p1) * k
            out += [tuple(a), tuple((a + b) / 2 * 0.5 + p1 * 0.5), tuple(b)]
        return out

    def loft(rows, back=True):
        bm = bmesh.new()
        R_ = [[bm.verts.new((p[0], p[1], z)) for p in sc_] for (z, sc_) in rows]
        m = len(R_[0])
        for a, b in zip(R_, R_[1:]):
            for k in range(m):
                bm.faces.new((a[k], a[(k + 1) % m], b[(k + 1) % m], b[k]))
        if back:
            bm.faces.new(R_[0])
        for f in bm.faces:
            f.normal_update()
            c = f.calc_center_median()
            o = Vector((c.x - cx, c.y, 0)) if abs(f.normal.z) < 0.9 else Vector((0, 0, -1))
            if f.normal.dot(o) < 0:
                f.normal_flip()
        g.put(bm)
    cw, ch = 0.084, 0.088
    zf = 0.945
    fr = rsec(w - 0.002, h - 0.002, cw, ch, 0.30)
    loft([(0.172, rsec(w, h, cw, ch, 0.30)), (zf - 0.004, rsec(w, h, cw, ch, 0.30)), (zf, fr)])
    loft([(-0.318, sec(w - 0.008, h - 0.006, cw - 0.002, ch - 0.002)), (0.172, sec(w - 0.008, h - 0.006, cw - 0.002, ch - 0.002))])
    # ön yüz ve pencere
    hole = circle(cx, 0.006, 0.119, 30)
    poly(g, [[(p[0], p[1], zf) for p in fr], [(p[0], p[1], zf) for p in hole]], (0, 0, 1))
    lathe_sec(g, (cx, 0.006, 0), 'z', [(0.119, zf - 0.020), (0.1195, zf + 0.004), (0.124, zf + 0.007), (0.128, zf + 0.004), (0.128, zf)][::-1], 30)
    lathe_sec(g, (cx, 0.006, 0), 'z', [(0.119, zf - 0.020), (0.092, zf - 0.010), (0.060, zf - 0.003), (0.030, zf + 0.0005), (0.0, zf + 0.002)], 30, col=0x6C7478, cls=GLASS)
    # açık duran iki parçalı kapak: her biri üç yüzlü saçak, köşeleri öne sivri
    for e, yr, yt in ((1, 0.040, 0.100), (-1, -0.020, -0.100)):
        R_ = [(-w, yr), (-w, yt), (-w + cw, e * h), (w - cw, e * h), (w, yt), (w, yr)]
        F_ = [None, (-w - 0.004, yt * 1.02, 0.135), (-w + cw - 0.004, e * (h + 0.008), 0.045), (w - cw + 0.004, e * (h + 0.008), 0.045), (w + 0.004, yt * 1.02, 0.135), None]
        quads = [[(R_[0], 0), (R_[1], 0), F_[1]], [(R_[1], 0), (R_[2], 0), F_[2], F_[1]], [(R_[2], 0), (R_[3], 0), F_[3], F_[2]], [(R_[3], 0), (R_[4], 0), F_[4], F_[3]], [(R_[4], 0), (R_[5], 0), F_[4]]]
        for q in quads:
            pts = []
            for p in q:
                if len(p) == 2:
                    pts.append(Vector((cx + p[0][0], p[0][1], zf - 0.002)))
                else:
                    pts.append(Vector((cx + p[0], p[1], zf + p[2])))
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
            c = sum(pts, Vector()) / len(pts)
            if n.dot(Vector((c.x - cx, c.y, 0))) < 0:
                n = -n
            poly(g, [[tuple(p + n * 0.003) for p in pts]], tuple(n))
            poly(g, [[tuple(p) for p in pts]], tuple(-n), col=0x5B6049)
        with g.lvl(1):
            rim = [Vector((cx + R_[0][0], R_[0][1], zf))] + [Vector((cx + f[0], f[1], zf + f[2])) for f in F_[1:5]] + [Vector((cx + R_[5][0], R_[5][1], zf))]
            weld(g, [tuple(p) for p in rim], 0.0032)
            # menteşe ve mandallar
            cyl(g, (cx, e * (h + 0.006), zf - 0.012), 0.009, 0.060, 'x', STEEL_C, STEEL, n=10)
            for x in (-0.050, 0.050):
                box(g, (cx + x * 0.9, e * 0.146, zf + 0.008), (0.020, 0.014, 0.014), DARK_C, PAINT, M=Rz(e * (0.75 if x < 0 else -0.75)))
    # arkada konik kutu
    hexa(Drop(g, (0, 0, 1)), [(cx - 0.104, -0.070, -0.566), (cx + 0.072, -0.070, -0.566), (cx + 0.072, 0.024, -0.566), (cx - 0.104, 0.024, -0.566),
                              (cx - 0.104, -0.064, -0.318), (cx + 0.072, -0.064, -0.318), (cx + 0.072, 0.064, -0.318), (cx - 0.104, 0.064, -0.318)], bev=0.005)
    with g.lvl(1):
        # kılıfın arka kenar halkası, gövde boyunca dikiş ve vidalar
        weld(g, [(p[0], p[1], 0.172) for p in rsec(w + 0.001, h + 0.001, cw, ch, 0.30)] + [(*rsec(w + 0.001, h + 0.001, cw, ch, 0.30)[0], 0.172)], 0.0040)
        slab(g, basis((cx - 0.016, -0.022, -0.566), (0, 0, -1), (0, 1, 0)), rc(-0.072, -0.034, 0.072, 0.034), 0.006)
        cyl(g, (cx - 0.050, 0.004, -0.576), 0.016, 0.018, 'z', STEEL_C, STEEL, n=12)
        boxr(g, cx - 0.040, cx + 0.040, h - 0.008, h + 0.004, -0.220, 0.060)
        boxr(g, cx - 0.036, cx + 0.036, -h - 0.006, -h + 0.006, -0.220, 0.060)
        # kablo: arka kutudan göbeğe
        tube(g, rounded([(cx - 0.100, -0.030, -0.460), (cx - 0.150, -0.045, -0.450), (0.655, -0.050, -0.330), (0.622, -0.030, -0.250)], 0.05), 0.0105, BLACK_C, RUBBER, n=7)
    # ayak: göbekten iki kol, dik mil, gövdeye flanş
    for z in (0.150, -0.190):
        kol = [(0.604, 0.030), (0.640, 0.000), (0.690, 0.010), (0.714, 0.045), (0.714, -0.045), (0.690, -0.030), (0.640, -0.032), (0.604, -0.062)]
        prism(g, kol, z - 0.016, z + 0.016, 'xy')
        cyl(g, (0.718, 0.0, z), 0.0125, 0.112, 'y', n=12, bev=0.002)
        boxr(g, 0.728, cx - w + 0.006, -0.084, 0.084, z - 0.034, z + 0.034, bev=0.004)
    with g.lvl(2):
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            x, y = cx + 0.1235 * math.cos(a), 0.006 + 0.1235 * math.sin(a)
            rv(g, (x, y, zf + 0.0065), (0, 0, 1), 0.0045)
        for z in (-0.30, -0.14, 0.02, 0.155):
            for y in (-0.080, 0.080):
                rv(g, (cx + w - 0.008, y, z), (1, 0, 0), 0.0068)
        for z in (0.19, 0.44, 0.69, 0.92):
            for y in (-0.060, 0.060):
                rv(g, (cx + w, y, z), (1, 0, 0), 0.0068)
        for (x, y) in ((-0.085, -0.050), (0.055, -0.050), (-0.085, 0.006), (0.055, 0.006)):
            rv(g, (cx + x, y, -0.572), (0, 0, -1), 0.0060)


def arms(g):
    for s in (1, -1):
        hub(g, s)
        for d in (1, -1):
            rail(g, s, d)
            bracket(g, s, d)
    flir(g)


# ================================================================ füze (ms<i>; yalnız dış görünüş)
RR = 0.0635


def body_r(t):
    """Burundan t metre geride gövde yarıçapı (uç 0)."""
    if t >= 0.335:
        return RR
    k = t / 0.335
    return 0.0165 + (RR - 0.0165) * math.sin(k * math.pi / 2) ** 0.86


def missile(g, s, d):
    with g.at(Tr(s * DX, DYS[s, d], ZN) @ Ry(math.pi)):      # yerel z burundan geriye
        # metal uç, gri başlık, gövde (renk kuşakları boya kancasında)
        tip = [(0.0, 0.0)] + [(0.0265 * math.sin(math.radians(a)), 0.026 * (1 - math.cos(math.radians(a)))) for a in (25, 50, 75, 90)]
        lathe_sec(g, (0, 0, 0), 'z', tip + [(body_r(0.055), 0.055), (body_r(0.080), 0.080)], 20, col=0x9A8F76, cls=BRIGHT)
        nose = [(body_r(0.080), 0.080), (body_r(0.080) + 0.0012, 0.082), (body_r(0.120) + 0.0005, 0.120), (body_r(0.170), 0.170), (body_r(0.230), 0.230), (body_r(0.290), 0.290), (RR, 0.335), (RR, 0.586)]
        lathe_sec(g, (0, 0, 0), 'z', nose, 20, col=GREY_N)
        ring = lambda t, w=0.0055, r=0.0024: [(RR, t - w), (RR + r, t - w + 0.0015), (RR + r, t + w - 0.0015), (RR, t + w)]
        main = ([(RR, 0.586)] + ring(0.594) + ring(0.726) + ring(1.050) + ring(2.040) + ring(2.092) + ring(2.144) +
                [(RR, 2.870), (RR + 0.002, 2.874), (RR + 0.002, LR - 0.004), (RR - 0.001, LR), (0.0545, LR), (0.0525, LR - 0.004)])
        lathe_sec(g, (0, 0, 0), 'z', main, 20, col=OLV)
        lathe_sec(g, (0, 0, 0), 'z', [(0.0525, LR - 0.004), (0.0515, LR - 0.060), (0.0440, LR - 0.060), (0.0440, LR - 0.030), (0.0380, LR - 0.028), (0.0300, LR - 0.085), (0.0, LR - 0.085)], 20, col=0x26221C, cls=BLACK)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            with g.at(Rz(a)):
                # burun kanadı: koyu gri üçgen; kuyruk kanadı: arka kenarı geriye yatık
                fin(g, [(RR - 0.006, 0.236), (RR - 0.006, 0.500), (0.205, 0.500), (0.205, 0.488)], 0.0050, 0.014, 0x3E4146)
                fin(g, [(RR - 0.003, 2.205), (RR - 0.003, 2.850), (0.315, 2.912), (0.315, 2.474)], 0.0062, 0.016, OLV2)
                with g.lvl(1):
                    # uçtaki açık renkli tırnak (kavisli) ve küçük pimi; kök pabucu
                    zb = lambda r: 2.850 + (r - RR + 0.003) * (0.062 / (0.315 - RR + 0.003))
                    tirn = [(0.262, zb(0.262) - 0.150), (0.318, zb(0.318) - 0.168), (0.319, zb(0.319) - 0.010), (0.300, zb(0.300) + 0.006), (0.272, zb(0.272) - 0.030)]
                    with g.at(Rx(0)):
                        prism(g, [(r, z) for (r, z) in tirn], -0.0076, 0.0076, 'xz')
                    box(g, (RR + 0.006, 0, 2.530), (0.018, 0.020, 0.560), OLV2, PAINT)
                with g.lvl(2):
                    cyl(g, (0.300, 0, zb(0.300) - 0.030), 0.0085, 0.020, 'y', 0xC2B68F, PAINT, n=10)
                    for z in (2.32, 2.52, 2.72):
                        rv(g, (RR + 0.013, 0.0101, z), (0, 1, 0), 0.0050)
                        rv(g, (RR + 0.013, -0.0101, z), (0, -1, 0), 0.0050)
        with g.lvl(1):
            # askı pabuçları (raya bakan yanda) ve kuşakların toka yerleri
            with g.at(Rz(0.0 if s > 0 else math.pi)):
                for t in (0.545, 1.345, 2.080):
                    box(g, (RR + 0.004, 0, t), (0.016, 0.034, 0.055), 0x5A5646, PAINT)
            for t in (0.594, 0.726, 1.050, 2.040, 2.092, 2.144):
                for a in (-2.2, -0.94):
                    with g.at(Rz(a)):
                        box(g, (RR + 0.0035, 0, t), (0.006, 0.014, 0.016), 0x8A8370, STEEL)


def fin(g, pts, t, b, col):
    """Kanat: (r, z) çevre çizgisi, ortada t yarı kalınlıkta düz, kenarları b eninde sıfıra inceltilmiş; iki yüz birer ada."""
    n = len(pts)
    ar = C7._area2(pts)
    sg = 1 if ar > 0 else -1
    inner = []
    for i in range(n):
        p0, p1, p2 = Vector((*pts[i - 1], 0)), Vector((*pts[i], 0)), Vector((*pts[(i + 1) % n], 0))
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x, 0)) * sg, Vector((-e2.y, e2.x, 0)) * sg
        # kök kenarı (gövdede) kaydırılmaz
        b1 = 0.0 if (i == 1) else b
        b2 = 0.0 if (i == 0) else b
        d = e1.x * e2.y - e1.y * e2.x
        a1, a2 = p1 + n1 * b1, p1 + n2 * b2
        if abs(d) < 1e-6:
            inner.append((a1.x, a1.y))
        else:
            tt = ((a2.x - a1.x) * e2.y - (a2.y - a1.y) * e2.x) / d
            q = a1 + e1 * tt
            inner.append((q.x, q.y))
    for side in (1, -1):
        bm = bmesh.new()
        O = [bm.verts.new((p[0], side * 0.0009, p[1])) for p in pts]
        I = [bm.verts.new((p[0], side * t, p[1])) for p in inner]
        fs = [bm.faces.new(I)]
        for i in range(n):
            j = (i + 1) % n
            if i == 0:
                continue
            fs.append(bm.faces.new((O[i], O[j], I[j], I[i])))
        for f in fs:
            f.normal_update()
            if f.normal.y * side < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, col)


def build(g):
    ring = octo(0.590, 0.466)
    with g.part('base'):
        carrier(g, ring)
        pedestal(g)
        for (c, r) in (((1.25, 0.565, 3.045), 0.20), ((-1.25, 0.565, 3.045), 0.20), ((1.24, 0.41, -1.267), 0.13), ((-1.24, 0.41, -1.267), 0.13),
                       ((-0.935, 1.97, 2.085), 0.12)):
            g.oil.append((c, r))
    with g.part('yaw'):
        turret_body(g)
        canopy(g)
        front_shield(g)
        rear_gear(g)
        trunnions(g)
    with g.part('pitch'):
        arms(g)
    for (x, y, z) in TIPS:
        ms = g.store()
        with g.part(ms):
            missile(g, 1 if x > 0 else -1, 1 if y > 0 else -1)
    print('GIZLI yuz atildi', cull_hidden(g))




# ================================================================ boya kancası
def paint(P):
    """Resimlerdeki görünüş: yeşil boyada açık kenar çizgileri, kapak ve kancaların altında kahverengi akıntı, üst yüzlerde haki
    dökük lekeler; siyah raylar; füzelerde gri başlık, beyaz kuşaklar; tozlu cam; paslı kahverengi lastik örtü, çamurlu yürüyüş
    takımı. Yazı ve işaret yok."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    nx, ny, nz = P.nx, P.ny, P.nz
    K_ = P.K
    lin, fbm, mix = P.lin_hex, P.fbm, P.mix
    cov, pid = P.cover, P.pid
    part = lambda k: cov & (pid == P.PID.get(k, -9))
    base, yawp, pit = part('base'), part('yaw'), part('pitch')
    ms = cov & np.isin(pid, [v for k, v in P.PID.items() if k.startswith('ms')])
    painted = (P.cls == K_.PAINT) & cov
    steel, rubber, glass = (P.cls == K_.STEEL) & cov, (P.cls == K_.RUBBER) & cov, (P.cls == K_.GLASS) & cov
    C = P.C
    ax = np.abs(x)
    W = lambda m: m[..., None]
    clip = lambda v: np.clip(v, 0, 1)
    sm = lambda e0, e1, v: (lambda t: t * t * (3 - 2 * t))(clip((v - e0) / (e1 - e0)))
    up = clip((ny - 0.35) / 0.5)
    vert = 1 - clip((np.abs(ny) - 0.3) / 0.3)

    # ---- füzeler: uçtan uzaklığa göre kuşaklar
    t = PITCH[2] + ZN - z
    yc = np.where(x > 0, np.where(y > PITCH[1], DYS[1, 1], DYS[1, -1]), np.where(y > PITCH[1], DYS[-1, 1], DYS[-1, -1])) + PITCH[1]
    dx_, dy_ = x - np.sign(x) * DX, y - yc
    r = np.hypot(dx_, dy_)
    body = ms & (r < RR + 0.0045) & (P.cls != K_.BLACK)
    fins = ms & ~body & painted
    ang = np.mod(np.degrees(np.arctan2(dy_, dx_)), 90.0)
    off = np.radians(np.minimum(ang, 90.0 - ang)) * np.maximum(r, 1e-3)
    chipS = fbm(x * 38 + 3, y * 38, z * 38, 3)
    dirtM = fbm(x * 9 + 1, y * 9, z * 5, 3)
    white = body & painted & (((t > 0.612) & (t < 0.718)) | ((t > 0.734) & (t < 0.802)) | ((t > 1.300) & (t < 1.368)))
    stripe = body & painted & (off < 0.0055) & (t > 0.235) & (t < 0.500)
    worn = chipS > 0.72
    C = np.where(W(white & ~worn), mix(C, lin(0xB9AF9C) * (0.90 + 0.14 * P.n2)[..., None], 0.94), C)
    C = np.where(W(white & ~worn), mix(C, lin(0x7E735E), 0.38 * clip((dirtM - 0.42) / 0.25)), C)
    C = np.where(W(stripe & (chipS < 0.66)), mix(C, lin(0xB4B2AA), 0.80), C)
    head = ms & painted & (t > 0.080) & (t < 0.586)
    C = np.where(W(head & ~stripe), C * (0.90 + 0.22 * dirtM)[..., None], C)
    C = np.where(W(head & (chipS > 0.755)), mix(C, lin(0x8D9092), 0.55), C)
    tipm = ms & (t < 0.0795)
    C = np.where(W(tipm), mix(C, lin(0x6F695C), 0.45), C)
    P.GL += 0.10 * head + 0.06 * (body & painted)
    # bileziklerin kenarı açık, araları koyu
    for tc in (0.594, 0.726, 1.050, 2.040, 2.092, 2.144):
        d = np.abs(t - tc)
        C = np.where(W(body & (np.abs(d - 0.0045) < 0.0016)), mix(C, lin(0xA3987A), 0.50), C)
        C = np.where(W(body & (d > 0.0062) & (d < 0.0110)), C * 0.70, C)
    # gövdenin kahverengiye çalan lekesi; kanatların kenarı ve ucu
    C = np.where(W(body & painted & (t > 0.82) & ~white), mix(C, lin(0x6E5F45), 0.32 * clip((dirtM - 0.40) / 0.3)), C)
    tailf = fins & (t > 2.15)
    C = np.where(W(tailf), mix(C, lin(0x5A5238), 0.35 * clip((fbm(x * 5, y * 5, z * 7, 3) - 0.45) / 0.25)), C)
    zt = 2.850 + (r - RR + 0.003) * (0.062 / (0.315 - RR + 0.003))
    tab = tailf & (r > 0.264) & (t > zt - 0.155)
    C = np.where(W(tab & (r > 0.270)), mix(C, lin(0xA99D78), 0.62 * (chipS < 0.62)), C)
    le = tailf & ((np.abs(r - 0.3145) < 0.0035) | (np.abs(t - zt) < 0.0045))
    C = np.where(W(le & (chipS > 0.40)), mix(C, lin(0xB0A684), 0.50), C)

    # ---- camlı kapak: üstte göğün donuk yansıması, altta tozlu akıntı, içerinin koyusu; kenarda fitil
    cg = yawp & glass
    a = np.degrees(np.arctan2(y - CY, -(z - CZ)))
    v = clip((a - 54.0) / 121.0)
    st1 = fbm(x * 30 + 2, v * 1.6, 0 * x + 3.0, 3)
    st2 = fbm(x * 11 + 7, v * 1.1 + 2, 0 * x + 9.0, 3)
    gc = mix(lin(0x1D1B1C), lin(0x5F5A59), clip(0.06 + 0.04 * clip(1 - v / 0.20) + 0.70 * sm(0.24, 0.70, v) + 0.06 * (st2 - 0.5))[..., None])
    gc = mix(gc, lin(0x7B766C), (clip(0.78 * sm(0.52, 0.98, v) * (0.94 + 0.12 * (st1 - 0.5))))[..., None])
    gc = mix(gc, lin(0x777373), (0.02 * clip((st1 - 0.56) / 0.16) * sm(0.15, 0.6, v) + 0.30 * clip((ax - (XG - 0.07)) / 0.06))[..., None])
    # içerideki çerçevenin gölgesi
    iw = (np.abs(ax - 0.300) < 0.010) & (v > 0.20) & (v < 0.80)
    ih = (np.abs(v - 0.34) < 0.012) & (ax < 0.300)
    gc = np.where(W(iw | ih), mix(gc, lin(0x282627), 0.12), gc)
    seal = (ax > XG - 0.016) | (v < 0.022) | (v > 0.978)
    gc = np.where(W(seal), mix(gc, lin(0x4A382C), 0.72), gc)
    C = np.where(W(cg), gc, C)
    P.GL -= cg * (0.52 + 0.12 * sm(0.45, 1.0, v))

    # ---- ısıl görüşün penceresi: üstte koyu, altta açık gri; kenarında sıcak halka
    wg = pit & glass
    wy, wx = y - PITCH[1] - 0.006, x - 0.868
    wr = np.hypot(wx, wy)
    wc = mix(lin(0x3A4045), lin(0x969D9F), (clip(0.52 - 3.4 * wy + 0.35 * (fbm(x * 8, y * 8, 1.0 + 0 * x, 3) - 0.5)))[..., None])
    wc = np.where(W(wr > 0.108), mix(wc, lin(0x5E4C3B), 0.55), wc)
    C = np.where(W(wg), wc, C)

    # ---- farlar: tozlu mercek
    lens = base & glass
    C = np.where(W(lens), mix(C, lin(0x8B8674), (0.15 + 0.40 * clip((fbm(x * 30, y * 30, z * 30, 2) - 0.45) / 0.2))[..., None]), C)

    # ---- raylar: koyu kahverengi siyah; füzenin sürttüğü kızakta aşınma
    rl = pit & (P.cls == K_.BLACK) & (ax > 0.64)
    C = np.where(W(rl), mix(C, lin(0x3A3128), 0.40 * clip((fbm(x * 6, y * 6, z * 3, 3) - 0.42) / 0.3)), C)

    # ---- haki dökük lekeler: üst yüzler, önlüğün önü, kutular
    k1 = fbm(x * 6.5 + 2, y * 6.5, z * 6.5, 5)
    k2 = fbm(x * 1.3 + 5, y * 1.3, z * 1.3 + 2, 2)
    grp = painted & (base | yawp | pit)
    lk = grp & (k1 > 0.745 + 0.10 * (k2 < 0.52) - 0.03 * up) & (k2 > 0.44) & ((up > 0.3) | (yawp & (nz > 0.5) & (z > 1.2)))
    edg = lk & (k1 < 0.757 + 0.10 * (k2 < 0.52) - 0.03 * up)
    C = np.where(W(lk), mix(C, lin(0x7B7757), 0.15), C)
    C = np.where(W(edg), mix(C, lin(0xA39B78), 0.14), C)
    P.H -= 0.00016 * lk
    # dik yüzlerde küçük kopuklar ve eğik çizikler
    c1 = fbm(x * 30 + 4, y * 30, z * 30, 3)
    side = grp & (vert > 0.5)
    pk = side & (c1 > 0.900) & (k2 > 0.50)
    C = np.where(W(pk), mix(C, lin(0x9A9272), 0.34), C)
    q = z * 0.62 + y * 0.78 + x * 0.4
    sc = side & (np.abs(fbm(q * 42, (y * 0.62 - z * 0.78) * 1.7, x * 2 + 6, 2) - 0.5) < 0.0085) & (fbm(x * 3, y * 3, z * 3 + 8, 2) > 0.60)
    C = np.where(W(sc), mix(C, lin(0xA89F80), 0.06), C)
    # kenarlarda ve cıvata başlarında incelmiş açık boya (resimlerdeki ince çizgiler); füzeler bu maskede değil
    ed_ = sys._getframe(1).f_globals.get('edge')
    if ed_ is not None:
        eg = grp * clip((ed_ - 0.30) / 0.45) * clip((P.AOS - 0.64) / 0.2) * (0.40 + 0.80 * clip((fbm(x * 7 + 3, y * 7, z * 7, 3) - 0.34) / 0.3))
        C = mix(C, lin(0x968E70), clip(eg * 0.46)[..., None])
    # yan levhaların ek yerlerinde ince açık çizgi (resim 1, 3): kapının çevresi, kabin ile motor bölmesinin eki
    sdk = base & painted & (np.abs(nx) > 0.8) & (ax > 1.31) & (y > 0.98) & (y < 1.97)
    zdk, ydk, zek, yek = (np.where(x < 0, a_, b_) for (a_, b_) in ((2.512, 2.480), (1.376, 1.373), (2.288, 2.312), (1.00, 1.40)))
    dln = np.minimum(np.abs(z - zdk) + 9.0 * (y < ydk - 0.01), np.abs(y - ydk) + 9.0 * ((z < zdk - 0.01) | (z > 3.36)))
    dln = np.minimum(dln, np.minimum(np.abs(z - 3.350) + 9.0 * (y < ydk - 0.01), np.abs(z - zek) + 9.0 * (y < yek)))
    lnk = sdk * clip(1.6 - dln / 0.0085) * (0.35 + 0.85 * clip((fbm(x * 6 + 1, y * 6, z * 6 + 4, 3) - 0.34) / 0.28))
    C = mix(C, lin(0x968E70), clip(lnk * 0.44)[..., None])

    # ---- kahverengi akıntı: kapakların, mandalların, kancaların ve dikişlerin altında; üst kenarlardan aşağı
    f1 = clip((fbm(x * 24 + 1, y * 0.9, z * 24, 3) - 0.40) / 0.22)
    f2 = clip((fbm(x * 9 + 6, y * 0.5, z * 9 + 3, 3) - 0.46) / 0.22)
    run = np.zeros_like(x, dtype=np.float32)

    def drip(m, yb, ln, k):
        """m maskesinde, yb yüksekliğinden ln metre boyunca aşağı akan leke."""
        d = yb - y
        run[:] = np.maximum(run, m * (d > -0.002) * np.exp(-np.clip(d, 0, None) / ln) * k)
    sideL, sideR = base & painted & (nx > 0.8), base & painted & (nx < -0.8)
    for (m0, rows) in ((sideL, DRIP_L), (sideR, DRIP_R)):
        for (za, zb, yb, ln, k) in rows:
            drip(m0 & (z > za) & (z < zb), yb, ln, k)
    sdp = base & painted & (np.abs(nx) > 0.8)
    drip(sdp & (z < C7.ZC - 0.01), C7.YL + 0.002, 0.085, 0.75)
    drip(sdp & (z > C7.ZC) & (ax > 1.32), C7.YT + 0.004, 0.10, 0.42)
    drip(base & painted & (nz < -0.8) & (z < -1.9), C7.YL + 0.002, 0.16, 0.62)
    drip(base & painted & (nz > 0.5) & (z > 3.3) & (y < 1.40), 1.395, 0.12, 0.40)
    drip(yawp & painted & (vert > 0.5) & (y < 2.89), 2.885, 0.14, 0.36)
    drip(yawp & painted & (vert > 0.5) & (y < 2.66) & (z > 1.3), 2.655, 0.09, 0.45)
    runA = clip(run * (0.30 + 0.75 * f1) * (0.55 + 0.6 * f2))
    rc_ = mix(lin(0x5B4A35), lin(0x857A5E), (clip((fbm(x * 12, y * 2, z * 12, 2) - 0.45) / 0.2))[..., None])
    C = mix(C, rc_, clip(runA * 0.33)[..., None])

    # ---- önlüğün burun kutusunda, saçağın altındaki koyu leke; alev sandığının üstünde is
    sm1 = yawp & painted & (nz > 0.7) & (z > 1.55)
    smA = sm1 * np.exp(-((y - 2.552) / 0.016) ** 2) * np.exp(-(x / 0.17) ** 4) * (0.45 + 0.9 * (c1 - 0.3))
    C = mix(C, lin(0x1F1E18), clip(smA * 0.75)[..., None])
    isb = base & painted & (up > 0.5) & (y > C7.YT + 0.08) & (ax < 0.70) & (z > 1.5) & (z < 2.3)
    isA = isb * np.exp(-((x + 0.05) / 0.34) ** 2) * clip((fbm(x * 9, y, z * 2.2, 3) - 0.38) / 0.25) * clip((2.1 - z) / 0.3)
    C = mix(C, lin(0x2A2A22), clip(isA * 0.42)[..., None])

    # ---- güverte: yolda ve kenarda toz
    dk = base & painted & (ny > 0.8) & (y < C7.YD + 0.03) & (y > C7.YD - 0.02)
    dkA = dk * clip((fbm(x * 2.2 + 3, y, z * 2.2, 4) - 0.42) / 0.2)
    C = mix(C, lin(0x8D8468), clip(dkA * 0.10)[..., None])
    C = C * (1 + (grp * up)[..., None] * np.array([0.17, 0.11, 0.05], np.float32))      # üst yüzlerde güneşte açılma

    # ---- lastik örtü: üstü pas kahvesi, dikey toz akıntısı, yatay çizikler, altı koyu
    sk = base & rubber & (ax > 1.30) & (y > 0.53) & (y < 0.96)
    s1 = clip((fbm(z * 17 + 3, y * 0.7, 0 * x + 1.0, 3) - 0.42) / 0.24)
    s2 = clip((fbm(z * 4 + 3, y * 2.0, 0 * x + 5.0, 3) - 0.40) / 0.25)
    top = clip((y - 0.70) / 0.22)
    C = np.where(W(sk), C * np.array([0.66, 0.58, 0.53], np.float32), C)
    C = np.where(W(sk), mix(C, lin(0x6A5846), clip(0.01 + 0.74 * top ** 6 * (0.55 + 0.6 * s2))[..., None]), C)
    C = np.where(W(sk), mix(C, lin(0x8A7860), clip((0.09 + 0.30 * top ** 2) * top * s1)[..., None]), C)
    hs = sk & (np.abs(fbm(z * 2.2, y * 55, 0 * x + 3, 2) - 0.5) < 0.006) & (fbm(z * 5 + 8, y * 9, 0 * x + 2, 2) > 0.56)
    C = np.where(W(hs), mix(C, lin(0x8C8272), 0.13), C)
    C = np.where(W(sk & (y < 0.60)), mix(C, lin(0x4C4130), clip((0.60 - y) / 0.05 * 0.28 * (0.5 + s2))[..., None]), C)

    # ---- yürüyüş takımı: koyu kahverengi çamur, kuru toz; lastiklerin yüzü tozlu, palet pas kahvesi, borular parlak
    rg = base & (ax > 0.86) & (y < 0.90) & ~sk
    hgt = clip((0.90 - y) / 0.70)
    C = np.where(W(rg & painted & (ax < 1.30) & (y < 0.75)), C * np.array([0.45, 0.42, 0.40], np.float32), C)
    C = np.where(W(rg & painted & (ax >= 1.30)), C * np.array([0.90, 0.85, 0.80], np.float32), C)
    nm = fbm(x * 5.5 + 4.0, y * 5.5, z * 5.5, 4)
    cake = rg * hgt ** 0.6 * clip((nm - 0.33) / 0.28) * (0.55 + 0.6 * (1 - P.AOS))
    dry = fbm(x * 13 + 7, y * 13, z * 13, 2)
    mudc = mix(lin(0x2A221A), lin(0x40362A), (clip((dry - 0.38) / 0.3) * clip((y - 0.12) / 0.4))[..., None])
    C = mix(C, mudc * (0.85 + 0.3 * P.hi)[..., None], clip(cake * 0.85)[..., None] * 0.85)
    P.H += 0.0014 * cake * (fbm(x * 45, y * 45, z * 45, 2) - 0.35)
    P.GL -= 0.2 * cake
    ty = rg & rubber
    C = np.where(W(ty), mix(C, lin(0x231D17), (0.30 + 0.35 * clip((nm - 0.35) / 0.3))[..., None]), C)
    tr = rg & steel & (np.abs(ax - 1.08) < 0.20)
    pipe = tr & (P.hi > 0.0) & (fbm(x * 9, y * 20, z * 20, 2) > 0.52) & (P.AOS > 0.80)
    C = np.where(W(tr), mix(C, lin(0x2C221A), 0.68), C)
    C = np.where(W(pipe), mix(C, lin(0x7C766A), 0.26), C)
    low = base & (y < 0.88) & (ax <= 0.86)
    spl = low * clip((0.88 - y) / 0.4) * clip((fbm(x * 9, y * 3, z * 9, 3) - 0.38) / 0.25)
    C = mix(C, lin(0x50442F), clip(spl * 0.6)[..., None])
    nose = base & painted & (nz > 0.2) & (y < 1.1) & (z > 3.0)
    C = mix(C, lin(0x4A3F2C), (nose * clip((1.1 - y) / 0.6) * clip((fbm(x * 7, y * 4, z * 4, 4) - 0.44) / 0.2) * 0.55)[..., None])
    P.C = C


# akıntı başlayan yerler (z0, z1, üst y, boy, güç): sol ve sağ yan levha
DRIP_L = [(2.541, 2.775, 1.762, 0.16, 0.95), (2.163, 2.262, 1.748, 0.13, 0.85), (1.534, 1.636, 1.752, 0.10, 0.60), (1.777, 1.915, 1.573, 0.14, 0.95),
          (2.285, 2.405, 1.720, 0.12, 0.70), (2.255, 2.290, 1.650, 0.10, 0.9), (2.633, 2.830, 1.005, 0.05, 0.5), (2.48, 3.35, 1.372, 0.12, 0.62)] + [
          (1.630, 1.660, yy - 0.012, 0.09, 0.9) for yy in (1.913, 1.806, 1.642, 1.460, 1.287, 1.110)]
DRIP_R = [(2.573, 2.805, 1.768, 0.15, 0.8), (1.581, 1.668, 1.755, 0.16, 0.95), (2.199, 2.283, 1.755, 0.14, 0.85), (1.683, 1.862, 1.812, 0.12, 0.7),
          (2.093, 2.283, 1.016, 0.05, 0.5), (2.767, 2.965, 1.016, 0.05, 0.5), (2.50, 3.35, 1.376, 0.12, 0.62)] + [
          (1.672, 1.702, yy - 0.012, 0.09, 0.9) for yy in (1.776, 1.648, 1.474, 1.241, 1.118)] + [(2.350, 2.382, 1.890, 0.12, 0.9)]
