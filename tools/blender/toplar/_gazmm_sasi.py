# GAZ-MM (gazmm): şasi, akslar, yaylar, direksiyon, motor, egzoz, tekerler ve yedek teker. Ölçüler: b1 çizimi (GAZ-AA,
# getoutlines, CC BY 4.0), ru.wiki/cyclowiki (dingil mesafesi 3.340, 6,50-20), müze fotoğrafları (g1–g16). Ford AA
# düzeni: enine ön yaprak yay (ters kavisli, kısa yapraklar üstte), arkada kantilever yaylar, tork borusu ve iki çapraz kol.
import math
import bmesh
from mathutils import Vector
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import CH, R_T, TW, RIM, WY, ZFA, ZRA, XF, XRI, XRO, XRAIL, YR0, YR1


# ================================================================ şasi
def rails(g):
    """İki U kiriş (gövdesi dışta, ağzı içe), altı travers, perçin grupları, arka çeki kancası, tampon ayakları."""
    a, b = 0.0275, 0.075
    yc = (YR0 + YR1) / 2
    for s in (1, -1):
        x = s * XRAIL
        prof = [(-s * a, -b), (-s * a, b), (s * a, b), (s * a, b - 0.006), (-s * (a - 0.005), b - 0.006), (-s * (a - 0.005), -b + 0.006),
                (s * a, -b + 0.006), (s * a, -b)]
        sweep(g, [(x, yc, 3.45), (x, yc, -1.72)], prof, CH, PAINT, lvl=0)
        boxr(g, min(s * 0.375, s * 0.43), max(s * 0.375, s * 0.43), 0.62, 0.70, 3.44, 3.49, CH, PAINT, bev=0.004, lvl=0)
    for (zc, lv) in ((3.00, 0), (1.60, 1), (1.00, 1), (-0.10, 1), (-1.00, 1), (-1.68, 0)):
        boxr(g, -0.376, 0.376, 0.665, 0.765, zc - 0.035, zc + 0.035, CH, PAINT, bev=0.004, lvl=lv)
        for s in (1, -1):
            for yy in (0.675, 0.715, 0.755):
                for dz in (-0.022, 0.022):
                    H.rv(g, (s * 0.43, yy, zc + dz), (s, 0, 0), 0.007, CH, PAINT, lvl=2)
    H.pintle(g, (0.0, 0.66, -1.75))


# ================================================================ ön aks, enine yay, direksiyon
def leaf_x(g, z, yb, half, camber, n, w, th):
    """Enine yaprak yay (Ford): ana yaprak altta, uçları gözlü; kısa yapraklar üstte; ortası travers altında."""
    prof = [(-w / 2, -th / 2 + 0.0006), (w / 2, -th / 2 + 0.0006), (w / 2, th / 2 - 0.0006), (-w / 2, th / 2 - 0.0006)]
    for i in range(n):
        f = 1 - i * 0.85 / (n - 1)
        L = half * f
        pts = []
        for k in range(9):
            xx = L * (-1 + 2 * k / 8)
            pts.append((xx, yb - camber * (xx / half) ** 2 + i * th, z))
        sweep(g, pts, prof, CH, PAINT, lvl=0 if i == 0 else 1)
    ytop = yb + (n - 1) * th + th / 2
    boxr(g, -0.07, 0.07, ytop, 0.665, z - 0.035, z + 0.035, CH, PAINT, bev=0.004, lvl=0)
    for xx in (-0.045, 0.045):
        Y.bar(g, (xx, yb - th / 2 - 0.006, z), (xx, ytop + 0.01, z), 0.012, 0.075, (0, 0, 1), CH, PAINT, lvl=1)
    for s in (1, -1):
        ye = yb - camber + 0.012
        cyl(g, (s * (half + 0.008), ye, z), 0.016, w * 1.05, 'z', CH, PAINT, n=10, lvl=1)
        for dz in (-0.032, 0.032):
            boxr(g, s * (half + 0.008) - 0.012, s * (half + 0.008) + 0.012, 0.408, ye + 0.012, z + dz - 0.004, z + dz + 0.004, CH, PAINT,
                 lvl=1)
        cyl(g, (s * (half + 0.008), 0.424, z), 0.014, 0.075, 'z', CH, PAINT, n=8, lvl=2)


def front_axle(g):
    path = [(0.60, 0.40), (0.50, 0.372), (0.38, 0.338), (0.0, 0.330), (-0.38, 0.338), (-0.50, 0.372), (-0.60, 0.40)]
    sweep(g, [(x, y, ZFA) for (x, y) in path], ibeam(0.07, 0.045, 0.010, 0.012), CH, PAINT, lvl=0)
    leaf_x(g, ZFA, 0.555, 0.52, 0.105, 9, 0.0508, 0.0075)
    for s in (1, -1):
        x = s * 0.60
        cyl(g, (x, 0.405, ZFA), 0.032, 0.11, 'y', CH, PAINT, n=12, lvl=0)
        for yy in (0.345, 0.468):
            cyl(g, (x, yy, ZFA), 0.030, 0.026, 'y', CH, PAINT, n=12, lvl=1)
        cylp(g, (x, WY, ZFA), (s * 0.70, WY, ZFA), 0.035, CH, PAINT, n=12, lvl=1)
        cyl(g, (s * 0.632, WY, ZFA), 0.18, 0.006, 'x', CH, PAINT, n=24, lvl=0)
        cyl(g, (s * 0.6675, WY, ZFA), 0.17, 0.065, 'x', CH, PAINT, n=24, lvl=1)
        grease(g, (x, 0.483, ZFA), (0, 1, 0))
        # bağlantı kolu (alt) ve çapraz kollar (aksın ucundan vites kutusunun altındaki küresel mafsala)
        Y.bar(g, (x, 0.44, ZFA - 0.01), (s * 0.56, 0.44, 2.88), 0.03, 0.016, (0, 1, 0), CH, PAINT, lvl=1)
        sphere(g, (s * 0.56, 0.44, 2.88), 0.02, CH, PAINT, n=10, m=5, lvl=1)
        tube(g, [(s * 0.50, 0.372, 2.96), (s * 0.25, 0.426, 2.53), (0.0, 0.48, 2.10)], 0.016, CH, PAINT, n=8, lvl=1)
        boxr(g, s * 0.50 - 0.025, s * 0.50 + 0.025, 0.345, 0.40, 2.93, 2.98, CH, PAINT, lvl=1)
    cylp(g, (0.56, 0.44, 2.88), (-0.56, 0.44, 2.88), 0.014, CH, PAINT, n=8, lvl=1)
    sphere(g, (0.0, 0.48, 2.10), 0.03, CH, PAINT, n=10, m=5, lvl=1)
    box(g, (0.0, 0.555, 2.10), (0.06, 0.13, 0.05), CH, PAINT, bev=0.006, lvl=1)
    # direksiyon: sol üst kol, uzun rot, pitman kolu, direksiyon kutusu (sol kirişin üstünde, kaportanın içinde), mil
    Y.bar(g, (0.60, 0.468, 2.985), (0.58, 0.50, 2.88), 0.028, 0.016, (1, 0, 0), CH, PAINT, lvl=1)
    tube(g, [(0.58, 0.50, 2.88), (0.515, 0.58, 2.60), (0.45, 0.66, 2.32)], 0.015, CH, PAINT, n=8, lvl=1)
    for p in ((0.58, 0.50, 2.88), (0.45, 0.66, 2.32)):
        sphere(g, p, 0.024, CH, PAINT, n=10, m=5, lvl=1)
    Y.bar(g, (0.45, 0.80, 2.30), (0.45, 0.66, 2.32), 0.03, 0.018, (1, 0, 0), CH, PAINT, lvl=1)
    box(g, (0.40, 0.83, 2.30), (0.09, 0.09, 0.11), CH, PAINT, bev=0.01, lvl=1)
    cyl(g, (0.425, 0.80, 2.30), 0.022, 0.05, 'x', CH, PAINT, n=10, lvl=1)
    cylp(g, (0.40, 0.87, 2.28), (0.385, 1.10, 1.86), 0.022, CH, PAINT, n=10, lvl=1)


# ================================================================ arka aks, kantilever yaylar, tork borusu
def rear_axle(g):
    cylp(g, (-0.80, WY, ZRA), (0.80, WY, ZRA), 0.055, CH, PAINT, n=14, lvl=0)
    sphere(g, (0.0, WY, ZRA), 0.20, CH, PAINT, n=22, m=10, sy=0.95, lvl=0)
    torus(g, (0.0, WY, ZRA - 0.152), 'z', 0.13, 0.012, CH, PAINT, n=24, m=6, lvl=1)
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        H.nut(g, (0.13 * math.cos(a), WY + 0.13 * math.sin(a), ZRA - 0.163), (0, 0, -1), 0.018, col=CH, washer=False)
    cyl(g, (0.0, WY - 0.08, ZRA - 0.175), 0.02, 0.02, 'z', CH, PAINT, n=6, lvl=2)
    g.oil.append(((0.0, WY - 0.10, ZRA - 0.16), 0.12))
    cylp(g, (0.0, 0.43, -0.19), (0.0, 0.55, 1.60), 0.05, CH, PAINT, n=14, lvl=0)
    sphere(g, (0.0, 0.555, 1.63), 0.07, CH, PAINT, n=14, m=7, lvl=1)
    for s in (1, -1):
        tube(g, [(s * 0.55, 0.38, -0.30), (s * 0.06, 0.50, 0.95)], 0.016, CH, PAINT, n=8, lvl=1)
        boxr(g, s * 0.55 - 0.02, s * 0.55 + 0.02, 0.36, 0.42, -0.32, -0.28, CH, PAINT, lvl=1)
        cylp(g, (s * 0.693, WY, ZRA), (s * 0.927, WY, ZRA), 0.10, CH, PAINT, n=20, lvl=0)
        cyl(g, (s * 0.62, WY, ZRA), 0.17, 0.08, 'x', CH, PAINT, n=24, lvl=1)
        cyl(g, (s * 0.577, WY, ZRA), 0.18, 0.006, 'x', CH, PAINT, n=24, lvl=0)
        leaf_rear(g, s)


def leaf_rear(g, s):
    """Kantilever arka yay (Ford AA): ortası kirişin altındaki döner yatakta, ön ucu kirişe askılı, arka ucu aksın üstünde."""
    x = s * 0.43
    w, th, n = 0.0635, 0.008, 8

    def ym(z):
        return -0.3443 * z * z + 0.1906 * z + 0.5882
    prof = [(-w / 2, -th / 2 + 0.0006), (w / 2, -th / 2 + 0.0006), (w / 2, th / 2 - 0.0006), (-w / 2, th / 2 - 0.0006)]
    for i in range(n):
        f = 1 - i * 0.85 / (n - 1)
        za, zb = 0.11 - f * 0.47, 0.11 + f * 0.46
        pts = [(x, ym(z) - i * th, z) for z in [za + (zb - za) * k / 8 for k in range(9)]]
        sweep(g, pts, prof, CH, PAINT, lvl=0 if i == 0 else 1)
    # ön göz ve askı
    cyl(g, (x, 0.594, 0.578), 0.016, w * 1.05, 'x', CH, PAINT, n=10, lvl=1)
    for dx in (-(w / 2 + 0.006), w / 2 + 0.006):
        boxr(g, x + dx - 0.004, x + dx + 0.004, 0.585, 0.645, 0.555, 0.600, CH, PAINT, lvl=1)
    cyl(g, (x, 0.594, 0.578), 0.008, w + 0.03, 'x', CH, PAINT, n=6, lvl=2)
    # döner yatak (z 0,11): kirişe perçinli levha, yatak, kelepçe ve iki U cıvata
    a0, a1 = (0.430, 0.437) if s > 0 else (-0.437, -0.430)
    prism(g, [(0.04, 0.60), (0.18, 0.60), (0.16, 0.71), (0.06, 0.71)], a0, a1, 'zy', CH, PAINT, lvl=1)
    for (zz, yy) in ((0.08, 0.69), (0.14, 0.69), (0.11, 0.655)):
        H.rv(g, (s * 0.437, yy, zz), (s, 0, 0), 0.007, CH, PAINT, lvl=2)
    cyl(g, (x, 0.625, 0.11), 0.03, 0.10, 'x', CH, PAINT, n=12, lvl=1)
    boxr(g, x - 0.04, x + 0.04, 0.536, 0.545, 0.07, 0.15, CH, PAINT, lvl=1)
    for zz in (0.08, 0.14):
        tube(g, [(x - 0.036, 0.612, zz), (x - 0.036, 0.539, zz), (x + 0.036, 0.539, zz), (x + 0.036, 0.612, zz)], 0.006, CH, PAINT, n=6, lvl=2)
    # arka uç: aksın üstünde oturak ve kelepçe
    boxr(g, x - 0.04, x + 0.04, 0.462, 0.471, -0.38, -0.30, CH, PAINT, lvl=1)
    tube(g, [(x - 0.036, 0.49, -0.34), (x - 0.036, 0.348, -0.34), (x + 0.036, 0.348, -0.34), (x + 0.036, 0.49, -0.34)], 0.006, CH, PAINT, n=6,
         lvl=2)


# ================================================================ motor ve vites kutusu (kaportanın içinde; alttan görünür)
def engine(g):
    box(g, (0.0, 0.90, 2.64), (0.34, 0.56, 0.68), CH, PAINT, bev=0.03, lvl=1)
    box(g, (0.0, 0.55, 2.65), (0.30, 0.14, 0.60), CH, PAINT, bev=0.02, lvl=1)
    lathe_seg(g, (0.0, 0.80, 2.30), (0.0, 0.78, 2.05), [(0.0, 0.0), (0.20, 0.0), (0.15, 1.0), (0.0, 1.0)], CH, PAINT, n=16, lvl=1)
    box(g, (0.0, 0.665, 1.85), (0.24, 0.23, 0.40), CH, PAINT, bev=0.02, lvl=1)
    cyl(g, (-0.20, 0.66, 2.20), 0.055, 0.25, 'z', CH, PAINT, n=12, lvl=1)
    g.oil.append(((0.0, 0.50, 2.70), 0.25))
    g.oil.append(((0.0, 0.58, 1.85), 0.16))


def exhaust(g):
    """Egzoz solda: manifolddan aşağı, kirişlerin içinden susturucuya (kabin altı), uç borusu arka tekerin önünde dışa."""
    tube(g, [(0.20, 0.88, 2.60), (0.24, 0.80, 2.52), (0.28, 0.62, 2.40), (0.32, 0.55, 2.20), (0.33, 0.55, 1.36)], 0.026, CH, PAINT, n=10,
         lvl=1)
    cyl(g, (0.33, 0.55, 1.00), 0.075, 0.60, 'z', CH, PAINT, n=16, lvl=0, bev=0.008)
    for zz in (1.30, 0.70):
        cylp(g, (0.33, 0.55, zz), (0.33, 0.55, zz + (0.04 if zz > 1 else -0.04)), 0.03, CH, PAINT, n=10, lvl=1)
    tube(g, [(0.33, 0.55, 0.66), (0.33, 0.53, 0.62), (0.40, 0.46, 0.50), (0.50, 0.45, 0.41), (0.57, 0.455, 0.355), (0.60, 0.46, 0.33)],
         0.024, CH, PAINT, n=10, lvl=0)
    lathe(g, Y.EX_TIP, (0.83, 0.0, -0.56), [(0.022, -0.01), (0.028, 0.012), (0.028, 0.022), (0.021, 0.022), (0.021, 0.0)], CH, PAINT, n=10,
          lvl=1)
    for zz in (1.20, 0.80):
        torus(g, (0.33, 0.55, zz), 'z', 0.078, 0.006, CH, PAINT, n=16, m=4, lvl=2)
        Y.bar(g, (0.35, 0.618, zz), (0.405, 0.646, zz), 0.03, 0.006, (0, 0, 1), CH, PAINT, lvl=2)


# ================================================================ tekerler
def gaz_wheel(g, c, s, mode):
    """6,50-20 arazi lastiği (balıksırtı diş: kertikler pişirmede, omuz tırnakları geometri), pencereli disk jant (5 pencere),
    6 bijon, göbek kapağı. Yerel eksende: merkez 0, mil x; mode front / rear_out (göbekli) / rear_in (göbeksiz, ortası açık) /
    spare. Dış yüz +x·so."""
    hw = TW / 2
    Rc = R_T - 0.010
    spare = mode == 'spare'
    so = -s if mode == 'rear_in' else s

    def rr(f):
        return RIM + f * (Rc - RIM)
    prof = [(RIM + 0.006, -0.78 * hw), (rr(0.20), -0.95 * hw), (rr(0.45), -hw), (rr(0.70), -0.96 * hw), (rr(0.86), -0.86 * hw),
            (rr(0.95), -0.70 * hw), (Rc, -0.52 * hw), (Rc, 0.52 * hw), (rr(0.95), 0.70 * hw), (rr(0.86), 0.86 * hw), (rr(0.70), 0.96 * hw),
            (rr(0.45), hw), (rr(0.20), 0.95 * hw), (RIM + 0.006, 0.78 * hw)]
    # iç yüzü (jantın içinde, gizli) kurulmaz: topuklar jant kenarının arkasında açık kalır
    lathe(g, (0, 0, 0), 'x', prof, RUBBER_C, RUBBER, n=40, lvl=0)
    if not spare:
        halves = {'front': (-1, 1), 'rear_out': (s,), 'rear_in': (-s,)}[mode]
        NL = 22
        secs = [(0.50 * hw, Rc - 0.006, Rc + 0.0055, 1.0), (0.78 * hw, rr(0.905) - 0.006, rr(0.905) + 0.005, 0.95),
                (0.96 * hw, rr(0.70) - 0.006, rr(0.70) + 0.004, 0.80)]
        bm = bmesh.new()
        for k in range(NL):
            for half in halves:
                rg = []
                for (t, rb, rt, wf) in secs:
                    th = 2 * math.pi * (k + 0.725 - 3.0 * t) / NL
                    w = 0.024 / R_T * wf
                    q = []
                    for (r_, sg) in ((rb, -1), (rb, 1), (rt, 1), (rt, -1)):
                        a = th + sg * w
                        q.append(bm.verts.new((half * t, r_ * math.sin(a), r_ * math.cos(a))))
                    rg.append(q)
                for i in range(len(rg) - 1):
                    A, B = rg[i], rg[i + 1]
                    for j in range(1, 4):
                        j2 = (j + 1) % 4
                        bm.faces.new((A[j], A[j2], B[j2], B[j]))
                bm.faces.new(rg[0][::-1])
                bm.faces.new(rg[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, RUBBER_C, RUBBER, lvl=1)
    lathe(g, (0, 0, 0), 'x', [(RIM + 0.020, -0.86 * hw), (RIM + 0.007, -0.82 * hw), (RIM - 0.004, -0.70 * hw), (RIM - 0.006, 0.70 * hw),
                              (RIM + 0.007, 0.82 * hw), (RIM + 0.020, 0.86 * hw)], None, PAINT, n=36, lvl=0)
    td = so * 0.012
    tb = td - so * 0.006

    def P3(p, t):
        return (t, p[0], p[1])
    ring_o = Y.ring(0.25, 40)
    ring_h = Y.ring(0.10 if mode == 'rear_in' else 0.115, 20)
    wins = [Y.window_poly(0.172, 0.038, 0.30, 2 * math.pi * k / 5 + math.pi / 10) for k in range(5)]
    bm = bmesh.new()
    vm = {}
    H.holed(bm, vm, [P3(p, td) for p in ring_o], [[P3(p, td) for p in h] for h in wins] + [[P3(p, td) for p in ring_h]], (so, 0, 0))
    for h in wins:
        n_ = len(h)
        cc = Vector((0, sum(p[0] for p in h) / n_, sum(p[1] for p in h) / n_))
        for j in range(n_):
            a, b = h[j], h[(j + 1) % n_]
            ma = Vector((0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            H.addf(bm, vm, [P3(a, td), P3(b, td), P3(b, tb), P3(a, tb)], tuple((cc - ma).normalized()))
    g.put(bm, None, PAINT, lvl=0)
    bm = bmesh.new()
    vm = {}
    H.holed(bm, vm, [P3(p, tb) for p in ring_o], [[P3(p, tb) for p in h] for h in wins] + [[P3(p, tb) for p in ring_h]], (-so, 0, 0))
    g.put(bm, None, PAINT, lvl=0)
    if mode == 'rear_in':
        return
    ti = td + so * 0.030
    bm = bmesh.new()
    vm = {}
    for k in range(20):
        a0, a1 = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
        q = [(td, 0.115 * math.cos(a0), 0.115 * math.sin(a0)), (td, 0.115 * math.cos(a1), 0.115 * math.sin(a1)),
             (ti, 0.100 * math.cos(a1), 0.100 * math.sin(a1)), (ti, 0.100 * math.cos(a0), 0.100 * math.sin(a0))]
        am = (a0 + a1) / 2
        H.addf(bm, vm, q, (so * 0.6, math.cos(am), math.sin(am)))
    g.put(bm, None, PAINT, lvl=0)
    bm = bmesh.new()
    vm = {}
    H.holed(bm, vm, [P3(p, ti) for p in Y.ring(0.100, 20)], [[P3(p, ti) for p in Y.ring(0.058, 16)]], (so, 0, 0))
    g.put(bm, None, PAINT, lvl=0)
    cyl(g, (ti + so * 0.02, 0, 0), 0.058, 0.04, 'x', None, PAINT, n=16, lvl=0)
    lathe(g, (ti + so * 0.04, 0, 0), (so, 0, 0), [(0.05, 0.0), (0.048, 0.012), (0.036, 0.024), (0.018, 0.030), (0.0, 0.031)], None, PAINT,
          n=14, lvl=1)
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        H.nut(g, (ti, 0.080 * math.sin(a), 0.080 * math.cos(a)), (so, 0, 0), 0.022, col=None, washer=True, lvl=2)


def wheels(g):
    H.RUST_SRC.clear()
    H.WHEELS.clear()
    Y.TYRES.clear()
    for s in (1, -1):
        for (x, z, mode) in ((XF, ZFA, 'front'), (XRI, ZRA, 'rear_in'), (XRO, ZRA, 'rear_out')):
            c = (s * x, WY, z)
            H.WHEELS.append((c, s, 'x'))
            Y.TYRES.append((c, R_T, 'x', s, TW / 2))
            with g.at(Tr(*c)):
                gaz_wheel(g, c, s, mode)
        g.oil.append(((s * 0.94, WY - 0.02, ZRA), 0.07))
        g.oil.append(((s * 0.79, WY - 0.02, ZFA), 0.07))
    # yedek teker: kasanın arka altında, iki taşıyıcı lamanın üstünde yatık (dış yüzü aşağıda)
    c = (0.0, 0.54, -1.28)
    H.WHEELS.append((c, 1, 'y'))
    Y.TYRES.append((c, R_T, 'y', 1, TW / 2))
    with g.at(Tr(*c) @ Rz(-math.pi / 2)):
        gaz_wheel(g, c, 1, 'spare')
    for zz in (-0.95, -1.61):
        Y.bar(g, (-0.45, 0.4495, zz), (0.45, 0.4495, zz), 0.05, 0.016, (0, 1, 0), CH, PAINT, lvl=0)
        for s in (1, -1):
            Y.bar(g, (s * 0.436, 0.442, zz), (s * 0.436, 0.75, zz), 0.045, 0.012, (s, 0, 0), CH, PAINT, lvl=1)
            H.nut(g, (s * 0.443, 0.70, zz), (s, 0, 0), 0.02, col=CH, washer=False)
