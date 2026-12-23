"""mg4: M55 dörtlü .50 uçaksavar = M45C taret (dört M2 HB) + M20 taret römorku, mevzide: tekerlekler sökülmüş ve römorkun
önüne bağlantı yüzü yukarı yatırılmış, gövde yere indirilmiş, üç kriko (ikisi arkada, biri çeki demirinde) yerde.

Kaynaklar (ayrıntılar S/hava/veri/mevcut_mg4.md, S/hava/cikti/mg4/plan.md ve RAPOR.md):
- TM 9-2010 (4 Aralık 1953) "Multiple caliber .50 machine gun mounts M45, M45C, M45D, M45F and trailer mount M55"
  (https://vietnam.net.pl/M45quad.pdf): §4 (M45C taret kalkanı tek parça, römork M20), §11 ve §17 (iki tetik düğmesi; birine
  basmak dört silahı ateşler), §19f (mevzi: tekerlekler sökülür, römorkun önüne bağlantı yüzü yukarı yatırılır, gövde indirilir),
  §69 (her silah kendi solenoidiyle elektrikle ateşlenir), ölçüler s. 20-21, şekil 2, 5, 6 (mevzi), 7, 8, 18, 28, 67-69, 73, 82.
- FM 44-2 (1944), FM 23-65 (M2 HB ölçüleri), müze fotoğrafları (ref 01-12, S/hava/ref/mg4/kaynak.txt).
Eksenler: x yan (+x nişancının solu), y yukarı, z namlu yönü. Dinlenme: dönüş 0 (silahlar çeki demirinin üstünde), silahlar yatay.
"""
import math
import random
from toplar_kit import *
import toplar_kit as _K

# Küçük pahlar (4,5 mm altı) geometride kurulmaz: her pah şeridi UV'de ayrı ada olur; kenarı pişirmenin Bevel düğümü yuvarlar
# (_m3ht.py ile aynı yama; yalnız bu modülü yükleyen süreçte geçerli, kitin dosyası değişmez).
BEV_MIN = 0.0045
_bevel_bm = _K.bevel_bm


def _bevel_min(bm, off, *a, **k):
    if off < BEV_MIN:
        return
    return _bevel_bm(bm, off, *a, **k)


_K.bevel_bm = _bevel_min

# ---------------------------------------------------------------- sabitler
BOYA = 0x5A5C38        # Olive Drab: oyunun ABD topu rengi (GUN_PAINT 'od'); TM 9-252 §72a(1) "ENAMEL, synthetic, olive-drab, lusterless"
PRIMER = 0x7A4632      # kırmızı-kahve astar (sentetik kırmızı oksit)
RUST = 0x6B3B1F
DUST = 0x8F866F        # kuru açık toz (bir derece koyu: römork yere oturduğu için koşucunun dip tozu bütün gövde yanını kaplar)
MUD = 0x54483A
WEAR = 0.85            # hazırlanmış mevzide duran top (yolda değil): 1,0 ile gövde yanı baştan sona tozlu ve lekeli görünüyordu
BEVEL = 0.007
SOOT = 0.45
SHARP = 38
UV_SHAPE = 'CONCAVE'
LOD_TRIS = (18000, 3200)

T = 0.91                                   # muylu ekseni (tamburların merkezi), yerden
PITCH = (0.0, T, 0.0)
M2_L = 1.654                               # M2 HB boyu (FM 23-65: 65,1 in)
# silahlar: x, namlu ekseninin muyludan yüksekliği, tampon başının z'si (muyludan). Üsttekiler içte ve önde, alttakiler dışta ve geride.
GUNS = [(0.49, 0.18, -0.27), (-0.49, 0.18, -0.27), (0.64, -0.05, -0.55), (-0.64, -0.05, -0.55)]
TIPS = [(x, dy, zb + M2_L) for (x, dy, zb) in GUNS]   # sıra: üst sol, üst sağ, alt sol, alt sağ (sol = +x)
TIP = TIPS[0]
ELEV = (-10.0, 90.0)                       # TM 9-2010: +90° .. -10°
RECOIL = (0.029, 0.029)                    # M2: namlu ve namlu uzantısı 1 1/8 in geri gider (yalnız namlular geri tepen parçada)

# renkler
GUNC = 0x323436        # parkerize çelik (M2 gövdesi)
BARC = 0x2C2E30        # namlu
BLK = 0x18191A         # açıklıkların içi
HAND = 0x5B5C39        # elle aşınan yerler (tutamak, düğme, kapı kenarı): boya kancası bulur
HINGE = 0x5A5D38       # menteşeler: altlarında pas akıntısı
TYRE = 0x232322        # lastik (boya kancası bulur)
BATT = 0x1D1E1F        # akü kabı (sert kauçuk)
LEAD = 0x6A6C6A        # akü kutup başı (kurşun)
CANV = 0x6B5E45        # oturak bezi
CABLE = 0x3E4042       # zırhlı kablo (çelik örgü)
LENS_G = 0x2E7A3C      # pilot lambası (yeşil)
LENS_R = 0x8E2420      # pilot lambası (kırmızı)
REFL = 0x9C1F1A        # kırmızı reflektör

rnd = random.Random(4545)
UP, DOWN = (0, 1, 0), (0, -1, 0)
FRONT, REAR = (0, 0, 1), (0, 0, -1)


# ================================================================ yardımcılar (aa20, _m3ht, mg ile aynı yollar)
def lerp(a, b, t):
    return a + (b - a) * t


_kit_hexnut, _kit_bolt_ring, _kit_bolt_line = hexnut, bolt_ring, bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    """Boyalı yapının somunu yapıyla birlikte boyalıdır (kitin varsayılanı çelik)."""
    _kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    _kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    _kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Hafif altıgen somun (altı açık, yüzeye oturur; 22° pahlı tepe tek UV adası)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    R = s / math.sqrt(3)
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            lathe(g, (0, 0, 0), 'z', [(s * 0.82, 0.0), (s * 0.82, base), (0.0, base)], col, cls, n=10, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(R, base), (R, base + h * 0.88), (R * 0.72, base + h), (0.0, base + h)], col, cls, n=6, lvl=lvl, a0=math.pi / 6)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı perçin ya da cıvata başı (6 kenar, tek ada)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.5, r * 0.25), (0.0, r * 0.33)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r=0.006, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


def hinge_l(g, c, axis, r, L, knuckles=3, col=HINGE, cls=PAINT, lvl=None, pin=True):
    """Hafif menteşe: pahsız 10 kenarlı boğumlar, 6 kenarlı pim."""
    with g.at(Tr(*c) @ frame(axis)):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', col, cls, n=10, lvl=lvl)
        if pin:
            cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', STEEL_C, STEEL, n=6, lvl=max(lvl or 0, 1))


class Drop:
    """Kitin biçimini verilen yönlere bakan düz yüzleri silinmiş olarak ekler (gizli yüz pişirmede kara kalır)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


class Split:
    """Kitin parçasını keskin kenarlarından kopuk ekler: ince kapalı levha seyreltmede tek düzleme inmesin (aa57 dersi)."""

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


def tag1(g, c, normal, up, w, h, rivets=True, lvl=1):
    """Künye levhası düzey 1'de, arka yüzü silinmiş; perçinleri düzey 2'de (aa20)."""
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


def quad_strip(g, rows, col=None, cls=PAINT, pat=None, lvl=None, closed=False, loop=False, out=None):
    """Satır satır noktalardan dörtgen şerit; out(merkez) her yüzün bakacağı yön."""
    bm = bmesh.new()
    V = [[bm.verts.new(tuple(p)) for p in r] for r in rows]
    n = len(V)
    for i in range(n if loop else n - 1):
        A, B = V[i], V[(i + 1) % n]
        m = len(A)
        for j in range(m if closed else m - 1):
            j2 = (j + 1) % m
            try:
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
            except ValueError:
                pass
    if out is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(Vector(out(f.calc_center_median()))) < 0:
                f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    g.put(bm, col, cls, pat, lvl=lvl)


def quad_grid(g, rows, skip, col=None, cls=PAINT, pat=None, lvl=None, out=None):
    """quad_strip gibi, ama skip(merkez) doğru dönen dörtgenler atlanır (yarık, delik)."""
    bm = bmesh.new()
    V = [[bm.verts.new(tuple(p)) for p in r] for r in rows]
    for i in range(len(V) - 1):
        A, B = V[i], V[i + 1]
        for j in range(len(A) - 1):
            c = (Vector(A[j].co) + Vector(A[j + 1].co) + Vector(B[j].co) + Vector(B[j + 1].co)) / 4
            if skip(c):
                continue
            f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
            f.normal_update()
            if out is not None and f.normal.dot(Vector(out(c))) < 0:
                f.normal_flip()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    g.put(bm, col, cls, pat, lvl=lvl)


_AX = {'zy': Vector((1, 0, 0)), 'xy': Vector((0, 0, 1)), 'xz': Vector((0, 1, 0))}


def pl3(plane, p, a):
    if plane == 'zy':
        return (a, p[1], p[0])
    if plane == 'xy':
        return (p[0], p[1], a)
    return (p[0], a, p[1])


def _area(lp):
    return 0.5 * sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1] for i in range(len(lp)))


def slab(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, pat=None, lvl=None, inner=True, edges=True):
    """İnce levha iki ayrı ada: a1 yüzü ve kenarları (dış), a0 yüzü (iç). inner=False: iç yüz yok (_m3ht)."""
    ax = _AX[plane] * (1.0 if a1 > a0 else -1.0)
    loops = [list(outer)] + [list(h) for h in holes]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]

    def orient(bm, want):
        for f, d in want:
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()

    for side in ((1, 0) if inner else (1,)):
        bm = bmesh.new()
        a = a1 if side else a0
        vs = [bm.verts.new(pl3(plane, p, a)) for p in allp]
        want = []
        for t in tris:
            try:
                want.append((bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]])), ax if side else -ax))
            except ValueError:
                pass
        if side and edges:
            ws = [bm.verts.new(pl3(plane, p, a0)) for p in allp]
            off = 0
            for li, lp in enumerate(loops):
                k = len(lp)
                ccw = _area(lp) > 0
                for i in range(k):
                    j = (i + 1) % k
                    dx, dy = lp[j][0] - lp[i][0], lp[j][1] - lp[i][1]
                    nx, ny = (dy, -dx) if (ccw == (li == 0)) else (-dy, dx)
                    d = Vector(pl3(plane, (nx, ny), 0.0))
                    try:
                        want.append((bm.faces.new((vs[off + i], vs[off + j], ws[off + j], ws[off + i])), d))
                    except ValueError:
                        pass
                off += k
        orient(bm, want)
        g.put(bm, col, cls, pat, lvl=lvl)


def rim_faces(g, pts, a0, a1, plane, segs, col=None, cls=PAINT, lvl=None):
    """slab kenarının yalnız seçili parçaları (segs: i -> i+1); öbür kenarlar başka bir yüzeye gömülü (gizli yüz olmasın)."""
    ccw = _area(pts) > 0
    bm = bmesh.new()
    want = []
    for i in segs:
        j = (i + 1) % len(pts)
        dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        nx, ny = (dy, -dx) if ccw else (-dy, dx)
        vs = [bm.verts.new(pl3(plane, pts[i], a0)), bm.verts.new(pl3(plane, pts[j], a0)),
              bm.verts.new(pl3(plane, pts[j], a1)), bm.verts.new(pl3(plane, pts[i], a1))]
        try:
            want.append((bm.faces.new(vs), Vector(pl3(plane, (nx, ny), 0.0))))
        except ValueError:
            pass
    for f, d in want:
        f.normal_update()
        if f.normal.dot(d) < 0:
            f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    g.put(bm, col, cls, None, lvl=lvl)


def disc(g, c, axis, r1, r0=0.0, n=24, col=None, cls=PAINT, pat=None, lvl=None, flip=False, a0=0.0, a1=None):
    """Tek yüzlü düz disk ya da halka; yüzü axis yönüne bakar (flip: tersine)."""
    M = Tr(*c) @ frame(axis)
    full = a1 is None
    a1 = 2 * math.pi if full else a1
    cnt = n if full else n + 1
    bm = bmesh.new()

    def ring(r):
        return [bm.verts.new(tuple(M @ Vector((r * math.cos(a0 + (a1 - a0) * k / n), r * math.sin(a0 + (a1 - a0) * k / n), 0.0))))
                for k in range(cnt)]

    O = ring(r1)
    if r0 > 1e-6:
        I = ring(r0)
        for k in range(n):
            k2 = (k + 1) % cnt
            bm.faces.new((O[k], O[k2], I[k2], I[k]))
    else:
        cc = bm.verts.new(tuple(M @ Vector((0, 0, 0))))
        for k in range(n):
            bm.faces.new((cc, O[k], O[(k + 1) % cnt]))
    want = M.to_3x3() @ Vector((0, 0, -1 if flip else 1))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + kenar bir ada, iç astar ayrı ada (aa76)."""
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


def smooth(pts, k=4):
    """Catmull-Rom ile sıklaştırılmış yol (kablo, boru)."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for s in range(k):
            t = s / k
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((p1 * 2) + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3))
    out.append(P[-1])
    return out


def handle_bar(g, p0, p1, h, r=0.008, col=HAND, cls=PAINT, lvl=1):
    """U tutamak: p0..p1 arası, h kadar dışarıda."""
    p0, p1 = Vector(p0), Vector(p1)
    hv = Vector(h)
    tube(g, [p0, p0 + hv, p1 + hv, p1], r, col, cls, n=8, lvl=lvl)


def knob(g, c, axis, r, h, col=BLACK_C, cls=BLACK, lvl=None):
    """Tırtıllı düğme: c tabanın ortası, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, h * 0.5), r, h, 'z', col, cls, n=14, pat=P_KNURL, lvl=lvl)
        cyl(g, (0, 0, h + 0.002), r * 0.55, 0.004, 'z', col, cls, n=10, lvl=lvl)


def armoured(g, pts, r=0.0065, clips=(), lvl=1):
    """Zırhlı kablo (çelik örgü): yol boyunca boru; clips: kelepçe noktaları (indis, yüzeyin normali)."""
    P = smooth(pts, 4)
    tube(g, P, r, CABLE, STEEL, n=7, lvl=lvl)
    for (i, nrm) in clips:
        i = min(len(P) - 2, max(1, i * 4))
        d = (P[i + 1] - P[i - 1]).normalized()
        with g.at(Tr(*P[i]) @ frame(d)):
            torus(g, (0, 0, 0), 'z', r + 0.003, 0.0022, STEEL_C, STEEL, n=8, m=4, lvl=2)


def ellipse(cx, cy, rx, ry, n=20, a0=0.0):
    return [(cx + rx * math.cos(a0 + 2 * math.pi * k / n), cy + ry * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


# ================================================================ römork M20 (base)
XB = 0.60       # gövdenin yarı eni ve yarı boyu (dış)
YB = 0.30       # gövdenin üstü (gövde yerde)
YR = 0.381      # çanak kenarının üstü


def body(g):
    """Gövde kutusu, üst sac, taret çanağı ve sabit taban halkası; ön ve arka yüzdeki donanım."""
    boxr(Drop(g, UP, DOWN), -XB, XB, 0.0, YB - 0.012, -XB, XB, None, PAINT)
    slab(g, rrect(-0.607, -0.607, 0.607, 0.607, 0.015, 3), [circle(0, 0, 0.50, 48)], YB - 0.012, YB, 'xz', None, PAINT, inner=False)
    # taret çanağı (koni) ve flanşı
    lathe(g, (0, 0, 0), 'y', [(0.50, YB), (0.53, 0.335), (0.552, 0.366), (0.565, 0.372), (0.567, 0.378), (0.555, YR)], None, PAINT, n=64)
    # sabit taban halkası (M45C tabanı; dönen tabla onun üstünde)
    lathe(g, (0, 0, 0), 'y', [(0.555, YR), (0.557, 0.396), (0.553, 0.400), (0.541, 0.400)], None, PAINT, n=64)
    with g.lvl(1):
        for k in range(18):
            a = 2 * math.pi * (k + 0.5) / 18
            c = (0.560 * math.sin(a), 0.389, 0.560 * math.cos(a))
            box(g, c, (0.034, 0.018, 0.022), None, PAINT, M=Ry(a))
            nut(g, (c[0], 0.398, c[2]), UP, 0.016, lvl=2)
        # çanağın iki ön yanında halka erişim kapakları (cıvatalı)
        for s in (1, -1):
            a = s * math.radians(50)
            with g.at(Ry(a) @ Tr(0, 0.32, 0.519) @ Rx(math.radians(40.6))):
                box(g, (0, 0, 0.004), (0.12, 0.05, 0.006), None, PAINT, bev=0.003)
                for (xx, yy) in ((-0.05, -0.018), (0.05, -0.018), (-0.05, 0.018), (0.05, 0.018)):
                    rv(g, (xx, yy, 0.007), (0, 0, 1), 0.0045, lvl=2)
    # sac kenar dikiş yerleri (üst sacın gövdeye kaynağı)
    with g.lvl(2):
        for s in (1, -1):
            tube(g, [(s * 0.601, YB - 0.013, -0.59), (s * 0.601, YB - 0.013, 0.59)], 0.0035, None, PAINT, n=5, pat=P_WELD, caps=False)
            tube(g, [(-0.59, YB - 0.013, s * 0.601), (0.59, YB - 0.013, s * 0.601)], 0.0035, None, PAINT, n=5, pat=P_WELD, caps=False)
    rear_face(g)
    front_face(g)
    for s in (1, -1):
        side_face(g, s)


def rear_face(g):
    """Arka yüz (z = -0.60; arkadan bakınca +x solda): künye levhası, karartma lambası, iki kriko mandalı, erişim kapağı ve
    kırmızı reflektör (TM 9-2010 şekil 5, ref 01 ve 04)."""
    z = -XB
    tag1(g, (0.50, 0.145, z - 0.002), REAR, UP, 0.13, 0.15, lvl=1)
    # karartma ve stop lambası (birleşik): gövde, iki pencere, fiş ve kablo
    with g.at(Tr(0.36, 0.175, z)):
        boxr(g, -0.045, 0.045, -0.055, 0.055, -0.045, 0.0, None, PAINT, bev=0.008)
        with g.lvl(1):
            boxr(g, -0.04, 0.04, -0.05, 0.05, -0.052, -0.045, None, PAINT, bev=0.004)
            cyl(g, (0, 0.020, -0.054), 0.020, 0.006, 'z', LENS_R, GLASS, n=14)
            boxr(g, -0.022, 0.022, -0.042, -0.012, -0.055, -0.052, LENS_R, GLASS)
            for k in range(3):
                boxr(g, -0.022, 0.022, -0.036 + 0.009 * k, -0.033 + 0.009 * k, -0.057, -0.055, None, PAINT)
            rv(g, (-0.032, 0.042, -0.052), REAR, 0.004)
            rv(g, (0.032, -0.042, -0.052), REAR, 0.004)
            cyl(g, (0.0, -0.065, -0.02), 0.012, 0.02, 'y', STEEL_C, STEEL, n=10)
        cable(g, (0.0, -0.075, -0.02), (0.07, -0.12, -0.004), 0.015, 0.006, lvl=1)
    # kriko mandalları (yürüyüşte yatırılan arka krikoyu tutar)
    for xx in (0.24, -0.02):
        with g.lvl(1):
            # ağzı yukarı U yuva: taban, iki yanak, enine kilit pimi ve kolu (ref 04)
            boxr(g, xx - 0.030, xx + 0.030, 0.075, 0.087, z - 0.042, z, None, PAINT, bev=0.003)
            for sx in (-1, 1):
                boxr(g, xx + sx * 0.026 - 0.004, xx + sx * 0.026 + 0.004, 0.087, 0.155, z - 0.042, z, None, PAINT, bev=0.003)
            cylp(g, (xx - 0.034, 0.13, z - 0.024), (xx + 0.034, 0.13, z - 0.024), 0.006, STEEL_C, STEEL, n=8)
            lever(g, (xx + 0.034, 0.13, z - 0.024), (xx + 0.06, 0.10, z - 0.03), 0.004, knob=0.006, lvl=2)
    # iki mandalın arasında dik üçgen lama (şekil 5, ref 04)
    prism(g, [(z, 0.27), (z, 0.075), (z - 0.062, 0.075)], 0.106, 0.114, 'zy', None, PAINT, bev=0.003)
    with g.lvl(2):
        tube(g, [(0.105, 0.08, z - 0.002), (0.105, 0.265, z - 0.002)], 0.003, None, PAINT, n=5, pat=P_WELD, caps=False)
        tube(g, [(0.115, 0.08, z - 0.002), (0.115, 0.265, z - 0.002)], 0.003, None, PAINT, n=5, pat=P_WELD, caps=False)
    # arka erişim kapağı (sağda), menteşesi üstte, mandal ve reflektör
    x0, x1, y0, y1 = -0.40, -0.10, 0.06, 0.24
    slab(g, rrect(x0, y0, x1, y1, 0.012, 3), [], z, z - 0.005, 'xy', None, PAINT, inner=False)
    with g.lvl(1):
        hinge_l(g, ((x0 + x1) / 2, y1 - 0.006, z - 0.010), 'x', 0.007, 0.22, knuckles=5)
        handle_bar(g, (x1 - 0.06, 0.15, z - 0.005), (x1 - 0.02, 0.15, z - 0.005), (0, 0, -0.02), r=0.005)
        rv_line(g, (x0 + 0.015, y0 + 0.012, z - 0.005), (x1 - 0.015, y0 + 0.012, z - 0.005), 6, REAR, 0.0045)
        cyl(g, (-0.19, 0.095, z - 0.008), 0.028, 0.006, 'z', None, PAINT, n=16)
        cyl(g, (-0.19, 0.095, z - 0.012), 0.022, 0.003, 'z', REFL, GLASS, n=16)


def front_face(g):
    """Ön yüz (z = +0.60): çeki demirinin kökü, gövde erişim kapağı."""
    z = XB
    x0, x1, y0, y1 = -0.46, -0.26, 0.06, 0.23
    slab(g, rrect(x0, y0, x1, y1, 0.012, 3), [], z, z + 0.005, 'xy', None, PAINT, inner=False)
    with g.lvl(1):
        hinge_l(g, ((x0 + x1) / 2, y1 - 0.006, z + 0.010), 'x', 0.007, 0.24, knuckles=5)
        handle_bar(g, (x1 - 0.06, 0.14, z + 0.005), (x1 - 0.02, 0.14, z + 0.005), (0, 0, 0.02), r=0.005)
        rv_line(g, (x0 + 0.015, y0 + 0.012, z + 0.005), (x1 - 0.015, y0 + 0.012, z + 0.005), 6, FRONT, 0.0045)


def side_face(g, s):
    """Yan yüz: ortada tekerlek bağlantı desteği (dikey U profil, kama ve kilit pimi zincirde), arkada kırmızı reflektör, önde
    küçük blok (ref 01, k01), 'U.S. ARMY' şablon yazısı (ref 02)."""
    x = s * XB
    # tekerlek bağlantı desteği: dışa açık dikey U (iki yan levha + sırt), üstte kapak, altta delik
    with g.at(Sc(s, 1, 1)):
        for zz in (-0.05, 0.13):
            boxr(g, XB, XB + 0.065, 0.02, 0.27, zz - 0.006, zz + 0.006, None, PAINT, bev=0.0)
        boxr(Drop(g, (-1, 0, 0)), XB, XB + 0.012, 0.02, 0.27, -0.044, 0.124, None, PAINT)
        boxr(g, XB, XB + 0.07, 0.27, 0.282, -0.06, 0.14, None, PAINT, bev=0.004)
        with g.lvl(1):
            cyl(g, (XB + 0.035, 0.06, 0.04), 0.012, 0.19, 'z', BLK, STEEL, n=10)
            # kama (zincirde asılı) ve kilit pimi
            box(g, (XB + 0.068, 0.16, 0.135), (0.012, 0.09, 0.028), STEEL_C, STEEL, M=Rz(math.radians(6)))
            pin_chain(g, (XB + 0.067, 0.235, 0.14), (1, 0, 0), L=0.07, r=0.006, chain=0.10, lvl=2)
            # arkada kırmızı reflektör, önde küçük blok
            cyl(g, (XB + 0.004, 0.215, -0.52), 0.028, 0.008, 'x', None, PAINT, n=16)
            cyl(g, (XB + 0.009, 0.215, -0.52), 0.022, 0.003, 'x', REFL, GLASS, n=16)
            boxr(g, XB, XB + 0.03, 0.20, 0.24, 0.44, 0.50, None, PAINT, bev=0.005)
            rv(g, (XB + 0.03, 0.22, 0.47), (1, 0, 0), 0.005, lvl=2)
    stencil(g, (x + s * 0.002, 0.225, -0.24), (s, 0, 0), UP, 0.34, 0.055, rows=1)


def rear_jack(g, s):
    """Arka kriko (TM 9-2010 şekil 82; ref 01, k01): gövde yanındaki taşıyıcı boru, dik duruşta kilitli kriko gövdesi, kremayer
    (dişleri dış yüzde), taban levhası, kol yuvası (çift boru), mandal kolu, kilit pimi zincirde."""
    with g.at(Sc(s, 1, 1)):
        xj, zj = 0.635, -0.76
        # taşıyıcı boru ve kenetler
        cylp(g, (xj, 0.14, -0.10), (xj, 0.14, -0.715), 0.03, None, PAINT, n=12)
        for zz in (-0.12, -0.42):
            boxr(g, XB, xj - 0.02, 0.105, 0.175, zz - 0.03, zz + 0.03, None, PAINT, bev=0.004)
            cylp(g, (xj, 0.14, zz - 0.035), (xj, 0.14, zz + 0.035), 0.036, None, PAINT, n=12)
            with g.lvl(2):
                nut(g, (XB + 0.01, 0.18, zz), UP, 0.016)
        # kriko gövdesi (boru ucuna kaynaklı kafa), kremayer, taban
        boxr(g, xj - 0.045, xj + 0.045, 0.06, 0.26, zj - 0.05, zj + 0.05, None, PAINT, bev=0.008)
        cyl(g, (xj, 0.14, -0.70), 0.040, 0.03, 'z', None, PAINT, n=14)
        boxr(Drop(g, DOWN), xj - 0.016, xj + 0.016, 0.012, 0.58, zj - 0.0225, zj + 0.0225, STEEL_C, STEEL)
        box(g, (xj, 0.006, zj), (0.17, 0.012, 0.17), None, PAINT, bev=0.003)
        boxr(g, xj - 0.03, xj + 0.03, 0.012, 0.05, zj - 0.03, zj + 0.03, None, PAINT, bev=0.004)
        with g.lvl(1):
            for k in range(16):
                yy = 0.27 + k * 0.019
                box(g, (xj + 0.017, yy, zj), (0.006, 0.010, 0.036), STEEL_C, STEEL)
            # kol yuvası: dış yanda çift boru, ağızları genişlemiş
            for zz in (zj - 0.024, zj + 0.024):
                cylp(g, (xj + 0.045, 0.20, zz), (xj + 0.105, 0.20, zz), 0.016, None, PAINT, n=10)
                cylp(g, (xj + 0.105, 0.20, zz), (xj + 0.112, 0.20, zz), 0.016, None, PAINT, n=10, r2=0.019)
                disc(g, (xj + 0.1125, 0.20, zz), (1, 0, 0), 0.012, col=BLK, cls=STEEL, n=10)
            # mandal kolu ve yayı
            lever(g, (xj - 0.045, 0.22, zj + 0.02), (xj - 0.08, 0.30, zj + 0.03), 0.006, knob=0.010, col=None, cls=PAINT, lvl=1)
            spring(g, (xj - 0.05, 0.12, zj), (xj - 0.05, 0.19, zj), 0.010, 0.0025, 6, lvl=2)
        with g.lvl(2):
            pin_chain(g, (xj, 0.26, zj - 0.05), REAR, L=0.06, r=0.006, chain=0.09)
            for (xx, zz) in ((-0.06, -0.06), (0.06, -0.06), (-0.06, 0.06), (0.06, 0.06)):
                rv(g, (xj + xx, 0.012, zj + zz), UP, 0.006)


def drawbar(g):
    """Çeki demiri: gövdeden çıkan kutu kiriş, sol çapraz destek, kaz boynu boru, mapa (göz iç çapı 3 in), sağda alet kutusu,
    sağda ön kriko (bağlantı kablosu prizi kaidesinde), üstte bağlantı çubuğu ve iki kriko kolu (şekil 6, 28), lamba kablosu."""
    boxr(Drop(g, REAR), -0.05, 0.05, 0.10, 0.21, XB, 1.04, None, PAINT, bev=0.006)
    # sol çapraz destek
    prism(Drop(g, (0, 0, -1), (-1, 0, 0)), [(0.37, XB), (0.05, 0.92), (0.05, 0.86), (0.31, XB)], 0.12, 0.20, 'xz', None, PAINT, bev=0.005)
    # kaz boynu
    neck = smooth([(0, 0.155, 1.00), (0, 0.16, 1.10), (0, 0.22, 1.22), (0, 0.32, 1.33), (0, 0.38, 1.45), (0, 0.39, 1.55), (0, 0.39, 1.95)], 4)
    tube(g, neck, 0.04, None, PAINT, n=14)
    cylp(g, (0, 0.39, 1.93), (0, 0.39, 2.00), 0.048, None, PAINT, n=16)
    # mapa: şaft ve göz (yatay)
    boxr(g, -0.02, 0.02, 0.37, 0.41, 1.99, 2.04, STEEL_C, STEEL, bev=0.005)
    torus(g, (0, 0.39, 2.11), 'y', 0.0588, 0.0208, STEEL_C, STEEL, n=24, m=10)
    with g.lvl(2):
        for zz in (1.945, 1.965, 1.985):
            rv(g, (0.048, 0.39, zz), (1, 0, 0), 0.006, STEEL_C, STEEL)
            rv(g, (-0.048, 0.39, zz), (-1, 0, 0), 0.006, STEEL_C, STEEL)
    # bağlantı çubuğu U yuvasında, iki kriko kolu yuvaya sokulu (şekil 6)
    with g.lvl(1):
        boxr(g, -0.05, 0.05, 0.395, 0.435, 1.50, 1.54, None, PAINT, bev=0.004)
        for s in (1, -1):
            boxr(g, s * 0.035, s * 0.05, 0.43, 0.47, 1.50, 1.54, None, PAINT)
        cylp(g, (-0.28, 0.448, 1.52), (0.28, 0.448, 1.52), 0.0175, None, PAINT, n=12)
        for s in (1, -1):
            cylp(g, (s * 0.26, 0.448, 1.52), (s * 0.70, 0.448, 1.52), 0.0125, STEEL_C, STEEL, n=10)
            cyl(g, (s * 0.70, 0.448, 1.52), 0.016, 0.02, 'x', STEEL_C, STEEL, n=10)
        pin_chain(g, (0.0, 0.47, 1.52), UP, L=0.05, r=0.006, chain=0.10, lvl=2)
    toolbox(g)
    front_jack(g)
    # lamba bağlantı kablosu: ön krikonun prizinden çeki demiri boyunca, mapaya yakın kelepçeli
    cable(g, (-0.135, 0.29, 1.03), (-0.045, 0.21, 1.18), 0.04, 0.008, lvl=1)
    tube(g, smooth([(-0.045, 0.21, 1.18), (-0.04, 0.26, 1.30), (-0.04, 0.34, 1.42), (-0.04, 0.42, 1.58)], 3), 0.008, BLACK_C, RUBBER, n=6, lvl=1)
    with g.lvl(1):
        cyl(g, (-0.04, 0.43, 1.60), 0.016, 0.05, (0, 0.5, 1), BLACK_C, RUBBER, n=10)
        torus(g, (0, 0.39, 1.58), 'z', 0.044, 0.003, STEEL_C, STEEL, n=12, m=4, lvl=2)


def toolbox(g):
    """Alet kutusu (çeki demirinin sağında): kapak menteşeli, asma kilit kulağı, iki mandal."""
    x0, x1, y0, y1, z0, z1 = -0.22, -0.06, 0.05, 0.23, 0.61, 0.92
    boxr(Split(Drop(g, DOWN, UP)), x0, x1, y0, y1 - 0.012, z0, z1, None, PAINT, bev=0.006)
    boxr(Split(g), x0 - 0.004, x1 + 0.004, y1 - 0.014, y1, z0 - 0.004, z1 + 0.004, None, PAINT, bev=0.005)
    with g.lvl(1):
        hinge_l(g, (x0 - 0.006, y1 - 0.008, (z0 + z1) / 2), 'z', 0.007, 0.26, knuckles=5)
        for zz in (z0 + 0.07, z1 - 0.07):
            boxr(g, x1 + 0.004, x1 + 0.012, y1 - 0.07, y1 - 0.005, zz - 0.015, zz + 0.015, STEEL_C, STEEL)
            cylp(g, (x1 + 0.012, y1 - 0.05, zz), (x1 + 0.02, y1 - 0.05, zz), 0.006, STEEL_C, STEEL, n=8)
        boxr(g, x1 + 0.004, x1 + 0.010, y1 - 0.04, y1 + 0.004, (z0 + z1) / 2 - 0.012, (z0 + z1) / 2 + 0.012, HAND, PAINT)
        torus(g, (x1 + 0.016, y1 - 0.03, (z0 + z1) / 2), 'x', 0.010, 0.0025, STEEL_C, STEEL, n=10, m=4, lvl=2)


def front_jack(g):
    """Ön kriko (çeki demirinin sağında, z 0.99): gövde, uzun kremayer, taban, çift kol yuvası, kaidesinde lamba prizi."""
    xj, zj = -0.11, 0.99
    boxr(g, xj - 0.05, xj + 0.05, 0.08, 0.27, zj - 0.05, zj + 0.05, None, PAINT, bev=0.008)
    boxr(g, -0.06, -0.05, 0.10, 0.21, zj - 0.06, zj + 0.06, None, PAINT)
    boxr(Drop(g, DOWN), xj - 0.016, xj + 0.016, 0.012, 0.47, zj - 0.0225, zj + 0.0225, STEEL_C, STEEL)
    box(g, (xj, 0.006, zj), (0.16, 0.012, 0.16), None, PAINT, bev=0.003)
    boxr(g, xj - 0.028, xj + 0.028, 0.012, 0.05, zj - 0.028, zj + 0.028, None, PAINT, bev=0.004)
    with g.lvl(1):
        for k in range(10):
            box(g, (xj, 0.28 + k * 0.019, zj - 0.0235), (0.028, 0.010, 0.006), STEEL_C, STEEL)
        for yy in (0.17, 0.215):
            cylp(g, (xj - 0.05, yy, zj), (xj - 0.11, yy, zj), 0.016, None, PAINT, n=10)
            cylp(g, (xj - 0.11, yy, zj), (xj - 0.117, yy, zj), 0.016, None, PAINT, n=10, r2=0.019)
            disc(g, (xj - 0.1175, yy, zj), (-1, 0, 0), 0.012, col=BLK, cls=STEEL, n=10)
        lever(g, (xj + 0.03, 0.25, zj + 0.05), (xj + 0.05, 0.33, zj + 0.07), 0.006, knob=0.010, col=None, cls=PAINT, lvl=1)
        # lamba bağlantı prizi (kapağı zincirde)
        cylp(g, (xj - 0.025, 0.29, zj + 0.04), (xj - 0.025, 0.31, zj + 0.04), 0.022, None, PAINT, n=12)
        cyl(g, (xj - 0.025, 0.315, zj + 0.04), 0.024, 0.01, 'y', None, PAINT, n=12)
        pin_chain(g, (xj - 0.005, 0.30, zj + 0.06), FRONT, L=0.03, r=0.004, chain=0.06, lvl=2)
    with g.lvl(2):
        pin_chain(g, (xj, 0.27, zj + 0.05), FRONT, L=0.06, r=0.006, chain=0.09)
        for (xx, zz) in ((-0.055, -0.055), (0.055, -0.055), (-0.055, 0.055), (0.055, 0.055)):
            rv(g, (xj + xx, 0.012, zj + zz), UP, 0.006)


def wheel_flat(g, cx, cz, rot):
    """Sökülmüş tekerlek, bağlantı yüzü yukarı yere yatırılmış (§19f, şekil 6): 6.00-16 lastik (dış çap 0,559 m, en 0,184 m),
    bölünmüş disk jant (14 cıvata), göbek ve dikey bağlantı mili kaidesi (ref k01)."""
    with g.at(Tr(cx, 0.0, cz) @ Ry(rot)):
        RT, W = 0.2795, 0.184
        prof = [(0.262, 0.004), (0.272, 0.018), (RT, 0.05), (RT, 0.134), (0.272, 0.166), (0.258, 0.180), (0.215, 0.186), (0.168, 0.184),
                (0.150, 0.178)]
        lathe(g, (0, 0, 0), 'y', prof, TYRE, RUBBER, n=40, pat=P_TYRE)
        # jant: kenar, bölünmüş diskin iki yarısı (cıvata çemberi), göbek
        lathe(g, (0, 0, 0), 'y', [(0.150, 0.172), (0.148, 0.186), (0.142, 0.190), (0.132, 0.176), (0.118, 0.168), (0.102, 0.168),
                                  (0.090, 0.160), (0.070, 0.152), (0.060, 0.168), (0.050, 0.176), (0.0, 0.176)], None, PAINT, n=32)
        with g.lvl(1):
            torus(g, (0, 0.168, 0), 'y', 0.110, 0.004, None, PAINT, n=32, m=4)
            # dikey bağlantı mili kaidesi (tekerleği gövdedeki U desteğe takan kulak)
            boxr(g, -0.03, 0.03, 0.176, 0.33, -0.04, 0.04, None, PAINT, bev=0.006)
            boxr(g, -0.034, 0.034, 0.30, 0.33, -0.046, 0.046, None, PAINT, bev=0.005)
            cyl(g, (0, 0.25, 0), 0.012, 0.09, 'z', BLK, STEEL, n=10)
            box(g, (0, 0.30, 0.0), (0.012, 0.03, 0.10), BLK, STEEL)
        with g.lvl(2):
            for k in range(14):
                a = 2 * math.pi * k / 14
                nut(g, (0.110 * math.cos(a), 0.169, 0.110 * math.sin(a)), UP, 0.016, washer=True)
            for k in range(6):
                a = 2 * math.pi * k / 6 + 0.3
                nut(g, (0.062 * math.cos(a), 0.176, 0.062 * math.sin(a)), UP, 0.014)


def base(g):
    body(g)
    for s in (1, -1):
        rear_jack(g, s)
    drawbar(g)
    wheel_flat(g, -0.56, 1.02, 0.4)
    wheel_flat(g, 0.55, 1.15, -0.9)


# ================================================================ dönen kısım (yaw): tabla, ayaklar, oturak, kumanda, kalkan
SH_T = 0.00635          # kalkan sacı 1/4 in
SH_N = 3.0              # kalkan kesitinin süperelips üssü (fotoğraflardan)
SH_ZR = 0.375           # kalkan yanlarının arka kenarı
SH_Y0 = 0.37            # kalkanın alt kenarı
SH_V = [0.0, 0.03, 0.065, 0.11, 0.155, 0.195, 0.235, 0.276, 0.325, 0.38, 0.45, 0.55, 0.66, 0.78, 0.89, 1.0]
SH_NT = 44
YD = 0.43               # dönen tablanın üstü
YP = 0.985              # kalkan üst sacının üstü


def sh_w(y):
    return 0.46 - 0.13 * (y - 0.37) / 0.605


def sh_zf(y):
    """Kalkanın ortadaki ön profili: altta öne çıkan çene (0,54 m'de 0,90), üstte geriye yatan alın (0,985 m'de 0,62)."""
    if y <= 0.54:
        return 0.90 - 0.10 * ((0.54 - y) / 0.17) ** 2
    d = y - 0.54
    if d <= 0.09:
        return 0.90 - 3.8889 * d * d
    return 0.8685 - 0.70 * (d - 0.09)


def sh_xz(y, t, off=0.0):
    w = sh_w(y) - off
    zf = sh_zf(y) - off
    c, s_ = math.cos(t), math.sin(t)
    e = 2.0 / SH_N
    return (w * math.copysign(abs(c) ** e, c), SH_ZR + (zf - SH_ZR) * abs(s_) ** e)


def sh_top(t):
    u = abs(math.cos(t)) ** (2.0 / SH_N)
    return YP + 0.035 * u ** 2.5


def sh_r(y, az, off=SH_T):
    """Kalkanın y yüksekliğinde az açısındaki (z'den +x'e) iç yüzeyinin eksenden uzaklığı."""
    best = None
    prev = None
    for k in range(401):
        t = math.pi * k / 400
        x, z = sh_xz(y, t, off)
        a = math.atan2(x, z)
        if prev is not None and (prev[0] - az) * (a - az) <= 0:
            f = (az - prev[0]) / ((a - prev[0]) or 1e-9)
            best = lerp(prev[1], math.hypot(x, z), f)
            break
        prev = (a, math.hypot(x, z))
    return best if best is not None else 0.6


def shield(g):
    """M45C taret kalkanı (1/4 in, tek parça; ref 03, 04, 06, 09; TM şekil 2, 6): süperelips kesitli gövde, altta öne çıkan çene,
    üstte geriye yatan alın, arka köşelerde yükselen kulaklar; üst sac, iki kapak (açık, 12° geriye yatık), destekler."""
    ts = [math.pi * j / SH_NT for j in range(SH_NT + 1)]
    tops = [sh_top(t) for t in ts]

    def pt(i, j, off):
        y = SH_Y0 + SH_V[i] * (tops[j] - SH_Y0)
        x, z = sh_xz(y, ts[j], off)
        return (x, y, z)

    outer = [[pt(i, j, 0.0) for j in range(len(ts))] for i in range(len(SH_V))]
    inner = [[pt(i, j, SH_T) for j in range(len(ts))] for i in range(len(SH_V))]

    def outw(c):
        return Vector((c[0], 0.0, c[2] - 0.15))

    quad_strip(g, outer, None, PAINT, out=outw)
    quad_strip(g, inner, None, PAINT, out=lambda c: -outw(c))
    quad_strip(g, [outer[0], inner[0]], None, PAINT, out=lambda c: Vector((0, -1, 0)))
    quad_strip(g, [outer[-1], inner[-1]], None, PAINT, out=lambda c: Vector((0, 1, 0)))
    for j in (0, len(ts) - 1):
        quad_strip(g, [[outer[i][j] for i in range(len(SH_V))], [inner[i][j] for i in range(len(SH_V))]], None, PAINT,
                   out=lambda c: Vector((0, 0, -1)))
    # üst sac: ön kenarı kalkanın iç yüzüne kaynaklı, arkada basamaklı (kapak menteşe çizgisi z 0.27, ortada nişangâh oyuğu)
    yt = YP - 0.005
    arc = [sh_xz(yt, t, SH_T) for t in ts]
    wi = arc[0][0]
    rear = [(-wi, SH_ZR), (-0.258, SH_ZR), (-0.258, 0.27), (-0.05, 0.27), (-0.05, 0.33), (0.05, 0.33), (0.05, 0.27), (0.258, 0.27),
            (0.258, SH_ZR)]
    poly = arc + rear[1:]
    slab(g, poly, [], YP - 0.010, YP, 'xz', None, PAINT, edges=False)
    rim_faces(g, poly, YP - 0.010, YP, 'xz', range(len(arc) - 1, len(poly)))
    with g.lvl(1):
        wl = [(p[0], YP + 0.001, p[1]) for p in sh_arc_pts(YP + 0.001, SH_T + 0.002)]
        tube(g, wl, 0.004, None, PAINT, n=5, pat=P_WELD, caps=False)
    # alt destekler: tablanın kenarından kalkanın iç yüzüne üç dik lama, üst sacın arka köşelerinden tablaya iki çapraz
    for azd in (0.0, 35.0, -35.0):
        az = math.radians(azd)
        r0 = 0.52
        rb, rt = sh_r(YD, az), sh_r(0.62, az)
        with g.at(Ry(az)):
            slab(g, [(r0, YD), (rb - 0.002, YD), (rt - 0.002, 0.62), (r0, 0.47)], [], -0.005, 0.005, 'zy', None, PAINT)
            with g.lvl(2):
                rv_line(g, (-0.006, YD + 0.012, r0 + 0.015), (-0.006, YD + 0.012, rb - 0.03), 3, (-1, 0, 0), 0.005)
    for s in (1, -1):
        cylp(g, (s * 0.24, YP - 0.012, 0.31), (s * 0.24, YD, 0.45), 0.012, None, PAINT, n=8)
        with g.lvl(1):
            boxr(g, s * 0.24 - 0.02, s * 0.24 + 0.02, YD, YD + 0.008, 0.43, 0.47, None, PAINT)
            boxr(g, s * 0.24 - 0.02, s * 0.24 + 0.02, YP - 0.018, YP - 0.010, 0.29, 0.33, None, PAINT)
    for s in (1, -1):
        door(g, s)


def sh_arc_pts(y, off):
    return [sh_xz(y, math.pi * k / 40, off) for k in range(4, 37)]


def door(g, s):
    """Üst kapak (açık): 8 mm levha, öndeki iki menteşe üst saca, arkada alt kenarda takviye köşebendi ve tutamak (ref 06, 07, k04)."""
    M = Tr(0.0, YP, 0.27) @ Rx(math.radians(-12.0))
    with g.at(M @ Sc(s, 1, 1)):
        slab(g, rrect(0.055, 0.0, 0.245, 0.26, 0.022, 3), [], -0.004, 0.004, 'xy', None, PAINT)
        with g.lvl(1):
            for xx in (0.085, 0.215):
                hinge_l(g, (xx, 0.0, 0.010), 'x', 0.009, 0.045, knuckles=3)
                box(g, (xx, 0.03, 0.0055), (0.04, 0.045, 0.003), HINGE, PAINT)
            # takviye köşebendi (arka yüzde, alt kenara yakın)
            boxr(g, 0.065, 0.235, 0.012, 0.018, -0.030, -0.004, None, PAINT)
            boxr(g, 0.065, 0.235, 0.012, 0.042, -0.010, -0.004, None, PAINT)
            handle_bar(g, (0.13, 0.19, -0.004), (0.18, 0.19, -0.004), (0, 0, -0.028), r=0.0055)
        with g.lvl(2):
            for xx in (0.085, 0.215):
                for yy in (0.02, 0.042):
                    rv(g, (xx - 0.012, yy, 0.007), (0, 0, 1), 0.0035)
                    rv(g, (xx + 0.012, yy, 0.007), (0, 0, 1), 0.0035)
            for k in range(5):
                nut(g, (0.08 + k * 0.0375, 0.03, -0.010), (0, 0, -1), 0.012)
    with g.lvl(1):
        for xx in (0.085, 0.215):
            box(g, (s * xx, YP + 0.0015, 0.30), (0.04, 0.003, 0.05), HINGE, PAINT)


def deck(g):
    """Dönen tabla (R 0,54), raf ve iki iç ayak (muylu yataklı), arka çerçeve, yükseliş dişli kutuları ve ara mil, tahrik kutusu."""
    lathe(g, (0, 0, 0), 'y', [(0.0, YD), (0.534, YD), (0.540, YD - 0.006), (0.540, 0.400)], None, PAINT, n=64)
    with g.lvl(2):
        nut_ring(g, (0, YD, 0), 'y', 0.515, 24, 0.016, a0=0.13)
    # arka raf (akü ve şarj grubu)
    slab(g, rrect(-0.29, -0.672, 0.29, -0.38, 0.012, 3), [], YD + 0.002, YD + 0.012, 'xz', None, PAINT, inner=False)
    with g.lvl(1):
        for s in (1, -1):
            slab(g, [(-0.54, YD), (-0.672, YD + 0.002), (-0.672, YD - 0.03), (-0.56, YD - 0.03)], [], s * 0.27 - 0.004, s * 0.27 + 0.004,
                 'zy', None, PAINT)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            standard(g)
            elev_box(g)
            rear_post(g)
    # ara mil (iki yükseliş dişli kutusu arasında) ve ortadaki tahrik kutusu, yükseliş motoru
    cylp(g, (0.20, 0.49, 0.03), (0.335, 0.49, 0.03), 0.015, STEEL_C, STEEL, n=10)
    cylp(g, (-0.10, 0.49, 0.03), (-0.335, 0.49, 0.03), 0.015, STEEL_C, STEEL, n=10)
    boxr(g, -0.10, 0.10, YD, 0.51, -0.05, 0.12, None, PAINT, bev=0.010)
    cylp(g, (0.10, 0.49, 0.03), (0.195, 0.49, 0.03), 0.045, None, PAINT, n=16)
    with g.lvl(1):
        for k in range(8):
            xx = 0.115 + k * 0.0095
            torus(g, (xx, 0.49, 0.03), 'x', 0.045, 0.003, None, PAINT, n=16, m=4)
        cyl(g, (0.198, 0.49, 0.03), 0.040, 0.008, 'x', None, PAINT, n=16)
        boxr(g, 0.11, 0.185, YD, 0.45, 0.0, 0.06, None, PAINT, bev=0.005)
        cylp(g, (0.15, 0.535, 0.03), (0.15, 0.548, 0.03), 0.014, None, PAINT, n=10)
        boxr(g, -0.08, 0.08, 0.51, 0.515, -0.03, 0.10, None, PAINT)
        tag1(g, (-0.04, 0.47, 0.121), FRONT, UP, 0.06, 0.04)
    with g.lvl(2):
        nut_ring(g, (0, 0.515, 0.035), 'y', 0.07, 8, 0.012)
        for (xx, zz) in ((-0.09, -0.04), (0.09, -0.04), (-0.09, 0.11), (0.09, 0.11)):
            nut(g, (xx, YD, zz), UP, 0.016)
    # dönüş motoru (sağ önde, dikey)
    cyl(g, (-0.14, 0.49, 0.20), 0.050, 0.12, 'y', None, PAINT, n=16)
    with g.lvl(1):
        cyl(g, (-0.14, 0.555, 0.20), 0.042, 0.01, 'y', None, PAINT, n=16)
        for k in range(6):
            torus(g, (-0.14, 0.445 + k * 0.018, 0.20), 'y', 0.050, 0.003, None, PAINT, n=16, m=4)
        cylp(g, (-0.14, 0.53, 0.25), (-0.14, 0.53, 0.27), 0.012, None, PAINT, n=8)
    cable(g, (-0.14, 0.53, 0.27), (-0.07, YD + 0.01, 0.13), 0.02, 0.006, lvl=1)


def standard(g):
    """İç ayak (sol; sağ aynası): tabladan muyluya daralan levha, ortada boşaltma deliği, tabanında köşebent, dış yüzde muylu
    yatağı, ara milin yatağı."""
    x0, x1 = 0.236, 0.248
    arc = [(0.085 * math.cos(math.radians(a)), T + 0.085 * math.sin(math.radians(a))) for a in range(-36, 217, 12)]
    poly = [(-0.24, YD), (0.20, YD), (0.20, 0.48)] + arc + [(-0.24, 0.52)]
    slab(g, poly, [ellipse(-0.015, 0.60, 0.10, 0.070, 20)], x0, x1, 'zy', None, PAINT)
    boxr(g, 0.206, x0, YD, YD + 0.008, -0.24, 0.20, None, PAINT)
    boxr(Drop(g, (1, 0, 0)), 0.228, x0, YD, YD + 0.05, -0.24, 0.20, None, PAINT)
    cyl(g, (0.252, T, 0.0), 0.065, 0.008, 'x', None, PAINT, n=24)
    cyl(g, (0.242, 0.49, 0.03), 0.030, 0.012, 'x', None, PAINT, n=14)
    with g.lvl(1):
        cyl(g, (0.232, T, 0.0), 0.040, 0.008, 'x', None, PAINT, n=16)
        grease(g, (0.252, T + 0.065, 0.0), UP)
    with g.lvl(2):
        nut_ring(g, (0.256, T, 0.0), 'x', 0.05, 6, 0.012, a0=0.5)
        for zz in (-0.20, -0.08, 0.04, 0.16):
            nut(g, (0.218, YD + 0.008, zz), UP, 0.014)


def elev_box(g):
    """Yükseliş dişli kutusu tamburun altında; pinyon tamburun dişli yayını kavrar."""
    boxr(g, 0.335, 0.425, 0.45, 0.53, -0.04, 0.10, None, PAINT, bev=0.008)
    boxr(g, 0.325, 0.435, YD, 0.45, -0.05, 0.11, None, PAINT, bev=0.004)
    gear_ring(g, (0.38, T - 0.3655, 0.0), 'x', 0.026, 0.036, 12, 0.008, inner=0.008)
    with g.lvl(1):
        cyl(g, (0.43, 0.49, 0.03), 0.028, 0.012, 'x', None, PAINT, n=14)
        grease(g, (0.38, 0.53, 0.07), UP)
    with g.lvl(2):
        for (xx, zz) in ((0.33, -0.045), (0.43, -0.045), (0.33, 0.105), (0.43, 0.105)):
            nut(g, (xx, 0.45, zz), UP, 0.012)


def rear_post(g):
    """Arka çerçeve dikmesi (U profil) ve üstünde oturak makarasının yatağı; çapraz kiriş; sol dikmede hidrometre kutusu."""
    boxr(g, 0.205, 0.225, YD, 0.80, -0.395, -0.355, None, PAINT, bev=0.004)
    with g.lvl(1):
        boxr(g, 0.203, 0.205, 0.45, 0.78, -0.388, -0.362, BLK, STEEL)
        boxr(g, 0.19, 0.235, 0.745, 0.815, -0.41, -0.34, None, PAINT, bev=0.008)
    boxr(Drop(g, (-1, 0, 0)), 0.0, 0.205, 0.60, 0.64, -0.385, -0.365, None, PAINT)
    with g.lvl(2):
        for zz in (-0.39, -0.36):
            nut(g, (0.215, YD, zz), UP, 0.012)


def seat(g):
    """Nişancı oturağı: makaraya sarılı brandadan askı (öne doğru sarkar, önde demire bağlı, ortada kumanda kolonu için yarık),
    makaranın ayar kolu ve 12 delikli ayar diski, ayak dayama çerçevesi (TM 9-2010 şekil 7, 8)."""
    zr, yr = -0.375, 0.775
    cylp(g, (-0.19, yr, zr), (0.19, yr, zr), 0.030, None, PAINT, n=14)
    cylp(g, (-0.17, yr, zr), (0.17, yr, zr), 0.036, CANV, CANVAS, n=16, pat=P_WEAVE)
    prof = [(-0.36, 0.742), (-0.30, 0.66), (-0.25, 0.60), (-0.20, 0.56), (-0.15, 0.54), (-0.08, 0.53), (-0.01, 0.532), (0.05, 0.548),
            (0.10, 0.565), (0.13, 0.579)]
    rows = []
    for (zz, yy) in prof:
        row = []
        for k in range(9):
            xx = -0.17 + 0.34 * k / 8
            sag = 0.006 * (1 - (2 * k / 8 - 1) ** 2)
            row.append((xx, yy - sag, zz))
        rows.append(row)
    slot = lambda c: abs(c[0]) < 0.045 and c[2] > 0.015
    quad_grid(g, rows, slot, CANV, CANVAS, pat=P_WEAVE, out=lambda c: Vector((0, 1, 0.3)))
    rows2 = [[(p[0], p[1] - 0.004, p[2]) for p in r] for r in rows]
    quad_grid(g, rows2, slot, CANV, CANVAS, pat=P_WEAVE, out=lambda c: Vector((0, -1, -0.3)))
    # ön demir ve bağ şeritleri
    cylp(g, (-0.18, 0.579, 0.13), (0.18, 0.579, 0.13), 0.012, None, PAINT, n=10)
    with g.lvl(1):
        for xx in (-0.12, -0.04, 0.04, 0.12):
            tube(g, [(xx, 0.585, 0.115), (xx, 0.594, 0.13), (xx, 0.579, 0.145), (xx, 0.566, 0.13)], 0.004, 0x4D4433, CANVAS, n=5)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            # ayak dayama borusu: makara yatağından öne-aşağıya, önde ayak demiri
            tube(g, smooth([(0.215, 0.76, -0.35), (0.215, 0.70, -0.18), (0.215, 0.60, 0.10), (0.215, 0.50, 0.34)], 3), 0.0125, None,
                 PAINT, n=10)
            with g.lvl(2):
                pin_chain(g, (0.23, 0.765, -0.33), (1, 0, 0), L=0.04, r=0.005, chain=0.07)
    cylp(g, (-0.215, 0.50, 0.34), (0.215, 0.50, 0.34), 0.014, HAND, PAINT, n=10)
    with g.lvl(1):
        # sol yatakta ayar kolu, topuz ve 12 delikli disk
        disc(g, (0.236, yr, zr), (1, 0, 0), 0.042, col=None, cls=PAINT, n=24)
        cyl(g, (0.2365, yr, zr), 0.042, 0.003, 'x', None, PAINT, n=24)
        lever(g, (0.24, yr, zr), (0.24, yr + 0.07, zr - 0.05), 0.007, knob=0.013, col=None, cls=PAINT, knob_col=HAND)
    with g.lvl(2):
        for k in range(12):
            a = 2 * math.pi * k / 12
            disc(g, (0.2385, yr + 0.032 * math.sin(a), zr + 0.032 * math.cos(a)), (1, 0, 0), 0.004, col=BLK, cls=STEEL, n=6)


def control(g):
    """Kumanda kolonu: tahrik kutusundan yükselen boru, pilot lamba kutusu (yeşil ve kırmızı lamba, aralarında kırmızı düğme
    siperi, arka yüzde küçük kırmızı Maxson levhası), iki kauçuk saplı kumanda kolu ve başparmak tetik düğmeleri (§11, şekil 18)."""
    zc = 0.06
    cylp(g, (0, 0.515, zc), (0, 0.72, zc), 0.025, None, PAINT, n=14)
    # pilot lamba kutusu: üstü nişancıya eğik
    poly = [(zc - 0.05, 0.72), (zc + 0.05, 0.72), (zc + 0.05, 0.845), (zc - 0.05, 0.82)]
    prism(Split(g), poly, -0.07, 0.07, 'zy', None, PAINT, bev=0.006)
    nrm = Vector((0, 1.0, -0.25)).normalized()
    with g.lvl(1):
        for (xx, col) in ((0.035, LENS_G), (-0.035, LENS_R)):
            with g.at(Tr(xx, 0.8275, zc - 0.02) @ frame(nrm)):
                cyl(g, (0, 0, 0.005), 0.014, 0.010, 'z', None, PAINT, n=12)
                cyl(g, (0, 0, 0.011), 0.010, 0.004, 'z', col, GLASS, n=12)
        with g.at(Tr(0, 0.8275, zc - 0.02) @ frame(nrm)):
            boxr(g, -0.012, 0.012, -0.02, 0.02, 0.0, 0.012, LENS_R, PAINT)
        tag1(g, (0, 0.76, zc - 0.0505), REAR, UP, 0.05, 0.03, rivets=False)
    # kolon başı ve iki kol (dışa, yukarı ve biraz geriye), kauçuk sap, tetik düğmesi
    cylp(g, (0, 0.84, zc), (0, 0.90, zc), 0.022, None, PAINT, n=12)
    boxr(g, -0.05, 0.05, 0.885, 0.915, zc - 0.025, zc + 0.025, None, PAINT, bev=0.008)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            p0, p1 = Vector((0.05, 0.90, zc)), Vector((0.14, 0.935, zc - 0.035))
            cylp(g, p0, p0.lerp(p1, 0.25), 0.012, None, PAINT, n=10)
            cylp(g, p0.lerp(p1, 0.25), p1, 0.017, BLACK_C, RUBBER, n=12, pat=P_KNURL)
            cylp(g, p1, p1 + (p1 - p0).normalized() * 0.008, 0.012, None, PAINT, n=10)
            with g.lvl(1):
                cyl(g, tuple(p0.lerp(p1, 0.85) + Vector((0, 0.018, 0))), 0.007, 0.006, 'y', LENS_R, PAINT, n=10)
    tube(g, smooth([(0.0, 0.725, zc - 0.03), (0.0, 0.66, zc - 0.05), (0.03, 0.56, zc - 0.06), (0.06, 0.52, zc - 0.05)], 3), 0.007,
         BLACK_C, RUBBER, n=6, lvl=1)


def rear_gear(g):
    """Arka raf: solda iki 6 V akü (sert kauçuk kap, üçer hücre tapası, kurşun kutuplar, bağlama demiri), sağda benzinli şarj grubu
    (tek silindirli motor, yakıt deposu, hava filtresi, susturucu, ip çalıştırma kasnağı, jeneratör, talimat levhası),
    ortada makaranın altında bağlantı kutusu, sağ ayakta şalter kutusu, kablolar (TM 9-2010 §8, şekil 8)."""
    y0 = YD + 0.012
    # akü teknesi ve aküler
    open_box(g, 0.028, 0.252, y0, y0 + 0.035, -0.648, -0.432, 0.004, None, PAINT)
    for xa in (0.036, 0.146):
        boxr(Drop(g, DOWN), xa, xa + 0.098, y0 + 0.004, 0.622, -0.638, -0.442, BATT, BLACK, bev=0.006)
        with g.lvl(1):
            for k in range(3):
                cyl(g, (xa + 0.049, 0.627, -0.60 + k * 0.06), 0.011, 0.012, 'y', BATT, BLACK, n=8)
            for zz in (-0.62, -0.46):
                cyl(g, (xa + 0.049, 0.630, zz), 0.009, 0.018, 'y', LEAD, STEEL, n=8)
    with g.lvl(1):
        # iki akünün iç kutupları arasında kurşun köprü (seri bağlantı)
        boxr(g, 0.078, 0.202, 0.636, 0.643, -0.472, -0.448, LEAD, STEEL, bev=0.002)
        boxr(g, 0.028, 0.252, 0.622, 0.634, -0.548, -0.532, None, PAINT)
        for xx in (0.034, 0.246):
            cylp(g, (xx, 0.632, -0.54), (xx, y0 + 0.03, -0.54), 0.0045, STEEL_C, STEEL, n=6)
            nut(g, (xx, 0.634, -0.54), UP, 0.012, lvl=2)
    # şarj grubu: taban çerçevesi
    boxr(g, -0.275, -0.025, y0, y0 + 0.018, -0.655, -0.425, None, PAINT, bev=0.004)
    with g.at(Tr(-0.15, y0 + 0.018, -0.54)):
        # karter ve silindir (kanatlı), silindir kapağı
        boxr(g, -0.045, 0.045, 0.0, 0.10, -0.06, 0.06, None, PAINT, bev=0.010)
        cyl(g, (0.0, 0.135, 0.0), 0.032, 0.07, 'y', None, PAINT, n=14)
        with g.lvl(1):
            for k in range(6):
                cyl(g, (0.0, 0.108 + k * 0.011, 0.0), 0.046, 0.004, 'y', None, PAINT, n=14)
        boxr(g, -0.04, 0.04, 0.17, 0.185, -0.04, 0.04, None, PAINT, bev=0.006)
        with g.lvl(2):
            cylp(g, (0.0, 0.185, 0.0), (0.0, 0.2, 0.0), 0.007, 0xD8D4C8, DIAL, n=8)
        # volan kapağı (sol, x+), ip kasnağı
        cyl(g, (0.075, 0.075, 0.0), 0.075, 0.05, 'x', None, PAINT, n=24)
        with g.lvl(1):
            for k in range(10):
                a = 2 * math.pi * k / 10
                box(g, (0.1005, 0.075 + 0.05 * math.sin(a), 0.05 * math.cos(a)), (0.002, 0.006, 0.02), BLK, STEEL, M=Rx(-a))
            cyl(g, (0.108, 0.075, 0.0), 0.035, 0.016, 'x', STEEL_C, STEEL, n=16)
            torus(g, (0.112, 0.075, 0.0), 'x', 0.031, 0.004, ROPE_C, ROPE, n=16, m=4)
            cylp(g, (0.116, 0.075, 0.0), (0.13, 0.075, 0.0), 0.01, WOOD_C, WOOD, n=8)
        # jeneratör (sağ, x-), uç kapakları ve bağlantı kutusu
        cylp(g, (-0.045, 0.06, 0.0), (-0.115, 0.06, 0.0), 0.055, None, PAINT, n=18)
        with g.lvl(1):
            cylp(g, (-0.115, 0.06, 0.0), (-0.125, 0.06, 0.0), 0.05, None, PAINT, n=18, r2=0.035)
            for k in range(6):
                a = 2 * math.pi * k / 6
                box(g, (-0.08, 0.06 + 0.056 * math.sin(a), 0.056 * math.cos(a)), (0.05, 0.004, 0.008), BLK, STEEL, M=Rx(-a))
            boxr(g, -0.10, -0.06, 0.115, 0.145, -0.03, 0.03, None, PAINT, bev=0.005)
            tag1(g, (-0.08, 0.13, 0.031), FRONT, UP, 0.03, 0.02, rivets=False)
        # yakıt deposu (üstte, arkada), kapağı; hava filtresi; susturucu ve egzoz
        boxr(Split(g), -0.11, 0.06, 0.16, 0.205, -0.10, -0.06, None, PAINT, bev=0.010)
        with g.lvl(1):
            cyl(g, (0.03, 0.21, -0.08), 0.012, 0.012, 'y', None, PAINT, n=10)
            tag1(g, (-0.03, 0.185, -0.1005), REAR, UP, 0.07, 0.03, rivets=False)
            cylp(g, (0.0, 0.10, 0.065), (0.0, 0.10, 0.10), 0.028, None, PAINT, n=14)
            cyl(g, (0.0, 0.10, 0.101), 0.030, 0.004, 'z', None, PAINT, n=14)
        cylp(g, (-0.03, 0.12, -0.07), (-0.03, 0.12, -0.11), 0.018, STEEL_C, STEEL, n=10)
        with g.lvl(1):
            cylp(g, (-0.03, 0.12, -0.11), (-0.03, 0.06, -0.13), 0.012, STEEL_C, STEEL, n=8)
    # bağlantı kutusu (makaranın altında, çapraz kirişte)
    boxr(Split(g), -0.065, 0.065, 0.655, 0.735, -0.45, -0.385, None, PAINT, bev=0.006)
    with g.lvl(1):
        boxr(g, -0.06, 0.06, 0.66, 0.73, -0.455, -0.45, None, PAINT)
        tag1(g, (0, 0.71, -0.4555), REAR, UP, 0.05, 0.025, rivets=False)
        for xx in (-0.04, -0.013, 0.013, 0.04):
            cylp(g, (xx, 0.655, -0.42), (xx, 0.64, -0.42), 0.009, STEEL_C, STEEL, n=8)
    with g.lvl(2):
        for (xx, yy) in ((-0.052, 0.665), (0.052, 0.665), (-0.052, 0.725), (0.052, 0.725)):
            rv(g, (xx, yy, -0.455), REAR, 0.004, STEEL_C, STEEL)
    # şalter kutusu (sağ ayağın iç yüzünde)
    boxr(Split(g), -0.236, -0.185, 0.50, 0.62, -0.20, -0.10, None, PAINT, bev=0.006)
    with g.lvl(1):
        lever(g, (-0.185, 0.58, -0.15), (-0.155, 0.60, -0.15), 0.005, knob=0.009, col=STEEL_C, cls=STEEL, knob_col=BLACK_C)
        tag1(g, (-0.1845, 0.535, -0.15), (1, 0, 0), UP, 0.05, 0.03, rivets=False)
    # hidrometre kutusu (sol arka dikmenin dış yüzünde, iki kelepçe)
    with g.lvl(1):
        cyl(g, (0.246, 0.64, -0.375), 0.018, 0.20, 'y', None, PAINT, n=12)
        cyl(g, (0.246, 0.745, -0.375), 0.020, 0.012, 'y', None, PAINT, n=12)
        for yy in (0.57, 0.71):
            torus(g, (0.246, yy, -0.375), 'y', 0.019, 0.003, None, PAINT, n=12, m=4)
    # kablolar: akülerden bağlantı kutusuna, jeneratörden bağlantı kutusuna, şalter kutusuna
    with g.lvl(1):
        tube(g, smooth([(0.195, 0.641, -0.62), (0.20, 0.675, -0.58), (0.12, 0.682, -0.50), (0.06, 0.672, -0.44), (0.04, 0.645, -0.42)], 3),
             0.007, BLACK_C, RUBBER, n=6)
        # topraklama örgüsü: ilk akünün dış kutbundan rafa
        tube(g, smooth([(0.085, 0.641, -0.62), (0.065, 0.655, -0.642), (0.022, 0.60, -0.656), (0.014, 0.50, -0.658), (0.014, 0.446, -0.658)], 3),
             0.005, CABLE, STEEL, n=6)
        nut(g, (0.014, 0.442, -0.658), UP, 0.012, lvl=2)
        tube(g, smooth([(-0.23, 0.62, -0.54), (-0.20, 0.64, -0.46), (-0.08, 0.64, -0.43), (-0.04, 0.64, -0.42)], 3), 0.007, BLACK_C, RUBBER, n=6)
        cylp(g, (-0.065, 0.70, -0.42), (-0.08, 0.70, -0.42), 0.009, STEEL_C, STEEL, n=8)
        tube(g, smooth([(-0.08, 0.70, -0.42), (-0.13, 0.69, -0.43), (-0.19, 0.625, -0.33), (-0.21, 0.575, -0.22), (-0.21, 0.56, -0.202)], 3),
             0.007, CABLE, STEEL, n=6)
    # tetik kabloları: bağlantı kutusundan çapraz kirişin üstünden iki ayağın iç yüzüne, muylu eksenine
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            armoured(g, [(0.013, 0.64, -0.42), (0.10, 0.655, -0.36), (0.18, 0.70, -0.335), (0.205, 0.80, -0.31), (0.226, 0.845, -0.07),
                         (0.226, T, -0.012), (0.229, T, 0.0)], clips=((3, (1, 0, 0)), (4, (1, 0, 0))))


def yaw(g):
    deck(g)
    seat(g)
    control(g)
    rear_gear(g)
    shield(g)


# ================================================================ yükselen kısım (pitch; koordinatlar muyludan)
DX0, DX1 = 0.27, 0.41      # tamburun iç ve dış yüzü
DR = 0.335                 # tamburun yarıçapı


def phi(R, a, x=None):
    """Tambur açısı (derece; 0 arka, 90 üst, 180 ön, 270 alt) → (z, y)."""
    r = math.radians(a)
    return (-R * math.cos(r), R * math.sin(r))


def drum(g):
    """Yükseliş tamburu (sol; sağ aynası): iç disk, çember, dışta altı kollu pencereli yüz, göbek, alttan arkaya dişli yay
    (pinyon onu kavrar), dış yüzde cıvatalı dişli dilim ve sol tamburda alçalma dayanağı, iç yüzde kanca kulağı."""
    lathe(g, (0, 0, 0), 'x', [(DR - 0.010, DX0), (DR, DX0 + 0.010), (DR, DX1 - 0.008), (DR - 0.008, DX1)], None, PAINT, n=64)
    disc(g, (DX0, 0, 0), (-1, 0, 0), DR - 0.010, n=48)
    # dış yüz: pencereli kollar
    holes = []
    for k in range(6):
        a0 = 2 * math.pi * k / 6 + math.radians(30)
        pts = []
        for j in range(7):
            a = a0 + math.radians(-18 + 36 * j / 6)
            pts.append((0.225 * math.cos(a), 0.225 * math.sin(a)))
        pts += [(0.105 * math.cos(a0 + math.radians(9)), 0.105 * math.sin(a0 + math.radians(9))),
                (0.105 * math.cos(a0 - math.radians(9)), 0.105 * math.sin(a0 - math.radians(9)))]
        holes.append(pts)
    slab(g, circle(0, 0, DR - 0.008, 64), holes, DX1 - 0.010, DX1, 'zy', None, PAINT, inner=False)
    disc(g, (0.30, 0, 0), (1, 0, 0), DR - 0.012, n=48, col=BLK, cls=STEEL)
    # göbekler ve yatak
    cyl(g, (0.420, 0, 0), 0.080, 0.020, 'x', None, PAINT, n=24)
    cyl(g, (0.433, 0, 0), 0.050, 0.008, 'x', None, PAINT, n=20)
    cyl(g, (0.2645, 0, 0), 0.070, 0.011, 'x', None, PAINT, n=24)
    with g.lvl(1):
        torus(g, (DX0 + 0.002, 0, 0), 'x', DR - 0.006, 0.006, None, PAINT, n=64, m=4)
        torus(g, (DX1 - 0.002, 0, 0), 'x', DR - 0.006, 0.006, None, PAINT, n=64, m=4)
        grease(g, (0.437, 0.0, 0.0), (1, 0, 0))
    with g.lvl(2):
        bolt_ring(g, (DX1, 0, 0), 'x', 0.30, 24, 0.012)
        nut_ring(g, (0.430, 0, 0), 'x', 0.065, 8, 0.013)
        nut_ring(g, (0.259, 0, 0), (-1, 0, 0), 0.055, 6, 0.012)
    # dişli yay (alttan arkaya; pinyon her açıda kavrar: dünya açısı 270° = tambur açısı 270+θ, θ -10..90)
    gear_sector(g, (0.38, 0, 0), 'x', DR + 0.017, 0.040, math.radians(250), math.radians(365), 36, 0.017, col=STEEL_C, cls=STEEL,
                web=DR - 0.004)
    # dış yüzde cıvatalı dişli dilim (15°..60°), deliği ve yarığı
    arc0 = [phi(0.325, a) for a in range(15, 61, 5)]
    arc1 = [phi(0.20, a) for a in range(60, 14, -5)]
    slab(g, arc0 + arc1, [circle(*phi(0.26, 26), 0.014, 12), ellipse(*phi(0.265, 47), 0.018, 0.010, 12)], DX1, DX1 + 0.010, 'zy', None, PAINT)
    with g.lvl(2):
        for (r_, a_) in ((0.31, 20), (0.31, 55), (0.215, 20), (0.215, 55)):
            z_, y_ = phi(r_, a_)
            nut(g, (DX1 + 0.010, y_, z_), (1, 0, 0), 0.012)
    # iç yüzde kanca kulağı (135°)
    with g.lvl(1):
        z_, y_ = phi(0.27, 135)
        boxr(g, 0.252, DX0, y_ - 0.02, y_ + 0.02, z_ - 0.03, z_ + 0.03, None, PAINT, bev=0.004)
        torus(g, (0.256, y_ + 0.02, z_), 'z', 0.014, 0.004, STEEL_C, STEEL, n=10, m=4, a0=0.0, a1=math.pi)


def stop_lever(g):
    """Sol tamburda alçalma dayanağı kolu (TM 9-2010 §44: depression stop)."""
    z_, y_ = phi(0.30, 40)
    with g.lvl(1):
        boxr(g, DX1 + 0.010, DX1 + 0.024, y_ - 0.015, y_ + 0.015, z_ - 0.02, z_ + 0.02, None, PAINT, bev=0.004)
        lever(g, (DX1 + 0.024, y_, z_), (DX1 + 0.03, y_ + 0.06, z_ - 0.03), 0.006, knob=0.011, col=None, cls=PAINT, knob_col=HAND)


def sight(g):
    """Nişangâh demiri (iki tamburun üstünde) ve M18 refleks nişangâh (ortada asılı: lamba evi, mercek kovanı, eğik cam)."""
    yb, zb = 0.375, -0.02
    cylp(g, (-0.30, yb, zb), (0.30, yb, zb), 0.022, None, PAINT, n=14)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            cyl(g, (0.30, yb, zb), 0.030, 0.03, 'x', None, PAINT, n=14)
            z0, y0 = phi(DR, 80)
            z1, y1 = phi(DR, 95)
            slab(g, [(z0 - 0.01, y0 - 0.004), (z1 + 0.01, y1 - 0.004), (zb + 0.03, yb + 0.02), (zb - 0.03, yb + 0.02)], [], 0.285, 0.295,
                 'zy', None, PAINT)
            with g.lvl(2):
                nut(g, (0.296, yb, zb), (1, 0, 0), 0.014)
    # M18: kelepçe, dikey lamba evi (sekizgen kapak), mercek kovanı, U çerçeve ve eğik birleştirici cam
    with g.at(Tr(0.0, 0.0, zb)):
        boxr(g, -0.035, 0.035, yb - 0.03, yb + 0.03, -0.03, 0.03, None, PAINT, bev=0.006)
        cylp(g, (0, 0.31, 0.0), (0, 0.44, 0.0), 0.035, None, PAINT, n=14)
        cyl(g, (0, 0.448, 0.0), 0.038, 0.016, 'y', None, PAINT, n=8)
        cylp(g, (0, 0.26, -0.06), (0, 0.26, 0.05), 0.040, None, PAINT, n=16)
        boxr(g, -0.03, 0.03, 0.22, 0.31, -0.04, 0.03, None, PAINT, bev=0.006)
        with g.lvl(1):
            disc(g, (0, 0.26, 0.0505), FRONT, 0.032, col=GLASS_C, cls=GLASS, n=16)
            disc(g, (0, 0.26, -0.0605), REAR, 0.030, col=GLASS_C, cls=GLASS, n=16)
            for s in (1, -1):
                boxr(g, s * 0.05 - 0.006, s * 0.05 + 0.006, 0.08, 0.23, -0.03, 0.02, None, PAINT, bev=0.003)
            boxr(g, -0.056, 0.056, 0.075, 0.09, -0.03, 0.02, None, PAINT, bev=0.003)
            with g.at(Tr(0, 0.15, -0.005) @ Rx(math.radians(-40))):
                boxr(g, -0.044, 0.044, -0.05, 0.05, -0.002, 0.002, GLASS_C, GLASS)
            # sol yanda fiş ve kablo, arkada reosta düğmesi, zincirli kapak
            cylp(g, (0.035, 0.40, 0.0), (0.06, 0.40, 0.0), 0.012, STEEL_C, STEEL, n=10)
            knob(g, (0, 0.38, -0.035), REAR, 0.012, 0.012)
        tube(g, smooth([(0.06, 0.40, 0.0), (0.10, 0.39, 0.01), (0.16, yb + 0.024, 0.01), (0.27, yb + 0.024, 0.01)], 3), 0.0055, BLACK_C,
             RUBBER, n=6, lvl=1)
        with g.lvl(2):
            for xx in (0.12, 0.20, 0.26):
                torus(g, (xx, yb, 0.0), 'x', 0.026, 0.003, STEEL_C, STEEL, n=10, m=4)
            pin_chain(g, (0.0, 0.36, 0.036), FRONT, L=0.03, r=0.004, chain=0.08)


def m2_gun(g, x, dy, zb, s, upper):
    """M2 HB taret tipi (geri tepen namlu hariç): arka kapakta tetik solenoidi (TM 9-2010 §69, şekil 73), dış yanda besleme ağzı,
    iç yanda bağlantı çıkışı ve kurma kızağı, altta boş kovan ağzı ve kısa oluk, delikli namlu yatağı. Yerel: x yan, y namlu
    ekseninden yukarı, z tampon başından öne."""
    si = -s
    with g.at(Tr(x, dy, zb)):
        cyl(g, (0, -0.012, 0.016), 0.0225, 0.032, 'z', GUNC, STEEL, n=12)
        prism(g, [(-0.057, -0.118), (0.057, -0.118), (0.057, 0.030), (0.040, 0.052), (-0.040, 0.052), (-0.057, 0.030)], 0.032, 0.066,
              'xy', GUNC, STEEL, bev=0.005)
        boxr(Drop(g, REAR, FRONT), -0.055, 0.055, -0.112, 0.045, 0.066, 0.52, GUNC, STEEL, bev=0.005)
        boxr(g, -0.06, 0.06, -0.116, 0.05, 0.52, 0.61, GUNC, STEEL, bev=0.006)
        boxr(Drop(g, DOWN), -0.051, 0.051, 0.045, 0.063, 0.205, 0.515, GUNC, STEEL, bev=0.005)
        cyl(g, (0, 0, 0.72), 0.034, 0.22, 'z', GUNC, STEEL, n=16)
        cyl(g, (0, 0, 0.836), 0.037, 0.012, 'z', GUNC, STEEL, n=16)
        with g.lvl(1):
            # kapak menteşesi, mandalı ve besleme kolunun kabartısı
            cyl(g, (0, 0.054, 0.515), 0.009, 0.092, 'x', GUNC, STEEL, n=10)
            boxr(g, -0.016, 0.016, 0.063, 0.072, 0.20, 0.225, GUNC, STEEL)
            boxr(g, -0.010, 0.010, 0.063, 0.069, 0.27, 0.49, GUNC, STEEL)
            # besleme ağzı (dışta), bağlantı çıkışı (içte), boş kovan ağzı ve oluğu (altta)
            boxr(g, s * 0.0555 - 0.0015, s * 0.0555 + 0.0015, 0.004, 0.044, 0.40, 0.51, BLK, STEEL)
            boxr(g, si * 0.0555 - 0.0015, si * 0.0555 + 0.0015, 0.004, 0.040, 0.42, 0.50, BLK, STEEL)
            boxr(g, -0.028, 0.028, -0.1135, -0.1125, 0.44, 0.54, BLK, STEEL)
            boxr(Drop(g, UP, DOWN), -0.032, 0.032, -0.165, -0.112, 0.435, 0.545, GUNC, STEEL)
            # kurma kızağı (iç yanda): raylar ve kol (üst silahta tambura yakın, kısa topuz)
            boxr(g, si * 0.055, si * 0.066, -0.046, -0.012, 0.08, 0.36, STEEL_C, STEEL)
            hx = si * (0.076 if upper else 0.11)
            cylp(g, (si * 0.066, -0.029, 0.15), (hx, -0.029, 0.15), 0.007, STEEL_C, STEEL, n=8)
            if not upper:
                cylp(g, (hx, -0.055, 0.15), (hx, -0.003, 0.15), 0.010, STEEL_C, STEEL, n=8)
            # muylu bloğunun bağlantı pimi deliği (iki yanda)
            for sx in (1, -1):
                disc(g, (sx * 0.0605, -0.06, 0.565), (sx, 0, 0), 0.011, col=BLK, cls=STEEL, n=10)
            # namlu yatağının delikleri: üç sıra altışar
            for row, zz in enumerate((0.655, 0.72, 0.785)):
                for k in range(6):
                    a = 2 * math.pi * (k + 0.5 * (row % 2)) / 6
                    box(g, (0.0342 * math.cos(a), 0.0342 * math.sin(a), zz), (0.002, 0.012, 0.036), BLK, STEEL, M=Rz(a))
            # tetik solenoidi: arka kapakta, kelepçeli, ucunda kablo rakoru
            cyl(g, (0, 0.032, -0.0015), 0.020, 0.067, 'z', GUNC, STEEL, n=12)
            for zz in (-0.022, 0.016):
                cyl(g, (0, 0.032, zz), 0.0215, 0.006, 'z', STEEL_C, STEEL, n=12)
            cyl(g, (0, 0.032, -0.042), 0.009, 0.010, 'z', STEEL_C, STEEL, n=8)
            tag1(g, (s * 0.0555, -0.06, 0.25), (s, 0, 0), UP, 0.05, 0.025, rivets=False)
        with g.lvl(2):
            for (yy, zz) in ((0.03, 0.09), (0.03, 0.30), (0.03, 0.48), (-0.05, 0.09), (-0.05, 0.48), (-0.10, 0.09), (-0.10, 0.30), (-0.10, 0.48)):
                for sx in (1, -1):
                    rv(g, (sx * 0.055, yy, zz), (sx, 0, 0), 0.0055, GUNC, STEEL)


def upper_mount(g, x, dy, zb):
    """Üst silahın tambura bağlanışı: önde çatal blok ve enine bağlantı pimi (topuz başlı), arkada kol ve dikey ayar vidası,
    tırtıllı ayar diski ve kontra somun (sol; sağ aynası, x > 0)."""
    zt = zb + 0.565
    boxr(g, DX1, x - 0.055, dy - 0.09, dy - 0.03, zt - 0.045, zt + 0.045, None, PAINT, bev=0.005)
    cylp(g, (DX1, dy - 0.06, zt), (x + 0.075, dy - 0.06, zt), 0.0105, BRIGHT_C, BRIGHT, n=10)
    with g.lvl(1):
        cyl(g, (x + 0.075, dy - 0.06, zt), 0.016, 0.012, 'x', STEEL_C, STEEL, n=10)
        lever(g, (x + 0.081, dy - 0.06, zt), (x + 0.081, dy - 0.10, zt - 0.02), 0.004, knob=0.007, col=STEEL_C, cls=STEEL, lvl=2)
    zr = zb + 0.10
    boxr(g, DX1, x + 0.04, dy - 0.185, dy - 0.155, zr - 0.03, zr + 0.03, None, PAINT, bev=0.006)
    cylp(g, (x, dy - 0.155, zr), (x, dy - 0.112, zr), 0.008, BRIGHT_C, BRIGHT, n=8)
    with g.lvl(1):
        cyl(g, (x, dy - 0.142, zr), 0.035, 0.012, 'y', STEEL_C, STEEL, n=16, pat=P_KNURL)
        nut(g, (x, dy - 0.135, zr), UP, 0.018, col=STEEL_C, cls=STEEL, lvl=1)
    with g.lvl(2):
        for zz in (zt - 0.03, zt + 0.03):
            nut(g, (DX1 + 0.0, dy - 0.04, zz), (1, 0, 0), 0.012)


def lower_mount(g, x, dy, zb):
    """Alt silahın beşiği: tamburdan dışa uzanan kutu kol, silahın iç yanında dikey beşik levhası, çapraz dayanak, önde bağlantı
    pimi, arkada dikey ayar vidası ve tırtıllı disk (sol)."""
    xi = x - 0.055
    boxr(g, DX1, xi - 0.010, dy - 0.16, dy - 0.08, -0.26, 0.04, None, PAINT, bev=0.008)
    slab(g, rrect(zb + 0.10, dy - 0.165, zb + 0.62, dy - 0.04, 0.02, 3), [ellipse(zb + 0.30, dy - 0.10, 0.06, 0.025, 14)], xi - 0.010, xi, 'zy',
         None, PAINT)
    p0, p1 = (xi - 0.024, dy - 0.15, -0.24), (xi - 0.024, dy - 0.15, zb + 0.14)
    cylp(g, p0, p1, 0.014, None, PAINT, n=10)
    zt = zb + 0.565
    cylp(g, (xi - 0.01, dy - 0.06, zt), (x + 0.075, dy - 0.06, zt), 0.0105, BRIGHT_C, BRIGHT, n=10)
    with g.lvl(1):
        cyl(g, (x + 0.075, dy - 0.06, zt), 0.016, 0.012, 'x', STEEL_C, STEEL, n=10)
        lever(g, (x + 0.081, dy - 0.06, zt), (x + 0.081, dy - 0.10, zt - 0.02), 0.004, knob=0.007, col=STEEL_C, cls=STEEL, lvl=2)
        zr = zb + 0.14
        boxr(g, xi - 0.01, x + 0.02, dy - 0.18, dy - 0.16, zr - 0.03, zr + 0.03, None, PAINT, bev=0.005)
        cylp(g, (x - 0.02, dy - 0.16, zr), (x - 0.02, dy - 0.112, zr), 0.007, BRIGHT_C, BRIGHT, n=8)
        cyl(g, (x - 0.02, dy - 0.15, zr), 0.03, 0.01, 'y', STEEL_C, STEEL, n=16, pat=P_KNURL)
    with g.lvl(2):
        for zz in (-0.22, -0.10, 0.0):
            nut(g, (DX1, dy - 0.12, zz), (1, 0, 0), 0.013)
        rv_line(g, (xi - 0.0105, dy - 0.15, zb + 0.13), (xi - 0.0105, dy - 0.15, zb + 0.60), 6, (-1, 0, 0), 0.005)


def chest(g, x0, x1, dy0, dy1, dz0, dz1, lvl=None):
    """200 fişeklik M2 sandığı: mezar taşı biçimi (üstü yuvarlak), geniş yüzleri öne ve arkaya bakar; iki yüzde makara kapağı,
    göbek ve topuz, U tutamak; kapak çizgisi kordonu, iki yanda mandal; iç yanda besleme ağzı (_m3ht.chest, ref 04, 06)."""
    W = x1 - x0
    R = W / 2
    xc = (x0 + x1) / 2
    yt = dy1 - R
    zc = (dz0 + dz1) / 2
    poly = [(x0, dy0), (x1, dy0), (x1, yt)] + [(xc + R * math.cos(math.radians(a)), yt + R * math.sin(math.radians(a)))
                                              for a in range(12, 180, 12)] + [(x0, yt)]
    prism(Split(g, 50), poly, dz0, dz1, 'xy', None, PAINT, bev=0.006)
    with g.lvl(1 if lvl is None else lvl):
        for (zf, sz) in ((dz1, 1), (dz0, -1)):
            lathe(g, (xc, yt, zf), 'z', [(R * 0.80, 0.0), (R * 0.80, sz * 0.006), (R * 0.76, sz * 0.010), (0.0, sz * 0.010)], None, PAINT,
                  n=24)
            lathe(g, (xc, yt, zf + sz * 0.010), 'z', [(0.034, 0.0), (0.034, sz * 0.008), (0.026, sz * 0.012), (0.012, sz * 0.012),
                                                     (0.012, sz * 0.020), (0.0, sz * 0.020)], STEEL_C, STEEL, n=10)
            handle_bar(g, (xc - 0.075, dy0 + 0.085, zf), (xc + 0.075, dy0 + 0.085, zf), (0, 0, sz * 0.024), r=0.006)
        box(g, (xc, yt - 0.012, zc), (W + 0.006, 0.014, dz1 - dz0 + 0.006), None, PAINT)
        for (xx, sx) in ((x0, -1), (x1, 1)):
            box(g, (xx + sx * 0.006, yt - 0.045, zc), (0.010, 0.045, 0.05), STEEL_C, STEEL)
            cyl(g, (xx + sx * 0.010, yt - 0.065, zc), 0.006, 0.03, 'z', STEEL_C, STEEL, n=6)


def gun_side(g, upper):
    """Bir yandaki (sol, +x) üst ya da alt silah: gövde, bağlantısı, sandık tablası ve askısı, sandık, besleme oluğu, kablo."""
    if upper:
        x, dy, zb = GUNS[0]
        upper_mount(g, x, dy, zb)
        cx0, cx1, cy0, cy1, cz0, cz1 = 0.57, 0.87, 0.03, 0.52, 0.07, 0.26
        ty0, lipA, tipx = 0.024, 45.0, 0.925
    else:
        x, dy, zb = GUNS[2]
        lower_mount(g, x, dy, zb)
        cx0, cx1, cy0, cy1, cz0, cz1 = 0.712, 1.012, -0.20, 0.29, -0.21, -0.02
        ty0, lipA, tipx = -0.206, 60.0, 1.045
    m2_gun(g, x, dy, zb, 1, upper)
    chest(g, cx0, cx1, cy0, cy1, cz0, cz1)
    xo = x + 0.055
    # sandık askısı: silahın dış yüzüne cıvatalı flanşlı levha (yuvarlak delik ve yarık)
    ya, yb_ = (dy - 0.10, dy) if upper else (dy - 0.11, dy - 0.01)
    slab(g, rrect(zb + 0.30, ya, zb + 0.55, yb_, 0.012, 3), [circle(zb + 0.36, (ya + yb_) / 2, 0.012, 10),
                                                       ellipse(zb + 0.47, (ya + yb_) / 2, 0.03, 0.009, 12)], xo, xo + 0.008, 'zy', None, PAINT)
    # tabla: alt levha, dış kenar eğik dudak, iç kenar dikey dudak (askıya cıvatalı)
    tx0 = xo + 0.008
    boxr(Split(g), tx0, cx1 + 0.005, ty0, ty0 + 0.006, cz0 - 0.005, cz1 + 0.005, None, PAINT)
    L = (tipx - cx1 - 0.005) / math.cos(math.radians(lipA))
    with g.at(Tr(cx1 + 0.005, ty0 + 0.003, (cz0 + cz1) / 2) @ Rz(math.radians(lipA))):
        boxr(Split(g), 0.0, L, -0.003, 0.003, -(cz1 - cz0) / 2 - 0.005, (cz1 - cz0) / 2 + 0.005, None, PAINT)
    boxr(Split(g), tx0, tx0 + 0.006, ty0, (ya + yb_) / 2 + 0.02, cz0 - 0.005, cz1 + 0.005, None, PAINT)
    # besleme oluğu (sandıktan gövdenin besleme ağzına)
    fy0, fy1 = dy + 0.005, dy + 0.055
    boxr(Split(g), xo, cx0 + 0.002, fy0, fy1, zb + 0.405, zb + 0.505, None, PAINT)
    with g.lvl(2):
        for zz in (cz0 + 0.03, cz1 - 0.03):
            nut(g, (tx0, (ya + yb_) / 2, zz), (-1, 0, 0), 0.011)
        rv_line(g, (xo + 0.008, ya + 0.012, zb + 0.32), (xo + 0.008, ya + 0.012, zb + 0.53), 4, (1, 0, 0), 0.0045)
    # tetik kablosu: solenoidden tamburun dış yüzüne, oradan göbeğe
    if upper:
        pts = [(x, dy + 0.032, zb - 0.052), (x, dy - 0.04, zb - 0.07), (x - 0.03, dy - 0.13, zb - 0.02), (DX1 + 0.012, dy - 0.20, zb + 0.08),
               (DX1 + 0.012, -0.05, -0.10), (DX1 + 0.012, 0.0, -0.082)]
    else:
        # alt silahın kablosu arka kapağın üstünden iç yana döner: 90°'de silahın arkası römork halkasına yaklaşır
        pts = [(x, dy + 0.032, zb - 0.050), (x - 0.02, dy + 0.065, zb - 0.035), (x - 0.066, dy + 0.035, zb + 0.10),
               (x - 0.09, dy + 0.02, zb + 0.22), (DX1 + 0.05, dy - 0.04, zb + 0.34), (DX1 + 0.025, -0.10, -0.12), (DX1 + 0.012, -0.075, -0.03)]
    armoured(g, pts, clips=((3, (1, 0, 0)),))
    with g.lvl(1):
        cyl(g, (DX1 + 0.012, pts[-1][1], pts[-1][2]), 0.010, 0.016, 'x', STEEL_C, STEEL, n=8)


def pitch(g):
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            drum(g)
            gun_side(g, True)
            gun_side(g, False)
    stop_lever(g)
    sight(g)


# ================================================================ geri tepen kısım: dört namlu
def recoil(g):
    for (x, dy, zb) in GUNS:
        z1 = zb + M2_L
        cylp(g, (x, dy, zb + 0.80), (x, dy, z1 - 0.035), 0.0222, BARC, STEEL, n=14, r2=0.0205)
        cylp(g, (x, dy, z1 - 0.035), (x, dy, z1), 0.0235, BARC, STEEL, n=14, caps=False)
        disc(g, (x, dy, z1), FRONT, 0.0235, r0=0.0068, n=14, col=BARC, cls=STEEL)
        disc(g, (x, dy, z1 - 0.004), FRONT, 0.0068, n=10, col=0x0C0C0C, cls=BLACK)


# ================================================================ boya kancası
def _box5(a):
    """Dokunun kendi ızgarasında 5×5 piksel ortalaması (_m3ht._box5)."""
    import numpy as np
    c = np.cumsum(np.cumsum(np.pad(a.astype(np.float64), ((3, 2), (3, 2))), 0), 1)
    return ((c[5:, 5:] - c[:-5, 5:] - c[5:, :-5] + c[:-5, :-5]) / 25.0).astype(np.float32)


def paint(P):
    """Mevzide yıpranmış Olive Drab (koşucunun genel eskitmesinden önce): gizli yüzlerin ortam gölgesi, römorkun yere yakın
    kenarında kurumuş çamur ve toprak, kriko tabanlarında toprak, yere yatırılmış lastiklerde koyu kauçuk ve toz, elle aşınan yerler
    (kollar, topuzlar, ayak demiri, sandık kapakları, kapak tutamakları), menteşelerin altından pas akıntısı, gövde yanlarında ve
    kalkanda üst kenardan inen ince pas ve kir izleri, üst sacda ve tablada köşe tozu ve postal izi, dört namlu ağzında is (koşucu
    yalnız TIP'i isler), namlu yataklarında barut kiri, boş kovan oluklarında is, namlularda ısı rengi, dişli yaylarda gres, akü
    kutuplarında beyaz-yeşil oksit, oturak bezinde oturma kiri, şarj motorunun egzozunda is ve yakıt ağzında leke; en sonda koşucunun
    dikey akıntısının yarısı geri alınır."""
    import numpy as np
    f32 = np.float32
    x, y, z = P.x, P.y, P.z
    ax = np.abs(x)
    cov = P.cover
    C = P.C
    L = lambda h: np.array(P.lin_hex(h), f32)
    near = lambda h: np.all(np.abs(C - L(h)) < 0.0004, axis=-1)
    base = cov & (P.pid == P.PID['base'])
    yawp = cov & (P.pid == P.PID['yaw'])
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    pc = cov & (P.cls == P.K.PAINT)
    hand = cov & near(HAND)
    tyre = cov & (P.pat == P.K.P_TYRE)
    batt = cov & near(BATT)
    lead = cov & near(LEAD)
    canv = cov & (P.cls == P.K.CANVAS)
    steel = cov & (P.cls == P.K.STEEL)
    nA = P.fbm(x * 5.3 + 1.7, y * 5.3 + 3.1, z * 5.3 + 5.3, 3)
    nB = P.fbm(x * 17 + 4.1, y * 17 + 1.9, z * 17 + 7.7, 3)
    nC = P.fbm(x * 1.3 + 9.1, y * 1.3 + 4.4, z * 1.3 + 2.2, 2)
    nD = P.fbm(x * 9.0 + 6.2, y * 9.0 + 2.8, z * 9.0 + 3.9, 3)
    up = np.clip((P.ny - 0.3) / 0.5, 0, 1)
    side = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    DUSTc, DRY, DRY2 = L(DUST), L(0x7C6C54), L(0x5C4E3E)

    # 0. gizli yüzler: başka parçanın altında kalan geniş yerler seyreltilmiş görünüşte kara leke olmasın (_m3ht.weather 0)
    hid = cov & (P.AO < 0.06) & (P.AOS < 0.05)
    big = hid & (_box5(hid) > 0.7)
    P.AO[big] = 0.80
    P.AOS[big] = 0.90

    # 1. ince toz örtüsü: römork ve dönen kısım daha çok, silahlar az; üst yüzlerde kalın
    veil = pc & (base | yawp)
    C = np.where(veil[..., None], P.mix(C, DUSTc, np.clip(0.02 + 0.04 * nC + 0.09 * up, 0, 0.14)), C)
    veilG = pc & gun
    C = np.where(veilG[..., None], P.mix(C, DUSTc, np.clip(0.02 + 0.04 * nC + 0.05 * up, 0, 0.10)), C)

    # 2. römorkun yere oturan alt kenarı: aşağıdan yukarı sönen toprak rengi, dipte kurumuş çamur benekleri; kriko tabanlarında toprak
    lowb = base & ~tyre & (y < 0.14)
    gA = np.clip((0.14 - y) / 0.13, 0, 1) ** 1.5 * (0.30 + 0.55 * nA) * (0.55 + 0.45 * side)
    lcol = P.mix(L(0x4A3E30), DRY2, np.clip(nC * 1.4 - 0.35, 0, 1)) * (0.88 + 0.24 * nB)[..., None]
    C = np.where(lowb[..., None], P.mix(C, lcol, np.clip(gA, 0, 0.35)), C)
    hgt = np.clip((0.07 - y) / 0.065, 0, 1)
    mudA = base & ~tyre & (y < 0.07) & ((nA * 0.6 + nB * 0.5) * hgt > 0.40)
    dry = P.mix(DRY2, DRY, np.clip(nC * 1.4 - 0.2, 0, 1))
    C = np.where(mudA[..., None], P.mix(C, dry, np.clip(0.55 + 0.4 * nB, 0, 0.9)), C)
    P.H = P.H + 0.0010 * mudA * nB
    feet = base & (y < 0.016) & (P.ny > 0.5)
    C = np.where(feet[..., None], P.mix(C, P.mix(DRY2, DRY, nB), np.clip(0.45 + 0.4 * nD, 0, 0.85)), C)

    # 3. yere yatırılmış lastikler: koyu kauçuk; toz oluklarda, üst yanakta ve yere değen alt kenarda
    if tyre.any():
        C = np.where(tyre[..., None], L(0x242321) * (0.88 + 0.24 * P.n2)[..., None], C)
        groove = np.clip((0.86 - P.AOS) / 0.3, 0, 1)
        nd = P.fbm(x * 9, y * 9, z * 9, 2)
        low = np.clip(1 - y / 0.05, 0, 1) ** 1.2 * (0.5 + 0.5 * nd)
        upf = np.clip((P.ny - 0.25) / 0.6, 0, 1) * (0.4 + 0.6 * nd)
        a_ = np.clip(0.45 * groove + 0.30 * low + 0.20 * upf + 0.05, 0, 0.7) * tyre
        C = P.mix(C, DUSTc * (0.72 + 0.2 * P.hi)[..., None], a_)
        P.cls[tyre] = P.K.EARTH
        P.GL = P.GL + 0.07 * tyre

    # 4. elle aşınan yerler: işaretli boya (HAND) ince, yer yer çıplak çelik; elin değdiği öbür yerlerde açılmış boya
    if hand.any():
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.2, 0, 1)
        C = np.where(hand[..., None], P.mix(C * 1.08, L(0x76787A) * (0.8 + 0.4 * P.hi)[..., None], 0.6 * w), C)
        P.GL = P.GL + 0.25 * hand * w
    worn = []
    for (gx, dy, zb) in GUNS:
        up_ = dy > 0
        cx = math.copysign(0.72 if up_ else 0.862, gx)
        worn.append((cx, T + (0.52 if up_ else 0.29) - 0.03, 0.165 if up_ else -0.115, 0.20))      # sandık kapağı
    for s in (1, -1):
        worn.append((s * 0.155, 1.171, 0.2305, 0.10))       # kapak tutamağı
        worn.append((s * 0.15, YP, 0.30, 0.12))             # menteşe önü, el dayanır
        worn.append((s * 0.236, 0.775, -0.375, 0.06))       # makara yatağı
    worn += [(0.0, 0.90, 0.06, 0.15), (0.0, YB, -0.50, 0.30), (0.0, YD, -0.30, 0.25)]
    for (cx, cy, cz, rr) in worn:
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        hw = pc & (d < rr) & (nB > 0.50 + 0.35 * d / rr)
        C = np.where(hw[..., None], P.mix(C, L(0x6E705A), 0.55), C)
        hw2 = hw & (nB > 0.74)
        C = np.where(hw2[..., None], L(0x5E5A52), C)

    # 5. menteşelerin altından pas akıntısı: arka ve ön erişim kapağı, alet kutusunun kapağı (dış yan)
    def drips(mask, u, top, n_, u0, u1, length):
        st = np.zeros_like(x)
        for k in range(n_):
            uk = u0 + (u1 - u0) * (k + 0.5) / n_
            g_ = np.exp(-((u - uk) / (0.008 + 0.010 * P.n1)) ** 2) * np.clip(1 - (top - y) / (length * (0.6 + 0.8 * P.n2)), 0, 1)
            st = np.maximum(st, g_ * (y < top))
        return mask * st
    rr = drips(pc & base & (P.nz < -0.8) & (z < -XB + 0.002) & (x > -0.40) & (x < -0.10), x, 0.230, 5, -0.39, -0.11, 0.16)
    rr = np.maximum(rr, drips(pc & base & (P.nz > 0.8) & (z > XB - 0.002) & (x > -0.46) & (x < -0.26), x, 0.220, 5, -0.45, -0.27, 0.15))
    rr = np.maximum(rr, drips(pc & base & (P.nx < -0.8) & (np.abs(x + 0.22) < 0.006) & (z > 0.61) & (z < 0.92), z, 0.212, 5, 0.62, 0.91,
                              0.14))
    C = P.mix(C, L(RUST) * (0.75 + 0.5 * P.hi)[..., None], np.clip(0.65 * rr, 0, 0.7))

    # 6. dik yüzlerde üst kenardan inen ince pas ve kir izleri: römork gövdesinin dört yanı, kalkanın dış yüzü, tamburların dış yüzü
    vert = pc & (np.abs(P.ny) < 0.3)
    stk = P.fbm(x * 26 + 1.3, y * 0.45 + 2.2, z * 26 + 4.1, 3)
    thinS = np.clip((stk - 0.58) / 0.1, 0, 1)
    wall = base & ((np.abs(ax - XB) < 0.004) | (np.abs(np.abs(z) - XB) < 0.004)) & (np.maximum(ax, np.abs(z)) < XB + 0.004)
    fallB = np.clip(1 - (YB - 0.012 - y) / 0.22, 0, 1) * (y < YB - 0.010)
    shf = yawp & (y > SH_Y0) & (y < YP) & (np.hypot(x, z - 0.15) > 0.30) & (z > SH_ZR - 0.01)
    fallS = np.clip(1 - (YP - y) / 0.36, 0, 1)
    rD = np.sqrt((y - T) ** 2 + z ** 2)
    drm = gun & (np.abs(ax - DX1) < 0.004) & (rD < DR)
    fallD = np.clip(1 - (T + np.sqrt(np.clip(DR * DR - z * z, 0, None)) - y) / 0.30, 0, 1)
    fall = np.where(wall, fallB, np.where(shf, fallS, np.where(drm, fallD, 0))) ** 1.2
    sA = vert * thinS * fall
    rustS = sA * (nA > 0.45)
    C = P.mix(C, L(RUST) * (0.85 + 0.3 * nB)[..., None], np.clip(0.6 * rustS, 0, 0.6))
    C = P.mix(C, L(0x3A3426), np.clip(0.32 * sA * (nA <= 0.45), 0, 0.32))

    # 7. üst sacda ve tablada köşe tozu, ayak izi kiri; arka rafta toz
    deckm = pc & (base | yawp) & (P.ny > 0.7) & (y < YD + 0.03)
    corner = np.clip((0.92 - P.AOS) / 0.35, 0, 1)
    dA = np.clip(corner * (0.40 + 0.6 * nB) + 0.15 * np.clip((nC - 0.45) / 0.3, 0, 1) * (0.5 + 0.5 * nA), 0, 0.7)
    C = np.where(deckm[..., None], P.mix(C, DUSTc * (0.9 + 0.2 * nB)[..., None], dA), C)
    boot = pc & (base | yawp) & (P.ny > 0.8) & (y < YD + 0.03) & (nB > 0.55) & (nA > 0.45)
    C = np.where(boot[..., None], P.mix(C, L(0x4A463A), np.clip((nB - 0.55) / 0.2, 0, 1) * 0.5), C)

    # 8. öbür üç namlunun ağız isi (koşucu yalnız TIP'i isler); namlu yataklarında barut kiri; boş kovan oluklarında is;
    #    namlularda ısı rengi (yatak ile ağız arasında)
    for tp in TIPS[1:]:
        tw = np.array(PITCH) + np.array(tp)
        d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d2 / SOOT, 0, 1) ** 1.5 * gun
        C = P.mix(C, L(0x17150F), (0.85 * s2)[..., None])
    for (gx, dy, zb) in GUNS:
        da = np.sqrt((x - gx) ** 2 + (y - T - dy) ** 2)
        jk = gun & (da < 0.045) & (z > zb + 0.60) & (z < zb + 0.85)
        C = np.where(jk[..., None], P.mix(C, L(0x1A1916), np.clip(0.25 + 0.35 * nB, 0, 0.55)), C)
        ch = gun & (ax > abs(gx) - 0.04) & (ax < abs(gx) + 0.04) & (y > T + dy - 0.17) & (y < T + dy - 0.10) & (z > zb + 0.42) & \
            (z < zb + 0.56) & (x * gx > 0)
        C = np.where(ch[..., None], P.mix(C, L(0x221F1A), np.clip(0.35 + 0.4 * nD, 0, 0.7)), C)
        brl = gun & (da < 0.03) & (z > zb + 0.85) & (z < zb + M2_L - 0.10)
        ht = np.clip((z - zb - 0.85) / 0.35, 0, 1) * np.clip((zb + M2_L - 0.10 - z) / 0.40, 0, 1)
        C = np.where(brl[..., None], P.mix(C, L(0x3A3440), 0.28 * ht * np.clip(nA + 0.2, 0, 1)), C)

    # 9. dişli yaylar ve pinyonlar: koyu gres (OIL koşucuda koyulaştırır ve parlatır)
    rg = steel & gun & (ax > 0.355) & (ax < 0.405) & (rD > DR - 0.012) & (rD < DR + 0.02)
    pin = steel & yawp & (np.sqrt((ax - 0.38) ** 2) < 0.025) & (np.hypot(y - (T - 0.3655), z) < 0.03)
    gm = rg | pin
    C = np.where(gm[..., None], P.mix(C, L(0x2A2720), np.clip(0.45 + 0.3 * nB, 0, 0.75)), C)
    P.OIL = np.maximum(P.OIL, 0.6 * gm * np.clip(0.5 + nA, 0, 1))

    # 10. aküler: kapta toz, kutup başlarında ve tapaların çevresinde beyaz-yeşil oksit
    if batt.any() or lead.any():
        C = np.where((batt & (P.ny > 0.8))[..., None], P.mix(C, DUSTc, np.clip(0.10 + 0.15 * nC, 0, 0.25)), C)
        posts = [(xa + 0.049, 0.63, zz) for xa in (0.036, 0.146) for zz in (-0.62, -0.46)]
        crust = np.zeros_like(x)
        for (px, py, pz) in posts:
            d = np.sqrt((x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2)
            crust = np.maximum(crust, np.clip(1 - d / 0.030, 0, 1))
        cm = (batt | lead) & (crust > 0) & (nB > 0.45)
        C = np.where(cm[..., None], P.mix(C, L(0xA9AE9C) * (0.85 + 0.3 * P.hi)[..., None], np.clip(crust * 0.8, 0, 0.7)), C)

    # 11. oturak bezi: oturulan orta yerde koyu kir ve parlama, kenarlarda toz
    if canv.any():
        sitm = canv & (z > -0.30) & (z < 0.04) & (y < 0.60)
        C = np.where(sitm[..., None], P.mix(C, L(0x463E31), np.clip(0.25 + 0.3 * nB, 0, 0.5)), C)
        P.GL = P.GL + 0.06 * sitm
        C = np.where(canv[..., None], P.mix(C, DUSTc, np.clip(0.06 + 0.12 * nC * up, 0, 0.2)), C)

    # 12. şarj motoru: egzoz ağzının çevresinde is, susturucuda ısı kahvesi, yakıt ağzının altında koyu parlak leke
    ex0 = np.array([-0.18, 0.52, -0.67])
    d = np.sqrt((x - ex0[0]) ** 2 + ((y - ex0[1]) * 1.3) ** 2 + (z - ex0[2]) ** 2)
    sootE = yawp & (d < 0.11)
    C = np.where(sootE[..., None], P.mix(C, L(0x1A1714), np.clip(np.clip(1 - d / 0.11, 0, 1) ** 1.3 * (0.6 + 0.5 * nB), 0, 0.85)), C)
    mfl = yawp & steel & (np.hypot(x + 0.18, y - 0.58) < 0.025) & (z < -0.60) & (z > -0.66)
    C = np.where(mfl[..., None], P.mix(C, L(0x5A4430) * (0.85 + 0.3 * nB)[..., None], np.clip(0.35 + 0.4 * nA, 0, 0.7)), C)
    fz = np.sqrt((x + 0.12) ** 2 + (z + 0.62) ** 2)
    fuel = yawp & (y > 0.60) & (y < 0.68) & (fz < 0.045 + 0.03 * P.n1)
    C = np.where(fuel[..., None], P.mix(C, L(0x2B2518), 0.35), C)
    P.GL = P.GL + 0.2 * fuel

    # 13. koşucunun dikey akıntısının yarısı geri alınır (_m3ht.weather 9: uzun düz levhada oluklu sac gibi duruyordu)
    painted = cov & ((P.cls == P.K.PAINT) | (P.cls == P.K.BLACK))
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk0 = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dark = 0.26 * WEAR * sd * np.clip((stk0 - 0.47) / 0.22, 0, 1) * painted
    C = C / (1 - 0.5 * dark)[..., None]
    P.C = C


def oil_spots(g):
    """Yağ ve gres (dünya koordinatı, dinlenme duruşu): muylu yatakları, pinyonlar, kriko kremayerleri, silahların muylu blokları ve
    kapakları, taret halkasından taşan gres, ön kriko, mapa, şarj motoru."""
    for s in (1, -1):
        g.oil.append(((s * 0.252, T, 0.0), 0.09))
        g.oil.append(((s * 0.38, T - 0.3655, 0.0), 0.08))
        for yy in (0.14, 0.30, 0.46):
            g.oil.append(((s * 0.635, yy, -0.76), 0.07))
    for (gx, dy, zb) in GUNS:
        g.oil.append(((gx, T + dy, zb + 0.60), 0.10))
        g.oil.append(((gx, T + dy + 0.05, zb + 0.45), 0.07))
    for k in range(8):
        a = 2 * math.pi * (k + 0.3) / 8
        g.oil.append(((0.55 * math.sin(a), 0.40, 0.55 * math.cos(a)), 0.07))
    g.oil += [((-0.11, 0.20, 0.99), 0.07), ((-0.11, 0.38, 0.99), 0.07), ((0.0, 0.39, 2.11), 0.08), ((-0.15, 0.50, -0.54), 0.10)]


def build(g):
    oil_spots(g)
    with g.part('base'):
        base(g)
    with g.part('yaw'):
        yaw(g)
    with g.part('pitch'):
        pitch(g)
    with g.part('recoil'):
        recoil(g)
