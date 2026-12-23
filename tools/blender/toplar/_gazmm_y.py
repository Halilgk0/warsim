# GAZ-MM + 72-K (gazmm): ortak ölçüler ve geometri yardımcıları. gazmm.py ve _gazmm_*.py modülleri kullanır.
# Eksenler (m): x yan (+x aracın SOLU), y yukarı, z ileri; köken topun dönüş ekseni (kabin arka duvarının 1,00 m gerisi).
import math
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *
import _btr152 as H

CH = H.CHASSIS            # şasi, akslar, yaylar, motor, egzoz: siyah (GAZ-AA/MM fabrika boyası; plan.md)
DK = H.DARK
CAB_FLOOR = 0x4A4034      # kabin tabanı tahtası (boyasız, yağlı)
ROOF_C = 0x34352F         # tavan ortasındaki suni deri (koyu)
LENS_C = 0x9AA39C         # far camı
MIRROR_C = 0x8A9298
RED_LENS = 0x6E1C16

# Kamyon
R_T, TW, RIM = 0.415, 0.165, 0.254   # 6,50-20 lastik (Za Rulyom 1972), 20 inç jant
WY = 0.41                             # teker merkezi (lastik zemine 5 mm basar)
ZFA, ZRA = 3.00, -0.34                # ön ve arka aks (dingil mesafesi 3,34 m)
XF = 0.72                             # ön tekerler
XRI, XRO = 0.705, 0.915               # arka çift teker: iç ve dış
XRAIL = 0.4025                        # U kirişlerin gövde ortası
YR0, YR1 = 0.64, 0.79                 # kiriş altı ve üstü
ZCAB = 1.00                           # kabin arka duvarı
YBED = 0.95                           # kasa tabanının üstü
ZBF, ZBR = 0.92, -1.70                # kasa tabanının ön ve arka kenarı

# Top (72-K dönen kısmı)
YT = 1.65                             # döner tablanın üstü
PITCH = (0.0, 2.20, 0.28)             # muylu
BY = 0.03                             # namlu ekseni muylunun üstünde
PS = (-0.345, 2.72, -0.66)            # nişangâh mili (lp0): yükseliş nişancısının gözü hizasında (oturak 2,04)

TYRES = []    # (merkez, R, eksen, yan, yarım en): lastik dişi boya kancasında (yazılırken koşucunun P_TYRE'si eksen takaslıydı)
EX_TIP = (0.60, 0.46, 0.33)           # egzoz ucu


# ================================================================ küçük yardımcılar
def lerp1(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if x <= xs[i]:
            t = (x - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + (ys[i] - ys[i - 1]) * t
    return ys[-1]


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
    """İki daireyi saran levha (kol): 2B noktalar."""
    pts = []
    for (c, r) in ((p0, r0), (p1, r1)):
        for k in range(2 * n):
            a = math.pi * k / n
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return hull2(pts)


def area2(poly):
    s = 0.0
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        s += a[0] * b[1] - b[0] * a[1]
    return s / 2


def ring(r, n, a0=0.0, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


AXN = {'zy': (1.0, 0.0, 0.0), 'xy': (0.0, 0.0, 1.0), 'xz': (0.0, 1.0, 0.0)}


def pl3(plane, p, a):
    if plane == 'zy':
        return (a, p[1], p[0])
    if plane == 'xy':
        return (p[0], p[1], a)
    return (p[0], a, p[1])


def plate3(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, lvl=0, pat=None, back=True, edge=True, edge_lvl=None):
    """İnce levha üç ada: ön yüz (a1, +eksen), arka yüz (a0, −eksen), kenar şeritleri. Kapalı ince levha seyreltmede çöküp
    tek yüzü kalıyordu (aa76 dersi)."""
    n = Vector(AXN[plane])
    for (aa, nn, on) in ((a1, n, True), (a0, -n, back)):
        if not on:
            continue
        bm = bmesh.new()
        vm = {}
        H.holed(bm, vm, [pl3(plane, p, aa) for p in outer], [[pl3(plane, p, aa) for p in h] for h in holes], tuple(nn))
        g.put(bm, col, cls, pat, lvl=lvl)
    if not edge:
        return
    polys = []
    for loop, is_outer in [(outer, True)] + [(h, False) for h in holes]:
        m = len(loop)
        right = (area2(loop) > 0) == is_outer
        for i in range(m):
            a, b = loop[i], loop[(i + 1) % m]
            ex, ey = b[0] - a[0], b[1] - a[1]
            d2 = (ey, -ex) if right else (-ey, ex)
            polys.append(([pl3(plane, a, a0), pl3(plane, b, a0), pl3(plane, b, a1), pl3(plane, a, a1)], pl3(plane, d2, 0.0)))
    H.skin(g, polys, col, cls, pat, lvl=lvl if edge_lvl is None else edge_lvl)


def sheet(g, rows, hint_fn, t=0.0, col=None, cls=PAINT, pat=None, lvl=0, edges=(True, True, True, True), liner=True,
          edge_lvl=None, liner_lvl=None, skip=None):
    """Izgara sac: rows[i][j] 3B noktalar. Dış yüzler hint_fn(nokta) yönüne bakar; liner: t kadar içeride ayrı ada iç yüz;
    kenar şeritleri (r0 ilk satır, rN son satır, c0 ilk sütun, cN son sütun) dış ile iç arasında. skip(i, j) doğruysa o hücre
    (dış ve iç yüz) kurulmaz: saca başka parçanın oturduğu delik açılır (deliğin kenar şeridi yok)."""
    R = [[Vector(p) for p in r] for r in rows]
    ni, nj = len(R), len(R[0])
    vn = [[Vector((0, 0, 0)) for _ in range(nj)] for _ in range(ni)]
    quads = []
    for i in range(ni - 1):
        for j in range(nj - 1):
            if skip is not None and skip(i, j):
                continue
            q = [R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]]
            c = (q[0] + q[1] + q[2] + q[3]) / 4
            nrm = (q[2] - q[0]).cross(q[3] - q[1])
            if nrm.length < 1e-12:
                continue
            nrm.normalize()
            h = Vector(hint_fn(tuple(c)))
            if nrm.dot(h) < 0:
                nrm = -nrm
            quads.append(((i, j), nrm))
            for (a, b) in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)):
                vn[a][b] += nrm
    for i in range(ni):
        for j in range(nj):
            if vn[i][j].length > 1e-9:
                vn[i][j].normalize()
    L = [[R[i][j] - vn[i][j] * t for j in range(nj)] for i in range(ni)]

    def quad_pts(P, i, j):
        return [tuple(P[i][j]), tuple(P[i][j + 1]), tuple(P[i + 1][j + 1]), tuple(P[i + 1][j])]
    H.skin(g, [(quad_pts(R, i, j), tuple(nrm)) for ((i, j), nrm) in quads], col, cls, pat, lvl=lvl)
    if t <= 0:
        return
    if liner:
        H.skin(g, [(quad_pts(L, i, j), tuple(-nrm)) for ((i, j), nrm) in quads], col, cls, pat,
               lvl=lvl if liner_lvl is None else liner_lvl)
    polys = []
    r0, rN, c0, cN = edges

    def strip(a, b, nb_a, nb_b):
        pa, pb = R[a[0]][a[1]], R[b[0]][b[1]]
        la, lb = L[a[0]][a[1]], L[b[0]][b[1]]
        mid = (pa + pb) / 2
        nmid = (R[nb_a[0]][nb_a[1]] + R[nb_b[0]][nb_b[1]]) / 2
        polys.append(([tuple(pa), tuple(pb), tuple(lb), tuple(la)], tuple(mid - nmid)))
    if r0:
        for j in range(nj - 1):
            strip((0, j), (0, j + 1), (1, j), (1, j + 1))
    if rN:
        for j in range(nj - 1):
            strip((ni - 1, j), (ni - 1, j + 1), (ni - 2, j), (ni - 2, j + 1))
    if c0:
        for i in range(ni - 1):
            strip((i, 0), (i + 1, 0), (i, 1), (i + 1, 1))
    if cN:
        for i in range(ni - 1):
            strip((i, nj - 1), (i + 1, nj - 1), (i, nj - 2), (i + 1, nj - 2))
    if polys:
        H.skin(g, polys, col, cls, pat, lvl=lvl if edge_lvl is None else edge_lvl)


def quad(g, pts, hint, col=None, cls=PAINT, lvl=0, pat=None):
    H.skin(g, [(pts, hint)], col, cls, pat, lvl=lvl)


def bar(g, p0, p1, w, t, nrm, col=None, cls=PAINT, lvl=None, pat=None, bev=0.0):
    """p0→p1 boyunca lama: en w (nrm'ye dik), kalınlık t (nrm boyunca)."""
    p0, p1 = Vector(p0), Vector(p1)
    e = p1 - p0
    Ln = e.length
    e /= Ln
    n = Vector(nrm)
    n = (n - e * n.dot(e)).normalized()
    b = n.cross(e)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = b[i], n[i], e[i]
    box(g, tuple((p0 + p1) / 2), (w, t, Ln), col, cls, bev=bev, M=M, pat=pat, lvl=lvl)


def bead(g, p0, p1, normal, r=0.008, lvl=1, col=None):
    """Sacın kabartma şeridi: yamuk kesit, uçlarında incelip sacda biter, sacın içindeki yüzü yok."""
    p0, p1, n = Vector(p0), Vector(p1), Vector(normal).normalized()
    d = p1 - p0
    L = d.length
    t = d / L
    k = min(0.03, L * 0.2)
    pts = [tuple(p - n * 0.0005) for p in (p0, p0 + t * k, p1 - t * k, p1)]
    prof = [(-r, 0.0), (r, 0.0), (0.4 * r, 0.65 * r), (-0.4 * r, 0.65 * r)]
    sweep(H.Drop(g, tuple(-n)), pts, prof, col, PAINT, caps=False, lvl=lvl, up=tuple(n), scale=[0.05, 1.0, 1.0, 0.05])


def window_poly(rd, dr, da, th0, n=16):
    """Jant penceresi (kutupsal süper elips): rd merkez yarıçapı, dr yarım yükseklik, da yarım açı."""
    pts = []
    for j in range(n):
        t = 2 * math.pi * j / n
        c, s_ = math.cos(t), math.sin(t)
        a = th0 + da * math.copysign(abs(c) ** 0.55, c)
        r = rd + dr * math.copysign(abs(s_) ** 0.55, s_)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts
