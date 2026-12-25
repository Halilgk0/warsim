# 73 式 zırhlı personel taşıyıcının Mitsubishi denemelikleri (SUB I): kaynaklı alüminyum gövde kabuğu ve yürüyüş takımı
# (2026-12-25, subi2 modelcisi). Kullanan: toplar/subi2.py.
# Ölçüler: plan.md (kullanıcının beş resminden kamera çözümü, belgeli 5,80 × 2,90 m boya oturtuldu; SUB I-1'in fotoğrafları).
# Eksenler oyunun: +x aracın solu, y yukarı, z ileri; köken kupolanın dönüş ekseni, y = 0 palet pabucunun altı.
import math
import os
import sys
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _sovpalet as T  # noqa: E402
from _m113 import *  # noqa: E402,F401,F403
from _m113 import frame_of, poly, strip, Drop, DropIf, lathe_sec, plate2s, nut, nut_ring, nut_line, rv, rv_line, weld, rounded  # noqa: E402

TRACK_C = 0x37302A       # palet çeliği (kahve karası; boyanınca pas ve toz eklenir)
PAD_C = 0x262422         # palet lastiği
TYRE_C = 0x232322        # teker lastiği
SIDE = Matrix.Diagonal((-1, 1, 1, 1))   # sağ yan aynası


# ================================================================ küçük biçim yardımcıları
def nt(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2, tam=None):
    """Altıgen somun. Küçükleri 41° yatık alçak piramit (tepeyle tek UV adası: dokuda yer kaplamasın); 21 mm ve büyükleri (ya da
    tam=True) dik kenarlı gerçek somun."""
    tam = s >= 0.0205 if tam is None else tam
    base = s * 0.09 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.84, base, 'z', col, cls, n=10, r2=s * 0.84 - base * 1.2, lvl=lvl)
        if tam:
            cyl(g, (0, 0, base + (h or s * 0.5) / 2), s / math.sqrt(3), h or s * 0.5, 'z', col, cls, n=6, r2=0.92 * s / math.sqrt(3), lvl=lvl)
        else:
            cyl(g, (0, 0, base + s * 0.13), s / math.sqrt(3), s * 0.26, 'z', col, cls, n=6, r2=0.40 * s / math.sqrt(3), lvl=lvl)


def rvt(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin ya da vida (tek UV adası)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.62, r * 0.32), (0.0, r * 0.52)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


class DropL:
    """DropIf gibi; pred(normal, merkez) biçimin kendi (g.at'ten önceki) ekseninde: aynalanan sağ yanda da aynı yüz atılır."""

    def __init__(self, g, pred):
        self._g, self._pred = g, pred

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if self._pred(f.normal, f.calc_center_median())], context='FACES')
        self._g.put(bm, *a, **k)


def cull_enclosed(g, rays=112, reach=7.0, below=-0.16):
    """Hiçbir yönden görünmeyen yüzleri atar (_crusader.py'deki ışın yöntemi): yüzün önündeki yarım küreye atılan ışınların hiçbiri
    kendi parçasından kaçamıyorsa yüz gizlidir. Yalnız kendi düzeyindeki ve daha kaba düzeydeki yüzler örter (uzak görünüşte delik
    açılmaz). Temelde yere doğru giden ışın kapalı sayılır: kamera hep yerin üstünde. Döndürür: atılan (yüz, m2)."""
    from mathutils.bvhtree import BVHTree
    V_ = [Vector(v) for v in g.V]
    dirs = []
    for k in range(rays):
        zz = (k + 0.5) / rays
        a, r = k * 2.399963, math.sqrt(max(0.0, 1 - zz * zz))
        dirs.append((r * math.cos(a), r * math.sin(a), zz))
    dirs.sort(key=lambda d_: -d_[2])
    dirs = dirs[::5] + dirs[1::5] + dirs[2::5] + dirs[3::5] + dirs[4::5]
    base_id = g.parts.index('base')
    koru = getattr(g, 'koru', set())
    dead, area = set(), 0.0
    for pi in range(len(g.parts)):
        idx = [i for i in range(len(g.F)) if g.fpart[i] == pi]
        for L in (0, 1, 2):
            own = [i for i in idx if min(g.flvl[i], 2) == L]
            if not own:
                continue
            bvh = BVHTree.FromPolygons(V_, [g.F[i] for i in idx if g.flvl[i] <= L], all_triangles=False, epsilon=0.0)
            for i in own:
                if tuple(g.F[i]) in koru:
                    continue
                P = [V_[k] for k in g.F[i]]
                n = Vector((0, 0, 0))
                for q in range(1, len(P) - 1):
                    n += (P[q] - P[0]).cross(P[q + 1] - P[0])
                A2 = n.length
                if A2 < 1e-12:
                    dead.add(i)
                    continue
                n /= A2
                c = sum(P, Vector((0, 0, 0))) / len(P)
                pts = [c]
                if A2 < 0.004:
                    pts += [c.lerp(p, 0.95) for p in P]
                    if A2 > 0.0001:
                        pts += [c.lerp((p + P[(q + 1) % len(P)]) / 2, 0.93) for q, p in enumerate(P)]
                    if A2 > 0.0008:
                        pts += [c.lerp(p, 0.55) for p in P]
                else:
                    # büyük yüz: bütün alanı ~3,5 cm'lik ızgarayla, köşelere ve kenarlara dek (yalnız ortası örtülü uzun üçgen
                    # atılmasın: köşesi görünüyorsa delik kalır)
                    for q in range(1, len(P) - 1):
                        a_, b_, c_ = P[0], P[q], P[q + 1]
                        e = max((b_ - a_).length, (c_ - a_).length, (c_ - b_).length)
                        m = max(2, min(60, int(math.ceil(e / 0.035))))
                        for u in range(m + 1):
                            for v in range(m + 1 - u):
                                w0, w1 = u / m, v / m
                                t_ = a_ * (1 - w0 - w1) + b_ * w0 + c_ * w1
                                pts.append(t_.lerp((a_ + b_ + c_) / 3, min(0.02, 0.004 / e)))
                up = Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))
                X = up.cross(n).normalized()
                Y = n.cross(X)
                seen = False
                for d_ in dirs:
                    w = X * d_[0] + Y * d_[1] + n * d_[2]
                    if pi == base_id and w.y < below:
                        continue
                    if any(bvh.ray_cast(p + n * 0.0012, w, reach)[0] is None for p in pts):
                        seen = True
                        break
                if not seen:
                    dead.add(i)
                    area += A2 / 2
    if dead:
        keep = [i for i in range(len(g.F)) if i not in dead]
        for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
            if hasattr(g, nm):
                a = getattr(g, nm)
                setattr(g, nm, [a[i] for i in keep])
    return len(dead), round(area, 1)


def inset(pts, d):
    """Basit çokgeni kenarlarına koşut d kadar içe kaydırır (saat yönünün tersi ya da değil: yönü kendisi bulur)."""
    n = len(pts)
    A = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1.0 if A > 0 else -1.0
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        u1, u2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-u1.y, u1.x)) * s, Vector((-u2.y, u2.x)) * s
        k = 1 + n1.dot(n2)
        v = (n1 + n2) * (d / max(0.35, k))
        out.append((p1.x + v.x, p1.y + v.y))
    return out


def frust(g, pts, z0, z1, d, col=None, cls=PAINT, M=None, lvl=None, pat=None):
    """Tabansız kesik piramit levha: taban pts z0'da, tepe d kadar içeride z1'de. Yanlar eğik olduğu için tek UV adası."""
    top = inset(pts, d)
    bm = bmesh.new()
    B = [bm.verts.new((p[0], p[1], z0)) for p in pts]
    U = [bm.verts.new((p[0], p[1], z1)) for p in top]
    s = 1.0 if z1 > z0 else -1.0
    for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in top]]):
        try:
            f = bm.faces.new((U[t[0]], U[t[1]], U[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.z * s < 0:
            f.normal_flip()
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((B[i], B[j], U[j], U[i]))
        f.normal_update()
        if f.normal.z * s < 0:
            f.normal_flip()
    if M is not None:
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        if M.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def frame2(g, outer, inner, h, c, col=None, cls=PAINT, M=None, lvl=None, back=True):
    """Yassı çerçeve (üçgen kulak, tutamak halkası): ortada z=0 düzleminde sivri kenar, yüzler ±h'de c kadar içeride.
    Her yüz pahlarıyla birlikte tek UV adası."""
    o2, i2 = inset(outer, c), inset(inner, -c)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in o2], [Vector((p[0], p[1], 0)) for p in i2]])
    for s in ((1, -1) if back else (1,)):
        bm = bmesh.new()
        F = [bm.verts.new((p[0], p[1], s * h)) for p in list(o2) + list(i2)]
        E = [bm.verts.new((p[0], p[1], 0.0)) for p in list(outer) + list(inner)]
        fs = []
        for t in tris:
            try:
                fs.append(bm.faces.new((F[t[0]], F[t[1]], F[t[2]])))
            except ValueError:
                pass
        off = 0
        for lp in (outer, inner):
            k = len(lp)
            for i in range(k):
                j = (i + 1) % k
                fs.append(bm.faces.new((E[off + i], E[off + j], F[off + j], F[off + i])))
            off += k
        for f in fs:
            f.normal_update()
            if f.normal.z * s < 0:
                f.normal_flip()
        if M is not None:
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
            if M.determinant() < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        g.put(bm, col, cls, None, lvl=lvl)


def sheet(g, outline, holes, M, t=0.012, back=None, col=None, cls=PAINT, pat=None, lvl=None):
    """İnce sac: ön yüz yerel z = 0'da (+z'ye bakar), kenar ve delik duvarları t kadar geriye. Arka yüz yalnız back
    çokgenlerinde (görünen yerler) kurulur."""
    loops = [outline] + list(holes)
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    bm = bmesh.new()
    F = [bm.verts.new((p[0], p[1], 0.0)) for p in allp]
    B = [bm.verts.new((p[0], p[1], -t)) for p in allp]
    for tr in tris:
        try:
            f = bm.faces.new((F[tr[0]], F[tr[1]], F[tr[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    off = 0
    for li, lp in enumerate(loops):
        k = len(lp)
        A = sum(lp[i][0] * lp[(i + 1) % k][1] - lp[(i + 1) % k][0] * lp[i][1] for i in range(k))
        for i in range(k):
            j = (i + 1) % k
            f = bm.faces.new((F[off + i], F[off + j], B[off + j], B[off + i]))
            f.normal_update()
            e = Vector((lp[j][0] - lp[i][0], lp[j][1] - lp[i][1]))
            o = Vector((e.y, -e.x)) * (1 if A > 0 else -1) * (1 if li == 0 else -1)   # çokgenin dışı (delikte içi)
            if f.normal.x * o.x + f.normal.y * o.y < 0:
                f.normal_flip()
        off += k
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    if M.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)
    n = (M.to_3x3() @ Vector((0, 0, -1)))
    for lp in (back or []):
        poly(g, [[tuple(M @ Vector((p[0], p[1], -t))) for p in lp]], n, col, cls, pat, lvl)


SIDE_M = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))   # yerel (−z, y, x): sol yan levhaları


def side_sheet(g, x, pts, holes=(), t=0.012, back=None, col=None, cls=PAINT, pat=None, lvl=None):
    """Sol yanda x düzleminde (dışa bakan) sac; pts, holes, back (z, y) noktaları."""
    c = lambda lp: [(-p[0], p[1]) for p in lp]
    sheet(g, c(pts), [c(h) for h in holes], Tr(x, 0, 0) @ SIDE_M, t, [c(b) for b in (back or [])], col, cls, pat, lvl)


def bent(pts, rho=0.03):
    """Boru büküm yeri yuvarlatılmış çizgi (demet)."""
    return [tuple(p) for p in rounded(pts, rho)]


def handle(g, a, b, out, h, r=0.007, col=None, cls=PAINT, n=6, rho=None, lvl=None):
    """Tutamak: a ve b yüzeydeki ayaklar, out dışa yön, h yükseklik."""
    a, b, o = Vector(a), Vector(b), Vector(out).normalized() * h
    tube(g, bent([a, a + o, b + o, b], rho or min(0.03, h * 0.6)), r, col, cls, n=n, caps=False, lvl=lvl)


# ================================================================ gövde kabuğu
def rz(y):
    """Arka levhanın z'si: tek düzlem, alta doğru öne eğik (iki yan resmin silueti)."""
    return -1.512 + 0.155 * (1.70 - y)


ZR = -1.512                       # arka levhanın tavandaki z'si
CR = [(1.04, 1.70, ZR), (1.04, 1.70, 2.62), (1.045, 1.66, 3.15)]          # tavan kırığı (sol)
SH = [(1.41, 1.622, rz(1.622)), (1.41, 1.612, 2.62), (1.41, 1.602, 3.444)]       # omuz kenarı
NOSE = (4.16, 1.035)              # burun (z, y)
YF = 1.0                          # sponson tabanı
XL = 0.93                         # alt gövde yan duvarı
BELLY = 0.352


def side_x(y):
    """Gövde yan duvarının x'i (omuzdan sponson tabanına hafif içe yatar)."""
    return 1.385 + (y - 1.0) * 0.0405


def glacis_y(z):
    return 1.602 - 0.792 * (z - 3.444)


GLACIS_N = Vector((0, 1.0, 0.792)).normalized()


def mir(p):
    return (-p[0], p[1], p[2])


def hull(g, holes=()):
    """Kaynaklı gövde: tavan (holes: üstünü başka levha örten (x, z) delikleri), omuzlar, ön buzağı, yanlar, arka levha, alt gövde. Görünmeyen
    birleşme yüzü yok; bütün yüzler tek yüzlü ve dışa bakar."""
    C0, C1, C2 = CR
    S0, S1, S2 = SH
    N = (side_x(NOSE[1]), NOSE[1], NOSE[0])
    up = (0, 1, 0)
    poly(g, [[C0, C1, mir(C1), mir(C0)]] + [[(x, 1.70, z) for (x, z) in h] for h in holes], up)
    poly(g, [[C1, C2, mir(C2), mir(C1)]], up)
    poly(g, [[C2, S2, mir(S2), mir(C2)]], (0, 1, 0.2))
    poly(g, [[S2, N, mir(N), mir(S2)]], GLACIS_N)
    # alt ön levha ve ön karın rampası
    a, b, c = (XL, NOSE[1], NOSE[0]), (XL, 0.674, 4.03), (0.80, BELLY, 3.43)
    poly(g, [[a, b, mir(b), mir(a)]], (0, -0.35, 1))
    poly(g, [[(XL, 0.674, 4.03), (XL, 0.50, 3.70), c, mir(c), (-XL, 0.50, 3.70), (-XL, 0.674, 4.03)]], (0, -1, 0.55))
    # karın ve arka rampa
    d, e = (0.80, BELLY, -1.05), (0.80, 0.49, rz(0.49))
    poly(g, [[c, d, mir(d), mir(c)]], (0, -1, 0))
    poly(g, [[d, e, mir(e), mir(d)]], (0, -1, -0.4))
    for s in (1, -1):
        m = (lambda p: p) if s > 0 else mir
        o = (s, 0, 0)
        # omuz yüzleri
        poly(g, [[m(C0), m(C1), m(S1), m(S0)]], (s * 0.25, 1, 0))
        poly(g, [[m(C1), m(C2), m(S1)]], (s * 0.2, 1, 0))
        poly(g, [[m(C2), m(S2), m(S1)]], (s * 0.2, 1, 0.1))
        # yan duvar (gizli yüz elemesinde korunur)
        n0 = len(g.F)
        w0, w1 = (side_x(YF), YF, 4.10), (side_x(YF), YF, rz(YF))
        # (yan levhanın arkası boş bırakılır: duvar yalnız önde, arkada ve yarıkların arkasında)
        wy = lambda y, z: (side_x(y), y, z)
        # (öne inen levha kenarının üstünde duvar görünür: z 2.62'den öne kenarın 6 cm altına kadar sürer)
        poly(g, [[m(S1), m(S2), m(N), m(w0), m(wy(YF, 3.24)), m(wy(1.42, 3.24)), m(wy(1.55, 2.62))]], o)
        poly(g, [[m(S0), m((1.41, 1.6208, -1.31)), m(wy(YF, -1.31)), m(w1)]], o)
        for (z0, z1, y0, y1) in SLOTS[:3]:
            poly(g, [[m(wy(1.15, z0 - 0.09)), m(wy(1.15, z1 + 0.09)), m(wy(1.575, z1 + 0.09)), m(wy(1.575, z0 - 0.09))]], o)
        for (z0, z1) in PENTA:
            poly(g, [[m(wy(1.335, z0 - 0.08)), m(wy(1.335, z1 + 0.08)), m(wy(1.60, z1 + 0.08)), m(wy(1.60, z0 - 0.08))]], o)
        g.koru = getattr(g, 'koru', set()) | {tuple(f) for f in g.F[n0:]}
        # sponson tabanı
        poly(g, [[m((XL, NOSE[1], NOSE[0])), m(N), m(w0), m((XL, YF, 4.10))]], (0, -1, 0.3))
        poly(g, [[m((XL, YF, 4.10)), m(w0), m((side_x(YF), YF, 3.89)), m((1.441, YF, 3.89)), m((1.441, YF, -1.372)), m((side_x(YF), YF, -1.372)), m(w1), m((XL, YF, rz(YF)))]], (0, -1, 0))
        # alt gövde yanı ve alt köşe pahı
        poly(g, [[m((XL, YF, 4.10)), m((XL, NOSE[1], NOSE[0])), m((XL, 0.674, 4.03)), m((XL, 0.50, 3.70)), m((XL, 0.49, -1.05)),
                  m((XL, 0.62, rz(0.62))), m((XL, YF, rz(YF)))]], o)
        poly(g, [[m((XL, 0.50, 3.70)), m((XL, 0.49, -1.05)), m((0.80, BELLY, -1.05)), m((0.80, BELLY, 3.43))]], (s, -0.9, 0))
        poly(g, [[m((XL, 0.49, -1.05)), m((XL, 0.62, rz(0.62))), m((0.80, 0.49, rz(0.49))), m((0.80, BELLY, -1.05))]], (s, -0.9, -0.3))
    # arka levha: tek düzlem
    P = [C0, S0, (side_x(YF), YF, rz(YF)), (XL, YF, rz(YF)), (XL, 0.62, rz(0.62)), (0.80, 0.49, rz(0.49))]
    poly(g, [P + [mir(p) for p in P[::-1]]], (0, -0.15, -1))


def bead(g, pts, n, w=0.006, h=0.0035, d=0.0015, tepe=True):
    """Düz kaynak dikişi: noktalar boyunca n yönüne bakan ince boncuk (tepe: ortası h kadar kabarık iki yüz; değilse köşeyi örten tek yüz)."""
    P = [Vector(p) for p in pts]
    n = Vector(n).normalized()
    A, B, C = [], [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nn = (n - t * n.dot(t)).normalized()
        s = t.cross(nn)
        A.append(p + s * w - nn * d)
        B.append(p + nn * h)
        C.append(p - s * w - nn * d)
    bm = bmesh.new()
    L = [[bm.verts.new(q) for q in r] for r in ((A, B, C) if tepe else (A, C))]
    for U, V in zip(L, L[1:]):
        for i in range(len(P) - 1):
            f = bm.faces.new((U[i], U[i + 1], V[i + 1], V[i]))
            f.normal_update()
            if f.normal.dot(n) < 0:
                f.normal_flip()
    g.put(bm, None, PAINT, P_WELD, lvl=1)


def hull_welds(g):
    """Kaynak dikişleri: tavan kırığı, ön köşe üçgenleri, omuz ve buzağı kenarı, burun."""
    C0, C1, C2 = [Vector(p) for p in CR]
    S0, S1, S2 = [Vector(p) for p in SH]
    k = lambda p, q: (p, p.lerp(q, 0.5), q)
    for s in (1, -1):
        m = (lambda p: Vector(p)) if s > 0 else (lambda p: Vector(mir(p)))
        N = Vector((side_x(NOSE[1]), NOSE[1], NOSE[0]))
        bead(g, [m(C0), m(C1), m(C2)], (s * 0.12, 1, 0.02))
        bead(g, [m(C2), m(S2)], (s * 0.12, 1, 0.12))
        # köşelerde iki yüze oturan tek yüz (d < 0: köşenin dışında)
        bead(g, [m(S0), m(S1), m(S2)], (s * 1, 1, 0), 0.0055, 0, 0.0030, False)
        bead(g, [m(q) for q in k(S2, N)], (s * 0.75, 0.42, 0.52), 0.0055, 0, 0.0030, False)
        bead(g, [m(S0), m((side_x(1.0), 1.0, rz(1.0)))], (s * 1, 0, -1), 0.0055, 0, 0.0030, False)
    bead(g, [S2, mir(S2)], (0, 0.90, 0.42), 0.0065, 0.0025, 0.0022)
    bead(g, [(0.92, NOSE[1], NOSE[0]), (-0.92, NOSE[1], NOSE[0])], (0, 0.1, 1), 0.0060, 0, 0.0020, False)


# ---------------------------------------------------------------- yan levha (dolap sacı) ve etek
PANEL_X = 1.455
SLOTS = [(1.59, 1.72, 1.212, 1.51), (2.165, 2.295, 1.212, 1.51), (2.738, 2.872, 1.212, 1.458), (3.303, 3.4235, 1.212, 1.359)]
PENTA = [(-1.022, -0.843), (-0.438, -0.271)]
KNOBS = [-1.353, -1.142, -0.323, 0.521, 1.349, 2.19, 3.025, 3.844]
SLOPE = 0.2304                     # öne inen üst kenarın eğimi


def _ytop(z, y0=1.608, z0=2.668):
    return y0 - max(0.0, z - z0) * SLOPE


def side_panel(g):
    """Sol yanın dış levhası (sağ için aynala): omuz kenarına bağlı üst dudak, onun altında öne kadar inen V kesitli presli
    oluk, kuyrukta ikinci oluk, dört dikey yarık (arkası gövde), iki beşgen pencere, sırtlı ray, altta içerlek etek ve kilitleri."""
    X, dp, bk = PANEL_X, 0.016, 0.0185
    out = [(-1.645, 1.496), (-1.284, 1.606), (2.668, 1.606), (4.052, _ytop(4.052) - 0.002), (4.045, 1.25), (3.925, 1.118), (-1.418, 1.118), (-1.405, 1.243), (-1.641, 1.436)]
    # oluklar: üst çizgi, vadi, alt çizgi (aynı sayıda nokta)
    zs = [-1.166, 2.668, 4.020]
    f = lambda dy, z0: [(z, _ytop(z, 1.608, z0) - dy) for z in zs]
    g1 = (f(0.013, 2.670), f(0.030, 2.667), f(0.052, 2.662), (-1.184, 1.577), (4.032, _ytop(4.032) - 0.034))
    ux, uy = (-1.324 + 1.606) / 0.292, (1.584 - 1.506) / 0.292
    tl = lambda k: [(-1.612 + ux * d + uy * k, 1.503 + uy * d - ux * k) for d in (0.0, 0.288)]
    g2 = (tl(0.0), tl(0.016), tl(0.036), (-1.627, 1.482), (-1.315, 1.567))
    holes = [rrect(z0, y0, z1, y1, 0.008, 1) for (z0, z1, y0, y1) in SLOTS]
    for (z0, z1) in PENTA:
        zm = (z0 + z1) / 2
        holes.append([(z0, 1.532), (z0, 1.474), (zm - 0.040, 1.402), (zm + 0.040, 1.402), (z1, 1.474), (z1, 1.532)][::-1])
    loops = [out] + holes + [a + [e1] + c[::-1] + [e0] for (a, v, c, e0, e1) in (g1, g2)]
    c3 = lambda lp, x: [(x, p[1], p[0]) for p in lp]
    poly(g, [c3(lp, X) for lp in loops], (1, 0, 0))
    for (a, v, c, e0, e1) in (g1, g2):
        A, V, C = c3([e0] + a + [e1], X), c3([e0] + v + [e1], X - dp), c3([e0] + c + [e1], X)
        V[0], V[-1] = A[0], A[-1]
        strip(g, A, V, (1, -0.9, 0))
        strip(g, V, C, (1, 0.9, 0))
    # kenar kalınlığı ve delik ağızları (12 mm sac)
    ring = lambda lp, sgn, lv: strip(g, c3(lp + lp[:1], X), c3(lp + lp[:1], X - 0.012),
                                     lambda q, c0=(sum(p[0] for p in lp) / len(lp), sum(p[1] for p in lp) / len(lp)): Vector((0, q.y - c0[1], q.z - c0[0])) * sgn, lvl=lv)
    for h in holes:
        ring(h, -1, 1)
    ed = c3([out[8], out[0], out[1]], X)
    strip(g, ed, [(p[0] - bk, p[1], p[2]) for p in ed], (0, 0.9, -1), lvl=1)
    ed = c3([out[3], out[4], out[5]], X)
    strip(g, ed, [(p[0] - bk, p[1], p[2]) for p in ed], (0, 0, 1), lvl=1)
    ed = c3([out[6], out[7], out[8]], X)
    strip(g, ed, [(p[0] - bk, p[1], p[2]) for p in ed], (0, -0.9, -1), lvl=1)
    for lp in ([(-1.646, 1.504), (-1.400, 1.577), (-1.400, 1.240), (-1.641, 1.436)], [(3.60, _ytop(3.60) + 0.0036), (4.052, _ytop(4.052) + 0.0036), (4.045, 1.25), (3.925, 1.118), (3.60, 1.118)]):
        poly(g, [c3(lp, X - bk)], (-1, 0, 0))
    # levha ile gövde arasındaki boşluğun kapakları: arkada ve önde
    n0 = len(g.F)
    xb = X - bk + 0.0005
    B = [(1.4388, 1.000, -1.3768), (1.4388, 1.117, -1.3946), (xb, 1.119, -1.4160), (xb, 1.243, -1.4025), (xb, 1.290, rz(1.290) + 0.003), (xb, 1.560, rz(1.560) + 0.003)]
    strip(g, [(side_x(p[1]), p[1], rz(p[1]) + 0.003) for p in B], B, (0, -0.1, -1))
    B = [(1.439, 1.000, 3.890), (xb, 1.118, 3.917), (xb, 1.250, 4.037), (xb, _ytop(4.050) + 0.0024, 4.050)]
    strip(g, [(side_x(p[1]) - 0.002, p[1], p[2]) for p in B[:3]] + [(1.3972, _ytop(4.050) + 0.0100, 4.050)], B, (0, 0.1, 1))
    # buzağının üstünde kalan parça: üst flanşın iç kenarından gövdeye inen iç yüz
    poly(g, [[(1.3990, _ytop(3.715) + 0.0112, 3.715), (1.3972, _ytop(4.050) + 0.0112, 4.050), (side_x(1.25) - 0.002, 1.250, 4.037), (side_x(1.18) - 0.002, 1.176, 3.975)]], (-1, 0.1, 0))
    # yarık ve pencerelerin tabanı (yukarıdan bakınca gövdenin içi görünmesin)
    for (z0, z1, y0) in [(q[0], q[1], q[2]) for q in SLOTS] + [(q[0], q[1], 1.402) for q in PENTA]:
        poly(g, [[(side_x(y0) - 0.002, y0 - 0.003, z0 - 0.03), (side_x(y0) - 0.002, y0 - 0.003, z1 + 0.03), (X - 0.011, y0 - 0.003, z1 + 0.03), (X - 0.011, y0 - 0.003, z0 - 0.03)]], (0, 1, 0))
    # omuz levhasının kenarı: üst flanşla arasındaki ince aralığı kapatır
    strip(g, [(1.4098, 1.6212, -1.312), (1.4098, 1.6125, 2.625)], [(1.4098, 1.6084, -1.312), (1.4098, 1.6084, 2.625)], (1, 0, 0))
    yt = _ytop(4.052) - 0.002
    poly(g, [[(X, yt, 4.0525), (xb, yt, 4.0525), (xb, yt + 0.0042, 4.0525)]], (0, 0, 1))
    g.koru = getattr(g, 'koru', set()) | {tuple(f) for f in g.F[n0:]}
    # omuzdan dudağa dönen üst flanş
    a = [(1.4120, 1.516, -1.655), (1.4040, 1.6095, -1.300), (1.4040, 1.6095, 2.670), (1.3970, _ytop(4.055) + 0.010, 4.055)]
    b = [(X, 1.496, -1.645), (X, 1.606, -1.284), (X, 1.606, 2.668), (X, _ytop(4.052) - 0.002, 4.052)]
    strip(g, a, b, (0.3, 1, 0))
    strip(g, a[:2], [(p[0], p[1] - 0.012, p[2]) for p in a[:2]], (-1, 0.05, 0), lvl=1)
    # sırtlı ray ve altındaki düz bant
    prof = [(X - 0.002, 1.208), (X + 0.005, 1.207), (X + 0.019, 1.181), (X + 0.019, 1.174), (X + 0.005, 1.151), (X + 0.007, 1.146), (X + 0.007, 1.117), (X - 0.002, 1.114)]
    prism(DropL(g, lambda n, c: n.x < -0.9), prof, -1.345, 3.874, 'xy')
    # etek: içerlek
    side_sheet(g, X - 0.010, [(-1.396, 1.124), (3.93, 1.124), (3.895, 0.993), (-1.376, 0.993)][::-1], (), 0.006)
    with g.lvl(1):
        for z in KNOBS:
            # çeyrek tur kilit: kare pul, mil ve altıgen baş
            boxr(DropL(g, lambda n, c: n.x < -0.9), X - 0.012, X - 0.004, 1.078, 1.112, z - 0.017, z + 0.017)
            lathe_sec(g, (X - 0.004, 1.095, z), 'x', [(0.0125, 0.0), (0.0125, 0.007), (0.0085, 0.009), (0.0085, 0.013), (0.0, 0.013)], 8)
            with g.lvl(2):
                nt(g, (X + 0.009, 1.095, z), (1, 0, 0), 0.021, 0.009)
    with g.lvl(2):
        for z in (-1.133, -0.262, 0.604, 1.478, 2.42):        # levha vidaları
            rvt(g, (X, 1.546, z), (1, 0, 0), 0.0085)
        # kuyrukta levhayı gövdeye bağlayan köşebent
        boxr(g, 1.405, X - 0.012, 1.24, 1.30, -1.440, -1.424)


# ================================================================ yürüyüş takımı
XC = 1.197                        # palet ortası
WZ = [2.823, 2.038, 1.248, 0.394, -0.4515]     # yol tekerlekleri (önden arkaya)
WY = 0.393
RT = 0.326                        # lastik dış yarıçapı
SPR = (3.685, 0.636)              # cer dişlisi (z, y)
TEETH = 11
IDL = (-1.12, 0.504)              # avara
RI = 0.237
PITCH_T = 0.150
SPEC = T.TrackSpec(pitch=PITCH_T, width=0.396, ein=0.010, eout=0.008, grouser=0.0, horn=(0.10, 0.032, 0.048), knuckle=0.0245)
BANDW = 0.112
TOP = [((WZ[0], WY + 0.360), 0.022)] + [((z, WY + 0.360), 0.010) for z in WZ[1:]] + [(None, 0.004)]
_pins = None


def pins():
    """Palet pimleri (z, y), gerçek adım ve cer dişlisinin adım yarıçapı."""
    global _pins
    if _pins is None:
        nodes = [(IDL, RI + 0.034, 0.0)] + [((z, WY), RT + 0.034, 0.0) for z in WZ[::-1]] + [(SPR, ('S', TEETH), 0.0)]
        P, pitch, nd = T.track_pins(nodes, SPEC, iters=6, top=TOP)
        _pins = (P, pitch, nd[-1][1])
    return _pins


# bakla biçimleri: yerel X enine, Y palet boyunca (+ yürüyüş yönü), Z dışa
_PADO = [(-0.100, -0.034), (-0.078, -0.056), (0.078, -0.056), (0.100, -0.034), (0.100, 0.041), (0.047, 0.041), (0.031, 0.062),
         (-0.031, 0.062), (-0.047, 0.041), (-0.100, 0.041)]
_TRAY = [(-0.111, -0.038), (-0.084, -0.066), (0.084, -0.066), (0.111, -0.038), (0.111, 0.052), (0.056, 0.052), (0.040, 0.070),
         (-0.040, 0.070), (-0.056, 0.052), (-0.111, 0.052)]
_EARO = [(0.133, 0.064), (0.133, -0.052), (0.153, -0.044), (0.199, 0.044), (0.199, 0.064)][::-1]
_EARI = [(0.147, 0.046), (0.147, -0.024), (0.152, -0.024), (0.184, 0.046)][::-1]


def _ear(g, s):
    """Baklanın yanındaki üçgen kulak (s: yerel X yönü): pim kovanına doğru kalınlaşan kol; iki yüzü, çevre duvarı ve deliğin
    içi kurulur (pimin örttüğü dış kenar görünmez)."""
    O, I = [(s * p[0], p[1]) for p in _EARO], [(s * p[0], p[1]) for p in _EARI]
    h = lambda y: 0.0080 + (y + 0.052) * 0.100
    W = [(s * p[0], p[1]) for p in ((0.133, 0.064), (0.133, -0.052), (0.153, -0.044), (0.199, 0.044), (0.199, 0.064))]
    for q in (1, -1):
        poly(g, [[(p[0], p[1], q * h(p[1])) for p in O], [(p[0], p[1], q * h(p[1])) for p in I]], (0, -0.0995 , 0.995 * q), TRACK_C, STEEL)
    kenar = lambda L, out: strip(g, [(p[0], p[1], h(p[1])) for p in L], [(p[0], p[1], -h(p[1])) for p in L], out, TRACK_C, STEEL)
    kenar(W[:2], (-s, 0, 0))
    kenar(W[1:], (s, -0.45, 0))
    kenar([(s * 0.184, 0.046), (s * 0.147, 0.046), (s * 0.147, -0.024)], lambda c: Vector((s * 0.1625 - c.x, 0.012 - c.y, 0)))
    kenar([(s * 0.152, -0.024), (s * 0.184, 0.046)], (-s, 0.45, 0))


def shoe(g, ic=True):
    """Tek palet baklası: yerel X enine, Y palet boyunca, Z dışa (pabuç dışta, kılavuz dişi içte). Parçalar az UV adalı kurulur
    (iki yanda yüz seksen bakla var). ic: gövdeye bakan kulak da kurulur (tekerleklerin arkasında görünmez)."""
    # pim ve iki ucundaki burç: boydan boya sekizgen mil, uçta çukur baş
    with g.at(Tr(0, PITCH_T / 2, 0) @ Rx(math.pi / 8)):
        lathe_sec(g, (0, 0, 0), 'x', [(0.0236, -0.1935), (0.0236, 0.1935)], 8, 1, TRACK_C, STEEL)
        for s in (1, -1):
            with g.at(Matrix.Diagonal((s, 1, 1, 1))):
                lathe_sec(g, (0, 0, 0), 'x', [(0.0236, 0.1935), (0.0140, 0.1970), (0.0, 0.1922)], 8, 1, TRACK_C, STEEL)
    # lastik pabuç: kenarları yatık yastık
    frust(g, inset(_PADO, -0.005), 0.0130, 0.0330, 0.0235, PAD_C, RUBBER)
    # kılavuz dişi: uca incelen bıçak
    bm = bmesh.new()
    B = [bm.verts.new(v) for v in ((-0.016, -0.0185, -0.0095), (0.016, -0.0185, -0.0095), (0.016, 0.0185, -0.0095), (-0.016, 0.0185, -0.0095))]
    U = [bm.verts.new(v) for v in ((0.0, -0.0105, -0.116), (0.0, 0.0105, -0.116))]
    for q in ((B[0], B[1], U[0]), (B[1], B[2], U[1], U[0]), (B[2], B[3], U[1]), (B[3], B[0], U[0], U[1])):
        f = bm.faces.new(q)
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - Vector((0, 0, -0.03))) < 0:
            f.normal_flip()
    g.put(bm, TRACK_C, STEEL)
    # pabuç çanağı ve iki yandaki üçgen kulaklar (yerdeki baklanın alta bakan yüzü kurulmaz)
    g2 = DropIf(g, lambda n, c: n.y < -0.85 and c.y < 0.09)
    with g.lvl(2):
        frust(g2, _TRAY, 0.0108, 0.0205, 0.0098, TRACK_C, STEEL)
        for s in ((1, -1) if ic else (1,)):
            _ear(g2, s)


def track(g):
    """Sol palet: düzey 0 sürekli bant (lastiklerin bastığı çelik gövde), düzey 1 pimler, lastik pabuç ve kılavuz dişi, düzey 2
    pim burçları, pabuç çanağı ve iki yandaki üçgen kulaklar (cer dişleri aralarından görünür)."""
    P, pitch, Rp = pins()
    n = len(P)
    sec = [(-BANDW, 0.0112), (BANDW, 0.0112), (BANDW - 0.012, -0.010), (-BANDW + 0.012, -0.010)]
    rings = []
    for i in range(n):
        u = (P[(i + 1) % n] - P[i - 1]).normalized()
        nn = Vector((u.y, -u.x))
        rings.append([(XC + a, P[i].y + b * nn.y, P[i].x + b * nn.x) for (a, b) in sec])
    step = 6
    for i0 in range(0, n, step):
        bm = bmesh.new()
        R_ = [[bm.verts.new(p) for p in rings[(i0 + j) % n]] for j in range(min(step, n - i0) + 1)]
        for A, B in zip(R_, R_[1:]):
            for k in range(4):
                k2 = (k + 1) % 4
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # açık uçlu şeritte yön: dış yüz pim çizgisinden uzağa bakmalı
        c = Vector((XC, (P[i0].y + P[(i0 + 1) % n].y) / 2, (P[i0].x + P[(i0 + 1) % n].x) / 2))
        f0 = max(bm.faces, key=lambda f: -(f.calc_center_median() - c).length)
        if f0.normal.dot(f0.calc_center_median() - c) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        g.put(bm, TRACK_C, STEEL)
    for i in range(n):
        p0, p1 = P[i], P[(i + 1) % n]
        u = (p1 - p0).normalized()
        nn = Vector((u.y, -u.x))
        c = (p0 + p1) / 2
        M = frame_of(Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x)), (XC, c.y, c.x))
        with g.at(M), g.lvl(1):
            shoe(g, not (-0.95 < c.x < 3.30 and (c.y < 0.06 or c.y > 0.66)))
    return n


def _tyre(g, x0, x1, R, ri, n, lvl=None, col=TYRE_C, ch=(1, 1)):
    """Lastik bandaj: x0 < x1 (yerel t ekseni dünya x'i); iç yarıçap ri."""
    a = [(R - 0.009, x0), (R, x0 + 0.010)] if ch[0] else [(R, x0)]
    b = [(R, x1 - 0.010), (R - 0.009, x1)] if ch[1] else [(R, x1)]
    lathe_sec(g, (0, 0, 0), 'x', [(ri, x0)] + a + b + [(ri, x1)], n, 4, col, RUBBER, lvl=lvl)


def road_wheel(g, z, i):
    """Çift yol tekerleği: dolgu lastikler, dışta yüksek çelik jant çemberi, düz çanak disk, 12 küçük jant cıvatası, 8 bijon,
    altı cıvatalı flanş ve yuvarlak göbek kapağı; arada kılavuz dişinin geçtiği oluk."""
    a0 = 0.35 + i * 0.77
    with g.at(Tr(0, WY, z)):
        _tyre(g, XC + 0.030, XC + 0.125, RT, 0.290, 36, ch=(0, 1))
        x = XC + 0.125
        lathe_sec(g, (0, 0, 0), 'x', [(0.3010, x - 0.0010), (0.2895, x + 0.0090), (0.2845, x + 0.0115), (0.2780, x + 0.0100), (0.2690, x + 0.0005),
                                      (0.262, x - 0.002), (0.110, x + 0.005), (0.086, x + 0.005)], 36)
        lathe_sec(g, (0, 0, 0), 'x', [(0.088, x + 0.004), (0.087, x + 0.024), (0.082, x + 0.028), (0.063, x + 0.028), (0.060, x + 0.033),
                                      (0.0575, x + 0.058), (0.050, x + 0.069), (0.036, x + 0.073), (0.022, x + 0.071), (0.0, x + 0.067)], 20)
        with g.lvl(1):
            # içteki teker: sırt ve oluğa bakan yüz; oluğun dibi; gövdeye bakan yanı yalnız son tekerlekte (kuyruğun altından) görünür
            lathe_sec(g, (0, 0, 0), 'x', [(RT, XC - 0.125), (RT, XC - 0.030), (0.284, XC - 0.030)], 24, 4, TYRE_C, RUBBER)
            lathe_sec(g, (0, 0, 0), 'x', [(0.285, XC - 0.031), (0.285, XC + 0.031)], 24, 1, 0x2C2B28)
            with g.lvl(1 if i % 7 == 4 else 2):
                lathe_sec(g, (0, 0, 0), 'x', [(0.286, XC - 0.125), (RT, XC - 0.125)], 24, 1, TYRE_C, RUBBER)
                lathe_sec(g, (0, 0, 0), 'x', [(0.0, XC - 0.122), (0.286, XC - 0.122)], 24)
        with g.lvl(2):
            for k in range(8):
                a = a0 + 2 * math.pi * k / 8
                nt(g, (x + 0.0045, 0.112 * math.sin(a), 0.112 * math.cos(a)), (1, 0, 0), 0.031, 0.016, washer=True, tam=True)
            for k in range(12):
                a = a0 * 1.7 + 2 * math.pi * k / 12
                nt(g, (x - 0.0018, 0.2600 * math.sin(a), 0.2600 * math.cos(a)), (1, 0, 0), 0.0190)
            for k in range(6):
                a = a0 * 0.6 + 2 * math.pi * k / 6
                nt(g, (x + 0.028, 0.0725 * math.sin(a), 0.0725 * math.cos(a)), (1, 0, 0), 0.0135, 0.008)


def idler(g):
    """Avara: çift disk, ince lastik bandaj, on hafifletme deliği (arkası görünür), altı/sekiz cıvatalı göbek."""
    z, y = IDL
    with g.at(Tr(0, y, z)):
        for s in (1, -1):
            x0, x1 = (XC + 0.030, XC + 0.125) if s > 0 else (XC - 0.125, XC - 0.030)
            with g.lvl(0 if s > 0 else 1):
                _tyre(g, x0, x1, RI, 0.212, 32 if s > 0 else 24, ch=(0, 1) if s > 0 else (0, 0))
                xo = XC + s * 0.120
                hl = [circle(0.129 * math.cos(0.2 + 2 * math.pi * k / 10), 0.129 * math.sin(0.2 + 2 * math.pi * k / 10), 0.0215, 8) for k in range(10)]
                f3 = lambda lp, xx: [(xx, q[1], q[0]) for q in lp]
                poly(g, [f3(circle(0, 0, 0.196, 32), xo)] + [f3(h, xo) for h in hl], (s, 0, 0))
                if s < 0:
                    poly(g, [f3(circle(0, 0, 0.213, 24), xo + 0.014)] + [f3(h, xo + 0.014) for h in hl], (1, 0, 0), 0x2C2B28)
                    lathe_sec(g, (0, 0, 0), 'x', [(0.2125, XC - 0.030), (0.2125, xo + 0.013)], 24, 1, 0x2C2B28)
                if s > 0:
                    lathe_sec(g, (0, 0, 0), 'x', [(0.214, xo + 0.001), (0.214, xo + 0.014), (0.206, xo + 0.016), (0.198, xo + 0.013), (0.196, xo)], 32)
                else:
                    lathe_sec(g, (0, 0, 0), 'x', [(0.196, xo), (0.214, xo - 0.006)], 24)
            with g.lvl(2):
                for h in hl:
                    # delik duvarı (12 mm sac)
                    A = f3(h + h[:1], xo)
                    B = [(p[0] - s * 0.014, p[1], p[2]) for p in A]
                    cc = Vector((xo, sum(p[1] for p in h) / 8, sum(p[0] for p in h) / 8))
                    strip(g, A, B, lambda c, cc=cc: Vector((0, cc.y - c.y, cc.z - c.z)))
        x = XC + 0.120
        lathe_sec(g, (0, 0, 0), 'x', [(0.082, x - 0.001), (0.081, x + 0.022), (0.076, x + 0.026), (0.062, x + 0.026), (0.059, x + 0.031),
                                      (0.056, x + 0.056), (0.048, x + 0.067), (0.034, x + 0.071), (0.020, x + 0.069), (0.0, x + 0.066)], 20)
        with g.lvl(1):
            lathe_sec(g, (0, 0, 0), 'x', [(0.075, XC - 0.119), (0.075, XC + 0.119)], 16)
        with g.lvl(2):
            for k in range(8):
                a = 0.2 + 2 * math.pi * k / 8
                nt(g, (x, 0.099 * math.sin(a), 0.099 * math.cos(a)), (1, 0, 0), 0.027, 0.015, tam=True)
            for k in range(6):
                a = 0.5 + 2 * math.pi * k / 6
                nt(g, (x + 0.026, 0.069 * math.sin(a), 0.069 * math.cos(a)), (1, 0, 0), 0.013, 0.008)
        # aks kolu ve palet gerdiricisi gövdeye
        with g.lvl(1):
            cyl(g, ((0.935 + XC - 0.12) / 2, 0, 0), 0.045, XC - 0.12 - 0.935, 'x', n=12, caps=False)
            cylp(g, (1.01, 0, 0), (1.01, 0.03, 0.27), 0.042, n=10)
            cyl(g, (0.965, 0.03, 0.27), 0.062, 0.09, 'x', n=14, bev=0.006)
            cylp(g, (1.01, 0.02, 0.07), (1.01, 0.055, 0.34), 0.030, n=10)
            cylp(g, (1.01, 0.055, 0.34), (1.01, 0.075, 0.50), 0.019, 0x4A4B48, STEEL, n=8)
            cyl(g, (0.965, 0.077, 0.51), 0.045, 0.09, 'x', n=12, bev=0.005)


def _tooth_ring(R0, Rt, ra, rc, phase, narc=6):
    """Zincir dişlisi dış çizgisi (z, y): dişler arasında ra yarıçaplı çukur (merkezi rc'de), diş ucu Rt. phase: bir çukurun açısı."""
    out = []
    da = 2 * math.pi / TEETH
    # çukur yayının uç çemberiyle kesişme yarı açısı
    cosb = (Rt * Rt + rc * rc - ra * ra) / (2 * Rt * rc)
    hb = math.acos(max(-1, min(1, cosb)))
    for k in range(TEETH):
        a = phase + k * da
        cx, cy = rc * math.cos(a), rc * math.sin(a)
        p0 = (Rt * math.cos(a - hb), Rt * math.sin(a - hb))
        p1 = (Rt * math.cos(a + hb), Rt * math.sin(a + hb))
        b0 = math.atan2(p0[1] - cy, p0[0] - cx)
        b1 = math.atan2(p1[1] - cy, p1[0] - cx)
        while b1 > b0:
            b1 -= 2 * math.pi
        for j in range(narc + 1):
            b = b0 + (b1 - b0) * j / narc
            out.append((cx + ra * math.cos(b), cy + ra * math.sin(b)))
    return out


def sprocket(g):
    """Cer dişlisi: 11 dişli iki çember (dişler baklanın pabuçla kulak arasındaki boşluğundan çıkar), dış çemberin içinde 11
    kaburgalı ve 11 pencereli çanak göbek, 11 çember cıvatası, 12 göbek cıvatası, ortada altı küçük cıvatalı kapak."""
    P, pitch, Rp = pins()
    ph = T.sprocket_phase(P, SPR, Rp)
    z, y = SPR
    da = 2 * math.pi / TEETH
    x = XC + 0.133
    with g.at(Tr(0, y, z)):
        ring = _tooth_ring(0, 0.289, 0.060, 0.2815, ph)
        wav = []
        for k in range(TEETH):
            a = ph + (k + 0.5) * da
            for (t, r) in ((-0.5, 0.196), (-0.27, 0.194), (-0.13, 0.180), (0.13, 0.180), (0.27, 0.194)):
                wav.append((r * math.cos(a + t * da), r * math.sin(a + t * da)))
        for (x0, x1, lv) in ((XC + 0.111, XC + 0.133, 0), (XC - 0.133, XC - 0.111, 1)):   # çanakla kulak arasındaki boşluk
            with g.lvl(lv):
                plate(g, ring, [wav if lv == 0 else circle(0, 0, 0.17, 22)], x0, x1, 'zy', bev=0.0)
        # çanak: pencereli halka (tek yüz) ve çembere yükselen etek
        xd = x - 0.020
        f3 = lambda lp, xx: [(xx, q[1], q[0]) for q in lp]
        win = []
        for k in range(TEETH):
            a = ph + k * da
            c, s = math.cos(a), math.sin(a)
            q = rrect(0.134, -0.0165, 0.166, 0.0165, 0.007, 1)
            win.append([(p[0] * c - p[1] * s, p[0] * s + p[1] * c) for p in q])
        poly(g, [f3(circle(0, 0, 0.186, 44), xd)] + [f3(w, xd) for w in win], (1, 0, 0))
        lathe_sec(g, (0, 0, 0), 'x', [(0.199, xd + 0.001), (0.186, xd)], 44)
        # göbek plakası: basamaklı
        lathe_sec(g, (0, 0, 0), 'x', [(0.128, xd), (0.126, xd + 0.010), (0.114, xd + 0.012), (0.113, xd + 0.024), (0.110, xd + 0.027),
                                      (0.066, xd + 0.027), (0.063, xd + 0.022), (0.0, xd + 0.022)], 30)
        with g.lvl(1):
            lathe_sec(g, (0, 0, 0), 'x', [(0.176, XC - 0.107), (0.176, XC + 0.107)], 24, 2, 0x2C2B28)
            poly(g, [f3(circle(0, 0, 0.180, 22), xd - 0.034)], (1, 0, 0), 0x1E1D1B, BLACK)
            lathe_sec(g, (0, 0, 0), 'x', [(0.1745, xd - 0.0005), (0.1745, xd - 0.034)], 22, 2, 0x1E1D1B, BLACK)      # pencerenin içi
            # kaburgalar: göbekten çember cıvatasına
            for k in range(TEETH):
                a = ph + (k + 0.5) * da
                with g.at(Rx(-a)):
                    prism(g, [(0.112, -0.0055), (0.190, -0.0045), (0.190, 0.0045), (0.112, 0.0055)],
                          xd, xd + 0.012, 'zy')
        with g.lvl(2):
            for k in range(TEETH):
                a = ph + (k + 0.5) * da
                nt(g, (x, 0.198 * math.sin(a), 0.198 * math.cos(a)), (1, 0, 0), 0.026, 0.014, tam=True)
                w = win[k]
                A = f3(w + w[:1], xd)
                B = [(p[0] - 0.012, p[1], p[2]) for p in A]
                cc = Vector((xd, sum(p[1] for p in w) / len(w), sum(p[0] for p in w) / len(w)))
                strip(g, A, B, lambda c, cc=cc: Vector((0, cc.y - c.y, cc.z - c.z)))
            for k in range(12):
                a = 0.1 + 2 * math.pi * k / 12
                nt(g, (xd + 0.027, 0.088 * math.sin(a), 0.088 * math.cos(a)), (1, 0, 0), 0.030, 0.017, washer=True, tam=True)
            for k in range(6):
                a = 0.4 + 2 * math.pi * k / 6
                nt(g, (xd + 0.022, 0.054 * math.sin(a), 0.054 * math.cos(a)), (1, 0, 0), 0.0155, 0.009)


FD_C = (3.800, 0.652)             # son dişli gövdesi (ön alt köşedeki tambur) merkezi
FD_R = 0.236


def final_drive(g):
    """Son dişli kutusu: alt ön köşede gövdeye kaynaklı tambur, dışında cıvatalı büyük flanş, üstte giriş milinin yuvarlak kapağı."""
    z, y = FD_C
    # tambur: dış yüzey yayı (ön levhanın kaynağından altta karına)
    a0, a1 = math.radians(17), math.radians(-128)
    N = 12
    arc = [(z + FD_R * math.cos(a0 + (a1 - a0) * k / N), y + FD_R * math.sin(a0 + (a1 - a0) * k / N)) for k in range(N + 1)]
    A = [(XL + 0.002, p[1], p[0]) for p in arc]
    B = [(0.782, p[1], p[0]) for p in arc]
    strip(g, A, B, lambda c: Vector((0, c.y - y, c.z - z)))
    poly(g, [[(0.782, p[1], p[0]) for p in arc] + [(0.782, 0.62, 3.66), (0.782, 0.70, 3.95)]], (-1, 0, 0))
    with g.lvl(1):
        weld(g, [(0.782, arc[0][1], arc[0][0]), (XL, arc[0][1], arc[0][0])], 0.005)
        weld(g, [(0.90, p[1], p[0]) for p in arc], 0.0035)
    # dış flanş
    fl = [(3.500, 0.925), (3.540, 0.966), (3.600, 0.981), (3.662, 0.966), (3.720, 0.925), (3.880, 0.892), (3.975, 0.820), (4.032, 0.715),
          (4.040, 0.610), (3.995, 0.500), (3.905, 0.415), (3.770, 0.372), (3.610, 0.366), (3.548, 0.398), (3.505, 0.448), (3.476, 0.550),
          (3.476, 0.850)]
    prism(DropL(g, lambda n, c: n.x < -0.9), fl, XL, 0.952, 'zy')
    with g.lvl(1):
        lathe_sec(g, (0, 0.880, 3.600), 'x', [(0.066, 0.951), (0.064, 0.966), (0.052, 0.970), (0.050, 0.984), (0.036, 0.990), (0.0, 0.991)], 16)
        # dişli mili: flanştan cer göbeğine
        lathe_sec(g, (0, SPR[1], SPR[0]), 'x', [(0.205, 0.951), (0.200, 0.968), (0.150, 0.980), (0.140, XC - 0.106)], 24)
    with g.lvl(2):
        for (bz, by) in ((3.655, 0.950), (3.560, 0.952), (3.512, 0.885), (3.512, 0.688), (3.518, 0.566), (3.571, 0.450), (3.680, 0.398),
                         (3.820, 0.412), (3.935, 0.480), (4.002, 0.590), (4.002, 0.700), (3.950, 0.800), (3.860, 0.866)):
            nt(g, (0.952, by, bz), (1, 0, 0), 0.026, 0.015)


def suspension(g):
    """Burulma çubuğu yatakları (iki sıra cıvatalı tırtıklı flanş, ortada mil başı), yol kolları, 1. ve 5. tekerde amortisör,
    kolların üstünde takoz kulakları."""
    fz = [z + d for z, d in zip(WZ, (0.402, 0.400, 0.397, 0.370, 0.368))]
    for i, (zw, zf) in enumerate(zip(WZ, fz)):
        yf = 0.404
        with g.lvl(1):
            out = []
            for k in range(28):
                a = 2 * math.pi * k / 28
                r = 0.127 if k % 2 == 0 else 0.1165
                out.append((zf + r * math.cos(a), yf + r * math.sin(a)))
            prism(DropL(g, lambda n, c: n.x < -0.9), out, XL, 0.956, 'zy')
            lathe_sec(g, (0, yf, zf), 'x', [(0.062, 0.955), (0.058, 0.975), (0.056, 1.030), (0.046, 1.040), (0.0, 1.041)], 16)
            # yol kolu
            P0, P1 = Vector((1.012, yf, zf)), Vector((1.012, WY, zw))
            tube(g, [P0, P0.lerp(P1, 0.5), P1], 0.040, None, PAINT, n=8, caps=False)
            cyl(g, (1.012, WY, zw), 0.058, 0.118, 'x', n=14, bev=0.006)
        with g.lvl(2):
            for k in range(14):
                a = 2 * math.pi * k / 14
                nt(g, (0.956, yf + 0.107 * math.sin(a), zf + 0.107 * math.cos(a)), (1, 0, 0), 0.023, tam=False)
        # takoz kulağı: gövdeye cıvatalı üçgen levha ve pim
        zb, yb = zw + 0.222, 0.642
        with g.lvl(1):
            prism(DropL(g, lambda n, c: n.x < -0.9), [(zb + 0.095, yb - 0.052), (zb + 0.018, yb + 0.055), (zb - 0.055, yb + 0.055), (zb - 0.055, yb - 0.052)],
                  XL, 0.944, 'zy')
            cylp(g, (0.944, yb, zb), (1.02, yb, zb), 0.022, n=10)
        with g.lvl(2):
            nt(g, (1.02, yb, zb), (1, 0, 0), 0.026, 0.014)
            for (bz, by) in ((zb + 0.062, yb - 0.037), (zb - 0.036, yb + 0.036), (zb - 0.036, yb - 0.036)):
                nt(g, (0.944, by, bz), (1, 0, 0), 0.018, 0.010)
        if i in (0, 4):
            with g.lvl(1):
                A = Vector((1.022, WY + 0.045, zw + 0.075))
                B = Vector((1.022, 0.872, zw + 0.330))
                cylp(g, A, A.lerp(B, 0.58), 0.034, n=12)
                cylp(g, A.lerp(B, 0.54), B, 0.020, 0x4A4B48, STEEL, n=8)
                cylp(g, A.lerp(B, 0.80), B, 0.038, n=12)
                cyl(g, (0.985, B.y, B.z), 0.032, 0.11, 'x', n=10)
                cyl(g, (1.005, A.y, A.z), 0.030, 0.08, 'x', n=10)


def running_gear(g):
    """İki yanın yürüyüş takımı."""
    n = 0
    for m in (Matrix.Identity(4), SIDE):
        with g.at(m):
            n = track(g)
            for i, z in enumerate(WZ):
                road_wheel(g, z, i + (0 if m[0][0] > 0 else 7))
            idler(g)
            sprocket(g)
            final_drive(g)
            suspension(g)
    return n
