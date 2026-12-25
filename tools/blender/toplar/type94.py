# Type 94 altı tekerlekli kamyon (九四式六輪自動貨車, Isuzu 1934) üstünde Type 98 20 mm uçaksavar makineli topu (2026-12-25).
# Top kamyondan indirilebilir ya da kasadan ateş ederdi; fotoğrafı bilinen araç bu kamyonla yapılmış ilk örnektir, seri araçlarda
# Toyota ve Nissan kamyonları kullanıldı (Taki; veri/type94.md). Kaynaklar S/arac/ref/type94/kaynak.txt, ölçüler
# S/arac/cikti/type94/plan.md.
#   - Kamyon: _type94.py (T).
#   - Top: aa20j.py'nin (Type 98 20 mm, bitmiş sabit top) gövdesi, dönen kısmı, beşiği, silahı ve nişangâhı, salt okunur alınıp
#     kasa tabanının yüksekliği (DH = 1,20 m) kadar yukarı taşındı. Alt takımı 180° döndürüldü: iki kuyruk öne (±31°), dingil
#     arkada; krankları aşağı öne çevrili, tekerleksiz muylular iki sehpaya oturur (yandan dönem fotoğrafı). Ön ayak yok: ucu kasanın arka
#     kenarından taşardı ve hiçbir fotoğrafta görünmüyor. Tekerlekleri kabinin arkasında, kasanın ön kapağına takılı.
#   - Parçalar: base (kamyon, alt takım), yaw, pitch, recoil, nişangâh bağlantısı (la0, lb0, lp0, lp1).
import os
import sys
import math
from contextlib import contextmanager
import numpy as np
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
import _type94 as T
import aa20j as A

BOYA = 0x586040            # 草色 (kusa-iro, ot yeşili): 1942–45 rengi (Low 2015, Millman 2012'ye göre); ton kullanıcının görsellerinde güneş
                           # gören saclardan ölçüldü (_is/olc.cjs: 0x6D6F54…0x737559, sıcak ışık ve betona göre düzeltilmiş)
GUNC = 0x586041            # topun kundağı da aynı yeşil; bir birimlik fark yalnız boya kancasının topu kamyondan ayırması için
PRIMER = 0x5A3A2C
WEAR = 0.95
DUST = 0x8E8061
MUD = 0x5E4B36
RUST = 0x6E3E22
BEVEL = 0.006
SOOT = 0.12
LOD_TRIS = (26000, 4900)

DH = T.DH                  # kasa tabanının üstü: topun zemini
PITCH = (0.0, A.PITCH[1] + DH, A.PITCH[2])
TIP = tuple(A.TIP)
TIPS = [TIP]
ELEV = tuple(A.ELEV)       # −5 … +85
RECOIL = tuple(A.RECOIL)
TRAIL = 149.0              # kuyrukların alt takım ekseninden açısı (180° dönünce önden ±31°)
AY, AZ = 0.415, 0.172      # dingilin ekseni (alt takımın kendi ekseninde; kamyonda z = −0.172)
SY, SZ = 0.297, 0.054      # krankla aşağı öne indirilmiş muylu (kamyonda z = −0.054)
ID4 = Matrix.Identity(4)

_DOK = []


def _say(g, name, fn, *a):
    t0 = g.tris()
    fn(g, *a)
    _DOK.append((name, g.tris() - t0))


class _Lift:
    """aa20j'nin mutlak koordinatlı bağlantıları (nişangâh): link/parallel eksenlerini DH kadar yükseltir, parça bağlamında
    koordinatlar DH kadar yukarı kayar; geri kalanı asıl Gun nesnesine gider."""

    def __init__(self, g, dy):
        self._g, self._dy = g, dy

    def __getattr__(self, n):
        return getattr(self._g, n)

    def parallel(self, P):
        return self._g.parallel((P[0], P[1] + self._dy, P[2]))

    def link(self, a, b):
        return self._g.link((a[0], a[1] + self._dy, a[2]), (b[0], b[1] + self._dy, b[2]))

    @contextmanager
    def part(self, name):
        with self._g.part(name):
            if name[:2] in ('la', 'lb', 'lp'):
                with self._g.at(Tr(0.0, self._dy, 0.0)):
                    yield
            else:
                yield


class _Oil:
    """aa20j parçaları yağ lekelerini kimi yerde mutlak (topun zemini 0) yazar: DH'den alçak kalanlar yükseltilir."""

    def __init__(self, g, turn=False):
        self.g, self.turn = g, turn

    def __enter__(self):
        self.n = len(self.g.oil)

    def __exit__(self, *a):
        for i in range(self.n, len(self.g.oil)):
            (p, r) = self.g.oil[i]
            if p[1] < DH * 0.98:
                q = (-p[0], p[1] + DH, -p[2]) if self.turn else (p[0], p[1] + DH, p[2])
                self.g.oil[i] = (q, r)


# ================================================================ topun alt takımı
def axle(g):
    """aa20j'nin yaylı krank dingili; krank kolları aşağı öne çevrili (kamyondaki duruş)."""
    ay, az, sy, sz = AY, AZ, SY, SZ
    for s in (-1, 1):
        hexa(g, [(s * 0.050, 0.372, 0.110), (s * 0.110, 0.372, 0.096), (s * 0.110, 0.458, 0.096), (s * 0.050, 0.458, 0.110),
                 (s * 0.050, 0.382, 0.200), (s * 0.110, 0.382, 0.200), (s * 0.110, 0.448, 0.200), (s * 0.050, 0.448, 0.200)], bev=0.005)
        for y in (0.3985, 0.4315):
            A.nut(g, (s * 0.080, y, 0.200), (0, 0, 1), 0.015)
        lathe(g, (0, ay, az), 'x', [(0.030, s * 0.110), (0.050, s * 0.112), (0.053, s * 0.118), (0.053, s * 0.146), (0.049, s * 0.150),
                                    (0.0455, s * 0.151), (0.0285, s * 0.1495)], n=26)
        A.coil(g, (s * 0.146, ay, az), (s * 0.240, ay, az), [(0.0330, -0.0080), (0.0410, -0.0080), (0.0428, -0.0062), (0.0428, 0.0062), (0.0410, 0.0080),
                                                             (0.0330, 0.0080)], 4.3, A.SPR, PAINT, per=16, lvl=1)
        cyl(g, (s * 0.192, ay, az), 0.0326, 0.092, 'x', n=20, caps=False)
        lathe(g, (0, ay, az), 'x', [(0.0285, s * 0.2345), (0.045, s * 0.236), (0.047, s * 0.240), (0.047, s * 0.262), (0.041, s * 0.268), (0.041, s * 0.290),
                                    (0.033, s * 0.296), (0.0300, s * 0.296), (0.0290, s * 0.2915), (0.0225, s * 0.2912)], n=26)
        cyl(g, (s * 0.3145, ay, az), 0.023, 0.053, 'x', n=18, caps=False)
        plate(g, A.hulln([(az, ay, 0.034), (sz, sy, 0.027)], 20), [], s * 0.338, s * 0.366, 'zy', bev=0.004)
        A.nut(g, (s * 0.366, ay, az), (s, 0, 0), 0.030, h=0.012, lvl=1)
        lathe(g, (0, sy, sz), 'x', [(0.024, s * 0.364), (0.0245, s * 0.374), (0.0200, s * 0.378), (0.0185, s * 0.462), (0.0150, s * 0.465), (0.0150, s * 0.473),
                                    (0.0185, s * 0.476), (0.0185, s * 0.486), (0.0165, s * 0.489), (0.0, s * 0.489)], 0x77736A, STEEL, n=16)
        g.oil.append((tuple(g.world((s * 0.19, ay, az))), 0.06))
    cyl(g, (0, ay, az), 0.021, 0.12, 'x', n=16)


PXI, PXO = 0.385, 0.470    # sehpanın üst ucunun iç ve dış yüzü (|x|)


def band(g, path, xa, xb, t):
    """Yan görünüşte (z, y) yolu izleyen lama: dış yüz, iki yan kenar ve uçlar (alt yüzü oturduğu parçada gizli)."""
    n = len(path)
    out = []
    for i in range(n):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, n - 1)])
        d = (b - a).normalized()
        m = Vector((-d.y, d.x))
        # yol +z'den −z'ye: dış yan yukarı
        if (m.y < 0 and abs(m.y) > 0.05) or (abs(m.y) <= 0.05 and m.x * (path[i][0] - (path[0][0] + path[-1][0]) / 2) < 0):
            m = -m
        out.append((path[i][0] + m.x * t, path[i][1] + m.y * t))
    top, side = [], []
    zc = (path[0][0] + path[-1][0]) / 2
    for i in range(n - 1):
        (z0, y0), (z1, y1), (u0, v0), (u1, v1) = path[i], path[i + 1], out[i], out[i + 1]
        h = ((u0 + u1 - z0 - z1), (v0 + v1 - y0 - y1))
        top.append(([(xa, v0, u0), (xb, v0, u0), (xb, v1, u1), (xa, v1, u1)], (0, h[1], h[0])))
        for (x, sx) in ((xa, -1), (xb, 1)):
            side.append(([(x, y0, z0), (x, y1, z1), (x, v1, u1), (x, v0, u0)], (sx, 0, 0)))
    for i in (0, n - 1):
        side.append(([(xa, path[i][1], path[i][0]), (xb, path[i][1], path[i][0]), (xb, out[i][1], out[i][0]), (xa, out[i][1], out[i][0])], (0, 0, path[i][0] - zc)))
    H.skin(g, top, None, PAINT, lvl=0)
    H.skin(g, side, None, PAINT, lvl=1)


@contextmanager
def thin(k):
    """aa20j'nin döner parçalarını k katı kenar sayısıyla kurar (alt takım, sökük tekerlekler: kamyonda küçük ve gölgede)."""
    names = ('lathe', 'cyl', 'cylp', 'torus', 'sphere', 'tube', 'lathe_seg')
    old = {n: getattr(A, n) for n in names + ('nut', 'rivet') if hasattr(A, n)}

    def wrap(f):
        def h(*a, **kw):
            if kw.get('n', 0) >= 14:
                kw['n'] = max(12, int(round(kw['n'] * k)))
            return f(*a, **kw)
        return h
    for n in names:
        if n in old:
            setattr(A, n, wrap(old[n]))
    # cıvata ve perçinler tek adalı (dokuda yer açar)
    A.nut = lambda g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2: T.nut(g, c, normal, s, h, col, cls, washer, lvl)
    A.rivet = lambda g, c, normal, r, col=None, cls=PAINT, lvl=2: T.rv(g, c, normal, r, col, cls, lvl)
    try:
        yield
    finally:
        for n, f in old.items():
            setattr(A, n, f)


def pedestals(g):
    """Dingil muylularını taşıyan iki sehpa (yandan dönem fotoğrafında 0,45 m tabanlı, 0,3 m yüksek, üstü oluklu yamuk; gereci
    bilinmiyor, kullanıcının görsellerindeki gibi sac): cıvatalı taban levhası, eğik yüzlü sac gövde, tepede muylunun yattığı
    oluk, üstünden geçen lama kelepçe. Kamyon ekseninde."""
    zc, yc = -SZ, DH + SY
    yb, yt = DH + 0.008, yc - 0.002
    x0, x1, rn = 0.336, 0.520, 0.029
    for s in (1, -1):
        def q(x, y, z):
            return (s * x, y, z)

        def xin(y):
            return x0 + (PXI - x0) * min(1.0, (y - yb) / (0.62 * (yt - yb)))

        def xout(y):
            return x1 + (PXO - x1) * min(1.0, (y - yb) / (0.62 * (yt - yb)))
        xa, xb = sorted((s * (x0 - 0.030), s * (x1 + 0.030)))
        boxr(H.Drop(g, (0, -1, 0)), xa, xb, DH, yb, zc - 0.228, zc + 0.228, None, PAINT, bev=0.002, lvl=0)
        for zz in (-0.190, -0.063, 0.063, 0.190):
            for xx in (x0 - 0.016, x1 + 0.016):
                T.nut(g, q(xx, yb, zc + zz), (0, 1, 0), 0.017, col=None, washer=False, lvl=2)
        # yandan görünüş: alttan tepeye daralan yamuk, belinde kırım, tepede oluk
        ym = yb + 0.62 * (yt - yb)
        half = [(0.214, yb), (0.140, ym), (0.092, yt - 0.014), (0.082, yt), (rn, yt)]
        notch = [(rn * math.cos(a), yt - rn * math.sin(a)) for a in [math.pi * k / 8 for k in range(1, 8)]]
        low = [(0.214, yb), (0.140, ym), (-0.140, ym), (-0.214, yb)]
        up = [(0.140, ym), (0.092, yt - 0.014), (0.082, yt), (rn, yt)] + notch + [(-rn, yt), (-0.082, yt), (-0.092, yt - 0.014), (-0.140, ym)]
        for (xf, h) in ((xout, 1), (xin, -1)):
            for poly in (low, up):
                bm = bmesh.new()
                H.holed(bm, {}, [q(xf(y), y, zc + z) for (z, y) in poly], [], (s * h, 0.0, 0))
                g.put(bm, None, PAINT, None, lvl=0)
        out = half + notch + [(-z, y) for (z, y) in reversed(half)]
        polys, polys1 = [], []
        for i in range(len(out) - 1):
            (za, ya), (zb_, yb_) = out[i], out[i + 1]
            ins = 5 <= i <= 11 or i in (4, 12)
            hint = (0, yt - (ya + yb_) / 2 + 0.001, -(za + zb_) / 2) if ins and abs((za + zb_) / 2) < rn else (0, 0.45, (za + zb_) / 2)
            f = [q(xin(ya), ya, zc + za), q(xout(ya), ya, zc + za), q(xout(yb_), yb_, zc + zb_), q(xin(yb_), yb_, zc + zb_)]
            (polys1 if ins else polys).append((f, hint))
        H.skin(g, polys, None, PAINT, lvl=0)
        H.skin(g, polys1, None, PAINT, lvl=1)
        # kelepçe: tepede iki kulak, muylunun üstünden kemer, ikişer cıvata
        ra = 0.0235
        path = [(yt, zc + 0.081), (yt, zc + 0.034)]
        for k in range(9):
            a = math.radians(6 + 168 * k / 8)
            path.append((yc + ra * math.sin(a), zc + ra * math.cos(a)))
        path += [(yt, zc - 0.034), (yt, zc - 0.081)]
        xm = s * (PXI + PXO) / 2
        band(g, [(z, y) for (y, z) in path], xm - 0.026, xm + 0.026, 0.006)
        for sg in (1, -1):
            T.nut(g, (xm, yt + 0.006, zc + sg * 0.060), (0, 1, 0), 0.022, col=None, washer=True, lvl=1)
        H.weld(g, [q(x1 + 0.002, yb + 0.002, zc - 0.214), q(x1 + 0.002, yb + 0.002, zc + 0.214)], r=0.0045, lvl=2)
        g.oil.append(((xm, yc, zc), 0.05))


def undercarriage(g):
    """Gövde ve iki kuyruk (öne ±31°), dingil: aa20j'nin parçaları, 180° dönmüş."""
    old = A.LEG
    A.LEG = TRAIL
    try:
        with g.at(Tr(0, DH, 0) @ Ry(math.pi)):
            with _Oil(g, True):
                A.housing(g)
            for s in (1, -1):
                A.leg_trail(g, s)
            axle(g)
    finally:
        A.LEG = old


def stores(g):
    """Topun iki tekerleği (kasanın ön kapağında) ve bir fişek sandığı."""
    for (i, c) in enumerate(T.GUNW):
        with g.at(Tr(*c) @ Ry(math.pi) @ Rz(0.157 + 0.23 * i)):
            A.wheel98(g)
    A.crate20(g, (-0.330, DH, 1.225), 0.0, False)


def build(g):
    for l in (A.MOUTHS, A.MAGS, A.WHEELS, A.CRATES, A.SHEET):
        del l[:]
    del _DOK[:]
    with g.part('base'):
        T.truck(g, _say)
        _say(g, 'pedestals', pedestals)
        old = g.paint
        g.paint = GUNC
        with thin(0.74):
            _say(g, 'undercarriage', undercarriage)
            _say(g, 'stores', stores)
        g.paint = old
    old = g.paint
    g.paint = GUNC
    with g.part('yaw'):
        with g.at(Tr(0, DH, 0)):
            with _Oil(g), thin(0.82):
                _say(g, 'yaw', A.yaw)
    with g.part('pitch'):
        with _Oil(g), thin(1.0):
            _say(g, 'pitch', A.pitch)
    with g.part('recoil'):
        with g.at(Tr(0, A.BY, 0)):
            with _Oil(g), thin(1.0):
                _say(g, 'weapon', A.weapon)
    with _Oil(g), thin(1.0):
        _say(g, 'linkage', lambda q: A.linkage(_Lift(q, DH)))
    g.paint = old
    print('PARCA', ' '.join(f'{n}:{t}' for (n, t) in _DOK), 'TOPLAM', g.tris(), flush=True)
    if any('toplar.py' in a for a in sys.argv) and not any(a.startswith('--sekil') for a in sys.argv):
        T.kes(g)            # yalnız UV açılırken (şekil çiziminde ve ölü bölge ölçümünde gerekmez)


# ================================================================ boya kancası
# aa20j.paint'in haki-kahve topa göre yazılmış renklerinin yeşil karşılıkları (toz, çamur, pas ve çelik aynı kalır)
YESIL = {A.HAND: 0x5B6342, A.WHC: 0x545C3D, A.SPR: 0x5C6443,
         0x9A8A66: 0x787E60,      # güneşte açılmış üst yüz
         0x64553A: 0x43472F,      # yağmurun indirdiği kir
         0x5C4D33: 0x3E422C,      # koni gövdede yıkanmış şerit
         0x3D3222: 0x2A2A1E,      # kaynak ve cıvata dibi
         0x65573A: 0x4A4E35,      # tekerlek kolu
         0x927A52: 0x7D7552,      # jantta kalkmış boya: ahşap
         0x6B5B3D: 0x4D5238,      # oturak
         0x5E5A4C: 0x4A4C3E}      # silindirin yağlı bandı
ESKI = {0x767049: BOYA, 0x7C6E4A: GUNC, 0x3D3B31: T.CH}     # yeşil kararından önce pişmiş ara haritalar (_ara.npz)


class _Gun:
    """Koşucunun nesnesinin topa göre görünüşü: koordinatlar topun kendi zemininde (kasa tabanı; alt takımda 180° dönük), maske
    yalnız topun pikselleri, renkler yeşil karşılıklarıyla. aa20j'nin boya kancası böylece aynen kullanılır."""

    def __init__(self, P, mask, turn):
        for k in ('AO', 'AOS', 'K', 'cls', 'pid', 'PID', 'mix', 'n1', 'n2', 'hi', 'ny', 'pat', 'OIL', 'PITCH', 'TIP'):
            setattr(self, k, getattr(P, k))
        lin = P.lin_hex
        self.lin_hex = lambda h: lin(YESIL.get(h, h))
        s = -1.0 if turn else 1.0
        self.cover = mask
        self.x, self.y, self.z = s * P.x, P.y - DH, s * P.z
        self.nx, self.nz = s * P.nx, s * P.nz
        self.C, self.H, self.GL = P.C.copy(), P.H.copy(), P.GL.copy()
        # aa20j koşucunun toz ve yağmur gürültüsünü kendi koordinatıyla yeniden hesaplar: burada kamyondaki gerçek yerine çevrilir, yere
        # yakın toz (kasa üstünde koşucu sürmez) sıfırlanır
        X, Y_, Z = (a[mask] for a in (P.x, P.y, P.z))
        u = [float(a[mask][0]) for a in (self.x, self.y, self.z)]
        f = P.fbm

        def fb(a, b, c, o=3):
            def eq(ka, oa, kb, ob, kc, oc):
                return len(a) == len(X) and all(abs(float(v[0]) - (q * k + d)) < 2e-3 for (v, q, k, d) in ((a, u[0], ka, oa), (b, u[1], kb, ob), (c, u[2], kc, oc)))
            for k in ((2.3, 3.3, 2.3, 0.0, 2.3, 9.1), (8, 1.0, 0.4, 3.0, 8, 2.0), (13, 5.0, 0.55, 0.0, 13, 0.0)):
                if eq(*k):
                    return f(X * k[0] + k[1], Y_ * k[2] + k[3], Z * k[4] + k[5], o)
            if eq(3.1, 2.0, 3.1, 0.0, 3.1, 5.0):
                return np.full(len(a), -2.0 / 3.0, np.float32)
            return f(a, b, c, o)
        self.fbm = fb


def _dust(P, x, y, z, ny, AOS, wood, gnd=1.0, up_=1.0):
    """Koşucunun toz payı (toplar.py); gnd ve up_: yere yakın tozun ve üst yüz tozunun katı."""
    up = np.clip((ny - 0.25) / 0.6, 0, 1)
    side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
    dn = P.fbm(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
    st = P.fbm(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)
    a = 0.6 * up_ * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * np.clip((0.92 - AOS) / 0.5, 0, 1)) + 0.125 * side * np.clip((st - 0.58) / 0.2, 0, 1)
    if gnd:
        a = a + 0.55 * gnd * np.clip(1 - y / 1.1, 0, 1) ** 1.6 * (0.4 + 0.6 * P.fbm(x * 3.1 + 2, y * 3.1, z * 3.1 + 5, 3))
    return (np.clip(a, 0, 0.80) * WEAR * np.where(wood, 0.55, 1.0)).astype(np.float32)


def az_toz(P, m, kd, kf):
    """Koşucunun üst yüzlere koyduğu toz kd, güneş ağartması kf katına iner: rengi önceden, istenen sonuçtan geriye çözer
    (toplar.py'nin sırası: ton, solma, sınıf, toz). m: ahşap ve lastik dışı yukarı bakan pikseller."""
    m = m & (P.ny > 0.26) & (P.cls != P.K.WOOD) & (P.cls != P.K.RUBBER) & (P.cls != P.K.GLASS) & (P.cls != P.K.DIAL)
    I = np.nonzero(m)
    if not len(I[0]):
        return
    x, y, z, ny, AOS, n2, cls, C = (a[I] for a in (P.x, P.y, P.z, P.ny, P.AOS, P.n2, P.cls, P.C))
    kd = kd[I] if isinstance(kd, np.ndarray) else kd
    kf = kf[I] if isinstance(kf, np.ndarray) else kf
    K, lin, one = P.K, P.lin_hex, np.ones(len(x), np.float32)
    pnt = ((cls == K.PAINT) | (cls == K.BLACK)).astype(np.float32)
    stl, cnv = cls == K.STEEL, cls == K.CANVAS
    m1 = P.fbm(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3)
    m2 = P.fbm(x * 0.6 + 4.2, y * 0.6 + 8.8, z * 0.6 + 1.3, 2)
    q = np.where(cnv, 0.8 + 0.34 * P.fbm(x * 18, y * 18, z * 18, 3), 1.0)
    F = ((0.86 + 0.28 * m1) * (0.95 + 0.1 * n2) * q)[:, None] * np.stack([1 + 0.07 * (m2 - 0.5) * pnt, one, 1 - 0.07 * (m2 - 0.5) * pnt], -1)
    f = (0.14 + 0.26 * m1) * np.clip((ny - 0.25) / 0.6, 0, 1) * pnt * WEAR
    w, s, c0 = np.array([0.2126, 0.7152, 0.0722], np.float32), np.array([0.96, 0.99, 1.05], np.float32), lin(0x5C6064)
    dA, dB = _dust(P, x, y, z, ny, AOS, False), _dust(P, x, y, z, ny, AOS, False, 1.0, kd)
    DD = lin(DUST) * (0.82 + 0.36 * n2)[:, None]
    fk = f * kf
    Y = C * F * (1 - fk)[:, None] + ((1.3 * (C @ w) + 0.008) * fk)[:, None]
    Y = np.where(stl[:, None], (0.55 * Y + 0.45 * c0) * s, Y)
    X = np.maximum((Y * (1 - dB)[:, None] + DD * (dB - dA)[:, None]) / (1 - dA)[:, None], 0.0)
    X = np.where(stl[:, None], np.maximum(X / s - 0.45 * c0, 0.0) / 0.55, X)
    X = np.maximum(X - 0.008 * f[:, None], 0.0)
    a, b = F * (1 - f)[:, None], 1.3 * f
    L = ((X / a) @ w) / (1 + b * ((1 / a) @ w))
    P.C[I] = np.clip((X - (b * L)[:, None]) / a, 0.0012, 1)
    P.GL[I] += 0.14 * 0.85 * (dA - dB) / (1 - 0.85 * dA) * pnt


def paint(P):
    """Boyadan önce: gizli dokuların ortam gölgesi; topun kendi eskitmesi (aa20j) kasa üstüne uyarlanır (ayaklarda çamur ve yer tozu
    azaltılır); sehpa muyluları gresli; kamyonun yüzeyi _type94.boya; üst yüzlerde az toz (kullanıcının görselleri koyu ve temiz)."""
    A.unhide_ao(P.AO, P.AOS, P.cover)
    A.mend_normals(sys._getframe(1).f_globals)
    K, lin, cv = P.K, P.lin_hex, P.cover
    x, y, z = P.x, P.y, P.z

    def near(h, tol=0.0004):
        return np.all(np.abs(P.C - lin(h)) < tol, axis=-1)
    for (h, h2) in ESKI.items():
        P.C[near(h)] = lin(h2)
    base = cv & (P.pid == P.PID['base'])
    gunb = np.zeros(cv.shape, bool)
    for h in (GUNC, A.HAND, A.WHC, A.SPR, A.TYRE, A.CRATE, A.WOODG, A.HOLE):
        gunb |= near(h)
    gunb |= ((P.cls == K.STEEL) | (P.cls == K.BRIGHT)) & (y > DH - 0.005) & (np.abs(x) < 0.80) & (z < 1.52) & (z > -0.95) & ~near(T.CHAINC)
    gunb &= base & (P.cls != K.CANVAS) & (P.pat != P_WEAVE)        # brandanın dokuma deseninde rengi tutan birkaç piksel
    trk = base & ~gunb
    guny = cv & ~base
    print('BOYA KANCASI: kamyon', int(trk.sum()), 'topun alt takimi', int(gunb.sum()), 'topun ustu', int(guny.sum()), flush=True)
    whl = gunb & (near(A.WHC) | near(A.TYRE)) & (y > DH + 0.02)
    crt = gunb & near(A.CRATE)
    stub = gunb & (P.cls == K.STEEL) & (np.abs(x) > 0.372) & (np.abs(x) < 0.50) & (np.abs(z + SZ) < 0.03) & (np.abs(y - DH - SY) < 0.03)
    foot = gunb & ~whl & ~crt & (y < DH + 0.30)
    for h in (A.HAND, A.WHC, A.SPR):
        P.C[(gunb | guny) & near(h)] = lin(YESIL[h])
    C0 = P.C.copy()

    # --- top: aa20j.paint iki kez, kasa tabanı yer sayılarak
    lists = {k: getattr(A, k)[:] for k in ('MAGS', 'WHEELS', 'CRATES')}
    oldleg, oldao = A.LEG, A.unhide_ao
    A.unhide_ao = lambda *a, **k: None
    try:
        for (mask, turn) in ((guny, False), (gunb, True)):
            R = (Ry(math.pi) if turn else ID4) @ Tr(0.0, -DH, 0.0)
            for k in lists:
                getattr(A, k)[:] = [R @ M for M in lists[k]]
            A.LEG = TRAIL if turn else oldleg
            q = _Gun(P, mask, turn)
            A.paint(q)
            c = np.maximum(q.C[mask], 0.0)
            if turn:
                # sandığın kapağı: aa20j koşucunun tahta aralığını kendi z'sinde geri alıyor, burada z ters: gerçek yerinde alınır
                kp = P.cls[mask] == K.WOOD
                kp &= (np.abs(P.ny[mask]) >= 0.6)
                kg = 0.35 * np.clip((P.n1[mask] - 0.4) / 0.3, 0, 1)
                fk = (0.95 * (1 - kg) + 1.1 * kg) / (0.475 * (1 - kg) + 1.1 * kg)
                g1, g0 = kp & (np.mod(-z[mask], 0.12) < 0.006), kp & (np.mod(z[mask], 0.12) < 0.006)
                c = c * np.where(g1, 1 / fk, 1.0)[:, None] * np.where(g0, fk, 1.0)[:, None]
                q.H[mask] += 0.003 * (g0.astype(np.float32) - g1)
            k = np.ones(cv.shape, np.float32)
            if turn:
                k[foot] = 0.55
                k[whl] = 0.75
            km = k[mask][:, None]
            P.C[mask] = np.clip(C0[mask] * (1 - km) + c * km, 0, 1)
            P.H[mask] = P.H[mask] * (1 - km[:, 0]) + q.H[mask] * km[:, 0]
            P.GL[mask] = P.GL[mask] * (1 - km[:, 0]) + q.GL[mask] * km[:, 0]
    finally:
        A.LEG, A.unhide_ao = oldleg, oldao
        for k, v in lists.items():
            getattr(A, k)[:] = v
    # muylular: sehpanın oluğunda gresli çelik
    if stub.any():
        gs = np.clip((P.fbm(x[stub] * 30, y[stub] * 12, z[stub] * 12, 3) - 0.38) / 0.16, 0, 1)
        P.C[stub] = P.C[stub] * (1 - (0.25 + 0.55 * gs))[:, None] + lin(0x2A2419) * (0.25 + 0.55 * gs)[:, None]
        P.GL[stub] += 0.22 - 0.10 * gs
    # ayakların altında kasa tahtasından bulaşan kuru toprak
    if foot.any():
        f = P.fbm(x[foot] * 14 + 2, y[foot] * 14, z[foot] * 14 + 5, 3)
        a = np.clip(1 - (y[foot] - DH) / 0.06, 0, 1) * (0.10 + 0.70 * np.clip((f - 0.42) / 0.2, 0, 1)) * 0.6
        P.C[foot] = P.C[foot] * (1 - a)[:, None] + lin(0x5E4E38) * a[:, None]

    # --- kamyon
    T.boya(P, trk, WEAR, DUST)

    # --- üst yüzler: topta, kaputta, tavanda ve kapaklarda az toz; çamurlukta, basamakta ve altta olduğu gibi
    kd = np.where(y > 1.035, 0.25, 0.80).astype(np.float32)
    kd = np.where(foot, 0.50, kd)
    kf = np.where(y > 1.035, 0.45, 0.70).astype(np.float32)
    az_toz(P, cv, kd, kf)
    nb = int((~np.isfinite(P.C)).sum() + (~np.isfinite(P.H)).sum())
    print('BOYA KANCASI bitti, NaN', nb, flush=True)
