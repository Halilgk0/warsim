# Hava üssü araçları (2026-12-18, erken erişim): yakıt tankeri, uçak çekicisi, ambulans, kamyon, kar küreme kamyonu ve akü
# arabası Blender'da kurulur, hepsi tek dokuda pişer (aynı malzeme, araç başına bir örneklenmiş ağ):
#   - boya (albedo): köşe rengi üstüne güneşte solma, yağmur izi, kenarda aşınmış boya (astar ve çelik), yarıkta kir, dipte toz
#     ve tekerlek çevresinde çamur; kapı ve kaput dikişleri, panjurlar, ızgara, lastik dişleri, jant somunları, kızılhaç, branda
#     kemerleri, plaka çerçevesi,
#   - normal: kenar yuvarlatma (Bevel düğümü) ve dokudaki kabartmalar (dikiş, panjur, diş, somun),
#   - ortam gölgesi (Cycles AO, yer düzlemiyle).
# Her aracın uzak görünüşü (-lod): küçük parçalar (det) silinir, düzlemsel ve çökertmeli seyreltme; aynı dokuyu kullanır.
#   blender --background --factory-startup --python tools/blender/arac.py -- <çıktı klasörü> [--onizleme] [--sekil] [--yalniz=a,b]
# --sekil: pişirmeden yalnız biçim önizlemesi (yüz renkleri). Çıktı: arac.glb (Draco; düğümler tanker, cekici, ambulans,
# kamyon, kureme, aku ve -lod kopyaları), arac_albedo.png (sRGB), arac_normal.png, arac_aos.png → dokular.mjs.
# Oyun ekseni (m): x yan (+x sol), y yukarı, z burun. Tekerlek altı y = 0. Blender (X, Y, Z) = (x, -z, y).
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(args[0])
PREVIEW = '--onizleme' in args
SHAPE = '--sekil' in args
ONLY = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--yalniz=')), None)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
TEX = 2048
T0 = time.time()


def log(*a):
    print(f'[{time.time() - T0:6.1f}]', *a, flush=True)


# Renkler (sRGB) ve malzeme sınıfları
OLIVE, OLIVE_D, BLACK, TYRE = 0x4F5638, 0x3E4430, 0x1B1C1D, 0x1D1E1F
STEEL, CHROME, GLASS, LAMP, RED_L, AMBER = 0x4A4D50, 0xA9ADB0, 0x2C3842, 0xE6DCB0, 0xB0342A, 0xE08A1C
WHITE, RED, WOOD, CANVAS, YELLOW, SAND, SEAT, DARKC = 0xECE8DC, 0xB02A24, 0x7A6248, 0x6E6A52, 0xD8A02A, 0x9C8A66, 0x3A2C22, 0x151514
PAINT, STL, RUB, WOD, CNV, GLS, BRT, LNS, SND, DRK = range(1, 11)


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


class Veh:
    """Bir aracın üçgen listesi (oyun ekseninde), yüz başına renk, sınıf, ayrıntı bayrağı ve teker merkezi; doku işaretleri."""

    def __init__(self, name):
        self.name = name
        self.V, self.F = [], []
        self.fcol, self.fcls, self.fdet, self.fwc = [], [], [], []
        self.dec = []
        self.axles = []

    def put(self, bm, col, cls=PAINT, det=False, wc=None):
        bm.verts.index_update()
        base = len(self.V)
        self.V.extend(tuple(v.co) for v in bm.verts)
        for f in bm.faces:
            self.F.append(tuple(base + v.index for v in f.verts))
            self.fcol.append(col)
            self.fcls.append(cls)
            self.fdet.append(det)
            self.fwc.append(wc)
        bm.free()


def bevel_bm(bm, off, seg=1, ang=30):
    if off <= 0:
        return
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=off, offset_type='OFFSET', segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)


def box(v, c, s, col, cls=PAINT, bev=0.0, seg=1, M=None, det=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    bevel_bm(bm, min(bev, min(s) * 0.45), seg)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    v.put(bm, col, cls, det)


def boxr(v, x0, x1, y0, y1, z0, z1, col, cls=PAINT, bev=0.0, seg=1, det=False):
    box(v, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), col, cls, bev, seg, None, det)


AXIS = {'z': ID, 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(-math.pi / 2, 4, 'X')}


def cyl(v, c, r, L, axis, col, cls=PAINT, n=12, r2=None, bev=0.0, M=None, det=False, wc=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=L)
    bevel_bm(bm, bev, 1, 40)
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID) @ AXIS[axis], verts=bm.verts)
    v.put(bm, col, cls, det, wc)


def lathe(v, c, axis, prof, col, cls=PAINT, n=16, M=None, det=False, wc=None, closed=False, facing=None):
    """Profil [(yarıçap, eksen boyunca)] eksen çevresinde döner; yarıçapı 0 olan uç kutup olur. closed: profil kapalı halka."""
    bm = bmesh.new()
    ax = Vector(axis).normalized()
    u = ax.orthogonal().normalized()
    w = ax.cross(u)
    rings = []
    for (r, t) in prof:
        if r < 1e-6:
            rings.append([bm.verts.new(ax * t)])
            continue
        rings.append([bm.verts.new(ax * t + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for k in range(n)])
    pairs = [(i, i + 1) for i in range(len(prof) - 1)] + ([(len(prof) - 1, 0)] if closed else [])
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
    if facing is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        fv = Vector(facing)
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(fv) < 0:
                f.normal_flip()
    bmesh.ops.transform(bm, matrix=Tr(*c) @ (M or ID), verts=bm.verts)
    v.put(bm, col, cls, det, wc)


def torus(v, c, axis, R, r, col, cls=PAINT, n=16, m=6, det=True, M=None):
    prof = [(R + r * math.cos(2 * math.pi * k / m), r * math.sin(2 * math.pi * k / m)) for k in range(m)]
    lathe(v, c, axis, prof, col, cls, n=n, closed=True, det=det, M=M)


def prism(v, poly, a0, a1, plane, col, cls=PAINT, bev=0.0, seg=1, ang=30, M=None, det=False):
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
    v.put(bm, col, cls, det)


def tube(v, pts, r, col, cls=STL, n=6, det=True):
    """Çokgen çizgi boyunca boru (korkuluk, merdiven, hortum, sap)."""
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
    for i, p in enumerate(P):
        t = tang[i]
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w)) for k in range(n)])
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            bm.faces.new((A[k], A[k2], B[k2], B[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    v.put(bm, col, cls, det)


def mirror_x(half):
    """Sağ yarı (alttan tepeye, son nokta x = 0) → kapalı simetrik çokgen."""
    return list(half) + [(-x, y) for (x, y) in reversed(half[:-1])]


def band(cl, th):
    """2B çizgiden th kalınlığında kapalı şerit."""
    up, dn = [], []
    for i in range(len(cl)):
        if i == 0:
            d = Vector(cl[1]) - Vector(cl[0])
        elif i == len(cl) - 1:
            d = Vector(cl[-1]) - Vector(cl[-2])
        else:
            d = Vector(cl[i + 1]) - Vector(cl[i - 1])
        d.normalize()
        nn = Vector((-d.y, d.x))
        up.append(tuple(Vector(cl[i]) + nn * th / 2))
        dn.append(tuple(Vector(cl[i]) - nn * th / 2))
    return up + dn[::-1]


def arc(zc, yc, r, a0, a1, n):
    return [(zc + r * math.cos(a0 + (a1 - a0) * i / n), yc + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# ---------------------------------------------------------------- ortak parçalar
def wheel(v, x, z, R, w, rim, dual=False, n=16):
    """Teker (ekseni x): lastik (ikiz tekerde arada oluk) ve dışa bakan jant çanağı. Diş ve somunlar dokuda (wc)."""
    out = 1 if x > 0 else -1
    wc = (x, R, z, R)
    hw = w / 2
    if R < 0.25:
        prof = [(R * 0.62, -hw), (R, -hw * 0.7), (R, hw * 0.7), (R * 0.62, hw)]
        n = 10
    elif dual:
        prof = [(R * 0.6, -hw * 0.96), (R * 0.9, -hw), (R, -hw * 0.8), (R, -0.03), (R * 0.95, 0.0), (R, 0.03), (R, hw * 0.8), (R * 0.9, hw),
                (R * 0.6, hw * 0.96)]
    else:
        prof = [(R * 0.6, -hw * 0.92), (R * 0.9, -hw), (R, -hw * 0.62), (R, hw * 0.62), (R * 0.9, hw), (R * 0.6, hw * 0.92)]
    lathe(v, (x, R, z), (1, 0, 0), prof, TYRE, RUB, n=n, closed=True, wc=wc)
    t0 = out * hw * 0.9
    rp = [(0, t0 + out * 0.045), (R * 0.17, t0 + out * 0.04), (R * 0.32, t0 - out * 0.008), (R * 0.63, t0 + out * 0.004)]
    lathe(v, (x, R, z), (1, 0, 0), rp, rim, PAINT, n=max(10, n - 4), wc=wc, facing=(out, 0, 0))


def chassis(v, z0, z1, y0=0.55, y1=0.76, xr=0.45):
    for s in (-1, 1):
        boxr(v, s * xr - 0.045, s * xr + 0.045, y0, y1, z0, z1, BLACK, STL)
    for zz in np.linspace(z0 + 0.15, z1 - 0.15, max(2, int((z1 - z0) / 1.4))):
        boxr(v, -xr, xr, y0 + 0.03, y1 - 0.05, zz - 0.04, zz + 0.04, BLACK, STL, det=True)


def fender(v, zc, yc, Rf, x0, x1, a_f, a_b, tail=None, th=0.036, col=OLIVE, n=10):
    cl = arc(zc, yc, Rf, a_f, a_b, n)
    if tail:
        cl.append(tail)
    prism(v, band(cl, th), x0, x1, 'zy', col, PAINT)


def lamp(v, x, y, z, col, r=0.115, lens=LAMP, post=None):
    """Far: kova, ön camı (+z) ve altında ayak."""
    lathe(v, (x, y, z), (0, 0, 1), [(0, -r * 0.85), (r * 0.8, -r * 0.6), (r, r * 0.1), (r, r * 0.4), (0, r * 0.4)], col, PAINT, n=10)
    cyl(v, (x, y, z + r * 0.42), r * 0.86, 0.012, 'z', lens, LNS, n=10)
    if post is not None:
        boxr(v, x - 0.02, x + 0.02, post, y - r * 0.7, z - 0.03, z + 0.01, col, PAINT)


def cab_front(v, zc0, zc1, zh1, zax, R, cw=0.98, roof=2.31, hw=0.47, htop=1.545, col=OLIVE, screen=(1.62, 2.14), rb=None):
    """Uzun kaputlu kabin (1940'lar askerî kamyon): kabin, kaput, ızgara, tampon, çamurluk, far, basamak, camlar, aynalar."""
    C = [(cw, 0.78), (cw, roof - 0.2), (cw - 0.03, roof - 0.1), (cw - 0.1, roof - 0.035), (cw - 0.24, roof - 0.006), (0, roof)]
    prism(v, mirror_x(C), zc0, zc1, 'xy', col, PAINT, bev=0.035, seg=2, ang=40)
    H = [(hw, 0.80), (hw, htop - 0.17), (hw - 0.03, htop - 0.085), (hw - 0.11, htop - 0.028), (hw - 0.25, htop - 0.005), (0, htop)]
    prism(v, mirror_x(H), zc1 - 0.02, zh1, 'xy', col, PAINT, bev=0.02, seg=2, ang=40)
    v.dec.append(('groove', 'top', (0.0, 0.0, zc1 + 0.02, zh1 - 0.03), htop - 0.02, 0.008, 0.003))
    for s in (-1, 1):
        v.dec.append(('louvre', 'side', (zc1 + 0.18, zc1 + 0.18 + min(0.75, (zh1 - zc1) * 0.6), 1.0, htop - 0.24), hw - 0.02, 7))
        v.dec.append(('groove', 'side', (zc1 + 0.05, zh1 - 0.05, 0.86, htop - 0.08), hw - 0.02, 0.008, 0.003))
    # Izgara: çerçeve, koyu arka, dikey çubuklar
    gw, gy0, gy1 = hw * 1.72, 0.74, htop - 0.1
    for s in (-1, 1):
        box(v, (s * (gw / 2 - 0.035), (gy0 + gy1) / 2, zh1 + 0.04), (0.07, gy1 - gy0, 0.1), col, PAINT)
    for yy in (gy0 + 0.035, gy1 - 0.035):
        box(v, (0, yy, zh1 + 0.04), (gw, 0.07, 0.1), col, PAINT)
    box(v, (0, (gy0 + gy1) / 2, zh1 + 0.01), (gw - 0.1, gy1 - gy0 - 0.1, 0.03), DARKC, DRK)
    for k in range(9):
        box(v, ((k - 4) * (gw - 0.16) / 8, (gy0 + gy1) / 2, zh1 + 0.06), (0.024, gy1 - gy0 - 0.12, 0.03), BLACK, STL, det=True)
    # Tampon, ayakları, çeki kancaları, plaka
    box(v, (0, 0.53, zh1 + 0.2), (2.04, 0.16, 0.12), BLACK, STL, bev=0.014)
    for s in (-1, 1):
        box(v, (s * 0.45, 0.6, zh1 + 0.08), (0.08, 0.1, 0.22), BLACK, STL, det=True)
        torus(v, (s * 0.66, 0.5, zh1 + 0.29), (1, 0, 0), 0.055, 0.016, BLACK, STL, n=8, m=4, det=True)
    box(v, (0.32, 0.53, zh1 + 0.268), (0.46, 0.12, 0.016), BLACK, STL, det=True)
    v.dec.append(('frame', 'front', (0.32 - 0.21, 0.32 + 0.21, 0.48, 0.58), zh1 + 0.27))
    # Çamurluklar (düz üstlü), basamaklar, farlar
    Rf = R + 0.12
    tail_z = zax - Rf * 0.93 - 0.06
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.5, s * 1.1))
        fender(v, zax, R, Rf, x0, x1, 0.2, 2.76, tail=(tail_z, 0.6))
        boxr(v, *sorted((s * (cw - 0.02), s * (cw + 0.15))), 0.565, 0.62, zc0 + 0.06, tail_z + 0.04, BLACK, STL, bev=0.008)
        lz = zax + 0.44
        ly = R + math.sqrt(max(0.0, Rf * Rf - 0.44 * 0.44)) + 0.17
        lamp(v, s * 0.76, ly, lz, col, post=ly - 0.17)
    # Ön dingil ve yaylar (tekerlerin arasında)
    box(v, (0, R - 0.02, zax), (1.5, 0.09, 0.09), BLACK, STL, det=True)
    for s in (-1, 1):
        box(v, (s * 0.45, R + 0.12, zax), (0.08, 0.06, 1.1), BLACK, STL, det=True)
    # Camlar: iki parçalı ön cam ve çerçeveleri, kapı camları, arka cam
    sy0, sy1 = screen
    pw = cw * 0.86
    for s in (-1, 1):
        cx = s * cw * 0.47
        box(v, (cx, (sy0 + sy1) / 2, zc1 + 0.006), (pw, sy1 - sy0, 0.02), GLASS, GLS)
        for (dx, dy, sx, sy) in ((0, sy1 + 0.018, pw + 0.07, 0.036), (0, sy0 - 0.018, pw + 0.07, 0.036), (pw / 2 + 0.018, (sy0 + sy1) / 2, 0.036, sy1 - sy0),
                                 (-pw / 2 - 0.018, (sy0 + sy1) / 2, 0.036, sy1 - sy0)):
            box(v, (cx + dx, dy, zc1 + 0.014), (sx, sy, 0.03), col, PAINT, det=True)
        gz0, gz1 = zc0 + 0.52, zc1 - 0.12
        box(v, (s * (cw + 0.006), (sy0 + sy1 - 0.04) / 2, (gz0 + gz1) / 2), (0.02, sy1 - sy0 - 0.04, gz1 - gz0), GLASS, GLS)
        v.dec.append(('groove', 'side', (zc0 + 0.4, zc1 - 0.06, 0.84, roof - 0.12), cw - 0.05, 0.009, 0.004))
        box(v, (s * (cw + 0.02), 1.47, zc0 + 0.52), (0.03, 0.045, 0.17), CHROME, BRT, det=True)
        # Ayna: kol ve kutu
        tube(v, [(s * cw, 1.98, zc1 - 0.05), (s * (cw + 0.16), 2.04, zc1 + 0.05), (s * (cw + 0.2), 2.04, zc1 + 0.05)], 0.012, BLACK)
        box(v, (s * (cw + 0.21), 2.02, zc1 + 0.05), (0.04, 0.24, 0.17), BLACK, STL, det=True)
    box(v, (0, 1.92, zc0 - 0.006), (0.72, 0.28, 0.02), GLASS, GLS)
    # Basamaklı akü kutusu ve egzoz
    boxr(v, -0.95, -0.55, 0.32, 0.6, zc0 + 0.35, zc0 + 0.85, BLACK, STL, bev=0.01, det=True)
    tube(v, [(-0.3, 0.42, zh1 - 0.4), (-0.32, 0.38, zc0 + 0.2), (-0.32, 0.38, zc0 - 0.35)], 0.04, 0x2A2826, STL, n=8)


def rear_lights(v, z, y, x=0.9):
    for s in (-1, 1):
        box(v, (s * x, y, z - 0.03), (0.11, 0.09, 0.05), RED_L, LNS, det=True)
    box(v, (0, y - 0.06, z - 0.02), (0.46, 0.15, 0.016), BLACK, STL, det=True)
    v.dec.append(('frame', 'rear', (-0.21, 0.21, y - 0.125, y + 0.005), z - 0.01))


# ---------------------------------------------------------------- araçlar
def kamyon(v, load='canvas'):
    """Kamyon (Opel Blitz benzeri, 6 m): uzun kaput, ahşap kasa ve branda. load 'sand': kar küreme kamyonunun kum kasası."""
    R = 0.46
    zax, zr = 1.98, -1.45
    zc0, zc1, zh1 = 0.02, 1.42, 2.62
    chassis(v, -3.0, zh1 - 0.05)
    cab_front(v, zc0, zc1, zh1, zax, R)
    for s in (-1, 1):
        wheel(v, s * 0.84, zax, R, 0.25, OLIVE_D)
        wheel(v, s * 0.8, zr, R, 0.48, OLIVE_D, dual=True)
        # Arka çamurluklar (kasanın altında)
        boxr(v, *sorted((s * 0.52, s * 1.1)), 1.0, 1.035, zr - 0.62, zr + 0.62, BLACK, STL)
    v.axles = [zax, zr]
    box(v, (0, R - 0.02, zr), (1.4, 0.16, 0.18), BLACK, STL, det=True)
    if load == 'canvas':
        # Ahşap kasa: taban, yan kapaklar ve demir dikmeler, ön pano, arka kapak
        boxr(v, -1.12, 1.12, 1.06, 1.2, -3.0, -0.06, WOOD, WOD, bev=0.01)
        for s in (-1, 1):
            boxr(v, *sorted((s * 1.07, s * 1.12)), 1.2, 1.74, -3.0, -0.06, WOOD, WOD, bev=0.006)
            for zz in (-2.5, -1.55, -0.6):
                boxr(v, *sorted((s * 1.12, s * 1.15)), 1.08, 1.74, zz - 0.04, zz + 0.04, BLACK, STL, det=True)
        boxr(v, -1.12, 1.12, 1.2, 1.8, -0.1, -0.05, WOOD, WOD, bev=0.006)
        boxr(v, -1.07, 1.07, 1.2, 1.74, -3.0, -2.95, WOOD, WOD, bev=0.006)
        # Branda: kemerli kesit, arkada sarılmış kapak ve karanlık iç
        Cv = [(1.135, 1.5), (1.135, 2.5), (1.11, 2.63), (1.03, 2.74), (0.88, 2.83), (0.6, 2.89), (0, 2.915)]
        prism(v, mirror_x(Cv), -2.985, -0.04, 'xy', CANVAS, CNV, bev=0.03, seg=2, ang=40)
        v.dec.append(('hoops', -2.985, -0.04, 4, 1.5))
        box(v, (0, 2.06, -2.99), (1.96, 0.88, 0.012), DARKC, DRK)
        cyl(v, (0, 2.56, -3.0), 0.085, 2.0, 'x', CANVAS, CNV, n=10)
        for s in (-1, 1):
            tube(v, [(s * 0.7, 2.62, -3.0), (s * 0.7, 2.45, -3.04), (s * 0.72, 2.3, -3.02)], 0.012, 0x3A3328, CNV, n=5)
        rear_lights(v, -3.0, 0.95)
        boxr(v, -0.7, 0.7, 0.62, 0.72, -3.12, -2.98, BLACK, STL, det=True)
    else:
        # Kum kasası: çelik damper, tepeleme kum, arkada serpme diski
        boxr(v, -1.1, 1.1, 1.06, 1.16, -3.0, -0.06, OLIVE_D, PAINT, bev=0.01)
        for s in (-1, 1):
            boxr(v, *sorted((s * 1.04, s * 1.1)), 1.16, 1.78, -3.0, -0.06, OLIVE, PAINT, bev=0.012)
            for zz in (-2.4, -1.5, -0.6):
                boxr(v, *sorted((s * 1.1, s * 1.13)), 1.12, 1.78, zz - 0.035, zz + 0.035, OLIVE_D, PAINT, det=True)
        boxr(v, -1.1, 1.1, 1.16, 2.0, -0.12, -0.06, OLIVE, PAINT, bev=0.012)
        boxr(v, -1.04, 1.04, 1.16, 1.74, -3.0, -2.95, OLIVE, PAINT, bev=0.01)
        sand = [(1.04, 1.7), (1.04, 1.76), (0.85, 1.86), (0.55, 2.0), (0.25, 2.1), (0, 2.13)]
        prism(v, mirror_x(sand), -2.94, -0.14, 'xy', SAND, SND, bev=0.06, seg=2, ang=25)
        cyl(v, (0, 0.62, -3.22), 0.3, 0.03, 'y', OLIVE_D, PAINT, n=14, det=True)
        boxr(v, -0.25, 0.25, 0.7, 1.1, -3.2, -2.98, OLIVE_D, PAINT, bev=0.01, det=True)
        rear_lights(v, -3.0, 0.95)
        # Küreme bıçağı: içbükey levha (sağa 24° dönük), arkasında kaburgalar, itme kolları, zincir; tepe lambası
        blade = Veh('_')
        cl = [(0.55 - 0.6 * math.cos(t), 0.55 + 0.6 * math.sin(t)) for t in np.linspace(-0.96, 0.96, 10)]
        prism(blade, band(cl, 0.045), -1.85, 1.85, 'zy', YELLOW, PAINT, bev=0.01, ang=30)
        prism(blade, band([(0.25, 0.0), (0.19, 0.12)], 0.05), -1.86, 1.86, 'zy', STEEL, STL)
        rib = [(0.55 - 0.6 * math.cos(t) - 0.015, 0.55 + 0.6 * math.sin(t)) for t in np.linspace(0.82, -0.82, 6)] + [(-0.3, 0.22), (-0.3, 0.88)]
        for xx in np.linspace(-1.5, 1.5, 5):
            prism(blade, rib, xx - 0.03, xx + 0.03, 'zy', YELLOW, PAINT, det=True)
        M = Tr(0, 0, zh1 + 0.95) @ Rot(-0.42)
        mv = [tuple(M @ Vector(p)) for p in blade.V]
        base = len(v.V)
        v.V.extend(mv)
        v.F.extend(tuple(base + k for k in f) for f in blade.F)
        v.fcol += blade.fcol
        v.fcls += blade.fcls
        v.fdet += blade.fdet
        v.fwc += blade.fwc
        v.dec.append(('snowblade', zh1 + 0.6))
        for s in (-1, 1):
            tube(v, [(s * 0.42, 0.55, zh1 + 0.05), (s * 0.5, 0.45, zh1 + 0.6 + s * 0.2)], 0.05, BLACK, STL, n=8, det=False)
        tube(v, [(0, 1.25, zh1 + 0.08), (0, 1.08, zh1 + 1.0)], 0.03, BLACK, STL, n=6)
        # Tepe lambası
        boxr(v, -0.12, 0.12, 2.31, 2.37, 0.55, 0.8, BLACK, STL)
        lathe(v, (0, 2.37, 0.675), (0, 1, 0), [(0, 0), (0.1, 0), (0.1, 0.03), (0.085, 0.16), (0.05, 0.2), (0, 0.21)], AMBER, LNS, n=12)


def tanker(v):
    """Yakıt tankeri (Bedford QL refueller benzeri, 7,6 m, üç dingil): oval kesitli kubbeli tank, kuşaklar, yürüme yolu ve
    korkuluk, iki dolum kapağı, kabin arkasında yedek teker ve bidonlar, arkada açık hortum bölmesi ve makaralar, merdiven."""
    R = 0.47
    zax, zr1, zr2 = 2.72, -1.3, -2.38
    zc0, zc1, zh1 = 0.78, 2.16, 3.38
    chassis(v, -3.95, zh1 - 0.05)
    cab_front(v, zc0, zc1, zh1, zax, R)
    for s in (-1, 1):
        wheel(v, s * 0.85, zax, R, 0.26, OLIVE_D)
        wheel(v, s * 0.81, zr1, R, 0.48, OLIVE_D, dual=True)
        wheel(v, s * 0.81, zr2, R, 0.48, OLIVE_D, dual=True)
        boxr(v, *sorted((s * 0.52, s * 1.1)), 1.0, 1.03, zr2 - 0.6, zr1 + 0.6, BLACK, STL)
        # Çamur perdesi
        boxr(v, *sorted((s * 0.6, s * 1.05)), 0.18, 0.75, zr2 - 0.66, zr2 - 0.63, 0x1A1A1A, RUB, det=True)
    v.axles = [zax, zr1, zr2]
    # Kabin arkası: yedek teker ve bidon rafı
    tz = 0.5
    lathe(v, (0.3, 1.55, tz), (0, 0, 1), [(0.28, -0.11), (0.39, -0.12), (0.46, -0.08), (0.47, 0.0), (0.46, 0.08), (0.39, 0.12), (0.28, 0.11)], TYRE, RUB, n=16, closed=True,
          wc=None)
    cyl(v, (0.3, 1.55, tz), 0.29, 0.16, 'z', OLIVE_D, PAINT, n=12)
    for i in range(3):
        boxr(v, -0.95 + i * 0.22, -0.77 + i * 0.22, 0.8, 1.27, 0.4, 0.72, 0x3A4030, PAINT, bev=0.015, det=True)
    # Tank
    L, d, tcz, ty = 3.0, 0.3, -1.42, 1.86
    prof = [(0, -L / 2 - d), (0.5, -L / 2 - d * 0.88), (0.8, -L / 2 - d * 0.58), (0.95, -L / 2 - d * 0.25), (1.0, -L / 2), (1.0, L / 2),
            (0.95, L / 2 + d * 0.25), (0.8, L / 2 + d * 0.58), (0.5, L / 2 + d * 0.88), (0, L / 2 + d)]
    lathe(v, (0, ty, tcz), (0, 0, 1), prof, OLIVE, PAINT, n=20, M=Sc(1.08, 0.83, 1.0))
    v.dec.append(('hoops2', tcz, L, ty))
    for f in (-0.42, 0.0, 0.42):
        boxr(v, -0.62, 0.62, 0.76, 1.12, tcz + f * L - 0.07, tcz + f * L + 0.07, BLACK, STL)
    top = ty + 0.83
    boxr(v, -0.31, 0.31, top - 0.01, top + 0.035, tcz - L / 2 - 0.05, tcz + L / 2 + 0.05, BLACK, STL)
    v.dec.append(('grate', (-0.3, 0.3, tcz - L / 2, tcz + L / 2), top + 0.02))
    for f in (-0.26, 0.24):
        lathe(v, (0, top + 0.035, tcz + f * L), (0, 1, 0), [(0, 0.16), (0.16, 0.15), (0.22, 0.1), (0.25, 0.04), (0.25, 0.0), (0, 0.0)], OLIVE_D, PAINT, n=16)
        box(v, (0.24, top + 0.08, tcz + f * L), (0.06, 0.06, 0.18), BLACK, STL, det=True)
        tube(v, [(-0.16, top + 0.12, tcz + f * L), (-0.16, top + 0.36, tcz + f * L)], 0.025, BLACK, n=6)
    for s in (-1, 1):
        for f in (-0.47, -0.16, 0.16, 0.47):
            tube(v, [(s * 0.33, top + 0.03, tcz + f * L), (s * 0.33, top + 0.48, tcz + f * L)], 0.016, BLACK, n=4)
        tube(v, [(s * 0.33, top + 0.48, tcz - 0.47 * L), (s * 0.33, top + 0.48, tcz + 0.47 * L)], 0.017, BLACK, n=4)
    # Yan dolaplar (tankın altında), yangın söndürücü
    for s in (-1, 1):
        boxr(v, *sorted((s * 0.56, s * 1.08)), 0.58, 1.0, -0.72, 0.2, OLIVE, PAINT, bev=0.014)
        box(v, (s * 1.09, 0.88, -0.26), (0.03, 0.04, 0.16), CHROME, BRT, det=True)
        v.dec.append(('groove', 'side', (-0.68, 0.16, 0.62, 0.96), 1.05, 0.009, 0.004))
    cyl(v, (0.92, 1.35, 0.68), 0.07, 0.5, 'y', RED, PAINT, n=10, det=True)
    # Arka hortum bölmesi: dolap, karanlık iç, iki makara ve sarılı hortum, sayaç; merdiven, lambalar
    boxr(v, -1.08, 1.08, 0.74, 2.0, -3.95, -3.18, OLIVE, PAINT, bev=0.035, seg=2)
    box(v, (0, 1.22, -3.957), (1.86, 0.76, 0.012), DARKC, DRK)
    for s in (-1, 1):
        for e in (-1, 1):
            cyl(v, (s * 0.45 + e * 0.27, 1.22, -3.8), 0.31, 0.04, 'x', 0x6E6E62, PAINT, n=14)
        cyl(v, (s * 0.45, 1.22, -3.8), 0.26, 0.5, 'x', 0x202020, STL, n=14)
        v.dec.append(('cable', (s * 0.45, 1.22, -3.8), 0.26))
        tube(v, [(s * 0.45, 0.98, -3.98), (s * 0.48, 0.82, -4.03), (s * 0.5, 0.72, -4.02)], 0.035, 0x202020, RUB, n=6)
    lathe(v, (0, 1.32, -3.97), (0, 0, 1), [(0, -0.02), (0.1, -0.02), (0.1, 0.02), (0, 0.02)], WHITE, PAINT, n=12, det=True)
    v.dec.append(('shutter', 'rear', (-0.95, 0.95, 1.66, 1.94), -3.9, 0.04))
    for lx in (0.8, 1.02):
        tube(v, [(lx, 0.68, -4.0), (lx, 2.1, -3.98), (lx * 0.6, top + 0.1, tcz - L / 2 - 0.25)], 0.02, BLACK, n=5)
    for i in range(1, 7):
        yy = 0.68 + i * 0.3
        if yy < 2.1:
            zz, k = -4.0 + (yy - 0.68) / (2.1 - 0.68) * 0.02, 1.0
        else:
            t = (yy - 2.1) / (top + 0.1 - 2.1)
            zz, k = -3.98 + t * (tcz - L / 2 - 0.25 + 3.98), 1 - 0.4 * t
        tube(v, [(0.8 * k, yy, zz), (1.02 * k, yy, zz)], 0.014, BLACK, n=4)
    boxr(v, -1.08, 1.08, 0.62, 0.7, -4.12, -3.9, BLACK, STL, bev=0.01)
    rear_lights(v, -3.96, 0.86)


def ambulans(v):
    """Ambulans (Austin K2 benzeri, 5,4 m): kabinin üstüne taşan kare kasa, kısa kaput; yanlarda, arkada ve tavanda kızılhaç."""
    R = 0.42
    zax, zr = 1.86, -1.55
    zb0, zc1, zh1 = -2.62, 1.88, 2.56
    chassis(v, zb0 + 0.05, zh1 - 0.05, y0=0.5, y1=0.7)
    for s in (-1, 1):
        wheel(v, s * 0.84, zax, R, 0.25, OLIVE_D)
        wheel(v, s * 0.86, zr, R, 0.28, OLIVE_D)
    v.axles = [zax, zr]
    # Kasa: tek parça, yuvarlak tavan kenarı; alt kısmı tekerin üstünde; kabin bölümünde alt dolgu
    cw, roof = 1.08, 2.92
    Bp = [(cw, 0.95), (cw, roof - 0.2), (cw - 0.03, roof - 0.1), (cw - 0.1, roof - 0.035), (cw - 0.25, roof - 0.006), (0, roof)]
    prism(v, mirror_x(Bp), zb0, zc1, 'xy', OLIVE, PAINT, bev=0.045, seg=2, ang=40)
    boxr(v, -cw, cw, 0.8, 0.97, 0.92, zc1 - 0.01, OLIVE, PAINT, bev=0.02)
    # Ön cam üstündeki çıkıntı (K2'nin "şapkası")
    prism(v, [(-cw, 2.36), (cw, 2.36), (cw, roof - 0.2), (cw - 0.1, roof - 0.035), (0, roof), (-cw + 0.1, roof - 0.035), (-cw, roof - 0.2)],
          zc1 - 0.1, zc1 + 0.2, 'xy', OLIVE, PAINT, bev=0.035, seg=2, ang=40)
    # Kaput, ızgara, tampon, çamurluklar, farlar (kabin ön yüzü kasanın ön yüzü)
    hw, htop = 0.45, 1.48
    H = [(hw, 0.78), (hw, htop - 0.16), (hw - 0.03, htop - 0.08), (hw - 0.1, htop - 0.026), (hw - 0.23, htop - 0.005), (0, htop)]
    prism(v, mirror_x(H), zc1 - 0.02, zh1, 'xy', OLIVE, PAINT, bev=0.02, seg=2, ang=40)
    v.dec.append(('groove', 'top', (0.0, 0.0, zc1 + 0.02, zh1 - 0.03), htop - 0.02, 0.008, 0.003))
    for s in (-1, 1):
        v.dec.append(('louvre', 'side', (zc1 + 0.12, zc1 + 0.52, 0.98, htop - 0.22), hw - 0.02, 6))
    gw, gy0, gy1 = hw * 1.72, 0.74, htop - 0.1
    for s in (-1, 1):
        box(v, (s * (gw / 2 - 0.035), (gy0 + gy1) / 2, zh1 + 0.04), (0.07, gy1 - gy0, 0.1), OLIVE, PAINT)
    for yy in (gy0 + 0.035, gy1 - 0.035):
        box(v, (0, yy, zh1 + 0.04), (gw, 0.07, 0.1), OLIVE, PAINT)
    box(v, (0, (gy0 + gy1) / 2, zh1 + 0.01), (gw - 0.1, gy1 - gy0 - 0.1, 0.03), DARKC, DRK)
    for k in range(8):
        box(v, ((k - 3.5) * (gw - 0.16) / 7, (gy0 + gy1) / 2, zh1 + 0.06), (0.024, gy1 - gy0 - 0.12, 0.03), BLACK, STL, det=True)
    box(v, (0, 0.5, zh1 + 0.19), (2.0, 0.15, 0.12), BLACK, STL, bev=0.014)
    for s in (-1, 1):
        box(v, (s * 0.45, 0.57, zh1 + 0.08), (0.08, 0.1, 0.2), BLACK, STL, det=True)
    Rf = R + 0.12
    tail_z = zax - Rf * 0.93 - 0.06
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.5, s * 1.1))
        fender(v, zax, R, Rf, x0, x1, 0.2, 2.76, tail=(tail_z, 0.6))
        boxr(v, *sorted((s * (cw - 0.02), s * (cw + 0.14))), 0.565, 0.62, 0.95, tail_z + 0.04, BLACK, STL, bev=0.008)
        ly = R + math.sqrt(max(0.0, Rf * Rf - 0.4 * 0.4)) + 0.16
        lamp(v, s * 0.76, ly, zax + 0.4, OLIVE, post=ly - 0.16)
    box(v, (0, R - 0.02, zax), (1.5, 0.09, 0.09), BLACK, STL, det=True)
    # Camlar: ön cam, kapı camları; kapılar, kollar, aynalar
    sy0, sy1 = 1.6, 2.2
    pw = cw * 0.84
    for s in (-1, 1):
        cx = s * cw * 0.46
        box(v, (cx, (sy0 + sy1) / 2, zc1 + 0.006), (pw, sy1 - sy0, 0.02), GLASS, GLS)
        for (dx, dy, sx, sy) in ((0, sy1 + 0.018, pw + 0.07, 0.036), (0, sy0 - 0.018, pw + 0.07, 0.036), (pw / 2 + 0.018, (sy0 + sy1) / 2, 0.036, sy1 - sy0),
                                 (-pw / 2 - 0.018, (sy0 + sy1) / 2, 0.036, sy1 - sy0)):
            box(v, (cx + dx, dy, zc1 + 0.014), (sx, sy, 0.03), OLIVE, PAINT, det=True)
        box(v, (s * (cw + 0.006), 1.88, 1.42), (0.02, 0.5, 0.62), GLASS, GLS)
        v.dec.append(('groove', 'side', (0.98, zc1 - 0.06, 0.84, 2.28), cw - 0.05, 0.009, 0.004))
        box(v, (s * (cw + 0.02), 1.47, 1.1), (0.03, 0.045, 0.17), CHROME, BRT, det=True)
        tube(v, [(s * cw, 2.0, zc1 - 0.05), (s * (cw + 0.16), 2.06, zc1 + 0.05), (s * (cw + 0.2), 2.06, zc1 + 0.05)], 0.012, BLACK)
        box(v, (s * (cw + 0.21), 2.04, zc1 + 0.05), (0.04, 0.24, 0.17), BLACK, STL, det=True)
        # Kasa yanındaki küçük buzlu pencere ve havalandırma panjuru
        box(v, (s * (cw + 0.006), 2.42, 0.28), (0.02, 0.26, 0.5), 0x8C9A9E, GLS)
        v.dec.append(('louvre', 'side', (-2.3, -1.9, 2.3, 2.62), cw - 0.02, 5))
        # Kızılhaç
        v.dec.append(('cross', 'side', (-0.95, 1.78), 0.56, cw - 0.02))
    v.dec.append(('cross', 'rear', (0.0, 1.95), 0.42, zb0 + 0.01))
    v.dec.append(('cross', 'top', (0.0, -0.95), 0.62, roof - 0.03))
    # Arka kapılar: dikiş, menteşeler, kollar, basamak; tavanda havalandırmalar
    v.dec.append(('groove', 'rear', (-0.98, 0.0, 1.0, 2.72), zb0 + 0.01, 0.009, 0.004))
    v.dec.append(('groove', 'rear', (0.0, 0.98, 1.0, 2.72), zb0 + 0.01, 0.009, 0.004))
    for s in (-1, 1):
        for yy in (1.3, 2.4):
            box(v, (s * 0.97, yy, zb0 - 0.02), (0.06, 0.12, 0.04), BLACK, STL, det=True)
        box(v, (s * 0.12, 1.72, zb0 - 0.025), (0.035, 0.18, 0.03), CHROME, BRT, det=True)
    boxr(v, -0.7, 0.7, 0.55, 0.62, zb0 - 0.36, zb0 + 0.02, BLACK, STL, bev=0.008)
    for zz in (-1.8, 0.0):
        lathe(v, (0, roof - 0.01, zz), (0, 1, 0), [(0, 0.17), (0.12, 0.16), (0.16, 0.11), (0.1, 0.06), (0.1, 0.0), (0, 0.0)], OLIVE_D, PAINT, n=12, det=True)
    rear_lights(v, zb0, 0.98, x=0.92)


def cekici(v):
    """Uçak çekicisi (David Brown VIG benzeri, 3,5 m): alçak kaput ve ızgara, iri dişli arka tekerler, geniş arka
    çamurluklar, açık sürücü yeri (koltuk, direksiyon), dört dikmeli branda tente, arkada vinç tamburu ve çeki kancası."""
    col = OLIVE
    zf, zr = 1.05, -0.55
    Rf_, Rr = 0.4, 0.56
    v.axles = [zf, zr]
    # Gövde (motor ve kaput): yan kesit
    side = [(-0.3, 0.42), (1.52, 0.42), (1.62, 0.52), (1.64, 0.96), (1.58, 1.08), (1.44, 1.15), (0.3, 1.2), (-0.3, 1.2)]
    prism(v, side, -0.42, 0.42, 'zy', col, PAINT, bev=0.03, seg=2, ang=35)
    v.dec.append(('louvre', 'side', (0.55, 1.2, 0.62, 1.0), 0.4, 6))
    v.dec.append(('groove', 'top', (0.0, 0.0, -0.25, 1.45), 1.15, 0.008, 0.003))
    # Izgara
    box(v, (0, 0.74, 1.645), (0.62, 0.42, 0.02), DARKC, DRK)
    for k in range(7):
        box(v, ((k - 3) * 0.085, 0.74, 1.66), (0.022, 0.38, 0.025), BLACK, STL, det=True)
    box(v, (0, 0.38, 1.68), (1.45, 0.14, 0.12), BLACK, STL, bev=0.012)
    torus(v, (0, 0.38, 1.78), (1, 0, 0), 0.07, 0.02, BLACK, STL, n=10, m=5)
    for s in (-1, 1):
        wheel(v, s * 0.72, zf, Rf_, 0.27, OLIVE_D, n=16)
        wheel(v, s * 0.7, zr, Rr, 0.42, OLIVE_D, n=20)
        # Ön çamurluklar
        x0, x1 = sorted((s * 0.56, s * 0.9))
        fender(v, zf, Rf_, Rf_ + 0.1, x0, x1, 0.25, 2.9, th=0.03)
        # Arka çamurluklar: tekerleri saran düz üstlü kutu ve iç yan levha
        x0, x1 = sorted((s * 0.46, s * 0.98))
        cl = arc(zr, Rr, Rr + 0.12, 0.3, 2.85, 12)
        prism(v, band(cl, 0.04), x0, x1, 'zy', col, PAINT, bev=0.01, ang=30)
        prism(v, [(zr + 0.62, 0.5), (zr + 0.62, 0.85), (zr + 0.35, 1.12), (zr, 1.2), (zr - 0.35, 1.12), (zr - 0.62, 0.85), (zr - 0.62, 0.5)],
              *sorted((s * 0.44, s * 0.48)), 'zy', col, PAINT, bev=0.008)
        lamp(v, s * 0.62, 1.02, zf + 0.3, col, r=0.09, post=Rf_ + 0.48)
    # Sürücü yeri: döşeme, koltuk ve sırtlık, direksiyon, kollar, ön pano
    boxr(v, -0.46, 0.46, 0.6, 0.66, -1.2, -0.3, BLACK, STL)
    box(v, (0, 1.12, -0.85), (0.48, 0.1, 0.42), SEAT, CNV, bev=0.03, seg=2)
    box(v, (0, 1.42, -1.07), (0.48, 0.5, 0.09), SEAT, CNV, bev=0.03, seg=2)
    boxr(v, -0.05, 0.05, 0.66, 1.08, -0.9, -0.8, BLACK, STL, det=True)
    boxr(v, -0.44, 0.44, 0.66, 1.32, -0.34, -0.26, col, PAINT, bev=0.012)
    tube(v, [(0, 1.15, -0.28), (0, 1.5, -0.52)], 0.025, BLACK, n=6, det=False)
    ax = Vector((0, 0.35, -0.24)).normalized()
    torus(v, (0, 1.52, -0.54), tuple(ax), 0.19, 0.016, BLACK, STL, n=16, m=5, det=False)
    for k in range(3):
        a = 2 * math.pi * k / 3
        u = ax.orthogonal().normalized()
        w = ax.cross(u)
        p = Vector((0, 1.52, -0.54)) + 0.19 * (math.cos(a) * u + math.sin(a) * w)
        tube(v, [(0, 1.52, -0.54), tuple(p)], 0.01, BLACK, n=4)
    for s in (-1, 1):
        tube(v, [(s * 0.22, 0.66, -0.45), (s * 0.26, 1.15, -0.55)], 0.014, BLACK, n=5)
        lathe(v, (s * 0.26, 1.17, -0.55), (0, 1, 0), [(0, -0.03), (0.035, -0.02), (0.035, 0.02), (0, 0.035)], BLACK, STL, n=8, det=True)
    # Egzoz ve hava filtresi
    tube(v, [(0.25, 1.18, 1.2), (0.25, 1.75, 1.2)], 0.04, 0x2A2826, STL, n=8, det=False)
    cyl(v, (0.25, 1.78, 1.2), 0.055, 0.06, 'y', 0x2A2826, STL, n=8, det=True)
    cyl(v, (-0.22, 1.32, 1.05), 0.08, 0.26, 'y', OLIVE_D, PAINT, n=10, det=True)
    # Tente: dört dikme, kemerli branda dam, arkada perde
    for (lx, lz) in ((-0.86, -0.02), (0.86, -0.02), (-0.86, -1.1), (0.86, -1.1)):
        yb = Rr + math.sqrt(max(0.0, (Rr + 0.12) ** 2 - (lz - zr) ** 2)) + 0.02
        tube(v, [(lx, yb, lz), (lx, 2.12, lz)], 0.028, BLACK, n=6, det=False)
    roof = [(-0.96, 2.1), (0.96, 2.1), (0.96, 2.14), (0.6, 2.2), (0, 2.23), (-0.6, 2.2), (-0.96, 2.14)]
    prism(v, roof, -1.22, 0.12, 'xy', CANVAS, CNV, bev=0.012, ang=40)
    boxr(v, -0.95, 0.95, 1.72, 2.11, -1.2, -1.16, CANVAS, CNV, bev=0.008)
    v.dec.append(('hoops', -1.22, 0.12, 2, 1.72))
    # Vinç tamburu, kablo, çeki kancası, arka lambalar
    lathe(v, (0, 0.72, -1.38), (1, 0, 0), [(0, -0.42), (0.25, -0.42), (0.25, -0.38), (0.17, -0.37), (0.17, 0.37), (0.25, 0.38), (0.25, 0.42), (0, 0.42)],
          OLIVE_D, PAINT, n=14)
    cyl(v, (0, 0.72, -1.38), 0.2, 0.72, 'x', 0x55575A, STL, n=14)
    v.dec.append(('cable', (0, 0.72, -1.38), 0.2))
    boxr(v, -0.12, 0.12, 0.36, 0.56, -1.7, -1.45, BLACK, STL, bev=0.01)
    cyl(v, (0, 0.46, -1.62), 0.03, 0.3, 'y', CHROME, BRT, n=8, det=True)
    for s in (-1, 1):
        box(v, (s * 0.62, 0.95, -1.17), (0.09, 0.08, 0.04), RED_L, LNS, det=True)
    # Takım kutusu
    boxr(v, 0.48, 0.98, 1.2, 1.42, -0.95, -0.35, OLIVE_D, PAINT, bev=0.015)
    v.dec.append(('groove', 'top', (0.52, 0.94, -0.9, -0.4), 1.4, 0.008, 0.003))


def aku(v):
    """Akü arabası (çalıştırma arabası, 1,5 m): kutu gövde, kapaklı üst ve kulplar, dört küçük teker, çeki kolu, kablo makarası."""
    boxr(v, -0.46, 0.46, 0.3, 1.0, -0.74, 0.74, OLIVE_D, PAINT, bev=0.025, seg=2)
    boxr(v, -0.49, 0.49, 1.0, 1.065, -0.77, 0.77, OLIVE, PAINT, bev=0.02, seg=2)
    for s in (-1, 1):
        v.dec.append(('louvre', 'side', (-0.55, 0.55, 0.42, 0.86), 0.44, 5))
        tube(v, [(s * 0.3, 1.065, -0.2), (s * 0.3, 1.12, -0.15), (s * 0.3, 1.12, 0.15), (s * 0.3, 1.065, 0.2)], 0.012, BLACK, n=5)
    v.dec.append(('groove', 'top', (-0.46, 0.46, -0.74, 0.74), 1.06, 0.01, 0.003))
    for (lx, lz) in ((-0.55, 0.5), (0.55, 0.5), (-0.55, -0.5), (0.55, -0.5)):
        wheel(v, lx, lz, 0.17, 0.11, OLIVE_D, n=12)
    for lz in (0.5, -0.5):
        box(v, (0, 0.17, lz), (1.0, 0.05, 0.05), BLACK, STL, det=True)
        boxr(v, -0.4, 0.4, 0.17, 0.32, lz - 0.05, lz + 0.05, BLACK, STL, det=True)
    v.axles = [0.5, -0.5]
    # Çeki kolu (yerde yatık)
    tube(v, [(-0.3, 0.32, 0.74), (0.0, 0.14, 1.55), (0.3, 0.32, 0.74)], 0.022, BLACK, n=6, det=False)
    torus(v, (0, 0.13, 1.6), (0, 1, 0), 0.06, 0.015, BLACK, STL, n=10, m=5)
    # Kablo makarası ve fiş, uç kutusu
    lathe(v, (0, 0.75, -0.8), (0, 0, 1), [(0, -0.07), (0.2, -0.07), (0.2, -0.05), (0.12, -0.05), (0.12, 0.05), (0.2, 0.05), (0.2, 0.07), (0, 0.07)],
          0x5A5D52, PAINT, n=12)
    torus(v, (0, 0.75, -0.8), (0, 0, 1), 0.15, 0.035, 0x1E1E1E, RUB, n=12, m=5, det=False)
    tube(v, [(0.12, 0.6, -0.82), (0.25, 0.45, -0.85), (0.3, 0.38, -0.95)], 0.018, 0x1E1E1E, RUB, n=5)
    boxr(v, -0.22, 0.22, 0.55, 0.85, 0.74, 0.8, BLACK, STL, bev=0.008, det=True)


VEHICLES = [('tanker', tanker), ('cekici', cekici), ('ambulans', ambulans), ('kamyon', lambda v: kamyon(v, 'canvas')),
            ('kureme', lambda v: kamyon(v, 'sand')), ('aku', aku)]
if ONLY:
    VEHICLES = [p for p in VEHICLES if p[0] in ONLY]

# ---------------------------------------------------------------- Blender nesneleri
objs = []
FACE_INFO = {}
vehs = {}
GAP = 12.0
for i, (name, fn) in enumerate(VEHICLES):
    v = Veh(name)
    fn(v)
    vehs[name] = v
    me = bpy.data.meshes.new(name)
    me.from_pydata([(p[0], -p[2], p[1]) for p in v.V], [], v.F)
    me.update()
    nf = len(me.polygons)
    assert nf == len(v.F), (name, nf, len(v.F))
    nl = len(me.loops)
    loop_face = np.zeros(nl, np.int64)
    ls = np.zeros(nf, np.int64)
    lt = np.zeros(nf, np.int64)
    me.polygons.foreach_get('loop_start', ls)
    me.polygons.foreach_get('loop_total', lt)
    loop_face = np.repeat(np.arange(nf), lt)
    fcol = np.array([lin_hex(c) for c in v.fcol], np.float32)
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER')
    ca.data.foreach_set('color', np.concatenate([fcol[loop_face], np.ones((nl, 1), np.float32)], 1).ravel())
    at = me.attributes.new('cls', 'FLOAT', 'CORNER')
    at.data.foreach_set('value', np.array(v.fcls, np.float32)[loop_face])
    wcs = np.array([w if w else (0, 0, 0, 0) for w in v.fwc], np.float32)
    wa = me.color_attributes.new('wc', 'FLOAT_COLOR', 'CORNER')
    wa.data.foreach_set('color', np.concatenate([wcs[loop_face, :3], np.ones((nl, 1), np.float32)], 1).ravel())
    wr = me.attributes.new('wr', 'FLOAT', 'CORNER')
    wr.data.foreach_set('value', wcs[loop_face, 3])
    dt = me.attributes.new('det', 'INT', 'FACE')
    dt.data.foreach_set('value', np.array(v.fdet, np.int32))
    FACE_INFO[name] = (np.array(v.fcls, np.int32), np.array(v.fdet, np.int32))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(38))
    ob = bpy.data.objects.new(name, me)
    ob.location = (i * GAP, 0, 0)
    scene.collection.objects.link(ob)
    objs.append(ob)
    log('ARAC', name, 'ucgen', sum(len(p.vertices) - 2 for p in me.polygons))

if SHAPE:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_cavity = True
    for o in objs:
        o.data.color_attributes.active_color = o.data.color_attributes['col']
    scene.render.resolution_x, scene.render.resolution_y = 800, 520
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    for o in objs:
        for o2 in objs:
            o2.hide_render = o2 is not o
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ctr = sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 2.0)
        for view, d in (('a', Vector((1.0, -1.25, 0.62))), ('b', Vector((-1.1, 1.0, 0.75))), ('c', Vector((0.0, -1.0, 0.25)))):
            cam.location = ctr + d.normalized() * size * 1.35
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

# ---------------------------------------------------------------- UV: bütün araçlar tek dokuda
# Yüz türüne göre doku yoğunluğu: boyalı paneller, branda, ahşap tam; lastik 0,75; küçük parçalar (det), cam, lamba camı ve
# karanlık açıklık 0,5; alta bakan yüzler 0,3 (oyunda tepeden bakılır). Her tür ayrı açılır, yoğunluğu eşitlenip ağırlığıyla
# ölçeklenir, sonra hepsi birlikte paketlenir. Eskiden hepsi birlikte 52° ve 6 px kenar payıyla açılıyordu: binlerce küçük ada
# atlasın yalnız %12'sini dolduruyordu (büyük panel ~31 px/m, kızılhaç dairesi tırtıklı).
UVT = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--uvdene=')), None)
UV_ANGLE, UV_MARGIN = (float(UVT[0]), float(UVT[1])) if UVT else (60.0, 0.0012)
UV_SHAPE = UVT[2] if UVT and len(UVT) > 2 else 'CONCAVE'
UV_FLAT = UVT is not None and len(UVT) > 3 and UVT[3] == 'duz'


def face_weights(o):
    cls_, det_ = FACE_INFO[o.name]
    nr = np.zeros(len(o.data.polygons) * 3, np.float32)
    o.data.polygons.foreach_get('normal', nr)
    w = np.ones(len(cls_), np.float32)
    if UV_FLAT:
        return w
    w[cls_ == RUB] = 0.75
    w[np.isin(cls_, (GLS, DRK, LNS))] = 0.5
    w[det_ > 0] = np.minimum(w[det_ > 0], 0.5)
    w[nr.reshape(-1, 3)[:, 2] < -0.6] = 0.3
    return w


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
    # Bu türün yoğunluğu: alanı eşitlenip ağırlıkla çarpılır (paketleme göreli boyu korur)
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
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(margin=UV_MARGIN, rotate=True, shape_method=UV_SHAPE)
bpy.ops.object.mode_set(mode='OBJECT')
uv_area = 0.0
geo_area = 0.0
full_uv = full_geo = 0.0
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
    '(aci', UV_ANGLE, 'pay', UV_MARGIN, UV_SHAPE, ')')
if UVT:
    sys.exit(0)

# ---------------------------------------------------------------- pişirme yardımcıları (top.py ile aynı yol)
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


VID = {o.name: i + 1 for i, o in enumerate(objs)}


def id_fn(o, nt, em):
    em.inputs['Color'].default_value = (VID[o.name] / 10.0, 0, 0, 1)


Pp = bake_emit('pos', obj_pos)
Np = bake_emit('nrm', geo_nrm)
Cp = bake_emit('renk', attr_fn('col', 'Color'))
Kp = bake_emit('sinif', attr_fn('cls', 'Fac'))
Sp = bake_emit('yumusak', attr_fn('smooth', 'Fac'))
Wp = bake_emit('teker', attr_fn('wc', 'Color'))
Rp = bake_emit('tekerr', attr_fn('wr', 'Fac'))
Ip = bake_emit('arac', id_fn)
log('HARITALAR')
smooth = Sp[..., 0] > 0.5
cover = Ip[..., 3] > 0.5
vid = np.rint(Ip[..., 0] * 10).astype(np.int32) * cover
cls = np.rint(Kp[..., 0]).astype(np.int32) * cover
x, y, z = Pp[..., 0], Pp[..., 2], -Pp[..., 1]
nx, ny, nz = Np[..., 0], Np[..., 2], -Np[..., 1]
C = Cp[..., :3].copy()
WX, WY, WZ, WR = Wp[..., 0], Wp[..., 1], Wp[..., 2], Rp[..., 0]
del Sp, Ip, Kp, Cp, Wp, Rp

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
scene.render.bake.normal_space = 'TANGENT'
bpy.ops.object.bake(type='NORMAL', margin=8, normal_space='TANGENT')
NT = pixels(nrm_img)[..., :3] * 2 - 1
NT = np.where((cover & ~smooth)[..., None], NT, np.array([0, 0, 1], np.float32))
edge = np.clip((1 - NT[..., 2]) / 0.12, 0, 1)
log('NORMAL')

# ---------------------------------------------------------------- ortam gölgesi: araçlar yan yana (12 m arayla), yer düzlemiyle
bpy.ops.mesh.primitive_plane_add(size=1, location=((len(objs) - 1) * GAP / 2, 0, 0))
ground = bpy.context.active_object
ground.scale = (len(objs) * GAP + 20, 30, 1)
ground.name = 'yer'


def bake_ao(dist, samples):
    scene.world.light_settings.distance = dist
    scene.cycles.samples = samples
    target = img(f'ao_{dist}', (1, 1, 1, 1))
    assign(objs, target, lambda o, nt, out: None)
    select(objs)
    bpy.ops.object.bake(type='AO', margin=8)
    return np.clip(pixels(target)[..., 0], 0, 1)


AO = bake_ao(0.7, 64)
AOS = bake_ao(0.05, 32)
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


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def setc(mask, rgb, k=1.0):
    global C
    C = np.where(mask[..., None], mix(C, np.asarray(rgb, np.float32), k), C)


# ---------------------------------------------------------------- dokudaki işaretler: dikiş, panjur, ızgara, kızılhaç, branda...
Hh = np.zeros((TEX, TEX), np.float32)
n2 = fbm(x * 6 + 1.7, y * 6, z * 6, 3)
hi = fbm(x * 42, y * 42, z * 42, 3)


def face_of(face, lim):
    if face == 'side':
        return (np.abs(nx) > 0.8) & (np.abs(x) >= lim) & (np.abs(x) <= lim + 0.08), z, y
    if face == 'front':
        return (nz > 0.8) & (z >= lim), x, y
    if face == 'rear':
        return (nz < -0.8) & (z <= lim), x, y
    return (ny > 0.8) & (y >= lim), x, z


for name, v in vehs.items():
    mine = vid == VID[name]
    for d in v.dec:
        kind = d[0]
        if kind == 'groove':
            _, face, (a0, a1, b0, b1), lim, w, dep = d
            m, a, b = face_of(face, lim)
            m &= mine & (cls != GLS)
            inside = (a > a0 - w) & (a < a1 + w) & (b > b0 - w) & (b < b1 + w)
            dd = np.minimum.reduce([np.abs(a - a0), np.abs(a - a1), np.abs(b - b0), np.abs(b - b1)])
            g = m & inside & (dd < w / 2)
            Hh -= dep * g * np.clip(1 - dd / (w / 2), 0, 1)
            C = np.where(g[..., None], C * 0.55, C)
        elif kind == 'louvre':
            _, face, (a0, a1, b0, b1), lim, n = d
            m, a, b = face_of(face, lim)
            m &= mine & (a > a0) & (a < a1) & (b > b0) & (b < b1) & (cls == PAINT)
            t = (b - b0) / (b1 - b0) * n
            f = t - np.floor(t)
            slit = m & (f > 0.3) & (f < 0.62)
            lip = m & (f >= 0.62) & (f < 0.8)
            Hh -= 0.006 * slit
            Hh += 0.003 * lip
            C = np.where(slit[..., None], C * 0.3, C)
            C = np.where(lip[..., None], C * 1.12, C)
        elif kind == 'shutter':
            _, face, (a0, a1, b0, b1), lim, pitch = d
            m, a, b = face_of(face, lim)
            m &= mine & (a > a0) & (a < a1) & (b > b0) & (b < b1)
            f = ((b - b0) / pitch) % 1.0
            Hh += 0.003 * m * (f < 0.5)
            C = np.where((m & (f > 0.9))[..., None], C * 0.6, C)
        elif kind == 'grate':
            _, (a0, a1, b0, b1), lim = d
            m, a, b = face_of('top', lim)
            m &= mine & (a > a0) & (a < a1) & (b > b0) & (b < b1) & (cls == STL)
            f = (b / 0.06) % 1.0
            g = m & (f > 0.55)
            Hh -= 0.004 * g
            C = np.where(g[..., None], C * 0.4, C)
        elif kind == 'frame':
            _, face, (a0, a1, b0, b1), lim = d
            m, a, b = face_of(face, lim)
            m &= mine & (a > a0) & (a < a1) & (b > b0) & (b < b1)
            dd = np.minimum.reduce([np.abs(a - a0), np.abs(a - a1), np.abs(b - b0), np.abs(b - b1)])
            setc(m & (dd < 0.018), lin_hex(0xD8D4C8))
        elif kind == 'cross':
            _, face, (ca, cb), r, lim = d
            m, a, b = face_of(face, lim)
            m &= mine & (cls == PAINT)
            # Kenarlar ~1,2 cm'de yumuşar (sert eşik dokuda merdiven gibi tırtıklı çıkıyordu)
            da, db = a - ca, b - cb
            sw = 0.012
            soft = lambda s: np.clip(s / sw + 0.5, 0, 1)
            kd = soft(r - np.sqrt(da * da + db * db)) * m
            C = mix(C, lin_hex(WHITE), kd)
            arm, wb = r * 0.7, r * 0.21
            ka, kb = np.abs(da), np.abs(db)
            kc = np.maximum(np.minimum(soft(arm - ka), soft(wb - kb)), np.minimum(soft(arm - kb), soft(wb - ka))) * m
            C = mix(C, lin_hex(RED), kc)
        elif kind == 'hoops':
            _, z0, z1, n, yb = d
            m = mine & (cls == CNV) & (z > z0) & (z < z1)
            t = (z - z0) / (z1 - z0) * n
            f = t - np.floor(t)
            Hh += 0.014 * m * np.sin(math.pi * f) ** 0.7
            C = np.where(m[..., None], C * (0.86 + 0.14 * np.sin(math.pi * f) ** 0.5)[..., None], C)
            # Bağ ipleri: alt kenarda 0,4 m arayla
            tie = m & (np.abs(nx) > 0.8) & (y < yb + 0.12) & (((z - z0) / 0.4) % 1.0 < 0.08)
            setc(tie, lin_hex(0x3A3328))
            Hh += 0.004 * tie
        elif kind == 'hoops2':
            # Tank kuşakları: kabartma şerit ve iki yanında perçin sırası
            _, tcz_, L_, ty_ = d
            ell = np.sqrt((x / 1.08) ** 2 + ((y - ty_) / 0.83) ** 2)
            m = mine & (cls == PAINT) & (np.abs(ell - 1) < 0.06)
            ang = np.arctan2(y - ty_, x)
            for f in (-0.42, 0.0, 0.42):
                dz = np.abs(z - (tcz_ + f * L_))
                b_ = m & (dz < 0.045)
                Hh += 0.012 * b_ * np.clip(1 - (dz / 0.045) ** 4, 0, 1)
                setc(b_, lin_hex(OLIVE_D), 0.55)
                rv = m & (np.abs(dz - 0.07) < 0.012) & (((ang * 40 / (2 * math.pi)) % 1.0) < 0.3)
                Hh += 0.004 * rv
        elif kind == 'cable':
            _, (cx_, cy_, cz_), r = d
            m = mine & (cls == STL) & (np.abs(np.hypot(y - cy_, z - cz_) - r) < 0.03)
            f = ((x - cx_) / 0.022) % 1.0
            Hh += 0.003 * m * np.sin(math.pi * f)
            C = np.where(m[..., None], C * (0.7 + 0.5 * np.sin(math.pi * f))[..., None], C)
        elif kind == 'snowblade':
            _, zmin = d
            m = mine & (z > zmin - 0.4) & (cls == PAINT) & (nz > 0.2)
            sn = m & (fbm(x * 3, y * 3, z * 3, 3) + (0.6 - y) * 0.6 > 0.62)
            setc(sn, np.array([0.78, 0.82, 0.88], np.float32), 0.9)

# Lastik dişi (yuvarlanma yüzü) ve yanak çizgisi; jant somunları
tyre = cover & (cls == RUB) & (WR > 0)
dyw, dzw = y - WY, z - WZ
rad = np.sqrt(dyw * dyw + dzw * dzw)
th = np.arctan2(dyw, dzw)
u = x - WX
tread = tyre & (np.abs(nx) < 0.6) & (rad > WR * 0.9)
lugs = WR > 0.52
nl = np.where(lugs, 18, 26)
ph = th * nl / (2 * math.pi) + np.abs(u) * np.where(lugs, 2.2, 4.0)
fr = ph - np.floor(ph)
groove = tread & (fr < np.where(lugs, 0.55, 0.36)) & (np.abs(u) > 0.02)
Hh -= np.where(lugs, 0.014, 0.008) * groove
C = np.where(groove[..., None], C * 0.55, C)
wall = tyre & (np.abs(nx) >= 0.6)
ring = wall & (np.abs(rad - WR * 0.8) < 0.008)
Hh += 0.002 * ring
rim = cover & (cls == PAINT) & (WR > 0) & (np.abs(nx) > 0.6)
nut_r = WR * 0.3
fa = (th * 8 / (2 * math.pi)) % 1.0
nut = rim & (np.abs(rad - nut_r) < WR * 0.045) & (np.abs(fa - 0.5) < 0.1)
Hh += 0.008 * nut
setc(nut, lin_hex(0x3A3C3E))
log('ISARETLER')

# ---------------------------------------------------------------- boya (albedo)
paint, steel, rubber, wood, canvas, glass, bright, lens, sand, dark = (cls == k for k in range(1, 11))
convex = edge * np.clip((AOS - 0.72) / 0.2, 0, 1)
cav = np.clip((0.92 - AOS) / 0.5, 0, 1)
up = np.clip((ny - 0.25) / 0.6, 0, 1)
side = 1 - np.clip((np.abs(ny) - 0.35) / 0.35, 0, 1)
n1 = fbm(x * 1.1 + 3.1, y * 1.1, z * 1.1)
streak = fbm(x * 11 + 5.0, y * 0.7, z * 11, 3)
lum = (C @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
col = C * ((0.9 + 0.2 * n1) * (0.96 + 0.08 * n2))[..., None]
fade = 0.22 * up * paint
col = mix(col, lum * 1.3 + 0.006, fade)
col *= (1 - 0.12 * side * np.clip((streak - 0.5) / 0.28, 0, 1) * paint)[..., None]
wear = convex * (0.45 + 0.75 * hi)
bare = paint & ((wear > 0.8) | ((hi > 0.86) & (n2 > 0.62)))
primer = paint & ~bare & (wear > 0.66)
col = np.where(primer[..., None], mix(col, lin_hex(0x5C4434), 0.45), col)
col = np.where(bare[..., None], lin_hex(0x5E6266) * (0.8 + 0.4 * n2)[..., None], col)
col *= (1 + 0.12 * convex * (paint & ~bare))[..., None]
col = np.where(steel[..., None], col * np.array([0.96, 0.99, 1.05], np.float32), col)
col = np.where(steel[..., None], mix(col, lin_hex(0x8E9296) * (0.85 + 0.3 * hi)[..., None], 0.45 * convex * (hi > 0.42)), col)
col = np.where(steel[..., None], mix(col, lin_hex(0x5A3A26), 0.35 * cav * (hi > 0.55)), col)
# Ahşap: boyuna tahtalar, damar, aralık çizgisi, grileşme
hl = np.sqrt(nx * nx + nz * nz) + 1e-6
along = np.where(np.abs(ny) < 0.6, (-nz * x + nx * z) / hl, z)
across = np.where(np.abs(ny) < 0.6, y, x)
grain = fbm(along * 0.9 + 2.0, across * 34, (x + z) * 0.2, 3)
gap = (np.mod(across, 0.15) < 0.008).astype(np.float32)
wood_c = col * (0.74 + 0.46 * grain)[..., None] * (1 - 0.45 * gap)[..., None]
wood_c = mix(wood_c, lum * 1.15, 0.3 * np.clip((n1 - 0.4) / 0.3, 0, 1))
col = np.where(wood[..., None], wood_c, col)
Hh -= 0.003 * gap * wood
col = np.where(canvas[..., None], col * (0.84 + 0.28 * fbm(x * 18, y * 18, z * 18, 3))[..., None], col)
# Cam: üstte gök yansıması, altta toz
gl = np.clip((y - 1.4) / 1.0, 0, 1)
col = np.where(glass[..., None], col * (0.8 + 0.7 * gl)[..., None] + 0.02 * n2[..., None], col)
col = np.where(bright[..., None], col * (0.85 + 0.3 * hi)[..., None], col)
col = np.where(sand[..., None], col * (0.78 + 0.4 * fbm(x * 9, y * 9, z * 9, 3))[..., None] * (0.9 + 0.2 * hi)[..., None], col)
col = np.where(rubber[..., None], col * (0.9 + 0.2 * n2)[..., None], col)
# Hepsi: yarıkta kir, dipte toz, tekerlek çevresinde çamur sıçraması
dirty = ~(glass | lens | dark)
col = np.where(dirty[..., None], mix(col, lin_hex(0x3A3226) * (0.8 + 0.4 * n2)[..., None], 0.45 * cav), col)
dust = np.clip(1 - y / 0.9, 0, 1) ** 1.6 * (0.5 + 0.5 * n2)
mud = np.zeros_like(dust)
for name, v in vehs.items():
    mine = vid == VID[name]
    for az in v.axles:
        mud = np.maximum(mud, mine * np.exp(-((z - az) ** 2) / 0.45) * np.clip(1 - y / 1.25, 0, 1))
mud *= np.clip((fbm(x * 5, y * 5, z * 5, 3) - 0.3) / 0.4, 0, 1)
col = np.where(dirty[..., None], mix(col, lin_hex(0x6E604A), 0.35 * dust + 0.45 * mud), col)
col = np.where(rubber[..., None], mix(col, lin_hex(0x4A4236), 0.35 * np.clip(1 - y / (2 * np.maximum(WR, 0.1)), 0, 1) * (0.4 + 0.6 * n2)), col)
col *= (0.8 + 0.2 * AO)[..., None]
col = np.where(cover[..., None], np.clip(col, 0, 1), np.clip(col, 0, 1)[cover].mean(0))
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
# Beyaz çıkış karışımı (whiteout): kenar yuvarlatma normaliyle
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
im_alb = save('arac_albedo.png', np.clip(srgb, 0, 1), srgb=True)
NO = NB.copy()
NO[..., 1] *= -1
save('arac_normal.png', NO * 0.5 + 0.5)
im_nrm_b = save('arac_normal_blender.png', NB * 0.5 + 0.5)
aov = np.where(cover, 0.35 + 0.65 * AO * (0.8 + 0.2 * AOS), 1.0)
im_ao = save('arac_aos.png', np.stack([aov, aov, aov], -1))

# ---------------------------------------------------------------- uzak görünüş: küçük parçalar silinir, seyreltilir
bpy.data.objects.remove(ground, do_unlink=True)
lods = []
for o in objs:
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

# ---------------------------------------------------------------- dışa aktarım (Draco): araçlar orijinde
for o in objs + lods:
    o.location = (0, 0, 0)
    o.data.materials.clear()
    for a in ('col', 'wc'):
        if a in o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[a])
    for a in ('cls', 'wr', 'det', 'smooth'):
        if a in o.data.attributes:
            o.data.attributes.remove(o.data.attributes[a])
bpy.ops.object.select_all(action='DESELECT')
for o in objs + lods:
    o.select_set(True)
glb = os.path.join(OUT, 'arac.glb')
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
    bpy.ops.mesh.primitive_plane_add(size=60)
    fl = bpy.context.active_object
    fm = bpy.data.materials.new('zemin')
    fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.31, 0.29, 1)
    fl.data.materials.append(fm)
    sun = bpy.data.objects.new('gunes', bpy.data.lights.new('gunes', 'SUN'))
    sun.data.energy = 3.2
    sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    scene.collection.objects.link(sun)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.72, 1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 900, 560
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.lens = 50
    for o in objs + lods:
        for o2 in objs + lods:
            o2.hide_render = o2 is not o
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        ctr = sum(bb, Vector()) / 8
        size = max((bb[6] - bb[0]).length, 2.0)
        views = (('a', Vector((1.0, -1.25, 0.62))), ('b', Vector((-1.1, 1.0, 0.75)))) if not o.name.endswith('-lod') else (('a', Vector((1.0, -1.25, 0.62))),)
        for view, d in views:
            cam.location = ctr + d.normalized() * size * 1.3
            cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(OUT, f'on_{o.name}_{view}.png')
            bpy.ops.render.render(write_still=True)
    log('ONIZLEME')
log('BITTI')
