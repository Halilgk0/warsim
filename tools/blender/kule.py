# Hava üssünün harekât kulesi (2026-12-18, erken erişim): render/structures.ts watchOffice'te kodla kurulan binanın Blender'da
# kurulan hâli (Orta ve Yüksek kalite). İki katlı sıvalı gövde (oyuk çelik pencereler, beton denizlikler, kat kuşağı, ahşap çift
# kapı ve saçağı, yağmur boruları, tuğla baca), balkonlu düz çatı (korkuluk, keçe), dış çelik merdiven ve sahanlığı, camlı
# kontrol odası (kayıtlar, saçaklı çatı, tepe feneri, rüzgârölçer, anten), işaret direği (seren, siyah toplar, gergi telleri) ve
# meteoroloji kafesi. Kış için ayrı kar örtüsü (kule_kar: çatıda ve kontrol odasının dibinde yığılan kar; denizlik, kuşak,
# basamak; kışın çizilir).
#   - Ölçüler kodla kurulan hâlinkiler: kodun lambaları (kapı lambası, tepe feneri) ve yılbaşı süsleri yerinde kalır.
#   - Tek doku: boya (sıva, yağmur izi, beton, keçe dikişi, tuğla örgüsü, pas, perdeli camlar), normal (Bevel + kabartma),
#     _aos: R ortam gölgesi, G camın gök yansıması, B gece yanan pencere (oyunda arch.ts archBakedMaterial pencere kipi).
#   - Uzak görünüş (-lod): küçük parçalar (det) silinir, seyreltilir.
#   blender --background --factory-startup --python tools/blender/kule.py -- <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b]
# Oyun ekseni (m): x yan, y yukarı, z ön (kapının yüzü +z). Taban y = 0. Blender (X, Y, Z) = (x, -z, y).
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
(PLASTER, CONC, STEEL, GLASS, FELT, WOOD, BRICK, IRON, PWOOD, DARK, SNOW, RAIL, LENS) = range(1, 14)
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


# ---------------------------------------------------------------- harekât kulesi: ölçüler structures.ts watchOffice'teki kodla
# kurulandan. Bağlar: korkuluk çizgisi ±8,75 × ±6,25 (üst boru 8,75; yılbaşı ampulleri 8,86'da), kontrol odası çatısı ±5,2 ×
# −4,7…3,7 (alt kenarı 11,0: ampuller), kapı lambası (0, 3,2, 6,5), tepe feneri (0, 11,7, −0,5).
W2, D2 = 8.0, 5.5            # gövdenin yarı boyları (x, z); duvar y 0,5–7,5
Y0, Y1 = 0.5, 7.5
SX, SZ = 8.8, 6.3            # çatı döşemesi (balkon) yarı boyları, y 7,5–7,8
TOP = 7.8
FELT_T = 7.83                # döşemenin keçe kaplaması
RX, RZ = 8.75, 6.25          # korkuluk çizgisi
VX, VZ0, VZ1 = 4.5, -4.0, 3.0  # kontrol odasının duvar çizgisi
STX0, STX1 = 8.95, 10.05     # dış merdiven (doğu yanı, +x)
ST_N, ST_R = 26, 0.3         # basamak sayısı ve rıht
ST_Z0 = 5.4                  # ilk basamağın ön kenarı (yerde)
ST_G = 0.32                  # basamak derinliği: sahanlığın ön kenarı ST_Z0 − 25·ST_G = −2,6
LZ0, LZ1 = -2.6, -3.9        # sahanlık (z)
MAST = (15.0, -8.5)          # işaret direği
MET = (-12.0, 9.5)           # meteoroloji kafesi
SILLS = []                   # (eksen, yön, ua, ub, ya): yağmur izi için (boyada)
WINS = []                    # pencere camının yeri (gece ışığı ve perde için kimlik)

PLASTER_C, CONC_C, FRAME_C, RAIL_C = 0xE2DBCB, 0xA9A59C, 0x3A4842, 0xE6E4DC
GLASS_C, FELT_C, DOOR_C, BRICK_C = 0x1C252C, 0x48494D, 0x40593F, 0x8E4E3A
IRON_C, WHITE_C, BLACK_C, POT_C = 0x2C2F32, 0xEDEBE4, 0x1A1B1D, 0xA25A3A


def fbox(v, ax, s, u0, u1, y0, y1, e0, e1, col, cls, bev=0.0, det=False, glow=0.0, aux=None):
    """Duvara göre kutu: ax 'x' (yüz x = s·W2, u = z) ya da 'z' (yüz z = s·D2, u = x); e duvar yüzünden dışa (m)."""
    d = W2 if ax == 'x' else D2
    w0, w1 = s * (d + e0), s * (d + e1)
    if ax == 'x':
        boxr(v, w0, w1, y0, y1, u0, u1, col, cls, bev, det=det, glow=glow, aux=aux)
    else:
        boxr(v, u0, u1, y0, y1, w0, w1, col, cls, bev, det=det, glow=glow, aux=aux)


def wpt(ax, s, u, y, e):
    d = W2 if ax == 'x' else D2
    w = s * (d + e)
    return (w, y, u) if ax == 'x' else (u, y, w)


def orient(bm, out):
    o = Vector(out)
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(o) < 0:
            f.normal_flip()


def facade(v, ax, s, u0, u1, y0, y1, holes, fid):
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
    v.put(bm, PLASTER_C, PLASTER, aux=(fid, 0.0, 0.0))


def reveal(v, ax, s, ua, ub, ya, yb, rev, bottom=True):
    """Açıklığın iç yan yüzleri (sıva): sol, sağ, üst (ve alt) — açıklığın ortasına bakar."""
    bm = bmesh.new()
    sides = [((ua, ya), (ua, yb)), ((ub, yb), (ub, ya)), ((ua, yb), (ub, yb))] + ([((ub, ya), (ua, ya))] if bottom else [])
    for (p, q) in sides:
        bm.faces.new([bm.verts.new(wpt(ax, s, *a)) for a in ((p[0], p[1], 0.0), (q[0], q[1], 0.0), (q[0], q[1], -rev), (p[0], p[1], -rev))])
    c = Vector(wpt(ax, s, (ua + ub) / 2, (ya + yb) / 2, -rev / 2))
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(c - f.calc_center_median()) < 0:
            f.normal_flip()
    v.put(bm, PLASTER_C, PLASTER, aux=(9.0, 0.0, 0.0))


def window(v, ax, s, ua, ub, ya, yb, cols=3, rows=3, rev=0.2, lit=0.0, wid=0):
    """Oyuk çelik pencere: iç yanlar, cam (gece ışığı lit), dış çerçeve, kayıtlar, beton denizlik."""
    reveal(v, ax, s, ua, ub, ya, yb, rev, bottom=False)
    bm = bmesh.new()
    e = -rev + 0.02
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, e)) for (u, y) in ((ua, ya), (ub, ya), (ub, yb), (ua, yb))])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, GLASS_C, GLASS, glow=lit, aux=(float(wid), 0.0, 0.0))
    fw, e0, e1 = 0.06, -rev, -rev + 0.05
    fbox(v, ax, s, ua, ua + fw, ya, yb, e0, e1, FRAME_C, STEEL)
    fbox(v, ax, s, ub - fw, ub, ya, yb, e0, e1, FRAME_C, STEEL)
    fbox(v, ax, s, ua, ub, yb - fw, yb, e0, e1, FRAME_C, STEEL)
    fbox(v, ax, s, ua, ub, ya, ya + fw, e0, e1, FRAME_C, STEEL)
    for k in range(1, cols):
        u = ua + (ub - ua) * k / cols
        fbox(v, ax, s, u - 0.017, u + 0.017, ya + fw, yb - fw, e0 + 0.005, e1 - 0.012, FRAME_C, STEEL, det=True)
    for k in range(1, rows):
        y = ya + (yb - ya) * k / rows
        fbox(v, ax, s, ua + fw, ub - fw, y - 0.017, y + 0.017, e0 + 0.005, e1 - 0.012, FRAME_C, STEEL, det=True)
    # Denizlik: açıklığın altında, dışa 6 cm taşar
    fbox(v, ax, s, ua - 0.09, ub + 0.09, ya - 0.075, ya, -rev, 0.065, CONC_C, CONC, bev=0.01)
    SILLS.append((ax, s, ua, ub, ya - 0.075))
    WINS.append((ax, s, ua, ub, ya, yb, lit))


def door(v, ax, s, ua, ub, ya, yb, rev=0.25):
    """Çift kanatlı ahşap kapı (pano çıtalı), demir kollar; üstünde camlı tepe penceresi."""
    reveal(v, ax, s, ua, ub, ya, yb, rev, bottom=False)
    top = yb - 0.42
    e0, e1 = -rev, -rev + 0.05
    mid = (ua + ub) / 2
    for (a, b) in ((ua, mid), (mid, ub)):
        fbox(v, ax, s, a + 0.005, b - 0.005, ya, top, e0, e1 - 0.01, DOOR_C, WOOD, aux=(1.0, 0.0, 0.0))
        w = b - a
        for (p0, p1) in ((0.12, 0.47), (0.53, 0.88)):
            y0, y1 = ya + (top - ya) * p0, ya + (top - ya) * p1
            fbox(v, ax, s, a + w * 0.18, b - w * 0.18, y0, y1, e1 - 0.01, e1 + 0.008, DOOR_C, WOOD, det=True, aux=(1.0, 0.0, 0.0))
        hu = b - 0.09 if a == ua else a + 0.09
        fbox(v, ax, s, hu - 0.02, hu + 0.02, ya + 1.0, ya + 1.16, e1 - 0.01, e1 + 0.05, IRON_C, IRON, det=True)
    fbox(v, ax, s, ua, ub, top, top + 0.07, e0, e1 + 0.01, DOOR_C, WOOD)
    # Tepe penceresi
    bm = bmesh.new()
    e = -rev + 0.02
    bm.faces.new([bm.verts.new(wpt(ax, s, u, y, e)) for (u, y) in ((ua, top + 0.07), (ub, top + 0.07), (ub, yb), (ua, yb))])
    orient(bm, (s, 0, 0) if ax == 'x' else (0, 0, s))
    v.put(bm, GLASS_C, GLASS, glow=1.0, aux=(77.0, 0.0, 0.0))
    for k in range(1, 4):
        u = ua + (ub - ua) * k / 4
        fbox(v, ax, s, u - 0.017, u + 0.017, top + 0.07, yb, e0, e1 - 0.012, FRAME_C, STEEL, det=True)
    fbox(v, ax, s, ua, ub, yb - 0.05, yb, e0, e1, FRAME_C, STEEL)


def downpipe(v, x, z, nx, nz, y_top=7.45, y_bot=0.55):
    """Yağmur borusu: çatının altında huni başlığı, duvara kelepçeli dik boru, dipte dışa kıvrılan ağız."""
    r = 0.055
    off = 0.09
    px, pz = x + nx * off, z + nz * off
    boxr(v, px - 0.13, px + 0.13, y_top - 0.26, y_top, pz - 0.13, pz + 0.13, IRON_C, IRON, bev=0.01)
    tube(v, [(px, y_top - 0.26, pz), (px, y_bot + 0.2, pz), (px + nx * 0.18, y_bot, pz + nz * 0.18)], r, IRON_C, IRON, n=8, det=False)
    y = y_top - 1.2
    while y > y_bot + 0.6:
        boxr(v, px - r - 0.02, px + r + 0.02, y - 0.03, y + 0.03, pz - r - 0.02, pz + r + 0.02, IRON_C, IRON, det=True)
        y -= 1.5


def railing_post(v, x, z, y0=TOP, y1=8.78):
    vcyl(v, x, y0, y1, z, 0.024, RAIL_C, RAIL, n=6, det=True)
    boxr(v, x - 0.06, x + 0.06, y0, y0 + 0.015, z - 0.06, z + 0.06, RAIL_C, RAIL, det=True)


def kule(v):
    rng = random.Random(41)
    # Kaide (beton, üst kenarı pahlı) ve kapının önünde basamaklar, iki yanında yanak duvarı
    boxr(v, -W2 - 0.3, W2 + 0.3, 0.0, Y0, -D2 - 0.3, D2 + 0.3, CONC_C, CONC, bev=0.03)
    for i, (z1, y1) in enumerate(((D2 + 0.6, 0.34), (D2 + 0.9, 0.17))):
        boxr(v, -1.25, 1.25, 0.0, y1, D2 + 0.3, z1, CONC_C, CONC, bev=0.012)
    for sx in (-1, 1):
        boxr(v, sx * 1.25, sx * 1.45, 0.0, 0.62, D2 + 0.3, D2 + 0.95, CONC_C, CONC, bev=0.015)
    # Cepheler ve pencereler: kuzey (+z) kapılı, güney (−z), doğu (+x, havaalanına bakar: geniş pencereler), batı (−x)
    lit = lambda p: 1.0 if rng.random() < p else 0.0
    wid = [0]

    def nid():
        wid[0] += 1
        return wid[0]
    G0, G1, F0, F1 = 1.25, 2.85, 4.75, 6.4     # zemin ve birinci kat pencereleri (alt, üst)
    specs = {
        ('z', 1): ([(-6.0, 1.5), (-3.0, 1.5), (3.0, 1.5), (6.0, 1.5)], [(-6.0, 1.5), (-3.0, 1.5), (0.0, 1.5), (3.0, 1.5), (6.0, 1.5)]),
        ('z', -1): ([(-6.0, 1.5), (-3.0, 1.5), (0.0, 1.5), (3.0, 1.5), (6.0, 1.5)], [(-6.0, 1.5), (-3.0, 1.5), (0.0, 1.5), (3.0, 1.5), (6.0, 1.5)]),
        ('x', 1): ([(-3.1, 2.1), (0.0, 2.1), (3.1, 2.1)], [(-3.1, 2.1), (0.0, 2.1), (3.1, 2.1)]),
        ('x', -1): ([(-2.6, 1.4), (0.0, 0.6), (2.6, 1.4)], [(-2.6, 1.4), (0.0, 0.6), (2.6, 1.4)]),
    }
    for fid, ((ax, s), (gnd, fst)) in enumerate(specs.items()):
        holes = []
        for (row, (ya, yb)) in ((gnd, (G0, G1)), (fst, (F0, F1))):
            for (u, w) in row:
                small = w < 1.0
                y0, y1 = (ya + 0.5, yb) if small else (ya, yb)
                holes.append((u - w / 2, u + w / 2, y0, y1, w))
        dr = None
        if (ax, s) == ('z', 1):
            dr = (-0.85, 0.85, Y0, 2.85)
        L = W2 if ax == 'z' else D2
        facade(v, ax, s, -L, L, Y0, Y1, [h[:4] for h in holes] + ([dr] if dr else []), float(fid + 1))
        for (ua, ub, ya, yb, w) in holes:
            cols = 4 if w > 2.0 else (3 if w > 1.0 else 1)
            rows = 3 if yb - ya > 1.2 else 2
            window(v, ax, s, ua, ub, ya, yb, cols, rows, lit=lit(0.45), wid=nid())
        if dr:
            door(v, ax, s, *dr)
    # Kat kuşağı (beton silme), dışa 10 cm
    for s in (-1, 1):
        boxr(v, -W2 - 0.1, W2 + 0.1, 3.8, 4.15, s * D2, s * (D2 + 0.1), CONC_C, CONC, bev=0.015)
        boxr(v, s * W2, s * (W2 + 0.1), 3.8, 4.15, -D2, D2, CONC_C, CONC, bev=0.015)
        SILLS.append(('z', s, -W2, W2, 3.8))
        SILLS.append(('x', s, -D2, D2, 3.8))
    # Kapı saçağı: beton levha, iki çelik dirsek; altında lamba (oyunun ışığı (0, 3,2, 6,5))
    boxr(v, -1.45, 1.45, 3.27, 3.42, D2, D2 + 1.25, CONC_C, CONC, bev=0.02)
    for sx in (-1, 1):
        prism(v, [(D2, 3.27), (D2 + 1.0, 3.27), (D2, 2.75)], sx * 1.3 - 0.03, sx * 1.3 + 0.03, 'zy', IRON_C, IRON)
    boxr(v, -0.07, 0.07, 3.15, 3.27, D2 + 0.93, D2 + 1.07, IRON_C, IRON, det=True)
    sphere(v, (0.0, 3.12, D2 + 1.0), 0.07, 0xFFF0C8, LENS, n=8, m=5, det=True, glow=1.0)
    # Çatı döşemesi (balkon): beton, üstü keçe; kenarında damlalık
    boxr(v, -SX, SX, Y1, TOP, -SZ, SZ, CONC_C, CONC, bev=0.025)
    boxr(v, -SX + 0.12, SX - 0.12, TOP, FELT_T, -SZ + 0.12, SZ - 0.12, FELT_C, FELT)
    for s in (-1, 1):
        boxr(v, -SX + 0.02, SX - 0.02, Y1 - 0.04, Y1, s * (SZ - 0.06), s * (SZ - 0.02), CONC_C, CONC, det=True)
    # Korkuluk: dikmeler (en çok 1,6 m arayla), iki boru kuşak (8,25 ve 8,75), dipte süpürgelik; doğuda merdiven sahanlığı açık
    path = [(RX, LZ0), (RX, RZ), (-RX, RZ), (-RX, -RZ), (RX, -RZ), (RX, LZ1)]
    for i in range(len(path) - 1):
        (ax_, az_), (bx_, bz_) = path[i], path[i + 1]
        L = math.hypot(bx_ - ax_, bz_ - az_)
        n = max(1, round(L / 1.55))
        for k in range(n + (1 if i == len(path) - 2 else 0)):
            t = k / n
            railing_post(v, ax_ + (bx_ - ax_) * t, az_ + (bz_ - az_) * t)
        # süpürgelik
        cx, cz = (ax_ + bx_) / 2, (az_ + bz_) / 2
        if abs(bx_ - ax_) > abs(bz_ - az_):
            boxr(v, min(ax_, bx_), max(ax_, bx_), TOP, TOP + 0.1, cz - 0.006, cz + 0.006, RAIL_C, RAIL, det=True)
        else:
            boxr(v, cx - 0.006, cx + 0.006, TOP, TOP + 0.1, min(az_, bz_), max(az_, bz_), RAIL_C, RAIL, det=True)
    for y in (8.25, 8.75):
        tube(v, [(px, y, pz) for (px, pz) in path], 0.025, RAIL_C, RAIL, n=6, det=True)
    # Dış merdiven: iki çelik yanak, açık basamaklar (çelik sac), iki yanda tırabzan, tepede sahanlık ve dikmesi
    zt = ST_Z0 - (ST_N - 1) * ST_G
    L = math.hypot(ST_Z0 - zt + ST_G, TOP)
    pitch = math.atan2(TOP, ST_Z0 + ST_G * 0.5 - zt)
    for x in (STX0, STX1):
        box(v, (x, TOP / 2 - 0.08, (ST_Z0 + zt) / 2 + 0.06), (0.07, 0.26, L), FRAME_C, STEEL, M=Rot(0, pitch, 0))
    for i in range(1, ST_N):
        zf = ST_Z0 - (i - 1) * ST_G
        boxr(v, STX0 + 0.035, STX1 - 0.035, i * ST_R - 0.04, i * ST_R, zf - ST_G - 0.03, zf, FRAME_C, STEEL)
    h0, h1 = (1.0 + ST_R, ST_Z0 + 0.1), (TOP + 0.95, zt + 0.15)    # tırabzanın alt ve üst ucu (y, z)
    for side, x in ((-1, STX0 - 0.03), (1, STX1 + 0.03)):
        hand = [(x, h0[0], h0[1]), (x, h1[0], h1[1])]
        if side > 0:
            hand += [(x, TOP + 0.95, LZ1 + 0.03), (RX + 0.05, TOP + 0.95, LZ1 + 0.03)]
        tube(v, hand, 0.024, RAIL_C, RAIL, n=6, det=True)
        for i in range(1, ST_N, 5):
            zf = ST_Z0 - (i - 1) * ST_G - ST_G / 2
            yb = i * ST_R
            yh = h0[0] + (h1[0] - h0[0]) * (h0[1] - zf) / (h0[1] - h1[1])
            vcyl(v, x, yb, yh, zf, 0.02, RAIL_C, RAIL, n=6, det=True)
    boxr(v, RX + 0.05, STX1 + 0.05, TOP - 0.06, TOP, LZ1, LZ0, FRAME_C, STEEL)
    vcyl(v, STX1 - 0.05, 0.0, TOP - 0.06, LZ1 + 0.1, 0.05, FRAME_C, STEEL, n=8)
    vcyl(v, STX1 - 0.05, TOP + 0.0, TOP + 0.95, LZ1 + 0.1, 0.022, RAIL_C, RAIL, n=6, det=True)
    boxr(v, STX1 - 0.2, STX1 + 0.1, 0.0, 0.1, LZ1 - 0.05, LZ1 + 0.25, CONC_C, CONC)
    # Kontrol odası: sıvalı parapet, cam (gece yanar), çelik kayıtlar ve köşe dikmeleri, üst kuşak, saçaklı düz çatı
    boxr(v, -VX, VX, TOP, 8.4, VZ0, VZ1, PLASTER_C, PLASTER, bev=0.02, aux=(5.0, 0.0, 0.0))
    gi, gy0, gy1 = 0.1, 8.4, 10.75
    gx, gz0, gz1 = VX - gi, VZ0 + gi, VZ1 - gi
    bm = bmesh.new()
    for (a, b) in (((-gx, gz1), (gx, gz1)), ((gx, gz1), (gx, gz0)), ((gx, gz0), (-gx, gz0)), ((-gx, gz0), (-gx, gz1))):
        bm.faces.new([bm.verts.new(p) for p in ((a[0], gy0, a[1]), (b[0], gy0, b[1]), (b[0], gy1, b[1]), (a[0], gy1, a[1]))])
    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, 0, c.z - (VZ0 + VZ1) / 2))) < 0:
            f.normal_flip()
    v.put(bm, GLASS_C, GLASS, glow=0.7, aux=(99.0, 0.0, 0.0))
    mw = 0.035
    for k in range(10):
        x = -gx + 2 * gx * k / 9
        for z in (gz1, gz0):
            boxr(v, x - mw, x + mw, gy0, gy1, z - mw, z + mw, FRAME_C, STEEL, det=0 < k < 9)
    for k in range(1, 7):
        z = gz0 + (gz1 - gz0) * k / 7
        for x in (gx, -gx):
            boxr(v, x - mw, x + mw, gy0, gy1, z - mw, z + mw, FRAME_C, STEEL, det=True)
    for (a, b) in (((-gx, gz1), (gx, gz1)), ((-gx, gz0), (gx, gz0))):
        boxr(v, a[0], b[0], 10.18, 10.24, a[1] - mw, a[1] + mw, FRAME_C, STEEL, det=True)
    for x in (gx, -gx):
        boxr(v, x - mw, x + mw, 10.18, 10.24, gz0, gz1, FRAME_C, STEEL, det=True)
    for sx in (-1, 1):
        for z in (gz0, gz1):
            boxr(v, sx * gx - 0.09, sx * gx + 0.09, gy0, gy1, z - 0.09, z + 0.09, FRAME_C, STEEL)
    # Kontrol odasının kapısı (doğu yüzü, merdiven sahanlığına yakın): parapetin önünde, döşemeden
    boxr(v, VX - 0.01, VX + 0.05, FELT_T, 9.95, -3.55, -2.75, FRAME_C, STEEL)
    boxr(v, VX + 0.05, VX + 0.065, 9.0, 9.8, -3.45, -2.95, GLASS_C, GLASS, glow=0.7, aux=(98.0, 0.0, 0.0))
    boxr(v, VX + 0.04, VX + 0.09, 8.85, 8.95, -2.9, -2.83, IRON_C, IRON, det=True)
    boxr(v, -VX - 0.05, VX + 0.05, gy1, 11.0, VZ0 - 0.05, VZ1 + 0.05, PLASTER_C, PLASTER, bev=0.015, aux=(5.0, 0.0, 0.0))
    boxr(v, -5.2, 5.2, 11.0, 11.35, -4.7, 3.7, CONC_C, CONC, bev=0.025)
    boxr(v, -5.08, 5.08, 11.35, 11.38, -4.58, 3.58, FELT_C, FELT)
    # Tepe feneri (oyunun yeşil ışığı (0, 11,7, −0,5)), rüzgârölçer, telsiz anteni
    vcyl(v, 0.0, 11.38, 11.5, -0.5, 0.2, IRON_C, IRON, n=10)
    vcyl(v, 0.0, 11.5, 11.72, -0.5, 0.15, 0x3E8A55, LENS, n=10)
    cyl(v, (0.0, 11.77, -0.5), 0.17, 0.1, 'y', IRON_C, IRON, n=10, r2=0.05)
    vcyl(v, -3.5, 11.38, 13.75, -2.5, 0.035, RAIL_C, RAIL, n=6, det=True)
    for k in range(3):
        a = k * 2 * math.pi / 3
        ex, ez = -3.5 + math.cos(a) * 0.28, -2.5 + math.sin(a) * 0.28
        tube(v, [(-3.5, 13.72, -2.5), (ex, 13.72, ez)], 0.012, IRON_C, IRON, n=4, det=True)
        sphere(v, (ex, 13.72, ez), 0.055, IRON_C, IRON, n=6, m=4, det=True)
    vcyl(v, 4.6, 11.38, 14.6, 3.2, 0.018, IRON_C, IRON, n=4, det=True)
    boxr(v, 4.5, 4.7, 11.38, 11.5, 3.1, 3.3, IRON_C, IRON, det=True)
    # Baca: tuğla, beton başlık, iki toprak künk
    boxr(v, -7.05, -6.3, TOP, 9.45, 4.15, 4.85, BRICK_C, BRICK, bev=0.01)
    boxr(v, -7.12, -6.23, 9.45, 9.56, 4.08, 4.92, CONC_C, CONC, bev=0.015)
    for k, dz in enumerate((-0.17, 0.17)):
        vcyl(v, -6.675, 9.56, 9.9 + 0.05 * k, 4.5 + dz, 0.1, POT_C, BRICK, n=8, r2=0.085, det=True)
    # Yağmur boruları (batı yüzünde iki, güneyde bir), elektrik kutusu ve kablo kanalı
    downpipe(v, -W2, 4.9, -1, 0)
    downpipe(v, -W2, -4.9, -1, 0)
    downpipe(v, 6.9, -D2, 0, -1)
    fbox(v, 'x', -1, 0.9, 1.5, 1.6, 2.3, 0.0, 0.16, 0x6A6E66, IRON, bev=0.01)
    fbox(v, 'x', -1, 1.16, 1.24, 2.3, 7.45, 0.0, 0.05, IRON_C, IRON, det=True)
    fbox(v, 'z', 1, 2.0, 2.4, 0.75, 0.95, 0.0, 0.02, IRON_C, IRON, det=True)
    # İşaret direği: beton kaide, incelen beyaz direk, seren ve payandaları, iki siyah işaret topu, gergi telleri
    mx, mz = MAST
    boxr(v, mx - 0.45, mx + 0.45, 0.0, 0.3, mz - 0.45, mz + 0.45, CONC_C, CONC, bev=0.03)
    vcyl(v, mx, 0.3, 15.0, mz, 0.15, WHITE_C, PWOOD, n=10, r2=0.085)
    sphere(v, (mx, 15.05, mz), 0.12, WHITE_C, PWOOD, n=8, m=5)
    cyl(v, (mx, 11.5, mz), 0.075, 6.2, 'x', WHITE_C, PWOOD, n=8)
    for sx in (-1, 1):
        tube(v, [(mx, 10.2, mz), (mx + sx * 1.6, 11.45, mz)], 0.035, WHITE_C, PWOOD, n=6, det=True)
        tube(v, [(mx, 15.0, mz), (mx + sx * 3.0, 11.5, mz)], 0.01, IRON_C, IRON, n=4, det=True)
        tube(v, [(mx + sx * 2.5, 11.45, mz), (mx + sx * 2.5, 11.0, mz)], 0.01, IRON_C, IRON, n=4, det=True)
        sphere(v, (mx + sx * 2.5, 10.6, mz), 0.4, BLACK_C, DARK, n=12, m=8)
    for (gx_, gz_) in ((6.0, 0.0), (-3.0, 5.2), (-3.0, -5.2)):
        tube(v, [(mx, 12.0, mz), (mx + gx_, 0.12, mz + gz_)], 0.009, IRON_C, IRON, n=4, det=True)
        boxr(v, mx + gx_ - 0.15, mx + gx_ + 0.15, 0.0, 0.12, mz + gz_ - 0.15, mz + gz_ + 0.15, CONC_C, CONC, det=True)
    # Meteoroloji kafesi (Stevenson): dört ayak, panjurlu beyaz kutu, iki katlı çatı; yanında yağmur ölçer
    tx, tz = MET
    for sx in (-1, 1):
        for sz in (-1, 1):
            boxr(v, tx + sx * 0.4 - 0.04, tx + sx * 0.4 + 0.04, 0.0, 1.12, tz + sz * 0.3 - 0.04, tz + sz * 0.3 + 0.04, WHITE_C, PWOOD)
    boxr(v, tx - 0.5, tx + 0.5, 1.1, 1.14, tz - 0.4, tz + 0.4, WHITE_C, PWOOD)
    boxr(v, tx - 0.47, tx + 0.47, 1.14, 1.78, tz - 0.37, tz + 0.37, 0xD9D6CE, PWOOD)
    for k in range(7):
        y = 1.18 + k * 0.088
        for (a, b, c, d) in ((tx - 0.5, tx + 0.5, tz + 0.37, tz + 0.41), (tx - 0.5, tx + 0.5, tz - 0.41, tz - 0.37),
                             (tx + 0.47, tx + 0.51, tz - 0.4, tz + 0.4), (tx - 0.51, tx - 0.47, tz - 0.4, tz + 0.4)):
            boxr(v, a, b, y, y + 0.05, c, d, WHITE_C, PWOOD, det=True)
    boxr(v, tx - 0.55, tx + 0.55, 1.78, 1.82, tz - 0.45, tz + 0.45, WHITE_C, PWOOD)
    boxr(v, tx - 0.58, tx + 0.58, 1.88, 1.92, tz - 0.48, tz + 0.48, WHITE_C, PWOOD)
    for sx in (-1, 1):
        for sz in (-1, 1):
            boxr(v, tx + sx * 0.5 - 0.02, tx + sx * 0.5 + 0.02, 1.82, 1.88, tz + sz * 0.4 - 0.02, tz + sz * 0.4 + 0.02, WHITE_C, PWOOD, det=True)
    boxr(v, tx + 1.2, tx + 1.8, 0.0, 0.06, tz - 0.3, tz + 0.3, CONC_C, CONC)
    vcyl(v, tx + 1.5, 0.06, 0.42, tz, 0.1, 0x8A6A3E, IRON, n=10)
    cyl(v, (tx + 1.5, 0.47, tz), 0.06, 0.1, 'y', 0x8A6A3E, IRON, n=10, r2=0.13)


# ---------------------------------------------------------------- kar örtüsü (yalnız kışın çizilir; aynı atlasta)
def snow_grid(v, x0, x1, z0, z1, cell, base, hfn, keep):
    """Kar katmanı: ızgara üstü hfn(x, z) (taban üstünde), keep(x, z) hücre ortasında doğruysa; dış kenarlarda tabana etek."""
    nx = max(1, int(round((x1 - x0) / cell)))
    nz = max(1, int(round((z1 - z0) / cell)))
    bm = bmesh.new()
    X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    Z = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
    kept = [[keep((X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2) for j in range(nz)] for i in range(nx)]
    top = {}
    low = {}

    def T(i, j):
        if (i, j) not in top:
            top[(i, j)] = bm.verts.new((X[i], base + hfn(X[i], Z[j]), Z[j]))
        return top[(i, j)]

    def Lw(i, j):
        if (i, j) not in low:
            low[(i, j)] = bm.verts.new((X[i], base - 0.01, Z[j]))
        return low[(i, j)]
    for i in range(nx):
        for j in range(nz):
            if kept[i][j]:
                bm.faces.new((T(i, j), T(i, j + 1), T(i + 1, j + 1), T(i + 1, j)))
    k = lambda i, j: 0 <= i < nx and 0 <= j < nz and kept[i][j]
    for i in range(nx):
        for j in range(nz):
            if not kept[i][j]:
                continue
            for (di, dj, a, b) in ((-1, 0, (i, j), (i, j + 1)), (1, 0, (i + 1, j + 1), (i + 1, j)), (0, -1, (i + 1, j), (i, j)), (0, 1, (i, j + 1), (i + 1, j + 1))):
                if not k(i + di, j + dj):
                    bm.faces.new((T(*a), Lw(*a), Lw(*b), T(*b)))
    for f in bm.faces:
        f.normal_update()
    cx = sum(vt.co.x for vt in bm.verts) / max(1, len(bm.verts))
    cz = sum(vt.co.z for vt in bm.verts) / max(1, len(bm.verts))
    for f in bm.faces:
        n = f.normal
        c = f.calc_center_median()
        if abs(n.y) > 0.5:
            if n.y < 0:
                f.normal_flip()
    v.put(bm, 0xF4F7FA, SNOW)


def soft(cx, cz, hx, hz, h, seed, edge=0.35, drift=None):
    """Yastık biçimli kar: ortası h, kenara edge (m) içinde yuvarlanarak iner; drift(x, z) ek yığılma."""
    rr = random.Random(seed)
    ph = [rr.uniform(0, 6.3) for _ in range(4)]

    def f(x, z):
        ex = hx - abs(x - cx)
        ez = hz - abs(z - cz)
        e = min(ex, ez)
        k = 1.0 if e > edge else max(0.0, e / edge) ** 0.5
        n = 0.2 * math.sin(x * 2.1 + ph[0]) * math.sin(z * 1.7 + ph[1]) + 0.12 * math.sin(x * 5.3 + z * 4.1 + ph[2])
        hh = h * (1 + n) + (drift(x, z) if drift else 0.0)
        return max(0.012, hh * k)
    return f


def kule_kar(v):
    # Çatı döşemesi: kontrol odasının, bacanın ve sahanlık ağzının dışı; odanın dibinde ve korkuluk dikmelerinin arkasında yığılma
    def drift(x, z):
        dx = max(0.0, abs(x) - VX)
        dz = max(0.0, max(VZ0 - z, z - VZ1))
        dw = math.hypot(dx, dz)
        return 0.22 * math.exp(-dw / 0.6) if (abs(x) <= VX + 1.2 and VZ0 - 1.2 <= z <= VZ1 + 1.2) else 0.0
    deck = soft(0.0, 0.0, SX - 0.12, SZ - 0.12, 0.16, 3, edge=0.3, drift=drift)
    keep = lambda x, z: not (abs(x) < VX + 0.02 and VZ0 - 0.02 < z < VZ1 + 0.02) and not (-7.08 < x < -6.27 and 4.12 < z < 4.88)
    snow_grid(v, -SX + 0.12, SX - 0.12, -SZ + 0.12, SZ - 0.12, 0.42, FELT_T, deck, keep)
    # Kontrol odasının çatısı, kapı saçağı, baca başlığı
    snow_grid(v, -5.1, 5.1, -4.6, 3.6, 0.45, 11.38, soft(0.0, -0.5, 5.1, 4.1, 0.2, 5, edge=0.4), lambda x, z: True)
    snow_grid(v, -1.42, 1.42, D2 + 0.02, D2 + 1.22, 0.3, 3.42, soft(0.0, D2 + 0.62, 1.42, 0.6, 0.12, 7, edge=0.25), lambda x, z: True)
    snow_grid(v, -7.1, -6.25, 4.1, 4.9, 0.28, 9.56, soft(-6.675, 4.5, 0.42, 0.4, 0.09, 9, edge=0.2),
              lambda x, z: math.hypot(x + 6.675, z - 4.33) > 0.12 and math.hypot(x + 6.675, z - 4.67) > 0.12)
    # Kaide ve kat kuşağı üstünde ince şerit; denizliklerde kar
    for s in (-1, 1):
        boxr(v, -W2 - 0.28, W2 + 0.28, Y0, Y0 + 0.07, s * (D2 + 0.01), s * (D2 + 0.27), 0xF4F7FA, SNOW, bev=0.03, det=True)
        boxr(v, s * (W2 + 0.01), s * (W2 + 0.27), Y0, Y0 + 0.07, -D2 - 0.01, D2 + 0.01, 0xF4F7FA, SNOW, bev=0.03, det=True)
        boxr(v, -W2 - 0.08, W2 + 0.08, 4.15, 4.19, s * (D2 + 0.005), s * (D2 + 0.085), 0xF4F7FA, SNOW, bev=0.015, det=True)
        boxr(v, s * (W2 + 0.005), s * (W2 + 0.085), 4.15, 4.19, -D2, D2, 0xF4F7FA, SNOW, bev=0.015, det=True)
    for (ax, s, ua, ub, ya) in SILLS:
        if ua <= -D2 + 0.01 and ub >= D2 - 0.01 or ua <= -W2 + 0.01:
            continue
        fbox(v, ax, s, ua + 0.03, ub - 0.03, ya + 0.075, ya + 0.12, -0.17, 0.055, 0xF4F7FA, SNOW, bev=0.02, det=True)
    # Merdiven basamakları ve sahanlık
    for i in range(1, ST_N):
        zf = ST_Z0 - (i - 1) * ST_G
        boxr(v, STX0 + 0.08, STX1 - 0.08, i * ST_R, i * ST_R + 0.045, zf - ST_G + 0.02, zf - 0.03, 0xF4F7FA, SNOW, bev=0.018, det=True)
    boxr(v, RX + 0.1, STX1, TOP, TOP + 0.07, LZ1 + 0.05, LZ0 - 0.05, 0xF4F7FA, SNOW, bev=0.025)
    # Meteoroloji kafesinin çatısı, işaret direği kaidesi
    tx, tz = MET
    boxr(v, tx - 0.55, tx + 0.55, 1.92, 1.98, tz - 0.45, tz + 0.45, 0xF4F7FA, SNOW, bev=0.025)
    mx, mz = MAST
    boxr(v, mx - 0.42, mx + 0.42, 0.3, 0.36, mz - 0.42, mz + 0.42, 0xF4F7FA, SNOW, bev=0.025, det=True)


PARTS = [('kule', kule), ('kule_kar', kule_kar)]
if ONLY:
    PARTS = [p for p in PARTS if p[0] in ONLY]
# kule_kar kendi yerinde pişer, altında kulenin pişmeyen gölge kopyası (yazın kulenin ortam gölgesi kardan etkilenmesin)
WITH = {}
OCCL = {'kule_kar': 'kule'}
NO_LOD = set()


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
    for o in objs:
        for o2 in objs + occluders:
            o2.hide_render = o2 is not o
        # Kulenin ortası, dört yandan (a: kapı ve merdiven yanı, b: arka, c: sahanlık, d: batı)
        ctr = Vector((o.location.x, 0.0, 5.0))
        for view, d in (('a', Vector((0.9, -1.3, 0.55))), ('b', Vector((-1.0, 0.9, 0.9))), ('c', Vector((1.0, 0.9, 0.6))),
                        ('d', Vector((-1.0, -0.9, 0.5)))):
            cam.location = ctr + d.normalized() * 30.0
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
WT = {PLASTER: 1.0, CONC: 0.8, STEEL: 0.7, GLASS: 0.6, FELT: 0.7, WOOD: 1.0, BRICK: 1.0, IRON: 0.6, PWOOD: 0.8, DARK: 0.5,
      SNOW: 0.6, RAIL: 0.6, LENS: 0.4}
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


# Halka biçimli adalar (çatı karı: ortası kontrol odası) sekiz dilime bölünür: yerleştirici halkanın içini boş bırakıyordu.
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
log('HARITALAR')
smooth = Sp[..., 0] > 0.5
cover = Ip[..., 3] > 0.5
cls = np.rint(Kp[..., 0]).astype(np.int32) * cover
x, y, z = Pp[..., 0], Pp[..., 2], -Pp[..., 1]
nx, ny, nz = Np[..., 0], Np[..., 2], -Np[..., 1]
C = Cp[..., :3].copy()
AX = Xp[..., :3].copy()
GL = Gp[..., 0].copy()
del Sp, Ip, Kp, Cp, Xp, Gp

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


# ---------------------------------------------------------------- boya (yapı)
Hh = np.zeros((TEX, TEX), np.float32)
glow = np.where(cover, GL, 0.0)
n1 = fbm(x * 2.3 + 3.1, y * 2.3, z * 2.3, 3)
n2 = fbm(x * 9 + 1.7, y * 9, z * 9, 3)
n3 = fbm(x * 31 + 0.3, y * 31, z * 31, 2)
nL = fbm(x * 0.35 + 7.7, y * 0.35, z * 0.35, 3)
na = np.argmax(np.abs(np.stack([nx, ny, nz], 0)), 0)
SUN = np.array([0.42, 0.78, 0.46], np.float32)
SUN /= np.linalg.norm(SUN)
dsun = nx * SUN[0] + ny * SUN[1] + nz * SUN[2]
side = np.abs(ny) < 0.5
u_h = np.where(na == 0, z, x)
fid = AX[..., 0]
SNW = lin_hex(0xF4F7FA)

# Sıva: geniş ton oynaması, ince kabartı, denizlik ve kat kuşağı altından yağmur izi, dipte sıçrama kiri, köşede kir,
# yer yer dökülmüş boya
m = cover & (cls == PLASTER)
tint(m, 0.93 + 0.1 * nL + 0.04 * n1)
Hh = np.where(m, Hh + 0.0018 * n2 + 0.0007 * n3, Hh)
streak = np.zeros_like(x)
sline = sm(0.46, 0.76, fbm(u_h * 7.0 + fid * 13.1, y * 0.55, fid * 3.7 + 0.5, 3))
for (ax_, s_, ua, ub, yb) in SILLS:
    nn = nx if ax_ == 'x' else nz
    pl = np.abs((x if ax_ == 'x' else z) - s_ * (W2 if ax_ == 'x' else D2)) < 0.06
    on = m & pl & (nn * s_ > 0.5)
    uu = z if ax_ == 'x' else x
    inu = sm(ua - 0.3, ua + 0.05, uu) * (1 - sm(ub - 0.05, ub + 0.3, uu))
    dy = yb - y
    fall = np.where(dy > 0, np.exp(-dy / (1.0 if ub - ua < 3 else 0.6)), 0.0)
    streak = np.maximum(streak, np.where(on, inu * fall * (0.3 + 0.7 * sline), 0.0))
tint(m, 1 - 0.22 * streak)
setc(m & (streak > 0.03), lin_hex(0x8E8A7A), 0.3 * streak)
bot = m & side & (y < 1.6)
setc(bot, lin_hex(0x786C5A), 0.38 * (1 - sm(Y0, 1.25 + 0.3 * (n1 - 0.5), y)))
setc(m & (AOS < 0.96), lin_hex(0x6E675A), 0.35 * (1 - AOS))
peel = m & side & (sm(0.7, 0.78, n2 * 0.55 + nL * 0.45) > 0.5)
setc(peel, lin_hex(0xBBB4A3), 0.55)
Hh = np.where(peel, Hh - 0.0015, Hh)

# Beton: ton ve gözenek, aşınmış açık kenar, üstte liken lekesi, dipte nem
m = cover & (cls == CONC)
tint(m, 0.87 + 0.12 * n2 + 0.07 * nL)
pit = m & (n3 > 0.74)
tint(pit, 0.8)
Hh = np.where(pit, Hh - 0.0015, Hh)
Hh = np.where(m, Hh + 0.0012 * n2, Hh)
setc(m & (edge > 0.3), lin_hex(0xC9C5BB), 0.3 * edge)
setc(m & (ny > 0.7) & (sm(0.6, 0.8, n2) > 0.3), lin_hex(0x9C9874), 0.22)
setc(m & (y < 0.45), lin_hex(0x5E5A50), 0.3 * np.clip(1 - y / 0.45, 0, 1) * (0.6 + 0.4 * n1))
setc(m & (AOS < 0.96), lin_hex(0x5A564C), 0.3 * (1 - AOS))

# Boyalı çelik (pencere, kayıt, merdiven): ton, kenarda astar, girintide pas
m = cover & (cls == STEEL)
tint(m, 0.9 + 0.14 * n2)
setc(m & (edge > 0.3), lin_hex(0x6B6E68), 0.35 * edge)
setc(m & (sm(0.55, 0.8, n2 * 0.7 + (1 - AOS) * 0.8) > 0.3), lin_hex(0x6E3F22), 0.45)
# Beyaz boru korkuluk: dipte ve yer yer pas
m = cover & (cls == RAIL)
tint(m, 0.92 + 0.08 * n2)
setc(m & ((sm(0.66, 0.85, n2) > 0.4) | (((np.abs(y - TOP) < 0.14) | (y < 0.25)) & (n1 > 0.35))), lin_hex(0x8A5230), 0.5)

# Cam: koyu iç; pencerelerin bir kısmında iki yana toplanmış perde, bir kısmında yarı inik stor; kontrol odasında
# masa ve cihaz bandı (gece ışık B kanalında, gök yansıması oyunda G kanalıyla)
m = cover & (cls == GLASS)
wv = np.rint(AX[..., 0]).astype(np.int32)
C = np.where(m[..., None], lin_hex(0x161D22) * (0.9 + 0.2 * n1)[..., None], C)
for k, (ax_, s_, ua, ub, ya, yb, lit_) in enumerate(WINS):
    wm = m & (wv == k + 1)
    uu = z if ax_ == 'x' else x
    ru = np.clip((uu - ua) / max(ub - ua, 1e-3), 0, 1)
    rv = np.clip((y - ya) / max(yb - ya, 1e-3), 0, 1)
    if s_ < 0 and ax_ == 'z' or s_ > 0 and ax_ == 'x':
        ru = 1 - ru
    h = random.Random(k * 7 + 3).random()
    if h < 0.45:
        cc = lin_hex(0xB9AE96) if h < 0.32 else lin_hex(0x8C4E3A)
        cur = wm & ((ru < 0.16 + 0.04 * h) | (ru > 0.84 - 0.04 * h))
        C = np.where(cur[..., None], cc * (0.75 + 0.25 * np.cos(ru * 60))[..., None], C)
    elif h < 0.7:
        C = np.where((wm & (rv > 0.62))[..., None], lin_hex(0xA8A08C) * (0.85 + 0.15 * np.cos(rv * 120))[..., None], C)
    C = np.where((wm & (rv > 0.9))[..., None], C * 0.55, C)
vcr = m & (wv == 99)
C = np.where((vcr & (y < 9.25))[..., None], lin_hex(0x2A2E2C) * (0.8 + 0.3 * n2)[..., None], C)
C = np.where((vcr & (np.abs(y - 9.22) < 0.05))[..., None], lin_hex(0x5A5040), C)
setc(m & (n3 > 0.62), lin_hex(0x4A5058), 0.12)

# Keçe (çatı): şerit dikişleri, çakıl, yama
m = cover & (cls == FELT)
tint(m, 0.88 + 0.12 * n2 + 0.08 * nL)
seam = m & (((x + 0.03) % 1.0) < 0.045)
tint(seam, 0.72)
Hh = np.where(seam, Hh + 0.0025, Hh)
setc(m & (n3 > 0.7), lin_hex(0x8A8A86), 0.35)
tint(m & (sm(0.58, 0.68, nL * 0.5 + n1 * 0.5) > 0.5), 0.8)

# Kapı: dikey damarlı boyalı ahşap, kenarda aşınma
m = cover & (cls == WOOD)
grain = fbm(u_h * 26 + 0.7, y * 1.1, z * 0.0 + 2.3, 3)
tint(m, 0.86 + 0.16 * grain)
setc(m & (edge > 0.3), lin_hex(0x8A6A48), 0.4 * edge)
setc(m & (y < 1.1) & (n2 > 0.55), lin_hex(0x5E5444), 0.3)

# Tuğla (baca): sıra sıra, yarım kaymalı; tuğla başına ton; derz; tepede is
m = cover & (cls == BRICK) & side & (y < 9.5)
bh, bl = 0.075, 0.225
row = np.floor(y / bh)
off = (row % 2) * 0.5 * bl
bi = np.floor((u_h + off) / bl)
fy = (y / bh) % 1
fu = ((u_h + off) / bl) % 1
mortar = m & ((fy < 0.14) | (fu < 0.045))
ton = 0.8 + 0.32 * hash3(bi.astype(np.int64) + 11, row.astype(np.int64), na.astype(np.int64))
tint(m & ~mortar, ton)
setc(mortar, lin_hex(0xB3ADA0), 0.85)
Hh = np.where(mortar, Hh - 0.003, Hh)
setc(m & (y > 8.9), lin_hex(0x2A2624), 0.55 * sm(8.9, 9.45, y))
m = cover & (cls == BRICK) & (y >= 9.5)
tint(m, 0.88 + 0.16 * n2)
setc(m & (y > 9.8), lin_hex(0x1E1A18), 0.6)

# Demir (boru, kutu, dirsek): koyu boya, pas lekesi
m = cover & (cls == IRON)
tint(m, 0.9 + 0.2 * n2)
setc(m & (sm(0.55, 0.8, n2) > 0.3), lin_hex(0x6A3A1E), 0.4)
# Beyaz boyalı ahşap (direk, kafes): dipte kir, girintide gri
m = cover & (cls == PWOOD)
tint(m, 0.93 + 0.08 * n2)
setc(m & (y < 0.6), lin_hex(0x6E6656), 0.3 * np.clip(1 - y / 0.6, 0, 1))
setc(m & (AOS < 0.92), lin_hex(0x8A867A), 0.35 * (1 - AOS))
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
im_alb = save('kule_albedo.png', np.clip(srgb, 0, 1), srgb=True)
NO = NB.copy()
NO[..., 1] *= -1
save('kule_normal.png', NO * 0.5 + 0.5)
im_nrm_b = save('kule_normal_blender.png', NB * 0.5 + 0.5)
aov = np.where(cover, 0.35 + 0.65 * AO * (0.8 + 0.2 * AOS), 1.0)
aov = np.where(cover & (glow > 0.5), np.maximum(aov, 0.85), aov)
im_ao = save('kule_aos.png', np.stack([aov, refl, np.clip(glow, 0, 1)], -1))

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
glb = os.path.join(OUT, 'kule.glb')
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
    bpy.ops.mesh.primitive_plane_add(size=80)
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
    for tag, show in (('yaz', {'kule'}), ('kis', {'kule', 'kule_kar'})):
        for o2 in objs + lods:
            o2.hide_render = o2.name not in show
        ctr = Vector((0.0, 0.0, 5.5))
        for view, d in (('a', Vector((0.9, -1.3, 0.55))), ('b', Vector((-1.0, 0.9, 0.9))), ('c', Vector((1.2, 0.35, 0.5))),
                        ('u', Vector((0.4, -0.5, 1.6)))):
            cam.location = ctr + d.normalized() * 26.0
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'on_birlikte_{tag}_{view}.png')
            bpy.ops.render.render(write_still=True)
    log('ONIZLEME')
log('BITTI')
