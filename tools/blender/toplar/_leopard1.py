# Leopard 1 gövdesi (Gepard'ın taşıyıcısı): tekne, yan kutular, motor güvertesi, yürüyüş takımı, çift pimli lastik pabuçlu palet
# (2027-01-02, gepard modelcisi). Kullanan: toplar/gepard.py.
# Ölçüler: kullanıcının altı görselinden çözülen kameralarla (arac/cikti/gepard/plan.md), gerçek fotoğraflarla denetlendi.
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; yer y = 0; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import numpy as np
from mathutils import Vector, Matrix
import toplar_kit as K
import _abbot as A
import _m113 as H
import _sovpalet as SP
from toplar_kit import *  # noqa: F401,F403
from _m113 import (box, boxr, cyl, cylp, prism, plate, frame_of, lerp, poly, strip, Drop, DropIf, plate2s, open_box, lathe_sec,
                   rounded, cull_hidden, weld)  # noqa: F401
from _sovpalet import nut, nut_ring, nut_line, rv, rv_line, lathe_s, loft, quad, surf  # noqa: F401

sides, staple, lug, shackle, _Col = A.sides, A.staple, A.lug, A.shackle, A._Col

# ---------------------------------------------------------------- ölçüler
XC, TW = 1.350, 0.460                        # palet ortası, pabuç eni (uç bağlantılarıyla 0,55)
WZ = {1: (2.422, 1.733, 1.056, 0.330, -0.356, -1.040, -1.727), -1: (2.298, 1.607, 0.930, 0.207, -0.479, -1.165, -1.855)}
WY, WR, WRIM = 0.391, 0.323, 0.288
IZ, IY, IR = 3.124, 0.747, 0.300             # avara (önde)
SZ, SY, TEETH = -2.489, 0.724, 12            # zincir dişlisi (arkada)
RZ = {1: ((2.079, 0.913), (1.385, 0.930), (0.002, 0.893), (-1.376, 0.906)), -1: ((1.999, 0.910), (1.267, 0.938), (-0.116, 0.897), (-1.467, 0.911))}
RR = 0.098
EIN, EOUT, EPAD, EPAD2 = 0.026, 0.020, 0.042, 0.065        # pim çizgisinden iç yüze, çelik dış yüze, pabuç yüzüne
SPEC = SP.TrackSpec(pitch=0.160, width=TW, ein=EIN, eout=EOUT, grouser=0.0, horn=(0.080, 0.05, 0.034), paths=(0.035, 0.165))
HX = 1.000                                   # alt teknenin yanı
FX = 1.636                                   # yan taşmanın alt şeridi

TRACK_C = SP.TRACK_C
CONN_C = 0x4A453C                            # uç bağlantıları (açık, sürtünmüş çelik)
PAD_C = 0x232120
HID_C = 0x47402F                             # uzak görünüşün kaba çanakları (gövde boyası, bir adım farklı: boya kancası tanısın)
WIN_C = SP.WIN_C
LINKS = []                                   # (xc, p0, p1)
RUB_C = 0x2A2927                             # çamurluk lastiği
LOUV_C = 0x37342A                            # pancurların içi
MESH_C = 0x3B372B                            # delikli egzoz kapağı
ROPE_C = 0x2A2825
RED_C, ORANGE_C = 0x7E1A12, 0xB24A14
IN_C = 0x17150F
REDDOT_C = 0x9A2A20
KULP, CIV = (0.262, 2.672), (0.103, 2.660)      # ön güvertedeki kulp ve cıvata (x, z)
GLASS_L = 0x4A4F54
LENS_C = 0x6E706B                            # far camı (sönük)
FX2 = 1.606                                  # kutu ve kapakların dış alt kenarı


def mx(p):
    return (-p[0], p[1], p[2])


# güverte kesiti (z, y): önden arkaya
DECK = [(2.810, 1.445), (2.500, 1.488), (2.070, 1.520), (1.300, 1.545), (0.300, 1.560), (-0.780, 1.575), (-0.910, 1.600), (-1.615, 1.670), (-1.860, 1.680), (-3.595, 1.688)]


GRILLE = [(-0.595, -1.960), (0.595, -1.960), (0.595, -2.916), (-0.595, -2.916)]      # motor kapağındaki ızgara (x, z)
WELL = (-2.360, 0.501)                       # ızgaranın altındaki pervane kuyusu: merkez z, yarıçap
WELL_C, WIRE_C, VANE_C = 0x2B261B, 0x1D1912, 0x686049
HOLE_C = 0x15120C


def yd(z):
    for (z0, y0), (z1, y1) in zip(DECK, DECK[1:]):
        if z <= z0 and z >= z1:
            return lerp(y0, y1, (z0 - z) / (z0 - z1))
    return DECK[0][1] if z > DECK[0][0] else DECK[-1][1]


def yg(z):
    """Ön eğik levha (glasis)."""
    return 1.445 - (z - 2.810) * 0.530 / 0.778


GN = Vector((0, 0.778, 0.530)).normalized()  # glasisin normali


def G_(x, y):
    """Glasis üstünde (x, yükseklik) noktası."""
    return (x, y, 2.810 + (1.445 - y) * 0.778 / 0.530)


# ================================================================ palet
def loop_nodes(s):
    """Alt yol: zincir dişlisi, yürüyüş tekerleri (arkadan öne), avara."""
    return [((SZ, SY), ('S', TEETH), 0.0)] + [((z, WY), WR + EIN, 0.0) for z in sorted(WZ[s])] + [((IZ, IY), IR + EIN, 0.0)]


def pins(s):
    """Üst yol dönüş makaralarının tepesine oturur, aralarında biraz sarkar."""
    top = [((z, y + RR + EIN), sg) for (z, y), sg in zip(RZ[s], (0.012, 0.004, 0.028, 0.026))] + [(None, 0.012)]
    return SP.track_pins(loop_nodes(s), SPEC, top=top)


def _sec(w, ei, eo):
    c = 0.006
    return [(-w, eo - c), (-w + c, eo), (w - c, eo), (w, eo - c), (w, -ei + c), (w - c, -ei), (-w + c, -ei), (-w, -ei + c)]


STAD = [(s_ * (0.026 + 0.0272 * math.cos(t)), s_ * 0.0272 * math.sin(t)) for s_ in (1, -1) for t in [math.radians(v) for v in (-118, -62, -20, 20, 62, 118)]]
STAD = [(z, y * (1.0 if abs(z) > 0.02 else 0.90)) for z, y in STAD]      # bel: iki pim yuvası arasında incelir


def _conn(g, x0, x1, lv):
    """Uç bağlantısı: iki pimi tutan oval blok (yanlar ve dış yüz; ortasındaki çukuru boya çizer)."""
    with g.lvl(lv):
        bm = bmesh.new()
        a = [bm.verts.new((x0, y, z)) for (z, y) in STAD]
        c = [bm.verts.new((x1, y * 0.88, z * 0.95)) for (z, y) in STAD]
        n = len(STAD)
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((a[k], a[k2], c[k2], c[k]))
        bm.faces.new(c)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, CONN_C, PAINT)


def _altiyuz(g, P8, keep, col, cls=PAINT):
    """Sekiz köşeli blok, yalnız istenen yüzler (alt dörtlü 0–3, üst dörtlü 4–7; 'u' üst, k: k–k+1 yanı)."""
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in P8]
    ctr = sum((Vector(p) for p in P8), Vector()) / 8
    for k in keep:
        f = bm.faces.new([v[4], v[5], v[6], v[7]] if k == 'u' else [v[k], v[(k + 1) % 4], v[4 + (k + 1) % 4], v[4 + k]])
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - ctr) < 0:
            f.normal_flip()
    for q in [q for q in bm.verts if not q.link_faces]:
        bm.verts.remove(q)
    g.put(bm, col, cls)


def track(g, P, pitch):
    """Palet (sol yan; g aynalanmış olabilir). P düğümleri uç bağlantılarının ortası; bakla iki düğümün arasında. Bant: düğümlerde V oluk.
    Görünmeyen ayrıntı kurulmaz: yerdeki baklanın iç bağlantısı ve iç pabucu, üst koldaki kılavuz dişi."""
    n = len(P)
    w = TW / 2
    sec = lambda q, e, eo: [(XC + a, q.y + b * e.y, q.x + b * e.x) for a, b in ((-w, eo), (w, eo), (w, -EIN), (-w, -EIN))]
    rings, frames = [], []
    for i in range(n):
        p0, p1 = P[i], P[(i + 1) % n]
        u = (p1 - p0).normalized()
        ua = (p1 - P[i - 1]).normalized()
        nn, na = Vector((u.y, -u.x)), Vector((ua.y, -ua.x))
        rings.append(sec(p0, na, 0.002))
        rings += [sec(p0.lerp(p1, t), nn, EOUT) for t in (0.125, 0.875)]
        frames.append((H.shoe_frame(XC, p0, ua), H.shoe_frame(XC, p0.lerp(p1, 0.5), u), p0, p1))
    m, step, ns = len(rings), 24, 4
    for i0 in range(0, m, step):
        bm = bmesh.new()
        R = [[bm.verts.new(p) for p in rings[(i0 + j) % m]] for j in range(min(step, m - i0) + 1)]
        for A_, B_ in zip(R, R[1:]):
            for k in range(ns):
                k2 = (k + 1) % ns
                bm.faces.new((A_[k], A_[k2], B_[k2], B_[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, TRACK_C, PAINT)
    hx, hz, ins = 0.107, 0.0665, 0.005
    for (Mp, Mc, p0, p1) in frames:
        z, y = (p0 + p1) / 2
        up = y > 0.86 and -2.30 < z < 3.0    # üst kol: yan taşmanın altında, yalnız dışı görünür
        gnd = y < 0.052                      # yere basan bakla
        k_ = min(1.0, max(0.0, (y - 0.055) / 0.20))
        ep = lerp(EPAD, EPAD2, k_ * k_ * (3 - 2 * k_))           # yerdeki pabuç ezilir; havadaki tam kalınlıkta
        with g.at(Mc), g.lvl(1):
            for xo in (0.117,) if gnd else (0.117, -0.117):
                with g.at(Tr(xo, 0, 0)):
                    P8 = [(a * hx, -EOUT + 0.0001, b * hz) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + \
                         [(a * (hx - ins), -ep, b * (hz - ins)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    _altiyuz(g, P8, (0, 1, 2) if gnd else (('u', 0, 1, 2, 3) if xo > 0 or not up else ('u', 1)), PAD_C, RUBBER)
        with g.at(Mp):
            _conn(g, w - 0.014, w + 0.045, 1)
            if not (up or gnd):
                with g.at(Sc(-1, 1, 1)):
                    _conn(g, w - 0.014, w + 0.045, 2)
                with g.lvl(2):                # orta bağlantının dış yüzü
                    upd = tuple((g.Ms[-1].to_3x3() @ Vector((0, 1, 0))).normalized())
                    boxr(Drop(g, upd), -0.019, 0.019, -EOUT - 0.012, 0.0, -0.046, 0.046, CONN_C, PAINT)
            if not gnd:                       # uç bağlantısını sıkan cıvatanın başı
                with g.lvl(2), g.at(Tr(w + 0.012, -0.0165, 0)):
                    P8 = [(a * 0.012, 0.0, b * 0.012) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(a * 0.009, -0.018, b * 0.009) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    _altiyuz(g, P8, ('u', 0, 1, 2), CONN_C)
            if True:
                hh, hw, hl = SPEC.horn
                with g.lvl(1):                # kılavuz dişi: iki yaprak (içe ve birbirine bakan yüzleri görünmez)
                    for sg in (-1, 1):
                        zc = sg * 0.033
                        P8 = [(a * hw / 2, EIN - 0.006, zc + b * hl / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + \
                             [(a * hw * 0.32, EIN + hh, zc + b * 0.007 + sg * 0.004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        _altiyuz(g, P8, ('u', 1, 0 if sg < 0 else 2), TRACK_C)


# ================================================================ tekerler
def _tyre(g, z, y, x0, x1, R, Rr, n=36, lvl=None):
    """Lastik bandaj: sırt ve dış yanak (çift tekerin içe bakan yanağı görünmez)."""
    t = [(R - 0.010, x0), (R, x0 + 0.014), (R, x1 - 0.016), (R - 0.006, x1 - 0.004), (R - 0.017, x1), (Rr, x1)]
    lathe_sec(g, (0, y, z), 'x', t, n, parts=6 if n > 24 else 4, col=RUBBER_C, cls=RUBBER, lvl=lvl)


def _inner(g, z, y, x0, x1, R, Rr, lvl=1, n=24):
    """İç teker: sırtı ve dışa bakan yanağı (dış tekerin arkasında; yalnız aralıktan görünür)."""
    lathe_sec(g, (0, y, z), 'x', [(R - 0.010, x0), (R, x0 + 0.014), (R, x1 - 0.014), (R - 0.012, x1), (Rr * 0.72, x1)], n, parts=4, col=RUBBER_C, cls=RUBBER, lvl=lvl)


def _cap(g, x0, x1, rc, rl, col=None):
    """Dört kulaklı göbek kapağı (dış yüz + yan)."""
    pts = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        for d, r in ((-0.30, rl * 0.93), (0.0, rl), (0.30, rl * 0.93)):
            pts.append((r * math.cos(a + d), r * math.sin(a + d)))
        pts.append((rc * math.cos(a + math.pi / 4), rc * math.sin(a + math.pi / 4)))
    left = tuple(g.wdir((-1, 0, 0)))
    prism(Drop(g, left), pts, x0, x1, 'zy', col)


def _kaba(g, c, prof, n=12):
    """Uzak görünüşün kaba çanağı: ayrıntılı çanağın (düzey 1) hemen arkasında gizli durur; gölgesini boya kancası (unhide_ao) verir."""
    k = 1 / math.cos(math.pi / n)             # çokgenin kenarı daireye dışından değsin: ucu lastiğin içinde kalır, araç arkası görünmez
    lathe_sec(g, c, 'x', [(prof[0][0] * k, prof[0][1])] + prof[1:], n, col=HID_C)


def road_wheel(g, z, a0=0.0):
    """Çift yürüyüş tekeri (sol yan): derin çanak disk, sekiz bijon, koni göbek, dört kulaklı kapak, kırmızı tapa."""
    y = WY
    _tyre(g, z, y, 1.385, 1.512, WR, WRIM)
    _inner(g, z, y, 1.188, 1.315, WR, WRIM)
    _kaba(g, (0, y, z), [(0.287, 1.498), (0.236, 1.412), (0.092, 1.412), (0.072, 1.500), (0.0, 1.510)])
    lathe_sec(g, (0, y, z), 'x', [(WRIM, 1.511), (0.284, 1.519), (0.276, 1.518), (0.270, 1.505), (0.262, 1.468), (0.244, 1.436), (0.216, 1.420), (0.186, 1.416),
                                  (0.180, 1.424), (0.112, 1.427), (0.096, 1.434), (0.086, 1.452), (0.080, 1.515), (0.072, 1.526), (0.0, 1.527)], 32, lvl=1)
    with g.at(Tr(0, y, z) @ Rx(-a0)):
        with g.lvl(1):
            _cap(g, 1.524, 1.540, 0.066, 0.083)
            lathe(Drop(g, tuple(g.wdir((-1, 0, 0)))), (0, 0, 0), 'x', [(0.057, 1.540), (0.057, 1.560), (0.051, 1.568), (0.0, 1.570)], n=14)
        with g.lvl(2):
            lathe(g, (0, 0, 0), 'x', [(0.0125, 1.5695), (0.0115, 1.574), (0.0, 1.575)], REDDOT_C, PAINT, n=8)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                nut(g, (1.540, 0.072 * math.sin(a), 0.072 * math.cos(a)), (1, 0, 0), 0.017)
            for k in range(8):
                a = math.pi / 8 + k * math.pi / 4
                nut(g, (1.4245, 0.150 * math.sin(a), 0.150 * math.cos(a)), (1, 0, 0), 0.024)


def idler(g, a0=0.2):
    """Avara (önde): kaplamalı kasnak, çanak, 16 cıvatalı halka, flanşlı göbek."""
    y, z = IY, IZ
    _tyre(g, z, y, 1.385, 1.512, IR, 0.262)
    _inner(g, z, y, 1.188, 1.315, IR, 0.262)
    _kaba(g, (0, y, z), [(0.261, 1.495), (0.215, 1.424), (0.092, 1.448), (0.072, 1.518), (0.0, 1.525)])
    lathe_sec(g, (0, y, z), 'x', [(0.262, 1.511), (0.258, 1.518), (0.250, 1.517), (0.244, 1.500), (0.236, 1.462), (0.222, 1.440), (0.206, 1.432), (0.204, 1.440),
                                  (0.146, 1.442), (0.140, 1.456), (0.128, 1.460), (0.108, 1.462), (0.100, 1.500), (0.082, 1.506), (0.078, 1.528), (0.060, 1.536), (0.0, 1.537)], 32, lvl=1)
    with g.at(Tr(0, y, z) @ Rx(-a0)), g.lvl(2):
        for k in range(16):
            a = k * math.pi / 8
            nut(g, (1.4405, 0.178 * math.sin(a), 0.178 * math.cos(a)), (1, 0, 0), 0.018)
        for k in range(8):
            a = k * math.pi / 4 + 0.2
            nut(g, (1.504, 0.091 * math.sin(a), 0.091 * math.cos(a)), (1, 0, 0), 0.014)
        lathe(g, (0, 0, 0), 'x', [(0.011, 1.536), (0.010, 1.543), (0.0, 1.545)], REDDOT_C, PAINT, n=8)


def roller(g, z, y):
    """Dönüş makarası: lastikli küçük teker, kubbe kapak, tekneye ayak."""
    _tyre(g, z, y, 1.405, 1.492, RR, 0.073, n=24)
    lathe_sec(g, (0, y, z), 'x', [(0.073, 1.490), (0.068, 1.494), (0.062, 1.478), (0.050, 1.474), (0.046, 1.500), (0.034, 1.512), (0.0, 1.516)], 20)
    with g.lvl(1):
        lathe_sec(g, (0, y, z), 'x', [(0.055, HX), (0.050, 1.20), (0.045, 1.405)], 12)
        lathe_sec(g, (0, y, z), 'x', [(0.073, 1.405), (0.045, 1.405)], 20)
        lathe_sec(g, (0, y, z), 'x', [(0.095, HX), (0.095, 1.025), (0.0, 1.025)], 16)
    with g.lvl(2):
        nut_ring(g, (1.4745, y, z), (1, 0, 0), 0.056, 6, 0.011)


def sprocket(g, phase, Rp):
    """Zincir dişlisi (arkada): iki 12 dişli çember, 12 cıvatalı bilezik, altı çift kaburgalı gövde, kapaklı göbek; içte son dişli kutusu."""
    dA = 2 * math.pi / TEETH
    r0, r1 = 0.272, Rp + 0.020
    # diş: düğümlerin (uç bağlantılarının) arasında; phase düğüm açısı
    prof = ((r0, -0.16), (r0 + 0.006, -0.112), (r1 - 0.011, -0.070), (r1, -0.052), (r1, 0.052), (r1 - 0.011, 0.070), (r0 + 0.006, 0.112), (r0, 0.16))
    pts = [(SZ + r * math.cos(phase + (k + 0.5) * dA + a), SY + r * math.sin(phase + (k + 0.5) * dA + a)) for k in range(TEETH) for (r, a) in prof]
    per, ri = len(prof), 0.208
    halves = []
    for k0, k1 in ((0, 6), (6, 12)):
        a0, a1 = phase + (k0 + 0.5) * dA - 0.16, phase + (k1 + 0.5) * dA - 0.16
        inner = [(SZ + ri * math.cos(lerp(a0, a1, j / 12)), SY + ri * math.sin(lerp(a0, a1, j / 12))) for j in range(13)]
        halves.append(pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]] + inner[::-1])
    xo, xi = 1.604, 1.096
    for x0, lv in ((xo, None), (xi, 1)):
        for hp in halves:
            plate(SP.Split(g, 50), hp, [], x0 - 0.014, x0 + 0.014, 'zy', lvl=lv)
    with g.at(Tr(0, SY, SZ)):
        _kaba(g, (0, 0, 0), [(0.204, xo - 0.126), (0.150, xo - 0.126), (0.146, xo - 0.068), (0.095, xo - 0.066), (0.092, xo - 0.022), (0.0, xo - 0.016)])
        # bilezik
        lathe_sec(g, (0, 0, 0), 'x', [(0.266, xo + 0.013), (0.261, xo + 0.021), (0.216, xo + 0.021), (0.208, xo + 0.014), (0.206, xo - 0.034)], 36, lvl=1)
        # göbek
        lathe_sec(g, (0, 0, 0), 'x', [(0.168, xo - 0.120), (0.166, xo - 0.064), (0.160, xo - 0.058), (0.108, xo - 0.056), (0.104, xo - 0.020), (0.098, xo - 0.012), (0.030, xo - 0.006),
                                      (0.028, xo + 0.008), (0.020, xo + 0.013), (0.0, xo + 0.014)], 28, lvl=1)
        # gövde borusu (iki çemberin arası) ve içi
        lathe_sec(g, (0, 0, 0), 'x', [(0.245, xi + 0.014), (0.215, xi + 0.10), (0.205, XC), (0.215, xo - 0.10), (0.245, xo - 0.014)], 24, lvl=1)
        lathe_sec(g, (0, 0, 0), 'x', [(0.2065, xo - 0.034), (0.1885, xo - 0.034), (0.188, xo - 0.116), (0.168, xo - 0.118)], 24, col=WIN_C, cls=BLACK, lvl=1)
        lathe_sec(g, (0, 0, 0), 'x', [(0.12, xi - 0.02), (0.19, xi - 0.016)], 24, lvl=1)
        with g.lvl(1):
            for k in range(6):                # kaburga çiftleri: göbekten bileziğe
                a = phase + 2 * math.pi * k / 6 + 0.2
                with g.at(Rx(-a)):
                    for o in (-0.016, 0.016):
                        loft(g, [[(xo - 0.100, o - 0.005, 0.120), (xo - 0.100, o + 0.005, 0.120), (xo - 0.050, o + 0.005, 0.120), (xo - 0.050, o - 0.005, 0.120)],
                                 [(xo - 0.090, o - 0.005, 0.209), (xo - 0.090, o + 0.005, 0.209), (xo - 0.004, o + 0.005, 0.209), (xo - 0.004, o - 0.005, 0.209)]], caps=False)
                    quad(g, [(xo - 0.072, -0.014, 0.118), (xo - 0.072, 0.014, 0.118), (xo - 0.030, 0.014, 0.209), (xo - 0.030, -0.014, 0.209)], (1, 0, 0))
        with g.lvl(2):
            for k in range(12):
                a = phase + k * dA + 0.10
                nut(g, (xo + 0.021, 0.239 * math.sin(a), 0.239 * math.cos(a)), (1, 0, 0), 0.026)
                nut(g, (xo - 0.057, 0.134 * math.sin(a), 0.134 * math.cos(a)), (1, 0, 0), 0.030, h=0.018)
            for k in range(8):
                a = phase + k * math.pi / 4
                nut(g, (xo - 0.0095, 0.072 * math.sin(a), 0.072 * math.cos(a)), (1, 0, 0), 0.010)
    lathe_sec(g, (0, SY, SZ), 'x', [(0.300, HX - 0.02), (0.300, 1.030), (0.215, 1.052), (0.200, 1.085), (0.0, 1.085)], 24, lvl=1)


def suspension(g, z, i, s):
    """Kol, burulma çubuğu yatağı, sönümleyici kapağı (4. tekerde yok), yaylı tampon."""
    with g.lvl(1):
        pz, py = z + 0.345, 0.520            # yatak (iki tekerin arasında görünür)
        loft(g, [[(x, yy + dy, zz + dz) for (x, dy, dz) in ((1.07, -h * 0.9, -h * 0.35), (1.15, -h * 0.9, -h * 0.35), (1.15, h * 0.9, h * 0.35), (1.07, h * 0.9, h * 0.35))]
                 for (zz, yy, h) in ((z, WY, 0.055), (lerp(z, pz, 0.5), lerp(WY, py, 0.5) - 0.006, 0.048), (pz, py, 0.060))], caps=False)
        cyl(Drop(g, tuple(g.wdir((-1, 0, 0)))), (1.085, py, pz), 0.072, 0.17, 'x', n=16)
        cylp(g, (1.05, WY, z), (1.20, WY, z), 0.060, n=12)
        # tekne yanındaki kabartma yatak evi
        half = [(pz + 0.150 * math.cos(t), py + 0.02 + 0.105 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
        left = tuple(g.wdir((-1, 0, 0)))
        prism(Drop(g, left, tuple(g.wdir((0, -1, 0)))), [(pz + 0.150, 0.455)] + half + [(pz - 0.150, 0.455)], HX, 1.026, 'zy')
        if i != 3:                           # sönümleyici kapağı: üst ucu arkaya yatık, pahlı uzun sac kutu
            M = frame_of(Vector((1, 0, 0)), Vector((0, 0.772, -0.636)).normalized(), Vector((0, 0.636, 0.772)).normalized(), (HX, 0.720, z - 0.055))
            with g.at(M):
                O = [(-0.076, -0.190), (0.076, -0.190), (0.076, 0.070), (0.040, 0.118), (-0.040, 0.118), (-0.076, 0.070)]
                I_ = [(-0.052, -0.190), (0.052, -0.190), (0.052, 0.058), (0.030, 0.092), (-0.030, 0.092), (-0.052, 0.058)]
                h = 0.085
                bm = bmesh.new()
                lo = [bm.verts.new((0.0, b, a)) for (a, b) in O]
                md = [bm.verts.new((h - 0.022, b, a)) for (a, b) in O]
                tp = [bm.verts.new((h, b, a)) for (a, b) in I_]
                for k in range(6):
                    k2 = (k + 1) % 6
                    bm.faces.new((lo[k], lo[k2], md[k2], md[k]))
                    bm.faces.new((md[k], md[k2], tp[k2], tp[k]))
                bm.faces.new(tp)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
                g.put(bm)
                cyl(g, (0.045, 0.165, 0.0), 0.034, 0.09, 'x', n=12)
                boxr(g, 0.0, 0.05, 0.10, 0.17, -0.022, 0.022)
                with g.lvl(2):
                    nut(g, (0.090, 0.165, 0.0), (1, 0, 0), 0.030)
        # yaylı tampon
        M = frame_of(Vector((1, 0, 0)), Vector((0, 0.960, 0.28)).normalized(), Vector((0, -0.28, 0.960)).normalized(), (HX, 0.720, z + 0.195))
        with g.at(M):
            boxr(Drop(g, left), 0.0, 0.105, 0.045, 0.062, -0.068, 0.068)
            if i < 2:
                cyl(g, (0.056, -0.020, 0.0), 0.046, 0.13, 'y', n=14)
            else:
                boxr(Drop(g, left), 0.0, 0.090, -0.085, 0.045, -0.042, 0.042)
            cyl(g, (0.056, -0.100, 0.0), 0.034, 0.04, 'y', RUBBER_C, RUBBER, n=10)


def running_gear(g):
    LINKS.clear()
    out = []
    for s in sides(g):
        P, pitch, nd = pins(s)
        ph = SP.sprocket_phase(P, (SZ, SY), nd[0][1])
        for i, z in enumerate(WZ[s]):
            road_wheel(g, z, a0=0.37 * (i + 1) + (0.5 if s < 0 else 0))
            suspension(g, z, i, s)
        idler(g)
        with g.lvl(1):
            for (z, y) in RZ[s]:
                roller(g, z, y)
        sprocket(g, ph, nd[0][1])
        track(g, P, pitch)
        with g.lvl(1):                        # avara krankı ve palet gergisi
            left = tuple(g.wdir((-1, 0, 0)))
            loft(g, [[(x, IY + dy, IZ + dz) for x, dy, dz in ((1.06, -0.07, 0.03), (1.15, -0.07, 0.03), (1.15, 0.07, -0.03), (1.06, 0.07, -0.03))],
                     [(x, 0.58 + dy, 2.86 + dz) for x, dy, dz in ((1.02, -0.085, 0.03), (1.12, -0.085, 0.03), (1.12, 0.085, -0.03), (1.02, 0.085, -0.03))]], caps=False)
            cyl(Drop(g, left), (1.065, 0.575, 2.86), 0.105, 0.15, 'x', n=18)
            cyl(g, (1.20, IY, IZ), 0.060, 0.20, 'x', n=14)
            cylp(g, (1.075, 0.905, 2.62), (1.075, 0.845, 2.90), 0.048, n=14)
            cylp(g, (1.075, 0.850, 2.86), (1.085, 0.790, 3.06), 0.030, STEEL_C, STEEL, n=10)
            box(Drop(g, left), (1.045, 0.865, 2.80), (0.13, 0.17, 0.055), M=Rx(0.22))
            box(Drop(g, left), (1.040, 0.700, 2.83), (0.10, 0.075, 0.15), M=Rx(0.3))
        for i in range(len(P)):
            LINKS.append((s * XC, tuple(P[i]), tuple(P[(i + 1) % len(P)])))
        out.append((len(P), round(pitch, 4)))
    return out


def wheels_list():
    """[(xc, z, y, R, tür)] boya kancaları için."""
    o = []
    for s in (1, -1):
        o += [(s * 1.45, z, WY, WR, 'w') for z in WZ[s]] + [(s * 1.45, IZ, IY, IR, 'i'), (s * 1.55, SZ, SY, 0.318, 's')]
        o += [(s * 1.45, z, y, RR, 'w') for z, y in RZ[s]]
    return o


# ================================================================ gövde yardımcıları
SEAMS = []                                   # boya kancasının çizdiği ek yerleri: (parça, noktalar, yarı en, derinlik)


def seam(pts, w=0.004, part='base'):
    SEAMS.append((part, [tuple(p) for p in pts], w))


def slab(g, pts, t, at, n, col=None, lvl=None, rim=1, pat=None, cls=PAINT, holes=()):
    """Yüzeye oturan ince sac: üst yüz tek levha, kenarı düzey `rim`. at(a, b, h) yerel düzlemi verir; n normal."""
    poly(g, [[at(a, b, t) for a, b in pts]] + [[at(a, b, t) for a, b in h] for h in holes], n, col, cls, pat, lvl)
    for lp in [pts] + list(holes):
        e = list(lp) + [lp[0]]
        c = sum((Vector(at(a, b, 0)) for a, b in lp), Vector()) / len(lp)
        sg = 1 if lp is pts else -1
        nn = Vector(n).normalized()
        strip(g, [at(a, b, -0.002) for a, b in e], [at(a, b, t) for a, b in e], lambda p: sg * ((p - c) - nn * (p - c).dot(nn)), col, cls, lvl=max(rim, lvl or 0))


def deck(x, z, h=0.0):
    return (x, yd(z) + h, z)


def deckM(x, z, h=0.0):
    """Güvertede yerel çerçeve: y güvertenin normali, z ileri."""
    dz = 0.05
    t = Vector((0, yd(z + dz) - yd(z - dz), 2 * dz)).normalized()
    n = t.cross(Vector((1, 0, 0))).normalized()
    return frame_of(Vector((1, 0, 0)), n, t, (x, yd(z) + h, z))


def glM(x, y, h=0.0):
    """Glasiste yerel çerçeve: x sağa-sola, y levha boyunca yukarı, z dışa."""
    c = Vector(G_(x, y)) + GN * h
    return basis(tuple(c), tuple(GN), (0, 1, 0))


def smooth(pts, n=5):
    """Catmull-Rom eğrisi."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            o.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-2]]


def nutb(g, c, n, s, h=None, lvl=2, col=None):
    nut(g, c, n, s, h=h, lvl=lvl, col=col)


# ================================================================ tekne
RA, RB, RC, RD, RE, RF = ((1.125, 1.688, -3.595), (1.376, 1.690, -3.106), (1.640, 1.372, -3.058), (1.639, 1.188, -3.335), (1.580, 1.191, -3.464), (1.456, 1.285, -3.562))
RN = Vector((0.730, 0.569, -0.378)).normalized()     # pah levhasının normali
LN = Vector((0, -0.615, -0.789)).normalized()        # arka alt levhanın normali (öne yatık)


def rl(x, y, h=0.0):
    """Arka alt levhada (x, y) noktası, h dışa."""
    p = Vector((x, y, -3.562 + (1.285 - y) * 0.7796)) + LN * h
    return tuple(p)


def rlM(x, y, h=0.0):
    return basis(rl(x, y, h), tuple(LN), (0, 1, 0))


def rfM(x, y, h=0.0):
    """Arka üst yüz (dike yakın)."""
    return basis((x, y, -3.562 - (y - 1.285) * 0.082 - h), (0, 0.08, -1), (0, 1, 0))


# stop lambası yuvasının ağzı (sol yan; arkadan bakınca saat yönünün tersine): üstü arka levhada, altı yatık levhada
YUVA = [(1.144, 1.214), (1.150, 1.285), (1.156, 1.385), (1.168, 1.424), (1.207, 1.454), (1.312, 1.449), (1.347, 1.385), (1.4395, 1.285), (1.4875, 1.214)]


def rz(y):
    """Arka yüzün z'si: üstte dike yakın levha, 1,285'in altında öne yatık levha."""
    return -3.562 - (y - 1.285) * 0.082 if y >= 1.285 else -3.562 + (1.285 - y) * 0.7796


def hull(g):
    P = lambda pts, out, **k: poly(g, [pts], out, **k)
    zr = lambda y: rl(0, y)[2]
    # karın ve burun
    P([(-1, 0.44, -2.90), (1, 0.44, -2.90), (1, 0.44, 3.05), (-1, 0.44, 3.05)], (0, -1, 0))
    P([(-1, 0.44, 3.05), (1, 0.44, 3.05), (1, 0.545, 3.20), (-1, 0.545, 3.20)], (0, -1, 0.7))
    P([(-1, 0.545, 3.20), (1, 0.545, 3.20), (1, 0.915, 3.588), (-1, 0.915, 3.588)], (0, -0.7, 0.7))
    P([G_(-1.40, 1.445), G_(1.40, 1.445), G_(1.61, 1.415), G_(1.61, 1.185), G_(1.0, 1.185), G_(1.0, 0.915), G_(-1.0, 0.915), G_(-1.0, 1.185), G_(-1.61, 1.185), G_(-1.61, 1.415)], tuple(GN))
    with g.lvl(1):                            # burun altı: yedek kaynak dikişi ve çeki kulağı dipleri
        weld(g, [(-1.0, 0.934, 3.562), (1.0, 0.934, 3.562)], r=0.012)
    for s in sides(g):
        sg = (1, 0, 0)
        # alt teknenin yanı
        P([(HX, 0.44, -2.90), (HX, 0.44, 3.05), (HX, 0.545, 3.20), (HX, 0.915, 3.588), (HX, 1.185, 3.192), (HX, 1.185, zr(1.185)), (HX, 0.48, zr(0.48))], sg)
        # yan taşmanın tabanı, alt şeridi ve sekisi
        P([(HX, 1.182, 3.195), (FX - 0.02, 1.182, 3.195), (FX, 1.182, 3.13), (FX, 1.182, -3.06), RD, RE, rl(1.50, 1.186), (HX, 1.182, -3.480)], (0, -1, 0))
        P([(FX, 1.182, -3.07), (FX, 1.182, 3.13), (FX, 1.250, 3.07), (FX, 1.250, -3.07)], sg)
        P([(1.56, 1.250, -1.86), (FX, 1.250, -1.86), (FX, 1.250, 3.07), (1.56, 1.250, 3.07)], (0, 1, 0))
        P([(FX2, 1.250, 2.80), (FX2, 1.250, 3.10), (FX2, 1.416, 2.853), (FX2, 1.416, 2.80)], sg)
        P([(1.40, 1.443, 2.812), (1.606, 1.414, 2.854), (1.606, 1.290, 2.815), (1.446, 1.396, 2.815), (1.40, 1.410, 2.812)], (0.1, 0.6, -0.8))
        # pah levhası (arka köşe)
        P([RA, RB, RC, RD, RE, RF], tuple(RN))
        # pahın altındaki üç köşe yan levha, pancurun arka dikmesi, pahla yatık arka levha arası
        P([RC, RD, (FX, 1.182, -3.06)], sg)
        P([(1.378, 1.6835, -3.062), RB, RC, (1.569, 1.372, -3.062)], (0.8, 0.5, 0.35))
        P([(1.569, 1.372, -3.062), RC, (FX, 1.250, -3.061)], (0.8, 0.3, 0.5))
        P([RF, RE, rl(1.50, 1.186), rl(*YUVA[-1]), (1.4395, 1.285, rz(1.285))], (0.1, -0.6, -0.78))
        # güvertenin kenar eğimi (kutuların üst kenarına iner)
        zs = [2.810, 2.500, 2.070, 1.300, 0.300, -0.780]
        ix = [(1.40, yd(z), z) for z in zs]
        ox = [(1.452, yd(z) - 0.060, z) for z in zs]
        ox[0] = (1.452, 1.437, 2.821)
        strip(g, ix, ox, (0.6, 0.8, 0))
        strip(g, ox + [(1.44, 1.480, -0.840)], [(1.425, 1.425, z) for _, _, z in ox] + [(1.425, 1.425, -0.840)], (0.9, -0.4, 0))      # kenarın altı kapalı: kutuların üstünden içerisi görünmesin
        P([(1.40, yd(-0.780), -0.780), (1.452, yd(-0.780) - 0.060, -0.780), (1.44, 1.480, -0.840), (1.349, 1.520, -0.840)], (0.5, 0.7, -0.4))
        P([(1.34, 1.505, -0.850), (1.470, 1.470, -0.850), (1.470, 1.470, -1.850), (1.34, 1.505, -1.850)], (0, 1, 0), lvl=0)
        # taretin arkasındaki eğik yan güverte
        P([(0.92, 1.600, -0.910), (1.118, 1.670, -1.615), (1.27, 1.625, -1.600), (1.349, 1.520, -0.840), (1.30, 1.540, -0.820)], (0.5, 0.9, 0.1))
        P([(1.118, 1.670, -1.615), (1.118, 1.680, -1.870), (1.39, 1.680, -1.870), (1.39, 1.625, -1.600), (1.27, 1.625, -1.600)], (0.2, 1, 0.1))
        P([(1.349, 1.520, -0.840), (1.27, 1.625, -1.600), (1.39, 1.625, -1.600), (1.44, 1.480, -0.840)], (0.7, 0.8, 0))
    # arka üst yüz ve öne yatık alt levha
    ck = [(x, y, rz(y)) for x, y in YUVA[1:-1]]
    P([RA, mx(RA), mx(RF)] + [mx(p) for p in ck[::-1]] + ck + [RF], (0, 0.08, -1))
    P([rl(-YUVA[0][0], YUVA[0][1]), rl(-1.150, 1.285), rl(1.150, 1.285), rl(*YUVA[0]), rl(*YUVA[-1]), rl(1.50, 1.186), rl(1.045, 1.186), rl(1.045, 0.80), rl(0.90, 0.48), rl(-0.90, 0.48), rl(-1.045, 0.80), rl(-1.045, 1.186), rl(-1.50, 1.186), rl(-YUVA[-1][0], YUVA[-1][1])], tuple(LN))
    P([rl(-0.90, 0.48), rl(0.90, 0.48), (0.90, 0.44, -2.90), (-0.90, 0.44, -2.90)], (0, -1, -0.5))
    # ön ve orta güverte (taretin altı açık kalır: taret halkası örter)
    zs = [2.810, 2.500, 2.070, 1.300, 0.300, -0.780, -0.910]
    for a, b in zip(zs, zs[1:]):
        w = 1.40 if b > -0.9 else 1.34
        P([(-1.40, yd(a), a), (1.40, yd(a), a), (w, yd(b), b), (-w, yd(b), b)], (0, 1, 0))
    P([(-0.92, 1.600, -0.910), (0.92, 1.600, -0.910), (1.118, 1.670, -1.615), (-1.118, 1.670, -1.615)], (0, 1, 0))
    # arka güverte
    yr = lambda z: yd(z)
    P([(-1.118, 1.670, -1.615), (1.118, 1.670, -1.615), (1.118, 1.680, -1.870), (-1.118, 1.680, -1.870)], (0, 1, 0))
    poly(g, [[(-1.39, 1.680, -1.870), (1.39, 1.680, -1.870), (1.376, yr(-3.106), -3.106), (1.125, yr(-3.595), -3.595), (-1.125, yr(-3.595), -3.595), (-1.376, yr(-3.106), -3.106)],
             [(x, yr(z), z) for x, z in GRILLE]], (0, 1, 0))             # ızgaranın altı açık


def side_box(g, z0, z1, yt0, yt1, yb, xt=1.440, xi=1.36, clips=(), cross=False, xb=None):
    """Yandaki kapaklı kutu (sol yanda kurulur, sağ için aynalanır): eğik dış yüz, yuvarlatılmış üst kenar; mandallar."""
    xb = xb or FX2
    def sec(z, yt):
        return [(xi, yt, z), (xt - 0.012, yt, z), (xt + 0.006, yt - 0.010, z), (xb, yb + 0.012, z), (xb, yb, z), (xi, yb, z)]
    dn = tuple(g.wdir((0, -1, 0)))
    loft(Drop(g, dn, tuple(g.wdir((-1, 0, 0)))), [sec(z0, yt0), sec(z1, yt1)])
    a, b = Vector((xt + 0.006, yt0 - 0.010, 0)), Vector((xb, yb + 0.012, 0))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0)).normalized()
    n = n if n.x > 0 else -n
    yat = lambda z: lerp(yt0, yt1, (z - z0) / (z1 - z0))
    for z in clips:
        p = Vector((xt + 0.006, yat(z) - 0.010, z)) + d * 0.050
        with g.at(basis(tuple(p), tuple(n), tuple(-d))), g.lvl(1):
            fr = [(-0.019, 0.046), (-0.019, -0.030), (-0.013, -0.045), (0.0, -0.050), (0.013, -0.045), (0.019, -0.030), (0.019, 0.046)]
            left = tuple(g.wdir((0, 0, -1)))
            prism(Drop(g, left), fr, 0.0, 0.007, 'xy')
            with g.lvl(2):
                boxr(Drop(g, left), -0.010, 0.010, -0.020, 0.060, 0.007, 0.015)
                nut(g, (0, 0.030, 0.015), (0, 0, 1), 0.012)
                nut(g, (0, -0.033, 0.007), (0, 0, 1), 0.014)
    if cross:
        L = (b - a).length
        with g.lvl(1):
            for (za, ua, zb_, ub) in ((z0 + 0.06, 0.82, z1 - 0.26, 0.20), (z0 + 0.24, 0.20, z0 + 0.42, 0.34), (z1 - 0.42, 0.52, z1 - 0.05, 0.84)):
                p0, p1 = a + d * L * ua + Vector((0, 0, za)), a + d * L * ub + Vector((0, 0, zb_))
                sweep(g, [p0, p1], [(-0.009, -0.001), (0.009, -0.001), (0.004, 0.006), (-0.004, 0.006)], up=tuple(n))


def right_side(g):
    """Sağ yan (aynalı çerçevede, +x dışa): dört kutu, araları, kolon."""
    side_box(g, -1.826, -0.773, 1.572, 1.572, 1.258, xt=1.400, xi=1.33, clips=(-1.655, -0.965), cross=True)
    side_box(g, -0.743, 0.335, 1.487, 1.487, 1.282, clips=(-0.488, 0.130))
    side_box(g, 0.614, 2.020, 1.482, 1.476, 1.272, clips=(0.850, 1.343, 1.832))
    side_box(g, 2.064, 2.822, 1.446, 1.408, 1.280, clips=(2.450,))
    # kutuların arkasındaki sac (aralıklardan görünür) ve A kutusunun üstünden güverteye çıkan eğik sac
    quad(g, [(1.425, 1.462, -0.79), (1.555, 1.250, -0.79), (1.555, 1.250, 2.79), (1.425, 1.440, 2.79)], (1, 0.6, 0))
    strip(g, [(1.385, 1.682, -1.868), (1.387, 1.627, -1.600), (1.402, 1.573, -1.318)], [(1.402, 1.568, -1.868), (1.402, 1.568, -1.600), (1.404, 1.566, -1.318)], (1, 0.3, 0))
    # B ile C arasındaki eğik sac köprü (açık renkli yükseltilmiş takoz)
    loft(Drop(g, tuple(g.wdir((0, -1, 0))), tuple(g.wdir((-1, 0, 0)))), [[(1.38, 1.482, z), (1.440, 1.478, z), (xb, 1.345, z), (xb, 1.25, z), (1.38, 1.25, z)] for z, xb in ((0.335, 1.530), (0.614, 1.530))], caps=False)
    with g.lvl(1):
        loft(Drop(g, tuple(g.wdir((-1, 0, 0)))), [[(1.45, 1.470, z), (1.475, 1.470, z), (1.585, 1.330, z), (1.585, 1.300, z), (1.45, 1.300, z)] for z in (0.400, 0.560)])
        for z in (0.385, 0.575):
            loft(g, [[(1.46, 1.478, z + d), (1.60, 1.300, z + d), (1.60, 1.262, z + d), (1.46, 1.262, z + d)] for d in (-0.008, 0.008)])
    # kutu A'nın arkasındaki çerçeve (pancurun önü)
    loft(Drop(g, tuple(g.wdir((-1, 0, 0)))), [[(1.36, 1.690, z), (1.392, 1.690, z), (1.630, 1.285, z), (1.630, 1.235, z), (1.36, 1.235, z)] for z in (-1.868, -1.836)])


def left_side(g):
    """Sol yan: delikli egzoz kapağı (ekli), ön külah, cıvatalı ön panel ve altındaki yarık, üstteki kutu."""
    prof = [(1.425, 1.471), (1.540, 1.471), (1.570, 1.463), (1.586, 1.449), (1.592, 1.431), (1.592, 1.286), (1.56, 1.286)]
    zj = (2.151, 1.958, 1.612, 0.837, 0.065, -0.283, -1.042, -1.640)
    for z0, z1 in zip(zj, zj[1:]):
        a, b = z0, z1                         # parçalar birbirine değer: dikişi bilezik örter (bileziksiz uzak görünüşte yarık kalmasın)
        # üst yuvarlak ve alt dudak boyalı sac; ortada delikli şerit
        for (i0, i1, col) in ((0, 4, None), (4, 5, 'm'), (5, 6, None)):
            pr = prof[i0:i1 + 1]
            if col == 'm':
                y0, y1, hp, hw = 1.3240, 1.4240, 0.01775, 0.0108      # altı sıra kare delik (adım 17,8 mm)
                n_ = max(3, int((a - b - 0.030) / hp))
                e_ = (a - b - (n_ - 1) * hp) / 2
                za, zb_ = a - e_ + hw / 2, b + e_ - hw / 2
                quad(g, [(1.592, 1.431, a), (1.592, 1.286, a), (1.592, 1.286, b), (1.592, 1.431, b)], (1, 0, 0), lvl=None)
                quad(g, [(1.5930, y1, za), (1.5930, y0, za), (1.5930, y0, zb_), (1.5930, y1, zb_)], (1, 0, 0), MESH_C)      # uzaktan ortalama ton
                quad(g, [(1.5938, y1, za), (1.5938, y0, za), (1.5938, y0, zb_), (1.5938, y1, zb_)], (1, 0, 0), HOLE_C, BLACK, lvl=2)
                gy, gw = (y1 - y0 - hw) / 5, hp - hw
                for k in range(5):
                    yc = y0 + hw / 2 + gy * (k + 0.5)
                    quad(g, [(1.5948, yc + (gy - hw) / 2, za), (1.5948, yc - (gy - hw) / 2, za), (1.5948, yc - (gy - hw) / 2, zb_), (1.5948, yc + (gy - hw) / 2, zb_)], (1, 0, 0), None, PAINT, lvl=2)
                for k in range(n_ - 1):
                    zc = a - e_ - hp * (k + 0.5)
                    quad(g, [(1.5954, y1, zc + gw / 2), (1.5954, y0, zc + gw / 2), (1.5954, y0, zc - gw / 2), (1.5954, y1, zc - gw / 2)], (1, 0, 0), None, PAINT, lvl=2)
            else:
                surf(g, [[(x, y, a) for x, y in pr], [(x, y, b) for x, y in pr]], out=((1.45, 1.30, (a + b) / 2), None) if i0 == 0 else ((0, 0, 0), (1, -0.5, 0)))
        with g.lvl(1):                        # ek yerinde bilezik
            pr = [(x + dx, y + dy) for (x, y), (dx, dy) in zip(prof[:6], ((0, 0.005), (0.001, 0.005), (0.003, 0.004), (0.005, 0.002), (0.005, 0), (0.005, 0)))]
            surf(g, [[(x, y, a - 0.016) for x, y in pr], [(x, y, a + 0.008) for x, y in pr]], out=((1.45, 1.30, a), None))
        with g.lvl(2):
            m = max(2, int(abs(a - b) / 0.26) + 1)
            for k in range(m):
                z = a - 0.05 + (b - a + 0.10) * k / max(1, m - 1)
                rv(g, (1.592, 1.297, z), (1, 0, 0), 0.007)
    # arkada açık kalan koyu boşluk ve arka duvarı
    quad(g, [(1.50, 1.46, -1.640), (1.50, 1.29, -1.640), (1.50, 1.29, -1.852), (1.50, 1.46, -1.852)], (1, 0, 0), IN_C, BLACK)
    surf(g, [[(x, y, -1.700) for x, y in prof[:4]], [(x, y, -1.852) for x, y in prof[:4]]], out=((1.45, 1.30, -1.78), None))
    poly(g, [[(1.40, 1.292, -1.640), (1.592, 1.292, -1.640), (1.592, 1.292, -1.852), (1.40, 1.292, -1.852)]], (0, 1, 0), IN_C, BLACK)
    quad(g, [(1.592, 1.310, -1.640), (1.592, 1.286, -1.640), (1.592, 1.286, -1.852), (1.592, 1.310, -1.852)], (1, 0, 0))
    # ön külah
    rows = []
    for z, k in ((2.155, 1.0), (2.240, 0.97), (2.305, 0.84), (2.345, 0.58), (2.362, 0.18)):
        c = Vector((1.47, 1.375, z))
        rows.append([c + (Vector((x, y, z)) - c) * k for x, y in prof])
    surf(g, rows, out=((1.47, 1.375, 2.10), None))
    # dipteki seki dolgusu: kapağın altı ile yan taşma şeridi arası
    quad(g, [(1.600, 1.286, 2.151), (1.600, 1.250, 2.151), (1.600, 1.250, -1.86), (1.600, 1.286, -1.86)], (1, 0, 0))
    # ön panel (z 2,16…2,86): eğik sac, iki cıvata; altında kaburgalı yarık
    a0, a1 = (1.452, 1.470), (1.600, 1.302)
    yt = lambda z: yd(z) - 0.030
    poly(g, [[(1.452, yt(2.16), 2.16), (1.452, yt(2.50), 2.50), (1.452, 1.437, 2.821), (1.600, 1.302, 2.95), (1.600, 1.302, 2.16)]], (0.75, 0.66, 0))
    with g.lvl(1):
        weld(g, [(1.452, 1.437, 2.825), (1.602, 1.302, 2.955)], r=0.006)
    quad(g, [(1.560, 1.302, 2.93), (1.560, 1.250, 2.93), (1.560, 1.250, 2.16), (1.560, 1.302, 2.16)], (1, 0, 0), IN_C, BLACK)
    poly(g, [[(1.560, 1.302, 2.16), (1.600, 1.302, 2.16), (1.600, 1.302, 2.95), (1.560, 1.302, 2.95)]], (0, -1, 0), lvl=1)
    with g.lvl(1):
        for z in (2.36, 2.58, 2.80):
            loft(g, [[(1.56, 1.302, z + d), (1.602, 1.302, z + d), (1.632, 1.252, z + d), (1.56, 1.252, z + d)] for d in (-0.011, 0.011)])
        boxr(g, 1.592, 1.634, 1.252, 1.262, 2.20, 2.86)
    with g.lvl(2):
        for z in (2.46, 2.70):
            nut(g, (1.535, 1.378, z), (0.75, 0.66, 0), 0.030, h=0.016)
    # üst kutu (z −0,90…−1,80)
    side_box(g, -1.800, -0.900, 1.640, 1.640, 1.478, xt=1.612, xi=1.412, clips=(-1.135, -1.640), xb=1.632)
    poly(g, [[(1.412, 1.640, -1.80), (1.412, 1.640, -0.90), (1.412, 1.478, -0.90), (1.412, 1.478, -1.80)]], (-1, 0, 0))
    poly(g, [[(1.412, 1.478, -1.80), (1.632, 1.478, -1.80), (1.632, 1.478, -0.90), (1.412, 1.478, -0.90)]], (0, -1, 0), lvl=1)
    loft(Drop(g, tuple(g.wdir((-1, 0, 0)))), [[(1.36, 1.690, z), (1.392, 1.690, z), (1.630, 1.285, z), (1.630, 1.235, z), (1.36, 1.235, z)] for z in (-1.868, -1.836)])


def louvres(g):
    """Arkada yan hava ızgarası (sol yanda kurulur): eğik koyu kuyu, sekiz yatay kanat, üstte yuvarlak şerit."""
    z0, z1 = -3.062, -1.868
    a, b = Vector((1.373, 1.680, 0)), Vector((1.636, 1.250, 0))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0))
    n = n if n.x > 0 else -n
    L = (b - a).length
    quad(g, [a - n * 0.050 + Vector((0, 0, z0)), b - n * 0.050 + Vector((0, 0, z0)), b - n * 0.050 + Vector((0, 0, z1)), a - n * 0.050 + Vector((0, 0, z1))], tuple(n), IN_C, BLACK)
    for k in range(8):
        t = (k + 0.62) / 8.35
        c = a + d * L * t
        prof = [Vector((0.006, -0.012)), Vector((0.006, 0.006)), Vector((-0.046, 0.030)), Vector((-0.050, 0.024)), Vector((-0.002, -0.014))]
        pts = [c + n * p.x - d * p.y for p in prof]
        surf(g, [[tuple(p + Vector((0, 0, z0 + 0.004))) for p in pts + [pts[0]]], [tuple(p + Vector((0, 0, z1 - 0.004))) for p in pts + [pts[0]]]], out=(tuple(c - n * 0.02 + Vector((0, 0, (z0 + z1) / 2))), None))
    strip(g, [(1.384, 1.684, z0 - 0.02), (1.384, 1.684, z1)], [(1.330, 1.654, z0 - 0.02), (1.330, 1.654, z1)], (0.49, -0.87, 0), IN_C, BLACK)      # üst şeridin altı
    for z, e in ((z0, -1), (z1, 1)):          # uç saclar
        P = [a + n * 0.006, b + n * 0.006, b - n * 0.055, a - n * 0.055]
        poly(g, [[tuple(p + Vector((0, 0, z))) for p in P]], (0, 0, -e))
    # üst kenar: yuvarlak şerit
    pr = [(1.205, 1.683), (1.222, 1.708), (1.262, 1.722), (1.318, 1.722), (1.362, 1.708), (1.384, 1.684)]
    surf(g, [[(x, y, -1.836) for x, y in pr], [(x, y, -3.082) for x, y in pr]], out=((1.30, 1.60, -2.4), None))
    for z, e in ((-1.836, 1), (-3.082, -1)):
        poly(g, [[(x, y, z) for x, y in pr]], (0, 0, e))
    # alt şerit: ızgaranın altı
    quad(g, [(1.636, 1.250, z0), (1.636, 1.250, z1), (1.600, 1.262, z1), (1.600, 1.262, z0)], (0.3, 1, 0))


def fan_grille(g, at, up):
    """Motor kapağının ızgarası: köşelerde açık sac, ortada pervane kuyusu ve iç içe halka kanatlar; üstünde sık koyu tel örgü."""
    zc, R = WELL
    zf, zb, xe = -1.954, -2.925, 0.612
    a0 = math.asin((zf - zc) / R)              # kuyunun ön yanı çerçevenin altında kalır
    arc = [(R * math.cos(t), zc + R * math.sin(t)) for t in [a0 - (math.pi + 2 * a0) * k / 44 for k in range(45)]]
    poly(g, [[at(x, z, -0.016) for x, z in [(xe, zb), (xe, zf)] + arc + [(-xe, zf), (-xe, zb)]]], up, MESH_C)
    poly(g, [[at(x, z, -0.062) for x, z in arc]], up, WELL_C)
    strip(g, [at(x, z, -0.016) for x, z in arc], [at(x, z, -0.062) for x, z in arc], lambda p: (-p.x, 0, zc - p.z), WELL_C)
    with g.lvl(2):
        r = 0.1560
        while r < R - 0.006:
            c = (zf + 0.004 - zc) / r
            b0 = math.asin(c) if c < 1 else math.pi / 2
            n = max(18, int(r * 88))
            T = [b0 - (math.pi + 2 * b0) * k / n for k in range(n + 1)]
            strip(g, [at(r * math.cos(t), zc + r * math.sin(t), -0.020) for t in T], [at((r + 0.0125) * math.cos(t), zc + (r + 0.0125) * math.sin(t), -0.020) for t in T], up, VANE_C)
            r += 0.0333
        h, p = 0.0030, 0.0292
        for k in range(-20, 21):
            x = k * p
            quad(g, [at(x - h, -1.962, -0.0055), at(x + h, -1.962, -0.0055), at(x + h, -2.914, -0.0055), at(x - h, -2.914, -0.0055)], up, WIRE_C, BLACK)
        for k in range(32):
            z = -1.985 - k * p
            quad(g, [at(-0.593, z - h, -0.0040), at(0.593, z - h, -0.0040), at(0.593, z + h, -0.0040), at(-0.593, z + h, -0.0040)], up, WIRE_C, BLACK)


def engine_deck(g):
    y0 = lambda z: yd(z)
    up = (0, 1, 0)
    at = lambda x, z, h: (x, y0(z) + h, z)
    # motor kapağı: köşeleri kesik sac, ortasında ızgara
    cov = [(-1.135, -1.662), (1.135, -1.662), (1.160, -2.925), (0.650, -3.070), (-0.650, -3.070), (-1.160, -2.925)]
    gr = GRILLE
    slab(g, cov, 0.010, at, up, holes=[gr])
    fan_grille(g, at, up)
    slab(g, [(-0.625, -1.930), (0.625, -1.930), (0.625, -2.945), (-0.625, -2.945)], 0.017, at, up, holes=[[(-0.585, -1.970), (0.585, -1.970), (0.585, -2.905), (-0.585, -2.905)]])
    with g.lvl(1):                            # ızgaranın alt köşelerindeki göz kutuları
        for s in (1, -1):
            boxr(Drop(g, (0, -1, 0)), s * 0.500, s * 0.585, 1.672, 1.702, -2.905, -2.745)
            quad(g, [(s * 0.520, 1.7026, -2.885), (s * 0.568, 1.7026, -2.885), (s * 0.568, 1.7026, -2.765), (s * 0.520, 1.7026, -2.765)], up, 0x2E2018)
    # anahtar deliği biçimli kapak
    k = [(0.114 * math.cos(t), -2.372 + 0.114 * math.sin(t)) for t in [math.radians(a) for a in range(-58, 239, 18)]]
    k += [(-0.082, -2.598), (-0.066, -2.616), (0.066, -2.616), (0.082, -2.598)]
    slab(g, k, 0.036, at, up, rim=0)
    with g.lvl(1):
        slab(g, circle(0, -2.372, 0.090, 20), 0.044, at, up)
    slab(g, [(-0.012, -1.976), (0.272, -1.976), (0.272, -2.170), (-0.012, -2.170)], 0.040, at, up, rim=0)
    with g.lvl(2):
        nut_line(g, (0.02, 1.721, -2.00), (0.24, 1.721, -2.00), 3, up, 0.016)
        nut_line(g, (0.02, 1.721, -2.146), (0.24, 1.721, -2.146), 3, up, 0.016)
    # arkadaki iki kapak, menteşeler (arka kenarda), tutamaklar
    for s in (1, -1):
        q = [(s * 0.028, -3.090), (s * 0.955, -3.090), (s * 0.985, -3.516), (s * 0.028, -3.516)]
        slab(g, q, 0.012, at, up)
        with g.lvl(1):
            staple(g, at(s * 0.47, -3.135, 0.012), (1, 0, 0), up, 0.12, 0.026, r=0.006)
            for x in (0.212, 0.760):          # menteşe: levhanın kertiğinde açık renkli kütük ve pim
                quad(g, [at(s * (x - 0.080), -3.522, 0.0125), at(s * (x + 0.080), -3.522, 0.0125), at(s * (x + 0.080), -3.590, 0.0125), at(s * (x - 0.080), -3.590, 0.0125)], up, 0x2A241A)
                box(Drop(g, (0, -1, 0)), at(s * x, -3.557, 0.022), (0.068, 0.022, 0.050))
                cyl(g, at(s * x, -3.560, 0.022), 0.010, 0.152, 'x', n=8)
        with g.lvl(2):
            for x, z in ((0.20, -3.165), (0.80, -3.165)):
                rv(g, at(s * x, z, 0.012), up, 0.016)
            for x in (0.196, 0.228, 0.744, 0.776):
                rv(g, at(s * x, -3.552, 0.033), up, 0.008)
            for x, z in (((0.540, -3.577), (0.508, -3.510), (0.482, -3.577)) if s > 0 else ((0.457, -3.577), (0.431, -3.510), (0.400, -3.577))):
                cylp(g, at(s * x, z, 0.0), at(s * x, z, 0.038), 0.0055, n=6)
    # kapağın kilit cıvataları, kulaklar, yuvarlak tapalar
    with g.lvl(2):
        for (x, z) in ((0.99, -2.05), (0.99, -2.44), (1.03, -2.87), (-0.99, -2.05), (-1.00, -2.84), (0.56, -2.99), (0.22, -2.99), (-0.25, -2.99), (-0.62, -2.99), (-0.96, -2.99)):
            slab(g, circle(x, z, 0.026, 10), 0.014, at, up, rim=2)
            rv(g, at(x, z, 0.014), up, 0.011)
    with g.lvl(1):
        for s in (1, -1):
            lug(g, (s * 0.145, 1.745, -2.985), (1, 0, 0), (0, -1, 0), 0.024, 0.011, 0.022, 0.050)
    slab(g, circle(-0.637, -1.750, 0.088, 22), 0.014, at, up)
    slab(g, [(0.478 + (0.145 if c > 0 else -0.145) + 0.071 * c, -1.789 + 0.071 * s_) for c, s_ in [(math.cos(t), math.sin(t)) for t in [2 * math.pi * (j + 0.5) / 20 for j in range(20)]]], 0.014, at, up)
    slab(g, circle(0.800, -2.900, 0.090, 22), 0.014, at, up)
    with g.lvl(2):
        quad(g, [at(-0.80, -1.690, 0.0115), at(-0.68, -1.690, 0.0115), at(-0.68, -1.715, 0.0115), at(-0.80, -1.715, 0.0115)], up, 0x6E6A5C)
    # taretin arkasındaki iki dolum kapağı, yuvarlak mapalar
    for s in (1, -1):
        M = deckM(s * 0.851, -1.410)
        dn = tuple(-(M.to_3x3() @ Vector((0, 1, 0))))
        with g.at(M):
            lathe(Drop(g, dn), (0, 0, 0), 'y', [(0.118, 0.0), (0.116, 0.014), (0.100, 0.022), (0.0, 0.024)], n=24)
            with g.lvl(1):
                staple(g, (0, 0.022, 0.0), (1, 0, 0), up, 0.10, 0.022, r=0.006)
                boxr(Drop(g, dn), -0.030, 0.030, 0.0, 0.034, 0.096, 0.150)
                cyl(g, (0, 0.028, 0.142), 0.012, 0.085, 'x', n=10)
                for o in (-0.13, 0.13):
                    boxr(Drop(g, dn), o - 0.024, o + 0.024, 0.0, 0.020, -0.018, 0.012)
            with g.lvl(2):
                nut(g, (0.13, 0.020, -0.003), (0, 1, 0), 0.018)
                nut(g, (-0.13, 0.020, -0.003), (0, 1, 0), 0.018)
                rv(g, (-0.02 * s, 0.0, 0.235), (0, 1, 0), 0.020)
                rv(g, (0.16 * s, 0.0, -0.09), (0, 1, 0), 0.022)
    # delikli basamaklar: taretin arkasının iki yanında, eğik yanlı kutu
    for s in sides(g):
        zf, zb = -0.090, -0.775
        top = [(0.745, 1.606, zf), (1.372, 1.606, zf), (1.372, 1.606, zb), (0.745, 1.606, zb)]
        poly(g, [top], up)
        with g.lvl(2):                        # şaşırtmalı yuvarlak delikler (20 mm, 25 mm ara)
            for k in range(26):
                z = -0.7450 + 0.0252 * k
                x = 0.7730 + (0.0252 if k % 2 else 0.0)
                while x < 1.3480:
                    poly(g, [[(x + 0.0100 * math.cos(t), 1.6080, z + 0.0100 * math.sin(t)) for t in [math.pi * j / 3 for j in range(6)]]], up, HOLE_C, BLACK)
                    x += 0.0504
        quad(g, [(1.372, 1.606, zf), (1.372, 1.606, zb), (1.440, 1.530, zb), (1.440, 1.530, zf)], (1, 0.5, 0))
        quad(g, [(1.372, 1.606, zb), (0.745, 1.606, zb), (0.745, 1.548, zb), (1.440, 1.530, zb)], (0, 0, -1), IN_C)
        quad(g, [(1.372, 1.606, zf), (0.745, 1.606, zf), (0.745, 1.555, zf), (1.440, 1.530, zf)], (0, 0, 1))
        quad(g, [(1.440, 1.530, zf), (1.440, 1.530, zb), (1.440, 1.515, zb), (1.440, 1.515, zf)], (1, 0, 0), lvl=1)
        with g.lvl(1):
            cyl(g, (1.445, 1.562, -0.515), 0.040, 0.014, 'x', n=16)
            shackle(g, (1.456, 1.566, -0.538), (1.456, 1.566, -0.492), (1.462, 1.512, -0.515), 0.007, col=g.paint, cls=PAINT)
            staple(g, (1.150, 1.580, zb), (1, 0, 0), (0, 0, -1), 0.11, 0.030, r=0.006)
    # kulenin yol kilidinin güvertedeki iki altıgen takozu
    with g.lvl(1):
        for s in (1, -1):
            slab(g, circle(s * 0.530, -1.560, 0.068, 6), 0.020, at, up)
            slab(g, circle(s * 0.530, -1.560, 0.050, 6), 0.027, at, up)
    # kablo kelepçeleri ve halatlar
    with g.lvl(1):                            # 2-3 cm'lik halat uzak görünüşte bir noktanın altında
        tow_cables(g)


CAB = [(1.025, -3.341), (1.090, -3.000), (1.097, -2.690), (1.038, -2.297), (0.813, -2.028), (0.549, -1.872), (0.110, -1.812), (-0.192, -1.842), (-0.465, -1.990), (-0.640, -2.160)]
CAB2 = [(1.025, -3.341), (0.992, -3.105), (0.888, -2.848), (0.786, -2.607), (0.690, -2.369), (0.565, -2.166), (0.433, -2.026), (0.297, -1.935), (0.113, -1.874), (-0.095, -1.851), (-0.303, -1.883), (-0.485, -1.931), (-0.619, -2.014), (-0.726, -2.115)]      # aynalı


KANCA = (0.970, 0.720)                        # arka çeki kancası (rlM noktası)


def tow_cables(g):
    """İki çekme halatı: her biri arka köşeden başlar, ön yayda yan yana dolanır, karşı yanda gözüyle güvertede biter; arka
    ucu kenardan sarkıp alt çeki kancasına bağlanır. Sağ arkadan gelen halat ötekinin içinden geçer."""
    h = 1.7075
    for s in sides(g):
        pts = [(x, h, z) for x, z in (CAB if s > 0 else CAB2)]
        tail = [(-0.789, h + 0.004, -2.314), (-0.855, h + 0.008, -2.450)] if s > 0 else [(-0.800, h + 0.004, -2.184), (-0.868, h + 0.008, -2.274)]
        P0, PC = Vector((1.017, 0.833, -3.483)), Vector((1.018, 0.723, -3.305))      # bileziğin üst ve alt ucu
        hang = [tuple(P0), (1.014, 0.893, -3.580), (1.016, 1.000, -3.690), (1.022, 1.100, -3.730), (1.034, 1.190, -3.737), (1.046, 1.300, -3.716), (1.054, 1.410, -3.680), (1.056, 1.525, -3.638),
                (1.054, 1.615, -3.620), (1.046, 1.688, -3.610), (1.034, 1.7255, -3.570), (1.028, 1.722, -3.520), (1.026, h, -3.440)]
        path = smooth(hang + pts + tail, 4)
        tube(g, path, 0.0155, ROPE_C, ROPE, n=7, pat=P_THREAD, caps=False)
        # güvertedeki göz ve boyunluk
        e = Vector((-0.895, h + 0.006, -2.640) if s > 0 else (-0.985, h + 0.006, -2.438))
        u = (e - Vector(tail[-1])).normalized()
        q = Vector(tail[-1])
        cylp(g, q - u * 0.10, q + u * 0.045, 0.024, None, PAINT, n=12)
        cylp(g, q + u * 0.045, q + u * 0.085, 0.024, None, PAINT, n=12, r2=0.019)
        cen = e - u * 0.030
        side = u.cross(Vector((0, 1, 0)))
        ring = [cen + u * (0.072 * math.cos(t)) + side * (0.046 * math.sin(t)) for t in [2 * math.pi * k / 16 for k in range(17)]]
        sweep(g, ring, [(-0.013, -0.016), (0.013, -0.016), (0.013, 0.016), (-0.013, 0.016)], caps=False)
        # alttaki göz
        u = (PC - P0).normalized()
        cylp(g, P0 - u * 0.010, PC, 0.0245, None, PAINT, n=12)
        cen = PC + u * 0.056
        side = Vector((1, 0, 0))
        ring = [cen + u * (0.062 * math.cos(t)) + side * (0.050 * math.sin(t)) for t in [2 * math.pi * k / 14 for k in range(15)]]
        sweep(g, ring, [(-0.012, -0.014), (0.012, -0.014), (0.012, 0.014), (-0.012, 0.014)], caps=False, up=tuple(u.cross(side)))
        with g.lvl(1):                        # kelepçeler
            for (x, z) in ((1.025, -3.345), (-0.800, -2.330) if s > 0 else (-0.736, -2.122)):
                boxr(g, x - 0.035, x + 0.035, 1.690, h + 0.022, z - 0.014, z + 0.014, bev=0.005)
                if x > 0:
                    cylp(g, (x - 0.070, 1.700, z), (x + 0.070, 1.700, z), 0.008, n=6)


# ================================================================ ön
def mudguard(g):
    """Ön çamurluk (sol): sac üst levha, perçinli menteşe şeridi, kalın lastik ön ve yan, dış kenarda kıvrık boru."""
    up = (0, 1, 0)
    xi_ = 1.014                               # iç kenar: teknenin yanına dayanır
    T = [(xi_, 1.292, 3.010), (1.514, 1.292, 3.010), (1.514, 1.266, 3.350), (xi_, 1.266, 3.350)]
    poly(g, [T], (0, 1, 0.08))
    poly(g, [[(x, y - 0.006, z) for x, y, z in T]], (0, -1, -0.08), lvl=1)
    q0, q1 = [(xi_, 1.266, 3.350), (1.508, 1.266, 3.350)], [(xi_, 1.222, 3.462), (1.508, 1.222, 3.462)]
    poly(g, [[(x, y + 0.006, z) for x, y, z in (q0[0], q0[1], q1[1], q1[0])]], (0, 0.93, 0.36))
    with g.lvl(1):
        quad(g, [(xi_, 1.228, 3.462), (1.508, 1.228, 3.462), (1.508, 1.214, 3.466), (xi_, 1.214, 3.466)], (0, 0.3, 1))
        cylp(g, (xi_ + 0.002, 1.272, 3.358), (1.512, 1.272, 3.358), 0.0125, n=8)
        loft(Drop(g, tuple(g.wdir((0, -1, 0)))), [[(xi_ - 0.006, 1.165, z), (xi_ + 0.030, 1.165, z), (xi_ + 0.030, t_, z), (xi_ - 0.006, t_, z)] for z, t_ in ((3.300, 1.286), (3.474, 1.234))])      # iç uçtaki dayama
    with g.lvl(2):
        for x in (1.460, 1.384, 1.346, 1.269, 1.234, 1.196, 1.158, 1.082, 1.044):
            rv(g, (x, 1.2385, 3.436), (0, 0.93, 0.36), 0.0065)
        rv_line(g, (1.198, 1.2495, 3.408), (1.424, 1.2495, 3.408), 3, (0, 0.93, 0.36), 0.0075)
        for z in (3.088, 3.280):
            rv_line(g, (1.252, 1.292 - (z - 3.010) * 0.0765, z), (1.485, 1.292 - (z - 3.010) * 0.0765, z), 3, up, 0.0080)
    for y_, z_ in ((1.292 - 0.287 * 0.0765, 3.297), (1.2555, 3.392)):
        seam([tuple(g.world((x, y_, z_))) for x in (xi_ + 0.004, 1.506)], 0.0035)
    # sac levhanın dış kenarından lastiğe inen yan oluk
    poly(g, [[(1.514, 1.292, 3.010), (1.660, 1.172, 3.070), (1.660, 1.160, 3.420), (1.514, 1.266, 3.350)]], (0.7, 0.7, 0), 0x3A3123)
    # lastik: ön yüz (üstten aşağı bükülür), yan yüz, iç yüz
    rows = []
    for (y, z, xi, xo) in ((1.220, 3.464, 1.016, 1.560), (1.170, 3.535, 1.012, 1.640), (1.070, 3.655, 1.006, 1.662), (0.985, 3.738, 1.001, 1.664), (0.955, 3.745, 1.001, 1.664)):
        rows.append([(xi, y - 0.006, z - 0.012), (xi + 0.018, y, z), (lerp(xi, xo, 0.5), y + 0.002, z + 0.003), (xo - 0.026, y, z), (xo, y - 0.008, z - 0.018)])
    surf(g, rows, RUB_C, RUBBER, out=((1.33, 0.7, 3.1), None))
    surf(g, [[(x, y - 0.010, z - 0.022) for x, y, z in r] for r in rows], RUB_C, RUBBER, out=((1.33, 2.6, 5.0), None), lvl=1)
    e0, e1 = rows[-1], [(x, y - 0.010, z - 0.022) for x, y, z in rows[-1]]
    strip(g, e0, e1, (0, -1, 0), RUB_C, RUBBER, lvl=1)
    strip(g, rows[0], [(x, y - 0.010, z - 0.022) for x, y, z in rows[0]], (0, 1, -0.2), RUB_C, RUBBER, lvl=1)
    strip(g, [r[-1] for r in rows], [(r[-1][0], r[-1][1] - 0.010, r[-1][2] - 0.022) for r in rows], (1, 0.7, 0.1), RUB_C, RUBBER, lvl=1)
    SP_ = [(3.070, 1.172), (3.440, 1.158), (3.517, 1.162), (3.637, 1.062), (3.720, 0.977), (3.727, 0.947), (3.225, 0.736), (3.063, 0.757)]
    side_ = [(1.664, y, z) for z, y in SP_]
    poly(g, [side_], (1, 0, 0), RUB_C, RUBBER)
    poly(g, [[(1.650, y, z) for z, y in SP_]], (-1, 0, 0), RUB_C, RUBBER, lvl=1)
    strip(g, [(1.664, y, z) for z, y in SP_[5:] + SP_[:1]], [(1.650, y, z) for z, y in SP_[5:] + SP_[:1]], (0, -1, -0.2), RUB_C, RUBBER, lvl=1)
    strip(g, [(1.664, y, z) for z, y in SP_[:6]], [(1.650, y, z) for z, y in SP_[:6]], (0, 1, 0.2), RUB_C, RUBBER, lvl=1)
    strip(g, [r[-1] for r in rows[1:4]], [(1.664, 1.162, 3.517), (1.664, 1.062, 3.637), (1.664, 0.977, 3.720)], (0.2, 0.7, 0.6), RUB_C, RUBBER, lvl=1)
    IC_ = [(1.001, 1.172, 3.517), (1.001, 1.062, 3.637), (1.001, 0.977, 3.720), (1.001, 0.947, 3.727), (1.001, 0.900, 3.600), (1.001, 1.060, 3.376), (1.001, 1.200, 3.300), (1.050, 1.214, 3.452)]
    poly(g, [IC_], (-1, 0, 0), RUB_C, RUBBER)
    strip(g, [r[0] for r in rows[1:]], IC_[:4], (-0.5, 0.5, 0.6), RUB_C, RUBBER, lvl=1)
    poly(g, [[(x + 0.006, y, z) for x, y, z in IC_]], (1, 0, 0), RUB_C, RUBBER, lvl=1)
    # kıvrık boru kenar
    tube(g, smooth([(1.640, 1.182, 3.050), (1.644, 1.186, 3.250), (1.640, 1.186, 3.400), (1.612, 1.196, 3.470), (1.560, 1.212, 3.484), (1.508, 1.222, 3.478)], 3), 0.0175, None, PAINT, n=8, lvl=1)
    with g.lvl(1):
        tube(g, smooth([(1.656, 1.164, 3.400), (1.652, 1.168, 3.466), (1.624, 1.175, 3.514), (1.586, 1.181, 3.532), (1.546, 1.185, 3.532)], 2), 0.0080, None, PAINT, n=6)      # borunun altındaki ince dudak
        boxr(g, 1.655, 1.668, 1.095, 1.168, 3.085, 3.300)          # lastiği tutan bağlama sacı
    with g.lvl(2):
        rv_line(g, (1.668, 1.118, 3.11), (1.668, 1.118, 3.28), 4, (1, 0, 0), 0.007)
        for k in range(2):
            rv(g, (1.668, 1.150, 3.12 + 0.14 * k), (1, 0, 0), 0.007)


def tow_fork(g):
    """Öndeki çekme çatalı (sol): taban sacı, dikey kulak, kalın iki kollu çatal, pimi, öne uzanan sap ve aşağı sarkan gaga."""
    xc, yp, zp = 0.613, 1.046, 3.598
    zg = lambda y: 2.810 + (1.445 - y) * 0.778 / 0.530
    with g.at(glM(xc, 1.015)):
        boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), -0.048, 0.048, -0.100, 0.094, 0.0, 0.012)
    with g.at(Tr(xc, 0, 0)):
        arc = lambda r, a0, a1, n: [(zp + r * math.cos(t), yp + r * math.sin(t)) for t in [math.radians(lerp(a0, a1, k / n)) for k in range(n + 1)]]
        prism(g, [(zg(0.965), 0.965), (zg(1.064), 1.064)] + arc(0.041, 112, -95, 8), -0.018, 0.018, 'zy')                 # kulak
        arm = arc(0.048, 78, 282, 8) + [(3.680, 1.001), (3.722, 1.003), (3.722, 1.041), (3.680, 1.050)]
        for s in (1, -1):
            prism(g, arm, s * 0.0235, s * 0.0550, 'zy', bev=0.006)
        hexa(g, [(-0.0550, 1.001, 3.676), (0.0550, 1.001, 3.676), (0.0250, 1.003, 3.728), (-0.0250, 1.003, 3.728), (-0.0550, 1.047, 3.676), (0.0550, 1.047, 3.676), (0.0250, 1.040, 3.728), (-0.0250, 1.040, 3.728)])
        loft(g, [[(-0.019, 1.003, z), (0.019, 1.003, z), (0.019, 1.040, z), (-0.019, 1.040, z)] for z in (3.724, 3.772)])
        # gaga: çapraz milden aşağı
        loft(g, [[(-a, y, z0), (a, y, z0), (a * 0.9, y, z1 - 0.012), (a * 0.35, y, z1), (-a * 0.35, y, z1), (-a * 0.9, y, z1 - 0.012)] for y, a, z0, z1 in
                 ((1.036, 0.022, 3.736, 3.780), (1.004, 0.028, 3.730, 3.788), (0.950, 0.026, 3.724, 3.776), (0.908, 0.022, 3.722, 3.756), (0.897, 0.016, 3.724, 3.748))])
        cyl(g, (0, 1.022, 3.758), 0.0125, 0.088, 'x', 0x4B3124, PAINT, n=10)
        cyl(g, (0.004, yp, zp), 0.0175, 0.150, 'x', n=12)
        with g.lvl(1):
            cyl(g, (0.082, yp, zp), 0.0265, 0.022, 'x', n=12)
            cyl(g, (-0.064, yp, zp), 0.0290, 0.012, 'x', n=12)
            tube(g, smooth([(-0.070, yp, zp), (-0.090, yp - 0.001, zp), (-0.104, yp - 0.014, zp), (-0.107, yp - 0.050, zp), (-0.107, yp - 0.108, zp - 0.002)], 2), 0.0110, None, PAINT, n=8)


def headlight(g, s, sag=False):
    """Far: gövde çanağı, çember, mercek, arkada kovan; ayak sacı. s: +1 sol, −1 sağ."""
    c = Vector((s * 0.808, 1.186, 3.452))
    with g.at(Tr(*c)):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0, -0.138), (0.040, -0.136), (0.060, -0.118), (0.080, -0.060), (0.084, -0.014), (0.091, -0.011), (0.091, 0.008), (0.083, 0.012), (0.070, 0.005)], 24)
        lathe_sec(g, (0, 0, 0), 'z', [(0.070, 0.005), (0.060, 0.010), (0.035, 0.016), (0.0, 0.018)], 24, col=LENS_C, cls=GLASS)
        with g.lvl(1):
            sp = [math.radians(18 + 12 * k) for k in range(13)]
            ust = [(0.094 * math.cos(t), 0.094 * math.sin(t)) for t in sp]
            strip(g, [(x, y, -0.012) for x, y in ust], [(x * 1.02, y * 1.02, 0.014 + 0.026 * math.sin(t)) for (x, y), t in zip(ust, sp)], lambda p: (p.x, p.y, 0))
            strip(g, [(x * 0.965, y * 0.965, 0.004) for x, y in ust], [(x * 0.985, y * 0.985, 0.014 + 0.026 * math.sin(t)) for (x, y), t in zip(ust, sp)], lambda p: (-p.x, -p.y, 0))
            strip(g, [(x * 1.02, y * 1.02, 0.014 + 0.026 * math.sin(t)) for (x, y), t in zip(ust, sp)], [(x * 0.985, y * 0.985, 0.014 + 0.026 * math.sin(t)) for (x, y), t in zip(ust, sp)], (0, 0, 1))
            loft(g, [[(-0.040, 0.070, z), (0.040, 0.070, z), (0.030, h, z), (-0.030, h, z)] for z, h in ((-0.100, 0.082), (-0.070, 0.099), (-0.016, 0.104))])
            cyl(g, (0, 0.108, -0.016), 0.0085, 0.070, 'x', n=8)
    with g.at(glM(0.0, 1.187)):               # glasise dik duran levha: farı, sağda karartma lambalarını da taşır
        ic = 0.428 if sag else 0.716
        L_ = [(0.955, 0.0), (0.955, 0.052), (0.868, 0.116), (ic, 0.117), (ic, 0.0)]
        H_ = [circle(0.678, 0.066, 0.023, 10), circle(0.590, 0.066, 0.023, 10)] if sag else []
        plate(Drop(g, tuple(g.wdir((0, 0, -1)))), L_, H_, -0.006, 0.006, 'xz', lvl=1)
        with g.lvl(1):
            cyl(g, (s * 0.828, 0.0, 0.120), 0.0115, 0.092, 'x', n=10)
            boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), s * 0.808 - 0.030, s * 0.808 + 0.030, -0.070, 0.0, 0.030, 0.090)         # farın ayağı
            for x in (0.452, 0.634, 0.935) if sag else (0.735, 0.935):
                box(Drop(g, tuple(g.wdir((0, 0, -1)))), (x, 0.022, 0.016), (0.012, 0.040, 0.034))


def front(g):
    for s in sides(g):
        mudguard(g)
        # ayna: kol ve siyah kauçuk çerçeve
        tube(g, smooth([(1.395, 1.437, 2.925), (1.450, 1.440, 2.928), (1.478, 1.452, 2.920), (1.482, 1.520, 2.850), (1.482, 1.575, 2.790)], 3), 0.009, None, PAINT, n=7)
        M = frame_of(Vector((1, 0, 0)), Vector((0, 0.90, -0.42)).normalized(), Vector((0, 0.42, 0.90)).normalized(), (1.480, 1.592, 2.752))
        with g.at(M):
            p = rrect(-0.122, -0.066, 0.122, 0.066, 0.058, 4)
            loft(g, [[(x * k, y * k, z) for x, y in p] for k, z in ((0.70, 0.052), (0.96, 0.030), (1.0, 0.0), (1.0, -0.030), (0.93, -0.042))], BLACK_C, RUBBER, lvl=1)
            with g.lvl(1):
                quad(g, [(x * 0.84, y * 0.80, -0.0425) for x, y in p], (0, 0, -1), 0x7C868C, GLASS)
        with g.lvl(1):
            M = glM(1.335, 1.375)
            with g.at(M):                     # ayna ayağı
                dn = tuple(g.wdir((0, 0, -1)))
                boxr(Drop(g, dn), 0.030, 0.140, 0.040, 0.078, 0.0, 0.030)
                cyl(g, (0.085, 0.060, 0.034), 0.016, 0.11, 'x', n=10)
            with g.at(glM(1.270, 1.352)):     # dönüş lambası bloğu
                dn = tuple(g.wdir((0, 0, -1)))
                boxr(Drop(g, dn), -0.072, 0.072, -0.050, 0.050, 0.0, 0.012)
                loft(Drop(g, dn), [[(x, -0.040, 0.010), (x, -0.040, 0.050), (x, -0.005, 0.078), (x, 0.035, 0.066), (x, 0.040, 0.010)] for x in (-0.062, 0.062)])
                cyl(g, (0.0, 0.010, 0.095), 0.030, 0.050, 'z', n=12, r2=0.024)
        tow_fork(g)
        headlight(g, 1, sag=s < 0)
    # sağ farın levhasındaki iki karartma lambası (delik içinde) ve yuvarlak lamba
    with g.at(glM(0.0, 1.187)):
        for x in (-0.678, -0.590):
            with g.at(Tr(x, -0.006, 0.066) @ Rx(math.pi / 2)):
                lathe_sec(g, (0, 0, 0), 'z', [(0.031, 0.0), (0.031, 0.008), (0.024, 0.010), (0.022, -0.016)], 12)
                lathe_sec(g, (0, 0, 0), 'z', [(0.0225, -0.012), (0.0, -0.010)], 12, col=0x3A3A36, cls=GLASS)
                lathe_sec(g, (0, 0, 0), 'z', [(0.0, -0.022), (0.026, -0.022), (0.029, -0.010)], 12, lvl=1)
        with g.at(Tr(-0.508, -0.006, 0.066) @ Rx(math.pi / 2)):
            lathe_sec(g, (0, 0, 0), 'z', [(0.052, 0.0), (0.052, 0.026), (0.046, 0.034), (0.020, 0.040), (0.0, 0.041)], 18)
            with g.lvl(2):
                nut_ring(g, (0, 0, 0.034), (0, 0, 1), 0.036, 4, 0.011)
    # korna
    with g.at(Tr(-0.905, 1.049, 3.470)):
        lathe_sec(g, (0, 0, 0), 'z', [(0.0, -0.080), (0.040, -0.078), (0.046, -0.010), (0.064, 0.0), (0.066, 0.022), (0.058, 0.030), (0.050, 0.022), (0.036, 0.024), (0.034, 0.034), (0.014, 0.038), (0.0, 0.038)], 22)
        with g.lvl(1):
            box(g, (0.02, 0.060, -0.040), (0.026, 0.050, 0.030))
    # glasisteki iki yedek bakla: çelik gövde, kalın çift lastik pabuç, iki yanda pim uçları; dış köşelerde kelepçeler, ortada kilit
    for yc, e in ((1.2085, 1), (1.0945, -1)):
        with g.at(glM(0.0, yc)):
            dn = tuple(g.wdir((0, 0, -1)))
            for s in (1, -1):
                boxr(Drop(g, dn), s * 0.020, s * 0.230, -0.078, 0.078, 0.014, 0.056, 0x45423A, PAINT, bev=0.006)
                with g.at(Tr(s * 0.1245, 0, 0.056) @ Rx(math.pi / 2)):
                    H._pad(_Col(g, RUB_C), 0.102, 0.0595, -0.0001, 0.034, 0.006)
                with g.lvl(1):
                    for o in (0.072, -0.072):
                        cyl(g, (s * 0.252, o, 0.036), 0.0150, 0.050, 'x', CONN_C, PAINT, n=10)
                    # köşe kelepçesi
                    hexa(Drop(g, dn), [(s * 0.254 - 0.021, e * 0.060, 0.0), (s * 0.254 + 0.021, e * 0.060, 0.0), (s * 0.254 + 0.021, e * 0.140, 0.0), (s * 0.254 - 0.021, e * 0.140, 0.0),
                                       (s * 0.254 - 0.021, e * 0.060, 0.058), (s * 0.254 + 0.021, e * 0.060, 0.058), (s * 0.254 + 0.021, e * 0.126, 0.030), (s * 0.254 - 0.021, e * 0.126, 0.030)], 0x6B675C)
                    with g.lvl(2):
                        nut(g, (s * 0.254, e * 0.102, 0.041), (0, e * 0.38, 0.92), 0.020, h=0.012)
            boxr(Drop(g, dn), -0.020, 0.020, e * 0.034, e * 0.098, 0.0, 0.074, 0x5A4A37, PAINT, bev=0.004)
            with g.lvl(1):
                boxr(Drop(g, dn), -0.017, 0.017, -e * 0.090, -e * 0.056, 0.014, 0.050, CONN_C, PAINT)
                nut(g, (0, e * 0.066, 0.074), (0, 0, 1), 0.019, lvl=2)
    # sol üstte cıvatalı yuvarlak kubbe kapak
    with g.at(glM(0.818, 1.326)):             # dokuz köşeli döküm kubbe; kenarında gömme cıvata yuvaları
        ky = 1.0 / 0.5631
        O_ = [(-0.212, 0.099 * ky), (-0.238, 0.020 * ky), (-0.222, -0.050 * ky), (-0.150, -0.102 * ky), (-0.085, -0.122 * ky), (0.110, -0.122 * ky), (0.188, -0.096 * ky), (0.226, -0.034 * ky), (0.238, 0.014 * ky), (0.212, 0.099 * ky)]
        pts = H.rounded(O_ + O_[:1], 0.05)[:-1]
        ic = lambda k: [(x * k, lerp(0.176, y, k) if y > 0.17 else y * k) for x, y in pts]
        rows = [[(x, y, h) for x, y in ic(k)] for k, h in ((1.02, 0.0), (0.985, 0.026), (0.90, 0.052), (0.70, 0.069), (0.40, 0.077), (0.001, 0.080))]
        surf(g, rows, closed_u=True, out=((0, 0, -0.6), None))
        with g.lvl(1):
            for x, y in ((-0.181, 0.144), (-0.208, 0.006), (-0.098, -0.168), (0.112, -0.170), (0.214, 0.020), (0.181, 0.144)):
                q = Vector((x, y * 0.9, 0)).normalized()
                n_ = Vector((q.x * 0.62, q.y * 0.62, 0.78)).normalized()
                M_ = basis((x, y, 0.046), tuple(n_), (q.x, q.y, 0.001))
                with g.at(M_):
                    poly(g, [[(0.027 * math.cos(t), 0.032 * math.sin(t) - 0.004, 0.0035) for t in [2 * math.pi * k / 10 for k in range(10)]]], (0, 0, 1), 0x2A241A)
                    nut(g, (0, 0.002, 0.003), (0, 0, 1), 0.024, h=0.013)
    # ön güverte: sol yuvarlak kapak, kaldırma halkası, küçük cıvatalar
    with g.at(deckM(0.778, 2.552)):
        lathe_sec(g, (0, 0, 0), 'y', [(0.108, 0.0), (0.108, 0.010), (0.098, 0.016), (0.0, 0.020)], 24)
        with g.lvl(1):
            for o in (-0.105, 0.105):
                boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.020, 0.020, 0.0, 0.022, o - 0.018, o + 0.018)
            boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.020, -0.012, 0.016, 0.026, -0.055, 0.055)
    with g.at(deckM(KULP[0], KULP[1])), g.lvl(1):
        staple(g, (0, 0, 0), (0.70, 0, 0.71), (0, 1, 0), 0.12, 0.032, r=0.0065)
    with g.at(deckM(CIV[0], CIV[1])), g.lvl(1):
        cyl(g, (0, 0.014, 0), 0.015, 0.028, 'y', n=8)
        box(g, (0, 0.022, 0.016), (0.014, 0.010, 0.05))
    with g.lvl(2):
        for x, z in ((0.95, 2.26), (1.10, 2.02), (1.28, 2.38), (-1.25, 2.30), (-1.28, 2.05), (0.64, 2.16), (0.40, 2.68), (-1.10, 2.66)):
            with g.at(deckM(x, z)):
                rv(g, (0, 0, 0), (0, 1, 0), 0.014)
        for z in (2.20, 1.85):
            with g.at(deckM(1.30, z)):
                boxr(Drop(g, tuple(g.wdir((0, -1, 0)))), -0.018, 0.018, 0.0, 0.012, -0.03, 0.03)
    with g.lvl(1):                            # sol güvertede çatal mandal ve ek yeri boyunca uzanan boğumlu çubuk
        up_ = lambda: Drop(g, tuple(g.wdir((0, -1, 0))))
        for x in (0.692, 0.748):
            with g.at(deckM(x, 2.104)):
                boxr(up_(), -0.012, 0.012, 0.0, 0.018, -0.036, 0.040)
                lathe_sec(up_(), (0.0, 0.0, 0.048), 'y', [(0.017, 0.0), (0.016, 0.010), (0.0, 0.011)], 8)
        with g.at(deckM(0.860, 2.138)):
            boxr(up_(), -0.090, 0.090, 0.0, 0.008, -0.020, 0.020)
            for x in (-0.066, -0.022, 0.022, 0.066):
                cyl(g, (x, 0.014, 0.0), 0.011, 0.034, 'x', n=8)
        for z in (2.262, 2.416, 2.712):
            with g.at(deckM(1.080, z)):
                lathe_sec(up_(), (0, 0, 0), 'y', [(0.015, 0.0), (0.014, 0.006), (0.0, 0.007)], 8)


def driver(g):
    """Sağda sürücünün kapağı (altta düz sac) ve üstüne kalkmış siperi: öne yükselen delikli sac, yanları üçgen; önde üç periskop, arkada kolun yatağı."""
    yk = yd
    F0, F1, R0, R1 = Vector((-0.486, 1.738, 2.621)), Vector((-0.975, 1.738, 2.621)), Vector((-0.410, 1.546, 2.133)), Vector((-1.070, 1.546, 2.133))
    n = (F1 - F0).cross(R0 - F0).normalized()
    n = n if n.y > 0 else -n
    t = 0.012
    poly(g, [[F0, F1, R1, R0]], tuple(n))
    poly(g, [[F0 - n * t, F1 - n * t, R1 - n * t, R0 - n * t]], tuple(-n), 0x2A261D, lvl=0)
    strip(g, [R0, F0, F1, R1], [R0 - n * t, F0 - n * t, F1 - n * t, R1 - n * t], lambda p: p - Vector((-0.75, p.y, 2.36)))
    hx = [(0.0085 * math.cos(a), 0.0085 * math.sin(a)) for a in [2 * math.pi * k / 6 for k in range(6)]]
    DK = 0x1B1710
    for a, b, c, s in ((R0, F0, Vector((-0.377, 1.534, 2.484)), 1), (R1, F1, Vector((-1.060, 1.536, 2.508)), -1)):   # yan saclar
        d = Vector((a.x + s * 0.002, 1.538, 2.145))
        m = (b - a).cross(c - a).normalized()
        m = m if m.x * s > 0 else -m
        poly(g, [[a, b, c, d]], tuple(m))
        poly(g, [[a - m * 0.006, b - m * 0.006, c - m * 0.006, d - m * 0.006]], tuple(-m), 0x2A261D)
        strip(g, [b, c, d], [b - m * 0.006, c - m * 0.006, d - m * 0.006], lambda p: (0, -0.3, 1), lvl=1)
        u = (d - c).normalized()
        v = m.cross(u)
        v = v if v.y > 0 else -v
        with g.lvl(2):                        # ön köşedeki delikler
            for i in range(4):
                for j in range(4):
                    p = c + u * (0.040 + 0.030 * i) + v * (0.034 + 0.034 * j) + m * 0.0008
                    if (p - c).dot(v) < 0.20 - 0.50 * (p - c).dot(u) + 0.03:
                        poly(g, [[p + u * x + v * y for x, y in hx]], tuple(m), DK)
    e = (R0 + R1) / 2 - (F0 + F1) / 2
    e.normalize()
    with g.lvl(2):                            # üst sacın ön yarısındaki delik sıraları
        for j in range(4):
            z = 0.060 + 0.034 * j
            w = 0.215 + 0.090 * (z / 0.52)
            for i in range(-6, 7):
                x = (i + 0.5 * (j % 2)) * 0.036
                if abs(x) < w - 0.02:
                    p = (F0 + F1) / 2 + e * z + Vector((x, 0, 0)) + n * 0.0008
                    poly(g, [[p + Vector((a, 0, 0)) + e * b for a, b in hx]], tuple(n), DK)
    # kapak sacı ve altındaki koyu aralık
    lid = [(-1.066, 2.140), (-0.404, 2.140), (-0.380, 2.478), (-0.425, 2.530), (-1.015, 2.530), (-1.060, 2.500)]
    poly(g, [[(x, 1.5365, z) for x, z in lid]], (0, 1, 0))
    lc = lid + lid[:1]
    strip(g, [(x, 1.5365, z) for x, z in lc], [(x, 1.512, z) for x, z in lc], lambda p: p - Vector((-0.73, p.y, 2.33)))
    li = [(lerp(-0.73, x, 0.93), lerp(2.33, z, 0.93)) for x, z in lc]
    strip(g, [(x, 1.514, z) for x, z in li], [(x, yk(z) - 0.002, z) for x, z in li], lambda p: p - Vector((-0.73, p.y, 2.33)), 0x201C15)
    # periskoplar
    for x, z, ry in ((-0.677, 2.630, 0.0), (-0.898, 2.606, -0.62), (-0.456, 2.606, 0.62)):
        with g.at(Tr(x, yk(z), z) @ Ry(ry)):
            dn = (0, -1, 0)
            boxr(Drop(g, dn), -0.074, 0.074, 0.0, 0.064, -0.052, 0.045, bev=0.006)
            quad(g, [(-0.052, 0.018, 0.0458), (0.052, 0.018, 0.0458), (0.052, 0.050, 0.0458), (-0.052, 0.050, 0.0458)], (0, 0, 1), GLASS_L, GLASS)
            with g.lvl(1):
                boxr(Drop(g, dn), -0.088, 0.088, 0.0, 0.012, -0.060, 0.062)
                boxr(g, -0.082, 0.082, 0.060, 0.072, -0.052, 0.058)
                for s in (1, -1):
                    boxr(Drop(g, dn), s * 0.074, s * 0.088, 0.0, 0.050, 0.020, 0.056)
    with g.lvl(1):                            # sol periskopun yanındaki ince kol
        tube(g, smooth([(-0.365, yd(2.535) + 0.012, 2.535), (-0.345, yd(2.49) + 0.030, 2.490), (-0.305, yd(2.45) + 0.032, 2.450), (-0.262, yd(2.39) + 0.014, 2.392)], 3), 0.007, None, PAINT, n=6)
        # arkada kapağı kaldıran kolun yatağı: üstü eğik blok, cıvatalı, önünde açık renkli çubuk
        h = [(-0.945, 1.985), (-0.890, 1.942), (-0.812, 1.958), (-0.772, 2.045), (-0.766, 2.170), (-0.955, 2.170)]
        cx, cz = -0.86, 2.065
        k = lambda q, f_: [(lerp(cx, x, f_), lerp(cz, z, f_)) for x, z in q]
        surf(g, [[(x, yk(z) - 0.002, z) for x, z in h], [(x, 1.560, z) for x, z in k(h, 0.97)], [(x, 1.572, z) for x, z in k(h, 0.86)]], closed_u=True, out=((cx, 1.50, cz), None))
        poly(g, [[(x, 1.572, z) for x, z in k(h, 0.86)]], (0, 1, 0))
        cyl(g, (-0.862, 1.552, 2.184), 0.014, 0.195, 'x', 0x6B6350, PAINT, n=10)
        for x, z in ((-0.920, 2.135), (-0.800, 2.135), (-0.805, 1.995)):
            nut(g, (x, 1.572, z), (0, 1, 0), 0.016, lvl=2)


def aux_housing(g):
    """Solda taretin önündeki yardımcı motor kabini: önde pahlı döküm kapak (üç gömme cıvata yuvası), dar bir yarığın arkasında alçalan ikinci gövde."""
    b = [(0.845, 1.679), (0.845, 2.040), (0.925, 2.165), (1.059, 2.158), (1.176, 2.194), (1.295, 2.148), (1.362, 2.084), (1.369, 1.954), (1.372, 1.679)]
    t_ = [(0.872, 1.679), (0.872, 2.006), (0.935, 2.022), (1.020, 2.031), (1.170, 2.122), (1.235, 2.092), (1.315, 2.036), (1.333, 1.973), (1.336, 1.679)]
    yu = lambda z: lerp(1.621, 1.630, min(1.0, max(0.0, (z - 1.68) / 0.26)))
    mid = lambda k, y: [(lerp(x, u, k), y(lerp(z, v, k)), lerp(z, v, k)) for (x, z), (u, v) in zip(b, t_)]
    top = [(x, yu(z), z) for x, z in t_]
    in_ = lambda f_: [(lerp(1.10, x, f_), yu(z) + 0.006, lerp(1.84, z, f_) if z > 1.70 else z) for x, z in t_]
    rows = [[(x, yd(z) - 0.002, z) for x, z in b], mid(0.14, lambda z: yd(z) + 0.022), mid(0.86, lambda z: yu(z) - 0.014), top, in_(0.93)]
    surf(g, rows, out=((1.10, 1.45, 1.80), None))
    poly(g, [in_(0.93)], (0, 1, 0))
    poly(g, [[r[0] for r in rows] + [r[-1] for r in rows[::-1]]], (0, 0, -1))
    # yarık ve arkadaki gövde
    boxr(Drop(g, (0, -1, 0), (0, 0, 1), (0, 0, -1)), 0.900, 1.318, yd(1.65) - 0.002, 1.606, 1.612, 1.682, 0x2A241A)
    q = [(0.880, 1.446), (0.880, 1.615), (1.372, 1.615), (1.372, 1.446)]
    yr = lambda z: lerp(1.592, 1.617, (z - 1.446) / 0.169)
    surf(g, [[(x, yd(z) - 0.002, z) for x, z in q], [(x, yr(z) - 0.012, z) for x, z in q], [(lerp(1.126, x, 0.96), yr(z), lerp(1.53, z, 0.93)) for x, z in q]], closed_u=True, out=((1.126, 1.50, 1.53), None))
    poly(g, [[(lerp(1.126, x, 0.96), yr(z), lerp(1.53, z, 0.93)) for x, z in q]], (0, 1, 0))
    with g.lvl(1):                            # yamaçta üç gömme cıvata yuvası: at nalı ağız, dipte cıvata; üstte arkada bir cıvata
        for (bx, bz), (tx, tz), nr in (((0.980, 2.163), (0.968, 2.026), (-0.05, 0.66, 0.75)), ((1.190, 2.186), (1.190, 2.112), (0.10, 0.50, 0.86)), ((1.345, 2.100), (1.290, 2.052), (0.72, 0.50, 0.50))):
            n_ = Vector(nr).normalized()
            up_ = (Vector((0, 1, 0)) - n_ * n_.y).normalized()
            m_ = Vector((lerp(bx, tx, 0.55), lerp(yd(bz), 1.628, 0.55), lerp(bz, tz, 0.55)))
            with g.at(basis(tuple(m_ + n_ * 0.005), tuple(n_), tuple(up_))):
                U = [(-0.038, -0.056), (-0.036, 0.012)] + [(0.036 * math.cos(t), 0.012 + 0.036 * math.sin(t)) for t in [math.pi * (1 - j_ / 6) for j_ in range(1, 6)]] + [(0.036, 0.012), (0.038, -0.056)]
                poly(g, [[(x, y, 0.003) for x, y in U]], (0, 0, 1), 0x211C14)
                strip(g, [(x, y, 0.003) for x, y in U], [(x * 1.24, y * 1.16 + (0.003 if y > 0 else 0.0), -0.012) for x, y in U], (0, 0, 1))
                cyl(g, (0, -0.030, 0.0), 0.022, 0.046, 'y', n=10)
                nut(g, (0, -0.007, 0.0), (0, 1, 0), 0.027, h=0.012)
        lathe_sec(Drop(g, (0, -1, 0)), (1.250, 1.627, 1.735), 'y', [(0.020, 0.0), (0.018, 0.010), (0.0, 0.011)], 10)


# ================================================================ arka
def rear(g):
    # arka yüzde iki sıra küçük halka
    with g.lvl(1):
        for s in (1, -1):
            for k in range(4):
                x = s * (0.229 + k * 0.2225)
                for y in (1.667, 1.337):
                    with g.at(rfM(x, y)):
                        tube(g, [(-0.040, 0.0, 0.0), (-0.038, -0.006, 0.014), (0.038, -0.006, 0.014), (0.040, 0.0, 0.0)], 0.0045, None, PAINT, n=5, caps=False)
                        with g.lvl(2):
                            boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), -0.046, 0.046, -0.020, -0.008, 0.0, 0.006)
                            if y < 1.5:
                                boxr(Drop(g, tuple(g.wdir((0, 0, -1)))), -0.039, 0.039, -0.048, -0.017, 0.0, 0.006, 0x4C4333)
    weld(g, [(-1.150, 1.285, -3.564), (1.150, 1.285, -3.564)], r=0.006)
    # oval kapaklar
    for s in (1, -1):
        with g.at(rlM(s * 0.531, 1.1445)):
            dn = tuple(g.wdir((0, 0, -1)))
            o = rrect(-0.318, -0.140, 0.318, 0.140, 0.100, 6)
            seam([tuple(g.world((a * 1.016, b * 1.036, 0.004))) for a, b in o + o[:1]], 0.0062)
            slab(g, o, 0.010, lambda a, b, h: (a, b, h), (0, 0, 1))
            in_ = [(0.094 * math.cos(t), 0.073 * math.sin(t)) for t in [2 * math.pi * k / 20 for k in range(20)]]
            with g.lvl(1):
                slab(g, in_, 0.016, lambda a, b, h: (a, b, h), (0, 0, 1))
                staple(g, (0, 0.0, 0.016), (0, 1, 0), (0, 0, 1), 0.075, 0.022, r=0.006)
                for x in (-0.160, 0.160):
                    cyl(g, (x, -0.152, 0.014), 0.011, 0.050, 'y', n=8)
                    boxr(Drop(g, dn), x - 0.020, x + 0.020, -0.217, -0.118, 0.0, 0.012)
    # stop lambaları: levhadaki gömme yuva, içinde koyu panel ve üç mercek
    for s in sides(g):
        zp, c0 = -3.487, Vector((1.300, 1.320, 0))
        strip(g, [(x, y, rz(y)) for x, y in YUVA], [(x, y, zp) for x, y in YUVA], lambda p: (c0.x - p.x, c0.y - p.y, 0), 0x3A3123)
        quad(g, [(1.144, 1.214, rz(1.214)), (1.4875, 1.214, rz(1.214)), (1.4875, 1.214, zp), (1.144, 1.214, zp)], (0, 1, 0), 0x3A3123)
        poly(g, [[(x, y, zp) for x, y in YUVA]], (0, 0, -1), 0x211E17)
        with g.lvl(1):                        # yuvanın üst yarısındaki eğik iç sac
            poly(g, [[(1.160, 1.385, zp - 0.012), (1.207, 1.450, zp - 0.012), (1.310, 1.446, zp - 0.012), (1.345, 1.385, zp - 0.012), (1.300, 1.392, zp - 0.012), (1.262, 1.436, zp - 0.012), (1.200, 1.436, zp - 0.012)]], (0, 0, -1), 0x3A3123)
        for (x, y, r, c) in ((1.333, 1.284, 0.066, None), (1.231, 1.379, 0.050, RED_C), (1.225, 1.264, 0.032, 0x34322F)):
            with g.at(basis((x, y, zp), (0, 0, -1), (0, 1, 0))):
                lathe_sec(g, (0, 0, 0), 'z', [(r * 1.13, 0.0), (r * 1.13, 0.012), (r * 1.02, 0.016)], 20, col=0x2A2720)
                if c is None:                 # üst yarısı turuncu, alt yarısı kırmızı mercek
                    for a0, cc in ((0.0, ORANGE_C), (math.pi, RED_C)):
                        rr = [[(r * k * math.cos(a0 + math.pi * j / 10), r * k * math.sin(a0 + math.pi * j / 10), h) for j in range(11)] for k, h in ((1.03, 0.014), (0.90, 0.021), (0.5, 0.026), (0.0001, 0.028))]
                        surf(g, rr, cc, GLASS, out=((0, 0, -0.3), None))
                else:
                    lathe_sec(g, (0, 0, 0), 'z', [(r * 1.03, 0.014), (r * 0.88, 0.021), (r * 0.5, 0.026), (0.0, 0.028)], 16, col=c, cls=GLASS)
                    if r < 0.04:
                        lathe(g, (0, 0, 0), 'z', [(0.0065, 0.0275), (0.005, 0.0305), (0.0, 0.031)], RED_C, GLASS, n=8, lvl=2)
        # arka çamurluk lastiği: üstte sac kiriş, altta geniş lastik (arka ve yan yüz)
        boxr(g, 1.100, 1.628, 1.098, 1.182, -3.075, -3.040)
        boxr(g, 1.085, 1.667, 1.030, 1.104, -3.094, -3.030, 0x2A261D)
        cylp(g, (1.118, 1.074, -3.103), (1.628, 1.074, -3.103), 0.0115, n=8, lvl=1)
        x0, x1, yb = 1.100, 1.658, 0.659
        quad(g, [(x0, 1.085, -3.078), (x1, 1.085, -3.078), (x1, yb, -3.086), (x0, yb, -3.086)], (0, 0, -1), RUB_C, RUBBER)
        quad(g, [(x0, 1.085, -3.056), (x1, 1.085, -3.056), (x1 - 0.02, yb, -3.064), (x0, yb, -3.064)], (0, 0, 1), RUB_C, RUBBER)
        quad(g, [(x1, 1.085, -3.078), (x1, 1.085, -2.872), (x1, 0.742, -2.872), (x1, 0.690, -2.985), (x1, yb, -3.086)], (1, 0, 0), RUB_C, RUBBER)
        quad(g, [(x1 - 0.018, 1.085, -3.060), (x1 - 0.018, 1.085, -2.872), (x1 - 0.018, 0.742, -2.872), (x1 - 0.018, 0.690, -2.985), (x1 - 0.018, yb, -3.060)], (-1, 0, 0), RUB_C, RUBBER)
        strip(g, [(x1, 1.085, -2.872), (x1, 0.742, -2.872), (x1, 0.690, -2.985), (x1, yb, -3.086), (x0, yb, -3.086)],
              [(x1 - 0.018, 1.085, -2.872), (x1 - 0.018, 0.742, -2.872), (x1 - 0.018, 0.690, -2.985), (x1 - 0.018, yb, -3.064), (x0, yb, -3.064)], lambda p: (0, -1, 0.6) if p.z > -3.06 else (0, -1, 0), RUB_C, RUBBER)
        with g.lvl(1):
            boxr(g, 1.640, 1.660, 1.060, 1.182, -3.040, -2.880)
            for x in (1.163, 1.551):
                cyl(g, (x, 0.996, -3.087), 0.0058, 0.080, 'x', n=6)
                with g.lvl(2):
                    boxr(g, x - 0.004, x + 0.004, 0.980, 1.012, -3.095, -3.080)
        # alt çeki kancası (halatın bağlandığı)
        with g.at(rlM(*KANCA)):
            dn = tuple(g.wdir((0, 0, -1)))
            boxr(Drop(g, dn), -0.088, 0.030, -0.118, 0.172, 0.0, 0.016, bev=0.005)
            hexa(Drop(g, dn), [(-0.040, -0.095, 0.016), (0.014, -0.095, 0.016), (0.014, 0.160, 0.016), (-0.040, 0.160, 0.016),
                               (-0.040, -0.075, 0.052), (0.014, -0.075, 0.052), (0.014, 0.085, 0.052), (-0.040, 0.140, 0.034)])
            J = [(-0.118, 0.014), (-0.114, 0.090), (-0.100, 0.124), (-0.074, 0.140), (0.058, 0.140), (0.090, 0.133), (0.094, 0.121), (0.058, 0.113), (-0.036, 0.110), (-0.062, 0.096), (-0.072, 0.070), (-0.068, 0.014)]
            loft(g, [[(x, v, h) for v, h in J] for x in (-0.072, -0.032)], 0x5A5242)
            cyl(g, (0.024, 0.036, 0.040), 0.021, 0.022, 'x', n=12)
            nut(g, (0.034, 0.036, 0.040), (1, 0, 0), 0.034, h=0.024, lvl=1)
            with g.lvl(2):
                nut(g, (-0.018, 0.118, 0.041), (0, 0, 1), 0.020)
                for v in (-0.085, 0.150):
                    nut(g, (-0.066, v, 0.016), (0, 0, 1), 0.018)
        with g.at(rlM(0.713, 0.688)):         # yuvarlak tapa
            lathe_sec(g, (0, 0, 0), 'z', [(0.066, 0.0), (0.066, 0.008), (0.058, 0.014), (0.0, 0.014)], 22)
            with g.lvl(2):
                nut_ring(g, (0, 0, 0.014), (0, 0, 1), 0.040, 5, 0.012)
                nut(g, (0, 0, 0.014), (0, 0, 1), 0.016)
        # alt levhanın kenar kulağı
        with g.lvl(1):
            hexa(g, [rl(1.045, 0.80, 0.0), rl(1.045, 0.80, 0.03), rl(0.915, 0.47, 0.03), rl(0.915, 0.47, 0.0), rl(1.030, 0.80, 0.0), rl(1.030, 0.80, 0.03), rl(0.900, 0.47, 0.03), rl(0.900, 0.47, 0.0)])
    # orta: çeki bağlantısının yuvası, altı cıvatalı flanş
    X0, ZF = 0.0095, -3.521
    with g.at(rlM(X0, 0.990)):                # levhaya oturan sığ çerçeve
        dn = tuple(g.wdir((0, 0, -1)))
        T_, B_, wt, wb, hh = 0.293, -0.288, 0.1395, 0.1675, 0.040
        xw = lambda y: wb + (wt - wb) * (y - B_) / (T_ - B_)
        poly(g, [[(-xw(T_), T_, 0.003), (xw(T_), T_, 0.003), (xw(B_), B_, 0.003), (-xw(B_), B_, 0.003)]], (0, 0, 1), 0x3A3123)
        for s in (1, -1):
            loft(Drop(g, dn), [[(s * (xw(y) + d), y, h) for y, h in ((T_, 0.0), (T_, 0.026), (T_ - 0.08, hh), (B_, hh), (B_, 0.0))] for d in (-0.010, 0.0)])
        boxr(Drop(g, dn), -wt, wt, T_ - 0.010, T_, 0.0, 0.028)
    with g.at(Tr(X0, 0, 0)):                  # üst kenardan dik sarkan kalkan biçimli kapak levhası (işaretsiz)
        with g.lvl(1):
            boxr(g, -0.131, 0.131, 1.178, 1.190, ZF - 0.006, -3.480)
            for x in (0.0885, -0.067):
                cylp(g, (x - 0.045, 1.163, ZF - 0.004), (x + 0.045, 1.163, ZF - 0.004), 0.0055, 0x6A604D, n=6)
        ks = [(-0.1325, 1.180), (0.1325, 1.180)] + [(0.1325 * math.cos(t_), 1.030 - 0.121 * math.sin(t_)) for t_ in [math.pi * k / 14 for k in range(15)]]
        for h0, hn in ((0.0, -1), (-0.014, 1)):
            poly(g, [[(a, b, ZF - h0) for a, b in ks]], (0, 0, hn), None if hn < 0 else 0x3A3123)
        strip(g, [(a, b, ZF + 0.014) for a, b in ks + ks[:1]], [(a, b, ZF) for a, b in ks + ks[:1]], lambda p: (p.x, p.y - 1.06, 0))
        with g.lvl(2):
            for x, y in ((-0.112, 1.140), (0.112, 1.140), (0.0, 0.934)):
                nut(g, (x, y, ZF), (0, 0, -1), 0.016)
    with g.at(rlM(X0, 0.760)):                # altında altı cıvatalı flanş
        dn = tuple(g.wdir((0, 0, -1)))
        o = [(-0.145, 0.0), (-0.104, 0.116), (0.104, 0.116), (0.145, 0.0), (0.104, -0.116), (-0.104, -0.116)]
        loft(Drop(g, dn), [[(x, y, 0.0) for x, y in o], [(x, y, 0.042) for x, y in o], [(x * 0.95, y * 0.95, 0.050) for x, y in o]])
        with g.lvl(1):
            for x, y in ((0.068, 0.067), (-0.068, 0.067), (0.105, 0.0), (-0.105, 0.0), (0.068, -0.067), (-0.068, -0.067)):
                nut(g, (x, y, 0.050), (0, 0, 1), 0.033, h=0.018, lvl=1)
            # üstte bükük dil, altta delikli yarım ay sac
            hexa(Drop(g, dn), [(-0.030, 0.108, 0.050), (0.030, 0.108, 0.050), (0.030, 0.118, 0.050), (-0.030, 0.118, 0.050), (-0.022, 0.066, 0.064), (0.022, 0.066, 0.064), (0.022, 0.074, 0.070), (-0.022, 0.074, 0.070)], 0x6A604D)
            am = [(0.043 * math.cos(t_), -0.118 + 0.040 * math.sin(t_)) for t_ in [math.pi * k / 10 for k in range(11)]]
            slab(g, am, 0.060, lambda a, b, h: (a, b, h), (0, 0, 1), col=0x7B7160)
            with g.lvl(2):
                quad(g, [(0.013 * math.cos(t_), -0.101 + 0.013 * math.sin(t_), 0.0612) for t_ in [2 * math.pi * k / 10 for k in range(10)]], (0, 0, 1), WIN_C, BLACK)
    # soldaki boş levha yatağı (yazısız), altında küçük mandal
    with g.at(rlM(0.523, 0.9015)):
        slab(g, [(-0.262, -0.077), (0.262, -0.077), (0.262, 0.077), (-0.262, 0.077)], 0.008, lambda a, b, h: (a, b, h), (0, 0, 1))
        with g.lvl(2):
            for x in (-0.235, 0.235):
                rv(g, (x, 0.060, 0.008), (0, 0, 1), 0.008)
            dz_ = Drop(g, tuple(g.wdir((0, 0, -1))))
            boxr(dz_, -0.064, 0.008, -0.150, -0.142, 0.0, 0.016)
            for x in (-0.064, 0.001):
                boxr(dz_, x, x + 0.007, -0.142, -0.090, 0.0, 0.016)
    # sağ pah levhasındaki yuvarlak göz: kazma askısı, kol ve mandal
    c = (Vector(mx(RA)) + Vector(mx(RB)) + Vector(mx(RC)) + Vector(mx(RD))) / 4 + Vector((0.0, 0.0, 0.01))
    nr = Vector((-RN.x, RN.y, RN.z))
    c = c - nr * (c - Vector(mx(RA))).dot(nr)
    with g.at(basis(tuple(c), tuple(nr), (0, 1, 0))):
        dn = tuple(g.wdir((0, 0, -1)))
        with g.lvl(1):
            tube(g, [(0.118 * math.cos(t), 0.150 * math.sin(t), 0.002) for t in [2 * math.pi * k / 24 for k in range(25)]], 0.005, None, PAINT, n=5, caps=False)
            tube(g, smooth([(-0.07, 0.130, 0.0), (-0.065, 0.135, 0.040), (0.0, 0.125, 0.046), (0.030, 0.090, 0.040), (0.036, 0.020, 0.034), (0.030, 0.010, 0.0)], 3), 0.009, None, PAINT, n=7)
            tube(g, [(-0.085, 0.060, 0.0), (-0.085, 0.060, 0.040), (-0.030, 0.085, 0.046), (0.010, 0.110, 0.040)], 0.008, None, PAINT, n=6)
            boxr(Drop(g, dn), -0.075, 0.015, -0.150, -0.120, 0.0, 0.034)
            boxr(Drop(g, dn), -0.040, -0.018, -0.150, -0.060, 0.0, 0.050)
            cyl(g, (-0.084, 0.060, 0.012), 0.020, 0.024, 'z', n=10)
            box(Drop(g, dn), (-0.060, 0.000, 0.012), (0.05, 0.03, 0.024))
        with g.lvl(2):
            nut(g, (0.0, -0.135, 0.034), (0, 0, 1), 0.016)


def build_hull(g):
    """Gövdenin hepsi (base parçası bağlamında)."""
    SEAMS.clear()
    hull(g)
    with g.at(Sc(-1, 1, 1)):
        right_side(g)
    left_side(g)
    for s in sides(g):
        louvres(g)
    engine_deck(g)
    front(g)
    driver(g)
    aux_housing(g)
    rear(g)
    info = running_gear(g)
    # güverte ek yerleri (boyada çizilir)
    seam([(-1.40, yd(2.07), 2.07), (-0.30, yd(2.07), 2.07)])
    seam([(0.30, yd(2.185), 2.185), (1.40, yd(2.185), 2.185)])
    seam([(0.44, yd(2.070), 2.070), (0.84, yd(2.070), 2.070)])
    seam([(x, yd(z), z) for x, z in ((0.126, 2.30), (0.126, 2.57), (0.129, 2.69), (0.158, 2.76), (0.225, 2.805))])
    seam([(1.118, yd(2.185), 2.185), (1.110, yd(2.50), 2.50), (1.104, yd(2.81), 2.81)])
    seam([(-1.118, 1.672, -1.640), (1.118, 1.672, -1.640)], 0.005)
    seam([(0.66, 1.600, -0.93), (1.118, 1.670, -1.615)])
    seam([(-0.66, 1.600, -0.93), (-1.118, 1.670, -1.615)])
    return info


# ================================================================ boya yardımcıları (gepard.paint kullanır)
def keskinler(g, cmin=38.0, lmin=0.030):
    """Boya kancası için geometriden: keskin dış kenarlar (p0, p1, güç, parça, sınıf) ve küçük bağlantı başları (dip, normal, yarıçap, parça).
    Kenar: aynı parçada aynı iki köşeyi paylaşan, aralarında `cmin` dereceden çok kırık olan dışbükey yüz çifti (cıvatalar sayılmaz)."""
    V = np.array(g.V, np.float64)
    nf = len(g.F)
    lt = np.array([len(f) for f in g.F], np.int64)
    lv = np.array([v for f in g.F for v in f], np.int64)
    lf = np.repeat(np.arange(nf), lt)
    st = np.concatenate([[0], np.cumsum(lt)])
    nx_ = np.arange(len(lv)) + 1
    nx_[st[1:] - 1] = st[:-1]
    c = np.cross(V[lv], V[lv[nx_]])
    N = np.stack([np.bincount(lf, c[:, k], nf) for k in range(3)], 1)
    AR = np.linalg.norm(N, axis=1) / 2
    N /= np.maximum(2 * AR, 1e-15)[:, None]
    C = np.stack([np.bincount(lf, V[lv, k], nf) for k in range(3)], 1) / lt[:, None]
    part, lvl, cls = np.array(g.fpart), np.array(g.flvl), np.array(g.fcls)
    _, first, vid = np.unique(np.round(V * 2500).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    vid = vid.ravel()
    a, b = vid[lv], vid[lv[nx_]]
    ok = (a != b) & (lvl[lf] <= 1) & np.isin(cls[lf], (PAINT, RUBBER))
    e0, e1, ef = np.minimum(a, b)[ok].astype(np.int64), np.maximum(a, b)[ok].astype(np.int64), lf[ok]
    kk = (e0 * (int(vid.max()) + 1) + e1) * 32 + part[ef]
    o = np.argsort(kk, kind='stable')
    kk, ef, e0, e1 = kk[o], ef[o], e0[o], e1[o]
    i = np.nonzero(kk[1:] == kk[:-1])[0]
    f1, f2 = ef[i], ef[i + 1]
    cs = (N[f1] * N[f2]).sum(1)
    cvx = ((C[f2] - C[f1]) * N[f1]).sum(1) < -1e-5
    P0, P1 = V[first[e0[i]]], V[first[e1[i]]]
    Ln = np.linalg.norm(P1 - P0, axis=1)
    k = cvx & (cs < math.cos(math.radians(cmin))) & (cs > -0.97) & (Ln > lmin)
    sm = np.minimum(AR[f1], AR[f2])[k]
    nm = N[f1][k] + N[f2][k]
    lv_ = np.maximum(lvl[f1], lvl[f2])[k]
    w = np.where((lv_ == 0) & (Ln[k] > 0.20), 1.0, np.where(Ln[k] > 0.10, 0.80, 0.62)) + 0.15 * (nm[:, 1] > 0.5)
    w = np.where(sm < 2e-4, w * 0.6, w)
    E = (P0[k].astype(np.float32), P1[k].astype(np.float32), w.astype(np.float32), part[f1][k], cls[f1][k])
    # cıvata ve perçin başları
    q = np.nonzero(lvl == 2)[0]
    lab = np.full(nf, nf, np.int64)
    lab[q] = q
    m_ = lvl[lf] == 2
    vk, lk = vid[lv][m_], lf[m_]
    for _ in range(60):
        m = np.full(int(vid.max()) + 1, nf, np.int64)
        np.minimum.at(m, vk, lab[lk])
        l2 = np.full(nf, nf, np.int64)
        np.minimum.at(l2, lk, m[vk])
        l2 = np.minimum(l2, lab)
        if (l2 == lab).all():
            break
        lab = l2
    us, inv = np.unique(lab[q], return_inverse=True)
    nb = len(us)
    sN = np.stack([np.bincount(inv, N[q, k_] * AR[q], nb) for k_ in range(3)], 1)
    aa = np.bincount(inv, AR[q], nb)
    cc = np.stack([np.bincount(inv, C[q, k_] * AR[q], nb) for k_ in range(3)], 1) / np.maximum(aa, 1e-12)[:, None]
    ln = np.linalg.norm(sN, axis=1)
    nn = sN / np.maximum(ln, 1e-12)[:, None]
    own = np.searchsorted(us, lab[lk])
    pv = V[first[vk]]
    h_ = ((pv - cc[own]) * nn[own]).sum(1)
    lo, rr = np.full(nb, 9.0), np.zeros(nb)
    np.minimum.at(lo, own, h_)
    np.maximum.at(rr, own, np.linalg.norm(pv - cc[own] - h_[:, None] * nn[own], axis=1))
    k = (ln > 0.12 * aa) & (rr < 0.045) & (rr > 0.004)
    B = ((cc + nn * lo[:, None])[k].astype(np.float32), nn[k].astype(np.float32), rr[k].astype(np.float32), part[q][np.unique(inv, return_index=True)[1]][k])
    return E, B


def yakin(Q, S0, S1, R, h=0.05):
    """Q noktalarının en yakın doğru parçasına uzaklığı (R'den uzaksa 9), parçanın sırası ve üzerindeki yeri (0…1). Parçalar h'lik hücrelere dağıtılır."""
    n = len(Q)
    D, J, T = np.full(n, 9.0, np.float32), np.full(n, -1, np.int64), np.zeros(n, np.float32)
    if not n or not len(S0):
        return D, J, T
    Q, S0, S1 = np.asarray(Q, np.float64), np.asarray(S0, np.float64), np.asarray(S1, np.float64)
    lo = np.minimum(S0.min(0), S1.min(0)) - 2 * h
    dm = np.ceil((np.maximum(S0.max(0), S1.max(0)) + 2 * h - lo) / h).astype(np.int64) + 2
    k = np.ceil(np.linalg.norm(S1 - S0, axis=1) / (h * 0.5)).astype(np.int64) + 1
    sid = np.repeat(np.arange(len(S0)), k)
    off = np.arange(len(sid)) - np.repeat(np.cumsum(k) - k, k)
    P = S0[sid] + (S1 - S0)[sid] * (off / np.maximum(np.repeat(k, k) - 1, 1))[:, None]
    b0 = np.floor((P - lo) / h).astype(np.int64)
    M = len(S0)
    ks = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                ks.append(np.unique((((b0[:, 0] + dx) * dm[1] + b0[:, 1] + dy) * dm[2] + b0[:, 2] + dz) * M + sid))
    pk = np.unique(np.concatenate(ks))
    key, s = pk // M, pk % M
    uk, st, cnt = np.unique(key, return_index=True, return_counts=True)
    qc = np.floor((Q - lo) / h).astype(np.int64)
    qk = (qc[:, 0] * dm[1] + qc[:, 1]) * dm[2] + qc[:, 2]
    qk[~np.all((qc >= 0) & (qc < dm), axis=1)] = -1
    pos = np.minimum(np.searchsorted(uk, qk), len(uk) - 1)
    act = np.nonzero(uk[pos] == qk)[0]
    c_, s_ = cnt[pos[act]], st[pos[act]]
    i = 0
    while len(act):
        j = s[s_ + i]
        d, q = S1[j] - S0[j], Q[act] - S0[j]
        t = np.clip((q * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)
        r = np.linalg.norm(q - t[:, None] * d, axis=1)
        u = r < D[act]
        D[act[u]], J[act[u]], T[act[u]] = r[u], j[u], t[u]
        i += 1
        kp = c_ > i
        act, c_, s_ = act[kp], c_[kp], s_[kp]
    D[D > R] = 9.0
    return D, J, T


def track_paint(P, C, near, mud=0x3B3126, dried=0x5D503F, dust=0x73664F, rust=0x49301F, rust2=0x573A25, steel=0x332B22, polish=0xA08C70, kr=0.60, kd=0.38):
    """Çift pimli, lastik pabuçlu palet (koşucunun genel eskitmesinin yerine): gövde koyu çelik-kahve, baklalar arası karanlık; lastik pabuç kararmış,
    yere basan yüzü ve kenarı ovulmuş; uç ve orta bağlantılar açık, kenarları parlamış; kılavuz dişinin yanları sürtünmüş. C'yi döndürür."""
    K_ = P.K
    isT, isP, isC = (P.cover & near(h) for h in (TRACK_C, PAD_C, CONN_C))
    trk = isT | isP | isC
    if not trk.any() or not LINKS:
        return C
    ii = np.nonzero(trk)
    n = len(ii[0])
    px, py, pz = P.x[ii], P.y[ii], P.z[ii]
    nx_, ny_, nz_ = P.nx[ii], P.ny[ii], P.nz[ii]
    pad, con = isP[ii], isC[ii]
    al, ac, nzy, LL = np.full(n, 9.0, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32), np.full(n, 0.16, np.float32)
    for xc in (XC, -XC):
        Ls = [l for l in LINKS if l[0] == xc]
        si = np.nonzero(np.abs(px - xc) < 0.32)[0]
        if not len(si) or not Ls:
            continue
        P0, P1 = (np.array([tuple(l[k]) for l in Ls], np.float32) for k in (1, 2))
        Cm, U = (P0 + P1) / 2, P1 - P0
        ln = np.linalg.norm(U, axis=1)
        U = U / ln[:, None]
        Nn = np.stack([U[:, 1], -U[:, 0]], 1)
        for c0 in range(0, len(si), 60000):
            cs = si[c0:c0 + 60000]
            dz, dy = pz[cs][:, None] - Cm[None, :, 0], py[cs][:, None] - Cm[None, :, 1]
            a = dz * U[None, :, 0] + dy * U[None, :, 1]
            b = dz * Nn[None, :, 0] + dy * Nn[None, :, 1]
            j = np.argmin(np.maximum(np.abs(a) - ln[None, :] / 2, 0) + np.abs(b) * 0.5, axis=1)
            r_ = np.arange(len(cs))
            al[cs], ac[cs], LL[cs] = a[r_, j], b[r_, j], ln[j]
            nzy[cs] = nz_[cs] * Nn[j, 0] + ny_[cs] * Nn[j, 1]
    xr = np.abs(np.abs(px) - XC)
    f, L_ = P.fbm, P.lin_hex
    hi, n2 = P.hi[ii], P.n2[ii]

    def mx_(a_, b_, t):
        t = np.broadcast_to(np.clip(t, 0, 1), (n,)).astype(np.float32)[:, None]
        return a_ * (1 - t) + b_ * t

    rn = f(px * 13 + 2.1, py * 13 + 0.7, pz * 13 + 5.3, 3)
    rn2 = f(px * 31 + 7.7, py * 31 + 3.1, pz * 31 + 1.9, 2)
    mn = f(px * 5.3 + 1.1, py * 5.3 + 4.4, pz * 5.3 + 2.2, 3)
    mn2 = f(px * 17 + 3.3, py * 17 + 9.1, pz * 17 + 0.4, 2)
    out_ = nzy > 0.5                            # yere bakan (dış) yüz
    inn = nzy < -0.5                            # teker yolu
    sid = np.abs(nx_) > 0.6
    horn = ~pad & ~con & (ac < -EIN - 0.004)
    gap = ~pad & ~con & ~horn & (np.abs(al) > LL / 2 - 0.027)
    path = inn & ~horn & (xr > 0.045) & (xr < 0.175)
    col = L_(steel) * (0.80 + 0.40 * hi)[:, None]
    rc = mx_(L_(rust) * (0.8 + 0.4 * hi)[:, None], L_(rust2) * (0.85 + 0.3 * hi)[:, None], (rn2 - 0.55) / 0.25)
    col = mx_(col, rc, 0.8 * kr * np.clip((rn - 0.30) / 0.4, 0, 1) * np.where(path, 0.3, 0.8))
    col = np.where(pad[:, None], L_(0x211F1C) * (0.8 + 0.4 * rn2)[:, None], col)
    col = np.where(con[:, None], mx_(L_(0x433B2F) * (0.8 + 0.4 * hi)[:, None], rc, 0.45 * np.clip((rn - 0.42) / 0.3, 0, 1)), col)
    # parlama: teker yolu, diş yanları, bağlantıların dış yüzü ve kenarı, pabucun ovulan yüzü
    edge = con & sid & (np.maximum(np.abs(ac) / 0.0265, np.abs(np.abs(al) - LL / 2) / 0.053) > 0.72)
    pol = np.where(path, 0.55, 0.0) + np.where(horn & sid, 0.50, 0.0) + np.where(con & sid, 0.14, 0.0) + np.where(edge, 0.45, 0.0) + np.where(con & out_, 0.45, 0.0)
    pol = pol * np.clip(0.35 + 1.5 * (rn2 - 0.30), 0, 1.15)
    col = mx_(col, L_(polish) * (0.80 + 0.30 * hi)[:, None], pol)
    worn = pad & out_
    col = mx_(col, L_(0x4D463C) * (0.85 + 0.3 * hi)[:, None], 0.55 * worn * np.clip((rn - 0.25) / 0.35, 0, 1) + 0.35 * (pad & ~out_) * np.clip((rn2 - 0.35) / 0.3, 0, 1))
    col = mx_(col, L_(WIN_C) * (0.8 + 0.4 * hi)[:, None], np.where(gap, np.clip((np.abs(al) - (LL / 2 - 0.027)) / 0.012, 0, 1) * (0.92 - 0.30 * sid), 0.0))
    # uç bağlantısının yan yüzünde iki pim başı
    rp = np.hypot(np.abs(np.abs(al) - LL / 2) - 0.026, ac)
    ps = con & sid
    col = mx_(col, L_(0x1B1712), np.where(ps, 0.75 * np.clip(1.5 - np.abs(rp - 0.0125) / 0.0035, 0, 1), 0.0))
    col = mx_(col, L_(0x6E6250), np.where(ps, 0.55 * (rp < 0.0075), 0.0))
    zm = np.where(pad, 0.30, np.where(con, 0.16, np.where(horn, 0.35, np.where(path, 0.14, 0.42))))
    md = np.clip(zm * np.clip(0.55 + 0.9 * (mn - 0.5), 0.15, 1.2) + 0.22 * np.clip((0.25 - py) / 0.2, 0, 1) * ~pad, 0, 0.9) * (1 - 0.5 * np.clip(pol, 0, 1))
    dry = np.clip(0.35 + 0.8 * (mn2 - 0.5) + 0.5 * np.clip((py - 0.15) / 0.6, 0, 1), 0, 1)
    col = mx_(col, mx_(L_(mud), L_(dried), dry) * (0.85 + 0.3 * hi)[:, None], md)
    up = np.clip((ny_ - 0.3) / 0.5, 0, 1)
    col = mx_(col, L_(dust) * (0.85 + 0.3 * n2)[:, None], kd * np.clip(0.07 + 0.30 * up * (0.4 + 0.6 * mn), 0, 0.5) * (1 - 0.6 * np.clip(pol, 0, 1)))
    st = (pol > 0.34) & ~pad
    en = np.maximum(0.72 + 0.56 * f(px * 7, py * 7, pz * 7, 3), 0.3)
    col = np.where(st[:, None], col, col / en[:, None])
    C = C.copy()
    C[ii] = col
    H_ = P.H.copy()
    H_[ii] = H_[ii] - 0.0025 * gap + 0.0012 * md * (mn2 > 0.6)
    P.H = H_
    G = P.GL.copy()
    G[ii] = G[ii] + np.where(st, -0.02 + 0.15 * rn2, 0.08 * (1 - md) + 0.02)
    P.GL = G
    P.cls[ii] = np.where(st, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    return C


def unhide_ao(P, m, ring=1, iters=90):
    """Başka parçanın altında kalan (pişirmede kapkara çıkan) dokuların ortam gölgesini aynı adadaki açık komşudan doldurur: orta ve uzak
    görünüşte ince kapak, sac ve kaburgalar çökünce ya da silinince altları kara leke kalıyordu. Görünen yüze bitişik `ring` doku olduğu
    gibi kalır (temas çizgisi); yakın görünüş değişmez. m: bakılacak dokular. Döner: doldurulan dokuların maskesi."""
    import numpy as np
    N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
    AO, AOS, cov = P.AO, P.AOS, np.asarray(P.cover, bool)

    def grow(q):
        o = q.copy()
        for s_ in N8:
            o |= np.roll(q, s_, (0, 1))
        return o

    hid = cov & m & (AO < 0.12) & (AOS < 0.17)
    vis = cov & ~hid
    for _ in range(ring):
        vis = grow(vis)
    core = hid & ~vis
    if not core.any():
        return core
    dim = grow(grow(hid))
    ok = cov & ~dim & (AO > 0.25)
    A_, B_ = AO.copy(), AOS.copy()
    todo = cov & ~ok
    for _ in range(iters):
        w = ok.astype(np.float32)
        a1, b1 = A_ * w, B_ * w
        s1, s2, n = np.zeros_like(A_), np.zeros_like(A_), np.zeros_like(A_)
        for s_ in N8:
            s1 += np.roll(a1, s_, (0, 1))
            s2 += np.roll(b1, s_, (0, 1))
            n += np.roll(w, s_, (0, 1))
        f = todo & (n > 0)
        if not f.any():
            break
        A_[f], B_[f] = s1[f] / n[f], s2[f] / n[f]
        ok |= f
        todo &= ~f
        if not (todo & core).any():
            break
    q = core & ok
    AO[q], AOS[q] = np.maximum(A_[q], 0.55), np.maximum(B_[q], 0.70)
    q = core & ~ok
    AO[q], AOS[q] = 0.72, 0.85
    return core


def uzak_duzey(g, ext=0.30, kalan=()):
    """Uzak görünüşte yalnız iri biçimler kalsın: düzeyi 0 olan, kendi başına duran küçük katılar (en uzun yanı ext'ten kısa kutu, silindir,
    bilezik, lamba) düzey 1 olur. Koşucu bütün parçaları aynı oranla seyreltir: küçük işler üçgenleri yiyince oran 0,09'a iniyor, namluların zırhlı
    gövdeleri parçalanıyordu. Yakın ve orta görünüş değişmez. kalan: dokunulmayan parçalar; lastikler de bütün kalır. Döner: değişen yüz sayısı."""
    import numpy as np
    up = list(range(len(g.V)))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for f in g.F:
        r0 = root(f[0])
        for v in f[1:]:
            up[root(v)] = r0
    comp = {}
    for i, f in enumerate(g.F):
        comp.setdefault(root(f[0]), []).append(i)
    V, n = np.array(g.V, np.float64), 0
    for fs in comp.values():
        if len(fs) < 4 or any(g.flvl[i] for i in fs) or g.parts[g.fpart[fs[0]]] in kalan or g.fcls[fs[0]] == RUBBER:
            continue
        P = V[sorted({v for i in fs for v in g.F[i]})]
        e = np.ptp(P, axis=0)                 # üç yanı da iri olan gövde parçası ve geri tepen namlunun kökü kalır
        if e.max() > (0.25 if g.parts[g.fpart[fs[0]]] == 'recoil' else ext) or e.sum() > 0.52 or np.linalg.svd(P - P.mean(0), compute_uv=False)[2] < 1e-3:
            continue
        for i in fs:
            g.flvl[i] = 1
        n += len(fs)
    return n


def serit(g, a, b, w, u=(1, 0, 0), col=None, lvl=1):
    """İnce çubuğun orta ve uzak görünüşteki yerine geçen çapraz iki şerit (a'dan b'ye, en w, iki yüzlü; yakında çubuğun içinde gizli):
    seyreltme ince çubuğu siliyor, taşıdığı parça havada kalıyordu; açık kenarlı şerit kalır."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector(u)
    u = (u - d * u.dot(d)).normalized()
    for e, n in ((u, d.cross(u)), (d.cross(u), u)):
        h = e * (w / 2)
        for s in (1, -1):
            quad(g, [tuple(a - h), tuple(a + h), tuple(b + h), tuple(b - h)], tuple(n * s), col, PAINT, lvl=lvl)


def yem(g, c, n=24, s=0.002):
    """Uzak görünüş payı (görünmez, kugelblitz.lod_fodder'dan): kapalı gövdenin içinde 'yumurta kolisi' yama. Seyreltme en ucuz üçgenden başlar,
    önce bunu siler; az yüzlü iri gövde bütün kalır."""
    a = 0.18 * s
    bm = bmesh.new()
    V = [[bm.verts.new((c[0] + a * ((i % 2) + (j % 2) - 1), c[1] + (j - n / 2) * s, c[2] + (i - n / 2) * s)) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    g.put(bm, None, PAINT, lvl=0)


def drop_rims(hmax=0.026):
    """Uzak görünüş için: ince sacların (iki yönde de 5 cm'den geniş, en çok 26 mm kalın) düzeyi 0 olan kenarlarını düzey 1 yapar; uzak
    görünüşte kenar silinir, sacın yüzü açık kenarlı kalıp yerinde durur. Kenar kalınca seyreltme önce onu sıfıra indiriyor, yüz oturduğu
    güverteyle aynı düzleme çöküyordu (oyunda titreme, önizlemede kara leke). Boyadan sonra Blender ağında çalışır: yakın ve orta görünüş,
    UV ve dokular aynı kalır. Döner: düzeyi değişen yüz sayısı."""
    import bpy
    import bmesh
    total = 0
    for nm in ('base', 'yaw', 'pitch', 'recoil', 'lp0', 'sp0'):
        o = bpy.data.objects.get(nm)
        if o is None or o.type != 'MESH':
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        bm.faces.index_update()
        up = list(range(len(bm.faces)))         # aynı düzlemde bitişik yüz öbekleri

        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i

        for e in bm.edges:
            q = e.link_faces
            for a, b in zip(q, q[1:]):
                if a.normal.dot(b.normal) > 0.9998:
                    up[root(a.index)] = root(b.index)
        grp = {}
        for f in bm.faces:
            grp.setdefault(root(f.index), set()).update(f.verts)
        lay = bm.faces.layers.int.get('lvl')
        rim = []
        for f in bm.faces:
            if len(f.verts) != 4 or lay is None or f[lay] != 0:
                continue
            es = [l.edge for l in f.loops]
            mid = [(e.verts[0].co + e.verts[1].co) / 2 for e in es]
            hit = False
            for k in (0, 1):
                h = (mid[k] - mid[k + 2]).length
                if h > hmax:
                    continue
                for e in (es[k], es[k + 2]):
                    d = e.verts[1].co - e.verts[0].co
                    if hit or d.length < 1e-6:
                        continue
                    for j in e.link_faces:
                        if j is f or abs(f.normal.dot(j.normal)) > 0.35:
                            continue
                        w, d_ = j.normal.cross(d).normalized(), d.normalized()
                        gv = [v.co for v in grp[root(j.index)]]
                        if min(max(t) - min(t) for t in ([c.dot(w) for c in gv], [c.dot(d_) for c in gv])) > max(0.05, 3 * h):
                            hit = True          # iki yönde de geniş: çıta, kuşak ve kaburga bütün kalır
                            break
            if hit:
                rim.append(f)
        if rim:
            for f in rim:
                f[lay] = 1
            bm.to_mesh(o.data)
            o.data.update()
        bm.free()
        total += len(rim)
    return total
