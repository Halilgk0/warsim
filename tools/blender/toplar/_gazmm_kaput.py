# GAZ-MM (gazmm): ön sac: yuvarlak tepeli ön çamurluklar (1932–41 biçimi), çamurluk ile kaput arası iç saclar, basamaklar,
# kelebek kaput (orta menteşe, yanlarda 16'şar panjur, iki mandal), torpido kaputu ve yakıt doldurma kapağı, radyatör kabuğu
# ve teli, iki far ve aralarında kavisli çubuk, korna (sol farın altında), U kesit tampon. Ölçüler b1 çizimi ve g1–g16.
import math
from mathutils import Vector
from toplar_kit import *
import _btr152 as H
import _gazmm_y as Y
from _gazmm_y import CH, DK, LENS_C, lerp1

FEND_C = [(3.39, 0.78), (3.30, 0.90), (3.15, 0.96), (3.00, 0.975), (2.85, 0.965), (2.65, 0.92), (2.45, 0.80), (2.25, 0.66),
          (2.05, 0.555), (1.90, 0.500), (1.80, 0.490)]
X_OUT = 0.88


def fend_y(z):
    zs = [p[0] for p in reversed(FEND_C)]
    ys = [p[1] for p in reversed(FEND_C)]
    return lerp1(zs, ys, z)


def fend_xin(z):
    return lerp1([1.80, 2.45, 3.00, 3.39], [0.64, 0.56, 0.52, 0.48], z)


def fend_rows(n=22):
    """Çamurluk orta çizgisi (z, y) yay boyunca eşit aralıklı."""
    L = [0.0]
    for i in range(1, len(FEND_C)):
        a, b = FEND_C[i - 1], FEND_C[i]
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out = []
    for k in range(n):
        d = L[-1] * k / (n - 1)
        i = 1
        while i < len(L) - 1 and L[i] < d:
            i += 1
        t = (d - L[i - 1]) / (L[i] - L[i - 1])
        a, b = FEND_C[i - 1], FEND_C[i]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def fend_pt(z, yc, u, s):
    xi = fend_xin(z)
    k = max(0.0, (u - 0.55) / 0.45)
    dout = 0.07 * min(1.0, max(0.0, (z - 1.95) / 0.35))
    x = xi + (X_OUT - xi) * (u + 1) / 2 - 0.012 * k * k * (dout / 0.07)
    y = yc - 0.025 * u * u - dout * k * k
    return (s * x, y, z)


US = (-1.0, -0.6, -0.2, 0.2, 0.55, 0.75, 0.9, 1.0)


def hood_w(z):
    return 0.27 + 0.23 * (3.10 - z) / 0.94


def hood_yt(z):
    return 1.31 + 0.01 * (3.10 - z) / 0.94


def hood_rc(z):
    return 0.05 + 0.01 * (3.10 - z) / 0.94


def hood_sect(w, yt, yb, rc, ns=3, nc=4, nt=8):
    """Kaput kesiti: +x alt kenardan üstten −x alt kenara (yan dik, köşe yayı, hafif bombeli üst)."""
    y1 = yt - rc - 0.02
    xc = w - rc
    right = [(w, yb + (y1 - yb) * k / (ns - 1)) for k in range(ns)]
    right += [(xc + rc * math.cos(a), y1 + rc * math.sin(a)) for a in [math.pi / 2 * k / nc for k in range(1, nc + 1)]]
    top = []
    for k in range(1, nt):
        x = xc - 2 * xc * k / nt
        top.append((x, yt - 0.02 * (x / xc) ** 2))
    left = [(-p[0], p[1]) for p in reversed(right)]
    return right + top + left


def cowl_par(z):
    t = (z - 1.866) / (2.16 - 1.866)
    return (0.688 + (0.50 - 0.688) * t, 1.355 + (1.32 - 1.355) * t, 0.50 + (0.60 - 0.50) * t, 0.08 + (0.06 - 0.08) * t)


def hood_hint(p):
    return (p[0], p[1] - 0.95, 0.0)


# ================================================================ çamurluklar, iç saclar, basamaklar
def fenders(g):
    rows = fend_rows(22)
    for s in (1, -1):
        grid = [[fend_pt(z, yc, u, s) for u in US] for (z, yc) in rows]
        Y.sheet(g, grid, lambda p, s=s: (s * 0.2, 1.0, 0.0), t=0.004, lvl=0, edges=(True, True, True, True), edge_lvl=1, liner_lvl=1)
        tube(g, [grid[i][-1] for i in range(len(grid))], 0.009, None, PAINT, n=6, lvl=1)
        # kaput iç sacı (çamurluğun iç kenarından kaputun alt kenarına) ve torpido iç sacı
        ap = []
        for k in range(13):
            z = 2.16 + (3.14 - 2.16) * k / 12
            xi = fend_xin(z)
            ap.append([(s * xi, fend_y(z) - 0.03, z), (s * (min(hood_w(z), hood_w(2.16)) - 0.003) if z <= 3.10 else s * 0.267, 0.77, z)])
        Y.sheet(g, ap, lambda p: (0.0, 1.0, 0.0), t=0.002, lvl=0, edges=(False, False, False, False), liner_lvl=1)
        cp = []
        for k in range(7):
            z = 1.866 + (2.16 - 1.866) * k / 6
            w, yt, yb, rc = cowl_par(z)
            cp.append([(s * fend_xin(z), fend_y(z) - 0.03, z), (s * (w - 0.003), yb + 0.01, z)])
        # 0. düzeyde: uzak görünüşte düşünce kapının önünde çamurlukla torpido arasından yer görünüyordu
        Y.sheet(g, cp, lambda p: (0.0, 1.0, 0.0), t=0.002, lvl=0, edges=(False, False, False, False), liner_lvl=1)
        # basamak: kabartma şeritli sac, alttan üç dirsek
        x0, x1 = (0.66, 0.88) if s > 0 else (-0.88, -0.66)
        Y.plate3(g, [(x0, 0.98), (x1, 0.98), (x1, 1.85), (x0, 1.85)], [], 0.462, 0.486, 'xz', None, PAINT, lvl=0, edge_lvl=1)
        for xx in (0.715, 0.77, 0.825):
            Y.bead(g, (s * xx, 0.486, 1.00), (s * xx, 0.486, 1.83), (0, 1, 0), 0.008, lvl=1)
        for zz in (1.80, 1.40, 1.05):
            # dirsek basamağın altında uzanır, iç kenarından sonra kirişe kalkar (eskiden basamağın içinden üstüne çıkıyordu)
            tube(g, [(s * 0.86, 0.452, zz), (s * 0.645, 0.452, zz), (s * 0.56, 0.52, zz), (s * 0.432, 0.70, zz)], 0.011, CH, PAINT, n=6,
                 lvl=2)


# ================================================================ kaput, torpido, radyatör
def hood(g):
    rows = []
    for k in range(10):
        z = 2.16 + (3.10 - 2.16) * k / 9
        rows.append([(x, y, z) for (x, y) in hood_sect(hood_w(z), hood_yt(z), 0.76, hood_rc(z))])
    Y.sheet(g, rows, hood_hint, t=0.003, lvl=0, edges=(False, False, True, True), liner=False, edge_lvl=1)
    cylp(g, (0.0, 1.324, 2.17), (0.0, 1.314, 3.09), 0.007, None, PAINT, n=8, lvl=1)
    for s in (1, -1):
        for zz in (2.40, 2.90):
            xs = s * (hood_w(zz) + 0.006)
            box(g, (xs, 0.80, zz), (0.012, 0.03, 0.04), None, PAINT, bev=0.002, lvl=1)
            lever(g, (xs + s * 0.006, 0.80, zz), (xs + s * 0.010, 0.85, zz - 0.02), 0.005, knob=None, col=STEEL_C, cls=STEEL, lvl=2)
            H.rust_at((xs, 0.785, zz), 0.008, 0.10)
        louvres(g, s)
    cowl(g)


def louvres(g, s):
    """Yan panjurlar: önü sacla aynı yüzde, arkası 6,5 mm dışarıda yamuk dudak; ağzı (arkaya bakan yüz) kara."""
    ns = Vector((s * 0.9714, 0.0, 0.2377))
    ef = Vector((-s * 0.2377, 0.0, 0.9714))
    y0, y1 = 0.825, 1.095
    slope, dark = [], []
    for k in range(16):
        zl = 2.27 + (2.86 - 2.27) * k / 15
        B = Vector((s * hood_w(zl), 0.0, zl))

        def P(f, h, y):
            q = B + ef * f + ns * h
            return (q.x, y, q.z)
        a0, a1, b0, b1 = P(0.011, 0.0, y0), P(0.011, 0.0, y1), P(-0.011, 0.0065, y1), P(-0.011, 0.0065, y0)
        slope.append(([a0, a1, b1, b0], tuple(ns + ef * 0.6)))
        slope.append(([a1, P(-0.011, 0.0, y1), b1], (0, 1, 0)))
        slope.append(([a0, b0, P(-0.011, 0.0, y0)], (0, -1, 0)))
        dark.append(([P(-0.011, 0.0, y0), b0, b1, P(-0.011, 0.0, y1)], tuple(-ef)))
    H.skin(g, slope, None, PAINT, lvl=1)
    H.skin(g, dark, 0x161714, BLACK, lvl=1)


def cowl(g):
    rows = []
    for k in range(3):
        z = 1.866 + (2.16 - 1.866) * k / 2
        w, yt, yb, rc = cowl_par(z)
        rows.append([(x, y, z) for (x, y) in hood_sect(w, yt, yb, rc)])
    Y.sheet(g, rows, hood_hint, t=0.003, lvl=0, edges=(False, False, True, True), liner=False, edge_lvl=1)
    # yakıt doldurma kapağı (depo torpidonun altında)
    yt = cowl_par(2.02)[1]
    lathe(g, (0.0, yt - 0.006, 2.02), 'y', [(0.0, 0.026), (0.040, 0.026), (0.045, 0.018), (0.045, 0.008), (0.036, 0.0), (0.036, -0.004)],
          None, PAINT, n=16, lvl=1)
    lever(g, (0.0, yt + 0.022, 2.02), (0.03, yt + 0.024, 2.03), 0.004, knob=None, col=None, cls=PAINT, lvl=2)


def radiator(g):
    out = H.fillet([(-0.278, 0.70), (0.278, 0.70), (0.278, 1.36), (-0.278, 1.36)], [0.03, 0.03, 0.07, 0.07])
    Y.plate3(g, out, [rrect(-0.235, 0.76, 0.235, 1.30, 0.03, n=3)], 3.10, 3.14, 'xy', None, PAINT, lvl=0, edge_lvl=0)
    box(g, (0.0, 1.03, 3.035), (0.47, 0.54, 0.07), DK, STEEL, pat=P_PERF, lvl=0)
    with g.lvl(1):
        for k in range(17):
            x = -0.225 + 0.45 * k / 16
            cylp(g, (x, 0.762, 3.118), (x, 1.298, 3.118), 0.0025, None, PAINT, n=4)
        for k in range(13):
            y = 0.775 + 0.51 * k / 12
            cylp(g, (-0.233, y, 3.116), (0.233, y, 3.116), 0.0025, None, PAINT, n=4)
    cyl(g, (0.0, 1.38, 3.12), 0.025, 0.04, 'y', None, PAINT, n=12, lvl=1)
    lathe(g, (0.0, 1.40, 3.12), 'y', [(0.0, 0.016), (0.030, 0.016), (0.038, 0.008), (0.038, 0.0), (0.026, -0.002)], None, PAINT, n=14, lvl=1)
    cyl(g, (0.0, 0.73, 3.1405), 0.02, 0.001, 'z', 0x141412, BLACK, n=10, lvl=1)
    H.rust_at((0.0, 0.76, 3.141), 0.01, 0.06)


def lights(g):
    for s in (1, -1):
        c = (s * 0.385, 1.17, 3.07)
        lathe(g, c, 'z', [(0.0, -0.085), (0.05, -0.08), (0.085, -0.055), (0.10, -0.02), (0.102, 0.0), (0.094, 0.004)], None, PAINT, n=20, lvl=0)
        cyl(g, (c[0], c[1], 3.072), 0.088, 0.004, 'z', LENS_C, GLASS, n=20, lvl=0)
        torus(g, (c[0], c[1], 3.074), 'z', 0.095, 0.006, None, PAINT, n=20, m=5, lvl=1)
        tube(g, [(s * 0.385, 1.075, 3.065), (s * 0.46, 1.00, 3.06), (s * 0.56, 0.955, 3.05)], 0.012, None, PAINT, n=8, lvl=0)
    tube(g, [(0.385, 1.06, 3.07), (0.25, 1.05, 3.17), (0.0, 1.05, 3.19), (-0.25, 1.05, 3.17), (-0.385, 1.06, 3.07)], 0.010, None, PAINT, n=8,
         lvl=0)
    # korna (sol farın altında, çubuğa kelepçeli)
    cyl(g, (0.33, 0.97, 3.165), 0.055, 0.05, 'z', None, PAINT, n=16, lvl=1, bev=0.004)
    cyl(g, (0.33, 0.97, 3.1905), 0.045, 0.002, 'z', 0x1A1B19, BLACK, n=14, lvl=1)
    cylp(g, (0.33, 1.02, 3.16), (0.33, 1.052, 3.113), 0.008, None, PAINT, n=6, lvl=1)


def bumper(g):
    sweep(g, [(0.82, 0.625, 3.51), (-0.82, 0.625, 3.51)], channel(0.08, 0.06, 0.005), None, PAINT, lvl=0)
    for s in (1, -1):
        for xx in (0.38, 0.425):
            H.nut(g, (s * xx, 0.645, 3.54), (0, 0, 1), 0.02, washer=False)
