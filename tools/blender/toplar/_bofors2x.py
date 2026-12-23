# ABD paletli çift 40 mm uçaksavarlarının ortak parçaları (2026-12-22): M19A1 (m19a1.py) ve M42 (m42.py).
#   - pah sınırı (aa37m.py: 4,5 mm'den küçük pah UV'yi ufalıyor), gizli yüz ayıklama (aa37m.py cull_hidden), kaynak dikişi,
#   - palet: kasnakların teğetlerinden pim çizgisi (üst kolda sin² sarkma), gergi tekerleği yeri pabuç sayısı × adımdan;
#     düzey 0 kuşak, düzey 1 tırnak, kılavuz dişi, pim boğumu, yan oyuk; düzey 2 pim ucu,
#   - yürüyüş takımı: çift lastikli yol tekerleği, dişli (dişler pimlerle aynı evrede), gergi tekerleği, üst makara,
#     amortisör,
#   - 40 mm M2 topunun parçaları: namlu ve konik alev gizleyici (geri teper), geri tepme yayı kovanı, 4'lü tarak.
# Eksen (oyun, m): x yan (+x aracın SOLU), y yukarı, z ileri. Palet yan görünüşü (z, y) düzleminde.
import math
import bmesh
from mathutils import Vector, Matrix
import toplar_kit as _K
from toplar_kit import *

TRACK_C = 0x3E3730     # palet çeliği (boyasız manganlı döküm; paint kancası bu renkten tanır, pas ve yağla koyulaşır)
TRACK_K = PAINT        # boya sınıfı: kenarları aşınıp parlak çeliğe döner (tırnak, kılavuz dişi)
RUBBER_T = 0x232220    # tekerlek lastiği

# ---------------------------------------------------------------- pah sınırı (aa37m.py)
BEV_MIN = 0.0045


def _bev(a, k, i):
    if 'bev' in k:
        if k['bev'] < BEV_MIN:
            k['bev'] = 0.0
    elif len(a) > i and a[i] < BEV_MIN:
        a = a[:i] + (0.0,) + a[i + 1:]
    return a, k


def box(g, *a, **k):
    a, k = _bev(a, k, 4)
    _K.box(g, *a, **k)


def boxr(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.boxr(g, *a, **k)


def cyl(g, *a, **k):
    a, k = _bev(a, k, 8)
    _K.cyl(g, *a, **k)


def cylp(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.cylp(g, *a, **k)


def prism(g, *a, **k):
    a, k = _bev(a, k, 6)
    _K.prism(g, *a, **k)


def plate(g, *a, **k):
    a, k = _bev(a, k, 7)
    _K.plate(g, *a, **k)


def lerp(a, b, t):
    return a + (b - a) * t


def lathe2(g, c, axis, prof, col=None, cls=PAINT, n=24, closed=False, M=None, pat=None, lvl=None, a0=0.0, a1=None,
           drop=(), split=(), ns=1, caps=(True, True)):
    """_K.lathe gibi (yönler kapalı yüzeyde bulunur), ek olarak: drop = atılan profil dilimleri (gizli yüz: lastiğin jant
    içindeki yüzü), split = kendi köşeleriyle ns yaya ayrılan dilimler (düz halka tek UV adası olunca deliği ve köşeleri boş
    kalıyor; yalnız iki yanı keskin kenarlı dilimlerde: gölgelemede iz kalmaz), caps = kısmi dönmede kesitin (baş, son)
    kapakları (komşu yayla bitişen kapak gizlidir)."""
    bm = bmesh.new()
    full = a1 is None
    a1 = 2 * math.pi if full else a1
    cnt = n if full else n + 1
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, t))])
            continue
        rings.append([bm.verts.new((r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n), t)) for k in range(cnt)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
    rows = {}
    steps = n
    for si, (i, j) in enumerate(pairs):
        A, B = rings[i], rings[j]
        if len(A) == 1 and len(B) == 1:
            continue
        m = len(A) if len(A) > 1 else len(B)
        fl = []
        for k in range(steps):
            k2 = (k + 1) % m
            if len(A) == 1:
                fl.append(bm.faces.new((A[0], B[k2], B[k])))
            elif len(B) == 1:
                fl.append(bm.faces.new((A[k], A[k2], B[0])))
            else:
                fl.append(bm.faces.new((A[k], A[k2], B[k2], B[k])))
        rows[si] = fl
    capf = []
    if not full and closed and all(len(r_) > 1 for r_ in rings):
        capf = [bm.faces.new([r_[0] for r_ in rings]), bm.faces.new([r_[-1] for r_ in rings][::-1])]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    E = []
    for si in split:
        if si not in rows:
            continue
        i, j = pairs[si]
        A, B = rings[i], rings[j]
        for R_ in (A, B):
            if len(R_) > 1:
                for k in range(steps):
                    e = bm.edges.get((R_[k], R_[(k + 1) % len(R_)]))
                    if e:
                        E.append(e)
        if len(A) > 1 and len(B) > 1:
            cuts = [round(q * n / ns) for q in (range(ns) if full else range(1, ns))]
            for k in cuts:
                e = bm.edges.get((A[k % len(A)], B[k % len(B)]))
                if e:
                    E.append(e)
    dead = [f for si in drop for f in rows.get(si, ())] + [f for f, keep in zip(capf, caps) if not keep]
    if dead:
        bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
    E = [e for e in set(E) if e.is_valid]
    if E:
        bmesh.ops.split_edges(bm, edges=E)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ _K._axis(axis), verts=bm.verts)
    g.put(bm, col, cls, pat, None, lvl)


# ---------------------------------------------------------------- küçük parçalar
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2, n=6):
    """Altıgen somun / cıvata başı: c yüzeyde, normal dışa. Gövdedekiler boyalı (boyanın altında)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            _K.cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        _K.cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=n, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def weld(g, pts, r=0.006, col=None, lvl=1):
    """Kaynak dikişi: levha birleşiminde yarı gömük tırtıklı boncuk (P_WELD)."""
    tube(g, pts, r, col, PAINT, n=5, caps=False, lvl=lvl, pat=P_WELD)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (gizli taban)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def quad(g, P, out, col=None, cls=PAINT, pat=None, lvl=None):
    """Tek yüzlü çokgen: out yönüne bakar."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(tuple(p)) for p in P])
    f.normal_update()
    if f.normal.dot(Vector(out)) < 0:
        f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def surf(g, rows, col=None, cls=PAINT, pat=None, lvl=None, closed_u=False, out=None):
    """Izgara yüzey rows[i][j]; out: işlev (merkez → dış yön) ya da sabit yön."""
    bm = bmesh.new()
    V_ = [[bm.verts.new(tuple(p)) for p in r] for r in rows]
    m = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(m if closed_u else m - 1):
            j2 = (j + 1) % m
            try:
                bm.faces.new((V_[i][j], V_[i][j2], V_[i + 1][j2], V_[i + 1][j]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    if out is not None:
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median()
            d = out(c) if callable(out) else Vector(out)
            if f.normal.dot(d) < 0:
                f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None, icol=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + iç astar iki ayrı ada."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(quads, c_):
        bm = bmesh.new()
        for ps, out in quads:
            f = bm.faces.new([bm.verts.new(p) for p in ps])
            f.normal_update()
            if f.normal.dot(Vector(out)) < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, c_, cls, pat, lvl=lvl)

    def sides(a0, a1, b0, b1, ya, yb_, s):
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1) + rim, col)
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1), icol if icol is not None else col)


def tag1(g, c, normal, up, w, h, col=0xA8AAA6, cls=BRIGHT):
    """Künye levhası düzey 1, köşe perçinleri düzey 2."""
    tag(g, c, normal, up, w, h, col=col, cls=cls, rivets=False, lvl=1)
    with g.at(basis(c, normal, up)), g.lvl(2):
        for sx in (-1, 1):
            for sy in (-1, 1):
                rv(g, (sx * (w / 2 - 0.008), sy * (h / 2 - 0.008), 0.003), (0, 0, 1), 0.0035, col, cls)


def fillet(poly, radii, n=6):
    """Çokgen köşelerini yuvarlar; radii köşe başına yarıçap (0: keskin)."""
    out = []
    N = len(poly)
    for i in range(N):
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        P = Vector(poly[i])
        if not r:
            out.append((P.x, P.y))
            continue
        u1 = (Vector(poly[i - 1]) - P).normalized()
        u2 = (Vector(poly[(i + 1) % N]) - P).normalized()
        ang = u1.angle(u2)
        T1 = P + u1 * (r / math.tan(ang / 2))
        C = P + (u1 + u2).normalized() * (r / math.sin(ang / 2))
        a1 = math.atan2(T1.y - C.y, T1.x - C.x)
        T2 = P + u2 * (r / math.tan(ang / 2))
        da = (math.atan2(T2.y - C.y, T2.x - C.x) - a1 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            a = a1 + da * k / n
            out.append((C.x + r * math.cos(a), C.y + r * math.sin(a)))
    return out


def loft(g, sections, col=None, cls=PAINT, pat=None, lvl=None, caps=True):
    """Kesitlerden kapalı gövde: sections [(z, [(x, y), ...])], hepsinde aynı köşe sayısı ve sırası."""
    bm = bmesh.new()
    rings = [[bm.verts.new((p[0], p[1], z)) for p in poly] for z, poly in sections]
    n = len(rings[0])
    for A, B in zip(rings[:-1], rings[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            try:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
            except ValueError:
                pass
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar (aa37m.py): (a) aynı parçada ters normalli ve aynı düzlemdeki daha büyük yüz(ler)in içinde kalan
    yüz; (b) temelde yere bakan, yerdeki yüz. Döndürür: atılan yüz sayısı."""
    import numpy as np
    V = np.array(g.V, np.float64)
    nF = len(g.F)
    N, C, A = np.zeros((nF, 3)), np.zeros((nF, 3)), np.zeros(nF)
    sizes = np.array([len(f) for f in g.F])
    for k in np.unique(sizes):
        idx = np.nonzero(sizes == k)[0]
        P = V[np.array([g.F[i] for i in idx])]
        n = np.zeros((len(idx), 3))
        for t in range(1, k - 1):
            n += np.cross(P[:, t] - P[:, 0], P[:, t + 1] - P[:, 0])
        a = np.linalg.norm(n, axis=1) / 2
        N[idx] = n / np.maximum(2 * a, 1e-12)[:, None]
        A[idx] = a
        C[idx] = P.mean(1)
    Dp = np.einsum('ij,ij->i', N, C)
    part = g.fpart
    q = lambda v: int(round(v * 40))  # noqa: E731
    buckets = {}
    for i in np.nonzero(A > 1e-10)[0]:
        buckets.setdefault((part[i], q(N[i, 0]), q(N[i, 1]), q(N[i, 2]), int(math.floor(Dp[i] / tol))), []).append(i)

    def inside(x, y, poly):
        wn, m = 0, len(poly)
        for k in range(m):
            x0, y0 = poly[k]
            x1, y1 = poly[(k + 1) % m]
            cr = (x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)
            if y0 <= y:
                if y1 > y and cr > 0:
                    wn += 1
            elif y1 <= y and cr < 0:
                wn -= 1
        return wn != 0

    base_id = g.parts.index('base')
    dead = np.zeros(nF, bool)
    for i in np.nonzero(A > 1e-10)[0]:
        n = N[i]
        if part[i] == base_id and n[1] < -0.99 and V[list(g.F[i]), 1].max() < ground:
            dead[i] = True
            continue
        fd = -Dp[i]
        key = (part[i], q(-n[0]), q(-n[1]), q(-n[2]))
        kb = int(math.floor(fd / tol))
        cands = [j for b in (kb - 1, kb, kb + 1) for j in buckets.get(key + (b,), ())
                 if abs(Dp[j] - fd) < tol and N[j] @ n < -0.9995 and A[j] > A[i] * 1.02]
        if not cands:
            continue
        ax = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
        u = np.cross(n, ax)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        P = V[list(g.F[i])]
        ctr = P.mean(0)
        pts = [ctr] + [ctr + (p - ctr) * 0.97 for p in P]
        polys = [[(V[k] @ u, V[k] @ v) for k in g.F[j]] for j in cands]
        if all(any(inside(p @ u, p @ v, poly) for poly in polys) for p in pts):
            dead[i] = True
    keep = ~dead
    for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
        if not hasattr(g, nm):
            continue
        L = getattr(g, nm)
        setattr(g, nm, [x for x, k in zip(L, keep) if k])
    return int(dead.sum())


# ---------------------------------------------------------------- palet
def _tan(c1, r1, c2, r2):
    """İki çemberin dış teğeti (döngü saat yönünün tersine sarılır: c1'den c2'ye giderken dış yan sağda)."""
    d = c2 - c1
    L = d.length
    dh = d / L
    s = max(-1.0, min(1.0, (r1 - r2) / L))
    cp = math.sqrt(1 - s * s)
    right = Vector((dh.y, -dh.x))
    n = right * cp + dh * s
    return c1 + n * r1, c2 + n * r2


def track_loop(nodes, step=0.01):
    """Pim çizgisi (z, y) kapalı çokgen: nodes [((z, y), r, sarkma)] saat yönünün tersine (altta öne, üstte arkaya);
    sarkma bu düğümden sonrakine açıklığın ortasındaki çökme (sin²: uçlarda teğet)."""
    n = len(nodes)
    N_ = [(Vector(c), r, s) for (c, r, s) in nodes]
    tans = [_tan(N_[i][0], N_[i][1], N_[(i + 1) % n][0], N_[(i + 1) % n][1]) for i in range(n)]
    pts = []
    for i in range(n):
        c, r, sag = N_[i]
        pin, pout = tans[i - 1][1], tans[i][0]
        a0 = math.atan2(pin.y - c.y, pin.x - c.x)
        a1 = math.atan2(pout.y - c.y, pout.x - c.x)
        da = (a1 - a0) % (2 * math.pi)
        if da > 1.5 * math.pi:
            # içbükey düğüm (komşularının teğet çizgisinin altında kalan taşıyıcı makara): palet üstünden geçer, sarılmaz
            da = 0.0
        m = max(1, int(da * r / step))
        for k in range(m):
            a = a0 + da * k / m
            pts.append(Vector((c.x + r * math.cos(a), c.y + r * math.sin(a))))
        q0, q1 = tans[i]
        L = (q1 - q0).length
        m = max(1, int(L / step))
        for k in range(m):
            t = k / m
            p = q0.lerp(q1, t)
            p.y -= sag * math.sin(math.pi * t) ** 2
            pts.append(p)
    return pts


def loop_len(pts):
    return sum((pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts)))


def resample(pts, N, phase=0.0):
    """Kapalı çokgende N eşit yay aralıklı nokta (phase: ilk noktanın adım oranı)."""
    seg = [(pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts))]
    step = sum(seg) / N
    out = []
    i, acc = 0, 0.0
    for k in range(N):
        s = (k + phase) * step
        while acc + seg[i] < s and i < len(pts) - 1:
            acc += seg[i]
            i += 1
        t = (s - acc) / seg[i] if seg[i] > 1e-9 else 0.0
        out.append(pts[i].lerp(pts[(i + 1) % len(pts)], min(1.0, max(0.0, t))))
    return out


def fit_loop(make, n_shoes, pitch, z0, span=0.4):
    """Gergi tekerleğinin z'sini, döngü boyu n_shoes × pitch olacak biçimde bulur (ikiye bölme). make(z) → düğümler.
    Döndürür (z, düğümler, pim çizgisi noktaları)."""
    target = n_shoes * pitch
    f = lambda z: loop_len(track_loop(make(z), 0.02)) - target  # noqa: E731
    lo, hi = z0 - span, z0 + span
    flo = f(lo)
    for _ in range(36):
        m = (lo + hi) / 2
        fm = f(m)
        if (fm > 0) == (flo > 0):
            lo, flo = m, fm
        else:
            hi = m
    z = (lo + hi) / 2
    nodes = make(z)
    return z, nodes, track_loop(nodes)


class TrackSpec:
    """Pabuç ölçüleri: adım, en, iç (pim çizgisinin içinde ein) ve dış (eout) kalınlık, tırnak (yük., taban, tepe),
    kılavuz dişi (yük., en, taban boyu, tepe boyu), pim boğumu yarıçapı, yan oyuk."""

    def __init__(self, pitch=0.1397, width=0.406, ein=0.022, eout=0.018, grouser=(0.022, 0.048, 0.026),
                 guide=(0.075, 0.044, 0.105, 0.05), knuckle=0.02, oval=True, col=TRACK_C, pads=None):
        self.pitch, self.width, self.ein, self.eout = pitch, width, ein, eout
        self.grouser, self.guide, self.knuckle, self.oval, self.col = grouser, guide, knuckle, oval, col
        # pads: (yükseklik, taban boyu oranı, yüz boyu oranı, ortadaki çelik şeridin yarı eni) → tırnak yerine iki sökülebilir
        # lastik yastık (M41/M42 T91E3: tek pimli çelik palet, cıvatalı lastik yastıklar)
        self.pads = pads


OVAL_C = 0x1E1C1A
PAD_C = 0x2B2926       # palet yastığı lastiği (aşınmış, tozlu: tekerlek lastiğinden biraz açık)


def _pads(g, spec, L):
    """T91E3 lastik yastıkları: ortadaki çelik şeridin iki yanında birer yastık, kenarları pahlı (yüzü dar), ortasında cıvata
    başı oyuğu (düzey 2). Yastığın altı kuşağın içinde kalır (atılır)."""
    ph, fb, ft, cw = spec.pads
    W, e = spec.width, spec.eout
    for (x0, x1) in ((-W / 2 + 0.008, -cw), (cw, W / 2 - 0.008)):
        b0, b1 = -L * fb / 2, L * fb / 2
        t0, t1 = -L * ft / 2, L * ft / 2
        hexa(Drop(g, (0, 0, -1)), [(x0, b0, e - 0.002), (x1, b0, e - 0.002), (x1, b1, e - 0.002), (x0, b1, e - 0.002),
                                   (x0 + 0.007, t0, e + ph), (x1 - 0.007, t0, e + ph), (x1 - 0.007, t1, e + ph), (x0 + 0.007, t1, e + ph)],
             PAD_C, RUBBER)
        with g.lvl(2):
            xm = (x0 + x1) / 2
            quad(g, [(xm + 0.016 * math.cos(2 * math.pi * k / 6), 0.016 * math.sin(2 * math.pi * k / 6), e + ph + 0.0008) for k in range(6)],
                 (0, 0, 1), OVAL_C, BLACK)


def _shoe(g, spec, L, side, outer_pin=True, lvl_detail=1, knuckle=True):
    """Tek pabuç (yerel: x enine, y boyuna (pimden pime, -L/2..L/2), z dışa; pim çizgisi z=0). Kuşağın içinde kalan yüzler
    (tırnak tabanı, kılavuz dişinin tepesi, pim ucunun iç kapağı) eklenmez: her biri UV'de ayrı ada ve pay alıyordu.
    knuckle: pim boğumu (yalnız tek başına duran yedek pabuçta görünür; palette kuşağın içinde kalıyor)."""
    W, col, cls = spec.width, spec.col, TRACK_K
    gh, gb, gt = spec.grouser
    with g.lvl(lvl_detail):
        if spec.pads:
            _pads(g, spec, L)
        # tırnak: dış yüzde enine çubuk (ortada hafif kesik: çamur kanalı)
        for (x0, x1) in (() if spec.pads else ((-W / 2 + 0.012, -0.012), (0.012, W / 2 - 0.012))):
            hexa(Drop(g, (0, 0, -1)), [(x0, -gb / 2, spec.eout - 0.002), (x1, -gb / 2, spec.eout - 0.002), (x1, gb / 2, spec.eout - 0.002),
                                       (x0, gb / 2, spec.eout - 0.002), (x0, -gt / 2, spec.eout + gh), (x1, -gt / 2, spec.eout + gh),
                                       (x1, gt / 2, spec.eout + gh), (x0, gt / 2, spec.eout + gh)], col, cls)
        # kılavuz dişi: iç yüzde ortada, uca doğru daralan
        hh, hw, hb, ht = spec.guide
        z0, z1 = -spec.ein + 0.002, -spec.ein - hh
        hexa(Drop(g, (0, 0, 1)), [(-hw / 2, -hb / 2, z0), (hw / 2, -hb / 2, z0), (hw / 2, hb / 2, z0), (-hw / 2, hb / 2, z0),
                                  (-hw * 0.36, -ht / 2, z1), (hw * 0.36, -ht / 2, z1), (hw * 0.36, ht / 2, z1), (-hw * 0.36, ht / 2, z1)], col, cls)
        # pim boğumu (tek pimli palet: pabucun iki ucu pim gözü)
        if knuckle:
            _K.cylp(g, (-W / 2 + 0.003, L / 2, 0), (W / 2 - 0.003, L / 2, 0), spec.knuckle, col, cls, n=6)
        # yan oyuklar (döküm pabucun yan yüzünde)
        if spec.oval:
            for sx in (-1, 1):
                xo = sx * (W / 2 + 0.0008)
                pts = [(xo, 0.034 * math.cos(2 * math.pi * k / 8), -0.002 + 0.0075 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
                quad(g, pts, (sx, 0, 0), OVAL_C, BLACK)
    if outer_pin:
        with g.lvl(2):
            _K.cylp(Drop(g, (-side, 0, 0)), (side * (W / 2 - 0.001), L / 2, 0), (side * (W / 2 + 0.011), L / 2, 0), 0.0125, STEEL_C, STEEL, n=6)


def track(g, xc, side, pins, spec):
    """Palet: pins (z, y) pim noktaları (kapalı, saat yönünün tersine), xc paletin ortası, side dış yan (+1 sol, -1 sağ).
    Düzey 0: kuşak; 1: tırnak, kılavuz dişi, boğum, yan oyuk; 2: pim ucu."""
    W = spec.width
    n = len(pins)
    bm = bmesh.new()
    ch = 0.012
    sec = [(-W / 2 + ch, spec.eout), (W / 2 - ch, spec.eout), (W / 2, spec.eout - ch * 0.6), (W / 2, -spec.ein), (-W / 2, -spec.ein),
           (-W / 2, spec.eout - ch * 0.6)]
    rings = []
    for i in range(n):
        p = pins[i]
        u = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        nn = Vector((u.y, -u.x))
        rings.append([bm.verts.new((xc + a, p.y + b * nn.y, p.x + b * nn.x)) for (a, b) in sec])
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(len(sec)):
            k2 = (k + 1) % len(sec)
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    # kuşak 8 parçaya ayrılır (köşeler ayrı, görünüş aynı): yan yüzü tek parça olunca UV'de içi boş 4,8 m'lik halka adası oluyordu
    E = []
    for i in [round(q * n / 8) for q in range(8)]:
        for k in range(len(sec)):
            e = bm.edges.get((rings[i][k], rings[i][(k + 1) % len(sec)]))
            if e:
                E.append(e)
    bmesh.ops.split_edges(bm, edges=E)
    g.put(bm, spec.col, TRACK_K)
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        u = p1 - p0
        L = u.length
        u.normalize()
        nn = Vector((u.y, -u.x))
        c = (p0 + p1) / 2
        M = Matrix.Identity(4)
        X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
        for r_ in range(3):
            M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
        with g.at(Tr(xc, c.y, c.x) @ M):
            _shoe(g, spec, L, side, knuckle=False)


def spare_shoe(g, M, spec, side=1, lvl=1):
    """Yedek pabuç (gövdeye bağlı): M pabuç çerçevesi (x enine, y boyuna, z dış yüz)."""
    W, L = spec.width, spec.pitch
    with g.at(M), g.lvl(lvl):
        box(g, (0, 0, (spec.eout - spec.ein) / 2), (W, L - 0.012, spec.ein + spec.eout), spec.col, TRACK_K, bev=0.005)
        _shoe(g, spec, L - 0.012, side, outer_pin=True, lvl_detail=lvl)
        _K.cylp(g, (-W / 2 + 0.003, -(L - 0.012) / 2, 0), (W / 2 - 0.003, -(L - 0.012) / 2, 0), spec.knuckle, spec.col, TRACK_K, n=6)


def sprocket_phase(pins, c, R):
    """Dişliye sarılan bir pimin açısı (diş dipleri pimlere gelir)."""
    c = Vector(c)
    best = None
    for p in pins:
        d = (p - c).length
        if abs(d - R) < 0.012:
            a = math.atan2(p.y - c.y, p.x - c.x)
            if best is None or abs(math.sin(a)) < abs(math.sin(best)):
                best = a
    return best or 0.0


# ---------------------------------------------------------------- yürüyüş takımı (mil x ekseninde; side dış yan)
def tyre(g, c, side, R, w, r_in, col=RUBBER_T, n=28, lvl=None):
    """Dolu lastik bandaj (yuvarlak omuzlu, dişsiz: tank tekerleği), mili x."""
    t = w / 2
    prof = [(r_in, -t), (R - 0.02, -t), (R - 0.004, -t * 0.72), (R, -t * 0.3), (R, t * 0.3), (R - 0.004, t * 0.72), (R - 0.02, t), (r_in, t)]
    # jantın içindeki yüz atılır; yan yüzler (düz halka) yaylara bölünür: UV'de içi boş halka adası olmasın.
    # Düzey 0'da (uzak görünüş) yalnız sırt ve dış yanak; omuzlar ve iç yanak düzey 1 (uzak görünüşün üçgen payı gövdeye kalsın)
    if lvl is None:
        lathe2(g, c, (side, 0, 0), prof, col, RUBBER, n=n, closed=True, drop=(0, 1, 2, 4, 5, 7), split=(6,), ns=_ns(n))
        lathe2(g, c, (side, 0, 0), prof, col, RUBBER, n=n, closed=True, lvl=1, drop=(3, 6, 7), split=(0,), ns=_ns(n))
    else:
        lathe2(g, c, (side, 0, 0), prof, col, RUBBER, n=n, closed=True, lvl=lvl, drop=(7,), split=(0, 6), ns=_ns(n))


def _ns(n):
    return next((d for d in (7, 6, 5, 4) if n % d == 0), 4)


def disc(g, c, side, r_rim, w, hub_r, dish=0.035, col=None, n=28, lvl=None):
    """Pres sac tekerlek diski ve jant: side yönü dış yüz; dışa bombeli çanak, göbek levhası (somunlar) düz."""
    t = w / 2
    prof = [(r_rim, -t * 0.9), (r_rim, t * 0.9), (r_rim - 0.016, t * 0.94), (r_rim - 0.03, t * 0.62), (hub_r + 0.055, t * 0.62 + dish * 0.2),
            (hub_r + 0.04, t * 0.62 + dish), (0.0, t * 0.62 + dish)]
    # jant bandı lastiğin içinde kalır (atılır); düz çanak halkası yaylara bölünür (iki yanı keskin kenar).
    # Düzey 0'da yalnız düz çanak ve göbek levhası; jant dudağı ve çanak kenarları düzey 1
    if lvl is None:
        lathe2(g, c, (side, 0, 0), prof, col, PAINT, n=n, drop=(0, 1, 2, 4), split=(3,), ns=_ns(n))
        lathe2(g, c, (side, 0, 0), prof, col, PAINT, n=n, lvl=1, drop=(0, 3, 5))
    else:
        lathe2(g, c, (side, 0, 0), prof, col, PAINT, n=n, lvl=lvl, drop=(0,), split=(3,), ns=_ns(n))


def road_wheel(g, xc, z, y, side, R=0.324, w=0.115, gap=0.07, nuts=12, col=None, n=28, inner_lvl=1):
    """Çift lastikli yol tekerleği (M24 tipi pres sac): iki lastik ve jant, dışta bombeli disk, göbek kapağı ve 12 somun.
    İç yarı düzey inner_lvl (uzakta görünmez)."""
    r_in = R - 0.058
    t = w / 2
    for s in (-1, 1):
        x = xc + s * (gap / 2 + w / 2)
        lv = None if s == side else inner_lvl
        tyre(g, (x, y, z), s, R, w, r_in + 0.004, n=n, lvl=lv)
        disc(g, (x, y, z), s, r_in + 0.006, w, 0.1, col=col, n=n, lvl=lv)
    # dış göbek: rulman kapağı ve somunlar (dış diskin tepesinde)
    xo = xc + side * (gap / 2 + w / 2 + t * 0.62 + 0.035)
    lathe(g, (xo, y, z), (side, 0, 0), [(0.075, -0.012), (0.075, 0.004), (0.068, 0.012), (0.05, 0.018), (0.046, 0.04), (0.04, 0.046), (0.0, 0.048)],
          col, PAINT, n=16, lvl=1)
    with g.lvl(2):
        for j in range(nuts):
            a = 2 * math.pi * (j + 0.5) / nuts
            nut(g, (xo - side * 0.003, y + 0.112 * math.sin(a), z + 0.112 * math.cos(a)), (side, 0, 0), 0.026, col=col)
        grease(g, (xo + side * 0.048, y, z), (side, 0, 0), 0.008)
    # göbek: iki yarı arasında mil gövdesi (kılavuz dişinin üstünde)
    _K.cyl(g, (xc, y, z), 0.095, gap + 0.02, 'x', col, PAINT, n=16, lvl=1, caps=False)


def sprocket(g, xc, z, y, side, phase, n_teeth=13, r_pitch=0.2919, ring_w=0.028, ring_dx=0.094, hub_to=None, col=None):
    """Çift dişli çember (palet merkezinin iki yanında) ve bombeli göbek; dişler iki pimin arasına gelir."""
    phi = 2 * math.pi / n_teeth
    r_root, r_tip, r_in = r_pitch - 0.026, r_pitch + 0.042, r_pitch - 0.095
    outline = []
    for k in range(n_teeth):
        ac = phase + phi * (k + 0.5)
        for (rr, da) in ((r_root, -0.5), (r_root + 0.006, -0.38), (r_pitch + 0.004, -0.27), (r_tip - 0.006, -0.15), (r_tip, -0.09),
                         (r_tip, 0.09), (r_tip - 0.006, 0.15), (r_pitch + 0.004, 0.27), (r_root + 0.006, 0.38)):
            a = ac + da * phi
            outline.append((z + rr * math.cos(a), y + rr * math.sin(a)))
    hole = circle(z, y, r_in, 28)
    for s in (-1, 1):
        x = xc + s * ring_dx
        with g.lvl(0 if s == side else 1):
            plate(g, outline, [hole[::-1]], x - ring_w / 2, x + ring_w / 2, 'zy', col, PAINT, bev=0.0)
        # çemberi göbeğe bağlayan bombeli flanş (çember iç kenarına cıvatalı)
        lathe(g, (x, y, z), (s, 0, 0), [(r_in + 0.03, -ring_w / 2 - 0.004), (r_in + 0.03, -ring_w / 2 + 0.002), (r_in - 0.005, -0.004),
                                        (0.13, -0.03), (0.13, -0.045), (r_in - 0.02, -0.024), (r_in + 0.012, -ring_w / 2 - 0.012)],
              col, PAINT, n=28, closed=True, lvl=1)
        with g.lvl(2):
            if s == side:
                nut_ring(g, (x + s * ring_w / 2, y, z), (s, 0, 0), r_in + 0.016, 13, 0.024, col=col, a0=phase + phi * 0.5)
    hin = hub_to if hub_to is not None else xc - side * 0.17
    x0, x1 = sorted((hin, xc + side * 0.05))
    _K.cyl(g, ((x0 + x1) / 2, y, z), 0.14, x1 - x0, 'x', col, PAINT, n=20)
    xo = xc + side * (ring_dx + ring_w / 2)
    lathe(g, (xo - side * 0.02, y, z), (side, 0, 0), [(0.13, 0.0), (0.13, 0.02), (0.11, 0.035), (0.075, 0.045), (0.07, 0.065), (0.0, 0.068)],
          col, PAINT, n=20, lvl=1)
    with g.lvl(2):
        nut_ring(g, (xo + side * 0.015, y, z), (side, 0, 0), 0.095, 12, 0.022, col=col)


def roller(g, xc, z, y, side, R=0.115, w=0.075, gap=0.07, col=None):
    """Çift lastikli üst taşıyıcı makara, dış kapak (hepsi düzey 1: uzakta paletin üst kolu yeter)."""
    with g.lvl(1):
        _roller(g, xc, z, y, side, R, w, gap, col)


def _roller(g, xc, z, y, side, R, w, gap, col):
    for s in (-1, 1):
        x = xc + s * (gap / 2 + w / 2)
        lv = None if s == side else 1
        tyre(g, (x, y, z), s, R, w, R - 0.032, n=20, lvl=lv)
        lathe2(g, (x, y, z), (s, 0, 0), [(R - 0.03, -w * 0.45), (R - 0.03, w * 0.45), (R - 0.042, w * 0.5), (0.05, w * 0.5 + 0.012),
                                          (0.0, w * 0.5 + 0.012)], col, PAINT, n=20, lvl=lv, drop=(0,))
    _K.cyl(g, (xc, y, z), 0.05, gap + 0.01, 'x', col, PAINT, n=12, caps=False, lvl=1)
    xo = xc + side * (gap / 2 + w + 0.012)
    lathe(g, (xo, y, z), (side, 0, 0), [(0.045, -0.004), (0.045, 0.012), (0.032, 0.026), (0.0, 0.028)], col, PAINT, n=12)


def strut_static(g, A, B, r0, col=None, eye=0.032, lvl=None, split=0.5, n=12):
    """Sabit amortisör (çift etkili, uçak tipi): A'da gövde, B'de toz borusu; iki uçta göz ve pim (x yönünde)."""
    A, B = Vector(A), Vector(B)
    u = (B - A).normalized()
    L = (B - A).length
    M = A + u * (L * split)
    _K.cylp(g, A + u * eye * 0.8, M + u * 0.03, r0, col, PAINT, n=n, lvl=lvl)
    _K.cylp(g, M - u * 0.05, B - u * eye * 0.8, r0 * 1.15, col, PAINT, n=n, lvl=lvl)
    for P in (A, B):
        _K.cyl(g, tuple(P), eye, 0.045, 'x', col, PAINT, n=12, lvl=lvl)
        _K.cyl(g, tuple(P), eye * 0.42, 0.075, 'x', STEEL_C, STEEL, n=8, lvl=2)


# ---------------------------------------------------------------- 40 mm M2 topu (yerel: namlu ekseni x, y; z ileri)
BORE_R = 0.020


def barrel(g, x, y, z0=0.06, z_mz=2.35, col=0x2E3134, cls=STEEL):
    """Namlu (geri tepen): kökte kalın, ağza doğru incelen; M2 tipi konik alev gizleyici (ağzı açık, içi konik)."""
    zf = z_mz - 0.34
    lathe(g, (x, y, 0), 'z', [(0.0, z0), (0.058, z0), (0.058, 0.80), (0.055, 0.84), (0.051, 1.05), (0.047, zf - 0.02),
                              (0.047, zf), (0.0, zf)], col, cls, n=18)
    lathe(g, (x, y, 0), 'z', [(0.05, zf - 0.012), (0.056, zf + 0.008), (0.056, zf + 0.06), (0.07, z_mz - 0.014), (0.0735, z_mz - 0.006),
                              (0.073, z_mz), (0.064, z_mz), (0.027, zf + 0.10), (BORE_R, zf + 0.07), (BORE_R, zf - 0.012)],
          col, cls, n=18, closed=True)
    with g.lvl(1):
        _K.cyl(g, (x, y, zf + 0.032), 0.06, 0.028, 'z', col, cls, n=16)
    with g.lvl(2):
        nut(g, (x, y + 0.06, zf + 0.032), (0, 1, 0), 0.014, col=STEEL_C, cls=STEEL)
        nut(g, (x, y - 0.06, zf + 0.032), (0, -1, 0), 0.014, col=STEEL_C, cls=STEEL)


def barrel_m2a1(g, x, y, z0=0.06, z_mz=2.48, col=0x2E3134, cls=STEEL):
    """M2A1 namlusu (geri tepen; TM 9-252 RA PD 365354): kökte kalın gövde, ağza doğru incelen boru, ağızda üç dişli alev
    gizleyici: vidalı bilezik ve 0,22 m'lik üç diş (90°, 210°, 330°; uçlara doğru hafif açılır, incelir)."""
    zc = z_mz - 0.30
    lathe(g, (x, y, 0), 'z', [(0.0, z0), (0.058, z0), (0.058, 0.80), (0.055, 0.84), (0.051, 1.05), (0.046, zc - 0.02),
                              (0.046, zc), (0.0, zc)], col, cls, n=18)
    # bilezik: arkada pah ve iki sıkma yuvası, önde namlu ağzı (delikli alın)
    lathe(g, (x, y, 0), 'z', [(0.044, zc - 0.012), (0.055, zc + 0.006), (0.057, zc + 0.07), (0.054, zc + 0.082), (0.03, zc + 0.082),
                              (BORE_R, zc + 0.074), (BORE_R, zc - 0.012)], col, cls, n=18, closed=True)
    with g.lvl(1):
        _K.cyl(g, (x, y, zc + 0.03), 0.06, 0.018, 'z', col, cls, n=18)
    # dişler: kökte bileziğe gömülü, uçta dışa 4 mm açılır
    for a_ in (90.0, 210.0, 330.0):
        a = math.radians(a_)
        ux, uy = math.cos(a), math.sin(a)
        tx, ty = -uy, ux
        P = []
        for (zz, r0, th, w) in ((zc + 0.06, 0.047, 0.020, 0.030), (z_mz, 0.051, 0.015, 0.022)):
            for (dr, dt) in ((-th / 2, -w / 2), (th / 2, -w / 2), (th / 2, w / 2), (-th / 2, w / 2)):
                P.append((x + (r0 + dr) * ux + dt * tx, y + (r0 + dr) * uy + dt * ty, zz))
        hexa(g, P, col, cls)
    with g.lvl(2):
        for a_ in (30.0, 150.0, 270.0):
            a = math.radians(a_)
            nut(g, (x + 0.06 * math.cos(a), y + 0.06 * math.sin(a), zc + 0.03), (math.cos(a), math.sin(a), 0), 0.013, col=STEEL_C, cls=STEEL)


def spring_housing(g, x, y, z0=0.18, z1=0.78, col=None, ribs=4):
    """Geri tepme yayı kovanı ve ön namlu yatağı (beşikte, geri tepmez): ön ucunda halkalar."""
    lathe(g, (x, y, 0), 'z', [(0.0, z0), (0.072, z0), (0.077, z0 + 0.02), (0.077, z1 - 0.13), (0.07, z1 - 0.11), (0.07, z1 - 0.01),
                              (0.064, z1), (0.0, z1)], col, PAINT, n=20)
    with g.lvl(1):
        for k in range(ribs):
            zz = z1 - 0.10 + k * 0.025
            _K.cyl(g, (x, y, zz), 0.083, 0.011, 'z', col, PAINT, n=20)
        _K.cyl(g, (x, y, z0 + 0.06), 0.082, 0.026, 'z', col, PAINT, n=20)


def round40(g, base, d=(0, 0, 1), lvl=1, proj=0x3D4446, fuze=0x9E9A8E, n=12):
    """40 mm fişek (kovan 311 mm, toplam ~447 mm)."""
    shell(g, base, d, 40, 0.311, 0.136, col_proj=proj, fuze=True, band=True, lvl=lvl, n=n, neck=0.18, fuze_col=fuze, ogive=0.62)


def clip4(g, x, y0, z_base, pitch_y=0.066, lvl=1, proj=0x3D4446, n=10):
    """4'lü tarak: dört fişek üst üste (ileri bakar), diplerinde yaylı çelik tarak şeridi."""
    for k in range(4):
        round40(g, (x, y0 + k * pitch_y, z_base), (0, 0, 1), lvl=lvl, proj=proj, n=n)
    with g.lvl(lvl):
        box(g, (x, y0 + 1.5 * pitch_y, z_base - 0.007), (0.05, 4 * pitch_y + 0.02, 0.008), STEEL_C, STEEL)
        for k in range(4):
            box(g, (x, y0 + k * pitch_y, z_base + 0.004), (0.054, 0.012, 0.012), STEEL_C, STEEL)
