# Type 94 altı tekerlekli kamyon (九四式六輪自動貨車, Isuzu 1934): type94.py'nin kamyonu (2026-12-25).
# Eksenler (m): x yan (+x aracın SOLU), y yukarı, z ileri; köken topun dönüş ekseni (kasanın ortası), zemin y = 0.
# Ölçüler (S/arac/cikti/type94/plan.md): belgeli 5,4 × 1,9 m, dingil mesafesi 3,35 m (bojinin ortasına), iz 1,50 / 1,45 m,
# lastik 34×6, kasa tabanı 1,2 m yüksek ve 4,6 m², yerden 28 cm (ja.wikipedia; JACAR C01001640000); gerisi 20 mm'lik topu
# taşıyan kamyonun yandan fotoğrafından (0,00704 m/px). Biçim: fabrika ve montaj fotoğrafları, Japonya Motorlu Araç Müzesi'ndeki
# araç, kullanıcının görselleri (yalnız yerleşim ve ayrıntı). Tahmin: kiriş kesitleri, kabin eni (1,41 m), motor, egzoz.
# Kod yardımcıları _btr152 (H), _gazmm_y (Y) ve _gazmm_kasa'dan salt okunur alınır.
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import lerp1
from _gazmm_kasa import flat, rect

CH = 0x363A2C              # şasi, akslar, yaylar, motor: aynı boya, yağ ve kirle kararmış
CANV = 0x8A7A50            # tavan ve yan perdeler: haki pamuklu branda
SEATC = 0x4A3B2A           # oturak (deri)
FLOORC = 0x4C4636          # kabin tabanı tahtası
LENS_C = 0xA3A89C
RED_L = 0x7A1A14
MIRROR = 0x8A9298
STAR_C = 0x9A7C40          # yıldız: donuk pirinç
CHAINC = 0x55534B

R_T, TW, RIM, WY = 0.432, 0.165, 0.279, 0.427
ZF, ZR1, ZR2 = 3.65, 0.855, -0.255
ZB = (ZR1 + ZR2) / 2       # bojinin ortası
XF, XR = 0.75, 0.725
XRL, YR0, YR1 = 0.385, 0.745, 0.895
DH = 1.20                  # kasa tabanının üstü
XB, ZBF, ZBR = 0.84, 1.625, -1.08      # tabanın yarım eni, ön ve arka kenarı
XC = 0.705                 # kabin yan yüzü
ZW = 2.645                 # kapının ve kabin yanının ön kenarı
ZD0, ZD1 = 2.072, 2.636    # kapı
YS, YW = 0.755, 1.575      # kabinin alt kenarı, belin üstü
ZCR = 1.70                 # kabin arka duvarı
ZHB = 1.630                # kasa ön kapağının arka yüzü
YHB = 1.83
ZK = ZCR + 0.062           # arka köşe yayının başı
GUNW = [(0.447, 1.680, 1.445), (-0.447, 1.680, 1.445)]   # topun sökülmüş tekerlekleri (merkez)
SPARE = (-0.825, 0.985, 2.70)
POSTS = [(0.755, 1.538, 0.063), (-0.755, 1.538, 0.063), (0.765, -1.000, 0.078), (-0.765, -1.000, 0.078)]   # x, z, ayak yarıçapı
POST_H = 0.60
EX_TIP = (-0.545, 0.44, 1.43)
EX_DIR = (0.0, -0.75, -0.66)
EXHAUST = [((-0.19, 0.92, 3.10), (-0.30, 0.67, 2.86), 0.027), ((-0.30, 0.67, 2.86), (-0.515, 0.650, 2.62), 0.030), ((-0.515, 0.650, 2.62), (-0.515, 0.650, 2.49), 0.027),
           ((-0.515, 0.650, 2.44), (-0.515, 0.650, 2.04), 0.074), ((-0.515, 0.650, 1.99), (-0.515, 0.645, 1.70), 0.024), ((-0.515, 0.645, 1.70), (-0.525, 0.610, 1.54), 0.024),
           ((-0.525, 0.610, 1.54), (-0.538, 0.520, 1.47), 0.024), ((-0.538, 0.520, 1.47), EX_TIP, 0.028)]      # boya kancası: ısı pası (uçlar, yarıçap)

TYRES = []                 # (merkez, yan): boya kancası
CHAINS = []


def hng(g, c, axis, r, L, knuckles=3, lvl=1):
    """Menteşe: boğumları sığ çentiklerle ayrılan tek silindir, uçlarında pimin konik başı (UV'de az ada)."""
    q = 0.45 * r
    prof = [(0.35 * r, -L / 2 - 0.3 * r), (r, -L / 2 + 0.3 * r)]
    for k in range(1, knuckles):
        t = -L / 2 + L * k / knuckles
        prof += [(r, t - q), (0.86 * r, t), (r, t + q)]
    prof += [(r, L / 2 - 0.3 * r), (0.35 * r, L / 2 + 0.3 * r)]
    lathe(g, (0, 0, 0), 'z', prof, None, PAINT, n=8, M=Tr(*c) @ frame(axis), lvl=lvl)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Alçak pahlı altıgen cıvata başı ya da somun: yanları eksene 44° yatar, tepesiyle birlikte UV'de tek ada (dik yanlı
    altıgenin yedi adası dokuyu boşa harcıyordu)."""
    R = s / math.sqrt(3)
    M = Tr(*c) @ frame(normal)
    b = 0.0
    if washer:
        b = 0.055 * s
        lathe(g, (0, 0, 0), 'z', [(0.80 * s, 0.0), (0.74 * s, b), (0.50 * s, b)], col, cls, n=10, M=M, lvl=lvl)
    k, t = (0.33, 0.36) if h else (0.26, 0.46)
    lathe(g, (0, 0, 0), 'z', [(R, b), (t * R, b + k * s), (0.0, b + k * s)], col, cls, n=6, M=M, lvl=lvl)


def nut_ring(g, c, normal, Rb, n, s, col=None, lvl=2):
    N = frame(normal)
    for k in range(n):
        a = 2 * math.pi * k / n
        nut(g, tuple(Vector(c) + (N @ Vector((Rb * math.cos(a), Rb * math.sin(a), 0.0)))), normal, s, col=col, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (UV'de tek ada)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (0.52 * r, 0.38 * r), (0.0, 0.54 * r)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        rv(g, tuple(p0.lerp(p1, i / max(1, n - 1))), normal, r, col, cls, lvl=lvl)


# ================================================================ şasi
def rails(g):
    """İki U kiriş (gövdesi dışta), öne doğru incelip tampona inen boynuzlar, traversler, perçinler, çeki kancaları."""
    a, b = 0.0275, 0.075
    path = [(0.640, 4.165), (0.668, 4.05), (0.730, 3.88), (0.795, 3.64), (0.820, 3.40), (0.820, ZBR + 0.02)]
    sc = [0.60, 0.70, 0.90, 1.0, 1.0, 1.0]
    for s in (1, -1):
        prof = [(-s * a, -b), (-s * a, b), (s * a, b), (s * a, b - 0.006), (-s * (a - 0.005), b - 0.006), (-s * (a - 0.005), -b + 0.006),
                (s * a, -b + 0.006), (s * a, -b)]
        sweep(g, [(s * XRL, y, z) for (y, z) in path], prof, CH, PAINT, lvl=0, scale=sc)
        for zz in (3.10, 2.75, 2.40, 1.95, 1.62, 1.30, -0.62, -0.90):
            for yy in (0.772, 0.868):
                rv(g, (s * (XRL + a), yy, zz), (s, 0, 0), 0.008, CH, PAINT)
        # ön çeki kancaları (kirişin dışında, tamponun arkasında)
        tube(g, [(s * 0.425, 0.70, 3.90), (s * 0.440, 0.665, 4.02), (s * 0.448, 0.640, 4.10), (s * 0.452, 0.655, 4.145), (s * 0.452, 0.695, 4.150)],
             0.014, CH, PAINT, n=8, lvl=1)
    for (zc, yc, lv) in ((3.86, 0.735, 0), (2.55, 0.82, 1), (1.72, 0.82, 1), (0.80, 0.82, 1), (-0.30, 0.82, 1)):
        boxr(g, -XRL + 0.02, XRL - 0.02, yc - 0.045, yc + 0.045, zc - 0.03, zc + 0.03, CH, PAINT, bev=0.004, lvl=lv)


def leaf(g, x, z0, z1, ym, camber, n, down=True, w=0.058, th=0.0095, lvl=1):
    """Yaprak yay demeti: bütün yapraklar ana yaprağın eğrisinde, kısalarak dizilir; her yaprağın yanı hafif bombeli (aralarında
    keskin çizgi), uçları pahlı. Demet tek ağ: iki yan, üst ve basamaklı alt (UV'de dört ada)."""
    zc, half, q = (z0 + z1) / 2, abs(z1 - z0) / 2, (1 if down else -1)
    Ls = [half * (1.0 - i * 0.78 / max(1, n - 1)) for i in range(n)]
    zs = [-v for v in Ls] + [0.0] + Ls[::-1]
    m = len(zs) - 1

    def c_(z):
        return ym + camber * (z / half) ** 2

    def P(s, i2, k, dz=0.0):
        """i2: yarım yaprak sırası (çift: yaprak arası, tek: yaprak ortası); k: durak."""
        z = zs[k] + dz
        return (x + s * (w / 2 - (0.0022 if i2 % 2 == 0 else 0.0)), c_(z) - q * (i2 - 1) * th / 2, zc + z)

    def E(i, k):
        """Yaprağın alt kenarı: kendi ucunda pah için içeride."""
        return 1.2 * th if k == i else -1.2 * th if k == m - i else 0.0
    side, flat_ = [], []
    for i in range(n):
        for k in range(i, m - i):
            for s in (1, -1):
                side.append(([P(s, 2 * i, k), P(s, 2 * i, k + 1), P(s, 2 * i + 1, k + 1), P(s, 2 * i + 1, k)], (s, 0, 0)))
                side.append(([P(s, 2 * i + 1, k), P(s, 2 * i + 1, k + 1), P(s, 2 * i + 2, k + 1, E(i, k + 1)), P(s, 2 * i + 2, k, E(i, k))], (s, 0, 0)))
        for (k, e) in ((i, -1), (m - i, 1)):
            # pahlı uç ve basamağın altı
            flat_.append(([P(1, 2 * i, k), P(1, 2 * i + 1, k), P(1, 2 * i + 2, k, E(i, k)), P(-1, 2 * i + 2, k, E(i, k)), P(-1, 2 * i + 1, k), P(-1, 2 * i, k)], (0, -q, e)))
            if i < n - 1:
                k2 = k - e
                flat_.append(([P(1, 2 * i + 2, k, E(i, k)), P(1, 2 * i + 2, k2), P(-1, 2 * i + 2, k2), P(-1, 2 * i + 2, k, E(i, k))], (0, -q, 0)))
    for k in range(m):
        flat_.append(([P(1, 0, k), P(1, 0, k + 1), P(-1, 0, k + 1), P(-1, 0, k)], (0, q, 0)))
    for k in (n - 1, n):
        i = n - 1
        flat_.append(([P(1, 2 * n, k, E(i, k)), P(1, 2 * n, k + 1, E(i, k + 1)), P(-1, 2 * n, k + 1, E(i, k + 1)), P(-1, 2 * n, k, E(i, k))], (0, -q, 0)))
    H.skin(g, side + flat_, CH, PAINT, lvl=lvl)
    for u in (-1, 1):
        cyl(g, (x, ym + camber + q * 0.012, zc + u * half), 0.024, w * 1.05, 'x', CH, PAINT, n=10, lvl=lvl)
    for u in (-0.55, 0.55):
        zz = u * half
        nk = sum(1 for v in Ls if v > abs(zz))
        box(g, (x, c_(zz) - q * (nk - 1) * th / 2, zc + zz), (w + 0.010, nk * th + 0.008, 0.018), CH, PAINT, lvl=2)


def front_axle(g):
    """Ön aks (çekişsiz, frensiz: fren yalnız arka dört tekerde): I kiriş, yaprak yaylar, rot, sağdan direksiyon."""
    pts = [(0.60, 0.425), (0.52, 0.402), (0.44, 0.382), (0.0, 0.378), (-0.44, 0.382), (-0.52, 0.402), (-0.60, 0.425)]
    sweep(g, [(x, y, ZF) for (x, y) in pts], ibeam(0.075, 0.052, 0.012, 0.014), CH, PAINT, lvl=0)
    for s in (1, -1):
        x = s * XRL
        leaf(g, x, ZF + 0.47, ZF - 0.47, 0.498, 0.058, 8)
        box(g, (x, 0.420, ZF), (0.085, 0.014, 0.13), CH, PAINT, bev=0.003, lvl=1)
        for dz in (-0.045, 0.045):
            for dx in (-0.036, 0.036):
                cylp(g, (x + dx, 0.405, ZF + dz), (x + dx, 0.520, ZF + dz), 0.006, CH, PAINT, n=6, lvl=2)
            box(g, (x, 0.513, ZF + dz), (0.086, 0.012, 0.016), CH, PAINT, lvl=1)
        for (zz, y1) in ((ZF + 0.47, 0.615), (ZF - 0.47, 0.75)):
            for dx in (-0.036, 0.036):
                boxr(g, x + dx - 0.004, x + dx + 0.004, 0.545, y1, zz - 0.022, zz + 0.022, CH, PAINT, lvl=1)
            cyl(g, (x, 0.568, zz), 0.010, 0.095, 'x', CH, PAINT, n=8, lvl=2)
        # dingil başı: aks pimi, muylu, porya kovanı
        cyl(g, (s * 0.605, 0.428, ZF), 0.030, 0.150, 'y', CH, PAINT, n=12, lvl=0)
        cylp(g, (s * 0.600, WY, ZF), (s * 0.700, WY, ZF), 0.040, CH, PAINT, n=14, lvl=1)
        lathe(g, (0, WY, ZF), 'x', [(0.045, s * 0.640), (0.085, s * 0.650), (0.090, s * 0.662), (0.090, s * 0.690), (0.060, s * 0.705)], CH, PAINT, n=18, lvl=1)
        grease(g, (s * 0.605, 0.505, ZF), (0, 1, 0))
        Y.bar(g, (s * 0.600, 0.372, ZF - 0.01), (s * 0.555, 0.372, ZF - 0.170), 0.030, 0.018, (0, 1, 0), CH, PAINT, lvl=1)
        sphere(g, (s * 0.555, 0.372, ZF - 0.170), 0.021, CH, PAINT, n=10, m=5, lvl=1)
    cylp(g, (0.555, 0.372, ZF - 0.170), (-0.555, 0.372, ZF - 0.170), 0.0135, CH, PAINT, n=8, lvl=1)
    # direksiyon kutusu sağ kirişin iç yanında, pitman kolu dışarıda, uzun rot sağ dingil koluna
    box(g, (-0.470, 0.80, 2.98), (0.10, 0.12, 0.15), CH, PAINT, bev=0.012, lvl=1)
    Y.bar(g, (-0.530, 0.79, 2.98), (-0.535, 0.60, 3.01), 0.034, 0.016, (1, 0, 0), CH, PAINT, lvl=1)
    tube(g, [(-0.535, 0.60, 3.01), (-0.560, 0.53, 3.32), (-0.580, 0.502, 3.53)], 0.0135, CH, PAINT, n=8, lvl=1)
    Y.bar(g, (-0.602, 0.495, ZF - 0.01), (-0.580, 0.502, 3.53), 0.030, 0.016, (0, 1, 0), CH, PAINT, lvl=1)
    for p in ((-0.535, 0.60, 3.01), (-0.580, 0.502, 3.53)):
        sphere(g, p, 0.022, CH, PAINT, n=10, m=5, lvl=1)
    g.oil.append(((-0.47, 0.75, 2.98), 0.10))


def bogie(g):
    """Arka boji: iki sonsuz vidalı aks (vida üstte: kardan milleri yüksekte), her yanda üstte ve altta ters yaprak yay, ortada
    dönen denge yatağı; fren kampanaları."""
    for za in (ZR1, ZR2):
        cylp(g, (-0.60, WY, za), (0.60, WY, za), 0.050, CH, PAINT, n=14, lvl=0)
        sphere(g, (0.0, WY, za), 0.148, CH, PAINT, n=20, m=10, lvl=0)
        cyl(g, (0.0, 0.590, za), 0.074, 0.30, 'z', CH, PAINT, n=16, bev=0.008, lvl=0)
        box(g, (0.0, 0.530, za), (0.17, 0.10, 0.19), CH, PAINT, bev=0.02, lvl=1)
        for e in (1, -1):
            cyl(g, (0.0, 0.590, za + e * 0.160), 0.050, 0.026, 'z', CH, PAINT, n=14, lvl=1)
            nut_ring(g, (0.0, 0.590, za + e * 0.151), (0, 0, e), 0.060, 6, 0.016, col=CH)
        torus(g, (0.0, WY, za), 'x', 0.150, 0.010, CH, PAINT, n=24, m=5, lvl=1)
        g.oil.append(((0.0, 0.34, za), 0.15))
        for s in (1, -1):
            # fren kampanası ve arkasındaki levha
            lathe(g, (0, WY, za), 'x', [(0.060, s * 0.578), (0.196, s * 0.580), (0.200, s * 0.586), (0.200, s * 0.594), (0.188, s * 0.597)], CH, PAINT,
                  n=22, lvl=0)
            lathe(g, (0, WY, za), 'x', [(0.186, s * 0.596), (0.190, s * 0.604), (0.190, s * 0.668), (0.182, s * 0.676), (0.080, s * 0.680)], CH, PAINT,
                  n=22, lvl=0)
            # yay oturağı: aksı saran döküm, üst ve alt yayın uç yatakları
            box(g, (s * 0.500, 0.455, za), (0.090, 0.235, 0.110), CH, PAINT, bev=0.010, lvl=0)
            for yy in (0.352, 0.560):
                cyl(g, (s * 0.500, yy, za), 0.024, 0.098, 'x', CH, PAINT, n=10, lvl=1)
            nut(g, (s * 0.545, 0.470, za + 0.035), (s, 0, 0), 0.020, col=CH, washer=False)
            nut(g, (s * 0.545, 0.470, za - 0.035), (s, 0, 0), 0.020, col=CH, washer=False)
    cylp(g, (-0.555, 0.565, ZB), (0.555, 0.565, ZB), 0.036, CH, PAINT, n=14, lvl=0)
    for s in (1, -1):
        x = s * 0.500
        leaf(g, x, ZR1, ZR2, 0.655, -0.095, 7, down=False)
        leaf(g, x, ZR1, ZR2, 0.445, -0.092, 5, down=False, lvl=1)
        box(g, (x, 0.565, ZB), (0.080, 0.150, 0.120), CH, PAINT, bev=0.010, lvl=0)
        for yy in (0.708, 0.427):
            box(g, (x, yy, ZB), (0.084, 0.014, 0.125), CH, PAINT, bev=0.003, lvl=1)
        for dz in (-0.045, 0.045):
            for dx in (-0.036, 0.036):
                cylp(g, (x + dx, 0.415, ZB + dz), (x + dx, 0.722, ZB + dz), 0.006, CH, PAINT, n=6, lvl=2)
        lathe(g, (s * 0.540, 0.565, ZB), (s, 0, 0), [(0.050, 0.0), (0.050, 0.014), (0.040, 0.022), (0.0, 0.024)], CH, PAINT, n=16, lvl=1)
        nut(g, (s * 0.564, 0.565, ZB), (s, 0, 0), 0.030, col=CH, washer=False, lvl=1)
        # denge yatağının kirişe bağlandığı üçgen konsol (iki yuvarlak delikli)
        a0, a1 = sorted((s * 0.4135, s * 0.4215))
        Y.plate3(g, H.fillet([(ZB - 0.19, 0.885), (ZB - 0.19, 0.76), (ZB - 0.065, 0.525), (ZB + 0.065, 0.525), (ZB + 0.19, 0.76), (ZB + 0.19, 0.885)],
                             [0.0, 0.03, 0.03, 0.03, 0.03, 0.0], n=3),
                 [circle(ZB - 0.085, 0.80, 0.022, 12), circle(ZB + 0.085, 0.80, 0.022, 12)], a0, a1, 'zy', CH, PAINT, lvl=0, edge_lvl=1)
        for (dz, yy) in ((-0.155, 0.86), (-0.05, 0.86), (0.05, 0.86), (0.155, 0.86), (0.0, 0.70)):
            nut(g, (s * 0.4215, yy, ZB + dz), (s, 0, 0), 0.020, col=CH, washer=False)
        # tork çubukları (aksın üstünden kirişin traversine)
        for (za, zt) in ((ZR1, 0.80), (ZR2, -0.30)):
            cylp(g, (s * 0.10, 0.655, za), (s * 0.22, 0.775, zt), 0.014, CH, PAINT, n=8, lvl=2)


def shaft(g, p0, p1, r=0.030):
    cylp(g, p0, p1, r, CH, PAINT, n=12, lvl=0)
    d = (Vector(p1) - Vector(p0)).normalized()
    for (p, e) in ((p0, 1), (p1, -1)):
        q = Vector(p) + d * e * 0.02
        cylp(g, tuple(q - d * 0.022), tuple(q + d * 0.022), 0.044, CH, PAINT, n=12, lvl=1)


def drive(g):
    """Motor (kaputun içinde, alttan görünür), vites kutusu, mil freni, kardan milleri, egzoz."""
    box(g, (0.0, 0.98, 3.31), (0.30, 0.50, 0.80), CH, PAINT, bev=0.03, lvl=1)
    prism(g, [(3.74, 0.76), (3.74, 0.66), (3.30, 0.585), (2.94, 0.585), (2.90, 0.76)], -0.15, 0.15, 'zy', CH, PAINT, bev=0.015, lvl=1)
    lathe_seg(g, (0.0, 0.80, 2.92), (0.0, 0.79, 2.70), [(0.0, 0.0), (0.205, 0.0), (0.155, 1.0), (0.0, 1.0)], CH, PAINT, n=16, lvl=1)
    box(g, (0.0, 0.77, 2.50), (0.23, 0.25, 0.42), CH, PAINT, bev=0.022, lvl=1)
    cyl(g, (0.0, 0.735, 2.265), 0.115, 0.060, 'z', CH, PAINT, n=22, lvl=1, bev=0.006)          # mil freni kampanası
    shaft(g, (0.0, 0.735, 2.23), (0.0, 0.595, ZR1 + 0.175))
    shaft(g, (0.0, 0.590, ZR1 - 0.175), (0.0, 0.590, ZR2 + 0.175), r=0.028)
    g.oil.append(((0.0, 0.60, 3.15), 0.22))
    g.oil.append(((0.0, 0.66, 2.45), 0.16))
    # egzoz (yeri tahmin): sağda, kirişle takım sandığı arasında; ucu arka tekerin önünde aşağı
    tube(g, [(-0.19, 0.92, 3.10), (-0.25, 0.78, 3.00), (-0.30, 0.67, 2.86), (-0.40, 0.650, 2.72), (-0.515, 0.650, 2.62), (-0.515, 0.650, 2.50)], 0.026,
         CH, PAINT, n=10, lvl=1)
    cyl(g, (-0.515, 0.650, 2.24), 0.072, 0.50, 'z', CH, PAINT, n=18, lvl=0, bev=0.010)
    tube(g, [(-0.515, 0.650, 1.98), (-0.515, 0.645, 1.70), (-0.525, 0.610, 1.54), (-0.538, 0.520, 1.47), EX_TIP], 0.023, CH, PAINT, n=10, lvl=0)
    lathe(g, EX_TIP, EX_DIR, [(0.021, -0.012), (0.027, 0.004), (0.027, 0.012), (0.020, 0.012), (0.020, -0.008)], CH, PAINT, n=12, lvl=1)
    for zz in (2.42, 2.06):
        torus(g, (-0.515, 0.650, zz), 'z', 0.0745, 0.006, CH, PAINT, n=18, m=4, lvl=2)
        Y.bar(g, (-0.500, 0.722, zz), (-0.415, 0.775, zz), 0.030, 0.006, (0, 0, 1), CH, PAINT, lvl=2)


# ================================================================ tekerler
def _annulus(g, x, hx, ro, no, holes, ri, ni, col=None, lvl=0):
    bm = bmesh.new()
    H.holed(bm, {}, [(x, p[0], p[1]) for p in Y.ring(ro, no)], [[(x, p[0], p[1]) for p in h] for h in holes] + [[(x, p[0], p[1]) for p in Y.ring(ri, ni)]],
            (hx, 0, 0))
    g.put(bm, col, PAINT, lvl=lvl)


def wheel94(g, spare=False):
    """34×6 lastik ve sekiz yuvarlak delikli disk jant (fabrika fotoğrafı): yerel mil x, dış yüz +x. Diş desenini boya kancası
    çizer. Yedekte porya yok: taşıyıcının pulu ve kelebek kolu."""
    side = [(RIM + 0.004, 0.0615), (0.302, 0.0765), (0.342, TW / 2), (0.383, 0.0800), (0.409, 0.0725), (0.4245, 0.0600), (0.4310, 0.0420)]
    prof = [(r, -x) for (r, x) in side] + [(R_T, 0.0)] + [(r, x) for (r, x) in reversed(side)]
    lathe(g, (0, 0, 0), 'x', prof, RUBBER_C, RUBBER, n=44, lvl=0)
    # jant: düz tabanlı, iki dudak; dışta kilit halkası
    lathe(g, (0, 0, 0), 'x', [(0.294, 0.0735), (0.287, 0.0768), (0.2805, 0.0718), (0.2745, 0.0750), (0.2625, 0.0655), (0.2605, 0.0400), (0.2605, -0.0520),
                              (0.288, -0.0750), (0.294, -0.0728)], None, PAINT, n=40, lvl=0)
    xo, xi = 0.034, 0.0295
    holes = [Y.ring(0.0345, 12, 0.0, 0.2125 * math.cos(2 * math.pi * k / 8), 0.2125 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    ro = 0.2605
    # ön yüz ve deliklerin içe kıvrık konik ağızları tek ada
    back = [Y.ring(0.0293, 12, 0.0, 0.2125 * math.cos(2 * math.pi * k / 8), 0.2125 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    bm = bmesh.new()
    vm = {}
    H.holed(bm, vm, [(xo, p[0], p[1]) for p in Y.ring(ro, 40)], [[(xo, p[0], p[1]) for p in h] for h in holes] + [[(xo, p[0], p[1]) for p in Y.ring(0.163, 28)]], (1, 0, 0))
    for (h, hb) in zip(holes, back):
        for j in range(len(h)):
            j2 = (j + 1) % len(h)
            H.addf(bm, vm, [(xo, h[j][0], h[j][1]), (xo, h[j2][0], h[j2][1]), (xi, hb[j2][0], hb[j2][1]), (xi, hb[j][0], hb[j][1])], (1, 0, 0))
    g.put(bm, None, PAINT, lvl=0)
    _annulus(g, xi, -1, ro, 40, back, 0.080, 20)
    # basamaklı orta: konik geçiş ve bijon tablası
    lathe(g, (0, 0, 0), 'x', [(0.163, xo), (0.153, 0.045), (0.150, 0.047), (0.084, 0.047)], None, PAINT, n=28, lvl=0)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        nut(g, (0.047, 0.1205 * math.cos(a), 0.1205 * math.sin(a)), (1, 0, 0), 0.026, h=0.018, col=None, washer=False, lvl=2)
    if spare:
        # taşıyıcının ortadaki pulu ve kelebek kolu
        lathe(g, (0, 0, 0), 'x', [(0.086, 0.047), (0.086, 0.054), (0.080, 0.058), (0.030, 0.058), (0.028, 0.074), (0.0, 0.076)], None, PAINT, n=20, lvl=0)
        lathe(g, (0, 0, 0), 'x', [(0.0, xi - 0.060), (0.082, xi - 0.060), (0.082, xi)], None, PAINT, n=20, lvl=1)
        return
    # porya: dış bilezik, karanlık boşluk, altı köşe başlıklı kapak
    lathe(g, (0, 0, 0), 'x', [(0.084, 0.047), (0.084, 0.066), (0.080, 0.070), (0.068, 0.070), (0.064, 0.066), (0.062, 0.052), (0.046, 0.050)], None, PAINT,
          n=24, lvl=0)
    lathe(g, (0, 0, 0), 'x', [(0.050, 0.050), (0.050, 0.078), (0.047, 0.083)], None, PAINT, n=16, lvl=1)
    lathe(g, (0, 0, 0), 'x', [(0.0475, 0.080), (0.0475, 0.106), (0.042, 0.113), (0.020, 0.115), (0.0, 0.1155)], None, PAINT, n=6, lvl=0)
    lathe(g, (0, 0, 0), 'x', [(0.080, xi), (0.070, xi - 0.050), (0.0, xi - 0.052)], CH, PAINT, n=16, lvl=1)


def wheels(g):
    H.RUST_SRC.clear()
    H.WHEELS.clear()
    TYRES.clear()
    CHAINS.clear()
    ph = [0.20, 1.07, 0.55, 0.0, 0.81, 0.33]
    k = 0
    for (x, z) in ((XF, ZF), (XR, ZR1), (XR, ZR2)):
        for s in (1, -1):
            c = (s * x, WY, z)
            TYRES.append((c, s, 'yol'))
            with g.at(Tr(*c) @ (ID if s > 0 else Ry(math.pi)) @ Rx(ph[k])):
                wheel94(g)
            g.oil.append(((s * (x + 0.09), WY - 0.02, z), 0.055))
            k += 1
    # yedek teker sağda, kapının önünde: basamaktaki beşikte; diskinin çukur yüzü dışarı
    c = SPARE
    TYRES.append((c, 1, 'yedek'))
    with g.at(Tr(*c) @ Rx(0.21)):
        wheel94(g, spare=True)
    # dışa bakan (çukur) yüzde taşıyıcının pulu, bijonlar ve kelebek kolu
    xf = c[0] + 0.028
    lathe(g, (0, c[1], c[2]), 'x', [(0.080, xf - 0.0005), (0.080, xf - 0.010), (0.074, xf - 0.014), (0.0, xf - 0.015)], None, PAINT, n=20, lvl=0)
    for k in range(8):
        a = 2 * math.pi * (k + 0.3) / 8
        nut(g, (xf, c[1] + 0.1205 * math.sin(a), c[2] + 0.1205 * math.cos(a)), (-1, 0, 0), 0.022, col=None, washer=False)
    cyl(g, (xf - 0.022, c[1], c[2]), 0.016, 0.018, 'x', None, PAINT, n=10, lvl=1)
    cylp(g, (xf - 0.030, c[1] - 0.055, c[2] - 0.010), (xf - 0.030, c[1] + 0.045, c[2] + 0.008), 0.009, None, PAINT, n=8, lvl=1)


# ================================================================ çamurluklar, basamaklar, takım sandıkları
FEND = [(4.215, 0.795), (4.165, 0.872), (4.075, 0.942), (3.940, 0.993), (3.770, 1.018), (3.590, 1.012), (3.420, 0.975), (3.260, 0.906),
        (3.105, 0.802), (2.965, 0.682), (2.855, 0.572), (2.770, 0.488), (2.700, 0.434)]
XO = 0.868
XI = 0.610                 # basamağın iç kenarı


def arc_rows(P, n):
    L = [0.0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
    out = []
    for k in range(n):
        d = L[-1] * k / (n - 1)
        i = 1
        while i < len(L) - 1 and L[i] < d:
            i += 1
        t = (d - L[i - 1]) / (L[i] - L[i - 1])
        out.append((P[i - 1][0] + (P[i][0] - P[i - 1][0]) * t, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * t))
    return out


def fend_y(z):
    return lerp1([p[0] for p in reversed(FEND)], [p[1] for p in reversed(FEND)], z)


def fend_xin(z):
    return lerp1([2.70, 2.90, 3.25, 3.90, 4.215], [XI, 0.600, 0.555, 0.530, 0.530], z)


FZ = [2.895, 3.10, 3.26, 3.50, 3.78, 3.86, 3.91, 3.97, 4.06, 4.215]
FEX = [0.572, 0.514, 0.470, 0.415, 0.342, 0.338, 0.345, 0.395, 0.418, 0.418]     # iç sacın ucu: kaputun alt kenarı, radyatör, kiriş
FEY = [0.905, 0.905, 0.905, 0.905, 0.900, 0.880, 0.840, 0.770, 0.700, 0.640]
FCX = [0.578, 0.530, 0.492, 0.462, 0.425, 0.425, 0.430, 0.440, 0.446, 0.446]     # iç dönüşün denetim noktası
FCY = [0.640, 0.800, 0.900, 0.965, 0.962, 0.952, 0.945, 0.930, 0.890, 0.800]


def fend_in(z, yc, t, s):
    """Çamurluğun içe dönen kısmı: sırtın iç kenarından (t 0) kaputun alt kenarına, önde kirişe (t 1)."""
    a = fend_pt(z, yc, 0.0, 1)
    c = (lerp1(FZ, FCX, z), min(lerp1(FZ, FCY, z), a[1] - 0.002))
    e = (lerp1(FZ, FEX, z), lerp1(FZ, FEY, z))
    x = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * e[0]
    y = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]
    zz = z
    if z > 3.95:                       # ön kenar içeride geriye çekilir
        zz = 3.95 + (z - 3.95) * (1 - 0.30 * t * t)
    return (s * x, y, zz)


def fend_pt(z, yc, u, s):
    """u 0 iç kenar … 1 dış kenar: hafif bombeli sırt, dışta aşağı dönen etek; basamağa yaklaşınca düzleşir."""
    xi = fend_xin(z)
    f = min(1.0, max(0.0, (z - 2.72) / 0.45))
    x = xi + (XO - xi) * u
    y = yc - 0.020 * f * (2 * u - 0.75) ** 2
    if u > 0.62:
        k = (u - 0.62) / 0.38
        y -= 0.058 * f * k ** 2.2
        x -= 0.010 * f * k * k
    if u < 0.12:
        y -= 0.010 * f * (1 - u / 0.12)
    return (s * x, y, z)


US = (0.0, 0.10, 0.28, 0.46, 0.62, 0.74, 0.84, 0.92, 0.97, 1.0)


def hood_w(z):
    return lerp1([2.640, 2.760, 2.890, 3.345, 3.800], [0.688, 0.630, 0.574, 0.452, 0.340], z)


def hood_yt(z):
    return lerp1([2.640, 2.890, 3.345, 3.800], [1.578, 1.556, 1.500, 1.435], z)


def hood_rc(z):
    return lerp1([2.640, 3.800], [0.125, 0.095], z)


def hood_sect(z, yb, d=0.0, ns=3, nc=5, nt=8):
    """Kaput kesiti: +x alt kenardan üstten −x alt kenara (yan dik, köşe yayı, bombeli üst). d: dışa kaydırma."""
    w, yt, rc = hood_w(z) + d, hood_yt(z) + d, hood_rc(z)
    cr = 0.028
    y1 = yt - rc - cr
    xc = w - rc
    right = [(w, yb + (y1 - yb) * k / (ns - 1)) for k in range(ns)]
    right += [(xc + rc * math.cos(a), y1 + rc * math.sin(a)) for a in [math.pi / 2 * k / nc for k in range(1, nc + 1)]]
    top = []
    for k in range(1, nt):
        x = xc - 2 * xc * k / nt
        top.append((x, yt - cr * (x / xc) ** 2))
    left = [(-p[0], p[1]) for p in reversed(right)]
    return right + top + left


def hood_hint(p):
    return (p[0], (p[1] - 1.05) * 1.0, 0.0)


def bead_y(z):
    return hood_yt(z) - hood_rc(z) - 0.028 - 0.004


YHB0 = 0.905               # kaputun alt kenarı


def front_fenders(g):
    """Tek parça basık sac: dış etek, bombeli sırt, içe dönüp kaputun alt kenarına, radyatörün önünde kirişe inen iç yanak
    (müzedeki araç, kullanıcının ön görseli)."""
    rows = arc_rows(FEND, 27)
    TT = (1.0, 0.80, 0.60, 0.42, 0.25, 0.10)
    for s in (1, -1):
        grid, skirt = [], []
        for (z, yc) in rows:
            c = [fend_pt(z, yc, u, s) for u in US]
            if z >= 2.895:
                c = [fend_in(z, yc, t, s) for t in TT] + c
            grid.append(c)
        n1 = sum(1 for r in grid if len(r) > len(US))
        # iç sac torpidonun altına 15 mm girer (arada ışık sızmasın)
        q = 2.880
        grid.insert(n1, [fend_in(q, fend_y(q), t, s) for t in TT] + [fend_pt(q, fend_y(q), u, s) for u in US])
        n1 += 1

        def hint(p, s=s):
            if abs(p[0]) > 0.55:
                return (s * 0.3, 1.0, 0.15 if p[2] > 3.9 else 0.0)
            return (s * lerp1([3.25, 3.50, 3.90], [1.6, 0.0, -1.6], p[2]), 1.0, 0.0)
        Y.sheet(g, grid[:n1], hint, t=0.004, lvl=0, edge_lvl=1, liner_lvl=1)
        Y.sheet(g, [r[-len(US):] for r in grid[n1 - 1:]], hint, t=0.004, lvl=0, edges=(False, True, True, True), edge_lvl=1, liner_lvl=1)
        tube(g, [r[-1] for r in grid], 0.0080, None, PAINT, n=6, lvl=1)
        tube(g, [(q[0], q[1], q[2]) for q in grid[0]], 0.0065, None, PAINT, n=6, lvl=1)
        # tekerin iç yanında kirişe inen perde (motorun içi görünmesin)
        fl = []
        for k in range(9):
            z = 3.13 + (3.93 - 3.13) * k / 8
            q = fend_in(z, fend_y(z), 0.35, s)
            yb = lerp1([3.13, 3.40, 3.70, 3.95], [0.80, 0.80, 0.79, 0.72], z)
            fl.append([(q[0], q[1] - 0.005, z), (s * 0.418, min(yb, q[1] - 0.02), z)])
        Y.sheet(g, fl, lambda p, s=s: (s, 0.0, 0.0), t=0.002, lvl=0, edges=(True, True, False, False), liner_lvl=1)
        for zz in (3.24, 3.48, 3.72):
            q = fend_in(zz, fend_y(zz), 0.92, s)
            rv(g, (q[0], q[1] + 0.002, zz), (-s * 0.1, 1, 0), 0.006)


def running_boards(g):
    for s in (1, -1):
        xa, xb = sorted((s * XI, s * XO))
        Y.plate3(g, rect(xa, 1.545, xb, 2.700), [], 0.409, 0.434, 'xz', None, PAINT, lvl=0, pat=P_TREAD, edge_lvl=0)
        for zz in (2.52, 1.62):
            # basamağın ayakları: kirişe kalkan iki yassı kol
            tube(g, [(s * 0.850, 0.398, zz), (s * 0.600, 0.398, zz), (s * 0.505, 0.470, zz), (s * 0.420, 0.755, zz)], 0.012, CH, PAINT, n=6, lvl=1)
        for zz in (2.55, 2.35):
            cylp(g, (s * 0.640, 0.434, zz), (s * 0.560, 0.765, zz), 0.009, None, PAINT, n=6, lvl=1)
        cylp(g, (s * 0.606, 0.575, 2.55), (s * 0.606, 0.575, 2.35), 0.008, None, PAINT, n=6, lvl=1)
        toolbox(g, s)


def toolbox(g, s):
    """Basamakta üstü açık sac kutu, içinde bombeli sırtlı bidon ve yuvarlak kapağı; ağzı kıvrık, ön alt kenarda üç menteşe,
    bidondan kasa kenarına ince tel (kullanıcının iki yandan görseli)."""
    x0, x1 = 0.620, 0.862
    z0, z1, y0, y1 = 1.560, 2.115, 0.434, 0.676
    zc, t = (z0 + z1) / 2, 0.004

    def walls(d, yb, sg):
        a0, a1, c0, c1 = s * (x0 + d), s * (x1 - d), z0 + d, z1 - d
        return [([(a1, yb, c0), (a1, yb, c1), (a1, y1, c1), (a1, y1, c0)], (sg * s, 0, 0)), ([(a0, yb, c0), (a0, yb, c1), (a0, y1, c1), (a0, y1, c0)], (-sg * s, 0, 0)),
                ([(a0, yb, c0), (a1, yb, c0), (a1, y1, c0), (a0, y1, c0)], (0, 0, -sg)), ([(a0, yb, c1), (a1, yb, c1), (a1, y1, c1), (a0, y1, c1)], (0, 0, sg))]
    H.skin(g, walls(0.0, y0, 1), None, PAINT, lvl=0)
    H.skin(g, walls(t, y1 - 0.150, -1), None, PAINT, lvl=0)
    for (a, b) in ((x0 - 0.003, x0 + 0.006), (x1 - 0.006, x1 + 0.003)):
        boxr(g, min(s * a, s * b), max(s * a, s * b), y1 - 0.010, y1 + 0.003, z0 - 0.003, z1 + 0.003, None, PAINT, bev=0.002, lvl=0)
    xa, xb = sorted((s * (x0 + 0.006), s * (x1 - 0.006)))
    for (a, b) in ((z0 - 0.003, z0 + 0.006), (z1 - 0.006, z1 + 0.003)):
        boxr(H.Drop(g, (1, 0, 0), (-1, 0, 0)), xa, xb, y1 - 0.010, y1 + 0.003, a, b, None, PAINT, bev=0.002, lvl=0)
    # bidon: kutunun ağzından biraz taşan bombeli sırt
    xa, xb = sorted((s * (x0 + 0.016), s * (x1 - 0.018)))
    boxr(H.Drop(g, (0, -1, 0)), xa, xb, y1 - 0.150, y1 + 0.012, z0 + 0.020, z1 - 0.020, None, PAINT, bev=0.045, seg=3, lvl=0)
    zk = zc + 0.012
    lathe(g, (s * 0.742, y1 + 0.010, zk), 'y', [(0.026, 0.0), (0.026, 0.012), (0.034, 0.014), (0.035, 0.024), (0.031, 0.029), (0.0, 0.030)], None, PAINT, n=16, lvl=0)
    tube(g, [(s * 0.742, y1 + 0.034, zk - 0.030), (s * 0.748, y1 + 0.022, zk - 0.090), (s * 0.790, y1 + 0.030, zk - 0.150), (s * 0.842, 0.800, 1.668), (s * 0.848, 1.115, 1.664)],
         0.0042, STEEL_C, STEEL, n=6, lvl=1)
    H.rust_at((s * 0.742, y1 + 0.012, zk), 0.020, 0.02)
    xf = s * x1
    for zz in (z0 + 0.075, zc, z1 - 0.075):
        hng(g, (xf + s * 0.006, y0 + 0.010, zz), 'z', 0.0065, 0.066, knuckles=3, lvl=1)
        boxr(H.Drop(g, (-s, 0, 0)), min(xf, xf + s * 0.004), max(xf, xf + s * 0.004), y0 + 0.010, y0 + 0.036, zz - 0.033, zz + 0.033, None, PAINT, lvl=1)
        H.rust_at((xf + s * 0.004, y0 + 0.030, zz), 0.030, 0.03)


RFEND = [(1.545, 0.425), (1.515, 0.545), (1.455, 0.680), (1.360, 0.805), (1.235, 0.902), (1.080, 0.955), (0.900, 0.975), (0.300, 0.975), (-0.300, 0.975),
         (-0.480, 0.965), (-0.620, 0.915), (-0.745, 0.820), (-0.845, 0.690), (-0.915, 0.560), (-0.955, 0.455)]
RXI, RXO = 0.600, 0.885


def rear_fenders(g):
    """İki arka tekerin üstünden geçen tek parça çamurluk (montaj fotoğrafı): düz bant, dış kenarı aşağı dönük."""
    rows = arc_rows(RFEND, 27)
    us = (0.0, 0.5, 0.86, 0.96, 1.0)
    for s in (1, -1):
        grid = []
        for i, (z, y) in enumerate(rows):
            a, b = rows[max(i - 1, 0)], rows[min(i + 1, len(rows) - 1)]
            t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
            n = Vector((-t.y, t.x))
            if n.y < 0 or (abs(n.y) < 0.2 and n.x * (z - ZB) < 0):
                n = -n
            r = []
            for u in us:
                x = RXI + (RXO - RXI) * u
                h = 0.0 if u < 0.8 else -0.026 * ((u - 0.8) / 0.2) ** 1.6
                r.append((s * x, y + n.y * h, z + n.x * h))
            grid.append(r)
        Y.sheet(g, grid, lambda p: (0.0, 1.0, (p[2] - ZB) * 1.4), t=0.004, lvl=0, edge_lvl=1, liner_lvl=1)
        tube(g, [grid[i][-1] for i in range(len(grid))], 0.0065, None, PAINT, n=6, lvl=1)
        for zz in (1.18, 0.30, -0.55):
            y = lerp1([-0.955, -0.745, -0.48, 1.08, 1.235, 1.36], [0.455, 0.82, 0.965, 0.955, 0.902, 0.805], zz)
            Y.bar(g, (s * 0.418, y - 0.030 if zz != 0.30 else 0.955, zz), (s * (RXO - 0.05), y - 0.030 if zz != 0.30 else 0.962, zz), 0.030, 0.006, (0, 1, 0), CH,
                  PAINT, lvl=1)
    # sağ arka: kırmızı lamba ve boş plaka (gerçek araçta yıldız ve birlik/araç numarası: yazılmadı)
    zt = -0.955
    Y.bar(g, (-0.660, 0.560, zt - 0.045), (-0.660, 0.800, zt + 0.075), 0.022, 0.005, (0, 0, -1), None, PAINT, lvl=1)
    Y.bar(g, (-0.840, 0.560, zt - 0.045), (-0.840, 0.800, zt + 0.075), 0.022, 0.005, (0, 0, -1), None, PAINT, lvl=1)
    boxr(g, -0.905, -0.595, 0.580, 0.735, zt - 0.055, zt - 0.049, None, PAINT, bev=0.0015, lvl=0)
    for (xx, yy) in ((-0.885, 0.716), (-0.615, 0.716)):
        nut(g, (xx, yy, zt - 0.055), (0, 0, -1), 0.016, washer=True)
        H.rust_at((xx, yy - 0.01, zt - 0.055), 0.008, 0.07)
    lathe(g, (-0.755, 0.835, zt - 0.030), (0, 0, -1), [(0.0, -0.030), (0.034, -0.030), (0.046, -0.014), (0.050, 0.0), (0.050, 0.022), (0.043, 0.027)], None, PAINT, n=18, lvl=0)
    lathe(g, (-0.755, 0.835, zt - 0.030), (0, 0, -1), [(0.044, 0.020), (0.036, 0.029), (0.0, 0.033)], RED_L, GLASS, n=16, lvl=0)
    Y.bar(g, (-0.755, 0.800, zt - 0.005), (-0.755, 0.740, zt - 0.035), 0.020, 0.005, (0, 0, -1), None, PAINT, lvl=1)
    tube(g, [(-0.755, 0.84, zt), (-0.750, 0.93, zt + 0.02), (-0.70, 1.05, zt + 0.03), (-0.62, 1.085, zt + 0.10)], 0.0045, BLACK_C, RUBBER, n=6, lvl=2)


# ================================================================ kaput, torpido, radyatör, farlar, tampon
def bonnet(g):
    rows = []
    for k in range(9):
        z = 2.878 if k == 0 else 2.900 + (3.800 - 2.900) * k / 8       # arka kenar torpidonun altına girer
        rows.append([(x, y, z) for (x, y) in hood_sect(z, YHB0)])
    Y.sheet(g, rows, hood_hint, t=0.003, lvl=0, edges=(False, False, True, True), liner=False, edge_lvl=1)
    # orta menteşe, radyatörün arkasında yaka, yanlarda kabartma çizgi
    sweep(H.Drop(g, (0, -1, 0)), [(0.0, hood_yt(z), z) for z in (2.905, 3.20, 3.50, 3.792)],
          [(-0.019, -0.001), (0.019, -0.001), (0.017, 0.0030), (0.0085, 0.0036), (0.0070, 0.0095), (0.0, 0.0122), (-0.0070, 0.0095), (-0.0085, 0.0036), (-0.017, 0.0030)],
          None, PAINT, lvl=1, up=(0, 1, 0))
    for s in (1, -1):
        for (zs_, d) in (((2.912, 3.13, 3.345, 3.57, 3.780), 0.0), ((2.650, 2.700, 2.760, 2.830, 2.890), 0.004)):
            for (dy, h) in ((0.0, 0.0095), (-0.026, 0.0055)):
                P = [(s * (hood_w(z) + d), bead_y(z) + dy, z) for z in zs_]
                sweep(H.Drop(g, (-s, 0, -0.25)), P, [(-0.0085, -0.001), (0.0085, -0.001), (0.0045, h * 0.8), (-0.0045, h * 0.8)] if dy == 0 else
                      [(-0.0035, -0.001), (0.0035, -0.001), (0.0, 0.0040)], None, PAINT, caps=True, lvl=1, up=(s, 0.05, 0.25))
        louvres(g, s)
        # kaput mandalı (arka alt köşede: dik kol ve kanca)
        zz, x0 = 2.965, hood_w(2.965)
        box(g, (s * (x0 + 0.006), 0.935, zz), (0.014, 0.036, 0.040), None, PAINT, bev=0.002, lvl=1)
        lever(g, (s * (x0 + 0.016), 0.935, zz), (s * (x0 + 0.020), 1.035, zz + 0.004), 0.006, knob=None, col=STEEL_C, cls=STEEL, lvl=1)
        box(g, (s * (x0 + 0.018), 1.040, zz + 0.004), (0.018, 0.014, 0.034), STEEL_C, STEEL, bev=0.002, lvl=1)
        H.rust_at((s * x0, 0.92, zz), 0.010, 0.10)
    # torpido: kaputtan 3 mm taşar (kaputun arka kenarı onun altına girer), ön cama ve kapıya genişler
    rows = []
    for z in (2.640, 2.700, 2.760, 2.830, 2.895):
        rows.append([(x, y, z) for (x, y) in hood_sect(z, min(YS, fend_y(max(z, 2.701)) - 0.004), d=0.004)])
    Y.sheet(g, rows, hood_hint, t=0.006, lvl=0, edges=(True, True, True, True), liner=True, edge_lvl=0, liner_lvl=1)
    for s in (1, -1):
        # havalandırma kapağı ve torpido perçinleri
        for yy in (0.82, 1.00, 1.18, 1.34):
            rv(g, (s * (hood_w(2.87) + 0.004), yy, 2.875), (s, 0, 0.35), 0.006)
    lathe(g, (0.0, hood_yt(2.76) + 0.002, 2.76), 'y', [(0.045, -0.004), (0.045, 0.010), (0.040, 0.016), (0.0, 0.018)], None, PAINT, n=18, lvl=1)


def louvres(g, s):
    """Yan panjurlar: önü sacla aynı yüzde, arkası dışarıda dudak; ağzı (arkaya bakan yüz) kara. Çevresinde basık çerçeve."""
    y0, y1 = 1.035, 1.268
    NL = 26
    slope, dark = [], []
    for k in range(NL):
        zl = 3.055 + (3.645 - 3.055) * k / (NL - 1)
        dw = (hood_w(zl + 0.01) - hood_w(zl - 0.01)) / 0.02
        ef = Vector((s * dw, 0.0, 1.0)).normalized()
        ns = Vector((s * 1.0, 0.0, -dw)).normalized()
        B = Vector((s * hood_w(zl), 0.0, zl))

        def P(f, h, y):
            q = B + ef * f + ns * h
            return (q.x, y, q.z)
        a0, a1, b0, b1 = P(0.0105, 0.0, y0 + 0.004), P(0.0105, 0.0, y1 - 0.004), P(-0.0070, 0.0080, y1 - 0.010), P(-0.0070, 0.0080, y0 + 0.010)
        slope.append(([a0, a1, b0, b1], tuple(ns + ef * 0.6)))
        slope.append(([a1, P(-0.0070, 0.0, y1), b0], tuple(ns)))
        slope.append(([a0, b1, P(-0.0070, 0.0, y0)], tuple(ns)))
        dark.append(([P(-0.0070, 0.0, y0), b1, b0, P(-0.0070, 0.0, y1)], tuple(-ef)))
    H.skin(g, slope, None, PAINT, lvl=1)
    H.skin(g, dark, 0x15150F, BLACK, lvl=1)
    # panjurların altında yatay tutamak (müzedeki araç)
    zc = 3.300
    x0 = hood_w(zc)
    dw = (hood_w(zc + 0.05) - hood_w(zc - 0.05)) / 0.10
    ov = [(zc + 0.044 * math.cos(a), 0.965 + 0.019 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(12)]]
    tube(g, [(s * (x0 + dw * (z - zc) + 0.0065), y, z) for (z, y) in ov + [ov[0]]], 0.0048, None, PAINT, n=6, lvl=1, caps=False)
    for sg in (1, -1):
        z = zc + sg * 0.044
        box(g, (s * (x0 + dw * (z - zc) + 0.004), 0.965, z), (0.012, 0.020, 0.012), None, PAINT, bev=0.002, lvl=1)


SHELL = [(0.0, 1.435), (0.150, 1.431), (0.245, 1.416), (0.300, 1.390), (0.330, 1.350), (0.340, 1.300), (0.341, 1.100), (0.341, 0.925), (0.330, 0.880),
         (0.290, 0.815), (0.225, 0.752), (0.150, 0.702), (0.075, 0.666), (0.0, 0.652)]


def shell_loop(d=0.0):
    """Radyatör kabuğunun ön görünüşü (kapalı): sağ üstten saat yönünün tersine; d içeri kaydırma."""
    pts = [(x, y) for (x, y) in SHELL] + [(-x, y) for (x, y) in reversed(SHELL[1:-1])]
    if d == 0.0:
        return pts
    out = []
    n = len(pts)
    for i in range(n):
        a, b = Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x))
        c = Vector(pts[i])
        if nn.dot(Vector((0.0, 1.05)) - c) < 0:
            nn = -nn
        q = c + nn * d
        out.append((q.x, q.y))
    return out


def zgr(x, z0=3.918, k=0.022):
    """Izgaranın hafif öne kırık yüzü (ortada ileride)."""
    return z0 + k * (1 - min(abs(x) / 0.31, 1.0))


GR_HALF = [(0.017, 1.262), (0.030, 1.318), (0.062, 1.352), (0.110, 1.366), (0.200, 1.362), (0.248, 1.344), (0.274, 1.312), (0.283, 1.270), (0.283, 0.945),
           (0.272, 0.908), (0.238, 0.862), (0.185, 0.812), (0.120, 0.768), (0.064, 0.740), (0.046, 0.752), (0.040, 0.800), (0.017, 0.812)]


def in_poly(poly, x):
    """x'te çokgenin alt ve üst y'si (dışbükey sayılır)."""
    ys = []
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (x0 - x) * (x1 - x) <= 0 and abs(x1 - x0) > 1e-9:
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return (min(ys), max(ys)) if ys else None


def radiator(g):
    # kabuk: yandan öne yuvarlanan çember, sonra iki eğik ön yüz (ortada kırık), ızgara delikleri
    loops = [(3.795, 0.0), (3.872, 0.0), (3.898, 0.006), (3.912, 0.020)]
    rows = []
    for (z, d) in loops:
        P = shell_loop(d)
        k = 0.022 * min(1.0, max(0.0, (z - 3.872) / 0.040))
        rows.append([(x, y, z + k * (1 - min(abs(x) / 0.321, 1.0))) for (x, y) in P + [P[0]]])
    Y.sheet(g, rows, lambda p: (p[0], p[1] - 1.05, 0.25 if p[2] > 3.88 else 0.0), t=0.003, lvl=0, edges=(True, False, False, False), liner=False, edge_lvl=1)
    L = shell_loop(0.020)
    half_n = len(SHELL)
    for s in (1, -1):
        # yarının dış çevresi: üst ortadan yana, alt ortaya; orta çizgiyle kapanır
        outer = [(abs(x) * s, y) for (x, y) in L[:half_n]]
        h = [(s * x, y) for (x, y) in GR_HALF]
        n = Vector((s * 0.022 / 0.31, 0.0, 1.0)).normalized()

        def z_(x):
            return 3.912 + 0.022 * (1 - abs(x) / 0.321)
        bm = bmesh.new()
        H.holed(bm, {}, [(x, y, z_(x)) for (x, y) in outer], [[(x, y, z_(x)) for (x, y) in h]], tuple(n))
        g.put(bm, None, PAINT, lvl=0)
        # deliğin kenar şeridi (içe 14 mm)
        polys = []
        cx, cy = s * 0.15, 1.05
        for i in range(len(h)):
            a, b = h[i], h[(i + 1) % len(h)]
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            polys.append(([(a[0], a[1], z_(a[0])), (b[0], b[1], z_(b[0])), (b[0], b[1], z_(b[0]) - 0.016), (a[0], a[1], z_(a[0]) - 0.016)], (cx - m[0], cy - m[1], 0)))
        H.skin(g, polys, None, PAINT, lvl=1)
        # dik çıtalar
        with g.lvl(1):
            for k in range(11):
                x = 0.033 + 0.0238 * k
                r = in_poly(GR_HALF, x)
                if not r:
                    continue
                zc = z_(x) - 0.010
                sweep(H.Drop(g, (0, 0, -1)), [(s * x, r[0] - 0.004, zc), (s * x, r[1] + 0.004, zc)], [(-0.0046, -0.0012), (0.0046, -0.0012), (0.0, 0.0028)],
                      None, PAINT, caps=False, up=(0, 0, 1))
            for yy in (1.165, 0.925):
                cylp(g, (s * 0.016, yy, z_(0.016) + 0.001), (s * 0.283, yy, z_(0.283) + 0.001), 0.0042, None, PAINT, n=6)
    # orta çubuk, krank deliği bileziği
    sweep(H.Drop(g, (0, 0, -1)), [(0.0, 0.79, 3.936), (0.0, 1.300, 3.936)], [(-0.011, -0.004), (0.011, -0.004), (0.007, 0.006), (-0.007, 0.006)], None, PAINT, caps=False,
          lvl=0, up=(0, 0, 1))
    oct_ = [(0.024, 0.700), (0.040, 0.722), (0.040, 0.786), (0.024, 0.808), (-0.024, 0.808), (-0.040, 0.786), (-0.040, 0.722), (-0.024, 0.700)]
    oci = [(0.014, 0.720), (0.022, 0.734), (0.022, 0.774), (0.014, 0.788), (-0.014, 0.788), (-0.022, 0.774), (-0.022, 0.734), (-0.014, 0.720)]
    Y.plate3(g, oct_, [oci], 3.926, 3.946, 'xy', None, PAINT, lvl=0, edge_lvl=1, back=False)
    Y.quad(g, [(x, y, 3.930) for (x, y) in oci], (0, 0, 1), 0x0F0F0C, BLACK, lvl=0)
    # petek (koyu), arkasında
    out = [(x * 0.90, 1.05 + (y - 1.05) * 0.90) for (x, y) in shell_loop(0.012)]
    bm = bmesh.new()
    H.holed(bm, {}, [(x, y, 3.862) for (x, y) in out], [], (0, 0, 1))
    g.put(bm, 0x23241F, STEEL, P_PERF, lvl=0)
    # doldurma kapağı
    yt = hood_yt(3.80)
    lathe(g, (0.0, yt - 0.004, 3.850), 'y', [(0.028, 0.0), (0.028, 0.012), (0.034, 0.014), (0.036, 0.022), (0.032, 0.029), (0.020, 0.032), (0.0, 0.033)], None, PAINT, n=20, lvl=0)


def basis_(n):
    """Normale dik iki birim yön."""
    n = Vector(n).normalized()
    a = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
    u = (a - n * a.dot(n)).normalized()
    return u, n.cross(u), n


def lamps(g):
    """Çamurluktan çamurluğa kavisli far çubuğu (uçlara doğru kalınlaşır, yuvarlak tabanla çamurluğa oturur), ortasında yıldızlı
    pul, uçlarının üstünde kısa sapla iki far (müzedeki araç, kullanıcının ön görseli)."""
    XE = 0.585

    def bar_pt(t):
        a = abs(t)
        return (XE * t, 1.095 - 0.158 * a ** 3.0, 4.014 + 0.070 * a * a)
    N = 24
    P = [bar_pt(-1 + 2 * k / N) for k in range(N + 1)]
    pr = [(math.cos(2 * math.pi * k / 10), math.sin(2 * math.pi * k / 10)) for k in range(10)]
    sweep(g, P, [(0.0125 * a, 0.0125 * b) for (a, b) in pr], None, PAINT, caps=False, lvl=0, up=(0, 0, 1),
          scale=[1.0 + 0.85 * abs(-1 + 2 * k / N) ** 5 for k in range(N + 1)])
    for s in (1, -1):
        e = Vector(bar_pt(s))
        yf = fend_pt(e.z, fend_y(e.z), (e.x * s - fend_xin(e.z)) / (XO - fend_xin(e.z)), s)[1]
        n = Vector((0.0, 1.0, 0.42)).normalized()
        c = Vector((e.x, yf, e.z))
        lathe(g, tuple(c - n * 0.006), tuple(n), [(0.044, 0.0), (0.044, 0.010), (0.038, 0.015), (0.027, 0.021), (0.0235, 0.034)], None, PAINT, n=16, lvl=0)
        A_, B_, _ = basis_(n)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            rv(g, tuple(c + (A_ * math.cos(a) + B_ * math.sin(a)) * 0.034 + n * 0.007), tuple(n), 0.0055)
        # far: çubuğun üstünde bilezikli sap, tas gövde, çember, cam
        q = Vector(bar_pt(s * 0.500 / XE))
        L_ = Vector((s * 0.500, 1.138, 4.068))
        lathe(g, tuple(q + Vector((0, 0.004, 0))), 'y', [(0.0195, 0.0), (0.0195, 0.014), (0.0145, 0.018), (0.0145, 0.050)], None, PAINT, n=12, lvl=0)
        lathe(g, tuple(L_), 'z', [(0.0, -0.140), (0.030, -0.136), (0.060, -0.119), (0.086, -0.088), (0.103, -0.046), (0.110, -0.004), (0.112, 0.010), (0.117, 0.013),
                                  (0.118, 0.022), (0.113, 0.031), (0.103, 0.032), (0.100, 0.028)], None, PAINT, n=24, lvl=0)
        lathe(g, tuple(L_), 'z', [(0.102, 0.027), (0.080, 0.037), (0.045, 0.044), (0.0, 0.047)], LENS_C, GLASS, n=24, lvl=0)
        for k in (1, -1):
            box(g, (L_.x + k * 0.121, L_.y, L_.z + 0.020), (0.012, 0.020, 0.022), None, PAINT, bev=0.002, lvl=2)
        tube(g, [(L_.x, L_.y - 0.060, L_.z - 0.110), (L_.x - s * 0.015, L_.y - 0.135, L_.z - 0.150), (L_.x - s * 0.040, 0.945, L_.z - 0.190)], 0.005, BLACK_C, RUBBER, n=6, lvl=2)
    # yıldız: koyu pul üstünde beş köşeli kabartma (ordunun "altın yıldız"ı; müzedeki araç ve Niigata metni)
    cy, cz = 1.095, 4.030
    lathe(g, (0.0, cy, cz), 'z', [(0.044, -0.016), (0.056, -0.010), (0.058, -0.002), (0.056, 0.004), (0.052, 0.004), (0.050, 0.0), (0.0, 0.0)], 0x24231C, PAINT, n=26, lvl=0)
    bm = bmesh.new()
    ctr = bm.verts.new((0.0, cy, cz + 0.010))
    ring_ = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = 0.0465 if k % 2 == 0 else 0.0180
        ring_.append(bm.verts.new((r * math.cos(a), cy + r * math.sin(a), cz + 0.0008)))
    for k in range(10):
        f = bm.faces.new((ctr, ring_[k], ring_[(k + 1) % 10]))
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    g.put(bm, STAR_C, BRASS, lvl=1)


def bumper(g):
    """Geniş U kesit tampon (13,5 cm), hafif yay biçimli, uçları geriye kıvrık; kiriş boynuzlarına bağlı, ortada halka (krank desteği)."""
    H_, YB_ = 0.0675, 0.640
    P = [(0.785, YB_, 4.082), (0.772, YB_, 4.122), (0.735, YB_, 4.158), (0.660, YB_, 4.182), (0.40, YB_, 4.206), (0.0, YB_, 4.216), (-0.40, YB_, 4.206), (-0.660, YB_, 4.182),
         (-0.735, YB_, 4.158), (-0.772, YB_, 4.122), (-0.785, YB_, 4.082)]
    d, t = 0.044, 0.005
    prof = [(-d, H_), (-d, H_ - t), (-t, H_ - t), (-t, -H_ + t), (-d, -H_ + t), (-d, -H_), (-0.009, -H_), (0.0, -H_ + 0.010), (0.0, H_ - 0.010), (-0.009, H_)]
    # yol +x'ten −x'e: yerel u = yukarı × t = (0,1,0)×(−1,0,0) = +z
    sweep(g, P, prof, None, PAINT, lvl=0)
    for s in (1, -1):
        box(g, (s * XRL, 0.640, 4.178), (0.050, 0.080, 0.054), None, PAINT, bev=0.004, lvl=0)
        for dy in (-0.026, 0.026):
            nut(g, (s * XRL, YB_ + dy, 4.2065), (0, 0, 1), 0.024, washer=True, lvl=1)
        H.rust_at((s * XRL, 0.64, 4.207), 0.012, 0.06)
    lathe(g, (0.0, YB_ + H_ + 0.018, 4.190), 'z', [(0.013, -0.018), (0.028, -0.018), (0.028, 0.018), (0.013, 0.018)], None, PAINT, n=16, closed=True, lvl=1)


# ================================================================ kabin
def roof_y(x, z):
    """Tavanın üstü: önde 2,135, bellerin yanında 2,205; enine bombeli, çubuklar arasında hafif sarkık."""
    y = lerp1([1.685, 1.715, 1.78, 2.00, 2.35, 2.645, 2.725], [2.125, 2.168, 2.196, 2.205, 2.186, 2.146, 2.128], z)
    y -= 0.034 * (abs(x) / 0.66) ** 2.2
    y -= 0.007 * math.sin(math.pi * min(1.0, max(0.0, (z - 2.05) / 0.60))) * (1 - (abs(x) / 0.75) ** 2)
    return y


def cab(g):
    for s in (1, -1):
        a0, a1 = sorted((s * (XC - 0.012), s * XC))
        out = [(ZK, YS), (ZW, YS), (ZW, YW), (ZK, YW)]
        hole_ = rect(ZD0 - 0.004, YS + 0.048, ZD1 + 0.003, YW - 0.012)
        Y.plate3(g, out, [hole_], a0, a1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        # kapı: 3 mm dışarıda, arkasında kapalı pervaz
        d0, d1 = sorted((s * (XC - 0.010), s * (XC + 0.003)))
        Y.plate3(g, rect(ZD0, YS + 0.052, ZD1, YW - 0.016), [], d0, d1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        xj = s * (XC - 0.015)
        bm = bmesh.new()
        H.holed(bm, {}, [Y.pl3('zy', p, xj) for p in rect(ZD0 - 0.02, YS + 0.03, ZD1 + 0.005, YW - 0.002)],
                [[Y.pl3('zy', p, xj) for p in rect(ZD0 + 0.02, YS + 0.07, ZD1 - 0.02, YW - 0.03)]], (s, 0, 0))
        g.put(bm, None, PAINT, None, lvl=0)
        xo = s * (XC + 0.003)
        for yy in (1.42, 0.95):
            hng(g, (xo + s * 0.007, yy, ZD1 + 0.002), 'y', 0.0085, 0.085, knuckles=3, lvl=1)
            box(g, (xo + s * 0.003, yy, ZD1 - 0.028), (0.006, 0.050, 0.050), None, PAINT, bev=0.0015, lvl=1)
            H.rust_at((xo, yy - 0.045, ZD1 - 0.004), 0.010, 0.17)
        # kapı kolu: göbek ve öne uzanan ince kol
        lathe(g, (xo, 1.215, 2.135), (s, 0, 0), [(0.021, 0.0), (0.021, 0.006), (0.012, 0.010), (0.010, 0.030)], None, PAINT, n=14, lvl=1)
        tube(g, [(xo + s * 0.034, 1.215, 2.118), (xo + s * 0.036, 1.216, 2.160), (xo + s * 0.034, 1.212, 2.225), (xo + s * 0.026, 1.206, 2.262)], 0.0085, STEEL_C, STEEL, n=8,
             lvl=1, pat=H.P_WORN)
        H.rust_at((xo, 1.20, 2.135), 0.010, 0.13)
        # kapının alt kenarında ve arka köşe sacında perçinler
        rv_line(g, (s * XC, YS + 0.022, 1.90), (s * XC, YS + 0.022, 2.60), 8, (s, 0, 0), 0.0055)
        rv_line(g, (s * XC, 0.86, ZK + 0.020), (s * XC, 1.50, ZK + 0.020), 6, (s, 0, 0), 0.0055)
        # arka köşe (yuvarlak): yan yüzden arka duvara, belden aşağı ve yukarı
        rows = []
        for k in range(6):
            a = math.pi / 2 * k / 5
            x, z = XC - 0.062 + 0.062 * math.cos(a), ZK - 0.062 * math.sin(a)
            rows.append([(s * x, y, z) for y in (YS, YW, 2.04)])
        Y.sheet(g, rows, lambda p, s=s: (p[0] - s * 0.60, 0.0, p[2] - ZK - 0.04), t=0.004, lvl=0, edges=(False, False, True, True), liner_lvl=1, edge_lvl=1)
        # üst arka direk: köşeden 45 mm öne
        Y.plate3(g, rect(ZK, YW, ZK + 0.040, 2.06), [], a0, a1, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        # ön direk (A): torpidodan tavana
        boxr(g, min(s * 0.660, s * XC), max(s * 0.660, s * XC), 1.545, 2.095, 2.612, ZW, None, PAINT, bev=0.004, lvl=0)
        # üst kiriş (perdenin arkasında, tavanın kenarında)
        boxr(g, min(s * 0.672, s * (XC - 0.002)), max(s * 0.672, s * (XC - 0.002)), 2.045, 2.080, ZK, 2.614, None, PAINT, lvl=1)
    # arka duvar: kasanın önünde, üst köşeleri yuvarlak, arka pencereli
    x1 = XC - 0.062
    out = [(-x1, YS), (x1, YS), (x1, 2.04)] + [(x1 - 0.10 + 0.10 * math.cos(a), 2.04 + 0.085 * math.sin(a)) for a in [math.pi / 2 * k / 4 for k in range(1, 5)]]
    out += [(-(x1 - 0.10) - 0.10 * math.sin(a), 2.04 + 0.085 * math.cos(a)) for a in [math.pi / 2 * k / 4 for k in range(0, 4)]] + [(-x1, 2.04)]
    Y.plate3(g, out, [rrect(-0.27, 1.735, 0.27, 1.985, 0.03, n=3)], ZCR, ZCR + 0.010, 'xy', None, PAINT, lvl=0, edge_lvl=1)
    Y.quad(g, [(-0.27, 1.735, ZCR + 0.006), (0.27, 1.735, ZCR + 0.006), (0.27, 1.985, ZCR + 0.006), (-0.27, 1.985, ZCR + 0.006)], (0, 0, -1), GLASS_C, GLASS, lvl=0)
    Y.quad(g, [(-0.27, 1.735, ZCR + 0.007), (0.27, 1.735, ZCR + 0.007), (0.27, 1.985, ZCR + 0.007), (-0.27, 1.985, ZCR + 0.007)], (0, 0, 1), GLASS_C, GLASS, lvl=0)


def curtains(g):
    """Branda yan perdeler: kapı perdesi (selüloit pencere, dikişli kenarlık, çıtçıtlar), arkada küçük pencereli köşe perdesi."""
    x0, x1 = XC + 0.005, XC + 0.017
    for s in (1, -1):
        a0, a1 = sorted((s * x0, s * x1))
        low = [(ZW - 0.004 - (ZW - 0.004 - 2.058) * k / 10, 1.548 + 0.030 * math.sin(math.pi * k / 10)) for k in range(11)]
        out = low + [(2.058, 2.075), (ZW - 0.004, 2.075)]
        win = rrect(2.155, 1.665, 2.545, 2.012, 0.040, n=4)
        Y.plate3(g, out, [win], a0, a1, 'zy', CANV, CANVAS, lvl=0, pat=P_WEAVE, edge_lvl=1)
        xg = s * (XC + 0.010)
        g_ = rect(2.150, 1.660, 2.550, 2.018)
        for sg in (1, -1):
            Y.quad(g, [(xg + sg * 0.0005, y, z) for (z, y) in g_], (sg, 0, 0), GLASS_C, GLASS, lvl=0)
        # pencere kenarlığı: dikişli çift kat branda
        fr = rrect(2.128, 1.638, 2.572, 2.039, 0.055, n=4)
        bm = bmesh.new()
        xf = s * (x1 + 0.0035)
        H.holed(bm, {}, [Y.pl3('zy', p, xf) for p in fr], [[Y.pl3('zy', p, xf) for p in win]], (s, 0, 0))
        g.put(bm, CANV, CANVAS, P_WEAVE, lvl=1)
        polys = []
        for i in range(len(fr)):
            a, b = fr[i], fr[(i + 1) % len(fr)]
            m = ((a[0] + b[0]) / 2 - 2.35, (a[1] + b[1]) / 2 - 1.84)
            polys.append(([Y.pl3('zy', a, xf), Y.pl3('zy', b, xf), Y.pl3('zy', b, s * x1), Y.pl3('zy', a, s * x1)], (0, m[1], m[0])))
        H.skin(g, polys, CANV, CANVAS, P_WEAVE, lvl=1)
        for (zz, yy) in ((2.600, 1.590), (2.600, 1.83), (2.600, 2.040), (2.35, 1.606), (2.35, 2.056), (2.100, 1.590), (2.100, 1.83), (2.100, 2.040)):
            lathe(g, (s * x1, yy, zz), (s, 0, 0), [(0.0085, 0.0), (0.0080, 0.0030), (0.0045, 0.0052), (0.0, 0.0056)], STEEL_C, STEEL, n=8, lvl=2)
        # köşe perdesi (yay demetinin arkasında)
        q = [(2.050, 1.552), (2.050, 2.075), (1.786, 2.075), (1.786, 1.552)]
        w2 = rrect(1.835, 1.690, 1.995, 1.985, 0.025, n=3)
        Y.plate3(g, q, [w2], a0, a1, 'zy', CANV, CANVAS, lvl=0, pat=P_WEAVE, edge_lvl=1)
        for sg in (1, -1):
            Y.quad(g, [(xg + sg * 0.0005, y, z) for (z, y) in rect(1.830, 1.685, 2.000, 1.990)], (sg, 0, 0), GLASS_C, GLASS, lvl=0)


def roof(g):
    """Branda tavan: çıtalara gerili üst, yanlarda aşağı dönen etek (dalgalı alt kenar), önde ön camın üstüne taşan kenar, arkada
    yuvarlanıp duvara inen kenar."""
    zs = [1.685, 1.698, 1.730, 1.80, 1.92, 2.05, 2.20, 2.35, 2.50, 2.645, 2.700, 2.722]
    xs = (0.700, 0.62, 0.46, 0.30, 0.15, 0.0)
    rows = []
    for iz, z in enumerate(zs):
        yb = roof_y(0.700, z)
        wav = 0.010 * math.sin(z * 21.0) + 0.006 * math.sin(z * 47.0)
        lo = (0.726, min(yb - 0.052 + wav, yb - 0.034))
        mid = (0.727, yb - 0.022)
        sh = (0.719, yb - 0.006)
        half = [lo, mid, sh] + [(x, roof_y(x, z)) for x in xs]
        if z > 2.71:
            half = [(x, y - 0.014) for (x, y) in half]
        rows.append([(x, y, z) for (x, y) in half] + [(-x, y, z) for (x, y) in reversed(half[:-1])])
    Y.sheet(g, rows, lambda p: (p[0] * 0.6, max(0.25, 1.2 - 2.0 * max(0.0, abs(p[0]) - 0.66)), 0.0), t=0.010, col=CANV, cls=CANVAS, pat=P_WEAVE, lvl=0, edge_lvl=0,
            liner_lvl=0)
    # arka kenar: duvara inen etek
    back = []
    for x in [0.700 - 1.400 * k / 14 for k in range(15)]:
        y = roof_y(x, 1.685)
        dr = 0.060 + 0.030 * (abs(x) / 0.7) ** 2
        back.append([(x, y - 0.002, 1.6855), (x, y - dr, 1.683)])
    Y.sheet(g, back, lambda p: (0, 0, -1), t=0.004, col=CANV, cls=CANVAS, pat=P_WEAVE, lvl=0, edges=(True, True, False, True), liner=False, edge_lvl=1)
    # tavan çıtaları (içeriden görünür) ve ön kenarın altındaki sac şerit
    for z in (1.95, 2.30):
        P = [(x, roof_y(x, z) - 0.018, z) for x in (0.665, 0.45, 0.22, 0.0, -0.22, -0.45, -0.665)]
        tube(g, P, 0.010, WOOD_C, WOOD, n=6, lvl=2)
    # tavan kenarındaki çıtçıtlar
    for s in (1, -1):
        for z in (1.755, 2.12, 2.36, 2.58):
            lathe(g, (s * 0.7275, roof_y(0.700, z) - 0.030, z), (s, 0, 0), [(0.0085, 0.0), (0.0080, 0.0030), (0.0045, 0.0052), (0.0, 0.0056)], STEEL_C, STEEL, n=8, lvl=2)


def windscreen(g):
    y0, y1 = 1.560, 2.098
    out = [(-0.660, y0 - 0.004), (0.660, y0 - 0.004), (0.660, y1), (-0.660, y1)]
    win = rrect(-0.622, y0 + 0.055, 0.622, y1 - 0.052, 0.025, n=3)
    Y.plate3(g, out, [win], 2.618, 2.640, 'xy', None, PAINT, lvl=0, edge_lvl=1)
    for (zz, h) in ((2.629, 1), (2.627, -1)):
        Y.quad(g, [(-0.626, y0 + 0.05, zz), (0.626, y0 + 0.05, zz), (0.626, y1 - 0.048, zz), (-0.626, y1 - 0.048, zz)], (0, 0, h), GLASS_C, GLASS, lvl=0)
    # çerçeve çıtası (kabartma), üst menteşeler, alt mandallar
    ring_ = rrect(-0.632, y0 + 0.045, 0.632, y1 - 0.042, 0.032, n=3)
    tube(g, [(x, y, 2.641) for (x, y) in ring_ + [ring_[0]]], 0.0055, None, PAINT, n=6, lvl=1, caps=False)
    for x in (-0.50, 0.50):
        hng(g, (x, y1 - 0.018, 2.646), 'x', 0.007, 0.080, knuckles=3, lvl=1)
    for x in (-0.60, 0.60):
        box(g, (x, y0 + 0.026, 2.646), (0.030, 0.030, 0.012), None, PAINT, bev=0.002, lvl=1)
        H.rust_at((x, y0 + 0.01, 2.65), 0.010, 0.10)
    for (x, sg) in ((-0.33, 1), (0.27, 1)):
        # silecek: üstte motor kutusu, kol ve lastik
        box(g, (x, y1 - 0.026, 2.652), (0.040, 0.030, 0.022), None, PAINT, bev=0.003, lvl=1)
        cylp(g, (x, y1 - 0.030, 2.662), (x + sg * 0.060, y1 - 0.185, 2.656), 0.0035, STEEL_C, STEEL, n=5, lvl=1)
        with g.at(Tr(x + sg * 0.060, y1 - 0.185, 2.640) @ Rz(0.40 * sg)):
            box(g, (0, 0, 0.006), (0.008, 0.215, 0.010), 0x191918, RUBBER, lvl=1)
    # yön göstergeleri: iki yanda dik ince kutular, kablosu torpidoya iner
    for s in (1, -1):
        xi, zi = s * 0.742, 2.742
        box(g, (xi, 1.930, zi), (0.026, 0.375, 0.048), None, PAINT, bev=0.006, lvl=0)
        box(g, (xi + s * 0.0135, 1.930, zi), (0.003, 0.300, 0.014), 0x5A2A1C, PAINT, lvl=2)
        for yy in (1.815, 2.040):
            box(g, (s * 0.722, yy, 2.686), (0.022, 0.020, 0.086), None, PAINT, bev=0.002, lvl=1)
            nut(g, (s * 0.733, yy, 2.665), (s, 0, 0), 0.012, washer=False)
        cylp(g, (xi, 1.742, zi), (xi, 1.725, zi), 0.007, None, PAINT, n=8, lvl=2)
        tube(g, [(xi, 1.730, zi), (xi - s * 0.004, 1.64, zi + 0.004), (xi - s * 0.030, 1.555, zi + 0.012), (s * (hood_w(2.76) - 0.006), 1.475, 2.765)], 0.0035, BLACK_C, RUBBER,
             n=6, lvl=1)
    # sağ dikiz aynası (yuvarlak)
    tube(g, [(-0.708, 1.900, 2.640), (-0.760, 1.905, 2.662), (-0.800, 1.910, 2.680)], 0.006, STEEL_C, STEEL, n=6, lvl=1)
    lathe(g, (-0.815, 1.912, 2.686), (0.30, 0.0, -1.0), [(0.0, -0.018), (0.035, -0.015), (0.056, -0.006), (0.060, 0.0), (0.060, 0.004), (0.056, 0.006)], None, PAINT, n=18, lvl=1)
    lathe(g, (-0.815, 1.912, 2.686), (0.30, 0.0, -1.0), [(0.056, 0.0045), (0.0, 0.0050)], MIRROR, GLASS, n=18, lvl=1)


def interior(g):
    """Sağdan direksiyonlu kabin: tahta taban, ayak tahtası, ön duvar, gösterge tablosu, tek sıra, direksiyon, kollar, pedallar."""
    xi = XC - 0.013
    Y.quad(g, [(-xi, 0.925, ZCR + 0.012), (xi, 0.925, ZCR + 0.012), (xi, 0.925, 2.46), (-xi, 0.925, 2.46)], (0, 1, 0), FLOORC, WOOD, lvl=0)
    Y.quad(g, [(-xi, 0.925, 2.46), (xi, 0.925, 2.46), (0.655, 1.20, 2.660), (-0.655, 1.20, 2.660)], (0, 0.6, -0.8), None, PAINT, lvl=0)
    Y.quad(g, [(-0.655, 1.20, 2.660), (0.655, 1.20, 2.660), (0.560, 1.545, 2.660), (-0.560, 1.545, 2.660)], (0, 0, -1), None, PAINT, lvl=0)
    Y.quad(g, [(-xi, 0.905, ZCR + 0.012), (xi, 0.905, ZCR + 0.012), (xi, 0.905, 2.48), (-xi, 0.905, 2.48)], (0, -1, 0), CH, PAINT, lvl=0)
    with g.lvl(1):
        box(g, (0.0, 1.215, 1.965), (1.32, 0.150, 0.430), SEATC, LEATHER, bev=0.028, seg=2)
        box(g, (0.0, 1.500, 1.768), (1.30, 0.400, 0.070), SEATC, LEATHER, bev=0.022, seg=2, M=Rx(-0.10))
        box(g, (0.0, 1.030, 1.965), (1.30, 0.210, 0.390), None, PAINT, bev=0.006)
        boxr(g, -0.62, 0.62, 1.400, 1.548, 2.560, 2.600, None, PAINT, bev=0.010)
        box(g, (-0.200, 1.475, 2.557), (0.34, 0.105, 0.006), 0x23231F, PAINT, bev=0.002)
        handwheel(g, (-0.330, 1.490, 2.330), (0.0, 0.700, -0.714), 0.205, spokes=4, rim=0.011, hub=0.030, handle=False, col=BLACK_C, cls=BLACK)
        cylp(g, (-0.330, 1.490, 2.330), (-0.380, 1.000, 2.625), 0.019, BLACK_C, BLACK, n=10)
        lever(g, (-0.020, 0.925, 2.420), (-0.040, 1.420, 2.285), 0.008, knob=0.021, col=STEEL_C, cls=STEEL, knob_col=BLACK_C)
        lever(g, (0.090, 0.925, 2.400), (0.085, 1.300, 2.310), 0.009, knob=None, col=STEEL_C, cls=STEEL)
    for k, xx in enumerate((-0.32, -0.225, -0.115)):
        gauge(g, (xx, 1.475, 2.553), (0, 0, -1), (0, 1, 0), 0.040 if k == 1 else 0.028, lvl=2)
    with g.lvl(2):
        for (xx, yy) in ((-0.46, 1.10), (-0.35, 1.10), (-0.21, 1.08)):
            cylp(g, (xx, 0.985, 2.515), (xx, yy, 2.450), 0.008, STEEL_C, STEEL, n=6)
            box(g, (xx, yy, 2.440), (0.055, 0.070, 0.010), RUBBER_C, RUBBER, M=Rx(0.6))


ZBOW0, ZBOW1, NBOW = 1.800, 2.012, 6
XBOW = 0.800


def bows(g):
    """Kasa tentesinin altı yayı, kullanılmazken kabinin arkasında demet hâlinde: iki yandan cepler ve kayışlar."""
    w = (ZBOW1 - ZBOW0) / NBOW
    r = 0.150
    for k in range(NBOW):
        zc = ZBOW0 + w * (k + 0.5)
        yt = 2.288
        P = [(XBOW, 1.050), (XBOW, 1.50), (XBOW, 2.05), (XBOW, yt - r)]
        for j in range(1, 7):
            a = math.pi / 2 * j / 6
            P.append((XBOW - r + r * math.cos(a), yt - r + r * math.sin(a)))
        P += [(0.42, yt + 0.010), (0.0, yt + 0.014)]
        P += [(-x, y) for (x, y) in reversed(P[:-1])]
        h = w * 0.5
        # u içe doğru: dış yüz −u
        prof = [(0.004, -h), (0.004, h), (-0.0055, h), (-0.0105, h * 0.5), (-0.0125, 0.0), (-0.0105, -h * 0.5), (-0.0055, -h)]
        sweep(H.Drop(g, *([(0, 0, 1)] if k < NBOW - 1 else []), *([(0, 0, -1)] if k else [])), [(x, y, zc) for (x, y) in P], prof, None, PAINT, lvl=0, up=(0, 0, 1))
    zc, hw = (ZBOW0 + ZBOW1) / 2, (ZBOW1 - ZBOW0) / 2
    for s in (1, -1):
        # alt cep: önü alçak sac kutu
        xa, xb = sorted((s * 0.780, s * 0.826))
        A = H.Drop(g, (0, 1, 0))
        boxr(A, xa, xb, 1.035, 1.120, ZBOW0 - 0.022, ZBOW1 + 0.022, None, PAINT, bev=0.002, lvl=0)
        # cebin ve kayışın kabine bağlandığı dirsekler
        for yy in (1.078, 1.512):
            for zz in (ZBOW0 - 0.012, ZBOW1 + 0.012):
                boxr(g, min(s * XC, s * 0.786), max(s * XC, s * 0.786), yy - 0.014, yy + 0.014, zz - 0.004, zz + 0.004, None, PAINT, lvl=1)
        # kayış laması
        Y.bar(g, (s * 0.8160, 1.512, ZBOW0 - 0.022), (s * 0.8160, 1.512, ZBOW1 + 0.022), 0.030, 0.005, (s, 0, 0), None, PAINT, lvl=1, bev=0.001)
        for zz in (ZBOW0 - 0.013, ZBOW1 + 0.013):
            cylp(g, (s * 0.786, 1.512, zz), (s * 0.816, 1.512, zz), 0.006, STEEL_C, STEEL, n=6, lvl=2)
            nut(g, (s * 0.8185, 1.512, zz), (s, 0, 0), 0.017, washer=True)
        H.rust_at((s * 0.8265, 1.045, zc), 0.05, 0.02)


# ================================================================ kasa
SIDE_X0, SIDE_X1 = 0.892, 1.392
ZS0, ZS1 = -1.070, 1.622
YB0 = 1.160                # taban tahtasının altı
TAIL_Z0, TAIL_Z1 = -1.120, -1.730
XT = 0.812


def bed(g):
    """Kasa: kirişlerin üstünde iki uzun kalas, enine profiller, kenarda L çerçeve, boyuna tahta taban (tahta aralıkları boya
    kancasında), sac kaplı köşeler."""
    for s in (1, -1):
        boxr(H.Drop(g, (0, -1, 0)), min(s * 0.345, s * 0.425), max(s * 0.345, s * 0.425), YR1, 1.085, ZBR + 0.01, ZBF - 0.02, None, WOOD, lvl=0)
        # kenar profili: tabanın yanında dik yüz ve üstte dar dudak
        xa = s * XB
        prof = [(0.0, -0.095), (0.006, -0.095), (0.006, 0.003), (-0.030, 0.003), (-0.030, 0.0), (0.0, 0.0)]
        P = [(xa, DH, ZBR), (xa, DH, ZBF)]
        sweep(g, P, [(s * u, v) for (u, v) in prof], None, PAINT, lvl=0)
        for k in range(12):
            zz = ZBR + 0.10 + (ZBF - ZBR - 0.20) * k / 11
            rv(g, (s * (XB + 0.006), DH - 0.028, zz), (s, 0, 0), 0.0065)
            rv(g, (s * (XB - 0.016), DH + 0.003, zz), (0, 1, 0), 0.0055)
        for zz in (1.38, 0.62, -0.62):
            # U cıvata: kalası kirişe bağlar
            tube(g, [(s * 0.332, 1.10, zz), (s * 0.332, 0.732, zz), (s * 0.438, 0.732, zz), (s * 0.438, 1.10, zz)], 0.007, CH, PAINT, n=6, lvl=1)
    for zc in (1.555, 1.10, 0.60, 0.05, -0.50, -0.98):
        boxr(H.Drop(g, (0, 1, 0)), -XB + 0.004, XB - 0.004, 1.085, YB0, zc - 0.030, zc + 0.030, None, PAINT, lvl=0)
    boxr(H.Drop(g, (1, 0, 0), (-1, 0, 0)), -XB, XB, YB0, DH, ZBR, ZBF, None, WOOD, lvl=0)
    # arka kenar sacı
    prof = [(0.0, -0.095), (0.006, -0.095), (0.006, 0.003), (-0.034, 0.003), (-0.034, 0.0), (0.0, 0.0)]
    # yol −x'ten +x'e: u = yukarı × t = (0,1,0)×(1,0,0) = −z (dışa)
    sweep(g, [(-XB - 0.004, DH, ZBR), (XB + 0.004, DH, ZBR)], prof, None, PAINT, lvl=0)
    for k in range(9):
        rv(g, (-0.74 + 1.48 * k / 8, DH + 0.003, ZBR + 0.018), (0, 1, 0), 0.0055)


def headboard(g):
    """Ön kapak: köşebent çerçeveli sac levha, arka yüzünde dik L'ler, önünde üçgen payandalar, topun tekerleklerinin takıldığı
    iki muylu yatağı."""
    x1 = 0.868
    z0, z1 = ZHB, ZHB + 0.006
    Y.plate3(g, rect(-x1, DH, x1, YHB), [], z0, z1, 'xy', None, PAINT, lvl=0, edge_lvl=1)
    # çerçeve: üst ve yan köşebentler (arka yüzde), alt şerit
    zf = z0 - 0.026
    P = [(-x1, DH + 0.003, z0), (-x1, YHB, z0), (x1, YHB, z0), (x1, DH + 0.003, z0)]
    for (a, b, up) in ((P[0], P[1], (1, 0, 0)), (P[2], P[1], (0, -1, 0)), (P[3], P[2], (-1, 0, 0))):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        n = Vector(up)
        # L: bir kolu levhada (6 mm), öbürü geriye 26 mm
        q0, q1 = a, b
        Y.bar(g, tuple(q0 + n * 0.019 + Vector((0, 0, -0.003))), tuple(q1 + n * 0.019 + Vector((0, 0, -0.003))), 0.038, 0.006, (0, 0, -1), None, PAINT, lvl=0)
        Y.bar(g, tuple(q0 + n * 0.003 + Vector((0, 0, -0.0165))), tuple(q1 + n * 0.003 + Vector((0, 0, -0.0165))), 0.021, 0.006, tuple(n), None, PAINT, lvl=0)
    for xx in (-0.72, -0.30, 0.0, 0.30, 0.72):
        boxr(H.Drop(g, (0, 0, 1)), xx - 0.018, xx + 0.018, DH + 0.012, YHB - 0.040, z0 - 0.012, z0, None, PAINT, bev=0.002, lvl=1)
        for yy in (1.26, 1.42, 1.58, 1.74):
            rv(g, (xx, yy, z0 - 0.012), (0, 0, -1), 0.0065)
    rv_line(g, (-0.82, YHB - 0.022, z0 - 0.006), (0.82, YHB - 0.022, z0 - 0.006), 13, (0, 0, -1), 0.006)
    for s in (1, -1):
        rv_line(g, (s * 0.850, 1.28, z0 - 0.006), (s * 0.850, 1.76, z0 - 0.006), 6, (0, 0, -1), 0.006)
        # ön yüzde payanda: kasanın ön kenarına uzanan üçgen
        xa, xb = sorted((s * 0.846, s * 0.852))
        Y.plate3(g, [(z1, DH - 0.095), (z1 + 0.105, DH - 0.095), (z1 + 0.105, DH - 0.030), (z1, DH + 0.280)], [], xa, xb, 'zy', None, PAINT, lvl=0, edge_lvl=1)
        boxr(g, min(s * 0.800, s * 0.880), max(s * 0.800, s * 0.880), DH - 0.100, DH - 0.094, ZBF - 0.02, z1 + 0.105, None, PAINT, lvl=1)
        for zz in (z1 + 0.030, z1 + 0.078):
            nut(g, (s * 0.852, DH - 0.060, zz), (s, 0, 0), 0.018, washer=True)
        # kapağın köşesinde küçük kanca (yan kapağın kilidi)
        tube(g, [(s * 0.868, 1.655, z0 + 0.002), (s * 0.892, 1.655, z0 + 0.002), (s * 0.892, 1.615, z0 + 0.002)], 0.006, STEEL_C, STEEL, n=6, lvl=1)
        H.rust_at((s * 0.868, 1.64, z0), 0.008, 0.12)
        # topun tekerleğinin takıldığı yatak: flanş ve kısa muylu
        (wx, wy, wz) = GUNW[0 if s > 0 else 1]
        lathe(g, (wx, wy, z0), (0, 0, -1), [(0.070, 0.012), (0.070, 0.018), (0.036, 0.022), (0.030, 0.026), (0.030, 0.102), (0.0195, 0.104), (0.0195, 0.150)], None, PAINT, n=16, lvl=0)
        boxr(H.Drop(g, (0, 0, 1)), wx - 0.085, wx + 0.085, wy - 0.085, wy + 0.085, z0 - 0.013, z0, None, PAINT, bev=0.002, lvl=0)
        for (dx, dy) in ((-0.066, -0.066), (0.066, -0.066), (-0.066, 0.066), (0.066, 0.066)):
            nut(g, (wx + dx, wy + dy, z0 - 0.013), (0, 0, -1), 0.016, washer=False)
        # tekerleğin altında tahta takoz
        prism(g, [(-0.130, 0.0), (0.130, 0.0), (0.130, 0.060), (0.075, 0.047), (0.0, 0.0405), (-0.075, 0.047), (-0.130, 0.060)], wz - 0.040, wz + 0.040, 'xy', WOOD_C, WOOD,
              M=Tr(wx, DH, 0.0), lvl=1)


def side_boards(g):
    """Yatay açılmış yan kapaklar: köşebent çerçeve, beş göz, aralarında perçinli şeritler, altta menteşe kolları."""
    yt = DH - 0.004
    for s in (1, -1):
        xa, xb = sorted((s * SIDE_X0, s * SIDE_X1))
        Y.plate3(g, rect(xa, ZS0, xb, ZS1), [], yt - 0.020, yt, 'xz', None, PAINT, lvl=0, edge_lvl=0)
        n5 = [ZS0 + (ZS1 - ZS0) * k / 5 for k in range(6)]
        # çerçeve lamaları (üst yüzde) ve göz ayıran şeritler
        for (u0, v0, u1, v1) in ((s * SIDE_X0, ZS0, s * (SIDE_X0 + 0.030), ZS1), (s * (SIDE_X1 - 0.030), ZS0, s * SIDE_X1, ZS1)):
            flat(g, rect(min(u0, u1), v0, max(u0, u1), v1), 'xz', yt, 0.004, 1, None, PAINT, lvl=0, edge_lvl=1)
        for k in range(6):
            z0 = n5[k] - 0.022 if 0 < k < 5 else (n5[k] if k == 0 else n5[k] - 0.030)
            z1 = z0 + (0.044 if 0 < k < 5 else 0.030)
            x0_, x1_ = sorted((s * (SIDE_X0 + 0.030), s * (SIDE_X1 - 0.030)))
            flat(g, rect(x0_, z0, x1_, z1), 'xz', yt, 0.004, 1, None, PAINT, lvl=0, edge_lvl=1)
            if 0 < k < 5:
                for j in range(6):
                    x = s * (SIDE_X0 + 0.055 + (SIDE_X1 - SIDE_X0 - 0.110) * j / 5)
                    rv(g, (x, yt + 0.004, n5[k] - 0.010), (0, 1, 0), 0.0055)
                    rv(g, (x, yt + 0.004, n5[k] + 0.010), (0, 1, 0), 0.0055)
        # dış kenar köşebenti (aşağı dönük)
        Y.bar(g, (s * (SIDE_X1 - 0.003), yt - 0.028, ZS0), (s * (SIDE_X1 - 0.003), yt - 0.028, ZS1), 0.030, 0.006, (s, 0, 0), None, PAINT, lvl=1)
        for k in range(1, 5):
            # alttaki menteşe kolu: kasanın kenarından kapağın dış kenarına
            zz = n5[k]
            Y.bar(g, (s * (XB + 0.008), yt - 0.030, zz), (s * (SIDE_X1 - 0.006), yt - 0.030, zz), 0.046, 0.018, (0, 1, 0), None, PAINT, lvl=0)
            hng(g, (s * (XB + 0.032), yt - 0.008, zz), 'z', 0.0125, 0.110, knuckles=3, lvl=1)
            H.rust_at((s * SIDE_X1, yt - 0.012, zz), 0.012, 0.03)
        for zz in (ZS0 + 0.05, ZS1 - 0.05):
            # köşe kancası (kapak kalkıkken kilit)
            tube(g, [(s * (SIDE_X1 - 0.035), yt - 0.020, zz), (s * (SIDE_X1 - 0.035), yt - 0.050, zz), (s * (SIDE_X1 - 0.010), yt - 0.058, zz)], 0.0055, STEEL_C, STEEL, n=6, lvl=2)


def tail_board(g):
    yt = DH - 0.004
    x_ = [-XT, -XT + 0.245, 0.0, XT - 0.245, XT]
    Y.plate3(g, rect(-XT, TAIL_Z1, XT, TAIL_Z0), [], yt - 0.020, yt, 'xz', None, PAINT, lvl=0, edge_lvl=0)
    for (v0, v1) in ((TAIL_Z0 - 0.030, TAIL_Z0), (TAIL_Z1, TAIL_Z1 + 0.030)):
        flat(g, rect(-XT, v0, XT, v1), 'xz', yt, 0.004, 1, None, PAINT, lvl=0, edge_lvl=1)
    for k, x in enumerate(x_):
        a = x - 0.022 if 0 < k < 4 else (x if k == 0 else x - 0.030)
        b = a + (0.044 if 0 < k < 4 else 0.030)
        flat(g, rect(a, TAIL_Z1 + 0.030, b, TAIL_Z0 - 0.030), 'xz', yt, 0.004, 1, None, PAINT, lvl=0, edge_lvl=1)
        if 0 < k < 4:
            for j in range(8):
                z = TAIL_Z1 + 0.060 + (TAIL_Z0 - TAIL_Z1 - 0.120) * j / 7
                rv(g, (x - 0.010, yt + 0.004, z), (0, 1, 0), 0.0055)
                rv(g, (x + 0.010, yt + 0.004, z), (0, 1, 0), 0.0055)
    Y.bar(g, (-XT, yt - 0.028, TAIL_Z1 + 0.003), (XT, yt - 0.028, TAIL_Z1 + 0.003), 0.030, 0.006, (0, 0, -1), None, PAINT, lvl=1)
    for x in (-0.565, 0.0, 0.565):
        Y.bar(g, (x, yt - 0.030, ZBR - 0.008), (x, yt - 0.030, TAIL_Z1 + 0.006), 0.046, 0.018, (0, 1, 0), None, PAINT, lvl=0)
        hng(g, (x, yt - 0.008, ZBR - 0.024), 'x', 0.0125, 0.110, knuckles=3, lvl=1)
    for s in (1, -1):
        tube(g, [(s * (XT - 0.05), yt - 0.020, TAIL_Z1 + 0.04), (s * (XT - 0.05), yt - 0.052, TAIL_Z1 + 0.04), (s * (XT + 0.012), yt - 0.056, TAIL_Z1 + 0.04)], 0.0055, STEEL_C,
             STEEL, n=6, lvl=1)


def link(g, c, d, side, L, w, r, lvl=1):
    """Zincir baklası: c ortası, d boyuna, side enine yön; oval, baklava kesitli tel."""
    c, d, e = Vector(c), Vector(d).normalized(), Vector(side)
    e = (e - d * e.dot(d)).normalized()
    n = d.cross(e)
    a, b = L / 2 - w / 2, w / 2
    bm = bmesh.new()
    rings = []
    N = 8
    for k in range(N):
        t = 2 * math.pi * (k + 0.5) / N
        cx = (a if math.cos(t) > 0 else -a) + b * math.cos(t)
        cy = b * math.sin(t) * 1.12
        p = c + d * cx + e * cy
        o = (d * math.cos(t) + e * math.sin(t)).normalized()
        rings.append([bm.verts.new(p + o * r * u + n * r * v) for (u, v) in ((1, 0), (0, 0.42), (-1, 0), (0, -0.42))])
    for k in range(N):
        A, B = rings[k], rings[(k + 1) % N]
        for j in range(4):
            j2 = (j + 1) % 4
            bm.faces.new((A[j], A[j2], B[j2], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, CHAINC, STEEL, lvl=lvl)


def chain(g, p0, p1, sag, pitch=0.050):
    """p0→p1 sarkan zincir."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    n = max(4, int(round(L * 1.01 / pitch)))
    P = [p0.lerp(p1, k / n) - Vector((0, 4 * sag * (k / n) * (1 - k / n), 0)) for k in range(n + 1)]
    h = Vector((p1.x - p0.x, 0, p1.z - p0.z)).cross(Vector((0, 1, 0)))
    for k in range(n):
        d = P[k + 1] - P[k]
        side = h if k % 2 else d.cross(h)
        link(g, (P[k] + P[k + 1]) / 2, d, side, pitch * 1.32, 0.030, 0.0048)
    CHAINS.append((tuple(p0), tuple(p1)))


def posts(g):
    """Köşelerdeki direkler: yuvarlak tabanlı konik sac ayak, dört kaburga, boru, tepede başlık ve halka; açık kapakları tutan
    zincirler."""
    yt = DH - 0.004
    for (x, z, rf) in POSTS:
        s = 1 if x > 0 else -1
        with g.at(Tr(x, DH, z) @ Ry(0.4)):
            lathe(g, (0, 0, 0), 'y', [(rf, 0.0), (rf, 0.007), (rf - 0.012, 0.009), (rf - 0.018, 0.012), (0.026, 0.225), (0.023, 0.228), (0.0165, 0.228)], None, PAINT, n=12, lvl=0)
            for k in range(4):
                with g.at(Ry(math.pi / 2 * k)):
                    prism(H.Drop(g, (0, -1, 0)), [(0.022, 0.212), (0.030, 0.212), (rf - 0.007, 0.009), (rf - 0.025, 0.009)], -0.0025, 0.0025, 'zy', None, PAINT, lvl=1)
                    nut(g, ((rf - 0.006) * 0.707, 0.008, (rf - 0.006) * 0.707), (0, 1, 0), 0.011, washer=False)
            cyl(H.Drop(g, (0, -1, 0)), (0, 0.41, 0), 0.0165, 0.370, 'y', None, PAINT, n=12, lvl=0)
            lathe(g, (0, 0, 0), 'y', [(0.0165, 0.585), (0.024, 0.586), (0.024, 0.600), (0.018, 0.606), (0.0, 0.607)], None, PAINT, n=12, lvl=1)
        top = Vector((x, DH + 0.572, z))
        torus(g, tuple(top), 'y', 0.0215, 0.0045, STEEL_C, STEEL, n=12, m=5, lvl=1)
        ze = ZS1 - 0.045 if z > 0 else ZS0 + 0.045
        ends = [Vector((s * (SIDE_X1 - 0.028), yt + 0.022, ze))]
        if z < 0:
            ends.append(Vector((s * (XT - 0.045), yt + 0.022, TAIL_Z1 + 0.028)))
        for e in ends:
            # kapaktaki köprü (zincirin ucu)
            tube(g, [tuple(e + Vector((-0.012, -0.020, 0))), tuple(e + Vector((-0.012, 0.002, 0))), tuple(e + Vector((0.012, 0.002, 0))), tuple(e + Vector((0.012, -0.020, 0)))],
                 0.0045, STEEL_C, STEEL, n=6, lvl=1)
            d = (e - top)
            dh = Vector((d.x, 0, d.z)).normalized()
            chain(g, tuple(top + dh * 0.026), tuple(e), 0.045)
        H.rust_at((x, DH + 0.56, z), 0.016, 0.16)


def rear_end(g):
    """Arka uç: kiriş uçları, iki sıra delikli travers, asılı çeki kirişi ve kancası, sol arkada basamak merdiveni, bijon kolu."""
    zr = ZBR + 0.02
    a0, a1 = zr - 0.036, zr - 0.030
    holes = [Y.ring(0.0132, 8, 0.2, -0.304 + 0.038 * k, yy) for yy in (0.799, 0.838) for k in range(17)]
    Y.plate3(g, rect(-0.345, 0.765, 0.345, 0.872), holes, a0, a1, 'xy', CH, PAINT, lvl=0, edge_lvl=1)
    for (yy, h) in ((0.762, 1), (0.875, -1)):
        boxr(g, -0.345, 0.345, yy - 0.003, yy + 0.003, a0, zr + 0.03, CH, PAINT, lvl=1)
    for s in (1, -1):
        box(g, (s * XRL, 0.820, zr - 0.022), (0.085, 0.165, 0.050), CH, PAINT, bev=0.004, lvl=0)
        for (dx, dy) in ((-0.026, 0.055), (0.026, 0.055), (-0.026, -0.055), (0.026, -0.055)):
            nut(g, (s * XRL + dx, 0.820 + dy, zr - 0.047), (0, 0, -1), 0.018, col=CH, washer=False)
        # çeki kirişini taşıyan askı levhaları
        Y.plate3(g, H.fillet([(zr + 0.050, 0.760), (zr + 0.050, 0.590), (zr - 0.050, 0.520), (zr - 0.050, 0.760)], [0, 0.03, 0.0, 0], n=3), [], s * 0.352 - 0.004, s * 0.352 + 0.004, 'zy', CH,
                 PAINT, lvl=0, edge_lvl=1)
        for (zz, yy) in ((zr - 0.025, 0.725), (zr + 0.025, 0.725), (zr - 0.025, 0.665)):
            nut(g, (s * 0.356 if s > 0 else -0.356, yy, zz), (s, 0, 0), 0.016, col=CH, washer=False)
    zc = zr - 0.065
    boxr(g, -0.56, 0.56, 0.515, 0.612, zc - 0.028, zc + 0.028, CH, PAINT, bev=0.004, lvl=0)
    for x in (-0.535, -0.352, -0.20, 0.20, 0.352, 0.535):
        w = 0.022 if abs(x) < 0.5 else 0.045
        boxr(g, x - w, x + w, 0.505, 0.622, zc - 0.036, zc + 0.036, CH, PAINT, bev=0.003, lvl=1)
        nut(g, (x, 0.563, zc - 0.036), (0, 0, -1), 0.020, col=CH, washer=False)
    # çeki kancası
    box(g, (0.0, 0.563, zc - 0.036), (0.120, 0.125, 0.018), CH, PAINT, bev=0.003, lvl=0)
    tube(g, [(0, 0.585, zc - 0.04), (0, 0.585, zc - 0.085), (0, 0.560, zc - 0.118), (0, 0.520, zc - 0.118), (0, 0.490, zc - 0.092), (0, 0.498, zc - 0.062)], 0.019, CH, PAINT, n=10, lvl=0)
    Y.bar(g, (0, 0.600, zc - 0.066), (0, 0.508, zc - 0.060), 0.022, 0.008, (0, 0, -1), STEEL_C, STEEL, lvl=1)
    for (dx, dy) in ((-0.045, 0.046), (0.045, 0.046), (-0.045, -0.046), (0.045, -0.046)):
        nut(g, (dx, 0.563 + dy, zc - 0.045), (0, 0, -1), 0.018, col=CH, washer=False)
    # sol arkada basamak: iki dik çubuk, bir ara ve bir alt basamak
    zz = ZBR - 0.022
    tube(g, [(0.655, 1.130, zz), (0.655, 0.645, zz), (0.665, 0.625, zz), (0.855, 0.625, zz), (0.865, 0.645, zz), (0.865, 1.130, zz)], 0.0105, None, PAINT, n=8, lvl=0)
    cylp(g, (0.655, 0.860, zz), (0.865, 0.860, zz), 0.0095, None, PAINT, n=8, lvl=0)
    for x in (0.655, 0.865 - 0.045):
        boxr(g, x - 0.018, x + 0.018, 1.100, 1.160, zz - 0.012, zz + 0.020, None, PAINT, bev=0.002, lvl=1)
    for s in (1, -1):
        # askının içindeki raf köşebendi
        boxr(g, min(s * 0.268, s * 0.348), max(s * 0.268, s * 0.348), 0.690, 0.695, zr - 0.050, zr + 0.045, CH, PAINT, lvl=1)
    # kazma başı: solda, kasanın arka kenarından inen iki lamada (sivri ucu dışa, yassı ucu içe)
    zb, ex, ey = ZBR - 0.045, 0.610, 0.925
    lathe(g, (ex, ey, zb), 'z', [(0.0165, -0.030), (0.030, -0.030), (0.035, -0.020), (0.035, 0.020), (0.030, 0.030), (0.0165, 0.030)], STEEL_C, STEEL, n=14, lvl=0)
    for h in (1, -1):
        Y.quad(g, [(ex + 0.0165 * math.cos(a), ey + 0.0165 * math.sin(a), zb + h * 0.020) for a in [2 * math.pi * k / 8 for k in range(8)]], (0, 0, h), 0x4A3B26, WOOD, lvl=1)
    sq = [(-0.0135, -0.0135), (0.0135, -0.0135), (0.0135, 0.0135), (-0.0135, 0.0135)]
    sweep(g, [(ex + 0.026, ey + 0.002, zb), (ex + 0.100, ey + 0.005, zb), (ex + 0.180, ey - 0.002, zb), (ex + 0.262, ey - 0.018, zb)], sq, STEEL_C, STEEL, lvl=0, up=(0, 0, 1),
          scale=[1.05, 0.90, 0.62, 0.16])
    hexa(g, [(ex - 0.026, ey - 0.014, zb - 0.014), (ex - 0.026, ey + 0.017, zb - 0.014), (ex - 0.026, ey + 0.017, zb + 0.014), (ex - 0.026, ey - 0.014, zb + 0.014),
             (ex - 0.240, ey - 0.026, zb - 0.005), (ex - 0.240, ey + 0.036, zb - 0.005), (ex - 0.240, ey + 0.036, zb + 0.005), (ex - 0.240, ey - 0.026, zb + 0.005)], STEEL_C, STEEL, lvl=0)
    for (x, dy) in ((ex + 0.075, -0.016), (ex - 0.110, -0.022)):
        Y.bar(g, (x, 1.140, zb + 0.026), (x, ey + dy - 0.006, zb + 0.026), 0.024, 0.005, (0, 0, -1), None, PAINT, lvl=1)
        boxr(g, x - 0.012, x + 0.012, ey + dy - 0.007, ey + dy - 0.002, zb - 0.022, zb + 0.026, None, PAINT, lvl=1)
        boxr(g, x - 0.012, x + 0.012, ey + dy - 0.007, ey + 0.028, zb - 0.026, zb - 0.021, None, PAINT, lvl=1)


def spare_cradle(g):
    """Yedek tekerin beşiği: basamakta iki dik L, lastiğin altını saran lama, kabine bağlayan mil."""
    cx, cy, cz = SPARE
    R = R_T + 0.004
    P = [(cx, cy + R * math.sin(a), cz + R * math.cos(a)) for a in [math.radians(-90 + d) for d in (-32, -22, -11, 0, 11, 22, 32)]]
    sweep(g, P, [(-0.045, -0.003), (0.045, -0.003), (0.045, 0.003), (-0.045, 0.003)], None, PAINT, lvl=0, up=(0, 1, 0))
    for sg in (1, -1):
        zz = cz + sg * 0.195
        yb = cy - math.sqrt(R * R - 0.195 ** 2) - 0.004
        Y.plate3(g, [(cx - 0.040, 0.434), (cx + 0.055, 0.434), (cx + 0.055, yb), (cx - 0.040, yb)], [], zz - 0.004, zz + 0.004, 'xy', None, PAINT, lvl=0, edge_lvl=1)
        boxr(H.Drop(g, (0, -1, 0)), cx - 0.045, cx + 0.060, 0.434, 0.441, zz - 0.004, zz + sg * 0.040, None, PAINT, lvl=1)
        nut(g, (cx + 0.020, 0.441, zz + sg * 0.022), (0, 1, 0), 0.016, washer=False)
    # tekerin ortasından kabine giden mil (kapıyı açtırmayan kol: gerçek araçta yedek kapıyı kapar)
    cylp(g, (cx + 0.060, cy, cz), (-(XC + 0.003), cy, cz), 0.024, None, PAINT, n=12, lvl=1)


# ================================================================ kamyon
PARTS_ = ('rails', 'front_axle', 'bogie', 'drive', 'front_fenders', 'running_boards', 'rear_fenders', 'bonnet', 'radiator', 'lamps', 'bumper', 'cab', 'curtains',
          'roof', 'windscreen', 'interior', 'bows', 'bed', 'headboard', 'side_boards', 'tail_board', 'posts', 'rear_end', 'spare_cradle')


def truck(g, say=None):
    G = globals()
    for nm in ('wheels',) + PARTS_:
        if say:
            say(g, nm, G[nm])
        else:
            G[nm](g)


# ================================================================ boya kancası: kamyon
BARE_WOOD = 0x64533F       # taban tahtasının boyası kalkmış yeri: kirli, gri-kahve çam
NPL = 12                   # taban tahtası sayısı (14 cm)


def boya(P, trk, wear=1.0, dust=0x8E8061):
    """Kamyonun yüzeyi, koşucunun eskitmesinden önce: lastik dişi ve dişte toprak; jantta toz halkası; tekere bakan yüzlerde sıçrama;
    alt gövdede toz ve akıntı; alta bakan yüzlerde çamur keki; şasi tozu; egzoz isi ve susturucuda ısı pası; kapak çevrelerinde
    benzin lekesi; pas akıntıları; kaput ve çamurlukta atık boya; panjur ve ızgarada pas ve toz; tente yaylarında aşınmış sırt; branda
    lekeleri ve dikişler; camda silecek yayı; taban tahtaları (boyuna, ayak altında aşınmış boya) ve yatık kapaklar."""
    I = np.nonzero(trk)

    def take(a):
        return a[I]
    x, y, z, nx, ny, nz, cls, pat, AO, AOS, n1, n2, hi = (take(getattr(P, k)) for k in
                                                          ('x', 'y', 'z', 'nx', 'ny', 'nz', 'cls', 'pat', 'AO', 'AOS', 'n1', 'n2', 'hi'))
    C, Hh, GL, OIL = take(P.C).astype(np.float32), take(P.H).astype(np.float32), take(P.GL).astype(np.float32), take(P.OIL).astype(np.float32)
    K, lin, f0 = P.K, P.lin_hex, P.fbm
    n = len(x)

    def fbm(a, b, c, o=3):
        return f0(*(np.broadcast_to(np.asarray(t, np.float32), (n,)) for t in (a, b, c)), o)

    def st(v, a, b):
        """a..b arasında 0..1 (doğrusal)."""
        return np.clip((v - a) / (b - a), 0, 1)

    def ton(h, v):
        return lin(h) * np.asarray(v, np.float32)[:, None]

    def put(m, col, a):
        """m maskesinde renge a oranında karışım."""
        nonlocal C
        a = np.clip(np.broadcast_to(np.asarray(a, np.float32), (n,)) * m, 0, 1)[:, None]
        C = C * (1 - a) + np.asarray(col, np.float32) * a

    def near(h, tol=0.004):
        return np.all(np.abs(C - lin(h)) < tol, axis=-1)
    DUSTC, MUDC, EARTHC = 0x8E8061, 0x5A4732, 0x75664C
    pnt = (cls == K.PAINT) | (cls == K.BLACK)
    rubber, glass, wood, canv = cls == K.RUBBER, cls == K.GLASS, cls == K.WOOD, cls == K.CANVAS
    chs = pnt & near(CH)
    star, lens, seat, chn = near(STAR_C), glass & near(LENS_C), near(SEATC), near(CHAINC)
    body = pnt & ~chs
    flt = wood & (ny > 0.6) & (np.abs(y - DH) < 0.012) & (np.abs(x) < XB + 0.002)
    ax = np.abs(x)
    nA, nB = fbm(x * 9 + 2, y * 9 + 5, z * 9 + 1), fbm(x * 24 + 4, y * 24 + 2, z * 24 + 7)

    # --- saclar ayrı ayrı boyanmış ve solmuş: kaput, çamurluk, kabin, kapı, kapaklar arasında küçük ton farkı
    ton_ = np.ones(n, np.float32)
    for (m, t) in ((z > ZW + 0.23, 1.035), ((z > ZW - 0.6) & (z < ZW) & (ax > XC - 0.02) & (y > 0.7), 0.965), ((z < ZW - 0.6) & (z > ZCR - 0.02), 1.0),
                   ((ax > SIDE_X0 - 0.005) & (y > 1.12) & (y < 1.23) & (z < ZS1 + 0.01), 1.04), ((z < TAIL_Z0) & (y > 1.12), 0.98), ((y < 1.02) & (ax > RXI) & (z < 1.56), 0.95)):
        ton_ = np.where(m, t, ton_)
    C = np.where(body[:, None], C * ton_[:, None], C)
    kpt = body & (z > 2.872) & (z < 3.797) & (y > 0.905) & (ax < np.interp(z, [2.640, 2.760, 2.890, 3.345, 3.800], [0.688, 0.630, 0.574, 0.452, 0.340]) + 0.012)
    C = np.where(kpt[:, None], C * np.array([1.04, 0.995, 0.98], np.float32), C)                                    # kaput: 3,5 derece sarıya

    # --- elle aşınan yerler (kol, basamak): incelmiş boya, yer yer çıplak çelik
    wm = np.abs(pat - H.P_WORN) < 0.5
    if wm.any():
        w = st(fbm(x * 30, y * 30, z * 30, 2), 0.40, 0.62)
        put(wm, ton(0x7A7A74, 0.8 + 0.4 * hi), 0.6 * w)
        GL += 0.25 * wm * w

    # --- lastikler: iki yanda takozlar, ortada zikzak oluk; dişte toprak, sırtta ve yanakta toz
    near_w, lst = np.zeros(n, bool), np.zeros(n, bool)
    spray = np.zeros(n, np.float32)
    TOZ_L = 0x777060            # lastikteki kuru toz: kasadakinden gri
    RMUD = RIM + 0.012
    for (c, s, kind) in TYRES:
        u = (x - c[0]) * s
        dy, dz = y - c[1], z - c[2]
        rad = np.sqrt(dy * dy + dz * dz) + 1e-5
        zone = (rad < R_T + 0.014) & (np.abs(x - c[0]) < 0.145)
        near_w |= zone
        k_mud = 0.45 if kind == 'yedek' else 1.0
        m = rubber & zone
        if m.any():
            th = np.arctan2(dy, dz) * 44 / (2 * math.pi)
            uu = np.abs(u)
            fr = th + np.where(u > 0, 0.0, 0.5)
            fr = np.abs(fr - np.floor(fr) - 0.5)                    # 0 takozun ortası … 0,5 oluğun ortası
            crown = m & (rad > 0.4225) & (uu < 0.066)
            lat_ = crown & (uu > 0.030) & (fr > 0.345)
            zz_ = np.abs(th - np.floor(th) - 0.5) * 2                 # 0..1 zikzak
            zig = crown & (np.abs(uu - (0.0185 + 0.0075 * np.where(u > 0, zz_, 1 - zz_))) < 0.0050)
            sh = m & (rad > 0.392) & (rad <= 0.4245) & (uu > 0.055) & (fr > 0.30)
            grv = lat_ | zig
            Hh = Hh - 0.0085 * grv - 0.0055 * sh
            C = np.where(grv[:, None], C * 0.50, C)
            C = np.where(sh[:, None], C * 0.66, C)
            grey = st(rad, 0.300, R_T)
            bot = st(0.36 - y, 0.0, 0.30) if kind == 'yol' else np.zeros(n, np.float32)                               # yere yakın alt yay
            lek = fbm(x * 5 + 3, y * 5 + 1, z * 5 + c[2], 3)
            kau = ton(0x373733, (0.82 + 0.36 * lek) * (0.92 + 0.16 * n2) * (1 - 0.30 * np.clip((0.90 - AOS) / 0.5, 0, 1)))        # yaşlanmış koyu gri kauçuk
            kau = kau * np.where(grv, 0.46, np.where(sh, 0.62, 1.0)).astype(np.float32)[:, None]
            C = np.where(m[:, None], kau, C)
            nn = fbm(x * 9 + c[0] * 3, y * 9 + 1.7, z * 9 + c[2] * 3)
            put(m & (grv | sh), ton(TOZ_L, 0.78 + 0.4 * hi), np.clip(0.10 + 0.55 * (nn - 0.35) + 0.18 * bot, 0.03, 0.42) * k_mud)
            film = (0.012 + 0.030 * grey ** 2 + 0.085 * crown + 0.17 * bot) * (0.4 + 1.1 * fbm(x * 4, y * 4 + 3, z * 4 + 1, 2))
            put(m, ton(TOZ_L, 0.85 + 0.3 * n2), np.clip(film, 0, 0.26) * k_mud)
            # yanakta iki ince kabartma halka ve dipte toz çizgisi
            for r0 in (0.312, 0.352):
                Hh = Hh + 0.0016 * m * (uu > 0.05) * np.exp(-((rad - r0) / 0.0045) ** 2)
            put(m & (uu > 0.05), ton(TOZ_L, 0.85 + 0.2 * n2), (0.10 + 0.14 * bot) * np.exp(-((rad - 0.300) / 0.012) ** 2) * k_mud)
            ck = st(fbm(x * 14 + 1, y * 14 + 2, z * 14 + 3), 0.62, 0.70) * (rad > RIM + 0.05) * (0.12 + 0.88 * bot)
            put(m, ton(MUDC, 0.8 + 0.4 * hi), 0.42 * ck * k_mud)
            Hh = Hh + 0.0012 * m * ck
            lst |= m
        md = pnt & zone & (rad < RMUD)
        if md.any():
            ring = st(rad, 0.10, RIM)
            amt = (0.12 + 0.40 * ring ** 1.4) * (0.45 + 0.9 * fbm(x * 6 + 2, y * 6, z * 6 + 5, 2)) * k_mud
            put(md, ton(0x776A4D, 0.82 + 0.36 * n2), np.clip(amt, 0, 0.62))
            put(md & (ring > 0.2), ton(MUDC, 0.8 + 0.4 * hi), 0.62 * k_mud * st(fbm(x * 24 + 4, y * 24, z * 24 + 2, 2), 0.62, 0.70))
            # jant dudağında kalkmış boya, bijonların dibinde pas
            lip = md & (np.abs(rad - 0.288) < 0.010)
            put(lip, ton(0x55483A, 0.8 + 0.4 * hi), 0.75 * st(fbm(x * 30 + 1, y * 30, z * 30 + 5), 0.56, 0.64))
            bz = md & (np.abs(rad - 0.1205) < 0.022) & (u > 0)
            put(bz, ton(0x6A4227, 0.8 + 0.4 * hi), 0.40 * st(nB, 0.50, 0.66))
        if kind == 'yol':
            # tekere BAKAN yüzlere sıçrama: uzaklık lastik sırtının en yakın noktasından
            qx = np.clip(x, c[0] - TW / 2, c[0] + TW / 2)
            vx, vy, vz = qx - x, c[1] + dy / rad * R_T - y, c[2] + dz / rad * R_T - z
            vl = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-4
            face = np.clip((nx * vx + ny * vy + nz * vz) / vl + 0.35, 0, 1)
            f = np.clip(1 - vl / 0.75, 0, 1) ** 1.6 * (0.5 + 0.5 * np.clip(-dz / rad, 0, 1)) * np.clip((c[1] + R_T + 0.30 - y) / 0.50, 0, 1) * face
            spray = np.maximum(spray, f.astype(np.float32))

    # --- kaput, çamurluk, kabin: kenar ve sırtlarda topak topak atmış boya (koyu çelik ve astar), birkaç çizik
    skin_ = body & (y > 0.70) & (z > ZCR - 0.03) & ~near_w
    hump = np.zeros(n, np.float32)
    hump = np.maximum(hump, np.exp(-((np.abs(ax - 0.36) - 0.0) / 0.10) ** 2) * (z > 2.88) * (y > 1.32))          # kaputun omuz çizgisi
    hump = np.maximum(hump, 0.9 * st(z, 3.70, 4.10) * (ax > 0.40) * (y < 1.03))                                    # çamurluğun önü
    hump = np.maximum(hump, 0.7 * np.exp(-((ax - XO) / 0.05) ** 2) * (y < 1.04))                                   # çamurluğun dış kenarı
    hump = np.maximum(hump, 0.8 * np.exp(-((y - YS) / 0.05) ** 2) * (z < ZW + 0.2))                                # kapının alt kenarı
    hump = np.maximum(hump, 0.55 * np.exp(-((z - ZD0) / 0.02) ** 2) + 0.55 * np.exp(-((z - ZW) / 0.02) ** 2))      # kapı aralığı
    cl = fbm(x * 3.3 + 7, y * 3.3 + 1, z * 3.3 + 4)
    ch_ = fbm(x * 40 + 3, y * 40 + 8, z * 40 + 1, 2) * 0.65 + 0.35 * fbm(x * 13 + 5, y * 13, z * 13 + 2, 2)
    th = 0.760 - 0.085 * hump - 0.10 * st(cl, 0.46, 0.66)
    chip = st(ch_, th, th + 0.018) * skin_
    put(skin_, ton(0x433B30, 0.8 + 0.5 * hi), 0.85 * chip)
    halo = st(ch_, th - 0.045, th - 0.01) * skin_ * (1 - chip)
    C = C * (1 + 0.12 * halo)[:, None]
    GL += 0.06 * chip
    lng = np.abs(fbm(x * 2.6 + 9, y * 5, z * 24 + 3, 2) - 0.5)
    scr = skin_ & (lng < 0.0035) & (hi > 0.50) & (cl > 0.47) & (ny > 0.15)
    put(scr, ton(0x4A4438, 0.8 + 0.4 * hi), 0.72)
    # kaputun orta menteşesi ve radyatör çemberi: elin ve bezin parlattığı sırt
    hg = body & (ax < 0.020) & (z > 2.88) & (z < 3.80) & (y > 1.40)
    put(hg, ton(0x77756A, 0.8 + 0.4 * hi), 0.65 * st(fbm(x * 30, y * 30, z * 9 + 2), 0.44, 0.58))
    # panjurlar: ince pas ve kurum, dudaklarında aşınma; ızgara: toz ve böcek, altında çamur
    lv = body & (y > 1.02) & (y < 1.285) & (z > 3.03) & (z < 3.67) & (ax > 0.36)
    put(lv, ton(0x57412D, 0.75 + 0.5 * hi), 0.22 + 0.42 * st(fbm(x * 5, y * 11 + 3, z * 11 + 2), 0.40, 0.62))
    put(body & (z > 2.95) & (z < 3.72) & (ax > 0.40) & (y < 1.03) & (y > 0.92), ton(0x3E372A, 1.0 + 0.0 * hi), 0.28 * st(fbm(x * 3, y * 1.2, z * 16 + 1), 0.46, 0.64))
    gr = body & (z > 3.885) & (ax < 0.285) & (y > 0.70) & (y < 1.37) & (AO < 0.80)
    put(gr, ton(0x5F553F, 0.8 + 0.4 * hi), 0.20 + 0.35 * st(nA, 0.40, 0.62))
    put(gr & (y < 1.02), ton(MUDC, 0.8 + 0.4 * hi), 0.55 * st(nB + 0.25 * (1.02 - y), 0.56, 0.68))

    # --- yerden yukarı incelen toz, yağmurun indirdiği izler, sıçrama topakları
    low = (body | chs | wood) & ~near_w & ~flt
    put(low, ton(0x80704F, 0.85 + 0.3 * n2), np.clip(0.40 * spray ** 1.2, 0, 0.40))
    clump = st(fbm(x * 16 + 3, y * 16 + 1, z * 16 + 8) + 0.20 * spray, 0.74, 0.81) * st(spray, 0.18, 0.48)
    dots = st(fbm(x * 38 + 5, y * 38 + 2, z * 38 + 1, 2) + 0.16 * spray, 0.73, 0.79) * st(spray, 0.08, 0.33)
    sp = np.clip(np.maximum(0.72 * clump, 0.55 * dots), 0, 0.8) * low
    put(low, ton(MUDC, 0.8 + 0.4 * hi), sp)
    Hh = Hh + 0.0007 * sp
    vert_ = low & (np.abs(ny) < 0.55)
    drip = fbm(x * 11 + 2, y * 1.3 + 5, z * 11 + 7)
    band = np.clip((1.02 - y) / 0.52, 0, 1) ** 1.3 * (0.30 + 0.70 * drip) + st(drip, 0.58, 0.78) * np.clip((1.50 - y) / 0.7, 0, 1) * 0.32
    put(vert_, ton(0x82734F, 0.88 + 0.24 * n2), np.clip(band * 0.48, 0, 0.52))
    under = low & (ny < -0.3) & (y < 1.19)
    put(under, ton(MUDC, 0.8 + 0.4 * hi), 0.36)
    cake = st(nA, 0.44, 0.54) * under
    put(under, ton(EARTHC, 0.8 + 0.4 * hi), 0.52 * cake)
    Hh = Hh + 0.0012 * cake
    c2 = chs & (y < 1.1)
    put(c2, ton(0x6B5D44, 0.8 + 0.4 * hi), np.clip(0.26 + 0.45 * (fbm(x * 5, y * 5 + 2, z * 5 + 1) - 0.3), 0.12, 0.6))
    put(c2, ton(0x5E3D26, 0.75 + 0.5 * hi), 0.42 * st(fbm(x * 12 + 6, y * 12, z * 12 + 3), 0.54, 0.68))
    # yayların yaprak aralarında yağlı kir, millerde gres
    oily = c2 & (((ax > 0.34) & (ax < 0.54) & (AOS < 0.75) & (y < 0.75)))
    put(oily, ton(0x1E1912, 1.0 + 0.0 * hi), 0.45 * st(nB, 0.40, 0.60))
    GL += 0.12 * oily * st(nB, 0.40, 0.60)

    # --- egzoz: susturucu ve boruda ısı pası, uçta is; ucun önündeki çamurlukta ve kiriş yanında duman lekesi
    ex = np.array(EX_TIP)
    d = np.array(EX_DIR) / np.linalg.norm(EX_DIR)
    vx, vy, vz = x - ex[0], y - ex[1], z - ex[2]
    t = np.clip(vx * d[0] + vy * d[1] + vz * d[2], 0, None)
    lat = np.sqrt((vx - t * d[0]) ** 2 + (vy - t * d[1]) ** 2 + (vz - t * d[2]) ** 2)
    so = np.exp(-(lat / (0.05 + 0.40 * t)) ** 2) * np.exp(-t / 0.7) * (0.6 + 0.6 * nA)
    put(~glass, lin(0x17140F), np.clip(so, 0, 0.80))
    dmin = np.full(n, 9.0, np.float32)
    for (a_, b_, r_) in EXHAUST:
        a_, b_ = np.array(a_), np.array(b_)
        v_ = b_ - a_
        t_ = np.clip(((x - a_[0]) * v_[0] + (y - a_[1]) * v_[1] + (z - a_[2]) * v_[2]) / (v_ @ v_), 0, 1)
        dmin = np.minimum(dmin, np.sqrt((x - a_[0] - t_ * v_[0]) ** 2 + (y - a_[1] - t_ * v_[1]) ** 2 + (z - a_[2] - t_ * v_[2]) ** 2) - r_)
    heat = chs & (dmin < 0.008)
    hn = fbm(x * 11 + 4, y * 11 + 2, z * 11 + 6)
    put(heat, ton(0x6A4329, 0.70 + 0.55 * hi), np.clip(0.38 + 0.9 * (hn - 0.35), 0.25, 0.88))
    put(heat, ton(0x8A7A68, 0.9 + 0.2 * hi), 0.45 * st(fbm(x * 23, y * 23 + 7, z * 23 + 1, 2), 0.62, 0.68))
    GL -= 0.08 * heat
    put(np.sqrt(vx * vx + vy * vy + vz * vz) < 0.075, lin(0x100E0B), 0.88 * np.clip(1 - np.sqrt(vx * vx + vy * vy + vz * vz) / 0.075, 0, 1))

    # --- kapaklar: iki yandaki bidon, torpido üstündeki depo ağzı ve radyatör kapağı: taşan benzin ya da su izi
    yq = hood_yt(3.80)
    for (cx, cy, cz, r0, dark) in ((0.742, 0.690, 1.8495, 0.075, 0.55), (-0.742, 0.690, 1.8495, 0.075, 0.55), (0.0, yq, 3.850, 0.060, 0.30)):
        m = body & (ny > 0.2) & (np.abs(y - cy) < 0.07)
        dd = np.sqrt((x - cx) ** 2 + (z - cz) ** 2)
        a = np.clip(1 - dd / (r0 + 0.06 * fbm(x * 9 + 1, y * 3, z * 9 + 2, 2)), 0, 1) ** 0.6
        put(m, lin(0x2A2217), dark * a)
        GL += 0.25 * a * m * (dark > 0.4)

    # --- pas akıntıları (menteşe, mandal, cıvata altı)
    vert = (body | wood) & (np.abs(ny) < 0.35)
    acc = np.zeros(n, np.float32)
    for (p, w, L) in H.RUST_SRC:
        L = max(L, 0.02)
        dyv = p[1] - y
        m = vert & (dyv > -0.004) & (dyv < L) & (np.abs(x - p[0]) < 0.12) & (np.abs(z - p[2]) < 0.12)
        if m.any():
            r_ = np.clip(dyv / L, 0, 1)
            wig = np.maximum(w * (1 + 0.6 * r_) + 0.004 * np.sin(dyv * 60 + p[0] * 13), 1e-3)
            acc = np.maximum(acc, np.where(m, np.clip(1 - np.sqrt((x - p[0]) ** 2 + (z - p[2]) ** 2) / wig, 0, 1) * (1 - r_) ** 1.3, 0))
    put(vert, ton(0x6B3F24, 0.75 + 0.4 * hi), np.clip(0.72 * acc * (0.6 + 0.6 * fbm(x * 40, y * 12, z * 40, 2)), 0, 0.7))

    # --- tente yayları: sırtta incelmiş boya, aralarında toz ve su izi; üst dönüşte aşınma
    bw = body & (z > ZBOW0 - 0.002) & (z < ZBOW1 + 0.002) & (y > 1.045) & (ax < XBOW + 0.02) & ((ax > XBOW - 0.02) | (y > 2.12))
    if bw.any():
        wb = (ZBOW1 - ZBOW0) / NBOW
        v = np.abs((z - ZBOW0) / wb - np.floor((z - ZBOW0) / wb) - 0.5) * 2                 # 0 sırt … 1 aralık
        put(bw, ton(0x3A3426, 1.0 + 0.0 * hi), 0.55 * st(v, 0.66, 0.95))
        put(bw, ton(0x74785A, 0.9 + 0.2 * hi), 0.30 * (1 - st(v, 0.10, 0.45)) * (0.4 + 0.8 * n2))
        wc = st(fbm(x * 9 + 3, y * 9, z * 60 + 1) + 0.16 * np.exp(-((ax - 0.74) / 0.10) ** 2) * (y > 2.10), 0.60, 0.67) * (1 - st(v, 0.35, 0.6))
        put(bw, ton(0x7C7C74, 0.8 + 0.45 * hi), 0.78 * wc)
        GL += 0.22 * bw * wc

    # --- branda: güneşin ağarttığı üst, çıtaların üstünde sürtünme, dikişler, su lekesi halkaları, eteğin ucunda ve pencere çevresinde kir
    if canv.any():
        C = np.where(canv[:, None], C * (lin(0x927F52) / lin(CANV)), C)
        top = canv & (ny > 0.45)
        sidec = canv & ~top
        lf = fbm(x * 1.5 + 2, y * 1.5, z * 1.5 + 6, 3)
        put(top, ton(0xA48F5F, 0.9 + 0.2 * n2), 0.06 + 0.28 * st(lf, 0.40, 0.66))
        for zb in (1.95, 2.30):
            put(top, ton(0xAC9C74, 0.9 + 0.2 * hi), 0.42 * np.exp(-((z - zb) / 0.014) ** 2) * (0.4 + 0.8 * n2))
            put(top, ton(0x5F5236, 1.0 + 0.0 * hi), 0.26 * np.exp(-((z - zb + 0.036) / 0.018) ** 2) * (0.4 + 0.8 * nA))
        for zs in (2.10, 2.46):
            seam = np.exp(-((z - zs) / 0.0050) ** 2) * top
            put(top, ton(0x574A30, 1.0 + 0.0 * hi), 0.55 * seam)
            Hh = Hh - 0.0010 * seam + 0.0010 * top * np.exp(-((z - zs - 0.012) / 0.006) ** 2)
        ring = np.exp(-((lf - 0.475) / 0.010) ** 2) + 0.8 * np.exp(-((lf - 0.585) / 0.008) ** 2)
        put(canv, ton(0x5C4C2F, 1.0 + 0.0 * hi), 0.36 * ring * st(nA, 0.34, 0.56))
        put(canv, ton(0x4F432C, 0.9 + 0.2 * hi), 0.42 * st(fbm(x * 4.2 + 8, y * 4.2, z * 4.2 + 1), 0.58, 0.72))
        # etekte ve perdede dik kırışık, alt kenarda ıslak kir
        fold = fbm(x * 20 + 1, y * 1.6 + 3, z * 20 + 5, 2)
        C = np.where(sidec[:, None], C * (0.80 + 0.44 * st(fold, 0.30, 0.70))[:, None], C)
        Hh = Hh + 0.0016 * sidec * (fold - 0.5)
        put(sidec & (y < 1.70), ton(0x55482F, 0.9 + 0.2 * hi), 0.55 * np.clip((1.68 - y) / 0.13, 0, 1) * (0.35 + 0.9 * nA))
        fr = np.maximum(np.abs(z - 2.35) / 0.197, np.abs(y - 1.8385) / 0.1755)
        put(sidec & (ax < 0.735) & (z > 2.06), ton(0x4A3E28, 1.0 + 0.0 * hi), 0.48 * np.exp(-((fr - 1.02) / 0.05) ** 2) * (0.4 + 0.8 * nB))
        stc = canv & (np.abs(fr - 1.11) < 0.012) & (ax < 0.735) & (z > 2.06)
        put(stc, ton(0x4D412B, 1.0 + 0.0 * hi), 0.45)

    # --- camlar: ince toz; ön camda her silecekten bir yelpaze az daha temiz, kenarı yumuşak; selüloit pencerede sararma ve çizik
    ws = glass & (np.abs(z - 2.628) < 0.012) & (ax < 0.64) & (y > 1.55)
    cel = glass & (ax > 0.69) & (z < 2.62)
    if ws.any():
        amt = (0.085 + 0.075 * st(1.80 - y, 0.0, 0.20)) * (0.8 + 0.4 * nA)
        clean = np.zeros(n, np.float32)
        for px in (-0.33, 0.27):
            rr = np.hypot(x - px, y - 2.072)                                    # silecek mili
            an = np.arctan2(x - px, 2.072 - y)
            d_ = np.minimum(0.315 - rr, rr * np.sin(np.clip(0.93 - np.abs(an), -1.5, 1.5)))           # yelpazenin kenarına uzaklık (m)
            t_ = st(d_, -0.016, 0.022)
            clean = np.maximum(clean, t_ * t_ * (3 - 2 * t_))
        a = np.clip(amt * (1 - 0.80 * clean), 0, 0.30)
        put(ws, ton(DUSTC, 0.85 + 0.3 * n2), a)
        GL -= 0.55 * a * ws
    put(cel, ton(0x8C7C52, 0.9 + 0.2 * n2), 0.20 + 0.16 * nA)
    put(cel, ton(0xA59A7C, 1.0 + 0.0 * hi), 0.30 * st(fbm(x * 3, y * 34 + 2, z * 5, 2), 0.60, 0.66))
    GL -= 0.22 * cel
    # far camı: oluklu cam, arkasında yansıtıcı çanak ve ampul
    if lens.any():
        lr = np.hypot(ax - 0.500, y - 1.138)
        put(lens, ton(0x5E625C, 1.0 + 0.0 * hi), 0.55 * np.exp(-((lr - 0.070) / 0.020) ** 2))
        put(lens, ton(0xC9CBBE, 1.0 + 0.0 * hi), 0.55 * np.clip(1 - lr / 0.036, 0, 1) ** 0.7)
        fl = 0.5 + 0.5 * np.sin((ax - 0.5) * 2 * math.pi / 0.0235)
        C = np.where(lens[:, None], C * (0.80 + 0.26 * fl)[:, None], C)
        Hh = Hh + 0.0010 * lens * fl
        put(lens, ton(DUSTC, 0.9 + 0.2 * n2), 0.14 + 0.26 * st(1.10 - y, 0.0, 0.08) * (0.5 + nA))

    # --- yıldız: kararmış pirinç, çukurunda kir (parlak pirinç sınıfı yerine boya sınıfında)
    if star.any():
        cls[star] = K.PAINT
        C = np.where(star[:, None], ton(0xA0854A, 0.80 + 0.30 * n2), C)
        put(star, lin(0x3A2F1C), 0.45 * st(nB, 0.48, 0.64))
        GL += 0.32 * star
    # oturak derisi: oturulan yerde parlamış, dikişte koyu
    put(seat, ton(0x6A5438, 0.8 + 0.4 * hi), 0.45 * st(nA, 0.44, 0.60))
    # zincir: ince pas, baklaların değdiği yerde parlak
    put(chn, ton(0x5C3B25, 0.75 + 0.5 * hi), 0.25 + 0.45 * st(fbm(x * 15, y * 15, z * 15 + 4), 0.42, 0.62))

    # --- yatık kapaklar: gözlerin ortasında toz ve bot izi, çerçeve ve şeritlerde incelmiş boya
    brd = body & (ny > 0.6) & (y > 1.185) & (y < 1.215) & (((ax > SIDE_X0 - 0.01) & (z > ZS0 - 0.02)) | (z < TAIL_Z0 + 0.01))
    if brd.any():
        fr_ = brd & (y > DH - 0.0025)                      # kabarık lamaların üstü
        pan = brd & ~fr_
        pn = fbm(x * 2.6 + 3, y, z * 2.6 + 1)
        put(pan, ton(0x7F7D62, 0.85 + 0.3 * n2), 0.03 + 0.24 * st(pn, 0.42, 0.68))                                  # ortada soluk, sürtünmüş boya
        scf = st(fbm(x * 9 + 4, y, z * 9 + 2), 0.60, 0.70) * st(pn, 0.46, 0.62)
        put(pan, ton(0x9A9886, 0.85 + 0.3 * hi), 0.42 * scf * st(hi, 0.40, 0.62))
        put(pan, ton(MUDC, 0.8 + 0.4 * hi), 0.42 * st(fbm(x * 13 + 2, y, z * 13 + 6), 0.62, 0.72))
        put(pan, ton(0x33352A, 1.0 + 0.0 * hi), 0.38 * st(0.86 - AOS, 0.0, 0.30))                                    # çerçevenin dibinde kir
        # kabarık lamalar: boyası sürtünmeyle kalkmış, çelik görünür
        wf_ = st(fbm(x * 15 + 1, y, z * 15 + 9) + 0.10 * (hi - 0.5), 0.47, 0.55)
        put(fr_, ton(0x565A44, 0.9 + 0.2 * hi), 0.55 * st(wf_, 0.02, 0.4) * (1 - wf_))
        put(fr_, ton(0x8B8C84, 0.78 + 0.42 * hi), 0.80 * wf_)
        GL += 0.20 * fr_ * wf_

    # --- taban tahtaları: topun çevresinde ve arkada ayak altında aşınmış boya, aralıklarda birikmiş toprak, çizme çamuru
    if flt.any():
        r = np.hypot(x, z)
        zone = 1.00 * np.exp(-((r - 0.74) / 0.46) ** 2) + 0.60 * st(-z, 0.35, 1.00)
        pw = 2 * XB / NPL
        fu = (x + XB) / pw
        gd = np.abs(fu - np.round(fu)) * pw
        ip = np.floor(fu)
        hs = np.modf(np.abs(np.sin(ip * 12.9898 + 4.1) * 43758.5453))[0].astype(np.float32)
        en = fbm(x * 40, y * 40, z * 40, 2)
        lng = fbm(x * 26 + ip * 3.1, y, z * 1.7 + ip * 1.3)
        lv_ = zone * (0.50 + 0.8 * fbm(x * 3.0 + 1.0, y * 2.0, z * 3.0 + 4.0)) + 0.22 * (en - 0.5) + 0.42 * (lng - 0.5) + 0.12 * (hs - 0.5) + \
            0.16 * np.clip(1 - gd / 0.014, 0, 1) * (hi > 0.48)
        bare = st(lv_, 0.50, 0.62)
        put(flt, ton(0x767C5C, 1.0 + 0.0 * hi), 0.50 * st(lv_, 0.34, 0.50) * (1 - bare))
        put(flt, ton(BARE_WOOD, (0.80 + 0.30 * hs) * (0.80 + 0.45 * lng)), 0.90 * bare)
        put(flt, ton(0x3C3224, 1.0 + 0.0 * hi), 0.40 * bare * st(fbm(x * 60, y, z * 3.0 + ip, 2), 0.56, 0.66))      # damar koyuluğu
        dirt = st(fbm(x * 12 + 3, y * 12, z * 12 + 1) + 0.22 * zone, 0.66, 0.76) * zone
        put(flt, ton(0x5F4F39, 0.8 + 0.4 * hi), np.clip(0.62 * dirt, 0, 0.6))
        Hh = Hh + 0.0008 * dirt * flt
        # koşucunun ahşap kuralı yatay yüzde damarı x boyunca ve 12 cm'de bir z'yi kesen aralık çizer; tahtalar burada z boyunca:
        # koşucunun sonucu istenen çıksın diye renk önceden çözülür (_gazmm_boya'daki gibi)
        m1 = fbm(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7)
        F = (0.86 + 0.28 * m1) * (0.95 + 0.1 * n2)
        g_r = fbm(x * 0.9 + 2.0, z * 34, (x + z) * 0.2)
        gap_r = (np.mod(z, 0.12) < 0.006).astype(np.float32)
        m_r = (0.7 + 0.5 * g_r) * (1 - 0.5 * gap_r)
        g_d = fbm(z * 0.9 + 2.0 + ip * 0.7, x * 34, (x + z) * 0.2)
        gap_d = (gd < 0.0046).astype(np.float32)
        m_d = (0.7 + 0.5 * g_d) * (0.88 + 0.24 * hs) * (1 - 0.62 * gap_d)
        a = 0.35 * np.clip((n1 - 0.4) / 0.3, 0, 1)
        lw = np.array([0.2126, 0.7152, 0.0722], np.float32)
        D = ((1 - a) * F * m_d)[:, None] * C + (1.1 * a * (C @ lw))[:, None]
        dA = np.clip(0.6 * np.clip((ny - 0.25) / 0.6, 0, 1) ** 1.3 * (0.3 + 0.7 * fbm(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1)) *
                     (0.65 + 0.35 * np.clip((0.92 - AOS) / 0.5, 0, 1)), 0, 0.88) * wear * 0.55
        DD = lin(dust) * (0.82 + 0.36 * n2)[:, None]
        D = np.maximum((D * (1 - 0.35 * dA)[:, None] - DD * (0.65 * dA)[:, None]) / (1 - dA)[:, None], 0.001)
        al = np.maximum((1 - a) * F * m_r, 1e-3)
        Cp = (D - (1.1 * a * (D @ lw) / (al + 1.1 * a))[:, None]) / al[:, None]
        C = np.where(flt[:, None], np.maximum(Cp, 0.0), C)
        Hh = Hh + (0.003 * gap_r - 0.0035 * gap_d) * flt

    # --- koşucunun yağmur izleri üçte bire iner
    stk = f0(x * 13 + 5.0, y * 0.55, z * 13, 3)
    side_ = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
    r_ = 0.26 * wear * side_ * (pnt | (cls == K.STEEL)) * np.clip((stk - 0.47) / 0.22, 0, 1)
    C = C * ((1 - 0.34 * r_) / np.maximum(1 - r_, 0.05))[:, None]
    nb = int((~np.isfinite(C)).any(axis=-1).sum() + (~np.isfinite(Hh)).sum())
    print('KAMYON BOYA: piksel', n, 'NaN', nb, flush=True)
    if nb:
        C, Hh = np.nan_to_num(C, nan=0.05), np.nan_to_num(Hh, nan=0.0)
    # lastiğin tozu yukarıda çizildi: koşucu kahverengi yer tozunu ve çamurunu sürmesin (DIAL sınıfı kirlenmez), matlığı kauçuğunki
    cls[lst] = K.DIAL
    GL -= 0.28 * lst
    P.C[I], P.H[I], P.GL[I], P.OIL[I] = np.clip(C, 0, 1), Hh, GL, OIL
    P.cls[I] = cls


# ================================================================ UV: boş yer kaplayan uzun, kıvrık ve halka adalar
KES = []                    # son turdaki adalar: (yüz, maliyet, gerçek) ölçüm için


def kes(g, dens=100.0, marg=7.4, passes=4):
    """Tek dokuda U biçimli yaylar, halkalar ve uzun kıvrık şeritler sınır dikdörtgenlerinin çoğunu boş bırakır. Bu işlev koşucunun
    UV gruplamasını (parça ve ağırlık başına izdüşüm yönleri) yaklaşık kurar, boşluğu çok olan adaları enine keser: kesilen
    yerde köşeler ikilenir, biçim ve üçgen sayısı değişmez. Kırığı görünecek yerden (eğri geniş yüzey) kesmez."""
    V = np.array(g.V, np.float64)
    nf = len(g.F)
    lt = np.array([len(f) for f in g.F], np.int64)
    lv = np.array([v for f in g.F for v in f], np.int64)
    lf = np.repeat(np.arange(nf), lt)
    st = np.concatenate([[0], np.cumsum(lt)])
    nx = np.arange(len(lv)) + 1
    nx[st[1:] - 1] = st[:-1]
    c = np.cross(V[lv], V[lv[nx]])
    N = np.zeros((nf, 3))
    for k in range(3):
        N[:, k] = np.bincount(lf, c[:, k], nf)
    AR = np.linalg.norm(N, axis=1) / 2
    N /= np.maximum(2 * AR, 1e-15)[:, None]
    C = np.stack([np.bincount(lf, V[lv, k], nf) for k in range(3)], 1) / lt[:, None]
    lvl, cls, part = np.array(g.flvl), np.array(g.fcls), np.array(g.fpart)
    W = np.ones(nf)
    W[lvl == 1] = 0.8
    W[lvl >= 2] = 0.45
    W[cls == GLASS] = 0.4
    W[(N[:, 1] < -0.6) & (cls != DIAL)] = 0.3
    W[cls == DIAL] = 5.0
    # izdüşüm yönleri: smart_project'in yaptığı gibi (en büyük yüzden başla, 29° içindekilerin ortalaması, 58° dışında yenisi)
    grp = np.zeros(nf, np.int64)
    PN = []
    ch, cl = math.cos(math.radians(29)), math.cos(math.radians(58))
    for key in sorted({(int(a), float(b)) for a, b in zip(part, W)}):
        idx = np.nonzero((part == key[0]) & (W == key[1]))[0]
        idx = idx[np.argsort(-AR[idx], kind='stable')]
        n = N[idx]
        tag = np.zeros(len(idx), bool)
        pn, dirs, best = n[0], [], np.full(len(idx), -1.0)
        extra = np.zeros(len(idx), bool)
        while True:
            m = (~tag & (n @ pn > ch)) | extra
            tag |= m
            av = n[m].sum(0)
            if np.linalg.norm(av) > 1e-9:
                dirs.append(av / np.linalg.norm(av))
                best = np.maximum(best, n @ dirs[-1])
            if tag.all():
                break
            j = np.nonzero(~tag)[0]
            j = j[np.argmin(best[j])]
            if best[j] >= cl or len(dirs) > 60:
                break
            pn = n[j]
            extra = np.zeros(len(idx), bool)
            extra[j] = True
        grp[idx] = len(PN) + np.argmax(n @ np.array(dirs).T, 1)
        PN += dirs
    PN = np.array(PN)
    ang = np.radians(np.arange(0, 90, 5.0))
    CS, SN = np.cos(ang), np.sin(ang)
    REF = np.radians(np.concatenate([np.arange(-2.5, 2.6, 0.5), np.arange(-0.4, 0.5, 0.1)]))
    lvn = lv.copy()
    src = np.arange(len(V))
    ncut = 0
    for turn in range(passes):
        # bağlı bileşenler: aynı yönde, ortak köşeli yüzler
        _, kk = np.unique(lvn * len(PN) + grp[lf], return_inverse=True)
        lab = np.arange(nf)
        while True:
            m = np.full(kk.max() + 1, nf)
            np.minimum.at(m, kk, lab[lf])
            l2 = np.full(nf, nf)
            np.minimum.at(l2, lf, m[kk])
            l2 = np.minimum(l2, lab)
            l2 = np.minimum(l2, l2[l2])
            if (l2 == lab).all():
                break
            lab = l2
        o = np.argsort(lab, kind='stable')
        us, u0 = np.unique(lab[o], return_index=True)
        u1 = np.append(u0[1:], nf)
        vo = np.argsort(lvn, kind='stable')
        vs = np.searchsorted(lvn[vo], np.arange(lvn.max() + 2))
        cuts = []
        KES.clear()
        cost = real = 0.0
        for a, b in zip(u0, u1):
            fs = o[a:b]
            k = dens * W[fs[0]]
            pn = PN[grp[fs[0]]]
            t = np.cross(pn, (0, 1, 0) if abs(pn[1]) < 0.8 else (1, 0, 0))
            t /= np.linalg.norm(t)
            q = np.cross(pn, t)
            B = np.stack([t, q], 1) * k
            ar = AR[fs].sum() * k * k
            real += ar

            def rect2(fs):
                ls = np.concatenate([np.arange(st[f], st[f + 1]) for f in fs])
                P = V[src[lvn[ls]]] @ B
                X = P[:, :1] * CS + P[:, 1:] * SN
                Y_ = -P[:, :1] * SN + P[:, 1:] * CS
                dx, dy = np.ptp(X, 0), np.ptp(Y_, 0)
                cst = (dx + marg) * (dy + marg)
                j = int(np.argmin(cst))
                an = ang[j] + REF
                cr, sr = np.cos(an), np.sin(an)
                X = P[:, :1] * cr + P[:, 1:] * sr
                Y_ = -P[:, :1] * sr + P[:, 1:] * cr
                dx, dy = np.ptp(X, 0), np.ptp(Y_, 0)
                cst = (dx + marg) * (dy + marg)
                j = int(np.argmin(cst))
                return cst[j], an[j], dx[j], dy[j], ls

            def parts_of(fs, L):
                """Etiketlenmiş yüzlerin bağlı parçaları (ortak köşe)."""
                own = {}
                par = list(range(len(fs)))

                def root(i):
                    while par[i] != i:
                        par[i] = par[par[i]]
                        i = par[i]
                    return i
                for i, f in enumerate(fs):
                    for v in lvn[st[f]:st[f + 1]].tolist():
                        q_ = (v, int(L[i]))
                        if q_ in own:
                            par[root(i)] = root(own[q_])
                        else:
                            own[q_] = i
                R_ = np.array([root(i) for i in range(len(fs))])
                return [fs[R_ == r] for r in np.unique(R_)]

            todo = [(fs, 0)]
            while todo:
                fs, depth = todo.pop()
                c0, a0, dx, dy, ls = rect2(fs)
                ar = AR[fs].sum() * k * k
                if c0 - ar < 260 or len(fs) < 2 or depth > 7 or max(dx, dy) < 24:
                    KES.append((fs, c0, ar))
                    cost += c0
                    continue
                cand = []

                def dene(lb, comps):
                    L = lb(C[fs])
                    ps = parts_of(fs, L) if comps else [fs[L == q_] for q_ in np.unique(L)]
                    if len(ps) < 2:
                        return
                    cc = sum(rect2(x)[0] for x in ps)
                    if cc < 0.90 * c0 and c0 - cc > 110:
                        cand.append((cc, len(cand), lb, ps))

                small = len(fs) <= 70
                for (ax, ln) in (((math.cos(a0), math.sin(a0)), dx), ((-math.sin(a0), math.cos(a0)), dy)):
                    d3 = (B[:, 0] * ax[0] + B[:, 1] * ax[1]) / k
                    up = np.unique(np.round(C[fs] @ d3, 5))
                    if len(up) < 2:
                        continue
                    mid = (up[1:] + up[:-1]) / 2
                    mid = mid[up[1:] - up[:-1] > 1e-4]
                    if len(mid) > 11:
                        w_ = np.linspace(up[0], up[-1], 13)[1:-1]
                        mid = np.unique(mid[np.abs(mid[:, None] - w_).argmin(0)])
                    for i, t0 in enumerate(mid):
                        dene(lambda P, d=d3, t0=t0: (P @ d > t0).astype(int), small)
                        if small and c0 - ar > 900:
                            for t1 in mid[i + 1:]:
                                dene(lambda P, d=d3, t0=t0, t1=t1: (P @ d > t0).astype(int) + (P @ d > t1).astype(int), True)
                # halka: ortası boşsa dilimlere
                if len(fs) >= 14:
                    ls_ = np.concatenate([np.arange(st[f], st[f + 1]) for f in fs])
                    Q = V[src[lvn[ls_]]]
                    m0 = (Q.min(0) + Q.max(0)) / 2
                    r_ = np.linalg.norm((C[fs] - m0) @ B / k, axis=1)
                    if r_.min() > 0.3 * r_.max():
                        for n_ in (4, 6, 8, 10, 12):
                            dene(lambda P, n_=n_, m0=m0: np.floor((np.arctan2((P - m0) @ B[:, 1], (P - m0) @ B[:, 0]) / (2 * math.pi) + 1.0001) * n_).astype(int) % n_, False)
                cand.sort(key=lambda t_: t_[:2])
                done = False
                for (cc, _, lb, ps) in cand[:12]:
                    L = lb(C[fs])
                    vl = {}
                    for i, f in enumerate(fs):
                        for v in lvn[st[f]:st[f + 1]].tolist():
                            vl.setdefault(v, set()).add(int(L[i]))
                    cv = np.array([v for v, q_ in vl.items() if len(q_) > 1], np.int64)
                    bad = False
                    if len(cv):
                        # kesikte buluşan yüz çiftlerinin kırıklığı ve kesiğin boyu
                        cvs = set(cv.tolist())
                        adj = np.unique(np.concatenate([lf[vo[vs[v]:vs[v + 1]]] for v in cv]))
                        LA = lb(C[adj])
                        ed = {}
                        for i, f in enumerate(adj):
                            q_ = lvn[st[f]:st[f + 1]].tolist()
                            for j in range(len(q_)):
                                e = (q_[j], q_[(j + 1) % len(q_)])
                                if e[0] in cvs and e[1] in cvs:
                                    ed.setdefault((min(e), max(e)), []).append(i)
                        ce = [(e, ff) for e, ff in ed.items() if len(ff) == 2 and LA[ff[0]] != LA[ff[1]]]
                        wd = sum(float(np.linalg.norm(V[src[e[0]]] - V[src[e[1]]])) for e, _f in ce) / max(1, len(ps) if len(np.unique(L)) > 2 else 1)
                        am = 25.0 if wd < 0.045 else 9.0 if wd < 0.10 else 4.0 if wd < 0.17 else 2.2
                        if cls[fs[0]] == RUBBER:
                            am = min(am, 3.0)       # lastiğin parlak yanında kesik görünüyor
                        for e, ff in ce:
                            an = math.degrees(math.acos(max(-1.0, min(1.0, float(N[adj[ff[0]]] @ N[adj[ff[1]]])))))
                            if am < an < 38.5:
                                bad = True
                                break
                    if bad:
                        continue
                    if len(cv):
                        cuts.append((cv, lb))
                    todo += [(x, depth + 1) for x in ps]
                    done = True
                    break
                if not done:
                    KES.append((fs, c0, ar))
                    cost += c0
        # kesikleri uygula: köşenin ilk etiketi eskisinde kalır, öbür etiketler ikiz köşe alır
        for (cv, lb) in cuts:
            for v in cv:
                ls = vo[vs[v]:vs[v + 1]]
                L = lb(C[lf[ls]])
                for w_ in np.unique(lvn[ls]):
                    m = lvn[ls] == w_
                    for q_ in np.unique(L[m])[1:]:
                        lvn[ls[m & (L == q_)]] = len(src)
                        src = np.append(src, src[w_])
        ncut += len(cuts)
        print(f'KES tur {turn} ada {len(us)} maliyet {cost / 1e3:.0f}k gercek {real / 1e3:.0f}k kesik {len(cuts)} kose +{len(src) - len(V)}', flush=True)
        if len(cuts) < 12:
            break
    g.V = [g.V[i] for i in src.tolist()]
    ll = lvn.tolist()
    g.F = [tuple(ll[st[i]:st[i + 1]]) for i in range(nf)]
