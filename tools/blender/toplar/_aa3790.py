# aa37 ve aa90 için ortak yardımcılar (2026-12-23 yeniden kurulum). Çoğu aa20.py'den aynen alındı (Split, Drop, tag1, edge_band,
# lathe_arcs, tube_segs, open_box, fillet_poly, knob, wedge, counted), etek (band) aa76.py'den. Muylu ekseni T ile verilir:
# topun modülü set_T(ty, tz) çağırır.
import math
import bmesh
from mathutils import Vector, Matrix
from toplar_kit import *  # noqa: F401,F403
import toplar_kit as _K

# Boyalı yapıdaki somun ve cıvatalar topla birlikte boyalıdır (kitin varsayılanı çelik).
kit_hexnut, kit_bolt_ring, kit_bolt_line = _K.hexnut, _K.bolt_ring, _K.bolt_line


def hexnut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=True, lvl=2):
    kit_hexnut(g, c, normal, s, h=h, col=col, cls=cls, washer=washer, lvl=lvl)


def bolt_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    kit_bolt_ring(g, c, axis, R, n, s, col=col, cls=cls, a0=a0, lvl=lvl, washer=washer)


def bolt_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    kit_bolt_line(g, p0, p1, n, normal, s, col=col, cls=cls, lvl=lvl)


class Split:
    """Kitin parçasını keskin kenarlarından (normaller arası açı > deg) kopuk parçalar olarak ekler: ince kapalı levhada orta ve
    uzak görünüşün seyreltmesi iki yüzü birleştirip birini atmasın (aa57 dersi)."""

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
    """Kitin parçasını verilen yönlere bakan düz yüzleri silinmiş olarak ekler (gizli yüz: pişirmede kara kalır, uzak görünüşte
    açığa çıkar). Yönler geçerli dönüşümden önceki (yerel) eksende."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def tag1(g, c, normal, up, w, h, rivets=True, lvl=1):
    """Künye levhası düzey 1'de, perçinleri düzey 2'de; levhanın arka yüzü silinir (aa20)."""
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


def inside(poly, u, v):
    """(u, v) noktası çokgenin içinde mi (çift-tek kuralı)."""
    c = False
    m = len(poly)
    for i in range(m):
        u1, v1 = poly[i]
        u2, v2 = poly[(i + 1) % m]
        if (v1 > v) != (v2 > v) and u < u1 + (v - v1) * (u2 - u1) / (v2 - v1):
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
    """Levha kenarının flanşı (aa20): (z, y) çizgisi boyunca x'te xa..xb, kalınlığı t. poly ve px verilirse kenarı saran açık
    "∩" kabuk (levhanın içinde kalan yüz yok)."""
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
        if inside(poly, mid.z, mid.y):
            o = -o
        A, B = r[0] - d * h, r[-1] + d * h

        def V_(base, x, off):
            return (x, base.y + o.y * off, base.z + o.z * off)

        q = [([V_(A, lo, h), V_(B, lo, h), V_(B, hi, h), V_(A, hi, h)], o),
             ([V_(A, lo, -h), V_(B, lo, -h), V_(B, lo, h), V_(A, lo, h)], -X),
             ([V_(A, hi, -h), V_(B, hi, -h), V_(B, hi, h), V_(A, hi, h)], X),
             ([V_(A, lo, -h), V_(B, lo, -h), V_(B, plo, -h), V_(A, plo, -h)], -o),
             ([V_(A, phi, -h), V_(B, phi, -h), V_(B, hi, -h), V_(A, hi, -h)], -o)]
        quads(g, q, col, cls, lvl)
        for (E, out, end) in ((A, -d, i == 0), (B, d, i == len(runs) - 1)):
            if end:
                quads(g, [([V_(E, lo, -h), V_(E, plo, -h), V_(E, plo, 0.0), V_(E, lo, 0.0)], out),
                          ([V_(E, lo, 0.0), V_(E, plo, 0.0), V_(E, plo, h), V_(E, lo, h)], out),
                          ([V_(E, phi, -h), V_(E, hi, -h), V_(E, hi, 0.0), V_(E, phi, 0.0)], out),
                          ([V_(E, phi, 0.0), V_(E, hi, 0.0), V_(E, hi, h), V_(E, phi, h)], out),
                          ([V_(E, plo, 0.0), V_(E, phi, 0.0), V_(E, phi, h), V_(E, plo, h)], out)], col, cls, lvl)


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


def bend(pts, r, n=3):
    """Çokgen çizginin iç köşelerini r yarıçapla yuvarlar (boru büküm yeri)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b = (P[i - 1] - P[i]), (P[i + 1] - P[i])
        d = min(r, a.length * 0.45, b.length * 0.45)
        A, B = P[i] + a.normalized() * d, P[i] + b.normalized() * d
        for k in range(n + 1):
            t = k / n
            out.append(A * ((1 - t) ** 2) + P[i] * (2 * (1 - t) * t) + B * (t * t))
    out.append(P[-1])
    return [tuple(p) for p in out]


def open_box(g, x0, x1, y0, y1, z0, z1, t, col=None, cls=PAINT, pat=None, lvl=None):
    """Üstü açık ince duvarlı kutu: dış kabuk + kenar bir ada, iç astar ayrı ada (aa76)."""
    X0, X1, Z0, Z1, yb = x0 + t, x1 - t, z0 + t, z1 - t, y0 + t

    def shell_(qs):
        bm = bmesh.new()
        for ps, out in qs:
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


def band(g, pts, y0, y1, col=None, cls=PAINT, lvl=None, pat=None):
    """Tek yüzlü dik etek (aa76): (x, z) çizgisi boyunca y0..y1, yüzler dışa (merkezden uzağa) bakar."""
    bm = bmesh.new()
    lo = [bm.verts.new((p[0], y0, p[1])) for p in pts]
    hi = [bm.verts.new((p[0], y1, p[1])) for p in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.z * c.z < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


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


# ---------------------------------------------------------------- muylu çevresinde açılar
T = {'y': 1.0, 'z': 0.0}


def set_T(ty, tz):
    T['y'], T['z'] = ty, tz


def phi_pt(R, phi, cz=None, cy=None):
    """Muylu (ya da verilen merkez) çevresinde φ açılı nokta (z, y): 0 arka, 90 üst, 180 ön, 270 alt."""
    cz = T['z'] if cz is None else cz
    cy = T['y'] if cy is None else cy
    a = math.radians(phi)
    return (cz - R * math.cos(a), cy + R * math.sin(a))


def arcT(R, a0, a1, n, cz=None, cy=None):
    return [phi_pt(R, a0 + (a1 - a0) * k / n, cz, cy) for k in range(n + 1)]


def cradle_at(dy, dz, th):
    """Beşik noktası (muyluya göre dy, dz) th derece yükselişte: muyluya göre (dy', dz')."""
    a = math.radians(th)
    return dy * math.cos(a) + dz * math.sin(a), -dy * math.sin(a) + dz * math.cos(a)


def knob(g, c, axis, r, h, col=BLACK_C, cls=BLACK, lvl=None):
    """Tırtıllı düğme: c tabanın ortası, axis dışa."""
    with g.at(Tr(*c) @ frame(axis)):
        cyl(g, (0, 0, h * 0.5), r, h, 'z', col, cls, n=14, pat=P_KNURL, lvl=lvl, bev=r * 0.1)
        cyl(g, (0, 0, h + 0.002), r * 0.55, 0.004, 'z', col, cls, n=10, lvl=lvl)


def wedge(g, p0, p1, w, b0, t0, b1, t1, col=None, cls=PAINT, lvl=None, drop=False):
    """Döküm kaburga (aa20): (x, z) düzleminde p0'dan p1'e, eni w; p0 ucunda y b0..t0, p1 ucunda b1..t1. drop: alt yüz silinir."""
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


def beam(g, p0, p1, w, h, col=None, cls=PAINT, bev=0.006, up=(0, 1, 0), lvl=None, pat=None, caps=True):
    """Dikdörtgen kesitli kiriş p0→p1 (eni w yana, boyu h up yönünde)."""
    sweep(g, [p0, p1], [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], col, cls, caps=caps, lvl=lvl, pat=pat,
          up=up)


def hwheel(g, c, axis, R, spokes=4, rim=None, hub=None, col=None, cls=PAINT, rim_col=None, rim_cls=None, lvl=None, dished=0.0,
           a0=None, grip=None, grip_r=None, grip_a=0.0, n=None):
    """El çarkı (kitin handwheel'inin değişkeni): tırtıllı jant, yassı oval kollar, göbek ve göbek somunu; grip = jantta dışa
    (axis yönüne) bakan döner tutamağın boyu (None: yok), grip_a tutamağın açısı (yerel x'ten, radyan). a0: kolların ilk açısı."""
    rim = rim or max(0.008, R * 0.09)
    hub = hub or max(0.018, R * 0.22)
    a0 = math.pi / spokes if a0 is None else a0
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        torus(g, (0, 0, dished), 'z', R, rim, rim_col if rim_col is not None else col, rim_cls or cls, n=n or max(18, int(R * 130)), m=8,
              pat=P_KNURL, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(0.0, -rim * 1.6), (hub * 0.8, -rim * 1.6), (hub, -rim * 1.2), (hub, rim * 1.4), (hub * 0.85, rim * 1.8),
                                  (0.0, rim * 1.8)], col, cls, n=14, lvl=lvl)
        cyl(g, (0, 0, rim * 1.8 + rim * 0.4), hub * 0.5, rim * 0.8, 'z', STEEL_C, STEEL, n=6, lvl=lvl, bev=0.001)
        for k in range(spokes):
            a = a0 + 2 * math.pi * k / spokes
            p0 = Vector((hub * 0.85 * math.cos(a), hub * 0.85 * math.sin(a), 0))
            p1 = Vector(((R - rim * 0.6) * math.cos(a), (R - rim * 0.6) * math.sin(a), dished))
            sweep(g, [p0, p1], [(-rim * 0.9, -rim * 0.5), (rim * 0.9, -rim * 0.5), (rim * 0.9, rim * 0.5), (-rim * 0.9, rim * 0.5)],
                  col, cls, up=(0, 0, 1), lvl=lvl)
        if grip:
            hp = Vector((R * math.cos(grip_a), R * math.sin(grip_a), dished))
            gr = grip_r or rim * 1.05
            cylp(g, hp, hp + Vector((0, 0, rim * 1.8)), rim * 0.55, STEEL_C, STEEL, n=8, lvl=lvl)
            lathe(g, (0, 0, 0), 'z', [(0.0, rim * 1.6), (gr * 0.9, rim * 1.6), (gr, rim * 2.2), (gr * 1.04, rim * 1.6 + grip * 0.5),
                                      (gr, rim * 1.6 + grip - 0.006), (gr * 0.7, rim * 1.6 + grip), (0.0, rim * 1.6 + grip)],
                  BLACK_C, BLACK, n=10, M=Tr(hp.x, hp.y, hp.z), lvl=lvl)


TRI = []


def counted(g, fn, *a):
    """Alt kurulumun üçgen sayısını not eder (bütçe dökümü)."""
    t0 = g.tris()
    fn(g, *a)
    TRI.append((fn.__name__ + ('' if not a else str(a[0])), g.tris() - t0))


def report_tris(tag_):
    print(tag_ + ' DOKUM ' + ' '.join(f'{n}={t}' for n, t in sorted(TRI, key=lambda x: -x[1])))
    del TRI[:]
