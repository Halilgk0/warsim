# Sergi hangarı (2026-12-27): özelleştirme penceresinde uçağın durduğu kapalı salon (src/render/showroom.ts). Açılış hangarından
# (hangar.py: gece, yeşil çelik makas, yılbaşı süsü) başka bir yer: tutkal ahşap kemerler, boydan boya tepe penceresi, krem duvar,
# iki uçta kemerli büyük pencere, kapalı sürme kapı. Işık üç kanalda pişer (gün ışığı, tavan lambaları, kemer dipleri): oyun toplar.
#
#   blender --background --factory-startup --python vitrin.py -- <çıktı> bak [--px 1280] [--ornek 64] [--isik 100] [--cekim "ad:göz:hedef;…"]
#   blender --background --factory-startup --python vitrin.py -- <çıktı> pisir [--boy 2048] [--zemin 1024] [--ornek 384]
#   blender --background --factory-startup --python vitrin.py -- <çıktı> paket        (sonra node vitrin_doku.mjs <çıktı>)
#
# Eksenler (Blender): +X sağ, +Y salonun arkası (sürme kapı), +Z yukarı. glTF'te (x, z, −y). Ölçüler 8 m yarıçaplı uçak içindir:
# oyun salonu uçağın boyuna göre ölçekler, uçağın çevresindeki eşya (yakin0…) gerçek boyda kalır.
import os

KOK = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(KOK, 'hangar.py'), encoding='utf-8').read().split('def gable_top')[0], 'hangar.py', 'exec'), globals())
ekle = add


def add(vs, fs, col):
    """Kapalı parçanın yüzleri dışa baksın: pişirme yüzün önünden ışın atar, içe bakan çubuk kapkara çıkar (hangar.py'nin beam'i öyle)."""
    if len(fs) > 2:
        P = [Vector(p) for p in vs]
        m = sum(P, Vector()) / len(P)
        hacim = 0.0
        for f in fs:
            q = [P[i] for i in f]
            n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
            hacim += (sum(q, Vector()) / len(q) - m).dot(n)
        if hacim < 0: fs = [tuple(reversed(f)) for f in fs]
    ekle(vs, fs, col)

exec(compile(open(os.path.join(KOK, 'hangar_esya.py'), encoding='utf-8').read(), 'hangar_esya.py', 'exec'), globals())
import time
import numpy as np

T0 = time.time()
rnd = random.Random(1912)


def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)


# ------------------------------------------------------------------ ölçüler
W, L = 26.0, 27.0             # yarı en, yarı boy
E, RZ = 7.8, 10.6             # duvarın üstü, kemerin yüksekliği (yarım elips)
BAY = 6.75
RIBS = [-L + BAY * k for k in range(9)]
DEP = 0.95                    # kemerin kalınlığı
SKY_X, SKY_Y = 3.1, BAY * 3   # tepe penceresinin yarı eni ve boyu
CH = 3                        # gün, lamba, kemer dibi
LUN_W, LUN_Z, LUN_H = 17.2, 9.7, 6.7   # uç duvarlardaki kemerli pencere: yarı en, taban, yükseklik


def tepe(x): return E + RZ * math.sqrt(max(0.0, 1 - (x / W) ** 2))
def lun(x): return LUN_Z + LUN_H * math.sqrt(max(0.0, 1 - (x / LUN_W) ** 2)) if abs(x) < LUN_W else LUN_Z


CREAM_W = G(hx('#e9e2d0'), 0.06)
PLANK = G(hx('#ddd6c3'), 0.08)
TIMBER, TIMBER_D = G(hx('#c79a6c'), 0.22), G(hx('#94704e'), 0.20)
SAGE, SAGE_D, SAGE_L = G(hx('#7ba394'), 0.28), G(hx('#54786c'), 0.28), G(hx('#a9c4b8'), 0.28)
STONE = G(hx('#a9a59b'), 0.12)
LEAF, LEAF_D = G(hx('#6b9488'), 0.32), G(hx('#48695f'), 0.32)
FRAME = G(hx('#3f5750'), 0.30)
WH = G(hx('#f1ece0'), 0.30)
BRS = G(hx('#c9a35a'), 0.80)


def quad(p, col, cur=None):
    add(p, [(0, 1, 2, 3)], col)


# ------------------------------------------------------------------ salon
def kaburga(y, bas, son):
    """Tutkal ahşap kemer: yerden kalkar, tepeyi aşar; yan yüzleri lamba lamba (ince katmanlar)."""
    N = 38
    hw = 0.26
    DIP = 5       # düz ayak kısmının bölünmesi (köşe ışığı: diplerdeki ışık izi)
    out = [(W, E * k / DIP) for k in range(DIP)]
    inn = [(W - DEP, E * k / DIP) for k in range(DIP)]
    for k in range(N + 1):
        t = math.pi * k / N
        c, s = math.cos(t), math.sin(t)
        n = Vector((c / W, s / RZ)).normalized()
        d = DEP * (1 - 0.16 * s)
        p = Vector((W * c, E + RZ * s))
        q = p - n * d
        out.append((p.x, p.y))
        inn.append((q.x, q.y))
    out += [(-W, E * k / DIP) for k in reversed(range(DIP))]
    inn += [(-(W - DEP), E * k / DIP) for k in reversed(range(DIP))]
    K = 5
    tone = [rnd.uniform(0.86, 1.12) for _ in range(K)]
    for i in range(len(out) - 1):
        a, b, c, d = (Vector(q) for q in (out[i], out[i + 1], inn[i + 1], inn[i]))
        for j in range(K):
            u, v = j / K, (j + 1) / K
            p = [a.lerp(d, u), b.lerp(c, u), b.lerp(c, v), a.lerp(d, v)]
            col = mul(TIMBER, tone[j] * (1 + 0.05 * math.sin(i * 1.7 + j * 2.3)))
            if not bas: quad([(q.x, y - hw, q.y) for q in p], col)
            if not son: quad([(q.x, y + hw, q.y) for q in reversed(p)], col)
        quad([(d.x, y - hw, d.y), (c.x, y - hw, c.y), (c.x, y + hw, c.y), (d.x, y + hw, d.y)], mul(TIMBER, 0.95))


def tonoz():
    """Boyalı tahta kaplama (kemerler arasında levha levha), mertekler, tepe penceresi."""
    N = 88
    for b in range(8):
        y0, y1 = RIBS[b], RIBS[b + 1]
        for k in range(N):
            t0, t1 = math.pi * k / N, math.pi * (k + 1) / N
            x0, x1 = W * math.cos(t0), W * math.cos(t1)
            if max(abs(x0), abs(x1)) <= SKY_X + 0.45 and abs(y0 + y1) / 2 < SKY_Y: continue
            z0, z1 = E + RZ * math.sin(t0), E + RZ * math.sin(t1)
            quad([(x0, y1, z0), (x0, y0, z0), (x1, y0, z1), (x1, y1, z1)], jit(PLANK, 0.055))
    for k in range(1, 12):
        t = math.pi * k / 12
        if abs(W * math.cos(t)) < SKY_X + 1: continue
        r = 0.42
        x, z = (W - r) * math.cos(t), E + (RZ - r) * math.sin(t)
        for b in range(8):
            # Köşe ışıklı: kemere değen uçlar karanlık pişer, ara köşeler olmasa bütün mertek kara kalırdı
            col = jit(TIMBER_D, 0.06)
            ys = [RIBS[b] + q for q in (0.26, 0.75, BAY / 2, BAY - 0.75, BAY - 0.26)]
            with into('ince'):
                for ya, yb in zip(ys, ys[1:]): beam((x, ya, z), (x, yb, z), 0.20, 0.34, col, (math.cos(t), 0, math.sin(t)))
    # tepe penceresi: çerçeve kutusu, camın ızgarası
    zt = tepe(SKY_X)
    for s in (-1, 1):
        box(0.32, 2 * SKY_Y, 0.95, WH, s * (SKY_X + 0.22), 0, zt - 0.42, skip='')
        box(2 * SKY_X + 0.7, 0.32, 0.95, WH, 0, s * (SKY_Y - 0.05), zt - 0.42, skip='')
    # çerçeveden tavana: aradaki dar açıklık
    for s in (-1, 1):
        box(0.55, 2 * SKY_Y, 0.06, PLANK, s * (SKY_X + 0.60), 0, tepe(SKY_X + 0.6) + 0.02)
    with into('cam'): quad([(-SKY_X, -SKY_Y, zt + 0.42), (-SKY_X, SKY_Y, zt + 0.42), (SKY_X, SKY_Y, zt + 0.42), (SKY_X, -SKY_Y, zt + 0.42)], (1, 1, 1))
    with into('ince'):
        n = 30
        for k in range(1, n):
            y = -SKY_Y + 2 * SKY_Y * k / n
            beam((-SKY_X, y, zt + 0.34), (SKY_X, y, zt + 0.34), 0.07, 0.13, WH)
        for x in (-SKY_X / 2, 0, SKY_X / 2): beam((x, -SKY_Y, zt + 0.30), (x, SKY_Y, zt + 0.30), 0.09, 0.16, WH)


def duvar_yan(s):
    """Yan duvar: taş süpürgelik, yeşil lambri, krem sıva, her gözde yüksek pencere."""
    x = s * W
    nv = (-s, 0, 0)

    def q(y0, y1, z0, z1, col, o=0.0):
        xx = x - s * o
        p = [(xx, y0, z0), (xx, y1, z0), (xx, y1, z1), (xx, y0, z1)]
        quad(p if s < 0 else p[::-1], col)

    w0, w1, za, zb = 0.98, BAY - 0.98, 3.25, 7.05
    for b in range(8):
        y0 = RIBS[b]
        box(0.22, BAY, 0.42, STONE, x - s * 0.11, y0 + BAY / 2, 0, skip='b')
        # lambri: düşey tahtalar, üst pervaz
        n = 15
        for k in range(n): q(y0 + BAY * k / n, y0 + BAY * (k + 1) / n, 0.42, 2.45, jit(SAGE, 0.05), 0.10)
        box(0.20, BAY, 0.16, SAGE_L, x - s * 0.10, y0 + BAY / 2, 2.45)
        # sıva: pencerenin çevresi
        q(y0, y0 + BAY, 2.61, za, CREAM_W)
        q(y0, y0 + BAY, zb, E + 0.02, CREAM_W)
        q(y0, y0 + w0, za, zb, CREAM_W)
        q(y0 + w1, y0 + BAY, za, zb, CREAM_W)
        # pencerenin dişi: denizlik ve yanlar
        d = 0.42
        X = x + s * d
        for yy, r in ((y0 + w0, 1), (y0 + w1, -1)):
            p = [(x, yy, za), (X, yy, za), (X, yy, zb), (x, yy, zb)]
            quad(p if (s * r) < 0 else p[::-1], mul(CREAM_W, 0.96))
        for zz, r in ((za, 1), (zb, -1)):
            p = [(x, y0 + w0, zz), (X, y0 + w0, zz), (X, y0 + w1, zz), (x, y0 + w1, zz)]
            quad(p if (s * r) > 0 else p[::-1], mul(CREAM_W, 0.96))
        box(0.30, w1 - w0 + 0.3, 0.12, WH, x - s * 0.06, y0 + BAY / 2, za - 0.12)
        with into('cam'):
            p = [(X, y0 + w0, za), (X, y0 + w1, za), (X, y0 + w1, zb), (X, y0 + w0, zb)]
            quad(p if s < 0 else p[::-1], (1, 1, 1))
        with into('ince'):
            for k in range(6):
                yy = y0 + w0 + (w1 - w0) * k / 5
                beam((X - s * 0.06, yy, za), (X - s * 0.06, yy, zb), 0.13 if k in (0, 5) else 0.07, 0.10, WH, nv)
            for k in range(5):
                zz = za + (zb - za) * k / 4
                beam((X - s * 0.06, y0 + w0, zz), (X - s * 0.06, y0 + w1, zz), 0.13 if k in (0, 4) else 0.07, 0.10, WH, nv)


def duvar_uc(s):
    """Uç duvar (s = 1 arka: sürme kapı; −1 ön: amblem). Üstte kemerli büyük pencere."""
    y = s * L

    def q(pts, col, o=0.0):
        p = [(x, y - s * o, z) for x, z in pts]
        quad(p[::-1] if s < 0 else p, col)

    N = 52
    kapi = 17.0 if s > 0 else 0.0
    for k in range(N):
        x0, x1 = -W + 2 * W * k / N, -W + 2 * W * (k + 1) / N
        if abs(x0 + x1) / 2 > kapi:
            q([(x0, 0.42), (x1, 0.42), (x1, 2.45), (x0, 2.45)], jit(SAGE, 0.05), 0.10)
            q([(x0, 2.61), (x1, 2.61), (x1, 9.05), (x0, 9.05)], CREAM_W)
        # pencerenin üstü
        a0, a1 = lun(x0), lun(x1)
        q([(x0, a0), (x1, a1), (x1, max(a1, tepe(x1)) + 0.05), (x0, max(a0, tepe(x0)) + 0.05)], CREAM_W)
        if a0 > LUN_Z or a1 > LUN_Z:
            d = 0.5
            p = [(x0, y, a0), (x1, y, a1), (x1, y + s * d, a1), (x0, y + s * d, a0)]
            quad(p if s < 0 else p[::-1], mul(CREAM_W, 0.95))
            with into('cam'):
                p = [(x0, y + s * d, LUN_Z), (x1, y + s * d, LUN_Z), (x1, y + s * d, a1), (x0, y + s * d, a0)]
                quad(p[::-1] if s < 0 else p, (1, 1, 1))
    for sg in (-1, 1):
        w = W - kapi if kapi else W
        cx = sg * (kapi + W) / 2 if kapi else sg * W / 2
        box(w, 0.22, 0.42, STONE, cx, y - s * 0.11, 0, skip='b')
        box(w, 0.20, 0.16, SAGE_L, cx, y - s * 0.10, 2.45)
    # kat kirişi: ahşap, altında ince yeşil bant
    box(2 * W, 0.46, 0.62, TIMBER, 0, y - s * 0.20, 9.05)
    box(2 * W, 0.52, 0.09, TIMBER_D, 0, y - s * 0.22, 9.67)
    # kemerli pencerenin çerçevesi: yelpaze
    with into('ince'):
        Y = y + s * 0.42
        n = 12
        for k in range(1, n):
            t = math.pi * k / n
            beam((0, Y, LUN_Z), (LUN_W * math.cos(t), Y, LUN_Z + LUN_H * math.sin(t)), 0.10, 0.12, WH, (0, 1, 0))
        for r in (0.30, 0.66, 0.985):
            pts = [(LUN_W * r * math.cos(math.pi * k / 40), Y, LUN_Z + LUN_H * r * math.sin(math.pi * k / 40)) for k in range(41)]
            for a, b in zip(pts, pts[1:]): beam(a, b, 0.09 if r < 0.9 else 0.22, 0.12, WH, (0, 1, 0))


def kapilar():
    """Arkadaki kapalı sürme kapı: altı kanat, tahta kaplama, krem çapraz, üstte cam bandı."""
    y = L
    box(34.6, 0.40, 0.34, FRAME, 0, y - 0.42, 8.72)
    for s in (-1, 1): box(0.5, 0.5, 9.05, TIMBER, s * 17.1, y - 0.2, 0, skip='b')
    box(35, 0.1, 9.1, FRAME, 0, y + 0.55, 0, skip='b')
    n = 6
    w = 34.0 / n
    for k in range(n):
        cx = -17.0 + w * (k + 0.5)
        yy = y - (0.02 if k % 2 else 0.24)
        hw = w / 2 + 0.05
        col = LEAF if k % 2 else mul(LEAF, 1.05)
        m = 10
        za, zb = 5.75, 7.35
        for i in range(m):
            x0, x1 = cx - hw + 2 * hw * i / m, cx - hw + 2 * hw * (i + 1) / m
            quad([(x0, yy, 0.05), (x1, yy, 0.05), (x1, yy, za), (x0, yy, za)], jit(col, 0.04))
            quad([(x0, yy, zb), (x1, yy, zb), (x1, yy, 8.75), (x0, yy, 8.75)], jit(col, 0.04))
        with into('cam'): quad([(cx - hw, yy + 0.05, za), (cx + hw, yy + 0.05, za), (cx + hw, yy + 0.05, zb), (cx - hw, yy + 0.05, zb)], (1, 1, 1))
        for x in (cx - hw + 0.14, cx + hw - 0.14): box(0.28, 0.13, 8.7, LEAF_D, x, yy - 0.06, 0.05, skip='b')
        for z, h in ((0.05, 0.42), (za - 0.24, 0.24), (zb, 0.24), (8.45, 0.30)): box(2 * hw - 0.5, 0.12, h, LEAF_D, cx, yy - 0.06, z)
        for a, b in ((-1, 1), (1, -1)): beam((cx + a * (hw - 0.3), yy - 0.06, 0.5), (cx + b * (hw - 0.3), yy - 0.06, za - 0.26), 0.10, 0.17, SAGE_L, (0, 1, 0))
        with into('ince'):
            for i in range(1, 4): beam((cx - hw + 2 * hw * i / 4, yy - 0.03, za), (cx - hw + 2 * hw * i / 4, yy - 0.03, zb), 0.08, 0.09, LEAF_D, (0, 1, 0))
        # tutamak
        box(0.07, 0.10, 0.9, BRS, cx + (hw - 0.5) * (1 if k % 2 else -1), yy - 0.16, 1.05)


def amblem():
    """Ön duvar: oyunun kanat amblemi, iki yanında çerçeveli uçak planları, altta uzun sıra."""
    y = -L
    with at(0, y, 5.75, math.pi):
        lathe([(0, 0.07), (2.55, 0.07), (2.55, 0.0)], 56, [SAGE, SAGE_D], rx=DEG(90))
        lathe([(2.62, 0.02), (2.62, 0.10), (2.80, 0.10), (2.80, 0.02)], 56, BRS, rx=DEG(90))
        k = 2.55 / 15
        # logonun kanadı: M6 17 l20-6 -3 4 3 4z (32'lik kutu, merkez 16,16)
        pts = [(6, 17), (26, 11), (23, 15), (26, 19)]
        p = [((px - 16) * k, -(py - 16) * k) for px, py in pts]
        with at(0, -0.075, 0, rx=DEG(90)): slab([(a, b) for a, b in reversed(p)], 0.03, WH)
    for sx in (-1, 1):
        for i, x in enumerate((7.2, 13.4, 19.6)):
            poster(sx * x, y + 0.03, 4.15, math.pi, 3.9, 3.1, [hx('#46677c'), hx('#c9d3cd'), hx('#7d9a72')][(i + (sx > 0)) % 3], [hx('#e8eef0'), hx('#46677c'), hx('#f0ead8')][(i + (sx > 0)) % 3], (i + (sx > 0)) % 2)


LAMPS = [(sx * x, y, 12.6 if x < 10 else 9.6) for y in (-20.25, -10.125, 0.0, 10.125, 20.25) for x in (6.6, 16.4) for sx in (-1, 1)]
UPS = [(s * (W - 0.72), y + d, s) for y in RIBS for s in (-1, 1) for d in (-0.62, 0.62) if abs(y + d) < L]


def lambalar():
    for x, y, z in LAMPS:
        with into('ince'):
            cyl(0.035, tepe(x) - z - 0.6, FRAME, x, y, z + 0.6, 6, caps=False)
            lathe([(0.12, 0.72), (0.17, 0.66), (0.19, 0.42), (0.42, 0.33), (0.80, 0.06), (0.84, 0.0), (0.77, 0.0)][::-1], 20, SAGE_D, x, y, z)
            lathe([(0.20, 0.34), (0.77, 0.0)], 20, WH, x, y, z - 0.004)
        with into('lamba'): lathe([(0.60, 0.07), (0.0, 0.07)][::-1], 20, (1, 1, 1), x, y, z)
    for x, y, s in UPS:
        with into('ince'): lathe([(0.17, 0.0), (0.17, 0.10), (0.13, 0.12)], 12, FRAME, x, y, 0)
        with into('dip'): lathe([(0.13, 0.105), (0.0, 0.105)], 12, (1, 1, 1), x, y, 0)


# Uçağın çevresindeki eşya: açı (Blender, derece; 90 arka), uçağın ucundan uzaklık (m)
KUMELER = [(141, 5.0), (52, 3.4), (173, 2.8), (9, 3.0), (92, 4.4)]
R_NOM = 8.0


def kume(i):
    if i == 0:
        platform(2.0, 0.0, 0.3, 0.55, sus=False)
        takimdolap(RED, 2.3, 0.9, 0, -0.3)
    elif i == 1:
        jet_motor(0.0, 0.2, -0.35)
        sandik(1.0, 0.85, 0.72, 2.9, 0.9, 0, 0.25)
    elif i == 2:
        motor_sehpa(1.0, 0.0, 0.0, 1.1)
        takimdolap(BLUE, 0.3, 2.3, 0, 1.45)
    elif i == 3:
        pervane(1.5, 0.0, 0.0, -1.25)
        for k in range(3): lastik(0.48, 0.26, 0.4, 2.0, k * 0.265, GREY)
    else:
        varil(SAGE_D, -1.5, 0, 0)
        varil(SAGE_D, -0.85, 0.12, 0)
        varil(hx('#c9a35a'), -1.2, 0.62, 0)
        sandik(1.3, 1.0, 0.95, 0.9, 0.2, 0, 0.12)
        sandik(0.95, 0.8, 0.68, 0.85, 0.22, 0.95, -0.2, WOOD_L)


def yakin_kur():
    for i, (a, m) in enumerate(KUMELER):
        buck(f'yakin{i}')
        r = R_NOM + m
        with at(math.cos(DEG(a)) * r, math.sin(DEG(a)) * r, 0): kume(i)


def zemin():
    buck('zemin')
    add([(-W, -L, 0), (W, -L, 0), (W, L, 0), (-W, L, 0)], [(0, 1, 2, 3)], hx('#b9b6ac'))


def oku(ad): exec(compile(open(os.path.join(KOK, ad), encoding='utf-8').read(), ad, 'exec'), globals())


if MODE == 'paket': oku('vitrin_paket.py')
else:
    buck('govde')
    with dens(0.9):
        for i, y in enumerate(RIBS):
            with into('ince'): kaburga(y, i == 0, i == len(RIBS) - 1)
            for s in (-1, 1):
                # taş ayak ve demir kuşak
                box(1.36, 0.92, 0.9, STONE, s * (W - 0.62), y, 0, skip='b')
                box(1.44, 1.00, 0.10, mul(STONE, 1.08), s * (W - 0.62), y, 0.9)
                box(1.02, 0.60, 0.22, FRAME, s * (W - 0.50), y, 1.35)
    with dens(0.75): tonoz()
    with dens(1.0):
        for s in (-1, 1): duvar_yan(s)
        for s in (-1, 1): duvar_uc(s)
    with dens(1.3): kapilar()
    with dens(1.4): amblem()
    lambalar()
    yakin_kur()
    zemin()
    oku('vitrin_pisir.py')
