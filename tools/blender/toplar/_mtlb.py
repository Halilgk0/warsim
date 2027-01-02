# MT-LB (çok amaçlı hafif zırhlı paletli çekici) gövdesi ve yürüyüş takımı (2027-01-02): Strela-10 (strela10) için kuruldu; aynı gövde
# başka boyayla (Sovyet sürümü) da kullanılabilir. Boya rengi modülün BOYA'sından gelir; burada yalnız eşleri (maske renkleri) türetilir.
#
# Ölçüler (m): gövde boyu 6,45, genişlik 2,85, palet eni 0,35, yere basan boy 3,70, yerden yükseklik 0,40 (yayımlanmış); öbür ölçüler kullanıcının beş
# görselinden ve müze fotoğraflarından (St. Petersburg Topçu Müzesi, Ürdün Kraliyet Tank Müzesi) okundu. Yürüyüş takımı: altı basınçlı
# yıldız yürüyüş tekeri (dönüş makarası yok), zincir dişlisi önde (15 diş), avara arkada; her baklada iki kılavuz dişi, teker aralarında.
# Eksenler: x yan (+x aracın solu), y yukarı, z ileri; köken fırlatıcının dönüş ekseni (önden 5. tekerin üstü).
import math
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
from _sovpalet import *
from _sovpalet import _side_frame, _lerp_prof

# ---------------------------------------------------------------- gövde kesitleri
HXB, YSP = 1.42, 1.055                 # yan levhanın altı (sponson altı)
YV = 1.470                             # omuz (yan levha ile eğik çatı kenarının birleşimi)
XR, YR = 0.837, 1.655                  # çatının düz kısmının kenarı, çatı
ZR = -1.90                             # arka levha
ZCB, ZCV, ZRF, ZFA = 2.325, 2.292, 2.385, 2.18   # yanak sınırı: altta, omuzda, çatıda; çatı pahının önü
ZFR = 2.985                            # çatının ön kenarı
ZGT, YGT = 3.248, 1.45                 # dik ön levhanın altı
ZN, YN = 4.437, 1.227                  # burun sırtı
ZLB, YLB = 3.960, 0.500                # alt ön levhanın altı
ZBF, YB = 3.54, 0.385                  # karnın önü, karın
HXL = 0.970                            # alt gövde yanı
YRB, ZRB = 0.60, -1.35                 # arka levhanın altı, karnın arkası


def yf(z):
    """Ön çamurluğun üstü: öne doğru hafif yükselir (görsellerde 1,05'ten 1,14'e)."""
    return 1.054 + (z - 2.40) * 0.042


def xch(y, z):
    """Ön yan levha (yanak) tek düzlemdir: o düzlemde |x|."""
    return HXB - 0.4054 * (y - YSP) - 0.2560 * (z - ZCB)


HXV = xch(YV, ZCV)                     # omuzun |x|'i (1,2595)
N_SIDE = Vector((YV - YSP, HXB - HXV, 0.0)).normalized()
N_SLOPE = Vector((YR - YV, HXV - XR, 0.0)).normalized()
N_CHEEK = Vector((1.0, 0.4054, 0.2560)).normalized()

# ---------------------------------------------------------------- yürüyüş takımı
TXC = 1.25
SPEC = TrackSpec(pitch=0.111, width=0.35, ein=0.010, eout=0.010, grouser=0.016, horn=(0.082, 0.030, 0.056), knuckle=0.014,
                 window=True, twin_horn=True, gw=0.012, paths=(0.0, 0.075))
HO = 0.098                             # kılavuz dişlerinin palet ortasından uzaklığı
TRX, TRZ = (0.021, 0.083), (-0.034, 0.029)   # bakla kaburgasının köşeleri: |x|'i ve bakla boyunca yeri (ortada, uçta)
RW = 0.335
YW = SPEC.grouser + SPEC.eout + SPEC.ein + RW        # 0,371
ZW = (2.96, 2.22, 1.48, 0.74, 0.0, -0.74)
WW = 0.140                             # yürüyüş tekerinin eni
DZ = {1: -0.037, -1: 0.037}            # burulma çubukları yan yana: sol tekerler sağdakilerden 7,5 cm geride (iki yan görselde ölçüldü)
ZS, YS, TEETH = 3.713, 0.668, 15
ZI, YI, RI = -1.50, 0.56, 0.272
VANE = math.radians(36.8)              # dalga kıran levhanın dikten öne yatıklığı (dış yüzü aşağı bakan yüz sayılmasın: dokusu tam yoğunlukta)


def twins(h):
    """Boyanın gözle ayırt edilemeyen eşleri: boya kancasının maskeleri (elle aşınan, kaynak, ızgara, yıpranmış sac kenarı)."""
    return dict(hand=h + 1, weld=h + 0x100, grille=h + 0x10000, sheet=h - 1)


# ---------------------------------------------------------------- ince pah yok
# 3,5 mm'den küçük geometri pahları atılır: kenarı normal haritası yuvarlıyor (BEVEL), pah şeritleri ise binlerce ince UV adası ediyordu.
BEV_MIN = 0.0036


def _thin(f):
    def w(g, *a, **k):
        if 0 < k.get('bev', 0.0) < BEV_MIN:
            k['bev'] = 0.0
        return f(g, *a, **k)
    return w


box, boxr, prism, plate, hexa, cyl = (_thin(f) for f in (box, boxr, prism, plate, hexa, cyl))


# ================================================================ küçük yardımcılar
def X(s, a, b):
    return (a, b) if s > 0 else (-b, -a)


def sheet(g, P, polys, col=None, cls=PAINT, pat=None, lvl=None):
    """Ortak köşeli tek yüzlü levhalar: P noktalar, polys [(köşe sıraları, dış yön)]."""
    bm = bmesh.new()
    vs = [bm.verts.new(tuple(p)) for p in P]
    for idx, o in polys:
        f = bm.faces.new([vs[i] for i in idx])
        f.normal_update()
        if f.normal.dot(Vector(o)) < 0:
            f.normal_flip()
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    g.put(bm, col, cls, pat, lvl=lvl)


def plane_frame(A, B, flip=False):
    """(z, y) kesitinde A→B eğik levhanın çerçevesi: köken A'da (x=0), yerel x yan (flip: -x), y levha boyunca, z dış normal."""
    A, B = Vector(A), Vector(B)
    d = (B - A).normalized()
    v = Vector((0, d.y, d.x))
    xa = Vector((-1, 0, 0)) if flip else Vector((1, 0, 0))
    w = xa.cross(v)
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = xa[r_], v[r_], w[r_]
    return Tr(0, A.y, A.x) @ M, (B - A).length


def side_x(y):
    return HXB - (y - YSP) * (HXB - HXV) / (YV - YSP)


def slope_y(x):
    return YR - (abs(x) - XR) * (YR - YV) / (HXV - XR)


def on_side(s, y, z, off=0.0):
    """Yan levhadaki nokta: yerel z dış normal, y levha boyunca yukarı, x bakana göre sağa."""
    n = Vector((s * N_SIDE.x, N_SIDE.y, 0))
    return basis(Vector((s * side_x(y), y, z)) + n * off, n, (0, 1, 0))


def on_slope(s, x, z, off=0.0):
    n = Vector((s * N_SLOPE.x, N_SLOPE.y, 0))
    return basis(Vector((s * x, slope_y(x), z)) + n * off, n, (-s, 0.2, 0))


def on_cheek(s, y, z, off=0.0):
    n = Vector((s * N_CHEEK.x, N_CHEEK.y, N_CHEEK.z))
    return basis(Vector((s * xch(y, z), y, z)) + n * off, n, (0, 1, 0))


def side_pt(s, y, z, off=0.0):
    """Yan yüzün (z'ye göre yanak ya da yan levha) üstündeki nokta, dışa off kadar."""
    if z > ZCV + 0.06 * (YV - y):
        n = Vector((s * N_CHEEK.x, N_CHEEK.y, N_CHEEK.z))
        return Vector((s * xch(y, z), y, z)) + n * off
    n = Vector((s * N_SIDE.x, N_SIDE.y, 0))
    return Vector((s * side_x(y), y, z)) + n * off


def smooth(pts, n=3):
    """Catmull-Rom ile yumuşatılmış çizgi (halat, hortum)."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return out


def plate_on(g, M, poly, t, col=None, cls=PAINT, bev=0.0, holes=(), lvl=None, pat=None, seg=1):
    """M düzlemine oturan levha (alt yüzü atılır): poly yerel (x, y), kalınlık t."""
    with g.at(M):
        plate(Drop(g, (0, 0, -1)), poly, list(holes), 0.0, t, 'xy', col, cls, bev=bev, seg=seg, lvl=lvl, pat=pat)


def box_on(g, M, c, s, col=None, cls=PAINT, bev=0.0, lvl=None, pat=None):
    """M düzlemine oturan kutu: c yerel taban ortası (x, y), s (en, boy, yükseklik)."""
    with g.at(M):
        box(Drop(g, (0, 0, -1)), (c[0], c[1], s[2] / 2), s, col, cls, bev=bev, lvl=lvl, pat=pat)


def rod(g, pts, r, col=None, cls=PAINT, n=8, lvl=None):
    tube(g, pts, r, col, cls, n=n, lvl=lvl)


# ================================================================ gövde
def hull(g, T):
    """Kaynaklı zırh gövde: tek yüzlü kapalı kabuk, levha birleşimlerinde kaynak dikişi."""
    x1, x2, x3, x4 = xch(YR, ZRF), xch(YR, ZFR), xch(YGT, ZGT), xch(YN, ZN)
    zf = ZCB + (HXB - HXL) / 0.2560                       # yanağın alt gövde yanına değdiği yer (sponson altında)
    kz = (ZN - ZLB) / (YN - YLB)
    yc = YSP
    for _ in range(20):
        zc = ZN - (YN - yc) * kz
        yc = YSP + (HXB - HXL - 0.2560 * (zc - ZCB)) / 0.4054
    for s in (-1, 1):
        o = (s, 0.4, 0.3)
        A, B, C_, D_, E, F, G, H = ((s * HXB, YSP, ZCB), (s * HXV, YV, ZCV), (s * x1, YR, ZRF), (s * x2, YR, ZFR), (s * x3, YGT, ZGT),
                                    (s * x4, YN, ZN), (s * HXL, yc, zc), (s * HXL, YSP, zf))
        sheet(g, [A, B, C_, D_, E, F, G, H], [((0, 7, 5, 4, 1), o), ((7, 6, 5), o), ((1, 4, 3, 2), o)])
        sheet(g, [A, (s * HXB, YSP, ZR), (s * HXV, YV, ZR), B], [((0, 1, 2, 3), (s, 0.3, 0))])
        sheet(g, [(s * XR, YR, ZR), (s * XR, YR, ZFA), B, (s * HXV, YV, ZR), C_], [((0, 1, 2, 3), (s, 1, 0)), ((1, 4, 2), (s, 1, 0))])
        sheet(g, [(s * HXL, YSP, ZR), (s * HXB, YSP, ZR), A, H], [((0, 1, 2, 3), (0, -1, 0))])
        sheet(g, [(s * HXL, YSP, ZR), (s * HXL, YRB, ZR), (s * HXL, YB, ZRB), (s * HXL, YB, ZBF), (s * HXL, YLB, ZLB), G, H], [((0, 1, 2, 3, 4, 5, 6), (s, 0, 0))])
        w = T['weld']
        weld(g, [(s * HXV, YV, ZR), B], col=w)
        weld(g, [(s * XR, YR, ZR), (s * XR, YR, ZFA), C_], r=0.005, col=w)
        weld(g, [A, B, C_], col=w, r=0.008)
        weld(g, [(s * HXB, YSP, ZR), A], col=w)
        weld(g, [D_, E, F, G], r=0.006, col=w)
        zb = 0.491 if s > 0 else 0.394
        weld(g, [side_pt(s, YSP, zb), side_pt(s, YV, zb)], col=w)
        weld(g, [side_pt(s, yf(3.86), 3.86), side_pt(s, YGT - (3.86 - ZGT) * 0.18279 - 0.002, 3.86)], r=0.005, col=w)
        weld(g, [(s * HXV, YV, ZR), (s * HXB, YSP, ZR)], r=0.005, col=w)
        weld(g, [(s * XR, YR, ZR), (s * HXV, YV, ZR)], r=0.005, col=w)
    # çatı, ön levhalar, karın
    sheet(g, [(-XR, YR, ZR), (XR, YR, ZR), (XR, YR, ZFA), (x1, YR, ZRF), (x2, YR, ZFR), (-x2, YR, ZFR), (-x1, YR, ZRF), (-XR, YR, ZFA)],
          [((0, 1, 2, 7), (0, 1, 0)), ((7, 2, 3, 4, 5, 6), (0, 1, 0))])
    sheet(g, [(-x2, YR, ZFR), (x2, YR, ZFR), (x3, YGT, ZGT), (-x3, YGT, ZGT)], [((0, 1, 2, 3), (0, 1, 1))])
    sheet(g, [(-x3, YGT, ZGT), (x3, YGT, ZGT), (x4, YN, ZN), (-x4, YN, ZN)], [((0, 1, 2, 3), (0, 1, 0.2))])
    sheet(g, [(-x4, YN, ZN), (x4, YN, ZN), (HXL, yc, zc), (HXL, YLB, ZLB), (-HXL, YLB, ZLB), (-HXL, yc, zc)], [((0, 1, 2, 3, 4, 5), (0, -0.5, 1))])
    sheet(g, [(-HXL, YB, ZRB), (HXL, YB, ZRB), (HXL, YB, ZBF), (-HXL, YB, ZBF), (HXL, YRB, ZR), (-HXL, YRB, ZR), (HXL, YLB, ZLB), (-HXL, YLB, ZLB)],
          [((0, 1, 2, 3), (0, -1, 0)), ((0, 1, 4, 5), (0, -1, -0.4)), ((3, 2, 6, 7), (0, -1, 0.3))])
    weld(g, [(-HXL, YLB, ZLB), (HXL, YLB, ZLB)], r=0.007, col=T['weld'])
    for s in (-1, 1):
        weld(g, [(s * HXL, YLB, ZLB), (s * HXL, yc, zc), (s * x4, YN, ZN)], r=0.006, col=T['weld'])
    weld(g, [(-x3, YGT, ZGT), (x3, YGT, ZGT)], r=0.006, col=T['weld'])
    weld(g, [(-x4, YN, ZN), (x4, YN, ZN)], r=0.007, col=T['weld'])
    weld(g, [(-x2, YR, ZFR), (x2, YR, ZFR)], r=0.005, col=T['weld'])
    # arka levha
    sheet(g, [(-HXL, YRB, ZR), (HXL, YRB, ZR), (HXL, YSP, ZR), (HXB, YSP, ZR), (HXV, YV, ZR), (XR, YR, ZR), (-XR, YR, ZR), (-HXV, YV, ZR),
              (-HXB, YSP, ZR), (-HXL, YSP, ZR)], [((0, 1, 2, 9), (0, 0, -1)), ((9, 2, 3, 4, 5, 6, 7, 8), (0, 0, -1))])
    weld(g, [(-HXL, YRB, ZR), (HXL, YRB, ZR)], r=0.007, col=T['weld'])


# ================================================================ palet
def track_mt(g, xc, side, pins, spec, ho=HO, col=TRACK_C, cls=TRACK_K):
    """MT-LB paleti: ortak track() gibi kesintisiz kuşak; her baklanın tırnağı görsellerdeki gibi uçlarda enine, ortaya doğru çapraz inen kaburga, tekerin
    iki yanından geçen iki kılavuz dişi; dış yanda pim başları (düzey 2). Delikler, çaprazlar ve ek yerleri dokuda."""
    W = spec.width
    n = len(pins)
    gh, gw = spec.grouser, spec.gw
    xs = (-W / 2, -TRX[1], -TRX[0], TRX[0], TRX[1], W / 2)
    zz = (TRZ[1], TRZ[1], TRZ[0], TRZ[0], TRZ[1], TRZ[1])    # kaburganın bakla boyunca kayması: uçlarda ileride, ortada geride

    def section(h, k=0.0):
        e = spec.eout + h
        return [(xs[j], e, k * zz[j]) for j in range(6)] + [(W / 2, -spec.ein, 0.0), (-W / 2, -spec.ein, 0.0)]

    rings = []
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        u_avg = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        n_avg = Vector((u_avg.y, -u_avg.x))
        L = (p1 - p0).length
        u = (p1 - p0) / L
        nn = Vector((u.y, -u.x))
        TRACK_LINKS.append((xc, W, (p0.x, p0.y), (p1.x, p1.y), spec.eout, spec))
        rings.append([(xc + a_, p0.y + b_ * n_avg.y, p0.x + b_ * n_avg.x) for (a_, b_, _) in section(0.0)])
        for (t, h) in ((0.5 - (gw / 2 + gh * 0.8) / L, 0.0), (0.5 - gw / 2 / L, gh), (0.5 + gw / 2 / L, gh), (0.5 + (gw / 2 + gh * 0.8) / L, 0.0)):
            q = p0 + (p1 - p0) * t
            rings.append([(xc + a_, q.y + b_ * nn.y + k_ * u.y, q.x + b_ * nn.x + k_ * u.x) for (a_, b_, k_) in section(h, 1.0)])
    m, k_ = len(rings), len(rings[0])
    step = 25
    for i0 in range(0, m, step):
        bm = bmesh.new()
        R_ = [[bm.verts.new(p) for p in rings[(i0 + j) % m]] for j in range(min(step, m - i0) + 1)]
        for A, B in zip(R_, R_[1:]):
            for k in range(k_):
                k2 = (k + 1) % k_
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, col, cls)
    hh, hw, hl = spec.horn
    SW = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        u = (p1 - p0)
        u.normalize()
        nn = Vector((u.y, -u.x))
        c = (p0 + p1) / 2
        M = Matrix.Identity(4)
        A_, N_ = Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
        for r_ in range(3):
            M[r_][0], M[r_][1], M[r_][2] = (1, 0, 0)[r_], A_[r_], N_[r_]
        with g.at(Tr(xc, c.y, c.x) @ M):
            for sx in (side, -side):
                hx = sx * ho
                # diş: dışa bakan, ortası sırtlı iki yüz (35°: UV'de tek ada); tekere bakan arka yüzü görünmez, çizilmez
                b0, b1 = -spec.ein + 0.001, -spec.ein - hh
                surf(g, [[(hx - side * 0.010, -hl / 2, b0), (hx + side * 0.010, 0.0, b0), (hx - side * 0.010, hl / 2, b0)],
                         [(hx - side * 0.005, -hl * 0.24, b1), (hx + side * 0.0045, 0.0, b1), (hx - side * 0.005, hl * 0.24, b1)]], col, cls, lvl=1 if sx == side else 2, out=(None, (side, 0, 0)))
            # pim başı: bakla ucunda basık koni (tek ada)
            xe = side * (W / 2)
            lathe(g, (xe, -(p1 - p0).length / 2, 0.000), 'x', [(0.0185, -side * 0.001), (0.0085, side * 0.0085), (0.0, side * 0.0100)], col, cls, n=7, lvl=1)


def roadwheel_star(g, xc, side, c, R=RW, w=WW, petals=12, phase=0.0):
    """Basınçlı yıldız yürüyüş tekeri: ince lastik bandaj, aşınmış çelik jant halkası, 12 yapraklı çanak disk (yapraklar dışbükey,
    aralarında göbeğe doğru derinleşen dar oluklar), cıvatalı göbek kapağı."""
    b = w / 2
    RT, RD = R - 0.034, R - 0.067                          # lastiğin ve çelik halkanın iç yarıçapı
    with g.at(_side_frame(xc, side, c)):
        tyre = [(RT, -b + 0.004), (R - 0.008, -b), (R, -b + 0.014), (R, b - 0.014), (R - 0.008, b), (RT, b - 0.004)]
        lathe_s(g, (0, 0, 0), 'x', tyre, RUBBER_C, RUBBER, n=32, sectors=4)
        lathe(g, (0, 0, 0), 'x', [(RT, b - 0.006), (RT - 0.002, b + 0.002), (RD + 0.006, b + 0.002), (RD, b - 0.004), (RD - 0.009, b - 0.023)], WHEELRIM, PAINT, n=32)   # iç kenarı çanağın altına girer: arada aralık kalmaz
        # çanak: (yarıçap, yaprak sırtı, oluk derinliği)
        rows = ((RD - 0.004, b - 0.018, 0.0), (0.236, b - 0.020, 0.001), (0.205, b - 0.020, 0.012), (0.155, b - 0.018, 0.024), (0.114, b - 0.021, 0.026), (0.097, b - 0.026, 0.018))
        dA = 2 * math.pi / petals
        grid = []
        for (r, x0, d) in rows:                             # oluğun açısal yarı eni dışa doğru daralır
            row = []
            for k in range(petals):
                a0 = phase + dA * k
                hw = min(0.20, 0.0170 / r * (1.0 if r < 0.15 else max(0.28, (0.245 - r) / 0.095 * 0.75 + 0.25))) if r < 0.236 else 0.05
                for (da, ff) in ((0.0, 1.0), (hw, 0.10), (dA * 0.5, -0.06), (dA - hw, 0.10)):
                    row.append((x0 - d * ff, r * math.sin(a0 + da), r * math.cos(a0 + da)))
            grid.append(row)
        surf(g, grid, closed_u=True, out=(None, (1, 0, 0)))
        lathe(g, (0, 0, 0), 'x', [(0.099, b - 0.040), (0.097, b - 0.012), (0.090, b - 0.004), (0.060, b - 0.002), (0.056, b + 0.010), (0.040, b + 0.018)], n=20)     # halkanın içi altıgen kapağın altına girer
        lathe(g, (0, 0, 0), 'x', [(0.050, b + 0.016), (0.044, b + 0.026), (0.0, b + 0.028)], n=6)
        with g.lvl(2):
            nut_ring(g, (b - 0.0035, 0, 0), (1, 0, 0), 0.076, 6, 0.015, a0=0.3 + phase)
            nut(g, (b + 0.027, 0, 0), (1, 0, 0), 0.018)
        # iç yüz sade
        lathe(g, (0, 0, 0), 'x', [(RT, -b + 0.006), (RT - 0.014, -b - 0.002), (0.22, -b + 0.022), (0.12, -b + 0.030), (0.09, -b + 0.004), (0.0, -b + 0.002)],
              n=18, lvl=1)


def sprocket_mt(g, xc, side, c, Rp, teeth=TEETH, phase=0.0, xo=0.166, th=0.024, hub_x=HXL):
    """Zincir dişlisi (önde): iki dişli çember, geniş üçgen dişler (ortaları çökük), cıvatalı halka, derin konik çanak, göbek kapağı."""
    z, y = c
    Rt = Rp + 0.053
    dA = 2 * math.pi / teeth
    rr_root = Rp - 0.020
    pts = []
    for k in range(teeth):
        t0 = phase + k * dA
        for (rr, da) in ((rr_root, -0.030), (rr_root, 0.030), (rr_root + 0.010, 0.064), (Rt - 0.010, dA / 2 - 0.034), (Rt, dA / 2 - 0.013),
                         (Rt, dA / 2 + 0.013), (Rt - 0.010, dA / 2 + 0.034), (rr_root + 0.010, dA - 0.064)):
            pts.append((z + rr * math.cos(t0 + da), y + rr * math.sin(t0 + da)))
    per = 8
    RI_ = 0.186
    halves = []
    for (k0, k1) in ((0, teeth // 2), (teeth // 2, teeth)):
        outer = pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]]
        a_s, a_e = phase + k0 * dA - 0.030, phase + k1 * dA - 0.030
        inner = [(z + RI_ * math.cos(a_s + (a_e - a_s) * j / 11), y + RI_ * math.sin(a_s + (a_e - a_s) * j / 11)) for j in range(12)]
        halves.append(outer + inner[::-1])
    for sgn in (1, -1):
        x0 = xc + side * sgn * xo - th / 2
        for hp in halves:
            plate(Split(g, 50), hp, [], x0, x0 + th, 'zy', bev=0.004 if sgn > 0 else 0.0, lvl=None if sgn > 0 else 1)
    xf = xo + th / 2
    with g.at(_side_frame(xc, side, c)):
        lathe(g, (0, 0, 0), 'x', [(0.236, xf - 0.001), (0.233, xf + 0.008), (0.194, xf + 0.008), (0.190, xf + 0.014), (0.180, xf + 0.014), (0.174, xf + 0.006),
                                  (0.122, xf - 0.088), (0.100, xf - 0.108), (0.098, xf - 0.125)], n=32)
        lathe(g, (0, 0, 0), 'x', [(0.099, xf - 0.122), (0.086, xf - 0.112), (0.084, xf - 0.052), (0.078, xf - 0.046), (0.048, xf - 0.045), (0.046, xf - 0.026), (0.040, xf - 0.021),
                                  (0.0, xf - 0.020)], n=22)
        with g.lvl(2):
            for k in range(teeth):
                a = phase + (k + 0.5) * dA
                lathe(g, (xf + 0.008, 0.213 * math.sin(a), 0.213 * math.cos(a)), 'x', [(0.0125, 0.0), (0.0110, 0.007), (0.0, 0.011)], n=7)
            nut_ring(g, (xf - 0.045, 0, 0), (1, 0, 0), 0.064, 8, 0.015)
        lathe(g, (0, 0, 0), 'x', [(0.170, -xo), (0.170, xo)], n=22, lvl=1)
        L_ = abs(xc) - xo - th / 2 - hub_x
        cyl(g, (-xo - th / 2 - L_ / 2, 0, 0), 0.155, L_ + 0.01, 'x', n=22, bev=0.008, lvl=1)


def idler_mt(g, xc, side, c, R=RI, w=0.150, ribs=6, phase=0.0):
    """Avara (arkada): iki jant arasında dişlerin geçtiği boşluk; altı kaburgalı, altı delikli disk, cıvatalı göbek."""
    b = w / 2
    with g.at(_side_frame(xc, side, c)):
        for (sg, lv) in ((1, None), (-1, 1)):
            x0, x1 = (b - 0.044, b) if sg > 0 else (-b, -b + 0.044)
            lathe(g, (0, 0, 0), 'x', [(R - 0.034, x0 + 0.004), (R - 0.006, x0), (R, x0 + 0.006), (R, x1 - 0.006), (R - 0.006, x1), (R - 0.028, x1 - 0.002), (R - 0.034, x1 - 0.010)],
                  n=36, closed=True, lvl=lv)
        holes = []
        for k in range(ribs):
            a = phase + math.pi / 6 + 2 * math.pi * k / ribs
            holes.append([(0.170 * math.cos(a) + 0.045 * math.cos(2 * math.pi * j / 14), 0.170 * math.sin(a) + 0.045 * math.sin(2 * math.pi * j / 14)) for j in range(14)][::-1])
        disc = circle(0, 0, R - 0.032, 36)
        plate(g, disc, holes, b - 0.032, b - 0.020, 'zy', bev=0.0025)
        plate(g, disc, holes, -b + 0.020, -b + 0.030, 'zy', lvl=1)
        for k in range(ribs):
            a = phase + 2 * math.pi * k / ribs
            cs, sn = math.cos(a), math.sin(a)
            secs = []
            for (rr, hw, hh) in ((0.080, 0.021, 0.014), (0.165, 0.016, 0.014), (R - 0.040, 0.016, 0.012)):
                secs.append([(b - 0.021 + ht, rr * sn + hx * cs, rr * cs - hx * sn) for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.8, hh), (-hw * 0.8, hh))])
            loft(g, secs, lvl=1)
        lathe(g, (0, 0, 0), 'x', [(0.094, b - 0.022), (0.092, b - 0.002), (0.086, b + 0.002), (0.064, b + 0.003), (0.056, b + 0.014), (0.036, b + 0.024), (0.014, b + 0.027), (0.0, b + 0.027)], n=26)
        with g.lvl(2):
            nut_ring(g, (b + 0.0025, 0, 0), (1, 0, 0), 0.076, 8, 0.014)
            nut(g, (b + 0.026, 0, 0), (1, 0, 0), 0.014)
        cyl(g, (0, 0, 0), 0.070, w - 0.06, 'x', n=16, lvl=1)
        lathe(g, (0, 0, 0), 'x', [(0.090, -b + 0.022), (0.080, -b + 0.004), (0.0, -b + 0.002)], n=18, lvl=1)


def running_gear(g):
    for s in (-1, 1):
        xc = s * TXC
        zw = [z + DZ[s] for z in ZW]
        nodes = [((ZI, YI), RI + SPEC.ein, 0.0)] + [((z, YW), RW + SPEC.ein, 0.0) for z in zw[::-1]] + [((ZS, YS), ('S', TEETH), 0.0)]
        yt = YW + RW + SPEC.ein
        top = [((zw[1], yt), 0.020), ((zw[2], yt), 0.008), ((zw[3], yt), 0.007), ((zw[4], yt), 0.008), (None, 0.022)]
        pins, pitch, nd = track_pins(nodes, SPEC, top=top)
        track_mt(g, xc, s, pins, SPEC)
        Rp = pitch / (2 * math.sin(math.pi / TEETH))
        ph = sprocket_phase(pins, (ZS, YS), Rp)
        sprocket_mt(g, xc, s, (ZS, YS), Rp, phase=ph)
        idler_mt(g, xc, s, (ZI, YI))
        for i, z in enumerate(zw):
            roadwheel_star(g, xc, s, (z, YW), phase=0.11 * i + (0.1 if s > 0 else 0.0))
            arm_mt(g, s, z, shock=i in (0, 5))
        # avara krankı ve gergi kolu (öne, yatay)
        with g.lvl(1):
            xi = s * (TXC - 0.075)
            hexa(g, [(s * HXL, YI - 0.065, ZI - 0.03), (xi, YI - 0.065, ZI - 0.03), (xi, YI + 0.035, ZI - 0.03), (s * HXL, YI + 0.035, ZI - 0.03),
                     (s * HXL, YI - 0.085, ZI + 0.44), (xi, YI - 0.085, ZI + 0.44), (xi, YI - 0.005, ZI + 0.44), (s * HXL, YI - 0.005, ZI + 0.44)])
            cylp(g, (s * HXL, YI, ZI), (xi + s * 0.004, YI, ZI), 0.055, n=14)
        if s > 0:
            print('PALET', len(pins), 'bakla, adim', round(pitch, 4), 'Rp', round(Rp, 4))


def arm_mt(g, s, z, shock=False):
    """Burulma çubuğu kolu: gövde yanındaki yataktan (tekerin önünde) göbeğe; üstünde dayanma takozu, uçtaki tekerlerde amortisör."""
    pz, py = z + 0.345, YW + 0.155
    xa, xb = X(s, HXL, TXC - WW / 2 + 0.012)
    with g.lvl(1):
        P = []
        for (zz, yy, hh) in ((pz, py, 0.082), (z, YW, 0.068)):
            for (dx, dh) in ((xa, -1), (xb, -1), (xb, 1), (xa, 1)):
                P.append((dx, yy + dh * hh * 0.5, zz))
        hexa(g, P)
        cylp(g, (s * HXL, py, pz), (s * (TXC - WW / 2 + 0.016), py, pz), 0.054, n=12)
        boxr(Drop(g, (-s, 0, 0)), *X(s, HXL, HXL + 0.16), YW + 0.235, YW + 0.262, z - 0.02, z + 0.17)
        boxr(Drop(g, (-s, 0, 0)), *X(s, HXL, HXL + 0.06), YW + 0.26, YW + 0.33, z + 0.02, z + 0.13)
        if shock:
            d = 1 if z > 1 else -1
            cylp(g, (s * (HXL + 0.05), YW + 0.29, z - 0.36 * d), (s * (HXL + 0.05), YW + 0.17, z - 0.16 * d), 0.036, n=12)
            cylp(g, (s * (HXL + 0.05), YW + 0.17, z - 0.16 * d), (s * (HXL + 0.05), YW + 0.05, z + 0.03 * d), 0.019, STEEL_C, STEEL, n=8)


# ================================================================ çamurluklar
def fenders(g, T):
    """Ön çamurluklar: yanağa oturan, öne doğru hafif yükselen ince sac raf (kenarı aşağı kıvrık), önde eğik kısım, menteşe şeridi ve kabartma
    kaburgalı ön etek. Arkada üstten menteşeli, geriye yatık çamurluk kutusu, yan kanat ve lastik etek."""
    sh = T['sheet']
    for s in (-1, 1):
        xo = 1.45
        z0, z1, z2, y2 = 2.478, 3.87, 4.035, 1.045
        y0, y1 = yf(z0), yf(z1)
        xa, xb, xe = xch(y0, z0), xch(y1, z1), xch(y2, z2) + 0.002
        lip = 0.034
        o = (0, 1, 0.1)
        P = [(s * xa, y0, z0), (s * xo, y0, z0), (s * xo, y1, z1), (s * xb, y1, z1), (s * (xo - 0.012), y2, z2), (s * xe, y2, z2)]
        sheet(g, P, [((0, 1, 2, 3), o), ((3, 2, 4, 5), (0, 1, 1))], sh)
        Q = [(p[0], p[1] - 0.007, p[2]) for p in P]
        sheet(g, Q, [((0, 1, 2, 3), (0, -1, 0)), ((3, 2, 4, 5), (0, -1, -1))], sh, lvl=1)
        # dış kenarın kıvrığı
        L = [(s * xo, y0, z0), (s * xo, y1, z1), (s * (xo - 0.012), y2, z2), (s * (xo - 0.012), y2 - lip, z2), (s * xo, y1 - lip, z1), (s * xo, y0 - lip, z0)]
        sheet(g, L, [((0, 1, 4, 5), (s, 0, 0)), ((1, 2, 3, 4), (s, 0, 0))], sh)
        Li = [(p[0] - s * 0.005, p[1], p[2]) for p in L]
        sheet(g, Li, [((0, 1, 4, 5), (-s, 0, 0)), ((1, 2, 3, 4), (-s, 0, 0))], sh, lvl=1)
        sheet(g, [(s * xa, y0, z0), (s * xo, y0, z0), (s * xo, y0 - lip, z0), (s * xa, y0 - lip, z0)], [((0, 1, 2, 3), (0, 0, -1))], sh)
        # kenarda parlamış yuvarlak dudak
        tube(g, [(s * (xo + 0.001), y0 - 0.001, z0), (s * (xo + 0.001), y1 - 0.001, z1), (s * (xo - 0.011), y2 - 0.001, z2)], 0.0040, sh, PAINT, n=5, lvl=1)
        # çamurluğun arkasında, omuzun altında kısa köşebent (ayrı parça)
        ya_ = 1.050
        sheet(g, [(s * 1.395, ya_, 2.334), (s * 1.447, ya_, 2.334), (s * 1.447, ya_, 2.463), (s * 1.375, ya_, 2.463), (s * 1.447, ya_ - 0.030, 2.334), (s * 1.447, ya_ - 0.030, 2.463), (s * 1.440, ya_ - 0.030, 2.463),
                  (s * 1.440, ya_ - 0.030, 2.334), (s * 1.440, ya_ - 0.006, 2.334), (s * 1.440, ya_ - 0.006, 2.463)],
              [((0, 1, 2, 3), (0, 1, 0)), ((1, 4, 5, 2), (s, 0, 0)), ((4, 7, 6, 5), (0, -1, 0)), ((7, 8, 9, 6), (-s, 0, 0)), ((1, 4, 7, 8), (0, 0, -1)), ((2, 5, 6, 9), (0, 0, 1))], sh)
        # ön: dudak çıtası, menteşe şeridi, kabartmalı etek
        fx0, fx1 = X(s, 1.008, xo - 0.014)
        cx = (fx0 + fx1) / 2
        boxr(g, fx0, fx1, y2 - 0.010, y2 + 0.003, z2 - 0.003, z2 + 0.012, sh, bev=0.003)
        boxr(g, fx0 + 0.006, fx1 - 0.006, 0.992, y2 - 0.009, z2 - 0.002, z2 + 0.005, sh, bev=0.001)
        yb, yt = 0.785, 0.997
        boxr(g, fx0 - 0.004, fx1 + 0.004, yb, yt, z2 + 0.003, z2 + 0.011, sh, bev=0.0025)
        boxr(Drop(g, (0, 0, -1)), fx0 - 0.004, fx1 + 0.004, yt - 0.034, yt + 0.002, z2 + 0.010, z2 + 0.015, sh, bev=0.002)
        zf_ = z2 + 0.0105
        with g.lvl(1):
            w = (fx1 - fx0) / 2 - 0.020
            U = [(-w, yt - 0.040), (-w, yb + 0.050), (-w + 0.010, yb + 0.030), (-w + 0.035, yb + 0.021), (w - 0.035, yb + 0.021), (w - 0.010, yb + 0.030), (w, yb + 0.050), (w, yt - 0.040)]
            tube(g, [(cx + p[0], p[1], zf_ - 0.002) for p in U], 0.0098, sh, PAINT, n=6)
            V = [(-w + 0.020, yb + 0.022), (-0.155, yb + 0.030), (-0.128, yb + 0.056), (-0.034, yb + 0.141), (-0.014, yb + 0.149), (0.014, yb + 0.149), (0.034, yb + 0.141), (0.128, yb + 0.056),
                 (0.155, yb + 0.030), (w - 0.020, yb + 0.022)]
            tube(g, [(cx + p[0], p[1], zf_ - 0.002) for p in V], 0.0098, sh, PAINT, n=6)
            for xh in (1.290, 1.143):
                box(g, (s * xh, yt + 0.020, z2 + 0.008), (0.026, 0.040, 0.008), sh, bev=0.002)
                torus(g, (s * xh, yt + 0.034, z2 + 0.016), 'z', 0.010, 0.0042, STEEL_C, STEEL, n=10, m=5)
                cyl(g, (s * xh, yt + 0.001, z2 + 0.016), 0.0075, 0.046, 'x', STEEL_C, STEEL, n=8)
                box(g, (s * xh, yt - 0.018, z2 + 0.017), (0.060, 0.026, 0.006), sh, bev=0.002)
        with g.lvl(2):
            n_ = Vector((0, z2 - z1, y1 - y2)).normalized()
            for xh in (1.397, 1.217, 1.040):
                t = 0.86
                nut(g, (s * xh, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t), n_, 0.014)
            for xh in (1.290, 1.143):
                for dx in (-0.019, 0.019):
                    rv(g, (s * xh + dx, yt - 0.018, z2 + 0.020), (0, 0, 1), 0.0048, sh)
            nut_line(g, (s * (xo - 0.03), yf(z0 + 0.06), z0 + 0.06), (s * (xo - 0.03), yf(z1 - 0.05), z1 - 0.05), 9, (0, 1, 0), 0.013)
            for zz in (2.727, 2.991, 3.269, 3.64):              # rafı yanağa bağlayan kulaklar
                M = on_cheek(s, yf(zz) + 0.017, zz)
                box_on(g, M, (0, 0), (0.09, 0.026, 0.006), bev=0.002)
                with g.at(M):
                    nut(g, (-0.028, 0, 0.006), (0, 0, 1), 0.013)
                    nut(g, (0.028, 0, 0.006), (0, 0, 1), 0.013)
        # taşıyıcı konsollar (çamurluğun altında) ve öndeki köşe levhası
        with g.lvl(1):
            for zz in (2.75, 3.35):
                xi = xch(YSP, zz)
                yy = yf(zz) - 0.008
                hexa(g, [(s * xi, YSP - 0.06, zz - 0.006), (s * xi, YSP - 0.06, zz + 0.006), (s * xi, yy, zz + 0.006), (s * xi, yy, zz - 0.006),
                         (s * (xo - 0.02), yy - 0.020, zz - 0.006), (s * (xo - 0.02), yy - 0.020, zz + 0.006), (s * (xo - 0.02), yy, zz + 0.006), (s * (xo - 0.02), yy, zz - 0.006)])
            xg = s * 1.055
            prism(g, [(3.70, y1 - 0.016), (3.88, y1 - 0.010), (4.02, y2 - 0.012), (4.02, 0.990), (3.90, 0.985)], xg - 0.004, xg + 0.004, 'zy', bev=0.001)
            for (zz, yy) in ((3.84, 1.075), (3.90, 1.045)):
                cyl(g, (xg + s * 0.006, yy, zz), 0.011, 0.010, 'x', STEEL_C, STEEL, n=8)
        # arka çamurluk: üst kenarından menteşeli, geriye yatık kutu; dışta yan kanat; altta lastik
        ax0, ax1 = X(s, 1.003, 1.452)
        zt, zb_, yT, yB, yR = ZR - 0.066, ZR - 0.026, 1.060, 0.752, 0.660
        pw = 0.006
        xs_, xs2 = s * 1.452, s * 1.434                      # dış yan: üstte dışarıda, altta içeride
        sheet(g, [(s * 1.003, yT, zt), (xs_, yT, zt), (xs2, yB, zb_), (s * 1.003, yB, zb_), (s * 1.003, yT + 0.014, ZR), (xs_, yT + 0.014, ZR)],
              [((0, 1, 2, 3), (0, 0.1, -1)), ((0, 1, 5, 4), (0, 1, -0.3))], sh)
        sheet(g, [(s * 1.003, yT, zt + pw), (xs_, yT, zt + pw), (xs2, yB, zb_ + pw), (s * 1.003, yB, zb_ + pw)], [((0, 1, 2, 3), (0, -0.1, 1))], sh, lvl=1)
        sheet(g, [(s * 1.003, yB, zb_), (xs2, yB, zb_), (xs2, yB, zb_ + pw), (s * 1.003, yB, zb_ + pw)], [((0, 1, 2, 3), (0, -1, 0))], sh, lvl=1)
        tube(g, [(s * 1.003, yT, zt), (xs_, yT, zt)], 0.0055, sh, PAINT, n=5, lvl=1)
        tube(g, [(s * 1.003, yB + 0.004, zb_ - 0.001), (xs2, yB + 0.004, zb_ - 0.001)], 0.0040, sh, PAINT, n=5, lvl=1)
        W_ = [(xs_, yT, zt), (xs_, yT - 0.006, ZR + 0.205), (xs2, 0.806, ZR + 0.240), (xs2, yB, zb_)]
        sheet(g, W_ + [(p[0] - s * 0.005, p[1], p[2]) for p in W_], [((0, 1, 2, 3), (s, 0, 0)), ((4, 5, 6, 7), (-s, 0, 0)), ((1, 2, 6, 5), (0, 0, 1)), ((2, 3, 7, 6), (0, -1, 0)), ((0, 1, 5, 4), (0, 1, 0))], sh)
        I_ = [(s * 1.003, yT, zt), (s * 1.003, yT, ZR), (s * 1.003, yB + 0.05, ZR), (s * 1.003, yB, zb_)]
        sheet(g, I_, [((0, 1, 2, 3), (-s, 0, 0))], sh, lvl=1)
        zr = lambda y: zb_ + (y - yB) * (zt - zb_) / (yT - yB)
        RB = [(s * 1.008, yB + 0.012, zr(yB) + 0.007), (xs2 - s * 0.004, yB + 0.012, zr(yB) + 0.007), (xs2 - s * 0.008, yR, zr(yR) + 0.007), (s * 1.010, yR, zr(yR) + 0.007)]
        hexa(g, [(p[0], p[1], p[2] + 0.010) for p in RB] + RB, RUBBER_C, RUBBER)
        RW_ = [(xs2 - s * 0.006, 0.812, ZR + 0.238), (xs2 - s * 0.006, yB + 0.004, zb_ + 0.01), (xs2 - s * 0.010, yR, zr(yR) + 0.012), (xs2 - s * 0.010, yR + 0.035, ZR + 0.090)]
        sheet(g, RW_ + [(p[0] - s * 0.008, p[1], p[2]) for p in RW_], [((0, 1, 2, 3), (s, 0, 0)), ((4, 5, 6, 7), (-s, 0, 0)), ((3, 2, 6, 7), (0, -1, 0)), ((0, 3, 7, 4), (0, -0.4, 1))], RUBBER_C, RUBBER)
        with g.lvl(1):
            for xx in (1.100, 1.385):                         # U biçimli menteşe kulakları
                for dx in (-0.022, 0.022):
                    box(g, (s * xx + dx, yT + 0.036, ZR - 0.020), (0.010, 0.056, 0.036), bev=0.002)
                cyl(g, (s * xx, yT + 0.022, ZR - 0.026), 0.0095, 0.066, 'x', STEEL_C, STEEL, n=8)
                box(g, (s * xx, yT + 0.008, ZR - 0.034), (0.034, 0.020, 0.030), sh, bev=0.003)
        with g.lvl(2):
            nut_line(g, (s * 1.040, yB + 0.018, zb_ - 0.004), (s * 1.400, yB + 0.018, zb_ - 0.004), 6, (0, 0, -1), 0.012)


# ================================================================ burun ve ön levhalar
def front(g, T):
    hand = T['hand']
    Mg, Lg = plane_frame((ZN, YN), (ZGT, YGT))            # glasi: yerel y burundan geriye
    gy = lambda z: (ZN - z) / (ZN - ZGT) * Lg
    Ms, Ls = plane_frame((ZGT, YGT), (ZFR, YR))           # dik levha
    Ml, Ll = plane_frame((ZLB, YLB), (ZN, YN))            # alt levha: yerel y aşağıdan buruna
    # motor bölmesi kapağı (glaside): köşeleri kesik, hafif kabarık levha; arka kenarında menteşe mili
    out = [(-0.505, gy(4.262)), (0.505, gy(4.262)), (0.575, gy(4.205)), (0.785, gy(3.865)), (0.812, gy(3.770)), (0.812, gy(3.565)), (0.785, gy(3.485)),
           (0.705, gy(3.432)), (-0.705, gy(3.432)), (-0.785, gy(3.485)), (-0.812, gy(3.565)), (-0.812, gy(3.770)), (-0.785, gy(3.865)), (-0.575, gy(4.205))]
    plate_on(g, Mg, out, 0.018, hand, bev=0.006)
    with g.at(Mg):
        with g.lvl(1):
            for s in (-1, 1):
                cyl(g, (s * 0.43, gy(3.412), 0.014), 0.012, 0.32, 'x', n=8)
                hinge(g, (s * 0.63, gy(3.412), 0.016), 'x', 0.017, 0.10, knuckles=3)
                box(g, (s * 0.63, gy(3.457), 0.022), (0.09, 0.06, 0.010), bev=0.003)
            # kilit somunları (kubbe başlı) ve tutamak
            for (x, z) in ((0.25, 4.210), (-0.262, 4.210), (0.715, 3.930), (-0.715, 3.930)):
                lathe(g, (x, gy(z), 0.018), 'z', [(0.030, 0.0), (0.029, 0.006), (0.018, 0.008), (0.016, 0.016), (0.008, 0.021), (0.0, 0.022)], n=12)
            rod(g, [(0.34, gy(4.215), 0.016), (0.34, gy(4.215), 0.050), (0.352, gy(4.23), 0.062), (0.468, gy(4.23), 0.062), (0.48, gy(4.215), 0.050),
                    (0.48, gy(4.215), 0.016)], 0.011, hand, n=8)
        # kenar boyunca conta çizgisi yerine ince çıta (burun kenarında)
        boxr(Drop(g, (0, 0, -1)), -0.80, 0.80, 0.012, 0.034, 0.0, 0.012, bev=0.003, lvl=1)
    # orta gözetleme kutusu: glaside, öne açılı iki yüz, üstte saçaklı kapak; önünde açık duran zırh kapak
    yt = 1.725
    base_y = lambda z: YGT - (z - ZGT) * 0.18279 if z > ZGT else YGT + (ZGT - z) * (YR - YGT) / (ZGT - ZFR)
    pl = [(-0.205, 3.262), (0.205, 3.262), (0.250, 3.378), (0.0, 3.488), (-0.250, 3.378)]
    for i in range(5):
        a, b = pl[i], pl[(i + 1) % 5]
        mid = ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2 - 3.36)
        nrm = Vector((b[1] - a[1], 0, a[0] - b[0]))
        nrm = nrm if nrm.dot(Vector(mid)) > 0 else -nrm
        quad(g, [(a[0], base_y(a[1]) - 0.01, a[1]), (b[0], base_y(b[1]) - 0.01, b[1]), (b[0], yt, b[1]), (a[0], yt, a[1])], nrm)
        L_ = (Vector(b) - Vector(a)).length
        if i in (2, 3):                                     # ön yüzler: kabarık çerçeveli düz saclar
            M = basis(((a[0] + b[0]) / 2, yt - 0.105, (a[1] + b[1]) / 2), nrm, (0, 1, 0))
            with g.at(M):
                box(Drop(g, (0, 0, -1)), (0, 0, 0.004), (L_ - 0.03, 0.165, 0.008), bev=0.003)
                box(Drop(g, (0, 0, -1)), (0, 0.0, 0.011), (L_ - 0.080, 0.115, 0.006), T['sheet'], bev=0.002, lvl=1)
                with g.lvl(2):
                    for sx in (-1, 1):
                        nut_line(g, (sx * (L_ / 2 - 0.028), -0.06, 0.010), (sx * (L_ / 2 - 0.028), 0.06, 0.010), 3, (0, 0, 1), 0.011)
    lid = [(-0.222, 3.230), (0.222, 3.230), (0.272, 3.384), (0.0, 3.508), (-0.272, 3.384)]
    prism(g, [(p[0], p[1]) for p in lid], yt, yt + 0.014, 'xz', bev=0.004)
    with g.lvl(1):
        cyl(g, (0.0, yt + 0.018, 3.285), 0.018, 0.012, 'y', n=10)
        for (za, zb_) in ((3.245, 3.495), ):                # kapağın üstünde ince yiv çubukları
            for xx in (-0.085, 0.085):
                rod(g, [(xx, yt + 0.0145, za), (xx, yt + 0.0145, zb_ - 0.050)], 0.0035, n=5)
        for s in (-1, 1):                                   # arka dibinde iki ayak
            box(g, (s * 0.215, base_y(3.30) + 0.016, 3.262), (0.030, 0.040, 0.060), bev=0.004)
        for s in (-1, 1):
            hinge(g, (s * 0.15, yt + 0.004, 3.226), 'x', 0.010, 0.07, knuckles=3)
    with g.at(Mg):
        # öne devrilmiş zırh kapak: glasinin üstünde, arkası yukarıda
        zA, zB = gy(3.855), gy(3.560)
        hexa(g, [(-0.112, zA, 0.022), (0.242, zA, 0.022), (0.242, zA, 0.034), (-0.112, zA, 0.034), (-0.112, zB, 0.062), (0.242, zB, 0.062),
                 (0.242, zB, 0.076), (-0.112, zB, 0.076)], bev=0.004)
        with g.lvl(1):
            for s in (-1, 1):
                box(g, (0.065 + s * 0.12, zB - 0.02, 0.035), (0.03, 0.05, 0.07), bev=0.004)
    # dik levhada: küçük kutu, kıskaçlar
    with g.at(Ms):
        with g.lvl(1):
            box(Drop(g, (0, 0, -1)), (0.747, Ls * 0.47, 0.016), (0.210, Ls * 0.74, 0.032), bev=0.005)
            box(Drop(g, (0, 0, -1)), (0.905, Ls * 0.45, 0.010), (0.070, Ls * 0.62, 0.020), bev=0.004)
            for x in (0.515, -0.05, -0.38, -0.60):
                box(Drop(g, (0, 0, -1)), (x, Ls - 0.030, 0.010), (0.075, 0.032, 0.020), bev=0.004)
                cyl(g, (x, Ls - 0.030, 0.024), 0.008, 0.10, 'x', STEEL_C, STEEL, n=8)
    # dalga kıran (kalkık): burun sırtına menteşeli levha, öne yatık
    a = VANE
    Mv = Tr(0, YN - 0.095, ZN - 0.005) @ Matrix(((1, 0, 0, 0), (0, math.cos(a), -math.sin(a), 0), (0, math.sin(a), math.cos(a), 0), (0, 0, 0, 1)))
    with g.at(Mv):                                          # yerel y levha boyunca yukarı, z öne-aşağı
        VP = rrect(-0.815, 0.0, 0.815, 0.528, 0.028, 3)
        quad(g, [(p[0], p[1], 0.014) for p in VP], (0, 0, 1), T['vane'])
        quad(g, [(p[0], p[1], 0.0) for p in VP], (0, 0, -1), T['vane'])
        n_ = len(VP)
        sheet(g, [(p[0], p[1], 0.0) for p in VP] + [(p[0], p[1], 0.014) for p in VP],
              [((i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i), (VP[i][0] + VP[(i + 1) % n_][0], (VP[i][1] + VP[(i + 1) % n_][1]) - 0.546, 0)) for i in range(n_)], T['vane'])
        with g.lvl(1):
            for x in (-0.53, -0.20, 0.27, 0.57):
                # arka yüzde menteşe kulakları (üstten görünen dört kabartma)
                box(Drop(g, (0, 0, 1)), (x, 0.085, -0.012), (0.12, 0.05, 0.024), T['vane'], bev=0.006)
                cyl(g, (x, 0.095, -0.016), 0.014, 0.15, 'x', STEEL_C, STEEL, n=8)
            for x in (-0.71, -0.03, 0.71):
                box(Drop(g, (0, 0, -1)), (x, 0.020, 0.020), (0.10, 0.028, 0.012), T['vane'], bev=0.003)
                for dx in (-0.03, 0.03):
                    nut(g, (x + dx, 0.020, 0.026), (0, 0, 1), 0.016, lvl=2)
    # alt levha: çift pençeler (dalga kıranın yatık hâldeki tutucuları) ve küçük kulaklar
    with g.at(Ml):
        with g.lvl(1):
            for s in (-1, 1):
                for (yy, yt_) in ((0.418, 0.383), (0.333, 0.316)):
                    lathe(g, (s * 0.845, yy, 0), 'z', [(0.019, 0.0), (0.018, 0.016), (0.012, 0.024), (0.0, 0.026)], n=10)
                    rod(g, smooth([(s * 0.845, yy, 0.014), (s * 0.822, yy + 0.002, 0.030), (s * 0.803, (yy + yt_) / 2 + 0.006, 0.036), (s * 0.788, yt_, 0.030)], 2), 0.0110, n=7)
                box(Drop(g, (0, 0, -1)), (s * 0.220, 0.205, 0.018), (0.032, 0.056, 0.036), bev=0.005)
                cyl(g, (s * 0.220, 0.210, 0.040), 0.010, 0.050, 'x', STEEL_C, STEEL, n=8)
    # çeki kancaları (burunda, çamurlukların iç yanında)
    for s in (-1, 1):
        nose_hook(g, s)


def beam_(g, p0, p1, w, h, col=None, cls=PAINT, lvl=None):
    """p0'dan p1'e dikdörtgen kesitli kısa kol (kesit: w yerel yanda, h yerel dikte)."""
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    side = d.cross(Vector((0, 1, 0)))
    if side.length < 1e-4:
        side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    upv = side.cross(d).normalized()
    P = [tuple(c + side * (sx * w / 2) + upv * (sy * h / 2)) for c in (a, b) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hexa(g, P, col, cls, lvl=lvl, bev=min(w, h) * 0.12)


def nose_hook(g, s):
    """Burun kancası: yan levhaya kaynaklı düz kol, öne ve yukarı kıvrılıp geriye dönen kalın kanca; arkasında dil ve kulak levhası."""
    x0, x1 = X(s, 0.996, 1.038)
    c = (4.257, 0.935)                                      # kancanın gözü (z, y)
    body = [(4.060, 0.902), (4.060, 0.838), (4.130, 0.832), (4.150, 0.840), (4.180, 0.830), (4.215, 0.832), (4.235, 0.842), (4.258, 0.838)]
    for k in range(11):                                     # dış yay: altta öne, üstten geriye
        a = -1.05 + (2.90 + 1.05) * k / 10
        r = 0.071 - 0.006 * max(0.0, (k - 7) / 3)
        body.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    for k in range(10):
        a = 2.62 + (-2.50 - 2.62) * k / 9
        body.append((c[0] + 0.031 * math.cos(a), c[1] + 0.031 * math.sin(a)))
    body += [(4.215, 0.905)]
    prism(g, body, x0, x1, 'zy', T_HOOK[0], PAINT, bev=0.008, seg=2)
    with g.lvl(1):
        boxr(g, *X(s, HXL - 0.01, 1.000), 0.820, 1.010, 4.030, 4.150, bev=0.006)
        prism(g, [(4.140, 0.950), (4.175, 0.945), (4.215, 1.000), (4.200, 1.035), (4.155, 1.030)], *X(s, 1.000, 1.032), 'zy', bev=0.004)
        beam_(g, (s * 1.017, 0.965, 4.165), (s * 1.017, 0.917, 4.218), 0.028, 0.012, STEEL_C, STEEL)
        cyl(g, (s * 1.017, 0.985, 4.178), 0.010, 0.054, 'x', STEEL_C, STEEL, n=8)


T_HOOK = [None]
WELDS = []                             # kaynak dikişleri (dünya uzayında çizgiler): geometri değil doku; kuruluşta dolar, boya kancası çizer
WHEELRIM = 0x6A6A63                    # yürüyüş tekerinin çelik halkası: boyası aşınmış, taş çarpmalarından parlamış


def headlight(g, s, T):
    """Kafesli far (çamurluğun üstünde, yanağa kaynaklı levhada): koyu çanak, yeşil kovan, karartma başlığı (yarıklı siper), yanında küçük
    torpido biçimli işaret lambası, önünde ince boru kafes."""
    c = Vector((s * 1.165, 1.315, 3.500))
    rim = 0x3E413E
    with g.at(Tr(*c)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.157), (0.046, -0.152), (0.078, -0.128), (0.097, -0.095), (0.101, -0.070)], T['vane'], n=20)
        lathe(g, (0, 0, 0), 'z', [(0.100, -0.095), (0.116, -0.093), (0.120, -0.012), (0.117, -0.005), (0.106, -0.004)], n=24)
        lathe(g, (0, 0, 0), 'z', [(0.106, -0.006), (0.108, 0.018), (0.097, 0.040), (0.090, 0.042), (0.087, 0.034)], rim, PAINT, n=24)
        lathe(g, (0, 0, 0), 'z', [(0.088, 0.034), (0.080, 0.042), (0.0, 0.053)], BLACK_C, BLACK, n=20)
        # karartma siperi: öne açık kutu, ortasında yatay kanat
        for (y0_, y1_, w_, z1_) in ((0.030, 0.037, 0.114, 0.122), (-0.018, -0.011, 0.110, 0.100)):
            boxr(g, -w_ / 2, w_ / 2, y0_, y1_, 0.040, z1_, rim, PAINT, bev=0.0015)
        for sx in (-1, 1):
            boxr(g, sx * 0.0525 - 0.003, sx * 0.0525 + 0.003, -0.014, 0.033, 0.040, 0.110, rim, PAINT, bev=0.001)
        quad(g, [(-0.052, -0.012, 0.058), (0.052, -0.012, 0.058), (0.052, 0.031, 0.058), (-0.052, 0.031, 0.058)], (0, 0, 1), 0x0C0E0E, BLACK)
        with g.lvl(1):
            boxr(g, -0.051, 0.051, 0.006, 0.010, 0.058, 0.104, rim, PAINT)
            boxr(g, -0.040, 0.040, -0.048, -0.043, 0.040, 0.062, rim, PAINT)
            for a in (0.9, 2.2, 3.9, 5.4):
                box(g, (0.112 * math.cos(a), 0.112 * math.sin(a), 0.006), (0.012, 0.020, 0.030), STEEL_C, STEEL, M=Rz(a), bev=0.002)
        # ayak ve yanağa uzanan levha
        boxr(g, -0.035, 0.035, yf(3.44) - c.y, -0.105, -0.095, -0.030, bev=0.005)
        boxr(Drop(g, (0, -1, 0)), -0.060, 0.060, yf(3.44) - c.y, yf(3.44) - c.y + 0.012, -0.125, 0.010, bev=0.002)
        xk = lambda y: -s * (c.x * s - xch(c.y + y, 3.425))
        pl = [(s * 0.020, 0.117), (xk(0.066), 0.066), (xk(-0.060), -0.060), (-s * 0.060, -0.104), (s * 0.0, -0.112)]
        prism(g, pl if s > 0 else pl[::-1], -0.085, -0.074, 'xy', bev=0.002)
        # işaret lambası
        with g.at(Tr(s * 0.150, -0.035, 0)):
            lathe(g, (0, 0, 0), 'z', [(0.0, -0.088), (0.014, -0.085), (0.025, -0.071), (0.030, -0.048), (0.030, 0.014), (0.033, 0.016), (0.033, 0.024), (0.029, 0.026), (0.029, 0.031),
                                      (0.032, 0.033), (0.032, 0.041), (0.024, 0.044)], n=16)
            lathe(g, (0, 0, 0), 'z', [(0.024, 0.041), (0.013, 0.047), (0.0, 0.048)], 0x8A4A20, GLASS, n=12)
            box(g, (-s * 0.034, 0.0, -0.030), (0.030, 0.026, 0.034), bev=0.003)
    # kafes: kapalı ön çerçeve, iki dikme, geriye kovana ve yanağa giden çubuklar
    zf = 3.695
    R_ = 0.0060
    F = [(s * (xch(1.350, 3.58) + 0.001), 1.350, 3.58), (s * 0.985, 1.366, 3.655), (s * 1.012, 1.373, zf - 0.006), (s * 1.120, 1.374, zf), (s * 1.255, 1.374, zf), (s * 1.283, 1.364, zf),
         (s * 1.294, 1.338, zf), (s * 1.294, 1.262, zf), (s * 1.284, 1.250, zf), (s * 1.222, 1.226, zf), (s * 1.060, 1.226, zf), (s * 1.030, 1.226, zf - 0.030), (s * (xch(1.226, 3.58) + 0.001), 1.226, 3.58)]
    tube(g, F, R_, None, PAINT, n=6)
    for xx in (1.131, 1.212):
        rod(g, [(s * xx, 1.374, zf), (s * xx, 1.226, zf)], R_ * 0.9, n=6)
    for (a_, b_) in (((1.294, 1.302, zf), (1.276, 1.302, 3.475)), ((1.262, 1.241, zf), (1.246, 1.228, 3.475))):
        rod(g, [(s * a_[0], a_[1], a_[2]), (s * b_[0], b_[1], b_[2])], R_ * 0.9, n=6)


def antenna(g, s, T):
    """Kamçı anten: sağda yeşil silindir tabanlı (koni, siyah kovan, kahverengi yalıtkan), solda yanaktan çıkan konsol levhasında siyah tabanlı."""
    if s < 0:
        x, z = -1.265, 3.205
        y_ = yf(z) + 0.014
        cyl(g, (x, y_ + 0.040, z), 0.036, 0.110, 'y', BLACK_C, BLACK, n=12, lvl=1)
        for (yb_, zb_) in ((0.125, -0.040), (0.205, -0.065)):
            xh_ = xch(y_ + yb_, z + zb_)
            cylp(g, (-xh_ + 0.004, y_ + yb_, z + zb_), (-xh_ - 0.016, y_ + yb_, z + zb_), 0.015, STEEL_C, STEEL, n=8, lvl=1)
            box(g, ((-xh_ + x) / 2, y_ + yb_, z + zb_ * 0.6), (0.060, 0.022, 0.020), bev=0.003, lvl=1)
        lathe(g, (x, y_, z), 'y', [(0.0, 0.092), (0.082, 0.092), (0.088, 0.098), (0.088, 0.236), (0.080, 0.244), (0.048, 0.248), (0.040, 0.256), (0.040, 0.276), (0.074, 0.282),
                                   (0.074, 0.290), (0.030, 0.346), (0.026, 0.352), (0.0, 0.352)], n=22)
        cyl(g, (x, y_ + 0.415, z), 0.0205, 0.135, 'y', BLACK_C, BLACK, n=12)
        lathe(g, (x, y_, z), 'y', [(0.030, 0.476), (0.032, 0.483), (0.032, 0.500), (0.022, 0.506), (0.022, 0.518), (0.027, 0.522), (0.025, 0.540), (0.010, 0.565), (0.0, 0.566)], 0x6E3B2C, PAINT, n=14)
        y0 = y_ + 0.558
        with g.lvl(2):
            nut_ring(g, (x, y_ + 0.244, z), (0, 1, 0), 0.068, 6, 0.012)
        with g.lvl(1):
            box(g, (x + 0.085, y_ + 0.170, z - 0.050), (0.085, 0.030, 0.030), bev=0.004)
            cyl(g, (x + 0.045, y_ + 0.150, z - 0.090), 0.012, 0.050, 'z', STEEL_C, STEEL, n=8)
    else:
        x, z = 1.250, 3.240
        yb = 1.445
        xi = xch(yb, z + 0.07)
        prism(g, [(xi - 0.01, z - 0.080), (1.300, z - 0.060), (1.322, z - 0.040), (1.322, z + 0.030), (1.300, z + 0.055), (xi - 0.01, z + 0.075)], yb - 0.009, yb, 'xz', bev=0.002)
        for (a_, b_) in (((1.285, yb - 0.008, z + 0.040), (1.33, 0, z + 0.06)), ((1.270, yb - 0.008, z - 0.060), (1.21, 0, z - 0.20))):
            zq = b_[2]
            yq = 1.315
            rod(g, smooth([a_, ((a_[0] + xch(yq, zq)) / 2 + 0.01, yb - 0.070, (a_[2] + zq) / 2), (xch(yq, zq), yq, zq)], 3), 0.0085, n=6)
        lathe(g, (x, yb, z), 'y', [(0.036, 0.0), (0.036, 0.010), (0.031, 0.013), (0.031, 0.118), (0.025, 0.124), (0.0, 0.124)], BLACK_C, BLACK, n=16)
        cyl(g, (x, yb + 0.148, z), 0.0125, 0.055, 'y', STEEL_C, STEEL, n=10)
        box(g, (x, yb + 0.235, z), (0.018, 0.040, 0.018), STEEL_C, STEEL, bev=0.003, lvl=1)
        y0 = yb + 0.168
    H = 1.95
    tube(g, [(x, y0, z), (x, y0 + 0.30, z), (x + s * 0.01, y0 + 0.9, z - 0.005), (x + s * 0.035, y0 + H, z - 0.02)], 0.0085, BLACK_C, BLACK, n=6, r1=0.0035)
    with g.lvl(2):
        cyl(g, (x, y0 + 0.30, z), 0.011, 0.03, 'y', STEEL_C, STEEL, n=8)


def left_lamp(g, T):
    """Sol ön köşede büyük yuvarlak lamba (arama farı), yuvarlak köşeli ayna ve yanakta küçük korna; kablolar."""
    c = Vector((1.152, 1.622, 3.180))
    with g.at(Tr(*c)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.155), (0.040, -0.150), (0.064, -0.130), (0.078, -0.100), (0.085, -0.060), (0.086, -0.008), (0.092, -0.006), (0.092, 0.016), (0.088, 0.020), (0.072, 0.019)], n=26)
        lathe(yon(g, (0, 0, 1)), (0, 0, 0), 'z', [(0.0725, 0.018), (0.0700, 0.008), (0.040, 0.012), (0.0, 0.014)], 0x38282A, GLASS, n=26)
        with g.lvl(1):
            for a in (0.55, 2.15, 2.75, 4.05, 5.45):
                box(g, (0.095 * math.cos(a), 0.095 * math.sin(a), 0.004), (0.014, 0.022, 0.026), M=Rz(a), bev=0.003)
            torus(g, (0, 0, 0.017), 'z', 0.0805, 0.0055, n=26, m=5)
        box(g, (-0.03, -0.100, -0.055), (0.05, 0.06, 0.05), bev=0.006)
    p = side_pt(1, 1.46, 3.06, 0.0)
    rod(g, [p, (1.118, 1.515, 3.115)], 0.018, n=8)
    boxr(g, 1.055, 1.165, 1.492, 1.522, 3.085, 3.160, bev=0.005)
    # ayna: konsol levhasının dış ucundan yükselen ince kol, bilye, siyah gövde
    rod(g, smooth([(1.312, 1.440, 3.205), (1.316, 1.462, 3.190), (1.314, 1.540, 3.170), (1.314, 1.630, 3.160), (1.326, 1.655, 3.152)], 3), 0.0075, n=6)
    sphere(g, (1.334, 1.656, 3.144), 0.0155, STEEL_C, STEEL, n=10, m=6)
    with g.at(Tr(1.340, 1.652, 3.118)):
        prism(g, rrect(-0.051, -0.098, 0.051, 0.098, 0.034, 4), -0.014, 0.012, 'xy', BLACK_C, BLACK, bev=0.006, seg=2)
        quad(g, [(p_[0], p_[1], -0.0145) for p_ in rrect(-0.043, -0.090, 0.043, 0.090, 0.028, 4)], (0, 0, -1), 0x8FA0A8, GLASS, lvl=1)
    # korna
    M = on_cheek(1, 1.500, 3.010)
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.018, 0.0), (0.020, 0.030), (0.046, 0.058), (0.050, 0.060), (0.050, 0.066), (0.040, 0.066), (0.014, 0.045), (0.0, 0.045)], BLACK_C, BLACK, n=16)
        with g.lvl(1):
            for (dx, dy) in ((0.055, 0.050), (0.030, 0.065), (-0.060, -0.075)):
                lathe(g, (dx, dy, 0), 'z', [(0.013, 0.0), (0.012, 0.010), (0.0, 0.016)], STEEL_C, STEEL, n=8)
    with g.lvl(1):
        for (d, k) in ((0.0, 0.0), (0.010, 0.014)):
            tube(g, smooth([side_pt(1, 1.475 - k, 2.985, 0.03), side_pt(1, 1.405 - k, 3.02, 0.05), side_pt(1, 1.375 - k, 3.10, 0.05), side_pt(1, 1.40, 3.19, 0.03)], 3),
                 0.005, BLACK_C, RUBBER, n=5)


def emblem_plate(g, s, r=0.115, y=1.366, z=2.665, col=0xC8B060):
    """Amblem yuvarlağı: yanağa boyalı daire (ince disk; deseni boya kancası çizer: DIAL sınıfı dokuda sık örneklenir)."""
    M = on_cheek(s, y, z, 0.0012)
    with g.at(M):
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((r * math.cos(2 * math.pi * k / 28), r * math.sin(2 * math.pi * k / 28), 0)) for k in range(28)])
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
        g.put(bm, col, DIAL)
    return M


# ================================================================ kapaklar ve çatı
def crew_hatch(g, c, T, hdir=-1):
    """Sürücünün kapağı: çatıdan yükselen, önü köşeli, arkası yuvarlak halka; kubbeli kapak, arkada iki menteşe, önde mandal ve kilit somunu."""
    x, z = c
    fr = [(0.345, 0.020), (0.338, 0.110), (0.309, 0.221), (0.219, 0.303), (0.127, 0.345), (-0.159, 0.348), (-0.203, 0.338), (-0.295, 0.259), (-0.335, 0.120), (-0.345, 0.010)]
    nb = 14
    out = fr + [(-0.345 * math.cos(math.pi * k / nb), -0.246 * math.sin(math.pi * k / nb)) for k in range(1, nb)]
    n = len(out)
    ell = [(0.345 * math.cos(math.atan2(p[1] / 0.26, p[0] / 0.345)), 0.255 * math.sin(math.atan2(p[1] / 0.26, p[0] / 0.345))) for p in out]

    def ring(t, y, b=1.0):
        return [(x + t * (p[0] * b + q[0] * (1 - b)), YR + y, z + t * (p[1] * b + q[1] * (1 - b))) for p, q in zip(out, ell)]

    rad = lambda q: Vector((q.x - x, 0, q.z - z))
    surf(g, [ring(0.985, -0.012), ring(0.985, 0.068)], closed_u=True, out=rad)
    surf(g, [ring(1.000, 0.066), ring(1.014, 0.070), ring(1.014, 0.080), ring(0.992, 0.0865), ring(0.90, 0.090, 0.9), ring(0.80, 0.094, 0.6), ring(0.50, 0.099, 0.0), ring(0.44, 0.102, 0.0), ring(0.34, 0.116, 0.0),
             ring(0.20, 0.126, 0.0), ring(0.07, 0.1305, 0.0)], T['hand'], closed_u=True, out=lambda q: rad(q) if q.y < YR + 0.0815 else Vector((0, 1, 0)))
    quad(g, ring(0.07, 0.1305, 0.0), (0, 1, 0), T['hand'])
    with g.lvl(1):
        for dx in (-0.115, 0.115):
            zz = z - 0.246 * math.sqrt(1 - (dx / 0.345) ** 2)
            box(g, (x + dx, YR + 0.094, zz + 0.030), (0.070, 0.016, 0.085), bev=0.004)
            hinge(g, (x + dx, YR + 0.086, zz - 0.020), 'x', 0.014, 0.082, knuckles=3)
            box(g, (x + dx, YR + 0.040, zz - 0.014), (0.055, 0.080, 0.026), bev=0.004)
        lathe(g, (x + 0.055, YR + 0.089, z + 0.200), 'y', [(0.026, 0.0), (0.025, 0.010), (0.016, 0.012), (0.014, 0.022), (0.0, 0.026)], n=10)
        box(g, (x - 0.018, YR + 0.088, z + 0.318), (0.016, 0.018, 0.046), STEEL_C, STEEL, bev=0.003)
        # halkanın önünde sürücünün orta periskopunun camı ve çerçevesi
        boxr(g, x - 0.122, x + 0.084, YR + 0.004, YR + 0.076, z + 0.334, z + 0.356, bev=0.005)
        quad(g, [(x - 0.098, YR + 0.016, z + 0.3572), (x + 0.060, YR + 0.016, z + 0.3572), (x + 0.060, YR + 0.062, z + 0.3572), (x - 0.098, YR + 0.062, z + 0.3572)], (0, 0, 1), 0x8698A0, GLASS)


def periscope_head(g, c, yaw, w=0.160, h=0.078):
    """Periskop başlığı: çatıdan çıkan kutu, öne bakan cam, saçak."""
    with g.at(Tr(*c) @ Ry(yaw)):
        hexa(Drop(g, (0, -1, 0)), [(-w / 2, 0, -0.035), (w / 2, 0, -0.035), (w / 2, 0, 0.032), (-w / 2, 0, 0.032),
                                   (-w / 2, h, -0.028), (w / 2, h, -0.028), (w / 2, h, 0.036), (-w / 2, h, 0.036)], bev=0.005)
        with g.lvl(1):
            quad(g, [(-w / 2 + 0.014, 0.014, 0.0338), (w / 2 - 0.014, 0.014, 0.0338), (w / 2 - 0.014, h - 0.014, 0.0365), (-w / 2 + 0.014, h - 0.014, 0.0365)],
                 (0, 0, 1), 0x8698A0, GLASS)
            box(g, (0, h + 0.003, 0.016), (w + 0.010, 0.006, 0.062), bev=0.002)


def mushroom_vent(g, x, z):
    """Mantar havalandırma: geniş koni etek, silindir gövde, delikli bant, yuvarlak kenarlı başlık."""
    lathe(g, (x, YR, z), 'y', [(0.150, -0.002), (0.150, 0.010), (0.138, 0.018), (0.096, 0.108), (0.090, 0.118), (0.090, 0.200)], n=28)
    lathe(yon(g, (0, -1, 0)), (x, YR, z), 'y', [(0.090, 0.200), (0.096, 0.205), (0.122, 0.226)], 0x23272A, BLACK, n=28)
    lathe(g, (x, YR, z), 'y', [(0.122, 0.222), (0.134, 0.226), (0.136, 0.240), (0.128, 0.262), (0.108, 0.276), (0.070, 0.284), (0.0, 0.287)], n=28)
    with g.lvl(2):
        for k in range(28):
            a = 2 * math.pi * k / 28
            for (rr, yy) in ((0.0915, 0.176), (0.0915, 0.158)):
                aa = a + (0.11 if yy < 0.17 else 0.0)
                cyl(Drop(g, (-math.cos(aa), 0, -math.sin(aa))), (x + rr * math.cos(aa), YR + yy, z + rr * math.sin(aa)), 0.0042, 0.003,
                    (math.cos(aa), 0, math.sin(aa)), WIN_C, BLACK, n=6)
        nut_ring(g, (x, YR + 0.012, z), (0, 1, 0), 0.143, 8, 0.012)
    with g.lvl(1):
        nut(g, (x, YR + 0.286, z), (0, 1, 0), 0.022, lvl=1)


def hex_box(g, c, yaw, T, drop=None, W=0.160, a=0.100):
    """Arka güvertedeki altıgen kapaklı kutu (gözetleme bloğu başlığı): beşgen plan, geriye açık koyu yüz, çerçeveli ön yüzler, altta
    parlak kenarlı taban çerçevesi; yandakiler eğik çatıda dört ayak üstünde (drop: yerel z'ye göre çatının yüksekliği)."""
    L = 0.525                                               # boy; W düz kısmın eni, a uç çıkıntısı
    pl = [(-L / 2 + 0.065, 0.0), (L / 2 - 0.065, 0.0), (L / 2, W), (0.0, W + a), (-L / 2, W)]
    h = 0.178
    grow = lambda e: [(-L / 2 + 0.065 - e, -e), (L / 2 - 0.065 + e, -e), (L / 2 + e, W + e * 0.3), (0.0, W + a + e), (-L / 2 - e, W + e * 0.3)]
    with g.at(Tr(c[0], c[1], c[2]) @ Ry(yaw)):              # yerel z uca doğru
        prism(g, grow(0.016), 0.0, 0.010, 'xz', T['hand'], bev=0.003)
        prism(Drop(g, (0, -1, 0)), grow(0.008), 0.010, 0.020, 'xz', bev=0.002, lvl=1)
        for i in range(5):
            p, q = pl[i], pl[(i + 1) % 5]
            nrm = Vector((q[1] - p[1], 0, p[0] - q[0]))
            mid = Vector(((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2 - 0.13))
            nrm = nrm if nrm.dot(mid) > 0 else -nrm
            quad(g, [(p[0], 0.008, p[1]), (q[0], 0.008, q[1]), (q[0], h, q[1]), (p[0], h, p[1])], nrm)
            L_ = (Vector(p) - Vector(q)).length
            M = basis(((p[0] + q[0]) / 2, 0.018 + (h - 0.018) / 2, (p[1] + q[1]) / 2), nrm, (0, 1, 0))
            hh = h - 0.022
            with g.at(M), g.lvl(1):
                if i:
                    for sx in (-1, 1):                      # köşe dikmeleri ve iç çerçeve
                        box(Drop(g, (0, 0, -1)), (sx * (L_ / 2 - 0.009), 0, 0.004), (0.014, hh, 0.008), bev=0.002)
                        if i in (2, 3):
                            box(Drop(g, (0, 0, -1)), (sx * (L_ / 2 - 0.036), 0, 0.005), (0.012, hh * 0.94, 0.010), T['sheet'], bev=0.002)
                    if i in (2, 3):
                        box(Drop(g, (0, 0, -1)), (0, hh / 2 - 0.007, 0.0035), (L_ - 0.02, 0.010, 0.007), bev=0.002)
        quad(g, [(-L / 2 + 0.085, 0.025, -0.001), (L / 2 - 0.085, 0.025, -0.001), (L / 2 - 0.085, h - 0.015, -0.001), (-L / 2 + 0.085, h - 0.015, -0.001)], (0, 0, -1), 0x1B1F20, BLACK, lvl=1)
        prism(g, grow(0.014), h, h + 0.013, 'xz', T['hand'], bev=0.004)
        with g.lvl(1):
            cyl(g, (0, h + 0.018, 0.03), 0.020, 0.010, 'y', n=10)
            for x in (-0.09, 0.0, 0.09):
                rod(g, [(x, h + 0.014, 0.045 if x == 0 else 0.0), (x, h + 0.014, W + a - 0.03 - abs(x) * 0.55)], 0.0045, n=5)
            for sx in (-1, 1):
                cyl(g, (sx * 0.16, h + 0.002, -0.014), 0.010, 0.06, 'x', n=7, lvl=2)
        if drop:
            for (x, z) in ((-L / 2 + 0.050, 0.020), (L / 2 - 0.050, 0.020), (-L / 2 + 0.016, W - 0.012), (L / 2 - 0.016, W - 0.012)):
                yd = drop(z)
                if yd < -0.004:
                    boxr(Drop(g, (0, 1, 0)), x - 0.011, x + 0.011, yd - 0.01, 0.001, z - 0.011, z + 0.011, bev=0.002)
                    boxr(Drop(g, (0, -1, 0)), x - 0.022, x + 0.022, yd - 0.004, yd + 0.006, z - 0.020, z + 0.020, bev=0.002, lvl=1)


def fork_rest(g, x, z, h=0.156, inn=1):
    """Seyir duruşunda fırlatıcının oturduğu çatallı dayanak: taban diski, kalın dikme, üstte U yatak, içe eğik payanda."""
    yb = YR if abs(x) < XR else slope_y(x)
    lathe(g, (x, yb, z), 'y', [(0.048, -0.012), (0.048, 0.014), (0.034, 0.022), (0.026, 0.030), (0.024, h - 0.030), (0.0, h - 0.030)], n=14)
    y0 = yb + h - 0.034
    boxr(g, x - 0.030, x + 0.030, y0 - 0.010, y0 + 0.006, z - 0.022, z + 0.022, bev=0.003)
    for s in (-1, 1):
        prism(g, [(s * 0.026, -0.004), (s * 0.038, 0.020), (s * 0.042, 0.052), (s * 0.034, 0.056), (s * 0.027, 0.026), (s * 0.014, 0.004)][::s], z - 0.020, z + 0.020, 'xy', bev=0.002, M=Tr(x, y0, 0))
    with g.lvl(1):
        rod(g, [(x, y0 - 0.020, z + 0.016 * inn), (x, yb + 0.010, z + 0.085 * inn)], 0.010, n=7)
        box(g, (x, yb + 0.008, z + 0.088 * inn), (0.040, 0.014, 0.036), bev=0.003)


def roof_deck(g, T):
    """Çatı: kapaklar, periskoplar, havalandırma ve kutular, fırlatıcının önündeki borular; arka güverte ayrı işlevde."""
    crew_hatch(g, (0.770, 2.585), T)
    crew_hatch_low(g, (-0.655, 2.515), 0.314, 0.250, T)
    for (x, z, a) in ((0.961, 2.917, 0.40), (0.485, 2.918, -0.52), (-0.314, 2.918, 0.28), (-0.941, 2.924, -0.18)):
        periscope_head(g, (x, YR, z), a)
    mushroom_vent(g, -0.205, 2.170)
    # havalandırmanın ve kutuların altındaki geniş ince levha
    pl = [(0.428, 1.300), (0.428, 2.300), (0.400, 2.385), (0.345, 2.428), (-0.345, 2.428), (-0.400, 2.385), (-0.424, 2.300), (-0.424, 1.300)]
    prism(Drop(g, (0, -1, 0)), pl, YR - 0.002, YR + 0.010, 'xz', bev=0.003)
    with g.lvl(2):
        for s in (-1, 1):
            nut_line(g, (s * 0.400, YR + 0.010, 1.40), (s * 0.400, YR + 0.010, 2.28), 7, (0, 1, 0), 0.015)
        nut_line(g, (-0.31, YR + 0.010, 2.404), (0.31, YR + 0.010, 2.404), 6, (0, 1, 0), 0.015)
    # pahlı kutu ve küçük blok
    hexa(Drop(g, (0, -1, 0)), [(-0.066, YR + 0.008, 2.142), (0.318, YR + 0.008, 2.142), (0.318, YR + 0.008, 2.398), (-0.066, YR + 0.008, 2.398),
                               (-0.029, YR + 0.090, 2.182), (0.273, YR + 0.090, 2.182), (0.273, YR + 0.090, 2.362), (-0.029, YR + 0.090, 2.362)], bev=0.011)
    box(Drop(g, (0, -1, 0)), (0.127, YR + 0.034, 1.967), (0.066, 0.052, 0.058), bev=0.008, lvl=1)
    # çatıda yatan iki çapraz boru (öne açılan V)
    yt = YR + 0.038
    for (a, b) in (((0.402, yt, 2.172), (0.092, yt, 1.700)), ((-0.344, yt, 1.992), (-0.128, yt, 1.720))):
        cylp(g, a, b, 0.0245, None, PAINT, n=12)
        sphere(g, a, 0.0245, None, PAINT, n=12, m=6)
        d = (Vector(b) - Vector(a)).normalized()
        for t in (0.08, 0.36):
            q = Vector(a) + d * t
            box(Drop(g, (0, -1, 0)), (q.x, YR + 0.018, q.z), (0.066, 0.020, 0.030), bev=0.003, lvl=1)
    # fırlatıcının altındaki iki kutu: köşeleri pahlı olan ve uzun olan
    prism(Drop(g, (0, -1, 0)), [(0.911, YR), (1.146, YR), (1.146, YR + 0.082), (1.112, YR + 0.118), (0.945, YR + 0.118), (0.911, YR + 0.082)], 0.030, 0.330, 'zy', T['box'], bev=0.006)
    boxr(Drop(g, (0, -1, 0)), -0.235, 0.015, YR + 0.008, YR + 0.096, 1.380, 1.845, T['box'], bev=0.008)
    with g.lvl(1):
        boxr(g, -0.241, 0.021, YR + 0.072, YR + 0.080, 1.374, 1.851, T['box'], bev=0.002)
        for z in (1.46, 1.765):
            box(g, (0.022, YR + 0.068, z), (0.016, 0.040, 0.034), STEEL_C, STEEL, bev=0.003)
        for x in (0.090, 0.270):
            box(g, (x, YR + 0.050, 1.150), (0.030, 0.044, 0.014), STEEL_C, STEEL, bev=0.003)
        rod(g, smooth([(0.330, YR + 0.050, 1.02), (0.400, YR + 0.046, 1.03), (0.470, YR + 0.020, 1.10), (0.520, YR + 0.012, 1.25), (0.560, YR + 0.012, 1.60)], 3), 0.0085, BLACK_C, n=6, cls=RUBBER)
    roof_fittings(g, -1, (1.012, 1.503, 2.017), (1.385, 1.624))
    roof_fittings(g, 1, (1.172, 1.461, 1.818), (1.592, 1.997))
    with g.lvl(2):
        for s in (-1, 1):
            nut_line(g, (s * (XR - 0.022), YR, 0.80), (s * (XR - 0.022), YR, 2.10), 9, (0, 1, 0), 0.014)
    rear_deck(g, T)


def rear_deck(g, T):
    hand = T['hand']
    # U boru çerçeve: çatının hemen üstünde; iki yan ayak ve orta boru arka levhadan aşan kanallara oturur
    yu = YR + 0.041
    rt = 0.0215
    ze = ZR + 0.030
    bar = smooth([(0.962, yu, ze), (0.966, yu, -1.40), (0.967, yu, -1.13), (0.950, yu, -1.005), (0.865, yu, -0.940), (0.60, yu, -0.932), (-0.60, yu, -0.932),
                  (-0.865, yu, -0.940), (-0.950, yu, -1.005), (-0.967, yu, -1.13), (-0.966, yu, -1.40), (-0.962, yu, ze)], 2)
    tube(g, bar, rt, T['bar'], PAINT, n=10)
    tube(g, [(-0.262, yu, -0.938), (-0.338, yu, -1.335), (-0.345, yu, -1.44), (-0.337, yu, ze)], rt * 0.92, T['bar'], PAINT, n=10)
    cylp(g, (0.285, yu, -0.942), (0.952, yu, -1.572), rt * 0.80, T['bar'], PAINT, n=10)
    with g.lvl(1):
        for (x, z) in ((0.285, -0.954), (-0.262, -0.954), (0.945, -1.556)):
            box(g, (x, yu, z), (0.075, 0.014, 0.075), T['bar'], bev=0.004)
        # sağ öndeki tutamak (ikinci ince boru)
        rod(g, smooth([(-0.424, yu + 0.004, -0.945), (-0.436, yu + 0.030, -0.978), (-0.470, yu + 0.047, -0.996), (-0.60, yu + 0.048, -0.998), (-0.755, yu + 0.047, -0.996), (-0.790, yu + 0.030, -0.978), (-0.802, yu + 0.004, -0.945)], 3), 0.012, T['bar'], n=8)
    # pabuçlar
    for x in (0.60, -0.02, -0.60):
        box(Drop(g, (0, -1, 0)), (x, YR + 0.013, -0.932), (0.044, 0.028, 0.050), bev=0.005)
    for (x, z) in ((0.967, -1.10), (-0.967, -1.10), (0.965, -1.50), (-0.965, -1.50)):
        y_ = slope_y(x)
        box(Drop(g, (0, -1, 0)), (x, (y_ + yu - 0.012) / 2, z), (0.030, yu - 0.012 - y_ + 0.01, 0.044), bev=0.004)
    for x in (0.962, -0.337, -0.962):
        yb = YR if abs(x) < XR else slope_y(x)
        # U kanal: taban ve iki yanak; arka levhadan dışarı taşar, ucunda aşağı sarkan dil
        boxr(g, x - 0.036, x + 0.036, yu - 0.034, yu - 0.026, ZR - 0.045, ZR + 0.190, bev=0.002)
        for sx in (-1, 1):
            boxr(g, x + sx * 0.032 - 0.004, x + sx * 0.032 + 0.004, yu - 0.0325, yu + 0.026, ZR - 0.045, ZR + 0.190, bev=0.002)
        if abs(x) > XR:
            boxr(Drop(g, (0, 1, 0)), x - 0.026, x + 0.026, yb - 0.01, yu - 0.030, ZR + 0.030, ZR + 0.110, bev=0.004)
        with g.lvl(1):
            cyl(g, (x, yu, ZR + 0.14), 0.009, 0.090, 'x', STEEL_C, STEEL, n=8)
            cyl(g, (x, yu, ZR - 0.026), 0.009, 0.090, 'x', STEEL_C, STEEL, n=8)
    # altıgen kutular: biri arkada (ucu geriye), ikisi yanlarda (ucu dışa)
    hex_box(g, (0.473, YR, -1.668), math.pi, T, None, 0.140, 0.120)
    yh = 1.540
    for s in (-1, 1):
        dr = lambda z: (slope_y(1.100 + z) if 1.100 + z < HXV else YV - (1.100 + z - HXV) / (HXB - HXV) * (YV - YSP)) - yh
        hex_box(g, (s * 1.100, yh, -1.240), s * math.pi / 2, T, dr)
        boxr(Drop(g, (0, 1, 0)), *X(s, 1.088, 1.128), yh - 0.02, yh + 0.004, -1.240 - 0.19, -1.240 + 0.19, bev=0.002, lvl=1)
        # yuvarlak kapaklar (arka köşelere yakın)
        M = on_slope(s, 1.093, -1.690)
        with g.at(M):
            lathe(g, (0, 0, 0), 'z', [(0.120, 0.0), (0.118, 0.012), (0.102, 0.014), (0.100, 0.020), (0.094, 0.024), (0.0, 0.026)], hand, n=26)
            with g.lvl(1):
                for a in (0.9, 0.9 + math.pi):
                    lathe(g, (0.056 * math.cos(a), 0.056 * math.sin(a), 0.025), 'z', [(0.014, 0.0), (0.013, 0.008), (0.0, 0.013)], STEEL_C, STEEL, n=8)
        fork_rest(g, s * 0.892, -0.742, 0.156, -1)
        fork_rest(g, s * 0.904, -1.806, 0.150, 1)
    # kilit çubuğu: taban, iki yatak, çelik mil
    box(Drop(g, (0, -1, 0)), (0.106, YR + 0.006, -1.556), (0.086, 0.012, 0.340), bev=0.003)
    for z in (-1.436, -1.676):
        box(Drop(g, (0, -1, 0)), (0.106, YR + 0.040, z), (0.056, 0.060, 0.034), bev=0.008)
    cyl(g, (0.106, YR + 0.050, -1.551), 0.0145, 0.300, 'z', BRIGHT_C, BRIGHT, n=10)
    with g.lvl(1):
        cyl(g, (0.106, YR + 0.050, -1.491), 0.022, 0.045, 'z', n=12)
        nut_line(g, (0.076, YR + 0.012, -1.406), (0.076, YR + 0.012, -1.706), 2, (0, 1, 0), 0.014)
        nut_line(g, (0.136, YR + 0.012, -1.406), (0.136, YR + 0.012, -1.706), 2, (0, 1, 0), 0.014)
        # arka kenarda mantar başlı dikme (arkadan görünen)
        lathe(g, (0.100, YR, ZR + 0.045), 'y', [(0.036, 0.0), (0.036, 0.010), (0.026, 0.014), (0.023, 0.078), (0.036, 0.088), (0.041, 0.106), (0.038, 0.124), (0.024, 0.138), (0.0, 0.143)], n=14)
        box(Drop(g, (0, -1, 0)), (0.100, YR + 0.006, ZR + 0.045), (0.100, 0.012, 0.070), bev=0.003)
        box(Drop(g, (0, -1, 0)), (-0.288, YR + 0.018, -1.579), (0.045, 0.036, 0.040), bev=0.006)
        tube(g, smooth([(-0.10, YR + 0.05, ZR + 0.06), (-0.16, YR + 0.075, ZR + 0.10), (-0.24, YR + 0.06, ZR + 0.07), (-0.30, YR + 0.03, ZR + 0.05)], 3), 0.014, hand, PAINT, n=7)


def side_racks(g, T):
    """Yanlarda yatay basamak rafları (boru çerçeve ve çubuklar) ve arkada katlanır raylar: kılıf ve yedek kap dayanakları."""
    for s in (-1, 1):
        # basamak rafı
        z0, z1 = -0.566, 0.574
        xi, yi, xo, yo = 0.945, 1.634, 1.350, 1.622
        L = smooth([(s * xi, yi, z0), (s * (xo - 0.07), yo + 0.003, z0), (s * xo, yo, z0 + 0.07), (s * xo, yo, z1 - 0.07), (s * (xo - 0.07), yo + 0.003, z1), (s * xi, yi, z1)], 3)
        tube(g, L, 0.0145, T['bar'], PAINT, n=8)
        rod(g, [(s * xi, yi, z0), (s * xi, yi, z1)], 0.0115, T['bar'], n=7)
        for k in range(1, 8):
            zz = z0 + (z1 - z0) * k / 8
            rod(g, [(s * xi, yi, zz), (s * xo, yo, zz)], 0.0075, T['bar'], n=6, lvl=0 if k % 2 == 0 else 1)
        for xx in (1.07, 1.21):
            t = (xx - xi) / (xo - xi)
            rod(g, [(s * xx, yi + (yo - yi) * t, z0), (s * xx, yi + (yo - yi) * t, z1)], 0.0075, T['bar'], n=6, lvl=1)
        for zz in (-0.468, -0.038, 0.417):
            rod(g, [(s * 1.255, 1.625, zz), (s * 1.215, slope_y(1.215) - 0.004, zz)], 0.0115, T['bar'], n=7)
            box_on(g, on_slope(s, 1.215, zz), (0, 0), (0.040, 0.036, 0.008), T['bar'], bev=0.002, lvl=1)
        # arka raylar: iki dikme, enine borular, boyuna uzun boru, uçlarda kısa tutamaklar
        yt = 1.772
        for zz, zd in ((-0.665, -1), (-1.865, 1)):
            rod(g, [(s * 1.335, 1.458, zz), (s * 1.335, yt, zz)], 0.0160, T['bar'], n=10)
            tube(g, [(s * 1.085, yt, zz), (s * 1.485, yt, zz)], 0.0160, T['bar'], PAINT, n=10)
            rod(g, [(s * 1.482, yt, zz - 0.012 * zd), (s * 1.482, yt - 0.010, zz + zd * 0.300)], 0.0125, T['bar'], n=8)
            rod(g, smooth([(s * 1.160, yt - 0.004, zz), (s * 1.120, yt - 0.030, zz + zd * 0.006), (s * 1.078, yt - 0.095, zz + zd * 0.014), (s * 1.056, slope_y(1.056) - 0.004, zz + zd * 0.02)], 3),
                0.0130, T['bar'], n=8)
            hexa(g, [(s * 1.335, yt - 0.085, zz - 0.004), (s * 1.335, yt - 0.085, zz + 0.004), (s * 1.335, yt - 0.015, zz + 0.004), (s * 1.335, yt - 0.015, zz - 0.004),
                     (s * 1.405, yt - 0.020, zz - 0.004), (s * 1.405, yt - 0.020, zz + 0.004), (s * 1.405, yt - 0.013, zz + 0.004), (s * 1.405, yt - 0.013, zz - 0.004)], lvl=1)
            # yuvarlak yansıtıcı
            cyl(g, (s * 1.354, 1.540, zz), 0.030, 0.010, 'x', 0x8C7A5A, PAINT, n=16)
            # yan levhadaki yuva: iki menteşe kulağı, dışa uzanan kollarda siyah blok, altta iki cıvatalı pabuç
            yk = 1.452
            xk = side_x(yk) if yk < YV else HXV
            with g.lvl(1):
                for dz in (-0.024, 0.024):
                    prism(g, [(s * (HXV - 0.01), YV + 0.012), (s * (HXV + 0.005), YV - 0.040), (s * 1.335, yk - 0.016), (s * 1.352, yk + 0.006), (s * 1.335, yk + 0.022)][::s], zz + dz - 0.005, zz + dz + 0.005, 'xy', bev=0.0015)
                cyl(g, (s * 1.335, yk + 0.004, zz), 0.0095, 0.070, 'z', STEEL_C, STEEL, n=8)
                yA, yB = 1.408, 1.330
                for dz in (-0.022, 0.022):
                    rod(g, [(s * side_x(yA), yA, zz + dz), (s * 1.400, yA - 0.004, zz + dz)], 0.0065, n=6)
                    rod(g, smooth([(s * 1.398, yA - 0.004, zz + dz), (s * 1.396, yA - 0.040, zz + dz), (s * side_x(yB) + s * 0.010, yB + 0.004, zz + dz * 1.4)], 2), 0.0065, n=6)
            box(g, (s * 1.408, yA + 0.022, zz), (0.050, 0.046, 0.056), BLACK_C, RUBBER, bev=0.004)
            M = on_side(s, yB, zz)
            box_on(g, M, (0, 0), (0.092, 0.026, 0.012), bev=0.003, lvl=1)
            with g.at(M), g.lvl(2):
                nut(g, (-0.034, 0, 0.012), (0, 0, 1), 0.018)
                nut(g, (0.034, 0, 0.012), (0, 0, 1), 0.018)
            cyl(g, (s * 1.335, yt, zz), 0.0225, 0.056, 'x', T['bar'], PAINT, n=10, lvl=1)
        tube(g, [(s * 1.385, yt + 0.004, -0.620), (s * 1.392, yt + 0.004, -1.930)], 0.0150, T['bar'], PAINT, n=10)
        for zz in (-0.99, -1.10):
            cyl(g, (s * 1.387, yt + 0.004, zz), 0.0185, 0.055, 'z', T['bar'], PAINT, n=10, lvl=1)
        # ikişer kırmızı lamba (arka köşede, kutunun üstünde)
        x0, x1 = X(s, 1.128, 1.280)
        boxr(Drop(g, (0, -1, 0)), x0, x1, slope_y(1.255) - 0.01, 1.605, ZR + 0.012, ZR + 0.074, bev=0.006)
        for xx in (1.174, 1.238):
            with g.at(Tr(s * xx, 1.642, ZR + 0.050) @ Ry(math.pi)):
                lathe(g, (0, 0, 0), 'z', [(0.0, -0.044), (0.022, -0.039), (0.029, -0.022), (0.030, 0.026), (0.034, 0.028), (0.034, 0.042), (0.0225, 0.044), (0.0215, 0.038)], n=16)
                lathe(g, (0, 0, 0), 'z', [(0.0215, 0.038), (0.014, 0.043), (0.0, 0.045)], 0x5E2A1C, GLASS, n=14)
                box(g, (0, -0.036, -0.010), (0.030, 0.020, 0.050), bev=0.003, lvl=1)


# ================================================================ yanlar
def LZ(px, py, k=1.0):
    """Kullanıcının sol yan görselindeki piksel → (z, y) (gövdeye göre: tekerlerin kaydırması çıkarılmış)."""
    return (1184 - px) / 248.6 / k + DZ[1], 1.76 - (1.76 - (800 - py) / 248.6) / k


def RZ(px, py, k=1.0):
    return ((px - 497) / 207.6 - 0.2) / k + 0.2 + DZ[-1], 1.76 - (1.76 - (690 - py) / 207.6) / k


def spade_bracket(g, s, z, T):
    """Omuzda sivri tepeli bağlama levhası, altında küçük kare levha (branda ve teçhizat bağları)."""
    M = on_side(s, 1.470, z)
    plate_on(g, M, [(-0.030, -0.045), (0.030, -0.045), (0.030, 0.015), (0.0, 0.052), (-0.030, 0.015)], 0.010, bev=0.002, lvl=1)
    M2 = on_side(s, 1.120, z)
    plate_on(g, M2, rrect(-0.028, -0.028, 0.028, 0.028, 0.004, 1), 0.012, bev=0.002, lvl=1)
    with g.lvl(2):
        for (MM, pts) in ((M, ((-0.016, -0.028), (0.016, -0.028), (0.0, 0.010))), (M2, ((-0.016, -0.014), (0.016, 0.014)))):
            with g.at(MM):
                for p in pts:
                    nut(g, (p[0], p[1], 0.010), (0, 0, 1), 0.012)


def side_clip(g, s, z, y, a=0.35):
    """Omuz altında kelebek kancalı küçük kilit."""
    with g.at(on_side(s, y, z) @ Rz(a)), g.lvl(1):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.005), (0.026, 0.070, 0.010), bev=0.002)
        torus(g, (0, 0.022, 0.010), 'z', 0.011, 0.0045, STEEL_C, STEEL, n=10, m=5)
        nut(g, (0, -0.022, 0.010), (0, 0, 1), 0.013, lvl=2)


def cable_clamp(g, s, z, y0, y1):
    """Halatı yan levhaya bastıran iki parçalı kelepçe."""
    with g.at(on_side(s, (y0 + y1) / 2, z) if z < ZCV else on_cheek(s, (y0 + y1) / 2, z)), g.lvl(1):
        h = abs(y1 - y0)
        box(Drop(g, (0, 0, -1)), (0, 0, 0.017), (0.026, h, 0.034), bev=0.004)
        nut(g, (0, h / 2 - 0.014, 0.034), (0, 0, 1), 0.014, lvl=2)


def thimble(g, p, d, s, L=0.20, w=0.062):
    """Halat gözü: dövme yüksük (uzun halka) ve kovan; p kovanın halat ucu, d göz yönü."""
    d = Vector(d).normalized()
    n = Vector((s * N_SIDE.x, N_SIDE.y, 0)) if d.z < 0.99 else Vector((s, 0, 0))
    M = basis(p, n, d)
    with g.at(M):
        cyl(g, (0, 0.038, 0), 0.0220, 0.086, 'y', STEEL_C, STEEL, n=10)
        R0 = w / 2
        pts = [(0.010, 0.070, 0)]
        for k in range(9):
            a = -0.35 + (math.pi + 0.70) * k / 8
            pts.append((R0 * math.cos(a), L - R0 + R0 * math.sin(a), 0))
        pts.append((-0.010, 0.070, 0))
        tube(g, pts, 0.0125, STEEL_C, STEEL, n=8)


def side_left(g, T):
    s = 1
    dz = DZ[1]
    hand = T['hand']
    # oluklu levha (çatı pahında) ve çerçevesi
    M0 = on_slope(s, (XR + HXV) / 2, 1.575)
    zL = 0.618
    wS = 0.200                                                # pah boyunca yarı en
    with g.at(M0):                                          # yerel x: z boyunca geriye, y: içe-yukarı
        box(Drop(g, (0, 0, -1)), (0, 0, 0.007), (2 * zL, 2 * wS - 0.02, 0.014), bev=0.003)
        nr = 36
        for k in range(nr):
            xx = -zL + 0.035 + (2 * zL - 0.07) * k / (nr - 1)
            lv = 1
            sk = 0.0
            hexa(Drop(g, (0, 0, -1)), [(xx - 0.0110 - sk, -wS + 0.040, 0.014), (xx + 0.0110 - sk, -wS + 0.040, 0.014), (xx + 0.0110 + sk, wS - 0.040, 0.014), (xx - 0.0110 + sk, wS - 0.040, 0.014),
                                       (xx - 0.0045 - sk, -wS + 0.047, 0.0215), (xx + 0.0045 - sk, -wS + 0.047, 0.0215), (xx + 0.0045 + sk, wS - 0.047, 0.0215), (xx - 0.0045 + sk, wS - 0.047, 0.0215)], lvl=lv)
        with g.lvl(2):
            for yy in (-wS + 0.024, wS - 0.024):
                nut_line(g, (-zL + 0.03, yy, 0.014), (zL - 0.03, yy, 0.014), 9, (0, 0, 1), 0.015)
    # ızgara: koyu boşluk, dört eğik kanat, orta bölme, çerçeve
    M1 = on_slope(s, (XR + HXV) / 2, 0.803)
    with g.at(M1):
        w, h = 0.290, 2 * wS - 0.02
        quad(g, [(-w / 2, -h / 2, 0.002), (w / 2, -h / 2, 0.002), (w / 2, h / 2, 0.002), (-w / 2, h / 2, 0.002)], (0, 0, 1), 0x0F1112, BLACK)
        for (x0, x1, y0, y1) in ((-w / 2, w / 2, -h / 2, -h / 2 + 0.018), (-w / 2, w / 2, h / 2 - 0.018, h / 2), (-w / 2, -w / 2 + 0.014, -h / 2 + 0.018, h / 2 - 0.018), (w / 2 - 0.014, w / 2, -h / 2 + 0.018, h / 2 - 0.018)):
            boxr(Drop(g, (0, 0, -1)), x0, x1, y0, y1, 0.0, 0.034, T['grille'], bev=0.003)
        for (yy, xa, xb) in ((-0.124, -w / 2 - 0.004, w / 2 + 0.034), (0.010, -w / 2 - 0.004, w / 2 + 0.030), (0.143, -w / 2 - 0.004, w / 2 + 0.022)):
            # üç geniş kanat: pahla hemen hemen koşut, boşluğun üstünde durur, arkada çerçeveden taşar; araları koyu görünür
            hexa(g, [(xa, yy - 0.036, 0.040), (xb, yy - 0.036, 0.040), (xb, yy - 0.035, 0.047), (xa, yy - 0.035, 0.047),
                     (xa, yy + 0.032, 0.033), (xb - 0.010, yy + 0.032, 0.033), (xb - 0.010, yy + 0.033, 0.040), (xa, yy + 0.033, 0.040)], T['grille'])
            boxr(g, -w / 2 + 0.014, w / 2 - 0.014, yy - 0.072, yy - 0.066, 0.004, 0.018, T['grille'], lvl=1)
        box(g, (0.0, 0, 0.016), (0.008, h - 0.03, 0.024), T['grille'], lvl=1)
        with g.lvl(1):
            for (xx, yy) in ((w / 2 + 0.052, 0.030), (w / 2 + 0.064, -0.112)):
                rod(g, [(xx, yy, 0.022), (xx + 0.045, yy, 0.026)], 0.0085, n=7)
                lathe(g, (xx + 0.050, yy, 0), 'z', [(0.019, 0.0), (0.018, 0.030), (0.012, 0.038), (0.0, 0.039)], n=10)
                box(g, (xx - 0.004, yy, 0.016), (0.016, 0.014, 0.020), BRIGHT_C, BRIGHT, bev=0.002)
            for xx in (-0.07, 0.07):
                cyl(g, (xx, h / 2 - 0.012, 0.038), 0.008, 0.034, 'x', STEEL_C, STEEL, n=6)
    # dolum kapakları ve yanlarında kilit topuzları
    for (z, zk) in ((0.226, 0.322), (-0.270, -0.178)):
        with g.at(on_slope(s, 1.130, z)):
            lathe(g, (0, 0, 0), 'z', [(0.072, 0.0), (0.072, 0.010), (0.066, 0.012), (0.066, 0.028), (0.060, 0.034), (0.0, 0.037)], T['fuel'], n=22)
            with g.lvl(2):
                nut_ring(g, (0, 0, 0.035), (0, 0, 1), 0.044, 3, 0.013)
        with g.at(on_slope(s, 1.120, zk)), g.lvl(1):
            lathe(g, (0, 0, 0), 'z', [(0.026, 0.0), (0.026, 0.014), (0.021, 0.036), (0.010, 0.044), (0.0, 0.045)], hand, n=12)
            beam_(g, (0, 0, 0.030), (0.058, -0.030, 0.030), 0.018, 0.012, hand)
    # kilitler ve bağ levhaları
    for (z, y, a) in ((2.232, 1.446, 1.05), (1.856, 1.440, -0.6), (1.527, 1.442, 1.05), (1.139, 1.434, 0.0), (0.796, 1.432, -0.6)):
        side_clip(g, s, z + dz, y, a)
    for z in (1.456, -0.145):
        spade_bracket(g, s, z + dz, T)
    # çekme halatı: göz omuzun altında, ilmek geride, öbür uç çamurluk boyunca burundaki kancaya
    up = [(1215, 215), (1290, 222), (1340, 228), (1375, 230), (1420, 225), (1480, 208), (1550, 205), (1590, 207), (1620, 250), (1630, 282), (1618, 312), (1588, 336), (1545, 341),
          (1500, 336), (1440, 320), (1400, 305), (1375, 300), (1300, 292), (1200, 290), (1130, 292), (1050, 300), (980, 315), (920, 335), (870, 358), (820, 372), (770, 376), (700, 372)]
    P = []
    for (X_, Y_) in up:
        z, y = LZ(250 + X_ / 2.5, 370 + Y_ / 2.5)
        P.append(side_pt(s, y, z, 0.016))
    for (X_, Y_) in ((1200, 560), (1050, 545), (930, 522), (850, 545), (700, 556), (560, 552), (490, 556)):
        z, y = LZ(20 + X_ / 2.6, 300 + Y_ / 2.6, 0.985)
        P.append(side_pt(s, max(y, yf(z) + 0.022), z, 0.020))
    q, d = hook_ring(g, s)
    P += [Vector((1.115, 1.128, 3.915)), Vector((1.108, 1.092, 4.010)), q + d * 0.115 + Vector((0.018, 0.002, 0)), q + d * 0.050]
    Q = smooth(P, 2)
    tube(g, Q, 0.0125, STEEL_C, STEEL, n=7, pat=P_WEAVE)
    thimble(g, P[0] + Vector((0, -0.006, -0.046)), (0, 0.02, 1), s, L=0.238, w=0.100)
    cylp(g, q - d * 0.016, q + d * 0.085 + Vector((0.008, 0, 0)), 0.0215, STEEL_C, STEEL, n=10)
    z, y = LZ(250 + 1142 / 2.5, 370 + 198 / 2.5)
    with g.at(on_side(s, y - 0.012, z)):                    # gözün içinden geçen takoz
        lathe(g, (0, 0, 0), 'z', [(0.030, 0.0), (0.029, 0.034), (0.024, 0.040), (0.0, 0.041)], 0x6E7A74, PAINT, n=10, M=Sc(1.15, 1.66, 1))
    with g.at(on_side(s, 1.3, 2.0)), g.lvl(1):
        for (zz, yy) in ((2.268, 1.412), (2.162, 1.412), (2.015, 1.412)):
            lathe(g, (2.0 - zz, (yy - 1.3) * 1.07, 0), 'z', [(0.016, 0.0), (0.015, 0.008), (0.007, 0.013), (0.0, 0.014)], n=8)
    for (z, y0, y1) in ((1.536 + dz, 1.322, 1.392), (1.536 + dz, 1.208, 1.290), (3.245 + dz, 1.185, 1.265)):
        cable_clamp(g, s, z, y0, y1)
    # yanak: gözetleme yarığı, tutamak, basamak kutusu, kilit
    cheek_common(g, s, T, 2.630)
    with g.at(on_cheek(s, 1.630, 2.630)):
        rod(g, smooth([(-0.100, -0.030, 0.0), (-0.098, -0.012, 0.030), (-0.060, 0.002, 0.040), (0.060, 0.002, 0.040), (0.098, -0.012, 0.030), (0.100, -0.030, 0.0)], 3), 0.012, hand, n=8)
    with g.at(on_cheek(s, 1.262, 2.905)):
        with g.lvl(1):
            box(Drop(g, (0, 0, -1)), (0, 0, 0.018), (0.112, 0.125, 0.036), bev=0.005)
            box(g, (0, 0, 0.040), (0.012, 0.120, 0.012), bev=0.002)
            for (dx, dy) in ((-0.072, 0.045), (0.072, 0.045), (-0.072, -0.045), (0.072, -0.045)):
                box(Drop(g, (0, 0, -1)), (dx, dy, 0.006), (0.036, 0.030, 0.012), bev=0.002)
                nut(g, (dx, dy, 0.012), (0, 0, 1), 0.014, lvl=2)
    with g.at(on_cheek(s, 1.235, 2.437) @ Rz(-0.25)), g.lvl(1):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.010), (0.024, 0.072, 0.020), STEEL_C, STEEL, bev=0.003)
        torus(g, (0.004, 0.040, 0.016), 'z', 0.012, 0.005, STEEL_C, STEEL, n=10, m=5)
    # çatı köşesindeki kilit
    with g.lvl(1):
        box(g, (1.175, 1.640, 2.325), (0.045, 0.045, 0.070), bev=0.006)
        torus(g, (1.205, 1.628, 2.295), 'x', 0.022, 0.008, STEEL_C, STEEL, n=12, m=6)
        cyl(g, (1.195, 1.640, 2.355), 0.020, 0.030, 'x', STEEL_C, STEEL, n=10)


def cheek_common(g, s, T, zc=2.645):
    """İki yanakta ortak: gözetleme yarığı (yuvarlak uçlu cam), dört kubbe somun, kaymaz yama."""
    M = on_cheek(s, 1.530, zc)
    with g.at(M):
        oval = lambda w, h: rrect(-w / 2, -h / 2, w / 2, h / 2, h / 2 - 0.0005, 5)
        plate(Drop(g, (0, 0, -1)), oval(0.222, 0.086), [oval(0.192, 0.056)[::-1]], 0.0, 0.006, 'xy', bev=0.002)
        quad(g, [(p[0], p[1], 0.0015) for p in oval(0.192, 0.056)], (0, 0, 1), 0x6C7A84, GLASS)
        for (dx, dy) in ((-0.146, 0.077), (0.147, 0.080), (-0.147, -0.045), (0.147, -0.042)):
            lathe(g, (dx, dy, 0), 'z', [(0.0125, 0.0), (0.0115, 0.006), (0.0, 0.011)], STEEL_C, STEEL, n=8, lvl=2)


def side_right(g, T):
    s = -1
    dz = DZ[-1]
    hand = T['hand']
    cheek_common(g, s, T, 2.745)
    # malzeme kutusu: iki parça kapaklı (aralarında alçak kenar), dört üst kilit, iki alt kilit
    zA, zB = -1.785, -0.794
    yt = 1.470
    x_ = lambda y, d: -(side_x(y) + d)
    sec = [(x_(1.110, 0.0), 1.110), (x_(1.110, 0.105), 1.118), (x_(1.300, 0.155), 1.300), (x_(yt, 0.205), yt - 0.010), (x_(yt, 0.0), yt)]
    plate(g, [(p[0], p[1]) for p in sec], [], zA, zB, 'xy', T['box'], bev=0.006)
    for (za, zb) in ((zA - 0.012, zA + 0.352), (zB - 0.301, zB + 0.012)):
        hexa(g, [(x_(yt, -0.004), yt - 0.002, za), (x_(yt, 0.214), yt - 0.014, za), (x_(yt, 0.214), yt - 0.014, zb), (x_(yt, -0.004), yt - 0.002, zb),
                 (x_(yt, -0.004), yt + 0.014, za), (x_(yt, 0.214), yt + 0.006, za), (x_(yt, 0.214), yt + 0.006, zb), (x_(yt, -0.004), yt + 0.014, zb)], T['box'], bev=0.003)
    fx = lambda y: -(side_x(1.3) + 0.155 + (y - 1.3) * (0.205 - 0.155 - (side_x(1.3) - side_x(yt))) / (yt - 1.3))
    with g.lvl(1):
        for z in (-1.697, -1.502, -1.032, -0.830):
            xx = fx(1.400)
            box(g, (xx - 0.008, 1.396, z), (0.014, 0.082, 0.026), T['hand'], bev=0.003)
            torus(g, (xx - 0.013, 1.442, z), 'x', 0.017, 0.0052, STEEL_C, STEEL, n=10, m=5, M=Sc(1, 1.25, 0.95))
            box(g, (xx - 0.012, 1.363, z), (0.022, 0.018, 0.032), T['hand'], bev=0.003)
            box(g, (xx - 0.006, 1.458, z), (0.020, 0.022, 0.040), bev=0.003)
        for z in (-1.620 + dz, -1.010 + dz):
            M = on_side(s, 1.084, z)
            with g.at(M):
                box(Drop(g, (0, 0, -1)), (0, 0.010, 0.036), (0.052, 0.040, 0.072), bev=0.006)
                nut(g, (0, 0.006, 0.072), (0, 0, 1), 0.020, lvl=2)
    # yuvarlak cıvatalı kapak: çerçeve halkası, menteşe ve mandal
    with g.at(on_side(s, 1.285, -0.060 + dz)):
        torus(g, (0, 0, 0.001), 'z', 0.118, 0.0055, T['weld'], n=32, m=6)
        lathe(g, (0, 0, 0), 'z', [(0.113, 0.0), (0.112, 0.009), (0.106, 0.012), (0.0, 0.013)], n=30)
        with g.lvl(1):
            for yy in (-0.087, 0.083):
                lathe(g, (0.004, yy, 0.012), 'z', [(0.017, 0.0), (0.016, 0.009), (0.008, 0.014), (0.0, 0.015)], n=10)
            hinge(g, (0.122, 0.004, 0.014), 'y', 0.010, 0.066, knuckles=3)
            box(Drop(g, (0, 0, -1)), (0.142, 0.004, 0.008), (0.040, 0.066, 0.016), bev=0.003)
            box(Drop(g, (0, 0, -1)), (0.100, 0.004, 0.018), (0.036, 0.060, 0.012), bev=0.003)
            box(Drop(g, (0, 0, -1)), (-0.118, 0.0, 0.016), (0.090, 0.040, 0.020), bev=0.004)
            torus(g, (-0.118, 0.0, 0.028), 'z', 0.014, 0.005, STEEL_C, STEEL, n=10, m=5)
    for z in (1.363, -0.240):
        spade_bracket(g, s, z + dz, T)
    # çekme halatı: iki kat, ilmek geride, göz yanakta
    loop = [(1110, 345), (1060, 350), (1000, 335), (960, 310), (920, 295), (860, 275), (800, 255), (740, 235), (680, 210), (640, 190), (600, 190), (540, 205), (480, 222), (440, 228), (410, 227),
            (360, 212), (310, 198), (270, 203), (235, 215), (215, 250), (215, 290), (230, 330), (260, 355), (300, 358), (350, 340), (400, 310), (445, 297), (480, 300), (540, 315), (600, 335),
            (680, 342), (740, 343), (800, 338), (880, 325), (985, 315), (1060, 306), (1120, 310)]
    P = []
    for i, (X_, Y_) in enumerate(loop):
        z, y = RZ(620 + X_ / 2.5, 320 + Y_ / 2.5)
        P.append(side_pt(s, y, z, 0.016 + (0.018 if 2 < i < 6 else 0.0)))
    tube(g, smooth(P, 2), 0.0125, STEEL_C, STEEL, n=7, pat=P_WEAVE)
    d = Vector((0, -0.10, 1))
    thimble(g, P[-1] + Vector((-0.006, 0.006, -0.015)), d, s, L=0.252, w=0.082)
    thimble(g, P[0] + Vector((-0.004, 0.0, -0.01)), Vector((0, 0.10, 1)), s, L=0.226, w=0.074)
    z, y = RZ(620 + 640 / 2.5, 320 + 210 / 2.5)
    with g.at(on_side(s, y, z)):
        lathe(g, (0, 0.018, 0), 'z', [(0.034, 0.0), (0.034, 0.036), (0.028, 0.042), (0.0, 0.043)], 0x7C7F74, PAINT, n=10, M=Sc(1.0, 1.5, 1))
    for (z, y0, y1) in ((1.447 + dz, 1.318, 1.392), (1.447 + dz, 1.205, 1.285), (2.335 + dz, 1.218, 1.300)):
        cable_clamp(g, s, z, y0, y1)
    with g.at(on_side(s, 1.3, 1.9)), g.lvl(1):
        for (zz, y) in ((1.987, 1.402), (2.137, 1.402), (2.242, 1.402), (1.992, 1.165), (2.142, 1.165)):
            lathe(g, (-(1.9 - zz), (y - 1.3) * 1.07, 0), 'z', [(0.016, 0.0), (0.015, 0.008), (0.007, 0.013), (0.0, 0.014)], n=8)
    # yanakta tutamak (ön kenar boyunca), kaymaz yama ve kanca
    a, b = side_pt(s, 1.620, 2.968), side_pt(s, 1.496, 3.148)
    n = Vector((s * N_CHEEK.x, N_CHEEK.y, N_CHEEK.z))
    rod(g, smooth([a, a + n * 0.035 + (b - a) * 0.10, a + n * 0.045 + (b - a) * 0.25, b + n * 0.045 - (b - a) * 0.25, b + n * 0.035 - (b - a) * 0.10, b], 3), 0.012, hand, n=8)
    with g.at(on_cheek(s, 1.505, 2.418)), g.lvl(1):
        lathe(g, (0, 0, 0), 'z', [(0.032, 0.0), (0.030, 0.016), (0.018, 0.026), (0.0, 0.028)], n=12)
        box(g, (-0.034, -0.022, 0.012), (0.040, 0.030, 0.022), STEEL_C, STEEL, bev=0.004)
    # çatı pahında boru, yedek baklalar, küçük silindir menfez
    rod(g, [(-1.190, slope_y(1.190) + 0.022, 0.175), (-1.190, slope_y(1.190) + 0.022, 1.625)], 0.011, T['bar'], n=8)
    with g.lvl(1):
        for z in (0.225, 1.575):
            with g.at(on_slope(s, 1.190, z)):
                box(Drop(g, (0, 0, -1)), (0, 0, 0.018), (0.074, 0.052, 0.040), bev=0.004)
    spare_links(g, s, dz)
    # menfez: pahtan yükselen geniş konik tümsek üstünde, üstü açık kısa silindir; dibinde kaynak
    xv, zv = -1.010, 2.166
    with g.at(Tr(xv, 1.618, zv)):
        cone = []
        for k in range(26):
            a = 2 * math.pi * k / 26
            rb = 0.172
            px_, pz_ = rb * math.cos(a), rb * math.sin(a)
            top_ = YR if abs(xv + px_) < XR else slope_y(xv + px_)
            if zv + pz_ > ZCV:
                top_ = min(top_, top_ - 0.0)
            cone.append((px_, top_ - 1.618 + 0.002, pz_))
        surf(g, [cone, [(0.083 * math.cos(2 * math.pi * k / 26), 0.0, 0.083 * math.sin(2 * math.pi * k / 26)) for k in range(26)]], closed_u=True, out=(None, (0, 1, 0)))
        weld(g, [(p[0], p[1] + 0.002, p[2]) for p in cone + cone[:1]], r=0.0055, col=T['weld'], lvl=1)
        lathe(g, (0, 0, 0), 'y', [(0.0800, -0.004), (0.0800, 0.082), (0.0770, 0.084), (0.0740, 0.082), (0.0735, 0.020), (0.0, 0.018)], n=24)
        torus(g, (0, 0.003, 0), 'y', 0.082, 0.0055, T['weld'], n=24, m=5, lvl=1)


def spare_links(g, s, dz=0.0):
    """Çatı pahında iki yedek bakla: dişleri yukarıda; aralarında iki cıvatalı, pah boyunca uzanan tutucu lama."""
    W, hh, hl, hw = 0.35, SPEC.horn[0], SPEC.horn[2], SPEC.horn[1]
    for z in (1.727, 1.900):
        M = on_slope(s, 1.030, z, 0.022)
        with g.at(M @ Rz(math.pi / 2 - 0.13 * s)):
            # yerel x pah boyunca (palet eni), y araç boyunca
            box(g, (0, 0, 0), (W, 0.088, 0.022), TRACK_C, TRACK_K, bev=0.004)
            for sx in (-1, 1):
                hexa(Drop(g, (0, 0, -1)), [(sx * HO - hw / 2, -hl / 2, 0.010), (sx * HO + hw / 2, -hl / 2, 0.010), (sx * HO + hw / 2, hl / 2, 0.010), (sx * HO - hw / 2, hl / 2, 0.010),
                                           (sx * HO - hw * 0.30, -hl * 0.20, 0.010 + hh), (sx * HO + hw * 0.30, -hl * 0.20, 0.010 + hh), (sx * HO + hw * 0.30, hl * 0.20, 0.010 + hh),
                                           (sx * HO - hw * 0.30, hl * 0.20, 0.010 + hh)], TRACK_C, TRACK_K, bev=0.005)
                for sy in (-1, 1):
                    for xx in ((0.158, 0.05) if sy > 0 else (0.105, 0.0)):
                        if xx or sx > 0:
                            cyl(g, (sx * xx, sy * 0.050, 0), 0.0145, 0.046, 'x', TRACK_C, TRACK_K, n=8, lvl=1)
    with g.at(on_slope(s, 1.030, 1.812) @ Rz(-0.16 * s)):
        boxr(g, -0.017, 0.017, -0.200, 0.190, 0.034, 0.041, bev=0.002, lvl=1)
        for yy in (-0.188, 0.178):
            cyl(g, (0, yy, 0.022), 0.0085, 0.056, 'z', STEEL_C, STEEL, n=8, lvl=1)
            nut(g, (0, yy, 0.041), (0, 0, 1), 0.019, lvl=1)


# ================================================================ arka
def rear(g, T):
    """Arka levha: iki kapı (yuvarlak köşeli, kabarık), menteşeler, kollar, çeki kancaları, alt dudak ve kulaklar."""
    hand = T['hand']
    M = Tr(0, 0, ZR) @ Ry(math.pi)                          # yerel x = -x (bakanın sağı), z dışa (geriye)
    with g.at(M):
        for sd in (-1, 1):                                  # sd=-1: bakanın solu = aracın solu
            x0, x1 = (-0.925, -0.012) if sd < 0 else (0.012, 0.925)
            dr = rrect(x0, 0.785, x1, 1.612, 0.125, 6)
            plate(Drop(g, (0, 0, -1)), dr, [], 0.0, 0.034, 'xy', T['door'], bev=0.014, seg=2)
            hx = sd * 0.925
            for yy in (1.420, 1.010):
                with g.lvl(1):
                    box(Drop(g, (0, 0, -1)), (hx - sd * 0.030, yy, 0.044), (0.075, 0.072, 0.022), bev=0.004)
                    box(Drop(g, (0, 0, -1)), (hx + sd * 0.050, yy, 0.020), (0.058, 0.082, 0.040), bev=0.005)
                hinge(g, (hx + sd * 0.016, yy, 0.046), 'y', 0.016, 0.096, knuckles=3)
                nut_line(g, (hx - sd * 0.045, yy - 0.022, 0.055), (hx - sd * 0.045, yy + 0.022, 0.055), 2, (0, 0, 1), 0.014)
            for yy in (1.428, 0.968):
                px = sd * 0.070
                lathe(g, (px, yy, 0.034), 'z', [(0.030, 0.0), (0.028, 0.010), (0.020, 0.014), (0.018, 0.034), (0.0, 0.036)], hand, n=12)
                beam_(g, (px - sd * 0.014, yy + 0.002, 0.062), (px + sd * 0.060, yy - 0.004, 0.066), 0.024, 0.016, hand)
                beam_(g, (px + sd * 0.060, yy - 0.004, 0.066), (px + sd * 0.155, yy - 0.006, 0.060), 0.020, 0.013, hand)
            # kilit kutuları, küçük levhalar
            with g.lvl(1):
                plate_on(g, Tr(sd * 0.995, 1.275, 0), rrect(-0.036, -0.056, 0.036, 0.056, 0.006, 1), 0.012, bev=0.002)
                box(g, (sd * 0.995, 1.318, 0.022), (0.064, 0.014, 0.030), bev=0.003)
                beam_(g, (sd * 0.995, 1.292, 0.024), (sd * 0.995, 1.240, 0.030), 0.026, 0.016, STEEL_C, STEEL)
                cyl(g, (sd * 0.992, 1.242, 0.030), 0.014, 0.022, 'z', STEEL_C, STEEL, n=10)
                plate_on(g, Tr(sd * 1.285, 1.292, 0), rrect(-0.032, -0.034, 0.032, 0.034, 0.004, 1), 0.006, bev=0.001)
                box(g, (sd * 1.285, 1.326, 0.010), (0.066, 0.010, 0.016), bev=0.002)
            # çatı kanallarının ayağı (arka levhaya inen dil)
            for xx in ((sd * 0.962,) if sd < 0 else (sd * 0.962, 0.337)):
                plate_on(g, Tr(xx, 1.545, 0), rrect(-0.032, -0.060, 0.032, 0.050, 0.012, 2), 0.014, bev=0.003)
                beam_(g, (xx, 1.620, 0.030), (xx, 1.500, 0.030), 0.040, 0.024, hand)
            # arka çeki kancası
            xx = sd * 0.905
            plate_on(g, Tr(xx + sd * 0.012, 0.700, 0), [(-0.045, -0.085), (0.030, -0.085), (0.052, -0.040), (0.052, 0.050), (0.024, 0.082), (-0.045, 0.082)], 0.030, bev=0.006)
            tube(g, smooth([(xx, 0.775, 0.030), (xx, 0.790, 0.060), (xx, 0.750, 0.092), (xx, 0.690, 0.098), (xx, 0.635, 0.084), (xx, 0.618, 0.050), (xx, 0.630, 0.026)], 2), 0.0185, hand, PAINT, n=8)
            # alt dudaktan sarkan kulaklar
            box(g, (sd * 0.715, 0.588, -0.010), (0.130, 0.030, 0.045), bev=0.005)
        # alt dudak (kaynaklı çıta) ve iki kapının arasındaki dikme
        boxr(Drop(g, (0, 0, -1)), -0.965, 0.965, 0.600, 0.624, 0.0, 0.020, bev=0.005)
        boxr(Drop(g, (0, 0, -1)), -0.011, 0.011, 0.80, 1.60, 0.0, 0.020, T['sheet'], lvl=1)
        # oluk: kapıların üstünde yağmur çıtası
        boxr(Drop(g, (0, 0, -1)), -0.80, 0.80, 1.628, 1.640, 0.0, 0.020, bev=0.003, lvl=1)


# ================================================================ makineli tüfek (7,62 mm, sağ kapağın önünde)
def pkm_(g, T):
    """Kapak önündeki makineli tüfek: ayaklı kundak, ahşap iskelet dipçik ve kabza, katlı çatal ayak, yeşil mühimmat kutusu, kovan torbası."""
    x0, ya = -0.745, 2.040
    wood = 0x572A1E
    gun = 0x2A2D30
    # ayak: dik levhadaki taban, kovan, çatal
    yb = YGT + (ZGT - 3.125) * (YR - YGT) / (ZGT - ZFR)
    nz = Vector((0, 0.7733, 0.6341))
    with g.at(basis((x0, yb, 3.055), nz, (0, 1, 0))):
        box(Drop(g, (0, 0, -1)), (0, 0, 0.010), (0.135, 0.120, 0.020), bev=0.004)
        nut_ring(g, (0, 0, 0.020), (0, 0, 1), 0.050, 4, 0.016, a0=math.pi / 4, lvl=2)
    lathe(g, (x0, yb, 3.055), 'y', [(0.040, -0.01), (0.036, 0.055), (0.030, 0.065), (0.030, 0.200), (0.036, 0.205), (0.036, 0.235), (0.022, 0.240), (0.022, 0.290), (0.0, 0.290)], n=16)
    with g.lvl(1):
        lever(g, (x0 + 0.030, yb + 0.215, 3.055), (x0 + 0.105, yb + 0.245, 3.045), 0.007, knob=0.012)
    ym = yb + 0.290
    for sx in (-1, 1):
        prism(g, [(3.005, ym - 0.030), (3.105, ym - 0.030), (3.115, ym + 0.050), (3.090, ya - 0.040), (3.020, ya - 0.040), (2.995, ym + 0.050)], x0 + sx * 0.030 - 0.004, x0 + sx * 0.030 + 0.004, 'zy', bev=0.002)
    box(g, (x0, ym - 0.020, 3.055), (0.066, 0.030, 0.100), bev=0.005)
    # kundak: öne uzanan taşıyıcı
    boxr(g, x0 - 0.020, x0 + 0.020, ya - 0.072, ya - 0.050, 2.935, 3.300, bev=0.004)
    with g.at(Tr(x0, ya, 3.0)):
        # gövde
        boxr(g, -0.022, 0.022, -0.050, 0.026, -0.135, 0.185, gun, STEEL, bev=0.006)
        boxr(g, -0.026, 0.026, 0.020, 0.048, -0.080, 0.150, gun, STEEL, bev=0.008)
        boxr(g, -0.030, 0.030, -0.006, 0.022, 0.020, 0.105, gun, STEEL, bev=0.004)
        # gez, taşıma kolu
        with g.lvl(1):
            box(g, (0, 0.056, 0.085), (0.020, 0.018, 0.060), gun, STEEL, bev=0.003)
            tube(g, [(0.0, 0.030, 0.215), (0.030, 0.062, 0.215), (0.070, 0.088, 0.212)], 0.0055, gun, STEEL, n=6)
            cyl(g, (0.085, 0.100, 0.165), 0.013, 0.115, 'z', wood, WOOD, n=8)
            boxr(g, -0.050, -0.022, -0.012, 0.006, 0.030, 0.095, gun, STEEL, bev=0.003)
        # namlu: kanallı arka bölüm, ön bölüm, alev gizleyici, arpacık, gaz borusu
        cyl(g, (0, 0.006, 0.285), 0.0155, 0.21, 'z', gun, STEEL, n=12)
        cyl(g, (0, 0.006, 0.510), 0.0115, 0.26, 'z', gun, STEEL, n=10)
        lathe(g, (0, 0.006, 0.635), 'z', [(0.0115, 0.0), (0.017, 0.006), (0.017, 0.030), (0.013, 0.036), (0.0145, 0.085), (0.008, 0.086), (0.006, 0.050), (0.0, 0.050)], gun, STEEL, n=10)
        cyl(g, (0, -0.030, 0.330), 0.0105, 0.30, 'z', gun, STEEL, n=10)
        boxr(g, -0.013, 0.013, -0.042, 0.018, 0.455, 0.490, gun, STEEL, bev=0.003)
        with g.lvl(1):
            boxr(g, -0.006, 0.006, 0.016, 0.064, 0.600, 0.618, gun, STEEL, bev=0.002)
            torus(g, (0, 0.060, 0.609), 'z', 0.011, 0.003, gun, STEEL, n=10, m=5)
        # çatal ayak: açık, öne-aşağı
        for sx in (-1, 1):
            tube(g, [(sx * 0.012, -0.034, 0.440), (sx * 0.082, -0.235, 0.465), (sx * 0.110, -0.300, 0.470)], 0.008, gun, STEEL, n=7)
            box(g, (sx * 0.112, -0.303, 0.474), (0.030, 0.008, 0.040), gun, STEEL, bev=0.002, lvl=1)
        # dipçik: iskelet (ortası boş) ahşap; kabza
        stock = [(-0.135, 0.014), (-0.205, 0.018), (-0.265, 0.022), (-0.510, 0.018), (-0.518, 0.006), (-0.516, -0.098), (-0.500, -0.106), (-0.400, -0.090), (-0.370, -0.104), (-0.350, -0.098),
                 (-0.290, -0.048), (-0.240, -0.036), (-0.135, -0.040)]
        hole = [(-0.320, -0.016), (-0.350, 0.000), (-0.460, 0.000), (-0.480, -0.020), (-0.476, -0.054), (-0.455, -0.068), (-0.380, -0.066), (-0.345, -0.046)]
        plate(g, stock, [hole], -0.019, 0.019, 'zy', wood, WOOD, bev=0.006)
        boxr(g, -0.021, 0.021, -0.100, 0.012, -0.528, -0.514, gun, STEEL, bev=0.003)
        grip = [(-0.075, -0.048), (-0.120, -0.050), (-0.150, -0.148), (-0.138, -0.160), (-0.100, -0.156), (-0.088, -0.120)]
        prism(g, grip, -0.016, 0.016, 'zy', wood, WOOD, bev=0.006)
        tube(g, [(0.0, -0.048, 0.0), (0.0, -0.090, -0.010), (0.0, -0.094, -0.060), (0.0, -0.070, -0.082)], 0.004, gun, STEEL, n=5, lvl=1)
    # mühimmat kutusu (dış yanda): yeşil sac kutu, çerçeveli taşıyıcı, yarı açık kapak, fişek şeridi
    am = T['ammo']
    bx0, bx1, by0, by1, bz0, bz1 = -1.050, -0.805, 1.775, 2.022, 2.975, 3.112
    boxr(g, bx0, bx1, by0, by1, bz0, bz1, am, bev=0.022, seg=2)
    for yy in (by0 + 0.070, by1 - 0.055):
        for zz in (bz0 - 0.002, bz1 + 0.002):
            box(g, ((bx0 + bx1) / 2, yy, zz), (bx1 - bx0 - 0.04, 0.012, 0.010), am, bev=0.003, lvl=1)
    for (xa, xb) in ((bx0 - 0.008, bx0 + 0.010), (bx1 - 0.010, bx1 + 0.008)):
        boxr(g, xa, xb, by0 - 0.004, by0 + 0.130, bz0 - 0.008, bz1 + 0.008, bev=0.002)
    for zz in (bz0 - 0.010, bz1 + 0.010):
        boxr(g, bx0 - 0.0095, bx1 + 0.0095, by0 + 0.110, by0 + 0.1315, zz - 0.004, zz + 0.004, bev=0.002)
        for xx in (bx0 + 0.055, bx0 + 0.120, bx1 - 0.050):
            boxr(g, xx - 0.010, xx + 0.010, by0 + 0.004, by0 + 0.118, zz - 0.003, zz + 0.003, bev=0.001, lvl=1)
    boxr(g, bx0 - 0.004, bx1 + 0.06, by0 - 0.012, by0 - 0.002, bz0, bz1, bev=0.002)
    hexa(g, [(bx0 + 0.006, by1 + 0.006, bz0 + 0.004), (bx1 + 0.010, by1 + 0.062, bz0 + 0.004), (bx1 + 0.010, by1 + 0.062, bz1 - 0.004), (bx0 + 0.006, by1 + 0.006, bz1 - 0.004),
             (bx0 + 0.000, by1 + 0.020, bz0 + 0.004), (bx1 + 0.006, by1 + 0.078, bz0 + 0.004), (bx1 + 0.006, by1 + 0.078, bz1 - 0.004), (bx0 + 0.000, by1 + 0.020, bz1 - 0.004)], am, bev=0.004)
    with g.lvl(1):
        rod(g, smooth([(bx0 + 0.055, by1 + 0.034, 3.045), (bx0 + 0.045, by1 + 0.085, 3.045), (bx0 + 0.100, by1 + 0.100, 3.045), (bx0 + 0.155, by1 + 0.058, 3.045)], 3), 0.006, CANVAS_C, n=6, cls=CANVAS)
        for k in range(7):
            t = k / 6
            cyl(g, (bx1 - 0.060 + 0.090 * t, by1 - 0.004 + 0.022 * math.sin(math.pi * t) + 0.018 * t, 3.045), 0.0062, 0.072, 'z', BRASS_C, BRASS, n=7)
    # kovan torbası (iç yanda): kumaş, boğumlu
    cv = T['bag']
    secs = []
    for (yy, xa, xb, za, zb) in ((2.005, -0.715, -0.665, 2.965, 3.075), (1.950, -0.717, -0.637, 2.955, 3.085), (1.880, -0.715, -0.605, 2.960, 3.080), (1.842, -0.713, -0.615, 2.972, 3.070),
                                 (1.780, -0.715, -0.600, 2.950, 3.085), (1.705, -0.715, -0.581, 2.935, 3.095), (1.680, -0.705, -0.600, 2.950, 3.080)):
        secs.append([(xa, yy, za), (xb, yy + 0.008, za + 0.012), (xb + 0.006, yy + 0.008, (za + zb) / 2), (xb, yy + 0.008, zb - 0.012), (xa, yy, zb)])
    loft(g, secs, cv, CANVAS, pat=P_WEAVE)
    rod(g, [(-0.725, 1.905, 3.03), (-0.625, 1.905, 3.03)], 0.006, STEEL_C, n=6, cls=STEEL, lvl=1)


def pkm(g, T):
    """Makineli tüfek; ölçüleri eski çerçevede yazıldı, görsellere göre 7 cm önde durur."""
    with g.at(Tr(0, 0, 0.070)):
        pkm_(g, T)


def hook_ring(g, s):
    """Halatın burundaki ucu: kancanın gözünden geçen oval yüksük; kovanın başladığı nokta ve yön döner."""
    c = Vector((s * 1.016, 0.933, 4.258))
    d = Vector((0, 0.58, -0.815)).normalized()               # uzun eksen: geriye yukarı
    xa = Vector((1, 0, 0))
    a, b = 0.066, 0.088
    pts = []
    for k in range(18):
        t = 2 * math.pi * k / 18
        pts.append(c + xa * (a * math.cos(t)) + d * (b * math.sin(t) * (1.0 + 0.10 * math.sin(t))))
    tube(g, pts + pts[:1], 0.0155, STEEL_C, STEEL, n=8, caps=False)
    q = c + d * (b * 1.02) + xa * (s * 0.022)
    return q, d


def crew_hatch_low(g, c, rx, rz, T):
    """Sağdaki kapak: çatıyla hemen hemen bir düzeyde, kalın yuvarlak dudaklı, ortası kubbeli."""
    x, z = c
    n = 34
    M = Tr(x, YR, z) @ Sc(rx, 1, rz)
    lathe(g, (0, 0, 0), 'y', [(1.040, -0.004), (1.040, 0.006), (1.012, 0.010), (1.010, 0.020), (0.975, 0.029), (0.90, 0.032), (0.52, 0.035), (0.45, 0.038), (0.34, 0.052), (0.20, 0.061), (0.08, 0.065), (0.0, 0.0655)], T['hand'], n=n, M=M)
    with g.lvl(1):
        lathe(g, (x + 0.055, YR + 0.031, z + 0.155), 'y', [(0.030, 0.0), (0.029, 0.010), (0.018, 0.012), (0.016, 0.022), (0.0, 0.026)], n=10)
        for dx in (-0.022, 0.0):
            box(g, (x + dx - 0.015, YR + 0.024, z + rz + 0.004), (0.010, 0.030, 0.050), STEEL_C, STEEL, bev=0.002)
        for dx in (-0.115, 0.115):
            zz = z - rz * math.sqrt(1 - (dx / rx) ** 2)
            box(g, (x + dx, YR + 0.034, zz + 0.030), (0.064, 0.012, 0.080), bev=0.003)
            hinge(g, (x + dx, YR + 0.028, zz - 0.014), 'x', 0.013, 0.078, knuckles=3)


def roof_fittings(g, s, pairs, posts):
    """Çatı kenarı boyunca branda ve teçhizat bağları: ikişer kulaklı küçük tabanlar ve kısa dikmeler."""
    x = s * 0.762
    with g.lvl(1):
        for z in pairs:
            box(Drop(g, (0, -1, 0)), (x, YR + 0.004, z), (0.050, 0.008, 0.092), bev=0.001)
            for dz in (-0.024, 0.024):
                prism(g, [(-0.013, 0.0), (0.013, 0.0), (0.010, 0.030), (0.0, 0.040), (-0.010, 0.030)], x - 0.007, x + 0.007, 'zy', STEEL_C, STEEL, M=Tr(0, YR + 0.006, z + dz))
            cyl(g, (x, YR + 0.028, z), 0.0055, 0.064, 'z', STEEL_C, STEEL, n=6)
        for z in posts:
            box(Drop(g, (0, -1, 0)), (x, YR + 0.026, z), (0.026, 0.052, 0.022), bev=0.004)
            box(Drop(g, (0, -1, 0)), (x, YR + 0.004, z), (0.054, 0.008, 0.050), bev=0.001)


def seg_d(u, v, p, q):
    """(u, v) noktalarının p-q parçasına uzaklığı (boya kancası)."""
    import numpy as np
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = np.clip(((u - p[0]) * dx + (v - p[1]) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
    return np.hypot(u - p[0] - t * dx, v - p[1] - t * dy)


def track_paint_mt(P, C, near, links=None, mud=0x3E352A, dried=0x564C3E, dust=0x5E564B, rust=0x4C3A2D):
    """MT-LB paletinin dokusu (_sovpalet.track_paint'in çift dişli eşi): her texel kendi baklasının yerel koordinatında (a bakla boyunca,
    b pim çizgisinden dışa, sx palet ortasından). Kaburga üçgenden gelir; menteşe parmakları ve aralarındaki koyu boşluklar, ikinci ince
    kaburgalar, halkalı delikler ve ek yerleri burada kabartılır (P.H). Koyu gri-kahve çelik (pas yalnız iz), aşınmış açık kaburga sırtları ve
    pim başları, koyu girintiler; tekerlerin yolu ve dişlerin iç yanı parlak."""
    import numpy as np
    links = TRACK_LINKS if links is None else links
    trk = P.cover & near(TRACK_C)
    if not trk.any():
        return C
    ii = np.nonzero(trk)
    N = len(ii[0])
    px, py, pz = P.x[ii], P.y[ii], P.z[ii]
    nx_, ny_, nz_ = P.nx[ii], P.ny[ii], P.nz[ii]
    # bölgeler: 0 bağsız (yedek bakla), 1 levha, 2 kaburga sırtı, 3 kaburga yanı, 4 iç yüz, 5 teker yolu, 6 dişin tekere bakan yanı, 7 yan yüz, 8 diş,
    # 9 pim başı, 10 kabarık ayrıntı
    zone = np.zeros(N, np.int8)
    dark = np.zeros(N, np.float32)
    hgt = np.zeros(N, np.float32)
    for xc in sorted({l[0] for l in links}):
        sl_ = [l for l in links if l[0] == xc]
        W, eout, sp = sl_[0][1], sl_[0][4], sl_[0][5]
        ein, gh, gw = sp.ein, sp.grouser, sp.gw
        hh, hw, hl = sp.horn
        sel = np.abs(px - xc) < W / 2 + 0.024
        if not sel.any():
            continue
        si = np.nonzero(sel)[0]
        P0 = np.array([l[2] for l in sl_], np.float32)
        P1 = np.array([l[3] for l in sl_], np.float32)
        Cm = (P0 + P1) / 2
        U = P1 - P0
        Ls = np.linalg.norm(U, axis=1)
        U /= Ls[:, None]
        Nn = np.stack([U[:, 1], -U[:, 0]], 1)
        for c0 in range(0, len(si), 60000):
            cs = si[c0:c0 + 60000]
            qz, qy = pz[cs], py[cs]
            dz = qz[:, None] - Cm[None, :, 0]
            dy = qy[:, None] - Cm[None, :, 1]
            al = dz * U[None, :, 0] + dy * U[None, :, 1]
            ac = dz * Nn[None, :, 0] + dy * Nn[None, :, 1]
            score = np.maximum(np.abs(al) - Ls[None, :] / 2, 0) + np.abs(ac) * 0.5
            j = np.argmin(score, axis=1)
            r_ = np.arange(len(cs))
            sc, a, b, L = score[r_, j], al[r_, j], ac[r_, j], Ls[j]
            sx = np.abs(px[cs] - xc)
            ok = sc < 0.065
            nzy = nz_[cs] * Nn[j, 0] + ny_[cs] * Nn[j, 1]
            zr = np.where(sx < TRX[0], TRZ[0], np.where(sx > TRX[1], TRZ[1], TRZ[0] + (sx - TRX[0]) / (TRX[1] - TRX[0]) * (TRZ[1] - TRZ[0])))
            da = np.abs(a - zr)
            horn = (b < -ein - 0.003) & (np.abs(sx - HO) < hw / 2 + 0.008)
            sidef = np.abs(nx_[cs]) > 0.7
            outer = (nzy > 0.35) & (b > eout - 0.006) & ~horn
            gtop = outer & (da < gw / 2 + 0.003) & (b > eout + gh - 0.004)
            gfl = outer & ~gtop & (da < gw / 2 + gh * 0.8 + 0.004) & (b > eout + 0.0015)
            inner = (nzy < -0.5) & (b < -ein + 0.006) & ~horn
            path = inner & (sx < 0.078)
            hside = horn & (nx_[cs] * np.sign(px[cs] - xc) < -0.5)
            pin = (sx > W / 2 + 0.0012) & ~horn
            plate = ok & outer & ~gtop & ~gfl
            e = L / 2 - np.abs(a)
            loop = ((sx > 0.023) & (sx < 0.054)) | ((sx > 0.080) & (sx < 0.111))
            gap = ((sx >= 0.054) & (sx <= 0.080)) | ((sx >= 0.111) & (sx <= 0.149))
            ledge = np.minimum.reduce([np.abs(sx - 0.023), np.abs(sx - 0.054), np.abs(sx - 0.080), np.abs(sx - 0.111)])
            lp = plate & loop & (e < 0.0155)
            lpe = lp & ((ledge < 0.0032) | (e > 0.0125))
            lpc = lp & ~lpe & (np.abs(np.abs(sx - 0.067) - 0.0285) < 0.006) & (e < 0.008)
            gp = plate & gap & (e < 0.0115)
            jl = plate & ~loop & ~gap & (e < 0.0028)
            d2 = np.minimum(seg_d(sx, a, (0.0245, 0.044), (0.0245, 0.018)), seg_d(sx, a, (0.0245, 0.018), (0.043, -0.008)))
            rib2 = plate & (d2 < 0.0042) & ~lp & ~gp
            rr = np.hypot(sx - 0.1165, a + 0.011)
            ring = plate & (rr > 0.0072) & (rr < 0.0140) & ~gp
            hole = plate & (rr <= 0.0072)
            vl = plate & (np.abs(sx - 0.1500) < 0.0018) & (e > 0.012)
            z_ = np.where(outer, 1, 0)
            z_ = np.where(gfl, 3, z_)
            z_ = np.where(inner, 4, z_)
            z_ = np.where(path, 5, z_)
            z_ = np.where(sidef & ~horn, 7, z_)
            z_ = np.where((lpe | rib2 | ring), 10, z_)
            z_ = np.where(gtop, 2, z_)
            z_ = np.where(horn, 8, z_)
            he = horn & (hl * (0.5 - 0.26 * np.clip((-b - ein) / hh, 0, 1)) - np.abs(a) < 0.0070)      # dişin aşınmış, açık kenarı
            z_ = np.where(he, 10, z_)
            z_ = np.where(hside, 6, z_)
            z_ = np.where(pin, 9, z_)
            z_ = np.where(ok & (z_ == 0), 1, z_)
            zone[cs] = np.where(ok, z_, 0)
            sh = ok & sidef & ~horn & ~pin & (np.hypot(np.abs(a) - L / 2, b) < 0.0245)
            pc = ok & pin & (np.hypot(np.abs(a) - L / 2, b) > 0.0145)
            dark[cs] = np.maximum.reduce([gp * 0.86, hole * 0.92, jl * 0.72, vl * 0.45, lpc * 0.70, sh * 0.45, pc * 0.42, (horn & ~he) * 0.30,
                                          plate * 0.30 * np.clip(1 - (da - gw / 2 - gh * 0.8 - 0.002) / 0.007, 0, 1) * (b < eout + 0.003)]).astype(np.float32)
            hgt[cs] = 0.0022 * lp - 0.0035 * lpc + 0.0018 * (rib2 | ring) - 0.0040 * gp - 0.0045 * hole - 0.0015 * jl - 0.0010 * vl
    f, L_ = P.fbm, P.lin_hex
    hi, n2 = P.hi[ii], P.n2[ii]

    def mx(a_, b_, t):
        t = np.clip(t, 0, 1).astype(np.float32)[:, None]
        return a_ * (1 - t) + b_ * t

    rn = f(px * 13 + 2.1, py * 13 + 0.7, pz * 13 + 5.3, 3)
    rn2 = f(px * 31 + 7.7, py * 31 + 3.1, pz * 31 + 1.9, 2)
    mn = f(px * 5.3 + 1.1, py * 5.3 + 4.4, pz * 5.3 + 2.2, 3)
    mn2 = f(px * 17 + 3.3, py * 17 + 9.1, pz * 17 + 0.4, 2)
    #              0     1     2     3     4     5     6     7     8     9     10
    zr_ = np.array([0.20, 0.34, 0.12, 0.30, 0.34, 0.10, 0.12, 0.36, 0.28, 0.24, 0.18], np.float32)[zone]     # pas
    zp_ = np.array([0.20, 0.08, 0.78, 0.16, 0.0, 0.62, 0.58, 0.04, 0.16, 0.38, 0.42], np.float32)[zone]      # parlama
    zm_ = np.array([0.06, 0.13, 0.02, 0.16, 0.22, 0.06, 0.06, 0.16, 0.10, 0.05, 0.05], np.float32)[zone]     # çamur
    col = L_(0x54483C) * (0.82 + 0.36 * hi)[:, None]
    rustA = np.clip((rn - 0.28) / 0.36, 0, 1) * zr_
    rustC = mx(L_(rust) * (0.8 + 0.4 * hi)[:, None], L_(0x5F4734) * (0.85 + 0.3 * hi)[:, None], (rn2 - 0.58) / 0.22)
    col = mx(col, rustC, 0.86 * rustA)
    polA = zp_ * (0.72 + 0.30 * rn2)
    col = mx(col, L_(0x8A8177) * (0.85 + 0.25 * hi)[:, None], polA)
    col = mx(col, L_(0x17120E) * (0.8 + 0.4 * hi)[:, None], dark)
    mudA = np.clip(zm_ * np.clip(0.5 + 1.0 * (mn - 0.5), 0.1, 1.2) + 0.10 * np.clip((0.20 - py) / 0.2, 0, 1) * (zone != 2), 0, 0.85)
    dry = np.clip(0.35 + 0.8 * (mn2 - 0.5) + 0.5 * np.clip((py - 0.15) / 0.6, 0, 1), 0, 1)
    col = mx(col, mx(L_(mud), L_(dried), dry) * (0.85 + 0.3 * hi)[:, None], mudA * (1 - 0.5 * dark))
    upf = np.clip((ny_ - 0.3) / 0.5, 0, 1)
    dA = np.clip(0.03 + 0.14 * upf * (0.4 + 0.6 * mn), 0, 0.4) * (1 - 0.6 * polA)
    col = mx(col, L_(dust) * (0.85 + 0.3 * n2)[:, None], dA)
    C = C.copy()
    C[ii] = col
    H = P.H.copy()
    H[ii] = H[ii] + hgt + 0.0012 * mudA * (mn2 > 0.6) - 0.0002 * rustA * (rn2 < 0.4)
    P.H = H
    GLn = P.GL.copy()
    GLn[ii] = GLn[ii] + np.where(polA > 0.46, -0.02 + 0.15 * rn2, 0.16 * (1 - mudA) * (1 - 0.7 * dark) + 0.02)
    P.GL = GLn
    P.cls[ii] = np.where(polA > 0.46, STEEL, EARTH).astype(P.cls.dtype)
    return C


def earth_noise(P, ii):
    """EARTH sınıfının koşucudaki parlaklık gürültüsü: kanca rengi önceden buna böler."""
    import numpy as np
    return np.maximum(0.72 + 0.56 * P.fbm(P.x[ii] * 7, P.y[ii] * 7, P.z[ii] * 7, 3), 0.3)[:, None]


def wheel_star_paint(P, C, C0, near, wheels, soil=0x43382A, tone=0.50):
    """Yıldız yürüyüş tekeri, avara ve zincir dişlisinin kendi lekeleri (wheel_paint ve tyre_paint'ten sonra, EARTH sınıfında): yaprakların
    arasındaki oluklarda koyu kahve toz, yapraklarda açık yontuk lekeleri, jantta boyası gitmiş çelik halka ve pas, göbekte koyu yağ ve pas;
    dişlinin diş kenarları parlak, çanağı yağlı. tone: gövde boyasından ne kadar koyu (görsellerde tekerler aynı yeşil, koyusu).
    wheels [(xc, z, y, R, tür, faz)]."""
    import numpy as np
    L_, f = P.lin_hex, P.fbm
    m0 = P.cover & (P.pid == P.PID['base'])
    C = C.copy()
    GLn = P.GL.copy()
    for (xc, zc, yc, R, kind, ph) in wheels:
        sel = m0 & (np.abs(P.x - xc) < 0.215) & (np.abs(P.z - zc) < R * 1.03) & (np.abs(P.y - yc) < R * 1.03) & ~near(TRACK_C)
        sel &= (P.cls == EARTH) | (P.cls == STEEL) | (P.cls == PAINT)
        ii = np.nonzero(sel)
        if not len(ii[0]):
            continue
        z, y, x = P.z[ii] - zc, P.y[ii] - yc, P.x[ii]
        r = np.hypot(z, y)
        out_ = (x - xc) * np.sign(xc) > 0                    # dış yüz
        hi, n2 = P.hi[ii], P.n2[ii]
        n = f(P.x[ii] * 11 + 4.2, P.y[ii] * 11 + 1.9, P.z[ii] * 11 + 8.3, 3)
        ch = f(P.x[ii] * 27 + 1.2, P.y[ii] * 27 + 6.9, P.z[ii] * 27 + 3.3, 2)
        cl = f(P.x[ii] * 5.1 + 9.2, P.y[ii] * 5.1 + 2.9, P.z[ii] * 5.1 + 6.3, 2)
        cav = np.clip((0.90 - P.AO[ii]) / 0.4, 0, 1)
        en = earth_noise(P, ii)
        cl_earth = (P.cls[ii] == EARTH)
        col = C[ii] * np.where(cl_earth[:, None], en, 1.0)
        col = np.where((cl_earth & ~near(RUBBER_C)[ii])[:, None], col * np.array([1.11, 1.0, 0.84], np.float32) * tone, col)

        def mx(a_, b_, t):
            t = np.broadcast_to(np.clip(np.asarray(t, np.float32), 0, 1), (len(r),))[:, None]
            return a_ * (1 - t) + b_ * t

        newc = P.cls[ii].copy()
        gl = np.zeros(len(r), np.float32)
        if kind == 'w':
            rim = near(WHEELRIM)[ii] & (r > R - 0.072) & (r < R - 0.028)
            disc = ~rim & (r < R - 0.066) & cl_earth
            dA = 2 * math.pi / 12
            th = (np.arctan2(y, z) - ph) / dA
            gd = np.abs(th - np.round(th)) * dA * r
            groove = np.clip(1 - gd / 0.0165, 0, 1) * (r > 0.096) * (r < 0.240) * out_
            col = np.where(disc[:, None], mx(col, L_(soil) * (0.8 + 0.4 * hi)[:, None], (0.20 + 0.40 * n) * np.maximum(groove, 0.8 * cav * (r < 0.24))), col)
            col = np.where((disc & (r > 0.225))[:, None], mx(col, L_(soil) * (0.75 + 0.5 * hi)[:, None], 0.22 * np.clip((n - 0.38) / 0.25, 0, 1)), col)
            # yaprakların sırtında boyası incelmiş, açık lekeler
            pet = disc & out_ & (gd > 0.018) & (r > 0.105) & (r < 0.225)
            wl = pet * np.clip((ch - 0.56) / 0.08, 0, 1) * np.clip((cl - 0.52) / 0.10, 0, 1)
            col = mx(col, L_(0x77735E) * (0.8 + 0.35 * hi)[:, None], 0.24 * wl)
            # göbek: koyu kir, üst yanında pas yontukları
            hub = disc & out_ & (r < 0.100)
            col = np.where(hub[:, None], mx(col, L_(0x2C251C), 0.40 * cav + 0.15 * n), col)
            hc = hub & (r > 0.050) & (ch > 0.60)
            col = np.where(hc[:, None], mx(col, L_(0x4A3626) * (0.8 + 0.4 * hi)[:, None], 0.45), col)
            # çelik halka
            rs = np.clip((f(P.x[ii] * 19 + 2.0, P.y[ii] * 19 + 5.5, P.z[ii] * 19 + 7.1, 3) - 0.44) / 0.16, 0, 1)
            rc = mx(L_(0x635C50) * (0.75 + 0.4 * hi)[:, None], L_(0x4E4336) * (0.8 + 0.4 * hi)[:, None], rs)
            rc = mx(rc, L_(0x2F2A22), 0.5 * cav)
            col = np.where(rim[:, None], rc, col)
            newc = np.where(rim, np.where(rs < 0.35, STEEL, EARTH), newc)
            gl = np.where(rim & (rs < 0.35), -0.04, gl)
            # lastiğin kenarında paslı kahve toz
            ty = near(RUBBER_C)[ii] & (r > R - 0.036)
            col = np.where(ty[:, None], mx(col, L_(0x4A382A) * (0.75 + 0.5 * hi)[:, None], (0.06 + 0.42 * np.clip((ch - 0.50) / 0.12, 0, 1) * np.clip((n - 0.36) / 0.2, 0, 1)) * (0.4 + 0.6 * (r < R - 0.012))), col)
        elif kind == 'i':
            col = mx(col, L_(soil) * (0.8 + 0.4 * hi)[:, None], (0.06 + 0.34 * cav + 0.14 * np.clip((n - 0.5) / 0.2, 0, 1)) * (newc == EARTH))
            wl = (newc == EARTH) * np.clip((ch - 0.60) / 0.08, 0, 1) * np.clip((cl - 0.48) / 0.1, 0, 1)
            col = mx(col, L_(0x76745F) * (0.8 + 0.35 * hi)[:, None], 0.20 * wl)
        else:
            tooth = r > R * 0.80
            ew = tooth * np.clip((ch - 0.42) / 0.16, 0, 1) * np.clip((r / R - 0.80) / 0.16, 0, 1)
            col = mx(col, L_(0x85807A) * (0.8 + 0.3 * hi)[:, None], 0.60 * ew)
            deep = (r < 0.178) & out_ & (np.abs(x - xc) < 0.166)
            grease = deep * np.clip(0.55 * np.clip((0.165 - r) / 0.05, 0, 1) + 0.5 * cav + 0.5 * (n - 0.5), 0, 0.85)
            col = mx(col, L_(0x1C1913), grease)
            gl = gl + 0.16 * grease
            dirt = (~deep) * np.clip((n - 0.50) / 0.2, 0, 1) * 0.18
            col = mx(col, L_(soil) * (0.8 + 0.4 * hi)[:, None], dirt * (1 - ew))
        ne = (newc == EARTH)
        C[ii] = np.where(ne[:, None], col / en, col)
        P.cls[ii] = newc.astype(P.cls.dtype)
        GLn[ii] = GLn[ii] + gl
    P.GL = GLn.astype(np.float32)
    return C


def scratches(P, C, idx, segs, col, k=0.8, light=None):
    """Kısa çizikler ve yontuk çizgileri: idx texel dizinleri (np.nonzero), segs [(p, q, yarıçap)] dünya uzayında. Kalınlığı gürültüyle kırılır."""
    import numpy as np
    X_ = np.stack([P.x[idx], P.y[idx], P.z[idx]], -1).astype(np.float32)
    acc = np.zeros(len(X_), np.float32)
    nz = P.fbm(X_[:, 0] * 60 + 3, X_[:, 1] * 60 + 1, X_[:, 2] * 60 + 7, 2)
    for (p, q, r) in segs:
        p, q = np.array(p, np.float32), np.array(q, np.float32)
        lo, hi_ = np.minimum(p, q) - r * 2, np.maximum(p, q) + r * 2
        m = np.all((X_ > lo) & (X_ < hi_), axis=1)
        if not m.any():
            continue
        Y = X_[m]
        d = q - p
        t = np.clip(((Y - p) @ d) / max(float(d @ d), 1e-9), 0, 1)
        D_ = np.linalg.norm(Y - p - t[:, None] * d, axis=1)
        taper = 0.45 + 0.55 * np.sin(np.pi * np.clip(t, 0.02, 0.98))
        acc[m] = np.maximum(acc[m], (D_ < r * taper * (0.35 + 1.3 * nz[m])).astype(np.float32))
    C = C.copy()
    hi = P.hi[idx]
    a = (k * acc)[:, None]
    C[idx] = C[idx] * (1 - a) + P.lin_hex(col) * (0.8 + 0.4 * hi)[:, None] * a
    return C


def side_segs(seed, n, s, z0, z1, y0, y1, zs, ln=(0.012, 0.060), r=(0.0016, 0.0042), tilt=0.45):
    """Yan levhada rastgele kısa çizikler (çoğu yatay, hafif eğik)."""
    import random
    R_ = random.Random(seed)
    out = []
    for _ in range(n):
        z, y = R_.uniform(z0, z1), y0 + (y1 - y0) * R_.random() ** 1.4
        L = R_.uniform(*ln) * (0.5 + R_.random())
        a = R_.gauss(0.0, tilt)
        za, zb = z - L / 2 * math.cos(a), z + L / 2 * math.cos(a)
        ya, yb = y - L / 2 * math.sin(a), y + L / 2 * math.sin(a)
        ya, yb = min(max(ya, y0), y1), min(max(yb, y0), y1)
        p, q = side_pt(s, ya, za), side_pt(s, yb, zb)
        out.append(((p.x, p.y, p.z + zs), (q.x, q.y, q.z + zs), R_.uniform(*r)))
    return out


def hull_paint(P, C, C0, near, T, boya, zs=0.0, dust=0x5C5943, mud=0x453C2E, rust=0x4C392B, wear=1.0, RING=(0.0, 0.0, 0.66), gloss=0.14):
    """Gövdenin kendi lekeleri (koşucunun eskitmesinden önce): palet, tekerler, az çamur, kaynak dikişleri, koyu yontuk ve çizikler, yağmur akıntıları,
    yakıt lekeleri, kapı ve kapak kenarları. Düz, koyu, hafif parlak boya: yıpranma kenarlarda ve küçük çiziklerde (kullanıcının görselleri; üst yüzlerde
    toz ve solma lekesi yok). T: renk eşleri (twins), boya gövdenin rengi, zs gövdenin kayması. C'yi döndürür."""
    import numpy as np
    L_, f, mix = P.lin_hex, P.fbm, P.mix
    x, y, z, ny = P.x, P.y, P.z, P.ny
    zh = z - zs
    cov = P.cover
    base = cov & (P.pid == P.PID['base'])
    trk = cov & near(TRACK_C)
    clip = lambda v: np.clip(v, 0, 1)

    def put(m, col, k):
        nonlocal C
        C = mix(C, (L_(col) if isinstance(col, int) else col), (k * m).astype(np.float32))

    vary = (0.82 + 0.36 * P.hi)[..., None]
    C = track_paint_mt(P, C, near)
    Rt = TRACK_LINKS and 0.111 / (2 * math.sin(math.pi / TEETH)) + 0.053 or 0.32
    W_ = []
    for s in (-1, 1):
        W_ += [(s * TXC, zw + DZ[s] + zs, YW, RW, 'w', 0.11 * i + (0.1 if s > 0 else 0.0)) for i, zw in enumerate(ZW)]
        W_ += [(s * TXC, ZI + zs, YI, RI + 0.004, 'i', 0.0), (s * TXC, ZS + zs, YS, Rt, 's', 0.0)]
    C = wheel_paint(P, C, [w[:5] for w in W_], dust=0x5E5944, mud=0x3C3327, dried=0x544A39, kd=0.20, km=0.24)
    C = tyre_paint(P, C, near, [w[:4] for w in W_ if w[4] == 'w'], dust=0x5E5748, mud=0x3C3327, dried=0x524838, k=0.40, kd=0.10)
    C = wheel_star_paint(P, C, C0, near, W_)

    n3 = f(x * 2.1 + 5.5, y * 2.1, z * 2.1 + 1.2, 3)
    n9 = f(x * 9 + 2.4, y * 9 + 7.7, z * 9 + 1.1, 3)
    n21 = f(x * 21 + 6.1, y * 21 + 0.3, z * 21 + 3.4, 3)
    n45 = f(x * 45 + 1.1, y * 45 + 8.3, z * 45 + 5.4, 2)
    cav = clip((0.92 - P.AO) / 0.35)
    paint_ = base & (P.cls == PAINT) & ~trk
    up_ = paint_ & (ny > 0.75)
    # genel ton: çok hafif kahve oynama; kuytuda koyu kir, üst yüzlerin köşesinde ince toz
    put(paint_, L_(0x57543D) * vary, 0.16 * clip(0.3 + 1.2 * (n3 - 0.3)))
    put(paint_, L_(0x2C281D) * vary, 0.26 * cav * clip(0.5 + n9))
    put(up_, L_(dust) * vary, (0.04 + 0.20 * cav) * clip(0.5 + n3))
    # kaynak dikişleri: soluk, griye çalan; yer yer koyu
    wl = weld_mask(P, base)
    put(wl, L_(0x86806F) * vary, 0.54 + 0.26 * n21)
    put(wl, L_(rust) * vary, 0.30 * clip((n9 - 0.52) / 0.14))
    P.H = (P.H + 0.0016 * wl * (0.6 + 0.8 * n45)).astype(np.float32)

    hx = np.abs(x)
    # yan levha: altta ince toz, menfezlerden ve kulaklardan inen geniş koyu akıntılar, koyu çizikler
    sidep = base & (hx > HXV - 0.06) & (hx < HXB + 0.03) & (np.abs(P.nx) > 0.6) & (y < YV + 0.01) & (y > YSP - 0.02) & (zh > ZR - 0.02) & (zh < 3.95)
    C = mud_band(P, C, sidep, YSP - 0.02, 1.22, k=0.14, mud=mud, dried=0x5E5643)
    drip = f(x * 5.3 + 3.1, y * 0.35 + 0.9, zh * 5.3 + 2.2, 3)
    drip2 = f(x * 15 + 1.1, y * 0.8 + 3.9, zh * 15 + 0.2, 2)
    dk = clip((drip - 0.53) / 0.08) * clip((drip2 - 0.36) / 0.2) * clip((1.50 - y) / 0.10) * clip(0.35 + 0.65 * (y - YSP) / 0.40)
    sideall = paint_ & (np.abs(P.nx) > 0.6) & (y > YSP - 0.02) & (y < 1.66)
    put(sideall, L_(0x302D22) * vary, 0.30 * dk)
    lt = clip((0.44 - drip) / 0.06) * clip((drip2 - 0.45) / 0.15)
    put(sideall, L_(0x6C6A55) * vary, 0.10 * lt)
    for s in (-1, 1):
        idx = np.nonzero(sidep & (x * s > 0))
        if len(idx[0]):
            C = scratches(P, C, idx, side_segs(11 + s, 16, s, ZR + 0.05, 2.26, YSP + 0.02, 1.32, zs, ln=(0.02, 0.075), r=(0.0028, 0.0046)) +
                          side_segs(31 + s, 6, s, 2.40, 3.80, 1.10, 1.44, zs, ln=(0.02, 0.06), r=(0.0028, 0.0042)), 0x2B251C, 0.52)
            C = scratches(P, C, idx, side_segs(51 + s, 9, s, ZR + 0.05, 2.26, YSP + 0.06, 1.44, zs, ln=(0.015, 0.05), r=(0.0026, 0.0040)), 0x7B7966, 0.28)
        put(sidep & (x * s > 0) & (y < YSP + 0.010), L_(0x77725F) * vary, 0.40 * clip((n21 - 0.40) / 0.12))
    # alt gövde (paletin arkası): çok koyu yeşil-kahve, siyaha çalan lekeler
    lowside = base & (np.abs(hx - HXL) < 0.03) & (y < YSP + 0.01)
    put(lowside, L_(0x2E2E23) * vary, 0.62)
    put(lowside, L_(0x1B1811) * vary, 0.55 * clip((n9 - 0.50) / 0.05) * clip((n21 - 0.36) / 0.1))
    C = mud_band(P, C, lowside, YB, YSP - 0.15, k=0.34, mud=0x352D22, dried=0x4E4536)
    under = base & (ny < -0.5) & (hx > HXL - 0.02) & (y > YSP - 0.06) & (y < YSP + 0.02)
    put(under, L_(0x2C2A20) * vary, 0.55)
    # alt ön levha: aşağı indikçe sıklaşan ince koyu kahve yontuklar, en altta kuru çamur
    nz_, ny_ = (YN - YLB), (ZN - ZLB)
    dpl = (zh - ZLB) * nz_ - (y - YLB) * ny_
    dpl = np.abs(dpl) / math.hypot(nz_, ny_)
    nose = base & (dpl < 0.02) & (y < YN + 0.01) & (y > YLB - 0.02) & (zh > 3.9)
    gn = clip((YN - y) / (YN - YLB))
    put(nose, L_(0x565239) * vary, 0.30)
    put(nose, L_(0x3A2F23) * vary, 0.52 * clip(0.35 + 0.9 * gn) * clip((n21 - (0.725 - 0.080 * gn ** 1.3)) / 0.03) * clip((n9 - 0.34) / 0.10))
    put(nose, L_(0x2C231A) * vary, 0.70 * clip(0.40 + 0.9 * gn) * clip((n45 - (0.740 - 0.105 * gn)) / 0.03) * clip((n9 - 0.38) / 0.10))
    halo = clip(1 - np.hypot((hx - 0.79) / 0.18, (y - 0.80) / 0.15))       # pençelerin çevresinde kahve pas gölgesi
    put(nose, L_(0x47341F) * vary, 0.58 * halo * clip(0.35 + 0.9 * n9))
    C = mud_band(P, C, nose, YLB - 0.02, 0.80, k=0.72, mud=0x362D20, dried=0x453C2B)
    belly = base & (ny < -0.2) & (y < YLB + 0.02)
    C = mud_band(P, C, belly, YB - 0.1, 0.9, k=0.6, mud=0x3E3527, dried=0x544A39)
    # dalga kıran levha: iç yüzü gövdenin tonunda ve temiz (ince dikey akıntı); dış yüzünde üst köşede ve kenarlarda koyu kahve yontuk kümeleri
    vane = base & near(T['vane']) & (zh > 4.2)
    vin, vout = vane & (P.nz < 0.2), vane & (P.nz >= 0.2)
    C = np.where(vout[..., None], mix(C, 1.2 * L_(boya) * vary, 0.75), C)
    put(vin, L_(0x474B38) * vary, 0.35)
    put(vin, L_(0x3A3C2C) * vary, 0.24 * clip((drip2 - 0.50) / 0.1))
    big = f(x * 4.2 + 7.3, y * 4.2 + 1.8, z * 4.2, 2)
    corner = np.maximum(clip(1 - np.abs(hx - 0.58) / 0.20) * clip((y - 1.37) / 0.10), 0.8 * clip((hx - 0.66) / 0.08) * clip(1 - np.abs(y - 1.33) / 0.09))
    clus = clip((big - 0.63 + 0.26 * corner) / 0.08)
    put(vout, L_(0x3D3023) * vary, 0.50 * clip((n21 - 0.640 + 0.100 * corner) / 0.03) * clus)
    put(vout, L_(0x2E241B) * vary, 0.62 * clip((n45 - 0.690 + 0.090 * corner) / 0.03) * clip(clus + 0.12))
    vt = math.cos(VANE)
    put(vane & (y > YN - 0.095 + 0.528 * vt - 0.016), L_(0x78735F) * vary, 0.45 * clip((n9 - 0.34) / 0.12))
    # ön ve arka çamurluk saçları: ön etek açık (tozlu), pas benekli, kenarları parlak
    sh = base & near(T['sheet'])
    flap = sh & (zh > 4.0) & (y < 1.03)
    put(flap, L_(0xA39D88) * vary, 0.58)
    put(flap, L_(0x45372A) * vary, 0.62 * clip((n45 - 0.67) / 0.03) * clip((n9 - 0.42) / 0.1))
    put(flap & (y < 0.83), L_(0x4E4232) * vary, 0.36 * clip((n9 - 0.40) / 0.2))
    put(sh & ~flap, L_(0x6F6B57) * vary, 0.06 + 0.10 * n9)
    put(sh & ~flap, L_(rust) * vary, 0.40 * clip((n45 - 0.69) / 0.03) * clip((n9 - 0.42) / 0.1))
    rear_f = sh & (zh < ZR + 0.3)
    put(rear_f, L_(0x3E382A) * vary, 0.32)
    C = mud_band(P, C, rear_f, 0.74, 1.00, k=0.26, mud=0x3E3527, dried=0x5A513F)
    rubf = base & near(RUBBER_C) & (zh < ZR + 0.3) & (y < 0.9)
    C = mud_band(P, C, rubf, 0.60, 0.80, k=0.32, mud=0x352D22, dried=0x544A39)
    # arka kapılar: üstten inen koyu akıntılar, alt yarıda sıklaşan ince koyu yontuk, üst kenarda boyası gitmiş açık çizgi
    door = base & (near(T['door']) | ((zh < ZR + 0.01) & (P.nz < -0.8) & near(boya)))
    put(door, L_(0x2E2B20) * vary, 0.34 * clip((f(x * 11 + 2.2, y * 0.5 + 1.0, z * 3.0, 3) - 0.52) / 0.08))
    put(door, L_(0x33291B) * vary, 0.16)
    dlow = clip((1.45 - y) / 0.8)
    put(door, L_(0x2C241B) * vary, 0.66 * clip((n45 - (0.735 - 0.085 * dlow)) / 0.03) * clip((n9 - 0.40) / 0.1))
    dd = base & near(T['door'])
    ex = np.minimum(np.abs(hx - 0.012), np.abs(hx - 0.925))
    ey = np.minimum(np.abs(y - 0.785), np.abs(y - 1.612))
    de = np.minimum(ex, ey)
    put(dd & (de < 0.018), L_(0x43362A) * vary, 0.42 * clip((n9 - 0.40) / 0.2))
    put(dd & ((y > 1.594) | ((y > 1.50) & (ex < 0.014))), L_(0x9C9684) * vary, 0.70 * clip((n45 - 0.47) / 0.05) * clip((n9 - 0.36) / 0.08))
    hg = clip(1 - np.abs(hx - 0.895) / 0.035) * (clip((1.40 - y) / 0.02) * clip(1 - (1.40 - y) / 0.26) + clip((0.99 - y) / 0.02) * clip(1 - (0.99 - y) / 0.2))
    put(door, L_(rust) * vary, 0.34 * hg * clip((n21 - 0.38) / 0.15))
    rearp = base & (zh < ZR + 0.012) & (P.nz < -0.7) & (y < 1.05)
    C = mud_band(P, C, rearp, YRB, 1.0, k=0.34, mud=0x3A3225, dried=0x564C3A)
    # boyalı levhalarda seyrek koyu yontuk (bütün gövde)
    sp = clip((n45 - 0.735) / 0.02) * clip((n9 - 0.48) / 0.08)
    put(paint_ & ~nose & ~vane & ~flap & ~door, L_(0x3A2E22) * vary, 0.35 * sp)
    # çatı: sağ kapağın yanında küçük açık çizik kümesi, arka güvertede çok hafif kahve leke
    roof = base & (ny > 0.8) & (y > 1.60) & (y < 1.80)
    for (cx, cz, r0) in ((-0.235, 2.62, 0.15),):
        d_ = np.hypot(x - cx, zh - cz)
        put(roof & (d_ < r0), L_(0x9A9784) * vary, 0.50 * clip((n45 - 0.62) / 0.03) * clip((n9 - 0.42) / 0.06) * clip(1.3 - d_ / r0))
    dst = roof & (zh < -0.70)
    put(dst, L_(0x43382B) * vary, 0.30 * clip((f(x * 4.1 + 2.0, 0 * y, z * 4.1 + 6.0, 3) - 0.53) / 0.08) * clip((x + 0.3) / 0.5))
    # halkanın çevresinde yağlı koyu iz
    dR = np.abs(np.hypot(x - RING[0], z - RING[1]) - RING[2] - 0.03)
    ol = roof & (dR < 0.07)
    put(ol, L_(0x26221A), 0.34 * clip(1 - dR / 0.07) * clip(n9 * 1.6))
    # yakıt kapakları: pah boyunca aşağı akan koyu, hafif parlak leke
    for zc in (0.226, -0.270):
        dz_ = np.abs(zh - zc)
        m = base & (x > 1.07) & (x < 1.45) & (dz_ < 0.10) & (y > 1.05) & (y < 1.60)
        k = clip(1 - dz_ / (0.045 + 0.05 * n9)) * clip(0.25 + 0.75 * (y - 1.10) / 0.40) * clip((f(x * 1.0, y * 1.2, zh * 30, 2) - 0.30) / 0.2)
        put(m, L_(0x26231A), 0.38 * k)
        P.GL = (P.GL + 0.12 * k * m).astype(np.float32)
    # yan gözetleme camları: soluk koyu gri, yansıması kısık
    slit = base & near(0x6C7A84)
    put(slit, L_(0x54565A), 0.60)
    P.GL = (P.GL - 0.30 * slit).astype(np.float32)
    # ızgara kanatları: bir ton açık
    gr = base & near(T['grille'])
    put(gr, L_(0x74715C) * vary, 0.20 + 0.20 * clip((n21 - 0.52) / 0.1))
    # malzeme kutusu: dikey akıntı, kapağın kenarında açık yontuk
    bx = base & near(T['box'])
    put(bx & (np.abs(P.nx) > 0.5), L_(0x2F2C21) * vary, 0.26 * clip((drip2 - 0.50) / 0.08))
    put(bx & (ny > 0.7), L_(0x7E7A65) * vary, 0.10 * clip((n21 - 0.54) / 0.06))
    # elle ve ayakla aşınan yerler: kapaklar, kollar; korkuluk boruları gümüşe çalar
    hand = base & near(T['hand'])
    put(hand, L_(0x6C6A56) * vary, 0.10 * clip((n21 - 0.57) / 0.06) * clip((n9 - 0.42) / 0.1))
    bar = base & near(T['bar'])
    put(bar, L_(0x83857D) * vary, 0.26 + 0.44 * clip((n21 - 0.42) / 0.10))
    P.GL = (P.GL + 0.10 * bar).astype(np.float32)
    # kancalar: çıplak çelik, diplerinde boya kalıntısı
    hk = base & near(T_HOOK[0]) if isinstance(T_HOOK[0], int) else np.zeros(x.shape, bool)
    if hk.any():
        st = hk & ((y > 0.90) | (n9 > 0.50))
        C = np.where(st[..., None], L_(0x6C6A68) * vary, C)
        P.cls[st] = STEEL
    # çekme halatı: burulmuş açık çelik teller, aralarında koyu yağ (mat: metal sınıfı gölgede siyaha dönüyordu)
    cab = cov & (P.cls == STEEL) & (P.pat == P_WEAVE)
    if cab.any():
        st = np.sin(2 * math.pi * (z + np.where(x > 0, -1, 1) * y) / 0.030)
        ii = np.nonzero(cab)
        cc = mix(L_(0x3A372F) * np.ones_like(C), L_(0x7E796D) * vary, clip(0.55 + 0.60 * st))
        cc = mix(cc, L_(0x55443A) * vary, 0.22 * clip((n9 - 0.52) / 0.12))
        C = C.copy()
        C[ii] = cc[ii] / earth_noise(P, ii)
        P.cls[ii] = EARTH
        P.GL = (P.GL + 0.26 * cab).astype(np.float32)
        P.H = (P.H + 0.0012 * clip(0.5 + 0.75 * st) * cab).astype(np.float32)
    # kemer ve tutamakların altındaki kaymaz kum boya: ince kabarık doku
    grit = base & (((hx > 0.86) & (hx < 1.25) & (y > YV) & (y < 1.66) & (np.abs(zh) < 0.56)) | ((hx > 0.9) & (zh > 2.52) & (zh < 3.16) & (y > 1.40) & (np.abs(P.nx) > 0.6))) & (P.cls == PAINT)
    P.H = (P.H + 0.0010 * (n45 > 0.52) * grit).astype(np.float32)
    put(grit, L_(0x3A3729) * vary, 0.14 * (n45 < 0.46))
    # yağmur izi: koşucunun sık şeritleri yumuşar, yerine seyrek geniş akıntı; güneş solmasının çoğu geri alınır, boya hafif parlar
    flat = cov & base & ~gr & ~trk
    C = soften_streaks(P, C, wear, keep=0.30, mask=flat)
    C = rain_streaks(P, C, flat & (P.cls == PAINT), k=0.15, wash=0.04, dust=dust)
    pn = base & (P.cls == PAINT)
    C = (C * (1 + 0.22 * np.clip((ny - 0.45) / 0.4, 0, 1) * (pn & ~trk))[..., None]).astype(C.dtype)     # üst yüzler: güneşte yandan bir ton açık (görsellerde ölçüldü)
    C = unfade(P, C, pn, wear, keep=0.25)
    C = no_scratch(P, C, pn, gloss)
    P.GL = (P.GL + gloss * pn * (1 - 0.5 * cav) + 0.10 * (base & (P.cls == EARTH) & near(boya))).astype(np.float32)
    return C


def unfade(P, C, mask, wear, keep=0.3):
    """Koşucunun güneş solması (üst yüzlerde griye ve açığa kayma) bu boyada gövdeyi tozlu gösteriyordu: rengi önceden ters çözer, koşucudan sonra
    solmanın yalnız keep kadarı kalır. Kancanın sonunda çağrılır."""
    import numpy as np
    m1 = P.fbm(P.x * 1.7 + 11.3, P.y * 1.7 + 2.1, P.z * 1.7 + 7.7, 3)
    f = ((0.14 + 0.26 * m1) * np.clip((P.ny - 0.25) / 0.6, 0, 1) * wear * mask).astype(np.float32)
    fk = f * keep
    L = (C @ np.array([0.2126, 0.7152, 0.0722], np.float32))
    L1 = (L * (1 + 0.3 * fk) + 0.008 * (fk - f)) / (1 + 0.3 * f)
    C1 = (C * (1 - fk)[..., None] + ((1.3 * L + 0.008) * fk - (1.3 * L1 + 0.008) * f)[..., None]) / (1 - f)[..., None]
    return np.where(mask[..., None], np.maximum(C1, 0.0015), C).astype(C.dtype)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """_sovpalet.nut'ın basığı: yan yüzleri eksene 41° (öbüründe 58°), altı açık: UV'de tek ada kalır (bine yakın somun ve perçin dokunun
    doluluğunu düşürüyordu). Oyun uzaklığında biçim farkı görünmez."""
    h = min(h or s * 0.22, s * 0.24)
    r0, r1 = s / math.sqrt(3), 0.5 * s / math.sqrt(3)
    bm = bmesh.new()
    A, B = ([bm.verts.new((r_ * math.cos(math.pi * k / 3), r_ * math.sin(math.pi * k / 3), z_)) for k in range(6)] for (r_, z_) in ((r0, 0.0), (r1, h)))
    for k in range(6):
        k2 = (k + 1) % 6
        bm.faces.new((A[k], A[k2], B[k2], B[k]))
    bm.faces.new(B)
    with g.at(Tr(*c) @ frame(normal)):
        g.put(bm, col, cls, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin, basık (tek ada)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.5, r * 0.34), (0.0, r * 0.50)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def weld(g, pts, normal=None, r=0.0065, col=None, lvl=2):
    """Kaynak dikişi: levha birleşiminde 1,3 cm'lik boncuk. Ayrı boru yerine dokuya çizilir (ince uzun şeritler dokunun %1,5'ini yiyordu, oyunda bir
    texel enindeydi); çizgiler WELDS'te dünya uzayında toplanır."""
    M = g.Ms[-1]
    WELDS.append(([tuple(M @ Vector(p)) for p in pts], r))


def no_scratch(P, C, mask, gloss):
    """Koşucunun rastgele ince çıplak çizikleri (düz levhanın ortasında açık noktalar gibi duruyordu): o texeller boya sınıfından çıkar, rengi kalır."""
    import numpy as np
    up = np.clip((P.ny - 0.25) / 0.6, 0, 1)
    m = mask & (np.abs(P.fbm(P.x * 3 + 9, P.y * 30, P.z * 3, 2) - 0.5) < 0.0032) & (P.hi > 0.54) & (P.n2 > 0.49) & (up < 0.52)
    ii = np.nonzero(m)
    if len(ii[0]):
        C = C.copy()
        C[ii] = C[ii] / earth_noise(P, ii)
        P.cls[ii] = EARTH
        P.GL = (P.GL + gloss * m).astype(np.float32)
    return C


def weld_mask(P, base):
    """Kaynak çizgilerine uzaklıktan maske (0..1)."""
    import numpy as np
    out = np.zeros(P.x.shape, np.float32)
    ii = np.nonzero(base)
    X_ = np.stack([P.x[ii], P.y[ii], P.z[ii]], -1).astype(np.float32)
    acc = np.zeros(len(X_), np.float32)
    for (pts, r) in WELDS:
        for p, q in zip(pts, pts[1:]):
            p, q = np.array(p, np.float32), np.array(q, np.float32)
            e = r + 0.006
            m = np.all((X_ > np.minimum(p, q) - e) & (X_ < np.maximum(p, q) + e), axis=1)
            if not m.any():
                continue
            Y = X_[m]
            d = q - p
            t = np.clip(((Y - p) @ d) / max(float(d @ d), 1e-9), 0, 1)
            D_ = np.linalg.norm(Y - p - t[:, None] * d, axis=1)
            acc[m] = np.maximum(acc[m], np.clip((r + 0.005 - D_) / 0.008, 0, 1))
    out[ii] = acc
    return out


def yon(g, out):
    """Açık kabukların yüzlerini verilen yöne çevirir (out: sabit yön ya da merkez -> yön işlevi, kurulan biçimin yerel ekseninde): kitin normal
    hesabı açık biçimde dışı seçemeyip yüzü ters bırakabiliyordu (oyunda ters yüz çizilmez)."""
    class Yon:
        def __getattr__(self, name):
            return getattr(g, name)

        def put(self, bm, *a, **k):
            bm.normal_update()
            for f in bm.faces:
                if f.normal.dot(out(f.calc_center_median()) if callable(out) else Vector(out)) < 0:
                    f.normal_flip()
            g.put(bm, *a, **k)
    return Yon()


def uncover(P, g, lim=0.45, reach=0.35, thin=0.035):
    """Orta ve uzak modelde düşen ya da çökerek altındaki yüzeye gömülen ince parçaların altı: yakında görünmeyen o texeller pişirmede kapkara kalıyor,
    uzak modelde çatıda koyu dörtgen gibi açığa çıkıyordu. Üstünde daha yüksek düzeyli bir parça duran, ya da ince bir levhanın altında tamamen kapalı
    kalan koyu texelin ortam gölgesi açılır (yakın görünüş değişmez). P.AO ve P.AOS yerinde değişir."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    tot = 0
    for pn, pid in P.PID.items():
        pi = g.parts.index(pn)
        idx = [i for i, q in enumerate(g.fpart) if q == pi]
        lv = [g.flvl[i] for i in idx]
        if not idx:
            continue
        tree = BVHTree.FromPolygons([tuple(v) for v in g.V], [tuple(g.F[i]) for i in idx])
        ii = np.nonzero(P.cover & (P.pid == pid) & (P.AO < lim))
        pts = np.stack([a[ii] for a in (P.x, P.y, P.z, P.nx, P.ny, P.nz)], -1).astype(float).tolist()
        hit = np.zeros(len(pts), bool)
        for k, (px, py, pz, nx, ny, nz) in enumerate(pts):
            n = Vector((nx, ny, nz))
            q = Vector((px, py, pz)) + n * 0.0015
            _, _, over, d = tree.ray_cast(q, n, reach)
            if over is None:
                continue
            if d <= thin:                                   # ince levhanın altı: yana yatık dört ışın da kapalıysa dışarıdan görünmez
                u = n.orthogonal().normalized()
                v = n.cross(u)
                if all(tree.ray_cast(q, n * 0.5 + w * 0.866, 0.10)[2] is not None for w in (u, -u, v, -v)):
                    hit[k] = True
                    continue
            if lv[over]:
                own = tree.find_nearest(q, 0.02)[2]
                hit[k] = own is not None and lv[over] > lv[own]
        sel = (ii[0][hit], ii[1][hit])
        P.AO[sel] = np.maximum(P.AO[sel], 0.90)
        P.AOS[sel] = np.maximum(P.AOS[sel], 0.95)
        tot += int(hit.sum())
        print('ALTI ACILDI', pn, 'bakilan', len(pts), 'acilan', int(hit.sum()), flush=True)
    return tot