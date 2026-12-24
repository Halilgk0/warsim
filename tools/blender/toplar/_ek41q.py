# aa20q (2 cm Flakvierling 38) ve aa41 (8,8 cm Flak 41) için ortak yardımcılar (2026-12-23). Geometri yardımcılarının çoğu
# aa20.py'den kopyalandı (onun dosyası değişse de bu modeller bozulmasın), boya yardımcıları _pz4.py'nin Paint sınıfındaki
# yöntemlerden uyarlandı (kod burada ayrı). Yalnız aa20q.py ve aa41.py kullanır.
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
import toplar_kit as K
from toplar_kit import *

# ---------------------------------------------------------------- boyalı bağlantı elemanları
# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).


BIG_NUT = 0.02          # bu anahtar ağzından büyük somunlar kitin pahlı somunu; küçükler pahsız (pah oyunda görünmez)
COUNT = {}


def _cnt(k):
    COUNT[k] = COUNT.get(k, 0) + 1


def _nut6(g, c, n, s, h, col, cls, lvl):
    """Pahsız altıgen somun, alt yüzü yok (16 üçgen; kitinki pahlarla ~70)."""
    cyl(Drop(g, tuple(-n)), tuple(c + n * (h * 0.5)), s / math.sqrt(3), h, n, col, cls, n=6, lvl=lvl)


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _cnt('somun')
    if s >= BIG_NUT:
        K.hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)
        return
    h = h or s * 0.55
    n, c = Vector(normal).normalized(), Vector(c)
    if washer:
        cyl(Drop(g, tuple(-n)), tuple(c + n * (h * 0.12)), s * 0.82, h * 0.24, n, col, cls, n=10, lvl=lvl)
        c = c + n * (h * 0.24)
    _nut6(g, c, n, s, h, col, cls, lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    """Flanş cıvataları (kitinkiyle aynı yerleşim, ucuz somun)."""
    M = Tr(*c) @ frame(axis)
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        p = M @ Vector((R * math.cos(a), R * math.sin(a), 0))
        hexnut(g, p, M.to_3x3() @ Vector((0, 0, 1)), s, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        hexnut(g, p0.lerp(p1, k / max(1, n - 1)), normal, s, col=col, cls=cls, washer=False, lvl=lvl)


def rivet(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin, alçak kubbe (18 üçgen; kitinki 56)."""
    _cnt('percin')
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.74, r * 0.42), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


RED = 0x8B2621          # kırmızı işaret boyası (TM: kırmızı açı halkası, yağlama nipelleri)


FITS = []              # yağlama nipellerinin dünya yeri ve yönü (dinlenme duruşu): boya kancası çevrelerine gres lekesi koyar


def red_fitting(g, c, normal, s=0.009, lvl=2):
    """Basınçlı yağlama nipeli, kırmızı boyalı (TM E9-228 n48): altıgen gövde ve yuvarlak baş (~40 üçgen)."""
    _cnt('nipel')
    FITS.append((tuple(g.world(c)), tuple(g.wdir(normal))))
    with g.at(basis(c, normal, (0, 1, 0) if abs(Vector(normal).y) < 0.9 else (1, 0, 0))):
        cyl(Drop(g, (0, 0, -1)), (0, 0, s * 0.45), s * 0.62, s * 0.9, 'z', RED, PAINT, n=6, lvl=lvl)
        sphere(g, (0, 0, s * 1.05), s * 0.45, RED, PAINT, n=6, m=3, lvl=lvl)


# ---------------------------------------------------------------- seyreltmeye dayanıklı ekleme
class Split:
    """Kitin parçasını keskin kenarlarından (iki yüzün normalleri arası açı > deg) kopuk parçalar olarak ekler: ince kapalı
    levhada orta ve uzak görünüşün seyreltmesi iki yüzü birleştirip birini atmasın (aa57 dersi)."""

    def __init__(self, g, deg=60.0):
        self._g, self._c = g, math.cos(math.radians(deg))

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < self._c]
        if cut:
            bmesh.ops.split_edges(bm, edges=cut)
        self._g.put(bm, *a, **k)


class Drop:
    """Verilen yönlere bakan düz yüzleri silinmiş olarak ekler (başka parçanın içinde ya da yerde kalan gizli yüz: pişirmede
    kara kalır, uzak görünüşte açığa çıkar). Yönler geçerli dönüşümden önceki (yerel) eksende."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True, lvl=1):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de; arka yüzü silinir (aa20)."""
    old = g._lvl
    g._lvl = min(old, lvl)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, rivets=False, lvl=lvl)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rivet(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, 0xA8AAA6, BRIGHT, lvl=2)


def lerp(a, b, t):
    return a + (b - a) * t


def _inside(poly, z, y):
    c = False
    m = len(poly)
    for i in range(m):
        z1, y1 = poly[i]
        z2, y2 = poly[(i + 1) % m]
        if (y1 > y) != (y2 > y) and z < z1 + (y - y1) * (z2 - z1) / (y2 - y1):
            c = not c
    return c


def quads(g, qs, col=None, cls=PAINT, lvl=None, pat=None):
    """Dörtgenler (ya da çokgenler), her biri verilen dış yöne bakacak biçimde (açık kabuk)."""
    bm = bmesh.new()
    for ps, out in qs:
        f = bm.faces.new([bm.verts.new(p) for p in ps])
        f.normal_update()
        if f.normal.dot(Vector(out)) < 0:
            f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    g.put(bm, col, cls, pat, lvl=lvl)


def edge_band(g, pts, xa, xb, t, lvl=1, col=None, cls=PAINT, bead=False, poly=None, px=None):
    """Levha kenarının flanşı: (z, y) çizgisi boyunca x'te xa..xb, kalınlığı t (aa20'den). bead: kapalı yumuşak halka.
    poly ve px verilirse kenarı saran açık "∩" kabuk (levhanın içinde yüz kalmaz)."""
    xm, hw = (xa + xb) / 2, abs(xb - xa) / 2
    P = [Vector((xm, y, z)) for (z, y) in pts]
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-5]
    if bead:
        if (P[0] - P[-1]).length < 1e-5:
            P = P[:-1]
        m = (P[0] + P[1]) / 2
        sweep(g, [m] + P[1:] + [P[0], m], [(0.0, -hw), (t, 0.0), (0.0, hw), (-t, 0.0)], col, cls, caps=False, lvl=lvl, up=(1, 0, 0))
        return
    prof = [(-t / 2, -hw), (t / 2, -hw), (t / 2, hw), (-t / 2, hw)]
    runs, cur = [], [P[0]]
    for i in range(1, len(P)):
        cur.append(P[i])
        if i < len(P) - 1 and math.degrees((P[i] - P[i - 1]).angle(P[i + 1] - P[i])) > 2.0:
            runs.append(cur)
            cur = [P[i]]
    runs.append(cur)
    if poly is None:
        for r in runs:
            d = (r[-1] - r[0]).normalized()
            sweep(g, [r[0] - d * (t / 2), r[-1] + d * (t / 2)], prof, col, cls, caps=True, lvl=lvl, up=(1, 0, 0))
        return
    lo, hi = min(xa, xb), max(xa, xb)
    plo, phi = min(px), max(px)
    h = t / 2
    X = Vector((1.0, 0.0, 0.0))
    for i, r in enumerate(runs):
        d = (r[-1] - r[0]).normalized()
        o = Vector((0.0, -d.z, d.y))
        mid = (r[0] + r[-1]) / 2 + o * 0.004
        if _inside(poly, mid.z, mid.y):
            o = -o
        A, B = r[0] - d * h, r[-1] + d * h

        def V(base, x, off):
            return (x, base.y + o.y * off, base.z + o.z * off)

        q = [([V(A, lo, h), V(B, lo, h), V(B, hi, h), V(A, hi, h)], o),
             ([V(A, lo, -h), V(B, lo, -h), V(B, lo, h), V(A, lo, h)], -X),
             ([V(A, hi, -h), V(B, hi, -h), V(B, hi, h), V(A, hi, h)], X),
             ([V(A, lo, -h), V(B, lo, -h), V(B, plo, -h), V(A, plo, -h)], -o),
             ([V(A, phi, -h), V(B, phi, -h), V(B, hi, -h), V(A, hi, -h)], -o)]
        quads(g, q, col, cls, lvl)
        for (E, out, end) in ((A, -d, i == 0), (B, d, i == len(runs) - 1)):
            if end:
                quads(g, [([V(E, lo, -h), V(E, plo, -h), V(E, plo, 0.0), V(E, lo, 0.0)], out),
                          ([V(E, lo, 0.0), V(E, plo, 0.0), V(E, plo, h), V(E, lo, h)], out),
                          ([V(E, phi, -h), V(E, hi, -h), V(E, hi, 0.0), V(E, phi, 0.0)], out),
                          ([V(E, phi, 0.0), V(E, hi, 0.0), V(E, hi, h), V(E, phi, h)], out),
                          ([V(E, plo, 0.0), V(E, phi, 0.0), V(E, phi, h), V(E, plo, h)], out)], col, cls, lvl)


def lathe_arcs(g, c, axis, prof, col=None, cls=PAINT, n=40, k=8, closed=False, pat=None, lvl=None, wc=None, a0=0.0, M=None):
    """Döner yüzey k ayrı yay parçası (UV'de içi boş halka adaları olmasın; aa57)."""
    if closed:
        prof = list(prof) + [prof[0]]
    m = max(1, n // k)
    for i in range(k):
        lathe(g, c, axis, prof, col, cls, n=m, pat=pat, lvl=lvl, wc=wc, M=M, a0=a0 + 2 * math.pi * i / k,
              a1=a0 + 2 * math.pi * (i + 1) / k)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (aa57): kesit parçadan parçaya döndürülerek taşınır, dirsekte örtüşür."""
    P = [Vector(p) for p in pts]
    P = [p for i, p in enumerate(P) if i == 0 or (p - P[i - 1]).length > 1e-5]
    m = len(P) - 1
    u = None
    tp = None
    for i in range(m):
        a, b = P[i], P[i + 1]
        t = (b - a).normalized()
        u = t.orthogonal().normalized() if u is None else (tp.rotation_difference(t) @ u)
        tp = t
        ea = r * math.tan(min((a - P[i - 1]).angle(b - a), 2.6) / 2) + 0.0015 if i > 0 else 0.0
        eb = r * math.tan(min((b - a).angle(P[i + 2] - b), 2.6) / 2) + 0.0015 if i < m - 1 else 0.0
        bm = bmesh.new()
        uu = (u - t * u.dot(t)).normalized()
        w = t.cross(uu)
        A, B = [[bm.verts.new(q + r * (math.cos(2 * math.pi * k / n) * uu + math.sin(2 * math.pi * k / n) * w)) for k in range(n)]
                for q in (a - t * ea, b + t * eb)]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
        if caps and (i == 0 or i == m - 1):
            bm.faces.new(A)
            bm.faces.new(B[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, col, cls, None, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + kenar bir ada, iç astar ayrı ada (aa76)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def sides(a0, a1, b0, b1, ya, yb_, s):
        return [([(a0, ya, b0), (a1, ya, b0), (a1, ya, b1), (a0, ya, b1)], (0, -s, 0)),
                ([(a0, ya, b0), (a0, yb_, b0), (a0, yb_, b1), (a0, ya, b1)], (-s, 0, 0)),
                ([(a1, ya, b0), (a1, yb_, b0), (a1, yb_, b1), (a1, ya, b1)], (s, 0, 0)),
                ([(a0, ya, b0), (a1, ya, b0), (a1, yb_, b0), (a0, yb_, b0)], (0, 0, -s)),
                ([(a0, ya, b1), (a1, ya, b1), (a1, yb_, b1), (a0, yb_, b1)], (0, 0, s))]

    rim = [([(p[0], y1, p[1]) for p in ps], (0, 1, 0)) for ps in (
        ((x0, z0), (x1, z0), (X1, Z0), (X0, Z0)), ((x1, z0), (x1, z1), (X1, Z1), (X1, Z0)),
        ((x1, z1), (x0, z1), (X0, Z1), (X1, Z1)), ((x0, z1), (x0, z0), (X0, Z0), (X0, Z1)))]
    quads(g, sides(x0, x1, z0, z1, y0, y1, 1) + rim, col, cls, lvl, pat)
    quads(g, sides(X0, X1, Z0, Z1, yb, y1, -1), col, cls, lvl, pat)


def fillet_poly(poly, r, n=3):
    """Çokgenin köşelerini r ile yuvarlar (ikinci dereceden eğri)."""
    out = []
    m = len(poly)
    for i in range(m):
        p0 = Vector((poly[i - 1][0], poly[i - 1][1], 0.0))
        p1 = Vector((poly[i][0], poly[i][1], 0.0))
        p2 = Vector((poly[(i + 1) % m][0], poly[(i + 1) % m][1], 0.0))
        a, b = p0 - p1, p2 - p1
        d = min(r, a.length * 0.45, b.length * 0.45)
        A, B = p1 + a.normalized() * d, p1 + b.normalized() * d
        for k in range(n + 1):
            t = k / n
            q = A * ((1 - t) ** 2) + p1 * (2 * (1 - t) * t) + B * (t * t)
            out.append((q.x, q.y))
    return out


def knob(g, c, axis, r, h, col=BLACK_C, cls=BLACK, lvl=None):
    """Tırtıllı düğme: c tabanın ortası, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, h * 0.5), r, h, 'z', col, cls, n=14, pat=P_KNURL, lvl=lvl, bev=r * 0.1)
        cyl(g, (0, 0, h + 0.002), r * 0.55, 0.004, 'z', col, cls, n=10, lvl=lvl)


def wedge(g, p0, p1, w, b0, t0, b1, t1, col=None, cls=PAINT, lvl=None, drop=False):
    """Döküm kaburga: (x, z) düzleminde p0'dan p1'e, eni w; p0 ucunda y b0..t0, p1 ucunda b1..t1."""
    d = Vector((p1[0] - p0[0], 0.0, p1[1] - p0[1])).normalized()
    n = Vector((-d.z, 0.0, d.x)) * (w / 2)
    P = []
    for (p, b, t) in ((p0, b0, t0), (p1, b1, t1)):
        q = Vector((p[0], 0.0, p[1]))
        P += [(q - n) + Vector((0, b, 0)), (q + n) + Vector((0, b, 0)), (q + n) + Vector((0, t, 0)), (q - n) + Vector((0, t, 0))]
    if drop:
        nb = (P[1] - P[0]).cross(P[4] - P[0]).normalized()
        g = Drop(g, nb if nb.y < 0 else -nb)
    hexa(g, [tuple(v) for v in P], col, cls, lvl=lvl)


def xarc(g, cy, cz, R0, R1, x0, x1, f0, f1, n=24, col=None, cls=PAINT, lvl=None, pat=None):
    """x ekseni çevresinde (cy, cz merkezli) eğri şerit: yarıçap R0..R1, x0..x1, açı f0..f1 derece (0 arka, 90 üst, 180 ön,
    270 alt); uçları kapalı."""
    lathe(g, (0, cy, cz), 'x', [(R0, x0), (R1, x0), (R1, x1), (R0, x1)], col, cls, n=n, closed=True, a0=math.radians(f0),
          a1=math.radians(f1), lvl=lvl, pat=pat)


def phi_at(R, f, cy=0.0, cz=0.0):
    """x ekseni çevresinde açı f'deki nokta (y, z): 0 arka, 90 üst, 180 ön, 270 alt."""
    a = math.radians(f)
    return cy + R * math.sin(a), cz - R * math.cos(a)


def rot_x(p, th, cy, cz):
    """(x, y, z) noktası, (cy, cz)'deki x ekseni çevresinde th derece yükselişte (beşiğin döndüğü gibi)."""
    a = math.radians(th)
    dy, dz = p[1] - cy, p[2] - cz
    return (p[0], cy + dy * math.cos(a) + dz * math.sin(a), cz - dy * math.sin(a) + dz * math.cos(a))


TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    TRI.append((fn.__name__ + ('' if not a else str(a[0])), g.tris() - t0))


def dump(tag='DOKUM'):
    for nm, n in TRI:
        print(tag, nm, n)


# ---------------------------------------------------------------- boya kancası yardımcıları
def ss(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


SOOT_C = 0x17150F
PRIMER_C = 0x5C3A2E
MUD_DRY = 0x7E6A4E
MUD_WET = 0x463A2C
GRIME_C = 0x352E25
RUST_C = 0x6B3B1F
BARE_C = 0x5E5C58


class Pnt:
    """Boya kancasının katmanları (_pz4 Paint'ten uyarlandı): P'nin düz dizileriyle çalışır; renk (C), kabartma (H),
    parlaklık (GL) ve yağ (OIL) yerinde yazılır, sınıf set_cls ile P.cls'e yerinde."""

    def __init__(self, P):
        for k in ('C', 'H', 'GL', 'OIL'):
            a = getattr(P, k)
            if not a.flags['C_CONTIGUOUS']:
                setattr(P, k, np.ascontiguousarray(a))
        self.P = P
        self.T = P.cover.shape
        self.C = P.C.reshape(-1, 3)
        self.H = P.H.reshape(-1)
        self.GL = P.GL.reshape(-1)
        self.OIL = P.OIL.reshape(-1)
        self.cls = np.array(P.cls).reshape(-1)
        self.cover = np.asarray(P.cover).reshape(-1).astype(bool)
        self.pid = np.asarray(P.pid).reshape(-1)
        self.x, self.y, self.z = (np.asarray(a, np.float32).reshape(-1) for a in (P.x, P.y, P.z))
        self.nx, self.ny, self.nz = (np.asarray(a, np.float32).reshape(-1) for a in (P.nx, P.ny, P.nz))
        self.hi = np.asarray(P.hi, np.float32).reshape(-1)
        self.AO = np.asarray(P.AO, np.float32).reshape(-1)
        self.AOS = np.asarray(P.AOS, np.float32).reshape(-1)
        s = self.C.sum(-1)
        self.ch = self.C / np.maximum(s, 1e-7)[:, None]

    def lin(self, h):
        return np.asarray(self.P.lin_hex(h), np.float32)

    def idx(self, m):
        return np.nonzero(m & self.cover)[0]

    def part(self, *names):
        m = np.zeros(self.cover.shape, bool)
        for n in names:
            if n in self.P.PID:
                m |= self.pid == self.P.PID[n]
        return m & self.cover

    def mark(self, h, tol=0.004):
        """Yüz rengi h olan dokular (ton eşleşmesi)."""
        t = self.lin(h)
        t = t / float(t.sum())
        return self.cover & (np.abs(self.ch - t).max(-1) < tol)

    def nz_(self, ii, f, o=(0.0, 0.0, 0.0), oct=3):
        return np.asarray(self.P.fbm(self.x[ii] * f + o[0], self.y[ii] * f + o[1], self.z[ii] * f + o[2], oct), np.float32)

    def mixc(self, ii, col, a):
        if not len(ii):
            return
        a = np.clip(np.asarray(a, np.float32), 0, 1)
        a = a[:, None] if a.ndim else a
        self.C[ii] = self.C[ii] * (1 - a) + np.asarray(col, np.float32) * a

    def set_cls(self, ii, c):
        if len(ii):
            self.P.cls[np.unravel_index(ii, self.T)] = c
            self.cls[ii] = c

    def dist(self, ii, c):
        c = np.asarray(c, np.float32)
        return np.sqrt((self.x[ii] - c[0]) ** 2 + (self.y[ii] - c[1]) ** 2 + (self.z[ii] - c[2]) ** 2)

    def box(self, x0, x1, y0, y1, z0, z1, m=None):
        b = (self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1) & (self.z >= z0) & (self.z <= z1) & self.cover
        return b if m is None else (b & m)

    # ---- işaretler
    def paint_solid(self, ii, h, edge=0.0):
        """Düz boya (işaret): rengin altında yüzeyin tonu biraz kalır, kenarları ince dalgalı."""
        if not len(ii):
            return
        n = self.nz_(ii, 40.0, (3.0, 1.0, 7.0), 2)
        self.C[ii] = self.lin(h)[None] * (0.86 + 0.24 * self.hi[ii] + 0.1 * (n - 0.5))[:, None]

    # ---- is: namlu ağzından geriye açılan koni
    def muzzle_soot(self, ii, tip, d, L=0.55, r0=0.03, spread=0.42, k=0.9, gl=0.35):
        """Namlu ağzının isi: uçtan (tip) bakış yönünün (d) tersine L boyunca, eksenden r0 + spread·s içinde; alev
        gizleyicinin ön yüzü ve yarıkları en koyu, geriye doğru seyrelir; zerrecikli kenar."""
        if not len(ii):
            return
        tip = np.asarray(tip, np.float32)
        d = np.asarray(d, np.float32)
        d = d / np.linalg.norm(d)
        px, py, pz = self.x[ii] - tip[0], self.y[ii] - tip[1], self.z[ii] - tip[2]
        s = -(px * d[0] + py * d[1] + pz * d[2])
        rx, ry, rz = px + s * d[0], py + s * d[1], pz + s * d[2]
        rho = np.sqrt(rx * rx + ry * ry + rz * rz)
        n1 = self.nz_(ii, 22.0, (1.0, 5.0, 2.0), 3)
        n2 = self.nz_(ii, 70.0, (4.0, 2.0, 9.0), 2)
        along = ss(L, 0.0, s) * ss(-0.03, 0.005, s)
        rad = np.clip(1 - rho / (r0 + spread * np.maximum(s, 0)), 0, 1) ** 0.8
        a = along * rad * (0.55 + 0.45 * n1) * (0.85 + 0.3 * n2)
        a = np.maximum(a, 0.95 * ss(0.012, 0.0, np.abs(s)) * (rho < r0 * 1.2))
        m = a > 0.01
        jj = ii[m]
        self.mixc(jj, self.lin(SOOT_C), k * a[m])
        self.GL[jj] -= (gl * a[m]).astype(np.float32)

    # ---- el ve ayak aşınması
    def _wear(self, ii, a, seed=0.0, primer=True):
        """Aşınma katmanları (a: 0..1 aşınma payı): incelmiş boya → astar (primer=False: yalnız açılmış, parlamış boya:
        siyah şarjör) → çıplak çelik (STEEL)."""
        if not len(ii):
            return
        n1 = self.nz_(ii, 30.0, (seed + 1.0, 3.0, 7.0), 3)
        n2 = self.nz_(ii, 75.0, (2.0, seed + 5.0, 1.0), 2)
        w = a * (0.40 + 0.80 * n1) * (0.8 + 0.4 * n2)
        thin = (w > 0.30) & (w <= 0.72)
        prim = (w > 0.72) & (w <= 0.86)
        bare = w > 0.86
        jt = ii[thin]
        self.C[jt] = self.C[jt] * (1.0 + 0.12 * np.clip((w[thin] - 0.30) / 0.4, 0, 1))[:, None]
        self.GL[jt] += 0.06
        jp = ii[prim]
        if primer:
            self.mixc(jp, self.lin(PRIMER_C)[None] * (0.85 + 0.3 * self.hi[jp])[:, None], 0.55)
        else:
            self.C[jp] = self.C[jp] * 1.35 + 0.004
            self.GL[jp] += 0.12
        jb = ii[bare]
        self.C[jb] = self.lin(BARE_C)[None] * (0.8 + 0.4 * self.hi[jb])[:, None]
        self.GL[jb] += 0.22
        self.set_cls(jb, STEEL)

    def _near(self, ii, d, r, k):
        a = np.clip(1 - d / r, 0, 1) ** 0.8 * k
        m = a > 0
        return ii[m], a[m]

    def handwear(self, ii, c, r, k=1.0, seed=0.0, primer=True):
        """El ve ayakla aşınmış boya: c çevresinde r içinde kümeler halinde boya incelir, altından astar ve en çok sürtünen
        yerde çıplak çelik (STEEL) çıkar."""
        if not len(ii):
            return
        jj, a = self._near(ii, self.dist(ii, c), r, k)
        self._wear(jj, a, seed, primer)

    def ring_d(self, ii, c, axis, R):
        """Dokuların c merkezli, axis eksenli, R yarıçaplı çembere uzaklığı (el çarkının jantı)."""
        c, a = np.asarray(c, np.float32), np.asarray(axis, np.float32)
        a = a / np.linalg.norm(a)
        px, py, pz = self.x[ii] - c[0], self.y[ii] - c[1], self.z[ii] - c[2]
        t = px * a[0] + py * a[1] + pz * a[2]
        rr = np.sqrt(np.maximum(px * px + py * py + pz * pz - t * t, 0))
        return np.sqrt(t * t + (rr - R) ** 2)

    def seg_d(self, ii, p0, p1):
        """Dokuların p0–p1 doğru parçasına uzaklığı (tutamak borusu, T kol)."""
        p0, p1 = np.asarray(p0, np.float32), np.asarray(p1, np.float32)
        d = p1 - p0
        L2 = float((d * d).sum()) or 1e-9
        px, py, pz = self.x[ii] - p0[0], self.y[ii] - p0[1], self.z[ii] - p0[2]
        t = np.clip((px * d[0] + py * d[1] + pz * d[2]) / L2, 0, 1)
        qx, qy, qz = px - t * d[0], py - t * d[1], pz - t * d[2]
        return np.sqrt(qx * qx + qy * qy + qz * qz)

    def ringwear(self, ii, c, axis, R, r, k=1.0, seed=0.0, primer=True):
        """El çarkının jantında (ve topuzunun dibinde) aşınma."""
        if not len(ii):
            return
        jj, a = self._near(ii, self.ring_d(ii, c, axis, R), r, k)
        self._wear(jj, a, seed, primer)

    def linewear(self, ii, p0, p1, r, k=1.0, seed=0.0, primer=True):
        """Tutamak, korkuluk, ayak dayanağı boyunca aşınma."""
        if not len(ii):
            return
        jj, a = self._near(ii, self.seg_d(ii, p0, p1), r, k)
        self._wear(jj, a, seed, primer)

    def polish(self, ii, a, k=1.0):
        """Kullanımla parlamış çelik (T kol, pedal, kızak yüzü): koyu çelikten açık çeliğe, en parlakta BRIGHT."""
        if not len(ii):
            return
        a = np.clip(np.asarray(a, np.float32) * k, 0, 1)
        n = self.nz_(ii, 45.0, (6.0, 2.0, 4.0), 2)
        w = a * (0.7 + 0.5 * n)
        self.mixc(ii, self.lin(0x8C9094)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], np.clip(w, 0, 0.8))
        self.GL[ii] += (0.25 * w).astype(np.float32)
        self.set_cls(ii[w > 0.75], BRIGHT)

    def scuff(self, ii, d, k=1.0, f=(26.0, 1.6, 3.0), seed=0.0):
        """Kayan cisimlerin (boş kovan) bıraktığı yönlü sürtünme izleri: d yönünde uzun, enine 1–3 cm'lik yumuşak şeritler;
        boya incelir ve parlar, en çok sürtünen şeritte boya gider, kovanların parlattığı çelik çıkar (doku 4–5 mm: ince
        çizik yerine yumuşak geçişli şerit)."""
        if not len(ii):
            return
        d = np.asarray(d, np.float32)
        d = d / np.linalg.norm(d)
        s = self.x[ii] * d[0] + self.y[ii] * d[1] + self.z[ii] * d[2]
        e = np.cross(d, np.array([0, 1, 0], np.float32) if abs(d[1]) < 0.9 else np.array([1, 0, 0], np.float32))
        e = e / np.linalg.norm(e)
        t = self.x[ii] * e[0] + self.y[ii] * e[1] + self.z[ii] * e[2]
        n1 = np.asarray(self.P.fbm(t * f[0] + seed, s * f[1] + 2.0, (self.x[ii] + self.z[ii]) * f[2], 3), np.float32)
        n2 = self.nz_(ii, 42.0, (seed + 2.0, 4.0, 1.0), 2)
        w = np.clip((n1 - 0.40) / 0.32, 0, 1) * (0.7 + 0.6 * n2) * k
        self.mixc(ii, self.C[ii] * 1.28 + 0.004, 0.55 * np.clip(w, 0, 1))
        self.GL[ii] += (0.14 * w).astype(np.float32)
        bare = w > 0.82
        jb = ii[bare]
        self.mixc(jb, self.lin(0x8C9094)[None] * (0.85 + 0.3 * self.hi[jb])[:, None], 0.7)
        self.GL[jb] += 0.12
        self.set_cls(jb, STEEL)

    def walkway(self, ii, k=1.0, seed=0.0):
        """Ayak basılan yer: boya incelmiş, kirlenmiş ve aşınmış (yer yer koyu çelik parıltısı)."""
        if not len(ii):
            return
        wn = self.nz_(ii, 3.5, (seed + 1.0, 8.0, 3.0), 3)
        fn = self.nz_(ii, 28.0, (5.0, seed + 2.0, 1.0), 2)
        a = np.clip((wn - 0.38) / 0.3, 0, 1) * k
        self.C[ii] = self.C[ii] * (1 - 0.3 * a)[:, None] + self.lin(0x5F5B53)[None] * (0.3 * a)[:, None]
        self.mixc(ii, self.lin(GRIME_C), 0.25 * a * fn)
        self.GL[ii] += (0.14 * a).astype(np.float32)

    # ---- çamur, toz, kir, pas, yağ
    def mud(self, ii, amt, cake=0.62, film=0.14, bump=0.0022, earth=None):
        """Çamur: ince tabakada renk karışır, kalın yerde (cake) kabuklu toprak (EARTH). earth: bu paydan kalın ince tabaka da
        toprak sayılır (koşucunun kenar aşınması çamurun üstünde parlak çelik lekesi açmasın)."""
        if not len(ii):
            return
        y = self.y[ii]
        wet = ss(0.30, 0.02, y)
        mn = self.nz_(ii, 13.0, (4.0, 2.0, 9.0), 2)
        col = self.lin(MUD_DRY)[None] * (1 - wet)[:, None] + self.lin(MUD_WET)[None] * wet[:, None]
        col = col * (0.82 + 0.36 * mn)[:, None]
        self.mixc(ii, col, 0.85 * ss(film, cake, amt))
        ck = amt > cake
        jj = ii[ck]
        if len(jj):
            self.C[jj] = col[ck] * (0.9 + 0.2 * self.hi[jj])[:, None]
            self.H[jj] += (bump * (0.4 + 0.6 * mn[ck])).astype(np.float32)
            self.set_cls(jj, EARTH)
            self.GL[jj] += (0.08 * wet[ck]).astype(np.float32)
        if earth is not None:
            self.set_cls(ii[(amt > earth) & ~ck], EARTH)

    def dust(self, ii, col, k=0.35, top=0.6):
        """Toz: yere yakın dik yüzlerde yukarı doğru azalan açık tabaka, yatay yüzlerde ve köşede birikinti."""
        if not len(ii):
            return
        y, ny = self.y[ii], self.ny[ii]
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        dn = self.nz_(ii, 2.6, (3.3, 0.0, 9.1), 3)
        fn = self.nz_(ii, 19.0, (1.0, 7.0, 2.0), 2)
        a = k * (side * ss(top, 0.0, y) * (0.45 + 0.55 * dn) + 0.55 * np.clip((ny - 0.6) / 0.4, 0, 1) * (0.25 + 0.75 * dn)
                 * (1.2 - 0.4 * self.AOS[ii])) * (0.8 + 0.4 * fn)
        self.mixc(ii, self.lin(col)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], np.clip(a, 0, 0.85))
        self.GL[ii] -= (0.5 * a).astype(np.float32)

    def grime(self, ii, k=0.5, seed=0.0):
        """Kuytuda yağlı kir (AOS'a göre), lekeli."""
        if not len(ii):
            return
        gn = self.nz_(ii, 3.0, (seed + 1.0, 6.0, 2.0), 3)
        fn = self.nz_(ii, 17.0, (4.0, seed + 2.0, 8.0), 2)
        a = k * np.clip((0.9 - self.AOS[ii]) / 0.45, 0, 1) * (0.55 + 0.45 * gn) * (0.8 + 0.4 * fn)
        self.mixc(ii, self.lin(GRIME_C)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], np.clip(a, 0, 0.8))
        self.GL[ii] += (0.05 * a).astype(np.float32)

    def rust(self, ii, k=1.0, f=26.0, seed=0.0, thr=0.62):
        """Kuytu ve köşede pas benekleri ve kısa akıntı (cıvata başı, sac köşesi, süzgeç deliği)."""
        if not len(ii):
            return
        cav = np.clip((0.88 - self.AOS[ii]) / 0.4, 0, 1)
        rn = self.nz_(ii, f, (seed + 2.0, 1.0, 5.0), 3)
        a = np.clip((rn - thr) / 0.18, 0, 1) * (0.35 + 0.65 * cav) * k
        self.mixc(ii, self.lin(RUST_C)[None] * (0.75 + 0.5 * self.hi[ii])[:, None], np.clip(a, 0, 0.9))
        self.H[ii] += (0.0003 * a).astype(np.float32)
        self.GL[ii] -= (0.25 * a).astype(np.float32)

    def oil(self, ii, c, r, k=1.0, run=0.0, seed=0.0):
        """Yağ: c çevresinde koyu ve parlak film; run > 0 ise aşağı doğru akıntı (dik yüzde)."""
        if not len(ii):
            return
        c = np.asarray(c, np.float32)
        dx, dy, dz = self.x[ii] - c[0], self.y[ii] - c[1], self.z[ii] - c[2]
        if run > 0:
            dy = np.where(dy < 0, dy * r / (r + run), dy)
        d = np.sqrt(dx * dx + dy * dy + dz * dz)
        n = self.nz_(ii, 24.0, (seed + 3.0, 1.0, 6.0), 2)
        a = np.clip(1 - d / r, 0, 1) ** 1.3 * (0.6 + 0.6 * n) * k
        self.OIL[ii] = np.maximum(self.OIL[ii], np.clip(a, 0, 1).astype(np.float32))


# ---------------------------------------------------------------- gizli dokunun ortam gölgesi (fikir aa120/_m3ht/_pz4)
_N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


def _grow(m):
    o = m.copy()
    for s_ in _N8:
        o |= np.roll(m, s_, (0, 1))
    return o


def _fill(src, A, B, region, iters):
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        w = ok.astype(np.float32)
        a1, b1 = A * w, B * w
        s1, s2, n = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for s_ in _N8:
            s1 += np.roll(a1, s_, (0, 1))
            s2 += np.roll(b1, s_, (0, 1))
            n += np.roll(w, s_, (0, 1))
        f = todo & (n > 0)
        A[f] = s1[f] / n[f]
        B[f] = s2[f] / n[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def unhide_ao(P, k=4, iters=48):
    """Başka parçanın altında kalan (pişirmede kapkara) dokuların ortam gölgesini komşu açık yüzden doldurur: uzak
    görünüşte üstteki parça silinince kara iz açığa çıkmasın. Yerinde (P.AO, P.AOS); boyamadan önce. Döner: doku sayısı."""
    AO, AOS, cov = P.AO, P.AOS, np.asarray(P.cover, bool)
    hid = cov & (AOS < 0.06) & (AO < 0.12)
    if not hid.any():
        return 0
    vis = cov & ~hid
    ring = hid & _grow(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _grow(near) & cov
    far = cov & ~near
    An, Bn, okn = _fill(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _fill(far, AO, AOS, cov, iters)
    use_f = hid & ~ring & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85
    return int(hid.sum())
