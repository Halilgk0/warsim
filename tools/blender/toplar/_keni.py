# Tip 98 hafif tank Ke-Ni (九八式軽戦車 ケニ) gövdesi ve yürüyüş takımı (2026-12-25): So-Ki (soki) bu modülü alır:
#     import os, sys
#     sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#     import _keni as H
# Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0 paletin tırnak uçları; köken topun dönüş ekseni.
# Ölçüler: belgeli boy 4,11 m ve en 2,12 m; ara ölçüler kullanıcının görsellerinden kamera kalibrasyonuyla (±3 cm), burun, tekerler ve
# palet Ke-Ni'nin dönem fotoğrafından (S/arac/ref/soki/keni_a.jpg). Ayrıntı S/arac/cikti/soki/plan.md, kaynaklar ref/soki/kaynak.txt.
#   - Tekne x ±0,67; burunda silindirik tambur (dişli kutusu), üstünde 15,6° eğik ön üst levha; düz, kaynaklı (gömme başlı vidalar).
#   - Altı küçük çift lastikli teker üç salıncakta (dışta kanal kesitli kol, ortada kapaklı pivot, dış yay yok); üç dönüş makarası;
#     önde 20 dişli tahrik dişlisi (son tahrik gövdesi burnun köşesinde), arkada 8 delikli avara.
#   - Palet: tam enli tırnak çubuğu, iki pencereli yamuk gövde, ortada kılavuz dişi. Düzey 0 düz kuşak, 1 dış kabartma ve dişler, 2 pimler.
#   - Çamurluklar önde ve arkada ayrı; sağ arkada tel kafesli susturucu, solda kürek ve levye.
# Genel yardımcılar (_pz1.py: Drop, Split, slab, lathe_o, nut, Paint katmanları...) salt okunur alınır; o dosyaya dokunulmadı.
import math
import os
import random
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _pz1 as Z1
from _pz1 import (Drop, Split, Weld, face, flat, sheet, loft, lathe_o, lathe_s, disc, plane_M, slab, wpt,
                  u_handle, look_m, spokes, UP, DOWN, FWD, BACK, LEFT, RIGHT, TRACK_C, MUF_C, WOOD2_C, LENS_C, RED_C, TYRE_C, WIN_C)


SPOTS = []                              # (dünyadaki yer, normal, yarıçap, parça): cıvata, perçin, menteşe; boyada altlarından akıntı iner


SEAMS = []                              # (dünyadaki uç, uç, parça): kaynak dikişleri; boyada iki yanında kir toplanır
GEO = {}                                # kurulan top (boyada levha kenarları geometriden okunur)


def spot(g, c, normal, r):
    nm = g.parts[g._part]
    if nm in ('base', 'yaw'):
        SPOTS.append((tuple(g.world(c)), tuple(g.wdir(normal)), r, nm))


# ================================================================ bağlantı elemanları: hepsi tek UV adası (yan yüzlerin eğimi 45°'yi aşmaz)
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen başlı cıvata: c yüzeyde, normal dışa, s anahtar ağzı. Küçükler (düzey 2) basık kesik piramit; büyükler _pz1'inki."""
    if lvl < 2:
        return Z1.nut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)
    h = min(h or 1.0, s * 0.34)
    if cls == PAINT:
        spot(g, c, normal, s * 0.5)
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        cyl(Drop(g, (0, 0, -1)), (0, 0, h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, r2=0.40 * s / math.sqrt(3))


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl, washer=washer)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nn = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(nn), s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yassı başlı perçin."""
    if cls == PAINT:
        spot(g, c, normal, r)
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        lathe_o(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.62, r * 0.34), (0.0, r * 0.50)], 'prof', col, cls, n=6)


def weld(g, pts, r=0.0055, out=(0, 1, 0), col=None, lvl=1):
    """Kaynak dikişi: iki yüzlü alçak sırt (tırtılı P_WELD deseninden); out: dikişin dışa bakan yönü (levha normallerinin ortası)."""
    P = [Vector(p) for p in pts]
    out = Vector(out).normalized()
    W = [tuple(g.world(tuple(p))) for p in P]
    SEAMS.extend((a, b, g.parts[g._part]) for a, b in zip(W, W[1:]))
    bm = bmesh.new()
    R = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        o = (out - t * out.dot(t)).normalized()
        sd = t.cross(o)
        R.append([bm.verts.new(p + sd * (k * r * 1.25) + o * h) for (k, h) in ((-1, -r * 0.25), (0, r * 0.85), (1, -r * 0.25))])
    for A, B in zip(R, R[1:]):
        for k in (0, 1):
            f = bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
            f.normal_update()
            if f.normal.dot(out) < 0:
                f.normal_flip()
    g.put(bm, col, PAINT, P_WELD, lvl=lvl)


# ================================================================ ölçüler
TRACK_X = 0.875                        # palet ortası
BAND_W = 0.109                         # düzey 0 kuşağının yarı eni
W_BODY, W_BAR = 0.112, 0.125           # bakla gövdesinin ve tırnak çubuğunun yarı eni
T_IN, T_OUT, GR = 0.009, 0.007, 0.017  # pim çizgisinden iç yüz, dış yüz, tırnak yüksekliği
PIN_Y = T_OUT + GR
HORN = (0.046, 0.026, 0.044)           # kılavuz dişi: yükseklik, en, taban boyu
HORN_S = -0.012                        # dişin bakla boyunca yeri (gövdenin ortası)
WHEEL_R, WHEEL_HW, WHEEL_DX = 0.200, 0.031, 0.053
WHEEL_Y = PIN_Y + T_IN + WHEEL_R
PIVOTS_Z = (1.21, 0.22, -0.77)
PIVOT_DZ, PIVOT_Y = 0.257, 0.297
WHEELS_Z = tuple(sorted(p + s * PIVOT_DZ for p in PIVOTS_Z for s in (-1, 1)))
SPROCKET = (1.985, 0.550)
TEETH = 20
IDLER = (-1.600, 0.385)
IDLER_R = 0.230
ROLLERS = ((1.236, 0.625), (0.222, 0.575), (-0.792, 0.525))
ROLLER_R = 0.110
SAGS = (0.030, 0.054, 0.050, 0.030)    # üst kolun sarkması: dişli → 1. makara, makaralar arası, 3. makara → avara
N_LINKS = 118

HULL_X = 0.67
BELLY = 0.28
BOW = (1.89, 0.600, 0.152)             # burun tamburu: merkez (z, y), yarıçap
GL0 = (1.929, 0.747)                   # tamburun üst dikişi (z, y)
GL1 = (1.200, 0.950)                   # ön üst levhanın bittiği yer (ön levhanın ayağı)
GL_T = (GL1[1] - GL0[1]) / (GL0[0] - GL1[0])
GL_N = Vector((0.0, 1.0, GL_T)).normalized()
GL_D = Vector((0.0, -GL_T, 1.0)).normalized()      # levha boyunca öne-aşağı
FENDER_X = 1.06
FENDER_T = 0.004
Z_COMP = -0.97                         # savaş bölmesinin arka duvarı
DK0, DK1 = (-0.970, 1.200), (-1.720, 0.770)        # motor güvertesi: üst ve alt kenar (z, y)
DK_W = (0.616, 0.663)                  # güvertenin yarı eni (üstte, altta)
MUF = (-0.835, 1.062, -1.150, -1.780)  # susturucu: x, y, ön uç z, arka uç z
MUF_R, CAGE_R = 0.092, 0.122

SM = 0x43464A                          # işlenmiş koyu çelik
CLOTH_C = 0x4A5140                     # yeşil-gri minder kumaşı

TRACK_LINKS = []                       # kurulan baklalar (merkez, ex, ey, ez, boy) dünya çerçevesinde: paint kancası
EXHAUST_OUT = []                       # egzoz çıkışları (ağız, yön, yarıçap)
rnd = random.Random(98)


def glacis_y(z):
    return GL0[1] + (GL0[0] - z) * GL_T


def gl(x, z, h=0.0):
    """Ön üst levhanın üstünde, yüzeyden h yukarıda nokta."""
    return Vector((x, glacis_y(z), z)) + GL_N * h


def fender_y(z):
    P = [(0.55, 0.936), (1.00, 0.952), (1.40, 0.972), (1.72, 0.992), (1.90, 0.992), (2.02, 0.968), (2.09, 0.936), (2.14, 0.900)]
    return float(np.interp(z, [p[0] for p in P], [p[1] for p in P]))


def rear_fender_y(z):
    P = [(-1.88, 0.796), (-1.80, 0.836), (-1.68, 0.872), (-1.50, 0.900), (-1.20, 0.922), (-0.80, 0.934), (-0.34, 0.936)]
    return float(np.interp(z, [p[0] for p in P], [p[1] for p in P]))


# ================================================================ palet
def sprocket_pitch_r(pitch):
    return pitch / (2 * math.sin(math.pi / TEETH))


def track_nodes(pitch):
    nodes = [((z, WHEEL_Y), WHEEL_R + T_IN, 0.0) for z in WHEELS_Z]
    nodes.append((SPROCKET, sprocket_pitch_r(pitch), SAGS[0]))
    for i, (z, y) in enumerate(ROLLERS):
        nodes.append(((z, y), ROLLER_R + T_IN, SAGS[i + 1]))
    nodes.append((IDLER, IDLER_R + T_IN, 0.0))
    return nodes


_PINS = {}


def track_pins():
    if 'p' in _PINS:
        return _PINS['p']
    pitch = 0.0745
    for _ in range(10):
        pitch = Z1.loop_len(Z1.track_loop(track_nodes(pitch))) / N_LINKS
    pts = Z1.track_loop(track_nodes(pitch))
    pins = Z1.resample(pts, N_LINKS, 0.31)
    print('KENI palet: bakla %d, adım %.4f, çevre %.3f, dişli bölüm yarıçapı %.4f' % (N_LINKS, pitch, Z1.loop_len(pts), sprocket_pitch_r(pitch)))
    _PINS['p'] = (pins, pitch)
    return pins, pitch


# Baklanın dış yüzü: (yarı en, kenar, pencere, orta) yükseklikleri; yan bakışta tırnak üçgen diş gibi (kullanıcı görseli 1, keni_a.jpg)
_BODY = (W_BODY, 0.0, -0.005, 0.005)
_BAR = (W_BAR, GR, GR, GR)
_ST = ((0.0, _BODY), (0.30, _BODY), (0.52, _BAR), (0.68, _BAR), (0.90, _BODY))


def _section(W, he, hw, hc):
    half = [(BAND_W, -T_IN), (W, -T_IN), (W, T_OUT + he), (0.090, T_OUT + he), (0.082, T_OUT + hw), (0.040, T_OUT + hw), (0.030, T_OUT + hc)]
    return [(-a, b) for (a, b) in half] + [(a, b) for (a, b) in reversed(half)]


def _rings(p0, p1, n0, xc):
    u = (p1 - p0).normalized()
    nn = Vector((u.y, -u.x))
    out = []
    for (t, k) in _ST:
        q = p0 + (p1 - p0) * t
        nrm = n0 if t == 0.0 else nn
        sec = _section(*k)
        out.append(([(xc + a, q.y + b * nrm.y, q.x + b * nrm.x) for (a, b) in sec], Vector((0.0, nrm.y, nrm.x)), sec))
    return out


def track(g, xc, pins):
    """Düzey 0: düz kuşak (iç yüz, yanlar, aşağı bakmayan yerde kabartmanın 4 mm altında dış örtü); düzey 1: dış kabartma (tırnaklar,
    pencereler, orta göbek), kılavuz dişleri; düzey 2: dış yandaki pim uçları."""
    n = len(pins)
    nrm = []
    for i in range(n):
        ua = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        nrm.append(Vector((ua.y, -ua.x)))
    rings = [_rings(pins[i], pins[(i + 1) % n], nrm[i], xc) for i in range(n)]
    step = 10
    for i0 in range(0, n, step):
        rr = []
        for i in range(i0, min(n, i0 + step)):
            rr += rings[i]
        rr.append(rings[min(n, i0 + step) % n][0])
        with g.lvl(1):
            Z1._belt_put(g, rr, TRACK_C, PAINT, edges=range(len(rr[0][0]) - 1))
    # Düz kuşak
    sec = [(-BAND_W, T_OUT - 0.004), (BAND_W, T_OUT - 0.004), (BAND_W, -T_IN), (-BAND_W, -T_IN)]
    flatr = [([(xc + a, pins[i].y + b * nrm[i].y, pins[i].x + b * nrm[i].x) for (a, b) in sec], Vector((0.0, nrm[i].y, nrm[i].x)), sec) for i in range(n)]
    for i0 in range(0, n, 20):
        rr = [flatr[i % n] for i in range(i0, min(n, i0 + 20) + 1)]
        Z1._belt_put(g, rr, TRACK_C, PAINT, edges=(1, 2, 3))
    keep = [(nrm[i] + nrm[(i + 1) % n]).y > -0.9 for i in range(n)]
    s = next(i for i in range(n) if not keep[i])
    cur = []
    for k in range(1, n + 1):
        i = (s + k) % n
        if keep[i]:
            cur = cur or [i]
            cur.append((i + 1) % n)
        if (not keep[i] or len(cur) > 20 or k == n) and cur:
            Z1._belt_put(g, [flatr[j] for j in cur], TRACK_C, PAINT, edges=(0,))
            cur = [cur[-1]] if keep[i] and k < n else []
    hh, hw, hl = HORN
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        F = Z1._link_frame(xc, p0, p1)
        L = (p1 - p0).length
        W = g.Ms[-1] @ F
        ax = [tuple((W.to_3x3() @ Vector(d)).normalized()) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        TRACK_LINKS.append((tuple(W @ Vector((0, 0, 0))), ax[0], ax[1], ax[2], L))
        with g.at(F):
            with g.lvl(1):
                c = HORN_S
                prism(Drop(g, (0, 0, 1)), [(c - hl / 2, -T_IN + 0.001), (c + hl / 2, -T_IN + 0.001), (c + hl * 0.17, -T_IN - hh), (c - hl * 0.17, -T_IN - hh)],
                      -hw / 2, hw / 2, 'xy', TRACK_C, PAINT, M=Z1._MH)
            with g.lvl(2):
                lathe_o(g, (0, L / 2, 0), 'x', [(0.0100, W_BODY - 0.001), (0.0042, W_BODY + 0.0048), (0.0, W_BODY + 0.0050)], 'prof', TRACK_C, PAINT, n=8)


# ================================================================ yürüyüş takımı (sol taraf; sağ için çağıran Sc(-1, 1, 1) altında çağırır)
def ridge(g, p0, p1, w, h, out, col=None, cls=PAINT, lvl=None):
    """Alçak kaburga ya da tel: iki eğik yüz (tek UV adası). w yarı en, h yükseklik."""
    a, b = Vector(p0), Vector(p1)
    o = Vector(out).normalized()
    sd = (b - a).normalized().cross(o)
    bm = bmesh.new()
    A, B = ([bm.verts.new(p + sd * (k * w) + o * (h if k == 0 else 0.0)) for k in (-1, 0, 1)] for p in (a, b))
    for k in (0, 1):
        f = bm.faces.new((A[k], A[k + 1], B[k + 1], B[k]))
        f.normal_update()
        if f.normal.dot(o) < 0:
            f.normal_flip()
    g.put(bm, col, cls, None, lvl=lvl)


def road_wheel(g, z):
    """Çift lastikli teker: dışta lastik, jant dudağı, çanak disk, 12 cıvata ve aralarında kısa kaburgalar, çentikli göbek somunu."""
    c = (0.0, WHEEL_Y, z)
    R, hw, rr = WHEEL_R, WHEEL_HW, 0.158
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * WHEEL_DX
        inner = sgn < 0
        prof = [(rr, t0 - hw + 0.004), (R - 0.016, t0 - hw), (R - 0.004, t0 - hw + 0.004), (R, t0 - hw + 0.012), (R, t0 + hw - 0.012), (R - 0.004, t0 + hw - 0.004), (R - 0.016, t0 + hw),
                (rr, t0 + hw - 0.004)]
        lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=32 if not inner else 20, sectors=4, lvl=1 if inner else None)
    t = TRACK_X + WHEEL_DX + hw
    # Dış yüz: jant dudağı, çanak, orta kabartma
    lathe_s(g, c, 'x', [(rr + 0.0015, t - 0.005), (rr + 0.0015, t + 0.002), (rr - 0.006, t + 0.002), (rr - 0.009, t - 0.014), (0.112, t - 0.018), (0.106, t - 0.010), (0.080, t - 0.006),
                        (0.074, t + 0.002), (0.052, t + 0.004), (0.045, t + 0.004)], 'prof', None, PAINT, n=32, sectors=4)
    # İç yüz (gövdeye bakan) ve göbek
    ti = TRACK_X - WHEEL_DX - hw
    with g.lvl(1):
        lathe_o(g, c, 'x', [(0.045, ti + 0.006), (rr + 0.001, ti + 0.006)], 'ax-', None, PAINT, n=20)
        lathe_o(g, c, 'x', [(0.066, ti + 0.02), (0.066, t - 0.012)], 'rad', None, PAINT, n=12)
    nut_ring(g, (t - 0.0165, WHEEL_Y, z), (1, 0, 0), 0.131, 12, 0.0135, a0=0.13)
    with g.lvl(2):
        for k in range(12):
            a = 0.13 + math.pi / 12 + 2 * math.pi * k / 12
            with g.at(Tr(t - 0.0165, WHEEL_Y + 0.131 * math.cos(a), z + 0.131 * math.sin(a)) @ Rx(a)):
                ridge(g, (0, -0.017, 0), (0, 0.017, 0), 0.0060, 0.0062, (1, 0, 0))
    lathe_o(g, (0, WHEEL_Y, z), 'x', [(0.046, t + 0.002), (0.046, t + 0.016), (0.040, t + 0.020), (0.0, t + 0.020)], 'prof', None, PAINT, n=16)


def bogie(g, zp):
    """Salıncak: gövdeden çıkan yatay boru, pivot kapağı, dışta iki tekerin göbeğine uzanan kanal kesitli kol."""
    t = TRACK_X + WHEEL_DX + WHEEL_HW
    xa, xb = t + 0.019, t + 0.037                      # kolun iç ve dış yüzü
    # Gövdedeki yatak ve boru (tekerlerin arasından geçer)
    lathe_s(g, (0.0, PIVOT_Y, zp), 'x', [(0.098, HULL_X), (0.098, HULL_X + 0.016), (0.064, HULL_X + 0.024), (0.047, HULL_X + 0.050), (0.047, xb - 0.002)], 'prof', None, PAINT, n=16,
            sectors=4)
    nut_ring(g, (HULL_X + 0.016, PIVOT_Y, zp), (1, 0, 0), 0.082, 8, 0.016)
    # Kol: ortada geniş, uçlara doğru daralan levha; iki kenarında yükseltilmiş dudak
    for sg in (1, -1):
        a = Vector((zp, PIVOT_Y))
        b = Vector((zp + sg * PIVOT_DZ, WHEEL_Y))
        d = (b - a).normalized()
        nv = Vector((-d.y, d.x)) * (1 if sg > 0 else -1)      # yukarı bakan
        w0, w1, rb = 0.046, 0.031, 0.031
        up_ = [a + nv * w0, b + nv * w1]
        dn_ = [a - nv * w0, b - nv * w1]
        cap = [b + (d * math.cos(q) + nv * math.sin(q)) * rb for q in (math.radians(60), math.radians(20), math.radians(-20), math.radians(-60))]
        poly = [tuple(p) for p in [up_[0], up_[1]] + cap + [dn_[1], dn_[0]]]
        prism(Split(g, 50), poly, xa, xa + 0.010, 'zy', None, PAINT)
        with g.lvl(1):
            for (p, q, s_) in ((up_[0], up_[1], 1), (dn_[0], dn_[1], -1)):
                o = nv * (-s_ * 0.0045)
                m0, m1 = p + o, q + o
                P = []
                for x_ in (xa + 0.009, xb):
                    for (e, k) in ((m0, -1), (m1, -1), (m1, 1), (m0, 1)):
                        r_ = e + nv * (0.0045 * k)
                        P.append((x_, r_.y, r_.x))
                hexa(g, P)
        # Teker ucundaki kapak: altıgen somunlu başlık
        lathe_o(g, (0.0, b.y, b.x), 'x', [(0.029, xa + 0.009), (0.029, xb - 0.004), (0.024, xb + 0.002), (0.0, xb + 0.002)], 'prof', None, PAINT, n=14)
        nut(g, (xb + 0.002, b.y, b.x), (1, 0, 0), 0.032, h=0.014, lvl=1)
        g.oil.append((wpt(g, (xb, b.y, b.x)), 0.045))
    # Pivot kapağı: altı cıvatalı kubbe
    lathe_o(g, (0.0, PIVOT_Y, zp), 'x', [(0.056, xa + 0.009), (0.056, xb + 0.004), (0.050, xb + 0.009), (0.034, xb + 0.012), (0.030, xb + 0.022), (0.018, xb + 0.028), (0.0, xb + 0.029)], 'prof',
            None, PAINT, n=18)
    nut_ring(g, (xb + 0.009, PIVOT_Y, zp), (1, 0, 0), 0.0425, 6, 0.012)
    # Kolun üstündeki takoz braketi (iki kulaklı döküm; aşırı salınımda kolu durdurur)
    prism(Split(g, 50), [(zp - 0.072, PIVOT_Y + 0.062), (zp - 0.056, PIVOT_Y + 0.040), (zp + 0.056, PIVOT_Y + 0.040), (zp + 0.072, PIVOT_Y + 0.062), (zp + 0.030, PIVOT_Y + 0.068),
                         (zp + 0.022, PIVOT_Y + 0.082), (zp - 0.022, PIVOT_Y + 0.082), (zp - 0.030, PIVOT_Y + 0.068)], TRACK_X - 0.020, xa + 0.002, 'zy', None, PAINT)
    with g.lvl(1):
        for sg in (1, -1):
            box(g, (xa - 0.012, PIVOT_Y + 0.058, zp + sg * 0.062), (0.030, 0.016, 0.018), 0x2A2826, RUBBER, bev=0.003)
    g.oil.append((wpt(g, (xb + 0.02, PIVOT_Y, zp)), 0.06))


def return_roller(g, z, y):
    """Dönüş makarası: gövdeye cıvatalı flanş ve mil, iki lastik bandaj, dışta altı cıvatalı kapak."""
    R = ROLLER_R
    c = (0.0, y, z)
    lathe_o(g, c, 'x', [(0.062, HULL_X), (0.062, HULL_X + 0.014), (0.036, HULL_X + 0.020), (0.030, HULL_X + 0.034), (0.030, TRACK_X - 0.07)], 'prof', None, PAINT, n=12)
    nut_ring(g, (HULL_X + 0.014, y, z), (1, 0, 0), 0.050, 6, 0.013)
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * 0.046
        prof = [(0.080, t0 - 0.023), (R - 0.008, t0 - 0.025), (R, t0 - 0.016), (R, t0 + 0.016), (R - 0.008, t0 + 0.025), (0.080, t0 + 0.023)]
        lathe_s(g, c, 'x', prof, 'prof', TYRE_C, RUBBER, n=20 if sgn > 0 else 14, sectors=4 if sgn > 0 else 2, lvl=None if sgn > 0 else 1)
    t = TRACK_X + 0.069
    lathe_o(g, c, 'x', [(0.0812, t - 0.003), (0.0812, t + 0.003), (0.074, t + 0.003), (0.070, t - 0.010), (0.050, t - 0.012), (0.046, t + 0.002), (0.030, t + 0.004), (0.028, t + 0.016),
                        (0.016, t + 0.022), (0.0, t + 0.023)], 'prof', None, PAINT, n=20)
    nut_ring(g, (t - 0.0115, y, z), (1, 0, 0), 0.060, 6, 0.0115, a0=0.3)
    with g.lvl(1):
        lathe_o(g, c, 'x', [(0.030, TRACK_X - 0.072), (0.081, TRACK_X - 0.071)], 'ax-', None, PAINT, n=14)
    g.oil.append((wpt(g, (t + 0.02, y, z)), 0.04))


def tooth_ring(g, x0, x1, r_in, Rp, ph, sectors=5):
    """Dişli çember: 20 yuvarlak diş; f=0 pim yuvası. Dilimler hâlinde (UV'de ortası boş halka ada olmasın)."""
    zc, yc = SPROCKET
    shape = ((0.0, -0.014), (0.12, -0.0115), (0.22, -0.002), (0.31, 0.0085), (0.41, 0.0145), (0.59, 0.0145), (0.69, 0.0085), (0.78, -0.002), (0.88, -0.0115))
    per = TEETH // sectors
    for s in range(sectors):
        pts = []
        for k in range(s * per, (s + 1) * per):
            for (f, dr) in shape:
                a = ph + 2 * math.pi * (k + f) / TEETH
                pts.append((zc + (Rp + dr) * math.cos(a), yc + (Rp + dr) * math.sin(a)))
        a0, a1 = ph + 2 * math.pi * s / sectors, ph + 2 * math.pi * (s + 1) / sectors
        pts.append((zc + (Rp + shape[0][1]) * math.cos(a1), yc + (Rp + shape[0][1]) * math.sin(a1)))
        m = 6
        for k in range(m + 1):
            a = a1 + (a0 - a1) * k / m
            pts.append((zc + r_in * math.cos(a), yc + r_in * math.sin(a)))
        prism(Split(g, 50), pts, x0, x1, 'zy', None, PAINT)


def sprocket(g, pins, pitch):
    """Tahrik dişlisi: iki dişli çember (kılavuz dişi aradan geçer), 12 cıvata, altı kaburgalı kol, altıgen göbek kapağı; arkasında son
    tahrik gövdesi (burnun köşesinde, cıvata halkalı ve kaburgalı)."""
    zc, yc = SPROCKET
    c = (0.0, yc, zc)
    Rp = sprocket_pitch_r(pitch)
    # Son tahrik gövdesi
    lathe_s(g, c, 'x', [(0.196, HULL_X), (0.196, HULL_X + 0.016), (0.172, HULL_X + 0.018), (0.164, HULL_X + 0.052), (0.120, HULL_X + 0.080), (0.074, HULL_X + 0.090), (0.074, TRACK_X - 0.050)],
            'prof', None, PAINT, n=28, sectors=4)
    nut_ring(g, (HULL_X + 0.016, yc, zc), (1, 0, 0), 0.184, 16, 0.017)
    with g.lvl(1):
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            with g.at(Tr(0, yc, zc) @ Rx(a)):
                prism(Split(g, 50), [(HULL_X + 0.018, 0.176), (HULL_X + 0.050, 0.166), (HULL_X + 0.088, 0.110), (HULL_X + 0.088, 0.074), (HULL_X + 0.018, 0.074)], -0.005, 0.005, 'xy', None, PAINT)
    best = None
    for p in pins:
        if abs((p - Vector((zc, yc))).length - Rp) < 0.006:
            a = math.atan2(p.y - yc, p.x - zc)
            if best is None or abs(a - math.pi / 4) < abs(best - math.pi / 4):
                best = a
    ph = best if best is not None else 0.0
    xo, xi = TRACK_X + 0.060, TRACK_X - 0.060
    tooth_ring(g, xo - 0.007, xo + 0.007, 0.168, Rp, ph)
    with g.lvl(1):
        tooth_ring(g, xi - 0.007, xi + 0.007, 0.168, Rp, ph)
    # Çemberlerin arasındaki kasnak (kılavuz dişi oluğunun dibi)
    lathe_s(g, c, 'x', [(0.170, xi), (0.170, xo)], 'rad', None, PAINT, n=24, sectors=4)
    # Dış yüz: cıvatalı flanş, kollar, göbek
    lathe_s(g, c, 'x', [(0.208, xo + 0.0072), (0.206, xo + 0.012), (0.170, xo + 0.012), (0.166, xo - 0.010)], 'prof', None, PAINT, n=36, sectors=4)
    nut_ring(g, (xo + 0.012, yc, zc), (1, 0, 0), 0.188, 12, 0.017, a0=0.26)
    spokes(g, (zc, yc), xo - 0.020, xo - 0.006, 6, 0.058, 0.171, 0.058, 0.074, ph=0.26)
    with g.lvl(1):
        spokes(g, (zc, yc), xo - 0.007, xo + 0.006, 6, 0.050, 0.170, 0.012, 0.010, ph=0.26)
        # Kolların arasından görünen iç çanak
        lathe_o(g, c, 'x', [(0.169, xi + 0.004), (0.066, xi + 0.014)], 'ax+', None, PAINT, n=20)
    lathe_s(g, c, 'x', [(0.066, xo - 0.050), (0.066, xo + 0.002), (0.058, xo + 0.012), (0.044, xo + 0.015), (0.040, xo + 0.032), (0.030, xo + 0.038), (0.0, xo + 0.039)], 'prof', None, PAINT,
            n=18, sectors=3)
    nut_ring(g, (xo + 0.0135, yc, zc), (1, 0, 0), 0.0515, 6, 0.0115, lvl=2)
    nut(g, (xo + 0.038, yc, zc), (1, 0, 0), 0.034, h=0.016, lvl=1)
    g.oil.append((wpt(g, (xo + 0.03, yc, zc)), 0.06))


def idler(g):
    """Avara: çift disk, sekiz yuvarlak delik, altı cıvatalı kubbe kapak, jant dudağı; aks borusu ve gerdirici braketi."""
    iz, yc = IDLER
    c = (0.0, yc, iz)
    R = IDLER_R
    for sgn in (1, -1):
        t0 = TRACK_X + sgn * 0.055
        lathe_s(g, c, 'x', [(R - 0.030, t0 - 0.030), (R - 0.004, t0 - 0.030), (R, t0 - 0.025), (R, t0 + 0.025), (R - 0.004, t0 + 0.030), (R - 0.030, t0 + 0.030)], 'prof', None, PAINT,
                n=36 if sgn > 0 else 24, sectors=4, lvl=None if sgn > 0 else 1)
        lathe_s(g, c, 'x', [(R - 0.030, t0 + sgn * 0.030), (R - 0.034, t0 + sgn * 0.010)], 'rad-', None, PAINT, n=36 if sgn > 0 else 24, sectors=4, lvl=1)
    # Delikli dış disk: iki yüzü ve delik kenarları; iç disk düz halka
    M = plane_M((0, yc, iz), (0, 0, 1), (0, 1, 0))
    holes = [circle(0.142 * math.cos(2 * math.pi * k / 8 + 0.39), 0.142 * math.sin(2 * math.pi * k / 8 + 0.39), 0.030, 14) for k in range(8)]
    xo = TRACK_X + 0.055 + 0.010
    MM = Tr(xo, 0, 0) @ M
    flat(g, [circle(0, 0, R - 0.033, 40)] + holes, MM, True, None, PAINT)
    with g.lvl(1):
        flat(g, [circle(0, 0, R - 0.033, 40)] + holes, MM, False, None, PAINT, z=0.010)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.39
            cz, cy = iz + 0.142 * math.cos(a), yc + 0.142 * math.sin(a)
            lathe_o(g, (0, cy, cz), 'x', [(0.034, xo + 0.0004), (0.0335, xo + 0.004), (0.030, xo + 0.004), (0.030, xo - 0.010)], 'prof', None, PAINT, n=14)
    xi = TRACK_X - 0.055
    lathe_o(g, c, 'x', [(0.07, xi + 0.006), (R - 0.034, xi + 0.010)], 'ax+', None, PAINT, n=24, lvl=1)
    lathe_o(g, c, 'x', [(0.07, xi - 0.012), (R - 0.028, xi - 0.012)], 'ax-', None, PAINT, n=24, lvl=1)
    lathe_o(g, c, 'x', [(0.064, xi), (0.064, xo)], 'rad', None, PAINT, n=14, lvl=1)
    lathe_s(g, c, 'x', [(0.086, xo), (0.084, xo + 0.010), (0.060, xo + 0.014), (0.056, xo + 0.034), (0.046, xo + 0.046), (0.024, xo + 0.054), (0.0, xo + 0.055)], 'prof', None, PAINT, n=20, sectors=4)
    nut_ring(g, (xo + 0.011, yc, iz), (1, 0, 0), 0.073, 6, 0.0145)
    nut_ring(g, (xo, yc, iz), (1, 0, 0), 0.101, 8, 0.012, a0=0.39 + math.pi / 8)
    # Aks borusu, gövdedeki kızak braketi ve gerdirme vidası
    cylp(g, (HULL_X - 0.02, yc, iz), (xi - 0.010, yc, iz), 0.050, None, PAINT, n=16)
    prism(Drop(g, (-1, 0, 0)), [(iz - 0.075, yc - 0.080), (iz + 0.150, yc - 0.080), (iz + 0.165, yc + 0.010), (iz + 0.130, yc + 0.090), (iz - 0.075, yc + 0.115)], HULL_X - 0.012, HULL_X + 0.016,
          'zy', None, PAINT, bev=0.004)
    nut_line(g, (HULL_X + 0.016, yc - 0.062, iz - 0.055), (HULL_X + 0.016, yc - 0.062, iz + 0.125), 4, (1, 0, 0), 0.015)
    nut_line(g, (HULL_X + 0.016, yc + 0.092, iz - 0.050), (HULL_X + 0.016, yc + 0.078, iz + 0.110), 4, (1, 0, 0), 0.015)
    with g.lvl(1):
        cylp(g, (HULL_X + 0.040, yc, iz + 0.03), (HULL_X + 0.040, yc + 0.012, iz + 0.235), 0.013, SM, STEEL, n=8, pat=P_THREAD)
        cylp(g, (HULL_X + 0.040, yc + 0.007, iz + 0.150), (HULL_X + 0.040, yc + 0.0085, iz + 0.172), 0.024, None, PAINT, n=6)
        box(Drop(g, (-1, 0, 0)), (HULL_X + 0.026, yc + 0.012, iz + 0.235), (0.060, 0.050, 0.040), None, PAINT, bev=0.005)
    g.oil.append((wpt(g, (xo + 0.05, yc, iz)), 0.06))


def running_gear(g):
    pins, pitch = track_pins()
    track(g, TRACK_X, pins)
    for z in WHEELS_Z:
        road_wheel(g, z)
    for zp in PIVOTS_Z:
        bogie(g, zp)
    for (z, y) in ROLLERS:
        return_roller(g, z, y)
    sprocket(g, pins, pitch)
    idler(g)


def wheels_of():
    """Tekerler (|x|, z, y, R): çamur kancası için."""
    w = [(TRACK_X, z, WHEEL_Y, WHEEL_R) for z in WHEELS_Z]
    w += [(TRACK_X, z, y, ROLLER_R) for (z, y) in ROLLERS]
    w += [(TRACK_X, SPROCKET[0], SPROCKET[1], 0.26), (TRACK_X, IDLER[0], IDLER[1], IDLER_R)]
    return w


# ================================================================ tekne
def ribbon(g, prof, x0, x1, inside, col=None, cls=PAINT, pat=None, lvl=None):
    """(z, y) çizgisi boyunca x0…x1 enli yüzey; yüzler inside (z, y) noktasından dışa bakar."""
    bm = bmesh.new()
    x0 = x0 if isinstance(x0, (list, tuple)) else [x0] * len(prof)
    x1 = x1 if isinstance(x1, (list, tuple)) else [x1] * len(prof)
    R = [(bm.verts.new((x0[i], y, z)), bm.verts.new((x1[i], y, z))) for i, (z, y) in enumerate(prof)]
    for a, b in zip(R, R[1:]):
        f = bm.faces.new((a[0], a[1], b[1], b[0]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(Vector((0.0, c.y - inside[1], c.z - inside[0]))) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def side_M(x):
    """Yan levha düzlemi: yerel (z, y); yerel +z −x'e bakar (dışa bakan sol yüz için flip=True)."""
    return plane_M((x, 0, 0), (0, 0, 1), (0, 1, 0))


def bow_arc(n=12, dr=0.0, a0=-75.0, a1=75.0):
    zc, yc, r = BOW
    return [(zc + (r + dr) * math.cos(math.radians(a0 + (a1 - a0) * k / n)), yc + (r + dr) * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


REAR = [(-1.720, 0.770), (-1.748, 0.720), (-1.760, 0.650), (-1.752, 0.570), (-1.722, 0.480), (-1.665, 0.392), (-1.585, 0.322), (-1.480, 0.280)]     # arka levha (z, y)


def hull_shell(g):
    """Tekne: karın, burun (alt levha, tambur, ön üst levha), yan levhalar (önde çamurluğa kadar), motor güvertesi ve arka levha."""
    mid = (0.0, 0.60)
    front = [(1.62, BELLY)] + bow_arc() + [GL1]
    ribbon(g, [(-1.480, BELLY), (1.62, BELLY)], -HULL_X, HULL_X, mid)
    ribbon(g, front, -HULL_X, HULL_X, (1.2, 0.60))
    ribbon(g, REAR, -DK_W[1], DK_W[1], (-1.2, 0.60))
    ribbon(g, [DK1, DK0], [-DK_W[1], -DK_W[0]], [DK_W[1], DK_W[0]], (-1.0, 0.60))
    # Yan levhalar
    fl = [(z, fender_y(z) - 0.002) for z in (2.05, 1.90, 1.72, 1.40, 1.00, 0.57)]
    side = [(-1.480, BELLY), (1.62, BELLY)] + bow_arc(6)[:-1] + [GL0, (2.035, 0.790), (2.062, 0.860)] + fl + [(-0.97, 0.935), (-1.20, 0.920), (-1.50, 0.898), (-1.665, 0.800)] + REAR[:-1]
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            flat(g, [side], side_M(HULL_X), True)
            # Ön üst levhanın üstünde kalan iç yüz (çamurluğun dikey iç levhası)
            inn = [GL1, GL0, (2.035, 0.790), (2.062, 0.860)] + fl[:-1]
            flat(g, [inn], side_M(HULL_X - 0.006), False)
            ribbon(g, [GL0, (2.035, 0.790), (2.062, 0.860), fl[0]], HULL_X - 0.006, HULL_X, (1.5, 0.95), lvl=1)
            # Motor güvertesinin yan eğimi
            face(g, [(DK_W[0], DK0[1], DK0[0]), (HULL_X, 0.935, Z_COMP), (HULL_X, 0.898, -1.50), (DK_W[1], DK1[1], DK1[0])], (1, 0.35, 0))


def hull_front(g):
    """Burun: dikişler, gömme vidalar, uç flanşları, çeki kancası, yuvarlak kapak, bakım kapakları, alt çeki kulakları."""
    zc, yc, r = BOW
    a = bow_arc()
    lo, hi = a[0], a[-1]
    for (z, y) in (lo, hi):
        weld(g, [(-HULL_X + 0.03, y, z), (HULL_X - 0.03, y, z)], 0.005, (0, y - yc, z - zc))
    # Dikiş boyunca gömme başlı vidalar (belgeli "kısmen perçinli"; fotoğraflarda iri baş yok)
    for (ang, n) in ((66.0, 14), (-66.0, 14)):
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for k in range(n):
            x = -0.585 + 1.17 * k / (n - 1)
            flush(g, (x, yc + r * s, zc + r * c), (0, s, c))
    for k in range(12):
        x = -0.56 + 1.12 * k / 11
        flush(g, tuple(gl(x, 1.895)), tuple(GL_N))
    d = Vector((0, 0.455 - BELLY, 1.929 - 1.62)).normalized()
    nl = Vector((0, -d.z, d.y))
    for k in range(12):
        x = -0.56 + 1.12 * k / 11
        flush(g, (x, 0.455 - d.y * 0.045, 1.929 - d.z * 0.045), tuple(nl))
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            # Tamburun uç flanşı ve cıvataları (dik levhaya birleştiği yer)
            lathe_o(g, (0, yc, zc), 'x', [(r - 0.002, 0.628), (r + 0.011, 0.628), (r + 0.011, 0.6705)], 'prof', None, PAINT, n=16, a0=math.radians(100), a1=math.radians(260))
            for k in range(7):
                an = math.radians(-66 + 22 * k)
                nut(g, (0.649, yc + (r + 0.011) * math.sin(an), zc + (r + 0.011) * math.cos(an)), (0, math.sin(an), math.cos(an)), 0.017)
            # Alt çeki kulağı
            with g.at(Tr(0.36, 0, 0)):
                P = [(1.80, 0.350), (1.905, 0.402), (1.925, 0.378), (1.915, 0.345), (1.885, 0.330), (1.79, 0.330)]
                plate(Split(g, 50), P, [circle(1.893, 0.363, 0.013, 10)], -0.011, 0.011, 'zy', None, PAINT)
    # Kıvrık çeki kancası: üç cıvatalı yuvarlak köşeli taban, dışa ve yukarı kıvrılan kanca (keni_a.jpg, foto_3.jpg)
    an = math.radians(40)
    nrm = Vector((0, math.sin(an), math.cos(an)))
    M = basis(Vector((0, yc, zc)) + nrm * r, nrm, (0, 1, 0))
    with g.at(M):
        tri = []
        for (px, py) in ((-0.055, 0.050), (0.055, 0.050), (0.0, -0.062)):
            q = math.atan2(py, px)
            tri += [(px + 0.024 * math.cos(q + t), py + 0.024 * math.sin(q + t)) for t in (-0.95, -0.45, 0.0, 0.45, 0.95)]
        c0 = sum(p[0] for p in tri) / len(tri), sum(p[1] for p in tri) / len(tri)
        tri.sort(key=lambda p: math.atan2(p[1] - c0[1], p[0] - c0[0]))
        prism(Drop(g, (0, 0, -1)), tri, -0.012, 0.012, 'xy', None, PAINT, bev=0.003)
        for (px, py) in ((-0.052, 0.046), (0.052, 0.046), (0.0, -0.060)):
            nut(g, (px, py, 0.012), (0, 0, 1), 0.020, lvl=1)
        P = [Vector((0, 0.010 + 0.052 * math.sin(t), 0.058 - 0.052 * math.cos(t))) for t in [math.radians(v) for v in range(0, 271, 30)]]
        tube(g, [Vector((0, -0.012, 0.010))] + P, 0.0145, None, PAINT, n=10, r1=0.009)
        cyl(g, (0, 0.002, 0.014), 0.024, 0.012, 'z', None, PAINT, n=14)
    # Ön üst levhadaki yuvarlak doldurma kapağı (işaretsiz)
    with g.at(basis(gl(0.0, 1.835), GL_N, tuple(-GL_D))):
        lathe_o(g, (0, 0, 0), 'z', [(0.066, 0.0), (0.064, 0.008), (0.050, 0.011), (0.047, 0.018), (0.0, 0.020)], 'prof', None, PAINT, n=22)
        with g.lvl(2):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.024), (0.060, 0.012, 0.010), None, PAINT, bev=0.002)
        nut_ring(g, (0, 0, 0.0095), (0, 0, 1), 0.057, 6, 0.010)
    # İki bakım kapağı: dış yanda iki bant menteşe, iç yanda T kol (düzen kullanıcı görselinden, tahmin)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            with g.at(basis(gl(0.420, 1.690), GL_N, tuple(-GL_D))):
                # yerel x: dünya x'i (basis sağ eli: x = up × normal)
                sx = 1 if (g.wdir((1, 0, 0)).x * s) > 0 else -1
                with g.at(Sc(sx, 1, 1)):
                    P = rrect(-0.165, -0.180, 0.165, 0.180, 0.040, 4)
                    Mz = ID
                    flat(g, [P], Mz, False, z=0.007)
                    _rim(g, P, 0.0, 0.007)
                    for y_ in (-0.105, 0.105):
                        with g.lvl(1):
                            prism(Drop(g, (0, 0, -1)), [(0.055, y_ - 0.013), (0.170, y_ - 0.017), (0.170, y_ + 0.017), (0.055, y_ + 0.013), (0.045, y_)], 0.006, 0.013, 'xy', None, PAINT)
                            cylp(g, (0.180, y_ - 0.030, 0.008), (0.180, y_ + 0.030, 0.008), 0.0095, None, PAINT, n=10)
                            prism(Drop(g, (0, 0, -1)), rrect(0.182, y_ - 0.022, 0.222, y_ + 0.022, 0.006, 2), 0.0, 0.008, 'xy', None, PAINT)
                        for x_ in (0.080, 0.120, 0.206):
                            nut(g, (x_, y_, 0.013 if x_ < 0.17 else 0.008), (0, 0, 1), 0.012)
                    with g.lvl(1):
                        lathe_o(g, (-0.110, 0.0, 0.007), 'z', [(0.020, 0.0), (0.018, 0.005), (0.009, 0.007), (0.009, 0.020), (0.0, 0.021)], 'prof', None, PAINT, n=12)
                        cylp(g, (-0.110, -0.030, 0.021), (-0.110, 0.030, 0.021), 0.0062, None, PAINT, n=8)


def _rim(g, P, z0, z1, col=None, cls=PAINT, lvl=None):
    """Kapağın dış kenar şeridi (yerel (u, v) çokgeni, z0 → z1), dışa bakar."""
    bm = bmesh.new()
    n = len(P)
    A = [bm.verts.new((p[0], p[1], z0)) for p in P]
    B = [bm.verts.new((p[0], p[1], z1)) for p in P]
    cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((A[i], A[j], B[j], B[i]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x - cx, c.y - cy, 0))) < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def flush(g, c, normal, r=0.0125, lvl=2):
    """Basık başlı perçin: yüzeyden 4,5 mm taşan yassı kubbe ("kısmen perçinli" belgeli; görsellerdeki iri kubbeden küçük)."""
    spot(g, c, normal, r)
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        lathe_o(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.70, 0.0030), (r * 0.36, 0.0044), (0.0, 0.0047)], 'prof', None, PAINT, n=8)


def plan_sheet(g, st, t, wave=0.0, seed=0, lvl=None, edge_r=0.0055):
    """Çamurluk sacı: st [(z, y, xi, xo)] istasyonları; üst ve alt yüz ayrı adalar, kenar şeridi, dış kenarda kıvrılmış dudak (düzey 1).
    wave: dış kenarın hafif ezikliği (m)."""
    r_ = random.Random(seed)
    n = len(st)
    dy = [0.0] + [r_.uniform(-wave, wave * 0.6) for _ in range(n - 2)] + [0.0]
    for side in (1, -1):
        bm = bmesh.new()
        R = []
        for i, (z, y, xi, xo) in enumerate(st):
            xm = xi + (xo - xi) * 0.72
            R.append([bm.verts.new((x, y + dd + side * t / 2, z)) for (x, dd) in ((xi, 0.0), (xm, dy[i] * 0.25), (xo, dy[i]))])
        for a, b in zip(R, R[1:]):
            for k in range(2):
                f = bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
                f.normal_update()
                if f.normal.y * side < 0:
                    f.normal_flip()
        g.put(bm, None, PAINT, lvl=lvl)
    edge = [Vector((xo, y + dy[i], z)) for i, (z, y, xi, xo) in enumerate(st)]
    with g.lvl(1):
        e0, e1 = st[0], st[-1]
        run = [Vector((e0[2], e0[1], e0[0]))] + edge + [Vector((e1[2], e1[1], e1[0]))]
        run = [p for i, p in enumerate(run) if i == 0 or (p - run[i - 1]).length > 1e-4]
        tube(g, run, edge_r, None, PAINT, n=6)
    return edge


def _corner(z, z0, r, sg, x_out):
    """Köşesi plan görünüşünde yuvarlatılmış dış kenar: z0'dan sg yönünde r boyunca."""
    d = (z - z0) * sg
    if d <= 0:
        return x_out
    return x_out - (r - math.sqrt(max(0.0, r * r - min(d, r) ** 2)))


def fenders(g):
    """Ön ve arka çamurluk (sol; sağ ayna), iç yanda gövdeye kaynak, altta köşebent payandalar."""
    zs = [2.140, 2.125, 2.090, 2.040, 1.980, 1.900, 1.720, 1.500, 1.250, 1.000, 0.800, 0.720, 0.640, 0.585, 0.560, 0.552]
    st = []
    for z in zs:
        xo = _corner(z, 1.985, 0.155, 1, FENDER_X)
        xo = min(xo, _corner(z, 0.760, 0.210, -1, FENDER_X))
        st.append((z, fender_y(z), HULL_X + (0.05 if z > 2.13 else 0.0), max(xo, 0.86)))
    plan_sheet(g, st, FENDER_T, wave=0.0055, seed=3)
    zs = [-0.342, -0.360, -0.400, -0.460, -0.540, -0.700, -0.950, -1.200, -1.400, -1.560, -1.680, -1.770, -1.830, -1.865, -1.880]
    st = []
    for z in zs:
        xo = _corner(z, -0.550, 0.210, 1, FENDER_X)
        xo = min(xo, _corner(z, -1.750, 0.130, -1, FENDER_X))
        st.append((z, rear_fender_y(z), HULL_X - 0.004, max(xo, 0.86)))
    plan_sheet(g, st, FENDER_T, wave=0.0045, seed=5)
    # Payandalar: çamurluğun altında gövdeye kaynaklı üçgen levhalar
    for z in (1.62, 1.12, -0.62, -1.18):
        fy = (fender_y(z) if z > 0 else rear_fender_y(z)) - 0.003
        with g.lvl(1):
            with g.at(Tr(0, 0, z)):
                prism(Split(g, 50), [(HULL_X, fy), (1.035, fy), (1.035, fy - 0.016), (HULL_X, fy - 0.110)], -0.0025, 0.0025, 'xy', None, PAINT)
    # Arka çamurluğun ucundaki eğik destek (kullanıcı görseli 1: x 1180–1250)
    with g.lvl(1):
        prism(Split(g, 50), [(-1.40, rear_fender_y(-1.40) - 0.003), (-1.76, rear_fender_y(-1.76) - 0.003), (-1.62, 0.780)], HULL_X + 0.002, HULL_X + 0.007, 'zy', None, PAINT)
    weld(g, [(HULL_X + 0.002, fender_y(z) + 0.003, z) for z in (2.03, 1.90, 1.72, 1.40, 1.00, 0.80)], 0.0045, (1, 1, 0))
    # Dikey iç levhanın cıvataları (kullanıcı görseli 1 ve 3)
    for (z, y) in ((1.98, 0.905), (1.88, 0.845), (1.62, 0.925), (1.36, 0.935)):
        nut(g, (HULL_X - 0.006, y, z), (-1, 0, 0), 0.016)


# ================================================================ far, stop lambası, tekne ayrıntıları
def headlight(g, x, z):
    """Küçük yuvarlak far: geniş ayak, kısa boyun, çanak gövde, bombeli cam (dönem fotoğrafında karartma başlığı yok)."""
    p = gl(x, z)
    with g.at(basis(p, GL_N, tuple(-GL_D))):
        lathe_o(g, (0, 0, 0), 'z', [(0.044, 0.0), (0.043, 0.006), (0.022, 0.011), (0.017, 0.020)], 'prof', None, PAINT, n=16)
        nut_ring(g, (0, 0, 0.007), (0, 0, 1), 0.032, 4, 0.010, a0=0.785)
    c = Vector((x, p.y + 0.112, z + 0.010))
    cylp(g, tuple(p + GL_N * 0.014), tuple(c - Vector((0, 0.052, 0.012))), 0.0145, None, PAINT, n=10)
    lathe_o(g, tuple(c), 'z', [(0.0, -0.066), (0.030, -0.062), (0.050, -0.046), (0.060, -0.020), (0.061, 0.016)], 'prof', None, PAINT, n=20)
    lathe_o(g, tuple(c), 'z', [(0.061, 0.016), (0.0645, 0.017), (0.0645, 0.030), (0.056, 0.032)], 'prof', None, PAINT, n=20)
    lathe_o(g, tuple(c), 'z', [(0.0565, 0.029), (0.040, 0.034), (0.020, 0.0365), (0.0, 0.037)], 'prof', LENS_C, GLASS, n=20)
    with g.lvl(1):
        box(g, tuple(c + Vector((0, 0.064, 0.023))), (0.016, 0.010, 0.012), None, PAINT, bev=0.002)
        cable(g, tuple(c + Vector((0.0, -0.030, -0.058))), tuple(p + Vector((0.030, 0.006, -0.055))), 0.020, 0.0045, BLACK_C, RUBBER, n=5, steps=5)


def deck_M(x, z, h=0.0):
    """Motor güvertesinde çerçeve: yerel x dünya x'i, y güverte boyunca yukarı (öne), z dışa."""
    t = (z - DK1[0]) / (DK0[0] - DK1[0])
    y = DK1[1] + (DK0[1] - DK1[1]) * t
    v = Vector((0, DK0[1] - DK1[1], DK0[0] - DK1[0])).normalized()
    n = Vector((0, v.z, -v.y))
    p = Vector((x, y, z)) + n * h
    M = Matrix.Identity(4)
    X, Y_, Z_ = Vector((-1, 0, 0)), v, n
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2], M[r_][3] = X[r_], Y_[r_], Z_[r_], p[r_]
    return M


def engine_deck(g):
    """Motor güvertesi: iki panjurlu hava ağzı, menteşeli bakım kapağı (iki tutamak), kenar vidaları, dikişler."""
    L = math.hypot(DK0[0] - DK1[0], DK0[1] - DK1[1])
    # Panjurlu hava ağızları (z −1,01…−1,24)
    for s in (1, -1):
        with g.at(deck_M(s * 0.280, -1.125)):
            w, h = 0.205, 0.132
            with g.lvl(1):
                P, Q = rrect(-w, -h, w, h, 0.030, 3), rrect(-w + 0.016, -h + 0.016, w - 0.016, h - 0.016, 0.018, 3)
                flat(g, [P, Q], ID, False, z=0.012)
                _rim(g, P, 0.0, 0.012)
            flat(g, [Q], ID, False, WIN_C, BLACK, z=0.0015)
            for k in range(7):
                y_ = -h + 0.030 + (2 * h - 0.060) * k / 6
                hexa(Split(g, 50), [(-w + 0.016, y_ - 0.016, 0.002), (w - 0.016, y_ - 0.016, 0.002), (w - 0.016, y_ - 0.013, 0.002), (-w + 0.016, y_ - 0.013, 0.002),
                                    (-w + 0.016, y_ + 0.008, 0.013), (w - 0.016, y_ + 0.008, 0.013), (w - 0.016, y_ + 0.0115, 0.013), (-w + 0.016, y_ + 0.0115, 0.013)], lvl=1)
    # Bakım kapağı (z −1,32…−1,70)
    with g.at(deck_M(0.0, -1.515)):
        hh = 0.218
        P = rrect(-0.462, -hh, 0.462, hh, 0.030, 3)
        flat(g, [P], ID, False, z=0.006)
        _rim(g, P, 0.0, 0.006)
        for s in (1, -1):
            with g.lvl(1):
                cylp(g, (s * 0.300 - 0.045, hh + 0.012, 0.009), (s * 0.300 + 0.045, hh + 0.012, 0.009), 0.0105, None, PAINT, n=10)
                prism(Drop(g, (0, 0, -1)), [(s * 0.300 - 0.055, hh + 0.012), (s * 0.300 + 0.055, hh + 0.012), (s * 0.300 + 0.020, hh - 0.060), (s * 0.300 - 0.020, hh - 0.060)], 0.004, 0.012,
                      'xy', None, PAINT)
                box(Drop(g, (0, 0, -1)), (s * 0.300, hh + 0.030, 0.005), (0.110, 0.030, 0.010), None, PAINT, bev=0.002)
            for dx in (-0.028, 0.028):
                nut(g, (s * 0.300 + dx, hh - 0.010, 0.012), (0, 0, 1), 0.012)
                nut(g, (s * 0.300 + dx * 1.3, hh + 0.032, 0.010), (0, 0, 1), 0.012)
            u_handle(g, (s * 0.300, -hh + 0.040, 0.006), (1, 0, 0), (0, 0, 1), 0.110, 0.034, 0.0065)
            for dx in (-0.055, 0.055):
                rv(g, (s * 0.300 + dx, -hh + 0.040, 0.006), (0, 0, 1), 0.012, lvl=2)
        nut_line(g, (-0.430, -hh + 0.016, 0.006), (0.430, -hh + 0.016, 0.006), 7, (0, 0, 1), 0.012)
    # Kenar boyunca gömme vidalar ve dikişler
    for s in (1, -1):
        for k in range(8):
            t = (k + 0.5) / 8
            z = DK1[0] + (DK0[0] - DK1[0]) * t
            w = DK_W[1] + (DK_W[0] - DK_W[1]) * t - 0.030
            M = deck_M(s * w, z)
            flush(g, tuple(M @ Vector((0, 0, 0))), tuple(M.to_3x3() @ Vector((0, 0, 1))))
        weld(g, [(s * DK_W[0], DK0[1], DK0[0]), (s * DK_W[1], DK1[1], DK1[0])], 0.005, (s, 1.0, -0.3))
    weld(g, [(-DK_W[1], DK1[1] + 0.001, DK1[0] - 0.001), (DK_W[1], DK1[1] + 0.001, DK1[0] - 0.001)], 0.005, (0, 0.7, -0.7))


def rear_plate(g):
    """Arka levha: beş cıvatalı tabanda çeki kancası, stop lambası (sol), plaka yuvası, köşe levhaları, alt kenarda vidalar."""
    def rp(y):
        ys = [p[1] for p in REAR][::-1]
        zs = [p[0] for p in REAR][::-1]
        z = float(np.interp(y, ys, zs))
        dz = float(np.interp(y + 0.02, ys, zs)) - float(np.interp(y - 0.02, ys, zs))
        n = Vector((0, dz, -0.04)).normalized()       # teğet (0, 0,04, dz); dışa bakan normal (arkaya)
        return z, n
    z, n = rp(0.583)
    with g.at(basis((0, 0.583, z), n, (0, 1, 0))):
        prism(Drop(g, (0, 0, -1)), [(-0.062, 0.050), (0.062, 0.050), (0.068, 0.010), (0.030, -0.062), (-0.030, -0.062), (-0.068, 0.010)], -0.006, 0.010, 'xy', None, PAINT, bev=0.002)
        for (px, py) in ((-0.045, 0.033), (0.045, 0.033), (-0.046, -0.008), (0.046, -0.008), (0.0, -0.047)):
            nut(g, (px, py, 0.010), (0, 0, 1), 0.018, lvl=1)
        P = [Vector((0, 0.018 - 0.046 * (1 - math.cos(t)) * 0.9, 0.012 + 0.046 * math.sin(t) * 1.15)) for t in [math.radians(v) for v in range(0, 226, 25)]]
        tube(g, P, 0.0135, STEEL_C, STEEL, n=10, r1=0.009)
    # Stop lambası ve plaka yuvası (solda; numarasız)
    z, n = rp(0.735)
    with g.at(basis((0.612, 0.735, z), n, (0, 1, 0))):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.012), (0.075, 0.085, 0.030), None, PAINT, bev=0.004)
        lathe_o(g, (0, 0, 0.026), 'z', [(0.036, 0.0), (0.036, 0.024), (0.031, 0.028)], 'prof', None, PAINT, n=16)
        lathe_o(g, (0, 0, 0.026), 'z', [(0.0315, 0.025), (0.026, 0.034), (0.012, 0.039), (0.0, 0.040)], 'prof', RED_C, GLASS, n=16)
    with g.at(basis((0.470, 0.738, z), n, (0, 1, 0))):
        with g.lvl(1):
            prism(Drop(g, (0, 0, -1)), rrect(-0.095, -0.030, 0.095, 0.030, 0.006, 2), 0.002, 0.010, 'xy', None, PAINT)
        for dx in (-0.080, 0.080):
            nut(g, (dx, 0.0, 0.010), (0, 0, 1), 0.011)
    # Alt köşe levhaları
    for s in (1, -1):
        z, n = rp(0.372)
        with g.at(basis((s * 0.585, 0.372, z), n, (0, 1, 0))):
            with g.lvl(1):
                prism(Drop(g, (0, 0, -1)), [(-0.070, 0.050), (0.070, 0.050), (0.070, -0.050), (-0.070, -0.050)], -0.004, 0.008, 'xy', None, PAINT)
            for (px, py) in ((-0.048, 0.030), (0.0, 0.030), (0.048, 0.030), (-0.048, -0.028), (0.0, -0.028), (0.048, -0.028)):
                nut(g, (px, py, 0.008), (0, 0, 1), 0.017)
        for k in range(6):
            z2, n2 = rp(0.312)
            flush(g, (s * (0.05 + 0.085 * k), 0.312, z2), tuple(n2))
        z3, n3 = rp(0.735)
        for k in range(3):
            flush(g, (s * 0.12 - (0.0 if s > 0 else 0.0) + s * 0.11 * k * (0.9 if s > 0 else 1.6), 0.738, z3), tuple(n3))


def muffler(g):
    """Sağ arka çamurluktaki susturucu: bölmenin arka duvarından gelen kalın boru, cıvatalı ön flanş, tel kafes ve üç bilezik, geriye uzanan
    yassı egzoz ağzı, çamurluğa cıvatalı iki ayak."""
    x, y, z0, z1 = MUF
    # Susturucu gövdesi
    lathe_s(g, (x, y, 0), 'z', [(0.048, z0 + 0.020), (MUF_R, z0 + 0.004), (MUF_R, z1 - 0.004), (0.050, z1 - 0.022)], 'prof-', MUF_C, PAINT, n=22, sectors=3)
    # Ön ve arka flanş (cıvatalı)
    for (zf, sg) in ((z0 + 0.018, 1), (z1 - 0.020, -1)):
        lathe_o(g, (x, y, zf), 'z', [(0.040, sg * 0.012), (0.082, sg * 0.012), (0.084, sg * 0.008), (0.084, -sg * 0.004)], 'prof-' if sg > 0 else 'prof', MUF_C, PAINT, n=20)
        nut_ring(g, (x, y, zf + sg * 0.012), (0, 0, sg), 0.068, 8, 0.015, col=MUF_C)
    # Giriş borusu: bölmenin arka duvarından (z −0,97), hafif aşağı kıvrılarak
    P = [Vector((x + 0.035, 1.108, Z_COMP + 0.01)), Vector((x + 0.030, 1.106, Z_COMP - 0.045)), Vector((x + 0.012, 1.088, Z_COMP - 0.105)), Vector((x, y + 0.004, z0 + 0.052)), Vector((x, y, z0 + 0.016))]
    tube(g, P, 0.050, MUF_C, PAINT, n=16, caps=False)
    lathe_o(g, (x + 0.035, 1.108, Z_COMP), 'z', [(0.072, 0.0), (0.072, -0.010), (0.050, -0.012)], 'prof-', None, PAINT, n=18)
    nut_ring(g, (x + 0.035, 1.108, Z_COMP - 0.010), (0, 0, -1), 0.061, 6, 0.012)
    # Tel kafes: iki yüzlü ince silindir (gözenek boyada), üç bilezik, uç halkaları; altı çamurluğa yakın açık
    a0, a1 = math.radians(-58), math.radians(238)
    for s in range(4):
        b0, b1 = a0 + (a1 - a0) * s / 4, a0 + (a1 - a0) * (s + 1) / 4
        lathe_o(g, (x, y, 0), 'z', [(CAGE_R, z1 - 0.010), (CAGE_R, z0 + 0.010)], 'rad', None, PAINT, n=8, a0=b0, a1=b1)
        lathe_o(g, (x, y, 0), 'z', [(CAGE_R - 0.002, z1 - 0.010), (CAGE_R - 0.002, z0 + 0.010)], 'rad-', None, PAINT, n=8, a0=b0, a1=b1, lvl=1)
    with g.lvl(2):
        rw, wd = CAGE_R + 0.0028, 0.0017
        for k in range(1, 30):
            zz = z0 - 0.012 + (z1 - z0 + 0.024) * k / 30
            lathe_o(g, (x, y, zz), 'z', [(rw, wd), (rw, -wd)], 'rad', None, PAINT, n=24, a0=a0, a1=a1)
        for k in range(33):
            a = a0 + (a1 - a0) * (k + 0.5) / 33
            c_, s_, da = math.cos(a), math.sin(a), wd / rw
            q = [(x + (rw + 0.001) * math.cos(a + e), y + (rw + 0.001) * math.sin(a + e)) for e in (-da, da)]
            face(g, [(q[0][0], q[0][1], z0 - 0.012), (q[1][0], q[1][1], z0 - 0.012), (q[1][0], q[1][1], z1 + 0.012), (q[0][0], q[0][1], z1 + 0.012)], (c_, s_, 0))
    for zz in (z0 + 0.012, (z0 + z1) / 2, z1 - 0.012):
        torus(g, (x, y, zz), 'z', CAGE_R + 0.001, 0.0065, None, PAINT, n=26, m=6, a0=a0, a1=a1)
    for zz in (z0 + 0.012, z1 - 0.012):
        lathe_o(g, (x, y, zz), 'z', [(0.092, 0.0), (CAGE_R, 0.0)], 'ax+' if zz > -1.4 else 'ax-', None, PAINT, n=26, a0=a0, a1=a1, lvl=1)
    # Ayaklar
    for zz in (z0 - 0.120, z1 + 0.110):
        fy = rear_fender_y(zz) + 0.002
        with g.lvl(1):
            for sx in (-1, 1):
                q = math.radians(90 + sx * 62 + 180 * 0)
                hexa(g, [(x + sx * 0.058, fy, zz - 0.016), (x + sx * 0.105, fy, zz - 0.016), (x + sx * 0.105, fy, zz + 0.016), (x + sx * 0.058, fy, zz + 0.016),
                         (x + sx * 0.052, y - 0.070, zz - 0.012), (x + sx * 0.064, y - 0.066, zz - 0.012), (x + sx * 0.064, y - 0.066, zz + 0.012), (x + sx * 0.052, y - 0.070, zz + 0.012)])
        for sx in (-1, 1):
            nut(g, (x + sx * 0.092, fy + 0.004, zz), (0, 1, 0), 0.014)
    # Egzoz ağzı: yuvarlaktan yassıya, dışa ve hafif aşağı
    secs = [(0.0, 0.0, 0.0, 0.036, 0.036), (0.004, -0.002, -0.060, 0.036, 0.036), (-0.014, -0.012, -0.130, 0.042, 0.027), (-0.040, -0.024, -0.215, 0.050, 0.019), (-0.060, -0.034, -0.275, 0.056, 0.015)]
    bm = bmesh.new()
    rings, inner = [], []
    N = 16
    for (dx, dy, dz, a, b) in secs:
        rings.append([bm.verts.new((x + dx + a * math.cos(2 * math.pi * k / N), y + dy + b * math.sin(2 * math.pi * k / N), z1 - 0.020 + dz)) for k in range(N)])
    for A, B in zip(rings, rings[1:]):
        for k in range(N):
            bm.faces.new((A[k], A[(k + 1) % N], B[(k + 1) % N], B[k]))
    Z1._orient(bm, lambda p, nn: (p.x - x + 0.0, p.y - y + 0.0, 0.0))
    for f in bm.faces:
        c = f.calc_center_median()
        t = min(range(len(secs)), key=lambda i: abs(z1 - 0.020 + secs[i][2] - c.z))
        if f.normal.dot(Vector((c.x - x - secs[t][0], c.y - y - secs[t][1], 0))) < 0:
            f.normal_flip()
    g.put(bm, MUF_C, PAINT)
    # Ağız: et kalınlığı ve karanlık iç
    (dx, dy, dz, a, b) = secs[-1]
    zz = z1 - 0.020 + dz
    bm = bmesh.new()
    O = [bm.verts.new((x + dx + a * math.cos(2 * math.pi * k / N), y + dy + b * math.sin(2 * math.pi * k / N), zz)) for k in range(N)]
    I = [bm.verts.new((x + dx + (a - 0.004) * math.cos(2 * math.pi * k / N), y + dy + (b - 0.004) * math.sin(2 * math.pi * k / N), zz)) for k in range(N)]
    for k in range(N):
        f = bm.faces.new((O[k], O[(k + 1) % N], I[(k + 1) % N], I[k]))
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    g.put(bm, MUF_C, PAINT)
    face(g, [(x + dx + (a - 0.004) * math.cos(2 * math.pi * k / N), y + dy + (b - 0.004) * math.sin(2 * math.pi * k / N), zz + 0.004) for k in range(N)], (0, 0, -1), WIN_C, BLACK)
    EXHAUST_OUT.append((wpt(g, (x + dx, y + dy, zz)), tuple(Vector((-0.25, -0.12, -1.0)).normalized()), 0.040))


def fender_tools(g):
    """Sol arka çamurlukta kürek (kepçesi arkada) ve levye, kelepçelerinde (kullanıcı görseli 4 ve 5)."""
    fy = lambda z: rear_fender_y(z) + 0.002
    # Kürek
    x = 0.905
    a, b = Vector((x, fy(-0.72) + 0.030, -0.72)), Vector((x, fy(-1.52) + 0.026, -1.52))
    cylp(g, tuple(a), tuple(b), 0.0155, WOOD2_C, WOOD, n=10)
    with g.lvl(1):
        cylp(g, (x - 0.055, a.y, a.z + 0.010), (x + 0.055, a.y, a.z + 0.010), 0.0135, WOOD2_C, WOOD, n=8)
        cylp(g, tuple(b + Vector((0, 0, 0.10))), tuple(b - Vector((0, 0.002, 0.02))), 0.0185, SM, STEEL, n=10)
    # Kepçe: hafif çanak
    zs = [-1.525, -1.560, -1.620, -1.700, -1.760, -1.790]
    ws = [0.052, 0.098, 0.106, 0.100, 0.070, 0.018]
    bm = {1: bmesh.new(), -1: bmesh.new()}
    for side in (1, -1):
        R = []
        for z, w in zip(zs, ws):
            R.append([bm[side].verts.new((x + u * w, fy(z) + 0.008 + 0.016 * abs(u) ** 1.5 + side * 0.0012, z)) for u in (-1, -0.5, 0, 0.5, 1)])
        for A, B in zip(R, R[1:]):
            for k in range(4):
                f = bm[side].faces.new((A[k], A[k + 1], B[k + 1], B[k]))
                f.normal_update()
                if f.normal.y * side < 0:
                    f.normal_flip()
        g.put(bm[side], SM, STEEL)
    # Levye
    x2 = 0.800
    P = [Vector((x2, fy(-0.66) + 0.022, -0.66)), Vector((x2, fy(-1.00) + 0.020, -1.00)), Vector((x2, fy(-1.40) + 0.020, -1.40)), Vector((x2, fy(-1.60) + 0.020, -1.60)),
         Vector((x2 + 0.004, fy(-1.67) + 0.026, -1.67)), Vector((x2 + 0.006, fy(-1.70) + 0.048, -1.70))]
    tube(g, P, 0.0125, SM, STEEL, n=8, r1=0.010)
    # Kelepçeler: kanat somunlu bantlar
    with g.lvl(1):
        for (xx, zz, h) in ((x, -0.92, 0.046), (x, -1.36, 0.044), (x2, -0.92, 0.034), (x2, -1.50, 0.034)):
            box(Drop(g, DOWN), (xx, fy(zz) + h / 2, zz), (0.048, h, 0.026), None, PAINT, bev=0.004)
            box(Drop(g, DOWN), (xx + 0.036, fy(zz) + 0.005, zz), (0.030, 0.010, 0.026), None, PAINT, bev=0.002)
        for (xx, zz) in ((x + 0.036, -0.92), (x + 0.036, -1.36), (x2 + 0.036, -0.92), (x2 + 0.036, -1.50)):
            cylp(g, (xx, fy(zz) + 0.008, zz), (xx, fy(zz) + 0.026, zz), 0.0045, SM, STEEL, n=6)
            box(g, (xx, fy(zz) + 0.024, zz), (0.006, 0.012, 0.030), None, PAINT, bev=0.002)
        # Kepçenin üstünden geçen bant
        box(g, (x, fy(-1.64) + 0.030, -1.64), (0.236, 0.005, 0.022), None, PAINT)
        for s in (1, -1):
            box(Drop(g, DOWN), (x + s * 0.116, fy(-1.64) + 0.014, -1.64), (0.006, 0.030, 0.022), None, PAINT)


def hull(g):
    """Tekne, yürüyüş takımı, çamurluklar, güverte, arka, egzoz, aletler (base parçasının içinde çağrılır; üst yapı soki.py'de)."""
    TRACK_LINKS.clear()
    EXHAUST_OUT.clear()
    SPOTS.clear()
    SEAMS.clear()
    GEO['g'] = g
    say(g, 'tekne', hull_shell)
    say(g, 'burun', hull_front)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            say(g, 'yuruyus %+d' % s, running_gear)
            say(g, 'camurluk %+d' % s, fenders)
            headlight(g, 0.600, 1.400)
    say(g, 'guverte', engine_deck)
    say(g, 'arka', rear_plate)
    say(g, 'egzoz', muffler)
    say(g, 'alet', fender_tools)


def say(g, name, fn, *a, **k):
    t0 = g.tris()
    r = fn(g, *a, **k)
    print('UCGEN %-18s %7d' % (name, g.tris() - t0), flush=True)
    return r


# ================================================================ boya katmanları
MUD_WET = 0x43352A
MUD_DRY = 0x7A664C
MUD_MID = 0x604D39
DUST_C = 0x806C54         # kahveye çalan toz (gri ya da pembe değil)
GRIME_C = 0x33281F
SOOT_C = 0x17140F
PRIMER_C = 0x5A3A28       # aşınmış astar ve pas
BARE_C = 0x463D34         # çıplak çelik: koyu, hafif sıcak; boyadan açık ve mavimsi değil
EDGE_L = 0xA88E6D         # kenarda ve sırtta incelmiş, açılmış boya
RUST_C = 0x6E3E22


def _ss(e0, e1, v):
    t = np.clip((np.asarray(v, np.float32) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def plate_edges(g, min_len=0.020, step=0.004):
    """Boyalı levhaların gerçek kenarları boyunca örnek noktalar (KD ağacı): tek yüzlü (açık) ya da 40°'den keskin dışbükey kenarlar. İnce
    çubukların boyuna kenarları (iki yanındaki yüz dar) sayılmaz."""
    from mathutils import kdtree
    V = np.asarray(g.V, np.float64)
    uid = np.unique(np.round(V * 1e4).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1).tolist()
    VL = V.tolist()
    E = {}
    for fi, f in enumerate(g.F):
        if g.fcls[fi] != PAINT or g.flvl[fi] > 1:
            continue
        P = [VL[i] for i in f]
        m = len(P)
        nx = ny = nz = cx = cy = cz = 0.0
        for i in range(m):
            (ax, ay, az), (bx, by, bz) = P[i], P[(i + 1) % m]
            nx += (ay - by) * (az + bz)
            ny += (az - bz) * (ax + bx)
            nz += (ax - bx) * (ay + by)
            cx, cy, cz = cx + ax / m, cy + ay / m, cz + az / m
        ln = math.sqrt(nx * nx + ny * ny + nz * nz)
        if ln < 1e-10:
            continue
        for i in range(m):
            a, b = f[i], f[(i + 1) % m]
            L = math.dist(VL[a], VL[b])
            if L < min_len:
                continue
            ka, kb = uid[a], uid[b]
            E.setdefault((ka, kb) if ka < kb else (kb, ka), []).append((a, b, L, (nx / ln, ny / ln, nz / ln), (cx, cy, cz), 0.5 * ln / L))
    pts = []
    for fs in E.values():
        if max(q[5] for q in fs) < 0.018:
            continue
        a, b, L, n0, _, _ = fs[0]
        if len(fs) >= 2:
            sharp = False
            for q in fs[1:]:
                dt = sum(u * v for u, v in zip(n0, q[3]))
                out = sum((c - p) * u for c, p, u in zip(q[4], VL[a], n0))
                sharp = sharp or (dt < 0.766 and out < -1e-6)
            if not sharp:
                continue
        k_ = max(1, int(L / step))
        A, B = VL[a], VL[b]
        pts += [tuple(p + (q - p) * i / k_ for p, q in zip(A, B)) for i in range(k_ + 1)]
    kd = kdtree.KDTree(max(1, len(pts)))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    return kd, len(pts)


class Paint(Z1.Paint):
    """_pz1'in katmanları (kir, çamur, toz, is, el aşınması) bu aracın toprak renkleriyle; palet ve susturucu bu gövdenin ölçüleriyle."""
    _cv = None

    def edges(self):
        """(kenar, yakın): dışbükey kenar ve aynı yüzde kenara 1–3 doku yakınlık, 0…1 (düz diziler). Kaynak: koşucunun kenar haritası."""
        if self._cv is None:
            P = self.P
            E = np.asarray(P.fbm.__globals__['edge'], np.float32)
            cv = np.clip(E * np.clip((np.asarray(P.AOS, np.float32) - 0.72) / 0.2, 0, 1) / 0.35, 0, 1) * np.asarray(P.cover, np.float32)
            nr = np.zeros_like(cv)
            pos = [np.asarray(a, np.float32) for a in (P.x, P.y, P.z)]
            nrm = [np.asarray(a, np.float32) for a in (P.nx, P.ny, P.nz)]
            for r in (1, 2, 3):
                for dj in range(-r, r + 1):
                    for di in range(-r, r + 1):
                        if max(abs(dj), abs(di)) != r:
                            continue
                        s = np.roll(cv, (dj, di), (0, 1))
                        d2 = sum((np.roll(a, (dj, di), (0, 1)) - a) ** 2 for a in pos)
                        dt = sum(np.roll(a, (dj, di), (0, 1)) * a for a in nrm)
                        nr = np.maximum(nr, s * ((d2 < (0.0125 * (r + 0.6)) ** 2) & (dt > 0.9)) * (1 - (r - 0.4) / 3.4))
            self._cv, self._nr = cv.reshape(-1), nr.reshape(-1)
            # Levhanın gerçek kenarına uzaklık (m): eğik kenarda da kesintisiz tek doku; içbükey köşe ve kapalı yüz sayılmaz
            self._rim = self._in = np.zeros(len(self.x), np.float32)
            if GEO.get('g') is not None:
                kd, npt = plate_edges(GEO['g'])
                # Yuvarlatma haritası kenarı doğrular: aynı düzlemde bölünmüş levhanın ek yeri kenar değildir
                ed = E * np.asarray(P.cover, np.float32)
                ed = np.maximum.reduce([np.roll(ed, (dj, di), (0, 1)) for dj in (-2, -1, 0, 1, 2) for di in (-2, -1, 0, 1, 2)]).reshape(-1)
                open_ = np.clip((self.AOS - 0.72) / 0.12, 0, 1) * (ed > 0.12)
                jj = np.flatnonzero(self.cover & (self.cls == PAINT) & (open_ > 0.05))
                d = np.fromiter((kd.find(p)[2] for p in zip(self.x[jj].tolist(), self.y[jj].tolist(), self.z[jj].tolist())), np.float32, len(jj))
                self._rim, self._in = np.zeros(len(self.x), np.float32), np.zeros(len(self.x), np.float32)
                self._rim[jj] = np.clip((0.0088 - d) / 0.003, 0, 1) * open_[jj]
                self._in[jj] = np.clip(1 - (d - 0.004) / 0.022, 0, 1) * open_[jj]
                print('LEVHA KENARI ornek', npt, 'doku', len(jj), 'kenar dokusu', int((self._rim > 0.3).sum()))
        return self._cv, self._nr

    def worn(self, ii, k=1.0, seed=0.0):
        """Kenarda aşınıp açılmış boya: levhanın ilk doku sırasında ince, kesik kesik açık çizgi (metal değil)."""
        cv, nr = self.edges()
        k = np.broadcast_to(np.asarray(k, np.float32), (len(ii),))
        e = np.maximum(np.clip((cv[ii] - 0.30) / 0.30, 0, 1), self._rim[ii])
        m = e > 0
        ii, k, e = ii[m], k[m], e[m]
        if not len(ii):
            return
        n1 = 0.6 * self.nz_(ii, 8.0, (seed + 2.0, 1.0, 5.0), 3) + 0.4 * self.nz_(ii, 37.0, (4.0, seed, 2.0), 2)
        a = k * e * (0.16 + 0.84 * _ss(0.43, 0.56, n1))
        self.mixc(ii, self.lin(EDGE_L)[None] * (0.88 + 0.24 * self.hi[ii])[:, None], 0.50 * a)
        self.GL[ii] += (0.05 * a).astype(np.float32)

    def chips(self, ii, k=1.0, seed=0.0):
        """Kenarda kopmuş boya: düzensiz, keskin kümeler halinde koyu astar ve pas, içlerinde koyu çelik. Yalnız levha, kapak, yarık ve
        menteşe kenarında ve 1–3 doku içinde; açık levhanın ortasında hiç yok."""
        cv, nr = self.edges()
        k = np.broadcast_to(np.asarray(k, np.float32), (len(ii),))
        e = np.maximum(np.maximum(np.clip(np.maximum(cv[ii], 0.8 * nr[ii]) / 0.80, 0, 1), self._rim[ii]), 0.70 * self._in[ii])
        m = e > 0.10
        ii, k, e = ii[m], k[m], e[m]
        if not len(ii):
            return
        g_ = _ss(0.40, 0.62, self.nz_(ii, 4.6, (seed + 1.0, 4.0, 2.0), 3))
        f = 0.45 * self.nz_(ii, 21.0, (2.0, seed + 5.0, 1.0), 2) + 0.55 * self.nz_(ii, 58.0, (seed + 3.0, 1.0, 6.0), 2)
        w = f - (0.47 + 0.36 * (1 - k * e * (0.34 + 0.66 * g_)))
        prim, bare = (w > 0) & (w <= 0.050), w > 0.050
        jp = ii[prim]
        self.mixc(jp, self.lin(PRIMER_C)[None] * (0.62 + 0.40 * self.hi[jp])[:, None], 0.86)
        jb = ii[bare]
        self.C[jb] = self.lin(BARE_C)[None] * (0.72 + 0.46 * self.hi[jb])[:, None]
        self.GL[jb] += 0.09
        self.H[ii[prim | bare]] -= 0.00016

    def handwear(self, ii, c, r, k=1.0, seed=0.0, tube=False):
        """El ve ayakla aşınan yer: c çevresinde boya hafif cilalanır; astar ve koyu çelik yalnız kenarda (tube: tutunulan boru ve kolda
        bütün yüzeyde) çıkar."""
        if not len(ii):
            return
        c = np.asarray(c, np.float32)
        d = np.sqrt((self.x[ii] - c[0]) ** 2 + (self.y[ii] - c[1]) ** 2 + (self.z[ii] - c[2]) ** 2)
        m = d < r
        ii = ii[m]
        if not len(ii):
            return
        a = np.clip(1 - d[m] / r, 0, 1) ** 0.8 * k
        cv, nr = self.edges()
        e = np.ones(len(ii), np.float32) if tube else np.clip(np.maximum(np.maximum(cv[ii], 0.75 * nr[ii]), np.maximum(self._rim[ii], 0.75 * self._in[ii])), 0, 1)
        n1 = self.nz_(ii, 30.0, (seed + 1.0, 3.0, 7.0), 3)
        n2 = self.nz_(ii, 75.0, (2.0, seed + 5.0, 1.0), 2)
        self.mixc(ii, self.lin(0x4C3B2C), 0.08 * a * (0.4 + 1.2 * n1))
        self.GL[ii] += (0.05 * a).astype(np.float32)
        w = a * e * (0.42 + 0.80 * n1) * (0.8 + 0.4 * n2)
        prim, bare = (w > 0.48) & (w <= 0.64), w > 0.64
        jp = ii[prim]
        self.mixc(jp, self.lin(PRIMER_C)[None] * (0.68 + 0.40 * self.hi[jp])[:, None], 0.80)
        jb = ii[bare]
        self.C[jb] = self.lin(BARE_C)[None] * (0.78 + 0.42 * self.hi[jb])[:, None]
        self.GL[jb] += 0.12

    def walkway(self, ii, k=1.0):
        """Baklava sac: sırtlar ayak altında aşınmış koyu metal, araları kirli."""
        if not len(ii):
            return
        rib = self.kf(ii, self.BASE_C) > 1.09
        a = _ss(0.36, 0.66, self.nz_(ii, 3.5, (1.0, 8.0, 3.0), 3)) * k
        self.mixc(ii, self.lin(0x564E45), np.where(rib, 0.22 + 0.48 * a, 0.0))
        self.mixc(ii, self.lin(GRIME_C), np.where(rib, 0.0, 0.16 + 0.20 * a))
        self.GL[ii] += np.where(rib, 0.12 * a, -0.02).astype(np.float32)

    def dust(self, ii, k=0.35, top=1.5):
        """_pz1'deki toz katmanı, bu aracın kahveye çalan toz rengiyle."""
        if not len(ii):
            return
        y, ny = self.y[ii], self.ny[ii]
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        dn = self.nz_(ii, 2.6, (3.3, 0.0, 9.1), 3)
        a = k * (side * _ss(top, 0.35, y) * (0.45 + 0.55 * dn) + 0.45 * np.clip((ny - 0.6) / 0.4, 0, 1) * (0.25 + 0.75 * dn))
        self.mixc(ii, self.lin(DUST_C)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], a)
        self.GL[ii] -= (0.5 * a).astype(np.float32)

    def lens(self, ii, c):
        """Far camı (c: ortası, x ve y): duru gri cam (üstü koyu, altı açık: aynanın ters yansıması), kenarında yumuşak geçişli koyu ayna
        bileziği. Camda enine yalnız 5–6 doku var: keskin bilezik lekeye dönüşür."""
        if not len(ii):
            return
        cx, cy = c
        dy = (self.y[ii] - cy) / 0.056
        r = np.hypot(self.x[ii] - cx, self.y[ii] - cy)
        t = np.clip(0.5 - 0.6 * dy, 0, 1)[:, None]
        col = self.lin(0x6A6964) * (1 - t) + self.lin(0x97958D) * t
        k = 0.66 * _ss(0.030, 0.056, r)[:, None]
        col = col * (1 - k) + self.lin(0x302E2B) * k
        gl_ = 0.7 + 0.8 * np.clip((self.ny[ii] + 0.2) / 1.2, 0, 1)           # koşucunun cam çarpanı
        self.C[ii] = col / gl_[:, None]

    def tracks(self, ii, mudk=1.0, seed=0.0):
        """Palet: dokular en yakın baklanın çerçevesinde (a enine, s boyuna, b dışa). Paslı manganlı çelik; tırnak çubuğunun üstü ve kılavuz
        dişlerinin yanları parlamış; pencereler, ek yeri ve pim yuvası koyu; girintide çamur; iç yüzde tekerin yolu düzgün koyu çelik."""
        if not TRACK_LINKS or not len(ii):
            return
        O = np.array([l_[0] for l_ in TRACK_LINKS], np.float32)
        E = [np.array([l_[k] for l_ in TRACK_LINKS], np.float32) for k in (1, 2, 3)]
        LL = np.array([l_[4] for l_ in TRACK_LINKS], np.float32)
        p = np.stack([self.x[ii], self.y[ii], self.z[ii]], -1).astype(np.float32)
        idx = np.empty(len(ii), np.int64)
        o2 = (O * O).sum(-1)
        for c0 in range(0, len(ii), 40000):
            q_ = p[c0:c0 + 40000]
            d2 = (q_ * q_).sum(-1)[:, None] + o2[None, :] - 2.0 * (q_ @ O.T)
            idx[c0:c0 + 40000] = np.argmin(d2, 1)
        dp = p - O[idx]
        a, s, b = ((dp * e[idx]).sum(-1) for e in E)
        aa, L = np.abs(a), LL[idx]
        t = s / L + 0.5                                     # 0…1: tırnak 0,52–0,68'de
        Ly = O[idx, 1]
        horn = b < -T_IN - 0.003
        inner = ~horn & (b < -T_IN + 0.003) & (aa < BAND_W + 0.002)
        outer = ~horn & ~inner & (aa < W_BODY - 0.001)
        side = ~horn & ~inner & ~outer
        bar = (b > T_OUT + 0.55 * GR)
        body = (t < 0.40) | (t > 0.84)
        win = (outer | inner) & (aa > 0.046) & (aa < 0.078) & (t > 0.04) & (t < 0.34)
        gap = ((t < 0.022) | (t > 0.978)) & ~horn & ~(aa > W_BODY + 0.001)
        path = inner & (aa > 0.026) & (aa < 0.084)
        rn = self.nz_(ii, 9.0, (1.0 + seed, 4.0, 2.0), 3)
        fn = self.nz_(ii, 31.0, (5.0, 1.0 + seed, 8.0), 2)
        ru = 0.02 + 0.30 * rn
        col = self.lin(0x383532)[None] * (1 - ru)[:, None] + self.lin(0x503B2B)[None] * ru[:, None]
        col *= (0.82 + 0.36 * self.hi[ii])[:, None]
        pol = np.clip(0.45 + 0.6 * (fn - 0.5) + 0.35, 0, 1)
        bright = bar | (horn & (rn < 0.60))
        col = np.where(bright[:, None], col * (1 - 0.72 * pol)[:, None] + self.lin(0x8E8A84)[None] * (0.72 * pol)[:, None], col)
        # Tırnağın iki ucundaki çukur (dökümde): koyu
        dim = bar & (np.abs(aa - 0.106) < 0.010) & (np.abs(t - 0.60) < 0.055)
        col = np.where(dim[:, None], col * 0.45, col)
        col = np.where(path[:, None], col * 0.35 + self.lin(0x48423B)[None] * 0.65, col)
        col = np.where(win[:, None], self.lin(0x110E0B)[None] * np.ones((len(ii), 1), np.float32), col)
        col = np.where(gap[:, None], col * 0.40, col)
        # Çamur: girintiler, yanlar, iç yüzün kenarları; alt kolda yaş, üst kolda kuru
        low, up_ = Ly < 0.10, Ly > 0.48
        fac = np.where(low, 0.90, np.where(up_, 0.36, 0.60)) * mudk
        mn = self.nz_(ii, 5.0, (2.0, 7.0 + seed, 3.0), 3)
        rec = outer & ~bar
        amt = 0.80 * (rec & body) + 0.55 * (rec & ~body) + 0.35 * (win & outer) + 0.50 * side + 0.65 * (inner & (aa > 0.088)) + 0.12 * bar + 0.15 * horn
        amt = amt * (0.40 + 0.75 * mn) * fac
        wet = np.where(low, 0.85, np.where(up_, 0.15, 0.45)).astype(np.float32)
        mcol = self.lin(MUD_DRY)[None] * (1 - wet)[:, None] + self.lin(MUD_WET)[None] * wet[:, None]
        mcol = mcol * (0.82 + 0.36 * fn)[:, None]
        ma = np.clip(1.10 * amt, 0, 0.92)
        col = col * (1 - ma)[:, None] + mcol * ma[:, None]
        # Düz dış örtü (yakında kabartmanın 4 mm altında gizli): uzakta kabartmanın yerine görünür, ortalama rengini ve gölgesini alır
        fe = self.nx[ii] * E[2][idx, 0] + self.ny[ii] * E[2][idx, 1] + self.nz[ii] * E[2][idx, 2]
        band = (np.abs(b - (T_OUT - 0.004)) < 0.0012) & (fe > 0.8) & ~win
        skin = (np.abs(aa - BAND_W) < 0.0008) & (np.abs(self.nx[ii]) > 0.9) & ~horn
        ref = outer & ~band & (Ly > 0.42)
        bj = np.flatnonzero(band | skin)
        if len(bj) and ref.any():
            mc = col[ref].mean(0)
            col[bj] = mc[None] * (0.80 + 0.30 * self.hi[ii[bj]] + 0.25 * (rn[bj] - 0.5))[:, None]
            ma[bj] = float(ma[ref].mean())
            self.set_ao(ii[bj], float(self.AO[ii[ref]].mean()), float(self.AOS[ii[ref]].mean()))
        self.C[ii] = col
        self.H[ii] += (0.0004 * (rn - 0.5) + 0.0012 * ma * (mn - 0.3) - 0.002 * dim).astype(np.float32)
        self.GL[ii] += (0.10 * ma * wet + 0.12 * path).astype(np.float32)
        steel = bright & (ma < 0.35) & (pol > 0.45) & ~dim
        self.set_cls(ii[~steel], EARTH)
        self.set_cls(ii[steel], STEEL)
        # Koşucu çeliğe mavimsi gri karıştırır: tırnak üstü nötr koyu çelik kalsın diye giriş rengi ona göre
        js = ii[steel]
        want = self.lin(0x77716A)[None] * (0.72 + 0.50 * self.hi[js])[:, None]
        self.C[js] = np.clip((want / np.array([0.96, 0.99, 1.05], np.float32) - 0.45 * self.lin(0x5C6064)) / 0.55, 0.004, 1)

    def muffler(self, ii, outs=(), seed=0.0):
        """Susturucu, boru ve egzoz ağzı: ısıdan yanmış boya, ince taneli pas, sıcak uçta is (mat)."""
        if not len(ii):
            return
        n1 = self.nz_(ii, 7.0, (2.0 + seed, 3.0, 1.0), 3)
        n2 = self.nz_(ii, 24.0, (5.0, 1.0, 4.0 + seed), 2)
        n3 = self.nz_(ii, 55.0, (8.0 + seed, 6.0, 2.0), 2)
        col = self.lin(0x2C241D)[None] * (1 - n1)[:, None] + self.lin(0x523A28)[None] * n1[:, None]
        rust = np.clip((n2 - 0.46) / 0.20, 0, 1) * (0.50 + 0.50 * n3)
        col = col * (1 - 0.70 * rust)[:, None] + self.lin(0x6E3C20)[None] * (0.70 * rust)[:, None]
        hot = np.clip((n3 - 0.70) / 0.12, 0, 1) * rust
        col = col * (1 - 0.5 * hot)[:, None] + self.lin(0x8C5028)[None] * (0.5 * hot)[:, None]
        ash = np.clip((0.32 - n1) / 0.12, 0, 1) * (n3 > 0.42)
        col = col * (1 - 0.22 * ash)[:, None] + self.lin(0x5E564C)[None] * (0.22 * ash)[:, None]
        y = self.y[ii]
        sot = 0.30 * _ss(MUF[1] - 0.01, MUF[1] - MUF_R, y)
        for (o, r) in outs:
            d = np.sqrt((self.x[ii] - o[0]) ** 2 + (y - o[1]) ** 2 + (self.z[ii] - o[2]) ** 2)
            sot = np.maximum(sot, np.clip(1 - d / (r * 6.0), 0, 1) ** 0.7)
        col = col * (1 - 0.8 * sot)[:, None] + self.lin(SOOT_C)[None] * (0.8 * sot)[:, None]
        self.C[ii] = col * (0.92 + 0.16 * self.hi[ii])[:, None]
        self.H[ii] += (0.0007 * (n2 - 0.5) + 0.0004 * rust).astype(np.float32)
        self.set_cls(ii, EARTH)

    def wires(self, ii):
        """Susturucunun tel kafesi ve bilezikleri: paslı koyu çelik."""
        if not len(ii):
            return
        n = _ss(0.38, 0.64, self.nz_(ii, 11.0, (3.0, 1.0, 5.0), 3))
        col = self.lin(0x3B342D)[None] * (1 - n)[:, None] + self.lin(0x5C3C28)[None] * n[:, None]
        self.C[ii] = col * (0.80 + 0.40 * self.hi[ii])[:, None]
        self.GL[ii] += 0.08
        self.set_cls(ii, EARTH)

    def cage(self, ii):
        """Tel kafesin arkasındaki silindir: koyu (teller geometri)."""
        if not len(ii):
            return
        n = self.nz_(ii, 6.0, (1.0, 2.0, 3.0), 3)
        self.C[ii] = self.lin(0x2A2019)[None] * (0.75 + 0.5 * n)[:, None]
        self.set_cls(ii, EARTH)


for _n, _v in (('MUD_DRY', MUD_DRY), ('MUD_WET', MUD_WET), ('MUD_MID', MUD_MID)):
    pass    # _pz1'in renkleri değişmez (ortak modül); buradaki tonlar çağrılarda dry= / wetc= ile verilir


def on_wheels(Q, ii):
    m = np.zeros(len(ii), bool)
    for (xc, zc, yc, R) in wheels_of():
        m |= (np.abs(np.abs(Q.x[ii]) - xc) < 0.17) & ((Q.z[ii] - zc) ** 2 + (Q.y[ii] - yc) ** 2 < (R * 1.04) ** 2)
    return m


def weather(Q, base_mask, mud=1.0, dust=1.0, seed=0.0):
    """Palet, yürüyüş takımı ve alt gövdede çamur, çamurluk altında kabuk, lastiklerde toz, susturucu pası, egzoz isi, toz."""
    pnt = Q.cls == PAINT
    x, y, z = Q.x, Q.y, Q.z
    trk = base_mask & Q.mark(TRACK_C) & (np.abs(np.abs(x) - TRACK_X) < 0.16) & (y < 0.90)
    Q.tracks(np.flatnonzero(trk), mudk=mud, seed=seed)
    mufm = base_mask & Q.mark(MUF_C) & (x < -0.6) & (z < Z_COMP + 0.03) & (y > 0.9)
    Q.muffler(np.flatnonzero(mufm), outs=[(o, r) for (o, d, r) in EXHAUST_OUT], seed=seed)
    # Tel kafes
    rad = np.hypot(x - MUF[0], y - MUF[1])
    cag = base_mask & ~mufm & pnt & (np.abs(rad - CAGE_R + 0.001) < 0.0022) & (z < MUF[2]) & (z > MUF[3]) & (np.abs(Q.nz) < 0.3)
    Q.cage(np.flatnonzero(cag))
    wir = base_mask & ~mufm & ~cag & pnt & (rad > CAGE_R - 0.0085) & (rad < CAGE_R + 0.014) & (z < MUF[2] + 0.02) & (z > MUF[3] - 0.02) & (y > MUF[1] - 0.115)
    Q.wires(np.flatnonzero(wir))
    tyre = base_mask & Q.mark(TYRE_C) & (Q.cls == RUBBER)
    ti = np.flatnonzero(tyre)
    Q.mixc(ti, Q.lin(0x6C5E4C)[None] * (0.8 + 0.4 * Q.hi[ti])[:, None], 0.05 + 0.16 * Q.nz_(ti, 6.0, (3.0, 1.0, 2.0), 2) + 0.10 * np.clip(Q.ny[ti], 0, 1))
    rest = base_mask & ~trk & ~mufm & Q.cover
    fy = 0.93
    lo = rest & pnt & (y < fy + 0.02)
    li = np.flatnonzero(lo & ((np.abs(x) > HULL_X - 0.03) | (z > 1.60) | (z < -1.45)))
    onw = on_wheels(Q, li)
    # Tekerler, makaralar, dişli ve avara gövdeden belirgin koyu: yağlı kir; toz yalnız girintide
    wj = li[onw]
    Q.mixc(wj, Q.lin(0x2E241B)[None] * (0.85 + 0.3 * Q.hi[wj])[:, None], 0.44 + 0.22 * _ss(0.36, 0.66, Q.nz_(wj, 5.0, (seed + 4.0, 1.0, 2.0), 3)))
    Q.mixc(wj, Q.lin(DUST_C)[None], 0.42 * np.clip((0.90 - Q.AOS[wj]) / 0.5, 0, 1) * (0.4 + 1.0 * Q.nz_(wj, 8.0, (1.0, seed + 2.0, 6.0), 2)))
    Q.grime(li[~onw], top=fy, k=0.55 * mud, seed=seed)
    Q.grime(li[onw], top=fy, k=0.30 * mud, seed=seed + 3.0)
    gi = np.flatnonzero(rest & (y < fy + 0.02) & ((np.abs(x) > HULL_X - 0.02) | (y < 0.50)))
    amt = Q.gear_mud(gi, wheels_of(), k=0.52 * mud, seed=seed)
    Q.apply_mud(gi, amt, film=0.18, cake=0.62, dry=MUD_MID, wetc=MUD_WET)
    tl = np.flatnonzero(tyre & (y < 0.20))
    Q.apply_mud(tl, np.clip(_ss(0.20, 0.02, y[tl]) * (0.4 + 0.8 * Q.nz_(tl, 9.0, (1.0, 5.0, 3.0), 2)), 0, 1) * mud, film=0.25, cake=0.7, dry=MUD_MID, wetc=MUD_WET)
    Q.set_cls(ti, EARTH)
    Q.GL[ti] += 0.06
    Q.spatter(np.flatnonzero(rest & (Q.cls == PAINT) & (np.abs(Q.ny) < 0.55) & (y < 0.90)), k=0.7 * mud, top=0.88, seed=seed)
    # Çamurluğun altı: paletin attığı çamur
    fu = rest & (Q.ny < -0.5) & (np.abs(x) > HULL_X) & (np.abs(x) < FENDER_X + 0.01) & (y > 0.76) & (y < 1.0)
    fi = np.flatnonzero(fu)
    Q.apply_mud(fi, np.clip(0.45 + 0.55 * Q.nz_(fi, 5.0, (4.0, 1.0, 6.0), 3), 0, 1) * mud, wet=0.35, dry=MUD_MID, wetc=MUD_WET)
    # Çamurlukların uçları: üstte de sıçramış çamur
    fe = rest & (Q.cls == PAINT) & (np.abs(x) > HULL_X + 0.02) & (y > 0.76) & (y < 1.01) & ((z > 1.75) | (z < -1.50))
    fj = np.flatnonzero(fe)
    ze = np.where(z[fj] > 0, _ss(1.75, 2.15, z[fj]), _ss(-1.50, -1.90, z[fj]))
    Q.apply_mud(fj, np.clip(ze * (0.15 + 0.60 * Q.nz_(fj, 6.0, (2.0, 9.0, 4.0), 3)), 0, 0.85) * mud, wet=0.40, dry=MUD_MID, wetc=MUD_WET)
    # Burnun ve arka levhanın altı
    for (zm_, sg) in ((1.60, 1), (-1.45, -1)):
        no = rest & (Q.cls == PAINT) & (sg * (z - zm_) > 0) & (y < 0.70) & (np.abs(x) < HULL_X) & (sg * Q.nz > -0.2)
        nj = np.flatnonzero(no)
        if len(nj):
            na = _ss(0.72, 0.30, y[nj]) * (0.18 + 0.95 * Q.nz_(nj, 5.0, (3.0, 7.0, 1.0 + sg), 3)) + 0.22 * _ss(0.45, 0.66, np.abs(x[nj]))
            Q.apply_mud(nj, np.clip(na, 0, 1) * mud * (0.95 if sg > 0 else 0.7), wet=_ss(0.60, 0.30, y[nj]) * 0.6, dry=MUD_MID, wetc=MUD_WET)
    # Toz
    # (yalnız alt gövde, çamurluklar ve yürüyüş takımı; ön üst levhada çok hafif)
    di = np.flatnonzero(rest & pnt & (Q.cls == PAINT) & (y < 1.02))
    dw = on_wheels(Q, di)
    gd = ~dw & (np.abs(x[di]) > HULL_X + 0.02) & (y[di] > 0.70)
    gl_ = ~dw & ~gd & (Q.ny[di] > 0.35)
    Q.dust(di[~dw & ~gd & ~gl_], k=0.16 * dust, top=0.98)
    Q.dust(di[gd], k=0.40 * dust, top=0.98)
    Q.dust(di[gl_], k=0.10 * dust, top=0.98)
    # Egzoz isi: çıkışın çevresi (arka çamurluk ucu, kafesin arka bileziği)
    bi = np.flatnonzero(base_mask & ~mufm & (z < -1.40) & (x < -0.3))
    for (o, d, r) in EXHAUST_OUT:
        c = Vector(o) + Vector(d) * 0.05
        Q.soot(bi, tuple(c), 0.42, up=1.5, k=0.85)
