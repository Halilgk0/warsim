# Japon Kara Kuvvetleri 99 Shiki 8 cm uçaksavar topu (九九式八糎高射砲, 88 mm), beton yuvada: ayrıntılı model (2026-12-24).
# Krupp'un 8,8 cm SK C/30 deniz topunun kopyası (Flak 36 değil). Kaynaklar S/hava/ref/aa88j (01 resmî yan çizim, 02 1941 yan
# fotoğrafları, 03 Muroran 1945 arkadan ve önden, 04 çukurdaki top, 05 Fjell'deki Alman aslı, 08 1943 mevzi talimatnamesi),
# veriler S/hava/veri/aa88j.md, plan ve tahminler S/hava/cikti/aa88j/plan.md.
#   - Son dönem topu: kalkansız, "asma kafes" basamaklar topla birlikte döner; yuvarlak beton yuva, 12 ankraj cıvatası.
#   - Taban: 1,545 m taban levhası, kaburgalı koni ayak, kelepçe flanşı, koninin üstünde yön taksimatı (yüz binde olarak 4'er 4'er).
#   - Dönen kısım: halka örtüsü, eğimli yan levhalar, çentikli ön levha, dişli sütunu ve çapraz boru, iki nişancı yeri (sol
#     yükseliş, sağ yön), veri alıcıları, solda büyük tambur alıcı, sol arkada bağlantı kutusu, veri motoru ve tapa ayar aygıtı.
#   - Beşik: kovan, namlunun üstünde yan yana iki geri tepme silindiri (sağdaki daha yüksekte, arkasında cıvatalı kutu), kızak
#     lamaları, kapama yayı borusu, yükseliş yayı, sol muylu ucunda kol ve teleskop çubuk (la0/lb0).
#   - Namlu: 45 çap, ağızda iki bilezik; dik sürgülü kama, arkada U biçimli doldurma oyuğu.
# Boya: bu topa özgü belge yok; Kara Kuvvetleri topçu haki-kahvesi 0x83724E (aa75j, aa120j ile aynı).
import random
import numpy as np
from mathutils.bvhtree import BVHTree
from toplar_kit import *

BOYA = 0x83724E
PRIMER = 0x6A3B2B      # kırmızı-kahve astar (tahmin; aa120j ile aynı)
WEAR = 0.95
DUST = 0x978B74        # kuru toprak tozu (tahmin)
MUD = 0x5A4A3A
PITCH = (0.0, 1.95, -0.51)
TIP = (0.0, 0.0, 2.84)
ELEV = (-11.0, 80.0)
RECOIL = (0.30, 0.175)  # Alman aslı 17,5–30 cm (NavWeaps); yatayda uzun, dikte kısa
BEVEL = 0.009
SOOT = 0.8
LOD_TRIS = (19900, 3450)
D = 0x2E3133           # koyu çelik (mekanizma)
PROJ = 0x3B3E3A        # mermi gövdesi (boyası belgesiz: koyu; aa75j ve aa120j ile aynı)
FUZE = 0xA89A72        # zaman tapası
CONC = 0x9A958A
MORTAR = 0xABA595      # taban levhasının altındaki harç
TIMBER = 0x7A6B52      # hava görmüş basamak kalası
TY, TZ = PITCH[1], PITCH[2]
UP, DOWN = (0, 1, 0), (0, -1, 0)
rnd = random.Random(8899)

P0 = 0.12              # beton yuvanın üstü
PXI, PXO = 0.255, 0.275   # yan levhaların iç ve dış yüzü (|x|)
COV0, COV1 = 1.05, 1.242  # halka örtüsünün altı ve üstü
DECK0, DECK1 = 0.300, 0.340   # basamakların altı ve üstü (kirişler ankraj somunlarının üstünden döner)
DX0, DX1 = 0.56, 1.36  # basamakların iç ve dış kenarı
DZ0, DZ1 = -0.62, 0.80
SX = 0.62              # nişancı yerinin çubuğu ve ayak kolu
SEAT_X = 0.738         # oturağın ekseni (ref 03 önden: çubuğun dışında, payandaların önünde değil yanında)
WHEEL_X = 0.655        # büyük el çarkları
TUBE_Y, TUBE_Z = 1.11, 0.87   # çapraz boru
PIN = (1.4765, -0.375)        # yükseliş pinyonu (y, z)
ARC_R = 0.42
LINK_A = (0.40, 1.335, -0.035)
LINK_B = (0.40, TY - 0.096, TZ - 0.28)
FZ = (0.65, 0.47, -1.00)      # tapa ayar aygıtının ortası

WEAR_SRC = []          # el ve ayak değen yerler (dünya): (nokta, yarıçap)
RUST_SRC = []          # pas akıntısı: (nokta, en, boy)
CASE_MOUTHS = []       # boş kovanların ağızları (dünya)
# sandıklar: x, y, z, açı, yükseklik (0,18'den alçak: kapaksız, iki fişekli)
BOXES = ((-1.55, 0.0, -2.72, 28.0, 0.204), (-1.41, 0.0, -3.04, 26.0, 0.204), (-1.50, 0.204, -2.86, 33.0, 0.210), (-0.42, 0.0, -2.92, 6.0, 0.175))
NECK = 0.318           # boyun yarıçapı
SC0, SC1 = 0.612, 0.722   # yön taksimatının kuşağı: koninin üstü, kelepçe flanşının hemen altı (ref 03 arkadan: "16 20 24")
cone_r = lambda y: 0.377 - 0.045 * (y - 0.238) / 0.5  # noqa: E731

_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def nut(g, c, normal, s, col=None, cls=PAINT, lvl=2):
    """Hafif altıgen somun (pahsız, pulsuz; 20 üçgen; aa113)."""
    h = s * 0.55
    cyl(g, (0, 0, 0), s / math.sqrt(3), h, 'z', col, cls, n=6, M=Tr(*c) @ frame(normal) @ Tr(0, 0, h / 2), lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nrm = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, M @ Vector((R * math.cos(a), R * math.sin(a), 0)), nrm, s, col, cls, lvl)


def rv(g, c, normal, r=0.0085, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin ya da vida (hafif; aa113)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.62)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


class Detach:
    """Kitin parçasında verilen yönlere bakan düz yüzleri ayrı ada yapar: ince kapalı levhada seyreltme iki yüzü birleştirip
    birini atamaz (aa94)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bm.faces.index_update()
        sel = {f.index for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)}
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and ((e.link_faces[0].index in sel) != (e.link_faces[1].index in sel))]
        if cut:
            bmesh.ops.split_edges(bm, edges=cut)
        self._g.put(bm, *a, **k)


class Drop:
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (gizli yüz pişirmede kara kalıyor; aa76)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True, col=0xA8AAA6):
    """Künye levhası düzey 1'de (arka yüzü yok), perçinleri düzey 2'de (aa113)."""
    old = g._lvl
    g._lvl = min(old, 1)
    try:
        tag(Drop(g, (0, 0, -1)), c, normal, up, w, h, col=col, cls=BRIGHT, rivets=False, lvl=1)
    finally:
        g._lvl = old
    if rivets:
        with g.at(basis(c, normal, up)):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    rv(g, (sx * (w / 2 - 0.007), sy * (h / 2 - 0.007), 0.003), (0, 0, 1), 0.003, col, BRIGHT, lvl=2)


def arc(cx, cy, r, a0, a1, n):
    """Yay noktaları (derece; a0'dan a1'e, uçlar dahil)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def at_phi(R, ph):
    """Muylu çevresinde açı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → beşikte (dz, dy)."""
    p = math.radians(ph)
    return (-R * math.cos(p), R * math.sin(p))


def ry(x):
    """Yatay yön (x, z) için: açı t (0 ön, 90 sol) → birim vektör."""
    t = math.radians(x)
    return Vector((math.sin(t), 0.0, math.cos(t)))


def strip(g, A, B, toward, col=None, cls=PAINT, lvl=None, closed=True, pat=None):
    """Eş sayılı iki nokta dizisi arasında dörtgen şerit; toward(merkez) normalin bakacağı yönü verir."""
    bm = bmesh.new()
    a, b = [bm.verts.new(p) for p in A], [bm.verts.new(p) for p in B]
    n = len(a)
    for k in range(n if closed else n - 1):
        k2 = (k + 1) % n
        f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
        f.normal_update()
        if f.normal.dot(Vector(toward(f.calc_center_median()))) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def loft(g, secs, toward, col=None, cls=PAINT, lvl=None, closed=False):
    """Kesit dizisi (her kesit eş sayılı nokta; açık ya da halka) ortak köşeli tek kabuk: kesitler arası normal yumuşar, seyreltmede
    kesitler arasında yarık açılmaz."""
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in sc] for sc in secs]
    for a, b in zip(rows, rows[1:]):
        n = len(a)
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            f.normal_update()
            if f.normal.dot(Vector(toward(f.calc_center_median()))) < 0:
                f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def cap(g, loops, want, col=None, cls=PAINT, lvl=None, pat=None):
    """Düzlemde delikli tek yüz (3B çokgenler: ilki dış, ötekiler delik); normali want yönünde."""
    want = Vector(want)
    tris = tessellate_polygon([[Vector(p) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in allp]
    for t in tris:
        try:
            f = bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def annulus(g, y, r0, r1, n, col=None, cls=PAINT, lvl=None):
    """Yatay düz halka (yüzü yukarı)."""
    A = [(r0 * math.sin(2 * math.pi * k / n), y, r0 * math.cos(2 * math.pi * k / n)) for k in range(n)]
    B = [(r1 * math.sin(2 * math.pi * k / n), y, r1 * math.cos(2 * math.pi * k / n)) for k in range(n)]
    strip(g, A, B, lambda c: UP, col, cls, lvl)


def edge_strip(g, pts, x0, x1, t, col=None, lvl=None, bev=0.003):
    """Yan levhanın kenarına kaynaklı lama: (z, y) kırık çizgisi boyunca, çizginin solunda t kalınlığında, x0..x1 eninde."""
    P = [Vector((p[0], p[1])) for p in pts]
    n = len(P)
    off = []
    for i in range(n):
        ds = []
        if i > 0:
            ds.append((P[i] - P[i - 1]).normalized())
        if i < n - 1:
            ds.append((P[i + 1] - P[i]).normalized())
        ns = [Vector((-d.y, d.x)) for d in ds]
        m = sum(ns, Vector((0, 0)))
        m.normalize()
        off.append(P[i] + m * (t / max(0.35, m.dot(ns[0]))))
    bm = bmesh.new()
    rings = [[bm.verts.new((x0, a.y, a.x)), bm.verts.new((x1, a.y, a.x)), bm.verts.new((x1, b.y, b.x)), bm.verts.new((x0, b.y, b.x))]
             for a, b in zip(P, off)]
    for A, B in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((A[i], A[j], B[j], B[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bev:
        bevel_bm(bm, bev, 1, 50)
    g.put(bm, col, PAINT, lvl=lvl)


def tube_segs(g, pts, r, col=None, cls=STEEL, n=8, lvl=None, caps=True):
    """Kıvrık boru düz parçalar hâlinde (aa57): iç uçlara kapak konmaz, parçalar dirsekte iç içe geçer."""
    P = [Vector(p) for p in pts]
    m = len(P) - 1
    u, tp = None, None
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
        turn = lambda j: 0 < j < m and (P[j] - P[j - 1]).angle(P[j + 1] - P[j]) > 0.55  # noqa: E731, B023
        if caps and (i == 0 or turn(i)):
            bm.faces.new(A)
        if caps and (i == m - 1 or turn(i + 1)):
            bm.faces.new(B[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, col, cls, None, lvl=lvl)


_TRI = []
_GEO = []               # build() sonundaki geometri (paint() gizli dokuyu bununla bulur)
_BAND = []              # taksimat kuşağının ilk köşesi (g.V sırası)
_WHOLE = []             # köşeleri ayrılmayacak parçaların köşe aralıkları (sharp_cut)
_CUT = []               # UV ve pişirmeden sonra ayrılacak kenarlar (split_meshes)
SPLIT_A = 0.0025        # bu alandan (m2) büyük düz yüzler seyreltmede kendi normalini korur


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    _TRI.append((fn.__name__ + ''.join(str(v) for v in a), g.tris() - t0))


def cull_hidden(g, tol=0.0012, ground=0.0015):
    """Gizli yüzleri atar (aa37m.py, aa94.py'den kopya): (a) aynı parçada ters normalli ve aynı düzlemdeki daha büyük
    yüz(ler)in içinde kalan yüz; (b) temelde yere bakan, yerdeki yüz. Döndürür: atılan yüz sayısı."""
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


def cull_enclosed(g, step=0.03, ndir=900):
    """Tamamen gömülü yüzleri atar: yüzün hiçbir noktasından (3 cm'de bir örnek, 900 yön) kendi parçasının dışına bakış yoksa
    hiçbir duruşta görünmez (parça bütün olarak hareket eder). Engel sayılan yalnız düzey 0 yüzler: uzak görünüşte ince parça
    atılınca arkasında delik açılmasın. Döndürür: atılan üçgen sayısı."""
    rng = np.random.default_rng(11)
    dv = rng.normal(size=(ndir, 3))
    dirs = [Vector(d) for d in dv / np.linalg.norm(dv, axis=1)[:, None]]
    V = [Vector(v) for v in g.V]
    dead = [False] * len(g.F)
    n_tri = 0
    for p in sorted(set(g.fpart)):
        idx = [i for i in range(len(g.F)) if g.fpart[i] == p]
        tree = BVHTree.FromPolygons(V, [g.F[i] for i in idx if g.flvl[i] == 0])
        for i in idx:
            P = [V[j] for j in g.F[i]]
            nr = Vector((0, 0, 0))
            for k in range(1, len(P) - 1):
                nr += (P[k] - P[0]).cross(P[k + 1] - P[0])
            if nr.length < 1e-10:
                continue
            nr.normalize()
            c = sum(P, Vector((0, 0, 0))) / len(P)
            pts = [c]
            for k in range(len(P)):
                a, b = P[k], P[(k + 1) % len(P)]
                m = max(1, min(8, int(max((a - c).length, (b - c).length, (b - a).length) / step)))
                for u in range(1, m + 1):
                    fu = 0.96 * u / m
                    w = max(1, int((b - a).length * u / m / step))
                    pts += [c + ((a + (b - a) * (t / w)) - c) * fu for t in range(w)]
            hem = [d for d in dirs if d.dot(nr) > 0.02]
            if not any(tree.ray_cast(q + nr * 0.0004, d, 20.0)[0] is None for q in pts for d in hem):
                dead[i] = True
                n_tri += len(g.F[i]) - 2
    for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc', 'ftag'):
        if hasattr(g, nm):
            setattr(g, nm, [x for x, k in zip(getattr(g, nm), dead) if not k])
    return n_tri


def sharp_cut(g, amin, flat=38.0):
    """Büyük düz yüzlerin (bitişik eş düzlem yüzler toplamı amin'den büyük) ayrılacak sert kenarları: orta ve uzak görünüşün
    seyreltmesi pahı eritince düz yüzün normali komşusuyla karışıp kutular yastık gibi, kalaslar oluklu gölgeleniyordu. Yalnız iki
    yanı da düz olan kenar ayrılır (kutu, levha): silindir ve halkalarda ayrı seyrelen kapak ile gövde arasında yarık açılıyordu.
    Ayırma split_meshes'te, UV ve pişirmeden sonra. Döndürür: g.V sıralarıyla kenar kümesi."""
    V, F = [Vector(v) for v in g.V], g.F
    nr, ar = [], []
    for f in F:
        n = Vector((0, 0, 0))
        for k in range(1, len(f) - 1):
            n += (V[f[k]] - V[f[0]]).cross(V[f[k + 1]] - V[f[0]])
        L = n.length
        nr.append(n / L if L > 1e-12 else Vector((0, 0, 0)))
        ar.append(L / 2)
    E = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]):
            E.setdefault((a, b) if a < b else (b, a), []).append(i)

    def find(p, i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    par = list(range(len(F)))
    cf = math.cos(math.radians(flat))
    curved = [False] * len(F)
    for fs in E.values():
        if len(fs) == 2:
            d = nr[fs[0]].dot(nr[fs[1]])
            if d > 0.99985:
                par[find(par, fs[0])] = find(par, fs[1])
            elif d > 0.8616:      # 30,5 dereceden az: silindir dilimi (kutu pahının köşe üçgeni 35 derece, sayılmaz)
                curved[fs[0]] = curved[fs[1]] = True
    reg = {}
    for i in range(len(F)):
        r = find(par, i)
        reg[r] = reg.get(r, 0.0) + ar[i]
    big = [reg[find(par, i)] >= amin for i in range(len(F))]
    keep = lambda v: any(a <= v < b for a, b in _WHOLE)  # noqa: E731
    cut = {e for e, fs in E.items() if len(fs) == 2 and (big[fs[0]] or big[fs[1]]) and not (curved[fs[0]] or curved[fs[1]])
           and nr[fs[0]].dot(nr[fs[1]]) < cf and not keep(e[0])}
    return cut


def split_meshes():
    """sharp_cut'ın kenarlarını Blender ağlarında ayırır. Çalıştırıcı paint'i UV ve pişirmeden sonra, seyreltmeden hemen önce çağırır:
    köşeler kurulumda ayrılınca 4-9 mm'lik pah şeritleri bir pikselden dar ayrı doku adaları oluyor, komşu adanın rengini alıyordu
    (sandık köşesinde pirinç çizgi). Yakın görünüş değişmez (kenar zaten sert)."""
    import bpy
    if not _CUT:
        return 0
    V, F, fpart, parts = _GEO[0]
    done = 0
    for pi, pn in enumerate(parts):
        o = bpy.data.objects.get(pn)
        if o is None:
            continue
        used = sorted({v for f, q in zip(F, fpart) if q == pi for v in f})
        assert len(used) == len(o.data.vertices), (pn, len(used), len(o.data.vertices))
        loc = {v: i for i, v in enumerate(used)}
        want = {(min(loc[a], loc[b]), max(loc[a], loc[b])) for a, b in _CUT[0] if a in loc and b in loc}
        bm = bmesh.new()
        bm.from_mesh(o.data)
        ed = [e for e in bm.edges if (min(e.verts[0].index, e.verts[1].index), max(e.verts[0].index, e.verts[1].index)) in want]
        bmesh.ops.split_edges(bm, edges=ed)
        done += len(bm.verts) - len(used)
        bm.to_mesh(o.data)
        bm.free()
    _CUT.clear()
    return done


def build(g):
    base(g)
    yaw(g)
    pitch(g)
    recoil(g)
    print('DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(_TRI, key=lambda x: -x[1])))
    print('gizli yuz:', cull_hidden(g), 'gomulu ucgen:', cull_enclosed(g))
    _CUT[:] = [sharp_cut(g, SPLIT_A)]
    print('ayrilacak kenar:', len(_CUT[0]))
    # taksimat kuşağının 2 cm arkasında astar halka: kuşak ayrı parça olduğundan seyreltmede kenarında açılan yarıktan içerisi görünmesin
    with g.part('base'):
        rg = lambda y: [((cone_r(y) - 0.020) * math.sin(2 * math.pi * k / 20), y, (cone_r(y) - 0.020) * math.cos(2 * math.pi * k / 20)) for k in range(20)]  # noqa: E731
        loft(g, [rg(SC0 - 0.035), rg(0.736)], lambda c: (c.x, 0.01, c.z), closed=True)
        # kuşağın 96 köşesinin her birine içte (görünmez) ışınsal düzlemde 1 cm'lik üçgen, yalnız o köşeyi paylaşır: orta görünüşün
        # seyreltmesinde köşeler çevre boyunca kayamaz, rakamlar kesilmez
        b0 = _BAND[0]
        for k in range(96):
            x, y, z = g.V[b0 + k]
            q = 1.0 - 0.010 / math.hypot(x, z)
            i = len(g.V)
            g.V.extend([(x * q, y, z * q), (x * q, y + (0.008 if k < 48 else -0.008), z * q)])
            for nm, v in (('F', (b0 + k, i, i + 1)), ('fcol', BOYA), ('fcls', PAINT), ('flvl', 1), ('fpart', g.parts.index('base')), ('fpat', 0), ('fwc', None)):
                getattr(g, nm).append(v)
    _GEO[:] = [(g.V, g.F, g.fpart, list(g.parts))]


# ================================================================ taban
def base(g):
    with g.part('base'):
        counted(g, platform)
        counted(g, pedestal)
        counted(g, ready_rack)
        counted(g, boxes)
        counted(g, spent_cases)
        counted(g, gun_cover)


def platform(g):
    """Yuvarlak beton yuva (talimatname: 3,6–4,5 m), taban levhasının altında harç yatağı; üstünde taban levhası (çizim:
    1,545 m) ve 12 ankraj cıvatası (alttan betona gömülü saplama, büyük somun, pul)."""
    n = 72
    lathe(g, (0, 0, 0), 'y', [(2.0, 0.0), (2.0, P0 - 0.025), (1.975, P0), (0.70, P0)], CONC, CONCRETE, n=n)
    # harç yatağı: levhanın kenarından hafif eğimle betona iner
    lathe(g, (0, 0, 0), 'y', [(0.86, P0), (0.80, P0 + 0.010), (0.765, P0 + 0.012)], MORTAR, CONCRETE, n=48)
    lathe(g, (0, 0, 0), 'y', [(0.7725, P0 + 0.010), (0.7725, P0 + 0.058), (0.40, P0 + 0.058)], n=48)
    for k in range(12):
        t = ry(30.0 * k)
        p = t * 0.66
        c = (p.x, P0 + 0.058, p.z)
        with g.lvl(1):
            cyl(g, (c[0], c[1] + 0.005, c[2]), 0.044, 0.010, 'y', STEEL_C, STEEL, n=16)
            _kit_hexnut(g, (c[0], c[1] + 0.010, c[2]), UP, 0.055, h=0.040, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
            cyl(g, (c[0], c[1] + 0.058, c[2]), 0.0165, 0.026, 'y', D, STEEL, n=12, pat=P_THREAD)
        if k % 2 == 0:
            RUST_SRC.append((c, 0.05, 0.05))
    g.oil.append(((0.35, P0, -0.95), 0.28))
    g.oil.append(((-0.55, P0, -1.05), 0.16))
    g.oil.append(((0.70, P0, 0.95), 0.14))


def pedestal(g):
    """Kaburgalı koni ayak: cıvatalı flanş, 6 üçgen kaburga, kelepçe flanşı, silindir boyun, örtünün altında küçük kaburgalar;
    önde bakım kapağı, flanşta kaynak dikişi."""
    y0 = P0 + 0.058
    lathe(g, (0, 0, 0), 'y', [(0.50, y0), (0.50, y0 + 0.044), (0.27, y0 + 0.044)], n=48)
    F = y0 + 0.044
    rg = lambda r, y: [(r * math.sin(2 * math.pi * k / 48), y, r * math.cos(2 * math.pi * k / 48)) for k in range(48)]  # noqa: E731
    n0 = len(g.F)
    out_ = lambda c: (c.x, 0.01, c.z)  # noqa: E731
    loft(g, [rg(0.404, F), rg(0.392, F + 0.003), rg(0.377, F + 0.016), rg(cone_r(SC0), SC0)], out_, closed=True)
    for j in range(96):
        g.fpat[n0 + j] = P_WELD         # koniyi flanşa bağlayan köşe kaynağı
    # taksimat kuşağı ayrı parça ve kadran sınıfında (dokuda sık yer; seyreltmede bütün kalır); paint() onu yeniden boya sayar
    _BAND[:] = [len(g.V)]
    loft(g, [rg(cone_r(SC0), SC0), rg(cone_r(SC1), SC1)], out_, cls=DIAL, closed=True)
    loft(g, [rg(cone_r(SC1), SC1), rg(cone_r(0.738), 0.738)], out_, closed=True)
    lathe(g, (0, 0, 0), 'y', [(0.326, 0.736), (0.352, 0.738), (0.352, 0.752), (0.346, 0.756), (0.346, 0.766), (0.352, 0.770), (0.352, 0.784),
                              (0.306, 0.787)], n=48)
    lathe(g, (0, 0, 0), 'y', [(0.324, 0.770), (0.318, 0.82), (NECK, 1.00), (0.312, COV0 + 0.02)], n=48)
    # boynun üstü kapalı: gövdeyle örtü arasındaki aralıktan bakınca ayağın içi boş görünmesin
    cap(g, [rg(0.312, COV0 + 0.02)], UP, 0x4E4634, PAINT)
    # kaburgalar: 60 derecede bir; koniye ve flanşa kaynaklı
    for k in range(6):
        a = 60.0 * k + 30.0
        with g.at(Ry(math.radians(a))):
            pr = [(0.362, F), (0.474, F), (0.474, F + 0.030), (cone_r(0.600) + 0.014, 0.600), (cone_r(0.600) - 0.008, 0.600)]
            plate(Detach(g, (1, 0, 0), (-1, 0, 0)), pr, [], -0.0085, 0.0085, 'zy')
            with g.lvl(2):
                for s in (-1, 1):
                    tube(g, [(s * 0.011, F + 0.014, 0.380), (s * 0.011, 0.590, cone_r(0.590))], 0.006, None, PAINT, n=5, pat=P_WELD, caps=False)
    with g.lvl(1):
        for k in range(12):
            t = ry(15.0 + 30.0 * k + 0.0)
            hexnut(g, (t.x * 0.438, F, t.z * 0.438), UP, 0.036, lvl=1)
    # kelepçe flanşının cıvataları (altta, üstte)
    for k in range(12):
        t = ry(30.0 * k)
        nut(g, (t.x * 0.3375, 0.7865, t.z * 0.3375), UP, 0.017)
    # örtünün altındaki küçük üçgen kaburgalar (çizim, ref 05)
    with g.lvl(1):
        for k in range(12):
            with g.at(Ry(math.radians(30.0 * k + 15.0))):
                plate(g, [(0.312, 0.985), (0.312, COV0 - 0.004), (0.366, COV0 - 0.004), (0.366, COV0 - 0.018)], [], -0.005, 0.005, 'zy')
    # önde bakım kapağı (ref 05'te kapak, burada kabartma çerçeve): kablo ucu buradan bağlanır
    with g.at(Ry(math.radians(0.0))):
        with g.lvl(1):
            with g.at(Tr(0, 0.50, 0.358) @ Rx(-math.radians(6.0))):
                box(g, (0, 0, -0.015), (0.17, 0.21, 0.046), bev=0.006)
            for sx in (-1, 1):
                for sy in (-1, 0, 1):
                    nut(g, (sx * 0.070, 0.50 + sy * 0.088, 0.3668 - sy * 0.0092), (0, 0.10, 1), 0.014)
    with g.lvl(1):
        boxr(Drop(g, (0, 0, -1)), -0.060, 0.060, 0.848, 0.912, NECK - 0.012, NECK + 0.0090, bev=0.003)
    tag1(g, (0.0, 0.880, NECK + 0.0090), (0, 0, 1), UP, 0.11, 0.055)


def round88(g, p, d, spent=False, n=12, lvl=None):
    """88×571R fişek (100 Shiki sivri mermi, zaman tapası; toplam ~0,93 m); spent: boş kovan (ağzı ve içi açık)."""
    if spent:
        M, _ = look(p, Vector(p) + Vector(d))
        with g.at(M):
            lathe(g, (0, 0, 0), 'z', [(0.0, 0.003), (0.020, 0.003), (0.021, 0.0), (0.0535, 0.0), (0.0535, 0.010), (0.0480, 0.014),
                                      (0.0475, 0.45), (0.0455, 0.571), (0.0435, 0.571)], BRASS_C, BRASS, n=n, lvl=lvl)
            rg = lambda r, z: [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]  # noqa: E731
            loft(g, [rg(0.0435, 0.571), rg(0.0440, 0.42), rg(0.0440, 0.03)], lambda c: (-c.x, -c.y, 0.0), BRASS_C, BRASS, lvl=lvl, closed=True)
            cap(g, [rg(0.0440, 0.03)], (0, 0, 1), BRASS_C, BRASS, lvl=lvl)
            CASE_MOUTHS.append(tuple(g.world((0, 0, 0.571))))
        return
    shell(g, p, d, 88, 0.571, 0.355, col_proj=PROJ, fuze=True, band=True, rim=False, n=n, case_col=BRASS_C, case_cls=BRASS, fuze_col=FUZE,
          ogive=0.62, lvl=lvl)
    M, _ = look(p, Vector(p) + Vector(d))
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0466, 0.0), (0.0537, 0.0), (0.0537, 0.010), (0.0466, 0.0125)], BRASS_C, BRASS, n=n, lvl=lvl)


def ready_rack(g):
    """Asma (dik) hazır fişek yeri, 1943 talimatnamesinin D kesitine göre: alt eşik kutusu, oyuklu üst tutucu kalas, arkada
    dikmeler; on fişek geriye yaslanmış durur, burunları yukarıda. Sol arkada, doldurucunun arkasında."""
    n, pitch_ = 10, 0.150
    L = n * pitch_ + 0.06
    with g.at(Tr(1.62, 0, -2.70) @ Ry(math.radians(-31.0))):
        W = lambda a, b, c, d, e, f, lv=0: boxr(g, a, b, c, d, e, f, WOOD_C, WOOD, bev=0.005, pat=P_PLANK, lvl=lv)  # noqa: E731
        # eşik: ön ve arka kalas, dipte döşeme
        W(-L / 2, L / 2, 0.0, 0.13, 0.135, 0.175)
        W(-L / 2, L / 2, 0.0, 0.10, -0.09, -0.05)
        boxr(Drop(g, DOWN), -L / 2 + 0.01, L / 2 - 0.01, 0.02, 0.05, -0.05, 0.135, WOOD_C, WOOD, pat=P_PLANK)
        for x in (-L / 2 - 0.03, L / 2 + 0.03, 0.0):
            # dikme ve öne inen payanda
            lean = 0.17
            hexa(g, [(x - 0.03, 0.0, -0.10), (x + 0.03, 0.0, -0.10), (x + 0.03, 0.0, -0.16), (x - 0.03, 0.0, -0.16),
                     (x - 0.03, 0.86, -0.10 - lean), (x + 0.03, 0.86, -0.10 - lean), (x + 0.03, 0.86, -0.16 - lean), (x - 0.03, 0.86, -0.16 - lean)],
                 WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
            if x:
                hexa(g, [(x - 0.02, 0.0, -0.48), (x + 0.02, 0.0, -0.48), (x + 0.02, 0.0, -0.54), (x - 0.02, 0.0, -0.54),
                         (x - 0.02, 0.62, -0.215), (x + 0.02, 0.62, -0.215), (x + 0.02, 0.62, -0.265), (x - 0.02, 0.62, -0.265)],
                     WOOD_C, WOOD, bev=0.004, pat=P_PLANK, lvl=1)
        # üst tutucu: her fişek için oyuklu kalas ve arka tahta
        ang = math.atan2(0.17, 0.86)
        with g.at(Tr(0, 0.0, -0.10) @ Rx(-ang)):
            yh = 0.64
            pts = [(-L / 2 - 0.06, 0.0), (L / 2 + 0.06, 0.0), (L / 2 + 0.06, 0.075)]
            for k in range(n - 1, -1, -1):
                xc = (k - (n - 1) / 2) * pitch_
                pts += [(xc + 0.050, 0.075)] + [(xc + 0.047 * math.cos(math.radians(a)), 0.075 + 0.047 * math.sin(math.radians(a)))
                                                for a in (-20, -55, -90, -125, -160)] + [(xc - 0.050, 0.075)]
            pts += [(-L / 2 - 0.06, 0.075)]
            plate(g, pts, [], yh, yh + 0.045, 'xz', WOOD_C, WOOD, bev=0.003, pat=P_PLANK)
            boxr(g, -L / 2 - 0.06, L / 2 + 0.06, yh - 0.20, yh - 0.05, -0.002, 0.018, WOOD_C, WOOD, bev=0.004, pat=P_PLANK, lvl=1)
            with g.lvl(2):
                for x in (-L / 2 - 0.03, L / 2 + 0.03, 0.0):
                    nut(g, (x, yh + 0.022, 0.0755), (0, 0, 1), 0.018, STEEL_C, STEEL)
                    nut(g, (x, yh - 0.125, 0.0185), (0, 0, 1), 0.018, STEEL_C, STEEL)
            # fişekler (biri alınmış)
            for k in range(n):
                if k == 6:
                    continue
                xc = (k - (n - 1) / 2) * pitch_
                j = rnd.uniform(-0.006, 0.006)
                round88(g, (xc + j, 0.045 + rnd.uniform(0, 0.006), 0.078), (rnd.uniform(-0.01, 0.01), 1, rnd.uniform(-0.004, 0.004)), n=14)


def box2(g, c, ang, lid=True, rounds=0):
    """İki fişeklik ahşap sandık (talimatname: 弾薬箱, 2 発入): kalas gövde, uç kuşakları, çelik köşeler, ip tutamaklar; açıkta
    içinde ahşap yatak ve fişekler."""
    sx, sy, sz = 1.04, 0.17, 0.30
    t = 0.018
    with g.at(Tr(*c) @ Ry(math.radians(ang))):
        if lid:
            box(Drop(g, DOWN, UP), (0, sy / 2, 0), (sx, sy, sz), WOOD_C, WOOD, bev=0.005, pat=P_PLANK)
            box(Drop(g, DOWN), (0, sy + 0.009, 0), (sx + 0.010, 0.018, sz + 0.010), WOOD_C, WOOD, bev=0.004, pat=P_PLANK)
            with g.lvl(1):
                for x in (-0.36, 0.36):
                    boxr(Drop(g, DOWN), x - 0.035, x + 0.035, sy + 0.018, sy + 0.034, -sz / 2, sz / 2, WOOD_C, WOOD, bev=0.003, pat=P_PLANK)
        else:
            for z0, z1 in ((-sz / 2, -sz / 2 + t), (sz / 2 - t, sz / 2)):
                boxr(Drop(g, DOWN), -sx / 2, sx / 2, 0, sy, z0, z1, WOOD_C, WOOD, bev=0.003, pat=P_PLANK)
            for x0, x1 in ((-sx / 2, -sx / 2 + t), (sx / 2 - t, sx / 2)):
                boxr(Drop(g, DOWN), x0, x1, 0, sy, -sz / 2 + t, sz / 2 - t, WOOD_C, WOOD, bev=0.003, pat=P_PLANK)
            cap(g, [[(-sx / 2 + t, 0.02, -sz / 2 + t), (sx / 2 - t, 0.02, -sz / 2 + t), (sx / 2 - t, 0.02, sz / 2 - t), (-sx / 2 + t, 0.02, sz / 2 - t)]],
                UP, WOOD_C, WOOD, pat=P_PLANK)
            for x in (-0.30, 0.18):
                pts = [(-sz / 2 + t, 0.02), (sz / 2 - t, 0.02), (sz / 2 - t, 0.075)]
                for zc in (0.066, -0.066):
                    pts += [(zc + 0.050, 0.075), (zc + 0.030, 0.045), (zc - 0.030, 0.045), (zc - 0.050, 0.075)]
                pts += [(-sz / 2 + t, 0.075)]
                plate(g, pts, [], x - 0.02, x + 0.02, 'zy', WOOD_C, WOOD, bev=0.002, pat=P_PLANK, lvl=1)
            for k in range(rounds):
                s = 1 if k == 0 else -1
                round88(g, (-s * 0.465, 0.092, s * 0.066), (s, 0, 0), n=14)
        with g.lvl(1):
            for x in (-1, 1):
                for z in (-1, 1):
                    boxr(Drop(g, (0, 0, -z)), x * (sx / 2 - 0.05) - 0.025, x * (sx / 2 - 0.05) + 0.025, 0.004, sy - 0.004,
                         min(z * sz / 2, z * (sz / 2 + 0.005)), max(z * sz / 2, z * (sz / 2 + 0.005)), STEEL_C, STEEL)
        with g.lvl(2):
            for x in (-1, 1):
                tube(g, [(x * (sx / 2 + 0.002), sy * 0.62, -0.07), (x * (sx / 2 + 0.024), sy * 0.50, -0.05), (x * (sx / 2 + 0.028), sy * 0.46, 0.0),
                         (x * (sx / 2 + 0.024), sy * 0.50, 0.05), (x * (sx / 2 + 0.002), sy * 0.62, 0.07)], 0.007, ROPE_C, ROPE, n=6)


def boxes(g):
    """Sandık yığını (kapalı üç) ve önünde açık sandık (iki fişek; biri ters uçlu)."""
    for (bx, by, bz, a, top) in BOXES:
        box2(g, (bx, by, bz), a, lid=top > 0.18, rounds=0 if top > 0.18 else 2)


def spent_cases(g):
    """Boş kovanlar: sağ arkada, yuvanın kenarında toplanmış, bir kısmı saçılmış."""
    R = 0.0535
    u, w = ry(118.0), Vector((math.cos(math.radians(118.0)), 0.0, -math.sin(math.radians(118.0)))) * -1.0
    c0 = Vector((-2.26, R, -1.42))
    # üç kovan yan yana, biri iki alttakinin arasındaki oyukta
    for off, sl, a in ((0.0, 0.0, 118.0), (0.1125, 0.055, 117.2), (0.2270, -0.045, 116.2)):
        round88(g, c0 + w * off + u * sl, ry(a), spent=True, n=14, lvl=1)
    round88(g, c0 + w * 0.054 + u * 0.115 + Vector((0, 0.0885, 0)), ry(117.7), spent=True, n=14, lvl=1)
    for x, y, z, a in ((-2.74, R, -1.10, 62), (-2.62, R, -0.66, 20), (-2.45, R, -1.92, 160), (-1.30, P0 + R, -1.32, 130)):
        round88(g, (x, y, z), ry(a), spent=True, n=14, lvl=1)


def gun_cover(g):
    """Topun kanvas örtüsü (ref 03: yanında yerde yığılı): katlanıp rulo yapılmış, iki ip bağ; üstte sarkan kat."""
    L, R, k = 1.25, 0.17, 0.72
    with g.at(Tr(-2.55, 0, 1.55) @ Ry(math.radians(62.0))):
        prof = [(0.0, -L / 2 + 0.02), (R * 0.40, -L / 2), (R * 0.78, -L / 2 + 0.004), (R * 0.97, -L / 2 + 0.03)]
        for i in range(1, 12):
            t = -L / 2 + 0.03 + (L - 0.06) * i / 12
            prof.append((R * (1.0 + 0.05 * math.sin(i * 1.9) + 0.03 * math.sin(i * 4.3)), t))
        prof += [(R * 0.97, L / 2 - 0.03), (R * 0.78, L / 2 - 0.004), (R * 0.40, L / 2), (0.0, L / 2 - 0.02)]
        lathe(g, (0, R * k + 0.008, 0), 'x', prof, CANVAS_C, CANVAS, n=22, M=Sc(1, k, 1), pat=P_WEAVE)
        for x in (-0.36, 0.33):
            torus(g, (x, R * k + 0.008, 0), 'x', R * 1.035, 0.008, ROPE_C, ROPE, n=22, m=5, M=Sc(1, k, 1), lvl=1)
        # açılmış dış kat: rulonun üstünden çıkar, yere iner, kıvrımlı kenar; iki yüzü de çizilir (alttan bakınca delik görünmesin)
        sec = [(0.085, 0.196), (0.148, 0.196), (0.190, 0.118), (0.212, 0.036), (0.300, 0.018), (0.42, 0.032), (0.50, 0.008)]
        xs = [-0.52, -0.34, -0.16, 0.04, 0.24, 0.45]
        G = [[Vector((x + 0.02 * math.sin(3 * j + i), max(0.007, y * (1 + 0.16 * math.sin(2.1 * i + j) * min(1.0, max(0, j - 1) / 2))),
                      z + (0.03 * math.sin(1.7 * i + 0.6 * j) if j > 2 else 0.0))) for j, (z, y) in enumerate(sec)] for i, x in enumerate(xs)]
        ni, nj = len(xs), len(sec)
        N = [[(G[min(i + 1, ni - 1)][j] - G[max(i - 1, 0)][j]).cross(G[i][min(j + 1, nj - 1)] - G[i][max(j - 1, 0)]).normalized() * -1.0
              for j in range(nj)] for i in range(ni)]
        if N[2][4].y < 0:
            N = [[-v for v in row] for row in N]
        # iki yüz ayrı köşeli; alt yüz ve kenar şeridi yalnız yakında (düzey 2): orta görünüşte üst kat seyrelip alçalınca alt kat
        # koyu üçgenler hâlinde dışa çıkıyordu
        under = [[Vector((q.x, max(0.0016, q.y), q.z)) for q in (G[i][j] - N[i][j] * 0.005 for j in range(nj))] for i in range(ni)]
        for V_, sg, lv in ((G, 1.0, None), (under, -1.0, 2)):
            bm = bmesh.new()
            vs = [[bm.verts.new(q) for q in row] for row in V_]
            for i in range(ni - 1):
                for j in range(nj - 1):
                    f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                    f.normal_update()
                    if f.normal.dot(N[i][j] + N[i + 1][j + 1]) * sg < 0:
                        f.normal_flip()
            g.put(bm, CANVAS_C, CANVAS, P_WEAVE, lvl=lv)
        for ij, out in (([(0, j) for j in range(nj)], (-1, 0, 0)), ([(ni - 1, j) for j in range(nj)], (1, 0, 0)),
                        ([(i, nj - 1) for i in range(ni)], (0, 0, 1))):
            strip(g, [G[i][j] for i, j in ij], [under[i][j] for i, j in ij], lambda c, o=out: o, CANVAS_C, CANVAS, lvl=2, closed=False, pat=P_WEAVE)


# ================================================================ dönen kısım
def side_outline():
    """Yan levhanın dış çizgisi (z, y), çizimden: ön kenar, eğimli üst kenar, muylu lobu, arka kenar, alt."""
    return ([(0.929, 1.433), (0.929, 1.668)] + arc(TZ, TY, 0.145, -15.0, 198.0, 14)
            + [(-0.634, 1.81), (-0.4425, 1.253), (0.236, 1.253), (0.236, 1.288), (0.649, 1.433)])


def top_edge(z):
    """Yan levhanın üst kenarı (eğimli kısım)."""
    z0, y0 = TZ + 0.145 * math.cos(math.radians(-15)), TY + 0.145 * math.sin(math.radians(-15))
    return 1.668 + (y0 - 1.668) * (0.929 - z) / (0.929 - z0)


def yaw(g):
    with g.part('yaw'):
        counted(g, ring_cover)
        for s in (1, -1):
            counted(g, side_plate, s)
        counted(g, carriage_inner)
        counted(g, front_gear)
        for s in (1, -1):
            counted(g, station, s)
        counted(g, left_receiver)
        counted(g, right_receivers)
        counted(g, junction)
        counted(g, fuze_setter)
        counted(g, decks)
        counted(g, cages)
        counted(g, wiring)
    counted(g, link_rod)


def ring_cover(g):
    """Bilyalı yatağın örtüsü: iki dudaklı silindir, dört cıvatalı ek şeridi, üst kenarda vida sırası."""
    lathe(g, (0, 0, 0), 'y', [(0.3165, COV0), (0.390, COV0), (0.394, COV0 + 0.004), (0.394, COV0 + 0.018), (0.385, COV0 + 0.023),
                              (0.385, COV1 - 0.022), (0.393, COV1 - 0.018), (0.393, COV1 - 0.002), (0.391, COV1), (0.384, COV1), (0.384, COV1 - 0.011)], n=56)
    # üst kapak sacı: taban flanşının dışında kalan hilallerden örtünün içi görünmez
    annulus(g, COV1 - 0.009, 0.200, 0.388, 28)
    for a in (3.0, 19.0, 35.0, 90.0, 270.0, 72.0, 288.0):
        t = ry(a)
        rv(g, (t.x * 0.352, COV1 - 0.009, t.z * 0.352), UP, 0.0085)
    with g.lvl(1):
        for a in (48.0, 132.0, 228.0, 312.0):
            with g.at(Ry(math.radians(a))):
                boxr(g, -0.020, 0.020, COV0 + 0.024, COV1 - 0.023, 0.380, 0.3935, bev=0.002)
                for k in range(4):
                    nut(g, (0.0, COV0 + 0.045 + k * 0.034, 0.3935), (0, 0, 1), 0.013)
    for k in range(24):
        t = ry(15.0 * k + 7.5)
        if abs(t.x) < 0.30 and t.z > 0:
            continue
        nut(g, (t.x * 0.385, COV1 - 0.040, t.z * 0.385), t, 0.012)
    g.oil.append(((0.30, COV0 + 0.02, -0.26), 0.10))
    for a in (100.0, 205.0, 300.0):
        t = ry(a)
        RUST_SRC.append(((t.x * 0.392, COV1 - 0.02, t.z * 0.392), 0.03, 0.14))


def side_plate(g, s):
    """Yan levha: kaynaklı kalın kenar laması, kaynak dikişi, altıgen muylu yatağı ve kapağı, pinyon mili kapağı, delikli iki dik
    çubuk (kafes ayağı buraya cıvatalı), küçük sürgü yuvaları; önde bakım deliği (solda açık, sağda kapaklı)."""
    X = lambda a, b: (min(s * a, s * b), max(s * a, s * b))  # noqa: E731
    out = side_outline()
    hole = circle(0.545, 1.525, 0.046, 20)
    plate(Detach(g, (-s, 0, 0)), out, [hole] if s > 0 else [], *X(PXI, PXO), 'zy')
    # kenar lamaları: üst eğim ve lob önü, arka kenar ve alt (dışa taşar)
    lobe_end = 2 + 14
    top = [out[1], out[2]]
    edge_strip(Detach(g, (0, 0, 1), (0, 0, -1)), [(0.929, 1.440), (0.929, 1.6815)][::-1], *X(PXI, 0.300), 0.012)
    edge_strip(Detach(g, UP, DOWN), top[::-1], *X(0.243, 0.302), 0.013)
    ea, eb = Vector(out[lobe_end + 1]), Vector(out[lobe_end + 2])
    en = Vector((-(ea - eb).y, (ea - eb).x)).normalized() * 0.0014
    edge_strip(g, [eb + en, ea + en], *X(PXI - 0.002, 0.300), -0.0154)
    edge_strip(Detach(g, UP, DOWN, (0, 0.946, -0.325), (0, -0.946, 0.325)), [(0.245, 1.291), (0.649, 1.433), (0.915, 1.433)], *X(PXI - 0.002, 0.300), -0.012)
    with g.lvl(2):
        xw = s * (PXO + 0.002)
        for run in ([(xw, 1.662, 0.915), (xw, out[2][1] - 0.006, out[2][0] + 0.02)],
                    [(xw, 1.80, -0.622), (xw, 1.262, -0.434)],
                    [(xw, 1.297, 0.250), (xw, 1.440, 0.655), (xw, 1.440, 0.915)],
                    [(xw, 1.262, -0.425), (xw, 1.262, 0.230)]):
            tube(g, run, 0.0055, None, PAINT, n=5, pat=P_WELD, caps=False)
    # muylu yatağı: altıgen blok, kapak, basamaklı disk, orta somun, gres nipeli
    hx = [(TZ + 0.158 * math.cos(math.radians(a)), TY + 0.158 * math.sin(math.radians(a))) for a in range(19, 379, 60)]
    prism(g, hx, *X(PXO - 0.001, 0.336), 'zy', bev=0.008)
    ax = (s, 0, 0)
    lathe(g, (s * 0.336, TY, TZ), ax, [(0.112, 0.0), (0.112, 0.012), (0.106, 0.018), (0.075, 0.018)], n=32)
    with g.lvl(1):
        ci = [(TY + 0.0752 * math.cos(math.pi * k / 16), TZ + 0.0752 * math.sin(math.pi * k / 16)) for k in range(32)]
        strip(g, [(s * 0.3536, *p) for p in ci], [(s * 0.337, *p) for p in ci], lambda c: (0, TY - c.y, TZ - c.z))
        # kapak ek yeri: bloğu ikiye bölen çizgi ve iki kapak cıvatası
        for dz in (0.118, -0.118):
            cyl(g, (s * 0.305, TY + 0.085 if dz < 0 else TY + 0.070, TZ + dz), 0.019, 0.055, 'y', D, STEEL, n=6)
    with g.lvl(2):
        nut_ring(g, (s * 0.354, TY, TZ), ax, 0.0985, 8, 0.014, a0=0.39)
        grease(g, (s * 0.305, TY + 0.150, TZ + 0.02), (0, 1, 0), 0.011)
    # yükseliş pinyonunun mil kapağı (iki yanda; çizim r 0,10)
    lathe(g, (s * PXO, PIN[0], PIN[1]), ax, [(0.100, 0.0), (0.100, 0.010), (0.094, 0.014), (0.046, 0.014), (0.044, 0.030), (0.0, 0.030)], n=28)
    nut_ring(g, (s * (PXO + 0.014), PIN[0], PIN[1]), ax, 0.074, 6, 0.018, lvl=2)
    # delikli dik çubuklar ve kafesin iç ayağının cıvataları
    with g.lvl(1):
        for z, y0, y1 in ((-0.222, 1.575, 1.865), (-0.348, 1.555, 1.765)):
            boxr(Drop(g, (-s, 0, 0)), *X(PXO, 0.298), y0, y1, z - 0.016, z + 0.016, bev=0.003)
            for k in range(4):
                y = y0 + 0.030 + k * (y1 - y0 - 0.060) / 3
                cyl(g, (s * 0.2985, y, z), 0.0075, 0.0015, 'x', D, STEEL, n=8, lvl=2)
        # küçük sürgü yuvaları (çizim: dört yatay dil)
        for z, y in ((0.70, 1.640), (0.70, 1.485), (0.415, 1.665), (0.415, 1.440)):
            boxr(Drop(g, (-s, 0, 0)), *X(PXO, 0.283), y - 0.010, y + 0.010, z - 0.026, z + 0.026, bev=0.004)
        # deliğin çerçevesi; sağda kapak ve kelebek vida
        lathe(g, (s * PXO, 1.525, 0.545), ax, [(0.046, 0.0), (0.046, 0.008), (0.062, 0.008), (0.066, 0.0)], n=20)
        if s < 0:
            cyl(Drop(g, (1, 0, 0)), (s * (PXO + 0.007), 1.525, 0.545), 0.046, 0.014, 'x', n=20, bev=0.003)
            lever(g, (s * 0.292, 1.525, 0.545), (s * 0.300, 1.500, 0.530), 0.005, col=D)
    # ön üst köşede nişan dürbününün yuvası (çizim: eğik kelepçe) ve levhanın önündeki kelebek vida
    with g.at(Tr(s * PXO, 1.592, 0.862) @ Rx(-0.20)):
        boxr(Drop(g, (-s, 0, 0)), *X(0.0, 0.014), -0.046, 0.046, -0.046, 0.046, bev=0.004)
        with g.lvl(1):
            cyl(g, (s * 0.034, 0, 0), 0.030, 0.040, 'x', n=18, bev=0.003)
            cyl(g, (s * 0.055, 0, 0), 0.020, 0.004, 'x', D, STEEL, n=14)
            cylp(g, (s * 0.036, 0.026, 0), (s * 0.036, 0.058, 0), 0.008, D, STEEL, n=8)
            boxr(g, *X(0.030, 0.042), 0.056, 0.066, -0.022, 0.022, D, STEEL, bev=0.002)
        for y in (-0.034, 0.034):
            for z in (-0.034, 0.034):
                rv(g, (s * 0.014, y, z), (s, 0, 0), 0.007)
    RUST_SRC.append(((s * PXO, TY - 0.14, TZ + 0.05), 0.05, 0.30))
    RUST_SRC.append(((s * PXO, 1.44, 0.545), 0.03, 0.12))
    RUST_SRC.append(((s * PXO, 1.40, PIN[1]), 0.04, 0.14))
    g.oil.append(((s * 0.30, TY + 0.03, TZ + 0.10), 0.10))


def carriage_inner(g):
    """Yan levhaların arası: taban flanşı (arkada kama halkası için oyuk), eğimli alt sac, arkada cıvatalı kapaklı dişli
    mahfazası (kama halkası dik atışta arkasından iner), yükseliş pinyonu, dişli kutusu ve öne giden mili, enine perde."""
    # taban flanşı: örtünün üstünde; arka ortası oyuk
    rim = [(0.31, 0.255), (0.31, -0.40), (0.285, -0.455), (0.215, -0.455), (0.195, -0.44)]
    notch = [(0.41 * math.sin(math.radians(a)), -0.398 * math.cos(math.radians(a))) for a in (27, 18, 9, 0, -9, -18, -27)]
    outl = [(-0.31, 0.255)] + rim + notch + [(-x, z) for x, z in rim[::-1]][:-1]
    plate(g, outl, [], COV1, COV1 + 0.014, 'xz', bev=0.003)
    lathe(g, (0, 0, 0), 'y', [(0.248, COV1 - 0.0095), (0.248, COV1 + 0.001)], n=28)
    nuts = [(0.293, z) for z in (0.20, 0.08, -0.04, -0.16, -0.28, -0.39)]
    for x, z in nuts:
        for s in (1, -1):
            nut(g, (s * x, COV1 + 0.014, z), UP, 0.017)
    # eğimli alt sac
    pr = [(0.236, 1.256), (0.250, 1.256), (0.250, 1.287), (0.652, 1.427), (0.932, 1.427), (0.932, 1.440), (0.646, 1.440), (0.236, 1.297)]
    prism(g, pr, -PXI, PXI, 'zy')
    # enine perde
    plate(g, [(-PXI, 1.40), (PXI, 1.40), (PXI, 1.555), (0.13, 1.555), (0.10, 1.525), (-0.10, 1.525), (-0.13, 1.555), (-PXI, 1.555)],
          [circle(-0.17, 1.485, 0.028, 12)], 0.540, 0.552, 'xy', lvl=1)
    # dişli mahfazası: arkası silindirik (halka eksenli), üstü kapalı, arkasında cıvatalı kapak
    R = 0.345
    t0, t1 = 180 - math.degrees(math.asin(0.135 / R)), 180 + math.degrees(math.asin(PXI / R))
    m = 12
    wall = [(R * math.sin(math.radians(t0 + (t1 - t0) * k / m)), R * math.cos(math.radians(t0 + (t1 - t0) * k / m))) for k in range(m + 1)]
    prism(Drop(g, DOWN, (-1, 0, 0)), wall + [(-PXI, 0.12), (0.135, 0.12)], COV1 + 0.013, 1.615, 'xz', bev=0.010)
    box(g, (-0.045, 1.445, -0.341), (0.205, 0.255, 0.030), bev=0.005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            hexnut(g, (-0.045 + sx * 0.080, 1.445 + sy * 0.105, -0.356), (0, 0, -1), 0.020, washer=True)
    tag1(g, (-0.045, 1.405, -0.3565), (0, 0, -1), UP, 0.095, 0.060)
    with g.lvl(1):
        cyl(g, (-0.09, 1.628, -0.06), 0.045, 0.028, 'y', n=18, bev=0.005)
        nut_ring(g, (-0.09, 1.642, -0.06), 'y', 0.030, 4, 0.010)
        grease(g, (0.06, 1.615, -0.14), UP, 0.011)
    # pinyon (20 diş) ve mili; yanında konik dişli kutusu, öne giden mil
    pts = []
    for k in range(20):
        a = 2 * math.pi * k / 20
        for da, r in ((-0.055, 0.0665), (-0.030, 0.0790), (0.030, 0.0790), (0.055, 0.0665)):
            pts.append((PIN[1] + r * math.cos(a + da), PIN[0] + r * math.sin(a + da)))
    plate(g, pts, [], 0.158, 0.202, 'zy', STEEL_C, STEEL)
    cyl(g, (0.19, PIN[0], PIN[1]), 0.022, 0.13, 'x', D, STEEL, n=14)
    boxr(g, 0.206, PXI - 0.001, 1.425, 1.530, -0.430, -0.300, bev=0.010)
    cylp(g, (0.229, PIN[0], -0.302), (0.229, PIN[0], 0.750), 0.015, STEEL_C, STEEL, n=12)
    with g.lvl(1):
        for z in (0.10, 0.546):
            box(g, (0.229, PIN[0], z), (0.044, 0.052, 0.034), bev=0.006)
        cyl(g, (0.229, PIN[0], 0.32), 0.026, 0.05, 'z', D, STEEL, n=14, bev=0.003)
    g.oil.append(((0.18, PIN[0], PIN[1]), 0.12))
    # içeride: yan levhaların köşebent kaburgaları, mahfazadan öne giden yatay mil kovanı ve öndeki konik dişli kutusu
    fl = lambda z: COV1 + 0.0145 if z < 0.236 else 1.297 + (z - 0.236) * (0.143 / 0.410) if z < 0.646 else 1.440  # noqa: E731
    for s in (1, -1):
        for z in (0.285, 0.735):
            boxr(Drop(g, (s, 0, 0)), *sorted((s * 0.238, s * PXI)), fl(z) - 0.004, top_edge(z) - 0.014, z - 0.006, z + 0.006, bev=0.002)
            boxr(g, *sorted((s * 0.212, s * 0.238)), fl(z) - 0.004, top_edge(z) - 0.030, z - 0.006, z + 0.006, bev=0.002)
            boxr(g, *sorted((s * 0.206, s * 0.212)), fl(z) - 0.004, top_edge(z) - 0.030, z - 0.022, z + 0.022, bev=0.002)
        for z, y in ((0.46, 1.62), (0.46, 1.47), (0.62, 1.60), (0.86, 1.50)):
            rv(g, (s * PXI, y, z), (-s, 0, 0), 0.011)
    sy = 1.470
    cylp(g, (-0.02, sy, 0.110), (-0.02, sy, 0.800), 0.030, None, PAINT, n=18)
    for z in (0.124, 0.330, 0.600):
        lathe(g, (-0.02, sy, z), 'z', [(0.030, 0.0), (0.046, 0.002), (0.046, 0.016), (0.030, 0.018)], n=20)
        nut_ring(g, (-0.02, sy, z + 0.017), 'z', 0.0385, 6, 0.010)
    boxr(g, -0.085, 0.045, fl(0.45) - 0.03, sy - 0.018, 0.425, 0.455, bev=0.004)
    lathe(g, (-0.02, 0, 0.825), 'y', [(0.062, 1.436), (0.062, 1.452), (0.050, 1.456), (0.050, 1.500), (0.058, 1.504), (0.058, 1.514), (0.050, 1.520), (0.0, 1.522)], n=24)
    nut_ring(g, (-0.02, 1.514, 0.825), 'y', 0.0520, 6, 0.010)
    with g.lvl(1):
        grease(g, (-0.02, 1.520, 0.825), UP, 0.011)
        # tahliye delikleri ve kablo borusu
        for x, z in ((0.16, 0.80), (-0.18, 0.62), (0.15, 0.20)):
            cyl(g, (x, fl(z) + (0.0 if z > 0.646 or z < 0.236 else 0.001), z), 0.016, 0.002, 'y', D, STEEL, n=12)
        cylp(g, (-0.196, 1.462, 0.655), (-0.196, 1.462, 0.915), 0.011, D, STEEL, n=8)
        box(g, (-0.196, 1.458, 0.790), (0.034, 0.036, 0.018), bev=0.003)


def front_gear(g):
    """Ön: çentikli enine levha, alt dudak, cıvatalı uç yastıkları; altında dişli sütunu (kutu ve yarım yuvarlak kovan), yuvarlak
    delikli iki köşe levhası, iki ucu flanşlı çapraz boru, solda dik mil kovanı, altta klemens kutusu, halkaya giden dönüş mili."""
    Z0, Z1 = 0.929, 0.945
    half = [(0.275, 1.420), (0.275, 1.668), (0.168, 1.668), (0.108, 1.520)]
    outl = half + [(-x, y) for x, y in half[::-1]]
    plate(Detach(g, (0, 0, -1)), outl, [], Z0, Z1, 'xy')
    # çentiğin içine kıvrılan dudak
    lip = [(0.168, 1.668), (0.108, 1.520), (-0.108, 1.520), (-0.168, 1.668)]
    sweep(g, [(x, y, 0.918) for x, y in lip], [(-0.007, -0.030), (0.007, -0.030), (0.007, 0.030), (-0.007, 0.030)], up=(0, 0, 1))
    boxr(Detach(g, UP, DOWN), -0.340, 0.340, 1.418, 1.434, 0.885, 1.005, bev=0.006)
    for s in (1, -1):
        x0, x1 = sorted((s * 0.180, s * 0.268))
        boxr(Drop(g, (0, 0, -1)), x0, x1, 1.446, 1.655, Z1, Z1 + 0.012, bev=0.004)
        xm = s * 0.224
        with g.lvl(1):
            for y, r in ((1.525, 0.0185), (1.612, 0.011)):
                cyl(g, (xm, y, Z1 + 0.0125), r, 0.0015, 'z', D, STEEL, n=14)
        for dx, y in ((-0.026, 1.578), (0.026, 1.578), (-0.026, 1.488), (0.026, 1.488)):
            rv(g, (xm + dx, y, Z1 + 0.012), (0, 0, 1), 0.0085)
        with g.lvl(1):
            cylp(g, (s * 0.243, 1.462, Z1 + 0.010), (s * 0.243, 1.462, Z1 + 0.034), 0.009, D, STEEL, n=8)
        for z in (0.905, 0.985):
            nut(g, (s * 0.315, 1.434, z), UP, 0.018)
        if s < 0:
            continue
        # köşe levhası (ref 03 önden: yalnız sol yanda): yuvarlak delikli, boruya ve alt dudağa kaynaklı
        xx = lambda v: s * v  # noqa: E731
        tri = [(xx(0.02), 1.419), (xx(0.170), 1.419), (xx(0.405), 1.172), (xx(0.02), 1.172)]
        plate(Detach(g, (0, 0, -1)), tri, [rrect(xx(0.150) - 0.047, 1.215, xx(0.150) + 0.047, 1.365, 0.047, 6)], TUBE_Z - 0.007, TUBE_Z + 0.007, 'xy', bev=0.002)
        with g.lvl(2):
            tube(g, [(xx(0.165), 1.419, TUBE_Z + 0.008), (xx(0.400), 1.176, TUBE_Z + 0.008)], 0.005, None, PAINT, n=5, caps=False)
    # sütun
    boxr(g, -0.095, 0.030, 0.795, 1.419, 0.800, 0.938, bev=0.008)
    cyl(g, (0.092, 1.29, TUBE_Z), 0.052, 0.262, 'y', n=20)
    with g.lvl(1):
        boxr(Drop(g, (0, 0, -1)), -0.080, 0.015, 1.215, 1.385, 0.938, 0.947, bev=0.003)      # kapak
        boxr(Drop(g, (0, 0, -1)), -0.078, 0.013, 0.86, 1.00, 0.938, 0.946, bev=0.003)
        cyl(g, (0.092, 1.405, TUBE_Z), 0.062, 0.014, 'y', n=20)
    for x in (-0.070, 0.005):
        for y in (1.23, 1.37):
            nut(g, (x, y, 0.947), (0, 0, 1), 0.014)
        for y in (0.873, 0.987):
            nut(g, (x, y, 0.946), (0, 0, 1), 0.012)
    # sağda basamaklı yuvarlak dişli kutusu (ref 03 önden: üst üste oturmuş üç boğum), altında yatay mil gövdesi
    gx, gz = -0.205, TUBE_Z - 0.004
    lathe(g, (gx, 0, gz), 'y', [(0.070, 1.118), (0.070, 1.176), (0.084, 1.184), (0.084, 1.212), (0.066, 1.222), (0.060, 1.238), (0.072, 1.252), (0.078, 1.276), (0.072, 1.300),
                                (0.058, 1.312), (0.058, 1.336), (0.089, 1.336), (0.092, 1.341), (0.092, 1.390), (0.080, 1.402), (0.080, 1.4165), (0.0, 1.4165)], n=30)
    nut_ring(g, (gx, 1.336, gz), DOWN, 0.0745, 8, 0.013, a0=0.2)
    with g.lvl(1):
        grease(g, (gx - 0.050, 1.276, gz + 0.060), (-0.64, 0, 0.77), 0.012)
        boxr(g, gx - 0.026, gx + 0.026, 1.352, 1.386, gz + 0.080, gz + 0.098, bev=0.003)
        tag(Drop(g, (0, 0, -1)), (gx, 1.369, gz + 0.0985), (0, 0, 1), UP, 0.040, 0.024, col=0xA8AAA6, cls=BRIGHT, rivets=False, lvl=1)
    lathe(g, (-0.215, 0, TUBE_Z - 0.006), 'y', [(0.0, 0.822), (0.062, 0.822), (0.068, 0.830), (0.068, 0.905), (0.078, 0.912), (0.078, 0.932), (0.064, 0.940),
                                                (0.064, 1.100)], n=24)
    nut_ring(g, (-0.215, 0.932, TUBE_Z - 0.006), 'y', 0.0715, 8, 0.011)
    # sütunun önünde üç dik çubuk (dönüş frenine ve pedallara)
    for k, x in enumerate((0.052, 0.088, 0.124)):
        cylp(g, (x, 0.790, 0.930), (x, 1.045, 0.930), 0.0085, STEEL_C, STEEL, n=8, lvl=1)
        with g.lvl(1):
            box(g, (x, 0.905 + 0.03 * k, 0.930), (0.024, 0.030, 0.024), D, STEEL, bev=0.003)
    # çapraz boru ve uç flanşları
    cyl(g, (0, TUBE_Y, TUBE_Z), 0.074, 0.80, 'x', n=32, caps=False)
    for s in (1, -1):
        ax = (s, 0, 0)
        lathe(g, (s * 0.400, TUBE_Y, TUBE_Z), ax, [(0.074, -0.012), (0.096, -0.010), (0.098, 0.0), (0.098, 0.016), (0.094, 0.020), (0.044, 0.020),
                                                   (0.038, 0.030), (0.034, 0.095), (0.030, 0.100), (0.0, 0.100)], n=28)
        nut_ring(g, (s * 0.420, TUBE_Y, TUBE_Z), ax, 0.081, 8, 0.016, lvl=2)
        with g.lvl(1):
            for k in range(4):
                a = math.radians(45 + 90 * k)
                u = Vector((0, math.sin(a), math.cos(a)))
                c = Vector((s * 0.420, TUBE_Y, TUBE_Z))
                e = Vector((s, 0, 0))
                w = u.cross(e) * 0.004
                q = [c + u * 0.030, c + u * 0.074, c + e * 0.012 + u * 0.074, c + e * 0.068 + u * 0.034]
                q[3] = c + e * 0.068 + u * 0.030
                hexa(g, [p - w for p in q] + [p + w for p in q])
    # sol altta dik mil kovanı (ref 05: borunun altında, yanında tapa)
    lathe(g, (0.285, 0.80, TUBE_Z), 'y', [(0.0, 0.0), (0.046, 0.0), (0.050, 0.006), (0.050, 0.205), (0.066, 0.212), (0.068, 0.216), (0.068, 0.236),
                                          (0.056, 0.240), (0.056, 0.262)], n=22)
    nut_ring(g, (0.285, 1.036, TUBE_Z), 'y', 0.061, 6, 0.012)
    with g.lvl(1):
        cyl(g, (0.348, 0.868, TUBE_Z + 0.012), 0.022, 0.045, 'x', n=12)
        _kit_hexnut(g, (0.370, 0.868, TUBE_Z + 0.012), (1, 0, 0), 0.030, col=STEEL_C, cls=STEEL, washer=False, lvl=1)
        # sütunun dibindeki enine mil ve uç somunları (çizim)
        cyl(g, (-0.033, 0.868, TUBE_Z), 0.024, 0.215, 'x', D, STEEL, n=14)
        for s in (1, -1):
            _kit_hexnut(g, (-0.033 + s * 0.1075, 0.868, TUBE_Z), (s, 0, 0), 0.036, col=STEEL_C, cls=STEEL, washer=True, lvl=1)
    # klemens kutusu (ref 03 önden: sütunun dibinde, sağa kayık açık renkli kutu)
    boxr(g, -0.215, 0.150, 0.690, 0.797, 0.835, 0.965, bev=0.008)
    with g.lvl(1):
        boxr(Drop(g, (0, 0, -1)), -0.203, 0.138, 0.702, 0.785, 0.965, 0.972, bev=0.002)
        for x in (-0.16, -0.10, 0.02, 0.09):
            cyl(g, (x, 0.683, 0.900), 0.014, 0.030, 'y', D, STEEL, n=10)
    for x in (-0.191, -0.033, 0.126):
        for y in (0.714, 0.773):
            rv(g, (x, y, 0.972), (0, 0, 1), 0.007)
    # dönüş mili: sütundan halka örtüsüne (ref 05: alt sacın altında kalın yatay kovan)
    cylp(g, (-0.165, 1.300, 0.400), (-0.165, 1.300, 0.800), 0.044, None, PAINT, n=20)
    lathe(g, (-0.165, 1.300, 0.798), 'z', [(0.044, 0.0), (0.056, 0.002), (0.056, 0.018), (0.030, 0.022), (0.026, 0.034), (0.0, 0.034)], n=20)
    nut_ring(g, (-0.165, 1.300, 0.818), 'z', 0.042, 6, 0.011)
    boxr(g, -0.165, -0.088, 1.270, 1.330, 0.810, 0.860, bev=0.006, lvl=1)
    boxr(g, -0.235, -0.095, 1.150, 1.290, 0.300, 0.430, bev=0.014)
    with g.lvl(1):
        cyl(g, (-0.165, 1.146, 0.375), 0.030, 0.020, 'y', n=14)
    for x in (-0.220, -0.110):
        for y in (1.170, 1.235):
            nut(g, (x, y, 0.430), (0, 0, 1), 0.014)
    g.oil.append(((-0.165, 1.30, 0.44), 0.09))
    g.oil.append(((-0.03, 0.83, TUBE_Z), 0.10))
    RUST_SRC.append(((0.0, 1.41, 0.945), 0.10, 0.12))
    RUST_SRC.append(((0.285, 1.03, TUBE_Z + 0.05), 0.05, 0.20))


def big_wheel(g, c, s):
    """Dört kollu dökme el çarkı (ref 05, 03): yuvarlak kesitli jant, yassı kollar, göbek, dolu denge çeyreği."""
    R = 0.158
    torus(g, tuple(c), 'x', R, 0.0135, n=36, m=8)
    lathe(g, tuple(c - Vector((s * 0.020, 0, 0))), (s, 0, 0), [(0.010, 0.0), (0.024, 0.0), (0.031, 0.004), (0.031, 0.034), (0.026, 0.040), (0.0, 0.040)], n=20)
    with g.lvl(1):
        _kit_hexnut(g, c + Vector((s * 0.020, 0, 0)), (s, 0, 0), 0.028, col=D, cls=STEEL, washer=False, lvl=1)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u = Vector((0, math.sin(a), math.cos(a)))
        w = Vector((0, math.cos(a), -math.sin(a)))
        e = Vector((0.0065, 0, 0))
        p, q = c + u * 0.024, c + u * (R - 0.006)
        hexa(g, [p - w * 0.017 - e, p + w * 0.017 - e, p + w * 0.017 + e, p - w * 0.017 + e,
                 q - w * 0.012 - e, q + w * 0.012 - e, q + w * 0.012 + e, q - w * 0.012 + e], bev=0.003)
    with g.lvl(1):
        plate(g, [(c.z + a, c.y + b) for a, b in ([(0.0, -0.028)] + arc(0.0, 0.0, R - 0.004, -135, -45, 10))], [], c.x - 0.0045, c.x + 0.0045, 'zy')


def saddle(g, c):
    """Nişancı oturağı: sac tava, üstünde deri minder; arkası kalkık, ortası çökük (ref 05: oturağın kenarı arkada yükselir)."""
    n, R = 30, 0.178
    fr = (0.0, 0.40, 0.72, 0.92, 1.0)

    def h(f, a):
        z = -math.cos(a) * f        # +: arka
        return 0.034 * max(0.0, z) ** 2 - 0.010 * (1 - f * f) - 0.010 * max(0.0, -z) ** 2

    def ring(f, dy, k=1.0):
        return [(c[0] + R * f * k * math.sin(2 * math.pi * j / n), c[1] + dy + h(f, 2 * math.pi * j / n), c[2] + 0.94 * R * f * k * math.cos(2 * math.pi * j / n)) for j in range(n)]

    up = lambda q: UP  # noqa: E731
    out = lambda q: (q.x - c[0], 0.0, q.z - c[2])  # noqa: E731
    dn = lambda q: DOWN  # noqa: E731
    top = [ring(f, 0.030 if f < 0.95 else 0.020) for f in fr[1:]]
    cap(g, [top[0]], UP, LEATHER_C, LEATHER)
    for A, B in zip(top, top[1:]):
        strip(g, A, B, up, LEATHER_C, LEATHER)
    e = ring(1.0, 0.004, 1.012)
    strip(g, top[-1], e, out, LEATHER_C, LEATHER)
    p0, p1, p2 = ring(1.0, 0.004, 1.045), ring(1.0, -0.006, 1.045), ring(0.72, -0.014)
    strip(g, e, p0, up)
    strip(g, p0, p1, out)
    strip(g, p1, p2, dn)
    cap(g, [p2], DOWN)
    with g.lvl(2):
        # minderin dikişi ve ortasındaki düğme
        a = ring(0.80, 0.0312)
        tube(g, a + [a[0]], 0.0022, 0x3A2A1E, LEATHER, n=4, caps=False)
        rv(g, (c[0], c[1] + 0.0205, c[2]), UP, 0.011, 0x3A2A1E, LEATHER)


def station(g, s):
    """Nişancı yeri (sol yükseliş, sağ yön; ref 05 ve 03): gövdeden iki payandayla asılı çubuk, kelepçeli T kollu oturak direği,
    deri minderli oturak, öne inen kalın borudan ayak kolu, ucundaki mil üstünde V duran iki ayak levhası, çapraz borunun ucunda
    krank kollu el çarkı, göz hizasında dört kadranlı alıcı, arkada basamağa inen askı borusu."""
    X = s * SX
    BY, BZ0, BZ1 = 0.705, -0.27, 0.24
    # payandalar ve kulakları
    for (p0, p1) in (((s * 0.322, 1.232, -0.36), (X, BY + 0.02, -0.235)), ((s * 0.322, 1.232, 0.165), (X, BY + 0.02, 0.185))):
        cylp(g, p0, p1, 0.0200, None, PAINT, n=14)
        with g.lvl(1):
            boxr(g, *sorted((s * 0.295, s * 0.340)), 1.205, COV1 + 0.002, p0[2] - 0.028, p0[2] + 0.028, bev=0.004)
            box(g, (X, BY + 0.030, p1[2]), (0.046, 0.030, 0.050), bev=0.005)
        nut(g, (s * 0.340, 1.222, p0[2]), (s, 0, 0), 0.020)
    boxr(g, X - 0.022, X + 0.022, BY - 0.026, BY + 0.020, BZ0, BZ1, bev=0.005)
    # oturak kelepçesi, T kollar, direk, oturak
    zs = 0.215
    boxr(g, X - 0.038, X + 0.038, BY - 0.055, BY + 0.050, zs + 0.010, zs + 0.090, bev=0.007)
    P = s * SEAT_X
    boxr(g, *sorted((X + s * 0.030, P)), BY - 0.022, BY + 0.024, zs + 0.028, zs + 0.072, bev=0.005)
    cyl(g, (P, BY + 0.001, zs + 0.050), 0.036, 0.090, 'y', n=18, bev=0.004)
    cylp(g, (P, 0.42, zs + 0.050), (P, 0.852, zs + 0.050), 0.0175, D, STEEL, n=12)
    X, X_ = P - s * 0.004, X
    with g.lvl(1):
        for y, z, ez in ((BY + 0.028, zs + 0.030, -0.030), (BY - 0.032, zs + 0.066, 0.034)):
            q = Vector((X + s * 0.040, y, z))
            cylp(g, q, q + Vector((s * 0.040, 0, 0)), 0.010, D, STEEL, n=8)
            cylp(g, q + Vector((s * 0.040, 0.046, ez)), q + Vector((s * 0.040, -0.046, -ez)), 0.0085, D, STEEL, n=8)
        cyl(g, (X, 0.846, zs + 0.050), 0.040, 0.024, 'y', n=14)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            cylp(g, (X, 0.838, zs + 0.050), (X + 0.11 * math.sin(a), 0.864, zs + 0.042 + 0.10 * math.cos(a)), 0.008, D, STEEL, n=8)
    saddle(g, (P, 0.880, zs + 0.035))
    X = X_
    # ayak kolu: kalın boru, altında kaynaklı kaburga (ref 05)
    p0, p1 = Vector((X, BY - 0.012, zs + 0.062)), Vector((X, 0.436, 1.030))
    t = (p1 - p0).normalized()
    v = Vector((1, 0, 0)).cross(t)
    if v.y < 0:
        v = -v
    e = Vector((1, 0, 0))
    cylp(g, p0, p1, 0.034, None, PAINT, n=18, r2=0.029)
    hexa(g, [p0 - e * 0.006 - v * 0.078, p0 + e * 0.006 - v * 0.078, p0 + e * 0.006 - v * 0.028, p0 - e * 0.006 - v * 0.028,
             p1 - t * 0.25 - e * 0.006 - v * 0.036, p1 - t * 0.25 + e * 0.006 - v * 0.036, p1 - t * 0.25 + e * 0.006 - v * 0.022, p1 - t * 0.25 - e * 0.006 - v * 0.022], bev=0.002)
    with g.lvl(1):
        cylp(g, p0 + t * 0.045, p0 + t * 0.075, 0.040, None, PAINT, n=18)
    # ayak mili, uç kapakları ve iki levha (topuk dudaklı, baklava saclı)
    cyl(g, (X, 0.425, 1.050), 0.036, 0.246, 'x', n=22, bev=0.004)
    with g.lvl(1):
        for sx in (1, -1):
            cyl(g, (X + sx * 0.128, 0.425, 1.050), 0.022, 0.010, 'x', D, STEEL, n=14)
    for sx, tilt in ((1, 0.62), (-1, 0.50)):
        with g.at(Tr(X + sx * 0.068, 0.460, 1.055) @ Rx(-tilt)):
            box(Detach(g, DOWN), (0, 0.004, 0.030), (0.114, 0.008, 0.260), pat=P_TREAD, bev=0.002)
            boxr(g, -0.057, 0.057, 0.008, 0.036, -0.100, -0.093, bev=0.002)
            with g.lvl(1):
                box(g, (0, -0.014, 0.0), (0.034, 0.030, 0.064), bev=0.004)
                for z in (-0.030, 0.060):
                    rv(g, (0.0, 0.008, z), UP, 0.009, STEEL_C, STEEL)
            WEAR_SRC.append((tuple(g.world((0, 0.01, 0.03))), 0.12))
    with g.lvl(1):
        # alt kulak: iki nişancının pedallarını bağlayan çubuğun kolu
        boxr(g, X - s * 0.085 - 0.010, X - s * 0.085 + 0.010, 0.330, 0.420, 1.030, 1.062, bev=0.003)
    # askı borusu: çubuğun arka ucundan basamağın iç kenarına
    cylp(g, (X, DECK1 - 0.002, BZ0 + 0.045), (X, BY - 0.024, BZ0 + 0.045), 0.0180, None, PAINT, n=12)
    with g.lvl(1):
        cyl(g, (X, DECK1 + 0.006, BZ0 + 0.045), 0.044, 0.012, 'y', n=16)
    for dx, dz in ((0.030, 0), (-0.030, 0), (0, 0.030), (0, -0.030)):
        rv(g, (X + dx, DECK1 + 0.012, BZ0 + 0.045 + dz), UP, 0.007, D, STEEL)
    # el çarkı, mili, krank kolu ve pimi, ahşap tutamak
    c = Vector((s * WHEEL_X, TUBE_Y, TUBE_Z))
    cylp(g, (s * 0.495, TUBE_Y, TUBE_Z), (s * (WHEEL_X - 0.015), TUBE_Y, TUBE_Z), 0.017, STEEL_C, STEEL, n=12)
    big_wheel(g, c, s)
    with g.lvl(1):
        cylp(g, c + Vector((-s * 0.012, 0.158, 0)), c + Vector((s * 0.020, 0.158, 0)), 0.018, None, PAINT, n=12)
    a_ = math.radians(-62)
    hp = c + Vector((0, 0.158 * math.sin(a_), -0.158 * math.cos(a_)))
    cylp(g, hp, hp + Vector((s * 0.030, 0, 0)), 0.008, STEEL_C, STEEL, n=8)
    cylp(g, hp + Vector((s * 0.026, 0, 0)), hp + Vector((s * 0.118, 0, 0)), 0.015, WOOD_C, WOOD, n=12, r2=0.0125)
    WEAR_SRC.append((tuple(hp), 0.10))
    for k in range(5):
        a_ = 2 * math.pi * k / 5
        WEAR_SRC.append(((c.x, c.y + 0.158 * math.sin(a_), c.z + 0.158 * math.cos(a_)), 0.055))
    boxr(g, *sorted((s * 0.478, s * 0.498)), TUBE_Y - 0.035, TUBE_Y + 0.165, TUBE_Z - 0.018, TUBE_Z + 0.018, bev=0.006)
    cylp(g, (s * 0.498, TUBE_Y + 0.150, TUBE_Z), (s * (WHEEL_X - 0.008), TUBE_Y + 0.150, TUBE_Z), 0.012, BRIGHT_C, BRIGHT, n=10)
    # dört kadranlı alıcı (ref 03: dört beyaz yuvarlak), borunun üstünde ayakta
    nrm = Vector((0, 0.42, -1)).normalized()
    upv = Vector((0, 1, 0.42)).normalized()
    cc = Vector((s * 0.425, 1.345, 0.780))
    cylp(g, (s * 0.385, TUBE_Y + 0.060, TUBE_Z - 0.005), (s * 0.425, 1.300, TUBE_Z - 0.010), 0.021, None, PAINT, n=12)
    k0 = 1.0 if s > 0 else 2.2
    dial_box(g, cc + upv * 0.052, nrm, upv, 0.205, 0.106, 0.085, n=2, r=0.040, col=BLACK_C, cls=BLACK, needles=(k0, k0 + 1.4))
    dial_box(g, cc - upv * 0.052, nrm, upv, 0.205, 0.106, 0.085, n=2, r=0.040, col=BLACK_C, cls=BLACK, needles=(k0 + 2.3, k0 + 0.5))
    with g.lvl(1):
        with g.at(basis(cc, nrm, upv)):
            box(Detach(g, UP, DOWN), (0, 0.1078, 0.012), (0.205, 0.006, 0.060), BLACK_C, BLACK, bev=0.002)      # güneş siperi
            cyl(g, (-s * 0.112, -0.03, -0.045), 0.014, 0.024, 'x', D, STEEL, n=10)           # kablo rakoru
            boxr(g, -0.080, 0.080, -0.030, 0.030, -0.100, -0.085, BLACK_C, BLACK, bev=0.004)
        for dx in (-0.055, 0.055):
            for dy in (-0.075, 0.075):
                q = cc + Vector((dx, 0, 0)) + upv * dy - nrm * 0.085
                rv(g, q, -nrm, 0.007, D, STEEL)
    WEAR_SRC.append(((P, 0.905, zs + 0.035), 0.13))
    RUST_SRC.append(((X, BY - 0.02, zs + 0.05), 0.04, 0.16))
    g.oil.append(((s * 0.46, TUBE_Y, TUBE_Z), 0.06))


def left_receiver(g):
    """Soldaki büyük tambur alıcı (çizim, 1941 fotoğrafları): on yuvarlak pencereli disk, iç halkalar, beyaz kadran, üstte kollu
    ayar; önünde ay biçimli taksimat levhası, altında küçük el çarkı (kare ayaklı), teleskop çubuğun yatağı."""
    cz, cy = 0.05, 1.593
    ax = (1, 0, 0)
    # arka tambur ve pencereli disk
    lathe(g, (PXO, cy, cz), ax, [(0.232, 0.0), (0.232, 0.018), (0.0, 0.018)], n=36)
    holes = [circle(cz + 0.206 * math.cos(2 * math.pi * k / 10 + 0.31), cy + 0.206 * math.sin(2 * math.pi * k / 10 + 0.31), 0.0345, 12) for k in range(10)]
    plate(g, circle(cz, cy, 0.258, 48), holes, 0.301, 0.313, 'zy')
    torus(g, (0.307, cy, cz), 'x', 0.258, 0.0095, n=48, m=8)
    lathe(g, (0.313, cy, cz), ax, [(0.160, 0.0), (0.160, 0.010), (0.152, 0.014), (0.128, 0.014)], n=36)
    lathe(g, (0.313, cy, cz), ax, [(0.128, 0.004), (0.128, 0.024), (0.122, 0.030), (0.110, 0.030), (0.106, 0.022)], D, STEEL, n=36)
    cyl(g, (0.3345, cy, cz), 0.106, 0.002, 'x', DIAL_C, DIAL, n=36)
    g.dials.append(((0.3356, cy, cz), (1, 0, 0), (0, 1, 0), 0.104, 0.85))
    cyl(g, (0.341, cy, cz), 0.016, 0.016, 'x', BRIGHT_C, BRIGHT, n=14, lvl=1)
    with g.lvl(2):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            rv(g, (0.327, cy + 0.140 * math.sin(a), cz + 0.140 * math.cos(a)), ax, 0.006)
        torus(g, (0.337, cy, cz), 'x', 0.107, 0.004, BRIGHT_C, BRIGHT, n=32, m=5)
    # ayar kolu ve üstteki mandal (çizimde sağ üstte)
    e = Vector((0, 0.28, -0.115)).normalized()
    c = Vector((0.322, cy, cz))
    cylp(g, c + e * 0.155, c + e * 0.315, 0.0085, D, STEEL, n=8, lvl=1)
    cylp(g, c + e * 0.300, c + e * 0.360, 0.014, WOOD_C, WOOD, n=10, lvl=1)
    cylp(g, (0.328, cy + 0.004, cz - 0.118), (0.372, cy + 0.004, cz - 0.118), 0.012, WOOD_C, WOOD, n=10, lvl=1)
    WEAR_SRC.append((tuple(c + e * 0.33), 0.06))
    # ay biçimli taksimat levhası
    a0, a1 = 32, -36
    pts = arc(cz, cy, 0.335, a0, a1, 14) + arc(cz, cy, 0.293, a1, a0, 14)
    plate(Drop(g, (-1, 0, 0)), pts, [], PXO, PXO + 0.010, 'zy', bev=0.002)
    with g.lvl(2):
        for a in (27, 8, -12, -31):
            p = arc(cz, cy, 0.314, a, a, 1)[0]
            nut(g, (PXO + 0.010, p[1], p[0]), ax, 0.013)
    # küçük el çarkı ve kare ayağı (teleskop çubuğun mafsalı milinin üstünde)
    ax_, ay, az = LINK_A
    boxr(Drop(g, (-1, 0, 0)), PXO, PXO + 0.014, ay - 0.052, ay + 0.052, az - 0.052, az + 0.052, bev=0.005)
    for sy in (-1, 1):
        for sz in (-1, 1):
            nut(g, (PXO + 0.014, ay + sy * 0.038, az + sz * 0.038), ax, 0.014)
    lathe(g, (PXO + 0.014, ay, az), ax, [(0.034, 0.0), (0.030, 0.010), (0.026, 0.050), (0.022, 0.062), (0.0, 0.062)], n=16)
    cylp(g, (PXO + 0.06, ay, az), (0.455, ay, az), 0.011, STEEL_C, STEEL, n=10)
    handwheel(g, (0.452, ay, az), ax, 0.092, spokes=4, rim=0.0095, hub=0.020)
    WEAR_SRC.append(((0.452, ay, az), 0.12))


def right_receivers(g):
    """Sağdaki alıcılar: beyaz yüzlü büyük yuvarlak alıcı (1941 sağ yan fotoğrafı), kara sayaçlı alıcı ve dik kovanı (ref 05), kare
    ayaklı küçük el çarkı, üst kenar boyunca iki çubuk, önde küçük krank."""
    ax = (-1, 0, 0)
    cz, cy = 0.05, 1.605
    lathe(g, (-PXO, cy, cz), ax, [(0.168, 0.0), (0.168, 0.008), (0.152, 0.012), (0.146, 0.016), (0.146, 0.060), (0.140, 0.068), (0.128, 0.068),
                                  (0.124, 0.060)], n=36)
    cyl(g, (-PXO - 0.0595, cy, cz), 0.124, 0.002, 'x', DIAL_C, DIAL, n=36)
    g.dials.append(((-PXO - 0.0608, cy, cz), (-1, 0, 0), (0, 1, 0), 0.121, 2.35))
    with g.lvl(1):
        cyl(g, (-PXO - 0.066, cy, cz), 0.014, 0.014, 'x', BRIGHT_C, BRIGHT, n=12)
        box(g, (-PXO - 0.040, cy - 0.155, cz), (0.050, 0.034, 0.070), bev=0.006)
        cyl(g, (-PXO - 0.040, cy - 0.180, cz), 0.013, 0.030, 'y', D, STEEL, n=10)
    with g.lvl(2):
        nut_ring(g, (-PXO - 0.008, cy, cz), ax, 0.160, 8, 0.010, a0=0.2)
        torus(g, (-PXO - 0.066, cy, cz), 'x', 0.127, 0.004, BRIGHT_C, BRIGHT, n=32, m=5)
    # kara alıcı: dik kovanı kendi önünde, kapaklı
    bz, by = 0.345, 1.595
    cyl(g, (-PXO - 0.032, by - 0.01, bz - 0.092), 0.030, 0.205, 'y', n=18, bev=0.004)
    lathe(g, (-PXO, by, bz), ax, [(0.078, 0.0), (0.078, 0.012), (0.066, 0.016), (0.066, 0.040), (0.058, 0.046), (0.0, 0.046)], BLACK_C, BLACK, n=28)
    with g.lvl(1):
        boxr(Detach(g, (-1, 0, 0)), -PXO - 0.0485, -PXO - 0.045, by + 0.006, by + 0.030, bz - 0.032, bz + 0.032, DIAL_C, DIAL)
        for dy, dz in ((-0.026, -0.022), (-0.026, 0.022)):
            cylp(g, (-PXO - 0.045, by + dy, bz + dz), (-PXO - 0.075, by + dy, bz + dz), 0.010, D, STEEL, n=10)
    # küçük el çarkı
    ay, az = 1.338, -0.045
    boxr(Drop(g, (1, 0, 0)), -PXO - 0.014, -PXO, ay - 0.050, ay + 0.050, az - 0.050, az + 0.050, bev=0.005)
    for sy in (-1, 1):
        for sz in (-1, 1):
            nut(g, (-PXO - 0.014, ay + sy * 0.037, az + sz * 0.037), ax, 0.014)
    lathe(g, (-PXO - 0.014, ay, az), ax, [(0.034, 0.0), (0.030, 0.010), (0.026, 0.045), (0.014, 0.050), (0.014, 0.100)], n=16)
    handwheel(g, (-0.390, ay, az), ax, 0.082, spokes=3, rim=0.0095, hub=0.019)
    WEAR_SRC.append(((-0.390, ay, az), 0.11))
    # üst kenar boyunca çubuklar ve kelepçeleri
    for off, z0, z1 in ((0.034, 0.80, 0.24), (0.066, 0.74, 0.24)):
        cylp(g, (-0.292, top_edge(z0) - off, z0), (-0.292, top_edge(z1) - off, z1), 0.009, D if off > 0.05 else None, STEEL if off > 0.05 else PAINT, n=8, lvl=1)
    with g.lvl(1):
        for z in (0.72, 0.50, 0.28):
            y = top_edge(z) - 0.050
            boxr(g, -0.304, -PXO, y - 0.030, y + 0.030, z - 0.011, z + 0.011, bev=0.003)
        # önde küçük krank (ref 05)
        q = Vector((-PXO, 1.545, 0.795))
        cylp(g, q, q + Vector((-0.030, 0, 0)), 0.024, None, PAINT, n=14)
        boxr(g, -0.317, -0.305, 1.535, 1.630, 0.785, 0.805, bev=0.003)
        cylp(g, (-0.311, 1.622, 0.795), (-0.311, 1.622, 0.745), 0.008, D, STEEL, n=8)


def junction(g):
    """Sol arka: bağlantı kutusu (耳軸下の接続箱), ondan inen taşıyıcı levha, üstünde iki kadranlı veri motoru, tapa ayar aygıtına
    inen döner mil (ref 03 arkadan)."""
    x0, x1 = 0.372, 0.505
    # kutu ve kapağı, dışta kablo rakorları
    boxr(g, x0, x1, 1.095, 1.300, -0.600, -0.470, bev=0.008)
    boxr(g, x0 - 0.004, x1 + 0.004, 1.300, 1.314, -0.604, -0.466, bev=0.004)
    boxr(g, PXO, x0 + 0.004, 1.235, 1.262, -0.490, -0.4425 + 0.06, bev=0.004)      # gövdeye bağlayan kol
    with g.lvl(1):
        for y, z in ((1.255, -0.567), (1.255, -0.505), (1.190, -0.567), (1.190, -0.505), (1.130, -0.536)):
            cyl(g, (x1 + 0.014, y, z), 0.0150, 0.030, 'x', D, STEEL, n=10)
            cyl(g, (x1 + 0.032, y, z), 0.0115, 0.014, 'x', BRASS_C, BRASS, n=6)
    for x in (x0 + 0.016, x1 - 0.016):
        for z in (-0.588, -0.482):
            nut(g, (x, 1.314, z), UP, 0.012)
    tag1(g, ((x0 + x1) / 2, 1.205, -0.6005), (0, 0, -1), UP, 0.078, 0.050)
    # taşıyıcı levha ve dudağı
    boxr(g, x0 + 0.018, x1 - 0.018, 0.660, 1.100, -0.545, -0.527, bev=0.004)
    boxr(g, x0 - 0.010, x1 + 0.010, 1.072, 1.096, -0.560, -0.490, bev=0.004, lvl=1)
    # veri motoru: yatay silindir gövde, yuvarlak kapak, üstte iki kadran
    d = Vector((0.80, 0, -0.60)).normalized()
    c = Vector((0.535, 0.735, -0.590))
    M, _ = look(c - d * 0.105, c + d)
    boxr(g, x0 + 0.030, 0.520, 0.690, 0.780, -0.640, -0.545, bev=0.008)
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.0, 0.0), (0.060, 0.0), (0.066, 0.008), (0.066, 0.150), (0.071, 0.152), (0.071, 0.168), (0.066, 0.170),
                                  (0.062, 0.200), (0.045, 0.222), (0.0, 0.230)], BLACK_C, BLACK, n=24)
        nut_ring(g, (0, 0, 0.168), 'z', 0.0685, 6, 0.010, D, STEEL)
    for k, off in enumerate((-0.0385, 0.0575)):
        p = c + d * off + Vector((0, 0.062, 0))
        cylp(g, p, p + Vector((0, 0.040, 0)), 0.047, None, PAINT, n=22)
        gauge(g, p + Vector((0, 0.044, 0)), (0, 1, 0), (d.x, 0, d.z), 0.038, D, STEEL, needle=0.7 + 1.9 * k, depth=0.012)
    # tapa aygıtına inen mil ve kardan mafsalları
    a, b = Vector((0.560, 0.668, -0.640)), Vector((FZ[0] - 0.02, FZ[1] + 0.105, FZ[2] + 0.215))
    cylp(g, a, b, 0.0095, BRIGHT_C, BRIGHT, n=10)
    with g.lvl(1):
        for p in (a, b):
            cylp(g, p - (b - a).normalized() * 0.022, p + (b - a).normalized() * 0.022, 0.0165, D, STEEL, n=10)
        cylp(g, a + Vector((0, 0, 0.0)), (0.545, 0.700, -0.615), 0.015, D, STEEL, n=10)
    g.oil.append((tuple(b), 0.05))


def fuze_setter(g):
    """Tapa ayar aygıtı (ref 03 arkadan: kıvrık yassı çubuğa asılı uzun kutu; üstünde oval kabartma kapak, arka yüzünde merminin
    burnunun sokulduğu yuvarlak yuva). Çubuk sol yan levhanın arka kenarına cıvatalı; arka ucu basamağa payandalı."""
    x, y, z = FZ
    w, h, L = 0.185, 0.195, 0.52
    boxr(g, x - w / 2, x + w / 2, y - h / 2, y + h / 2, z - L / 2, z + L / 2, bev=0.010)
    # oval kabartma kapak
    ov = rrect(x - 0.052, z - 0.205, x + 0.052, z + 0.175, 0.052, 6)
    prism(Detach(Drop(g, DOWN), UP), ov, y + h / 2, y + h / 2 + 0.012, 'xz', bev=0.006)
    with g.lvl(1):
        boxr(g, x - w / 2 - 0.004, x + w / 2 + 0.004, y + h / 2 - 0.022, y + h / 2 + 0.003, z - L / 2 - 0.006, z - L / 2 + 0.004, bev=0.002)
        lathe(g, (x, y - 0.012, z - L / 2), (0, 0, -1), [(0.078, 0.0), (0.078, 0.010), (0.072, 0.014)], n=28)
    # yuva: parlak ağız, içe daralan konik kovan
    sx, sy = x, y - 0.012
    lathe(g, (sx, sy, z - L / 2), (0, 0, -1), [(0.072, 0.014), (0.056, 0.018), (0.050, 0.014)], BRIGHT_C, BRIGHT, n=28)
    A = [(sx + 0.050 * math.cos(2 * math.pi * k / 28), sy + 0.050 * math.sin(2 * math.pi * k / 28), z - L / 2 - 0.014) for k in range(28)]
    B = [(sx + 0.022 * math.cos(2 * math.pi * k / 28), sy + 0.022 * math.sin(2 * math.pi * k / 28), z - L / 2 - 0.0062) for k in range(28)]
    strip(g, A, B, lambda c: (0, 0, -1), 0x1A1B1C, STEEL)
    cap(g, [B], (0, 0, -1), 0x0E0F10, STEEL)
    for ddx in (-1, 1):
        for ddy in (-1, 1):
            nut(g, (sx + ddx * 0.074, sy + ddy * 0.074, z - L / 2), (0, 0, -1), 0.013)
    # yan ayar kolu ve küçük kadran (dışta)
    gauge(g, (x + w / 2 + 0.010, y + 0.018, z + 0.10), (1, 0, 0), UP, 0.044, D, STEEL, needle=2.0, depth=0.020)
    with g.lvl(1):
        lever(g, (x + w / 2 + 0.008, y - 0.045, z - 0.06), (x + w / 2 + 0.050, y - 0.02, z - 0.155), 0.0085, knob=0.015)
    WEAR_SRC.append(((x + w / 2 + 0.05, y - 0.02, z - 0.155), 0.07))
    WEAR_SRC.append(((sx, sy, z - L / 2), 0.11))
    # yassı çubuk: levhanın arka kenarından aşağı, dışa ve arkaya kıvrılır, kutunun iç yanında biter
    bx = x - w / 2 - 0.009
    pts = [(0.312, 1.590, -0.572), (0.345, 1.290, -0.640), (0.353, 0.700, -0.640), (0.420, 0.545, -0.665), (bx, 0.480, -0.760), (bx, 0.440, -1.235)]
    prof = [(-0.026, -0.006), (0.026, -0.006), (0.026, 0.006), (-0.026, 0.006)]
    sweep(g, pts[:3], prof, up=(0, 0, 1))
    hexa(g, [(0.327, 0.712, -0.646), (0.379, 0.712, -0.646), (0.379, 0.712, -0.634), (0.327, 0.712, -0.634),
             (0.405, 0.520, -0.672), (0.450, 0.548, -0.672), (0.450, 0.548, -0.660), (0.405, 0.520, -0.660)], bev=0.002)
    hexa(g, [(0.405, 0.520, -0.672), (0.450, 0.548, -0.672), (0.450, 0.548, -0.660), (0.405, 0.520, -0.660),
             (bx - 0.006, 0.440, -0.765), (bx - 0.006, 0.492, -0.765), (bx + 0.006, 0.492, -0.753), (bx + 0.006, 0.440, -0.753)], bev=0.002)
    boxr(g, bx - 0.006, bx + 0.008, 0.440, 0.492, -1.235, -0.755, bev=0.002)
    with g.lvl(1):
        # üst bağ: levhanın arka kenarına kulak
        boxr(g, 0.268, 0.322, 1.500, 1.585, -0.583, -0.560, bev=0.004)
        for y_ in (1.520, 1.565):
            nut(g, (0.312, y_, -0.5845), (0, 0, -1), 0.018, lvl=2)
        for z_ in (-0.82, -1.18):
            nut(g, (bx - 0.006, 0.466, z_), (-1, 0, 0), 0.020, lvl=2)
    # payanda: kutunun altından basamağın arkasına
    cylp(g, (x + 0.05, y - h / 2 + 0.004, z - 0.17), (x + 0.16, DECK1 + 0.002, z - 0.12), 0.0145, None, PAINT, n=10)
    cylp(g, (x - 0.05, y - h / 2 + 0.004, z + 0.17), (x - 0.06, DECK1 + 0.002, z + 0.20), 0.0145, None, PAINT, n=10)
    with g.lvl(1):
        cyl(g, (x + 0.16, DECK1 + 0.005, z - 0.12), 0.034, 0.010, 'y', n=14)
        cyl(g, (x - 0.06, DECK1 + 0.005, z + 0.20), 0.034, 0.010, 'y', n=14)
    RUST_SRC.append(((x, y + h / 2, z - L / 2 - 0.005), 0.10, 0.10))


def decks(g):
    """Asma basamaklar: iki yanda beşer kalas, altta köşebent kirişler, kenarda çelik çerçeve; solda arkada tapacı ve doldurucu için
    dış kenarı yay biçimli ek basamak; önde ve arkada iki yanı bağlayan lamalar."""
    n = 5
    wd = (DX1 - DX0) / n
    for s in (1, -1):
        for k in range(n):
            a, b = DX0 + k * wd + 0.0025, DX0 + (k + 1) * wd - 0.0025
            dz0, dz1 = rnd.uniform(0, 0.008), rnd.uniform(0, 0.008)
            boxr(Detach(g, UP, DOWN), *sorted((s * a, s * b)), DECK0 + 0.004, DECK1 + rnd.uniform(-0.002, 0.001), DZ0 + dz0, DZ1 - dz1, TIMBER, WOOD, bev=0.004, pat=P_PLANK)
        # köşebent kirişler (altta) ve ön kenar laması
        for z in (DZ0 + 0.07, 0.10, DZ1 - 0.07):
            boxr(g, *sorted((s * (DX0 - 0.010), s * (DX1 + 0.004))), DECK0 - 0.036, DECK0 + 0.004, z - 0.022, z + 0.022, bev=0.003, lvl=1)
        boxr(Detach(g, (1, 0, 0), (-1, 0, 0)), *sorted((s * (DX1 + 0.001), s * (DX1 + 0.009))), DECK0 - 0.020, DECK1 + 0.012, DZ0, DZ1, bev=0.002)
        for z in (DZ0 + 0.07, 0.10, DZ1 - 0.07):
            for k in range(n):
                rv(g, (s * (DX0 + (k + 0.5) * wd), DECK1 - 0.001, z), UP, 0.0095, STEEL_C, STEEL)
        WEAR_SRC.append(((s * 0.92, DECK1, 0.35), 0.30))
    gap = lambda x, z0, z1: strip(g, [(x - 0.011, DECK0 + 0.007, z0), (x - 0.011, DECK0 + 0.007, z1)], [(x + 0.011, DECK0 + 0.007, z0),  # noqa: E731
                                  (x + 0.011, DECK0 + 0.007, z1)], lambda c: UP, 0x2A241C, WOOD, closed=False)
    for s in (1, -1):
        for k in range(1, n):
            gap(s * (DX0 + k * wd), DZ0 + 0.009, DZ1 - 0.009)
    for k in range(1, 6):
        x = 0.42 + k * 0.157
        gap(x, -math.sqrt(1.50 ** 2 - (x + 0.012) ** 2) + 0.004, DZ0 - 0.012)
    # bağ lamaları
    boxr(g, -DX0 - 0.03, DX0 + 0.03, DECK0 - 0.008, DECK0 + 0.0045, DZ1 - 0.030, DZ1 + 0.045, bev=0.002)
    boxr(g, -DX0 - 0.03, 0.44, DECK0 - 0.008, DECK0 + 0.0045, -0.850, -0.790, bev=0.002)
    # sağ arkada bağı basamağa taşıyan kısa lama
    boxr(g, -DX0 - 0.03, -DX0 + 0.02, DECK0 - 0.008, DECK0 + 0.0045, -0.7895, DZ0 + 0.10, bev=0.002)
    # arka ek basamak: kalaslar boyuna, dış kenar R 1,50 yayı
    R = 1.50
    xs = [0.42 + k * 0.157 for k in range(7)]
    for a, b in zip(xs, xs[1:]):
        a, b = a + 0.0025, b - 0.0025
        za, zm, zb = -math.sqrt(R * R - a * a), -math.sqrt(R * R - ((a + b) / 2) ** 2), -math.sqrt(R * R - b * b)
        front = DZ0 - 0.006
        poly = [(a, front), (b, front), (b, min(zb, front - 0.02)), ((a + b) / 2, min(zm, front - 0.022)), (a, min(za, front - 0.025))]
        plate(Detach(g, UP, DOWN), poly, [], DECK0 + 0.004, DECK1 - 0.001, 'xz', TIMBER, WOOD, bev=0.004, pat=P_PLANK)
        rv(g, ((a + b) / 2, DECK1 - 0.002, front - 0.04), UP, 0.0095, STEEL_C, STEEL)
    # yay biçimli çelik kenar
    t0, t1 = math.degrees(math.asin(0.42 / R)), math.degrees(math.asin(1.345 / R))
    ring = []
    for k in range(15):
        t = math.radians(t0 + (t1 - t0) * k / 14)
        ring.append(((R + 0.006) * math.sin(t), (DECK0 + DECK1) / 2 - 0.006, -(R + 0.006) * math.cos(t)))
    sweep(g, ring, [(-0.005, -0.034), (0.005, -0.034), (0.005, 0.034), (-0.005, 0.034)])
    with g.lvl(1):
        boxr(g, 0.40, 1.30, DECK0 - 0.036, DECK0 + 0.004, -0.72, -0.68, bev=0.003)
        boxr(g, 0.44, 0.96, DECK0 - 0.036, DECK0 + 0.004, -1.14, -1.10, bev=0.003)
        for x in (0.47, 0.90):
            boxr(g, x - 0.02, x + 0.02, DECK0 - 0.030, DECK0 + 0.002, -1.12 if x > 0.6 else -1.38, DZ0 + 0.12, bev=0.003)
    WEAR_SRC.append(((0.95, DECK1, -0.95), 0.26))
    # pedalları bağlayan çubuk
    cylp(g, (-0.640, 0.352, 1.046), (0.640, 0.352, 1.046), 0.0125, None, PAINT, n=10)


def cages(g):
    """Asma kafesler (ref 03, 04): her yanda iki ters U çerçeve (U profil, köşeleri yuvarlak, köşe levhalı); iç ayak yan levhaya
    cıvatalı, dış ayak basamağa iner; dışta bel hizasında birer kalas, üstte boyuna köşebent."""
    prof = channel(0.062, 0.036, 0.0065)
    top, r = 2.095, 0.105
    XO = DX1 - 0.030
    for s in (1, -1):
        for z, xi, yb in ((0.745, 0.236, 1.605), (-0.285, 0.2955, 1.630)):
            pts = [(s * xi, yb, z), (s * xi, top - r, z)]
            pts += [(s * (xi + r - r * math.cos(math.radians(a))), top - r + r * math.sin(math.radians(a)), z) for a in (22.5, 45, 67.5, 90)]
            pts += [(s * (XO - r + r * math.sin(math.radians(a))), top - r + r * math.cos(math.radians(a)), z) for a in (0, 22.5, 45, 67.5, 90)]
            pts += [(s * XO, DECK1 - 0.001, z)]
            v0 = len(g.V)
            sweep(g, pts, prof if s > 0 else [(-u, v) for u, v in prof], up=(0, 0, 1))
            _WHOLE.append((v0, len(g.V)))
            with g.lvl(1):
                # köşe levhaları (iki uçta, çerçevenin iki yüzünde birer)
                for zz in (z - 0.0335, z + 0.0335):
                    for sx, xc in ((1, xi), (-1, XO)):
                        a = xc + sx * 0.004
                        tri = [(s * a, top - 0.205), (s * a, top - 0.075), (s * (a + sx * 0.075), top - 0.004), (s * (a + sx * 0.205), top - 0.004),
                               (s * (a + sx * 0.205), top - 0.030), (s * (a + sx * 0.030), top - 0.205)]
                        plate(g, tri, [], zz - 0.0025, zz + 0.0025, 'xy')
                # dış ayağın basamak pabucu
                box(g, (s * XO, DECK1 + 0.008, z), (0.090, 0.016, 0.100), bev=0.003)
            for sx, xc in ((1, xi), (-1, XO)):
                for dx, dy in ((0.016, -0.18), (0.016, -0.12), (0.12, -0.017), (0.18, -0.017)):
                    rv(g, (s * (xc + sx * dx), top + dy, z + 0.036), (0, 0, 1), 0.0075)
            for zz in (z - 0.035, z + 0.035):
                nut(g, (s * XO, DECK1 + 0.016, zz), UP, 0.016)
            # iç ayağın bağ cıvataları
            for y in (yb + 0.030, yb + 0.085):
                hexnut(g, (s * (xi + (-0.0115 if xi > PXO else -0.018)), y, z), (s if xi > PXO else -s, 0, 0), 0.022, washer=True)
        # iç ayaklar levhaya yastıkla oturur
        with g.lvl(1):
            boxr(g, *sorted((s * PXO, s * 0.280)), 1.625, 1.745, -0.314, -0.256, bev=0.002)
        # üstte boyuna köşebent (iki çerçeve arası, dışta)
        boxr(Detach(g, UP, DOWN), *sorted((s * (XO - 0.158), s * (XO - 0.118))), top - 0.0245, top - 0.0175, -0.330, 0.790)
        boxr(Detach(g, (1, 0, 0), (-1, 0, 0)), *sorted((s * (XO - 0.125), s * (XO - 0.118))), top - 0.058, top - 0.0245, -0.330, 0.790)
        # bel hizasında kalas (ref 04) ve cıvataları
        boxr(Detach(g, (1, 0, 0), (-1, 0, 0)), *sorted((s * (XO + 0.0178), s * (XO + 0.043))), 1.000, 1.215, -0.345, 0.805, TIMBER, WOOD, bev=0.004, pat=P_PLANK)
        for z in (0.745, -0.285):
            for y in (1.050, 1.165):
                rv(g, (s * (XO + 0.043), y, z), (s, 0, 0), 0.011, STEEL_C, STEEL)
                RUST_SRC.append(((s * (XO + 0.043), y, z), 0.02, 0.08))
        for z in (0.745, -0.285):
            RUST_SRC.append(((s * XO, DECK1 + 0.10, z), 0.05, 0.10))


def wiring(g):
    """Zırhlı kablolar: bağlantı kutusundan sol tambur alıcıya ve nişancı alıcısına, sağda alıcılardan klemens kutusuna; kelepçeli."""
    def run(pts, r=0.0100, clips=()):
        tube_segs(g, pts, r, BLACK_C, RUBBER, n=8)
        with g.lvl(1):
            for p, size in clips:
                box(g, p, size, D, STEEL, bev=0.002)

    run([(0.440, 1.310, -0.535), (0.440, 1.345, -0.520), (0.330, 1.360, -0.470), (0.287, 1.352, -0.400), (0.287, 1.300, -0.250), (0.287, 1.300, 0.140),
         (0.287, 1.330, 0.190), (0.287, 1.375, 0.200)],
        clips=[((0.284, 1.300, -0.20), (0.020, 0.030, 0.016)), ((0.284, 1.300, 0.10), (0.020, 0.030, 0.016))])
    # sol nişancı alıcısı: örtünün üstünden sütunun yanına, borunun üstünden kutuya
    run([(0.287, 1.268, -0.300), (0.300, 1.268, 0.220), (0.310, 1.350, 0.470), (0.312, 1.400, 0.640), (0.335, 1.385, 0.780), (0.325, 1.330, 0.812)],
        clips=[((0.296, 1.268, 0.05), (0.030, 0.026, 0.016)), ((0.304, 1.372, 0.548), (0.030, 0.026, 0.016))])
    # sağ: beyaz alıcıdan aşağı, alt kenar boyunca öne, sağ nişancı alıcısına ve klemens kutusuna
    run([(-0.315, 1.412, 0.050), (-0.315, 1.330, 0.060), (-0.300, 1.285, 0.130), (-0.300, 1.300, 0.240), (-0.310, 1.360, 0.480), (-0.312, 1.405, 0.660),
         (-0.335, 1.385, 0.780), (-0.325, 1.330, 0.812)],
        clips=[((-0.304, 1.318, 0.31), (0.030, 0.026, 0.016)), ((-0.306, 1.388, 0.58), (0.030, 0.026, 0.016))])
    run([(-0.312, 1.400, 0.690), (-0.300, 1.330, 0.785), (-0.305, 1.230, 0.772), (-0.300, 1.080, 0.765), (-0.150, 0.920, 0.775), (-0.130, 0.790, 0.845)],
        clips=[((-0.302, 1.150, 0.768), (0.030, 0.020, 0.026))])
    # klemens kutusundan ayağa inen kalın kablo (dönüşte serbest halka)
    run([(-0.100, 0.690, 0.900), (-0.105, 0.640, 0.880), (-0.120, 0.590, 0.780), (-0.080, 0.600, 0.620), (-0.050, 0.690, 0.510), (-0.040, 0.850, 0.445),
         (-0.040, 0.990, 0.420), (-0.040, COV0 + 0.004, 0.389)], r=0.0125)


def link_rod(g):
    """Sol muylu ucundaki koldan küçük el çarkına teleskop çubuk (çizimde eğik uzun kol)."""
    la, lb, info = strut(g, LINK_A, LINK_B, 0.0165, 0.0100, eye=0.0200, clear_a=0.022, clear_b=0.028, overlap=0.03, bands=1, n=14)
    print('CUBUK ' + ' '.join(f'{k}={v:.3f}' for k, v in info.items()))
    A, B = Vector(LINK_A), Vector(LINK_B)
    u = (B - A).normalized()
    with g.part(la):
        with g.lvl(1):
            q = A + u * (info['Lc'] - 0.045)
            cylp(g, q, q + u * 0.030, 0.0215, D, STEEL, n=6)


# ================================================================ beşik (muylu ekseninde)
CL = (0.095, 0.190, 0.062)    # sol silindir: x, y, r
CR = (-0.085, 0.247, 0.066)   # sağ silindir (daha yüksekte)


def pitch(g):
    with g.part('pitch'):
        counted(g, cradle)
        counted(g, cylinders)
        counted(g, slides)
        counted(g, elev_arc)


def cradle(g):
    """Kovan: arkada ince, önde bileziği yarıklı; muylu yanakları ve muylular; sol muylu ucunda kol, sağda yükseliş taksimatı."""
    lathe(g, (0, 0, 0), 'z', [(0.1365, -0.600), (0.150, -0.600), (0.152, -0.594), (0.152, 0.425), (0.156, 0.430), (0.160, 0.436), (0.160, 0.494),
                              (0.156, 0.500), (0.1365, 0.500), (0.1365, 0.44)], n=44)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'z', [(0.152, 0.190), (0.157, 0.193), (0.157, 0.215), (0.152, 0.218)], n=44)
    with g.lvl(2):
        for k in range(10):
            a = 2 * math.pi * k / 10
            box(g, (0.1602 * math.cos(a), 0.1602 * math.sin(a), 0.465), (0.0022, 0.030, 0.012), D, STEEL, M=Rz(a))
        lathe(g, (0, 0, 0), 'z', [(0.153, -0.310), (0.1575, -0.304), (0.153, -0.298)], n=44, pat=P_WELD)
    for s in (1, -1):
        boxr(g, *sorted((s * 0.100, s * 0.243)), -0.112, 0.112, -0.150, 0.150, bev=0.030, seg=2)
        lathe(g, (s * 0.240, 0, 0), (s, 0, 0), [(0.082, 0.0), (0.082, 0.010), (0.070, 0.014), (0.070, 0.112), (0.062, 0.118), (0.0, 0.118)], STEEL_C, STEEL, n=26)
        with g.lvl(1):
            # yanağı kovana bağlayan kaburgalar
            for dz in (-0.075, 0.075):
                pr = [(s * 0.100, 0.110), (s * 0.205, 0.110), (s * 0.135, 0.150), (s * 0.090, 0.140)]
                plate(g, pr, [], dz - 0.007, dz + 0.007, 'xy')
    # arka yan levhalar (çizim: silindirleri, kovanı ve kızakları bağlayan cıvatalı levha)
    for s in (1, -1):
        out = [(-0.165, -0.080), (-0.594, -0.080), (-0.594, 0.045), (-0.540, 0.120), (-0.300, 0.150), (-0.165, 0.150)]
        plate(g, out, [], *sorted((s * 0.140, s * 0.166)), 'zy', bev=0.004)
        with g.lvl(1):
            plate(Drop(g, (-s, 0, 0)), [(-0.330, -0.040), (-0.520, -0.040), (-0.520, 0.050), (-0.480, 0.095), (-0.330, 0.110)], [],
                  *sorted((s * 0.166, s * 0.174)), 'zy', bev=0.003)
        for dz, dy in ((-0.195, 0.125), (-0.290, 0.125), (-0.195, 0.010), (-0.270, 0.010), (-0.270, -0.055), (-0.420, -0.060), (-0.565, -0.055), (-0.565, 0.040)):
            if s > 0 and abs(dy + 0.055) < 0.01 and dz > -0.5:
                continue
            nut(g, (s * 0.166, dy, dz), (s, 0, 0), 0.019)
        for dz, dy in ((-0.350, 0.085), (-0.460, 0.075), (-0.350, -0.018), (-0.500, -0.018)):
            if s > 0 and dy < 0:
                continue
            rv(g, (s * 0.174, dy, dz), (s, 0, 0), 0.0085)
    # sol muylu ucu: kol (uçta teleskop çubuğun pimi), orta somun
    B = (LINK_B[2] - TZ, LINK_B[1] - TY)
    L = math.hypot(*B)
    a = math.degrees(math.atan2(B[1], B[0]))
    out = arc(0, 0, 0.044, a + 100, a + 260, 8) + arc(B[0], B[1], 0.021, a - 80, a + 80, 6)
    plate(g, out, [], 0.364, 0.378, 'zy', bev=0.003)
    cyl(g, (0.361, 0, 0), 0.046, 0.009, 'x', D, STEEL, n=20)
    lathe(g, (0.378, 0, 0), 'x', [(0.040, 0.0), (0.040, 0.010), (0.030, 0.014), (0.0, 0.014)], D, STEEL, n=20)
    cyl(g, (0.386, B[1], B[0]), 0.0085, 0.052, 'x', BRIGHT_C, BRIGHT, n=10)
    with g.lvl(2):
        _kit_hexnut(g, (0.392, 0, 0), (1, 0, 0), 0.034, col=D, cls=STEEL, washer=False)
        _kit_hexnut(g, (0.412, B[1], B[0]), (1, 0, 0), 0.016, col=D, cls=STEEL, washer=False)
        for k in (0.35, 0.62):
            rv(g, (0.378, B[1] * k, B[0] * k), (1, 0, 0), 0.008)
    # sağ muylu ucu: boyalı kapak, altı vida, ortada mil ucu (1941 sağ yan fotoğrafında uç koyu, kadran değil)
    lathe(g, (-0.3575, 0, 0), (-1, 0, 0), [(0.050, 0.0), (0.086, 0.0), (0.086, 0.010), (0.080, 0.013), (0.028, 0.013)], n=32)
    nut_ring(g, (-0.3705, 0, 0), (-1, 0, 0), 0.060, 6, 0.014)
    cyl(g, (-0.378, 0, 0), 0.030, 0.014, 'x', D, STEEL, n=16)
    g.oil.append((tuple(g.world((0.30, 0.0, 0.0))), 0.08))
    g.oil.append((tuple(g.world((0.0, -0.10, 0.50))), 0.10))


def cylinders(g):
    """Namlunun üstündeki iki silindir: solda geri tepme freni (alçakta), sağda yaylı geri getirici (yüksekte, arkasında cıvatalı
    kutu); önleri kubbe kapaklı, kovana iki eyerle bağlı; arka uçlar vidalı bileziklerle biter (ref 03 arkadan)."""
    x, y, r = CL
    lathe(g, (x, y, 0), 'z', [(0.0195, -0.606), (0.050, -0.606), (0.056, -0.602), (0.056, -0.586), (0.066, -0.584), (0.066, -0.566), (0.060, -0.562),
                              (0.060, -0.548), (r, -0.544), (r, 0.385), (r + 0.003, 0.388), (r + 0.003, 0.412), (r - 0.004, 0.420), (0.046, 0.434),
                              (0.024, 0.440), (0.0, 0.441)], n=32)
    x2, y2, r2 = CR
    lathe(g, (x2, y2, 0), 'z', [(r2, -0.330), (r2, 0.350), (r2 + 0.003, 0.353), (r2 + 0.003, 0.376), (r2 - 0.004, 0.384), (0.050, 0.398), (0.026, 0.404),
                                (0.0, 0.405)], n=32)
    # sağın arkası: cıvatalı kutu (üstte ve altta flanş), arkasında iki basamaklı vidalı kapak
    bx0, bx1 = x2 - 0.082, x2 + 0.082
    boxr(g, bx0, bx1, y2 - 0.078, y2 + 0.078, -0.618, -0.318, bev=0.012)
    boxr(g, bx0 - 0.022, bx1 + 0.022, y2 + 0.030, y2 + 0.054, -0.6205, -0.322, bev=0.004)
    for sx in (-1, 1):
        for dz in (-0.585, -0.515, -0.445, -0.360):
            hexnut(g, (x2 + sx * 0.093, y2 + 0.054, dz), UP, 0.019, washer=False)
            nut(g, (x2 + sx * 0.093, y2 + 0.030, dz), DOWN, 0.017)
    lathe(g, (x2, y2, 0), 'z', [(0.0225, -0.702), (0.034, -0.702), (0.038, -0.698), (0.038, -0.660), (0.0395, -0.656), (0.0395, -0.648), (0.055, -0.647),
                                (0.057, -0.644), (0.068, -0.640), (0.068, -0.626), (0.062, -0.622), (0.062, -0.616)], n=32)
    with g.lvl(1):
        lathe(g, (x2, y2, 0), 'z', [(0.0385, -0.694), (0.0385, -0.664)], D, STEEL, n=28, pat=P_THREAD)
        lathe(g, (x, y, 0), 'z', [(0.0605, -0.560), (0.0605, -0.550)], D, STEEL, n=28, pat=P_THREAD)
    # kutunun sağındaki küçük silindir (yağ deposu) ve kapağı
    lathe(g, (x2 - 0.108, y2 - 0.030, 0), 'z', [(0.0, -0.640), (0.022, -0.640), (0.026, -0.634), (0.026, -0.612), (0.031, -0.608), (0.031, -0.330),
                                                (0.026, -0.320), (0.0, -0.318)], n=18)
    # eyerler: kovandan silindirlere dökme köprü, silindirlerin çevresinde kelepçe
    for z0, z1 in ((0.235, 0.295), (-0.185, -0.125)):
        pr = [(0.128, 0.060), (0.165, 0.150), (0.160, 0.205), (0.095, 0.215), (0.010, 0.235), (-0.030, 0.275), (-0.120, 0.275), (-0.155, 0.225),
              (-0.150, 0.110), (-0.128, 0.060)]
        prism(g, pr, z0, z1, 'xy', bev=0.008)
        for (cx, cy, cr) in (CL, CR):
            lathe(g, (cx, cy, 0), 'z', [(cr, z0 + 0.006), (cr + 0.009, z0 + 0.009), (cr + 0.009, z1 - 0.009), (cr, z1 - 0.006)], n=32)
        zm = (z0 + z1) / 2
        for nx, ny, d in ((CL[0] + 0.049, CL[1] + 0.049, (0.7, 0.7, 0)), (CR[0] - 0.052, CR[1] + 0.052, (-0.7, 0.7, 0)), (CR[0] + 0.052, CR[1] + 0.052, (0.7, 0.7, 0))):
            hexnut(g, (nx, ny, zm), d, 0.021, washer=False)
    with g.lvl(1):
        # ön kapakların altıgen dolum tapaları, doldurma musluğu
        for (cx, cy, z) in ((CL[0], CL[1], 0.438), (CR[0], CR[1], 0.402)):
            cyl(g, (cx, cy, z + 0.009), 0.017, 0.022, 'z', STEEL_C, STEEL, n=6)
        cyl(g, (CL[0], CL[1] + CL[2] + 0.008, -0.40), 0.013, 0.022, 'y', BRASS_C, BRASS, n=6)
        cyl(g, (CR[0], CR[1] + CR[2] + 0.008, 0.10), 0.013, 0.022, 'y', BRASS_C, BRASS, n=6)
    tag1(g, (CR[0], CR[1] + 0.0785, -0.50), UP, (0, 0, -1), 0.095, 0.060)
    g.oil.append((tuple(g.world((CL[0], CL[1], -0.60))), 0.08))
    g.oil.append((tuple(g.world((CR[0], CR[1], -0.66))), 0.08))


def slides(g):
    """Kama halkasının iki yanında arkaya uzanan kızak lamaları, solda parlak kılavuz çubuk ve kapama yayının dış borusu (iç borusu
    kama kolunda, geri tepmede uzar)."""
    for s in (1, -1):
        boxr(g, *sorted((s * 0.184, s * 0.210)), -0.136, -0.083, -1.020, -0.080, bev=0.004)
        boxr(Drop(g, (s, 0, 0)), *sorted((s * 0.1815, s * 0.184)), -0.126, -0.093, -1.010, -0.610, BRIGHT_C, BRIGHT)
        with g.lvl(1):
            boxr(g, *sorted((s * 0.130, s * 0.2135)), -0.150, -0.070, -0.590, -0.540, bev=0.006)
            boxr(g, *sorted((s * 0.180, s * 0.218)), -0.144, -0.075, -1.034, -1.016, bev=0.003)
        for z in (-0.66, -0.76, -0.86, -0.96):
            nut(g, (s * 0.210, -0.110, z), (s, 0, 0), 0.015)
    # kılavuz çubuk ve gözü
    cylp(g, (0.200, 0.060, -0.560), (0.200, 0.060, -1.045), 0.0095, BRIGHT_C, BRIGHT, n=12)
    boxr(g, 0.147, 0.216, 0.040, 0.080, -0.592, -0.556, bev=0.006)
    with g.lvl(1):
        torus(g, (0.200, 0.060, -0.600), 'z', 0.0150, 0.006, None, PAINT, n=14, m=6)
    # kapama yayı borusu
    lathe(g, (0.2150, -0.045, 0), 'z', [(0.0, -0.170), (0.016, -0.170), (0.024, -0.178), (0.024, -0.590), (0.0265, -0.592), (0.0265, -0.606), (0.0160, -0.608)], n=18)
    with g.lvl(1):
        for z in (-0.24, -0.50):
            boxr(g, 0.147, 0.236, -0.072, -0.018, z - 0.012, z + 0.012, bev=0.004)
    g.oil.append((tuple(g.world((0.21, -0.11, -0.75))), 0.12))
    g.oil.append((tuple(g.world((-0.21, -0.11, -0.75))), 0.12))
    WEAR_SRC.append((tuple(g.world((0.20, 0.06, -1.0))), 0.05))


def elev_arc(g):
    """Yükseliş yayı (çizim: yarıçap 0,42 m, muylu merkezli): dişli kenar, üç hafifletme deliği, kovana inen göbek."""
    p0, p1 = 236.0, 341.0
    nt = 34
    step = (p1 - p0) / nt
    pts = []
    for k in range(nt):
        a = p0 + step * k
        for da, R in ((0.10, 0.4145), (0.30, 0.4265), (0.70, 0.4265), (0.90, 0.4145)):
            pts.append(at_phi(R, a + da * step))
    pts += [at_phi(0.17, 341.0), at_phi(0.105, 320.0), at_phi(0.105, 255.0), at_phi(0.17, 236.0)]
    holes = []
    for ph, hr in ((258.0, 0.046), (288.5, 0.050), (319.0, 0.046)):
        dz, dy = at_phi(0.275, ph)
        holes.append(circle(dz, dy, hr, 16))
    plate(g, pts, holes, 0.165, 0.193, 'zy')
    # kenar bandı: dişlerin dibinde kalın gövde
    band = [at_phi(0.402, p0 + (p1 - p0) * k / 24) for k in range(25)] + [at_phi(0.368, p1 - (p1 - p0) * k / 24) for k in range(25)]
    plate(Drop(g, (1, 0, 0)), band, [], 0.157, 0.1652, 'zy')
    with g.lvl(2):
        for ph in (244.0, 262.0, 280.0, 298.0, 316.0, 334.0):
            dz, dy = at_phi(0.385, ph)
            nut(g, (0.157, dy, dz), (-1, 0, 0), 0.014)
    g.oil.append((tuple(g.world((0.18,) + at_phi(0.42, 254)[::-1])), 0.14))


# ================================================================ geri tepen kısım (muylu ekseninde)
RX, RYB, RYT = 0.178, -0.190, 0.206    # kama halkasının yarı eni, altı, üstü
RZF, RZB = -0.650, -1.154              # önü ve arkası
WALL = -0.880                          # doldurma oyuğunun dibi (yatak ağzı)
U_CY = -0.027                          # oyuğun alt yarım dairesinin merkezi


def recoil(g):
    with g.part('recoil'):
        counted(g, breech_ring)
        counted(g, breech_gear)
        counted(g, barrel)
        counted(g, yoke)


R_TOP = 0.095                          # halkanın üst arka kenarının yuvarlaklığı (çizim, ref 03)


def u_hw(z):
    """Doldurma oyuğunun yarı eni: önde dar, arkaya doğru huni gibi açılır."""
    t = max(0.0, (-1.066 - z) / (-1.066 - RZB))
    return 0.0625 + 0.031 * t * t


def u_section(z, inset=0.0):
    """Üstü açık halka kesiti: (dış çizgi, iç çizgi). Dış: sağ üst iç köşeden dış yüzü dolanıp sol üst iç köşeye; iç: soldan inip
    yarım daireyle sağa çıkar."""
    d = min(R_TOP, max(0.0, (RZB + R_TOP) - z))
    top = RYT - (R_TOP - math.sqrt(R_TOP * R_TOP - d * d)) - inset
    hw, rc = u_hw(z), 0.034
    ax, bot = RX - inset, RYB + inset
    c = lambda cx, cy, a0, a1: [(cx + rc * math.cos(math.radians(a0 + (a1 - a0) * k / 4)), cy + rc * math.sin(math.radians(a0 + (a1 - a0) * k / 4)), z) for k in range(5)]  # noqa: E731
    out = ([(hw, top, z)] + c(ax - rc, top - rc, 90, 0) + c(ax - rc, bot + rc, 0, -90) + c(-ax + rc, bot + rc, -90, -180)
           + c(-ax + rc, top - rc, 180, 90) + [(-hw, top, z)])
    inn = [(-hw, top, z)] + [(hw * math.cos(math.radians(a)), U_CY + hw * math.sin(math.radians(a)), z) for a in range(180, 361, 15)] + [(hw, top, z)]
    return out, inn


def breech_ring(g):
    """Kama halkası (ref 03 arkadan): önü dolu blok; arkası üstten açık kama yuvası, arka kenara doğru genişleyen parlak ağızlı U
    oyuk, üst arka kenar geniş yuvarlak. Oyukta aşağı inmiş dik kama (üstü yarım daire kılavuzlu), arkasında fişek yatağının ağzı
    ve iki çıkarıcı tırnak."""
    rr = lambda z, i: [(x, y, z) for x, y in rrect(-RX + i, RYB + i, RX - i, RYT - i, 0.034, 4)]  # noqa: E731
    A, B, C = rr(RZF, 0.010), rr(RZF - 0.010, 0.0), rr(WALL, 0.0)
    radial = lambda c: (c.x, c.y, 0.0)  # noqa: E731
    strip(g, A, B, radial)
    strip(g, B, C, radial)
    ch = lambda r, z: [(r * math.cos(2 * math.pi * k / 28), r * math.sin(2 * math.pi * k / 28), z) for k in range(28)]  # noqa: E731
    cap(g, [A, ch(0.128, RZF)], (0, 0, 1))
    # arka: U kesitler
    angs = (10, 20, 30, 40, 50, 60, 70, 79)
    zs = [WALL, -1.000, RZB + R_TOP] + [RZB + R_TOP - R_TOP * math.sin(math.radians(a)) for a in angs] + [RZB]
    ins = [0.0] * (len(zs) - 4) + [0.0015, 0.004, 0.008, 0.014]
    secs = [u_section(z, i) for z, i in zip(zs, ins)]
    loft(g, [q[0] for q in secs], lambda c: (c.x, c.y, -0.02))
    into = lambda c: (-c.x, (U_CY - c.y) if c.y < U_CY else 0.0, -0.01)  # noqa: E731
    nlip = next(k for k, z in enumerate(zs) if z < -1.066) - 1
    loft(g, [q[1] for q in secs[:nlip + 1]], into, 0x565A5D, STEEL)
    loft(g, [q[1] for q in secs[nlip:]], into, BRIGHT_C, BRIGHT)
    o, i = secs[-1]
    cap(g, [o + i[1:-1]], (0, 0, -1))
    # oyuğun dibi ve yatak
    cap(g, [secs[0][1], ch(0.0575, WALL)], (0, 0, -1), 0x73787C, BRIGHT)
    strip(g, ch(0.0575, WALL), ch(0.0545, WALL + 0.012), lambda c: (-c.x, -c.y, -0.02), BRIGHT_C, BRIGHT)
    strip(g, ch(0.0545, WALL + 0.012), ch(0.0480, WALL + 0.260), lambda c: (-c.x, -c.y, 0), 0x3A3E41, STEEL)
    cap(g, [ch(0.0480, WALL + 0.260)], (0, 0, -1), 0x0C0D0E, STEEL)
    # kama: indirilmiş; üstü yarım daire oluklu
    w = 0.0610
    tr = [(0.0565 * math.cos(math.radians(a)), 0.0565 * math.sin(math.radians(a))) for a in range(-25, -156, -13)]
    low = [(w * math.cos(math.radians(a)), U_CY + w * math.sin(math.radians(a))) for a in range(180, 361, 15)]
    plate(Drop(g, (0, 0, 1)), [(w, -0.0239)] + tr + [(-w, -0.0239)] + low[1:-1], [], -1.004, WALL - 0.0005, 'xy', BRIGHT_C, BRIGHT, bev=0.002)
    with g.lvl(1):
        cyl(g, (0, -0.0725, -1.0055), 0.0090, 0.004, 'z', D, STEEL, n=12)
        for s in (1, -1):
            hexa(g, [(s * 0.0480, -0.016, WALL - 0.012), (s * 0.0615, -0.016, WALL - 0.012), (s * 0.0615, -0.016, WALL + 0.001), (s * 0.0480, -0.016, WALL + 0.001),
                     (s * 0.0510, 0.030, WALL - 0.008), (s * 0.0615, 0.030, WALL - 0.008), (s * 0.0615, 0.030, WALL + 0.001), (s * 0.0510, 0.030, WALL + 0.001)],
                 D, STEEL, bev=0.0015)
            # kama yuvasının kılavuz sırtları (üstten görünür)
            boxr(Drop(g, (s, 0, 0)), *sorted((s * 0.0560, s * 0.0628)), 0.010, RYT - 0.006, -1.022, -1.008, 0x6A6F73, STEEL)
    # arka yüzde altta iki cıvata, sağ altta tırnak; yanlarda künye ve kaldırma mapası
    for s in (1, -1):
        hexnut(g, (s * 0.112, -0.146, RZB), (0, 0, -1), 0.022, washer=False)
    with g.lvl(1):
        boxr(g, -RX - 0.012, -RX + 0.002, -0.165, -0.115, -1.130, -1.095, D, STEEL, bev=0.003)
        for s in (1, -1):
            torus(g, (s * (RX - 0.032), RYT + 0.018, -0.860), 'x', 0.018, 0.006, D, STEEL, n=16, m=6)
            cyl(g, (s * (RX - 0.032), RYT + 0.003, -0.860), 0.018, 0.006, 'y', D, STEEL, n=12)
    tag1(g, (RX + 0.0005, 0.140, -0.820), (1, 0, 0), UP, 0.115, 0.060)
    WEAR_SRC.append((tuple(g.world((0, -0.13, RZB))), 0.13))
    WEAR_SRC.append((tuple(g.world((0, 0.13, RZB + 0.03))), 0.10))
    g.oil.append((tuple(g.world((0.0, -0.10, -1.10))), 0.12))
    g.oil.append((tuple(g.world((0.18, -0.10, -0.80))), 0.10))
    RUST_SRC.append((tuple(g.world((0.112, -0.150, RZB))), 0.03, 0.05))


def breech_gear(g):
    """Kama kolu ve kapama yayının iç borusu solda (çizim: kol halkanın arkasında aşağı sarkar), sağda kamanın milinin ucu, çıkarıcı
    yayı kutusu ve emniyet mandalı; iki yanda kızak oluğunun üst dudağı."""
    # sol: mil göbeği, kol, yatay tutamak
    my, mz = -0.030, -1.040
    lathe(g, (RX, my, mz), 'x', [(0.040, 0.0), (0.040, 0.007), (0.029, 0.010), (0.029, 0.060), (0.024, 0.066), (0.0, 0.066)], D, STEEL, n=20)
    e = Vector((0, -0.262, 0.034))
    a, b = Vector((RX + 0.050, my, mz)), Vector((RX + 0.050, my, mz)) + e
    n_ = Vector((0, -e.z, e.y)).normalized()
    hexa(g, [a - n_ * 0.022 - Vector((0.007, 0, 0)), a + n_ * 0.022 - Vector((0.007, 0, 0)), a + n_ * 0.022 + Vector((0.007, 0, 0)), a - n_ * 0.022 + Vector((0.007, 0, 0)),
             b - n_ * 0.013 - Vector((0.007, 0, 0)), b + n_ * 0.013 - Vector((0.007, 0, 0)), b + n_ * 0.013 + Vector((0.007, 0, 0)), b - n_ * 0.013 + Vector((0.007, 0, 0))],
         D, STEEL, bev=0.003)
    cylp(g, b - Vector((0.010, 0, 0)), b + Vector((0.026, 0, 0)), 0.014, D, STEEL, n=12)
    cylp(g, b + Vector((0.022, 0, 0)), b + Vector((0.078, 0, 0)), 0.0125, WOOD_C, WOOD, n=12, r2=0.0145)
    WEAR_SRC.append((tuple(g.world(b + Vector((0.06, 0, 0)))), 0.07))
    # kapama yayı: iç boru ve çatal
    cylp(g, (0.2150, -0.045, -0.215), (0.2150, -0.045, -0.965), 0.0165, BRIGHT_C, BRIGHT, n=14)
    boxr(g, 0.2010, 0.2290, -0.058, -0.032, -1.000, -0.955, D, STEEL, bev=0.004)
    with g.lvl(1):
        cyl(g, (0.2150, -0.045, -0.985), 0.010, 0.042, 'x', BRIGHT_C, BRIGHT, n=10)
        hexa(g, [(0.205, -0.038, -0.980), (0.225, -0.038, -0.980), (0.225, -0.052, -0.980), (0.205, -0.052, -0.980),
                 (0.205, -0.012, -1.030), (0.225, -0.012, -1.030), (0.225, -0.040, -1.045), (0.205, -0.040, -1.045)], D, STEEL, bev=0.002)
    # sağ: mil ucu, yay kutusu, emniyet
    lathe(g, (-RX, my, mz), (-1, 0, 0), [(0.036, 0.0), (0.036, 0.007), (0.026, 0.010), (0.026, 0.020), (0.0, 0.020)], D, STEEL, n=18)
    boxr(g, -RX - 0.022, -RX + 0.001, -0.060, 0.078, -0.930, -0.700, bev=0.008)
    with g.lvl(1):
        cyl(g, (-RX - 0.026, 0.040, -0.755), 0.020, 0.012, 'x', D, STEEL, n=16)
        lever(g, (-RX - 0.026, 0.040, -0.755), (-RX - 0.030, 0.100, -0.720), 0.006, knob=0.010, col=D)
        lathe(g, (-RX - 0.022, -0.010, -0.870), (-1, 0, 0), [(0.030, 0.0), (0.030, 0.004), (0.0, 0.004)], n=18, lvl=2)
    for y in (-0.045, 0.062):
        for z in (-0.915, -0.715):
            nut(g, (-RX - 0.022, y, z), (-1, 0, 0), 0.013)
    for s in (1, -1):
        for y, z in ((0.120, -0.70), (0.120, -0.90), (0.120, -1.05)):
            hexnut(g, (s * RX, y, z), (s, 0, 0), 0.022, washer=False)
        # kızak oluğunun dudakları
        with g.lvl(1):
            boxr(Drop(g, (-s, 0, 0)), *sorted((s * RX, s * (RX + 0.014))), -0.070, -0.058, -1.08, -0.67, bev=0.002)
            boxr(Drop(g, (-s, 0, 0)), *sorted((s * RX, s * (RX + 0.014))), -0.162, -0.150, -1.08, -0.67, bev=0.002)


def barrel(g):
    """Namlu: yekpare; beşikte kalan gömlek (önü beşikten taşar, yağlı parlak), 0,725'ten 1,57'ye daralan gövde, ince uç, ağızda iki
    bilezik, pahlı ağız, 32 yivli iç."""
    lathe(g, (0, 0, 0), 'z', [(0.136, RZF - 0.002), (0.136, 0.500)], BRIGHT_C, BRIGHT, n=44)
    lathe(g, (0, 0, 0), 'z', [(0.136, 0.500), (0.136, 0.716), (0.131, 0.725)], n=44)
    with g.lvl(1):
        lathe(g, (0, 0, 0), 'z', [(0.1315, 0.725), (0.1330, 0.728), (0.1330, 0.740), (0.1300, 0.743)], BRIGHT_C, BRIGHT, n=44)
    lathe(g, (0, 0, 0), 'z', [(0.131, 0.725), (0.0830, 1.560)], n=40)
    lathe(g, (0, 0, 0), 'z', [(0.0830, 1.560), (0.0850, 1.562), (0.0850, 1.578), (0.0815, 1.582)], BRIGHT_C, BRIGHT, n=40)
    prof = [(0.0815, 1.580), (0.0755, 2.368), (0.0815, 2.372), (0.0815, 2.424), (0.0755, 2.428), (0.0745, 2.736), (0.0810, 2.740), (0.0810, 2.794),
            (0.0765, 2.798), (0.0760, 2.828), (0.0700, 2.840)]
    lathe(g, (0, 0, 0), 'z', prof, n=40)
    # ağız: düz yüz, iç pah, yivli iç (32 yiv, sağa dönüşlü)
    N = 32
    rot = 2 * math.pi / 2.64

    def star(z, r0=0.0440, r1=0.0454):
        out = []
        for k in range(N):
            a0 = 2 * math.pi * k / N + rot * (z - 2.84)
            for f, r in ((0.02, r1), (0.52, r1), (0.56, r0), (0.98, r0)):
                a = a0 + 2 * math.pi / N * f
                out.append((r * math.cos(a), r * math.sin(a), z))
        return out

    o = [(0.0700 * math.cos(2 * math.pi * k / 40), 0.0700 * math.sin(2 * math.pi * k / 40), 2.840) for k in range(40)]
    m = [(0.0490 * math.cos(2 * math.pi * k / (4 * N)), 0.0490 * math.sin(2 * math.pi * k / (4 * N)), 2.840) for k in range(4 * N)]
    cap(g, [o, m], (0, 0, 1), BRIGHT_C, BRIGHT)
    inward = lambda c: (-c.x, -c.y, 0.004)  # noqa: E731
    strip(g, m, star(2.832), inward, BRIGHT_C, BRIGHT)
    zs = [2.832, 2.76, 2.68, 2.60]
    for z0, z1 in zip(zs, zs[1:]):
        strip(g, star(z0), star(z1), lambda c: (-c.x, -c.y, 0), 0x3C4043, STEEL)
    cap(g, [star(2.60)], (0, 0, 1), 0x0B0C0D, STEEL)


def yoke(g):
    """Kama halkasının üst önünde basamaklı boyunduruk: solda fren kolu halkanın ön yüzüne girer, sağda geri getirici kolu yüksek
    kulaktan geçip büyük somunla biter (çizim ve ref 03 arkadan). Kollar parlak, geri tepmede silindirlerden çıkar."""
    pr = [(0.172, 0.150), (0.172, 0.232), (0.105, 0.236), (0.045, 0.236), (0.000, 0.300), (-0.030, 0.316), (-0.140, 0.316), (-0.170, 0.290), (-0.172, 0.150)]
    prism(g, pr, -0.752, -0.712, 'xy', bev=0.007)
    cylp(g, (CL[0], CL[1], RZF + 0.004), (CL[0], CL[1], -0.190), 0.0205, BRIGHT_C, BRIGHT, n=16)
    cylp(g, (CR[0], CR[1], -0.715), (CR[0], CR[1], -0.270), 0.0235, BRIGHT_C, BRIGHT, n=16)
    # büyük somun: iki basamak, kopilya; solda halkanın içine giren kolun kilit somunu
    lathe(g, (CR[0], CR[1], -0.752), (0, 0, -1), [(0.050, 0.0), (0.050, 0.010), (0.046, 0.014), (0.036, 0.0142)], D, STEEL, n=24)
    cyl(g, (CR[0], CR[1], -0.752 - 0.014 - 0.021), 0.044, 0.042, 'z', D, STEEL, n=8)
    lathe(g, (CR[0], CR[1], -0.752), (0, 0, -1), [(0.030, 0.056), (0.030, 0.074), (0.024, 0.082), (0.0, 0.082)], STEEL_C, STEEL, n=16)
    with g.lvl(1):
        cyl(g, (CL[0], CL[1], RZF + 0.010), 0.036, 0.022, 'z', D, STEEL, n=6)
        cyl(g, (CL[0], RYT + 0.036, -0.732), 0.016, 0.060, 'z', D, STEEL, n=12)
    with g.lvl(2):
        cylp(g, (CR[0] - 0.036, CR[1], -0.818), (CR[0] + 0.036, CR[1], -0.818), 0.004, BRIGHT_C, BRIGHT, n=6)
        for x in (0.150, 0.030, -0.020, -0.150):
            hexnut(g, (x, 0.170 + 0.045, -0.752), (0, 0, -1), 0.020, washer=False)
    g.oil.append((tuple(g.world((CL[0], CL[1], -0.63))), 0.07))

# ================================================================ boya
_SH8 = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def _dil(m):
    out = m.copy()
    for sh in _SH8:
        out |= np.roll(m, sh, (0, 1))
    return out


def _spread(src, A, B, region, iters):
    """src dokularının değerini region içindeki öbür dokulara halka halka, komşu ortalamasıyla yayar (aa120'den)."""
    A, B, ok = A.copy(), B.copy(), src.copy()
    todo = region & ~src
    for _ in range(iters):
        if not todo.any():
            break
        okf = ok.astype(np.float32)
        a1, a2 = A * okf, B * okf
        s1, s2, cnt = np.zeros_like(A), np.zeros_like(A), np.zeros_like(A)
        for sh in _SH8:
            s1 += np.roll(a1, sh, (0, 1))
            s2 += np.roll(a2, sh, (0, 1))
            cnt += np.roll(okf, sh, (0, 1))
        f = todo & (cnt > 0)
        A[f] = s1[f] / cnt[f]
        B[f] = s2[f] / cnt[f]
        ok |= f
        todo &= ~f
    return A, B, ok


def covered_texels(P, reach=0.30):
    """Yakında hiç görünmeyen dokular: normali boyunca ilk çarpılan yüz dışa bakıyorsa nokta başka bir katının içindedir, 2 mm'den
    yakınsa üstüne yapışık bir parça vardır (somun, kaynak, lama, kaburga altı). Aynı parça içinde aranır."""
    V, F, fpart, names = _GEO[0]
    vv = [Vector(v) for v in V]
    hid = np.zeros(P.cover.shape, bool)
    cand = P.cover & (P.AO < 0.60)
    for pi, pn in enumerate(names):
        if pn not in P.PID:
            continue
        ii = np.nonzero(cand & (P.pid == P.PID[pn]))
        if not len(ii[0]):
            continue
        tree = BVHTree.FromPolygons(vv, [f for f, q in zip(F, fpart) if q == pi])
        X = np.stack([P.x[ii], P.y[ii], P.z[ii]], 1).tolist()
        N = np.stack([P.nx[ii], P.ny[ii], P.nz[ii]], 1).tolist()
        out = np.zeros(len(X), bool)
        for k, (p, n) in enumerate(zip(X, N)):
            n = Vector(n)
            h = tree.ray_cast(Vector(p) + n * 0.0005, n, reach)
            if h[0] is not None and (h[3] < 0.0020 or h[1].dot(n) > 0.02):
                out[k] = True
        hid[ii] = out
    return hid


def unhide_ao(AO, AOS, cover, geo, k=4, iters=48):
    """Gizli dokunun ortam gölgesi (aa120, aa94): başka parçanın altında kalan yüz pişirmede kapkara çıkar; orta ve uzak görünüşte
    üstteki ince parça seyreltmede kaybolunca kara iz açığa çıkmasın diye gizli dokular parça yokmuş gibi doldurulur."""
    hid = cover & (geo | ((AOS < 0.06) & (AO < 0.12)))
    vis = cover & ~hid
    edge1 = hid & _dil(vis)
    near = hid.copy()
    for _ in range(k + 1):
        near = _dil(near) & cover
    far = cover & ~near
    An, Bn, okn = _spread(vis, AO, AOS, hid, iters)
    Af, Bf, okf = _spread(far, AO, AOS, cover, iters)
    inner = hid & ~edge1
    use_f = inner & okf
    use_n = hid & ~use_f & okn
    AO[use_f], AOS[use_f] = Af[use_f], Bf[use_f]
    AO[use_n], AOS[use_n] = An[use_n], Bn[use_n]
    # görünen dokuya komşu gizli doku: değme gölgesiyle açık değerin arası (dar parçanın altında kara çizgi kalmasın)
    e_ = use_n & edge1 & okf
    AO[e_], AOS[e_] = 0.55 * AO[e_] + 0.45 * Af[e_], 0.55 * AOS[e_] + 0.45 * Bf[e_]
    rest = hid & ~use_f & ~use_n
    AO[rest], AOS[rest] = 0.72, 0.85
    return int(hid.sum()), int(use_f.sum()), int(use_n.sum()), int(rest.sum())


def _el(cx, cy, rx, ry_, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry_ * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# fırçayla yazılmış rakamlar (birim kutuda kırık çizgiler)
_DIGIT = {
    '0': [_el(0.5, 0.5, 0.42, 0.5, 90, 450, 24)],
    '1': [[(0.22, 0.78), (0.55, 1.0), (0.55, 0.0)]],
    '2': [_el(0.48, 0.70, 0.40, 0.30, 170, -35, 14) + [(0.06, 0.0), (0.94, 0.0)]],
    '3': [_el(0.45, 0.745, 0.38, 0.255, 155, -85, 12) + _el(0.45, 0.255, 0.43, 0.255, 85, -155, 12)],
    '4': [[(0.70, 0.0), (0.70, 1.0), (0.04, 0.28), (0.98, 0.28)]],
    '5': [[(0.86, 1.0), (0.22, 1.0), (0.14, 0.56)] + _el(0.45, 0.32, 0.43, 0.32, 118, -150, 16)],
    '6': [[(0.78, 0.98), (0.42, 0.80), (0.16, 0.50), (0.08, 0.30)], _el(0.48, 0.29, 0.40, 0.29, 0, 360, 20)],
    '8': [_el(0.5, 0.755, 0.34, 0.245, 0, 360, 18), _el(0.5, 0.265, 0.42, 0.265, 0, 360, 20)],
}


def bearing_scale(P, C, ss):
    """Koninin üstünde beyaz yön taksimatı (ref 03 arkadan okunur: "16 20 24", her sayının üstünde kısa çizgi; dört yüz binde
    22,5 derece): 0'dan 60'a dörder. Sayılar dışarıdan bakana göre sağa doğru artar."""
    x, y, z = P.x, P.y, P.z
    m = P.cover & (P.pid == P.PID.get('base', -9)) & (P.cls == P.K.DIAL) & (y > SC0 - 0.004) & (y < SC1 + 0.004) & (np.hypot(x, z) < 0.40)
    P.cls[m] = P.K.PAINT
    ii = np.nonzero(m)
    if not len(ii[0]):
        return C
    X, Y, Z = x[ii], y[ii], z[ii]
    r = np.hypot(X, Z)
    th = np.degrees(np.arctan2(X, Z)) % 360.0
    k = np.round(th / 22.5).astype(int)
    u = np.radians(th - 22.5 * k) * r
    k = k % 16
    d = np.full(X.shape, 1.0, np.float32)
    H_, W_, GAP, Y0 = 0.050, 0.029, 0.009, 0.620
    for lab in range(16):
        s = np.nonzero(k == lab)[0]
        if not len(s):
            continue
        txt = str(lab * 4)
        tot = len(txt) * W_ + (len(txt) - 1) * GAP
        for ci, ch in enumerate(txt):
            ox = -tot / 2 + ci * (W_ + GAP)
            jy = 0.0012 * math.sin(lab * 5.1 + ci * 2.3)
            px, py = u[s], Y[s] - Y0 - jy
            for run in _DIGIT[ch]:
                for (ax, ay), (bx, by) in zip(run, run[1:]):
                    ax_, ay_, bx_, by_ = ox + ax * W_, ay * H_, ox + bx * W_, by * H_
                    ex, ey = bx_ - ax_, by_ - ay_
                    t = np.clip(((px - ax_) * ex + (py - ay_) * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
                    d[s] = np.minimum(d[s], np.hypot(px - ax_ - t * ex, py - ay_ - t * ey))
    tick = np.maximum(np.abs(u) - 0.0002, np.abs(Y - 0.6985) - 0.0125)
    d = np.minimum(d, np.maximum(tick, 0))
    wob = 0.0007 * (P.fbm(X * 160, Y * 160, Z * 160, 2) - 0.5)
    ink = np.clip((0.0034 + wob - d) / 0.0012, 0, 1)
    worn = P.fbm(X * 55 + 3, Y * 55, Z * 55 + 8, 3)
    ink = ink * np.clip((0.70 - worn) / 0.10, 0.15, 1) * 0.94
    col = P.lin_hex(0xDEDACB) * (0.90 + 0.16 * P.fbm(X * 300, Y * 20, Z * 300, 2))[..., None]
    C[ii] = C[ii] * (1 - ink[..., None]) + col * ink[..., None]
    P.H[ii] += 0.00018 * ink
    return C


def wood_grain(P, C):
    """Ahşap: çalıştırıcının x yönlü damarı ve 12 cm'lik ek çizgisi geri alınır (kalaslarım çoğunlukla z boyunca ya da döndürülmüş
    sandıklarda); damar her kalasın kendi boyunca çizilir. Basamak kalaslarında kalas başına ton, ortada ayak aşınması, çivi pası."""
    K_, fbm, mix, lin = P.K, P.fbm, P.mix, P.lin_hex
    x, y, z, nx, ny, nz = P.x, P.y, P.z, P.nx, P.ny, P.nz
    wood = P.cover & (P.cls == K_.WOOD)
    hl = np.sqrt(nx * nx + nz * nz) + 1e-6
    al0 = np.where(np.abs(ny) < 0.6, (-nz * x + nx * z) / hl, x)
    ac0 = np.where(np.abs(ny) < 0.6, y, z)
    g0 = fbm(al0 * 0.9 + 2.0, ac0 * 34, (x + z) * 0.2, 3)
    gap0 = np.mod(ac0, 0.12) < 0.006
    C = np.where(wood[..., None], C / ((0.7 + 0.5 * g0) * (1 - 0.5 * gap0))[..., None], C)
    P.H = P.H + 0.003 * gap0 * wood
    # yerel eksenler: (maske, boyuna, enine, derinlik, kalas eni, kalas no kayması)
    ID_Y, ID_B = P.PID.get('yaw', -9), P.PID.get('base', -9)
    fr = [(wood & (P.pid == ID_Y), z, np.where(np.abs(ny) > 0.6, x, y), np.where(np.abs(ny) > 0.6, y, x), 0.0, 0.0)]

    def local(cx, cz, ang):
        a = math.radians(ang)
        dx, dz = x - cx, z - cz
        return dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)

    wb = wood & (P.pid == ID_B)
    lx, lz = local(1.62, -2.70, -31.0)
    rk = wb & (np.abs(lx) < 0.95) & (lz > -0.6) & (lz < 0.25)
    post = rk & (y > 0.19) & ((np.abs(np.abs(lx) - 0.81) < 0.035) | (np.abs(lx) < 0.035))
    fr.append((rk & ~post, lx, y + lz, lz, 0.0, 3.0))
    fr.append((post, y, lx * 1.0 + lz * 0.6, lz, 0.0, 5.0))
    for q, (cx, cy, cz, a, top) in enumerate(BOXES):
        lx, lz = local(cx, cz, a)
        bm_ = wb & ~rk & (np.abs(lx) < 0.56) & (np.abs(lz) < 0.175) & (y > cy - 0.01) & (y < cy + top)
        endf = np.abs(nx * math.cos(math.radians(a)) - nz * math.sin(math.radians(a))) > 0.7
        al = np.where(endf, lz, lx)
        ac = np.where(np.abs(ny) > 0.6, lz + 0.15, y - cy)
        fr.append((bm_, al, ac, ac * 0 + q, 0.10 if top > 0.18 else 0.0, 11.0 * q))
    out = C.copy()
    for (m, al, ac, dp, bw, off) in fr:
        if not m.any():
            continue
        i_ = np.nonzero(m)
        a_, c_, d_ = al[i_], ac[i_], dp[i_]
        warp = 0.010 * (fbm(a_ * 1.7 + off, c_ * 6, d_ * 6, 2) - 0.5)
        gr = fbm(a_ * 1.1 + off, (c_ + warp) * 46, d_ * 9 + off, 3)
        fineg = fbm(a_ * 4.0 + off, (c_ + warp) * 210, d_ * 30, 2)
        f_ = (0.66 + 0.44 * gr) * (0.86 + 0.28 * fineg)
        col = C[i_] * f_[..., None]
        crack = np.clip((fbm(a_ * 1.3 + 7 + off, (c_ + warp) * 120, d_ * 12, 2) - 0.70) / 0.05, 0, 1) * 0.55
        col = col * (1 - crack[..., None])
        P.H[i_] += 0.0005 * (gr - 0.5) - 0.0010 * crack
        if bw:
            t = np.mod(c_, bw)
            gp = (t < 0.0045) | (t > bw - 0.0015)
            plank = np.floor(c_ / bw)
            ton = 0.90 + 0.22 * np.mod(np.sin(plank * 12.9 + off * 3.7) * 43.7, 1.0)
            col = np.where(gp[..., None], col * 0.35, col * ton[..., None])
            P.H[i_] -= 0.0025 * gp
        out[i_] = col
    C = out
    # basamaklar: kalas başına ton, ayak aşınması, çamurlu izler, çivi pası
    dk = wood & (P.pid == ID_Y) & (y > DECK0) & (y < DECK1 + 0.01)
    ax = np.abs(x)
    wd = (DX1 - DX0) / 5
    side = dk & (z > DZ0 - 0.003)
    kno = np.where(side, np.floor((ax - DX0) / wd) + np.where(x > 0, 0, 7), 20 + np.floor((x - 0.42) / 0.157))
    ton = np.mod(np.sin(kno * 12.9898 + 4.1) * 437.58, 1.0)
    C = np.where(dk[..., None], C * (0.86 + 0.26 * ton)[..., None] * np.stack([1 + 0.05 * (ton - 0.5), np.ones_like(ton), 1 - 0.08 * (ton - 0.5)], -1), C)
    topd = dk & (ny > 0.8)
    foot = np.zeros_like(y)
    for (fx, fz, rr_, a) in ((0.95, -0.95, 0.42, 1.0), (0.98, -0.30, 0.40, 0.9), (-0.98, -0.20, 0.42, 0.9), (0.95, 0.35, 0.34, 0.6), (-0.95, 0.40, 0.34, 0.6)):
        foot = np.maximum(foot, a * np.clip(1 - np.hypot(x - fx, (z - fz) * 0.8) / rr_, 0, 1))
    fw = foot ** 0.7 * topd * (0.45 + 0.55 * fbm(x * 9 + 3, y, z * 5 + 1, 3))
    C = mix(C, C * 1.32 + 0.012, np.clip(fw * 0.8, 0, 0.75))
    scuff = topd * np.clip((fbm(x * 16 + 5, 0 * y, z * 11 + 2, 3) - 0.56) / 0.10, 0, 1) * np.clip(foot * 1.6 + 0.25, 0, 1)
    C = mix(C, lin(0x4E4335), np.clip(scuff * 0.42, 0, 0.42))
    nail = np.zeros_like(y)
    for s in (1, -1):
        for zc in (DZ0 + 0.07, 0.10, DZ1 - 0.07):
            for k in range(5):
                xc = s * (DX0 + (k + 0.5) * wd)
                nail = np.maximum(nail, np.clip(1 - np.hypot((x - xc) * 1.0, (z - zc) * 0.28) / 0.022, 0, 1))
    C = mix(C, lin(0x4A3626), np.clip(nail * 0.75, 0, 0.7) * topd)
    return C


def concrete_cracks(x, y, z, conc):
    """Yuvanın betonunda birkaç kılcal çatlak: harç yatağından kenara doğru, hafif gezinen ve bazen çatallanan çizgiler; kenarda
    dik yüzden aşağı iner. Tohumlu; 0–1 örtü döner."""
    rnd = random.Random(8813)
    segs = []

    def walk_(a, r, r1, w, dep):
        t = math.radians(a)
        p, h = (r * math.sin(t), r * math.cos(t)), t
        while r < r1:
            L = rnd.uniform(0.045, 0.085)
            h += rnd.uniform(-0.42, 0.42)
            h += 0.35 * (math.atan2(p[0], p[1]) - h)
            q = (p[0] + L * math.sin(h), p[1] + L * math.cos(h))
            w1 = w * rnd.uniform(0.90, 1.0)
            segs.append((p, q, w, w1))
            if dep and rnd.random() < 0.16:
                walk_(math.degrees(math.atan2(q[0], q[1])) + rnd.choice((-5, 5)), math.hypot(*q), min(r1, math.hypot(*q) + rnd.uniform(0.18, 0.40)), w1 * 0.7, 0)
            p, w = q, w1
            r = math.hypot(*p)

    for a, r0, r1 in ((24, 0.92, 2.05), (71, 1.30, 2.05), (148, 0.90, 1.70), (171, 1.38, 2.05), (223, 0.92, 2.05), (262, 1.20, 2.05), (318, 0.95, 1.62)):
        walk_(a, r0, r1, 1.0, 1)
    ii = np.nonzero(conc)
    X, Z = x[ii], z[ii]
    out = np.zeros(X.shape, np.float32)
    for (ax, az), (bx, bz), w0, w1 in segs:
        near = np.nonzero((X > min(ax, bx) - 0.02) & (X < max(ax, bx) + 0.02) & (Z > min(az, bz) - 0.02) & (Z < max(az, bz) + 0.02))[0]
        if not len(near):
            continue
        ex, ez = bx - ax, bz - az
        t = np.clip(((X[near] - ax) * ex + (Z[near] - az) * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.hypot(X[near] - ax - t * ex, Z[near] - az - t * ez)
        w = w0 + (w1 - w0) * t
        out[near] = np.maximum(out[near], np.clip((0.0068 - d) / 0.0050, 0, 1) * (0.35 + 0.65 * w))
    res = np.zeros(x.shape, np.float32)
    res[ii] = out
    return res


def paint(P):
    print('ayrilan kose:', split_meshes())
    print('gizli doku (unhide_ao):', unhide_ao(P.AO, P.AOS, P.cover, covered_texels(P)))
    lin, fbm, mix = P.lin_hex, P.fbm, P.mix
    Kc = P.K
    C = P.C
    x, y, z = P.x, P.y, P.z
    cov, pid, cls = P.cover, P.pid, P.cls
    ID_B, ID_Y = P.PID.get('base', -9), P.PID.get('yaw', -9)
    ID_P, ID_R = P.PID.get('pitch', -9), P.PID.get('recoil', -9)

    def ss(a, b, t):
        t = np.clip((t - a) / (b - a), 0, 1)
        return t * t * (3 - 2 * t)

    base = cov & (pid == ID_B)
    band = base & (cls == Kc.DIAL)      # taksimat kuşağı: önce boya sayılır, rakamlar en son çizilir
    ring = base & (cls == Kc.PAINT) & (y > SC0 - 0.002) & (y < SC1 + 0.002) & (np.abs(np.hypot(x, z) - np.interp(y, [SC0, SC1], [cone_r(SC0), cone_r(SC1)])) < 0.004)
    PAINTc = cov & ((cls == Kc.PAINT) | band)
    fine = fbm(x * 22 + 1.3, y * 22 + 7.1, z * 22 + 2.9, 2)
    F1 = fbm(x * 0.8 + 3.1, y * 1.1 + 1.7, z * 0.8 + 8.2, 3)
    ammo = cov & ((cls == Kc.BRASS) | (cls == Kc.COPPER) | (np.abs(C - lin(PROJ)).max(-1) < 0.02) | (np.abs(C - lin(FUZE)).max(-1) < 0.02)) & (base)
    khaki = PAINTc & ~ammo
    C0, GL0, H0 = C.copy(), P.GL.copy(), P.H.copy()

    # ---- ahşap (kalas boyunca damar), sonra boyanın üstüne ortak toz ve çamur gelir
    C = wood_grain(P, C)

    # ---- haki kahve boya: püskürtme ton farkı, fırçayla sürülmüş rötuş lekeleri (biraz koyu ve yeşile kaçan), güneşte solan üstler
    tone = (0.92 + 0.13 * F1 + 0.05 * (P.n2 - 0.5))[..., None]
    C = np.where(khaki[..., None], C * tone, C)
    pn = fbm(x * 1.6 + 11, y * 1.6 + 3, z * 1.6 + 5, 2)
    patch = ss(0.62, 0.67, pn) * khaki
    brush = 0.88 + 0.24 * fbm(x * 4 + 1, y * 46 + 2, z * 4 + 7, 2)
    C = mix(C, lin(0x6A6040) * brush[..., None], patch * 0.62)
    P.GL = P.GL * (1 - 0.35 * patch) + 0.03 * patch
    pn2 = fbm(x * 1.2 + 31, y * 1.9 + 13, z * 1.2 + 25, 2)
    C = mix(C, lin(0x94835C), 0.35 * ss(0.60, 0.68, pn2) * khaki)
    sun = ss(0.30, 0.95, P.ny) * khaki * (0.7 + 0.6 * F1)
    C = mix(C, lin(0x9E8F6D), 0.16 * sun)

    # köşe diplerinde boyanın altından terleyen pas buğusu ve is: ton geçişi yumuşak
    nook = np.clip((0.86 - P.AOS) / 0.45, 0, 1) * khaki
    warm = nook * ss(0.42, 0.66, fbm(x * 6 + 17, y * 4 + 5, z * 6 + 9, 3))
    C = mix(C, lin(0x6E4C2B), np.clip(warm * 0.55, 0, 0.42))
    low_ = khaki * ss(-0.15, -0.85, P.ny)
    C = mix(C, lin(0x5E5338), 0.28 * low_)

    # ---- toz: tabanda kalın, basamak altı ve kovanlarda ince
    up = ss(0.55, 0.95, P.ny) * cov * ~ammo
    dn = (0.25 + 0.75 * fbm(x * 5 + 2, y * 5, z * 5 + 4, 3)) * up
    C = mix(C, lin(DUST), np.clip(dn * np.where(base, 0.30, 0.16) * (cls != Kc.CONCRETE), 0, 0.5))
    gnd = ss(0.75, 0.10, y) * base * khaki * (0.4 + 0.6 * fbm(x * 3 + 5, y * 3, z * 3 + 1, 3))
    C = mix(C, lin(DUST), np.clip(gnd * 0.32, 0, 0.32))

    # ---- beton yuva: döküm lekeleri, ince çatlaklar, topun arkasında çiğnenmiş ve yağlı koyu bölge, kenarda toprak ve nem
    conc = base & (cls == Kc.CONCRETE)
    rr = np.hypot(x, z)
    blot = fbm(x * 2.2 + 4, 0 * y, z * 2.2 + 9, 4)
    C = np.where(conc[..., None], C * (0.80 + 0.42 * blot)[..., None], C)
    agg = fbm(x * 95, y * 95, z * 95, 2)
    C = np.where((conc & (agg > 0.70))[..., None], C * 1.16, C)
    C = np.where((conc & (agg < 0.27))[..., None], C * 0.76, C)
    P.H = P.H + 0.0006 * conc * (agg - 0.5)
    walk = np.maximum.reduce([np.clip(1 - np.hypot((x - 0.35) * 0.85, z + 1.45) / 0.85, 0, 1), np.clip(1 - np.hypot(x + 0.95, z + 0.95) / 0.7, 0, 1) * 0.9,
                              np.clip(1 - np.abs(rr - 1.62) / 0.30, 0, 1) * 0.45])
    wk = conc * ss(0.0, 0.8, walk) * (0.35 + 0.65 * fbm(x * 6 + 1, 0 * y, z * 6 + 3, 3))
    C = mix(C, lin(0x6A5F4E), np.clip(wk * 0.55, 0, 0.5))
    crk = conc * concrete_cracks(x, y, z, conc) * (0.55 + 0.45 * ss(0.30, 0.55, fine))
    C = C * (1 - 0.62 * crk)[..., None]
    P.H = P.H - 0.0016 * crk
    rim_ = conc * ss(1.60, 1.99, rr + 0.12 * (blot - 0.5)) * (0.35 + 0.65 * fbm(x * 7, y * 7, z * 7 + 4, 3))
    C = mix(C, lin(0x6B5C47), np.clip(rim_ * 0.75, 0, 0.7))
    damp = conc * ss(0.095, 0.0, y + 0.03 * (blot - 0.5))
    C = mix(C, lin(0x4A3F31), np.clip(damp * 0.8, 0, 0.8))
    # harç yatağının çevresinde levhadan süzülen pas
    seep = conc * np.clip(1 - np.abs(rr - 0.80) / 0.16, 0, 1) * ss(0.44, 0.66, fbm(x * 8 + 2, 0 * y, z * 8 + 5, 3))
    C = mix(C, lin(0x6E4A2C), np.clip(seep * 0.5, 0, 0.45))

    # ---- taban levhası: ankraj somunlarının dibinde pas halkası, levhada ince yayılma
    for k in range(12):
        t = ry(30.0 * k)
        d_ = np.hypot(x - t.x * 0.66, z - t.z * 0.66)
        hal = khaki * base * (y < P0 + 0.075) * np.clip(1 - np.abs(d_ - 0.045) / 0.040, 0, 1) * ss(0.35, 0.60, fbm(x * 26, y * 26, z * 26 + k, 3))
        C = mix(C, lin(0x5E3A20), np.clip(hal * 0.75, 0, 0.65))

    # ---- yerdeki takım: sandık, raf ve örtünün dibinde nem ve toprak
    mudN = fbm(x * 6 + 1, y * 6 + 3, z * 6 + 5, 3)
    ground = base & (rr > 2.02) & ~ammo
    low = ground * ss(0.09 + 0.07 * (mudN - 0.5), 0.0, y)
    C = mix(C, mix(lin(0x5A4A38), lin(0x40352A), ss(0.05, 0.0, y)[..., None]), np.clip(low * 0.75, 0, 0.8))
    P.GL = P.GL * (1 - 0.5 * np.clip(low, 0, 1))
    cv = base & (cls == Kc.CANVAS)
    C = mix(C, lin(0x8E8768), 0.35 * cv * ss(0.45, 0.70, fbm(x * 3 + 8, y * 3, z * 3 + 2, 3)))

    # ---- cephane: ince toz; boş kovanın ağzında barut isi
    adust = (0.04 + 0.10 * fbm(x * 7 + 3, y * 7, z * 7 + 1, 3)) * (0.4 + 0.6 * ss(0.2, 0.9, P.ny))
    tarn = 0.86 + 0.24 * fbm(x * 4 + 9, y * 4 + 2, z * 4 + 6, 3)
    Ca = np.where((cls == Kc.BRASS)[..., None], C0 * tarn[..., None], C0)
    Ca = mix(Ca, lin(DUST), adust)
    sootc = np.zeros_like(y)
    for (mx, my, mz_) in CASE_MOUTHS:
        d_ = np.sqrt((x - mx) ** 2 + (y - my) ** 2 + (z - mz_) ** 2)
        sootc = np.maximum(sootc, np.clip(1 - d_ / 0.16, 0, 1))
    sootc = sootc * (cls == Kc.BRASS) * (0.65 + 0.35 * fine)
    Ca = mix(Ca, lin(0x2A251D), np.clip(sootc ** 1.3 * 0.85, 0, 0.85))
    C = np.where(ammo[..., None], Ca, C)
    P.GL = np.where(ammo, GL0 * (1 - 0.5 * sootc) * (0.8 + 0.2 * tarn), P.GL)
    P.H = np.where(ammo, H0, P.H)

    # ---- el ve ayak değen yerler: boya parlamış, ortası astara ve çeliğe inmiş
    for (pc, rad) in WEAR_SRC:
        d_ = np.sqrt((x - pc[0]) ** 2 + (y - pc[1]) ** 2 + (z - pc[2]) ** 2)
        w_ = np.clip(1 - d_ / rad, 0, 1) * (0.50 + 0.55 * P.hi) * khaki
        C = mix(C, mix(lin(PRIMER), lin(0x7C7F80), ss(0.45, 0.80, w_)[..., None]), np.clip(ss(0.25, 0.75, w_) * 0.85, 0, 0.8))
        P.GL = P.GL + 0.22 * w_
    # ayak levhaları: baklava tepeleri parlak
    tr = cov & (pid == ID_Y) & (P.pat == Kc.P_TREAD) & (P.ny > 0.5)
    worn = tr & (P.hi > 0.50) & (fbm(x * 14, y * 14, z * 14 + 3, 2) > 0.38)
    C = np.where(worn[..., None], lin(0x7C7F80) * (0.75 + 0.35 * P.hi[..., None]), C)
    cls[worn] = Kc.BRIGHT

    # ---- halka örtüsünün altından boyuna sızan yatak gresi; muylularda gres
    th = np.arctan2(x, z)
    run = fbm(np.cos(th) * 7 + 3, 0 * y, np.sin(th) * 7 + 5, 3)
    L_ = 0.05 + 0.30 * np.clip((run - 0.45) / 0.3, 0, 1)
    gr = base & khaki & (rr < 0.40) & (y > 0.74) & (y < COV0 + 0.01)
    ga = gr * np.clip(1 - (COV0 - y) / L_, 0, 1) ** 0.8 * ss(0.40, 0.55, run)
    C = mix(C, lin(0x2E271C), np.clip(ga * 0.62, 0, 0.6))
    P.GL = P.GL + 0.18 * ga

    # ---- yükseliş yayı ve pinyon: dişler çelik, koyu gres; gres gövdeye sıvanmış, toz tutmuş
    rT = np.hypot(y - TY, z - TZ)
    onarc = cov & (pid == ID_P) & (x > 0.150) & (x < 0.200) & (rT > 0.33) & (y < TY - 0.10)
    teeth = onarc & (rT > 0.408)
    C = np.where(teeth[..., None], lin(0x5A5C5A) * (0.7 + 0.5 * P.hi[..., None]), C)
    cls[teeth] = Kc.STEEL
    sa_ = onarc * ss(0.355, 0.412, rT) * (0.40 + 0.60 * ss(0.3, 0.7, fbm(x * 40, y * 11 + 2, z * 11 + 5, 2)))
    C = mix(C, mix(lin(0x231F18), lin(0x5A5040), (0.5 * ss(0.5, 0.8, fine))[..., None]), np.clip(sa_ * 0.80, 0, 0.8))
    P.GL = P.GL + 0.30 * sa_
    pin = cov & (pid == ID_Y) & (np.hypot(y - PIN[0], z - PIN[1]) < 0.085) & (x > 0.15) & (x < 0.206)
    C = np.where(pin[..., None], mix(C, lin(0x231F18), 0.45 + 0.3 * fine[..., None]), C)

    # ---- kama: yataktaki parlak yüzler boyuna çizikli, oyuğun dibinde fişeğin bıraktığı pirinç izi, köşelerde barut kiri
    bz = z - TZ
    slot = cov & (pid == ID_R) & (cls == Kc.BRIGHT) & (bz < WALL + 0.02) & (np.abs(x) < 0.12)
    scr = fbm(x * 230 + 1, y * 230 + 5, z * 6 + 2, 2)
    C = np.where(slot[..., None], C * (0.72 + 0.45 * scr[..., None]), C)
    rub = slot * np.clip(1 - np.hypot(x / 0.055, (y - (TY + U_CY - 0.055)) / 0.045), 0, 1) * (0.4 + 0.6 * scr)
    C = mix(C, lin(0xA8884A), np.clip(rub * 0.75, 0, 0.6))
    pow_ = cov * (pid == ID_R) * (np.abs(x) < 0.12) * np.clip(1 - np.abs(bz - WALL) / 0.10, 0, 1) * (bz < WALL + 0.02) * (0.4 + 0.6 * fine)
    C = mix(C, lin(0x1F1C17), np.clip(pow_ * 0.45, 0, 0.45))
    # kızak lamaları: iç yüzde gres, üst yüzde toz tutmuş yağ
    sl = cov & (pid == ID_P) & (np.abs(np.abs(x) - 0.197) < 0.022) & (y > TY - 0.140) & (y < TY - 0.080) & (bz < -0.60)
    sg = sl * (0.35 + 0.65 * fbm(x * 9, y * 9, z * 14 + 2, 3)) * ss(0.2, 0.9, P.ny)
    C = mix(C, lin(0x3A3225), np.clip(sg * 0.6, 0, 0.55))
    P.GL = P.GL + 0.25 * sg

    # ---- namlu gömleğinin beşikten çıkan bölümü: geri tepmede kovana girip çıkar, boyuna sürtünme izleri ve yağ filmi
    rb = np.hypot(x, y - TY)
    jk = cov & (pid == ID_R) & khaki & (bz > 0.48) & (bz < 0.73) & (rb > 0.12)
    an = np.arctan2(y - TY, x)
    st = fbm(np.cos(an) * 62, np.sin(an) * 62, z * 1.1 + 3, 2)
    ln = fbm(np.cos(an) * 9 + 4, np.sin(an) * 9, z * 2.0 + 1, 2)
    jl = ss(0.80, 0.50, bz + 0.25 * (st - 0.5)) * (0.35 + 0.65 * ln)
    C = mix(C, lin(0x4A4230), 0.30 * jk * ss(0.35, 0.65, ln))
    C = mix(C, lin(0x9A8D6A), np.clip(jk * ss(0.50, 0.68, st) * jl * 0.55, 0, 0.45))
    C = mix(C, lin(0x74787A), np.clip(jk * ss(0.66, 0.76, st) * jl * 0.80, 0, 0.55))
    P.GL = P.GL + 0.22 * jk

    # ---- namlu ağzı: is yelpazesi geriye azalır; ısınan uçta boya kahveye döner
    mz = TZ + TIP[2]
    fan = cov & (pid == ID_R) & (z > mz - 0.95)
    k_ = np.clip(1 - (mz - z) / 0.95, 0, 1) ** 1.6 * (0.45 + 0.55 * fbm(x * 18, (y - TY) * 18, z * 3, 3))
    soot = fan * np.maximum(k_ * 0.8, ss(mz - 0.13, mz - 0.03, z) * 0.75)
    C = mix(C, lin(0x1D1A16), np.clip(soot * 0.75, 0, 0.75))
    P.GL = P.GL * (1 - 0.6 * soot)
    heat = cov & (pid == ID_R) & khaki
    C = mix(C, lin(0x5C482E), 0.22 * heat * ss(TZ + 1.7, mz - 0.4, z) * (0.6 + 0.6 * F1))

    # ---- pas akıntıları: dik yüzlerde aşağı, kaynağında koyu, ucunda soluk
    vert = khaki & (np.abs(P.ny) < 0.55)
    for (pc, wdt, L) in RUST_SRC:
        dy = pc[1] - y
        hx = np.hypot(x - pc[0], z - pc[2])
        st = fbm(x * 30 + pc[0] * 7, y * 3, z * 30 + pc[2] * 7, 2)
        m_ = vert & (dy > -0.01) & (dy < L) & (hx < wdt * (0.7 + 0.8 * st)) & (hx < 0.3)
        a_ = np.clip(1 - dy / L, 0, 1) ** 1.3 * ss(0.38, 0.55, st) * 0.55
        C = np.where(m_[..., None], mix(C, lin(0x6B4326) * (0.8 + 0.4 * P.hi[..., None]), a_), C)

    C = bearing_scale(P, C, ss)
    # kuşak ve aradaki dar yüzler: doku parçalarının dikişinde çalıştırıcının kenar aşınması boya atığı çizmesin diye aşınmayan
    # sınıfa alınır; boyanın yağmur izi, ton kayması ve parlaklığı burada aynen uygulanır
    bnd = band | ring
    stk = fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    m2_ = fbm(x * 0.6 + 4.2, y * 0.6 + 8.8, z * 0.6 + 1.3, 2)
    f_ = (1 - 0.26 * WEAR * np.clip((stk - 0.47) / 0.22, 0, 1)) / (0.88 + 0.24 * P.n2)
    tint = np.stack([1 + 0.07 * (m2_ - 0.5), np.ones_like(m2_), 1 - 0.07 * (m2_ - 0.5)], -1)
    C = np.where(bnd[..., None], C * f_[..., None] * tint, C)
    P.GL = P.GL + 0.06 * bnd
    cls[bnd] = Kc.RUBBER
    P.C = C
