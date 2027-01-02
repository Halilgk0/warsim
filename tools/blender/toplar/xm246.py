# xm246: General Dynamics XM246 (1980), ABD kendi yürür uçaksavar prototipi: M48A5 gövdesinde kutu taret, ortada yan yana iki
# 35 mm Oerlikon KDA; sağ önde küresel kılıflı takip radarı, arkada boyun üstünde mantar biçimli arama radarı (iki prototip,
# hizmete girmedi). Yalnız dış görünüş ve hareketli parçalar.
# Kaynaklar ve ölçüler: scratchpad arac/veri/xm246.md, arac/cikti/xm246/plan.md. Ölçüler kullanıcının altı görselinden çözülen
# kameralarla okundu, M48A5'in belgeli boyu ve paletiyle denetlendi.
#   - base: M48A5 gövdesi, yürüyüş takımı, çamurluklar ve sandıklar (_m48.py).
#   - yaw: kaynaklı kutu taret, sol ön L zırhı ve nişangâh kutusu, sağ önde radar küresi ve yatağı, tavan kapakları, arka kutular,
#     arama radarı kubbesi, sis bombası atar, makineli tüfek, bidonlar, sepetler, anten.
#   - pitch: muylu tamburu ve iki topun ortak beşik kutusu.
#   - recoil: iki namlu, ağızdaki hız ölçme çerçeveleri ve namlu boyunca giden ince kablo borusu.
# Eksenler: +x aracın solu, y yukarı, z ileri; yer y = 0; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _m48 as H
from _m48 import *  # noqa: F401,F403

BOYA = 0x414A35                              # Forest Green, FS 34079 (ABD ordusu)
PITCH = (0.0, 2.383, 0.715)
GX = 0.310                                   # namluların yandan uzaklığı
TIPS = [(-GX, 0.0, 4.200), (GX, 0.0, 4.200)]
TIP = TIPS[0]
RECOIL = (0.055, 0.060)
ELEV = (-5.0, 85.0)
LOD_TRIS = (26000, 4600)
BEVEL = 0.008
SHARP = 38
WEAR = 0.60
SOOT = 0.5
PRIMER = 0x54463A
RUST = 0x4A3828
DUST = 0x605C47
MUD = 0x4C4030

FADE_C = 0x4F5841                            # güneşte solmuş boya
TOP_C = 0x5E664A                             # üst yüzlerde ağarmış boya
COVER_C = 0x35342E                           # radar kılıfları: koyu, yarı parlak (camelyaf)
CAN_C = 0x4E4F30                             # bidonlar: sarımsı zeytin
GUNM_C = 0x26282A                            # namlu çeliği
GLASS_B = 0x3A4466                           # nişangâh penceresi (işaret; rengi boya kancasında)
GLASS_P = 0x2C3A42                           # periskop camı
IN_C = 0x14160F
LATCH_C = 0x6B5E47                           # aşınmış mandal çeliği
BRASSY = 0x8C6A34
STRAP_C = 0x6A4E33
WIRE_C = 0x1E1E1C

YT = 2.910                                   # tavan
XW, XC = 1.240, 1.150                        # yan duvar, tavan pahının üst kenarı
XF, YFA, YFC = 1.345, 2.397, 2.768           # öne çıkık ön yan levha: dış yüzü, altı, pahının başladığı yükseklik
ZA = 0.118                                   # arka yan levhanın ön kenarı
YCH = 2.822                                  # pahın alt kenarı (arka yan levha)
XL, XR = 0.557, -0.571                       # top yarığının duvarları
ZB = 0.232                                   # yarığın arka kenarı
PX, PY, PZ = PITCH
BP = [(-2.250, 1.905), (-1.400, 1.823), (-0.708, 1.704), (0.408, 1.692), (0.964, 1.774), (1.149, 1.828), (1.352, 1.885)]
REF = (0.0, 2.35, -0.3)


def yb(z):
    for (z0, a), (z1, b) in zip(BP, BP[1:]):
        if z <= z1:
            return a + (b - a) * (z - z0) / (z1 - z0)
    return BP[-1][1]


def F(g, pts, holes=(), ref=REF, out=None, **k):
    """Düz çokgen; dışa yönü Newell normalinden, ref noktasından uzağa."""
    P = [Vector(p) for p in pts]
    n = Vector((0, 0, 0))
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    n.normalize()
    c = sum(P, Vector((0, 0, 0))) / len(P)
    d = Vector(out) if out is not None else c - Vector(ref)
    if n.dot(d) < 0:
        n = -n
    poly(g, [pts] + list(holes), tuple(n), **k)
    return n


def zp(y):
    """Nişangâh yuvasının eğik arka duvarı (ön yüzü)."""
    return 1.306 - (y - 2.317) * 0.519


def xl_(z):
    """Sol ön alt duvar öne doğru hafif dışa açılır."""
    return XW + 0.073 * max(0.0, (z - ZA) / 1.982)


def za(y):
    """L zırhının eğik ön yüzü."""
    return 2.190 - 0.209 * (y - 1.886)


def dbox(g, x0, x1, y0, y1, z0, z1, col=None, cls=PAINT, bev=0.0, lvl=None, down=(0, -1, 0), pat=None):
    """Tabanı (yerel down yönü) atılmış kutu: bir yüzeye oturan parça."""
    w = [tuple(g.wdir(d)) for d in ([down] if not isinstance(down[0], tuple) else down)]
    boxr(Drop(g, *w), x0, x1, y0, y1, z0, z1, col, cls, bev, pat=pat, lvl=lvl)


def frustum(g, base, top, col=None, cls=PAINT, lvl=None, cap=True, flat=True):
    """Aynı köşe sayılı iki çokgen arasında yükselen gövde (tabansız): 3B noktalar. flat: her yüz ayrı köşeli (keskin kenar)."""
    A, B = [Vector(p) for p in base], [Vector(p) for p in top]
    n = len(A)
    c = (sum(A, Vector()) + sum(B, Vector())) / (2 * n)
    bm = bmesh.new()

    def face(pts):
        q = []
        for p in pts:
            if not any((p - o).length < 1e-6 for o in q):
                q.append(p)
        if len(q) < 3:
            return
        f = bm.faces.new([bm.verts.new(p) for p in q])
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - c) < 0:
            f.normal_flip()
    for i in range(n):
        j = (i + 1) % n
        face([A[i], A[j], B[j], B[i]])
    if cap:
        face(B)
    if not flat:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(bm, col, cls, lvl=lvl)


def bolt(g, c, n, r=0.022, lvl=1):
    """Zırh cıvatası: geniş pul (düzey 1), üstünde halka ve yarım küre baş (düzey 2)."""
    k = r / 0.022
    M = Tr(*c) @ frame(n)
    lathe(g, (0, 0, 0), 'z', [(0.0304 * k, -0.0004), (0.0264 * k, 0.0036), (0.0, 0.0038)], None, PAINT, n=12, M=M, lvl=lvl)
    with g.lvl(2):
        lathe(g, (0, 0, 0), 'z', [(0.0238 * k, 0.0035), (0.0208 * k, 0.0064), (0.0168 * k, 0.0064), (0.0142 * k, 0.0039)], None, PAINT, n=12, M=M)
        lathe(g, (0, 0, 0), 'z', [(0.0134 * k, 0.0037), (0.0088 * k, 0.0082), (0.0042 * k, 0.0104), (0.0, 0.0108)], None, PAINT, n=10, M=M)


# ================================================================ taret gövdesi
RS, YS = 1.150, 1.612                        # taretin eteği: yarıçap, karnın halkaya indiği yükseklik


def belly(g):
    """Karın: arka yarıda profil boyunca düz; ön yarıda yan ve ön kenarlardan halkaya inen geçiş yüzeyi (görsel 2 ve 6); top yarığının
    altında, tamburun önünden halkaya dik inen koyu panel. En altta eteğin dik bileziği."""
    rr = lambda a, y=YS, R=RS: (R * math.sin(a), y, R * math.cos(a))  # noqa: E731
    def etek(B, top):
        C_ = [(x, 1.590, z) for x, y, z in B]
        strip(g, [(x, top, z) for x, y, z in B], C_, lambda c: (c.x, 0, c.z))
        strip(g, C_, [(x * 0.97, 1.588, z * 0.97) for x, y, z in B], (0, -1, 0), lvl=1)
    y0 = yb(0.0)
    bk = [p for p in BP if p[0] < 0] + [(0.0, y0)]
    strip(g, [(XW, y, z) for z, y in bk], [(-XW, y, z) for z, y in bk], (0, -1, 0))
    for s in sides(g):
        xw, zf, xs, a1 = (xl_, 1.352, XL, math.asin(0.530 / RS)) if s > 0 else ((lambda z: XW), 1.315, -XR, math.asin(0.585 / RS))
        O = [((xw(z), yb(z) if z < zf else 1.885, z), math.atan2(xw(z), z)) for z in (0.0, 0.408, 0.964, 1.149, zf)] + [((xs, 1.885, zf), a1)]
        A, B = [O[0][0]], [rr(O[0][1])]
        for (p, a), (q, b) in zip(O, O[1:]):
            m = max(1, round(abs(a - b) / math.radians(7.5)))
            for k in range(1, m + 1):
                A.append(tuple(Vector(p).lerp(Vector(q), k / m)))
                B.append(rr(a + (b - a) * k / m))
        strip(g, A, B, lambda c: (c.x, -1.2, c.z))
        etek(B, YS)
        F(g, [(XW, y0, 0.0), (RS, y0, 0.0), (RS, YS, 0.0)], out=(0, 0, -1), lvl=1)
        e = rr(a1)
        F(g, [(xs, 1.885, zf), (xs, 1.885, e[2] + (1.210 - e[2]) * (1.885 - YS) / (2.262 - YS)), e], out=(-1, 0, 0.2))
    a0, a1 = -math.asin(0.585 / RS), math.asin(0.530 / RS)
    B = [rr(a0 + (a1 - a0) * k / 8) for k in range(9)]
    strip(g, [(XR + (XL - XR) * k / 8, 2.262, 1.210) for k in range(9)], B, (0, -0.1, 1))
    etek(B, YS)
    for q in range(12, 36, 6):
        etek([rr(2 * math.pi * k / 48, 1.700) for k in range(q, q + 7)], 1.700)


def shell(g):
    """Kaynaklı kutu: yanlar, öne çıkık ön yan levhalar, karın, tavan, arka levha, top yarığı, sol önde L biçimli ön zırh."""
    Y2, Z2, ZR = 2.862, -2.255, -2.190
    for s in sides(g):
        left = s > 0
        xw = xl_ if left else (lambda z: XW)
        z1 = zp if left else (lambda y: 1.315)
        # arka yan levha, tavan pahı, arka köşe pahı
        pr = [(ZA, YCH), (ZR, YCH), (ZR, yb(ZR))] + [(z, y) for z, y in BP[1:3]] + [(ZA, yb(ZA))]
        F(g, [(XW, y, z) for z, y in pr], out=(1, 0, 0))
        F(g, [(XW, YCH, ZR), (XW, YCH, ZA), (XC, YT, ZA), (XC, YT, ZR)], out=(1, 1, 0))
        F(g, [(XW, YCH, ZR), (XW, yb(ZR), ZR), (1.190, 1.905, Z2), (1.190, Y2, Z2)], out=(1, 0, -1))
        F(g, [(XW, YCH, ZR), (XC, YT, ZR), (1.190, Y2, Z2)], out=(1, 1, -1))
        # ön yan levha: 105 mm öne çıkık blok, üstü geniş pahlı
        F(g, [(XF, YFA, ZA), (XF, YFC, ZA), (XF, YFC, z1(YFC)), (XF, YFA, z1(YFA))], out=(1, 0, 0))
        F(g, [(XF, YFC, ZA), (XF, YFC, z1(YFC)), (XC, YT, z1(YT)), (XC, YT, ZA)], out=(1, 1, 0))
        F(g, [(XW, YFA, ZA), (XF, YFA, ZA), (XF, YFC, ZA), (XC, YT, ZA), (XW, YCH, ZA)], out=(0, 0, -1))
        # altı ve alttaki sığ oyuk
        zq, zc = (1.255 if left else 1.272), 0.144
        z9 = z1(YFA)
        F(g, [(XF, YFA, ZA), (XF, YFA, z9), (xw(z9), YFA, z9), (xw(zq), YFA, zq), (1.205, YFA, zq), (1.205, YFA, zc), (XW, YFA, zc), (XW, YFA, ZA)], out=(0, -1, 0))
        F(g, [(1.205, YFA, zc), (1.205, YFA, zq), (xw(zq), 2.250, zq), (XW, 2.250, zc)], out=(1, 0.2, 0))
        for z_, o_ in ((zc, 1), (zq, -1)):
            F(g, [(1.205, YFA, z_), (xw(z_), YFA, z_), (xw(z_), 2.250, z_)], out=(0, 0, o_), lvl=1)
        # ön alt yan duvar
        lo = [(ZA, YFA), (zc, YFA), (zc, 2.250), (zq, 2.250), (zq, YFA), (z9, YFA)]
        if left:
            lo += [(zp(2.300), 2.300), (1.972, 2.288), (1.966, 2.080), (2.080, 1.886)] + [(z, y) for z, y in BP[:2:-1]]
        else:
            lo += [(1.315, yb(1.315))] + [(z, y) for z, y in BP[5:2:-1]]
        lo += [(ZA, yb(ZA))]
        F(g, [(xw(z), y, z) for z, y in lo], out=(1, 0, 0))
    belly(g)
    # arka levha: kubbe boynunun yuvası açık
    rx0, rx1, ry = -0.114, 0.207, 2.425
    F(g, [(-1.190, 1.905, Z2), (1.190, 1.905, Z2), (1.190, Y2, Z2), (rx1, Y2, Z2), (rx1, ry, Z2), (rx0, ry, Z2), (rx0, Y2, Z2), (-1.190, Y2, Z2)], out=(0, 0, -1))
    F(g, [(rx1, Y2, Z2), (1.190, Y2, Z2), (XC, YT, ZR), (rx1, YT, ZR)], out=(0, 1, -1))
    F(g, [(rx0, Y2, Z2), (-1.190, Y2, Z2), (-XC, YT, ZR), (rx0, YT, ZR)], out=(0, 1, -1))
    # tavan
    o = [(XL, ZB), (XL, 1.870), (1.010, 1.870), (1.010, zp(YT)), (XC, zp(YT)), (XC, ZR), (rx1, ZR), (rx1, -1.420), (rx0, -1.420), (rx0, ZR), (-XC, ZR), (-XC, 1.315), (XR, 1.315), (XR, ZB)]
    F(g, [(x, YT, z) for x, z in o], out=(0, 1, 0))
    # boyun yuvasının içi: yan duvarlar, rampa taban, dudak
    for x, sx in ((rx1, -1), (rx0, 1)):
        F(g, [(x, ry, Z2), (x, Y2, Z2), (x, YT, ZR), (x, YT, -1.430), (x, 2.60, -1.430)], out=(sx, 0, 0), col=0x2C3326)
    F(g, [(rx0, ry, Z2), (rx1, ry, Z2), (rx1, 2.640, -1.930), (rx0, 2.640, -1.930)], out=(0, 1, -0.4), col=0x262C21)
    F(g, [(rx0, 2.640, -1.930), (rx1, 2.640, -1.930), (rx1, YT, -1.50), (rx0, YT, -1.50)], out=(0, 1, -1), col=IN_C, cls=BLACK)
    with g.lvl(1):
        boxr(g, rx0 - 0.004, rx1 + 0.004, ry - 0.030, ry + 0.004, Z2 - 0.010, Z2 + 0.010)
        weld(g, [(0.047, ry - 0.034, Z2 - 0.001), (0.047, 1.910, Z2 - 0.001)], 0.0055)
    # sol ön L zırhı: eğik ön yüz ve çevresindeki pahlar
    a0, a1, a2, a3, a4, a5 = [(x, y, za(y)) for x, y in ((0.637, 1.888), (1.253, 1.886), (1.251, 2.234), (0.930, 2.234), (0.925, 2.856), (0.641, 2.856))]
    i0, i5, r2 = (XL, 1.886, 2.120), (XL, YT, 1.870), (1.010, YT, 1.870)
    b2, b3 = (xl_(1.972), 2.288, 1.972), (1.010, 2.290, 1.966)
    F(g, [a0, a1, a2, a3, a4, a5], out=(0, 0.2, 1))
    F(g, [a5, a4, r2, i5], out=(0, 1, 1))
    F(g, [a0, a5, i5, i0], out=(-1, 0, 1))
    F(g, [a3, a4, r2, b3], out=(1, 0, 1))
    F(g, [a3, a2, b2, b3], out=(0, 1, 0.5))
    F(g, [a1, a2, b2, (xl_(1.966), 2.080, 1.966), (xl_(2.080), 1.886, 2.080)], out=(1, 0, 1))
    F(g, [b3, b2, (xl_(1.962), 2.302, 1.962), (1.010, 2.300, 1.955)], out=(0, 0, 1), lvl=1)
    # L zırhının altı ve yarığın duvarları
    F(g, [a0, a1, (xl_(2.080), 1.886, 2.080), (xl_(1.352), 1.885, 1.352), (XL, 1.885, 1.352), i0], out=(0, -1, 0))
    F(g, [(XL, 1.885, 1.352), i0, i5, (XL, YT, ZB), (XL, 1.95, ZB)], out=(-1, 0, 0))
    F(g, [(XR, 1.885, 1.315), (XR, YT, 1.315), (XR, YT, ZB), (XR, 1.95, ZB)], out=(1, 0, 0))
    # sağ ön duvar
    F(g, [(XR, 1.885, 1.315), (-XW, 1.885, 1.315), (-XW, YFA, 1.315), (-XF, YFA, 1.315), (-XF, YFC, 1.315), (-XC, YT, 1.315), (XR, YT, 1.315)], out=(0, 0, 1))
    # yarığın arkası: cıvatalı basamak ve platformun altı
    F(g, [(XR, 2.893, ZB), (XL, 2.893, ZB), (XL, YT, ZB), (XR, YT, ZB)], out=(0, 0, 1))
    F(g, [(XR, 2.893, ZB), (XL, 2.893, ZB), (XL, 2.872, 0.345), (XR, 2.872, 0.345)], out=(0, 1, 0.2))
    F(g, [(XR, 2.872, 0.345), (XL, 2.872, 0.345), (XL, 2.858, 0.347), (XR, 2.858, 0.347)], out=(0, 0, 1))
    F(g, [(XR, 2.858, 0.347), (XL, 2.858, 0.347), (XL, 2.830, 0.462), (XR, 2.830, 0.462)], out=(0, 1, 0.2))
    F(g, [(XR, 2.830, 0.462), (XL, 2.830, 0.462), (XL, 2.60, 0.440), (XR, 2.60, 0.440)], out=(0, 0, 1), col=IN_C, cls=BLACK)
    for k in range(6):
        nut(g, (XR + 0.10 + 0.185 * k, 2.846, 0.395), (0, 1, 0.24), 0.026, lvl=1)
    # cıvatalar
    for s in sides(g):
        for z in (-0.026, -0.660, -1.310):
            for y in (2.770, 2.005):
                bolt(g, (XW, y, z), (1, 0, 0))
        for z, y in (((0.946, 2.530), (1.079, 2.436), (0.232, 2.709), (0.225, 2.441)) if s > 0 else ((0.234, 2.698), (0.233, 2.431), (0.956, 2.521), (1.098, 2.426))):
            bolt(g, (XF, y, z), (1, 0, 0))
        # üç büyük kaldırma cıvatası ve aralarındaki çubuk
        for z in (-0.100, -0.750, -1.387):
            lathe(g, (XW, 2.185, z), (1, 0, 0), [(0.046, 0.0), (0.044, 0.006), (0.030, 0.007), (0.026, 0.003), (0.0, 0.003)], n=14, lvl=1)
            with g.lvl(2):
                lathe(g, (XW, 2.185, z), (1, 0, 0), [(0.019, 0.003), (0.018, 0.012), (0.010, 0.016), (0.0, 0.0165)], n=10)
        tube(g, [(XW + 0.011, 2.190, -0.140), (XW + 0.011, 2.190, -1.350)], 0.0095, 0x6E6C58, PAINT, n=6, lvl=1)
    for x, y in ((0.313, 2.786), (0.309, 2.654), (0.350, 2.434), (-0.201, 2.789), (-0.203, 2.660), (-0.220, 2.437), (1.010, 2.040), (-1.028, 2.046), (0.585, 2.743)):
        bolt(g, (x, y, Z2), (0, 0, -1), 0.020)
    for x, y in ((0.865, 2.760), (0.765, 2.530), (0.700, 1.960), (0.880, 2.330), (0.875, 2.215), (1.090, 2.060)):
        bolt(g, (x, y, za(y)), Vector((0, 0.1785, 1)).normalized(), 0.022)
    # arka levhanın yan menteşeleri
    with g.lvl(1):
        for s in (-1, 1):
            for y in (2.690, 2.110):
                for d in (-0.035, 0.035):
                    K.cyl(g, (s * 1.222, y + d, -2.238), 0.017, 0.058, 'y', None, PAINT, n=8)
        for s in (-1, 1):                      # tavan kenarı kaynak dikişleri
            weld(g, [(s * (XC + 0.001), YT + 0.001, -2.17), (s * (XC + 0.001), YT + 0.001, 0.10)], 0.006)
            weld(g, [(s * (XC + 0.001), YT + 0.001, 0.13), (s * (XC + 0.001), YT + 0.001, 0.97 if s > 0 else 1.30)], 0.006)


# ================================================================ takip radarı (sağ ön)
RC = (-1.146, 2.380, 1.920)
RR_ = 0.510


def _dd():
    """Radar yatağının açı örnekleri (tepeden sapma, derece): sınırın dik kıvrıldığı yerde sık."""
    return [0, 10, 20, 28, 36, 43, 49, 54, 58.5, 62.5, 65.5, 68.2, 70.5, 71.7, 72.8, 75, 79, 84, 90, 99, 108, 117, 126, 136, 142, 148, 158, 169]


def grip(g, p0, p1, h, lvl=1):
    """Kapağın dış kenarındaki kıvrık tutamak: dışta blok, yukarı çıkıp içe kıvrılan boru."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    k = 1 if d.z > 0 else -1
    with g.lvl(lvl):
        box(g, (p0.x + 0.006, p0.y - 0.006, p0.z), (0.046, 0.046, 0.048), bev=0.006)
        tube(g, rounded([p0, Vector((p0.x + 0.002, h - 0.012, p0.z + k * 0.004)), Vector((p0.x - 0.022, h, p0.z + k * 0.024)), Vector((p1.x + 0.020, h, p1.z - k * 0.022)), Vector((p1.x + 0.002, h - 0.020, p1.z)), p1], 0.022), 0.0095, None, PAINT, n=6)
        K.cyl(g, (p1.x, p1.y + 0.003, p1.z), 0.018, 0.008, 'y', None, PAINT, n=8, lvl=2)


def _tab(T, d):
    for (d0, z0), (d1, z1) in zip(T, T[1:]):
        if d <= d1:
            return z0 + (z1 - z0) * (d - d0) / (d1 - d0)
    return T[-1][1]


def _zb(a):
    """Kılıfın arka sınırı: tepeden sapma açısına göre; iki yanda simetrik S eğrisi (görsel 1'den ölçüldü)."""
    d = abs(((math.degrees(a) - 90 + 180) % 360) - 180)
    return _tab([(0, 1.445), (18, 1.450), (25.4, 1.463), (36.9, 1.485), (51.2, 1.539), (62.5, 1.616), (68.2, 1.690), (70.5, 1.762), (71.7, 1.834), (72.8, 1.905), (75, 1.977),
                 (79.1, 2.030), (84.1, 2.066), (92, 2.080), (180, 2.075)], d)


def _zr(a):
    """Yatağın arka kenarı: dış yanda öne kayar (taret duvarından tambura açılan eğik geçiş), iç yanda duvara dayanır."""
    d = ((math.degrees(a) - 90 + 180) % 360) - 180             # + : dış yan (-x)
    if d <= 0:
        return 1.325
    return _tab([(0, 1.325), (22.7, 1.327), (34.5, 1.382), (45, 1.435), (55, 1.477), (66.8, 1.500), (75.4, 1.510), (107, 1.507), (136, 1.488), (142, 1.421), (148, 1.351), (180, 1.330)], d)


def _rr(z, off=0.0):
    R = RR_ + off
    return R if z <= RC[2] else math.sqrt(max(0.0, R * R - (z - RC[2]) ** 2))


def radar(g):
    """Küresel kılıf (yarım küre ve silindir) ile onu yandan ve alttan saran yeşil yatak; yanda muylu kapağı levhası."""
    D = _dd()
    A = [math.radians(v) for v in [90 - d for d in D[:0:-1]] + [90] + [90 + d for d in D[1:]] + [270]]
    n = len(A)
    cx, cy, cz = RC
    P = lambda a, z, off=0.0: (cx + _rr(z, off) * math.cos(a), cy + _rr(z, off) * math.sin(a), z)  # noqa: E731
    outw = lambda c: (c.x - cx, c.y - cy, max(0.0, c.z - cz))  # noqa: E731
    # kılıf: sınırdan tepeye halkalar
    zmax = cz + RR_
    fr = (0.0, 0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.80, 0.88, 0.945, 0.985)
    bm = bmesh.new()
    rows = []
    for t in fr:
        row = []
        for a in A:
            z0 = _zb(a) - 0.02
            s0 = z0 if z0 < cz else cz + RR_ * math.asin(min(1.0, (z0 - cz) / RR_))      # küre üzerinde eşit açı, silindirde eşit boy
            s1 = cz + RR_ * math.pi / 2
            s_ = s0 + (s1 - s0) * t
            z = s_ if s_ < cz else cz + RR_ * math.sin((s_ - cz) / RR_)
            row.append(bm.verts.new(P(a, z)))
        rows.append(row)
    tip = bm.verts.new((cx, cy, zmax))
    for R0, R1 in zip(rows, rows[1:]):
        for i in range(n):
            bm.faces.new((R0[i], R0[(i + 1) % n], R1[(i + 1) % n], R1[i]))
    for i in range(n):
        bm.faces.new((rows[-1][i], rows[-1][(i + 1) % n], tip))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(Vector(outw(f.calc_center_median()))) < 0:
            f.normal_flip()
    g.put(bm, COVER_C, PAINT)
    # yatak: arka duvardan sınıra (kılıftan 14 mm dışta), kenarında dudak
    zr, off = 1.345, 0.014
    bm = bmesh.new()
    R0, R1 = [[bm.verts.new(P(a, z, off)) for a, z in zip(A, Z)] for Z in ([_zr(a) for a in A], [_zb(a) for a in A])]
    for i in range(n):
        f = bm.faces.new((R0[i], R0[(i + 1) % n], R1[(i + 1) % n], R1[i]))
        f.normal_update()
        if f.normal.dot(Vector(outw(f.calc_center_median()))) < 0:
            f.normal_flip()
    g.put(bm)
    rim = [Vector(P(a, _zb(a) + 0.002, off - 0.003)) for a in A]
    with g.lvl(1):
        for q in range(7):                     # dudak: kılıfın sınırında yuvarlak fitil
            i0, i1 = q * n // 7, (q + 1) * n // 7
            tube(g, [tuple(rim[i % n]) for i in range(i0, i1 + 1)], 0.010, 0x5B5B46, PAINT, n=6, caps=False)
    # yatağın arkası: taretin yanından taşan dik levha
    dis = [math.radians(90 + d) for d in D if d <= 170]      # üstte tavana, altta duvarın alt köşesine dek (arkadan içinden zemin görünmesin)

    def duvar(a):                              # taretin ön kenarı: radar ekseninden çıkan ışınla kesişimi
        c, s_ = math.cos(a), math.sin(a)
        t = []
        t.append((-XF - cx) / c)               # öne çıkık levha
        k = (YT - YFC) / (XF - XC)             # pah doğrusu: y = YT + k (x + XC)
        if abs(s_ - k * c) > 1e-6:
            t.append((YT + k * (cx + XC) - cy) / (s_ - k * c))
        t = [v for v in t if v > 0]
        r = min(t)
        if cy + r * s_ < YFA:                  # levhanın altı: dar duvar
            r = min((-XW - cx) / c, 0.60)
            if cy + r * s_ > YFA:
                r = (YFA - cy) / s_
            if cy + r * s_ < 1.885:
                r = (1.885 - cy) / s_
        return (cx + r * c, cy + r * s_, 1.315)
    strip(g, [duvar(a) for a in dis], [P(a, _zr(a), off) for a in dis], lambda c: (c.x - cx, c.y - cy, -0.6))
    # taret duvarıyla yatak arasındaki geçiş
    F(g, [(XR, YT, 1.315), (-XC, YT, 1.315), (-1.10, 2.890, 1.40), (XR - 0.02, 2.886, 1.40)], out=(0, 1, 0.3))
    F(g, [(XR, 1.885, 1.315), (-XW, 1.885, 1.315), (-1.30, 1.905, 1.42), (XR - 0.03, 1.905, 1.42)], out=(0, -1, 0.1), lvl=1)
    prism(g, [(XR, 1.885), (XR, 2.88), (XR - 0.16, 2.72), (XR - 0.085, 2.38), (XR - 0.16, 2.03)], 1.315, 1.47, 'xy')
    zk, yk = 1.47, 2.5894                      # duvar parçasının önünden başlar (aynı düzlemde iki yüz kalmasın)
    F(g, [(XR, yk, zk), (XR, 2.20, zk), (XR, 2.20, 1.900), (XR, 2.56, 1.900)], out=(1, 0, 0))
    F(g, [(XR, 2.20, zk), (XR, 2.20, 1.900), (XR - 0.07, 2.24, 1.900), (XR - 0.07, 2.24, zk)], out=(0, -1, 0), lvl=1)
    F(g, [(XR, 2.56, 1.900), (XR, yk, zk), (XR - 0.10, yk, zk), (XR - 0.09, 2.56, 1.900)], out=(0, 1, 0), lvl=1)
    F(g, [(XR, 2.56, 1.900), (XR, 2.20, 1.900), (XR - 0.07, 2.24, 1.900), (XR - 0.07, 2.52, 1.900)], out=(0, 0, 1), lvl=1)
    with g.lvl(1):                             # küçük köşe kutusu (beşiğin yanında) ve tepedeki halkalı saplama
        dbox(g, XR - 0.088, XR - 0.004, YT - 0.03, YT + 0.016, 1.335, 1.415, bev=0.004)
        torus(g, (-1.095, 2.930, 1.390), (1, 0, 0), 0.0185, 0.0050, LATCH_C, STEEL, n=12, m=5)
        K.cyl(g, (-1.095, 2.904, 1.390), 0.008, 0.026, 'y', None, PAINT, n=6)
    # yan levha: muylu kapağı ve kol
    xp = -1.664
    pc, pr = (1.919, 2.375), 0.136
    a0, a1 = math.radians(90), math.radians(-52)
    arc = [(pc[0] + pr * math.cos(a0 + (a1 - a0) * k / 8), pc[1] + pr * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(9)]
    O = [(1.505, 2.511)] + arc + [(1.505, 1.995)]
    F(g, [(xp, y, z) for z, y in O], out=(-1, 0, 0))
    e = O + [O[0]]
    strip(g, [(xp, y, z) for z, y in e], [(xp + 0.055 + 0.25 * max(0.0, abs(y - 2.38) - 0.10), y, z) for z, y in e], lambda c: (0, c.y - 2.30, c.z - 1.70))
    lathe(g, (xp, pc[1], pc[0]), (-1, 0, 0), [(0.126, 0.0), (0.124, 0.006), (0.112, 0.007), (0.110, 0.003), (0.0, 0.004)], n=24, lvl=1)
    # mandallar (kılıfı tutan)
    with g.lvl(1):
        for dg in (157, 223, 242, 23, 318):
            a = math.radians(dg)
            M = basis(P(a, _zb(a), off), (math.cos(a), math.sin(a), 0.0), (0, 0, 1))
            box(g, (0, 0.0, 0.010), (0.036, 0.060, 0.014), None, PAINT, M=M)
            box(g, (0, 0.022, 0.020), (0.020, 0.030, 0.010), M=M, lvl=2)


# ================================================================ nişangâh (sol ön)
def sight(g):
    """Sol öndeki açık siper: dışta ve arkada zırh levhası, içinde önü düz kesik silindir başlık ve mavi pencereli çerçevesi."""
    xo, xt, xi = 1.475, 1.459, 1.010
    # eğik arka duvar: önü, dışarı taşan parçanın arkası ve üst kenarı
    N = [(xi, 2.300), (xt, 2.317), (xt, 2.849), (1.2338, 2.849), (XC, YT), (xi, YT)]
    F(g, [(x, y, zp(y)) for x, y in N], out=(0, 0.46, 1))
    N = [(xl_(1.29), 2.300), (xo, 2.317), (xo, 2.849), (1.2338, 2.849), (XF, YFC), (XF, YFA), (xl_(1.26), YFA)]
    F(g, [(x, y, zp(y) - 0.014) for x, y in N], out=(0, -0.46, -1))
    quad(g, [(1.2338, 2.849, zp(2.849)), (xo, 2.849, zp(2.849)), (xo, 2.849, zp(2.849) - 0.014), (1.2338, 2.849, zp(2.849) - 0.014)], (0, 1, 0), lvl=1)
    # dış siper levhası: iki yüzü ve kenarı
    Q = [(1.306 - 0.014, 2.317), (1.030 - 0.014, 2.849), (1.660, 2.847), (1.720, 2.804), (1.772, 2.678), (1.968, 2.300), (1.306 - 0.014, 2.300)]
    F(g, [(xo, y, z) for z, y in Q], out=(1, 0, 0))
    F(g, [(xt, y, z) for z, y in Q], out=(-1, 0, 0))
    e = Q + [Q[0]]
    strip(g, [(xo, y, z) for z, y in e], [(xt, y, z) for z, y in e], lambda c: (0, c.y - 2.56, c.z - 1.47), lvl=1)
    # taban, altı ve ön kenarı; L zırhının arkasındaki iç duvar
    xe = xl_(1.65)
    F(g, [(xi, 2.300, zp(2.300)), (xt, 2.314, zp(2.314)), (xt, 2.314, 1.965), (xi, 2.300, 1.955)], out=(0, 1, 0))
    F(g, [(xe - 0.03, 2.290, 1.300), (xo, 2.296, 1.294), (xo, 2.296, 1.968), (xe - 0.03, 2.290, 1.962)], out=(0, -1, 0))
    F(g, [(xe, 2.290, 1.965), (xo, 2.296, 1.967), (xo, 2.314, 1.967), (xe, 2.306, 1.963)], out=(0, 0, 1), lvl=1)
    F(g, [(xi, 2.300, 1.955), (xi, YT, 1.870), (xi, YT, zp(YT)), (xi, 2.300, zp(2.300))], out=(1, 0, 0))
    with g.lvl(1):                             # tabandaki 12 mm sac ve duvarın düşey dikişi
        dbox(g, xe - 0.055, xt, 2.306, 2.320, 1.335, 1.948)
        weld(g, [(1.160, 2.312, zp(2.312) + 0.001), (1.160, 2.895, zp(2.895) + 0.001)], 0.0045)
        weld(g, [(xi + 0.002, 2.303, 1.94), (xi + 0.002, 2.303, 1.33)], 0.0055)
    # başlık: mili x boyunca silindir, önü çerçeve düzleminde kesik
    yc, zc, R = 2.565, 1.680, 0.190
    zf = lambda y: 1.846 - (y - 2.441) * 0.1726  # noqa: E731
    arc = [(zc + R * math.cos(math.radians(a)), yc + R * math.sin(math.radians(a))) for a in [85 + 234 * k / 18 for k in range(19)]]
    for x0, x1, yt in ((1.085, 1.212, 2.736), (1.212, 1.435, 2.777)):
        ol = [(zf(2.441), 2.441), (zf(yt), yt)] + [p for p in arc if p[1] < yt + 0.02 or p[0] < zc]
        prism(DropIf(g, lambda n, c: n.z > 0.9), ol, x0, x1, 'zy')
    with g.lvl(1):
        lathe2(g, (0, 2.575, zc), (1, 0, 0), [(0.220, xi + 0.002), (0.220, xi + 0.052), (0.206, xi + 0.056), (0.200, xi + 0.060), (0.196, 1.086)], None, PAINT, n=32, ns=4, split=(0, 1))
    with g.lvl(2):
        nut_ring(g, (xi + 0.056, 2.575, zc), (1, 0, 0), 0.212, 14, 0.012)
    # çerçeve levhası: sol üst köşesi alçak; yuvarlak köşeli pencere
    th = 0.012
    O = [(1.083, 2.439), (1.437, 2.439), (1.437, 2.779), (1.226, 2.776), (1.207, 2.738), (1.083, 2.738)]
    win = rrect(1.101, 2.462, 1.402, 2.720, 0.060, 5)
    F(g, [(x, y, zf(y) + th) for x, y in O], holes=[[(x, y, zf(y) + th) for x, y in win]], out=(0, 0.17, 1))
    e, w = O + [O[0]], win + [win[0]]
    strip(g, [(x, y, zf(y) + th) for x, y in e], [(x, y, zf(y) - 0.002) for x, y in e], lambda c: (c.x - 1.26, c.y - 2.60, 0), lvl=1)
    strip(g, [(x, y, zf(y) + th) for x, y in w], [(x, y, zf(y) - 0.004) for x, y in w], lambda c: (1.25 - c.x, 2.59 - c.y, 0), lvl=1)
    F(g, [(x, y, zf(y) - 0.004) for x, y in win], out=(0, 0.17, 1), col=GLASS_B, cls=GLASS)
    with g.lvl(2):
        for x, y in ((1.420, 2.460), (1.420, 2.590), (1.420, 2.755), (1.250, 2.748), (1.092, 2.60), (1.095, 2.455)):
            nut(g, (x, y, zf(y) + th), (0, 0.17, 1), 0.011)
    # başlığın altındaki karanlık boşluk ve ayağı, dış yatak, kablo
    with g.lvl(1):
        boxr(g, 1.125, 1.405, 2.302, 2.425, 1.545, 1.775, IN_C, BLACK)
        boxr(g, 1.436, xt, 2.480, 2.650, 1.600, 1.760)
        tube(g, rounded([(1.055, 2.325, 1.44), (1.055, 2.40, 1.37), (1.055, 2.60, 1.245), (1.055, 2.70, 1.14)], 0.05), 0.012, WIRE_C, RUBBER, n=6)


# ================================================================ tavan
def hinge_bar(g, c, u, L, d, dbl=False, al=0.115, dy=0.0, fy=0.045, n_=(0, 1, 0)):
    """Kapak menteşesi: yeşil boru, bilezikler, uçlarda delikli disk; kapağın üstüne yatan kollar, çatıya inen kısa ayaklar.
    d: kapağa doğru yön; dy: kolun ucunda inme; fy: borunun çatıdan yüksekliği."""
    c, u, d = Vector(c), Vector(u).normalized(), Vector(d).normalized()
    a, b = c - u * L / 2, c + u * L / 2
    r = 0.029
    with g.lvl(1):
        M_, L_ = K.look(a, b)
        pr = [(0.0, -0.0135), (r - 0.001, -0.0135), (r + 0.007, -0.0075), (r + 0.007, 0.0005), (r, 0.0065)]
        for t in ((0.15, 0.80) if not dbl else (0.07, 0.34, 0.66, 0.93)):
            pr += [(r, t * L_ - 0.0085), (r + 0.0045, t * L_ - 0.0040), (r + 0.0045, t * L_ + 0.0040), (r, t * L_ + 0.0085)]
        pr += [(r, L_ - 0.0065), (r + 0.007, L_ - 0.0005), (r + 0.007, L_ + 0.0075), (r - 0.001, L_ + 0.0135), (0.0, L_ + 0.0135)]
        lathe(g, (0, 0, 0), 'z', pr, None, PAINT, n=12, M=M_)
        for t in ((0.055, 0.945) if not dbl else (0.20, 0.80)):     # kapağa uzanan kollar (uçlarda)
            for o in ((-0.016, 0.016) if dbl else (0.0,)):
                p = a.lerp(b, t) + u * o
                w = 0.006 if dbl else 0.013
                q0, q1 = p + Vector((0, 0.010, 0)), p + d * al + Vector((0, dy, 0))
                h = 0.012 if dbl else 0.007
                V = [q0 - u * w - Vector((0, h, 0)), q0 + u * w - Vector((0, h, 0)), q1 + u * w - Vector((0, h, 0)), q1 - u * w - Vector((0, h, 0))]
                hexa(g, [tuple(v) for v in V] + [tuple(v + Vector((0, 2 * h, 0))) for v in V], None, PAINT)
    with g.lvl(2):
        for t in (0.05, 0.20, 0.80, 0.95):     # çatıya inen ayaklar
            p = a.lerp(b, t)
            M = basis(p - d * 0.022 - Vector((0, fy / 2, 0)), u, (0, 1, 0))
            box(DropIf(g, lambda n, c: abs(n.y) > 0.9), (0, 0, 0), (0.040, fy, 0.009), M=M)
        for e in (-1, 1):                      # diskteki üç delik
            p = c + u * (e * (L / 2 + 0.0135))
            v = Vector((0, 1, 0))
            w_ = u.cross(v)
            for k in range(3):
                t = 2 * math.pi * k / 3 + 0.5
                o = p + (v * math.sin(t) + w_ * math.cos(t)) * 0.018
                quad(g, [tuple(o + (v * math.sin(j * math.pi / 3) + w_ * math.cos(j * math.pi / 3)) * 0.006) for j in range(6)], tuple(u * e), IN_C, BLACK)


def handle(g, c, u, n, L=0.10, h=0.045, r=0.0065, lvl=1):
    staple(g, c, u, n, L, h, r, lvl=lvl)


def stud(g, x, y, z, big=True, lvl=1):
    """Kaldırma saplaması (kalın gövde, önünde açık renkli sürgü yatağı, üstünde yuvarlak başlı pim) ya da iki kulaklı küçük kilit."""
    with g.lvl(lvl):
        if big:
            lathe(g, (x, y, z), 'y', [(0.027, 0.0), (0.0265, 0.006), (0.0200, 0.008), (0.0200, 0.108), (0.0175, 0.112), (0.0125, 0.113), (0.0125, 0.140), (0.009, 0.150), (0.0, 0.153)], None, PAINT, n=12)
            boxr(Drop(g, (0, 0, -1)), x - 0.021, x + 0.021, y + 0.018, y + 0.104, z + 0.004, z + 0.031, LATCH_C, STEEL, bev=0.003)
            with g.lvl(2):
                quad(g, [(x + 0.012 * math.cos(t), y + 0.040 + 0.012 * math.sin(t), z + 0.0313) for t in [2 * math.pi * k / 8 for k in range(8)]], (0, 0, 1), IN_C, BLACK)
        else:
            dbox(g, x - 0.030, x + 0.030, y, y + 0.007, z - 0.022, z + 0.022)
            tube(g, [(x, y + 0.006, z), (x, y + 0.060, z), (x + 0.002, y + 0.086, z - 0.003), (x + 0.010, y + 0.096, z - 0.012)], 0.0062, None, PAINT, n=6)
            for e in (-1, 1):
                K.cyl(g, (x + e * 0.019, y + 0.016, z), 0.0115, 0.013, 'x', None, PAINT, n=8)


def periscope(g, x, y, z, yaw_, w=0.155, hood=True):
    """Kapak çevresindeki alçak periskop bloğu: cam ileri (yaw ile döner)."""
    with g.at(Tr(x, y, z) @ Ry(yaw_)):
        hexa(DropIf(g, lambda n, c: n.y < -0.9), [(-w / 2, -0.03, -0.034), (w / 2, -0.03, -0.034), (w / 2, -0.03, 0.036), (-w / 2, -0.03, 0.036),
                                                  (-w / 2 + 0.006, 0.046, -0.026), (w / 2 - 0.006, 0.046, -0.026), (w / 2 - 0.006, 0.046, 0.022), (-w / 2 + 0.006, 0.046, 0.022)], bev=0.005)
        with g.lvl(1):
            quad(g, [(-w / 2 + 0.014, 0.000, 0.0318), (w / 2 - 0.014, 0.000, 0.0318), (w / 2 - 0.016, 0.036, 0.0252), (-w / 2 + 0.016, 0.036, 0.0252)], (0, 0.2, 1), GLASS_P, GLASS)
            hexa(g, [(-w / 2 - 0.004, 0.042, -0.034), (w / 2 + 0.004, 0.042, -0.034), (w / 2 + 0.004, 0.040, 0.038), (-w / 2 - 0.004, 0.040, 0.038),
                     (-w / 2 - 0.004, 0.050, -0.034), (w / 2 + 0.004, 0.050, -0.034), (w / 2 + 0.004, 0.047, 0.038), (-w / 2 - 0.004, 0.047, 0.038)])


def yplat(x):
    return 3.095 - max(0.0, x - 0.227) * 0.145


def roof(g):
    """Orta platform ve iki mürettebat kapağı, periskoplar, yan uzun kapaklar."""
    zr = -1.440
    xa, xb = -0.600, 0.690
    A_, B_ = (xa, 2.962, ZB), (xb, 2.930, ZB)
    T0, T1, E = (xa, 3.095, -0.205), (0.227, 3.095, -0.205), (xb, yplat(xb), -0.245)
    F(g, [A_, B_, T1, T0], out=(0, 1, 0.4))
    F(g, [B_, E, T1], out=(0.3, 1, 0.3))
    F(g, [T0, T1, (0.227, 3.095, zr), (xa, 3.095, zr)], out=(0, 1, 0))
    F(g, [T1, E, (xb, yplat(xb), zr), (0.227, 3.095, zr)], out=(0.14, 1, 0))
    F(g, [A_, B_, (xb, YT, ZB), (xa, YT, ZB)], out=(0, 0, 1))
    F(g, [A_, T0, (xa, 3.095, zr), (xa, YT, zr), (xa, YT, ZB)], out=(-1, 0, 0))
    F(g, [B_, E, (xb, yplat(xb), zr), (xb, YT, zr), (xb, YT, ZB)], out=(1, 0, 0))
    F(g, [(xa, 3.095, zr), (0.227, 3.095, zr), (xb, yplat(xb), zr), (xb, YT, zr - 0.10), (xa, YT, zr - 0.10)], out=(0, 0.3, -1))
    # kapaklar: yassı oval, kenarlı
    for cx, cz, hx, hz, tilt in ((-0.234, -0.880, 0.285, 0.262, 0.0), (0.455, -0.800, 0.205, 0.300, -0.145)):
        y = yplat(cx)
        with g.at(Tr(cx, y, cz) @ Rz(tilt)):
            n = 32
            sup = lambda a, e=2.6: (abs(math.cos(a)) ** (2 / e) * (1 if math.cos(a) > 0 else -1), abs(math.sin(a)) ** (2 / e) * (1 if math.sin(a) > 0 else -1))  # noqa: E731
            pts = [sup(2 * math.pi * k / n) for k in range(n)]
            ring_ = lambda k, h: [(x * hx * k, h, z * hz * k) for x, z in pts]  # noqa: E731
            frustum(g, ring_(1.13, 0.0), ring_(1.06, 0.020), cap=False, lvl=1, flat=False)
            F(g, ring_(1.06, 0.020), holes=[ring_(0.985, 0.020)], out=(0, 1, 0), lvl=1)
            frustum(g, ring_(0.975, 0.006), ring_(0.945, 0.034), cap=False, lvl=1, flat=False)
            frustum(g, ring_(0.945, 0.034), ring_(0.70, 0.046), cap=True, flat=False)
    # periskoplar
    for x, z, a in ((-0.264, -0.420, 0.0), (0.045, -0.480, 0.72), (0.150, -0.860, 1.52), (0.045, -1.180, 2.35), (-0.277, -1.270, math.pi), (-0.575, -0.500, -0.75), (-0.565, -0.760, -1.5)):
        periscope(g, x, yplat(x), z, a)
    with g.at(Tr(0.516, yplat(0.516), -0.385) @ Rz(-0.145)):
        periscope(g, 0, 0, 0, 0.0, 0.185)
    # kapak menteşeleri (çapraz)
    hinge_bar(g, (-0.585, 3.150, -1.055), (0.80, 0, -0.60), 0.215, (0.60, 0.0, 0.80), True, 0.215, -0.012, 0.050)
    hinge_bar(g, (0.560, 3.108, -1.215), (0.90, -0.1, 0.44), 0.215, (-0.44, 0.0, 0.90), True, 0.205, -0.004, 0.055)
    # yan uzun kapaklar
    for s in sides(g):
        left = s > 0
        x0, x1 = (0.717, 1.165) if left else (0.735, 1.150)
        z0, zj = (0.425, -0.368) if left else (0.600, -0.338)
        bz = lambda x: (0.0 if left else 0.045 * (x1 - x) / (x1 - x0))  # noqa: E731  (sağda çapraz birleşim)
        # ön kapak: düz sac, çevresi pahlı
        b = [(x0, YT, z0), (x1, YT, z0), (x1, YT, zj), (x0, YT, zj - bz(x0))]
        t = [(x0 + 0.005, 2.950, z0 - 0.020), (x1 - 0.022, 2.950, z0 - 0.020), (x1 - 0.022, 2.983, zj + 0.018), (x0 + 0.005, 2.983, zj + 0.018 - bz(x0))]
        frustum(g, b, t)
        # arka kapak: kama biçimli yükselti
        zk, ze = zj - 0.018, -1.345
        b = [(x0, YT, zk - bz(x0)), (x1, YT, zk), (x1, YT, ze), (x0, YT, ze)]
        t = [(x0 + 0.005, 2.956, zk - 0.014 - bz(x0)), (x1 - 0.022, 2.956, zk - 0.014), (x1 - 0.022, 2.935, ze + 0.014), (x0 + 0.005, 2.935, ze + 0.014)]
        frustum(g, b, t)
        b = [(x0 + 0.006, 2.954, -0.625), (x1 - 0.023, 2.954, -0.625), (x1 - 0.023, 2.936, ze + 0.016), (x0 + 0.006, 2.936, ze + 0.016)]
        t = [(x0 + 0.030, 3.058, -0.765), (x1 - 0.100, 3.058, -0.765), (x1 - 0.100, 3.058, -1.150), (x0 + 0.030, 3.058, -1.150)]
        frustum(g, b, t)
        # menteşeler, köprü kulplar, kıvrık tutamaklar
        hinge_bar(g, ((x0 + x1) / 2, 2.963, z0 + 0.070), (1, 0, 0), 0.245, (0, 0, -1), al=0.135, dy=0.000, fy=0.048)
        hinge_bar(g, ((x0 + x1) / 2 - 0.02, 2.963, ze - 0.062), (1, 0, 0), 0.245, (0, 0, 1), al=0.135, dy=0.012, fy=0.048)
        kx, kz = (1.076, 0.100) if left else (1.000, 0.160)
        staple(g, (kx, 2.962, kz), (1, 0, 0), (0, 1, 0), 0.054, 0.128, 0.0062, lvl=1)
        staple(g, (1.012, 2.990, -0.690), (1, 0, 0), (0, 1, 0), 0.054, 0.120, 0.0062, lvl=1)
        grip(g, (x1 + 0.014, 2.950, -0.180), (1.073, 2.968, -0.285), 3.072)
        grip(g, (x1 + 0.006, 2.950, -0.712), (1.073, 2.985, -0.620), 3.072)
        # saplamalar ve tavan cıvataları
        stud(g, 0.856 if left else 0.860, YT, 1.090 if left else 1.258)
        stud(g, 1.062 if left else 0.985, YT, 1.030 if left else 1.150, big=False)
        with g.lvl(2):
            for z in (0.62, 0.05, -0.50, -1.05, -1.60):
                nut(g, (1.137 if z < 0.1 else 1.12, YT - 0.004, z), (0.5, 1, 0), 0.018)


def rear_boxes(g):
    """Tavanın arkasındaki kama biçimli iki kutu (arka ve dış kenarı taşar)."""
    for s in sides(g):
        xi = 0.365 if s > 0 else 0.235
        b = [(xi, 2.914, -1.515), (1.250, 2.914, -1.515), (1.288, 2.924, -1.600), (1.226, 2.946, -2.262), (xi, 2.946, -2.262)]
        t = [(xi + 0.004, 3.079, -1.845), (1.150, 3.079, -1.845), (1.150, 3.079, -1.845), (1.118, 3.079, -2.190), (xi + 0.004, 3.079, -2.190)]
        frustum(g, b, t)
        F(g, [(xi, 2.946, -2.262), (1.226, 2.946, -2.262), (1.205, 2.890, -2.190), (xi, 2.890, -2.190)], out=(0, -1, 0))
        F(g, [(XC - 0.02, 2.908, -1.515), (1.250, 2.914, -1.515), (1.288, 2.924, -1.600), (1.226, 2.946, -2.262), (XC - 0.02, 2.908, -2.19)], out=(0.2, -1, 0), lvl=1)
        staple(g, (0.728 if s > 0 else 0.570, 3.012, -2.226), (1, 0, 0), (0, 0.48, -0.88), 0.150, 0.034, 0.0075)
        staple(g, (1.213, 2.998, -1.853), (0, 0, 1), (0.77, 0.64, 0), 0.145, 0.042, 0.0085)
        stud(g, 1.008, 3.079, -2.082, big=False)
        # kutu ile boyun yuvası arasındaki küçük bloklar
        x0, x1 = (0.212, 0.356) if s > 0 else (0.120, 0.230)
        dbox(g, x0, x1, YT, YT + 0.055, -2.186, -1.968, lvl=1)
        dbox(g, x0, x1, YT, YT + 0.032, -1.952, -1.600, lvl=1)


def dome(g):
    """Arama radarı: boyun (yuvadan yükselen C kesit), altlık, kelepçeli etek, mantar kubbe."""
    cx, cz = 0.054, -1.777
    x0, x1 = -0.110, 0.206
    boxr(DropIf(g, lambda n, c: abs(n.y) > 0.9), x0, x1, 2.759, 3.266, -1.917, -1.496, bev=0.010)
    F(g, [(x0 + 0.008, 2.759, -1.912), (x1 - 0.008, 2.759, -1.912), (x1 - 0.008, 2.759, -1.50), (x0 + 0.008, 2.759, -1.50)], out=(0, -1, 0), lvl=1)
    # altlık: alt kenarları pahlı kutu
    col = [(-1.425, 3.425), (-1.425, 3.285), (-1.458, 3.260), (-1.985, 3.260), (-2.030, 3.288), (-2.030, 3.425)]
    prism(Drop(g, (0, 1, 0)), col, -0.142, 0.233, 'zy', bev=0.010)
    with g.lvl(1):
        boxr(g, 0.030, 0.080, 2.700, 2.775, -1.940, -1.905)
        dbox(g, -0.08, 0.19, YT, 3.00, -1.498, -1.425, down=((0, -1, 0), (0, 0, -1)))
        for y in (2.98, 3.20):
            boxr(g, x0 - 0.007, x1 + 0.007, y - 0.012, y + 0.012, -1.924, -1.489)
    # etek ve kubbe
    sk = 0x3B4030
    lathe2(g, (cx, 0, cz), 'y', [(0.16, 3.365), (0.31, 3.400), (0.515, 3.458)], sk, PAINT, n=40, ns=5, split=())
    lathe2(g, (cx, 0, cz), 'y', [(0.515, 3.458), (0.520, 3.465), (0.520, 3.525), (0.523, 3.529), (0.521, 3.535), (0.510, 3.537)], sk, PAINT, n=40, ns=5, split=())
    lathe(g, (cx, 0, cz), 'y', [(0.510, 3.530), (0.514, 3.600), (0.511, 3.690), (0.498, 3.770), (0.471, 3.850), (0.431, 3.925), (0.381, 3.975), (0.321, 4.002), (0.191, 4.012), (0.0, 4.014)],
          COVER_C, PAINT, n=40)
    with g.lvl(1):
        for k in range(18):
            a = 2 * math.pi * (k + 0.5) / 18
            M = basis((cx + 0.5195 * math.cos(a), 3.495, cz + 0.5195 * math.sin(a)), (math.cos(a), 0, math.sin(a)), (0, 1, 0))
            box(Drop(g, tuple(g.wdir(tuple(-v for v in (math.cos(a), 0, math.sin(a)))))), (0, 0.012, 0.005), (0.026, 0.076, 0.012), sk, PAINT, M=M)
            box(g, (0, -0.018, 0.0125), (0.030, 0.020, 0.008), sk, PAINT, M=M, lvl=2)


def baskets(g):
    """Arka levhadaki iki tel sepet: üst raydan ve ikinci raydan inen ince çubuklar, altta duvara dönen uçlar."""
    R1, R2 = 0.0070, 0.0066
    zf, zc, zw = -2.595, -2.428, -2.253
    col = 0x454A38
    for sg, xo, xf, mids, xi in ((1, 1.064, 0.920, (0.764,), 0.608), (-1, 1.080, 0.937, (0.638, 0.817), 0.502)):
        plan = lambda y: [(sg * xo, y, zw), (sg * xo, y, zc), (sg * xf, y, zf), (sg * xi, y, zf), (sg * xi, y, zw)]  # noqa: E731
        rod(g, rounded(plan(2.795), 0.015), R1 + 0.0015, (0, 1, 0), col, PAINT)
        with g.lvl(1):
            for y in (2.564, 2.431, 2.298):
                rod(g, rounded(plan(y), 0.015), R1, (0, 1, 0), col, PAINT)
            # dikmeler: üst raydan ya da ikinci raydan inip altta duvara döner
            xd, zd = (xo + xf) / 2 + 0.008, (zc + zf) / 2
            L = [(sg * xo, zc, 2.795), (sg * xf, zf, 2.795), (sg * xi, zf, 2.795), (sg * xd, zd, 2.564)] + [(sg * x, zf, 2.564) for x in mids]
            for x, z, top in L:
                e = min(0.085, (zw - z) * 0.45)
                rod(g, rounded([(x, top, z - 0.004), (x, 2.262, z - 0.004), (x, 2.191, z + e), (x, 2.191, zw)], 0.03), R2, (1, 0, 0), col, PAINT)
            rod(g, [(sg * (xf + 0.06), 2.191, zf + 0.13), (sg * xi, 2.191, zf + 0.13)], R2, (0, 1, 0), col, PAINT)
        with g.lvl(2):
            for x in (xo, xi):
                for y in (2.795, 2.564, 2.431, 2.298):
                    tomb(g, (sg * x, y, -2.2552), (0, 0, -1), 0.0190, 0.0130, 0.0055, 8)


def inset(P, e):
    """Basit çokgenin içe kaydırılmış hâli (saat yönünün tersi sıralı)."""
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    Q = []
    n = len(P)
    for i in range(n):
        p0, p1, p2 = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n])
        d0, d1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = (Vector((-d.y, d.x)) * (1 if a > 0 else -1) for d in (d0, d1))
        m = (n0 + n1)
        m = m / max(0.25, m.dot(n0))
        Q.append(tuple(p1 + m * e))
    return Q


def jerrycan(g, s):
    """Tek bidon ve askısı: önde eğik omuzda dolum kapağı, üstte oyuğun üstünden geçen üç tutamak, yanda X oluğu, kayış, uçları kavisli raf."""
    x0, x1 = 1.306, 1.450
    zf, zr, y0 = -1.524, -1.889, 2.105
    with g.at(Sc(s, 1, 1)):
        ol = [(zf, y0), (zf, 2.480), (-1.652, 2.568), (-1.676, 2.574), (-1.712, 2.534), (-1.756, 2.534), (-1.836, 2.574), (-1.858, 2.574), (-1.882, 2.560), (zr, 2.530), (zr, y0)]
        ol = fillet(ol, [0.02, 0.03, 0, 0, 0, 0, 0, 0, 0, 0, 0.02], 2)[::-1]
        e = 0.020
        R = [(x0, inset(ol, e)), (x0 + 0.3 * e, inset(ol, 0.3 * e)), (x0 + e, ol), (x1 - e, ol), (x1 - 0.3 * e, inset(ol, 0.3 * e)), (x1, inset(ol, e))]
        bm = bmesh.new()
        V = [[bm.verts.new((x, y, z)) for z, y in L] for x, L in R]
        n = len(ol)
        c_ = [Vector((0, sum(p[1] for p in ol) / n, sum(p[0] for p in ol) / n))]
        for A, B in zip(V, V[1:]):
            for i in range(n):
                bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.faces.ensure_lookup_table()
        k = max(bm.faces, key=lambda f: f.calc_center_median().y)
        if k.normal.y < 0:
            bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        g.put(bm, CAN_C, PAINT)
        F(g, [(x0, y, z) for z, y in R[0][1]], out=(-1, 0, 0), col=CAN_C, lvl=1)
        # dış yüz: X biçimli oluk
        zc, yc, w = -1.710, 2.292, 0.0125
        X = []
        for k in range(4):
            a = math.atan2(0.106, 0.097) if k % 2 == 0 else math.pi - math.atan2(0.106, 0.097)
            a += math.pi * (k // 2)
            u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
            tip = u * 0.144
            X += [tip - v * w - u * 0.008, tip - v * w * 0.4, tip + v * w * 0.4, tip + v * w - u * 0.008]
            a2 = [math.atan2(0.106, 0.097), math.pi - math.atan2(0.106, 0.097)][(k + 1) % 2] + math.pi * ((k + 1) // 2 % 2)
            half = ((a2 - a) % (2 * math.pi)) / 2
            X.append(Vector((math.cos(a + half), math.sin(a + half))) * (w / math.sin(half)))
        X = [(zc + p.x, yc + p.y) for p in X]
        F(g, [(x1, y, z) for z, y in R[5][1]], holes=[[(x1, y, z) for z, y in X]], out=(1, 0, 0), col=CAN_C)
        F(g, [(x1 - 0.006, y, z) for z, y in X], out=(1, 0, 0), col=0x3E4223)
        e_ = X + [X[0]]
        ctr = lambda c: (0, yc - c.y, zc - c.z)  # noqa: E731
        strip(g, [(x1, y, z) for z, y in e_], [(x1 - 0.006, y, z) for z, y in e_], ctr, CAN_C, PAINT, lvl=2)
        xm = (x0 + x1) / 2
        with g.lvl(1):
            # çepeçevre dikiş (üst kısmın altında) ve uç yüzlerdeki düşey dikiş
            sm = rrect(x0 - 0.002, zr - 0.002, x1 + 0.002, zf + 0.002, 0.022, 3)
            rod(g, [(x, 2.474, z) for x, z in sm] + [(sm[0][0], 2.474, sm[0][1])], 0.0030, (0, 1, 0), 0x35381F, PAINT)
            for z in (zr - 0.0005, zf + 0.0005):
                tube(g, [(xm, 2.470, z), (xm, y0 + 0.02, z)], 0.0030, 0x35381F, PAINT, n=4, caps=False, lvl=2)
            for dx in (-0.046, 0.0, 0.046):
                rod(g, rounded([(xm + dx, 2.545, -1.656), (xm + dx, 2.577, -1.676), (xm + dx, 2.577, -1.846), (xm + dx, 2.540, -1.868)], 0.02), 0.0088, (1, 0, 0), CAN_C, PAINT)
            n_ = Vector((0, 0.834, 0.552))
            M = Tr(xm, 2.528, -1.596) @ frame(n_)
            lathe(g, (0, 0, 0), 'z', [(0.041, -0.010), (0.041, 0.010), (0.036, 0.016), (0.024, 0.017), (0.022, 0.012), (0.0, 0.012)], 0x4A4D2C, PAINT, n=14, M=M)
            for a in (0.5, 2.64, 4.3):
                box(g, (0.042 * math.cos(a), 0.042 * math.sin(a), 0.006), (0.024, 0.024, 0.012), 0x4A4D2C, PAINT, M=M, lvl=2)
            # kayış ve toka
            zz = -1.716
            sweep(g, [(XW + 0.004, 2.500, zz), (x0 - 0.004, 2.535, zz), (x0 + 0.02, 2.541, zz), (x1 - 0.022, 2.541, zz), (x1 + 0.004, 2.520, zz), (x1 + 0.005, 2.12, zz), (x1 - 0.01, 2.092, zz)],
                  [(-0.020, -0.0025), (0.020, -0.0025), (0.020, 0.0025), (-0.020, 0.0025)], STRAP_C, RUBBER, up=(0, 0, 1))
            box(g, (x1 + 0.009, 2.300, zz), (0.007, 0.036, 0.050), 0x4A4438, STEEL)
        # raf ve uçlarındaki kavisli yanaklar
        dbox(g, XW, x1 + 0.004, y0 - 0.016, y0 - 0.002, zr - 0.012, zf + 0.012, down=(-1, 0, 0))
        ck = [(XW, y0 - 0.014), (x1 + 0.004, y0 - 0.014), (x1 + 0.004, y0 + 0.022), (x1 - 0.050, y0 + 0.030), (x1 - 0.085, y0 + 0.062), (x1 - 0.125, y0 + 0.108), (XW, y0 + 0.118)]
        for z_ in (zf + 0.004, zr - 0.012):
            prism(g, ck, z_, z_ + 0.008, 'xy', lvl=1)
        boxr(g, XW, x0 + 0.01, 2.480, 2.520, -1.745, -1.685, lvl=1)


def launcher(g):
    """Sağ yandaki sis bombası atar: yelpaze gibi açılan altı kovan (3-2-1), üstte kapak levhası, arkada menteşeli levha ayak."""
    O = (-1.483, 2.624, 0.621)
    RX = Tr(*O) @ Rx(math.radians(-17))
    dr = lambda a: Vector((-math.sin(math.radians(a)), math.cos(math.radians(a))))  # noqa: E731  (x, z)
    sd = lambda a: Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))  # noqa: E731  (sağa: +x)
    b0, b1 = Vector((0.045, 0.119)), Vector((-0.047, -0.091))      # arka kenar doğrusu
    nb = Vector((-(b1 - b0).y, (b1 - b0).x)).normalized()
    R1, ro, rb = 0.285, 0.040, 0.0325

    def rear_hit(p, a):
        d = dr(a)
        t = (b0 - p).dot(nb) / d.dot(nb)
        return p + d * t
    with g.at(RX):
        for y, az in ((0.0, (5, 31, 57)), (-0.074, (18, 44)), (-0.148, (31,))):
            for a in az:
                d = dr(a)
                c = d * R1
                with g.at(basis((c.x, y, c.y), (d.x, 0, d.y), (0, 1, 0))):
                    lathe2(g, (0, 0, 0), 'z', [(ro, -0.200), (ro, 0.0), (rb, 0.0), (rb - 0.001, -0.130)], None, PAINT, n=16, ns=2, split=(0, 1, 2))
                    F(g, [((rb - 0.001) * math.cos(t), (rb - 0.001) * math.sin(t), -0.090) for t in [2 * math.pi * k / 12 for k in range(12)]], out=(0, 0, 1), col=IN_C, cls=BLACK)
            # sıra gövdesi: kovanların arasını dolduran, önü 70 mm geride koyu yüzlü blok
            pr_, pl_ = dr(az[0]) * 0.205 + sd(az[0]) * ro * 0.96, dr(az[-1]) * 0.205 - sd(az[-1]) * ro * 0.96
            ol = [pr_] + [dr((p + q) / 2) * 0.212 for p, q in zip(az, az[1:])] + [pl_, rear_hit(pl_, az[-1]), rear_hit(pr_, az[0])]
            prism(DropIf(g, lambda n, c: False), [tuple(p) for p in ol], y - 0.036, y + 0.036, 'xz')
            for p, q in zip(az, az[1:]):       # kovan ağızları arasındaki alt ve üst dudak
                for yy in (0.0345, -0.0400):
                    L = [dr(p) * 0.20 - sd(p) * 0.012, dr(p) * (R1 - 0.001) - sd(p) * 0.012, dr(q) * (R1 - 0.001) + sd(q) * 0.012, dr(q) * 0.20 + sd(q) * 0.012]
                    prism(g, [tuple(v) for v in L], y + yy, y + yy + 0.0055, 'xz')
                m = (p + q) / 2
                L = [dr(p) * 0.216 - sd(p) * 0.03, dr(q) * 0.216 + sd(q) * 0.03]
                quad(g, [(L[0].x, y - 0.034, L[0].y), (L[1].x, y - 0.034, L[1].y), (L[1].x, y + 0.034, L[1].y), (L[0].x, y + 0.034, L[0].y)], (dr(m).x, 0, dr(m).y), 0x23271A, PAINT, lvl=1)
        # üst kapak levhası
        fan = [Vector((0.018, 0.290)), dr(18) * 0.296, dr(44) * 0.296, dr(57) * 0.287 - sd(57) * 0.044, b1, b0]
        prism(g, [tuple(v) for v in fan], 0.039, 0.050, 'xz')
        # arka levhaya bağlayan pabuçlar ve cıvatalar
        u = (b1 - b0).normalized()
        with g.lvl(1):
            for t in (0.03, 0.19):
                p = b0 + u * t
                box(g, (p.x, -0.030, p.y), (0.036, 0.150, 0.036), M=Tr(0, 0, 0))
        with g.lvl(2):
            for t in (0.03, 0.19):
                for y in (0.018, -0.085):
                    p = b0 + u * t - nb * (0.020 if nb.x < 0 else -0.020)
                    nut(g, (p.x, y, p.y), (abs(nb.x), 0, -abs(nb.y)), 0.020)
    # ayak: duvardan dışa uzanan eğik levha, arkadan kutu kol ve mafsal
    W0, W1 = Vector((-XF, 0.835)), Vector((-1.522, 0.512))
    d = (W1 - W0).normalized()
    nn = Vector((-d.y, d.x))
    L = [W0 - nn * 0.007, W1 - nn * 0.007, W1 + nn * 0.007, W0 + nn * 0.007]
    prism(g, [tuple(v) for v in L], 2.500, 2.668, 'xz')
    A = [Vector((-XF, 0.452)), Vector((-1.512, 0.512)), Vector((-1.506, 0.540)), Vector((-XF, 0.484))]
    prism(g, [tuple(v) for v in A], 2.515, 2.655, 'xz')
    with g.lvl(1):
        K.cyl(g, (-1.518, 2.585, 0.522), 0.021, 0.190, 'y', None, PAINT, n=10)
        dbox(g, -XF - 0.010, -XF, 2.490, 2.680, 0.430, 0.505, down=(1, 0, 0))
        dbox(g, -XF - 0.010, -XF, 2.490, 2.680, 0.800, 0.870, down=(1, 0, 0))
        tube(g, rounded([(-1.470, 2.545, 0.640), (-1.430, 2.470, 0.620), (-1.385, 2.440, 0.600), (-1.348, 2.440, 0.590)], 0.03), 0.010, WIRE_C, RUBBER, n=6)
    with g.lvl(2):
        for z in (0.445, 0.490, 0.815, 0.855):
            for y in (2.505, 2.665):
                nut(g, (-XF - 0.010, y, z), (-1, 0, 0), 0.015)
        for t in (0.25, 0.75):
            p = W0.lerp(W1, t) + nn * 0.007 * (1 if nn.x < 0 else -1)
            for y in (2.525, 2.645):
                nut(g, (p.x, y, p.y), (-abs(nn.x), 0, -abs(nn.y)), 0.017)


def machine_gun(g):
    """Sağ kapağın yanındaki 7,62 mm makineli tüfek (M60): mafsallı ayak, üçgen kundak, namlu, katlı çift ayak, dipçik, mermi kutusu, şerit."""
    x, y = -0.640, 3.418
    BL, ST, PL = 0x222325, STEEL, 0x1C1D1C
    zf = -0.100
    # ayak: çatıda yuva, pim, yatay blok
    lathe(g, (x, 2.945, zf), 'y', [(0.044, 0.0), (0.043, 0.014), (0.031, 0.018), (0.031, 0.118), (0.035, 0.121), (0.035, 0.134), (0.019, 0.137), (0.018, 0.190)], None, PAINT, n=14)
    with g.lvl(1):
        boxr(g, x - 0.036, x + 0.036, 3.137, 3.190, zf - 0.045, zf + 0.060, bev=0.006)
        K.cyl(g, (x, 3.163, zf + 0.040), 0.019, 0.096, 'x', None, PAINT, n=10)
        # kaz boynu: öne aşağı kıvrılan kalın kol, üstünde çatal
        pts = [(x, 3.290, -0.120), (x, 3.262, -0.070), (x, 3.215, -0.045), (x, 3.175, -0.040)]
        tube(g, rounded(pts, 0.03), 0.022, None, PAINT, n=8)
        for sx in (-1, 1):
            prism(g, [(-0.205, 3.376), (-0.035, 3.376), (-0.050, 3.345), (-0.095, 3.272), (-0.135, 3.268), (-0.165, 3.300)], *sorted((x + sx * 0.032, x + sx * 0.040)), 'zy')
        boxr(g, x - 0.032, x + 0.032, 3.262, 3.300, -0.150, -0.085)
    with g.lvl(2):
        for z, yy in ((-0.060, 3.360), (-0.180, 3.360), (-0.115, 3.290)):
            for sx in (-1, 1):
                nut(g, (x + sx * 0.040, yy, z), (sx, 0, 0), 0.016)
        nut_ring(g, (x, 2.959, zf), (0, 1, 0), 0.037, 6, 0.011)
    # gövde: kutu, kapak, besleme
    boxr(g, x - 0.030, x + 0.030, y - 0.042, y + 0.026, -0.370, 0.030, BL, ST, bev=0.006)
    with g.lvl(1):
        boxr(g, x - 0.034, x + 0.034, y + 0.018, y + 0.048, -0.320, -0.040, BL, ST, bev=0.008)
        boxr(g, x - 0.032, x + 0.032, y - 0.022, y - 0.008, -0.365, 0.020, 0x2C2D2F, ST)
        prism(g, [(-0.300, y - 0.040), (-0.258, y - 0.040), (-0.285, y - 0.140), (-0.330, y - 0.136)], x - 0.016, x + 0.016, 'zy', BL, RUBBER, bev=0.005)
        tube(g, [(x, y - 0.042, -0.252), (x, y - 0.088, -0.240), (x, y - 0.088, -0.190), (x, y - 0.042, -0.180)], 0.004, BL, ST, n=5)
        boxr(g, x - 0.034, x + 0.034, y - 0.034, y + 0.018, 0.030, 0.200, PL, RUBBER, bev=0.010)
        with g.lvl(2):
            for k in range(5):                 # el kundağının soğutma yarıkları
                for sx in (-1, 1):
                    K.box(Drop(g, (-sx, 0, 0)), (x + sx * 0.0345, y - 0.006, 0.052 + 0.030 * k), (0.002, 0.026, 0.012), 0x0C0C0C, BLACK)
            K.cyl(g, (x + 0.040, y + 0.004, -0.300), 0.008, 0.050, 'x', BL, ST, n=6)
            boxr(g, x - 0.040, x - 0.030, y - 0.020, y + 0.016, -0.150, -0.060, 0x2C2D2F, ST)
    # dipçik: kalın, aşağı genişleyen
    prism(g, [(-0.370, y + 0.022), (-0.520, y + 0.024), (-0.596, y + 0.038), (-0.604, y - 0.098), (-0.560, y - 0.100), (-0.480, y - 0.046), (-0.370, y - 0.034)], x - 0.022, x + 0.022, 'zy', PL, RUBBER, bev=0.008)
    with g.lvl(2):
        for k in range(6):
            for sx in (-1, 1):
                K.box(Drop(g, (-sx, 0, 0)), (x + sx * 0.0225, y - 0.030 - 0.003 * k, -0.500 - 0.016 * k), (0.002, 0.080 + 0.006 * k, 0.005), 0x111211, RUBBER)
    # namlu, gaz borusu, alev gizleyen, nişangâhlar, katlı çift ayak
    lathe(g, (x, y, 0), 'z', [(0.0, 0.020), (0.0135, 0.020), (0.0125, 0.272), (0.0115, 0.274), (0.0160, 0.284), (0.0160, 0.371), (0.008, 0.377), (0.0, 0.371)], BL, ST, n=10)
    with g.lvl(1):
        K.cyl(g, (x, y - 0.028, 0.235), 0.010, 0.17, 'z', BL, ST, n=8)
        boxr(g, x - 0.014, x + 0.014, y - 0.036, y + 0.014, 0.262, 0.287, BL, ST)
        prism(g, [(0.278, y + 0.012), (0.302, y + 0.012), (0.295, y + 0.093), (0.288, y + 0.093)], x - 0.003, x + 0.003, 'zy', BL, ST)
        boxr(g, x - 0.014, x + 0.014, y + 0.048, y + 0.072, -0.075, -0.058, BL, ST)
        for sx in (-1, 1):
            K.cylp(g, (x + sx * 0.022, y - 0.030, 0.280), (x + sx * 0.026, y - 0.036, 0.075), 0.006, BL, ST, n=6)
            K.cylp(g, (x + sx * 0.022, y - 0.046, 0.272), (x + sx * 0.026, y - 0.050, 0.100), 0.005, BL, ST, n=5, lvl=2)
    # mermi kutusu (iç yanda): koyu sac kutu, yanında köşesi kesik yeşil levha; şerit
    z0, z1, yt, yb_ = -0.190, -0.085, y + 0.028, y - 0.092
    boxr(g, x + 0.075, x + 0.200, yb_, yt, z0, z1, 0x2A2721, PAINT, bev=0.005)
    with g.lvl(1):
        prism(g, [(x + 0.042, yt + 0.006), (x + 0.082, yt - 0.002), (x + 0.132, yb_ + 0.022), (x + 0.132, yb_ - 0.004), (x + 0.042, yb_ - 0.004)], z1 - 0.001, z1 + 0.007, 'xy')
        prism(g, [(x + 0.042, yt + 0.006), (x + 0.082, yt - 0.002), (x + 0.132, yb_ + 0.022), (x + 0.132, yb_ - 0.004), (x + 0.042, yb_ - 0.004)], z0 - 0.007, z0 + 0.001, 'xy')
        boxr(g, x + 0.030, x + 0.048, yb_, yt - 0.02, z0, z1)
        bl = [(x + 0.185, yt + 0.004), (x + 0.150, yt + 0.011), (x + 0.115, yt + 0.012), (x + 0.075, yt + 0.012), (x + 0.040, y + 0.030)]
        P_ = [Vector((a, b, 0)) for a, b in bl]
        n = 12
        for k in range(n):
            t = k / (n - 1) * (len(P_) - 1)
            i = min(int(t), len(P_) - 2)
            p = P_[i].lerp(P_[i + 1], t - i)
            K.cylp(g, (p.x, p.y, -0.170), (p.x, p.y, -0.118), 0.0060, BRASS_C, BRASS, n=6)
            K.cylp(g, (p.x, p.y, -0.118), (p.x, p.y, -0.096), 0.0040, 0x7A4A2C, COPPER, n=5, r2=0.0012)


def mast(g):
    """Sağ arka kutudaki küçük algılayıcı direği: üçgen levha, iki ince tel."""
    x, z = -0.715, -2.061
    y0 = 3.080
    lathe(g, (x, y0, z), 'y', [(0.030, 0.0), (0.028, 0.012), (0.017, 0.018), (0.015, 0.070), (0.0095, 0.078), (0.0085, 0.955), (0.0, 0.957)], 0x2A2D24, PAINT, n=8)
    yp = y0 + 0.955
    tri = [(x, z + 0.128), (x + 0.130, z - 0.100), (x - 0.130, z - 0.100)]           # ucu ileride
    tri = fillet(tri, 0.022, 3)
    prism(g, tri, yp, yp + 0.012, 'xz')
    with g.lvl(1):
        K.cyl(g, (x, yp - 0.014, z + 0.01), 0.022, 0.028, 'y', None, PAINT, n=8)
        for px, pz in ((x + 0.098, z - 0.078), (x - 0.098, z - 0.078)):
            tube(g, [(px, yp, pz), (px * 0.62 + x * 0.38, yp - 0.15, pz * 0.7 + z * 0.3), (x * 0.88 + px * 0.12, yp - 0.34, z - 0.014), (x, yp - 0.46, z - 0.010)], 0.0035, WIRE_C, RUBBER, n=5, caps=False)
    with g.lvl(2):
        for px, pz in ((x + 0.098, z - 0.078), (x - 0.098, z - 0.078), (x, z + 0.090), (x, z - 0.01)):
            nut(g, (px, yp + 0.012, pz), (0, 1, 0), 0.015)


def antenna(g):
    """Tavandaki kırbaç anten: kauçuk dip, ince çubuk."""
    x, z = 0.188, -1.202
    y0 = 3.092
    lathe(g, (x, y0, z), 'y', [(0.042, 0.0), (0.040, 0.014), (0.024, 0.018), (0.024, 0.050), (0.016, 0.054), (0.0225, 0.085), (0.0225, 0.150), (0.012, 0.300), (0.007, 0.318), (0.0, 0.320)], 0x1F201D, RUBBER, n=10)
    tube(g, [(x, y0 + 0.30, z), (x + 0.004, y0 + 1.60, z - 0.01), (x + 0.018, y0 + 2.90, z - 0.045)], 0.0052, WIRE_C, STEEL, n=5, r1=0.0024)
    with g.lvl(2):
        nut_ring(g, (x, y0 + 0.014, z), (0, 1, 0), 0.033, 4, 0.010)


# ================================================================ beşik (yatar) ve namlular
CR = [(1.165, 2.893), (1.945, 2.875), (2.118, 2.446), (2.125, 2.374)]        # kutunun üst ve ön çizgisi (z, y)


def cradle(g):
    """pitch: muylu tamburu (yarığı her açıda kapatır) ve önündeki ortak beşik kutusu."""
    R = 0.500
    hw = 0.552
    q = lambda z, y: (z - PZ, y - PY)  # noqa: E731
    # tambur: çevresi açılara göre dilimli; önü kutunun içinde kalır (atılır), üstünde ince enine kaburgalar
    a0, a1 = math.radians(27), math.radians(352)          # kutunun arka levhasıyla 28,8 derecede buluşur
    n = 54
    arc = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    ro = lambda a: R - 0.004  # noqa: E731
    for i0 in range(0, n, 10):
        A = [(hw - 0.004, R * math.sin(a), R * math.cos(a)) for a in arc[i0:i0 + 11]]
        B = [(-hw + 0.004, y, z) for x, y, z in A]
        strip(g, A, B, lambda c: (0, c.y, c.z))
    for s in (-1, 1):                          # uç halkaları (düzey 0: uzak görünüşte tambura yeterli üçgen payı kalsın)
        lathe2(g, (0, 0, 0), (s, 0, 0), [(R + 0.007, hw - 0.060), (R + 0.007, hw - 0.004), (R - 0.05, hw - 0.004)], None, PAINT, n=48, ns=8, split=(0, 1))
    with g.lvl(2):
        for s in (-1, 1):
            for k in range(40):
                a = 2 * math.pi * k / 40
                nut(g, (s * (hw - 0.032), (R + 0.007) * math.sin(a), (R + 0.007) * math.cos(a)), (0, math.sin(a), math.cos(a)), 0.013)
    # kutu: üst, eğik ön, alın dudağı
    p = [q(*v) for v in CR]
    N = [(0, 1, 0.18), (0, 0.6, 1), (0, 0.15, 1)]
    rows = [[(hw, y, z), (-hw, y, z)] for z, y in p]
    for i in range(3):
        quad(g, [rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]], N[i])
    zb, yl = 1.20 - PZ, -0.030
    # arka yüz (tamburun üstünde, yüksek yatışta görünür) ve yanlar
    yd_ = math.sqrt(R * R - (p[0][0] - 0.012) ** 2)
    quad(g, [(hw, p[0][1], p[0][0]), (-hw, p[0][1], p[0][0]), (-hw, yd_ - 0.02, p[0][0] - 0.012), (hw, yd_ - 0.02, p[0][0] - 0.012)], (0, 0.1, -1))
    for s in (-1, 1):
        side = p + [(p[3][0] - 0.012, yl), (0.49, yl - 0.02), (0.44, 0.24), (p[0][0] - 0.012, yd_ - 0.02)]
        F(g, [(s * hw, y, z) for z, y in side], out=(s, 0, 0))
    # alt: çerçeve ve karanlık iç (topların gövdeleri)
    zf = p[3][0]
    quad(g, [(hw, p[3][1], zf), (-hw, p[3][1], zf), (-hw, yl, zf - 0.012), (hw, yl, zf - 0.012)], (0, 0, 1))
    F(g, [(hw, yl, zf - 0.012), (-hw, yl, zf - 0.012), (-hw, yl - 0.02, 0.49), (hw, yl - 0.02, 0.49)],
      holes=[[(s * 0.13 + GX * s, yl - 0.002, zf - 0.07), (s * -0.12 + GX * s, yl - 0.002, zf - 0.07), (s * -0.12 + GX * s, yl - 0.019, 0.56), (s * 0.13 + GX * s, yl - 0.019, 0.56)] for s in (-1, 1)], out=(0, -1, 0))
    for s in (-1, 1):
        x0, x1 = sorted((s * (GX + 0.13), s * (GX - 0.12)))
        quad(g, [(x0, 0.075, zf - 0.07), (x1, 0.075, zf - 0.07), (x1, 0.075, 0.56), (x0, 0.075, 0.56)], (0, -1, 0), IN_C, BLACK)
        with g.lvl(1):
            # topun gövdesi: kutu, besleme ağzı, namlu kovanı
            boxr(g, s * GX - 0.075, s * GX + 0.075, -0.075, 0.070, 0.50, 1.02, 0x2B2D2B, STEEL, bev=0.008)
            K.cyl(g, (s * GX, 0, 1.19), 0.072, 0.36, 'z', 0x2B2D2B, STEEL, n=14)
            boxr(g, s * GX - 0.10, s * GX + 0.10, -0.060, -0.020, 0.60, 0.80, 0x2B2D2B, STEEL)
        with g.lvl(2):
            for z in (0.56, 0.72, 0.88):
                nut(g, (s * GX + 0.04, -0.075, z), (0, -1, 0), 0.016, col=0x34363A, cls=STEEL)
                nut(g, (s * GX - 0.04, -0.075, z), (0, -1, 0), 0.016, col=0x34363A, cls=STEEL)
    # üst kabartmalar (bükümün üstünden geçen iki yuvarlak köşeli dikdörtgen)
    bend = Vector(p[1])
    d0 = (Vector(p[0]) - bend).normalized()
    d1 = (Vector(p[2]) - bend).normalized()
    n0, n1 = Vector((-d0.y, d0.x)), Vector((d1.y, -d1.x))
    n0 = n0 if n0.y > 0 else -n0
    n1 = n1 if n1.y > 0 else -n1
    with g.lvl(1):
        for s in (-1, 1):                      # bükümden aşağı inen yuvarlak köşeli iki kabartma
            xa, xb = sorted((s * 0.020, s * 0.506))
            Q = [math.radians(15 * k) for k in range(7)]
            U = [(xa, 0.001)] + [(xa + 0.060 - 0.060 * math.cos(q), 0.116 + 0.060 * math.sin(q)) for q in Q] + [(xb - 0.060 + 0.060 * math.sin(q), 0.116 + 0.060 * math.cos(q)) for q in Q] + [(xb, 0.001)]
            pt = lambda x, t, h: (x, (bend + d1 * t + n1 * h).y, (bend + d1 * t + n1 * h).x)  # noqa: E731
            rod(g, [pt(x, t, 0.0028) for x, t in U], 0.0050, (0, n1.y, n1.x), None, PAINT)
            F(g, [pt(x, t, 0.0030) for x, t in U], out=(0, n1.y, n1.x))
        # alın dudağı ve delikli köşebentler
        boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), -hw, hw, p[3][1], p[2][1] - 0.002, p[3][0] - 0.02, p[3][0] + 0.0075, bev=0.002)
        for s in (-1, 1):
            M = basis((s * 0.464, p[2][1] + 0.042 * -d1.y, p[2][0] + 0.042 * -d1.x), (0, n1.y, n1.x), (0, -d1.y, -d1.x))
            box(Drop(g, tuple(-(M.to_3x3() @ Vector((0, 0, 1))))), (0, 0, 0.004), (0.100, 0.073, 0.009), M=M)
            dbox(g, s * 0.464 - 0.050, s * 0.464 + 0.050, p[3][1] + 0.006, p[2][1] - 0.006, p[3][0] + 0.006, p[3][0] + 0.0135, down=(0, 0, -1))
            for e in (-1, 1):
                lathe(g, (s * 0.464 + e * 0.025, p[3][1] + 0.036, p[3][0] + 0.0135), 'z', [(0.0205, 0.0), (0.0200, 0.006), (0.0140, 0.007), (0.0120, 0.002), (0.0, 0.002)], None, PAINT, n=12)
            with g.lvl(2):
                for dx, dy in ((-0.036, -0.022), (0.036, -0.022), (-0.036, 0.024), (0.036, 0.024), (0.0, 0.020)):
                    nut(g, tuple(M @ Vector((dx, dy, 0.0085))), (0, n1.y, n1.x), 0.014, 0.007)
    # namlu çıkışları
    for s in (-1, 1):
        lathe(g, (s * GX, 0, 0), 'z', [(0.078, zf - 0.02), (0.078, zf + 0.012), (0.072, zf + 0.018), (0.064, zf + 0.018), (0.062, zf - 0.02)], None, PAINT, n=18, lvl=1)
    with g.lvl(2):
        for x in (-0.50, -0.17, 0.0, 0.17, 0.50):
            nut(g, (x, p[2][1] - 0.035, zf - 0.004), (0, 0, 1), 0.014)
        for s in (-1, 1):
            for z, y in ((1.24, 2.84), (1.55, 2.79), (1.82, 2.73), (1.98, 2.55), (1.30, 2.48), (1.70, 2.42)):
                a, b = q(z, y)
                nut(g, (s * hw, b, a), (s, 0, 0), 0.015)


def _flutes(g, s, z0, z1, r0, r1, n=10, lvl=1):
    """Namludaki boyuna yivler: koyu ince şeritler (düzey 1)."""
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        ca, sa = math.cos(a), math.sin(a)
        w0, w1 = r0 * 0.20, r1 * 0.20
        P = [(s * GX + (r0 + 0.0006) * ca - w0 * sa, (r0 + 0.0006) * sa + w0 * ca, z0), (s * GX + (r0 + 0.0006) * ca + w0 * sa, (r0 + 0.0006) * sa - w0 * ca, z0),
             (s * GX + (r1 + 0.0006) * ca + w1 * sa, (r1 + 0.0006) * sa - w1 * ca, z1), (s * GX + (r1 + 0.0006) * ca - w1 * sa, (r1 + 0.0006) * sa + w1 * ca, z1)]
        quad(g, P, (ca, sa, 0), 0x17181A, STEEL, lvl=lvl)


def barrels(g):
    """recoil: iki KDA namlusu: yivli gövde, kelepçeler, kalın bilezik, delikli ağız freni ve önünde açık hız ölçme çerçevesi
    (dört lama, iki halka). Boylar görsel 1 ve 6'dan ölçüldü."""
    zz = lambda z: z - PZ  # noqa: E731
    DK = 0x2F3133
    for s in (-1, 1):
        x = s * GX
        C = GUNM_C
        # yivli gövde: sekiz geniş yiv
        prof = [(1.16, 0.0600), (2.20, 0.0545), (2.90, 0.0448), (3.20, 0.0408), (3.60, 0.0372), (4.190, 0.0340)]
        bm = bmesh.new()
        m = 8
        rings = []
        for z, r in prof:
            row = []
            for k in range(m):
                for da, kr in ((-0.28, 1.0), (0.28, 1.0), (0.37, 0.845), (0.63, 0.845)):
                    a = 2 * math.pi * (k + da) / m
                    row.append(bm.verts.new((x + r * kr * math.cos(a), r * kr * math.sin(a), zz(z))))
            rings.append(row)
        n = 4 * m
        for A, B in zip(rings, rings[1:]):
            for k in range(n):
                f = bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
                f.normal_update()
                c = f.calc_center_median()
                if f.normal.dot(c - Vector((x, 0, c.z))) < 0:
                    f.normal_flip()
        Seyrek(g).put(bm, C, STEEL)
        # yiv bitimi, düz kısım, kalın bilezik, delikli fren
        lathe(g, (x, 0, 0), 'z', [(0.0280, zz(4.188)), (0.0340, zz(4.192)), (0.0332, zz(4.268)), (0.0332, zz(4.270)), (0.0372, zz(4.274)), (0.0372, zz(4.408)), (0.0350, zz(4.413)), (0.0295, zz(4.415)),
                                   (0.0290, zz(4.550)), (0.0275, zz(4.553)), (0.0178, zz(4.5535)), (0.0172, zz(4.48))], C, STEEL, n=20)
        lathe(g, (x, 0, zz(4.48)), 'z', [(0.0173, 0.0), (0.0, 0.0)], 0x0A0A0A, BLACK, n=10, lvl=1)
        with g.lvl(2):
            for j in range(5):                  # fren delikleri: şaşırtmalı sıralar
                for k in range(8):
                    a = 2 * math.pi * (k + 0.5 * (j % 2)) / 8 + math.pi / 8
                    with g.at(Tr(x, 0, zz(4.432 + 0.0235 * j)) @ frame((math.cos(a), math.sin(a), 0))):
                        quad(g, [(0.0068 * math.cos(t), 0.0068 * math.sin(t), 0.0299) for t in [2 * math.pi * i / 6 for i in range(6)]], (0, 0, 1), 0x0B0B0B, BLACK)
            lathe(g, (x, 0, 0), 'z', [(0.0378, zz(4.288)), (0.0386, zz(4.290)), (0.0386, zz(4.296)), (0.0378, zz(4.298))], C, STEEL, n=20)
        # kelepçeler: iki boruyu tutan
        xi = s * 0.237
        for z, r, L in ((2.383, 0.0525, 0.058), (3.188, 0.0410, 0.038), (3.958, 0.0352, 0.034)):
            with g.lvl(1):
                K.cyl(g, (x, 0, zz(z)), r + 0.0085, L, 'z', DK, STEEL, n=18, bev=0.002)
                a, b = sorted((x - s * r * 0.7, xi - s * 0.012))
                boxr(g, a, b, -0.011, 0.011, zz(z) - L * 0.36, zz(z) + L * 0.36, DK, STEEL)
                K.cyl(g, (xi, 0, zz(z)), 0.0205, L, 'z', DK, STEEL, n=10)
            with g.lvl(2):
                nut(g, (x + s * (r + 0.0085), 0.0, zz(z)), (s, 0, 0), 0.017, col=STEEL_C, cls=STEEL)
                boxr(g, x - 0.010, x + 0.010, r + 0.004, r + 0.0155, zz(z) - L * 0.42, zz(z) + L * 0.42, DK, STEEL)
                nut(g, (x, r + 0.0155, zz(z)), (0, 1, 0), 0.013, 0.007, col=STEEL_C, cls=STEEL)
        # ince kablo borusu (iç yanda) ve çerçevenin iç lamasına giden kablo
        K.cyl(g, (xi, 0, zz(3.00)), 0.0135, 1.97, 'z', C, STEEL, n=8)
        rb = 0.0605
        with g.lvl(1):
            K.cyl(g, (xi, 0, zz(4.000)), 0.0180, 0.050, 'z', DK, STEEL, n=10)
            tube(g, rounded([(xi, 0, zz(4.02)), (xi, 0.002, zz(4.13)), (xi - s * 0.012, 0.004, zz(4.22)), (xi - s * 0.010, 0.006, zz(4.33)), (x - s * (rb + 0.008), 0.004, zz(4.425))], 0.05), 0.0060, WIRE_C, RUBBER, n=6)
            tube(g, rounded([(xi, 0.0, zz(2.33)), (xi, 0.012, zz(2.27)), (xi + s * 0.01, 0.04, zz(2.20)), (xi + s * 0.01, 0.045, zz(2.10))], 0.03), 0.008, WIRE_C, RUBBER, n=6)
        # hız ölçme çerçevesi: dört yassı lama, frene bağlayan üçer delikli yapraklar, halkaların arkasında kavisli destek
        for k in range(4):
            with g.at(Tr(x, 0, 0) @ Rz(math.pi / 2 * k)):
                ic = (k == 2 and s > 0) or (k == 0 and s < 0)       # iç yan: kalın lama ve kablo kutuları
                w = 0.0115 if ic else 0.0088
                boxr(g, rb - 0.0075, rb + 0.0075, -w, w, zz(4.432), zz(4.911), C, STEEL)
                with g.lvl(1):
                    boxr(g, 0.0285, rb - 0.0070, -0.0034, 0.0034, zz(4.447), zz(4.549), C, STEEL)
                    for z0, L in ((4.838, 0.085), (4.590, 0.050)):  # halkaya inen kavisli destek
                        P = [(zz(z0 + 0.004), 0.046), (zz(z0 - L * 0.22), 0.0475), (zz(z0 - L * 0.60), 0.0515), (zz(z0 - L), 0.0540), (zz(z0 + 0.004), 0.0545)]
                        prism(g, [(r, z) for z, r in P], -w * 0.8, w * 0.8, 'xz', C, STEEL) if False else None
                        quad(g, [(P[0][1], -w, P[0][0]), (P[0][1], w, P[0][0]), (P[1][1], w, P[1][0]), (P[1][1], -w, P[1][0])], (-1, 0, -0.1), C, STEEL)
                        quad(g, [(P[1][1], -w, P[1][0]), (P[1][1], w, P[1][0]), (P[2][1], w, P[2][0]), (P[2][1], -w, P[2][0])], (-1, 0, -0.1), C, STEEL)
                        quad(g, [(P[2][1], -w, P[2][0]), (P[2][1], w, P[2][0]), (P[3][1], w, P[3][0]), (P[3][1], -w, P[3][0])], (-1, 0, -0.1), C, STEEL)
                        for e in (-1, 1):
                            poly(g, [[(r, e * w, z) for z, r in P]], (0, e, 0), C, STEEL)
                    for z in (4.440, 4.668, 4.900):                 # lamadaki enine kulaklar
                        boxr(g, rb - 0.0100, rb + 0.0105, -0.0155, 0.0155, zz(z) - 0.0055, zz(z) + 0.0055, C, STEEL)
                    if ic:
                        for z in (4.585, 4.845):
                            boxr(g, rb + 0.0070, rb + 0.0200, -0.0115, 0.0115, zz(z) - 0.030, zz(z) + 0.030, DK, STEEL, bev=0.002)
                with g.lvl(2):
                    for z in (4.465, 4.498, 4.531):                 # yapraklardaki delikler
                        for e in (-1, 1):
                            quad(g, [(0.0415 + 0.0048 * math.cos(t), e * 0.0036, zz(z) + 0.0048 * math.sin(t)) for t in [2 * math.pi * i / 6 for i in range(6)]], (0, e, 0), 0x0B0B0B, BLACK)
                    if ic:
                        for z in (4.565, 4.605, 4.825, 4.865):
                            nut(g, (rb + 0.0200, 0.0, zz(z)), (1, 0, 0), 0.009, 0.004, col=STEEL_C, cls=STEEL)
        for z0, z1 in ((4.590, 4.664), (4.838, 4.911)):
            lathe2(g, (x, 0, 0), 'z', [(0.0370, zz(z0)), (0.0505, zz(z0) + 0.0005), (0.0525, zz(z0) + 0.003), (0.0525, zz(z1) - 0.003), (0.0505, zz(z1) - 0.0005), (0.0370, zz(z1))], DK, STEEL, n=20, ns=5, split=(2,), closed=True)


# ================================================================ kurulum
def _bolts():
    """Zırh cıvataları (konum, dışa yön, yarıçap): boya kancası çevrelerini ve akıntılarını işler."""
    B = []
    for s in (1, -1):
        B += [((s * XW, y, z), (s, 0, 0), 0.030) for z in (-0.026, -0.660, -1.310) for y in (2.770, 2.005)]
        B += [((s * XW, 2.185, z), (s, 0, 0), 0.046) for z in (-0.100, -0.750, -1.387)]
        B += [((s * XF, y, z), (s, 0, 0), 0.030) for z, y in (((0.946, 2.530), (1.079, 2.436), (0.232, 2.709), (0.225, 2.441)) if s > 0 else ((0.234, 2.698), (0.233, 2.431), (0.956, 2.521), (1.098, 2.426)))]
    B += [((x, y, -2.255), (0, 0, -1), 0.027) for x, y in ((0.313, 2.786), (0.309, 2.654), (0.350, 2.434), (-0.201, 2.789), (-0.203, 2.660), (-0.220, 2.437), (1.010, 2.040), (-1.028, 2.046), (0.585, 2.743))]
    B += [((x, y, za(y)), (0, 0.176, 0.984), 0.030) for x, y in ((0.865, 2.760), (0.765, 2.530), (0.700, 1.960), (0.880, 2.330), (0.875, 2.215), (1.090, 2.060))]
    return B


def kenar_temizle(P):
    """Pişirmenin ada dışına taşırdığı pikseller komşu iki adanın ortalamasıdır; sınıf numarası da ortalanır (boya 1 ile cam 9 arası
    pirinç ya da bakır olur) ve ada kenarlarında turuncu, parlak noktalar bırakır. Ağda bulunmayan (sınıf, renk) çiftleri en yakın
    gerçek pikselin sınıfını ve rengini alır."""
    import numpy as np
    g = sys._getframe(2).f_globals.get('g')
    if g is None:
        return
    cls, C = P.cls, P.C
    ok = ~P.cover
    for c_, h in sorted({(int(c), int(h)) for c, h in zip(g.fcls, g.fcol)}):
        ok |= (cls == c_) & np.all(np.abs(C - P.lin_hex(h)) < 0.0005, axis=-1)
    bad = ~ok & (P.pat == 0)
    ok &= P.cover
    N = cls.size
    src = np.arange(N, dtype=np.int64).reshape(cls.shape)
    n0 = int(bad.sum())
    for _ in range(10):
        new = np.zeros_like(bad)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = bad & ~new & np.roll(ok, d, ax)
            src[m] = np.roll(src, d, ax)[m]
            new |= m
        ok |= new
        bad &= ~new
        if not new.any():
            break
    m = src != np.arange(N).reshape(cls.shape)
    cls[m] = cls.ravel()[src[m]]
    C[m] = C.reshape(-1, 3)[src[m]]
    print('KENAR temizligi', n0, 'piksel, kalan', int(bad.sum()), flush=True)


def kapali(P, m, r=1, esik=0.08):
    """İçi boş kapakların ve kutuların altı: uzun erimli gölge sıfır, kısa erimli değil; unhide_ao onları kapalı saymıyordu. Çevresiyle
    birlikte kapalı olan dokuların iki gölgesi de sıfırlanır, sonra unhide_ao açık komşudan doldurur. Yakın görünüşte görünmezler."""
    import numpy as np
    cov = np.asarray(P.cover, bool)

    def topla(a):
        for ax in (0, 1):
            s = np.zeros_like(a)
            for d in range(-r, r + 1):
                s += np.roll(a, d, ax)
            a = s
        return a
    w = topla(cov.astype(np.float32))
    ort = topla(np.where(cov, P.AO, 0).astype(np.float32)) / np.maximum(w, 1)
    ic = cov & m & (ort < esik)
    P.AO[ic] = 0
    P.AOS[ic] = 0
    print('KAPALI doku', int(ic.sum()), flush=True)


def paint(P):
    """Güneşte solmuş zeytin yeşili: üst yüzler açık boz, yanlar koyu; levha ve kapak kenarlarında düzensiz ince kum rengi aşınma; zırh
    cıvatalarının çevresinde açık hale ve altında kahverengi akıntı; yanlarda uzun yatay çizikler; radar kılıfları kahveye çalan koyu
    gri, yarı parlak; gövdenin altı, paletler ve tekerler topraklı. Kaynak: kullanıcının altı görseli (arac/ref/xm246)."""
    import numpy as np
    import _sovpalet as SP
    from falcon import unhide_ao, drop_rims
    K_ = P.K
    f, L, mix = P.fbm, P.lin_hex, P.mix
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    cov = P.cover
    kenar_temizle(P)
    C = P.C.copy()
    C0 = P.C.copy()                            # işaret renkleri boyamadan önceki köşe renginden tanınır
    near = lambda h: np.all(np.abs(C0 - L(h)) < 0.0004, axis=-1)  # noqa: E731
    # az görünen parçalar dokuda az yer tutsun diye cam sınıfıyla kuruldu (_m48.Seyrek): gerçek sınıfları renginden geri verilir
    sey = cov & (P.cls == K_.GLASS) & ~(near(GLASS_B) | near(GLASS_P) | near(H.LAMP) | near(0x2A3840) | near(H.RED_C) | near(0x8C8674))
    P.cls[sey] = K_.PAINT
    P.cls[sey & (near(H.RUBBER_T) | near(H.UZAK_L))] = K_.RUBBER
    P.cls[sey & (near(STEEL_C) | near(H.STL_C) | near(GUNM_C))] = K_.STEEL
    C[cov & near(GLASS_B)] = L(0x45465A) * 0.9 + L(0x5A5560) * 0.1          # nişangâh camı: koyu, soluk, mora çalan mavi gri (görsel 5 ve 6)
    C[cov & near(H.LAMP)] = L(0xA2A39C)
    br = cov & (P.cls == K_.BRASS)              # mermi şeridi: donuk pirinç (parlak metal, dokuda komşu küçük adalara altın nokta olarak sızıyordu)
    C[br] = L(0x7C6339)[None] * (0.75 + 0.5 * P.hi[br])[:, None]
    P.cls[br] = K_.EARTH
    PT = {k: cov & (P.pid == P.PID[k]) for k in ('base', 'yaw', 'pitch', 'recoil')}
    base, yaw, pit_ = PT['base'], PT['yaw'], PT['pitch']
    pnt = P.cls == K_.PAINT
    H_, G = P.H.copy(), P.GL.copy()
    sat = lambda v: np.clip(v, 0, 1)  # noqa: E731
    edge = sys._getframe(1).f_globals.get('edge')             # koşucunun keskin kenar haritası (8 mm'lik pah kuşağı)
    edge = np.zeros_like(P.AO) if edge is None else edge

    def put(ii, col, a):
        """C[ii] ← col, a payında (col tek renk ya da nokta başına)."""
        a = np.broadcast_to(np.asarray(sat(a), np.float32), (len(ii[0]),))[:, None]
        C[ii] = C[ii] * (1 - a) + col * a

    def at(m):
        ii = np.nonzero(m)
        return ii, x[ii], y[ii], z[ii]

    def shade(h, ii, lo=0.8, d=0.4):
        return L(h)[None] * (lo + d * P.hi[ii])[:, None]

    # ---- orta ve uzak görünüş: kapakların, sacların ve çubukların altı çevresi gibi boyanır
    solid = ~np.isin(P.cls, [K_.BLACK, K_.GLASS, K_.DIAL])
    govde = (base & ((y > 1.40) | (np.abs(x) < 1.13))) | yaw | pit_
    # top yarığının iki duvarı: duran beşiğin gölgesi, namlu kalkınca duvarda kara dikdörtgen olarak görünüyordu
    yar = yaw & (np.abs(np.abs(x) - 0.565) < 0.045) & (nx * np.sign(x) < -0.7) & (z > 0.20) & (z < 1.95) & (y > 1.80)
    P.AO[yar] = np.maximum(P.AO, 0.26 + 0.30 * sat((y - 1.95) / 0.95))[yar]
    P.AOS[yar] = np.maximum(P.AOS, 0.74)[yar]
    kapali(P, solid & govde & (ny > -0.3) & ~near(H.LOUVRE_C) & ~yar)
    unhide_ao(P, solid & govde & ~yar)
    uz = cov & (near(H.UZAK_C) | near(H.UZAK_L))                 # tekerlerin yalnız uzakta görünen kaba diski ve iç lastiği
    P.AO[uz], P.AOS[uz] = 0.66, 0.84

    # ---- paletler ve tekerler önce ayrılır, gövde boyası onlara değmez
    conv = edge * sat((P.AOS - 0.58) / 0.2)
    body = cov & pnt & (near(BOYA) | near(0x3B4030) | near(0x30372A) | near(0x2A2D24))

    # ---- boya: özgün yeşil altta; görünen ton solmuş boz zeytin, üst yüzlerde açık
    ii, a, b, c = at(body)
    up = sat((ny[ii] - 0.25) / 0.6)
    m1 = f(a * 0.9 + 3.1, b * 0.9 + 1.2, c * 0.9 + 7.4, 3)
    m2 = f(a * 4.3 + 5.2, b * 4.3 + 0.7, c * 4.3 + 2.9, 3)
    ao = sat((0.92 - P.AO[ii]) / 0.5)
    low_ = sat((1.40 - b) / 0.35)
    fa = 0.25 + 0.42 * (m1 - 0.5) + 0.34 * (m2 - 0.5) + 0.02 * up - 0.24 * ao - 0.16 * low_
    put(ii, L(FADE_C)[None] * (0.95 + 0.10 * P.n2[ii])[:, None], np.clip(fa, 0.04, 0.80))
    put(ii, L(TOP_C)[None] * (0.94 + 0.12 * P.n2[ii])[:, None], 0.15 * up * sat(0.30 + 1.0 * m2 + 0.5 * (m1 - 0.5)) * (1 - 0.8 * ao))
    m3 = f(a * 2.1 + 1.9, b * 2.1 + 6.6, c * 2.1 + 0.8, 4)
    put(ii, shade(0x333424, ii), 0.20 * sat((m3 - 0.52) / 0.15) * (0.5 + m2))
    m4 = f(a * 3.3 + 7.3, b * 3.3 + 2.8, c * 3.3 + 4.9, 4)
    put(ii, shade(0x646349, ii, 0.9, 0.2), 0.08 * sat((m4 - 0.55) / 0.12))
    C[ii] *= 0.95
    G[ii] += 0.06 + 0.06 * (m2 - 0.5) - 0.03 * up

    # ---- dik yüzler: 1–3 cm'lik belirsiz akıntı, üst kenardan inen kısa damla izleri
    side = body & (np.abs(ny) < 0.93) & (y > 1.35)
    ii, a, b, c = at(side)
    n_ = np.stack([nx[ii], ny[ii], nz[ii]], -1)
    h_ = np.hypot(n_[:, 0], n_[:, 2]) + 1e-6
    u = (a * n_[:, 2] - c * n_[:, 0]) / h_
    q = np.round(n_[:, 0] * 4) * 13.7 + np.round(n_[:, 2] * 4) * 7.3 + np.round(n_[:, 1] * 4) * 3.1
    w = sat((0.93 - np.abs(n_[:, 1])) / 0.12)
    s1 = f(u * 24 + q, b * 0.55 + q * 0.3, q * 1.7, 2)
    s2 = f(u * 47 + 3.3 + q, b * 0.8 + 5.1, q * 0.9, 2)
    c1 = f(u * 3.1 + 1.7 + q, b * 1.6 + 2.2, q, 2)
    st = np.maximum(sat((s1 - 0.58) / 0.08), 0.7 * sat((s2 - 0.60) / 0.08)) * sat((c1 - 0.38) / 0.2) * w
    lt = sat((0.40 - s1) / 0.06) * sat((c1 - 0.48) / 0.2) * w
    C[ii] = C[ii] * (1 - 0.075 * st + 0.055 * lt)[:, None]
    yt_ = np.where(np.abs(n_[:, 0]) > 0.45, YCH, YT)
    Ld = 0.05 + 0.34 * sat((f(u * 7 + q, q * 0.3, q + 1.0, 2) - 0.35) / 0.4) ** 1.5
    dr = sat((s2 - 0.48) / 0.10) * sat(1 - (yt_ - b) / Ld) ** 0.6 * (b < yt_) * yaw[ii]
    put(ii, shade(0x3D3A2C, ii), 0.20 * dr)
    # seyrek boya atığı benekleri
    cl = f(u * 2.0 + q, b * 2.6 + q * 0.7 + 4.0, q * 1.3, 3)
    d2 = f(a * 46 + 2, b * 46 + 5, c * 46 + 8, 2) + 0.8 * cl
    t0, t1 = np.quantile(d2, 0.9985), np.quantile(d2, 0.9965)
    put(ii, shade(0x78725A, ii), 0.14 * ((d2 > t1) & (d2 <= t0)))
    put(ii, shade(0x39342A, ii), 0.42 * (d2 > t0))

    # ---- kuytuda kir ve toz: donanımın, menteşenin, kulpun, mandalın dibi
    ii, a, b, c = at(body & ((y > 1.38) | (z > 1.9)))
    g1, g2 = sat((0.92 - P.AOS[ii]) / 0.45), sat((0.90 - P.AO[ii]) / 0.45)
    n = f(a * 8 + 1.2, b * 8 + 3.4, c * 8 + 5.6, 3)
    put(ii, shade(0x58482F, ii), 0.42 * g1 * sat((n - 0.36) / 0.25) * (0.45 + 0.55 * sat((ny[ii] + 0.2) / 0.8)))
    put(ii, shade(0x2A251B, ii), 0.55 * sat(1.3 * g1 * g1 + 0.35 * g2) * (0.40 + 1.2 * sat((0.62 - n) / 0.4)))

    def leke(m, d_, w_, k_, col, seed=0.0):
        """Uzaklık alanı d_ (dizi) çevresinde w_ yarıçaplı, düzensiz kenarlı leke."""
        jj = np.nonzero(m & (d_ < w_ * 1.5))
        if len(jj[0]):
            n_ = f(x[jj] * 13 + seed, y[jj] * 13 + 2 * seed, z[jj] * 13 + 1.7, 3)
            put(jj, shade(col, jj), k_ * sat(1.35 - d_[jj] / w_ * (0.65 + 0.9 * n_)) * (0.45 + 0.8 * n_))

    def runs(m, ax, lst, col=0x6A5B41):
        """Dik yüzde akıntılar: (yatay konum, üst uç, boy, en, güç)."""
        jj = np.nonzero(m)
        if not len(jj[0]):
            return
        a_, b_ = ax[jj], y[jj]
        for k_, (a0, b0, ln, w_, g__) in enumerate(lst):
            sel = np.nonzero((np.abs(a_ - a0) < w_ * 1.6) & (b_ < b0) & (b_ > b0 - ln))[0]
            if not len(sel):
                continue
            t = (b0 - b_[sel]) / ln
            wob = f(b_[sel] * 9 + k_ * 2.3, np.full(len(sel), k_ * 1.1), np.full(len(sel), 0.7), 2)
            fib = f(a_[sel] * 70 + k_, b_[sel] * 1.2, np.full(len(sel), 2.2), 2)
            hw = w_ * (1 - 0.5 * t) * (0.6 + 0.8 * wob)
            I_ = (jj[0][sel], jj[1][sel])
            put(I_, shade(col, I_), g__ * (1 - t) ** 0.8 * sat(1.3 - np.abs(a_[sel] - a0) / hw) * (0.45 + 0.9 * fib))

    # ---- zırh cıvataları: koyu pul, çevresinde ovulmuş açık halka, altında kahverengi akıntı
    rs = np.random.RandomState(246)
    yi = np.nonzero(yaw & pnt)
    Y3 = np.stack([x[yi], y[yi], z[yi]], -1)
    for p, n0, r0 in _bolts():
        v = Y3 - np.array(p, np.float32)
        sel = np.nonzero(np.max(np.abs(v), axis=1) < r0 + 0.07)[0]
        v = v[sel]
        h = np.abs(v @ np.array(n0, np.float32))
        r_ = np.linalg.norm(v, axis=1)
        ok = h < 0.022
        sel, r_ = sel[ok], r_[ok]
        I_ = (yi[0][sel], yi[1][sel])
        n = f(x[I_] * 24 + p[2], y[I_] * 24 + p[0], z[I_] * 24, 3)
        put(I_, shade(0x33301F, I_), 0.42 * (r_ < r0 * 0.98))
        ring = np.exp(-((r_ - r0 * 1.10) / (0.0045 + 0.006 * n)) ** 2)
        put(I_, shade(0x8A7F61, I_), 0.66 * ring * sat((n - 0.34) / 0.20))
        put(I_, shade(0x5C4930, I_), 0.34 * sat(1.5 - (r_ - r0) / (0.012 + 0.022 * n)) * (r_ > r0) * sat((n - 0.34) / 0.3))
    for (m_, ax, k_) in ((yaw & pnt & (nx > 0.6), z, 1), (yaw & pnt & (nx < -0.6), z, -1), (yaw & pnt & (nz < -0.6), x, -2), (yaw & pnt & (nz > 0.6), x, 2)):
        lst = []
        for p, n0, r0 in _bolts():
            if (abs(k_) == 1 and n0[0] * k_ > 0.5) or (k_ == -2 and n0[2] < -0.5) or (k_ == 2 and n0[2] > 0.5):
                h0 = p[2] if abs(k_) == 1 else p[0]
                for _ in range(1 + rs.randint(0, 2)):
                    lst.append((h0 + rs.uniform(-0.014, 0.014), p[1] - r0 * 0.8, rs.uniform(0.08, 0.34), rs.uniform(0.006, 0.014), rs.uniform(0.14, 0.34)))
        runs(m_, ax, lst, 0x66543A)
        # kenarlardan ve kulplardan inen seyrek akıntılar
        lst = [(rs.uniform(-2.15, 1.25) if abs(k_) == 1 else rs.uniform(-1.15, 1.15), rs.uniform(2.55, 2.82), rs.uniform(0.15, 0.55), rs.uniform(0.005, 0.013), rs.uniform(0.07, 0.17)) for _ in range(16)]
        runs(m_, ax, lst[:9], 0x6A5C42)
        runs(m_, ax, lst[9:], 0x35301F)

    # ---- yanlarda uzun yatay çizikler (dal ve tel sürtmesi)
    for s in (1, -1):
        sd_ = np.nonzero(yaw & pnt & (nx * s > 0.9) & (np.abs(x) > 1.20) & (np.abs(x) < 1.36))
        a_, b_ = z[sd_], y[sd_]
        for k in range(34):
            z0, y0, ln = rs.uniform(-2.15, 1.15), rs.choice([rs.uniform(1.84, 2.34), rs.uniform(2.34, 2.80)], p=[0.72, 0.28]), rs.uniform(0.06, 0.55)
            sl, cv = rs.uniform(-0.09, 0.09), rs.uniform(-0.05, 0.05)
            t = (a_ - z0) / ln
            dist = np.abs(b_ - y0 - (sl * t + cv * t * t) * ln)
            sel = np.nonzero((t > 0) & (t < 1) & (dist < 0.0072))[0]
            if len(sel):
                I_ = (sd_[0][sel], sd_[1][sel])
                v = f(t[sel] * ln * 30 + k * 3.1, np.full(len(sel), k * 1.7), np.full(len(sel), s * 2.0 + 5), 2)
                put(I_, shade(0x8D8870 if k % 4 else 0x34302A, I_), (0.48 if k % 4 else 0.34) * sat((v - 0.34) / 0.12) * sat(1.6 - dist[sel] / 0.0062))

    # ---- kaynak ve pas: arka köşe pahı, arka levhanın ortasındaki dikiş, boynun eşiği
    ii, a, b, c = at(yaw & pnt & (np.abs(np.abs(x) - XW) < 0.02) & (z < -2.170) & (z > -2.215) & (y < 2.84))
    n = f(a * 9, b * 9 + 2.2, c * 30, 3)
    put(ii, shade(0x54402C, ii), 0.60 * sat((n - 0.40) / 0.2))
    leke(yaw & pnt & (nz < -0.6), np.abs(x - 0.047) + np.maximum(0, y - 2.41) * 3, 0.016, 0.60, 0x4E3A27, 2.0)
    leke(yaw & pnt & (nz < -0.6), np.hypot(np.maximum(np.abs(x - 0.047) - 0.15, 0), np.maximum(y - 2.40, 0) + np.maximum(2.36 - y, 0) * 0.6), 0.050, 0.40, 0x4A3B29, 3.0)

    # ---- kenarlar: düzensiz, ince, kum rengi aşınma (altında koyu kenarlı çelik)
    ii, a, b, c = at(cov & pnt & (base | yaw | pit_) & (conv > 0.15) & ((y > 1.36) | (z > 2.3) | (z < -3.9)))
    e = conv[ii]
    n1 = f(a * 19 + 1.3, b * 19 + 4.1, c * 19 + 2.7, 3)
    n0 = f(a * 2.6 + 8.3, b * 2.6 + 1.1, c * 2.6 + 6.7, 2)
    hi = P.hi[ii]
    tur = np.where(yaw[ii] | pit_[ii], 1.0, 0.85)
    q = e * (0.45 + 1.0 * n1) * (0.50 + 0.85 * sat((n0 - 0.28) / 0.35)) * tur
    put(ii, shade(0x857B5E, ii, 0.84, 0.32), 0.80 * sat((q - 0.45) / 0.20))
    put(ii, shade(0xA0957A, ii, 0.84, 0.32), 0.62 * sat((q - 0.90) / 0.18))
    n2_ = f(a * 31 + 2.9, b * 31 + 7.3, c * 31 + 5.1, 2)             # kenarda küçük pas lekeleri
    put(ii, shade(0x5A3F28, ii), 0.62 * sat((e - 0.35) / 0.3) * sat((n2_ - 0.60) / 0.07) * tur)
    stl = (q > 1.04) & (hi > 0.52)
    put(ii, shade(0x6B6454, ii), 0.75 * stl)
    G[ii] += 0.10 * sat((q - 0.60) / 0.3)

    # ---- radar kılıfları: kahveye çalan koyu gri, yarı parlak; tozlu tepe, ince açık çizikler
    rad = cov & near(COVER_C)
    ii, a, b, c = at(rad)
    n = f(a * 1.3 + 2.2, b * 1.3 + 0.9, c * 1.3 + 4.4, 2)
    cc = L(0x4C4638)[None] * (0.965 + 0.07 * n)[:, None]                  # tek düze; çok geniş ve belli belirsiz ton
    cc = cc * (1 - 0.10 * sat((0.88 - P.AO[ii]) / 0.4))[:, None]
    C[ii] = cc
    v3 = np.stack([a, b, c], -1)
    for k in range(20):                        # çok seyrek küçük nokta ve kısa ince çizik (dokuda en çok bir iki piksel)
        ball = k % 2 == 0
        o = np.array(RC if ball else (0.054, 3.62, -1.777))
        d = rs.normal(size=3)
        d[1] = abs(d[1]) * (1 if not ball else rs.choice([1, -0.3]))
        if ball:
            d[2] = abs(d[2])
        d /= np.linalg.norm(d)
        w_ = v3 - (o + d * 0.51).astype(np.float32)
        w_ = v3 - v3[np.argmin(np.einsum('ij,ij->i', w_, w_))]              # kılıfın yüzündeki en yakın nokta
        if k < 10:
            sel = np.nonzero(np.einsum('ij,ij->i', w_, w_) < rs.uniform(0.0030, 0.0062) ** 2)[0]
            put((ii[0][sel], ii[1][sel]), L(0x7E7558 if k % 3 else 0x26221A)[None], 0.20)
        else:
            tt = np.cross(d, rs.normal(size=3))
            tt /= np.linalg.norm(tt)
            bb = np.cross(d, tt)
            s_, h_ = w_ @ tt.astype(np.float32), w_ @ bb.astype(np.float32)
            ln = rs.uniform(0.04, 0.22)
            near_ = np.einsum('ij,ij->i', w_, w_) < 0.09
            hd = np.abs(h_ - s_ * s_ * rs.uniform(-0.6, 0.6))
            sel = np.nonzero(near_ & (np.abs(s_) < ln / 2) & (hd < 0.0070))[0]
            put((ii[0][sel], ii[1][sel]), L(0x82795F)[None], 0.24 * sat(1.5 - hd[sel] / 0.0060))
    if len(ii[0]):                             # koşucunun toprak gürültüsü geri alınır
        C[ii] = C[ii] / np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)[:, None]
    P.cls[ii] = K_.EARTH
    G[ii] = 0.58 + 0.04 * (n - 0.5)
    ii, a, b, c = at(cov & near(0x5B5B46))
    n = f(a * 15 + 1.2, b * 15 + 3.9, c * 15 + 2.4, 3)
    put(ii, shade(FADE_C, ii), 0.8)
    put(ii, shade(0x9A9073, ii), 0.85 * sat((n - 0.36) / 0.16))

    # ---- boyun yuvasının eğik tabanı, yay çubukları, sepetler
    ii, a, b, c = at(cov & (near(0x2C3326) | near(0x262C21)))
    n = f(a * 9 + 1.2, b * 9 + 3.9, c * 9 + 2.4, 3)
    put(ii, shade(0x53523F, ii), 0.15 + 0.45 * sat((n - 0.46) / 0.2))
    ii, a, b, c = at(cov & (near(0x454A38) | near(0x6E6C58)))
    n = f(a * 11 + 1.2, b * 11 + 3.9, c * 11 + 2.4, 3)
    put(ii, shade(FADE_C, ii), 0.55)
    put(ii, shade(0x8A7E62, ii), 0.25 + 0.60 * sat((n - 0.42) / 0.2) * (0.5 + 0.5 * (b > 2.75)))

    # ---- bidonlar: koyu sarımsı zeytin, dik yüzlerinde sürtünme, üstü tozlu
    can = cov & (near(CAN_C) | near(0x4A4D2C) | near(0x35381F) | near(0x3E4223))
    ii, a, b, c = at(can)
    n = f(a * 6 + 1.2, b * 6 + 3.9, c * 6 + 2.4, 3)
    n_ = f(a * 23 + 1.2, b * 23 + 3.9, c * 23 + 2.4, 3)
    put(ii, shade(0x5C5639, ii), 0.50 + 0.5 * (n - 0.5))
    put(ii, shade(0x37341F, ii), 0.45 * sat((n_ - 0.52) / 0.16) + 0.45 * sat((0.86 - P.AOS[ii]) / 0.4))
    put(ii, shade(0x83795A, ii), 0.34 * sat((ny[ii] - 0.3) / 0.5) * (0.4 + n_))
    G[ii] += 0.10

    # ---- muylu tamburu: dönüş yönünde fırçalanmış ince açık izler
    PYa, PZa = PITCH[1], PITCH[2]
    dru = pit_ & pnt & (np.abs(np.hypot(y - PYa, z - PZa) - 0.4995) < 0.010) & (np.abs(x) < 0.55)
    ii, a, b, c = at(dru)
    th = np.arctan2(b - PYa, c - PZa)
    br = f(a * 110 + 1.1, th * 1.7, np.full(len(a), 3.3), 2)
    b2 = f(a * 31 + 4.1, th * 0.9 + 2.0, np.full(len(a), 1.3), 2)
    put(ii, shade(0x343A2C, ii), 0.72)
    ust = sat((np.sin(th) - 0.10) / 0.30)
    put(ii, shade(0x757560, ii), 0.17 * sat((br - 0.50) / 0.14) * (0.60 + 0.4 * b2) * ust)
    put(ii, shade(0x2C2F22, ii), 0.35 * (1 - ust))
    G[ii] += 0.10

    # ---- ön yüz: periskobun altından inen açık toz damlaları, far ayaklarının dibi, ovulmuş burun sırtı
    gl = base & pnt & (z > 1.90) & (y > 1.03) & (y < 1.60) & (ny > 0.25) & (np.abs(x) < 1.02)
    ii, a, b, c = at(gl)
    n = f(a * 5 + 3.3, b * 5 + 1.1, c * 5 + 0.9, 3)
    put(ii, shade(0x6A6750, ii, 0.9, 0.2), 0.08 * sat((n - 0.34) / 0.3))
    s1 = f(a * 62 + 1.3, c * 1.6, np.full(len(a), 5.5), 2)
    s2 = f(a * 21 + 4.4, c * 1.1, np.full(len(a), 2.5), 2)
    dz_ = sat((c - 2.03) / 0.03) * sat((2.20 + 0.50 * s2 - c) / 0.20)
    put(ii, shade(0x8C8369, ii), 0.15 * sat((s1 - 0.48) / 0.14) * dz_ * sat(1.25 - np.abs(a) / 0.17))
    put(ii, shade(0x7C745A, ii), 0.05 * sat((s1 - 0.52) / 0.12) * sat((c - 2.05) / 0.1) * (np.abs(a) > 0.17) * (np.abs(a) < 0.66))
    for s in (1, -1):
        for cx, cz_, r_, k_ in ((0.771, 2.240, 0.105, 0.40), (0.570, 2.466, 0.060, 0.42), (0.920, 2.492, 0.060, 0.38), (0.730, 2.105, 0.045, 0.34)):
            leke(gl, np.hypot(x - s * cx, z - cz_), r_, k_, 0x4A3A27, cx * 7 + s)
    rd = base & pnt & (z > 2.25) & (np.abs(y - 1.068) < 0.045) & (np.abs(x) < 1.04)
    ii, a, b, c = at(rd)
    n = f(a * 12 + 3.3, b * 12 + 1.1, c * 12 + 0.9, 3)
    wd = 0.003 + 0.012 * sat((n - 0.40) / 0.3)
    put(ii, shade(0x8E8469, ii), 0.60 * sat(1.4 - np.abs(b - 1.068) / wd) * sat((n - 0.30) / 0.15))

    # ---- ön çamurluk uçları: boz yeşil, ince toz çizikleri
    fl = base & pnt & (z > 2.56) & (np.abs(x) > 1.0) & (ny > 0.3)
    ii, a, b, c = at(fl)
    n = f(a * 5 + 3.3, b * 5 + 1.1, c * 5 + 0.9, 3)
    s1 = f(a * 75 + 1.3, b * 3.0, np.full(len(a), 5.5), 2)
    put(ii, shade(0x64664E, ii), 0.14 + 0.3 * (n - 0.4))
    put(ii, shade(0x7F765C, ii), 0.22 * sat((s1 - 0.54) / 0.13) * sat((1.40 - b) / 0.14) * (0.4 + n))
    put(ii, shade(0x4C3F2B, ii), 0.34 * sat((1.235 - b) / 0.05) * sat((n - 0.36) / 0.3))

    # ---- çamurluk üstleri ve sandık kapakları: ayakla ovulmuş açık izler
    fs = base & pnt & (ny > 0.8) & (y > 1.42) & (y < 1.72) & (np.abs(x) > 1.02)
    ii, a, b, c = at(fs)
    n = f(a * 3.3 + 2.0, b * 3, c * 3.3 + 1.0, 3)
    n_ = f(a * 26 + 2.0, b * 3, c * 9 + 1.0, 2)
    put(ii, shade(0x70664C, ii), 0.46 * sat((n - 0.36) / 0.22) * (0.45 + n_))
    put(ii, shade(0x3A3424, ii), 0.28 * sat((0.44 - n) / 0.14) * (0.4 + n_))
    # kaput üstü
    dg = base & pnt & (ny > 0.75) & (y > 1.86) & (z < -2.2)
    ii, a, b, c = at(dg)
    n = f(a * 2.9 + 2.0, b * 3, c * 2.9 + 1.0, 3)
    s1 = f(a * 60 + 2.0, b * 3, c * 2.2 + 1.0, 2)
    put(ii, shade(0x6E6F58, ii), 0.10 * sat((n - 0.42) / 0.2))
    put(ii, shade(0x858068, ii), 0.11 * sat((s1 - 0.62) / 0.08) * sat((n - 0.46) / 0.1))

    # ---- panjur çubukları: sırtı tozlu, dibi karanlık; arka kapılarda is
    lv = base & near(H.LOUVRE_C)
    ii, a, b, c = at(lv)
    n = f(a * 7 + 2.2, b * 7, c * 7 + 4.4, 3)
    bk_ = c < -3.95
    put(ii, shade(FADE_C, ii), 0.45)
    put(ii, shade(0x7C735B, ii), np.where(bk_, 0.10, 0.20 + 0.50 * sat((n - 0.42) / 0.2)))
    put(ii, shade(0x1E1B15, ii), np.where(bk_, 0.78 + 0.18 * n, 0.50 + 0.20 * sat((0.5 - n) / 0.2)))
    put(ii, shade(0x8A8570, ii), 0.62 * bk_ * (c < -4.0295) * sat((f(a * 9 + 3.1, b * 9 + 1.7, c * 9, 3) - 0.34) / 0.2))      # dış kenarı ovulmuş ince çizgi
    dr_ = base & pnt & (z < -3.96) & (y > 1.03) & (y < 2.06) & ~lv
    ii, a, b, c = at(dr_)
    n = f(a * 6 + 2.2, b * 6, c * 6 + 4.4, 3)
    put(ii, shade(0x1F1C16, ii), 0.42 * sat((n - 0.34) / 0.3))
    put(ii, shade(0x513A26, ii), 0.34 * sat((f(a * 13, b * 3.5 + 1, c * 13, 3) - 0.55) / 0.1))

    # ---- toprak: gövdenin yanları ve altı, arka levha, çamurluk etekleri
    low = base & pnt & ~near(H.TRACK_C) & ~near(H.FRAME_C) & ~near(H.PIN_C) & ~near(H.BELT_C)
    hul = low & (np.abs(x) < 1.13) & (y < 1.36) & (np.abs(ny) < 0.95) & (z > -3.90) & ((z < 1.30) | (z < 2.30) & (np.abs(nx) > 0.80))
    ii, a, b, c = at(hul)
    n = f(a * 5 + 2.2, b * 5 + 1.0, c * 5 + 4.4, 3)
    put(ii, shade(0x3A3023, ii), 0.52 + 0.55 * (n - 0.5))
    C = SP.mud_band(P, C, hul, 0.42, 1.25, k=0.80, mud=0x3B3022, dried=0x62543E)
    bow = low & (y < 1.05) & (z >= 2.0) & (np.abs(x) < 1.06)
    ii, a, b, c = at(bow)
    put(ii, shade(0x2A2C1F, ii), 0.50)
    C = SP.mud_band(P, C, bow, 0.42, 0.92, k=0.34, mud=0x302A1D, dried=0x4A422F)
    rr_ = low & (z < -3.90) & (y < 1.05)
    C = SP.mud_band(P, C, rr_, 0.42, 1.06, k=0.55, mud=0x3B3124, dried=0x5F523D)
    und = low & (ny < -0.5) & (y < 1.44)
    C = SP.mud_band(P, C, und, 0.0, 2.6, k=0.80, mud=0x3B3022, dried=0x5A4C38)
    skt = low & (np.abs(x) > 1.80) & (y < 1.45)
    ii, a, b, c = at(skt)
    n = f(a * 2 + 1.2, b * 9 + 3.6, c * 5.5 + 2.8, 4)
    put(ii, shade(0x594E39, ii), 0.34 * sat((n - 0.38) / 0.25))
    # çamurluğun dış flanşı: boyası yer yer dökülmüş, kum rengi yamalar (sağda çok, solda az); üstte ek sacın çizgisi
    ii, a, b, c = at(low & (np.abs(x) > 1.834) & (np.abs(nx) > 0.8) & (y > 1.37) & (y < 1.46))
    n = f(c * 3.4 + 1.2, b * 24 + 3.6, a + 2.8, 4)
    put(ii, shade(0x7D765C, ii), np.where(a < 0, 0.66, 0.40) * sat((n - np.where(a < 0, 0.44, 0.50)) / 0.07))
    ii, a, b, c = at(fs & (np.abs(x) > 1.72) & (z > 0.98) & (z < 2.57))
    n = f(a * 14, b * 3, c * 6 + 1.0, 3)
    put(ii, shade(0x2A281C, ii), 0.42 * (np.abs(np.abs(a) - 1.744) < 0.0055))
    put(ii, shade(0x877E63, ii), 0.55 * (np.abs(np.abs(a) - 1.756) < 0.0060) * sat((n - 0.36) / 0.2))

    # ---- palet ve tekerler
    trk, whl = H.gear_paint(P, C, H_, G, edge, near)

    # ---- çekme halatı, lastik hortumlar
    ii, a, b, c = at(base & (P.cls == K_.STEEL) & (P.pat == K_.P_WEAVE))
    n = f(a * 30, b * 30, c * 9, 3)
    C[ii] = shade(0x3B352C, ii, 0.7, 0.6)
    put(ii, shade(0x5A4630, ii), 0.6 * sat((n - 0.48) / 0.15))
    P.cls[ii] = K_.EARTH

    # ---- makineli tüfek ve mermi kutusu
    mg = yaw & (near(0x222325) | near(0x1C1D1C) | near(0x2C2D2F) | near(0x111211))
    ii, a, b, c = at(mg)
    n = f(a * 40, b * 40, c * 14, 3)
    sh_ = (conv[ii] * (0.5 + n) > 0.62) & ~near(0x1C1D1C)[ii]
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    C[ii] = np.where(sh_[:, None], L(0x6D6A62)[None] * (0.7 + 0.5 * P.hi[ii])[:, None], (shade(0x2C2B28, ii) + shade(0x4A4338, ii) * (0.35 * sat((n - 0.5) / 0.2))[:, None]) / en[:, None])
    P.cls[ii] = np.where(sh_, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    G[ii] += np.where(sh_, 0.0, 0.22)

    # ---- namlular: kahveye çalan siyah; yivlerin sırtı ovulmuş, dibi koyu; ön çerçevenin lamaları aşınmış; ikinci ağızda is
    gun = PT['recoil'] & (P.cls == K_.STEEL)
    ii, a, b, c = at(gun)
    r_ = np.hypot(np.abs(a) - GX, b - PITCH[1])
    n = f(a * 26, b * 26, c * 9, 3)
    n_ = f(a * 9, b * 9 + 2, c * 3.1, 3)
    R0 = np.interp(c, (1.16, 2.20, 2.90, 3.20, 3.60, 4.19), (0.0600, 0.0545, 0.0448, 0.0408, 0.0372, 0.0340))
    en = np.maximum(0.72 + 0.56 * f(a * 7, b * 7, c * 7, 3), 0.3)
    col = shade(0x322D27, ii, 0.82, 0.36)
    flt = c < 4.19
    gro = flt & (r_ < R0 * 0.93)
    col = np.where(gro[:, None], shade(0x221F1A, ii), col)
    col = col + (shade(0x564A3A, ii) - col) * (0.50 * sat((n_ - 0.46) / 0.2) * ~gro)[:, None]
    C[ii] = col / en[:, None]
    e = conv[ii]
    wr = (flt & (r_ > R0 * 0.955) & (r_ < R0 * 1.02) & (n > 0.53)) | (~flt & (e * (0.45 + 1.0 * n) > 0.60))
    P.cls[ii] = np.where(wr, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    I_ = (ii[0][wr], ii[1][wr])
    C[I_] = L(0x756D5E)[None] * (0.72 + 0.45 * P.hi[I_])[:, None]
    G[ii] += np.where(wr, 0.0, 0.24)
    for t_ in TIPS:
        t2 = np.array(PITCH) + np.array(t_) - np.array((0, 0, 0.36))
        d2 = np.sqrt((a - t2[0]) ** 2 + (b - t2[1]) ** 2 + (c - t2[2]) ** 2)
        put(ii, L(0x17150F)[None], 0.70 * sat(1 - d2 / 0.34) ** 1.2)

    # ---- koşucunun 7 cm aralıklı dikey şeridi geniş düz levhada oluklu sac gibi duruyor: yalnız izi kalır
    P.H, P.GL = H_, G
    P.C = SP.soften_streaks(P, C, WEAR, keep=0.12, mask=cov & (P.cls == K_.PAINT))
    print('KENAR duzeyi 1 olan yuz', drop_rims(), flush=True)   # yalnız uzak görünüş: saclar yerinde kalsın


def build(g):
    with g.part('base'):
        H.build_base(g)
    with g.part('yaw'):
        shell(g)
        radar(g)
        sight(g)
        roof(g)
        rear_boxes(g)
        dome(g)
        baskets(g)
        for s in (1, -1):
            jerrycan(g, s)
        launcher(g)
        with g.lvl(1):                         # uzak görünüşte yok: ayağı silinince parçaları havada kalıyordu
            machine_gun(g)
        mast(g)
        antenna(g)
    with g.part('pitch'):
        cradle(g)
    with g.part('recoil'):
        barrels(g)
    n = cull_hidden(g)
    print('xm246 gizli yüz:', n)
    if any('toplar.py' in a for a in sys.argv) and not any(a.startswith('--sekil') for a in sys.argv):
        kes(g)                                 # yalnız UV açılırken: boşluklu adaları böler, biçim değişmez
