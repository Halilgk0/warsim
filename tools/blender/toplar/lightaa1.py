# Light Tank AA Mk I (lightaa1), 2026-12-25. Fransa seferinden sonra (1940) Light Tank Mk VI gövdelerine dört 7,92 mm Besa'lı, üstü
# açık kule takılarak yapıldı; Mk I ve Mk II birlikte elli kadar (historyofwar.org).
# Kaynaklar S/arac/ref/lightaa1/kaynak.txt, ölçüler ve kararlar S/arac/cikti/lightaa1/plan.md.
#   - Gövde (Mk VIA) ve Horstmann yürüyüş takımı _lightmk6.py: T 1742'nin fabrika fotoğrafları.
#   - Üst kutu düz kaynaklı; üstünde dairesel plaka ve köşeli, üstü açık kule (IWM H 20269, kule içi fotoğrafı te_5ZNTmMj).
#   - Dört Besa namlu örtüsüyle bir silindir örtüden (mantlet) geçer; kemerler silahın sağından girer, kutular altta.
#   - Çatıda, silahların üstünde ikişer kat iki plaka: kullanıcının görsellerindeki gibi 38° kalkık (PLAKA_A), köşesi yuvarlak, arada halka nişangâhın
#     boşluğu; altlarındaki dört braketin üstüne cıvatalı. Fabrika ve hizmet fotoğraflarında aynı plakalar neredeyse yatay (≈7°).
#   - Parçalar: base (gövde, kutu), yaw (halka plakası, kule, plakalar, mühimmat rafı, koltuk), pitch (örtü, silahlar, nişangâh).
import os
import sys
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _pz1 as Z
import _lightmk6 as H
from _pz1 import (weld, wpt, Drop, Split, face, flat, loft, lathe_o, disc, lathe_s, ring_flat, plane_M, _ray_poly, slab,
                  u_handle, basis_m)
from _lightmk6 import UP, DOWN, FWD, BACK, LEFT, RIGHT, rv, nut, nut_ring, rvs, rvl, DARK_C

BOYA = H.G3            # Khaki Green No. 3 (A.C.I. 96, 2.2.1939), tek renk ve işaretsiz (koordinatörün kararı; belgelenen koyu desen ve şerit yok)
PRIMER = 0x5A4433
WEAR = 0.72
DUST = 0x4A4638          # koşucunun kendiliğinden tozu koyu tutulur (boyada H.Boya.even tersine çevirir); toz ve çamur boya kancasında, yalnız altta
MUD = 0x55493A
RUST = 0x5E432E
BEVEL = 0.006
SOOT = 0.001           # tek ucun isi kapalı: dört namlunun isi boya kancasında
DY = -0.018            # kulenin tümü (yaw) bu kadar aşağıda: halka plakası kutunun 12 mm üstünde (yan ve arka fotoğraf)
PITCH = (0.0, 1.885 + DY, 0.115)
BH, MZ = 0.033, 0.70   # namlu ekseni muylunun üstünde, ağız muylunun önünde
GX = (0.33, 0.11, -0.11, -0.33)         # soldan sağa dört silah
TIPS = [(x, BH, MZ) for x in GX]
TIP = TIPS[1]
ELEV = (0.0, 75.0)     # kaynakta yok; geometri 78°'ye izin veriyor, fotoğraflarda ≈70° (plan.md)
RECOIL = (0.0, 0.0)    # silahlar rijit bağlı
LOD_TRIS = (24000, 4900)

GUN_C = 0x60574A       # parkerize çelik (Besa); koşucu çeliği soğutuyor, işaret rengi bu yüzden sıcak
GUN2_C = 0x504A40
PLAKA_A = math.radians(38.0)            # çatı plakalarının eğimi: kullanıcının görsellerinde 36–40°
PL_Z, PL_Y = 0.082, 2.022               # plakaların ön kenarı (kule yereli): örtünün hemen üstünde, 75°'ye kalkan namluların 8 mm gerisinde
PL_U, PL_X, PL_V, PL_R = 0.128, 0.4865, 0.298, 0.074     # alt levhanın iç kenarı, dış kenarı, boyu, köşe yarıçapı
PL_BOLT = [(u, v) for u in (0.190, 0.429) for v in (0.038, 0.118)]
R_PL, Y_PL0, Y0, Y1 = 0.672, 1.752, 1.780, 2.060
WT = 0.010                              # kule duvarı
RM = 0.132                              # örtü silindiri
MT = 104                                # örtünün üst ucu (derece): 0°'de plakanın ön kenarının altına kadar
XM = 0.483
# Kule duvarının dış planı (x, z), sol önden sağ öne
PLAN = [(0.497, 0.455), (0.497, -0.447), (0.25, -0.610), (0.0, -0.652), (-0.25, -0.610), (-0.497, -0.447), (-0.497, 0.455)]
ZTOP = 0.050                            # yan duvarın üst kenarının önü (eğik ön kenarın bittiği yer)

BRK_X = (0.445, 0.208, -0.212, -0.445)  # plakaları taşıyan braketler (silahların arasında, kemerlerden açıkta)
UP_W, DOWN_W = (0, 0, 1), (0, 0, -1)    # plaka yerelinde üst ve alt

_DOK = []


def _say(g, name, fn, *a):
    n0 = g.tris()
    fn(g, *a)
    _DOK.append((name, g.tris() - n0))


# ================================================================ kutu (gövdeye bağlı)
def box_super(g):
    x0, x1, z0, z1, y1 = H.BOX
    y0 = H.ROOF_Y
    yt = y1 - 0.008
    yk = y1 - 0.0006              # yan levhalar üst plakanın içine kadar: uzak görünüşün seyreltmesinde kenarda çatlak kalmasın
    face(g, [(x1, y0, z0), (x1, y0, z1), (x1, yk, z1), (x1, yk, z0)], LEFT)
    face(g, [(x0, y0, z0), (x0, y0, z1), (x0, yk, z1), (x0, yk, z0)], RIGHT)
    face(g, [(x0, y0, z1), (x1, y0, z1), (x1, yk, z1), (x0, yk, z1)], FWD)
    face(g, [(x0, y0, z0), (x1, y0, z0), (x1, yk, z0), (x0, yk, z0)], BACK)
    # Üst plaka: 8 mm, 3 mm taşkın; ortası kule halkası için delik
    e = 0.003
    M = plane_M((0, y1, 0), FWD, LEFT)          # yerel (z, x), yüz +y
    ring_flat(g, [(z0 - e, x0 - e), (z1 + e, x0 - e), (z1 + e, x1 + e), (z0 - e, x1 + e)], 0.57, M, n=56, sectors=4, a0=math.pi / 4)
    for (a, b, n) in (((x1 + e, z0 - e), (x1 + e, z1 + e), LEFT), ((x0 - e, z0 - e), (x0 - e, z1 + e), RIGHT), ((x0 - e, z1 + e), (x1 + e, z1 + e), FWD),
                      ((x0 - e, z0 - e), (x1 + e, z0 - e), BACK)):
        face(g, [(a[0], yt, a[1]), (b[0], yt, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], n)
    lathe_s(g, (0, 0, 0), 'y', [(0.57, y1), (0.57, y1 - 0.030)], 'rad-', None, PAINT, n=48, sectors=4)
    # Üst plakanın dört dilimi ayrı ada: ek yerlerinin altında dar şerit (orta ve uzak görünüşte seyreltme ekleri aralıyor)
    for (x, z) in ((x1, z1), (x1, z0), (x0, z1), (x0, z0)):
        sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
        c = min(abs(x), abs(z))
        a, b = Vector((sx * 0.415, 0, sz * 0.415)), Vector((sx * (c - 0.012), 0, sz * (c - 0.012)))
        w = Vector((sx, 0, -sz)).normalized() * 0.020
        face(g, [(p.x, y1 - 0.0025, p.z) for p in (a - w, a + w, b + w, b - w)], UP)
    # Köşe ve üst kenar kaynakları
    for (x, z) in ((x1, z1), (x1, z0), (x0, z1), (x0, z0)):
        sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
        weld(g, [(x + sx * 0.0005, y0 + 0.004, z + sz * 0.0005), (x + sx * 0.0005, yt, z + sz * 0.0005)], r=0.0070)
    H.interior(g)


# ================================================================ halka plakası
def ring_plate(g):
    lathe_s(g, (0, 0, 0), 'y', [(0.600, 1.7405), (0.600, Y_PL0 + 0.001)], 'rad', 0x413C30, PAINT, n=56, sectors=4)
    lathe_s(g, (0, 0, 0), 'y', [(0.600, Y_PL0), (R_PL - 0.006, Y_PL0)], 'ax-', None, PAINT, n=56, sectors=4)
    lathe_s(g, (0, 0, 0), 'y', [(R_PL - 0.006, Y_PL0), (R_PL, Y_PL0 + 0.006), (R_PL, Y0 - 0.010), (R_PL - 0.010, Y0)], 'prof', None, PAINT, n=64, sectors=4)
    # Üst yüz: kenardan duvarların iç çokgenine (kulenin içi açık); önde duvarlar arası ön levhanın dibine kadar
    inner = [(z, x) for (x, z) in inner_plan()]
    inner = [(min(z, 0.395), x) for (z, x) in inner]
    pts = 72
    secs = 6
    for s in range(secs):
        bm = bmesh.new()
        A, B = [], []
        angs = [2 * math.pi * (s + k / (pts // secs)) / secs + 0.13 for k in range(pts // secs + 1)]
        for v in inner:
            a = math.atan2(v[1], v[0])
            for q in (a, a + 2 * math.pi):
                if angs[0] + 1e-4 < q < angs[-1] - 1e-4:
                    angs.append(q)
        angs.sort()
        for a in angs:
            d = (math.cos(a), math.sin(a))
            r = _ray_poly(inner, d)
            A.append(bm.verts.new((r * d[1], Y0, r * d[0])))
            B.append(bm.verts.new(((R_PL - 0.010) * d[1], Y0, (R_PL - 0.010) * d[0])))
        for k in range(len(angs) - 1):
            f = bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
        g.put(bm, None, PAINT)
        bm = bmesh.new()
        A = [bm.verts.new((_ray_poly(inner, (math.cos(a), math.sin(a))) * math.sin(a), Y0, _ray_poly(inner, (math.cos(a), math.sin(a))) * math.cos(a))) for a in angs]
        B = [bm.verts.new((v.co.x, Y_PL0, v.co.z)) for v in A]
        for k in range(len(angs) - 1):
            f = bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
            f.normal_update()
            c = f.calc_center_median()
            if f.normal.dot(Vector((-c.x, 0, -c.z))) < 0:
                f.normal_flip()
        g.put(bm, None, PAINT, lvl=1)
    # Plakanın cıvataları (kullanıcının ön ve üst görseli, E 16827): önde üç çift, yanlarda ve arkada seyrek
    for (x, z) in ((0.045, 0.585), (-0.045, 0.585), (0.340, 0.508), (-0.340, 0.508), (0.408, 0.455), (-0.408, 0.455), (0.590, 0.140), (-0.590, 0.140), (0.590, -0.160), (-0.590, -0.160)):
        nut(g, (x, Y0, z), UP, 0.024, h=0.012, washer=True, lvl=1)


# ================================================================ kule duvarları
def _off(plan, t):
    """Açık çokgen çizgiyi (x, z) içe (merkeze doğru) t kadar kaydırır (köşelerde gönye)."""
    n = len(plan)
    out = []
    nn = []
    for i in range(n - 1):
        a, b = Vector(plan[i]), Vector(plan[i + 1])
        d = (b - a).normalized()
        m = Vector((d.y, -d.x))
        if m.dot(-(a + b) / 2) < 0:
            m = -m
        nn.append(m)
    for i in range(n):
        p = Vector(plan[i])
        if i == 0:
            q = p + nn[0] * t
        elif i == n - 1:
            q = p + nn[-1] * t
        else:
            b = (nn[i - 1] + nn[i]).normalized()
            q = p + b * (t / b.dot(nn[i]))
        out.append((q.x, q.y))
    return out


def inner_plan(t=WT):
    return _off(PLAN, t)


def walls(g):
    inn = inner_plan()
    n = len(PLAN)
    for i in range(n - 1):
        (ax, az), (bx, bz) = PLAN[i], PLAN[i + 1]
        (cx, cz), (dx, dz) = inn[i], inn[i + 1]
        out = Vector(((ax + bx) / 2, 0, (az + bz) / 2))
        if i in (0, n - 2):                 # yan duvar: önü eğik
            sx = 1 if ax > 0 else -1
            zr = bz if i == 0 else az
            zri = dz if i == 0 else cz
            X = abs(ax)
            Po = [(0.455, Y0), (ZTOP, Y1), (zr, Y1), (zr, Y0)]
            Pi = [(0.455, Y0), (ZTOP, Y1), (zri, Y1), (zri, Y0)]
            face(g, [(sx * X, y, z) for (z, y) in Po], (sx, 0, 0))
            face(g, [(sx * (X - WT), y, z) for (z, y) in Pi], (-sx, 0, 0))
            face(g, [(sx * X, Y1, ZTOP), (sx * X, Y1, zr), (sx * (X - WT), Y1, zri), (sx * (X - WT), Y1, ZTOP)], UP)
            face(g, [(sx * X, Y0, 0.455), (sx * X, Y1, ZTOP), (sx * (X - WT), Y1, ZTOP), (sx * (X - WT), Y0, 0.455)], (0, 0.8, 0.6))
        else:
            face(g, [(ax, Y0, az), (bx, Y0, bz), (bx, Y1, bz), (ax, Y1, az)], out)
            face(g, [(cx, Y0, cz), (dx, Y0, dz), (dx, Y1, dz), (cx, Y1, cz)], -out)
            face(g, [(ax, Y1, az), (bx, Y1, bz), (dx, Y1, dz), (cx, Y1, cz)], UP)
    # Köşe kaynakları (dış) ve dipteki dikiş
    for (x, z) in PLAN[1:-1]:
        d = Vector((x, 0, z)).normalized() * 0.0008
        weld(g, [(x + d.x, Y0 + 0.003, z + d.z), (x + d.x, Y1 - 0.004, z + d.z)], r=0.0048)
    for i in range(n - 1):
        (ax, az), (bx, bz) = PLAN[i], PLAN[i + 1]
        o = Vector(((ax + bx) / 2, 0, (az + bz) / 2)).normalized() * 0.001
        weld(g, [(ax + o.x, Y0 + 0.002, az + o.z), (bx + o.x, Y0 + 0.002, bz + o.z)], r=0.0058)
    # Yan duvarda çatı braketinin 2×2 cıvatası (24 mm başlı)
    for sx in (1, -1):
        for z in (0.127, 0.062):
            for y in (1.946, 1.876):
                rv(g, (sx * 0.497, y, z), (sx, 0, 0), 0.0118, lvl=1)
                if (z, y) != (0.127, 1.876):          # bu cıvatanın ucu muylu diskinin arkasında
                    cyl(Drop(g, (sx, 0, 0)), (sx * 0.4858, y, z), 0.0105, 0.0024, 'x', None, PAINT, n=6, lvl=2)
        rv(g, (sx * 0.497, 1.862, -0.352), (sx, 0, 0), 0.009)
        rv(g, (sx * 0.497, 1.835, -0.392), (sx, 0, 0), 0.009)
    # Arka yüzlerde alçak ikişer cıvata (T 1742'nin arka fotoğrafı)
    for i in range(1, n - 2):
        a, b = Vector(PLAN[i]), Vector(PLAN[i + 1])
        d = b - a
        m = Vector((-d.y, d.x)).normalized()
        if m.dot((a + b) / 2) < 0:
            m = -m
        for (t, y) in ((0.24, 1.820), (0.78, 1.846)):
            p = a.lerp(b, t)
            rv(g, (p.x, y, p.y), (m.x, 0, m.y), 0.0095)
            nut(g, (p.x - m.x * WT, y, p.y - m.y * WT), (-m.x, 0, -m.y), 0.017)


def front_plate(g):
    """Eğik ön levha, üst kenarında silahların arasında duran beş dik şerit, aralıklarda cıvatalı kulaklar."""
    zb, zt, yt = 0.402, 0.256, 1.858
    n = Vector((0, zb - zt, yt - Y0)).normalized()
    slab(g, [(-0.487, Y0, zb), (0.487, Y0, zb), (0.487, yt, zt), (-0.487, yt, zt)], tuple(n), 0.008)
    weld(g, [(-0.487, Y0 + 0.002, zb + 0.001), (0.487, Y0 + 0.002, zb + 0.001)], r=0.0055)
    for sx in (1, -1):
        weld(g, [(sx * 0.486, Y0 + 0.003, zb), (sx * 0.486, yt + 0.002, zt)], r=0.005)
    gap = 0.043
    xs = [-0.487] + sorted(GX) + [0.487]
    for i in range(5):
        a = xs[i] + (gap if i > 0 else 0.0)
        b = xs[i + 1] - (gap if i < 4 else 0.0)
        boxr(Split(g, 50), a, b, 1.852, 1.916, 0.2515, 0.2595, None, PAINT)
        # Şeridin dibindeki köşebent ve cıvataları
        with g.lvl(1):
            boxr(Drop(Split(g, 50), BACK), a + 0.004, b - 0.004, 1.848, 1.856, 0.2595, 0.2750, None, PAINT)
    for x in GX:
        with g.lvl(1):
            box(g, (x, 1.8485, 0.264), (0.050, 0.026, 0.026), None, PAINT, bev=0.003)
            cyl(g, (x, 1.8500, 0.2785), 0.0085, 0.010, 'z', GUN2_C, STEEL, n=6)


# ================================================================ çatı plakaları ve braketler
def _pl(v, w=0.0):
    """Çatı plakasının düzlemindeki noktanın (z, y)'si, kule yereli: v ön kenardan geriye-yukarı, w plakanın üst normali."""
    ca, sa = math.cos(PLAKA_A), math.sin(PLAKA_A)
    return (PL_Z - ca * v + sa * w, PL_Y + sa * v + ca * w)


def _pl_world(sx, u, v, w=0.0):
    """Plaka noktası (boya kancası için dünya konumu)."""
    z, y = _pl(v, w)
    return (sx * u, y + DY, z)


def _pl_world_g(g, p):
    return tuple(g.world(p))


def _pl_corner(d=0.0, n=7):
    """Plakanın yuvarlak iç-arka köşesi, kenardan d içeride (u, v): arka kenardan iç kenara."""
    r = PL_R - d
    return [(PL_U + PL_R - r * math.sin(math.radians(90.0 * k / (n - 1))), PL_V - PL_R + r * math.cos(math.radians(90.0 * k / (n - 1)))) for k in range(n)]


def roof_plates(g):
    ca, sa = math.cos(PLAKA_A), math.sin(PLAKA_A)
    for sx in (1, -1):
        # Yerel (u, v, w): u dışa (|x|), v geriye-yukarı, w plakanın dış (üst) normali
        M = Matrix(((sx, 0, 0, 0), (0, sa, ca, PL_Y), (0, -ca, sa, PL_Z), (0, 0, 0, 1)))
        lower = [(PL_U, 0.010), (PL_X, 0.010), (PL_X, PL_V)] + _pl_corner()
        upper = [(PL_U + 0.017, 0.0), (PL_X, 0.0), (PL_X, PL_V - 0.017)] + _pl_corner(0.017)
        with g.at(M):
            prism(Split(g, 50), lower, -0.005, 0.0, 'xy', None, PAINT)
            prism(Drop(Split(g, 50), DOWN_W), upper, 0.0, 0.005, 'xy', None, PAINT)
            for k, (u, v) in enumerate(PL_BOLT):
                lathe_o(g, (u, v, 0.005), 'z', [(0.0125, 0.0), (0.0115, 0.0035), (0.006, 0.0065), (0.0, 0.0072)], 'prof', None, PAINT, n=12, lvl=1)
                box(Drop(g, BACK), (u, v, 0.0117), (0.018, 0.0022, 0.001), 0x2A2A22, EARTH, lvl=2, M=Rz(0.4 + u * 9 + v * 20))
                H.RIVETS.append((_pl_world_g(g, (u, v, 0.005)), tuple((g.Ms[-1].to_3x3() @ Vector((0, 0, 1))).normalized()), 0.0125))
            # Duvar tarafındaki takviye laması
            boxr(Drop(Split(g, 50), UP_W), PL_X - 0.024, PL_X, 0.012, 0.236, -0.011, -0.005, None, PAINT, lvl=1)
    # C biçimli braketler (plakaları taşır): örtünün arkasından dolanır, alttaki kirişe basar; üstleri plakanın altını izleyen kaburga
    c = Vector((PITCH[2], PITCH[1] - DY))
    ri, w0 = 0.1385, -0.0060
    lo, hi = -0.03, 0.06                     # iç yayın plakanın altına değdiği yer
    for _ in range(40):
        m = (lo + hi) / 2
        q = _pl(m, w0)
        lo, hi = (m, hi) if math.hypot(q[0] - c.x, q[1] - c.y) < ri else (lo, m)
    q = _pl(hi, w0)
    a0 = math.degrees(math.atan2(q[1] - c.y, q[0] - c.x))
    a1 = 272.0
    inr = [(c.x + ri * math.cos(math.radians(a0 + (a1 - a0) * k / 12)), c.y + ri * math.sin(math.radians(a0 + (a1 - a0) * k / 12))) for k in range(13)]
    out = [_pl(0.198, w0), _pl(0.198, w0 - 0.016)]
    out += [(c.x + 0.186 * math.cos(math.radians(a)), c.y + 0.186 * math.sin(math.radians(a))) for a in (166, 180, 194, 208, 222, 236, 250)]
    out += [(0.236, 1.7102), (0.236, 1.7385), (0.150, 1.7385)]
    for x in BRK_X:
        prism(Split(g, 50), out + inr[::-1], x - 0.004, x + 0.004, 'zy', None, PAINT, lvl=0 if abs(x) < 0.3 else 1)
        sx = 1 if x > 0 else -1
        with g.lvl(1):
            # Üst tabla (plakanın altına cıvatalı); dıştakiler duvar tarafındaki lamaya kadar
            u0, u1 = (0.174 if abs(x) < 0.3 else abs(x) - 0.034), min(abs(x) + 0.034, PL_X - 0.0245)
            with g.at(Matrix(((sx, 0, 0, 0), (0, sa, ca, PL_Y), (0, -ca, sa, PL_Z), (0, 0, 0, 1)))):
                boxr(Drop(Split(g, 50), UP_W), u0, u1, 0.012, 0.150, -0.0110, -0.0052, None, PAINT)
                for (u, v) in PL_BOLT:
                    if u0 < u < u1:
                        nut(g, (u, v, -0.0110), (0, 0, -1), 0.017)
            nut(g, (x + 0.004, c.y + 0.02, c.x - 0.162), LEFT, 0.018)
            nut(g, (x + 0.004, c.y - 0.06, c.x - 0.150), LEFT, 0.018)
            nut(g, (x - 0.004, c.y + 0.02, c.x - 0.162), RIGHT, 0.018)
            nut(g, (x - 0.004, c.y - 0.06, c.x - 0.150), RIGHT, 0.018)
    # Braketlerin bastığı kiriş: örtünün altında, halka plakasının iç kenarına bağlı; kemerlerin ve inen silahların önünde kalır
    boxr(Split(g, 50), -0.500, 0.500, 1.738, 1.752, 0.172, 0.246, None, PAINT, lvl=1)


# ================================================================ kulenin içi
def belt_path(gx):
    """Kemerin asılı kısmı (kule yereli): besleme ağzının altından, silahların arkasını bağlayan boruların yolunun önünden kutunun ağzına."""
    return [Vector((gx - d, y, z)) for (d, y, z) in ((0.083, 1.888, 0.074), (0.085, 1.850, 0.088), (0.086, 1.800, 0.104), (0.086, 1.700, 0.138), (0.082, 1.600, 0.163),
                                                     (0.076, 1.500, 0.158), (0.071, 1.450, 0.112), (0.067, 1.420, 0.064), (0.065, 1.382, 0.030))]


def rounds(g, pts, step=0.0155, roll=0.0, n0=0, lvl=1):
    """Kemer: çizgi boyunca yan yana fişekler (eksenleri silah doğrultusunda), arada çelik baklalar."""
    P = [Vector(p) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seg)
    m = int(total / step)
    for k in range(m):
        s = (k + 0.5) * total / m
        i, acc = 0, 0.0
        while i < len(seg) - 1 and acc + seg[i] < s:
            acc += seg[i]
            i += 1
        t = (s - acc) / max(seg[i], 1e-9)
        c = P[i].lerp(P[i + 1], t)
        d = (P[i + 1] - P[i]).normalized()
        ax = Vector((0, 0, 1))
        ax = (ax - d * ax.dot(d)).normalized()       # fişek ekseni kemere dik
        w = 0.0012 * math.sin(k * 2.3 + n0)
        o = c + ax * w
        sd = d.cross(ax)
        # Komşu fişeğe bakan yanlar görünmez: iki yanda üçer şerit (110°); kovan, mermi, dip, çelik bakla
        for (prof, col, cls, lv, na, wid) in (([(0.0059, -0.0405), (0.0060, 0.0125), (0.0044, 0.0170)], BRASS_C, BRASS, lvl, 3, 62),
                                              ([(0.0041, 0.0165), (0.0037, 0.0290), (0.0, 0.0415)], COPPER_C, COPPER, lvl, 2, 60),
                                              ([(0.0069, -0.0240), (0.0069, 0.0)], GUN2_C, STEEL, 2, 2, 50)):
            bm = bmesh.new()
            for sg in (1, -1):
                R = []
                for (r, z) in prof:
                    if r < 1e-6:
                        R.append([bm.verts.new(o + ax * z)] * (na + 1))
                    else:
                        R.append([bm.verts.new(o + ax * z + (sd * sg * math.cos(a) + d * math.sin(a)) * r) for a in (math.radians(wid * (2 * j / na - 1)) for j in range(na + 1))])
                for q in range(len(R) - 1):
                    for j in range(na):
                        vs = []
                        for v in (R[q][j], R[q][j + 1], R[q + 1][j + 1], R[q + 1][j]):
                            if v not in vs:
                                vs.append(v)
                        f = bm.faces.new(vs)
                        f.normal_update()
                        if f.normal.dot(sd) * sg < 0:
                            f.normal_flip()
            g.put(bm, col, cls, lvl=lv)
        with g.at(Tr(*(o - ax * 0.0405)) @ frame(tuple(ax))):
            disc(g, (0, 0, 0), 'z', 0.0058, BRASS_C, BRASS, n=6, out=False, lvl=lvl)


def interior_yaw(g):
    """Mühimmat rafı ve dört kutu, asılı kemerler, nişancı koltuğu, sol duvardaki kavisli kol."""
    # Raf: iki enine lama ve askı çubukları
    ysh = 1.180
    for z in (-0.108, 0.094):
        boxr(Split(g, 50), -0.470, 0.470, ysh - 0.006, ysh, z - 0.022, z + 0.022, None, PAINT)
        for x in (-0.462, 0.462):
            cylp(g, (x, ysh - 0.004, z), (x, Y_PL0 + 0.010, z), 0.009, None, PAINT, n=7, caps=False)
    for (i, gx) in enumerate(GX):
        cx = gx - 0.066
        with g.at(Tr(cx, ysh, -0.005) @ Ry(math.radians((-13, 9, -9, 14)[i]))):
            box(Split(g, 50), (0, 0.105, 0), (0.108, 0.210, 0.245), 0x5C5540, PAINT, bev=0.005)
            with g.lvl(1):
                box(Drop(g, DOWN), (0, 0.2105, 0.022), (0.082, 0.004, 0.136), DARK_C, EARTH)
                for s in (1, -1):
                    box(g, (0, 0.150, s * 0.1245), (0.108, 0.018, 0.005), None, PAINT, bev=0.0015)
                box(Drop(g, DOWN), (0, 0.214, -0.095), (0.104, 0.010, 0.048), 0x5C5540, PAINT, bev=0.003)
                u_handle(g, (0.0, 0.218, -0.095), LEFT, UP, 0.060, 0.018, r=0.004, lvl=2)
        p = belt_path(gx)
        rounds(g, p, n0=i)
        # Fişeklerin arkasında düz şerit (uzak görünüşte kemerin kendisi); eni kemere dik
        w, R = 0.030, []
        for k, q in enumerate(p):
            d = (p[min(k + 1, len(p) - 1)] - p[max(k - 1, 0)]).normalized()
            ax = (Vector((0, 0, 1)) - d * d.z).normalized()
            R.append((q - ax * w, q + ax * w))
        for (o, sg) in ((0.0010, -1), (0.0015, 1)):
            bm = bmesh.new()
            rows = [tuple(bm.verts.new((v.x + o, v.y, v.z)) for v in r) for r in R]
            for k in range(len(rows) - 1):
                f = bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
                f.normal_update()
                if f.normal.x * sg < 0:
                    f.normal_flip()
            g.put(bm, 0x8A6A34, BRASS)
    # Koltuk: halkadan iki boruyla asılı
    tube(g, [(0.330, Y_PL0 + 0.008, -0.420), (0.330, 1.330, -0.420), (0.290, 1.290, -0.420), (-0.290, 1.290, -0.420), (-0.330, 1.330, -0.420), (-0.330, Y_PL0 + 0.008, -0.420)], 0.014,
         None, PAINT, n=8, caps=False)
    box(g, (0, 1.312, -0.406), (0.300, 0.012, 0.230), None, PAINT, bev=0.003)
    box(g, (0, 1.342, -0.406), (0.310, 0.050, 0.240), LEATHER_C, LEATHER, bev=0.016, seg=2)
    # Sol duvardaki kavisli yassı kol
    with g.lvl(1):
        pts = [Vector((0.462, 1.995, -0.030)), Vector((0.462, 1.955, -0.075)), Vector((0.462, 1.890, -0.120)), Vector((0.462, 1.800, -0.150)), Vector((0.462, 1.700, -0.150)),
               Vector((0.462, 1.620, -0.115)), Vector((0.462, 1.570, -0.050))]
        sweep(Split(g, 60), pts, [(-0.0035, -0.016), (0.0035, -0.016), (0.0035, 0.016), (-0.0035, 0.016)], None, PAINT, up=BACK)
        cylp(g, (0.440, 1.570, -0.050), (0.484, 1.570, -0.050), 0.012, GUN2_C, STEEL, n=8)
        # Duvarlarda küçük kutular: solda telsiz anahtarı, sağda alet kutusu
        box(Drop(g, LEFT), (0.468, 1.905, -0.300), (0.038, 0.085, 0.110), 0x4E4A39, PAINT, bev=0.004)
        box(Drop(g, RIGHT), (-0.464, 1.890, -0.290), (0.046, 0.100, 0.150), 0x5C5540, PAINT, bev=0.004)
        with g.lvl(2):
            cylp(g, (0.449, 1.915, -0.275), (0.440, 1.915, -0.275), 0.012, BLACK_C, BLACK, n=9)
            cylp(g, (0.449, 1.915, -0.325), (0.440, 1.915, -0.325), 0.012, BLACK_C, BLACK, n=9)
            box(g, (-0.440, 1.918, -0.290), (0.004, 0.018, 0.034), GUN2_C, STEEL)


# ================================================================ örtü ve silahlar (beşik)
def _band(g, x0, x1, R, a0, a1, n, out=True, col=None, cls=PAINT, lvl=None, pat=None):
    """x ekseni çevresinde silindir kuşağı (muyluya göre): açı 0 ileri, + yukarı."""
    bm = bmesh.new()
    rows = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        y, z = R * math.sin(a), R * math.cos(a)
        rows.append((bm.verts.new((x0, y, z)), bm.verts.new((x1, y, z))))
    for k in range(n):
        f = bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
        f.normal_update()
        c = f.calc_center_median()
        if (f.normal.dot(Vector((0, c.y, c.z))) < 0) == out:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def mantlet(g):
    _band(g, -XM, XM, RM, -66, MT, 17)
    _band(g, -XM, XM, RM - 0.007, -66, MT, 11, out=False, col=0x4C4632)
    for sx in (1, -1):
        poly = [(RM * math.cos(math.radians(-66 + (MT + 66) * k / 14)), RM * math.sin(math.radians(-66 + (MT + 66) * k / 14))) for k in range(15)] + [(0.0, -0.02)]
        flat(g, [poly], plane_M((sx * XM, 0, 0), FWD, UP), flip=sx > 0, lvl=1)
        cylp(g, (sx * XM, 0, 0), (sx * (XM + 0.0036), 0, 0), 0.030, GUN2_C, STEEL, n=14, lvl=1)
    # Üst ve alt kenarın et kalınlığı
    for a in (MT, -66):
        r = math.radians(a)
        d = Vector((0, math.sin(r), math.cos(r)))
        t = Vector((0, math.cos(r), -math.sin(r))) * (1 if a > 0 else -1)
        p0, p1 = d * RM, d * (RM - 0.007)
        face(g, [(-XM, p0.y, p0.z), (XM, p0.y, p0.z), (XM, p1.y, p1.z), (-XM, p1.y, p1.z)], tuple(t))
    # Silah yuvaları: örtüde koyu boşluk çerçevesi
    for x in GX:
        _band(g, x - 0.0465, x + 0.0465, RM + 0.0008, -17, 31, 5, col=DARK_C, cls=EARTH, lvl=1)
    # Örtünün iç çatısı: silahları taşıyan enine levha ve iki parlak bağlantı borusu (kule içi fotoğrafı)
    xs = [XM - 0.004] + [v for x in GX for v in (x - 0.070, x - 0.098)] + [0.004 - XM]
    for k in range(5):
        boxr(Split(g, 50), xs[2 * k + 1], xs[2 * k], -0.064, -0.054, -0.070, 0.1095, 0x4C4632, PAINT)
    for (y, z) in ((-0.066, -0.300), (-0.066, -0.358)):
        cylp(g, (-0.430, y, z), (0.430, y, z), 0.0145, 0x6C6E6E, STEEL, n=12)
        for sx in (1, -1):
            cylp(g, (sx * 0.430, y, z), (sx * 0.438, y, z), 0.020, GUN2_C, STEEL, n=10, lvl=1)


def besa(g, x):
    """7,92 mm Besa Mk II: yerel köken namlu ağzında, eksen z; yerel z = −t (t ağızdan geriye)."""
    with g.at(Tr(x, BH, MZ)):
        # Alev gizleyen, bilezik, namlu
        # (örtünün içinde gövdeye kadar kalın kovan: kullanıcının üstten görseli)
        lathe_o(g, (0, 0, 0), 'z', [(0.0230, -0.664), (0.0230, -0.2845), (0.0200, -0.2805), (0.0200, -0.264), (0.0158, -0.136)], 'prof', GUN_C, STEEL, n=16)
        lathe_o(g, (0, 0, 0), 'z', [(0.0158, -0.136), (0.0198, -0.1355), (0.0198, -0.104), (0.0180, -0.1035), (0.0180, -0.086), (0.0148, -0.082)], 'prof', GUN2_C, STEEL, n=16)
        lathe_o(g, (0, 0, 0), 'z', [(0.0148, -0.084), (0.0150, -0.056), (0.0166, -0.024), (0.0190, 0.0), (0.0168, 0.0)], 'prof', GUN_C, STEEL, n=16)
        lathe_o(g, (0, 0, 0), 'z', [(0.0168, 0.0), (0.0120, -0.042), (0.0060, -0.060)], 'prof', 0x1C1C1C, BLACK, n=14)
        disc(g, (0, 0, -0.060), 'z', 0.0060, 0x080808, BLACK, n=8)
        with g.lvl(2):
            for k in range(8):
                a = math.pi * k / 4 + 0.2
                box(g, (0.0186 * math.cos(a), 0.0186 * math.sin(a), -0.0945), (0.0045, 0.0055, 0.0150), GUN2_C, STEEL, M=Rz(a))
        # Örtü: iki yan levha, taban, önde eğik taban (H 20269: U biçimli ağız)
        side = [(-0.261, -0.029), (-0.261, 0.016), (-0.269, 0.024), (-0.660, 0.024), (-0.660, -0.051), (-0.338, -0.051)]
        for s in (1, -1):
            a, b = (0.0335, 0.0375) if s > 0 else (-0.0375, -0.0335)
            prism(Split(g, 50), side, a, b, 'zy', GUN_C, STEEL)
            # Soğutma yarıkları (üç sıra)
            with g.lvl(2):
                X = s * 0.0380
                M = plane_M((X, 0, 0), (0, 0, 1), (0, 1, 0))
                fl = s > 0
                rows = [(0.0125, [-0.418, -0.466, -0.514]), (-0.0145, [-0.292, -0.331, -0.370, -0.409, -0.448, -0.487, -0.526]), (-0.0370, [-0.351, -0.390, -0.428, -0.478, -0.526])]
                for (yy, zs) in rows:
                    for zc in zs:
                        flat(g, [rrect(zc - 0.0140, yy - 0.0038, zc + 0.0140, yy + 0.0038, 0.0037, 2)], M, flip=fl, col=0x121212, cls=BLACK)
        boxr(Split(g, 50), -0.0335, 0.0335, -0.051, -0.047, -0.660, -0.338, GUN_C, STEEL)
        slab(g, [(-0.0335, -0.029, -0.261), (0.0335, -0.029, -0.261), (0.0335, -0.051, -0.338), (-0.0335, -0.051, -0.338)], (0, -0.96, 0.28), 0.004, GUN_C, STEEL)
        with g.lvl(1):
            # Ağızda namluyu taşıyan köprü ve eğik tabanın pencereleri
            boxr(Split(g, 50), -0.0335, 0.0335, -0.030, -0.0195, -0.274, -0.263, GUN2_C, STEEL)
            for s in (1, -1):
                boxr(Split(g, 50), s * 0.0335 if s < 0 else 0.0225, s * 0.0225 if s < 0 else 0.0335, -0.0195, 0.004, -0.274, -0.263, GUN2_C, STEEL)
            nb = Vector((0, -0.077, 0.022)).normalized()
            q = Vector((0, -0.040, -0.2995)) + nb * 0.0009
            with g.at(Tr(*q) @ basis_m(tuple(nb), (0, 0.275, 0.962))):
                flat(g, [rrect(-0.018, -0.020, 0.018, 0.020, 0.006, 2)], Matrix.Identity(4), col=0x141414, cls=BLACK)
            # Alt ray (beşik kızağı)
            boxr(Split(g, 50), -0.024, 0.024, -0.071, -0.051, -0.728, -0.567, GUN2_C, STEEL)
        # Gövde: ön kısım, besleme kapağı, arka kısım
        boxr(Split(g, 50), -0.0365, 0.0365, -0.063, 0.021, -0.892, -0.658, GUN_C, STEEL)
        hexa(Split(g, 40), [(-0.033, 0.021, -0.660), (0.033, 0.021, -0.660), (0.033, 0.021, -0.905), (-0.033, 0.021, -0.905), (-0.030, 0.040, -0.690), (0.030, 0.040, -0.690),
                            (0.026, 0.040, -0.900), (-0.026, 0.040, -0.900)], GUN_C, STEEL)
        boxr(Split(g, 50), -0.052, 0.046, 0.030, 0.056, -0.830, -0.702, GUN_C, STEEL, bev=0.003)       # besleme kapağı
        prism(Split(g, 40), [(-0.892, -0.063), (-0.892, 0.038), (-0.985, 0.038), (-1.045, 0.026), (-1.106, 0.010), (-1.106, -0.058), (-1.070, -0.063)], -0.027, 0.027, 'zy', GUN_C, STEEL)
        with g.lvl(1):
            # Besleme ağzı (sağda) ve boş bakla çıkışı (solda), kapak mandalı, gez ayağı, nişan rayı
            boxr(Split(g, 50), -0.068, -0.050, 0.018, 0.034, -0.815, -0.718, GUN2_C, STEEL, bev=0.002)
            boxr(Split(g, 50), 0.044, 0.058, 0.004, 0.034, -0.842, -0.795, GUN2_C, STEEL, bev=0.002)
            box(Drop(g, RIGHT), (0.0585, 0.018, -0.8185), (0.001, 0.018, 0.026), 0x101010, BLACK)
            boxr(Split(g, 50), -0.030, 0.030, 0.021, 0.060, -0.700, -0.672, GUN2_C, STEEL, bev=0.003)
            cylp(g, (-0.040, 0.052, -0.688), (0.040, 0.052, -0.688), 0.0075, 0x6C6E6E, STEEL, n=8)
            boxr(Split(g, 50), -0.012, 0.012, 0.056, 0.064, -0.850, -0.712, GUN2_C, STEEL, bev=0.002)
            boxr(Split(g, 50), -0.018, 0.018, 0.040, 0.046, -0.975, -0.850, GUN2_C, STEEL, bev=0.002)
            boxr(Split(g, 50), -0.020, 0.020, -0.086, -0.063, -1.066, -0.905, GUN2_C, STEEL, bev=0.003)        # tetik gövdesi
            box(g, (0.029, -0.018, -0.965), (0.006, 0.052, 0.040), GUN2_C, STEEL, bev=0.0015)
            box(g, (-0.029, -0.018, -0.965), (0.006, 0.052, 0.040), GUN2_C, STEEL, bev=0.0015)
            cylp(g, (0.027, -0.030, -1.070), (0.046, -0.030, -1.070), 0.0075, 0x6C6E6E, STEEL, n=8)
            boxr(Split(g, 50), 0.0365, 0.041, -0.046, -0.038, -0.880, -0.690, GUN2_C, STEEL)
            boxr(Split(g, 50), -0.041, -0.0365, -0.046, -0.038, -0.880, -0.690, GUN2_C, STEEL)
        with g.lvl(2):
            for (yy, zz) in ((0.024, -0.995), (-0.006, -1.040), (-0.045, -0.915), (-0.045, -1.030)):
                rv(g, (0.027, yy, zz), LEFT, 0.0055, GUN2_C, STEEL)
                rv(g, (-0.027, yy, zz), RIGHT, 0.0055, GUN2_C, STEEL)
            for zz in (-0.735, -0.795):
                rv(g, (0.020, 0.056, zz), UP, 0.005, GUN2_C, STEEL)
            for zz in (-0.700, -0.780, -0.860):
                rv(g, (0.0365, -0.012, zz), LEFT, 0.005, GUN2_C, STEEL)
                rv(g, (-0.0365, -0.012, zz), RIGHT, 0.005, GUN2_C, STEEL)
    # Silahı enine levhaya bağlayan ayak
    boxr(Split(g, 50), x - 0.030, x + 0.030, -0.054, -0.030, -0.060, 0.070, None, PAINT, lvl=1)
    # Kemerin silaha giren ilk fişekleri
    rounds(g, [(x - 0.050, 0.060, -0.066), (x - 0.064, 0.056, -0.066), (x - 0.078, 0.040, -0.064), (x - 0.084, 0.018, -0.060)], step=0.0145, n0=x * 40)


def sight(g):
    """Halka nişangâh: silah 2 ile 3 arasında U kesitli uzun kol, öndeki kenet bloğunda iki cıvata, on iki telli halka."""
    A, B, C, D = Vector((0, 0.052, -0.170)), Vector((0, 0.142, -0.020)), Vector((0, 0.142, 0.110)), Vector((0, 0.088, 0.325))
    ch = [(-0.013, -0.009), (0.013, -0.009), (0.013, 0.009), (0.010, 0.009), (0.010, -0.005), (-0.010, -0.005), (-0.010, 0.009), (-0.013, 0.009)]
    sweep(Split(g, 50), [A, B, C, D], ch, None, PAINT, up=UP)
    with g.lvl(1):
        # Örtüye inen ayak ve arkadaki kelepçe
        boxr(Split(g, 50), -0.016, 0.016, 0.100, 0.134, 0.066, 0.092, None, PAINT)
        cylp(g, (-0.026, 0.142, 0.045), (0.026, 0.142, 0.045), 0.010, GUN2_C, STEEL, n=9)
        box(g, (-0.004, 0.052, -0.172), (0.034, 0.034, 0.030), GUN2_C, STEEL, bev=0.003)
        cylp(g, (-0.004, 0.036, -0.172), (-0.004, -0.056, -0.172), 0.009, GUN2_C, STEEL, n=8)
        boxr(Split(g, 50), -0.024, 0.010, -0.064, -0.054, -0.200, -0.069, None, PAINT)
    # Kenet bloğu
    box(g, (0, 0.090, 0.336), (0.076, 0.024, 0.030), GUN2_C, STEEL, bev=0.004)
    for s in (1, -1):
        nut(g, (s * 0.026, 0.102, 0.336), UP, 0.017, col=GUN2_C, cls=STEEL, lvl=1)
    # Halka
    c = Vector((0, 0.178, 0.336))
    R = 0.064
    cylp(g, (0, 0.100, 0.336), (0, c.y - R + 0.002, 0.336), 0.0045, GUN2_C, STEEL, n=6)
    torus(g, tuple(c), 'z', R, 0.0026, BLACK_C, BLACK, n=30, m=5)
    with g.lvl(1):
        torus(g, tuple(c), 'z', 0.036, 0.0018, BLACK_C, BLACK, n=22, m=4)
        torus(g, tuple(c), 'z', 0.010, 0.0018, BLACK_C, BLACK, n=12, m=4)
        for k in range(12):
            a = math.pi * k / 6 + 0.13
            d = Vector((math.cos(a), math.sin(a), 0))
            cylp(g, tuple(c + d * 0.010), tuple(c + d * R), 0.0013, BLACK_C, BLACK, n=4, caps=False)


def build(g):
    _DOK.clear()
    with g.part('base'):
        _say(g, 'govde', H.hull)
        _say(g, 'kutu', box_super)
    with g.part('yaw'), g.at(Tr(0.0, DY, 0.0)):
        for nm, fn in (('halka', ring_plate), ('duvar', walls), ('on', front_plate), ('cati', roof_plates), ('ic', interior_yaw)):
            _say(g, nm, fn)
    with g.part('pitch'):
        _say(g, 'ortu', mantlet)
        for x in GX:
            _say(g, 'besa%+d' % round(x * 100), besa, x)
        _say(g, 'nisangah', sight)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_DOK, key=lambda q: -q[1])))


# El ve ayakla aşınan yerler: (merkez, yarıçap, güç)
HANDWEAR = [((0.22, 1.300, 1.40), 0.13, 0.7), ((0.34, 1.430, 1.14), 0.10, 0.8), ((0.60, 1.366, 0.74), 0.14, 0.6), ((0.03, 0.960, 1.95), 0.08, 0.7), ((0.67, 0.960, 1.95), 0.08, 0.7),
            ((0.90, 0.965, 1.52), 0.22, 0.55), ((0.92, 0.845, 0.20), 0.20, 0.55), ((-0.92, 0.900, 0.72), 0.22, 0.55), ((-0.92, 0.780, -0.55), 0.20, 0.5), ((0.86, 0.965, 2.05), 0.16, 0.5),
            ((-0.88, 0.965, 2.05), 0.16, 0.5), ((0.70, 1.722, 0.35), 0.20, 0.7), ((0.70, 1.722, -0.45), 0.24, 0.8), ((-0.67, 1.722, -0.40), 0.22, 0.7), ((0.10, 1.722, -0.775), 0.28, 0.7),
            ((-0.45, 1.722, 0.705), 0.20, 0.6), ((0.385, 1.22, -0.92), 0.10, 0.7), ((-0.25, 1.01, -1.32), 0.08, 0.7), ((-0.50, 1.23, 1.93), 0.08, 0.7), ((-0.44, 1.46, 1.35), 0.10, 0.6)]
HANDWEAR_T = [((0.497, 2.042, -0.30), 0.20, 0.8), ((-0.497, 2.042, -0.22), 0.20, 0.8), ((0.12, 2.042, -0.63), 0.20, 0.9), ((-0.30, 2.042, -0.58), 0.16, 0.7), ((0.62, 1.762, -0.10), 0.16, 0.7),
              ((-0.60, 1.762, 0.18), 0.16, 0.6), ((0.0, 1.762, 0.60), 0.16, 0.5), ((0.30, 2.186, -0.152), 0.11, 0.55), ((-0.33, 2.186, -0.152), 0.11, 0.5), ((0.0, 2.000, 0.18), 0.10, 0.6)]


def _wall_tone(Q, ti):
    """Kule duvarlarının her levhası ayrı tonda (plandaki en yakın duvara göre)."""
    x, y, z = Q.x[ti], Q.y[ti], Q.z[ti]
    best, f, w = np.full(len(ti), 0.03, np.float32), np.ones(len(ti), np.float32), np.zeros(len(ti), np.float32)
    for (a, b, k, c) in zip(PLAN, PLAN[1:], (1.000, 1.025, 0.980, 1.015, 0.975, 0.995), (0.2, 0.3, -0.2, 0.2, 0.0, 0.3)):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
        d = np.hypot(x - a[0] - t * dx, z - a[1] - t * dz)
        m = (d < best) & (y > Y0 + DY + 0.002)
        best[m], f[m], w[m] = d[m], k, c
    # Çatı plakaları: düzlemlerine göre; alt yüzleri güneş görmez, barut isi tutar (kullanıcının arka görselinde koyu)
    ca, sa = math.cos(PLAKA_A), math.sin(PLAKA_A)
    dy, dz = y - DY - PL_Y, z - PL_Z
    v, o = sa * dy - ca * dz, ca * dy + sa * dz
    m = (np.abs(o) < 0.0068) & (v > -0.004) & (v < PL_V + 0.004) & (np.abs(x) > PL_U - 0.004) & (np.abs(x) < PL_X + 0.0003)
    f[m], w[m] = 1.015, 0.3
    m &= (o < -0.0045) & (Q.ny[ti] < -0.3)
    f[m], w[m] = 0.86, 0.2
    Q.shade(ti, f, w)


def paint(P):
    H.thin_fix(P)
    print('GIZLI doku (AO dolduruldu)', H.unhide_ao(P))
    Q = H.Boya(P)
    base, yaw, gun = Q.part('base'), Q.part('yaw'), Q.part('pitch')
    H.paint_hull(Q, base)
    ti = np.flatnonzero((yaw | gun) & (Q.cls == PAINT))
    _wall_tone(Q, ti)
    Q.tone(ti)
    # Kule duvarlarının üst kenarı ve köşe kaynakları; halka plakasının kenarı
    yi = np.flatnonzero(yaw & (Q.cls == PAINT))
    y0, y1 = Y0 + DY, Y1 + DY
    Q.edge_wear(yi, [((a[0], y1, a[1]), (b[0], y1, b[1])) for a, b in zip(PLAN[1:-1], PLAN[2:-1])] +
                [((sx * 0.497, y1, -0.447), (sx * 0.497, y1, ZTOP)) for sx in (1, -1)], k=0.95, drop=0.150, seed=9.0, chips=0.55)
    Q.edge_wear(yi, [((a[0], y0, a[1]), (a[0], y1, a[1])) for a in PLAN[1:-1]], k=0.75, seed=12.0, wmax=0.005)
    Q.edge_wear(yi, [((sx * 0.497, y1, ZTOP), (sx * 0.497, y0, 0.455)) for sx in (1, -1)], k=0.7, seed=15.0, wmax=0.004)
    for sx in (1, -1):
        for w, kk in ((0.0, 0.75), (0.005, 0.60)):
            L = [(PL_X, PL_V)] + _pl_corner() + [(PL_U, 0.010)] if w == 0.0 else [(PL_X, PL_V - 0.017)] + _pl_corner(0.017) + [(PL_U + 0.017, 0.0), (PL_X, 0.0)]
            Q.edge_wear(yi, [(_pl_world(sx, *a, w), _pl_world(sx, *b, w)) for a, b in zip(L, L[1:])], k=kk, seed=21.0 + 3 * sx + 90 * w, wmax=0.004, chips=0.40 if w else 0.0)
    C = [(R_PL * math.sin(2 * math.pi * k / 48), R_PL * math.cos(2 * math.pi * k / 48)) for k in range(49)]
    ri = yi[np.hypot(Q.x[yi], Q.z[yi]) > R_PL - 0.03]
    Q.edge_wear(ri, [((a[0], y0 - 0.006, a[1]), (b[0], y0 - 0.006, b[1])) for a, b in zip(C, C[1:])], k=0.6, seed=18.0, wmax=0.004)
    # Dip kiri: duvarların halka plakasına oturduğu çizgi ve plakanın alt kenarı
    Q.foot(yi, [((a[0], y0, a[1]), (b[0], y0, b[1])) for a, b in zip(PLAN, PLAN[1:])], 0.048, 0.46, seed=4.0)
    Q.foot(ri, [((a[0], Y_PL0 + DY, a[1]), (b[0], Y_PL0 + DY, b[1])) for a, b in zip(C, C[1:])], 0.016, 0.40, seed=8.0)
    # İnce izler: duvarların üst kenarından; ön cıvatalardan soluk pas
    ce = H.Cells(Q, ti)
    ln = []
    for (a, b) in zip(PLAN, PLAN[1:]):
        n = Vector((b[1] - a[1], 0, a[0] - b[0])).normalized()
        if n.dot(Vector((a[0] + b[0], 0, a[1] + b[1]))) < 0:
            n = -n
        b = (b[0], min(b[1], ZTOP))
        a = (a[0], min(a[1], ZTOP))
        ln.append(((a[0], y1 - 0.004, a[1]), (b[0], y1 - 0.004, b[1]), tuple(n), max(2, int(math.dist(a, b) / 0.055)), 0.03, 0.20, 0.23))
    Q.drips(ce, ln, seed=50.0)
    for sx in (1, -1):
        for k, (z, y, L) in enumerate(((0.127, 1.855, 0.06), (0.062, 1.855, 0.05), (-0.20, 2.036, 0.11), (-0.41, 2.036, 0.08))):
            Q.run(ce, (sx * 0.497, y, z), (sx, 0, 0), L, 0.0058, 0.26, H.RUST_RUN, seed=70.0 + k + sx)
    Q.scratches(ce, [((sx * 0.497, y1 - 0.02, 0.02), (sx * 0.497, y1 - 0.02, -0.42), (sx, 0, 0), 0.24, 2) for sx in (1, -1)], seed=60.0)
    Q.rivets(ce, k=1.1)
    for HW, m in ((HANDWEAR, base), (HANDWEAR_T, yaw | gun)):
        pi = np.flatnonzero(m & (Q.cls == PAINT))
        for (c, r, kk) in HW:
            Q.handwear(pi, c, r, k=0.85 * kk)
    # Silah örtüleri ve namlular daha açık çelik (kullanıcının üstten görseli); dört namlunun isi (tek uçlu SOOT kapalı)
    gi = np.flatnonzero(gun & (Q.cls == STEEL))
    fw = gi[Q.z[gi] > PITCH[2] + MZ - 0.662]
    Q.C[fw] *= 1.28
    gi = np.flatnonzero(gun)
    for t in TIPS:
        Q.soot(gi, (PITCH[0] + t[0], PITCH[1] + t[1], PITCH[2] + t[2]), 0.12, up=1.0, k=0.80, gl=0.15)
    Q.even(WEAR, DUST)
