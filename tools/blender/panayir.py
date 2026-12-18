# Kış panayırının süsleri (2026-12-18, erken erişim): render/winterFair.ts'te kodla kurulan parçaların Blender'da kurulan hâli
# (Orta ve Yüksek kalite). Büyük yılbaşı ağacı (sarkık dal katları, dal üstünde kar, toplar, ampul dizisi, sim, yıldız),
# hediye paketleri (dört), bank, tezgâh gövdesi (iki: oyuncak ve süs / yiyecek), tente (beş renk), fenerli şeker çubuğu direk,
# giriş takı (iki iri şeker çubuğu, tabela, yıldız, çelenkler), kardan adam (biri pilot başlıklı), ateş varili, atlıkarınca
# (sabit kaide ve dönen üst, sekiz oyuncak uçak), dönme dolap (ayak, dönen çember, kabin) ve bilet gişesi.
#   - Ölçüler kodla kurulan hâlinkiler: kodun lambaları (LampSet: tezgâh, fener, tak, atlıkarınca saçağı, dolap) yerinde kalır.
#     Ağacın ampulleri yalnız burada: yerleri ve renkleri panayir.json'da (agac_isik: x, y, z, renk sırası).
#   - Hepsi tek dokuda pişer: boya (köşe rengi üstüne tahta damarı ve derzi, kumaş, iğne yaprak, sim ve cam parıltısı, şeker
#     çubuğu ve hediye kâğıdı desenleri, açıktaki üst yüzlerde kar), normal (Bevel + dokudaki kabartma), ortam gölgesi
#     (_aos: R yakın gölge, B gece ışıyan yer: ampul, fener camı, alev, varilin delikleri).
#   - Her parçanın uzak görünüşü (-lod): küçük parçalar (det) silinir, seyreltilir.
#   blender --background --factory-startup --python tools/blender/panayir.py -- <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b]
# Oyun ekseni (m): x yan, y yukarı, z ön. Taban y = 0 (oyun her parçayı kendi tabanına koyar). Blender (X, Y, Z) = (x, -z, y).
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


# Renkler (sRGB)
RED, CREAM, GOLDC, WOODC, WOOD_D, WOOD_S = 0xB9282A, 0xF2EBDC, 0xD9A53A, 0x7D5C3C, 0x5E4630, 0x6B4D31
GREEN, BLUE, PURPLE, ORANGE, SLATE = 0x2F6F42, 0x2C5F9E, 0x8C3A72, 0xC9702C, 0x44505C
FIR_T, FIR_B, FIR_IN = 0x2E6238, 0x1C3A22, 0x14301B
SNOWC, IRON, STEEL, RUST, COAL = 0xF2F5F8, 0x2C2E31, 0x55595D, 0x5A4030, 0x1C1D1F
BULB = [0xC8302A, 0x2A8A44, 0xE0B030, 0x3060C8, 0xEEE6D2]
ORNC = [0xC8282C, 0xE0AE30, 0x2F62C4, 0xE8E8EC, 0xA8307E]
WARM = 0xFFE2A0
# Malzeme sınıfları (doku kuralları)
(PAINT, PWOOD, WOOD, CLOTH, SNOW, NEEDLE, GOLD, ORN, BULBC, CANDY, PAPER, RIBBON, KNIT, LEATHER, FIRE, DARK, METAL, GLASSC,
 SKIN, VEG) = range(1, 21)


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


# ---------------------------------------------------------------- yılbaşı ağacı (14 m)
def agac(v):
    rng = random.Random(7)

    def env(y):
        """Dal ucu yarıçapı (m): tabanda ~4,45, tepede 0."""
        return 4.45 * max(0.0, (13.75 - y) / 12.45) ** 0.95
    # Sandık (kodla kurulandaki gibi 2,5 m, 0,4 rad dönük): kırmızı boyalı tahta, krem dikmeler ve üst çıta, içi kar
    S2 = 1.245
    with at(v, Rot(0.4)):
        for q in range(4):
            with at(v, Rot(q * math.pi / 2)):
                for j in range(3):
                    boxr(v, -S2 + 0.08, S2 - 0.08, 0.02 + j * 0.305, 0.3 + j * 0.305, S2 - 0.09, S2 - 0.01, 0x8A2422, PWOOD, bev=0.014, aux=(0, 0, 0))
                boxr(v, -S2 - 0.02, S2 + 0.02, 0.92, 0.99, S2 - 0.12, S2 + 0.03, CREAM, PAINT, bev=0.012)
        for sx in (-1, 1):
            for sz in (-1, 1):
                boxr(v, sx * S2 - 0.08, sx * S2 + 0.08, 0, 1.0, sz * S2 - 0.08, sz * S2 + 0.08, CREAM, PAINT, bev=0.02)
        hfield(v, -S2 + 0.06, S2 - 0.06, -S2 + 0.06, S2 - 0.06, 8, 8,
               lambda x, z: 0.86 + 0.09 * math.exp(-(x * x + z * z) / 0.9) + 0.015 * math.sin(x * 9) * math.sin(z * 8), SNOWC, SNOW)
    # Gövde ve içteki koyu koni (dalların arası boş görünmesin)
    vcyl(v, 0, 0.8, 13.2, 0, 0.32, 0x4A3424, WOOD, n=8, r2=0.08, aux=(1, 0, 0))
    core = [(max(0.12, 0.42 * env(float(y))), float(y)) for y in np.linspace(1.15, 13.4, 13)]
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.0, 1.0)] + core + [(0.0, 13.55)], FIR_IN, NEEDLE, n=10)
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.13, 13.2), (0.07, 13.6), (0.0, 14.05)], FIR_T, NEEDLE, n=6, out=(0, 13.2, 0))
    # Dal katları: altta 15, tepede 5 dal; dallar dışa uzanır, uca doğru sarkar, kenarları tırtıklı
    whorls = []
    y = 1.3
    while y < 13.1:
        whorls.append(y)
        y += 0.5 + 0.42 * (env(y) / 4.45)
    fr = []
    for wi, yw in enumerate(whorls):
        Lw = env(yw)
        n = max(5, round(4 + 11 * Lw / 4.45))
        off = rng.random() * 2 * math.pi
        for j in range(n):
            a = off + 2 * math.pi * j / n + (rng.random() - 0.5) * 0.25
            L = max(0.35, Lw * (0.88 + 0.18 * rng.random()))
            yj = yw + (rng.random() - 0.5) * 0.12
            pt = frond(v, yj, a, L, 0.2 * L + 0.2, 1.3 + 0.9 * (Lw / 4.45), rng)
            fr.append((yj, a, L, pt))
    log('agac: kat', len(whorls), 'dal', len(fr))

    def adiff(p, q):
        d = (p - q) % (2 * math.pi)
        return min(d, 2 * math.pi - d)
    # Toplar: dal uçlarının altında asılı
    j = 0
    for (yj, a, L, pt) in fr:
        if yj > 12.3 or rng.random() > (0.5 if yj < 7 else 0.38):
            continue
        t = 0.78 + 0.1 * rng.random()
        top, w = pt(t)
        rb = 0.12 + 0.07 * min(1.0, L / 4.0) + 0.03 * rng.random()
        c = (top.x, top.y - 0.3 * w - 0.06 - rb, top.z)
        col = ORNC[j % len(ORNC)]
        j += 1
        sphere(v, c, rb, col, ORN, n=6, m=5, det=True)
        vcyl(v, c[0], c[1] + rb * 0.85, c[1] + rb * 1.15, c[2], rb * 0.28, GOLDC, GOLD, n=5, det=True)
        tube(v, [(c[0], c[1] + rb * 1.1, c[2]), (top.x, top.y - 0.1 * w, top.z)], 0.006, 0x8A8A80, METAL, n=3, det=True, caps=False)
    log('agac: top', j)
    # Ampul dizisi: altı tur dolanır, her ampul o yükseklikte ve açıda en yakın dalın ucuna yakın üst yüzünde
    bulbs = []
    NB = 108
    for i in range(NB):
        s = (i + 0.5) / NB
        yb = 1.55 + s * 11.3
        ang = s * 2 * math.pi * 6.0
        best = min(fr, key=lambda f: ((f[0] - yb) / 0.55) ** 2 + (adiff(f[1], ang) / 0.3) ** 2)
        t = 0.68 + 0.22 * rng.random()
        top, w = best[3](t)
        p = (top.x, top.y + 0.02, top.z)
        c = i % 4
        bulb(v, p, BULB[c], 1.0, up=True)
        bulbs.append([round(p[0], 3), round(p[1] + 0.07, 3), round(p[2], 3), c])
    v.extra['agac_isik'] = bulbs
    # Sim (altın boncuk dizisi): üç buçuk tur, dal uçlarından sarkar
    anchors = []
    for i in range(34):
        s = i / 33
        yb = 2.0 + s * 10.0
        ang = s * 2 * math.pi * 3.5 + 1.1
        best = min(fr, key=lambda f: ((f[0] - yb) / 0.6) ** 2 + (adiff(f[1], ang) / 0.32) ** 2)
        top, w = best[3](0.9)
        anchors.append((top.x, top.y - 0.04, top.z))
    for a0, a1 in zip(anchors[:-1], anchors[1:]):
        d = math.dist(a0, a1)
        if d > 3.2:
            continue
        tube(v, [hang(a0, a1, 0.12 + 0.06 * d, k / 6) for k in range(7)], 0.03, GOLDC, GOLD, n=5, det=True, caps=False)
    # Yıldız: dik kesişen iki kabarık yıldız, altında sap
    for yaw in (0.5, 0.5 + math.pi / 2):
        star3d(v, (0, 14.19, 0), 0.96, 0.26, 0xF2C440, GOLD, M=Rot(yaw), glow=0.45)
    vcyl(v, 0, 13.3, 13.6, 0, 0.07, GOLDC, GOLD, n=6, r2=0.04)


def frond(v, y0, a, L, W, droop, rng):
    """Göknar dalı: dışa uzanan, uca doğru sarkan, üstü sırtlı (kar tutar) yassı dal; kenarları tırtıklı (yan dalcıklar).
    Dönüş: pt(t) → (sırt noktası, genişlik)."""
    segs = 8 if L > 2.4 else 6 if L > 1.2 else 4
    ca, sa = math.cos(a), math.sin(a)
    r0 = 0.15
    tw = (rng.random() - 0.5) * 0.3

    def P(d, h, s):
        return Vector((ca * d + sa * s, h, -sa * d + ca * s))

    def hgt(t):
        return y0 + L * droop * (0.10 * t - 0.30 * t * t + 0.10 * t ** 3)

    def wid(t, i=None):
        w = W * math.sin(math.pi * (0.08 + 0.84 * t) ** 0.8) ** 0.7
        if i is not None and i % 2:
            w *= 0.72
        return w

    def side(t):
        return tw * t * t * L * 0.15
    bm = bmesh.new()
    aux = []
    rings = []
    for i in range(segs + 1):
        t = i / segs
        d = r0 + (L - r0) * t
        h = hgt(t)
        w = wid(t, i) * (0.45 if i == segs else 1.0)
        sd = side(t)
        rings.append((bm.verts.new(P(d, h - 0.17 * w, sd - w)), bm.verts.new(P(d, h + 0.1 * w + 0.02, sd)), bm.verts.new(P(d, h - 0.17 * w, sd + w))))
        aux += [(t, 0.0, L), (t, 0.5, L), (t, 1.0, L)]
    T = bm.verts.new(P(L + 0.1, hgt(1.0) - 0.03, side(1.0)))
    aux.append((1.0, 0.5, L))
    for i in range(segs):
        (L0, C0, R0), (L1, C1, R1) = rings[i], rings[i + 1]
        bm.faces.new((L0, C0, C1, L1))
        bm.faces.new((C0, R0, R1, C1))
        bm.faces.new((R0, L0, L1, R1))
    L1, C1, R1 = rings[-1]
    bm.faces.new((L1, C1, T))
    bm.faces.new((C1, R1, T))
    bm.faces.new((R1, L1, T))
    bm.faces.new((rings[0][2], rings[0][1], rings[0][0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.normal_update()
    fc = [FIR_T if f.normal.y > -0.25 else FIR_B for f in bm.faces]
    v.put(bm, FIR_T, NEEDLE, False, aux, fcols=fc)

    def pt(t):
        w = wid(t)
        return P(r0 + (L - r0) * t, hgt(t) + 0.1 * w + 0.02, side(t)), w
    return pt


# ---------------------------------------------------------------- tezgâh gövdesi ve tente
def tezgah(v, var):
    """Tahta kulübe tezgâh (ön +z): döşeme, arka ve yan duvar, tezgâh, ön dikmeler, kiriş, raflar, mallar, sarkan lamba.
    var 0: oyuncak ve süs, yanında fıçı (−x); var 1: yiyecek (zencefilli kurabiye, sıcak içecek), yanında çuvallar (+x)."""
    rng = random.Random(40 + var)
    boxr(v, -1.86, 1.86, 0.0, 0.1, -1.22, 1.46, WOOD_D, WOOD, bev=0.01, aux=(0, 0.14, 0))
    boxr(v, -1.76, 1.76, 0.1, 2.95, -1.16, -1.06, WOOD_S, WOOD, bev=0.008, aux=(1, 0.16, 0))
    for s in (-1, 1):
        boxr(v, s * 1.67, s * 1.77, 0.1, 2.38, -1.06, 0.22, WOOD_S, WOOD, bev=0.008, aux=(1, 0.16, 0))
        boxr(v, s * 1.66, s * 1.78, 0.1, 2.5, 1.44, 1.56, CREAM, PAINT, bev=0.015)
        tube(v, [(s * 1.95, 2.99, -1.27), (s * 1.95, 2.36, 2.04)], 0.024, IRON, METAL, n=5, det=True)
    boxr(v, -1.84, 1.84, 2.36, 2.47, 1.44, 1.56, CREAM, PAINT, bev=0.015)
    boxr(v, -1.72, 1.72, 0.1, 0.94, 0.66, 1.3, 0x8A5A34, WOOD, bev=0.01, aux=(1, 0.14, 0))
    boxr(v, -1.8, 1.8, 0.94, 1.01, 0.6, 1.4, 0x9A7048, WOOD, bev=0.012, aux=(0, 0, 0))
    for yy in (1.45, 1.95):
        boxr(v, -1.62, 1.62, yy - 0.035, yy, -1.06, -0.76, 0x8A6A44, WOOD, bev=0.006, aux=(0, 0, 0))
    # Sarkan lamba (kodun tezgâh lambası 0, 2,35, 1,7'de): kordon, yeşil külah, ampul
    tube(v, [(0, 2.47, 1.7), (0, 2.42, 1.7)], 0.008, IRON, METAL, n=4, det=True, caps=False)
    lathe(v, (0, 0, 1.7), (0, 1, 0), [(0.0, 2.43), (0.03, 2.425), (0.1, 2.37), (0.11, 2.355), (0.1, 2.355), (0.02, 2.405), (0.0, 2.405)], 0x2E5A3A, PAINT, n=8, det=True)
    sphere(v, (0, 2.335, 1.7), 0.045, WARM, BULBC, n=6, m=4, det=True, glow=1.0)
    # Raflardaki mallar
    for yy in (1.45, 1.95):
        x = -1.5
        while x < 1.45:
            k = rng.random()
            col = BULB[rng.randrange(5)] if var == 0 else [0x8A5A30, 0xD8A040, 0xB04030, 0xE8E0D0][rng.randrange(4)]
            if k < 0.45:
                h = 0.12 + rng.random() * 0.14
                boxr(v, x, x + 0.16, yy, yy + h, -0.98, -0.84, col, PAPER if var == 0 else PAINT, bev=0.006, det=True, aux=(1 + rng.randrange(4), 0, 0))
                x += 0.2
            else:
                h = 0.12 + rng.random() * 0.1
                vcyl(v, x + 0.07, yy, yy + h, -0.91, 0.06, col if var == 0 else 0xC89838, PAINT, n=7, det=True)
                vcyl(v, x + 0.07, yy + h, yy + h + 0.03, -0.91, 0.063, 0xC8C0B0 if var == 1 else GOLDC, PAINT, n=7, det=True)
                x += 0.17
    if var == 0:
        # Tezgâhta: süs topu sandıkları, oyuncak uçaklar, üst üste kutular, mumlar
        for cx in (-1.1, 0.55):
            boxr(v, cx - 0.28, cx + 0.28, 1.01, 1.12, 0.8, 1.18, WOODC, WOOD, bev=0.008, det=True)
            for i in range(8):
                sphere(v, (cx - 0.2 + (i % 4) * 0.13, 1.15, 0.89 + (i // 4) * 0.18), 0.058, ORNC[(i + int(cx * 3)) % 5], ORN, n=6, m=4, det=True)
        for i, (px, pz, ry) in enumerate(((-0.35, 1.0, 0.4), (0.0, 0.85, -0.3), (1.25, 1.05, 0.9))):
            col = [RED, BLUE, GOLDC][i]
            with at(v, Tr(px, 1.06, pz) @ Rot(ry)):
                cyl(v, (0, 0, 0), 0.045, 0.32, 'z', col, PAINT, n=6, r2=0.03, det=True)
                boxr(v, -0.2, 0.2, -0.012, 0.012, -0.02, 0.06, CREAM, PAINT, det=True)
                boxr(v, -0.08, 0.08, 0.0, 0.01, -0.17, -0.12, CREAM, PAINT, det=True)
                boxr(v, -0.006, 0.006, 0.0, 0.08, -0.17, -0.12, col, PAINT, det=True)
        for i, (bx, h) in enumerate(((1.45, 0.22), (1.45, 0.16), (1.47, 0.11))):
            y0 = 1.01 + sum(q[1] for q in ((1.45, 0.22), (1.45, 0.16), (1.47, 0.11))[:i])
            s = 0.3 - i * 0.07
            boxr(v, bx - s / 2 - 0.1, bx + s / 2 - 0.1, y0, y0 + h, 0.7, 0.7 + s, BULB[i + 1], PAPER, bev=0.005, det=True, aux=(1 + i, 0, 0))
        for i in range(3):
            vcyl(v, -0.75 + i * 0.12, 1.01, 1.13 + i * 0.03, 1.2, 0.03, CREAM, PAINT, n=6, det=True)
            sphere(v, (-0.75 + i * 0.12, 1.16 + i * 0.03, 1.2), 0.018, WARM, FIRE, n=4, m=3, sc=(1, 1.6, 1), det=True, glow=1.0)
        # Kirişten sarkan yıldızlar
        for i in range(5):
            xx = -1.2 + i * 0.6
            tube(v, [(xx, 2.36, 1.5), (xx, 2.16, 1.5)], 0.004, 0xD8D0C0, METAL, n=3, det=True, caps=False)
            star3d(v, (xx, 2.07, 1.5), 0.09, 0.03, GOLDC, GOLD, det=True)
        # Fıçı (−x)
        barrel(v, -2.25, 0.6)
    else:
        # Sıcak içecek kazanı, kupalar, simit, kavanozlar
        lathe(v, (-0.95, 1.01, 0.95), (0, 1, 0), [(0.0, 0.0), (0.2, 0.0), (0.24, 0.05), (0.24, 0.3), (0.255, 0.32), (0.235, 0.32), (0.0, 0.28)],
              0x3A3C3E, METAL, n=12)
        tube(v, [(-0.95, 1.29, 0.95), (-0.86, 1.36, 0.95), (-0.78, 1.5, 0.95)], 0.012, STEEL, METAL, n=4, det=True)
        for i in range(6):
            cx, cz = -0.45 + (i % 3) * 0.13, 0.82 + (i // 3) * 0.14
            vcyl(v, cx, 1.01, 1.12, cz, 0.042, [RED, CREAM][i % 2], PAINT, n=7, det=True)
            torus(v, (cx + 0.05, 1.065, cz), (0, 0, 1), 0.03, 0.008, [RED, CREAM][i % 2], PAINT, n=6, m=3)
        lathe(v, (0.5, 1.01, 0.98), (0, 1, 0), [(0.0, 0.0), (0.3, 0.0), (0.31, 0.03), (0.0, 0.03)], 0xB0A890, METAL, n=12, det=True)
        for i in range(5):
            torus(v, (0.38 + (i % 3) * 0.12, 1.06 + (i // 3) * 0.03, 0.92 + (i % 2) * 0.1), (0, 1, 0.3), 0.055, 0.02, 0x9A5A24, PAINT, n=8, m=4)
        for i in range(4):
            vcyl(v, 1.05 + i * 0.13, 1.01, 1.15, 1.2, 0.05, 0xD89A30, PAINT, n=7, det=True)
            vcyl(v, 1.05 + i * 0.13, 1.15, 1.18, 1.2, 0.052, [RED, CREAM][i % 2], PAINT, n=7, det=True)
        # Kirişten sarkan zencefilli kurabiye kalpleri (beyaz şekerli kenar)
        heart = []
        for k in range(16):
            t = 2 * math.pi * k / 16
            heart.append((0.016 * 16 * math.sin(t) ** 3 * 0.55, 0.016 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 0.55))
        for i in range(7):
            xx = -1.35 + i * 0.45
            yy = 2.08 + 0.06 * (i % 2)
            tube(v, [(xx, 2.36, 1.52), (xx, yy + 0.12, 1.52)], 0.004, RED, METAL, n=3, det=True, caps=False)
            prism(v, [(xx + p[0], yy + p[1]) for p in heart], 1.505, 1.535, 'xy', 0x8A5226, PAINT, det=True)
            prism(v, [(xx + p[0] * 0.82, yy + p[1] * 0.82 + 0.004) for p in heart], 1.535, 1.539, 'xy', 0xF0E8E0, PAINT, det=True)
        # Çuvallar (+x)
        for i, (sx, sz) in enumerate(((2.2, 0.45), (2.32, 0.95))):
            sphere(v, (sx, 0.3, sz), 0.3, 0xA08A64, CLOTH, n=9, m=6, sc=(1, 1.15, 0.9), lump=0.08, seed=i + 3)
            vcyl(v, sx, 0.62, 0.7, sz, 0.08, 0xA08A64, CLOTH, n=6, r2=0.12, det=True)
        boxr(v, 2.0, 2.5, 0.0, 0.34, -0.25, 0.15, WOODC, WOOD, bev=0.01, aux=(0, 0.11, 0))


def barrel(v, x, z):
    """Tahta fıçı: şişkin gövde, iki demir çember."""
    prof = [(0.0, 0.0), (0.28, 0.0)] + [(0.28 + 0.06 * math.sin(math.pi * k / 6), 0.8 * k / 6) for k in range(1, 6)] + [(0.28, 0.8), (0.0, 0.78)]
    lathe(v, (x, 0, z), (0, 1, 0), prof, 0x6A4A2C, WOOD, n=12, aux=(1, 0.11, 0))
    for yy in (0.16, 0.64):
        torus(v, (x, yy, z), (0, 1, 0), 0.315, 0.012, IRON, METAL, n=12, m=4)


def tente(v, col):
    """Çizgili tente: arkada 3,05, önde 2,4 m; önde dişli saçak, yanlarda düz saçak; arka yarıda kar yastığı."""
    rng = random.Random(col)
    n, W, zb, zf, y1, y0 = 8, 4.0, -1.3, 2.1, 3.05, 2.4
    S = 6

    def Y(z):
        u = (z - zb) / (zf - zb)
        return y1 + (y0 - y1) * u - 0.05 * math.sin(math.pi * u)
    for side in (1, -1):
        bm = bmesh.new()
        off = 0.0 if side > 0 else -0.014
        G = [[bm.verts.new((-W / 2 + W * i / n, Y(zb + (zf - zb) * j / S) + off, zb + (zf - zb) * j / S)) for j in range(S + 1)] for i in range(n + 1)]
        fc = []
        aux = []
        for i in range(n):
            for j in range(S):
                q = (G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]) if side < 0 else (G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j])
                bm.faces.new(q)
                fc.append(col if i % 2 == 0 else CREAM)
        for i in range(n + 1):
            for j in range(S + 1):
                aux.append((1.0 + j / S if side > 0 else 0.0, 0.0, 0.0))
        v.put(bm, col, CLOTH, False, aux, fcols=fc)
    # Ön saçak: düz bant ve yarım daire dişler (iki yüzlü)
    lip = 0.17
    for i in range(n):
        a = -W / 2 + W * i / n
        b = a + W / n
        c = col if i % 2 == 0 else CREAM
        for zz, s in ((zf + 0.004, 1), (zf - 0.004, -1)):
            bm = bmesh.new()
            pts = [(a, y0), (b, y0), (b, y0 - lip)] + [((a + b) / 2 + (b - a) / 2 * math.cos(math.pi * k / 6), y0 - lip - (b - a) / 2 * math.sin(math.pi * k / 6) * 1.1) for k in range(1, 6)] + [(a, y0 - lip)]
            vs = [bm.verts.new((p[0], p[1], zz)) for p in pts]
            f = bm.faces.new(vs if s > 0 else vs[::-1])
            f.normal_update()
            if f.normal.z * s < 0:
                f.normal_flip()
            v.put(bm, c, CLOTH)
    # Yan saçaklar
    for sx in (-1, 1):
        for s in (1, -1):
            bm = bmesh.new()
            xx = sx * (W / 2 + 0.004 * s)
            vs = []
            for j in range(S + 1):
                zz = zb + (zf - zb) * j / S
                vs.append((bm.verts.new((xx, Y(zz), zz)), bm.verts.new((xx, Y(zz) - lip, zz))))
            for j in range(S):
                f = bm.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1]))
                f.normal_update()
                if f.normal.x * sx * s < 0:
                    f.normal_flip()
            v.put(bm, col, CLOTH)
    # Kar yastığı: arka yarıda kalın, öne doğru düzensiz biter
    nx_, nz_ = 10, 5
    ends = [0.34 + 0.32 * rng.random() for _ in range(nx_ + 1)]
    bm = bmesh.new()
    G = []
    for i in range(nx_ + 1):
        x = -W / 2 + 0.06 + (W - 0.12) * i / nx_
        row = []
        for j in range(nz_ + 1):
            u = ends[i] * j / nz_
            z = zb + 0.05 + (zf - zb) * u
            th = 0.075 * (1 - (j / nz_) ** 2) * (0.75 + 0.5 * rng.random()) + 0.012
            if i in (0, nx_):
                th *= 0.4
            row.append(bm.verts.new((x, Y(z) + th, z)))
        G.append(row)
    for i in range(nx_):
        for j in range(nz_):
            bm.faces.new((G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]))
    for f in bm.faces:
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    v.put(bm, SNOWC, SNOW)


# ---------------------------------------------------------------- bank, hediye, şeker çubuğu
def bank(v):
    for s in (-1, 1):
        x = s * 0.75
        tube(v, [(x, 0.0, 0.21), (x, 0.42, 0.19)], 0.028, IRON, METAL, n=5, det=False)
        tube(v, [(x, 0.0, -0.21), (x, 0.42, -0.21), (x, 1.0, -0.31)], 0.028, IRON, METAL, n=5, det=False)
        boxr(v, x - 0.025, x + 0.025, 0.37, 0.42, -0.25, 0.25, IRON, METAL, bev=0.008)
        tube(v, [(x, 0.42, 0.19), (x, 0.63, 0.2), (x, 0.68, -0.05), (x, 0.66, -0.25)], 0.022, IRON, METAL, n=5, det=True)
        boxr(v, x - 0.05, x + 0.05, 0.0, 0.03, -0.27, 0.27, IRON, METAL, bev=0.006, det=True)
    for j in range(5):
        z0 = -0.23 + j * 0.094
        boxr(v, -0.95, 0.95, 0.42, 0.455, z0, z0 + 0.08, WOODC, WOOD, bev=0.008, aux=(0, 0, 0))
    for yy in (0.6, 0.74, 0.88):
        zz = -0.245 - (yy - 0.55) * 0.13
        boxr(v, -0.95, 0.95, yy, yy + 0.1, zz - 0.035, zz, WOODC, WOOD, bev=0.008, aux=(0, 0, 0))
    hfield(v, -0.72, 0.86, -0.2, 0.22, 8, 4, lambda x, z: 0.455 + pillow(0.07, 0.01, 0.79, 0.21, 0.065, 5)(x, z), SNOWC, SNOW)
    hfield(v, -0.82, 0.8, -0.395, -0.32, 8, 1, lambda x, z: 0.98 + pillow(-0.01, -0.357, 0.81, 0.04, 0.03, 6, 0.4)(x, z), SNOWC, SNOW)


def hediye(v, var):
    """Hediye paketi (oyun boyunu s ile ölçekler): 0 kırmızı altın kurdeleli küp, 1 yeşil uzun, 2 mavi yassı, 3 altın şapka kutusu."""
    paper = [0xC0282C, 0x2E7A44, 0x2F5FB0, 0xD8A640][var]
    rib = [0xE0B040, 0xC8282C, 0xF0F0F0, 0xB82024][var]
    if var == 3:
        vcyl(v, 0, 0, 0.62, 0, 0.5, paper, PAPER, n=16, bev=0.01, aux=(4, 0, 0))
        vcyl(v, 0, 0.56, 0.72, 0, 0.52, paper, PAPER, n=16, bev=0.012, aux=(4, 0, 0))
        boxr(v, -0.53, 0.53, 0.0, 0.73, -0.06, 0.06, rib, RIBBON, bev=0.004)
        boxr(v, -0.06, 0.06, 0.0, 0.73, -0.53, 0.53, rib, RIBBON, bev=0.004)
        bow(v, (0, 0.74, 0), 0.24, rib)
        return
    Wd, H, D = [(1.0, 0.8, 1.0), (0.72, 1.05, 0.72), (1.12, 0.52, 0.9)][var]
    boxr(v, -Wd / 2, Wd / 2, 0, H, -D / 2, D / 2, paper, PAPER, bev=0.015, aux=(var + 1, 0, 0))
    boxr(v, -Wd / 2 - 0.006, Wd / 2 + 0.006, 0, H + 0.006, -0.065, 0.065, rib, RIBBON, bev=0.004)
    boxr(v, -0.065, 0.065, 0, H + 0.006, -D / 2 - 0.006, D / 2 + 0.006, rib, RIBBON, bev=0.004)
    bow(v, (0, H + 0.01, 0), 0.22 * min(Wd, D) / 0.9, rib)


def cane_path(h, R, ns, na):
    p = [(0.0, (h - R) * i / ns, 0.0) for i in range(ns + 1)]
    p += [(0.0, h - R + math.sin(a) * R, R - math.cos(a) * R) for a in (math.pi * 0.95 * k / na for k in range(1, na + 1))]
    return p


def seker(v):
    """Şeker çubuğu direk (5,6 m, kıvrımı +z'ye): kıvrımın ucunda fener (kodun lambası ucun 0,2 m altında), fiyonk."""
    path = cane_path(5.6, 0.75, 6, 10)
    tube(v, path, 0.16, CREAM, CANDY, n=12, det=False, arc=0.62)
    e = Vector(path[-1])
    vcyl(v, 0, 0, 0.24, 0, 0.2, IRON, METAL, n=10)
    # Fener: kanca, çatı, camlı gövde, dip
    ey = e.y - 0.02
    torus(v, (e.x, ey - 0.04, e.z), (1, 0, 0), 0.035, 0.008, IRON, METAL, n=6, m=3)
    lathe(v, (e.x, 0, e.z), (0, 1, 0), [(0.0, ey - 0.03), (0.05, ey - 0.06), (0.15, ey - 0.12), (0.16, ey - 0.14), (0.0, ey - 0.13)], IRON, METAL, n=6)
    lathe(v, (e.x, 0, e.z), (0, 1, 0), [(0.0, ey - 0.14), (0.115, ey - 0.14), (0.115, ey - 0.4), (0.0, ey - 0.4)], WARM, GLASSC, n=6, glow=1.0)
    for k in range(6):
        a = 2 * math.pi * k / 6
        tube(v, [(e.x + math.cos(a) * 0.12, ey - 0.14, e.z + math.sin(a) * 0.12), (e.x + math.cos(a) * 0.12, ey - 0.4, e.z + math.sin(a) * 0.12)], 0.012, IRON, METAL, n=4, det=True)
    lathe(v, (e.x, 0, e.z), (0, 1, 0), [(0.0, ey - 0.4), (0.13, ey - 0.4), (0.09, ey - 0.46), (0.0, ey - 0.47)], IRON, METAL, n=6)
    # Fiyonk ve arkasında göknar dalcıkları
    bow(v, (0, 3.25, 0.17), 0.28, 0xB02024)
    rr = random.Random(3)
    for (yy, a) in ((3.33, 0.3), (3.33, math.pi - 0.3), (3.08, -math.pi / 2)):
        frond(v, yy, a, 0.55, 0.16, 0.6, rr)


def tak(v):
    """Giriş takı (kodun tak ölçüleri; merkez kendi orijininde): iki iri şeker çubuğu (x = ±4,4, kıvrım içe), kırmızı tabela,
    altın çerçeve, krem kar taneleri, yıldız, çelenkler, tabelanın altında ampullü göknar dizisi."""
    for sx, yaw in ((-1, math.pi / 2), (1, -math.pi / 2)):
        with at(v, Tr(sx * 4.4, 0, 0) @ Rot(yaw)):
            tube(v, cane_path(6.6, 1.9, 8, 16), 0.27, CREAM, CANDY, n=16, det=False, arc=1.0)
            vcyl(v, 0, 0, 0.3, 0, 0.33, IRON, METAL, n=12)
    boxr(v, -2.5, 2.5, 4.5, 5.5, -0.08, 0.08, 0xA32024, PWOOD, bev=0.02, aux=(0, 0.2, 0))
    for (a, b) in ((4.48, 4.58), (5.42, 5.52)):
        boxr(v, -2.54, 2.54, a, b, -0.1, 0.1, GOLDC, GOLD, bev=0.012)
    for sx in (-1, 1):
        boxr(v, sx * 2.44, sx * 2.54, 4.48, 5.52, -0.1, 0.1, GOLDC, GOLD, bev=0.012)
    for i in range(-2, 3):
        flake(v, (i * 0.95, 5.0, 0.085), 0.24, CREAM)
    star3d(v, (0, 6.5, 0), 1.15, 0.34, 0xF2C440, GOLD, glow=0.45)
    for sx in (-1, 1):
        wreath(v, (sx * 4.4, 3.2, 0.33), 0.58)
    a0, a1 = (-2.45, 4.56, 0.12), (2.45, 4.56, 0.12)
    tube(v, [hang(a0, a1, 0.14, k / 10) for k in range(11)], 0.07, FIR_T, NEEDLE, n=6, det=False)
    for i in range(-3, 4):
        x = i * 0.8
        t = (x - a0[0]) / (a1[0] - a0[0])
        yy = hang(a0, a1, 0.14, t)[1]
        tube(v, [(x, yy - 0.03, 0.2), (x, 4.46, 0.2)], 0.006, IRON, METAL, n=3, det=True, caps=False)
        bulb(v, (x, 4.47, 0.2), 0xFFE8C0, 1.3)


def flake(v, c, R, col):
    """Altı kollu kar tanesi (yassı, on iki köşeli yıldız)."""
    pts = []
    for k in range(12):
        a = math.pi / 2 + k * math.pi / 6
        r = R if k % 2 == 0 else R * 0.24
        pts.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r))
    prism(v, pts, c[2] - 0.012, c[2] + 0.012, 'xy', col, PAINT)


def wreath(v, c, R):
    """Çelenk (yüzü +z): göknar halka, altta kırmızı fiyonk, yemişler, kozalaklar."""
    torus(v, c, (0, 0, 1), R, R * 0.33, FIR_T, NEEDLE, n=18, m=6, det=False, M=Sc(1, 1, 0.75))
    bow(v, (c[0], c[1] - R * 0.95, c[2] + R * 0.25), R * 0.42, 0xB02024)
    rr = random.Random(int(c[0] * 10) + 99)
    for k in range(7):
        a = 0.6 + k * 0.78 + rr.uniform(-0.2, 0.2)
        sphere(v, (c[0] + math.cos(a) * R * 1.05, c[1] + math.sin(a) * R * 1.05, c[2] + R * 0.24), R * 0.07, 0xC0282A, ORN, n=5, m=4, det=True)
    for k in range(3):
        a = 1.3 + k * 2.1
        sphere(v, (c[0] + math.cos(a) * R * 0.92, c[1] + math.sin(a) * R * 0.92, c[2] + R * 0.2), R * 0.1, 0x6A4A2E, WOOD, n=6, m=4, sc=(0.8, 1.3, 0.8), det=True)


# ---------------------------------------------------------------- kardan adam, ateş varili
def kardan(v, pilot):
    """Kardan adam (kodun ölçüleri, s = 1; oyun ölçekler): üç kar topu, kömür gözler, ağız ve düğmeler, havuç, dal kollar, örgü atkı;
    silindir şapka ya da pilot başlığı ve gözlüğü (pilotun atkısı beyaz ipek)."""
    sphere(v, (0, 0.55, 0), 0.75, SNOWC, SNOW, n=16, m=11, sc=(1, 0.68 / 0.75, 1), lump=0.035, seed=1)
    sphere(v, (0, 1.4, 0), 0.54, SNOWC, SNOW, n=14, m=10, sc=(1, 0.5 / 0.54, 1), lump=0.03, seed=2)
    sphere(v, (0, 2.06, 0), 0.36, SNOWC, SNOW, n=12, m=9, sc=(1, 0.35 / 0.36, 1), lump=0.02, seed=3)
    lathe(v, (0, 0, 0), (0, 1, 0), [(1.0, -0.02), (0.92, 0.06), (0.76, 0.13), (0.6, 0.16)], SNOWC, SNOW, n=16, facing=(0, 1, 0), post=lumps(0.04, 9))
    cyl(v, (0, 2.03, 0.535), 0.062, 0.44, 'z', 0xE07A28, VEG, n=7, r2=0.008, M=Rot(0, 0.1, 0))
    for sx in (-1, 1):
        sphere(v, (sx * 0.13, 2.16, 0.315), 0.042, COAL, DARK, n=6, m=4, sc=(1, 1, 0.7), lump=0.15, seed=11 + sx, det=True)
    for i in range(5):
        x = -0.12 + 0.06 * i
        yy = 1.95 + 0.035 * (x / 0.12) ** 2
        zz = math.sqrt(max(0.0, 0.36 ** 2 - x * x - (yy - 2.06) ** 2)) - 0.005
        sphere(v, (x, yy, zz), 0.022, COAL, DARK, n=5, m=3, lump=0.2, seed=20 + i, det=True)
    for i, yy in enumerate((1.24, 1.42, 1.6)):
        zz = 0.54 * math.sqrt(max(0.0, 1 - ((yy - 1.4) / 0.5) ** 2))
        sphere(v, (0, yy, zz), 0.045, COAL, DARK, n=6, m=4, sc=(1, 1, 0.7), lump=0.15, seed=30 + i, det=True)
    for sx in (-1, 1):
        a0, a1 = Vector((sx * 0.46, 1.5, 0.0)), Vector((sx * 1.15, 1.92, 0.1))
        tube(v, [a0, a0.lerp(a1, 0.5) + Vector((0, 0.04, 0)), a1], 0.032, 0x4A3624, WOOD, n=5, det=False, r_end=0.016)
        m = a0.lerp(a1, 0.72)
        tube(v, [m, m + Vector((sx * 0.1, 0.2, 0.04))], 0.014, 0x4A3624, WOOD, n=4, det=True, r_end=0.006)
        tube(v, [a1, a1 + Vector((sx * 0.12, -0.03, 0.07))], 0.012, 0x4A3624, WOOD, n=4, det=True, r_end=0.005)
    scarf = 0xEEEAE0 if pilot else 0xB02A28
    stripe = 0xC8C0B0 if pilot else CREAM
    torus(v, (0, 1.79, 0), (0, 1, 0), 0.32, 0.075, scarf, KNIT, n=14, m=6, det=False)
    pts = [Vector((0.2, 1.76, 0.3)), Vector((0.25, 1.6, 0.42)), Vector((0.27, 1.42, 0.5)), Vector((0.27, 1.27, 0.52))]
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        d = (b - a)
        M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        box(v, (0, 0, 0), (0.17, d.length + 0.01, 0.035), scarf if i != 1 else stripe, KNIT, bev=0.008, M=M)
    for k in range(5):
        x = 0.27 + (k - 2) * 0.032
        tube(v, [(x, 1.27, 0.525), (x + 0.005, 1.2, 0.53)], 0.008, scarf, KNIT, n=3, det=True)
    if not pilot:
        with at(v, Tr(0, 2.33, -0.01) @ Rot(0, 0, 0.1)):
            vcyl(v, 0, 0.0, 0.045, 0, 0.46, 0x22242A, PAINT, n=16, bev=0.01)
            vcyl(v, 0, 0.03, 0.44, 0, 0.29, 0x22242A, PAINT, n=14, r2=0.31, bev=0.01)
            vcyl(v, 0, 0.05, 0.14, 0, 0.3, 0xB02A28, RIBBON, n=14)
            for k in range(2):
                prism(v, [(0.0, 0.0), (0.04, 0.03), (0.09, 0.02), (0.14, 0.05), (0.1, -0.01), (0.05, -0.02)], -0.006, 0.006, 'xy', 0x1E5A2A, PAINT,
                      det=True, M=Tr(0.2, 0.12, 0.22) @ Rot(-0.5 + k * 1.0, 0, 0.3 + k * 0.6))
            for k in range(3):
                sphere(v, (0.21 + 0.025 * k, 0.12 + 0.02 * (k % 2), 0.235), 0.022, 0xC0282A, ORN, n=5, m=3, det=True)
    else:
        lathe(v, (0, 2.06, -0.005), (0, 1, 0), [(0.0, 0.405)] + [(0.39 * math.sin(math.pi / 2 * k / 6), 0.39 * math.cos(math.pi / 2 * k / 6) + 0.015) for k in range(1, 7)] + [(0.385, -0.02)],
              0x5A3D28, LEATHER, n=16, out=(0, 0, 0))
        for sx in (-1, 1):
            box(v, (sx * 0.345, 1.94, -0.02), (0.07, 0.3, 0.22), 0x5A3D28, LEATHER, bev=0.03, seg=2, M=Rot(0, 0, sx * 0.12))
            tube(v, [(sx * 0.33, 1.8, 0.04), (sx * 0.2, 1.73, 0.2), (0.0, 1.71, 0.26)], 0.012, 0x3E2A1C, LEATHER, n=4, det=True)
        torus(v, (0, 2.27, -0.01), (0, 1, 0.18), 0.385, 0.018, 0x2A2420, LEATHER, n=16, m=4, det=False)
        for sx in (-1, 1):
            M = Tr(sx * 0.13, 2.3, 0.31) @ Rot(sx * -0.32, -0.55, 0)
            with at(v, M):
                cyl(v, (0, 0, 0.0), 0.095, 0.07, 'z', 0x6A5A48, LEATHER, n=10, r2=0.085)
                cyl(v, (0, 0, 0.038), 0.075, 0.01, 'z', 0x9EC4D6, ORN, n=10)
        tube(v, [(-0.04, 2.31, 0.345), (0.04, 2.31, 0.345)], 0.014, 0x6A5A48, LEATHER, n=4, det=True)


def varil(v):
    """Ateş varili (kodun ölçüleri: 0,42 m yarıçap, 0,95 m): paslı ve isli gövde, iki çember, dipte delikler (dokuda, gece kor),
    içinde kütükler ve alev."""
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.0, 0.0), (0.41, 0.0), (0.42, 0.03), (0.42, 0.92), (0.435, 0.95), (0.42, 0.968), (0.405, 0.94),
                                    (0.405, 0.55), (0.0, 0.53)], RUST, METAL, n=14, aux=(1, 0, 0),
          segcol=lambda i, k: RUST if i < 4 else (0x2A2420 if i < 7 else 0x3A3632))
    for yy in (0.32, 0.63):
        torus(v, (0, yy, 0), (0, 1, 0), 0.425, 0.014, 0x4A3A30, METAL, n=14, m=4, det=False, aux=(1, 0, 0))
    rr = random.Random(5)
    for k in range(3):
        a = k * 2.1 + 0.4
        p0 = Vector((math.cos(a) * 0.36, 0.62, math.sin(a) * 0.36))
        p1 = Vector((-math.cos(a) * 0.12, 1.02 + 0.06 * k, -math.sin(a) * 0.12))
        tube(v, [p0, p1], 0.055, 0x4A3628, WOOD, n=6, det=False)
    for k, (h, rad, col) in enumerate(((0.56, 0.16, 0xFF8A2A), (0.45, 0.12, 0xFFB040), (0.36, 0.1, 0xFFD060))):
        a = k * 2.3
        cx, cz = math.cos(a) * 0.08, math.sin(a) * 0.08
        prof = [(0.0, 0.8), (rad, 0.84), (rad * 1.0, 0.95 + h * 0.12), (rad * 0.55, 0.95 + h * 0.48), (rad * 0.2, 0.95 + h * 0.8), (0.0, 0.95 + h)]

        def twist(bm, a=a):
            for vt in bm.verts:
                t = max(0.0, (vt.co.y - 0.9) / 0.9)
                ang = t * 1.4 + a
                x, z = vt.co.x, vt.co.z
                vt.co.x = x * math.cos(ang) - z * math.sin(ang) + 0.06 * t * math.sin(a + 1)
                vt.co.z = x * math.sin(ang) + z * math.cos(ang) + 0.06 * t * math.cos(a + 1)
        lathe(v, (cx, 0, cz), (0, 1, 0), prof, col, FIRE, n=6, glow=1.0, post=twist)


# ---------------------------------------------------------------- atlıkarınca
def atli_taban(v):
    """Sabit kaide (kodun 6,5 m tahta halkası ve 6 m kırmızı kaidesi; üstü 0,42'de, dönen zemin orada başlar), giriş basamağı."""
    lathe(v, (0, 0, 0), (0, 1, 0), [(5.9, 0.2), (6.5, 0.2), (6.55, 0.17), (6.55, 0.0), (5.9, 0.0)], WOODC, WOOD, n=32, closed=True, aux=(0, 0, 0))
    lathe(v, (0, 0, 0), (0, 1, 0), [(5.6, 0.42), (6.02, 0.42), (6.02, 0.2), (5.6, 0.2)], RED, PAINT, n=32, closed=True,
          segcol=lambda i, k: (GOLDC if i == 0 else (RED if k % 2 else CREAM)))
    for yy in (0.215, 0.405):
        torus(v, (0, yy, 0), (0, 1, 0), 6.03, 0.018, GOLDC, GOLD, n=32, m=4, det=False)
    boxr(v, -0.85, 0.85, 0.0, 0.2, 6.5, 6.95, WOODC, WOOD, bev=0.012, aux=(0, 0.15, 0))


def atli_ust(v):
    """Dönen üst (taban kodun 0,56 m'si): zemin, aynalı orta kule, dilimli külah (altı koyu), saçak bandı ve dişleri, tepe davulu ve
    tepelik, sekiz pirinç direk, direklere asılı sekiz oyuncak uçak ve çocuklar, saçakta ampuller."""
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.0, 0.1), (5.8, 0.1), (5.83, 0.05), (5.8, 0.0), (0.0, 0.0)], 0xC9A878, WOOD, n=32, aux=(0, 0, 0))
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.0, 0.1), (1.25, 0.1), (1.25, 0.35), (1.2, 0.4), (1.2, 4.0), (1.25, 4.05), (1.25, 4.3), (0.0, 4.3)], CREAM, PAINT, n=16,
          segcol=lambda i, k: GOLDC if i in (1, 2, 5, 6) else (GOLDC if k % 4 == 0 else (CREAM if k % 2 else BLUE)))
    for k in range(4):
        a = (k * 4 + 0.5) / 16 * 2 * math.pi
        c = (math.cos(a) * 1.215, 2.2, -math.sin(a) * 1.215)
        box(v, c, (0.36, 2.6, 0.02), 0xD0D6DA, ORN, M=Rot(a + math.pi / 2), det=True)
    prof = [(1.4, 6.3), (2.6, 5.98), (3.8, 5.63), (5.0, 5.13), (6.2, 4.5)]
    # Külahın karı tentedeki kuralla (aux.x = 1 + u): tepede kalın, eteğe doğru düzensiz ve keskin kenarla biter (~2,8–4,5 m)
    lathe(v, (0, 0, 0), (0, 1, 0), prof, RED, CLOTH, n=16, facing=(0, 1, 0), segcol=lambda i, k: CREAM if k % 2 else RED,
          aux=lambda co: (1.0 + min(1.0, max(0.0, (math.hypot(co.x, co.z) - 1.4) / 3.6)), 0.0, 0.0))
    lathe(v, (0, 0, 0), (0, 1, 0), [(r, y - 0.04) for (r, y) in prof], 0x7A1E20, PAINT, n=16, facing=(0, -1, 0))
    for k in range(16):
        a = k / 16 * 2 * math.pi
        tube(v, [(math.cos(a) * 1.4, 6.25, -math.sin(a) * 1.4), (math.cos(a) * 6.15, 4.44, -math.sin(a) * 6.15)], 0.035, GOLDC, GOLD, n=4, det=True)
    N = 32
    for s in (1, -1):
        rr = 6.2 + 0.006 * s
        lathe(v, (0, 0, 0), (0, 1, 0), [(rr, 4.5), (rr, 3.95)], RED, PAINT, n=N, segcol=lambda i, k: GOLDC if k % 2 else RED,
              post=(lambda bm, s=s: [f.normal_flip() for f in bm.faces if (f.calc_center_median().x * f.normal.x + f.calc_center_median().z * f.normal.z) * s < 0]))
    for k in range(N):
        a0, a1 = k / N * 2 * math.pi, (k + 1) / N * 2 * math.pi
        for s in (1, -1):
            rr = 6.2 + 0.006 * s
            bm = bmesh.new()
            pts = [(a0, 3.95), (a1, 3.95)] + [((a0 + a1) / 2 + (a1 - a0) / 2 * math.cos(math.pi * j / 5), 3.95 - 0.33 * math.sin(math.pi * j / 5)) for j in range(1, 5)]
            vs = [bm.verts.new((math.cos(a) * rr, y, -math.sin(a) * rr)) for (a, y) in pts]
            f = bm.faces.new(vs)
            f.normal_update()
            mid = f.calc_center_median()
            if (mid.x * f.normal.x + mid.z * f.normal.z) * s < 0:
                f.normal_flip()
            v.put(bm, RED if k % 2 else GOLDC, PAINT)
    for k in range(40):
        a = (k + 0.5) / 40 * 2 * math.pi
        bulb(v, (math.cos(a) * 6.23, 3.97, -math.sin(a) * 6.23), [WARM, 0xFFC848][k % 2], 0.9)
    lathe(v, (0, 0, 0), (0, 1, 0), [(1.4, 6.26), (1.42, 6.3), (1.42, 6.9), (1.47, 6.92), (1.2, 7.15), (0.6, 7.33), (0.0, 7.38)], GOLDC, PAINT, n=16,
          segcol=lambda i, k: (GOLDC if k % 2 else RED) if i == 1 else RED if i >= 3 else GOLDC, out=(0, 6.4, 0))
    sphere(v, (0, 7.56, 0), 0.2, GOLDC, GOLD, n=8, m=6)
    vcyl(v, 0, 7.7, 8.15, 0, 0.05, GOLDC, GOLD, n=6, r2=0.005)
    prism(v, [(0.0, 7.95), (0.42, 7.88), (0.0, 7.8)], -0.005, 0.005, 'xy', RED, CLOTH, det=True)
    body = [RED, BLUE, GOLDC, GREEN, CREAM, PURPLE, ORANGE, SLATE]
    for i in range(8):
        a = i / 8 * 2 * math.pi
        px, pz = math.cos(a) * 4.3, -math.sin(a) * 4.3
        tube(v, [(px, 0.1, pz), (px, 5.42, pz)], 0.05, GOLDC, GOLD, n=6, det=False, arc=0.25)
        with at(v, Tr(px, 0, pz) @ Rot(a + math.pi)):
            toy_plane(v, 1.75 if i % 2 else 1.15, body[i], CREAM if i % 2 else RED, i)


def toy_plane(v, y, body, wing, seed):
    """Atlıkarınca uçağı (burnu +z): yuvarlak gövde, alçak kanat, kuyruk, pervane, açık kokpitte çocuk."""
    rr = random.Random(seed)
    lathe(v, (0, y, 0), (0, 0, 1), [(0.0, -1.38), (0.07, -1.25), (0.2, -0.85), (0.33, -0.3), (0.39, 0.2), (0.4, 0.65), (0.35, 0.92), (0.22, 1.04), (0.0, 1.07)],
          body, PAINT, n=10, segcol=lambda i, k: GOLDC if i == 5 else body)
    lathe(v, (0, y, 1.04), (0, 0, 1), [(0.0, 0.0), (0.12, 0.02), (0.1, 0.1), (0.0, 0.18)], 0x33363A, PAINT, n=8)
    box(v, (0, 0, 0), (0.08, 0.95, 0.012), 0x33363A, PAINT, M=Tr(0, y, 1.15) @ Rot(0, 0, 0.5), det=True)
    wingp = [(0.0, 0.42), (1.2, 0.36), (1.33, 0.22), (1.33, -0.02), (1.2, -0.14), (0.0, -0.18)]
    poly = wingp + [(-x, z) for (x, z) in reversed(wingp[1:-1])]
    prism(v, poly, y - 0.2, y - 0.12, 'xz', wing, PAINT, bev=0.02)
    tail = [(0.0, -1.05), (0.5, -1.1), (0.55, -1.25), (0.45, -1.36), (0.0, -1.32)]
    prism(v, tail + [(-x, z) for (x, z) in reversed(tail[1:-1])], y + 0.02, y + 0.07, 'xz', wing, PAINT, bev=0.01)
    prism(v, [(-1.05, y + 0.05), (-1.25, y + 0.55), (-1.4, y + 0.58), (-1.38, y + 0.05)], -0.03, 0.03, 'zy', wing, PAINT, bev=0.01)
    torus(v, (0, y + 0.36, -0.05), (0, 1, 0), 0.2, 0.035, 0x3A2C22, LEATHER, n=10, m=4, M=Sc(1, 1, 1.4))
    lathe(v, (0, y + 0.345, -0.05), (0, 1, 0), [(0.0, 0.0), (0.19, 0.012), (0.0, 0.012)], 0x1E1C1A, DARK, n=10, M=Sc(1, 1, 1.4), det=True)
    coat = [0x2C4A6E, 0x8A2C2C, 0x3C6A4A, 0xA8742C][seed % 4]
    lathe(v, (0, y + 0.3, -0.08), (0, 1, 0), [(0.0, 0.0), (0.15, 0.02), (0.14, 0.2), (0.09, 0.32), (0.0, 0.34)], coat, CLOTH, n=8)
    sphere(v, (0, y + 0.74, -0.06), 0.105, 0xE0B294, SKIN, n=8, m=6)
    lathe(v, (0, y + 0.76, -0.07), (0, 1, 0), [(0.11, -0.01), (0.115, 0.04), (0.08, 0.11), (0.0, 0.14)], BULB[seed % 4], KNIT, n=8, out=(0, -0.05, 0))
    sphere(v, (0, y + 0.92, -0.07), 0.035, CREAM, KNIT, n=5, m=4, det=True)
    for sx in (-1, 1):
        tube(v, [(sx * 0.12, y + 0.6, -0.05), (sx * 0.16, y + 0.62, 0.1), (sx * 0.08, y + 0.56, 0.22)], 0.03, coat, CLOTH, n=4, det=True)


# ---------------------------------------------------------------- dönme dolap ve gişe
H_HUB = 8.26


def dolap_ayak(v):
    """Ayak (taban kodun 0,14 m'si): ortasında kabin çukuru olan tahta platform, dört kırmızı ayak, krem kuşaklar, göbek yatağı,
    mil, arkada ve yanlarda korkuluk."""
    H = H_HUB
    for (x0, x1, z0, z1) in ((-4.7, 4.7, 1.0, 2.7), (-4.7, 4.7, -2.7, -1.0), (-4.7, -1.3, -1.0, 1.0), (1.3, 4.7, -1.0, 1.0)):
        boxr(v, x0, x1, 0.0, 0.35, z0, z1, WOODC, WOOD, bev=0.012, aux=(2, 0.16, 0))
    boxr(v, -1.3, 1.3, -0.3, -0.25, -1.0, 1.0, 0x2A2622, DARK)
    for s in (-1, 1):
        for d in (-1, 1):
            tube(v, [(0, H, s * 1.35), (d * 3.7, 0.26, s * 2.1)], 0.13, RED, PAINT, n=8, det=False)
            boxr(v, d * 3.7 - 0.3, d * 3.7 + 0.3, 0.35, 0.41, s * 2.1 - 0.3, s * 2.1 + 0.3, IRON, METAL, bev=0.01)
        tube(v, [(-2.02, 4.0, s * 1.72), (2.02, 4.0, s * 1.72)], 0.08, CREAM, PAINT, n=8, det=False)
        tube(v, [(-1.0, 6.1, s * 1.5), (1.0, 6.1, s * 1.5)], 0.06, CREAM, PAINT, n=6, det=False)
        boxr(v, -0.4, 0.4, H - 0.45, H + 0.3, s * 1.18, s * 1.48, 0x8A2020, PAINT, bev=0.03)
    cyl(v, (0, H, 0), 0.17, 3.2, 'z', STEEL, METAL, n=12)
    for x in np.linspace(-4.55, 4.55, 9):
        vcyl(v, float(x), 0.35, 1.25, -2.6, 0.035, CREAM, PAINT, n=5, det=True)
    tube(v, [(-4.55, 1.22, -2.6), (4.55, 1.22, -2.6)], 0.04, CREAM, PAINT, n=5, det=True)
    for sx in (-1, 1):
        for z in np.linspace(-2.6, 2.6, 6):
            vcyl(v, sx * 4.6, 0.35, 1.25, float(z), 0.035, CREAM, PAINT, n=5, det=True)
        tube(v, [(sx * 4.6, 1.22, -2.6), (sx * 4.6, 1.22, 2.6)], 0.04, CREAM, PAINT, n=5, det=True)


def dolap_cember(v):
    """Dönen çember (göbek orijinde, z ekseni çevresinde döner): iki yanda dış jant (kırmızı-krem), iç halka, sekizer parmaklık,
    kabin milleri, göbek ve önünde yıldız, iki yüzde 24'er ampul."""
    R = 6.8
    for s in (-1, 1):
        zz = s * 0.95
        torus(v, (0, 0, zz), (0, 0, 1), R, 0.085, RED, PAINT, n=48, m=5, det=False, segcol=lambda i, k: RED if (k // 2) % 2 else CREAM)
        torus(v, (0, 0, zz), (0, 0, 1), R * 0.62, 0.055, CREAM, PAINT, n=32, m=4, det=False)
        for k in range(8):
            a = k / 8 * 2 * math.pi
            tube(v, [(math.cos(a) * 0.45, math.sin(a) * 0.45, zz), (math.cos(a) * R, math.sin(a) * R, zz)], 0.045, CREAM, PAINT, n=4, det=False)
            a2 = (k + 0.5) / 8 * 2 * math.pi
            tube(v, [(math.cos(a) * R * 0.62, math.sin(a) * R * 0.62, zz), (math.cos(a2) * R, math.sin(a2) * R, zz)], 0.03, CREAM, PAINT, n=4, det=True)
        for k in range(24):
            a = (k + 0.5) / 24 * 2 * math.pi
            M = Tr(math.cos(a) * R, math.sin(a) * R, zz) @ Matrix.Rotation(-s * math.pi / 2, 4, 'X')
            with at(v, M):
                bulb(v, (0, -0.09, 0), BULB[k % 4], 0.9)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        cyl(v, (math.cos(a) * R, math.sin(a) * R, 0), 0.06, 1.98, 'z', 0x44484C, METAL, n=6)
    cyl(v, (0, 0, 0), 0.5, 2.1, 'z', 0x8A2020, PAINT, n=14)
    star3d(v, (0, 0, 1.15), 1.4, 0.3, 0xF2C440, GOLD, glow=0.45)


def dolap_kabin(v):
    """Kabin (asıldığı mil orijinde): dilimli kova, içi koyu, kenarında kasnak; iki askı kolu, dilimli çatı ve tepelik; iki yolcu."""
    prof = [(0.0, -1.75), (0.6, -1.75), (0.66, -1.62), (0.82, -0.97), (0.86, -0.94), (0.8, -0.98), (0.64, -1.58), (0.0, -1.6)]
    lathe(v, (0, 0, 0), (0, 1, 0), prof, RED, PAINT, n=16, segcol=lambda i, k: (RED if k % 2 else CREAM) if i < 4 else 0x3A2C28)
    for sx in (-1, 1):
        tube(v, [(sx * 0.72, -0.95, 0), (sx * 0.72, -0.15, 0), (sx * 0.3, 0.12, 0)], 0.03, 0x44484C, METAL, n=5, det=False)
    lathe(v, (0, 0, 0), (0, 1, 0), [(0.0, 0.3), (0.5, 0.1), (0.95, -0.12), (0.95, -0.16), (0.0, -0.05)], CREAM, PAINT, n=12,
          segcol=lambda i, k: (CREAM if k % 2 else GREEN) if i < 3 else 0x3A2C28)
    for k in range(12):
        a0, a1 = k / 12 * 2 * math.pi, (k + 1) / 12 * 2 * math.pi
        for s in (1, -1):
            rr = 0.955 + 0.004 * s
            bm = bmesh.new()
            pts = [(a0, -0.16)] + [((a0 + a1) / 2 + (a1 - a0) / 2 * math.cos(math.pi * j / 4), -0.16 - 0.12 * math.sin(math.pi * j / 4)) for j in range(1, 4)] + [(a1, -0.16)]
            vs = [bm.verts.new((math.cos(a) * rr, y, -math.sin(a) * rr)) for (a, y) in pts]
            f = bm.faces.new(vs)
            f.normal_update()
            mid = f.calc_center_median()
            if (mid.x * f.normal.x + mid.z * f.normal.z) * s < 0:
                f.normal_flip()
            v.put(bm, GREEN if k % 2 else CREAM, PAINT, det=True)
    sphere(v, (0, 0.34, 0), 0.07, GOLDC, GOLD, n=6, m=4, det=True)
    torus(v, (0, 0, 0), (0, 0, 1), 0.1, 0.03, 0x44484C, METAL, n=8, m=4, det=True)
    boxr(v, -0.55, 0.55, -1.38, -1.3, -0.25, 0.25, WOODC, WOOD, det=True)
    for u, c, h in ((-0.28, 0x2C4A6E, RED), (0.28, 0x8A2C2C, CREAM)):
        lathe(v, (u, -1.32, 0), (0, 1, 0), [(0.0, 0.0), (0.17, 0.02), (0.16, 0.3), (0.1, 0.44), (0.0, 0.46)], c, CLOTH, n=8)
        sphere(v, (u, -0.72, 0), 0.12, 0xE0B294, SKIN, n=8, m=6)
        lathe(v, (u, -0.7, -0.01), (0, 1, 0), [(0.125, -0.01), (0.13, 0.04), (0.09, 0.12), (0.0, 0.15)], h, KNIT, n=8, out=(0, -0.05, 0))


def gise(v):
    """Bilet gişesi (taban kodun 0,14 m'si): kırmızı boyalı tahta kulübe, krem köşeler, önde ışıklı pencere ve tezgâh, üstünde tabela,
    yeşil-krem dilimli piramit çatı (tepe 3,2 m) ve üstünde kar."""
    boxr(v, -0.9, 0.9, 0.0, 2.2, -0.8, 0.8, 0xA82A26, PWOOD, bev=0.015, aux=(1, 0.13, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            boxr(v, sx * 0.9 - 0.06, sx * 0.9 + 0.06, 0.0, 2.2, sz * 0.8 - 0.06, sz * 0.8 + 0.06, CREAM, PAINT, bev=0.012)
    boxr(v, -0.55, 0.55, 1.0, 1.7, 0.8, 0.815, WARM, GLASSC, glow=0.8)
    for (a, b, c_, d) in ((-0.62, 0.62, 0.94, 1.0), (-0.62, 0.62, 1.7, 1.76), (-0.62, -0.55, 1.0, 1.7), (0.55, 0.62, 1.0, 1.7), (-0.03, 0.03, 1.0, 1.7)):
        boxr(v, a, b, c_, d, 0.8, 0.84, CREAM, PAINT, bev=0.005)
    boxr(v, -0.7, 0.7, 0.94, 0.99, 0.78, 1.05, WOODC, WOOD, bev=0.008)
    boxr(v, -0.7, 0.7, 1.82, 2.12, 0.8, 0.86, CREAM, PWOOD, bev=0.01, aux=(0, 0, 0))
    for i in range(-2, 3):
        star3d(v, (i * 0.25, 1.97, 0.87), 0.07, 0.025, RED, PAINT, det=True)
    apex = Vector((0, 3.2, 0))
    corners = [Vector((1.2, 2.2, -1.1)), Vector((1.2, 2.2, 1.1)), Vector((-1.2, 2.2, 1.1)), Vector((-1.2, 2.2, -1.1))]
    for q in range(4):
        a, b = corners[q], corners[(q + 1) % 4]
        for j in range(4):
            p0, p1 = a.lerp(b, j / 4), a.lerp(b, (j + 1) / 4)
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new(apex), bm.verts.new(p0), bm.verts.new(p1)])
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
            v.put(bm, GREEN if j % 2 else CREAM, PAINT)
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new(a), bm.verts.new(b), bm.verts.new(b + Vector((0, -0.1, 0))), bm.verts.new(a + Vector((0, -0.1, 0)))])
        f.normal_update()
        if f.normal.dot(Vector((a.x + b.x, 0, a.z + b.z))) < 0:
            f.normal_flip()
        v.put(bm, CREAM, PAINT)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(c + Vector((0, -0.1, 0))) for c in corners])
    f.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    v.put(bm, 0x3A2C28, PAINT)
    rng = random.Random(8)
    bm = bmesh.new()
    top = bm.verts.new(apex + Vector((0, 0.06, 0)))
    ring = []
    for k in range(16):
        t = k / 16
        q, u = int(t * 4), t * 4 % 1
        p = corners[q].lerp(corners[(q + 1) % 4], u)
        f = 0.42 + 0.22 * rng.random()
        pp = apex.lerp(p, f)
        ring.append(bm.verts.new(pp + Vector((0, 0.05, 0))))
    for k in range(16):
        f = bm.faces.new((top, ring[k], ring[(k + 1) % 16]))
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
    v.put(bm, SNOWC, SNOW)


# ---------------------------------------------------------------- parçalar
PARTS = [('agac', agac), ('tezgah_0', lambda v: tezgah(v, 0)), ('tezgah_1', lambda v: tezgah(v, 1))]
PARTS += [(f'tente_{i}', (lambda c: lambda v: tente(v, c))(c)) for i, c in enumerate((RED, GREEN, BLUE, GOLDC, PURPLE))]
PARTS += [('bank', bank)] + [(f'hediye_{i}', (lambda i: lambda v: hediye(v, i))(i)) for i in range(4)]
PARTS += [('seker', seker), ('tak', tak), ('kardan', lambda v: kardan(v, False)), ('kardan_pilot', lambda v: kardan(v, True)),
          ('varil', varil), ('atli_taban', atli_taban), ('atli_ust', atli_ust), ('dolap_ayak', dolap_ayak),
          ('dolap_cember', dolap_cember), ('dolap_kabin', dolap_kabin), ('gise', gise)]
if ONLY:
    PARTS = [p for p in PARTS if p[0] in ONLY or any(p[0].startswith(o + '_') for o in ONLY)]
# Pişirmede birlikte duranlar (ortam gölgesi birbirine düşer): tente gövdenin üstünde, dönen üst kaidenin, çember ayağın üstünde
WITH = {'tente_0': ('tezgah_0', 0.0), 'tente_1': ('tezgah_1', 0.0), 'atli_ust': ('atli_taban', 0.42), 'dolap_cember': ('dolap_ayak', H_HUB)}
OCCL = {'tente_2': 'tezgah_0', 'tente_3': 'tezgah_1', 'tente_4': 'tezgah_0'}
# Uzak görünüşü olmayanlar (küçük: uzakta hiç çizilmez)
NO_LOD = {'bank', 'hediye_0', 'hediye_1', 'hediye_2', 'hediye_3', 'varil'}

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
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ctr = sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 1.5)
        for view, d in (('a', Vector((0.9, -1.3, 0.55))), ('b', Vector((-1.0, 0.9, 0.9)))):
            cam.location = ctr + d.normalized() * size * 1.25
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
WT = {NEEDLE: 0.55, SNOW: 0.75, CLOTH: 1.0, PAINT: 0.9, PWOOD: 1.0, WOOD: 1.0, GOLD: 0.7, ORN: 0.5, BULBC: 0.35, CANDY: 1.3,
      PAPER: 1.5, RIBBON: 0.8, KNIT: 1.0, LEATHER: 1.0, FIRE: 0.6, DARK: 0.4, METAL: 0.9, GLASSC: 0.6, SKIN: 0.8, VEG: 0.8}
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


# Halka biçimli adalar (atlıkarınca kaidesi ve külahı, dolabın jantları: düz halka tek adaya açılıyor) sekiz dilime bölünür:
# yerleştirici halkanın içini boş bırakıyordu (atlasın ~%20'si). Dolgusu UV kutusunun %35'inden az, kutusu 2 m'den büyük ada.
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


# ---------------------------------------------------------------- boya
Hh = np.zeros((TEX, TEX), np.float32)
glow = np.where(cover, GL, 0.0)
n1 = fbm(x * 2.3 + 3.1, y * 2.3, z * 2.3, 3)
n2 = fbm(x * 9 + 1.7, y * 9, z * 9, 3)
n3 = fbm(x * 31 + 0.3, y * 31, z * 31, 2)
P3 = np.stack([x, y, z], 0)
na = np.argmax(np.abs(np.stack([nx, ny, nz], 0)), 0)
SUN = np.array([0.42, 0.78, 0.46], np.float32)
SUN /= np.linalg.norm(SUN)
dsun = nx * SUN[0] + ny * SUN[1] + nz * SUN[2]

# Tahta: damar ekseni (aux.x 0/1/2 = x/y/z) boyunca uzun gürültü, aux.y aralıklı derz, tahta başına ton
woody = cover & np.isin(cls, (WOOD, PWOOD))
ga = np.clip(np.rint(AX[..., 0]), 0, 2).astype(np.int64)
wd = AX[..., 1]
c3 = np.clip(3 - na - ga, 0, 2)
okc = woody & (na != ga)
pa = np.take_along_axis(P3, ga[None], 0)[0]
pc = np.take_along_axis(P3, c3[None], 0)[0]
pcs = np.where(okc, pc, 0.0)
fr_ = np.where(wd > 0.01, (pcs / np.maximum(wd, 0.01)) % 1.0, 0.5)
seam = okc & (wd > 0.01) & (np.minimum(fr_, 1 - fr_) * np.maximum(wd, 0.01) < 0.0065)
pidx = np.where(wd > 0.01, np.floor(pcs / np.maximum(wd, 0.01)), 0.0)
ptone = 0.9 + 0.2 * hash3(pidx.astype(np.int64) + 7, ga, c3)
grain = fbm(pa * 0.9 + pidx * 3.7, pcs * 24 + 1.3, (x + z) * 0.2, 3)
m = woody & (cls == WOOD)
tint(m, (0.78 + 0.34 * grain) * ptone)
m = woody & (cls == PWOOD)
tint(m, (0.93 + 0.1 * grain) * (0.96 + 0.08 * (ptone - 0.9) / 0.2))
tint(seam, 0.55)
Hh = np.where(seam, Hh - 0.0035, Hh)
Hh = np.where(woody, Hh + 0.0008 * grain, Hh)
# Boya: ton oynaması, kenarda aşınma (astar), dipte kir
m = cover & np.isin(cls, (PAINT, PWOOD))
tint(m, 0.95 + 0.1 * n1)
wear = m & (edge * sm(0.5, 0.78, n2) > 0.35)
setc(wear, lin_hex(0xCDBFA4), 0.3)
dirty = cover & np.isin(cls, (PAINT, PWOOD, WOOD, METAL)) & (y < 0.4)
setc(dirty, lin_hex(0x4A4034), 0.22 * np.clip(1 - y / 0.4, 0, 1) * (0.5 + n2))
# Kumaş: dokuma ve yumuşak kırışık
m = cover & (cls == CLOTH)
tint(m, 0.93 + 0.08 * n3 + 0.04 * n1)
Hh = np.where(m, Hh + 0.003 * n1 + 0.0008 * n3, Hh)
# Kar: beyaz, oyuklarda mavimsi, ışıltılı tane, tümsekli
SNW = lin_hex(0xF4F7FA)
m = cover & (cls == SNOW)
C = np.where(m[..., None], SNW * (0.95 + 0.05 * n3)[..., None], C)
setc(m & (AOS < 0.9), lin_hex(0xC4D2E0), 0.55 * (1 - AOS))
setc(m & (n3 > 0.8), np.array([1.0, 1.0, 1.0], np.float32), 0.6)
Hh = np.where(m, Hh + 0.006 * n2 + 0.002 * n3, Hh)
# İğne yaprak: dalcık deseni (sırttan dışa açılan çizgiler), uçta taze sürgün, üstte kar (sırtta çok, kenarda az; açıkta)
m = cover & (cls == NEEDLE)
tt, ss, LL = AX[..., 0], AX[..., 1] * 2 - 1, AX[..., 2]
twig = 0.5 + 0.5 * np.sin(2 * np.pi * (tt * LL / 0.13 + np.abs(ss) * 1.7))
fuzz = fbm(x * 21, y * 21, z * 21, 2)
tint(m, np.where(LL > 0.01, 0.7 + 0.42 * twig * (0.55 + 0.45 * fuzz), 0.8 + 0.3 * fuzz))
setc(m & (LL > 0.01), lin_hex(0x5E9A52), 0.3 * sm(0.8, 1.0, tt))
Hh = np.where(m, Hh + 0.004 * twig * (LL > 0.01) + 0.002 * fuzz, Hh)
snow_n = m & (ny > 0.15) & (LL > 0.01)
amt = sm(0.15, 0.6, ny) * sm(0.35, 0.75, SKY) * sm(0.37, 0.49, 0.55 * n1 + 0.45 * n2 + 0.25 * (1 - np.abs(ss)) - 0.1 * tt)
C = np.where(snow_n[..., None], mix(C, SNW * (0.94 + 0.06 * n3)[..., None], np.clip(amt * 1.15, 0, 1)), C)
Hh = np.where(snow_n, Hh + 0.004 * amt * n2, Hh)
# Altın ve pirinç: yukarıdan ve güneşten parlak, alttan koyu (yansımanın yerine), fırçalanmış
m = cover & (cls == GOLD)
env = 0.5 + 0.42 * sm(-0.4, 0.9, ny)
spec = np.clip(dsun, 0, 1) ** 18
C = np.where(m[..., None], C * (env * (0.92 + 0.12 * n3))[..., None] + (spec * 0.55)[..., None], C)
# Cam süs topları: güçlü parlama noktası, kenarda koyulaşma
m = cover & (cls == ORN)
env = 0.45 + 0.5 * sm(-0.5, 0.9, ny)
spec = np.clip(dsun, 0, 1) ** 30
C = np.where(m[..., None], C * env[..., None] + (spec * 0.85)[..., None], C)
# Şeker çubuğu: sarmal kırmızı şerit, ince ikinci şerit, cilalı parıltı
m = cover & (cls == CANDY)
arcl, th, pitch = AX[..., 0], AX[..., 1], np.maximum(AX[..., 2], 0.05)
ph = (arcl / pitch + th) % 1.0
redm = m & (ph < 0.34)
pin = m & (ph > 0.52) & (ph < 0.58)
C = np.where(m[..., None], lin_hex(0xF4EFE6) * (0.95 + 0.05 * n3)[..., None], C)
setc(redm, lin_hex(0xC22A2A), 1.0)
setc(pin, lin_hex(0x2E7A44), 1.0)
C = np.where(m[..., None], C * (0.86 + 0.14 * sm(-0.2, 0.9, dsun))[..., None] + (np.clip(dsun, 0, 1) ** 24 * 0.35)[..., None], C)
# Hediye kâğıdı: aux.x desen (1 altın benek, 2 beyaz çapraz çizgi, 3 beyaz yıldız benek, 4 kareli)
m = cover & (cls == PAPER)
pid = np.rint(AX[..., 0]).astype(np.int32)
u_ = np.where(na == 0, z, x)
w_ = np.where(na == 1, z, y)
du_, dw_ = (u_ * 9) % 1 - 0.5, (w_ * 9) % 1 - 0.5
dots = (du_ ** 2 + dw_ ** 2) < 0.045
setc(m & (pid == 1) & dots, lin_hex(0xE8C050), 1.0)
setc(m & (pid == 2) & (((u_ + w_) * 7) % 1 < 0.28), lin_hex(0xF2EEE6), 1.0)
cross = ((np.abs(du_) < 0.06) & (np.abs(dw_) < 0.22)) | ((np.abs(dw_) < 0.06) & (np.abs(du_) < 0.22))
setc(m & (pid == 3) & cross, lin_hex(0xF2F2F4), 1.0)
setc(m & (pid == 4) & ((np.floor(u_ * 6) + np.floor(w_ * 6)) % 2 < 1), lin_hex(0xB02024), 0.35)
tint(m, 0.96 + 0.06 * n3)
# Kurdele: saten parıltısı
m = cover & (cls == RIBBON)
tint(m, 0.82 + 0.3 * sm(0.1, 0.95, dsun) + 0.05 * n3)
# Örgü: ilmek sıraları
m = cover & (cls == KNIT)
tint(m, 0.86 + 0.1 * (0.5 + 0.5 * np.sin(2 * np.pi * (y / 0.035 + 0.3 * np.sin(x * 60 + z * 60)))) + 0.06 * n3)
Hh = np.where(m, Hh + 0.0015 * np.sin(2 * np.pi * y / 0.035), Hh)
# Deri: koyu, kıvrımlı, kenarı açık
m = cover & (cls == LEATHER)
tint(m, 0.8 + 0.25 * n2 + 0.2 * edge)
Hh = np.where(m, Hh + 0.002 * n2, Hh)
# Metal: varilde pas ve is, dipte delikler (gece kor); öbür metal çelik
m = cover & (cls == METAL)
brl = m & (AX[..., 0] > 0.5)
setc(brl, lin_hex(0x7A3E1E), 0.5 * sm(0.4, 0.75, n1))
setc(brl & (y > 0.6), lin_hex(0x1A1614), 0.7 * sm(0.6, 0.95, y) * (0.6 + 0.4 * n2))
ang = np.arctan2(x, z)
seg = (ang / (2 * np.pi) * 10) % 1.0
hole = brl & (np.abs(seg - 0.5) < 0.09) & (np.abs(y - 0.17) < 0.055) & (np.hypot(x, z) > 0.4)
setc(hole, lin_hex(0xFF8A30), 1.0)
glow = np.where(hole, 1.0, glow)
tint(m & ~brl, 0.88 + 0.18 * n2)
# Alev: dipte beyazımsı sarı, uca doğru turuncu ve kırmızı
m = cover & (cls == FIRE)
fy = np.clip((y - 0.85) / 0.95, 0, 1)
fcol = mix(mix(np.broadcast_to(lin_hex(0xFFF2C0), C.shape), np.broadcast_to(lin_hex(0xFF9A2A), C.shape), sm(0.0, 0.45, fy)), np.broadcast_to(lin_hex(0xD8401A), C.shape), sm(0.45, 1.0, fy))
C = np.where(m[..., None] & (y[..., None] > 0.85), fcol, C)
# Havuç: halka çizgileri
m = cover & (cls == VEG)
tint(m, 0.88 + 0.12 * np.sin(z * 120) ** 2)
tint(cover & np.isin(cls, (DARK, SKIN)), 0.92 + 0.12 * n3)
# Kar örtüsü: açıktaki üst yüzlerde (tahta, boya, kumaş, hediye, metal); tentede arka yarı kalın, öne doğru düzensiz
snowy = cover & np.isin(cls, (PAINT, PWOOD, WOOD, CLOTH, PAPER, METAL)) & (ny > 0.3)
awn = AX[..., 0] > 0.99
# Gürültü eşiği dar: geniş geçişte kar boyayla yarı yarıya karışıp pembe ve gri lekeler yapıyordu (atlıkarınca külahı)
amt = sm(0.35, 0.8, ny) * sm(0.55, 0.85, SKY) * sm(0.46, 0.54, 0.7 * n1 + 0.3 * n2 + 0.08)
amt = np.where(awn & (cls == CLOTH), sm(0.35, 0.8, ny) * sm(0.0, 0.18, 0.62 + 0.45 * (n1 - 0.5) - (AX[..., 0] - 1.0)), amt)
amt = np.where(brl, 0.0, amt)
C = np.where(snowy[..., None], mix(C, SNW * (0.95 + 0.05 * n3)[..., None], np.clip(amt, 0, 1)), C)
Hh = np.where(snowy, Hh + 0.004 * amt * n2, Hh)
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
im_alb = save('panayir_albedo.png', np.clip(srgb, 0, 1), srgb=True)
NO = NB.copy()
NO[..., 1] *= -1
save('panayir_normal.png', NO * 0.5 + 0.5)
im_nrm_b = save('panayir_normal_blender.png', NB * 0.5 + 0.5)
aov = np.where(cover, 0.35 + 0.65 * AO * (0.8 + 0.2 * AOS), 1.0)
aov = np.where(cover & (glow > 0.5), np.maximum(aov, 0.85), aov)
im_ao = save('panayir_aos.png', np.stack([aov, aov, np.clip(glow, 0, 1)], -1))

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
glb = os.path.join(OUT, 'panayir.glb')
bpy.ops.export_scene.gltf(
    filepath=glb, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_materials='NONE',
    export_texcoords=True, export_normals=True, export_vertex_color='NONE',
    export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12,
)
log('GLB', glb, os.path.getsize(glb))
with open(os.path.join(OUT, 'panayir.json'), 'w', encoding='utf-8') as fh:
    json.dump(extras, fh, separators=(',', ':'))
log('JSON', len(extras.get('agac_isik', [])), 'ampul')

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
    log('ONIZLEME')
log('BITTI')
