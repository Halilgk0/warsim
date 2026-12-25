# Grizzly I (Kanada yapımı M4A1) gövdesi ve yürüyüş takımı (2026-12-25): Skink (skink.py) kullanır.
#   - döküm araçları: işaretli uzaklık alanı (SDF, numpy) → yüzey ağı (surface nets) → yüzeye izdüşüm → Decimate → istenirse
#     keskin kesik (EXACT boolean). `Cast` bitmiş dökümü tutar; ayrıntılar ışınla (top, side, front, back, ray) tam yüzüne konur,
#   - gövde üstü (yuvarlak döküm, kaputlar, ön çukur, arka çıkıntı), üç parçalı cıvatalı diferansiyel muhafazası, kum
#     etekleri, düşey sarmal yaylı yürüyüş (VVSS), 17 dişli cer dişlisi, disk gergi tekerleği, Kanada tek pimli paleti (CDP),
#   - motor güvertesi, arka çıkıntı donanımı, farlar, kapaklar, halat ve takımlar.
# Eksen (oyun, m): x yan (+x aracın SOLU), y yukarı (y=0 paletin altı), z ileri; köken kulenin dönüş ekseni.
# Ölçüler: S/arac/cikti/skink/plan.md (SKC 1001'in yan ve ön fotoğrafı; Sherman Minutia, Canadian Arms and Armour).
import math
import os
import sys
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _bofors2x import *          # noqa: F401,F403,E402
import _bofors2x as Bx           # noqa: E402
import toplar_kit as K           # noqa: E402

rad = math.radians


# ================================================================ AZ ADALI KÜÇÜK PARÇALAR (UV: her ada kenar payı yer)
def _pahsiz(f):
    """7 mm'den ince pahı atar: yuvarlak kenarı pişirme normal haritasına yazıyor (BEVEL); geometrideki ince pah şeritleri
    dokuda 1 piksel eninde yüzlerce ada açıyordu."""
    def h(*a, **k):
        if 0 < k.get('bev', 0.0) < 0.007:
            k['bev'] = 0.0
        return f(*a, **k)
    return h


box, boxr, prism, plate, cyl, cylp, hexa = (_pahsiz(f) for f in (box, boxr, prism, plate, cyl, cylp, hexa))


def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2, n=6):
    """Altıgen somun ya da cıvata başı: c yüzeyde, normal dışa; dökümün içinde kalan tabanı yok."""
    h = h or s * 0.55
    b = h * 0.24 if washer else 0.0
    q = Drop(g, (0, 0, -1))
    with g.at(Tr(*c) @ K.frame(normal)):
        if washer:
            K.cyl(q, (0, 0, b / 2), s * 0.82, b, 'z', col, cls, n=10, lvl=lvl)
        K.cyl(q, (0, 0, b + h / 2), s / math.sqrt(3), h, 'z', col, cls, n=n, lvl=lvl)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2):
    M = Tr(*c) @ K.frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Mercimek başlı perçin: yüzleri eksenden en çok 30° sapar, bütünü tek ada."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.52, r * 0.27), (0.0, r * 0.36)], col, cls, n=6, M=Tr(*c) @ K.frame(normal), lvl=lvl)


_YAZI = {}


def _harf(ch, h, d):
    """Döküm harfi (Blender'ın yerleşik yazı tipi; büyük harf boyu h, kabartma d, kenarı 45° pahlı): (bmesh, sol, sağ)."""
    key = (ch, h, d)
    if key not in _YAZI:
        cu = bpy.data.curves.new('_yz', 'FONT')
        cu.body = ch
        cu.size = h / 0.729
        cu.resolution_u = 2
        cu.fill_mode = 'FRONT'
        cu.bevel_depth = d
        cu.bevel_resolution = 0
        cu.offset = -0.35 * d
        ob = bpy.data.objects.new('_yz', cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bm = bmesh.new()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d * 0.05)
        bm.normal_update()
        dead = [f for f in bm.faces if f.calc_center_median().z < d * 0.05]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bmesh.ops.dissolve_limit(bm, angle_limit=rad(1.0), verts=bm.verts[:], edges=bm.edges[:])
        bm.normal_update()
        for f in bm.faces:
            if f.normal.z < 0:
                f.normal_flip()
        xs = [v.co.x for v in bm.verts]
        _YAZI[key] = (bm, min(xs), max(xs))
    return _YAZI[key]


def cast_text(g, hit, text, h, d=0.0032, ang=0.0, lvl=2, gap=0.26, up=(0, 1, 0)):
    """Yüzeye oturan döküm yazısı, ortası (0, 0)'da: hit(u, v) → (nokta, normal); u bakana göre sağa, v yukarı; ang yazının yönü."""
    L, x = [], 0.0
    for ch in text:
        if ch == ' ':
            x += h * 0.5
            continue
        bm, a, b = _harf(ch, h, d)
        L.append((bm, x - a, x + (b - a) / 2, (a + b) / 2))
        x += b - a + h * gap
    W = x - h * gap
    ca, sa = math.cos(ang), math.sin(ang)
    for (bm, x0, xm, m) in L:
        t = xm - W / 2
        p, n = hit(t * ca, t * sa)
        with g.at(basis(p, n, up) @ Matrix.Rotation(ang, 4, 'Z') @ Tr(-m, -h / 2, -d * 0.12)):
            g.put(bm.copy(), None, PAINT, lvl=lvl)


# ================================================================ SDF ARAÇLARI
def sd_poly(px, py, poly):
    """Kapalı çokgene işaretli uzaklık (içi eksi), numpy."""
    P = np.asarray(poly, float)
    n = len(P)
    d2 = np.full(px.shape, 1e9)
    ins = np.zeros(px.shape, bool)
    for i in range(n):
        ax, ay = P[i]
        bx, by = P[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        L2 = ex * ex + ey * ey
        if L2 < 1e-14:
            continue
        wx, wy = px - ax, py - ay
        t = np.clip((wx * ex + wy * ey) / L2, 0, 1)
        dx, dy = wx - ex * t, wy - ey * t
        d2 = np.minimum(d2, dx * dx + dy * dy)
        if abs(ey) > 1e-12:
            c = ((ay <= py) & (by > py)) | ((by <= py) & (ay > py))
            ins ^= c & (px < ax + (py - ay) * ex / ey)
    d = np.sqrt(d2)
    return np.where(ins, -d, d)


def s_and(a, b, r):
    """Kesişim, kenarı r yarıçapla yuvarlak (dik yüzlerde tam)."""
    return np.minimum(np.maximum(a + r, b + r), 0) + np.hypot(np.maximum(a + r, 0), np.maximum(b + r, 0)) - r


def s_or(a, b, k):
    """Yumuşak birleşim (k: geçiş genişliği)."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def s_max(a, b, k):
    return -s_or(-a, -b, k)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _grad(f, P, e=1.5e-3):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    return np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)], 1) / (2 * e)


def _project(f, P, it, step):
    for _ in range(it):
        d = f(P[:, 0], P[:, 1], P[:, 2])
        G = _grad(f, P)
        s = d / ((G * G).sum(1) + 1e-6)
        P = P - G * np.clip(s, -step, step)[:, None]
    return P


def surface_net(f, lo, hi, h, relax=3):
    """SDF'nin sıfır yüzeyi: dörtgen ağ (köşeler, yüzler); köşeler Newton ile yüzeye oturur, dağılım gevşetilir."""
    lo = np.array(lo, float)
    n = np.ceil((np.array(hi, float) - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    F = f(*np.meshgrid(*ax, indexing='ij'))
    S = F < 0
    nx, ny, nz = n - 1
    cor = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cnt = np.zeros((nx, ny, nz), int)
    for (i, j, k) in cor:
        cnt += S[i:nx + i, j:ny + j, k:nz + k]
    act = (cnt > 0) & (cnt < 8)
    idx = np.full((nx, ny, nz), -1, int)
    I, J, L = np.nonzero(act)
    idx[I, J, L] = np.arange(len(I))
    P = np.zeros((len(I), 3))
    W = np.zeros(len(I))
    for (i, j, k) in cor:
        for a in range(3):
            if (i, j, k)[a]:
                continue
            q = [i, j, k]
            q[a] = 1
            fa, fb = F[I + i, J + j, L + k], F[I + q[0], J + q[1], L + q[2]]
            m = (fa < 0) != (fb < 0)
            t = np.where(m, fa / np.where(m, fa - fb, 1), 0)
            p = np.stack([I + i, J + j, L + k], 1).astype(float)
            p[:, a] += t
            P[m] += p[m]
            W[m] += 1
    P = lo + h * P / W[:, None]
    Q = []
    for a in range(3):
        b, c = [(1, 2), (2, 0), (0, 1)][a]
        sa = [slice(None)] * 3
        sb = [slice(None)] * 3
        sa[a] = slice(0, -1)
        sb[a] = slice(1, None)
        ca, cb = S[tuple(sa)], S[tuple(sb)]
        E = np.stack(np.nonzero(ca != cb), 1)
        lim = np.array([nx, ny, nz])
        ok = (E[:, b] > 0) & (E[:, c] > 0) & (E[:, b] < lim[b]) & (E[:, c] < lim[c])
        E = E[ok]
        inside = ca[tuple(E.T)]
        q = []
        for (db, dc) in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            e = E.copy()
            e[:, b] += db
            e[:, c] += dc
            q.append(idx[tuple(e.T)])
        q = np.stack(q, 1)
        q[~inside] = q[~inside][:, ::-1]
        Q.append(q[(q >= 0).all(1)])
    Q = np.concatenate(Q)
    P = _project(f, P, 5, h * 0.6)
    ed = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
    ed = np.unique(np.sort(ed, 1), axis=0)
    deg = np.bincount(ed.ravel(), minlength=len(P)).astype(float)
    for _ in range(relax):
        A = np.zeros_like(P)
        for k in range(3):
            A[:, k] = np.bincount(ed[:, 0], P[ed[:, 1], k], len(P)) + np.bincount(ed[:, 1], P[ed[:, 0], k], len(P))
        P = _project(f, P + 0.5 * (A / np.maximum(deg, 1)[:, None] - P), 2, h * 0.4)
    return P, Q


def _apply(me, mods):
    """Ağa değiştiricileri uygular (arka planda): [(tür, {ayar})]. Yeni ağ döndürür; verilen ağ silinir."""
    ob = bpy.data.objects.new('_gz', me)
    bpy.context.scene.collection.objects.link(ob)
    for i, (t, kw) in enumerate(mods):
        m = ob.modifiers.new(f'm{i}', t)
        for a, v in kw.items():
            setattr(m, a, v)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


YZ = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # y ve z yer değiştirir (yansıma): g.at ile verilir, put yüzleri çevirir


class Ayrik:
    """Kitin biçimini yüzleri birbirinden ayrı ekler (45°'den keskin kenarlar bölünür): ince kapalı levha seyreltmede çöküp yok oluyordu;
    açık kenarlar korunur. dirs: atılacak gizli yüzlerin yönleri."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d).normalized() for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.pi / 4])
        self._g.put(bm, *a, **k)


class Yon:
    """Açık yüzeyi verilen yöne baktırır (kitin normal bulması açık profilde ters dönebiliyor)."""

    def __init__(self, g, d):
        self._g, self._d = g, Vector(d)

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        if sum(f.normal.dot(self._d) * f.calc_area() for f in bm.faces) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        self._g.put(bm, *a, **k)


class Cast:
    """Bitmiş döküm: f (SDF), kutu lo..hi, hücre h, hedef üçgen sayısı; cutters: bmesh listesi (EXACT fark); kill: yüz
    merkezi ve normaline göre atılacak yüzler (gizli taban)."""

    def __init__(self, f, lo, hi, h, tris, relax=3, cutters=(), kill=None, name='döküm'):
        self.f = f
        P, Q = surface_net(f, lo, hi, h, relax)
        me = bpy.data.meshes.new('_gz')
        me.from_pydata(P.tolist(), [], Q.tolist())
        me.update()
        n0 = len(Q) * 2
        me = _apply(me, [('TRIANGULATE', {}), ('DECIMATE', {'ratio': min(1.0, tris / n0)})])
        for bm in cutters:
            cm = bpy.data.meshes.new('_gzc')
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            bm.to_mesh(cm)
            bm.free()
            co = bpy.data.objects.new('_gzc', cm)
            bpy.context.scene.collection.objects.link(co)
            me = _apply(me, [('BOOLEAN', {'operation': 'DIFFERENCE', 'solver': 'EXACT', 'object': co})])
            bpy.data.objects.remove(co)
            bpy.data.meshes.remove(cm)
        self.bm = bmesh.new()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        for lay in list(self.bm.faces.layers.int.keys()):
            pass
        self.bm.normal_update()
        self.bvh = BVHTree.FromBMesh(self.bm)
        if kill is not None:
            dead = [q for q in self.bm.faces if kill(q.calc_center_median(), q.normal)]
            bmesh.ops.delete(self.bm, geom=dead, context='FACES')
        print('DOKUM', name, 'ham', n0, 'bitmiş', sum(len(q.verts) - 2 for q in self.bm.faces))

    def put(self, g, col=None, cls=PAINT, pat=None, lvl=None):
        g.put(self.bm.copy(), col, cls, pat, lvl=lvl)

    def kes(self, poly, ust=0.05):
        """Üstünü kalıcı bir levhanın (düzey 0) örttüğü bölgeyi atar: poly (x, z), dışbükey. Yüzler çokgenin kenarlarında bölünür,
        içeride kalan ve yukarı bakanlar (normalin y'si > ust) silinir (seyrelen döküm orta görünüşte levhanın üstüne çıkıp siyah görünüyordu). Işınlar
        (top, front…) eski yüzeyi görmeyi sürdürür: bvh yeniden kurulmaz."""
        bm = self.bm
        P = [Vector((a, 0, b)) for (a, b) in poly]
        n = len(P)
        if sum(P[i].x * P[(i + 1) % n].z - P[(i + 1) % n].x * P[i].z for i in range(n)) < 0:
            P.reverse()
        E = []
        for i in range(n):
            u = P[(i + 1) % n] - P[i]
            E.append((P[i], Vector((u.z, 0, -u.x)).normalized()))
        for (a, m) in E:
            F = [f for f in bm.faces if f.normal.y > ust and all(min((v.co - b).dot(k) for v in f.verts) < -1e-5 for (b, k) in E)]
            geom = F + list({e for f in F for e in f.edges}) + list({v for f in F for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=4e-4, plane_co=a, plane_no=m)
        dead = [f for f in bm.faces if f.normal.y > ust and all((f.calc_center_median() - a).dot(m) < 0 for (a, m) in E)]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bm.normal_update()
        return len(dead)

    def nrm(self, p):
        G = _grad(self.f, np.array([tuple(p)], float), 4e-3)[0]
        return Vector(G).normalized()

    def ray(self, p, d):
        """p'den d yönünde ilk yüzey: (nokta, yumuşak normal)."""
        loc, n, i, t = self.bvh.ray_cast(Vector(p), Vector(d).normalized())
        if loc is None:
            raise ValueError(f'ışın dökümü bulamadı: {tuple(p)} {tuple(d)}')
        return loc, self.nrm(loc)

    def top(self, x, z, y=4.0):
        return self.ray((x, y, z), (0, -1, 0))

    def side(self, s, y, z):
        return self.ray((s * 4.0, y, z), (-s, 0, 0))

    def front(self, x, y):
        return self.ray((x, y, 5.0), (0, 0, -1))

    def back(self, x, y):
        return self.ray((x, y, -5.0), (0, 0, 1))

    def on(self, p, n, lift=0.0, up=(0, 0, 1)):
        """Yüzeyde yerel çerçeve (z dışa, y up'a yakın)."""
        return basis(Vector(p) + Vector(n) * lift, n, up)

    def path(self, pts, r, k=1.0):
        """Noktaları (yüzeyde: (p, n)) r kadar dışa alır."""
        return [p + n * (r * k) for (p, n) in pts]


def catmull(P, n=6):
    """Noktalardan geçen yumuşak eğri."""
    P = [Vector(p) for p in P]
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1])
    return out


def offset_line(pts, d):
    """Açık çokgen çizgiyi soluna d kadar öteler (köşelerde ortalama normal)."""
    P = [Vector((p[0], p[1])) for p in pts]
    out = []
    for i, p in enumerate(P):
        ns = []
        if i > 0:
            u = (p - P[i - 1]).normalized()
            ns.append(Vector((-u.y, u.x)))
        if i < len(P) - 1:
            u = (P[i + 1] - p).normalized()
            ns.append(Vector((-u.y, u.x)))
        m = sum(ns, Vector((0, 0)))
        m = m / max(1e-9, m.length)
        k = d / max(0.35, m.dot(ns[0]))
        out.append((p.x + m.x * k, p.y + m.y * k))
    return out


# ================================================================ ÖLÇÜLER
XW = 1.308                          # gövde yarı eni
XSK = 1.335                         # etek dış yüzü (toplam en 2,67)
XL = 0.785                          # alt gövde yarı eni
YF = 1.205                          # çamurluk (sponson altı) kotu
TX = 1.054                          # palet ortası (iz 83 in)
RWZ0 = (-1.232, 0.220, 1.669)       # boji ortaları
RWD, RWY, RWR, RWW = 0.414, 0.320, 0.254, 0.229
SPZ, SPY, SPR = 2.55, 0.716, 0.317  # 17 dişli, adım 0,1166
IDY, IDR = 0.640, 0.279
RRD, RRY, RRR = -0.345, 0.925, 0.105
N_SHOES, PITCH_T = 103, 0.1166
EIN = 0.020                         # pim çizgisinden tekerlek yüzüne
D = 0x2E3134                        # koyu çelik
GLW = 0x2A3A44                      # cam
LAMP = 0xC9C3A6                     # far camı
ROPE_C = 0x4A4338                    # çelik halat
CABLE = []
RING_R = 0.872                      # kule bileziğinin gövde açıklığı

# üst gövdenin yan görünüşü (z, y): gövde, kaput (en üst siluet), ön çukur çizgisi
_ROOF = [(-2.69, 1.10), (-2.69, 1.612), (-2.28, 1.688), (-1.80, 1.758), (-1.31, 1.820), (-0.94, 1.880), (-0.57, 1.936), (-0.10, 1.966), (0.42, 1.966)]
_BODY = _ROOF + [(0.66, 1.955), (0.91, 1.930), (1.16, 1.890), (1.41, 1.828), (1.53, 1.783), (1.65, 1.722), (1.75, 1.655), (1.84, 1.580),
                 (1.95, 1.475), (2.08, 1.345), (2.22, 1.205), (2.33, 1.095)]
_HOOD = [(0.30, 1.50), (0.30, 1.950), (0.66, 1.957), (0.91, 1.943), (1.16, 1.914), (1.41, 1.862), (1.53, 1.820), (1.65, 1.758), (1.73, 1.705),
         (1.795, 1.630), (1.83, 1.55), (1.85, 1.40)]
_VAL = [(0.95, 1.960), (1.10, 1.925), (1.24, 1.853), (1.36, 1.792), (1.50, 1.722), (1.70, 1.612), (1.86, 1.512), (2.00, 1.400), (2.30, 1.10)]


def _plan():
    a, b, xc, zc = XW - 0.80, 1.02, 0.80, 1.15
    R = [(XW, -4.0)] + [(xc + a * math.cos(math.pi / 2 * k / 14), zc + b * math.sin(math.pi / 2 * k / 14)) for k in range(15)] + [(0.79, 2.7)]
    return R + [(-x, z) for (x, z) in R[::-1]]


_PLAN = _plan()
_BODY_F = fillet(_BODY, [0, 0.15] + [0] * (len(_BODY) - 2), 6)


def hull_f(x, y, z):
    """Üst gövde dökümü."""
    ax = np.abs(x)
    side = sd_poly(z, y, _BODY_F)
    plan = sd_poly(x, z, _PLAN)
    r = np.interp(z, [-2.69, -2.2, -1.0, 0.6, 1.3, 2.1], [0.22, 0.30, 0.38, 0.42, 0.40, 0.20])
    d = s_and(side, plan, r)
    hood = s_and(sd_poly(z, y, _HOOD), np.abs(ax - 0.555) - 0.285, 0.13)
    d = s_or(d, hood, 0.10)
    # kaputların arasındaki çukur: düz ön levha
    vz = np.interp(z, [p[0] for p in _VAL], [p[1] for p in _VAL])
    slope = np.gradient(np.array([p[1] for p in _VAL]), np.array([p[0] for p in _VAL]))
    c = np.cos(np.arctan(np.interp(z, [p[0] for p in _VAL], slope)))
    above = (y - vz) * c
    d = s_max(d, s_or(above, 0.288 - ax, 0.10), 0.13)
    # arka çıkıntının ortasındaki oluk
    d = d + 0.020 * (1 - smooth(ax, 0.052, 0.078)) * (1 - smooth(z, -2.36, -2.30))
    return d


# diferansiyel muhafazasının yan görünüşü (z, y)
_DIF = [(1.95, 1.300), (2.17, 1.300), (2.36, 1.215), (2.54, 1.105), (2.67, 0.980), (2.742, 0.850), (2.748, 0.740), (2.700, 0.620),
        (2.585, 0.540), (2.40, 0.505), (1.95, 0.500)]


def dif_f(x, y, z):
    ax = np.abs(x)
    d = s_and(sd_poly(z, y, _DIF), ax - XL, 0.035)
    # cer kutusu yanakları: dişli milinin çevresinde öne ve alta taşan belirgin tambur
    q = np.hypot(z - 2.500, y - 0.728) - 0.298
    chk = s_and(q, np.abs(ax - 0.676) - 0.104, 0.045)
    # arkaya doğru incelen kuyruk (yanağın üstü muhafazaya karışır)
    tail = s_and(sd_poly(z, y, [(2.05, 1.12), (2.40, 1.03), (2.60, 0.60), (2.05, 0.50)]), np.abs(ax - 0.70) - 0.09, 0.05)
    return s_or(s_or(d, chk, 0.028), tail, 0.05)


_HULL = {}


def hull_cast():
    if 'h' not in _HULL:
        cut = bmesh.new()
        bmesh.ops.create_cube(cut, size=1.0)
        bmesh.ops.transform(cut, matrix=Tr(0, 0.735, -2.86) @ Sc(3.0, 1.0, 1.0), verts=cut.verts)     # y 0,235..1,235; z −3,36..−2,36
        # kule bileziğinin açıklığı (69 in, r 0,876): çatı burada daire biçiminde kesilir, içi çizilmez
        ring = bmesh.new()
        bmesh.ops.create_cone(ring, cap_ends=True, segments=72, radius1=RING_R, radius2=RING_R, depth=0.60, matrix=Tr(0, 2.0, 0) @ Rx(math.pi / 2))
        _HULL['h'] = Cast(hull_f, (-1.42, 1.02, -2.80), (1.42, 2.06, 2.42), 0.030, 9000, cutters=[cut, ring],
                          kill=lambda c, n: c.y < 1.17 or (n.y < -0.7 and c.y < 1.2) or (c.y > 1.69 and math.hypot(c.x, c.z) < RING_R + 0.002), name='gövde')
        H = _HULL['h']
        # motor güvertesi levhalarının altı (iki levhanın aralığında döküm kalır) ve kaput kapaklarının altı
        H.kes([(-0.785, -1.776), (0.785, -1.776), (0.785, -0.916), (-0.785, -0.916)])
        H.kes([(-0.785, -2.278), (0.785, -2.278), (0.785, -1.814), (-0.785, -1.814)])
        for s in (1, -1):
            M = hood_frame(H, s)
            H.kes([tuple((M @ Vector((0.205 * math.cos(2 * math.pi * k / 14), 0.172 * math.sin(2 * math.pi * k / 14), 0)))[i] for i in (0, 2)) for k in range(14)])
            # diferansiyelin cıvatalı şeridinin altında kalan burun (kaputların önü ve ortadaki çukur)
            H.kes([(s * 0.283, 2.128), (s * 0.765, 2.128), (s * 0.765, 2.6), (s * 0.283, 2.6)], ust=-2)
        H.kes([(-0.283, 2.078), (0.283, 2.078), (0.283, 2.6), (-0.283, 2.6)], ust=-2)
    return _HULL['h']


def hood_frame(H, s):
    """Sürücü / yardımcı kapağının yerel çerçevesi."""
    p, n = H.top(s * 0.545, 1.180)
    return basis(p, (n * 0.6 + Vector((0, 0.4, 0))).normalized(), (0, 0, 1))


def dif_cast():
    if 'd' not in _HULL:
        _HULL['d'] = Cast(dif_f, (-0.86, 0.36, 1.88), (0.86, 1.40, 2.88), 0.021, 4400, kill=lambda c, n: c.z < 2.0, name='diferansiyel')
        _HULL['d'].kes([(-0.765, 1.80), (0.765, 1.80), (0.765, 2.200), (-0.765, 2.200)])     # üstünü cıvatalı şerit ve gövde örter
    return _HULL['d']


# ================================================================ PALET (Kanada tek pimli, CDP)
def loop_pins():
    """Palet pimleri: arkada gergi, altta altı tekerlek, önde dişli, üstte üç makara; gerginin z'si pabuç sayısından."""
    rw = RWR + EIN
    wheels = [(zc + d * RWD, RWY) for zc in RWZ0 for d in (-1, 1)]

    def make(z):
        n = [((z, IDY), IDR + EIN, 0.0)]
        n += [((wz, wy), rw, 0.0) for (wz, wy) in wheels]
        n += [((SPZ, SPY), SPR, 0.012)]
        n += [((zc + RRD, RRY), RRR + EIN, 0.018) for zc in RWZ0[::-1]]
        return n

    z, nodes, pts = fit_loop(make, N_SHOES, PITCH_T, -2.45, 0.30)
    return z, pts, resample(pts, N_SHOES)


def cdp_shoe(g, L, side, yer=''):
    """Tek pabuç (yerel: x enine, y boyuna −L/2..L/2, z dışa): pim çizgisinde enine tırnak, arasında döküm eğimli dört kaburga ve
    beş cep (tek yüzey), uçlarda pim gözü ve pim başı, iç yüzde iki kenarda üçgen kılavuz dişi. yer: 'alt' (yere basan: dış yüzü
    görünmez), 'ust' (eteğin arkasında, sponsonun altında: yalnız dişleri görünür)."""
    c, k = TRACK_C, TRACK_K
    yb = L / 2
    with g.lvl(1):
        # enine tırnak (pim borusunun dış yüzü)
        if yer != 'ust':
            hexa(Drop(g, (0, 0, -1), (0, 0, 1)) if yer == 'alt' else Drop(g, (0, 0, -1)), [(-0.186, yb - 0.032, 0.006), (0.186, yb - 0.032, 0.006), (0.186, yb + 0.032, 0.006), (-0.186, yb + 0.032, 0.006),
                                       (-0.170, yb - 0.012, 0.044), (0.170, yb - 0.012, 0.044), (0.170, yb + 0.012, 0.044), (-0.170, yb + 0.012, 0.044)], c, k)
        # kılavuz dişleri: kenarları pahlı üçgen levha
        for sx in (-1, 1):
            bm = bmesh.new()
            R = [[bm.verts.new((sx * 0.159 + a, b, z)) for (a, b) in P]
                 for (z, P) in ((-0.012, ((-0.013, -0.018), (0, -0.041), (0.013, -0.018), (0.013, 0.018), (0, 0.041), (-0.013, 0.018))),
                                (-0.102, ((-0.007, -0.005), (0, -0.016), (0.007, -0.005), (0.007, 0.005), (0, 0.016), (-0.007, 0.005))))]
            F = [bm.faces.new((R[0][q], R[0][(q + 1) % 6], R[1][(q + 1) % 6], R[1][q])) for q in range(6)]
            F.append(bm.faces.new(R[1]))
            bm.normal_update()
            o = Vector((sx * 0.159, 0, -0.050))
            for f in F:
                if f.normal.dot(f.calc_center_median() - o) < 0:
                    f.normal_flip()
            g.put(bm, c, k)
    if yer == 'ust':
        return
    with g.lvl(2):
        X = [(-0.180, 0)]
        for xr in (-0.118, -0.046, 0.046, 0.118):
            X += [(xr - 0.024, 0), (xr - 0.004, 1), (xr + 0.004, 1), (xr + 0.024, 0)]
        X.append((0.180, 0))
        if yer != 'alt':
            surf(g, [[(x, -yb + 0.024, 0.0125 + 0.009 * t) for (x, t) in X], [(x, yb - 0.029, 0.0125 + 0.0205 * t) for (x, t) in X]], c, k, out=(0, 0, 1))
        for sx in (-1, 1):
            if yer == 'alt' and sx != side:
                continue
            # pim gözü; dış uçta pim başı
            K.cylp(Drop(g, (-sx, 0, 0)), (sx * 0.176, yb, 0.012), (sx * 0.2065, yb, 0.012), 0.025, c, k, n=8)
            if sx == side:
                lathe(g, (sx * 0.2060, yb, 0.012), (sx, 0, 0), [(0.0145, 0.0), (0.0085, 0.008), (0.0, 0.0095)], STEEL_C, STEEL, n=6)


def cdp_track(g, xc, side, pins):
    """Palet: düzey 0 kuşak (8 yaya bölünür), düzey 1–2 pabuç ayrıntısı."""
    n = len(pins)
    W = 0.366
    sec = [(-W / 2, 0.012), (W / 2, 0.012), (W / 2, -EIN), (-W / 2, -EIN)]
    bm = bmesh.new()
    rings = []
    for i in range(n):
        p = pins[i]
        u = (pins[(i + 1) % n] - pins[i - 1]).normalized()
        nn = Vector((u.y, -u.x))
        rings.append([bm.verts.new((xc + a, p.y + b * nn.y, p.x + b * nn.x)) for (a, b) in sec])
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(4):
            bm.faces.new((A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    E = []
    for i in [round(q * n / 8) for q in range(8)]:
        for k in range(4):
            e = bm.edges.get((rings[i][k], rings[i][(k + 1) % 4]))
            if e:
                E.append(e)
    bmesh.ops.split_edges(bm, edges=E)
    g.put(bm, TRACK_C, TRACK_K)
    for i in range(n):
        a, b = pins[i], pins[(i + 1) % n]
        u = (b - a).normalized()
        yer = 'alt' if u.x > 0.985 and max(a.y, b.y) < 0.10 else 'ust' if u.x < -0.93 and min(a.y, b.y) > 0.93 and max(a.x, b.x) < 2.42 and min(a.x, b.x) > -2.25 else ''
        with g.at(shoe_frame(xc, a, b)):
            cdp_shoe(g, (b - a).length, side, yer)


def shoe_frame(xc, p0, p1):
    u = (p1 - p0).normalized()
    nn = Vector((u.y, -u.x))
    c = (p0 + p1) / 2
    M = Matrix.Identity(4)
    X, A_, N_ = Vector((1, 0, 0)), Vector((0, u.y, u.x)), Vector((0, nn.y, nn.x))
    for r_ in range(3):
        M[r_][0], M[r_][1], M[r_][2] = X[r_], A_[r_], N_[r_]
    return Tr(xc, c.y, c.x) @ M


# ================================================================ YÜRÜYÜŞ TAKIMI
def road_wheel5(g, s, z, y=RWY):
    """20 × 9 in tekerlek: dolu lastik, beş kollu açık döküm gövde."""
    c = (s * TX, y, z)
    t = RWW / 2
    rj = RWR - 0.034
    prof = [(rj, -t), (RWR - 0.012, -t), (RWR, -t + 0.018), (RWR, t - 0.018), (RWR - 0.012, t), (rj, t)]
    # sırt ve dış yanak uzakta da kalır; iç yanak ve omuzlar düzey 1
    lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, n=28, closed=True, drop=(0, 1, 5), split=(4,), ns=7)
    lathe2(g, c, (s, 0, 0), prof, RUBBER_T, RUBBER, n=28, closed=True, lvl=1, drop=(2, 3, 4, 5), split=(0,), ns=7)
    # jant çemberi: dış dudak ve iç yüz (deliklerden görünür)
    lathe2(g, c, (s, 0, 0), [(rj, t - 0.004), (rj, t + 0.004), (rj - 0.014, t + 0.004), (rj - 0.022, t - 0.03), (rj - 0.024, -t + 0.03), (rj - 0.014, -t - 0.003), (rj, -t - 0.003)],
           None, PAINT, n=28, lvl=1)
    # beş kollu disk
    holes = []
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * k / 5
        H = []
        for (rr, da) in ((0.088, -0.30), (0.110, -0.42), (0.168, -0.44), (0.186, -0.34), (0.190, 0.0), (0.186, 0.34), (0.168, 0.44), (0.110, 0.42), (0.088, 0.30)):
            H.append((rr * math.cos(a + da), rr * math.sin(a + da)))
        holes.append(H[::-1])
    with g.at(Tr(*c)):
        x0, x1 = sorted((s * (t - 0.078), s * (t - 0.040)))
        plate(g, circle(0, 0, rj - 0.018, 30), holes, x0, x1, 'zy')
        # kolların ortasında kaburga
        with g.lvl(1):
            for k in range(5):
                a = math.pi / 2 + 2 * math.pi * (k + 0.5) / 5
                ca, sa = math.cos(a), math.sin(a)
                P = []
                for (rr, hh, w) in ((0.066, 0.030, 0.013), (0.192, 0.012, 0.009)):
                    for (dx, dw) in ((-0.004, -w), (hh, -w * 0.6), (hh, w * 0.6), (-0.004, w)):
                        P.append((s * (t - 0.040 + dx), rr * sa + dw * ca, rr * ca - dw * sa))
                hexa(g, P)
        # göbek
        lathe(g, (0, 0, 0), (s, 0, 0), [(0.074, t - 0.060), (0.070, t - 0.012), (0.058, t + 0.002), (0.058, t + 0.012), (0.0, t + 0.012)], None, PAINT, n=16, lvl=1)
        lathe(g, (0, 0, 0), (-s, 0, 0), [(0.070, t - 0.150), (0.062, t - 0.02), (0.058, t + 0.010), (0.0, t + 0.010)], None, PAINT, n=12, lvl=1)


def _lever_poly():
    """Dış denge kolu (z, y), ön tekerlek için (d=+1): boji dibinden mile."""
    P = [(0.050, 0.470), (0.050, 0.368), (0.130, 0.350)]
    for k in range(9):
        a = rad(-112 + k * 27.5)
        P.append((RWD + 0.056 * math.cos(a), RWY + 0.056 * math.sin(a)))
    P += [(0.330, 0.432), (0.150, 0.474)]
    return P


def bogie(g, s, zc):
    """Kanada dökümü VVSS boji (C40571): kaburgalı ön yüz, yan kutu, iki sarmal yay, dört kol, sürtme plakaları, arkada geri
    dönüş makarası."""
    with g.at(Tr(0, 0, zc)):
        # yan kutu ve gövdeye bağlayan ayak
        prism(g, [(-0.240, 0.668), (-0.165, 0.590), (0.165, 0.590), (0.240, 0.668), (0.240, 0.960), (-0.240, 0.960)], s * 0.790, s * 1.192, 'zy', bev=0.012)
        # kaburgalı döküm ön yüz
        F = [(-0.106, 0.352), (0.106, 0.352), (0.156, 0.800), (0.156, 0.955), (-0.156, 0.955), (-0.156, 0.800)]
        prism(g, F, s * 1.120, s * 1.230, 'zy', bev=0.010)
        with g.lvl(1):
            for t in (-1.0, -0.34, 0.34, 1.0):
                P = []
                for (yy, hw) in ((0.420, 0.094), (0.905, 0.147)):
                    zz = t * hw
                    for (dx, dz) in ((-0.004, -0.013), (0.016, -0.008), (0.016, 0.008), (-0.004, 0.013)):
                        P.append((s * (1.230 + dx), yy, zz + dz))
                hexa(g, P)
            # alt bağlama kapağı
            boxr(g, s * 1.128, s * 1.238, 0.322, 0.356, -0.100, 0.100, bev=0.006)
        with g.lvl(2):
            for zz in (-0.052, 0.052):
                nut(g, (s * 1.230, 0.388, zz), (s, 0, 0), 0.030, h=0.012, n=10)
            for zz in (-0.070, 0.0, 0.070):
                nut(g, (s * 1.190, 0.322, zz), (0, -1, 0), 0.028, h=0.030)
            nut(g, (s * 1.230, 0.690, 0.075), (s, 0, 0), 0.034, h=0.010, n=10)
            for zz in (-0.205, 0.205):
                nut(g, (s * 1.192, 0.900, zz), (s, 0, 0), 0.028)
        for d in (-1, 1):
            # sarmal yay (kutunun altından kola): basamaklı dönel
            prof = [(0.082, 0.668), (0.082, 0.585), (0.076, 0.582), (0.074, 0.555), (0.067, 0.552), (0.065, 0.525), (0.058, 0.522), (0.056, 0.490), (0.050, 0.470)]
            lathe(g, (s * TX, 0, d * 0.150), 'y', prof, D, STEEL, n=16, lvl=1)
            P = [(d * q[0], q[1]) for q in _lever_poly()]
            prism(g, P, s * 1.182, s * 1.222, 'zy', bev=0.006)
            with g.lvl(1):
                prism(g, [(d * q[0], q[1]) for q in ((0.050, 0.470), (0.050, 0.368), (RWD - 0.030, 0.266), (RWD + 0.056, 0.300), (RWD + 0.030, 0.376), (0.150, 0.474))], s * 0.886, s * 0.926, 'zy')
            # sürtme plakası (kolun üstünde) ve üst kol
            with g.lvl(1):
                a = math.atan2(-0.042, 0.180)
                for (x0, x1) in ((1.176, 1.232), (0.876, 0.932)):
                    box(g, (s * (x0 + x1) / 2, 0.462, d * 0.236), (x1 - x0, 0.026, 0.165), bev=0.005, M=Rx(-a * d))
                U = [(0.100, 0.612), (0.100, 0.530), (0.262, 0.470), (0.300, 0.474), (0.316, 0.496), (0.300, 0.524)]
                prism(g, [(d * q[0], q[1]) for q in U], s * 1.150, s * 1.206, 'zy', bev=0.006)
                prism(g, [(d * q[0], q[1]) for q in (U[0], U[1], U[3], U[5])], s * 0.905, s * 0.955, 'zy')
            with g.lvl(2):
                # üst kolun yuvarlak uçlu oyuğu
                quad(g, [(s * 1.2068, 0.585, d * 0.125), (s * 1.2068, 0.548, d * 0.125), (s * 1.2068, 0.492, d * 0.262), (s * 1.2068, 0.497, d * 0.288), (s * 1.2068, 0.512, d * 0.280)],
                     (s, 0, 0), 0x35362A, PAINT)
            # mil başı
            with g.lvl(1):
                cyl(g, (s * 1.231, RWY, d * RWD), 0.040, 0.022, 'x', None, PAINT, n=14)
                nut(g, (s * 1.242, RWY, d * RWD), (s, 0, 0), 0.050, h=0.026, lvl=1)
            with g.lvl(2):
                cyl(g, (s * 1.271, RWY, d * RWD), 0.013, 0.010, 'x', STEEL_C, STEEL, n=8)
        # geri dönüş makarası ve kolu (arkada)
        with g.lvl(1):
            z0 = RRD
            for (x0, x1) in ((1.168, 1.196), (0.912, 0.940)):
                prism(g, [(-0.215, 0.700), (-0.215, 0.860), (z0 + 0.030, 0.965), (z0 - 0.028, 0.960), (z0 - 0.036, 0.905), (z0 + 0.010, 0.872)], s * x0, s * x1, 'zy', bev=0.005)
            lathe(g, (s * TX, RRY, z0), (s, 0, 0), [(0.0, -0.100), (RRR - 0.012, -0.100), (RRR, -0.088), (RRR, 0.088), (RRR - 0.012, 0.100), (0.050, 0.100), (0.046, 0.112), (0.0, 0.112)],
                  None, PAINT, n=20)
            nut(g, (s * 1.196, RRY, z0), (s, 0, 0), 0.040, h=0.018, lvl=1)
            # kızak: kutunun üstündeki kemerli yatak
            sweep(g, [(s * TX, 0.965, -0.20), (s * TX, 1.000, -0.12), (s * TX, 1.008, 0.0), (s * TX, 1.000, 0.12), (s * TX, 0.965, 0.20)],
                  [(-0.09, -0.006), (0.09, -0.006), (0.09, 0.006), (-0.09, 0.006)])


def sprocket17(g, s, phase):
    """17 dişli cer dişlisi: paletin iki yanında dolu dişli levha (pim gözleri diş diplerinde), göbek."""
    T = 17
    phi = 2 * math.pi / T
    r0, rt = SPR - 0.026, SPR + 0.024
    out = []
    for k in range(T):
        ac = phase + phi * k                      # pim: diş dibi
        for (rr, da) in ((r0, -0.10), (r0, 0.10), (r0 + 0.010, 0.20), (rt - 0.006, 0.29), (rt, 0.35), (rt, 0.65), (rt - 0.006, 0.71), (r0 + 0.010, 0.80)):
            a = ac + da * phi
            out.append((SPZ + rr * math.cos(a), SPY + rr * math.sin(a)))
    for q in (1, -1):
        xm = s * (TX + q * 0.186)
        with g.lvl(0 if q == 1 else 1):
            plate(g, out, [], xm - 0.011, xm + 0.011, 'zy')
    c = (s * TX, SPY, SPZ)
    # dış yüz: yükseltilmiş halka, çukur göbek, orta kapak
    lathe(g, c, (s, 0, 0), [(0.252, 0.195), (0.246, 0.206), (0.150, 0.208), (0.143, 0.200), (0.143, 0.186), (0.070, 0.186), (0.066, 0.212), (0.058, 0.219), (0.0, 0.220)], None, PAINT, n=34)
    with g.lvl(1):
        nut_ring(g, (s * (TX + 0.186), SPY, SPZ), (s, 0, 0), 0.105, 8, 0.030, lvl=1, a0=0.2)
        lathe(g, c, (s, 0, 0), [(0.225, 0.176), (0.200, 0.120), (0.200, -0.120), (0.225, -0.176)], None, PAINT, n=24)
        # aksın gövdeye giren kısmı
        cyl(g, (s * 0.83, SPY, SPZ), 0.215, 0.10, 'x', n=24)
    with g.lvl(2):
        nut_ring(g, (s * (TX + 0.2075), SPY, SPZ), (s, 0, 0), 0.186, 17, 0.017, a0=phase)
        nut(g, (s * (TX + 0.220), SPY, SPZ), (s, 0, 0), 0.020, h=0.008)


def idler(g, s, z):
    """Pres disk gergi tekerleği: altı kaburga, bombeli göbek; gövdeye bağlayan krank ve ayak."""
    c = (s * TX, IDY, z)
    R = IDR
    lathe(g, c, (s, 0, 0), [(R - 0.020, -0.100), (R, -0.090), (R, 0.090), (R - 0.020, 0.100), (R - 0.034, 0.080), (0.115, 0.058), (0.105, 0.075),
                            (0.080, 0.088), (0.074, 0.120), (0.045, 0.136), (0.0, 0.140)], None, PAINT, n=30)
    lathe(Yon(g, (-s, 0, 0)), c, (-s, 0, 0), [(R - 0.020, 0.100), (R - 0.034, 0.080), (0.115, 0.058), (0.080, 0.088), (0.070, 0.100), (0.0, 0.100)], None, PAINT, n=24)
    with g.lvl(1):
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            ca, sa = math.cos(a), math.sin(a)
            P = []
            for (rr, xb, h, w) in ((0.112, 0.058, 0.026, 0.026), (R - 0.040, 0.077, 0.016, 0.018)):
                for (dx, dw) in ((-0.004, -w), (h, -w * 0.45), (h, w * 0.45), (-0.004, w)):
                    P.append((s * TX + s * (xb + dx), IDY + rr * sa + dw * ca, z + rr * ca - dw * sa))
            hexa(g, P)
        cylp(g, (s * 0.80, IDY, z), (s * 0.96, IDY, z), 0.052, n=14)
    with g.lvl(2):
        nut_ring(g, (s * (TX + 0.086), IDY, z), (s, 0, 0), 0.092, 6, 0.020)
        nut(g, (s * (TX + 0.140), IDY, z), (s, 0, 0), 0.020, h=0.010)


def running_gear(g):
    zi, pts, pins = loop_pins()
    ph = sprocket_phase(pins, (SPZ, SPY), SPR)
    for s in (1, -1):
        cdp_track(g, s * TX, s, pins)
        for zc in RWZ0:
            for d in (-1, 1):
                road_wheel5(g, s, zc + d * RWD)
            bogie(g, s, zc)
        sprocket17(g, s, ph)
        idler(g, s, zi)
    print('PALET', N_SHOES, 'pabuç, gergi z', round(zi, 3), 'döngü', round(loop_len(pts), 3))
    return zi


# ================================================================ ALT GÖVDE, DİFERANSİYEL, ETEKLER
_FEN = [(2.62, YF), (2.70, 1.186), (2.80, 1.140), (2.89, 1.060), (2.97, 0.955), (3.03, 0.850), (3.075, 0.742)]    # ön çamurluğun eğrisi
_REAR = [(-2.80, 1.222), (-3.03, 0.765)]


def lower_hull(g):
    """Alt gövde: yan levhalar, karın, sponson altı; boji ayaklarının arasında perçin yok (kaynaklı)."""
    for s in (1, -1):
        quad(g, [(s * XL, 0.46, -2.36), (s * XL, 0.46, 2.05), (s * XL, YF, 2.05), (s * XL, YF, -2.40)], (s, 0, 0))
        quad(g, [(s * XL, YF - 0.002, -2.62), (s * XL, YF - 0.002, 2.10), (s * (XSK - 0.01), YF - 0.002, 2.10), (s * (XSK - 0.01), YF - 0.002, -2.62)], (0, -1, 0))
        # döküm alt kenarında içe döner: etekle arasındaki basamak (yoksa üstten bakınca aralıktan yürüyüş takımı görünür)
        quad(g, [(s * 1.140, YF + 0.001, -2.62), (s * 1.140, YF + 0.001, 1.24), (s * 1.316, YF + 0.001, 1.24), (s * 1.316, YF + 0.001, -2.62)], (0, 1, 0))
        # arkada dökümün altı 3 cm yukarıda biter
        quad(g, [(s * XL, YF + 0.001, -2.62), (s * XL, YF + 0.001, -2.34), (s * 1.142, YF + 0.001, -2.34), (s * 1.142, YF + 0.001, -2.62)], (0, 1, 0))
    quad(g, [(-XL, 0.46, -2.36), (XL, 0.46, -2.36), (XL, 0.46, 2.05), (-XL, 0.46, 2.05)], (0, -1, 0))


def bolted_strip(g):
    """Diferansiyeli gövdeye bağlayan cıvatalı kenar: üst yüz, dökümün içine kadar inen eğik ön yüz ve iki uç; tabanı ve arkası yok
    (arka kenarı gövde dökümünün içinde kalır). Kapalı ince çubuk seyreltmede yok oluyor, uzak görünüşte yer açılıyordu."""
    w, y = XL - 0.012, 1.311
    Z0, Z1, ye = 2.198, 2.262, 1.2555
    arka = [(-w, 2.060), (-0.70, 2.085), (-0.36, 2.085), (-0.27, 2.045), (0.27, 2.045), (0.36, 2.085), (0.70, 2.085), (w, 2.060)]
    quad(g, [(x, y, z) for (x, z) in arka] + [(w, y, Z0), (-w, y, Z0)], (0, 1, 0))
    quad(g, [(-w, y, Z0), (w, y, Z0), (w, ye, Z1), (-w, ye, Z1)], (0, 1, 1))
    for s in (1, -1):
        quad(g, [(s * w, y, 2.060), (s * w, y, Z0), (s * w, ye, Z1), (s * w, 1.278, 2.185), (s * w, 1.278, 2.060)], (s, 0, 0))


def differential(g):
    """Üç parçalı döküm muhafaza: iki cıvatalı flanş, üstte gövdeye bağlayan cıvatalı kenar, çeki halkaları, döküm numaraları."""
    Dc = dif_cast()
    Dc.put(g)
    # flanş çiftleri (x ±0,262..0,304): profilin 3,5 cm dışında
    prof = [(2.10, 1.302), (2.17, 1.300), (2.36, 1.215), (2.54, 1.105), (2.67, 0.980), (2.742, 0.850), (2.748, 0.740), (2.700, 0.620), (2.585, 0.540), (2.40, 0.505)]
    out = offset_line(prof, 0.040)
    inn = offset_line(prof, -0.010)
    ring = out + inn[::-1]
    for s in (1, -1):
        for (x0, x1) in ((0.2575, 0.2815), (0.2845, 0.3085)):
            plate(g, ring, [], s * x0, s * x1, 'zy', bev=0.005)
        # cıvatalar: iki yanda baş ve somun
        L = [Vector(p) for p in offset_line(prof, 0.018)]
        cum = [0.0]
        for a, b in zip(L[:-1], L[1:]):
            cum.append(cum[-1] + (b - a).length)
        n = 15
        for k in range(n):
            t = 0.05 + (cum[-1] - 0.10) * k / (n - 1)
            i = max(0, min(len(L) - 2, next((j - 1 for j, c in enumerate(cum) if c > t), len(L) - 2)))
            p = L[i].lerp(L[i + 1], (t - cum[i]) / (cum[i + 1] - cum[i]))
            nut(g, (s * 0.3085, p.y, p.x), (s, 0, 0), 0.027, h=0.017)
            nut(g, (s * 0.2575, p.y, p.x), (-s, 0, 0), 0.027, h=0.017)
    # üst kenar: gövdeyle birleşen cıvatalı şerit
    H = hull_cast()
    bolted_strip(g)
    for k in range(19):
        x = -0.72 + 1.44 * k / 18
        if abs(abs(x) - 0.283) < 0.045:
            continue
        p, n = H.top(x, 2.158, 2.2)
        yy = max(p.y, 1.311)
        nut(g, (x, yy, 2.158), (0, 1, 0) if yy <= 1.312 else tuple(n), 0.032, h=0.020)
    # çeki halkası ayakları (iki yanda, alt önde) ve halkalar
    for s in (1, -1):
        x = s * 0.470
        p, n = Dc.front(x, 0.640)
        with g.at(basis(p, n, (0, 1, 0))), g.at(YZ):
            for q in (-1, 1):
                prism(g, [(-0.045, -0.02), (0.045, -0.02), (0.045, 0.035), (0.022, 0.065), (-0.022, 0.065), (-0.045, 0.035)], q * 0.030 - 0.011, q * 0.030 + 0.011, 'zy',
                      bev=0.004)
        shackle(g, p + n * 0.040, n, s)
    # döküm numaraları (Sherman Minutia'daki Grizzly: sağ parça E4151RH, orta E1232 yan yatık, sol E1231LH ve 2672 baş aşağı)
    for (x0, y0, tx, h, a) in ((-0.560, 1.168, 'E4151RH', 0.034, 0.0), (0.185, 1.080, 'E1232', 0.034, -math.pi / 2),
                               (0.600, 1.172, 'E1231LH', 0.032, math.pi), (0.600, 1.118, '2672', 0.032, math.pi)):
        cast_text(g, lambda u, v, x0=x0, y0=y0: Dc.front(x0 + u, y0 + v * 0.80), tx, h, ang=a)


def shackle(g, p, n, s, R=0.040, r=0.012, lvl=1):
    """Kilitli çeki halkası: p'de yatay pim (x yönünde), halka aşağı sarkar."""
    p = Vector(p)
    with g.lvl(lvl):
        cylp(g, p + Vector((-0.062, 0, 0)), p + Vector((0.062, 0, 0)), r * 1.05, D, STEEL, n=8)
        pts = [p + Vector((-0.050, 0.004, 0)), p + Vector((-0.050, -0.045, 0.004))]
        for k in range(1, 8):
            a = math.pi * k / 8
            pts.append(p + Vector((-0.050 * math.cos(a), -0.045 - 0.052 * math.sin(a), 0.006)))
        pts += [p + Vector((0.050, -0.045, 0.004)), p + Vector((0.050, 0.004, 0))]
        tube(g, pts, r, None, PAINT, n=8)
        for q in (-1, 1):
            cyl(g, tuple(p + Vector((q * 0.050, 0, 0))), r * 1.9, 0.022, 'x', None, PAINT, n=10)
    nut(g, p + Vector((s * 0.062, 0, 0)), (s, 0, 0), 0.026, h=0.014)


def skirts(g):
    """Kum etekleri: iki yanda üç perçinli levha, kıvrık ön çamurluk (alt kenarında dudak, üstünde çapraz kaburga), kapalı arka uç."""
    X0, X1 = XSK - 0.008, XSK
    top_f = _FEN
    segs = [
        offset_line([(-3.03, 0.765), (-2.80, 1.222), (-2.62, YF)], -0.0015) + [(-1.402, YF - 0.0015), (-1.402, 0.971), (-2.89, 0.770)],
        [(-1.394, YF - 0.0015), (1.696, YF - 0.0015), (1.696, 0.978), (-1.35, 0.978), (-1.394, 0.972)],
        offset_line([(1.704, YF)] + top_f, -0.0015) + [(3.08, 0.722), (2.87, 0.740), (1.704, 0.977)],
    ]
    slot = [(1.217, 1.000), (1.243, 1.000), (1.243, 1.145), (1.217, 1.145)]
    for s in (1, -1):
        for i, P in enumerate(segs):
            plate(Ayrik(g), P, [slot] if i == 1 else [], s * X0, s * X1, 'zy')
        # ek şeritleri (ek yerlerinin arkasında) ve alt kenarın kıvrımı
        with g.lvl(1):
            for zj in (-1.398, 1.700):
                boxr(g, s * (X0 - 0.007), s * X0, 0.985, 1.195, zj - 0.10, zj + 0.10)
            low = [(3.08, 0.722), (2.87, 0.740), (1.70, 0.978), (-1.35, 0.978), (-2.89, 0.770), (-3.03, 0.765)]
            for (i0, i1) in ((0, 3), (2, 4), (3, 6)):
                sweep(g, [(s * (XSK - 0.004), y + 0.004, z) for (z, y) in low[i0:i1]], [(-0.007, -0.006), (0.007, -0.006), (0.007, 0.006), (-0.007, 0.006)])
        # üst çamurluk sacı: gövdenin önünde ve arkasında, eteğin üst kenarını örter (levhalar 1,5 mm altında biter: yüzler üst üste binmez,
        # seyrelince eteğin kalınlığından gök görünmez)
        path = [(1.20, YF)] + top_f
        P = path + offset_line(path, -0.008)[::-1]
        plate(Ayrik(g), P, [], s * XL, s * (XSK - 0.0015), 'zy')
        path = [(-3.03, 0.765), (-2.80, 1.222), (-2.60, YF + 0.004)]
        P = path + offset_line(path, -0.008)[::-1]
        plate(Ayrik(g), P, [], s * XL, s * (XSK - 0.0015), 'zy')
        # eteğin üst kenarındaki bağlama köşebendi
        boxr(Ayrik(g), s * (XW - 0.012), s * (XSK - 0.001), YF - 0.004, YF + 0.004, -2.62, 1.30)
        # ön dudak: enine yassı çubuk; arka dudak
        with g.lvl(1):
            hexa(Ayrik(g), [(s * (XL - 0.012), 0.731, 3.062), (s * (XSK + 0.022), 0.731, 3.062), (s * (XSK + 0.022), 0.746, 3.062), (s * (XL - 0.012), 0.746, 3.062),
                     (s * (XL - 0.012), 0.727, 3.112), (s * (XSK + 0.022), 0.727, 3.112), (s * (XSK + 0.022), 0.741, 3.112), (s * (XL - 0.012), 0.741, 3.112)])
            hexa(Ayrik(g), [(s * (XL - 0.004), 0.760, -3.022), (s * (XSK + 0.016), 0.760, -3.022), (s * (XSK + 0.016), 0.771, -3.022), (s * (XL - 0.004), 0.771, -3.022),
                     (s * (XL - 0.004), 0.755, -3.060), (s * (XSK + 0.016), 0.755, -3.060), (s * (XSK + 0.016), 0.766, -3.060), (s * (XL - 0.004), 0.766, -3.060)])
            # iç kenar: aşağı kıvrık dudak ve muhafazaya bağlayan üçgen destek
            pi = [(2.16, YF)] + top_f
            sweep(g, [(s * (XL + 0.003), y - 0.022, z - 0.006) for (z, y) in pi], [(-0.003, -0.020), (0.003, -0.020), (0.003, 0.020), (-0.003, 0.020)])
            prism(g, [(2.30, 1.195), (2.62, 1.195), (2.40, 1.02), (2.32, 1.02)], s * (XL - 0.004), s * (XL + 0.004), 'zy')
            pi = [(-3.03, 0.765), (-2.80, 1.222), (-2.62, YF)]
            sweep(g, [(s * (XL + 0.003), y - 0.02, z + 0.006) for (z, y) in pi], [(-0.003, -0.020), (0.003, -0.020), (0.003, 0.020), (-0.003, 0.020)])
            prism(g, [(-2.60, YF), (-2.80, 1.215), (-3.022, 0.770), (-2.965, 0.770), (-2.700, 1.030), (-2.620, 1.100)], s * (XL - 0.003), s * (XL + 0.004), 'zy')
            # çamurluğun üstündeki çapraz kaburga
            sweep(g, [(s * 1.255, YF + 0.002, 2.02), (s * 0.865, YF + 0.002, 2.50)], [(-0.011, 0), (0.011, 0), (0.005, 0.009), (-0.005, 0.009)])
        with g.lvl(2):
            n = (s, 0, 0)
            zs = [-2.62 + 0.2305 * k for k in range(23)]
            for z in zs:
                if min(abs(z + 1.398), abs(z - 1.70)) > 0.03:
                    rv(g, (s * XSK, 1.176, z), n, 0.0115)
            for zj in (-1.398, 1.700):
                for dz in (-0.062, 0.062):
                    for y in (1.012, 1.066, 1.120):
                        rv(g, (s * XSK, y, zj + dz), n, 0.0105)
            for (z, x) in ((1.95, 1.300), (2.20, 1.300), (2.45, 1.300), (1.95 + 0.30, 0.810), (2.52, 0.810)):
                rv(g, (s * x, YF, z), (0, 1, 0), 0.0105)
            for x in (0.84, 1.06, 1.29):
                rv(g, (s * x, 1.140, -2.841), (0, 0.45, -0.89), 0.0105)


# ================================================================ ÖN YÜZ DONANIMI
def _near(H, p):
    """Verilen noktaya en yakın döküm yüzü: (nokta, normal)."""
    P = np.array([tuple(p)], float)
    P = _project(H.f, P, 12, 0.05)
    n = H.nrm(P[0])
    q = Vector(P[0])
    try:
        loc, n2 = H.ray(q + n * 0.25, -n)
        return loc, n
    except ValueError:
        return q, n


Cast.near = _near


def hoop(g, a, b, n, h, r, col=None, cls=PAINT, m=7, steps=9, lvl=None, inset=0.012):
    """İki ayağı a ve b'de, n yönünde h yükselen yuvarlak halka (kaldırma gözü); ayaklar yüzeye inset kadar gömülür."""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized()
    c = (a + b) / 2
    u = (b - a)
    R = u.length / 2
    u.normalize()
    n = (n - u * n.dot(u)).normalized()
    pts = [a - n * inset]
    st = max(0.0, h - R)
    for k in range(steps + 1):
        t = math.pi * k / steps
        pts.append(c - u * (R * math.cos(t)) + n * (st + R * math.sin(t) * min(1.0, h / R)))
    pts.append(b - n * inset)
    tube(g, pts, r, col, cls, n=m, lvl=lvl, caps=False)


def peri(g, M, w=0.165, d=0.075, h=0.058, base=True, lvl=1):
    """Periskop başı (yerel: y ileri, z yukarı): eğik önlü kutu, önde cam, iki yanda kulak."""
    with g.at(M), g.lvl(0):
        if base:
            box(g, (0, -0.004, 0.006), (w + 0.040, d + 0.045, 0.018), bev=0.005)
        hexa(Drop(g, (0, 0, -1)), [(-w / 2, -d / 2, 0.010), (w / 2, -d / 2, 0.010), (w / 2, d / 2, 0.010), (-w / 2, d / 2, 0.010),
                                   (-w / 2, -d / 2 + 0.006, h), (w / 2, -d / 2 + 0.006, h), (w / 2, d / 2 - 0.014, h), (-w / 2, d / 2 - 0.014, h)])
    with g.at(M), g.lvl(lvl):
        s = 0.014 / (h - 0.010)
        y = lambda zz: d / 2 - (zz - 0.010) * s + 0.0012     # noqa: E731
        quad(g, [(-w / 2 + 0.014, y(0.020), 0.020), (w / 2 - 0.014, y(0.020), 0.020), (w / 2 - 0.014, y(h - 0.010), h - 0.010), (-w / 2 + 0.014, y(h - 0.010), h - 0.010)],
             (0, 1, 0.2), GLW, GLASS)


def headlight(g, H, s):
    """Far (İngiliz karartma başlıklı): kısa gövde, siperli maske, üstünde beyaz çizgili konum lambası; dökümde yuvarlak yuva, önde
    çember koruma ve onu gövdeye bağlayan iki yatay çubuk; iç yanda fiş kapağının durduğu küçük silindir."""
    x = s * 0.838
    p, n = H.front(x, 1.440)
    c = p + Vector((0, 0.028, 0.104))
    lathe(g, tuple(c), 'z', [(0.0, -0.072), (0.026, -0.068), (0.046, -0.050), (0.058, -0.018), (0.060, 0.010), (0.066, 0.012), (0.066, 0.026), (0.060, 0.028), (0.057, 0.018), (0.0, 0.016)],
          None, PAINT, n=20)
    # siper: üst yarıyı örten yarım koni; altta görünen koyu cam
    with g.lvl(1):
        rows = []
        for (z, r) in ((0.022, 0.0570), (0.046, 0.0520), (0.064, 0.0440)):
            rows.append([c + Vector((r * math.cos(math.pi * k / 10), 0.004 + (r - 0.004) * math.sin(math.pi * k / 10), z)) for k in range(11)])
        surf(g, rows, out=lambda q: q - c)
        surf(g, [[q - Vector((0, 0.003, 0.0)) for q in r] for r in rows], 0x3A3B2A, PAINT, out=lambda q: c - q)
        quad(g, [c + Vector((0.055 * math.cos(math.pi * k / 10), -0.002 - 0.053 * math.sin(math.pi * k / 10), 0.0195)) for k in range(11)], (0, 0, 1), 0x8E8D78, GLASS)
        quad(g, [c + Vector((0.055 * math.cos(math.pi * k / 10), 0.002 + 0.051 * math.sin(math.pi * k / 10), 0.0195)) for k in range(11)], (0, 0, 1), 0x141410, BLACK)
        # dökümdeki yuva: lambanın altında yuvarlak çıkıntı
        q, m = H.front(x, 1.372)
        lathe(g, tuple(q), tuple((m + Vector((0, 0.9, 0))).normalized()), [(0.066, -0.055), (0.056, -0.010), (0.046, 0.016), (0.030, 0.024), (0.0, 0.026)], None, PAINT, n=16)
        cylp(g, q + Vector((0, 0.005, 0.0)), c + Vector((0, -0.045, -0.012)), 0.017, None, PAINT, n=10)
        # konum lambası
        k_ = c + Vector((0, 0.108, -0.004))
        lathe(g, tuple(k_), 'z', [(0.0, -0.030), (0.024, -0.026), (0.031, -0.008), (0.031, 0.016), (0.026, 0.018), (0.025, 0.012), (0.0, 0.012)], None, PAINT, n=14)
        quad(g, [k_ + Vector((a, b, 0.0145)) for (a, b) in ((-0.019, -0.009), (0.019, -0.009), (0.019, 0.007), (-0.019, 0.007))], (0, 0, 1), 0xD8D4C4, GLASS)
        cylp(g, k_ + Vector((0, -0.024, -0.006)), c + Vector((0, 0.050, -0.012)), 0.010, None, PAINT, n=8)
        # koruma: önde ters U çember
        a0, _ = H.front(x - 0.112, 1.365)
        a1, _ = H.front(x + 0.112, 1.365)
        zf = c.z + 0.090
        pts = [a0 - Vector((0, 0, 0.010)), Vector((x - 0.112, 1.375, (a0.z + zf) / 2 + 0.02)), Vector((x - 0.113, 1.425, zf - 0.004)), Vector((x - 0.110, 1.500, zf)),
               Vector((x - 0.088, 1.590, zf - 0.010)), Vector((x - 0.045, 1.645, zf - 0.030)), Vector((x, 1.660, zf - 0.036)), Vector((x + 0.045, 1.645, zf - 0.030)),
               Vector((x + 0.088, 1.590, zf - 0.010)), Vector((x + 0.110, 1.500, zf)), Vector((x + 0.113, 1.425, zf - 0.004)), Vector((x + 0.112, 1.375, (a1.z + zf) / 2 + 0.02)),
               a1 - Vector((0, 0, 0.010))]
        tube(g, catmull(pts, 3), 0.0068, None, PAINT, n=6, caps=False)
        for q_ in (-1, 1):
            xq = x + q_ * 0.111
            b, _ = H.front(xq, 1.492)
            cylp(g, Vector((xq, 1.492, zf - 0.002)), b - Vector((0, 0, 0.010)), 0.0060, None, PAINT, n=6)
        # iç yanda fiş kapağı silindiri
        q, m = H.front(x - s * 0.150, 1.480)
        cylp(g, q + m * 0.020 + Vector((0, -0.055, 0)), q + m * 0.020 + Vector((0, 0.050, 0)), 0.0175, None, PAINT, n=12)
        cylp(g, q + m * 0.020 + Vector((0, 0.050, 0)), q + m * 0.020 + Vector((0, 0.064, 0)), 0.0200, None, PAINT, n=12)
        cylp(g, q - m * 0.01, q + m * 0.022, 0.009, None, PAINT, n=6)
    with g.lvl(2):
        cylp(g, q + m * 0.020 + Vector((0, 0.064, 0)), q + m * 0.020 + Vector((0, 0.074, 0)), 0.006, STEEL_C, STEEL, n=6)
        # lamba kablosu
        q, m = H.front(x + s * 0.045, 1.330)
        tube(g, catmull([q + m * 0.002, q + m * 0.030 + Vector((0, 0.030, 0)), c + Vector((s * 0.030, -0.030, -0.055))], 4), 0.0045, BLACK_C, RUBBER, n=5)
        nut(g, tuple(q), tuple(m), 0.020, h=0.010)


def lid(g, E, z0, z1, c, disk, n=20):
    """Kapak levhası (yerel xy'de E, z0 gömülü alt kenar, z1 üst): üst yüzü ortadaki diskle (r, z) tek yüzey. Diskin altında gizli yüz
    kalmaz (uzak görünüşte disk çökünce kara leke çıkıyordu)."""
    from mathutils.geometry import tessellate_polygon
    bm = bmesh.new()
    m = len(E)
    O_ = [[bm.verts.new((a * k, b * k, z)) for (a, b) in E] for (k, z) in ((1.0, z0), (1.0, z1 - 0.007), (0.970, z1))]
    R_ = [[bm.verts.new((c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), z)) for k in range(n)] for (r, z) in disk]
    for (rows, o) in ((O_, Vector((0, 0, z0))), (R_, Vector((c[0], c[1], z0)))):
        for A, B in zip(rows[:-1], rows[1:]):
            for k in range(len(A)):
                f = bm.faces.new((A[k], A[(k + 1) % len(A)], B[(k + 1) % len(A)], B[k]))
                f.normal_update()
                if f.normal.dot(f.calc_center_median() - o) < 0:
                    f.normal_flip()
    P = O_[-1] + R_[0]
    up = [bm.faces.new([P[i] for i in t]) for t in tessellate_polygon([[v.co.copy() for v in O_[-1]], [v.co.copy() for v in R_[0]]])] + [bm.faces.new(R_[-1])]
    for f in up:
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    g.put(bm)


def hood(g, H, s):
    """Sürücü / yardımcı kaputu: önde sabit periskop, kapak (dönen periskoplu), dışta menteşe, arkada denge yayı, içte mandal."""
    x = s * 0.545
    # sabit periskop (kaputun ön kenarında)
    p, n = H.top(x, 1.478)
    n = (n + Vector((0, 0.7, 0))).normalized()
    M = basis(p, n, (0, 0, 1))
    peri(g, M, w=0.170, d=0.070, h=0.056, base=False)
    with g.at(M), g.lvl(1):
        for q in (-1, 1):
            hexa(g, [(q * 0.092, -0.045, -0.02), (q * 0.100, -0.045, -0.02), (q * 0.100, 0.042, -0.02), (q * 0.092, 0.042, -0.02),
                     (q * 0.092, -0.040, 0.050), (q * 0.100, -0.040, 0.050), (q * 0.100, 0.016, 0.050), (q * 0.092, 0.016, 0.050)])
    # kapak
    M = hood_frame(H, s)
    with g.at(M):
        E = [(0.248 * math.cos(2 * math.pi * k / 26), 0.216 * math.sin(2 * math.pi * k / 26)) for k in range(26)]
        lid(g, E, -0.056, 0.016, (0.0, 0.062), [(0.098, 0.016), (0.098, 0.022), (0.088, 0.027)])
        with g.lvl(1):
            # kapağın yuvası (dökümdeki yükseltilmiş kenar)
            E2 = [(a * 1.075, b * 1.085, 0.0) for (a, b) in E]
            tube(g, [Vector(q) for q in E2 + E2[:1]], 0.010, None, PAINT, n=5, caps=False)
        peri(g, Tr(0, 0.066, 0.020), w=0.150, d=0.070, h=0.054, base=False)
        # menteşe (dış yan): iki kulak ve mil; yerel x = −oyun x
        with g.lvl(1):
            q = -s
            for yy in (-0.075, 0.075):
                box(g, (q * 0.222, yy, 0.020), (0.085, 0.038, 0.016), bev=0.004)
                cyl(g, (q * 0.268, yy, 0.016), 0.019, 0.048, 'y', None, PAINT, n=10)
                box(g, (q * 0.302, yy, 0.004), (0.060, 0.052, 0.024), bev=0.005)
            cyl(g, (q * 0.268, 0, 0.016), 0.009, 0.26, 'y', STEEL_C, STEEL, n=8)
            # denge yayı (kapağın arkasında, enine)
            spring(g, (q * 0.225, -0.250, 0.002), (q * 0.055, -0.262, 0.002), 0.012, 0.0032, 9, D, STEEL, n=5)
            for u in (0.240, 0.040):
                cylp(g, (q * u, -0.255, -0.03), (q * u, -0.255, 0.012), 0.010, None, PAINT, n=8)
            # iç mandal ve tutamak
            box(g, (-q * 0.262, 0.030, 0.008), (0.050, 0.070, 0.020), bev=0.004)
            cylp(g, (-q * 0.262, 0.030, 0.016), (-q * 0.262, 0.030, 0.052), 0.010, None, PAINT, n=8)
        with g.lvl(2):
            tube(g, [(-q * 0.262, 0.010, 0.046), (-q * 0.262, 0.060, 0.050), (-q * 0.245, 0.078, 0.046)], 0.006, STEEL_C, STEEL, n=6)
            for k in range(6):
                a = 2 * math.pi * k / 6 + 0.4
                nut(g, (0.092 * math.cos(a), 0.062 + 0.092 * math.sin(a), 0.022), (0, 0, 1), 0.012, h=0.004)


def emblem(g, H):
    """General Steel döküm arması: kalkan çerçevesi, üstte yıldızlı bant, altta iç içe V (kabartma)."""
    p, n = H.front(0.0, 1.450)
    S_ = [(-0.084, 0.082), (-0.042, 0.094), (0.0, 0.085), (0.042, 0.094), (0.084, 0.082), (0.086, 0.012), (0.072, -0.034), (0.040, -0.074), (0.0, -0.100), (-0.040, -0.074),
          (-0.072, -0.034), (-0.086, 0.012)]
    I_ = [(a * 0.86, b * 0.87) for (a, b) in S_]
    with g.at(basis(p, n, (0, 1, 0))), g.lvl(1):
        plate(Drop(g, (0, 0, -1)), S_, [I_[::-1]], -0.014, 0.0085, 'xy')
        with g.lvl(2):
            prism(Drop(g, (0, 0, -1)), [(-0.074, 0.028), (0.074, 0.028), (0.074, 0.036), (-0.074, 0.036)], -0.012, 0.006, 'xy')
            for x in (-0.050, -0.017, 0.017, 0.050):
                st = [((0.0105 if k % 2 == 0 else 0.0046) * math.sin(math.pi * k / 5) + x, (0.0105 if k % 2 == 0 else 0.0046) * math.cos(math.pi * k / 5) + 0.057) for k in range(10)]
                prism(Drop(g, (0, 0, -1)), st, -0.012, 0.005, 'xy')
            V1 = [(-0.056, 0.014), (0.056, 0.014), (0.0, -0.066)]
            plate(Drop(g, (0, 0, -1)), V1, [[(a * 0.68, b * 0.68 - 0.0035) for (a, b) in V1][::-1]], -0.012, 0.006, 'xy')
            prism(Drop(g, (0, 0, -1)), [(-0.020, -0.004), (0.020, -0.004), (0.0, -0.032)], -0.012, 0.004, 'xy')


def bow_gun(g, H):
    """Sağdaki (−x) gövde makineli tüfeği: kemer biçimli döküm kenarı, bilya yuvası, bilya, delikli kılıf ve namlu."""
    x0, y0 = -0.510, 1.470
    p, n = H.front(x0, y0)
    M = basis(p, n, (0, 1, 0))
    R3 = M.to_3x3()
    ex, ey = R3 @ Vector((1, 0, 0)), R3 @ Vector((0, 1, 0))
    U = []
    for k in range(13):
        a = math.pi * k / 12
        U.append((0.208 * math.cos(a), 0.095 + 0.208 * math.sin(a)))
    U += [(-0.208, -0.100), (-0.196, -0.145), (-0.166, -0.172), (-0.110, -0.180)]
    U = [(0.110, -0.180), (0.166, -0.172), (0.196, -0.145), (0.208, -0.100)] + U
    pts = []
    for (u, v) in U:
        q, m = H.ray(p + ex * u + ey * v + n * 0.4, -n)
        pts.append(q + m * 0.001)
    with g.lvl(1):
        tube(g, pts, 0.0085, None, PAINT, n=5, caps=False)
    with g.at(M):
        lathe(g, (0, 0, 0), 'z', [(0.172, -0.040), (0.150, 0.000), (0.132, 0.022), (0.118, 0.044), (0.106, 0.052), (0.096, 0.046), (0.090, 0.020)], None, PAINT, n=26)
    c = p + n * 0.026
    sphere(g, tuple(c), 0.092, None, PAINT, n=20, m=10)
    f = Vector((0.0, -0.02, 1.0)).normalized()
    with g.lvl(1):
        lathe(g, tuple(c), tuple(f), [(0.040, 0.070), (0.040, 0.094), (0.032, 0.100), (0.0, 0.100)], None, PAINT, n=14)
        cylp(g, c + f * 0.09, c + f * 0.255, 0.0215, D, STEEL, n=12, pat=P_PERF)
        lathe(g, tuple(c + f * 0.250), tuple(f), [(0.0215, 0.0), (0.0240, 0.006), (0.0240, 0.030), (0.0190, 0.036), (0.0085, 0.036), (0.0075, 0.012), (0.0, 0.012)], D, STEEL, n=12)


def front(g):
    H = hull_cast()
    H.put(g)
    # sıçratma çubukları (ön levhada, kaputların arasında): üçünün uçları yukarı kıvrık, dördüncüsü düz
    for (z0, hw, cur) in ((1.235, 0.250, 1), (1.360, 0.250, 1), (1.500, 0.262, 1), (1.700, 0.258, 0)):
        pts, nn = [], Vector((0, 0, 0))
        for k in range(11):
            x = -hw + 2 * hw * k / 10
            p, n = H.top(x, z0 - (0.060 * abs(x / hw) ** 3.0 if cur else 0.0))
            pts.append(p + n * 0.008)
            nn += n
        sweep(g, pts, [(-0.011, -0.014), (0.011, -0.014), (0.007, 0.014), (-0.007, 0.014)], up=tuple(nn.normalized()))
    emblem(g, H)
    # solda dik levha (yol kilidinin ayağı)
    ys = (1.335, 1.40, 1.48, 1.56, 1.625, 1.665)
    S_ = [H.front(0.452, y) for y in ys]
    inn = [(p.z - n.z * 0.012, p.y - n.y * 0.012) for (p, n) in S_]
    hh = (0.052, 0.066, 0.066, 0.066, 0.060, 0.012)
    out = [(p.z + n.z * h, p.y + n.y * h) for (p, n), h in zip(S_, hh)]
    prism(g, inn + out[::-1], 0.444, 0.460, 'zy', bev=0.0)
    with g.lvl(1):
        weld(g, [(0.468, p.y, p.z) for (p, n) in S_], 0.007)
        weld(g, [(0.436, p.y, p.z) for (p, n) in S_], 0.007)
    bow_gun(g, H)
    for s in (1, -1):
        headlight(g, H, s)
        hood(g, H, s)
        # kaldırma gözü
        a, _ = H.near((s * 0.985, 1.425, 1.93))
        b, n = H.near((s * 0.985, 1.575, 1.76))
        hoop(g, a, b, n, 0.115, 0.0165)
        with g.lvl(1):
            for q in (a, b):
                q2, m = H.near(q)
                lathe(g, tuple(q2), tuple(m), [(0.034, -0.004), (0.026, 0.010), (0.017, 0.022)], None, PAINT, n=10)
    # mantar havalandırıcı (sağ kaputun dışında)
    p, n = H.top(-0.905, 1.560)
    n = (n * 0.35 + Vector((0, 0.65, 0))).normalized()
    with g.at(basis(p, n, (0, 0, 1))):
        lathe(g, (0, 0, 0), 'z', [(0.080, -0.05), (0.080, 0.022), (0.126, 0.024), (0.136, 0.034), (0.132, 0.050), (0.110, 0.064), (0.060, 0.073), (0.0, 0.075)], None, PAINT, n=28)
        with g.lvl(2):
            for k in range(5):
                a = 2 * math.pi * k / 5
                cyl(g, (0.106 * math.cos(a), 0.106 * math.sin(a), 0.008), 0.008, 0.034, 'z', None, PAINT, n=6)
                nut(g, (0.085 * math.cos(a), 0.085 * math.sin(a), 0.068), (0, 0, 1), 0.014, h=0.006, n=8)
    # küçük döküm çıkıntıları / kelepçe yuvaları
    with g.lvl(1):
        for (x, z) in ((-1.03, 1.02), (0.96, 1.10), (-0.99, 0.55), (1.02, 0.55)):
            p, n = H.near((x, 1.9, z))
            with g.at(basis(p, n, (0, 0, 1))):
                box(g, (0, 0, 0.006), (0.030, 0.055, 0.020), bev=0.005)
                cyl(g, (0, 0, 0.020), 0.008, 0.018, 'z', STEEL_C, STEEL, n=6, lvl=2)


# ================================================================ MOTOR GÜVERTESİ
def slab(g, H, x0, x1, z0, z1, h=0.010, col=None, bev=0.0045, lvl=None):
    """Güverte levhası: dört köşesi dökümün yüzünde, h kadar kabarık (tabanı atılır)."""
    ys = [H.top(0.40, z)[0].y for z in (z0, z1)]
    P = [(x0, ys[0] - 0.012, z0), (x1, ys[0] - 0.012, z0), (x1, ys[1] - 0.012, z1), (x0, ys[1] - 0.012, z1),
         (x0, ys[0] + h, z0), (x1, ys[0] + h, z0), (x1, ys[1] + h, z1), (x0, ys[1] + h, z1)]
    hexa(Drop(g, (0, -1, 0)), P, col, PAINT, bev=bev, lvl=lvl)
    n = Vector((0, z1 - z0, -(ys[1] - ys[0]))).normalized()
    if n.y < 0:
        n = -n
    return lambda x, z: Vector((x, ys[0] + (ys[1] - ys[0]) * (z - z0) / (z1 - z0) + h, z)), n


def filler(g, p, n, r=0.075, ang=0.0, big=False):
    """Yakıt / yağ dolum kapağı: bilezik, bombeli kapak, menteşeli köprü ve sıkma kolu."""
    with g.at(basis(p, n, (0, 0, 1)) @ Rz(ang)):
        lathe(g, (0, 0, 0), 'z', [(r * 1.18, -0.01), (r * 1.18, 0.010), (r * 1.05, 0.016), (r * 1.02, 0.036), (r * 0.80, 0.048), (0.0, 0.054)], None, PAINT, n=20)
        with g.lvl(1):
            if not big:
                box(g, (0, 0, 0.052), (0.040, r * 2.15, 0.014), bev=0.0045)
                for q in (-1, 1):
                    box(g, (0, q * r * 1.13, 0.028), (0.046, 0.022, 0.050), bev=0.0045)
                    cyl(g, (0, q * r * 1.16, 0.046), 0.010, 0.060, 'x', STEEL_C, STEEL, n=8)
                cylp(g, (0, 0, 0.050), (0, 0, 0.074), 0.013, None, PAINT, n=8)
        with g.lvl(2):
            if not big:
                tube(g, [(0.014, r * 1.16, 0.046), (0.050, r * 1.25, 0.040), (0.085, r * 0.70, 0.030), (0.092, r * 0.05, 0.026)], 0.0055, STEEL_C, STEEL, n=6)
            else:
                for k in range(4):
                    a = 2 * math.pi * k / 4 + 0.5
                    nut(g, (r * 0.72 * math.cos(a), r * 0.72 * math.sin(a), 0.048), (0, 0, 1), 0.018, h=0.008, n=8)


def grab(g, p, q, n, h=0.045, r=0.0065, lvl=1):
    """İki ayaklı tutamak."""
    p, q, n = Vector(p), Vector(q), Vector(n)
    u = (q - p).normalized()
    tube(g, [p - n * 0.006, p + n * (h - 0.012), p + n * h + u * 0.012, q + n * h - u * 0.012, q + n * (h - 0.012), q - n * 0.006], r, None, PAINT, n=6, lvl=lvl, caps=False)


def deck(g):
    """Motor güvertesi: ön levha (kapaklı hava girişi ve U sıçratma duvarı), arkada menteşeli büyük kapak, dolum kapakları."""
    H = hull_cast()
    XD = 0.800
    on1, n1 = slab(g, H, -XD, XD, -1.790, -0.900)
    on2, n2 = slab(g, H, -XD, XD, -2.292, -1.800)
    ya, yb = (H.top(0.40, z)[0].y - 0.0015 for z in (-1.830, -1.760))
    quad(g, [(-0.795, ya, -1.830), (0.795, ya, -1.830), (0.795, yb, -1.760), (-0.795, yb, -1.760)], (0, 1, 0))
    # cıvatalar
    with g.lvl(2):
        for s in (1, -1):
            for z in (-1.02, -1.27, -1.50, -1.72):
                nut(g, on1(s * (XD - 0.035), z), n1, 0.026, h=0.010)
            nut(g, on2(s * (XD - 0.045), -2.252), n2, 0.026, h=0.010)
        nut(g, on2(0, -2.252), n2, 0.026, h=0.010)
        for x in (-0.62, -0.50, 0.50, 0.62):
            nut(g, on1(x, -1.02), n1, 0.024, h=0.010)
    # U biçimli sıçratma duvarı
    U = [(0.700, -1.060), (0.700, -1.360), (0.555, -1.655), (-0.555, -1.655), (-0.700, -1.360), (-0.700, -1.060)]
    sweep(g, [on1(x, z) + n1 * 0.030 for (x, z) in U], [(-0.009, -0.034), (0.009, -0.034), (0.009, 0.034), (-0.009, 0.034)], up=tuple(n1))
    with g.lvl(1):
        weld(g, [on1(x * 1.018, z - (0.012 if abs(z + 1.655) < 0.01 else 0.0)) for (x, z) in U], 0.007)
    # ortadaki zırhlı kapak (menteşesi arkada): yükseltilmiş kenar kutusu ve kapak levhası
    M = basis(on1(0, -1.345), n1, (0, 0, 1))
    with g.at(M):
        C1 = rrect(-0.485, -0.215, 0.485, 0.235, 0.02, 2)
        prism(Drop(g, (0, 0, -1)), C1, -0.01, 0.052, 'xy', bev=0.0)
        C2 = rrect(-0.505, -0.238, 0.505, 0.250, 0.03, 3)
        prism(Drop(g, (0, 0, -1)), C2, 0.046, 0.074, 'xy', bev=0.008)
        with g.lvl(1):
            for q in (-0.265, 0.265):
                for dx in (-0.052, 0.052):
                    box(g, (q + dx, -0.262, 0.046), (0.030, 0.070, 0.034), bev=0.0045)
                cyl(g, (q, -0.272, 0.050), 0.014, 0.150, 'x', None, PAINT, n=10)
                box(g, (q, -0.285, 0.014), (0.130, 0.040, 0.034), bev=0.0045)
        with g.lvl(2):
            for q in (-1, 1):
                tube(g, [(q * 0.500, 0.150, 0.060), (q * 0.545, 0.150, 0.066), (q * 0.560, 0.190, 0.060), (q * 0.560, 0.210, 0.030)], 0.007, STEEL_C, STEEL, n=6)
    # dolum kapakları: duvarın içinde iki, dışında iki; sağ önde büyük kapak
    for s in (1, -1):
        filler(g, on1(s * 0.605, -1.335), n1, 0.062, ang=s * 0.15)
        p, n = H.top(s * 0.905, -1.300)
        filler(g, p, n, 0.078, ang=-s * 0.35)
    p, n = H.top(-0.800, -1.000)
    filler(g, p, n, 0.125, big=True)
    p, n = H.top(0.800, -1.030)
    filler(g, p, n, 0.066, ang=0.8)
    # büyük arka kapak: iki menteşe, iki tutamak, ortada kaynak çizgisi
    for x in (-0.435, 0.435):
        with g.at(basis(on2(x, -1.800), n2, (0, 0, 1))), g.lvl(1):
            box(g, (0, 0.028, 0.004), (0.165, 0.044, 0.016), bev=0.0045)
            box(g, (0, -0.040, 0.004), (0.085, 0.060, 0.014), bev=0.0045)
            cyl(g, (0, 0.0, 0.010), 0.012, 0.165, 'x', None, PAINT, n=10)
        a, b = on2(x * 1.10 - 0.055, -2.185), on2(x * 1.10 + 0.055, -2.185)
        grab(g, a, b, n2, 0.048)
    with g.lvl(2):
        for x in (-0.755, 0.0, 0.755):
            p, n = H.top(x, -2.322)
            with g.at(basis(p, n, (0, 0, 1))):
                box(Drop(g, (0, 0, -1)), (0, 0, -0.002), (0.085, 0.042, 0.012), bev=0.0)
    # dökümün güverteyle birleştiği kabarık kenarlar (kulenin yanından güverte köşesine)
    with g.lvl(1):
        for s in (1, -1):
            pts = []
            for (x, z) in ((1.010, -0.36), (0.950, -0.52), (0.925, -0.66), (0.940, -0.82), (0.980, -0.98), (1.010, -1.14), (1.022, -1.27)):
                p, n = H.top(s * x, z)
                pts.append(p + n * 0.001)
            tube(g, catmull(pts, 3), 0.013, None, PAINT, n=6, caps=False)


# ================================================================ ARKA
def jerrycan(g, c, s):
    """Yan yatmış 20 litrelik bidon (boy x'te): iki yarının dikişi, arka ve ön yüzde çapraz pres, dışta üç kulp ve ağız."""
    col = 0x5C6238
    w, h, d = 0.440, 0.335, 0.160
    with g.at(Tr(*c)):
        P = rrect(-w / 2, -h / 2, w / 2, h / 2, 0.045, 3)
        prism(g, P, -d / 2, d / 2, 'xy', col, PAINT, bev=0.014)
        with g.lvl(1):
            for f in (-1, 1):
                for (a, b) in (((-0.135, -0.095), (0.135, 0.095)), ((-0.135, 0.095), (0.135, -0.095))):
                    sweep(g, [(a[0], a[1], f * d / 2), (b[0], b[1], f * d / 2)], [(-0.010, 0), (0.010, 0), (0.004, 0.006), (-0.004, 0.006)], col, PAINT, up=(0, 0, f))
            # dikiş
            Q = [(a * 1.008, b * 1.010, 0) for (a, b) in P]
            tube(g, Q + Q[:1], 0.0045, col, PAINT, n=4, caps=False)
            # üç kulp ve ağız (dış uç)
            xo = s * w / 2
            for zz in (-0.045, 0.0, 0.045):
                tube(g, [(xo - s * 0.004, 0.085, zz), (xo + s * 0.034, 0.075, zz), (xo + s * 0.034, -0.055, zz), (xo - s * 0.004, -0.065, zz)], 0.008, col, PAINT, n=6, caps=False)
            cylp(g, (xo - s * 0.01, -0.115, 0), (xo + s * 0.030, -0.120, 0), 0.027, col, PAINT, n=12)
            box(g, (xo + s * 0.032, -0.108, 0), (0.014, 0.070, 0.040), col, PAINT, bev=0.0045)


def rear(g, zi):
    """Arka: motor kapıları, orta şerit, hava filtreleri, gergi ayakları, çeki halkaları ve kancası, bidon rafları, arka lambalar,
    kaldırma gözleri, zırhlı kubbeler."""
    H = hull_cast()
    ZR = -2.37
    # arka levha
    quad(g, [(-XL, 0.46, ZR), (XL, 0.46, ZR), (XL, 1.24, ZR), (-XL, 1.24, ZR)], (0, 0, -1))
    boxr(g, -XL, XL, 0.445, 0.530, ZR - 0.030, ZR + 0.02, bev=0.006)
    for s in (1, -1):
        x0, x1 = sorted((s * 0.045, s * 0.375))
        boxr(Drop(g, (0, 0, 1)), x0, x1, 0.585, 1.205, ZR - 0.022, ZR + 0.002, bev=0.006)
        with g.lvl(1):
            for y in (0.700, 1.090):
                hinge(g, (s * 0.392, y, ZR - 0.026), 'y', 0.013, 0.100, 3)
                boxr(g, s * 0.290, s * 0.384, y - 0.036, y + 0.036, ZR - 0.032, ZR - 0.018, bev=0.0045)
                boxr(g, s * 0.398, s * 0.462, y - 0.036, y + 0.036, ZR - 0.022, ZR + 0.002, bev=0.0045)
            with g.lvl(2):
                for y in (0.700, 1.090):
                    for (dx, dy) in ((0.308, 0.02), (0.308, -0.02), (0.358, 0.02), (0.358, -0.02), (0.440, 0.02), (0.440, -0.02)):
                        nut(g, (s * dx, y + dy, ZR - (0.032 if dx < 0.39 else 0.022)), (0, 0, -1), 0.016, h=0.008)
    # orta şerit ve kapı kolları
    boxr(Drop(g, (0, 0, 1)), -0.040, 0.040, 0.560, 1.225, ZR - 0.030, ZR + 0.002, bev=0.005)
    with g.lvl(1):
        cylp(g, (0.0, 0.870, ZR - 0.028), (0.0, 0.870, ZR - 0.062), 0.016, None, PAINT, n=10)
        sweep(g, [(0.0, 0.935, ZR - 0.058), (0.0, 0.800, ZR - 0.060)], [(-0.011, -0.006), (0.011, -0.006), (0.011, 0.006), (-0.011, 0.006)], up=(0, 0, 1))
        boxr(g, -0.008, 0.008, 1.060, 1.170, ZR - 0.044, ZR - 0.028, bev=0.0)
    with g.lvl(2):
        for y in (0.60, 0.72, 0.98, 1.20):
            nut(g, (0.022, y, ZR - 0.030), (0, 0, -1), 0.022, h=0.010, n=8)
    # çıkıntının ortasındaki delik (çalıştırma kolu)
    p, n = H.back(0.0, 1.415)
    with g.at(basis(p, n, (0, 1, 0))), g.lvl(1):
        plate(g, rrect(-0.030, -0.040, 0.030, 0.040, 0.028, 4), [rrect(-0.018, -0.028, 0.018, 0.028, 0.017, 4)[::-1]], -0.012, 0.007, 'xy')
        quad(g, [(q[0], q[1], 0.0012) for q in rrect(-0.018, -0.028, 0.018, 0.028, 0.017, 4)], (0, 0, 1), 0x0E0E0C, BLACK)
    for s in (1, -1):
        # hava filtresi: çıkıntının altından sarkan yuvarlak kap
        c = (s * 0.580, 0, -2.520)
        lathe(g, c, 'y', [(0.124, 1.236), (0.124, 1.010), (0.118, 1.000), (0.118, 0.955), (0.104, 0.925), (0.060, 0.912), (0.0, 0.910)], None, PAINT, n=24)
        with g.lvl(1):
            for y in (1.185, 1.110, 1.030):
                lathe(g, c, 'y', [(0.123, y - 0.010), (0.130, y - 0.007), (0.130, y + 0.007), (0.123, y + 0.010)], None, PAINT, n=24)
            boxr(g, s * 0.390, s * 0.470, 1.050, 1.170, -2.470, -2.372, bev=0.006)
            cylp(g, (s * 0.405, 1.190, -2.36), (s * 0.405, 1.180, -2.475), 0.028, 0x3A3026, STEEL, n=12)
            cylp(g, (s * 0.405, 1.180, -2.466), (s * 0.405, 1.1795, -2.4765), 0.021, 0x0E0E0C, BLACK, n=10)
        with g.lvl(2):
            for q in (-1, 1):
                nut(g, (s * 0.580 + q * 0.128, 1.110, -2.520), (q, 0, 0), 0.020, h=0.022)
        # gergi krankının ayağı (dökme gövde, cıvatalı)
        prism(g, [(-2.30, 0.500), (ZR - 0.105, 0.545), (ZR - 0.105, 0.735), (ZR - 0.030, 0.790), (-2.30, 0.790)], s * 0.655, s * 0.845, 'zy', bev=0.012)
        cylp(g, (s * 0.560, 0.640, ZR - 0.060), (s * 0.900, 0.640, ZR - 0.060), 0.062, None, PAINT, n=16)
        cylp(g, (s * 0.86, 0.640, ZR - 0.060), (s * 0.90, IDY, zi), 0.045, None, PAINT, n=12)
        with g.lvl(1):
            cylp(g, (s * 0.535, 0.640, ZR - 0.060), (s * 0.565, 0.640, ZR - 0.060), 0.050, None, PAINT, n=16)
            nut(g, (s * 0.536, 0.640, ZR - 0.060), (-s, 0, 0), 0.060, h=0.020, lvl=1)
        with g.lvl(2):
            for (x, y) in ((0.675, 0.760), (0.825, 0.760), (0.675, 0.530), (0.825, 0.530)):
                nut(g, (s * x, y, ZR - (0.045 if y > 0.7 else 0.093)), (0, 0.45 if y > 0.7 else -0.1, -1), 0.026, h=0.016)
        # çeki halkası
        with g.lvl(1):
            for q in (-1, 1):
                boxr(g, s * 0.455 + q * 0.030 - 0.010, s * 0.455 + q * 0.030 + 0.010, 0.500, 0.620, ZR - 0.090, ZR - 0.010, bev=0.006)
        shackle(g, (s * 0.455, 0.560, ZR - 0.062), (0, 0, -1), s, r=0.013)
        # bidon rafı ve bidon
        open_box(g, *sorted((s * 0.690, s * 1.195)), 1.270, 1.335, -2.895, -2.700, 0.006)
        with g.lvl(1):
            for x in (0.78, 1.10):
                q, m = H.back(s * x, 1.40)
                prism(g, [(-2.70, 1.262), (q.z + 0.02, 1.262), (q.z + 0.02, 1.385), (-2.70, 1.335)], s * x - 0.006, s * x + 0.006, 'zy')
        jerrycan(g, (s * 0.930, 1.278 + 0.1675, -2.798), s)
        # kaldırma gözü
        a, _ = H.near((s * 1.075, 1.74, -2.080))
        b, n = H.near((s * 1.075, 1.72, -2.240))
        hoop(g, a, b, (0, 1, 0), 0.110, 0.0165)
        with g.lvl(1):
            for q in (a, b):
                q2, m = H.near(q)
                lathe(g, tuple(q2), tuple(m), [(0.036, -0.004), (0.027, 0.011), (0.017, 0.024)], None, PAINT, n=10)
        dome(g, H, s)
        taillight(g, H, s)
    # çeki kancası (pintle): cıvatalı levha, kaburgalı tambur, çatal ve kanca
    boxr(g, -0.140, 0.140, 0.420, 0.605, ZR - 0.056, ZR - 0.024, bev=0.008)
    lathe(g, (0, 0.515, ZR), (0, 0, -1), [(0.080, 0.050), (0.074, 0.070), (0.072, 0.150), (0.066, 0.165), (0.0, 0.168)], None, PAINT, n=20)
    with g.lvl(1):
        for q in (-1, 1):
            prism(g, [(ZR - 0.150, 0.558), (ZR - 0.150, 0.468), (ZR - 0.235, 0.452), (ZR - 0.268, 0.474), (ZR - 0.268, 0.540), (ZR - 0.235, 0.562)], q * 0.040 - 0.010, q * 0.040 + 0.010, 'zy', bev=0.005)
            # levhayla tambur arasındaki kaburgalar
            hexa(g, [(q * 0.066, 0.505, ZR - 0.054), (q * 0.066, 0.527, ZR - 0.054), (q * 0.132, 0.527, ZR - 0.054), (q * 0.132, 0.505, ZR - 0.054),
                     (q * 0.060, 0.509, ZR - 0.125), (q * 0.060, 0.523, ZR - 0.125), (q * 0.074, 0.523, ZR - 0.125), (q * 0.074, 0.509, ZR - 0.125)])
        pts = [Vector((0, 0.500, ZR - 0.165))]
        for k in range(8):
            a = rad(-170 + k * 38)
            pts.append(Vector((0, 0.452 + 0.040 * math.sin(a), ZR - 0.236 + 0.042 * math.cos(a))))
        tube(g, pts, 0.019, STEEL_C, STEEL, n=8)
        cyl(g, (0, 0.540, ZR - 0.226), 0.014, 0.118, 'x', STEEL_C, STEEL, n=10)
        for (x, y) in ((-0.112, 0.448), (0.112, 0.448), (-0.112, 0.578), (0.112, 0.578)):
            nut(g, (x, y, ZR - 0.056), (0, 0, -1), 0.038, h=0.022, lvl=1)


def dome(g, H, s):
    """Arka köşedeki zırhlı muhafaza: yuvarlak köşeli, arkası ve yanları kapalı, önü ince tel ızgaralı döküm kutu; dibinde dudak,
    tepesinde cıvata."""
    p, n = H.top(s * 1.010, -2.395)
    M = basis(p, (n * 0.45 + Vector((0, 0.55, 0))).normalized(), (0, 0, 1))
    a, b0, b1 = 0.128, 0.122, 0.070                    # yarı en, arka ve ön derinlik

    def ring(ins, h, rc):
        P = [(a - ins, b1)]
        w, d = a - ins, b0 - ins
        for k in range(6):
            t = math.pi / 2 * k / 5
            P.append((w - rc + rc * math.cos(t), -d + rc - rc * math.sin(t)))
        return [Vector((x, y, h)) for (x, y) in P] + [Vector((-x, y, h)) for (x, y) in P[::-1]]

    rows = [ring(-0.012, -0.040, 0.075), ring(-0.012, 0.004, 0.075), ring(-0.004, 0.010, 0.072), ring(0.0, 0.014, 0.070), ring(0.004, 0.062, 0.068), ring(0.012, 0.088, 0.062),
            ring(0.028, 0.107, 0.052), ring(0.052, 0.117, 0.040)]
    with g.at(M):
        surf(g, rows, None, PAINT, out=lambda c: Vector((c.x, c.y - 0.02, c.z)))
        # tepe
        quad(g, rows[-1], (0, 0, 1))
        # ön yüz: çerçeve ve koyu tel ızgara
        face = [rows[1][0]] + [r[0] for r in rows[2:]] + [r[-1] for r in rows[:1:-1]] + [rows[1][-1]]
        quad(g, face, (0, 1, 0))
        c = Vector((0, b1 + 0.0015, 0.050))
        quad(g, [Vector((q.x * 0.84, b1 + 0.0015, 0.050 + (q.z - 0.050) * 0.80)) for q in face], (0, 1, 0), 0x24241E, PAINT, pat=P_PERF, lvl=1)
        nut(g, (0, -0.040, 0.117), (0, 0, 1), 0.026, h=0.009, n=10, lvl=1)


def taillight(g, H, s):
    """Arka lamba: silindir gövde, kırmızı ve karartma camı; üstünde yassı demir kemer koruma."""
    p, n = H.near((s * 1.130, 1.58, -2.60))
    c = Vector((s * 1.118, 1.632, -2.640))
    lathe(g, tuple(c), (0, 0, -1), [(0.0, -0.050), (0.030, -0.046), (0.044, -0.020), (0.047, 0.018), (0.052, 0.020), (0.052, 0.034), (0.046, 0.036), (0.0, 0.036)], None, PAINT, n=16)
    with g.lvl(1):
        P = [(0.036 * math.cos(a), 0.008 + 0.026 * math.sin(a)) for a in [math.pi * k / 8 for k in range(9)]]
        quad(g, [(c.x + a, c.y + b, c.z - 0.0372) for (a, b) in P], (0, 0, -1), 0x7A1C16, GLASS)
        quad(g, [(c.x + a, c.y + b, c.z - 0.0372) for (a, b) in ((-0.026, -0.020), (0.026, -0.020), (0.026, -0.010), (-0.026, -0.010))], (0, 0, -1), 0x2A0E0C, GLASS)
        cylp(g, p - n * 0.01, c + Vector((0, -0.02, 0.02)), 0.020, None, PAINT, n=8)
        a, _ = H.near((s * 1.000, 1.66, -2.560))
        b, _ = H.near((s * 1.262, 1.42, -2.585))
        pts = catmull([a - Vector((0, 0.01, 0)), a + Vector((0, 0.060, -0.045)), Vector((s * 1.062, 1.7285, -2.688)), Vector((s * 1.158, 1.7355, -2.700)),
                       Vector((s * 1.232, 1.680, -2.690)), Vector((s * 1.262, 1.560, -2.655)), b + Vector((s * 0.004, 0.010, -0.010))], 3)
        sweep(g, pts, [(-0.013, -0.003), (0.013, -0.003), (0.013, 0.003), (-0.013, 0.003)], up=(s * 0.25, 0.2, -1))


# ================================================================ TAKIMLAR, HALAT
def along(H, a, b, lift=0.0, up=None):
    """Yüzey boyunca doğru parçası: a, b (x, z) üstten bakışta. Yerel x a→b, z dışa; (dönüşüm, boy)."""
    pa, na = H.top(*a)
    pb, nb = H.top(*b)
    n = (na + nb).normalized()
    pm, _ = H.top((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    u = (pb - pa).normalized()
    n = (n - u * n.dot(u)).normalized()
    # dışbükey yüzeyde ortası gömülmesin
    sag = max(0.0, (pm - (pa + pb) / 2).dot(n))
    M = Matrix.Identity(4)
    y = n.cross(u)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = u[i], y[i], n[i]
    return Tr(*(pa + n * (lift + sag))) @ M, (pb - pa).length


def clamp(g, x, w=0.050, h=0.034, lvl=1, strap=True):
    """Takım kelepçesi (along çerçevesinde): ayak ve üstünden geçen bant."""
    with g.lvl(lvl):
        for q in (-1, 1):
            box(g, (x, q * w / 2, h * 0.30), (0.022, 0.010, h * 1.1), bev=0.0)
        sweep(g, [(x, -w / 2 - 0.004, h * 0.86), (x, 0, h * 1.02), (x, w / 2 + 0.004, h * 0.86)], [(-0.011, -0.002), (0.011, -0.002), (0.011, 0.002), (-0.011, 0.002)], up=(0, 0, 1))
        cyl(g, (x, w / 2 + 0.012, h * 0.60), 0.006, 0.030, 'x', STEEL_C, STEEL, n=6, lvl=2)


def shovel(g, H):
    """Solda, omuzda: küreğin sapı önde, ağzı arkada."""
    M, L = along(H, (1.135, -1.150), (1.135, -2.115), 0.020)
    with g.at(M):
        # D kulp
        tube(g, [(0.105, 0, 0), (0.060, 0.050, 0.002), (0.0, 0.058, 0.002)], 0.010, None, STEEL, n=7)
        tube(g, [(0.105, 0, 0), (0.060, -0.050, 0.002), (0.0, -0.058, 0.002)], 0.010, None, STEEL, n=7)
        cylp(g, (0.0, -0.066, 0.002), (0.0, 0.066, 0.002), 0.013, WOOD_C, WOOD, n=8)
        cylp(g, (0.100, 0, 0), (0.600, 0, 0), 0.0165, WOOD_C, WOOD, n=10)
        cylp(g, (0.560, 0, 0), (0.700, 0, 0), 0.020, D, STEEL, n=10, r2=0.017)
        rows = []
        for i in range(6):
            t = i / 5
            hw = (0.092, 0.100, 0.100, 0.094, 0.070, 0.014)[i]
            rows.append([(0.685 + 0.290 * t, -hw + 2 * hw * j / 6, 0.004 + 0.026 * (1 - ((j - 3) / 3) ** 2) * (1 - 0.75 * t)) for j in range(7)])
        surf(g, rows, D, STEEL, out=(0, 0, 1))
        surf(g, [[(p[0], p[1], p[2] - 0.004) for p in r] for r in rows], D, STEEL, out=(0, 0, -1), lvl=1)
        clamp(g, 0.360, 0.056, 0.036)
        with g.lvl(1):
            sweep(g, [(0.800, -0.118, 0.0), (0.800, -0.110, 0.030), (0.800, 0.0, 0.050), (0.800, 0.110, 0.030), (0.800, 0.118, 0.0)],
                  [(-0.020, -0.002), (0.020, -0.002), (0.020, 0.002), (-0.020, 0.002)], up=(0, 0, 1))


def right_tools(g, H):
    """Sağda arka omuzda: uzun levye, kazma sapı, kazma başı, balta."""
    # levye
    M, L = along(H, (-1.215, -1.150), (-1.215, -2.330), 0.018)
    with g.at(M):
        cylp(g, (0.0, 0, 0), (L - 0.06, 0, 0), 0.0135, D, STEEL, n=8)
        cylp(g, (L - 0.06, 0, 0), (L + 0.02, 0, 0.004), 0.0135, D, STEEL, n=8, r2=0.006)
        for x in (0.050, 0.48, L - 0.10):
            clamp(g, x, 0.044, 0.030)
    # kazma sapı (kalın ucu arkada)
    M, L = along(H, (-1.130, -1.290), (-1.130, -2.100), 0.022)
    with g.at(M):
        pts = [(0, 0, 0), (0.10, 0, 0), (0.45, 0, 0), (0.70, 0, 0), (L, 0, 0.002)]
        sc = [0.80, 0.86, 0.90, 1.05, 1.45]
        E = [(0.019 * math.cos(2 * math.pi * k / 10), 0.014 * math.sin(2 * math.pi * k / 10)) for k in range(10)]
        sweep(g, pts, E, WOOD_C, WOOD, up=(0, 0, 1), scale=sc)
        clamp(g, 0.330, 0.054, 0.036)
        with g.lvl(1):
            box(g, (L - 0.018, 0, 0.0), (0.030, 0.075, 0.046), bev=0.005)
    # kazma başı (kısa, iki uçlu)
    M, L = along(H, (-1.015, -1.560), (-1.015, -2.060), 0.020)
    with g.at(M):
        lathe(g, (0.225, 0, 0.012), 'z', [(0.040, -0.026), (0.040, 0.026), (0.026, 0.026), (0.026, -0.026)], D, STEEL, n=14, closed=True)
        hexa(g, [(0.195, -0.016, -0.010), (0.195, 0.016, -0.010), (0.195, 0.016, 0.026), (0.195, -0.016, 0.026), (0.0, -0.005, -0.006), (0.0, 0.005, -0.006), (0.0, 0.005, 0.004), (0.0, -0.005, 0.004)], D, STEEL)
        hexa(g, [(0.255, -0.018, -0.008), (0.255, 0.018, -0.008), (0.255, 0.018, 0.024), (0.255, -0.018, 0.024), (0.470, -0.045, -0.008), (0.470, 0.045, -0.008), (0.470, 0.045, 0.000), (0.470, -0.045, 0.000)], D, STEEL)
        with g.lvl(1):
            box(g, (0.440, 0, 0.004), (0.046, 0.120, 0.026), bev=0.005)
            box(g, (0.060, 0, 0.002), (0.030, 0.060, 0.026), bev=0.005)
    # balta
    M, L = along(H, (-0.925, -1.440), (-0.925, -2.200), 0.020)
    with g.at(M):
        E = [(0.018 * math.cos(2 * math.pi * k / 8), 0.011 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
        pts = catmull([(0.0, 0.020, 0), (0.05, 0.012, 0), (0.20, 0.0, 0), (0.45, -0.006, 0), (0.66, 0.0, 0), (L, 0.0, 0)], 3)
        sweep(g, pts, E, WOOD_C, WOOD, up=(0, 0, 1), scale=[1.25 if i < 2 else 1.0 for i in range(len(pts))])
        P = [(L - 0.082, -0.034), (L - 0.006, -0.034), (L - 0.004, 0.030), (L + 0.018, 0.120), (L - 0.110, 0.120), (L - 0.080, 0.030)]
        prism(g, P, -0.015, 0.017, 'xy', D, STEEL, bev=0.005)
        clamp(g, 0.360, 0.052, 0.030)
        with g.lvl(1):
            box(g, (L - 0.045, 0.080, 0.004), (0.150, 0.036, 0.046), bev=0.005)


def extinguisher(g, H):
    """Sağda, kulenin altında: metil bromürlü yangın söndürücü, sacdan beşik."""
    p, n = H.near((-1.165, 1.86, -0.190))
    u = Vector((0, 0, 1))
    n2 = (n - u * n.dot(u)).normalized()
    M = Matrix.Identity(4)
    y = n2.cross(u)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = u[i], y[i], n2[i]
    with g.at(Tr(*p) @ M):
        # beşik: alt sac, önde üçgen koruma
        box(g, (0.0, 0.0, 0.010), (0.360, 0.075, 0.008), bev=0.0)
        with g.lvl(1):
            with g.at(YZ):
                prism(g, [(-0.045, 0.006), (0.045, 0.006), (0.030, 0.090), (-0.030, 0.090)], 0.176, 0.184, 'zy')
            for x in (-0.095, 0.070):
                lathe(g, (x, 0, 0.055), 'x', [(0.0435, -0.013), (0.0435, 0.013), (0.040, 0.013), (0.040, -0.013)], None, PAINT, n=16, closed=True)
                box(g, (x, 0, 0.014), (0.026, 0.050, 0.014), bev=0.0)
                cylp(g, (x, 0.030, 0.090), (x, 0.052, 0.094), 0.006, STEEL_C, STEEL, n=6, lvl=2)
        lathe(g, (0, 0, 0.055), 'x', [(0.0, -0.165), (0.022, -0.163), (0.036, -0.150), (0.040, -0.130), (0.040, 0.095), (0.032, 0.115), (0.016, 0.124), (0.016, 0.140), (0.0, 0.140)],
              0x2C2D2A, BLACK, n=16)
        with g.lvl(1):
            lathe(g, (0, 0, 0.055), 'x', [(0.0408, -0.030), (0.0408, 0.020)], 0xB9B49C, PAINT, n=16)
            box(g, (0.150, 0, 0.066), (0.050, 0.024, 0.020), D, STEEL, bev=0.0045)
            cylp(g, (0.150, 0, 0.060), (0.080, -0.044, 0.105), 0.010, D, STEEL, n=8, r2=0.016)
            cylp(g, (0.172, 0, 0.080), (0.060, 0, 0.112), 0.006, STEEL_C, STEEL, n=6)


def tow_cable(g, H):
    """Solda: ön çeki halkasından ön levhanın sol köşesine, omuz boyunca arka güverteye; iki ucunda göz."""
    r = 0.0145
    P = [Vector((0.470, 0.700, 2.800)), Vector((0.505, 0.860, 2.805)), Vector((0.530, 1.020, 2.690)), Vector((0.560, 1.170, 2.480)), Vector((0.600, 1.310, 2.255))]
    for q in ((0.665, 1.45, 2.02), (0.760, 1.60, 1.86), (0.880, 1.74, 1.68), (1.010, 1.84, 1.45), (1.095, 1.87, 1.15), (1.135, 1.90, 0.80), (1.150, 1.90, 0.40),
              (1.150, 1.90, 0.00), (1.140, 1.88, -0.40), (1.115, 1.86, -0.80), (1.070, 1.82, -1.20), (1.000, 1.78, -1.60), (0.915, 1.73, -2.00), (0.862, 1.70, -2.260)):
        p, n = H.near(q)
        P.append(p + n * (r + 0.001))
    C = catmull(P, 4)
    global CABLE
    CABLE = [tuple(q) for q in C]          # boya kancası halatın burgusunu buradan çizer
    for i in range(0, len(C) - 1, 8):      # parça parça: tek uzun ada dokuda çok yer boşa harcıyor
        j = min(i + 8, len(C) - 1)
        if len(C) - 1 - j < 3:
            j = len(C) - 1
        tube(g, C[i:j + 1], r, ROPE_C, STEEL, n=8, caps=False)
        if j == len(C) - 1:
            break
    with g.lvl(1):
        # uç yüksüğü ve göz (arka)
        a, b = C[-1], C[-1] - (C[-2] - C[-1]).normalized() * 0.11
        q, n = H.near((0.845, 1.68, -2.40))
        cylp(g, a - (b - a) * 0.3, q + n * 0.020, 0.021, D, STEEL, n=10)
        M = basis(q + n * 0.022 + Vector((-0.004, -0.004, -0.060)), n, (0, 0, 1))
        with g.at(M):
            pts = [(0.036 * math.cos(2 * math.pi * k / 14), 0.058 * math.sin(2 * math.pi * k / 14), 0) for k in range(15)]
            tube(g, [Vector(t) for t in pts], 0.013, D, STEEL, n=7, caps=False)
        # ön yüksük: halkaya geçen göz
        c = Vector((0.470, 0.640, 2.800))
        cylp(g, C[3], P[0] + Vector((0, -0.012, 0)), 0.0205, 0x6E6A60, STEEL, n=10)
        Dc = dif_cast()
        t = (C[9] - C[7]).normalized()
        q, n = Dc.near(C[8])
        M = Matrix.Identity(4)
        y = n.cross(t).normalized()
        n = t.cross(y).normalized()
        for k in range(3):
            M[k][0], M[k][1], M[k][2] = t[k], y[k], n[k]
        with g.at(Tr(*q) @ M):
            clamp(g, 0.0, 0.052, (C[8] - q).length + 0.016)
            for u in (-1, 1):
                nut(g, (0, u * 0.040, 0.0), (0, 0, 1), 0.022, h=0.016)
        pts = [c + Vector((0.030 * math.sin(2 * math.pi * k / 12), 0.045 * math.cos(2 * math.pi * k / 12) + 0.006, 0)) for k in range(13)]
        tube(g, pts, 0.012, D, STEEL, n=7, caps=False)
        # kelepçeler
        for z in (1.45, 0.62, -0.40, -1.35, -2.20):
            i = min(range(len(C)), key=lambda k: abs(C[k].z - z) + (0 if k > 14 else 9))
            p, n = H.near(C[i])
            t = (C[min(i + 1, len(C) - 1)] - C[i - 1]).normalized()
            M = Matrix.Identity(4)
            y = n.cross(t).normalized()
            for k in range(3):
                M[k][0], M[k][1], M[k][2] = t[k], y[k], n[k]
            with g.at(Tr(*p) @ M):
                clamp(g, 0.0, 0.040, 0.030)


def stowage(g):
    H = hull_cast()
    tow_cable(g, H)
    shovel(g, H)
    right_tools(g, H)
    extinguisher(g, H)


def grizzly(g):
    """Bütün gövde (base parçası içinde çağrılır)."""
    zi = running_gear(g)
    lower_hull(g)
    differential(g)
    skirts(g)
    front(g)
    deck(g)
    rear(g, zi)
    stowage(g)
