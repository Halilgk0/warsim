# Noel Baba'nın kızağı (2026-12-19, yalnız yerel; yılbaşı sürprizi): kızak, Noel Baba, sekiz uçan geyik, koşum, dizginler,
# hediye çuvalı. Oyunda kimsenin tarafında olmayan bir uçak gibi gece gökte uçar (render/santa.ts, sim/santa.ts).
#   blender --background --factory-startup --python tools/blender/noel.py -- <çıktı klasörü> [--onizleme]
# Yöntem personel.py gibi: köşe rengi, ortam gölgesi Cycles'ta köşelere pişer, tek iskelet (kızak, Noel Baba, geyik başına
# 16 kemik), animasyonlar NLA izleri. Geyik gövdesi kesitli süpürme (kuyruktan buruna elips kesitler), bacaklar ve boynuzlar
# süpürülmüş borular; ağırlıklar kemik doğrularına uzaklıktan (parça başına aday kemiklerle: iç içe parçalarda otomatik ağırlık
# bozuluyordu). Üç ağ: 'noel' (boyalı), 'noel_altin' (altın süsler, parlak), 'noel_isik' (fenerler ve öndeki geyiğin burnu,
# ışıklı); uzak görünüş 'noel-lod', 'noel_altin-lod'.
# Animasyonlar: 'ucus' (1 sn döngü: geyikler havada dörtnala, her biri kendi evresinde; kızak hafifçe sallanır), 'el' (4 sn:
# Noel Baba sol eliyle el sallar, başını çevirir). Oyunda ikisi birlikte oynar ('el' yalnız sol kol ve baş kemikleri).
# Oyun ekseni: x yan (+x sol), y yukarı, z ileri. Blender (X, Y, Z) = (x, -z, y). Model merkezi kafilenin ortası.
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0])
PREVIEW = '--onizleme' in ARGS
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h):
    return tuple(lin(((h >> s) & 255) / 255) for s in (16, 8, 0))


def P(x, y, z):
    return Vector((x, -z, y))


def G(v):
    return (v.x, v.z, -v.y)


def ctx_obj(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def obj_from(b, name, smooth=True):
    m = bpy.data.meshes.new(name)
    b.to_mesh(m)
    b.free()
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = smooth
    return o


def bevel(o, w, seg=2, ang=40):
    bv = o.modifiers.new('bev', 'BEVEL')
    bv.width = w
    bv.segments = seg
    bv.limit_method = 'ANGLE'
    bv.angle_limit = math.radians(ang)
    apply_mods(o)
    return o


# ---------------------------------------------------------------- renkler
# Kızak: kırmızı cila, iç koyu, kadife koltuk (koyu yeşil), ahşap taban; altın süsler ayrı ağda
LACQ, LACQ_D, LACQ_IN, VELVET, VELVET_D, FLOOR = 0xB3121B, 0x8A0D14, 0x5C0A10, 0x1E5B3B, 0x17472E, 0x6B4A2E
GOLD, GOLD_D, BRASS = 0xE3B43F, 0xB98A2A, 0xD7A33A
# Noel Baba: kırmızı giysi, beyaz kürk, siyah kemer ve çizme, beyaz eldiven, ten, yanak, beyaz sakal
SUIT, SUIT_D, FUR, FUR_D, BELT, BOOT, GLOVE = 0xC7161D, 0xA01118, 0xF4F1EA, 0xDDD6CA, 0x1F1A18, 0x1B1614, 0xF1ECE2
SKIN, CHEEK, NOSE, EYE, BEARD, BEARD_D = 0xE9B79C, 0xDE7E70, 0xE08C7C, 0x241E1C, 0xF6F3EE, 0xD9D2C6
# Geyik: kahve gövde, koyu sırt, açık karın, krem boyun yelesi ve sağrı, koyu bacak, tırnak; boynuz dipte koyu, uçta açık
DEER, DEER_D, DEER_L, RUFF, RUMP, LEG, HOOF = 0x7C5739, 0x5E412A, 0xA8875F, 0xDCCFB4, 0xE4D9C3, 0x4C3626, 0x2A221C
MUZZLE, DNOSE, EAR_IN, ANT0, ANT1 = 0x5A4434, 0x1C1816, 0xB58E6C, 0x5A4330, 0xC4A983
# Koşum: kırmızı deri, yeşil eyer, ip
HARN, HARN_D, PAD, REIN = 0xA3161E, 0x7E1017, 0x1F5A3A, 0x5E1A16
# Çuval ve hediyeler
SACK, SACK_D, ROPE = 0x8E6C45, 0x6E5234, 0xC9AE7E
PAPERS = [(0xC8141E, 0xF0C445), (0x1F7A3A, 0xF0C445), (0xE0A82A, 0xC8141E), (0x2A5BD7, 0xF4F1EA), (0xF4F1EA, 0xC8141E),
          (0x7A2BB0, 0xF0C445), (0x1F7A3A, 0xC8141E), (0xC8141E, 0xF4F1EA)]
# Işıklı: fener camı (sıcak), burun (kırmızı)
LAMP, RED_NOSE = 0xFFC86A, 0xFF2A1E

MAIN, GOLDS, GLOWS = [], [], []   # parçalar: (nesne) — ağırlıkları parçada


def paint(o, col):
    """Köşe rengi (köşe başına): col sabit onaltılı ya da konumdan (oyun ekseni) renk veren işlev."""
    m = o.data
    ca = m.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    cache = {}
    for poly in m.polygons:
        for li in poly.loop_indices:
            vi = m.loops[li].vertex_index
            c = cache.get(vi)
            if c is None:
                h = col(G(m.vertices[vi].co), vi) if callable(col) else col
                c = cache[vi] = hexcol(h) if isinstance(h, int) else h
            ca.data[li].color = (c[0], c[1], c[2], 1.0)
    return o


def lerpc(a, b, t):
    ca, cb = hexcol(a), hexcol(b)
    t = max(0.0, min(1.0, t))
    return tuple(ca[i] + (cb[i] - ca[i]) * t for i in range(3))


def mulc(h, k):
    c = hexcol(h) if isinstance(h, int) else h
    return tuple(min(1.0, x * k) for x in c)


# ---------------------------------------------------------------- geometri yardımcıları (oyun ekseninde)
def V3(p):
    return Vector(p)


def catmull(ctrl, n=5, closed=False):
    """Catmull-Rom: kontrol noktalarından yumuşak eğri (Vector listesi; her parça n nokta)."""
    C = [Vector(c) for c in ctrl]
    m = len(C)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        if closed:
            p0, p1, p2, p3 = C[(i - 1) % m], C[i], C[(i + 1) % m], C[(i + 2) % m]
        else:
            p0 = C[i - 1] if i > 0 else C[i] * 2 - C[i + 1]
            p1, p2 = C[i], C[i + 1]
            p3 = C[i + 2] if i + 2 < m else C[i + 1] * 2 - C[i]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(C[-1])
    return out


def frames(V, lateral=None):
    """Eğri boyunca çerçeve (T, N, B): lateral verilirse B sabit yan eksen (sagital düzlemdeki eğri), yoksa paralel taşıma."""
    n = len(V)
    T = []
    for i in range(n):
        t = (V[min(i + 1, n - 1)] - V[max(i - 1, 0)])
        T.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
    if lateral is not None:
        L = Vector(lateral).normalized()
        out = []
        for t in T:
            b = (L - t * L.dot(t))
            b = b.normalized() if b.length > 1e-6 else Vector((1, 0, 0))
            out.append((t, t.cross(b).normalized() * -1, b))
        return out
    up = Vector((0, 1, 0)) if abs(T[0].y) < 0.9 else Vector((1, 0, 0))
    N = [T[0].cross(up).normalized()]
    for i in range(1, n):
        ax = T[i - 1].cross(T[i])
        if ax.length < 1e-7:
            N.append(N[-1].copy())
        else:
            ang = math.acos(max(-1.0, min(1.0, T[i - 1].dot(T[i]))))
            N.append((Matrix.Rotation(ang, 3, ax.normalized()) @ N[-1]).normalized())
    return [(T[i], N[i], T[i].cross(N[i]).normalized()) for i in range(n)]


def sweep(pts, radius, seg=8, name='boru', caps=True, lateral=None, ell=None, lump=0.0, seed=0, phase=0.0):
    """Boru: pts (oyun ekseni) boyunca daire ya da elips kesit. radius: sayı ya da t (0..1) → yarıçap. ell: t → (yan, dik)
    yarı eksenler (lateral ile: yan = lateral ekseni). lump: yüzey pürüzü (m)."""
    V = [Vector(p) for p in pts]
    F = frames(V, lateral)
    n = len(V)
    L = [0.0]
    for i in range(1, n):
        L.append(L[-1] + (V[i] - V[i - 1]).length)
    tot = max(L[-1], 1e-9)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = L[i] / tot
        T, N, B = F[i]
        if ell:
            a, b = ell(t)
        else:
            r = radius(t) if callable(radius) else radius
            a = b = r
        ring = []
        for j in range(seg):
            th = 2 * math.pi * j / seg + phase
            k = 1.0
            if lump:
                k += lump * (math.sin(3 * th + ph[0] + 9 * t) * 0.5 + math.sin(5 * th + ph[1] + 17 * t) * 0.35 + math.sin(7 * th + ph[2] - 23 * t) * 0.2)
            p = V[i] + (B * math.cos(th) * a + N * math.sin(th) * b) * k
            ring.append(bm.verts.new(P(p.x, p.y, p.z)))
        rings.append(ring)
    for i in range(n - 1):
        for j in range(seg):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % seg], rings[i + 1][(j + 1) % seg], rings[i + 1][j]))
    if caps:
        # Uçlar: tek köşeye toplanan yelpaze (yumuşak gölgede düz kapaktan iyi)
        for ring, end, sgn in ((rings[0], V[0] - F[0][0] * 0.0, -1), (rings[-1], V[-1], 1)):
            c = bm.verts.new(P(end.x, end.y, end.z))
            for j in range(seg):
                a, b2 = ring[j], ring[(j + 1) % seg]
                bm.faces.new((a, b2, c) if sgn > 0 else (b2, a, c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def ellipsoid(c, rad, u=14, v=10, rot=None, name='e', lump=0.0, seed=0):
    b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=1.0)
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    for vv in b.verts:
        x, y, z = vv.co.x, vv.co.z, -vv.co.y
        k = 1.0
        if lump:
            k += lump * (math.sin(4 * x + ph[0]) * math.sin(5 * y + ph[1]) + 0.6 * math.sin(7 * z + ph[2] + 3 * x) + 0.4 * math.sin(11 * y + ph[3] - 5 * z))
        g = Vector((x * rad[0] * k, y * rad[1] * k, z * rad[2] * k))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    return obj_from(b, name)


def torus(c, axis, R, r, seg=20, tseg=8, name='t', sx=1.0, sz=1.0, flat=1.0):
    """Simit: merkez c, ekseni axis (oyun ekseni), büyük yarıçap R (sx, sz ile elips), kesit r (flat: eksen yönünde basık)."""
    ax = Vector(axis).normalized()
    u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u).normalized()
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        d = u * math.cos(th) * R * sx + w * math.sin(th) * R * sz
        dn = d.normalized()
        row = []
        for j in range(tseg):
            ph = 2 * math.pi * j / tseg
            p = Vector(c) + d + dn * (r * math.cos(ph)) + ax * (r * math.sin(ph) * flat)
            row.append(bm.verts.new(P(p.x, p.y, p.z)))
        rows.append(row)
    for i in range(seg):
        for j in range(tseg):
            bm.faces.new((rows[i][j], rows[(i + 1) % seg][j], rows[(i + 1) % seg][(j + 1) % tseg], rows[i][(j + 1) % tseg]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def box(c, size, name='kutu', rot=None, bev=0.0, seg=2):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    for vv in b.verts:
        g = Vector((vv.co.x * size[0], vv.co.z * size[1], -vv.co.y * size[2]))
        if rot:
            g = rot @ g
        vv.co = P(c[0] + g.x, c[1] + g.y, c[2] + g.z)
    o = obj_from(b, name, smooth=False)
    if bev:
        bevel(o, bev, seg, 30)
    return o


def lathe(prof, c, seg=16, rot=None, name='torna', bend=None):
    """Dönel: prof [(yarıçap, yükseklik)] alttan üste (yerel y ekseni); bend(h) → (dx, dz) eğme. Uçlar kapalı (yarıçap 0)."""
    bm = bmesh.new()
    rows = []
    for (r, h) in prof:
        row = []
        dx, dz = bend(h) if bend else (0.0, 0.0)
        for i in range(seg):
            th = 2 * math.pi * i / seg
            g = Vector((math.sin(th) * r + dx, h, math.cos(th) * r + dz))
            if rot:
                g = rot @ g
            row.append(bm.verts.new(P(c[0] + g.x, c[1] + g.y, c[2] + g.z)))
        rows.append(row)
    for k in range(len(rows) - 1):
        for i in range(seg):
            bm.faces.new((rows[k][i], rows[k][(i + 1) % seg], rows[k + 1][(i + 1) % seg], rows[k + 1][i]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name)


def prism_zy(prof, x0, x1, name='levha'):
    """(z, y) çokgeninin x0..x1 arasında kalınlaştırılmışı (kızak yan levhası)."""
    bm = bmesh.new()
    A = [bm.verts.new(P(x0, y, z)) for (z, y) in prof]
    B = [bm.verts.new(P(x1, y, z)) for (z, y) in prof]
    fa = bm.faces.new(A)
    fb = bm.faces.new(list(reversed(B)))
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[fa, fb])
    return obj_from(bm, name, smooth=False)


def xstrip(curve, x0, x1, thick, inner, name='kapak'):
    """(z, y) eğrisi boyunca x0..x1 genişliğinde, thick kalınlığında kavisli levha. inner (z, y): levhanın içe kalınlaştığı
    yönü bulmak için iç taraftaki bir nokta (kızağın ortası)."""
    C = [Vector(p) for p in curve]
    n = len(C)
    ci = Vector(inner)
    off = []
    for i in range(n):
        t = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]
        nr = Vector((-t.y, t.x)).normalized()
        if nr.dot(ci - C[i]) < 0:
            nr = -nr
        off.append(C[i] + nr * thick)
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a, b = C[i], off[i]
        rings.append([bm.verts.new(P(x0, a.y, a.x)), bm.verts.new(P(x1, a.y, a.x)), bm.verts.new(P(x1, b.y, b.x)),
                      bm.verts.new(P(x0, b.y, b.x))])
    for i in range(n - 1):
        for j in range(4):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % 4], rings[i + 1][(j + 1) % 4], rings[i + 1][j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name, smooth=True)


def spiral(c, u, v, r0, turns, k, n=40):
    """Düzlemde sarmal (u, v birim eksenler): r = r0·e^(−kθ)."""
    out = []
    for i in range(n + 1):
        th = turns * 2 * math.pi * i / n
        r = r0 * math.exp(-k * th)
        out.append(Vector(c) + Vector(u) * (math.cos(th) * r) + Vector(v) * (math.sin(th) * r))
    return out


def rot_y(a):
    return Matrix.Rotation(a, 3, 'Y')


def rot_x(a):
    return Matrix.Rotation(a, 3, 'X')


def rot_z(a):
    return Matrix.Rotation(a, 3, 'Z')


def star(c, R, depth, normal, name='yildiz'):
    """Beş köşeli kabarık yıldız: normal yönüne bakar."""
    nrm = Vector(normal).normalized()
    u = nrm.cross(Vector((0, 1, 0)) if abs(nrm.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = nrm.cross(u).normalized()
    bm = bmesh.new()
    cv = Vector(c)
    ring = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else R * 0.42
        p = cv + (w * math.sin(a) + u * math.cos(a)) * rr
        ring.append(bm.verts.new(P(p.x, p.y, p.z)))
    f = cv + nrm * depth
    bk = cv - nrm * depth * 0.5
    tf = bm.verts.new(P(f.x, f.y, f.z))
    tb = bm.verts.new(P(bk.x, bk.y, bk.z))
    for i in range(10):
        a, b = ring[i], ring[(i + 1) % 10]
        bm.faces.new((a, b, tf))
        bm.faces.new((b, a, tb))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from(bm, name, smooth=False)


# ---------------------------------------------------------------- kafilenin yerleşimi (oyun ekseni, model merkezi 0)
SLEIGH = Vector((0.0, -1.05, -5.3))            # kızağın yerel başlangıcı: kızak altı (paten tabanı) ortası
PAIR_Z = [-1.7, 0.85, 3.4, 5.95]                # geyik çiftlerinin merkezi (0: kızağa en yakın)
PAIR_Y = [-0.95 + 0.18 * k for k in range(4)]   # geyiğin "yer" düzlemi (toynak altı)
PAIR_X = 0.55
DEERS = []                                      # (sıra, x, y, z, ölçek, ton)
rng = random.Random(1225)
for k in range(4):
    for s in (1, -1):
        i = len(DEERS)
        DEERS.append((i, s * PAIR_X + rng.uniform(-0.03, 0.03), PAIR_Y[k] + rng.uniform(-0.04, 0.04), PAIR_Z[k] + rng.uniform(-0.06, 0.06),
                      rng.uniform(0.94, 1.05), rng.uniform(0.9, 1.08)))
LEAD = 6   # öndeki çiftin solundaki geyik: ışıklı kırmızı burun


def SL(x, y, z):
    """Kızağın yerel noktası → model ekseni."""
    return (SLEIGH.x + x, SLEIGH.y + y, SLEIGH.z + z)


# Noel Baba kızağa göre büyütülür (oyunda yukarıdan bakılır; kızağın içinde seçilsin): ayak tabanı hizasından ölçeklenir
SANTA_S, SANTA_PIV, SANTA_SH = 1.28, (0.0, 0.42, -0.45), (0.0, 0.0, 0.06)


def SP(x, y, z):
    """Noel Baba'nın yerel noktası (kızak ekseninde, ölçeksiz tasarım) → model ekseni."""
    q = [SANTA_PIV[k] + (v - SANTA_PIV[k]) * SANTA_S + SANTA_SH[k] for k, v in enumerate((x, y, z))]
    return SL(*q)


def SPI(g):
    """Model noktası → Noel Baba'nın ölçeksiz yerel noktası (renk bölgeleri için)."""
    loc = (g[0] - SLEIGH.x, g[1] - SLEIGH.y, g[2] - SLEIGH.z)
    return tuple(SANTA_PIV[k] + (loc[k] - SANTA_SH[k] - SANTA_PIV[k]) / SANTA_S for k in range(3))


# ---------------------------------------------------------------- iskelet
# Kemikler model ekseninde (baş, uç). Geyik kemikleri şablondan (DEER_BONES) her geyiğin yerine taşınır.
DEER_BONES = {
    'govde': (None, (0, 1.04, -0.45), (0, 1.1, 0.42)),
    'boyun': ('govde', (0, 1.12, 0.5), (0, 1.5, 0.76)),
    'bas': ('boyun', (0, 1.56, 0.8), (0, 1.52, 1.1)),
    'kuyruk': ('govde', (0, 1.02, -0.7), (0, 0.98, -0.88)),
}
for s, sd in (('L', 1), ('R', -1)):
    DEER_BONES.update({
        f'on{s}_a': ('govde', (sd * 0.135, 0.98, 0.35), (sd * 0.135, 0.72, 0.36)),
        f'on{s}_b': (f'on{s}_a', (sd * 0.135, 0.72, 0.36), (sd * 0.135, 0.41, 0.385)),
        f'on{s}_c': (f'on{s}_b', (sd * 0.135, 0.41, 0.385), (sd * 0.135, 0.04, 0.42)),
        f'ar{s}_a': ('govde', (sd * 0.14, 0.96, -0.46), (sd * 0.15, 0.72, -0.33)),
        f'ar{s}_b': (f'ar{s}_a', (sd * 0.15, 0.72, -0.33), (sd * 0.14, 0.44, -0.6)),
        f'ar{s}_c': (f'ar{s}_b', (sd * 0.14, 0.44, -0.6), (sd * 0.14, 0.04, -0.52)),
    })


def deer_pt(d, p):
    """Şablon geyik noktası (yerel) → model ekseni (geyik d'nin yeri ve ölçeği)."""
    _i, x, y, z, sc, _t = d
    return (x + p[0] * sc, y + p[1] * sc, z + p[2] * sc)


BONES = {'kok': (None, (0, -0.3, 0), (0, 0.2, 0)), 'kizak': ('kok', SL(0, 0.34, -0.2), SL(0, 0.9, -0.2))}
# Noel Baba (kızağın yerel ekseninde; oturuyor, +z'ye bakar)
SANTA = {
    'n_kalca': ('kizak', (0, 0.70, -0.45), (0, 0.97, -0.46)),
    'n_gogus': ('n_kalca', (0, 0.97, -0.46), (0, 1.28, -0.5)),
    'n_bas': ('n_gogus', (0, 1.3, -0.49), (0, 1.56, -0.46)),
}
for s, sd in (('L', 1), ('R', -1)):
    SANTA.update({
        f'n_kol{s}': ('n_gogus', (sd * 0.2, 1.22, -0.5), (sd * 0.3, 0.99, -0.4)),
        f'n_onkol{s}': (f'n_kol{s}', (sd * 0.3, 0.99, -0.4), (sd * 0.2, 1.0, -0.12)),
        f'n_el{s}': (f'n_onkol{s}', (sd * 0.2, 1.0, -0.12), (sd * 0.18, 1.0, 0.0)),
        f'n_uyluk{s}': ('n_kalca', (sd * 0.11, 0.72, -0.44), (sd * 0.12, 0.74, -0.03)),
        f'n_baldir{s}': (f'n_uyluk{s}', (sd * 0.12, 0.74, -0.03), (sd * 0.13, 0.46, 0.08)),
        f'n_ayak{s}': (f'n_baldir{s}', (sd * 0.13, 0.46, 0.08), (sd * 0.13, 0.44, 0.26)),
    })
for n, (par, h, t) in SANTA.items():
    BONES[n] = (par, SP(*h), SP(*t))
for d in DEERS:
    i = d[0]
    for n, (par, h, t) in DEER_BONES.items():
        BONES[f'g{i}_{n}'] = (f'g{i}_{par}' if par else 'kok', deer_pt(d, h), deer_pt(d, t))

arm_data = bpy.data.armatures.new('iskelet')
arm = bpy.data.objects.new('noel_iskelet', arm_data)
scene.collection.objects.link(arm)
ctx_obj(arm)
bpy.ops.object.mode_set(mode='EDIT')
for name, (parent, hp, tp) in BONES.items():
    eb = arm_data.edit_bones.new(name)
    eb.head = P(*hp)
    eb.tail = P(*tp)
    eb.roll = 0
    if parent:
        eb.parent = arm_data.edit_bones[parent]
        eb.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
arm_data.bones['kok'].use_deform = False
SEG = {n: (Vector(BONES[n][1]), Vector(BONES[n][2])) for n in BONES}


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (a + ab * t - p).length


def bind_near(o, cands, power=4.0, keep=3):
    """Ağırlık: aday kemiklerin doğru parçalarına uzaklıktan (1/d^power), en büyük keep tanesi, toplam 1."""
    groups = {n: o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in cands}
    for v in o.data.vertices:
        p = Vector(G(v.co))
        ws = []
        for n in cands:
            d = seg_dist(p, *SEG[n])
            ws.append((1.0 / (d ** power + 1e-7), n))
        ws.sort(reverse=True)
        ws = ws[:keep]
        tot = sum(w for w, _ in ws)
        for w, n in ws:
            if w / tot > 0.02:
                groups[n].add([v.index], w / tot, 'REPLACE')
    return o


def bind_rigid(o, bone):
    vg = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
    vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    return o


def bind_line(o, a_bone, b_bone, a_pt, b_pt):
    """Uzun ip (dizgin, koşum kayışı): a ucundan b ucuna doğru iki kemik arasında doğrusal geçiş."""
    ga = o.vertex_groups.get(a_bone) or o.vertex_groups.new(name=a_bone)
    gb = o.vertex_groups.get(b_bone) or o.vertex_groups.new(name=b_bone)
    A, B = Vector(a_pt), Vector(b_pt)
    ab = B - A
    for v in o.data.vertices:
        p = Vector(G(v.co))
        t = max(0.0, min(1.0, (p - A).dot(ab) / max(ab.length_squared, 1e-9)))
        t = t * t * (3 - 2 * t)
        if 1 - t > 1e-3:
            ga.add([v.index], 1 - t, 'REPLACE')
        if t > 1e-3:
            gb.add([v.index], t, 'REPLACE')
    return o


SANTA_MODE = False   # Noel Baba bölümünde parçalar ölçeksiz kurulur, burada büyütülür (konum ve boy birlikte)


def santa_scale(o):
    for v in o.data.vertices:
        lx, ly, lz = (a - b for a, b in zip(G(v.co), SLEIGH))
        q = [SANTA_PIV[k] + (c - SANTA_PIV[k]) * SANTA_S + SANTA_SH[k] for k, c in enumerate((lx, ly, lz))]
        v.co = P(*SL(*q))


def part(o, col, kind=MAIN, bone=None, near=None):
    """Parçayı boya ve kemiğe bağla; kind: MAIN / GOLDS / GLOWS."""
    if SANTA_MODE:
        santa_scale(o)
    paint(o, col)
    if bone:
        bind_rigid(o, bone)
    elif near:
        bind_near(o, near)
    kind.append(o)
    return o


# ================================================================ GEYİKLER
# Gövde kesitleri (şablon yerel ekseni: toynak altı y = 0, gövde ortası z = 0): (z, y merkez, yarı en, yarı yükseklik)
BODY = [
    (-0.76, 1.0, 0.05, 0.07), (-0.7, 1.0, 0.14, 0.16), (-0.6, 0.995, 0.2, 0.215), (-0.45, 0.985, 0.228, 0.248),
    (-0.22, 0.975, 0.232, 0.25), (0.04, 0.98, 0.248, 0.282), (0.27, 1.0, 0.245, 0.3), (0.44, 1.06, 0.205, 0.27),
]
NECK = [  # boyun ve baş: (z, y, yarı en, yarı kalınlık)
    (0.56, 1.19, 0.155, 0.19), (0.66, 1.34, 0.125, 0.14), (0.74, 1.48, 0.106, 0.112), (0.83, 1.59, 0.1, 0.1),
    (0.95, 1.6, 0.085, 0.086), (1.06, 1.565, 0.066, 0.07), (1.13, 1.535, 0.052, 0.056), (1.165, 1.52, 0.03, 0.034),
]
SPINE = BODY + NECK


def deer_body(d):
    i, _x, _y, _z, sc, tone = d
    ctrl = [Vector((0.0, y, z)) for (z, y, _a, _b) in SPINE]
    pts = catmull(ctrl, 5)
    # kesit yarı eksenleri eğri boyunca: kontrol noktalarından doğrusal (aynı yay parametresiyle)
    L = [0.0]
    for k in range(1, len(ctrl)):
        L.append(L[-1] + (ctrl[k] - ctrl[k - 1]).length)
    tot = L[-1]
    A = [(L[k] / tot, SPINE[k][2], SPINE[k][3]) for k in range(len(SPINE))]

    def ell(t):
        for k in range(len(A) - 1):
            if A[k][0] <= t <= A[k + 1][0]:
                u = (t - A[k][0]) / max(A[k + 1][0] - A[k][0], 1e-9)
                u = u * u * (3 - 2 * u)
                return A[k][1] + (A[k + 1][1] - A[k][1]) * u, A[k][2] + (A[k + 1][2] - A[k][2]) * u
        return A[-1][1], A[-1][2]
    # Yay parametresi: süpürme kendi yay uzunluğunu kullanır (eğri kontrol noktalarına yakın: yeterli)
    o = sweep([deer_pt(d, p) for p in pts], None, seg=16, name=f'geyik{i}', lateral=(1, 0, 0),
              ell=lambda t: tuple(x * sc for x in ell(t)))
    # Boyun altında yele: kesitin alt yüzündeki köşeler öne-aşağı itilir (dalgalı tutamlar)
    for v in o.data.vertices:
        gx, gy, gz = G(v.co)
        lx, ly, lz = (gx - d[1]) / sc, (gy - d[2]) / sc, (gz - d[3]) / sc
        if 0.48 < lz < 0.86 and ly < 1.0 + (lz - 0.3) * 1.25 and abs(lx) < 0.15:
            win = math.sin((lz - 0.48) / 0.38 * math.pi) * (1 - abs(lx) / 0.15)
            k = (0.03 + 0.014 * math.sin(lz * 70 + lx * 45 + i)) * win
            v.co += P(0, -k * 0.6, k * 0.8) - P(0, 0, 0)
    lead = i == LEAD

    def col(g, _vi):
        lx, ly, lz = (g[0] - d[1]) / sc, (g[1] - d[2]) / sc, (g[2] - d[3]) / sc
        # yerel gövde ortasına göre alt/üst
        if lz > 1.12:
            return RED_NOSE if lead else DNOSE
        if lz > 1.02:
            return mulc(MUZZLE, tone)
        if 0.46 < lz < 0.9 and ly < 1.02 + (lz - 0.3) * 1.3:
            return RUFF
        if lz < -0.62:
            return RUMP if ly < 1.06 or lz < -0.72 else mulc(DEER_D, tone)
        top = 1.0 + 0.2 * max(0.0, min(1.0, (lz + 0.6)))
        if ly > top + 0.15 and lz < 0.5:
            return mulc(DEER_D, tone)
        if ly < 0.86 and lz < 0.5:
            return lerpc(DEER_L, RUFF, 0.25)
        return mulc(DEER, tone)
    paint(o, col)
    bind_near(o, [f'g{i}_govde', f'g{i}_boyun', f'g{i}_bas'], power=5)
    MAIN.append(o)
    return o


def deer_leg(d, side, front):
    i, _x, _y, _z, sc, tone = d
    sd = 1 if side == 'L' else -1
    if front:
        J = [(0.13, 1.0, 0.33, 0.1), (0.135, 0.85, 0.36, 0.088), (0.135, 0.72, 0.36, 0.07), (0.135, 0.56, 0.372, 0.052),
             (0.135, 0.42, 0.385, 0.046), (0.135, 0.36, 0.385, 0.04), (0.135, 0.15, 0.385, 0.031), (0.135, 0.09, 0.398, 0.037),
             (0.135, 0.06, 0.418, 0.033)]
        pre = f'on{side}'
    else:
        J = [(0.1, 1.0, -0.46, 0.12), (0.12, 0.85, -0.39, 0.105), (0.13, 0.72, -0.33, 0.085), (0.138, 0.58, -0.47, 0.066),
             (0.14, 0.46, -0.59, 0.05), (0.14, 0.4, -0.595, 0.043), (0.14, 0.15, -0.555, 0.031), (0.14, 0.09, -0.54, 0.037),
             (0.14, 0.06, -0.52, 0.033)]
        pre = f'ar{side}'
    ctrl = [Vector((sd * x, y, z)) for (x, y, z, _r) in J]
    pts = catmull(ctrl, 3)
    L = [0.0]
    for k in range(1, len(ctrl)):
        L.append(L[-1] + (ctrl[k] - ctrl[k - 1]).length)
    R = [(L[k] / L[-1], J[k][3]) for k in range(len(J))]

    def rad(t):
        for k in range(len(R) - 1):
            if R[k][0] <= t <= R[k + 1][0]:
                u = (t - R[k][0]) / max(R[k + 1][0] - R[k][0], 1e-9)
                return (R[k][1] + (R[k + 1][1] - R[k][1]) * u) * sc
        return R[-1][1] * sc
    o = sweep([deer_pt(d, p) for p in pts], rad, seg=10, name=f'bacak{i}{pre}')

    def col(g, _vi):
        ly = (g[1] - d[2]) / sc
        if ly < 0.42:
            return mulc(LEG, tone)
        if ly < 0.55:
            return mulc(lerpc(LEG, DEER_D, (ly - 0.42) / 0.13), tone)
        # üstü gövdenin rengine karışır (kalça ve omuz gövdeden ayrı blok gibi görünmesin)
        return mulc(lerpc(DEER_D, DEER, (ly - 0.55) / 0.25), tone)
    paint(o, col)
    bind_near(o, [f'g{i}_govde', f'g{i}_{pre}_a', f'g{i}_{pre}_b', f'g{i}_{pre}_c'], power=5)
    MAIN.append(o)
    # Çatal toynak: iki yarım
    for h in (-1, 1):
        hp = deer_pt(d, (sd * 0.135 + h * 0.024, 0.035, (0.44 if front else -0.5)))
        part(ellipsoid(hp, (0.024 * sc, 0.035 * sc, 0.05 * sc), 8, 6, name=f'toynak{i}'), HOOF, MAIN, bone=f'g{i}_{pre}_c')
    return o


def antler(d, sd, rnd):
    """Boynuz: ana dal yukarı-geri-dışa kıvrılır, ucu öne döner; öne bakan kaş dalı (yassı) ve 2–3 dal."""
    i, _x, _y, _z, sc, _t = d
    k = rnd.uniform(0.85, 1.12)
    base = Vector((sd * 0.05, 1.67, 0.82))
    ctrl = [base, base + Vector((sd * 0.07, 0.16 * k, -0.05)), base + Vector((sd * 0.17, 0.33 * k, -0.11 * k)),
            base + Vector((sd * 0.25, 0.5 * k, -0.12 * k)), base + Vector((sd * 0.28, 0.66 * k, -0.06 * k)),
            base + Vector((sd * 0.25 * k, 0.78 * k, 0.04 * k))]
    beam = catmull(ctrl, 5)
    parts = [sweep([deer_pt(d, tuple(p)) for p in beam], lambda t: (0.026 - 0.015 * t) * sc, seg=7, name=f'boynuz{i}')]
    # Kaş dalı: tabandan öne, yassı (kürek)
    b0 = beam[3]
    brow = catmull([b0, b0 + Vector((sd * 0.02, 0.05, 0.1)), b0 + Vector((-sd * 0.005, 0.08, 0.19 * k))], 4)
    parts.append(sweep([deer_pt(d, tuple(p)) for p in brow], None, seg=7, name='kas', lateral=(1, 0, 0),
                       ell=lambda t: (0.008 * sc, (0.02 + 0.025 * math.sin(t * 3.0)) * sc)))
    # Üst dallar
    n = rnd.choice((2, 3, 3))
    for j in range(n):
        t = 0.35 + 0.18 * j + rnd.uniform(-0.04, 0.04)
        q = beam[min(len(beam) - 1, int(t * (len(beam) - 1)))]
        L = rnd.uniform(0.12, 0.22) * k
        dirv = Vector((sd * rnd.uniform(-0.05, 0.15), rnd.uniform(0.6, 1.0), rnd.uniform(0.5, 0.9))).normalized()
        tine = catmull([q, q + dirv * L * 0.5 + Vector((0, 0.02, 0)), q + dirv * L + Vector((0, 0.05, -0.02))], 4)
        parts.append(sweep([deer_pt(d, tuple(p)) for p in tine], lambda t: (0.016 - 0.011 * t) * sc, seg=6, name='dal'))
    for o in parts:
        def col(g, _vi):
            ly = (g[1] - d[2]) / sc
            return lerpc(ANT0, ANT1, (ly - 1.7) / 0.7)
        part(o, col, MAIN, bone=f'g{i}_bas')


def deer_head_parts(d, rnd):
    i, _x, _y, _z, sc, tone = d
    for sd in (1, -1):
        # Kulak: başın arkasında yana açılan yaprak
        rot = rot_z(sd * -0.9) @ rot_x(0.5)
        part(ellipsoid(deer_pt(d, (sd * 0.1, 1.655, 0.8)), (0.026 * sc, 0.07 * sc, 0.016 * sc), 10, 8, rot=rot, name='kulak'),
             lambda g, vi: EAR_IN if (g[2] - d[3]) / sc > 0.803 else mulc(DEER_D, tone), MAIN, bone=f'g{i}_bas')
        part(ellipsoid(deer_pt(d, (sd * 0.07, 1.625, 0.93)), (0.017 * sc, 0.017 * sc, 0.017 * sc), 8, 6, name='goz'), EYE, MAIN, bone=f'g{i}_bas')
        antler(d, sd, rnd)
    # Kuyruk: kısa, altı beyaz
    part(ellipsoid(deer_pt(d, (0, 1.0, -0.8)), (0.05 * sc, 0.065 * sc, 0.06 * sc), 10, 8, rot=rot_x(0.6), name='kuyruk'),
         lambda g, vi: RUMP if (g[1] - d[2]) / sc < 1.0 else mulc(DEER_D, tone), MAIN, near=[f'g{i}_kuyruk', f'g{i}_govde'])
    if i == LEAD:
        # Işıklı burun: kırmızı küre (oyunda ışık saçar)
        part(ellipsoid(deer_pt(d, (0, 1.522, 1.172)), (0.038 * sc, 0.035 * sc, 0.03 * sc), 12, 8, name='burun'), RED_NOSE, GLOWS, bone=f'g{i}_bas')


def ring_frame(tilt):
    """Kayışın ekseni (0, sin, cos) ve çevre eksenleri: u yan (−x), w sagital düzlemde (torus() ile aynı)."""
    ax = Vector((0, math.sin(tilt), math.cos(tilt)))
    u = ax.cross(Vector((0, 1, 0)) if abs(ax.y) < 0.9 else Vector((1, 0, 0))).normalized()
    w = ax.cross(u).normalized()
    return ax, u, w


def ring_at(d, z, y, a, b, r, tilt, name):
    """Gövde ya da boyun kesitini saran kayış: merkez (z, y), yarı eksenler a (yan), b (dik), eksenin eğimi tilt (rad: 0 ileri,
    + yukarı doğru döner)."""
    i, _x, _y, _z, sc, _t = d
    ax, _u, _w = ring_frame(tilt)
    c = deer_pt(d, (0, y, z))
    return torus(c, ax, 1.0 * sc, r * sc, seg=22, tseg=6, name=name, sx=a, sz=b, flat=1.6)


def harness(d):
    i, _x, _y, _z, sc, _t = d
    # Gerdanlık (boyun dibinde, boynun ekseni yukarı-ileri) ve göğüs yanında sarkan çanlar
    cz, cy, ca, cb, tilt = 0.6, 1.25, 0.17, 0.205, 0.95
    part(ring_at(d, cz, cy, ca, cb, 0.028, tilt, 'gerdanlik'), HARN, MAIN, bone=f'g{i}_boyun')
    _ax, u, w = ring_frame(tilt)
    for j in range(5):
        th = math.radians(-40 + 20 * j)
        # w ekseni gırtlağa (aşağı-öne) bakar: çanlar onun çevresinde
        p = Vector((0, cy, cz)) + u * math.sin(th) * (ca + 0.03) + w * math.cos(th) * (cb + 0.03) + Vector((0, -0.02, 0))
        part(ellipsoid(deer_pt(d, tuple(p)), (0.024 * sc, 0.027 * sc, 0.024 * sc), 10, 7, name='can'), GOLD, GOLDS, bone=f'g{i}_boyun')
    # Kolan (ön bacakların arkası), sırtta eyer, rein halkası ve yan tokalar
    part(ring_at(d, 0.22, 0.99, 0.262, 0.31, 0.03, 0.0, 'kolan'), HARN, MAIN, bone=f'g{i}_govde')
    xs = [k / 8 * 0.4 - 0.2 for k in range(9)]
    pad = sweep([deer_pt(d, (x, 1.0 + 0.31 * math.sqrt(max(0.0, 1 - (x / 0.255) ** 2)) + 0.012, 0.22)) for x in xs],
                None, seg=4, name='eyer', lateral=(0, 0, 1), ell=lambda t: (0.13 * sc, 0.012 * sc), caps=True)
    part(pad, PAD, MAIN, bone=f'g{i}_govde')
    part(torus(deer_pt(d, (0, 1.36, 0.22)), (0, 0, 1), 0.032 * sc, 0.008 * sc, 12, 6, name='halka'), GOLD, GOLDS, bone=f'g{i}_govde')
    for sd in (1, -1):
        part(box(deer_pt(d, (sd * 0.272, 0.99, 0.22)), (0.012 * sc, 0.06 * sc, 0.05 * sc), name='toka'), GOLD, GOLDS, bone=f'g{i}_govde')
    # Yular: burun kayışı ve başın tepesinden geçen kayış
    part(ring_at(d, 1.04, 1.565, 0.078, 0.082, 0.012, -0.26, 'yular'), HARN, MAIN, bone=f'g{i}_bas')
    part(ring_at(d, 0.87, 1.6, 0.106, 0.106, 0.012, -0.35, 'alin'), HARN, MAIN, bone=f'g{i}_bas')


for d in DEERS:
    rnd = random.Random(500 + d[0])
    deer_body(d)
    for s in ('L', 'R'):
        deer_leg(d, s, True)
        deer_leg(d, s, False)
    deer_head_parts(d, rnd)
    harness(d)

# ================================================================ KIZAK
# Yan levhanın çizgisi (z, y), kızağın yerel ekseninde: arkada yük yeri yüksek ve kıvrık, ortada oturma yerine iner, önde yükselip
# kıvrılır. Kapalı eğri (Catmull-Rom).
SIDE = [(-1.8, 0.34), (-1.93, 0.62), (-1.95, 1.02), (-1.88, 1.42), (-1.72, 1.63), (-1.54, 1.61), (-1.42, 1.48), (-1.2, 1.26),
        (-0.9, 1.08), (-0.5, 0.96), (0.0, 0.9), (0.45, 0.92), (0.85, 1.03), (1.15, 1.22), (1.38, 1.46), (1.5, 1.64), (1.63, 1.62),
        (1.67, 1.43), (1.59, 1.15), (1.46, 0.86), (1.3, 0.6), (1.1, 0.42), (0.9, 0.34), (0.3, 0.34), (-0.4, 0.34), (-1.1, 0.34)]
side_pts = catmull([Vector((z, y)) for (z, y) in SIDE], 4, closed=True)
side_zy = [(p.x, p.y) for p in side_pts]
for sd in (1, -1):
    x_out, x_in = sd * 0.76, sd * 0.71
    pts_m = [(SLEIGH.z + z, SLEIGH.y + y) for (z, y) in side_zy]
    o = prism_zy(pts_m, SLEIGH.x + x_in, SLEIGH.x + x_out, 'yan')
    bevel(o, 0.012, 2, 30)
    part(o, lambda g, vi, sd=sd: LACQ if (g[0] * sd > 0.735) else LACQ_IN, MAIN, bone='kizak')
    # Üst kenar altın şeridi: yan levhanın üst kenarı (arka alttan öne alta, yay sırasıyla)
    seq = [p for p in side_pts]
    k0 = min(range(len(seq)), key=lambda k: (seq[k].x + 1.93) ** 2 + (seq[k].y - 0.62) ** 2)
    k1 = min(range(len(seq)), key=lambda k: (seq[k].x - 1.46) ** 2 + (seq[k].y - 0.86) ** 2)
    edge = []
    k = k0
    while True:
        edge.append(seq[k])
        if k == k1:
            break
        k = (k + 1) % len(seq)
    trim = [SL(sd * 0.765, p.y, p.x) for p in edge]
    part(sweep(trim, 0.022, seg=7, name='serit'), GOLD, GOLDS, bone='kizak')
    # Alt kenar şeridi
    low = [SL(sd * 0.765, 0.37, z) for z in [-1.78 + k * 0.33 for k in range(9)]]
    part(sweep(low, 0.016, seg=6, name='alt_serit'), GOLD_D, GOLDS, bone='kizak')
    # Yan levhada altın sarmal süsler: ortada iki karşılıklı kıvrım ve yaprak
    for (cz, cy, r0, fl) in ((-1.3, 0.92, 0.2, 1), (0.6, 0.7, 0.16, -1), (-0.35, 0.62, 0.12, 1)):
        u = Vector((0, 0, fl))
        v = Vector((0, 1, 0))
        sp = spiral((0, 0, 0), u, v, r0, 1.6, 0.32, 36)
        pts = [SL(sd * 0.772, cy + p.y, cz + p.z) for p in sp]
        part(sweep(pts, lambda t: 0.014 - 0.008 * t, seg=6, name='sarmal'), GOLD, GOLDS, bone='kizak')
    # Ön ve arka tepe kıvrımı (levhanın kıvrık ucu, altın)
    for (cz, cy, u, r0) in ((1.56, 1.52, (0, 0, 1), 0.13), (-1.66, 1.5, (0, 0, -1), 0.14)):
        sp = spiral((0, 0, 0), Vector(u), Vector((0, 1, 0)), r0, 1.3, 0.45, 30)
        pts = [SL(sd * 0.74, cy + p.y, cz + p.z) for p in sp]
        part(sweep(pts, lambda t: 0.03 - 0.018 * t, seg=8, name='kivrim'), GOLD, GOLDS, bone='kizak')

# Taban; ön ve arka kapak yan levhanın ön ve arka kenarını izleyen kavisli levha (dışı cila, içi koyu)
part(box(SL(0, 0.375, -0.42), (0.72, 0.04, 1.36), name='taban', bev=0.01), FLOOR, MAIN, bone='kizak')


def edge_run(a, b):
    """Yan levha eğrisinde a'ya ve b'ye en yakın noktalar arası (eğri sırasıyla)."""
    ka = min(range(len(side_pts)), key=lambda k: (side_pts[k] - Vector(a)).length)
    kb = min(range(len(side_pts)), key=lambda k: (side_pts[k] - Vector(b)).length)
    out, k = [], ka
    while True:
        out.append(side_pts[k])
        if k == kb:
            break
        k = (k + 1) % len(side_pts)
    return [(p.x, p.y) for p in out]


MID = (-0.1, 0.9)
for (a, b, nm) in (((1.63, 1.62), (0.95, 0.35), 'on_kapak'), ((-1.8, 0.34), (-1.7, 1.63), 'arka_kapak')):
    run = edge_run(a, b)
    o = xstrip([(SLEIGH.z + z, SLEIGH.y + y) for (z, y) in run], SLEIGH.x - 0.715, SLEIGH.x + 0.715, 0.035,
               (SLEIGH.z + MID[0], SLEIGH.y + MID[1]), nm)
    # Halkada ilk iki köşe dış yüzde (cila), son ikisi içte (koyu)
    part(o, lambda g, vi: LACQ if vi % 4 < 2 else LACQ_IN, MAIN, bone='kizak')
# Koltuk: minder ve kapitone sırtlık (düğmeler altın); Noel Baba büyüdüğü için yüksek
part(box(SL(0, 0.617, -0.36), (0.66, 0.11, 0.38), name='minder', bev=0.05, seg=3), VELVET, MAIN, bone='kizak')
SB_Z, SB_Y = -0.86, 1.08
part(box(SL(0, SB_Y, SB_Z), (0.66, 0.4, 0.07), rot=rot_x(-0.18), name='sirtlik', bev=0.05, seg=3), VELVET, MAIN, bone='kizak')
for ix in range(-2, 3):
    for iy in range(2):
        y = SB_Y - 0.15 + iy * 0.3
        z = SB_Z + 0.072 - (y - SB_Y) * math.tan(0.18) + 0.006
        part(ellipsoid(SL(ix * 0.22, y, z), (0.018, 0.018, 0.012), 8, 6, name='dugme'), GOLD, GOLDS, bone='kizak')
# Sırtlığın arkası: yük yeri ile oturma yeri arasında bölme
part(box(SL(0, 0.85, -0.95), (0.72, 0.45, 0.025), name='bolme'), LACQ_IN, MAIN, bone='kizak')

# Patenler: düz taban, arkada küçük kıvrım, önde yükselip kıvrılan kuğu boynu (altın-pirinç)
for sd in (1, -1):
    x = sd * 0.62
    # Önde yükselir, geriye kıvrılıp içe sarılır (kuğu boynu)
    run = [Vector((x, 0.2, -2.04)), Vector((x, 0.05, -1.94)), Vector((x, 0.0, -1.7)), Vector((x, 0.0, 0.0)), Vector((x, 0.0, 1.1)),
           Vector((x, 0.05, 1.55)), Vector((x, 0.28, 1.95)), Vector((x, 0.62, 2.12)), Vector((x, 0.95, 2.05)), Vector((x, 1.1, 1.85)),
           Vector((x, 1.06, 1.68)), Vector((x, 0.92, 1.62)), Vector((x, 0.8, 1.7)), Vector((x, 0.8, 1.84)), Vector((x, 0.9, 1.88))]
    curve = catmull(run, 5)
    pts = [SL(p.x, p.y, p.z) for p in curve]
    part(sweep(pts, lambda t: 0.04 if t < 0.62 else 0.04 - 0.022 * (t - 0.62) / 0.38, seg=10, name='paten'), BRASS, GOLDS, bone='kizak')
    # Dikmeler: patenden gövdeye kıvrık destekler
    for z in (-1.45, -0.45, 0.55):
        dk = catmull([Vector((x, 0.0, z)), Vector((x + sd * 0.02, 0.12, z + 0.08)), Vector((x + sd * 0.05, 0.24, z + 0.02)), Vector((sd * 0.7, 0.36, z))], 3)
        part(sweep([SL(p.x, p.y, p.z) for p in dk], 0.022, seg=7, name='dikme'), BRASS, GOLDS, bone='kizak')

# Ön yıldız ve fenerler
part(star(SL(0, 1.25, 1.665), 0.16, 0.05, (0, 0.25, 1)), GOLD, GOLDS, bone='kizak')
for sd in (1, -1):
    lx = sd * 0.74
    part(sweep([SL(lx, 1.55, 1.38), SL(lx, 1.72, 1.4), SL(lx + sd * 0.03, 1.78, 1.5)], 0.014, seg=6, name='fener_kol'), GOLD_D, GOLDS, bone='kizak')
    c = SL(lx + sd * 0.03, 1.62, 1.55)
    part(lathe([(0.055, 0.0), (0.06, 0.02), (0.045, 0.03)], (c[0], c[1] - 0.12, c[2]), 6, name='fener_alt'), GOLD, GOLDS, bone='kizak')
    part(lathe([(0.048, 0.0), (0.05, 0.08), (0.05, 0.17), (0.046, 0.19)], (c[0], c[1] - 0.09, c[2]), 6, name='fener_cam'), LAMP, GLOWS, bone='kizak')
    part(lathe([(0.065, 0.0), (0.04, 0.05), (0.012, 0.09)], (c[0], c[1] + 0.1, c[2]), 6, name='fener_ust'), GOLD, GOLDS, bone='kizak')
    # Fener çerçevesi: camın köşelerinde altın dikmeler
    for k in range(6):
        a = 2 * math.pi * k / 6
        px, pz = c[0] + math.sin(a) * 0.052, c[2] + math.cos(a) * 0.052
        part(box((px, c[1] + 0.005, pz), (0.006, 0.1, 0.006), name='fener_dikme'), GOLD_D, GOLDS, bone='kizak')
    part(torus((c[0], c[1] + 0.22, c[2]), (1, 0, 0), 0.025, 0.006, 10, 5, name='fener_halka'), GOLD_D, GOLDS, bone='kizak')
# Önde çan dizisi
# (ön kapağın dış yüzünde; kapak y = 1.0 civarında z ≈ 1.53)
for k in range(5):
    x = (k - 2) * 0.16
    part(ellipsoid(SL(x, 0.98 - abs(k - 2) * 0.03, 1.6), (0.032, 0.036, 0.032), 10, 7, name='on_can'), GOLD, GOLDS, bone='kizak')
part(sweep([SL((k - 2) * 0.16, 1.02 - abs(k - 2) * 0.03, 1.575) for k in range(5)], 0.012, seg=6, name='can_kayis'), HARN, MAIN, bone='kizak')

# ================================================================ ÇUVAL VE HEDİYELER (yük yeri)
sack_c = SL(0, 0.9, -1.38)
part(ellipsoid(sack_c, (0.46, 0.48, 0.4), 22, 16, name='cuval', lump=0.05, seed=3),
     lambda g, vi: lerpc(SACK, SACK_D, 0.5 + 0.5 * math.sin(g[0] * 23 + g[1] * 17 + g[2] * 11)), MAIN, bone='kizak')
# Ağzı açık: büzgülü kenar ve ip
part(lathe([(0.18, 0.0), (0.24, 0.08), (0.27, 0.14), (0.26, 0.16), (0.2, 0.12)], SL(0, 1.29, -1.36), 18, name='cuval_agiz'), SACK, MAIN, bone='kizak')
part(torus(SL(0, 1.32, -1.36), (0, 1, 0), 0.215, 0.022, 20, 6, name='ip'), ROPE, MAIN, bone='kizak')
gifts = [((0.0, 1.45, -1.36), (0.13, 0.13, 0.13), 0.3, 0.2), ((0.14, 1.41, -1.25), (0.09, 0.15, 0.09), -0.35, 0.35),
         ((-0.15, 1.4, -1.45), (0.11, 0.1, 0.1), 0.5, -0.3), ((0.5, 0.56, -1.62), (0.16, 0.14, 0.14), 0.2, 0.0),
         ((-0.48, 0.58, -1.6), (0.17, 0.16, 0.13), -0.25, 0.0), ((-0.5, 0.52, -1.08), (0.12, 0.1, 0.16), 0.4, 0.0),
         ((0.48, 0.5, -1.05), (0.1, 0.09, 0.1), 0.1, 0.0)]
for gi, (c, s, yaw, tilt) in enumerate(gifts):
    paper, rib = PAPERS[gi % len(PAPERS)]
    rot = rot_y(yaw) @ rot_x(tilt)
    cc = SL(*c)
    part(box(cc, s, rot=rot, name='hediye', bev=0.008), paper, MAIN, bone='kizak')
    # Kurdele: iki dik bant ve fiyonk
    part(box(cc, (s[0] + 0.006, s[1] + 0.006, 0.02), rot=rot, name='kurdele'), rib, MAIN, bone='kizak')
    part(box(cc, (0.02, s[1] + 0.006, s[2] + 0.006), rot=rot, name='kurdele'), rib, MAIN, bone='kizak')
    top = Vector(cc) + rot @ Vector((0, s[1] + 0.02, 0))
    for sd in (1, -1):
        part(torus(tuple(top + rot @ Vector((sd * 0.035, 0.012, 0))), tuple(rot @ Vector((0, 0, 1))), 0.03, 0.009, 10, 5,
                   name='fiyonk', sx=1.0, sz=0.7), rib, MAIN, bone='kizak')
    part(ellipsoid(tuple(top), (0.016, 0.014, 0.016), 8, 6, name='dugum'), rib, MAIN, bone='kizak')

# ================================================================ NOEL BABA
# Bu bölümde parçalar ölçeksiz tasarım boyunda kurulur (SP ölçeksiz), part() onları SANTA_S ile büyütür. Kemikler zaten büyük.
SP_SCALED = SP
SP = lambda x, y, z: SL(x, y, z)
SANTA_MODE = True
# Gövde: kalçadan boyna dikey kesitli süpürme (göbek önde yuvarlak)
TORSO = [(0.66, -0.46, 0.2, 0.19), (0.72, -0.45, 0.235, 0.23), (0.82, -0.43, 0.27, 0.27), (0.93, -0.42, 0.275, 0.28),
         (1.04, -0.45, 0.26, 0.25), (1.14, -0.48, 0.24, 0.2), (1.22, -0.5, 0.21, 0.16), (1.29, -0.49, 0.13, 0.11),
         (1.33, -0.48, 0.07, 0.07), (1.37, -0.47, 0.06, 0.06)]
tc = [Vector((0, y, z)) for (y, z, _a, _b) in TORSO]
tp = catmull(tc, 4)
Lt = [0.0]
for k in range(1, len(tc)):
    Lt.append(Lt[-1] + (tc[k] - tc[k - 1]).length)
TA = [(Lt[k] / Lt[-1], TORSO[k][2], TORSO[k][3]) for k in range(len(TORSO))]


def tell(t):
    for k in range(len(TA) - 1):
        if TA[k][0] <= t <= TA[k + 1][0]:
            u = (t - TA[k][0]) / max(TA[k + 1][0] - TA[k][0], 1e-9)
            u = u * u * (3 - 2 * u)
            return TA[k][1] + (TA[k + 1][1] - TA[k][1]) * u, TA[k][2] + (TA[k + 1][2] - TA[k][2]) * u
    return TA[-1][1], TA[-1][2]


torso = sweep([SP(p.x, p.y, p.z) for p in tp], None, seg=18, name='noel_govde', lateral=(1, 0, 0), ell=tell)


def suit_col(g, _vi):
    x, y, z = SPI(g)
    if 0.88 < y < 0.95:
        return BELT
    if y < 0.78 and y > 0.72:
        return FUR
    return SUIT


# Ceketin önündeki kürk şeridi ayrı parça: gövdenin ön yüzüne ışınla oturtulur (kemerin altında ve üstünde iki parça)
_tm = torso.data
_bvh = BVHTree.FromPolygons([v.co.copy() for v in _tm.vertices], [list(p.vertices) for p in _tm.polygons])
for (y0, y1) in ((0.765, 0.875), (0.955, 1.25)):
    strip = []
    for k in range(9):
        y = y0 + (y1 - y0) * k / 8
        o_ = Vector(P(*SP(0, y, 0.6)))
        hit = _bvh.ray_cast(o_, Vector(P(0, 0, -1)) - Vector(P(0, 0, 0)))
        if hit[0] is not None:
            gp = Vector(G(hit[0]))
            strip.append((gp.x, gp.y, gp.z + 0.004))
    if len(strip) >= 3:
        part(sweep(strip, None, seg=8, name='kurk_serit', lateral=(1, 0, 0), ell=lambda t: (0.05, 0.012)),
             FUR, MAIN, near=['n_kalca', 'n_gogus'])

part(torso, suit_col, MAIN, near=['n_kalca', 'n_gogus', 'n_bas'])
part(box(SP(0, 0.915, -0.135), (0.06, 0.045, 0.012), name='toka'), GOLD, GOLDS, bone='n_kalca')
# Ceket eteği: kalçada açılan halka, altı kürk
part(lathe([(0.25, 0.0), (0.255, 0.04), (0.245, 0.1), (0.23, 0.14)], SP(0, 0.66, -0.43), 20, name='etek'),
     lambda g, vi: FUR if SPI(g)[1] < 0.71 else SUIT, MAIN, near=['n_kalca'])
part(torus(SP(0, 0.665, -0.43), (0, 1, 0), 0.258, 0.03, 22, 7, name='etek_kurk'), FUR, MAIN, near=['n_kalca'])
# Kollar: omuzdan bileğe, kürk manşet, eldiven
for s, sd in (('L', 1), ('R', -1)):
    arm_pts = catmull([Vector((sd * 0.19, 1.23, -0.5)), Vector((sd * 0.27, 1.12, -0.46)), Vector((sd * 0.3, 0.99, -0.4)),
                       Vector((sd * 0.27, 0.98, -0.26)), Vector((sd * 0.2, 1.0, -0.13))], 4)
    part(sweep([SP(p.x, p.y, p.z) for p in arm_pts], lambda t: 0.082 - 0.03 * t, seg=10, name=f'kol{s}'), SUIT, MAIN,
         near=['n_gogus', f'n_kol{s}', f'n_onkol{s}'])
    part(torus(SP(sd * 0.2, 1.0, -0.13), (sd * -0.55, 0.05, 1), 0.06, 0.022, 14, 6, name='mansetk'), FUR, MAIN, near=[f'n_onkol{s}', f'n_el{s}'])
    part(ellipsoid(SP(sd * 0.185, 1.0, -0.05), (0.045, 0.05, 0.065), 12, 8, name='eldiven'), GLOVE, MAIN, bone=f'n_el{s}')
    part(ellipsoid(SP(sd * 0.15, 1.03, -0.05), (0.018, 0.022, 0.04), 8, 6, rot=rot_y(sd * 0.4), name='basparmak'), GLOVE, MAIN, bone=f'n_el{s}')
    # Bacaklar: uyluk, baldır, çizme, çizme kürkü
    leg = catmull([Vector((sd * 0.11, 0.71, -0.45)), Vector((sd * 0.115, 0.73, -0.22)), Vector((sd * 0.12, 0.74, -0.04)),
                   Vector((sd * 0.125, 0.62, 0.03)), Vector((sd * 0.13, 0.47, 0.08))], 4)
    part(sweep([SP(p.x, p.y, p.z) for p in leg], lambda t: 0.115 - 0.045 * t, seg=10, name=f'bacak{s}'),
         lambda g, vi: BOOT if SPI(g)[1] < 0.6 else SUIT, MAIN, near=['n_kalca', f'n_uyluk{s}', f'n_baldir{s}'])
    part(torus(SP(sd * 0.125, 0.6, 0.04), (0, 1, 0.25), 0.08, 0.026, 16, 6, name='cizme_kurk'), FUR, MAIN, near=[f'n_baldir{s}'])
    part(ellipsoid(SP(sd * 0.13, 0.455, 0.17), (0.065, 0.055, 0.13), 12, 8, name='cizme'), BOOT, MAIN, bone=f'n_ayak{s}')
# Baş: yüz, burun, yanaklar, gözler, kaşlar, bıyık, sakal, saç, şapka
HC = (0, 1.44, -0.47)
part(ellipsoid(SP(*HC), (0.1, 0.11, 0.1), 18, 12, name='yuz'), SKIN, MAIN, bone='n_bas')
part(ellipsoid(SP(0, 1.435, -0.37), (0.026, 0.024, 0.026), 10, 7, name='noel_burun'), NOSE, MAIN, bone='n_bas')
for sd in (1, -1):
    part(ellipsoid(SP(sd * 0.055, 1.42, -0.39), (0.032, 0.026, 0.02), 10, 7, name='yanak'), CHEEK, MAIN, bone='n_bas')
    part(ellipsoid(SP(sd * 0.036, 1.468, -0.377), (0.011, 0.012, 0.008), 8, 6, name='noel_goz'), EYE, MAIN, bone='n_bas')
    part(ellipsoid(SP(sd * 0.04, 1.492, -0.385), (0.026, 0.011, 0.012), 8, 6, rot=rot_z(sd * -0.25), name='kas', lump=0.2, seed=4), BEARD, MAIN, bone='n_bas')
    part(ellipsoid(SP(sd * 0.045, 1.405, -0.37), (0.055, 0.02, 0.026), 12, 8, rot=rot_z(sd * 0.35), name='biyik', lump=0.15, seed=5), BEARD, MAIN, bone='n_bas')
part(ellipsoid(SP(0, 1.3, -0.4), (0.15, 0.16, 0.085), 18, 14, name='sakal', lump=0.08, seed=6),
     lambda g, vi: lerpc(BEARD, BEARD_D, 0.5 + 0.5 * math.sin(g[0] * 60 + g[1] * 31)), MAIN, near=['n_bas', 'n_gogus'])
part(ellipsoid(SP(0, 1.22, -0.37), (0.09, 0.1, 0.06), 14, 10, name='sakal_uc', lump=0.1, seed=7), BEARD, MAIN, near=['n_bas', 'n_gogus'])
part(ellipsoid(SP(0, 1.43, -0.53), (0.115, 0.1, 0.08), 16, 10, name='sac', lump=0.06, seed=8), BEARD, MAIN, bone='n_bas')
# Şapka: kürk bant, arkaya ve sola sarkan külah, ponpon
part(torus(SP(0, 1.515, -0.475), (0, 1, 0.12), 0.108, 0.034, 22, 8, name='sapka_kurk'), FUR, MAIN, bone='n_bas')
hat = lathe([(0.105, 0.0), (0.1, 0.06), (0.085, 0.13), (0.06, 0.2), (0.035, 0.26), (0.0, 0.3)], SP(0, 1.52, -0.475), 16, name='sapka',
            bend=lambda h: (0.9 * h * h, -1.6 * h * h))
part(hat, SUIT, MAIN, bone='n_bas')
part(ellipsoid(SP(0.08, 1.8, -0.62), (0.045, 0.045, 0.045), 12, 9, name='ponpon', lump=0.12, seed=9), FUR, MAIN, bone='n_bas')

# ================================================================ DİZGİNLER VE KOŞUM KAYIŞLARI
SP = SP_SCALED
SANTA_MODE = False
# Dizgin: iki elden öndeki panonun üstünden en yakın çiftin yularına (sarkık)
for s, sd in (('L', 1), ('R', -1)):
    hand = Vector(SP(sd * 0.17, 1.0, -0.01))
    tgt_deer = DEERS[0] if sd == 1 else DEERS[1]
    bit = Vector(deer_pt(tgt_deer, (sd * 0.07, 1.55, 1.05)))
    mid1 = Vector(SL(sd * 0.3, 1.32, 1.5))
    pts = []
    for k in range(13):
        t = k / 12
        p = hand.lerp(mid1, t) if t < 0.5 else mid1.lerp(bit, (t - 0.5) * 2)
        p.y -= 0.12 * math.sin(math.pi * t) * (1.6 if t > 0.5 else 0.6)
        pts.append(p)
    pts = catmull(pts, 3)
    o = sweep([tuple(p) for p in pts], 0.011, seg=5, name='dizgin', caps=False)
    paint(o, REIN)
    bind_line(o, f'n_el{s}', f'g{tgt_deer[0]}_bas', hand, bit)
    MAIN.append(o)
# Ortadaki ana kayış (kızaktan öndeki çifte) ve her geyiğin kolanından ana kayışa yan kayışlar
spine_pts = [Vector(SL(0, 0.5, 1.7))] + [Vector((0.0, PAIR_Y[k] + 0.98, PAIR_Z[k] + 0.2)) for k in range(4)]
for k in range(len(spine_pts) - 1):
    a, b = spine_pts[k], spine_pts[k + 1]
    pts = []
    for j in range(9):
        t = j / 8
        p = a.lerp(b, t)
        p.y -= 0.12 * math.sin(math.pi * t)
        pts.append(tuple(p))
    o = sweep(pts, 0.016, seg=5, name='ana_kayis', caps=False)
    paint(o, HARN_D)
    ba = 'kizak' if k == 0 else f'g{(k - 1) * 2}_govde'
    bb = f'g{k * 2}_govde'
    bind_line(o, ba, bb, a, b)
    MAIN.append(o)
for d in DEERS:
    i = d[0]
    sd = 1 if d[1] > 0 else -1
    a = Vector(deer_pt(d, (-sd * 0.25, 0.99, 0.22)))
    b = Vector((0.0, d[2] + 0.98 * d[4] - 0.03, d[3] + 0.0))
    pts = [tuple(a.lerp(b, t) - Vector((0, 0.04 * math.sin(math.pi * t), 0))) for t in [j / 6 for j in range(7)]]
    o = sweep(pts, 0.013, seg=5, name='yan_kayis', caps=False)
    paint(o, HARN_D)
    bind_line(o, f'g{i}_govde', f'g{i}_govde', a, b)
    MAIN.append(o)
    # İz kayışı: kolandan arkaya, arkadaki geyiğin gerdanlığına (ilk çiftte kızağın önüne)
    k = PAIR_Z.index(min(PAIR_Z, key=lambda z: abs(z - (d[3]))))
    a2 = Vector(deer_pt(d, (sd * 0.27, 0.99, 0.22)))
    if k == 0:
        b2 = Vector(SL(sd * 0.7, 0.75, 1.45))
        bb = 'kizak'
    else:
        back = DEERS[(k - 1) * 2 + (0 if sd == 1 else 1)]
        b2 = Vector(deer_pt(back, (sd * 0.17, 1.25, 0.62)))
        bb = f'g{back[0]}_boyun'
    pts = [tuple(a2.lerp(b2, t) - Vector((0, 0.07 * math.sin(math.pi * t), 0))) for t in [j / 10 for j in range(11)]]
    o = sweep(pts, 0.012, seg=5, name='iz_kayis', caps=False)
    paint(o, HARN)
    bind_line(o, f'g{i}_govde', bb, a2, b2)
    MAIN.append(o)


# ================================================================ birleştir, iskelete bağla
def join(objs, name):
    ctx_obj(objs[0])
    for o in objs[1:]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def bind_arm(o):
    o.parent = arm
    md = o.modifiers.new('iskelet', 'ARMATURE')
    md.object = arm
    # Her köşenin ağırlığı var mı (yoksa kızağa)
    names = {g.index: g.name for g in o.vertex_groups}
    kg = o.vertex_groups.get('kizak') or o.vertex_groups.new(name='kizak')
    lost = 0
    for v in o.data.vertices:
        if not any(g.weight > 1e-4 and names.get(g.group) in BONES for g in v.groups):
            kg.add([v.index], 1.0, 'REPLACE')
            lost += 1
    print('agirliksiz kose', o.name, lost)


main = join(MAIN, 'noel')
gold = join(GOLDS, 'noel_altin')
glow = join(GLOWS, 'noel_isik')
for o in (main, gold, glow):
    bind_arm(o)
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('AG', o.name, 'kose', len(o.data.vertices), 'ucgen', tri)

# ================================================================ animasyonlar
# Döndürmeler oyun ekseninde verilir, kemiğin dinlenme çerçevesine çevrilir (yön işaretleri kemiğin duruşuna göre değişmesin)
REST3 = {b.name: b.matrix_local.to_3x3() for b in arm_data.bones}
LAT = Vector((-1, 0, 0))   # oyun −x: bacak için + öne salınım, gövde ve baş için + burun yukarı


def qgame(bone, rots):
    """rots: [(oyun ekseni (x, y, z), derece)] sırayla (önce ilki): kemik yerel dördeyi."""
    q = Quaternion()
    Rinv = REST3[bone].inverted()
    for ax, deg in rots:
        a = P(*ax) - P(0, 0, 0)
        q = Quaternion(Rinv @ a.normalized(), math.radians(deg)) @ q
    return q


def loc_game(bone, d):
    return REST3[bone].inverted() @ (P(*d) - P(0, 0, 0))


FR = {'ucus': {}, 'el': {}}
LOOP = 24
OFFS = [0.0, 0.07, 0.19, 0.26, 0.37, 0.44, 0.56, 0.63]


def gallop(ph):
    """Havada dörtnal: ön bacaklar öne uzanırken arka bacaklar geriye (açılma), sonra hepsi gövde altında toplanır."""
    w = 0.5 - 0.5 * math.cos(2 * math.pi * ph)        # 0 açık … 1 toplu
    # uçlarda biraz oyalanır: ara duruş (bacaklar dik) "havada koşan" gibi görünmesin
    return w * w * (3 - 2 * w)


for f in range(LOOP + 1):
    ph0 = f / LOOP
    keys = {}
    for d in DEERS:
        i = d[0]
        ph = (ph0 + OFFS[i]) % 1.0
        wb = gallop(ph)
        keys[f'g{i}_govde'] = ('rq', [((-1, 0, 0), -3 + 6 * math.sin(2 * math.pi * (ph + 0.1)))], (0, 0.045 * math.sin(2 * math.pi * (ph + 0.25)), 0))
        keys[f'g{i}_boyun'] = ('r', [((-1, 0, 0), 4 * math.sin(2 * math.pi * (ph + 0.55)) - 4)])
        keys[f'g{i}_bas'] = ('r', [((-1, 0, 0), 5 * math.sin(2 * math.pi * (ph + 0.7)) + 3)])
        keys[f'g{i}_kuyruk'] = ('r', [((-1, 0, 0), 12 * math.sin(2 * math.pi * (ph + 0.3)) + 10)])
        for s, lead in (('L', 0.0), ('R', 0.07)):
            # Uçan geyik: açılmada ön bacaklar öne, arka bacaklar geriye uzanır; toplanmada hepsi gövde altına kıvrılır
            wf = gallop((ph + lead) % 1.0)
            wh = gallop((ph + lead + 0.08) % 1.0)
            # ön bacak: açılmada öne uzanır; toplanmada ön kol öne kalkar, incik altına katlanır (atlayan at gibi)
            keys[f'g{i}_on{s}_a'] = ('r', [((-1, 0, 0), 45 - 25 * wf)])
            keys[f'g{i}_on{s}_b'] = ('r', [((-1, 0, 0), 4 + 56 * wf)])
            keys[f'g{i}_on{s}_c'] = ('r', [((-1, 0, 0), 4 - 150 * wf)])
            keys[f'g{i}_ar{s}_a'] = ('r', [((-1, 0, 0), -44 + 84 * wh)])
            keys[f'g{i}_ar{s}_b'] = ('r', [((-1, 0, 0), 14 - 62 * wh)])
            keys[f'g{i}_ar{s}_c'] = ('r', [((-1, 0, 0), -34 + 58 * wh)])
    keys['kizak'] = ('rq', [((-1, 0, 0), 1.2 * math.sin(2 * math.pi * ph0)), ((0, 0, 1), 0.8 * math.sin(2 * math.pi * ph0 + 1.3))],
                     (0, 0.035 * math.sin(2 * math.pi * (ph0 + 0.2)), 0))
    keys['n_kalca'] = ('r', [((0, 0, 1), 1.5 * math.sin(2 * math.pi * ph0 + 2.0))])
    keys['n_gogus'] = ('r', [((-1, 0, 0), 1.5 * math.sin(2 * math.pi * ph0 + 0.4))])
    for s, sd in (('R', -1),):
        keys[f'n_kol{s}'] = ('r', [((-1, 0, 0), 3 * math.sin(2 * math.pi * ph0))])
    FR['ucus'][f + 1] = keys

# El sallama (4 sn, 96 kare): sol kol kalkar, el üç kez sallanır, iner; baş o yana döner
WAVE_N = 96
for f in range(0, WAVE_N + 1, 2):
    t = f / 24.0
    up = min(1.0, t / 0.5) if t < 2.4 else max(0.0, 1 - (t - 2.4) / 0.5)
    up = up * up * (3 - 2 * up)
    wv = math.sin((t - 0.5) * 2 * math.pi * 1.6) if 0.5 < t < 2.4 else 0.0
    look = up
    # Kol dışa-yukarı kalkar (+z ekseninde: sol kolu dışa açar), ön kol yukarı döner, el yana sallanır
    keys = {
        'n_kolL': ('r', [((0, 0, 1), 100 * up), ((-1, 0, 0), 10 * up)]),
        'n_onkolL': ('r', [((0, 1, 0), 105 * up), ((0, 0, 1), (-15 + 20 * wv) * up)]),
        'n_elL': ('r', [((0, 0, 1), 12 * wv * up)]),
        'n_bas': ('r', [((0, 1, 0), 22 * look + 4 * math.sin(t * 1.6)), ((-1, 0, 0), 4 * math.sin(t * 2.2) + 3 * look)]),
    }
    FR['el'][f + 1] = keys

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
arm.animation_data_create()
ACTS = []
for name, frames_ in FR.items():
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    bones_used = set()
    for f in frames_:
        bones_used |= set(frames_[f].keys())
    for f in sorted(frames_):
        for bn in bones_used:
            pb = arm.pose.bones[bn]
            pb.rotation_quaternion = Quaternion()
            pb.location = (0, 0, 0)
            spec = frames_[f].get(bn)
            if spec:
                kind = spec[0]
                pb.rotation_quaternion = qgame(bn, spec[1])
                if kind == 'rq':
                    pb.location = loc_game(bn, spec[2])
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if spec and spec[0] == 'rq':
                pb.keyframe_insert('location', frame=f)
    ACTS.append(act)
arm.animation_data.action = None
for act in ACTS:
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act.name
    tr.strips.new(act.name, 1, act)

# ================================================================ ortam gölgesi (hepsi görünür: kızağın içi, koltuğun dibi, geyiklerin altı)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.world = scene.world or bpy.data.worlds.new('W')
scene.world.light_settings.distance = 0.3
ALL = [main, gold, glow]
arm_data.pose_position = 'REST'
for ob in ALL:
    ob.data.materials.append(bpy.data.materials.new('m'))
    ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
    ob.data.color_attributes.active_color = ob.data.color_attributes['ao']
    ctx_obj(ob)
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    ao = ob.data.color_attributes['ao']
    col = ob.data.color_attributes['Col']
    lo = 0.5 if ob is main else (0.62 if ob is gold else 0.9)
    for i, d_ in enumerate(ao.data):
        k = lo + (1 - lo) * d_.color[0]
        c = col.data[i].color
        col.data[i].color = (c[0] * k, c[1] * k, c[2] * k, 1.0)
    ob.data.color_attributes.remove(ao)
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    ob.data.materials.clear()
    print('AO', ob.name)
arm_data.pose_position = 'POSE'
for ob in ALL:
    ctx_obj(ob)
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']
    bpy.ops.geometry.color_attribute_convert(domain='POINT', data_type='BYTE_COLOR')
    ob.data.color_attributes.active_color = ob.data.color_attributes['Col']

# Uzak görünüş: seyreltilmiş kopya (aynı iskelet ve ağırlıklar)
LODS = []
for ob, ratio in ((main, 0.16), (gold, 0.2)):
    lod = ob.copy()
    lod.data = ob.data.copy()
    lod.name = f'{ob.name}-lod'
    lod.data.name = f'{ob.name}-lod'
    scene.collection.objects.link(lod)
    dec = lod.modifiers.new('dec', 'DECIMATE')
    dec.decimate_type = 'COLLAPSE'
    dec.ratio = ratio
    dec.use_collapse_triangulate = True
    ctx_obj(lod)
    bpy.ops.object.modifier_move_to_index(modifier='dec', index=0)
    bpy.ops.object.modifier_apply(modifier='dec')
    print('LOD', lod.name, 'ucgen', sum(len(p.vertices) - 2 for p in lod.data.polygons))
    LODS.append(lod)
ALL += LODS

glb = os.path.join(OUT, 'noel.glb')
ctx_obj(arm)
for o in ALL:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_skins=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_materials='NONE',
                          export_attributes=True,
                          export_texcoords=False, export_normals=True, export_force_sampling=True, export_frame_step=1,
                          export_optimize_animation_size=True, export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=7, export_draco_position_quantization=14,
                          export_draco_normal_quantization=10, export_draco_color_quantization=8,
                          export_draco_generic_quantization=12)
print('GLB', glb, os.path.getsize(glb))

# ================================================================ önizleme
if PREVIEW:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_cavity = False
    scene.render.resolution_x, scene.render.resolution_y = 900, 560
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    for o in LODS:
        o.hide_render = True

    def shot(name, pos, tgt, lens=40, frame=1, wave=False, lod=False):
        for tr in arm.animation_data.nla_tracks:
            tr.mute = (tr.name == 'el' and not wave)
        for o in (main, gold, glow):
            o.hide_render = lod
        for o in LODS:
            o.hide_render = not lod
        scene.frame_set(frame)
        cam.data.lens = lens
        cam.location = P(*pos)
        t = P(*tgt)
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT, f'on_{name}.png')
        bpy.ops.render.render(write_still=True)

    shot('genel_a', (9, 4, -12), (0, 0, 0), 32)
    shot('genel_b', (-10, 6, 10), (0, 0, 0), 32, frame=7)
    shot('yan', (16, 0.5, 0), (0, 0, 0), 30, frame=13)
    shot('ust', (0.01, 22, 0), (0, 0, 0), 30)
    shot('kizak', (3.2, 1.6, -2.2), SL(0, 0.9, -0.4), 40, frame=1, wave=True)
    shot('noel', (1.3, 1.2, -3.0), SP(0, 1.25, -0.45), 55, frame=30, wave=True)
    shot('geyik', (2.2, 0.9, 6.8), deer_pt(DEERS[6], (0, 1.2, 0.3)), 45, frame=1)
    for f in (2, 8, 14, 20):
        shot(f'dortnal_{f}', (4.2, 0.3, 1.6), deer_pt(DEERS[2], (0, 1.0, 0.1)), 50, frame=f)
    shot('lod', (9, 4, -12), (0, 0, 0), 32, lod=True)
print('BITTI')
