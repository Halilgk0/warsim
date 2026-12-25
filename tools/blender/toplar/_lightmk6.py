# Light Tank Mk VIA gövdesi ve Horstmann yürüyüş takımı (2026-12-25): Light Tank AA Mk I (lightaa1) bu modülü alır:
#     import _lightmk6 as H
# Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0 paletin tırnak uçları; köken kulenin dönüş ekseni.
# Ölçüler T 1742'nin (Mk VIA gövdesi) fabrika fotoğraflarından (yan, ön-sol, arka-sağ), yürüyüş takımı müze aracının yakın
# fotoğrafından (pz_suspension) ve belgelenen 4,013 × 2,083 m boy ve enden; ayrıntı S/arac/cikti/lightaa1/plan.md, kaynaklar
# S/arac/ref/lightaa1/kaynak.txt.
#   - Gövde x ±0.715, perçinli; solda sürücü bölmesi (dik ön levha, gözetleme kapağı, eğik güverte), sağda radyatör (iki parça
#     panjur kutusu, hava çıkış kanalı, susturucu).
#   - Palet: 241 mm, ≈47,5 mm adımlı baklalar, iki sıra sivri kılavuz dişi; 40 dişli önde tahrik dişlisi, dört yürüyüş tekeri (en
#     arkadaki paleti döndürür, avara yok), bir dönüş makarası; iki boji, her birinde iç ve dış kolda eğik helezon yay.
# Yardımcılar _pz1.py'den salt okunur alınır; palet ve boya katmanları bu araca uyarlanmış kopyalardır.
import os
import sys
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
import _pz1 as Z
from _pz1 import (weld, wpt, Drop, Split, Weld, face, flat, sheet, loft, lathe_o, disc, lathe_s, ring_flat,
                  plane_M, track_loop, loop_len, resample, _link_frame, _MH, _ray_poly, spokes, slab, ell_arc, look_m,
                  u_handle, _ss, _hash)

UP, DOWN, FWD, BACK, LEFT, RIGHT = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)

# ---------------------------------------------------------------- renkler
G3 = 0x685F42          # Khaki Green No. 3 (A.C.I. 96, 2.2.1939): renk kartı #685F38, hafif solmuş; kullanıcının görsellerinde güneşli yanlar #645945–#766C55
TRACK_C = Z.TRACK_C
MUF_C = Z.MUF_C
TYRE_C = Z.TYRE_C
WIN_C = Z.WIN_C
WOOD2_C = Z.WOOD2_C
LENS_C = Z.LENS_C
RED_C = Z.RED_C
BRONZE_C = 0x5E4632    # yangın söndürücü (kararmış bronz)
CANVAS2_C = 0x665C48   # branda rulosu
DARK_C = 0x1A1B18      # radyatör çekirdeği, kanal içi
LINK_C = 0x4B4034      # zincir

# ---------------------------------------------------------------- ölçüler
HX = 0.715
TRACK_X, TRACK_W = 0.872, 0.241
T_IN, T_OUT, GROUSER = 0.018, 0.010, 0.022      # pim çizgisinden iç yüze, dış yüze; tırnak yüksekliği (toplam 50 mm)
HORN_DX = 0.066
HORN = (0.054, 0.017, 0.027, 0.010, 0.013)      # kılavuz dişi: yükseklik, dip eni (x), dip boyu, uç eni, uç boyu
PITCH0 = 0.0475
WHEEL_R, WHEEL_Y, WHEEL_W = 0.24, 0.29, 0.088
WHEELS_Z = (-0.68, 0.055, 0.775, 1.42)
SPROCKET, SPROCKET_TEETH = (1.975, 0.598), 40
ROLLER, ROLLER_R = (0.334, 0.643), 0.112
SAGS = (0.014, 0.011)
FENDER_X, FENDER_T = 1.04, 0.004
# Çamurluğun üst yüzü, önden arkaya (z, y)
FENDER = [(2.466, 0.656), (2.465, 0.702), (2.450, 0.746), (2.416, 0.787), (2.356, 0.837), (1.963, 0.988), (1.151, 0.937), (0.324, 0.860),
          (-0.243, 0.817), (-0.951, 0.753), (-1.005, 0.748)]
ROOF_Y = 1.366
SIDE = [(-0.93, 0.385), (-0.86, 0.335), (2.06, 0.335), (2.10, 0.345), (2.20, 0.845)]
SIDE_L = SIDE + [(1.375, 1.139), (1.36, ROOF_Y), (-0.775, ROOF_Y), (-1.395, 0.87), (-1.17, 0.636), (-1.06, 0.54)]
SIDE_R = SIDE + [(2.198, 0.905), (2.165, 0.968), (2.10, 1.02), (1.40, 1.360), (1.36, ROOF_Y), (-0.775, ROOF_Y), (-1.395, 0.87), (-1.17, 0.636),
                 (-1.06, 0.54)]
XB = -0.01                     # sürücü bölmesi ile radyatörü ayıran perde
MUF_X, MUF_Y, MUF_R = -0.850, 1.175, 0.088
MUF_Z = (-0.16, -0.98)
BOX = (-0.67, 0.70, -0.775, 0.705, 1.722)        # üst kutu: x0, x1, z0, z1, üst y (gövdenin sol yanıyla hizalı)

TRACK_LINKS = []
RIVETS = []                    # (yer, normal, yarıçap): boya kancası dip kirini ve akıntıyı buradan çizer
EXHAUST_OUT = []


def fender_y(z):
    P = sorted(FENDER)
    for (a, b) in zip(P, P[1:]):
        if a[0] <= z <= b[0] and b[0] > a[0]:
            return a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0])
    return P[0][1] if z < P[0][0] else P[-1][1]


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yassı başlı perçin. Yanları 40° yatık: UV'de tek ada (dik yanlısı beş adaydı, dokunun yarısı ada payına gidiyordu)."""
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        if col is None:
            M = g.Ms[-1]
            RIVETS.append((tuple(M.translation), tuple((M.to_3x3() @ Vector((0, 0, 1))).normalized()), r))
        lathe(g, (0, 0, 0), 'z', [(r * 1.04, 0.0), (r * 0.60, r * 0.37), (0.0, r * 0.52)], col, cls, n=6)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen cıvata başı: küçükler alçak kesik piramit (tek UV adası), pullu ya da büyük olanlar _pz1'deki gibi."""
    if washer or h or lvl < 2:
        return Z.nut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)
    R = s / math.sqrt(3) * 1.02
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        cyl(Drop(g, (0, 0, -1)), (0, 0, s * 0.15), R, s * 0.30, 'z', col, cls, n=6, r2=0.45 * R)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nn = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(nn), s, col=col, cls=cls, lvl=lvl)


def rvl(g, p0, p1, n, normal, r=0.0115, col=None):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col)


def rvs(g, pts, normal, r=0.0115):
    for p in pts:
        rv(g, p, normal, r)


# ================================================================ palet
def sprocket_pitch_r(pitch):
    return pitch / (2 * math.sin(math.pi / SPROCKET_TEETH))


def track_nodes(pitch):
    nodes = [((z, WHEEL_Y), WHEEL_R + T_IN, 0.0) for z in WHEELS_Z]
    nodes.append((SPROCKET, sprocket_pitch_r(pitch), SAGS[0]))
    nodes.append((ROLLER, ROLLER_R + T_IN, SAGS[1]))
    return nodes


_PINS = {}


def track_pins():
    if 'p' in _PINS:
        return _PINS['p']
    L = loop_len(track_loop(track_nodes(PITCH0)))
    n = int(round(L / PITCH0))
    pitch = L / n
    for _ in range(6):
        pitch = loop_len(track_loop(track_nodes(pitch))) / n
    pts = track_loop(track_nodes(pitch))
    pins = resample(pts, n, 0.31)
    print('MK6 palet: %d bakla, adım %.4f, çevre %.3f, dişli bölüm yarıçapı %.4f' % (n, pitch, loop_len(pts), sprocket_pitch_r(pitch)))
    _PINS['p'] = (pins, pitch)
    return pins, pitch


def _register(g, M, L, kind):
    W = g.Ms[-1] @ M
    O = W @ Vector((0, 0, 0))
    R3 = W.to_3x3()
    ax = [(R3 @ Vector(v)).normalized() for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    TRACK_LINKS.append((tuple(O), tuple(ax[0]), tuple(ax[1]), tuple(ax[2]), L, kind))


# Tırnağın enine kesiti (|a|, yükseklik payı): uçlara doğru alçalan, ortası hafif çukur çubuk
_BAR = ((0.1205, 0.45), (0.088, 1.0), (0.030, 1.0), (0.0, 0.72))
_BT = (0.17, 0.36, 0.64, 0.83)            # tırnağın boyuna istasyonları: dip, tepe, tepe, dip


def _quad(bm, pts, want):
    P = []
    for p in pts:
        if not P or (Vector(p) - Vector(P[-1])).length > 1e-6:
            P.append(p)
    if (Vector(P[0]) - Vector(P[-1])).length < 1e-6:
        P = P[:-1]
    if len(P) < 3:
        return
    f = bm.faces.new([bm.verts.new(tuple(p)) for p in P])
    f.normal_update()
    if f.normal.dot(Vector(want)) < 0:
        f.normal_flip()


def track(g, xc, pins):
    """Palet: düzey 0 sürekli kuşak (iç yüz, iki yan, dış yüzün düz örtüsü), düzey 1 dış yüzün tırnakları ve kılavuz dişleri, düzey 2
    pim başları. Kuşak on iki baklalık parçalar (UV'de içi boş dev halka ada olmasın). Sol taraf için kurulur (sağ taraf ayna)."""
    n = len(pins)
    W2 = TRACK_W / 2
    nrm = []
    for i in range(n):
        ua = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        nrm.append(Vector((ua.y, -ua.x)))

    def P(i, a, b):
        i %= n
        return (xc + a, pins[i].y + b * nrm[i].y, pins[i].x + b * nrm[i].x)

    def Pt(i, t, a, b):
        p0, p1 = pins[i], pins[(i + 1) % n]
        q = p0.lerp(p1, t)
        m = nrm[i].lerp(nrm[(i + 1) % n], t).normalized()
        return (xc + a, q.y + b * m.y, q.x + b * m.x)

    step = 12
    for i0 in range(0, n, step):
        idx = range(i0, min(n, i0 + step))
        inner, s0, s1, cov = (bmesh.new() for _ in range(4))
        for i in idx:
            nn = nrm[i] + nrm[(i + 1) % n]
            d = Vector((0, nn.y, nn.x))
            _quad(inner, [P(i, -W2, -T_IN), P(i, W2, -T_IN), P(i + 1, W2, -T_IN), P(i + 1, -W2, -T_IN)], -d)
            _quad(s0, [P(i, W2, -T_IN), P(i, W2, T_OUT), P(i + 1, W2, T_OUT), P(i + 1, W2, -T_IN)], (1, 0, 0))
            _quad(s1, [P(i, -W2, -T_IN), P(i, -W2, T_OUT), P(i + 1, -W2, T_OUT), P(i + 1, -W2, -T_IN)], (-1, 0, 0))
            _quad(cov, [P(i, -W2, T_OUT), P(i, W2, T_OUT), P(i + 1, W2, T_OUT), P(i + 1, -W2, T_OUT)], d)
        for bm in (inner, s0, s1, cov):
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
            g.put(bm, TRACK_C, PAINT)
        # Tırnaklar
        with g.lvl(1):
            for i in idx:
                nn = nrm[i] + nrm[(i + 1) % n]
                d = Vector((0, nn.y, nn.x)).normalized()
                bm = bmesh.new()
                sec = [(-a, h) for (a, h) in _BAR] + [(a, h) for (a, h) in reversed(_BAR[:-1])]
                rows = []
                for (t, up) in zip(_BT, (0, 1, 1, 0)):
                    rows.append([bm.verts.new(Pt(i, t, a, T_OUT + (GROUSER * h if up else -0.0004))) for (a, h) in sec])
                for r in range(3):
                    for k in range(len(sec) - 1):
                        f = bm.faces.new((rows[r][k], rows[r][k + 1], rows[r + 1][k + 1], rows[r + 1][k]))
                        f.normal_update()
                        if f.normal.dot(d) < 0:
                            f.normal_flip()
                for (k, sx) in ((0, -1), (len(sec) - 1, 1)):
                    f = bm.faces.new([rows[r][k] for r in range(4)])
                    f.normal_update()
                    if f.normal.x * sx < 0:
                        f.normal_flip()
                g.put(bm, TRACK_C, PAINT)
    # Kılavuz dişleri (bakla başına iki): tepesi sırt; yan yüzleri on iki baklalık taraklar (dipte 3 mm'lik gömük şeritle bağlı): diş başına
    # beş UV adası yerine iki
    hh, w0, l0, w1, l1 = HORN
    b0, b1, bt = -T_IN + 0.0015, -T_IN - 0.0015, -T_IN - hh

    def hw(b):
        return w0 / 2 * (1 - max(0.0, (-T_IN - b) / hh))
    with g.lvl(1):
        for i0 in range(0, n, step):
            idx = range(i0, min(n, i0 + step))
            ends = bmesh.new()
            for c in (HORN_DX, -HORN_DX):
                for s in (1, -1):
                    bm = bmesh.new()
                    prev = None
                    for i in idx:
                        L = (pins[(i + 1) % n] - pins[i]).length
                        tb, tt = l0 / (2 * L), l1 / (2 * L)
                        v = [bm.verts.new(Pt(i, t, c + s * hw(b), b)) for (t, b) in ((0.5 - tb, b0), (0.5 - tb, b1), (0.5 - tt, bt), (0.5 + tt, bt), (0.5 + tb, b1), (0.5 + tb, b0))]
                        fs = [bm.faces.new(v)]
                        if prev:
                            fs.append(bm.faces.new((prev[0], prev[1], v[1], v[0])))
                        for f in fs:
                            f.normal_update()
                            if f.normal.x * s < 0:
                                f.normal_flip()
                        prev = (v[5], v[4])
                        if s > 0:
                            for (t0, t1, d) in ((0.5 - tb, 0.5 - tt, -1), (0.5 + tb, 0.5 + tt, 1)):
                                u = pins[(i + 1) % n] - pins[i]
                                _quad(ends, [Pt(i, t0, c - hw(b1), b1), Pt(i, t0, c + hw(b1), b1), Pt(i, t1, c, bt)], (0, u.y * d, u.x * d))
                    g.put(bm, TRACK_C, PAINT)
            g.put(ends, TRACK_C, PAINT)
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        F = _link_frame(xc, p0, p1)
        L = (p1 - p0).length
        _register(g, F, L, 'run')
        with g.at(F), g.lvl(2):          # pim başı
            lathe(g, (0, 0, 0), 'z', [(0.0105, 0.0), (0.0052, 0.0050), (0.0, 0.0064)], TRACK_C, PAINT, n=6, M=Tr(W2 - 0.0004, L / 2, 0) @ frame(LEFT))


# ================================================================ yürüyüş takımı (sol taraf)
def road_wheel(g, z):
    """Yürüyüş tekeri: lastik bandaj, çelik jant (iki yanda flanş), altı yassı kol, göbek ve taç somun."""
    c = (0.0, WHEEL_Y, z)
    xc, R, hw = TRACK_X, WHEEL_R, WHEEL_W / 2
    rr = 0.211
    prof = [(rr, xc - hw + 0.004), (R - 0.008, xc - hw + 0.002), (R, xc - hw + 0.012), (R, xc + hw - 0.012), (R - 0.008, xc + hw - 0.002), (rr, xc + hw - 0.004)]
    lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=32, sectors=4)
    prof = [(rr + 0.002, xc + hw - 0.001), (0.186, xc + 0.030), (0.186, xc - 0.030), (rr + 0.002, xc - hw + 0.001)]
    lathe_s(g, c, 'x', prof, 'prof', None, PAINT, n=32, sectors=4)
    spokes(g, (z, WHEEL_Y), xc - 0.012, xc + 0.012, 6, 0.050, 0.190, 0.058, 0.040, ph=0.18)
    with g.lvl(1):       # kolların ortasındaki sırt (dökümde kabartma)
        for k in range(6):
            a = 0.18 + math.pi * k / 3
            p0 = Vector((xc + 0.012, WHEEL_Y + 0.06 * math.sin(a), z + 0.06 * math.cos(a)))
            p1 = Vector((xc + 0.012, WHEEL_Y + 0.182 * math.sin(a), z + 0.182 * math.cos(a)))
            sweep(Drop(g, (-1, 0, 0)), [p0, p1], [(-0.011, 0.0), (0.011, 0.0), (0.006, 0.007), (-0.006, 0.007)], None, PAINT, caps=False,
                  up=LEFT)
    lathe_s(g, c, 'x', [(0.062, xc - 0.040), (0.066, xc - 0.03), (0.066, xc + 0.03), (0.062, xc + 0.040), (0.046, xc + 0.042), (0.046, xc + 0.052)], 'prof',
            None, PAINT, n=20, sectors=4)


def ret_roller(g):
    z, y = ROLLER
    c, R, xc = (0.0, y, z), ROLLER_R, TRACK_X
    # Gövdeye perçinli üçgen taşıyıcı
    prism(Drop(Split(g, 50), (-1, 0, 0)), [(z - 0.115, y + 0.075), (z - 0.035, y - 0.262), (z + 0.035, y - 0.262), (z + 0.115, y + 0.075)], HX, HX + 0.016, 'zy',
          None, PAINT)
    rvs(g, [(HX + 0.016, y + 0.05, z - 0.09), (HX + 0.016, y + 0.05, z + 0.09), (HX + 0.016, y - 0.06, z - 0.062), (HX + 0.016, y - 0.06, z + 0.062),
            (HX + 0.016, y - 0.17, z - 0.036), (HX + 0.016, y - 0.17, z + 0.036), (HX + 0.016, y - 0.235, z)], LEFT)
    cylp(g, (HX + 0.01, y, z), (xc - 0.02, y, z), 0.040, None, PAINT, n=14, r2=0.034, caps=False)
    hw = 0.036
    lathe_s(g, c, 'x', [(0.084, xc - hw), (R - 0.006, xc - hw), (R, xc - hw + 0.007), (R, xc + hw - 0.007), (R - 0.006, xc + hw), (0.084, xc + hw)], 'prof',
            TYRE_C, RUBBER, n=26, sectors=4)
    lathe_s(g, c, 'x', [(0.085, xc + hw - 0.004), (0.078, xc + hw - 0.002), (0.072, xc + hw - 0.012), (0.052, xc + hw - 0.012), (0.047, xc + hw - 0.002),
                        (0.040, xc + hw + 0.004), (0.024, xc + hw + 0.006)], 'prof', None, PAINT, n=24, sectors=4)
    lathe_o(g, c, 'x', [(0.024, xc + hw + 0.004), (0.022, xc + hw + 0.018), (0.0, xc + hw + 0.021)], 'prof', None, PAINT, n=10)
    with g.lvl(1):
        lathe_o(g, c, 'x', [(0.085, xc - hw + 0.006), (0.04, xc - hw + 0.006)], 'ax-', None, PAINT, n=16)
    nut(g, (xc + hw + 0.020, y, z), LEFT, 0.020, lvl=2)


def sprocket(g, pitch):
    """Tahrik dişlisi: çelik diş çemberi (40 küçük sivri diş), içe çanaklanan disk, on iki cıvatalı halka, sekiz perçinli göbek yüzü,
    altı cıvatalı göbek kapağı ve kubbe."""
    zc, yc = SPROCKET
    c = (0.0, yc, zc)
    Rp = sprocket_pitch_r(pitch)
    xo = TRACK_X + 0.034
    # Son tahrik gövdesi
    lathe_s(g, c, 'x', [(0.170, HX), (0.170, HX + 0.012), (0.150, HX + 0.020), (0.135, HX + 0.055), (0.115, TRACK_X - 0.03)], 'prof', None, PAINT, n=26, sectors=4)
    with g.lvl(1):
        lathe_s(g, c, 'x', [(0.115, TRACK_X - 0.030), (0.268, TRACK_X - 0.012)], 'ax-', None, PAINT, n=30, sectors=4)
    # Diş çemberi
    r_root = Rp - T_IN - 0.002
    lathe_s(g, c, 'x', [(0.256, TRACK_X - 0.016), (r_root, TRACK_X - 0.016), (r_root, TRACK_X + 0.016), (0.262, TRACK_X + 0.022), (0.250, TRACK_X + 0.022),
                        (0.244, TRACK_X + 0.016)], 'prof', None, PAINT, n=44, sectors=4)
    a0 = 0.31 * 2 * math.pi / SPROCKET_TEETH
    with g.lvl(1):
        for k in range(SPROCKET_TEETH):
            a = a0 + 2 * math.pi * k / SPROCKET_TEETH
            ca, sa = math.cos(a), math.sin(a)
            pts = [(zc + rad * ca - u * sa, yc + rad * sa + u * ca) for (u, rad) in ((-0.0125, r_root - 0.003), (0.0125, r_root - 0.003), (0.0012, Rp + 0.008),
                                                                                    (-0.0012, Rp + 0.008))]
            prism(g, pts, TRACK_X - 0.010, TRACK_X + 0.010, 'zy', 0x77746C, STEEL)
    # Çanak ve halkalar
    lathe_s(g, c, 'x', [(0.245, TRACK_X + 0.016), (0.205, TRACK_X + 0.002), (0.205, TRACK_X + 0.014), (0.200, TRACK_X + 0.018), (0.176, TRACK_X + 0.018),
                        (0.172, TRACK_X + 0.012), (0.110, TRACK_X + 0.000), (0.092, TRACK_X + 0.004)], 'prof', None, PAINT, n=40, sectors=4)
    nut_ring(g, (TRACK_X + 0.022, yc, zc), LEFT, 0.256, 20, 0.014, a0=0.10)
    nut_ring(g, (TRACK_X + 0.018, yc, zc), LEFT, 0.188, 12, 0.015, a0=0.22)
    for k in range(8):
        a = 0.3 + math.pi * k / 4 + (0.11 if k % 2 else -0.11)
        rv(g, (TRACK_X + 0.008, yc + 0.137 * math.sin(a), zc + 0.137 * math.cos(a)), LEFT, 0.0085)
    # Göbek
    x2 = TRACK_X + 0.004
    lathe_s(g, c, 'x', [(0.092, x2 - 0.004), (0.088, x2 + 0.018), (0.082, xo + 0.034), (0.077, xo + 0.040), (0.050, xo + 0.041), (0.046, xo + 0.056),
                        (0.036, xo + 0.066), (0.018, xo + 0.072), (0.0, xo + 0.073)], 'prof', None, PAINT, n=26, sectors=4)
    nut_ring(g, (xo + 0.040, yc, zc), LEFT, 0.064, 6, 0.014, a0=0.4)
    g.oil.append((wpt(g, (xo + 0.05, yc, zc)), 0.06))


def _tracer(A, B, za, zb, y0=WHEEL_Y):
    """Fotoğraftaki ölçü noktasını (px) boji düzlemine (z, y) çeviren işlev: A ve B iki teker göbeğinin cıvatası."""
    L = math.hypot(B[0] - A[0], B[1] - A[1])
    ex, ey = (B[0] - A[0]) / L, (B[1] - A[1]) / L
    s = (za - zb) / L

    def f(px, py):
        dx, dy = px - A[0], py - A[1]
        return (za - s * (dx * ex + dy * ey), y0 + s * (dx * ey - dy * ex))
    return f


S1 = _tracer((343, 470), (1057, 408), 1.42, 0.775)      # pz_suspension.jpg ön boji (s1 kırpımı)
S2 = _tracer((362, 523), (1080, 415), 0.055, -0.68)     # arka boji (s2 kırpımı)


def _coil(g, A, B, x, R, wire, turns, inner):
    """Eğik helezon yay (kısa uçları yassı), içinde koyu gövde (uzak görünüş de onu görür). İç kolların yayı aralıktan güç bela
    görünür: düz koyu silindir. Telin yalnız dışa bakan üç şeridi kurulur, yarım sarımlık parçalarla (UV'de üst üste binmesin)."""
    a, b = Vector((x, A[1], A[0])), Vector((x, B[1], B[0]))
    if inner:
        cylp(g, tuple(a), tuple(b), R + wire * 0.4, 0x2C2D22, PAINT, n=12, caps=False)
        return
    M, L = look(a, b)
    per = 11
    steps = int(turns * per)
    # Fotoğraf: uçlarda ve ortada birkaç sarım sık, arası seyrek
    w = []
    for k in range(steps):
        t = (k + 0.5) / steps
        w.append(0.74 if (t < 0.11 or t > 0.89 or abs(t - 0.5) < 0.085) else 1.12)
    tot = sum(w)
    acc = [0.0]
    for q in w:
        acc.append(acc[-1] + q)
    sec = [(math.cos(math.radians(d)) * wire, math.sin(math.radians(d)) * wire) for d in (-112, -38, 38, 112)]
    with g.lvl(1):
        for k0 in range(0, steps, 6):
            bm = bmesh.new()
            rows = []
            for k in range(k0, min(steps, k0 + 6) + 1):
                an = 2 * math.pi * turns * k / steps
                zz = wire + (L - 2 * wire) * acc[k] / tot
                rows.append([bm.verts.new(M @ Vector(((R + dr) * math.cos(an), (R + dr) * math.sin(an), zz + dz))) for (dr, dz) in sec])
            ax = (b - a).normalized()
            for i in range(len(rows) - 1):
                for j in range(3):
                    f = bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
                    f.normal_update()
                    c = f.calc_center_median() - a
                    rad = (c - ax * c.dot(ax)).normalized()
                    want = rad if j == 1 else (rad * 0.3 + ax * (1 if j == 2 else -1))
                    if f.normal.dot(want) < 0:
                        f.normal_flip()
            g.put(bm, None, PAINT)
    cylp(g, tuple(a), tuple(b), R - wire * 0.55, 0x2C2D22, PAINT, n=12, caps=False)


def _boss(g, p, x0, x1, R, r, depth=0.05, n=18):
    """Mafsal göbeği: dışa bakan boru ağzı (içi koyu)."""
    c = (0.0, p[1], p[0])
    lathe_s(g, c, 'x', [(R, x0), (R, x1 - 0.005), (R - 0.005, x1), (r + 0.004, x1), (r, x1 - 0.003)], 'prof', None, PAINT, n=n, sectors=3)
    lathe_o(g, c, 'x', [(r, x1 - 0.003), (r, x1 - depth)], 'rad-', DARK_C, EARTH, n=n)
    disc(g, (x1 - depth, p[1], p[0]), 'x', r, DARK_C, EARTH, n=n)


def _castle(g, p, x, s=0.034):
    """Göbek cıvatası: pul, taç somun."""
    c = (x, p[1], p[0])
    with g.lvl(1):
        cyl(Drop(g, RIGHT), (x + 0.004, p[1], p[0]), s * 0.80, 0.008, 'x', None, PAINT, n=14)
        cyl(Drop(g, RIGHT), (x + 0.016, p[1], p[0]), s / math.sqrt(3), 0.018, 'x', None, PAINT, n=6)
    with g.lvl(2):
        for k in range(6):
            a = math.pi * k / 3 + 0.26
            box(Drop(g, RIGHT), (x + 0.028, p[1] + 0.012 * math.sin(a), p[0] + 0.012 * math.cos(a)), (0.008, 0.007, 0.007), None, PAINT, M=Rx(-a))
        cyl(Drop(g, RIGHT), (x + 0.027, p[1], p[0]), 0.0075, 0.010, 'x', None, PAINT, n=7)


def _zy(g, F, pts, x0, x1, bev=0.0, drop=None, col=None, cls=PAINT, deg=50, lvl=None):
    gg = Split(g, deg)
    if drop:
        gg = Drop(gg, drop)
    prism(gg, [F(*p) for p in pts], x0, x1, 'zy', col, cls, bev=bev, lvl=lvl)


XO0, XO1 = 0.930, 0.962        # dış kolların iç ve dış yüzü
XI0, XI1 = 0.780, 0.812        # iç kollar
XSO, XSI = 0.968, 0.778        # yayların ekseni


def bogie_front(g):
    F = S1
    pv, h1, h2 = F(737, 360), (WHEELS_Z[3], WHEEL_Y), (WHEELS_Z[2], WHEEL_Y)
    crank = [(772, 112), (800, 98), (830, 106), (856, 140), (985, 288), (1078, 366), (1102, 405), (1086, 446), (1050, 456), (1012, 430), (958, 366), (905, 330),
             (866, 322), (836, 344), (808, 400), (776, 436), (706, 438), (668, 394), (668, 330), (704, 280), (790, 212), (766, 150)]
    arm = [(322, 432), (362, 424), (610, 384), (650, 372), (660, 430), (622, 458), (370, 512), (330, 512), (306, 490)]
    fork = [(226, 398), (246, 368), (278, 366), (300, 396), (330, 428), (352, 440), (376, 470), (360, 506), (322, 514), (286, 510), (258, 482), (244, 440)]
    for (x0, x1, xs, inner) in ((XO0, XO1, XSO, False), (XI0, XI1, XSI, True)):
        with g.lvl(1 if inner else 0):
            _zy(g, F, crank, x0, x1, bev=0.0 if inner else 0.004)
            _zy(g, F, arm, x0 + 0.004, x1 - 0.002, bev=0.0 if inner else 0.006)
            _zy(g, F, fork, x0 - 0.002, x1 + (0.0 if inner else 0.018))
            a, b = F(272, 398), F(786, 138)
            _coil(g, a, b, xs, 0.036, 0.0076, 20, inner)
            # Yay tablaları ve mil
            a3, b3 = Vector((xs, a[1], a[0])), Vector((xs, b[1], b[0]))
            u = (b3 - a3).normalized()
            cylp(g, tuple(a3 - u * 0.018), tuple(a3 + u * 0.004), 0.046, None, PAINT, n=16)
            cylp(g, tuple(b3 - u * 0.004), tuple(b3 + u * 0.022), 0.044, None, PAINT, n=16)
        with g.lvl(1):
            cylp(g, tuple(a3 - u * 0.075), tuple(a3 - u * 0.015), 0.0115, None, PAINT, n=8)
            cylp(g, tuple(b3 + u * 0.018), tuple(b3 + u * 0.085), 0.0115, None, PAINT, n=8)
        with g.lvl(2):
            for (p, sg) in ((a3 - u * 0.058, -1), (b3 + u * 0.066, 1)):
                cylp(g, tuple(p), tuple(p + u * sg * 0.017), 0.0185, None, PAINT, n=6)
    # Kolun kalın sırtı (döküm I kesit): dış yüzde üst ve alt kenar kaburgası
    with g.lvl(1):
        for (p0, p1) in (((372, 436), (612, 396)), ((378, 500), (618, 448))):
            q1, q0 = F(*p0), F(*p1)            # +z yönünde: kaburga dışa (+x) çıkar
            sweep(Drop(g, RIGHT), [Vector((XO1 - 0.002, q0[1], q0[0])), Vector((XO1 - 0.002, q1[1], q1[0]))], [(0.0, -0.005), (0.010, -0.004), (0.010, 0.004), (0.0, 0.005)],
                  None, PAINT, up=UP)
        _zy(g, F, [(612, 418), (652, 384), (702, 446), (684, 474), (660, 468)], XO1, XO1 + 0.012, bev=0.002, drop=RIGHT)
    rv(g, (XO1 + 0.012,) + F(676, 418)[::-1], LEFT, 0.010)
    nut(g, (XO1 + 0.012,) + F(628, 424)[::-1], LEFT, 0.016)
    _boss(g, pv, XO0 - 0.01, XO1 + 0.022, 0.054, 0.0255)
    cylp(g, (HX, pv[1], pv[0]), (XO0, pv[1], pv[0]), 0.040, None, PAINT, n=16, caps=False)
    lathe_s(g, (0.0, pv[1], pv[0]), 'x', [(0.086, HX), (0.086, HX + 0.010), (0.056, HX + 0.022), (0.042, HX + 0.024)], 'prof', None, PAINT, n=18, sectors=3)
    nut_ring(g, (HX + 0.010, pv[1], pv[0]), LEFT, 0.070, 6, 0.015)
    _axles(g, (h1, h2))
    _castle(g, h1, XO1 - 0.002)
    _castle(g, h2, XO1 - 0.002)


def _axles(g, hubs):
    """Teker milleri (iç koldan dış kola) ve kolların göbek bilezikleri."""
    for (z, y) in hubs:
        cylp(g, (XI1 - 0.006, y, z), (TRACK_X - 0.038, y, z), 0.034, None, PAINT, n=12, caps=False, lvl=1)
        cylp(g, (TRACK_X + 0.050, y, z), (XO0 + 0.002, y, z), 0.030, None, PAINT, n=12, caps=False)
        lathe_o(g, (0.0, y, z), 'x', [(0.040, XO1 - 0.004), (0.038, XO1 + 0.004), (0.024, XO1 + 0.005)], 'prof', None, PAINT, n=16, lvl=1)
        g.oil.append((wpt(g, (XO1 + 0.01, y, z)), 0.045))


def bogie_rear(g):
    F = S2
    pv, h3, h4 = F(775, 412), (WHEELS_Z[1], WHEEL_Y), (WHEELS_Z[0], WHEEL_Y)
    cast = [(664, 440), (690, 376), (724, 346), (778, 336), (770, 300), (766, 246), (800, 236), (838, 258), (840, 300), (822, 326), (850, 330), (950, 322), (954, 440),
            (900, 448), (822, 452), (776, 476), (728, 482), (702, 512), (668, 490)]
    arm = [(384, 482), (420, 476), (606, 488), (640, 500), (640, 536), (606, 542), (404, 546), (380, 548)]
    fork = [(270, 408), (296, 392), (334, 396), (350, 440), (392, 482), (404, 520), (388, 548), (344, 556), (302, 548), (286, 520), (288, 470), (274, 440)]
    trail = [(900, 346), (985, 366), (1080, 376), (1118, 414), (1080, 456), (990, 456), (900, 446)]
    for (x0, x1, xs, inner) in ((XO0, XO1, XSO, False), (XI0, XI1, XSI, True)):
        with g.lvl(1 if inner else 0):
            _zy(g, F, cast, x0, x1, bev=0.0 if inner else 0.004)
            _zy(g, F, arm, x0 + 0.004, x1 - 0.002, bev=0.0 if inner else 0.006)
            _zy(g, F, fork, x0 - 0.002, x1 + (0.0 if inner else 0.018))
            _zy(g, F, trail, x0 + 0.003, x1 - 0.004)
            a, b = F(318, 446), F(782, 282)
            _coil(g, a, b, xs, 0.036, 0.0076, 20, inner)
            a3, b3 = Vector((xs, a[1], a[0])), Vector((xs, b[1], b[0]))
            u = (b3 - a3).normalized()
            cylp(g, tuple(a3 - u * 0.020), tuple(a3 + u * 0.004), 0.046, None, PAINT, n=16)
            cylp(g, tuple(b3 - u * 0.004), tuple(b3 + u * 0.034), 0.044, None, PAINT, n=16)
        with g.lvl(1):
            cylp(g, tuple(a3 - u * 0.120), tuple(a3 - u * 0.018), 0.0115, None, PAINT, n=8)
        with g.lvl(2):
            cylp(g, tuple(a3 - u * 0.122), tuple(a3 - u * 0.104), 0.0185, None, PAINT, n=6)
            cylp(g, tuple(b3 + u * 0.034), tuple(b3 + u * 0.060), 0.0165, None, PAINT, n=6)
    with g.lvl(1):
        _zy(g, F, [(604, 514), (652, 468), (702, 466), (718, 498), (672, 566), (638, 554)], XO1, XO1 + 0.012, bev=0.002, drop=RIGHT)
        for (p0, p1) in (((410, 488), (606, 496)), ((410, 538), (606, 534))):
            q1, q0 = F(*p0), F(*p1)            # +z yönünde: kaburga dışa (+x) çıkar
            sweep(Drop(g, RIGHT), [Vector((XO1 - 0.002, q0[1], q0[0])), Vector((XO1 - 0.002, q1[1], q1[0]))], [(0.0, -0.005), (0.010, -0.004), (0.010, 0.004), (0.0, 0.005)],
                  None, PAINT, up=UP)
        # Palet gerdiricisi: dişli yay, mandal, kol ve kapak levhası (en arka tekerin göbeği kaydırılır)
        cover = [(1060, 300), (1094, 346), (1114, 402), (1106, 460), (1082, 524), (1018, 532), (1008, 474), (1018, 424), (1008, 374), (1032, 336)]
        _zy(g, F, cover, XO1 + 0.010, XO1 + 0.019, bev=0.002)
        _zy(g, F, [(1010, 372), (1040, 360), (1060, 420), (1050, 500), (1012, 508)], XO1 - 0.004, XO1 + 0.010)
        _zy(g, F, [(938, 230), (962, 230), (976, 386), (950, 388)], XO1 + 0.008, XO1 + 0.015)
        _zy(g, F, [(956, 388), (984, 374), (1006, 398), (1000, 426), (950, 470), (918, 474), (922, 440)], XO1 + 0.004, XO1 + 0.018, bev=0.003)
        p = F(985, 400)
        cyl(g, (XO1 + 0.022, p[1], p[0]), 0.019, 0.016, 'x', None, PAINT, n=12, bev=0.003)
        p0, p1 = F(822, 350), F(936, 292)
        cylp(g, (XO1 + 0.008, p0[1], p0[0]), (XO1 + 0.010, p1[1], p1[0]), 0.0085, None, PAINT, n=7)
    with g.lvl(2):
        for k in range(8):
            t = k / 7
            q = F(1004 + 14 * math.sin(math.pi * t), 372 + 102 * t)
            box(g, (XO1 + 0.004, q[1], q[0] + 0.004), (0.012, 0.0065, 0.011), None, PAINT)
        # Döküm yazısı yerine iki alçak kabartma çizgi
        for (y0, xa, xb) in ((366, 858, 938), (398, 862, 940)):
            q1, q0 = F(xa, y0), F(xb, y0 - 4)
            sweep(Drop(g, RIGHT), [Vector((XO1, q0[1], q0[0])), Vector((XO1, q1[1], q1[0]))], [(0.0, -0.007), (0.003, -0.006), (0.003, 0.006), (0.0, 0.007)], None, PAINT,
                  up=UP)
    q = F(670, 513)
    lathe_o(g, (0.0, q[1], q[0]), 'x', [(0.024, XO1 + 0.012), (0.022, XO1 + 0.018), (0.0, XO1 + 0.018)], 'prof', None, PAINT, n=14, lvl=1)
    q = F(1064, 456)
    rv(g, (XO1 + 0.019, q[1], q[0]), LEFT, 0.009)
    _boss(g, pv, XO0 - 0.01, XO1 + 0.024, 0.050, 0.0250)
    cylp(g, (HX, pv[1], pv[0]), (XO0, pv[1], pv[0]), 0.040, None, PAINT, n=16, caps=False)
    lathe_s(g, (0.0, pv[1], pv[0]), 'x', [(0.086, HX), (0.086, HX + 0.010), (0.056, HX + 0.022), (0.042, HX + 0.024)], 'prof', None, PAINT, n=18, sectors=3)
    nut_ring(g, (HX + 0.010, pv[1], pv[0]), LEFT, 0.070, 6, 0.015)
    _axles(g, (h3, h4))
    _castle(g, h3, XO1 - 0.002)
    lathe_o(g, (0.0, h4[1], h4[0]), 'x', [(0.040, XO1 + 0.019), (0.038, XO1 + 0.034), (0.028, XO1 + 0.040), (0.0, XO1 + 0.041)], 'prof', None, PAINT, n=16)
    nut(g, (XO1 + 0.040, h4[1], h4[0]), LEFT, 0.026, lvl=2)


def running_gear(g):
    """Bir yanın yürüyüş takımı (sol taraf geometrisi; sağ için çağıran Sc(-1,1,1) altında çağırır)."""
    pins, pitch = track_pins()
    track(g, TRACK_X, pins)
    for z in WHEELS_Z:
        road_wheel(g, z)
    ret_roller(g)
    sprocket(g, pitch)
    bogie_front(g)
    bogie_rear(g)


def wheels_of():
    """Yürüyüş takımının tekerleri (|x|, z, y, R): çamur kancası için."""
    w = [(TRACK_X, z, WHEEL_Y, WHEEL_R) for z in WHEELS_Z]
    return w + [(TRACK_X, ROLLER[0], ROLLER[1], ROLLER_R), (TRACK_X, SPROCKET[0], SPROCKET[1], 0.30)]


# ================================================================ gövde
def _side(g, poly, x, sx, z_off=0.0):
    """x sabit düzleminde çokgen yüz ((z, y) noktaları), dışa (sx yönüne) bakar."""
    flat(g, [poly], plane_M((x, 0, 0), (0, 0, 1), (0, 1, 0)), flip=sx > 0)


def _strip(g, x0, x1, a, b, out, col=None, cls=PAINT, pat=None, lvl=None):
    """x0…x1 eninde, (z, y) a'dan b'ye düz levha yüzü."""
    face(g, [(x0, a[1], a[0]), (x1, a[1], a[0]), (x1, b[1], b[0]), (x0, b[1], b[0])], out, col, cls, pat, lvl)


SL_D = Vector((0.0, 0.87 - ROOF_Y, -1.395 + 0.775))          # arka eğik levhanın aşağı yönü
SL_L = SL_D.length
SL_D = SL_D / SL_L
SL_N = Vector((0.0, -SL_D.z, SL_D.y))                         # dışa (yukarı ve geriye)
if SL_N.y < 0:
    SL_N = -SL_N


def slp(x, s, h=0.0):
    """Arka eğik levhada nokta: üst kenardan s kadar aşağıda, yüzeyden h dışarıda."""
    p = Vector((x, ROOF_Y, -0.775)) + SL_D * s + SL_N * h
    return (x, p.y, p.z)


def hull_body(g):
    _side(g, SIDE_L, HX, 1)
    _side(g, SIDE_R, -HX, -1)
    # Karın ve arka alt levhalar
    _strip(g, -HX, HX, (-0.86, 0.335), (2.06, 0.335), DOWN)
    _strip(g, -HX, HX, (2.06, 0.335), (2.10, 0.345), DOWN)
    for a, b in (((-0.93, 0.385), (-0.86, 0.335)), ((-1.06, 0.54), (-0.93, 0.385)), ((-1.17, 0.636), (-1.06, 0.54)), ((-1.395, 0.87), (-1.17, 0.636))):
        _strip(g, -HX, HX, a, b, (0, -0.6, -0.8))
    # Arka eğik levha
    _strip(g, -HX, HX, (-0.775, ROOF_Y), (-1.395, 0.87), SL_N)
    # Tavan: kutunun önü ve sağındaki şerit
    _strip(g, XB, HX, (BOX[3], ROOF_Y), (1.36, ROOF_Y), UP)
    _strip(g, -HX, XB, (BOX[3], ROOF_Y), (1.36, ROOF_Y), UP)
    _strip(g, -HX, BOX[0], (BOX[2], ROOF_Y), (BOX[3], ROOF_Y), UP)
    _strip(g, BOX[1] - 0.004, HX, (BOX[2], ROOF_Y), (BOX[3], ROOF_Y), UP)          # solda kutunun dibindeki 15 mm'lik pay
    # Sol ön: sürücü ön levhası ve eğik güverte; ortadaki perde
    _strip(g, XB, HX, (1.375, 1.139), (1.36, ROOF_Y), (0, 0.05, 1))
    _strip(g, XB, HX, (1.375, 1.139), (2.20, 0.845), (0, 1, 0.35))
    _side(g, [(1.375, 1.139), (2.20, 0.845), (2.198, 0.905), (2.165, 0.968), (2.10, 1.02), (1.40, 1.360), (1.36, ROOF_Y)], XB, 1)
    # Sağ ön: radyatör güvertesi (önde aşağı kıvrılır)
    deck = [(1.36, ROOF_Y), (1.40, 1.360), (2.10, 1.02), (2.165, 0.968), (2.198, 0.905), (2.20, 0.845)]
    bm = bmesh.new()
    R = [[bm.verts.new((x, y, z)) for x in (-HX, XB)] for (z, y) in deck]
    for i in range(len(R) - 1):
        f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
        f.normal_update()
        if f.normal.dot(Vector((0, 0.7, 0.7))) < 0:
            f.normal_flip()
    g.put(bm, None, PAINT)
    # Burun levhası (gövdeden 18 mm taşar, 12 mm kalın)
    slab(g, [(-0.733, 0.340, 2.099), (0.733, 0.340, 2.099), (0.733, 0.852, 2.2014), (-0.733, 0.852, 2.2014)], (0, -0.196, 0.980), 0.012)
    # Kutu dibindeki kaynak dikişi ve gövde yan kenarlarının dikişleri
    x0, x1, z0, z1, _ = BOX
    weld(g, [(x1 + 0.002, ROOF_Y - 0.002, z1), (x1 + 0.002, ROOF_Y - 0.002, z0)], r=0.0085)
    weld(g, [(x0, ROOF_Y + 0.004, z1 + 0.003), (x1, ROOF_Y + 0.004, z1 + 0.003)], r=0.0075)
    weld(g, [(x0, ROOF_Y + 0.003, z0 - 0.003), (x1, ROOF_Y + 0.003, z0 - 0.003)], r=0.0075)
    weld(g, [(x0 - 0.003, ROOF_Y + 0.004, z1), (x0 - 0.003, ROOF_Y + 0.004, z0)], r=0.0075)


def hull_rivets(g):
    """Perçinler T 1742'nin yan fotoğrafındaki yerlerinde (sol yan); sağ yanın görünen kısmı aynası."""
    X = HX
    tops = [1.291, 1.187, 1.085, 0.98, 0.878, 0.773, 0.683, 0.618, 0.516, 0.411, 0.306, 0.201, 0.096, -0.01, -0.118, -0.224, -0.33, -0.438, -0.545, -0.652, -0.755]
    rvs(g, [(X, 1.335, z) for z in tops], LEFT)
    big = [(1.10, 1.235), (1.03, 1.235), (1.10, 1.167), (1.03, 1.167)]
    for (z, y) in big:
        rv(g, (X, y, z), LEFT, 0.0135)
    pts = [(0.972, 1.247), (0.909, 1.235), (0.972, 1.202), (0.972, 1.158), (0.905, 1.067), (0.765, 1.239), (0.763, 1.067), (0.700, 1.249), (0.665, 1.249), (0.653, 1.172),
           (0.675, 1.144), (0.633, 1.093), (0.700, 1.02), (0.665, 1.02), (0.414, 1.138), (0.312, 1.084), (0.312, 1.055), (-0.433, 1.252), (-0.55, 1.254), (-0.435, 1.167),
           (-0.55, 1.167), (-0.425, 1.092), (-0.425, 1.064), (-0.99, 0.99), (-1.072, 0.992), (0.10, 1.00), (0.10, 0.97), (-0.12, 0.92), (0.45, 0.93)]
    for y in (1.248, 1.144, 1.038, 0.935, 0.838):
        pts += [(-0.748, y), (-0.775, y)]
    # Alt gövde: çift perçin sütunları (tekerlerin arkasında), karın kenarı
    for z in (1.70, 1.16, 0.62, 0.06, -0.52):
        for y in (0.80, 0.66, 0.50):
            pts += [(z, y), (z - 0.028, y)]
    pts += [(z, 0.365) for z in (1.95, 1.75, 1.55, 1.35, 1.15, 0.95, 0.75, 0.55, 0.35, 0.15, -0.05, -0.25, -0.45, -0.65, -0.82)]
    pts += [(1.46, 1.055), (1.62, 1.00), (1.78, 0.94), (1.96, 0.88)]
    rvs(g, [(X, y, z) for (z, y) in pts], LEFT)
    # Eğik arka kenar boyunca (yanda)
    edge = [(-0.846, 1.27), (-0.927, 1.205), (-1.012, 1.137), (-1.096, 1.070), (-1.18, 1.002), (-1.264, 0.935), (-1.346, 0.868)]
    rvs(g, [(X, y, z) for (z, y) in edge], LEFT)
    # Sağ yan: görünen kısımlar (kutunun altı kapalı kanalın üstünde kalır)
    rs = [(z, 1.335) for z in (-0.33, -0.438, -0.545, -0.652, -0.755)] + edge + [(-0.99, 0.99), (-1.072, 0.992), (-0.55, 0.95), (-0.35, 0.95), (-0.15, 0.95)]
    for y in (1.02, 0.935, 0.838):
        rs += [(-0.748, y), (-0.775, y)]
    for z in (1.70, 1.16, 0.62, 0.06, -0.52):
        for y in (0.80, 0.66, 0.50):
            rs += [(z, y), (z - 0.028, y)]
    rs += [(z, 0.365) for z in (1.95, 1.75, 1.55, 1.35, 1.15, 0.95, 0.75, 0.55, 0.35, 0.15, -0.05, -0.25, -0.45, -0.65, -0.82)]
    rvs(g, [(-X, y, z) for (z, y) in rs], RIGHT)
    # Sol yandaki yatay perçinli şerit (T 1742: numaranın altında)
    box(Drop(g, RIGHT), (X + 0.002, 1.200, 1.075), (0.004, 0.008, 0.17), None, PAINT, lvl=2)
    rv(g, (X + 0.003, 1.200, 1.158), LEFT, 0.008)
    rv(g, (X + 0.003, 1.200, 0.992), LEFT, 0.008)
    # Arka eğik levha: iki yan kenar, orta ve üst perçinleri
    for x in (0.690, -0.690):
        rvs(g, [slp(x, s) for s in (0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75)], SL_N)
    rvs(g, [slp(x, 0.035) for x in (0.56, 0.42, 0.28, 0.14, 0.0, -0.14, -0.28, -0.42, -0.56)], SL_N)
    rvs(g, [slp(0.02, s) for s in (0.13, 0.22, 0.30)], SL_N)
    rvs(g, [slp(x, 0.775) for x in (0.60, 0.49, 0.38, 0.27, 0.16, 0.05, -0.06, -0.17, -0.28, -0.39, -0.50, -0.61)], SL_N, r=0.0095)
    # Arka alt levha (geriye taşan): iki sıra
    n = Vector((0.0, -0.225, -0.234)).normalized()
    for (x) in (0.62, 0.50, 0.38, 0.26, 0.14, 0.02, -0.10, -0.22, -0.34, -0.46, -0.58):
        for t in (0.12, 0.85):
            rv(g, (x, 0.87 + (0.636 - 0.87) * t, -1.395 + 0.225 * t), n, 0.0085)
    for t in (0.35, 0.60):
        for x in (0.14, -0.10, -0.34):
            rv(g, (x, 0.87 + (0.636 - 0.87) * t, -1.395 + 0.225 * t), n, 0.0085)
    # Alt kenarda üst levhayla alt levhayı bağlayan cıvata uçları
    with g.lvl(2):
        for x in (0.55, 0.33, 0.11, -0.11, -0.33, -0.55):
            p = Vector(slp(x, SL_L - 0.004, 0.004))
            cylp(g, tuple(p), tuple(p + Vector((0, -0.02, -0.022))), 0.007, None, PAINT, n=6)


def nose(g):
    """Burun levhası: perçin sıraları (T 1742), iki çeki halkası yuvarlak beş cıvatalı plakada; alt kenarda köşebent."""
    n = Vector((0, -0.196, 0.980))

    def P(x, y, h=0.0):
        z = 2.099 + (y - 0.340) * 0.2
        return (x, y + n.y * h, z + n.z * h)
    pts = [(x, 0.805) for x in [-0.66 + 0.102 * k for k in range(14)]]
    pts += [(x, 0.375) for x in [-0.64 + 0.107 * k for k in range(13)]]
    pts += [(-0.085, y) for y in (0.75, 0.67, 0.56, 0.46)] + [(-0.112, y) for y in (0.71, 0.61, 0.51)]
    pts += [(x, 0.51) for x in (0.005, 0.16, 0.32, 0.475, -0.24, -0.40)]
    rvs(g, [P(*p) for p in pts], n, r=0.009)
    for sx in (1, -1):
        x = sx * 0.645
        M = Z.basis_m(n, UP)
        c = P(x, 0.665)
        with g.at(Tr(*c) @ M):
            lathe_s(g, (0, 0, 0), 'z', [(0.072, 0.0), (0.072, 0.008), (0.066, 0.011), (0.0, 0.011)], 'prof', None, PAINT, n=22, sectors=2)
            nut_ring(g, (0, 0, 0.011), FWD, 0.054, 5, 0.015, a0=0.3 if sx > 0 else 0.9)
            for s2 in (1, -1):
                box(Drop(g, BACK), (s2 * 0.020, 0.018, 0.024), (0.013, 0.044, 0.028), None, PAINT, bev=0.003, lvl=1)
            cylp(g, (-0.032, 0.018, 0.030), (0.032, 0.018, 0.030), 0.008, STEEL_C, STEEL, n=7, lvl=1)
            # Halka (zincir baklası biçiminde, aşağı sarkar)
            pts = []
            for k in range(13):
                a = 2 * math.pi * k / 12
                pts.append((0.030 * math.sin(a), 0.018 - 0.046 + 0.046 * math.cos(a), 0.034 + 0.012 * math.sin(a * 0.5)))
            tube(g, pts, 0.0095, None, PAINT, n=7, caps=False, lvl=1)
    # Üst kenar: eğik güverteye dönen köşebent ve vida sırası
    _strip(g, XB, 0.733, (2.175, 0.858), (2.2025, 0.853), (0, 1, 0.3), lvl=1)
    with g.lvl(2):
        for k in range(8):
            rv(g, (0.04 + 0.092 * k, 0.8615, 2.158), (0, 1, 0.356), 0.0075)


LIP_Z = 2.330                  # dış dudak burada başlar (önü hilal yanak)
HOOD_DARK = True               # başlığın dış yüzü kullanıcının ön görselindeki gibi koyu ve paslı; False: T 1742'nin fotoğrafındaki gibi gövde rengi (--boya yeter)
HOOD_Z = 2.346                 # ön başlığın perçin şeridi burada biter; ilerisi koyu dış yüz


def fender_sheet(g, P, x0, x1, t):
    """Çamurluk sacı: dış yüz ile dış kenarda 34 mm aşağı dönen dudak tek ağ (ayrı ağlarken orta görünüşün seyreltmesinde aralarından palet
    görünüyordu). Alt yüz yalnız yakın görünüşte: 4 mm altındaki koyu, paslı yüz seyreltmede üsttekinin önüne geçiyordu."""
    Q = []
    for i, q in enumerate(P):                 # dudağın başladığı yerde ek kesit
        if i and P[i - 1][0] > LIP_Z > q[0]:
            Q.append((LIP_Z, fender_y(LIP_Z)))
        Q.append(q)
    n = len(Q)
    nr = []
    for i in range(n):
        d = (Vector(Q[min(n - 1, i + 1)]) - Vector(Q[max(0, i - 1)])).normalized()
        nr.append(Vector((d.y, -d.x)))         # dışa: önde ileri, üstte yukarı (profil önden arkaya)
    for side in (1, -1):
        bm = bmesh.new()
        R, B = [], []
        for i in range(n):
            p = Vector(Q[i]) + nr[i] * (t / 2) * side
            R.append([bm.verts.new((x, p.y, p.x)) for x in (x0, x1)])
            B.append(bm.verts.new((x1, Q[i][1] - 0.034, Q[i][0])) if side > 0 and Q[i][0] <= LIP_Z else None)
        for i in range(n - 1):
            f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
            f.normal_update()
            m = (nr[i] + nr[i + 1]) * side
            if f.normal.dot(Vector((0.0, m.y, m.x))) < 0:
                f.normal_flip()
            if B[i] and B[i + 1]:
                f = bm.faces.new((R[i][1], B[i], B[i + 1], R[i + 1][1]))
                f.normal_update()
                if f.normal.x < 0:
                    f.normal_flip()
        g.put(bm, None, PAINT, lvl=None if side > 0 else 2)
    # Sacın kesik kenarı yalnız önde: dışta dudağa, içte eteğe kadar
    for x, sx, ze in ((x0, -1, 2.38), (x1, 1, LIP_Z)):
        bm = bmesh.new()
        R = []
        for i in range(n):
            if Q[i][0] < ze:
                break
            p0, p1 = Vector(Q[i]) + nr[i] * (t / 2), Vector(Q[i]) - nr[i] * (t / 2)
            R.append((bm.verts.new((x, p0.y, p0.x)), bm.verts.new((x, p1.y, p1.x))))
        for i in range(len(R) - 1):
            f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
            f.normal_update()
            if f.normal.x * sx < 0:
                f.normal_flip()
        g.put(bm, None, PAINT, lvl=1)


def fender(g, sx):
    """Çamurluk (sol geometri): düz sac, dış kenarda aşağı dönük dudak, önde aşağı kıvrılan başlık ve iç yanağı, arkada eğik
    paçalık; yanda gövdeye perçinli köşebent."""
    P = [(z, y) for (z, y) in FENDER]
    fender_sheet(g, P, HX, FENDER_X, FENDER_T)
    # Dış dudağın iç yüzü (dış yüzü üst sacla tek ağ); önde hilal yanağa kadar
    LP = [(LIP_Z, fender_y(LIP_Z))] + [q for q in P if q[0] < 2.3]
    bm = bmesh.new()
    R = [(bm.verts.new((FENDER_X - 0.004, y - 0.0018, z)), bm.verts.new((FENDER_X - 0.004, y - 0.034, z))) for (z, y) in LP]
    for i in range(len(R) - 1):
        f = bm.faces.new((R[i][0], R[i][1], R[i + 1][1], R[i + 1][0]))
        f.normal_update()
        if f.normal.x > 0:
            f.normal_flip()
    g.put(bm, None, PAINT, lvl=1)
    # Dudağın kıvrık kenarı (tel) ve başlığın ön kenarı
    tube(g, [(FENDER_X - 0.001, y - 0.034, z) for (z, y) in LP], 0.0045, None, PAINT, n=5, caps=False, lvl=1)
    tube(g, [(HX + 0.004, P[0][1], P[0][0]), (FENDER_X, P[0][1], P[0][0])], 0.0065, None, PAINT, n=6, lvl=1)
    # Başlığın hilal yanakları: levhanın 10-16 mm dışına taşan iki sac (T 1742, Puckapunyal aracı)
    arc_o = [(2.462, 0.644), (2.481, 0.654), (2.491, 0.690), (2.477, 0.744), (2.449, 0.792), (2.417, 0.827), (2.380, 0.851), (2.340, 0.861)]
    arc_i = [(2.318, 0.846), (2.326, 0.822), (2.362, 0.784), (2.396, 0.727), (2.414, 0.688), (2.426, 0.646)]
    for x in (FENDER_X - 0.0036, HX + 0.0060):
        prism(Split(g, 50), arc_o + arc_i, x - 0.002, x + 0.002, 'zy', None, PAINT)
    for (z, y) in ((2.352, 0.838), (2.386, 0.812)):
        rv(g, (FENDER_X - 0.0005, y, z), LEFT, 0.0085)
        rv(g, (HX + 0.0025, y, z), RIGHT, 0.0085)
    # İç yanağın altındaki etek: buruna kadar (alt kenarı geriye iner)
    apron = [(2.404, 0.7175), (2.151, 0.592), (2.2014, 0.852), (2.212, fender_y(2.212) + 0.0021), (2.356, 0.8385), (2.412, 0.7875), (2.420, 0.735)]
    for (x, sg) in ((HX + 0.0030, 1), (HX - 0.0005, -1)):
        flat(g, [apron], plane_M((x, 0, 0), (0, 0, 1), (0, 1, 0)), flip=sg > 0)
    if sx > 0:
        # Solda eğik güverte çamurluğun tepesinin altında kalıyor: aradaki hilal boşluğu kapatan iç levha
        dk = lambda z: 0.845 + (2.20 - z) * (1.139 - 0.845) / (2.20 - 1.375)
        W = [(1.815, fender_y(1.815)), (1.963, 0.990), (2.212, fender_y(2.212) + 0.0021), (2.2014, 0.852), (2.196, dk(2.196) - 0.003), (1.963, dk(1.963) - 0.003)]
        flat(g, [W], plane_M((HX - 0.0006, 0, 0), (0, 0, 1), (0, 1, 0)))
        flat(g, [W], plane_M((HX + 0.0012, 0, 0), (0, 0, 1), (0, 1, 0)), flip=True, lvl=2)
    # Başlığın ek yeri: enine perçin sırası; kırılma yerinde dudakta iki perçin
    hn = Vector((0.0, 0.393, 0.151)).normalized()        # kırılmadan önceki eğimin normali
    H4 = [Vector((x, fender_y(z), z)) + hn * 0.0052 for (x, z) in ((HX + 0.0085, 2.290), (FENDER_X - 0.0062, 2.290), (FENDER_X - 0.0062, HOOD_Z), (HX + 0.0085, HOOD_Z))]
    slab(g, [tuple(p) for p in H4], tuple(hn), 0.0034, lvl=1, drop=(tuple(-hn),))
    rvs(g, [tuple(Vector((x, fender_y(2.318), 2.318)) + hn * 0.0052) for x in (0.765, 0.820, 0.878, 0.936, 0.992)], tuple(hn), r=0.0080)
    rvs(g, [(FENDER_X, fender_y(z) - 0.016, z) for z in (1.985, 1.935)], LEFT, r=0.0080)
    # Arka paçalık: eğik levha, dış yanı üçgen
    A = [(HX + 0.012, 0.748, -1.004), (FENDER_X, 0.748, -1.004), (FENDER_X - 0.012, 0.600, -1.165), (HX + 0.030, 0.600, -1.165)]
    n = Vector((0.0, 0.161, -0.148)).normalized()
    slab(g, [tuple(Vector(p)) for p in A], tuple(n), 0.004)
    for s in (1, -1):
        x = FENDER_X - (0.0 if s > 0 else 0.004)
        flat(g, [[(-1.002, 0.748), (-0.955, 0.735), (-1.065, 0.610), (-1.163, 0.602)]], plane_M((x - 0.004, 0, 0), (0, 0, 1), (0, 1, 0)), flip=s > 0, lvl=1)
    rvs(g, [(x, 0.700, -1.0565) for x in (0.76, 0.86, 0.96)], tuple(n), r=0.007)
    for x in (0.800, 0.960):
        box(Drop(g, DOWN), (x, 0.7555, -0.985), (0.052, 0.006, 0.050), None, PAINT, bev=0.0015, lvl=1)
        cylp(g, (x - 0.030, 0.7545, -1.006), (x + 0.030, 0.7545, -1.006), 0.0065, None, PAINT, n=7, lvl=1)
        for dx in (-0.014, 0.014):
            rv(g, (x + dx, 0.7585, -0.982), UP, 0.005)
    # Gövde kenarındaki köşebent ve perçinleri
    zs = [1.70, 1.45, 1.20, 0.95, 0.70, 0.40, 0.10, -0.20, -0.50, -0.80]
    zk = 1.752 if sx > 0 else 1.955          # solda güverte daha önde köşebendin altına iner
    with g.lvl(1):
        sweep(Drop(g, RIGHT, DOWN, th=0.97), [Vector((HX, fender_y(z) + 0.0025, z)) for z in (zk, 1.151, 0.324, -0.243, -0.945)], [(0.0, 0.0), (0.0, 0.026), (-0.0035, 0.026), (-0.004, 0.004),
                                                                                                          (-0.026, 0.0035), (-0.026, 0.0)], None, PAINT, up=UP)
    if sx > 0:
        rvs(g, [(HX + 0.004, fender_y(z) + 0.016, z) for z in zs], LEFT, r=0.006)
    rvs(g, [(HX + 0.200, fender_y(z) + 0.002, z) for z in (1.151, 0.324, -0.243)], UP, r=0.007)
    rvs(g, [(HX + 0.290, fender_y(z) + 0.002, z) for z in (1.151, 0.324, -0.243)], UP, r=0.007)


def stay(g, z, yb, xt=None, w=0.038):
    """Çamurluk payandası (sol geometri): gövde yanından çamurluğun dış kenarına inen yassı çubuk, iki ucu kıvrık."""
    yf = fender_y(z)
    pts = [Vector((HX + 0.0035, yb + 0.05, z)), Vector((HX + 0.0045, yb, z)), Vector((FENDER_X - 0.045, yf + 0.006, z)), Vector((FENDER_X - 0.004, yf + 0.0045, z))]
    sweep(Split(g, 50), pts, [(-w / 2, -0.003), (w / 2, -0.003), (w / 2, 0.003), (-w / 2, 0.003)], None, PAINT, up=(1, 0.6, 0))
    nut(g, (HX + 0.006, yb + 0.030, z), LEFT, 0.014)
    nut(g, (FENDER_X - 0.022, yf + 0.0075, z), UP, 0.013)


# ---------------------------------------------------------------- sol ön: sürücü
def driver_front(g):
    """Sürücü ön levhası (gözetleme kapağı, kalkan biçimli menteşe plakaları), eğik güverte (iki enine kaburga, menteşeli kapak
    şeridi, iki kaldırma kancası), tavanda alçak kesik piramit başlık."""
    n = Vector((0, 0.068, 0.998))

    def F(x, y, h=0.0):
        z = 1.375 - (y - 1.139) * (0.015 / (ROOF_Y - 1.139))
        return (x, y + n.y * h, z + n.z * h)
    Mf = Z.basis_m(n, UP)
    # Gözetleme kapağı: üstten menteşeli kalın kapak, altında yarıklı levha
    with g.at(Tr(*F(0.22, 1.298)) @ Mf):
        box(Drop(g, BACK), (0, 0, 0.016), (0.215, 0.118, 0.032), None, PAINT, bev=0.007)
        for s in (1, -1):
            box(Drop(g, BACK), (s * 0.119, 0.018, 0.012), (0.024, 0.060, 0.024), None, PAINT, bev=0.004, lvl=1)
            nut(g, (s * 0.119, 0.030, 0.024), FWD, 0.012)
        with g.lvl(1):
            hinge(g, (0, 0.062, 0.018), 'x', 0.009, 0.20, knuckles=4)
            box(Drop(g, BACK), (0, -0.012, 0.0325), (0.120, 0.009, 0.003), WIN_C, BLACK)
        box(Drop(g, BACK), (0, -0.090, 0.004), (0.205, 0.045, 0.008), None, PAINT, bev=0.002, lvl=1)
        with g.lvl(2):
            box(Drop(g, BACK), (0, -0.088, 0.0085), (0.135, 0.007, 0.002), WIN_C, BLACK)
            for s in (1, -1):
                rv(g, (s * 0.088, -0.090, 0.008), FWD, 0.006)
    for x in (0.045, 0.575):
        poly = [(-0.046, 0.050), (0.046, 0.050), (0.046, 0.006), (0.0, -0.056), (-0.046, 0.006)]
        with g.at(Tr(*F(x, 1.292)) @ Mf):
            prism(Drop(g, BACK), poly, 0.0, 0.008, 'xy', None, PAINT, bev=0.002, lvl=1)
            for (px, py) in ((-0.028, 0.032), (0.028, 0.032), (0.0, -0.030)):
                rv(g, (px, py, 0.008), FWD, 0.008)
    rvs(g, [F(x, 1.165) for x in (0.06, 0.38, 0.50, 0.66)] + [F(x, 1.245) for x in (0.40, 0.68)] + [F(0.40, 1.335), F(0.685, 1.325), F(0.685, 1.175)], n)
    # Sol dış kenarda üçgen köşe takviyesi
    with g.lvl(1):
        prism(Drop(g, RIGHT), [(1.380, 1.140), (1.560, 1.075), (1.380, 1.300)], HX, HX + 0.006, 'zy', None, PAINT)
    rvs(g, [(HX + 0.006, 1.255, 1.395), (HX + 0.006, 1.175, 1.405), (HX + 0.006, 1.125, 1.475)], LEFT, r=0.0075)
    # Eğik güverte
    d = Vector((0, 0.845 - 1.139, 2.20 - 1.375)).normalized()
    nn = Vector((0, d.z, -d.y))
    Md = Matrix.Identity(4)
    for r_ in range(3):
        Md[r_][0], Md[r_][1], Md[r_][2] = (1, 0, 0)[r_], (-d)[r_], nn[r_]       # x yana, y yukarı (geriye), z dışa

    def D(x, s, h=0.0):
        p = Vector((x, 1.139, 1.375)) + d * s + nn * h
        return tuple(p)
    Lg = (Vector((0, 0.845, 2.20)) - Vector((0, 1.139, 1.375))).length
    for s in (0.045, 0.165, 0.285):
        with g.at(Tr(*D(0.355, s)) @ Md):
            hexa(Drop(Split(g, 40), BACK), [(-0.355, -0.022, 0), (0.352, -0.022, 0), (0.352, 0.022, 0), (-0.355, 0.022, 0), (-0.350, -0.008, 0.020), (0.345, -0.008, 0.020),
                                          (0.345, 0.012, 0.020), (-0.350, 0.012, 0.020)], None, PAINT)
    # Menteşeli geniş kapak (alt yarı)
    with g.at(Tr(*D(0.350, 0.455)) @ Md):
        box(Drop(Split(g, 50), BACK), (0, 0, 0.004), (0.660, 0.180, 0.008), None, PAINT, bev=0.002)
        for x in (-0.22, 0.22):
            box(Drop(g, BACK), (x, 0.078, 0.012), (0.080, 0.036, 0.010), None, PAINT, bev=0.003, lvl=1)
            with g.lvl(1):
                hinge(g, (x, 0.093, 0.013), 'x', 0.008, 0.085, knuckles=3)
            for dx in (-0.026, 0.026):
                rv(g, (x + dx, 0.073, 0.017), FWD, 0.006)
        rvs(g, [(x, -0.078, 0.008) for x in (-0.30, -0.18, -0.06, 0.06, 0.18, 0.30)], FWD, r=0.0075)
    for x in (0.030, 0.668):
        with g.at(Tr(*D(x, Lg - 0.20)) @ Md):       # kaldırma kancaları: kıvrık yassı çubuk
            pts = [Vector((0, 0.055, 0.004)), Vector((0, 0.030, 0.006)), Vector((0, 0.022, 0.034)), Vector((0, 0.002, 0.046)), Vector((0, -0.018, 0.034)), Vector((0, -0.024, 0.010))]
            sweep(Split(g, 60), pts, [(-0.015, -0.0035), (0.015, -0.0035), (0.015, 0.0035), (-0.015, 0.0035)], None, PAINT, up=(0, 0, 1), lvl=1)
            nut(g, (0, 0.046, 0.007), FWD, 0.013)
    # Tavandaki sürücü başlığı
    y0 = ROOF_Y
    A = [(0.030, y0, 1.330), (0.650, y0, 1.330), (0.650, y0, 0.745), (0.030, y0, 0.745)]
    B = [(0.120, y0 + 0.062, 1.215), (0.560, y0 + 0.062, 1.215), (0.560, y0 + 0.062, 0.810), (0.120, y0 + 0.062, 0.810)]
    loft(Split(g, 25), A, B, None, PAINT, caps=(False, True))
    weld(g, [(A[0][0], y0 + 0.002, A[0][2]), (A[1][0], y0 + 0.002, A[1][2]), (A[2][0], y0 + 0.002, A[2][2]), (A[3][0], y0 + 0.002, A[3][2]), (A[0][0], y0 + 0.002, A[0][2])], r=0.005)
    # Tavan kapağının çizgisi: iki yarım kapak menteşesi ve tutamağı
    with g.lvl(1):
        hinge(g, (0.095, y0 + 0.040, 1.010), 'z', 0.009, 0.16, knuckles=4)
        hinge(g, (0.585, y0 + 0.040, 1.010), 'z', 0.009, 0.16, knuckles=4)
    u_handle(g, (0.340, y0 + 0.061, 1.140), LEFT, UP, 0.10, 0.026, r=0.006)
    # Tavan perçinleri
    rvs(g, [(x, y0, 1.345) for x in (0.06, 0.17, 0.28, 0.39, 0.50, 0.61, 0.69)] + [(0.690, y0, z) for z in (1.24, 1.12, 1.00, 0.88, 0.76)], UP)
    rvs(g, [(-0.045, y0, z) for z in (1.32, 1.20, 1.08, 0.96, 0.84, 0.74)], UP)


# ---------------------------------------------------------------- sağ ön: radyatör
LV_N = Vector((0, 0.910, 0.414)).normalized()       # panjur üst yüzünün normali (≈24,5° eğik)


def louvre(g, a, b, xo, xi_top, xi_bot, t=0.060):
    """Panjur kutusu: üst yüz (z, y) a'dan (üst uç) b'ye (alt uç), dış kenar xo, iç kenar yukarıda xi_top, aşağıda xi_bot."""
    a3, b3 = Vector((0, a[1], a[0])), Vector((0, b[1], b[0]))
    n = Vector((0, b3.z - a3.z, -(b3.y - a3.y))).normalized()
    top = [Vector((xo, a3.y, a3.z)), Vector((xi_top, a3.y, a3.z)), Vector((xi_bot, b3.y, b3.z)), Vector((xo, b3.y, b3.z))]
    bot = [p - n * t for p in top]
    hexa(Split(g, 40), [tuple(p) for p in top] + [tuple(p) for p in bot], None, PAINT)
    # Üst yüzde 6 mm çıkık levha (kenarında perçin payı)
    ins = 0.0
    cen = sum(top, Vector()) / 4
    # Yan kenarlarda perçin sıraları (iç eğik yan, alt uç, dış yan)
    L = (b3 - a3).length
    for (p, q, m) in ((top[1], top[2], 5), (top[2], top[3], 7), (top[0], top[3], 5)):
        w = (q - p).normalized()
        out = w.cross(n)
        if out.dot(cen - p) > 0:
            out = -out
        for k in range(m):
            c = p.lerp(q, (k + 0.5) / m) - n * (t * 0.5)
            rv(g, tuple(c + out * 0.0005), tuple(out), 0.008)
    return n, top


def radiator(g):
    """Sağ ön: iki parça panjur kutusu (altında koyu radyatör çekirdeği), güvertenin önündeki yarık ve tutamağı, üst uçtaki şerit ve
    üçgen payanda, tavana uzanan kavisli kol, dikiz aynası."""
    au, bu = (1.506, 1.378), (1.872, 1.238)
    al, bl = (1.918, 1.206), (2.247, 1.042)
    # Panjurların altındaki koyu gövde (radyatör)
    core = [(1.47, 1.330), (1.52, 1.318), (1.86, 1.178), (1.93, 1.148), (2.16, 1.034), (2.10, 1.018), (1.44, 1.338)]
    prism(Split(g, 40), core, -0.690, -0.215, 'zy', DARK_C, EARTH)
    n, top = louvre(g, au, bu, -0.790, -0.117, -0.220)
    louvre(g, al, bl, -0.770, -0.233, -0.410)
    # Üst uçta dik şerit (kapağın dayaması) ve üçgen payanda
    box(Split(g, 50), (-0.440, 1.392, 1.487), (0.620, 0.052, 0.006), None, PAINT)
    rvs(g, [(x, 1.390, 1.490) for x in (-0.72, -0.60, -0.48, -0.36, -0.24, -0.16)], FWD, r=0.0075)
    with g.lvl(1):
        prism(g, [(1.490, 1.414), (1.490, 1.372), (1.600, 1.340)], -0.352, -0.344, 'zy', None, PAINT)
        # Kapak kenet kolu: panjurun ortasında menteşe
        with g.at(Tr(-0.500, 1.2195, 1.930)):
            box(g, (0, 0, 0), (0.090, 0.012, 0.050), None, PAINT, bev=0.003, M=Rx(math.radians(24.5)))
    # Kavisli kol: tavandan panjurun üst ucuna, dik duran hilal levha (T 1742, Duxford aracı)
    top_ = [(1.120, 1.388), (1.170, 1.424), (1.230, 1.460), (1.300, 1.482), (1.375, 1.484), (1.450, 1.466), (1.525, 1.436), (1.590, 1.410), (1.628, 1.398)]
    bot_ = [(1.624, 1.376), (1.575, 1.384), (1.510, 1.400), (1.440, 1.422), (1.370, 1.434), (1.300, 1.430), (1.235, 1.410), (1.180, 1.384), (1.140, 1.366)]
    prism(Split(g, 50), top_ + bot_, -0.4445, -0.4355, 'zy', None, PAINT)
    with g.lvl(1):       # kolun kaydığı yarıklı kızak (tavanda dik lama)
        prism(Split(g, 50), [(0.790, 1.374), (0.800, 1.410), (1.140, 1.410), (1.150, 1.374)], -0.462, -0.455, 'zy', None, PAINT)
        for sx_ in (1, -1):
            xx = -0.4585 + sx_ * 0.0040
            flat(g, [rrect(0.835, 1.3895, 1.105, 1.3995, 0.0045, 2)], plane_M((xx, 0, 0), (0, 0, 1), (0, 1, 0)), flip=sx_ > 0, col=DARK_C, cls=EARTH, lvl=2)
        for z in (0.800, 1.140):
            box(Drop(g, DOWN), (-0.474, 1.377, z), (0.034, 0.006, 0.030), None, PAINT)
            rv(g, (-0.480, 1.380, z), UP, 0.006)
    with g.lvl(1):
        box(Drop(g, DOWN), (-0.440, ROOF_Y + 0.014, 1.125), (0.050, 0.028, 0.060), None, PAINT, bev=0.004)
        cylp(g, (-0.460, ROOF_Y + 0.016, 1.130), (-0.420, ROOF_Y + 0.016, 1.130), 0.008, STEEL_C, STEEL, n=8)
        cylp(g, (-0.460, 1.392, 1.612), (-0.420, 1.392, 1.612), 0.008, STEEL_C, STEEL, n=8)
    # Güvertenin önündeki yarık (hava girişi): koyu iç, üstünde tutamak çubuğu, alt köşelerde iki büyük cıvata
    y = 0.940
    dz = Vector((0, -0.57, 0.82))
    with g.at(plane_M((-0.385, 0.997, 2.136), LEFT, (0, 0.0634, -0.0438))):
        pass
    p0, p1 = Vector((0, 1.02, 2.10)), Vector((0, 0.968, 2.165))
    nn = Vector((0, 0.065, 0.052)).normalized()
    c = p0.lerp(p1, 0.55) + nn * 0.0012
    up = (p0 - p1).normalized()
    with g.at(Tr(-0.385, c.y, c.z) @ Z.basis_m(nn, up)):
        prism(Drop(g, BACK), rrect(-0.215, -0.016, 0.215, 0.017, 0.014, 3), 0.0, 0.0015, 'xy', DARK_C, EARTH, lvl=1)
        torus_pts = [Vector((-0.095, 0.028, 0.002)), Vector((-0.080, 0.030, 0.020)), Vector((0.080, 0.030, 0.020)), Vector((0.095, 0.028, 0.002))]
        tube(g, torus_pts, 0.0065, None, PAINT, n=6, lvl=1)
    for x in (-0.668, -0.055):
        with g.lvl(1):
            nut(g, (x, 0.905, 2.199), (0, 0.25, 0.97), 0.026, washer=True, lvl=1)
    rvs(g, [(x, 1.0 - 0.0, 2.127 + 0.0) for x in (-0.66, -0.10)], tuple(nn), r=0.0075)
    # Orta perdenin üst kenar şeridi
    with g.lvl(1):
        sweep(g, [Vector((XB - 0.002, 1.362, 1.400)), Vector((XB - 0.002, 1.022, 2.100)), Vector((XB - 0.002, 0.968, 2.168)), Vector((XB - 0.002, 0.862, 2.203))],
              [(-0.020, 0.0), (0.006, 0.0), (0.006, 0.005), (-0.020, 0.005)], None, PAINT, up=UP)
    rvs(g, [(XB + 0.0005, 1.330 - 0.486 * (z - 1.42), z) for z in (1.45, 1.56, 1.67, 1.78, 1.89, 2.00)], LEFT, r=0.0075)
    # Dikiz aynası: panjur üstünde ayaklı, kırık boyunlu çubuk (T 1742, T 1728)
    m0 = Vector((-0.500, 1.142, 2.075))
    box(g, tuple(m0), (0.115, 0.012, 0.034), None, PAINT, bev=0.003, M=Rx(math.radians(26)), lvl=1)
    for dx in (-0.045, 0.045):
        cylp(g, tuple(m0 + Vector((dx, 0.004, 0.0))), tuple(m0 + Vector((dx, 0.030, 0.012))), 0.007, STEEL_C, STEEL, n=6, lvl=2)
    pts = [m0 + Vector((0.0, 0.004, 0.0)), m0 + Vector((0.0, 0.060, 0.012)), m0 + Vector((0.050, 0.150, -0.030)), m0 + Vector((0.050, 0.170, -0.034)), m0 + Vector((0.050, 0.345, -0.034))]
    tube(g, pts, 0.0065, None, PAINT, n=7, lvl=1)
    mc = m0 + Vector((0.082, 0.262, -0.026))
    box(g, tuple(mc), (0.090, 0.078, 0.014), None, PAINT, bev=0.004, lvl=1)
    box(Drop(g, FWD), (mc.x, mc.y, mc.z - 0.0078), (0.078, 0.066, 0.002), 0x8C98A0, GLASS, lvl=1)
    # Sağ tavan: radyatör üstü kapak levhası, menteşe çubuğu
    with g.lvl(1):
        box(Drop(Split(g, 50), DOWN), (-0.380, ROOF_Y + 0.004, 0.960), (0.600, 0.008, 0.420), None, PAINT, bev=0.002)
        cylp(g, (-0.660, ROOF_Y + 0.010, 1.205), (-0.100, ROOF_Y + 0.010, 1.205), 0.0075, None, PAINT, n=7)
        for x in (-0.60, -0.38, -0.16):
            box(Drop(g, DOWN), (x, ROOF_Y + 0.010, 1.195), (0.050, 0.014, 0.050), None, PAINT, bev=0.003)
    rvs(g, [(x, ROOF_Y + 0.008, 0.770) for x in (-0.64, -0.51, -0.38, -0.25, -0.12)] + [(x, ROOF_Y, 1.300) for x in (-0.66, -0.55, -0.33, -0.22, -0.11)], UP)
    rvs(g, [(x, ROOF_Y + 0.008, z) for x in (-0.665, -0.095) for z in (0.86, 0.96, 1.06)], UP)


def lamp_box(g, x0, x1, y0, y1, z0, z1, hood, sx, lens_r=0.047):
    """Kutulu far (sx yanında): dik kutu ve öne doğru daralan ağız (üstü eğik, dış yanı içe kırık); içinde yuvarlak lamba.
    x0 gövde yüzü, x1 dış yüz (mutlak değer)."""
    with g.at(Sc(sx, 1, 1)):
        t = 0.004
        z2, x2, y2, y3 = z1 + hood, x1 - 0.022, y1 - 0.044, y0 + 0.006
        R = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]                 # gövdenin kesiti
        F = [(x2, y3), (x2, y2), (x0, y2), (x0, y3)]                 # ağzın kesiti
        for (i, o1, o2) in ((0, (1, 0, 0), (1, 0, 0.25)), (1, (0, 1, 0), (0, 1, 0.5)), (3, (0, -1, 0), (0, -1, 0.05))):
            p, q = R[i], R[(i + 1) % 4]
            u, v = F[i], F[(i + 1) % 4]
            face(g, [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)], o1)
            face(g, [(p[0], p[1], z1), (q[0], q[1], z1), (v[0], v[1], z2), (u[0], u[1], z2)], o2)
        face(g, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], BACK)
        # Ağzın çerçevesi ve içi
        I = [(x2 - t, y3 + t), (x2 - t, y2 - t), (x0 + t, y2 - t), (x0 + t, y3 + t)]
        B = [(x1 - t, y0 + t), (x1 - t, y1 - t), (x0 + t, y1 - t), (x0 + t, y0 + t)]
        zb = z1 - 0.045
        for i in range(4):
            j = (i + 1) % 4
            face(g, [(F[i][0], F[i][1], z2), (F[j][0], F[j][1], z2), (I[j][0], I[j][1], z2), (I[i][0], I[i][1], z2)], FWD)
            m = Vector(((x0 + x1) / 2 - (B[i][0] + B[j][0]) / 2, (y0 + y1) / 2 - (B[i][1] + B[j][1]) / 2, 0))
            face(g, [(I[i][0], I[i][1], z2), (I[j][0], I[j][1], z2), (B[j][0], B[j][1], zb), (B[i][0], B[i][1], zb)], tuple(m), 0x3C3D2E, PAINT, lvl=1)
        face(g, [(x0 + t, y0 + t, zb), (x1 - t, y0 + t, zb), (x1 - t, y1 - t, zb), (x0 + t, y1 - t, zb)], FWD, 0x2C2D22, PAINT)
        c = ((x0 + x2) / 2 + 0.001, (y3 + y2) / 2 + 0.001, z2 - 0.032)
        lathe_o(g, c, 'z', [(0.026, -0.075), (0.036, -0.055), (lens_r, -0.016), (lens_r + 0.004, 0.0), (lens_r + 0.004, 0.010)], 'prof', None, PAINT, n=18, lvl=1)
        lathe_o(g, c, 'z', [(lens_r + 0.004, 0.010), (lens_r - 0.003, 0.013), (lens_r - 0.004, 0.006)], 'prof', BRIGHT_C, BRIGHT, n=18, lvl=1)
        lathe_o(g, c, 'z', [(lens_r - 0.004, 0.006), (lens_r * 0.5, 0.012), (0.0, 0.014)], 'prof', LENS_C, GLASS, n=18)
        rvs(g, [(x1, y1 - 0.016, z0 + 0.02), (x1, y0 + 0.016, z0 + 0.02), (x1, y1 - 0.016, z1 - 0.02), (x1, y0 + 0.016, z1 - 0.02)], LEFT, r=0.006)
        # Kırık yanın ön üst köşesindeki takviye kulağı
        nn = Vector((hood, 0, x1 - x2)).normalized()
        for (k, dy) in ((0.72, 0.62), (0.72, 0.30)):
            rv(g, (x1 + (x2 - x1) * k + nn.x * 0.0005, y3 + (y2 - y3) * dy, z1 + hood * k + nn.z * 0.0005), tuple(nn), 0.006)


def chain(g, pts, wire=0.0046, link=0.027, col=LINK_C, lvl=2):
    """Zincir: çizgi boyunca birbirine dik geçen yassı baklalar. Kesit baklava: her yanı tek UV adası; yatık baklanın yalnız üstü."""
    P = [Vector(p) for p in pts]
    seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]
    total = sum(seg)
    step = link * 0.70
    n = max(2, int(total / step))
    m = 8
    for k in range(n):
        s = (k + 0.5) * total / n
        i, acc = 0, 0.0
        while i < len(seg) - 1 and acc + seg[i] < s:
            acc += seg[i]
            i += 1
        c = P[i].lerp(P[i + 1], (s - acc) / max(seg[i], 1e-9))
        d = (P[i + 1] - P[i]).normalized()
        up = Vector((0, 1, 0))
        up = (up - d * up.dot(d)).normalized()
        nn = up if k % 2 == 0 else d.cross(up)
        sd = d.cross(nn)
        for sg in ((1,) if k % 2 == 0 else (1, -1)):
            bm = bmesh.new()
            R = []
            for (off, h) in ((wire, 0.0), (0.0, wire * 0.95), (-wire, 0.0)):
                R.append([bm.verts.new(c + d * ((link * 0.40 + off) * math.cos(2 * math.pi * j / m)) + sd * ((link * 0.20 + off) * math.sin(2 * math.pi * j / m)) + nn * (sg * h))
                          for j in range(m)])
            for q in range(2):
                for j in range(m):
                    f = bm.faces.new((R[q][j], R[q][(j + 1) % m], R[q + 1][(j + 1) % m], R[q + 1][j]))
                    f.normal_update()
                    if f.normal.dot(nn) * sg < 0:
                        f.normal_flip()
            g.put(bm, col, STEEL, lvl=lvl)


# ---------------------------------------------------------------- sol yan: takımlar
def left_side(g):
    """Sol yan: kutulu far, bronz yangın söndürücü, siyah boru, zincirli kriko, kürek, üç payanda."""
    lamp_box(g, HX, 0.862, 1.150, 1.318, 1.154, 1.392, 0.086, 1)
    # Yangın söndürücü: iki kelepçeli bronz silindir (çamurluğun önünde, gövdeye bitişik)
    y, x = 1.035, 0.800
    lathe_o(g, (x, y - 0.012, 1.575), 'z', [(0.0, -0.008), (0.028, -0.004), (0.040, 0.010), (0.040, 0.262), (0.034, 0.276), (0.016, 0.284), (0.016, 0.304)], 'prof', BRONZE_C, PAINT,
            n=18)
    M = Rx(math.radians(4.0))
    with g.lvl(1):
        cylp(g, (x, y - 0.012, 1.878), (x, y - 0.012, 1.902), 0.022, 0x6A5334, PAINT, n=10)
        cylp(g, (x - 0.030, y - 0.012, 1.893), (x + 0.030, y - 0.012, 1.893), 0.006, 0x6A5334, PAINT, n=6)
        for z in (1.640, 1.780):
            torus(g, (x, y - 0.012, z), 'z', 0.0425, 0.0035, None, PAINT, n=18, m=5)
            box(g, (x, (fender_y(z) + y - 0.050) / 2, z), (0.045, y - 0.050 - fender_y(z) + 0.004, 0.022), None, PAINT, bev=0.002)
    # Siyah boru (çamurluğun dış yanı boyunca; arka ucu kıvrılıp gövdeye döner)
    yb = 0.985
    pts = [(0.948, yb + 0.020, 1.835), (0.948, yb + 0.012, 1.560), (0.948, yb - 0.004, 1.180), (0.944, yb - 0.008, 1.090), (0.925, yb - 0.006, 1.040), (0.890, yb - 0.004, 1.015),
           (0.840, yb - 0.004, 1.000), (0.790, yb + 0.010, 0.990)]
    tube(g, pts, 0.0215, 0x232321, RUBBER, n=10, caps=True)
    with g.lvl(1):
        for (z, dy) in ((1.845, 0.020), (1.500, 0.010), (1.150, -0.005)):
            cyl(g, (0.948, yb + dy, z), 0.0265, 0.030, 'z', 0x34342E, BLACK, n=12)
        for z in (1.660, 1.250):
            box(g, (0.948, fender_y(z) + 0.012, z), (0.060, 0.022, 0.026), None, PAINT, bev=0.003)
            torus(g, (0.948, yb + (0.015 if z > 1.5 else 0.0), z), 'z', 0.0235, 0.003, None, PAINT, n=12, m=4)
    # Payandalar
    for z in (1.118, 0.104, -0.955):
        stay(g, z, 1.035 if z > 0.5 else (0.965 if z > -0.5 else 0.905))
    jack_tool(g)
    # Kürek: sap öne, ağız arkada, çamurluğun üstünde
    zf = lambda z: fender_y(z) + 0.022
    cylp(g, (0.955, zf(-0.045) + 0.004, -0.045), (0.955, zf(-0.60) + 0.012, -0.60), 0.0145, WOOD2_C, WOOD, n=9)
    with g.lvl(1):
        cylp(g, (0.955, zf(-0.02) + 0.004, -0.020), (0.955, zf(-0.10) + 0.004, -0.100), 0.0175, 0x26251F, BLACK, n=9)
        cylp(g, (0.955, zf(-0.52) + 0.011, -0.520), (0.955, zf(-0.70) + 0.012, -0.700), 0.0185, 0x26251F, BLACK, n=9, r2=0.013)
        cylp(g, (0.905, zf(0.02) + 0.004, 0.018), (1.005, zf(0.02) + 0.004, 0.018), 0.012, WOOD2_C, WOOD, n=8)
        cylp(g, (0.955, zf(0.0) + 0.004, 0.018), (0.955, zf(0.0) + 0.004, -0.03), 0.010, 0x26251F, BLACK, n=8)
        for z in (-0.18, -0.46):
            box(g, (0.955, fender_y(z) + 0.012, z), (0.055, 0.026, 0.022), None, PAINT, bev=0.003)
            torus(g, (0.955, zf(z) + 0.008, z), 'z', 0.0165, 0.003, None, PAINT, n=12, m=4)
    # Ağız: ortası çukur, kenarı kıvrık sac
    for (s, off) in ((1, 0.0), (-1, -0.004)):
        bm = bmesh.new()
        rows = []
        for (z, w, dip) in ((-0.690, 0.036, 0.004), (-0.725, 0.088, 0.012), (-0.800, 0.100, 0.020), (-0.880, 0.098, 0.018), (-0.940, 0.070, 0.010), (-0.965, 0.024, 0.004)):
            rows.append([bm.verts.new((0.945 + w * u, fender_y(z) + 0.030 - dip * (1 - (abs(u)) ** 1.5) + off, z)) for u in (-1, -0.5, 0, 0.5, 1)])
        for i in range(len(rows) - 1):
            for k in range(4):
                f = bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
                f.normal_update()
                if f.normal.y * s < 0:
                    f.normal_flip()
        g.put(bm, 0x2B2A25, BLACK, lvl=None if s > 0 else 1)
    # Gövde yanındaki küçük kanca ve halkalar
    with g.lvl(2):
        for z in (0.40, 0.83):
            tube(g, [(HX, 1.02, z), (HX + 0.030, 1.025, z), (HX + 0.040, 1.050, z), (HX + 0.034, 1.066, z)], 0.0055, None, PAINT, n=6)


def jack_tool(g):
    """Vidalı kriko: yamuk ayaklı döküm gövde, başlık, vida, çevresine dolanmış zincir (çamurluğun üstünde, z ≈ 0,6)."""
    z0, x = 0.610, 0.880
    yf = fender_y(z0) + 0.004
    # Ayak ve A biçimli çerçeve
    boxr(Drop(Split(g, 50), DOWN), x - 0.075, x + 0.075, yf, yf + 0.016, z0 - 0.165, z0 + 0.165, 0x3A3B2E, PAINT, bev=0.003)
    for dx in (-0.040, 0.040):
        poly = [(-0.140, 0.014), (-0.108, 0.014), (-0.022, 0.082), (0.022, 0.082), (0.108, 0.014), (0.140, 0.014), (0.040, 0.112), (-0.040, 0.112)]
        prism(Split(g, 50), [(z0 + a, yf + b) for (a, b) in poly], x + dx - 0.008, x + dx + 0.008, 'zy', 0x3A3B2E, PAINT)
    cylp(g, (x - 0.052, yf + 0.090, z0), (x + 0.060, yf + 0.090, z0), 0.030, 0x34352A, PAINT, n=14)
    with g.lvl(1):
        cylp(g, (x + 0.060, yf + 0.090, z0), (x + 0.074, yf + 0.090, z0), 0.017, STEEL_C, STEEL, n=8)
        cylp(g, (x, yf + 0.095, z0), (x, yf + 0.165, z0), 0.026, 0x34352A, PAINT, n=14)
        cylp(g, (x, yf + 0.160, z0), (x, yf + 0.205, z0), 0.017, BRIGHT_C, BRIGHT, n=12, pat=P_THREAD)
        box(g, (x, yf + 0.222, z0), (0.070, 0.036, 0.090), 0x34352A, PAINT, bev=0.006)
        box(g, (x, yf + 0.247, z0), (0.056, 0.016, 0.076), 0x34352A, PAINT, bev=0.004)
        # Kelepçe köşebentleri
        for s in (-1, 1):
            box(g, (x, yf + 0.010, z0 + s * 0.172), (0.050, 0.030, 0.018), None, PAINT, bev=0.003)
    # Zincir: ayağın çevresinde gevşek üç tur ve sarkan uç
    for (r0, dy, ph, ext) in ((0.148, 0.030, 0.0, 1.0), (0.128, 0.050, 0.9, 1.0), (0.108, 0.070, 2.1, 0.8)):
        pts = []
        m = 26
        for k in range(int(m * ext) + 1):
            a = ph + 2 * math.pi * k / m
            wob = 0.010 * math.sin(3 * a + ph) + 0.006 * math.sin(7 * a)
            pts.append((x + (0.088 + wob * 0.5) * math.sin(a), yf + dy + 0.010 * math.sin(2 * a + ph) - 0.012 * abs(math.cos(a)), z0 + (r0 + wob) * math.cos(a)))
        chain(g, pts)


# ---------------------------------------------------------------- sağ yan: kanal, susturucu
def right_side(g):
    """Sağ yan: kutulu far, altında öne inen kavisli örtü, perçinli hava çıkış kanalı, susturucu (sac altlık, kelepçeler), kutu
    dibindeki perçinli şerit, çamurlukta uzun kol."""
    lamp_box(g, HX, 0.862, 1.148, 1.308, 1.487, 1.600, 0.084, -1)
    # Kavisli örtü (koni): far kutusunun altından burna
    A = [(-0.655, 1.262), (-0.712, 1.259), (-0.768, 1.246), (-0.820, 1.222), (-0.864, 1.190), (-0.897, 1.150), (-0.915, 1.108), (-0.918, 1.078)]
    B = [(-0.655, 0.905), (-0.680, 0.903), (-0.703, 0.899), (-0.724, 0.893), (-0.742, 0.886), (-0.757, 0.878), (-0.767, 0.870), (-0.770, 0.864)]
    zA, zB = 1.470, 2.215
    cols = 5
    ROWS = []
    for (s, off) in ((1, 0.0), (-1, 0.0040)):
        bm = bmesh.new()
        rows = []
        KEEP = []
        for i in range(cols + 1):
            t = i / cols
            row = []
            for (a, b) in zip(A, B):
                px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                nx, ny = -0.35 - 0.45 * (abs(px) - 0.655) / 0.27, 0.9
                L = math.hypot(nx, ny)
                row.append(bm.verts.new((px - nx / L * off, py - ny / L * off, zA + (zB - zA) * t)))
            rows.append(row)
            KEEP.append([v.co.copy() for v in row])
        for i in range(cols):
            for k in range(len(A) - 1):
                f = bm.faces.new((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]))
                f.normal_update()
                if f.normal.y * s < 0:
                    f.normal_flip()
        g.put(bm, None, PAINT, lvl=None if s > 0 else 1)
        ROWS.append([[tuple(v) for v in r] for r in KEEP])
    # Sacın açık arka ağzı ve dış kenarı: et kalınlığı
    (O, I) = ROWS
    bm = bmesh.new()
    for k in range(len(A) - 1):
        _quad(bm, [O[0][k], O[0][k + 1], I[0][k + 1], I[0][k]], (0, 0, -1))
    for i in range(cols):
        _quad(bm, [O[i][-1], O[i + 1][-1], I[i + 1][-1], I[i][-1]], (-0.4, -1, 0))
    g.put(bm, None, PAINT, lvl=1)
    # Hava çıkış kanalı: eğik üst levha, dudak, alt yüz, oluk levhası
    za, zb = 0.065, 1.480
    n = Vector((-(1.385 - 1.190), 0.930 - 0.670, 0)).normalized()
    slab(g, [(-0.670, 1.385, za), (-0.670, 1.385, zb), (-0.930, 1.190, zb), (-0.930, 1.190, za)], tuple(n), 0.006)
    boxr(Split(g, 50), -0.934, -0.928, 1.163, 1.190, za, zb, None, PAINT)
    face(g, [(-0.928, 1.166, za), (-0.928, 1.166, zb), (-0.800, 1.160, zb), (-0.800, 1.160, za)], DOWN, None, PAINT, lvl=1)
    slab(g, [(-0.800, 1.162, za), (-0.800, 1.162, 1.080), (-0.834, 1.040, 1.080), (-0.834, 1.040, za)], (-0.963, 0.268, 0), 0.005)
    boxr(Split(g, 50), -0.846, -0.822, 1.034, 1.040, za, 1.080, None, PAINT, lvl=1)
    face(g, [(-0.822, 1.034, za), (-0.822, 1.034, 1.080), (-0.716, 1.034, 1.080), (-0.716, 1.034, za)], DOWN, DARK_C, EARTH, lvl=1)
    # Kanalın gövdeye perçinli üst flanşı ve iki perçin sırası (user/T 1742)
    d = Vector((-0.930 + 0.670, 1.190 - 1.385, 0)).normalized()
    p0 = Vector((-0.670, 1.385, 0))
    for (s, m) in ((0.050, 14), (0.268, 14)):
        q = p0 + d * s
        rvl(g, (q.x, q.y, za + 0.045), (q.x, q.y, zb - 0.045), m, tuple(n), r=0.0085)
    # Arka uç levhası (pahlı üst köşe, altta çamurluğa inen üçgen) ve ön uç
    for (z, zz) in ((za, za - 0.006),):
        poly = [(-HX, 1.392), (-0.700, 1.392), (-0.760, 1.346), (-0.938, 1.206), (-0.938, 1.158), (-0.842, 1.062), (-0.842, 0.965), (-0.915, fender_y(za) + 0.002), (-HX, fender_y(za) + 0.002)]
        prism(Split(g, 50), poly, zz, z, 'xy', None, PAINT)
    rvs(g, [(-0.735, 1.330, za - 0.006), (-0.880, 1.205, za - 0.006), (-0.735, 1.240, za - 0.006), (-0.735, 1.05, za - 0.006), (-0.735, 0.93, za - 0.006), (-0.850, 0.875, za - 0.006)], BACK)
    prism(Split(g, 50), [(-HX, 1.385), (-0.672, 1.385), (-0.928, 1.192), (-0.928, 1.166), (-HX, 1.155)], zb - 0.004, zb, 'xy', None, PAINT, lvl=1)
    # Dik payanda (T kesit) ve gövde flanşı
    zs = 1.080
    boxr(Split(g, 50), -0.846, -0.720, fender_y(zs) + 0.002, 1.160, zs, zs + 0.005, None, PAINT)
    boxr(Split(g, 50), -0.850, -0.844, fender_y(zs) + 0.002, 1.160, zs - 0.014, zs + 0.019, None, PAINT)
    rvs(g, [(-0.850, y, zs + 0.002) for y in (0.98, 1.05, 1.12)], RIGHT, r=0.006)
    # Kutu dibi: eğik perçinli köşebent (kanalın arkasından geriye)
    slab(g, [(-0.670, 1.412, -0.770), (-0.670, 1.412, 0.055), (-0.722, 1.352, 0.055), (-0.722, 1.352, -0.770)], (-0.756, 0.655, 0), 0.005, lvl=1)
    rvl(g, (-0.697, 1.384, -0.72), (-0.697, 1.384, 0.02), 7, (-0.756, 0.655, 0), r=0.0075)
    # ------- susturucu
    z0, z1 = MUF_Z
    x, y, R = MUF_X, MUF_Y, MUF_R
    L = z0 - z1
    lathe_o(g, (x, y, z0), 'z', [(0.034, 0.0), (R - 0.010, -0.004), (R, -0.014), (R, -L + 0.014), (R - 0.010, -L + 0.004), (0.034, -L)], 'prof-', MUF_C, PAINT, n=24)
    for zz in (z0 - 0.085, z1 + 0.075):          # sac kelepçeler (gövdedeki altlığa cıvatalı)
        lathe_s(g, (x, y, zz), 'z', [(R + 0.0045, -0.014), (R + 0.0045, 0.014), (R - 0.001, 0.014), (R - 0.001, -0.014)], 'prof', MUF_C, PAINT, n=24, sectors=2, closed=True, lvl=1)
        box(g, (x + R + 0.012, y + 0.045, zz), (0.040, 0.050, 0.026), MUF_C, PAINT, bev=0.003, lvl=1)
        with g.lvl(1):
            for sy in (1, -1):
                yk_ = y + sy * (R + 0.022)
                slab(g, [(x + 0.030, y + sy * (R - 0.004), zz - 0.013), (x + 0.030, y + sy * (R - 0.004), zz + 0.013), (-0.733, yk_ - sy * 0.012, zz + 0.013),
                         (-0.733, yk_ - sy * 0.012, zz - 0.013)], (-0.4, sy, 0), 0.004, MUF_C, PAINT)
                box(Drop(g, LEFT), (-0.731, yk_, zz), (0.006, 0.040, 0.026), MUF_C, PAINT)
                nut(g, (-0.734, yk_ + sy * 0.006, zz), RIGHT, 0.014)
    # Sac altlık (gövde yanında, üst kenarı dışa dönük dudaklı)
    zc0, zc1 = -0.930, 0.030
    boxr(Split(g, 50), -0.728, -0.722, 1.048, 1.304, zc0, zc1, 0x4F4838, PAINT)
    boxr(Split(g, 50), -0.744, -0.722, 1.301, 1.306, zc0, zc1, None, PAINT, lvl=1)
    for z in (zc0 + 0.05, -0.45, zc1 - 0.05):
        for yy in (1.095, 1.268):
            box(Drop(g, LEFT), (-0.722, yy, z), (0.016, 0.026, 0.030), None, PAINT, lvl=1)
            rv(g, (-0.728, yy, z), RIGHT, 0.007)
    # Ön boru (kanalın arka levhasından), arka boru
    tube(g, [(x, y + 0.004, za - 0.004), (x, y + 0.004, z0 - 0.004)], 0.031, MUF_C, PAINT, n=12, caps=False)
    lathe_o(g, (x, y + 0.004, za - 0.006), 'z', [(0.031, -0.022), (0.052, -0.020), (0.052, 0.0)], 'rad', MUF_C, PAINT, n=16)
    lathe_o(g, (x, y + 0.004, za - 0.006), 'z', [(0.031, -0.021), (0.052, -0.021)], 'ax-', MUF_C, PAINT, n=16)
    lathe_o(g, (x, y, z1), 'z', [(0.044, 0.004), (0.044, -0.028), (0.034, -0.034)], 'prof-', MUF_C, PAINT, n=14)
    tube(g, [(x, y, z1 - 0.01), (x, y, -1.245)], 0.0315, MUF_C, PAINT, n=14, caps=False)
    Z._pipe_mouth(g, Vector((x, y, -1.245)), 0.0315, (0, 0, -1), n=14)
    EXHAUST_OUT.append((wpt(g, (x, y, -1.245)), tuple(g.wdir((0, 0, -1))), 0.0315))
    # Çamurluktaki uzun kol (çalıştırma kolu) ve kelepçeleri
    yk = lambda z: fender_y(z) + 0.030
    tube(g, [(-0.985, yk(0.02), 0.030), (-0.985, yk(-0.40), -0.40), (-0.985, yk(-0.72), -0.72)], 0.0125, 0x34352A, PAINT, n=8)
    with g.lvl(1):
        cyl(g, (-0.985, yk(-0.05), -0.05), 0.019, 0.11, (0, 0.085, 1), 0x34352A, PAINT, n=10)
        cyl(g, (-0.985, yk(-0.735), -0.735), 0.021, 0.050, (0, 0.085, 1), 0x34352A, PAINT, n=10)
        for z in (-0.16, -0.60):
            box(g, (-0.985, fender_y(z) + 0.016, z), (0.046, 0.032, 0.022), None, PAINT, bev=0.003)
            box(g, (-0.985, fender_y(z) + 0.044, z), (0.034, 0.010, 0.022), None, PAINT, bev=0.002)
            nut(g, (-0.985, fender_y(z) + 0.049, z), UP, 0.012)
    with g.at(Sc(-1, 1, 1)):
        stay(g, -0.905, 0.905)


# ---------------------------------------------------------------- arka
def rear(g):
    """Arka: solda küçük muayene kapağı, sağda yuvarlak yanaklı sandık ve kayışla bağlı branda rulosu, stop lambaları ve boş plaka,
    alt köşelerde çeki gözleri."""
    Ms = Matrix.Identity(4)
    for r_ in range(3):
        Ms[r_][0], Ms[r_][1], Ms[r_][2] = (-1, 0, 0)[r_], (-SL_D)[r_], SL_N[r_]     # yerel x sağa (−x), y yukarı, z dışa
    if Ms.to_3x3().determinant() < 0:
        for r_ in range(3):
            Ms[r_][0] = -Ms[r_][0]
    # Muayene kapağı (x 0,24…0,52)
    with g.at(Tr(*slp(0.385, 0.115)) @ Ms):
        box(Drop(Split(g, 50), BACK), (0, 0, 0.003), (0.285, 0.190, 0.006), None, PAINT, bev=0.0015)
        box(Drop(g, BACK), (0, 0.060, 0.013), (0.082, 0.026, 0.014), None, PAINT, bev=0.003, lvl=1)
        with g.lvl(1):
            box(Drop(g, BACK), (0, -0.070, 0.012), (0.066, 0.024, 0.013), None, PAINT, bev=0.003)
            tube(g, [(-0.034, -0.076, 0.012), (-0.038, -0.108, 0.018), (-0.020, -0.124, 0.022), (0.020, -0.124, 0.022), (0.038, -0.108, 0.018), (0.034, -0.076, 0.012)], 0.0055, None, PAINT, n=6)
        rvs(g, [(sx * 0.120, sy * 0.075, 0.006) for sx in (-1, 1) for sy in (-1, 1)], FWD, r=0.007)
    # Sandık: iki yuvarlak yanak, arka tahta (iki parça), alt perçin kulağı
    cheek = [(-0.965, 1.214), (-1.000, 1.238), (-1.050, 1.252), (-1.100, 1.246), (-1.150, 1.218), (-1.303, 1.092), (-1.303, 0.946)]
    for x in (0.200, -0.704):
        prism(Split(g, 50), cheek, x - 0.003, x + 0.003, 'zy', None, PAINT)
        for (z, y) in ((-1.05, 1.165), (-1.18, 1.075), (-1.275, 1.00)):
            rv(g, (x + (0.003 if x > 0 else -0.003), y, z), LEFT if x > 0 else RIGHT, 0.007)
    boxr(Split(g, 50), -0.300, 0.200, 0.940, 1.094, -1.309, -1.303, None, PAINT)
    boxr(Split(g, 50), -0.704, -0.300, 0.946, 1.130, -1.315, -1.309, None, PAINT)
    with g.lvl(1):
        # Mandal ve menteşeler
        box(g, (-0.250, 1.010, -1.315), (0.046, 0.086, 0.014), None, PAINT, bev=0.004)
        cylp(g, (0.000, 0.995, -1.309), (0.000, 0.995, -1.325), 0.016, None, PAINT, n=10)
        for x in (0.12, -0.05, -0.36, -0.52, -0.66):
            box(g, (x, 0.950, -1.318), (0.050, 0.030, 0.014), None, PAINT, bev=0.003)
            nut(g, (x, 0.950, -1.325), BACK, 0.013)
    # Branda rulosu: iki kayışlı, uçları bükük
    c = Vector((0, 1.236, -1.118))
    rows = []
    prof = [(-0.692, 0.060), (-0.690, 0.104), (-0.660, 0.126), (-0.520, 0.131), (-0.330, 0.129), (-0.275, 0.117), (-0.235, 0.117), (-0.180, 0.130), (0.000, 0.133), (0.140, 0.128),
            (0.176, 0.106), (0.180, 0.060)]
    bm = bmesh.new()
    n = 20
    for (x, r) in prof:
        row = []
        for k in range(n):
            a = 2 * math.pi * k / n
            w = 1.0 + 0.030 * math.sin(3 * a + 5.0 * x) + 0.022 * math.sin(5 * a - 9.0 * x + 1.0) + 0.012 * math.sin(11 * a + 17.0 * x)
            rr = r * w
            yy, zz = rr * math.sin(a), rr * math.cos(a)
            # Altta sandığa oturan yan yassılır
            dd = yy * SL_N.y + zz * SL_N.z
            if dd < -0.105:
                kq = (-0.105 - dd)
                yy += SL_N.y * kq
                zz += SL_N.z * kq
            row.append(bm.verts.new((x, c.y + yy, c.z + zz)))
        rows.append(row)
    for i in range(len(rows) - 1):
        for k in range(n):
            bm.faces.new((rows[i][k], rows[i][(k + 1) % n], rows[i + 1][(k + 1) % n], rows[i + 1][k]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    g.put(bm, CANVAS2_C, CANVAS, pat=P_WEAVE)
    lathe_o(g, (-0.255, c.y, c.z), 'x', [(0.1215, -0.019), (0.1215, 0.019)], 'rad', 0x4A3A28, LEATHER, n=22)
    with g.lvl(1):
        lathe_o(g, (-0.255, c.y, c.z), 'x', [(0.116, -0.019), (0.1215, -0.019)], 'ax-', 0x4A3A28, LEATHER, n=22)
        lathe_o(g, (-0.255, c.y, c.z), 'x', [(0.1215, 0.019), (0.116, 0.019)], 'ax+', 0x4A3A28, LEATHER, n=22)
        a = math.radians(150)
        box(g, (-0.255, c.y + 0.126 * math.sin(a), c.z + 0.126 * math.cos(a)), (0.052, 0.036, 0.008), 0x5E5038, PAINT, bev=0.002, M=Rx(-a + math.pi / 2))
        # Rulonun uçlarında sarmal kıvrım (koyu çizgi: iki halka)
        for (x, s) in ((0.1805, 1), (-0.6925, -1)):
            for r in (0.040, 0.075):
                torus(g, (x - s * 0.001, c.y, c.z), 'x', r, 0.0045, 0x55513F, CANVAS, n=16, m=4)
    # Stop lambaları: köşebent üstünde ortada boru, iki yanında kırmızı lamba; altında boş plaka
    zl = -1.320
    box(g, (-0.505, 1.150, zl - 0.012), (0.215, 0.014, 0.060), None, PAINT, bev=0.003, lvl=1)
    box(g, (-0.505, 1.140, zl + 0.004), (0.180, 0.050, 0.008), None, PAINT, bev=0.002, lvl=1)
    lathe_o(g, (-0.505, 1.178, zl + 0.010), 'z', [(0.024, 0.0), (0.024, -0.090), (0.018, -0.092), (0.018, -0.070)], 'prof-', None, PAINT, n=14, lvl=1)
    disc(g, (-0.505, 1.178, zl - 0.062), 'z', 0.018, WIN_C, GLASS, n=12, lvl=1, out=False)
    for sx in (-1, 1):
        cx = -0.505 + sx * 0.076
        lathe_o(g, (cx, 1.172, zl + 0.000), 'z', [(0.0, 0.012), (0.018, 0.008), (0.023, 0.0), (0.023, -0.044), (0.020, -0.050)], 'prof-', None, PAINT, n=14, lvl=1)
        lathe_o(g, (cx, 1.172, zl - 0.046), 'z', [(0.0195, 0.0), (0.012, -0.010), (0.0, -0.013)], 'prof-', RED_C, GLASS, n=12)
    with g.lvl(1):
        tube(g, [(-0.505, 1.168, zl + 0.020), (-0.540, 1.120, zl + 0.040), (-0.600, 1.060, zl + 0.044), (-0.660, 1.010, zl + 0.030)], 0.0045, BLACK_C, RUBBER, n=5)
    boxr(Split(g, 50), -0.672, -0.312, 0.962, 1.108, -1.3205, -1.3155, None, PAINT, lvl=1)
    rvs(g, [(-0.655, 0.978, -1.3205), (-0.329, 0.978, -1.3205), (-0.655, 1.092, -1.3205), (-0.329, 1.092, -1.3205)], BACK, r=0.006)
    # Çeki gözleri: gövde yanının alt arka kenarında kayışlı plaka
    for sx in (1, -1):
        with g.at(Sc(sx, 1, 1)):
            e = (-1.462, 0.878)
            a, b = Vector((-1.205, 0.700)), Vector((-1.425, 0.858))
            u = (b - a).normalized()
            w = Vector((-u.y, u.x)) * 0.030
            body = [tuple(a + w), tuple(a - w), tuple(b - w)]
            pts = [tuple(a - w), tuple(b - w)]
            th0 = math.atan2((b - w - Vector(e)).y, (b - w - Vector(e)).x)
            th1 = math.atan2((b + w - Vector(e)).y, (b + w - Vector(e)).x)
            if th1 < th0:
                th1 += 2 * math.pi
            if th1 - th0 < math.pi:
                th0, th1 = th1, th0 + 2 * math.pi
            for k in range(1, 12):
                t = th0 + (th1 - th0) * k / 12
                pts.append((e[0] + 0.043 * math.cos(t), e[1] + 0.043 * math.sin(t)))
            pts += [tuple(b + w), tuple(a + w)]
            plate(Split(g, 50), pts, [circle(e[0], e[1], 0.0235, 14)], HX + 0.001, HX + 0.019, 'zy', None, PAINT)
            for t in (0.10, 0.42, 0.74):
                q = a.lerp(b, t)
                nut(g, (HX + 0.019, q.y, q.x), LEFT, 0.020)
            # Alt köşede ikinci kısa kulak (alt levhaya cıvatalı)
            with g.lvl(1):
                box(g, (HX - 0.045, 0.650, -1.150), (0.075, 0.018, 0.120), None, PAINT, bev=0.003, M=Rx(math.radians(46)))


# ---------------------------------------------------------------- kutunun içi (üstü açık kuleden görünür)
FLOOR_IN = 0.96                # kule kuyusunun zemini


def interior(g):
    """Kule halkasından görünen gövde içi: halkanın altında yuvarlak kuyu ve baklava saclı zemin (dört duvarlı bölme dokunun %9'unu
    alıyordu, dışarıdan yalnız %0,7'si görünüyor)."""
    y1 = BOX[4] - 0.030                  # deliğin silindiri burada biter; kuyu onun arkasından plakanın altına kadar çıkar (seyreltmede çatlak kalmasın)
    lathe_s(g, (0, 0, 0), 'y', [(0.588, y1 + 0.0292), (0.598, y1 - 0.045), (0.598, 1.310)], 'rad-', 0x565039, PAINT, n=16, sectors=2)
    lathe_s(g, (0, 0, 0), 'y', [(0.616, 1.350), (0.560, 1.335), (0.560, FLOOR_IN - 0.020)], 'rad-', 0x565039, PAINT, n=16, sectors=2)
    lathe_o(g, (0, FLOOR_IN, 0), 'y', [(0.630, 0.0), (0.0, 0.0)], 'ax+', 0x3A3B30, PAINT, n=16, pat=P_TREAD)          # kuyudan geniş: uzak görünüşte arada delik kalmasın


def hull(g):
    """Bütün gövde (base parçasının içinde çağrılır)."""
    TRACK_LINKS.clear()
    RIVETS.clear()
    EXHAUST_OUT.clear()
    hull_body(g)
    hull_rivets(g)
    nose(g)
    driver_front(g)
    radiator(g)
    left_side(g)
    right_side(g)
    rear(g)
    for sx in (1, -1):
        with g.at(Sc(sx, 1, 1)):
            fender(g, sx)
            running_gear(g)


# ================================================================ boya
# Tek renk (Khaki Green No. 3), işaretsiz: koordinatörün 2026-12-25 kararı, kullanıcının görselleri. Belgelenen koyu yeşil desen ve tanıma
# şeridi (T 1742) modelde yok; canlılık levha levha ton farkından, kenarlardaki ince pastan ve dümdüz inen ince akıntılardan gelir.
def thin_fix(P):
    """Bir dokudan ince parçalar (soğutma yarıkları, 4 mm sac kenarları, küçük somunlar): içlerinde doku merkezi olmayınca pişirme orayı boş
    bırakıyor (koşucu ortalama renge, hakiye boyuyor) ya da komşunun payıyla dolduruyor; koyu yarık haki görünüyordu. Hangi dokunun hangi parçaya ait olduğu çıktı klasöründeki _ince.npz'de (cikti/lightaa1/_ince.py
    üretir). Dosya yoksa ya da geometri değiştiyse (konumlar tutmuyorsa) hiçbir şey değişmez."""
    a = sys.argv
    f = os.path.join(a[a.index('--') + 1], '_ince.npz') if '--' in a else ''
    if not os.path.isfile(f):
        print('INCE dosya yok')
        return
    d = np.load(f)
    if int(d['tex']) != P.x.shape[0]:
        print('INCE doku boyu tutmuyor')
        return
    gj, gi, gp = d['gj'].astype(int), d['gi'].astype(int), d['gpos']
    e = np.sqrt((P.x[gj, gi] - gp[:, 0]) ** 2 + (P.y[gj, gi] - gp[:, 1]) ** 2 + (P.z[gj, gi] - gp[:, 2]) ** 2)
    if (e < 0.006).mean() < 0.97:
        print('INCE eski (geometri degismis), atlandi')
        return
    j, i, sj, si = (d[k].astype(int) for k in ('j', 'i', 'sj', 'si'))
    ao, aos = P.AO[sj, si], P.AOS[sj, si]
    for k, arr in enumerate((P.x, P.y, P.z)):
        arr[j, i] = d['pos'][:, k]
    for k, arr in enumerate((P.nx, P.ny, P.nz)):
        arr[j, i] = d['nrm'][:, k]
    P.cls[j, i], P.pat[j, i], P.pid[j, i] = d['cls'], d['pat'], d['pid']
    P.C[j, i] = d['col']
    P.AO[j, i], P.AOS[j, i] = ao, aos
    P.H[j, i], P.GL[j, i], P.OIL[j, i] = 0.0, 0.0, 0.0
    P.cover[j, i] = True               # örtüsüz doku koşucuda ortalama renge (haki) boyanıyor
    print('INCE duzeltilen doku', len(j))


def unhide_ao(P, ring=2, iters=90):
    """Başka parçanın altında kalan (pişirmede kapkara çıkan) dokuların ortam gölgesini çevredeki açık yüzden doldurur: orta ve uzak görünüşte
    ince kapak, menteşe ve aletler çökünce ya da silinince altları kara leke kalıyordu. _pz1.unhide_ao'nun bu araçta yetmeyen yanı: eşiğin hemen
    üstündeki kara dokular kaynak sayılıp karayı yayıyordu. Görünen yüze bitişik `ring` doku olduğu gibi kalır (temas çizgisi)."""
    AO, AOS, cov = P.AO, P.AOS, np.asarray(P.cover, bool)
    hid = cov & (AO < 0.12) & (AOS < 0.17)
    if not hid.any():
        return 0
    g_ = cov & ~hid
    for _ in range(ring):
        g_ = Z._grow(g_)
    core = hid & ~g_
    near = hid.copy()
    for _ in range(6):
        near = Z._grow(near) & cov
    ok = cov & ~near & (AO > 0.25)
    A, B = AO.copy(), AOS.copy()
    todo = cov & ~ok
    for _ in range(iters):
        w = ok.astype(np.float32)
        a1, b1 = A * w, B * w
        s1, s2, n = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for s_ in Z._N8:
            s1 += np.roll(a1, s_, (0, 1))
            s2 += np.roll(b1, s_, (0, 1))
            n += np.roll(w, s_, (0, 1))
        f = todo & (n > 0)
        if not f.any():
            break
        A[f], B[f] = s1[f] / n[f], s2[f] / n[f]
        ok |= f
        todo &= ~f
        if not (todo & core).any():
            break
    q = core & ok
    AO[q], AOS[q] = A[q], B[q]
    q = core & ~ok
    AO[q], AOS[q] = 0.72, 0.85
    return int(core.sum())


DARK_RUN, RUST_RUN = 0x3B3426, 0x7A5536         # yağmur izi (kir) ve soluk pas akıntısı


def _fend(z):
    P = sorted(FENDER)
    return np.interp(z, [q[0] for q in P], [q[1] for q in P]).astype(np.float32)


class Cells:
    """Dokuları 5 cm'lik hücrelere dizer: küçük bir yerin (perçin, akıntı) dokuları bütün listeyi taramadan bulunur."""
    S = 0.05

    def __init__(self, Q, ii):
        i, j, k = (np.floor(a[ii] / self.S).astype(np.int64) + 512 for a in (Q.x, Q.y, Q.z))
        key = (i << 22) | (j << 11) | k
        o = np.argsort(key, kind='stable')
        self.ii, self.key = ii[o], key[o]

    def near(self, lo, hi):
        a = [int(math.floor(float(v) / self.S)) + 512 for v in lo]
        b = [int(math.floor(float(v) / self.S)) + 512 for v in hi]
        out = []
        for i in range(a[0], b[0] + 1):
            for j in range(a[1], b[1] + 1):
                h = (i << 22) | (j << 11)
                s, e = np.searchsorted(self.key, (h | a[2], (h | b[2]) + 1))
                if e > s:
                    out.append(self.ii[s:e])
        return np.concatenate(out) if out else np.empty(0, np.int64)


def _down(n):
    """Birim normali n olan düzlemde aşağı ve yana yön."""
    n = np.asarray(n, np.float32)
    n = n / np.linalg.norm(n)
    v = np.array([0, -1, 0], np.float32) + n * n[1]
    v = v / max(1e-6, float(np.linalg.norm(v)))
    return n, v, np.cross(n, v)


class Boya(Z.Paint):
    """Light Tank Mk VI gövdesinin boya katmanları (palet ve susturucu bu aracın ölçüleriyle)."""

    def tracks(self, ii, mudk=1.0, seed=0.0):
        """Palet: koyu manganlı çelik, seyrek pas; tırnak tepeleri, kılavuz dişlerinin iç yanları ve pim başları parlamış; bakla araları koyu;
        girintilerde yarı kuru çamur (alt kolda daha çok); tekerlerin yolu düzgün koyu çelik."""
        if not TRACK_LINKS or not len(ii):
            return
        A = [np.array([l_[k] for l_ in TRACK_LINKS], np.float32) for k in range(5)]
        O, EX, EY, EZ, LL = A
        p = np.stack([self.x[ii], self.y[ii], self.z[ii]], -1).astype(np.float32)
        idx = np.empty(len(ii), np.int64)
        o2 = (O * O).sum(-1)
        for c0 in range(0, len(ii), 40000):
            q_ = p[c0:c0 + 40000]
            d2 = (q_ * q_).sum(-1)[:, None] + o2[None, :] - 2.0 * (q_ @ O.T)
            idx[c0:c0 + 40000] = np.argmin(d2, 1)
        dp = p - O[idx]
        a, s, b = ((dp * E[idx]).sum(-1) for E in (EX, EY, EZ))
        aa, sa, L2, Ly = np.abs(a), np.abs(s), LL[idx] / 2, O[idx, 1]
        na = (self.nx[ii] * EX[idx, 0] + self.ny[ii] * EX[idx, 1] + self.nz[ii] * EX[idx, 2]) * np.sign(a)
        outer = b > T_OUT - 0.002
        horn = b < -T_IN - 0.003
        inner = ~horn & (b < -T_IN + 0.003)
        pinh = aa > TRACK_W / 2 + 0.0008
        side = (aa > TRACK_W / 2 - 0.0015) & ~pinh
        tops = outer & (b > T_OUT + 0.62 * GROUSER)
        rec = outer & (b < T_OUT + 0.30 * GROUSER) & ~side
        gap = (sa > L2 - 0.0022) & ~horn & ~pinh & ~tops
        path = inner & (aa < 0.046)
        rn = self.nz_(ii, 9.0, (1.0 + seed, 4.0, 2.0), 3)
        fn = self.nz_(ii, 31.0, (5.0, 1.0 + seed, 8.0), 2)
        ru = 0.04 + 0.42 * rn
        col = self.lin(0x322F2B)[None] * (1 - ru)[:, None] + self.lin(0x4E3E31)[None] * ru[:, None]
        col *= (0.84 + 0.32 * self.hi[ii])[:, None]
        pol = np.clip(0.45 + 0.6 * (fn - 0.5) + 0.35, 0, 1)
        hin = horn & (na < -0.4)
        tip = horn & (b < -T_IN - 0.62 * HORN[0])
        bright = tops | (hin & (rn < 0.72)) | tip | (pinh & (fn > 0.45))
        k = np.where(tops, 0.80, np.where(tip, 0.66, 0.60)) * pol
        col = np.where(bright[:, None], col * (1 - k)[:, None] + self.lin(0xA39D92)[None] * k[:, None], col)
        soft = horn & ~bright
        col = np.where(soft[:, None], col * 0.72 + self.lin(0x77726A)[None] * 0.28, col)
        col = np.where(path[:, None], col * 0.40 + self.lin(0x4C4843)[None] * 0.60, col)
        col = np.where((rec & ~gap)[:, None], col * 0.74, col)
        col = np.where(gap[:, None], col * 0.42, col)
        low, up_ = Ly < 0.12, Ly > 0.60
        fac = np.where(low, 1.0, np.where(up_, 0.62, 0.82)) * mudk
        mn = self.nz_(ii, 5.0, (2.0, 7.0 + seed, 3.0), 3)
        amt = 0.72 * rec + 0.18 * side + 0.55 * (inner & (aa > 0.080)) + 0.12 * outer + 0.10 * horn
        amt = amt * (0.40 + 0.75 * mn) * fac * ~tops
        wet = np.where(low, 0.72, np.where(up_, 0.30, 0.50)).astype(np.float32)
        mcol = self.lin(Z.MUD_DRY)[None] * (1 - wet)[:, None] + self.lin(Z.MUD_WET)[None] * wet[:, None]
        mcol = mcol * (0.72 + 0.34 * fn)[:, None]
        ma = np.clip(1.10 * amt, 0, 0.90)
        col = col * (1 - ma)[:, None] + mcol * ma[:, None]
        self.C[ii] = col
        self.H[ii] += (0.0004 * (rn - 0.5) + 0.0011 * ma * (mn - 0.3)).astype(np.float32)
        self.GL[ii] += (0.10 * ma * wet + 0.12 * path).astype(np.float32)
        steel = bright & (ma < 0.35) & (pol > 0.45)
        self.set_cls(ii[~steel], EARTH)
        self.set_cls(ii[steel], STEEL)

    def muffler(self, ii, outs=(), seed=0.0):
        """Susturucu ve borular (kullanıcının görseli, koordinatörün notu): kahve pas (≈#6B4A38), koyu lekeli, seyrek açık kahve benekler;
        kızıla ve turuncuya kaçmaz. Altta ve çıkışta is."""
        if not len(ii):
            return
        n1 = self.nz_(ii, 6.5, (2.0 + seed, 3.0, 1.0), 4)
        n2 = self.nz_(ii, 24.0, (5.0, 1.0, 4.0 + seed), 3)
        n3 = self.nz_(ii, 58.0, (8.0 + seed, 6.0, 2.0), 2)
        base_ = self.lin(0x664D33)
        dark = np.clip(0.66 * _ss(0.44, 0.70, n1) + 0.62 * _ss(0.48, 0.70, n2), 0, 0.80)
        col = base_[None] * (1 - dark)[:, None] + self.lin(0x3A2D20)[None] * dark[:, None]
        lite = _ss(0.60, 0.74, n3) * (1 - dark) * 0.55
        col = col * (1 - lite)[:, None] + self.lin(0x7D6647)[None] * lite[:, None]
        pit = _ss(0.40, 0.28, n3) * 0.45
        col = col * (1 - pit)[:, None] + self.lin(0x35271F)[None] * pit[:, None]
        y = self.y[ii]
        body = np.abs(self.z[ii] - (MUF_Z[0] + MUF_Z[1]) / 2) < (MUF_Z[0] - MUF_Z[1]) / 2 + 0.02
        sot = 0.42 * _ss(MUF_Y - 0.01, MUF_Y - MUF_R, y) * body
        for (o, r) in outs:
            d = np.sqrt((self.x[ii] - o[0]) ** 2 + (y - o[1]) ** 2 + (self.z[ii] - o[2]) ** 2)
            sot = np.maximum(sot, np.clip(1 - d / (r * 8.0), 0, 1) ** 0.8)
        col = col * (1 - 0.8 * sot)[:, None] + self.lin(Z.SOOT_C)[None] * (0.8 * sot)[:, None]
        self.C[ii] = col * (0.90 + 0.20 * self.hi[ii])[:, None]
        self.H[ii] += (0.0007 * (n2 - 0.5) + 0.0004 * lite).astype(np.float32)
        self.set_cls(ii, EARTH)

    # ---- levhalar, kenarlar, akıntılar
    def segd(self, ii, segs):
        """Dokuların doğru parçalarına en kısa uzaklığı."""
        x, y, z = self.x[ii], self.y[ii], self.z[ii]
        best = np.full(len(ii), 9.0, np.float32)
        for (a, b) in segs:
            a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
            d = b - a
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / max(1e-9, float(d.dot(d))), 0, 1)
            best = np.minimum(best, np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2))
        return best

    def shade(self, ii, f, warm=0.0):
        """Ton çarpanı f; warm > 0 kahveye, < 0 yeşile kaçar."""
        w = np.broadcast_to(np.asarray(warm, np.float32), (len(ii),))
        f = np.broadcast_to(np.asarray(f, np.float32), (len(ii),))
        self.C[ii] = self.C[ii] * np.stack([f * (1 + 0.035 * w), f, f * (1 - 0.055 * w)], -1)

    def plates(self, ii):
        """Levhalar arasında yumuşak ton farkı (±%4): her levha ayrı kesilmiş, ayrı boyanmış ve ayrı solmuş."""
        x, y, z = self.x[ii], self.y[ii], self.z[ii]
        ax, fy = np.abs(x), _fend(z)
        f, w = np.ones(len(ii), np.float32), np.zeros(len(ii), np.float32)

        def put(m, k, c=0.0):
            f[m] = k
            w[m] = c
        put((ax > HX + 0.002) & (np.abs(y - fy) < 0.045), 0.990, 0.2)                        # çamurluk
        put((ax > HX) & (z > 2.00) & (y < 1.0), 1.015, 0.3)
        sd = (np.abs(ax - HX) < 0.022) & (y > fy - 0.02)
        put(sd & (x > 0) & (z > -0.762), 0.985, 0.0)
        put(sd & (x < 0) & (z > -0.762), 0.975, 0.1)
        put(sd & (z <= -0.762), 1.030, -0.5)
        put((z > 2.07) & (y < 0.862) & (ax < 0.74), 1.020, 0.3)                              # burun
        in_ = ax < HX - 0.004
        put((z < -0.772) & in_ & (y > 0.86), 0.965, -0.7)                                    # arka eğik levha
        put((z < -0.93) & (x > -0.712) & (x < 0.208) & (y > 0.93) & (y < 1.27), 1.000, 0.3)  # arka sandık
        put((z > 0.708) & in_ & (y > fy) & (x > XB), 1.015, 0.2)                             # sürücü tavanı
        put((z > 1.340) & in_ & (y > 1.145) & (x > XB), 0.975, 0.0)                          # sürücü ön levhası
        put((z > 1.385) & in_ & (y > 0.845) & (y < 1.18) & (x > XB), 0.995, 0.3)             # eğik güverte
        put((z > 0.708) & (y > 0.90) & (x < XB) & (x > -HX), 0.980, -0.3)                    # radyatör tavanı ve güvertesi
        put((z > 1.500) & (z < 1.900) & (x < -0.10) & (y > 1.17 + (1.872 - z) * 0.38), 1.025, 0.3)
        put((z > 1.900) & (z < 2.260) & (x < -0.22) & (y > 0.98 + (2.247 - z) * 0.50), 0.995, 0.0)
        put((x < -0.662) & (y > 1.158) & (y < 1.400) & (z > 0.055) & (z < 1.485), 1.025, 0.3)  # hava çıkış kanalı
        bx0, bx1, bz0, bz1, by = BOX
        box_ = (y > ROOF_Y - 0.002) & (x > bx0 - 0.02) & (x < bx1 + 0.02) & (z > bz0 - 0.02) & (z < bz1 + 0.02)
        D = np.stack([np.abs(x - bx1), np.abs(x - bx0), np.abs(z - bz1), np.abs(z - bz0), np.abs(y - by) - 0.001], 0)
        near = np.argmin(D, 0)
        for (q, k, c) in ((0, 1.020, 0.3), (1, 0.990, 0.4), (2, 1.030, 0.5), (3, 0.975, 0.0), (4, 1.000, 0.1)):
            put(box_ & (near == q), k, c)
        self.shade(ii, f, w)

    def tone(self, ii, streak=0.06, fade=0.10, film=1.0):
        """Boyanın kendi dokusu: çok hafif ton oynaması, dik levhalarda 1–2 cm eninde, dümdüz inen soluk yağmur izleri (en çok %6 koyu, %2 açık),
        5–20 cm'lik ince kahve kir filmi. Açık leke yok."""
        ny = self.ny[ii]
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        up = np.clip((ny - 0.45) / 0.45, 0, 1)
        v = self.nz_(ii, 1.3, (2.0, 5.0, 1.0), 2)
        g = self.nz_(ii, 9.0, (6.0, 1.0, 3.0), 2)
        st = self.nz_(ii, 62.0, (3.0, 1.0, 8.0), 2, fy=1.4)
        sk = _ss(0.40, 0.62, self.nz_(ii, 4.0, (1.0, 9.0, 4.0), 2, fy=1.0))               # izler öbek öbek
        gr = self.nz_(ii, 27.0, (9.0, 4.0, 1.0), 3)
        k = 1 + 0.10 * (v - 0.5) + 0.08 * (g - 0.5) + 0.10 * (gr - 0.5) + 0.06 * (self.hi[ii] - 0.5)
        k = k * (1 - streak * side * (0.35 + 0.65 * sk) * np.clip((st - 0.50) / 0.14, 0, 1) + 0.02 * side * np.clip((0.44 - st) / 0.16, 0, 1))
        self.C[ii] *= k[:, None]
        L = (self.C[ii] @ np.array([0.2126, 0.7152, 0.0722], np.float32))[:, None]
        f = (fade * up * (0.7 + 0.6 * v))[:, None]
        self.C[ii] = self.C[ii] * (1 - f) + (0.55 * self.C[ii] + 0.45 * L * np.array([1.05, 1.0, 0.86], np.float32)) * 1.25 * f
        n = self.nz_(ii, 4.5, (8.0, 2.0, 6.0), 4)
        m = self.nz_(ii, 15.0, (1.0, 6.0, 9.0), 3)
        fk = self.nz_(ii, 74.0, (4.0, 1.0, 7.0), 2)
        a = film * (0.17 * _ss(0.50, 0.72, n) + 0.14 * _ss(0.54, 0.74, m) + 0.24 * _ss(0.62, 0.78, fk) * _ss(0.44, 0.66, n))
        self.mixc(ii, self.lin(0x453C2B)[None] * (0.9 + 0.2 * self.hi[ii])[:, None], a)

    def edge_wear(self, ii, segs, k=1.0, drop=0.0, seed=0.0, wmax=0.0075, chips=0.0):
        """Keskin kenarlar (kullanıcının görselleri): kenarda kesik kesik koyu kahve pas, seyrek açık aşınma; çevresinde 2–5 cm'lik ince pas
        taneleri (chips); drop verilirse kenarın altında, yer yer, o kadar inen sıcak (turuncuya çalan) soluk pas bulutu."""
        best = self.segd(ii, segs)
        q = np.flatnonzero(best < max(0.030, drop, 0.055 if chips else 0))
        if not len(q):
            return
        jj, d = ii[q], best[q]
        n = self.nz_(jj, 44.0, (3.0 + seed, 1.0, 5.0), 3)
        m = self.nz_(jj, 7.0, (7.0, 4.0 + seed, 2.0), 3)
        if drop > 0:
            c = self.nz_(jj, 2.6, (4.0 + seed, 0.0, 9.0), 2, fy=0.6)
            v = self.nz_(jj, 26.0, (2.0, 8.0 + seed, 4.0), 3, fy=6.0)
            g = self.nz_(jj, 60.0, (1.0, 5.0 + seed, 2.0), 2)
            a = k * np.clip(1 - d / drop, 0, 1) ** 1.2 * _ss(0.44, 0.62, c) * (0.25 + 0.9 * v + 0.5 * g) * (np.abs(self.ny[jj]) < 0.5)
            a = np.clip(a, 0, 1)[:, None]
            self.C[jj] = self.C[jj] * (1 + a * np.array([0.30, 0.00, -0.18], np.float32))
        if chips > 0:
            f = self.nz_(jj, 82.0, (6.0, 2.0 + seed, 1.0), 2)
            a = chips * _ss(0.56, 0.68, f) * np.clip(1 - d / 0.055, 0, 1) ** 1.4 * (0.25 + 1.1 * _ss(0.42, 0.62, m))
            self.mixc(jj, self.lin(0x553A2B)[None] * (0.8 + 0.4 * self.hi[jj])[:, None], np.clip(a, 0, 0.85))
        w = 0.0050 + wmax * _ss(0.44, 0.70, m)
        a = k * _ss(0.40, 0.54, n) * np.clip((w - d) / 0.0035 + 0.5, 0, 1)
        self.mixc(jj, self.lin(0x4F3729)[None] * (0.65 + 0.7 * self.hi[jj])[:, None], np.clip(0.90 * a, 0, 0.9))
        a = 0.42 * k * _ss(0.38, 0.30, n) * (d < 0.0060)
        self.mixc(jj, self.lin(0x84775F)[None] * (0.9 + 0.2 * self.hi[jj])[:, None], a)

    def scratches(self, cells, planes, seed=0.0):
        """Tek tük ince, koyu, yataya yakın çizikler (kullanıcının yan görselleri): planes: (uç, uç, normal, aşağı pay, adet)."""
        q = 0
        for (a, b, n, h, m) in planes:
            a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
            nn, v, t = _down(n)
            t = (b - a) / max(1e-6, float(np.linalg.norm(b - a)))
            for i in range(m):
                r = [float(_hash(seed + q * 2.11, 7.0 + j)) for j in range(6)]
                c = a + (b - a) * ((i + 0.1 + 0.8 * r[0]) / m) + v * (h * (0.10 + 0.82 * r[1]))
                L = 0.045 + 0.10 * r[2] ** 2
                sl = 0.10 * (r[3] - 0.5)
                e = c + t * L + v * (sl * L)
                jj = cells.near(np.minimum(c, e) - 0.012, np.maximum(c, e) + 0.012)
                q += 1
                if not len(jj):
                    continue
                p = np.stack([self.x[jj] - c[0], self.y[jj] - c[1], self.z[jj] - c[2]], -1)
                s, u, o = p @ t, p @ v, p @ nn
                g = u - sl * s - 0.0030 * np.sin(s * 60 + 6 * r[4])
                al = (0.30 + 0.30 * r[5]) * np.exp(-(g / 0.0040) ** 2) * (np.abs(o) < 0.006) * (s > 0) * (s < L) * np.clip(np.minimum(s, L - s) / 0.02, 0.25, 1)
                al = al * _ss(0.30, 0.55, self.nz_(jj, 45.0, (seed, 3.0, 1.0), 2))
                self.mixc(jj, self.lin(0x4A3728 if r[4] < 0.6 else 0x38301F), al)

    def foot(self, ii, segs, r, k=0.4, seed=0.0):
        """Dip kiri: iki levhanın birleştiği çizginin çevresinde koyulaşan toz ve yağ."""
        d = self.segd(ii, segs)
        q = np.flatnonzero(d < r)
        jj = ii[q]
        if len(jj):
            a = k * np.clip(1 - d[q] / r, 0, 1) ** 1.2 * (0.45 + 0.95 * self.nz_(jj, 16.0, (seed, 4.0, 2.0), 3))
            self.mixc(jj, self.lin(0x322C20)[None] * (0.85 + 0.3 * self.hi[jj])[:, None], np.clip(a, 0, 0.8))

    def ring_grime(self, ii, r0, r1, k=0.45, seed=0.0):
        """Kule halkasının çevresinde (r0'dan r1'e) yağlı koyu kir."""
        r = np.sqrt(self.x[ii] ** 2 + self.z[ii] ** 2)
        q = np.flatnonzero((r < r1) & (r > r0 - 0.08))
        jj = ii[q]
        n = self.nz_(jj, 11.0, (seed, 3.0, 5.0), 3)
        a = k * _ss(r1, r0, r[q]) * (0.35 + 1.1 * n)
        self.mixc(jj, self.lin(0x332D21)[None] * (0.85 + 0.3 * self.hi[jj])[:, None], np.clip(a, 0, 0.8))

    def run(self, cells, c, n, L, w, k=0.2, col=DARK_RUN, seed=0.0, off=0.006):
        """c noktasından düzlemde dümdüz aşağı inen ince akıntı: L boy, w yarı en."""
        n, v, t = _down(n)
        c = np.asarray(c, np.float32)
        e = c + v * L
        pad = 3.0 * w + off
        jj = cells.near(np.minimum(c, e) - pad, np.maximum(c, e) + pad)
        if not len(jj):
            return
        dx, dy, dz = self.x[jj] - c[0], self.y[jj] - c[1], self.z[jj] - c[2]
        u = dx * v[0] + dy * v[1] + dz * v[2]
        s = dx * t[0] + dy * t[1] + dz * t[2]
        o = dx * n[0] + dy * n[1] + dz * n[2]
        fc = self.nx[jj] * n[0] + self.ny[jj] * n[1] + self.nz[jj] * n[2]
        m = (np.abs(o) < off) & (u > -0.004) & (u < L) & (np.abs(s) < 3.0 * w) & (fc > 0.6)
        jj, u, s = jj[m], u[m], s[m]
        if not len(jj):
            return
        tt = u / L
        a = k * np.exp(-(s / (w * (0.85 + 0.25 * tt))) ** 2) * (1 - tt) ** 0.85 * np.clip(tt * 12 + 0.45, 0, 1)
        a = a * (0.70 + 0.60 * self.nz_(jj, 30.0, (2.0, seed, 5.0), 2, fy=8.0))
        self.mixc(jj, self.lin(col)[None] * (0.9 + 0.2 * self.hi[jj])[:, None], np.clip(a, 0, 0.6))

    def drips(self, cells, lines, seed=0.0):
        """Levhaların üst kenarından inen ince izler: dörtte üçü koyu, gerisi soluk pas. lines: (uç, uç, normal, adet, en kısa, en uzun, güç)."""
        q = 0
        for (a, b, n, m, L0, L1, k) in lines:
            a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
            for i in range(m):
                h = [float(_hash(seed + q * 1.37, 2.0 + j)) for j in range(5)]
                rusty = h[4] < 0.26
                self.run(cells, a + (b - a) * ((i + 0.10 + 0.80 * h[0]) / m), n, L0 + (L1 - L0) * h[1] ** 1.6, 0.0055 + 0.0085 * h[2],
                         k * (0.60 + 0.70 * h[3]) * (1.15 if rusty else 1.0), RUST_RUN if rusty else DARK_RUN, seed=seed + q * 0.73)
                q += 1

    def rivets(self, cells, k=1.0, share=0.62):
        """Perçin başları (kullanıcının görselleri): dipte ince koyu kir; dik yüzlerde çoğunun altından inen 3–9 cm'lik ince koyu iz, her beşte biri
        soluk pas."""
        nr = 0
        for q, (c, n, r) in enumerate(RIVETS):
            h = [float(_hash(q * 1.13 + 5.0, j)) for j in range(4)]
            c = np.asarray(c, np.float32)
            n, v, t = _down(n)
            jj = cells.near(c - 0.022, c + 0.022)
            if len(jj):
                d = np.stack([self.x[jj] - c[0], self.y[jj] - c[1], self.z[jj] - c[2]], -1)
                o = d @ n
                rr = np.sqrt(np.maximum((d * d).sum(-1) - o * o, 0))
                m = (np.abs(o) < 0.0035) & (rr < 0.022)
                jj, rr = jj[m], rr[m]
                self.mixc(jj, self.lin(0x2E281D), 0.52 * k * (0.6 + 0.6 * h[0]) * np.exp(-((rr - 1.05 * r) / 0.0055) ** 2))
            if h[2] > 0.70:                       # dibinde pas halkası
                jj = cells.near(c - 0.040, c + 0.040)
                if len(jj):
                    d = np.stack([self.x[jj] - c[0], self.y[jj] - c[1], self.z[jj] - c[2]], -1)
                    o = d @ n
                    rr = np.sqrt(np.maximum((d * d).sum(-1) - o * o, 0))
                    a = k * (0.34 + 0.30 * h[0]) * np.exp(-(rr / (0.013 + 0.010 * h[3])) ** 2) * (np.abs(o) < 0.009) * (0.45 + 1.0 * self.nz_(jj, 48.0, (q * 0.3, 1.0, 5.0), 2))
                    self.mixc(jj, self.lin(0x54382A)[None] * (0.85 + 0.3 * self.hi[jj])[:, None], np.clip(a, 0, 0.75))
            if abs(n[1]) < 0.80 and h[1] < share:
                rusty = h[2] < 0.12 or h[2] > 0.86
                self.run(cells, c + v * (0.7 * r), n, 0.035 + 0.110 * h[3] ** 1.7, 0.0060 + 0.0055 * h[2], k * (0.20 + 0.14 * h[0]) * (1.0 + 0.55 * float(_hash(math.floor(c[2] / 0.45) + 40.0, math.floor(c[0] / 0.5) + 3.0))), RUST_RUN if rusty else DARK_RUN, seed=q * 0.61)
                nr += 1
        print('PERCIN', len(RIVETS), 'akinti', nr)

    def even(self, wear, dust):
        """Koşucunun kendiliğinden eskitmesindeki geniş katmanları (0,3–0,6 m'lik açık-koyu lekeler, üst yüzlerin grileşmesi ve tozu, 5–12 cm
        eninde akıntı bantları) boyalı yüzlerde tersine çevirir: son renk bu kancada boyanandır (2026-12-25, ilk araçların notu: toz ve
        lekeler rengi yıkıyordu). Kenar aşınması, pas ve kuytu kiri koşucudan gelmeye devam eder. Düz levhalara saçılan açık gri çizik benekleri
        de söner (hi 0,55'in altına çekilir)."""
        ii = np.flatnonzero(self.cover & ((self.cls == PAINT) | (self.cls == BLACK)))
        f, W = self.P.fbm, float(wear)
        x, y, z, ny = self.x[ii], self.y[ii], self.z[ii], self.ny[ii]
        sc = (np.abs(f(x * 3 + 9, y * 30, z * 3, 2) - 0.5) < 0.005) & (self.hi[ii] > 0.52)
        self.P.hi[np.unravel_index(ii[sc], self.T)] = 0.52
        ii = np.flatnonzero(self.cover & (self.cls == PAINT))
        x, y, z, ny = self.x[ii], self.y[ii], self.z[ii], self.ny[ii]
        n2 = np.asarray(self.P.n2, np.float32).reshape(-1)[ii]
        m1 = f(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3)
        m2 = f(x * 0.6 + 4.2, y * 0.6 + 8.8, z * 0.6 + 1.3, 2)
        stk = f(x * 13 + 5.0, y * 0.55, z * 13, 3)
        stk2 = f(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3)
        up = np.clip((ny - 0.25) / 0.6, 0, 1)
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        cav = np.clip((0.92 - self.AOS[ii]) / 0.5, 0, 1)
        dn = f(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3)
        gnd = np.clip(1 - y / 1.1, 0, 1) ** 1.6 * (0.4 + 0.6 * f(x * 3.1 + 2, y * 3.1, z * 3.1 + 5, 3))
        dA = np.clip(0.6 * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * cav) + 0.55 * gnd + 0.125 * side * np.clip((stk2 - 0.58) / 0.2, 0, 1), 0, 0.88) * W
        DU = self.lin(dust)[None] * (0.82 + 0.36 * n2)[:, None]
        D_ = self.C[ii]
        E = np.maximum(D_ - DU * dA[:, None], 0.2 * D_) / (1 - dA)[:, None]
        E = E / (1 - 0.26 * W * side * np.clip((stk - 0.47) / 0.22, 0, 1))[:, None]
        fd = (0.14 + 0.26 * m1) * up * W
        tint = np.stack([1 + 0.07 * (m2 - 0.5), np.ones_like(m2), 1 - 0.07 * (m2 - 0.5)], -1)
        a = ((0.86 + 0.28 * m1) * (0.95 + 0.1 * n2) * (1 - fd))[:, None] * tint
        w = np.array([0.2126, 0.7152, 0.0722], np.float32)
        s0 = ((E - (0.008 * fd)[:, None]) / a) @ w
        s1 = (1.3 * fd[:, None] / a) @ w
        L = s0 / (1 + s1)
        self.C[ii] = np.clip((E - ((1.3 * L + 0.008) * fd)[:, None]) / a, 0, 1)

    def even_earth(self, ii, k=0.85):
        """EARTH sınıfının 14 cm'lik koyu-açık lekelerini söndürür (lastik, palet, susturucu)."""
        if len(ii):
            m = self.P.fbm(self.x[ii] * 7, self.y[ii] * 7, self.z[ii] * 7, 3)
            self.C[ii] = np.clip(self.C[ii] / ((0.72 + 0.56 * m) ** k)[:, None], 0, 1)

    # ---- ön başlık
    def hood(self, rest, seed=0.0):
        """Ön başlığın yanaklar arasında kalan dış yüzü (kullanıcının ön görseli): boyasız, kararmış sac; perçin şeridinin altından inen turuncuya çalan
        pas akıntıları, alt köşelerde pas; alt kenarı parlamış koyu çelik. Boyanan dokuları döndürür."""
        ax = np.abs(self.x)
        a_, b_ = FENDER[3], FENDER[4]
        c_ = FENDER[5]
        y0 = b_[1] + (c_[1] - b_[1]) * (HOOD_Z - b_[0]) / (c_[0] - b_[0])
        P = [(HOOD_Z, y0), b_, a_, FENDER[2], FENDER[1], FENDER[0]]
        ii = np.flatnonzero(rest & (self.cls == PAINT) & (self.z > HOOD_Z - 0.02) & (ax > HX - 0.004) & (ax < FENDER_X + 0.004) & (self.y > 0.640) & (self.y < 0.860))
        out = np.zeros(self.cover.shape, bool)
        if not len(ii):
            return out
        z, y = self.z[ii], self.y[ii]
        best, u, sd = np.full(len(ii), 9.0, np.float32), np.zeros(len(ii), np.float32), np.zeros(len(ii), np.float32)
        L = 0.0
        for (p, q) in zip(P, P[1:]):
            d = np.array([q[0] - p[0], q[1] - p[1]], np.float32)
            l = float(np.linalg.norm(d))
            d /= l
            s = np.clip((z - p[0]) * d[0] + (y - p[1]) * d[1], 0, l)
            ez, ey = z - p[0] - d[0] * s, y - p[1] - d[1] * s
            r = np.hypot(ez, ey)
            m = r < best
            best[m], u[m] = r[m], (L + s)[m]
            sd[m] = (ez * -d[1] + ey * d[0])[m]          # dışa (yukarı ve ileri) artı
            L += l
        face_ = (sd > 0.0004) & (best < 0.0036) & (z > HOOD_Z + 0.0004) & (ax[ii] > HX + 0.0085) & (ax[ii] < FENDER_X - 0.0062) & (self.nz[ii] > 0.15) & (self.ny[ii] > -0.15) & (u < L - 0.004)
        k = ii[face_]
        if len(k):
            uu = u[face_] / L
            w = (ax[k] - HX - 0.0085) / (FENDER_X - 0.0062 - HX - 0.0085)
            sg = np.where(self.x[k] > 0, 0.0, 5.0) + seed
            hi = self.hi[k][:, None]
            n = np.asarray(self.P.fbm(self.x[k] * 9 + sg, self.y[k] * 9 + 3.0, self.z[k] * 9, 3), np.float32)
            f = np.asarray(self.P.fbm(self.x[k] * 44 + sg, self.y[k] * 44, self.z[k] * 44 + 7.0, 3), np.float32)
            self.mixc(k, self.lin(0x3B352D)[None] * (0.70 + 0.6 * hi), 0.94)
            self.mixc(k, self.lin(0x25221D)[None] * (0.85 + 0.3 * hi), 0.60 * _ss(0.48, 0.66, n))
            self.mixc(k, self.lin(0x575146)[None] * (0.85 + 0.3 * hi), 0.26 * _ss(0.54, 0.70, f) * _ss(0.36, 0.56, n))
            # Pas: şeridin hemen altı, alt köşeler, yanakların dibi
            v = np.asarray(self.P.fbm(self.x[k] * 58 + sg, self.y[k] * 3.0 + 2.0, self.z[k] * 3.0, 3), np.float32)
            v2 = np.asarray(self.P.fbm(self.x[k] * 170 + sg, self.y[k] * 6.0 + 5.0, self.z[k] * 6.0, 2), np.float32)
            ve = np.asarray(self.P.fbm(self.x[k] * 95 + sg, self.y[k] * 0 + 9.0, self.z[k] * 0 + 4.0, 2), np.float32)
            self.mixc(k, self.lin(0x5B3F27)[None] * (0.8 + 0.4 * hi), 0.62 * np.exp(-uu * L / 0.012) * (0.35 + 1.0 * v))
            e = np.minimum(w, 1 - w) * (FENDER_X - HX - 0.015)
            c = np.exp(-(e / 0.030) ** 1.5) * _ss(0.42, 0.88, uu) + 0.45 * np.exp(-e / 0.007)
            self.mixc(k, self.lin(0x5E4224)[None] * (0.8 + 0.4 * hi), np.clip(0.80 * c * (0.45 + 0.9 * n), 0, 0.8))
            # Akıntılar: (yer, yarı en, boy, güç) içten dışa; iki yanda ayrı
            for sx, RUNS in ((1, ((0.34, 0.015, 0.95, 0.85), (0.47, 0.014, 0.72, 0.90), (0.40, 0.030, 0.30, 0.75), (0.65, 0.010, 0.36, 0.55), (0.77, 0.013, 0.62, 0.72), (0.17, 0.009, 0.24, 0.60),
                                     (0.90, 0.007, 0.30, 0.45))),
                             (-1, ((0.46, 0.018, 0.80, 0.70), (0.41, 0.009, 0.98, 0.66), (0.65, 0.011, 0.50, 0.68), (0.83, 0.016, 0.72, 0.62), (0.93, 0.010, 0.34, 0.48), (0.20, 0.009, 0.26, 0.42)))):
                h = np.flatnonzero(np.sign(self.x[k]) == sx)
                if not len(h):
                    continue
                kh, uh, wh, hh = k[h], uu[h], w[h] * (FENDER_X - HX - 0.015), self.hi[k[h]][:, None]
                vh, eh = v[h] * (0.45 + 1.1 * _ss(0.30, 0.62, v2[h])), 0.45 + 1.05 * _ss(0.28, 0.72, ve[h])
                wob = 0.006 * (np.asarray(self.P.fbm(uh * 7 + 3.0, wh * 0 + sx, wh * 0 + seed, 2), np.float32) - 0.5)
                for q, (c0, hw, ln, a) in enumerate(RUNS):
                    le = ln * eh                              # ucu tel tel
                    tt = np.clip(uh / le, 0, 1)
                    ww = hw * (1.05 - 0.62 * tt)
                    al = a * np.exp(-np.abs((wh + wob - c0 * (FENDER_X - HX - 0.015)) / ww) ** 2.6) * (1 - tt) ** 0.45 * (uh < le) * (0.30 + 0.85 * vh)
                    self.mixc(kh, self.lin((0x6C4A2B, 0x5E4128, 0x73522F)[q % 3])[None] * (0.75 + 0.5 * hh), np.clip(al, 0, 0.80))
            out[k] = True
        # Alt kenarın yuvarlak dudağı: koyu çelik, tepesi sürtünmeden açılmış
        p = FENDER[0]
        r = np.hypot(z - p[0], y - p[1])
        j = ii[(r < 0.0090) & ~face_ & (ax[ii] > HX + 0.0085) & (ax[ii] < FENDER_X - 0.0062)]
        if len(j):
            m = self.nz_(j, 38.0, (2.0, 6.0, seed), 3)
            self.mixc(j, self.lin(0x38332B)[None] * (0.8 + 0.4 * self.hi[j])[:, None], 0.94)
            self.mixc(j, self.lin(0x6F6658), 0.42 * _ss(0.50, 0.66, m) * np.clip(self.ny[j] + 0.6 * self.nz[j], 0, 1))
            self.mixc(j, self.lin(0x5B3F27), 0.45 * _ss(0.52, 0.40, m))
            out[j] = True
        return out

    # ---- kir
    def weather(self, base, mud=0.70, seed=0.0):
        """Kir yalnız alt gövdede, yürüyüş takımında ve çamurluklarda: koyu lastik, parlamış palet dişleri, koyu girintiler, dış yüzlerde ince kuru
        çamur filmi; çamurluk altında kabuk ve pas; paslı susturucu, egzoz isi."""
        x, y, z = self.x, self.y, self.z
        ax = np.abs(x)
        fy = _fend(z)
        pnt = self.cls == PAINT
        trk = base & self.mark(TRACK_C)
        ki = np.flatnonzero(trk)
        self.tracks(ki, mudk=0.72, seed=seed)
        self.even_earth(ki[self.cls[ki] == EARTH])
        mufm = base & self.mark(MUF_C)
        mi = np.flatnonzero(mufm)
        self.muffler(mi, outs=[(o, r) for (o, d, r) in EXHAUST_OUT], seed=seed)
        self.even_earth(mi, 0.9)
        tyre = base & self.mark(TYRE_C) & (self.cls == RUBBER) & (y < 0.78) & (ax > 0.80)
        ti = np.flatnonzero(tyre)
        tread = np.abs(self.nx[ti]) < 0.45
        tn = self.nz_(ti, 7.0, (3.0, 1.0, 2.0), 2)
        self.C[ti] *= 1.10
        self.mixc(ti, self.lin(0x5A503E)[None] * (0.85 + 0.3 * self.hi[ti])[:, None], np.where(tread, 0.20 + 0.26 * tn, 0.14 + 0.16 * tn))
        rest = base & ~trk & ~mufm & ~tyre & self.cover
        below = y < fy - 0.008
        out_ = (ax > HX - 0.03) | (z > 2.02) | (z < -0.90)
        geo = rest & (ax > HX + 0.022) & (y < fy - 0.03)                 # tekerler, bojiler, dişli, makara
        # Alt gövde levhaları: yağlı, tozla karışık kahve kir; yukarı doğru biter
        li = np.flatnonzero(rest & pnt & below & out_ & ~geo)
        self.grime(li, top=0.94, k=0.58, seed=seed)
        # Yürüyüş takımı: kahveye çalan boya, dış yüzlerde ince açık film, girintide koyu
        gi = np.flatnonzero(geo & pnt)
        gn = self.nz_(gi, 5.0, (3.0 + seed, 6.0, 1.0), 3)
        self.mixc(gi, self.lin(0x4A4130)[None] * (0.9 + 0.2 * self.hi[gi])[:, None], 0.26 + 0.34 * gn)
        face_ = np.clip((self.nx[gi] * np.sign(x[gi]) - 0.55) / 0.35, 0, 1) + 0.7 * np.clip((self.ny[gi] - 0.5) / 0.4, 0, 1)
        open_ = np.clip((self.AOS[gi] - 0.78) / 0.16, 0, 1)
        self.mixc(gi, self.lin(0x847960)[None] * (0.86 + 0.28 * self.hi[gi])[:, None], np.clip(face_, 0, 1) * open_ * (0.05 + 0.34 * _ss(0.38, 0.68, gn)))
        self.mixc(gi, self.lin(0x1D1913), 0.66 * np.clip((0.90 - self.AOS[gi]) / 0.42, 0, 1))
        ga = np.flatnonzero(rest & (y < fy - 0.03) & (ax > HX - 0.02))
        amt = self.gear_mud(ga, wheels_of(), k=0.72 * mud, seed=seed)
        self.apply_mud(ga, amt, film=0.22, cake=0.66, dry=Z.MUD_MID)
        tl = np.flatnonzero(tyre & (y < 0.12))
        self.mixc(tl, self.lin(Z.MUD_MID)[None] * (0.8 + 0.4 * self.hi[tl])[:, None], 0.45 * _ss(0.12, 0.03, y[tl]) * self.nz_(tl, 9.0, (1.0, 5.0, 3.0), 2))
        self.set_cls(ti, EARTH)
        self.even_earth(ti, 0.9)
        self.GL[ti] += 0.05
        # Çamurluğun altı ve ön başlığın içi: koyu kabuk, yer yer pas (kullanıcının ön görseli)
        fu = rest & (self.cls == PAINT) & (ax > HX + 0.004) & (ax < FENDER_X - 0.006) & (np.abs(y - fy) < 0.014) & (self.ny < -0.25)
        fu |= rest & (self.cls == PAINT) & (z > 2.30) & (ax > HX + 0.004) & (ax < FENDER_X - 0.006) & (self.nz < -0.25) & (y < 0.86)
        fu |= rest & (self.cls == PAINT) & (z < -1.0) & (ax > HX + 0.004) & (y < 0.755) & (self.nz > 0.25)
        fi = np.flatnonzero(fu)
        fn = self.nz_(fi, 6.0, (4.0, 1.0, 6.0), 3)
        self.mixc(fi, self.lin(0x2F281F)[None] * (0.8 + 0.4 * self.hi[fi])[:, None], 0.62 + 0.3 * fn)
        self.mixc(fi, self.lin(0x6B452C)[None] * (0.8 + 0.4 * self.hi[fi])[:, None], 0.38 * _ss(0.52, 0.72, self.nz_(fi, 14.0, (9.0, 2.0, 3.0), 3, fy=5.0)))
        # Çamurluk üstü: gövdenin dibinde ve uçlarda ince toz (dış yüzünde aşağı doğru)
        ho = self.hood(rest, seed) if HOOD_DARK else np.zeros_like(rest)
        fd = np.flatnonzero(rest & (self.cls == PAINT) & (ax > HX) & (ax < FENDER_X + 0.004) & (y > fy - 0.040) & (y < fy + 0.012) & ~fu & ~ho)
        dn = self.nz_(fd, 4.0, (6.0, 1.0, 2.0), 3)
        a = 0.06 + 0.22 * _ss(0.84, 0.72, ax[fd]) + 0.16 * _ss(2.05, 2.40, z[fd]) + 0.14 * _ss(-0.70, -0.98, z[fd])
        self.mixc(fd, self.lin(0x7C7158)[None] * (0.86 + 0.28 * self.hi[fd])[:, None], np.clip(a * (0.25 + 1.0 * dn), 0, 0.36) * np.clip((self.ny[fd] + 0.2) / 0.5, 0.35, 1))
        # Burnun ve arka levhanın yalnız en altı
        no = rest & (self.cls == PAINT) & (((z > 2.05) & (self.nz > 0.2)) | ((z < -0.92) & (y < 0.86) & (self.nz < -0.2))) & (y < 0.60) & (ax < 0.74)
        nj = np.flatnonzero(no)
        na = _ss(0.56, 0.34, y[nj]) * (0.05 + 0.55 * self.nz_(nj, 5.0, (3.0, 7.0, 2.0), 3))
        self.mixc(nj, self.lin(0x4C402E)[None] * (0.85 + 0.3 * self.hi[nj])[:, None], np.clip(1.3 * na * mud, 0, 0.7))
        # Alt gövdede ince toz
        di = np.flatnonzero(rest & (self.cls == PAINT) & below & out_ & ~geo)
        self.dust(di, k=0.12, top=0.90)
        # Egzoz çıkışının isi
        bi = np.flatnonzero(base & ~mufm & (z < -0.95) & (x < -0.40))
        for (o, d, r) in EXHAUST_OUT:
            self.soot(bi, (o[0] + 0.10, o[1] + 0.02, o[2] - 0.10), 0.24, up=1.5, k=0.55)

    def fittings(self, base):
        """Takımlar: bronz-kahve söndürücü, kirli branda, paslı zincir."""
        ei = np.flatnonzero(base & self.mark(BRONZE_C))
        if len(ei):
            n = self.nz_(ei, 14.0, (3.0, 1.0, 5.0), 3)
            self.mixc(ei, self.lin(0x38291E), 0.70 * _ss(0.46, 0.68, n))
            self.mixc(ei, self.lin(0x7A6149), 0.30 * _ss(0.58, 0.40, n) * np.clip(self.ny[ei], 0, 1))
            self.GL[ei] += 0.16
        ci = np.flatnonzero(base & (self.cls == CANVAS))
        if len(ci):
            n, m = self.nz_(ci, 5.0, (1.0, 7.0, 3.0), 3), self.nz_(ci, 16.0, (6.0, 2.0, 1.0), 3)
            self.mixc(ci, self.lin(0x3E3527)[None] * (0.9 + 0.2 * self.hi[ci])[:, None], np.clip(0.50 * _ss(0.46, 0.70, n) + 0.28 * _ss(0.52, 0.72, m), 0, 0.7))


def _box_edges(x0, x1, y0, y1, z0, z1):
    """Dik kutunun dış kenarları (üst dört, köşe dört)."""
    c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    return ([((a[0], y1, a[1]), (b[0], y1, b[1])) for a, b in zip(c, c[1:] + c[:1])], [((a[0], y0, a[1]), (a[0], y1, a[1])) for a in c],
            [((a[0], y0, a[1]), (b[0], y0, b[1])) for a, b in zip(c, c[1:] + c[:1])])


def paint_hull(Q, base):
    """Gövde ve kutu: tek renk boya; levha tonları, kenarlarda ince pas, akıntılar, halka ve dip kiri; sonra alt gövdenin kiri."""
    Q.fittings(base)
    pi = np.flatnonzero(base & (Q.cls == PAINT))
    Q.plates(pi)
    Q.tone(pi)
    bx0, bx1, bz0, bz1, by = BOX
    # Kutunun kenarları (kullanıcının görselleri): üst kenarda ve köşelerde aşınmış, paslı kaynak; dipteki dikişte daha az
    bi = np.flatnonzero(base & (Q.cls == PAINT) & (Q.y > ROOF_Y - 0.02) & (Q.x > bx0 - 0.03) & (Q.x < bx1 + 0.03) & (Q.z > bz0 - 0.03) & (Q.z < bz1 + 0.03))
    top, cor, bot = _box_edges(bx0, bx1, ROOF_Y + 0.003, by - 0.002, bz0, bz1)
    Q.edge_wear(bi, top, k=1.0, drop=0.190, chips=0.55)
    Q.edge_wear(bi, cor, k=0.95, drop=0.070, seed=3.0, chips=0.40)
    Q.edge_wear(bi, bot, k=0.90, seed=6.0, wmax=0.005)
    # Çamurluk dudakları: üst kenar ve alttaki kıvrım
    F = [q for q in FENDER if q[0] < 2.46]
    fi = np.flatnonzero(base & (Q.cls == PAINT) & (np.abs(Q.x) > FENDER_X - 0.035) & (np.abs(Q.y - _fend(Q.z)) < 0.06))
    for sx in (1, -1):
        Q.edge_wear(fi, [((sx * FENDER_X, a[1] + 0.001, a[0]), (sx * FENDER_X, b[1] + 0.001, b[0])) for a, b in zip(F, F[1:])], k=0.85, seed=11.0 + sx, wmax=0.005)
        Q.edge_wear(fi, [((sx * FENDER_X, a[1] - 0.034, a[0]), (sx * FENDER_X, b[1] - 0.034, b[0])) for a, b in zip(F[4:], F[5:])], k=0.6, seed=14.0 + sx, wmax=0.004)
    # Ön başlık: hilal yanakların dış kavisi, perçin şeridinin iki kenarı
    AO_ = [(2.462, 0.644), (2.481, 0.654), (2.491, 0.690), (2.477, 0.744), (2.449, 0.792), (2.417, 0.827), (2.380, 0.851), (2.340, 0.861)]
    hi_ = np.flatnonzero(base & (Q.cls == PAINT) & (Q.z > 2.27) & (np.abs(Q.x) > HX - 0.01) & (Q.y > 0.62) & (Q.y < 0.90))
    for sx in (1, -1):
        for xc in (FENDER_X - 0.0036, HX + 0.0060):
            Q.edge_wear(hi_, [((sx * xc, a[1], a[0]), (sx * xc, b[1], b[0])) for a, b in zip(AO_, AO_[1:])], k=0.95, seed=40.0 + sx + xc, wmax=0.004)
        for (zz, kk) in ((2.290, 0.70), (HOOD_Z, 1.0)):
            yy = fender_y(zz) + 0.0045
            Q.edge_wear(hi_, [((sx * (HX + 0.0085), yy, zz), (sx * (FENDER_X - 0.0062), yy, zz))], k=kk, seed=44.0 + sx + zz, wmax=0.0035)
    # Öteki kenarlar: burun levhası, hava çıkış kanalı, panjurlar, far kutuları, arka sandık, arka levhanın alt kenarı
    oi = np.flatnonzero(base & (Q.cls == PAINT) & (Q.y > 0.30))
    Q.edge_wear(oi, [((-0.733, 0.852, 2.2085), (0.733, 0.852, 2.2085)), ((-0.733, 0.340, 2.107), (0.733, 0.340, 2.107)), ((-0.733, 0.340, 2.107), (-0.733, 0.852, 2.2085)),
                     ((0.733, 0.340, 2.107), (0.733, 0.852, 2.2085))], k=0.7, seed=21.0, wmax=0.004)
    Q.edge_wear(oi, [((-0.934, 1.190, 0.062), (-0.934, 1.190, 1.480)), ((-0.934, 1.164, 0.062), (-0.934, 1.164, 1.480)), ((-0.938, 1.206, 0.059), (-0.760, 1.346, 0.059)),
                     ((-0.670, 1.385, 0.062), (-0.670, 1.385, 1.480)), ((-0.670, 1.412, -0.770), (-0.670, 1.412, 0.055))], k=0.75, seed=24.0, wmax=0.004)
    lv = []
    for ((za, ya), (zb, yb), xo, xt, xb) in (((1.506, 1.378), (1.872, 1.238), -0.790, -0.117, -0.220), ((1.918, 1.206), (2.247, 1.042), -0.770, -0.233, -0.410)):
        q = [(xo, ya, za), (xt, ya, za), (xb, yb, zb), (xo, yb, zb)]
        lv += list(zip(q, q[1:] + q[:1]))
    Q.edge_wear(oi, lv, k=0.75, seed=27.0, wmax=0.004)
    for (x0, x1, y0, y1, z0, z1) in ((HX, 0.862, 1.150, 1.318, 1.154, 1.392), (-0.862, -HX, 1.148, 1.308, 1.487, 1.600)):
        a, b, c = _box_edges(x0, x1, y0, y1, z0, z1)
        Q.edge_wear(oi, a + b, k=0.6, seed=30.0 + x0, wmax=0.004)
    e = slp(0.0, SL_L)
    Q.edge_wear(oi, [((-0.300, 1.094, -1.306), (0.200, 1.094, -1.306)), ((-0.704, 1.130, -1.312), (-0.300, 1.130, -1.312)), ((-0.300, 0.940, -1.309), (0.200, 0.940, -1.309)),
                     ((-HX, e[1], e[2]), (HX, e[1], e[2])), ((HX, ROOF_Y, -0.775), (HX, e[1], e[2])), ((-HX, ROOF_Y, -0.775), (-HX, e[1], e[2]))], k=0.7, seed=33.0, wmax=0.004)
    # Dip kiri: kutunun tavana, çamurluğun gövdeye oturduğu yer; kulenin halkası
    Q.foot(oi, [((bx0, ROOF_Y, bz1), (bx1, ROOF_Y, bz1)), ((bx0, ROOF_Y, bz0), (bx0, ROOF_Y, bz1))], 0.055, 0.42, seed=2.0)
    G = [q for q in FENDER if q[0] < 2.17]
    for sx in (1, -1):
        Q.foot(oi, [((sx * HX, a[1] + 0.002, a[0]), (sx * HX, b[1] + 0.002, b[0])) for a, b in zip(G, G[1:])], 0.060, 0.40, seed=5.0 + sx)
    Q.ring_grime(np.flatnonzero(base & (Q.cls == PAINT) & (np.abs(Q.y - by) < 0.006)), 0.676, 0.760, 0.46, seed=3.0)
    # İnce, dümdüz izler: kutunun üst kenarından ve dip dikişinden, gövde yanlarından, arka levhadan, kanaldan
    ce = Cells(Q, pi)
    Q.drips(ce, [((bx1, by - 0.004, bz1), (bx1, by - 0.004, bz0), LEFT, 17, 0.04, 0.26, 0.23), ((bx0, by - 0.004, bz1), (bx0, by - 0.004, bz0), RIGHT, 17, 0.04, 0.26, 0.23),
                 ((bx0, by - 0.004, bz1), (bx1, by - 0.004, bz1), FWD, 15, 0.05, 0.28, 0.24), ((bx0, by - 0.004, bz0), (bx1, by - 0.004, bz0), BACK, 14, 0.04, 0.26, 0.23),
                 ((HX, 1.358, 1.33), (HX, 1.358, -0.76), LEFT, 20, 0.05, 0.34, 0.20), ((-HX, 1.340, -0.10), (-HX, 1.340, -0.76), RIGHT, 5, 0.05, 0.24, 0.18),
                 (slp(-0.68, 0.01), slp(0.68, 0.01), tuple(SL_N), 16, 0.06, 0.42, 0.20), ((-0.934, 1.186, 0.09), (-0.934, 1.186, 1.46), RIGHT, 12, 0.012, 0.024, 0.26),
                 ((-0.70, 0.845, 2.2075), (0.70, 0.845, 2.2075), (0, -0.196, 0.980), 14, 0.05, 0.30, 0.18), ((0.02, 1.355, 1.362), (0.70, 1.355, 1.362), (0, 0.05, 1.0), 8, 0.04, 0.16, 0.20),
                 ((-0.300, 1.090, -1.309), (0.195, 1.090, -1.309), BACK, 6, 0.03, 0.12, 0.22), ((-0.700, 1.126, -1.315), (-0.300, 1.126, -1.315), BACK, 5, 0.03, 0.14, 0.22)], seed=1.0)
    for q, (c, n, L, w, k) in enumerate((((0.16, by - 0.004, bz1), FWD, 0.13, 0.013, 0.34), ((-0.05, by - 0.004, bz1), FWD, 0.09, 0.010, 0.26), ((-0.33, by - 0.004, bz1), FWD, 0.15, 0.012, 0.32),
                                        ((0.36, by - 0.004, bz1), FWD, 0.08, 0.015, 0.26), ((bx0, by - 0.004, -0.42), RIGHT, 0.14, 0.014, 0.30), ((bx0, by - 0.004, -0.10), RIGHT, 0.10, 0.011, 0.26),
                                        ((bx1, by - 0.004, 0.36), LEFT, 0.15, 0.013, 0.30), ((bx1, by - 0.004, -0.30), LEFT, 0.09, 0.012, 0.26), ((0.22, by - 0.004, bz0), BACK, 0.12, 0.012, 0.28))):
        Q.run(ce, c, n, L, w, k, 0x8A5F38, seed=90.0 + q)
    Q.rivets(ce)
    Q.scratches(ce, [((bx1, by - 0.03, bz1 - 0.05), (bx1, by - 0.03, bz0 + 0.05), LEFT, 0.30, 4), ((bx0, by - 0.03, bz1 - 0.05), (bx0, by - 0.03, bz0 + 0.05), RIGHT, 0.30, 4),
                     ((bx1 - 0.05, by - 0.03, bz1), (bx0 + 0.05, by - 0.03, bz1), FWD, 0.30, 3), ((bx1 - 0.05, by - 0.03, bz0), (bx0 + 0.05, by - 0.03, bz0), BACK, 0.30, 3),
                     ((HX, 1.34, 1.10), (HX, 1.34, -0.74), LEFT, 0.38, 7), (slp(0.62, 0.05), slp(-0.05, 0.05), tuple(SL_N), 0.60, 4)], seed=3.0)
    Q.weather(base)
