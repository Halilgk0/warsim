# Flakpanzer I (flakpz1): 2 cm Flak 38 auf Sfl. Pz.Kpfw. I Ausf. A (2026-12-23). 1941 baharında 24 araç dönüştürüldü
# (taretsiz Munitionsschlepper Sd.Kfz. 111'den; firma kaynaklarda Stoewer ya da Alkett), Fla.-Btl. (mot.) 614'e verildi;
# 1941–43 güney cephesi, son araç Stalingrad'da.
# Kaynaklar S/arac/ref/flakpz1/kaynak.txt, ölçüler ve kararlar S/arac/cikti/flakpz1/plan.md.
#   - Gövde ve yürüyüş takımı _pz1.py (Pz.Kpfw. I Ausf. A; kod yardımcıları _pz4.py'den kopya).
#   - Top: aa20.py'nin (2 cm Flak 38, bitmiş sabit top) dönen kısmı, beşiği ve nişangâh kolu, salt okunur alınıp DH kadar
#     yükseltildi (tablası aracın top tablasındaki yatağa oturur). aa20'nin platformu ve zemini kullanılmadı.
#   - Kalkan aa20'de yok, burada: iki ana yarı (alt kısım dik, üst kısım 20° geriye kırık), açılı yan kanatlar, ortada namlu
#     yarığı; beşikte namluyla dönen kavisli küçük kalkan (r_27, r_28, r_02, r_07).
#   - Parçalar: base (gövde), yaw (üst kundak, kalkan), pitch (beşik, şarjör, küçük kalkan), recoil (namlu), lp (nişangâh kolu).
import os
import sys
import math
from contextlib import contextmanager
import numpy as np
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toplar_kit import *
import _pz1 as H
import aa20 as A

BOYA = H.DGRAU         # RAL 7021 Dunkelgrau (H.M. 1940 Nr. 864, 31.7.1940); 1941'de Doğu Cephesi'nde temel renk
PRIMER = 0x5C3A2E      # RAL 8012 kırmızı-kahve astar
WEAR = 0.9
DUST = 0x857D6D        # Ukrayna ve Rusya bozkırının gri-kahve lös tozu
MUD = 0x55493A
RUST = 0x6B3B1F
DH = 0.865             # aa20'nin muylusu 0.885'ten 1.75'e: dönen tabla 1.07–1.10 (aracın top tablası 1.05, yatak 1.05–1.068)
PITCH = (0.0, A.PITCH[1] + DH, A.PITCH[2])
TIP = tuple(A.TIP)     # muyluya göre (namlu ağzı)
TIPS = [TIP]
ELEV = tuple(A.ELEV)   # −20 … +90
RECOIL = (0.053, 0.053)    # Flak 38: 53 mm kısa geri tepme (de.wiki; aa20 başlığı)
BEVEL = 0.006
SOOT = 0.35
LOD_TRIS = (24000, 4200)

# ---------------------------------------------------------------- kalkan ölçüleri (yaw: dönüş ekseni kökte)
SH_Z = 0.70            # ana kalkanın ön yüzü (alt kısım); muylu halkasının önü 0.675
SH_Y0, SH_YK, SH_Y1 = 1.14, 1.77, 2.26     # alt kenar, kırım, üst kenar
SH_LEAN = math.radians(20.0)
SH_X = 0.44            # yarının dış kenarı (r_28: iki geniş yarı, aralarında dar yarık)
SL_X, SL_Y = 0.09, 1.52                    # namlu yarığı: |x| < 0.09, 1.52'den yukarı
WING_L, WING_A = 0.22, math.radians(35.0)  # kanatlar: uçları |x| 0.62 (kalkanın toplam eni 1,24 m)
WING_Y1 = 2.10                             # kanadın yatık üst kısmının üst kenarı
SH_T = 0.008
CS_R, CS_T = 0.46, 0.006                   # beşik kalkanı: muylu çevresinde silindir (pitch yerel)
CS_X = 0.08                                # yarıktan dar: yükselişte yarıktan geçer
CS_TH = (-27.0, 62.0)                      # açı (derece): 0 ileri, + yukarı
CS_HOLE = (math.degrees(math.asin(A.BY / CS_R)), 0.048)


def zsh(y):
    """Ana kalkanın ön yüzünün z'si."""
    return SH_Z - max(0.0, y - SH_YK) * math.tan(SH_LEAN)


# ---------------------------------------------------------------- aa20 parçaları DH kadar yukarıda
class _Lift:
    """aa20'nin mutlak koordinatlı paralel parçası (nişangâh kolu) için: parallel() ekseni DH kadar yükseltir, parça bağlamı
    içinde koordinatlar DH kadar yukarı kaydırılır; geri kalanı asıl Gun nesnesine gider."""

    def __init__(self, g, dy):
        self._g, self._dy = g, dy

    def __getattr__(self, n):
        return getattr(self._g, n)

    def parallel(self, P):
        return self._g.parallel((P[0], P[1] + self._dy, P[2]))

    @contextmanager
    def part(self, name):
        with self._g.part(name):
            if name[:2] in ('la', 'lb', 'lp'):
                with self._g.at(Tr(0.0, self._dy, 0.0)):
                    yield
            else:
                yield


def _shift_oil(g, n0):
    for i in range(n0, len(g.oil)):
        (p, r) = g.oil[i]
        g.oil[i] = ((p[0], p[1] + DH, p[2]), r)


_DOK = []


def _say(g, name, fn, *a):
    t0 = g.tris()
    fn(g, *a)
    _DOK.append((name, g.tris() - t0))


# ---------------------------------------------------------------- ana kalkan
def shield_half(g, s):
    """Ana kalkanın bir yarısı: alt kısım dik (x 0 … ±0.44; yarık 1.52'den yukarı), üst kısım kırımdan 20° geriye yatık, sağ
    yarının (−x) üst iç köşesinde nişangâhın bakış payı; dış kenarda 35° geriye açılı kanat (alt kısmı dik, üstü yarıyla
    birlikte yatık, üst dış köşesi pahlı)."""
    # Alt kısım (dik): yerel u = s·x, v = y; ön yüz z = SH_Z
    low = [(0.004, SH_Y0), (SH_X, SH_Y0), (SH_X, SH_YK), (SL_X, SH_YK), (SL_X, SL_Y + 0.03), (SL_X - 0.03, SL_Y), (0.004, SL_Y)]
    _plate_on(g, low, (0.0, 0.0, SH_Z), (s, 0, 0), (0, 1, 0), (0, 0, 1), SH_T)
    # Üst kısım (yatık): v kırımdan yukarı, yüz boyunca
    dv = Vector((0.0, math.cos(SH_LEAN), -math.sin(SH_LEAN)))
    nrm = Vector((0.0, math.sin(SH_LEAN), math.cos(SH_LEAN)))
    vt = (SH_Y1 - SH_YK) / math.cos(SH_LEAN)
    up = [(SL_X, 0.0), (SH_X, 0.0), (SH_X, vt), (SL_X, vt)]
    if s < 0:      # nişangâhın bakış payı: yarığın kenarı üstte geri çekilir (r_02'deki çentik)
        vn = (2.12 - SH_YK) / math.cos(SH_LEAN)
        up = [(SL_X, 0.0), (SH_X, 0.0), (SH_X, vt), (0.165, vt), (0.165, vn + 0.02), (0.145, vn), (SL_X, vn)]
    _plate_on(g, up, (0.0, SH_YK, SH_Z), (s, 0, 0), tuple(dv), tuple(nrm), SH_T)
    H.weld(g, [(s * (SL_X + 0.005), SH_YK, SH_Z + 0.002), (s * (SH_X - 0.005), SH_YK, SH_Z + 0.002)], r=0.004)
    # Kanat: dış kenardan 35° geriye
    wd = Vector((s * math.cos(WING_A), 0.0, -math.sin(WING_A)))
    wn = Vector((s * math.sin(WING_A), 0.0, math.cos(WING_A)))
    wing = [(0.0, SH_Y0), (WING_L, SH_Y0), (WING_L, SH_YK), (0.0, SH_YK)]
    _plate_on(g, wing, (s * SH_X, 0.0, SH_Z), tuple(wd), (0, 1, 0), tuple(wn), SH_T)
    # Kanadın yatık üst kısmı: yarının üst kısmıyla aynı eğimde (paralelkenar)
    o = Vector((s * SH_X, SH_YK, SH_Z))
    wn2 = wd.cross(dv).normalized()
    if wn2.dot(wn + nrm) < 0:
        wn2 = -wn2
    vw = (WING_Y1 - SH_YK) / math.cos(SH_LEAN)
    _plate_on(g, [(0.0, 0.0), (WING_L, 0.0), (WING_L, vw - 0.07), (WING_L - 0.07, vw), (0.0, vw)], tuple(o), tuple(wd), tuple(dv), tuple(wn2), SH_T)
    with g.lvl(1):
        # kanadı yarıya bağlayan menteşe (dış kenar boyunca, alt kısımda)
        hinge(g, (s * (SH_X + 0.004), (SH_Y0 + SH_YK) / 2, SH_Z - 0.012), 'y', 0.010, 0.50, knuckles=4)
    # Cıvatalar: alt kısımda üç çift (arka köşebentlere), üst kısımda iki çift, kanatta üç
    for (xx, yy) in ((0.17, 1.22), (0.37, 1.22), (0.17, 1.44), (0.37, 1.44), (0.37, 1.66), (0.17, 1.66)):
        H.nut(g, (s * xx, yy, SH_Z), (0, 0, 1), 0.016)
    for vv in (0.10, 0.40):
        for xx in (0.20, 0.38):
            p = Vector((s * xx, SH_YK, SH_Z)) + dv * vv
            H.nut(g, tuple(p), tuple(nrm), 0.016)
    for vv in (1.24, 1.45, 1.66):
        p = Vector((s * SH_X, vv, SH_Z)) + wd * 0.15
        H.nut(g, tuple(p), tuple(wn), 0.016)


def _plate_on(g, poly, o, u, v, n, t, col=None, cls=PAINT, lvl=None):
    """poly (u, v) noktaları, o + a·u + b·v düzleminde, ön yüz n yönüne bakar, kalınlık t geriye (−n)."""
    o, u, v, n = Vector(o), Vector(u).normalized(), Vector(v).normalized(), Vector(n).normalized()
    M = Matrix.Identity(4)
    if u.cross(v).dot(n) < 0:          # sol elli çerçeve: u ters çevrilir, çokgen aynalanır (yüzler dışa baksın)
        u = -u
        poly = [(-a, b) for (a, b) in poly]
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2], M[r_][3] = u[r_], v[r_], n[r_], o[r_]
    plate(H.Split(g, 50), poly, [], -t, 0.0, 'xy', col, cls, M=M, lvl=lvl)


def shield_mounts(g):
    """Kalkanı üst kundağa bağlayan köşebentler (duvarların ön kenarından kalkanın arkasına) ve alt kenarda iki payanda."""
    for s in (1, -1):
        for y in (1.24, 1.47):
            x0 = s * A.WX1
            z0 = 0.535 if y < 1.3 else 0.56
            sweep(g, [Vector((x0 - s * 0.004, y, z0)), Vector((s * 0.19, y, SH_Z - SH_T - 0.002))],
                  [(-0.003, -0.025), (0.003, -0.025), (0.003, 0.025), (-0.003, 0.025)], None, PAINT, up=(0, 1, 0))
            sweep(g, [Vector((s * 0.15, y - 0.022, SH_Z - SH_T - 0.002)), Vector((s * 0.23, y - 0.022, SH_Z - SH_T - 0.002))],
                  [(-0.012, -0.003), (0.012, -0.003), (0.012, 0.003), (-0.012, 0.003)], None, PAINT, up=(0, 1, 0))
        # Alt payanda: tablanın kenarından kalkanın alt arka köşesine
        H.static_strut(g, (s * 0.34, A.TT + DH + 0.012, 0.36), (s * 0.36, SH_Y0 + 0.08, SH_Z - SH_T - 0.018), 0.012, 0.009, eye=0.016)


# ---------------------------------------------------------------- beşik kalkanı
def cradle_shield(g):
    """Beşikteki kavisli küçük kalkan (pitch yerel: muylu kökte): r 0.46 silindir dilimi, |x| ≤ 0.08, açı −27° … +62°; namlu
    deliği (r 48 mm) ve üst kenarda nişangâh çentiği; arkada beşiğe dört kol."""
    R, t, X = CS_R, CS_T, CS_X
    th0, th1 = CS_TH
    hc, hr = CS_HOLE
    hd = math.degrees(hr / R)
    TN, NW = 44.0, 0.03                    # çentiğin dibi (derece) ve yarı eni
    edges = sorted(set([th0, th1, TN] + [th0 + (th1 - th0) * k / 22 for k in range(23)] +
                       [hc - hd + 2 * hd * k / 12 for k in range(13)]))

    def w(th):
        d = (th - hc) / hd
        return hr * math.sqrt(max(0.0, 1 - d * d))

    def spans(a, b):
        """Satırın dilimleri: (sol kenar x(a), x(b)), (sağ kenar x(a), x(b)), sol dış mı, sağ dış mı."""
        m = 0.5 * (a + b)
        if hc - hd - 1e-6 <= m <= hc + hd + 1e-6:
            return [((-X, -X), (-w(a), -w(b)), True, False), ((w(a), w(b)), (X, X), False, True)]
        if m > TN:
            return [((-X, -X), (-NW, -NW), True, False), ((NW, NW), (X, X), False, True)]
        return [((-X, -X), (X, X), True, True)]

    def P(x, th, r):
        a_ = math.radians(th)
        return Vector((x, r * math.sin(a_), r * math.cos(a_)))

    def tang(th):
        a_ = math.radians(th)
        return Vector((0.0, math.cos(a_), -math.sin(a_)))

    def quad(bm, pts, want):
        f = bm.faces.new([bm.verts.new(tuple(p)) for p in pts])
        f.normal_update()
        if f.normal.dot(Vector(want)) < 0:
            f.normal_flip()

    front, back, wall = bmesh.new(), bmesh.new(), bmesh.new()
    for i in range(len(edges) - 1):
        a, b = edges[i], edges[i + 1]
        for (le, re, lo, ro) in spans(a, b):
            for (bm, r, sg) in ((front, R, 1.0), (back, R - t, -1.0)):
                mid = P(0.0, 0.5 * (a + b), 1.0) * sg
                quad(bm, [P(le[0], a, r), P(re[0], a, r), P(re[1], b, r), P(le[1], b, r)], mid)
            for (e, outer, sx) in ((le, lo, -1.0), (re, ro, 1.0)):
                want = (sx, 0.0, 0.0) if outer else (-sx, 0.0, 0.0)
                quad(wall, [P(e[0], a, R), P(e[1], b, R), P(e[1], b, R - t), P(e[0], a, R - t)], want)
    for (th, x0, x1, sg) in ((th0, -X, X, -1.0), (th1, -X, -NW, 1.0), (th1, NW, X, 1.0), (TN, -NW, NW, 1.0)):
        quad(wall, [P(x0, th, R), P(x1, th, R), P(x1, th, R - t), P(x0, th, R - t)], tuple(tang(th) * sg))
    for bm in (front, back):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(front, None, PAINT)
    g.put(back, None, PAINT)
    H.Split(g, 50).put(wall, None, PAINT)
    # Namlunun geçtiği yerde bilezik (kalkanın arkasında)
    with g.lvl(1):
        c = P(0.0, hc, R - t)
        H.lathe_o(g, tuple(c), (0.0, 0.0, -1.0), [(hr + 0.012, 0.0), (hr + 0.012, 0.02), (hr + 0.002, 0.024)], 'prof', None, PAINT, n=20)
    # Beşiğe bağlayan dört kol (kalkanın arkasından beşiğin önüne) ve cıvataları
    for sx in (1, -1):
        for th in (26.0, -14.0):
            # kollar ana kalkanın yarığından geçer (|x| < SL_X): kol eni |x| 0.043 … 0.067
            p0 = P(sx * 0.055, th, R - t - 0.002)
            p1 = P(sx * 0.055, th, 0.27)
            sweep(g, [p0, p1], [(-0.004, -0.012), (0.004, -0.012), (0.004, 0.012), (-0.004, 0.012)], None, PAINT, up=(1, 0, 0))
            H.nut(g, tuple(P(sx * 0.055, th, R)), tuple(P(0.0, th, 1.0)), 0.013)


# ---------------------------------------------------------------- kurulum
def build(g):
    _DOK.clear()
    with g.part('base'):
        _say(g, 'govde', H.hull)
    n0 = len(g.oil)
    with g.part('yaw'):
        with g.at(Tr(0.0, DH, 0.0)):
            _say(g, 'tabla', A.turntable)
            for s in (1, -1):
                _say(g, 'duvar%d' % s, A.wall, s)
                _say(g, 'halka%d' % s, A.ring_band, s)
            for nm in ('left_side', 'elev_gear', 'elev_wheel', 'basket', 'basket_strut', 'damper', 'sight_bracket', 'traverse_gear',
                       'layer_seat', 'pedals'):
                _say(g, nm, getattr(A, nm))
    _shift_oil(g, n0)
    with g.part('yaw'):
        for s in (1, -1):
            _say(g, 'kalkan%d' % s, shield_half, s)
        _say(g, 'kalkan_bag', shield_mounts)
    n0 = len(g.oil)
    _say(g, 'besik', A.cradle)
    _shift_oil(g, n0)
    with g.part('pitch'):
        _say(g, 'besik_kalkan', cradle_shield)
    n0 = len(g.oil)
    _say(_Lift(g, DH), 'nisangah', A.sight_arm)
    _shift_oil(g, n0)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_DOK, key=lambda x: -x[1])))


# ---------------------------------------------------------------- boya
CROSSES = []
for _s in (1, -1):
    # Yere indirilmiş yan levhaların dış yüzü (kalkıkken dışa bakan, şimdi aşağı bakan yüz): r_06'da sağ levhada haç
    CROSSES.append(((_s * (H.FLOOR_X + 0.004 + H.SIDE_W / 2), H.FLOOR_Y + 0.0005, (H.SIDE_L[0] + H.SIDE_L[1]) / 2), (0.0, -1.0, 0.0), 0.36,
                    (float(_s), 0.0, 0.0)))

_zi = H.zfp(H.FLOOR_Y, True)
HANDWEAR = []
for _s in (1, -1):
    HANDWEAR += [((_s * 0.30, 0.975, _zi - 0.41), 0.13, 0.9), ((_s * 0.30, 0.975, _zi - 0.07), 0.10, 0.6),
                 ((_s * H.PLAT, H.PLAT_Y, 0.0), 0.30, 0.5), ((_s * H.FLOOR_X, H.FLOOR_Y, 0.24), 0.40, 0.55),
                 ((_s * 0.86, H.FENDER_Y, H.Zs(0.42)), 0.16, 0.6), ((_s * 0.315, 1.005, H.Zs(3.11) - 0.05), 0.10, 0.8),
                 ((_s * 0.45, 0.99, H.Zs(3.78)), 0.10, 0.7), ((_s * 0.40, H.FP_Y[2], H.zfp(H.FP_Y[2])), 0.16, 0.5)]
HANDWEAR += [((0.0, H.PLAT_Y, -H.PLAT), 0.40, 0.6)]


def paint(P):
    print('GIZLI doku (AO dolduruldu)', H.unhide_ao(P))
    Q = H.Paint(P)
    base, yaw = Q.part('base'), Q.part('yaw')
    gun = Q.part('pitch', 'recoil')
    pnt = Q.cls == PAINT
    bi = np.flatnonzero(base & pnt)
    nc = 0
    for (c, n, span, up) in CROSSES:
        nc += Q.cross(bi, c, n, span, up=up)
    print('HAC dokusu', nc)
    H.weather_pz1(Q, base, mud=1.0, dust=1.0)
    pi = np.flatnonzero((base | yaw) & (Q.cls == PAINT))
    for (c, r, kk) in HANDWEAR:
        Q.handwear(pi, c, r, k=kk)
    # Tablanın baklava sacı: topçuların ayakları
    wi = np.flatnonzero(yaw & (Q.pat == P_TREAD) & (Q.ny > 0.8))
    Q.walkway(wi, 0.8)
    # Topta ve kalkanda hafif toz (üste bakan yüzlerde birikinti)
    gi = np.flatnonzero((yaw | gun) & (Q.cls == PAINT))
    Q.dust(gi, k=0.14, top=2.0)
