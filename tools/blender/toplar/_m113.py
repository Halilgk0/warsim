# M113 ailesi (M741 taşıyıcı / M163 VADS) için ortak parçalar (2026-12-22, m163 modelcisi). Kullanan: toplar/m163.py.
#   - kitin hafif sarmalayıcıları (çok küçük pahlar UV adası çoğaltmasın), tek yüzlü düz çokgen, gizli yüz atma
#     (aa37m/aa76 dersleri: altta kalan yüzler pişirmede kara kalır, seyreltmede açığa çıkar)
#   - M113 yürüyüş takımı: T130E1 tek pimli, lastik pabuçlu palet (düzey 0 sürekli bant, düzey 1 pabuç, kılavuz dişi,
#     pim başları, düzey 2 pabuç cıvataları), çift yol tekerleği (24 inç, dolgu lastik), 10 dişli çift çember tahrik
#     dişlisi, tel kollu çift gergi tekerleği; üst kol tekerleklerin üstüne yatar ve aralarında sarkar (destek makarası yok)
#   - döner namlu demeti (M61/M168: altı namlu, ağız kelepçesi, orta kelepçe)
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; yer y = 0 (pabuç yüzü).
import math
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import toplar_kit as _K
from toplar_kit import *  # noqa: F401,F403

# ---------------------------------------------------------------- kit sarmalayıcıları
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


def frame_of(xax, yax, zax, c):
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = xax[i], yax[i], zax[i]
    return Tr(*c) @ M


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- tek yüzlü levhalar
def poly(g, loops, out, col=None, cls=PAINT, pat=None, lvl=None):
    """Tek yüzlü düz çokgen, delikli olabilir: loops = [dış, delik, ...] (3B noktalar, aynı düzlemde), out yüzün baktığı yön."""
    out = Vector(out).normalized()
    ax = Vector((1, 0, 0)) if abs(out.x) < 0.9 else Vector((0, 1, 0))
    u = out.cross(ax).normalized()
    v = out.cross(u)
    flat = [[Vector((Vector(p).dot(u), Vector(p).dot(v), 0.0)) for p in lp] for lp in loops]
    tris = tessellate_polygon(flat)
    bm = bmesh.new()
    allp = [Vector(p) for lp in loops for p in lp]
    vs = [bm.verts.new(p) for p in allp]
    for t in tris:
        try:
            f = bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    g.put(bm, col, cls, pat, lvl=lvl)


def strip(g, A, B, out, col=None, cls=PAINT, pat=None, lvl=None):
    """İki eş noktalı çizgi arasında tek yüzlü şerit (A[i]–B[i]); out: yüzlerin dışa yönü (vektör ya da işlev(merkez))."""
    bm = bmesh.new()
    va = [bm.verts.new(Vector(p)) for p in A]
    vb = [bm.verts.new(Vector(p)) for p in B]
    for i in range(len(A) - 1):
        f = bm.faces.new((va[i], va[i + 1], vb[i + 1], vb[i]))
        f.normal_update()
        o = out(f.calc_center_median()) if callable(out) else Vector(out)
        if f.normal.dot(o) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (levhaya oturan gizli taban)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        M = self._g.Ms[-1]
        R = M.to_3x3()
        dead = [f for f in bm.faces if any((R @ f.normal).normalized().dot(d) > 0.95 for d in self._dirs)]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


class DropIf:
    """Drop gibi; pred(normal, merkez) (dünya ekseninde) doğru olan yüzler atılır."""

    def __init__(self, g, pred):
        self._g, self._pred = g, pred

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        M = self._g.Ms[-1]
        R = M.to_3x3()
        dead = [f for f in bm.faces if self._pred((R @ f.normal).normalized(), M @ f.calc_center_median())]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk ve iç astar ayrı adalar (aa76)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(quads):
        bm = bmesh.new()
        for ps, out in quads:
            f = bm.faces.new([bm.verts.new(p) for p in ps])
            f.normal_update()
            if f.normal.dot(Vector(out)) < 0:
                f.normal_flip()
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        g.put(bm, col, cls, pat, lvl=lvl)

    def sides(a0, a1, b0, b1, ya, yb_, s):
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    shell_(sides(x0, x1, z0, z1, y0, y1, 1) + rim)
    shell_(sides(X0, X1, Z0, Z1, yb, y1, -1))


def plate2s(g, outline, holes, t, M, col=None, cls=PAINT, pat=None, lvl=None):
    """İnce delikli sac: ön yüz, kenar ve delik duvarları bir ada, arka yüz ayrı ada (aa76). outline, holes: yerel (x, y);
    kalınlık yerel z boyunca ±t/2; M yerel dönüşüm."""
    loops = [outline] + list(holes)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    for side in (1, -1):
        bm = bmesh.new()
        T = [bm.verts.new((p[0], p[1], side * t / 2)) for p in allp]
        for tr in tris:
            try:
                f = bm.faces.new((T[tr[0]], T[tr[1]], T[tr[2]]))
            except ValueError:
                continue
            f.normal_update()
            if f.normal.z * side < 0:
                f.normal_flip()
        if side > 0:
            B = [bm.verts.new((p[0], p[1], -t / 2)) for p in allp]
            off = 0
            for li, lp in enumerate(loops):
                k = len(lp)
                cx = sum(p[0] for p in lp) / k
                cy = sum(p[1] for p in lp) / k
                for i in range(k):
                    j = (i + 1) % k
                    f = bm.faces.new((T[off + i], T[off + j], B[off + j], B[off + i]))
                    f.normal_update()
                    c = f.calc_center_median()
                    out = f.normal.x * (c.x - cx) + f.normal.y * (c.y - cy) > 0
                    if (li == 0) != out:
                        f.normal_flip()
                off += k
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        g.put(bm, col, cls, pat, lvl=lvl)


def lathe_sec(g, c, axis, prof, n, parts=1, col=None, cls=PAINT, pat=None, lvl=None, wc=None):
    """Kitin lathe'i gibi ama yüz yönü profilden (açık profilde de doğru): (dr, dt) adımının sağı (dt, −dr) dışarısıdır.
    Yarıçapı 0 olan nokta kutup olur. parts > 1: çevre ayrı yaylara bölünür (ince halkanın tek adası kutusunu boş bırakır);
    parts = 1: dikiş kaynaklanır (yumuşak gölge kesintisiz)."""
    M = Tr(*c) @ _K._axis(axis)
    per = max(1, n // parts)
    da = 2 * math.pi / parts
    for s in range(parts):
        bm = bmesh.new()
        a0 = da * s
        rings = []
        for (r, t) in prof:
            if r < 1e-7:
                v = bm.verts.new((0.0, 0.0, t))
                rings.append([v] * (per + 1))
            else:
                rings.append([bm.verts.new((r * math.cos(a0 + da * k / per), r * math.sin(a0 + da * k / per), t)) for k in range(per + 1)])
        for i in range(len(prof) - 1):
            (r0, t0), (r1, t1) = prof[i], prof[i + 1]
            for k in range(per):
                q = []
                for v in (rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]):
                    if v not in q:
                        q.append(v)
                if len(q) < 3:
                    continue
                f = bm.faces.new(q)
                f.normal_update()
                am = a0 + da * (k + 0.5) / per
                if f.normal.dot(Vector(((t1 - t0) * math.cos(am), (t1 - t0) * math.sin(am), -(r1 - r0)))) < 0:
                    f.normal_flip()
        if parts == 1:
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        g.put(bm, col, cls, pat, wc, lvl)


# ---------------------------------------------------------------- bağlantı elemanları (hafif)
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı (pahsız; kenar yuvarlağı pişirmede): c yüzeyde, normal dışa; s anahtar ağzı.
    UV notu (2026-12-23): akıllı izdüşüm her yüzü en yakın izdüşüm yönüne verir; dik yanlı altıgen 5–6 ada olur. Yanları
    daraltmak (21°) işe yaramadı (yanlar eksenden 45°'den çok saptıkça yine yan yönlere düşer); sayıyı azaltmak tek çare."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            _K.cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        _K.cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False, h=None):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False, h=None):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin ya da gömme cıvata başı (6 kenar, basık: tek UV adası)."""
    _K.lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.75, r * 0.25), (0.0, r * 0.44)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def weld(g, pts, r=0.006, lvl=1):
    """Kaynak dikişi: noktalar boyunca yarım yuvarlak boncuk (P_WELD deseni)."""
    tube(g, pts, r, None, PAINT, n=6, caps=False, lvl=lvl, pat=P_WELD)


def rounded(pts, rho):
    """Çokgen çizginin iç köşelerini yuvarlar (boru büküm yeri): her köşe üç noktaya."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u1, u2 = (b - a), (c - b)
        r = min(rho, u1.length * 0.45, u2.length * 0.45)
        u1.normalize()
        u2.normalize()
        out += [b - u1 * r, b + (u2 - u1) * (r * 0.29), b + u2 * r]
    out.append(P[-1])
    return out


# ---------------------------------------------------------------- gizli yüz atma
def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar: (a) aynı parçada ters normalli ve aynı düzlemdeki daha büyük yüz(ler)in içinde kalan yüz;
    (b) temelde yere bakan, yerdeki yüz. Döndürür: atılan yüz sayısı (aa37m)."""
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
    q = lambda v: int(round(v * 40))
    buckets = {}
    for i in np.nonzero(A > 1e-10)[0]:
        buckets.setdefault((part[i], q(N[i, 0]), q(N[i, 1]), q(N[i, 2]), int(math.floor(Dp[i] / tol))), []).append(i)

    def inside(x, y, poly_):
        wn, m = 0, len(poly_)
        for k in range(m):
            x0, y0 = poly_[k]
            x1, y1 = poly_[(k + 1) % m]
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
        if all(any(inside(p @ u, p @ v, pl) for pl in polys) for p in pts):
            dead[i] = True
    keep = ~dead
    for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
        if not hasattr(g, nm):
            continue
        L = getattr(g, nm)
        setattr(g, nm, [x for x, k in zip(L, keep) if k])
    return int(dead.sum())


# ================================================================ M113 yürüyüş takımı
# Ölçüler (plan.md): palet eni 0,381 (15 inç), adımı 0,152 (6 inç), pabuç kalınlığı 0,045, kılavuz dişi 0,065 yüksek;
# yol tekerleği 0,61 çap (24 inç), çift; tahrik dişlisi 10 diş, adım dairesi 0,247; gergi tekerleği yuvarlanma 0,25.
TRACK_W = 0.381
TRACK_T = 0.045
PITCH_T = 0.152
RW_R = 0.305           # yol tekerleği dış yarıçapı (lastik)
RW_RIM = 0.255         # jant (lastik iç yarıçapı)
SP_RP = 0.247          # tahrik dişlisi adım dairesi
ID_R = 0.25            # gergi tekerleği yuvarlanma yarıçapı
TRACK_COL = 0x3B3A37   # palet çeliği (kararmış, yağlı)
PAD_COL = 0x1E1E1D
WHEEL_TYRE = 0x262626


class Gear:
    """Bir yanın yürüyüş takımı ölçüleri (z ileri, y yukarı): tekerlek merkezleri ve palet yolu."""

    def __init__(self, xc, wheels, wy, sprocket, idler):
        self.xc = xc                    # palet ortası (sol yan, +x)
        self.wheels = list(wheels)      # yol tekerleği z'leri (arkadan öne)
        self.wy = wy                    # yol tekerleği merkez yüksekliği
        self.sp = sprocket              # (z, y) tahrik dişlisi
        self.id = idler                 # (z, y) gergi tekerleği
        self.path = track_path(self)


def _tangent(A, B):
    """Kayış A→B yönünde, daireler kayışın solunda: dış teğetin iki ucu. A, B = (z, y, r)."""
    (az, ay, ar), (bz, by, br) = A, B
    dz, dy = bz - az, by - ay
    L = math.hypot(dz, dy)
    tz, ty = dz / L, dy / L
    lz, ly = -ty, tz
    s = (br - ar) / L
    c = math.sqrt(max(0.0, 1 - s * s))
    nz, ny = c * lz + s * tz, c * ly + s * ty
    return (az - ar * nz, ay - ar * ny), (bz - br * nz, by - br * ny)


def _arc(C, p0, p1, step=math.radians(4)):
    """Daire üzerinde p0'dan p1'e saat yönünün tersine yay noktaları (p0 hariç, p1 dahil)."""
    cz, cy, r = C
    a0 = math.atan2(p0[1] - cy, p0[0] - cz)
    a1 = math.atan2(p1[1] - cy, p1[0] - cz)
    while a1 <= a0 + 1e-9:
        a1 += 2 * math.pi
    n = max(1, int(math.ceil((a1 - a0) / step)))
    return [(cz + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(1, n + 1)]


def track_path(G):
    """Palet adım çizgisinin (pabuç ortası) kapalı yolu, saat yönünün tersine (z sağa, y yukarı): alt kol tekerleklerin
    altında yerde, önde tahrik dişlisinin üstünden dönüş, üst kol tekerleklerin üstüne yatıp aralarında sarkar, arkada gergi
    tekerleğinin çevresinden iniş. Döndürür (z, y) noktaları."""
    h = TRACK_T / 2
    W = [(z, G.wy, RW_R + h) for z in G.wheels]
    S = (G.sp[0], G.sp[1], SP_RP)
    I = (G.id[0], G.id[1], ID_R + h)
    pts = []
    # gergi → ilk tekerlek (arka iniş), alt kol, son tekerlek → dişli (ön çıkış)
    a_I, b_W1 = _tangent(I, W[0])
    a_W1, b_W5 = _tangent(W[0], W[-1])
    a_W5, b_S = _tangent(W[-1], S)
    pts.append(b_W1)
    pts += _arc(W[0], b_W1, a_W1)
    zz = [lerp(a_W1[0], b_W5[0], k / 24) for k in range(1, 24)]
    pts += [(z, a_W1[1]) for z in zz]
    pts.append(b_W5)
    pts += _arc(W[-1], b_W5, a_W5)
    pts.append(b_S)
    # dişlinin üstüne dek yay; üst kol dişlinin tepesinden ayrılır
    top_S = (S[0] - S[2] * math.sin(math.radians(4)), S[1] + S[2] * math.cos(math.radians(4)))
    pts += _arc(S, b_S, top_S)
    top_I = (I[0] + I[2] * math.sin(math.radians(4)), I[1] + I[2] * math.cos(math.radians(4)))
    zs, ys = top_S
    zi, yi = top_I
    n = int((zs - zi) / 0.035)
    for k in range(1, n):
        t = k / n
        z = lerp(zs, zi, t)
        y = lerp(ys, yi, t) - 0.085 * 4 * t * (1 - t)
        for (wz, wy_, r) in W:
            dz = z - wz
            if abs(dz) < r:
                y = max(y, wy_ + math.sqrt(r * r - dz * dz))
        pts.append((z, y))
    pts.append(top_I)
    pts += _arc(I, top_I, a_I)
    return pts


def resample(path, n):
    """Kapalı yolu n eşit yay uzunluklu noktaya böler: [(nokta, teğet)] (z, y)."""
    P = [Vector((p[0], p[1])) for p in path]
    m = len(P)
    seg = [(P[(i + 1) % m] - P[i]).length for i in range(m)]
    L = sum(seg)
    out = []
    i, acc = 0, 0.0
    for k in range(n):
        s = L * k / n
        while acc + seg[i] < s:
            acc += seg[i]
            i = (i + 1) % m
        t = (s - acc) / max(seg[i], 1e-9)
        p = P[i].lerp(P[(i + 1) % m], t)
        d = (P[(i + 1) % m] - P[i]).normalized()
        out.append((p, d))
    return out, L


def _smooth_tangents(samples):
    n = len(samples)
    res = []
    for k in range(n):
        p = samples[k][0]
        d = (samples[(k + 1) % n][0] - samples[k - 1][0]).normalized()
        res.append((p, d))
    return res


def shoe_frame(xc, p, d):
    """Pabuç ekseni: yerel x yanlara, y içe (tekerleklere), z yürüyüş yönü. p, d: (z, y)."""
    a = Vector((0.0, d[1], d[0]))
    c = Vector((0.0, d[0], -d[1]))
    return frame_of(Vector((1, 0, 0)), c, a, (xc, p[1], p[0]))


def _pad(g, hx, hz, yb, yt, inset):
    """Lastik pabuç: tabanı yb'de (bandın içinde, yüzü yok), yüzü yt'de, kenarları inset kadar pahlı (yerel eksende)."""
    bm = bmesh.new()
    B = [bm.verts.new(v) for v in ((-hx, yb, -hz), (hx, yb, -hz), (hx, yb, hz), (-hx, yb, hz))]
    T = [bm.verts.new(v) for v in ((-hx + inset, yt, -hz + inset), (hx - inset, yt, -hz + inset), (hx - inset, yt, hz - inset),
                                   (-hx + inset, yt, hz - inset))]
    faces = [bm.faces.new(T)] + [bm.faces.new((B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i])) for i in range(4)]
    ctr = Vector((0.0, yb, 0.0))
    for f in faces:
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - ctr) < 0:
            f.normal_flip()
    g.put(bm, PAD_COL, RUBBER)


def track(g, G):
    """Palet (sol yan; sağ yan için Sc(-1,1,1) altında çağır). Düzey 0: kesiti dikdörtgen sürekli bant (çelik gövde);
    düzey 1: lastik pabuçlar, kılavuz dişleri, pim başları; düzey 2: pabuç cıvataları ve pim somunları."""
    h = TRACK_T / 2
    w = TRACK_W / 2
    xc = G.xc
    # düzey 0 bant: kaba yol (her 0,12 m)
    nb = int(sum((Vector(G.path[(i + 1) % len(G.path)]) - Vector(G.path[i])).length for i in range(len(G.path))) / 0.06)
    smp, L = resample(G.path, nb)
    smp = _smooth_tangents(smp)
    yo, yi_ = -0.0125, h          # bandın dış (yer) ve iç yüzü, adım çizgisinden
    # kesit altıgen: kenarlar iki yüze ~40° pahlı (sivri kenar). Dik yan yüzler bütün palet yolu boyunca tek halka biçimli UV
    # adası oluyordu (içi boş, dört tanesi dokunun ~%4'ü); pahlar yüzlerin adalarına katılır.
    ym, cw = (yo + yi_) / 2, 0.021
    sec = ((w - cw, yo), (w, ym), (w - cw, yi_), (-w + cw, yi_), (-w, ym), (-w + cw, yo))
    ring = []
    for (p, d) in smp:
        nzy = Vector((-d[1], d[0]))   # içe normal (z, y)
        ring.append([(xc + dx, p[1] + nzy[1] * off, p[0] + nzy[0] * off) for (dx, off) in sec])
    bm = bmesh.new()
    vs = [[bm.verts.new(q) for q in r] for r in ring]
    m = len(vs)
    ns_ = len(sec)
    for k in range(m):
        A, B = vs[k], vs[(k + 1) % m]
        for j in range(ns_):
            j2 = (j + 1) % ns_
            bm.faces.new((A[j], A[j2], B[j2], B[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, TRACK_COL, STEEL)
    # pabuçlar
    ns = max(8, int(round(L / PITCH_T)))
    smp, L = resample(G.path, ns)
    smp = _smooth_tangents(smp)
    pt = L / ns
    # UV dersi (2026-12-23): pabuç başına ~40 küçük UV adası (kenar tırnakları, iç uç bağlantıları, somunlar, yere bakan
    # pabuç cıvataları) dokunun dörtte birini boş paya harcıyordu. Görünmeyenler çıktı: yere bakan lastik cıvataları, gövdeye
    # bakan iç uç bağlantıları; kenar tırnağı yerine bandın çeliği görünür; dış uç bağlantısı somunsuz yuvarlak başlık.
    with g.lvl(1):
        for k, (p, d) in enumerate(smp):
            M = shoe_frame(xc, p, d)
            with g.at(M):
                # lastik pabuç (dış yüzde): pabuç boyunun dörtte üçü, iki yanında ve aralarında çelik görünür; kenarları 40°
                # pahlı kesik piramit, bandın içindeki tabanı yok (tek UV adası)
                _pad(g, 0.15, pt * 0.37, yo + 0.0001, yo - 0.0101, 0.0122)
                # kılavuz dişi (iç yüz, ortada; çift tekerleğin arasından geçer); banda oturan tabanı atılır
                down = (g.Ms[-1].to_3x3() @ Vector((0, -1, 0))).normalized()
                prism(Drop(g, tuple(down)), [(-0.036, yi_), (0.036, yi_), (0.022, yi_ + 0.065), (-0.022, yi_ + 0.065)], -0.021, 0.021,
                      'zy', TRACK_COL, STEEL)
            with g.at(M), g.lvl(2):
                # dış uç bağlantısı (pabuç ucunda, dış kenarda; pimleri tutar): basık kubbe, tek UV adası; bandın sivri kenarını
                # içine alır (tabanı kenarın 4 mm içinde, tepesi 4,4 mm dışında)
                rv(g, (w - 0.004, ym, pt / 2), (1, 0, 0), 0.019, TRACK_COL, STEEL)
    return ns


def road_wheel(g, G, z, nuts=8, shock=False):
    """Çift yol tekerleği (sol yan): dolgu lastikler, çanak alüminyum diskler (boyalı), göbek, kapak, bijonlar; iç yanda dingil,
    arkaya uzanan yol kolu (mili tekerleğin önünde ve üstünde, burulma çubuğu gövdede) ve istenirse amortisör (M113: 1., 2.
    ve 5. istasyon). Düzey 0 dış lastik, dış disk ve göbek; iç lastik, iç disk, kol düzey 1."""
    xc, y = G.xc, G.wy
    xo = xc + 0.03            # dış tekerleğin iç yüzü
    xi = xc - 0.03            # iç tekerleğin iç yüzü
    tyre = [(RW_RIM, 0.0), (RW_R - 0.010, 0.0), (RW_R, 0.012), (RW_R, 0.103), (RW_R - 0.010, 0.115), (RW_RIM, 0.115)]
    lathe(g, (0, y, z), 'x', [(r, xo + t) for (r, t) in tyre], WHEEL_TYRE, RUBBER, n=32, closed=True)
    # dış disk ve göbek (tek parça döndürme, dışa bakar): jant kenarı → çanak → göbek halkası → kapak
    disc = [(RW_RIM, xo + 0.113), (RW_RIM - 0.014, xo + 0.104), (0.20, xo + 0.090), (0.13, xo + 0.083), (0.115, xo + 0.090),
            (0.098, xo + 0.110), (0.070, xo + 0.116), (0.064, xo + 0.140), (0.048, xo + 0.150), (0.0, xo + 0.153)]
    lathe_sec(g, (0, y, z), 'x', disc, 32)
    with g.lvl(1):
        lathe(g, (0, y, z), 'x', [(r, xi - t) for (r, t) in tyre], WHEEL_TYRE, RUBBER, n=24, closed=True)
        # iç disk (gövdeye bakar)
        lathe_sec(g, (0, y, z), 'x', [(0.05, xi - 0.085), (0.11, xi - 0.085), (0.19, xi - 0.092), (RW_RIM - 0.014, xi - 0.104),
                                      (RW_RIM, xi - 0.113)], 20)
        # iki tekerlek arasındaki ara bilezik (kılavuz dişi üstünden geçer)
        cyl(g, (xc, y, z), 0.11, 0.062, 'x', n=16, caps=False)
        # dingil: iç diskten yol koluna
        xa = 0.925
        cyl(g, ((xi - 0.085 + xa) / 2, y, z), 0.055, (xi - 0.085) - xa + 0.01, 'x', STEEL_C, STEEL, n=12)
        # yol kolu: tekerlek milinden öne ve yukarı, burulma çubuğu yatağına
        P0, P1 = Vector((0.910, y, z)), Vector((0.910, y + 0.08, z + 0.22))
        L = (P1 - P0).length
        ang = math.atan2(P1.y - P0.y, P1.z - P0.z)
        box(g, tuple((P0 + P1) / 2), (0.030, 0.075, L + 0.05), None, PAINT, M=Rx(-ang), bev=0.008)
        cyl(g, (0.910, y, z), 0.062, 0.034, 'x', n=14, bev=0.006)
        # kol mili ve gövde yatağı (gövdeye kaynaklı flanş)
        cyl(g, (0.893, P1.y, P1.z), 0.058, 0.064, 'x', n=14, bev=0.006)
        cyl(g, (0.866, P1.y, P1.z), 0.085, 0.012, 'x', n=16)
        if shock:
            # amortisör: alt göz kolda, üst göz gövde yanındaki kulakta (sponson tabanının altında)
            A = Vector((0.890, y + 0.035, z + 0.105))
            B = Vector((0.890, 0.735, z + 0.30))
            cylp(g, A, A.lerp(B, 0.62), 0.030, n=12)
            cylp(g, A.lerp(B, 0.55), B, 0.019, BRIGHT_C, BRIGHT, n=10)
            cylp(g, A.lerp(B, 0.88), B, 0.026, n=12)
            for P_ in (A, B):
                cyl(g, tuple(P_), 0.024, 0.05, 'x', n=10)
            box(g, (0.874, 0.758, z + 0.30), (0.028, 0.085, 0.08), None, PAINT)
            with g.lvl(2):
                nut(g, (0.915, A.y, A.z), (1, 0, 0), 0.026, col=STEEL_C, cls=STEEL)
                nut(g, (0.915, B.y, B.z), (1, 0, 0), 0.026, col=STEEL_C, cls=STEEL)
    with g.lvl(2):
        nut_ring(g, (xo + 0.110, y, z), (1, 0, 0), 0.083, nuts, 0.022, col=None, a0=math.pi / nuts)
        nut(g, (xo + 0.153, y, z), (1, 0, 0), 0.026, col=None)
        grease(g, (xo + 0.153 + 0.014, y + 0.02, z), (1, 0, 0), 0.007)


def sprocket(g, G, teeth=10):
    """Tahrik dişlisi (sol yan): iki dişli çember (kılavuz dişlerinin iki yanında), çan biçimli göbek, 12 bağlama cıvatası
    (T130 şekli), içte son dişli kutusu gövdeye."""
    z, y = G.sp
    xc = G.xc
    rr, rt = 0.188, SP_RP - 0.024     # diş dibi ve diş ucu (bandın iç yüzüne değmez)
    out = []
    da = 2 * math.pi / teeth
    for k in range(teeth):
        a = da * k
        for (t, r) in ((-0.5, rr), (-0.36, rr + 0.012), (-0.22, rt), (0.22, rt), (0.36, rr + 0.012)):
            out.append((z + r * math.cos(a + t * da), y + r * math.sin(a + t * da)))
    hole = circle(z, y, 0.14, 20)
    for xo in (xc + 0.088, xc - 0.088):
        plate(g, out, [hole], xo - 0.013, xo + 0.013, 'zy', None, PAINT)
    # göbek: iki çemberi bağlayan çan, dış yüzde kapak
    lathe_sec(g, (0, y, z), 'x', [(0.14, xc - 0.10), (0.155, xc - 0.075), (0.155, xc + 0.075), (0.14, xc + 0.10),
                                  (0.085, xc + 0.122), (0.050, xc + 0.138), (0.0, xc + 0.141)], 24)
    with g.lvl(2):
        nut_ring(g, (xc + 0.101, y, z), (1, 0, 0), 0.165, 12, 0.022, col=None, a0=0.13)
        nut_ring(g, (xc + 0.126, y, z), (1, 0, 0), 0.06, 6, 0.020, col=STEEL_C, cls=STEEL)
    # son dişli kutusu: gövde yanından göbeğe (yağ tapası ve flanş cıvataları)
    lathe_sec(g, (0, y, z), 'x', [(0.15, 0.862), (0.172, 0.885), (0.172, xc - 0.125), (0.14, xc - 0.10)], 20)
    with g.lvl(1):
        cyl(g, (0.874, y, z), 0.19, 0.024, 'x', n=20, bev=0.006)
    with g.lvl(2):
        nut_ring(g, (0.886, y, z), (1, 0, 0), 0.178, 10, 0.020, col=None)
        nut(g, (0.93, y - 0.172, z + 0.03), (0, -1, 0), 0.03, col=None)


def idler(g, G, spokes=6):
    """Gergi tekerleği (sol yan): iki kollu teker (jant, kollar, göbek), aralarından kılavuz dişi geçer; içte kol ve palet
    gerdiricisi (yağlı silindir) gövdeye."""
    z, y = G.id
    xc = G.xc
    R = ID_R
    for (x0, sgn) in ((xc + 0.035, 1), (xc - 0.035, -1)):
        prof = [(R, x0), (R, x0 + sgn * 0.10), (R - 0.03, x0 + sgn * 0.10), (R - 0.04, x0 + sgn * 0.085), (R - 0.04, x0 + sgn * 0.015),
                (R - 0.03, x0)]
        lathe(g, (0, y, z), 'x', prof, n=32, closed=True)
        xm = x0 + sgn * 0.05
        with g.lvl(0 if sgn > 0 else 1):
            for k in range(spokes):
                a = 2 * math.pi * (k + 0.5) / spokes
                p0 = (xm, y + 0.07 * math.sin(a), z + 0.07 * math.cos(a))
                p1 = (xm, y + (R - 0.035) * math.sin(a), z + (R - 0.035) * math.cos(a))
                cylp(g, p0, p1, 0.022, n=8)
            cyl(g, (xm, y, z), 0.085, 0.07, 'x', n=16)
    with g.lvl(1):
        cyl(g, (xc, y, z), 0.07, 0.07, 'x', n=14, caps=False)
    lathe_sec(g, (0, y, z), 'x', [(0.085, xc + 0.12), (0.06, xc + 0.135), (0.045, xc + 0.15), (0.0, xc + 0.152)], 12)
    with g.lvl(2):
        nut_ring(g, (xc + 0.135, y, z), (1, 0, 0), 0.068, 6, 0.018, col=None)
        grease(g, (xc + 0.152, y, z), (1, 0, 0), 0.007)
    with g.lvl(1):
        # mil ve kol (iç yanda, gövdeye) ve palet gerdiricisi (öne, son yol kolunun yatağına doğru)
        cyl(g, ((xc - 0.12 + 0.862) / 2, y, z), 0.05, (xc - 0.12) - 0.862, 'x', STEEL_C, STEEL, n=12)
        cylp(g, (0.888, y, z), (0.888, y + 0.08, z + 0.32), 0.045, n=10)
        cylp(g, (0.888, y + 0.04, z + 0.15), (0.888, y + 0.11, z + 0.45), 0.034, n=10)
        cylp(g, (0.888, y + 0.10, z + 0.41), (0.888, y + 0.14, z + 0.60), 0.024, BRIGHT_C, BRIGHT, n=10)
        cyl(g, (0.874, y + 0.145, z + 0.62), 0.05, 0.026, 'x', n=12)
        cyl(g, (0.874, y, z), 0.09, 0.024, 'x', n=16)
    with g.lvl(2):
        grease(g, (0.888, y + 0.075, z + 0.25), (0, 1, 0), 0.008)


def running_gear(g, G, shocks=(0, 3, 4)):
    """Bir yanın yürüyüş takımı (sol yan ekseninde). shocks: amortisörlü yol tekerlekleri (arkadan sayı; M113A1: 1., 2. ve
    5. istasyon önden)."""
    for i, z in enumerate(G.wheels):
        road_wheel(g, G, z, shock=i in shocks)
    sprocket(g, G)
    idler(g, G)
    return track(g, G)


# ================================================================ döner namlu demeti
def rotary_cluster(g, n, rc, L, z0, r_rear, r_muz, bore, phase=0.0, col=None, cls=STEEL, nseg=12):
    """n namlu, eksen z, merkezleri rc yarıçaplı çemberde (açı phase + 2πk/n, x'ten y'ye), z0'dan z0+L'ye. Ağızda delik
    (namlu içi koyu). Döndürür namlu ağızlarının merkezleri."""
    tips = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        cx, cy = rc * math.cos(a), rc * math.sin(a)
        z1 = z0 + L
        prof = [(0.0, z0), (r_rear, z0), (r_rear, z0 + 0.10), (lerp(r_rear, r_muz, 0.35), z0 + 0.42), (r_muz, z1 - 0.05),
                (r_muz * 1.04, z1 - 0.03), (r_muz * 1.04, z1), (bore, z1), (bore, z1 - 0.06), (0.0, z1 - 0.06)]
        lathe(g, (cx, cy, 0), 'z', prof, col, cls, n=nseg)
        tips.append((cx, cy, z1))
    return tips
