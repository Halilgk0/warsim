# Sergi hangarı (2026-12-27; 12-28'de gerçek ölçüyle baştan): özelleştirme penceresinde uçağın durduğu kapalı salon
# (src/render/showroom.ts). Açılış hangarından (hangar.py: gece, yeşil çelik makas, yılbaşı süsü) başka bir yer: tutkal ahşap kemerler,
# boydan boya tepe penceresi, boyalı tuğla duvar, iki uçta kemerli büyük pencere, sekiz kanatlı çelik kapı, köprü vinç, duvar diplerinde
# atölye. Işık üç kanalda pişer (gün ışığı, tavan lambaları, kemer dipleri): oyun toplar. Yüzeylerin dokusu ayrı: vitrin_yuzey.py.
#
#   blender --background --factory-startup --python vitrin.py -- <çıktı> bak [--px 1280] [--ornek 64] [--isik 100] [--cekim "ad:göz:hedef;…"]
#   blender --background --factory-startup --python vitrin.py -- <çıktı> pisir [--boy 2048] [--zemin 1024] [--ornek 256]
#   blender --background --factory-startup --python vitrin_yuzey.py -- <çıktı>
#   blender --background --factory-startup --python vitrin.py -- <çıktı> paket        (sonra node vitrin_doku.mjs <çıktı>)
#
# Eksenler (Blender): +X sağ, +Y salonun arkası (kapı), +Z yukarı. glTF'te (x, z, −y). Ölçüler gerçektir ve hiçbir uçakta değişmez
# (kullanıcı: "uçakların boyutlarını korumalıyız"): B-29 (kanat açıklığı 43 m) sığar, kapıdan da geçer.
import os

KOK = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(KOK, 'hangar.py'), encoding='utf-8').read().split('def gable_top')[0], 'hangar.py', 'exec'), globals())
ekle = add

# Yüzey dokusunun katı (vitrin_yuzey.py ile aynı sıra; showroomShaders.ts TILE)
M_SIVA, M_TUGLA, M_KEMER, M_TAHTA, M_CELIK, M_METAL, M_BETON, M_KERESTE = range(8)
MALZ = None


class malz:
    """Bu blokta kurulan parçaların yüzeyi (verilmezse renginden bulunur)."""

    def __init__(s, m): s.m = m

    def __enter__(s):
        global MALZ
        s.o = MALZ
        MALZ = s.m

    def __exit__(s, *a):
        global MALZ
        MALZ = s.o


def bul(c):
    """Eşyanın rengi ve parlaklığından yüzeyi: kahverengi mat = kereste, çok parlak = çıplak metal, koyu mat = lastik, gerisi boyalı çelik."""
    r, g, b = c[:3]
    gl = c[3] if len(c) > 3 else 0.05
    if gl <= 0.24 and r > g * 1.18 and g > b * 1.25 and r < g * 2.4: return M_KERESTE
    if gl >= 0.58 and max(r, g, b) < 1.6 * min(r, g, b) + 0.05: return M_METAL
    if gl < 0.24: return M_SIVA
    return M_CELIK


def add(vs, fs, col, uv=None):
    """Kapalı parçanın yüzleri dışa baksın: pişirme yüzün önünden ışın atar, içe bakan çubuk kapkara çıkar (hangar.py'nin beam'i öyle).
    Doku koordinatı metredir: verilmezse parça kendi ekseninde kutu gibi sarılır, u en uzun kenar boyunca (ahşabın damarı)."""
    P = [Vector(p) for p in vs]
    if len(fs) > 2 and uv is None:
        m = sum(P, Vector()) / len(P)
        hacim = 0.0
        for f in fs:
            q = [P[i] for i in f]
            n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
            hacim += (sum(q, Vector()) / len(q) - m).dot(n)
        if hacim < 0:
            fs = [tuple(reversed(f)) for f in fs]
    b = CUR
    if not hasattr(b, 'u'): b.u, b.m = [], []
    ekle(vs, fs, col)
    if uv is None:
        sc = STACK[-1].to_scale().x
        lo = [min(p[k] for p in P) for k in range(3)]
        dim = [max(p[k] for p in P) - lo[k] for k in range(3)]
        ou, ov = rnd.random() * 7, rnd.random() * 7
    for k, f in enumerate(fs):
        c = col[k] if isinstance(col, list) else (next(iter(col.values())) if isinstance(col, dict) else col)
        b.m.append(MALZ if MALZ is not None else bul(c))
        if uv is not None:
            b.u.append([uv[i] for i in f])
            continue
        q = [P[i] for i in f]
        n = sum(((q[i] - q[0]).cross(q[i + 1] - q[0]) for i in range(1, len(q) - 1)), Vector())
        a = max(range(3), key=lambda t: abs(n[t]))
        i1, i2 = [t for t in range(3) if t != a]
        if dim[i2] > dim[i1]: i1, i2 = i2, i1
        b.u.append([((p[i1] - lo[i1]) * sc + ou, (p[i2] - lo[i2]) * sc + ov + a * 0.37) for p in q])


exec(compile(open(os.path.join(KOK, 'hangar_esya.py'), encoding='utf-8').read(), 'hangar_esya.py', 'exec'), globals())
import time
import numpy as np

T0 = time.time()
rnd = random.Random(1912)


def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)


# ------------------------------------------------------------------ ölçüler (gerçek, metre)
W, L = 33.0, 33.75            # yarı en, yarı boy
E, RZ = 8.6, 12.0             # duvarın üstü, kemerin yüksekliği (yarım elips): mahya 20,6 m
BAY = 6.75
RIBS = [-L + BAY * k for k in range(11)]
DEP = 1.15                    # kemerin kalınlığı
SKY_X, SKY_Y = 3.7, BAY * 4   # tepe penceresinin yarı eni ve boyu
CH = 3                        # gün, lamba, kemer dibi
LUN_W, LUN_Z, LUN_H = 21.6, 10.9, 7.2   # uç duvarlardaki kemerli pencere: yarı en, taban, yükseklik
KAPI, KAPI_H = 22.4, 9.35     # kapının yarı eni (sekiz kanat, 5,6 m) ve yüksekliği


def tepe(x): return E + RZ * math.sqrt(max(0.0, 1 - (x / W) ** 2))
def lun(x): return LUN_Z + LUN_H * math.sqrt(max(0.0, 1 - (x / LUN_W) ** 2)) if abs(x) < LUN_W else LUN_Z


CREAM_W = G(hx('#efe9d9'), 0.10)
PLANK = G(hx('#efe9da'), 0.10)
TIMBER, TIMBER_D = G(hx('#d2a779'), 0.24), G(hx('#a37d58'), 0.20)
SAGE, SAGE_D, SAGE_L = G(hx('#7ba394'), 0.34), G(hx('#54786c'), 0.30), G(hx('#a9c4b8'), 0.30)
STONE = G(hx('#b3aea3'), 0.12)
LEAF, LEAF_D = G(hx('#7a9e93'), 0.36), G(hx('#557870'), 0.36)
FRAME = G(hx('#4a605b'), 0.36)
WH = G(hx('#eee9dc'), 0.32)
BRS = G(hx('#c9a35a'), 0.80)
GALV = G(hx('#a9b1b0'), 0.62)
CRANE = G(hx('#dba544'), 0.38)
PLAKA = G(hx('#75827e'), 0.45)
# Sandık ve tezgâh ahşabı: hangar_esya.py'ninkinden daha soluk, eskimiş
WOOD, WOOD_D, WOOD_L = hx('#a98a66'), hx('#7c644a'), hx('#bfa582')


def quad(p, col, uv=None): add(p, [(0, 1, 2, 3)], col, uv)


def somun(p, n, r=0.035, h=0.03, col=GALV):
    """Altı köşe somun: p noktasında, n yönüne bakar."""
    q = Vector(n).to_track_quat('Z', 'Y').to_euler()
    with into('ayrinti'):
        with at(*p):
            with malz(M_METAL): lathe([(r, 0), (r * 0.92, h), (0, h * 1.05)], 6, col, rx=q.x, ry=q.y, rz=q.z)


# ------------------------------------------------------------------ salon
def kemer_yolu(d):
    """Kemerin yolu: yerden kalkar, tepeyi aşar. d: dış yüzden içeri uzaklığın payı (0 dış, 1 iç yüz). (x, z, boy)"""
    N, DIP = 48, 5
    p = [(W - DEP * d, E * k / DIP) for k in range(DIP)]
    for k in range(N + 1):
        t = math.pi * k / N
        c, s = math.cos(t), math.sin(t)
        n = Vector((c / W, s / RZ)).normalized()
        q = Vector((W * c, E + RZ * s)) - n * (DEP * (1 - 0.14 * s) * d)
        p.append((q.x, q.y))
    p += [(-(W - DEP * d), E * k / DIP) for k in reversed(range(DIP))]
    return p


def kaburga(y, bas, son):
    """Tutkal ahşap kemer: katmanlar yay boyunca akar; eklerinde ve ayağında çelik levha, somunlar."""
    hw = 0.27
    yol = [kemer_yolu(j / 3) for j in range(4)]
    boy = [0.0]
    for a, b in zip(yol[2], yol[2][1:]): boy.append(boy[-1] + math.dist(a, b))
    kay = rnd.random() * 3
    with malz(M_KEMER):
        for i in range(len(boy) - 1):
            for j in range(3):
                a, b, c, d = yol[j][i], yol[j][i + 1], yol[j + 1][i + 1], yol[j + 1][i]
                uv = [(boy[i] + kay, DEP * j / 3), (boy[i + 1] + kay, DEP * j / 3), (boy[i + 1] + kay, DEP * (j + 1) / 3), (boy[i] + kay, DEP * (j + 1) / 3)]
                if not bas: quad([(q[0], y - hw, q[1]) for q in (a, b, c, d)], TIMBER, uv)
                if not son: quad([(q[0], y + hw, q[1]) for q in (d, c, b, a)], TIMBER, uv[::-1])
            c, d = yol[3][i + 1], yol[3][i]
            quad([(d[0], y - hw, d[1]), (c[0], y - hw, c[1]), (c[0], y + hw, c[1]), (d[0], y + hw, d[1])], mul(TIMBER, 0.96),
                 [(boy[i] + kay, 0.31), (boy[i + 1] + kay, 0.31), (boy[i + 1] + kay, 0.352), (boy[i] + kay, 0.352)])
    # ek levhaları: ayakta, saçakta ve omuzlarda
    for f, en in ((2.4, 0.62), (0.0, 0.0), (0.155, 1.1), (0.31, 1.1), (0.69, 1.1), (0.845, 1.1)):
        if not en: continue
        yanlar = [(s, None) for s in (-1, 1)] if f == 2.4 else [(1, f)]
        for s, t in yanlar:
            if t is None: p, tx = Vector((s * (W - DEP * 0.5), 2.0)), Vector((0, 1))
            else:
                a = math.pi * t
                n = Vector((math.cos(a) / W, math.sin(a) / RZ)).normalized()
                p = Vector((W * math.cos(a), E + RZ * math.sin(a))) - n * DEP * 0.47
                tx = Vector((-n.y, n.x))
            nn = Vector((-tx.y, tx.x))
            for sy in ([1] if bas else [-1] if son else [-1, 1]):
                yy = y + sy * (hw + 0.012)
                q = [p + tx * (u * en) + nn * (v * 0.36) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                with malz(M_CELIK): beam((*(p - tx * en), yy)[:1] + (yy, (p - tx * en).y), ((p + tx * en).x, yy, (p + tx * en).y), 0.66, 0.024, PLAKA, (0, 1, 0), caps=True)
                for u in (-0.80, -0.40, 0.40, 0.80):
                    for v in (-0.22, 0.22):
                        c = p + tx * (u * en) + nn * v
                        somun((c.x, yy + sy * 0.012, c.y), (0, sy, 0), 0.042, 0.035)


def tonoz():
    """Boyalı lambalı tahta kaplama (tahtalar mahyaya koşut), mertekler ve askıları, tepe penceresi, çapraz gergiler."""
    N = 72
    boy = [0.0]
    for k in range(N): boy.append(boy[-1] + math.dist((W * math.cos(math.pi * k / N), RZ * math.sin(math.pi * k / N)), (W * math.cos(math.pi * (k + 1) / N), RZ * math.sin(math.pi * (k + 1) / N))))
    with malz(M_TAHTA):
        for b in range(10):
            y0, y1 = RIBS[b], RIBS[b + 1]
            for k in range(N):
                t0, t1 = math.pi * k / N, math.pi * (k + 1) / N
                x0, x1 = W * math.cos(t0), W * math.cos(t1)
                if max(abs(x0), abs(x1)) <= SKY_X + 0.75 and abs(y0 + y1) / 2 < SKY_Y: continue
                z0, z1 = E + RZ * math.sin(t0), E + RZ * math.sin(t1)
                quad([(x0, y1, z0), (x0, y0, z0), (x1, y0, z1), (x1, y1, z1)], PLANK, [(y1 + b, boy[k]), (y0 + b, boy[k]), (y0 + b, boy[k + 1]), (y1 + b, boy[k + 1])])
    for k in range(1, 16):
        t = math.pi * k / 16
        if abs(W * math.cos(t)) < SKY_X + 1: continue
        r = 0.30
        n = Vector((math.cos(t) / W, math.sin(t) / RZ)).normalized()
        x, z = W * math.cos(t) - n.x * r, E + RZ * math.sin(t) - n.y * r
        for b in range(10):
            # Köşe ışıklı: kemere değen uçlar karanlık pişer, ara köşeler olmasa bütün mertek kara kalırdı
            ys = [RIBS[b] + q for q in (0.27, 0.8, BAY / 2, BAY - 0.8, BAY - 0.27)]
            col = jit(TIMBER_D, 0.05)
            with into('ince'):
                with malz(M_KERESTE):
                    for ya, yb in zip(ys, ys[1:]): beam((x, ya, z), (x, yb, z), 0.18, 0.42, col, (n.x, 0, n.y))
            with into('ayrinti'):
                for yy, sy in ((ys[0], 1), (ys[-1], -1)):
                    beam((x - n.x * 0.01, yy + sy * 0.07, z - n.y * 0.01), (x - n.x * 0.01, yy + sy * 0.085, z - n.y * 0.01), 0.24, 0.50, FRAME, (n.x, 0, n.y), caps=True)
    # tepe penceresi: çelik kasa, camın ızgarası, su oluğu
    zt = tepe(SKY_X)
    with malz(M_CELIK):
        for s in (-1, 1):
            box(0.20, 2 * SKY_Y, 1.05, WH, s * (SKY_X + 0.14), 0, zt - 0.40)
            box(2 * SKY_X + 0.5, 0.20, 1.05, WH, 0, s * (SKY_Y - 0.05), zt - 0.40)
            box(0.30, 2 * SKY_Y, 0.12, FRAME, s * (SKY_X + 0.10), 0, zt - 0.52)
            box(2 * SKY_X + 0.5, 0.30, 0.12, FRAME, 0, s * (SKY_Y - 0.05), zt - 0.52)
            box(0.85, 2 * SKY_Y, 0.06, PLANK, s * (SKY_X + 0.62), 0, tepe(SKY_X + 0.62) + 0.01)
    with into('cam'): quad([(-SKY_X, -SKY_Y, zt + 0.52), (-SKY_X, SKY_Y, zt + 0.52), (SKY_X, SKY_Y, zt + 0.52), (SKY_X, -SKY_Y, zt + 0.52)], (1, 1, 1))
    with into('ince'):
        n = 40
        for k in range(1, n):
            y = -SKY_Y + 2 * SKY_Y * k / n
            beam((-SKY_X, y, zt + 0.44), (SKY_X, y, zt + 0.44), 0.05 if k % 5 else 0.12, 0.13 if k % 5 else 0.26, WH)
        for x in (-SKY_X / 2, 0, SKY_X / 2): beam((x, -SKY_Y, zt + 0.38), (x, SKY_Y, zt + 0.38), 0.08, 0.20, WH)
    # gergi çubukları: uç gözlerde ve ortada çapraz, ortalarında germe halkası
    with into('ayrinti'):
        for b in (0, 3, 6, 9):
            for s in (-1, 1):
                for t0, t1 in ((0.03, 0.155), (0.17, 0.30)):
                    a, c = [Vector(((W - 0.95) * math.cos(math.pi * t) * s, 0, E + (RZ - 0.95) * math.sin(math.pi * t))) for t in (t0, t1)]
                    ya, yb = RIBS[b] + 0.3, RIBS[b + 1] - 0.3
                    for p, q in (((a.x, ya, a.z), (c.x, yb, c.z)), ((a.x, yb, a.z), (c.x, ya, c.z))): tube([p, Vector(p).lerp(Vector(q), 0.5), q], 0.022, GALV, 5)
                    m = (a + c) / 2
                    with at(m.x, (ya + yb) / 2, m.z, rx=DEG(90)): lathe([(0.10, -0.03), (0.15, -0.03), (0.15, 0.03), (0.10, 0.03), (0.10, -0.03)], 12, GALV)


def duvar_yan(s):
    """Yan duvar: beton süpürgelik, altı yeşil boyalı tuğla, her gözde demir doğramalı pencere, altında radyatör, boydan boya borular."""
    x = s * W
    nv = (-s, 0, 0)

    def q(y0, y1, z0, z1, col, o=0.0):
        xx = x - s * o
        p = [(xx, y0, z0), (xx, y1, z0), (xx, y1, z1), (xx, y0, z1)]
        uv = [(a, b) for _, a, b in p]
        quad(p if s < 0 else p[::-1], col, uv if s < 0 else uv[::-1])

    w0, w1, za, zb = 1.05, BAY - 1.05, 3.30, 7.70
    YES = 2.55
    for b in range(10):
        y0 = RIBS[b]
        ym = y0 + BAY / 2
        with malz(M_BETON): box(0.24, BAY, 0.40, STONE, x - s * 0.12, ym, 0, skip='b')
        with malz(M_TUGLA):
            q(y0, y0 + BAY, 0.40, YES, SAGE)
            q(y0, y0 + BAY, YES, YES + 0.075, SAGE_D)
            q(y0, y0 + BAY, YES + 0.075, za, CREAM_W)
            q(y0, y0 + BAY, zb, E + 0.02, CREAM_W)
            q(y0, y0 + w0, za, zb, CREAM_W)
            q(y0 + w1, y0 + BAY, za, zb, CREAM_W)
            # ayaklar: kemerin iki yanında çıkıntı
            for a, c in ((0.27, 0.62), (BAY - 0.62, BAY - 0.27)):
                for z0, z1, col in ((0.40, YES, SAGE), (YES, YES + 0.075, SAGE_D), (YES + 0.075, E - 0.1, CREAM_W)): box(0.26, c - a, z1 - z0, col, x - s * 0.13, y0 + (a + c) / 2, z0, skip='bt')
        # pencerenin dişi
        d = 0.46
        X = x + s * d
        with malz(M_SIVA):
            for yy, r in ((y0 + w0, 1), (y0 + w1, -1)):
                p = [(x, yy, za), (X, yy, za), (X, yy, zb), (x, yy, zb)]
                quad(p if (s * r) < 0 else p[::-1], mul(CREAM_W, 0.97), [(q_[0], q_[2]) for q_ in (p if (s * r) < 0 else p[::-1])])
            for zz, r in ((za, 1), (zb, -1)):
                p = [(x, y0 + w0, zz), (X, y0 + w0, zz), (X, y0 + w1, zz), (x, y0 + w1, zz)]
                quad(p if (s * r) > 0 else p[::-1], mul(CREAM_W, 0.97), [(q_[1], q_[0]) for q_ in (p if (s * r) > 0 else p[::-1])])
        with malz(M_BETON):
            box(0.40, w1 - w0 + 0.36, 0.13, STONE, x - s * 0.08, ym, za - 0.13)
            box(0.10, w1 - w0 + 0.60, 0.34, STONE, x - s * 0.05, ym, zb)
        with into('cam'):
            p = [(X, y0 + w0, za), (X, y0 + w1, za), (X, y0 + w1, zb), (X, y0 + w0, zb)]
            quad(p if s < 0 else p[::-1], (1, 1, 1))
        with into('ince'):
            Xi = X - s * 0.06
            for k in range(7):
                yy = y0 + w0 + (w1 - w0) * k / 6
                beam((Xi, yy, za), (Xi, yy, zb), 0.12 if k in (0, 6) else 0.045, 0.09, FRAME, nv)
            for k in range(7):
                zz = za + (zb - za) * k / 6
                beam((Xi, y0 + w0, zz), (Xi, y0 + w1, zz), 0.12 if k in (0, 6) else 0.045, 0.09, FRAME, nv)
            # açılan kanat: ortadaki iki göz, kolu
            ya, yb = y0 + w0 + (w1 - w0) / 3, y0 + w0 + (w1 - w0) * 2 / 3
            zc, zd = za + (zb - za) / 2, za + (zb - za) * 5 / 6
            for a_, b_ in (((ya, zc), (yb, zc)), ((ya, zd), (yb, zd)), ((ya, zc), (ya, zd)), ((yb, zc), (yb, zd))): beam((Xi - s * 0.05, *a_), (Xi - s * 0.05, *b_), 0.075, 0.07, FRAME, nv)
        with into('ayrinti'):
            tube([(Xi - s * 0.08, ym, zc), (Xi - s * 0.22, ym, zc - 0.10), (x - s * 0.12, ym, zc - 1.1), (x - s * 0.12, ym, za + 0.05)], 0.012, BRS, 4)
            # radyatör
            n = 15
            for k in range(n):
                yy = ym - 1.05 + 2.1 * k / (n - 1)
                with malz(M_CELIK):
                    box(0.20, 0.085, 0.80, WH, x - s * 0.27, yy, 0.52)
                    box(0.13, 0.095, 0.70, mul(WH, 0.9), x - s * 0.27, yy, 0.57)
            with malz(M_METAL): beam((x - s * 0.27, ym - 1.3, 0.60), (x - s * 0.27, ym + 1.3, 0.60), 0.05, 0.05, GALV)
            for e in (-1, 1):
                tube([(x - s * 0.27, ym + e * 1.3, 0.60), (x - s * 0.30, ym + e * 1.42, 0.50), (x - s * 0.30, ym + e * 1.42, 0.30)], 0.028, GALV, 6)
                cyl(0.055, 0.07, G(RED, 0.4), x - s * 0.27, ym + 1.36, 0.60, 8, rx=DEG(90))
    # borular ve kablo kanalı boydan boya
    with into('ince'):
        for z, r, col in ((0.30, 0.055, GALV), (0.17, 0.055, GALV)):
            pts = [(x - s * 0.32, -L + 0.4 + (2 * L - 0.8) * k / 20, z) for k in range(21)]
            with malz(M_METAL): tube(pts, r, col, 7)
        with malz(M_CELIK):
            for k in range(20):
                a, c = -L + 0.35 + (2 * L - 0.7) * k / 20, -L + 0.35 + (2 * L - 0.7) * (k + 1) / 20
                beam((x - s * 1.30, a, 8.05), (x - s * 1.30, c, 8.05), 0.30, 0.07, GALV)
                if k % 2 == 0: beam((x - s * 1.52, a, 8.30), (x - s * 1.52, c, 8.30), 0.14, 0.14, G(RED, 0.4))
                else: beam((x - s * 1.52, a, 8.30), (x - s * 1.52, c, 8.30), 0.14, 0.14, G(mul(RED, 0.96), 0.4))
    with into('ayrinti'):
        for y in RIBS[1:-1]:
            beam((x - s * 1.16, y, 7.96), (x - s * 1.66, y, 7.96), 0.09, 0.07, FRAME)
            with malz(M_CELIK): box(0.16, 0.34, 0.46, G(hx('#9aa5a2'), 0.36), x - s * (DEP + 0.08), y, 1.30 + 1.6)
            tube([(x - s * (DEP + 0.06), y + 0.08, 3.36), (x - s * (DEP + 0.05), y + 0.08, 8.0)], 0.02, GALV, 5)


def duvar_uc(s):
    """Uç duvar (s = 1 arka: kapı; −1 ön: galeri ve amblem). Üstte kemerli büyük pencere."""
    y = s * L

    def q(pts, col, o=0.0):
        p = [(x, y - s * o, z) for x, z in pts]
        quad(p[::-1] if s < 0 else p, col, list(pts)[::-1] if s < 0 else list(pts))

    N = 66
    kapi = KAPI + 0.35 if s > 0 else 0.0
    KIR = 9.55       # kat kirişinin altı
    with malz(M_TUGLA):
        for sg in (-1, 1):
            a, c = sorted((sg * kapi, sg * W))
            n = 6 if kapi else 12
            for k in range(n):
                x0, x1 = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
                q([(x0, 0.40), (x1, 0.40), (x1, 2.55), (x0, 2.55)], SAGE)
                q([(x0, 2.55), (x1, 2.55), (x1, 2.625), (x0, 2.625)], SAGE_D)
                q([(x0, 2.625), (x1, 2.625), (x1, KIR), (x0, KIR)], CREAM_W)
        xs = [-W + (W - LUN_W) * k / 14 for k in range(14)] + [-LUN_W + 2 * LUN_W * k / N for k in range(N + 1)] + [LUN_W + (W - LUN_W) * k / 14 for k in range(1, 15)]
        for x0, x1 in zip(xs, xs[1:]):
            ic = abs(x0 + x1) / 2 < LUN_W
            t0, t1 = max(tepe(x0), KIR), max(tepe(x1), KIR)
            q([(x0, lun(x0) if ic else KIR), (x1, lun(x1) if ic else KIR), (x1, t1 + 0.05), (x0, t0 + 0.05)], CREAM_W)
        q([(-LUN_W, KIR), (LUN_W, KIR), (LUN_W, LUN_Z), (-LUN_W, LUN_Z)], CREAM_W)
    d = 0.55
    for k in range(N):
        x0, x1 = -LUN_W + 2 * LUN_W * k / N, -LUN_W + 2 * LUN_W * (k + 1) / N
        a0, a1 = lun(x0), lun(x1)
        p = [(x0, y, a0), (x1, y, a1), (x1, y + s * d, a1), (x0, y + s * d, a0)]
        with malz(M_SIVA): quad(p if s < 0 else p[::-1], mul(CREAM_W, 0.96))
        with into('cam'):
            p = [(x0, y + s * d, LUN_Z), (x1, y + s * d, LUN_Z), (x1, y + s * d, a1), (x0, y + s * d, a0)]
            quad(p[::-1] if s < 0 else p, (1, 1, 1))
    with malz(M_BETON):
        box(2 * LUN_W + 0.5, d + 0.22, 0.16, STONE, 0, y + s * (d - 0.22) / 2, LUN_Z - 0.16)
        for sg in (-1, 1):
            w = W - kapi
            box(w, 0.24, 0.40, STONE, sg * (kapi + W) / 2, y - s * 0.12, 0, skip='b')
    # kat kirişi: I kesitli çelik, üstünde ahşap yastık, somunlar
    with malz(M_CELIK):
        box(2 * W, 0.40, 0.05, FRAME, 0, y - s * 0.22, KIR - 0.02)
        box(2 * W, 0.40, 0.05, FRAME, 0, y - s * 0.22, KIR + 0.62)
        box(2 * W, 0.06, 0.60, mul(FRAME, 1.12), 0, y - s * 0.22, KIR + 0.03)
        for k in range(23): box(0.04, 0.34, 0.60, FRAME, -W + 2 * W * (k + 0.5) / 23, y - s * 0.22, KIR + 0.03)
    # kemerli pencerenin doğraması: dikmeler, yatay kayıtlar, dış kasa
    with into('ince'):
        Y = y + s * 0.44
        n = 18
        for k in range(1, n):
            x = -LUN_W + 2 * LUN_W * k / n
            beam((x, Y, LUN_Z), (x, Y, lun(x)), 0.17 if k % 3 == 0 else 0.07, 0.20 if k % 3 == 0 else 0.10, FRAME, (0, 1, 0))
        for j in range(1, 6):
            z = LUN_Z + LUN_H * j / 6.4
            xm = LUN_W * math.sqrt(1 - ((z - LUN_Z) / LUN_H) ** 2)
            m = 12
            for k in range(m): beam((-xm + 2 * xm * k / m, Y, z), (-xm + 2 * xm * (k + 1) / m, Y, z), 0.15 if j == 3 else 0.07, 0.10, FRAME, (0, 1, 0))
        pts = [(LUN_W * 0.992 * math.cos(math.pi * k / 56), Y, LUN_Z + LUN_H * 0.985 * math.sin(math.pi * k / 56)) for k in range(57)]
        for a, b in zip(pts, pts[1:]): beam(a, b, 0.20, 0.16, FRAME, (0, 1, 0))
        beam((-LUN_W, Y, LUN_Z + 0.08), (LUN_W, Y, LUN_Z + 0.08), 0.18, 0.16, FRAME, (0, 1, 0))


def kapilar():
    """Arkadaki kapalı sürme kapı: sekiz çelik kanat; oluklu sac, köşebent çerçeve, cam bandı, büyük kanat numarası, altta teker ve ray."""
    y = L
    # üst ray kutusu, yan dikmeler, arkası
    with malz(M_CELIK):
        box(2 * KAPI + 1.6, 0.62, 0.42, FRAME, 0, y - 0.46, KAPI_H - 0.22)
        box(2 * KAPI + 1.6, 0.10, 0.62, mul(FRAME, 1.15), 0, y - 0.80, KAPI_H - 0.32)
        for s in (-1, 1): box(0.62, 0.70, KAPI_H, FRAME, s * (KAPI + 0.32), y - 0.36, 0, skip='b')
        box(2 * KAPI + 0.6, 0.1, KAPI_H, FRAME, 0, y + 0.60, 0, skip='b')
    n = 8
    w = 2 * KAPI / n
    za, zb = 5.55, 8.05       # cam bandı
    for k in range(n):
        cx = -KAPI + w * (k + 0.5)
        yy = y - (0.05 if k % 2 else 0.31)
        hw = w / 2 + 0.06
        col = LEAF if k % 2 else mul(LEAF, 1.05)
        with malz(M_CELIK):
            # sac panolar: iki yatay kayıtla üçe bölünür
            for z0, z1 in ((0.62, 2.62), (2.84, za - 0.22), (zb + 0.20, KAPI_H - 0.30)):
                corr((cx - hw + 0.2, yy + 0.07, 0), (cx + hw - 0.2, yy + 0.07, 0), z0 - 0.04, z1 + 0.04, col, 0.36, 0.05, (0, -1, 0))
            # çerçeve: köşebentler (gövde + kulak)
            for x in (cx - hw + 0.11, cx, cx + hw - 0.11):
                box(0.20 if x != cx else 0.12, 0.10, KAPI_H - 0.32, LEAF_D, x, yy, 0.12, skip='b')
                box(0.05, 0.15, KAPI_H - 0.32, mul(LEAF_D, 1.1), x + (0.075 if x < cx else -0.075 if x > cx else 0), yy - 0.07, 0.12, skip='b')
            for z, h in ((0.36, 0.26), (2.62, 0.22), (za - 0.22, 0.22), (zb, 0.20), (KAPI_H - 0.42, 0.22)):
                box(2 * hw - 0.3, 0.09, h, LEAF_D, cx, yy, z)
                box(2 * hw - 0.3, 0.15, 0.04, mul(LEAF_D, 1.1), cx, yy - 0.07, z)
            # alt eteğe ikaz şeridi
            hazard(cx - hw + 0.02, cx + hw - 0.02, yy - 0.055, 0.12, 0.38, 0.02, 0.42)
        with into('cam'): quad([(cx - hw, yy + 0.08, za), (cx + hw, yy + 0.08, za), (cx + hw, yy + 0.08, zb), (cx - hw, yy + 0.08, zb)], (1, 1, 1))
        with into('ince'):
            m = 8
            for i in range(1, m): beam((cx - hw + 2 * hw * i / m, yy + 0.02, za), (cx - hw + 2 * hw * i / m, yy + 0.02, zb), 0.05 if i != m // 2 else 0.12, 0.08, LEAF_D, (0, 1, 0))
            for i in range(1, 4): beam((cx - hw, yy + 0.02, za + (zb - za) * i / 4), (cx + hw, yy + 0.02, za + (zb - za) * i / 4), 0.05, 0.08, LEAF_D, (0, 1, 0))
            # çapraz lamalar: alt panoların önünde
            for e in (-1, 1):
                a = cx + (e - 1) * hw / 2 + 0.16
                c = cx + (e + 1) * hw / 2 - 0.16
                for (p, q_) in (((a, 0.64), (c, 2.60)), ((a, 2.60), (c, 0.64))): beam((p[0], yy - 0.02, p[1]), (q_[0], yy - 0.02, q_[1]), 0.09, 0.02, mul(LEAF_D, 1.15), (0, 1, 0))
            # üst makaralar, alt tekerler
            for e in (-1, 1):
                X = cx + e * (hw - 0.75)
                with malz(M_METAL): cyl(0.17, 0.10, GALV, X, yy - 0.03, KAPI_H + 0.02, 14, rx=DEG(90))
                with malz(M_CELIK): box(0.46, 0.16, 0.30, FRAME, X, yy - 0.10, 0.10, skip='b')
                with malz(M_METAL): cyl(0.15, 0.06, GALV, X, yy - 0.17, 0.155, 14, rx=DEG(90))
        with into('ayrinti'):
            # köşe levhaları, somunlar
            for x in (cx - hw + 0.11, cx, cx + hw - 0.11):
                for z in (0.49, 2.73, za - 0.11, zb + 0.10):
                    for ex, ez in ((-0.05, 0.05), (0.05, -0.05)) if x == cx else ((-0.06, 0.07), (0.06, 0.07), (-0.06, -0.07), (0.06, -0.07)): somun((x + ex, yy - 0.05, z + ez), (0, -1, 0), 0.022, 0.018, mul(LEAF_D, 1.35))
            # tutamak ve sürgü
            hx_ = cx + (hw - 0.36) * (1 if k % 2 else -1)
            with malz(M_METAL): tube([(hx_, yy - 0.06, 1.0), (hx_, yy - 0.20, 1.05), (hx_, yy - 0.20, 1.75), (hx_, yy - 0.06, 1.80)], 0.022, BRS, 6)
        with malz(M_CELIK): yazi(str(k + 1), 1.35, G(hx('#dcd8c6'), 0.30), cx - hw / 2, yy - 0.012, 3.46)
    # küçük insan kapısı: üçüncü kanatta
    cx = -KAPI + w * 5.5 - w / 4 + 0.03
    yy = y - 0.05
    with malz(M_CELIK):
        box(1.12, 0.10, 2.16, mul(LEAF, 1.12), cx, yy - 0.05, 0.40)
        for x in (-0.60, 0.60): box(0.09, 0.14, 2.22, LEAF_D, cx + x, yy - 0.06, 0.38)
        box(1.29, 0.14, 0.09, LEAF_D, cx, yy - 0.06, 2.55)
        box(0.46, 0.115, 0.46, FRAME, cx, yy - 0.05, 1.72)
    with into('ayrinti'):
        with malz(M_METAL): box(0.16, 0.05, 0.03, BRS, cx + 0.40, yy - 0.14, 1.42)
    # yerdeki ray
    with into('ince'):
        with malz(M_METAL):
            for yr in (y - 0.05, y - 0.31):
                for k in range(16): box(2 * KAPI / 16, 0.07, 0.035, GALV, -KAPI + 2 * KAPI * (k + 0.5) / 16, yr - 0.14, 0, skip='b')


LAMPS = [(sx * x, y, 14.2 if x < 12 else 11.2) for y in (-27.0, -13.5, 0.0, 13.5, 27.0) for x in (8.6, 21.6) for sx in (-1, 1)]
UPS = [(s * (W - 0.86), y + d, s) for y in RIBS for s in (-1, 1) for d in (-0.68, 0.68) if abs(y + d) < L]


def lambalar():
    for x, y, z in LAMPS:
        with into('ince'):
            with malz(M_METAL): cyl(0.03, tepe(x) - z - 0.8, FRAME, x, y, z + 0.8, 6, caps=False)
            with malz(M_CELIK):
                lathe([(0.0, 1.02), (0.15, 0.98), (0.16, 0.66), (0.23, 0.60), (0.24, 0.50), (0.42, 0.43), (0.74, 0.20), (0.94, 0.02), (0.95, -0.03), (0.90, -0.02)][::-1], 18, SAGE_D, x, y, z)
                lathe([(0.24, 0.42), (0.90, -0.01)], 18, WH, x, y, z - 0.004)
        with into('ayrinti'):
            for k in range(3):
                a = TAU * k / 3
                tube([(x + 0.92 * math.cos(a), y + 0.92 * math.sin(a), z + 0.02), (x + 0.10 * math.cos(a), y + 0.10 * math.sin(a), z + 1.25)], 0.010, GALV, 3)
            tube([(x + 0.5 * math.cos(TAU * k / 12), y + 0.5 * math.sin(TAU * k / 12), z - 0.03) for k in range(12)], 0.010, GALV, 3, True)
        with into('lamba'): lathe([(0.66, 0.10), (0.0, 0.10)][::-1], 20, (1, 1, 1), x, y, z)
    for x, y, s in UPS:
        with into('ince'): lathe([(0.17, 0.0), (0.17, 0.10), (0.13, 0.12)], 12, FRAME, x, y, 0)
        with into('dip'): lathe([(0.13, 0.105), (0.0, 0.105)], 12, (1, 1, 1), x, y, 0)


def zemin():
    buck('zemin')
    add([(-W, -L, 0), (W, -L, 0), (W, L, 0), (-W, L, 0)], [(0, 1, 2, 3)], hx('#b9b6ac'))


def oku(ad): exec(compile(open(os.path.join(KOK, ad), encoding='utf-8').read(), ad, 'exec'), globals())


oku('vitrin_esya.py')

if MODE == 'paket': oku('vitrin_paket.py')
else:
    buck('govde')
    with dens(0.9):
        for i, y in enumerate(RIBS):
            with into('ince'): kaburga(y, i == 0, i == len(RIBS) - 1)
            for s in (-1, 1):
                # beton ayak, taban levhası, saplamalar
                with malz(M_BETON):
                    box(1.62, 1.02, 0.85, STONE, s * (W - 0.72), y, 0, skip='b')
                    box(1.70, 1.10, 0.08, mul(STONE, 1.08), s * (W - 0.72), y, 0.85)
                with malz(M_CELIK): box(1.34, 0.80, 0.05, FRAME, s * (W - 0.60), y, 0.93)
                for dx in (0.14, 1.12):
                    for dy in (-0.33, 0.33): somun((s * (W - dx), y + dy, 0.98), (0, 0, 1), 0.05, 0.06)
    with dens(0.55): tonoz()
    with dens(1.0):
        for s in (-1, 1): duvar_yan(s)
        for s in (-1, 1): duvar_uc(s)
    with dens(1.2): kapilar()
    lambalar()
    vinc_kopru()
    galeri()
    atolye()
    yakin_kur()
    zemin()
    oku('vitrin_pisir.py')
