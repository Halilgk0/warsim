# Crusader III (Cruiser Tank Mk VI, A15) gövdesi ve yürüyüş takımı (2026-12-25): crusaderaa1 (tek 40 mm Bofors, Mk I) ve
# crusaderaa2 (ikiz 20 mm Oerlikon, Mk II) aynı gövdeyi kullanır; farklar hull(g, ...) seçenekleriyle.
# Ölçüler S/arac/cikti/crusaderaa1/plan.md: dört görünüş çizimi (yan görünüşün z'leri), gerçek gövdenin fotoğrafları (kamera
# oturtularak), kullanıcının beş görseli (demet dengelemesiyle ölçüldü); belgeli: boy 5,98, en 2,642, palet ortaları 2,305,
# palet eni 0,257, adım 0,1026, karın yüksekliği 0,41 m.
# Eksen (m): x yan (+x aracın SOLU), y yukarı, z ileri; yer y=0; köken taretin dönüş ekseni.
#   - Christie yürüyüş takımı: bir yanda beş büyük çanak teker (kenarları delikli çift lastik), önde lastikli avara, arkada 20
#     dişli zincir dişlisi; iskelet palet (iki sırtlı çubuk, pencereli levha, ortada içi oyuk kılavuz dişi), üst kol tekerlere yatar.
#   - Gövde: burun, sürücü kulesi (sağda), sol ön yuvarlak kapak, yan sandıklar, hava süzgeçleri, motor kapakları, arka panjur,
#     yedek yakıt varili, çekme halatı, kürekler.
import math
import os
import random
import sys

import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toplar_kit as K  # noqa: E402
from toplar_kit import *  # noqa: E402,F401,F403
import _sovpalet as SV  # noqa: E402
from _sovpalet import Drop, Split, quad, cull_hidden, WIN_C, TRACK_C  # noqa: E402,F401
import _pz1 as Z1  # noqa: E402  (boya yardımcıları: Paint, unhide_ao; salt okunur)

SCC15 = 0x6A6149          # S.C.C. No. 15 Olive Drab (A.C.I. 533, 12 Nisan 1944; taze boya ~0x5A5637), güneşte hafif solmuş hâli
D = 0x2F3236              # koyu çelik
WOOD_T = 0x75603F         # alet sapı
RIMB_C = 0x4B4336         # teker bileziğinin cıvata başları
CANV = 0x6F6A4C           # yıkanmış haki kanvas (Pattern 1937 web, boyasız)
PI = math.pi

# ---------------------------------------------------------------- gövde ölçüleri
XH = 0.955                # gövde yan levhası (gerçek burnun fotoğrafında palete göre 0,95)
XF = 1.321                # çamurluğun dış kenarı (toplam en 2,642)
ROOF = 1.355              # üst levha
XS1, XS2 = 0.88, 0.81
XC = 0.39                 # motor kapaklarının kırım çizgisi (orta levha düz, yan levhalar dışa eğik)
YF = 1.205                # çamurluğun düz kısmı
YT = 1.115
XT = 1.1525               # palet ortası
WZ = (1.224, 0.354, -0.515, -1.385, -2.253)
WY, WR = 0.444, 0.395
IDL = (2.08, 0.68)
IDR = 0.235
SPR = (-3.05, 0.55)
TEETH = 20
RING_R = 0.71             # kule halkasının deliği


def yfen(z):
    """Ön çamurluğun üst yüzü."""
    return YF - max(0.0, z - 0.90) * 0.165 / 1.49


def eaves(z):
    """Motor kapaklarının dış kenarının (x 0,81) yüksekliği."""
    return 1.335 - (-0.80 - z) * 0.0235 if z > -2.29 else 1.30 - (-2.29 - z) * 0.0583


def ypan(x, z):
    """Motor kapaklarının yüzü."""
    return ROOF - (ROOF - eaves(z)) * max(0.0, abs(x) - XC) / (XS2 - XC)


def npan(x, z):
    """Motor kapaklarının dik yönü (x > 0 tarafı)."""
    if abs(x) <= XC:
        return Vector((0, 1, 0))
    k = (abs(x) - XC) / (XS2 - XC)
    return Vector(((ROOF - eaves(z)) / (XS2 - XC) * (1 if x > 0 else -1), 1, -(0.0235 if z > -2.29 else 0.0583) * k)).normalized()


def _ccw(poly):
    """Çokgeni saat yönünün tersine çevirir."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, list(poly[1:]) + [poly[0]]))
    return [tuple(p) for p in (poly if a > 0 else poly[::-1])]


def ydeck(z):
    """Ön güverte (0,77 … 1,60)."""
    return 1.13 - (z - 0.77) * 0.042 / 0.83


def yglac(z):
    """Ön eğik levha (1,655 … 2,25)."""
    return 0.77 + (2.25 - z) * 0.308 / 0.595


N_GL = Vector((0, 0.595, 0.308)).normalized()
N_NOSE = Vector((0, -0.08, 0.20)).normalized()


# ---------------------------------------------------------------- yardımcılar
def both(g, fn, *a, **k):
    """fn'i sol yan için (+x) kurar, sağa aynalar."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            fn(g, *a, **k)


_AX = {'x': Matrix.Identity(4), 'y': Rz(PI / 2), 'z': Ry(-PI / 2)}


def rev(g, prof, n=32, col=None, cls=PAINT, sectors=1, lvl=None, pat=None, a0=0.0, wc=None, c=(0, 0, 0), axis='x', arc=None):
    """Döndürme yüzeyi: profil [(r, t)] malzemenin çevresinde saat yönünün tersine (arka uçtan dışa, öne, sonra içe): yönler
    profilden bulunur, açık profil de doğru bakar. sectors: ayrı yaylar (UV'de içi boş halka olmasın); arc: yalnız bu açı kadar."""
    span = 2 * PI if arc is None else arc
    m = max(1, n // sectors)
    M = Tr(*c) @ _AX[axis]
    for s in range(sectors):
        full = sectors == 1 and arc is None
        s0 = a0 + span * s / sectors
        bm = bmesh.new()
        rings = []
        for (r, t) in prof:
            if r < 1e-7:
                rings.append([bm.verts.new((t, 0, 0))])
                continue
            rings.append([bm.verts.new((t, r * math.sin(s0 + span / sectors * k / m), r * math.cos(s0 + span / sectors * k / m)))
                          for k in range(m if full else m + 1)])
        for A, B in zip(rings, rings[1:]):
            if len(A) == 1 and len(B) == 1:
                continue
            for k in range(m):
                k2 = (k + 1) % m if full else k + 1
                if len(A) == 1:
                    bm.faces.new((A[0], B[k], B[k2]))
                elif len(B) == 1:
                    bm.faces.new((A[k], B[0], A[k2]))
                else:
                    bm.faces.new((A[k], B[k], B[k2], A[k2]))
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
        g.put(bm, col, cls, pat, wc, lvl)


def flat(g, outer, holes=(), at=0.0, plane='xz', out=1, col=None, cls=PAINT, lvl=None, pat=None, fn=None):
    """Tek yüzlü (delikli) düz levha; out: dik eksende +1 / -1. fn: köşe (3B) dönüşümü (konik disk gibi)."""
    loops = [list(outer)] + [list(h) for h in holes]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]
    bm = bmesh.new()
    vs = []
    for p in allp:
        q = K._pl(plane, p, at)
        vs.append(bm.verts.new(fn(q) if fn else q))
    d = Vector({'zy': (out, 0, 0), 'xy': (0, 0, out), 'xz': (0, out, 0)}[plane])
    for t in tris:
        try:
            f = bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            continue
        f.normal_update()
        if f.normal.dot(d) < 0:
            f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


def skin(g, secs, skip=(), caps=(True, True), col=None, cls=PAINT, pat=None, lvl=None):
    """Kesitlerden gövde; skip: kesitin atılan kenarları (gizli taban), caps: uç kapaklar. Yönler kapalı hâlinde bulunur."""
    bm = bmesh.new()
    R = [[bm.verts.new(tuple(p)) for p in s] for s in secs]
    n = len(R[0])
    dead = []
    for A, B in zip(R, R[1:]):
        for k in range(n):
            k2 = (k + 1) % n
            f = bm.faces.new((A[k], A[k2], B[k2], B[k]))
            if k in skip:
                dead.append(f)
    c0, c1 = bm.faces.new(R[0]), bm.faces.new(R[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ends = []
    for f, keep in ((c0, caps[0]), (c1, caps[1])):
        (ends if keep else dead).append(f)
    big = [f for f in ends if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big, ngon_method='EAR_CLIP')
    if dead:
        bmesh.ops.delete(bm, geom=dead, context='FACES')
    g.put(bm, col, cls, pat, lvl=lvl)


def sheet(g, polys, out, t=0.005, col=None, cls=PAINT, lvl=None, inner=True, rim=True, pat=None):
    """Bükülmüş sac: polys dış yüzün çokgenleri (ortak köşeler kaynaşır), out: dış yön (tek ya da çokgen başına liste). Dış yüz,
    t kadar içerideki iç yüz ve kenar şeridi üç ayrı parça (seyreltmede birbirine çökmesin)."""
    import numpy as np
    P, idx, F = [], {}, []
    for k, poly in enumerate(polys):
        ids = []
        for p in poly:
            q = tuple(round(c * 2000) for c in p)
            if q not in idx:
                idx[q] = len(P)
                P.append(Vector(p))
            ids.append(idx[q])
        n = Vector((0, 0, 0))
        for a, b in zip(ids, ids[1:] + ids[:1]):
            n += (P[a] - P[ids[0]]).cross(P[b] - P[ids[0]])
        n.normalize()
        if n.dot(Vector(out[k] if isinstance(out, list) else out)) < 0:
            ids.reverse()
            n = -n
        F.append((ids, n))
    Q = []
    for i in range(len(P)):
        N = np.array([tuple(n) for ids, n in F if i in ids])
        d = np.linalg.lstsq(N, -t * np.ones(len(N)), rcond=None)[0]
        ln = np.linalg.norm(d)
        Q.append(P[i] + Vector(d if ln < 3 * t else d * 3 * t / ln))

    def emit(faces, pts):
        bm = bmesh.new()
        vs = {}
        for ids in faces:
            for i in ids:
                if i not in vs:
                    vs[i] = bm.verts.new(pts[i])
            bm.faces.new([vs[i] for i in ids])
        big = [f for f in bm.faces if len(f.verts) > 4]
        if big:
            bm.normal_update()
            bmesh.ops.triangulate(bm, faces=big, ngon_method='EAR_CLIP')
        g.put(bm, col, cls, pat, lvl=lvl)

    emit([ids for ids, n in F], P)
    if inner:
        emit([ids[::-1] for ids, n in F], Q)
    if rim:
        E = {}
        for ids, n in F:
            for a, b in zip(ids, ids[1:] + ids[:1]):
                E[(a, b)] = 1
        m = len(P)
        emit([(a, a + m, b + m, b) for (a, b) in E if (b, a) not in E], P + Q)


def rib(g, p0, p1, nrm, w=0.030, h=0.008, col=None, lvl=1, cls=PAINT):
    """Pres kaburga: tabansız alçak yamuk (yanları 41°: tek UV adası)."""
    p0, p1, N_ = Vector(p0), Vector(p1), Vector(nrm).normalized()
    u = (p1 - p0).normalized()
    s = N_.cross(u).normalized()
    a, k = w / 2, h * 1.15
    lo = [p0 - s * a, p0 + s * a, p1 + s * a, p1 - s * a]
    hi = [p0 + u * k - s * (a - k) + N_ * h, p0 + u * k + s * (a - k) + N_ * h, p1 - u * k + s * (a - k) + N_ * h,
          p1 - u * k - s * (a - k) + N_ * h]
    bm = bmesh.new()
    L, H = [bm.verts.new(p) for p in lo], [bm.verts.new(p) for p in hi]
    fs = [bm.faces.new(H)] + [bm.faces.new((L[i], L[(i + 1) % 4], H[(i + 1) % 4], H[i])) for i in range(4)]
    for f in fs:
        f.normal_update()
        if f.normal.dot(N_) < 0:
            f.normal_flip()
    g.put(bm, col, cls, lvl=lvl)


def inset(poly, d):
    """Dışbükey çokgenin (saat yönünün tersi) kenarlarını d kadar içeri kaydırır."""
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, v = (p1 - p0).normalized(), (p2 - p1).normalized()
        nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        b = nu + nv
        out.append(tuple(p1 + b * (d / max(0.3, 1 + nu.dot(nv)))))
    return out


def raised(g, poly, M, h=0.008, slope=1.05, col=None, cls=PAINT, lvl=None, pat=None):
    """Yüzeye oturan alçak levha: poly yerel (x, y) dışbükey çokgeni, M yerel z'yi dışa taşır; kenarları ~45° pahlı, tabanı yok
    (üstü ve kenarları tek UV adası)."""
    poly = _ccw(list(poly))
    top = inset(poly, h * slope)
    bm = bmesh.new()
    L = [bm.verts.new((p[0], p[1], 0.0)) for p in poly]
    H = [bm.verts.new((p[0], p[1], h)) for p in top]
    n = len(poly)
    bm.faces.new(H)
    for i in range(n):
        bm.faces.new((L[i], L[(i + 1) % n], H[(i + 1) % n], H[i]))
    with g.at(M):
        g.put(bm, col, cls, pat, lvl=lvl)


def raised3(g, P3, nrm, h=0.008, **k):
    """raised; köşeler 3B (düzlemsel) verilir."""
    N_ = Vector(nrm).normalized()
    c = sum((Vector(p) for p in P3), Vector((0, 0, 0))) / len(P3)
    u = Vector(P3[1]) - Vector(P3[0])
    u = (u - N_ * u.dot(N_)).normalized()
    v = N_.cross(u)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = u[i], v[i], N_[i]
    raised(g, [((Vector(p) - c).dot(u), (Vector(p) - c).dot(v)) for p in P3], Tr(*c) @ M, h, **k)


def stud(g, c, nrm, r=0.014, lvl=2, col=None):
    """Yuvarlak başlı cıvata."""
    _spot(g, c, nrm, r)
    lathe(g, (0, 0, 0), 'z', [(r * 1.04, 0.0), (r * 0.56, r * 0.28), (0.0, r * 0.44)], col, PAINT, n=8, M=Tr(*c) @ frame(nrm), lvl=lvl)


def lug_hinge(g, c, nrm, back, s=1.0, lvl=1):
    """Kapak menteşesi: mafsal ve arkasında tek cıvatalı dil; back dilin yönü."""
    _spot(g, c, nrm, 0.028 * s)
    with g.at(basis(c, nrm, back) @ Sc(s, s, s)), g.lvl(lvl):
        raised(g, rect(0.060, 0.024, 0, -0.019), ID_, 0.007)
        cylp(g, (-0.030, 0.0, 0.009), (0.030, 0.0, 0.009), 0.0095, n=8)
        raised(g, [(-0.020, 0.004), (0.020, 0.004), (0.014, 0.062), (0.006, 0.072), (-0.006, 0.072), (-0.014, 0.062)], ID_, 0.007)
        with g.lvl(2):
            nut(g, (0, 0.052, 0.007), (0, 0, 1), 0.015)


def rect(w, h, x=0.0, y=0.0):
    return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def pad(g, c, nrm, up, w, h, t=0.008, col=None, cls=PAINT, lvl=None, poly=None):
    raised(g, poly or rect(w, h), basis(c, nrm, up), t, col=col, cls=cls, lvl=lvl)


def dot(g, c, nrm, r, k=8, col=WIN_C, cls=BLACK, lvl=2, off=0.0009, sx=1.0, up=(0, 1, 0)):
    """Yüzeyin 0,9 mm üstünde koyu çokgen (delik)."""
    if abs(Vector(nrm).normalized().dot(Vector(up))) > 0.95:
        up = (0, 0, 1)
    with g.at(basis(c, nrm, up)):
        quad(g, [(sx * r * math.cos(2 * PI * j / k), r * math.sin(2 * PI * j / k), off) for j in range(k)], (0, 0, 1), col, cls, lvl=lvl)


def weld(g, pts, r=0.005, col=None, lvl=1):
    tube(g, pts, r, col, PAINT, n=5, caps=False, lvl=lvl, pat=P_WELD)


def bx(g, c, s, col=None, cls=PAINT, bev=0.0, M=None, lvl=None, drop=(0, 0, -1)):
    """Yüzeye oturan küçük kutu: drop yönündeki yüz atılır."""
    box(Drop(g, drop) if drop else g, c, s, col, cls, bev=bev, M=M, lvl=lvl)


def latch(g, c, nrm, up, s=1.0, lvl=1):
    """Sandık mandalı: alttaki cıvatalı levha ve kol, kapaktaki kanca, ikisini saran tel halka."""
    _spot(g, Vector(c) - Vector(up).normalized() * 0.055 * s, nrm, 0.016 * s)
    with g.at(basis(c, nrm, up) @ Sc(s, s, s)), g.lvl(lvl):
        raised(g, rect(0.032, 0.066, 0, -0.028), ID_, 0.006)
        bx(g, (0, -0.014, 0.012), (0.022, 0.034, 0.013), drop=(0, 0, -1))
        skin(g, [[(-0.013, y, z) for (y, z) in ((0.018, 0.0), (0.046, 0.0), (0.046, 0.010), (0.030, 0.022), (0.018, 0.022))],
                 [(0.013, y, z) for (y, z) in ((0.018, 0.0), (0.046, 0.0), (0.046, 0.010), (0.030, 0.022), (0.018, 0.022))]])
        tube(g, [(0.010, -0.018, 0.019), (0.013, 0.010, 0.026), (0.011, 0.036, 0.027), (-0.011, 0.036, 0.027), (-0.013, 0.010, 0.026), (-0.010, -0.018, 0.019)],
             0.0032, D, STEEL, n=5, caps=False)
        with g.lvl(2):
            for x in (-0.008, 0.008):
                rv(g, (x, -0.050, 0.006), (0, 0, 1), 0.0048)


ID_ = Matrix.Identity(4)


def _pahsiz(f):
    """7 mm'den ince pahı atar: yuvarlak kenarı pişirme normal haritasına yazıyor (BEVEL); geometrideki ince şeritler dokuda 1 piksellik
    yüzlerce ada açıyordu."""
    def h(*a, **k):
        if 0 < k.get('bev', 0.0) < 0.007:
            k['bev'] = 0.0
        return f(*a, **k)
    h.__doc__ = f.__doc__
    return h


box, boxr, prism, plate, cyl, cylp, hexa = (_pahsiz(f_) for f_ in (box, boxr, prism, plate, cyl, cylp, hexa))


def handle(g, p0, p1, nrm, h=0.035, r=0.006, col=None, cls=PAINT, lvl=1, n=6):
    """U tutamak (p0–p1 yüzeyde)."""
    _spot(g, p0, nrm, r * 1.6)
    _spot(g, p1, nrm, r * 1.6)
    p0, p1, N_ = Vector(p0), Vector(p1), Vector(nrm).normalized()
    u = (p1 - p0).normalized()
    tube(g, [p0 - N_ * 0.004, p0 + N_ * h * 0.75, p0 + u * h * 0.35 + N_ * h, p1 - u * h * 0.35 + N_ * h, p1 + N_ * h * 0.75, p1 - N_ * 0.004],
         r, col, cls, n=n, caps=False, lvl=lvl)


def strap_hinge(g, c, nrm, axis, L=0.09, r=0.011, leaf=0.05, lvl=1):
    """Menteşe: eksen boyunca boru ve iki yanında iki cıvatalı kısa yaprak."""
    N_, A_ = Vector(nrm).normalized(), Vector(axis).normalized()
    with g.at(basis(c, N_, A_)), g.lvl(lvl):
        cylp(g, (0, -L / 2, r * 0.6), (0, L / 2, r * 0.6), r, n=8)
        for s in (-1, 1):
            raised(g, rect(leaf, L * 0.8, s * (leaf / 2 + r * 0.6), 0), ID_, 0.005)
            with g.lvl(2):
                for y in (-L * 0.24, L * 0.24):
                    nut(g, (s * (leaf * 0.62 + r * 0.6), y, 0.005), (0, 0, 1), 0.014)


def eyebolt(g, c, nrm, axis, R=0.026, r=0.007, lvl=1, col=None):
    """Halka (kaldırma gözü): yüzeyden çıkan yarım gömük halka; axis halkanın mili."""
    N_ = Vector(nrm).normalized()
    p = Vector(c) + N_ * (R * 0.75)
    torus(g, tuple(p), tuple(axis), R, r, col, PAINT, n=12, m=6, lvl=lvl)


def cull_enclosed(g, rays=72, reach=9.0, keep=()):
    """Kapalı kalan yüzleri atar: yüzün önündeki yarım küreye atılan ışınların hiçbiri kendi parçasından kaçamıyorsa yüz hiçbir duruşta
    görünmez (kutu içleri, üst üste binen levhaların altı). Yüzün her 2 cm'sinden ve kenarlarının dibinden bakılır: büyük bir levhanın yalnız bir köşesi açıkta
    kalsa da levha durur. Yüz yalnız kendi düzeyindeki ve daha kaba düzeydeki yüzlerle örtülür: uzak görünüşte küçük parçalar silinince
    delik açılmaz. keep: [(merkez, yarıçap)] içindeki yüzlere dokunulmaz. Döndürür: atılan (yüz, alan)."""
    from mathutils.bvhtree import BVHTree
    V_ = [Vector(v) for v in g.V]
    dirs = []
    for k in range(rays):
        zz = (k + 0.5) / rays
        a, r = k * 2.399963, math.sqrt(max(0.0, 1 - zz * zz))
        dirs.append((r * math.cos(a), r * math.sin(a), zz))
    dirs.sort(key=lambda d_: -d_[2])
    dirs = dirs[::5] + dirs[1::5] + dirs[2::5] + dirs[3::5] + dirs[4::5]
    dead, area = set(), 0.0
    for pi in range(len(g.parts)):
        idx = [i for i in range(len(g.F)) if g.fpart[i] == pi]
        if not idx:
            continue
        for L in (0, 1, 2):
            own = [i for i in idx if g.flvl[i] == L]
            if not own:
                continue
            bvh = BVHTree.FromPolygons(V_, [g.F[i] for i in idx if g.flvl[i] <= L], all_triangles=False, epsilon=0.0)
            for i in own:
                P = [V_[k] for k in g.F[i]]
                n = Vector((0, 0, 0))
                for t in range(1, len(P) - 1):
                    n += (P[t] - P[0]).cross(P[t + 1] - P[0])
                A2 = n.length
                if A2 < 1e-12:
                    dead.add(i)
                    continue
                if any((sum(P, Vector((0, 0, 0))) / len(P) - Vector(o_)).length < r_ for (o_, r_) in keep):
                    continue
                n /= A2
                # düzlemsel olmayan dörtgende örnek noktalar yüzün kendi üçgenlerinin altında kalmasın (battaniyede delik açıyordu)
                c = sum(P, Vector((0, 0, 0))) / len(P)
                dev = max(abs((p - c).dot(n)) for p in P)
                S_ = _samples(P)
                pts = [p + n * 0.0012 for p in S_] + ([p + n * (0.0012 + 2 * dev) for p in S_] if dev > 0.0002 else [])
                up = Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))
                X = up.cross(n).normalized()
                Y = n.cross(X)
                seen = False
                for d_ in (dirs if len(pts) < 60 else dirs[:45]):
                    w = X * d_[0] + Y * d_[1] + n * d_[2]
                    for p in pts:
                        if bvh.ray_cast(p, w, reach)[0] is None:
                            seen = True
                            break
                    if seen:
                        break
                if not seen:
                    dead.add(i)
                    area += A2 / 2
    if dead:
        keep = [i for i in range(len(g.F)) if i not in dead]
        for nm in ('F', 'fcol', 'fcls', 'flvl', 'fpart', 'fpat', 'fwc'):
            a = getattr(g, nm)
            setattr(g, nm, [a[i] for i in keep])
    return len(dead), round(area, 2)


# ================================================================ palet
SPEC = SV.TrackSpec(pitch=0.1026, width=0.257, ein=0.019, eout=0.011, grouser=0.019, horn=(0.075, 0.044, 0.056), gw=0.046,
                    paths=(0.0325, 0.1095))
HP0, HP1, HB = 0.0985, 0.109, 0.1285      # yarı en: pimde levha, çubuğun ayağı, çubuk
#        pimden uzaklık, yarı en, yükseklik (dış yüzün üstünde)
SHOE = ((0.0, HP0, 0.0), (0.0080, HP1, 0.0), (0.0205, HB, 0.019), (0.0360, HB, 0.019), (0.04325, HB, 0.0085), (0.0505, HB, 0.019),
        (0.0660, HB, 0.019), (0.0785, HP1, 0.0))
A0 = 0.04325 - 0.0513                     # çubuğun ortası, baklanın ortasına göre
LINKS = []                                # kurulan baklalar (boya kancası için): (xc, W, p0, p1, eout, spec)


def track_nodes():
    nd = [(SPR, ('S', TEETH), 0.0)] + [((z, WY), WR + SPEC.ein, 0.0) for z in WZ[::-1]] + [(IDL, IDR + SPEC.ein, 0.0)]
    top = [((z, WY + WR + SPEC.ein), 0.022 if i == 0 else 0.011) for i, z in enumerate(WZ)] + [(None, 0.008)]
    return nd, top


def _shoe_frame(p0, p1, xc):
    """Bakla çerçevesi: yerel x aracın x'i, y bakla boyunca, z dışa; köken p0'da."""
    u = (p1 - p0).normalized()
    nn = Vector((u.y, -u.x))
    M = Matrix.Identity(4)
    X, A_, N_ = (1, 0, 0), (0, u.y, u.x), (0, nn.y, nn.x)
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    return Tr(xc, p0.y, p0.x) @ M


def _section(h, e):
    ch = 0.010
    return [(-h + ch, e), (h - ch, e), (h, e - ch * 0.7), (h, -SPEC.ein), (-h, -SPEC.ein), (-h, e - ch * 0.7)]


# levhanın pencereleri (bakla yerel: x, y; y p0'dan): uzun yanda beş açıklık
def _windows():
    out = []
    a, b = 0.0805, 0.0965
    for s in (-1, 1):
        out.append([(s * 0.064, a), (s * 0.094, a), (s * 0.094, b), (s * 0.066, b)])
        out.append([(s * 0.020, a), (s * 0.055, a), (s * 0.056, b), (s * 0.034, b)])
    out.append([(-0.013, a), (0.013, a), (0.024, b), (-0.024, b)])
    return out               # (öbür yandaki beş küçük çentik yalnız boyada: paint_tracks)


WINDOWS = _windows()


def horn(g, col=TRACK_C, hollow=True, lvl=1):
    """Kılavuz dişi (bakla yerel; içe, -z): uca daralan, ön ve arka yüzü oyuk."""
    hh, hw, hl = SPEC.horn
    c, z0 = 0.0513 + A0 * 0.3, -SPEC.ein + 0.002
    a, b, w0, w1 = hl / 2, 0.0145, hw / 2, hw * 0.36
    z1 = -SPEC.ein - hh
    secs = [[(-w0, c - a, z0), (w0, c - a, z0), (w0, c + a, z0), (-w0, c + a, z0)],
            [(-w0 * 0.92, c - a * 0.80, z0 - hh * 0.45), (w0 * 0.92, c - a * 0.80, z0 - hh * 0.45), (w0 * 0.92, c + a * 0.80, z0 - hh * 0.45),
             (-w0 * 0.92, c + a * 0.80, z0 - hh * 0.45)],
            [(-w1, c - b, z1), (w1, c - b, z1), (w1, c + b, z1), (-w1, c + b, z1)]]
    skin(g, secs, caps=(False, True), col=col, cls=PAINT, lvl=lvl)
    if hollow:
        for s in (-1, 1):
            ya, yb = c + s * (a * 0.955 + 0.0009), c + s * (a * 0.80 + 0.0012)
            quad(g, [(-w0 * 0.62, ya, z0 - hh * 0.10), (w0 * 0.62, ya, z0 - hh * 0.10), (w0 * 0.52, yb, z0 - hh * 0.45),
                     (-w0 * 0.52, yb, z0 - hh * 0.45)], (0, s, 0), WIN_C, BLACK, lvl=2)


def track(g, xc, pins):
    """Crusader'ın iskelet paleti: levha, iki sırtlı çubuk (levhadan 2 cm taşar), kılavuz dişi. Gövde 24 kesitlik parçalarda
    tek kabuk (düzey 0); pencereler dokuda, yalnız yakından görünen ön ve arka kolda geometri."""
    n = len(pins)
    rings = []
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        ua = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        na = Vector((ua.y, -ua.x))
        L = (p1 - p0).length
        u = (p1 - p0) / L
        nn = Vector((u.y, -u.x))
        LINKS.append((xc, SPEC.width, (p0.x, p0.y), (p1.x, p1.y), SPEC.eout, SPEC))
        for k, (s, h, e) in enumerate(SHOE):
            q = p0 + u * (s * L / SPEC.pitch)
            m_ = na if k == 0 else nn
            rings.append([(xc + a_, q.y + b_ * m_.y, q.x + b_ * m_.x) for (a_, b_) in _section(h, SPEC.eout + e)])
    m = len(rings)
    for i0 in range(0, m, 24):
        bm = bmesh.new()
        R_ = [[bm.verts.new(p) for p in rings[(i0 + j) % m]] for j in range(min(24, m - i0) + 1)]
        for A, B in zip(R_, R_[1:]):
            for k in range(6):
                k2 = (k + 1) % 6
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, TRACK_C, PAINT)
    cs = Vector(SPR)
    for i in range(n):
        p0, p1 = pins[i], pins[(i + 1) % n]
        c = (p0 + p1) / 2
        onspr = (c - cs).length < 0.36 and (c.x < SPR[0] + 0.05)
        front = c.x > 1.45
        rear = c.x < -2.55
        with g.at(_shoe_frame(p0, p1, xc)):
            if not onspr:
                horn(g, hollow=(front or c.y < 0.2) and not c.y > 0.8)
            if front and p1.y > p0.y - 0.02 or rear:
                for w in WINDOWS:
                    quad(g, [(x, y, SPEC.eout + 0.0008) for (x, y) in w], (0, 0, 1), WIN_C, BLACK, lvl=2)


def spare_strip(g, M, k=3):
    """Birbirine bağlı k yedek bakla (dişler +z'ye bakar): M yerel x bakla enine, y bakla boyunca, z dişlerin yönü; köken ilk
    baklanın kenarında, çubukların altında."""
    P = SPEC.pitch
    with g.at(M @ Tr(0, 0, SPEC.eout + SPEC.grouser) @ Sc(-1, 1, -1)):
        rings = []
        for i in range(k):
            for (s, h, e) in SHOE:
                rings.append([(a_, i * P + s, b_) for (a_, b_) in _section(h, SPEC.eout + e)])
        rings.append([(a_, k * P - 0.006, b_) for (a_, b_) in _section(HP0, SPEC.eout)])
        bm = bmesh.new()
        R_ = [[bm.verts.new(p) for p in r] for r in rings]
        for A, B in zip(R_, R_[1:]):
            for j in range(6):
                j2 = (j + 1) % 6
                bm.faces.new((A[j], A[j2], B[j2], B[j]))
        bm.faces.new(R_[0])
        bm.faces.new(R_[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        g.put(bm, TRACK_C, PAINT)
        for i in range(k):
            with g.at(Tr(0, i * P, 0)):
                horn(g, lvl=0)
                for w in WINDOWS:
                    quad(g, [(x, y, -SPEC.ein - 0.0008) for (x, y) in w], (0, 0, -1), WIN_C, BLACK, lvl=1)


# ================================================================ yürüyüş takımı
def roadwheel(g, xc, side, c):
    """Yol tekeri: kenarı 28 delikli çift lastik, bileziği parlak çanak disk, sekiz büyük saplama somunu, kubbeli göbek ve başlık."""
    with g.at(SV._side_frame(xc, side, c)):
        tyre = [(0.303, 0.0325), (0.385, 0.0325), (WR, 0.041), (WR, 0.100), (0.387, 0.1095), (0.303, 0.1095), (0.303, 0.100)]
        rev(g, tyre, 40, RUBBER_C, RUBBER, sectors=5)
        disc = [(0.304, 0.106), (0.303, 0.1125), (0.294, 0.1135), (0.288, 0.108), (0.284, 0.090), (0.275, 0.066), (0.258, 0.050), (0.232, 0.043),
                (0.148, 0.046), (0.136, 0.052), (0.129, 0.069), (0.117, 0.088), (0.101, 0.100), (0.093, 0.103), (0.067, 0.105), (0.064, 0.110),
                (0.061, 0.129), (0.053, 0.138), (0.0, 0.140)]
        rev(g, disc, 36)
        for k in range(8):
            a = 2 * PI * (k + 0.5) / 8
            p = (0.0445, 0.190 * math.sin(a), 0.190 * math.cos(a))
            nut(g, p, (1, 0, 0), 0.040, h=0.019, lvl=1)
            with g.lvl(2):
                cyl(g, (0.0665, p[1], p[2]), 0.0100, 0.0070, 'x', D, STEEL, n=7, r2=0.0050)
        with g.lvl(2):
            nut_ring(g, (0.1038, 0, 0), (1, 0, 0), 0.080, 6, 0.018)
            nut_ring(g, (0.139, 0, 0), (1, 0, 0), 0.036, 4, 0.012)
            # lastiği tutan bileziğin çevresi: 28 yuvarlak yuva, her birinin dibinde küçük cıvata başı
            for k in range(28):
                a = 2 * PI * (k + 0.5) / 28
                p = (0.1095, 0.3495 * math.sin(a), 0.3495 * math.cos(a))
                dot(g, p, (1, 0, 0), 0.0170, k=8)
                lathe(g, (0, 0, 0), 'z', [(0.0106, 0.0), (0.0055, 0.0029), (0.0, 0.0042)], RIMB_C, PAINT, n=6, M=Tr(*p) @ frame((1, 0, 0)))
        with g.at(Sc(-1, 1, 1)):
            rev(g, tyre[1:5], 30, RUBBER_C, RUBBER, sectors=5, lvl=1)
            rev(g, [(0.387, 0.1095), (0.298, 0.1095), (0.275, 0.05), (0.15, 0.05), (0.0, 0.09)], 20, lvl=1)
        rev(g, [(0.302, -0.034), (0.302, 0.034)], 24, lvl=2)
        rev(g, [(0.062, -0.232), (0.062, -0.088)], 14, lvl=1)


def idler(g, xc, side, c):
    """Ön avara: çift lastikli, içe çukur diskte altı yassı kaburga, altı cıvatalı göbek."""
    with g.at(SV._side_frame(xc, side, c)):
        tyre = [(0.197, 0.034), (0.228, 0.034), (IDR, 0.041), (IDR, 0.096), (0.228, 0.103), (0.198, 0.103), (0.198, 0.094)]
        rev(g, tyre, 32, RUBBER_C, RUBBER, sectors=4)
        rev(g, [(0.198, 0.098), (0.188, 0.0985), (0.181, 0.090), (0.177, 0.064), (0.165, 0.055), (0.088, 0.055), (0.075, 0.066),
                (0.070, 0.090), (0.062, 0.098), (0.030, 0.099), (0.026, 0.106), (0.0, 0.107)], 30)
        for k in range(6):
            a = 2 * PI * k / 6 + 0.26
            cs, sn = math.cos(a), math.sin(a)
            secs = []
            for (r, hw, h) in ((0.066, 0.017, 0.092), (0.10, 0.015, 0.084), (0.183, 0.013, 0.088)):
                secs.append([(t, r * sn + q * cs, r * cs - q * sn) for (q, t) in ((-hw * 1.25, 0.052), (hw * 1.25, 0.052), (hw, h), (-hw, h))])
            skin(g, secs, skip=(0,), caps=(False, False))
        with g.lvl(2):
            nut_ring(g, (0.0985, 0, 0), (1, 0, 0), 0.047, 6, 0.017)
        with g.at(Sc(-1, 1, 1)):
            rev(g, tyre[1:5], 28, RUBBER_C, RUBBER, sectors=4, lvl=1)
            rev(g, [(0.228, 0.103), (0.198, 0.103), (0.18, 0.06), (0.09, 0.06), (0.07, 0.10), (0.0, 0.10)], 20, lvl=1)
        rev(g, [(0.055, -0.235), (0.055, -0.09)], 14, lvl=1)
    # gergi yatağı (gövde yanında)
    z, y = c
    with g.at(Sc(side, 1, 1)), g.lvl(1):
        rev(g, [(0.10, 0.0), (0.10, 0.035), (0.075, 0.05), (0.0, 0.05)], 18, c=(XH, y - 0.02, z - 0.10))


def sprocket(g, xc, side, c, phase):
    """Arka zincir dişlisi: iki dişli çember (dişler çubukların arasına, pimlerin hizasına girer), sekiz oval delikli çanak disk,
    sekiz somunlu göbek; içte son dişli kutusunun boynu."""
    dA = 2 * PI / TEETH
    TO = ((0.308, -0.0195), (0.318, -0.0168), (0.337, -0.0125), (0.3455, -0.0065), (0.3455, 0.0065), (0.337, 0.0125), (0.318, 0.0168),
          (0.308, 0.0195))
    pts = []
    for k in range(TEETH):
        th = phase + k * dA - 0.008 / 0.328
        pts += [(r * math.cos(th + o / r), r * math.sin(th + o / r)) for (r, o) in TO]
    per = len(TO)
    with g.at(SV._side_frame(xc, side, c)):
        # dış ve iç dişli çember (dörder yay)
        for sgn, lv in ((1, 0), (-1, 1)):
            for q in range(4):
                k0, k1 = q * TEETH // 4, (q + 1) * TEETH // 4
                op = pts[k0 * per:k1 * per] + [pts[(k1 * per) % len(pts)]]
                a_s, a_e = math.atan2(op[0][1], op[0][0]), math.atan2(op[-1][1], op[-1][0])
                a_e += 2 * PI if a_e < a_s else 0.0
                ip = [(0.236 * math.cos(a_s + (a_e - a_s) * j / 7), 0.236 * math.sin(a_s + (a_e - a_s) * j / 7)) for j in range(8)]
                x0, x1 = sorted((sgn * 0.1025, sgn * 0.1275))
                plate(Split(g, 50), op + ip[::-1], [], x0, x1, 'zy', lvl=lv)
        rev(g, [(0.232, -0.104), (0.232, 0.104)], 24, lvl=1)
        # çanak disk: oval delikli koni; delikler gerçek, arkasında koyu yüz
        rev(g, [(0.2365, 0.1275), (0.230, 0.1275), (0.224, 0.119)], 32)
        r0, r1, t0, t1 = 0.224, 0.146, 0.119, 0.099

        def cone(q):
            r = math.hypot(q[1], q[2])
            return (t1 + (t0 - t1) * (r - r1) / (r0 - r1), q[1], q[2])

        holes = []
        for k in range(8):
            a = 2 * PI * (k + 0.5) / 8
            hc = (0.186 * math.cos(a), 0.186 * math.sin(a))
            holes.append([(hc[0] - math.sin(a) * 0.0325 * math.cos(b) + math.cos(a) * 0.0245 * math.sin(b),
                           hc[1] + math.cos(a) * 0.0325 * math.cos(b) + math.sin(a) * 0.0245 * math.sin(b))
                          for b in [2 * PI * j / 12 for j in range(12)]][::-1])
        flat(g, circle(0, 0, r0, 32), [circle(0, 0, r1, 24)[::-1]] + holes, plane='zy', out=1, fn=cone)
        rev(g, [(0.224, 0.070), (0.140, 0.070)], 20, col=WIN_C, cls=BLACK, lvl=1)
        rev(g, [(0.146, 0.099), (0.139, 0.106), (0.134, 0.114), (0.064, 0.114), (0.059, 0.118), (0.057, 0.134), (0.047, 0.141), (0.0, 0.143)], 28)
        for k in range(8):
            a = 2 * PI * k / 8
            nut(g, (0.1138, 0.108 * math.sin(a), 0.108 * math.cos(a)), (1, 0, 0), 0.026, h=0.016, lvl=1)
        with g.lvl(2):
            nut_ring(g, (0.1275, 0, 0), (1, 0, 0), 0.270, 20, 0.024)
        rev(g, [(0.19, -0.232), (0.19, -0.128)], 20, lvl=1)


def running_gear(g):
    LINKS.clear()
    SV.TRACK_LINKS.clear()
    nd, top = track_nodes()
    pins, pitch, nd = SV.track_pins(nd, SPEC, top=top)
    Rp = nd[0][1]
    ph = SV.sprocket_phase(pins, SPR, Rp)
    print(f'palet: {len(pins)} bakla, adım {pitch * 1000:.1f} mm, dişli yarıçapı {Rp:.4f}')
    for s in (1, -1):
        xc = s * XT
        track(g, xc, pins)
        for z in WZ:
            roadwheel(g, xc, s, (z, WY))
        idler(g, xc, s, IDL)
        sprocket(g, xc, s, SPR, ph)


# ================================================================ gövde
def tub(g):
    """Gövde teknesi: yalnız görünen yüzler. Yan levhada her tekerin arkasında yay kuyusunun yarığı."""
    def side(g):
        quad(g, [(XH, 0.385, -3.10), (XH, 0.37, 1.78), (XH, 0.57, 2.17), (XH, 0.77, 2.25), (XH, 0.80, 2.19), (XH, 0.80, -3.22), (XH, 0.57, -3.22)],
             (1, 0, 0))
        quad(g, [(XH, 0.80, -3.22), (XH, 0.80, 2.19), (XH, 1.078, 1.655), (XH, 1.088, 1.60), (XH, 1.20, 0.90), (XH, 1.20, -2.04), (XH, 1.16, -2.46),
                 (XH, 1.16, -3.22)], (1, 0, 0))
        for z in WZ:
            with g.lvl(1):
                pad(g, (XH, 0.60, z), (1, 0, 0), (0, 1, 0), 0.15, 0.50, 0.008)
                quad(g, [(XH + 0.0095, 0.40, z - 0.045), (XH + 0.0095, 0.40, z + 0.045), (XH + 0.0095, 0.80, z + 0.045), (XH + 0.0095, 0.80, z - 0.045)],
                     (1, 0, 0), WIN_C, BLACK)
    both(g, side)
    X = XH
    quad(g, [(-X, 0.385, -3.10), (X, 0.385, -3.10), (X, 0.37, 1.78), (-X, 0.37, 1.78)], (0, -1, 0))
    quad(g, [(-X, 0.37, 1.78), (X, 0.37, 1.78), (X, 0.57, 2.17), (-X, 0.57, 2.17)], (0, -1, 1))
    quad(g, [(-X, 0.57, 2.17), (X, 0.57, 2.17), (X, 0.77, 2.25), (-X, 0.77, 2.25)], (0, 0, 1))
    quad(g, [(-X, 0.385, -3.10), (X, 0.385, -3.10), (X, 0.57, -3.22), (-X, 0.57, -3.22)], (0, -1, -1))
    quad(g, [(-X, 0.57, -3.22), (X, 0.57, -3.22), (X, 0.93, -3.22), (-X, 0.93, -3.22)], (0, 0, -1))


def front_deck(g):
    """Ön eğik levha, üstüne binen güverte levhasının kenarı ve ön güverte tek kabuk (uzak görünüşte araları açılmasın); yuvarlak
    kapağın altı delik (kapak çökünce altından kara levha çıkmasın). Sürücü kulesinin altı da boş."""
    X = XH
    z0, zk = 0.77, 1.592
    xs = (-X, -0.80, -0.082, X)
    bm = bmesh.new()
    row = lambda y, z, xx=xs: [bm.verts.new((x, y, z)) for x in xx]

    def face(vs, d):
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(Vector(d)) < 0:
            f.normal_flip()
    e0 = row(0.77, 2.25, (-X, X))
    r1, r2 = row(yglac(1.662), 1.662), row(1.0905, 1.660)
    r3, r4 = row(ydeck(1.5945) + 0.0095, 1.5945), row(ydeck(zk), zk)
    for t in ((e0[0], r1[1], r1[0]), (e0[0], r1[2], r1[1]), (e0[0], r1[3], r1[2]), (e0[0], e0[1], r1[3])):
        face(t, (0, 1, 1))
    for (P, Q, d) in ((r1, r2, (0, 0, 1)), (r2, r3, (0, 1, 0)), (r3, r4, (0, 0, -1))):
        for k in range(3):
            face((P[k], P[k + 1], Q[k + 1], Q[k]), d)
    face((r1[0], r2[0], r3[0], r4[0]), (-1, 0, 0))
    face((r1[3], r2[3], r3[3], r4[3]), (1, 0, 0))
    pts = [(X, z0), (X, zk), (-0.082, zk), (-0.80, zk), (-X, zk), (-X, z0), (-0.77, z0), (-0.77, 1.38), (-0.112, 1.38), (-0.112, z0)]      # kulenin 3 cm altına girer
    own = {1: r4[3], 2: r4[2], 3: r4[1], 4: r4[0]}
    hole = circle(0.385, 1.185, 0.335, 24)
    vs = [own.get(i) or bm.verts.new((x, ydeck(z), z)) for i, (x, z) in enumerate(pts)] + [bm.verts.new((x, ydeck(z), z)) for (x, z) in hole]
    for t in tessellate_polygon([[Vector((x, z, 0)) for (x, z) in pts], [Vector((x, z, 0)) for (x, z) in hole]]):
        face([vs[i] for i in t], (0, 1, 0))
    g.put(bm)
    # üst yapının ön levhası: şaşırtmalı üç sıra yuvarlak cıvata (4-3-4)
    for (xa, xb) in ((-0.094, XS1), (-XS1, -0.788)):
        quad(g, [(xa, ydeck(z0), z0), (xb, ydeck(z0), z0), (xb, ROOF, z0), (xa, ROOF, z0)], (0, 0, 1))
    for (y, xs) in ((1.300, (-0.045, 0.263, 0.515, 0.815)), (1.238, (0.105, 0.388, 0.668)), (1.176, (-0.045, 0.263, 0.515, 0.80))):
        for x in xs:
            stud(g, (x, y, z0), (0, 0, 1), 0.0155)


def roof(g):
    """Üst levha (kule halkası delikli), dışa eğik motor kapakları, üst yapının yanları ve arka eğik levha. Kabarık kapakların ve kapıların
    altı delik: AO'su kara gizli levha uzak görünüşte ortaya çıkmasın."""
    flat(g, [(XS1, 0.77), (-XS1, 0.77), (-XS1, -0.80), (-XC, -0.80), (XC, -0.80), (XS1, -0.80)], [circle(0, 0, RING_R, 36)], at=ROOF, plane='xz', out=1)
    doors = [(-1.625, -1.045), (-2.360, -1.770), (-3.135, -2.567)]      # kapıların 6 cm içinde: uzak görünüşte aralık açılmasın
    flat(g, [(XC, -0.80), (-XC, -0.80), (-XC, -3.20), (XC, -3.20)], [[(-0.325, a), (0.325, a), (0.325, b), (-0.325, b)] for (a, b) in doors], at=ROOF, plane='xz', out=1)

    def side(g):
        quad(g, [(XS1, 1.20, 0.77), (XS1, 1.20, -0.80), (XS1, ROOF, -0.80), (XS1, ROOF, 0.77)], (1, 0, 0))
        quad(g, [(XC, ROOF, -0.80), (XS1, ROOF, -0.80), (XS1, 1.20, -0.80), (XS2, 1.20, -0.80), (XS2, eaves(-0.80), -0.80)], (0, 0, -1))
        on = lambda pts: [(x, ypan(x, z), z) for (x, z) in pts]
        a, b, za, zb, XB = 0.455, 0.735, -2.275, -0.900, XH + 0.010
        joined(g, [(on([(XC, -0.80), (XS2, -0.80), (XS2, -2.29), (XC, -2.29)]), [on([(a, za), (b, za), (b, zb), (a, zb)])], (0, 1, 0)),
                  (on([(XC, -2.29), (XS2, -2.29), (XS2, -3.327), (XC, -3.20)]), [on([(0.455, -2.610), (0.735, -2.770), (0.735, -3.235), (0.455, -3.150)])], (0, 1, 0)),
                  ([(XS2, 1.20, -0.80), (XS2, 1.20, -2.02), (XS2, 1.16, -2.48), (XS2, 1.16, -3.327), (XS2, ypan(XS2, -3.327), -3.327),
                    (XS2, ypan(XS2, -2.29), -2.29), (XS2, ypan(XS2, -0.80), -0.80)], [], (1, 0, 0)),
                  # basamak: dış kenarı yan duvarın 1 cm üstüne taşar (uzak görünüşte aralık açılmasın)
                  ([(XS1, 1.20, 0.90), (XB, 1.20, 0.90), (XB, 1.20, -0.80), (XS1, 1.20, -0.80)], [], (0, 1, 0)),
                  ([(XS1, 1.20, -0.80), (XB, 1.20, -0.80), (XB, 1.20, -2.02), (XS2, 1.20, -2.02), (XS2, 1.20, -0.80)], [], (0, 1, 0)),
                  ([(XS2, 1.20, -2.02), (XB, 1.20, -2.02), (XB, 1.16, -2.48), (XS2, 1.16, -2.48)], [], (0, 1, 0)),
                  ([(XS2, 1.16, -2.48), (XB, 1.16, -2.48), (XB, 1.16, -3.327), (XS2, 1.16, -3.327)], [], (0, 1, 0)),
                  ([(XS1, 1.115, 0.90), (XB, 1.115, 0.90), (XB, 1.20, 0.90), (XS1, 1.20, 0.90)], [], (0, 0, 1))])
        # ön güverteyle çamurluk arasındaki alçak duvarın iç yüzü
        quad(g, [(XS1, 1.115, 0.768), (XS1, 1.115, 0.90), (XS1, 1.20, 0.90), (XS1, 1.20, 0.768)], (-1, 0, 0))
        quad(g, [(XH, ydeck(0.90) - 0.004, 0.90), (XH, 1.082, 1.60), (XH, 1.074, 1.662), (XH, yfen(1.662) + 0.001, 1.662), (XH, yfen(0.90) + 0.001, 0.90)], (-1, 0, 0))
    both(g, side)
    # arka eğik levha: motor kapaklarının arka kenarından panjur kutusunun üstüne
    e = eaves(-3.327)
    quad(g, [(XC, ROOF, -3.20), (-XC, ROOF, -3.20), (-XS2, e, -3.327), (XS2, e, -3.327)], (0, 1, -1))


def nose(g):
    """Burun ve ön eğik levha: iki sıra yuvarlak başlı cıvata, farlar ve koruyucu halkaları, tapalar, çeki kancaları, köşelerde
    kilitli çeki gözleri, çamurluk köşebentleri."""
    gM = lambda x, z: basis((x, yglac(z), z), N_GL, (0, 1, 0))
    zb = lambda y: 2.17 + (y - 0.57) * 0.4
    for y in (0.605, 0.738):
        for k in range(-3, 4):
            nut(g, (k * 0.153, y, zb(y)), N_NOSE, 0.030, h=0.014)
    weld(g, [(-0.92, 0.772, 2.2505), (0.92, 0.772, 2.2505)], 0.006)

    def side(g):
        # far: küre çanak, düz cam yerine yarıklı karartma kapağı, ayak, kablo
        xl, yl, zl = 0.500, 0.962, 2.055
        rev(g, [(0.0, -0.066), (0.030, -0.061), (0.052, -0.040), (0.061, -0.012), (0.062, 0.016), (0.067, 0.018), (0.067, 0.030), (0.060, 0.036),
                (0.0, 0.039)], 22, c=(xl, yl, zl), axis='z')
        bx(g, (xl, yl + 0.004, zl + 0.0395), (0.084, 0.011, 0.007), WIN_C, BLACK, lvl=1)
        skin(g, [[(xl - w, yl + y, zl + z) for (y, z) in ((0.012, 0.036), (0.020, 0.036), (0.013, 0.060), (0.007, 0.060))] for w in (-0.046, 0.046)], lvl=1)
        cylp(g, (xl, yl - 0.052, zl - 0.010), (xl, yglac(zl) - 0.005, zl - 0.010), 0.018, n=10, caps=False)
        with g.lvl(1):
            raised(g, circle(0, 0, 0.042, 12), gM(xl, zl - 0.005), 0.008)
            tube(g, [(xl, yl - 0.01, zl - 0.058), (xl + 0.005, yl - 0.03, zl - 0.095), (xl + 0.015, yglac(zl - 0.13) + 0.004, zl - 0.13)], 0.0055, BLACK_C, RUBBER, n=6)
        # ters U koruyucular (iki yanında birer)
        for x in (xl - 0.090, xl + 0.090):
            za, zc = 2.205, 1.960
            ya, yb = yglac(za), yglac(zc)
            tube(g, [(x, ya, za), (x, ya + 0.10, za - 0.003), (x, 1.010, za - 0.015), (x, 1.042, za - 0.048), (x, 1.056, za - 0.095), (x, 1.056, zc + 0.095),
                     (x, 1.045, zc + 0.045), (x, 1.020, zc + 0.012), (x, yb, zc)], 0.0095, n=8, caps=False)
            with g.lvl(1):
                for z in (za, zc):
                    raised(g, circle(0, 0, 0.023, 10), gM(x, z), 0.007)
                nut(g, (x + (0.010 if x > xl else -0.010), 0.972, zc + 0.012), (1 if x > xl else -1, 0, 0), 0.016, lvl=2)
        # yuvarlak tapa
        raised(g, circle(0, 0, 0.050, 18), gM(0.795, 1.985), 0.007)
        with g.lvl(2):
            nut(g, tuple(gM(0.795, 1.985) @ Vector((0, 0, 0.007))), N_GL, 0.030)
        # çekme kancası: 2×3 cıvatalı taban ve aşağı kıvrık gaga
        M = basis((0.690, 0.668, zb(0.668)), N_NOSE, (0, 1, 0))
        raised(g, rect(0.120, 0.150), M, 0.012)
        with g.at(M):
            prism(g, [(0.010, 0.040), (0.040, 0.046), (0.074, 0.030), (0.092, -0.004), (0.092, -0.040), (0.078, -0.062), (0.060, -0.062), (0.062, -0.030),
                      (0.052, -0.008), (0.034, 0.002), (0.010, 0.0)], -0.0185, 0.0185, 'zy', bev=0.006)
            with g.lvl(2):
                for (a, b) in ((-0.042, 0.052), (0.042, 0.052), (-0.042, 0.0), (0.042, 0.0), (-0.042, -0.052), (0.042, -0.052)):
                    nut(g, (a, b, 0.012), (0, 0, 1), 0.024)
        # köşedeki çeki gözü (eğik levhaya ve buruna cıvatalı köşebent) ve kilidi
        raised(g, [(0.055, 0.16), (-0.045, 0.16), (-0.055, 0.0), (0.060, 0.0)], basis((0.892, yglac(2.248), 2.248), N_GL, (0, 0, -1)), 0.012)
        raised(g, rect(0.115, 0.165), basis((0.892, 0.672, zb(0.672)), N_NOSE, (0, 1, 0)), 0.012)
        with g.lvl(2):
            for (x, z) in ((0.858, 2.125), (0.928, 2.125)):
                nut(g, tuple(gM(x, z) @ Vector((0, 0, 0.012))), N_GL, 0.024)
            for (a, b) in ((-0.038, 0.045), (0.038, 0.045), (-0.038, -0.050), (0.038, -0.050)):
                nut(g, (0.892 + a, 0.672 + b, zb(0.672 + b) + 0.012), N_NOSE, 0.024)
        with g.at(Tr(0.896, 0.838, 2.285)):
            prism(g, [(-0.115, 0.052), (-0.028, 0.034), (0.012, 0.030), (0.032, 0.008), (0.030, -0.018), (0.008, -0.034), (-0.030, -0.110), (-0.062, -0.150),
                      (-0.090, -0.060)], -0.0165, 0.0165, 'zy', bev=0.004)
            tube(g, [(-0.030, 0.0, 0.0), (-0.036, -0.022, 0.006), (-0.052, -0.052, 0.016), (-0.053, -0.088, 0.026), (-0.034, -0.116, 0.034), (0.0, -0.127, 0.037),
                     (0.034, -0.116, 0.034), (0.053, -0.088, 0.026), (0.052, -0.052, 0.016), (0.036, -0.022, 0.006), (0.030, 0.0, 0.0)], 0.0125, D, STEEL, n=8)
            for s in (-1, 1):
                rev(g, [(0.0, s * 0.030 - 0.010), (0.024, s * 0.030 - 0.010), (0.024, s * 0.030 + 0.010), (0.0, s * 0.030 + 0.010)], 12, D, STEEL, lvl=1)
            cylp(g, (-0.056, 0.0, 0.0), (0.056, 0.0, 0.0), 0.0125, D, STEEL, n=9)
            rev(g, [(0.0, 0.050), (0.021, 0.050), (0.021, 0.062), (0.0, 0.064)], 10, D, STEEL, lvl=1)
        # çamurluğun köşebendi: eğik levhaya dört cıvatalı pahlı taban, çamurluğun iç kenarına ve üstüne dönen dik flanş
        zs = 1.760
        M = basis((0.872, yglac(1.800), 1.800), N_GL, (0, 0, -1))
        raised(g, [(0.072, -0.058), (0.072, 0.075), (-0.058, 0.075), (-0.072, 0.050), (-0.072, -0.018), (-0.030, -0.058)], M, 0.010)
        with g.lvl(2):
            for (a, b) in ((-0.050, -0.006), (-0.050, 0.050), (0.010, 0.055), (0.050, 0.055)):
                nut(g, tuple(M @ Vector((a, b, 0.010))), N_GL, 0.019)
        yt = yfen(zs)
        prism(g, [(0.812, yglac(zs)), (0.818, yglac(zs) + 0.014), (0.858, yglac(zs) + 0.034), (0.900, yt - 0.010), (0.930, yt + 0.020),
                  (0.965, yt + 0.032), (1.316, yt + 0.030), (1.319, yt + 0.002), (XH, yt + 0.002), (XH, yglac(zs))],
              zs - 0.004, zs + 0.004, 'xy', bev=0.0025)
        with g.at(basis((1.150, yfen(zs + 0.022), zs + 0.022), (0, 1, 0.1107), (0, 0, 1))):
            raised(g, rect(0.33, 0.036), ID_, 0.005, lvl=1)
            with g.lvl(2):
                for x in (-0.13, 0.0, 0.13):
                    nut(g, (x, 0.004, 0.005), (0, 0, 1), 0.017)
        nut(g, (0.912, yglac(zs) + 0.048, zs + 0.004), (0, 0, 1), 0.024, lvl=2)
    both(g, side)


def driver_hood(g):
    """Sürücü kulesi (sağda, x -0,80…-0,082): solda (aracın sağı) yuvarlatılmış tabanca kapağı, ortada siperli görüş bloğu ve U kolu,
    dikey menteşe borusu, iri cıvatalar; tavanda iki kanatlı kapak."""
    x0, x1 = -0.80, -0.082
    zf = 1.41
    poly = [(0.77, 1.10), (zf, 1.085), (zf, 1.40), (1.115, 1.43), (0.77, 1.43)]
    prism(Drop(g, (0, -1, 0), (0, 0, -1)), poly, x0, x1, 'zy', bev=0.008)
    quad(g, [(x0 + 0.004, ROOF, 0.77), (x1 - 0.004, ROOF, 0.77), (x1 - 0.004, 1.426, 0.77), (x0 + 0.004, 1.426, 0.77)], (0, 0, -1))
    F = lambda x, y: basis((x, y, zf), (0, 0, 1), (0, 1, 0))
    # tavan levhasının öne taşan kenarı
    skin(g, [[(x, y, z) for (y, z) in ((1.388, zf - 0.02), (1.388, zf + 0.016), (1.404, zf + 0.016), (1.4125, zf - 0.03))] for x in (x0 - 0.004, x1 + 0.004)], skip=(3,))
    # tabanca kapağı: yuvarlak köşeli taban, bombeli blok
    raised(g, [(p[0], p[1]) for p in rrect(-0.082, -0.095, 0.082, 0.095, 0.022, 3)], F(-0.646, 1.232), 0.008)
    pr = [(p[0], p[1]) for p in rrect(-0.066, -0.080, 0.066, 0.080, 0.018, 3)]
    sec = [[(p[0] * k, p[1] * k, z) for p in pr] for (k, z) in ((1.0, 0.006), (1.0, 0.030), (0.93, 0.046), (0.74, 0.055))]
    with g.at(F(-0.646, 1.232)):
        skin(g, sec, caps=(False, True))
        for s in (-1, 1):
            bx(g, (s * 0.070, 0.052, 0.018), (0.018, 0.030, 0.026), lvl=1)
    # görüş bloğu: çerçeve, üstte öne taşan siper, içinde yarık, altta kapak
    raised(g, rect(0.262, 0.236), F(-0.368, 1.236), 0.010)
    with g.at(F(-0.366, 1.236)):
        # siper: yandan üçgen iki yanak ve üst levha
        skin(g, [[(-0.112, 0.082, 0.010), (0.112, 0.082, 0.010), (0.112, 0.098, 0.010), (-0.112, 0.098, 0.010)],
                 [(-0.092, 0.070, 0.066), (0.092, 0.070, 0.066), (0.092, 0.082, 0.062), (-0.092, 0.082, 0.062)]], caps=(False, True))
        for s in (-1, 1):
            skin(g, [[(s * 0.112, 0.082, 0.010), (s * 0.098, 0.082, 0.010), (s * 0.070, 0.004, 0.010), (s * 0.084, 0.004, 0.010)],
                     [(s * 0.092, 0.070, 0.062), (s * 0.079, 0.070, 0.062), (s * 0.058, 0.004, 0.040), (s * 0.071, 0.004, 0.040)]], caps=(False, True), lvl=1)
        quad(g, [(-0.082, 0.026, 0.0112), (0.082, 0.026, 0.0112), (0.086, 0.072, 0.0112), (-0.086, 0.072, 0.0112)], (0, 0, 1), WIN_C, BLACK, lvl=1)
        # alttaki eğik kapak (açık renkli yamuk)
        skin(g, [[(-0.060, -0.052, 0.010), (0.060, -0.052, 0.010), (0.068, 0.024, 0.010), (-0.068, 0.024, 0.010)],
                 [(-0.044, -0.044, 0.050), (0.044, -0.044, 0.050), (0.064, 0.022, 0.030), (-0.064, 0.022, 0.030)]], caps=(False, True))
        # U biçimli kol: iki yandaki pimden altından dolanır
        tube(g, [(-0.128, 0.040, 0.026), (-0.130, 0.008, 0.044), (-0.104, -0.038, 0.066), (-0.060, -0.064, 0.074), (0.060, -0.064, 0.074), (0.104, -0.038, 0.066),
                 (0.130, 0.008, 0.044), (0.128, 0.040, 0.026)], 0.0135, None, PAINT, n=8)
        for s in (-1, 1):
            rev(g, [(0.0, -0.014), (0.021, -0.014), (0.021, 0.014), (0.0, 0.014)], 12, c=(s * 0.128, 0.044, 0.024), lvl=1)
    # menteşe borusu
    cylp(g, (-0.196, 1.092, zf + 0.012), (-0.196, 1.395, zf + 0.012), 0.0215, n=12)
    with g.lvl(1):
        for y in (1.150, 1.245, 1.340):
            cylp(g, (-0.196, y - 0.022, zf + 0.012), (-0.196, y + 0.022, zf + 0.012), 0.0255, n=12)
            bx(g, (-0.228, y, zf + 0.014), (0.045, 0.034, 0.014))
    # cıvatalar
    for y in (1.365, 1.250, 1.130):
        stud(g, (-0.779, y, zf), (0, 0, 1), 0.0145)
    for (x, y) in ((-0.646, 1.366), (-0.646, 1.112), (-0.136, 1.345), (-0.136, 1.160), (-0.50, 1.112), (-0.27, 1.112)):
        stud(g, (x, y, zf), (0, 0, 1), 0.0155)
    # aracın sağına bakan yüz: U tutamak, beş iri cıvata, küçük gözetleme yarığı; sol yüzde beş cıvata
    handle(g, (x0, 1.255, 1.02), (x0, 1.255, 1.185), (-1, 0, 0), h=0.045, r=0.008, n=8)
    for (z, y) in ((0.87, 1.385), (1.10, 1.385), (1.34, 1.350), (1.34, 1.155), (0.90, 1.150)):
        stud(g, (x0, y, z), (-1, 0, 0), 0.0155)
    for (z, y) in ((0.86, 1.39), (1.08, 1.39), (1.34, 1.360), (1.34, 1.215), (1.10, 1.155), (0.86, 1.155)):
        stud(g, (x1, y, z), (1, 0, 0), 0.0155)
    weld(g, [(x0, 1.429, 0.80), (x0, 1.429, 1.112), (x0, 1.40, 1.408)], 0.005)
    weld(g, [(x1, 1.429, 0.80), (x1, 1.429, 1.112), (x1, 1.40, 1.408)], 0.005)
    # tavanda sürücü kapağı (iki kanat) ve ön menteşe kulakları
    for (xa, xb) in ((-0.735, -0.445), (-0.437, -0.147)):
        raised(g, rect(xb - xa, 0.28), basis(((xa + xb) / 2, 1.43, 0.945), (0, 1, 0), (0, 0, 1)), 0.010)
    with g.lvl(1):
        for x in (-0.735, -0.147):
            for z in (0.86, 1.03):
                strap_hinge(g, (x, 1.431, z), (0, 1, 0), (0, 0, 1), L=0.07, r=0.0085, leaf=0.035)
        handle(g, (-0.49, 1.440, 1.035), (-0.40, 1.440, 1.035), (0, 1, 0), h=0.016, r=0.005)
    nh = Vector((0, 0.295, 0.030)).normalized()
    for x in (-0.745, -0.235):
        lug_hinge(g, (x, 1.4065, 1.348), nh, (0, 0, -1), 0.9)


def left_plate(g):
    """Sol ön güvertedeki yuvarlak kapak (Mk III'te kalkan ön makineli tüfek kulesinin yerinde): neredeyse sıfır oturan disk, arkada iki
    menteşe, önde iki mandal ve U tutamak."""
    xc, zc, R = 0.385, 1.185, 0.362
    nrm = Vector((0, 1, 0.0506)).normalized()
    M = basis((xc, ydeck(zc), zc), nrm, (0, 0, 1))        # yerel y ileri, yerel x aracın sağına
    raised(g, circle(0, 0, R, 40), M, 0.008)
    with g.at(M):
        for x in (-0.170, 0.170):
            yb = -math.sqrt(R * R - x * x)
            with g.lvl(1):
                cylp(g, (x - 0.052, yb - 0.012, 0.012), (x + 0.052, yb - 0.012, 0.012), 0.011, n=8)
                raised(g, [(-0.026 + x, yb - 0.008), (0.026 + x, yb - 0.008), (0.012 + x, yb + 0.062), (-0.012 + x, yb + 0.062)], Tr(0, 0, 0.008), 0.009)
                for s in (-1, 1):
                    bx(g, (x + s * 0.044, yb - 0.018, 0.008), (0.022, 0.030, 0.016))
            nut(g, (x, yb + 0.038, 0.017), (0, 0, 1), 0.016, lvl=2)
        handle(g, (-0.062, R - 0.030, 0.008), (0.062, R - 0.030, 0.008), (0, 0, 1), h=0.045, r=0.0085, n=8)
        with g.lvl(1):
            for s in (-1, 1):
                a = math.radians(52)
                with g.at(Tr(s * R * math.cos(a), R * math.sin(a), 0.0) @ Rz(-s * math.radians(38))):
                    raised(g, rect(0.036, 0.085), Tr(0, -0.01, 0.006), 0.010)
                    nut(g, (0, 0.012, 0.016), (0, 0, 1), 0.018, lvl=2)


def fender(g):
    """Çamurluk (sol; aynalanır): eğik ön kısım, kırık ön yüz ve yan etek, düz orta kısım, eğimle inen arka tepsi (kenarı çentikli dik
    levha), yan etek ve arka paçalık."""
    A = (XH, yfen(0.90), 0.90)
    B = (XF, yfen(0.90), 0.90)
    C_, E = (XF, 1.040, 2.39), (1.0, 1.040, 2.39)
    F_ = (XH, yfen(1.95), 1.95)
    T_, Ti = (XF, 0.722, 2.53), (1.0, 0.722, 2.53)
    U_, Ui = (XF, 0.635, 2.407), (1.0, 0.635, 2.407)
    W = (XH, 0.56, 2.17)
    sheet(g, [[A, B, C_, E, F_], [E, C_, T_, Ti], [Ti, T_, U_, Ui],
              [B, C_, T_, U_, (XF, 0.785, 2.035), (XF, 1.026, 1.373), (XF, 1.145, 1.05), (XF, 1.145, 0.90)],
              [F_, E, W], [E, Ti, W], [Ti, Ui, W]],
          [(0, 1, 0), (0, 0, 1), (0, -0.3, 1), (1, 0, 0), (-1, 0, 0), (-1, 0, 0), (-1, 0, 0)], t=0.006)
    # düz kısım: üstte yalnız sandıkların dışında kalan şerit, dış dudak; eğimle inen kısım
    xs = 1.235
    zs, zt = -2.02, -2.48
    sheet(g, [[(xs, YF, 0.90), (XF, YF, 0.90), (XF, YF, zs), (xs, YF, zs)],
              [(XF, YF, 0.90), (XF, 1.145, 0.90), (XF, 1.145, zs), (XF, YF, zs)]], [(0, 1, 0), (1, 0, 0)], t=0.005)
    # sandık uçlarının altında ve arasında kalan dar aralık
    quad(g, [(XH, YF - 0.0008, 0.86), (xs + 0.004, YF - 0.0008, 0.86), (xs + 0.004, YF - 0.0008, 0.912), (XH, YF - 0.0008, 0.912)], (0, 1, 0))
    quad(g, [(XH, YF - 0.0008, -0.47), (xs + 0.004, YF - 0.0008, -0.47), (xs + 0.004, YF - 0.0008, -0.36), (XH, YF - 0.0008, -0.36)], (0, 1, 0))
    # eğik ön levhanın yan kenarı ile çamurluğun iç levhası arası ve güvertenin yanından yükselen gövde levhasının iç yüzü
    yk, k1, k2 = yfen(1.95), 0.278 / 0.535, (yfen(1.95) - 0.56) / 0.22      # gövde kenarının ve iç levha kenarının eğimi
    zk = (yk + k2 * 1.95 - 1.078 - k1 * 1.655) / (k2 - k1)                   # ikisinin kesiştiği köşe
    ek = [[(1.200, 0.90), (YF, 0.90), (yfen(1.60), 1.60), (1.088, 1.60)], [(1.088, 1.60), (yfen(1.60), 1.60), (yfen(1.655), 1.655), (1.078, 1.655)],
          [(1.078, 1.655), (yfen(1.655), 1.655), (yk, 1.95), (1.078 - k1 * (zk - 1.655), zk)]]
    for q_ in ek:
        quad(g, [(XH, y, z) for (y, z) in q_], (1, 0, 0))
    quad(g, [(XH - (0.0003 if k in (0, 1) else 0.0), y, z) for k, (y, z) in enumerate(ek[2])], (-1, 0, 0))
    quad(g, [(XH - 0.0015, ydeck(0.79) - 0.004, 0.79), (XH - 0.0015, YF - 0.004, 0.79), (XH - 0.0015, yfen(0.90) - 0.004, 0.90), (XH - 0.0015, 1.0880, 1.60),
             (XH - 0.0015, ydeck(1.59) - 0.004, 1.59)], (-1, 0, 0))
    xk = XF - 0.003
    sheet(g, [[(xs, YF, zs), (xk, YF, zs), (xk, YT, zt), (xs, YT, zt)],
              [(xk, YF, zs), (xk, 1.145, zs), (xk, 1.140, -2.10), (xk, 1.053, -2.404), (xk, 0.953, -2.694), (xk, 0.878, -2.931), (xk, 0.815, -3.150),
               (xk, YT, -3.153), (xk, YT, zt)]], [(0, 1, 0), (1, 0, 0)], t=0.005)
    quad(g, [(XH, YF, zs), (xs, YF, zs), (xs, YT, zt), (XH, YT, zt)], (0, 1, 0))
    ze = -3.352
    quad(g, [(XH, YT, zt), (XF, YT, zt), (XF, YT, ze), (XH, YT, ze)], (0, 1, 0))
    quad(g, [(XH, YT - 0.010, -3.19), (XH, YT, -3.19), (XH, YT, ze), (XH, YT - 0.010, ze)], (-1, 0, 0))
    for (pa, pb) in (((YF, 0.90), (YF, zs)), ((YF, zs), (YT, zt)), ((YT, zt), (YT, ze))):
        quad(g, [(XH, pa[0] - 0.010, pa[1]), (XF - 0.008, pa[0] - 0.010, pa[1]), (XF - 0.008, pb[0] - 0.010, pb[1]), (XH, pb[0] - 0.010, pb[1])], (0, -1, 0))
    # tepsinin dış kenar levhası: toz çekmecelerinin önünde iki çentik, arka köşeleri pahlı
    lip = [(-2.525, 1.050), (-2.525, 1.170), (-2.592, 1.170), (-2.592, 1.126), (-2.746, 1.126), (-2.746, 1.170), (-3.097, 1.170), (-3.097, 1.126), (-3.332, 1.126),
           (-3.332, 1.170), (-3.366, 1.170), (-3.386, 1.150), (-3.386, 1.070), (-3.366, 1.050)]
    plate(g, lip, [], XF - 0.003, XF + 0.003, 'zy', bev=0.0)
    # tepsinin arka dudağı, üç cıvata
    boxr(g, 1.0, XF - 0.003, 1.092, 1.152, ze - 0.004, ze + 0.004)
    with g.lvl(2):
        for x in (1.045, 1.152, 1.262):
            nut(g, (x, 1.120, ze - 0.004), (0, 0, -1), 0.017)
    # arka paçalık: yan üçgenler, eğik arka yüz, altta öne dönen kenar
    a, b, c_, d, e = (1.105, -3.153), (1.105, -3.231), (0.802, -3.445), (0.742, -3.378), (0.815, -3.150)
    P_ = lambda x, p: (x, p[0], p[1])
    sheet(g, [[P_(xk, p) for p in (a, b, c_, d, e)], [P_(1.0, b), P_(xk, b), P_(xk, c_), P_(1.0, c_)], [P_(1.0, c_), P_(xk, c_), P_(xk, d), P_(1.0, d)],
              [P_(1.0, p) for p in (a, b, c_, d, e)]], [(1, 0, 0), (0, 0.6, -1), (0, -1, -0.5), (-1, 0, 0)], t=0.005)
    # paçalığın ek yeri ve pres kaburgalar
    boxr(g, XF - 0.004, XF + 0.0035, 0.815, 1.045, -3.158, -3.140, lvl=1)
    rib(g, (xk, 1.070, -2.589), (xk, 0.963, -3.094), (1, 0, 0), w=0.036, h=0.008)
    rib(g, (XF, 1.158, 1.135), (XF, 0.928, 1.97), (1, 0, 0), w=0.036, h=0.008)
    for x in (1.02, 1.12, 1.225):
        rib(g, (x, YF - 0.0065, zs - 0.03), (x, YT + 0.0065, zt + 0.03), (0, 0.975, 0.222), w=0.030, h=0.007)
    # ek kayışı, kenar perçinleri, dudaktaki cıvata çiftleri
    ya, yb = yfen(2.04) - 0.006, 0.788
    pad(g, (XF, (ya + yb) / 2, 2.041), (1, 0, 0), (0, 1, 0), 0.040, ya - yb, 0.005, lvl=1)
    with g.lvl(1):
        for z in (0.33, -1.31):
            pad(g, (XF, 1.174, z), (1, 0, 0), (0, 1, 0), 0.12, 0.040, 0.006)
        # eğimli kısmın başındaki yuvarlak uçlu bağlantı levhası
        raised(g, [(0.0, 0.022), (-0.008, 0.021), (-0.015, 0.012), (-0.018, 0.0), (-0.015, -0.012), (-0.008, -0.021), (0.0, -0.022), (0.10, -0.022), (0.10, 0.022)],
               basis((XF - 0.003, 1.1735, -2.055), (1, 0, 0), (0, 0.981, -0.192)), 0.006)
    with g.lvl(2):
        for z in (0.33, -1.31):
            for dz in (-0.036, 0.036):
                nut(g, (XF + 0.006, 1.174, z + dz), (1, 0, 0), 0.020)
        for y in (0.83, 0.93, 1.03):
            nut(g, (XF + 0.005, y, 2.041), (1, 0, 0), 0.016)
        for (y0, z0, y1, z1, n) in ((1.155, 0.85, 1.155, -1.95, 24), (1.018, 2.33, 1.150, 1.16, 9), (0.806, 2.06, 0.990, 1.55, 5)):
            rv_line(g, (XF, y0, z0), (XF, y1, z1), n, (1, 0, 0), 0.0072)
        for (y, z) in ((1.128, -2.23), (1.055, -3.24), (0.82, -3.42), (0.90, -3.20)):
            nut(g, (xk, y, z), (1, 0, 0), 0.017)
        for (x, y, z) in ((1.05, 1.0, -3.30), (1.27, 1.0, -3.30), (1.05, 0.83, -3.42), (1.27, 0.83, -3.42)):
            nut(g, (x, 1.105 - (-3.231 - z) * 0.303 / 0.214, z), (0, 0.577, -0.816), 0.016)
    weld(g, [(XF - 0.002, yfen(0.92), 0.92), (XF - 0.002, 1.040, 2.39), (XF - 0.002, 0.722, 2.53)], 0.0045)


def bin_body(g, z0, z1, xo, xi, yo, ylid_o, yi_top, base, ends=(0.0, 0.0), ridge=None, over=0.016, lip=0.028, xib=None, caps=(True, True)):
    """Kapaklı yan sandık: gövde (tabansız) ve taşan kapak, ayrı kapalı kabuklar. xo dış yüz, xi iç yüz (xib: iç yüzün tabandaki
    yeri); yo kapağın alt kenarı (dışta), ylid_o kapağın dış kenarının üstü, yi_top iç kenarı; ridge (x, y) kapağın sırtı.
    base(z) → (dışta taban, içte taban). ends: gövdenin üst kenarının tabana göre içeri çekilmesi (arka, ön)."""
    e0, e1 = ends
    xib = xi if xib is None else xib

    def ring(z, zt):
        bo, bi = base(z)
        return [(xib, bi, z), (xo, bo, z), (xo, yo, zt), (xi, yi_top - lip, zt)]
    skin(g, [ring(z0, z0 + e0), ring(z1, z1 - e1)], skip=(0, 2), caps=caps)
    rx, ry = ridge or ((xo + xi) / 2, yi_top)
    a, b = z0 + e0 - over, z1 - e1 + over
    sec = [(xo - 0.004, yo - 0.002), (xo + over, yo - 0.002), (xo + over, ylid_o), (rx, ry), (xi - over, yi_top), (xi - over, yi_top - lip), (xi + 0.004, yi_top - lip)]
    skin(g, [[(x, y, z) for (x, y) in sec] for z in (a, b)], skip=(6,))
    return a, b


def bins(g, s, front=True):
    """Yan sandıklar: s=+1 sol (ön, orta, arka), s=-1 sağ (orta, arka)."""
    with g.at(Sc(s, 1, 1)):
        flatb = lambda z: (YF + 0.001, YF + 0.001)
        # arka uzun sandık
        a, b = bin_body(g, -2.035, -0.43, 1.275, 0.945, 1.302, 1.330, 1.372, flatb, ends=(0.02, 0.05), ridge=(1.06, 1.398))
        lidn = Vector((0.068, 0.227, 0)).normalized()
        lid = lambda x: 1.330 + (1.287 - x) * 0.068 / 0.227
        for x in (1.225, 1.105):
            rib(g, (x, lid(x), a + 0.05), (x, lid(x), b - 0.05), lidn, w=0.028, h=0.007)
        rib(g, (1.275, 1.250, -1.98), (1.275, 1.250, -0.50), (1, 0, 0), w=0.034, h=0.008)
        for z in (-0.594, -1.223, -1.856):
            latch(g, (1.288, 1.314, z), (1, 0.12, 0), (0, 1, 0), 1.0)
        with g.lvl(2):
            rv_line(g, (1.275, 1.283, -0.52), (1.275, 1.283, -1.98), 14, (1, 0, 0), 0.0062)
            rv_line(g, (1.275, 1.219, -0.52), (1.275, 1.219, -1.98), 14, (1, 0, 0), 0.0062)
            rv_line(g, (1.268, 1.3365, a + 0.012), (1.268, 1.3365, b - 0.012), 16, lidn, 0.0055)
        # orta sandık (biraz yüksek, uçları eğik)
        a, b = bin_body(g, -0.40, 0.895, 1.275, 0.945, 1.315, 1.343, 1.385, flatb, ends=(0.05, 0.075), ridge=(1.06, 1.411))
        lid2 = lambda x: lid(x) + 0.013
        for x in (1.225, 1.105):
            rib(g, (x, lid2(x), a + 0.05), (x, lid2(x), b - 0.05), lidn, w=0.028, h=0.007)
        rib(g, (1.275, 1.256, -0.33), (1.275, 1.256, 0.79), (1, 0, 0), w=0.034, h=0.008)
        for z in (0.735, 0.235, -0.265):
            latch(g, (1.288, 1.327, z), (1, 0.12, 0), (0, 1, 0), 1.0)
        with g.lvl(2):
            rv_line(g, (1.275, 1.296, -0.30), (1.275, 1.296, 0.78), 10, (1, 0, 0), 0.0062)
            rv_line(g, (1.275, 1.219, -0.34), (1.275, 1.219, 0.84), 10, (1, 0, 0), 0.0062)
            rv_line(g, (1.268, 1.3495, a + 0.012), (1.268, 1.3495, b - 0.012), 13, lidn, 0.0055)
        # arka sandığın arkasında enine boru (alet kabı), uçlarında kapak ve menteşe
        rev(g, [(0.0, 0.955), (0.038, 0.957), (0.045, 0.966), (0.045, 1.296), (0.038, 1.305), (0.0, 1.307)], 16, c=(0, 1.262, -2.088))
        with g.lvl(1):
            for x in (0.995, 1.255):
                rev(g, [(0.045, x - 0.014), (0.050, x - 0.013), (0.050, x + 0.013), (0.045, x + 0.014)], 16, c=(0, 1.262, -2.088))
                bx(g, (x, 1.215, -2.088), (0.03, 0.05, 0.05), drop=(0, -1, 0))
        if front:
            # ön sandık: tabanı çamurluğun eğimini izler, iç yarısı ön güverteye oturur, burnu eğik levhanın üstüne taşar
            fb = lambda z: (yfen(z) + 0.001, ydeck(z) if z < 1.6 else 1.088)
            a, b = bin_body(g, 0.93, 1.945, 1.272, 0.842, 1.333, 1.361, 1.422, fb, ends=(0.0, 0.012), ridge=(1.01, 1.431), over=0.014)
            quad(g, [(0.842, 1.0880, 1.62), (XH, 1.0880, 1.62), (XH, 1.0880, 1.945), (0.842, 1.0880, 1.945)], (0, -1, 0))
            quad(g, [(0.8428, 1.0880, 1.50), (0.8428, 1.1120, 1.50), (0.8428, 1.0960, 1.945), (0.8428, 1.0880, 1.945)], (-1, 0, 0))      # iç yüzün altındaki aralık
            ln = Vector((0.070, 0.276, 0)).normalized()
            for x in (1.235, 1.095):
                yy = 1.361 + (1.286 - x) * 0.070 / 0.276
                rib(g, (x, yy, a + 0.05), (x, yy, b - 0.05), ln, w=0.028, h=0.007)
            rib(g, (0.925, 1.4265, a + 0.05), (0.925, 1.4265, b - 0.05), (-0.05, 1, 0), w=0.028, h=0.006)
            for z in (1.849, 1.438, 1.030):
                latch(g, (1.287, 1.345, z), (1, 0.12, 0), (0, 1, 0), 1.0)
            rib(g, (1.272, 1.290, 0.98), (1.272, 1.290, 1.90), (1, 0, 0), w=0.036, h=0.008)
            rib(g, (1.272, 1.207, 1.240), (1.272, 1.207, 1.90), (1, 0, 0), w=0.036, h=0.008)
            for y in (1.160, 1.225, 1.290, 1.355):
                rib(g, (0.842, y, 1.00), (0.842, y, 1.90), (-1, 0, 0), w=0.034, h=0.008)
            with g.lvl(2):
                rv_line(g, (1.272, 1.322, 0.95), (1.272, 1.322, 1.92), 10, (1, 0, 0), 0.0062)
                rv_line(g, (1.262, 1.367, a + 0.012), (1.262, 1.367, b - 0.012), 12, ln, 0.0055)


def fender_rack(g):
    """Sağ ön çamurluktaki tepsi (yerel sol; aynalanır): üçer baklalık iki yedek palet parçası, dişleri yukarı; ön ve arka
    duvarında cıvatalar."""
    z0, z1, x0, x1 = 1.262, 1.892, 0.965, 1.302
    y = lambda z: yfen(z) + 0.034
    hf = 0.056
    # tepsiyi taşıyan ayak sacı (çamurluğun üstünden tabana)
    for (x, s) in ((x0, -1), (x1, 1)):
        quad(g, [(x + s * 0.004, yfen(z0) - 0.004, z0), (x + s * 0.004, yfen(z1) - 0.004, z1), (x + s * 0.004, y(z1) + 0.004, z1), (x + s * 0.004, y(z0) + 0.004, z0)], (s, 0, 0))
    for (z, s) in ((z0, -1), (z1, 1)):
        quad(g, [(x0, yfen(z) - 0.004, z + s * 0.004), (x1, yfen(z) - 0.004, z + s * 0.004), (x1, y(z) + 0.004, z + s * 0.004), (x0, y(z) + 0.004, z + s * 0.004)], (0, 0, s))
    sheet(g, [[(x0, y(z0), z0), (x1, y(z0), z0), (x1, y(z1), z1), (x0, y(z1), z1)],
              [(x0, y(z0), z0), (x0, y(z1), z1), (x0, y(z1) + hf, z1), (x0, y(z0) + hf, z0)],
              [(x1, y(z0), z0), (x1, y(z1), z1), (x1, y(z1) + hf, z1), (x1, y(z0) + hf, z0)],
              [(x0, y(z0), z0), (x1, y(z0), z0), (x1, y(z0) + hf, z0), (x0, y(z0) + hf, z0)],
              [(x0, y(z1), z1), (x1, y(z1), z1), (x1, y(z1) + hf, z1), (x0, y(z1) + hf, z1)]],
          [(0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)], t=0.005)
    # sacın dış yüzleri (sheet iç yüzü çizdi): cıvatalı ön ve arka duvar
    for (z, s) in ((z1, 1), (z0, -1)):
        pad(g, ((x0 + x1) / 2, y(z) + hf / 2, z + s * 0.005), (0, 0, s), (0, 1, 0), x1 - x0, hf, 0.004)
        for x in (x0 + 0.040, (x0 + x1) / 2 - 0.055, (x0 + x1) / 2 + 0.055, x1 - 0.040):
            nut(g, (x, y(z) + hf * 0.55, z + s * 0.009), (0, 0, s), 0.021, lvl=2)
    up = Vector((0, 1, 0.1107)).normalized()
    fwd = Vector((0, -0.1107, 1)).normalized()
    for zc in (1.418, 1.732):
        c = Vector((x0 + 0.014, y(zc) + 0.008, zc))
        # yerel x bakla enine (aracın boyuna), y bakla boyunca (aracın enine), z dişler (yukarı)
        M = Matrix.Identity(4)
        for i in range(3):
            M[i][0], M[i][1], M[i][2] = -fwd[i], (1, 0, 0)[i], up[i]
        spare_strip(g, Tr(*c) @ M, 3)


def shovel(g, p, d, up, L=0.72):
    """Bahçıvan küreği: çelik ağız (hafif çukur), siyah boru yuva, ahşap sap, T tutamak. p ağzın ucu, d sapa doğru."""
    with g.at(basis(p, up, d)):
        # yerel y sapa doğru, z yukarı
        rows = [(0.0, 0.055, 0.004), (0.035, 0.082, 0.002), (0.13, 0.090, 0.003), (0.21, 0.092, 0.010), (0.235, 0.070, 0.014)]
        secs = [[(-w, y, z + 0.012), (0.0, y, z), (w, y, z + 0.012), (0.0, y, z + 0.006)] for (y, w, z) in rows]
        skin(g, secs, skip=(0, 1), caps=(False, False), col=0x43474A, cls=STEEL)      # yalnız üst yüzü (altı sandığa yatık, görünmez)
        cylp(g, (0, 0.17, 0.014), (0, 0.30, 0.022), 0.013, BLACK_C, BLACK, n=8, r2=0.019)
        cylp(g, (0, 0.29, 0.022), (0, L - 0.03, 0.022), 0.0155, WOOD_T, WOOD, n=8)
        cylp(g, (0, L - 0.075, 0.022), (0, L - 0.01, 0.022), 0.019, BLACK_C, BLACK, n=8)
        cylp(g, (-0.052, L, 0.022), (0.052, L, 0.022), 0.014, BLACK_C, BLACK, n=8)


def catmull(pts, m=4):
    """Noktalardan geçen yumuşak eğri (Catmull-Rom), aralık başına m parça."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(m):
            t = k / m
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return [tuple(p) for p in out] + [tuple(P[-1])]


def clamp(g, c, nrm, along, w=0.05, h=0.04, lvl=1):
    """Alet kelepçesi: taban ve sapı saran bant."""
    with g.at(basis(c, nrm, along)), g.lvl(lvl):
        raised(g, rect(w * 1.5, 0.024), ID_, 0.004)
        tube(g, [(-w * 0.42, 0, 0.0), (-w * 0.42, 0, h * 0.72), (-w * 0.2, 0, h), (w * 0.2, 0, h), (w * 0.42, 0, h * 0.72), (w * 0.42, 0, 0.0)], 0.0045, D, STEEL,
             n=5, caps=False)


def tools(g, shovels=(1, -1)):
    """Kürekler (sağda orta sandıkta, solda arka sandıkta; ağızları ileri) ve sağdaki çekme halatı (ön kilitten sandıkların üstünden arka
    çeki gözüne, iki sıra, bantlı)."""
    lidn = Vector((0.068, 0.218, 0)).normalized()
    ly = lambda x, dy=0.0: 1.330 + dy + (1.278 - x) * 0.068 / 0.218
    for (s, z0, dy) in ((1, -1.215, 0.0), (-1, 0.72, 0.013)):
        if s not in shovels:
            continue
        with g.at(Sc(s, 1, 1)):
            x = 1.168
            shovel(g, (x, ly(x, dy) + 0.004, z0), (0, 0, -1), lidn, 0.72)
            for z in (z0 - 0.33, z0 - 0.62):
                clamp(g, (x, ly(x, dy) + 0.001, z), lidn, (0, 0, 1))
    pts = [(-0.896, 0.858, 2.262), (-0.897, 0.928, 2.165), (-0.893, 1.020, 1.96), (-0.900, 1.128, 1.76), (-0.922, 1.158, 1.50), (-0.945, 1.205, 1.24),
           (-0.985, 1.335, 0.985), (-1.010, 1.424, 0.80), (-1.030, 1.430, 0.55), (-1.038, 1.428, 0.10), (-1.048, 1.427, -0.33), (-1.056, 1.415, -0.52),
           (-1.066, 1.414, -1.2), (-1.074, 1.414, -1.95), (-1.066, 1.402, -2.10), (-1.035, 1.372, -2.29), (-0.985, 1.318, -2.47), (-0.935, 1.262, -2.62), (-0.897, 1.222, -2.735)]
    spl = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = (Vector(pts[max(0, i - 1)]), Vector(pts[i]), Vector(pts[i + 1]), Vector(pts[min(len(pts) - 1, i + 2)]))
        m = max(1, min(3, round((p2 - p1).length / 0.13))) if (p2 - p1).length < 0.6 else 2
        for k in range(m):
            t = k / m
            spl.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    spl.append(Vector(pts[-1]))
    for off in (-0.0135, 0.0135):
        q = [p + Vector((off * min(1.0, i / 2, (len(spl) - 1 - i) / 2), 0, 0)) for i, p in enumerate(spl)]
        ns = 6                                              # bölük bölük: 4 m'lik tek kıvrık ada dokuya sığmıyordu
        for a in range(ns):
            i0, i1 = a * (len(q) - 1) // ns, (a + 1) * (len(q) - 1) // ns
            tube(g, q[i0:i1 + 1], 0.0122, 0x4A463F, STEEL, n=6, lvl=None, pat=P_THREAD, caps=False)
    with g.lvl(1):
        for i in (3, len(spl) // 3, len(spl) // 2, 2 * len(spl) // 3, len(spl) - 5):
            p, u = spl[i], (spl[i + 1] - spl[i - 1]).normalized()
            with g.at(basis(tuple(p), tuple(u), (0, 1, 0))):
                skin(g, [[(-0.032, -0.012, z), (0.032, -0.012, z), (0.032, 0.012, z), (0.022, 0.017, z), (-0.022, 0.017, z), (-0.032, 0.012, z)] for z in (-0.013, 0.013)],
                     col=D, cls=STEEL)


def scroll(g, x, y, z, f, yfoot):
    """Salyangoz biçimli toz ayırıcı: ekseni x; yuvarlak sırtlı, oluklu gövde, iki yanda bilezikli boru ağzı, alta daralan ayak (toz
    çekmecesine) ve kutuya giren boğaz. f: kutunun yönü (+1 ileri, -1 geri)."""
    w = 0.0335
    rev(g, [(0.0, -w - 0.005), (0.036, -w - 0.005), (0.040, -w), (0.064, -w), (0.079, -0.024), (0.083, -0.0145), (0.0785, -0.005), (0.0785, 0.005),
            (0.083, 0.0145), (0.079, 0.024), (0.064, w), (0.040, w), (0.036, w + 0.005), (0.0, w + 0.005)], 16, c=(x, y, z))
    for s in (-1, 1):
        quad(g, [(x + s * (w + 0.0056), y + 0.025 * math.sin(2 * PI * k / 10), z + 0.025 * math.cos(2 * PI * k / 10)) for k in range(10)], (s, 0, 0), WIN_C, BLACK, lvl=1)
    secs = []
    for (yy, hx, hz) in ((y - 0.050, 0.031, 0.062), (y - 0.088, 0.027, 0.040), (yfoot + 0.014, 0.024, 0.028), (yfoot + 0.012, 0.031, 0.036), (yfoot, 0.031, 0.036)):
        secs.append([(x + hx * a, yy, z + hz * b) for (a, b) in ((-1, -0.55), (-0.5, -1), (0.5, -1), (1, -0.55), (1, 0.55), (0.5, 1), (-0.5, 1), (-1, 0.55))])
    skin(g, secs, caps=(False, False))
    cylp(g, (x, y - 0.034, z + f * 0.03), (x, y - 0.034, z + f * 0.105), 0.026, n=10, caps=False)
    with g.lvl(1):
        cylp(g, (x, y - 0.034, z + f * 0.082), (x, y - 0.034, z + f * 0.094), 0.034, n=10)


def air_cleaner(g):
    """Çamurluk tepsisindeki hava süzgeci (sol; aynalanır): basamaklı kapaklı kutu, arkada üç, önde iki salyangoz toz ayırıcı, altlarında
    tel tutamaklı toz çekmeceleri, motor bölmesinden gelen kıvrık boru."""
    zr, zf = -3.185, -2.735
    body = [(1.300, zr), (1.300, zf), (1.222, -2.672), (1.074, -2.672), (1.000, zf), (1.000, zr)]
    skin(g, [[(x, y, z) for (x, z) in body] for y in (YT, 1.300)], caps=(False, True))
    # kapak: gövdeden biraz dar üst basamak, önde boruya daralır
    lid = [(1.291, zr + 0.012), (1.291, zf), (1.212, -2.655), (1.084, -2.655), (1.009, zf), (1.009, zr + 0.012)]
    top = [(x + (0.006 if x < 1.15 else -0.006), z + (0.006 if z < -3 else -0.006)) for (x, z) in lid]
    skin(g, [[(x, 1.298, z) for (x, z) in lid], [(x, 1.352 + (0.004 if z < -2.7 else -0.004), z) for (x, z) in lid], [(x, 1.366 + (0.0 if z < -2.7 else -0.004), z) for (x, z) in top]],
         caps=(False, True))
    with g.lvl(2):
        for z in (-2.80, -2.96, -3.12):
            for (x, s) in ((1.300, 1), (1.000, -1)):
                nut(g, (x, 1.286, z), (s, 0, 0), 0.016)
        nut(g, (1.150, 1.366, -2.755), (0, 1, 0), 0.020)
        for x in (1.045, 1.150, 1.255):
            nut(g, (x, 1.305, zr), (0, 0, -1), 0.014)
    # toz çekmeceleri ve tel tutamakları
    ytop = 1.166
    for (za, zb) in ((-2.740, -2.598), (-3.326, -3.103)):
        boxr(g, 1.012, 1.3125, YT, ytop, za, zb)
        with g.lvl(1):
            zm = (za + zb) / 2
            tube(g, [(1.311, ytop - 0.010, zm - 0.040), (1.321, ytop - 0.012, zm - 0.040), (1.3255, ytop - 0.030, zm - 0.034), (1.3255, ytop - 0.030, zm + 0.034),
                     (1.321, ytop - 0.012, zm + 0.040), (1.311, ytop - 0.010, zm + 0.040)], 0.0036, D, STEEL, n=6, caps=False)
    for x in (1.045, 1.150, 1.255):
        scroll(g, x, 1.274, -3.272, 1, ytop)
    for x in (1.040, 1.262):
        scroll(g, x, 1.270, -2.660, -1, ytop)
    # boru: motor bölmesindeki flanştan süzgecin boynuna; yarıya kadar kalın manşon
    y0 = ypan(0.597, -2.425)
    tube(g, [(0.590, y0 - 0.020, -2.425), (0.594, y0 + 0.006, -2.425), (0.608, y0 + 0.028, -2.425), (0.634, y0 + 0.042, -2.426), (0.680, y0 + 0.042, -2.427), (0.784, y0 + 0.031, -2.429)],
         0.0465, PIPE_C, PAINT, n=12, caps=False)
    pipe = [(0.770, 1.357, -2.429), (0.880, 1.349, -2.432), (0.985, 1.343, -2.441), (1.050, 1.340, -2.459), (1.100, 1.338, -2.492), (1.134, 1.337, -2.545), (1.148, 1.336, -2.612),
            (1.148, 1.335, -2.668)]
    tube(g, pipe, 0.0395, PIPE_C, PAINT, n=12, caps=False)
    rev(g, [(0.0395, 0.0), (0.0465, 0.0), (0.0465, 0.008)], 12, c=(0.786, 1.356, -2.429), lvl=1)
    raised(g, circle(0, 0, 0.088, 20), basis((0.597, y0, -2.425), npan(0.597, -2.425), (0, 0, 1)), 0.010)
    rev(g, [(0.0395, -2.662), (0.048, -2.660), (0.048, -2.648), (0.043, -2.645), (0.043, -2.637), (0.048, -2.634), (0.048, -2.622), (0.043, -2.619), (0.043, -2.611),
            (0.048, -2.608), (0.048, -2.597), (0.0395, -2.595)], 14, c=(1.148, 1.3375, 0), axis='z', lvl=1)
    with g.lvl(2):
        M = basis((0.597, y0, -2.425), npan(0.597, -2.425), (0, 0, 1))
        for k in range(6):
            a = PI / 6 + k * PI / 3
            nut(g, tuple(M @ Vector((0.070 * math.cos(a), 0.070 * math.sin(a), 0.010))), npan(0.597, -2.425), 0.015)


def tow_eyes(g):
    """Motor bölmesinin iki yanındaki şerit: yaprak biçimli kaldırma halkası, 2×3 cıvatalı çeki gözü ve kancası, enine boru ağzı."""
    y = 1.160
    leaf = []
    for k in range(13):
        t = k / 12 * 2 - 1
        leaf.append((0.897 + 0.029 * math.cos(t * PI / 2) ** 0.8, y + 0.010, -2.545 + 0.052 * t))
    leaf += [(2 * 0.897 - p[0], p[1], p[2]) for p in leaf[-2:0:-1]]
    tube(g, leaf + leaf[:2], 0.0050, D, STEEL, n=6, caps=False, lvl=1)
    raised(g, rect(0.100, 0.350), basis((0.900, y, -2.895), (0, 1, 0), (0, 0, 1)), 0.012)
    with g.lvl(2):
        for z in (-2.745, -2.812, -2.905, -2.975):
            for x in (0.866, 0.934):
                nut(g, (x, y + 0.012, z), (0, 1, 0), 0.023)
    # göz: iki kulak, arasında pim ve kilit
    for x in (0.878, 0.922):
        prism(g, [(-2.735, y + 0.010), (-2.880, y + 0.010), (-2.845, y + 0.050), (-2.800, y + 0.068), (-2.765, y + 0.066), (-2.742, y + 0.048)], x - 0.006, x + 0.006, 'zy')
    cylp(g, (0.862, y + 0.044, -2.775), (0.938, y + 0.044, -2.775), 0.011, D, STEEL, n=8)
    tube(g, [(0.884, y + 0.044, -2.775), (0.886, y + 0.070, -2.758), (0.900, y + 0.080, -2.752), (0.914, y + 0.070, -2.758), (0.916, y + 0.044, -2.775)], 0.0085, D, STEEL, n=6, lvl=1)
    for z in (-2.862, -2.945):
        boxr(g, 0.852, 0.948, y + 0.010, y + 0.022, z - 0.010, z + 0.010, lvl=1)
    # enine boru ağzı
    rev(g, [(0.030, 0.842), (0.037, 0.842), (0.037, 0.858), (0.029, 0.860), (0.029, 0.985)], 12, c=(0, y + 0.038, -3.022))
    nut(g, (0.842, y + 0.038, -3.022), (-1, 0, 0), 0.034, lvl=1)


def engine_deck(g, travel_lock=True):
    """Motor güvertesi: iki yanda perçinli kabarık kapak, ortada boyuna kapılar ve tutamak çubukları, arkada yedi menteşeli üç kapak (yanlar
    dışa eğik); önde (Mk I) katlanmış namlu yolculuk kilidi."""
    def side(g):
        # kabarık yan kapak (kenarları cıvatalı)
        xa, xb, za, zb = 0.416, 0.781, -2.295, -0.860
        yt = 1.412
        lo = [(xa - 0.022, 1.350, za - 0.045), (xb + 0.024, 1.285, za - 0.045), (xb + 0.024, 1.285, zb + 0.030), (xa - 0.022, 1.350, zb + 0.030)]
        hi = [(xa, yt, za), (xb, yt, za), (xb, yt, zb), (xa, yt, zb)]
        skin(g, [lo, hi], caps=(False, True))
        with g.lvl(2):
            for k in range(12):
                z = -2.21 + k * 0.112
                nut(g, (xa - 0.0125, 1.386, z), (-1, 0.34, 0), 0.018)
                nut(g, (xb + 0.0085, 1.368, z), (1, 0.19, 0), 0.018)
            for x in (0.44, 0.555, 0.665, 0.765):
                nut(g, (x, 1.372 - (x - 0.42) * 0.05, za - 0.026 - (x - 0.42) * 0.006), (0, 0.55, -1), 0.018)
            for z in (za + 0.055,):
                rv_line(g, (xa + 0.035, yt, z), (xb - 0.035, yt, z), 7, (0, 1, 0), 0.0065)
            for x in (xa + 0.022, xb - 0.022):
                rv_line(g, (x, yt, za + 0.05), (x, yt, zb - 0.05), 14, (0, 1, 0), 0.0065)
        # tutamak ve iki yay mandalı
        handle(g, (0.565, yt, -1.585), (0.680, yt, -1.585), (0, 1, 0), h=0.050, r=0.0075, n=8)
        for x in (0.535, 0.712):
            lug_hinge(g, (x, yt, -1.500), (0, 1, 0), (0, 0, -1), 0.95)
        # menteşe çizgisi ve arka yan kapak
        raised3(g, [(0.396, ypan(0.396, -2.512), -2.512), (0.800, ypan(0.800, -2.744), -2.744), (0.800, ypan(0.800, -3.316), -3.316), (0.396, ypan(0.396, -3.196), -3.196)],
                npan(0.6, -2.9), 0.007)
        for (x, z) in ((0.497, -2.566), (0.700, -2.684)):
            n = npan(x, z)
            lug_hinge(g, (x, ypan(x, z) + 0.006, z), n, (-0.50, 0, -1), 0.95)
        # arka kenarda bilyalı ince çubuk ve üçgen kulak
        for (x0, z0, x1, z1) in ((0.500, -3.128, 0.640, -3.168),):
            p0, p1 = Vector((x0, ypan(x0, z0) + 0.026, z0)), Vector((x1, ypan(x1, z1) + 0.026, z1))
            with g.lvl(1):
                cylp(g, p0, p1, 0.0048, D, STEEL, n=6)
                for p in (p0, p1):
                    sphere(g, tuple(p), 0.0105, D, STEEL, n=8, m=5)
                    cylp(g, p, p - npan(x0, z0) * 0.022, 0.006, n=6, caps=False)
        for (x, z) in ((0.565, -3.205),):
            with g.at(basis((x, ypan(x, z) + 0.006, z), npan(x, z), (0, 0, 1))):
                raised(g, [(-0.030, -0.020), (0.030, -0.020), (0.008, 0.036), (-0.008, 0.036)], ID_, 0.013, lvl=1)
                nut(g, (0, 0.0, 0.013), (0, 0, 1), 0.016, lvl=2)
        with g.lvl(2):
            for (x, z) in ((0.46, -3.232), (0.76, -3.322)):
                k = (ROOF - eaves(-3.327)) * 0.5
                stud(g, (x, ROOF - 0.030 - (0.045 if x > 0.6 else 0), z - (0.012 if x < 0.6 else 0.0)), (0, 0.74, -0.67), 0.011)
    both(g, side)
    # orta kapılar: iki boyuna panel, arka kapak
    for (za, zb) in ((-1.690, -0.98), (-2.425, -1.705)):
        raised(g, rect(0.768, zb - za - 0.010), basis((0, ROOF, (za + zb) / 2), (0, 1, 0), (0, 0, 1)), 0.007)
    raised(g, [(-0.384, -0.345), (0.384, -0.345), (0.384, 0.345), (-0.384, 0.345)], basis((0, ROOF, -2.852), (0, 1, 0), (0, 0, 1)), 0.007)
    for x in (-0.262, 0.0, 0.262):
        lug_hinge(g, (x, ROOF + 0.006, -2.506), (0, 1, 0), (0, 0, -1), 0.95)
    # enine çubuklar (ayaklı) ve arkadaki iki mandal
    for z in (-1.765, -2.262):
        cylp(g, (-0.300, ROOF + 0.044, z), (0.300, ROOF + 0.044, z), 0.0105, n=8)
        with g.lvl(1):
            for x in (-0.296, 0.296):
                skin(g, [[(x - 0.012, ROOF + 0.005, z - 0.020), (x + 0.012, ROOF + 0.005, z - 0.020), (x + 0.012, ROOF + 0.005, z + 0.020), (x - 0.012, ROOF + 0.005, z + 0.020)],
                         [(x - 0.010, ROOF + 0.056, z - 0.010), (x + 0.010, ROOF + 0.056, z - 0.010), (x + 0.010, ROOF + 0.056, z + 0.010), (x - 0.010, ROOF + 0.056, z + 0.010)]], caps=(False, True))
    for x in (-0.272, 0.272):
        with g.at(basis((x, ROOF + 0.006, -2.345), (0, 1, 0), (0, 0, 1))), g.lvl(1):
            raised(g, [(-0.022, -0.030), (0.022, -0.030), (0.012, 0.040), (-0.012, 0.040)], ID_, 0.009)
            bx(g, (0, -0.024, 0.012), (0.050, 0.016, 0.018), drop=(0, 0, -1))
            nut(g, (0, 0.012, 0.009), (0, 0, 1), 0.016, lvl=2)
    # ortadaki tutamak, iki yanında halka cıvata
    handle(g, (-0.058, ROOF + 0.007, -1.645), (0.058, ROOF + 0.007, -1.645), (0, 1, 0), h=0.045, r=0.0075, n=8)
    with g.lvl(1):
        for (x, z) in ((-0.272, -1.640), (0.272, -1.640)):
            raised(g, [(-0.032, -0.022), (0.032, -0.022), (0.010, 0.030), (-0.010, 0.030)], basis((x, ROOF + 0.007, z), (0, 1, 0), (0, 0, 1)), 0.010)
            eyebolt(g, (x, ROOF + 0.014, z - 0.004), (0, 1, 0), (1, 0, 0), 0.0185, 0.0055)
        for x in (-0.095, 0.095):
            bx(g, (x, ROOF + 0.015, -1.690), (0.044, 0.018, 0.040), drop=(0, -1, 0))
    # orta kapağın arka kenarı: iki üçgen kulak, ortada bilyalı çubuk
    with g.lvl(1):
        for x in (-0.300, 0.300):
            with g.at(basis((x, ROOF + 0.007, -3.140), (0, 1, 0), (0, 0, 1))):
                raised(g, [(-0.032, -0.022), (0.032, -0.022), (0.008, 0.036), (-0.008, 0.036)], ID_, 0.013)
                nut(g, (0, 0.0, 0.013), (0, 0, 1), 0.016, lvl=2)
        cylp(g, (-0.065, ROOF + 0.030, -3.118), (0.065, ROOF + 0.030, -3.118), 0.0048, D, STEEL, n=6)
        for x in (-0.065, 0.065):
            sphere(g, (x, ROOF + 0.030, -3.118), 0.0105, D, STEEL, n=8, m=5)
            cylp(g, (x, ROOF + 0.030, -3.118), (x, ROOF + 0.004, -3.118), 0.006, n=6, caps=False)
    with g.lvl(2):
        for s in (1, -1):
            nut_line(g, (s * 0.366, ROOF + 0.007, -1.02), (s * 0.366, ROOF + 0.007, -1.66), 7, (0, 1, 0), 0.015)
            nut_line(g, (s * 0.366, ROOF + 0.007, -1.76), (s * 0.366, ROOF + 0.007, -2.40), 7, (0, 1, 0), 0.015)
            nut_line(g, (s * 0.366, ROOF + 0.007, -2.54), (s * 0.366, ROOF + 0.007, -3.16), 5, (0, 1, 0), 0.015)
            for z in (-2.385, -2.62):
                stud(g, (s * 0.755, ypan(0.755, z), z), npan(s * 0.755, z), 0.0095)
    if travel_lock:
        # arkaya katlanmış namlu dayanağı: iki ayak menteşesi, çatı kollar, çapraz çubuk, yarım halka yatak ve kelepçesi
        y0 = ROOF + 0.007
        zh, yh = -1.005, y0 + 0.030
        apex = Vector((0.0, y0 + 0.036, -1.400))
        for s in (1, -1):
            f = Vector((s * 0.315, yh, zh))
            bx(g, (s * 0.315, y0 + 0.024, zh), (0.070, 0.048, 0.052), drop=(0, -1, 0))
            cylp(g, (s * 0.315 - 0.048, yh, zh), (s * 0.315 + 0.048, yh, zh), 0.0115, D, STEEL, n=8)
            cylp(g, f, apex + Vector((s * 0.062, 0, 0.012)), 0.0145, n=9)
        cylp(g, (-0.290, yh + 0.006, zh - 0.055), (0.290, yh + 0.006, zh - 0.055), 0.0115, n=8)
        # yatak: düz yatan yarım halka (arkaya açık) ve yanına açılmış kelepçe
        def half(cx, cz, a0, a1, R=0.066, w=0.020):
            secs = []
            for k in range(13):
                a = math.radians(a0 + (a1 - a0) * k / 12)
                ca, sa = math.cos(a), math.sin(a)
                secs.append([(cx + (R - 0.008) * ca, apex.y - w, cz + (R - 0.008) * sa), (cx + (R + 0.008) * ca, apex.y - w, cz + (R + 0.008) * sa),
                             (cx + (R + 0.008) * ca, apex.y + w, cz + (R + 0.008) * sa), (cx + (R - 0.008) * ca, apex.y + w, cz + (R - 0.008) * sa)])
            skin(g, secs)
        half(0.0, -1.478, 0, 180)
        half(-0.150, -1.478, 0, -180)
        for x in (-0.228, -0.075, 0.075):
            cylp(g, (x, apex.y - 0.022, -1.480), (x, apex.y + 0.026, -1.480), 0.011, D, STEEL, n=8, lvl=1)
        tube(g, [(0.075, apex.y, -1.48), (0.110, apex.y, -1.495), (0.128, apex.y, -1.530)], 0.008, D, STEEL, n=6, lvl=1)


def rear(g, tank=True):
    """Arka: cıvatalı çerçeveli panjur, cıvatalı arka levha, çeki çenesi, son dişli kutuları, paletin iç yanındaki kırık muhafaza kanalları,
    alet kutusu ve yedek yakıt varili."""
    z0 = -3.22
    zl = -3.338               # panjurun arka yüzü
    e = eaves(-3.327)

    def side(g):
        # panjurun yanağı ve kanat uçlarındaki kelepçeler
        prof = [(-3.14, e + 0.012), (-3.325, e), (zl - 0.012, e - 0.014), (zl - 0.012, 0.872), (-3.215, 0.872), (-3.14, 1.0)]
        prism(g, prof, 0.794, 0.822, 'zy', bev=0.004)
        with g.lvl(2):
            for (z, y) in ((-3.32, 1.19), (-3.32, 1.09), (-3.32, 0.99), (-3.32, 0.90), (-3.235, 0.90)):
                nut(g, (0.822, y, z), (1, 0, 0), 0.020)
            nut(g, (0.808, e - 0.022, zl - 0.012), (0, 0, -1), 0.016)
        with g.lvl(1):
            for k in range(3):
                y = 1.170 - k * 0.112
                boxr(g, 0.752, 0.794, y - 0.018, y + 0.012, zl - 0.004, zl + 0.030)
        # panjur kutusunun yanında, arka levhanın üstünde kalan köşe (açık kalırsa gövdenin içinden öne dek görünüyor)
        quad(g, [(0.796, 0.925, z0), (XH, 0.925, z0), (XH, 1.1598, z0), (0.796, 1.1598, z0)], (0, 0, -1))
        # son dişli kutusu: gövdenin yanından çıkan yuvarlak kutu, arkasında cıvatalı köşe levhası
        rev(g, [(0.12, 0.74), (0.255, 0.745), (0.272, 0.765), (0.272, 0.925), (0.24, 0.945), (0.19, 0.945)], 28, c=(0, SPR[1], SPR[0]))
        with g.lvl(2):
            for k in range(9):
                a = PI * 0.62 + k * PI * 0.105
                nut(g, (0.7455, SPR[1] + 0.238 * math.sin(a), SPR[0] + 0.238 * math.cos(a)), (-1, 0, 0), 0.020)
        prism(g, [(-3.20, 0.77), (-3.292, 0.74), (-3.345, 0.64), (-3.345, 0.47), (-3.27, 0.36), (-3.20, 0.33)], 0.728, 0.925, 'zy', bev=0.008)
        with g.lvl(2):
            for (x, y) in ((0.765, 0.60), (0.885, 0.60), (0.765, 0.50), (0.885, 0.50)):
                nut(g, (x, y, -3.345), (0, 0, -1), 0.020)
        # kırık muhafaza kanalı: öndeki gövde (web), üst ve alt kenar, dış uçta kapak; iç ucu cıvatalı ayağa bağlı
        yt, yb = 0.812, 0.640
        fi, fo, ro, ri = (0.750, -3.352), (0.992, -3.500), (0.895, -3.628), (0.665, -3.462)
        q = lambda p, y: (p[0], y, p[1])
        sheet(g, [[q(fi, yt), q(fo, yt - 0.018), q(ro, yt - 0.030), q(ri, yt - 0.012)],
                  [q(fi, yt), q(fo, yt - 0.018), q(fo, yb - 0.020), q(fi, yb)],
                  [q(fi, yb), q(fo, yb - 0.020), q((0.940, -3.568), yb - 0.036), q((0.704, -3.410), yb - 0.016)],
                  [q(fo, yt - 0.018), q(ro, yt - 0.030), q((0.940, -3.568), yb - 0.036), q(fo, yb - 0.020)]],
              [(0, 1, 0), (0.55, 0, 0.83), (0, -1, 0), (0.8, 0, -0.6)], t=0.006)
        raised(g, rect(0.085, 0.185), basis((0.645, 0.725, z0), (0, 0, -1), (0, 1, 0)), 0.012)
        skin(g, [[(x, 0.80, z0 - 0.010), (x, 0.66, z0 - 0.010), (x + 0.048, 0.665, -3.392), (x + 0.048, 0.795, -3.392)] for x in (0.655, 0.667)])
        cylp(g, (0.688, 0.640, -3.345), (0.688, 0.708, -3.345), 0.017, D, STEEL, n=10, lvl=1)
        with g.lvl(2):
            for y in (0.795, 0.727, 0.660):
                nut(g, (0.625, y, z0 - 0.012), (0, 0, -1), 0.024)
        # alt köşede yuvarlak tapa
        with g.at(basis((0.672, 0.548, -3.205), (0, -0.543, -0.84), (0, 1, 0))):
            raised(g, circle(0, 0, 0.040, 14), ID_, 0.012)
            nut(g, (0, 0, 0.012), (0, 0, 1), 0.036, h=0.016, lvl=1)
    both(g, side)
    # panjur kanatları: üç eğik levha, aralarında karanlık; arkasında koyu yüz
    for k in range(3):
        yt = 1.222 - k * 0.112
        sheet(g, [[(-0.794, yt, -3.262), (0.794, yt, -3.262), (0.794, yt - 0.062, zl), (-0.794, yt - 0.062, zl)],
                  [(-0.794, yt - 0.062, zl), (0.794, yt - 0.062, zl), (0.794, yt - 0.074, zl), (-0.794, yt - 0.074, zl)]], [(0, 0.86, -0.70), (0, 0, -1)], t=0.007)
    quad(g, [(-0.794, e, -3.255), (0.794, e, -3.255), (0.794, 0.872, -3.255), (-0.794, 0.872, -3.255)], (0, 0, -1), WIN_C, BLACK)
    boxr(g, -0.794, 0.794, 0.872, 0.892, -3.345, z0, bev=0.0)
    boxr(g, -0.794, 0.794, e - 0.020, e - 0.001, zl - 0.004, -3.30, bev=0.0)
    with g.lvl(2):
        for x in (-0.60, -0.20, 0.20, 0.60):
            nut(g, (x, e - 0.0105, zl - 0.004), (0, 0, -1), 0.013)
        # arka levhanın cıvataları
        for s in (1, -1):
            for (x, y) in ((0.343, 0.833), (0.426, 0.833), (0.55, 0.833), (0.340, 0.767), (0.426, 0.767), (0.336, 0.703), (0.423, 0.703),
                           (0.219, 0.612), (0.336, 0.612), (0.447, 0.612), (0.557, 0.612)):
                nut(g, (s * x, y, z0), (0, 0, -1), 0.024)
    # çeki çenesi: cıvatalı taban, yukarıdan daralan iki payanda, çene, pim ve kanca halkası
    M = basis((0, 0.70, z0), (0, 0, -1), (0, 1, 0))
    raised(g, [(-0.125, 0.165), (0.125, 0.165), (0.125, 0.09), (0.085, -0.03), (0.085, -0.125), (-0.085, -0.125), (-0.085, -0.03), (-0.125, 0.09)], M, 0.014)
    for s in (1, -1):
        skin(g, [[(s * (0.100 - 0.052 * t) - 0.008, 0.862 - 0.165 * t, z0 - 0.012), (s * (0.100 - 0.052 * t) + 0.008, 0.862 - 0.165 * t, z0 - 0.012),
                  (s * (0.092 - 0.048 * t) + 0.008, 0.850 - 0.160 * t, z0 - 0.030 - 0.085 * t), (s * (0.092 - 0.048 * t) - 0.008, 0.850 - 0.160 * t, z0 - 0.030 - 0.085 * t)]
                 for t in (0.0, 0.5, 1.0)])
        prism(g, [(z0 - 0.012, 0.735), (z0 - 0.012, 0.585), (z0 - 0.060, 0.570), (z0 - 0.155, 0.635), (z0 - 0.155, 0.705), (z0 - 0.110, 0.735)],
              *sorted((s * 0.042, s * 0.060)), 'zy', bev=0.003)
    boxr(g, -0.045, 0.045, 0.700, 0.720, z0 - 0.150, z0 - 0.012)
    boxr(g, -0.045, 0.045, 0.612, 0.630, z0 - 0.130, z0 - 0.012)
    cylp(g, (0, 0.590, z0 - 0.112), (0, 0.765, z0 - 0.112), 0.0165, D, STEEL, n=10)
    torus(g, (0, 0.790, z0 - 0.112), 'z', 0.024, 0.006, D, STEEL, n=12, m=6, lvl=1)
    tube(g, [(-0.030, 0.655, z0 - 0.125), (-0.032, 0.610, z0 - 0.150), (-0.026, 0.560, z0 - 0.165), (0.0, 0.540, z0 - 0.168), (0.026, 0.560, z0 - 0.165), (0.032, 0.610, z0 - 0.150),
             (0.030, 0.655, z0 - 0.125)], 0.011, D, STEEL, n=7)
    with g.lvl(2):
        for (a, b) in ((-0.108, 0.130), (0.108, 0.130), (-0.066, -0.100), (0.066, -0.100)):
            nut(g, (a, 0.70 + b, z0 - 0.014), (0, 0, -1), 0.024)
    # sol arkada alet kutusu: eğik kapaklı, arka yüzde mandal
    xb = (0.836, 0.985)
    skin(g, [[(x, y, z) for (z, y) in ((-3.20, 0.905), (-3.425, 0.905), (-3.425, 1.130), (-3.20, 1.196))] for x in xb], skip=(3,))
    skin(g, [[(x, y, z) for (z, y) in ((-3.195, 1.176), (-3.436, 1.106), (-3.436, 1.134), (-3.195, 1.204))] for x in (xb[0] - 0.008, xb[1] + 0.008)])
    with g.lvl(1):
        latch(g, (0.905, 1.092, -3.425), (0, 0, -1), (0, 1, 0), 1.25)
        boxr(g, 0.822, 0.840, 1.0, 1.12, -3.34, -3.23)
        handle(g, (0.875, 0.985, -3.425), (0.945, 0.985, -3.425), (0, 0, -1), h=0.028, r=0.005)
    # sağ arkada kablo kutusu ve arka lamba
    with g.lvl(1):
        boxr(g, -0.905, -0.838, 1.040, 1.105, -3.330, -3.235, bev=0.004)
        rev(g, [(0.0, 0.0), (0.028, 0.0), (0.032, 0.026), (0.032, 0.046), (0.0, 0.048)][::-1], 14, c=(-0.872, 1.072, -3.378), axis='z')
    if tank:
        aux_tank(g)


TANK_C = (1.353, -3.601)
TANK_R = 0.213


def aux_tank(g):
    """Atılabilir yedek yakıt varili: oluklu iki çelik kuşak, güverteye kancalanan gergiler, altta taşıyıcı kollar; uçlarında kenarlı düz kapak,
    sekizgen kabartma, çubuk ve cıvatalar; üstte iki kapaklı gömme levha ve hortum."""
    y, z = TANK_C
    R, L = TANK_R, 0.587
    rev(g, [(0.0, -L + 0.013), (0.186, -L + 0.013), (0.188, -L), (R - 0.003, -L), (R, -L + 0.004), (R, -L + 0.024), (R, L - 0.024), (R, L - 0.004), (R - 0.003, L),
            (0.188, L), (0.186, L - 0.013), (0.0, L - 0.013)], 36, c=(0, y, z), sectors=1)
    for s in (1, -1):
        # uç kapağı: sekizgen kabartma, çubuk, cıvatalar
        e = L - 0.013
        with g.at(basis((s * e, y, z), (s, 0, 0), (0, 1, 0))):
            oc = [(-0.166, -0.062), (-0.100, -0.134), (0.100, -0.134), (0.166, -0.062), (0.166, 0.062), (0.100, 0.134), (-0.100, 0.134), (-0.166, 0.062)]
            raised(g, oc, ID_, 0.007)
            bx(g, (0, 0.022, 0.014), (0.240, 0.013, 0.014), drop=(0, 0, -1), lvl=1)
            with g.lvl(2):
                for (a, b) in ((0.0, 0.092), (-0.042, 0.062), (0.0, 0.062), (0.042, 0.062), (-0.10, -0.022), (-0.06, -0.022), (-0.02, -0.022), (0.02, -0.022), (0.06, -0.022),
                               (0.10, -0.022), (-0.042, -0.070), (0.0, -0.070), (0.042, -0.070)):
                    nut(g, (a, b, 0.007), (0, 0, 1), 0.020)
        # kuşak: ortası oluklu bant
        xk = s * 0.398
        rev(g, [(R, xk - 0.024), (R + 0.0055, xk - 0.022), (R + 0.0055, xk - 0.007), (R + 0.002, xk - 0.004), (R + 0.002, xk + 0.004), (R + 0.0055, xk + 0.007), (R + 0.0055, xk + 0.022),
                (R, xk + 0.024)], 36, c=(0, y, z))
        # gergi: bandın üst ön tarafından güvertenin arka kenarındaki kancaya inen vida ve kelepçe
        a = math.radians(52)
        ta = Vector((xk, y + (R + 0.012) * math.sin(a), z + (R + 0.012) * math.cos(a)))
        hk = Vector((xk, 1.352, -3.238))
        u = (hk - ta).normalized()
        cylp(g, ta - u * 0.02, hk, 0.0075, D, STEEL, n=7)
        with g.at(basis(tuple(ta), (0, math.sin(a), math.cos(a)), tuple(-u))), g.lvl(1):
            bx(g, (0, 0.0, 0.004), (0.040, 0.050, 0.022), drop=None)
            cylp(g, (-0.030, -0.030, 0.008), (0.030, -0.030, 0.008), 0.009, D, STEEL, n=8)
        with g.lvl(1):
            bx(g, tuple(hk + Vector((0, -0.006, -0.002))), (0.052, 0.036, 0.030), drop=None)
            nut(g, tuple(ta + u * 0.055), tuple(u), 0.022, h=0.014, lvl=2)
            tube(g, [hk + Vector((-0.030, 0.0, 0.0)), hk + Vector((-0.030, 0.026, 0.004)), hk + Vector((0.030, 0.026, 0.004)), hk + Vector((0.030, 0.0, 0.0))], 0.0055, D, STEEL, n=6,
                 caps=False)
        # taşıyıcı: panjur çerçevesinden varilin altını saran kol
        arc = [math.radians(d) for d in (8, -14, -36, -58, -80, -102, -124)]
        secs = []
        for a in arc:
            ca, sa = math.cos(a), math.sin(a)
            r0, r1 = R + 0.007, R + 0.019
            secs.append([(xk - 0.020, y + r0 * sa, z + r0 * ca), (xk + 0.020, y + r0 * sa, z + r0 * ca), (xk + 0.020, y + r1 * sa, z + r1 * ca), (xk - 0.020, y + r1 * sa, z + r1 * ca)])
        skin(g, secs)
        prism(g, [(-3.340, 1.205), (-3.340, 1.020), (-3.365, 1.020), (z - 0.055, y - R - 0.010), (z + 0.120, y - 0.176), (-3.392, y - 0.06), (-3.372, y - 0.055)], xk - 0.007, xk + 0.007, 'zy')
        with g.lvl(1):
            boxr(g, xk - 0.030, xk + 0.030, 1.030, 1.200, -3.352, -3.336)
            bx(g, (xk, y - R - 0.022, z - 0.060), (0.046, 0.026, 0.046), drop=None)
            nut(g, (xk, y - R - 0.022, z - 0.083), (0, 0, -1), 0.024, lvl=2)
        with g.lvl(2):
            for yy in (1.055, 1.175):
                nut(g, (xk + s * 0.018, yy, -3.352), (0, 0, -1), 0.016)
    # üstte gömme levha: önden arkaya hortum ağzı ve iki kapak
    rows = [[(x, y + (R + 0.0035) * math.sin(a), z + (R + 0.0035) * math.cos(a)) for x in (-0.047, 0.047)] for a in [math.radians(d) for d in (62, 75, 88, 101, 114, 122)]]
    SV.surf(g, rows, out=(None, (0, 1, 0)))
    with g.lvl(1):
        for (d, r) in ((92, 0.030), (111, 0.027)):
            a = math.radians(d)
            n = Vector((0, math.sin(a), math.cos(a)))
            p = Vector((0, y, z)) + n * (R + 0.003)
            lathe(g, (0, 0, 0), 'z', [(r + 0.006, 0.0), (r + 0.006, 0.006), (r, 0.008), (r, 0.018), (r * 0.75, 0.023), (r * 0.45, 0.023), (r * 0.40, 0.030), (0.0, 0.031)], None, PAINT, n=14,
                  M=Tr(*p) @ frame(tuple(n)))
    a = math.radians(70)
    n = Vector((0, math.sin(a), math.cos(a)))
    p = Vector((0, y, z)) + n * R
    lathe(g, (0, 0, 0), 'z', [(0.022, 0.0), (0.022, 0.012), (0.017, 0.020), (0.013, 0.021)], None, PAINT, n=12, M=Tr(*p) @ frame(tuple(n)), lvl=1)
    # hortum ve eğik levhadaki konik ağız
    b = Vector((0, 1.316, -3.243))
    bn = Vector((0, 0.42, -0.91)).normalized()
    lathe(g, (0, 0, 0), 'z', [(0.049, -0.012), (0.049, 0.004), (0.043, 0.010), (0.024, 0.088), (0.017, 0.096), (0.012, 0.097)], None, PAINT, n=14, M=Tr(*b) @ frame(tuple(bn)))
    t0 = b + bn * 0.092
    tube(g, [tuple(t0 - bn * 0.01), tuple(t0 + bn * 0.018 + Vector((0, 0.012, 0))), (0, 1.425, -3.372), (0, 1.500, -3.398), (0, 1.565, -3.428), (0, 1.606, -3.462), (0, 1.622, -3.498),
             (0, 1.612, -3.522), tuple(p + n * 0.026), tuple(p + n * 0.008)], 0.0125, BLACK_C, RUBBER, n=8)


def hull(g, front_bin=True, rack=True, travel_lock=True, tank=True, shovels=(1, -1)):
    """Bütün gövde (base)."""
    SPOTS.clear()
    running_gear(g)
    tub(g)
    front_deck(g)
    roof(g)
    nose(g)
    driver_hood(g)
    left_plate(g)
    both(g, fender)
    bins(g, 1, front=front_bin)
    bins(g, -1, front=False)
    if rack:
        with g.at(Sc(-1, 1, 1)):
            fender_rack(g)
    tools(g, shovels)
    both(g, air_cleaner)
    both(g, tow_eyes)
    engine_deck(g, travel_lock)
    rear(g, tank)



SPOTS = []                # cıvata, menteşe, mandal, tutamak yerleri (boyadaki akıntılar): (merkez, normal, yarıçap, parça)


def _spot(g, c, nrm, r):
    SPOTS.append((tuple(g.world(c)), tuple(g.wdir(nrm)), r, g.parts[g._part]))


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altıgen somun ya da cıvata başı; yeri akıntı listesine de yazılır. 18 mm'den küçükler alçak ve 30° pahlı: bütünü tek UV adası
    (her ada kenar payı yer; yüzlerce küçük somunun altı yan yüzü dokunun ~%10'unu boşa harcıyordu)."""
    _spot(g, c, normal, s * 0.5)
    if s < 0.0186 and h is None:
        r = s / math.sqrt(3)
        cyl(g, (0, 0, 0.145 * s), r, 0.29 * r * 0.98, 'z', col, cls, n=6, r2=0.50 * r, M=Tr(*c) @ frame(normal) @ Tr(0, 0, 0.142 * r - 0.145 * s), lvl=lvl)
    else:
        SV.nut(g, c, normal, s, h, col, cls, washer, lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * PI * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, lvl=lvl)


def nut_line(g, p0, p1, n, normal, s, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        nut(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Mercimek başlı perçin: yüzleri eksenden en çok 30° sapar, bütünü tek ada."""
    lathe(g, (0, 0, 0), 'z', [(r * 1.06, 0.0), (r * 0.52, r * 0.30), (0.0, r * 0.42)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


# ================================================================ boya: iki sürümün ortak katmanları
# Renk S.C.C. No. 15 Olive Drab (güneşte solmuş); üstünde yumuşak ton oynaması, levhada tam aşağı inen ince yağmur izleri, cıvata altı kısa
# akıntılar. Toz ve çamur yalnız çamurlukta, alt gövdede ve yürüyüş takımında; aşınma yalnız kenarda, kapakta, menteşede.
WARM, OLIV = 0x796A49, 0x4F4B35          # sıcak ve koyu zeytin ton oynaması
MUD_D, MUD_W = 0x5C4D39, 0x382E24        # yarı kuru ve yaş çamur
DIRT = 0x2E271D          # yağlı kir
LIGHT_S, DARK_S, RUST_S = (0x8E8367, 0.17), (0x302A1E, 0.22), (0x5A3822, 0.22)     # akıntı rengi ve en çok karışımı (parlaklıkta en çok ~%8)
PIPE_C = 0x575139         # hava borusu: donuk koyu zeytin


def chips(Q, ii, n, seed=0, k=1.0, spread=0.075):
    """Levhada birkaç küme boya atığı: gürültüyle kesilmiş, düzensiz 1–4 cm'lik koyu lekeler; büyüklerinin ortasında kir tutmuş sac."""
    if not len(ii):
        return
    R_ = random.Random(5000 + int(seed * 10))
    p = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1)
    for q in range(n):
        c = p[R_.randrange(len(ii))]
        rx = R_.uniform(0.35, 1.0) * spread
        near = np.flatnonzero(np.abs(p - c).max(-1) < rx * 2.0)
        if not len(near):
            continue
        ax = np.array([R_.uniform(-1, 1), R_.uniform(-0.5, 0.5), R_.uniform(-1, 1)], np.float32)
        ax /= max(1e-6, float(np.linalg.norm(ax)))
        dv = p[near] - c
        d = np.sqrt((dv ** 2).sum(-1) - 0.65 * (dv @ ax) ** 2) / rx
        jj = ii[near]
        nn = 0.6 * Q.nz_(jj, 26.0, (seed + 3.1 * q, 2.0, 1.0), 2) + 0.4 * Q.nz_(jj, 60.0, (1.0, seed + q, 4.0), 2)
        thr = 0.47 + 0.24 * np.clip(d, 0, 1.6)
        a = _ss(thr, thr + 0.07, nn)
        Q.mixc(jj, Q.lin(0x3A3023)[None], 0.58 * k * a)
        s_ = _ss(thr + 0.13, thr + 0.18, nn)
        Q.mixc(jj, Q.lin(0x6B6558)[None], 0.55 * k * s_)
        Q.GL[jj] += (0.10 * s_).astype(np.float32)


def bare(Q, ii, thr=0.63, seed=0.0, f=13.0, k=1.0):
    """Çamurlukta boyası tümüyle gitmiş, kir tutmuş çıplak sac yamaları (küçük, sıcak gri; kenarında astar)."""
    if not len(ii):
        return
    b_ = 0.7 * Q.nz_(ii, f, (seed + 7.0, 1.0, 3.0), 3) + 0.3 * Q.nz_(ii, 3.3 * f, (2.0, seed, 5.0), 2)
    Q.mixc(ii, Q.lin(0x40342A)[None], 0.42 * k * _ss(thr - 0.045, thr - 0.015, b_))
    a = _ss(thr, thr + 0.025, b_)
    Q.mixc(ii, Q.lin(0x6E685B)[None] * (0.80 + 0.4 * Q.hi[ii])[:, None], 0.72 * k * a)
    Q.GL[ii] += (0.14 * a).astype(np.float32)


def splats(Q, ii, dens, seed=0.0, k=1.0, col=(0x40342A, 0x5B4B37)):
    """Sıçramış ve kurumuş çamur: irili ufaklı, kenarı belli lekeler; sıklaştığı yerde birleşip kabuk olur. dens (0–1) sıklık."""
    if not len(ii):
        return
    dens = np.clip(np.broadcast_to(np.asarray(dens, np.float32), ii.shape), 0, 1)
    n = 0.55 * Q.nz_(ii, 9.0, (seed + 2.0, 9.0, 4.0), 3) + 0.45 * Q.nz_(ii, 26.0, (7.0, seed + 2.0, 5.0), 2)
    a = np.maximum(blobs(Q, ii, 0.095, 0.62 * dens, (0.012, 0.040), seed + 1), 0.9 * blobs(Q, ii, 0.042, 0.55 * dens ** 1.3, (0.005, 0.014), seed + 2))
    thr = 0.80 - 0.36 * dens
    a = np.maximum(a, _ss(thr, thr + 0.05, n) * _ss(0.35, 0.7, dens))
    t = Q.nz_(ii, 13.0, (seed, 3.0, 8.0), 2)
    c = Q.lin(col[0])[None] * (1 - t)[:, None] + Q.lin(col[1])[None] * t[:, None]
    Q.mixc(ii, c * (0.90 + 0.2 * Q.hi[ii])[:, None], np.clip(0.78 * k * a, 0, 0.88))
    Q.H[ii] += (0.0012 * a * (0.6 + 0.8 * t)).astype(np.float32)
    Q.GL[ii] *= (1 - 0.45 * a).astype(np.float32)


def runner(name):
    """Koşucunun (toplar.py) kendi dizisi: 'edge' (yuvarlatma pişirmesinin kenar haritası) gibi P'de verilmeyenler."""
    f = sys._getframe(1)
    while f is not None:
        if 'edge' in f.f_globals and 'NT' in f.f_globals:
            return f.f_globals.get(name)
        f = f.f_back
    return None


def edges(Q, ii, k=1.0, seed=0.0):
    """Dış bükey kenarda incelmiş, açılmış boya: kesik kesik ince çizgi, seyrek küçük atık. Kenarın yeri koşucunun kenar haritasından."""
    E = runner('edge')
    if E is None or not len(ii):
        return
    if not hasattr(Q, 'E2'):
        cov = Q.cover.reshape(Q.T)
        e = np.asarray(E, np.float32) * cov
        g_ = e.copy()
        for s_ in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            g_ = np.maximum(g_, 0.55 * np.roll(e, s_, (0, 1)))
        Q.E2 = (g_ * cov).reshape(-1)
    a = np.clip(Q.E2[ii] * 1.25, 0, 1) * np.clip((Q.AOS[ii] - 0.78) / 0.12, 0, 1)
    m = a > 0.05
    ii, a = ii[m], a[m]
    if not len(ii):
        return
    n1, n2 = Q.nz_(ii, 6.0, (seed, 2.0, 5.0), 3), Q.nz_(ii, 40.0, (3.0, seed, 1.0), 2)
    w = a * k * np.clip(0.18 + 1.7 * (n1 - 0.28), 0, 1) * (0.45 + 1.0 * n2)
    Q.mixc(ii, Q.lin(0x9A9075)[None] * (0.9 + 0.2 * Q.hi[ii])[:, None], np.clip(0.62 * w, 0, 0.62))
    c = (a > 0.45) & (n2 > 0.60) & (n1 > 0.52)
    jj = ii[c]
    Q.mixc(jj, Q.lin(0x57524A)[None] * (0.8 + 0.4 * Q.hi[jj])[:, None], 0.70 * k)
    Q.GL[jj] += 0.10


def scratches(Q, ii, n, seed=0, L=(0.03, 0.20), k=1.0, up=(0, 1, 0)):
    """Levhada seyrek, kıl gibi çizik: 3–20 cm boyunda, hafif açık (dörtte biri astar kahvesi). Çizgi doku noktasından ince olduğu
    için iki komşu noktaya paylaştırılır: kesik kesik görünmez."""
    if not len(ii):
        return
    N = np.array([Q.nx[ii].mean(), Q.ny[ii].mean(), Q.nz[ii].mean()])
    N /= max(1e-6, np.linalg.norm(N))
    e1 = np.cross(np.array(up, float) if abs(np.dot(N, up)) < 0.95 else np.array([0, 0, 1.0]), N)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(N, e1)
    p = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1)
    a, b = p @ e1.astype(np.float32), p @ e2.astype(np.float32)
    R_ = random.Random(1000 + int(seed * 10))
    hw = 0.0115
    for q in range(n):
        j = R_.randrange(len(ii))
        th = R_.uniform(-0.9, 0.9)
        ln = L[0] + (L[1] - L[0]) * R_.random() ** 2.2
        c_, s_ = math.cos(th), math.sin(th)
        da, db = a - a[j], b - b[j]
        t = da * c_ + db * s_
        d = np.abs(-da * s_ + db * c_ + 0.03 * R_.uniform(-1, 1) * (t / ln) ** 2)
        m = (np.abs(t) < ln / 2) & (d < hw)
        jj = ii[m]
        if not len(jj):
            continue
        w = np.clip(1 - d[m] / hw, 0, 1) * np.clip((0.5 - np.abs(t[m]) / ln) * 5, 0, 1) * np.clip((Q.nz_(jj, 9.0, (seed + q, 1.0, 2.0), 2) - 0.30) / 0.30, 0.15, 1)
        dark = R_.random() < 0.25
        Q.mixc(jj, Q.lin(0x584534 if dark else 0x99907A)[None], (0.34 if dark else R_.uniform(0.17, 0.34)) * k * w)
        Q.GL[jj] += (0.04 * w).astype(np.float32)


def _ss(a, b, t):
    t = np.clip((np.asarray(t, np.float32) - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


class Paint(Z1.Paint):
    """_pz1'in boya yardımcıları, bu aracın toprak renkleriyle."""

    def dust(self, ii, k=0.35, top=1.5, col=0x80755B):
        if not len(ii):
            return
        y, ny = self.y[ii], self.ny[ii]
        side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
        dn = self.nz_(ii, 2.6, (3.3, 0.0, 9.1), 3)
        a = k * (side * _ss(top, 0.35, y) * (0.45 + 0.55 * dn) + 0.45 * np.clip((ny - 0.6) / 0.4, 0, 1) * (0.25 + 0.75 * dn))
        self.mixc(ii, self.lin(col)[None] * (0.88 + 0.24 * self.hi[ii])[:, None], a)
        self.GL[ii] -= (0.4 * a).astype(np.float32)

    def mud(self, ii, amt, wet=None, cake=0.62, film=0.16, bump=0.0022):
        self.apply_mud(ii, amt, wet=wet, cake=cake, film=film, bump=bump, dry=MUD_D, wetc=MUD_W)

    def dirt(self, ii, a, col=None):
        if len(ii):
            self.mixc(ii, self.lin(DIRT if col is None else col)[None] * (0.85 + 0.3 * self.hi[ii])[:, None], a)

    def specks(self, ii, k=1.0, top=1.0, f=36.0, seed=0.0):
        """Paletin attığı koyu çamur benekleri: aşağı doğru sıklaşan küçük lekeler."""
        if not len(ii):
            return
        y = self.y[ii]
        sp = self.nz_(ii, f, (seed + 5.0, 3.0, 9.0), 2)
        cl = self.nz_(ii, 4.0, (seed + 2.0, 8.0, 1.0), 2)
        thr = 0.81 - 0.22 * _ss(top, 0.25, y) * (0.5 + 0.8 * cl) * k
        m = sp > thr
        jj = ii[m]
        if not len(jj):
            return
        w = np.clip((sp[m] - thr[m]) / 0.06, 0, 1)
        self.mixc(jj, self.lin(0x4E4131)[None] * (0.85 + 0.3 * self.hi[jj])[:, None], 0.80 * w)
        self.H[jj] += (0.0008 * w).astype(np.float32)


def mottle(Q, ii, k=1.0):
    """Güneşte solmuş boya: iri, yumuşak kenarlı sıcak haki ve koyu zeytin alanlar."""
    if not len(ii):
        return
    a, b = Q.nz_(ii, 1.3, (3.0, 1.0, 7.0), 3), Q.nz_(ii, 3.8, (1.0, 6.0, 2.0), 3)
    w = _ss(0.42, 0.70, 0.6 * a + 0.4 * b)
    Q.mixc(ii, Q.lin(WARM)[None] * (0.95 + 0.10 * Q.hi[ii])[:, None], 0.22 * k * w)
    d = _ss(0.51, 0.28, 0.55 * a + 0.45 * b)
    Q.mixc(ii, Q.lin(OLIV)[None], 0.26 * k * d)


def _h(k, s, q, n):
    """Tam sayılardan 0…1 arası sabit rastgele sayı."""
    h = (np.asarray(k, np.int64) * 73856093) ^ (np.asarray(q, np.int64) * 19349663) ^ (int(s * 10) * 83492791) ^ (n * 2654435761)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def rain(Q, ii, top, k=1.0, seed=0.0, every=0.046, p=0.62, L=(0.05, 0.42), dark=0.5):
    """Yağmur izi: levhanın kendi aşağı yönünde inen, 1–2 cm enli soluk çizgiler. top: izin başladığı üst kenarın yüksekliği (sayı ya da ii
    boyunda dizi). Yatay eksen levhanın normalinden bulunur; eğik levhada da iz tam aşağı iner."""
    if not len(ii):
        return
    top = np.broadcast_to(np.asarray(top, np.float32), ii.shape)
    h = np.hypot(Q.nx[ii], Q.nz[ii])
    m = (h > 0.30) & (Q.y[ii] < top)
    ii, h, top = ii[m], h[m], top[m]
    if not len(ii):
        return
    ex, ez = Q.nz[ii] / h, -Q.nx[ii] / h
    a = Q.x[ii] * ex + Q.z[ii] * ez
    d = (top - Q.y[ii]) / h
    q = np.floor(np.arctan2(Q.nx[ii], Q.nz[ii]) * 16 / math.pi + 0.5)
    a = a + 0.005 * (np.asarray(Q.P.fbm(d * 7.0 + seed, a * 3.0, np.zeros_like(a) + seed, 2), np.float32) - 0.5)
    al, ad = np.zeros(len(ii), np.float32), np.zeros(len(ii), np.float32)
    for lay in range(2):
        s = a / every + 0.41 * lay
        kk = np.floor(s)
        r = [_h(kk, seed + 3 * lay, q, n) for n in range(6)]
        lat = np.abs((s - kk) - (0.28 + 0.44 * r[1])) * every
        ln = L[0] + (L[1] - L[0]) * r[3] ** 1.8
        t = np.clip(d / ln, 0, 1)
        wd = (0.0065 + 0.0075 * r[2]) * (1 + 0.35 * t)
        amp = (r[0] < p) * np.clip(1 - (lat / wd) ** 2, 0, 1) * (1 - t) ** 1.2 * np.clip(d / 0.010, 0, 1) * (0.45 + 0.55 * r[4])
        isd = r[5] < dark
        ad, al = np.maximum(ad, amp * isd), np.maximum(al, amp * ~isd)
    Q.mixc(ii, Q.lin(LIGHT_S[0])[None], LIGHT_S[1] * k * al)
    Q.mixc(ii, Q.lin(DARK_S[0])[None], DARK_S[1] * k * ad)
    Q.GL[ii] += (0.03 * k * (ad - al)).astype(np.float32)


def drips(Q, mask, spots, k=1.0, L=(0.04, 0.16), seed=0.0, rust=0.40):
    """Cıvata, menteşe ve tutamakların altından, levhanın aşağı yönünde inen kısa pas ve kir akıntısı."""
    jj = np.flatnonzero(mask)
    if not len(jj) or not len(spots):
        return
    cs = 0.12                       # 12 cm'lik gözler: her nokta yalnız yakınındaki dokulara bakar
    key = (np.floor(Q.x[jj] / cs).astype(np.int64) * 1000003 + np.floor(Q.y[jj] / cs).astype(np.int64) * 1009 + np.floor(Q.z[jj] / cs).astype(np.int64))
    o = np.argsort(key, kind='stable')
    jj, key = jj[o], key[o]
    for (c, n, r, _) in spots:
        n = np.asarray(n, np.float32)
        h = math.hypot(n[0], n[2])
        if h < 0.35:
            continue
        R_ = random.Random(int(1000 * (c[0] * 7 + c[1] * 13 + c[2] * 17)) + int(seed * 100))
        if R_.random() > 0.72:
            continue
        ln = L[0] + (L[1] - L[0]) * R_.random() ** 1.6
        dn = np.array([n[0] * n[1], n[1] * n[1] - 1.0, n[2] * n[1]], np.float32) / h      # levhada aşağı
        sd = np.cross(n, dn)
        cc = np.asarray(c, np.float32)
        cells = set()
        for f in np.linspace(0, 1, max(2, int(ln / 0.06) + 2)):
            b = np.floor((cc + dn * (ln * f)) / cs).astype(int)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        cells.add((b[0] + dx) * 1000003 + (b[1] + dy) * 1009 + (b[2] + dz))
        for ck in cells:
            a0, a1 = np.searchsorted(key, ck, 'left'), np.searchsorted(key, ck, 'right')
            if a1 <= a0:
                continue
            ii = jj[a0:a1]
            dp = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1) - cc
            t = dp @ dn
            m = (t > 0) & (t < ln) & (np.abs(dp @ n) < 0.010) & (Q.nx[ii] * n[0] + Q.ny[ii] * n[1] + Q.nz[ii] * n[2] > 0.88)
            if not m.any():
                continue
            ii, t, lt = ii[m], t[m], np.abs(dp[m] @ sd)
            w = max(0.0055, 0.85 * r) * (1 - 0.35 * t / ln)
            amp = np.clip(1 - (lt / w) ** 2, 0, 1) * (1 - t / ln) ** 1.1 * (0.5 + 0.5 * R_.random())
            Q.mixc(ii, Q.lin((RUST_S if R_.random() < rust else DARK_S)[0])[None], RUST_S[1] * k * amp)


def settle(Q, ii, wear, fade=0.42, dust=1.0, dustc=0x7D7359):
    """Koşucunun (toplar.py) boyaya sonradan eklediği katmanları önceden dengeler: dünya eksenindeki geniş dikey şeritler (koyu ve tozlu) tam
    geri alınır, üst yüzlerdeki soluklaşma fade, toz dust oranında bırakılır."""
    if not len(ii):
        return
    x, y, z, ny = Q.x[ii], Q.y[ii], Q.z[ii], Q.ny[ii]
    fb = Q.P.fbm
    side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
    up = np.clip((ny - 0.25) / 0.6, 0, 1)
    stk = np.asarray(fb(x * 13 + 5.0, y * 0.55, z * 13, 3), np.float32)
    C = Q.C[ii] / (1 - 0.26 * wear * side * np.clip((stk - 0.47) / 0.22, 0, 1))[:, None]
    m1 = np.asarray(fb(x * 1.7 + 11.3, y * 1.7 + 2.1, z * 1.7 + 7.7, 3), np.float32)
    n2 = np.asarray(Q.P.n2, np.float32).reshape(-1)[ii]
    f = (0.14 + 0.26 * m1) * up * wear
    s = (0.86 + 0.28 * m1) * (0.95 + 0.1 * n2)
    lw = np.array([0.2126, 0.7152, 0.0722], np.float32)
    L0 = C @ lw
    W = C * (s * (1 - fade * f))[:, None] + ((1.3 * L0 + 0.008) * fade * f)[:, None]        # istenen
    # toz: koşucunun karıştıracağı toz payının (1 - dust) kadarı rengin içinden önceden çıkarılır
    dn = np.asarray(fb(x * 2.3 + 3.3, y * 2.3, z * 2.3 + 9.1, 3), np.float32)
    cav = np.clip((0.92 - Q.AOS[ii]) / 0.5, 0, 1)
    dU = 0.6 * up ** 1.3 * (0.3 + 0.7 * dn) * (0.65 + 0.35 * cav)
    stk2 = np.asarray(fb(x * 8 + 1.0, y * 0.4 + 3.0, z * 8 + 2.0, 3), np.float32)
    wsh = 0.125 * side * np.clip((stk2 - 0.58) / 0.2, 0, 1)
    gnd = np.where(y < 1.1, 1.0, 0.0)          # yere yakın toz kalır
    a = np.clip(dU + wsh, 0, 0.88) * wear * (1 - gnd)
    ak = np.clip(dU * dust, 0, 0.88) * wear * (1 - gnd)
    D_ = Q.lin(dustc)[None] * (0.82 + 0.36 * n2)[:, None]
    W2 = (W * (1 - ak)[:, None] - D_ * (a - ak)[:, None]) / (1 - a)[:, None]
    W = np.maximum(W2, 0.30 * W)
    L1 = (W @ lw - 0.008 * f) / (s * (1 - f) + 1.3 * f)
    C1 = (W - ((1.3 * L1 + 0.008) * f)[:, None]) / (s * (1 - f))[:, None]
    Q.C[ii] = np.clip(np.where((f > 1e-4)[:, None], C1, W / s[:, None]), 0.004, 1)


def gunmetal(Q, ii, tone=(0.050, 0.046, 0.041)):
    """Koyu çelik: koşucu çeliğe mavimsi gri karıştırır; ton nötr ve hafif sıcak kalsın diye giriş rengi ona göre ayarlanır."""
    if not len(ii):
        return
    S_, T_ = Q.lin(0x5C6064), np.array([0.96, 0.99, 1.05], np.float32)
    v = (Q.C[ii].sum(-1) / max(1e-6, float(np.median(Q.C[ii].sum(-1)))))[:, None]
    want = np.asarray(tone, np.float32)[None] * np.clip(0.55 + 0.45 * v, 0.6, 1.9)
    Q.C[ii] = np.clip((want / T_ - 0.45 * S_) / 0.55, 0.002, 1)


def paint_tracks(Q, ii, mud=1.0, seed=0.0):
    """Palet: dokular en yakın baklanın çerçevesinde (a enine, s pimden boyuna, b dışa). Çubukların tepesi, kılavuz dişinin yanları ve tekerin
    yolu parlamış manganlı çelik; oluk ve levha paslı, çamurlu; pencereler ve ek yerleri koyu."""
    for sg in (1, -1):
        L = [l_ for l_ in LINKS if l_[0] * sg > 0]
        jj = ii[Q.x[ii] * sg > 0]
        if not L or not len(jj):
            continue
        A = np.array([l_[2] for l_ in L], np.float32)
        U = np.array([l_[3] for l_ in L], np.float32) - A
        U /= np.linalg.norm(U, axis=1)[:, None]
        Mc = A + U * 0.0513
        p = np.stack([Q.z[jj], Q.y[jj]], -1).astype(np.float32)
        idx = np.empty(len(jj), np.int64)
        o2 = (Mc * Mc).sum(-1)
        for c0 in range(0, len(jj), 40000):
            q_ = p[c0:c0 + 40000]
            idx[c0:c0 + 40000] = np.argmin((q_ * q_).sum(-1)[:, None] + o2[None] - 2.0 * (q_ @ Mc.T), 1)
        d = p - A[idx]
        u = U[idx]
        s = (d * u).sum(-1)
        b = d[:, 0] * u[:, 1] - d[:, 1] * u[:, 0]
        aa = np.abs(Q.x[jj] - L[0][0])
        Ly = Mc[idx, 1]
        h = b - SPEC.eout
        horn_ = b < -SPEC.ein - 0.0035
        inner = ~horn_ & (b < -SPEC.ein + 0.003)
        outer = ~horn_ & ~inner & (h > -0.002)
        top = outer & (h > 0.0160)
        groove = outer & ~top & (s > 0.0365) & (s < 0.0500)
        plate_ = outer & ~top & ~groove & (h < 0.0050)
        flank = outer & ~top & ~groove & ~plate_
        rim_ = ~horn_ & ~inner & ~outer
        end = ~horn_ & (aa > 0.1225)
        win = ((s > 0.0800) & (s < 0.0970) & ((aa < 0.018) | ((aa > 0.020) & (aa < 0.056)) | ((aa > 0.064) & (aa < 0.095)))) | \
              ((s > 0.0022) & (s < 0.0082) & (np.minimum(np.minimum(aa, np.abs(aa - 0.042)), np.abs(aa - 0.080)) < 0.011))
        win &= plate_ | inner
        gap = ((s < 0.0014) | (s > 0.1012)) & ~horn_
        path = inner & (aa > 0.028) & (aa < 0.112)
        rn = Q.nz_(jj, 9.0, (1.0 + seed, 4.0, 2.0), 3)
        fn = Q.nz_(jj, 31.0, (5.0, 1.0 + seed, 8.0), 2)
        ru = 0.06 + 0.46 * rn
        col = Q.lin(0x37322C)[None] * (1 - ru)[:, None] + Q.lin(0x4B3D30)[None] * ru[:, None]
        col *= (0.82 + 0.36 * Q.hi[jj])[:, None]
        pol = np.clip(0.72 + 0.7 * (fn - 0.5), 0, 1)
        bright = top | (horn_ & (np.abs(Q.nx[jj]) > 0.45) & (rn < 0.60)) | (end & (h > 0.006) & (fn > 0.40))
        lite = np.where(horn_[:, None], Q.lin(0x8A857C)[None], Q.lin(0xAAA59B)[None])
        col = np.where(bright[:, None], col * (1 - 0.80 * pol)[:, None] + lite * (0.80 * pol)[:, None], col)
        col = np.where(path[:, None], col * 0.35 + Q.lin(0x4C463E)[None] * 0.65, col)
        col = np.where(groove[:, None], col * 0.60, col)
        col = np.where(win[:, None], Q.lin(0x120F0C)[None] * np.ones((len(jj), 1), np.float32), col)
        col = np.where(gap[:, None], col * 0.40, col)
        # çamur: alt kolda yaş, üst kolda kuru ve az
        low, up_ = Ly < 0.12, Ly > 0.62
        fac = np.where(low, 0.88, np.where(up_, 0.42, 0.62)) * mud
        mn = Q.nz_(jj, 5.0, (2.0, 7.0 + seed, 3.0), 3)
        amt = 0.85 * plate_ + 0.60 * groove + 0.42 * flank + 0.36 * rim_ + 0.55 * (inner & (aa > 0.112)) + 0.05 * top + 0.12 * horn_ + 0.25 * (win & plate_)
        amt = amt * (0.35 + 0.80 * mn) * fac
        wet = np.where(low, 0.85, np.where(up_, 0.20, 0.50)).astype(np.float32)
        mcol = (Q.lin(MUD_D)[None] * (1 - wet)[:, None] + Q.lin(MUD_W)[None] * wet[:, None]) * (0.82 + 0.36 * fn)[:, None]
        ma = np.clip(1.05 * amt, 0, 0.90)
        col = col * (1 - ma)[:, None] + mcol * ma[:, None]
        Q.C[jj] = col
        Q.H[jj] += (0.0004 * (rn - 0.5) + 0.0011 * ma * (mn - 0.3)).astype(np.float32)
        Q.GL[jj] += (0.10 * ma * wet + 0.14 * path).astype(np.float32)
        st = bright & (ma < 0.35) & (pol > 0.55)
        Q.set_cls(jj[~st], EARTH)
        Q.set_cls(jj[st], STEEL)


def paint_wheels(Q, base, trk):
    """Yol tekerleri, avara, dişli: koyu lastik, kirli yuvalar, zeytin çanak disk, çukurlarda koyu yağlı kir, aşınmış diş uçları."""
    x, y, z = Q.x, Q.y, Q.z
    t = np.abs(x) - XT
    free = base & ~trk & (np.abs(t) < 0.17) & (y < 0.95)
    blk = (Q.cls == BLACK)
    done = np.zeros(len(x), bool)

    def tyre(ii, r, R, seed):
        n1, n2 = Q.nz_(ii, 5.0, (seed, 2.0, 4.0), 3), Q.nz_(ii, 19.0, (3.0, seed, 1.0), 2)
        k = np.clip(0.06 + 0.42 * _ss(0.42, 0.74, n1) * (0.5 + 0.8 * n2) + 0.42 * _ss(0.34, 0.04, y[ii]) * (0.3 + 0.9 * n2), 0, 0.8)
        col = Q.lin(0x211E1A)[None] * (1 - k)[:, None] + Q.lin(0x463B2D)[None] * k[:, None]
        e = 0.45 * _ss(R - 0.013, R - 0.003, r) * _ss(0.38, 0.68, n2)
        col = col * (1 - e)[:, None] + Q.lin(0x5E5341)[None] * e[:, None]
        tread = (np.abs(Q.nx[ii]) < 0.5) & (r > R - 0.006)
        col = np.where(tread[:, None], Q.lin(0x2C2822)[None] * (0.80 + 0.4 * n2)[:, None], col)
        Q.C[ii] = col * (0.92 + 0.16 * Q.hi[ii])[:, None]
        Q.set_cls(ii, EARTH)
        Q.GL[ii] += 0.05

    for sg in (1, -1):
        for w, zc in enumerate(WZ):
            m = free & (x * sg > XH + 0.012) & ((z - zc) ** 2 + (y - WY) ** 2 < (WR + 0.004) ** 2) & ~(blk & (np.abs(t) < 0.030)) & ~done
            ii = np.flatnonzero(m)
            if not len(ii):
                continue
            done[ii] = True
            seed = 1.7 * w + (0.0 if sg > 0 else 9.0)
            r = np.hypot(z[ii] - zc, y[ii] - WY)
            th = np.arctan2(y[ii] - WY, z[ii] - zc)
            rub = Q.cls[ii] == RUBBER
            tyre(ii[rub], r[rub], WR, seed)
            bk = blk[ii]
            Q.C[ii[bk]] = Q.lin(0x17130E)[None] * (0.7 + 0.6 * Q.hi[ii[bk]])[:, None]
            Q.set_cls(ii[bk], EARTH)
            rb = Q.mark(RIMB_C)[ii]
            jr = ii[rb]
            Q.C[jr] = Q.lin(0x4C4433)[None] * (0.70 + 0.55 * Q.nz_(jr, 20.0, (seed, 1.0, 2.0), 2))[:, None]
            dk = ~rub & ~bk & ~rb & (Q.cls[ii] == PAINT)
            jj, r, th = ii[dk], r[dk], th[dk]
            tj = t[jj]
            n1, n2 = Q.nz_(jj, 7.0, (seed, 5.0, 1.0), 3), Q.nz_(jj, 26.0, (2.0, seed, 6.0), 2)
            low = np.clip(0.5 - (y[jj] - WY) / (2 * 0.30), 0, 1)
            # göbeğin dibi, disk ile bileziğin birleştiği köşe, somunların çevresi
            rec = 0.85 * _ss(0.098, 0.128, r) * _ss(0.176, 0.140, r) + 0.80 * _ss(0.244, 0.276, r) * (r < 0.2885)
            ak = (np.floor(th / (PI / 4)) + 0.5) * (PI / 4)
            dn = np.hypot(r * np.cos(th) - 0.190 * np.cos(ak), r * np.sin(th) - 0.190 * np.sin(ak))
            rec = np.maximum(rec, 0.75 * _ss(0.040, 0.026, dn) * (tj < 0.050))
            outerf = tj > 0
            Q.dirt(jj, np.where(outerf, np.clip(rec * (0.45 + 0.75 * n1), 0, 0.82), 0.55))
            Q.mud(jj, np.clip((0.10 + 0.62 * low ** 1.6) * (0.25 + 0.95 * n1) * (0.75 + 0.5 * n2) * np.where(outerf, 1.0, 1.3), 0, 0.92), wet=0.35, film=0.20, cake=0.70)
            # bileziğin dış dudağı ve göbek başlığının köşesi: sürtünmüş, açılmış boya
            lip = _ss(0.282, 0.290, r) * (tj > 0.095) * _ss(0.30, 0.62, n2)
            Q.mixc(jj, Q.lin(0x857B63)[None], 0.46 * lip)
            nt = (dn < 0.021) & (tj > 0.0465) & outerf
            Q.mixc(jj[nt], Q.lin(0x877C62)[None], 0.30 + 0.35 * n2[nt])
            # göbekten sızan gres
            gr = _ss(0.074, 0.062, r) * _ss(0.050, 0.060, r) * outerf
            Q.dirt(jj, 0.65 * gr * (0.4 + 0.8 * n1), 0x241F18)
            Q.GL[jj] += (0.22 * gr).astype(np.float32)
        # avara
        zc, yc = IDL
        ii = np.flatnonzero(free & (x * sg > XH + 0.012) & ((z - zc) ** 2 + (y - yc) ** 2 < (IDR + 0.004) ** 2) & ~(blk & (np.abs(t) < 0.030)) & ~done)
        if len(ii):
            done[ii] = True
            r = np.hypot(z[ii] - zc, y[ii] - yc)
            rub = Q.cls[ii] == RUBBER
            tyre(ii[rub], r[rub], IDR, 4.4 + sg)
            jj, r = ii[~rub & (Q.cls[ii] == PAINT)], r[~rub & (Q.cls[ii] == PAINT)]
            n1 = Q.nz_(jj, 8.0, (4.0 + sg, 5.0, 1.0), 3)
            rec = 0.70 * _ss(0.150, 0.178, r) * (r < 0.186) + 0.65 * _ss(0.066, 0.086, r) * _ss(0.120, 0.092, r) + 0.25
            Q.dirt(jj, np.clip(rec * (0.45 + 0.8 * n1), 0, 0.85))
            Q.mud(jj, np.clip((0.22 + 0.50 * np.clip(0.5 - (y[jj] - yc) / 0.4, 0, 1)) * (0.3 + 1.0 * n1), 0, 0.92), wet=0.40, film=0.18, cake=0.66)
        # zincir dişlisi
        zc, yc = SPR
        ii = np.flatnonzero(free & (x * sg > XH + 0.012) & ((z - zc) ** 2 + (y - yc) ** 2 < 0.350 ** 2) & ~done)
        if len(ii):
            r = np.hypot(z[ii] - zc, y[ii] - yc)
            ok = ~blk[ii]
            Q.set_cls(ii[~ok], EARTH)
            ii, r = ii[ok], r[ok]
            done[ii] = True
            ring_ = (np.abs(np.abs(t[ii]) - 0.115) < 0.0145) & (r > 0.232)
            n1, n2 = Q.nz_(ii, 8.0, (6.0 + sg, 1.0, 3.0), 3), Q.nz_(ii, 30.0, (2.0, 7.0 + sg, 3.0), 2)
            Q.dirt(ii, np.clip(np.where(r < 0.140, 0.55 + 0.25 * n1, 0.12 + 0.30 * n1), 0, 0.85), 0x342B20)
            Q.mud(ii, np.clip(np.where(r > 0.228, 0.42, 0.24) * (0.35 + 1.0 * n1) * (0.7 + 0.6 * n2) + 0.25 * _ss(0.42, 0.22, y[ii]), 0, 0.90), wet=0.45, film=0.18, cake=0.66)
            # dişler: uçları ve yanakları parlamış çelik, dipleri paslı
            tw = np.flatnonzero(ring_ & (r > 0.3125))
            if len(tw):
                kt = ii[tw]
                w_ = np.clip(_ss(0.312, 0.330, r[tw]) * (0.45 + 0.9 * n2[tw]), 0, 1)
                Q.C[kt] = Q.lin(0x4B3D2E)[None] * (1 - w_)[:, None] + Q.lin(0x98938A)[None] * w_[:, None]
                Q.set_cls(kt[w_ > 0.45], STEEL)
                Q.set_cls(kt[w_ <= 0.45], EARTH)
            nt = ring_ & (np.abs(r - 0.270) < 0.0135) & (np.abs(t[ii]) > 0.1290)
            Q.mixc(ii[nt], Q.lin(0x857A61)[None], 0.35 + 0.35 * n2[nt])
            nc = (np.abs(r - 0.108) < 0.014) & (np.abs(t[ii]) > 0.1155)
            Q.mixc(ii[nc], Q.lin(0x7A7058)[None], 0.40 + 0.35 * n2[nc])
    return done


def weather_hull(Q, base, tank=True):
    """Gövdenin bütün katmanları (base): palet, yürüyüş takımı, alt gövde, çamurluklar, güverte, arka."""
    x, y, z, nx, ny, nz = Q.x, Q.y, Q.z, Q.nx, Q.ny, Q.nz
    ax_ = np.abs(x)
    trk = base & Q.mark(TRACK_C) & (Q.cls == PAINT)
    hole = base & Q.mark(WIN_C) & (Q.cls == BLACK)
    up_trk = trk & (y > 1.02)
    whl = paint_wheels(Q, base, trk)
    body = base & (Q.cls == PAINT) & ~trk & ~whl
    mottle(Q, np.flatnonzero(body & (y > 0.55)), 1.0)
    side = np.abs(ny) < 0.55
    skirt = body & (ax_ > XF - 0.012) & (np.abs(nx) > 0.7) & (y < YF + 0.004)
    # --- yağmur izleri, her levhada kendi üst kenarından
    gl = body & (z > 1.92) & (z < 2.30) & (ax_ < XH - 0.02) & (nz > 0.15) & (ny > 0.5) & (y > 0.768)
    rain(Q, np.flatnonzero(gl), 1.062, seed=1.0, L=(0.05, 0.34))
    rain(Q, np.flatnonzero(body & (z > 2.10) & (ax_ < XH) & (nz > 0.6) & (y < 0.770)), 0.766, seed=2.0, L=(0.04, 0.16), dark=0.7)
    rain(Q, np.flatnonzero(body & side & (z > 0.80) & (ax_ < 0.86) & (y > 1.05) & (y < ROOF + 0.02)), ROOF - 0.004, seed=3.0, L=(0.04, 0.22), dark=0.6)
    bs = np.flatnonzero(body & side & (ax_ > 0.83) & (y > YF + 0.002) & (z > -2.06) & (ax_ < 1.30))
    rain(Q, bs, np.where(z[bs] > 0.92, 1.350, np.where(z[bs] > -0.415, 1.330, 1.317)), seed=4.0, L=(0.04, 0.15), dark=0.6)
    fs = np.flatnonzero(skirt & (z > 0.95))
    rain(Q, fs, 1.215 - 0.1107 * (z[fs] - 0.90), seed=5.0, L=(0.05, 0.26), dark=0.72)
    rain(Q, np.flatnonzero(skirt & (z < -2.10)), 1.112, seed=6.0, L=(0.05, 0.26), dark=0.78)
    rain(Q, np.flatnonzero(body & side & (z < -2.50) & (ax_ > 0.84) & (y > 1.115)), 1.296, seed=7.0, L=(0.03, 0.14), dark=0.6)
    rain(Q, np.flatnonzero(body & (z < -3.15) & (ax_ < XH) & (nz < -0.6) & (y < 0.868)), 0.866, seed=8.0, k=1.1, L=(0.06, 0.34), dark=0.85)
    drips(Q, body & (y > 0.55), [s_ for s_ in SPOTS if s_[3] == 'base' and s_[0][1] > 0.55 and not (abs(s_[0][0]) > XH + 0.05 and s_[0][1] < 0.95 and abs(s_[0][2]) < 3.4)], seed=1.0)
    # --- palet ve yedek baklalar
    paint_tracks(Q, np.flatnonzero(trk & ~up_trk))
    sj = np.flatnonzero(up_trk)
    if len(sj):
        n1, n2 = Q.nz_(sj, 9.0, (2.0, 4.0, 1.0), 3), Q.nz_(sj, 30.0, (5.0, 1.0, 3.0), 2)
        w_ = np.clip(0.10 + 0.75 * _ss(0.42, 0.70, n2), 0, 1) * (y[sj] > 1.19)
        c_ = Q.lin(0x48413A)[None] * (1 - n1)[:, None] + Q.lin(0x5A4331)[None] * n1[:, None]
        Q.C[sj] = c_ * (1 - 0.6 * w_)[:, None] + Q.lin(0x8C877E)[None] * (0.6 * w_)[:, None]
        Q.set_cls(sj, STEEL)
    hi_ = np.flatnonzero(hole & ~whl)
    Q.C[hi_] = Q.lin(0x15110D)[None] * (0.75 + 0.5 * Q.hi[hi_])[:, None]
    Q.set_cls(hi_, EARTH)
    # --- alt gövde: tekerlerin arkası koyu, yağlı ve çamurlu; karın ve çamurluk altı kabuk
    ii = np.flatnonzero(body & (ax_ < XH + 0.10) & (y < 1.14) & (np.abs(nx) > 0.6) & (ax_ > 0.70) & (z < 2.05) & (z > -3.15))
    Q.dirt(ii, 0.46 + 0.16 * Q.nz_(ii, 3.0, (1.0, 5.0, 2.0), 3), 0x2A241B)
    Q.mud(ii, np.clip(_ss(0.95, 0.35, y[ii]) * (0.25 + 0.8 * Q.nz_(ii, 5.0, (3.0, 1.0, 6.0), 3)), 0, 0.95), wet=0.55)
    ii = np.flatnonzero(body & (ny < -0.45) & (y < 0.62))
    Q.mud(ii, np.clip(0.45 + 0.5 * Q.nz_(ii, 5.0, (4.0, 1.0, 6.0), 3), 0, 1), wet=0.6)
    ii = np.flatnonzero(body & (ny < -0.30) & (ax_ > XH) & (y > 0.62) & (y < YF))
    Q.dirt(ii, 0.45)
    Q.mud(ii, np.clip(0.40 + 0.55 * Q.nz_(ii, 5.0, (4.0, 1.0, 6.0), 3), 0, 1), wet=0.45)
    # --- burun: braketlerin çevresinde kahverengi kir, dipte ince çamur
    ii = np.flatnonzero(body & (z > 2.05) & (ax_ < XH + 0.02) & (y < 0.80) & (nz > 0.2))
    n = Q.nz_(ii, 6.0, (3.0, 7.0, 1.0), 3)
    e = np.maximum(_ss(0.70, 0.90, ax_[ii]), _ss(0.68, 0.575, y[ii]))
    Q.mixc(ii, Q.lin(0x5A4936)[None] * (0.88 + 0.24 * Q.hi[ii])[:, None], np.clip(0.06 + 0.60 * e * (0.25 + 0.95 * n), 0, 0.62))
    ii = np.flatnonzero(body & (z > 1.70) & (ax_ > 0.78) & (ax_ < XH + 0.02) & (y > 0.76) & (y < 1.13))
    Q.mixc(ii, Q.lin(0x5A4936)[None], np.clip(0.55 * _ss(0.78, 0.93, ax_[ii]) * (0.15 + 0.95 * Q.nz_(ii, 7.0, (1.0, 3.0, 5.0), 3)), 0, 0.55))
    # --- çamurluklar: önde uca doğru artan topak topak çamur, arkada etek ve paçalık
    fr = body & (ax_ > XH - 0.004) & (z > 1.02) & (y < 1.215 - 0.1107 * (z - 0.90) + 0.010) & (ny > -0.45)
    ii = np.flatnonzero(fr)
    n, f_ = Q.nz_(ii, 6.5, (2.0, 9.0, 4.0), 3), Q.nz_(ii, 21.0, (7.0, 2.0, 5.0), 2)
    edge_ = np.maximum(_ss(1.05, 0.70, y[ii]) * _ss(1.30, 2.10, z[ii]), _ss(1.45, 2.42, z[ii]) * 0.70)
    amt = 0.30 * edge_ * _ss(0.34, 0.74, 0.72 * n + 0.28 * f_) + 0.10 * _ss(1.2, 2.2, z[ii]) * n
    Q.mud(ii, np.clip(amt, 0, 0.95), wet=0.30, film=0.12, cake=0.60)
    splats(Q, ii, np.clip(edge_ * (0.40 + 0.9 * n) + 0.05, 0, 1) * np.where(ny[ii] > 0.6, 0.55, 1.0), seed=2.0)
    Q.specks(np.flatnonzero(body & skirt & ((z > 0.9) | (z < -2.0))), k=1.0, top=1.20, seed=2.0)
    # ön çamurluğun alnı: taş ve çamurla soyulup açılmış boya, üstünde kahverengi leke ve koyu benek
    ii = np.flatnonzero(body & (ax_ > XH) & (z > 2.25) & (nz > 0.35) & (y < 1.06))
    m_, n, f_ = Q.nz_(ii, 3.0, (1.0, 6.0, 2.0), 3), Q.nz_(ii, 8.0, (4.0, 2.0, 9.0), 3), Q.nz_(ii, 27.0, (2.0, 8.0, 1.0), 2)
    Q.mixc(ii, Q.lin(0x7E745D)[None] * (0.88 + 0.24 * Q.hi[ii])[:, None], 0.18 * _ss(0.30, 0.56, m_) * _ss(1.05, 0.96, y[ii]))
    splats(Q, ii, np.clip(0.16 + 0.78 * _ss(1.00, 0.68, y[ii]) * (0.4 + n), 0, 1), seed=5.0)
    bare(Q, ii, 0.665, seed=1.0, k=0.7)
    ii = np.flatnonzero(body & (ax_ > XH) & (z > 1.60) & (z <= 2.45) & (ny > 0.55) & (y < 1.215 - 0.1107 * (z - 0.90) + 0.010))
    bare(Q, ii, 0.690, seed=4.0, f=11.0, k=0.7)
    rr = body & (ax_ > XH + 0.02) & (z < -2.15) & (y < 1.150) & (ny > -0.45)
    ii = np.flatnonzero(rr)
    n, f_ = Q.nz_(ii, 6.0, (5.0, 3.0, 8.0), 3), Q.nz_(ii, 21.0, (1.0, 6.0, 2.0), 2)
    edge_ = np.maximum(_ss(-2.35, -3.15, z[ii]) * _ss(1.14, 0.85, y[ii]), 0.85 * (nz[ii] < -0.4))
    Q.mud(ii, np.clip(0.32 * edge_ * _ss(0.32, 0.72, 0.72 * n + 0.28 * f_) + 0.08 * n, 0, 0.95), wet=0.35, film=0.12, cake=0.60)
    splats(Q, ii, np.clip(edge_ * (0.40 + 0.9 * n) + 0.05, 0, 1), seed=9.0)
    bare(Q, ii[z[ii] < -3.0], 0.670, seed=8.0, f=11.0, k=0.7)
    # kutuların, üst yapının ve eteğin alt kenarında biriken kir
    Q.dirt(bs, 0.42 * _ss(YF + 0.075, YF, y[bs]) * (0.25 + 0.95 * Q.nz_(bs, 6.0, (8.0, 1.0, 2.0), 3)), 0x372D20)
    fp = np.flatnonzero(body & side & (z > 0.72) & (z < 1.45) & (ax_ < 0.90) & (y > 1.05) & (y < 1.18))
    Q.dirt(fp, 0.45 * _ss(1.17, 1.10, y[fp]) * (0.25 + 0.95 * Q.nz_(fp, 7.0, (2.0, 1.0, 8.0), 3)), 0x372D20)
    sk = np.flatnonzero(skirt)
    ylow = np.where(z[sk] > 0.90, 1.215 - 0.1107 * (z[sk] - 0.90) - 0.11, YF - 0.10)
    Q.dirt(sk, 0.40 * _ss(ylow + 0.06, ylow, y[sk]) * (0.2 + 1.0 * Q.nz_(sk, 5.0, (1.0, 7.0, 2.0), 3)), 0x372D20)
    ii = np.flatnonzero(body & (ax_ > XH) & (ny > 0.80) & (y < YF + 0.012) & (y > 1.05) & (z < 0.95))
    Q.dust(ii, k=0.55, top=1.3)
    Q.dirt(ii, 0.22 * _ss(0.40, 0.70, Q.nz_(ii, 6.0, (1.0, 2.0, 9.0), 3)))
    # --- arka levha, dişli kutuları, muhafaza kanalları: koyu topaklı çamur, yağ
    ii = np.flatnonzero(body & (z < -3.10) & (y < 0.90) & (ax_ < 1.0))
    n, f_ = Q.nz_(ii, 7.0, (3.0, 7.0, 2.0), 3), Q.nz_(ii, 23.0, (1.0, 2.0, 6.0), 2)
    Q.dirt(ii, 0.16 + 0.26 * n)
    Q.mud(ii, np.clip(0.55 * _ss(0.36, 0.72, 0.7 * n + 0.3 * f_) * (0.55 + 0.45 * _ss(0.85, 0.50, y[ii])), 0, 0.90), wet=0.62, film=0.15, cake=0.64)
    splats(Q, ii, np.clip(0.30 + 0.55 * _ss(0.86, 0.50, y[ii]) * (0.4 + n), 0, 1), seed=13.0, col=(0x3A3025, 0x50422F))
    ii = np.flatnonzero(body & (z < -3.18) & (z > -3.36) & (ax_ < 0.80) & (y > 0.86) & (y < 1.27))
    Q.dirt(ii, 0.42 + 0.30 * Q.nz_(ii, 5.0, (2.0, 2.0, 2.0), 3), 0x211D17)          # egzoz ve sıcak hava panjuru: is
    # --- motor güvertesi: yağlı koyu kir; kapak aralıklarında ve arka kenarda toplanır
    ii = np.flatnonzero(body & (z < -0.90) & (z > -3.35) & (ax_ < 0.90) & (y > 1.14) & (ny > 0.45))
    n = Q.nz_(ii, 3.2, (2.0, 4.0, 9.0), 3)
    Q.dirt(ii, 0.07 + 0.30 * _ss(0.42, 0.70, n) + 0.14 * _ss(-2.6, -3.3, z[ii]))
    Q.GL[ii] += 0.04
    for zc in (-1.7, -2.43, -0.98):
        jj = ii[np.abs(z[ii] - zc) < 0.030]
        Q.dirt(jj, 0.38 * _ss(0.030, 0.006, np.abs(z[jj] - zc)))
    # ön güverte ve kule çevresi: ayak kiri
    ii = np.flatnonzero(body & (z > -0.90) & (ax_ < 0.95) & (y > 1.06) & (ny > 0.60))
    n = Q.nz_(ii, 4.0, (6.0, 1.0, 4.0), 3)
    Q.dirt(ii, 0.05 + 0.24 * _ss(0.42, 0.70, n))
    if tank:
        # varil: doldurma ağzından aşağı yakıt izi
        yc, zc = TANK_C
        ii = np.flatnonzero(body & (np.abs(np.hypot(y - yc, z - zc) - TANK_R) < 0.010) & (ax_ < 0.30))
        a = np.degrees(np.arctan2(y[ii] - yc, z[ii] - zc))
        a = np.where(a < -90, a + 360, a)
        w_ = 0.050 + 0.020 * Q.nz_(ii, 9.0, (1.0, 2.0, 3.0), 2)
        st = np.clip(1 - (ax_[ii] / w_) ** 2, 0, 1) * _ss(100, 112, a) * _ss(212, 140, a)
        st = np.maximum(st, 0.7 * np.clip(1 - np.hypot(x[ii], (a - 104) * 0.0037) / 0.085, 0, 1))
        Q.dirt(ii, 0.55 * st, 0x2B261C)
        Q.GL[ii] += (0.20 * st).astype(np.float32)
    # --- çekme halatı: tozlu çelik tel
    cb = np.flatnonzero(base & Q.mark(0x4A463F) & (Q.cls == STEEL))
    if len(cb):
        v = Q.C[cb].sum(-1) / float(Q.lin(0x4A463F).sum())
        Q.C[cb] = Q.lin(0x5A5243)[None] * (v * (0.80 + 0.4 * Q.nz_(cb, 11.0, (2.0, 1.0, 1.0), 2)))[:, None]
        Q.set_cls(cb, EARTH)
        Q.GL[cb] += 0.10
    # --- ince çizikler ve kenarda açılmış boya
    scratches(Q, np.flatnonzero(gl), 10, seed=21, L=(0.03, 0.18))
    for sg in (1, -1):
        scratches(Q, np.flatnonzero(body & (ny > 0.55) & (ax_ > 0.92) & (y > 1.30) & (x * sg > 0) & (z > -2.06) & (z < 1.95)), 12, seed=22 + sg, L=(0.03, 0.15))
        scratches(Q, np.flatnonzero(skirt & (z > 0.95) & (x * sg > 0)), 7, seed=25 + sg, L=(0.03, 0.16))
    scratches(Q, np.flatnonzero(body & (ny > 0.80) & (ax_ < 0.79) & (y > 1.26) & (z < -0.90) & (z > -3.20)), 14, seed=28, L=(0.03, 0.18))
    edges(Q, np.flatnonzero(body & (y > 0.55)), 1.0, seed=31.0)
    edges(Q, np.flatnonzero(whl & (Q.cls == PAINT)), 0.8, seed=32.0)
    # --- el ve ayak aşınması: kapak kenarı, mandal, tutamak, tırmanılan köşe
    wi = np.flatnonzero(body & (Q.cls == PAINT) & (y > 0.95))
    for k, (c, r, kk, two) in enumerate(HANDWEAR):
        for sg in ((1, -1) if two else (1,)):
            Q.handwear(wi, (c[0] * sg, c[1], c[2]), r, k=kk, seed=0.7 * k + sg)
    gunmetal(Q, np.flatnonzero(base & (Q.cls == STEEL) & ~trk & ~whl & Q.mark(D, tol=0.02)))
    return trk, whl, body


# El ve ayakla aşınan yerler: (merkez, yarıçap, güç, iki yanda da mı)
HANDWEAR = [
    ((1.300, 1.045, 2.39), 0.15, 0.95, True), ((1.300, 0.72, 2.53), 0.14, 0.90, True), ((1.310, 1.185, 1.10), 0.12, 0.75, True), ((1.315, 1.20, 0.10), 0.13, 0.70, True),
    ((1.315, 1.20, -1.00), 0.13, 0.70, True), ((1.315, 1.16, -2.60), 0.12, 0.85, True), ((1.310, 1.16, -3.35), 0.14, 0.90, True),
    ((1.285, 1.335, 0.735), 0.10, 0.75, True), ((1.285, 1.335, 0.235), 0.10, 0.85, True), ((1.285, 1.335, -0.265), 0.10, 0.75, True), ((1.285, 1.320, -0.594), 0.10, 0.80, True),
    ((1.285, 1.320, -1.223), 0.10, 0.85, True), ((1.285, 1.320, -1.856), 0.10, 0.75, True), ((1.285, 1.350, 1.03), 0.10, 0.75, False), ((1.285, 1.350, 1.438), 0.10, 0.85, False),
    ((1.285, 1.350, 1.849), 0.10, 0.75, False), ((0.90, 1.410, 1.935), 0.13, 0.80, False), ((1.25, 1.350, 1.935), 0.11, 0.80, False),
    ((0.623, 1.42, -1.585), 0.12, 0.85, True), ((0.781, 1.41, -0.88), 0.11, 0.75, True), ((0.781, 1.41, -2.28), 0.11, 0.70, True), ((0.416, 1.41, -0.88), 0.10, 0.65, True),
    ((1.150, 1.36, -3.17), 0.13, 0.75, True), ((1.03, 1.36, -2.75), 0.10, 0.70, True),
    ((-0.44, 1.405, 1.40), 0.17, 0.85, False), ((-0.79, 1.41, 1.38), 0.12, 0.90, False), ((-0.10, 1.41, 1.38), 0.12, 0.90, False), ((-0.44, 1.440, 0.945), 0.17, 0.90, False),
    ((-0.196, 1.25, 1.42), 0.09, 0.70, False), ((0.385, 1.10, 1.54), 0.16, 0.85, False), ((0.10, 1.10, 1.02), 0.13, 0.65, False), ((0.70, 1.10, 1.02), 0.13, 0.65, False),
    ((0.0, 1.40, -1.645), 0.12, 0.85, False), ((0.60, 1.075, 1.955), 0.15, 0.75, True), ((0.0, 1.075, 1.955), 0.14, 0.60, False), ((0.30, 1.36, -2.35), 0.10, 0.65, True),
    ((0.905, 1.13, -3.42), 0.10, 0.85, False),
]



def _samples(P, step=0.022):
    """Yüzün üstünde en çok step aralıklı örnek noktalar (yelpaze üçgenlerde en uzun kenara koşut satırlar)."""
    c = sum(P, Vector((0, 0, 0))) / len(P)
    out = [c]
    for t in range(1, len(P) - 1):
        T = (P[0], P[t], P[t + 1])
        k = max(range(3), key=lambda i: (T[(i + 1) % 3] - T[i]).length)
        p, q, r = T[k], T[(k + 1) % 3], T[(k + 2) % 3]
        L = (q - p).length
        if L < 0.03:
            continue
        h = (q - p).cross(r - p).length / L
        n2 = min(40, max(1, math.ceil(h / step)))
        n1 = min(60, max(1, math.ceil(L / step)))
        for j in range(n2):
            f = (j + 0.5) / n2
            a, b = p.lerp(r, f), q.lerp(r, f)
            m = max(1, round(n1 * (1 - f)))
            out += [a.lerp(b, (i + 0.5) / m) for i in range(m)]
    # kenarların 2 mm içi: yalnız dar bir şeridi görünen levha (kapağın çevresi) da sayılsın
    n = Vector((0, 0, 0))
    for t in range(1, len(P) - 1):
        n += (P[t] - P[0]).cross(P[t + 1] - P[0])
    for p, q in zip(P, P[1:] + P[:1]):
        e = q - p
        L = e.length
        if L < 0.018 or n.length < 1e-6:
            continue
        w = n.cross(e).normalized() * min(0.002, 0.3 * n.length / L)
        k = min(24, max(1, math.ceil(L / 0.05)))
        out += [p.lerp(q, (i + 0.5) / k) + w for i in range(k)]
    return out



def calm(P, wear):
    """Koşucunun boyaya kendiliğinden attığı mavimsi çıplak sac noktalarını ve kırmızı astarlı kenar çizgilerini kapatır (kendi 'hi'
    dizisini yerinde sınırlar): çizik, atık ve kenar aşınması bu modülde, sıcak gri tonla."""
    hi = P.hi
    pnt = P.cover & ((P.cls == PAINT) | (P.cls == BLACK))
    s = pnt & (np.abs(np.asarray(P.fbm(P.x * 3 + 9, P.y * 30, P.z * 3, 2)) - 0.5) < 0.0032)
    hi[s] = np.minimum(hi[s], 0.54)
    E = runner('edge')
    if E is None:
        return
    cv = np.asarray(E, np.float32) * np.clip((P.AOS - 0.72) / 0.2, 0, 1) * wear
    m = pnt & (cv > 0.40)
    if m.any():
        cn = np.asarray(P.fbm(P.x[m] * 15 + 2.3, P.y[m] * 15 + 5.1, P.z[m] * 15 + 1.7, 3), np.float32)
        hi[m] = np.minimum(hi[m], np.clip((0.60 / cv[m] - 0.3 - 0.5 * cn) / 0.55, -0.25, 1))


def blobs(Q, ii, cell, dens, r, seed):
    """Dağınık yuvarlakça lekeler (hücre başına en çok bir): dens (dizi, 0–1) sıklık, r (en küçük, en büyük) yarıçap."""
    p = np.stack([Q.x[ii], Q.y[ii], Q.z[ii]], -1)
    w = 0.55 * r[1]
    p = p + w * np.stack([Q.nz_(ii, 0.5 / r[1], (seed + 4.0 * k, 2.0 * k, 1.0), 2) - 0.5 for k in range(3)], -1)
    g_ = np.floor(p / cell).astype(np.int64)
    out = np.zeros(len(ii), np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = g_ + np.array([dx, dy, dz])
                k, q = c[:, 0] * 131 + c[:, 1] * 7919, c[:, 2]
                h = [_h(k, seed, q, n) for n in range(5)]
                d = np.sqrt(sum((p[:, j] - (c[:, j] + 0.12 + 0.76 * h[j]) * cell) ** 2 for j in range(3)))
                rad = r[0] + (r[1] - r[0]) * h[3] ** 1.8
                out = np.maximum(out, _ss(rad + 0.005, rad - 0.004, d) * (h[4] < dens))
    return out



def joined(g, polys, col=None, cls=PAINT, lvl=None, pat=None):
    """Tek kabuk: polys = [(dış çokgen 3B, [delikler 3B], dış yön)]; ortak köşeler kaynaşır (seyreltmede levhaların arası açılmaz)."""
    bm = bmesh.new()
    vs = {}

    def v(p):
        k = tuple(round(c * 2000) for c in p)
        if k not in vs:
            vs[k] = bm.verts.new(p)
        return vs[k]
    for (outer, holes, out) in polys:
        loops = [list(outer)] + [list(h) for h in holes]
        ids = [v(p) for lp in loops for p in lp]
        for t in tessellate_polygon([[Vector(p) for p in lp] for lp in loops]):
            try:
                f = bm.faces.new([ids[i] for i in t])
            except ValueError:
                continue
            f.normal_update()
            if f.normal.dot(Vector(out)) < 0:
                f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)
