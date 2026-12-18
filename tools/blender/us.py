# Hava üssünün itfaiyesi, barakaları ve su kulesi (2026-12-19, erken erişim): render/structures.ts'te kodla kurulan yapıların
# (airfieldFire, barrack, waterTower) Blender'da kurulan hâli (Orta ve Yüksek kalite), üçü tek ortak doku setinde ("us").
#   - itfaiye: tuğla gövde 24 × 14, önde üç katlanır kırmızı araç kapısı (camlı), arkada atölye pencereleri, kiremit beşik çatı
#     (oluk, boru, mahya havalandırması, tuğla baca), 15 m hortum kulesi (panjurlu kurutma açıklıkları, piramit çatı), kapı lambası,
#     yangın çanı, ihbar direği.
#   - kisla: baraka 42 × 9: beton kaide, bindirme tahta duvar, 24 pencere, çıtalı keçe çatı, saçaklı kapı, yangın kovaları, soba borusu.
#   - su_kulesi: I kesitli dört ayak, kuşaklar ve gergiler, perçinli depo, ızgaralı balkon ve korkuluk, külah çatı, tepelikte
#     kırmızı engel lambası (oyunun ışığı ayrı), merdivenler, dolum borusu.
#   - Kış için her yapının ayrı kar örtüsü (<yapı>_kar; kışın çizilir).
#   - Ölçüler kodla kurulan hâlinkiler; kaide döşemesi ve itfaiyenin önlüğü kodda kalır. Kodun lambaları yerinde kalır.
#   - Tek doku: boya (tuğla örgüsü, kiremit, bindirme tahta, keçe, perçinli sac, pas, yağmur izi, perdeli camlar), normal (Bevel +
#     kabartma), _aos: R ortam gölgesi, G camın gök yansıması, B gece yanan pencere (oyunda arch.ts archBakedMaterial pencere kipi).
#   - Uzak görünüş (-lod): küçük parçalar (det) silinir, seyreltilir.
#   blender --background --factory-startup --python tools/blender/us.py -- <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b]
# Oyun ekseni (m): x yan, y yukarı, z ön. Taban y = 0. Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, math, os, sys, time, json, random
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(args[0])
PREVIEW = '--onizleme' in args
SHAPE = '--sekil' in args
ONLY = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--yalniz=')), None)
# UV denemesi: --uvdene=açı,pay,biçim,pay_türü (UV'den sonra doluluğu ve ada sayısını yazıp çıkar)
UVT = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--uvdene=')), None)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
TEX = 2048
T0 = time.time()


def log(*a):
    print(f'[{time.time() - T0:6.1f}]', *a, flush=True)


# Malzeme sınıfları (doku kuralları)
(PLASTER, CONC, STEEL, GLASS, FELT, WOOD, BRICK, IRON, PWOOD, DARK, SNOW, RAIL, LENS, TILE, BOARD, TANK) = range(1, 17)
# panayir.py'den gelen yardımcıların varsayılan sınıfları
PAINT, METAL, GOLD, BULBC, RIBBON = PLASTER, IRON, STEEL, LENS, STEEL



def lin_hex(h):
    c = np.array([((h >> s) & 255) / 255 for s in (16, 8, 0)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


ID = Matrix.Identity(4)


def Tr(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def Rot(yaw=0.0, pitch=0.0, roll=0.0):
    return Matrix.Rotation(yaw, 4, 'Y') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Z')


def Sc(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


class Part:
    """Bir parçanın çokgenleri (oyun ekseninde): yüz başına renk, sınıf, ayrıntı bayrağı ve ışıma; köşe başına yardımcı değer
    (aux: tahtanın damar ekseni ve genişliği, dalın boyu, şeker çubuğunun yay uzunluğu...). M: sonraki parçaların yeri."""

    def __init__(self, name):
        self.name = name
        self.V, self.F, self.A = [], [], []
        self.fcol, self.fcls, self.fdet, self.fglow = [], [], [], []
        self.M = Matrix.Identity(4)
        self.extra = {}

    def put(self, bm, col, cls=PAINT, det=False, aux=None, glow=0.0, fcols=None):
        bm.verts.index_update()
        bm.faces.index_update()
        base = len(self.V)
        for vt in bm.verts:
            co = vt.co.copy()
            if aux is None:
                a = (0.0, 0.0, 0.0)
            elif callable(aux):
                a = tuple(aux(co))
            elif isinstance(aux, list):
                a = aux[vt.index]
            else:
                a = tuple(aux)
            self.A.append(a)
            self.V.append(tuple(self.M @ co))
        for f in bm.faces:
            self.F.append(tuple(base + vt.index for vt in f.verts))
            self.fcol.append(fcols[f.index] if fcols is not None else col)
            self.fcls.append(cls)
            self.fdet.append(det)
            self.fglow.append(glow)
        bm.free()


class at:
    """with at(v, M): içindeki parçalar M ile yerleşir (iç içe olabilir)."""

    def __init__(self, v, M):
        self.v, self.M = v, M

    def __enter__(self):
        self.old = self.v.M
        self.v.M = self.old @ self.M
        return self.v

    def __exit__(self, *a):
        self.v.M = self.old


def bevel_bm(bm, off, seg=1, ang=30):
    if off <= 0:
        return
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=off, offset_type='OFFSET', segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)


def box(v, c, s, col, cls=PAINT, bev=0.0, seg=1, M=None, det=False, aux=None, glow=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    bevel_bm(bm, min(bev, min(s) * 0.45), seg)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    v.put(bm, col, cls, det, aux, glow)


def boxr(v, x0, x1, y0, y1, z0, z1, col, cls=PAINT, bev=0.0, seg=1, det=False, aux=None, glow=0.0, M=None):
    box(v, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, cls, bev, seg, M, det, aux, glow)


AXIS = {'z': ID, 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2, 4, 'X')}


def cyl(v, c, r, L, axis, col, cls=PAINT, n=12, r2=None, bev=0.0, M=None, det=False, aux=None, glow=0.0, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=L)
    bevel_bm(bm, bev, 1, 40)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ AXIS[axis], verts=bm.verts)
    v.put(bm, col, cls, det, aux, glow)


def vcyl(v, x, y0, y1, z, r, col, cls=PAINT, n=12, r2=None, bev=0.0, det=False, aux=None, glow=0.0, caps=True):
    """Düşey silindir (r altta, r2 üstte)."""
    cyl(v, (x, (y0 + y1) / 2, z), r, y1 - y0, 'y', col, cls, n, r2, bev, None, det, aux, glow, caps)


def lathe(v, c, axis, prof, col, cls=PAINT, n=16, M=None, det=False, closed=False, facing=None, aux=None, glow=0.0,
          segcol=None, post=None, out=None):
    """Profil [(yarıçap, eksen boyunca)] eksen çevresinde döner; yarıçapı 0 olan uç kutup olur. closed: profil kapalı halka.
    segcol(i, k): i. ve i+1. halka arasında k. dilimin rengi. post(bm): yerleştirmeden önce köşelere dokunur (tümsek)."""
    bm = bmesh.new()
    ax = Vector(axis).normalized()
    u = ax.orthogonal().normalized()
    w = ax.cross(u)
    rings = []
    for (r, t) in prof:
        r, t = float(r), float(t)
        if r < 1e-6:
            rings.append([bm.verts.new(ax * t)])
            continue
        rings.append([bm.verts.new(ax * t + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for k in range(n)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
    fc = []
    for i, j in pairs:
        A, B = rings[i], rings[j]
        if len(A) == 1 and len(B) == 1:
            continue
        for k in range(n):
            k2 = (k + 1) % n
            if len(A) == 1:
                bm.faces.new((A[0], B[k2], B[k]))
            elif len(B) == 1:
                bm.faces.new((A[k], A[k2], B[0]))
            else:
                bm.faces.new((A[k], A[k2], B[k2], B[k]))
            fc.append(segcol(i, k) if segcol else col)
    if out is not None:
        o = Vector(out)
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - o) < 0:
                f.normal_flip()
    elif facing is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        fv = Vector(facing)
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(fv) < 0:
                f.normal_flip()
    if post:
        post(bm)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    v.put(bm, col, cls, det, aux, glow, fcols=fc if segcol else None)


def torus(v, c, axis, R, r, col, cls=PAINT, n=16, m=6, det=True, M=None, segcol=None, glow=0.0, aux=None):
    prof = [(R + r * math.cos(2 * math.pi * k / m), r * math.sin(2 * math.pi * k / m)) for k in range(m)]
    lathe(v, c, axis, prof, col, cls, n=n, closed=True, det=det, M=M, segcol=segcol, glow=glow, aux=aux)


def lumps(amp, seed):
    """Köşeleri merkezden dışa doğru yumuşak gürültüyle oynatır (kar topu, çuval, kömür)."""
    rr = random.Random(seed)
    waves = [(Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized(), rr.uniform(3, 9), rr.uniform(0, 6.3)) for _ in range(5)]

    def f(bm):
        ctr = sum((vt.co for vt in bm.verts), Vector()) / max(1, len(bm.verts))
        for vt in bm.verts:
            d = vt.co - ctr
            if d.length < 1e-6:
                continue
            k = sum(math.sin(fr * d.dot(dv) + ph) for (dv, fr, ph) in waves) / 5
            vt.co = vt.co + d.normalized() * amp * k
    return f


def sphere(v, c, r, col, cls=PAINT, n=12, m=8, sc=(1, 1, 1), lump=0.0, seed=0, det=False, glow=0.0, M=None, aux=None):
    prof = [(r * math.sin(math.pi * j / m), -r * math.cos(math.pi * j / m)) for j in range(m + 1)]
    prof[0] = (0.0, -r)
    prof[-1] = (0.0, r)

    def post(bm):
        bmesh.ops.scale(bm, vec=sc, verts=bm.verts)
        if lump:
            lumps(lump * r, seed)(bm)
    lathe(v, c, (0, 1, 0), prof, col, cls, n=n, M=M, det=det, glow=glow, post=post, aux=aux)


def prism(v, poly, a0, a1, plane, col, cls=PAINT, bev=0.0, seg=1, ang=30, M=None, det=False, aux=None, glow=0.0):
    """2B çokgenin kalınlık verilmiş hâli. plane 'zy': (z, y) noktaları x boyunca a0..a1; 'xy': (x, y) z boyunca; 'xz': (x, z) y boyunca."""
    bm = bmesh.new()

    def P(p, a):
        if plane == 'zy':
            return (a, p[1], p[0])
        if plane == 'xy':
            return (p[0], p[1], a)
        return (p[0], a, p[1])
    A = [bm.verts.new(P(p, a0)) for p in poly]
    B = [bm.verts.new(P(p, a1)) for p in poly]
    n = len(poly)
    bm.faces.new(A)
    bm.faces.new(B[::-1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bevel_bm(bm, bev, seg, ang)
    if M is not None:
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    v.put(bm, col, cls, det, aux, glow)


def tube(v, pts, r, col, cls=METAL, n=6, det=True, caps=True, arc=None, glow=0.0, r_end=None, ringcol=None):
    """Çokgen çizgi boyunca boru. arc: köşelere (yay uzunluğu, çevre açısı 0–1, arc) yazılır (şeker çubuğu çizgisi).
    r_end: uca doğru incelir. ringcol(i): i. ile i+1. halka arası rengi."""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]
    tang = []
    for i in range(len(P)):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
        tang.append(t.normalized())
    u = tang[0].orthogonal().normalized()
    rings = []
    aux = []
    s = 0.0
    for i, p in enumerate(P):
        if i:
            s += (P[i] - P[i - 1]).length
        t = tang[i]
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        rr = r if r_end is None else r + (r_end - r) * i / (len(P) - 1)
        ring = []
        for k in range(n):
            ring.append(bm.verts.new(p + rr * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)))
            aux.append((s, k / n, arc or 0.0))
        rings.append(ring)
    fc = []
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
            fc.append(ringcol(i) if ringcol else col)
    if caps:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        fc += [col, col]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    v.put(bm, col, cls, det, aux if arc else None, glow, fcols=fc if ringcol else None)


def hang(a, b, sag, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t)


def star3d(v, c, R, depth, col, cls=GOLD, ri=0.42, M=None, glow=0.0, det=False):
    """Beş köşeli kabarık yıldız: xy düzleminde, ortası ±depth/2; kenarında ince bant."""
    bm = bmesh.new()
    band = depth * 0.12
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = R if k % 2 == 0 else R * ri
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    F = [bm.verts.new((p[0], p[1], band)) for p in pts]
    B = [bm.verts.new((p[0], p[1], -band)) for p in pts]
    cf = bm.verts.new((0, 0, depth / 2))
    cb = bm.verts.new((0, 0, -depth / 2))
    for k in range(10):
        k2 = (k + 1) % 10
        bm.faces.new((cf, F[k], F[k2]))
        bm.faces.new((cb, B[k2], B[k]))
        bm.faces.new((F[k], B[k], B[k2], F[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    v.put(bm, col, cls, det, None, glow)


def hfield(v, x0, x1, z0, z1, nx, nz, hfn, col, cls=SNOW, skirt=None, det=False):
    """Yükseklik alanı (kar yastığı, dolgu): üst yüz hfn(x, z); skirt verilirse kenardan o kota iner."""
    bm = bmesh.new()
    G = [[bm.verts.new((x0 + (x1 - x0) * i / nx, hfn(x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz), z0 + (z1 - z0) * j / nz))
          for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz):
            bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
    if skirt is not None:
        edge = [G[i][0] for i in range(nx + 1)] + [G[nx][j] for j in range(1, nz + 1)] + [G[i][nz] for i in range(nx - 1, -1, -1)] + [G[0][j] for j in range(nz - 1, 0, -1)]
        low = [bm.verts.new((e.co.x, skirt, e.co.z)) for e in edge]
        for k in range(len(edge)):
            k2 = (k + 1) % len(edge)
            bm.faces.new((edge[k], low[k], low[k2], edge[k2]))
    for f in bm.faces:
        f.normal_update()
    up = [f for f in bm.faces if f.normal.y < -0.3]
    for f in up:
        f.normal_flip()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if skirt is not None else None
    v.put(bm, col, cls, det)


def pillow(cx, cz, hx, hz, h, seed, edge=0.25):
    """Yumuşak kar yastığı: ortası h, kenara doğru iner; gürültülü."""
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.3) for _ in range(4)]

    def f(x, z):
        u = abs(x - cx) / hx
        w = abs(z - cz) / hz
        e = max(u, w)
        k = 1.0 if e < 1 - edge else max(0.0, (1 - e) / edge) ** 0.6
        n = 0.18 * math.sin(x * 7.1 + ph[0]) * math.sin(z * 6.3 + ph[1]) + 0.12 * math.sin(x * 13 + z * 11 + ph[2])
        return h * k * (1 + n)
    return f


def bulb(v, p, col, s=1.0, det=True, up=False):
    """Ampul (C9 biçimi, uç aşağıda; up: uç yukarıda): p dibi, s boy çarpanı."""
    k = -1 if up else 1
    lathe(v, (p[0], p[1], p[2]), (0, 1, 0), [(0, -0.13 * s * k), (0.035 * s, -0.09 * s * k), (0.042 * s, -0.04 * s * k), (0.026 * s, 0.0), (0.0, 0.012 * s * k)],
          col, BULBC, n=5, det=det, glow=1.0)


def bow(v, c, s, col, yaw=0.0, det=True):
    """Kurdele fiyonku: iki ilmek, düğüm, iki uç; c düğümün yeri, s boy (m), yüzü +z."""
    with at(v, Tr(*c) @ Rot(yaw)):
        for sd in (-1, 1):
            torus(v, (sd * 0.42 * s, 0.12 * s, 0), (0, 0, 1), 0.4 * s, 0.11 * s, col, RIBBON, n=10, m=4, det=det, M=Rot(0, 0, sd * 0.5) @ Sc(1, 0.55, 0.7))
            box(v, (sd * 0.28 * s, -0.45 * s, 0.02 * s), (0.2 * s, 0.75 * s, 0.05 * s), col, RIBBON, det=det, M=Rot(0, 0, sd * 0.35))
        sphere(v, (0, 0.04 * s, 0.02 * s), 0.16 * s, col, RIBBON, n=6, m=4, sc=(1, 0.8, 0.7), det=det)


# ---------------------------------------------------------------- üs yapıları: ölçüler structures.ts'te kodla kurulanlardan (airfieldFire,
# barrack, waterTower); oyunda kodla kurulanın yerine oturur. Kaide döşemesi ve itfaiyenin önlüğü kodda kalır (zemin).
# Bağlar: itfaiyenin kapı lambası (0, 5,2, −7,4: orta kapının lentosu), su kulesinin kırmızı engel lambası (0, 23,55, 0: tepelik).
W2, D2, CX, CZ = 12.0, 7.0, 0.0, 0.0   # etkin duvar kutusunun yarı boyları ve ortası (fbox, wpt, facade bunlarla)
SILLS = []                   # (nesne, eksen, düzlem, yön, ua, ub, y alt, derinlik): denizlik (yağmur izi, kar)
WINS = []                    # (nesne, kimlik, eksen, yön, ua, ub, ya, yb): pencere camı (perde, stor)
CUR = ['']                   # o an kurulan nesne

CONC_C, GLASS_C, IRON_C, SNOW_C = 0xA9A59C, 0x1C252C, 0x2C2F32, 0xF4F7FA
BRICK_C, TILE_C, RED_C, FRAME_C = 0x8E4E3A, 0xA25A3E, 0x8E2A22, 0x2F3B36
BOARD_C, FELT_C, CREAM_C, TANK_C = 0x5A4636, 0x45464A, 0xE2D9C0, 0x6F756C
LEG_C, BRASS_C, DOORG_C, POT_C = 0x4A504C, 0xB08A3A, 0x3F5A44, 0xA25A3A


def fbox(v, ax, s, u0, u1, y0, y1, e0, e1, col, cls, bev=0.0, det=False, glow=0.0, aux=None):
    """Duvara göre kutu: ax 'x' (yüz x = CX + s·W2, u = z − CZ) ya da 'z' (yüz z = CZ + s·D2, u = x − CX); e yüzden dışa (m)."""
    d = W2 if ax == 'x' else D2
    w0, w1 = s * (d + e0), s * (d + e1)
    if ax == 'x':
        boxr(v, CX + w0, CX + w1, y0, y1, CZ + u0, CZ + u1, col, cls, bev, det=det, glow=glow, aux=aux)
    else:
        boxr(v, CX + u0, CX + u1, y0, y1, CZ + w0, CZ + w1, col, cls, bev, det=det, glow=glow, aux=aux)


def wpt(ax, s, u, y, e):
    d = W2 if ax == 'x' else D2
    w = s * (d + e)
    return (CX + w, y, CZ + u) if ax == 'x' else (CX + u, y, CZ + w)


def plane_of(ax, s):
    """Duvar yüzünün mutlak düzlemi ve u ekseninin kayması."""
    return (CX + s * W2, CZ) if ax == 'x' else (CZ + s * D2, CX)


def orient(bm, out):
    o = Vector(out)
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(o) < 0:
            f.normal_flip()


def facade(v, ax, s, u0, u1, y0, y1, holes, fid, col, cls):
    """Delikli duvar yüzü (ızgara: hücreler ortak köşeli). holes [(ua, ub, ya, yb)]. aux: (cephe kimliği, 0, 0)."""
    us = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
    ys = sorted({y0, y1, *[h[2] for h in holes], *[h[3] for h in holes]})
    bm = bmesh.new()
    G = [[bm.verts.new(wpt(ax, s, u, y, 0.0)) for y in ys] for u in us]
    for i in range(len(us) - 1):
        for j in range(len(ys) - 1):
            cu, cy = (us[i] + us[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] < cu < h[1] and h[2] < cy < h[3] for h in holes):
                continue
            bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    bmesh.ops.delete(bm, geom=[vt for vt in bm.verts if not vt.link_faces], context='VERTS')
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, col, cls, aux=(fid, 0.0, 0.0))


def wall_poly(v, ax, s, pts, fid, col, cls):
    """Duvar yüzünde dışbükey çokgen [(u, y)]."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, 0.0)) for (u, y) in pts])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, col, cls, aux=(fid, 0.0, 0.0))


def gable(v, ax, s, u0, u1, y0, y1, fid, col, cls):
    """Beşik çatının alın üçgeni (duvar yüzünde): taban u0..u1 (y0), tepe ortada (y1)."""
    wall_poly(v, ax, s, [(u0, y0), (u1, y0), ((u0 + u1) / 2, y1)], fid, col, cls)


def pyramid(v, cx, y0, cz, half, y1, col, cls, aux=None, det=False, drop=0.0):
    """Kare tabanlı piramit (taban kapalı). drop > 0: saçakta dikey alın tahtası (eğimle taban arasındaki dar açılı
    kenar normal pişirmesinde bozuk şerit veriyordu)."""
    bm = bmesh.new()
    C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    B = [bm.verts.new((cx + sx * half, y0, cz + sz * half)) for (sx, sz) in C]
    A = bm.verts.new((cx, y1, cz))
    for i in range(4):
        bm.faces.new((B[i], B[(i + 1) % 4], A))
    if drop > 0:
        D = [bm.verts.new((cx + sx * half, y0 - drop, cz + sz * half)) for (sx, sz) in C]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((D[i], D[j], B[j], B[i]))
        bm.faces.new(D[::-1])
    else:
        bm.faces.new(B[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    v.put(bm, col, cls, det, aux)


def vent(v, ax, s, ua, ub, ya, yb, col, cls, n=4):
    """Yüzeye takılı panjurlu havalandırma: koyu arka, çerçeve, eğik tahtalar (üst kenar içeri, yağmur dışa akar)."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, 0.008)) for (u, y) in ((ua, ya), (ub, ya), (ub, yb), (ua, yb))])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, 0x15181A, DARK)
    fw = 0.05
    fbox(v, ax, s, ua - fw, ua, ya - fw, yb + fw, 0.0, 0.06, col, cls)
    fbox(v, ax, s, ub, ub + fw, ya - fw, yb + fw, 0.0, 0.06, col, cls)
    fbox(v, ax, s, ua, ub, yb, yb + fw, 0.0, 0.06, col, cls)
    fbox(v, ax, s, ua, ub, ya - fw, ya, 0.0, 0.06, col, cls)
    ang = math.radians(42)
    for k in range(n):
        y = ya + (yb - ya) * (k + 0.5) / n
        c = Vector(wpt(ax, s, (ua + ub) / 2, y, 0.035))
        if ax == 'x':
            box(v, c, (0.02, (yb - ya) / n * 1.2, ub - ua), col, cls, M=Rot(0, 0, s * ang), det=True)
        else:
            box(v, c, (ub - ua, (yb - ya) / n * 1.2, 0.02), col, cls, M=Rot(0, -s * ang, 0), det=True)


def reveal(v, ax, s, ua, ub, ya, yb, rev, col, cls, bottom=True):
    """Açıklığın iç yan yüzleri (duvar malzemesi): sol, sağ, üst (ve alt) — açıklığın ortasına bakar."""
    bm = bmesh.new()
    sides = [((ua, ya), (ua, yb)), ((ub, yb), (ub, ya)), ((ua, yb), (ub, yb))] + ([((ub, ya), (ua, ya))] if bottom else [])
    for (p, q) in sides:
        bm.faces.new([bm.verts.new(wpt(ax, s, *a)) for a in ((p[0], p[1], 0.0), (q[0], q[1], 0.0), (q[0], q[1], -rev), (p[0], p[1], -rev))])
    c = Vector(wpt(ax, s, (ua + ub) / 2, (ya + yb) / 2, -rev / 2))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(c - f.calc_center_median()) < 0:
            f.normal_flip()
    v.put(bm, col, cls, aux=(9.0, 0.0, 0.0))


def pane(v, ax, s, ua, ub, ya, yb, e, glow=0.0, wid=0):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, e)) for (u, y) in ((ua, ya), (ub, ya), (ub, yb), (ua, yb))])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, GLASS_C, GLASS, glow=glow, aux=(float(wid), 0.0, 0.0))


def window(v, ax, s, ua, ub, ya, yb, cols, rows, rev, wall, frame, sill, lit=0.0, fw=0.06, trim=None):
    """Pencere: iç yanlar (duvar malzemesi), cam (gece ışığı lit), çerçeve, kayıtlar, denizlik; trim: dış pervaz (renk, sınıf)."""
    reveal(v, ax, s, ua, ub, ya, yb, rev, *wall, bottom=False)
    wid = sum(1 for w in WINS if w[0] == CUR[0]) + 1
    pane(v, ax, s, ua, ub, ya, yb, -rev + 0.02, lit, wid)
    fc, fk = frame
    e0, e1 = -rev, -rev + 0.05
    fbox(v, ax, s, ua, ua + fw, ya, yb, e0, e1, fc, fk)
    fbox(v, ax, s, ub - fw, ub, ya, yb, e0, e1, fc, fk)
    fbox(v, ax, s, ua + fw, ub - fw, yb - fw, yb, e0, e1, fc, fk)
    fbox(v, ax, s, ua + fw, ub - fw, ya, ya + fw, e0, e1, fc, fk)
    for k in range(1, cols):
        u = ua + (ub - ua) * k / cols
        fbox(v, ax, s, u - 0.017, u + 0.017, ya + fw, yb - fw, e0 + 0.005, e1 - 0.012, fc, fk, det=True)
    for k in range(1, rows):
        y = ya + (yb - ya) * k / rows
        fbox(v, ax, s, ua + fw, ub - fw, y - 0.017, y + 0.017, e0 + 0.005, e1 - 0.012, fc, fk, det=True)
    fbox(v, ax, s, ua - 0.09, ub + 0.09, ya - 0.075, ya, -rev, 0.065, *sill, bev=0.01)
    if trim:
        tc, tk = trim
        fbox(v, ax, s, ua - 0.09, ua, ya, yb + 0.09, 0.0, 0.025, tc, tk, det=True)
        fbox(v, ax, s, ub, ub + 0.09, ya, yb + 0.09, 0.0, 0.025, tc, tk, det=True)
        fbox(v, ax, s, ua - 0.12, ub + 0.12, yb + 0.09, yb + 0.16, 0.0, 0.04, tc, tk, det=True)
    pl, off = plane_of(ax, s)
    SILLS.append((CUR[0], ax, pl, s, ua + off, ub + off, ya - 0.075, rev))
    WINS.append((CUR[0], wid, ax, s, ua + off, ub + off, ya, yb))


def pdoor(v, ax, s, ua, ub, ya, yb, col, wall, rev=0.22, light=True):
    """Tek kanatlı ahşap kapı: çerçeve, iki pano çıtası, kol; light: üstte küçük cam."""
    reveal(v, ax, s, ua, ub, ya, yb, rev, *wall, bottom=False)
    e0, e1 = -rev, -rev + 0.05
    top = yb - 0.4 if light else yb
    fbox(v, ax, s, ua + 0.005, ub - 0.005, ya, top, e0, e1 - 0.01, col, WOOD, aux=(1.0, 0.0, 0.0))
    w = ub - ua
    for (p0, p1) in ((0.1, 0.45), (0.55, 0.9)):
        y0, y1 = ya + (top - ya) * p0, ya + (top - ya) * p1
        fbox(v, ax, s, ua + w * 0.16, ub - w * 0.16, y0, y1, e1 - 0.01, e1 + 0.008, col, WOOD, det=True, aux=(1.0, 0.0, 0.0))
    hu = ub - 0.1
    fbox(v, ax, s, hu - 0.02, hu + 0.02, ya + 1.0, ya + 1.15, e1 - 0.01, e1 + 0.05, IRON_C, IRON, det=True)
    if light:
        fbox(v, ax, s, ua, ub, top, top + 0.06, e0, e1, col, WOOD)
        pane(v, ax, s, ua, ub, top + 0.06, yb, -rev + 0.02, 0.6, 0)
        fbox(v, ax, s, (ua + ub) / 2 - 0.017, (ua + ub) / 2 + 0.017, top + 0.06, yb, e0, e1 - 0.012, col, WOOD, det=True)


def louvre(v, ax, s, ua, ub, ya, yb, rev, wall, col, cls, n=None):
    """Panjurlu açıklık: iç yanlar, koyu arka, eğik tahtalar, denizlik."""
    reveal(v, ax, s, ua, ub, ya, yb, rev, *wall, bottom=True)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, -rev + 0.01)) for (u, y) in ((ua, ya), (ub, ya), (ub, yb), (ua, yb))])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, 0x15181A, DARK)
    n = n or max(3, int((yb - ya) / 0.16))
    ang = math.radians(42)
    for k in range(n):
        y = ya + (yb - ya) * (k + 0.5) / n
        c = Vector(wpt(ax, s, (ua + ub) / 2, y, -rev * 0.5))
        L = ub - ua - 0.02
        if ax == 'x':
            box(v, c, (0.02, (yb - ya) / n * 1.25, L), col, cls, M=Rot(0, 0, s * ang), det=True)
        else:
            box(v, c, (L, (yb - ya) / n * 1.25, 0.02), col, cls, M=Rot(0, -s * ang, 0), det=True)
    fbox(v, ax, s, ua - 0.06, ub + 0.06, ya - 0.07, ya, -rev, 0.05, CONC_C, CONC, bev=0.01)


def downpipe(v, x, z, nx, nz, y_top, y_bot, gut=None):
    """Yağmur borusu: duvara kelepçeli dik boru, dipte dışa kıvrılan ağız; gut: oluğa giden kuğu boynu (x, y, z)."""
    r = 0.055
    off = 0.09
    px, pz = x + nx * off, z + nz * off
    pts = [(px, y_top, pz), (px, y_bot + 0.2, pz), (px + nx * 0.18, y_bot, pz + nz * 0.18)]
    if gut:
        pts = [gut, (px, y_top + 0.15, pz)] + pts
    tube(v, pts, r, IRON_C, IRON, n=8, det=False)
    y = y_top - 1.0
    while y > y_bot + 0.6:
        boxr(v, px - r - 0.02, px + r + 0.02, y - 0.03, y + 0.03, pz - r - 0.02, pz + r + 0.02, IRON_C, IRON, det=True)
        y -= 1.5


def roof_slab(v, axis, s, run, eo, y_wall, rise, t, a0, a1, th, col, cls, aux=None):
    """Beşik çatının bir yüzü (kalın levha): axis 'z' (mahya x boyunca, yüz z yönünde s) ya da 'x' (mahya z boyunca)."""
    P_ = rise / run

    def ytop(d):
        return y_wall + t + (run - abs(d)) * P_
    de = s * (run + eo)
    poly = [(0.0, ytop(0.0)), (de, ytop(de)), (de, ytop(de) - th), (0.0, ytop(0.0) - th)]
    prism(v, poly, a0, a1, 'zy' if axis == 'z' else 'xy', col, cls, aux=aux)
    return ytop


def plinth_ring(v, x0, x1, z0, z1, ins, y0, y1, col, cls, n_long=4):
    """Kaide: duvar çizgisinin altına dek uzanan dört şerit (içi yok: görünmez). Uzun kenarlar n_long parçada (tek çerçeve ada,
    atlasta içindeki boşlukla birlikte yer kaplıyordu)."""
    for k in range(n_long):
        za, zb = z0 + (z1 - z0) * k / n_long, z0 + (z1 - z0) * (k + 1) / n_long
        boxr(v, x0, x0 + ins, y0, y1, za, zb, col, cls)
        boxr(v, x1 - ins, x1, y0, y1, za, zb, col, cls)
    boxr(v, x0 + ins, x1 - ins, y0, y1, z0, z0 + ins, col, cls)
    boxr(v, x0 + ins, x1 - ins, y0, y1, z1 - ins, z1, col, cls)


def itfaiye(v):
    """İtfaiye (airfieldFire): tuğla gövde 24 × 14 (y 0,4–6,9), önde (−z) üç araç kapısı, kiremit beşik çatı (mahya x boyunca),
    doğu alnında (+x) hortum kulesi 4 × 4 (ortası 14, 3; 15 m), önlükte kırmızı yangın ihbar direği."""
    global W2, D2, CX, CZ
    W2, D2, CX, CZ = 12.0, 7.0, 0.0, 0.0
    CUR[0] = 'itfaiye'
    rng = random.Random(23)
    lit = lambda p: 1.0 if rng.random() < p else 0.0
    Y0, Y1, DY = 0.4, 6.9, 5.0
    BR, FR, SL = (BRICK_C, BRICK), (FRAME_C, STEEL), (CONC_C, CONC)
    doors = [(-10.6, -4.6), (-3.0, 3.0), (4.6, 10.6)]
    # Ön (−z): üç araç kapısı (dört katlanır kanat, üstte camlı), beton lentolar
    for (sa, sb) in ((-W2, -3.8), (-3.8, 3.8), (3.8, W2)):
        facade(v, 'z', -1, sa, sb, Y0, Y1, [(a, b, Y0, DY) for (a, b) in doors if sa < a and b < sb], 1.0, *BR)
    for k, (a, b) in enumerate(doors):
        reveal(v, 'z', -1, a, b, Y0, DY, 0.3, *BR, bottom=False)
        n = 4
        w = (b - a) / n
        e0, e1 = -0.3, -0.24
        gy0, gy1 = 3.3, DY - 0.25
        for j in range(n):
            p, q = a + j * w + 0.008, a + (j + 1) * w - 0.008
            fbox(v, 'z', -1, p, q, Y0 + 0.01, gy0, e0, e1, RED_C, WOOD, aux=(2.0, 0.0, 0.0))
            fbox(v, 'z', -1, p, q, gy1, DY - 0.01, e0, e1, RED_C, WOOD, aux=(2.0, 0.0, 0.0))
            fbox(v, 'z', -1, p, p + 0.1, gy0, gy1, e0, e1, RED_C, WOOD, aux=(2.0, 0.0, 0.0))
            fbox(v, 'z', -1, q - 0.1, q, gy0, gy1, e0, e1, RED_C, WOOD, aux=(2.0, 0.0, 0.0))
            pane(v, 'z', -1, p + 0.1, q - 0.1, gy0, gy1, e0 + 0.025, 0.5 if k == 1 else 0.0, 0)
            m = (p + q) / 2
            fbox(v, 'z', -1, m - 0.018, m + 0.018, gy0, gy1, e0 + 0.02, e1 - 0.01, RED_C, WOOD, det=True, aux=(2.0, 0.0, 0.0))
            fbox(v, 'z', -1, p + 0.1, q - 0.1, (gy0 + gy1) / 2 - 0.018, (gy0 + gy1) / 2 + 0.018, e0 + 0.02, e1 - 0.01, RED_C, WOOD,
                 det=True, aux=(2.0, 0.0, 0.0))
            for yy in (Y0 + 0.9, gy0 - 0.4):
                fbox(v, 'z', -1, p + 0.12, q - 0.12, yy, yy + 0.08, e1, e1 + 0.015, RED_C, WOOD, det=True, aux=(2.0, 0.0, 0.0))
            if j in (1, 2):
                hu = q - 0.06 if j == 1 else p + 0.06
                fbox(v, 'z', -1, hu - 0.02, hu + 0.02, 1.35, 1.65, e1, e1 + 0.06, IRON_C, IRON, det=True)
        fbox(v, 'z', -1, a - 0.5, b + 0.5, DY, DY + 0.4, -0.02, 0.12, CONC_C, CONC, bev=0.02)
    # Arka (+z): dört yüksek çelik pencere (atölye), köşede küçük kapı
    holes = [(u - 1.2, u + 1.2, 2.0, 4.6) for u in (-8.4, -2.8, 2.8, 8.4)]
    hb_ = holes + [(10.4, 11.35, Y0, 2.6)]
    for (sa, sb) in ((-W2, 0.0), (0.0, W2)):
        facade(v, 'z', 1, sa, sb, Y0, Y1, [h for h in hb_ if sa < h[0] and h[1] < sb], 2.0, *BR)
    for (ua, ub, ya, yb) in holes:
        window(v, 'z', 1, ua, ub, ya, yb, 4, 4, 0.25, BR, FR, SL, lit=lit(0.35))
    pdoor(v, 'z', 1, 10.4, 11.35, Y0, 2.6, DOORG_C, BR)
    # Batı alnı (−x): iki pencere, kapı, küçük pencere; alın üçgeninde panjur
    holes = [(-5.3, -3.9, 1.5, 2.9), (-2.1, -0.7, 1.5, 2.9), (4.6, 5.4, 1.7, 2.6)]
    facade(v, 'x', -1, -D2, D2, Y0, Y1, holes + [(2.2, 3.15, Y0, 2.6)], 3.0, *BR)
    gable(v, 'x', -1, -D2, D2, Y1, 10.1, 3.0, *BR)
    for (ua, ub, ya, yb) in holes:
        window(v, 'x', -1, ua, ub, ya, yb, 2 if ub - ua > 1 else 1, 3 if yb - ya > 1.2 else 2, 0.25, BR, FR, SL, lit=lit(0.4))
    pdoor(v, 'x', -1, 2.2, 3.15, Y0, 2.6, DOORG_C, BR)
    vent(v, 'x', -1, -0.45, 0.45, 8.0, 8.8, CREAM_C, PWOOD)
    # Doğu alnı (+x): kulenin iki yanında (z 1–5 kulenin arkasında); iki pencere
    holes = [(-5.3, -3.9, 1.5, 2.9), (-2.1, -0.7, 1.5, 2.9)]
    facade(v, 'x', 1, -D2, 1.0, Y0, Y1, holes, 4.0, *BR)
    facade(v, 'x', 1, 5.0, D2, Y0, Y1, [], 4.0, *BR)
    gp = 3.2 / 7.0
    wall_poly(v, 'x', 1, [(-D2, Y1), (1.0, Y1), (1.0, 10.1 - gp), (0.0, 10.1)], 4.0, *BR)
    wall_poly(v, 'x', 1, [(5.0, Y1), (D2, Y1), (5.0, 10.1 - 5.0 * gp)], 4.0, *BR)
    for (ua, ub, ya, yb) in holes:
        window(v, 'x', 1, ua, ub, ya, yb, 2, 3, 0.25, BR, FR, SL, lit=lit(0.4))
    # Çatı: kiremit (mahya x boyunca), saçak 0,5, alın 0,3; mahya kiremidi, alın tahtaları, oluk ve borular
    run, rise, t, EO, VO = D2, 3.2, 0.15, 0.5, 0.3
    for s in (-1, 1):
        ze = s * (D2 + EO)
        for (sa, sb) in ((-W2 - VO, 0.0), (0.0, W2 + VO)):
            ytop = roof_slab(v, 'z', s, run, EO, Y1, rise, t, sa, sb, 0.16, TILE_C, TILE)
            fbox(v, 'z', s, sa, sb, ytop(ze) - 0.36, ytop(ze) - 0.12, EO - 0.03, EO, CREAM_C, PWOOD)
            tube(v, [(sa, ytop(ze) - 0.3, s * (D2 + EO + 0.09)), (sb, ytop(ze) - 0.3, s * (D2 + EO + 0.09))], 0.075,
                 IRON_C, IRON, n=8, det=False)
        for sx in (-1, 1):
            # Alın tahtası (bargeboard): çatının alın kenarında
            xb = sx * (W2 + VO)
            poly = [(0.0, ytop(0.0) + 0.03), (ze, ytop(ze) + 0.03), (ze, ytop(ze) - 0.24), (0.0, ytop(0.0) - 0.24)]
            prism(v, poly, xb, xb + sx * 0.04, 'zy', CREAM_C, PWOOD)
            downpipe(v, sx * (W2 - 0.35), s * D2, 0, s, ytop(ze) - 0.6, Y0, gut=(sx * (W2 - 0.35), ytop(ze) - 0.36, s * (D2 + EO + 0.09)))
    for sx in (-1, 1):
        cyl(v, (sx * (W2 + VO) / 2, ytop(0.0) + 0.02, 0.0), 0.13, W2 + VO, 'x', TILE_C, TILE, n=8, aux=(1.0, 0.0, 0.0))
    # Mahyada panjurlu havalandırma feneri (motor dumanı), arka yüzde tuğla baca
    boxr(v, -0.95, 0.95, 10.05, 10.85, -0.5, 0.5, CREAM_C, PWOOD, bev=0.01)
    for s in (-1, 1):
        for k in range(4):
            y = 10.2 + k * 0.16
            box(v, (0.0, y, s * 0.51), (1.7, 0.15, 0.02), CREAM_C, PWOOD, M=Rot(0, -s * math.radians(40), 0), det=True)
    prism(v, [(-0.7, 10.85), (0.7, 10.85), (0.0, 11.2)], -1.1, 1.1, 'zy', TILE_C, TILE, aux=(1.0, 0.0, 0.0))
    boxr(v, -6.45, -5.55, 8.3, 11.2, 3.15, 4.05, BRICK_C, BRICK, bev=0.01, aux=(16.0, 0.0, 0.0))
    boxr(v, -6.52, -5.48, 11.2, 11.32, 3.08, 4.12, CONC_C, CONC, bev=0.015)
    for k, dx in enumerate((-0.2, 0.2)):
        vcyl(v, -6.0 + dx, 11.32, 11.7 + 0.05 * k, 3.6, 0.1, POT_C, BRICK, n=8, r2=0.085, det=True, aux=(16.0, 0.0, 0.0))
    # Kapı lambası (oyunun ışığı (0, 5,2, −7,4)) ve yangın çanı (iki kapı arasındaki ayakta)
    boxr(v, -0.08, 0.08, 5.1, 5.3, -7.16, -7.12, IRON_C, IRON, det=True)
    sphere(v, (0.0, 5.2, -7.2), 0.11, 0xFFF0C8, LENS, n=10, m=6, sc=(1, 1, 0.55), det=True, glow=1.0)
    boxr(v, 3.74, 3.86, 4.25, 4.75, -7.08, -7.0, IRON_C, IRON, det=True)
    tube(v, [(3.8, 4.7, -7.04), (3.8, 4.7, -7.38)], 0.025, IRON_C, IRON, n=5, det=True)
    lathe(v, (3.8, 4.66, -7.38), (0, 1, 0), [(0.0, 0.0), (0.06, 0.0), (0.09, -0.05), (0.11, -0.17), (0.15, -0.25), (0.0, -0.25)],
          BRASS_C, STEEL, n=12, det=True, aux=(4.0, 0.0, 0.0))
    # Hortum kulesi (ortası 14, 3): tuğla, 15 m; dört yanda üstte panjurlu kurutma açıklığı, doğuda kapı ve iki küçük pencere,
    # yanlarda birer pencere; beton saçak bandı, kiremit piramit çatı, tepelik
    W2, D2, CX, CZ = 2.0, 2.0, 14.0, 3.0
    LV = (12.6, 14.4)
    for (ax, s, fid) in (('x', 1, 5.0), ('z', -1, 6.0), ('z', 1, 7.0), ('x', -1, 8.0)):
        holes = [(-0.8, 0.8, *LV)]
        y0 = 7.8 if (ax, s) == ('x', -1) else 0.0
        if (ax, s) == ('x', 1):
            win = [(-0.35, 0.35, 5.5, 6.6), (-0.35, 0.35, 9.4, 10.5)]
            holes += [(-0.55, 0.55, 0.0, 2.2)] + win
        elif ax == 'z':
            win = [(-0.35, 0.35, 8.0, 9.0)]
            holes += win
        else:
            win = []
        facade(v, ax, s, -2.0, 2.0, y0, 15.0, holes, fid, *BR)
        louvre(v, ax, s, -0.8, 0.8, *LV, 0.3, BR, CREAM_C, PWOOD)
        for (ua, ub, ya, yb) in win:
            window(v, ax, s, ua, ub, ya, yb, 1, 2, 0.22, BR, FR, SL, lit=0.0)
        if (ax, s) == ('x', 1):
            pdoor(v, 'x', 1, -0.55, 0.55, 0.0, 2.2, RED_C, BR, light=False)
            fbox(v, 'x', 1, -0.75, 0.75, 2.2, 2.42, -0.02, 0.1, CONC_C, CONC, bev=0.015)
    W2, D2, CX, CZ = 12.0, 7.0, 0.0, 0.0
    boxr(v, 11.7, 16.3, 15.0, 15.35, 0.7, 5.3, CONC_C, CONC, bev=0.03)
    pyramid(v, 14.0, 15.35, 3.0, 2.4, 17.2, TILE_C, TILE, aux=(2.0, 0.0, 0.0), drop=0.08)
    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        tube(v, [(14.0 + sx * 2.4, 15.38, 3.0 + sz * 2.4), (14.0, 17.22, 3.0)], 0.06, TILE_C, TILE, n=6, det=False)
    vcyl(v, 14.0, 17.15, 17.5, 3.0, 0.05, IRON_C, IRON, n=6, det=True)
    sphere(v, (14.0, 17.55, 3.0), 0.08, IRON_C, IRON, n=8, m=5, det=True)
    # Yangın ihbar direği (kod: −12,5, −10; önlük betonu 0,3): kırmızı döküm ayak, camlı başlık, küçük çatı
    px, pz = -12.5, -10.0
    lathe(v, (px, 0.3, pz), (0, 1, 0), [(0.0, 0.0), (0.2, 0.0), (0.2, 0.1), (0.13, 0.2), (0.1, 1.45), (0.13, 1.52), (0.0, 1.52)],
          RED_C, IRON, n=12)
    boxr(v, px - 0.18, px + 0.18, 1.82, 2.32, pz - 0.15, pz + 0.15, RED_C, IRON, bev=0.02)
    boxr(v, px - 0.11, px + 0.11, 1.95, 2.2, pz - 0.165, pz - 0.15, GLASS_C, GLASS, det=True)
    pyramid(v, px, 2.32, pz, 0.21, 2.52, RED_C, IRON)


def kisla(v):
    """Baraka (barrack 42 × 9): ahşap gövde (beton kaide 0,45; duvar 0,45–3,25, bindirme tahta), keçe beşik çatı (mahya z boyunca,
    çıtalı), uzun yanlarda 12'şer pencere, kapı doğuda (+x) ortada (saçaklı, basamaklı), soba borusu (−1,35, −12,6)."""
    global W2, D2, CX, CZ
    W2, D2, CX, CZ = 4.5, 21.0, 0.0, 0.0
    CUR[0] = 'kisla'
    rng = random.Random(57)
    lit = lambda p: 1.0 if rng.random() < p else 0.0
    Y0, Y1 = 0.45, 3.25
    BD, FR = (BOARD_C, BOARD), (CREAM_C, PWOOD)
    plinth_ring(v, -4.7, 4.7, -21.2, 21.2, 0.26, 0.0, Y0, CONC_C, CONC)
    WZ = [-19.2, -16.0, -12.8, -9.6, -6.4, -3.2, 3.2, 6.4, 9.6, 12.8, 16.0, 19.2]
    WY = (1.55, 2.55)
    for s in (-1, 1):
        holes = [(z - 0.5, z + 0.5, *WY) for z in WZ]
        if s > 0:
            holes.append((-0.55, 0.55, Y0, 2.55))
        for (sa, sb) in ((-D2, -11.2), (-11.2, -1.6), (-1.6, 1.6), (1.6, 11.2), (11.2, D2)):
            facade(v, 'x', s, sa, sb, Y0, Y1, [h for h in holes if sa < h[0] and h[1] < sb], 1.0 if s < 0 else 2.0, *BD)
        for z in WZ:
            window(v, 'x', s, z - 0.5, z + 0.5, *WY, 2, 3, 0.1, BD, FR, FR, lit=lit(0.5), fw=0.05, trim=FR)
    pdoor(v, 'x', 1, -0.55, 0.55, Y0, 2.55, DOORG_C, BD, rev=0.1, light=False)
    for s in (-1, 1):
        facade(v, 'z', s, -W2, W2, Y0, Y1, [], 3.0 if s < 0 else 4.0, *BD)
        gable(v, 'z', s, -W2, W2, Y1, Y1 + 1.6, 3.0 if s < 0 else 4.0, *BD)
        vent(v, 'z', s, -0.35, 0.35, 3.55, 4.25, CREAM_C, PWOOD, n=4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            boxr(v, sx * 4.5 - 0.06, sx * 4.5 + 0.06, Y0, Y1, sz * 21.0 - 0.06, sz * 21.0 + 0.06, BOARD_C, BOARD, det=True,
                 aux=(5.0, 0.0, 0.0))
    # Çatı: keçe, çıtalı (bindirme şeritlerin üstünde), saçak 0,45; mahya örtüsü, saçak ve alın tahtaları
    run, rise, t, EO = W2, 1.6, 0.12, 0.45
    ang = math.atan2(rise, run)
    for s in (-1, 1):
        for (sa, sb) in ((-D2 - EO, -10.7), (-10.7, 0.0), (0.0, 10.7), (10.7, D2 + EO)):
            ytop = roof_slab(v, 'x', s, run, EO, Y1, rise, t, sa, sb, 0.12, FELT_C, FELT)
        xe = s * (W2 + EO)
        L = math.hypot(W2 + EO, ytop(0.0) - ytop(xe))
        z = -D2 - EO + 0.45
        while z < D2 + EO - 0.2:
            box(v, (xe / 2, (ytop(0.0) + ytop(xe)) / 2 + 0.02, z), (L, 0.045, 0.06), FELT_C, FELT, M=Rot(0, 0, -s * ang), det=True,
                aux=(1.0, 0.0, 0.0))
            z += 0.9
        for (sa, sb) in ((-D2 - EO, -10.7), (-10.7, 0.0), (0.0, 10.7), (10.7, D2 + EO)):
            boxr(v, xe - s * 0.03, xe, ytop(xe) - 0.3, ytop(xe) - 0.08, sa, sb, BOARD_C, BOARD, aux=(5.0, 0.0, 0.0))
        for sz in (-1, 1):
            zb = sz * (D2 + EO)
            poly = [(0.0, ytop(0.0) + 0.03), (xe, ytop(xe) + 0.03), (xe, ytop(xe) - 0.22), (0.0, ytop(0.0) - 0.22)]
            prism(v, poly, zb, zb + sz * 0.035, 'xy', BOARD_C, BOARD, aux=(5.0, 0.0, 0.0))
    for (sa, sb) in ((-D2 - EO, -10.7), (-10.7, 0.0), (0.0, 10.7), (10.7, D2 + EO)):
        cyl(v, (0.0, ytop(0.0) + 0.0, (sa + sb) / 2), 0.09, sb - sa, 'z', FELT_C, FELT, n=6, aux=(2.0, 0.0, 0.0))
    # Kapı: saçak (keçe, dirsekli), iki basamak; yanında yangın kovası askısı
    prism(v, [(-0.9, 2.82), (0.9, 2.82), (0.0, 3.12)], 4.5, 5.35, 'zy', FELT_C, FELT)
    for sz in (-1, 1):
        prism(v, [(4.5, 2.8), (5.2, 2.8), (4.5, 2.35)], sz * 0.8 - 0.03, sz * 0.8 + 0.03, 'xy', BOARD_C, BOARD, det=True,
              aux=(5.0, 0.0, 0.0))
    boxr(v, 4.7, 5.45, 0.0, 0.22, -0.8, 0.8, CONC_C, CONC, bev=0.015)
    boxr(v, 4.7, 5.05, 0.22, Y0, -0.7, 0.7, CONC_C, CONC, bev=0.015)
    fbox(v, 'x', 1, 1.4, 2.8, 1.72, 1.86, 0.0, 0.04, RED_C, PWOOD, det=True)
    for k in range(3):
        z = 1.65 + k * 0.45
        lathe(v, (4.6, 1.7, z), (0, 1, 0), [(0.0, -0.3), (0.1, -0.3), (0.13, 0.0), (0.0, 0.0)], RED_C, IRON, n=10, det=True)
    # Soba borusu: çatı yakası, boru, şapka
    sx_, sz_ = -1.35, -12.6
    yr = ytop(sx_)
    lathe(v, (sx_, yr - 0.05, sz_), (0, 1, 0), [(0.3, 0.0), (0.13, 0.12), (0.13, 0.13)], FELT_C, IRON, n=10, det=True,
          out=(0.0, -0.5, 0.0))
    vcyl(v, sx_, yr - 0.1, 5.7, sz_, 0.11, IRON_C, IRON, n=10)
    cyl(v, (sx_, 5.83, sz_), 0.24, 0.12, 'y', IRON_C, IRON, n=10, r2=0.02)
    for k in range(3):
        a = k * 2 * math.pi / 3
        tube(v, [(sx_ + 0.1 * math.cos(a), 5.68, sz_ + 0.1 * math.sin(a)), (sx_ + 0.16 * math.cos(a), 5.79, sz_ + 0.16 * math.sin(a))],
             0.012, IRON_C, IRON, n=4, det=True)


def su_kulesi(v):
    """Su kulesi (waterTower h 16, r 4,2): dört çelik ayak (±2,94; I kesit), üç katta kuşak ve çapraz gergi, depo altında kirişler,
    perçinli silindir depo (16–21,46), dibinde ızgaralı balkon ve korkuluk, alçak külah çatı (23,14), tepelikte kırmızı engel
    lambası, batıda yerden balkona ve depodan çatıya merdiven, ortada dolum borusu."""
    global W2, D2, CX, CZ
    W2, D2, CX, CZ = 4.2, 4.2, 0.0, 0.0
    CUR[0] = 'su_kulesi'
    H, R = 16.0, 4.2
    d = R * 0.7
    TT = H + R * 1.3
    legs = [(-d, -d), (d, -d), (d, d), (-d, d)]
    for (lx, lz) in legs:
        boxr(v, lx - 0.55, lx + 0.55, -0.2, 0.45, lz - 0.55, lz + 0.55, CONC_C, CONC, bev=0.04)
        boxr(v, lx - 0.3, lx + 0.3, 0.45, 0.49, lz - 0.3, lz + 0.3, LEG_C, STEEL, det=True)
        for sz in (-1, 1):
            boxr(v, lx - 0.18, lx + 0.18, 0.49, H - 0.4, lz + sz * 0.155, lz + sz * 0.18, LEG_C, STEEL)
        boxr(v, lx - 0.012, lx + 0.012, 0.49, H - 0.4, lz - 0.155, lz + 0.155, LEG_C, STEEL)
    for yk in (4.0, 8.0, 12.0):
        for z in (-d, d):
            boxr(v, -d, d, yk - 0.11, yk + 0.11, z - 0.05, z + 0.05, LEG_C, STEEL)
        for x in (-d, d):
            boxr(v, x - 0.05, x + 0.05, yk - 0.11, yk + 0.11, -d, d, LEG_C, STEEL)
    for z in (-d, d):
        boxr(v, -d - 0.2, d + 0.2, H - 0.42, H - 0.02, z - 0.1, z + 0.1, LEG_C, STEEL)
    for x in (-d, d):
        boxr(v, x - 0.1, x + 0.1, H - 0.42, H - 0.02, -d - 0.2, d + 0.2, LEG_C, STEEL)
    boxr(v, -R + 0.3, R - 0.3, H - 0.38, H - 0.02, -0.1, 0.1, LEG_C, STEEL)
    boxr(v, -0.1, 0.1, H - 0.38, H - 0.02, -R + 0.3, R - 0.3, LEG_C, STEEL)
    for (y0, y1) in ((0.6, 4.0), (4.0, 8.0), (8.0, 12.0), (12.0, H - 0.42)):
        for k in range(4):
            (ax_, az_), (bx_, bz_) = legs[k], legs[(k + 1) % 4]
            tube(v, [(ax_, y0, az_), (bx_, y1, bz_)], 0.022, LEG_C, STEEL, n=5, det=True)
            tube(v, [(bx_, y0, bz_), (ax_, y1, az_)], 0.022, LEG_C, STEEL, n=5, det=True)
            mx, mz = (ax_ + bx_) / 2, (az_ + bz_) / 2
            box(v, (mx, (y0 + y1) / 2, mz), (0.12, 0.12, 0.12), LEG_C, STEEL, det=True)
    # Depo: perçinli sac silindir (dikiş ve perçinler dokuda), düz taban
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(0.0, H), (R, H), (R, TT)], TANK_C, TANK, n=40, out=(0.0, H + 2.7, 0.0))
    # Balkon: ızgara döşeme, dirsekler, korkuluk (dikme, iki kuşak, süpürgelik)
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R, H + 0.12), (R + 0.62, H + 0.12), (R + 0.62, H - 0.02), (R, H - 0.02)], LEG_C, STEEL,
          n=40, closed=True, aux=(3.0, 0.0, 0.0))
    for k in range(16):
        a = (k + 0.5) / 16 * 2 * math.pi
        c, sn = math.cos(a), math.sin(a)
        tube(v, [(c * (R + 0.02), H - 0.5, sn * (R + 0.02)), (c * (R + 0.55), H - 0.04, sn * (R + 0.55))], 0.03, LEG_C, STEEL, n=4, det=True)
        vcyl(v, c * (R + 0.56), H + 0.12, H + 1.12, sn * (R + 0.56), 0.022, LEG_C, STEEL, n=5, det=True)
    for y in (H + 0.62, H + 1.1):
        torus(v, (0.0, y, 0.0), (0, 1, 0), R + 0.56, 0.025, LEG_C, STEEL, n=40, m=4, det=True)
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R + 0.6, H + 0.12), (R + 0.6, H + 0.24)], LEG_C, STEEL, n=40, det=True,
          out=(0.0, H + 0.18, 0.0))
    # Çatı: kenarı taşan alçak külah, tepelik (havalandırma), kırmızı engel lambası
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R * 1.05, TT - 0.06), (R * 1.05, TT), (0.0, TT + R * 0.4)], TANK_C, TANK,
          n=40, aux=(1.0, 0.0, 0.0), out=(0.0, TT - 1.0, 0.0))
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R, TT - 0.06), (R * 1.05, TT - 0.06)], TANK_C, TANK, n=40, facing=(0, -1, 0),
          aux=(1.0, 0.0, 0.0))
    ta = TT + R * 0.4
    vcyl(v, 0.0, ta - 0.08, ta + 0.25, 0.0, 0.18, LEG_C, STEEL, n=10)
    cyl(v, (0.0, ta + 0.31, 0.0), 0.26, 0.12, 'y', LEG_C, STEEL, n=10, r2=0.04)
    vcyl(v, 0.0, ta + 0.36, ta + 0.42, 0.0, 0.05, IRON_C, IRON, n=8, det=True)
    sphere(v, (0.0, ta + 0.47, 0.0), 0.075, 0xB02418, LENS, n=8, m=5, det=True)
    # Merdivenler: yerden balkona (x −4,5: balkonu deler; kuşaklara dirsekli), depo duvarından çatı kenarına
    lx = -4.5
    for sz in (-1, 1):
        boxr(v, lx - 0.03, lx + 0.03, 0.0, H + 1.1, sz * 0.24 - 0.01, sz * 0.24 + 0.01, LEG_C, STEEL, det=True)
    y = 0.3
    while y < H + 0.9:
        boxr(v, lx - 0.012, lx + 0.012, y - 0.012, y + 0.012, -0.24, 0.24, LEG_C, STEEL, det=True)
        y += 0.3
    for yk in (4.0, 8.0, 12.0):
        tube(v, [(lx, yk, 0.0), (-d, yk, 0.0)], 0.03, LEG_C, STEEL, n=4, det=True)
    tx = -(R + 0.22)
    for sz in (-1, 1):
        boxr(v, tx - 0.025, tx + 0.025, H + 0.12, TT + 0.5, 1.0 + sz * 0.22 - 0.01, 1.0 + sz * 0.22 + 0.01, LEG_C, STEEL, det=True)
    y = H + 0.4
    while y < TT + 0.35:
        boxr(v, tx - 0.012, tx + 0.012, y - 0.012, y + 0.012, 0.78, 1.22, LEG_C, STEEL, det=True)
        y += 0.3
    # Dolum borusu (ortada, yerden depo tabanına), flanşlar, dipte vana çarkı; depoda seviye göstergesi
    vcyl(v, 0.0, 0.0, H - 0.38, 0.0, 0.2, IRON_C, IRON, n=10)
    for yk in (4.4, 8.4, 12.4):
        vcyl(v, 0.0, yk - 0.03, yk + 0.03, 0.0, 0.27, IRON_C, IRON, n=10, det=True)
    torus(v, (0.0, 1.1, 0.32), (0, 0, 1), 0.2, 0.02, RED_C, IRON, n=12, m=4, det=True)
    tube(v, [(0.0, 1.1, 0.2), (0.0, 1.1, 0.32)], 0.025, IRON_C, IRON, n=4, det=True)
    boxr(v, -0.11, 0.11, H + 0.4, TT - 0.4, R + 0.015, R + 0.05, 0x9A9482, PWOOD, det=True)
    boxr(v, -0.2, 0.2, H + 2.6, H + 2.7, R + 0.05, R + 0.09, RED_C, IRON, det=True)


# ---------------------------------------------------------------- kar örtüsü (yalnız kışın çizilir; aynı atlasta)
def plane_snow(v, O, U, Wd, N, u0, u1, w0, w1, cu, cw, hfn, keep=None, det=False, warp=None, skirt=(True, True)):
    """Eğik düzlemde kar: köşe = O + u·U + w·Wd + N·h(u, w); keep(u, w) hücre ortasında doğruysa; dış kenarlarda düzleme etek.
    warp(u, w) → (u', w'): ızgara parametre uzayında kurulur, düzlemde başka biçime (üçgen) yerleşir; h parametreyle çağrılır.
    skirt: u0 ve u1 uçlarında etek (parça parça kurulan örtünün iç uçlarında yok)."""
    O, U, Wd, N = Vector(O), Vector(U).normalized(), Vector(Wd).normalized(), Vector(N).normalized()
    nu = max(1, int(round((u1 - u0) / cu)))
    nw = max(1, int(round((w1 - w0) / cw)))
    us = [u0 + (u1 - u0) * i / nu for i in range(nu + 1)]
    ws = [w0 + (w1 - w0) * j / nw for j in range(nw + 1)]
    kept = [[keep is None or keep((us[i] + us[i + 1]) / 2, (ws[j] + ws[j + 1]) / 2) for j in range(nw)] for i in range(nu)]
    bm = bmesh.new()
    top, low = {}, {}

    def at(i, j):
        return warp(us[i], ws[j]) if warp else (us[i], ws[j])

    def T(i, j):
        if (i, j) not in top:
            uu, ww = at(i, j)
            top[(i, j)] = bm.verts.new(O + U * uu + Wd * ww + N * hfn(us[i], ws[j]))
        return top[(i, j)]

    def Lw(i, j):
        if (i, j) not in low:
            uu, ww = at(i, j)
            low[(i, j)] = bm.verts.new(O + U * uu + Wd * ww - N * 0.01)
        return low[(i, j)]
    tops, skirts = [], []
    for i in range(nu):
        for j in range(nw):
            if kept[i][j]:
                tops.append(bm.faces.new((T(i, j), T(i + 1, j), T(i + 1, j + 1), T(i, j + 1))))
    k = lambda i, j: 0 <= i < nu and 0 <= j < nw and kept[i][j]
    for i in range(nu):
        for j in range(nw):
            if not kept[i][j]:
                continue
            for (di, dj, a, b) in ((-1, 0, (i, j), (i, j + 1)), (1, 0, (i + 1, j + 1), (i + 1, j)), (0, -1, (i + 1, j), (i, j)),
                                   (0, 1, (i, j + 1), (i + 1, j + 1))):
                if (i + di < 0 and not skirt[0]) or (i + di >= nu and not skirt[1]):
                    continue
                if not k(i + di, j + dj):
                    skirts.append((bm.faces.new((T(*a), Lw(*a), Lw(*b), T(*b))), U * di + Wd * dj))
    for f in tops:
        f.normal_update()
        if f.normal.dot(N) < 0:
            f.normal_flip()
    for (f, out) in skirts:
        f.normal_update()
        if f.normal.dot(out) < 0:
            f.normal_flip()
    v.put(bm, SNOW_C, SNOW, det=det)


def slope_h(u0, u1, w0, w1, h, seed, edge=0.3, lip=0.35):
    """Çatı yüzünde kar kalınlığı: alın kenarlarında ve saçak dudağında yuvarlanır, mahyaya doğru incelir, hafif dalgalı."""
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.3) for _ in range(4)]

    def f(u, w):
        eu = min(u - u0, u1 - u)
        ew = w1 - w
        k = (1.0 if eu > edge else max(0.0, eu / edge) ** 0.5) * (1.0 if ew > lip else max(0.0, ew / lip) ** 0.45)
        n = 0.16 * math.sin(u * 1.3 + ph[0]) * math.sin(w * 2.1 + ph[1]) + 0.09 * math.sin(u * 4.7 + w * 3.3 + ph[2])
        hh = h * (1 + n) * (0.4 + 0.6 * min(1.0, (w - w0) / 0.9))
        return max(0.012, hh * k)
    return f


def sill_snow(v, name):
    for (obj, ax, pl, s, ua, ub, yb, rev) in SILLS:
        if obj != name or ub - ua > 3.0:
            continue
        y0, y1 = yb + 0.075, yb + 0.12
        w0, w1 = pl + s * (-rev + 0.03), pl + s * 0.055
        if ax == 'x':
            boxr(v, min(w0, w1), max(w0, w1), y0, y1, ua + 0.03, ub - 0.03, SNOW_C, SNOW, bev=0.02, det=True)
        else:
            boxr(v, ua + 0.03, ub - 0.03, y0, y1, min(w0, w1), max(w0, w1), SNOW_C, SNOW, bev=0.02, det=True)


def itfaiye_kar(v):
    # Çatının iki yüzü (baca, fener ve kulenin değdiği yer dışı), kulenin piramit çatısı, lentolar, denizlikler, ihbar direği
    run, rise, t, EO, VO, Y1 = 7.0, 3.2, 0.15, 0.5, 0.3, 6.9
    P_ = rise / run
    k_ = math.sqrt(1 + P_ * P_)
    yr = Y1 + t + run * P_
    for s in (-1, 1):
        O = (0.0, yr, 0.0)
        U = (1.0, 0.0, 0.0)
        Wd = (0.0, -P_, s * 1.0)
        N = (0.0, 1.0, s * P_)
        u0, u1 = -12.25, 12.25
        w0, w1 = 0.16, (run + EO) * k_ + 0.1

        def keep(u, w, s=s):
            z = s * w / k_
            if abs(u) < 1.05 and abs(z) < 0.6:
                return False
            if -6.55 < u < -5.45 and 3.05 < z < 4.15:
                return False
            if u > 11.9 and 0.9 < z < 5.1:
                return False
            return True
        hf = slope_h(u0, u1, w0, w1, 0.17, 11 + s)
        for (sa, sb, sk) in ((u0, 0.0, (True, False)), (0.0, u1, (False, True))):
            plane_snow(v, O, U, Wd, N, sa, sb, w0, w1, 0.62, 0.5, hf, keep, skirt=sk)
    # Hortum kulesinin piramit çatısı (37,6°): dört üçgen, ince; ızgara üçgene oturur (s −1…1 enine, t tepeden saçağa)
    apex = Vector((14.0, 17.2, 3.0))
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        base = Vector((14.0 + dx * 2.4, 15.35, 3.0 + dz * 2.4))
        Wd = base - apex
        L = Wd.length
        U = Vector((dz, 0.0, -dx)) if dx else Vector((1.0, 0.0, 0.0))
        N = Wd.normalized().cross(U.normalized())
        if N.y < 0:
            N = -N
        hw = 2.4 - 0.07

        def warp(s, t, L=L, hw=hw):
            return s * t * hw, t * (L + 0.06)

        def hf(s, t, L=L, hw=hw):
            de = (1 - abs(s)) * t * hw
            dl = (1 - t) * (L + 0.06)
            k = min(1.0, de / 0.15) ** 0.5 * min(1.0, dl / 0.25) ** 0.45
            return max(0.012, 0.09 * k * (0.55 + 0.45 * min(1.0, t * L / 0.8)))
        plane_snow(v, apex, U, Wd, N, -1.0, 1.0, 0.07, 1.0, 0.25, 0.155, hf, None, warp=warp)
    for (a, b) in ((-10.6, -4.6), (-3.0, 3.0), (4.6, 10.6)):
        boxr(v, a - 0.48, b + 0.48, 5.4, 5.46, -7.11, -7.0, SNOW_C, SNOW, bev=0.02, det=True)
    boxr(v, 11.72, 16.28, 15.35, 15.4, 0.72, 0.78, SNOW_C, SNOW, det=True)
    boxr(v, -6.5, -5.5, 11.32, 11.4, 3.1, 4.1, SNOW_C, SNOW, bev=0.03, det=True)
    sill_snow(v, 'itfaiye')
    pyramid(v, -12.5, 2.36, -10.0, 0.2, 2.57, SNOW_C, SNOW, det=True)


def kisla_kar(v):
    # Çatının iki yüzü (soba borusu dışı), kapı saçağı, kaide sekisi, denizlikler, basamaklar
    run, rise, t, EO, Y1 = 4.5, 1.6, 0.12, 0.45, 3.25
    P_ = rise / run
    k_ = math.sqrt(1 + P_ * P_)
    yr = Y1 + t + run * P_
    for s in (-1, 1):
        O = (0.0, yr + 0.02, 0.0)
        U = (0.0, 0.0, 1.0)
        Wd = (s * 1.0, -P_, 0.0)
        N = (s * P_, 1.0, 0.0)
        u0, u1 = -21.4, 21.4
        w0, w1 = 0.1, (run + EO) * k_ + 0.1

        def keep(u, w, s=s):
            x = s * w / k_
            return not (abs(x + 1.35) < 0.3 and abs(u + 12.6) < 0.3)
        hf = slope_h(u0, u1, w0, w1, 0.15, 21 + s)
        for (sa, sb, sk) in ((u0, -10.7, (True, False)), (-10.7, 0.0, (False, False)), (0.0, 10.7, (False, False)),
                             (10.7, u1, (False, True))):
            plane_snow(v, O, U, Wd, N, sa, sb, w0, w1, 1.0, 0.45, hf, keep, skirt=sk)
    plane_snow(v, (4.5, 3.14, 0.0), (1, 0, 0), (0, -0.3, 0.9), (0, 0.9, 0.3), 0.02, 0.83, 0.05, 0.98, 0.3, 0.3,
               lambda u, w: 0.07, None, det=True)
    plane_snow(v, (4.5, 3.14, 0.0), (1, 0, 0), (0, -0.3, -0.9), (0, 0.9, -0.3), 0.02, 0.83, 0.05, 0.98, 0.3, 0.3,
               lambda u, w: 0.07, None, det=True)
    for s in (-1, 1):
        for (sa, sb) in ((-21.18, -10.6), (-10.6, 0.0), (0.0, 10.6), (10.6, 21.18)):
            boxr(v, s * 4.51, s * 4.69, 0.45, 0.5, sa, sb, SNOW_C, SNOW, bev=0.02, det=True)
        boxr(v, -4.69, 4.69, 0.45, 0.5, s * 21.01, s * 21.19, SNOW_C, SNOW, bev=0.02, det=True)
    boxr(v, 5.06, 5.43, 0.22, 0.27, -0.78, 0.78, SNOW_C, SNOW, bev=0.02, det=True)
    sill_snow(v, 'kisla')


def su_kulesi_kar(v):
    # Külah çatı (kenarda yuvarlak dudak), balkon döşemesi, temeller, kuşakların üstü
    H, R = 16.0, 4.2
    TT = H + R * 1.3
    ta = TT + R * 0.4
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R * 1.05 + 0.05, TT - 0.01), (R * 1.05 + 0.04, TT + 0.05), (R * 1.05 - 0.15, TT + 0.15),
                                          (0.5, ta - 0.5 * 0.4 / 1.05 + 0.1), (0.3, ta - 0.3 * 0.4 / 1.05 + 0.04)], SNOW_C, SNOW, n=40,
          out=(0.0, TT - 2.0, 0.0))
    lathe(v, (0.0, 0.0, 0.0), (0, 1, 0), [(R + 0.03, H + 0.12), (R + 0.58, H + 0.12), (R + 0.56, H + 0.17), (R + 0.3, H + 0.2),
                                          (R + 0.05, H + 0.18)], SNOW_C, SNOW, n=40, closed=True)
    d = R * 0.7
    for (lx, lz) in ((-d, -d), (d, -d), (d, d), (-d, d)):
        boxr(v, lx - 0.53, lx + 0.53, 0.45, 0.51, lz - 0.53, lz + 0.53, SNOW_C, SNOW, bev=0.03, det=True)
    for yk in (4.0, 8.0, 12.0):
        for z in (-d, d):
            boxr(v, -d + 0.2, d - 0.2, yk + 0.11, yk + 0.15, z - 0.045, z + 0.045, SNOW_C, SNOW, det=True)
        for x in (-d, d):
            boxr(v, x - 0.045, x + 0.045, yk + 0.11, yk + 0.15, -d + 0.2, d - 0.2, SNOW_C, SNOW, det=True)


PARTS = [('itfaiye', itfaiye), ('itfaiye_kar', itfaiye_kar), ('kisla', kisla), ('kisla_kar', kisla_kar),
         ('su_kulesi', su_kulesi), ('su_kulesi_kar', su_kulesi_kar)]
if ONLY:
    PARTS = [p for p in PARTS if p[0] in ONLY]
# Kar örtüleri kendi yerinde pişer, altında yapının pişmeyen gölge kopyası (yazın yapının ortam gölgesi kardan etkilenmesin)
WITH = {}
OCCL = {'itfaiye_kar': 'itfaiye', 'kisla_kar': 'kisla', 'su_kulesi_kar': 'su_kulesi'}
NO_LOD = set()


# Görünüşler (Blender ekseni: +Y oyunun −z'si, yani itfaiyenin kapı yüzü)
VIEWS = (('a', Vector((0.9, 1.3, 0.55))), ('b', Vector((-1.0, -0.9, 0.9))), ('c', Vector((1.2, -0.7, 0.5))),
         ('d', Vector((-1.1, 0.8, 0.45))))

objs = []
FACE_INFO = {}
parts = {}
extras = {}
cursor = 0.0
spot = {}
for name, fn in PARTS:
    v = Part(name)
    fn(v)
    parts[name] = v
    extras.update(v.extra)
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[0], -p[2], p[1]) for p in v.V], [], v.F)
    me.update()
    nf = len(me.polygons)
    assert nf == len(v.F), (name, nf, len(v.F))
    nl = len(me.loops)
    lt = np.zeros(nf, np.int64)
    me.polygons.foreach_get('loop_total', lt)
    loop_face = np.repeat(np.arange(nf), lt)
    lv = np.zeros(nl, np.int64)
    me.loops.foreach_get('vertex_index', lv)
    fcol = np.array([lin_hex(c) for c in v.fcol], np.float32)
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.concatenate([fcol[loop_face], np.ones((nl, 1), np.float32)], 1).ravel())
    at_ = me.attributes.new('cls', 'FLOAT', 'CORNER')
    at_.data.foreach_set('value', np.array(v.fcls, np.float32)[loop_face])
    gl = me.attributes.new('glow', 'FLOAT', 'CORNER')
    gl.data.foreach_set('value', np.array(v.fglow, np.float32)[loop_face])
    A = np.array(v.A, np.float32)
    xa = me.color_attributes.new('aux', 'FLOAT_COLOR', 'CORNER')
    xa.data.foreach_set('color', np.concatenate([A[lv], np.ones((nl, 1), np.float32)], 1).ravel())
    dt = me.attributes.new('det', 'INT', 'FACE')
    dt.data.foreach_set('value', np.array(v.fdet, np.int32))
    FACE_INFO[name] = (np.array(v.fcls, np.int32), np.array(v.fdet, np.int32))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(38))
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    Vn = np.array(v.V, np.float32)
    ext = float(max(np.ptp(Vn[:, 0]), np.ptp(Vn[:, 2]))) if len(Vn) else 1.0
    if name in WITH and WITH[name][0] in spot:
        bx, by = spot[WITH[name][0]]
        ob.location = (bx, 0, WITH[name][1])
    else:
        bx = cursor + ext / 2 + 2.0
        cursor = bx + ext / 2 + 2.0
        ob.location = (bx, 0, 0)
    spot[name] = (ob.location.x, ob.location.z)
    objs.append(ob)
    log('PARCA', name, 'ucgen', sum(len(p.vertices) - 2 for p in me.polygons), 'genislik', round(ext, 1))

# Pişirilmeyen gölge kopyaları: tente_2..4 kendi gövdesinin altında
occluders = []
for t, g in OCCL.items():
    if t in spot and g in parts:
        src = bpy.data.objects[g]
        oc = bpy.data.objects.new(f'golge_{t}', src.data)
        scene.collection.objects.link(oc)
        oc.location = (spot[t][0], 0, 0)
        occluders.append(oc)

if SHAPE:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_cavity = True
    scene.display.shading.show_backface_culling = True
    for o in objs:
        o.data.color_attributes.active_color = o.data.color_attributes['col']
    scene.render.resolution_x, scene.render.resolution_y = 800, 560
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    bpy.context.view_layer.update()
    for o in objs:
        for o2 in objs + occluders:
            o2.hide_render = o2 is not o
        # Yapının ortası, dört çapraz yandan (a: ön sağ (itfaiyenin kapıları), b: arka sol yüksekten, c: arka sağ, d: ön sol)
        bb = [Vector(c) for c in o.bound_box]
        ctr = o.location + sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 4.0)
        for view, d in VIEWS:
            cam.location = ctr + d.normalized() * size * 1.9
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'sekil_{o.name}_{view}.png')
            bpy.ops.render.render(write_still=True)
    log('BITTI (sekil)')
    sys.exit(0)

# ---------------------------------------------------------------- yumuşak yüz işareti (köşe normali yüz normalinden sapar)
for o in objs:
    me = o.data
    nl = len(me.loops)
    cn = np.zeros(nl * 3, np.float32)
    me.corner_normals.foreach_get('vector', cn)
    cn = cn.reshape(-1, 3)
    fn = np.zeros(len(me.polygons) * 3, np.float32)
    me.polygons.foreach_get('normal', fn)
    fn = fn.reshape(-1, 3)
    lt = np.zeros(len(me.polygons), np.int64)
    me.polygons.foreach_get('loop_total', lt)
    lf = np.repeat(np.arange(len(me.polygons)), lt)
    dev = np.einsum('ij,ij->i', cn, fn[lf])
    sm = np.zeros(len(me.polygons), np.float32)
    np.maximum.at(sm, lf, (dev < math.cos(math.radians(4))).astype(np.float32))
    sa = me.attributes.new('smooth', 'FLOAT', 'CORNER')
    sa.data.foreach_set('value', sm[lf])

# ---------------------------------------------------------------- UV: hepsi tek dokuda, yüz türüne göre yoğunluk
WT = {PLASTER: 1.0, CONC: 0.7, STEEL: 0.7, GLASS: 0.6, FELT: 0.6, WOOD: 1.0, BRICK: 1.0, IRON: 0.6, PWOOD: 0.8, DARK: 0.5,
      SNOW: 0.45, RAIL: 0.6, LENS: 0.4, TILE: 0.8, BOARD: 1.0, TANK: 0.85}
UV_ANGLE, UV_MARGIN, UV_SHAPE, UV_MM = (float(UVT[0]), float(UVT[1]), UVT[2], UVT[3]) if UVT else (60.0, 0.001, 'CONCAVE', 'FRACTION')


def face_weights(o):
    cls_, det_ = FACE_INFO[o.name]
    nr = np.zeros(len(o.data.polygons) * 3, np.float32)
    o.data.polygons.foreach_get('normal', nr)
    w = np.array([WT.get(int(c), 1.0) for c in cls_], np.float32)
    w[det_ > 0] = np.minimum(w[det_ > 0], 0.5)
    w[nr.reshape(-1, 3)[:, 2] < -0.6] = 0.3
    return np.round(w, 2)


def uv_poly_area(uvl, p):
    pts = [uvl[li].uv for li in p.loop_indices]
    a = 0.0
    for k in range(1, len(pts) - 1):
        a += abs((pts[k][0] - pts[0][0]) * (pts[k + 1][1] - pts[0][1]) - (pts[k + 1][0] - pts[0][0]) * (pts[k][1] - pts[0][1])) / 2
    return a


FW = {o.name: face_weights(o) for o in objs}
bpy.ops.object.select_all(action='DESELECT')
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
for wt in sorted({float(x) for o in objs for x in np.unique(FW[o.name])}, reverse=True):
    bpy.ops.object.mode_set(mode='EDIT')
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            f.select_set(bool(abs(FW[o.name][f.index] - wt) < 1e-4))
        bmesh.update_edit_mesh(o.data)
    bpy.ops.uv.smart_project(angle_limit=math.radians(UV_ANGLE), island_margin=UV_MARGIN, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    ua = ga = 0.0
    for o in objs:
        uvl = o.data.uv_layers.active.data
        for p in o.data.polygons:
            if abs(FW[o.name][p.index] - wt) < 1e-4:
                ua += uv_poly_area(uvl, p)
                ga += p.area
    k = wt * math.sqrt(ga / max(ua, 1e-12)) * 0.01
    for o in objs:
        uvl = o.data.uv_layers.active.data
        for p in o.data.polygons:
            if abs(FW[o.name][p.index] - wt) < 1e-4:
                for li in p.loop_indices:
                    uvl[li].uv = (uvl[li].uv[0] * k, uvl[li].uv[1] * k)
    log('UV tur', wt, 'yuzey', round(ga, 1), 'm2')


def uv_islands(bm, uvl):
    """Yüzleri UV adalarına ayırır (kenarın iki yüzdeki UV'si aynıysa aynı ada)."""
    par = list(range(len(bm.faces)))

    def fnd(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    bm.faces.ensure_lookup_table()
    for e in bm.edges:
        lf = e.link_loops
        if len(lf) != 2:
            continue
        a, b = lf
        if (a[uvl].uv - b.link_loop_next[uvl].uv).length < 1e-7 and (a.link_loop_next[uvl].uv - b[uvl].uv).length < 1e-7:
            ra, rb = fnd(a.face.index), fnd(b.face.index)
            if ra != rb:
                par[ra] = rb
    groups = {}
    for f in bm.faces:
        groups.setdefault(fnd(f.index), []).append(f)
    return list(groups.values())


# Halka biçimli adalar (su kulesinin balkonu ve karı) sekiz dilime bölünür: yerleştirici halkanın içini boş bırakıyordu.
# Dolgusu UV kutusunun %35'inden az, kutusu 2 m'den büyük ada (panayir.py ile aynı kural).
n_ring = 0
for o in objs:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uvl = bm.loops.layers.uv.active
    for fs in uv_islands(bm, uvl):
        if len(fs) < 8:
            continue
        us = [l[uvl].uv for f in fs for l in f.loops]
        x0, x1 = min(u.x for u in us), max(u.x for u in us)
        y0, y1 = min(u.y for u in us), max(u.y for u in us)
        box = (x1 - x0) * (y1 - y0)
        if box < 4e-4:
            continue
        area = 0.0
        for f in fs:
            pts = [l[uvl].uv for l in f.loops]
            for k in range(1, len(pts) - 1):
                area += abs((pts[k].x - pts[0].x) * (pts[k + 1].y - pts[0].y) - (pts[k + 1].x - pts[0].x) * (pts[k].y - pts[0].y)) / 2
        if area / box > 0.35:
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for f in fs:
            c = Vector((0.0, 0.0))
            for l in f.loops:
                c += l[uvl].uv
            c /= len(f.loops)
            k = int((math.atan2(c.y - cy, c.x - cx) + math.pi) / (2 * math.pi) * 8) % 8
            for l in f.loops:
                l[uvl].uv = l[uvl].uv + Vector((3.0 * (k + 1), 0.0))
        n_ring += 1
    bm.to_mesh(o.data)
    bm.free()
log('UV halka', n_ring)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(margin=UV_MARGIN, rotate=True, shape_method=UV_SHAPE, margin_method=UV_MM)
bpy.ops.object.mode_set(mode='OBJECT')
uv_area = geo_area = full_uv = full_geo = 0.0
for o in objs:
    uvl = o.data.uv_layers.active.data
    for d in uvl:
        d.uv = (0.004 + d.uv[0] * 0.992, 0.004 + d.uv[1] * 0.992)
    for p in o.data.polygons:
        a = uv_poly_area(uvl, p)
        uv_area += a
        geo_area += p.area
        if FW[o.name][p.index] == 1.0:
            full_uv += a
            full_geo += p.area
DENS = math.sqrt(full_uv * TEX * TEX / max(full_geo, 1e-6))
log('UV', 'yuzey', round(geo_area, 1), 'm2, atlas dolulugu', round(uv_area * 100, 1), '%, tam yogunluk', round(DENS, 1), 'px/m',
    '(aci', UV_ANGLE, 'pay', UV_MARGIN, UV_SHAPE, UV_MM, ')')
if UVT:
    # Ada sayısı ve en büyük adaların UV kutusu (parça başına)
    tot = 0
    big = []
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        groups = uv_islands(bm, uvl)
        tot += len(groups)
        for fs in groups:
            us = [l[uvl].uv for f in fs for l in f.loops]
            w = max(u.x for u in us) - min(u.x for u in us)
            h = max(u.y for u in us) - min(u.y for u in us)
            big.append((w * h, round(w, 3), round(h, 3), o.name, len(fs)))
        bm.free()
    big.sort(reverse=True)
    log('ADA', tot, 'en buyukler', big[:12])
    sys.exit(0)

# ---------------------------------------------------------------- pişirme yardımcıları (arac.py ile aynı yol)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.render.bake.margin = 8
scene.world = scene.world or bpy.data.worlds.new('W')


def img(name, fill=(0, 0, 0, 0)):
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=True)
    im.generated_color = fill
    im.colorspace_settings.name = 'Non-Color'
    return im


def assign(objects, target, build):
    for o in objects:
        mat = bpy.data.materials.new(f'b_{o.name}_{target.name}')
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        build(o, nt, out)
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.image = target
        nt.nodes.active = tn
        o.data.materials.clear()
        o.data.materials.append(mat)


def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def pixels(im):
    return np.array(im.pixels[:], np.float32).reshape(TEX, TEX, 4)


def bake_emit(name, fn):
    target = img(name)

    def build(o, nt, out):
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(em.outputs[0], out.inputs[0])
        fn(o, nt, em)
    assign(objs, target, build)
    select(objs)
    scene.cycles.samples = 1
    bpy.ops.object.bake(type='EMIT', margin=8)
    return pixels(target)


def obj_pos(o, nt, em):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'], em.inputs['Color'])


def geo_nrm(o, nt, em):
    g = nt.nodes.new('ShaderNodeNewGeometry')
    nt.links.new(g.outputs['Normal'], em.inputs['Color'])


def attr_fn(name, socket):
    def f(o, nt, em):
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = name
        nt.links.new(a.outputs[socket], em.inputs['Color'])
    return f


def id_fn(o, nt, em):
    em.inputs['Color'].default_value = (1, 0, 0, 1)


# Gölge kopyaları ortam gölgesinde görünür, emisyon pişirmesine girmez (seçili değiller)
Pp = bake_emit('pos', obj_pos)
Np = bake_emit('nrm', geo_nrm)
Cp = bake_emit('renk', attr_fn('col', 'Color'))
Kp = bake_emit('sinif', attr_fn('cls', 'Fac'))
Sp = bake_emit('yumusak', attr_fn('smooth', 'Fac'))
Xp = bake_emit('aux', attr_fn('aux', 'Color'))
Gp = bake_emit('isik', attr_fn('glow', 'Fac'))
Ip = bake_emit('kapsam', id_fn)
# Nesne kimliği (boya kuralları yapıya göre): parçaların sırası
OI = {o.name: i + 1 for i, o in enumerate(objs)}


def oid_fn(o, nt, em):
    em.inputs['Color'].default_value = (float(OI[o.name]), 0, 0, 1)


Op = bake_emit('nesne', oid_fn)
log('HARITALAR')
smooth = Sp[..., 0] > 0.5
cover = Ip[..., 3] > 0.5
cls = np.rint(Kp[..., 0]).astype(np.int32) * cover
x, y, z = Pp[..., 0], Pp[..., 2], -Pp[..., 1]
nx, ny, nz = Np[..., 0], Np[..., 2], -Np[..., 1]
C = Cp[..., :3].copy()
AX = Xp[..., :3].copy()
GL = Gp[..., 0].copy()
oid = np.rint(Op[..., 0]).astype(np.int32) * cover
del Sp, Ip, Kp, Cp, Xp, Gp, Op

# ---------------------------------------------------------------- normal haritası: kenar yuvarlatma (Bevel), teğet uzayı
nrm_img = img('normal', (0.5, 0.5, 1, 1))


def bevel_build(o, nt, out):
    bs = nt.nodes.new('ShaderNodeBsdfDiffuse')
    bv = nt.nodes.new('ShaderNodeBevel')
    bv.samples = 12
    bv.inputs['Radius'].default_value = 0.012
    nt.links.new(bv.outputs['Normal'], bs.inputs['Normal'])
    nt.links.new(bs.outputs[0], out.inputs[0])


assign(objs, nrm_img, bevel_build)
select(objs)
scene.cycles.samples = 16
bpy.ops.object.bake(type='NORMAL', margin=8, normal_space='TANGENT')
NT = pixels(nrm_img)[..., :3] * 2 - 1
NT = np.where((cover & ~smooth)[..., None], NT, np.array([0, 0, 1], np.float32))
edge = np.clip((1 - NT[..., 2]) / 0.12, 0, 1)
log('NORMAL')

# ---------------------------------------------------------------- ortam gölgesi (yer düzlemiyle) ve gökyüzü görüşü (kar için)
bpy.ops.mesh.primitive_plane_add(size=1, location=(cursor / 2, 0, 0))
ground = bpy.context.active_object
ground.scale = (cursor + 40, 60, 1)
ground.name = 'yer'


def bake_ao(dist, samples):
    scene.world.light_settings.distance = dist
    scene.cycles.samples = samples
    target = img(f'ao_{dist}', (1, 1, 1, 1))
    assign(objs, target, lambda o, nt, out: None)
    select(objs)
    bpy.ops.object.bake(type='AO', margin=8)
    return np.clip(pixels(target)[..., 0], 0, 1)


AO = bake_ao(0.7, 48)
AOS = bake_ao(0.06, 24)
SKY = bake_ao(5.0, 24)
ground.hide_render = True
log('AO')


# ---------------------------------------------------------------- gürültü (değer gürültüsü, 3B)
def hash3(ix, iy, iz):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def vnoise(px, py, pz):
    ix, iy, iz = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64), np.floor(pz).astype(np.int64)
    fx, fy, fz = px - ix, py - iy, pz - iz
    sx, sy, sz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (sx if dx else 1 - sx) * (sy if dy else 1 - sy) * (sz if dz else 1 - sz)
                out = out + w * hash3(ix + dx, iy + dy, iz + dz)
    return out


def fbm(px, py, pz, oct=4):
    s, a, t = 1.0, 0.5, 0.0
    for _ in range(oct):
        t = t + a * vnoise(px * s, py * s, pz * s)
        s *= 2.03
        a *= 0.5
    return t / (1 - 0.5 ** oct)


def sm(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def tint(mask, k):
    """Maskeli yerde rengi k ile çarp (k dizi ya da sayı)."""
    global C
    k = np.broadcast_to(np.asarray(k, np.float32), mask.shape)
    C = np.where(mask[..., None], C * k[..., None], C)


def setc(mask, rgb, k=1.0):
    global C
    C = np.where(mask[..., None], mix(C, np.asarray(rgb, np.float32), k), C)


# ---------------------------------------------------------------- boya (üs yapıları: itfaiye, baraka, su kulesi)
# Konumlar nesnenin kendi ekseninde (parca ile aynı); nesne kimliği oid (OI: ad → kimlik). Doku yoğunluğu DENS px/m:
# tuğla sırası ~2,5 px, bu yüzden ince çizgiler kutu süzgeçli (fband), yoksa titrer.
Hh = np.zeros((TEX, TEX), np.float32)
glow = np.where(cover, GL, 0.0)
xo = x + 37.3 * oid
n1 = fbm(xo * 2.3 + 3.1, y * 2.3, z * 2.3, 3)
n2 = fbm(xo * 9 + 1.7, y * 9, z * 9, 3)
n3 = fbm(xo * 31 + 0.3, y * 31, z * 31, 2)
nL = fbm(xo * 0.35 + 7.7, y * 0.35, z * 0.35, 3)
na = np.argmax(np.abs(np.stack([nx, ny, nz], 0)), 0)
SUN = np.array([0.42, 0.78, 0.46], np.float32)
SUN /= np.linalg.norm(SUN)
dsun = nx * SUN[0] + ny * SUN[1] + nz * SUN[2]
side = np.abs(ny) < 0.5
u_h = np.where(na == 0, z, x)
fid = np.rint(AX[..., 0]).astype(np.int32)
oi64 = oid.astype(np.int64)
na64 = na.astype(np.int64)
SNW = lin_hex(0xF4F7FA)
O_IT = cover & (oid == OI.get('itfaiye', -9))
O_KS = cover & (oid == OI.get('kisla', -9))
O_SU = cover & (oid == OI.get('su_kulesi', -9))
PX = 1.0 / DENS


def fband(t, a, w):
    """Birim aralıkta [0, a) dolu desenin t çevresinde w genişliğinde (aynı birimde) kutu süzgeçli ortalaması (0..1)."""
    w = np.maximum(w, 1e-4)

    def I(s):
        f = np.floor(s)
        return f * a + np.minimum(s - f, a)
    return np.clip((I(t + w / 2) - I(t - w / 2)) / w, 0, 1)


def sill_streaks(m):
    """Denizlik altından inen yağmur izi (0..1), yalnız m içinde."""
    st = np.zeros_like(x)
    sline = sm(0.46, 0.76, fbm(u_h * 7.0 + fid * 13.1 + oid * 5.3, y * 0.55, fid * 3.7 + 0.5, 3))
    for (obj, ax_, pl, s_, ua, ub, yb, rev) in SILLS:
        nn = nx if ax_ == 'x' else nz
        on = m & (oid == OI.get(obj, -9)) & (np.abs((x if ax_ == 'x' else z) - pl) < 0.06) & (nn * s_ > 0.5)
        if not on.any():
            continue
        uu = z if ax_ == 'x' else x
        inu = sm(ua - 0.3, ua + 0.05, uu) * (1 - sm(ub - 0.05, ub + 0.3, uu))
        dy = yb - y
        fall = np.where(dy > 0, np.exp(-dy / (1.0 if ub - ua < 3 else 0.6)), 0.0)
        st = np.maximum(st, np.where(on, inu * fall * (0.3 + 0.7 * sline), 0.0))
    return st


# Tuğla (itfaiye gövdesi, hortum kulesi, baca): yarım kaymalı sıra (0,225 × 0,075), tuğla başına ton, yer yer koyu yanmış ya da
# açık tuğla, girintili derz; dipte koyu mühendislik tuğlası kuşağı ve nem, saçak altında kir, denizlik altından yağmur izi,
# tuz çiçeği; bacanın tepesinde is, baca külahları pişmiş toprak
m = cover & (cls == BRICK)
pot = m & (fid == 16) & (y > 11.3)
mb = m & ~pot
wall = mb & side
bh, bl = 0.075, 0.225
row = np.floor(y / bh)
off = (row % 2) * 0.5 * bl
bi = np.floor((u_h + off) / bl)
r64, b64 = row.astype(np.int64), bi.astype(np.int64)
hb = hash3(b64 + 11, r64, na64 + 7 * oi64)
hb2 = hash3(b64 + 401, r64 + 7, na64 + 3)
mr = fband(y / bh, 0.13, PX / bh)
mh = fband((u_h + off) / bl, 0.045, PX / bl)
mk = np.where(wall, 1 - (1 - mr) * (1 - mh), 0.0)
tint(wall, (0.8 + 0.3 * hb) * (0.94 + 0.1 * n2))
setc(wall & (hb2 > 0.92), lin_hex(0x4E2E2A), 0.5 * (1 - mk))
setc(wall & (hb2 < 0.05), lin_hex(0xB06A48), 0.35 * (1 - mk))
eng = wall & (y < 0.85)
setc(eng, lin_hex(0x3E3034), (0.5 + 0.15 * hb) * (1 - mk))
setc(wall, lin_hex(0xA8A194) * (0.9 + 0.15 * n2)[..., None], 0.85 * mk)
Hh = np.where(wall, Hh - 0.0035 * mk + 0.0008 * n3, Hh)
setc(wall & (y < 1.25), lin_hex(0x3A322C), 0.25 * (1 - sm(0.3, 1.25 + 0.25 * (n1 - 0.5), y)))
setc(wall & O_IT & (na == 2) & (y > 5.9) & (y < 6.95), lin_hex(0x3A2E28), 0.3 * sm(5.9, 6.95, y))
setc(wall & O_IT & (x > 11.95) & (y > 13.8) & (y < 15.0), lin_hex(0x3A2E28), 0.3 * sm(13.8, 15.0, y))
setc(wall & (AOS < 0.95), lin_hex(0x3A2E28), 0.35 * (1 - AOS))
st = sill_streaks(wall)
tint(wall, 1 - 0.25 * st)
setc(wall & (st > 0.05), lin_hex(0x6E6A60), 0.25 * st)
eff = wall & (sm(0.62, 0.8, n2 * 0.5 + nL * 0.3 + st * 0.6) > 0.4) & ((y < 1.6) | (st > 0.1))
setc(eff, lin_hex(0xC9C2B6), 0.3)
setc(mb & ~side, lin_hex(0x8A5A48), 0.4)
setc(mb & (fid == 16), lin_hex(0x1E1A18), 0.6 * sm(10.4, 11.2, y))
tint(pot, 0.85 + 0.2 * n2)
setc(pot, lin_hex(0x1A1614), 0.75 * sm(11.45, 11.72, y))

# Kiremit (itfaiye çatısı ve hortum kulesinin piramidi): oluklu kiremit (0,30 enine, 0,33 eğim boyunca), sıra başına bindirme
# gölgesi, kiremit başına ton, yer yer yeni ya da koyu kiremit, yosun ve liken; mahya (aux 1) yarım yuvarlak; saçak altı tahta
m = cover & (cls == TILE)
t_under = m & ((ny < -0.3) | ((fid == 2) & (np.abs(ny) < 0.3)))   # saçak altı ve piramidin alın tahtası
t_ridge = m & (fid == 1) & ~t_under
t_pyr = m & (fid == 2) & ~t_under
t_main = m & ~t_under & ~t_ridge & ~t_pyr
tl = t_main | t_pyr
k_roof = math.sqrt(1 + (3.2 / 7.0) ** 2)
k_pyr = 1.0 / math.sin(math.atan2(17.2 - 15.35, 2.4))
acr = np.where(t_main, x, np.where(np.abs(nx) > np.abs(nz), z - 3.0, x - 14.0))
slp = np.where(t_main, np.abs(z) * k_roof, (17.2 - y) * k_pyr)
TW, TG = 0.3, 0.33
ci = np.floor(slp / TG)
fc = (slp / TG) % 1
ph = (acr / TW) % 1
ti = np.floor(acr / TW)
ht = hash3(ti.astype(np.int64) + 3, ci.astype(np.int64), oi64 + 5 * fid.astype(np.int64))
prof = 0.5 - 0.5 * np.cos(2 * math.pi * ph)
lap = fband(slp / TG, 0.1, PX / TG)
Hh = np.where(tl, Hh + 0.012 * prof + 0.01 * fc, Hh)
tint(tl, (0.84 + 0.28 * ht) * (0.9 + 0.16 * prof) * (1 - 0.3 * lap))
setc(tl & (ht > 0.95), lin_hex(0xB8643E), 0.4)
setc(tl & (ht < 0.025), lin_hex(0x5A3428), 0.4)
setc(tl & (sm(0.6, 0.78, nL * 0.5 + n1 * 0.5) > 0.5), lin_hex(0x6A6E44), 0.3)
setc(tl & (n3 > 0.8), lin_hex(0xB9B38E), 0.35)
setc(tl & (AOS < 0.95), lin_hex(0x3A2A22), 0.3 * (1 - AOS))
rj = (x + 0.2) / 0.45
setc(t_ridge, lin_hex(0x9A938A), 0.6 * fband(rj, 0.06, PX / 0.45))
tint(t_ridge, 0.85 + 0.25 * hash3(np.floor(rj).astype(np.int64), oi64, 17))
setc(t_ridge & (n3 > 0.78), lin_hex(0xB9B38E), 0.3)
setc(t_under, lin_hex(0x4A3E34), 0.85)
tint(t_under, 1 - 0.35 * fband((np.abs(z) + 0.05) / 0.15, 0.1, PX / 0.15))

# Bindirme tahta (baraka): 0,15 m tahtalar (alt kenarı kalın, altında gölge çizgisi), tahta başına ton, şaşırtmalı ekler, damar,
# dipte sıçrama kiri, güneş gören yerde solma, denizlik altından açık iz; köşe, alın ve saçak tahtaları (aux 5) düz
m = cover & (cls == BOARD)
b_trim = m & ((fid == 5) | ~side)
wb = m & ~b_trim
BH = 0.15
tb = (y - 0.45) / BH
bf = tb % 1
br = np.floor(tb).astype(np.int64)
uj = u_h + hash3(br, oi64, 77) * 3.1
jw = 3.6 + 1.2 * hash3(br, oi64, 91)
bseg = np.floor(uj / jw).astype(np.int64)
hs = hash3(bseg + 5, br, oi64 + 3)
gr = fbm(uj * 0.8 + br * 1.7, y * 14.0, oid * 1.3 + 2.0, 3)
shd = fband(tb - 0.86, 0.14, PX / BH)
jn = fband(uj / jw, 0.03 / jw, PX / jw)
Hh = np.where(wb, Hh + 0.01 * (1 - bf) - 0.002 * jn, Hh)
tint(wb, (0.84 + 0.26 * hs) * (0.9 + 0.2 * gr) * (1 - 0.38 * shd) * (1 - 0.35 * jn))
setc(wb & (y < 1.1), lin_hex(0x3A322A), 0.3 * (1 - sm(0.45, 1.1, y)))
setc(wb, lin_hex(0x8A7A66), 0.22 * sm(0.55, 0.95, SKY) * sm(0.3, 0.8, nL))
st = sill_streaks(wb)
setc(wb & (st > 0.04), lin_hex(0x7A7064), 0.35 * st)
setc(wb & (AOS < 0.95), lin_hex(0x2A2420), 0.3 * (1 - AOS))
tint(b_trim, 0.88 + 0.16 * n2)
setc(b_trim & (edge > 0.3), lin_hex(0x7A6A58), 0.3 * edge)

# Keçe (baraka çatısı ve kapı saçağı): eğim boyunca 0,9 m şeritler (ekler çıtaların altında), şerit başına ton, kırışık, mineral
# tane, katran yaması, saçağa doğru yosun; alt yüz tahta; çıtalar (aux 1) katranlı tahta, mahya (aux 2) düz
m = cover & (cls == FELT)
f_under = m & (ny < -0.3)
bat = m & (fid == 1) & ~f_under
rdg = m & (fid == 2) & ~f_under
fe = m & ~bat & ~rdg & ~f_under
sid = np.floor((z + 21.0) / 0.9).astype(np.int64)
tint(fe, (0.86 + 0.2 * hash3(sid, oi64, 33)) * (0.9 + 0.14 * n2 + 0.06 * nL))
Hh = np.where(fe, Hh + 0.0025 * fbm(z * 3.0, x * 0.7 + 4.0, y * 0.7, 2), Hh)
setc(fe & (n3 > 0.78), lin_hex(0x8A8A86), 0.2)
patch = fe & (sm(0.62, 0.72, nL * 0.6 + n1 * 0.4) > 0.5)
setc(patch, lin_hex(0x1C1D20), 0.55)
Hh = np.where(patch, Hh + 0.0015, Hh)
setc(fe & O_KS & (y > 3.3), lin_hex(0x4E5540), 0.25 * sm(3.4, 4.9, np.abs(x)) * sm(0.4, 0.7, n1))
tint(bat, 0.75 + 0.2 * n2)
tint(rdg, 0.85 + 0.15 * n2)
setc(f_under, lin_hex(0x3A322A), 0.8)

# Depo (su kulesi): perçinli sac; yatay ekler 1,365 m, dikey ekler 2,2 m yayla şaşırtmalı; bindirme basamağı, perçin sırası,
# eklerden inen pas izi, leke, güneş gören yerde tebeşirlenme; alt yüz koyu ve paslı; çatı (aux 1) on altı dilim
m = cover & (cls == TANK)
k_roof_ = m & (fid == 1)
shell = m & ~k_roof_ & (ny > -0.5)
k_bot = m & ~k_roof_ & (ny <= -0.5)
Rt, Ht, PH, PW = 4.2, 16.0, 1.365, 2.2
tk_th = np.arctan2(z, x)
arc = tk_th * Rt
ty = (y - Ht) / PH
crs = np.floor(ty)
fyc = ty % 1
offc = (crs % 2) * 0.5 * PW
tv = (arc + offc) / PW
fva = tv % 1
hp = hash3(np.floor(tv).astype(np.int64) + 9, crs.astype(np.int64), oi64)
sh_ = fband(ty + 0.018 / PH, 0.036 / PH, PX / PH)
sv_ = fband(tv + 0.018 / PW, 0.036 / PW, PX / PW)
rh_ = fband(ty + 0.075 / PH, 0.05 / PH, PX / PH) + fband(ty - 0.025 / PH, 0.05 / PH, PX / PH)
rv_ = fband(tv + 0.075 / PW, 0.05 / PW, PX / PW) + fband(tv - 0.025 / PW, 0.05 / PW, PX / PW)
tint(shell, (0.9 + 0.14 * hp) * (0.94 + 0.1 * n2) * (1 - 0.2 * np.maximum(sh_, sv_)))
Hh = np.where(shell, Hh + 0.003 * (1 - fyc) + 0.002 * (1 - fva) + 0.0012 * np.minimum(rh_ + rv_, 1), Hh)
dseam = (crs + 1) * PH + Ht - y
rs = sm(0.55, 0.82, fbm(arc * 5.0 + 3.0, y * 0.35, oid * 2.1, 3))
setc(shell, lin_hex(0x7A4428), 0.45 * rs * np.exp(-dseam / 0.6))
setc(shell & (n2 > 0.55), lin_hex(0x6A3A22), 0.4 * np.maximum(sh_, sv_))
setc(shell & (sm(0.62, 0.8, nL * 0.6 + n1 * 0.4) > 0.5), lin_hex(0x5E625A), 0.25)
setc(shell, lin_hex(0x8E958A), 0.15 * sm(0.6, 0.95, SKY))
tint(k_bot, 0.65 + 0.2 * n2)
setc(k_bot & (n1 > 0.5), lin_hex(0x5A3420), 0.35)
rr = np.sqrt(x * x + z * z)
tsg = tk_th / (2 * math.pi) * 16
rf = k_roof_ & (ny > 0.2)
tint(rf, (0.88 + 0.16 * hash3(np.floor(tsg).astype(np.int64) + 1, oi64, 55)) * (0.94 + 0.1 * n2))
tint(rf, 1 - 0.3 * fband(tsg + 0.5 * 0.05 / np.maximum(rr * 2 * math.pi / 16, 0.05), 0.05 / np.maximum(rr * 2 * math.pi / 16, 0.05),
                         PX / np.maximum(rr * 2 * math.pi / 16, 0.05)))
Hh = np.where(rf, Hh + 0.003 * (tsg % 1), Hh)
setc(rf & (sm(0.55, 0.8, n2) > 0.4), lin_hex(0x7A4428), 0.3)
setc(rf & (rr > 4.0), lin_hex(0x6A3A22), 0.3 * sm(4.0, 4.41, rr))
tint(k_roof_ & (ny <= 0.2), 0.75)

# Boyalı çelik (pencere kasaları, su kulesinin ayakları, kirişleri, balkonu, merdivenleri): ton, kenarda astar, girintide pas,
# ayak diplerinde pas; balkon ızgarası (aux 3) 0,1 m göz; pirinç çan (aux 4) kararmış, kenarı parlak
m = cover & (cls == STEEL)
bell = m & (fid == 4)
ms = m & ~bell
tint(ms, 0.9 + 0.14 * n2)
setc(ms & (edge > 0.3), lin_hex(0x6B6E68), 0.35 * edge)
setc(ms & (sm(0.55, 0.8, n2 * 0.7 + (1 - AOS) * 0.8) > 0.3), lin_hex(0x6E3F22), 0.45)
setc(ms & O_SU & (y < 1.2), lin_hex(0x5A3420), 0.35 * (1 - sm(0.45, 1.2, y)))
grat = ms & (fid == 3) & (np.abs(ny) > 0.5)
hole = fband((x + 0.05) / 0.1 - 0.25, 0.75, PX / 0.1) * fband((z + 0.05) / 0.1 - 0.25, 0.75, PX / 0.1)
setc(grat, lin_hex(0x141616), 0.75 * hole)
Hh = np.where(grat, Hh - 0.004 * hole, Hh)
tint(bell, 0.9 + 0.2 * n2)
setc(bell & (n2 > 0.58), lin_hex(0x5A4A24), 0.45)
setc(bell & (edge > 0.3), lin_hex(0xD8B060), 0.4 * edge)

# Beton (denizlik, lento, kaide, saçak bandı, temel, basamak): ton ve gözenek, aşınmış açık kenar, üstte liken, dipte nem
m = cover & (cls == CONC)
tint(m, 0.87 + 0.12 * n2 + 0.07 * nL)
pit = m & (n3 > 0.74)
tint(pit, 0.8)
Hh = np.where(pit, Hh - 0.0015, Hh)
Hh = np.where(m, Hh + 0.0012 * n2, Hh)
setc(m & (edge > 0.3), lin_hex(0xC9C5BB), 0.3 * edge)
setc(m & (ny > 0.7) & (sm(0.6, 0.8, n2) > 0.3), lin_hex(0x9C9874), 0.22)
setc(m & (y < 0.45), lin_hex(0x5E5A50), 0.3 * np.clip(1 - y / 0.45, 0, 1) * (0.6 + 0.4 * n1))
setc(m & O_IT & side & (y > 5.0) & (y < 5.42), lin_hex(0x5E5A50), 0.25 * sm(0.4, 0.8, n1))
setc(m & (AOS < 0.96), lin_hex(0x5A564C), 0.3 * (1 - AOS))

# Ahşap kapılar: araç kapıları (aux 2) dikey lambri, kırmızı boya, kenarda ve dipte aşınma ve dökülme; öteki kapılar panolu
m = cover & (cls == WOOD)
fd = m & (fid == 2)
pdw = m & (fid != 2)
grain = fbm(u_h * 26 + 0.7, y * 1.1, oid * 2.3, 3)
gv_ = fband((u_h + 0.02) / 0.12, 0.07, PX / 0.12)
tint(fd, (0.86 + 0.14 * grain) * (1 - 0.3 * gv_))
Hh = np.where(fd, Hh - 0.002 * gv_, Hh)
setc(fd & (edge > 0.3), lin_hex(0x5A3A2E), 0.45 * edge)
chip = fd & (sm(0.7, 0.8, n2 * 0.6 + n3 * 0.4) > 0.5) & ((y < 1.2) | (edge > 0.2))
setc(chip, lin_hex(0x8A8478), 0.6)
setc(fd & (y < 0.9), lin_hex(0x3A2A22), 0.3 * (1 - sm(0.4, 0.9, y)))
tint(pdw, 0.86 + 0.16 * grain)
setc(pdw & (edge > 0.3), lin_hex(0x8A6A48), 0.4 * edge)
setc(pdw & (y < 1.1) & (n2 > 0.55), lin_hex(0x5E5444), 0.3)

# Cam: koyu iç; baraka pencerelerinin bir kısmında karartma perdesi ya da yarı inik stor, itfaiyenin atölye camlarının bir
# kısmında alt sıralar buzlu, ofis camlarında perde; araç kapısı camlarında (kimlik 0) içerisi belli belirsiz
m = cover & (cls == GLASS)
C = np.where(m[..., None], lin_hex(0x161D22) * (0.9 + 0.2 * n1)[..., None], C)
for (obj, wid, ax_, s_, ua, ub, ya, yb) in WINS:
    wm = m & (oid == OI.get(obj, -9)) & (fid == wid)
    if not wm.any():
        continue
    uu = z if ax_ == 'x' else x
    ru = np.clip((uu - ua) / max(ub - ua, 1e-3), 0, 1)
    rv = np.clip((y - ya) / max(yb - ya, 1e-3), 0, 1)
    if s_ < 0 and ax_ == 'z' or s_ > 0 and ax_ == 'x':
        ru = 1 - ru
    h = random.Random(f'{obj}:{wid}').random()
    big = ub - ua > 2.0
    if big and h < 0.35:
        C = np.where((wm & (rv < 0.5))[..., None], lin_hex(0x7E8682) * (0.9 + 0.1 * n2)[..., None], C)
    elif not big and h < 0.45:
        cc = lin_hex(0x3A3A30) if obj == 'kisla' and h < 0.3 else (lin_hex(0xB9AE96) if h < 0.32 else lin_hex(0x8C4E3A))
        cur = wm & ((ru < 0.2 + 0.05 * h) | (ru > 0.8 - 0.05 * h))
        C = np.where(cur[..., None], cc * (0.75 + 0.25 * np.cos(ru * 60))[..., None], C)
    elif not big and h < 0.7:
        C = np.where((wm & (rv > 0.6))[..., None], lin_hex(0xA8A08C) * (0.85 + 0.15 * np.cos(rv * 120))[..., None], C)
    C = np.where((wm & (rv > 0.9))[..., None], C * 0.55, C)
setc(m & O_IT & (fid == 0) & (y > 3.0), lin_hex(0x2A2E30), 0.35 * n1)
setc(m & (n3 > 0.62), lin_hex(0x4A5058), 0.12)

# Demir (boru, oluk, menteşe, kova, ihbar direği, vana): koyu boya, pas lekesi; soba borusunun tepesi isli
m = cover & (cls == IRON)
tint(m, 0.9 + 0.2 * n2)
setc(m & (sm(0.55, 0.8, n2) > 0.3), lin_hex(0x6A3A1E), 0.4)
setc(m & O_KS & (y > 5.2), lin_hex(0x1A1816), 0.55 * sm(5.2, 5.9, y))
# Krem boyalı ahşap (saçak, alın tahtası, panjur, havalandırma, baraka pencere kasası ve pervazı): dipte kir, girintide gri,
# yer yer dökülen boya
m = cover & (cls == PWOOD)
tint(m, 0.93 + 0.08 * n2)
setc(m & (y < 0.6), lin_hex(0x6E6656), 0.3 * np.clip(1 - y / 0.6, 0, 1))
setc(m & (AOS < 0.92), lin_hex(0x8A867A), 0.35 * (1 - AOS))
setc(m & side & (sm(0.72, 0.8, n2 * 0.6 + nL * 0.4) > 0.5), lin_hex(0x8A8070), 0.5)
m = cover & (cls == DARK)
tint(m, 0.85 + 0.25 * n2)
m = cover & (cls == LENS)
C = np.where(m[..., None], C * (0.7 + 0.5 * np.clip(dsun, 0, 1))[..., None], C)

# Kar (yalnız kışın çizilen örtü): beyaz, girintide mavimsi, ışıltılı tane, tümsekli
m = cover & (cls == SNOW)
C = np.where(m[..., None], SNW * (0.95 + 0.05 * n3)[..., None], C)
setc(m & (AOS < 0.92), lin_hex(0xC4D2E0), 0.55 * (1 - AOS))
setc(m & (AO < 0.8), lin_hex(0xC9D6E4), 0.4 * (1 - AO))
setc(m & (n3 > 0.8), np.array([1.0, 1.0, 1.0], np.float32), 0.6)
Hh = np.where(m, Hh + 0.006 * n2 + 0.002 * n3, Hh)

# Gök yansıması (G kanalı): cam ve fener camı
refl = np.where(cover & (cls == GLASS), 0.9, 0.0)
refl = np.where(cover & (cls == LENS), 0.5, refl)
col = np.where(cover[..., None], np.clip(C, 0, 1), np.clip(C, 0, 1)[cover].mean(0))
log('BOYA')

# ---------------------------------------------------------------- dokudaki kabartma → teğet normali (UV ekseninde türev)
pos = np.stack([x, y, z], -1)
gu = np.zeros_like(Hh)
gv = np.zeros_like(Hh)
step = 1.0 / DENS
du = np.linalg.norm(pos[:, 1:] - pos[:, :-1], axis=-1)
dv = np.linalg.norm(pos[1:, :] - pos[:-1, :], axis=-1)
okU = cover[:, 1:] & cover[:, :-1] & (du < step * 3)
okV = cover[1:, :] & cover[:-1, :] & (dv < step * 3)
gu[:, :-1] = np.where(okU, (Hh[:, 1:] - Hh[:, :-1]) * DENS, 0)
gv[:-1, :] = np.where(okV, (Hh[1:, :] - Hh[:-1, :]) * DENS, 0)
gu = np.clip(gu, -1.5, 1.5)
gv = np.clip(gv, -1.5, 1.5)
D = np.stack([-gu, -gv, np.ones_like(gu)], -1)
D /= np.linalg.norm(D, axis=-1, keepdims=True)
NB = np.stack([NT[..., 0] + D[..., 0], NT[..., 1] + D[..., 1], NT[..., 2] * D[..., 2]], -1)
NB /= np.linalg.norm(NB, axis=-1, keepdims=True)
NB = np.where(cover[..., None], NB, np.array([0, 0, 1], np.float32))


def save(name, arr, srgb=False):
    im = bpy.data.images.new(name, TEX, TEX, alpha=True, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    px = np.ones((TEX, TEX, 4), np.float32)
    px[..., :3] = arr
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(OUT, name)
    im.file_format = 'PNG'
    im.save()
    log('KAYIT', name, os.path.getsize(im.filepath_raw))
    return im


srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(np.clip(col, 0, 1), 1 / 2.4) - 0.055)
im_alb = save('us_albedo.png', np.clip(srgb, 0, 1), srgb=True)
NO = NB.copy()
NO[..., 1] *= -1
save('us_normal.png', NO * 0.5 + 0.5)
im_nrm_b = save('us_normal_blender.png', NB * 0.5 + 0.5)
aov = np.where(cover, 0.35 + 0.65 * AO * (0.8 + 0.2 * AOS), 1.0)
aov = np.where(cover & (glow > 0.5), np.maximum(aov, 0.85), aov)
im_ao = save('us_aos.png', np.stack([aov, refl, np.clip(glow, 0, 1)], -1))

# ---------------------------------------------------------------- uzak görünüş: küçük parçalar silinir, seyreltilir
bpy.data.objects.remove(ground, do_unlink=True)
for oc in occluders:
    bpy.data.objects.remove(oc, do_unlink=True)
lods = []
for o in objs:
    if o.name in NO_LOD:
        continue
    me = o.data.copy()
    me.name = o.name + '-lod'
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.faces.layers.int.get('det')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay]], context='FACES')
    bm.to_mesh(me)
    bm.free()
    lo = bpy.data.objects.new(o.name + '-lod', me)
    lo.location = o.location
    scene.collection.objects.link(lo)
    d1 = lo.modifiers.new('d1', 'DECIMATE')
    d1.decimate_type = 'DISSOLVE'
    d1.angle_limit = math.radians(5)
    d1.delimit = {'UV', 'SHARP'}
    d2 = lo.modifiers.new('d2', 'DECIMATE')
    d2.decimate_type = 'COLLAPSE'
    d2.ratio = 0.5
    dg = bpy.context.evaluated_depsgraph_get()
    ev = lo.evaluated_get(dg)
    m2 = bpy.data.meshes.new_from_object(ev)
    lo.modifiers.clear()
    lo.data = m2
    m2.name = o.name + '-lod'
    lods.append(lo)
    log('LOD', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), '->', sum(len(p.vertices) - 2 for p in m2.polygons))

# ---------------------------------------------------------------- dışa aktarım (Draco): parçalar kendi orijininde
for o in objs + lods:
    o.location = (0, 0, 0)
    o.data.materials.clear()
    for a in ('col', 'aux'):
        if a in o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[a])
    for a in ('cls', 'det', 'smooth', 'glow'):
        if a in o.data.attributes:
            o.data.attributes.remove(o.data.attributes[a])
bpy.ops.object.select_all(action='DESELECT')
for o in objs + lods:
    o.select_set(True)
glb = os.path.join(OUT, 'us.glb')
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
    export_texcoords=True, export_normals=True, export_vertex_color='NONE',
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
log('GLB', glb, os.path.getsize(glb))

# ---------------------------------------------------------------- önizleme (Cycles, doku ve normal haritasıyla)
if PREVIEW:
    mat = bpy.data.materials.new('onizleme')
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes['Principled BSDF']
    ta = nt.nodes.new('ShaderNodeTexImage')
    ta.image = im_alb
    tn = nt.nodes.new('ShaderNodeTexImage')
    tn.image = im_nrm_b
    tn.image.colorspace_settings.name = 'Non-Color'
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(ta.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = 0.75
    for o in objs + lods:
        o.data.materials.append(mat)
    bpy.ops.mesh.primitive_plane_add(size=120)
    fl = bpy.context.active_object
    fm = bpy.data.materials.new('zemin')
    fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.8, 0.82, 0.85, 1)
    fl.data.materials.append(fm)
    sun = bpy.data.objects.new('gunes', bpy.data.lights.new('gunes', 'SUN'))
    sun.data.energy = 3.0
    sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))
    scene.collection.objects.link(sun)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 640
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    for o in objs + lods:
        for o2 in objs + lods:
            o2.hide_render = o2 is not o
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ctr = sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 1.5)
        views = (('a', Vector((0.9, -1.3, 0.55))), ('b', Vector((-1.0, 0.9, 0.9)))) if not o.name.endswith('-lod') else (('a', Vector((0.9, -1.3, 0.55))),)
        for view, d in views:
            cam.location = ctr + d.normalized() * size * 1.2
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'on_{o.name}_{view}.png')
            bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update()
    for b in [o.name for o in objs if not o.name.endswith('_kar')]:
        ob = bpy.data.objects[b]
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        ctr = sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 4.0)
        for tag, show in (('yaz', {b}), ('kis', {b, b + '_kar'})):
            for o2 in objs + lods:
                o2.hide_render = o2.name not in show
            for view, d in VIEWS[:3]:
                cam.location = ctr + d.normalized() * size * 1.7
                cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
                scene.render.filepath = os.path.join(OUT, f'on_birlikte_{b}_{tag}_{view}.png')
                bpy.ops.render.render(write_still=True)
    log('ONIZLEME')
log('BITTI')
