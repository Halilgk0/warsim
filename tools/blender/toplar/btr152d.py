# BTR-152D (1955, deneme): BTR-152 zırhlı taşıyıcısı üstünde ZTPU-4 dörtlü uçaksavar kulesi, dört 14,5 mm KPV.
# Kaynaklar: "Бронетанковая техника. Фотоальбом, часть 2" (ЗПТУ-4 на БТР-152: 1955'te geliştirildi, deneme aracı yapıldı,
# kabul edilmedi; 5 kişi, 8,6 t, 6830 × 2320 × 2710 mm, 2000 fişek, −5…+89°, yere optik, havaya kolimatör nişangâh;
# fotoğraf 47–50); ru.wiki БТР-152 (1955'te birkaç deneme BTR-152A'sı ZPTU-4 ile); Kubinka'daki araç (paris33 2006 önden,
# Commons Kubinka fotoğrafları: kaide). Gövde ve yürüyen takım ortak modülde (_btr152.py): erken BTR-152 gövdesi (Kubinka
# aracında lastik basıncı boruları ve vinç yok), farlarda tel kafes, ön cam kapakları kapalı (fotoğraflar).
# Kaide (fotoğraflardan; ölçüler tahmin): ön beşikte iç çift (beşik, pitch), arkada daha yüksekte dış çift (iki ayrı beşik,
# aynı eksende; lp0). Arka beşikler ön beşiğe iki yanda birer bağlantı çubuğuyla bağlı (paralelkenar: iki beşik hep aynı açıda;
# Kubinka fotoğrafında yükseltilmiş namlularla yataya yakın iki çubuk); dış çift ön levhaların U oyuklarından ateş eder.
# Nişancı iki arka yanağın arasında, döner tablanın altında asılı oturakta. Ölçüler, kararlar ve tahminler:
# cikti/btr152d/plan.md, veri/btr152d.md.
import os
import sys
import math
import numpy as np
import bmesh
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _btr152 as H

BOYA = 0x4E5B33        # 4BO koruyucu yeşil (btr152a ile aynı; veri/btr152d.md 4. bölüm)
PRIMER = 0x6A3A2A      # demir oksitli kırmızı-kahve astar
DUST = H.DUST_C
MUD = H.MUD_C
RUST = 0x6B3B1F
WEAR = 1.0
BEVEL = 0.008
SOOT = 0.42
LOD_TRIS = (27000, 4800)

GX1, GX2 = 0.08, 0.32          # iç çift (ön beşik) ve dış çift (arka beşikler) KPV eksenleri |x|
BY = 0.10                      # namlu ekseni muylunun 0,10 m üstünde
ZMZ = 1.92                     # namlu ağzı (muyluya göre; KPV gövdesinin arkası −0,08)
T1 = (0.0, 2.27, 0.35)         # ön beşik muylusu (pitch)
T2 = (0.0, 2.44, -0.60)        # arka beşiklerin muylusu (lp0: ön beşikle aynı açıyla kendi ekseninde döner)
PITCH = T1
TIP = (GX1, BY, ZMZ)
_DY, _DZ = T2[1] - T1[1], T2[2] - T1[2]
# Namlu ağızları beşik eksenine göre, dinlenmede. muzzle2 ve muzzle3 arka beşiklerde (lp0, eksen T2): oyunda lp0 düğümüne
# bağlanmalı (beşiğe bağlı kalırsa yükselişte 2·0,96·sin(θ/2) kayar; 89°'de ~1,3 m)
TIPS = [(GX1, BY, ZMZ), (-GX1, BY, ZMZ), (GX2, _DY + BY, _DZ + ZMZ), (-GX2, _DY + BY, _DZ + ZMZ)]
ELEV = (-5.0, 89.0)            # Fotoal'bom: −5…+89°
RECOIL = (0.03, 0.03)          # KPV kısa geri tepme (tahmin; yalnız iç çift, dış çift lp0'da sabit)

SPEC = H.Spec(cage=True, flaps='down')

YP0, YP1 = 2.045, 2.085        # döner tabla: altı (gövde üst kenarı 2,022) ve üstü
GUN = 0x2F3234                 # KPV: karartılmış çelik
PAD = 0x3A3628                 # oturak ve arkalık
PS = (0.0, 2.56, -0.375)       # kolimatör nişangâhın mili (nişancının önünde, beşikle aynı açıyla döner)
XR = 0.228                     # bağlantı çubukları |x| (ön krankın ve arka beşik levhasının arasında)
RC = 0.07                      # krank yarıçapı


def _crank(theta_deg, L=RC):
    """Krank (iki beşikte aynı yönde, dinlenmede): θ yükselişinde çubuğa dik. θ = 36,5°: oyundaki bağlantı (LinkNode, çubuk
    B ucuyla gider, A'ya bakar) ile gerçek paralelkenar arasındaki fark −5…+89° aralığında en çok 1,3 cm; çubuğun ekseni arka
    muyluya en çok 5,5 cm yaklaşır (_is/bag.py)."""
    u = Vector((0.0, T2[1] - T1[1], T2[2] - T1[2])).normalized()
    w = Vector((0.0, -u.z, u.y))
    if w.y < 0:
        w = -w
    a = math.radians(theta_deg)
    dy, dz = L * w.y, L * w.z
    return (0.0, dy * math.cos(a) - dz * math.sin(a), dy * math.sin(a) + dz * math.cos(a))


CR = _crank(36.5)
C1 = Vector((XR, T1[1] + CR[1], T1[2] + CR[2]))     # ön krank pimi (beşikte)
C2 = Vector((XR, T2[1] + CR[1], T2[2] + CR[2]))     # arka krank pimi (lp0)
LR = (C2 - C1).length
UR = (C2 - C1) / LR
AR = C1 + UR * (LR + 0.15)                          # bağlantının A ucu: arka yanakta, çubuk doğrultusunda 15 cm geride


# ================================================================ yardımcılar
def hull2(pts):
    """2B dışbükey zarf (saat yönünün tersi)."""
    P = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def stadium(p0, r0, p1, r1, n=8):
    """İki daireyi saran levha (krank kolu): (z, y) noktaları."""
    pts = []
    for (c, r) in ((p0, r0), (p1, r1)):
        for k in range(2 * n):
            a = math.pi * k / n
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return hull2(pts)


def slab(g, outline, z0, z1, col=None, cls=PAINT, lvl=0):
    """İnce dik levha (x, y) çizgisi z0..z1: ön yüz, arka yüz ve kenar şeridi üç ayrı ada (kapalı ince levha seyreltmede
    çöküp tek yüzü kalıyordu: aa76 dersi)."""
    for zz, n in ((z1, (0, 0, 1)), (z0, (0, 0, -1))):
        bm = bmesh.new()
        vm = {}
        H.holed(bm, vm, [(x, y, zz) for (x, y) in outline], [], n)
        g.put(bm, col, cls, lvl=lvl)
    polys = []
    m = len(outline)
    for i in range(m):
        a, b = outline[i], outline[(i + 1) % m]
        ex, ey = b[0] - a[0], b[1] - a[1]
        polys.append(([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], (ey, -ex, 0.0)))
    H.skin(g, polys, col, cls, lvl=lvl)


def mirror_outline(pts):
    return [(-p[0], p[1]) for p in pts][::-1]


def bead(g, p0, p1, normal, r=0.008, lvl=1):
    """Sacın kabartma şeridi (mermi kutusu yanları): yamuk kesit, uçlarında incelip sacda biter, duvara bakan yüzü yok. Altı
    kenarlı borunun yerine (her boru altı ince UV şeridi ve payını harcıyordu); yüzler dış doğrultunun 43° içinde."""
    p0, p1, n = Vector(p0), Vector(p1), Vector(normal).normalized()
    d = p1 - p0
    L = d.length
    t = d / L
    k = min(0.03, L * 0.2)
    pts = [tuple(p - n * 0.0005) for p in (p0, p0 + t * k, p1 - t * k, p1)]
    prof = [(-r, 0.0), (r, 0.0), (0.4 * r, 0.65 * r), (-0.4 * r, 0.65 * r)]
    sweep(H.Drop(g, tuple(-n)), pts, prof, None, PAINT, caps=False, lvl=lvl, up=tuple(n), scale=[0.05, 1.0, 1.0, 0.05])


# ================================================================ sabit kaide (gövdeye bağlı)
def pedestal(g):
    """btr152a ile aynı kaide (aynı gövdeye aynı yerde); bölme tabanında 8 yedek mermi kutusu (8 × 150 + kulede 4 × 150 =
    1.800; Fotoal'bom 2.000 fişek diyor, kalanı yerleştirilmedi)."""
    y0 = H.FL
    lathe(g, (0, 0, 0), 'y', [(0.0, y0), (0.27, y0), (0.27, y0 + 0.025), (0.0, y0 + 0.025)], None, PAINT, n=32, closed=True, lvl=0)
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        H.nut(g, (0.245 * math.cos(a), y0 + 0.025, 0.245 * math.sin(a)), (0, 1, 0), 0.024)
    lathe(g, (0, 0, 0), 'y', [(0.17, y0 + 0.025), (0.17, y0 + 0.055), (0.145, y0 + 0.10), (0.13, 1.47), (0.15, 1.52), (0.15, 1.555)],
          None, PAINT, n=24, lvl=0)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        with g.at(Ry(a)):
            prism(g, [(0.135, y0 + 0.025), (0.262, y0 + 0.025), (0.262, y0 + 0.05), (0.14, 1.26)], -0.007, 0.007, 'xy', None, PAINT, lvl=1)
    # flanşın 16 somunu yok: dişli çemberin (iç yarıçap 0,255, y 1,572–1,600) içinde kalıyorlardı (görünmez, UV adası harcıyordu)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.555), (0.30, 1.555), (0.30, 1.572), (0.0, 1.572)], None, PAINT, n=40, closed=True, lvl=0)
    gear_ring(g, (0, 1.586, 0), 'y', 0.31, 0.028, 90, 0.012, inner=0.255, lvl=0)
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.572), (0.225, 1.572), (0.225, 1.600), (0.0, 1.600)], STEEL_C, STEEL, n=32, closed=True, lvl=1)
    g.oil.append(((0.0, 1.59, 0.0), 0.34))
    for z in (-1.05, -1.50, -1.95, -2.40):
        for s in (1, -1):
            ammo_box(g, (s * 0.32, H.FL + 0.16, z), (0.26, 0.32, 0.40), s)


def ammo_box(g, c, sz, s):
    """Yedek mermi kutusu (btr152a ile aynı): gövde ve kapak tek kapalı gövde; arka kenarda menteşe, önde iki mandal, kapakta
    tutamak, yanlarda iki kabartma."""
    x, y, z = c
    w, h, d = sz
    yt = y + h / 2
    H.lid_box(g, [(z - d / 2, y - h / 2), (z + d / 2, y - h / 2), (z + d / 2, yt), (z - d / 2, yt)], x - w / 2, x + w / 2,
              [(x - w / 2 + 0.006, x + w / 2 - 0.006, z - d / 2 + 0.006, z + d / 2 - 0.006, yt + 0.008)], lvl=0, bev=0.003)
    cylp(g, (x - s * w / 2, yt - 0.004, z - d / 2 + 0.02), (x - s * w / 2, yt - 0.004, z + d / 2 - 0.02), 0.008, None, PAINT, n=8, lvl=1)
    for zz in (z - d * 0.3, z + d * 0.3):
        box(H.Drop(g, (-s, 0, 0)), (x + s * (w / 2 + 0.006), yt - 0.03, zz), (0.012, 0.05, 0.035), None, PAINT, bev=0.002, lvl=1)
        cyl(g, (x + s * (w / 2 + 0.012), yt - 0.045, zz), 0.008, 0.02, 'z', STEEL_C, STEEL, n=8, lvl=2)
    H.ubar(g, (x, yt + 0.008, z - 0.07), (x, yt + 0.008, z + 0.07), (0, 1, 0), 0.03, r=0.007, pat=H.P_WORN)
    for yy in (y - h * 0.22, y + h * 0.12):
        bead(g, (x + s * w / 2, yy, z - d / 2 + 0.03), (x + s * w / 2, yy, z + d / 2 - 0.03), (s, 0, 0), 0.008)


# ================================================================ dönen kısım
def turntable(g):
    """Döner yatak ve sütun (btr152a gibi), uzun döner tabla (önde iç çift ve kutuları, arkada dış çift, nişancı ve dış
    kutular); nişancının gövdesi tabladaki delikten geçer."""
    lathe(g, (0, 0, 0), 'y', [(0.0, 1.600), (0.228, 1.600), (0.228, 1.640), (0.0, 1.640)], None, PAINT, n=36, closed=True, lvl=0)
    for k in range(16):
        a = 2 * math.pi * k / 16
        cx, cz = 0.205 * math.cos(a), 0.205 * math.sin(a)
        if abs(cx) < 0.17 and abs(cz) < 0.16:
            continue                         # sütun kutusunun içinde kalan dört somun yok
        H.nut(g, (cx, 1.640, cz), (0, 1, 0), 0.017, washer=False)
    box(g, (0, (1.640 + YP0) / 2, 0), (0.36, YP0 - 1.640, 0.34), None, PAINT, bev=0.02, lvl=0)
    box(H.Drop(g, (0, 0, 1)), (0, 1.85, -0.173), (0.20, 0.22, 0.008), None, PAINT, bev=0.003, lvl=1)
    for xx in (-0.085, 0.085):
        for yy in (1.755, 1.945):
            H.nut(g, (xx, yy, -0.177), (0, 0, -1), 0.016, washer=False)
    tag(g, (0.0, 1.70, -0.171), (0, 0, -1), (0, 1, 0), 0.07, 0.04)
    for s in (1, -1):
        H.ubar(g, (s * 0.181, 1.80, -0.06), (s * 0.181, 1.80, 0.06), (s, 0, 0), 0.03, r=0.008)
    out = [(-0.62, -1.10), (0.62, -1.10), (0.70, -1.02), (0.70, 0.64), (0.62, 0.72), (-0.62, 0.72), (-0.70, 0.64), (-0.70, -1.02)]
    plate(g, out, [rrect(-0.185, -0.82, 0.185, -0.40, 0.03, n=2)], YP0, YP1, 'xz', None, PAINT, bev=0.004, lvl=0)
    for (xx, zz) in ((0.62, -0.95), (0.62, -0.30), (0.40, -0.30), (0.63, 0.30), (0.63, 0.58), (0.30, -0.95)):
        for s in (1, -1):
            H.nut(g, (s * xx, YP1, zz), (0, 1, 0), 0.016, washer=False)
    # deliğin kenarında kaynaklı lama (nişancının tutunduğu yer, aşınmış)
    for zz in (-0.83, -0.39):
        box(H.Drop(g, (0, -1, 0)), (0, YP1 + 0.006, zz), (0.40, 0.012, 0.02), None, PAINT, bev=0.002, lvl=1, pat=H.P_WORN)


def front_cheeks(g):
    """Ön beşiğin muylu yanakları, yatakları ve kapakları (muylu borusu kapaktan geçip dıştaki krank koluna girer; cıvatalar
    borunun dışında)."""
    for s in (1, -1):
        a0, a1 = (0.165, 0.181) if s > 0 else (-0.181, -0.165)
        prism(g, [(0.15, YP1), (0.55, YP1), (0.42, 2.335), (0.28, 2.335)], a0, a1, 'zy', None, PAINT, bev=0.004, lvl=0)
        cyl(g, (s * 0.173, T1[1], T1[2]), 0.056, 0.028, 'x', None, PAINT, n=20, lvl=0, bev=0.004)
        cyl(g, (s * 0.193, T1[1], T1[2]), 0.050, 0.014, 'x', None, PAINT, n=18, lvl=0, bev=0.003)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            H.nut(g, (s * 0.200, T1[1] + 0.042 * math.sin(a), T1[2] + 0.042 * math.cos(a)), (s, 0, 0), 0.010, washer=False)
        grease(g, (s * 0.187, T1[1] + 0.054, T1[2] - 0.03), (s, 0.6, 0))
        for zz in (0.16, 0.54):
            H.weld(g, [(s * 0.163, YP1 + 0.002, zz), (s * 0.163, YP1 + 0.002, 0.35)], r=0.004)


def rear_cheeks(g):
    """Arka beşiklerin yanakları (nişancının iki yanında): dış yüzde kısa muylunun yatak bileziği ve bağlantının A ucu."""
    prof = [(-0.84, YP1), (-0.44, YP1), (-0.47, 2.40), (-0.55, 2.50), (-0.66, 2.545), (-0.76, 2.545), (-0.82, 2.49)]
    for s in (1, -1):
        a0, a1 = (0.194, 0.208) if s > 0 else (-0.208, -0.194)
        prism(g, prof, a0, a1, 'zy', None, PAINT, bev=0.004, lvl=0)
        cyl(g, (s * 0.2105, T2[1], T2[2]), 0.040, 0.005, 'x', None, PAINT, n=16, lvl=0)
        grease(g, (s * 0.209, T2[1] - 0.052, T2[2] + 0.02), (s, -0.5, 0))
        for zz in (-0.83, -0.45):
            H.weld(g, [(s * 0.192, YP1 + 0.002, zz), (s * 0.192, YP1 + 0.002, -0.64)], r=0.004)
        # iç yüzde nişancının sırtını tutan kayış halkaları
        for yy in (2.20, 2.38):
            box(H.Drop(g, (s, 0, 0)), (s * 0.190, yy, -0.70), (0.008, 0.03, 0.05), None, PAINT, lvl=2)


def front_plates(g):
    """Ön levhalar (fotoğraflarda kalın sac, kalkan): iç kenarı kısa boynuz, ortada dış namlunun U oyuğu, dış yarısı tam boy;
    arkada köşebent ve bir köşe takviyesi."""
    out = [(0.18, YP1), (0.64, YP1), (0.64, 2.60), (0.39, 2.60), (0.39, 2.45)]
    for k in range(1, 8):
        a = -math.pi * k / 8
        out.append((GX2 + 0.07 * math.cos(a), 2.45 + 0.07 * math.sin(a)))
    out += [(0.25, 2.45), (0.25, 2.49), (0.18, 2.49)]
    zf0, zf1 = 0.672, 0.684
    for s in (1, -1):
        slab(g, out if s > 0 else mirror_outline(out), zf0, zf1, lvl=0)
        a0, a1 = (0.20, 0.62) if s > 0 else (-0.62, -0.20)
        box(H.Drop(g, (0, 0, 1), (0, -1, 0)), ((a0 + a1) / 2, YP1 + 0.02, zf0 - 0.02), (0.42, 0.04, 0.04), None, PAINT, lvl=1)
        for xx in (0.25, 0.41, 0.57):
            H.nut(g, (s * xx, YP1 + 0.025, zf1), (0, 0, 1), 0.016, washer=False)
        g1, g2 = (0.600, 0.612) if s > 0 else (-0.612, -0.600)
        prism(H.Drop(g, (0, 0, 1)), [(0.48, YP1), (zf0, YP1), (zf0, 2.36)], g1, g2, 'zy', None, PAINT, lvl=1)
        H.weld(g, [(s * 0.19, YP1 + 0.003, zf1 + 0.003), (s * 0.63, YP1 + 0.003, zf1 + 0.003)], r=0.005)
        H.rust_at((s * 0.32, 2.385, zf1 + 0.002), 0.010, 0.16)


def inner_boxes(g):
    """İç çiftin mermi kutuları (150'şer fişek; ön levhaların arkasında, iki yanda): kapak dış kenardan menteşeli, iç yüzde
    iki mandal ve besleme ağzı kapağı, dış yüzde tutamak ve iki kabartma."""
    prof = [(0.06, YP1), (0.66, YP1), (0.66, 2.33), (0.06, 2.33)]
    yt = 2.33
    for s in (1, -1):
        a0, a1 = (0.28, 0.56) if s > 0 else (-0.56, -0.28)
        H.lid_box(g, prof, a0, a1, [(a0 + 0.005, a1 - 0.005, 0.066, 0.654, yt + 0.008),
                                    (a0 + 0.02, a1 - 0.02, 0.09, 0.63, yt + 0.012)], lvl=0, bev=0.003)
        xi, xo = s * 0.28, s * 0.56
        for zz in (0.16, 0.36, 0.56):
            hinge(g, (xo + s * 0.004, yt + 0.004, zz), 'z', 0.010, 0.07, knuckles=3, lvl=1)
        for zz in (0.18, 0.44):
            box(H.Drop(g, (s, 0, 0)), (xi - s * 0.006, yt - 0.035, zz), (0.012, 0.06, 0.04), None, PAINT, bev=0.002, lvl=1)
            lever(g, (xi - s * 0.014, yt - 0.05, zz), (xi - s * 0.014, yt + 0.008, zz), 0.006, knob=None, col=STEEL_C, cls=STEEL, lvl=2)
            H.rust_at((xi - s * 0.012, yt - 0.07, zz), 0.008, 0.12)
        H.ubar(g, (xo, 2.25, 0.26), (xo, 2.25, 0.46), (s, 0, 0), 0.04, r=0.008, pat=H.P_WORN)
        for yy in (2.15, 2.25):
            bead(g, (xo, yy, 0.10), (xo, yy, 0.62), (s, 0, 0), 0.009)
        box(H.Drop(g, (s, 0, 0)), (xi - s * 0.008, yt - 0.04, 0.58), (0.016, 0.06, 0.12), None, PAINT, bev=0.004, lvl=1)
        for zz in (0.535, 0.625):
            H.nut(g, (xi - s * 0.016, yt - 0.04, zz), (-s, 0, 0), 0.012, washer=False)


def outer_boxes(g):
    """Dış çiftin mermi kutuları (Kubinka fotoğraflarında arkada, dışta, kutunun ön yarısının altında yassı bir dikmede, arka
    alt köşe pahlı, dikmenin arkasından kutunun altına çapraz lama): kapak dış kenardan menteşeli, iç yüzde mandallar ve öne
    yakın besleme ağzı."""
    # İç yüz |x| 0,43: arka beşiğin dış levhası ve somunları (|x| ≤ 0,398) yükselişte besleme kapağına ve mandallara değmesin
    # (_is/carp.py; 0,41'de değiyordu)
    yb, yt = 2.37, 2.60
    prof = [(-0.35, yb), (-0.35, yt), (-1.05, yt), (-1.05, 2.49), (-0.94, yb)]
    for s in (1, -1):
        a0, a1 = (0.43, 0.69) if s > 0 else (-0.69, -0.43)
        H.lid_box(g, prof, a0, a1, [(a0 + 0.005, a1 - 0.005, -1.045, -0.355, yt + 0.008),
                                    (a0 + 0.02, a1 - 0.02, -1.02, -0.38, yt + 0.012)], lvl=0, bev=0.003)
        xi, xo = s * 0.43, s * 0.69
        # dikme (yassı levha), ayak levhası ve dört cıvata, arkasında çapraz lama
        p0, p1 = (0.535, 0.585) if s > 0 else (-0.585, -0.535)
        boxr(H.Drop(g, (0, 1, 0), (0, -1, 0)), p0, p1, YP1 + 0.012, yb, -0.66, -0.40, None, PAINT, bev=0.004, lvl=0)
        f0, f1 = (0.51, 0.61) if s > 0 else (-0.61, -0.51)
        boxr(H.Drop(g, (0, -1, 0)), f0, f1, YP1, YP1 + 0.012, -0.69, -0.37, None, PAINT, bev=0.002, lvl=1)
        for xx in (0.523, 0.597):
            for zz in (-0.675, -0.385):
                H.nut(g, (s * xx, YP1 + 0.012, zz), (0, 1, 0), 0.014, washer=False)
        b0, b1 = (0.554, 0.566) if s > 0 else (-0.566, -0.554)
        prism(H.Drop(g, (0, 1, 0), (0, 0, 1)), [(-0.96, yb), (-0.90, yb), (-0.66, 2.16), (-0.66, 2.10)], b0, b1, 'zy', None, PAINT, lvl=1)
        for zz in (-0.92, -0.70, -0.48):
            hinge(g, (xo + s * 0.004, yt + 0.004, zz), 'z', 0.010, 0.07, knuckles=3, lvl=1)
        for zz in (-0.88, -0.56):
            box(H.Drop(g, (s, 0, 0)), (xi - s * 0.006, yt - 0.035, zz), (0.012, 0.06, 0.04), None, PAINT, bev=0.002, lvl=1)
            lever(g, (xi - s * 0.014, yt - 0.05, zz), (xi - s * 0.014, yt + 0.008, zz), 0.006, knob=None, col=STEEL_C, cls=STEEL, lvl=2)
            H.rust_at((xi - s * 0.012, yt - 0.07, zz), 0.008, 0.12)
        H.ubar(g, (xo, 2.49, -0.80), (xo, 2.49, -0.60), (s, 0, 0), 0.04, r=0.008, pat=H.P_WORN)
        for yy in (2.44, 2.53):
            bead(g, (xo, yy, -0.99), (xo, yy, -0.40), (s, 0, 0), 0.009)
        box(H.Drop(g, (s, 0, 0)), (xi - s * 0.008, 2.53, -0.42), (0.016, 0.07, 0.11), None, PAINT, bev=0.004, lvl=1)
        for zz in (-0.465, -0.375):
            H.nut(g, (xi - s * 0.016, 2.53, zz), (-s, 0, 0), 0.012, washer=False)


def drives(g):
    """Nişancının iki el çarkı: solda dönüş (açılı kutu, dik mil, sabit dişli çembere pinyon), sağda yükseliş (uzun mil,
    açılı kutu, ön beşiğin dişli yayına pinyon; pinyon muylunun 15 cm aşağı-gerisinde, 89°'de KPV'lerin arka uçları üstünden
    geçer). Ayak dayanağı, tetik pedalı ve teli (btr152a ile aynı yerde)."""
    a = math.radians(-65)
    py, pz = T1[1] + 0.15 * math.sin(a), T1[2] - 0.15 * math.cos(a)
    gear_ring(g, (0.0, py, pz), 'x', 0.024, 0.045, 11, 0.007, inner=0.006, lvl=1)
    for xx in (-0.032, 0.032):
        boxr(g, xx - 0.006, xx + 0.006, YP1, py + 0.015, pz - 0.035, pz + 0.035, None, PAINT, bev=0.002, lvl=1)
        cyl(g, (xx, py, pz), 0.016, 0.014, 'x', None, PAINT, n=12, lvl=1)
    cylp(g, (0.04, py, pz), (-0.118, py, pz), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (-0.14, py, pz - 0.005), (0.045, 0.05, 0.06), None, PAINT, bev=0.006, lvl=0)
    boxr(g, -0.146, -0.134, YP1, py - 0.025, pz - 0.025, pz + 0.015, None, PAINT, lvl=1)
    cylp(g, (-0.14, py + 0.005, pz - 0.035), (-0.205, 2.22, -0.33), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (-0.17, 2.18, -0.02), (0.026, 0.026, 0.03), STEEL_C, STEEL, lvl=2)
    boxr(g, -0.182, -0.168, YP1, 2.17, -0.035, -0.005, None, PAINT, lvl=1)
    handwheel(g, (-0.205, 2.22, -0.36), (0, 0, -1), 0.095, spokes=3, lvl=0)
    # dönüş
    handwheel(g, (0.205, 2.22, -0.36), (0, 0, -1), 0.095, spokes=3, lvl=0)
    cylp(g, (0.205, 2.22, -0.34), (0.205, 2.22, -0.32), 0.010, STEEL_C, STEEL, n=8, lvl=1)
    box(g, (0.205, 2.21, -0.29), (0.05, 0.06, 0.06), None, PAINT, bev=0.008, lvl=0)
    cylp(g, (0.205, 2.18, -0.28), (0.205, 1.64, -0.28), 0.012, STEEL_C, STEEL, n=8, lvl=0)
    cyl(g, (0.205, YP1 + 0.008, -0.28), 0.024, 0.016, 'y', None, PAINT, n=12, lvl=1)
    cyl(g, (0.205, YP0 - 0.008, -0.28), 0.024, 0.016, 'y', None, PAINT, n=12, lvl=1)
    box(g, (0.205, 1.62, -0.28), (0.07, 0.045, 0.07), None, PAINT, bev=0.008, lvl=0)
    gear_ring(g, (0.205, 1.586, -0.28), 'y', 0.038, 0.026, 13, 0.008, inner=0.012, lvl=1)
    box(g, (0.19, 1.62, -0.215), (0.03, 0.03, 0.10), None, PAINT, lvl=1)
    # ayak dayanağı, pedal, tel (tel tabladaki delikten çıkıp tablanın üstünden sol ön yanağın iç yüzüne)
    for s in (1, -1):
        tube(g, [(s * 0.20, 1.728, -0.48), (s * 0.155, 1.60, -0.32), (s * 0.15, 1.50, -0.30), (s * 0.15, 1.36, -0.27)], 0.011, None, PAINT, n=8,
             lvl=1)
    cylp(g, (-0.15, 1.36, -0.27), (0.15, 1.36, -0.27), 0.014, None, PAINT, n=8, lvl=1, pat=H.P_WORN)
    lever(g, (0.06, 1.37, -0.26), (0.06, 1.385, -0.225), 0.008, knob=None, col=None, cls=PAINT, lvl=1)
    box(g, (0.06, 1.39, -0.205), (0.07, 0.010, 0.07), None, PAINT, bev=0.002, lvl=1, pat=P_TREAD, M=Rx(0.5))
    tube(g, [(0.06, 1.40, -0.20), (0.07, 1.46, -0.30), (0.07, 1.55, -0.345), (0.07, 1.62, -0.335), (0.06, 1.75, -0.36),
             (0.06, 1.98, -0.41), (0.06, YP1 + 0.008, -0.41), (0.07, YP1 + 0.008, -0.20), (0.09, YP1 + 0.008, 0.12),
             (0.15, 2.17, 0.22), (0.160, 2.20, 0.24)], 0.005, BLACK_C, BLACK, n=6, lvl=2)
    box(g, (0.162, 2.20, 0.245), (0.006, 0.03, 0.03), STEEL_C, STEEL, lvl=2)


def gunner_seat(g):
    """Nişancı oturağı (btr152a ile aynı yer ve biçim: tablanın altında, gövdenin içinde; nişancının gövdesi tabladaki
    delikten çıkar, başı iki arka yanağın arasında). Gövdenin üst kenarının altında her şey eksenden en çok ~0,79 m."""
    yS = 1.74
    for s in (1, -1):
        for zz in (-0.54, -0.72):
            tube(g, [(s * 0.30, YP0, zz), (s * 0.28, YP0 - 0.06, zz), (s * 0.20, yS - 0.01, zz)], 0.011, None, PAINT, n=8, lvl=0)
    seat(g, (0, yS, -0.61), yaw=0.0, w=0.36, d=0.30, back=0.0, cushion=True, lvl=0)
    for s in (1, -1):
        cylp(g, (s * 0.20, yS - 0.012, -0.47), (s * 0.20, yS - 0.012, -0.75), 0.010, None, PAINT, n=6, lvl=1)
        cylp(g, (s * 0.12, yS, -0.72), (s * 0.12, 2.12, -0.75), 0.012, None, PAINT, n=8, lvl=1)
    box(g, (0, 1.99, -0.745), (0.30, 0.24, 0.05), PAD, LEATHER, bev=0.018, lvl=0, M=Rx(0.08))


def sight(g):
    """Kolimatör nişangâh (Fotoal'bom: havaya kolimatör, yere optik nişangâh; biçimi belgelenmedi, btr152a'daki kutu biçimi):
    nişancının önünde, ortada bir direğin çatalında; beşikle aynı açıyla döner (lp1). Çatalın tabanı, göz kapağının 89°'de
    indiği yerin altında."""
    sp = g.parallel(PS)
    x, y, z = PS
    with g.part('yaw'):
        tube(g, [(0.0, YP1, -0.27), (0.0, 2.30, -0.29), (0.0, 2.42, -0.33)], 0.016, None, PAINT, n=10, lvl=0)
        box(g, (0.0, YP1 + 0.006, -0.27), (0.06, 0.012, 0.06), None, PAINT, lvl=1)
        box(g, (0.0, 2.427, -0.34), (0.11, 0.014, 0.05), None, PAINT, bev=0.003, lvl=0)
        for s in (1, -1):
            boxr(g, s * 0.042, s * 0.054, 2.42, 2.585, z - 0.03, z + 0.03, None, PAINT, bev=0.003, lvl=0)
            cyl(g, (s * 0.058, y, z), 0.016, 0.010, 'x', None, PAINT, n=12, lvl=1)
    with g.part(sp):
        box(g, (x, y, z), (0.07, 0.085, 0.17), None, PAINT, bev=0.008, lvl=0)
        cyl(g, (x, y, z), 0.010, 0.10, 'x', STEEL_C, STEEL, n=8, lvl=1)
        box(H.Drop(g, (0, 0, -1)), (x, y + 0.004, z + 0.0855), (0.05, 0.05, 0.003), GLASS_C, GLASS, lvl=0)
        lathe(g, (x, y + 0.01, z - 0.085), (0, 0, -1), [(0.016, 0.0), (0.02, 0.012), (0.024, 0.03), (0.02, 0.032), (0.012, 0.01), (0.0, 0.008)],
              RUBBER_C, RUBBER, n=12, lvl=1)
        with g.at(Tr(x, y + 0.0425, z + 0.02) @ Rx(-0.6)):
            box(g, (0, 0.03, 0), (0.06, 0.06, 0.003), 0x6A7A70, GLASS, lvl=1)
            box(g, (0, 0.0, 0.0), (0.066, 0.008, 0.01), None, PAINT, lvl=1)
        tag(g, (x - 0.0355, y, z), (-1, 0, 0), (0, 1, 0), 0.05, 0.03, lvl=2)


# ================================================================ beşikler, KPV'ler, bağlantılar
def kpv(g, x, s):
    """KPV gövdesi (muyluya göre; btr152a ile aynı): kutu gövde, üst besleme kapağı, arka tampon, yanlarda perçin, dış yanda
    besleme yuvası (kapalı) ve kurma kolu; önde delikli gömlek, burç, taşıma kulpu."""
    y0, y1, z0, z1 = 0.032, 0.168, -0.08, 0.56
    H.lid_box(g, [(z0, y0), (z1, y0), (z1, y1), (z0, y1)], x - 0.055, x + 0.055,
              [(x - 0.050, x + 0.050, 0.02, 0.42, y1 + 0.010)], GUN, STEEL, lvl=0, bev=0.004)
    cyl(g, (x, y1 + 0.005, 0.43), 0.007, 0.09, 'x', GUN, STEEL, n=8, lvl=1)
    box(g, (x, y1 + 0.006, 0.025), (0.05, 0.016, 0.02), GUN, STEEL, bev=0.003, lvl=1)
    cyl(g, (x, BY, z0 - 0.018), 0.032, 0.036, 'z', GUN, STEEL, n=14, lvl=0, bev=0.004)
    cyl(g, (x, BY, z0 - 0.04), 0.02, 0.012, 'z', GUN, STEEL, n=10, lvl=1)
    xo = x + s * 0.055
    boxr(H.Drop(g, (-s, 0, 0)), min(xo, xo + s * 0.006), max(xo, xo + s * 0.006), 0.06, 0.15, 0.12, 0.32, GUN, STEEL, bev=0.002, lvl=1)
    boxr(g, min(xo, xo + s * 0.008), max(xo, xo + s * 0.008), 0.095, 0.115, 0.16, 0.28, 0x1C1D1E, STEEL, lvl=2)
    lever(g, (xo + s * 0.008, 0.08, 0.42), (xo + s * 0.03, 0.06, 0.36), 0.006, knob=0.011, col=GUN, cls=STEEL, lvl=1, knob_col=GUN)
    for zz in (-0.04, 0.06, 0.36, 0.50):
        for yy in (0.05, 0.15):
            H.rv(g, (xo, yy, zz), (s, 0, 0), 0.006, GUN, STEEL, lvl=2)
            H.rv(g, (x - s * 0.055, yy, zz), (-s, 0, 0), 0.006, GUN, STEEL, lvl=2)
    cyl(g, (x, BY, 0.74), 0.042, 0.36, 'z', GUN, STEEL, n=18, pat=P_PERF, lvl=0)
    cyl(g, (x, BY, 0.57), 0.047, 0.03, 'z', GUN, STEEL, n=18, lvl=0, bev=0.003)
    cyl(g, (x, BY, 0.94), 0.034, 0.04, 'z', GUN, STEEL, n=16, lvl=0)
    H.ubar(g, (x, BY + 0.040, 0.62), (x, BY + 0.040, 0.80), (0, 1, 0), 0.055, r=0.009, col=GUN, cls=STEEL, pat=H.P_WORN)


def barrel(g, x):
    cylp(g, (x, BY, 0.90), (x, BY, 1.80), 0.0265, GUN, STEEL, n=16, r2=0.024, lvl=0)
    lathe(g, (x, BY, 1.80), 'z', [(0.0235, 0.0), (0.029, 0.018), (0.0355, 0.11), (0.033, 0.12), (0.019, 0.12), (0.017, 0.10), (0.0, 0.10)],
          GUN, STEEL, n=16, lvl=0)
    for k in range(6):
        a = 2 * math.pi * k / 6
        box(g, (x + 0.033 * math.cos(a), BY + 0.033 * math.sin(a), 1.875), (0.004, 0.004, 0.05), 0x141414, BLACK, M=Rz(a), lvl=2)


def cradle(g):
    """Ön beşik (iç çift; muyluya göre): muylu borusu, tabla, yan levhalar, iki KPV arasında orta kiriş, altında yükseliş
    dişli yayı, önde kelepçe; iki yanda yatak kapaklarının dışında krank kolu (bağlantı çubukları buradan arka beşiklere)."""
    cyl(g, (0, 0, 0), 0.034, 0.42, 'x', None, PAINT, n=16, lvl=0)
    boxr(g, -0.15, 0.15, 0.022, 0.032, -0.06, 0.50, None, PAINT, bev=0.002, lvl=0)
    for s in (1, -1):
        boxr(g, s * 0.140, s * 0.150, 0.032, 0.10, 0.0, 0.48, None, PAINT, bev=0.002, lvl=0)
        for zz in (0.08, 0.40):
            H.nut(g, (s * 0.150, 0.07, zz), (s, 0, 0), 0.014, washer=False)
        # krank kolu (muylu borusunun ucu kolun içinde), pim ve somunları
        prism(g, stadium((0.0, 0.0), 0.045, (CR[2], CR[1]), 0.018), s * 0.208, s * 0.216, 'zy', None, PAINT, bev=0.002, lvl=0)
        H.nut(g, (s * 0.216, 0.0, 0.0), (s, 0, 0), 0.016, washer=False)
        cyl(g, (s * 0.224, CR[1], CR[2]), 0.009, 0.032, 'x', STEEL_C, STEEL, n=10, lvl=1)
        H.nut(g, (s * 0.240, CR[1], CR[2]), (s, 0, 0), 0.013, washer=False)
        grease(g, (s * 0.212, -0.045, 0.0), (0, -1, 0))
    prism(g, [(-0.06, 0.032), (0.88, 0.032), (0.88, 0.14), (0.60, 0.152), (-0.06, 0.11)], -0.020, 0.020, 'zy', None, PAINT, bev=0.003, lvl=0)
    gear_sector(g, (0, 0, 0), 'x', 0.135, 0.04, math.radians(-75), math.radians(30), 17, 0.008, web=0.032, lvl=0)
    for s in (1, -1):
        lathe(g, (s * GX1, BY, 0.86), 'z', [(0.044, -0.03), (0.052, -0.03), (0.052, 0.03), (0.044, 0.03)], None, PAINT, n=18, closed=True, lvl=0)
        H.nut(g, (s * GX1, BY + 0.052, 0.86), (0, 1, 0), 0.014, washer=False)
    boxr(g, -0.035, 0.035, 0.07, 0.13, 0.835, 0.885, None, PAINT, bev=0.004, lvl=0)
    for s in (1, -1):
        kpv(g, s * GX1, s)


def rear_cradles(g, lp):
    """Arka beşikler (dış çift; lp0, T2'ye göre kurulur): her KPV'nin kendi tablası ve yan levhaları; iç yan levhadan arka
    yanağın yatağına kısa muylu (bileziğiyle), levhanın iç yüzünde krank pimi (çubuk yanakla levhanın arasından geçer); dış yan
    levha önde kelepçeye uzanır; KPV ve namlu (geri tepmez)."""
    with g.part(lp):
        with g.at(Tr(*T2)):
            for s in (1, -1):
                x = s * GX2
                cyl(g, (s * 0.226, 0, 0), 0.026, 0.064, 'x', None, PAINT, n=14, lvl=0)
                cyl(g, (s * 0.254, 0, 0), 0.042, 0.010, 'x', None, PAINT, n=16, lvl=0, bev=0.002)
                cyl(g, (s * 0.234, CR[1], CR[2]), 0.009, 0.032, 'x', STEEL_C, STEEL, n=10, lvl=1)
                H.nut(g, (s * 0.218, CR[1], CR[2]), (-s, 0, 0), 0.013, washer=False)
                boxr(g, min(s * 0.255, s * 0.385), max(s * 0.255, s * 0.385), 0.022, 0.032, -0.06, 0.50, None, PAINT, bev=0.002, lvl=0)
                boxr(g, min(s * 0.250, s * 0.258), max(s * 0.250, s * 0.258), 0.032, 0.10, 0.0, 0.48, None, PAINT, bev=0.002, lvl=0)
                o0, o1 = (0.382, 0.390) if s > 0 else (-0.390, -0.382)
                prism(g, [(0.0, 0.032), (0.48, 0.032), (0.84, 0.07), (0.88, 0.07), (0.88, 0.13), (0.84, 0.13), (0.48, 0.10), (0.0, 0.10)],
                      o0, o1, 'zy', None, PAINT, bev=0.002, lvl=0)
                for zz in (0.08, 0.40):
                    H.nut(g, (s * 0.390, 0.066, zz), (s, 0, 0), 0.014, washer=False)
                lathe(g, (x, BY, 0.86), 'z', [(0.044, -0.03), (0.052, -0.03), (0.052, 0.03), (0.044, 0.03)], None, PAINT, n=18, closed=True, lvl=0)
                boxr(g, min(s * 0.368, s * 0.384), max(s * 0.368, s * 0.384), 0.085, 0.115, 0.845, 0.875, None, PAINT, lvl=1)
                H.nut(g, (x, BY + 0.052, 0.86), (0, 1, 0), 0.014, washer=False)
                kpv(g, x, s)
                barrel(g, x)


def links(g):
    """İki bağlantı çubuğu (ön krankla arka krank arası, paralelkenar): çubuk lb'de (ön pimle gider), A ucu arka yanakta
    küçük göbek (la). Oyunda çubuk A'ya bakar: −5…+89°'de arka gözle pim arasında en çok 1,3 cm (göz yarıçapı 2,4 cm)."""
    for s in (1, -1):
        A = (s * XR, AR.y, AR.z)
        B = (s * XR, C1.y, C1.z)
        la, lb = g.link(A, B)
        with g.part(la):
            cyl(g, (s * 0.211, AR.y, AR.z), 0.014, 0.006, 'x', None, PAINT, n=10, lvl=0)
            H.nut(g, (s * 0.214, AR.y, AR.z), (s, 0, 0), 0.010, washer=False)
        with g.part(lb):
            p1, p2 = (s * XR, C1.y, C1.z), (s * XR, C2.y, C2.z)
            cylp(g, p1, p2, 0.010, None, PAINT, n=10, lvl=0)
            for p in (p1, p2):
                cyl(g, p, 0.024, 0.016, 'x', None, PAINT, n=14, lvl=0, bev=0.002)
            grease(g, (s * XR, C1.y + 0.024, C1.z), (0, 1, 0))


def build(g):
    with g.part('base'):
        H.vehicle(g, SPEC)
        pedestal(g)
    with g.part('yaw'):
        turntable(g)
        front_cheeks(g)
        rear_cheeks(g)
        front_plates(g)
        inner_boxes(g)
        outer_boxes(g)
        drives(g)
        gunner_seat(g)
    lp = g.parallel(T2)
    rear_cradles(g, lp)
    sight(g)
    links(g)
    with g.part('pitch'):
        cradle(g)
    with g.part('recoil'):
        for s in (1, -1):
            barrel(g, s * GX1)


def paint(P):
    # iç çiftin ağız isi ortak kancada (beşik ve geri tepen parça), dış çiftinki burada (lp0)
    H.paint_common(P, SPEC, TIPS[:2], wear=WEAR)
    x, y, z = P.x, P.y, P.z
    lp = P.cover & (P.pid == P.PID['lp0'])
    one = np.ones((1, 1, 3), np.float32)
    for t in TIPS[2:]:
        tw = np.array(PITCH) + np.array(t)
        d = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d / 0.45, 0, 1) ** 1.5 * lp * (0.7 + 0.3 * P.n2)
        P.C = P.mix(P.C, P.lin_hex(0x17150F) * one, (0.85 * s2)[..., None])
