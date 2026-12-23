# Alman yarım paletlileri ve hafif tankları için ortak parçalar (2026-12-23): Sd.Kfz. 251/21 (sdkfz251), Sd.Kfz. 6/2
# (sdkfz62) ve Flakpanzer I (flakpz1) bu modülü alır:
#     import os, sys
#     sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
#     import _dhalb as H
# Eksenler aracın: x yan (+x aracın solu), y yukarı, z ileri; yer y=0 (paletin ve lastiğin altı); köken silahın dönüş ekseni.
#   - Bağlantı elemanları (aracın boyasında somun, perçin, kaynak dikişi), tek yüzlü levha, ince sac, gövde kabuğu yardımcıları.
#   - Yarım palet (Schachtellaufwerk): pim çizgisi (zincir dişlisi, iç içe tekerler, avara), yağlı iğne yataklı bakla (iç yüzde
#     kılavuz-sürüş dişi, dış yüzde cıvatalı lastik takoz, yanlarda menteşe gözleri, pim uçlarında gres nipeli), iç içe geçen
#     çift diskli pres tekerler (dış sıra delikli disk, iç sıra kaburgalı disk), makaralı zincir dişlisi, avara, salıncak kollar.
#   - Lastikli ön teker (Gelände deseni), Bosch karartma farı, Notek, stop lambası, ayna, kazma, kürek, balta, levye, tel makası,
#     kriko, yangın söndürücü, 20 litrelik Wehrmacht bidonu ve askısı, kayış.
#   - Boyama yardımcıları (araç modülünün paint kancası çağırır): yumuşak kenarlı püskürtme kamuflaj (Dunkelgelb üstüne Olivgrün
#     ve Rotbraun), düz Dunkelgrau ton oynaması, Balkenkreuz (dönemine göre), egzoz isi, yürüyüş takımında çamur, palet yüzleri.
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from toplar_kit import *

UP, DOWN, FWD, BACK, LEFT, RIGHT = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)

# ---------------------------------------------------------------- işaret renkleri (paint kancası tanır)
TRACK_C = 0x3D3934      # palet baklası (boyasız manganlı döküm çelik, paslı)
TRACKW_C = 0x5E584E     # baklanın sürtünen yüzleri (kılavuz dişinin ucu, pim gözleri): parlamış çelik
PAD_C = 0x232220        # lastik takoz
MUF_C = 0x5B4030        # susturucu ve egzoz borusu (ısıdan yanmış boya, pas)
WOOD2_C = 0x7A6446      # alet sapı (dişbudak)
LENS_C = 0xC9CBC4       # far camı
RED_C = 0x8E1C14        # stop camı
AMBER_C = 0xB06A1A      # sinyal camı
TYRE_C = 0x1E1F1F       # lastik
CAN_C = None            # bidon: aracın boyasında (1944'te Dunkelgelb, öncesi Dunkelgrau)


# ================================================================ bağlantı elemanları
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı (aracın boyasında): c yüzeyde, normal dışa, s anahtar ağzı."""
    h = h or s * 0.55
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        b = 0.0
        if washer:
            cyl(g, (0, 0, h * 0.12), s * 0.82, h * 0.24, 'z', col, cls, n=10)
            b = h * 0.24
        cyl(g, (0, 0, b + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=6)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2, washer=False):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl, washer=washer)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nn = M.to_3x3() @ Vector((0, 0, 1))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), tuple(nn), s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yassı başlı perçin ya da kaynaklı tapa."""
    with g.lvl(lvl), g.at(Tr(*c) @ frame(normal)):
        lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.8, r * 0.38), (0.0, r * 0.6)], col, cls, n=6)


def rv_line(g, p0, p1, n, normal, r=0.008, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, (k + 0.5) / n)), normal, r, col, cls, lvl)


def weld(g, pts, r=0.006, col=None, lvl=1):
    """Kaynak dikişi: levha birleşiminde yarı gömük tırtıklı boncuk (P_WELD)."""
    tube(g, pts, r, col, PAINT, n=5, caps=False, lvl=lvl, pat=P_WELD)


class Drop:
    """Kitin biçimini verilen yönlere bakan yüzleri atılmış olarak ekler (başka bir yüzeye oturan gizli taban)."""

    def __init__(self, g, *dirs, th=0.95):
        self._g, self._dirs, self._th = g, [Vector(d).normalized() for d in dirs], th

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        M3 = self._g.Ms[-1].to_3x3()
        dead = [f for f in bm.faces if any((M3 @ f.normal).normalized().dot(d) > self._th for d in self._dirs)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
        self._g.put(bm, *a, **k)


# ================================================================ yüz ve levha yardımcıları
def _orient(bm, want):
    bm.normal_update()
    for f in bm.faces:
        d = want(f.calc_center_median(), f.normal)
        if d is not None and f.normal.dot(Vector(d)) < 0:
            f.normal_flip()


def _plane_basis(pts, out):
    n = Vector(out).normalized()
    P = [Vector(p) for p in pts]
    u = None
    for i in range(1, len(P)):
        d = P[i] - P[0]
        d = d - n * d.dot(n)
        if d.length > 1e-6:
            u = d.normalized()
            break
    v = n.cross(u)
    return P, n, u, v


def poly(g, pts, out, col=None, cls=PAINT, pat=None, lvl=None, holes=()):
    """Tek yüzlü düz çokgen (içbükey olabilir, delikli olabilir), out yönüne bakar. Noktalar aynı düzlemde."""
    P, n, u, v = _plane_basis(pts, out)
    loops = [P] + [[Vector(p) for p in h] for h in holes]
    o = P[0]
    flat_ = [[Vector(((p - o).dot(u), (p - o).dot(v), 0)) for p in lp] for lp in loops]
    tris = tessellate_polygon(flat_)
    bm = bmesh.new()
    allp = [p for lp in loops for p in lp]
    vs = [bm.verts.new(tuple(p)) for p in allp]
    for t in tris:
        try:
            f = bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    loose = [vv for vv in bm.verts if not vv.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    g.put(bm, col, cls, pat, lvl=lvl)


def quad(g, a, b, c, d, out, col=None, cls=PAINT, pat=None, lvl=None):
    poly(g, [a, b, c, d], out, col, cls, pat, lvl)


def strip(g, A, B, out=None, col=None, cls=PAINT, pat=None, lvl=None, closed=False, cen=None):
    """İki eş noktalı çizgi arasında şerit (tek yüz). out: sabit yön ya da None (cen'den dışa)."""
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    n = len(A)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        try:
            bm.faces.new((va[i], va[j], vb[j], vb[i]))
        except ValueError:
            pass
    if out is not None:
        _orient(bm, lambda p, nn: out)
    elif cen is not None:
        cc = Vector(cen)
        _orient(bm, lambda p, nn: p - cc)
    g.put(bm, col, cls, pat, lvl=lvl)


def slab(g, pts, out, t, col=None, cls=PAINT, pat=None, lvl=None, inner_col=None, edge=True):
    """Kalın düz levha (küçük parçalar için): pts dış yüz, içe t kalınlık. Dış ve iç yüz ve kenar ayrı adalar."""
    n = Vector(out).normalized()
    P = [Vector(p) for p in pts]
    Q = [p - n * t for p in P]
    poly(g, P, n, col, cls, pat, lvl)
    poly(g, Q, -n, col if inner_col is None else inner_col, cls, None, lvl)
    if edge:
        cen = sum(P, Vector()) / len(P) - n * t / 2
        strip(g, P, Q, None, col, cls, None, lvl, closed=True, cen=cen)


def loft(g, A, B, col=None, cls=PAINT, caps=(True, True), pat=None, lvl=None, drop=(), th=0.999):
    """İki kesitten dışbükey gövde (aynı sayıda nokta, aynı sırada); drop: atılacak yüz yönleri."""
    bm = bmesh.new()
    va = [bm.verts.new(tuple(p)) for p in A]
    vb = [bm.verts.new(tuple(p)) for p in B]
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    if caps[0]:
        bm.faces.new(va[::-1])
    if caps[1]:
        bm.faces.new(vb)
    cen = (sum((Vector(p) for p in A), Vector()) + sum((Vector(p) for p in B), Vector())) / (2 * n)
    _orient(bm, lambda p, nn: p - cen)
    if drop:
        bm.normal_update()
        dead = [f for f in bm.faces if any(f.normal.dot(Vector(d).normalized()) > th for d in drop)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context='FACES')
    g.put(bm, col, cls, pat, lvl=lvl)


def lathe_o(g, c, axis, prof, out, col=None, cls=PAINT, n=24, lvl=None, pat=None, closed=False, a0=0.0, a1=None, wc=None):
    """Kitin lathe'i, yüzleri belli yöne çevrilmiş. out: 'ax+' / 'ax-' (eksen yönüne), 'rad' / 'rad-' (eksenden dışa / içe),
    'auto' (kapalı profil). a0..a1: yalnız bir yay (radyan)."""
    bm = bmesh.new()
    full = a1 is None
    a1_ = 2 * math.pi if full else a1
    rings = []
    for (r, t) in prof:
        if r < 1e-7:
            rings.append([bm.verts.new((0, 0, t))])
        else:
            cnt = n if full else n + 1
            rings.append([bm.verts.new((r * math.cos(a0 + (a1_ - a0) * k / n), r * math.sin(a0 + (a1_ - a0) * k / n), t)) for k in range(cnt)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
    for i, j in pairs:
        A, B = rings[i], rings[j]
        if len(A) == 1 and len(B) == 1:
            continue
        m = len(A) if len(A) > 1 else len(B)
        steps = m if full else m - 1
        for k in range(steps):
            k2 = (k + 1) % m
            try:
                if len(A) == 1:
                    bm.faces.new((A[0], B[k2], B[k]))
                elif len(B) == 1:
                    bm.faces.new((A[k], A[k2], B[0]))
                else:
                    bm.faces.new((A[k], A[k2], B[k2], B[k]))
            except ValueError:
                pass
    if out == 'ax+':
        _orient(bm, lambda p, nn: (0, 0, 1))
    elif out == 'ax-':
        _orient(bm, lambda p, nn: (0, 0, -1))
    elif out == 'rad':
        _orient(bm, lambda p, nn: (p.x, p.y, 0))
    elif out == 'rad-':
        _orient(bm, lambda p, nn: (-p.x, -p.y, 0))
    else:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    M = Tr(*c) @ (AXIS[axis] if isinstance(axis, str) else frame(axis))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    g.put(bm, col, cls, pat, wc, lvl)


def disc(g, c, axis, r, col=None, cls=PAINT, n=16, lvl=None, out=True, r0=0.0):
    """Tek yüzlü daire ya da halka (r0 iç yarıçap), eksen yönüne bakar (out False: tersine)."""
    prof = [(r, 0.0), (r0, 0.0)] if r0 > 0 else [(r, 0.0), (0.0, 0.0)]
    lathe_o(g, c, axis, prof, 'ax+' if out else 'ax-', col, cls, n=n, lvl=lvl)


def ring_plate(g, c, axis, R, r, t, col=None, cls=PAINT, n=24, lvl=None, holes=(), pat=None):
    """Delikli halka levha: eksen axis, kalınlık t (c'nin iki yanına), dış R, iç r (0: dolu), holes [(açı, uzaklık, yarıçap, kenar)]."""
    outer = circle(0, 0, R, n)
    hl = []
    if r > 0:
        hl.append(circle(0, 0, r, max(8, n // 2))[::-1])
    for (a, d, hr, m) in holes:
        cx, cy = d * math.cos(a), d * math.sin(a)
        hl.append(circle(cx, cy, hr, m)[::-1])
    with g.at(Tr(*c) @ frame(axis)):
        plate(g, outer, hl, -t / 2, t / 2, 'xy', col, cls, pat=pat, lvl=lvl)


def plane_M(o, u, v):
    """Yerel (a, b, c) → o + a·u + b·v + c·(u × v)."""
    o, u, v = Vector(o), Vector(u).normalized(), Vector(v).normalized()
    w = u.cross(v).normalized()
    M = Matrix.Identity(4)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2], M[r_][3] = u[r_], v[r_], w[r_], o[r_]
    return M


def mirror_x(pts):
    return [(-p[0], p[1], p[2]) for p in pts]


# ================================================================ palet geometrisi
def _tan(c1, r1, c2, r2):
    """Saat yönünün tersine dolanan kayışın iki çember arasındaki dış teğeti ((z, y) düzleminde)."""
    d = c2 - c1
    L = d.length
    dh = d / L
    s = max(-1.0, min(1.0, (r1 - r2) / L))
    cp = math.sqrt(1 - s * s)
    right = Vector((dh.y, -dh.x))
    nrm = right * cp + dh * s
    return c1 + nrm * r1, c2 + nrm * r2


def belt_loop(nodes, step=0.004):
    """Pim çizgisi (z, y): nodes [((z, y), yarıçap, sarkma)] saat yönünün tersine (altta öne, üstte arkaya)."""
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
        if da > 2 * math.pi - 1e-3:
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


class HT:
    """Bir yarım paletin ölçüleri (aracın sol yanı; sağı x aynası). Tekerler istasyon listesinde arkadan öne."""

    def __init__(self, **k):
        # Varsayılanlar: Sd.Kfz. 251 (araç modülü ezer)
        self.tx = 0.80             # palet ortası (x)
        self.tw = 0.28             # palet eni
        self.pitch = 0.14          # bakla adımı (yaklaşık; döngüye tam bakla sayısı sığdırılır)
        self.t_in = 0.020          # pim çizgisinden iç yüze (tekerlerin bastığı yüz)
        self.t_out = 0.018         # pim çizgisinden dış yüze (lastik takozun altı)
        self.pad = (0.20, 0.085, 0.030)   # lastik takoz: en, boy, kalınlık
        self.horn = (0.075, 0.030, 0.070)  # kılavuz dişi: yükseklik, en, taban boyu
        self.R = 0.27              # tekerin dış yarıçapı
        self.wy = 0.27 + 0.038     # teker merkezinin yüksekliği (yer y=0: R + t_in + t_out)
        self.disc_w = 0.050        # bir diskin bastığı genişlik
        self.planes = {'A': (0.098, -0.034), 'B': (0.034, -0.098)}   # disk düzlemleri (palet ortasından dışa +)
        self.stations = []         # [(z, sıra 'A'/'B')] arkadan öne
        self.sprocket = (1.0, 0.45, 0.26, 13)   # (z, y, pim çizgisi yarıçapı, makara sayısı)
        self.idler = (-2.0, 0.36, 0.25)          # (z, y, yarıçap)
        self.kappa = 0.5           # üst kolun sarkma eğriliği (1/m): iki destek arasında sarkma = kappa·L²/8
        self.top_support = None    # üst kolu taşıyanlar: None = tekerlerin tepesi (dönüş makarası yok), yoksa [(z, y, r)] makaralar
        self.lift = {}             # istasyon numarası → yukarı kayma (avara gibi yerden kalkık teker)
        self.arm_x = None          # salıncak kolunun düzlemi (x, sol yan); None: paletin iç kenarının 3 cm içi
        self.arm_dy, self.arm_dz = 0.07, 0.22   # kol mili tekere göre (yukarı, ileri): kol arkaya uzanır (sürüklenen kol)
        self.pivot_x = 0.50        # burulma çubuğu yatağının gövdeye girdiği x
        self.hub_to = None         # zincir dişlisi son tahrik gövdesinin gövdeye girdiği x (None: kısa)
        self.phase = 0.37          # baklaların döngüdeki kayması (bakla adımının kesri)
        self.__dict__.update(k)
        if self.arm_x is None:
            self.arm_x = self.tx - self.tw / 2 - 0.03

    def wheels(self):
        return [(z, self.wy + self.lift.get(i, 0.0), row) for i, (z, row) in enumerate(self.stations)]

    def _top(self, W, Rw, sc, sr, ic, ir, step):
        """Üst kol (z azalan, zincir dişlisinden avaraya): ağır zincir desteklerin üstünde yatar, aralarda sarkar. Destekler
        noktadır (teker ya da makara tepesi); şekil, kappa eğrilikli parabollerin desteklerin üstünden geçen en alçak zarfı:
        f = y − kappa·z²/2 dönüşümünde desteklerin üst dışbükey zarfı. Uçlar zincir dişlisine ve avaraya teğet."""
        k = self.kappa
        if self.top_support is None:
            circ = [(Vector((z, y)), Rw) for (z, y, _r) in W]
        else:
            circ = [(Vector((z, y)), r + self.t_in) for (z, y, r) in self.top_support]
        sup = [c + Vector((0, r)) for (c, r) in circ]

        def tang(c, r, Q, sgn):
            d = Q - c
            D = max(d.length, r + 1e-6)
            th = math.atan2(d.y, d.x) + sgn * math.acos(min(1.0, r / D))
            return th, c + r * Vector((math.cos(th), math.sin(th)))
        qf = max(sup, key=lambda p: p.x) if sup else ic + Vector((0, ir))
        qr = min(sup, key=lambda p: p.x) if sup else sc + Vector((0, sr))
        for _ in range(8):
            th_s, S = tang(sc, sr, qf, -1)
            th_i, I = tang(ic, ir, qr, +1)
            cand = sorted([p for p in sup if I.x + 0.02 < p.x < S.x - 0.02], key=lambda p: p.x)
            pts = [I] + cand + [S]
            f = [Vector((p.x, p.y - k * p.x * p.x / 2)) for p in pts]
            hull = []
            for i, p in enumerate(f):
                while len(hull) >= 2:
                    a, b = f[hull[-2]], f[hull[-1]]
                    if (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x) >= 0:
                        hull.pop()
                    else:
                        break
                hull.append(i)
            nf = pts[hull[-2]] if len(hull) > 2 else I
            nr = pts[hull[1]] if len(hull) > 2 else S
            if (nf - qf).length < 1e-7 and (nr - qr).length < 1e-7:
                break
            qf, qr = nf, nr
        hz = [f[i] for i in hull]
        out = []
        m = max(2, int((S.x - I.x) / step))
        for j in range(m):
            zz = S.x - (S.x - I.x) * j / m
            fy = hz[-1].y
            for a_, b_ in zip(hz[:-1], hz[1:]):
                if a_.x - 1e-9 <= zz <= b_.x + 1e-9:
                    fy = a_.y + (b_.y - a_.y) * (zz - a_.x) / max(1e-9, b_.x - a_.x)
                    break
            yy = fy + k * zz * zz / 2
            for (c, r) in circ:
                dz = zz - c.x
                if abs(dz) < r:
                    yy = max(yy, c.y + math.sqrt(r * r - dz * dz))
            out.append(Vector((zz, yy)))
        self.top_contacts = [pts[i] for i in hull[1:-1]]
        return out, th_s, th_i

    def loop(self, step=0.004):
        """Pim çizgisi (z, y), saat yönünün tersine: avaranın arkası, alt kol (tekerlerin altında, teğetlerle), zincir dişlisinin
        önü, üst kol (desteklerin üstünde sarkan)."""
        W = self.wheels()
        Rw = self.R + self.t_in
        sz, sy, sr, _ = self.sprocket
        iz, iy, Ri = self.idler
        sc, ic, ir = Vector((sz, sy)), Vector((iz, iy)), Ri + self.t_in
        C = [ic] + [Vector((z, y)) for (z, y, _r) in W] + [sc]
        R_ = [ir] + [Rw] * len(W) + [sr]
        tans = [_tan(C[i], R_[i], C[i + 1], R_[i + 1]) for i in range(len(C) - 1)]
        top, th_s, th_i = self._top(W, Rw, sc, sr, ic, ir, step)
        pts = []

        def ang(c, p):
            return math.atan2(p.y - c.y, p.x - c.x)

        def arc(c, r, a0, a1, big):
            da = (a1 - a0) % (2 * math.pi)
            if not big and da > math.pi:
                da = 0.0
            m = max(1, int(da * r / step))
            for kk in range(m):
                a = a0 + da * kk / m
                pts.append(Vector((c.x + r * math.cos(a), c.y + r * math.sin(a))))
        arc(ic, ir, th_i, ang(ic, tans[0][0]), True)
        for i in range(len(tans)):
            q0, q1 = tans[i]
            L = (q1 - q0).length
            m = max(1, int(L / step))
            for kk in range(m):
                pts.append(q0.lerp(q1, kk / m))
            ci, ri = C[i + 1], R_[i + 1]
            if i + 1 < len(C) - 1:
                arc(ci, ri, ang(ci, q1), ang(ci, tans[i + 1][0]), False)
            else:
                arc(sc, sr, ang(sc, q1), th_s, True)
        pts.extend(top)
        return pts

    def pins(self):
        pts = self.loop()
        L = loop_len(pts)
        N = max(8, int(round(L / self.pitch)))
        self.n_links, self.loop_len = N, L
        return resample(pts, N, self.phase), L / N


def _lframe(xc, p0, p1):
    """Bakla çerçevesi: yerel x enine (aracın x'i), y boyuna (p0→p1), z dışa (döngünün dışı). p (z, y)."""
    u = p1 - p0
    u.normalize()
    nn = Vector((u.y, -u.x))
    c = (p0 + p1) / 2
    M = Matrix.Identity(4)
    X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    return Tr(xc, c.y, c.x) @ M


def track(g, h, side=1):
    """Bir yanın paleti. Düzey 0: sürekli kuşak (dış, iç ve yan yüzler; bakla aralıkları kırık köşe); 1: lastik takozlar,
    kılavuz dişleri, yan gözler ve köprüler; 2: pim uçları, gres nipelleri, takoz cıvataları."""
    pins, P = h.pins()
    N = len(pins)
    xc = side * h.tx
    W = h.tw
    ti, to = h.t_in, h.t_out
    # ---- düzey 0: kuşak. Her pimde dış ve iç yüzün köşesi (pim çizgisinin normali boyunca)
    nrm = []
    for i in range(N):
        a, b = pins[i - 1], pins[(i + 1) % N]
        u = (b - a).normalized()
        nrm.append(Vector((u.y, -u.x)))
    def P3(i, off, x):
        p = pins[i] + nrm[i] * off
        return Vector((x, p.y, p.x))
    xo, xi = xc + side * W / 2, xc - side * W / 2
    for (off, sgn) in ((to, 1), (-ti, -1)):
        A = [P3(i, off, xo) for i in range(N)]
        B = [P3(i, off, xi) for i in range(N)]
        bm = bmesh.new()
        va = [bm.verts.new(tuple(p)) for p in A]
        vb = [bm.verts.new(tuple(p)) for p in B]
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((va[i], va[j], vb[j], vb[i]))
        bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median()
            # en yakın pimin normali (dış yüz dışa, iç yüz içe)
            k = min(range(N), key=lambda q: (pins[q].x - c.z) ** 2 + (pins[q].y - c.y) ** 2)
            d = Vector((0, nrm[k].y, nrm[k].x)) * sgn
            if f.normal.dot(d) < 0:
                f.normal_flip()
        g.put(bm, TRACK_C, PAINT)
    for xs, sx in ((xo, side), (xi, -side)):
        A = [P3(i, to, xs) for i in range(N)]
        B = [P3(i, -ti, xs) for i in range(N)]
        strip(g, A, B, (sx, 0, 0), TRACK_C, PAINT, closed=True)
    # ---- düzey 1–2: bakla ayrıntısı
    pw, pl, ph = h.pad
    hh, hw, hl = h.horn
    for i in range(N):
        p0, p1 = pins[i], pins[(i + 1) % N]
        L = (p1 - p0).length
        with g.at(_lframe(xc, p0, p1)):
            with g.lvl(1):
                # Lastik takoz (dış yüzde, baklanın ortasında)
                box(g, (0, 0, to + ph / 2 - 0.002), (pw, min(pl, L * 0.66), ph), PAD_C, RUBBER, bev=0.006)
                # Kılavuz ve sürüş dişi (iç yüzde, ortada): uca doğru daralan, ucu parlamış
                # prism 'zy': nokta (z, y) = (dışa, boyuna), x boyunca kalınlık
                prism(g, [(-ti + 0.002, -hl / 2), (-ti + 0.002, hl / 2), (-ti - hh, hl * 0.18), (-ti - hh, -hl * 0.18)],
                      -hw / 2, hw / 2, 'zy', TRACK_C, PAINT)
                box(g, (0, 0, -ti - hh + 0.004), (hw * 0.9, hl * 0.34, 0.008), TRACKW_C, PAINT)
                # Yan gözler: baklanın iki kenarında pimi taşıyan kalın göz (yandan bakınca boğumlu kenar)
                for sx in (-1, 1):
                    xe = sx * (W / 2 - 0.012)
                    cyl(g, (xe, -L / 2, 0), 0.021, 0.024, 'x', TRACK_C, PAINT, n=10)
                    box(g, (xe, 0, (to - ti) / 2), (0.022, L * 0.62, to + ti + 0.008), TRACK_C, PAINT, bev=0.004)
            with g.lvl(2):
                for sx in (-1, 1):
                    cyl(g, (sx * (W / 2 + 0.002), -L / 2, 0), 0.0105, 0.010, 'x', TRACKW_C, STEEL, n=8)
                    # Takoz cıvataları (h.pad_bolts=False: palet örtüsünün altında görünmeyen araçta atlanır)
                    if getattr(h, 'pad_bolts', True):
                        nut(g, (sx * pw * 0.32, 0, to + ph - 0.002), (0, 0, 1), 0.014, col=TRACKW_C, cls=STEEL, lvl=2)
                # Gres nipeli (dış pim ucunda)
                cyl(g, (side * (W / 2 + 0.010), -L / 2, 0), 0.004, 0.012, 'x', BRASS_C, BRASS, n=6)
    return pins, P


# ================================================================ iç içe tekerler, zincir dişlisi, avara
def _axle_M(c, out_x):
    """Teker çerçevesi: yerel z mil boyunca dışa (out_x), yerel x aracın +z'si, yerel y +y (açılar aracın (z, y) düzleminde)."""
    s = 1 if out_x > 0 else -1
    # sütunlar: yerel x → (0,0,1), yerel y → (0, s?, 0), yerel z → (s,0,0); sağ elli kalsın diye y işareti seçilir
    M = Matrix(((0, 0, s, 0), (0, s, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    return Tr(*c) @ M, s


def _hull2(pts):
    """Düzlemde dışbükey zarf (saat yönünün tersine)."""
    P = sorted(set((round(x, 7), round(y, 7)) for x, y in pts))
    if len(P) < 3:
        return P

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def tear_hole(a, r_out, r_big, r_in, r_small, n=8):
    """Damla delik: dışta büyük, içte (göbeğe doğru) küçük daire; ikisinin dışbükey zarfı. a açı (yerel x'ten)."""
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        pts.append((r_out * ca + r_big * math.cos(t), r_out * sa + r_big * math.sin(t)))
        pts.append((r_in * ca + r_small * math.cos(t), r_in * sa + r_small * math.sin(t)))
    return _hull2(pts)


def press_disc(g, c, out_x, R, w, style='holes', detail=True, rt=0.032, hub=True, lvl=None, tyre=0.0, hub_n=6):
    """Pres çelik teker diski: c bastığı yüzün ortası, mili x; dış yüzü out_x (+1/−1) yönünde.
    style 'holes': 8 yuvarlak delikli disk (dış sıra); 'ribs': 5 büyük delik ve aralarında kaburgalı disk (iç sıra);
    'tear': 8 damla delikli disk (uçları göbeğe; Sd.Kfz. 6 dış sıra); 'spoke': 6 pres kollu, kolların arasında yuvarlak
    delikli disk (Sd.Kfz. 6 iç sıra ve avara); 'plain': düz disk (görünmeyen arka diskler).
    tyre > 0: dışta o kalınlıkta dolu lastik bandaj (jant onun içinde). hub_n: göbek kapağının saplama sayısı.
    Düzey 0: jant halkası (ve bandaj), delikli gövde; 1: göbek, kaburgalar; 2: somunlar."""
    M, _s = _axle_M(c, out_x)
    l0 = lvl or 0
    Rs = R - tyre                      # çelik jantın dış yarıçapı
    with g.at(M):
        with g.lvl(l0):
            ch = 0.006
            if tyre > 0:
                # Dolu lastik bandaj (Vollgummi) çelik jantın üstünde; jantın kenarları bandajın yanlarına hafif taşar
                lathe(g, (0, 0, 0), 'z', [(Rs - 0.002, -w / 2 + 0.001), (R - 0.010, -w / 2 + 0.001), (R, -w / 2 + 0.011), (R, w / 2 - 0.011),
                                          (R - 0.010, w / 2 - 0.001), (Rs - 0.002, w / 2 - 0.001)], TYRE_C, RUBBER, n=32 if detail else 20,
                      closed=True)
                lathe(g, (0, 0, 0), 'z', [(Rs + 0.002, -w / 2 - 0.003), (Rs + 0.002, w / 2 + 0.003), (Rs - 0.006, w / 2 + 0.003),
                                          (Rs - rt, w / 2 - 0.004), (Rs - rt, -w / 2 + 0.004), (Rs - 0.006, -w / 2 - 0.003)], None, PAINT,
                      n=32 if detail else 20, closed=True)
            else:
                lathe(g, (0, 0, 0), 'z', [(R - ch, -w / 2), (R, -w / 2 + ch), (R, w / 2 - ch), (R - ch, w / 2), (R - rt, w / 2 - 0.004),
                                          (R - rt, -w / 2 + 0.004)], None, PAINT, n=32 if detail else 20, closed=True)
            zw = w * 0.18
            rh = 0.062
            hl = []
            if style == 'holes':
                for k in range(8):
                    a = 2 * math.pi * (k + 0.5) / 8
                    hl.append(circle(R * 0.6 * math.cos(a), R * 0.6 * math.sin(a), R * 0.155, 10 if detail else 8)[::-1])
            elif style == 'ribs':
                for k in range(5):
                    a = 2 * math.pi * (k + 0.5) / 5 + math.pi / 2
                    hl.append(circle(R * 0.6 * math.cos(a), R * 0.6 * math.sin(a), R * 0.2, 12 if detail else 8)[::-1])
            elif style == 'tear':
                for k in range(8):
                    a = 2 * math.pi * (k + 0.5) / 8
                    hl.append(tear_hole(a, Rs * 0.655, Rs * 0.15, Rs * 0.40, Rs * 0.07, 8 if detail else 6)[::-1])
            elif style == 'spoke':
                for k in range(6):
                    a = 2 * math.pi * (k + 0.5) / 6
                    hl.append(circle(Rs * 0.64 * math.cos(a), Rs * 0.64 * math.sin(a), Rs * 0.135, 10 if detail else 8)[::-1])
            hl.append(circle(0, 0, rh, 12)[::-1])
            plate(g, circle(0, 0, Rs - rt + 0.004, 32 if detail else 20), hl, zw - 0.003, zw + 0.003, 'xy', None, PAINT)
        if not detail:
            return
        with g.lvl(max(1, l0)):
            # Pres kenarı: jantla gövde arasında eğik bilezik (dışa)
            lathe_o(g, (0, 0, 0), 'z', [(Rs - rt + 0.002, zw + 0.003), (Rs - rt - 0.022, zw + 0.011), (Rs - rt - 0.034, zw + 0.003)],
                    'ax+', None, PAINT, n=32)
            if style == 'spoke':
                # Pres kollar: deliklerin arasında göbekten janta kabarık kaburga
                for k in range(6):
                    a = 2 * math.pi * k / 6
                    rr0, rr1 = rh + 0.010, Rs - rt - 0.026
                    prism(g, [(-(rr1 - rr0) / 2, -0.028), ((rr1 - rr0) / 2, -0.020), ((rr1 - rr0) / 2, 0.020), (-(rr1 - rr0) / 2, 0.028)],
                          zw + 0.003, zw + 0.013, 'xy', None, PAINT, M=Tr((rr0 + rr1) / 2 * math.cos(a), (rr0 + rr1) / 2 * math.sin(a), 0) @ Rz(a))
            if style == 'ribs':
                for k in range(5):
                    a = 2 * math.pi * k / 5 + math.pi / 2
                    rr0, rr1 = rh + 0.012, R - rt - 0.03
                    box(g, ((rr0 + rr1) / 2 * math.cos(a), (rr0 + rr1) / 2 * math.sin(a), zw + 0.009), (rr1 - rr0, 0.034, 0.012), None, PAINT,
                        M=Rz(a), bev=0.004)
                # Jantın içinde perçin halkası (diski janta tutturan)
                for k in range(16):
                    a = 2 * math.pi * (k + 0.5) / 16
                    rv(g, ((R - rt - 0.014) * math.cos(a), (R - rt - 0.014) * math.sin(a), zw + 0.003), (0, 0, 1), 0.007, lvl=2)
            if hub:
                lathe(g, (0, 0, 0), 'z', [(rh + 0.012, zw - 0.004), (rh + 0.012, zw + 0.012), (rh * 0.86, zw + 0.03), (rh * 0.62, zw + 0.046),
                                          (rh * 0.3, zw + 0.056), (0.0, zw + 0.058)], None, PAINT, n=16)
                nut_ring(g, (0, 0, zw + 0.012), 'z', rh * 0.98, hub_n, 0.019, a0=math.pi / 6, lvl=2)
                grease(g, (0, 0, zw + 0.058), (0, 0, 1), 0.007, lvl=2)


def station(g, h, z, y, row, side, detail=True):
    """Bir salıncak kolunun iki diski (Schachtellaufwerk), mili ve kolu. side +1 sol, −1 sağ.
    h.styles verilirse {'A': (dış disk, iç disk), 'B': (...)} biçimleri; h.tyre bandaj kalınlığı, h.hub_n göbek saplaması."""
    po, pi_ = h.planes[row]
    xc = side * h.tx
    xo, xin = xc + side * po, xc + side * pi_
    st = getattr(h, 'styles', None)
    if st:
        style_o, style_i = st[row]
    else:
        style_o = 'holes' if row == 'A' else 'ribs'
        style_i = 'plain' if row == 'B' else style_o
    ty, hn = getattr(h, 'tyre', 0.0), getattr(h, 'hub_n', 6)
    press_disc(g, (xo, y, z), side, h.R, h.disc_w, style_o, detail=detail, tyre=ty, hub_n=hn)
    press_disc(g, (xin, y, z), -side, h.R, h.disc_w, style_i, detail=False, lvl=1, tyre=ty)
    with g.lvl(1):
        # Teker mili kolun ucundan dışa; kol kendi düzleminde (x sabit) burulma çubuğu yatağına uzanır, yatak gövdeye girer
        xa = side * h.arm_x
        cylp(g, (xo - side * 0.01, y, z), (xa, y, z), 0.042, STEEL_C, STEEL, n=12)
        A = Vector((xa, y, z))
        B = Vector((xa, y + h.arm_dy, z + h.arm_dz))
        cylp(g, A, B, 0.034, None, PAINT, n=10, r2=0.04)
        cyl(g, A, 0.05, 0.05, 'x', None, PAINT, n=12)
        cylp(g, (xa + side * 0.03, B.y, B.z), (side * h.pivot_x, B.y, B.z), 0.06, None, PAINT, n=14)


def roller_sprocket(g, h, side, pins, detail=True):
    """Makaralı zincir dişlisi (önde): dışta 16 kaburgalı pres kapak ve büyük göbek kapağı, iki flanş arasında makaralar (bakla
    dişleri makaraların arasına girer), içte son tahrik gövdesi."""
    sz, sy, Rp, nr = h.sprocket
    xc = side * h.tx
    Rd = Rp - h.t_in - 0.010          # flanşların dış yarıçapı (pim çizgisinin içinde)
    Rr = Rp - h.t_in - h.horn[0] * 0.55   # makara ekseni
    fx = h.horn[1] / 2 + 0.012        # flanşlar palet ortasından
    angs = []
    for p in pins:
        d = Vector((p.x - sz, p.y - sy))
        if abs(d.length - Rp) < 0.006:
            angs.append(math.atan2(d.y, d.x))
    # Makaralar pimlerin açısında (kılavuz-sürüş dişleri baklanın ortasında, makaraların arasına girer); adım baklanın kirişinden
    if len(angs) >= 2:
        a_ref = angs[len(angs) // 2]
        P_ = (pins[1] - pins[0]).length
        step = 2 * math.asin(min(1.0, P_ / (2 * Rp)))
    else:
        a_ref, step = 0.0, 2 * math.pi / nr
    M, s = _axle_M((xc, sy, sz), side)

    def lp(a, r):
        # aracın (z, y) düzlemindeki açı → yerel (x, y): yerel x = +z, yerel y = s·y
        return (r * math.cos(a), s * r * math.sin(a))
    with g.at(M):
        for zf in (fx, -fx):
            plate(g, circle(0, 0, Rd, 40), [circle(0, 0, 0.10, 16)[::-1]], zf - 0.005, zf + 0.005, 'xy', None, PAINT)
        with g.lvl(1 if detail else 0):
            for k in range(nr):
                a = a_ref + step * (k - nr // 2)
                px, py = lp(a, Rr)
                cyl(g, (px, py, 0), 0.020, 2 * fx, 'z', TRACKW_C, STEEL, n=10)
        zc = fx + 0.012
        lathe(g, (0, 0, 0), 'z', [(Rd - 0.004, zc - 0.012), (Rd - 0.004, zc + 0.004), (Rd - 0.024, zc + 0.012), (Rd - 0.03, zc + 0.002),
                                  (Rd - 0.03, zc - 0.012)], None, PAINT, n=40, closed=True)
        plate(g, circle(0, 0, Rd - 0.026, 32), [circle(0, 0, 0.085, 16)[::-1]], zc, zc + 0.006, 'xy', None, PAINT)
        if detail:
            with g.lvl(1):
                if getattr(h, 'vanes', 'ribs') == 'curved':
                    # Türbin yüzü (Sd.Kfz. 6): geniş göbek bileziğinden dış kenara 16 eğri kaburga
                    r0_, r1_ = 0.118, Rd - 0.034
                    for k in range(16):
                        a0 = 2 * math.pi * k / 16
                        pts = []
                        for j in range(7):
                            t = j / 6
                            px, py = lp(a0 + 0.40 * t * t, r0_ + (r1_ - r0_) * t)
                            pts.append((px, py, zc + 0.004))
                        sweep(g, pts, [(-0.0045, 0.0), (0.0045, 0.0), (0.003, 0.012), (-0.003, 0.012)], None, PAINT, up=(0, 0, 1))
                    lathe(g, (0, 0, 0), 'z', [(0.134, zc), (0.134, zc + 0.026), (0.126, zc + 0.034), (0.106, zc + 0.034), (0.10, zc + 0.02),
                                              (0.098, zc + 0.006)], None, PAINT, n=28)
                    for k in range(16):
                        a = 2 * math.pi * (k + 0.5) / 16
                        px, py = lp(a, Rd - 0.05)
                        rv(g, (px, py, zc + 0.006), (0, 0, 1), 0.006, lvl=2)
                else:
                    for k in range(16):
                        a = 2 * math.pi * k / 16
                        r0_, r1_ = 0.10, Rd - 0.04
                        cx, cy = lp(a, (r0_ + r1_) / 2)
                        ang = math.atan2(cy, cx)
                        prism(g, [(-(r1_ - r0_) / 2, -0.004), ((r1_ - r0_) / 2, -0.009), ((r1_ - r0_) / 2, 0.009), (-(r1_ - r0_) / 2, 0.004)],
                              zc + 0.004, zc + 0.016, 'xy', None, PAINT, M=Tr(cx, cy, 0) @ Rz(ang))
                lathe(g, (0, 0, 0), 'z', [(0.098, zc), (0.098, zc + 0.02), (0.085, zc + 0.034), (0.06, zc + 0.05), (0.03, zc + 0.058),
                                          (0.0, zc + 0.06)], None, PAINT, n=20)
                nut_ring(g, (0, 0, zc + 0.02), 'z', 0.092, 8, 0.02, lvl=2)
        with g.lvl(1):
            # Son tahrik gövdesi: flanşın arkasından gövdeye
            zin = -fx - 0.16 if h.hub_to is None else -(abs(h.tx - h.hub_to))
            lathe(g, (0, 0, 0), 'z', [(0.12, -fx - 0.005), (0.12, -fx - 0.05), (0.15, -fx - 0.07), (0.15, zin)], None, PAINT, n=18)
            nut_ring(g, (0, 0, -fx - 0.072), 'z', 0.135, 10, 0.016, a0=0.2, lvl=2)


def idler_wheel(g, h, side, detail=True, arm_to=None):
    """Arkadaki avara: kaburgalı çift disk (h.idler_style ile başka biçim; h.tyre bandajı da alır), eksantrik kol."""
    iz, iy, Ri = h.idler
    xc = side * h.tx
    po, pi_ = h.planes['B']
    st = getattr(h, 'idler_style', 'ribs')
    ty = getattr(h, 'tyre', 0.0)
    press_disc(g, (xc + side * po, iy, iz), side, Ri, h.disc_w, st, detail=detail, tyre=ty, hub_n=getattr(h, 'hub_n', 6))
    press_disc(g, (xc + side * pi_, iy, iz), -side, Ri, h.disc_w, 'plain' if st == 'ribs' else st, detail=False, lvl=1, tyre=ty)
    with g.lvl(1):
        xa = side * h.arm_x
        cylp(g, (xc + side * po, iy, iz), (xa, iy, iz), 0.05, STEEL_C, STEEL, n=12)
        if arm_to:
            # Eksantrik kol (palet gerdirme): kolun düzleminde mil yatağına; yatak gövdeye girer, yanında gerdirme vidası
            A = Vector((xa, iy, iz))
            B = Vector((xa, arm_to[1], arm_to[2]))
            cylp(g, A, B, 0.04, None, PAINT, n=10, r2=0.045)
            cyl(g, A, 0.055, 0.05, 'x', None, PAINT, n=12)
            cylp(g, (xa + side * 0.03, B.y, B.z), (side * arm_to[0], B.y, B.z), 0.065, None, PAINT, n=14)
            nut_ring(g, (xa + side * 0.031, B.y, B.z), (side, 0, 0), 0.045, 6, 0.016, lvl=2)


WEB_C = 0x2B2722        # yürüyüş takımının içindeki koyu ara levha


def gear_web(g, h, side, inset=None, n=28, col=WEB_C, x_off=0.0, inset_low=None):
    """Paletin ortasında (x = tx + x_off), pim döngüsünün kılavuz dişlerinden içeride kalan ince, çift yüzlü koyu levha (düzey 0).
    Yakında çift disklerin arasında derin gölge gibi kalır (orada dişler ve teker milleri geçer); uzak görünüşte (yalnız düzey 0,
    seyreltilmiş) delikli diskler ve kuşak dağılınca arkada dolu koyu kütle olur: arka plan tekerlerin arasından görünmesin.
    inset_low verilirse levha zincir dişlisinden uzakta kuşağın iç yüzüne dek iner (inset_low pim çizgisinden; kılavuz dişleri
    çift disklerin arasında levhanın içinden geçer, görünmez); zincir dişlisinin makaralarının çevresinde inset kalır."""
    d = (h.t_in + h.horn[0] + 0.012) if inset is None else inset
    L = h.loop(step=0.01)
    M = len(L)
    sz, sy, Rp = h.sprocket[0], h.sprocket[1], h.sprocket[2]
    q = []
    for i in range(M):
        a, b = L[i - 1], L[(i + 1) % M]
        u = (b - a).normalized()
        di = d
        if inset_low is not None:
            D = math.hypot(L[i].x - sz, L[i].y - sy)
            t = min(1.0, max(0.0, (D - (Rp + 0.03)) / 0.20))
            di = d + (inset_low - d) * t * t * (3 - 2 * t)
        q.append(L[i] - Vector((u.y, -u.x)) * di)
    q = resample(q, n, 0.0)
    xc = side * (h.tx + x_off)
    for dx, sg in ((0.002, 1), (-0.002, -1)):
        poly(g, [Vector((xc + side * dx, p.y, p.x)) for p in q], (side * sg, 0, 0), col, PAINT)


def running_gear(g, h, side, detail=True, idler_arm=None, web=False):
    pins, P = track(g, h, side)
    for (z, y, row) in h.wheels():
        station(g, h, z, y, row, side, detail)
    roller_sprocket(g, h, side, pins, detail)
    idler_wheel(g, h, side, detail, idler_arm)
    if web:
        gear_web(g, h, side, **(web if isinstance(web, dict) else {}))
    return pins, P


# ================================================================ lastikli teker (ön dingil)
def tyre_wheel(g, c, R, w, out_x, rim_r=None, nuts=8, lvl=None, core=False):
    """Arazi lastikli disk teker: mili x, dış yüzü out_x yönünde. Lastik deseni pişirmede (P_TYRE, wc).
    core: tekerin orta düzleminde çift yüzlü lastik renkli disk (düzey 0; yakında lastiğin ve jantın içinde kalır): uzak görünüşte
    seyreltilen lastik dağılınca teker dolu kalsın."""
    c = Vector(c)
    wc = (c.x, c.y, c.z, R)
    Rr = rim_r or R * 0.56
    if core:
        with g.lvl(0):
            for sg in (1, -1):
                poly(g, [Vector((c.x + sg * 0.002, c.y + R * 0.93 * math.sin(a), c.z + R * 0.93 * math.cos(a)))
                         for a in (2 * math.pi * k / 20 for k in range(20))], (sg, 0, 0), TYRE_C, RUBBER)
    prof = [(Rr, -w * 0.40), (R * 0.84, -w * 0.5), (R * 0.95, -w * 0.47), (R, -w * 0.33), (R, w * 0.33), (R * 0.95, w * 0.47),
            (R * 0.84, w * 0.5), (Rr, w * 0.40)]
    lathe(g, c, 'x', prof, TYRE_C, RUBBER, n=40, pat=P_TYRE, lvl=lvl, wc=wc, closed=True)
    M, _s = _axle_M(c, out_x)
    l0 = lvl or 0
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(Rr + 0.012, w * 0.40), (Rr - 0.004, w * 0.36), (Rr - 0.01, w * 0.2), (Rr * 0.62, w * 0.16),
                                  (Rr * 0.38, w * 0.26), (Rr * 0.36, w * 0.3)], None, PAINT, n=32, lvl=l0)
        lathe_o(g, (0, 0, 0), 'z', [(Rr + 0.012, -w * 0.40), (Rr - 0.004, -w * 0.36), (Rr - 0.01, -w * 0.2), (Rr * 0.5, -w * 0.16)],
                'ax-', None, PAINT, n=28, lvl=max(1, l0))
        with g.lvl(max(1, l0)):
            lathe(g, (0, 0, 0), 'z', [(Rr * 0.36, w * 0.3), (Rr * 0.36, w * 0.36), (Rr * 0.28, w * 0.44), (Rr * 0.16, w * 0.5), (0.0, w * 0.51)],
                  None, PAINT, n=18)
            for k in range(6):
                a = 2 * math.pi * (k + 0.5) / 6
                rv(g, (Rr * 0.5 * math.cos(a), Rr * 0.5 * math.sin(a), w * 0.17), (0, 0, 1), 0.012, lvl=2)
        nut_ring(g, (0, 0, w * 0.3), 'z', Rr * 0.3, nuts, 0.024, lvl=2)


# ================================================================ ışıklar
def bosch_light(g, c, facing=FWD, r=0.078, cover=True, stem=0.10, lvl=None):
    """Bosch karartma farı (Tarnscheinwerfer): kubbe arkalı gövde, cam, önde yarıklı karartma kapağı; altında ayak."""
    with g.lvl(lvl or 0), g.at(basis(c, facing, UP)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.12), (r * 0.5, -0.115), (r * 0.82, -0.095), (r, -0.06), (r, -0.004), (r * 1.06, 0.0),
                                  (r * 1.06, 0.012), (r * 0.94, 0.012)], None, PAINT, n=24)
        disc(g, (0, 0, 0.008), 'z', r * 0.94, LENS_C, GLASS, n=24)
        if cover:
            plate(g, circle(0, 0, r * 1.04, 24), [[(-r * 0.55, -0.006), (-r * 0.55, 0.006), (r * 0.55, 0.006), (r * 0.55, -0.006)]],
                  0.018, 0.024, 'xy', None, PAINT)
            lathe_o(g, (0, 0, 0), 'z', [(r * 1.06, 0.012), (r * 1.06, 0.026)], 'rad', None, PAINT, n=24)
            box(g, (0, 0.014, 0.034), (r * 1.2, 0.004, 0.022), None, PAINT, bev=0.0015)
        with g.lvl(1):
            cylp(g, (0, -r * 0.7, -0.06), (0, -r - stem, -0.06), 0.012, None, PAINT, n=8)
            box(g, (0, -r * 0.82, -0.06), (0.04, 0.02, 0.05), None, PAINT, bev=0.004)
            cyl(g, (0, -r - stem, -0.06), 0.026, 0.012, (0, 1, 0), None, PAINT, n=10)


def notek_front(g, c, facing=FWD, r=0.05, stem=0.05, lvl=None):
    """Notek karartma farı (önde): silindir gövde, önüne uzanan yarım kabuk siperlik (ışık yalnız aşağı ve öne düşer), siperliğin
    altından görünen cam, altında ayak. c ön yüzün ortası."""
    with g.lvl(lvl or 0), g.at(basis(c, facing, UP)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -0.10), (r * 0.6, -0.098), (r * 0.95, -0.085), (r, -0.06), (r, 0.0), (r * 0.9, 0.003), (0.0, 0.003)],
              None, PAINT, n=20)
        lathe_o(g, (0, 0, 0), 'z', [(r * 1.06, -0.012), (r * 1.06, 0.075)], 'rad', None, PAINT, n=14, a0=-0.25, a1=math.pi + 0.25)
        lathe_o(g, (0, 0, 0), 'z', [(r * 1.02, -0.012), (r * 1.02, 0.075)], 'rad-', None, PAINT, n=14, a0=-0.25, a1=math.pi + 0.25)
        with g.lvl(1):
            box(g, (0, -r * 0.45, 0.004), (r * 1.3, r * 0.42, 0.003), 0x5A5E4E, GLASS)
            cylp(g, (0, -r * 0.9, -0.05), (0, -r - stem, -0.05), 0.011, None, PAINT, n=8)
            cyl(g, (0, -r - stem, -0.05), 0.022, 0.010, (0, 1, 0), None, PAINT, n=10)


def notek_rear(g, c, facing=BACK, lvl=None):
    """Notek mesafe lambası (arka, sol): dikdörtgen gövde, önde 2×2 küçük pencere."""
    with g.lvl(lvl or 0), g.at(basis(c, facing, UP)):
        box(g, (0, 0, -0.025), (0.13, 0.06, 0.05), None, PAINT, bev=0.005)
        with g.lvl(1):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    box(g, (sx * 0.03, sy * 0.012, 0.0005), (0.022, 0.010, 0.002), 0x2C3A2E, GLASS)
            box(g, (0, 0.034, 0.002), (0.14, 0.006, 0.028), None, PAINT)


def tail_light(g, c, facing=BACK, lvl=None):
    """Stop ve park lambası kutusu: kırmızı ve turuncu küçük camlar, siperlik."""
    with g.lvl(lvl or 0), g.at(basis(c, facing, UP)):
        box(g, (0, 0, -0.03), (0.12, 0.075, 0.06), None, PAINT, bev=0.005)
        with g.lvl(1):
            cyl(g, (-0.03, 0.0, 0.001), 0.016, 0.004, 'z', RED_C, GLASS, n=12)
            box(g, (0.028, 0.0, 0.001), (0.03, 0.016, 0.004), AMBER_C, GLASS)
            box(g, (0, 0.042, 0.004), (0.13, 0.006, 0.034), None, PAINT)


def mirror(g, base, top, facing, r=0.075, lvl=1):
    """Dikiz aynası: çubuk ve yuvarlak ayna (arkası boyalı, yüzü cam)."""
    with g.lvl(lvl):
        cylp(g, base, top, 0.008, None, PAINT, n=8)
        with g.at(Tr(*top) @ frame(facing)):
            cyl(g, (0, 0, -0.008), r, 0.014, 'z', None, PAINT, n=20, bev=0.003)
            disc(g, (0, 0, 0.0005), 'z', r * 0.9, 0x6C7478, GLASS, n=20)


# ================================================================ aletler (kelepçeli)
def clamp(g, c, normal, along, w=0.03, h=0.03, lvl=1):
    """Alet kelepçesi: sapı saran yay çelik kuşak, kelebek somunlu ayak. along alet boyunca."""
    with g.lvl(lvl), g.at(basis(c, normal, along)):
        box(g, (0, 0, 0.004), (w * 1.6, 0.022, 0.008), None, PAINT, bev=0.002)
        sweep(g, [(-w * 0.75, 0, 0.006), (-w * 0.6, 0, h * 0.8), (0, 0, h * 1.15), (w * 0.6, 0, h * 0.8), (w * 0.75, 0, 0.006)],
              [(-0.002, -0.011), (0.002, -0.011), (0.002, 0.011), (-0.002, 0.011)], STEEL_C, STEEL, up=(0, 1, 0))
        cyl(g, (w * 0.95, 0, 0.014), 0.006, 0.02, 'z', STEEL_C, STEEL, n=6)
        box(g, (w * 0.95, 0, 0.026), (0.026, 0.004, 0.008), STEEL_C, STEEL)


def shovel(g, base, d, up, L=1.08, lvl=None):
    """Spaten: kürek ağzı ve dişbudak sap. base ağız ucu, d sap yönü, up ağzın sırtı."""
    with g.lvl(lvl or 0), g.at(basis(base, up, d)):
        bl = 0.27
        pts = [(-0.11, 0.0), (0.11, 0.0), (0.115, bl * 0.75), (0.06, bl), (-0.06, bl), (-0.115, bl * 0.75)]
        plate(g, pts, [], -0.0025, 0.0025, 'xy', STEEL_C, STEEL)
        cylp(g, (0, bl - 0.02, 0.008), (0, bl + 0.11, 0.016), 0.018, STEEL_C, STEEL, n=10, r2=0.016)
        cylp(g, (0, bl + 0.1, 0.016), (0, L, 0.02), 0.017, WOOD2_C, WOOD, n=10, r2=0.019)


def pickaxe(g, c, d, up, L=0.90, lvl=None):
    """Kreuzhacke: dişbudak sap ve çift uçlu baş. c sapın dibi, d sap yönü, up başın düzlemine dik."""
    with g.lvl(lvl or 0), g.at(basis(c, up, d)):
        cylp(g, (0, 0, 0.02), (0, L, 0.02), 0.019, WOOD2_C, WOOD, n=10, r2=0.023)
        y = L - 0.06
        box(g, (0, y, 0.02), (0.05, 0.075, 0.05), STEEL_C, STEEL, bev=0.006)
        tube(g, [(0.025, y, 0.02), (0.14, y - 0.015, 0.02), (0.26, y - 0.05, 0.02)], 0.016, STEEL_C, STEEL, n=8, r1=0.004)
        sweep(g, [(-0.025, y, 0.02), (-0.14, y - 0.012, 0.02), (-0.24, y - 0.04, 0.02)],
              [(-0.014, -0.02), (0.014, -0.02), (0.014, 0.02), (-0.014, 0.02)], STEEL_C, STEEL, up=(0, 0, 1), scale=[1.0, 0.8, 0.45])


def axe(g, c, d, up, L=0.72, lvl=None):
    """Balta: sap ve kama baş."""
    with g.lvl(lvl or 0), g.at(basis(c, up, d)):
        cylp(g, (0, 0, 0.018), (0, L, 0.018), 0.016, WOOD2_C, WOOD, n=10, r2=0.019)
        y = L - 0.05
        prism(g, [(-0.03, y - 0.03), (0.03, y - 0.03), (0.17, y - 0.06), (0.17, y + 0.06), (0.03, y + 0.03), (-0.03, y + 0.03)],
              0.004, 0.032, 'xy', STEEL_C, STEEL)


def crowbar(g, p0, p1, lvl=None):
    """Levye: altıgen çubuk, ucu sivrilen."""
    with g.lvl(lvl or 0):
        cylp(g, p0, p1, 0.014, STEEL_C, STEEL, n=6)
        d = (Vector(p1) - Vector(p0)).normalized()
        cylp(g, p1, Vector(p1) + d * 0.06, 0.014, STEEL_C, STEEL, n=6, r2=0.006)


def wire_cutter(g, c, d, up, lvl=None):
    """Tel makası: iki kollu, ağzı kapalı."""
    with g.lvl(lvl or 0), g.at(basis(c, up, d)):
        for sx in (-1, 1):
            cylp(g, (sx * 0.012, 0, 0.012), (sx * 0.02, 0.42, 0.012), 0.011, STEEL_C, STEEL, n=8)
        box(g, (0, 0.47, 0.012), (0.05, 0.1, 0.02), STEEL_C, STEEL, bev=0.005)


def extinguisher(g, c, axis=(0, 0, 1), L=0.48, r=0.055, lvl=None):
    """Yangın söndürücü (Minimax): aracın boyasında gövde, pirinç baş, iki kelepçe."""
    with g.lvl(lvl or 0), g.at(Tr(*c) @ frame(axis)):
        lathe(g, (0, 0, 0), 'z', [(0.0, -L / 2), (r * 0.8, -L / 2), (r, -L / 2 + 0.02), (r, L / 2 - 0.05), (r * 0.7, L / 2 - 0.02),
                                  (0.022, L / 2), (0.0, L / 2 + 0.004)], None, PAINT, n=16)
        cyl(g, (0, 0, L / 2 + 0.02), 0.02, 0.04, 'z', BRASS_C, BRASS, n=10)
        with g.lvl(1):
            for zz in (-L * 0.3, L * 0.3):
                torus(g, (0, 0, zz), 'z', r + 0.003, 0.004, STEEL_C, STEEL, n=16, m=4)


def jerrycan(g, c, ry=0.0, col=None, lvl=None):
    """20 litrelik Wehrmacht bidonu: 470 × 340 × 160 mm, iki geniş yüzde X kabartma, çevre dikişi, üçlü kulp, kollu kapak.
    c tabanın ortası, dik durur; ry y çevresinde dönüş (geniş yüz 0'da ±z'ye bakar)."""
    W, D, Hh = 0.34, 0.16, 0.47
    with g.lvl(lvl or 0), g.at(Tr(*c) @ Ry(ry)):
        box(g, (0, Hh * 0.47, 0), (W, Hh * 0.94, D), col, PAINT, bev=0.012)
        with g.lvl(1):
            for sz in (-1, 1):
                for sgn in (-1, 1):
                    a = math.atan2(Hh * 0.72, W * 0.8) * sgn
                    box(g, (0, Hh * 0.46, sz * (D / 2 + 0.002)), (0.5, 0.03, 0.006), col, PAINT, M=Rz(a), bev=0.002)
            box(g, (0, Hh * 0.47, 0), (W + 0.008, Hh * 0.9, 0.012), col, PAINT, bev=0.003)
            for xx in (-0.09, 0.0, 0.09):
                box(g, (xx, Hh * 0.98, 0), (0.022, 0.05, 0.06), col, PAINT, bev=0.004)
            box(g, (0, Hh * 1.02, 0), (0.22, 0.012, 0.03), col, PAINT, bev=0.004)
            cyl(g, (W * 0.38, Hh * 0.97, 0), 0.025, 0.04, 'y', col, PAINT, n=12)
            box(g, (W * 0.28, Hh * 1.0, 0), (0.07, 0.012, 0.02), col, PAINT, bev=0.003)


def strap(g, pts, w=0.03, t=0.003, col=0x4A3A2A, cls=LEATHER, lvl=1, W=(0, 0, 1)):
    """Kayış (deri ya da dokuma): nokta dizisi boyunca ince şerit; W şeridin enine yönü (sweep up)."""
    sweep(g, pts, [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], col, cls, lvl=lvl, up=W)
