# Staghound AA (T17E2) gövdesi, yürüyüş takımı, istif ve donanımı (2026-12-25). `staghound.py` içe aktarır: H.vehicle(g).
# Kaynaklar: Ordnance'ın resmî T17E2 çizimleri (27 Temmuz 1944, sınıf 31 bölüm 248, pafta 2–8; warwheels.net, D. R. Haugh):
# üstten, iki yandan, önden, arkadan görünüş ve kesit, ±1 cm okundu. TM 9-741 (T17E1), Cairns müzesindeki T17E2'nin fotoğraf
# gezisi (warwheels.net), AFV Database. Ölçüler ve kararlar: cikti/staghound/plan.md, veri/staghound.md.
# Eksenler (m): x yan (+x aracın SOLU, sürücü solda), y yukarı, z ileri; x = 0 GÖVDENİN ORTA ÇİZGİSİ, z = 0 kulenin dönüş ekseni (o,
# orta çizginin TX = 95 mm solunda: `staghound.build` gövdeyi o kadar sağa kaydırır). Ön aks z = +1,405,
# arka aks z = -1,643. Yanlarda ortak kurulan her şey sol tarafın koordinatlarında kurulur, sağa Sc(-1, 1, 1) ile aynalanır.
import math
import random
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from toplar_kit import *
from _m3ht import nut, nut_ring, rv, rv_line, hinge, quad_strip, handle_bar, strap, UP, DOWN
from _m3ht import Drop as _Drop, slab as _slab, pl3, _area
from _btr152 import addf, holed, fillet, disc_on


# ================================================================ seyreltilmiş görünüşler için iki önlem (yakın görünüş değişmez)
LIFT = .0018


class Drop(_Drop):
    """_m3ht'deki Drop (verilen yönlere bakan gizli yüzleri atar) ve iki ek: atılan yüzün kenarı oturduğu yüzeyden 1,8 mm kalkar
    (seyreltmede yassılan levha o yüzeyle aynı düzleme düşüp oyunda titriyordu); split: 38°'den keskin kenarlarda yüzler ayrılır (yakında
    kenar zaten keskin; seyreltme keskinlik işaretini yitirip düz yüzleri yastık gibi gölgeliyordu)."""

    def __init__(self, g, *dirs, split=False):
        super().__init__(g, *dirs)
        self._split = split

    def put(self, bm, *a, **k):
        bm.normal_update()
        for d in self._dirs:
            fs = [f for f in bm.faces if f.normal.dot(d) > .95]
            for v in {v for f in fs for v in f.verts}:
                v.co -= d * LIFT
            bmesh.ops.delete(bm, geom=fs, context='FACES')
        if self._split:
            bm.normal_update()
            bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(38)])
        self._g.put(bm, *a, **k)


def slab(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, pat=None, lvl=None, inner=True, edges=True):
    """_m3ht'deki slab; 12 mm'den ince levhanın kenar şeridi yalnız yakında ve ayrı ada (seyreltmede etek yüzün düzlemine yatıp
    titriyordu); kalın levhada arkası görünmeyenin (inner=False) eteği yüzeyden 1,8 mm yukarıda biter."""
    if edges and abs(a1 - a0) <= .0121:
        _slab(g, outer, holes, a0, a1, plane, col, cls, pat, lvl, inner, False)
        quad = bmesh.new()
        for li, lp in enumerate([outer] + list(holes)):
            k, sg = len(lp), (1.0 if (_area(lp) > 0) == (li == 0) else -1.0)
            for i in range(k):
                p, q = lp[i], lp[(i + 1) % k]
                vs = [quad.verts.new(pl3(plane, c, h)) for (c, h) in ((p, a0), (q, a0), (q, a1), (p, a1))]
                f = quad.faces.new(vs)
                f.normal_update()
                if f.normal.dot(Vector(pl3(plane, ((q[1] - p[1]) * sg, (p[0] - q[0]) * sg), 0.0))) < 0:
                    f.normal_flip()
        bmesh.ops.remove_doubles(quad, verts=quad.verts[:], dist=1e-5)
        with g.lvl(2):
            g.put(quad, col, cls, pat, lvl=lvl)
        return
    _slab(g, outer, holes, a0 if inner else a0 + math.copysign(LIFT, a1 - a0), a1, plane, col, cls, pat, lvl, inner, edges)

LEFT, RIGHT, FWD, BACK = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)
MIR = Sc(-1, 1, 1)

# ---------------------------------------------------------------- renkler
DARKIN = 0x1C1D19      # açıklıkların içi
MUF = 0x3F3229         # susturucu ve egzoz borusu (yanmış boya, pas)
ROLL = 0x55543A        # yeşil branda rulosu
PACK = 0x715D47        # açık kahve branda bohçası
CANC = 0x575C38        # su bidonu
LEAS = 0x35291E        # koyu deri kayış
WEBS = 0x4A4534        # dokuma kayış
DSTRAP = 0x2B2B28      # depo kuşağı: altı lastikli koyu dokuma
WOODH = 0x7A6446       # alet sapı
WIRE = 0x6A6B67        # çelik halat
CHAS = 0x3E3B30        # şasi parçaları (aks, yay): boyanın üstünde yağlı kir
LENS, LRED = 0xA9B2B2, 0x7E1812
HAND = 0x544F3E        # elle aşınan yerler (boya kancası bulur)
RUBS = 0x1F1F1E

# ---------------------------------------------------------------- ana ölçüler
YD, YR, YB = 1.641, 1.722, 0.435            # güverte, ön çatı, karın
TX = 0.095                                  # kulenin dönüş ekseni gövde orta çizgisinin solunda (pafta 7: sepetin ortası)
B0, B7 = (0.615, YD), (1.304, YB)           # orta yan levha ile yanağın bükümü
T0 = (0.824, YR)
C3, C4, C5, C6 = (1.367, YR), (1.55, 1.40), (2.268, 0.748), (1.888, 0.456)
P1, P6 = (-1.36, YD), (-1.36, YB)
P2, P3, P4, P5 = (-2.387, 1.56), (-2.90, 0.845), (-2.44, 0.905), (-2.44, YB)
X2, X3, X4, X5, X6 = 0.645, 0.607, 0.605, 0.615, 0.6215
ZF, ZRA, WY, WX, WR, WW = 1.405, -1.643, 0.585, 1.13, 0.617, 0.376   # akslar, teker merkezi, lastik
RS = 0.838                                  # çatı basamağının z'si
WHEELS = [(s * WX, WY, z) for z in (ZF, ZRA) for s in (1, -1)]

FF = [(2.269, .870), (2.181, .960), (2.068, 1.073), (1.904, 1.232), (1.795, 1.305), (1.677, 1.368), (1.55, 1.405), (1.432, 1.414),
      (1.296, 1.405), (1.178, 1.368), (1.069, 1.314), (.96, 1.232), (.87, 1.142), (.797, 1.033), (.743, .924), (.706, .806), (.688, .679)]
RF = [(-.891, .924), (-.945, 1.024), (-1.027, 1.128), (-1.127, 1.223), (-1.245, 1.30), (-1.381, 1.368), (-1.499, 1.40), (-1.626, 1.414),
      (-1.789, 1.396), (-1.907, 1.35), (-2.034, 1.278), (-2.152, 1.178), (-2.243, 1.078), (-2.306, 1.001), (-2.334, .951)]


# ================================================================ gövde yüzeyinin işlevleri (sol yan)
def xc(y):
    return 0.90 - 0.2309 * (YD - y)


def xk(z, y):
    return 0.90 - 0.15 * (z - 0.615) + 0.1452 * (y - YD)


def xr3(z, y):
    return 0.607 - 0.01245 * (z + 2.90) + 0.06209 * (y - 0.845)


def hull_x(z, y):
    if z > 0.2:
        return min(xc(y), xk(z, y))
    if z > P1[0]:
        return xc(y)
    if z < P2[0] + (y - P2[1]) * 0.0809:
        return xr3(z, y)
    if y < YB + (z - P6[0]) * (P4[1] - YB) / (P4[0] - P6[0]):
        return 0.615 + 0.006 * (z + 2.44) - 0.0213 * (y - YB)
    return min(0.90 + 0.1158 * (z + 1.36) + 0.2309 * (y - YD), 0.90 + 0.24505 * (z + 1.36) + 0.04124 * (y - YD))


def FR(o, ex, ey, ez):
    """Köken ve üç eksenden dönüşüm (sol elli de olabilir: put yüzleri çevirir)."""
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = ex[i], ey[i], ez[i], o[i]
    return M


def SM(z, y, h=0.0):
    """Yan levhanın üstünde yerel eksen: a ileri (z), b levha boyunca yukarı, h dışa."""
    e = 2e-3
    x = hull_x(z, y)
    dy = (hull_x(z, y + e) - hull_x(z, y - e)) / (2 * e)
    dz = (hull_x(z + e, y) - hull_x(z - e, y)) / (2 * e)
    n = Vector((1, -dy, -dz)).normalized()
    b = (Vector((0, 1, 0)) - n * n.y).normalized()
    a = n.cross(b)
    return FR(Vector((x, y, z)) + n * h, a, b, n)


def on(z, y, h=0.0):
    return tuple(SM(z, y, h).translation)


def _fr2(p, q, up):
    """(z, y) kenarı p→q: yerel x aracın +x'i, yerel y q→p (yukarı), z dışa."""
    d = Vector((0, p[1] - q[1], p[0] - q[0])).normalized()
    n = Vector((0, -d.z, d.y)) if up else Vector((0, d.z, -d.y))
    return d, n


_d, _n = _fr2(C3, C4, True)
VIS = FR((0, C3[1], C3[0]), (1, 0, 0), _d, (0, abs(_n.y), abs(_n.z)))            # görüş levhası: y=0 üst kenar, aşağı eksi
_d, _n = _fr2(C4, C5, True)
GLA = FR((0, C4[1], C4[0]), (1, 0, 0), _d, (0, abs(_n.y), abs(_n.z)))            # ön eğik levha
_d = Vector((0, P2[1] - P1[1], P2[0] - P1[0])).normalized()
ENG = FR((0, P1[1], P1[0]), (1, 0, 0), _d, (0, -_d.z, _d.y))                     # motor güvertesi: y geriye, z yukarı
_d = Vector((0, P3[1] - P2[1], P3[0] - P2[0])).normalized()
SLP = FR((0, P2[1], P2[0]), (1, 0, 0), _d, (0, -_d.z, _d.y))                     # arka eğik levha: y aşağı, z dışa


def gl(x, y, h=0.0):
    """Ön eğik levhada yüksekliği y olan nokta (h dışa)."""
    return tuple(GLA @ Vector((x, (y - C4[1]) / 0.6723, h)))


def both(g):
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            yield s


def loop_staple(g, M, w=0.055, r=0.004, h=0.014, lvl=2):
    """Kayış köprüsü (footman loop): yüzeyde ince tel köprü; M yüzeyin yerel ekseni (z dışa), x boyunca."""
    with g.at(M):
        tube(g, [(-w / 2, 0, -0.002), (-w / 2, 0, h), (w / 2, 0, h), (w / 2, 0, -0.002)], r, HAND, PAINT, n=5, lvl=lvl, caps=False)


def inset(pts, d):
    """2B çokgeni d kadar içeri kaydırır (saat yönünden bağımsız)."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        A, B, C = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (B - A).normalized(), (C - B).normalized()
        n1, n2 = Vector((-e1.y, e1.x)) * s, Vector((-e2.y, e2.x)) * s
        k = 1.0 + n1.dot(n2)
        out.append(tuple(B + (n1 + n2) * (d / max(k, 0.3))))
    return out


def weld(g, pts, r=0.0055, lvl=1):
    tube(g, pts, r, None, PAINT, n=4, caps=False, lvl=lvl, pat=P_WELD)


def ring_in(g, c, R, y0, y1, col=None, cls=PAINT, n=32, inward=True, lvl=None, r1=None):
    """Düşey silindirin yalnız iç (ya da dış) yüzü."""
    r1 = R if r1 is None else r1
    rows = [[(c[0] + rr * math.sin(2 * math.pi * k / n), yy, c[2] + rr * math.cos(2 * math.pi * k / n)) for k in range(n)]
            for (rr, yy) in ((R, y0), (r1, y1))]
    sg = -1 if inward else 1
    quad_strip(g, rows, col, cls, lvl=lvl, closed=True, out=lambda q: (sg * (q[0] - c[0]), 0, sg * (q[2] - c[2])))


# ================================================================ gövde
def _roof_edge(y):
    """Çatının arka kenarı (soldan sağa): yanlarda düz, ortada halkanın çevresinde yay."""
    x0 = xk(T0[0], y)
    pts = [(x0, y, T0[0])]
    a0 = math.asin(0.38 / 0.92)
    for k in range(9):
        a = a0 - 2 * a0 * k / 8
        pts.append((0.92 * math.sin(a), y, 0.92 * math.cos(a)))
    pts.append((-x0, y, T0[0]))
    return pts


PROF = fillet([C3, C4, C5], [0, 0.10, 0], 3)     # görüş levhası → yumuşak büküm → ön eğik levha


def hull(g):
    bm = bmesh.new()
    vm = {}

    def side(pts, hint):
        addf(bm, vm, pts, hint)
        addf(bm, vm, [(-p[0], p[1], p[2]) for p in pts], (-hint[0], hint[1], hint[2]))

    def c(p):
        return (xc(p[1]), p[1], p[0])

    def k(p):
        return (xk(*p), p[1], p[0])
    p1, p2, p3, p4, p5, p6 = c(P1), (X2, P2[1], P2[0]), (X3, P3[1], P3[0]), (X4, P4[1], P4[0]), (X5, P5[1], P5[0]), (X6, P6[1], P6[0])
    side([p1, p6, c(B7), c(B0)], (1, -0.2, 0))
    side([k(B0), k(B7), k(C6), k(C5)] + [k(q) for q in reversed(PROF[1:-1])] + [k(C3), k(T0)], (1, -0.1, 0.1))
    side([p1, p4, p6], (1, -0.2, -0.1))
    side([p4, p5, p6], (1, 0, 0))
    side([p1, p2, p4], (1, 0, -0.2))
    side([p2, p3, p4], (1, 0, 0))

    def across(a, b, hint):
        addf(bm, vm, [a, b, (-b[0], b[1], b[2]), (-a[0], a[1], a[2])], hint)
    # görüş levhası, büküm, ön eğik levha (burunda çamurlukların altına genişler), alt burun levhası
    for i in range(len(PROF) - 2):
        across(k(PROF[i]), k(PROF[i + 1]), (0, 0.5, 0.8))
    a, b = k(PROF[-2]), (0.80, C5[1], C5[0])
    across(a, b, (0, 0.7, 0.7))
    # karın, arka alt levha, eğik levhanın altı, arka eğik levha, motor güvertesi
    across(k(C6), c(B7), DOWN)
    across(c(B7), p6, DOWN)
    across(p6, p5, DOWN)
    across(p5, p4, BACK)
    across(p4, p3, DOWN)
    across(p3, p2, (0, 0.6, -0.8))
    across(p2, p1, UP)
    # çatı, basamak, güverte (taret halkasının altı boş)
    re_, rd = _roof_edge(YR), _roof_edge(YD)
    holed(bm, vm, [(-xk(*C3), YR, C3[0]), (xk(*C3), YR, C3[0])] + re_, [], UP)
    for i in range(len(re_) - 1):
        addf(bm, vm, [re_[i], re_[i + 1], rd[i + 1], rd[i]], (-rd[i][0] * 0.2, 0, -1))
    ZI = -0.875
    ring = [(0.80 * math.cos(t), YD, 0.80 * math.sin(t)) for t in (2 * math.pi * j / 40 for j in range(40))]
    holed(bm, vm, [(0.90, YD, B0[0])] + rd + [(-0.90, YD, B0[0]), (-0.90, YD, ZI), (0.90, YD, ZI)], [ring], UP)
    side([(0.90, YD, ZI), (0.90, YD, P1[0]), (0.862, YD, P1[0]), (0.862, YD, ZI)], UP)
    addf(bm, vm, [(0.862, YD, -1.303), (0.862, YD, P1[0]), (-0.862, YD, P1[0]), (-0.862, YD, -1.303)], UP)
    # yan levhanın çatı basamağından güverteye inen üst kenarı: iç yüz ve kenar (levha kalınlığı); gövdeyle bir ağda, seyreltmede silinmesin
    A, B, D = (xk(*T0), YR, T0[0]), (0.90, YD, B0[0]), (xk(T0[0], YD), YD, T0[0])
    Ai, Bi, Di = [(q[0] - 0.019, q[1], q[2]) for q in (A, B, D)]
    side([Ai, Bi, Di], (-1, 0, 0))
    side([A, B, Bi, Ai], (0, 1, -0.3))
    g.put(bm, None, PAINT)
    for s in both(g):
        # ön eğik levhanın çamurluk altına taşan kulağı (alt yüz) ve alt burun levhası
        n = Vector((0, 0.7403, 0.6723))
        ear = [Vector((xk(*PROF[-2]), PROF[-2][1], PROF[-2][0])), Vector((0.80, C5[1], C5[0])), Vector((xk(*C5), C5[1], C5[0]))]
        bm = bmesh.new()
        addf(bm, {}, [tuple(p - n * 0.016) for p in ear], (0, -0.7, -0.7))
        g.put(bm, None, PAINT)
        bm = bmesh.new()
        addf(bm, {}, [(0.80, C5[1], C5[0] - 0.02), (0.52, C6[1], C6[0] - 0.02), (0.44, C6[1], C6[0] - 0.02), (0.44, C5[1], C5[0] - 0.02)], (0, 0.5, -0.8))
        g.put(bm, None, PAINT)
        bm = bmesh.new()
        addf(bm, {}, [(0.80, C5[1], C5[0]), (0.80, C5[1], C5[0] - 0.02), (0.52, C6[1], C6[0] - 0.02), (0.52, C6[1], C6[0])], (1, -0.5, 0))
        g.put(bm, None, PAINT)
    bm = bmesh.new()
    addf(bm, {}, [(0.80, C5[1], C5[0]), (-0.80, C5[1], C5[0]), (-0.52, C6[1], C6[0]), (0.52, C6[1], C6[0])], (0, -0.6, 0.8))
    g.put(bm, None, PAINT)


def welds(g):
    """Levha ekleri: kaynak dikişleri (Cairns aracında yan levhanın eğik eki ve alt eki açıkça görünür)."""
    e = 0.001
    for s in both(g):
        weld(g, [on(-1.02, 1.638, e), on(-0.91, 1.04, e), on(-0.80, 0.44, e)])
        weld(g, [on(0.66, 0.68, e), on(-0.86, 0.68, e)])
        weld(g, [(xk(*C3) - 0.002, C3[1], C3[0]), (xk(*C4) - 0.002, C4[1] + 0.01, C4[0] - 0.004)], r=0.006)
        weld(g, [(xk(*T0) - 0.003, YR, T0[0]), (xk(*C3) - 0.003, YR, C3[0])])
        weld(g, [(X2, P2[1], P2[0]), (X3, P3[1], P3[0])], r=0.006)
        weld(g, [(X4, P4[1], P4[0]), (X5, P5[1], P5[0])])
    weld(g, [(X3, P3[1] + 0.001, P3[0] + 0.001), (-X3, P3[1] + 0.001, P3[0] + 0.001)])
    weld(g, [(xk(*C3), YR, C3[0]), (-xk(*C3), YR, C3[0])])
    weld(g, [(0.80, C5[1], C5[0]), (-0.80, C5[1], C5[0])], r=0.006)


# ================================================================ ön: görüş kapakları, periskoplar, farlar, çekme halatı
def vision_doors(g):
    """İki zırhlı görüş kapağı (kapalı): kalın, yuvarlak kenarlı levha; üst köşelerde iki menteşe bloğu ve aralarında boru, sağ kenarda
    cıvatalı mandal kulağı, içinde kendi menteşesiyle açılan, üst üçte biri geriye kırık küçük kapak (Cairns 2, pafta 5, kullanıcı
    görüntüsü 2)."""
    with g.at(VIS):
        for x0 in (-0.635, 0.07):
            x1 = x0 + 0.515
            q = [(x1, -.022), (x1, -.357), (x0 + .058, -.357), (x0 + .004, -.232), (x0 + .004, -.022)]
            prism(Drop(g, BACK, split=True), fillet(q, [.010, .046, .044, .040, .010], 4), 0.0, .030, 'xy', None, PAINT, bev=.007, ang=50)
            # yan mandal kulağı ve iki cıvatası: kapağın kenarıyla birleşen alçak kaş
            q = fillet([(x0 + .046, -.060), (x0 + .046, -.218), (x0 + .012, -.236), (x0 - .014, -.196), (x0 - .014, -.078), (x0 + .004, -.060)], [.006, .012, .016, .022, .016, .012], 2)
            prism(Drop(g, BACK, split=True), q, 0.0, .0345, 'xy', None, PAINT, bev=.005)
            with g.lvl(1):
                for b in (-.094, -.186):
                    nut(g, (x0 + .012, b, .0345), FWD, .017, h=.007, col=HAND)
            # menteşe blokları: kapağa yatan dil ve üstte boğum
            for (xa, xb) in ((x0 + .030, x0 + .145), (x0 + .385, x0 + .500)):
                prism(Drop(g, BACK), [(.022, -.094), (.040, -.091), (.048, -.070), (.055, -.014), (.050, .006), (.022, .006)], xa, xb, 'zy', None, PAINT, bev=.005)
                cyl(g, ((xa + xb) / 2, .000, .033), .0235, xb - xa, 'x', None, PAINT, n=16, bev=.004)
            cylp(g, (x0 + .140, -.001, .029), (x0 + .390, -.001, .029), .0195, None, PAINT, n=12)
            boxr(Drop(g, BACK), x0 + .146, x0 + .384, -.036, -.002, .0, .036, None, PAINT, lvl=1)
            # iç kapak: üst üçte biri geriye kırık levha, alt köşeleri yuvarlak
            cx, w = x0 + .300, .145
            rows = []
            for (y, dw, zf) in ((-.142, .0, .036), (-.1435, .0, .0385), (-.196, .0, .0585), (-.203, .0, .0610), (-.288, .0, .0625), (-.300, .0025, .0625), (-.309, .0085, .0615), (-.3145, .018, .0590),
                                (-.317, .026, .0530)):
                h_ = w - dw
                rows.append([(cx - h_, y, .026), (cx - h_, y, zf - .0065), (cx - h_ + .0055, y, zf), (cx + h_ - .0055, y, zf), (cx + h_, y, zf - .0065), (cx + h_, y, .026)])
            for part in (rows[:4], rows[3:6], rows[5:]):          # kırık yerinde ayrı: düz orta yüz eğik üst üçte birle yumuşatılmasın
                quad_strip(Drop(g, split=True), part, None, PAINT, out=lambda c, cx=cx: (max(0.0, c[0] - cx - .138) * 60 - max(0.0, cx - c[0] - .138) * 60, min(0.0, c[1] + .300) * 30, 1.0))
            quad_strip(g, [[(cx - w + .026, -.317, .026), (cx + w - .026, -.317, .026)], [(cx - w + .026, -.317, .053), (cx + w - .026, -.317, .053)]], None, PAINT, out=lambda c: DOWN)
            quad_strip(g, [[(cx - w, -.142, .026), (cx + w, -.142, .026)], [(cx - w, -.142, .036), (cx + w, -.142, .036)]], None, PAINT, out=lambda c: UP)
            cyl(g, (cx, -.147, .043), .0135, .172, 'x', HAND, PAINT, n=12, lvl=1)
            with g.lvl(2):
                for sx in (-1, 1):
                    cyl(g, (cx + sx * .094, -.147, .043), .0155, .014, 'x', None, PAINT, n=10)


def periscope(g, x, z, yaw):
    with g.at(Tr(x, YR + 0.012, z) @ Ry(yaw)):
        lathe(g, (0, 0, 0), 'y', [(0.105, 0.0), (0.105, 0.012), (0.098, 0.018), (0.0, 0.018)], None, PAINT, n=20)
        prism(Drop(g, DOWN, split=True), [(-0.040, 0.018), (0.042, 0.018), (0.042, 0.072), (0.030, 0.084), (-0.040, 0.076)], -0.088, 0.088, 'zy', None, PAINT)
        with g.lvl(1):
            boxr(Drop(g, BACK), -0.070, 0.070, 0.030, 0.068, 0.042, 0.0455, 0x3C474A, GLASS)
            for sx in (-1, 1):
                boxr(g, sx * 0.092 - 0.005, sx * 0.092 + 0.005, 0.018, 0.060, -0.02, 0.02, None, PAINT)
        with g.lvl(2):
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                rv(g, (0.094 * math.cos(a), 0.018, 0.094 * math.sin(a)), UP, 0.007)


def roof(g):
    # taban levhaları: sağda beşgen, solda iki periskopu birden taşıyan uzun levha (pafta 2, kullanıcı görüntüsü 5)
    slab(g, [(-0.60, 1.18), (-0.60, 1.34), (-0.50, 1.36), (-0.36, 1.36), (-0.29, 1.30), (-0.33, 1.15), (-0.50, 1.13)], [], YR, YR + 0.012, 'xz', inner=False)
    slab(g, [(0.12, 1.20), (0.13, 1.33), (0.20, 1.36), (0.58, 1.345), (0.65, 1.27), (0.64, 1.16), (0.56, 1.10), (0.42, 1.105), (0.20, 1.145)], [], YR,
         YR + 0.012, 'xz', inner=False)
    periscope(g, -0.462, 1.265, math.radians(-28))
    periscope(g, 0.235, 1.255, 0.0)
    periscope(g, 0.525, 1.225, math.radians(30))
    # ön çatıda küçük kapak ve cıvatalar
    with g.lvl(2):
        rv_line(g, (0.70, YR, 1.30), (0.78, YR, 0.90), 5, UP, 0.008)
        rv_line(g, (-0.70, YR, 1.30), (-0.70, YR, 1.10), 3, UP, 0.008)
        for zz in (0.90, 1.02):
            rv(g, (0.0, YR, zz), UP, 0.009)


def headlamp(g, x):
    y, z = 1.010, 2.135
    with g.at(Tr(x, y, z)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.090), (0.034, -0.084), (0.058, -0.052), (0.068, -0.004), (0.0705, 0.022), (0.0705, 0.034), (0.063, 0.040)],
              None, PAINT, n=24)
        lathe(g, (0, 0, 0), 'z', [(0.063, 0.036), (0.045, 0.045), (0.0, 0.050)], LENS, GLASS, n=24)
        with g.lvl(1):
            torus(g, (0, 0, 0.038), 'z', 0.066, 0.0055, HAND, PAINT, n=24, m=5)
            # üstte karartma işaret lambası: yarıklı siper
            cylp(g, (0, 0.064, -0.02), (0, 0.092, -0.02), 0.010, None, PAINT, n=8)
            lathe(g, (0, 0.106, -0.02), 'z', [(0.0, -0.045), (0.015, -0.040), (0.021, -0.015), (0.0235, 0.018), (0.0235, 0.026), (0.019, 0.029)], None, PAINT, n=14)
            cyl(g, (0, 0.106, 0.004), 0.0195, 0.005, 'z', 0x5F6764, GLASS, n=14)
            boxr(g, -.021, .021, .1045, .1135, .004, .0115, None, PAINT)
            # kablo rakoru
            tube(g, [(0.0, -0.02, -0.088), (0.01, -0.06, -0.10), (0.012, -0.12, -0.06)], 0.006, BLACK_C, RUBBER, n=6)
        # soket (dik boru) ve pabucu
        cylp(g, (0, -0.055, -0.008), (0, -0.185, 0.045), 0.033, None, PAINT, n=16)
        with g.lvl(1):
            cylp(g, (0, -0.066, -0.0035), (0, -0.082, 0.003), 0.037, None, PAINT, n=16)
            lathe(g, (0, -0.186, 0.046), (0, -1, 0.35), [(0.031, 0.0), (0.046, 0.004), (0.046, 0.022), (0.0, 0.022)], None, PAINT, n=16)
    # koruma çemberi: yassı lama, aşağıda enine çubuğa bağlı (pafta 5)
    zb = 2.225
    pts = [(-0.052, .800), (-0.062, .850), (-0.090, .930), (-0.103, 1.010), (-0.098, 1.085), (-0.072, 1.150), (-0.035, 1.184), (0.0, 1.193)]
    pts += [(-a, b) for (a, b) in reversed(pts[:-1])]
    pts = smooth3([(a, b, 0) for (a, b) in pts], 2)
    strap(g, [(x + p[0], p[1], zb - 0.10 * (p[1] - 0.80)) for p in pts], w=0.034, t=0.0048, col=HAND, cls=PAINT, lvl=0, W=(0, 0, 1))
    with g.lvl(1):
        cylp(g, (x - 0.095, 0.808, zb - 0.008), (x + 0.095, 0.808, zb - 0.008), 0.010, None, PAINT, n=8)
        for sx in (-1, 1):
            boxr(g, x + sx * 0.052 - 0.013, x + sx * 0.052 + 0.013, 0.775, 0.826, 2.180, zb - 0.010, None, PAINT, bev=.004)
            nut(g, (x + sx * .064, .860, zb - .006), (sx, 0, 0), .016, h=.009, lvl=2)
        cylp(g, (x - 0.10, 1.045, 2.105), (x + 0.10, 1.045, 2.105), 0.006, None, PAINT, n=6, lvl=2)
        # farın iç yanındaki kapaklı priz (pafta 5)
        s = 1 if x < 0 else -1
        with g.at(GLA @ Tr(x + s * 0.137, ys(1.01), 0)):
            prism(Drop(g, BACK), rrect(-.024, -.052, .024, .052, .012, 3), 0.0, .034, 'xy', None, PAINT, bev=.005)
            cyl(g, (0, .050, .017), .008, .054, 'x', STEEL_C, STEEL, n=6, lvl=2)
            boxr(Drop(g, BACK), -.007, .007, -.060, -.036, .010, .040, HAND, PAINT, lvl=2)


def smooth3(pts, sub=4):
    """Noktalardan geçen Catmull-Rom eğrisi."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(sub):
            t = k / sub
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return [tuple(p) for p in out]


FF, RF = [[(a, b) for (a, b, _) in smooth3([(z, y, 0.0) for (z, y) in Q], 2)] for Q in (FF, RF)]      # çamurluk yayları sıklaştırılır


def front(g):
    for x in (-0.460, 0.465):
        headlamp(g, x)
    # çekme halatı: iki kat kol yukarıdan dolanır, dış kolun uçları soketle kilitlere, iç kol burun boyunca kapanır
    h = 0.0145
    mid = [(-.606, .930), (-.606, .985), (-.603, 1.06), (-.600, 1.19), (-.590, 1.285), (-.553, 1.336), (-.47, 1.353), (-.25, 1.349), (0, 1.337), (.25, 1.315), (.42, 1.297), (.503, 1.264),
           (.545, 1.20), (.572, 1.10), (.592, .99), (.606, .930)]
    ln = [tuple(p) for p in smooth3([(x, ys(y)) for (x, y) in mid], 5)]
    A, B = offset2(ln, .0125), offset2(ln, -.0125)
    A[0], A[-1] = (-.606, A[0][1]), (.606, A[-1][1])
    tube(g, [tuple(GLA @ Vector((x, s, h))) for (x, s) in A], .0108, WIRE, ROPE, n=8, caps=True)
    low = [(0, .803), (-.12, .796), (-.33, .787), (-.46, .781), (-.535, .796), (-.572, .850)]
    lr = [tuple(p) for p in smooth3([(x, ys(y)) for (x, y) in low] + [B[0]], 3)][:-1]
    ll = [tuple(p) for p in smooth3([(-x, ys(y)) for (x, y) in low] + [B[-1]], 3)][:-1]
    tube(g, [tuple(GLA @ Vector((x, s, h))) for (x, s) in lr + B + ll[::-1]], .0108, WIRE, ROPE, n=8, caps=False)
    rope_clamp(g, GLA @ Tr(-.566, ys(1.322), 0) @ Rz(math.radians(-45)), False)
    rope_clamp(g, GLA @ Tr(.503, ys(1.264), 0) @ Rz(math.radians(222)), True)
    small_hook(g, GLA @ Tr(0, ys(1.215), 0))
    small_hook(g, GLA @ Tr(.285, ys(1.205), 0) @ Rz(math.radians(-14)))
    with g.at(GLA):
        with g.lvl(1):
            # alt orta halat klipsi
            yc = ys(.803)
            strap(g, [(0, yc - .030, .004), (0, yc - .016, .012), (0, yc - .010, .026), (0, yc + .010, .026), (0, yc + .016, .012), (0, yc + .030, .004)], w=.034, t=.005, col=HAND,
                  cls=PAINT, lvl=1, W=(1, 0, 0))
        with g.lvl(2):
            for (x, y) in ((-0.34, 1.30), (0.34, 1.245), (-0.30, 0.90), (0.30, 0.90), (-.10, .86), (.10, .86)):
                rv(g, (x, ys(y), 0), FWD, 0.010)
    # burun: çeki mapaları; U kilitler yukarı, eğik levhanın üstüne yatar ve halat gözünü tutar (pafta 5, kullanıcı görüntüsü 2)
    dv, nv = Vector((0, .6723, -.7403)), Vector((0, .7403, .6723))
    for s in both(g):
        x = 0.606
        prism(g, [(2.215, .805), (2.262, .752), (2.296, .704), (2.330, .714), (2.346, .752), (2.328, .788), (2.262, .830)], x - 0.024, x + 0.024, 'zy', None, PAINT, bev=0.006)
        with g.at(FR(Vector((x, .752, 2.318)), (1, 0, 0), dv, nv)):
            tube(g, smooth3([(.043, 0, 0), (.046, .045, -.003), (.037, .092, -.007), (0, .112, -.009), (-.037, .092, -.007), (-.046, .045, -.003), (-.043, 0, 0)], 2), .0128, STEEL_C, STEEL,
                 n=8, caps=False)
            for sx in (-1, 1):
                cyl(g, (sx * .043, 0, 0), .023, .028, 'x', STEEL_C, STEEL, n=14, bev=.003)
            cyl(g, (0, 0, 0), .0135, .126, 'x', STEEL_C, STEEL, n=8)
            with g.lvl(1):
                cyl(g, (.066, 0, 0), .021, .015, 'x', STEEL_C, STEEL, n=6)
                cyl(g, (-.064, 0, 0), .019, .009, 'x', STEEL_C, STEEL, n=12)
            # halat gözü ve soketi
            tube(g, [(0, .137 + .046 * math.cos(2 * math.pi * k / 12), -.001 + .023 * math.sin(2 * math.pi * k / 12)) for k in range(13)], .0088, WIRE, ROPE, n=6, caps=False)
            lathe(g, (0, .176, -.004), 'y', [(.0, .0), (.012, .001), (.0175, .008), (.0175, .062), (.013, .092), (.0, .093)], STEEL_C, STEEL, n=10)


# ================================================================ çamurluklar
def _norms(prof, c):
    """Profilin her noktasında dışa (tekerlek merkezinden) birim normal."""
    out = []
    for i in range(len(prof)):
        a, b = Vector(prof[max(0, i - 1)]), Vector(prof[min(len(prof) - 1, i + 1)])
        d = (b - a).normalized()
        n = Vector((-d.y, d.x))
        if n.dot(Vector(prof[i]) - Vector(c)) < 0:
            n = -n
        out.append(n)
    return out


def gx(z):
    """Ön çamurluğun iç kenarı (ön eğik levhanın üstünde)."""
    if z < 1.5495:
        return None
    for (z0, x0), (z1, x1) in (((1.55, .722), (1.80, .650)), ((1.80, .650), (2.02, .655)), ((2.02, .655), (2.30, .672))):
        if z <= z1:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return .672


def fender_shell(g, prof, c, xi):
    N = _norms(prof, c)
    rows = []
    for (p, n) in zip(prof, N):
        x0 = xi(p[0], p[1])
        r = []
        for (x, dn) in ((x0, 0.0), ((x0 + 1.29) / 2, 0.0), (1.300, 0.0), (1.326, -0.007), (1.342, -0.022), (1.346, -0.056)):
            r.append((x, p[1] + n.y * dn, p[0] + n.x * dn))
        rows.append(r)

    def ctr(q):
        return (0.92, c[1], c[0])
    quad_strip(g, rows, None, PAINT, out=lambda q: Vector(q) - Vector(ctr(q)))
    t = 0.0045
    inn = []
    for (r, n) in zip(rows, N):
        rr = []
        for j, q in enumerate(r):
            if j < 3:
                rr.append((q[0], q[1] - n.y * t, q[2] - n.x * t))
            elif j == 3:
                rr.append((q[0] - 0.002, q[1] - n.y * t, q[2] - n.x * t))
            else:
                rr.append((q[0] - t, q[1], q[2]))
        inn.append(rr)
    quad_strip(g, inn, None, PAINT, out=lambda q: Vector(ctr(q)) - Vector(q))
    # dış dudağın alt kenarı
    quad_strip(g, [[rows[i][5], inn[i][5]] for i in range(len(rows))], None, PAINT, out=lambda q: Vector(ctr(q)) - Vector(q), lvl=1)


def staple_on(g, prof, c, x, z, along_x=True, lvl=2):
    """Çamurluğun üstünde z'de kayış köprüsü."""
    y, n = fend_at(prof, c, z)
    ex = Vector((1, 0, 0))
    ez = Vector((0, n.y, n.x))
    ey = ez.cross(ex)
    M = FR((x, y, z), ex, ey, ez) if along_x else FR((x, y, z), ey, -ex, ez)
    loop_staple(g, M, lvl=lvl)


def fend_at(prof, c, z):
    N = _norms(prof, c)
    for i in range(len(prof) - 1):
        (z0, y0), (z1, y1) = prof[i], prof[i + 1]
        if min(z0, z1) <= z <= max(z0, z1):
            t = (z - z0) / (z1 - z0)
            return y0 + (y1 - y0) * t, N[i].lerp(N[i + 1], t).normalized()
    i = 0 if abs(prof[0][0] - z) < abs(prof[-1][0] - z) else -1
    return prof[i][1], N[i]


def lip_bar(g, outer, inner, x0, x1, lvl=0):
    """Çamurluk kenarındaki bükük lama: dış ve iç yüz ayrı şerit (kapalı ince çubuk seyreltmede yarısını yitiriyordu); dar kenarlar yalnız yakında."""
    S = Drop(g, split=True)
    c = (sum(p[0] for p in outer + inner) / 6, sum(p[1] for p in outer + inner) / 6)
    for (line, lv) in ((outer, lvl), (inner, max(1, lvl))):
        def out(q, line=line):
            a, b = min(((line[i], line[i + 1]) for i in range(2)), key=lambda e: abs((e[0][0] + e[1][0]) / 2 - q[2]) + abs((e[0][1] + e[1][1]) / 2 - q[1]))
            n = Vector((0, b[0] - a[0], a[1] - b[1]))
            o = inner if line is outer else outer
            m = Vector((0, (a[1] + b[1]) / 2 - sum(p[1] for p in o) / 3, (a[0] + b[0]) / 2 - sum(p[0] for p in o) / 3))
            return n if n.dot(m) > 0 else -n
        quad_strip(S, [[(x, y, z) for (z, y) in line] for x in (x0, x1)], None, PAINT, out=out, lvl=lv)
    with g.lvl(2):
        o2, i2 = outer, inner[::-1]
        for (a, b) in ((o2[0], i2[0]), (o2[2], i2[2])):
            quad_strip(g, [[(x0, a[1], a[0]), (x1, a[1], a[0])], [(x0, b[1], b[0]), (x1, b[1], b[0])]], None, PAINT, out=lambda q, a=a: (0, a[1] - c[1], a[0] - c[0]))
        for (x, d) in ((x0, -1), (x1, 1)):
            quad_strip(g, [[(x, a[1], a[0]), (x, b[1], b[0])] for (a, b) in zip(o2, i2)], None, PAINT, out=lambda q, d=d: (d, 0, 0))


def fenders(g):
    cf, cr = (ZF, WY), (ZRA, WY)
    for s in both(g):
        fender_shell(g, FF, cf, lambda z, y: gx(z) if z >= 1.5495 else hull_x(z, y) - 0.003)
        fender_shell(g, RF, cr, lambda z, y: hull_x(z, y) - 0.003)
        # ön çamurluğun iç eteği: çamurluk kenarından ön eğik levhaya iner
        rows, rows2 = [], []
        for (z, y) in FF[:13]:
            x = gx(z)
            yg = C4[1] - (z - C4[0]) * 0.9081
            rows.append([(x, y, z), (x - 0.004, (y + yg) / 2, z + 0.004), (x - 0.016, min(y, yg), z + 0.008)])
            rows2.append([(x + 0.0045, y - 0.004, z), (x + 0.0005, (y + yg) / 2, z), (x - 0.0115, min(y, yg), z)])
        quad_strip(g, rows, None, PAINT, out=lambda q: (-1, 0.2, 0))
        quad_strip(g, rows2, None, PAINT, out=lambda q: (1, -0.2, 0))
        # ön kenar: cıvatalı yassı demir ve arkasındaki dudak
        y, z = FF[0][1], FF[0][0]
        lip_bar(g, [(z - 0.006, y + 0.006), (z + 0.018, y - 0.012), (z + 0.022, y - 0.070)], [(z + 0.012, y - 0.072), (z + 0.006, y - 0.020), (z - 0.012, y - 0.006)], 0.655, 1.356)
        with g.lvl(2):
            n = _norms(FF, cf)[0]
            for k in range(9):
                x = 0.70 + 0.078 * k
                rv(g, (x, y + 0.022 + n.y * 0.001, z - 0.021 + n.x * 0.001), (0, n.y, n.x), 0.0085)
        # çamurluğu burun levhasına bağlayan köşebent payanda
        with g.lvl(1):
            cylp(g, (0.78, 0.735, 2.245), (1.10, 0.868, 2.240), 0.012, None, PAINT, n=7)
            # kayış köprüleri ve far fişi yuvası (asma kilit biçimli kapak)
            zf = 1.93
            yf, nf = fend_at(FF, cf, zf)
            with g.at(FR((1.075, yf, zf), (1, 0, 0), Vector((0, nf.y, nf.x)).cross(Vector((1, 0, 0))), (0, nf.y, nf.x))):
                boxr(Drop(g, BACK), -0.036, 0.036, -0.030, 0.034, 0.0, 0.010, None, PAINT)
                boxr(g, -0.030, 0.030, -0.036, -0.030, 0.0, 0.030, None, PAINT)
                tube(g, [(-0.024, 0.030, 0.006), (-0.024, 0.060, 0.016), (0.0, 0.074, 0.020), (0.024, 0.060, 0.016), (0.024, 0.030, 0.006)], 0.0045, STEEL_C, STEEL, n=6)
        for (x, z_) in ((0.876, 1.93), (1.22, 1.93), (0.90, 1.52), (1.20, 1.52)):
            staple_on(g, FF, cf, x, z_, along_x=False)
        for (x, z_) in ((0.95, -1.12), (1.24, -1.12), (0.92, -1.48), (1.25, -1.48), (0.86, -1.86), (1.25, -1.86), (0.80, -2.18), (1.25, -2.18)):
            staple_on(g, RF, cr, x, z_, along_x=False)
        # çamurluk kenarında yan levhaya cıvatalar (ince flanş)
        with g.lvl(2):
            for z_ in (1.40, 1.26, 1.12, 0.98, 0.84):
                yf, nf = fend_at(FF, cf, z_)
                with g.at(SM(z_, yf + 0.014)):
                    rv(g, (0, 0, 0), FWD, 0.009)
            for z_ in (-1.0, -1.18, -1.36, -1.56, -1.76, -1.96, -2.14):
                yf, nf = fend_at(RF, cr, z_)
                with g.at(SM(z_, yf + 0.014)):
                    rv(g, (0, 0, 0), FWD, 0.009)
        # arka çamurluğun arka kenarında lama
        y, z = RF[-1][1], RF[-1][0]
        n = _norms(RF, cr)[-1]
        lip_bar(g, [(z - 0.002, y + 0.030), (z - 0.012, y - 0.002), (z - 0.004, y - 0.030)], [(z + 0.004, y - 0.030), (z - 0.004, y - 0.002), (z + 0.006, y + 0.028)], 0.66, 1.34, lvl=1)


# ================================================================ tekerlekler
def tyre(g):
    """14.00-20 lastik (yerel: mil x, dış yüz +x): gövde, enine kalın dişler (iki yarı yarım adım kaymış, iç uçları yuvarlak
    oluklu), yanakta iki kordon."""
    prof = [(.300, -.132), (.335, -.166), (.39, -.184), (.45, -.188), (.51, -.182), (.553, -.168), (.580, -.146), (.592, -.115), (.595, -.02), (.595, .02),
            (.592, .115), (.580, .146), (.553, .168), (.51, .182), (.490, .1855), (.474, .1925), (.458, .1876), (.42, .1868), (.39, .184), (.369, .1775), (.355, .1795),
            (.341, .1690), (.325, .160), (.300, .132), (.296, 0.0)]
    lathe(g, (0, 0, 0), 'x', prof, RUBBER_C, RUBBER, n=44, closed=True, lvl=0)
    NL = 30
    secs = [(.0, .588, .617, 1.0), (.017, .588, .617, .90), (.032, .588, .617, .72), (.052, .588, .617, .62), (.118, .585, .615, .60), (.150, .570, .600, .58),
            (.172, .542, .567, .54), (.1855, .505, .520, .44)]
    bm = bmesh.new()
    for half in (1, -1):
        for k in range(NL):
            th0 = 2 * math.pi * (k + (0.5 if half > 0 else 0.0)) / NL
            rings = []
            for (t, rb, rt, wf) in secs:
                w = wf * math.pi / NL
                q = []
                for (r_, sg) in ((rb, -1), (rt, -1), (rt, 1), (rb, 1)):
                    a = th0 + sg * w
                    q.append(bm.verts.new((half * t, r_ * math.sin(a), r_ * math.cos(a))))
                rings.append(q)
            for i in range(len(rings) - 1):
                A, B = rings[i], rings[i + 1]
                for j in range(3):
                    f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
                    f.normal_update()
                    cc = f.calc_center_median()
                    if j == 1:
                        d = Vector((half * 0.5 if i > 3 else 0.0, cc.y, cc.z))
                    else:
                        a = th0
                        tang = Vector((0, math.cos(a), -math.sin(a)))
                        d = tang * (-1 if j == 0 else 1)
                    if f.normal.dot(d) < 0:
                        f.normal_flip()
            f = bm.faces.new(rings[-1])
            f.normal_update()
            if f.normal.x * half < 0:
                f.normal_flip()
    g.put(bm, RUBBER_C, RUBBER, lvl=1)


def road_wheel(g, front):
    # jant: dış kenar, kelepçe halkasının oturduğu düz yüz, derz, iç disk
    lathe(g, (0, 0, 0), 'x', [(.297, .118), (.309, .136), (.308, .149), (.298, .150), (.289, .134), (.277, .112), (.266, .104), (.211, .104), (.205, .098),
                              (.203, .072), (.193, .072), (.190, .098), (.182, .110), (.108, .116), (.0, .116)], None, PAINT, n=40)
    for k in range(18):
        a = 2 * math.pi * (k + 0.5) / 18
        nut(g, (.104, .237 * math.sin(a), .237 * math.cos(a)), LEFT, .026, h=.016, washer=False, lvl=1)
    for k in range(10):
        a = 2 * math.pi * k / 10
        nut(g, (.1125, .147 * math.sin(a), .147 * math.cos(a)), LEFT, .034, h=.024, washer=True, lvl=1)
    if front:
        lathe(g, (0, 0, 0), 'x', [(.112, .112), (.106, .122), (.101, .160), (.096, .168), (.060, .170), (.056, .184), (.050, .188), (.0, .188)], None, PAINT, n=24)
        with g.lvl(2):
            nut_ring(g, (.1685, 0, 0), LEFT, .079, 8, .017)
            for k in range(6):
                a = 2 * math.pi * k / 6
                rv(g, (.188, .037 * math.sin(a), .037 * math.cos(a)), LEFT, .008)
    else:
        lathe(g, (0, 0, 0), 'x', [(.118, .112), (.113, .124), (.110, .150), (.118, .154), (.118, .166), (.112, .170), (.070, .172), (.062, .180), (.0, .182)],
              None, PAINT, n=24)
        with g.lvl(1):
            boxr(Drop(g, RIGHT), .182, .190, -.052, .052, -.011, .011, None, PAINT)
        with g.lvl(2):
            nut_ring(g, (.1705, 0, 0), LEFT, .094, 10, .017)
    # iç yan: jantın içi, fren kampanası
    lathe(g, (0, 0, 0), 'x', [(.297, -.118), (.306, -.140), (.296, -.146), (.270, -.120), (.255, -.02), (.0, -.02)], None, PAINT, n=28, lvl=1)
    lathe(Drop(g, LEFT), (0, 0, 0), 'x', [(.215, -.02), (.215, -.165), (.200, -.180), (.0, -.180)], CHAS, PAINT, n=24, lvl=1)


def wheels(g):
    for (z, fr) in ((ZF, True), (ZRA, False)):
        for s in both(g):
            with g.at(Tr(WX, WY, z)):
                tyre(Flat(g, -WY + .0006))
                road_wheel(g, fr)


# ================================================================ akslar, yaylar, alt takım
def leaf(g, x, zc, half, y_end, y_mid, n, w, th):
    for i in range(n):
        f = 1.0 - i * 0.78 / (n - 1)
        pts = []
        for k in range(9):
            u = -1 + k / 4
            zz = u * f
            pts.append((x, y_mid + (y_end - y_mid) * zz * zz - i * th, zc + zz * half))
        sweep(g, pts, [(-w / 2, -th / 2 + .0006), (w / 2, -th / 2 + .0006), (w / 2, th / 2 - .0006), (-w / 2, th / 2 - .0006)], CHAS, PAINT, lvl=0 if i in (0, n - 1) else 1)


def chassis(g):
    XS = 0.700
    for (za, fr) in ((ZF, True), (ZRA, False)):
        # aks kovanı ve diferansiyel karnı (gövdenin altına taşar)
        cyl(g, (0, WY, za), 0.062, 1.80, 'x', CHAS, PAINT, n=16)
        lathe(g, (-0.05 if fr else 0.0, 0.560, za), 'x', [(.075, -.36), (.105, -.24), (.165, -.10), (.178, 0), (.165, .10), (.105, .24), (.075, .36)], CHAS, PAINT, n=20)
        with g.lvl(1):
            lathe(g, (-0.05 if fr else 0.0, 0.560, za + 0.10), 'z', [(.120, 0.0), (.120, .05), (.085, .085), (.045, .13), (.045, .19), (0, .19)], CHAS, PAINT, n=16)
        for s in both(g):
            lathe(g, (0, WY, za), 'x', [(.062, .74), (.085, .76), (.085, .79), (.105, .81), (.118, .85), (.110, .90), (.085, .93), (.085, .96)], CHAS, PAINT, n=20)
            with g.lvl(1):
                nut_ring(g, (.79, WY, za), LEFT, .100, 8, .018, col=CHAS)
            # yaprak yay (aksın altında), U cıvataları ve altlık
            with g.lvl(2):
                leaf(g, XS, za, 0.64, 0.553, 0.515, 8, .089, .0115)
                boxr(g, XS - .062, XS + .062, .405, .424, za - .075, za + .075, CHAS, PAINT)
                for dz in (-.052, .052):
                    tube(g, [(XS - .053, .385, za + dz), (XS - .053, .60, za + dz), (XS - .034, .650, za + dz), (XS + .034, .650, za + dz), (XS + .053, .60, za + dz),
                             (XS + .053, .385, za + dz)], .009, CHAS, PAINT, n=7)
                    for dx in (-.053, .053):
                        nut(g, (XS + dx, .405, za + dz), DOWN, .024, h=.02, col=CHAS, lvl=2)
                for dz in (-.36, .36):
                    boxr(g, XS - .052, XS + .052, .468, .548, za + dz - .016, za + dz + .016, CHAS, PAINT)
            # askılar: iki uçta gövde yanına cıvatalı dökme kulak, göz ve pim
            for dz in (.655, -.655):
                zz = za + dz
                xh = hull_x(zz, .56) if zz > -2.3 else 0.61
                prism(g, [(zz - .062, .640), (zz + .062, .640), (zz + .050, .540), (zz + .030, .512), (zz - .030, .512), (zz - .050, .540)], min(xh - .01, .665), .748, 'zy', CHAS,
                      PAINT, bev=.006)
                cyl(g, (XS + .006, .552, zz), .036, .136, 'x', CHAS, PAINT, n=14)
                with g.lvl(1):
                    cyl(g, (XS + .080, .552, zz), .019, .020, 'x', STEEL_C, STEEL, n=6)
            # amortisör kolu
            with g.lvl(2):
                boxr(g, hull_x(za + .30, .72) - .01, .735, .665, .765, za + .235, za + .355, CHAS, PAINT, bev=.008)
                cyl(g, (.742, .715, za + .295), .036, .03, 'x', CHAS, PAINT, n=12)
                tube(g, [(.752, .715, za + .295), (.760, .690, za + .18), (.762, .665, za + .10)], .012, CHAS, PAINT, n=7)
                cylp(g, (.762, .665, za + .10), (.762, .50, za + .075), .009, CHAS, PAINT, n=7)
    # direksiyon rotu (ön aksın gerisinde) ve şaft
    with g.lvl(1):
        cylp(g, (-.80, .52, ZF - .17), (.80, .52, ZF - .17), .017, CHAS, PAINT, n=8)
        for s in both(g):
            cylp(g, (.80, .52, ZF - .17), (.86, .57, ZF - .04), .017, CHAS, PAINT, n=8)
    cylp(g, (-.05, .50, ZF - .16), (-.02, .425, .60), .036, CHAS, PAINT, n=10)
    cylp(g, (0, .52, ZRA + .28), (-.02, .425, -.70), .036, CHAS, PAINT, n=10)
    # karın: servis kapakları
    with g.lvl(1):
        slab(g, [(-.30, -.55), (.30, -.55), (.30, .10), (-.30, .10)], [], YB, YB - .010, 'xz', inner=False)
        slab(g, [(-.22, .70), (.22, .70), (.22, 1.05), (-.22, 1.05)], [], YB, YB - .010, 'xz', inner=False)


# ================================================================ yanlar: kapı, yedek depo, istif kutusu
def side_door(g):
    """Yan kapı (iki yanda aynı): yuvarlak kesitli kabartma çerçeve, önde iki menteşe, arkada mandal."""
    z0, y0 = 0.45, 1.16
    D = [(.616, 1.486), (.252, 1.486), (.198, 1.43), (.198, .88), (.252, .833), (.57, .833), (.70, .969), (.706, 1.341)]
    with g.at(SM(z0, y0)):
        q = [((z - z0), (y - y0) * 1.0263) for (z, y) in D]
        rows = []
        for (d, h_, r) in ((.000, .000, .034), (.004, .014, .033), (.013, .0225, .031), (.030, .0225, .027), (.040, .014, .024), (.045, .0045, .022)):
            rows.append([(a, b, h_) for (a, b) in fillet(inset(q, d), [r] * 8, 3)])
        quad_strip(g, rows, None, PAINT, closed=True, out=lambda c: (0, 0, 1))
        slab(g, fillet(inset(q, 0.045), [.022] * 8, 3), [], 0.0, 0.0045, 'xy', inner=False, edges=False)
        for y in (1.292, 1.030):
            b = (y - y0) * 1.0263
            a = .706 - z0
            boxr(Drop(g, BACK), a - .150, a - .010, b - .046, b + .046, .0045, .030, None, PAINT, bev=.007)
            boxr(Drop(g, BACK), a + .014, a + .052, b - .040, b + .040, 0.0, .026, None, PAINT, bev=.005)
            cyl(g, (a + .002, b, .024), .0205, .092, 'y', None, PAINT, n=14, bev=.003)
            with g.lvl(2):
                for (da, db) in ((-.128, -.026), (-.128, .026), (-.068, -.026), (-.068, .026)):
                    rv(g, (a + da, b + db, .030), FWD, .0085)
                cyl(g, (a + .002, b + .052, .024), .011, .014, 'y', STEEL_C, STEEL, n=6)
        # iki menteşeyi bağlayan ince pim çubuğu
        cylp(g, (.706 - z0 + .002, (1.030 - y0) * 1.0263, .024), (.706 - z0 + .002, (1.292 - y0) * 1.0263, .024), .0075, STEEL_C, STEEL, n=7, lvl=1)
        # arka alt köşede kapı mandalı (pafta 3, Cairns 4) ve önde alttaki cıvatalı pabuç
        with g.lvl(1):
            a, b = .200 - z0, (.958 - y0) * 1.0263
            boxr(Drop(g, BACK), a - .066, a - .012, b - .020, b + .020, 0.0, .020, None, PAINT, bev=.004)
            boxr(g, a - .030, a + .050, b - .008, b + .008, .022, .031, HAND, PAINT, bev=.003)
            cyl(g, (a - .040, b, .022), .013, .010, 'z', STEEL_C, STEEL, n=8)
            a, b = .625 - z0, (.795 - y0) * 1.0263
            boxr(Drop(g, BACK), a - .045, a + .045, b - .018, b + .018, 0.0, .012, None, PAINT)
            for da in (-.026, .026):
                nut(g, (a + da, b, .012), FWD, .018, lvl=2)


DX, DY, DR = 1.088, 1.255, 0.230      # atılabilir yedek yakıt deposu


def dpt(a, r=DR, z=0.0):
    a = math.radians(a)
    return (DX + r * math.cos(a), DY + r * math.sin(a), z)


class DropIn(Drop):
    """Deponun çevresini saran kuşak ve levhaların deponun eksenine bakan yüzlerini atar (hiç görünmez; kapalı ince levha seyreltmede
    bütünüyle siliniyor)."""

    def put(self, bm, *a, **k):
        bm.normal_update()

        def inner(f):
            q = f.calc_center_median()
            return f.normal.dot(Vector((DX - q.x, DY - q.y, 0)).normalized()) > .9
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if inner(f)], context='FACES')
        self._g.put(bm, *a, **k)


# Kuşakların z aralığı ve yarı eni (boya kancası altlarını kuşak renginde boyar: orta ve uzak görünüşte kuşak yalnız boyadır)
STRAPS = [((za + zb) / 2, (zb - za) / 2 - .006) for (za, zb) in ((-.232, -.102), (-.582, -.462))]


def drum(g):
    """Atılabilir yedek yakıt deposu (pafta 2, 3; kullanıcı görüntüleri 1, 3): kıvrık ağızlı varil, iki çember, dolum kapağı, iki
    kuşak, ağır toka levhası ve gergi; arka altta musluk ve gövdeye giden boru."""
    r = DR
    prof = [(r - .024, -.738), (r - .016, -.756), (r + .003, -.757), (r + .007, -.750), (r + .004, -.741), (r, -.736), (r, -.646), (r + .008, -.634),
            (r + .008, -.626), (r, -.614), (r, -.076), (r + .008, -.064), (r + .008, -.056), (r, -.044), (r, .125), (r + .004, .130), (r + .007, .139), (r + .003, .146), (r - .016, .145),
            (r - .024, .127)]
    lathe(g, (DX, DY, 0), 'z', prof, None, PAINT, n=40)
    for (z, d) in ((-.738, BACK), (.127, FWD)):
        quad = bmesh.new()
        f = quad.faces.new([quad.verts.new((DX + (r - .017) * math.cos(math.pi * k / 10), DY + (r - .017) * math.sin(math.pi * k / 10), z)) for k in range(20)])
        f.normal_update()
        if f.normal.dot(Vector(d)) < 0:
            f.normal_flip()
        g.put(quad, None, PAINT)
    # dolum kapağı: cıvatalı taban halkası, üç kademeli tırtıllı kapak
    lathe(g, (DX, DY + r - .005, -.337), 'y', [(.066, 0.0), (.066, .010), (.050, .013), (.050, .020), (.054, .022), (.054, .030), (.049, .032), (.049, .038), (.054, .040), (.054, .048), (.046, .053),
                                               (.0, .054)], None, PAINT, n=20)
    with g.lvl(2):
        for k in range(8):
            a = 2 * math.pi * k / 8
            rv(g, (DX + .058 * math.cos(a), DY + r + .005, -.337 + .058 * math.sin(a)), UP, .006)
        box(g, (DX, DY + r + .054, -.337), (.070, .012, .012), HAND, PAINT, bev=.003)
    with g.lvl(1):
        # arka altta musluk: rakor, dirsek, aşağı inen boru ve depo altından gövdeye giden kol (Cairns 4, pafta 3)
        x, y = DX - .030, DY - .150
        cyl(g, (x, y, -.765), .023, .044, 'z', None, PAINT, n=12)
        cyl(g, (x, y, -.792), .030, .012, 'z', BRASS_C, BRASS, n=6)
        tube(g, smooth3([(x, y, -.796), (x, y, -.826), (x, y - .020, -.846), (x, y - .110, -.850), (x - .010, y - .130, -.838), (x - .06, y - .134, -.79), (x - .10, y - .134, -.700)], 2), .0125, None, PAINT,
             n=8)
        lever(g, (x, y + .022, -.780), (x + .055, y + .030, -.812), .0055, knob=.011, col=STEEL_C, cls=STEEL)
    # iki kuşak: deponun üstünden dolanıp arkada gövdeye, önde toka levhasına; levhadan aşağı gergi çubuğu
    for (zc, w2) in STRAPS:
        lathe(DropIn(g), (DX, DY, 0), 'z', [(r + .0012, zc - w2), (r + .008, zc - w2), (r + .008, zc + w2), (r + .0012, zc + w2)], DSTRAP, CANVAS, n=18, closed=True, a0=math.radians(-5),
              a1=math.radians(172), lvl=2)
        with g.lvl(2):
            # kuşak kenarındaki dikişli kıvrım: ince iki şerit
            for sg in (-1, 1):
                lathe(g, (DX, DY, 0), 'z', [(r + .008, zc + sg * (w2 - .004) - .004), (r + .0096, zc + sg * (w2 - .004) - .004), (r + .0096, zc + sg * (w2 - .004) + .004),
                                            (r + .008, zc + sg * (w2 - .004) + .004)], 0x4A4438, CANVAS, n=16, closed=True, a0=math.radians(-3), a1=math.radians(150))
        # toka levhası (perçinli), altta kıvrım
        lathe(DropIn(g), (DX, DY, 0), 'z', [(r + .006, zc - w2 - .005), (r + .013, zc - w2 - .005), (r + .013, zc + w2 + .005), (r + .006, zc + w2 + .005)], HAND, PAINT, n=4, closed=True,
              a0=math.radians(-33), a1=math.radians(-3))
        p = dpt(-33, r + .011, zc)
        cyl(g, p, .0075, 2 * w2 + .010, 'z', HAND, PAINT, n=8, lvl=1)
        with g.lvl(2):
            for (a, dz) in ((-8, -.040), (-8, .0), (-8, .040), (-18, -.022), (-18, .022)):
                p = dpt(a, r + .013, zc + dz)
                rv(g, p, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), .0085, STEEL_C, STEEL)
        # gergi: çatal, ince çubuk, gergi kovanı, eyere geçen ucu
        p0, p1 = Vector(dpt(-33, r + .016, zc)), Vector((1.250, .982, zc))
        cylp(g, p0, p1, .0070, STEEL_C, STEEL, n=7)
        with g.lvl(1):
            for dz in (-.012, .012):
                cylp(g, p0 + Vector((-.004, .016, dz)), p0 + Vector((.003, -.022, dz)), .0050, STEEL_C, STEEL, n=6)
            cylp(g, p0.lerp(p1, .34), p0.lerp(p1, .80), .0125, STEEL_C, STEEL, n=8)
            cylp(g, p0.lerp(p1, .82), p0.lerp(p1, .90), .0140, STEEL_C, STEEL, n=6)
            cyl(g, tuple(p1), .011, .070, 'z', STEEL_C, STEEL, n=8)


def saddles(g):
    """Depo eyerleri (Cairns 4): gövdeye cıvatalı pres sac; üstü deponun yayına uyan oluk, uca doğru daralır; alt kenarları dışa
    kıvrık, ucunda gergi çubuğunun girdiği çentik."""
    R = DR + .006
    for (za, zb) in ((-.232, -.102), (-.582, -.462)):
        zc = (za + zb) / 2
        xt0, xl0, xe = on(0, 1.205)[0], on(0, .905)[0], 1.268
        arc = [(DX + R * math.cos(math.radians(a)), DY + R * math.sin(math.radians(a))) for a in range(-164, -59, 9)]
        top = [(xt0 - .004, 1.212)] + arc + [(1.232, 1.022), (xe, 1.000)]
        st = []
        for (x, y) in top:
            t = max(0.0, (x - xt0) / (xe - xt0))
            w = .073 + (.049 - .073) * t
            xl = xl0 - .004 + (xe - xl0) * t
            yl = .905 + (.955 - .905) * t
            lip = .034 * (1 - .25 * t)
            st.append((x, y, xl, yl, w, lip))
        A = [[(xl, yl, zc - w - lip) for (x, y, xl, yl, w, lip) in st], [(xl, yl, zc - w) for (x, y, xl, yl, w, lip) in st], [(x, y - .006, zc - w) for (x, y, xl, yl, w, lip) in st],
             [(x, y, zc - w + .007) for (x, y, xl, yl, w, lip) in st], [(x, y, zc + w - .007) for (x, y, xl, yl, w, lip) in st], [(x, y - .006, zc + w) for (x, y, xl, yl, w, lip) in st],
             [(xl, yl, zc + w) for (x, y, xl, yl, w, lip) in st], [(xl, yl, zc + w + lip) for (x, y, xl, yl, w, lip) in st]]

        def out(c):
            if abs(c[2] - zc) < .036:
                return (DX - c[0], DY - c[1] + .06, 0)
            return (0, .5 if c[1] < .96 else .15, c[2] - zc)
        quad_strip(g, A, None, PAINT, out=out)
        # iç yüz (alttan ve uçtan görünür)
        t_ = .004
        I = [[(q[0], q[1] - t_, q[2]) for q in A[0]], [(q[0], q[1] - t_, q[2] + t_) for q in A[1]], [(q[0], q[1] - t_, q[2] + t_) for q in A[2]], [(q[0], q[1] - t_, q[2] + t_) for q in A[3]],
             [(q[0], q[1] - t_, q[2] - t_) for q in A[4]], [(q[0], q[1] - t_, q[2] - t_) for q in A[5]], [(q[0], q[1] - t_, q[2] - t_) for q in A[6]], [(q[0], q[1] - t_, q[2]) for q in A[7]]]
        quad_strip(g, I, None, PAINT, lvl=1, out=lambda c: tuple(-v for v in out(c)))
        with g.lvl(1):
            # uçta kapama dudağı, çentik ve iki yarık
            boxr(g, xe - .004, xe + .003, .957, .998, zc - .049, zc + .049, None, PAINT)
            boxr(g, xe - .030, xe + .0042, .990, 1.0035, zc - .010, zc + .010, DARKIN, STEEL)
            for sg in (-1, 1):
                cylp(g, (1.180, 1.0355, zc + sg * .030), (1.222, 1.0275, zc + sg * .028), .0052, DARKIN, STEEL, n=5)
                rv(g, (1.245, .957, zc + sg * .066), UP, .008, DARKIN, STEEL)
            # gövde flanşları ve cıvataları
            for sg in (-1, 1):
                with g.at(SM(zc + sg * .092, 1.055)):
                    boxr(Drop(g, BACK), -.019, .019, -.150, .160, 0.0, .006, None, PAINT)
                    for b in (-.115, .0, .125):
                        nut(g, (0, b, .006), FWD, .019, lvl=2)
        with g.lvl(2):
            for sg in (-1, 1):
                tube(g, [(x, y + .001, zc + sg * .030) for (x, y) in arc[1:]], .0045, None, PAINT, n=4, caps=False)


def luggage_box(g):
    """Yedek deponun altındaki eşya kutusu: önü çerçeveli, üst kenarda üç sarkan mandal, altta delikli köşebent ray, önünde gövdeye
    cıvatalı köşebent (pafta 3, kullanıcı görüntüleri 1 ve 3)."""
    x0, x1, y0, y1, z0, z1 = .715, 1.276, .524, .922, -.810, .153
    boxr(Drop(g, split=True), x0, x1, y0, y1, z0, z1, None, PAINT, bev=.007)
    with g.at(FR((x1, y0, z0), (0, 0, 1), (0, 1, 0), (1, 0, 0))):
        L, Hh = z1 - z0, y1 - y0
        out = [(.012, .078), (L - .058, .078), (L - .058, Hh - .012), (.012, Hh - .012)]
        slab(g, out, [], 0.0, .005, 'xy', inner=False, lvl=1)
        slab(g, [(L - .048, .012), (L - .008, .012), (L - .008, Hh - .012), (L - .048, Hh - .012)], [], 0.0, .005, 'xy', inner=False, lvl=1)
        # alt ray: gömük oluk ve dışa bakan köşebent, delik sırası
        boxr(Drop(g, BACK), .012, L - .058, .052, .064, 0.0, .010, None, PAINT, lvl=1)
        boxr(Drop(g, BACK), -.004, L + .004, -.004, .012, 0.0, .013, None, PAINT)
        with g.lvl(2):
            for k in range(15):
                a = .04 + (L - .13) * k / 14
                cyl(g, (a, .033, .0010), .0080, .002, 'z', DARKIN, STEEL, n=7)
            for k in range(8):
                rv(g, (.03 + (L - .11) * k / 7, .058, .010), FWD, .006)
            for a in (.18, .48, .78):
                boxr(g, a - .022, a + .022, -.018, -.002, -.02, .006, None, PAINT)
        for a in (.120, .460, .800):
            # mandal: cıvatalı dil, yanında ince çubuk, altta kanca
            boxr(Drop(g, BACK), a - .019, a + .013, Hh - .082, Hh - .002, .005, .013, HAND, PAINT, lvl=1)
            with g.lvl(1):
                cylp(g, (a + .019, Hh + .008, .012), (a + .019, Hh - .090, .017), .0052, STEEL_C, STEEL, n=6)
                cylp(g, (a - .014, Hh - .090, .019), (a + .038, Hh - .090, .019), .0085, STEEL_C, STEEL, n=7)
                boxr(g, a + .006, a + .040, Hh - .106, Hh - .076, .008, .022, HAND, PAINT, bev=.003)
                nut(g, (a - .004, Hh - .024, .013), FWD, .016, h=.007, lvl=2)
    with g.lvl(1):
        # gövdeye bağlayan köşebentler; önde cıvatalı dik köşebent
        for z in (-.70, -.33, .04):
            boxr(g, on(z, .90)[0] - .01, x0 + .01, .880, .892, z - .03, z + .03, None, PAINT)
            boxr(g, on(z, .56)[0] - .01, x0 + .01, .540, .552, z - .03, z + .03, None, PAINT)
        with g.at(SM(.178, .790)):
            boxr(Drop(g, BACK), -.020, .020, -.125, .125, 0.0, .012, None, PAINT)
            for b in (-.090, .090):
                nut(g, (.002, b, .012), FWD, .024, h=.010, lvl=2)
        boxr(Drop(g, BACK), .735, .790, .640, .905, .1530, .1590, None, PAINT)


def side_fittings(g, s):
    """Yan levhada: deponun üstündeki sırıklar (solda iki harbi kolu, sağda anten borusu), cepleri ve tokalı kayışları, depo atma
    mekanizması, kayış köprüleri, cıvatalar (pafta 3 ve 4, kullanıcı görüntüleri 1 ve 3)."""
    y, z0, z1 = 1.590, -.770, .490
    x = xc(y) + .046
    if s > 0:
        cylp(g, (x, y + .016, z0 + .02), (x, y + .016, z1 - .02), .0145, 0x3A3429, PAINT, n=10)
        cylp(g, (x + .004, y - .015, z0 + .02), (x + .004, y - .015, z1 - .02), .0145, 0x3A3429, PAINT, n=10)
        with g.lvl(1):
            for zz in (-.36, -.02, .30):
                cyl(g, (x, y + .016, zz), .0165, .05, 'z', STEEL_C, STEEL, n=8)
    else:
        cylp(g, (x, y, z0 + .02), (x, y, z1 - .02), .027, None, PAINT, n=14)
        with g.lvl(1):
            for zz in (-.30, .10):
                cyl(g, (x, y, zz), .0295, .012, 'z', None, PAINT, n=14)
    for (zz, e) in ((z0 + .035, -1), (z1 - .035, 1)):
        with g.at(SM(zz, y)):
            boxr(Drop(g, BACK), -.036, .036, -.040, .038, 0.0, .084, None, PAINT, bev=.005)
            with g.lvl(1):
                boxr(g, e * .036 - .005, e * .036 + .005, -.046, .044, .0, .090, None, PAINT)
                boxr(Drop(g, BACK), -.052, .052, -.058, -.040, 0.0, .005, None, PAINT)
    for zz in (-.578, .130):
        with g.at(SM(zz, y)):
            with g.lvl(1):
                boxr(Drop(g, BACK), -.022, .022, .034, .058, 0.0, .006, None, PAINT)
                strap(g, [(0, .046, .008), (0, .038, .046), (0, .012, .072), (0, -.016, .074), (0, -.036, .050), (0, -.050, .020), (0, -.120, .009)], w=.032, t=.004, col=LEAS, cls=LEATHER, lvl=1, W=(1, 0, 0))
                buckle(g, Tr(0, -.056, .022) @ Rz(math.pi / 2), w=.044, h=.044, r=.0036, tail=0)
    # depo atma mekanizması: arka kuşağın üstünde dik gövde, kapağın yanındaki dirsekli kola giden ince çubuk; önde küçük tokmak
    with g.lvl(1):
        with g.at(SM(-.505, 1.527)):
            boxr(Drop(g, BACK), -.030, .030, -.030, .030, 0.0, .010, None, PAINT)
            cyl(g, (0, 0, .034), .021, .062, 'x', None, PAINT, n=12, bev=.003)
            cyl(g, (0, .024, .034), .010, .022, 'y', STEEL_C, STEEL, n=6)
            cyl(g, (-.040, 0, .034), .012, .020, 'x', STEEL_C, STEEL, n=8)
        p, q = Vector(on(-.470, 1.527, .034)), Vector(on(-.330, 1.522, .034))
        cylp(g, p, q, .0058, STEEL_C, STEEL, n=6)
        with g.at(SM(-.318, 1.520)):
            boxr(Drop(g, BACK), -.020, .020, -.018, .018, 0.0, .024, None, PAINT)
            cyl(g, (0, 0, .034), .013, .024, 'z', STEEL_C, STEEL, n=8)
            tube(g, [(0, 0, .040), (.022, .014, .044), (.052, .010, .050)], .0060, STEEL_C, STEEL, n=6)
        with g.at(SM(-.175, 1.530)):
            cyl(g, (0, 0, .008), .018, .016, 'z', None, PAINT, n=12)
            sphere(g, (0, 0, .026), .0165, HAND, PAINT, n=10, m=6)
    # kayış köprüleri ve cıvata başları
    for (z, yy) in ((-.93, 1.585), (-1.18, 1.56), (-1.30, 1.43), (-1.72, 1.50), (.54, 1.575), (-2.42, 1.20), (.90, 1.55), (1.15, 1.50)):
        loop_staple(g, SM(z, yy), w=.060)
    with g.lvl(2):
        for (z, yy) in ((.60, 1.60), (.36, 1.62), (.05, 1.62), (-.35, 1.625), (-.70, 1.62), (.75, .72), (.10, 1.10), (-.88, 1.22), (-.90, 1.36), (.80, 1.30), (.82, 1.05), (-.84, .62), (-.30, .50),
                        (.40, .52)):
            with g.at(SM(z, yy)):
                rv(g, (0, 0, 0), FWD, .010)
    with g.lvl(1):
        # yan levhada dışa bakan küçük boru ağzı (Cairns 5, 6: motor bölmesi yanında)
        with g.at(SM(-1.84, 1.475)):
            cyl(g, (0, 0, .018), .026, .036, 'z', None, PAINT, n=12)
            cyl(g, (0, 0, .0365), .018, .002, 'z', DARKIN, STEEL, n=10)
        # deponun arkasında yassı boru kesitli tutamak-basamak (Cairns 4)
        with g.at(SM(-.905, 1.150)):
            boxr(Drop(g, BACK), -.052, .052, -.036, .036, 0.0, .006, None, PAINT)
            slab(g, rrect(-.040, -.024, .040, .024, .012, 2), [rrect(-.034, -.018, .034, .018, .009, 2)], .006, .135, 'xy', inner=False)
            cyl(g, (-.062, 0, .010), .012, .020, 'z', STEEL_C, STEEL, n=6)


def sides(g):
    for s in both(g):
        side_door(g)
        drum(g)
        saddles(g)
        luggage_box(g)
        side_fittings(g, s)


# ================================================================ hava girişi, motor güvertesi, arka
def intake(g):
    """Kulenin arkasında enine hava giriş kutusu: bükük sac kapak, önü ve arkası açık (bölmeli), yanlarda dörder cıvatalı flanş;
    üstünde kayışlı katlı branda ve boru ray."""
    z0, z1, X, yt = -.875, -1.303, .866, 1.760
    sec = [(X, YD + .006), (X - .004, 1.710), (X - .009, 1.728), (X - .0185, 1.744), (X - .033, 1.7555), (X - .050, yt)]
    sec += [(-a, b) for (a, b) in reversed(sec)]
    for part in (sec[:6], sec[5:7], sec[6:]):          # üst levha ayrı ada: düz sac kenardan kenara yastık gibi gölgelenmesin
        quad_strip(g, [[(x, y, z) for (x, y) in part] for z in (z0, z1)], None, PAINT, out=lambda c: (c[0] * .4, max(0.0, c[1] - 1.70) * 8 + .05, 0))
    ins = [(x * (1 - .006 / X), y - .006) if y > 1.70 else (x * (1 - .006 / X), y) for (x, y) in sec]
    rows = [[(x, y, z) for (x, y) in ins] for z in (z0, z1)]
    quad_strip(g, rows, DARKIN, PAINT, out=lambda c: (-c[0] * .4, -max(0.0, c[1] - 1.70) * 8 - .05, 0))
    for z, d in ((z0, 1), (z1, -1)):
        quad_strip(g, [[(a[0], a[1], z), (b[0], b[1], z)] for a, b in zip(sec, ins)], None, PAINT, out=lambda c: (0, 0, d))
    # taban (karanlık boşluk) ve bölmeler
    slab(g, [(-.85, z1), (.85, z1), (.85, z0), (-.85, z0)], [], YD - .09, YD - .085, 'xz', DARKIN, BLACK, inner=False, edges=False)
    for z, d in ((z0 - .002, -1), (z1 + .002, 1)):
        quad_strip(g, [[(-.862, YD - .09, z), (-.862, YD, z)], [(.862, YD - .09, z), (.862, YD, z)]], DARKIN, BLACK, out=lambda c: (0, 0, d))
    for x in (-.43, 0.0, .43):
        boxr(Drop(g, UP, DOWN), x - .006, x + .006, YD - .085, yt - .006, z1 + .02, z0 - .02, None, PAINT, lvl=0)
    with g.lvl(1):
        # eğik yönlendirme kanatları (iki ağızda)
        for (z, ry) in ((z0 - .06, 25), (z1 + .06, -25)):
            for y in (1.655, 1.700):
                with g.at(Tr(0, y, z) @ Rx(math.radians(ry))):
                    boxr(g, -.85, .85, -.0025, .0025, -.030, .030, None, PAINT)
        # yan flanşlar
        for s in both(g):
            boxr(Drop(g, DOWN), X - .004, X + .028, YD, YD + .008, z1, z0, None, PAINT)
            for k in range(4):
                nut(g, (X + .013, YD + .008, z1 + .045 + k * .113), UP, .020, lvl=2)
    # ray boru, uçlarında cıvatalı kelepçe
    tube(g, smooth3([(.470, yt - .002, -1.165), (.470, yt + .034, -1.160), (.425, yt + .044, -1.075), (.330, yt + .046, -1.000), (.20, yt + .046, -.972), (-.20, yt + .046, -.972),
                     (-.330, yt + .046, -1.000), (-.425, yt + .044, -1.075), (-.470, yt + .034, -1.160), (-.470, yt - .002, -1.165)], 3), .0105, HAND, PAINT, n=8)
    with g.lvl(1):
        for x in (-.470, .470):
            boxr(Drop(g, DOWN), x - .034, x + .034, yt, yt + .008, -1.200, -1.130, None, PAINT)
            cyl(g, (x, yt + .022, -1.165), .017, .030, 'y', None, PAINT, n=10)
            for dx in (-.024, .024):
                nut(g, (x + dx, yt + .008, -1.165), UP, .014, lvl=2)
    # katlı branda paketi: üç kat, iki enine kayış ve boydan iki ince bağ
    L = .72
    path = [(Vector((.015 - L / 2 + L * k / 18, yt + .002, -1.095)), Vector((0, 1, 0)), k / 18) for k in range(19)]
    LOW = [(a, h * .56) for (a, h) in LAYERED]
    cloth(g, path, LOW, ROLL, (.20, .80), 5, bul=.07, wr=.0022, U=(0, 0, 1), end=.94, wob=.45, loops=False, sw=.015, bk=9, tab=.026)
    with g.lvl(1):
        for dz in (-.050, .055):
            strap(g, [(-.335, yt + .022, -1.095 + dz), (-.325, yt + .0405, -1.095 + dz), (-.10, yt + .0420, -1.095 + dz), (.12, yt + .0420, -1.095 + dz), (.355, yt + .0405, -1.095 + dz),
                      (.366, yt + .022, -1.095 + dz)], w=.016, t=.003, col=LEAS, cls=LEATHER, lvl=1, W=(0, 0, 1))


def deck_flap(g, x, s, w, L, ang, lvl=0):
    """Motor kapağındaki küçük kapak (pafta 2, kullanıcı görüntüsü 5): omuzlu, yuvarlak köşeli kalın levha; +y ucunda menteşe mili."""
    with g.at(Tr(x, s, .008) @ Rz(ang)):
        q = [(-.32 * w, L / 2), (.32 * w, L / 2), (.35 * w, L / 2 - .018), (.5 * w, L / 2 - .056), (.5 * w, -L / 2), (-.5 * w, -L / 2), (-.5 * w, L / 2 - .056), (-.35 * w, L / 2 - .018)]
        prism(Drop(g, BACK, split=True), fillet(q, [0, 0, .012, .026, .010, .010, .026, .012], 2), .002, .020, 'xy', None, PAINT, bev=.005, ang=45, lvl=lvl)
        with g.lvl(1):
            cyl(g, (0, L / 2 + .004, .015), .0115, w * 1.22, 'x', HAND, PAINT, n=10)
            for sx in (-1, 1):
                boxr(Drop(g, BACK), sx * w * .54 - .011, sx * w * .54 + .011, L / 2 - .012, L / 2 + .022, 0.0, .020, None, PAINT, bev=.003)


def engine_deck(g):
    with g.at(ENG):
        # iki kapak: ortada derz, çevrede dar boşluk; ön kenarda burulma çubuğu
        for s in both(g):
            xw = lambda q: .90 - (q / 1.0302) * (.90 - .645)
            prism(Drop(g, BACK, split=True), [(.0040, .030), (xw(.030) - .040, .030), (xw(.985) - .040, .985), (.0040, .985)], 0.0, .009, 'xy', None, PAINT, bev=.0046)
        cylp(g, (-.800, .002, .016), (.800, .002, .016), .0115, HAND, PAINT, n=9)
        with g.lvl(1):
            for x in (-.780, 0, .780):
                boxr(Drop(g, BACK), x - .032, x + .032, -.018, .022, 0.0, .024, None, PAINT, bev=.004)
            for s_ in (.234, .873):
                # orta mandallar: oval kilit yuvası, iki vida, yanlarda karanlık yarık ve T kol
                prism(Drop(g, BACK), rrect(-.024, s_ - .044, .024, s_ + .044, .020, 3), .009, .015, 'xy', None, PAINT, bev=.0046)
                for sx in (-1, 1):
                    prism(g, rrect(sx * .040 - .013, s_ - .006, sx * .040 + .013, s_ + .006, .005, 2), .0085, .0100, 'xy', DARKIN, STEEL)
                cyl(g, (0, s_, .019), .013, .012, 'z', HAND, PAINT, n=10)
                boxr(g, -.006, .006, s_ - .034, s_ + .034, .020, .029, HAND, PAINT, bev=.003)
                with g.lvl(2):
                    for dy in (-.034, .034):
                        rv(g, (0, s_ + dy * 1.05, .015), FWD, .007)
        for s in both(g):
            # dayama lamaları: iki pabuç üstünde yassı çubuk, ortasında kelebek somun
            x = .533
            boxr(Drop(g, BACK), x - .019, x + .019, .310, .655, .024, .036, HAND, PAINT, bev=.003)
            boxr(Drop(g, BACK), x - .017, x + .017, .600, .650, .009, .024, None, PAINT)
            boxr(Drop(g, BACK), x - .017, x + .017, .315, .345, .009, .024, None, PAINT)
            with g.lvl(1):
                cyl(g, (x, .462, .054), .0075, .050, 'z', STEEL_C, STEEL, n=7)
                cyl(g, (x, .462, .054), .0145, .018, 'z', STEEL_C, STEEL, n=8, r2=.011)
                with g.at(Tr(x, .462, .064) @ Rz(math.radians(18))):
                    for sx in (-1, 1):
                        prism(g, [(sx * .010, -.006), (sx * .040, .004), (sx * .044, .016), (sx * .034, .022), (sx * .010, .010)], -.004, .004, 'xy', STEEL_C, STEEL, M=Rx(math.pi / 2))
                # küçük dikme köşebent (kullanıcı görüntüsü 5)
                boxr(Drop(g, BACK), .642, .690, .180, .262, .009, .014, None, PAINT)
                boxr(g, .642, .648, .180, .262, .009, .064, None, PAINT)
                # tutamak: iki ayaklı boru, zinciri çubuğun ucuna gider (pafta 2)
                a, b = (.128, .126, .009), (.262, .276, .009)
                handle_bar(g, a, b, (0, 0, .052), r=.0085, col=HAND, lvl=0)
                for p in (a, b):
                    cyl(g, (p[0], p[1], .012), .017, .007, 'z', None, PAINT, n=10)
                chain(g, [(.262, .276, .060), (.285, .312, .018), (.335, .350, .014), (.400, .395, .014), (.470, .455, .014), (.512, .470, .022), (.533, .478, .042)])
        # küçük kapaklar
        deck_flap(g, .345, .128, .140, .190, math.radians(-90))
        deck_flap(g, -.330, .128, .140, .190, math.radians(90))
        deck_flap(g, .672, .482, .138, .198, math.pi)
        deck_flap(g, -.140, .482, .138, .198, math.pi)
        # arka kenarda ortadaki kilit dili
        boxr(g, -.030, .030, .990, 1.034, .004, .020, None, PAINT, bev=.004, lvl=1)
        with g.lvl(2):
            for s in both(g):
                for q in (.07, .27, .50, .73, .94):
                    rv(g, (.90 - (q / 1.0302) * .255 - .068, q, .009), FWD, .009)
                rv_line(g, (.08, .055, .009), (.72, .055, .009), 6, FWD, .009)
                rv_line(g, (.08, .955, .009), (.52, .955, .009), 5, FWD, .009)
    # menteşe ve kaldırma halkaları: güverte kenarında silindir gövde, içe uzanan kama kol, yan levhaya inen iki dil; arkadakinde yarım
    # halka sarkar (Cairns 5 ve 6, kullanıcı görüntüleri 3, 4, 5)
    for s in both(g):
        for (zz, ring) in ((-1.475, False), (-2.235, True)):
            yy = YD - (P1[0] - zz) * .0789
            xe = .90 + (zz - P1[0]) * .2483
            ex = Vector((.2483, .0789, 1)).normalized()       # kenar boyunca ileri
            ez = Vector((1, .15, 0))
            ez = (ez - ex * ez.dot(ex)).normalized()
            ey = ez.cross(ex)
            ey = ey if ey.y > 0 else -ey
            with g.at(FR((xe, yy, zz), ex, ey, ez)):
                cyl(g, (0, .024, .022), .0245, .196, 'x', None, PAINT, n=16, bev=.004)
                prism(g, [(.030, .046), (-.010, .047), (-.060, .041), (-.178, .018), (-.186, .010), (-.186, .004), (.018, .004)], -.029, .029, 'zy', None, PAINT, bev=.004)
                for xx in (-.066, .066):
                    prism(Drop(g, BACK), [(xx - .015, .030), (xx + .015, .030), (xx + .015, -.066), (xx + .008, -.080), (xx - .008, -.080), (xx - .015, -.066)], .0, .026, 'xy', None, PAINT, bev=.004)
                with g.lvl(1):
                    cyl(g, (0, .024, .022), .0125, .224, 'x', STEEL_C, STEEL, n=8)
                    for xx in (-.110, .110):
                        cyl(g, (xx, .024, .022), .0175, .012, 'x', STEEL_C, STEEL, n=6)
                    for xx in (-.066, .066):
                        nut(g, (xx, -.050, .026), FWD, .017, lvl=2)
                    for zz_ in (-.140, -.095):
                        rv(g, (0, .024 if zz_ > -.1 else .016, zz_ - .012), UP, .0085)
                if ring:
                    torus(g, (0, .024, .036), (0, 0, 1), .102, .0135, None, PAINT, n=16, m=8, a0=math.pi, a1=2 * math.pi)


def muffler(g, x):
    """Susturucu (Cairns 5 ve 6): cıvatalı kulaklı döküm dirsek güvertenin arka kenarının altından çıkıp aşağı kıvrılır, iki cıvatalı
    kelepçeyle ince boruya, oradan susturucuya; susturucuyu dıştan saran ağır lama iki kulağa cıvatalı."""
    with g.at(SLP):
        with g.at(Tr(x - .060, .092, 0) @ Rz(math.radians(16))):
            prism(Drop(g, BACK), fillet([(-.054, -.082), (.054, -.082), (.060, .000), (.050, .084), (-.044, .084), (-.058, .000)], [.022] * 6, 2), 0.0, .013, 'xy', MUF, PAINT, bev=.004)
            with g.lvl(1):
                for (a, b) in ((-.044, -.058), (.046, -.052), (.048, .046), (-.046, .040)):
                    cyl(g, (a, b, .016), .015, .012, 'z', MUF, PAINT, n=10)
                    nut(g, (a, b, .022), FWD, .018, h=.010, col=MUF, lvl=2)
        pts = smooth3([(x - .082, .030, -.010), (x - .080, .040, .034), (x - .066, .080, .080), (x - .038, .136, .108), (x - .010, .184, .110), (x, .212, .106)], 3)
        tube(g, pts, .0485, MUF, PAINT, n=14, caps=False, r1=.040)
        with g.lvl(1):
            # kelepçe: iki yarım, iki cıvata
            lathe(g, (x, 0, .106), 'y', [(.036, .206), (.052, .208), (.055, .212), (.055, .222), (.050, .2245), (.055, .227), (.055, .237), (.052, .241), (.034, .243)], MUF, PAINT, n=16)
            for sx in (-1, 1):
                boxr(g, x + sx * .058 - .014, x + sx * .058 + .014, .208, .241, .096, .116, MUF, PAINT, bev=.004)
                cyl(g, (x + sx * .060, .2245, .106), .0065, .056, 'y', STEEL_C, STEEL, n=6)
        lathe(g, (x, 0, .106), 'y', [(.033, .236), (.033, .262), (.060, .264), (.082, .269), (.0885, .274), (.0885, .286), (.086, .290), (.086, .716), (.0885, .720), (.0885, .734), (.080, .744), (.056, .760),
                                     (.034, .766), (.034, .792), (.027, .792), (.027, .762), (0, .762)], MUF, PAINT, n=28)
        # ağır askı laması
        v = .646
        lathe(g, (x, 0, .106), 'y', [(.0868, v - .024), (.0935, v - .024), (.0935, v + .024), (.0868, v + .024)], None, PAINT, n=14, closed=True, a0=math.pi, a1=2 * math.pi)
        for sx in (-1, 1):
            boxr(g, x + sx * .0901 - .0034, x + sx * .0901 + .0034, v - .024, v + .024, .024, .107, None, PAINT)
            with g.lvl(1):
                boxr(Drop(g, BACK), x + sx * .112 - .026, x + sx * .112 + .022, v - .034, v + .034, .0, .008, None, PAINT)
                boxr(g, x + sx * .099 - .005, x + sx * .099 + .005, v - .026, v + .026, .006, .062, None, PAINT, bev=.003)
                cyl(g, (x + sx * .100, v, .042), .0085, .036, 'x', STEEL_C, STEEL, n=6)
                nut(g, (x + sx * .122, v - .020, .008), FWD, .015, lvl=2)


def tray(g, x0, x1, v0, v1, d, t):
    """Üstü (v0) ve levhaya bakan yanı açık sac tekne: dış ve iç yüz ağızda birleşir. Ayrı ince kutular seyreltmede siliniyordu."""
    bm = bmesh.new()
    O = {k: bm.verts.new(p) for k, p in {'la': (x0, v0, 0), 'lb': (x0, v0, d), 'rb': (x1, v0, d), 'ra': (x1, v0, 0), 'La': (x0, v1, 0), 'Lb': (x0, v1, d), 'Rb': (x1, v1, d), 'Ra': (x1, v1, 0)}.items()}
    I = {k: bm.verts.new(p) for k, p in {'la': (x0 + t, v0, 0), 'lb': (x0 + t, v0, d - t), 'rb': (x1 - t, v0, d - t), 'ra': (x1 - t, v0, 0), 'La': (x0 + t, v1 - t, 0), 'Lb': (x0 + t, v1 - t, d - t),
                                         'Rb': (x1 - t, v1 - t, d - t), 'Ra': (x1 - t, v1 - t, 0)}.items()}
    c = Vector(((x0 + x1) / 2, (v0 + v1) / 2, 0))
    for (Q, sg) in ((O, 1), (I, -1)):
        for (q, n) in ((('lb', 'rb', 'Rb', 'Lb'), (0, 0, 1)), (('la', 'lb', 'Lb', 'La'), (-1, 0, 0)), (('ra', 'rb', 'Rb', 'Ra'), (1, 0, 0)), (('La', 'Lb', 'Rb', 'Ra'), (0, 1, 0))):
            f = bm.faces.new([Q[k] for k in q])
            f.normal_update()
            if f.normal.dot(Vector(n)) * sg < 0:
                f.normal_flip()
    for (a, b) in (('la', 'lb'), ('lb', 'rb'), ('rb', 'ra')):
        f = bm.faces.new((O[a], O[b], I[b], I[a]))
        f.normal_update()
        if f.normal.y > 0:
            f.normal_flip()
    Drop(g, split=True).put(bm, None, PAINT)


def rear(g):
    muffler(g, .305)
    muffler(g, -.522)
    with g.at(SLP):
        # yakıt ağzı kapağı (kalkan biçimli, üstte menteşe)
        with g.at(Tr(-.105, .108, 0)):
            q = [(-.045, -.060), (.045, -.060), (.050, -.036), (.068, -.010), (.068, .082), (-.068, .082), (-.068, -.010), (-.050, -.036)]
            prism(Drop(g, BACK), fillet(q, [0, 0, .010, .020, .010, .010, .020, .010], 2), 0.0, .016, 'xy', None, PAINT, bev=.005, ang=45)
            with g.lvl(1):
                cyl(g, (0, -.064, .014), .012, .166, 'x', HAND, PAINT, n=10)
                for sx in (-1, 1):
                    boxr(Drop(g, BACK), sx * .066 - .012, sx * .066 + .012, -.080, -.046, 0.0, .018, None, PAINT, bev=.003)
                boxr(Drop(g, BACK), -.016, .016, .074, .100, 0.0, .024, HAND, PAINT, bev=.003)
        # arka eşya sepeti: üstü açık sac kutu, alt kenarı köşebentli, delik sıralı (pafta 6)
        x0, x1, v0, v1, d = -.387, .170, .215, .769, .205
        t = .004
        tray(g, x0, x1, v0, v1, d, t)
        with g.lvl(1):
            # ağız kıvrımı, orta kıvrım ve alttaki köşebentler
            tube(g, [(x0, v0, .004), (x0, v0, d), (x1, v0, d), (x1, v0, .004)], .0075, HAND, PAINT, n=6)
            boxr(Drop(g, BACK), x0 - .003, x1 + .003, v1 - .235, v1 - .215, d + .0015, d + .005, None, PAINT)
            for (xa, xb) in ((x0 - .003, x0 + .022), (x1 - .022, x1 + .003)):
                boxr(Drop(g, BACK), xa, xb, v1 - .215, v1 + .002, d + .0015, d + .006, None, PAINT)
        for xx in (x0 + .095, x1 - .095):
            loop_staple(g, Tr(xx, v0 + .070, d), w=.075, r=.0042, h=.013, lvl=1)
        with g.lvl(2):
            for r_ in range(2):
                for k in range(11):
                    cyl(g, (x0 + .055 + (x1 - x0 - .11) * k / 10, v1 - .055 - r_ * .055, d + .0005), .0085, .002, 'z', DARKIN, STEEL, n=7)
        # sepetin içinde kıvrılmış branda
        pth = [(Vector((x0 + .020 + (x1 - x0 - .040) * k / 14, v0 + .200, .100)), Vector((0, -1, 0)), k / 14) for k in range(15)]
        cloth(g, pth, roll_sec(.080, .072, 13), WEBS, (.30, .70), 17, bul=.12, wr=.006, U=(0, 0, 1), end=.90, loops=False, sw=.012, tab=.0)
        with g.lvl(2):
            for (xx, v) in ((-.56, .05), (.56, .05), (-.56, .83), (.56, .83), (-.30, .05), (.20, .05), (0, .83), (.43, .16), (.52, .45), (.52, .65)):
                rv(g, (xx, v, 0), FWD, .010)
    # stop lambaları: yan levhada geriye açık, önü yuvarlak pres sac siper; çevresi cıvatalı flanş (Cairns 5 ve 6)
    for s in both(g):
        with g.at(SM(-2.655, .975)):
            q = fillet([(.112, -.094), (.112, .094), (-.112, .094), (-.112, -.094)], [.085, .085, .012, .012], 4)
            prism(Drop(g, BACK), q, 0.0, .005, 'xy', None, PAINT, lvl=0)
            rows, inn = [], []
            for (a, f) in ((.094, .10), (.090, .42), (.076, .70), (.052, .90), (.022, 1.0), (-.050, 1.0), (-.112, 1.0)):
                r_, r2 = [], []
                for k in range(11):
                    p_ = math.pi * k / 10
                    top = -.012 if k > 6 and a < -.10 else 0.0
                    r_.append((a + top, .079 * f * math.cos(p_ + math.pi) * -1, .004 + .104 * f * math.sin(p_) ** .8))
                    r2.append((a + top, .075 * f * math.cos(p_ + math.pi) * -1, .004 + .100 * f * math.sin(p_) ** .8))
                rows.append(r_)
                inn.append(r2)
            quad_strip(g, rows, None, PAINT, out=lambda c: (max(0.0, c[0] - .03) * 2, c[1], c[2] * .8))
            quad_strip(g, inn[3:], DARKIN, PAINT, out=lambda c: (0, -c[1], -c[2] * .8))
            quad_strip(g, [rows[-1], inn[-1]], None, PAINT, out=lambda c: (-1, 0, 0), lvl=1)
            # lamba
            lathe(g, (-.030, .0, .052), (-1, 0, 0), [(.0, -.030), (.040, -.028), (.052, -.010), (.054, .012), (.048, .018)], None, PAINT, n=18)
            lathe(g, (-.030, .0, .052), (-1, 0, 0), [(.048, .014), (.030, .019), (.0, .0205)], None, PAINT, n=18)
            prism(Drop(g, LEFT), [(.052 + .029 * math.cos(math.pi * k / 7), .012 + .0125 * math.sin(math.pi * k / 7)) for k in range(14)], -.0505, -.0545, 'zy', LRED, GLASS)
            prism(Drop(g, LEFT), rrect(.052 - .027, -.023, .052 + .027, -.0135, .003, 1), -.0490, -.0535, 'zy', LRED, GLASS)
            with g.lvl(2):
                for (a, b) in ((.080, .070), (.080, -.070), (-.098, .086), (-.098, -.086)):
                    rv(g, (a, b, .005), FWD, .008)
        # alt arka levha: çeki kulakları (kare tabanlı) ve U kilit
        boxr(Drop(g, FWD), .455, .545, .418, .512, -2.452, -2.4385, None, PAINT, bev=.004, lvl=1)
        prism(g, [(-2.445, .502), (-2.475, .496), (-2.510, .455), (-2.500, .410), (-2.465, .395), (-2.445, .425)], .480, .520, 'zy', None, PAINT, bev=.007)
        with g.at(Tr(.500, .440, -2.482)):
            cyl(g, (0, 0, 0), .0135, .118, 'x', STEEL_C, STEEL, n=8)
            tube(g, smooth3([(.040, 0, 0), (.043, -.045, -.008), (.033, -.090, -.014), (0, -.108, -.016), (-.033, -.090, -.014), (-.043, -.045, -.008), (-.040, 0, 0)], 2), .0128, STEEL_C, STEEL, n=8, caps=False)
            with g.lvl(1):
                for sx in (-1, 1):
                    cyl(g, (sx * .041, 0, 0), .022, .026, 'x', STEEL_C, STEEL, n=12)
                cyl(g, (.063, 0, 0), .020, .013, 'x', STEEL_C, STEEL, n=6)
        # basamak: yan alt köşede U çubuk, cıvatalı pabuçlar
        tube(g, smooth3([(.606, .700, -2.330), (.668, .700, -2.352), (.680, .700, -2.44), (.680, .700, -2.590), (.678, .690, -2.606), (.676, .580, -2.606), (.674, .570, -2.590), (.672, .570, -2.44),
                         (.666, .570, -2.352), (.610, .570, -2.330)], 1), .0120, HAND, PAINT, n=8)
        with g.lvl(1):
            for y in (.700, .570):
                boxr(g, .600, .622, y - .028, y + .028, -2.372, -2.292, None, PAINT, bev=.004)
                for dz in (-.030, .026):
                    nut(g, (.622, y, -2.334 + dz), LEFT, .017, lvl=2)
    # çeki kancası: eğik levhanın altındaki üçgen dayanak, iki payanda ve çatal
    prism(g, [(-2.445, .800), (-2.445, .560), (-2.700, .640), (-2.760, .690), (-2.760, .800), (-2.700, .850)], -.020, .020, 'zy', None, PAINT, bev=.006)
    boxr(Drop(g, FWD), -.075, .075, .545, .815, -2.452, -2.4385, None, PAINT, bev=.004, lvl=1)
    for s in both(g):
        cylp(g, (.150, .640, -2.445), (.024, .705, -2.700), .014, None, PAINT, n=8)
        boxr(Drop(g, FWD), .115, .185, .605, .675, -2.450, -2.4385, None, PAINT, lvl=1)
    lathe(g, (0, .730, -2.885), 'y', [(.0, -.110), (.036, -.110), (.036, -.060), (.052, -.055), (.052, -.040), (.0, -.040)], STEEL_C, STEEL, n=14)
    lathe(g, (0, .730, -2.885), 'y', [(.0, .040), (.052, .040), (.052, .055), (.036, .060), (.036, .095), (.022, .105), (.0, .105)], STEEL_C, STEEL, n=14)
    for y in (.683, .777):
        prism(g, [(-.055, -2.740), (.055, -2.740), (.055, -2.880), (.040, -2.925), (0, -2.942), (-.040, -2.925), (-.055, -2.880)], y - .010, y + .010, 'xz', None, PAINT)
    boxr(g, -.060, .060, .672, .788, -2.770, -2.735, None, PAINT, bev=.005)
    cyl(g, (0, .730, -2.885), .017, .16, 'y', BRIGHT_C, BRIGHT, n=10, lvl=1)


# ================================================================ istif
def stow_right(g):
    """Sağ arka çamurlukta uzun branda rulosu (dört kayış); arka yanda balta ve küçük kutu (sol yan koordinatında)."""
    path = arc_path(RF, (ZRA, WY), 1.108, 49.5, -60.0, 44)
    cloth(g, path, roll_sec(.232, .155, 31), ROLL, (.125, .355, .585, .815), 11, bul=.105, wr=.011, seam={14: .006, 15: .015, 16: .006}, end=.88, bk=9)
    # balta: başı arkada-aşağıda
    with g.at(SM(-2.115, 1.402, .006) @ Rz(math.radians(24))):
        cylp(g, (-.34, 0, .020), (.40, 0, .020), .0155, WOODH, WOOD, n=10)
        cylp(g, (.36, 0, .020), (.415, 0, .020), .0180, WOODH, WOOD, n=10, r2=.0195)
        prism(g, [(-.372, .032), (-.292, .032), (-.288, -.030), (-.262, -.112), (-.392, -.112), (-.376, -.030)], .006, .034, 'xy', STEEL_C, STEEL, bev=.006)
        for x in (-.20, .24):
            boxr(g, x - .018, x + .018, -.030, .030, .0, .010, None, PAINT, lvl=1)
            strap(g, [(x, .028, .004), (x, .021, .040), (x, -.021, .040), (x, -.028, .004)], w=.028, t=.0035, col=LEAS, cls=LEATHER, lvl=1, W=(1, 0, 0))
            buckle(g, Tr(x, 0, .042) @ Rz(math.pi / 2), w=.034, h=.026, r=.0026, tail=0)
        with g.lvl(1):
            boxr(g, -.400, -.255, -.120, -.060, -.002, .005, None, PAINT)
            strap(g, [(-.330, -.050, .002), (-.330, -.060, .040), (-.330, -.106, .036), (-.330, -.122, .002)], w=.030, t=.0035, col=LEAS, cls=LEATHER, lvl=1, W=(1, 0, 0))
    # üç cıvatalı levhada küçük kutu (Cairns 6, kullanıcı görüntüsü 4)
    with g.at(SM(-2.560, 1.185) @ Rz(math.radians(28))):
        boxr(Drop(g, BACK), -.088, .088, -.120, .120, 0.0, .005, None, PAINT)
        boxr(Drop(g, BACK), -.068, .068, -.108, .100, 0.005, .098, None, PAINT, bev=.006)
        boxr(g, -.073, .073, .072, .106, .004, .103, None, PAINT, bev=.004)
        with g.lvl(1):
            boxr(Drop(g, BACK), -.015, .015, .040, .082, .098, .108, HAND, PAINT, bev=.003)
            cyl(g, (0, .106, .008), .008, .130, 'x', HAND, PAINT, n=8)
            for (a, b) in ((-.078, .108), (.078, .108), (.078, -.108)):
                nut(g, (a, b, .005), FWD, .016, lvl=2)


def can_lying(g, M, col):
    """20 litrelik bidon, geniş yüzü altta: yerel x genişlik (.345), y boy (.455), z kalınlık (.165). Üst ucunda (+y) genişlik boyunca üç
    tutamak ve dış köşede geniş ağızlı kapak."""
    with g.at(M):
        w, h, d = .345, .455, .165
        box(g, (0, h / 2, d / 2), (w, h, d), col, PAINT, bev=.024, seg=3)
        with g.lvl(2):
            # geniş yüzde X kabartma, yan dikiş
            for a in (.915, -.915):
                box(g, (0, h * .47, d + .0015), (.430, .022, .008), col, PAINT, M=Rz(a))
            box(g, (0, h * .5, d / 2), (w + .010, h + .010, .008), col, PAINT)
        with g.lvl(1):
            for z in (.034, d / 2, d - .034):
                tube(g, [(-.140, h - .004, z), (-.128, h + .034, z), (-.110, h + .044, z), (.020, h + .044, z), (.038, h + .034, z), (.050, h - .004, z)], .0095, col, PAINT, n=8)
        lathe(g, (.112, h - .006, d / 2), 'y', [(.050, 0.0), (.050, .018), (.044, .024), (.044, .034), (.049, .036), (.049, .052), (.043, .058), (.0, .059)], col, PAINT, n=18, lvl=1)
        with g.lvl(2):
            box(g, (.112, h + .056, d / 2), (.088, .010, .014), STEEL_C, STEEL, bev=.002)
            for k in range(12):
                a = 2 * math.pi * k / 12
                box(g, (.112 + .050 * math.cos(a), h + .038, d / 2 + .050 * math.sin(a)), (.006, .014, .006), col, PAINT)


def stow_left(g):
    """Sol arka çamurlukta su bidonu ve kahverengi branda bohçası; yan levhada kazma (deponun hemen arkasında) ve kürek (arkada)."""
    c = (ZRA, WY)
    # bidon: çamurluğun ön yokuşunda yatar, ağzı yukarı-geri (pafta 3: ortası z -1,16)
    (p, n, _), = arc_path(RF, c, 1.090, 29.0, 29.0, 1)[:1]
    ez, ex = n, Vector((1, 0, 0))
    ey = ez.cross(ex)
    ey = ey if ey.y > 0 else -ey
    M = FR(p + ez * .040 - ey * .232, ex, ey, ez)
    can_lying(g, M, CANC)
    with g.at(M):
        t = .165
        for yy in (.115, .335):
            strap(g, [(-.218, yy, -.036), (-.183, yy, .010), (-.180, yy, t - .02), (-.165, yy, t + .005), (-.12, yy, t + .010), (.12, yy, t + .010), (.165, yy, t + .005), (.180, yy, t - .02), (.183, yy, .010),
                      (.218, yy, -.036)], w=.032, t=.004, col=LEAS, cls=LEATHER, lvl=0, W=(0, 1, 0))
            buckle(g, Tr(.075, yy, t + .012), w=.046, h=.036, tail=.065)
            for sx in (-1, 1):
                boxr(g, sx * .218 - .016, sx * .218 + .016, yy - .022, yy + .022, -.044, -.030, None, PAINT, lvl=1)
        # taşıyıcı raf: iki köşebent
        for yy in (.060, .400):
            boxr(g, -.19, .19, yy - .02, yy + .02, -.046, -.001, None, PAINT, lvl=1)
    # bohça: çamurluğun tepesinde, yayı izler; dış yarısı üste katlanmış kapak, önde biraz geride biter
    path = arc_path(RF, c, 1.098, 13.4, -28.2, 24)
    cloth(g, path, PACKSEC, PACK, (.235, .760), 23, bul=.085, wr=.0075, end=.93, bk=8,
          skew=lambda u, h, t: .050 * max(0.0, min(1.0, (u + .02) / .05)) * max(0.0, 1 - t / .35) ** 1.5 - .030 * max(0.0, min(1.0, (-u - .02) / .05)) * max(0.0, (t - .7) / .3) ** 1.5)
    # kazma: başı deponun arkasında dik, sapı bidonun ardından geriye (pafta 3)
    with g.at(SM(-.888, 1.375, .004)):
        pts = smooth3([(.030, .160, .030), (-.006, .090, .034), (-.018, .0, .036), (-.006, -.100, .034), (.034, -.205, .030)], 3)
        k = len(pts) - 1
        sweep(g, pts, [(-.0125, -.0135), (.0125, -.0135), (.0125, .0135), (-.0125, .0135)], STEEL_C, STEEL, up=(0, 0, 1), scale=[1.25 - .95 * abs(2 * i / k - 1) ** 1.4 for i in range(k + 1)])
        lathe(g, (-.016, 0, .036), 'x', [(.0, -.030), (.027, -.026), (.029, 0), (.027, .026), (.0, .030)], STEEL_C, STEEL, n=12)
        cylp(g, (.020, 0, .036), (-.640, .055, .030), .0165, WOODH, WOOD, n=10, r2=.0145)
        for a in (-.150, -.480):
            b = -a * .0833
            boxr(g, a - .018, a + .018, b - .032, b + .032, .0, .014, None, PAINT, lvl=1)
            strap(g, [(a, b + .030, .004), (a, b + .023, .052), (a, b - .023, .052), (a, b - .030, .004)], w=.028, t=.0035, col=LEAS, cls=LEATHER, lvl=1, W=(1, 0, 0))
    shovel(g)


def whip(g, p0, p1, r0, r1, n):
    """Anten çubuğu: yakında yuvarlak. Seyreltme bu kadar ince boruyu siliyor; orta ve uzak görünüşte içindeki çapraz iki şerit kalır."""
    cylp(g, p0, p1, r0, 0x4A4C48, STEEL, n=n, r2=r1, lvl=2)
    p0, p1 = Vector(p0), Vector(p1)
    for d in (Vector((1, 0, 0)), Vector((0, 0, 1))):
        q = [p0 - d * r0 * .88, p0 + d * r0 * .88, p1 + d * r1 * .88, p1 - d * r1 * .88]
        for w in (q, q[::-1]):
            bm = bmesh.new()
            bm.faces.new([bm.verts.new(v) for v in w])
            g.put(bm, 0x4A4C48, STEEL)


def antennas(g):
    # sol ön: yanak levhasında dirsekli kovan, içinde anten direği; kovandan geriye giden boru
    x, z = .952, 1.330
    xh = xk(z, 1.60)
    with g.at(SM(z, 1.600)):
        boxr(Drop(g, BACK), -.050, .050, -.055, .050, 0.0, .010, None, PAINT)
    prism(g, [(xh, 1.565), (x - .035, 1.590), (x - .035, 1.632), (xh, 1.640)], z - .014, z + .014, 'xy', None, PAINT)
    lathe(g, (x, 1.545, z), 'y', [(.0, .0), (.024, .003), (.034, .020), (.038, .055), (.038, .115), (.031, .125), (.018, .130), (.018, .165), (.012, .172)], None, PAINT, n=14)
    tube(g, smooth3([(x, 1.555, z - .030), (x - .012, 1.570, z - .10), (xc(1.583) + .016, 1.583, .98), (xc(1.583) + .014, 1.583, .75), (xc(1.583) + .014, 1.583, .555)], 3), .0095, None, PAINT, n=7)
    with g.lvl(1):
        cyl(g, (xc(1.583) + .014, 1.583, .76), .017, .075, 'z', STEEL_C, STEEL, n=6)
        with g.at(SM(.560, 1.583)):
            boxr(Drop(g, BACK), -.022, .022, -.022, .022, 0.0, .024, None, PAINT)
    whip(g, (x, 1.71, z), (x - .010, 2.200, z - .006), .0085, .0070, 8)
    cylp(g, (x - .010, 2.196, z - .006), (x - .011, 2.236, z - .007), .0125, STEEL_C, STEEL, n=8, lvl=1)
    whip(g, (x - .011, 2.220, z - .007), (x - .026, 2.980, z - .018), .0052, .0030, 6)
    # sağ: çatıda konik lastik ayak (cıvatalı tabla), ince kamçı anten
    x, z = -.735, .990
    lathe(g, (x, YR, z), 'y', [(.078, 0.0), (.078, .010), (.060, .016)], 0x6E3B2A, PAINT, n=18)
    lathe(g, (x, YR + .012, z), 'y', [(.060, 0.0), (.056, .014), (.036, .040), (.024, .070), (.018, .098), (.012, .104), (.012, .122), (.0, .122)], 0x4A3F33, RUBBER, n=16)
    with g.lvl(2):
        nut_ring(g, (x, YR + .008, z), UP, .068, 6, .012)
    whip(g, (x, YR + .125, z), (x - .004, 2.420, z - .006), .0070, .0050, 7)
    whip(g, (x - .004, 2.420, z - .006), (x - .010, 2.980, z - .018), .0048, .0028, 6)


def deck_fittings(g):
    """Güvertede: siren (sol ön), iki topuzlu küçük kutu (sol arka), halkanın çevresinde sıçrama şeritleri, sabit halka flanşı."""
    x, z = .757, .692
    lathe(g, (x, 1.728, z), 'z', [(.0, -.082), (.030, -.078), (.052, -.055), (.061, -.012), (.061, .040), (.054, .072), (.046, .090), (.040, .078), (.0, .060)], 0x615C4B, PAINT, n=18)
    boxr(g, x - .020, x + .020, YD, 1.680, z - .030, z + .030, None, PAINT)
    boxr(Drop(g, DOWN), x - .045, x + .045, YD, YD + .008, z - .045, z + .045, None, PAINT, lvl=1)
    with g.at(Tr(.745, YD, -.747) @ Ry(math.radians(10))):
        boxr(Drop(g, DOWN, split=True), -.085, .085, 0, .078, -.050, .050, None, PAINT, bev=.005)
        with g.lvl(1):
            for xx in (-.038, .038):
                cyl(g, (xx, .088, 0), .021, .022, 'y', BLACK_C, BLACK, n=12, pat=P_KNURL)
    for s in both(g):
        for (a0, a1) in ((29.5, 74), (105.6, 150.6)):
            lathe(g, (0, 0, 0), 'y', [(.930, YD + LIFT), (.924, YD + .030), (.911, YD + .030), (.905, YD + LIFT)], None, PAINT, n=9, a0=math.radians(a0 - 90), a1=math.radians(a1 - 90))
    # sabit flanş gövdenin orta çizgisinde; ondan yükselen içbükey boğaz ve bilezik dudağı dönüş ekseninde (kullanıcı görüntüsü 1, 3, 5)
    lathe(g, (0, 0, 0), 'y', [(.840, YD), (.840, YD + .012), (.834, YD + .015), (.792, YD + .016)], None, PAINT, n=60)
    y0, y1, r0, r1 = YD + .016, 1.750, .792, .668
    prof = [(1 - math.cos(math.pi * t / 2), math.sin(math.pi * t / 2)) for t in (0, .22, .44, .66, .84, 1.0)]     # (yükseklik, yarıçap) payı
    rows = []
    for k in range(60):
        a = math.radians(6 * k)
        rows.append([(TX * q + (r0 + (r1 - r0) * q + e) * math.sin(a), y0 + (y1 - y0) * p + h, (r0 + (r1 - r0) * q + e) * math.cos(a))
                     for (p, q, e, h) in [(0, 0, .014, -.004)] + [(p, q, 0, 0) for (p, q) in prof] + [(1, 1, -.016, .0032)]])
    quad_strip(g, rows, None, PAINT, loop=True, out=lambda c: (c.x - TX * .5, .25, c.z))
    lathe(g, (TX, 0, 0), 'y', [(.668, 1.750), (.660, 1.757), (.640, 1.757), (.632, 1.750), (.632, 1.60)], None, PAINT, n=60)
    for k in range(20):
        a = math.radians(9 + 18 * k)
        nut(g, (.813 * math.sin(a), YD + .0155, .813 * math.cos(a)), UP, .022, h=.012, washer=True, lvl=1)
    # arkalık (yakında görünmez): seyreltilince sepet, kule tabanı ve halka arasında açılan ince yarıktan zemin değil koyu iç görünsün
    quad_strip(g, [[(r * math.sin(math.pi * k / 16), YD - .006, r * math.cos(math.pi * k / 16)) for r in (.612, .84)] for k in range(32)], DARKIN, PAINT, loop=True, out=lambda c: UP, lvl=1)
    quad_strip(g, [[(r * math.sin(math.pi * k / 8), .900, r * math.cos(math.pi * k / 8)) for r in (.02, .66)] for k in range(16)], DARKIN, PAINT, loop=True, out=lambda c: UP, lvl=1)


def offset2(pts, d):
    """2B açık çizgiyi gidiş yönünün soluna d kadar öteler."""
    out = []
    for i in range(len(pts)):
        a, b = Vector(pts[max(0, i - 1)]), Vector(pts[min(len(pts) - 1, i + 1)])
        t = (b - a).normalized()
        out.append((pts[i][0] - t.y * d, pts[i][1] + t.x * d))
    return out


def ys(y):
    """Yüksekliği y olan noktanın ön eğik levhadaki yerel y'si."""
    return (y - C4[1]) / 0.6723


def buckle(g, M, w=.046, h=.036, r=.0032, tail=.07, scol=LEAS, scls=LEATHER, lvl=1):
    """Dört köşe tel toka (yerel x kayış boyunca, y kayışın eni, z dışa), dili ve kayışın serbest ucu."""
    with g.at(M):
        q = [(-h / 2, -w / 2, r), (h / 2, -w / 2, r), (h / 2, w / 2, r), (-h / 2, w / 2, r), (-h / 2, -w / 2, r)]
        tube(g, q, r, STEEL_C, STEEL, n=5, lvl=lvl, caps=False)
        cylp(g, (-h / 2, 0, r * 1.4), (h / 2, 0, r * 2.2), r * .75, STEEL_C, STEEL, n=5, lvl=2)
        if tail:
            box(g, (h / 2 + tail / 2, 0, .0028), (tail, w * .56, .0036), scol, scls, lvl=lvl)


def rope_clamp(g, M, long):
    """Halat kelepçesi: taban levhası, iki kolu saran bükük lama, iki cıvata; soldakinde delikli uzun levha (Cairns 2, pafta 5).
    Yerel x halata dik (içe-aşağı), y halat boyunca."""
    with g.at(M):
        with g.lvl(1):
            boxr(Drop(g, BACK), -.044, .064, -.027, .027, 0, .005, None, PAINT)
            strap(g, [(-.040, 0, .0075), (-.031, 0, .021), (-.014, 0, .0285), (.014, 0, .0285), (.029, 0, .019), (.036, 0, .0085), (.062, 0, .0080)], w=.036, t=.005, col=HAND, cls=PAINT,
                  lvl=1, W=(0, 1, 0))
            for yy in (-.010, .010):
                nut(g, (.051, yy, .0105), FWD, .014, h=.008, lvl=2)
            if long:
                boxr(Drop(g, BACK), .060, .190, -.030, .030, 0, .005, None, PAINT)
                with g.lvl(2):
                    for k in range(5):
                        for yy in (-.017, .017):
                            cyl(g, (.078 + .022 * k, yy, .0055), .0055, .002, 'z', DARKIN, STEEL, n=6)


def small_hook(g, M):
    """Ön eğik levhada küçük kıvrık kanca (Cairns 2)."""
    with g.at(M), g.lvl(1):
        boxr(Drop(g, BACK), -.019, .019, -.044, .020, 0, .005, None, PAINT)
        strap(g, [(0, .010, .006), (0, .034, .010), (0, .046, .021), (0, .044, .034), (0, .030, .042), (0, .012, .040)], w=.036, t=.0045, col=HAND, cls=PAINT, lvl=1, W=(1, 0, 0))
        rv(g, (0, -.024, .005), FWD, .009)


LAYERED = [(.112, .001), (.120, .006), (.121, .015), (.114, .0205), (.120, .026), (.122, .036), (.115, .0415), (.119, .047), (.117, .057), (.106, .064), (.060, .067), (.0, .068), (-.060, .067),
           (-.106, .064), (-.117, .057), (-.119, .047), (-.115, .0415), (-.122, .036), (-.120, .026), (-.114, .0205), (-.121, .015), (-.120, .006), (-.112, .001)]


def cloth(g, path, sec, col, straps, seed, bul=.10, wr=.012, seam=None, scol=LEAS, sw=.017, lap=.0045, end=.86, skew=None, bk=None, U=(1, 0, 0), loops=True, wob=1.0, tab=.050):
    """Bez denk: path = [(yüzeydeki nokta, yüzey normali, boy oranı)], sec = [(yana u, yüzeyden h)] alt dıştan üstten alt içe. Kayışın
    altında (kayış eni kadar düz şeritte) sıkışır, aralarında kabarır, kayıştan uzaklaştıkça sönen boyuna kırışıklar yapar; uçları kat kat
    kapanır. Kayış gergindir: kesitin dış bükey zarfını izler. seam: {kesit noktası: derinlik} boydan dikiş."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    P0 = [Vector(p) for (p, n, t) in path]
    N0 = [Vector(n).normalized() for (p, n, t) in path]
    T0 = [t for (p, n, t) in path]
    L = sum((b - a).length for a, b in zip(P0, P0[1:]))
    bt = sw * 1.35 / L

    def at(t):
        i = max([k for k in range(len(T0) - 1) if T0[k] <= t + 1e-9] or [0])
        v = (t - T0[i]) / (T0[i + 1] - T0[i])
        return P0[i].lerp(P0[i + 1], v), N0[i].lerp(N0[i + 1], v).normalized(), (P0[i + 1] - P0[i]).normalized()
    dt = 1.0 / (len(T0) - 1)
    ts = [t for t in T0 if t in (T0[0], T0[-1]) or all(abs(t - s) > bt + .45 * dt for s in straps)]
    ts = sorted(ts + [s + o for s in straps for o in (-bt - .011, -bt, bt, bt + .011)])
    F = [at(t) for t in ts]
    U = Vector(U)
    m = len(sec)
    hc = sum(h for (_, h) in sec) / m
    f0 = min(1.0, m / 33.0)
    amp = []
    for _ in range(max(1, len(straps))):
        w3 = [(max(3, round(q * f0)), rnd.uniform(0, 6.28), rnd.uniform(.35, .6)) for q in (7, 10, 14)]
        amp.append([sum(c * math.sin(q * 2 * math.pi * k / m + f) for (q, f, c) in w3) for k in range(m)])
    seam = seam or {}

    def pt(p, n, d, t, k):
        u, h = sec[k]
        a = 2 * math.pi * k / m
        e = min(1.0, end + (1 - end) * 4.0 * math.sqrt(max(0.0, min(t, 1 - t))))
        gs = cr = 0.0
        for j, st in enumerate(straps):
            ds = max(0.0, abs(t - st) - bt)
            gs = max(gs, math.exp(-(ds / .022) ** 2))
            cr += wr * math.exp(-(ds / .060) ** 2) * amp[j][k] * (1 - math.exp(-(ds / .014) ** 2))
        w = 1 + wob * (.020 * math.sin(2 * a + ph[0] + 9 * t) + .013 * math.sin(4 * a + ph[1] - 14 * t) + .014 * math.sin(21 * t + ph[2] + a)) * (1 - .6 * gs)
        r = Vector((u, h - hc))
        r = r.normalized() if r.length > 1e-6 else Vector((0, 1))
        dd = cr - seam.get(k, 0.0)
        uu = u * e * w * (1 - .35 * bul * gs) + r.x * dd
        hh = (hc + (h - hc) * e) * w * (1 - bul * gs) + r.y * dd
        q = p + U * uu + n * max(.0015, hh)
        return q + d * skew(u, h, t) if skew else q
    rings = [[tuple(pt(p, n, d, t, k)) for k in range(m)] for ((p, n, d), t) in zip(F, ts)]
    C = [p + n * hc for (p, n, d) in F]

    def out(q):
        c = min(C, key=lambda v: (v - q).length_squared)
        return q - c
    quad_strip(g, rings, col, CANVAS, pat=P_WEAVE, out=out)
    for (i, sg) in ((0, -1), (-1, 1)):
        c, d = C[i], F[i][2] * sg
        rows = [rings[i]] + [[tuple(c.lerp(Vector(p), f) + d * o) for p in rings[i]] for (f, o) in ((.93, .011), (.80, .018), (.735, .007), (.67, .017), (.42, .020), (.355, .010), (.29, .018))]
        quad_strip(g, rows, col, CANVAS, pat=P_WEAVE, closed=True, out=lambda q, d=d: d)
        bm = bmesh.new()
        holed(bm, {}, rows[-1], [], tuple(d))
        g.put(bm, col, CANVAS, P_WEAVE)
    for st in straps:
        p, n, d = at(st)
        c = p + n * hc
        B2 = [((q - p).dot(U), (q - p).dot(n)) for q in (pt(p, n, d, st, k) for k in range(m))]
        sh = [(pt(p, n, d, st, k) - p).dot(d) for k in range(m)]
        s0 = sum(sh) / m
        z2 = hull2([(sec[0][0] + tab, 0.0)] + B2 + [(sec[-1][0] - tab, 0.0)])
        top2 = offset2(z2, -lap)
        low2 = offset2(z2, .002)
        for a_ in (top2, low2):
            a_[0], a_[-1] = (z2[0][0], .0055 if a_ is top2 else .002), (z2[-1][0], .0055 if a_ is top2 else .002)

        def w3(q, o, p=p, n=n, d=d, s0=s0):
            return p + U * q[0] + n * q[1] + d * (s0 + o)
        rows = [[tuple(w3(q, o)) for q in Q] for (Q, o) in ((low2, -sw), (top2, -sw), (top2, sw), (low2, sw))]

        def so(q, c=c, d=d, s0=s0):
            w_ = q - c
            s_ = w_.dot(d) - s0
            return d * (1 if s_ > 0 else -1) if abs(s_) > sw * .8 else w_ - d * w_.dot(d)
        quad_strip(g, rows, scol, LEATHER, out=so)
        kb = bk if bk is not None else m // 3
        k = min(range(1, len(z2) - 1), key=lambda i: (z2[i][0] - B2[kb][0]) ** 2 + (z2[i][1] - B2[kb][1]) ** 2)
        q, q0 = w3(top2[k], 0.0), w3(top2[k - 1], 0.0)
        nn = (q - q0).cross(d)
        nn = nn if nn.dot(q - c) > 0 else -nn
        buckle(g, basis(tuple(q0.lerp(q, .5)), tuple(nn.normalized()), tuple(d)), scol=scol)
        if loops:
            for e_ in (w3(top2[0], 0.0), w3(top2[-1], 0.0)):
                ey = n.cross(d)
                loop_staple(g, FR(e_ - n * .004, d, ey, n), w=.050, r=.0036, h=.014)


class Flat:
    """Lastiğin yere basan yeri düzleşir, yanakları orada hafif şişer (yerel: x dışa, y yukarı, mil ortada)."""

    def __init__(self, g, yg):
        self._g, self._y = g, yg

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        for v in bm.verts:
            s = min(1.0, max(0.0, (-.34 - v.co.y) / .235))
            w = min(1.0, max(0.0, (abs(v.co.x) - .05) / .10))
            if s > 0:
                v.co.x += math.copysign(.017 * s * s * (3 - 2 * s) * w, v.co.x)
            if v.co.y < self._y:
                v.co.y = self._y
        self._g.put(bm, *a, **k)


def arc_path(prof, c, xs, a0, a1, m, lift=.002):
    """Çamurluk yayı boyunca eşit açılı noktalar: teker merkezinden a (derece, öne artı) yönündeki yüzey noktası ve dışa normal."""
    out = []
    for k in range(m + 1):
        a = math.radians(a0 + (a1 - a0) * k / m)
        dz, dy = math.sin(a), math.cos(a)
        r = None
        for i in range(len(prof) - 1):
            (z0, y0), (z1, y1) = prof[i], prof[i + 1]
            ez, ey, qz, qy = z1 - z0, y1 - y0, z0 - c[0], y0 - c[1]
            D = ez * dy - dz * ey
            if abs(D) < 1e-9:
                continue
            u = (dz * qy - dy * qz) / D
            if -1e-6 <= u <= 1 + 1e-6:
                r = (ez * qy - qz * ey) / D
        r = (r if r else .826) + lift
        out.append((Vector((xs, c[1] + r * dy, c[0] + r * dz)), Vector((0, dy, dz)), k / m))
    return out


def chain(g, pts, lvl=2, col=STEEL_C):
    """İnce zincir: baklalar sırayla yassı ve dik."""
    P = [Vector(p) for p in smooth3(pts, 8)]
    seg = [0.0]
    for a, b in zip(P, P[1:]):
        seg.append(seg[-1] + (b - a).length)
    n = max(2, int(seg[-1] / .0185))
    for k in range(n):
        s = seg[-1] * (k + .5) / n
        i = min(max(j for j in range(len(seg)) if seg[j] <= s), len(P) - 2)
        d = (P[i + 1] - P[i]).normalized()
        p = P[i].lerp(P[i + 1], (s - seg[i]) / max(1e-9, seg[i + 1] - seg[i]))
        ez = Vector((0, 0, 1))
        ey = ez.cross(d).normalized()
        with g.at(FR(p, d, ey, d.cross(ey))):
            box(g, (0, 0, 0), (.0235, .013, .0045) if k % 2 else (.0235, .0045, .013), col, STEEL, lvl=lvl)


def roll_sec(rx, rn, n=19):
    """Yüzeye oturan rulonun kesiti: üstü yuvarlak, altı yassı."""
    out = [(.62 * rx, .003)]
    for k in range(n):
        a = math.radians(-48 + 276 * k / (n - 1))
        ca, sa = math.cos(a), math.sin(a)
        p = .74 if sa > 0 else .50
        out.append((rx * math.copysign(abs(ca) ** p, ca), rn + rn * math.copysign(abs(sa) ** p, sa)))
    out.append((-.62 * rx, .003))
    return out


PACKSEC = [(.168, .003), (.194, .016), (.202, .042), (.196, .074), (.172, .100), (.122, .113), (.064, .110), (.024, .098), (.004, .078), (-.010, .100), (-.036, .122), (-.088, .137), (-.140, .135),
           (-.176, .112), (-.190, .070), (-.186, .026), (-.162, .003)]
PACKSEC = [(a, max(.002, b)) for (a, b, _) in smooth3([(a, b, 0.0) for (a, b) in PACKSEC], 2)]


def hull2(pts):
    """Alt ucu ilk, öbür alt ucu son nokta olan kesitin dış bükey zarfı (ilkten sona, üstten)."""
    P = sorted(set((round(a, 6), round(b, 6)) for (a, b) in pts))

    def half(Q):
        o = []
        for p in Q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 1e-12:
                o.pop()
            o.append(p)
        return o
    lo, up = half(P), half(P[::-1])
    H_ = lo[:-1] + up[:-1]
    s = H_.index((round(pts[0][0], 6), round(pts[0][1], 6)))
    H_ = H_[s:] + H_[:s]
    e = H_.index((round(pts[-1][0], 6), round(pts[-1][1], 6)))
    return H_[:e + 1]


def shovel(g):
    """Kürek (sol arka yan): ağzı arkada-aşağıda geniş askı bandının altında, sapı güverteye doğru; levhanın içe bükümünü kiriş gibi
    atlar, bandı ve kelepçesi levhaya oturur (pafta 3, Cairns 5, kullanıcı görüntüsü 3)."""
    zc, yc, th = -2.450, 1.205, math.radians(27)

    def S_(a):
        return SM(zc + a * math.cos(th), yc + a * math.sin(th))
    a0, a1 = -.170, .752
    p0, p1 = S_(a0).translation, S_(a1).translation
    ex = (p1 - p0).normalized()
    n = sum((Vector((S_(a)[0][2], S_(a)[1][2], S_(a)[2][2])) for a in (a0, .30, a1)), Vector((0, 0, 0)))
    n = (n - ex * n.dot(ex)).normalized()

    def hgt(a):
        return (p0 + ex * (a - a0) - S_(a).translation).dot(n)
    lift = max(0.0, max(-hgt(a0 + (a1 - a0) * k / 24) for k in range(25))) + .002

    def gap(a):
        return hgt(a) + lift
    with g.at(FR(p0 + n * lift - ex * a0, ex, n.cross(ex), n)):
        slab(g, [(.125, -.040), (.125, .040), (.105, .098), (.020, .104), (-.080, .088), (-.140, .046), (-.166, 0.0), (-.140, -.046), (-.080, -.088), (.020, -.104), (.105, -.098)], [], .006, .0110, 'xy',
             STEEL_C, STEEL)
        with g.lvl(1):
            prism(g, [(.115, -.014), (.115, .014), (.010, .006), (-.050, .0), (.010, -.006)], .0110, .0185, 'xy', STEEL_C, STEEL)
        cylp(g, (.070, 0, .017), (.250, 0, .026), .0195, STEEL_C, STEEL, n=10, r2=.0185)
        cylp(g, (.230, 0, .026), (.660, 0, .026), .0165, WOODH, WOOD, n=10)
        tube(g, [(.655, 0, .026), (.680, -.036, .026), (.726, -.056, .026), (.748, -.050, .026), (.748, .050, .026), (.726, .056, .026), (.680, .036, .026), (.655, 0, .026)], .0110, WOODH, WOOD, n=7, caps=False)
    # geniş askı bandı: iki ucu cıvatalı levha
    with g.at(S_(-.075) @ Rz(th)):
        t = gap(-.075) + .034
        strap(g, [(0, .160, .004), (0, .132, t * .60), (0, .080, t * .93), (0, 0, t), (0, -.080, t * .93), (0, -.132, t * .60), (0, -.160, .004)], w=.070, t=.0055, col=None, cls=PAINT, lvl=0, W=(1, 0, 0))
        with g.lvl(1):
            for sg in (-1, 1):
                boxr(Drop(g, BACK), -.039, .039, sg * .168 - .020, sg * .168 + .020, -.004, .006, None, PAINT)
                for da in (-.024, .024):
                    nut(g, (da, sg * .172, .006), FWD, .014, lvl=2)
    # U köprülü kelepçe
    with g.at(S_(.470) @ Rz(th)), g.lvl(1):
        t = gap(.470) + .026 + .0165
        boxr(Drop(g, BACK), -.028, .028, -.048, .048, -.004, .006, None, PAINT)
        boxr(g, -.014, .014, -.026, .026, .004, max(.006, t - .034), None, PAINT)
        strap(g, [(0, .040, .006), (0, .030, t - .010), (0, .014, t + .003), (0, -.014, t + .003), (0, -.030, t - .010), (0, -.040, .006)], w=.036, t=.005, col=HAND, cls=PAINT, lvl=1, W=(1, 0, 0))
        cyl(g, (0, .0, t + .009), .008, .018, 'z', STEEL_C, STEEL, n=6)


def vehicle(g):
    hull(g)
    welds(g)
    vision_doors(g)
    roof(g)
    front(g)
    fenders(g)
    sides(g)
    deck_fittings(g)
    intake(g)
    engine_deck(g)
    rear(g)
    with g.at(MIR):
        stow_right(g)
    stow_left(g)
    antennas(g)
    with g.lvl(1):                              # alttan görünen takım: uzak görünüşte üçgen harcamasın
        chassis(g)
    wheels(g)
