# Sovyet paletli uçaksavar araçlarının ortak parçaları (2026-12-22): ZSU-57-2 (zsu57), ZSU-23-4M2 (zsu234), BTR-ZD (btrzd).
# Araç modülleri kendi klasörünü sys.path'e ekleyip `from _sovpalet import *` ile alır. Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0
# paletin altı; köken taretin dönüş ekseni.
#   - Boyalı bağlantı elemanları (somun, perçin, kaynak dikişi), gizli yüz atıcılar (Drop, cull_hidden), ince kabuklar.
#   - Palet: makara düğümlerinden (zincir dişlisi, yürüyüş tekerleri, avara, dönüş makaraları) kapalı eğri, eşit adımlı
#     baklalar. Düzey 0 sürekli kuşak (uzak görünüş), düzey 1 bakla ayrıntısı (kılavuz dişi, tırnak, menteşe boğumları,
#     pencereler), düzey 2 pim uçları.
#   - T-54 yürüyüş takımı: çift diskli "deniz yıldızı" yürüyüş tekeri (830 mm, lastik bandajlı), avara, 14 dişli zincir
#     dişlisi, burulma çubuğu kolu, amortisör, tampon.
#   - Farlar, stop lambası, kürek, balta, levye, balyoz, çekme halatı, yedek bakla.
#   - GM-575 yürüyüş takımı (ZSU-23-4, PT-76 soyu): 382 mm tek pimli palet, 16 kaburgalı çift pres disk yürüyüş tekeri, avara
#     ve krankı, 13 dişli zincir dişlisi, kol, kollu-kamlı amortisör, yaylı tampon.
#   - 23 mm namlu (2A7 / 2A14): konik alev gizleyicili, incelen namlu.
import math
import random
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *

TRACK_C = 0x3B3129        # palet bakla rengi (işaret: paint kancası bunu tanır; boyasız manganlı çelik, paslı)
TRACK_K = PAINT           # boya sınıfı: kenarları aşınıp çeliğe döner (tırnak, diş, menteşe)
WIN_C = 0x14110E          # bakla penceresi (koyu)
INT_C = 0xC9C5B2          # iç yüzlerin beyaz emayesi (Sovyet savaş bölmesi; Parola müzesindeki ZSU-57-2'de görülür)
LENS_C = 0xC9CBC4         # far camı (içi gümüş yansıtıcı)
RED_C = 0x8E1C14          # stop camı
WOOD2_C = 0x7A6446        # alet sapı


# ================================================================ boyalı bağlantı elemanları
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı (aracın boyasında): c yüzeyde, normal dışa, s anahtar ağzı. Kenarları 36° pahlı alçak
    kesik piramit: yan yüzler tepeyle 58°'lik UV açısının içinde kalır, somun tek ada olur (dik altıgen yedi ada; yüzlerce
    somun dokunun doluluğunu ~%2 düşürüyordu). Oyun uzaklığında biçim farkı görünmez."""
    h = h or s * 0.40
    base = h * 0.24 if washer else 0.0
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            cyl(g, (0, 0, base / 2), s * 0.82, base, 'z', col, cls, n=10, lvl=lvl)
        cyl(g, (0, 0, base + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6, r2=0.5 * s / math.sqrt(3), lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin (hafif: 6 kenar)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def weld(g, pts, normal=None, r=0.0065, col=None, lvl=1):
    """Kaynak dikişi: levha birleşiminde yarı gömük tırtıklı boncuk (P_WELD)."""
    tube(g, pts, r, col, PAINT, n=6, caps=False, lvl=lvl, pat=P_WELD)


# ================================================================ gizli yüz ve ince levha yardımcıları
class Drop:
    """Kitin biçimini verilen yönlere bakan düz yüzleri atılmış olarak ekler (başka bir yüzeye oturan gizli taban)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


class Split:
    """Keskin kenarlarından (normaller arası > deg) kopuk parçalar olarak ekler: ince kapalı levha seyreltmede çökmesin."""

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


def lathe_s(g, c, axis, prof, col=None, cls=PAINT, n=24, sectors=6, closed=False, a0=0.0, **kw):
    """lathe'in dilimlere bölünmüşü: ince halka yüzler (lastik yanağı, bilezik) UV'de içi boş halka ada olur, içleri boşa
    gider; dilimler (yay şeritler) iç içe sığar."""
    m = max(1, n // sectors)
    for j in range(sectors):
        lathe(g, c, axis, prof, col, cls, n=m, closed=closed, a0=a0 + 2 * math.pi * j / sectors,
              a1=a0 + 2 * math.pi * (j + 1) / sectors, **kw)


def loft(g, secs, col=None, cls=PAINT, pat=None, lvl=None, caps=True):
    """Aynı köşe sayılı kapalı kesitleri sırayla birleştiren tek parça gövde (kaburga, kol): ayrı ayrı hexa'lardan daha az UV
    adası verir (bağlı yüzler bir adada kalır)."""
    bm = bmesh.new()
    R = [[bm.verts.new(p) for p in sec] for sec in secs]
    n = len(R[0])
    for A, B in zip(R, R[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    if caps:
        bm.faces.new(R[0])
        bm.faces.new(R[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    g.put(bm, col, cls, pat, lvl=lvl)


def quad(g, P, out, col=None, cls=PAINT, pat=None, lvl=None):
    """Tek yüzlü dörtgen (ya da çokgen): out yönüne bakar."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(tuple(p)) for p in P])
    f.normal_update()
    if f.normal.dot(Vector(out)) < 0:
        f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def surf(g, rows, col=None, cls=PAINT, pat=None, lvl=None, closed_u=False, out=None, flip=False):
    """Izgara yüzey: rows[i][j] noktaları (i satır, j sütun); closed_u: sütunlar kapalı halka. out: (nokta, yön) ya da işlev
    verilirse yüzler ona göre çevrilir; yoksa flip ile."""
    bm = bmesh.new()
    V_ = [[bm.verts.new(tuple(p)) for p in r] for r in rows]
    m = len(rows[0])
    for i in range(len(rows) - 1):
        for j in range(m if closed_u else m - 1):
            j2 = (j + 1) % m
            q = (V_[i][j], V_[i][j2], V_[i + 1][j2], V_[i + 1][j])
            try:
                f = bm.faces.new(q[::-1] if flip else q)
            except ValueError:
                continue
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    if out is not None:
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median()
            d = out(c) if callable(out) else (c - Vector(out[0])) if out[1] is None else Vector(out[1])
            if f.normal.dot(d) < 0:
                f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None, icol=None):
    """Üstü açık ince duvarlı kutu: dış kabuk ve iç astar ayrı adalar (seyreltmede birleşip ters dönmesinler)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(quads, c_):
        bm = bmesh.new()
        for ps, o in quads:
            f = bm.faces.new([bm.verts.new(p) for p in ps])
            f.normal_update()
            if f.normal.dot(Vector(o)) < 0:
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


def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar (aa37m.py'den): (a) aynı parçada ters normalli, aynı düzlemdeki daha büyük yüz(ler)in içinde kalan
    yüz; (b) temelde yere bakan, yerdeki yüz. Döndürür: atılan yüz sayısı."""
    import numpy as np
    Vv = np.array(g.V, np.float64)
    nF = len(g.F)
    N, C, A = np.zeros((nF, 3)), np.zeros((nF, 3)), np.zeros(nF)
    sizes = np.array([len(f) for f in g.F])
    for k in np.unique(sizes):
        idx = np.nonzero(sizes == k)[0]
        P = Vv[np.array([g.F[i] for i in idx])]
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
        if part[i] == base_id and n[1] < -0.99 and Vv[list(g.F[i]), 1].max() < ground:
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
        P = Vv[list(g.F[i])]
        ctr = P.mean(0)
        pts = [ctr] + [ctr + (p - ctr) * 0.97 for p in P]
        polys = [[(Vv[k] @ u, Vv[k] @ v) for k in g.F[j]] for j in cands]
        if all(any(inside(p @ u, p @ v, poly) for poly in polys) for p in pts):
            dead[i] = True
    keep = ~dead
    for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
        if not hasattr(g, nm):
            continue
        L = getattr(g, nm)
        setattr(g, nm, [x for x, k in zip(L, keep) if k])
    return int(dead.sum())


# ================================================================ palet
def _tan(c1, r1, c2, r2):
    """İki çemberin dış teğeti (ikisi de döngünün içinde, saat yönü tersine sarılır): c1'den c2'ye giderken sağda kalan."""
    d = c2 - c1
    L = d.length
    dh = d / L
    s = max(-1.0, min(1.0, (r1 - r2) / L))
    cp = math.sqrt(1 - s * s)
    right = Vector((dh.y, -dh.x))
    n = right * cp + dh * s
    return c1 + n * r1, c2 + n * r2


def _pt_tan(c, r, p, depart=True):
    """Çemberden noktaya teğet (döngü saat yönü tersine): depart doğruysa palet çemberden p'ye ayrılır, değilse p'den gelip
    çembere oturur. Döndürür: açı, teğet noktası."""
    d = p - c
    L = d.length
    phi = math.atan2(d.y, d.x)
    b = math.acos(max(-1.0, min(1.0, r / L)))
    a = phi - b if depart else phi + b
    return a, c + Vector((math.cos(a), math.sin(a))) * r


def track_loop(nodes, step=0.01, top=None):
    """Palet pim çizgisi (z, y düzleminde kapalı çokgen), saat yönünün tersine (altta öne, üstte arkaya).
    top yoksa: nodes [(merkez (z, y), yarıçap, sarkma)] döngünün bütün düğümleri; sarkma bu düğümden sonrakine açıklığın
    ortasındaki çökme. top verilirse (dönüş makarasız T-54 gibi): nodes alt yol (ilk düğüm zincir dişlisi, son düğüm avara),
    top üst yolun dayanakları [(nokta (z, y), önceki dayanaktan sarkma)] önden arkaya, sonda (None, son dayanaktan zincir
    dişlisine sarkma): palet tekerlerin tepesine oturur, aralarında sarkar (parabol)."""
    n = len(nodes)
    N_ = [(Vector(c), r, s) for (c, r, s) in nodes]
    pts = []

    def arc(c, r, a0, a1):
        da = (a1 - a0) % (2 * math.pi)
        if da > 2 * math.pi - 1e-3:
            da = 0.0
        m = max(1, int(da * r / step))
        for k in range(m):
            a = a0 + da * k / m
            pts.append(Vector((c.x + r * math.cos(a), c.y + r * math.sin(a))))

    def span(q0, q1, sag):
        L = (q1 - q0).length
        m = max(1, int(L / step))
        for k in range(m):
            t = k / m
            p = q0.lerp(q1, t)
            p.y -= sag * 4 * t * (1 - t)
            pts.append(p)

    ang = lambda p, c: math.atan2(p.y - c.y, p.x - c.x)
    if top is None:
        tans = [_tan(N_[i][0], N_[i][1], N_[(i + 1) % n][0], N_[(i + 1) % n][1]) for i in range(n)]
        for i in range(n):
            c, r, sag = N_[i]
            arc(c, r, ang(tans[i - 1][1], c), ang(tans[i][0], c))
            q0, q1 = tans[i]
            L = (q1 - q0).length
            m = max(1, int(L / step))
            for k in range(m):
                t = k / m
                p = q0.lerp(q1, t)
                p.y -= sag * math.sin(math.pi * t) ** 2
                pts.append(p)
        return pts
    tans = [_tan(N_[i][0], N_[i][1], N_[i + 1][0], N_[i + 1][1]) for i in range(n - 1)]
    sup = [Vector(q) for (q, sg) in top if q is not None]
    sags = [sg for (q, sg) in top]
    cS, rS, _ = N_[0]
    cI, rI, _ = N_[-1]
    aT, T = _pt_tan(cI, rI, sup[0], True)
    aQ, Q = _pt_tan(cS, rS, sup[-1], False)
    arc(cS, rS, aQ, ang(tans[0][0], cS))
    for i in range(n - 1):
        span(tans[i][0], tans[i][1], N_[i][2])
        if i + 1 < n - 1:
            c, r, _ = N_[i + 1]
            arc(c, r, ang(tans[i][1], c), ang(tans[i + 1][0], c))
    arc(cI, rI, ang(tans[n - 2][1], cI), aT)
    chain = [T] + sup + [Q]
    for k in range(len(chain) - 1):
        span(chain[k], chain[k + 1], sags[k])
    return pts


def loop_len(pts):
    return sum((pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts)))


def resample(pts, N, phase=0.0):
    """Kapalı çokgende N eşit yay boyu aralıklı nokta (phase: ilk noktanın adım oranı)."""
    seg = [(pts[(i + 1) % len(pts)] - pts[i]).length for i in range(len(pts))]
    total = sum(seg)
    step = total / N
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


class TrackSpec:
    """Bakla ölçüleri (T-54 OMŞ paleti varsayılan): adım, en, levha (iç yüz pim çizgisinin içinde ein, dış yüz dışında eout),
    tırnak boyu, kılavuz dişi (yükseklik, en, boy), menteşe boğumu yarıçapı."""

    def __init__(self, pitch=0.137, width=0.58, ein=0.0135, eout=0.0135, grouser=0.018, horn=(0.092, 0.064, 0.085),
                 knuckle=0.021, window=True, twin_horn=False, gw=0.026, paths=(0.04, 0.21)):
        self.pitch, self.width, self.ein, self.eout = pitch, width, ein, eout
        self.grouser, self.horn, self.knuckle, self.window, self.twin_horn = grouser, horn, knuckle, window, twin_horn
        self.gw = gw              # tırnak sırtının boyu
        self.paths = paths        # iç yüzde tekerlerin yolu (paletin ortasından uzaklık): parlamış çelik


TRACK_LINKS = []          # kurulan baklalar: (xc, en, p0, p1, eout, spec); paint kancası pencereleri ve ek yerlerini dokuya çizer


def track(g, xc, side, pins, spec, col=TRACK_C, cls=TRACK_K):
    """Palet: pins (z, y) pim noktaları (kapalı döngü, saat yönü tersine), xc paletin ortası, side dış yan (+1 sol, -1 sağ).
    Düzey 0: kuşak ve tırnaklar tek parça (tırnak tam enli, yanları 45° eğik: UV'de kuşağın adasına katılır; ayrı kutu
    tırnaklar binlerce küçük ada olup doku doluluğunu %23'e düşürüyordu); düzey 1: kılavuz dişi. Pencereler, ek yerleri ve
    pimler dokuda (TRACK_LINKS)."""
    W = spec.width
    n = len(pins)
    ch = 0.012
    gh, gw = spec.grouser, spec.gw

    def section(h):
        e = spec.eout + h
        return [(-W / 2 + ch, e), (W / 2 - ch, e), (W / 2, e - ch * 0.6), (W / 2, -spec.ein), (-W / 2, -spec.ein), (-W / 2, e - ch * 0.6)]

    rings = []
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        u_avg = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        n_avg = Vector((u_avg.y, -u_avg.x))
        L = (p1 - p0).length
        u = (p1 - p0) / L
        nn = Vector((u.y, -u.x))
        TRACK_LINKS.append((xc, W, (p0.x, p0.y), (p1.x, p1.y), spec.eout, spec))
        # pimde kesit (komşu baklaların ortalama yönü), sonra tırnağın eğik ayakları ve sırtı (bu baklanın yönü)
        rings.append([(xc + a_, p0.y + b_ * n_avg.y, p0.x + b_ * n_avg.x) for (a_, b_) in section(0.0)])
        for (t, h) in ((0.5 - (gw / 2 + gh) / L, 0.0), (0.5 - gw / 2 / L, gh), (0.5 + gw / 2 / L, gh), (0.5 + (gw / 2 + gh) / L, 0.0)):
            q = p0 + (p1 - p0) * t
            rings.append([(xc + a_, q.y + b_ * nn.y, q.x + b_ * nn.x) for (a_, b_) in section(h)])
    # kuşak beşer baklalık parçalar hâlinde: kapalı döngünün yan yüzü UV'de içi boş dev halka ada oluyordu (dört halka dokunun
    # ~%7'sini boşa harcıyordu)
    m = len(rings)
    k_ = len(rings[0])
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
    # kılavuz dişleri (iç yüzde, ortada): uca doğru daralan
    hh, hw, hl = spec.horn
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        u = (p1 - p0)
        u.normalize()
        nn = Vector((u.y, -u.x))
        c = (p0 + p1) / 2
        M = Matrix.Identity(4)
        X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
        for r_ in range(3):
            M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
        M = Tr(xc, c.y, c.x) @ M
        with g.at(M), g.lvl(1):
            xs = [-0.075, 0.075] if spec.twin_horn else [0.0]
            for hx in xs:
                prism(g, [(-hl / 2, -spec.ein + 0.002), (hl / 2, -spec.ein + 0.002), (hl * 0.28, -spec.ein - hh), (-hl * 0.28, -spec.ein - hh)],
                      hx - hw / 2, hx + hw / 2, 'xy', col, cls, M=Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def track_paint(P, C, near, links=None, mud=0x4A3F31, dried=0x72665A, dust=0x8E836C, rust=0x6B3A1E):
    """Palet dokusunun tamamı (koşucunun genel eskitmesinin yerine; 2026-12-23, ilk pişirmede palet tozdan bej görünüyordu).
    Her texel kendi baklasının yerel koordinatında (a: bakla boyunca, ortası 0; b: pim çizgisinden dışa; xr: palet ortasından)
    bölgelere ayrılır: dış yüz, tırnak sırtı ve yanları, pencereler, iç yüz, tekerlerin yolu, kılavuz dişi, yan yüzler.
      - koyu manganlı çelik, kahve pas (yanlarda ve iç yüzde çok, yer yer turuncu taze pas);
      - parlamış çelik: tırnak sırtı (zemin), iç yüzde tekerlerin yolu, kılavuz dişinin yanları (tekerlerin iç kenarı);
      - çamur: pencerelere ve tırnak diplerine dolmuş, yan yüzlerde topak, alt kolda kalın; yaşı koyu, kurusu açık ve grimsi;
      - üst kolun üst yüzlerinde ince toz.
    Sınıflar yerinde değişir: parlamış yüzler STEEL (metal), geri kalanı EARTH (koşucu üstüne boya solması, toz, çamur sıçraması,
    boya atığı koymaz; kuytu kiri ve AO'su kalır). Bağsız TRACK_C parçaları (yedek bakla) genel paslı çelik olur.
    C'yi döndürür; P.H, P.GL ve P.cls'yi değiştirir."""
    import numpy as np
    links = TRACK_LINKS if links is None else links
    trk = P.cover & near(TRACK_C)
    if not trk.any():
        return C
    ii = np.nonzero(trk)
    N = len(ii[0])
    px, py, pz = P.x[ii], P.y[ii], P.z[ii]
    nx_, ny_, nz_ = P.nx[ii], P.ny[ii], P.nz[ii]
    # bölgeler: 0 bağsız, 1 dış yüz, 2 tırnak sırtı, 3 tırnak yanı, 4 iç yüz, 5 teker yolu, 6 diş yanı, 7 yan yüz, 8 diş (uç, alın)
    zone = np.zeros(N, np.int8)
    dark = np.zeros(N, np.float32)
    dep = np.zeros(N, np.float32)
    winm = np.zeros(N, bool)
    neargr = np.zeros(N, bool)
    for xc in sorted({l[0] for l in links}):
        side_links = [l for l in links if l[0] == xc]
        W = side_links[0][1]
        eout = side_links[0][4]
        sp = side_links[0][5]
        ein, gh, gw = sp.ein, sp.grouser, sp.gw
        hh, hw, hl = sp.horn
        p_in, p_out = sp.paths
        sel = np.abs(px - xc) < W / 2 + 0.02
        if not sel.any():
            continue
        si = np.nonzero(sel)[0]
        P0 = np.array([l[2] for l in side_links], np.float32)
        P1 = np.array([l[3] for l in side_links], np.float32)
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
            sc = score[r_, j]
            a = al[r_, j]
            b = ac[r_, j]
            L = Ls[j]
            xr = np.abs(px[cs] - xc)
            ok = sc < 0.06
            nzy = nz_[cs] * Nn[j, 0] + ny_[cs] * Nn[j, 1]
            sidef = np.abs(nx_[cs]) > 0.7
            horn = (b < -ein - 0.003) & (xr < hw / 2 + 0.008)
            outer = (nzy > 0.5) & (b > eout - 0.006) & ~horn
            gtop = outer & (np.abs(a) < gw / 2 + 0.003) & (b > eout + gh - 0.004)
            gfl = outer & ~gtop & (np.abs(a) < gw / 2 + gh + 0.006) & (b > eout + 0.002)
            inner = (nzy < -0.5) & (b < -ein + 0.006) & ~horn
            path = inner & (xr > p_in) & (xr < p_out)
            hside = horn & (np.abs(nx_[cs]) > 0.6)
            z_ = np.where(outer, 1, 0)
            z_ = np.where(gfl, 3, z_)
            z_ = np.where(gtop, 2, z_)
            z_ = np.where(inner, 4, z_)
            z_ = np.where(path, 5, z_)
            z_ = np.where(sidef & ~horn, 7, z_)
            z_ = np.where(horn, 8, z_)
            z_ = np.where(hside, 6, z_)
            # yüzü belli olmayan (pah, kenar) bağlı texel dış yüz sayılır
            z_ = np.where(ok & (z_ == 0), 1, z_)
            z_ = np.where(ok, z_, 0)
            zone[cs] = z_
            win = ok & outer & ~gtop & ~gfl & (np.abs(a) > 0.018) & (np.abs(a) < L / 2 - 0.024) & (xr > 0.07) & (xr < W / 2 - 0.08)
            joint = ok & (np.abs(np.abs(a) - L / 2) < 0.0045) & (outer | sidef) & ~horn
            knk = ok & sidef & ~horn & (np.abs(np.abs(a) - L / 2) < 0.022) & (b < 0.004)
            pin = ok & (nx_[cs] * np.sign(xc) < -0.7) & ~horn & (np.abs(np.abs(a) - L / 2) < 0.011) & (np.abs(b) < 0.011)
            dark[cs] = np.maximum.reduce([win * 0.92, joint * 0.75, knk * 0.35, pin * 0.5])
            dep[cs] = win * 0.006 + joint * 0.002
            winm[cs] = win
            neargr[cs] = ok & outer & (np.abs(a) < gw / 2 + gh + 0.035)
    f = P.fbm
    L_ = P.lin_hex
    hi = P.hi[ii]
    n2 = P.n2[ii]

    def mx(a_, b_, t):
        t = np.clip(t, 0, 1).astype(np.float32)[:, None]
        return a_ * (1 - t) + b_ * t

    rn = f(px * 13 + 2.1, py * 13 + 0.7, pz * 13 + 5.3, 3)
    rn2 = f(px * 31 + 7.7, py * 31 + 3.1, pz * 31 + 1.9, 2)
    mn = f(px * 5.3 + 1.1, py * 5.3 + 4.4, pz * 5.3 + 2.2, 3)
    mn2 = f(px * 17 + 3.3, py * 17 + 9.1, pz * 17 + 0.4, 2)
    ZR = np.array([0.8, 0.7, 0.12, 0.6, 0.85, 0.25, 0.2, 1.0, 0.8], np.float32)     # bölgeye göre pas
    ZP = np.array([0.0, 0.0, 0.85, 0.0, 0.0, 0.65, 0.6, 0.0, 0.0], np.float32)       # parlama
    ZM = np.array([0.3, 0.25, 0.08, 0.45, 0.45, 0.10, 0.12, 0.55, 0.30], np.float32)  # çamur
    zr, zp, zm = ZR[zone], ZP[zone], ZM[zone]
    # iç yüzün tekerlerin yolu dışındaki kenarı ve tırnağın dibi çamurlu
    zm = np.where(neargr & (zone == 1), 0.55, zm)
    # çelik ve pas
    col = L_(0x3F3934) * (0.82 + 0.36 * hi)[:, None]
    rustA = np.clip((rn - 0.3) / 0.4, 0, 1) * zr
    rustC = mx(L_(rust) * (0.8 + 0.4 * hi)[:, None], L_(0x8E5530) * (0.85 + 0.3 * hi)[:, None], (rn2 - 0.55) / 0.25)
    col = mx(col, rustC, 0.85 * rustA)
    # parlamış çelik (sürtünme çizgileri bakla boyunca)
    polA = zp * (0.75 + 0.25 * rn2)
    col = mx(col, L_(0xA29E96) * (0.85 + 0.25 * hi)[:, None], polA)
    # pencereler, ek yerleri, boğum gölgesi, pim başları
    col = mx(col, L_(WIN_C) * (0.8 + 0.4 * hi)[:, None], dark)
    # çamur: pencerelerin bir kısmı dolu, alt kol kalın, topak topak
    fill = winm & (mn2 > 0.42)
    mudA = zm * np.clip(0.55 + 0.9 * (mn - 0.5), 0.15, 1.2)
    mudA = mudA + 0.35 * np.clip((0.25 - py) / 0.2, 0, 1) * (zone != 2)
    mudA = np.where(fill, np.maximum(mudA, 0.85), mudA)
    mudA = np.clip(mudA, 0, 0.92)
    dry = np.clip(0.35 + 0.8 * (mn2 - 0.5) + 0.5 * np.clip((py - 0.15) / 0.6, 0, 1), 0, 1)
    mudC = mx(L_(mud), L_(dried), dry) * (0.85 + 0.3 * hi)[:, None]
    col = mx(col, mudC, mudA)
    # ince toz: üst kolun üst yüzleri
    upf = np.clip((ny_ - 0.3) / 0.5, 0, 1)
    dA = np.clip(0.08 + 0.35 * upf * (0.4 + 0.6 * mn), 0, 0.5) * (1 - 0.6 * polA)
    col = mx(col, L_(dust) * (0.85 + 0.3 * n2)[:, None], dA)
    C = C.copy()
    C[ii] = col
    H = P.H.copy()
    H[ii] = H[ii] - dep + 0.0015 * mudA * (mn2 > 0.6) - 0.0002 * rustA * (rn2 < 0.4)
    P.H = H
    GLn = P.GL.copy()
    GLn[ii] = GLn[ii] + np.where(polA > 0.3, -0.02 + 0.15 * rn2, 0.10 * (1 - mudA) + 0.02)
    P.GL = GLn
    P.cls[ii] = np.where(polA > 0.3, STEEL, EARTH).astype(P.cls.dtype)
    return C


def gear_mud(P, C, wheels, mud=0x4A3F31, dried=0x72665A, k=1.0, cav_k=0.3):
    """Yürüyüş takımında çamur (koşucunun tozundan önce): wheels [(xc, z, y, R)] (yürüyüş tekeri, avara, zincir dişlisi; xc
    tekerin ortası). Alt yarıda ve jantta kalın, göbekte ve kolların arasındaki kuytuda birikmiş, kuruyup açılmış lekeler.
    Lastik bandajın yanları da çamurlanır. Sınıf değişmez. cav_k: kuytu payı (çok kaburgalı tekerde küçült, yoksa disk
    baştan sona çamur rengi olur)."""
    import numpy as np
    m = P.cover & (P.pid == P.PID['base'])
    acc = np.zeros(P.x.shape, np.float32)
    for (xc, zc, yc, R) in wheels:
        sel = m & (np.abs(P.x - xc) < 0.34) & (np.abs(P.z - zc) < R * 1.04) & (np.abs(P.y - yc) < R * 1.04)
        if not sel.any():
            continue
        ii = np.nonzero(sel)
        rr = np.sqrt((P.z[ii] - zc) ** 2 + (P.y[ii] - yc) ** 2) / R
        low = np.clip(0.5 + 0.6 * (yc - P.y[ii]) / R, 0, 1)
        rim = np.clip((rr - 0.70) / 0.22, 0, 1)
        hub = np.clip((0.32 - rr) / 0.15, 0, 1)
        a = (0.18 + 0.55 * low + 0.35 * rim * low + 0.2 * hub) * (rr < 1.04)
        acc[ii] = np.maximum(acc[ii], a)
    x, y, z = P.x, P.y, P.z
    n = P.fbm(x * 9 + 1.7, y * 9 + 3.9, z * 9 + 0.3, 3)
    n_ = P.fbm(x * 23 + 4.1, y * 23 + 0.9, z * 23 + 6.2, 2)
    cav = np.clip((0.85 - P.AO) / 0.4, 0, 1)
    amt = acc * np.clip(0.45 + 1.1 * (n - 0.5), 0, 1) * k + cav_k * cav * (acc > 0)
    amt = np.clip(amt, 0, 0.9) * (acc > 0)
    dry = np.clip(0.4 + 0.9 * (n_ - 0.5) + 0.4 * (y - 0.3), 0, 1)
    mc = P.mix(P.lin_hex(mud), P.lin_hex(dried), dry) * (0.85 + 0.3 * P.hi)[..., None]
    return P.mix(C, mc, amt)


def wheel_paint(P, C, wheels, dust=0x8E836C, mud=0x4A3F31, dried=0x72665A, kd=1.0, km=1.0, steel=0x6E7276, rust=0x5A3420,
                polish=0xA29E96):
    """Yürüyüş takımının boyalı yüzleri (yürüyüş tekeri, avara, zincir dişlisi) bütünüyle burada boyanır (2026-12-23, ZSU-23-4'ün
    ilk pişirmesi: koşucunun yere yakın tozu doğrusal karışımda koyu yeşili çabuk örtüyor, kaburgalı diskler baştan sona bej
    görünüyordu; kullanıcının görsellerinde tekerler yeşil, kuytuları koyu). Sınıf EARTH olur: koşucu üstüne toz, çamur sıçraması,
    solma ve boya atığı koymaz, kuytu kiri ve AO kalır; EARTH'ün parlaklık gürültüsü (0,72 + 0,56 fbm(7x)) önceden bölünür.
      - boya: kendi rengi, ince kir filmiyle biraz koyu;
      - toz: aşağı doğru artan ince örtü, kaburgaların ve göbeğin üst yüzlerinde birikmiş;
      - çamur: alt yarıda kalın (yaşı koyu, kenarları kuruyup açılmış), alt yarının kuytularında (kaburga dipleri, jantın iç köşesi)
        dolu, orta yüksekliğe dek sıçrama lekeleri;
      - taş vuruğu: dış jant kenarında ve göbek kapağında çıplak çelik, çevresinde pas;
      - avara jantlarının sırtı ve zincir dişlisinin dişleri (paletle sürtünür) parlamış çelik (STEEL).
    wheels [(xc, z, y, R)] ya da [(xc, z, y, R, tür)]: tür 'w' yürüyüş tekeri (varsayılan), 'i' avara, 's' zincir dişlisi (R diş
    ucu). kd tozun, km çamurun çarpanı. C'yi döndürür; P.H, P.GL ve P.cls'yi değiştirir."""
    import numpy as np
    K = P.K
    m = P.cover & (P.pid == P.PID['base']) & (P.cls == K.PAINT)
    shp = P.x.shape
    LOW = np.full(shp, -1.0, np.float32)
    RR = np.zeros(shp, np.float32)
    RAD = np.zeros(shp, np.float32)
    KIND = np.zeros(shp, np.int8)
    for wv in wheels:
        xc, zc, yc, R = wv[:4]
        kind = {'w': 1, 'i': 2, 's': 3}[wv[4] if len(wv) > 4 else 'w']
        sel = m & (np.abs(P.x - xc) < 0.20) & (np.abs(P.z - zc) < R * 1.03) & (np.abs(P.y - yc) < R * 1.03)
        if not sel.any():
            continue
        ii = np.nonzero(sel)
        dz_, dy_ = P.z[ii] - zc, P.y[ii] - yc
        r_ = np.sqrt(dz_ ** 2 + dy_ ** 2) + 1e-6
        ok = r_ < R * 1.03
        LOW[ii] = np.where(ok, np.clip(0.5 - 0.5 * dy_ / R, 0, 1), LOW[ii])
        RR[ii] = np.where(ok, r_ / R, RR[ii])
        RAD[ii] = np.where(ok, (P.nz[ii] * dz_ + P.ny[ii] * dy_) / r_, RAD[ii])
        KIND[ii] = np.where(ok, kind, KIND[ii])
    t = LOW >= 0
    if not t.any():
        return C
    ii = np.nonzero(t)
    x, y, z = P.x[ii], P.y[ii], P.z[ii]
    nx_ = P.nx[ii]
    low, rr, rad, kind = LOW[ii], RR[ii], RAD[ii], KIND[ii]
    f, L_ = P.fbm, P.lin_hex
    hi, n2 = P.hi[ii], P.n2[ii]

    def mx(a_, b_, w_):
        w_ = np.broadcast_to(np.asarray(np.clip(w_, 0, 1), np.float32), (len(x),))[:, None]
        return a_ * (1 - w_) + b_ * w_

    up = np.clip((P.ny[ii] - 0.3) / 0.5, 0, 1)
    cav = np.clip((0.86 - P.AO[ii]) / 0.36, 0, 1)
    n = f(x * 9 + 1.7, y * 9 + 3.9, z * 9 + 0.3, 3)
    n_ = f(x * 23 + 4.1, y * 23 + 0.9, z * 23 + 6.2, 2)
    sp = f(x * 41 + 2.2, y * 41 + 7.3, z * 41 + 1.9, 2)
    ch = f(x * 15 + 2.3, y * 15 + 5.1, z * 15 + 1.7, 3)
    col = C[ii] * 0.9
    # toz
    dA = kd * ((0.04 + 0.15 * low ** 1.4) * (0.6 + 0.8 * n_) + 0.2 * up * (0.5 + 0.5 * n))
    col = mx(col, L_(dust) * (0.85 + 0.3 * n2)[:, None], np.clip(dA, 0, 0.45))
    # çamur
    mA = km * np.clip((low - 0.42) * 1.9, 0, 1) * np.clip(0.35 + 1.3 * (n - 0.45), 0, 1)
    mA = np.maximum(mA, km * 0.75 * cav * np.clip((low - 0.25) * 2.0, 0, 1))
    mA = np.maximum(mA, km * 0.65 * (sp > 0.70) * np.clip(low * 1.6 - 0.2, 0, 1))
    mA = np.clip(mA, 0, 0.9)
    dry = np.clip(0.3 + 0.9 * (n_ - 0.5) + 0.6 * (1 - low) - 0.3 * cav, 0, 1)
    mc = mx(L_(mud), L_(dried), dry) * (0.85 + 0.3 * hi)[:, None]
    col = mx(col, mc, mA)
    # taş vuruğu
    rimz = np.where(kind == 1, (rr > 0.86) & (rr < 0.905), (rr > 0.85) & (rr < 0.93)) & (np.abs(nx_) > 0.5)
    hubz = (rr < 0.20) & (np.abs(nx_) > 0.5)
    chip = (rimz | hubz) & (ch > 0.70) & (mA < 0.5)
    halo = (rimz | hubz) & (ch > 0.64) & ~chip & (mA < 0.6)
    col = np.where(halo[:, None], mx(col, L_(rust) * (0.8 + 0.4 * hi)[:, None], 0.55), col)
    col = np.where(chip[:, None], L_(steel) * (0.75 + 0.4 * hi)[:, None], col)
    # parlamış çelik
    pol = ((kind == 2) & (rr > 0.93) & (rad > 0.7)) | ((kind == 3) & (rr > 0.84) & (np.abs(nx_) < 0.6))
    pcol = L_(polish) * (0.8 + 0.3 * hi)[:, None] * (0.85 + 0.15 * n_)[:, None]
    pcol = mx(pcol, mc, 0.35 * mA)
    col = np.where(pol[:, None], pcol, col)
    # EARTH'ün parlaklık gürültüsünü önceden böl
    en = 0.72 + 0.56 * f(x * 7, y * 7, z * 7, 3)
    col = np.where(pol[:, None], col, col / np.maximum(en, 0.3)[:, None])
    C = C.copy()
    C[ii] = col
    H = P.H.copy()
    H[ii] = H[ii] + 0.0012 * mA * (n_ > 0.55) - 0.0001 * chip
    P.H = H
    GLn = P.GL.copy()
    GLn[ii] = GLn[ii] + np.where(pol, 0.12, 0.11 * (1 - mA) + 0.05 * mA * (1 - dry))
    P.GL = GLn
    P.cls[ii] = np.where(pol, K.STEEL, K.EARTH).astype(P.cls.dtype)
    return C


def mud_band(P, C, mask, y0, y1, k=0.7, mud=0x4A3F31, dried=0x72665A, freq=6.0):
    """Gövdenin alt kenarında çamur: mask içindeki yüzlerde y0'da k kadar, y1'e doğru sönen; sıçrama lekeleri ve dikey akıntı
    (yağmurla aşağı inen)."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    g_ = np.clip((y1 - y) / max(y1 - y0, 1e-3), 0, 1) ** 0.9
    n = P.fbm(x * freq + 2.3, y * freq + 7.1, z * freq + 4.6, 3)
    sp = P.fbm(x * 27 + 1.1, y * 27 + 5.5, z * 27 + 3.3, 2)
    drip = P.fbm(x * 14 + 3.0, y * 0.7, z * 14 + 1.0, 3)
    amt = k * g_ * np.clip(0.4 + 1.2 * (n - 0.5), 0, 1)
    amt = np.maximum(amt, 0.6 * k * g_ ** 0.5 * (sp > 0.66))
    amt = np.maximum(amt, 0.45 * k * np.clip((y1 + 0.15 - y) / max(y1 - y0, 1e-3), 0, 1) * np.clip((drip - 0.6) / 0.15, 0, 1))
    amt = np.clip(amt, 0, 0.9) * mask
    dry = np.clip(0.45 + 0.9 * (sp - 0.5) + 0.5 * (y - y0), 0, 1)
    mc = P.mix(P.lin_hex(mud), P.lin_hex(dried), dry) * (0.85 + 0.3 * P.hi)[..., None]
    return P.mix(C, mc, amt)


def soften_streaks(P, C, wear, keep=0.3, mask=None):
    """Koşucunun yağmur izi (fbm(x*13, y*0,55, z*13): 7 cm aralıklı dikey şerit, 0,26 × WEAR) küçük topta iyi duruyor, 2 m'lik
    düz zırh yüzünde oluklu sac gibi (ZSU-57-2'nin ilk pişirmesi). Kanca aynı gürültüyü hesaplar ve önceden böler: koşucudan
    sonra şeridin yalnız keep kadarı kalır. Yerine seyrek ve geniş akıntılar: rain_streaks. Sınıflar kancadaki son hâlinden
    (palet baklası EARTH / STEEL olduysa)."""
    import numpy as np
    K = P.K
    cl = P.cls
    m = (cl == K.PAINT) | (cl == K.BLACK) | (cl == K.CONCRETE) | (cl == K.STEEL)
    if mask is not None:
        m = m & mask
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk = P.fbm(P.x * 13 + 5.0, P.y * 0.55, P.z * 13, 3)
    s = 0.26 * wear * side * np.clip((stk - 0.47) / 0.22, 0, 1) * m
    g_ = (1 - keep * s) / np.maximum(1 - s, 0.3)
    return C * g_[..., None].astype(C.dtype)


def rain_streaks(P, C, mask, k=0.15, wash=0.10, dust=0x8E836C):
    """Seyrek, geniş, düzensiz yağmur akıntısı (dik yüzlerde): 15–40 cm aralıklı kir şeritleri; yukarıda başlayıp aşağı doğru
    incelir ve kesilir, yer yer altında açık toz akıntısı. Kuytunun (kapak, cıvata, kenar) altında daha belirgin."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    a = P.fbm(x * 3.1 + 2.1, y * 0.24 + 0.7, z * 3.1 + 5.3, 3)
    b = P.fbm(x * 7.3 + 1.3, y * 0.55 + 4.0, z * 7.3 + 0.4, 2)
    c = P.fbm(x * 1.3 + 8.1, y * 1.9 + 2.2, z * 1.3 + 3.7, 2)
    st = np.clip((a - 0.56) / 0.10, 0, 1) * np.clip((b - 0.38) / 0.25, 0, 1) * np.clip((c - 0.35) / 0.2, 0, 1)
    cav = np.clip((0.9 - P.AO) / 0.4, 0, 1)
    st = st * (0.75 + 0.5 * cav) * side * mask
    C = C * (1 - k * np.clip(st, 0, 1))[..., None]
    w = np.clip(1 - np.abs(a - 0.47) / 0.05, 0, 1) * np.clip((b - 0.55) / 0.2, 0, 1) * side * mask
    return P.mix(C, P.lin_hex(dust) * (0.9 + 0.2 * P.n2)[..., None], wash * w)


def tyre_paint(P, C, near, wheels, rubber=0x272624, dust=0x8E836C, mud=0x4A3F31, dried=0x72665A, k=1.0, kd=1.0):
    """Yürüyüş tekerinin lastik bandajı: koşucunun tozu lastiği bej yapıyordu (EARTH olur, tozu ve çamuru burada). Koyu kauçuk,
    sırtta (yere basan yüz) açık toz ve parlamış yer yer, yanaklarda aşağı doğru artan toz, alt yarıda kuruyan çamur kabuğu.
    wheels [(xc, z, y, R)]; bandaj R-0,065…R. kd tozun çarpanı (doğrusal karışımda az toz koyu kauçuğu çabuk açar)."""
    import numpy as np
    m = P.cover & near(RUBBER_C)
    acc = np.zeros(P.x.shape, np.float32)
    tread = np.zeros(P.x.shape, bool)
    low = np.zeros(P.x.shape, np.float32)
    for (xc, zc, yc, R) in wheels:
        sel = m & (np.abs(P.x - xc) < 0.30) & (np.abs(P.z - zc) < R + 0.01) & (np.abs(P.y - yc) < R + 0.01)
        if not sel.any():
            continue
        ii = np.nonzero(sel)
        dz_, dy_ = P.z[ii] - zc, P.y[ii] - yc
        r_ = np.sqrt(dz_ ** 2 + dy_ ** 2) + 1e-6
        ok = (r_ > R - 0.07) & (r_ < R + 0.01)
        nr = (P.nz[ii] * dz_ + P.ny[ii] * dy_) / r_
        acc[ii] = np.where(ok, 1.0, acc[ii])
        tread[ii] = tread[ii] | (ok & (nr > 0.7))
        low[ii] = np.where(ok, np.clip(0.5 - 0.6 * dy_ / R, 0, 1), low[ii])
    t = acc > 0
    if not t.any():
        return C
    x, y, z = P.x, P.y, P.z
    n = P.fbm(x * 11 + 0.7, y * 11 + 2.9, z * 11 + 5.1, 3)
    n_ = P.fbm(x * 31 + 3.3, y * 31 + 1.4, z * 31 + 2.6, 2)
    base = P.lin_hex(rubber) * (0.85 + 0.3 * n_)[..., None]
    dA = np.where(tread, 0.30 + 0.25 * n, 0.12 + 0.40 * low * n + 0.10 * low) * kd
    col = P.mix(base, P.lin_hex(dust) * (0.85 + 0.3 * n_)[..., None], np.clip(dA, 0, 0.7))
    mA = np.clip((low - 0.35) * 1.6 * k, 0, 1) * np.clip(0.3 + 1.2 * (n - 0.45), 0, 1)
    dry = np.clip(0.35 + 1.0 * (n_ - 0.5) + 0.4 * (1 - low), 0, 1)
    mc = P.mix(P.lin_hex(mud), P.lin_hex(dried), dry) * (0.85 + 0.3 * P.hi)[..., None]
    col = P.mix(col, mc, np.clip(mA, 0, 0.85))
    P.GL = np.where(t, 0.07 + 0.06 * tread * (n_ > 0.6) - 0.04 * mA, P.GL).astype(np.float32)
    P.cls[t] = EARTH
    return np.where(t[..., None], col, C)


def track_pins(nodes, spec, iters=3, top=None):
    """Düğümlerden pim noktaları ve gerçek adım: yarıçapı adıma bağlı düğüm (zincir dişlisi: ('S', diş sayısı)) her yinelemede
    yeniden hesaplanır. top: track_loop'taki üst yol dayanakları."""
    pitch = spec.pitch
    for _ in range(iters):
        nd = []
        for (c, r, s) in nodes:
            if isinstance(r, tuple):
                teeth = r[1]
                r = pitch / (2 * math.sin(math.pi / teeth))
            nd.append((c, r, s))
        pts = track_loop(nd, top=top)
        L = loop_len(pts)
        N = max(8, round(L / spec.pitch))
        pitch = L / N
    return resample(pts, N), pitch, nd


def sprocket_phase(pins, c, R):
    """Zincir dişlisine sarılan bir pimin açısı (dişlerin dibi oraya gelir)."""
    c = Vector(c)
    best = None
    for p in pins:
        d = (p - c).length
        if abs(d - R) < 0.012:
            a = math.atan2(p.y - c.y, p.x - c.x)
            if best is None or abs(math.sin(a)) < abs(math.sin(best)):
                best = a
    return best or 0.0


def spare_link(g, M, spec, col=TRACK_C, cls=TRACK_K, lvl=None):
    """Yedek bakla (gövdeye bağlı): M bakla çerçevesi (x enine, y boyuna, z dış yüz)."""
    W, L = spec.width, spec.pitch
    hh, hw, hl = spec.horn
    with g.at(M):
        with g.lvl(lvl or 0):
            box(g, (0, 0, 0), (W, L - 0.01, spec.ein + spec.eout), col, cls, bev=0.004)
            box(g, (0, 0, (spec.ein + spec.eout) / 2 + spec.grouser / 2), (W - 0.05, 0.026, spec.grouser), col, cls, bev=0.004)
            prism(g, [(-hl / 2, -(spec.ein + spec.eout) / 2), (hl / 2, -(spec.ein + spec.eout) / 2), (hl * 0.28, -(spec.ein + spec.eout) / 2 - hh),
                      (-hl * 0.28, -(spec.ein + spec.eout) / 2 - hh)], -hw / 2, hw / 2, 'xy', col, cls,
                  M=Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
            for (xa, xb) in ((W / 2 - 0.075, W / 2 - 0.004), (-W / 2 + 0.004, -W / 2 + 0.075)):
                cylp(g, (xa, L / 2, 0), (xb, L / 2, 0), spec.knuckle, col, cls, n=8)
            for (xa, xb) in ((W / 2 - 0.15, W / 2 - 0.08), (-W / 2 + 0.08, -W / 2 + 0.15)):
                cylp(g, (xa, -L / 2, 0), (xb, -L / 2, 0), spec.knuckle, col, cls, n=8)
            if spec.window:
                for sa in (-1, 1):
                    for sx in (-1, 1):
                        a0, a1 = sa * 0.016, sa * (L / 2 - 0.022)
                        x0, x1 = sx * 0.06, sx * (W / 2 - 0.075)
                        zz = (spec.ein + spec.eout) / 2 + 0.0008
                        quad(g, [(x0, a0, zz), (x1, a0, zz), (x1, a1, zz), (x0, a1, zz)], (0, 0, 1), WIN_C, BLACK)


# ================================================================ T-54 yürüyüş takımı
def _side_frame(xc, side, c):
    """Teker çerçevesi: yerel +x dışa (side), köken tekerin ortası."""
    return Tr(xc, c[1], c[0]) @ (Sc(side, 1, 1) if side < 0 else Matrix.Identity(4))


def roadwheel_t54(g, xc, side, c, R=0.415, gap=0.0375, w=0.17, lvl_inner=1, lvl_holes=1):
    """T-54 yürüyüş tekeri (çift disk, "deniz yıldızı"): c (z, y) merkez. Her disk 0,17 m, arada kılavuz dişleri için boşluk.
    Dış disk: lastik bandaj, jant, içe çanaklı disk üstünde beş kaburga, aralarında küçük delikler, göbek kapağı (altı
    cıvata, gres nipeli). İç disk sade. Lastik: RUBBER."""
    t0, t1 = gap, gap + w
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            tyre = [(R - 0.06, a), (R - 0.023, a), (R - 0.006, a + sgn * 0.011), (R, a + sgn * 0.024), (R, b - sgn * 0.024),
                    (R - 0.006, b - sgn * 0.011), (R - 0.023, b), (R - 0.06, b)]
            lathe_s(g, (0, 0, 0), 'x', tyre, RUBBER_C, RUBBER, n=36, sectors=6, lvl=None if sgn > 0 else lvl_inner)
        # dış disk
        prof = [(0.0, t0 + 0.005), (R - 0.062, t0 + 0.005), (R - 0.058, t1 - 0.008), (R - 0.065, t1 + 0.004), (R - 0.085, t1 + 0.006),
                (0.27, t1 - 0.014), (0.20, t1 - 0.036), (0.15, t1 - 0.044), (0.122, t1 - 0.034), (0.108, t1 + 0.0), (0.100, t1 + 0.012),
                (0.090, t1 + 0.016)]
        lathe(g, (0, 0, 0), 'x', prof, n=32)
        lathe(g, (0, 0, 0), 'x', [(0.090, t1 + 0.016), (0.084, t1 + 0.034), (0.070, t1 + 0.044), (0.040, t1 + 0.049), (0.0, t1 + 0.050)], n=24)
        # beş kaburga ("deniz yıldızı" kolları): çanağın biçimini izleyen üç parça, göbekte geniş, jantta dar
        ST = ((0.128, t1 - 0.040, 0.048, 0.016), (0.20, t1 - 0.039, 0.034, 0.015), (0.27, t1 - 0.017, 0.023, 0.013),
              (0.322, t1 + 0.000, 0.015, 0.010))
        for k in range(5):
            ang = 2 * math.pi * k / 5 + 0.3
            cs, sn = math.cos(ang), math.sin(ang)
            secs = []
            for (rr, tt, hw, hh) in ST:
                secs.append([(tt + ht, rr * sn + hx * cs, rr * cs - hx * sn)
                             for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.62, hh), (-hw * 0.62, hh))])
            loft(g, secs)
        with g.lvl(lvl_holes):
            # kolların arasındaki beş delik (çanağın eğimine yatık koyu disk)
            for k in range(5):
                ang = 2 * math.pi * (k + 0.5) / 5 + 0.3
                rr = 0.24
                T_ = Vector((0, math.cos(ang), -math.sin(ang)))
                cyl(g, (t1 - 0.0234 + 0.0012, rr * math.sin(ang), rr * math.cos(ang)), 0.022, 0.004, 'x', WIN_C, BLACK, n=10,
                    M=Matrix.Rotation(0.305, 4, T_))
        with g.lvl(2):
            for k in range(6):
                ang = 2 * math.pi * k / 6
                nut(g, (t1 + 0.017, 0.098 * math.sin(ang), 0.098 * math.cos(ang)), (1, 0, 0), 0.02)
            cyl(g, (t1 + 0.052, 0, 0), 0.008, 0.008, 'x', BRASS_C, BRASS, n=6)
        # iç disk (göbeğe dek düz) ve göbek mili (dişler arasında görünür)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.005), (R - 0.062, -t0 - 0.005), (R - 0.058, -t1 + 0.008), (R - 0.075, -t1 - 0.004),
                                  (0.16, -t1 - 0.004), (0.10, -t1 - 0.03), (0.0, -t1 - 0.03)], n=28, lvl=lvl_inner)
        cyl(g, (0, 0, 0), 0.115, 2 * t0 + 0.012, 'x', n=20, lvl=max(1, lvl_inner))


def arm_t54(g, xc, side, c, hull_x, piv=(0.30, 0.10), w=0.08):
    """Burulma çubuğu kolu: gövde yanındaki yuvadan (tekerin piv kadar önü ve üstü) tekerin göbeğine; gövdede kol yatağı."""
    z, y = c
    pz, py = z + piv[0], y + piv[1]
    xi = xc - side * 0.215            # iç diskin iç yüzü
    xa, xb = (hull_x, xi) if side > 0 else (xi, hull_x)
    with g.lvl(1):
        P = []
        for (zz, yy, hh) in ((pz, py, 0.07), (z, y, 0.06)):
            for (dx, dh) in ((xa, -1), (xb, -1), (xb, 1), (xa, 1)):
                P.append((dx, yy + dh * hh * 0.5, zz))
        hexa(g, P)
        # kol yatağı (gövdeden çıkan burulma çubuğu başı): iç diske değmeden
        cylp(g, (hull_x - side * 0.01, py, pz), (xi - side * 0.012, py, pz), 0.085, n=16)
        cylp(g, (hull_x - side * 0.005, y, z), (xi + side * 0.004, y, z), 0.075, n=16)


def idler_t54(g, xc, side, c, R=0.29, spokes=8, crank_to=None, phase=0.0, lvl_inner=1):
    """Avara (T-54): iki parmaklı (sekiz kollu) döküm disk, jantlarının arasından kılavuz dişleri geçer; göbek kapağı;
    krank kolu gövdedeki gergi yuvasına."""
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * 0.040, sgn * 0.165
            lathe_s(g, (0, 0, 0), 'x', [(R - 0.035, a), (R - 0.004, a), (R, a + sgn * 0.01), (R, b - sgn * 0.01), (R - 0.004, b),
                                        (R - 0.035, b)], n=36, sectors=6, closed=True, lvl=None if sgn > 0 else lvl_inner)
            mid = sgn * 0.10
            for k in range(spokes):
                ang = phase + 2 * math.pi * k / spokes
                cs, sn = math.cos(ang), math.sin(ang)
                P = []
                for (rr, hw) in ((0.085, 0.022), (R - 0.03, 0.016)):
                    for (hx, ht) in ((-hw, -0.022), (hw, -0.022), (hw, 0.022), (-hw, 0.022)):
                        P.append((mid + ht, rr * sn + hx * cs, rr * cs - hx * sn))
                hexa(g, P, lvl=None if sgn > 0 else lvl_inner)
        lathe(g, (0, 0, 0), 'x', [(0.0, -0.15), (0.09, -0.15), (0.09, 0.15), (0.075, 0.17), (0.05, 0.18), (0.0, 0.181)], n=20)
        with g.lvl(2):
            nut_ring(g, (0.168, 0, 0), (1, 0, 0), 0.07, 6, 0.018)
    if crank_to is not None:
        z, y = c
        cz, cy = crank_to
        xi = xc - side * 0.17
        hx = xi - side * 0.05
        with g.lvl(1):
            P = []
            for (zz, yy, hh) in ((z, y, 0.10), (cz, cy, 0.12)):
                for (dx, dh) in ((min(xi, hx), -1), (max(xi, hx), -1), (max(xi, hx), 1), (min(xi, hx), 1)):
                    P.append((dx, yy + dh * hh * 0.5, zz))
            hexa(g, P)
            cyl(g, ((xi + hx) / 2, cy, cz), 0.09, 0.07, 'x', n=16)


def sprocket_t54(g, xc, side, c, Rp, teeth=14, phase=0.0, rings=(0.095, 0.045), hub_x=0.99):
    """Zincir dişlisi (T-54, arkada): iki dişli çember (pimler dişlerin dibine oturur), aralarında göbek tamburu, dış yüzde
    hafifletme delikli tabla ve cıvatalı göbek; içte son dişli kutusu."""
    z, y = c
    Rt = Rp + 0.036
    dA = 2 * math.pi / teeth
    pts = []
    for k in range(teeth):
        th = phase + k * dA
        for (rr, da) in ((Rp - 0.026, 0.0), (Rp - 0.012, 0.075), (Rp + 0.004, 0.115), (Rt - 0.010, dA / 2 - 0.05), (Rt, dA / 2 - 0.02),
                         (Rt, dA / 2 + 0.02), (Rt - 0.010, dA / 2 + 0.05), (Rp + 0.004, dA - 0.115), (Rp - 0.012, dA - 0.075)):
            pts.append((z + rr * math.cos(th + da), y + rr * math.sin(th + da)))
    xo, th_ = rings
    per = len(pts) // teeth
    halves = []
    for (k0, k1) in ((0, teeth // 2), (teeth // 2, teeth)):
        outer = pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]]
        a_s, a_e = phase + k0 * dA, phase + k1 * dA
        inner = [(z + 0.215 * math.cos(a_s + (a_e - a_s) * j / 14), y + 0.215 * math.sin(a_s + (a_e - a_s) * j / 14)) for j in range(15)]
        halves.append(outer + inner[::-1])
    for sgn in (1, -1):
        x0 = xc + side * sgn * xo - th_ / 2
        for hp in halves:
            plate(Split(g, 50), hp, [], x0, x0 + th_, 'zy', bev=0.004)
    with g.at(_side_frame(xc, side, c)):
        # tambur ve iki yanağı
        lathe(g, (0, 0, 0), 'x', [(0.0, -xo + th_ / 2), (0.225, -xo + th_ / 2), (0.225, xo - th_ / 2), (0.0, xo - th_ / 2)], n=28, lvl=1)
        # dış tabla, delikleri ve göbek
        lathe(g, (0, 0, 0), 'x', [(0.23, xo + th_ / 2), (0.215, xo + th_ / 2 + 0.012), (0.13, xo + th_ / 2 + 0.03), (0.105, xo + th_ / 2 + 0.07),
                                  (0.08, xo + th_ / 2 + 0.08), (0.0, xo + th_ / 2 + 0.08)], n=28)
        with g.lvl(1):
            for k in range(8):
                ang = 2 * math.pi * (k + 0.5) / 8
                cyl(g, (xo + th_ / 2 + 0.0221, 0.172 * math.sin(ang), 0.172 * math.cos(ang)), 0.026, 0.004, 'x', WIN_C, BLACK, n=10,
                    M=Matrix.Rotation(-0.21, 4, Vector((0, math.cos(ang), -math.sin(ang)))))
        with g.lvl(2):
            nut_ring(g, (xo + th_ / 2 + 0.081, 0, 0), (1, 0, 0), 0.055, 8, 0.02)
            nut_ring(g, (xo + th_ / 2 + 0.004, 0, 0), (1, 0, 0), 0.222, 16, 0.018)
        # son dişli kutusu (gövde yanında)
        L_ = abs(xc - side * (xo + th_ / 2) - hub_x)
        cyl(g, (-xo - th_ / 2 - L_ / 2, 0, 0), 0.24, L_, 'x', n=28, bev=0.01)
        with g.lvl(2):
            nut_ring(g, (-xo - th_ / 2 - 0.004, 0, 0), (1, 0, 0), 0.215, 12, 0.02)


def shock_t54(g, xc, side, c, hull_x):
    """Kanatlı hidrolik amortisör (gövde yanında, tekerin üstünde) ve kola bağlantı çubuğu."""
    z, y = c
    x0 = hull_x
    with g.lvl(1):
        cyl(g, (x0 + side * 0.06, y + 0.34, z + 0.05), 0.085, 0.12, 'x', n=16, bev=0.01)
        box(g, (x0 + side * 0.06, y + 0.34, z - 0.07), (0.10, 0.06, 0.16), bev=0.01)
        cylp(g, (x0 + side * 0.10, y + 0.30, z - 0.12), (x0 + side * 0.10, y + 0.11, z + 0.08), 0.018, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        nut_ring(g, (x0 + side * 0.121, y + 0.34, z + 0.05), (side, 0, 0), 0.06, 6, 0.016)


def bumpstop(g, side, z, y, hull_x):
    """Teker kolunun tamponu (gövde yanında, kolun üstünde)."""
    with g.lvl(1):
        box(g, (hull_x + side * 0.05, y, z), (0.10, 0.08, 0.14), bev=0.01)
        cyl(g, (hull_x + side * 0.05, y - 0.06, z), 0.035, 0.05, 'y', RUBBER_C, RUBBER, n=10)


# ================================================================ ışıklar
def headlamp(g, c, d=(0, 0, 1), r=0.085, L=0.13, col=None, stalk=0.12, cover=False):
    """FG-102 tipi far: çanak gövde (arkası kubbe), krom olmayan boyalı çerçeve, çizgili cam (içi yansıtıcı), altta ayak.
    cover: karartma kapağı (yarık)."""
    M, _ = look(c, Vector(c) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, -L), (r * 0.55, -L + 0.006), (r * 0.9, -L * 0.7), (r, -L * 0.35), (r, -0.006), (r * 1.08, -0.004),
                                  (r * 1.08, 0.008), (r * 0.94, 0.012)], col, PAINT, n=20)
        lathe(g, (0, 0, 0), 'z', [(r * 0.94, 0.012), (r * 0.6, 0.016), (0.0, 0.018)], LENS_C, GLASS, n=20)
        if cover:
            lathe(g, (0, 0, 0.004), 'z', [(r * 1.1, 0.012), (r * 1.1, 0.026), (0.0, 0.03)], col, PAINT, n=20)
            box(g, (0, -r * 0.25, 0.031), (r * 0.9, 0.012, 0.004), WIN_C, BLACK, lvl=1)
        cylp(g, (0, -r * 0.8, -L * 0.45), (0, -r - stalk, -L * 0.45), 0.014, col, PAINT, n=8)
        with g.lvl(2):
            nut(g, (r * 1.08, 0, 0.002), (1, 0, 0), 0.012)


def lamp_cage(g, c, d, w, h, depth, r=0.008, col=None):
    """Far koruyucusu: kare boru çerçeve ve önde çapraz çubuklar (c lambanın önü, d ileri)."""
    M = basis(c, d, (0, 1, 0))
    with g.at(M):
        x, y = w / 2, h / 2
        z0, z1 = -depth, 0.03
        for (a, b) in (((-x, -y, z1), (x, -y, z1)), ((x, -y, z1), (x, y, z1)), ((x, y, z1), (-x, y, z1)), ((-x, y, z1), (-x, -y, z1)),
                       ((-x, -y, z0), (-x, -y, z1)), ((x, -y, z0), (x, -y, z1)), ((-x, y, z0), (-x, y, z1)), ((x, y, z0), (x, y, z1))):
            cylp(g, a, b, r, col, PAINT, n=6)
        cylp(g, (-x, -y, z1), (x, y, z1), r * 0.8, col, PAINT, n=6, lvl=1)
        cylp(g, (x, -y, z1), (-x, y, z1), r * 0.8, col, PAINT, n=6, lvl=1)


def taillight(g, c, d=(0, 0, -1), col=None):
    """GST-64 tipi stop/konvoy lambası: küçük kutu, kırmızı cam, üstte siper."""
    M = basis(c, d, (0, 1, 0))
    with g.at(M):
        box(g, (0, 0, -0.03), (0.11, 0.07, 0.06), col, PAINT, bev=0.006)
        box(g, (0, 0.005, 0.0015), (0.08, 0.035, 0.004), RED_C, GLASS, lvl=1)
        box(g, (0, 0.04, 0.012), (0.12, 0.006, 0.03), col, PAINT, lvl=1)


# ================================================================ aletler
def shovel(g, p, d, up, L=1.05, col=WOOD2_C):
    """Kürek: çelik ağız (hafif çukur), sap borusu, ahşap sap; p sapın ucu, d ağza doğru, up ağzın sırtı."""
    M = basis(p, d, up)
    with g.at(M):
        cyl(g, (0, 0, L * 0.38), 0.018, L * 0.76, 'z', col, WOOD, n=8)
        cyl(g, (0, 0, L * 0.77), 0.024, 0.06, 'z', None, PAINT, n=8, r2=0.03)
        prism(g, [(-0.1, L * 0.79), (0.1, L * 0.79), (0.095, L * 0.97), (0.0, L + 0.03), (-0.095, L * 0.97)], -0.004, 0.0, 'xz', None, PAINT)


def axe(g, p, d, up, L=0.62):
    M = basis(p, d, up)
    with g.at(M):
        cyl(g, (0, 0, L / 2), 0.016, L, 'z', WOOD2_C, WOOD, n=8)
        prism(g, [(-0.02, L - 0.05), (0.02, L - 0.05), (0.16, L - 0.075), (0.16, L + 0.02), (0.02, L - 0.0), (-0.035, L - 0.01), (-0.035, L - 0.04)],
              -0.012, 0.012, 'xz', STEEL_C, STEEL)


def crowbar(g, p0, p1, r=0.016):
    """Levye: çelik çubuk, bir ucu yassı ve kıvrık."""
    p0, p1 = Vector(p0), Vector(p1)
    u = (p1 - p0).normalized()
    cylp(g, p0, p1 - u * 0.08, r, STEEL_C, STEEL, n=8)
    cylp(g, p1 - u * 0.08, p1, r, STEEL_C, STEEL, n=8, r2=r * 0.4)


def sledge(g, p, d, up, L=0.85):
    M = basis(p, d, up)
    with g.at(M):
        cyl(g, (0, 0, L / 2), 0.017, L, 'z', WOOD2_C, WOOD, n=8)
        box(g, (0, 0, L + 0.03), (0.06, 0.06, 0.20), STEEL_C, STEEL, M=Ry(math.pi / 2), bev=0.008)


def tow_cable(g, pts, r=0.0135, eyes=True, lvl=None):
    """Çelik çekme halatı (ip dokulu), uçlarında yüksük gözler."""
    tube(g, pts, r, STEEL_C, STEEL, n=8, lvl=lvl)
    if eyes:
        for (a, b) in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            a, b = Vector(a), Vector(b)
            u = (a - b).normalized()
            c = a + u * 0.07
            sd = u.cross(Vector((0, 1, 0)))
            if sd.length < 0.1:
                sd = u.cross(Vector((1, 0, 0)))
            sd.normalize()
            M = basis(c, sd, u)
            with g.at(M):
                torus(g, (0, 0, 0), 'z', 0.055, 0.016, STEEL_C, STEEL, n=16, m=6, M=Sc(0.75, 1.25, 1), lvl=lvl)
            cylp(g, a - u * 0.05, a + u * 0.01, r * 1.7, STEEL_C, STEEL, n=8, lvl=lvl)



# ================================================================ GM-575 yürüyüş takımı (ZSU-23-4; PT-76 soyundan)
def gm_track_spec():
    """GM-575 paleti: 382 mm, tek pimli, her baklada ortada kılavuz dişi; 93 bakla, 11,904 m (adım 128 mm; TPU t_9.2, en.wiki).
    Tekerler kılavuz dişinin iki yanında 36–146 mm arasında yürür."""
    return TrackSpec(pitch=0.128, width=0.382, ein=0.012, eout=0.013, grouser=0.020, horn=(0.072, 0.046, 0.078),
                     knuckle=0.018, window=True, gw=0.028, paths=(0.036, 0.146))


def _lerp_prof(D, r):
    """Azalan yarıçaplı (r, x) noktalarında r'deki x (doğrusal; uçlarda sabit)."""
    if r >= D[0][0]:
        return D[0][1]
    for (r0, x0), (r1, x1) in zip(D, D[1:]):
        if r1 <= r <= r0:
            return x0 + (x1 - x0) * (r0 - r) / (r0 - r1)
    return D[-1][1]


def roadwheel_gm(g, xc, side, c, R=0.335, gap=0.035, w=0.11, ribs=16, lvl_inner=2, lvl_bolts=2, rib_lvl=1):
    """GM-575 yürüyüş tekeri (PT-76 soyu): çift pres disk, her birinde lastik bandaj (TPU t_9.2: bandaj, jant, disk, göbek);
    aralarından kılavuz dişleri geçer. Dış disk: bandajın altında jant, düz dış halka, içe çukur çanakta 16 ışınsal pres
    kaburga (kullanıcının görselleri ve müze fotoğrafları), yükseltilmiş göbek flanşı, sekiz cıvata, kubbe göbek kapağı.
    İç disk sade (düzey 2: orta görünüşte üçgenler dış yüze kalsın)."""
    t0, t1 = gap, gap + w
    RT = R - 0.034
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            tyre = [(RT, a), (R - 0.012, a), (R - 0.003, a + sgn * 0.008), (R, a + sgn * 0.02), (R, b - sgn * 0.02),
                    (R - 0.003, b - sgn * 0.008), (R - 0.012, b), (RT, b)]
            lathe_s(g, (0, 0, 0), 'x', tyre, RUBBER_C, RUBBER, n=32, sectors=4, lvl=None if sgn > 0 else lvl_inner)
        D = [(RT - 0.026, t1 + 0.004), (0.20, t1 - 0.011), (0.142, t1 - 0.021)]
        prof = [(0.0, t0 + 0.004), (RT - 0.002, t0 + 0.004), (RT, t1 - 0.006), (RT - 0.003, t1 + 0.004)] + D + \
               [(0.131, t1 - 0.009), (0.119, t1 - 0.002), (0.105, t1 - 0.004), (0.097, t1 - 0.014), (0.060, t1 - 0.015)]
        lathe(g, (0, 0, 0), 'x', prof, n=32)
        lathe(g, (0, 0, 0), 'x', [(0.060, t1 - 0.015), (0.058, t1 + 0.004), (0.048, t1 + 0.012), (0.026, t1 + 0.016),
                                  (0.0, t1 + 0.017)], n=16)
        ST = ((0.146, 0.012, 0.009), (0.205, 0.010, 0.009), (0.262, 0.0075, 0.006))
        with g.lvl(rib_lvl):
            for k in range(ribs):
                ang = 2 * math.pi * k / ribs
                cs, sn = math.cos(ang), math.sin(ang)
                secs = []
                for (rr, hw, hh) in ST:
                    tt = _lerp_prof(D, rr) - 0.002
                    secs.append([(tt + ht, rr * sn + hx * cs, rr * cs - hx * sn)
                                 for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.6, hh), (-hw * 0.6, hh))])
                loft(g, secs)
        with g.lvl(lvl_bolts):
            nut_ring(g, (t1 - 0.015, 0, 0), (1, 0, 0), 0.079, 8, 0.016, a0=math.pi / 8)
            cyl(g, (t1 + 0.019, 0, 0), 0.007, 0.006, 'x', BRASS_C, BRASS, n=6)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.004), (RT - 0.002, -t0 - 0.004), (RT, -t1 + 0.006), (RT - 0.003, -t1 - 0.004),
                                  (0.20, -t1 + 0.008), (0.14, -t1 + 0.018), (0.10, -t1 + 0.012), (0.0, -t1 + 0.012)], n=28,
              lvl=lvl_inner)
        cyl(g, (0, 0, 0), 0.072, 2 * t0 + 0.012, 'x', n=16, lvl=max(1, lvl_inner))


def idler_gm(g, xc, side, c, R=0.258, gap=0.035, w=0.11, ribs=8, phase=0.0, lvl_inner=2):
    """GM-575 avarası (önde): iki jant (kılavuz dişleri aradan geçer), dış diskte sekiz ışınsal kaburga, cıvatalı göbek ve
    kapak (TPU t_9.2: jant, göbek, disk). İç yarı düzey 2."""
    t0, t1 = gap, gap + w
    with g.at(_side_frame(xc, side, c)):
        for sgn in (1, -1):
            a, b = sgn * t0, sgn * t1
            rim = [(R - 0.032, a), (R - 0.004, a), (R, a + sgn * 0.008), (R, b - sgn * 0.008), (R - 0.004, b), (R - 0.032, b)]
            lathe_s(g, (0, 0, 0), 'x', rim, n=32, sectors=4, closed=True, lvl=None if sgn > 0 else lvl_inner)
        D = [(R - 0.032, t1 - 0.004), (0.16, t1 - 0.026), (0.105, t1 - 0.034)]
        lathe(g, (0, 0, 0), 'x', D + [(0.092, t1 - 0.018), (0.072, t1 - 0.018)], n=28)
        lathe(g, (0, 0, 0), 'x', [(0.072, t1 - 0.018), (0.07, t1 + 0.008), (0.052, t1 + 0.018), (0.0, t1 + 0.020)], n=16)
        with g.lvl(1):
            for k in range(ribs):
                ang = phase + 2 * math.pi * k / ribs
                cs, sn = math.cos(ang), math.sin(ang)
                secs = []
                for (rr, hw, hh) in ((0.112, 0.016, 0.012), (0.17, 0.013, 0.011), (R - 0.04, 0.010, 0.008)):
                    tt = _lerp_prof(D, rr) - 0.002
                    secs.append([(tt + ht, rr * sn + hx * cs, rr * cs - hx * sn)
                                 for (hx, ht) in ((-hw, 0.0), (hw, 0.0), (hw * 0.6, hh), (-hw * 0.6, hh))])
                loft(g, secs)
        with g.lvl(2):
            nut_ring(g, (t1 - 0.017, 0, 0), (1, 0, 0), 0.082, 6, 0.017)
        lathe(g, (0, 0, 0), 'x', [(0.0, -t0 - 0.004), (R - 0.032, -t0 - 0.004), (R - 0.032, -t1 + 0.004), (0.15, -t1 + 0.024),
                                  (0.0, -t1 + 0.03)], n=24, lvl=lvl_inner)
        cyl(g, (0, 0, 0), 0.075, 2 * t0 + 0.012, 'x', n=16, lvl=max(1, lvl_inner))


def idler_crank_gm(g, xc, side, c, piv, hull_x, xi, tens_to=None):
    """Avara krankı: avara göbeğinden (iç yan) gövdedeki krank milinin yatağına kol; tens_to verilirse gergi gövdesi (burunda
    gövde altına kaynaklı vida mekanizması, ucunda somun ve gres nipeli)."""
    z, y = c
    pz, py = piv
    xa, xb = (min(hull_x, xi), max(hull_x, xi))
    with g.lvl(1):
        P = []
        for (zz, yy, hh) in ((z, y, 0.09), (pz, py, 0.11)):
            for (dx, dh) in ((xa, -1), (xb, -1), (xb, 1), (xa, 1)):
                P.append((dx, yy + dh * hh * 0.5, zz))
        hexa(g, P)
        cylp(g, (hull_x, py, pz), (xi + side * 0.004, py, pz), 0.07, n=14)
        cylp(g, (hull_x, y, z), (xi + side * 0.004, y, z), 0.058, n=14)
        if tens_to is not None:
            tz, ty = tens_to
            xm = (xa + xb) / 2
            cylp(g, (xm, py - 0.03, pz + 0.03), (xm, ty, tz), 0.035, n=10)
            box(g, (xm, ty, tz), (abs(xb - xa), 0.10, 0.12), bev=0.01)
            with g.lvl(2):
                nut(g, (xm, ty, tz + 0.065), (0, 0, 1), 0.03)
                grease(g, (xm, ty + 0.055, tz), (0, 1, 0))


def sprocket_gm(g, xc, side, c, Rp, teeth=13, phase=0.0, xo=0.078, th=0.032, hub_x=1.10, holes=4):
    """GM-575 zincir dişlisi (arkada): kılavuz dişinin iki yanında iki dişli çember (pimler dişlerin dibine oturur), dışta
    cıvatalı çember bağlantısı, delikli çanak disk ve büyük altıgen göbek somunu; içte son dişli kutusu (TPU t_9.2: son dişli,
    dişli çember, disk, göbek). Diş sayısı ve biçimi kullanıcının yan görünüşünden (13 diş)."""
    z, y = c
    Rt = Rp + 0.034
    dA = 2 * math.pi / teeth
    k_ = 0.308 / Rp            # T-54 dişlisindeki açılar bu yarıçapa göre aynı boyu versin
    pts = []
    for k in range(teeth):
        th_ = phase + k * dA
        for (rr, da) in ((Rp - 0.024, 0.0), (Rp - 0.011, 0.075 * k_), (Rp + 0.004, 0.112 * k_), (Rt - 0.010, dA / 2 - 0.048 * k_),
                         (Rt, dA / 2 - 0.019 * k_), (Rt, dA / 2 + 0.019 * k_), (Rt - 0.010, dA / 2 + 0.048 * k_),
                         (Rp + 0.004, dA - 0.112 * k_), (Rp - 0.011, dA - 0.075 * k_)):
            pts.append((z + rr * math.cos(th_ + da), y + rr * math.sin(th_ + da)))
    per = len(pts) // teeth
    RI_ = Rp - 0.085
    halves = []
    for (k0, k1) in ((0, teeth // 2), (teeth // 2, teeth)):
        outer = pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]]
        a_s, a_e = phase + k0 * dA, phase + k1 * dA
        inner = [(z + RI_ * math.cos(a_s + (a_e - a_s) * j / 14), y + RI_ * math.sin(a_s + (a_e - a_s) * j / 14)) for j in range(15)]
        halves.append(outer + inner[::-1])
    for sgn in (1, -1):
        x0 = xc + side * sgn * xo - th / 2
        for hp in halves:
            plate(Split(g, 50), hp, [], x0, x0 + th, 'zy', bev=0.004, lvl=None if sgn > 0 else 1)
    xf = xo + th / 2
    with g.at(_side_frame(xc, side, c)):
        lathe(g, (0, 0, 0), 'x', [(0.0, -xo + th / 2), (RI_ + 0.004, -xo + th / 2), (RI_ + 0.004, xo - th / 2), (0.0, xo - th / 2)],
              n=28, lvl=1)
        D = [(RI_ + 0.004, xf), (RI_ - 0.006, xf + 0.010), (0.12, xf + 0.030), (0.085, xf + 0.052)]
        lathe(g, (0, 0, 0), 'x', D + [(0.07, xf + 0.058), (0.0, xf + 0.058)], n=28)
        with g.lvl(1):
            for k in range(holes):
                ang = 2 * math.pi * (k + 0.5) / holes + 0.4
                rr = 0.145
                tt = _lerp_prof(D, rr) + 0.0012
                cyl(g, (tt, rr * math.sin(ang), rr * math.cos(ang)), 0.032, 0.004, 'x', WIN_C, BLACK, n=12,
                    M=Matrix.Rotation(-0.62, 4, Vector((0, math.cos(ang), -math.sin(ang)))))
            nut(g, (xf + 0.058, 0, 0), (1, 0, 0), 0.075, h=0.035, lvl=1)
        with g.lvl(2):
            nut_ring(g, (xf + 0.004, 0, 0), (1, 0, 0), RI_ - 0.004 + 0.022, 14, 0.016)
            nut_ring(g, (xf + 0.056, 0, 0), (1, 0, 0), 0.062, 6, 0.014, a0=math.pi / 6)
        L_ = abs(xc - side * (xo + th / 2) - hub_x)
        cyl(g, (-xo - th / 2 - L_ / 2, 0, 0), 0.19, L_, 'x', n=28, bev=0.01)
        with g.lvl(2):
            nut_ring(g, (-xo - th / 2 - 0.004, 0, 0), (1, 0, 0), 0.17, 10, 0.017)


def arm_gm(g, xc, side, c, hull_x, xi, piv=(0.26, 0.05)):
    """Burulma çubuğu kolu (TPU t_9.2 "balansir"): gövde yanındaki yataktan (tekerin önünde) tekerin göbeğine."""
    z, y = c
    pz, py = z + piv[0], y + piv[1]
    xa, xb = min(hull_x, xi), max(hull_x, xi)
    with g.lvl(1):
        P = []
        for (zz, yy, hh) in ((pz, py, 0.075), (z, y, 0.06)):
            for (dx, dh) in ((xa, -1), (xb, -1), (xb, 1), (xa, 1)):
                P.append((dx, yy + dh * hh * 0.5, zz))
        hexa(g, P)
        cylp(g, (hull_x, py, pz), (xi + side * 0.004, py, pz), 0.068, n=14)
        cylp(g, (hull_x, y, z), (xi + side * 0.004, y, z), 0.056, n=14)
    return pz, py


def shock_gm(g, side, c, piv, hull_x):
    """Kollu-kamlı, iki yönlü hidrolik amortisör (TPU t_9.2): gövde yanında kolun yatağının üstünde gövde, kolundan tekerin
    koluna bağlantı çubuğu."""
    z, y = c
    pz, py = piv
    with g.lvl(1):
        box(g, (hull_x + side * 0.028, py + 0.20, pz - 0.02), (0.056, 0.11, 0.24), bev=0.008)
        cyl(g, (hull_x + side * 0.028, py + 0.20, pz - 0.11), 0.055, 0.056, 'x', n=14)
        cylp(g, (hull_x + side * 0.05, py + 0.17, pz - 0.13), (hull_x + side * 0.05, (py + y) / 2 + 0.03, (pz + z) / 2), 0.013,
             STEEL_C, STEEL, n=8)
    with g.lvl(2):
        nut_ring(g, (hull_x + side * 0.057, py + 0.20, pz - 0.11), (side, 0, 0), 0.036, 4, 0.012)


def bumpstop_gm(g, side, z, y, hull_x):
    """Yaylı tampon (TPU t_9.2: tekerin yukarı gidişini sınırlar): gövde yanında kolun üstünde gövde, altında yay yuvası."""
    with g.lvl(1):
        box(g, (hull_x + side * 0.028, y, z), (0.056, 0.07, 0.11), bev=0.008)
        cyl(g, (hull_x + side * 0.03, y - 0.055, z), 0.024, 0.05, 'y', STEEL_C, STEEL, n=10)


# ================================================================ 23 mm toplar (2A7: ZSU-23-4; 2A14: ZU-23-2)
def barrel_23(g, p, d, up, L, r0=0.036, r1=0.029, fh=(0.30, 0.033, 0.052), sleeve=None, bore_lvl=1, col=None, cls=BLACK,
              jacket=None):
    """23 mm namlu: p kamanın (ya da gömleğin) ağzı, d namlu yönü, up üstü, L ağıza dek boy (alev gizleyici dahil). Kökte
    kalın (r0), ağza doğru incelir (r1); ucunda konik alev gizleyici (boy, kök ve ağız yarıçapı; ağızda kalın dudak, içi
    koyu); sleeve (z, boy, yarıçap): namlu üstünde bilezik. jacket (boy, yarıçap): kökte sıvı soğutma gömleği (2A7: namlunun
    arka yarısını saran kalın boru), ucunda basamakla namluya iner. Namlular siyah boyalı (2A7 ve 2A14 fotoğraflarında koyu,
    mat)."""
    flen, fr0, fr1 = fh
    zf = L - flen
    with g.at(basis(p, d, up)):
        if jacket is not None:
            zj, rj = jacket
            prof = [(0.0, 0.0), (rj, 0.0), (rj, zj - 0.014), (rj - 0.007, zj), (r0, zj), (r0, zj + 0.03), (r1 + 0.002, zf - 0.04),
                    (r1 + 0.003, zf - 0.012), (fr0, zf - 0.010)]
        else:
            prof = [(0.0, 0.0), (r0, 0.0), (r0, 0.06), (r0 - 0.002, 0.08), (r1 + 0.002, zf - 0.04), (r1 + 0.003, zf - 0.012),
                    (fr0, zf - 0.010)]
        lathe(g, (0, 0, 0), 'z', prof, col, cls, n=14)
        lathe(g, (0, 0, 0), 'z', [(fr0, zf - 0.010), (fr0 + 0.002, zf + 0.012), (fr0 - 0.001, zf + 0.020),
                                  (fr1 - 0.004, L - 0.016), (fr1, L - 0.012), (fr1, L), (fr1 - 0.008, L), (fr1 - 0.012, L - 0.03)],
              col, cls, n=16)
        cyl(g, (0, 0, L - 0.03), fr1 - 0.012, 0.004, 'z', WIN_C, BLACK, n=12, lvl=bore_lvl)
        if sleeve is not None:
            zs, ls, rs = sleeve
            lathe(g, (0, 0, 0), 'z', [(r1 + 0.001, zs - ls / 2), (rs, zs - ls / 2 + 0.006), (rs, zs + ls / 2 - 0.006),
                                      (r1 + 0.001, zs + ls / 2)], col, cls, n=14)
