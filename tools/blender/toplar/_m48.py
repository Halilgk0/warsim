# M48A5 gövdesi ve yürüyüş takımı (2027-01-02, xm246 modelcisi). Kullanan: toplar/xm246.py.
#   - Gövde: tekne biçimli döküm (burun sırtı, kavisli alt burun, taret halkasının çevresinde yana şişen üst), yükselen motor
#     güvertesi, zırhlı arka kaput ve çift kanatlı panjurlu arka kapılar.
#   - Palet: 28 inç T142 (çift pimli; bakla başına iki sekizgen lastik pabuç, yanlarda uç bağlantıları, ortada kılavuz dişi).
#     Düzey 0 kuşak, düzey 1 pabuç, diş ve dış bağlantı, düzey 2 pim uçları ve iç yan.
#   - Altı çift yol tekeri, aynı biçimde gergi tekeri, 11 dişli arka dişli (dişler yandaki uç bağlantılarını kavrar), beş makara.
#   - Çamurluklar, üstlerindeki sandıklar, lambalar, çekme kancaları, çekme halatı, sağ arkadaki panjurlu kutu.
# Ölçüler: kullanıcının altı görselinden çözülen kameralarla ve M48 çizimleriyle (arac/cikti/xm246/plan.md).
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; yer y = 0; köken taretin dönüş ekseni.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
from mathutils import Vector, Matrix
import toplar_kit as K
import _bofors2x as Bx
from _bofors2x import *  # noqa: F401,F403
from _m113 import poly, strip, Drop, DropIf, plate2s, rounded, lathe_sec  # noqa: F401
from _abbot import sides, kes, staple, lug, shackle  # noqa: F401

# ---------------------------------------------------------------- ölçüler
TX, TW = 1.4605, 0.711
RWZ = (1.444, 0.673, -0.100, -0.875, -1.660, -2.556)
RWY, RWR = 0.425, 0.330
IY, IR = 0.977, 0.333
SZ, SY, TEETH, RP = -3.627, 0.972, 11, 0.3152
RRZ, RRY, RRR = (0.942, 0.167, -0.613, -1.398, -2.277), 1.136, 0.172
EIN, EOUT = 0.042, 0.053                     # pim çizgisinden teker yoluna ve pabuç yüzüne
NSH, PT = 80, 0.1776                     # gergi görseldeki yerinde (z ~2,24); pim aralığı kiriş boyu
CX = 0.3555                                  # uç bağlantısının dış yüzü (palet ortasından)
X1 = 1.660                                   # dış lastiğin dış yüzü
RO = 1.085                                   # taret halkası

TRACK_C = Bx.TRACK_C       # 0x3E3730
PADC = 0x2A2826            # aşınmış pabuç lastiği
PIN_C = 0x4B453E           # pim ucu, kama cıvatası
RUBBER_T = Bx.RUBBER_T
ROPE_C = 0x2C2925
DARK_C = 0x15170F          # panjurların arkası, açıklıkların içi
LOUVRE_C = 0x2E3626        # panjur çubukları
CHROME_C = 0x8A8C86        # far çanağı
LAMP = 0xB4B6AC            # far camı
RED_C = 0x5E1A16
CABLE_C = 0x24231F
PIPE_C = 0x2D2620             # ısıtıcı egzozu: isli kahve
FRAME_C = 0x564C41                          # paletin aşınmış çelik çerçevesi ve pim boruları
BELT_C = 0x26221D                           # baklaların arasında görünen karanlık
IN_ = 0x14160F
STL_C = 0x6A665A                            # aşınmış kilit çeliği
UZAK_C, UZAK_L = 0x414B35, 0x232320          # tekerin yakında gizli kaba diski ve iç lastiği (boya kancası rengi tanır)
LINKS = []                 # (yan, p0, p1): boya kancası baklaları bulur
IZ = [2.24]


class Seyrek:
    """Az görünen parçalar (tekerlerin arkası, salınım kolları, palet kuşağı): cam sınıfıyla kurulur, koşucu cama dokuda az yer verir
    (0,4). Boya kancası gerçek sınıfını renginden geri verir (xm246.paint)."""

    def __init__(self, g):
        self._g = g

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, col=None, cls=PAINT, pat=None, wc=None, lvl=None):
        if cls in (PAINT, RUBBER, STEEL):
            col, cls = (self._g.paint if col is None else col), GLASS
        self._g.put(bm, col, cls, pat, wc, lvl)


def tomb(g, c, normal, r0, r1, h, n=6, col=None, cls=PAINT, lvl=2, a0=0.0):
    """Alçak kesik piramit (tabansız, yanları ~45°): somun, cıvata başı, pim ucu. Dokuda tek ada."""
    bm = bmesh.new()
    A, B = ([bm.verts.new((r * math.cos(a0 + 2 * math.pi * k / n), r * math.sin(a0 + 2 * math.pi * k / n), t)) for k in range(n)] for r, t in ((r0, 0.0), (r1, h)))
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(B)
    with g.at(Tr(*c) @ K.frame(normal)):
        g.put(bm, col, cls, lvl=lvl)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2, n=6):
    """Altıgen somun ya da cıvata başı (s anahtar ağzı): yanları yatık, dokuda tek ada."""
    r = s / math.sqrt(3)
    tomb(g, c, normal, r * 1.10, r * 0.66, r * 0.46, n, col, cls, lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ K.frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, lvl=lvl)


def rod(g, pts, r, m, col=None, cls=PAINT, lvl=None, pat=None):
    """Düzlem içinde bükülen ince çubuk: baklava kesit, dokuda iki ada. m: büküm düzleminin normali."""
    K.sweep(g, pts, [(1.12 * r, 0), (0, 0.95 * r), (-1.12 * r, 0), (0, -0.95 * r)], col, cls, caps=False, lvl=lvl, pat=pat, up=tuple(m))


def taban(g, c, n, u, w, d, h, col=None, cls=PAINT, lvl=2, e=None):
    """Alçak dikdörtgen ayak (u boyunca w, ona dik d): yanları yatık, tabansız, tek ada."""
    e = h if e is None else e
    bm = bmesh.new()
    A, B = ([bm.verts.new((sx * (d / 2 - q), sy * (w / 2 - q), t)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, t in ((0.0, 0.0), (e, h)))
    for i in range(4):
        bm.faces.new((A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]))
    bm.faces.new(B)
    with g.at(K.basis(c, n, u)):
        g.put(bm, col, cls, lvl=lvl)


def staple(g, c, u, n, L, h, r=0.006, col=None, cls=PAINT, feet=True, lvl=None):
    """Tel tutamak (c yüzeyde ortası, u boyunca L, n yönünde h): U biçimli çubuk ve iki alçak ayak."""
    c, u, n = Vector(c), Vector(u).normalized(), Vector(n).normalized()
    a, b = c - u * L / 2, c + u * L / 2
    rod(g, rounded([a, a + n * h, b + n * h, b], min(h, L) * 0.35), r * 1.04, u.cross(n), col, cls, lvl)
    if feet:
        for p in (a, b):
            taban(g, tuple(p), n, u, 0.036, 0.026, 0.0055, col, cls, lvl=2)


def yfen(z):
    """Çamurluk üst yüzü."""
    return 1.434 + (2.575 - z) * 0.0014


# ================================================================ palet
def _nodes(zi):
    w = RWR + EIN
    return ([((SZ, SY), RP, 0.0)] + [((z, RWY), w, 0.0) for z in sorted(RWZ)] + [((zi, IY), IR + EIN, 0.006)]
            + [((z, RRY), RRR + EIN, 0.008) for z in RRZ[:-1]] + [((RRZ[-1], RRY), RRR + EIN, 0.010)])


def pins():
    arc = PT
    for _ in range(4):                         # yay boyu kirişten uzun: ortalama kiriş adıma eşit olana dek
        zi, nodes, pts = fit_loop(_nodes, NSH, arc, 2.24, 0.35)
        P = resample(pts, NSH, 0.35)
        m = sum((P[(i + 1) % NSH] - P[i]).length for i in range(NSH)) / NSH
        arc *= PT / m
    IZ[0] = zi
    return P


def frame2(xc, c, u):
    """Yerel x enine, y palet boyunca (u), z dışa; c ve u (z, y)."""
    nn = Vector((u.y, -u.x))
    M = Matrix.Identity(4)
    X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    return Tr(xc, c.y, c.x) @ M


def _oct(hx, hy, cx_, cy_):
    return [(-hx + cx_, -hy), (hx - cx_, -hy), (hx, -hy + cy_), (hx, hy - cy_), (hx - cx_, hy), (-hx + cx_, hy), (-hx, hy - cy_), (-hx, -hy + cy_)]


def _raised(g, xc, poly0, z0, poly1, z1, col, cls, lvl=None, top=True):
    """Taban çokgeninden üst çokgene yükselen kabartma (tabansız)."""
    bm = bmesh.new()
    A = [bm.verts.new((xc + x, y, z0)) for x, y in poly0]
    B = [bm.verts.new((xc + x, y, z1)) for x, y in poly1]
    n = len(A)
    fs = [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in range(n)]
    if top:
        fs.append(bm.faces.new(B))
    for f in fs:
        f.normal_update()
    c = sum((v.co for v in A), Vector()) / n - Vector((0, 0, 0.05 if z1 > z0 else -0.05))
    for f in fs:
        if f.normal.dot(f.calc_center_median() - c) < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def _shoe(g, yer, side=1):
    """Bir bakla: çelik levha, iki sekizgen çelik çerçeve ve içlerindeki lastik pabuçlar, uçlarda pim boruları."""
    if yer == 'alt':                            # yere basan baklalar: pabuç yüzü yerde; içe bakan levha ve pabucun dış yanağı görünür
        with g.lvl(1):
            quad(g, [(-0.300, -0.068, -0.0305), (0.300, -0.068, -0.0305), (0.300, 0.068, -0.0305), (-0.300, 0.068, -0.0305)], (0, 0, -1), TRACK_C, GLASS)
            quad(g, [(side * 0.277, -0.062, 0.020), (side * 0.277, 0.062, 0.020), (side * 0.277, 0.058, EOUT), (side * 0.277, -0.058, EOUT)], (side, 0, 0), PADC, GLASS)
        return
    with g.lvl(1):
        quad(g, [(-0.300, -0.068, 0.0295), (0.300, -0.068, 0.0295), (0.300, 0.068, 0.0295), (-0.300, 0.068, 0.0295)], (0, 0, 1), TRACK_C, GLASS)
    for xc in (-0.158, 0.158):
        with g.lvl(1):
            _raised(g, xc, _oct(0.102, 0.055, 0.057, 0.039), 0.036, _oct(0.091, 0.044, 0.052, 0.034), EOUT, PADC, RUBBER)
        # çerçeve: yatık yanlı halka
        bm = bmesh.new()
        R = [[bm.verts.new((xc + x, y, z)) for x, y in _oct(hx, hy, cx_, cy_)] for hx, hy, cx_, cy_, z in ((0.1235, 0.0735, 0.0645, 0.048, 0.0296), (0.1120, 0.0620, 0.0600, 0.044, 0.0425), (0.0990, 0.0520, 0.0560, 0.038, 0.0415))]
        for A, B in zip(R, R[1:]):
            for i in range(8):
                f = bm.faces.new((A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i]))
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
        g.put(bm, FRAME_C, TRACK_K, lvl=2)
    with g.lvl(2):                              # pim boruları: pabuçların arasındaki boşlukta, iki yatık yüz
        for sy in (-1, 1):
            y = sy * 0.0725
            strip(g, [(-0.292, y - 0.014, 0.0235), (-0.292, y, 0.0335), (-0.292, y + 0.014, 0.0235)], [(0.292, y - 0.014, 0.0235), (0.292, y, 0.0335), (0.292, y + 0.014, 0.0235)], (0, 0, 1), FRAME_C, TRACK_K)


CAP = [(0.0285 + 0.0375 * math.cos(a), 0.0375 * math.sin(a)) for a in (-math.pi / 2, -math.pi / 6, math.pi / 6, math.pi / 2)]
CAP = CAP + [(-y, -z) for y, z in CAP]


def _peanut():
    """Uç bağlantısının yan görünüşü: iki göz ve ortada hafif boğum (göz aralığı ve boy görsel 1 ile 6'dan)."""
    R = [(0.0420 + 0.0370 * math.cos(a), 0.0350 * math.sin(a)) for a in [math.radians(d) for d in (-80, -30, 30, 80)]]
    return [(0.0, -0.0275)] + R + [(0.0, 0.0275)] + [(-y, -z) for y, z in R]


def _conn(g, side, yer, outer):
    """Uç bağlantısı (bağlantı çerçevesinde): iki pimi saran kapsül; dış yüzünde altıgen somun ve delikli pim ucu, üstünde kama
    cıvatasının başlığı. Yalnız görünen yüzleri kurulur."""
    x0, x1 = 0.300, CX
    s = side if outer else -side
    P = _peanut()
    n = len(P)
    ks = {'alt': (8, 9, 0, 1), 'ust': (3, 4, 5, 6)}.get(yer, (2, 3, 4, 5, 6, 7))
    bm = bmesh.new()
    A = [bm.verts.new((s * x0, y, z)) for y, z in P]
    B = [bm.verts.new((s * x1, y, z)) for y, z in P]
    fs = [bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for i in ks] + [bm.faces.new(B)]
    c = Vector((s * x0 * 0.9, 0, 0))
    for f in fs:
        f.normal_update()
        d = f.calc_center_median() - c
        if f is not fs[-1]:
            d.x = 0
        if f.normal.dot(d) < 0:
            f.normal_flip()
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    g.put(bm, TRACK_C, TRACK_K, lvl=1 if outer else 2)
    if outer:
        tomb(g, (s * (x1 - 0.0004), 0.0420, 0), (s, 0, 0), 0.0275, 0.0185, 0.0090, 6, PIN_C, TRACK_K)
        tomb(g, (s * (x1 - 0.0004), -0.0420, 0), (s, 0, 0), 0.0265, 0.0170, 0.0090, 6, PIN_C, TRACK_K)
        quad(g, [(s * (x1 + 0.0100), -0.0420 + 0.0085 * math.cos(2 * math.pi * k / 6), 0.0085 * math.sin(2 * math.pi * k / 6)) for k in range(6)], (s, 0, 0), BELT_C, GLASS, lvl=2)
        if yer != 'alt':                        # kama cıvatasının başlığı: dışa bakan yüzde mantar kesitli kısa blok
            a, b = sorted((s * 0.316, s * 0.346))
            prism(DropIf(g, lambda n_, c_: n_.x * s < -0.9), [(z, y) for y, z in ((0.021, 0.026), (0.016, 0.038), (0.030, 0.044), (0.030, 0.053), (-0.030, 0.053), (-0.030, 0.044), (-0.016, 0.038), (-0.021, 0.026))], a, b, 'zy', PIN_C, TRACK_K, lvl=2)


def _horn(g, yer, yy=()):
    """Ortadaki ince uzun kılavuz dişleri (yy: bağlantıdan uzaklıkları) ve dış yüzdeki orta bağlantı."""
    with g.lvl(1):
        for y0 in yy:
            bm = bmesh.new()
            V_ = [bm.verts.new(p) for p in ((0.021, y0, -0.030), (0.0, y0 + 0.016, -0.030), (-0.021, y0, -0.030), (0.0, y0 - 0.016, -0.030), (0.0065, y0, -0.114), (-0.0065, y0, -0.114))]
            for q in ((0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)):
                f = bm.faces.new([V_[i] for i in q])
                f.normal_update()
                if f.normal.y * (1 if 1 in q else -1) < 0:
                    f.normal_flip()
            g.put(bm, TRACK_C, TRACK_K)
        if yer == '':
            _raised(g, 0.0, _oct(0.031, 0.073, 0.008, 0.012), 0.0296, _oct(0.017, 0.059, 0.006, 0.010), 0.046, FRAME_C, TRACK_K)


def track(g, side, P):
    """Palet: P adım noktaları (z, y), saat yönünün tersi."""
    xc = side * TX
    n = len(P)
    fr = []
    for i in range(n):
        u = (P[(i + 1) % n] - P[i]).normalized()
        fr.append(u)
    rb, rc = [], []
    for i in range(n):
        a, b, u = P[i], P[(i + 1) % n], fr[i]
        nn = Vector((u.y, -u.x))
        m = (a + b) / 2
        for t in (-0.0556, 0.0556):
            q = m + u * t
            rb.append([(xc + x, q.y + z * nn.y, q.x + z * nn.x) for x, z in ((-0.298, 0.021), (0.298, 0.021), (0.298, -0.022), (-0.298, -0.022))])
            rc.append([(xc + side * x, q.y + z * nn.y, q.x + z * nn.x) for x, z in ((0.300, 0.014), (0.338, 0.014), (0.338, -0.014), (0.300, -0.014))])
    # kuşak (8 yaya bölünür; kenarları düz) ve uç bağlantılarının arasında görünen ince şerit: karanlık, dokuda az yer tutar
    for rings, ks, dz in ((rb, (0, 1, 2, 3), None), (rc, (0, 1, 2), 1)):
        N = len(rings)
        for q in range(8):
            i0, i1 = round(q * N / 8), round((q + 1) * N / 8)
            bm = bmesh.new()
            R = [[bm.verts.new(p) for p in rings[i % N]] for i in range(i0, i1 + 1)]
            for A, B in zip(R, R[1:]):
                for k in ks:
                    k2 = (k + 1) % 4
                    f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
                    f.normal_update()
                    c = sum((v.co for v in A + B), Vector()) / 8
                    if f.normal.dot(f.calc_center_median() - c) < 0:
                        f.normal_flip()
            g.put(bm, BELT_C, GLASS, lvl=dz)
    for i in range(n):
        a, b, u = P[i], P[(i + 1) % n], fr[i]
        LINKS.append((side, a, b))
        yer = 'alt' if u.x > 0.985 and max(a.y, b.y) < 0.10 else 'ust' if u.x < -0.96 and min(a.y, b.y) > 1.27 and max(a.x, b.x) < 2.45 and min(a.x, b.x) > -3.55 else ''
        ua = (b - P[i - 1]).normalized()
        if yer != 'ust':
            with g.at(frame2(xc, (a + b) / 2, u)):
                _shoe(g, yer, side)
        yy = []
        for y0 in (-PT / 4, PT / 4):            # tekerin, makaranın arkasında ya da paletin sardığı yerde kalan diş görünmez
            q = a + ua * y0
            gizli = (yer == 'alt' and min(abs(q.x - w) for w in RWZ) < 0.14) or (yer == 'ust' and min(abs(q.x - w) for w in RRZ) < 0.11)
            if not gizli and (q - Vector((IZ[0], IY))).length > IR + 0.075 and (q - Vector((SZ, SY))).length > RP + 0.05:
                yy.append(y0)
        with g.at(frame2(xc, a, ua)):
            _conn(g, side, yer, True)
            if yer == '':
                _conn(g, side, yer, False)
            _horn(g, yer, yy)


# ================================================================ yürüyüş takımı
def _tyre(g, c, s, R, x0, x1, rj, n=28, lvl=None):
    w = 0.014
    prof = [(rj, x0), (R - 0.011, x0), (R, x0 + w), (R, x1 - w), (R - 0.011, x1), (rj, x1)]
    kw = dict(n=n, closed=True, ns=7)
    if lvl is None:
        lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, drop=(0, 1, 5), split=(4,), **kw)
        lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, lvl=2, drop=(2, 3, 4, 5), split=(0,), **kw)
    else:
        lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, lvl=lvl, drop=(0, 1, 5), split=(4,), **kw)
        lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, lvl=2, drop=(2, 3, 4, 5), split=(0,), **kw)


def wheel(g, s, z, y, R, a0=0.0, ic=False):
    """M48 yol tekeri (gergi tekeri aynı): çift dolu lastik, derin çanak disk, on bijon, altı kulaklı bombeli göbek kapağı.
    ic: gövdeye bakan yanak da görünür (gergi tekeri)."""
    c = (0.0, y, z)
    rj, w = R - 0.062, 0.014
    sg = Seyrek(g)

    def lastik(q, x0, x1, drop, split, lvl):
        prof = [(rj, x0), (R - 0.011, x0), (R, x0 + w), (R, x1 - w), (R - 0.011, x1), (rj, x1)]
        lathe2(q, c, (s, 0, 0), prof, RUBBER_T, RUBBER, n=28, closed=True, drop=drop, split=split, ns=4, lvl=lvl)
    lastik(g, X1 - 0.152, X1, (0, 1, 5), (4,), None)
    lastik(sg, X1 - 0.152, X1, (2, 3, 4, 5), (0,), 2)
    lastik(sg, X1 - 0.400, X1 - 0.248, (0, 1, 5), (4,), 1)
    if ic:
        lastik(sg, X1 - 0.400, X1 - 0.248, (2, 3, 4, 5), (0,), 2)
    # jant dudağı ve çanak: tek yatık yüzey
    lathe2(g, c, (s, 0, 0), [(rj + 0.002, X1 - 0.0005), (rj - 0.004, X1 + 0.004), (rj - 0.023, X1 + 0.004), (0.236, X1 - 0.004), (0.184, X1 - 0.055), (0.158, X1 - 0.068)], None, PAINT, n=28, ns=1, lvl=1)
    # uzak görünüşte çanağın ve göbeğin yerini tutan kaba disk (yakında onların 1 cm arkasında gizli)
    lathe2(sg, c, (s, 0, 0), [(rj + 0.015, X1 - 0.012), (0.190, X1 - 0.070), (0.0, X1 - 0.086)], UZAK_C, PAINT, n=12, ns=1)
    # iç lastiğin yerini tutan kaba silindir (yakında lastiğin içinde gizli): uzakta tekerlerin üstünden yer görünmesin
    lathe2(sg, c, (s, 0, 0), [(0.0, X1 - 0.262), (R - 0.016, X1 - 0.262), (R - 0.016, X1 - 0.386)], UZAK_L, RUBBER, n=10, ns=1)
    # göbek levhası ve kapak
    lathe(g, c, (s, 0, 0), [(0.163, X1 - 0.070), (0.158, X1 - 0.060), (0.088, X1 - 0.056), (0.071, X1 - 0.036), (0.058, X1 - 0.014), (0.047, X1 + 0.014), (0.028, X1 + 0.031), (0.0, X1 + 0.035)],
          None, PAINT, n=16, lvl=1)
    K.cyl(sg, (s * (X1 - 0.20), y, z), rj - 0.022, 0.102, 'x', None, PAINT, n=16, lvl=1, caps=False)
    for k in range(10):
        a = a0 + 2 * math.pi * k / 10
        tomb(g, (s * (X1 - 0.0585), y + 0.124 * math.sin(a), z + 0.124 * math.cos(a)), (s, 0, 0), 0.0265, 0.0165, 0.0110, 6)
    for k in range(6):                         # göbek kapağının kulakları
        a = a0 + 0.3 + 2 * math.pi * k / 6
        tomb(g, (s * (X1 - 0.024), y + 0.0635 * math.sin(a), z + 0.0635 * math.cos(a)), (s * 0.80, 0.60 * math.sin(a), 0.60 * math.cos(a)), 0.0205, 0.0100, 0.0115, 6)


def sprocket(g, s, ph):
    """Arka dişli: palet kenarlarındaki uç bağlantılarını kavrayan iki dişli çember (derin yuvarlak diş dipleri), aralarında
    geniş tambur; dışı derin çanak."""
    c = (0.0, SY, SZ)
    phi = 2 * math.pi / TEETH
    sg = Seyrek(g)

    def cember(T):
        out = []
        for k in range(TEETH):
            ac = ph + phi * (k + 0.5)
            out += [(SZ + rr * math.cos(ac + da * phi), SY + rr * math.sin(ac + da * phi)) for rr, da in T]
        return out
    D = ((0.263, -0.50), (0.267, -0.41), (0.281, -0.325), (0.300, -0.265), (0.322, -0.245), (0.338, -0.205), (0.345, -0.10),
         (0.345, 0.10), (0.338, 0.205), (0.322, 0.245), (0.300, 0.265), (0.281, 0.325), (0.267, 0.41))
    a, b = sorted((s * (TX + 0.292), s * (TX + 0.340)))
    plate(g, cember(D), [circle(SZ, SY, 0.214, 24)[::-1]], a, b, 'zy')
    a, b = sorted((s * (TX - 0.340), s * (TX - 0.292)))
    plate(sg, cember(((0.265, -0.42), (0.300, -0.265), (0.344, -0.15), (0.344, 0.15), (0.300, 0.265), (0.265, 0.42))), [circle(SZ, SY, 0.235, 16)[::-1]], a, b, 'zy', lvl=1)
    xo = TX + 0.340
    # çanak: dış çemberin iç kenarından göbeğe
    lathe2(g, c, (s, 0, 0), [(0.214, xo), (0.207, xo - 0.008), (0.186, xo - 0.200), (0.172, xo - 0.225), (0.0, xo - 0.225)], None, PAINT, n=24, drop=(0,), split=(), ns=6)
    lathe2(g, c, (s, 0, 0), [(0.224, xo + 0.0004), (0.218, xo + 0.006), (0.212, xo + 0.005), (0.207, xo - 0.002)], None, PAINT, n=24, lvl=1, ns=1)
    # göbek gövdesi: geniş tambur, iki flanş, iç tambur
    lathe2(sg, c, (s, 0, 0), [(0.256, xo - 0.048), (0.256, xo - 0.215), (0.270, xo - 0.219), (0.270, xo - 0.244), (0.236, xo - 0.250), (0.236, xo - 0.560), (0.262, xo - 0.566), (0.262, xo - 0.636)],
           None, PAINT, n=24, lvl=1, ns=6, split=(4,))
    with g.lvl(2):
        for k in range(10):
            a = ph + 2 * math.pi * k / 10
            tomb(g, (s * (xo - 0.225), SY + 0.118 * math.sin(a), SZ + 0.118 * math.cos(a)), (s, 0, 0), 0.0215, 0.0120, 0.0105, 6)
        lathe(g, (0.0, SY, SZ), (s, 0, 0), [(0.064, xo - 0.225), (0.050, xo - 0.211), (0.034, xo - 0.204), (0.0, xo - 0.202)], None, PAINT, n=12)
        # çanağın duvarındaki kare tapa
        a = math.radians(222)
        M = basis((s * (xo - 0.190), SY + 0.166 * math.sin(a), SZ + 0.166 * math.cos(a)), (0, -math.sin(a), -math.cos(a)), (1, 0, 0))
        box(g, (0, 0, 0.012), (0.046, 0.046, 0.040), 0x3A3D30, STEEL, M=M)
    # nihai dişli kutusu (gövdede, çemberin arkasında)
    with g.at(Sc(s, 1, 1)):
        prism(Drop(sg, tuple(g.wdir((-1, 0, 0)))), [(SZ + 0.27 * math.cos(a) + (0.14 if math.cos(a) > 0.2 else 0), SY - 0.01 + 0.26 * math.sin(a)) for a in [math.pi * k / 9 for k in range(18)]],
              0.88, 1.112, 'zy', bev=0.014)
        for k in range(14):
            a = 2 * math.pi * k / 14
            nut(g, (1.112, SY - 0.01 + 0.232 * math.sin(a), SZ + 0.242 * math.cos(a) + (0.12 if math.cos(a) > 0.2 else 0)), (1, 0, 0), 0.022)


def roller(g, s, z):
    """Dönüş makarası: çift lastik, on iki cıvatalı disk, altı kulaklı bombeli kapak."""
    y, c = RRY, (0.0, RRY, z)
    xo = 1.600
    sg = Seyrek(g)
    with g.lvl(1):
        prof = [(0.140, xo - 0.085), (RRR - 0.008, xo - 0.085), (RRR, xo - 0.077), (RRR, xo - 0.010), (RRR - 0.008, xo), (0.140, xo)]
        lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, n=24, closed=True, drop=(0, 1, 5), split=(4,), ns=1)
        lathe2(sg, c, (s, 0, 0), [(r, t - 0.19) for r, t in prof], RUBBER_T, RUBBER, n=24, closed=True, drop=(0, 1, 5), split=(4,), ns=1)
        lathe2(g, c, (s, 0, 0), [(0.1420, xo - 0.0005), (0.1365, xo + 0.004), (0.1300, xo + 0.004), (0.1160, xo - 0.008), (0.058, xo - 0.011)], None, PAINT, n=24, ns=1)
        # altı yuvarlak kulaklı kapak tabanı: yatık kenarlı
        st = [[(z + (r - e) * math.cos(a), y + (r - e) * math.sin(a)) for a, r in ((math.pi * k / 12, (0.084, 0.074, 0.062, 0.074)[k % 4]) for k in range(24))] for e in (0.0, 0.014)]
        bm = bmesh.new()
        A, B = [bm.verts.new((s * (xo - 0.0105), v, u)) for u, v in st[0]], [bm.verts.new((s * (xo + 0.003), v, u)) for u, v in st[1]]
        for i in range(24):
            bm.faces.new((A[i], A[(i + 1) % 24], B[(i + 1) % 24], B[i]))
        bm.faces.new(B)
        for f in bm.faces:
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
        g.put(bm)
        lathe(g, c, (s, 0, 0), [(0.0580, xo + 0.0025), (0.0470, xo + 0.0135), (0.0350, xo + 0.0225), (0.0200, xo + 0.0290), (0.0, xo + 0.0320)], None, PAINT, n=14)
        K.cyl(sg, (s * 1.27, y, z), 0.060, 0.50, 'x', None, PAINT, n=12, caps=False)
        # gövdedeki ayak
        prism(sg, [(z - 0.075, y + 0.10), (z + 0.075, y + 0.10), (z + 0.10, y - 0.16), (z + 0.05, y - 0.22), (z - 0.05, y - 0.22), (z - 0.10, y - 0.16)],
              *sorted((s * 1.00, s * 1.075)), 'zy')
    for k in range(12):
        a = math.pi * (k + 0.5) / 6
        nut(g, (s * (xo - 0.0085), y + 0.102 * math.sin(a), z + 0.102 * math.cos(a)), (s, 0, 0), 0.019)
    for k in range(6):
        a = math.pi * k / 3
        nut(g, (s * (xo + 0.0028), y + 0.066 * math.sin(a), z + 0.066 * math.cos(a)), (s, 0, 0), 0.0155)


def arms(g):
    """Salınım kolları, yatakları, tamponlar, amortisörler, gergi kolu (sol yan; g aynalanmış olabilir). Tekerlerin arkasında:
    dokuda az yer tutar."""
    g = Seyrek(g)
    for i, zw in enumerate(RWZ):
        zp, yp = zw + 0.455, 0.575
        with g.lvl(1):
            # yatak: gövdede flanşlı kısa silindir
            lathe(g, (0, yp, zp), (1, 0, 0), [(0.150, 1.00), (0.150, 1.035), (0.118, 1.050), (0.112, 1.120), (0.090, 1.128), (0.0, 1.128)], None, PAINT, n=14)
            # kol
            d = Vector((zw - zp, RWY - yp)).normalized()
            q = Vector((-d.y, d.x))
            a, b = Vector((zp, yp)), Vector((zw, RWY))
            prism(g, [tuple(a + q * 0.085), tuple(a - q * 0.085), tuple(b - q * 0.070), tuple(b - q * 0.03 + d * 0.06), tuple(b + q * 0.03 + d * 0.06), tuple(b + q * 0.070)],
                  1.125, 1.225, 'zy', bev=0.012)
            K.cyl(g, (1.25, RWY, zw), 0.062, 0.10, 'x', None, PAINT, n=12, caps=False)
        # tampon: tekerin üstünde gövdeye kaynaklı braket ve lastik takoz
        with g.lvl(1):
            zb = zw - 0.080
            prism(Drop(g, tuple(g.wdir((-1, 0, 0)))), [(zb - 0.105, 0.755), (zb + 0.105, 0.755), (zb + 0.072, 0.875), (zb - 0.072, 0.875)], 1.00, 1.085, 'zy', bev=0.008)
            boxr(g, 1.00, 1.150, 0.745, 0.830, zb - 0.055, zb + 0.055, bev=0.008)
            lathe(g, (1.095, 0.745, zb), (0, -1, 0), [(0.044, 0.0), (0.040, 0.026), (0.022, 0.040), (0.0, 0.042)], RUBBER_T, RUBBER, n=8)
        nut(g, (1.085, 0.852, zb), (1, 0, 0), 0.030)
    for A_, B_ in (((1.774, 1.117), (1.619, 0.721)), ((1.252, 1.026), (0.907, 0.650)), ((-2.115, 1.029), (-2.371, 0.635))):
        a, b = Vector((1.215, A_[1], A_[0])), Vector((1.215, B_[1], B_[0]))
        u = (b - a).normalized()
        L = (b - a).length
        with g.lvl(1):
            K.cylp(g, a + u * 0.02, a + u * (L * 0.58), 0.046, None, PAINT, n=10)
            K.cylp(g, a + u * (L * 0.56), b - u * 0.02, 0.036, None, PAINT, n=10, caps=False)
            for P_ in (a, b):
                K.cyl(g, tuple(P_), 0.040, 0.060, 'x', None, PAINT, n=10)
            # üst kulak: gövdeden çıkan çatal
            prism(g, [(A_[0] - 0.075, A_[1] - 0.05), (A_[0] + 0.075, A_[1] - 0.05), (A_[0] + 0.055, A_[1] + 0.055), (A_[0] - 0.055, A_[1] + 0.055)], 1.00, 1.19, 'zy', bev=0.008)
        nut(g, (1.246, A_[1], A_[0]), (1, 0, 0), 0.036)
        nut(g, (1.246, B_[1], B_[0]), (1, 0, 0), 0.036)
    # gergi tekerinin kolu ve ayar bağlantısı
    zi = IZ[0]
    with g.lvl(1):
        lathe(g, (0, 0.62, 1.93), (1, 0, 0), [(0.150, 1.00), (0.150, 1.05), (0.115, 1.065), (0.110, 1.14), (0.0, 1.145)], None, PAINT, n=14)
        prism(g, [(1.90, 0.53), (2.00, 0.52), (zi + 0.06, IY - 0.05), (zi + 0.02, IY + 0.08), (zi - 0.07, IY + 0.05), (1.86, 0.68)], 1.13, 1.235, 'zy', bev=0.012)
        K.cyl(g, (1.25, IY, zi), 0.062, 0.12, 'x', None, PAINT, n=12, caps=False)
        K.cylp(g, (1.205, 0.500, 1.700), (1.205, 0.545, 1.985), 0.040, None, PAINT, n=10)
        K.cylp(g, (1.205, 0.540, 1.95), (1.205, 0.60, 2.14), 0.028, STEEL_C, STEEL, n=10)
        for p in ((1.205, 0.500, 1.700), (1.205, 0.60, 2.14)):
            K.cyl(g, p, 0.046, 0.07, 'x', None, PAINT, n=10)


def running_gear(g):
    LINKS.clear()
    P = pins()
    ph = sprocket_phase(P, (SZ, SY), RP)
    for s in (1, -1):
        track(g, s, P)
        for i, z in enumerate(RWZ):
            wheel(g, s, z, RWY, RWR, 0.2 + i * 0.47 + (0.3 if s < 0 else 0))
        wheel(g, s, IZ[0], IY, IR, 0.5, True)
        sprocket(g, s, ph)
        for z in RRZ:
            roller(g, s, z)
    for s in sides(g):
        arms(g)
    print('M48 gergi z', round(IZ[0], 4), 'adım', round((P[1] - P[0]).length, 4), 'pim y', round(min(p.y for p in P), 3), round(max(p.y for p in P), 3),
          'z', round(min(p.x for p in P), 3), round(max(p.x for p in P), 3))


# ================================================================ gövde
def _xz(tab):
    return [tuple(p) for p in tab]


XF = (0.0, 0.16, 0.35, 0.50, 0.70, 0.84, 0.97, 1.03)
RID = (2.757, 2.742, 2.685, 2.632, 2.545, 2.498, 2.452, 2.36)
SIDE_Z = (1.35, 0.95, 0.45, -0.45, -0.95, -1.40, -2.45, -3.05)


def _bow(y):
    """Sırtın altındaki kesit: (x, z) konturu (ön orta → arka)."""
    t = max(0.0, min(1.0, (1.06 - y) / 0.63))
    zc = 1.95 + 0.807 * math.sqrt(max(0.0, 1 - t * t))
    w = Bx.lerp(1.03, 0.52, max(0.0, (t - 0.55) / 0.45) ** 2.2) if t > 0.55 else 1.03 - 0.03 * (t / 0.55) ** 2
    k = 1.0 + 0.9 * t
    fr = [(x * w / 1.03, zc - (2.757 - z) * k) for x, z in zip(XF, RID)]
    return fr, w


REAR = {0.42: -3.05, 0.445: -3.18, 0.49: -3.36, 0.56: -3.52, 0.66: -3.78, 0.80: -3.93, 0.94: -3.95, 1.06: -3.95}


def _gtab(T, z):
    """Azalan z'li tablodan doğrusal ara değer."""
    for (z0, a), (z1, b) in zip(T, T[1:]):
        if z >= z1:
            return a if z >= z0 else a + (b - a) * (z0 - z) / (z0 - z1)
    return T[-1][1]


def yburun(x, z):
    """Burun üstünün (glasi ve ön güverte) yüzeyi: orta çizgi yüksekliği eksi yanlara doğru düşüş (görsel 2, 5 ve 6'dan)."""
    yc = _gtab([(2.757, 1.068), (2.0, 1.473), (1.87, 1.508), (1.75, 1.530), (1.6, 1.546), (1.35, 1.555), (1.05, 1.5565), (0.8, 1.557)], z)
    k = _gtab([(2.6, 0.184), (2.24, 0.27), (2.04, 0.31), (1.85, 0.25), (1.6, 0.14), (1.3, 0.10), (1.05, 0.04), (0.8, 0.0)], z)
    return yc - k * abs(x) ** 1.5


def _zburun(x, y):
    """Yüzeyin y yüksekliğine indiği z (ikiye bölerek)."""
    a, b = 0.8, 2.74
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if yburun(x, m) > y else (a, m)
    return (a + b) / 2


# glasi konturları: (yükseklik, [(x, z)]); ilki burun sırtı (ölçüldü), ötekiler yüzeyden
GLT = [(1.072, [(0, 2.742), (.16, 2.727), (.35, 2.668), (.50, 2.612), (.70, 2.523), (.84, 2.472), (.97, 2.42), (1.03, 2.32)])]
GLT += [(y, [(x, _zburun(x, y)) for x in X]) for y, X in (
    (1.290, (0, .16, .35, .50, .70, .84, .97, 1.03)), (1.420, (0, .16, .35, .50, .70, .84, .97, 1.04)), (1.465, (0, .16, .35, .50, .70, .84, .97, 1.04)),
    (1.500, (0, .16, .35, .50, .70, .84, .97, 1.04)), (1.535, (0, .15, .33, .47, .65, .78, .90, .98)), (1.553, (0, .14, .30, .43, .58, .70, .81, .89)))]


def hull(g):
    """Tekne biçimli döküm gövde: iki yan tek yüzeyde (burun sırtı yumuşak), arkada motor bölümü daralır."""
    SZ2 = (1.35, 0.95, 0.45, -0.45, -0.95, -1.40, -2.20)
    END = {0.42: (-2.35, -3.00, 0.45), 0.445: (-2.45, -3.08, 0.50), 0.49: (-2.62, -3.22, 0.60), 0.56: (-2.80, -3.42, 0.74), 0.66: (-2.955, -3.75, 0.86),
           0.80: (-3.045, -3.93, 0.90), 0.94: (-3.075, -3.95, 0.90), 1.06: (-3.08, -3.95, 0.90)}
    rows, ys = [], []
    for y, (zf, zr, wn) in END.items():
        fr, w = _bow(y)
        ze = fr[-1][1]
        sd = [(w, min(z, ze - 0.02)) for z in SZ2] + [(w, zf), (min(w, wn), zf - 0.05), (min(w, wn), zr)]
        rows.append([(x, y, z) for x, z in fr + sd])
        ys.append(y)
    # glasi ve üst yan: öndeki kontur GLT'den; yanda öndeki düzeyden arkadaki düzeye (taretin altında) yükselir
    WD = [(1.03,) * 8 + (0.90, 0.90), (1.03,) * 10,
          (1.06, 1.11, 1.26, 1.26, 1.17, 1.06, 1.03, 1.03, 1.03, 1.03), (1.065, 1.115, 1.285, 1.285, 1.185, 1.07, 1.03, 1.03, 1.03, 1.03), (1.065, 1.12, 1.31, 1.31, 1.20, 1.08, 1.03, 1.03, 1.03, 1.03),
          (1.01, 1.07, 1.25, 1.25, 1.145, 1.02, 0.98, 0.98, 0.98, 0.98), (0.92, 0.98, 1.13, 1.13, 1.04, 0.92, 0.88, 0.88, 0.88, 0.88)]
    for (y, fr), yr, wd in zip(GLT, (1.072, 1.300, 1.430, 1.480, 1.531, 1.580, 1.604), WD):
        ze = fr[-1][1]
        sd = [(w, min(z, ze - 0.03 - 0.02 * j)) for j, (w, z) in enumerate(zip(wd, SZ2 + (-3.08, -3.13, -3.95)))]
        rows.append([(x, y, z) for x, z in fr] + [(x, y + (yr - y) * max(0.0, min(1.0, (1.0 - z) / 1.9)), z) for x, z in sd])
        ys.append(y)

    def outw(c):
        return Vector((c.x, (c.y - 1.0) * 0.9, (c.z - 1.2) if c.z > 1.2 else (c.z + 3.2) if c.z < -3.2 else 0.0))

    full = lambda r: [(-x, y, z) for x, y, z in r[::-1] if x > 1e-6] + list(r)  # noqa: E731
    Fr = [full(r) for r in rows]
    surf(g, [full(r[:8]) for r in rows[:8]], out=outw)          # alt burun
    for s in (1, -1):                           # alt teknenin yanları: tekerlerin arkasında, dokuda az yer tutar
        surf(Seyrek(g), [[(s * x, y, z) for x, y, z in r[7:]] for r in rows[:8]], out=outw)
    surf(g, Fr[7:], out=outw)                   # sırt ve üst
    # karın, tavan, arkada yukarı kıvrılan alt levha
    poly(g, [Fr[0]], (0, -1, 0), lvl=1)
    poly(g, [[p for p in Fr[-1] if p[2] > -2.25]], (0, 1, 0))
    strip(g, [r[-1] for r in rows[:6]], [(-r[-1][0], r[-1][1], r[-1][2]) for r in rows[:6]], (0, -0.6, -1))
    bk = [r[-1] for r in rows if 0.80 <= r[-1][1] < 1.1]
    poly(g, [bk + [(-x, y, z) for x, y, z in bk[::-1]]], (0, 0, -1))
    return rows


def yglac(x, z):
    """Glasinin yüksekliği (ön konturlardan doğrusal; far, periskop, direk ayakları için)."""
    x = abs(x)

    def zz(tab):
        for (x0, z0), (x1, z1) in zip(tab, tab[1:]):
            if x <= x1:
                return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
        return tab[-1][1]
    Z = [(y, zz(t)) for y, t in GLT]
    if z >= Z[0][1]:
        return Z[0][0]
    for (y0, z0), (y1, z1) in zip(Z, Z[1:]):
        if z >= z1:
            return y0 + (y1 - y0) * (z0 - z) / (z0 - z1)
    return Z[-1][0]


def nglac(x, z):
    e = 0.03
    dx = (yglac(x + e, z) - yglac(x - e, z)) / (2 * e)
    dz = (yglac(x, z + e) - yglac(x, z - e)) / (2 * e)
    return Vector((-dx, 1, -dz)).normalized()


# ---------------------------------------------------------------- motor güvertesi
DZ = (-0.95, -1.16, -1.40, -2.17, -2.30, -2.65)        # istasyonlar
DYC = (1.590, 1.600, 1.690, 1.842, 1.838, 1.880)       # orta yükseklik (dönen taretin altı her yarıçapta en az 1,2 cm üstünde)
DYR = (1.610, 1.647, 1.690, 1.725, 1.730, 1.730)       # panjur şeridinin yüksekliği


def ydk(z):
    for (z0, a), (z1, b) in zip(zip(DZ, DYC), list(zip(DZ, DYC))[1:]):
        if z >= z1:
            return Bx.lerp(a, b, (z0 - z) / (z0 - z1)) if z < z0 else a
    return DYC[-1]


def yrl(z):
    for (z0, a), (z1, b) in zip(zip(DZ, DYR), list(zip(DZ, DYR))[1:]):
        if z >= z1:
            return Bx.lerp(a, b, (z0 - z) / (z0 - z1)) if z < z0 else a
    return DYR[-1]


DI = [(0.735, -0.95), (0.740, -1.40), (0.750, -2.17), (0.755, -2.336), (0.812, -2.52), (0.905, -2.747), (0.905, -3.190)]     # panjur iç kenarı (x, z)
DO = [(1.00, -0.95), (1.06, -1.40), (1.112, -2.17), (1.118, -2.344), (1.165, -2.47), (1.188, -2.596), (1.180, -3.040), (1.163, -3.098), (1.122, -3.148), (1.062, -3.180)]       # dış kenarı


def deck(g):
    """Taretin arkasındaki güverte: ortada yüksek kapak, yanlarda alçak panjur şeritleri, arkada zırhlı kaput."""
    Y = lambda x, z, h=0.0: (x, yrl(z) + h, z)  # noqa: E731
    # orta sırt: düz üst ve eğik yanlar
    zs = [-0.95, -1.16, -1.40, -2.17, -2.30, -2.65]
    xm = 0.690
    poly(g, [[(-0.385, 1.88, -2.65), (-0.385, 1.88, -3.17), (-0.80, 1.88, -3.17), (-0.80, 1.88, -2.65)]], (0, 1, 0))
    strip(g, [(-xm, ydk(z), z) for z in zs], [(xm, ydk(z), z) for z in zs], (0, 1, 0))
    for x0, x1, x2 in ((xm, 0.807, 0.867), (-xm, -0.800, -0.864)):
        poly(g, [[(x0, 1.88, -2.65), (x1, 1.88, -2.65), (x2, 1.729, -2.65)]], (0, 0, 1))
    for s in sides(g):
        zq = [-0.95, -1.16, -1.40, -2.17, -2.336, -2.52, -2.65]
        xi = [0.735, 0.737, 0.740, 0.750, 0.755, 0.812, 0.864]
        strip(g, [(xm, ydk(z), z) for z in zq], [(x, yrl(z), z) for x, z in zip(xi, zq)], (1, 1, 0))
        # panjur şeridi: zemin (koyu), çerçeve, enine çubuklar
        rim_i = [(x, z) for x, z in DI]
        rim_o = [(x, z) for x, z in DO]
        poly(g, [[Y(x, z, -0.035) for x, z in rim_i + rim_o[::-1]]], (0, 1, 0), col=DARK_C, cls=BLACK)
        loop = rim_i + rim_o[::-1]
        pts = [Vector((x, yrl(z) + 0.004, z)) for x, z in loop] + [Vector((loop[0][0], yrl(loop[0][1]) + 0.004, loop[0][1]))]
        sweep(g, pts, [(-0.016, -0.030), (0.016, -0.030), (0.016, 0.010), (-0.016, 0.010)], caps=False)
        # çubuklar: görünen bölümde sık, taretin altında seyrek
        z = -1.05
        k = 0
        with g.lvl(1):
            while z > -3.04:
                xa = _ix(DI, z) + 0.008
                xb = _ix(DO, z) - 0.008
                h = yrl(z)
                P = [(xa, h - 0.020, z - 0.010), (xb, h - 0.020, z - 0.010), (xb, h - 0.017, z - 0.014), (xa, h - 0.017, z - 0.014),
                     (xa, h + 0.002, z + 0.016), (xb, h + 0.002, z + 0.016), (xb, h + 0.007, z + 0.011), (xa, h + 0.007, z + 0.011)]
                quad(g, [P[3], P[2], P[6], P[7]], (0, 1, -0.4), LOUVRE_C)
                quad(g, [P[4], P[5], P[6], P[7]], (0, 1, 1), LOUVRE_C)
                z -= 0.052 if z < -2.2 else 0.104
                k += 1
        poly(g, [[Y(x, z, 0.002) for x, z in [(0.905, -3.066), (_ix(DO, -3.066), -3.066)] + DO[-3:] + [DI[-1]]]], (0, 1, 0))
        # dış yan duvar: panjur çerçevesinden gövdeye
        strip(g, [(x, yrl(z) - 0.028, z) for x, z in DO + [DI[-1]]], [(x - 0.01, 1.585, z) for x, z in DO + [DI[-1]]], lambda c: (c.x - 0.7, 0, 0.3 * (-2.5 - c.z) * -1 if c.z < -3.1 else 0))
        # mandallar ve menteşeler (şeridin iki yanında)
        with g.lvl(2):
            for x, z, a in ((_ix(DO, -2.56) - 0.01, -2.56, 0.1), (_ix(DO, -2.98) - 0.01, -2.98, 0.0), (_ix(DI, -3.05) + 0.01, -3.05, 0.0)):
                h = yrl(z) + 0.014
                K.box(Drop(g, (0, -1, 0)), (x, h + 0.008, z), (0.060, 0.016, 0.040))
                nut(g, (x - 0.018, h + 0.016, z), (0, 1, 0), 0.016)
                nut(g, (x + 0.018, h + 0.016, z), (0, 1, 0), 0.016)
            for z in (-2.44, -2.80):
                staple(g, (_ix(DI, z) + 0.035, yrl(z) + 0.014, z), (0, 0, 1), (0, 1, 0), 0.07, 0.03, 0.005)
    # erişim kapakları
    with g.at(Tr(0, DYC[4], DZ[4]) @ Rx(math.atan((DYC[5] - DYC[4]) / (DZ[4] - DZ[5])))):
        for x0, x1 in ((0.060, 0.655), (-0.643, -0.054)):
            boxr(g, x0, x1, -0.003, 0.010, -0.258, -0.002, lvl=1)
            with g.lvl(1):
                for xx in (x0 + 0.045, x1 - 0.045):
                    staple(g, (xx, 0.010, -0.140), (0, 0, 1), (0, 1, 0), 0.085, 0.013, 0.005)
            with g.lvl(2):
                for xx in (x0 + 0.02, (x0 + x1) / 2, x1 - 0.02):
                    for zz in (-0.025, -0.235):
                        nut(g, (xx, 0.010, zz), (0, 1, 0), 0.016)
    # yakıt kapağı (sağ oyukta)
    lathe(g, (-0.596, 1.880, -2.900), 'y', [(0.118, 0.0), (0.112, 0.016), (0.098, 0.018), (0.094, 0.036), (0.030, 0.042), (0.0, 0.042)], n=20)
    with g.lvl(2):
        staple(g, (-0.596, 1.921, -2.900), (1, 0, 0.4), (0, 1, 0), 0.10, 0.022, 0.006, feet=False)
        nut_ring(g, (-0.596, 1.897, -2.900), (0, 1, 0), 0.107, 8, 0.012)


def _ix(tab, z):
    for (x0, z0), (x1, z1) in zip(tab, tab[1:]):
        if z >= z1:
            return Bx.lerp(x0, x1, (z0 - z) / (z0 - z1)) if z < z0 else x0
    return tab[-1][0]


# ---------------------------------------------------------------- arka kaput ve panjurlu kapılar
ZG = -4.032                                  # kapı düzlemi
GO = [(0.792, 1.985), (0.862, 1.54), (0.858, 1.06)]      # kapı çerçevesinin dış kenarı (x, y)


def doghouse(g):
    """Zırhlı arka kaput: eğik ön, hafif arkaya alçalan üst, yan duvarlar; arkada iki panjurlu kapı."""
    A = Vector((0.753, 2.104, -2.975))
    yt = lambda z: Bx.lerp(2.104, 2.018, (z + 2.975) / (-4.034 + 2.975))  # noqa: E731
    xt = lambda z: Bx.lerp(0.753, 0.792, (z + 2.975) / (-4.034 + 2.975))  # noqa: E731
    xs = -0.385
    top = [(A.x, A.y, A.z), (xs, yt(-2.975), -2.975), (xs, yt(-3.167), -3.167), (-xt(-3.167), yt(-3.167), -3.167), (-xt(ZG), yt(ZG), ZG), (xt(ZG), yt(ZG), ZG)]
    poly(g, [top], (0, 1, -0.08))
    poly(g, [[(0.807, 1.880, -2.650), (xs, 1.880, -2.650), (xs, yt(-2.975), -2.975), (A.x, A.y, A.z)]], (0, 1, 1.4))
    poly(g, [[(xs, 1.880, -2.650), (xs, yt(-2.975), -2.975), (xs, yt(-3.167), -3.167), (xs, 1.880, -3.167)]], (-1, 0, 0))
    poly(g, [[(xs, 1.880, -3.150), (-0.800, 1.880, -3.150), (-xt(-3.167), yt(-3.167), -3.167), (xs, yt(-3.167), -3.167)]], (0, 0.05, 1))
    # yan duvarlar
    L = [(0.807, 1.880, -2.650), (0.870, 1.728, -2.650), (0.905, 1.728, -2.747), (0.905, 1.728, -3.226), (0.930, 1.560, -3.226), (0.935, 1.560, -3.990), (0.800, yt(-3.99), -3.990), (A.x, A.y, A.z)]
    bm = bmesh.new()
    for s in (1, -1):
        P = [Vector(p) for p in L]
        if s < 0:
            P = [Vector((-p.x, p.y, p.z)) for p in P]
            P[0] = Vector((-0.800, 1.880, -3.150))
            P[7] = Vector((-xt(-3.167), yt(-3.167), -3.167))
            P[1], P[2] = Vector((-0.864, 1.728, -2.650)), Vector((-0.905, 1.728, -2.747))
            P = [Vector((-0.800, 1.880, -2.650))] + P[1:7] + [P[7], P[0]]
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in P]
        c = bm.verts.new((s * 0.868, 1.80, -3.15))
        for i in range(len(vs)):
            f = bm.faces.new((vs[i], vs[(i + 1) % len(vs)], c))
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
        g.put(bm)
        # kaput altındaki gövde yanı (arka panjurun altına kadar)
        poly(g, [[(s * 0.935, 1.560, -3.226), (s * 0.935, 1.560, -3.990), (s * 1.02, 1.06, -3.950), (s * 1.03, 1.06, -3.226), (s * 1.02, 1.58, -3.10)]], (s, 0.1, 0), lvl=None)
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.868, s * 0.947))
        boxr(Drop(g, (0, -1, 0)), x0, x1, 1.560, 1.672, -3.660, -3.285, bev=0.005, lvl=1)
        x2, x3 = sorted((s * 0.868, s * 0.926))
        boxr(Drop(g, (0, -1, 0), (0, 0, -1)), x2, x3, 1.560, 1.650, -3.286, -3.190, bev=0.004, lvl=1)
        boxr(Drop(g, (0, -1, 0), (0, 0, 1)), x2, x3, 1.560, 1.655, -3.780, -3.659, bev=0.004, lvl=1)
        for z in (-3.324, -3.467, -3.615):
            nut(g, (s * 0.916, 1.672, z), (0, 1, 0), 0.032, washer=True)
    # üst sacın arka saçağı ve tutamakları
    with g.lvl(1):
        boxr(Drop(g, (0, -1, 0)), -0.20, 0.20, yt(-4.0) - 0.002, yt(-4.0) + 0.006, -4.046, -3.985)
        for s in (-1, 1):
            boxr(g, s * 0.79 - 0.012, s * 0.79 + 0.012, yt(-3.6) - 0.02, yt(-3.6) + 0.012, -3.98, -3.10)
    with g.lvl(2):
        for z in (-2.98, -3.25, -3.52, -3.79):
            nut(g, (xt(z) - 0.03, yt(z), z), (0, 1, 0), 0.018)
            if z < -3.2:
                nut(g, (-xt(z) + 0.03, yt(z), z), (0, 1, 0), 0.018)
    # kapılar
    for s in sides(g):
        out = [(0.016, 2.019), (0.785, 2.019), (0.858, 1.540), (0.852, 1.060), (0.016, 1.045)]
        inn = [(0.060, 1.950), (0.744, 1.950), (0.815, 1.535), (0.808, 1.105), (0.060, 1.095)]
        zf_, zb_ = ZG - 0.012, ZG + 0.045
        poly(g, [[(x, y, zf_) for x, y in out], [(x, y, zf_) for x, y in inn]], (0, 0, -1))
        o, i_ = out + [out[0]], inn + [inn[0]]
        strip(g, [(x, y, zf_) for x, y in o], [(x, y, zb_) for x, y in o], lambda c: (c.x - 0.43, c.y - 1.5, 0))
        strip(g, [(x, y, zf_) for x, y in i_], [(x, y, zb_) for x, y in i_], lambda c: (0.43 - c.x, 1.5 - c.y, 0), lvl=1)
        poly(g, [[(x, y, zb_ + 0.03) for x, y in ((0.0, 1.046), (0.930, 1.046), (0.930, 1.560), (0.796, 2.022), (0.0, 2.022))]], (0, 0, -1), col=DARK_C, cls=BLACK)
        # kapı çerçevesiyle yan duvarın arası: duvarın içe dönen kenarı; altta gövdenin arka köşesi (arkadan bakınca içinden görünüyordu)
        quad(g, [(0.935, 1.560, -3.990), (0.800, 2.0215, -3.990), (0.785, 2.019, -3.996), (0.858, 1.540, -3.996)], (0, 0, -1))
        poly(g, [[(0.935, 1.560, -3.989), (1.020, 1.060, -3.951), (0.915, 1.046, -3.950), (0.915, 1.553, -3.988)]], (0, 0, -1))
        # panjur çubukları: ortaya doğru yükselen eğik lamalar
        kx = -0.42                               # dışa doğru alçalma (dy/dx)
        y0 = 1.02
        while y0 < 2.45:
            seg = _clip_line(inn, y0, kx)
            if seg and abs(seg[1][0] - seg[0][0]) > 0.02:
                (xa, ya), (xb, yb) = seg
                hh = 0.011
                quad(g, [(xa, ya - hh, zf_ + 0.006), (xb, yb - hh, zf_ + 0.006), (xb, yb + hh * 0.9, zb_ - 0.010), (xa, ya + hh * 0.9, zb_ - 0.010)], (0, 0.5, -1), LOUVRE_C)
                quad(g, [(xa, ya - hh, zf_ + 0.006), (xb, yb - hh, zf_ + 0.006), (xb, yb - hh - 0.005, zf_ + 0.014), (xa, ya - hh - 0.005, zf_ + 0.014)], (0, -1, -0.3), LOUVRE_C, lvl=1)
            y0 += 0.062
        # çapraz ince çubuk
        with g.lvl(1):
            K.cylp(g, (0.690, 1.950, zf_ + 0.001), (0.385, 1.100, zf_ + 0.001), 0.006, None, PAINT, n=5, caps=False)
        # menteşeler dışta, orta bini
        with g.lvl(1):
            for y in (1.545, 1.245):
                boxr(g, 0.840, 0.985, y - 0.032, y + 0.032, zf_ - 0.014, zf_ + 0.030)
                K.cyl(g, (0.905, y, zf_ - 0.012), 0.020, 0.078, 'y', None, PAINT, n=8)
        with g.lvl(2):
            for x, y in ((0.835, 1.74), (0.834, 1.40), (0.83, 1.16), (0.60, 1.078), (0.33, 1.072), (0.09, 1.070)):
                nut(g, (x, y, zf_), (0, 0, -1), 0.016)
            boxr(Drop(g, (0, 0, 1)), 0.20, 0.52, 1.058, 1.086, zf_ - 0.010, zf_, lvl=1)
            boxr(Drop(g, (0, 0, 1)), 0.135, 0.765, 1.956, 1.988, zf_ - 0.012, zf_, lvl=1)
            nut(g, (0.078, 1.984, zf_), (0, 0, -1), 0.026)
            if g.Ms[-1].determinant() > 0:
                boxr(Drop(g, (0, 0, 1)), 0.030, 0.044, 1.470, 1.880, zf_ - 0.014, zf_)
    boxr(g, -0.022, 0.022, 1.040, 2.010, ZG - 0.030, ZG + 0.03, lvl=1)
    # kapı çerçevesinin altındaki eşik
    boxr(g, -0.926, 0.926, 1.010, 1.046, -4.035, -3.93)
    for s in (-1, 1):
        prism(g, [(s * 0.862, 1.046), (s * 0.926, 1.046), (s * 0.935, 1.560), (s * 0.868, 1.545)], -4.020, -3.95, 'xy')


def _clip_line(P, y0, k):
    """y = y0 + k·x doğrusunun dışbükey çokgendeki parçası."""
    hit = []
    n = len(P)
    for i in range(n):
        (x0, a), (x1, b) = P[i], P[(i + 1) % n]
        d0, d1 = a - (y0 + k * x0), b - (y0 + k * x1)
        if d0 == d1:
            continue
        if (d0 <= 0 < d1) or (d1 <= 0 < d0):
            t = d0 / (d0 - d1)
            hit.append((x0 + (x1 - x0) * t, a + (b - a) * t))
    return sorted(hit)[:2] if len(hit) >= 2 else None


def tshackle(g, x, ye, yt, z, zt, w=0.066, L=0.114):
    """Çekme kilidi: kulaktan geçen pim, aşağıda birleşen iki kol, altta T biçimli kol."""
    with g.lvl(1):
        K.cyl(g, (x, ye, z), 0.019, 2 * w + 0.030, 'x', STL_C, STEEL, n=8)
        for e in (-1, 1):
            K.cyl(g, (x + e * w * 0.80, ye, z), 0.033, 0.024, 'x', None, PAINT, n=10)
        tube(g, rounded([(x - w * 0.80, ye - 0.012, z), (x - w * 0.72, (ye + yt) / 2, (z + zt) / 2), (x - 0.016, yt + 0.045, zt), (x - 0.010, yt + 0.012, zt)], 0.03), 0.0155, None, PAINT, n=7, caps=False)
        tube(g, rounded([(x + w * 0.80, ye - 0.012, z), (x + w * 0.72, (ye + yt) / 2, (z + zt) / 2), (x + 0.016, yt + 0.045, zt), (x + 0.010, yt + 0.012, zt)], 0.03), 0.0155, None, PAINT, n=7, caps=False)
        K.cyl(g, (x, yt, zt), 0.0155, L, 'x', STL_C, STEEL, n=8)
    with g.lvl(2):
        for e in (-1, 1):
            nut(g, (x + e * (w + 0.015), ye, z), (e, 0, 0), 0.026, 0.010, col=STL_C, cls=STEEL)


def rear(g):
    """Arka alt levha: yuvarlak lambalar, kapaklar, çekme çenesi ve kancalar."""
    z = -3.951
    for s in sides(g):
        # lamba: koyu kare yuva, ince çerçeve, yarıklı yuvarlak kapak
        cx, cy = 0.771, 0.930
        poly(g, [[(cx - 0.092, cy - 0.084, z - 0.002), (cx + 0.092, cy - 0.084, z - 0.002), (cx + 0.092, cy + 0.084, z - 0.002), (cx - 0.092, cy + 0.084, z - 0.002)]], (0, 0, -1), IN_, BLACK)
        for a, b, c_, d in ((-0.100, 0.100, 0.082, 0.094), (-0.100, 0.100, -0.094, -0.082), (-0.104, -0.090, -0.094, 0.094), (0.090, 0.104, -0.094, 0.094)):
            boxr(Drop(g, (0, 0, 1)), cx + a, cx + b, cy + c_, cy + d, z - 0.026, z, lvl=1)
        lathe(g, (cx, cy, z), (0, 0, -1), [(0.062, 0.0), (0.060, 0.018), (0.053, 0.026), (0.036, 0.031), (0.0, 0.033)], n=16, lvl=1)
        with g.lvl(2):
            quad(g, [(cx + 0.033 * math.cos(a), cy + 0.013 + 0.0075 * math.sin(a), z - 0.0335) for a in [2 * math.pi * k / 10 for k in range(10)]], (0, 0, -1), RED_C, GLASS)
            quad(g, [(cx + 0.033 * math.cos(a), cy - 0.014 + 0.0055 * math.sin(a), z - 0.0335) for a in [2 * math.pi * k / 10 for k in range(10)]], (0, 0, -1), 0x8C8674, GLASS)
            for dx, dy in ((-0.072, -0.066), (0.072, -0.066), (0.072, 0.066), (-0.072, 0.066)):
                nut(g, (cx + dx, cy + dy, z - 0.002), (0, 0, -1), 0.016)
        # erişim kapağı
        prism(Drop(g, (0, 0, 1)), rrect(0.300, 0.765, 0.583, 0.955, 0.030, 3), z - 0.016, z, 'xy')
        with g.lvl(2):
            for dx in (0.325, 0.442, 0.558):
                for dy in (0.790, 0.930):
                    nut(g, (dx, dy, z - 0.016), (0, 0, -1), 0.018)
        # çekme kulağı ve kilidi
        prism(g, [(z + 0.12, 0.775), (z - 0.030, 0.765), (z - 0.100, 0.715), (z - 0.104, 0.665), (z - 0.060, 0.645), (z + 0.14, 0.670)], 0.497, 0.543, 'zy', bev=0.006, lvl=1)
        tshackle(g, 0.520, 0.690, 0.518, z - 0.070, -4.015)
    # PTO kapağı
    lathe(g, (0, 0.955, z), (0, 0, -1), [(0.115, 0.0), (0.112, 0.012), (0.070, 0.016), (0.066, 0.026), (0.0, 0.028)], n=18, lvl=1)
    with g.lvl(2):
        nut_ring(g, (0, 0.955, z - 0.013), (0, 0, -1), 0.092, 8, 0.016)
    # çeki çenesi: kutu, çene, mandal
    boxr(Drop(g, (0, 0, 1)), -0.160, 0.178, 0.664, 0.833, z - 0.075, z + 0.01, bev=0.008)
    with g.lvl(1):
        K.cyl(g, (0.008, 0.745, z - 0.11), 0.062, 0.09, 'z', None, PAINT, n=14)
        prism(g, [(z - 0.13, 0.815), (z - 0.20, 0.800), (z - 0.235, 0.760), (z - 0.215, 0.735), (z - 0.18, 0.755), (z - 0.17, 0.700), (z - 0.235, 0.665), (z - 0.225, 0.635), (z - 0.13, 0.655)], -0.024, 0.040, 'zy', bev=0.006)
        K.cylp(g, (0.008, 0.655, z - 0.17), (0.008, 0.565, z - 0.17), 0.026, None, PAINT, n=10)
        K.cyl(g, (0.008, 0.558, z - 0.17), 0.015, 0.100, 'x', STL_C, STEEL, n=8)
    with g.lvl(2):
        for dx in (-0.130, 0.148):
            for dy in (0.690, 0.807):
                nut(g, (dx, dy, z - 0.075), (0, 0, -1), 0.024)


def lift_rings(g):
    """Motor kaputunun yanındaki büyük kaldırma halkaları."""
    for s in sides(g):
        torus(g, (1.100, 1.700, -3.318), (1, 0, 0.35), 0.072, 0.0185, None, PAINT, n=18, m=8, lvl=None)
        boxr(Drop(g, (0, -1, 0)), 1.062, 1.138, 1.560, 1.648, -3.352, -3.284, bev=0.006)


# ================================================================ çamurluklar
ZF1, ZF2 = (2.575, 2.805), (-3.867, -4.066)
FI, FO = 1.000, 1.830
SH = 0.006


def fender(g):
    """Sol çamurluk (aynalanır): üst sac, kıvrık ön ve arka uç, dış kenar flanşı, üstteki kaburgalar."""
    zk, zr = ZF1[0], ZF2[0]
    pts = [(ZF1[1], 1.192), (zk, yfen(zk)), (zr, yfen(zr)), (ZF2[1], 1.185)]
    nrm = [(0.724, 0.69), (0.0, 1.0), (-0.79, 0.61)]
    A = [(FI, y, z) for z, y in pts]
    B = [(FO, y, z) for z, y in pts]
    # üst yüz: ön uç, düzlük, arka uç (üç ayrı parça: keskin büküm)
    for i in range(3):
        quad(g, [A[i], B[i], B[i + 1], A[i + 1]], (0, nrm[i][1], nrm[i][0]))
        d = Vector((0, -nrm[i][1], -nrm[i][0])) * 0.006
        if i != 1:
            quad(g, [tuple(Vector(p) + d) for p in (A[i], B[i], B[i + 1], A[i + 1])], tuple(d), lvl=1)
        else:
            quad(g, [tuple(Vector(p) + d) for p in (A[i], B[i], B[i + 1], A[i + 1])], tuple(d), lvl=2)
    # ön ve arka uçların alt dudağı
    for (z, y), s_ in ((pts[0], 1), (pts[3], -1)):
        boxr(g, FI, FO, y - 0.014, y + 0.010, *sorted((z - s_ * 0.004, z + s_ * 0.008)), lvl=1)
    # dış kenar: 50 mm flanş (uçlarda üçgen yanaklarla)
    fl = [(ZF1[1], 1.192), (zk, yfen(zk)), (zr, yfen(zr)), (ZF2[1], 1.185), (ZF2[1] + 0.02, 1.140), (zr + 0.035, yfen(zr) - 0.052), (zk - 0.035, yfen(zk) - 0.052), (ZF1[1] - 0.02, 1.145)]
    poly(g, [[(FO + 0.008, y, z) for z, y in fl]], (1, 0, 0))
    strip(g, [(FO + 0.008, y + 0.003, z) for z, y in fl[:4]], [(FO - 0.006, y + 0.003, z) for z, y in fl[:4]], (0, 1, 0), lvl=1)
    poly(g, [[(FO, y, z) for z, y in fl]], (-1, 0, 0), lvl=2)
    strip(g, [(FO + 0.008, y, z) for z, y in fl[4:]], [(FO, y, z) for z, y in fl[4:]], (0, -1, 0), lvl=2)
    # ön iç etek: aşağı sivrilen levha
    ie = [(2.33, 1.43), (zk, 1.434), (ZF1[1], 1.192), (2.806, 1.06), (2.742, 0.842), (2.708, 0.830), (2.52, 0.99), (2.36, 1.12)]
    prism(g, ie, FI - 0.008, FI, 'zy')
    # çamurlukla glasi arasını kapatan dik sac (yoksa aradan paletin içi ve yer görünür)
    zz = (2.336, 2.20, 2.00, 1.80, 1.60, 1.45, 1.28)          # ön iç eteğin bittiği yerden başlar
    prism(g, [(2.336, yfen(2.336) - 0.003), *[(z, min(yglac(0.995, z) - 0.035, 1.395)) for z in zz], (1.28, yfen(1.28) - 0.003)], FI - 0.008, FI, 'zy')
    # arka iç etek
    ir = [(-3.50, 1.43), (zr, 1.440), (ZF2[1], 1.185), (-4.055, 1.06), (-3.93, 0.93), (-3.70, 1.20)]
    prism(g, ir, FI - 0.008, FI, 'zy', lvl=1)
    # üstteki enine kaburgalar ve yan köşebent
    with g.lvl(1):
        sol = g.Ms[-1].determinant() > 0
        for z in (2.235, 1.725):
            y = yfen(z)
            boxr(Drop(g, (0, -1, 0)), 1.030, 1.700, y, y + 0.048, z - 0.005, z + 0.005)
            prism(g, [(1.706, y), (1.706, y + 0.046), (1.716, y + 0.046), (1.812, y + 0.006), (1.812, y)], z - 0.004, z + 0.004, 'xy')
            boxr(Drop(g, (0, -1, 0)), 1.698, 1.706, y, y + 0.054, z - 0.070, z + 0.070)
            prism(g, [(1.031, y), (1.031, y + 0.048), (0.972, y + 0.048), (0.950, y + 0.034), (0.944, yglac(0.944, z) - 0.02), (1.0, yglac(1.0, z) - 0.03)], z - 0.005, z + 0.005, 'xy')
            quad(g, [(1.030, y + 0.0015, z - 0.024), (1.700, y + 0.0015, z - 0.024), (1.700, y + 0.0015, z + 0.024), (1.030, y + 0.0015, z + 0.024)], (0, 1, 0), lvl=2)
        z = 0.975 if sol else 1.03
        b = yfen(z)
        prism(g, [(1.075, b), (1.075, 1.502), (1.120, 1.503), (1.690, 1.416), (1.690, b)] if sol else [(1.100, b), (1.100, 1.492), (1.230, 1.488), (1.680, 1.445), (1.690, b)], z - 0.004, z + 0.004, 'xy')
        boxr(Drop(g, (0, -1, 0)), 1.735, 1.743, yfen(0), yfen(0) + 0.018, -3.15, 0.95)
        if sol:
            boxr(Drop(g, (0, -1, 0)), 1.698, 1.706, yfen(1.3), yfen(1.3) + 0.042, 0.985, 1.655)
        # iç kenarda yukarı kıvrık dudak
        prism(Drop(g, (0, -1, 0)), [(1.700, yfen(1.7)), (1.700, yfen(1.7) + 0.046), (1.375, yfen(1.4) + 0.046), (1.345, yfen(1.3))], FI - 0.002, FI + 0.005, 'zy')
        boxr(Drop(g, (0, -1, 0)), FI - 0.002, FI + 0.005, yfen(2.0), yfen(2.0) + 0.012, 1.745, 2.560)
        boxr(Drop(g, (0, -1, 0)), 1.045, FO - 0.01, yfen(-3.3), yfen(-3.3) + 0.024, -3.315, -3.295)
    with g.lvl(2):
        for z in [2.48 - 0.242 * k for k in range(26)]:
            nut(g, (FO + 0.008, yfen(z) - 0.026, z), (1, 0, 0), 0.016)
        for x in (1.10, 1.28, 1.46, 1.64, 1.78):
            nut(g, (x, yfen(-3.83), -3.83), (0, 1, 0), 0.017)
        for x, z in ((1.040, 2.275), (1.400, 2.275), (1.050, 2.530)):
            nut(g, (x, yfen(z), z), (0, 1, 0), 0.020)
        for x, t_ in ((1.032, 0.10), (1.796, 0.10), (1.032, 0.86), (1.112, 0.92), (1.720, 0.92), (1.796, 0.86)):
            a_, b_ = Vector((yfen(zk), zk)), Vector((1.192, ZF1[1]))
            c_ = a_.lerp(b_, t_)
            nut(g, (x, c_.x, c_.y), (0, 0.69, 0.724), 0.021)
        for z in (2.235, 1.725):
            for d in (-0.046, 0.046):
                nut(g, (1.706, yfen(z) + 0.030, z + d), (1, 0, 0), 0.024)
                nut(g, (1.24 + (0.36 if d > 0 else 0), yfen(z) + 0.0015, z + 0.014), (0, 1, 0), 0.016)
        for x, y in ((1.205, 1.450), (1.205, 1.418), (1.600, 1.418)):
            nut(g, (x, y, (0.975 if g.Ms[-1].determinant() > 0 else 1.03) + 0.004), (0, 0, 1), 0.020)
        if g.Ms[-1].determinant() > 0:
            for k in range(5):
                nut(g, (1.706, yfen(1.3) + 0.022, 1.06 + 0.135 * k), (1, 0, 0), 0.020)


def _latch(g, x, y, z, s=1):
    """Sandık mandalı: kapağın dış kenarında baskı kolu."""
    with g.lvl(2):
        boxr(Drop(g, (-1, 0, 0)), x, x + 0.010, y - 0.045, y + 0.020, z - 0.020, z + 0.020)
        boxr(Drop(g, (-1, 0, 0)), x + 0.010, x + 0.018, y - 0.030, y + 0.012, z - 0.009, z + 0.009)
        K.cyl(g, (x + 0.012, y + 0.014, z), 0.007, 0.044, 'z', None, PAINT, n=6)


def boxes(g, right=False):
    """Çamurluk sandıkları (sol; aynalanır): uzun alet sandığı, hava temizleyici kutusu, arka alçak sandık."""
    d = 0.056 if right else 0.0
    yb = yfen(0) - 0.001
    # 1) uzun sandık
    z0, z1, yt = (-0.90 if right else -0.985), (1.013 if right else 0.957), 1.620
    boxr(Drop(g, (0, -1, 0)), 1.345, 1.690, yb, yt - 0.016, z0, z1, bev=0.008)
    boxr(Drop(g, (0, -1, 0)), 1.337, 1.700, yt - 0.018, yt, z0 - 0.008, z1 + 0.008, bev=0.005)
    L = z1 - z0
    for zz in (z0 + L * 0.098, z0 + L * 0.882):
        _latch(g, 1.690, yt - 0.045, zz)
    with g.lvl(1):
        for t in (0.07, 0.5, 0.93):
            zz = z0 + L * t
            boxr(Drop(g, (0, -1, 0)), 1.350, 1.702, yt, yt + 0.008, zz - 0.022, zz + 0.022)
        for t in (0.055, 0.475, 0.845):
            staple(g, (1.600, yt + 0.001, z0 + L * t), (1, 0, 0), (0, 1, 0), 0.10, 0.040, 0.0065)
        boxr(Drop(g, (0, -1, 0), (-1, 0, 0)), 1.690, 1.712, yb, yb + 0.030, z0 + 0.01, z1 - 0.01)
    with g.lvl(2):
        for k in range(9):
            nut(g, (1.701, yb + 0.030, z0 + 0.06 + (L - 0.12) * k / 8), (0, 1, 0), 0.014)
        for k in range(6):
            K.cyl(g, (1.341, yt + 0.002, z0 + L * (0.1 + 0.16 * k)), 0.008, 0.07, 'z', None, PAINT, n=6)
    # 2) hava temizleyici kutusu: önü alçalan kapak
    a, b = -1.083 + d, -2.170 + d
    pr = [(a, yb), (a, 1.624), (a - 0.272, 1.688), (b, 1.688), (b, yb)]
    sec = [(1.195, 1.68), (1.66, 1.68)]
    prism(Drop(g, (0, -1, 0)), pr, 1.195, 1.662, 'zy', bev=0.010)
    with g.lvl(1):
        # kapağın dudağı ve yan kabartma
        boxr(Drop(g, (-1, 0, 0)), 1.662, 1.668, 1.600, 1.612, b + 0.015, a - 0.27)
        boxr(Drop(g, (-1, 0, 0)), 1.662, 1.668, yb + 0.012, yb + 0.024, b + 0.01, a - 0.01)
        prism(Drop(g, (-1, 0, 0)), [(a - 0.27, 1.600), (a - 0.01, 1.552), (a - 0.01, 1.540), (a - 0.27, 1.588)], 1.662, 1.668, 'zy')
        boxr(Drop(g, (-1, 0, 0)), 1.662, 1.674, 1.470, 1.640, b + 0.485, b + 0.505)
        # üçgen kulp
        c = Vector((1.668, 1.622, b + 0.20))
        tube(g, rounded([c + Vector((0.004, 0.030, -0.032)), c + Vector((0.008, 0.030, 0.032)), c + Vector((0.010, -0.032, 0.0)), c + Vector((0.004, 0.028, -0.032))], 0.012), 0.0065, None, PAINT, n=6)
        for zz in (b + 0.18, a - 0.45):
            staple(g, (1.43, 1.688, zz), (1, 0, 0), (0, 1, 0), 0.12, 0.036, 0.0065)
        for zz in (b + 0.02, b + 0.55, a - 0.29):
            boxr(Drop(g, (0, -1, 0)), 1.200, 1.666, 1.688, 1.694, zz - 0.014, zz + 0.014)
    with g.lvl(2):
        for zz in (b + 0.06, b + 0.32, b + 0.62, a - 0.16):
            nut(g, (1.662, 1.49, zz), (1, 0, 0), 0.020)
        for yy in (1.500, 1.560, 1.620):
            K.cyl(g, (1.668, yy, b + 0.012), 0.010, 0.034, 'y', None, PAINT, n=6)
        for xx in (1.24, 1.42, 1.60):
            K.cyl(g, (xx, 1.690, b + 0.004), 0.010, 0.07, 'x', None, PAINT, n=6)
    # 3) arka alçak sandık ve rayları
    a, b = (-2.32, -3.26) if right else (-2.39, -3.19)
    boxr(Drop(g, (0, -1, 0)), 1.300, 1.657, yb, 1.600, b, a, bev=0.009)
    with g.lvl(1):
        boxr(Drop(g, (0, -1, 0)), 1.292, 1.665, 1.600, 1.612, b - 0.006, a + 0.006)
        for zz in (b + 0.20, a - 0.20):
            staple(g, (1.47, 1.612, zz), (0, 0, 1), (0, 1, 0), 0.10, 0.040, 0.0065)
        for x in (1.20, 1.715):
            boxr(Drop(g, (0, -1, 0)), x - 0.006, x + 0.006, yb, yb + 0.055, b - 0.05, a + 0.05)
        prism(g, [(1.03, 1.44), (1.03, 1.60), (1.19, 1.455), (1.19, 1.44)], b - 0.03, b - 0.022, 'xy')
    _latch(g, 1.657, 1.592, a - 0.16)
    _latch(g, 1.657, 1.592, b + 0.16)
    with g.lvl(2):
        for zz in (a - 0.05, (a + b) / 2, b + 0.05):
            nut(g, (1.665, 1.56, zz), (1, 0, 0), 0.018)


def louvre_unit(g):
    """Sağ arka çamurluktaki iki katlı panjurlu kutu ve borusu."""
    x0, x1 = -1.490, -1.160
    boxr(Drop(g, (0, -1, 0)), x0, x1, yfen(-3.6), 1.680, -3.800, -3.400, bev=0.008)
    with g.lvl(1):                               # dış yanda çapraz panjur
        poly(g, [[(x0 - 0.001, 1.475, -3.78), (x0 - 0.001, 1.475, -3.42), (x0 - 0.001, 1.600, -3.42), (x0 - 0.001, 1.600, -3.78)]], (-1, 0, 0), DARK_C, BLACK)
        for k in range(8):
            z = -3.765 + 0.047 * k
            hexa(g, [(x0 - 0.001, 1.477, z - 0.006), (x0 - 0.001, 1.477, z + 0.006), (x0 - 0.001, 1.598, z + 0.046), (x0 - 0.001, 1.598, z + 0.034),
                     (x0 - 0.014, 1.477, z - 0.002), (x0 - 0.014, 1.477, z + 0.010), (x0 - 0.014, 1.598, z + 0.050), (x0 - 0.014, 1.598, z + 0.038)], LOUVRE_C)
        boxr(Drop(g, (0, -1, 0)), x0 - 0.010, x1 + 0.006, 1.680, 1.690, -3.81, -3.39)
    # üst kutu: arkaya eğik, testere dişli panjurlar
    u = [(-3.400, 1.690), (-3.420, 1.880), (-3.480, 1.918), (-3.735, 1.918), (-3.765, 1.870), (-3.800, 1.690)]
    prism(Drop(g, (0, -1, 0)), u, -1.475, -1.235, 'zy', bev=0.006)
    with g.lvl(1):
        for k in range(4):
            y = 1.712 + 0.046 * k
            z = -3.800 + 0.035 * (y - 1.69) / 0.18
            prism(g, [(z + 0.01, y + 0.040), (z - 0.052, y), (z - 0.046, y - 0.006), (z + 0.01, y - 0.006)], -1.475, -1.235, 'zy')
        boxr(Drop(g, (0, -1, 0)), -1.20, -1.10, 1.60, 1.70, -3.390, -3.270, bev=0.006)
        tube(g, rounded([(-1.14, 1.66, -3.33), (-1.06, 1.69, -3.36), (-0.99, 1.69, -3.30), (-0.93, 1.64, -3.24)], 0.05), 0.022, None, PAINT, n=8)
        tube(g, rounded([(-1.20, 1.58, -3.42), (-1.10, 1.55, -3.55), (-1.02, 1.50, -3.62)], 0.05), 0.014, CABLE_C, RUBBER, n=6)
    with g.lvl(2):
        for z in (-3.43, -3.60, -3.77):
            nut(g, (x1, 1.50, z), (1, 0, 0), 0.016)
            nut(g, (x1, 1.64, z), (1, 0, 0), 0.016)
        for y in (1.72, 1.86):
            nut(g, (-1.235, y, -3.47), (1, 0, 0), 0.016)
            nut(g, (-1.475, y, -3.47), (-1, 0, 0), 0.016)


def tow_cable(g):
    """Sağ çamurluğun dış kenarındaki çekme halatı: iki ucunda uzun konik kovan, arkada parlak kilit, önde göz."""
    SL = 0x33322D
    pts = [(-1.662, 1.478, 1.235), (-1.690, 1.470, 1.05), (-1.722, 1.466, 0.80), (-1.722, 1.462, 0.20), (-1.724, 1.464, -0.45), (-1.722, 1.468, -1.00), (-1.724, 1.470, -1.320)]
    tube(g, pts, 0.0165, ROPE_C, STEEL, n=8, pat=P_WEAVE)
    with g.lvl(1):
        lathe(g, (-1.723, 1.471, 0), (0, 0, -1), [(0.017, 1.300), (0.023, 1.310), (0.036, 1.420), (0.036, 1.480), (0.028, 1.500), (0.024, 1.545), (0.0, 1.547)], SL, STEEL, n=10)
        lathe(g, (-1.660, 1.480, 0), (0, 0, 1), [(0.017, 1.225), (0.024, 1.235), (0.036, 1.310), (0.036, 1.365), (0.028, 1.395), (0.0, 1.398)], SL, STEEL, n=10)
        with g.at(Tr(-1.664, 1.480, 1.462) @ Sc(0.80, 1, 1.22)):
            torus(g, (0, 0, 0), (0, 1, 0), 0.0410, 0.0125, SL, STEEL, n=16, m=6)
        K.cyl(g, (-1.626, 1.474, 1.198), 0.0165, 0.190, 'x', SL, STEEL, n=8)
        K.cyl(g, (-1.723, 1.471, -1.565), 0.011, 0.085, 'x', 0x9A9B96, STEEL, n=8)
        tube(g, rounded([(-1.690, 1.471, -1.565), (-1.690, 1.466, -1.640), (-1.706, 1.460, -1.682), (-1.740, 1.460, -1.682), (-1.756, 1.466, -1.640), (-1.756, 1.471, -1.565)], 0.022), 0.0095, 0x9A9B96, STEEL, n=7)
        for z in (-0.517, 0.628):
            boxr(Drop(g, (0, -1, 0)), -1.756, -1.690, 1.437, 1.450, z - 0.022, z + 0.022)
            tube(g, [(-1.750, 1.445, z), (-1.751, 1.480, z), (-1.724, 1.496, z), (-1.697, 1.480, z), (-1.696, 1.445, z)], 0.006, None, PAINT, n=5)


# ================================================================ ön: farlar, sürücü, çeki kulakları
def headlights(g):
    """Farlar: iki yanda tek oval kasada ikiz lamba, kalın ayak, üstünden geçen yassı koruma kemeri."""
    for s in sides(g):
        cx, cy, n = 0.771, 1.428, 20
        el = lambda a, b, dy=0.0: [(cx + a * abs(math.cos(t)) ** 0.8 * (1 if math.cos(t) > 0 else -1), cy + dy + b * abs(math.sin(t)) ** 0.8 * (1 if math.sin(t) > 0 else -1)) for t in [2 * math.pi * k / n for k in range(n)]]  # noqa: E731
        S_ = [(2.172, el(0.050, 0.030)), (2.190, el(0.088, 0.050)), (2.225, el(0.116, 0.063)), (2.275, el(0.129, 0.068)), (2.322, el(0.131, 0.069))]
        for (z0, A), (z1, B) in zip(S_, S_[1:]):
            strip(g, [(x, y, z0) for x, y in A + A[:1]], [(x, y, z1) for x, y in B + B[:1]], lambda c: (c.x - cx, c.y - cy, -0.05))
        poly(g, [[(x, y, 2.172) for x, y in S_[0][1]]], (0, 0, -1))
        A, B = el(0.131, 0.069), el(0.122, 0.060)
        poly(g, [[(x, y, 2.322) for x, y in A], [(x, y, 2.322) for x, y in B]], (0, 0, 1))
        strip(g, [(x, y, 2.322) for x, y in B + B[:1]], [(x, y, 2.308) for x, y in B + B[:1]], lambda c: (cx - c.x, cy - c.y, 0), lvl=1)
        poly(g, [[(x, y, 2.308) for x, y in B]], (0, 0, 1), IN_, BLACK)
        for x in (cx - 0.066, cx + 0.066):
            lathe(g, (x, cy, 2.308), (0, 0, 1), [(0.0535, 0.0), (0.0535, 0.008), (0.0480, 0.009), (0.0470, 0.003)], None, PAINT, n=16, lvl=1)
            lathe(g, (x, cy, 2.308), (0, 0, 1), [(0.0475, 0.002), (0.030, 0.011), (0.0, 0.015)], LAMP, GLASS, n=14)
        with g.lvl(1):
            boxr(g, cx - 0.012, cx + 0.012, cy - 0.050, cy + 0.050, 2.306, 2.318)
            # ayak: boyun ve döküm taban
            b = yglac(cx, 2.235)
            lathe(g, (cx, 0, 2.235), 'y', [(0.060, b - 0.035), (0.056, 1.266), (0.049, 1.279), (0.036, 1.283), (0.032, 1.290), (0.032, 1.345), (0.046, 1.356), (0.046, 1.385)], None, PAINT, n=14)
            lathe(g, (cx, b - 0.004, 2.235), nglac(cx, 2.235), [(0.076, -0.006), (0.070, 0.004), (0.060, 0.007), (0.050, 0.008)], None, PAINT, n=14)
        # koruma kemeri: yassı lama
        P = [(0.582, 1.190), (0.582, 1.425), (0.598, 1.475), (0.645, 1.512), (0.715, 1.527), (0.787, 1.527), (0.857, 1.512), (0.904, 1.475), (0.920, 1.425), (0.920, 1.190)]
        I = [(x + (0.0065 if x < 0.75 else -0.0065) * (1 if y < 1.52 else 0.3), y - (0.0 if y < 1.43 else 0.0065)) for x, y in P]
        prism(g, P + I[::-1], 2.450, 2.524, 'xy')
        with g.lvl(1):
            b0, b1 = yglac(0.565, 2.465), yglac(0.917, 2.49)
            boxr(g, 0.540, 0.600, b0 - 0.04, 1.257, 2.440, 2.492, bev=0.005)
            boxr(g, 0.884, 0.978, b1 - 0.06, 1.250, 2.405, 2.478, bev=0.006)
            boxr(g, 0.900, 0.944, b1 - 0.06, 1.205, 2.470, 2.522, bev=0.005)
            boxr(g, 0.566, 0.584, 1.17, 1.285, 2.446, 2.528)
            boxr(g, 0.918, 0.934, 1.13, 1.285, 2.446, 2.528)
            torus(g, (0.730, 1.440, 2.105), (1, 0, 0), 0.043, 0.0095, None, PAINT, n=14, m=6)
            K.cylp(g, (0.730, 1.400, 2.105), (0.730, yglac(0.73, 2.10) - 0.01, 2.105), 0.012, None, PAINT, n=6)
        with g.lvl(2):
            for x, yy, zz in ((0.540, 1.235, 2.466), (0.540, 1.195, 2.466)):
                nut(g, (x, yy, zz), (-1, 0, 0), 0.017)
            for x, yy, zz in ((0.955, 1.215, 2.478), (0.955, 1.165, 2.478)):
                nut(g, (x, yy, zz), (0, 0, 1), 0.018)
        # çeki kulağı ve kilidi (alt burunda)
        prism(g, [(2.40, 0.925), (2.505, 0.912), (2.500, 0.765), (2.475, 0.728), (2.410, 0.728), (2.33, 0.78)], 0.682, 0.730, 'zy', bev=0.007)
        tshackle(g, 0.706, 0.768, 0.604, 2.448, 2.465)


def _levha(g, pts, h, e=0.010, lvl=1, col=None):
    """Glasiye oturan alçak levha: pts planda (x, z); üstü yüzeyden h yukarıda, kenarları e kadar içe yatık."""
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    bm = bmesh.new()
    A, B = [], []
    for x, z in pts:
        d = Vector((cx - x, cz - z)).normalized() * e * 1.35
        A.append(bm.verts.new((x, yglac(x, z) - 0.006, z)))
        B.append(bm.verts.new((x + d.x, yglac(x + d.x, z + d.y) + h, z + d.y)))
    for i in range(n):
        bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(B)
    for f in bm.faces:
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    g.put(bm, col, lvl=lvl)


def _periskop(g, x, y, z, yaw_, w, h, e0, e1, dp=0.125):
    """Sürücü periskobu: önü çerçeveli koyu cam, çatısında kara prizma, yanakları arkaya inen kasa. Yerel kök ön alt kenarın ortası;
    e0, e1: sağ ve sol yanağın dibinin dışa taşması."""
    hw = w / 2
    with g.at(Tr(x, y, z) @ Ry(yaw_)):
        rim = [(-hw, -0.004), (hw, -0.004), (hw, h), (-hw, h)]
        win = [(-hw + 0.012, 0.014), (hw - 0.012, 0.014), (hw - 0.012, h - 0.011), (-hw + 0.012, h - 0.011)]
        poly(g, [[(a, b, 0.0) for a, b in rim], [(a, b, 0.0) for a, b in win]], (0, 0, 1))
        strip(g, [(a, b, 0.0) for a, b in win + win[:1]], [(a, b, -0.014) for a, b in win + win[:1]], lambda c: (-c.x, h / 2 - c.y, 0), lvl=2)
        quad(g, [(a, b, -0.013) for a, b in win], (0, 0, 1), 0x2A3840, GLASS, lvl=1)
        # çatı: kısa düzlük, sonra arkaya inen eğim; yanaklar
        q0, q1 = (-hw, h - 0.004, -0.050), (hw, h - 0.004, -0.050)
        r0, r1 = (-hw - e0, -0.022, -dp), (hw + e1, -0.022, -dp)
        quad(g, [(-hw, h, 0.0), (hw, h, 0.0), q1, q0], (0, 1, 0))
        quad(g, [q0, q1, r1, r0], (0, 1, -0.6))
        poly(g, [[(-hw, -0.03, 0.0), (-hw, h, 0.0), q0, r0]], (-1, 0.2, 0))
        poly(g, [[(hw, -0.03, 0.0), (hw, h, 0.0), q1, r1]], (1, 0.2, 0))
        quad(g, [(-hw + 0.010, h + 0.0006, -0.011), (hw - 0.010, h + 0.0006, -0.011), (hw - 0.010, h - 0.0032, -0.048), (-hw + 0.010, h - 0.0032, -0.048)], (0, 1, 0), DARK_C, BLACK, lvl=1)
        with g.lvl(2):                          # çerçevenin üst dudağı
            quad(g, [(-hw - 0.003, h - 0.007, 0.006), (hw + 0.003, h - 0.007, 0.006), (hw + 0.003, h + 0.004, 0.004), (-hw - 0.003, h + 0.004, 0.004)], (0, 0.2, 1))
            quad(g, [(-hw - 0.003, h + 0.004, 0.004), (hw + 0.003, h + 0.004, 0.004), (hw + 0.003, h + 0.002, -0.011), (-hw - 0.003, h + 0.002, -0.011)], (0, 1, 0))


def driver(g):
    """Sürücü kapağı, üç periskop, T dikme, saplama, havalandırmalar."""
    # düz taban levhası: kavisli güvertede hafif kabarık, önü yuvarlak, öne eğik
    eg, z0 = 0.055, 1.42
    yp = lambda z: 1.550 - (z - z0) * eg  # noqa: E731
    B = [(-0.300, 1.230), (-0.305, 1.660), (-0.226, 1.772), (-0.120, 1.818), (0.0, 1.830), (0.130, 1.814), (0.240, 1.762), (0.310, 1.660), (0.310, 1.230)]
    T = [(x * 0.95, z - 0.014 if z > 1.5 else z + 0.014) for x, z in B]
    bm = bmesh.new()
    va, vb = [bm.verts.new((x, yp(z) - 0.030, z)) for x, z in B], [bm.verts.new((x, yp(z), z)) for x, z in T]
    for i in range(len(B)):
        j = (i + 1) % len(B)
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    bm.faces.new(vb)
    c_ = Vector((0, 1.45, 1.52))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - c_) < 0:
            f.normal_flip()
    g.put(bm)
    # kapak: köşeleri yuvarlak, hafif bombeli; kenarı yatık
    with g.at(Tr(0, yp(1.498), 1.498) @ Rx(math.atan(eg))):
        cs = [(math.cos(2 * math.pi * k / 28), math.sin(2 * math.pi * k / 28)) for k in range(28)]
        R = [[(a * ku, t, b * kv) for a, b in cs] for ku, kv, t in ((0.172, 0.216, -0.002), (0.146, 0.190, 0.022), (0.116, 0.156, 0.027), (0.106, 0.146, 0.035), (0.050, 0.070, 0.038))]
        bm = bmesh.new()
        V = [[bm.verts.new(p) for p in r] for r in R]
        for A_, B_ in zip(V, V[1:]):
            for i in range(len(A_)):
                j = (i + 1) % len(A_)
                bm.faces.new((A_[i], A_[j], B_[j], B_[i]))
        bm.faces.new(V[-1])
        for f in bm.faces:
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
        g.put(bm)
        with g.lvl(1):
            prism(g, [(-0.160, 0.018), (-0.160, 0.040), (-0.215, 0.040), (-0.250, 0.020), (-0.250, -0.010)], -0.045, 0.045, 'zy', bev=0.004)
            K.cyl(g, (0.0, 0.016, -0.236), 0.021, 0.17, 'x', None, PAINT, n=10)
            staple(g, (0.055, 0.033, 0.060), (1, 0, -0.5), (0, 1, 0), 0.085, 0.030, 0.0065)
        for a, b in ((-0.205, 0.10), (-0.205, -0.08), (0.205, 0.10), (0.205, -0.08), (-0.10, 0.250), (0.10, 0.250)):
            nut(g, (a, 0.0, b), (0, 1, 0), 0.020)
    # periskoplar: ortadaki doğrudan ileri, yandakiler 40° dışa; altlarında aşınmış levha
    _levha(g, [(-0.140, 2.018), (0.140, 2.018), (0.174, 1.866), (-0.174, 1.866)], 0.013)
    _periskop(g, 0.001, yglac(0.0, 1.992) + 0.012, 1.992, 0.0, 0.246, 0.074, 0.030, 0.030)
    for s in (1, -1):
        a, b = Vector((0.341, 1.868)), Vector((0.530, 1.706))        # pencerenin iç ve dış ucu (x, z)
        m, u = (a + b) / 2, (b - a).normalized()
        f_ = Vector((-u.y, u.x))
        L = [a + f_ * 0.022 - u * 0.020, b + f_ * 0.022 + u * 0.018, b - f_ * 0.120 + u * 0.018, a - f_ * 0.120 - u * 0.055]
        _levha(g, [(s * p.x, p.y) for p in L], 0.012)
        y = (yglac(a.x, a.y) + yglac(b.x, b.y)) / 2 + 0.018
        ic, dis = 0.052, 0.004
        _periskop(g, s * m.x, y, m.y, s * math.atan2(f_.x, f_.y), (b - a).length, 0.070, *((ic, dis) if s > 0 else (dis, ic)))
    # T biçimli dikme (sağ periskobun önünde): kare gövde, mantar başlık, aşınmış ayak
    x, z = -0.398, 2.045
    b = yglac(x, z)
    _levha(g, [(x - 0.046, z + 0.046), (x + 0.046, z + 0.046), (x + 0.046, z - 0.046), (x - 0.046, z - 0.046)], 0.010)
    boxr(DropIf(g, lambda n, c: abs(n.y) > 0.9), x - 0.023, x + 0.023, b - 0.03, 1.560, z - 0.023, z + 0.023, bev=0.004)
    lathe(g, (x, 1.556, z), 'y', [(0.030, -0.004), (0.050, 0.002), (0.053, 0.007), (0.053, 0.017), (0.047, 0.023), (0.0, 0.025)], None, PAINT, n=14, lvl=1)
    # küçük saplama (sağda, taretin önünde) ve iki yuvarlak havalandırma
    with g.lvl(1):
        b = yglac(-0.564, 1.369)
        lathe(g, (-0.564, b - 0.012, 1.369), 'y', [(0.030, 0.0), (0.024, 0.016), (0.022, 0.078), (0.016, 0.086), (0.0, 0.087)], None, PAINT, n=10)
        for s in (-1, 1):
            lathe(g, (s * 0.50, yglac(0.5, 1.20) - 0.012, 1.200), 'y', [(0.085, 0.0), (0.081, 0.030), (0.071, 0.040), (0.040, 0.046), (0.0, 0.047)], n=14)


def deck_items(g):
    """Solda glasinin üstündeki pahlı küçük kutu; sağda taretin önünden çamurluğun dışına uzanan ısıtıcı egzoz borusu ve iki kelepçesi."""
    b = yglac(0.770, 1.765)
    prism(g, [(1.818, b - 0.04), (1.822, b + 0.040), (1.752, b + 0.084), (1.708, b + 0.046), (1.712, b - 0.04)], 0.695, 0.845, 'zy', bev=0.006)
    lathe(g, (0.695, b + 0.036, 1.766), (-1, 0, 0), [(0.030, 0.0), (0.028, 0.006), (0.020, 0.007), (0.017, 0.002), (0.0, 0.002)], n=12, lvl=1)
    p0, p1 = Vector((-1.785, 1.536, 1.040)), Vector((-0.712, 1.566, 1.272))
    tube(g, rounded([tuple(p0), tuple(p1), (-0.694, 1.478, 1.276)], 0.050), 0.0280, PIPE_C, PAINT, n=14, caps=False)
    u = (p1 - p0).normalized()
    lathe(g, tuple(p0), tuple(-u), [(0.0280, -0.010), (0.0290, 0.001), (0.0225, 0.001), (0.0215, -0.030), (0.0, -0.032)], PIPE_C, PAINT, n=14, lvl=1)
    with g.lvl(1):
        for x in (-1.620, -1.217):
            c = p0 + u * ((x - p0.x) / u.x)
            lathe(g, tuple(c), tuple(u), [(0.0283, -0.0125), (0.0325, -0.0125), (0.0325, 0.0125), (0.0283, 0.0125)], None, PAINT, n=14)
            for d in (-0.036, 0.030):
                boxr(Drop(g, (0, -1, 0)), x - 0.0125, x + 0.0125, yfen(c.z), c.y + 0.008, c.z + d, c.z + d + 0.006)
            nut(g, (x, c.y - 0.050, c.z + 0.036), (0, 0, 1), 0.016)


def ring(g):
    """Taret halkası: gövdedeki geniş flanş ve taretin eteğinin içine giren yaka."""
    lathe2(g, (0, 0, 0), 'y', [(1.205, 1.490), (1.205, 1.553), (1.192, 1.565), (1.136, 1.567), (1.132, 1.608)], 0x30372A, PAINT, n=48, ns=8, split=(1, 2, 3))


def wheels_list():
    """Boya kancası için tekerler: (yan, z, y, R, tür); w yol, i gergi, r makara, s arka dişli."""
    out = []
    for s in (1, -1):
        out += [(s, z, RWY, RWR, 'w') for z in RWZ] + [(s, IZ[0], IY, IR, 'i')] + [(s, z, RRY, RRR, 'r') for z in RRZ] + [(s, SZ, SY, 0.345, 's')]
    return out


def gear_paint(P, C, H_, G, edge, near):
    """Palet ve tekerlerin boyası (koşucunun genel eskitmesi yerine). Palet: koyu kahve çelik, tozlu pabuç, kenarlarda parlamış ince
    çizgi, baklaların arası karanlık, alt kolda çamur. Teker: kirli zeytin, ovulmuş göbek kapağı ve jant dudağı, tozlu lastik. Arka
    dişli: dişlerin yanakları parlamış çelik. C, H_, G ve P.cls yerinde değişir; dönen: (palet, teker) maskeleri."""
    import numpy as np
    K_, f, L = P.K, P.fbm, P.lin_hex
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    sat = lambda v: np.clip(v, 0, 1)  # noqa: E731
    cov = P.cover & (P.pid == P.PID['base'])
    conv = edge * sat((P.AOS - 0.55) / 0.2)

    def mx(a_, b_, t):
        t = np.broadcast_to(np.asarray(sat(t), np.float32), (len(a_),))[:, None]
        return a_ * (1 - t) + b_ * t

    # ---------------- palet
    tone = {k: cov & near(h) for k, h in dict(pad=PADC, stl=TRACK_C, frm=FRAME_C, pin=PIN_C, blt=BELT_C).items()}
    trk = np.zeros(cov.shape, bool)
    for m in tone.values():
        trk |= m
    trk &= np.abs(x) > 1.06
    ii = np.nonzero(trk)
    N = len(ii[0])
    px, py, pz = x[ii], y[ii], z[ii]
    A_, B_ = np.zeros(N, np.float32), np.zeros(N, np.float32)
    NB_ = np.zeros(N, np.float32)
    for s in (1, -1):
        ls = [l for l in LINKS if l[0] == s]
        P0 = np.array([tuple(l[1]) for l in ls], np.float32)
        P1 = np.array([tuple(l[2]) for l in ls], np.float32)
        Cm, U = (P0 + P1) / 2, P1 - P0
        Ls = np.linalg.norm(U, axis=1)
        U = U / Ls[:, None]
        Nn = np.stack([U[:, 1], -U[:, 0]], 1)
        si = np.nonzero(px * s > 0)[0]
        for c0 in range(0, len(si), 60000):
            cs = si[c0:c0 + 60000]
            dz, dy = pz[cs][:, None] - Cm[None, :, 0], py[cs][:, None] - Cm[None, :, 1]
            al = dz * U[None, :, 0] + dy * U[None, :, 1]
            ac = dz * Nn[None, :, 0] + dy * Nn[None, :, 1]
            j = np.argmin(np.maximum(np.abs(al) - Ls[None, :] / 2, 0) + np.abs(ac) * 0.5, axis=1)
            r_ = np.arange(len(cs))
            A_[cs], B_[cs] = al[r_, j], ac[r_, j]
            NB_[cs] = nz[ii][cs] * Nn[j, 0] + ny[ii][cs] * Nn[j, 1]
    xr = np.abs(px) - TX
    hi, n2, ao, aos = P.hi[ii], P.n2[ii], P.AO[ii], P.AOS[ii]
    e = conv[ii]
    n = f(px * 13 + 2.1, py * 13 + 0.7, pz * 13 + 5.3, 3)
    n_ = f(px * 31 + 7.7, py * 31 + 3.1, pz * 31 + 1.9, 2)
    m_ = f(px * 4.7 + 1.1, py * 4.7 + 4.4, pz * 4.7 + 2.2, 3)
    lo = sat((0.30 - py) / 0.25)
    pad, frm, pin, blt = (tone[k][ii] for k in ('pad', 'frm', 'pin', 'blt'))
    sd = (0.80 + 0.40 * hi)[:, None]
    col = L(0x2E2B27)[None] * sd
    col = mx(col, L(0x42342A)[None] * sd, 0.36 * sat((n - 0.48) / 0.2))
    col = mx(col, L(0x49443B)[None] * sd, 0.26 * sat((m_ - 0.45) / 0.2))
    # pabuç: aşınmış, tozlu kauçuk; yüzünde açık toz, kenarında koyu
    face = pad & (NB_ > 0.75)
    pc = mx(L(0x211D1A)[None] * sd, L(0x54483A)[None] * sd, (0.075 + 0.26 * n + 0.17 * sat((n_ - 0.5) / 0.2)) * (0.45 + 0.55 * face))
    col = np.where(pad[:, None], pc, col)
    col = np.where(frm[:, None], mx(L(0x3A3630)[None] * sd, L(0x575045)[None] * sd, 0.55 * sat((n - 0.42) / 0.2)), col)
    col = np.where(pin[:, None], mx(L(0x35312C)[None] * sd, L(0x4B4237)[None] * sd, 0.55 * sat((n - 0.44) / 0.2)), col)
    col = np.where(blt[:, None], L(0x1F1B17)[None] * sd, col)
    # kuytuda kurumuş toprak, alt kolda çamur
    col = mx(col, L(0x433A2F)[None] * sd, 0.38 * sat((0.80 - aos) / 0.4) * sat((n - 0.35) / 0.3) * ~blt)
    col = mx(col, L(0x383128)[None] * sd, 0.38 * lo * sat((m_ - 0.38) / 0.2))
    col = col * (1 - 0.35 * sat((0.55 - ao) / 0.4))[:, None]
    # parlamış çelik: kenarlarda ince çizgi, kılavuz dişlerinin yanı, pim uçları
    horn = tone['stl'][ii] & (np.abs(xr) < 0.03) & (B_ < -0.034)
    w = e * (0.55 + 0.9 * n_) * ~(pad | blt)
    worn = (w > 0.62) | (horn & (n > 0.40))
    half = ~worn & (w > 0.36)
    col = np.where(half[:, None], mx(col, L(0x9A9486)[None] * sd, 0.56), col)
    rubw = pad & (e * (0.5 + 1.0 * n) > 0.45)
    col = np.where(rubw[:, None], mx(col, L(0x7C705E)[None] * sd, 0.50), col)
    en = np.maximum(0.72 + 0.56 * f(px * 7, py * 7, pz * 7, 3), 0.3)
    col = np.where(worn[:, None], L(0x9C9484)[None] * (0.72 + 0.45 * hi)[:, None], col / en[:, None])
    C[ii] = col
    P.cls[ii] = np.where(worn, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    G[ii] += np.where(worn, 0.0, np.where(pad, 0.05, 0.12 * (1 - lo)))

    # ---------------- tekerler
    whl = np.zeros(cov.shape, bool)
    LOW, RR, RAD = (np.zeros(cov.shape, np.float32) for _ in range(3))
    KIND = np.zeros(cov.shape, np.int8)
    cand = cov & ~trk & (np.abs(x) > 1.05) & (np.abs(x) < 1.815) & (y < 1.335) & np.isin(P.cls, [K_.PAINT, K_.RUBBER])
    ci = np.nonzero(cand)
    cx_, cy_, cz_, cny, cnz = np.sign(x[ci]), y[ci], z[ci], ny[ci], nz[ci]
    for s, zc, yc, R, kd in wheels_list():
        sel = np.nonzero((cx_ == s) & (np.abs(cz_ - zc) < R * 1.02) & (np.abs(cy_ - yc) < R * 1.02))[0]
        dz, dy = cz_[sel] - zc, cy_[sel] - yc
        r_ = np.hypot(dz, dy) + 1e-6
        ok = r_ < R * 1.015
        sel, dz, dy, r_ = sel[ok], dz[ok], dy[ok], r_[ok]
        I_ = (ci[0][sel], ci[1][sel])
        whl[I_] = True
        LOW[I_] = sat(0.5 - 0.5 * dy / R)
        RR[I_] = r_ / R
        RAD[I_] = (cnz[sel] * dz + cny[sel] * dy) / r_
        KIND[I_] = {'w': 1, 'i': 1, 'r': 2, 's': 3}[kd]
    ii = np.nonzero(whl)
    px, py, pz = x[ii], y[ii], z[ii]
    low, rr, rad, kind = LOW[ii], RR[ii], RAD[ii], KIND[ii]
    hi, n2, ao, aos, e = P.hi[ii], P.n2[ii], P.AO[ii], P.AOS[ii], conv[ii]
    rub = P.cls[ii] == K_.RUBBER
    out = (np.abs(nx[ii]) > 0.5)
    sd = (0.82 + 0.36 * hi)[:, None]
    n = f(px * 9 + 1.7, py * 9 + 3.9, pz * 9 + 0.3, 3)
    n_ = f(px * 23 + 4.1, py * 23 + 0.9, pz * 23 + 6.2, 2)
    m_ = f(px * 3.9 + 0.4, py * 3.9 + 2.2, pz * 3.9 + 8.2, 3)
    col = C[ii].copy()
    col = mx(col, L(0x343022)[None] * sd, 0.24 + 0.40 * (n - 0.5) + 0.16 * low)
    col = mx(col, L(0x5E533D)[None] * sd, 0.03 + 0.18 * low * sat((n_ - 0.34) / 0.4))
    # çanağın içi: derin gölge ve yapışmış kir, neredeyse siyah zeytin
    dish = (kind == 1) & out & ~rub & (rr > 0.34) & (rr < 0.735)
    col = mx(col, L(0x0F100B)[None] * sd, dish * (0.90 + 0.16 * (n - 0.5)) * sat((0.745 - rr) / 0.10))
    col = mx(col, L(0x0F100B)[None] * sd, 0.60 * ((kind == 2) & out & ~rub & (rr > 0.42) & (rr < 0.78)))
    col = mx(col, L(0x362D20)[None] * sd, 0.36 * sat((low - 0.50) * 1.9) * sat(0.3 + 1.4 * (m_ - 0.46)))
    cav = sat((0.80 - aos) / 0.4)
    col = mx(col, L(0x2A231A)[None] * sd, 0.55 * cav * sat(0.4 + 1.2 * (n - 0.4)))
    # göbek kapağı: boyası temiz, ovulmuş
    hub = (kind == 1) & (rr < 0.245) & out | (kind == 2) & (rr < 0.42) & out
    col = mx(col, (L(0x5A5E48)[None] * 0.8 + L(0x6F6B55)[None] * 0.2) * sd, hub * (0.60 + 0.3 * sat((n - 0.35) / 0.3)))
    # jant dudağı: lastiğin dibinde ovulmuş açık halka
    lip = np.exp(-((rr - np.where(kind == 2, 0.79, 0.795)) / np.where(kind == 2, 0.045, 0.026)) ** 2) * (kind < 3) * out * ~rub
    col = mx(col, L(0x7F765E)[None] * sd, 0.58 * lip * sat((n - 0.34) / 0.22))
    col = mx(col, L(0x766C54)[None] * sd, 0.40 * sat((e * (0.5 + 1.0 * n_) - 0.48) / 0.25) * ~rub * (kind < 3))
    # lastik
    tr = rub & (rad > 0.7)
    tc = mx(L(0x29241E)[None] * sd, L(0x665844)[None] * sd, np.where(tr, 0.24 + 0.46 * (n - 0.35), 0.05 + 0.24 * low * n + 0.14 * sat((n_ - 0.56) / 0.15)))
    tc = mx(tc, L(0x3E3427)[None] * sd, 0.55 * sat((low - 0.62) * 2.6) * sat(0.3 + 1.3 * (m_ - 0.42)))
    col = np.where(rub[:, None], tc, col)
    # arka dişli: çember yüzü kirli çelik, diş kenarı ve yanağı parlak
    ring = (kind == 3) & (rr > 0.765)
    rc = mx(L(0x43442F)[None] * sd, L(0x5F573F)[None] * sd, 0.22 + 0.55 * sat((n - 0.42) / 0.25))
    col = np.where(ring[:, None], rc, col)
    flank = ring & ~out & (rr < 1.0)
    shn = flank & (n_ > 0.36) | ring & out & (e * (0.5 + 1.0 * n_) > 0.45)
    en = np.maximum(0.72 + 0.56 * f(px * 7, py * 7, pz * 7, 3), 0.3)
    col = np.where(shn[:, None], L(0x8F8877)[None] * (0.75 + 0.42 * hi)[:, None], col / en[:, None])
    C[ii] = col
    P.cls[ii] = np.where(shn, K_.STEEL, K_.EARTH).astype(P.cls.dtype)
    G[ii] += np.where(shn, 0.0, np.where(rub, 0.05, 0.13 - 0.10 * sat((low - 0.5) * 2)))
    return trk, whl


def build_base(g):
    hull(g)
    deck(g)
    doghouse(g)
    rear(g)
    lift_rings(g)
    for s in sides(g):
        fender(g)
        boxes(g, right=s < 0)
    louvre_unit(g)
    tow_cable(g)
    headlights(g)
    driver(g)
    ring(g)
    deck_items(g)
    running_gear(g)
