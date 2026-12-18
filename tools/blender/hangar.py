# Yılbaşı hangarı (2026-12-18): günlük mağazada görünüm alınınca açılan sahne (src/render/reveal.ts). Gece, geniş, süslü bir hangar;
# ışıklar arkadan öne sıra sıra açılır. Geometri burada kurulur, her lamba sırasının ışığı ayrı pişer: oyun sıraları toplayarak yakar.
#
#   blender --background --factory-startup --python hangar.py -- <çıktı klasörü> bak [--px 1280] [--ornek 96] [--isik 111111111] [--cekim "ad:göz:hedef;…"]
#   blender --background --factory-startup --python hangar.py -- <çıktı klasörü> pisir [--boy 2048] [--ornek 512]
#   blender --background --factory-startup --python hangar.py -- <çıktı klasörü> paket        (sonra node hangar_doku.mjs <çıktı klasörü>)
#
# Eksenler (Blender): +X sağ, +Y hangarın arkası, +Z yukarı. glTF'te (x, z, −y): oyunda kamera +z'de, arkaya (−z) bakar.
# Işık kanalları (9): arkadan öne altı lamba sırası, ay ışığı, süs ışıkları, küçük ortam ışıkları (ofis, masa lambası).
import bpy, bmesh, json, math, os, random, sys
from mathutils import Euler, Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(argv[0])
MODE = argv[1] if len(argv) > 1 else 'bak'


def opt(k, d):
    return type(d)(argv[argv.index(k) + 1]) if k in argv else d


os.makedirs(OUT, exist_ok=True)
TAU = math.tau
DEG = math.radians
rnd = random.Random(27)

# ------------------------------------------------------------------ ölçüler
W = 28.0                      # yarı en
Y0, Y1 = -36.0, 40.0          # ön ve arka
EAVE, RISE = 7.4, 8.4         # saçak, kemer
RR = (W * W + RISE * RISE) / (2 * RISE)
ZC = EAVE + RISE - RR
ROWS = [34.0, 23.0, 12.0, 1.0, -10.0, -21.0]
LAMP_X = [-18.0, -6.0, 6.0, 18.0]
BAY = 5.5


def arch(x, off=0.0):
    return ZC + math.sqrt(max(0.0, (RR - off) ** 2 - x * x))


# ------------------------------------------------------------------ renkler (oyunun pastel tonları)
def hx(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


STEEL, STEEL_D, STEEL_L = hx('#5d776c'), hx('#33443d'), hx('#8aa398')
SHEET, SHEET_D = hx('#a3ada5'), hx('#7d8881')
PLINTH = hx('#8d8a82')
DOOR, DOOR_D, DOOR_L = hx('#4a7462'), hx('#2f4d41'), hx('#78a08d')
ROOF = hx('#7d8a88')
CREAM, YEL, BLK = hx('#efe5cf'), hx('#d6a23c'), hx('#24292a')
RED, RED_D, GOLD, GREEN, PINE, PINE_D, PINE_L = hx('#b8483d'), hx('#8c2c2a'), hx('#dba746'), hx('#4f9d78'), hx('#356b4c'), hx('#1d3f2e'), hx('#6aa37c')
WOOD, WOOD_D, WOOD_L = hx('#b48d5c'), hx('#7d5c3a'), hx('#d0ad7c')
WHITE, GREY, GREY_D, IRON = hx('#eceff0'), hx('#8b9292'), hx('#4d5455'), hx('#3a4042')
BLUE, BLUE_D, ORANGE, RUBBER = hx('#5b87a8'), hx('#34566f'), hx('#d97b3e'), hx('#26292a')
BRASS, COPPER, STEELP = hx('#c9a35a'), hx('#b87345'), hx('#b9c2c3')
PAPERS = [hx(c) for c in ('#b8483d', '#4f9d78', '#efe5cf', '#dba746', '#5b87a8', '#8c2c2a', '#356b4c', '#d98a86', '#9bc4ad', '#c9d7df')]


# Renklerin dördüncü bileşeni parlaklıktır (0 mat, 1 ayna gibi): oyunda lamba yansıması buna göre düşer.
def G(c, g):
    return (c[0], c[1], c[2], g)


def mix(a, b, t):
    n = min(len(a), len(b))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(n))


def mul(a, k):
    return tuple(min(1.0, x * k) for x in a[:3]) + tuple(a[3:])


def jit(c, k=0.10):
    return mul(c, 1 + rnd.uniform(-k, k))


# ------------------------------------------------------------------ geometri toplayıcı
class Buck:
    """Köşe renkli parça sepeti. tag: ışık haritasındaki sıklık (1 duvar, daha büyüğü daha keskin)."""

    def __init__(s, name):
        s.name = name
        s.v, s.f, s.c, s.d, s.s = [], [], [], [], []


BUCKS = {}
CUR = None
STACK = [Matrix()]
DENS = 1.0
SOFT = False      # yaprak ve iğne: yüzler arası kenar yumuşak (köşe ortak, dosya küçük)


def buck(name):
    global CUR
    CUR = BUCKS.setdefault(name, Buck(name))
    return CUR


class at:
    def __init__(s, x=0, y=0, z=0, rz=0, sc=1.0, rx=0, ry=0):
        s.m = Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Scale(sc, 4)

    def __enter__(s):
        STACK.append(STACK[-1] @ s.m)

    def __exit__(s, *a):
        STACK.pop()


class dens:
    def __init__(s, d): s.d = d

    def __enter__(s):
        global DENS
        s.o = DENS
        DENS = s.d

    def __exit__(s, *a):
        global DENS
        DENS = s.o


class soft:
    def __enter__(s):
        global SOFT
        s.o = SOFT
        SOFT = True

    def __exit__(s, *a):
        global SOFT
        SOFT = s.o


class into:
    """Geçici olarak başka sepete yaz."""

    def __init__(s, name): s.n = name

    def __enter__(s):
        global CUR
        s.o = CUR
        buck(s.n)

    def __exit__(s, *a):
        global CUR
        CUR = s.o


def add(vs, fs, col):
    """col: tek renk, yüz başına liste ya da köşe başına sözlük {köşe: renk}."""
    b, M = CUR, STACK[-1]
    o = len(b.v)
    b.v.extend([(M @ Vector(p)).to_tuple() for p in vs])
    flip = M.determinant() < 0
    for k, f in enumerate(fs):
        ff = tuple(i + o for i in (reversed(f) if flip else f))
        b.f.append(ff)
        if isinstance(col, dict): b.c.append([col[i] for i in (reversed(f) if flip else f)])
        elif isinstance(col, list): b.c.append([col[k]] * len(f))
        else: b.c.append([col] * len(f))
        b.d.append(DENS)
        b.s.append(SOFT)


def box(sx, sy, sz, col, x=0, y=0, z=0, rz=0, rx=0, ry=0, skip=''):
    """z: alt yüz. skip: atlanacak yüzler (b alt, t üst, n +y, s −y, e +x, w −x)."""
    hx_, hy, = sx / 2, sy / 2
    v = [(-hx_, -hy, 0), (hx_, -hy, 0), (hx_, hy, 0), (-hx_, hy, 0), (-hx_, -hy, sz), (hx_, -hy, sz), (hx_, hy, sz), (-hx_, hy, sz)]
    F = {'b': (0, 3, 2, 1), 't': (4, 5, 6, 7), 's': (0, 1, 5, 4), 'e': (1, 2, 6, 5), 'n': (2, 3, 7, 6), 'w': (3, 0, 4, 7)}
    with at(x, y, z, rz, rx=rx, ry=ry):
        add(v, [F[k] for k in F if k not in skip], col)


def beam(a, b, w, h, col, up=(0, 0, 1), caps=False):
    """İki nokta arasında dikdörtgen kesitli çubuk."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector(up)
    s = d.cross(u)
    if s.length < 1e-4: s = d.cross(Vector((0, 1, 0)))
    s.normalize()
    t = s.cross(d).normalized()
    v = []
    for p in (a, b):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v.append(p + s * (i * w / 2) + t * (j * h / 2))
    fs = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if caps: fs += [(3, 2, 1, 0), (4, 5, 6, 7)]
    add([p.to_tuple() for p in v], fs, col)


def lathe(prof, n, col, x=0, y=0, z=0, a0=0.0, rx=0, ry=0, rz=0):
    """prof: [(r, z)]; col: tek renk ya da parça başına liste. Yarıçapı 0 olan uç tek noktaya kapanır."""
    vs, fs, cs = [], [], []
    ring = []
    for r, h in prof:
        if r < 1e-5:
            ring.append([len(vs)])
            vs.append((0, 0, h))
        else:
            ring.append(list(range(len(vs), len(vs) + n)))
            vs.extend([(r * math.cos(a0 + TAU * k / n), r * math.sin(a0 + TAU * k / n), h) for k in range(n)])
    for i in range(len(prof) - 1):
        A, B = ring[i], ring[i + 1]
        c = col[i] if isinstance(col, list) else col
        for k in range(n):
            q = (k + 1) % n
            if len(A) == 1 and len(B) == 1: continue
            if len(A) == 1: fs.append((A[0], B[q], B[k]))
            elif len(B) == 1: fs.append((A[k], A[q], B[0]))
            else: fs.append((A[k], A[q], B[q], B[k]))
            cs.append(c)
    with at(x, y, z, rz, rx=rx, ry=ry): add(vs, fs, cs)


def cyl(r, h, col, x=0, y=0, z=0, n=12, r2=None, caps=True, rx=0, ry=0, rz=0):
    r2 = r if r2 is None else r2
    p = [(r, 0), (r2, h)]
    if caps: p = [(0, 0)] + p + [(0, h)]
    lathe(p, n, col, x, y, z, rx=rx, ry=ry, rz=rz)


def ball(r, col, x=0, y=0, z=0, n=10, m=6, sz=1.0):
    lathe([(r * math.sin(math.pi * k / m), -r * sz * math.cos(math.pi * k / m)) for k in range(m + 1)], n, col, x, y, z)


def tube(pts, r, col, n=5, closed=False):
    pts = [Vector(p) for p in pts]
    N = len(pts)
    vs, fs = [], []
    prev = None
    for i, p in enumerate(pts):
        d = (pts[(i + 1) % N] - pts[i - 1]) if closed else (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)])
        d.normalize()
        if prev is None:
            s = d.cross(Vector((0, 0, 1)))
            if s.length < 1e-3: s = d.cross(Vector((0, 1, 0)))
        else: s = prev - d * prev.dot(d)
        s.normalize()
        prev = s
        t = d.cross(s)
        rr = r[i] if isinstance(r, list) else r
        vs.extend([(p + s * (math.cos(TAU * k / n) * rr) + t * (math.sin(TAU * k / n) * rr)).to_tuple() for k in range(n)])
    for i in range(N if closed else N - 1):
        j = (i + 1) % N
        for k in range(n):
            q = (k + 1) % n
            fs.append((i * n + k, i * n + q, j * n + q, j * n + k))
    add(vs, fs, col)


def slab(poly, t, col, side=None):
    """XY düzleminde dış hat, z'de t kalınlık (saat yönünün tersi)."""
    n = len(poly)
    v = [(x, y, 0) for x, y in poly] + [(x, y, t) for x, y in poly]
    f = [tuple(range(n, 2 * n)), tuple(reversed(range(n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    add(v, f, [col, col] + [side or col] * n)


def swag(a, b, sag, n):
    a, b = Vector(a), Vector(b)
    return [(a.lerp(b, k / n) - Vector((0, 0, sag * 4 * (k / n) * (1 - k / n)))) for k in range(n + 1)]


def yazi(s, boy, col, x=0, y=0, z=0, rz=0):
    """Duvar yazısı (Blender'ın kendi yazı tipi), −y'ye bakar; x ortası."""
    cu = bpy.data.curves.new('yazi', 'FONT')
    cu.body, cu.size, cu.align_x, cu.extrude, cu.resolution_u = s, boy, 'CENTER', 0.012, 3
    ob = bpy.data.objects.new('yazi', cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.to_mesh()
    with at(x, y, z, rz, rx=DEG(90)): add([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], col)
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)


# Ampuller: oyunda LampSet (parıltı). [x, y, z, renk, küme]
BULBS = []
DECO = []      # süs ışığı kaynakları (pişirme): (yer, güç, renk)
PRAC = []      # küçük ortam ışıkları: (yer, güç, yarıçap)
KUME = -1
WARM, LRED, LGRN, LBLU, LGLD, LWHT = 0xffc069, 0xff4a38, 0x59f08a, 0x6aa2ff, 0xffa63a, 0xfff0d2
MULTI = [WARM, LRED, LGLD, LGRN, LBLU]


def bulb(p, col=WARM, r=0.045):
    q = STACK[-1] @ Vector(p)
    BULBS.append([round(q.x, 3), round(q.y, 3), round(q.z, 3), col, KUME, r])


def glow(p, w=14.0):
    q = STACK[-1] @ Vector(p)
    DECO.append((tuple(q), w))


# ------------------------------------------------------------------ kabuk
def corr(p0, p1, z0, z1, col, pitch=0.46, amp=0.045, nrm=(1, 0, 0), top=None):
    """Oluklu sac: p0 → p1 boyunca (XY), nrm yönünde dalgalı. top(x, y): üst kenar yüksekliği (kemer)."""
    a, b, nv = Vector(p0), Vector(p1), Vector(nrm)
    L = (b - a).length
    k = max(1, round(L / pitch))
    vs, fs, cs = [], [], []
    prof = [(0.0, 0), (0.30, 0), (0.45, 1), (0.85, 1)]
    cols = []
    for i in range(k):
        for u, h in prof: cols.append(((i + u) / k, h))
    cols.append((1.0, 0))
    for u, h in cols:
        p = a.lerp(b, u) + nv * (h * amp)
        vs.append((p.x, p.y, z0))
        vs.append((p.x, p.y, top(p.x, p.y) if top else z1))
    tone = {}
    for i in range(len(cols) - 1):
        fs.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
        s = int(cols[i][0] * L / 2.6)
        tone.setdefault(s, 1 + rnd.uniform(-0.06, 0.06))
        cs.append(mul(col, tone[s]))
    # yüz yönü nrm tarafına baksın
    A, B, C = Vector(vs[0]), Vector(vs[2]), Vector(vs[1])
    if (B - A).cross(C - A).dot(nv) < 0: fs = [tuple(reversed(f)) for f in fs]
    add(vs, fs, cs)


def column(x, y, h, col=STEEL):
    s = 1 if x < 0 else -1
    box(0.05, 0.34, h, col, x, y, 0, skip='b')
    box(0.05, 0.34, h, col, x + s * 0.34, y, 0, skip='b')
    box(0.34, 0.05, h, mul(col, 0.82), x + s * 0.17, y, 0, skip='b')
    box(0.62, 0.62, 0.06, STEEL_D, x + s * 0.17, y, 0, skip='b')


def window(p0, p1, z0, z1, nx, nz, nrm, pane='gece'):
    """Demir doğramalı pencere; camı ayrı sepette (gece göğü)."""
    a, b, nv = Vector(p0), Vector(p1), Vector(nrm)
    L = (b - a).length
    d = (b - a).normalized()
    u = (lambda t, z, o=0.0: tuple(a + d * t + nv * o + Vector((0, 0, z))))
    if pane == 'ofis': cam_ici(u(0, 0, -0.02), u(L, 0, -0.02), z0, z1, nrm, hash((round(a.x * 10), round(a.y * 10), round(z0 * 10))))
    else:
        with into(pane):
            q = [u(0, z0, -0.02), u(L, z0, -0.02), u(L, z1, -0.02), u(0, z1, -0.02)]
            f = (0, 1, 2, 3) if (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0])).dot(nv) > 0 else (3, 2, 1, 0)
            add(q, [f], WHITE)
    for i in range(nx + 1):
        w = 0.10 if i in (0, nx) else 0.045
        beam(u(L * i / nx, z0, 0.03), u(L * i / nx, z1, 0.03), w, 0.07, STEEL_D, nrm)
    for j in range(nz + 1):
        w = 0.10 if j in (0, nz) else 0.045
        beam(u(0, z0 + (z1 - z0) * j / nz, 0.03), u(L, z0 + (z1 - z0) * j / nz, 0.03), w, 0.07, STEEL_D, nrm)


def truss(y, deco=True):
    n = 22
    out, inn = [], []
    for k in range(n + 1):
        x = -W + 2 * W * k / n
        out.append(Vector((x, y, arch(x) - 0.12)))
        inn.append(Vector((x * 0.985, y, arch(x, 1.25 if 0 < k < n else 0.9) - 0.05)))
    for k in range(n):
        beam(out[k], out[k + 1], 0.20, 0.16, STEEL, (0, 1, 0))
        beam(inn[k], inn[k + 1], 0.20, 0.14, STEEL, (0, 1, 0))
        a, b = (out[k], inn[k + 1]) if k % 2 else (inn[k], out[k + 1])
        beam(a, b, 0.09, 0.09, STEEL_L, (0, 1, 0))
        if 0 < k: beam(inn[k], out[k], 0.07, 0.07, STEEL_L, (0, 1, 0))
    # saçak dirseği
    for s in (-1, 1):
        beam((s * (W - 0.3), y, EAVE - 2.0), (s * (W - 3.6), y, arch(W - 3.6, 1.25)), 0.16, 0.14, STEEL, (0, 1, 0))


def lamp(x, y, row):
    """Asma projektör: zeytin emaye çan, içi beyaz; diski kendi sırasının sepetinde."""
    zt = arch(x, 1.25)
    z = 10.2 if abs(x) < 10 else 9.5
    cyl(0.03, zt - z - 0.55, IRON, x, y, z + 0.55, 6, caps=False)
    lathe([(0.10, 0.62), (0.15, 0.60), (0.17, 0.36), (0.30, 0.28), (0.56, 0.02), (0.58, -0.02), (0.52, 0.0)][::-1], 16, DOOR_D, x, y, z)
    lathe([(0.17, 0.30), (0.52, 0.0)], 16, WHITE, x, y, z - 0.005)
    with into(f'lamba{row}'):
        lathe([(0.40, 0.05), (0.0, 0.05)][::-1], 16, WHITE, x, y, z)


def hazard(x0, x1, y, z0, z1, t, step=0.5):
    """Eğik ikaz şeritli bant (XZ düzleminde, −y'ye bakar)."""
    n = max(1, round((x1 - x0) / step))
    h = z1 - z0
    k = h * 0.9
    vs, fs, cs = [], [], []
    for i in range(-1, n + 1):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        p = [(a, z0), (b, z0), (b + k, z1), (a + k, z1)]
        q = [(min(x1, max(x0, px)), pz) for px, pz in p]
        if q[1][0] - q[0][0] < 1e-3 and q[2][0] - q[3][0] < 1e-3: continue
        o = len(vs)
        vs += [(px, y - t, pz) for px, pz in q]
        fs.append((o, o + 1, o + 2, o + 3))
        cs.append(YEL if i % 2 else BLK)
    add(vs, fs, cs)


def gable_top(k):
    x0, x1 = -15.2 + k * 3.8, -15.2 + (k + 1) * 3.8
    return min(13.4, min(arch(x0), arch(x1)) - 1.55)


def shell():
    buck('govde')
    cols = [Y1 - 0.4 - i * BAY for i in range(int((Y1 - Y0) / BAY) + 1)]
    with dens(1.0):
        for s in (-1, 1):
            x = s * W
            nv = (-s, 0, 0)
            box(0.30, Y1 - Y0, 1.05, PLINTH, x - s * 0.12, (Y0 + Y1) / 2, 0, skip='b')
            box(0.42, Y1 - Y0, 0.07, mul(PLINTH, 1.1), x - s * 0.14, (Y0 + Y1) / 2, 1.05, skip='b')
            corr((x, Y0, 0), (x, Y1, 0), 1.05, 4.2, SHEET, nrm=nv)
            corr((x, Y0, 0), (x, Y1, 0), 6.55, EAVE + 0.25, SHEET_D, nrm=nv)
            for z in (2.6, 4.2, 6.55): box(0.12, Y1 - Y0, 0.16, STEEL_D, x - s * 0.10, (Y0 + Y1) / 2, z - 0.08, skip='')
            for i, y in enumerate(cols):
                column(x - s * 0.02 if s > 0 else x + 0.02, y, EAVE)
                if y - BAY > Y0: window((x, y - 0.55, 0), (x, y - BAY + 0.55, 0), 4.35, 6.4, 6, 3, nv)
                box(0.10, 1.1, 2.4, SHEET_D, x - s * 0.02, y, 4.15, skip='')
        # arka duvar: yanlar ve alınlık
        yb = Y1
        for s in (-1, 1):
            corr((s * 18.6, yb, 0), (s * W, yb, 0), 1.05, 8.9, SHEET, nrm=(0, -1, 0), top=lambda x, y: min(8.9, arch(x) + 0.1))
            box(W - 18.6, 0.3, 1.05, PLINTH, s * (W + 18.6) / 2, yb - 0.12, 0, skip='b')
        ust = lambda x, y: max(8.9, arch(x) + 0.1)
        for s in (-1, 1): corr((s * 15.2, yb, 0), (s * W, yb, 0), 8.9, 0, SHEET_D, nrm=(0, -1, 0), top=ust)
        corr((-15.2, yb, 0), (15.2, yb, 0), 8.9, 9.8, SHEET_D, nrm=(0, -1, 0))
        for k in range(8):
            x0, x1 = -15.2 + k * 3.8, -15.2 + (k + 1) * 3.8
            corr((x0, yb, 0), (x1, yb, 0), gable_top(k) - 0.05, 0, SHEET_D, nrm=(0, -1, 0), top=ust)
    with dens(0.45):
        # çatı: iç yüz, uzunlamasına oluklar
        n = 40
        vs, fs, cs = [], [], []
        for k in range(n + 1):
            x = -W + 2 * W * k / n
            z = arch(x) + (0.07 if k % 2 else 0)
            vs += [(x, Y0, z), (x, Y1, z)]
        for k in range(n):
            fs.append((k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2))
            cs.append(jit(ROOF, 0.05))
        add(vs, fs, cs)
    with dens(0.7):
        for k in range(1, 14):
            x = -W + 2 * W * k / 14
            beam((x, Y0, arch(x) - 0.06), (x, Y1, arch(x) - 0.06), 0.12, 0.14, STEEL_D)
        for y in [Y1 - 0.4 - i * BAY for i in range(int((Y1 - Y0) / BAY) + 1)]: truss(y)
        # havalandırma kanalı (sağ üst)
        tube([(20.5, Y0 + 2, 9.0), (20.5, 30, 9.0), (20.5, 33, 8.2), (20.5, 34, 6.8)], 0.42, GREY, 10)
        for y in range(-28, 30, 6): lathe([(0.45, -0.05), (0.47, 0.0), (0.45, 0.05)], 10, GREY_D, 20.5, y, 9.0, rx=DEG(90))
    with dens(1.2):
        for i, y in enumerate(ROWS):
            for x in LAMP_X: lamp(x, y, i + 1)


def doors():
    """Arkadaki dev sürme kapı: altı kanat, iki ray."""
    buck('govde')
    with dens(1.3):
        box(38.2, 0.55, 0.5, STEEL, 0, Y1 - 0.45, 8.75)
        box(38.2, 0.12, 0.26, STEEL_D, 0, Y1 - 0.78, 8.82)
        for s in (-1, 1):
            box(0.55, 0.6, 8.8, STEEL, s * 18.9, Y1 - 0.4, 0, skip='b')
        # arkalık: kapı altından ve aralardan dışarının ışığı sızmasın
        box(2 * W, 0.10, 9.0, DOOR_D, 0, Y1 + 0.10, 0, skip='b')
        for k in range(6):
            cx = -15 + k * 6
            y = Y1 - (0.30 if k % 2 else 0.62)
            hw = 3.04
            corr((cx - hw, y, 0), (cx + hw, y, 0), 0.55, 8.7, DOOR if k % 2 else mul(DOOR, 1.08), 0.55, 0.06, (0, -1, 0))
            for x in (cx - hw + 0.1, cx + hw - 0.1): box(0.20, 0.16, 8.7, DOOR_D, x, y - 0.10, 0.05, skip='b')
            for z in (0.5, 3.6, 8.5): box(2 * hw, 0.15, 0.20, DOOR_D, cx, y - 0.10, z)
            hazard(cx - hw + 0.2, cx + hw - 0.2, y - 0.03, 0.08, 0.5, 0.06)
            beam((cx - hw + 0.2, y - 0.09, 0.75), (cx + hw - 0.2, y - 0.09, 3.6), 0.07, 0.13, DOOR_L, (0, 1, 0))
            box(2 * hw - 0.4, 0.03, 0.36, CREAM, cx, y - 0.075, 4.15)
            window((cx - hw + 0.7, y - 0.08, 0), (cx + hw - 0.7, y - 0.08, 0), 5.5, 6.9, 4, 2, (0, -1, 0))
            for x in (cx - 1.9, cx + 1.9): cyl(0.16, 0.12, IRON, x, y - 0.02, 0.10, 10, rx=DEG(90))
        # küçük kapı (sağ) ve ışıklı levhası
        box(1.15, 0.12, 2.2, RED, 23.4, Y1 - 0.20, 0.05)
        box(1.35, 0.10, 2.35, STEEL_D, 23.4, Y1 - 0.12, 0.0, skip='b')
        box(0.10, 0.10, 0.10, BRASS, 23.85, Y1 - 0.30, 1.05)
        box(1.2, 0.14, 0.42, DOOR_D, 23.4, Y1 - 0.26, 2.55)
        with into('ofis'): box(1.05, 0.02, 0.28, hx('#9bffc9'), 23.4, Y1 - 0.34, 2.62)
        PRAC.append(((23.4, Y1 - 0.9, 2.5), 60, 0.2))
    # alınlık penceresi (kemeri izler)
    with dens(1.0):
        for k in range(8):
            x0, x1 = -15.2 + k * 3.8, -15.2 + (k + 1) * 3.8
            window((x0 + 0.12, Y1 - 0.1, 0), (x1 - 0.12, Y1 - 0.1, 0), 9.75, gable_top(k), 4, 4, (0, -1, 0))


def oku(ad):
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), ad)
    exec(compile(open(yol, encoding='utf-8').read(), ad, 'exec'), globals())


if MODE == 'paket': oku('hangar_paket.py')
else:
    oku('hangar_esya.py')
    oku('hangar_pisir.py')
