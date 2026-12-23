# M3 yarım paletli şasi: M13 ve M16 çok namlulu uçaksavar araçlarının (MGMC) ortak gövdesi ve yürüyüş takımı (2026-12-22).
# Kaynaklar (ref/m16/kaynak.txt): TM 9-710 (23 Şubat 1944): ölçü tablosu s. 20-21 (dingil mesafesi 135 1/2 in, iz 63 13/16 in,
# 8.25-20 lastik, 20x7 jant, çeki kancası 28 in, uzunluk vinçle 256 in), şekil 22-23 ve 47 (M16), şekil 120 (boji: gergi tekerleği,
# gergi yayı, volüt yay, üst makara, egzoz borusu, boji çerçevesi, kol, "crab"), şekil 121 (palet: kılavuz levhaları, somun ve
# pul, lastik bant), §116-117 (bant palet: çelik halatlı lastik, iç ortada cıvatalı kılavuz levhaları, dış yüzde basma dişleri;
# üst makara ile gergi arasında 3/4 in sarkma), §136 (tahrik dişlisi: iç flanş, dişli levha, dış flanş), §27-31 yükleme listesi.
# AFV Database M3 sayfası: palet 12 in en, 4 in adım, 58 adım, 46,75 in yere basma, 18 dişli tahrik dişlisi.
# Fotoğraflar: TM 9-2800 (M16 sağ ön), Collings Foundation (sol yan, yürüyüş takımı), Rétromobile 2015 (sağ ön), TM şeması
# (m16limits33: yan profil). Ölçüler fotoğraflardan yol tekerleği (12 in) ve palet uzunluğuyla ölçeklendi; tahminler plan.md'de.
# Eksenler: x sol (+x aracın solu, sürücü solda), y yukarı, z ileri. Bu modül "gövde ekseninde" kurar: zh = 0 bojinin ortası
# (dingil mesafesi bunun önündedir); araç modülü dönüş ekseninin zh'sini (Opt.zm) verir, oyun z = zh - zm.
import math
import random
from toplar_kit import *
import toplar_kit as _K

# Küçük pahlar (4 mm ve altı) geometride kurulmaz (2026-12-23): her pah şeridi UV'de ayrı bir ada olur ve adaların payı dokuyu
# yer (M16'da 21 bin adanın 2.500'ü pahlardandı; doluluk %21,8). Kenar yuvarlatmayı pişirmenin Bevel düğümü zaten yapar (BEVEL).
# Kitin bütün biçimleri bevel_bm'den geçtiği için tek yerden: bu modülü içe aktaran araç sürecinde geçerli, kitin dosyası değişmez.
BEV_MIN = 0.0045
_bevel_bm = _K.bevel_bm


def _bevel_min(bm, off, *a, **k):
    if off < BEV_MIN:
        return
    return _bevel_bm(bm, off, *a, **k)


_K.bevel_bm = _bevel_min

# ---------------------------------------------------------------- ölçüler (m)
T = 0.00635            # 1/4 in yan ve arka zırh
TF = 0.0127            # 1/2 in ön cam zırhı ve radyatör zırhı
XS = 0.965             # gövde yan levhasının dış yüzü
TOP = 1.67             # sabit yan duvarın üstü (paneller katlı)
BOT = 1.03             # yan levhanın palet üstündeki alt kenarı
FLOOR = 0.88           # savaş bölmesi döşemesinin üstü
SHELF = 1.06           # palet üstü rafın (sponson) üstü
XI = 0.62              # raf iç duvarı
ZR = -1.64             # arka levhanın dış yüzü
ZD = 1.22              # kapı direği (savaş bölmesinin önü)
ZW = 2.11              # ön cam tabanı
ZC = 2.57              # yan kaportanın (bidon levhası) önü
ZF = 3.67              # radyatör zırhının önü
ZA = 3.442             # ön dingil (dingil mesafesi 135,5 in)
PANEL_H = 0.28         # katlanır panelin boyu (tahmin)
DIP_H = 0.14           # panel oyuğunun derinliği (TM 9-710 §3k; tahmin)
HOOD_T0, HOOD_T1 = 1.55, 1.45   # kaput üstü: arkada, önde
CAB_FL = 0.90          # kabin döşemesi

# palet ve tekerlekler
XT = 0.81              # palet ve ön tekerlek ortası (iz 63 13/16 in)
TW = 0.305             # palet eni (12 in)
TP = 0.1016            # palet adımı (4 in)
NP = 58                # adım sayısı
NEU = 0.011            # halat çizgisi: bandın iç yüzünden
BODY = 0.022           # bant kalınlığı (dişler hariç)
LUG = 0.012            # basma dişi
Y_IN = LUG + BODY      # alt kolda bandın iç yüzü
RW_R = 0.1525          # yol tekerleği (12 in)
RW_Y = Y_IN + RW_R
RW_Z = (-0.594, -0.220, 0.220, 0.594)
SP_Z, SP_Y = 0.98, 0.65
SP_P = 18 * TP / (2 * math.pi)  # tahrik dişlisi adım dairesi (18 diş)
SP_R = SP_P - NEU                # flanş (bandın iç yüzü)
ID_Y, ID_R = 0.505, 0.258
UR_Z, UR_Y, UR_R = 0.0, 0.78, 0.075
SAG1, SAG2 = 0.012, 0.019        # üst kol sarkması: dişli-makara, makara-gergi (3/4 in)
FW_R, FW_W = 0.475, 0.22         # ön lastik (8.25-20, yüklü)

RUB = RUBBER_C
TRACK_R = 0x1E1F1F     # palet bandı (boya kancası tekerlek lastiğinden ayırır)
TRK = 0x3A3C3D         # kılavuz levhaları (döküm çelik)
HAND = 0x544F3E        # elle aşınan yerler (tutamak, basamak, kapı kolu): boya kancası bulur
HINGE = 0x544F3F       # menteşeler: altlarında pas akıntısı
WOODH = 0x7A6446       # sap ahşabı
GALV = 0x7E817E        # galvaniz kova


def lerp(a, b, t):
    return a + (b - a) * t


def inside(q, poly, m=0.0):
    """q (2B) çokgenin içinde ve kenarlara en az m uzakta mı."""
    x, y = q
    c = False
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2)) if L2 > 0 else 0.0
        if (x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2 < m * m:
            return False
    return c


def dist2(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


# ---------------------------------------------------------------- bağlantı elemanları (aa76'daki gibi: somun yüzeyden normal boyunca)
def nut(g, c, normal, s, h=None, col=None, cls=PAINT, washer=False, lvl=2):
    """Altı köşe somun (s: anahtar ağzı): pahlı üst, altı açık (yüzeye oturur; 30 üçgen); istenirse pul (30 üçgen). Pah 22° eğik:
    tepeyle birlikte tek UV adası (eski 49° pah altı ayrı adaydı)."""
    h = h or s * 0.55
    base = h * 0.24 if washer else 0.0
    R = s / math.sqrt(3)
    with g.at(Tr(*c) @ frame(normal)):
        if washer:
            lathe(g, (0, 0, 0), 'z', [(s * 0.82, 0.0), (s * 0.82, base), (0.0, base)], col, cls, n=10, lvl=lvl)
        lathe(g, (0, 0, 0), 'z', [(R, base), (R, base + h * 0.88), (R * 0.72, base + h), (0.0, base + h)], col, cls, n=6, lvl=lvl, a0=math.pi / 6)


def nut_ring(g, c, axis, R, n, s, col=None, cls=PAINT, a0=0.0, lvl=2, washer=False):
    M = Tr(*c) @ frame(axis)
    nrm = tuple(M.to_3x3() @ Vector((0, 0, 1)))
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        nut(g, tuple(M @ Vector((R * math.cos(a), R * math.sin(a), 0))), nrm, s, col=col, cls=cls, washer=washer, lvl=lvl)


def rv(g, c, normal, r, col=None, cls=PAINT, lvl=2):
    """Yuvarlak başlı cıvata ya da perçin (hafif: 6 kenar). Yüzleri eksenden en çok 27° sapar: smart_project başı tek ada açar
    (eski dik etekli baş 5–7 adaydı; aracın üstünde 600'e yakın cıvata var)."""
    lathe(g, (0, 0, 0), 'z', [(r, 0.0), (r * 0.5, r * 0.25), (0.0, r * 0.33)], col, cls, n=6, M=Tr(*c) @ frame(normal), lvl=lvl)


def rv_line(g, p0, p1, n, normal, r=0.0085, col=None, cls=PAINT, lvl=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(n):
        rv(g, tuple(p0.lerp(p1, k / max(1, n - 1))), normal, r, col, cls, lvl)


UP, DOWN = (0, 1, 0), (0, -1, 0)


def hinge(g, c, axis, r, L, knuckles=3, col=None, cls=PAINT, lvl=None, pin=True):
    """Menteşe (kitinkinin hafifi: aracın üstünde 30'a yakın menteşe var): boğumlar pahsız 10 kenarlı, pim ve başı 6 kenarlı."""
    M = Tr(*c) @ frame(axis)
    with g.at(M):
        step = L / knuckles
        for k in range(knuckles):
            cyl(g, (0, 0, -L / 2 + step * (k + 0.5)), r, step * 0.92, 'z', col, cls, n=10, lvl=lvl)
        if pin:
            cyl(g, (0, 0, 0), r * 0.42, L + r * 0.6, 'z', BRIGHT_C, BRIGHT, n=6, lvl=max(lvl or 0, 1))
            cyl(g, (0, 0, L / 2 + r * 0.3), r * 0.62, r * 0.25, 'z', STEEL_C, STEEL, n=6, lvl=2)


class Drop:
    """Kitin biçimini kurar, verilen yönlere bakan düz yüzlerini atarak ekler (gizli yüzler uzak görünüşte kara leke olmasın)."""

    def __init__(self, g, *dirs):
        self._g, self._dirs = g, [Vector(d) for d in dirs]

    def __getattr__(self, name):
        return getattr(self._g, name)

    def put(self, bm, *a, **k):
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(f.normal.dot(d) > 0.95 for d in self._dirs)], context='FACES')
        self._g.put(bm, *a, **k)


def quad_strip(g, rows, col=None, cls=PAINT, pat=None, lvl=None, closed=False, loop=False, out=None):
    """Satır satır noktalardan (her satır aynı sayıda 3B nokta) dörtgen şerit. closed: satır kendi içinde halka; loop: son satır
    ilkine bağlanır. out(merkez) verilirse her yüz o yöne çevrilir (açık yüzeyde recalc güvenilmez)."""
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rows]
    n = len(V)
    for i in range(n if loop else n - 1):
        A, B = V[i], V[(i + 1) % n]
        m = len(A)
        for j in range(m if closed else m - 1):
            j2 = (j + 1) % m
            bm.faces.new((A[j], A[j2], B[j2], B[j]))
    if out is None:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        for f in bm.faces:
            f.normal_update()
            if f.normal.dot(Vector(out(f.calc_center_median()))) < 0:
                f.normal_flip()
    g.put(bm, col, cls, pat, lvl=lvl)


_AX = {'zy': Vector((1, 0, 0)), 'xy': Vector((0, 0, 1)), 'xz': Vector((0, 1, 0))}


def pl3(plane, p, a):
    if plane == 'zy':
        return (a, p[1], p[0])
    if plane == 'xy':
        return (p[0], p[1], a)
    return (p[0], a, p[1])


def _area(lp):
    return 0.5 * sum(lp[i][0] * lp[(i + 1) % len(lp)][1] - lp[(i + 1) % len(lp)][0] * lp[i][1] for i in range(len(lp)))


def slab(g, outer, holes, a0, a1, plane, col=None, cls=PAINT, pat=None, lvl=None, inner=True, edges=True):
    """İnce zırh levhası iki ayrı ada: a1 yüzü ve kenarları (dış), a0 yüzü (iç). Kapalı ince levhada seyreltme iki yüzü
    birleştirip birini atıyordu (aa76 notu); ayrı adalar birleşemez. inner=False: iç yüz yok (arkası görünmeyen levha)."""
    ax = _AX[plane] * (1.0 if a1 > a0 else -1.0)
    loops = [list(outer)] + [list(h) for h in holes]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in lp] for lp in loops])
    allp = [p for lp in loops for p in lp]

    def orient(bm, want):
        for f, d in want:
            f.normal_update()
            if f.normal.dot(d) < 0:
                f.normal_flip()

    for side in ((1, 0) if inner else (1,)):
        bm = bmesh.new()
        a = a1 if side else a0
        vs = [bm.verts.new(pl3(plane, p, a)) for p in allp]
        want = []
        for t in tris:
            try:
                want.append((bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]])), ax if side else -ax))
            except ValueError:
                pass
        if side and edges:
            ws = [bm.verts.new(pl3(plane, p, a0)) for p in allp]
            off = 0
            for li, lp in enumerate(loops):
                k = len(lp)
                ccw = _area(lp) > 0
                for i in range(k):
                    j = (i + 1) % k
                    dx, dy = lp[j][0] - lp[i][0], lp[j][1] - lp[i][1]
                    # dış halka: malzeme içte; delik: malzeme dışta. Dışa normal malzemeden uzağa.
                    nx, ny = (dy, -dx) if (ccw == (li == 0)) else (-dy, dx)
                    d = Vector(pl3(plane, (nx, ny), 0.0))
                    try:
                        want.append((bm.faces.new((vs[off + i], vs[off + j], ws[off + j], ws[off + i])), d))
                    except ValueError:
                        pass
                off += k
        orient(bm, want)
        g.put(bm, col, cls, pat, lvl=lvl)


def rect(z0, y0, z1, y1):
    return [(z0, y0), (z1, y0), (z1, y1), (z0, y1)]


def sheet2(g, rows, ctr, t=0.004, col=None, cls=PAINT, pat=None, lvl=None):
    """İki yüzlü sac (çamurluk): üst yüz ctr'den dışa, alt yüz t kadar içeride ve içe bakan ayrı ada."""
    def out(c):
        return Vector(c) - Vector(ctr(c))
    quad_strip(g, rows, col, cls, pat, lvl, out=out)
    rows2 = []
    for r in rows:
        rr = []
        for p in r:
            d = (Vector(p) - Vector(ctr(p)))
            d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
            rr.append(tuple(Vector(p) - d * t))
        rows2.append(rr)
    quad_strip(g, rows2, col, cls, pat, lvl, out=lambda c: -(Vector(c) - Vector(ctr(c))))


def handle_bar(g, p0, p1, h, r=0.009, col=None, cls=PAINT, lvl=1):
    """U tutamak: p0..p1 arası, normal yönünde h kadar dışarıda."""
    p0, p1 = Vector(p0), Vector(p1)
    hv = Vector(h)
    tube(g, [p0, p0 + hv, p1 + hv, p1], r, col, cls, n=8, lvl=lvl)


def jerrycan(g, c, ry=0.0, col=None, lvl=None):
    """5 galonluk su bidonu (US, 1943): basık kutu, X kabartma, üç tutamak, kapak. c tabanın ortası, yerel x en, z boy."""
    with g.at(Tr(*c) @ Ry(ry)):
        w, h, d = 0.165, 0.46, 0.345
        box(g, (0, h / 2, 0), (w, h * 0.96, d), col, PAINT, bev=0.016, lvl=lvl)
        with g.lvl(1):
            for sx in (-1, 1):
                # X kabartma (iki çapraz şerit) ve çevre kordonu
                for a in (0.93, -0.93):
                    box(g, (sx * (w / 2 + 0.002), h * 0.47, 0), (0.006, 0.02, 0.42), col, PAINT, M=Rx(a), bev=0.002)
                box(g, (sx * (w / 2 + 0.001), h * 0.47, 0), (0.004, h * 0.82, d * 0.86), col, PAINT, bev=0.002)
            # orta kaynak dikişi (çevre)
            box(g, (0, h * 0.5, 0), (w + 0.006, h * 0.98, 0.006), col, PAINT, bev=0.002)
            # üç tutamak (üstte)
            for zz in (-0.09, 0.0, 0.09):
                tube(g, [(0, h * 0.96, zz - 0.02), (0, h + 0.035, zz - 0.012), (0, h + 0.035, zz + 0.012), (0, h * 0.96, zz + 0.02)], 0.007, col, PAINT, n=6)
            # kapak (geniş su kapağı) ve kolu
            cyl(g, (0, h * 0.98 + 0.013, d * 0.33), 0.03, 0.03, 'y', col, PAINT, n=12, bev=0.004)
            cyl(g, (0, h * 0.98 + 0.032, d * 0.33), 0.012, 0.012, 'y', STEEL_C, STEEL, n=8)


def strap(g, pts, w=0.03, t=0.003, col=CANVAS_C, cls=CANVAS, lvl=1, W=(0, 0, 1)):
    """Kayış/bağ: çokgen çizgi boyunca yassı şerit; W kayışın en yönü (çizgi W'ye dik düzlemde)."""
    sweep(g, pts, [(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)], col, cls, lvl=lvl, up=W)


# ---------------------------------------------------------------- palet yolu
def _tan(A, B):
    """Bant A'dan B'ye, iki daire de bandın solunda (saat yönünün tersine dönen kapalı yol): dış teğetin iki ucu."""
    (az, ay, ar), (bz, by, br) = A, B
    dz, dy = bz - az, by - ay
    L = math.hypot(dz, dy)
    tz, ty = dz / L, dy / L
    lz, ly = -ty, tz
    s = (br - ar) / L
    c = math.sqrt(max(0.0, 1 - s * s))
    nz, ny = c * lz + s * tz, c * ly + s * ty
    return (az - ar * nz, ay - ar * ny), (bz - br * nz, by - br * ny)


def _arc(C, p0, p1, step=math.radians(4)):
    cz, cy, r = C
    a0 = math.atan2(p0[1] - cy, p0[0] - cz)
    a1 = math.atan2(p1[1] - cy, p1[0] - cz)
    d = (a1 - a0) % (2 * math.pi)
    if d > 2 * math.pi - 0.2:
        d = 0.0
    n = max(1, int(math.ceil(d / step)))
    return [(cz + r * math.cos(a0 + d * k / n), cy + r * math.sin(a0 + d * k / n)) for k in range(n + 1)]


def _path(idz):
    W1, W4 = (RW_Z[0], RW_Y, RW_R), (RW_Z[-1], RW_Y, RW_R)
    S, U, I = (SP_Z, SP_Y, SP_R), (UR_Z, UR_Y, UR_R), (idz, ID_Y, ID_R)
    seq = [W1, W4, S, U, I]
    sag = [0.0, 0.0, SAG1, SAG2, 0.0]
    tans = [_tan(seq[k], seq[(k + 1) % 5]) for k in range(5)]
    pts = []

    def add(p):
        if not pts or dist2(p, pts[-1]) > 1e-5:
            pts.append(p)
    for k in range(5):
        for p in _arc(seq[k], tans[k - 1][1], tans[k][0]):
            add(p)
        a, b = tans[k]
        n = max(2, int(dist2(a, b) / 0.02))
        for j in range(1, n):
            t = j / n
            add((lerp(a[0], b[0], t), lerp(a[1], b[1], t) - sag[k] * 4 * t * (1 - t)))
    if dist2(pts[0], pts[-1]) < 1e-5:
        pts.pop()
    return pts


def _plen(P):
    return sum(dist2(P[i], P[(i + 1) % len(P)]) for i in range(len(P)))


def _solve_idler():
    """Gergi tekerleğinin zh'si: 58 adımlık bant (halat çizgisi) tam otursun."""
    target = NP * TP - 2 * math.pi * NEU
    lo, hi = -1.30, -0.85
    for _ in range(40):
        mid = (lo + hi) / 2
        if _plen(_path(mid)) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


ID_Z = _solve_idler()
PATH = _path(ID_Z)


def _resample(P, n, phase=0.0):
    m = len(P)
    seg = [dist2(P[i], P[(i + 1) % m]) for i in range(m)]
    L = sum(seg)
    pts = []
    i, acc = 0, 0.0
    for k in range(n):
        s = L * ((k + phase) % n) / n if phase else L * k / n
        if s < acc:
            i, acc = 0, 0.0
        while acc + seg[i] < s:
            acc += seg[i]
            i = (i + 1) % m
        t = (s - acc) / max(seg[i], 1e-9)
        a, b = P[i], P[(i + 1) % m]
        pts.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
    out = []
    for k in range(n):
        a, b = pts[k - 1], pts[(k + 1) % n]
        tz, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tz, ty) or 1.0
        out.append((pts[k], (tz / l, ty / l)))
    return out, L


def tframe(xc, p, t):
    """Bant üstünde yerel eksen: x araç x'i, y içe (tekerleklere), z bandın gidişi."""
    nz, ny = t[1], -t[0]          # dışa normal (z, y)
    M = Matrix.Identity(4)
    X, Y, Z = (1, 0, 0), (0, -ny, -nz), (0, t[1], t[0])
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = X[i], Y[i], Z[i]
    M[0][3], M[1][3], M[2][3] = xc, p[1], p[0]
    return M


def track(g, xc):
    """Bant palet: düzey 0 sürekli lastik bant; düzey 1 basma dişleri ve kılavuz levhaları; düzey 2 kılavuz somunları."""
    smp, L = _resample(PATH, int(_plen(PATH) / 0.035))
    x0, x1 = xc - TW / 2, xc + TW / 2
    # iki ada: dış yüz ve iki yan (A), iç yüz (B); kapalı ince halka seyreltmede çökmesin
    for isl in (0, 1):
        bm = bmesh.new()
        R = []
        for (p, t) in smp:
            nz, ny = t[1], -t[0]
            pi_ = (p[1], p[0])
            po = (p[1] + ny * BODY, p[0] + nz * BODY)
            if isl == 0:
                R.append(([bm.verts.new((x0, pi_[0], pi_[1])), bm.verts.new((x0, po[0], po[1])), bm.verts.new((x1, po[0], po[1])),
                           bm.verts.new((x1, pi_[0], pi_[1]))], (0, ny, nz)))
            else:
                R.append(([bm.verts.new((x0, pi_[0], pi_[1])), bm.verts.new((x1, pi_[0], pi_[1]))], (0, -ny, -nz)))
        n = len(R)
        for i in range(n):
            A, na = R[i]
            B, _ = R[(i + 1) % n]
            for j in range(len(A) - 1):
                f = bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
                f.normal_update()
                if isl == 0:
                    d = Vector((-1, 0, 0)) if j == 0 else (Vector((1, 0, 0)) if j == 2 else Vector(na))
                else:
                    d = Vector(na)
                if f.normal.dot(d) < 0:
                    f.normal_flip()
        g.put(bm, TRACK_R, RUBBER)
    smp, L = _resample(PATH, NP, phase=0.35)
    pit = L / NP
    for k, (p, t) in enumerate(smp):
        M = tframe(xc, p, t)
        with g.at(M), g.lvl(1):
            # basma dişi: tam en, uçları pahlı; banda yapışan yüzü yok (gizli)
            prism(Drop(g, (0, 1, 0)), [(-0.026, -BODY), (0.026, -BODY), (0.021, -BODY - LUG), (-0.021, -BODY - LUG)], -TW / 2 + 0.006, TW / 2 - 0.006,
                  'zy', RUB, RUBBER)
            # kılavuz levhası (taban) ve ortada kılavuz dişi (tabanı levhanın içinde); levhanın cıvataları dokuda değil, tekerlek
            # aralığında görünmüyor (her biri 6 UV adasıydı)
            box(Drop(g, (0, -1, 0)), (0, 0.003, 0), (0.15, 0.006, 0.072), TRK, STEEL)
            prism(Drop(g, (0, -1, 0)), [(-0.034, 0.004), (0.034, 0.004), (0.019, 0.060), (-0.019, 0.060)], -0.017, 0.017, 'zy', TRK, STEEL)
    return smp


def guide_angles(smp, C, R):
    """Bir tekerleğin üstündeki kılavuzların açıları (z, y düzleminde, derece)."""
    out = []
    for (p, t) in smp:
        if abs(dist2(p, (C[0], C[1])) - R) < 0.01:
            out.append(math.degrees(math.atan2(p[1] - C[1], p[0] - C[0])))
    return out


# ---------------------------------------------------------------- yürüyüş takımı parçaları
def sprocket(g, xc, smp):
    """Tahrik dişlisi (TM 9-710 §136): iç ve dış flanş (bant onlara oturur, dış yüzde yuvalar ve hafifletme delikleri), ortada 18
    dişli levha (dişler kılavuzların arasında), dışta göbek ve aks flanşı, içte aks kovanı."""
    z0, y0 = SP_Z, SP_Y
    ga = guide_angles(smp, (z0, y0), SP_R)
    ph = (ga[len(ga) // 2] + 10.0) if ga else 0.0
    for sx in (-1, 1):
        xa, xb = xc + sx * 0.026, xc + sx * 0.142
        xm, xw = (xa + xb) / 2, abs(xb - xa)
        # jant: bandın oturduğu yüz, dış kenarda dudak
        lathe(g, (xm, y0, z0), 'x', [(SP_R - 0.022, -xw / 2), (SP_R, -xw / 2), (SP_R, xw / 2 - 0.006), (SP_R + 0.012, xw / 2), (SP_R - 0.022, xw / 2)],
              None, PAINT, n=54, closed=True)
        # gövde (web): dış flanşta yuvalı ve delikli
        wx = xc + sx * 0.118
        holes = []
        if sx > 0:
            for k in range(18):
                a = math.radians(ph + 10 + 20 * k)
                cz, cy = z0 + 0.232 * math.cos(a), y0 + 0.232 * math.sin(a)
                ca, sa = math.cos(a), math.sin(a)
                hw, hl = 0.018, 0.022
                holes.append([(cz + ca * dl - sa * dw, cy + sa * dl + ca * dw) for (dl, dw) in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw))])
            for k in range(8):
                a = math.radians(22.5 + 45 * k)
                holes.append(circle(z0 + 0.155 * math.cos(a), y0 + 0.155 * math.sin(a), 0.033, n=12))
        plate(g, circle(z0, y0, SP_R - 0.018, n=54), holes, wx - 0.006, wx + 0.006, 'zy', None, PAINT, bev=0.003)
    # dişli levha
    poly = []
    for k in range(18):
        a = ph + 20 * k
        for (da, r) in ((-5.0, 0.198), (-2.4, 0.262), (2.4, 0.262), (5.0, 0.198), (10.0, 0.194)):
            aa = math.radians(a + da)
            poly.append((z0 + r * math.cos(aa), y0 + r * math.sin(aa)))
    prism(g, poly, xc - 0.010, xc + 0.010, 'zy', STEEL_C, STEEL, bev=0.002)
    cyl(g, (xc, y0, z0), 0.20, 0.02, 'x', STEEL_C, STEEL, n=36)
    # göbek ve aks flanşı (dış), aks kovanı (iç)
    lathe(g, (xc + 0.124, y0, z0), 'x', [(0.0, 0.0), (0.118, 0.0), (0.118, 0.018), (0.092, 0.03), (0.088, 0.075), (0.062, 0.088), (0.0, 0.088)], None, PAINT, n=28)
    nut_ring(g, (xc + 0.142, y0, z0), (1, 0, 0), 0.103, 12, 0.019, a0=0.13)
    nut_ring(g, (xc + 0.212, y0, z0), (1, 0, 0), 0.044, 6, 0.017, col=STEEL_C, cls=STEEL)
    cyl(g, (xc - 0.17, y0, z0), 0.095, 0.06, 'x', None, PAINT, n=24, bev=0.006)
    cylp(g, (xc - 0.19, y0, z0), (0.30, y0, z0), 0.072, None, PAINT, n=20)
    # fren kampanası (içte) ve aks kovanının flanşı
    lathe(g, (0.42, y0, z0), 'x', [(0.07, -0.08), (0.17, -0.07), (0.17, 0.05), (0.15, 0.07), (0.07, 0.07)], None, PAINT, n=28, closed=True)


def idler(g, xc, idz):
    """Gergi tekerleği: çift jant (ortada kılavuz aralığı), 8 eğik kollu göbek; içte yaylı kol."""
    z0, y0 = idz, ID_Y
    for sx in (-1, 1):
        xa, xb = xc + sx * 0.026, xc + sx * 0.132
        xm, xw = (xa + xb) / 2, abs(xb - xa)
        lathe(g, (xm, y0, z0), 'x', [(ID_R - 0.02, -xw / 2), (ID_R, -xw / 2), (ID_R, xw / 2 - 0.005), (ID_R + 0.010, xw / 2), (ID_R - 0.02, xw / 2)],
              None, PAINT, n=48, closed=True)
        # kollar: göbekten jantın içine, biraz eğik (döküm)
        wx = xc + sx * 0.085
        for k in range(8):
            a = math.radians(11 + 45 * k)
            a2 = a + math.radians(16)
            p0 = (wx, y0 + 0.06 * math.sin(a), z0 + 0.06 * math.cos(a))
            p1 = (wx, y0 + (ID_R - 0.018) * math.sin(a2), z0 + (ID_R - 0.018) * math.cos(a2))
            M, L = look(p0, p1)
            with g.at(M):
                box(g, (0, 0, L / 2), (0.016, 0.03, L + 0.01), None, PAINT, bev=0.004)
        cyl(g, (wx, y0, z0), 0.075, 0.05, 'x', None, PAINT, n=20, bev=0.006)
    cyl(g, (xc, y0, z0), 0.05, 0.30, 'x', None, PAINT, n=16)
    lathe(g, (xc + 0.15, y0, z0), 'x', [(0.0, 0.0), (0.07, 0.0), (0.07, 0.02), (0.05, 0.045), (0.0, 0.05)], None, PAINT, n=20)
    nut_ring(g, (xc + 0.17, y0, z0), (1, 0, 0), 0.052, 6, 0.016)
    # kol (iç yanda): bojinin arkasındaki mafsaldan göbeğe; üstte gergi vidası ve yayı
    pv = (-0.52, 0.47)
    xa = xc - 0.17
    M, L = look((xa, pv[1], pv[0]), (xa, y0, z0))
    with g.at(M):
        box(g, (0, 0, L / 2), (0.04, 0.075, L + 0.06), None, PAINT, bev=0.008)
    cyl(g, (xa, pv[1], pv[0]), 0.055, 0.09, 'x', None, PAINT, n=16, bev=0.006)
    lever_top = (pv[0] - 0.10, pv[1] + 0.13)
    cylp(g, (xa, pv[1], pv[0]), (xa, lever_top[1], lever_top[0]), 0.026, None, PAINT, n=10)
    # gergi yayı (yatay helezon) ve ayar vidası (TM 9-710 şekil 120 B; §117 ayar somunu)
    s0 = (xa, 0.60, -0.12)
    s1 = (xa, lever_top[1], lever_top[0] + 0.04)
    spring(g, s0, (xa, 0.60, lever_top[0] + 0.12), 0.042, 0.010, 7, STEEL_C, STEEL, n=5)
    # yay tablaları: önde bojinin çapraz borusuna kaynaklı pabuç, arkada ayar somununun altında
    cyl(g, s0, 0.05, 0.012, 'z', None, PAINT, n=12)
    box(g, (xa, 0.60, -0.087), (0.05, 0.06, 0.08), None, PAINT, bev=0.006)
    cyl(g, (xa, 0.60, lever_top[0] + 0.114), 0.05, 0.012, 'z', None, PAINT, n=12)
    cylp(g, s0, s1, 0.014, BRIGHT_C, BRIGHT, n=8, pat=P_THREAD)
    nut(g, (xa, 0.60, lever_top[0] + 0.12), (0, 0, -1), 0.04, col=STEEL_C, cls=STEEL, lvl=1)


def road_wheel(g, xc, z):
    """Çift yol tekerleği: iki dolgu lastikli disk (arada kılavuz aralığı), göbek."""
    y = RW_Y
    for sx in (-1, 1):
        xm = xc + sx * 0.065
        lathe(g, (xm, y, z), 'x', [(0.108, -0.036), (0.142, -0.038), (RW_R, -0.03), (RW_R, 0.03), (0.142, 0.038), (0.108, 0.036)], RUB, RUBBER, n=28, closed=True)
        lathe(g, (xm, y, z), 'x', [(0.109, -0.03), (0.07, -0.022 * sx), (0.04, -0.03 * sx), (0.04, 0.03 * sx), (0.07, 0.024 * sx), (0.109, 0.03)], None, PAINT, n=20, closed=True)
        cyl(g, (xm + sx * 0.036, y, z), 0.034, 0.02, 'x', None, PAINT, n=14, bev=0.004)
        with g.lvl(2):
            nut_ring(g, (xm + sx * 0.03, y, z), (sx, 0, 0), 0.072, 6, 0.013, a0=0.3)
    cyl(g, (xc, y, z), 0.045, 0.06, 'x', None, PAINT, n=14)


def bogie(g, xc):
    """Boji (TM 9-710 şekil 120): çerçeve (gövdeye bağlı kutu ve çapraz boru), içinde dik volüt yay, üstte çift üst makara, iki
    kol ve iki "crab" (yanlarda levhalar), dört çift yol tekerleği."""
    # çerçeve kutusu
    box(g, (xc, 0.52, 0.0), (0.20, 0.30, 0.25), None, PAINT, bev=0.02, seg=2)
    box(g, (xc, 0.69, 0.0), (0.12, 0.05, 0.16), None, PAINT, bev=0.01)
    with g.lvl(1):
        for sz in (-1, 1):
            box(g, (xc, 0.52, sz * 0.13), (0.16, 0.24, 0.012), None, PAINT, bev=0.003)
        for sx in (-1, 1):
            for (zz, yy) in ((-0.08, 0.62), (0.08, 0.62), (-0.08, 0.42), (0.08, 0.42)):
                nut(g, (xc + sx * 0.10, yy, zz), (sx, 0, 0), 0.022)
    # çapraz boru: gövde çerçevesine
    cylp(g, (xc - 0.10, 0.58, 0.0), (0.36, 0.58, 0.0), 0.058, None, PAINT, n=18)
    cyl(g, (0.40, 0.58, 0.0), 0.085, 0.08, 'x', None, PAINT, n=18, bev=0.008)
    # volüt yay: çerçevenin altında, kolların üstünde (konik sarmal şerit)
    pts = []
    for k in range(57):
        t = k / 56
        a = 2 * math.pi * 4.0 * t
        r = 0.055 - 0.025 * t
        pts.append((xc + r * math.cos(a), 0.30 + 0.07 * t, r * math.sin(a)))
    tube(g, pts, 0.008, STEEL_C, STEEL, n=6, lvl=1)
    # üst makara ve ayağı
    cylp(g, (xc, 0.70, 0.0), (xc, UR_Y, 0.0), 0.028, None, PAINT, n=12)
    box(g, (xc, UR_Y, 0.0), (0.045, 0.06, 0.07), None, PAINT, bev=0.008)
    for sx in (-1, 1):
        xm = xc + sx * 0.068
        lathe(g, (xm, UR_Y, UR_Z), 'x', [(0.03, -0.04), (UR_R - 0.004, -0.04), (UR_R, -0.035), (UR_R, 0.035), (UR_R - 0.004, 0.04), (0.03, 0.04)], RUB, RUBBER, n=24, closed=True)
        cyl(g, (xm + sx * 0.045, UR_Y, UR_Z), 0.03, 0.02, 'x', None, PAINT, n=12, bev=0.004)
    cyl(g, (xc, UR_Y, UR_Z), 0.022, 0.24, 'x', STEEL_C, STEEL, n=10)
    # kollar ve crab'ler (yanlarda levha çiftleri)
    piv = (0.0, 0.34)
    cyl(g, (xc, piv[1], piv[0]), 0.05, 0.30, 'x', None, PAINT, n=16, bev=0.006)
    for sz in (-1, 1):
        cp = (sz * 0.407, RW_Y + 0.055)
        for sx in (-1, 1):
            xa = xc + sx * 0.122
            # kol: göbekten crab mafsalına
            M, L = look((xa, piv[1], piv[0]), (xa, cp[1], cp[0]))
            with g.at(M):
                box(g, (0, 0, L / 2), (0.022, 0.07, L + 0.05), None, PAINT, bev=0.008)
            # crab: iki aks arasında, ortası mafsalda
            za, zb = sz * 0.220, sz * 0.594
            prism(g, [(za, RW_Y - 0.035), (zb, RW_Y - 0.035), (zb, RW_Y + 0.035), (sz * 0.44, cp[1] + 0.04), (sz * 0.37, cp[1] + 0.04), (za, RW_Y + 0.035)],
                  xa - 0.011 + sx * 0.012, xa + 0.011 + sx * 0.012, 'zy', None, PAINT, bev=0.005)
            cyl(g, (xa + sx * 0.03, cp[1], cp[0]), 0.03, 0.03, 'x', None, PAINT, n=12, bev=0.004)
            for zz in (za, zb):
                cyl(g, (xa + sx * 0.026, RW_Y, zz), 0.03, 0.026, 'x', None, PAINT, n=12, bev=0.004)
                with g.lvl(2):
                    grease(g, (xa + sx * 0.04, RW_Y, zz), (sx, 0, 0))
        cylp(g, (xc - 0.15, cp[1], cp[0]), (xc + 0.15, cp[1], cp[0]), 0.02, STEEL_C, STEEL, n=10)
    for z in RW_Z:
        road_wheel(g, xc, z)


def running_gear(g, o):
    """İki yanın yürüyüş takımı: palet, tahrik dişlisi, gergi, boji; arka aks kovanı ortada."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            smp = track(g, XT)
            sprocket(g, XT, smp)
            idler(g, XT, ID_Z)
            bogie(g, XT)
    # arka (tahrik) aks kovanı ve diferansiyel
    cylp(g, (-0.30, SP_Y, SP_Z), (0.30, SP_Y, SP_Z), 0.07, None, PAINT, n=20)
    lathe(g, (0.0, SP_Y, SP_Z), 'z', [(0.0, -0.16), (0.12, -0.14), (0.17, -0.06), (0.17, 0.06), (0.135, 0.06), (0.12, 0.12), (0.06, 0.24), (0.0, 0.25)], None, PAINT, n=24)
    nut_ring(g, (0.0, SP_Y, SP_Z + 0.06), (0, 0, 1), 0.152, 10, 0.017, lvl=2)


# ---------------------------------------------------------------- şasi, ön aks, ön tekerlekler
def bumper_z(o):
    """Tamponun arka ve ön yüzü: vinçli araçta vinç şasi uzatmalarının önünde; silindirli araçta 0,38 m (15 in) geride, silindir
    tamponun önünde (TM 9-710 tablo: M3 silindirle 242 5/8, vinçle 249 5/8 in; silindirin ön yüzü vinçli tamponun 7 in gerisinde)."""
    return (4.50, 4.64) if o.front == 'winch' else (4.12, 4.26)


def frame_rails(g, o):
    zb0 = bumper_z(o)[0]
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            sweep(g, [(0.395, 0.79, -1.55), (0.395, 0.79, 2.05)], [(-0.035, -0.07), (0.035, -0.07), (0.035, 0.07), (-0.035, 0.07)], None, PAINT)
            sweep(g, [(0.395, 0.74, 2.05), (0.395, 0.74, zb0)], [(-0.035, -0.12), (0.035, -0.12), (0.035, 0.12), (-0.035, 0.12)], None, PAINT)
    for zz in (2.0, 3.95, zb0 - 0.05):
        boxr(g, -0.36, 0.36, 0.66, 0.80, zz - 0.04, zz + 0.04, None, PAINT, bev=0.006)


def front_wheel(g, s):
    """Ön tekerlek (8.25-20 savaş lastiği, iki parçalı jant; Rétromobile 2015 M16 fotoğrafı): jant çemberinde 24 cıvata, çanak
    diskte sırt ve üç el deliği, altı büyük tekerlek somunu, ortada tahrik flanşı (8 somun) ve göbek kapağı; içte fren kampanası
    ve fren tablası aksın göbeğine oturur."""
    xc, y, z = XT, FW_R, ZA
    c = g.world((xc, y, z))
    wc = (c.x, c.y, c.z, FW_R)
    w = FW_W
    prof = [(0.30, -w / 2), (0.40, -w / 2 - 0.006), (0.448, -w * 0.47), (FW_R, -w * 0.33), (FW_R, w * 0.33), (0.448, w * 0.47), (0.40, w / 2 + 0.006), (0.30, w / 2)]
    lathe(g, (xc, y, z), 'x', prof, RUB, RUBBER, n=44, pat=P_TYRE, wc=wc, closed=True)
    # jant: flanşlar, oturma yüzü, çanak disk (dış yüz: r 0,258'de 0,085 → r 0,12'de 0,05 → göbek deliği r 0,085'te 0,072)
    lathe(g, (xc, y, z), 'x', [(0.302, -0.095), (0.268, -0.098), (0.262, -0.07), (0.262, 0.07), (0.268, 0.098), (0.302, 0.095), (0.296, 0.088),
                               (0.258, 0.085), (0.22, 0.07), (0.12, 0.05), (0.085, 0.072), (0.085, 0.03), (0.12, 0.02), (0.22, 0.04), (0.255, 0.06), (0.255, -0.08), (0.296, -0.088)],
          None, PAINT, n=40, closed=True)

    def face_x(r):
        # çanak diskin dış yüzünün r'deki x'i (yukarıdaki dış yüz çizgisi)
        P = [(0.085, 0.072), (0.12, 0.05), (0.22, 0.07), (0.258, 0.085)]
        for (ra, xa), (rb, xb) in zip(P[:-1], P[1:]):
            if ra <= r <= rb:
                return xa + (xb - xa) * (r - ra) / (rb - ra)
        return P[-1][1]

    nut_ring(g, (xc + face_x(0.245) - 0.001, y, z), (1, 0, 0), 0.245, 24, 0.016, a0=0.05)
    with g.lvl(1):
        torus(g, (xc + face_x(0.185) + 0.002, y, z), 'x', 0.185, 0.008, None, PAINT, n=36, m=6)
        # el delikleri (koyu): üç tane, jant çemberinin içinde
        for d in (55, 175, 295):
            a = math.radians(d)
            cyl(g, (xc + face_x(0.214) + 0.0005, y + 0.214 * math.sin(a), z + 0.214 * math.cos(a)), 0.024, 0.003, 'x', 0x171817, BLACK, n=12)
    nut_ring(g, (xc + face_x(0.115) - 0.001, y, z), (1, 0, 0), 0.115, 6, 0.030, a0=0.3, washer=True, lvl=1)
    # göbek (diskin deliğini doldurur), tahrik flanşı ve kapak
    lathe(g, (xc + 0.072, y, z), 'x', [(0.086, -0.045), (0.086, 0.0), (0.075, 0.0), (0.075, 0.016), (0.045, 0.016), (0.04, 0.03), (0.032, 0.05), (0.0, 0.052)],
          None, PAINT, n=24)
    nut_ring(g, (xc + 0.088, y, z), (1, 0, 0), 0.060, 8, 0.014, a0=0.2)
    # fren kampanası ve tablası (jantın içinde; aksın göbek flanşından diskin iç yüzüne)
    cyl(g, (xc - 0.043, y, z), 0.20, 0.134, 'x', None, PAINT, n=28, bev=0.006)
    cyl(g, (xc - 0.114, y, z), 0.215, 0.008, 'x', None, PAINT, n=28)


def front_axle(g):
    """Çekişli ön aks (diferansiyel sağda), mafsal kafaları, rot ve kumanda kolu, yaprak yaylar ve askıları."""
    y, z = FW_R, ZA
    cylp(g, (-0.62, y, z), (0.62, y, z), 0.056, None, PAINT, n=18)
    # diferansiyel (sağda): pinyon burnu geriye, ön kardan miline; burun flanşında somun halkası
    lathe(g, (-0.12, y, z), 'z', [(0.0, 0.17), (0.12, 0.15), (0.165, 0.07), (0.165, -0.07), (0.13, -0.07), (0.12, -0.12), (0.06, -0.22), (0.0, -0.23)], None, PAINT, n=24)
    nut_ring(g, (-0.12, y, z - 0.07), (0, 0, -1), 0.148, 10, 0.017, lvl=2)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            sphere(g, (0.66, y, z), 0.115, None, PAINT, n=20, m=10)
            cylp(g, (0.66, y + 0.10, z), (0.66, y + 0.16, z), 0.04, None, PAINT, n=12)
            cylp(g, (0.66, y - 0.10, z), (0.66, y - 0.15, z), 0.04, None, PAINT, n=12)
            cyl(g, (0.72, y, z), 0.09, 0.06, 'x', None, PAINT, n=18, bev=0.006)
            with g.lvl(2):
                nut_ring(g, (0.75, y, z), (1, 0, 0), 0.07, 8, 0.015)
            # kumanda kolu (geride) ve rot
            cylp(g, (0.66, y + 0.02, z - 0.06), (0.60, y + 0.02, z - 0.22), 0.018, STEEL_C, STEEL, n=8)
            # yaprak yay: dingilin üstünde, şasi kirişinin altında
            yb = y + 0.056
            for i in range(7):
                L = 0.98 - i * 0.12
                arc_ = []
                for k in range(13):
                    t = k / 12
                    zz = z - L / 2 + L * t
                    yy = yb + 0.012 * (6 - i) + 0.045 * ((2 * t - 1) ** 2) * (L / 0.98)
                    arc_.append((0.395, yy, zz))
                sweep(g, arc_, [(-0.032, -0.006), (0.032, -0.006), (0.032, 0.006), (-0.032, 0.006)], STEEL_C, STEEL, up=(0, 1, 0), lvl=0 if i < 2 else 1)
            for dz in (-0.07, 0.07):
                box(g, (0.395, yb + 0.02, z + dz), (0.09, 0.03, 0.02), STEEL_C, STEEL, bev=0.003, lvl=1)
                for sx in (-1, 1):
                    cylp(g, (0.395 + sx * 0.04, yb + 0.03, z + dz), (0.395 + sx * 0.04, y - 0.07, z + dz), 0.009, STEEL_C, STEEL, n=6, lvl=1)
            cyl(g, (0.395, yb + 0.12, z - 0.50), 0.032, 0.09, 'x', None, PAINT, n=12)
            cyl(g, (0.395, yb + 0.12, z + 0.50), 0.032, 0.09, 'x', None, PAINT, n=12)
            box(g, (0.395, yb + 0.17, z - 0.50), (0.09, 0.10, 0.07), None, PAINT, bev=0.008)
            box(g, (0.395, yb + 0.17, z + 0.50), (0.09, 0.10, 0.07), None, PAINT, bev=0.008)
            front_wheel(g, s)
    cylp(g, (-0.60, y + 0.02, z - 0.22), (0.60, y + 0.02, z - 0.22), 0.017, STEEL_C, STEEL, n=8)
    # kumanda çubuğu: sol mafsaldan direksiyon kutusuna
    cylp(g, (0.70, y + 0.10, z - 0.05), (0.52, 0.80, 2.80), 0.018, STEEL_C, STEEL, n=8)
    box(g, (0.47, 0.84, 2.72), (0.12, 0.14, 0.16), None, PAINT, bev=0.01)


def drivetrain(g):
    """Kaputun altı: motor, yağ karteri, şanzıman ve transfer kutusu, kardan milleri, egzoz (solda, bojinin önünde aşağı)."""
    boxr(g, -0.24, 0.24, 0.60, 1.18, 2.38, 3.35, 0x3C3E3A, PAINT, bev=0.03)
    boxr(g, -0.20, 0.20, 0.50, 0.62, 2.55, 3.18, 0x3C3E3A, PAINT, bev=0.02)
    boxr(g, -0.18, 0.18, 0.56, 0.98, 1.85, 2.38, None, PAINT, bev=0.03)
    boxr(g, -0.22, 0.22, 0.55, 0.80, 1.35, 1.80, None, PAINT, bev=0.03)
    cylp(g, (-0.08, 0.60, 1.40), (-0.12, FW_R + 0.01, ZA - 0.215), 0.035, STEEL_C, STEEL, n=10)
    cylp(g, (0.0, 0.62, 1.38), (0.0, SP_Y, SP_Z + 0.20), 0.04, STEEL_C, STEEL, n=10)
    # egzoz: motorun solundan aşağı, şasinin dışından geriye, bojinin önünde aşağı ve dışa (TM şekil 120 "tail pipe")
    ex = [(0.26, 0.82, 2.70), (0.33, 0.62, 2.50), (0.46, 0.60, 2.10), (0.50, 0.62, 1.30), (0.52, 0.66, 0.55), (0.56, 0.62, 0.32), (0.60, 0.50, 0.24)]
    tube(g, ex, 0.032, 0x4A3A30, STEEL, n=10)
    # susturucu
    cyl(g, (0.47, 0.60, 1.75), 0.085, 0.55, 'z', 0x4A3A30, STEEL, n=16, bev=0.01)


# ---------------------------------------------------------------- savaş bölmesi
def side_outline():
    return [(ZD, BOT), (-1.18, BOT), (-1.36, 0.80), (ZR, 0.80), (ZR, TOP), (ZD, TOP)]


def panel_outline(z0, z1, dip):
    """Katlı (aşağı sarkan) yan panel: menteşe üstte (TOP); serbest kenar altta, oyuk bölgesinde kısa (TM 9-710 §3k)."""
    yb, yd = TOP - PANEL_H, TOP - PANEL_H + DIP_H
    pts = [(z1, yb)]
    if dip:
        (d0, d1) = dip
        pts += [(d1 + 0.12, yb), (d1, yd), (d0, yd), (d0 - 0.12, yb)]
    pts += [(z0, yb), (z0, TOP), (z1, TOP)]
    return pts


def body(g, o):
    """Savaş bölmesi: yan ve arka zırh (cıvatalı), döşeme ve palet üstü raflar, katlanmış yan paneller (dışta sarkar), arka panel
    (arka kutuların üstüne yatık), menteşeler, çamurluk lastikleri, stop lambaları, çeki kancası, arka kutular ve kova, depolar."""
    D = Drop(g, DOWN)
    PX = XS + 0.010            # sarkan panelin iç yüzü (menteşe payı: altında gölge çizgisi)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            slab(g, side_outline(), [], XS - T, XS, 'zy')
            # raf (palet üstü) ve iç duvarı
            boxr(D, XI, XS - T, BOT, SHELF, ZR + T, ZD, None, PAINT)
            slab(g, rect(ZR + T, FLOOR, ZD, SHELF), [], XI + 0.006, XI, 'zy')
            # arka alt köşe: iç kapama
            slab(g, [(-1.18, BOT), (-1.36, 0.80), (ZR + T, 0.80), (ZR + T, BOT)], [], XI, XI + 0.006, 'zy', inner=False)
            # üst kenar takviyesi (iç köşebent) ve dikey dikmeler
            sweep(g, [(XS - T, TOP - 0.004, ZR + T), (XS - T, TOP - 0.004, ZD)], [(0, 0), (-0.05, 0), (-0.05, -0.006), (-0.006, -0.006), (-0.006, -0.05), (0, -0.05)],
                  None, PAINT, up=(0, 1, 0))
            for zz in (-1.0, -0.20, 0.60):
                boxr(g, XS - T - 0.05, XS - T, SHELF, TOP - 0.05, zz - 0.003, zz + 0.003, None, PAINT, lvl=1)
            # dış cıvata sıraları (levha kenarları ve dikmeler); panelin arkasında kalanlar yok
            yr = TOP - 0.06 if o.raised else TOP - PANEL_H - 0.03
            with g.lvl(2):
                rv_line(g, (XS, BOT + 0.02, ZD - 0.03), (XS, BOT + 0.02, -1.15), 24, (1, 0, 0))
                rv_line(g, (XS, 0.83, -1.40), (XS, 0.83, ZR + 0.03), 3, (1, 0, 0))
                for zz in (-1.0, -0.20, 0.60):
                    rv_line(g, (XS, BOT + 0.06, zz), (XS, yr, zz), 7 if o.raised else 5, (1, 0, 0))
                rv_line(g, (XS, BOT + 0.04, ZR + 0.025), (XS, yr, ZR + 0.025), 8 if o.raised else 6, (1, 0, 0))
            # kalkık yan panel (M13: TM 9-1223 çizimi, M14 yan fotoğrafı): sabit duvarın üstünde, aynı düzlemde; menteşe dışta, ek
            # yerinde; iç üst kenarda köşebent, uçlarda kilit mandalı (kabin direğine ve arka panele)
            for (z0, z1, dip) in (o.panels if o.raised else ()):
                yp0, yp1 = TOP + 0.003, TOP + PANEL_H
                slab(g, rect(z0, yp0, z1, yp1), [], XS - T, XS, 'zy')
                # köşebent sığ (2,5 cm): taretin sandıkları dönerken panelin iç yüzüne 4 cm'den çok yaklaşıyor (M33 en 6 ft)
                sweep(g, [(XS - T, yp1 - 0.004, z0 + 0.01), (XS - T, yp1 - 0.004, z1 - 0.01)],
                      [(0, 0), (-0.025, 0), (-0.025, -0.005), (-0.005, -0.005), (-0.005, -0.03), (0, -0.03)], None, PAINT, up=(0, 1, 0))
                with g.lvl(2):
                    rv_line(g, (XS, yp1 - 0.022, z0 + 0.03), (XS, yp1 - 0.022, z1 - 0.03), max(2, int((z1 - z0) / 0.12)), (1, 0, 0), r=0.007)
                    rv_line(g, (XS, yp0 + 0.03, z0 + 0.03), (XS, yp1 - 0.05, z0 + 0.03), 3, (1, 0, 0), r=0.007)
                    rv_line(g, (XS, yp0 + 0.03, z1 - 0.03), (XS, yp1 - 0.05, z1 - 0.03), 3, (1, 0, 0), r=0.007)
                n_h = max(2, int((z1 - z0) / 0.55) + 1)
                for k in range(n_h):
                    zz = lerp(z0 + 0.12, z1 - 0.12, k / max(1, n_h - 1))
                    hinge(g, (XS + 0.009, TOP + 0.002, zz), (0, 0, 1), 0.010, 0.11, knuckles=3, col=HINGE, cls=PAINT, lvl=1)
                    boxr(g, XS, XS + 0.003, TOP - 0.05, TOP - 0.006, zz - 0.05, zz + 0.05, HINGE, PAINT, lvl=1)
                    boxr(g, XS, XS + 0.003, TOP + 0.010, TOP + 0.055, zz - 0.05, zz + 0.05, HINGE, PAINT, lvl=1)
                for (zz, sz) in ((z0 + 0.045, 1), (z1 - 0.045, -1)):
                    box(g, (XS + 0.006, yp1 - 0.07, zz), (0.012, 0.05, 0.035), None, PAINT, bev=0.003, lvl=1)
                    cylp(g, (XS + 0.014, yp1 - 0.07, zz - sz * 0.01), (XS + 0.014, yp1 - 0.07, zz + sz * 0.045), 0.007, HAND, PAINT, n=8, lvl=1)
            # katlı yan panel ve menteşeleri
            for (z0, z1, dip) in (() if o.raised else o.panels):
                slab(g, panel_outline(z0, z1, dip), [], PX, PX + T, 'zy', inner=False)
                with g.lvl(2):
                    rv_line(g, (PX + T, TOP - 0.03, z0 + 0.03), (PX + T, TOP - 0.03, z1 - 0.03), max(2, int((z1 - z0) / 0.12)), (1, 0, 0), r=0.007)
                    rv_line(g, (PX + T, TOP - PANEL_H + 0.025, z0 + 0.03), (PX + T, TOP - PANEL_H + 0.025, z0 + 0.25), 3, (1, 0, 0), r=0.007)
                    rv_line(g, (PX + T, TOP - PANEL_H + 0.025, z1 - 0.25), (PX + T, TOP - PANEL_H + 0.025, z1 - 0.03), 3, (1, 0, 0), r=0.007)
                n_h = max(2, int((z1 - z0) / 0.55) + 1)
                for k in range(n_h):
                    zz = lerp(z0 + 0.12, z1 - 0.12, k / max(1, n_h - 1))
                    hinge(g, (XS + 0.010, TOP + 0.003, zz), (0, 0, 1), 0.011, 0.11, knuckles=3, col=HINGE, cls=PAINT, lvl=1)
                    boxr(g, XS, XS + 0.003, TOP - 0.05, TOP - 0.004, zz - 0.05, zz + 0.05, HINGE, PAINT, lvl=1)
                    boxr(g, PX + T, PX + T + 0.003, TOP - 0.06, TOP - 0.004, zz - 0.05, zz + 0.05, HINGE, PAINT, lvl=1)
                # panel kilidi (uçlarda yaylı pim yuvası) ve tutamak
                for zz in (z0 + 0.06, z1 - 0.06):
                    cyl(g, (PX + T + 0.012, TOP - PANEL_H + 0.05, zz), 0.012, 0.05, 'y', HAND, PAINT, n=8, lvl=1)
                    box(g, (PX + T + 0.004, TOP - PANEL_H + 0.05, zz), (0.008, 0.07, 0.03), None, PAINT, lvl=1)
                handle_bar(g, (PX + T, TOP - PANEL_H + 0.06, 0.5 * (z0 + z1) + 0.65), (PX + T, TOP - PANEL_H + 0.06, 0.5 * (z0 + z1) + 0.80),
                           (0.03, 0, 0), r=0.008, col=HAND)
            # çamurluk lastiği (paletin arkasında) ve taşıyıcı
            slab(g, rect(XT - 0.16, 0.30, XT + 0.16, 0.80), [], -1.465, -1.475, 'xy', RUB, RUBBER)
            boxr(g, XT - 0.17, XT + 0.17, 0.74, 0.80, -1.49, -1.45, None, PAINT, bev=0.004)
            with g.lvl(2):
                rv_line(g, (XT - 0.12, 0.77, -1.495), (XT + 0.12, 0.77, -1.495), 4, (0, 0, -1), r=0.007, col=STEEL_C, cls=STEEL)
            boxr(g, XT - 0.17, XT + 0.17, 0.80, 0.83, -1.49, ZR, None, PAINT)
            # stop lambası (arka alt köşe): kutu, kırmızı camlar, karartma siperi, kablo
            with g.at(Tr(0.80, 0.90, ZR - 0.004)):
                boxr(g, -0.06, 0.06, -0.05, 0.05, -0.075, 0.0, None, PAINT, bev=0.008)
                cyl(g, (0.025, 0.0, -0.078), 0.022, 0.006, 'z', 0x6A1610, GLASS, n=12)
                cyl(g, (-0.025, 0.0, -0.078), 0.022, 0.006, 'z', 0x6A1610, GLASS, n=12)
                with g.lvl(1):
                    box(g, (0.0, 0.032, -0.083), (0.11, 0.008, 0.016), None, PAINT)
                cylp(g, (0.0, 0.05, -0.04), (0.0, 0.12, -0.03), 0.008, BLACK_C, RUBBER, n=6, lvl=1)
    # arka levha (yan levhaların arasında) ve döşeme
    slab(g, [(-(XS - T), 0.80), (XS - T, 0.80), (XS - T, TOP), (-(XS - T), TOP)], [], ZR + T, ZR, 'xy')
    with g.lvl(2):
        rv_line(g, (XS - 0.03, 0.83, ZR), (-(XS - 0.03), 0.83, ZR), 16, (0, 0, -1))
        for xx in (XS - 0.025, -(XS - 0.025)):
            rv_line(g, (xx, 0.86, ZR), (xx, 1.0, ZR), 3, (0, 0, -1))
    boxr(D, -XI, XI, FLOOR - 0.012, FLOOR, ZR + T, ZD, 0x4A4838, PAINT, pat=P_TREAD)
    # arka panel: menteşesi arka levhanın üstünde, katlanınca arka kutuların üstüne yatar (TM 9-710 şekil 47, M16 sol arka)
    yb, yd = TOP - PANEL_H, TOP - PANEL_H + DIP_H
    rp = [(-(XS - 0.02), yb)]
    if o.rear_dip:
        rp += [(-0.58, yb), (-0.46, yd), (0.46, yd), (0.58, yb)]
    rp += [(XS - 0.02, yb), (XS - 0.02, TOP), (-(XS - 0.02), TOP)]
    if o.raised:
        # kalkık arka panel: arka levhanın üstünde, aynı düzlemde, yan panellerin arasında; menteşe dışta
        xr = XS - T - 0.001
        slab(g, [(-xr, TOP + 0.003), (xr, TOP + 0.003), (xr, TOP + PANEL_H), (-xr, TOP + PANEL_H)], [], ZR + T, ZR, 'xy')
        sweep(g, [(xr - 0.01, TOP + PANEL_H - 0.004, ZR + T), (-(xr - 0.01), TOP + PANEL_H - 0.004, ZR + T)],
              [(0, 0), (-0.04, 0), (-0.04, -0.005), (-0.005, -0.005), (-0.005, -0.04), (0, -0.04)], None, PAINT, up=(0, 1, 0))
        with g.lvl(2):
            rv_line(g, (XS - 0.06, TOP + PANEL_H - 0.022, ZR), (-(XS - 0.06), TOP + PANEL_H - 0.022, ZR), 14, (0, 0, -1), r=0.007)
        for xx in (-0.70, -0.15, 0.40, 0.80):
            hinge(g, (xx, TOP + 0.002, ZR - 0.009), (1, 0, 0), 0.010, 0.11, knuckles=3, col=HINGE, lvl=1)
            boxr(g, xx - 0.05, xx + 0.05, TOP - 0.05, TOP - 0.006, ZR - 0.003, ZR, HINGE, PAINT, lvl=1)
            boxr(g, xx - 0.05, xx + 0.05, TOP + 0.010, TOP + 0.055, ZR - 0.003, ZR, HINGE, PAINT, lvl=1)
    else:
        ang = math.radians(o.rear_fold)
        with g.at(Tr(0, TOP + 0.004, ZR - 0.012) @ Rx(ang) @ Tr(0, -TOP, 0)):
            slab(g, rp, [], 0.0, -T, 'xy')
            with g.lvl(2):
                rv_line(g, (XS - 0.06, TOP - 0.03, -T), (-(XS - 0.06), TOP - 0.03, -T), 14, (0, 0, -1), r=0.007)
        for xx in (-0.70, -0.15, 0.40, 0.80):
            hinge(g, (xx, TOP + 0.004, ZR - 0.010), (1, 0, 0), 0.011, 0.11, knuckles=3, col=HINGE, lvl=1)
            boxr(g, xx - 0.05, xx + 0.05, TOP - 0.05, TOP - 0.004, ZR - 0.003, ZR, HINGE, PAINT, lvl=1)
    # çeki kancası (28 in) ve arka tampon kirişi
    boxr(g, -0.45, 0.45, 0.62, 0.80, ZR - 0.06, ZR, None, PAINT, bev=0.008)
    with g.at(Tr(0.0, 0.71, ZR - 0.06)):
        box(g, (0, 0, -0.05), (0.14, 0.14, 0.10), None, PAINT, bev=0.012)
        torus(g, (0, 0.0, -0.16), 'x', 0.05, 0.018, STEEL_C, STEEL, n=16, m=8, a0=math.pi * 0.5, a1=math.pi * 2.0)
        cyl(g, (0, 0, -0.11), 0.03, 0.04, 'z', STEEL_C, STEEL, n=12)
        cyl(g, (0, 0.05, -0.16), 0.008, 0.10, 'x', BRIGHT_C, BRIGHT, n=6, lvl=1)
        with g.lvl(2):
            pin_chain(g, (0.05, 0.05, -0.16), (1, 0, 0))
    for s in (1, -1):
        with g.at(Tr(s * 0.30, 0.70, ZR - 0.06)):
            torus(g, (0, 0, -0.04), 'y', 0.035, 0.012, STEEL_C, STEEL, n=12, m=6, lvl=1)
    # römork prizi (sağ alt)
    cyl(g, (-0.55, 0.86, ZR - 0.03), 0.035, 0.06, 'z', None, PAINT, n=12, bev=0.004, lvl=1)
    rear_stowage(g, o)
    fuel_tanks(g, o)


def rear_stowage(g, o):
    """Arka levhadaki iki kutu (sağda geniş, solda dar; TM 9-710 M16 üstten görünüş), sol kutunun yanında askıda su kovası
    (TM 9-710 §31: kova sol arkada, dışarıda)."""
    z0, z1 = ZR - 0.21, ZR - 0.004       # derinlik ~8 in: TM 9-710 üstten görünüş; uzunluk 256 in (M3 vinçli 249 5/8 in)
    y0, y1 = 1.03, 1.52
    for (x0, x1) in ((-0.82, 0.08), (0.17, 0.58)):
        boxr(Drop(g, (0, 0, 1)), x0, x1, y0, y1 - 0.03, z0, z1, None, PAINT, bev=0.006)
        boxr(Drop(g, DOWN), x0 - 0.008, x1 + 0.008, y1 - 0.035, y1, z0 - 0.008, z1, None, PAINT, bev=0.004)
        with g.lvl(1):
            hinge(g, (0.5 * (x0 + x1), y1 + 0.004, z1 - 0.02), (1, 0, 0), 0.008, (x1 - x0) * 0.8, knuckles=5, col=HINGE)
            for xx in (x0 + 0.08, x1 - 0.08):
                box(g, (xx, y1 - 0.06, z0 - 0.006), (0.04, 0.05, 0.012), STEEL_C, STEEL, bev=0.003)
                torus(g, (xx, y1 - 0.09, z0 - 0.014), 'x', 0.012, 0.004, STEEL_C, STEEL, n=8, m=4)
            # kenar sertleştirme kıvrımı (arka yüzde)
            box(g, (0.5 * (x0 + x1), 0.5 * (y0 + y1), z0 - 0.002), ((x1 - x0) * 0.86, (y1 - y0) * 0.7, 0.004), None, PAINT, bev=0.002)
        with g.lvl(2):
            rv_line(g, (x0 + 0.03, y0 + 0.03, z0), (x1 - 0.03, y0 + 0.03, z0), 4, (0, 0, -1), r=0.006)
    # kova (galvaniz): sol kutunun sol yanında, yan yatık, dibi dışa (TM 9-710 M16 sol arka fotoğrafı)
    with g.at(Tr(0.735, 1.30, ZR - 0.135) @ Rz(math.pi / 2)):
        lathe(g, (0, 0, 0), 'y', [(0.0, -0.13), (0.10, -0.13), (0.125, 0.13), (0.118, 0.13), (0.094, -0.12), (0.0, -0.12)], GALV, STEEL, n=24)
        torus(g, (0, 0.13, 0), 'y', 0.122, 0.006, GALV, STEEL, n=24, m=5)
        torus(g, (0, 0.13, 0), 'z', 0.12, 0.0045, STEEL_C, STEEL, n=16, m=4, a0=0.0, a1=math.pi, lvl=1)
    box(g, (0.60, 1.43, ZR - 0.135), (0.04, 0.03, 0.04), STEEL_C, STEEL, bev=0.004)


def fuel_tanks(g, o):
    """Yakıt depoları: kabinin hemen arkasında iki yanda (TM 9-710 §3i), raf üstünde; dolum boynu ve kapağı, bağ kayışları;
    öndeki depoların üstünde alet çantası (§31)."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            x0, x1, z0, z1, y0, y1 = 0.56, XS - T - 0.01, 0.48, ZD - 0.02, SHELF, SHELF + 0.42
            box(g, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), None, PAINT, bev=0.025, seg=2)
            with g.lvl(1):
                for zz in (z0 + 0.15, z1 - 0.15):
                    strap(g, [(x0 - 0.004, y0, zz), (x0 - 0.004, y1 + 0.004, zz), (x1, y1 + 0.004, zz)], w=0.035, t=0.004, col=STEEL_C, cls=STEEL)
            cyl(g, (x0 + 0.12, y1 + 0.03, z1 - 0.14), 0.045, 0.06, 'y', None, PAINT, n=14, bev=0.005)
            cyl(g, (x0 + 0.12, y1 + 0.068, z1 - 0.14), 0.055, 0.018, 'y', None, PAINT, n=16, bev=0.004)
            cyl(g, (x0 + 0.12, y1 + 0.085, z1 - 0.14), 0.012, 0.02, 'y', STEEL_C, STEEL, n=6, lvl=1)
            g.oil.append((tuple(g.world((x0 + 0.12, y1 + 0.02, z1 - 0.14))), 0.12))
    # alet çantası (kanvas), sol deponun üstünde
    with g.at(Tr(0.76, SHELF + 0.42 + 0.004, 0.80)):
        box(g, (0, 0.06, 0), (0.30, 0.12, 0.50), CANVAS_C, CANVAS, bev=0.04, seg=2, pat=P_WEAVE)
        with g.lvl(1):
            for zz in (-0.14, 0.14):
                strap(g, [(-0.155, 0.0, zz), (-0.155, 0.125, zz), (0.155, 0.125, zz), (0.155, 0.0, zz)], w=0.03, t=0.004, col=LEATHER_C, cls=LEATHER)


# ---------------------------------------------------------------- kabin
def cab(g, o):
    """Kabin: alt yan levhalar, kapılar (görüş kapağı, menteşe, kol), ön cam zırhı (iki görüş kapağı) ve camı, yan kaporta
    (bidon rafları), içeride koltuklar, direksiyon, gösterge paneli, kollar; sol camda ayna; sürücünün sağında yangın söndürücü."""
    D = Drop(g, DOWN)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            # alt yan levha (kapının altı) ve basamak
            slab(g, rect(ZD, 0.70, 2.62, 0.985), [], XS - T, XS, 'zy')
            boxr(D, 0.86, XS - T, 0.655, 0.67, ZD + 0.05, 2.55, HAND, PAINT, pat=P_TREAD)
            for zz in (ZD + 0.10, 2.45):
                # basamak ayağı: basamağın altından şasi kirişine eğik lama
                boxr(g, 0.88, 0.90, 0.61, 0.655, zz - 0.02, zz + 0.02, None, PAINT, lvl=1)
                cylp(g, (0.425, 0.76, zz), (0.89, 0.615, zz), 0.012, None, PAINT, n=6, lvl=1)
            # kapı
            dz0, dz1, dy0, dy1 = ZD + 0.022, ZW - 0.03, 0.995, 1.64
            slab(g, rect(dz0, dy0, dz1, dy1), [], XS - T, XS, 'zy')
            with g.lvl(1):
                # görüş kapağı (üstte, menteşeli), görüş yarığı
                boxr(g, XS, XS + 0.008, 1.47, 1.60, 1.55, 1.92, None, PAINT, bev=0.002)
                hinge(g, (XS + 0.012, 1.605, 1.735), (0, 0, 1), 0.008, 0.30, knuckles=4)
                box(g, (XS + 0.012, 1.50, 1.735), (0.012, 0.025, 0.08), STEEL_C, STEEL, bev=0.003)
                # kapı menteşeleri (önde), kol ve kilit
                for yy in (1.12, 1.50):
                    # kapı ile kaporta arasındaki aralığın üstünde (kanatlar ikisine de oturur)
                    hinge(g, (XS + 0.008, yy, 0.5 * (dz1 + ZW - 0.02)), (0, 1, 0), 0.012, 0.10, knuckles=3, col=HINGE)
                    boxr(g, XS, XS + 0.004, yy - 0.045, yy + 0.045, dz1 - 0.06, ZW + 0.03, HINGE, PAINT)
                handle_bar(g, (XS, 1.30, dz0 + 0.06), (XS, 1.30, dz0 + 0.22), (0.035, 0, 0), r=0.009, col=HAND)
                box(g, (XS + 0.01, 1.22, dz0 + 0.05), (0.02, 0.06, 0.04), STEEL_C, STEEL, bev=0.004)
            with g.lvl(2):
                rv_line(g, (XS, dy1 - 0.02, dz0 + 0.03), (XS, dy1 - 0.02, dz1 - 0.03), 8, (1, 0, 0), r=0.007)
                rv_line(g, (XS, dy0 + 0.02, dz0 + 0.03), (XS, dy0 + 0.02, dz1 - 0.03), 8, (1, 0, 0), r=0.007)
            # yan kaporta (bidon levhası): kapının önü
            slab(g, rect(ZW - 0.02, 0.985, ZC, HOOD_T0), [], XS - T, XS, 'zy')
            slab(g, [(0.56, 0.985), (XS, 0.985), (XS, HOOD_T0), (0.56, HOOD_T0)], [], ZC - 0.004, ZC, 'xy', inner=False)
            with g.lvl(2):
                rv_line(g, (XS, HOOD_T0 - 0.02, ZW), (XS, HOOD_T0 - 0.02, ZC - 0.03), 6, (1, 0, 0), r=0.007)
                rv_line(g, (XS, 1.01, ZW), (XS, 1.01, ZC - 0.03), 6, (1, 0, 0), r=0.007)
                rv_line(g, (XS, 1.01, ZC - 0.02), (XS, HOOD_T0 - 0.04, ZC - 0.02), 6, (1, 0, 0), r=0.007)
            # bidon rafı ve su bidonu (TM 9-710 §31: iki 5 galonluk su kabı, motor kaportası dışı)
            with g.at(Tr(XS, 1.06, 0.5 * (ZW + ZC))):
                boxr(g, 0.0, 0.18, -0.02, 0.0, -0.20, 0.20, None, PAINT, bev=0.003)
                for zz in (-0.19, 0.19):
                    boxr(g, 0.0, 0.18, 0.0, 0.10, zz - 0.006, zz + 0.006, None, PAINT, lvl=1)
                jerrycan(g, (0.088, 0.0, 0.0), ry=0.0)
                strap(g, [(0.0, 0.32, -0.19), (0.18, 0.32, -0.19), (0.18, 0.32, 0.19), (0.0, 0.32, 0.19)], w=0.035, t=0.004, col=STEEL_C, cls=STEEL, W=(0, 1, 0))
                box(g, (0.185, 0.32, 0.0), (0.016, 0.05, 0.05), STEEL_C, STEEL, bev=0.004, lvl=1)
    # ön cam zırhı (savaş: indirilmiş), iki görüş kapağı; arkasında çerçeveli cam
    zf = ZW + 0.02
    slab(g, [(-XS + 0.01, HOOD_T0), (XS - 0.01, HOOD_T0), (XS - 0.01, 1.98), (-XS + 0.01, 1.98)],
         [rrect(0.22, 1.76, 0.74, 1.81, 0.01), rrect(-0.74, 1.76, -0.22, 1.81, 0.01)], zf, zf + TF, 'xy')
    with g.lvl(1):
        for xm in (0.48, -0.48):
            # görüş kapağı (açık: yatay, yarığın üstünde)
            box(g, (xm, 1.835, zf + TF + 0.05), (0.54, 0.008, 0.10), None, PAINT, bev=0.002)
            hinge(g, (xm, 1.83, zf + TF + 0.004), (1, 0, 0), 0.008, 0.40, knuckles=4)
        for s in (1, -1):
            box(g, (s * (XS - 0.03), 1.76, zf - 0.01), (0.05, 0.42, 0.03), None, PAINT, bev=0.004)
    with g.lvl(2):
        rv_line(g, (XS - 0.04, 1.955, zf + TF), (-XS + 0.04, 1.955, zf + TF), 14, (0, 0, 1), r=0.007)
    slab(g, [(-0.93, HOOD_T0 - 0.012), (0.93, HOOD_T0 - 0.012), (0.93, 1.95), (-0.93, 1.95)],
         [rrect(0.04, 1.61, 0.89, 1.92, 0.02), rrect(-0.89, 1.61, -0.04, 1.92, 0.02)], ZW - 0.028, ZW - 0.008, 'xy')
    boxr(g, -0.89, 0.89, 1.61, 1.92, ZW - 0.020, ZW - 0.016, GLASS_C, GLASS)
    # ayna: sol ön cam köşesinde kol ve yuvarlak ayna
    with g.lvl(1):
        cylp(g, (XS - 0.02, 1.90, zf + 0.01), (XS + 0.12, 2.05, zf + 0.04), 0.008, STEEL_C, STEEL, n=6)
        cyl(g, (XS + 0.13, 2.10, zf + 0.04), 0.07, 0.02, 'z', BLACK_C, BLACK, n=16, bev=0.004)
        cyl(g, (XS + 0.13, 2.10, zf + 0.029), 0.062, 0.004, 'z', 0x8A9098, GLASS, n=16)
    # kabin döşemesi, ön perde (göğüs), gösterge paneli
    boxr(D, -XS + T, XS - T, CAB_FL - 0.012, CAB_FL, ZD, ZW, 0x4A4838, PAINT, pat=P_TREAD)
    boxr(g, -XS + T, XS - T, CAB_FL, HOOD_T0, ZW - 0.008, ZW, None, PAINT)
    boxr(g, -XS + T, XS - T, HOOD_T0 - 0.012, HOOD_T0, ZW, ZC, None, PAINT)
    with g.at(Tr(0, 0, ZW - 0.008)):
        boxr(g, -0.85, 0.85, 1.28, 1.48, -0.06, 0.0, 0x46473F, PAINT, bev=0.01)
        for (xx, yy, rr) in ((0.62, 1.39, 0.045), (0.50, 1.39, 0.045), (0.38, 1.39, 0.035), (0.28, 1.39, 0.035), (0.18, 1.40, 0.03)):
            gauge(g, (xx, yy, -0.062), (0, 0, -1), (0, 1, 0), rr, col=BLACK_C, cls=BLACK, lvl=1)
        with g.lvl(1):
            for xx in (0.05, -0.03, -0.11, -0.19):
                cyl(g, (xx, 1.33, -0.07), 0.009, 0.02, 'z', BLACK_C, BLACK, n=8)
    # koltuklar (sürücü solda) ve arkalıkları
    for xx in (0.48, 0.0, -0.48):
        boxr(g, xx - 0.22, xx + 0.22, CAB_FL, 1.22, 1.25, 1.72, None, PAINT, bev=0.01)
        box(g, (xx, 1.27, 1.52), (0.42, 0.09, 0.40), LEATHER_C, LEATHER, bev=0.03, seg=2)
        box(g, (xx, 1.52, 1.29), (0.42, 0.42, 0.08), LEATHER_C, LEATHER, bev=0.03, seg=2, M=Rx(-0.12))
        boxr(g, xx - 0.22, xx + 0.22, CAB_FL, 1.70, 1.23, 1.25, None, PAINT)
    # direksiyon (siyah, 3 kollu), mili ve kutusu
    sc = (0.48, 1.62, 1.80)
    col_dir = Vector((0, -0.55, 0.65)).normalized()
    cylp(g, sc, tuple(Vector(sc) + col_dir * 0.62), 0.024, BLACK_C, BLACK, n=10)
    with g.at(Tr(*sc) @ frame(col_dir)):
        torus(g, (0, 0, 0), 'z', 0.225, 0.013, BLACK_C, BLACK, n=36, m=8)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            cylp(g, (0, 0, -0.01), (0.215 * math.cos(a), 0.215 * math.sin(a), 0.0), 0.009, BLACK_C, BLACK, n=6)
        cyl(g, (0, 0, -0.015), 0.04, 0.04, 'z', BLACK_C, BLACK, n=12)
    # vites ve transfer kolları, el freni (ortada)
    for (xx, zz, ln, kn) in ((0.18, 1.80, 0.52, 0.025), (0.08, 1.75, 0.40, 0.022), (-0.02, 1.74, 0.40, 0.022), (0.27, 1.68, 0.36, 0.0)):
        lever(g, (xx, CAB_FL + 0.02, zz), (xx + 0.02, CAB_FL + ln, zz - 0.12), 0.011, knob=kn or None, lvl=1)
    # pedallar
    with g.lvl(1):
        for xx in (0.60, 0.48, 0.32):
            cylp(g, (xx, CAB_FL - 0.006, 2.05), (xx, CAB_FL + 0.20, 1.96), 0.01, STEEL_C, STEEL, n=6)
            box(g, (xx, CAB_FL + 0.21, 1.955), (0.07, 0.012, 0.09), STEEL_C, STEEL, M=Rx(-0.5), bev=0.003)
    # yangın söndürücü: sürücü koltuğunun sağında (TM 9-710 §31), kelepçeli
    with g.at(Tr(0.22, CAB_FL, 1.58)):
        lathe(g, (0, 0, 0), 'y', [(0.0, 0.0), (0.05, 0.0), (0.052, 0.02), (0.052, 0.33), (0.04, 0.36), (0.0, 0.365)], None, PAINT, n=16)
        cyl(g, (0, 0.38, 0), 0.022, 0.04, 'y', BRASS_C, BRASS, n=10)
        lever(g, (0.0, 0.40, 0.0), (0.0, 0.43, 0.08), 0.007, col=BRASS_C, cls=BRASS, lvl=1)
        for yy in (0.08, 0.26):
            torus(g, (0, yy, 0), 'y', 0.055, 0.006, STEEL_C, STEEL, n=16, m=4, lvl=1)


def side_tools(g, o):
    """Sol kapının altında kısa kürek ve kazma, sağ kapının altında balta ve akü kutusu (TM 9-710 §31)."""
    with g.at(Sc(1, 1, 1)):
        x = XS
        # kürek: ahşap sap (D tutamak), sac ağız, iki kelepçe
        with g.at(Tr(x + 0.022, 0.80, 1.80)):
            cylp(g, (0, 0, -0.425), (0, 0, 0.18), 0.017, WOODH, WOOD, n=8)
            torus(g, (0, 0, -0.465), 'x', 0.05, 0.009, WOODH, WOOD, n=12, m=5, lvl=1)
            prism(g, [(0.18, -0.10), (0.40, -0.09), (0.44, 0.0), (0.40, 0.09), (0.18, 0.10)], -0.004, 0.004, 'zy', None, PAINT, bev=0.002)
        # kazma: ahşap sap, çelik baş
        with g.at(Tr(x + 0.024, 0.90, 1.70)):
            cylp(g, (0, 0, -0.38), (0, 0, 0.42), 0.021, WOODH, WOOD, n=8)
            box(g, (0, 0, 0.40), (0.05, 0.05, 0.08), STEEL_C, STEEL, bev=0.008)
            cylp(g, (0, 0.0, 0.40), (0, 0.24, 0.43), 0.016, STEEL_C, STEEL, n=8, r2=0.004)
            cylp(g, (0, 0.0, 0.40), (0, -0.20, 0.42), 0.018, STEEL_C, STEEL, n=8, r2=0.01)
        for zz in (1.45, 2.10):
            boxr(g, x, x + 0.045, 0.76, 0.95, zz - 0.02, zz + 0.02, None, PAINT, bev=0.004, lvl=1)
            strap(g, [(x + 0.045, 0.95, zz), (x + 0.05, 0.76, zz)], w=0.025, t=0.003, col=LEATHER_C, cls=LEATHER)
    with g.at(Sc(-1, 1, 1)):
        x = XS
        # akü kutusu (zırhlı, menteşeli kapak): sağ kapının altında önde
        with g.at(Tr(x, 0.70, 2.0)):
            boxr(g, 0.0, 0.10, 0.0, 0.27, -0.30, 0.30, None, PAINT, bev=0.006)
            with g.lvl(1):
                boxr(g, 0.10, 0.106, 0.02, 0.25, -0.28, 0.28, None, PAINT, bev=0.002)
                for zz in (-0.2, 0.2):
                    box(g, (0.11, 0.24, zz), (0.012, 0.04, 0.05), STEEL_C, STEEL, bev=0.003)
            with g.lvl(2):
                rv_line(g, (0.106, 0.04, -0.26), (0.106, 0.04, 0.26), 6, (1, 0, 0), r=0.006)
        # balta: kapının altında arkada
        with g.at(Tr(x + 0.02, 0.84, 1.45)):
            cylp(g, (0, 0, -0.30), (0, 0, 0.32), 0.016, WOODH, WOOD, n=8)
            prism(g, [(0.27, -0.03), (0.36, -0.03), (0.38, -0.10), (0.40, 0.03), (0.36, 0.06), (0.27, 0.04)], -0.012, 0.012, 'zy', STEEL_C, STEEL, bev=0.002)
            for zz in (-0.2, 0.2):
                boxr(g, -0.02, 0.025, -0.03, 0.03, zz - 0.015, zz + 0.015, None, PAINT, lvl=1)


# ---------------------------------------------------------------- kaput, çamurluklar, ön
FENDER = [(2.64, 0.73), (2.74, 0.80), (2.86, 0.90), (2.98, 0.98), (3.12, 1.04), (3.28, 1.07), (3.44, 1.08), (3.60, 1.075),
          (3.74, 1.06), (3.86, 1.03), (3.96, 0.98), (4.03, 0.92), (4.08, 0.86), (4.11, 0.80)]
FX0, FX1 = 0.50, 0.975       # çamurluğun iç ve dış kenarı


def fender_y(z):
    P = FENDER
    if z <= P[0][0]:
        return P[0][1]
    for (za, ya), (zb, yb) in zip(P[:-1], P[1:]):
        if za <= z <= zb:
            return lerp(ya, yb, (z - za) / (zb - za))
    return P[-1][1]


HW = (0.52, 0.40)            # kaput üstü yarı genişlik: arkada, önde
BW = (0.62, 0.47)            # kaput yanının y = 1,00'deki yarı genişliği


def hood_side(t, y):
    """Kaput yan levhasının (düzlem) t (0 arka, 1 ön) ve y'deki x'i."""
    hw, bw = lerp(HW[0], HW[1], t), lerp(BW[0], BW[1], t)
    ty = lerp(HOOD_T0, HOOD_T1, t)
    return hw + (y - ty) / (1.00 - ty) * (bw - hw)


def hood(g, o):
    """Zırhlı kaput (TM 9-710 şekil 22-23): eğik yanlar çamurluğa oturur, üstte orta menteşeli iki kapak ve kilitleri; önde
    radyatör zırhı ve kabinden kolla açılan yatay panjurlar (6), arkalarında petek."""
    zb, zf = ZC, ZF
    N = 12
    ts = [k / N for k in range(N + 1)]
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            rows = []
            for t in ts:
                z = lerp(zb, zf, t)
                ty = lerp(HOOD_T0, HOOD_T1, t)
                yb_ = max(0.72, fender_y(z) - 0.012)
                rows.append([(hood_side(t, ty), ty, z), (hood_side(t, yb_), yb_, z)])
            quad_strip(g, rows, out=lambda c: (1, 0.3, 0))
            # yan levhanın üst kenarında cıvata sırası, altta iki kilit
            with g.lvl(2):
                for k in range(11):
                    t = 0.04 + 0.92 * k / 10
                    ty = lerp(HOOD_T0, HOOD_T1, t) - 0.03
                    rv(g, (hood_side(t, ty) + 0.002, ty, lerp(zb, zf, t)), (1, 0.15, 0), 0.007)
            with g.lvl(1):
                for t in (0.28, 0.76):
                    z = lerp(zb, zf, t)
                    yy = max(0.72, fender_y(z) - 0.012) + 0.08
                    box(g, (hood_side(t, yy) + 0.012, yy, z), (0.02, 0.06, 0.05), HAND, PAINT, bev=0.004)
                    cylp(g, (hood_side(t, yy) + 0.02, yy + 0.03, z), (hood_side(t, yy + 0.12) + 0.006, yy + 0.12, z), 0.006, STEEL_C, STEEL, n=6)
                # kapak menteşesi: yan levha ile üst levhanın birleştiği kenar
                hinge(g, (lerp(HW[0], HW[1], 0.5) - 0.005, lerp(HOOD_T0, HOOD_T1, 0.5) + 0.004, lerp(zb, zf, 0.5)),
                      (lerp(HW[0], HW[1], 1) - HW[0], HOOD_T1 - HOOD_T0, zf - zb), 0.009, (zf - zb) * 0.9, knuckles=7, col=HINGE)
    # üst levha (iki kapak) ve orta menteşe, tutamaklar
    top = [[(-HW[0], HOOD_T0, zb), (HW[0], HOOD_T0, zb)], [(-HW[1], HOOD_T1, zf), (HW[1], HOOD_T1, zf)]]
    quad_strip(g, top, out=lambda c: (0, 1, 0))
    with g.lvl(1):
        hinge(g, (0.0, 0.5 * (HOOD_T0 + HOOD_T1) + 0.004, 0.5 * (zb + zf)), (0, HOOD_T1 - HOOD_T0, zf - zb), 0.010, (zf - zb) * 0.94, knuckles=9, col=HINGE)
        for t in (0.2, 0.78):
            zz = lerp(zb, zf, t)
            yy = lerp(HOOD_T0, HOOD_T1, t)
            for s in (1, -1):
                handle_bar(g, (s * 0.16, yy, zz - 0.06), (s * 0.16, yy, zz + 0.06), (0, 0.03, 0), r=0.007, col=HAND)
    with g.lvl(2):
        for s in (1, -1):
            rv_line(g, (s * (HW[0] - 0.03), HOOD_T0 + 0.001, zb + 0.05), (s * (HW[1] - 0.03), HOOD_T1 + 0.001, zf - 0.05), 10, (0, 1, 0.09), r=0.007)
    # radyatör zırhı: çerçeve, 6 yatay panjur, arkada petek; panjur kolu solda
    with g.at(Tr(0, 0, zf)):
        slab(g, [(-0.47, 0.84), (0.47, 0.84), (0.47, 1.0), (0.40, HOOD_T1), (-0.40, HOOD_T1), (-0.47, 1.0)],
             [rrect(-0.39, 1.03, 0.39, HOOD_T1 - 0.04, 0.01)], -TF, 0.0, 'xy')
        ys = [1.045 + k * 0.061 for k in range(6)]
        for yy in ys:
            box(g, (0, yy + 0.02, -0.006), (0.78, 0.07, 0.008), None, PAINT, M=Rx(0.6), bev=0.002)
            cyl(g, (0, yy + 0.02, -0.006), 0.0055, 0.80, 'x', STEEL_C, STEEL, n=6, lvl=1)
        boxr(Drop(g, (0, 0, -1)), -0.39, 0.39, 1.03, HOOD_T1 - 0.04, -0.14, -0.12, 0x2A2B28, STEEL, pat=P_PERF)
        # petek çerçevesi: yanlarda eğik kaput yan levhasının içine (petek düzleminde levha x 0,488 → 0,423), üstte üst depo kaput
        # üst levhasının altına değer
        for s in (1, -1):
            with g.at(Sc(s, 1, 1)):
                prism(g, [(0.36, 1.0), (0.485, 1.0), (0.42, 1.41), (0.36, 1.41)], -0.15, -0.11, 'xy', None, PAINT, bev=0.003)
        boxr(g, -0.41, 0.41, HOOD_T1 - 0.04, 1.46, -0.16, -0.10, None, PAINT, bev=0.006)
        with g.lvl(1):
            cylp(g, (0.36, 1.04, 0.008), (0.36, HOOD_T1 - 0.05, 0.008), 0.006, STEEL_C, STEEL, n=6)
            cyl(g, (0, 0.92, 0.004), 0.035, 0.01, 'z', None, PAINT, n=12)
            # alt kenarda çeki gözü ve krank deliği kapağı
            torus(g, (0.0, 0.88, 0.03), 'x', 0.025, 0.008, STEEL_C, STEEL, n=10, m=5)
        with g.lvl(2):
            rv_line(g, (-0.44, 0.87, 0.0), (0.44, 0.87, 0.0), 9, (0, 0, 1), r=0.007)
            for s in (1, -1):
                rv_line(g, (s * 0.445, 0.885, 0.0), (s * 0.445, 0.985, 0.0), 2, (0, 0, 1), r=0.007)
                rv_line(g, (s * 0.442, 1.06, 0.0), (s * 0.40, 1.375, 0.0), 4, (0, 0, 1), r=0.007)


def fender(g):
    """Ön çamurluk (sac): tekerleğin üstünde yay, önde tampon hizasına iner, arkada basamağa; kıvrık dış kenar, iç kalkan,
    destek çubukları. Üst ve alt yüzü ayrı adalar."""
    zc, yc = ZA, FW_R
    rows = [[(FX0, y, z), (FX1, y, z)] for (z, y) in FENDER]
    sheet2(g, rows, lambda p: (p[0], yc, zc))
    with g.lvl(1):
        tube(g, [(FX1, y - 0.004, z) for (z, y) in FENDER], 0.011, None, PAINT, n=8)
    # iç kalkan: tekerlek yuvasının iç yanı (tekerleğe bakar)
    rows = []
    for (z, y) in FENDER[2:-2]:
        rows.append([(FX0 + 0.01, y - 0.004, z), (FX0 + 0.01, max(0.60, y - 0.34), z)])
    quad_strip(g, rows, out=lambda c: (1, 0, 0))
    with g.lvl(1):
        cylp(g, (0.42, 0.80, 3.95), (0.80, fender_y(4.0) - 0.01, 4.0), 0.012, None, PAINT, n=8)
        cylp(g, (0.42, 0.80, 2.95), (0.80, fender_y(2.90) - 0.01, 2.90), 0.012, None, PAINT, n=8)
    with g.lvl(2):
        for zz in (3.2, 3.367, 3.533, 3.7):
            rv(g, (FX0 + 0.03, fender_y(zz) + 0.0005, zz), (0, 1, 0), 0.006)


def headlight(g, c, cage=False):
    """Far (mühürlü far, mermi biçimli gövde, açık cam), üstünde karartma işaret lambası (küçük mermi gövde, maskeli cam); farın iç
    yanında yassı lama çalı koruması: lamba ayağının pabucundan öne ve yukarı, farın ön üstünden geriye kıvrılır, ucu göz olur
    (Rétromobile 2015 ve Collings Vakfı M16 fotoğrafları). cage: yerine tel kafes (M13: TM 9-1223 çizimi, TM 9-710 şekil 17):
    çamurluğa iki ayakla oturan, farın önünde ve üstünde dört kemer, ön halka. Yerel +x dışarı (çağıran aynalar)."""
    if cage:
        _lamp(g, c)
        with g.at(Tr(*c)):
            # tel kafes: arkada farın kulağına bağlanan halka, önde küçük halka; aralarında altı tel; altta iki ayak
            rr0, rr1, zr0, zr1, yc = 0.118, 0.085, -0.035, 0.115, 0.10
            torus(g, (0, yc, zr0), 'z', rr0, 0.0055, None, PAINT, n=20, m=4)
            torus(g, (0, yc, zr1), 'z', rr1, 0.0055, None, PAINT, n=16, m=4)
            for k in range(6):
                a = math.pi / 6 + k * math.pi / 3
                p0 = (rr0 * math.cos(a), yc + rr0 * math.sin(a), zr0)
                pm = ((rr0 + 0.012) * math.cos(a), yc + (rr0 + 0.012) * math.sin(a), 0.5 * (zr0 + zr1))
                p1 = (rr1 * math.cos(a), yc + rr1 * math.sin(a), zr1)
                tube(g, [p0, pm, p1], 0.005, None, PAINT, n=6)
            for xx in (-0.07, 0.07):
                cylp(g, (xx, yc - rr0 * 0.75, zr0), (xx * 1.2, -0.095, zr0 - 0.02), 0.007, None, PAINT, n=6)
                box(g, (xx * 1.2, -0.10, zr0 - 0.02), (0.035, 0.008, 0.04), None, PAINT, bev=0.002)
        return
    _lamp(g, c)
    with g.at(Tr(*c)):
        # çalı koruması: pabuç (çamurluğa oturan dik levha) ve lamba ayağına bağı, yassı lama kemer ve uç gözü
        xg = -0.075
        prism(g, [(-0.03, -0.068), (0.10, -0.125), (0.105, -0.03), (0.06, 0.005), (-0.03, -0.02)], xg - 0.005, xg + 0.005, 'zy', None, PAINT, bev=0.002)
        box(g, (xg / 2, -0.04, 0.0), (abs(xg), 0.025, 0.03), None, PAINT, bev=0.003)
        arc = [(-0.05, 0.075), (0.0, 0.135), (0.07, 0.163), (0.15, 0.168), (0.22, 0.145), (0.27, 0.10), (0.295, 0.04), (0.30, -0.02)]
        sweep(g, [(xg, yy, zz) for (yy, zz) in arc], [(-0.016, -0.0045), (0.016, -0.0045), (0.016, 0.0045), (-0.016, 0.0045)], None, PAINT, up=(1, 0, 0))
        with g.lvl(1):
            torus(g, (xg, 0.296, -0.046), 'x', 0.026, 0.0075, None, PAINT, n=14, m=4)


def _lamp(g, c):
    """Far gövdesi, camı ve üstündeki karartma işaret lambası."""
    with g.at(Tr(*c)):
        cylp(g, (0, -0.10, 0.0), (0, 0.0, 0.0), 0.02, None, PAINT, n=8)
        lathe(g, (0, 0.10, 0), 'z', [(0.0, -0.10), (0.07, -0.09), (0.095, -0.04), (0.1, 0.02), (0.1, 0.045), (0.09, 0.05)], None, PAINT, n=20)
        cyl(g, (0, 0.10, 0.052), 0.088, 0.006, 'z', 0x9AA4A8, GLASS, n=20)
        with g.lvl(1):
            torus(g, (0, 0.10, 0.052), 'z', 0.092, 0.006, None, PAINT, n=20, m=4)
            # karartma işaret lambası: ayak, mermi gövde, cam ve maske
            cylp(g, (0, 0.19, -0.03), (0, 0.226, -0.03), 0.009, None, PAINT, n=6)
            lathe(g, (0, 0.245, -0.03), 'z', [(0.0, -0.06), (0.016, -0.055), (0.024, -0.03), (0.026, 0.02), (0.022, 0.026)], None, PAINT, n=12)
            cyl(g, (0, 0.245, -0.006), 0.020, 0.004, 'z', 0x8E9694, GLASS, n=12)
            box(g, (0.0, 0.245, -0.003), (0.034, 0.010, 0.003), BLACK_C, BLACK)


def net_roll(g):
    """Sağ ön çamurlukta sarılı kamuflaj ağı (kullanıcının M13 görselleri): çamurluğun üstünde yatık, iki kayışla bağlı yumru
    rulo; ağ dokusu (örgü deseni), sargının uçları dağınık."""
    xc = -0.725
    # yumrular çamurluğun eğrisine oturur (her biri kendi z'sindeki çamurluk yüksekliğinde)
    for (z, r, dx) in ((3.06, 0.095, 0.012), (3.19, 0.125, -0.006), (3.34, 0.142, 0.0), (3.49, 0.138, 0.01), (3.62, 0.11, -0.008)):
        sphere(g, (xc + dx, fender_y(z) + r * 0.80, z), r, ROPE_C, CANVAS, n=14, m=8, sy=0.82, pat=P_WEAVE)
    with g.lvl(1):
        for zz in (3.24, 3.50):
            yb = fender_y(zz)
            strap(g, [(xc + 0.135, yb + 0.004, zz), (xc + 0.155, yb + 0.12, zz), (xc, yb + 0.245, zz), (xc - 0.155, yb + 0.12, zz),
                      (xc - 0.135, yb + 0.004, zz)], w=0.035, t=0.004, col=CANVAS_C, cls=CANVAS, W=(0, 0, 1))
        # sargının dağınık ucu
        sphere(g, (xc + 0.09, fender_y(3.40) + 0.06, 3.40), 0.07, ROPE_C, CANVAS, n=10, m=6, sy=0.7, pat=P_WEAVE)


def front_end(g, o):
    """Çamurluklar, farlar, tampon, çeki kancaları, çeki halatı; vinç (Tulsa tipi: tambur, halat, sol uçta dişli kutusu, kılavuz
    makaraları) ya da kazık silindiri."""
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            fender(g)
            headlight(g, (0.66, fender_y(3.86) + 0.07, 3.86), cage=o.cage)
    if o.net:
        net_roll(g)
    # tampon (U kesit, kalın) ve uzatmalar
    zb0, zb1 = bumper_z(o)
    boxr(g, -0.985, 0.985, 0.60, 0.84, zb0, zb1, None, PAINT, bev=0.012)
    with g.lvl(2):
        rv_line(g, (0.9, 0.80, zb1), (-0.9, 0.80, zb1), 12, (0, 0, 1), r=0.009)
        rv_line(g, (0.9, 0.64, zb1), (-0.9, 0.64, zb1), 12, (0, 0, 1), r=0.009)
    for s in (1, -1):
        with g.at(Sc(s, 1, 1)):
            if zb0 > 4.12:
                boxr(g, 0.36, 0.43, 0.62, 0.82, 4.10, zb0, None, PAINT, bev=0.006)
            # çeki kancası (C): vinçli araçta tamponun önünde, silindirli araçta tamponun üstünde (ağzı yukarı ve geriye)
            if o.front == 'winch':
                with g.at(Tr(0.62, 0.72, zb1)):
                    box(g, (0, 0, 0.03), (0.08, 0.12, 0.06), None, PAINT, bev=0.008)
                    torus(g, (0, 0.0, 0.11), 'x', 0.055, 0.02, None, PAINT, n=14, m=8, a0=math.pi * 0.35, a1=math.pi * 1.9)
            else:
                with g.at(Tr(0.70, 0.84, (zb0 + zb1) / 2)):
                    box(g, (0, 0.025, 0.0), (0.08, 0.05, 0.10), None, PAINT, bev=0.008)
                    torus(g, (0, 0.105, 0.0), 'x', 0.055, 0.02, None, PAINT, n=14, m=8, a0=math.pi * 0.85, a1=math.pi * 2.4)
    # çeki halatı: tamponun üstünde sarılı (TM §31 "on front bumpers")
    with g.lvl(1):
        for k in range(5):
            yy = 0.85 + 0.018 * (k % 2)
            tube(g, [(0.85 - 0.02 * k, yy, zb0 + 0.02), (0.30, yy + 0.01, zb0 + 0.03), (-0.30, yy + 0.01, zb0 + 0.04), (-0.85 + 0.02 * k, yy, zb0 + 0.03)],
                 0.0095, 0x4C4A46, STEEL, n=6)
        for xx in (0.7, -0.7):
            strap(g, [(xx, 0.84, zb0 - 0.01), (xx, 0.89, zb0 + 0.035), (xx, 0.84, zb0 + 0.10)], w=0.025, t=0.004, col=STEEL_C, cls=STEEL, W=(1, 0, 0))
    if o.front == 'winch':
        winch(g)
    else:
        roller(g, zb1)


def winch(g):
    """Vinç (Tulsa 18G tipi; TM 9-710): şasi uzatmalarında, tamponun arkasında; halatlı tambur, solda yuvarlak dişli kutusu,
    tamponda dört makaralı kılavuz, kanca."""
    zc, yc = 4.24, 0.86
    # vinç şasi uzatmalarının (x ±0,36…0,43) arasında: tambur ve dişli kutusu içte, yan levhalar kirişlere bindirilir
    with g.at(Tr(-0.06, yc, zc)):
        cylp(g, (-0.30, 0, 0), (0.24, 0, 0), 0.075, STEEL_C, STEEL, n=20)
        for xx in (-0.292, 0.24):
            cyl(g, (xx, 0, 0), 0.15, 0.016, 'x', None, PAINT, n=24, bev=0.003)
        # sarılı halat (3/4 in, üç kat): görünen dış kat sarım sarım dalgalı yüzey; dalganın eğimi 19°, UV'de tek dilim kalır
        # (eski helezon borular 1.000'i aşkın ada açıyordu). İç katlar görünmez.
        prof = []
        for k in range(61):
            prof.append((0.1255 if k % 2 else 0.1225, -0.284 + 0.516 * k / 60))
        lathe(g, (0, 0, 0), 'x', prof, 0x4C4A46, STEEL, n=24)
        # dişli kutusu (sol uçta, yuvarlak): dış yüzü sol yan levhaya cıvatalı
        lathe(g, (0.34, 0.0, 0.0), 'x', [(0.0, -0.09), (0.20, -0.09), (0.22, -0.06), (0.22, 0.05), (0.19, 0.08), (0.0, 0.08)], None, PAINT, n=28)
        # yan levhalar: sağda tam boy (yatak), solda alçak (dişli kutusunun yuvarlağı üstte görünür)
        prism(g, [(-0.20, -0.22), (0.24, -0.22), (0.24, 0.0), (0.10, 0.16), (-0.12, 0.16), (-0.20, 0.0)], -0.348, -0.332, 'zy', None, PAINT, bev=0.003)
        prism(g, [(-0.20, -0.22), (0.24, -0.22), (0.24, -0.07), (0.12, 0.0), (-0.14, 0.0), (-0.20, -0.07)], 0.42, 0.436, 'zy', None, PAINT, bev=0.003)
        # dişli kutusu kapağının cıvataları: levhanın önündekiler levhada, üsttekiler kapak yüzünde
        lp = [(-0.20, -0.22), (0.24, -0.22), (0.24, -0.07), (0.12, 0.0), (-0.14, 0.0), (-0.20, -0.07)]
        for k in range(12):
            a = 0.13 + 2 * math.pi * k / 12
            q = (0.18 * math.cos(a), 0.18 * math.sin(a))
            xx = 0.436 if inside(q, lp, 0.012) else 0.42
            nut(g, (xx, q[1], q[0]), (1, 0, 0), 0.017)
        cyl(g, (0.43, -0.05, 0.10), 0.03, 0.05, 'x', None, PAINT, n=12)
        cyl(g, (-0.326, 0, 0), 0.06, 0.05, 'x', None, PAINT, n=14)
        with g.lvl(2):
            nut_ring(g, (-0.348, 0, 0), (-1, 0, 0), 0.04, 6, 0.015)
        # kavrama kolu
        lever(g, (0.25, 0.12, -0.08), (0.30, 0.30, -0.14), 0.012, knob=0.02, col=STEEL_C, lvl=1)
    # kılavuz: tamponun ortasında dört makara
    with g.at(Tr(0, 0.72, 4.64)):
        boxr(g, -0.14, 0.14, -0.09, 0.09, 0.0, 0.05, None, PAINT, bev=0.006)
        for xx in (-0.07, 0.07):
            cyl(g, (xx, 0, 0.055), 0.022, 0.12, 'y', BRIGHT_C, BRIGHT, n=12)
        for yy in (-0.06, 0.06):
            cyl(g, (0, yy, 0.055), 0.022, 0.12, 'x', BRIGHT_C, BRIGHT, n=12)
    # halat tamburdan kılavuza ve kanca
    tube(g, [(-0.05, yc - 0.10, zc + 0.06), (-0.02, 0.76, 4.45), (0.0, 0.72, 4.62), (0.0, 0.70, 4.72)], 0.0085, 0x4C4A46, STEEL, n=6)
    with g.at(Tr(0.0, 0.66, 4.74)):
        torus(g, (0, 0, 0), 'x', 0.04, 0.012, STEEL_C, STEEL, n=12, m=6, a0=math.pi * 0.4, a1=math.pi * 2.0)
        cyl(g, (0, 0.05, 0), 0.016, 0.03, 'y', STEEL_C, STEEL, n=10)


def roller(g, zb1):
    """Kazık silindiri (TM 9-1223'ün M13 çizimi, kullanıcının resimleri): tamponun önünde iki yan levhada; levhaları tamponun
    üstünden uzanan köşebentlere bağlı dikey helezon yaylar tutar. Yer: M3'te silindirli boy vinçliden 7 in kısa (TM 9-710
    tablo) → ön yüzü z_h ≈ 4,57; yaklaşma açısı 37° (TM) silindirin altını ~0,6 m'de ister (ölçüler tahmin)."""
    zc, yc, R, L = zb1 + 0.16, 0.74, 0.15, 0.455
    with g.at(Tr(0, yc, zc)):
        # tambur: kenarları yuvarlatılmış kalın sac, iki ucunda kaynaklı kapak
        lathe(g, (0, 0, 0), 'x', [(0.0, -L), (R - 0.014, -L), (R, -L + 0.014), (R, L - 0.014), (R - 0.014, L), (0.0, L)], None, PAINT, n=36)
        with g.lvl(1):
            for xx in (-L + 0.03, L - 0.03):
                torus(g, (xx, 0, 0), 'x', R + 0.001, 0.0035, None, PAINT, n=36, m=4)
            for s_ in (1, -1):
                cyl(g, (s_ * (L + 0.004), 0, 0), 0.05, 0.008, 'x', None, PAINT, n=16)
        for s_ in (1, -1):
            # mil ucu ve somunu, yan levha
            cyl(g, (s_ * (L + 0.03), 0, 0), 0.03, 0.06, 'x', STEEL_C, STEEL, n=12)
            with g.lvl(2):
                nut(g, (s_ * (L + 0.064), 0, 0), (s_, 0, 0), 0.022)
            a0, a1 = sorted((s_ * (L + 0.014), s_ * (L + 0.034)))
            arm = [(zb1 - zc - 0.002, -0.11), (-0.05, -0.085), (0.03, -0.075), (0.07, -0.045), (0.085, 0.0), (0.07, 0.05),
                   (0.03, 0.08), (-0.05, 0.09), (zb1 - zc - 0.002, 0.10)]
            prism(g, arm, a0, a1, 'zy', None, PAINT, bev=0.003)
            with g.lvl(2):
                for (zz, yy) in ((-0.12, -0.06), (-0.12, 0.06)):
                    nut(g, (s_ * (L + 0.036), yy, zz), (s_, 0, 0), 0.014)
            # yay: kolun dış yanındaki tablayla tamponun üstünden uzanan köşebent arasında
            xs = s_ * (L + 0.085)
            b0, b1 = sorted((s_ * (L + 0.034), s_ * (L + 0.13)))
            boxr(g, b0, b1, 0.055, 0.07, -0.08, 0.0, None, PAINT, bev=0.003)
            boxr(g, b0, b1, 0.205, 0.22, -0.08, 0.0, None, PAINT, bev=0.003)
            boxr(g, b0, b1, 0.205, 0.22, zb1 - zc - 0.002, -0.08, None, PAINT, bev=0.003)
            boxr(g, b0, b1, 0.10, 0.22, zb1 - zc - 0.002, zb1 - zc + 0.014, None, PAINT, bev=0.003)
            cyl(g, (xs, 0.077, -0.04), 0.036, 0.014, 'y', None, PAINT, n=14)
            cyl(g, (xs, 0.198, -0.04), 0.036, 0.014, 'y', None, PAINT, n=14)
            spring(g, (xs, 0.084, -0.04), (xs, 0.191, -0.04), 0.03, 0.0065, 5.5, col=STEEL_C, cls=STEEL, n=6)
            with g.lvl(1):
                cylp(g, (xs, 0.084, -0.04), (xs, 0.191, -0.04), 0.009, STEEL_C, STEEL, n=8)


# ---------------------------------------------------------------- toplu kurulum
class Opt:
    def __init__(self, zm, front='winch', panels=None, rear_dip=True, rear_fold=54.5, raised=False, cage=False, net=False):
        self.zm = zm
        self.front = front
        self.rear_fold = rear_fold      # arka panelin sarkık duruştan dışa açısı (54,5: arka kutuların kapağının arka kenarına yaslanır)
        self.raised = raised            # yan ve arka paneller kalkık (M13); değilse katlı, dışta sarkar (M16)
        self.cage = cage                # farlarda tel kafes koruma (M13); değilse yassı lama kemer (M16)
        self.net = net                  # sağ ön çamurlukta sarılı kamuflaj ağı
        # katlı yan paneller: (z0, z1, oyuk (d0, d1) ya da None), gövde ekseninde
        self.panels = panels or [(ZR, ZD - 0.01, None)]
        self.rear_dip = rear_dip


def hull(g, o):
    """Bütün sabit gövde (base parçasında çağrılır)."""
    with g.at(Tr(0, 0, -o.zm)):
        frame_rails(g, o)
        running_gear(g, o)
        front_axle(g)
        drivetrain(g)
        body(g, o)
        cab(g, o)
        side_tools(g, o)
        hood(g, o)
        front_end(g, o)


def game_z(o, zh):
    return zh - o.zm


# ---------------------------------------------------------------- .50 M2 HB ve 200'lük M2 sandığı (M13 ve M16 ortak)
# TM 9-223 / TM 9-710 §184: tüfek 82 lb, namlu 45 in (1,143 m), boy 65 3/8 in (1,661 m); sandık dolu 89 lb, 200 fişek.
GUNC = 0x2C2E30        # fosfatlı kara çelik (gövde)
BARC = 0x303234        # namlu
BRASSR = 0xB08A44      # fişek kovanı


def m2_receiver(g, x, dy, zb, feed=1, lvl=None):
    """M2 HB gövdesi (beşikte): zb arka kapak; feed = +1 fişek sol yandan (+x), -1 sağdan. Kurma kolu besleme yanının tersinde
    değil, aynı yanda (M45'te dış yanda). Arka kapakta tetik solenoidi (TM 9-223 şekil: solenoid J)."""
    with g.at(Tr(x, dy, zb)):
        # arka kapak (tampon yuvası): üstü yuvarlak levha
        prism(g, [(-0.052, -0.075), (0.052, -0.075), (0.052, 0.045), (0.03, 0.078), (-0.03, 0.078), (-0.052, 0.045)], 0.0, 0.045, 'xy', GUNC, STEEL, bev=0.006)
        cyl(g, (0, 0.0, -0.012), 0.028, 0.03, 'z', GUNC, STEEL, n=12, bev=0.004)
        # gövde kutusu ve yan perçinleri
        boxr(g, -0.055, 0.055, -0.07, 0.07, 0.045, 0.52, GUNC, STEEL, bev=0.005)
        # besleme kapağı (üstte) ve mandalı
        boxr(g, -0.05, 0.05, 0.07, 0.092, 0.20, 0.47, GUNC, STEEL, bev=0.006)
        box(g, (0, 0.096, 0.46), (0.03, 0.012, 0.03), GUNC, STEEL, bev=0.003)
        # ön (muylu bloğu) ve namlu yatağı (delikli kovan)
        boxr(g, -0.058, 0.058, -0.075, 0.075, 0.52, 0.585, GUNC, STEEL, bev=0.006)
        cyl(g, (0, 0, 0.705), 0.036, 0.24, 'z', GUNC, STEEL, n=16, pat=P_PERF)
        cyl(g, (0, 0, 0.83), 0.039, 0.018, 'z', GUNC, STEEL, n=16, bev=0.003)
        with g.lvl(1 if lvl is None else lvl):
            # besleme ağzı (besleme yanında, yan levhanın üstünde, besleme kapağının altında) ve kılavuz
            box(g, (feed * 0.056, 0.049, 0.39), (0.006, 0.036, 0.13), 0x1A1B1C, STEEL)
            # kurma kolu (aynı yanda, yan levhanın ortasının altında): kızak ve T kol
            boxr(g, min(feed * 0.055, feed * 0.064), max(feed * 0.055, feed * 0.064), -0.046, -0.012, 0.08, 0.36, GUNC, STEEL)
            cylp(g, (feed * 0.064, -0.029, 0.14), (feed * 0.11, -0.029, 0.14), 0.008, GUNC, STEEL, n=8)
            cylp(g, (feed * 0.11, -0.06, 0.14), (feed * 0.11, 0.0, 0.14), 0.011, GUNC, STEEL, n=8)
            # boşalan kovan ağzı (altta)
            box(g, (0, -0.074, 0.40), (0.06, 0.006, 0.08), 0x1A1B1C, STEEL)
            # tetik solenoidi (arka kapakta, altta) ve kablosu
            cylp(g, (0, -0.05, -0.005), (0, -0.05, -0.085), 0.022, GUNC, STEEL, n=12)
            cyl(g, (0, -0.05, -0.09), 0.025, 0.012, 'z', GUNC, STEEL, n=12, bev=0.003)
        with g.lvl(2):
            for (yy, zz) in ((0.045, 0.09), (0.045, 0.30), (0.045, 0.48), (-0.045, 0.09), (-0.045, 0.30), (-0.045, 0.48)):
                for sx in (-1, 1):
                    rv(g, (sx * 0.055, yy, zz), (sx, 0, 0), 0.0055, GUNC, STEEL)
            cable(g, (0, -0.05, -0.095), (0, -0.16, -0.05), 0.02, 0.006, lvl=2)


def m2_barrel(g, x, dy, z0, z1):
    """Ağır namlu (geri tepen kısım): z0 yatağın içinde, z1 namlu ağzı."""
    with g.at(Tr(x, dy, 0)):
        cylp(g, (0, 0, z0), (0, 0, z1 - 0.03), 0.0245, BARC, STEEL, n=14, r2=0.0205)
        cylp(g, (0, 0, z1 - 0.03), (0, 0, z1), 0.0215, BARC, STEEL, n=14, r2=0.0205)
        cyl(g, (0, 0, z1 + 0.001), 0.008, 0.002, 'z', 0x0C0C0C, BLACK, n=10)


def chest(g, x0, x1, dy0, dy1, dz0, dz1, lvl=None, throat=0, faces=(1, -1)):
    """200 fişeklik M2 sandığı. Geniş yüzleri öne ve arkaya bakar (TM 9-223 M45 şekilleri; VMMV'deki M16: arka yüzde "TO LOAD
    REEL" ve makara kapağı): mezar taşı biçimi (düz alt, üstü x boyunca yuvarlak), z boyunca kalınlık. Görünen geniş yüzlerde
    (faces: +1 ön, -1 arka) makara kapağı, topuzu ve U tutamak; kapak çizgisinde çevre kordonu ve iki yanda mandal.
    throat: besleme ağzının yanı (+1/-1, 0 yok)."""
    W = x1 - x0
    R = W / 2
    xc = (x0 + x1) / 2
    yt = dy1 - R
    zc = (dz0 + dz1) / 2
    poly = [(x0, dy0), (x1, dy0), (x1, yt)] + [(xc + R * math.cos(math.radians(a)), yt + R * math.sin(math.radians(a))) for a in range(15, 180, 15)] + [(x0, yt)]
    prism(g, poly, dz0, dz1, 'xy', None, PAINT, bev=0.006)
    with g.lvl(1 if lvl is None else lvl):
        for (zf, s) in ((dz1, 1), (dz0, -1)):
            if s not in faces:
                continue
            # makara kapağı: basık disk (kenarı pahlı), göbek ve ortadaki topuz
            lathe(g, (xc, yt, zf), 'z', [(R * 0.80, 0.0), (R * 0.80, s * 0.006), (R * 0.76, s * 0.010), (0.0, s * 0.010)], None, PAINT, n=24)
            lathe(g, (xc, yt, zf + s * 0.010), 'z', [(0.034, 0.0), (0.034, s * 0.008), (0.026, s * 0.012), (0.012, s * 0.012), (0.012, s * 0.020), (0.0, s * 0.020)],
                  STEEL_C, STEEL, n=10)
            # U tutamak (alt yarıda)
            handle_bar(g, (xc - 0.075, dy0 + 0.085, zf), (xc + 0.075, dy0 + 0.085, zf), (0, 0, s * 0.024), r=0.006, col=HAND)
        # kapak çizgisi (çevre kordonu) ve iki yanda mandal
        box(g, (xc, yt - 0.01, zc), (W + 0.006, 0.014, dz1 - dz0 + 0.006), None, PAINT)
        for (xx, s) in ((x0, -1), (x1, 1)):
            box(g, (xx + s * 0.006, yt - 0.04, zc), (0.010, 0.045, 0.05), STEEL_C, STEEL)
            cyl(g, (xx + s * 0.010, yt - 0.06, zc), 0.006, 0.03, 'z', STEEL_C, STEEL, n=6)
        if throat:
            xx = x1 if throat > 0 else x0
            box(g, (xx + throat * 0.002, dy0 + 0.05, zc), (0.006, 0.06, (dz1 - dz0) * 0.72), 0x1A1B1C, STEEL)


def belt(g, p0, p1, n, lvl=2):
    """Fişek şeridi: p0'dan p1'e n fişek (kovanlar namluya paralel, z boyunca), arada bağlantı halkaları."""
    p0, p1 = Vector(p0), Vector(p1)
    with g.lvl(lvl):
        for k in range(n):
            c = p0.lerp(p1, (k + 0.5) / n)
            cylp(g, (c.x, c.y, c.z - 0.045), (c.x, c.y, c.z + 0.035), 0.0105, BRASSR, BRASS, n=8)
            cylp(g, (c.x, c.y, c.z + 0.035), (c.x, c.y, c.z + 0.075), 0.0105, 0x3A3B3C, STEEL, n=8, r2=0.004)
            box(g, (c.x, c.y, c.z - 0.01), (0.014, 0.024, 0.05), 0x3A3B3C, STEEL)


# ---------------------------------------------------------------- boya kancası (M16 ve M13 ortak)
AA = 0.012             # işaret kenarının yumuşaması (m; dokuda ~1 piksel)


def _box5(a):
    """Dokunun kendi ızgarasında 5×5 piksel ortalaması (toplam tablosuyla)."""
    import numpy as np
    c = np.cumsum(np.cumsum(np.pad(a.astype(np.float64), ((3, 2), (3, 2))), 0), 1)
    return ((c[5:, 5:] - c[:-5, 5:] - c[5:, :-5] + c[:-5, :-5]) / 25.0).astype(np.float32)


def _star_d(u, v, R):
    """Beş köşeli yıldızın kenarına işaretli uzaklık (m, içte eksi); bir köşe +v yönünde."""
    import numpy as np
    rho = np.hypot(u, v)
    a = np.abs(((np.arctan2(u, v) + np.pi / 5) % (2 * np.pi / 5)) - np.pi / 5)
    px, py = rho * np.sin(a), rho * np.cos(a)
    ri = R * 0.381966
    ex, ey = ri * math.sin(math.pi / 5), ri * math.cos(math.pi / 5) - R
    return (ex * (py - R) - ey * px) / math.hypot(ex, ey)


def _ring_c(rho, ang5, r0, r1, gap):
    """Çember şeridi (r0..r1) kaplaması, yumuşak kenarlı; gap > 0 ise yıldız köşelerinin hizasında kalıp köprüsü (yarı açı, rad)."""
    import numpy as np
    c = np.clip(0.5 + np.minimum(rho - r0, r1 - rho) / AA, 0, 1)
    if gap > 0:
        c = c * np.clip(0.5 + rho * (ang5 - gap) / AA, 0, 1)
    return c


def weather(P, V):
    """Koşucunun eskitmesinden önce (V aracın modülü: ZM, OPT, STAR, STAR_SIDE, SIDE_RING, STAR_HOOD, HOOD_RING, DUST, MUD,
    RUST, WEAR, PITCH, TIPS, SOOT): gizli yüzlerin ortam gölgesi, beyaz yıldızlar, palet bandında çamur ve toz, kılavuz uçları
    parlak, yürüyüş takımında çamur, koyu lastik ve dişlerde toz, egzoz isi, elle aşınan yerler, menteşe ve panel kenarlarından pas
    akıntısı, depo ağızlarında yakıt lekesi, döşemede toz, öbür namluların isi; en sonda koşucunun dikey akıntısının yarısı geri
    alınır (uzun düz levhada oluklu sac gibi duruyordu)."""
    import numpy as np
    x, y, z = P.x, P.y, P.z
    cov = P.cover
    C = P.C
    lin = P.lin_hex
    near = lambda h: np.all(np.abs(C - lin(h)) < 0.0004, axis=-1)
    base = P.pid == P.PID['base']
    zh = z + V.ZM
    pc = cov & (P.cls == P.K.PAINT)
    trk = cov & near(TRACK_R)
    guide = cov & near(TRK)
    hand = cov & near(HAND)
    tyre = cov & (P.pat == P.K.P_TYRE)
    ones3 = np.ones((1, 1, 3), np.float32)
    DUST, MUD = V.DUST, V.MUD

    # 0. gizli yüzler: başka parçanın altında kalan geniş yerlerde (bidon yanı, akü kutusu kapağı, kapı görüş kapağı, menteşe
    #    kanatları, boji levhaları) iki ortam gölgesi de sıfır. Yakında görünmezler, ama seyreltilmiş görünüşte (-orta) üstlerindeki
    #    ince levha çökünce kapkara leke olarak açığa çıkıyorlardı. Ortam gölgesi yerinde (koşucunun dizisi; sonraki eskitme ve _aos
    #    bunu okur) düz boyalı yüzün değerine çekilir. Küçük izler (perçin, cıvata altı) ve kenardaki 1–2 piksellik çizgi kalır:
    #    uzaktan perçin ve ek yeri gibi okunur.
    hid = cov & (P.AO < 0.06) & (P.AOS < 0.05)
    big = hid & (_box5(hid) > 0.7)
    P.AO[big] = 0.80
    P.AOS[big] = 0.90

    # 1. beyaz yıldızlar (AR 850-5, Ağustos 1942: beyaz beş köşeli yıldız; yatay yüzde bir köşe arkaya), kenarı yumuşak; boya
    #    ince yerde aşınmış
    hz, hr = V.STAR_HOOD
    hu, hv = x, -(zh - hz)
    hrho = np.hypot(hu, hv)
    a5 = np.abs(((np.arctan2(hu, hv) + np.pi / 5) % (2 * np.pi / 5)) - np.pi / 5)
    top = pc & base & (P.ny > 0.8) & (zh > 2.55) & (zh < 3.70) & (y > 1.4) & (np.abs(x) < 0.56)
    rs = hr - 0.062 if V.HOOD_RING else hr
    c1 = np.clip(0.5 - _star_d(hu, hv, rs) / AA, 0, 1)
    if V.HOOD_RING:
        c1 = np.maximum(c1, _ring_c(hrho, a5, hr - 0.045, hr, math.radians(4.5) if V.HOOD_RING == 'kesik' else 0))
    c1 = c1 * top
    sz, sy, sr = V.STAR_SIDE
    side = pc & base & (np.abs(P.nx) > 0.8) & (np.abs(np.abs(x) - XS) < 0.003)
    su, sv = zh - sz, y - sy
    srho = np.hypot(su, sv)
    s5 = np.abs(((np.arctan2(su, sv) + np.pi / 5) % (2 * np.pi / 5)) - np.pi / 5)
    if V.SIDE_RING:
        rr0 = sr * 1.40
        c2 = np.maximum(np.clip(0.5 - _star_d(su, sv, sr) / AA, 0, 1),
                        _ring_c(srho, s5, rr0 - 0.035, rr0, math.radians(4.5) if V.SIDE_RING == 'kesik' else 0))
    else:
        c2 = np.clip(0.5 - _star_d(su, sv, sr) / AA, 0, 1)
    cst = np.maximum(c1, c2 * side)
    stm = cst > 0
    if stm.any():
        chip = P.fbm(x * 48 + 2.0, y * 48, z * 48 + 9.0, 3)
        scuff = P.fbm(x * 9 + 5.0, y * 9, z * 9 + 1.0, 2)
        ink = lin(V.STAR) * (0.92 + 0.12 * P.hi)[..., None]
        k = np.clip(0.95 - 1.6 * np.clip(chip - 0.62, 0, 1) - 0.5 * np.clip(scuff - 0.62, 0, 1), 0.15, 0.95) * cst
        C = P.mix(C, ink, k[..., None] * ones3)
        P.H = P.H + 0.00012 * cst

    # 2. palet bandı: kuru çamur (oluklarda kalın) ve yol tozu; kılavuz uçları parlak, dipleri paslı
    if trk.any():
        n1 = P.fbm(x * 7 + 1.3, y * 7, z * 7 + 2.1, 3)
        mud = lin(MUD) * (0.85 + 0.3 * P.n2)[..., None]
        dust = lin(DUST) * (0.9 + 0.2 * P.hi)[..., None]
        C = np.where(trk[..., None], P.mix(C, mud, np.clip(0.30 + 0.6 * (n1 - 0.4), 0.05, 0.75)), C)
        upf = np.clip((P.ny - 0.25) / 0.6, 0, 1)
        C = np.where(trk[..., None], P.mix(C, dust, np.clip(0.22 + 0.5 * (P.fbm(x * 3, y * 3, z * 3 + 7, 2) - 0.45) + 0.16 * upf,
                                                            0, 0.55)), C)
        P.H = P.H + 0.0006 * trk * np.clip(n1 - 0.45, 0, 1)
    if guide.any():
        tipm = guide & (P.fbm(x * 30, y * 30, z * 30, 2) > 0.40) & (np.abs(P.nx) < 0.6)
        C = np.where(tipm[..., None], P.mix(C, lin(0x8A8E90) * (0.8 + 0.3 * P.hi)[..., None], 0.55), C)
        P.GL = P.GL + 0.3 * tipm
        rg_ = guide & ~tipm
        C = np.where(rg_[..., None], P.mix(C, lin(0x5A3A22), 0.6 * np.clip(P.fbm(x * 12, y * 12, z * 12 + 3, 3) - 0.35, 0, 1)), C)

    # 3. yürüyüş takımı, çamurluk altları ve gövde altı: çamur sıçraması ve kuruyup açılmış toz (yere yakın kalın, geçişler yumuşak)
    rg = cov & base & (y < 1.12) & ~trk & ~tyre & ((np.abs(x) > 0.55) | (y < 0.75))
    if rg.any():
        n2 = P.fbm(x * 11 + 3, y * 11, z * 11 + 5, 3)
        amt = np.clip((1.12 - y) / 0.9, 0, 1) ** 1.3 * np.clip((n2 - 0.30) / 0.35, 0, 1)
        C = np.where(rg[..., None], P.mix(C, lin(MUD) * (0.8 + 0.4 * P.hi)[..., None], 0.62 * amt), C)
        dry = rg * np.clip((amt - 0.2) / 0.25, 0, 1) * np.clip((P.fbm(x * 25, y * 25, z * 25 + 1, 2) - 0.42) / 0.16, 0, 1)
        C = P.mix(C, lin(DUST) * ones3, (0.35 * dry)[..., None] * ones3)
        P.H = P.H + 0.0008 * rg * np.clip(amt - 0.4, 0, 1)
    # ön lastikler: koyu kauçuk; toz dişlerin arasında ve sırtta, yanakta dışa doğru artar
    if tyre.any():
        rr_ = np.hypot(y - FW_R, zh - ZA)
        C = np.where(tyre[..., None], lin(0x242321) * (0.88 + 0.24 * P.n2)[..., None], C)
        groove = np.clip((0.86 - P.AOS) / 0.3, 0, 1)
        tread = np.clip((rr_ - 0.43) / 0.03, 0, 1) * np.clip(1 - np.abs(P.nx) / 0.7, 0, 1)
        sidew = np.clip((rr_ - 0.32) / 0.12, 0, 1) * (1 - tread)
        nd = P.fbm(x * 9, y * 9, z * 9, 2)
        low = np.clip(1 - y / 0.5, 0, 1) ** 1.3 * (0.5 + 0.5 * nd)
        upf = np.clip((P.ny - 0.25) / 0.6, 0, 1) * (0.4 + 0.6 * nd)
        a_ = np.clip(0.5 * groove * (0.55 + 0.45 * tread) + 0.08 * tread + 0.06 * sidew * (0.4 + nd) + 0.26 * low + 0.2 * upf,
                     0, 0.7) * tyre
        C = P.mix(C, lin(DUST) * (0.72 + 0.2 * P.hi)[..., None], a_[..., None] * ones3)
    # Kauçuk (ön lastikler ve palet bandı) koşucunun genel tozunu almaz: yere yakın ve üst yüzdeki toz onları gri plastiğe
    # çeviriyordu (yakın çekimde boya kadar açık). Sınıfı yerinde 'toprak'a çekilir: koşucu toz ve çamur sıçratmaz, yalnız lekeli
    # ton verir; tozu yukarıda ölçülü verildi. Kauçuğun hafif parlaklığı GL ile kalır.
    rub = tyre | trk
    if rub.any():
        P.cls[rub] = P.K.EARTH
        P.GL = P.GL + 0.07 * rub

    # 4. egzoz isi: sol bojinin önünde aşağı bakan ağızdan geriye ve aşağı yelpaze
    ex = np.array([0.60, 0.50, 0.24 - V.ZM])
    dx_, dy_, dz_ = x - ex[0], y - ex[1], z - ex[2]
    along = np.clip(-dz_ + 0.15, 0, None)
    d = np.sqrt(dx_ ** 2 + (dy_ * 1.3) ** 2 + (dz_ * 0.6) ** 2)
    fan = base & cov & (d < 0.75) & (P.cls != P.K.GLASS)
    soot = np.clip(1 - d / 0.75, 0, 1) ** 1.5 * (0.7 + 0.3 * P.fbm(x * 8, y * 8, z * 8, 3)) * (0.6 + 0.6 * np.clip(along, 0, 0.7))
    C = np.where(fan[..., None], P.mix(C, lin(0x15120E), np.clip(soot, 0, 0.8)), C)

    # 5. elle aşınan yerler: ince boya, yer yer çıplak çelik
    if hand.any():
        w = np.clip((P.fbm(x * 30, y * 30, z * 30, 2) - 0.40) / 0.2, 0, 1)
        C = np.where(hand[..., None], P.mix(C * 1.08, lin(0x76787A) * (0.8 + 0.4 * P.hi)[..., None], 0.6 * w), C)
        P.GL = P.GL + 0.25 * hand * w

    # 6. pas akıntısı: menteşelerin altından (sarkan panellerde), panellerin alt kenarından duvara ve arka levhada ince izler
    hzs = []
    for (z0, z1, dip) in V.OPT.panels:
        nh = max(2, int((z1 - z0) / 0.55) + 1)
        hzs += [z0 + 0.12 + (z1 - z0 - 0.24) * k / max(1, nh - 1) for k in range(nh)]
    fine = np.clip(P.fbm(x * 2.0, y * 3.0, z * 45.0, 3) - 0.45, 0, 1) * 2.0
    if V.OPT.raised:
        # kalkık paneller (M13): menteşeler dış yüzde ek yerinde; pas menteşe kanatlarının altından duvara iner, ek yerinden ve
        # panelin üst kenarındaki köşebentten ince izler, kilit mandallarının altında kısa akıntı
        side_ = pc & base & (np.abs(P.nx) > 0.8) & (np.abs(np.abs(x) - XS) < 0.003) & (y > 1.05) & (y < TOP + PANEL_H + 0.01)
        streak = np.zeros_like(x)
        for zz in hzs:
            g_ = np.exp(-((zh - zz) / (0.016 + 0.014 * P.n1)) ** 2) * np.clip(1 - (TOP - 0.05 - y) / (0.16 + 0.14 * P.n2), 0, 1) * (y < TOP - 0.004)
            streak = np.maximum(streak, g_)
        seam = np.clip(1 - (TOP - y) / (0.08 + 0.20 * P.fbm(x * 2, z * 9, y, 2)), 0, 1) * (y < TOP) * \
            np.clip(P.fbm(x * 2, z * 30, x * 2 + 4, 2) - 0.50, 0, 1) * 2.4
        edge = np.clip(1 - (TOP + PANEL_H - y) / (0.07 + 0.08 * P.n2), 0, 1) * fine * (y > TOP)
        rr = side_ * np.clip(np.maximum(streak * 0.7, np.maximum(edge * 0.45, seam * 0.55)), 0, 0.8)
        rear = pc & base & (P.nz < -0.8) & (z < ZR - V.ZM + 0.01) & (y > 1.0) & (y < TOP + PANEL_H)
        drip2 = rear * np.clip(1 - (TOP + PANEL_H - y) / 0.45, 0, 1) * np.clip(P.fbm(x * 30, y * 2, z * 2 + 1, 2) - 0.55, 0, 1) * 2.0
        drip3 = rear * (y < TOP) * np.clip(1 - (TOP - y) / 0.20, 0, 1) * np.clip(P.fbm(x * 22, y * 2, z * 2 + 6, 2) - 0.52, 0, 1) * 2.2
        rr = np.clip(rr + 0.5 * drip2 + 0.45 * drip3, 0, 0.85)
    else:
        panel = pc & base & (np.abs(P.nx) > 0.8) & (np.abs(x) > XS + 0.005) & (y > TOP - PANEL_H - 0.01) & (y < TOP + 0.01)
        streak = np.zeros_like(x)
        for zz in hzs:
            g_ = np.exp(-((zh - zz) / (0.016 + 0.014 * P.n1)) ** 2) * np.clip(1 - (TOP - y) / (0.14 + 0.10 * P.n2), 0, 1)
            streak = np.maximum(streak, g_)
        edge = np.clip(1 - (y - (TOP - PANEL_H)) / 0.06, 0, 1) * fine
        rr = panel * np.clip(np.maximum(streak * 0.7, edge * 0.45), 0, 0.8)
        wall = pc & base & (np.abs(P.nx) > 0.8) & (np.abs(np.abs(x) - XS) < 0.003) & (y < TOP - PANEL_H + 0.14) & (y > 1.05)
        drip = wall * np.clip(1 - (TOP - PANEL_H + 0.14 - y) / (0.12 + 0.25 * P.fbm(x * 2, z * 9, y, 2)), 0, 1) * \
            np.clip(P.fbm(x * 2, z * 30, x * 2 + 4, 2) - 0.52, 0, 1) * 2.4
        rear = pc & base & (P.nz < -0.8) & (z < ZR - V.ZM + 0.01) & (y > 1.0) & (y < TOP)
        drip2 = rear * np.clip(1 - (TOP - y) / 0.35, 0, 1) * np.clip(P.fbm(x * 30, y * 2, z * 2 + 1, 2) - 0.55, 0, 1) * 2.0
        rr = np.clip(rr + 0.55 * drip + 0.5 * drip2, 0, 0.85)
    rust = lin(V.RUST) * (0.75 + 0.5 * P.hi)[..., None]
    C = P.mix(C, rust, rr[..., None] * ones3)
    # yakıt dökülmesi: depo dolum ağızlarından aşağı koyu, parlak iz
    for s in (1, -1):
        fx, fz = s * 0.68, 1.06 - V.ZM
        dd = np.sqrt((x - fx) ** 2 + (z - fz) ** 2)
        fuel = cov & base & (y > SHELF) & (y < SHELF + 0.52) & (dd < 0.07 + 0.07 * P.n1)
        C = np.where(fuel[..., None], P.mix(C, lin(0x2B2518), 0.35), C)
        P.GL = P.GL + 0.2 * fuel

    # 7. döşeme: postal izi ve toz
    floor = cov & base & (P.ny > 0.9) & (np.abs(y - FLOOR) < 0.01) & (np.abs(x) < XI)
    if floor.any():
        C = np.where(floor[..., None], P.mix(C, lin(DUST) * 0.9, np.clip(0.3 + 0.4 * (P.fbm(x * 5, y, z * 5, 3) - 0.4), 0.1, 0.6)), C)

    # 8. öbür namluların ağız isi (koşucu yalnız TIP'i isler)
    gun = cov & ((P.pid == P.PID['pitch']) | (P.pid == P.PID['recoil']))
    for tp in V.TIPS[1:]:
        tw = np.array(V.PITCH) + np.array(tp)
        d2 = np.sqrt((x - tw[0]) ** 2 + (y - tw[1]) ** 2 + (z - tw[2]) ** 2)
        s2 = np.clip(1 - d2 / V.SOOT, 0, 1) ** 1.5 * gun
        C = P.mix(C, lin(0x17150F), (0.85 * s2)[..., None] * ones3)

    # 9. koşucunun dikey akıntısı (13/m sıklıkta, dik yüzlerde %26'ya dek koyulaşma) burada aynı gürültüyle hesaplanıp yarısı geri
    #    alınır: kalan yarısı ve menteşe, panel kenarı, arka levha pas akıntıları doğal akıntı olarak kalır
    painted = cov & ((P.cls == P.K.PAINT) | (P.cls == P.K.BLACK))
    sd = 1 - np.clip((np.abs(P.ny) - 0.35) / 0.35, 0, 1)
    stk = P.fbm(x * 13 + 5.0, y * 0.55, z * 13, 3)
    dark = 0.26 * V.WEAR * sd * np.clip((stk - 0.47) / 0.22, 0, 1) * painted
    C = C / (1 - 0.5 * dark)[..., None]
    P.C = C
