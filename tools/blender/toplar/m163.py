# M163 Vulcan Air Defense System (özgün sürüm, 1968–1975 görünüşü): M741 taşıyıcı (M113A1 gövdesi, yan yüzdürme
# kutuları, denge kanadı kutusu, lastik palet örtüsü), M157 kulesi, M168 20 mm altı namlulu döner top, açık çanaklı AN/VPS-2
# menzil radarı (üç kollu besleyici), M61 jiroskoplu öngörü nişangâhı ve M134 dürbün (2026-12-23, m163 modelcisi).
# PIVADS (1984–88) ve radomlu radar değil: kullanıcının görselleri açık çanak ve özgün nişangâh gösteriyor.
# Düzen (plan.md; TM 9-2350 şekilleri, afvinteriors M163/M741/M113 sayfaları, Commons fotoğrafları):
#   ön: denge kanadı kutusu ön levhada (aracın solunda tutamak oyuğu, iki küçük kare oyuk, altta üç menteşe); üstünde topun
#       yürüyüş kilidi (ağız kelepçesini alan dikme); üst köşelerde far grupları ve tel koruyucuları, sağ grubun içinde
#       yuvarlak korna; sol alt köşede iki yedek palet pabucu; alt ön levhada iki çekme gözü ve asılı U kilit
#   tavan: sürücü kapağı sol önde (önünde üç M17 periskop ve M19 yeri), ortada motor hava giriş ızgarası, sağ önde egzoz
#       ızgarası ve içinden çıkıp sağa dönen egzoz dirseği; kule ortada; komutan kapağı sağ arkada; sol arkada yakıt dolum
#       kapağı ve kazma, balta, levye, kürek; sağ kenarda bağlı rulo ve iki çanta; dört kaldırma gözü
#   yanlar: yüzdürme kutusu (iki levha, eğik önü ön levhayla aynı düzlemde, beyaz yıldız), altında lastik palet örtüsü, iki
#       ucunda saç çamurluk; beş çift yol tekerleği (1., 2. ve 5. istasyonda amortisör), tahrik önde, gergi arkada
#   arka: rampa (aracın solunda dışa menteşeli kapı, sağda sarılı çekme halatı), altta çeki kancası ve römork prizi; iki
#       yanda basamaklı çamurluk kutuları, üstlerinde bidonlar, üst köşelerde stop lambaları
# Parçalar: base gövde; yaw kule (çanak, güverte, nişancı kuyusu, kalkan, yanaklar, solda top kalkanı kutusu, nişangâh ve
# koruma kemerleri, sağda verici-alıcı kutusu ve anten çatalı, telsiz antenleri); pitch beşik ve besleme olukları; recoil
# M168; lp0 radar çanağı (topla aynı açıyla kendi ekseninde döner).
import os
import sys
import math
import random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import _m113 as H  # noqa: E402
from _m113 import *  # noqa: E402,F401,F403

BOYA = 0x55523A        # Lusterless Olive Drab, FS 34087 (MERDC öncesi tek renk ABD Ordusu boyası; kaynaklardaki karşılıklar
                       # #514C40 ve #636036 arasında, resmî RGB yok)
PRIMER = 0x8C8742      # çinko kromat astar (alüminyum zırhta sarımsı yeşil)
RUST = 0x5E4630
DUST = 0x958B74
MUD = 0x54483A
WEAR = 0.8
BEVEL = 0.008
SOOT = 0.35
PITCH = (0.0, 2.42, 0.48)
TIP = (0.0, 0.0, 1.52)
RC = 0.068
TIPS = [(round(RC * math.cos(math.radians(a)), 4), round(RC * math.sin(math.radians(a)), 4), 1.52) for a in range(0, 360, 60)]
RECOIL = (0.012, 0.012)
ELEV = (-5.0, 80.0)
LOD_TRIS = (26000, 5000)
RADAR_P = (-1.03, 2.56, 0.20)

# ---------------------------------------------------------------- gövde ölçüleri (plan.md)
ROOF, XS, XL, BELLY, SPON = 1.83, 1.27, 0.86, 0.41, 0.80
ZR0, RTAN = -1.80, 0.149
ZG, ZN, ZLF = 1.76, 2.79, 2.565
SQ = math.sqrt(0.5)
GN = (0.0, SQ, SQ)
SG = math.sqrt(2) * (ROOF - SPON)
RA = math.atan(RTAN)
RV = Vector((0.0, math.cos(RA), math.sin(RA)))
RN = Vector((0.0, math.sin(RA), -math.cos(RA)))
POD = [(1.27, 0.97), (1.40, 0.97), (1.427, 0.997), (1.427, 1.753), (1.40, 1.78), (1.27, 1.78)]
ZPR = -1.55
INTAKE = (-0.30, 0.18, 0.95, 1.62)
EXHAUST = (-1.15, -0.45, 0.98, 1.60)
EXH = (-1.00, 1.46)    # egzoz dirseğinin flanşı (ızgaranın üstünde)
DRV = (0.62, 1.26)
CMD = (-0.38, -1.12)
FILL = (0.99, -1.30)
GEAR = H.Gear(1.08, [-0.89, -0.223, 0.443, 1.11, 1.777], 0.35, (2.444, 0.50), (-1.50, 0.46))
OLIVE_C = 0x5B5A3E     # kanvas (zeytin yeşili pamuk)
WEB_C = 0x4E4B37       # kayış
RUB_C = 0x4B4936       # palet örtüsü: lastik, gövdeyle birlikte zeytin yeşili boyalı (WE65009)
LENS_C = 0x8E9A9C
DARK_LENS = 0x5E6868
RED_C = 0x6A1E18
EXH_C = 0x4A3B2E
CAN_C = 0x4F5137
TV_TOP = 0.80 + SQ * 1.26   # denge kanadı kutusunun üst yüzü (y)


def zrear(y):
    return ZR0 + RTAN * (y - BELLY)


def zglac(y):
    return ZN - (y - SPON)


def zlow(y):
    return ZLF + (ZN - ZLF) * (y - BELLY) / (SPON - BELLY)


def G(s, x=0.0, off=0.0):
    """Üst ön levhada nokta: s burundan yukarı eğim boyu, off dış normal boyunca."""
    return (x, SPON + SQ * s + SQ * off, ZN - SQ * s + SQ * off)


def R(x, t, off=0.0):
    """Arka levhada nokta: t levha boyunca alt kenardan (y = 0,41), off dışa (arkaya)."""
    return (x, BELLY + RV.y * t + RN.y * off, ZR0 + RV.z * t + RN.z * off)


# Yerel çerçeveler (sağ elli): ön levha (x, s yukarı, dışa), arka levha (−x, t yukarı, dışa)
GF = frame_of(Vector((1, 0, 0)), Vector((0, SQ, -SQ)), Vector(GN), (0.0, SPON, ZN))
RF = frame_of(Vector((-1, 0, 0)), RV, RN, (0.0, BELLY, ZR0))


def rframe(x, t):
    return Tr(*R(x, t)) @ frame_of(Vector((-1, 0, 0)), RV, RN, (0, 0, 0))


def circ_xz(cx, cz, r, y, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), y, cz + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def rect_xz(x0, x1, z0, z1, y):
    return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]


class DropL:
    """Drop gibi ama yönler yerel (geçerli g.at çerçevesinde): o yöne bakan düz yüzler atılır (levhaya oturan gizli taban)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        dead = [f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


def raised(g, c, s, M=None, col=None, cls=PAINT, lvl=None, down=(0, -1, 0), pat=None):
    """Yüzeye oturan ince parça (kayış, lama, çerçeve): kutu, oturduğu yüzü (yerel down) atılmış."""
    box(DropL(g, down), c, s, col, cls, M=M, lvl=lvl, pat=pat)


def scarf_tube(g, c, r, t, y0, h_lo, h_hi, hi_dir, col=None, cls=PAINT, n=16):
    """Ağzı eğik kesik dik boru (egzoz başlığı): c = (x, z), dipte y0; yüksek kenar xz'de hi_dir yönünde (y0 + h_hi),
    alçak kenar karşıda (y0 + h_lo): ağız alçak yana ve yukarı bakar. Dış ve iç yüz, üstte ağız kenarı."""
    hx, hz = hi_dir
    L = math.hypot(hx, hz)
    hx, hz = hx / L, hz / L
    bm = bmesh.new()

    def ring(rr, top):
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n
            dx, dz = math.cos(a), math.sin(a)
            y = y0 + (h_lo + (h_hi - h_lo) * (1 + dx * hx + dz * hz) / 2 if top else 0.0)
            out.append(bm.verts.new((c[0] + rr * dx, y, c[1] + rr * dz)))
        return out

    ob, ot, ib, it = ring(r, False), ring(r, True), ring(r - t, False), ring(r - t, True)
    for k in range(n):
        k1 = (k + 1) % n
        a = 2 * math.pi * (k + 0.5) / n
        rad = Vector((math.cos(a), 0, math.sin(a)))
        for quad, want in (((ob[k], ob[k1], ot[k1], ot[k]), rad), ((ib[k], ib[k1], it[k1], it[k]), -rad),
                           ((ot[k], ot[k1], it[k1], it[k]), Vector((-hx * 0.3, 1.0, -hz * 0.3)))):
            f = bm.faces.new(quad)
            f.normal_update()
            if f.normal.dot(want) < 0:
                f.normal_flip()
    g.put(bm, col, cls)


def _area(lp):
    return sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1] for i in range(len(lp)))


def side_plate(g, pts, x0, x1, holes=(), col=None, cls=PAINT, lvl=None):
    """Dik ince levha (x0..x1 kalınlık), (z, y) çevre çizgisi: dış (+x) ve iç (−x) yüz, kenarlar; hepsi tek yüzlü."""
    poly(g, [[(x1, p[1], p[0]) for p in pts]] + [[(x1, p[1], p[0]) for p in h] for h in holes], (1, 0, 0), col, cls, lvl=lvl)
    poly(g, [[(x0, p[1], p[0]) for p in pts]] + [[(x0, p[1], p[0]) for p in h] for h in holes], (-1, 0, 0), col, cls, lvl=lvl)
    for lp, hole in [(pts, False)] + [(h, True) for h in holes]:
        sg = 1 if _area(lp) > 0 else -1
        if hole:
            sg = -sg
        n = len(lp)
        for i in range(n):
            (za, ya), (zb, yb) = lp[i], lp[(i + 1) % n]
            on = (0.0, -(zb - za) * sg, (yb - ya) * sg)
            poly(g, [[(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]], on, col, cls, lvl=lvl)


# ================================================================ gövde
def hull(g):
    zr1 = zrear(ROOF)
    ring = circ_xz(0, 0, 0.62, ROOF, 36)
    poly(g, [[(XS, ROOF, zr1), (XS, ROOF, ZG), (-XS, ROOF, ZG), (-XS, ROOF, zr1)], ring,
             rect_xz(INTAKE[0], INTAKE[1], INTAKE[2], INTAKE[3], ROOF), rect_xz(EXHAUST[0], EXHAUST[1], EXHAUST[2], EXHAUST[3], ROOF)],
         (0, 1, 0))
    for s in (1, -1):
        X = s * XS
        pts = [(X, SPON, zrear(SPON)), (X, SPON, ZN), (X, 0.97, zglac(0.97)), (X, 0.97, ZPR), (X, 1.78, ZPR),
               (X, 1.78, zglac(1.78)), (X, ROOF, ZG), (X, ROOF, zr1)]
        poly(g, [pts], (s, 0, 0))
        poly(g, [[(s * XL, SPON, zrear(SPON)), (X, SPON, zrear(SPON)), (X, SPON, ZN), (s * XL, SPON, ZN)]], (0, -1, 0))
        poly(g, [[(s * XL, BELLY, ZR0), (s * XL, BELLY, ZLF), (s * XL, SPON, ZN), (s * XL, SPON, zrear(SPON))]], (s, 0, 0))
    # üst ön levha (denge kanadı kutusunun arkası delik: kutu kendi yüzleriyle kapanır)
    poly(g, [[G(0, XS), G(0, -XS), G(SG, -XS), G(SG, XS)], [G(0.06, 0.86), G(1.26, 0.86), G(1.26, -0.86), G(0.06, -0.86)]], GN)
    poly(g, [[(XL, BELLY, ZLF), (-XL, BELLY, ZLF), (-XL, SPON, ZN), (XL, SPON, ZN)]], (0, -0.5, 0.866))
    poly(g, [[(XL, BELLY, ZR0), (-XL, BELLY, ZR0), (-XL, BELLY, ZLF), (XL, BELLY, ZLF)]], (0, -1, 0))
    tS = (SPON - BELLY) / RV.y
    tR = (ROOF - BELLY) / RV.y
    outer = [R(XL, 0), R(XL, tS), R(XS, tS), R(XS, tR), R(-XS, tR), R(-XS, tS), R(-XL, tS), R(-XL, 0)]
    ramp = [R(0.78, 0.03), R(0.78, 1.33), R(-0.78, 1.33), R(-0.78, 0.03)]
    poly(g, [outer, ramp], tuple(RN))
    with g.lvl(1):
        for s in (1, -1):
            X = s * XS
            weld(g, [(X, ROOF, zr1 + 0.01), (X, ROOF, ZG - 0.01)], 0.007)
            weld(g, [(X, ROOF - 0.01, ZG + 0.01), (X, 1.79, zglac(1.79))], 0.007)
            weld(g, [(X, 0.96, zglac(0.96)), (X, SPON + 0.01, ZN - 0.01)], 0.007)
            weld(g, [R(X, tS + 0.01), R(X, tR - 0.01)], 0.007)
            weld(g, [(s * XL, BELLY + 0.01, ZLF + 0.005), (s * XL, SPON - 0.005, ZN - 0.005)], 0.006)
            weld(g, [R(s * XL, 0.01), R(s * XL, tS - 0.01)], 0.006)
        weld(g, [(XS - 0.01, ROOF, ZG), (-XS + 0.01, ROOF, ZG)], 0.007)
        weld(g, [(XS - 0.01, SPON, ZN), (-XS + 0.01, SPON, ZN)], 0.008)
        weld(g, [R(XS - 0.01, tR), R(-XS + 0.01, tR)], 0.007)
        weld(g, [(XL - 0.01, BELLY, ZLF), (-XL + 0.01, BELLY, ZLF)], 0.006)


def pods(g):
    """Yan yüzdürme kutuları: altı köşeli kesit, arkası dik, önü ön levhayla aynı eğimde; dış yüzde iki levhanın birleşme
    oluğu (z = 0,10); üst ve alt pahda bağlantı cıvataları."""
    ZS0, ZS1 = 0.094, 0.106
    for s in (1, -1):
        P = [(s * x, y) for (x, y) in POD]
        poly(g, [[(x, y, ZPR) for (x, y) in P]], (0, 0, -1))
        poly(g, [[(x, y, zglac(y)) for (x, y) in P]], GN)
        cx, cy = s * 1.35, 1.375
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            out = ((a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy, 0)
            if i == 2:
                X = a[0]
                poly(g, [[(X, a[1], ZPR), (X, b[1], ZPR), (X, b[1], ZS0), (X, a[1], ZS0)]], (s, 0, 0))
                poly(g, [[(X, a[1], ZS1), (X, b[1], ZS1), (X, b[1], zglac(b[1])), (X, a[1], zglac(a[1]))]], (s, 0, 0))
                Xi = X - s * 0.006
                poly(g, [[(Xi, a[1], ZS0), (Xi, b[1], ZS0), (Xi, b[1], ZS1), (Xi, a[1], ZS1)]], (s, 0, 0))
                poly(g, [[(Xi, a[1], ZS0), (X, a[1], ZS0), (X, b[1], ZS0), (Xi, b[1], ZS0)]], (0, 0, 1))
                poly(g, [[(Xi, a[1], ZS1), (X, a[1], ZS1), (X, b[1], ZS1), (Xi, b[1], ZS1)]], (0, 0, -1))
                for yy, sy in ((a[1], 1), (b[1], -1)):
                    poly(g, [[(Xi, yy, ZS0), (X, yy, ZS0), (X, yy, ZS1), (Xi, yy, ZS1)]], (0, sy, 0))
                continue
            poly(g, [[(a[0], a[1], ZPR), (b[0], b[1], ZPR), (b[0], b[1], zglac(b[1])), (a[0], a[1], zglac(a[1]))]], out)
        with g.lvl(2):
            # birleşme oluğunda cıvata yok (XM163 fotoğrafı WE65009: yıldızın ortasından yalnız ince çizgi geçer)
            # pah boyunca yuvarlak başlı cıvatalar (UV: altıgen başın beş adası yerine tek kubbe)
            rv_line(g, (s * 1.4135, 1.7665, -1.48), (s * 1.4135, 1.7665, 1.74), 18, (s * 0.7, 0.7, 0), 0.0115, col=None)
            rv_line(g, (s * 1.4135, 0.9835, -1.48), (s * 1.4135, 0.9835, 2.50), 20, (s * 0.7, -0.7, 0), 0.0115, col=None)


def shrouds(g):
    """Palet örtüsü (sol yan; aynası sağ): bağlantı flanşı, cıvatalı lastik örtü, ön ve arka saç çamurluklar, arkada
    basamaklı çamurluk kutusu."""
    box(Drop(g, (0, 1, 0), (1, 0, 0)), (1.285, 0.9375, 0.525), (0.03, 0.065, 4.15))
    box(Drop(g, (1, 0, 0)), (1.285, 0.9375, -1.625), (0.03, 0.065, 0.15))
    x0, x1, y0, y1, z0, z1 = 1.300, 1.312, 0.585, 0.970, -1.70, 2.38
    side_plate(g, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x0, x1, col=RUB_C, cls=RUBBER)
    with g.lvl(2):
        nut_line(g, (x1, 0.938, z0 + 0.12), (x1, 0.938, z1 - 0.12), 20, (1, 0, 0), 0.022, col=None)
    # ön çamurluk (saç): tahrik dişlisinin üst önünü örter, alt ön köşesi geniş yuvarlak
    cz, cy, r = 2.48, 0.71, 0.30
    arc = [(cz + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (-70, -50, -30, -10, 0)]
    front = [(2.38, 0.905), (2.38, 0.585), (2.50, 0.44), (2.56, 0.415)] + arc + [(2.78, 0.86), (2.75, 0.905)]
    side_plate(g, front, 1.300, 1.312)
    rear = [(-1.70, 0.97), (-2.00, 0.97), (-2.00, 0.70), (-1.985, 0.623), (-1.941, 0.559), (-1.871, 0.515), (-1.80, 0.50),
            (-1.75, 0.53), (-1.70, 0.585)]
    side_plate(g, rear, 1.300, 1.312)
    with g.lvl(1):
        for zz in (2.38, -1.70):
            raised(g, (1.315, 0.775, zz), (0.006, 0.38, 0.05), down=(-1, 0, 0))
    with g.lvl(2):
        for zz in (2.38, -1.70):
            nut_line(g, (1.318, 0.62, zz), (1.318, 0.93, zz), 4, (1, 0, 0), 0.02, col=None)
        nut_line(g, (1.312, 0.88, 2.46), (1.312, 0.88, 2.70), 3, (1, 0, 0), 0.02, col=None)
        nut_line(g, (1.312, 0.94, -1.80), (1.312, 0.94, -1.95), 2, (1, 0, 0), 0.02, col=None)
    # arka çamurluk kutusu: üst levha (iki yüz), iç kenar, arka levha (basamak deliği)
    ztop = zrear(0.97)
    poly(g, [[(0.90, 0.97, -2.00), (1.300, 0.97, -2.00), (1.300, 0.97, ztop), (0.90, 0.97, ztop)]], (0, 1, 0))
    poly(g, [[(0.90, 0.958, -2.00), (1.300, 0.958, -2.00), (1.300, 0.958, ztop + 0.002), (0.90, 0.958, ztop + 0.002)]], (0, -1, 0))
    poly(g, [[(0.90, 0.958, -2.00), (0.90, 0.97, -2.00), (0.90, 0.97, ztop), (0.90, 0.958, ztop + 0.002)]], (-1, 0, 0))
    steps = [[(0.98, 0.80), (1.22, 0.80), (1.22, 0.86), (0.98, 0.86)]]
    plate2s(g, [(0.90, 0.70), (1.312, 0.70), (1.312, 0.97), (0.90, 0.97)], steps, 0.012, Tr(0, 0, -2.006), None, PAINT)
    with g.lvl(1):
        raised(g, (1.10, 0.866, -2.016), (0.24, 0.012, 0.008), down=(0, 0, 1))
    with g.lvl(2):
        nut_line(g, (0.93, 0.95, -2.012), (1.28, 0.95, -2.012), 4, (0, 0, -1), 0.02, col=None)


def running(g):
    H.running_gear(g, GEAR)
    with g.at(Sc(-1, 1, 1)):
        H.running_gear(g, GEAR)


# ================================================================ ön
def trim_vane(g):
    """Denge kanadı kutusu: dış yüz (oyuklu), yatay üst, ön levhaya dik alt yüz, yanlar; altta üç menteşe, üstte kilit
    kulakları ve cıvatalar."""
    XT = 0.86
    yt, zb = TV_TOP, G(1.26)[2]
    # oyuklar (REFORGER '85 fotoğrafı ve kullanıcı görseli): solda büyük açma kolu yuvası, iki yanda küçük tutamak yuvaları
    pockets = [(0.385, 0.535, 0.47, 0.80, 0.10), (-0.63, -0.55, 0.38, 0.54, 0.05), (0.55, 0.63, 0.38, 0.54, 0.05)]
    holes = [[G(s0, x0, 0.18), G(s0, x1, 0.18), G(s1, x1, 0.18), G(s1, x0, 0.18)] for (x0, x1, s0, s1, d) in pockets]
    poly(g, [[G(0.06, XT, 0.18), G(1.08, XT, 0.18), G(1.08, -XT, 0.18), G(0.06, -XT, 0.18)]] + holes, GN)
    ztf = G(1.08, 0, 0.18)[2]
    poly(g, [[(XT, yt, zb), (XT, yt, ztf), (-XT, yt, ztf), (-XT, yt, zb)]], (0, 1, 0))
    poly(g, [[G(0.06, XT, 0), G(0.06, XT, 0.18), G(0.06, -XT, 0.18), G(0.06, -XT, 0)]], (0, -SQ, SQ))
    for s in (1, -1):
        poly(g, [[G(0.06, s * XT, 0), G(0.06, s * XT, 0.18), G(1.08, s * XT, 0.18), (s * XT, yt, zb)]], (s, 0, 0))
    for (x0, x1, s0, s1, d) in pockets:
        o = 0.18 - d
        poly(g, [[G(s0, x0, o), G(s0, x1, o), G(s1, x1, o), G(s1, x0, o)]], GN)
        poly(g, [[G(s0, x0, o), G(s0, x1, o), G(s0, x1, 0.18), G(s0, x0, 0.18)]], (0, SQ, -SQ))
        poly(g, [[G(s1, x0, o), G(s1, x1, o), G(s1, x1, 0.18), G(s1, x0, 0.18)]], (0, -SQ, SQ))
        poly(g, [[G(s0, x0, o), G(s1, x0, o), G(s1, x0, 0.18), G(s0, x0, 0.18)]], (1, 0, 0))
        poly(g, [[G(s0, x1, o), G(s1, x1, o), G(s1, x1, 0.18), G(s0, x1, 0.18)]], (-1, 0, 0))
    with g.lvl(1):
        # açma düzeneği (TM 'release mechanism'): yuvanın dibinde kapaklı dil ve T tutamak
        with g.at(GF):
            raised(g, (0.46, 0.62, 0.092), (0.07, 0.24, 0.024), down=(0, 0, -1))
            box(g, (0.46, 0.735, 0.115), (0.11, 0.024, 0.022), STEEL_C, STEEL, bev=0.004)
            # kanadın kıvrım çizgisi (levha iki yüzlü; çizgi büyük yuvada kesilir)
            for (xa, xb) in ((-0.85, 0.375), (0.545, 0.85)):
                raised(g, ((xa + xb) / 2, 0.63, 0.183), (xb - xa, 0.014, 0.006), down=(0, 0, -1))
        for xh in (-0.58, 0.0, 0.58):
            hinge(g, G(0.03, xh, 0.035), 'x', 0.025, 0.20, knuckles=3)
            with g.at(GF):
                raised(g, (xh, 0.025, 0.006), (0.20, 0.045, 0.012), down=(0, 0, -1))
                raised(g, (xh, 0.054, 0.06), (0.20, 0.012, 0.07), down=(0, 1, 0))
        for xh in (-0.62, 0.62):
            box(Drop(g, (0, -1, 0)), (xh, yt + 0.02, zb + 0.06), (0.06, 0.04, 0.08))
        box(Drop(g, (0, -1, 0)), (-0.76, yt + 0.0125, zb + 0.13), (0.06, 0.025, 0.08))
        cyl(g, (-0.76, yt + 0.0125, zb + 0.13), 0.008, 0.08, 'x', STEEL_C, STEEL, n=6)
    with g.lvl(2):
        nut_line(g, (0.80, yt, zb + 0.15), (-0.80, yt, zb + 0.15), 12, (0, 1, 0), 0.022, col=None)
        nut_line(g, G(1.02, 0.80, 0.18), G(1.02, -0.80, 0.18), 12, GN, 0.020, col=None)
        with g.at(GF):
            for xh in (-0.58, 0.0, 0.58):
                for dx in (-0.07, 0.07):
                    nut(g, (xh + dx, 0.048, 0.085), (0, -1, 0), 0.018, col=None)


def travel_lock(g):
    """Topun yürüyüş kilidi (TM fotoğrafı WE65003): denge kanadının üstünde iki levhalı dikme (hafifletme delikli), tepede
    ağız kelepçesini alan yarım halka yatak; dipte taban levhası, menteşe kulakları ve pimi. Top 0°'da kelepçesiyle üstünde
    durur (önde küçük bir ölü bölge)."""
    yb, zc = TV_TOP, 1.965
    # yandan yamuk dikme (dipte geniş, önü eğik), büyük ve küçük hafifletme deliği
    outl = [(1.905, yb), (2.135, yb), (2.02, 2.29), (1.92, 2.29)]
    holes = [circle(2.005, yb + 0.16, 0.055, 16), circle(1.982, yb + 0.40, 0.030, 12)]
    for sx in (-1, 1):
        plate(g, outl, holes, sx * 0.035 - 0.006, sx * 0.035 + 0.006, 'zy')
    box(DropL(g, (0, -1, 0)), (0, yb + 0.008, 2.02), (0.16, 0.016, 0.23))
    lathe(g, (0, PITCH[1], zc), 'z', [(0.112, -0.035), (0.132, -0.035), (0.132, 0.035), (0.112, 0.035)], n=10, closed=True,
          a0=math.radians(205), a1=math.radians(335))
    with g.lvl(1):
        for sx in (-1, 1):
            box(DropL(g, (0, -1, 0)), (sx * 0.047, yb + 0.041, 2.08), (0.012, 0.05, 0.05))
        cyl(g, (0, yb + 0.045, 2.08), 0.012, 0.13, 'x', STEEL_C, STEEL, n=8)
        cyl(g, (0, 2.30, zc), 0.010, 0.10, 'x', STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for dz in (-0.09, 0.09):
            for dx in (-0.06, 0.06):
                nut(g, (dx, yb + 0.016, 2.02 + dz), (0, 1, 0), 0.016, col=None)
        pin_chain(g, (0.05, 2.30, zc), (1, 0, 0), L=0.05, r=0.007, chain=0.10)


def headlights(g):
    """Far grupları (üst ön köşeler): ön levhaya oturan gövde, iki lamba (iç yanda karartma lambası, siperli), tel koruyucu.
    Sağ grubun içinde yuvarlak korna."""
    glac_back = lambda n, c: n.dot(Vector(GN)) < -0.95
    for s in (1, -1):
        X = s * 1.11
        prof = [(zglac(1.62) - 0.003, 1.62), (2.035, 1.62), (2.035, 1.80), (zglac(1.80) - 0.003, 1.80)]
        prism(DropIf(g, glac_back), prof, X - 0.125, X + 0.125, 'zy')
        for k, dx in enumerate((-0.062, 0.062)):
            big = (k == 0) == (s > 0)
            r = 0.056 if big else 0.044
            cx = X + s * dx
            cyl(g, (cx, 1.712, 2.065), r + 0.012, 0.06, 'z', n=18)
            cyl(g, (cx, 1.712, 2.097), r, 0.006, 'z', LENS_C if big else DARK_LENS, GLASS, n=18)
            if not big:
                with g.lvl(1):
                    lathe(g, (cx, 1.712, 2.10), 'z', [(r + 0.010, -0.012), (r + 0.016, -0.012), (r + 0.016, 0.03), (r + 0.010, 0.03)],
                          n=12, closed=True, a0=0.0, a1=math.pi)
        with g.lvl(1):
            for sx in (-1, 1):
                xa = X + sx * 0.145
                pts = [(xa, 1.60, zglac(1.60) - 0.012), (xa, 1.60, 2.13), (xa, 1.785, 2.13), (xa, 1.838, 2.05),
                       (xa, 1.815, zglac(1.815) - 0.006)]
                tube(g, rounded(pts, 0.04), 0.011, None, PAINT, n=8)
            tube(g, [(X - 0.145, 1.785, 2.13), (X + 0.145, 1.785, 2.13)], 0.010, None, PAINT, n=8)
            tube(g, [(X - 0.145, 1.838, 2.05), (X + 0.145, 1.838, 2.05)], 0.010, None, PAINT, n=8)
        with g.lvl(2):
            for dy in (1.645, 1.775):
                for dx in (-0.10, 0.10):
                    nut(g, (X + dx, dy, 2.035), (0, 0, 1), 0.018, col=None)
    hx, hy = -0.89, 1.755
    hz = zglac(hy) + 0.03
    cyl(g, (hx, hy, hz + 0.025), 0.05, 0.05, 'z', BLACK_C, BLACK, n=16)
    with g.lvl(1):
        torus(g, (hx, hy, hz + 0.05), 'z', 0.044, 0.006, BLACK_C, BLACK, n=16, m=5)
        cyl(g, (hx, hy, hz + 0.051), 0.036, 0.004, 'z', 0x1A1B1C, BLACK, n=16)
        box(DropIf(g, glac_back), (hx, hy - 0.035, hz - 0.01), (0.03, 0.03, 0.08))


def front_misc(g):
    """Sol alt köşede yedek palet pabuçları; alt ön levhada çekme gözleri ve asılı U kilitler; sintine çıkışı; yangın
    söndürücü çekme kolu; denge kanadı kumanda kolu."""
    with g.at(GF), g.lvl(1):
        for s0 in (0.17, 0.36):
            box(g, (1.08, s0 + 0.075, 0.022), (0.30, 0.15, 0.04), H.TRACK_COL, STEEL)
            box(g, (1.08, s0 + 0.075, 0.048), (0.24, 0.11, 0.012), H.PAD_COL, RUBBER)
            for sx in (-1, 1):
                cyl(g, (1.08 + sx * 0.155, s0 + 0.075, 0.022), 0.016, 0.012, 'x', H.TRACK_COL, STEEL, n=6)
        raised(g, (1.08, 0.34, 0.060), (0.05, 0.44, 0.012), down=(0, 0, -1))
        for ss in (0.12, 0.56):
            box(DropL(g, (0, 0, -1)), (1.08, ss, 0.033), (0.06, 0.03, 0.066))
    with g.at(GF), g.lvl(2):
        for ss in (0.12, 0.56):
            nut(g, (1.08, ss, 0.066), (0, 0, 1), 0.024, col=None)
    # çekme gözleri: alt ön levhaya dik kulak (delik x boyunca), delikten geçen pimli U kilit aşağı sarkar
    nrm = Vector((0, -0.5, 0.866))
    lug = [(0.0, -0.06), (0.0, 0.06), (0.07, 0.06)] + [(0.07 + 0.06 * math.sin(math.radians(a)), 0.06 * math.cos(math.radians(a)))
                                                       for a in range(15, 180, 15)] + [(0.07, -0.06)]
    for xs in (-0.58, 0.58):
        c = Vector((xs, 0.62, zlow(0.62)))
        M = Tr(*c) @ frame_of(Vector((1, 0, 0)), Vector((0, 0.866, 0.5)), nrm, (0, 0, 0))
        with g.at(M):
            plate(DropL(g, (0, 0, -1)), lug, [circle(0.07, 0.0, 0.022, 10)], -0.022, 0.022, 'zy')
            with g.lvl(1):
                cyl(g, (0, 0.0, 0.07), 0.012, 0.11, 'x', BRIGHT_C, BRIGHT, n=8)
                for sx in (-1, 1):
                    cyl(g, (sx * 0.056, 0.0, 0.07), 0.018, 0.012, 'x', STEEL_C, STEEL, n=8)
                tube(g, rounded([(0.038, 0.0, 0.07), (0.038, -0.11, 0.135), (-0.038, -0.11, 0.135), (-0.038, 0.0, 0.07)], 0.035), 0.012,
                     STEEL_C, STEEL, n=8, caps=True)
    with g.lvl(1):
        with g.at(Tr(*G(0.98, 0.95, 0.0)) @ frame(GN)):
            cyl(g, (0, 0, 0.025), 0.035, 0.05, 'z', n=12)
            cyl(g, (0, 0, 0.051), 0.024, 0.004, 'z', BLACK_C, BLACK, n=12)
        with g.at(Tr(*G(0.86, 0.96, 0.0)) @ frame(GN)):
            box(DropL(g, (0, 0, -1)), (0, 0, 0.012), (0.08, 0.05, 0.024))
            cylp(g, (0, 0, 0.024), (0, 0, 0.06), 0.006, STEEL_C, STEEL, n=6)
            cylp(g, (-0.035, 0, 0.062), (0.035, 0, 0.062), 0.008, RED_C, PAINT, n=8)
        with g.at(Tr(*G(0.95, -1.06, 0.0)) @ frame(GN)):
            box(DropL(g, (0, 0, -1)), (0, 0, 0.015), (0.10, 0.10, 0.03))
            lever(g, (0, 0, 0.03), (0, 0.10, 0.07), 0.012, knob=0.02)


# ================================================================ tavan
def ring_housing(g):
    prof = [(0.785, ROOF), (0.785, 1.846), (0.745, 1.856), (0.745, 1.91), (0.725, 1.93), (0.62, 1.93), (0.62, 1.80)]
    lathe_sec(g, (0, 0, 0), 'y', prof, 48)
    with g.lvl(2):
        nut_ring(g, (0, 1.846, 0), (0, 1, 0), 0.765, 36, 0.022, col=None)


def grille(g, x0, x1, z0, z1, bars=2):
    """Tavandaki ızgara (M113: kalın tel kafes): delikte kafes yüzü (delikli desen), kısa iç duvarlar, tavana oturan çerçeve,
    enine taşıyıcı lamalar ve çerçeve cıvataları."""
    yb = ROOF - 0.004
    poly(g, [rect_xz(x0, x1, z0, z1, yb)], (0, 1, 0), pat=P_PERF)
    poly(g, [[(x0, yb, z0), (x1, yb, z0), (x1, ROOF, z0), (x0, ROOF, z0)]], (0, 0, 1))
    poly(g, [[(x0, yb, z1), (x1, yb, z1), (x1, ROOF, z1), (x0, ROOF, z1)]], (0, 0, -1))
    poly(g, [[(x0, yb, z0), (x0, yb, z1), (x0, ROOF, z1), (x0, ROOF, z0)]], (1, 0, 0))
    poly(g, [[(x1, yb, z0), (x1, yb, z1), (x1, ROOF, z1), (x1, ROOF, z0)]], (-1, 0, 0))
    with g.lvl(1):
        for (cx, cz, sx, sz) in (((x0 + x1) / 2, z0 - 0.02, x1 - x0 + 0.08, 0.04), ((x0 + x1) / 2, z1 + 0.02, x1 - x0 + 0.08, 0.04),
                                 (x0 - 0.02, (z0 + z1) / 2, 0.04, z1 - z0), (x1 + 0.02, (z0 + z1) / 2, 0.04, z1 - z0)):
            raised(g, (cx, ROOF + 0.006, cz), (sx, 0.012, sz))
        for k in range(bars):
            zz = z0 + (z1 - z0) * (k + 1) / (bars + 1)
            raised(g, ((x0 + x1) / 2, yb + 0.008, zz), (x1 - x0, 0.016, 0.03))
    with g.lvl(2):
        for xx in (x0 - 0.02, x1 + 0.02):
            nut_line(g, (xx, ROOF + 0.012, z0 + 0.04), (xx, ROOF + 0.012, z1 - 0.04), 5, (0, 1, 0), 0.02, col=None)


def hatch(g, cx, cz, rc, rcov, periscopes=(), m19=None):
    """Yuvarlak kapak: tavana kaynaklı bilezik, hafif kubbeli kapak, arkada menteşe, önde tutamak; bilezik önünde periskop
    başları."""
    lathe_sec(g, (cx, 0, cz), 'y', [(rc, ROOF), (rc, ROOF + 0.045), (rc - 0.015, ROOF + 0.058), (rcov - 0.004, ROOF + 0.058)], 32)
    yb = ROOF + 0.058
    lathe_sec(g, (cx, 0, cz), 'y', [(rcov, yb - 0.004), (rcov, yb + 0.022), (rcov - 0.03, yb + 0.034), (0.10, yb + 0.042),
                                    (0.0, yb + 0.044)], 32)
    with g.lvl(1):
        hinge(g, (cx, yb + 0.02, cz - rcov - 0.02), (-1, 0, 0), 0.028, 0.26, knuckles=3)
        for sd in (-0.08, 0.08):
            box(g, (cx + sd, yb + 0.036, cz - rcov + 0.06), (0.05, 0.012, 0.16))
        a, b = cx, cz + rcov - 0.10
        tube(g, rounded([(a + 0.07, yb + 0.034, b), (a + 0.07, yb + 0.09, b), (a - 0.07, yb + 0.09, b), (a - 0.07, yb + 0.034, b)], 0.025),
             0.010, None, PAINT, n=8)
        for ang in periscopes:
            peri(g, cx, cz, rc + 0.06, ang)
        if m19 is not None:
            peri(g, cx, cz, rc + 0.06, m19, tall=True)
    with g.lvl(2):
        nut_ring(g, (cx, ROOF + 0.058, cz), (0, 1, 0), rc - 0.008, 12, 0.018, col=None)


def peri(g, cx, cz, r, ang, tall=False):
    """M17 periskop başı: tavana oturan kutu, dışa eğik cam, üstte yağmur siperi (M19 yeri biraz yüksek)."""
    a = math.radians(ang)
    c = (cx + math.sin(a) * r, ROOF, cz + math.cos(a) * r)
    h = 0.085 if tall else 0.065
    w = 0.08
    with g.at(Tr(*c) @ Ry(a)):
        prism(DropL(g, (0, -1, 0)), [(-0.045, 0.0), (0.045, 0.0), (0.035, h), (-0.045, h)], -w, w, 'zy')
        L = math.hypot(0.01, h)
        nz_, ny_ = h / L, 0.01 / L

        def q(yy):
            return 0.045 - 0.01 * yy / h + 0.0012

        poly(g, [[(-w + 0.012, 0.010, q(0.010)), (w - 0.012, 0.010, q(0.010)), (w - 0.012, h - 0.010, q(h - 0.010)),
                  (-w + 0.012, h - 0.010, q(h - 0.010))]], (0, ny_, nz_), GLASS_C, GLASS)
        box(g, (0, h + 0.004, -0.005), (2 * w + 0.012, 0.008, 0.11))


def roof_misc(g):
    """Egzoz dirseği (ızgaradan çıkar, sağa ve geriye döner), yakıt dolum kapağı, kaldırma gözleri, alet takımı."""
    ex, ez = EXH
    yb = ROOF - 0.004
    box(g, (ex, (yb + ROOF + 0.012) / 2, ez), (0.17, ROOF + 0.012 - yb, 0.17), EXH_C, STEEL)
    # egzoz başlığı (M113 fotoğrafı): kısa dik dökme boru, ağzı eğik kesik, geriye ve dışa (sağa) bakar
    scarf_tube(g, (ex, ez), 0.066, 0.006, ROOF + 0.03, 0.09, 0.22, (0.35, 1.0), EXH_C, STEEL, n=24)
    with g.lvl(1):
        lathe_sec(g, (ex, 0, ez), 'y', [(0.072, ROOF + 0.012), (0.072, ROOF + 0.03), (0.055, ROOF + 0.034)], 20, col=EXH_C, cls=STEEL)
    with g.lvl(2):
        for dx in (-0.065, 0.065):
            for dz in (-0.065, 0.065):
                nut(g, (ex + dx, ROOF + 0.012, ez + dz), (0, 1, 0), 0.018, col=EXH_C, cls=STEEL)
    # yakıt dolum kapağı (M113A1: sol arka): bilezik, menteşeli kapak, mandal, zincirli pim
    fx, fz = FILL
    lathe_sec(g, (fx, 0, fz), 'y', [(0.075, ROOF), (0.075, ROOF + 0.02), (0.06, ROOF + 0.03), (0.0, ROOF + 0.032)], 16)
    with g.lvl(1):
        hinge(g, (fx - 0.085, ROOF + 0.02, fz), 'z', 0.012, 0.06, knuckles=2)
        box(g, (fx + 0.07, ROOF + 0.032, fz), (0.03, 0.016, 0.03), STEEL_C, STEEL)
    with g.lvl(2):
        pin_chain(g, (fx + 0.07, ROOF + 0.04, fz), (0, 1, 0), L=0.03, r=0.006, chain=0.08)
    g.oil.append(((fx, ROOF, fz), 0.22))
    for (lx, lz) in ((1.16, -1.46), (-1.16, -1.46), (1.16, 1.70), (-1.16, 1.70)):
        box(Drop(g, (0, -1, 0)), (lx, ROOF + 0.012, lz), (0.09, 0.024, 0.06))
        with g.lvl(1):
            torus(g, (lx, ROOF + 0.034, lz), 'z', 0.035, 0.011, None, PAINT, n=12, m=6, a0=0.0, a1=math.pi)
    tools(g)


def tools(g):
    """Sol arka tavanda kazma, balta, levye ve kürek (sapları ahşap, demirleri boyalı), kulaklı tutucular ve kayışlar."""
    Y = ROOF
    with g.lvl(1):
        # kazma: sap arkada, demir önde (iki yana uzanan uçlar)
        x = 0.74
        cylp(g, (x, Y + 0.025, -1.54), (x, Y + 0.025, -0.88), 0.017, WOOD_C, WOOD, n=8, r2=0.021)
        tube(g, [(x - 0.17, Y + 0.022, -0.83), (x - 0.06, Y + 0.036, -0.855), (x + 0.06, Y + 0.036, -0.855), (x + 0.17, Y + 0.022, -0.83)],
             0.015, None, PAINT, n=6, r1=0.006)
        cyl(g, (x, Y + 0.036, -0.855), 0.03, 0.06, 'y', None, PAINT, n=8)
        # balta: sap arkada, baş önde (ağzı içe)
        x = 0.54
        cylp(g, (x, Y + 0.02, -1.52), (x, Y + 0.02, -0.96), 0.015, WOOD_C, WOOD, n=8)
        prism(g, [(x - 0.02, -0.97), (x + 0.03, -0.97), (x + 0.03, -0.88), (x - 0.02, -0.88), (x - 0.11, -0.86), (x - 0.12, -0.99)],
              Y + 0.011, Y + 0.029, 'xz', None, PAINT)
        # levye
        x = 0.34
        tube(g, [(x, Y + 0.018, -1.54), (x, Y + 0.018, -0.92), (x + 0.02, Y + 0.018, -0.86)], 0.014, STEEL_C, STEEL, n=6)
        # kürek: ağız arkada, sap ve D tutamak önde
        x = 0.16
        box(g, (x, Y + 0.016, -1.41), (0.22, 0.010, 0.26), None, PAINT)
        lathe_sec(g, (x, Y + 0.026, -1.28), 'z', [(0.0, 0.0), (0.024, 0.0), (0.02, 0.06), (0.0, 0.07)], 8)
        cylp(g, (x, Y + 0.026, -1.22), (x, Y + 0.026, -0.90), 0.016, WOOD_C, WOOD, n=8)
        tube(g, rounded([(x, Y + 0.026, -0.90), (x - 0.06, Y + 0.026, -0.86), (x - 0.06, Y + 0.026, -0.80), (x + 0.06, Y + 0.026, -0.80),
                         (x + 0.06, Y + 0.026, -0.86), (x, Y + 0.026, -0.90)], 0.02), 0.011, WOOD_C, WOOD, n=6)
        box(g, (x, Y + 0.023, -1.40), (0.24, 0.004, 0.03), WEB_C, CANVAS)
        for zz in (-1.36, -1.00):
            for xx in (0.16, 0.34, 0.54, 0.74):
                box(Drop(g, (0, -1, 0)), (xx, Y + 0.007, zz), (0.05, 0.014, 0.035))
                if not (xx == 0.16 and zz == -1.36):
                    torus(g, (xx, Y + 0.022, zz), 'z', 0.026, 0.006, WEB_C, CANVAS, n=10, m=4, a0=0.0, a1=math.pi)


def stowage(g):
    """Sağ kenarda bağlı yatak rulosu ve iki çanta (kanvas, kayışlı)."""
    rng = random.Random(163)
    x, y, r = -1.10, ROOF + 0.122, 0.122
    prof = [(0.0, -0.80), (0.06, -0.795), (0.105, -0.78), (r, -0.75), (r, 0.25), (0.105, 0.28), (0.06, 0.295), (0.0, 0.30)]
    lathe_sec(g, (x, y, 0), 'z', prof, 28, col=OLIVE_C, cls=CANVAS, pat=P_WEAVE)
    with g.lvl(1):
        for zz in (-0.55, -0.15, 0.15):
            torus(g, (x, y, zz), 'z', r + 0.003, 0.008, WEB_C, CANVAS, n=28, m=4)
            box(g, (x + 0.02, y + r + 0.006, zz + 0.04), (0.04, 0.012, 0.05), STEEL_C, STEEL)
    for (z0, z1, rr, col) in ((-1.58, -1.22, 0.14, OLIVE_C), (-1.20, -0.84, 0.135, 0x625F42)):
        zc, L = (z0 + z1) / 2, (z1 - z0) / 2
        prof = [(0.0, -L), (rr * 0.6, -L + 0.01), (rr * 0.92, -L + 0.05), (rr, -L + 0.10), (rr, L - 0.10), (rr * 0.92, L - 0.05),
                (rr * 0.6, L - 0.01), (0.0, L)]
        M = Tr(-1.08, ROOF + rr * 0.86, zc) @ Sc(1.0, 0.86, 1.0) @ Rz(rng.uniform(-0.3, 0.3))
        with g.at(M):
            lathe_sec(g, (0, 0, 0), 'z', prof, 24, col=col, cls=CANVAS, pat=P_WEAVE)
            with g.lvl(1):
                torus(g, (0, 0, 0), 'z', rr + 0.003, 0.008, WEB_C, CANVAS, n=24, m=4)
    with g.lvl(1):
        for zz in (-1.40, -1.02, -0.55, 0.15):
            box(Drop(g, (0, -1, 0)), (-0.92, ROOF + 0.006, zz), (0.04, 0.012, 0.04), STEEL_C, STEEL)


# ================================================================ arka
def rear(g):
    """Rampa, kapı (dış kenarında menteşeli), çekme halatı, çeki kancası, priz, bidonlar, stop lambaları, arka çekme gözleri."""
    with g.at(RF):
        plate(g, [(-0.78, 0.03), (0.78, 0.03), (0.78, 1.33), (-0.78, 1.33)], [], -0.02, 0.035, 'xy')
        prism(DropL(g, (0, 0, -1)), [(-0.62, 0.22), (-0.04, 0.22), (-0.04, 1.20), (-0.62, 1.20)], 0.035, 0.058, 'xy')
        with g.lvl(1):
            for u in (-0.52, 0.52):
                hinge(g, (u, 0.02, 0.03), 'x', 0.04, 0.24, knuckles=3)
            for t in (0.36, 1.06):
                raised(g, (-0.53, t, 0.064), (0.18, 0.06, 0.012), down=(0, 0, -1))
                hinge(g, (-0.635, t, 0.07), 'y', 0.02, 0.10, knuckles=2)
            box(DropL(g, (0, 0, -1)), (-0.10, 0.70, 0.064), (0.05, 0.12, 0.012))
            lever(g, (-0.10, 0.70, 0.075), (-0.17, 0.66, 0.095), 0.011, knob=0.018)
            for u in (-0.70, 0.70):
                box(DropL(g, (0, 0, -1)), (u, 1.24, 0.05), (0.05, 0.05, 0.03))
            # çekme halatı (sağ yarı): düz sargı, kelepçeler, uç gözü
            for k in range(4):
                torus(g, (0.40, 0.74, 0.047), 'z', 0.22 - k * 0.026, 0.012, STEEL_C, STEEL, n=28, m=6)
            for t in (0.48, 1.0):
                box(DropL(g, (0, 0, -1)), (0.40, t, 0.05), (0.06, 0.04, 0.03))
            torus(g, (0.62, 0.52, 0.06), 'y', 0.045, 0.012, STEEL_C, STEEL, n=12, m=5)
            # çeki kancası ve römork prizi
            box(DropL(g, (0, 0, -1)), (0.0, 0.17, 0.06), (0.16, 0.14, 0.05))
            torus(g, (0.0, 0.14, 0.11), 'x', 0.045, 0.016, STEEL_C, STEEL, n=14, m=6, a0=math.pi * 0.5, a1=math.pi * 2.0)
            cyl(g, (-0.22, 0.17, 0.07), 0.035, 0.07, 'z', n=12)
            cyl(g, (-0.22, 0.17, 0.106), 0.028, 0.004, 'z', BLACK_C, BLACK, n=12)
        with g.lvl(2):
            for t in (0.36, 1.06):
                nut_line(g, (-0.58, t, 0.070), (-0.46, t, 0.070), 3, (0, 0, 1), 0.018, col=None)
            nut_line(g, (-0.06, 0.135, 0.085), (0.06, 0.135, 0.085), 2, (0, 0, 1), 0.02, col=None)
    for s in (1, -1):
        can(g, s * 1.02, 0.60)
    for s in (1, -1):
        with g.at(rframe(s * 1.12, 1.27)):
            box(DropL(g, (0, 0, -1)), (0, 0, 0.03), (0.15, 0.10, 0.06))
            cyl(g, (-0.035, 0.0, 0.062), 0.024, 0.006, 'z', RED_C, GLASS, n=12)
            cyl(g, (0.035, 0.0, 0.062), 0.018, 0.006, 'z', 0x4A1612, GLASS, n=12)
            with g.lvl(1):
                for yy in (-0.05, 0.06):
                    tube(g, rounded([(-0.09, yy, 0.0), (-0.09, yy, 0.10), (0.09, yy, 0.10), (0.09, yy, 0.0)], 0.03), 0.009, None, PAINT, n=6)
    for s in (1, -1):
        with g.at(rframe(s * 0.82, 0.12)):
            box(DropL(g, (0, 0, -1)), (0, 0, 0.05), (0.045, 0.12, 0.10))
            with g.lvl(1):
                cyl(g, (0, 0.0, 0.07), 0.03, 0.05, 'x', STEEL_C, STEEL, n=12)


def can(g, x, t0):
    """ABD 5 galonluk bidon (0,47 × 0,345 × 0,165 m) arka levhada rafında: gövde, dış yüzde X kabartması, üç kulp, ağız;
    alt kucak, yan dikmeler, kayış ve toka."""
    M = rframe(x, t0)
    with g.at(M):
        box(g, (0, 0.255, 0.105), (0.345, 0.47, 0.165), CAN_C, PAINT, bev=0.012)
        with g.lvl(1):
            for dg in (1, -1):
                box(g, (0, 0.255, 0.1885), (0.30, 0.018, 0.004), CAN_C, PAINT, M=Rz(dg * math.atan2(0.40, 0.30)))
            for dx in (-0.09, 0.0, 0.09):
                box(g, (dx, 0.51, 0.105), (0.03, 0.04, 0.10), CAN_C, PAINT)
            cyl(g, (0.115, 0.50, 0.105), 0.025, 0.05, 'y', CAN_C, PAINT, n=10)
            box(DropL(g, (0, 0, -1)), (0, 0.012, 0.06), (0.39, 0.024, 0.12))
            for sx in (-1, 1):
                box(DropL(g, (0, 0, -1)), (sx * 0.19, 0.20, 0.03), (0.018, 0.38, 0.06))
            box(g, (0, 0.34, 0.1895), (0.35, 0.05, 0.006), WEB_C, CANVAS)
            box(g, (0.09, 0.34, 0.194), (0.04, 0.05, 0.008), STEEL_C, STEEL)
    g.oil.append((tuple(M @ Vector((0.115, 0.52, 0.105))), 0.09))


# ================================================================ kule (yaw)
WELL = (-0.36, 0.36, -0.46, -0.02)
SLOT = (-0.30, 0.30, -0.02, 0.55)
DECK = 2.18
TUB_R = 0.648
SHIELD_TOP = 2.52
# Kule kum saati biçiminde (Şili'deki M163'ün yakın fotoğrafları wc_11/wc_12, TM WE67418, WE65009): halka yuvasından güverteye
# daralan koni (gövde), güverteden yukarı dışa açılan huni (nişancı kalkanı; üst kenarı kıvrık).
TUB = [(0.722, 1.936), (0.700, 2.00), (TUB_R, DECK - 0.012), (TUB_R - 0.012, DECK)]
SHIELD = [(0.636, DECK), (0.640, 2.27), (0.660, 2.35), (0.700, 2.42), (0.745, 2.475), (0.768, SHIELD_TOP)]


def shield_r(y):
    """Kulenin dış yarıçapı y yüksekliğinde (gövde konisi ve kalkan hunisi)."""
    prof = TUB[:-1] + SHIELD
    if y <= prof[0][1]:
        return prof[0][0]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        if y0 <= y <= y1 and y1 > y0:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    return prof[-1][0]


NOTCH = (0.22, 2.08)    # kule önünde topun altındaki çentik: yarı genişlik, dip yüksekliği (+80°'de beşiğin arka altı buradan iner)


def _tub(g):
    """Kule gövdesi (halka yuvasından güverteye daralan koni); önde, topun altında çentik."""
    nx_, ny_ = NOTCH
    r_at = shield_r
    rows = sorted(set([y for (_, y) in TUB] + [ny_]))
    rad = {y: r_at(y) for y in rows}
    rad[DECK - 0.012] = TUB_R
    rad[DECK] = TUB_R - 0.012
    N = 48
    bm = bmesh.new()

    def P(r, y, a):
        return bm.verts.new((r * math.cos(a), y, -r * math.sin(a)))

    rings = []
    for y in rows:
        r = rad[y]
        if y <= ny_ + 1e-6:
            rings.append([P(r, y, 2 * math.pi * k / N) for k in range(N)] + [None])
        else:
            th = math.acos(nx_ / r)
            a0, a1 = -th, math.pi + th
            rings.append([P(r, y, a0 + (a1 - a0) * k / N) for k in range(N + 1)])
    for j in range(len(rows) - 1):
        A, Bq = rings[j], rings[j + 1]
        full = A[-1] is None and Bq[-1] is None
        if full:
            for k in range(N):
                bm.faces.new((A[k], A[(k + 1) % N], Bq[(k + 1) % N], Bq[k]))
        else:
            if A[-1] is None:      # çentiğin dip halkası: tam halkayı kesik halkaya bağla (aynı açılarda yeniden)
                r = rad[rows[j]]
                th = math.acos(nx_ / r)
                a0, a1 = -th, math.pi + th
                A = [P(r, rows[j], a0 + (a1 - a0) * k / N) for k in range(N + 1)]
            for k in range(N):
                bm.faces.new((A[k], A[k + 1], Bq[k + 1], Bq[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, 0.0, c.z))) < 0:
            f.normal_flip()
    g.put(bm)
    # çentiğin yanları ve dibi (yarığın önünden kule gövdesine)
    z1 = SLOT[3]
    for s_ in (1, -1):
        x = s_ * nx_
        loop = [(x, ny_, z1), (x, DECK, z1)]
        for y in (DECK, DECK - 0.012, ny_):
            r = rad.get(y, r_at(y))
            loop.append((x, y, math.sqrt(r * r - x * x)))
        poly(g, [loop], (-s_, 0, 0))
    r = rad[ny_]
    front = [(nx_ * (1 - 2 * k / 8), ny_, math.sqrt(r * r - (nx_ * (1 - 2 * k / 8)) ** 2)) for k in range(9)]
    poly(g, [[(nx_, ny_, z1)] + front + [(-nx_, ny_, z1)]], (0, 1, 0), pat=P_TREAD)


def turret(g):
    _tub(g)
    x0, x1, z0, z1 = SLOT
    wx0, wx1, wz0, wz1 = WELL
    nx_, ny_ = NOTCH
    R = TUB_R - 0.012
    th = math.acos(nx_ / R)
    # güverte: çember, önde çentiğe açılan yarık ve nişancı kuyusu (tek dış çizgi)
    a0, a1 = -th, math.pi + th
    outl = [(R * math.cos(a0 + (a1 - a0) * k / 48), DECK, -R * math.sin(a0 + (a1 - a0) * k / 48)) for k in range(49)]
    outl += [(-nx_, DECK, z1), (x0, DECK, z1), (x0, DECK, z0), (wx0, DECK, wz1), (wx0, DECK, wz0), (wx1, DECK, wz0),
             (wx1, DECK, wz1), (x1, DECK, z0), (x1, DECK, z1), (nx_, DECK, z1)]
    poly(g, [outl], (0, 1, 0), pat=P_TREAD)
    yf = 1.95
    poly(g, [rect_xz(x0, x1, z0, z1, yf)], (0, 1, 0))
    for (xa, xb) in ((x0, -nx_), (nx_, x1)):
        poly(g, [[(xa, yf, z1), (xb, yf, z1), (xb, DECK, z1), (xa, DECK, z1)]], (0, 0, -1))
    poly(g, [[(-nx_, yf, z1), (nx_, yf, z1), (nx_, ny_, z1), (-nx_, ny_, z1)]], (0, 0, -1))
    poly(g, [[(x0, yf, z0), (x0, yf, z1), (x0, DECK, z1), (x0, DECK, z0)]], (1, 0, 0))
    poly(g, [[(x1, yf, z0), (x1, yf, z1), (x1, DECK, z1), (x1, DECK, z0)]], (-1, 0, 0))
    yw = 1.60
    poly(g, [rect_xz(wx0, wx1, wz0, wz1, yw)], (0, 1, 0), 0x3A3B30, PAINT, pat=P_TREAD)
    poly(g, [[(wx0, yw, wz0), (wx1, yw, wz0), (wx1, DECK, wz0), (wx0, DECK, wz0)]], (0, 0, 1))
    poly(g, [[(wx0, yw, wz0), (wx0, yw, wz1), (wx0, DECK, wz1), (wx0, DECK, wz0)]], (1, 0, 0))
    poly(g, [[(wx1, yw, wz0), (wx1, yw, wz1), (wx1, DECK, wz1), (wx1, DECK, wz0)]], (-1, 0, 0))
    poly(g, [[(wx0, yw, wz1), (x0, yw, wz1), (x0, DECK, wz1), (wx0, DECK, wz1)]], (0, 0, -1))
    poly(g, [[(x1, yw, wz1), (wx1, yw, wz1), (wx1, DECK, wz1), (x1, DECK, wz1)]], (0, 0, -1))
    poly(g, [[(x0, yw, wz1), (x1, yw, wz1), (x1, yf, wz1), (x0, yf, wz1)]], (0, 0, -1))
    with g.lvl(2):
        # güverte kenarında halka cıvataları (yarığın ve kuyunun üstüne düşenler yok)
        for k in range(40):
            a = 0.04 + 2 * math.pi * k / 40
            px_, pz_ = (TUB_R - 0.035) * math.cos(a), (TUB_R - 0.035) * math.sin(a)
            if (x0 - 0.03 < px_ < x1 + 0.03 and pz_ > z0 - 0.03) or (wx0 - 0.03 < px_ < wx1 + 0.03 and wz0 - 0.03 < pz_ < wz1 + 0.03):
                continue
            nut(g, (px_, DECK, pz_), (0, 1, 0), 0.02, col=None)
    shield(g)
    side_box(g)
    cheeks(g)
    gun_shield(g)
    sight(g)
    controls(g)
    radar_mount(g)
    gunner(g)


def shield(g):
    """Nişancı kalkanı: kulenin solundan arkasından sağına kıvrık duvar (önü açık), üstü dışa kıvrılır; dış ve iç yüz ayrı
    adalar, üst kenar ve uçlar; tepede kıvrık çubuk, dipte köşe dolgusu ve cıvatalar, arkada iki telsiz anteni."""
    ph0, ph1 = math.radians(-15), math.radians(212)
    po = list(SHIELD)
    pi_ = [(r - 0.012, y) for (r, y) in SHIELD]
    n = 40

    def P(r, y, a):
        return (r * math.cos(a), y, -r * math.sin(a))

    def surf(prof, sgn):
        bm = bmesh.new()
        rows = [[bm.verts.new(P(r, y, ph0 + (ph1 - ph0) * k / n)) for k in range(n + 1)] for (r, y) in prof]
        for i in range(len(prof) - 1):
            for k in range(n):
                f = bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
                f.normal_update()
                c = f.calc_center_median()
                if (f.normal.x * c.x + f.normal.z * c.z) * sgn < 0:
                    f.normal_flip()
        g.put(bm)

    surf(po, 1)
    surf(pi_, -1)
    A = [P(po[-1][0], po[-1][1], ph0 + (ph1 - ph0) * k / n) for k in range(n + 1)]
    B = [P(pi_[-1][0], pi_[-1][1], ph0 + (ph1 - ph0) * k / n) for k in range(n + 1)]
    strip(g, A, B, (0, 1, 0))
    for a, sg in ((ph0, 1), (ph1, -1)):
        tang = Vector((math.sin(a), 0, math.cos(a))) * sg
        loop = [P(r, y, a) for (r, y) in po] + [P(r, y, a) for (r, y) in reversed(pi_)]
        poly(g, [loop], tuple(tang))
    with g.lvl(1):
        rt = SHIELD[-1][0]
        tube(g, [P(rt - 0.004, SHIELD_TOP + 0.003, ph0 + (ph1 - ph0) * k / n) for k in range(n + 1)], 0.009, None, PAINT, n=6)
        tube(g, [P(shield_r(DECK + 0.012) + 0.006, DECK + 0.012, ph0 + (ph1 - ph0) * k / n) for k in range(n + 1)], 0.012, None,
             PAINT, n=6)
        for ang in (62, 118):
            a = math.radians(ang)
            out = Vector((math.cos(a), 0, -math.sin(a)))
            c = Vector(P(shield_r(2.40), 2.40, a))
            with g.at(Tr(*c) @ Ry(a + math.pi / 2)):
                # kaynaklı ayak kama biçiminde: iç yüzü kalkanın hunisine oturur (dik kutunun üst köşeleri 12 mm'lik saçı delip
                # kalkanın içinde görünüyordu)
                r0 = shield_r(2.40)
                inner = [(shield_r(2.40 + yy) - r0 - 0.003, yy) for yy in (-0.045, 0.02, 0.045)]
                prism(DropL(g, (0, 0.57, -0.82)), inner + [(0.092, 0.045), (0.092, -0.045)], -0.035, 0.035, 'zy')
            base = c + out * 0.112
            cyl(g, tuple(base + Vector((0, 0.06, 0))), 0.022, 0.12, 'y', BLACK_C, BLACK, n=10)
            spring(g, tuple(base + Vector((0, 0.12, 0))), tuple(base + Vector((0, 0.24, 0))), 0.016, 0.004, 7, STEEL_C, STEEL, n=6)
            # kamçının yalnız alt parçası (yürüyüşteki gibi; 3 m'lik kamçı her görüntünün kadrajını belirlerdi)
            tip = base + Vector((out.x * 0.04, 1.00, out.z * 0.04 - 0.02))
            cylp(g, tuple(base + Vector((0, 0.24, 0))), tuple(tip), 0.008, BLACK_C, BLACK, n=6, r2=0.005)
            d = (tip - base - Vector((0, 0.24, 0))).normalized()
            cylp(g, tuple(tip - d * 0.035), tuple(tip + d * 0.004), 0.0085, STEEL_C, STEEL, n=6)
    with g.lvl(2):
        for k in range(18):
            a = ph0 + (ph1 - ph0) * (k + 0.5) / 18
            nut(g, P(shield_r(DECK + 0.045), DECK + 0.045, a), (math.cos(a), 0, -math.sin(a)), 0.02, col=None)


def _face(bm, pts, want):
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.normal_update()
    if f.normal.dot(Vector(want)) < 0:
        f.normal_flip()
    return f


class _Bucket:
    """Kalkanın sol arkasındaki huni kutunun ölçüleri: üstten aşağı iki yönde de daralır. Uç duvarlar düzlemdir: üst kenarları
    eksenden çıkan doğrultuda (A0, A1), aşağı indikçe TAU açısıyla kutunun içine yatar; dış yüz koni (ro), iç yan kalkanın
    kendisi (ri)."""
    A0, A1 = math.radians(-2), math.radians(46)
    TAU = math.radians(12)
    YB, YT, T = 2.10, 2.46, 0.006

    @staticmethod
    def ri(y):
        return shield_r(y) + 0.003

    @classmethod
    def ro(cls, y):
        return 0.87 + 0.14 * (y - cls.YB) / (cls.YT - cls.YB)

    @classmethod
    def wall(cls, end):
        """Uç duvarın (0: ön, 1: arka) düzlem çatısı: u eksenden dışa, t kutunun içine doğru teğet."""
        a = cls.A0 if end == 0 else cls.A1
        u = Vector((math.cos(a), 0.0, -math.sin(a)))
        t = Vector((-math.sin(a), 0.0, -math.cos(a))) * (1 if end == 0 else -1)
        return u, t

    @classmethod
    def d(cls, y, inset=0.0):
        return (cls.YT - y) * math.tan(cls.TAU) + inset

    @classmethod
    def at(cls, end, r, y, inset=0.0):
        """Uç duvar düzleminde, eksenden r uzaklıkta, y yüksekliğinde nokta (inset: duvarın içe kaydırılmışı)."""
        u, t = cls.wall(end)
        dd = cls.d(y, inset)
        s = math.sqrt(max(r * r - dd * dd, 1e-9))
        return Vector((0.0, y, 0.0)) + u * s + t * dd

    @classmethod
    def ang(cls, end, r, y, inset=0.0):
        p = cls.at(end, r, y, inset)
        return math.atan2(-p.z, p.x)


def side_box(g):
    """Kalkanın sol arkasındaki açık kutu (Şili'deki aracın fotoğrafları wc_11/wc_12, XM163 fotoğrafı WE65009, arkadan
    fotoğraf vadstop, kullanıcı görseli; işlevi doğrulanmadı): üstü açık, aşağı iki yönde daralan huni; iç yanı kalkanın
    kendisi, dışı koni parçası; önünde kalkana ve kule gövdesine cıvatalı düz bağlantı levhası, altında küçük ayak. İçinde
    katlanmış kanvas örtü (yalnız üstü görünür) ve üstünden geçen kayış."""
    B = _Bucket
    yb, yt, t = B.YB, B.YT, B.T
    yc = yt - 0.05
    n = 12
    ys = [yb] + [y for (_, y) in TUB[:-1] + SHIELD if yb < y < yt] + [yt]

    def P(r, y, a):
        return Vector((r * math.cos(a), y, -r * math.sin(a)))

    def span(y, r, inset=0.0):
        return B.ang(0, r, y, inset), B.ang(1, r, y, inset)

    bm = bmesh.new()
    rows = [yb, (yb + yt) / 2, yt]
    grid = []
    for y in rows:
        a0, a1 = span(y, B.ro(y))
        grid.append([P(B.ro(y), y, a0 + (a1 - a0) * k / n) for k in range(n + 1)])
    for j in range(len(rows) - 1):
        for k in range(n):
            am = math.atan2(-(grid[j][k] + grid[j][k + 1]).z, (grid[j][k] + grid[j][k + 1]).x)
            out = Vector((math.cos(am), -0.35, -math.sin(am)))
            _face(bm, [grid[j][k], grid[j][k + 1], grid[j + 1][k + 1], grid[j + 1][k]], out)
    # dip: iç yay (kalkan) ile dış yay arası
    a0i, a1i = span(yb, B.ri(yb))
    inner = [P(B.ri(yb), yb, a0i + (a1i - a0i) * k / n) for k in range(n + 1)]
    _face(bm, inner[::-1] + grid[0], (0, -1, 0))
    # uç duvarlar: kalkandan dış yüze, kalkan profilinin kırıklarında şeritler
    for end in (0, 1):
        u, tt = B.wall(end)
        nrm = -tt
        for y0, y1 in zip(ys, ys[1:]):
            _face(bm, [B.at(end, B.ri(y0), y0), B.at(end, B.ro(y0), y0), B.at(end, B.ro(y1), y1), B.at(end, B.ri(y1), y1)],
                  nrm)
        # üst kenar ve iç yüz (örtüye dek)
        _face(bm, [B.at(end, B.ri(yt), yt), B.at(end, B.ro(yt), yt), B.at(end, B.ro(yt) - t, yt, t), B.at(end, B.ri(yt), yt, t)],
              (0, 1, 0))
        _face(bm, [B.at(end, B.ri(yc), yc, t), B.at(end, B.ro(yc) - t, yc, t), B.at(end, B.ro(yt) - t, yt, t),
                   B.at(end, B.ri(yt), yt, t)], tt)
    # dış duvarın üst kenarı ve içi
    a0, a1 = span(yt, B.ro(yt))
    a0c, a1c = span(yc, B.ro(yc) - t, t)
    a0t, a1t = span(yt, B.ro(yt) - t, t)
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        _face(bm, [P(B.ro(yt), yt, a0 + (a1 - a0) * f0), P(B.ro(yt), yt, a0 + (a1 - a0) * f1),
                   P(B.ro(yt) - t, yt, a0t + (a1t - a0t) * f1), P(B.ro(yt) - t, yt, a0t + (a1t - a0t) * f0)], (0, 1, 0))
        am = a0 + (a1 - a0) * (f0 + f1) / 2
        _face(bm, [P(B.ro(yc) - t, yc, a0c + (a1c - a0c) * f0), P(B.ro(yc) - t, yc, a0c + (a1c - a0c) * f1),
                   P(B.ro(yt) - t, yt, a0t + (a1t - a0t) * f1), P(B.ro(yt) - t, yt, a0t + (a1t - a0t) * f0)],
              (-math.cos(am), 0, math.sin(am)))
    g.put(bm)
    # katlanmış örtü: kutunun ağzında, hafif kabarık (kıvrımlar), kanvas
    rng = random.Random(1631)
    m = 5
    bm = bmesh.new()
    rows = []
    for j in range(m + 1):
        f = j / m
        r = B.ri(yc) + 0.006 + (B.ro(yc) - t - 0.012 - B.ri(yc)) * f
        c0, c1 = span(yc, r, t + 0.004)
        row = []
        for k in range(n + 1):
            bulge = 0.024 * math.sin(math.pi * f) * (0.7 + 0.3 * math.sin(k * 1.3 + j)) + rng.uniform(-0.004, 0.004)
            if j in (0, m) or k in (0, n):
                bulge = 0.0
            row.append(bm.verts.new(P(r, yc + bulge, c0 + (c1 - c0) * k / n)))
        rows.append(row)
    for j in range(m):
        for k in range(n):
            fc = bm.faces.new((rows[j][k], rows[j][k + 1], rows[j + 1][k + 1], rows[j + 1][k]))
            fc.normal_update()
            if fc.normal.y < 0:
                fc.normal_flip()
    g.put(bm, OLIVE_C, CANVAS, pat=P_WEAVE)
    # öndeki bağlantı levhası (8 mm): ön duvarın düzleminde, dışa 15 mm taşar; kutunun altında kule gövdesine iner
    u, tt = B.wall(0)
    up = Vector((0.0, math.cos(B.TAU), 0.0)) - tt * math.sin(B.TAU)
    O = Vector((0.0, yt, 0.0))

    def plane_pt(r, y):
        p = B.at(0, r, y)
        return ((p - O).dot(u), (p - O).dot(up))

    ylow = 2.02
    edge_in = [plane_pt(shield_r(y) - 0.004, y) for y in [ylow, 2.06] + ys[1:]]
    top = yt + 0.012
    outl = edge_in + [plane_pt(shield_r(top) - 0.004, top), plane_pt(B.ro(yt) + 0.015, top), plane_pt(B.ro(yb) + 0.015, yb - 0.01),
                      plane_pt(shield_r(ylow) + 0.09, ylow)]
    nrm = u.cross(up)
    if nrm.dot(tt) > 0:
        nrm = -nrm
    with g.at(frame_of(u, up, nrm, O)):
        prism(g, outl, 0.0, 0.008, 'xy', bev=0.003)
    with g.lvl(1):
        # dış üst kenarda kıvrık dudak; örtünün üstünden geçen kayış
        a0, a1 = span(yt, B.ro(yt))
        tube(g, [tuple(P(B.ro(yt) + 0.004, yt - 0.004, a0 + (a1 - a0) * k / n)) for k in range(n + 1)], 0.007, None, PAINT, n=6)
        am = (a0 + a1) / 2
        strap = [P(B.ri(yc) + 0.01, yc + 0.012, am), P((B.ri(yc) + B.ro(yc)) / 2, yc + 0.034, am), P(B.ro(yt) - 0.004, yt + 0.008, am),
                 P(B.ro(yt) + 0.012, yt - 0.02, am), P(B.ro(yt) - 0.01, yt - 0.16, am)]
        tube(g, [tuple(p) for p in strap], 0.009, WEB_C, CANVAS, n=4)
        # dipteki ayak: kutunun altından kule gövdesine
        ay = (B.ang(0, B.ri(yb), yb) + B.ang(1, B.ri(yb), yb)) / 2
        r0 = shield_r(2.04) - 0.01
        with g.at(Tr(0, 0, 0) @ Ry(ay)):
            box(g, ((r0 + B.ro(yb) - 0.03) / 2, (2.04 + yb) / 2, 0.0), (B.ro(yb) - 0.03 - r0, yb - 2.04, 0.05), bev=0.004)
    with g.lvl(2):
        for (rr_, yy) in ((B.ro(yb) - 0.01, yb + 0.04), (B.ro(yt) - 0.02, yt - 0.05), (B.ri(2.30) + 0.05, 2.30),
                          (shield_r(ylow) + 0.05, ylow + 0.03)):
            p = B.at(0, rr_, yy) - tt * 0.008
            nut(g, tuple(p), tuple(-tt), 0.016, col=None)


def cheeks(g):
    """Top yanakları (muylu yatakları) ve sağ muylunun dış yatağı (sol yatak top kalkanı kutusunun içinde); yanakların
    tepesinden nişangâh köprüsüne koruma kemerleri."""
    tz, ty = PITCH[2], PITCH[1]
    arc = [(tz + 0.105 * math.cos(math.radians(a)), ty + 0.105 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    outl = [(0.22, DECK), (0.585, DECK)] + arc + [(0.33, 2.40), (0.22, 2.28)]
    for s in (1, -1):
        xa, xb = (0.30, 0.37) if s > 0 else (-0.37, -0.30)
        prism(Drop(g, (0, -1, 0)), outl, xa, xb, 'zy')
    cyl(g, (-0.395, ty, tz), 0.085, 0.05, 'x', n=20, bev=0.006)
    cyl(g, (-0.425, ty, tz), 0.06, 0.012, 'x', n=16)
    with g.lvl(2):
        nut_ring(g, (-0.42, ty, tz), (-1, 0, 0), 0.072, 6, 0.018, col=None)
        grease(g, (-0.395, ty + 0.085, tz), (0, 1, 0), 0.007)
    for s in (1, -1):
        x = s * 0.335
        pts = rounded([(x, 2.51, 0.48), (x, 2.62, 0.40), (x, 2.74, 0.22), (x, 2.785, 0.05), (x, 2.78, -0.08)], 0.10)
        tube(g, pts, 0.017, None, PAINT, n=10)
    tube(g, [(0.335, 2.782, -0.06), (-0.335, 2.782, -0.06)], 0.017, None, PAINT, n=10)


def gun_shield(g):
    """Top kalkanı (TM 'gun shield'): topun solunda yükseliş tahrikini, sol muylu yatağını ve oluk girişini örten kutu; önü
    eğik, dış yüzde cıvatalı kapak, üstte kaldırma kolu; kulenin önünden taşar."""
    prof = [(0.18, DECK), (0.60, DECK), (0.60, 2.30), (0.52, 2.44), (0.18, 2.44)]
    prism(g, prof, 0.37, 0.60, 'zy')
    with g.lvl(1):
        raised(g, (0.6035, 2.31, 0.38), (0.007, 0.18, 0.30), down=(-1, 0, 0))
        tube(g, rounded([(0.47, 2.43, 0.24), (0.47, 2.50, 0.24), (0.47, 2.50, 0.42), (0.47, 2.43, 0.42)], 0.03), 0.012, None, PAINT, n=8)
        # nişangâh kolu: kutudan nişangâhın sol yanına
        tube(g, rounded([(0.42, 2.43, 0.26), (0.42, 2.53, 0.14), (0.30, 2.56, 0.00), (0.11, 2.56, -0.08)], 0.05), 0.02, None, PAINT, n=10)
    with g.lvl(2):
        for zz in (0.25, 0.51):
            nut_line(g, (0.607, 2.24, zz), (0.607, 2.38, zz), 3, (1, 0, 0), 0.018, col=None)
        nut_line(g, (0.40, 2.44, 0.20), (0.56, 2.44, 0.20), 3, (0, 1, 0), 0.018, col=None)


def sight(g):
    """M61 öngörü nişangâhı (kutu, ön camı, arkada göz merceği), yanında M134 dürbün; altındaki kumandalar controls()'ta."""
    box(g, (0.02, 2.61, -0.13), (0.20, 0.22, 0.30), None, PAINT, bev=0.012)
    with g.lvl(1):
        poly(g, [[(-0.05, 2.56, 0.021), (0.09, 2.56, 0.021), (0.09, 2.68, 0.021), (-0.05, 2.68, 0.021)]], (0, 0, 1), GLASS_C, GLASS)
        cyl(g, (0.02, 2.66, -0.30), 0.03, 0.06, 'z', BLACK_C, BLACK, n=12)
        lathe(g, (0.02, 2.66, -0.33), 'z', [(0.024, 0.0), (0.033, -0.02), (0.042, -0.05), (0.036, -0.052), (0.026, -0.022), (0.018, 0.0)],
              RUBBER_C, RUBBER, n=12, closed=True)
        for dx in (-0.06, 0.10):
            box(g, (dx, 2.725, -0.10), (0.02, 0.03, 0.06), None, PAINT)
        scope(g, (0.17, 2.64, -0.26), (0.17, 2.64, 0.04), 0.03)
        box(g, (0.145, 2.64, -0.11), (0.04, 0.03, 0.05), BLACK_C, BLACK)
    with g.lvl(2):
        tag(g, (0.121, 2.62, -0.20), (1, 0, 0), (0, 1, 0), 0.08, 0.04)


def controls(g):
    """Nişancının kumandaları (TM: kule resmi 1-17 ve WE14072): nişangâhın altında nişancıya dönük kara pano ('control
    assembly': kip, atış hızı, menzil ve hedef hızı döner anahtarları; hazır, kilit ve iki güç lambası; top boşaltma ve iki
    kanatlı güç anahtarı; mermi sayacı; nişangâh lambası düğmesi), altında yükseliş kumandası (yatay silindir, iki yanında
    tutamak kolları), sağ altında yön göstergesi; kalkanın sağ iç yüzünde nişancı lambası."""
    tilt = math.radians(15)
    nrm = (0.0, math.sin(tilt), -math.cos(tilt))     # nişancıya ve biraz yukarı bakar
    up = (0.0, math.cos(tilt), math.sin(tilt))
    W, Hh, D = 0.50, 0.15, 0.05
    with g.at(basis((0.02, 2.41, -0.225), nrm, up)):
        box(g, (0, 0, -D / 2), (W, Hh, D), BLACK_C, BLACK, bev=0.006)
        # nişangâh kutusunun altına iki askı
        for x in (-0.06, 0.10):
            box(g, (x, Hh / 2 + 0.03, -0.03), (0.03, 0.07, 0.012), BLACK_C, BLACK)
        with g.lvl(1):
            for (x, y, col) in ((-0.21, 0.045, 0x3E6A3A), (-0.15, 0.045, 0x9A6A2A), (0.15, 0.045, RED_C), (0.205, 0.045, 0x3E6A3A)):
                cyl(g, (x, y, 0.006), 0.013, 0.012, 'z', STEEL_C, STEEL, n=12)
                cyl(g, (x, y, 0.0135), 0.009, 0.003, 'z', col, GLASS, n=12)
            for (x, y, a) in ((-0.20, -0.02, 30), (-0.03, 0.035, -40), (0.075, 0.035, 20), (0.165, -0.045, -15)):
                cyl(g, (x, y, 0.004), 0.018, 0.008, 'z', BLACK_C, BLACK, n=14)
                with g.at(Tr(x, y, 0.014) @ Rz(math.radians(a))):
                    box(g, (0, 0, 0), (0.012, 0.036, 0.014), BLACK_C, BLACK, bev=0.003)
            box(g, (0.02, 0.04, 0.004), (0.018, 0.026, 0.008), STEEL_C, STEEL)
            cylp(g, (0.02, 0.04, 0.008), (0.02, 0.052, 0.03), 0.0035, BRIGHT_C, BRIGHT, n=6)
            for x in (0.115, 0.145):
                box(g, (x, -0.005, 0.004), (0.022, 0.034, 0.008), STEEL_C, STEEL)
                with g.at(Tr(x, 0.001, 0.016) @ Rx(math.radians(-25))):
                    box(g, (0, 0, 0), (0.014, 0.03, 0.006), BLACK_C, BLACK)
            box(g, (-0.105, 0.035, 0.007), (0.05, 0.034, 0.014), STEEL_C, STEEL, bev=0.003)
            box(g, (-0.105, 0.035, 0.0145), (0.038, 0.014, 0.002), 0x1A1B1C, GLASS)
            cyl(g, (-0.20, -0.055, 0.006), 0.02, 0.012, 'z', BLACK_C, BLACK, n=14)
            cyl(g, (-0.20, -0.055, 0.016), 0.011, 0.012, 'z', BLACK_C, BLACK, n=10)
        with g.lvl(2):
            for x in (-0.235, -0.08, 0.08, 0.235):
                for y in (-0.065, 0.065):
                    rv(g, (x, y, 0.0), (0, 0, 1), 0.005, STEEL_C, STEEL)
    # yükseliş kumandası: panonun alt kenarından inen iki kol, aralarında yatay silindir (nişancı kolları tutar)
    yc, zc = 2.29, -0.29
    with g.lvl(1):
        cyl(g, (0.02, yc, zc), 0.04, 0.19, 'x', None, PAINT, n=16, bev=0.006)
        for x in (-0.105, 0.145):
            top = (x, 2.345, -0.238)
            cylp(g, top, (x, yc, zc), 0.013, BLACK_C, BLACK, n=8)
            cyl(g, top, 0.016, 0.03, 'x', STEEL_C, STEEL, n=10)
            cylp(g, (x, yc, zc), (x + (0.02 if x < 0 else -0.02), yc, zc), 0.014, STEEL_C, STEEL, n=8)
            cylp(g, (x, yc - 0.005, zc - 0.005), (x, yc - 0.07, zc - 0.05), 0.016, RUBBER_C, RUBBER, n=8)
        # yön göstergesi (kadran), panonun sağ altında
        with g.at(basis((0.215, 2.285, -0.27), nrm, up)):
            cyl(g, (0, 0, -0.025), 0.056, 0.05, 'z', BLACK_C, BLACK, n=20, bev=0.005)
            cyl(g, (0, 0, 0.001), 0.047, 0.002, 'z', 0x1A1B1C, GLASS, n=20)
            torus(g, (0, 0, 0.002), 'z', 0.05, 0.004, STEEL_C, STEEL, n=20, m=5)
        # nişancı lambası: kalkanın sağ iç yüzünde, içe ve aşağı bakar
        a = math.radians(196)
        ri = shield_r(2.36) - 0.012
        inw = (-math.cos(a), 0.0, math.sin(a))
        with g.at(basis((ri * math.cos(a) + inw[0] * 0.025, 2.36, -ri * math.sin(a) + inw[2] * 0.025), inw, (0, 1, 0))):
            box(g, (0, 0, 0), (0.06, 0.05, 0.05), BLACK_C, BLACK, bev=0.004)
            cyl(g, (0, -0.008, 0.026), 0.016, 0.004, 'z', LENS_C, GLASS, n=12)
            box(g, (0, 0.016, 0.035), (0.05, 0.006, 0.022), BLACK_C, BLACK)


def gunner(g):
    """Nişancı oturağı (kuyuda, arkalıklı), ayaklık, güvertede el tutamağı."""
    with g.lvl(1):
        seat(g, (0.0, 2.04, -0.26), 0.0, w=0.40, d=0.30, back=0.36, post=0.42, cushion=True)
        box(g, (0.0, 1.70, -0.08), (0.30, 0.02, 0.12), None, PAINT, pat=P_TREAD)
        tube(g, rounded([(0.42, DECK, -0.40), (0.42, DECK + 0.10, -0.40), (0.42, DECK + 0.10, -0.12), (0.42, DECK, -0.12)], 0.04), 0.013,
             None, PAINT, n=8)


def radar_mount(g):
    """AN/VPS-2 (TM şekli): kalkanın sağ dışında verici-alıcı kutusu (iki kulakla kalkana bağlı), üstünde RF güç göstergesi,
    önünde anten çatalı (iki kulak; çanağın yükseliş mili aralarında), kutudan kalkana kablo."""
    px, py, pz = RADAR_P
    bx = px + 0.075      # kutunun ortası (iç yüzü kalkanın kıvrık dudağından 1 cm açıkta)
    box(g, (bx, 2.51, -0.15), (0.34, 0.22, 0.42), bev=0.012)
    with g.lvl(1):
        raised(g, (bx - 0.173, 2.51, -0.15), (0.006, 0.18, 0.36), down=(1, 0, 0))
        for k in range(5):
            box(g, (bx - 0.178, 2.44 + k * 0.035, -0.15), (0.012, 0.008, 0.30))
        xin = bx + 0.165
        for zz in (-0.26, -0.04):
            # kulağın iç ucu kalkanın hunisine oturur: her köşesi dış yüzün 4 mm içinde (dik uçlu kutu eğik yüzeyde üst
            # köşesiyle saçı delip kalkanın içinde görünüyordu); iç uç yüzü saçın içinde kalır, atılır
            ys_, zs_ = (2.41, 2.46), (zz - 0.02, zz + 0.02)
            xo = xin - 0.005
            Oc = [(xo, y, z) for y in ys_ for z in zs_]
            Ic = [(-math.sqrt((shield_r(y) - 0.004) ** 2 - z * z), y, z) for y in ys_ for z in zs_]
            bm = bmesh.new()
            for q, want in (((0, 1, 3, 2), (-1, 0, 0)), ((0, 1), (0, -1, 0)), ((2, 3), (0, 1, 0)), ((0, 2), (0, 0, -1)),
                            ((1, 3), (0, 0, 1))):
                pts = [Oc[i] for i in q] if len(q) == 4 else [Oc[q[0]], Oc[q[1]], Ic[q[1]], Ic[q[0]]]
                _face(bm, pts, want)
            g.put(bm)
        cyl(g, (bx + 0.09, 2.645, -0.02), 0.03, 0.05, 'y', BLACK_C, BLACK, n=12)
        cyl(g, (bx + 0.09, 2.672, -0.02), 0.022, 0.006, 'y', 0x7A2A1C, GLASS, n=12)
        cable(g, (xin - 0.005, 2.42, -0.30), (-math.sqrt(shield_r(2.30) ** 2 - 0.32 ** 2) - 0.008, 2.30, -0.32), 0.03, 0.012)
    with g.lvl(2):
        tag(g, (bx - 0.1765, 2.56, -0.05), (-1, 0, 0), (0, 1, 0), 0.10, 0.05)
        for zz in (-0.33, 0.03):
            for yy in (2.43, 2.59):
                nut(g, (bx - 0.176, yy, zz), (-1, 0, 0), 0.016, col=None)
    ear = [(0.05, py - 0.045), (pz, py - 0.045)] + [(pz + 0.045 * math.cos(math.radians(a)), py + 0.045 * math.sin(math.radians(a)))
                                                    for a in range(-60, 91, 30)] + [(0.05, py + 0.045)]
    for (xa, xb) in ((px + 0.055, px + 0.070), (px - 0.070, px - 0.055)):
        prism(g, ear, xa, xb, 'zy')
    with g.lvl(1):
        for xc in (px + 0.075, px - 0.075):
            cyl(g, (xc, py, pz), 0.026, 0.012, 'x', STEEL_C, STEEL, n=12)


# ================================================================ beşik (pitch: PITCH ekseninde)
def _chute(g, pts, ht, hw):
    """Esnek mermi oluğu: kesit yolun düzleminde ht kalın, z boyunca hw yarı genişlik; düzey 2'de eklem halkaları."""
    sweep(g, pts, [(-ht, -hw), (ht, -hw), (ht, hw), (-ht, hw)], up=(0, 0, 1), caps=True)
    with g.lvl(2):
        P = [Vector(p) for p in pts]
        acc, nxt = 0.0, 0.03
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            seg = (b - a).length
            if seg < 1e-6:
                continue
            t = (b - a).normalized()
            uu = Vector((0, 0, 1)).cross(t).normalized()
            vv = t.cross(uu).normalized()
            while nxt <= acc + seg:
                p = a.lerp(b, (nxt - acc) / seg)
                with g.at(frame_of(uu, vv, t, tuple(p))):
                    box(g, (0, 0, 0), (2 * ht + 0.008, 2 * hw + 0.008, 0.008))
                nxt += 0.045
            acc += seg


def cradle(g):
    # eyer: üstü dönen gövdenin bileziklerinin (r 0,137) altında kalır
    box(g, (0, -0.170, -0.03), (0.40, 0.06, 0.30), bev=0.012)
    for s in (1, -1):
        cyl(g, (s * 0.249, 0, 0), 0.05, 0.098, 'x', STEEL_C, STEEL, n=16)
        box(g, (s * 0.225, -0.07, -0.02), (0.05, 0.14, 0.20), bev=0.01)
        # +80°'de arka uçları güverte yarığının ön duvarına (z 0,60) değmesin diye 0,36 m
        cyl(g, (s * 0.16, -0.12, -0.08), 0.04, 0.36, 'z', n=16, bev=0.006)
        cyl(g, (s * 0.16, -0.12, 0.115), 0.028, 0.03, 'z', BRIGHT_C, BRIGHT, n=12)
    gear_sector(g, (0.275, 0, 0), 'x', 0.17, 0.022, math.radians(255), math.radians(355), 12, 0.014, web=0.04)
    # oluk besleyicinin üstüne iner, ucu kapağın 5 mm üstünde (top geri teperken oluğa girmesin)
    base = [(0.25, 0.0, -0.02), (0.25, 0.13, -0.04), (0.17, 0.235, -0.07), (0.03, 0.265, -0.10), (-0.11, 0.25, -0.12),
            (-0.20, 0.235, -0.13), (-0.20, 0.185, -0.13)]
    for dz in (0.0, -0.16):
        _chute(g, rounded([(p[0], p[1], p[2] + dz) for p in base], 0.05), 0.024, 0.075)
    # topun altındaki silindir (fotoğraflarda ve kullanıcı görselinde; işlevi doğrulanmadı): kısa, kalın, önü yuvarlak
    cyl(g, (0.07, -0.165, 0.44), 0.05, 0.48, 'z', n=16)
    lathe_sec(g, (0.07, -0.165, 0.68), 'z', [(0.05, 0.0), (0.044, 0.016), (0.026, 0.03), (0.0, 0.035)], 16)
    with g.lvl(1):
        box(g, (0.07, -0.165, 0.16), (0.08, 0.06, 0.08), bev=0.008)
        torus(g, (0.07, -0.165, 0.55), 'z', 0.052, 0.006, None, PAINT, n=16, m=4)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.10, -0.140, -0.16), (s * 0.10, -0.140, 0.10), 3, (0, 1, 0), 0.018, col=None)


# ================================================================ M168 (recoil: PITCH ekseninde)
def gun(g):
    H.rotary_cluster(g, 6, RC, 1.57, -0.05, 0.025, 0.020, 0.010, 0.0, STEEL_C, STEEL, nseg=16)
    cyl(g, (0, 0, 1.485), 0.104, 0.04, 'z', STEEL_C, STEEL, n=30, bev=0.004)
    cyl(g, (0, 0, 0.755), 0.096, 0.03, 'z', STEEL_C, STEEL, n=30, bev=0.004)
    with g.lvl(2):
        for a in range(30, 360, 60):
            nut(g, (0.092 * math.cos(math.radians(a)), 0.092 * math.sin(math.radians(a)), 1.505), (0, 0, 1), 0.016, col=STEEL_C, cls=STEEL)
            nut(g, (0.085 * math.cos(math.radians(a)), 0.085 * math.sin(math.radians(a)), 0.77), (0, 0, 1), 0.014, col=STEEL_C, cls=STEEL)
    lathe_sec(g, (0, 0, 0), 'z', [(0.0, 0.05), (0.06, 0.05), (0.098, 0.045), (0.112, 0.03), (0.115, -0.02), (0.13, -0.025),
                                  (0.13, -0.31), (0.115, -0.32), (0.10, -0.33), (0.10, -0.40), (0.07, -0.41), (0.0, -0.412)], 28,
              col=STEEL_C, cls=STEEL)
    with g.lvl(1):
        for zz in (-0.08, -0.24):
            torus(g, (0, 0, zz), 'z', 0.131, 0.006, STEEL_C, STEEL, n=28, m=5)
        cyl(g, (0.10, 0.10, -0.28), 0.042, 0.16, 'z', STEEL_C, STEEL, n=14)
        cyl(g, (0.10, 0.10, -0.375), 0.034, 0.03, 'z', BLACK_C, BLACK, n=14)
        # sağdaki besleyici gövdesi: dış yarısı beşiğin sağ muylusunu ve kulağını (x -0,30..-0,20) boş bırakacak biçimde
        # oyuk (önde altı açık); geri tepmede yalnız z boyunca kayar, muyluya ve kulağa değmez
        box(g, (-0.159, 0.03, -0.17), (0.078, 0.21, 0.40), STEEL_C, STEEL, bev=0.012)
        box(g, (-0.234, 0.03, -0.2475), (0.072, 0.21, 0.245), STEEL_C, STEEL, bev=0.012)
        box(g, (-0.234, 0.0975, -0.0475), (0.072, 0.075, 0.155), STEEL_C, STEEL, bev=0.01)
        box(g, (-0.20, 0.155, -0.185), (0.11, 0.05, 0.37), STEEL_C, STEEL, bev=0.008)
        cyl(g, (-0.2825, 0.0, -0.22), 0.03, 0.025, 'x', BLACK_C, BLACK, n=12)
    with g.lvl(2):
        nut_ring(g, (0, 0, -0.4105), (0, 0, -1), 0.06, 6, 0.016, col=STEEL_C, cls=STEEL)
        for (yy, zz) in ((0.10, -0.05), (0.03, -0.31)):
            nut(g, (-0.27, yy, zz), (-1, 0, 0), 0.016, col=STEEL_C, cls=STEEL)


# ================================================================ radar çanağı (lp0, mutlak)
def radar_dish(g):
    """Açık çanak (0,52 m), Y biçimli üç kollu besleyici, arkada göbek ve yükseliş mili (çatalın kulakları arasında)."""
    px, py, pz = RADAR_P
    zv, dep, Rd = pz + 0.07, 0.07, 0.26
    k = dep / Rd ** 2
    with g.at(Tr(px, py, 0)):
        lathe_sec(g, (0, 0, 0), 'z', [(Rd * (1 - i / 6), zv + k * (Rd * (1 - i / 6)) ** 2) for i in range(7)], 40)
        lathe_sec(g, (0, 0, 0), 'z', [(Rd * i / 6, zv - 0.008 + k * (Rd * i / 6) ** 2) for i in range(7)], 40)
        torus(g, (0, 0, zv + dep - 0.004), 'z', Rd + 0.002, 0.008, n=40, m=6)
        cyl(g, (0, 0, (pz + zv) / 2), 0.045, zv - pz, 'z', n=14)
        cyl(g, (0, 0, pz), 0.018, 0.106, 'x', STEEL_C, STEEL, n=10)
        f = zv + 1 / (4 * k)
        with g.lvl(1):
            box(g, (0, 0, f - 0.015), (0.05, 0.04, 0.05), bev=0.006)
            lathe_sec(g, (0, 0, f - 0.04), 'z', [(0.0, -0.008), (0.022, -0.008), (0.03, 0.0)], 10)
            for ang in (90, 210, 330):
                a = math.radians(ang)
                cylp(g, (0.252 * math.cos(a), 0.252 * math.sin(a), zv + dep - 0.006), (0.02 * math.cos(a), 0.02 * math.sin(a), f - 0.01),
                     0.008, STEEL_C, STEEL, n=6)
            tube(g, [(0.0, 0.02, f - 0.03), (0.0, 0.19, zv + 0.06), (0.0, 0.19, zv + 0.03)], 0.007, None, PAINT, n=6)
        with g.lvl(2):
            nut_ring(g, (0, 0, zv - 0.007), (0, 0, -1), 0.032, 6, 0.012, col=None)


def build(g):
    with g.part('base'):
        hull(g)
        pods(g)
        shrouds(g)
        with g.at(Sc(-1, 1, 1)):
            shrouds(g)
        running(g)
        trim_vane(g)
        travel_lock(g)
        headlights(g)
        front_misc(g)
        ring_housing(g)
        grille(g, *INTAKE, bars=2)
        grille(g, *EXHAUST, bars=2)
        hatch(g, DRV[0], DRV[1], 0.345, 0.305, periscopes=(-40, 20, 50), m19=-10)
        hatch(g, CMD[0], CMD[1], 0.37, 0.32)
        roof_misc(g)
        stowage(g)
        rear(g)
        for (c, r) in (((1.22, 0.50, 2.444), 0.22), ((-1.22, 0.50, 2.444), 0.22), ((1.23, 0.46, -1.50), 0.15), ((-1.23, 0.46, -1.50), 0.15),
                       ((-0.80, 1.83, 1.30), 0.30), ((0.0, 1.83, 1.30), 0.22)):
            g.oil.append((c, r))
    with g.part('yaw'):
        turret(g)
    with g.part('pitch'):
        cradle(g)
    with g.part('recoil'):
        gun(g)
    lp = g.parallel(RADAR_P)
    with g.part(lp):
        radar_dish(g)
    print('GIZLI yuz atildi', cull_hidden(g))


# ================================================================ boya kancası
def paint(P):
    """Yıldız, egzoz isi, yürüyüş takımında kuru ve yaş çamur, paletin parlamış kılavuz dişleri ve tekerlek izleri, el ve
    ayak aşınması (astar, çıplak alüminyum), namlularda ısı rengi, egzoz dirseğinde pas."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    nx, ny = P.nx, P.ny
    K_ = P.K
    lin = P.lin_hex
    fbm = P.fbm
    mix = P.mix
    cov = P.cover
    pid = P.pid
    base = cov & (pid == P.PID['base'])
    yawp = cov & (pid == P.PID['yaw'])
    recoil = cov & (pid == P.PID['recoil'])
    painted = (P.cls == K_.PAINT)
    steel = (P.cls == K_.STEEL)
    rubber = (P.cls == K_.RUBBER)
    C = P.C

    # ---- beyaz yıldız (dairesiz, bir ucu yukarı), iki yüzdürme kutusunun dış yüzünde: XM163 fotoğrafında (WE65009) yüzün
    # yüksekliğinin ~%92'si, yani 30 inç (TB 43-0209'daki boylardan biri); yüzde dikey ortalı
    Rs = 0.381
    ri = Rs * 0.382
    ex_, ey_ = ri * math.sin(math.pi / 5), ri * math.cos(math.pi / 5) - Rs
    c0 = ex_ * (-Rs)
    for s in (1, -1):
        m = base & painted & (np.abs(x * s - 1.427) < 0.008) & (nx * s > 0.9)
        u, v = z - 0.10, y - (1.375 - 0.0955 * Rs)
        rad = np.hypot(u, v)
        th = np.arctan2(u, v)
        a = np.abs(np.mod(th + math.pi / 5, 2 * math.pi / 5) - math.pi / 5)
        qx, qy = rad * np.sin(a), rad * np.cos(a)
        cq = ex_ * (qy - Rs) - ey_ * qx
        inside = m & (cq * c0 > 0) & (rad < Rs)
        chip = fbm(x * 34 + 2, y * 34, z * 34, 3)
        worn = (chip > 0.77) | ((fbm(x * 3, y * 9, z * 3, 2) > 0.68) & (chip > 0.62))
        C = np.where((inside & ~worn)[..., None], mix(C, lin(0xD6D3C4) * (0.92 + 0.1 * P.hi)[..., None], 0.93), C)
        C = np.where((inside & worn)[..., None], mix(C, lin(0xD6D3C4), 0.30), C)
        # yıldızın kenarı fırçayla değil şablonla: 4 mm'lik yumuşak geçiş, alt uçlarda hafif kir
        edge = m & (rad < Rs) & (np.abs(cq) < 0.0016) & ~inside
        C = np.where(edge[..., None], mix(C, lin(0xD6D3C4), 0.35), C)

    # ---- egzoz isi: başlığın ağzından sağa ve arkaya savrulan duman; tavanın sağ kenarı, yüzdürme kutusunun üstü ve dış yüzü
    E = (EXH[0] - 0.03, 1.99, EXH[1] - 0.05)
    db = E[2] - z
    dbp = np.clip(db, 0, None)
    yc = E[1] - 0.22 * dbp ** 0.8
    xc = E[0] - 0.17 * np.clip(dbp, 0, 1.5)
    w = 0.10 + 0.17 * dbp
    d2 = ((x - xc) ** 2 + (y - yc) ** 2) / w ** 2
    sootA = np.exp(-d2) * np.exp(-dbp / 1.3) * np.where(db < 0, np.exp(np.clip(db, -2, 0) / 0.10), 1.0)
    sootA = sootA * (0.5 + 0.5 * fbm(x * 4 + 1.0, y * 4, z * 1.2, 3)) * (base & (x < -0.70) & (y > 0.92))
    near = np.exp(-((x - EXH[0]) ** 2 + (y - ROOF) ** 2 + (z - EXH[1]) ** 2) / 0.05) * base
    sootA = np.clip(sootA * 0.95 + 0.55 * near, 0, 0.85)
    C = mix(C, lin(0x1B1915) * (0.8 + 0.4 * P.n2)[..., None], sootA)
    P.GL -= 0.15 * sootA

    # ---- egzoz başlığı: pas (ısıdan boyası gitmiş dökme demir), içi ve ağız kenarı koyu is
    elb = base & steel & (np.abs(x - EXH[0]) < 0.10) & (y > ROOF - 0.01) & (np.abs(z - EXH[1]) < 0.10)
    rustE = 0.45 + 0.4 * fbm(x * 20, y * 20, z * 20, 3)
    C = np.where(elb[..., None], mix(C, lin(0x6A4128) * (0.75 + 0.5 * P.hi)[..., None], rustE), C)
    d_ax = np.hypot(x - EXH[0], z - EXH[1])
    inner = elb & (d_ax < 0.0625) & (y > ROOF + 0.02)
    C = np.where(inner[..., None], mix(C, lin(0x141210), 0.9), C)
    lip = elb & (d_ax >= 0.0625) & (y > ROOF + 0.06)
    C = np.where(lip[..., None], mix(C, lin(0x1E1A16), np.clip((y - ROOF - 0.06) / 0.16, 0, 1) * 0.6), C)
    P.GL -= 0.2 * elb

    # ---- yürüyüş takımı: yaş koyu çamur (dipte, kuytuda), kuru açık çamur kabuğu (üstte, lekeli), kabartma
    rg = base & (np.abs(x) > 0.86) & (y < 0.82)
    hgt = np.clip((0.82 - y) / 0.62, 0, 1)
    nm = fbm(x * 5.5 + 4.0, y * 5.5, z * 5.5, 4)
    cake = rg * hgt ** 0.65 * np.clip((nm - 0.32) / 0.28, 0, 1) * (0.6 + 0.5 * (1 - P.AOS))
    dry = fbm(x * 13 + 7, y * 13, z * 13, 2)
    mudc = mix(lin(0x40362A), lin(0x7C705C), np.clip((dry - 0.35) / 0.3, 0, 1) * np.clip((y - 0.15) / 0.4, 0, 1))
    C = mix(C, mudc * (0.85 + 0.3 * P.hi)[..., None], np.clip(cake * 0.9, 0, 0.82))
    P.H += 0.0018 * cake * (fbm(x * 45, y * 45, z * 45, 2) - 0.35)
    P.GL -= 0.25 * cake
    low = base & (y < 0.80) & (np.abs(x) <= 0.86)
    spl = low * np.clip((0.80 - y) / 0.4, 0, 1) * np.clip((fbm(x * 9, y * 3, z * 9, 3) - 0.38) / 0.25, 0, 1)
    C = mix(C, lin(0x5A4E3C), np.clip(spl * 0.7, 0, 0.7))

    # ---- palet: kılavuz dişlerinin yanları ve tekerlek yolu tekerleklerle parlamış; dişli uçları parlak
    for xc_ in (1.08, -1.08):
        tooth = base & steel & (np.abs(x - xc_) < 0.025) & (y < 0.86)
        pol = tooth & (np.abs(nx) > 0.6)
        track_in = base & steel & (np.abs(np.abs(x - xc_) - 0.10) < 0.07) & (y < 0.86) & (np.abs(nx) < 0.3)
        C = np.where(pol[..., None], mix(C, lin(0x8E908C) * (0.75 + 0.4 * P.hi)[..., None], 0.62), C)
        P.GL += 0.35 * pol
        rimw = track_in & (fbm(x * 30, y * 30, z * 30, 2) > 0.45)
        C = np.where(rimw[..., None], mix(C, lin(0x6E706C), 0.35), C)
    for s in (1, -1):
        for xo in (1.168, 0.992):
            d_sp = np.hypot(y - 0.50, z - 2.444)
            tip = base & (np.abs(x - s * xo) < 0.016) & (d_sp > 0.19) & (d_sp < 0.26) & (np.abs(nx) < 0.5)
            C = np.where(tip[..., None], mix(C, lin(0x8A8C88), 0.55), C)
            P.GL += 0.3 * tip

    # ---- el ve ayak aşınması: kapak bilezikleri, kalkan kenarı, güverte, tavanda yol, basamaklar, rampa kapısı
    def wear_at(mask, strength):
        """Elle ve ayakla aşınma: geniş alanda hafif parlama (boyanın tozu silinmiş), kümeler hâlinde küçük çizik ve
        kopuklar; kopuğun kenarında ince astar halkası, içinde donuk alüminyum. Büyük açık leke yok."""
        nonlocal C
        a_ = mask * strength
        clus = fbm(x * 7 + 3, y * 7, z * 7, 2)
        grain = fbm(x * 64 + 9, y * 64, z * 64, 2)
        pol = mask & (clus > 0.40)
        C = np.where(pol[..., None], mix(C, C * 1.07 + 0.004, 0.55 * a_), C)
        P.GL += 0.10 * a_ * pol
        on = mask & (clus > 0.56 - 0.10 * a_)
        prim = on & (grain > 0.74 - 0.06 * a_)
        bare_ = on & (grain > 0.81 - 0.04 * a_)
        C = np.where((prim & ~bare_)[..., None], mix(C, lin(0x8C8742) * 0.78, 0.5), C)
        C = np.where(bare_[..., None], mix(C, lin(0x7E807B) * (0.85 + 0.2 * P.hi)[..., None], 0.75), C)
        P.GL += 0.2 * bare_

    for (cx_, cz_, r0, r1) in ((DRV[0], DRV[1], 0.27, 0.42), (CMD[0], CMD[1], 0.28, 0.44)):
        d = np.hypot(x - cx_, z - cz_)
        wear_at(base & painted & (y > ROOF - 0.001) & (y < ROOF + 0.12) & (d > r0) & (d < r1), 0.6)
    rt_ = SHIELD[-1][0]
    wear_at(yawp & painted & (y > SHIELD_TOP - 0.03) & (np.hypot(x, z) > rt_ - 0.04) & (np.hypot(x, z) < rt_ + 0.02), 0.5)
    dk = np.hypot(x - 0.0, z + 0.24)
    wear_at(yawp & painted & (np.abs(y - DECK) < 0.004) & (dk < 0.50), 0.45)
    wear_at(base & painted & (np.abs(y - ROOF) < 0.004) & (x > 0.0) & (x < 1.05) & (z < -0.70) & (z > -1.58) &
            (fbm(x * 2, y, z * 2, 2) > 0.45), 0.25)
    wear_at(base & painted & (y > 0.78) & (y < 0.90) & (z < -1.99), 0.6)
    wear_at(base & painted & (y > 0.95) & (y < 1.35) & (x > 0.05) & (x < 0.65) & (z < -1.70), 0.35)
    wear_at(base & painted & (y > 1.60) & (y < 1.72) & (np.abs(x) < 0.86) & (z > 1.88), 0.12)

    # ---- namlular: ağza doğru ısı rengi (bronz, mavimsi)
    heat = recoil & steel & (z > 0.95)
    ht = np.clip((z - 0.95) / 1.0, 0, 1)
    tint = mix(lin(0x5A4A38), lin(0x3E4656), fbm(x * 40, y * 40, z * 6, 2))
    C = np.where(heat[..., None], mix(C, tint, 0.35 * ht), C)

    # ---- kanvas: lekeli, ıslak alt kenar; lastik: güneşte kül rengine çalar
    canv = cov & (P.cls == K_.CANVAS)
    C = np.where(canv[..., None], C * (0.85 + 0.25 * fbm(x * 6, y * 6, z * 6, 3))[..., None], C)
    C = np.where((canv & (ny < -0.2))[..., None], C * 0.8, C)
    C = np.where((base & rubber & (ny > 0.3))[..., None], mix(C, lin(0x4A4A46), 0.3), C)
    # palet örtüsü: boyalı lastik; alt kenarda ve köşelerde boya dökülmüş (siyah lastik görünür), yüzde kıvrım izleri
    shr = base & rubber & (np.abs(np.abs(x) - 1.306) < 0.012) & (y > 0.575) & (y < 0.98)
    fl = fbm(x * 3 + 5, y * 40, z * 18, 3)
    flake = shr & ((y < 0.585 + 0.05 * fl) | ((fbm(x * 30, y * 30, z * 30, 2) > 0.74) & (y < 0.70)))
    C = np.where(flake[..., None], mix(C, lin(0x232321) * (0.9 + 0.2 * P.hi)[..., None], 0.85), C)
    crease = shr & (np.abs(np.mod(z * 1.6 + 0.3 * fl, 1.0) - 0.5) < 0.012)
    C = np.where(crease[..., None], C * 0.86, C)
    P.C = C
